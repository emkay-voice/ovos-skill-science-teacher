"""Ohm's law and power: U = R · I and P = U · I.

Two of the three are known, the third is found – and at the top levels the
current is found first and then the power. Every problem is drawn as a
circuit on the board, with the URI triangle beside it: cover the one you
want, and what is left tells you how.

Knobs:

* ``forms`` – which quantity is asked for: current, voltage, resistance,
  power (from U and I) and power_from_ur (the current first, then the power).
* ``values`` – "whole" (everything comes out whole), "decimal" (halves and
  quarters of an ampere) or "milli" (milliamperes, as on a small circuit
  board – the current is given or asked in mA).
* ``units`` – the unit must be said with the answer. A right number without
  it is "nearly": right number – and the unit?

Typical mistakes: multiplying where you divide (and the other way round),
dividing upside down, adding, forgetting the unit, saying the wrong unit,
and forgetting that 20 mA is 0.02 A.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Check, Engine, Param, Problem, Step, Verdict

from ..units import UnitCheck, tidy

FORMS = ["current", "voltage", "resistance", "power", "power_from_ur"]
#: what each form asks for, and its unit
ASKS = {"current": ("i", "A"), "voltage": ("u", "V"), "resistance": ("r", "Ω"),
        "power": ("p", "W"), "power_from_ur": ("p", "W")}
THINGS = ["lamp", "resistor", "heater", "motor"]

# (R in ohm, I in ampere) – picked so U = R · I is a voltage you'd meet
WHOLE = [(2, 3), (3, 2), (3, 3), (4, 3), (2, 6), (6, 2), (4, 2), (5, 2), (6, 3), (8, 3), (3, 4), (4, 6),
         (6, 4), (10, 2), (12, 2), (5, 4), (8, 4), (10, 3), (12, 3), (20, 2), (24, 2), (2, 2), (5, 3), (9, 4)]
DECIMAL = [(6, 0.5), (12, 0.5), (18, 0.5), (24, 0.5), (8, 0.25), (16, 0.25), (24, 0.25), (48, 0.25), (4, 1.5),
           (6, 1.5), (8, 1.5), (2, 4.5), (2, 1.5), (3, 1.5), (10, 0.5), (36, 0.25), (20, 0.75), (4, 0.75)]
# (R in ohm, I in milliampere)
MILLI = [(100, 20), (220, 20), (150, 20), (300, 10), (450, 20), (500, 18), (1000, 9), (250, 20),
         (200, 15), (400, 30), (600, 20), (330, 10), (470, 10), (1000, 5), (100, 50), (50, 100), (120, 25)]


class OhmsLaw(UnitCheck, Engine):
    id = "ohms_law"
    grade_from, grade_to = "g7", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["current"], choices=FORMS),
        Param("values", "choice", default="whole", choices=["whole", "decimal", "milli"]),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        table = {"whole": WHOLE, "decimal": DECIMAL, "milli": MILLI}[params["values"]]
        r, i = rng.choice(table)
        milli = params["values"] == "milli"
        thing = rng.choice(THINGS)
        if form in ("power", "power_from_ur") and thing == "resistor":
            thing = "heater"
        return self.build(form, r, i / 1000 if milli else i, thing, milli, params["units"])

    # ---- one problem ----------------------------------------------------
    def build(self, form, r, i, thing="lamp", milli=False, units=False):
        """The problem for ``form`` with R = ``r`` ohm and I = ``i`` ampere."""
        u = tidy(r * i)
        p_watt = tidy(u * i)
        i = tidy(i)
        ask, unit = ASKS[form]
        values = {"u": u, "r": r, "i": i, "p": p_watt}
        answer = values[ask]
        data = {"u": u, "r": r, "i": i, "p": p_watt, "i_ma": tidy(i * 1000), "thing": thing,
                "unit": unit, "units": units, "milli": milli, "find": ask, "answer": answer}
        # what is known: the other two of U, R, I (power: U and I; from U and R: U and R)
        known = {"current": ["u", "r"], "voltage": ["r", "i"], "resistance": ["u", "i"],
                 "power": ["u", "i"], "power_from_ur": ["u", "r"]}[form]
        data["known"] = known
        steps, hints, ma = self._steps(form, data)
        question = f"oh_{form}" + ("_ma" if milli and "i" in known else "")
        p = Problem(question=question, data=data, answer=answer, kind=NUMBER, steps=steps, hints=hints,
                    display=self._display(form, data),
                    drawing={"kind": "circuit", "form": form, "u": u, "r": r, "i": i, "p": p_watt,
                             "find": ask, "known": known, "thing": thing, "milli": milli,
                             "calc": ma})
        self._mistakes(p, form, data)
        return p

    def _steps(self, form, d):
        """The worked steps, the hints, and the step index where each value is worked out."""
        known = Step("oh_known_" + form + ("_ma" if d["milli"] and "i" in d["known"] else ""), d)
        steps = [known]
        calc = {}
        if d["milli"] and "i" in d["known"]:
            steps.append(Step("oh_to_ampere", d, ask=d["i"], ask_key="oh_to_ampere"))
        if form == "current":
            steps += [Step("oh_rule_current", d),
                      Step("oh_calc_current", d, ask=d["i"], ask_key="oh_calc_current")]
        elif form == "voltage":
            steps += [Step("oh_rule_voltage", d),
                      Step("oh_calc_voltage", d, ask=d["u"], ask_key="oh_calc_voltage")]
        elif form == "resistance":
            steps += [Step("oh_rule_resistance", d),
                      Step("oh_calc_resistance", d, ask=d["r"], ask_key="oh_calc_resistance")]
        elif form == "power":
            steps += [Step("oh_rule_power", d),
                      Step("oh_calc_power", d, ask=d["p"], ask_key="oh_calc_power")]
        else:   # power_from_ur: the current first, then the power
            steps += [Step("oh_first_current", d),
                      Step("oh_calc_current", d, ask=d["i"], ask_key="oh_calc_current"),
                      Step("oh_rule_power", d),
                      Step("oh_calc_power", d, ask=d["p"], ask_key="oh_calc_power")]
        # where on the way each value is worked out – the board fills it in from there
        for n, s in enumerate(steps):
            v = {"oh_calc_current": "i", "oh_calc_voltage": "u", "oh_calc_resistance": "r",
                 "oh_calc_power": "p", "oh_to_ampere": "ma"}.get(s.key)
            if v:
                calc[v] = n
            if s.key.startswith("oh_rule_") or s.key == "oh_first_current":
                calc.setdefault("rule", n)
        hint_rule = {"current": "hint_oh_cover_i", "voltage": "hint_oh_cover_u", "resistance": "hint_oh_cover_r",
                     "power": "hint_oh_power", "power_from_ur": "hint_oh_current_first"}[form]
        hints = [Step("hint_oh_triangle", d), Step(hint_rule, d)]
        return steps, hints, calc

    @staticmethod
    def _display(form, d):
        find = {"current": "I", "voltage": "U", "resistance": "R", "power": "P", "power_from_ur": "P"}[form]
        given = {"u": f"U = {d['u']} V", "r": f"R = {d['r']} Ω",
                 "i": f"I = {d['i_ma']} mA" if d["milli"] else f"I = {d['i']} A"}
        return ",  ".join(given[k] for k in d["known"]) + f"  →  {find} = ?"

    def _mistakes(self, p, form, d):
        u, r, i, pw = d["u"], d["r"], d["i"], d["p"]
        if form == "current":
            p.add_mistake(tidy(u * r), "oh_multiplied")
            p.add_mistake(tidy(r / u), "oh_upside_down")
            if d["milli"]:
                p.add_mistake(tidy(i * 1000), "oh_say_milli")
        elif form == "voltage":
            p.add_mistake(tidy(r / i), "oh_divided")
            p.add_mistake(tidy(r + i), "oh_added")
            if d["milli"]:
                p.add_mistake(tidy(r * i * 1000), "oh_forgot_milli")
        elif form == "resistance":
            p.add_mistake(tidy(u * i), "oh_multiplied")
            p.add_mistake(tidy(i / u), "oh_upside_down")
            if d["milli"]:
                p.add_mistake(tidy(u / (i * 1000)), "oh_forgot_milli")
        elif form == "power":
            p.add_mistake(tidy(u + i), "oh_added")
            p.add_mistake(tidy(u / i), "oh_divided")
        else:
            p.add_mistake(tidy(u * r), "oh_power_u_times_r")
            p.add_mistake(i, "oh_stopped_at_current")

    # ---- homework help ----------------------------------------------------
    def problem_for(self, data):
        """"How do you work out the current when U is 9 volts and R is 3 ohms?"
        – data: {"find": "i", "u": 9, "r": 3} (in base units; "milli": True
        when the current was said in mA)."""
        find = data.get("find")
        u, r, i = data.get("u"), data.get("r"), data.get("i")
        milli = bool(data.get("milli"))
        try:
            if find == "i" and u is not None and r:
                p = self.build("current", r, u / r, milli=milli)
            elif find == "u" and r is not None and i is not None:
                p = self.build("voltage", r, i, milli=milli)
            elif find == "r" and u is not None and i:
                p = self.build("resistance", tidy(u / i), i, milli=milli)
            elif find == "p" and u is not None and i is not None:
                p = self.build("power", tidy(u / i) if i else 0, i, milli=milli)
            elif find == "p" and u is not None and r:
                p = self.build("power_from_ur", r, u / r, milli=milli)
            else:
                return None
        except (ZeroDivisionError, TypeError):
            return None
        # the values as they were said, not as worked back
        p.data.update({k: tidy(v) for k, v in (("u", u), ("r", r), ("i", i)) if v is not None})
        return p

    # ---- answers --------------------------------------------------------
    def check(self, problem, answer):
        verdict = super().check(problem, answer)
        if (not verdict.right and answer is not None and getattr(answer, "unit", "?") is None
                and problem.data.get("milli") and problem.data.get("unit") == "A"
                and Engine.check(self, problem, tidy(float(answer) / 1000)).right):
            # "250" for 0.25 A: right in milliamperes, but the unit wasn't said
            return Check(Verdict.NEARLY, "oh_say_milli")
        return verdict
