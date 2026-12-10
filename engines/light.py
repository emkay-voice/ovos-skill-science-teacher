"""Light and shadow – for the youngest.

Light goes straight ahead. Some things let it all through, so you can see
through them (a window); some let a little through (baking paper); and some
stop it, so there is a shadow behind them (a book). The shadow is always on
the side away from the lamp.

The board draws a lamp, the thing and a wall: the light on the wall bright,
dim or gone – or the thing's shadow on the floor – when the answer is given.

Knobs:

* ``forms`` – ``through`` (does light go through baking paper?) and
  ``shadow`` (the lamp is on the left – which side is the shadow on?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

from ..tables import load

FORMS = ["through", "shadow"]
THROUGH = ["through", "a_little", "not_through"]
SIDES = ["left", "right"]


def light() -> dict:
    return load("light")


class Light(Engine):
    id = "light"
    grade_from, grade_to = "g1", "g6"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["through"], choices=FORMS)]

    def make(self, params, rng):
        if rng.choice(params["forms"]) == "shadow":
            solid = sorted(t for t, v in light().items() if v["light"] == "not_through")
            return self.shadow(rng.choice(solid), rng.choice(SIDES))
        return self.through(rng.choice(sorted(light())))

    def through(self, item):
        answer = light()[item]["light"]
        data = {"item": item, "choices": THROUGH, "answer": answer}
        p = Problem(question="li_through", data=data, answer=answer, kind=CHOICE, choices=THROUGH,
                    steps=[Step(f"li_{answer}", data)], hints=[Step("hint_li_through", data)],
                    display=f"☀ → {item} → ?",
                    drawing={"kind": "light", "item": item, "light": answer, "calc": {"value": 0}})
        for other in THROUGH:
            if other != answer:
                p.add_mistake(other, "li_think_window")
        return p

    def shadow(self, item, side):
        answer = "right" if side == "left" else "left"
        data = {"item": item, "side": side, "choices": SIDES, "answer": answer}
        p = Problem(question="li_shadow", data=data, answer=answer, kind=CHOICE, choices=SIDES,
                    steps=[Step("li_shadow_why", data)], hints=[Step("hint_li_shadow", data)],
                    display=f"☀ {side} → ?",
                    drawing={"kind": "shadow", "item": item, "side": side, "calc": {"value": 0}})
        p.add_mistake(side, "li_shadow_same_side")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Does light go through baking paper?" – {"item": "baking_paper"}."""
        if data.get("item") in light():
            return self.through(data["item"])
        return None
