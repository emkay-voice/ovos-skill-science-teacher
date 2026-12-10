"""Newton's second law and falling: F = m · a, and how fast and far things fall.

Force is mass times acceleration: F = m · a – the harder you push, the faster
it speeds up; the heavier it is, the harder you must push. The board draws a
box with its mass, the push as an arrow, and the F-m-a triangle (F at the
top, m and a at the bottom).

Falling without air, everything speeds up by about 10 m/s every second (g is
9.8 m/s² – NIST's standard 9.80665 – rounded to 10 to work out in your head):
after t seconds the speed is g · t and it has fallen ½ · g · t². The board
draws a ball falling with its place marked every second.

Knobs:

* ``forms`` – ``force`` (F = m · a), ``acceleration`` (a = F : m),
  ``fall_speed`` (v = g · t) and ``fall_distance`` (s = ½ · g · t²).
* ``units`` – the unit must be said with the answer.

Typical mistakes: dividing where you multiply, dividing the wrong way round,
and forgetting the half (or squaring) when falling.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..tables import load
from ..units import UnitCheck, tidy

FORMS = ["force", "acceleration", "fall_speed", "fall_distance"]
#: (kg, m/s²) – a bike, a ball, a car, a trolley
PUSHES = [(2, 3), (10, 2), (50, 2), (1000, 3), (0.5, 4), (80, 1.5), (20, 5), (1500, 2), (4, 0.5), (60, 3)]
SECONDS = [2, 3, 4, 5, 6]


def g():
    return load("constants")["g_school"]["value"]


class Newton(UnitCheck, Engine):
    id = "newton"
    grade_from, grade_to = "g8", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["force"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form in ("fall_speed", "fall_distance"):
            return self.fall(form, rng.choice(SECONDS), params["units"])
        m, a = rng.choice(PUSHES)
        return self.push(form, m, a, params["units"])

    def push(self, find, m, a, units=False):
        f = tidy(m * a)
        answer = f if find == "force" else a
        data = {"m": m, "a": a, "f": f, "answer": answer, "unit": "N" if find == "force" else "m/s²",
                "units": units}
        steps = [Step(f"nw_known_{find}", data), Step(f"nw_rule_{find}", data),
                 Step(f"nw_calc_{find}", data, ask=answer, ask_key=f"nw_calc_{find}")]
        shown = f"F = {m} kg · {a} m/s² = ?" if find == "force" else f"a = {f} N : {m} kg = ?"
        p = Problem(question=f"nw_{find}", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_nw_triangle", data)], display=shown,
                    drawing={"kind": "push", "m": m, "a": a, "f": f, "find": find, "calc": {"rule": 1, "value": 2}})
        if find == "force":
            for wrong in (tidy(m / a), tidy(a / m)):
                if wrong != answer:
                    p.add_mistake(wrong, "nw_divided")
        else:
            if tidy(f * m) != answer:
                p.add_mistake(tidy(f * m), "nw_multiplied")
            if tidy(m / f) != answer:
                p.add_mistake(tidy(m / f), "nw_upside_down")
        return p

    def fall(self, form, t, units=False):
        gg = g()
        v = tidy(gg * t)
        s = tidy(gg * t * t / 2)
        distance = form == "fall_distance"
        answer = s if distance else v
        data = {"t": t, "g": gg, "v": v, "t2": t * t, "gt2": tidy(gg * t * t), "s": s, "answer": answer,
                "unit": "m" if distance else "m/s", "units": units}
        if distance:
            steps = [Step("nw_fall_distance_rule", data), Step("nw_fall_square", data, ask=t * t, ask_key="nw_fall_square"),
                     Step("nw_fall_distance_calc", data, ask=s, ask_key="nw_fall_distance_calc")]
        else:
            steps = [Step("nw_fall_speed_rule", data), Step("nw_fall_speed_calc", data, ask=v, ask_key="nw_fall_speed_calc")]
        p = Problem(question=f"nw_{form}", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step(f"hint_nw_{form}", data)],
                    display=f"{t} s → ? {'m' if distance else 'm/s'}",
                    drawing={"kind": "fall", "t": t, "g": gg, "distance": distance, "answer": answer,
                             "calc": {"value": len(steps) - 1}})
        exact = load("constants")["g_n"]["value"]
        p.accepted.append(tidy(exact * t * t / 2 if distance else exact * t))
        if distance:
            p.add_mistake(tidy(gg * t * t), "nw_forgot_half")
            if tidy(gg * t / 2) != s:
                p.add_mistake(tidy(gg * t / 2), "nw_forgot_square")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What is the force when 2 kg speeds up by 3 m/s²?" – {"m": 2, "a": 3};
        {"f", "m"} for the acceleration; {"t"} with "fall" for a fall."""
        m, a, f = data.get("m"), data.get("a"), data.get("f")
        if m and a:
            return self.push("force", tidy(m), tidy(a), units=True)
        if f and m:
            return self.push("acceleration", tidy(m), tidy(f / m), units=True)
        if data.get("t") and data.get("fall"):
            return self.fall("fall_distance" if data["fall"] == "distance" else "fall_speed", tidy(data["t"]), True)
        return None
