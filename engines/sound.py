"""Sound: deep and high – for the youngest.

A sound is something shaking the air. Big, long, thick and heavy things
shake slowly and sound deep; small, short and thin things shake fast and
sound high. A big drum booms, a small drum ticks.

The board draws the two things, big and small, and when the answer is given
the slow, wide wave of the deep one and the quick, tight wave of the high one.

Knobs:

* ``forms`` – ``deeper`` (which sounds deepest?) and ``higher`` (which
  sounds highest?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

FORMS = ["deeper", "higher"]
#: (the one that sounds deeper, the one that sounds higher, why) – bigger, longer, thicker
#: and heavier things vibrate more slowly; when you blow over a bottle, it is the air in it
#: that vibrates, so the bottle with more air (less water) sounds deeper
PAIRS = [("big_drum", "small_drum", "bigger"), ("long_string", "short_string", "longer"),
         ("thick_string", "thin_string", "thicker"), ("big_bell", "small_bell", "bigger"),
         ("bottle_little_water", "bottle_much_water", "more_air")]


class Sound(Engine):
    id = "sound"
    grade_from, grade_to = "g1", "g6"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["deeper"], choices=FORMS)]

    def make(self, params, rng):
        deep, high, _ = rng.choice(PAIRS)
        first, second = (deep, high) if rng.random() < 0.5 else (high, deep)
        return self.compare(first, second, rng.choice(params["forms"]))

    def compare(self, a, b, form="deeper"):
        deep, high, why = next(p for p in PAIRS if {p[0], p[1]} == {a, b})
        answer = deep if form == "deeper" else high
        data = {"item": a, "item_2": b, "deep": deep, "high": high, "choices": [a, b], "answer": answer}
        p = Problem(question=f"so_{form}", data=data, answer=answer, kind=CHOICE, choices=[a, b],
                    steps=[Step(f"so_why_{why}", data)], hints=[Step("hint_so", data)],
                    display=f"{a} ? {b}",
                    drawing={"kind": "sound", "a": a, "b": b, "deep": deep, "calc": {"value": 0}})
        p.add_mistake(high if answer == deep else deep, "so_swapped")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Which sounds deeper, a big drum or a small drum?" – {"item", "item_2", "form"}."""
        a, b = data.get("item"), data.get("item_2")
        if any({p[0], p[1]} == {a, b} for p in PAIRS):
            return self.compare(a, b, data.get("form") or "deeper")
        return None
