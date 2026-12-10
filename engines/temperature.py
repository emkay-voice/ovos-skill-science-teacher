"""Temperature: degrees Celsius, kelvin and Fahrenheit, and turning one into another.

0 °C is where water freezes and 100 °C where it boils. The kelvin scale has
the same steps, but starts at absolute zero, −273.15 °C (NIST; school rounds
it to 273, and both count). Fahrenheit has smaller steps: °F = °C · 9/5 + 32.

Every problem is drawn as two thermometers side by side, with the known
temperature marked and a "?" on the other until it is worked out.

Knobs:

* ``forms`` – ``c_to_k``, ``k_to_c``, ``c_to_f`` and ``f_to_c``.
* ``range`` – "everyday" (−20 to 40 °C), "wide" (−40 to 100 °C) or
  "extreme" (from absolute zero to the oven).
* ``units`` – the unit must be said with the answer.

Typical mistakes: adding where you take away (and the other way round),
forgetting the + 32, forgetting the · 9/5, and 5/9 the wrong way round.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["c_to_k", "k_to_c", "c_to_f", "f_to_c"]
#: the Celsius values each range draws from – multiples of 5, so °F comes out whole
RANGES = {"everyday": list(range(-20, 41, 5)), "wide": list(range(-40, 101, 5)),
          "extreme": [-273, -200, -180, -100, -40, -20, 0, 37, 100, 180, 200, 250]}
#: what each form starts from and asks for
FROM_TO = {"c_to_k": ("°C", "K"), "k_to_c": ("K", "°C"), "c_to_f": ("°C", "°F"), "f_to_c": ("°F", "°C")}


def to_f(c):
    return tidy(c * 9 / 5 + 32)


class Temperature(UnitCheck, Engine):
    id = "temperature"
    grade_from, grade_to = "g6", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["c_to_k"], choices=FORMS),
        Param("range", "choice", default="everyday", choices=list(RANGES)),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        c = rng.choice(RANGES[params["range"]])
        if form in ("c_to_f", "f_to_c") and c < -100:
            c = -40
        return self.build(form, c, params["units"])

    def build(self, form, c, units=False):
        k, f = tidy(c + 273), to_f(c)
        src, dst = FROM_TO[form]
        values = {"°C": c, "K": k, "°F": f}
        given, answer = values[src], values[dst]
        data = {"c": c, "k": k, "f": f, "given": given, "answer": answer, "unit": dst, "units": units,
                "c9": tidy(c * 9 / 5), "f32": tidy(f - 32)}
        if form == "c_to_k":
            steps = [Step("tc_rule_c_to_k", data), Step("tc_calc_c_to_k", data, ask=k, ask_key="tc_calc_c_to_k")]
        elif form == "k_to_c":
            steps = [Step("tc_rule_k_to_c", data), Step("tc_calc_k_to_c", data, ask=c, ask_key="tc_calc_k_to_c")]
        elif form == "c_to_f":
            steps = [Step("tc_rule_c_to_f", data),
                     Step("tc_times_c_to_f", data, ask=data["c9"], ask_key="tc_times_c_to_f"),
                     Step("tc_plus_c_to_f", data, ask=f, ask_key="tc_plus_c_to_f")]
        else:
            steps = [Step("tc_rule_f_to_c", data),
                     Step("tc_minus_f_to_c", data, ask=data["f32"], ask_key="tc_minus_f_to_c"),
                     Step("tc_times_f_to_c", data, ask=c, ask_key="tc_times_f_to_c")]
        p = Problem(question="tc_" + form, data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_tc_" + form, data)],
                    display=f"{given} {src} = ? {dst}",
                    drawing={"kind": "thermometers", "from": src, "to": dst, "c": c,
                             "calc": {"value": len(steps) - 1}})
        if form == "c_to_k":
            p.accepted.append(tidy(c + 273.15))
            p.add_mistake(tidy(c - 273), "tc_wrong_way")
        elif form == "k_to_c":
            p.accepted.append(tidy(k - 273.15))
            p.add_mistake(tidy(k + 273), "tc_wrong_way")
        elif form == "c_to_f":
            p.add_mistake(tidy(c + 32), "tc_forgot_times")
            p.add_mistake(data["c9"], "tc_forgot_32")
            p.add_mistake(tidy(c * 5 / 9 + 32), "tc_fraction_upside_down")
        else:
            p.add_mistake(tidy(f - 32), "tc_forgot_times")
            p.add_mistake(tidy(f * 5 / 9), "tc_forgot_32")
            p.add_mistake(tidy((f - 32) * 9 / 5), "tc_fraction_upside_down")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What is 20 degrees Celsius in kelvin?" – {"value": 20, "from": "°C", "to": "K"}."""
        value, src, dst = data.get("value"), data.get("from"), data.get("to")
        form = next((f for f, (a, b) in FROM_TO.items() if (a, b) == (src, dst)), None)
        if form is None or value is None:
            return None
        c = {"°C": value, "K": value - 273, "°F": (value - 32) * 5 / 9}[src]
        return self.build(form, tidy(c), units=True)
