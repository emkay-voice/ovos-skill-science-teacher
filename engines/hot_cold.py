"""Hot and cold: which of two everyday things is warmer – for the youngest.

Two things from ``data/warmth.yaml`` – a snowball and a cup of cocoa, the
freezer and the living room – and the question which is warmer, or which is
colder. The answer says how warm each one is, roughly, so the degrees come
in by themselves. The board draws two thermometers, filled when the answer
is given.

Knobs:

* ``forms`` – ``warmer`` and ``colder``.

Two things are only compared when they are at least 15 degrees apart, so
the answer is clear without a thermometer.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..tables import load

FORMS = ["warmer", "colder"]
APART = 15


def warmth() -> dict:
    return load("warmth")


def pairs():
    things = sorted(warmth())
    return [(a, b) for a in things for b in things if a < b and abs(warmth()[a]["c"] - warmth()[b]["c"]) >= APART]


class HotCold(Engine):
    id = "hot_cold"
    grade_from, grade_to = "g1", "g6"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["warmer"], choices=FORMS)]

    def make(self, params, rng):
        a, b = rng.choice(pairs())
        if rng.random() < 0.5:
            a, b = b, a
        return self.compare(a, b, rng.choice(params["forms"]))

    def compare(self, a, b, form="warmer"):
        ca, cb = warmth()[a]["c"], warmth()[b]["c"]
        warm, cold = (a, b) if ca > cb else (b, a)
        answer = warm if form == "warmer" else cold
        data = {"item": a, "item_2": b, "warm": warm, "cold": cold, "t_warm": warmth()[warm]["c"],
                "t_cold": warmth()[cold]["c"], "choices": [a, b], "answer": answer}
        p = Problem(question=f"hc_{form}", data=data, answer=answer, kind=CHOICE, choices=[a, b],
                    steps=[Step(f"hc_{form}_why", data)], hints=[Step("hint_hc", data)],
                    display=f"{a} ? {b}",
                    drawing={"kind": "warmth", "a": a, "b": b, "ca": ca, "cb": cb, "calc": {"value": 0}})
        p.add_mistake(cold if answer == warm else warm, f"hc_{form}_swapped")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"What is warmer, tea or bath water?" – {"item", "item_2", "form"}."""
        a, b = data.get("item"), data.get("item_2")
        if a in warmth() and b in warmth() and a != b and warmth()[a]["c"] != warmth()[b]["c"]:
            return self.compare(a, b, data.get("form") or "warmer")
        return None
