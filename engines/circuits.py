"""Circuits: two lamps or resistors in series and in parallel.

In series there is one way round: the same current goes through both, the
resistances add up (R = R₁ + R₂), and if one lamp breaks, the other goes out.
In parallel each has its own way: if one breaks, the other stays lit, and the
total resistance is smaller than either – for two, product over sum:
R = R₁ · R₂ : (R₁ + R₂).

The board draws the battery and the two lamps or resistors – in one loop, or
side by side on two branches – with the broken lamp crossed out and the
others lit when the answer is given.

Knobs:

* ``forms`` – ``broken`` (one lamp breaks: does the other stay lit? – from
  4th grade), ``series`` (the total resistance in series), ``parallel`` (in
  parallel, product over sum) and ``series_current`` (the total first, then
  Ohm's law).
* ``units`` – the unit must be said with the answer.

Typical mistakes: multiplying in series, adding in parallel, forgetting to
divide by the sum, and using only one of the resistors.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["broken", "series", "parallel", "series_current"]
LAYOUTS = ["series", "parallel"]
BROKEN = ["goes_out", "stays_lit"]
#: (R₁, R₂) in ohm
SERIES = [(4, 2), (3, 6), (10, 5), (8, 4), (2, 7), (12, 6), (5, 15), (20, 10)]
#: (R₁, R₂) in ohm – product over sum comes out whole, and never 1
PARALLEL = [(6, 3), (4, 4), (12, 6), (10, 10), (12, 4), (30, 6), (20, 5), (6, 12), (8, 8), (18, 9)]
#: (U in volt, R₁, R₂) – the current comes out whole, and never 1 ampere
SERIES_CURRENT = [(12, 4, 2), (24, 5, 3), (18, 4, 2), (20, 6, 4), (15, 2, 3), (30, 4, 6), (36, 7, 5), (16, 3, 5)]


class Circuits(UnitCheck, Engine):
    id = "circuits"
    grade_from, grade_to = "g4", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["broken"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        units = params["units"]
        if form == "broken":
            return self.broken(rng.choice(LAYOUTS))
        if form == "series":
            return self.series(*rng.choice(SERIES), units)
        if form == "parallel":
            return self.parallel(*rng.choice(PARALLEL), units)
        return self.series_current(*rng.choice(SERIES_CURRENT), units)

    def broken(self, layout):
        answer = "goes_out" if layout == "series" else "stays_lit"
        data = {"layout": layout, "choices": BROKEN, "answer": answer}
        p = Problem(question=f"cc_broken_{layout}", data=data, answer=answer, kind=CHOICE, choices=BROKEN,
                    steps=[Step(f"cc_broken_{layout}_why", data)], hints=[Step("hint_cc_broken", data)],
                    display=f"{layout}: ✗ → ?",
                    drawing={"kind": "circuits", "layout": layout, "broken": True, "calc": {"value": 0}})
        p.add_mistake("stays_lit" if answer == "goes_out" else "goes_out", "cc_broken_swapped")
        return p

    def _drawing(self, layout, data, value_step):
        return {"kind": "circuits", "layout": layout, "r1": data["r1"], "r2": data["r2"], "u": data.get("u"),
                "answer": data["answer"], "unit": data["unit"], "calc": {"value": value_step}}

    def series(self, r1, r2, units=False):
        r = tidy(r1 + r2)
        data = {"r1": r1, "r2": r2, "answer": r, "unit": "Ω", "units": units}
        steps = [Step("cc_rule_series", data), Step("cc_calc_series", data, ask=r, ask_key="cc_calc_series")]
        p = Problem(question="cc_series", data=data, answer=r, kind=NUMBER, steps=steps,
                    hints=[Step("hint_cc_series", data)], display=f"R = {r1} Ω + {r2} Ω = ?",
                    drawing=self._drawing("series", data, 1))
        p.add_mistake(tidy(r1 * r2), "cc_multiplied")
        par = tidy(r1 * r2 / (r1 + r2))
        if par != r:
            p.add_mistake(par, "cc_used_parallel")
        return p

    def parallel(self, r1, r2, units=False):
        r = tidy(r1 * r2 / (r1 + r2))
        data = {"r1": r1, "r2": r2, "product": tidy(r1 * r2), "sum": tidy(r1 + r2), "answer": r, "unit": "Ω",
                "units": units}
        steps = [Step("cc_rule_parallel", data),
                 Step("cc_product", data, ask=data["product"], ask_key="cc_product"),
                 Step("cc_sum", data, ask=data["sum"], ask_key="cc_sum"),
                 Step("cc_calc_parallel", data, ask=r, ask_key="cc_calc_parallel")]
        p = Problem(question="cc_parallel", data=data, answer=r, kind=NUMBER, steps=steps,
                    hints=[Step("hint_cc_parallel", data)], display=f"R = {r1} · {r2} : ({r1} + {r2}) = ?",
                    drawing=self._drawing("parallel", data, 3))
        p.add_mistake(data["sum"], "cc_added")
        p.add_mistake(data["product"], "cc_forgot_divide")
        return p

    def series_current(self, u, r1, r2, units=False):
        r = tidy(r1 + r2)
        i = tidy(u / r)
        data = {"u": u, "r1": r1, "r2": r2, "r": r, "answer": i, "unit": "A", "units": units}
        steps = [Step("cc_rule_series", data), Step("cc_total", data, ask=r, ask_key="cc_total"),
                 Step("cc_calc_current", data, ask=i, ask_key="cc_calc_current")]
        p = Problem(question="cc_series_current", data=data, answer=i, kind=NUMBER, steps=steps,
                    hints=[Step("hint_cc_series", data)], display=f"I = {u} V : ({r1} Ω + {r2} Ω) = ?",
                    drawing=self._drawing("series", data, 2))
        one = tidy(u / r1)
        if one != i:
            p.add_mistake(one, "cc_one_resistor")
        p.add_mistake(tidy(u * r), "cc_multiplied_u")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What is the total resistance of 6 ohm and 3 ohm in parallel?" – {"layout", "r1", "r2"}
        (and "u" for the current in series)."""
        r1, r2 = data.get("r1"), data.get("r2")
        if not (r1 and r2):
            return None
        if data.get("layout") == "parallel":
            return self.parallel(tidy(r1), tidy(r2), units=True)
        if data.get("u"):
            return self.series_current(tidy(data["u"]), tidy(r1), tidy(r2), units=True)
        return self.series(tidy(r1), tidy(r2), units=True)
