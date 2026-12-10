"""Half-life: how much of a radioactive substance is left.

In one half-life, half of the atoms decay – whatever is left, half of it
decays in the next. So after n half-lives a start amount N is N : 2ⁿ. The
board draws a bar halved once for every half-life, with the years along it.

Knobs:

* ``forms`` – ``halvings`` (how much is left after 3 half-lives?) and
  ``years`` (the half-life is 30 years – how much is left after 90 years?
  First how many half-lives, then halve).

Typical mistakes: halving only once, dividing by twice the number of
half-lives, and taking half away each time from the start amount.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..units import tidy

FORMS = ["halvings", "years"]
STARTS = [800, 400, 1600, 3200, 640, 4800, 160]
HALF_LIVES = [5, 8, 10, 30, 100, 1000]


class HalfLife(Engine):
    id = "half_life"
    grade_from, grade_to = "g9", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [Param("forms", "list", default=["halvings"], choices=FORMS)]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        n = rng.choice([2, 3, 4])
        start = rng.choice(STARTS)
        return self.left(start, n, rng.choice(HALF_LIVES) if form == "years" else None)

    def left(self, start, n, half_life=None):
        answer = tidy(start / 2 ** n)
        amounts = [tidy(start / 2 ** k) for k in range(n + 1)]
        data = {"start": start, "n": n, "answer": answer, "amounts": " → ".join(str(a) for a in amounts),
                "two_n": 2 ** n}
        steps = []
        if half_life:
            data.update({"half_life": half_life, "years": half_life * n})
            steps.append(Step("hl_how_many", data, ask=n, ask_key="hl_how_many"))
        steps += [Step("hl_rule", data), Step("hl_calc", data, ask=answer, ask_key="hl_calc")]
        question = "hl_years" if half_life else "hl_halvings"
        shown = (f"{start} g, t½ = {half_life}, t = {half_life * n} → ? g" if half_life
                 else f"{start} g : 2{'⁰¹²³⁴⁵'[n]} = ?")
        p = Problem(question=question, data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_hl_halve", data)], display=shown,
                    drawing={"kind": "decay", "start": start, "n": n, "half_life": half_life, "answer": answer,
                             "calc": {"value": len(steps) - 1}})
        wrongs = [(tidy(start / 2), "hl_halved_once"), (tidy(start / (2 * n)), "hl_divided_by_twice"),
                  (tidy(start - start / 2 * n), "hl_took_half_each_time")]
        for wrong, name in wrongs:
            if wrong != answer and wrong >= 0:
                p.add_mistake(wrong, name)
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"How much is left of 800 grams after 3 half-lives?" – {"start": 800, "n": 3}."""
        n = data.get("n")
        if data.get("start") and n and float(n).is_integer() and 1 <= n <= 10:
            return self.left(tidy(data["start"]), int(n))
        return None
