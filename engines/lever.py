"""The lever: a seesaw, a crowbar and why a long arm makes it easier.

A lever balances when weight times distance is the same on both sides:
m₁ · a₁ = m₂ · a₂ (with forces: F₁ · a₁ = F₂ · a₂). The heavier one sits
closer to the middle; a long arm turns a small push into a big force.

The board draws the beam on its pivot, a weight on each side at its distance,
and tips the beam until it balances.

Knobs:

* ``forms`` – ``seesaw`` (closer, further out or just as far – from 4th
  grade), ``seesaw_distance`` (where must dad sit?) and ``force`` (how
  much force does the crowbar give?).
* ``units`` – the unit must be said with the answer.

Typical mistakes: the heavier one further out, the fraction upside down,
and the lengths swapped.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["seesaw", "seesaw_distance", "force"]
#: (kg on the left, metres out, kg on the right) – the right distance comes out nicely
SEESAWS = [(30, 3, 60), (40, 1.5, 30), (20, 3, 30), (25, 3, 50), (60, 1.5, 30), (30, 2, 40), (50, 1.2, 40),
           (20, 2, 20), (35, 4, 70), (45, 2, 30)]
#: (push in N, long arm in m, short arm in m)
CROWBARS = [(100, 1.2, 0.2), (200, 1.5, 0.3), (50, 2, 0.1), (300, 0.8, 0.2), (150, 1.2, 0.3), (80, 1.5, 0.1)]
CHOICES = ["closer", "further", "same_distance"]


class Lever(UnitCheck, Engine):
    id = "lever"
    grade_from, grade_to = "g4", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["seesaw"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "force":
            return self.force(*rng.choice(CROWBARS), params["units"])
        m1, a1, m2 = rng.choice(SEESAWS)
        if form == "seesaw":
            return self.seesaw(m1, m2)
        return self.seesaw_distance(m1, a1, m2, params["units"])

    def seesaw(self, m1, m2):
        answer = "closer" if m2 > m1 else "further" if m2 < m1 else "same_distance"
        data = {"m1": m1, "m2": m2, "choices": CHOICES, "answer": answer}
        p = Problem(question="lv_seesaw", data=data, answer=answer, kind=CHOICE, choices=CHOICES,
                    steps=[Step(f"lv_seesaw_{answer}", data)], hints=[Step("hint_lv_seesaw", data)],
                    display=f"{m1} kg ⟂ {m2} kg",
                    drawing={"kind": "lever", "m1": m1, "m2": m2, "a1": 2, "a2": tidy(m1 * 2 / m2), "choice": True,
                             "calc": {"value": 0}})
        if answer != "same_distance":
            p.add_mistake("further" if answer == "closer" else "closer", "lv_heavier_further")
        return p

    def seesaw_distance(self, m1, a1, m2, units=False):
        a2 = tidy(m1 * a1 / m2)
        data = {"m1": m1, "a1": a1, "m2": m2, "a2": a2, "left": tidy(m1 * a1), "answer": a2, "unit": "m",
                "units": units}
        steps = [Step("lv_rule", data), Step("lv_left", data, ask=data["left"], ask_key="lv_left"),
                 Step("lv_calc_distance", data, ask=a2, ask_key="lv_calc_distance")]
        p = Problem(question="lv_seesaw_distance", data=data, answer=a2, kind=NUMBER, steps=steps,
                    hints=[Step("hint_lv_balance", data)], display=f"{m1} kg · {a1} m = {m2} kg · ?",
                    drawing={"kind": "lever", "m1": m1, "m2": m2, "a1": a1, "a2": a2, "calc": {"value": 2}})
        wrong = tidy(m2 * a1 / m1)
        if wrong != a2:
            p.add_mistake(wrong, "lv_upside_down")
        return p

    def force(self, f1, long, short, units=False):
        f2 = tidy(f1 * long / short)
        data = {"f1": f1, "long": long, "short": short, "left": tidy(f1 * long), "answer": f2, "unit": "N",
                "units": units}
        steps = [Step("lv_rule_force", data), Step("lv_left_force", data, ask=data["left"], ask_key="lv_left_force"),
                 Step("lv_calc_force", data, ask=f2, ask_key="lv_calc_force")]
        p = Problem(question="lv_force", data=data, answer=f2, kind=NUMBER, steps=steps,
                    hints=[Step("hint_lv_balance", data)], display=f"{f1} N · {long} m = ? · {short} m",
                    drawing={"kind": "lever", "f1": f1, "long": long, "short": short, "answer": f2,
                             "calc": {"value": 2}})
        p.add_mistake(tidy(f1 * short / long), "lv_lengths_swapped")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Where must 40 kilos sit on the seesaw, if 30 kilos sit 2 metres out?" – {"m1", "a1", "m2"}."""
        if data.get("m1") and data.get("a1") and data.get("m2"):
            return self.seesaw_distance(tidy(data["m1"]), tidy(data["a1"]), tidy(data["m2"]), units=True)
        return None
