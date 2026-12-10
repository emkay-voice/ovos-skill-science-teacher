"""Solid, liquid or gas – and what happens when things get warm or cold.

Everything is solid, liquid or gas: a solid keeps its shape, a liquid flows
and takes the shape of the glass, a gas spreads out everywhere. And it can
change: ice melts when it gets warm, water freezes in the freezer, water
turns to steam when it boils, and steam turns back into drops on a cold lid.

The board draws the three states side by side – the little particles tight
in a solid, close but tumbling in a liquid, far apart in a gas – and lights
up the answer when it is given.

Knobs:

* ``forms`` – ``state`` (is juice solid, liquid or a gas?) and ``change``
  (what does an ice cube become when it gets warm?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..tables import load

FORMS = ["state", "change"]
STATES = ["solid", "liquid", "gas"]
#: (thing, what happens to it, what it becomes, the change's name)
CHANGES = [("ice_cube", "warm", "liquid", "melts"), ("chocolate", "sun", "liquid", "melts"),
           ("butter", "pan", "liquid", "melts"), ("water", "freezer", "solid", "freezes"),
           ("juice", "freezer", "solid", "freezes"), ("water", "boil", "gas", "boils"),
           ("steam", "lid", "liquid", "condenses")]


def states() -> dict:
    return load("states")


class States(Engine):
    id = "states"
    grade_from, grade_to = "g1", "g6"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["state"], choices=FORMS)]

    def make(self, params, rng):
        if rng.choice(params["forms"]) == "change":
            return self.change(*rng.choice(CHANGES))
        return self.state(rng.choice(sorted(states())))

    def _problem(self, question, data, answer, step, drawing, mistake):
        data.update({"choices": STATES, "answer": answer})
        p = Problem(question=question, data=data, answer=answer, kind=CHOICE, choices=STATES,
                    steps=[Step(step, data)], hints=[Step("hint_st", data)], display=f"{data['item']}: ?",
                    drawing={"kind": "states", "item": data["item"], "answer": answer, **drawing,
                             "calc": {"value": 0}})
        for other in STATES:
            if other != answer:
                p.add_mistake(other, mistake)
        return p

    def state(self, item):
        answer = states()[item]["state"]
        return self._problem("st_state", {"item": item}, answer, f"st_is_{answer}", {}, "st_think_shape")

    def change(self, item, how, answer, name):
        return self._problem(f"st_{how}", {"item": item, "how": how}, answer, f"st_{name}",
                             {"from": states()[item]["state"]}, f"st_{name}_wrong")

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Is steam a gas?" – {"item": "steam"}."""
        if data.get("item") in states():
            return self.state(data["item"])
        return None
