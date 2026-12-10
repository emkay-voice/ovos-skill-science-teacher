"""Pressure: force on an area, and the water pressing on a diver.

Pressure is force divided by area: p = F : A, in pascal (newtons per square
metre). The same weight on a smaller area presses harder – which is why a
knife cuts and snowshoes don't sink.

Under water the water above you presses too: every 10 metres of water adds
about one bar – as much as the whole atmosphere above us. Exactly it is
ρ · g · h (water: 1000 kg/m³, g = 9.8 m/s²), and both count.

The board draws a box pressing on its area with the p-F-A triangle (F at the
top, p and A at the bottom), or a diver going down with a bar for every
10 metres.

Knobs:

* ``forms`` – ``depth`` (how much more pressure at 30 m?), ``depth_total``
  (with the air's 1 bar on top) and ``force_area`` (p = F : A).
* ``units`` – the unit must be said with the answer.

Typical mistakes: multiplying force and area, dividing the wrong way round,
forgetting the air's bar, and ten times too much at depth.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["depth", "depth_total", "force_area"]
DEPTHS = [10, 20, 30, 40, 50, 5, 15, 25]
#: (force in N, area in m²) – the pressure comes out whole
FORCE_AREA = [(600, 2), (800, 4), (1000, 5), (500, 0.5), (600, 0.2), (300, 0.1), (900, 3), (1200, 0.4),
              (50, 0.01), (100, 0.05), (2000, 4), (750, 0.25)]


class Pressure(UnitCheck, Engine):
    id = "pressure"
    grade_from, grade_to = "g7", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["depth"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "force_area":
            f, a = rng.choice(FORCE_AREA)
            return self.force_area(f, a, params["units"])
        return self.depth(rng.choice(DEPTHS), form == "depth_total", params["units"])

    def depth(self, h, total=False, units=False):
        extra = tidy(h / 10)
        answer = tidy(extra + 1) if total else extra
        exact = tidy(1000 * 9.8 * h / 100000)
        data = {"h": h, "extra": extra, "answer": answer, "exact": exact, "unit": "bar", "units": units}
        steps = [Step("pr_depth_rule", data), Step("pr_depth_calc", data, ask=extra, ask_key="pr_depth_calc")]
        if total:
            steps.append(Step("pr_depth_air", data, ask=answer, ask_key="pr_depth_air"))
        p = Problem(question="pr_depth_total" if total else "pr_depth", data=data, answer=answer, kind=NUMBER,
                    steps=steps, hints=[Step("hint_pr_ten", data)] + ([Step("hint_pr_air", data)] if total else []),
                    display=f"{h} m → ? bar", drawing={"kind": "diver", "h": h, "total": total, "answer": answer,
                                                         "calc": {"value": len(steps) - 1}})
        p.accepted.append(tidy(exact + (1 if total else 0)))
        p.add_mistake(h, "pr_ten_times")
        if total:
            p.add_mistake(extra, "pr_forgot_air")
        return p

    def force_area(self, f, a, units=False):
        answer = tidy(f / a)
        data = {"f": f, "a": a, "answer": answer, "unit": "Pa", "units": units}
        steps = [Step("pr_known", data), Step("pr_rule", data),
                 Step("pr_calc", data, ask=answer, ask_key="pr_calc")]
        p = Problem(question="pr_force_area", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_pr_triangle", data)], display=f"p = {f} N : {a} m² = ?",
                    drawing={"kind": "press", "f": f, "a": a, "answer": answer, "calc": {"rule": 1, "value": 2}})
        p.add_mistake(tidy(f * a), "pr_multiplied")
        p.add_mistake(tidy(a / f), "pr_upside_down")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"How much pressure 30 metres under water?" – {"h": 30}; "what is the
        pressure when 600 N presses on 2 m²?" – {"f": 600, "a": 2}."""
        if data.get("f") and data.get("a"):
            return self.force_area(tidy(data["f"]), tidy(data["a"]), units=True)
        if data.get("h"):
            return self.depth(tidy(data["h"]), bool(data.get("total")), units=True)
        return None
