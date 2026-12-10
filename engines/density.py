"""Density – does it float or sink? ρ = m : V.

A thing floats in water when it is lighter than the same amount of water:
when its density is under 1 g/cm³. The teacher works the density out from
the mass and the volume, compares it with water's, and draws the thing in a
glass of water – floating at the top or lying on the bottom – with the
m-ρ-V triangle beside it (m at the top, ρ and V at the bottom, as the URI
triangle in Ohm's law).

Knobs:

* ``forms`` – ``material`` (does ice float? – from ``data/materials.yaml``),
  ``float`` (a block of 30 g and 40 cm³: does it float?) and ``compute``
  (what is its density?).
* ``values`` – "whole" (the density comes out whole or a half) or "decimal".
* ``units`` – the unit (g/cm³) must be said with the answer.

Typical mistakes: dividing the wrong way round, multiplying, and floating
and sinking swapped.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from ..tables import materials
from ..units import UnitCheck, tidy

FORMS = ["material", "float", "compute"]
SHAPES = ["block", "ball", "toy", "lump"]
#: (density in g/cm³, volume in cm³) – the mass comes out whole
WHOLE = [(2, 10), (2, 20), (3, 10), (4, 25), (0.5, 40), (0.5, 60), (2.5, 20), (1.5, 40), (8, 10), (0.5, 100),
         (3, 50), (2, 50), (1.5, 20), (2.5, 40), (4, 10), (0.5, 20)]
DECIMAL = [(0.8, 50), (0.9, 100), (0.75, 40), (0.25, 80), (1.2, 50), (2.7, 10), (0.6, 50), (7.8, 10),
           (0.4, 50), (1.25, 40), (0.95, 20), (1.1, 50)]


class Density(UnitCheck, Engine):
    id = "density"
    grade_from, grade_to = "g5", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["material"], choices=FORMS),
        Param("values", "choice", default="whole", choices=["whole", "decimal"]),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "material":
            floats = rng.random() < 0.5
            pool = [m for m, v in materials().items() if v["floats"] is floats]
            return self.material(rng.choice(pool))
        rho, v = rng.choice(WHOLE if params["values"] == "whole" else DECIMAL)
        return self.block(form, tidy(rho * v), v, rng.choice(SHAPES), params["units"])

    def material(self, mid):
        m = materials()[mid]
        answer = "floats" if m["floats"] else "sinks"
        data = {"material": mid, "rho": m["density"], "choices": ["floats", "sinks"], "answer": answer}
        p = Problem(question="dn_material", data=data, answer=answer, kind=CHOICE, choices=["floats", "sinks"],
                    steps=[Step(f"dn_material_{answer}", data)], hints=[Step("hint_dn_water", data)],
                    display="ρ ? 1 g/cm³",
                    drawing={"kind": "glass", "material": mid, "rho": m["density"], "floats": m["floats"],
                             "calc": {"value": 0}})
        p.add_mistake("sinks" if m["floats"] else "floats", "dn_float_upside_down")
        return p

    def block(self, form, m, v, shape="block", units=False):
        rho = tidy(m / v)
        floats = rho < 1
        answer = rho if form == "compute" else ("floats" if floats else "sinks")
        data = {"m": m, "v": v, "rho": rho, "shape": shape, "unit": "g/cm³", "units": units,
                "answer": answer, "choices": ["floats", "sinks"]}
        steps = [Step("dn_known", data), Step("dn_rule", data),
                 Step("dn_calc", data, ask=rho, ask_key="dn_calc")]
        if form == "float":
            steps.append(Step(f"dn_compare_{answer}", data))
        drawing = {"kind": "glass", "m": m, "v": v, "rho": rho, "floats": floats, "form": form,
                   "calc": {"rule": 1, "value": 2}}
        hints = [Step("hint_dn_triangle", data), Step("hint_dn_water", data)]
        if form == "compute":
            p = Problem(question="dn_compute", data=data, answer=rho, kind=NUMBER, steps=steps, hints=hints,
                        display=f"ρ = {m} g : {v} cm³ = ?", drawing=drawing)
            p.add_mistake(tidy(v / m), "dn_upside_down")
            p.add_mistake(tidy(m * v), "dn_multiplied")
            return p
        p = Problem(question="dn_float", data=data, answer=answer, kind=CHOICE, choices=["floats", "sinks"],
                    steps=steps, hints=hints, display=f"{m} g, {v} cm³: ?", drawing=drawing)
        p.add_mistake("sinks" if floats else "floats", "dn_float_upside_down")
        return p

    def check(self, problem, answer):
        if problem.kind == CHOICE:
            return Engine.check(self, problem, answer)
        return super().check(problem, answer)

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What is the density when the mass is 200 g and the volume 250 cm³?" –
        {"m": 200, "v": 250} (grams and cm³), with "float": True for "does it float?";
        "does ice float?" – {"material": "ice"}."""
        if data.get("material") in materials() and materials()[data["material"]]["floats"] is not None:
            return self.material(data["material"])
        m, v = data.get("m"), data.get("v")
        if not m or not v:
            return None
        return self.block("float" if data.get("float") else "compute", tidy(m), tidy(v), units=True)
