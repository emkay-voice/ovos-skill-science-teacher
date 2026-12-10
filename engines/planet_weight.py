"""Weight on other worlds: what would a scale show on the Moon, on Mars, on Jupiter?

Your mass – how much of you there is – is the same everywhere. What changes
is how hard the world pulls: a bathroom scale really measures that pull, so
on the Moon it shows about a sixth. The teacher works it out with a rule of
thumb you can do in your head ("the Moon: divide by 6", "Mars: times 0.4"),
and the exact answer from NASA's numbers counts as well.

From grade 7 the pull itself, in newtons: F = m · g.

Knobs:

* ``bodies`` – which worlds (ids in ``data/gravity.yaml``).
* ``masses`` – "sixes" (12, 18 … 60 – for the Moon's "divide by 6"),
  "fives" (20, 25 … 60) or "tens" (20, 30 … 80).
* ``ask`` – "kg" (what the scale shows) or "newton" (the pull).
* ``g_earth`` – for newtons on Earth: 10 (in your head) or 9.8.

Typical mistakes: the same as on Earth (mass and weight mixed up),
dividing where you multiply (and the other way round), forgetting g, and
using the Earth's g on another world.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..tables import gravity
from ..units import UnitCheck, tidy

BODIES = ["mercury", "venus", "moon", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto", "earth"]
MASSES = {"sixes": list(range(12, 61, 6)), "fives": list(range(20, 61, 5)), "tens": list(range(20, 81, 10))}


class PlanetWeight(UnitCheck, Engine):
    id = "planet_weight"
    grade_from, grade_to = "g4", "a"
    voice_fit = BOTH
    params = [
        Param("bodies", "list", default=["moon"], choices=BODIES),
        Param("masses", "choice", default="tens", choices=list(MASSES)),
        Param("ask", "choice", default="kg", choices=["kg", "newton"]),
        Param("g_earth", "choice", default=10, choices=[10, 9.8]),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        body = rng.choice(params["bodies"])
        mass = rng.choice(MASSES[params["masses"]])
        if params["ask"] == "newton":
            return self.newton(body, mass, params["g_earth"], params["units"])
        if body == "earth":
            body = "moon"
        return self.scale(body, mass, params["units"])

    # ---- what the scale shows ----------------------------------------------
    def scale(self, body, mass, units=False):
        t = gravity()
        g, g_earth = t[body]["g"], t["earth"]["g"]
        how, n = t[body]["rule"]
        exact = mass * g / g_earth
        by_rule = mass / n if how == "divide" else mass * n
        rule_value = tidy(round(by_rule, 1))
        answer = round(exact)
        data = {"body": body, "m": mass, "g": g, "g_earth": g_earth, "n": n, "answer": answer,
                "rule_value": rule_value, "unit": "kg", "units": units, "exact": round(exact, 1)}
        steps = [Step("pw_same_mass", data),
                 Step(f"pw_rule_{how}", data, ask=rule_value, ask_key=f"pw_rule_{how}")]
        hints = [Step("hint_pw_pull", data), Step(f"hint_pw_{how}", data)]
        p = Problem(question="pw_scale", data=data, answer=answer, kind=NUMBER, steps=steps, hints=hints,
                    display=f"{mass} kg → ? kg",
                    drawing={"kind": "planet", "body": body, "m": mass, "g": g, "ask": "kg",
                             "shown": answer, "calc": {"value": 1}})
        # the rule of thumb and rounding the other way count too
        for ok in {rule_value, round(by_rule), int(exact), int(exact) + 1}:
            if ok != answer and abs(ok - exact) <= max(1.5, exact * 0.06):
                p.accepted.append(ok)
        p.add_mistake(mass, "pw_same_as_earth")
        p.add_mistake(tidy(mass * n) if how == "divide" else tidy(mass / n), "pw_upside_down")
        return p

    # ---- the pull, in newtons ---------------------------------------------------
    def newton(self, body, mass, g_earth=10, units=False):
        g = g_earth if body == "earth" else gravity()[body]["g"]
        answer = tidy(mass * g)
        data = {"body": body, "m": mass, "g": g, "answer": answer, "unit": "N", "units": units}
        steps = [Step("pw_newton_rule", data),
                 Step("pw_newton_calc", data, ask=answer, ask_key="pw_newton_calc")]
        hints = [Step("hint_pw_newton", data)]
        p = Problem(question="pw_newton", data=data, answer=answer, kind=NUMBER, steps=steps, hints=hints,
                    display=f"F = {mass} kg · {g} m/s² = ?",
                    drawing={"kind": "planet", "body": body, "m": mass, "g": g, "ask": "newton",
                             "shown": answer, "calc": {"value": 1}})
        if body == "earth" and g_earth == 10:
            p.accepted.append(tidy(mass * 9.8))
        p.add_mistake(mass, "pw_forgot_g")
        p.add_mistake(tidy(mass / g), "pw_divided_by_g")
        if body != "earth":
            p.add_mistake(mass * 10, "pw_earth_g")
            p.add_mistake(tidy(mass * 9.8), "pw_earth_g")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What would I weigh on the Moon if I weigh 30 kilos?" – {"body": "moon",
        "m": 30}; with "ask": "newton" the pull in newtons."""
        body, mass = data.get("body"), data.get("m")
        if body not in gravity() or not mass:
            return None
        if data.get("ask") == "newton":
            return self.newton(body, tidy(mass), units=True)
        if body == "earth":
            return None
        return self.scale(body, tidy(mass))
