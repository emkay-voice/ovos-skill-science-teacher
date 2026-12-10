"""Magnetism: what a magnet pulls on, and what poles do to each other.

Only a few metals are magnetic at room temperature – iron (and so steel),
nickel and cobalt (``data/magnetic.yaml``). Aluminium, copper, gold and
silver aren't, however shiny – a favourite surprise. Two magnets: opposite
poles attract, the same poles push each other away. And a compass needle's
north pole points north – because the Earth's magnetic south pole is up there.

The board draws a horseshoe magnet with the thing beside it – pulled in or
left alone – or two bar magnets with their poles and arrows.

Knobs:

* ``forms`` – ``attracts`` (does a magnet pull on a copper coin?), ``poles``
  (north and south: attract or repel?) and ``compass`` (where does the
  compass needle's north point?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..tables import load

FORMS = ["attracts", "poles", "compass"]
POLES = [("n", "s"), ("s", "n"), ("n", "n"), ("s", "s")]


def magnetic() -> dict:
    return load("magnetic")


class Magnetism(Engine):
    id = "magnetism"
    grade_from, grade_to = "g2", "a"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["attracts"], choices=FORMS)]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "poles":
            return self.poles(*rng.choice(POLES))
        if form == "compass":
            return self.compass()
        pulled = rng.random() < 0.5
        return self.attracts(rng.choice(sorted(m for m, v in magnetic().items() if v["magnetic"] is pulled)))

    def attracts(self, thing):
        answer = "attracted" if magnetic()[thing]["magnetic"] else "not_attracted"
        metal = magnetic()[thing]["metal"]
        data = {"material_m": thing, "choices": ["attracted", "not_attracted"], "answer": answer}
        why = f"mg_{answer}" + ("_metal" if answer == "not_attracted" and metal else "")
        p = Problem(question="mg_attracts", data=data, answer=answer, kind=CHOICE,
                    choices=["attracted", "not_attracted"], steps=[Step(why, data)],
                    hints=[Step("hint_mg_metals", data)], display="? ← N S",
                    drawing={"kind": "magnet", "thing": thing, "pulled": answer == "attracted",
                             "calc": {"value": 0}})
        p.add_mistake("attracted" if answer == "not_attracted" else "not_attracted",
                      "mg_not_all_metals" if metal and answer == "not_attracted" else "mg_attracted_wrong")
        return p

    def poles(self, a, b):
        answer = "attract" if a != b else "repel"
        data = {"pole_a": a, "pole_b": b, "choices": ["attract", "repel"], "answer": answer}
        p = Problem(question="mg_poles", data=data, answer=answer, kind=CHOICE, choices=["attract", "repel"],
                    steps=[Step(f"mg_poles_{answer}", data)], hints=[Step("hint_mg_poles", data)],
                    display=f"{a.upper()} – {b.upper()}: ?",
                    drawing={"kind": "poles", "a": a, "b": b, "attract": answer == "attract", "calc": {"value": 0}})
        p.add_mistake("repel" if answer == "attract" else "attract", "mg_poles_swapped")
        return p

    def compass(self):
        choices = ["north", "south", "east"]
        data = {"choices": choices, "answer": "north"}
        p = Problem(question="mg_compass", data=data, answer="north", kind=CHOICE, choices=choices,
                    steps=[Step("mg_compass_why", data)], hints=[Step("hint_mg_compass", data)],
                    display="N ?", drawing={"kind": "compass", "calc": {"value": 0}})
        p.add_mistake("south", "mg_compass_south")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Is copper magnetic?" – {"material_m": "copper"}."""
        if data.get("material_m") in magnetic():
            return self.attracts(data["material_m"])
        return None
