"""Chemical reactions: is something new made, or does the stuff stay the same?

In a chemical reaction the atoms swap partners and new substances are made –
rust from iron, bubbles of carbon dioxide from baking soda and vinegar, a
cooked egg that can never be raw again. When ice melts, water boils or sugar
dissolves, nothing new is made: the stuff is the same, only its state or
place has changed. Everyday changes and why are in ``data/reactions.yaml``.

The board draws the particles before and after: in a reaction they come out
as new, different molecules; otherwise the same ones, only moved about.

Knobs:

* ``forms`` – ``reaction`` (is it a chemical reaction?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..tables import load

FORMS = ["reaction"]
CHOICES = ["reaction", "no_reaction"]


def reactions() -> dict:
    return load("reactions")


class Reactions(Engine):
    id = "reactions"
    grade_from, grade_to = "g6", "a"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["reaction"], choices=FORMS)]

    def make(self, params, rng):
        return self.reaction(rng.choice(sorted(reactions())))

    def reaction(self, item):
        answer = "reaction" if reactions()[item]["reaction"] else "no_reaction"
        data = {"item": item, "choices": CHOICES, "answer": answer}
        p = Problem(question="rc_reaction", data=data, answer=answer, kind=CHOICE, choices=CHOICES,
                    steps=[Step(f"rc_why_{item}", data)], hints=[Step("hint_rc", data)], display=f"{item} → ?",
                    drawing={"kind": "reaction", "item": item, "reaction": answer == "reaction",
                             "calc": {"value": 0}})
        p.add_mistake("no_reaction" if answer == "reaction" else "reaction",
                      "rc_not_new" if answer == "reaction" else "rc_only_state")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Is rusting a chemical reaction?" – {"item": "iron_rusting"}."""
        if data.get("item") in reactions():
            return self.reaction(data["item"])
        return None
