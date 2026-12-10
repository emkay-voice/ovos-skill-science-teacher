"""The pH scale: acid, neutral or base – and how much more acidic?

The pH scale goes from 0 to 14: under 7 is acidic, 7 is neutral (pure
water), over 7 is basic. The everyday things are from the kitchen, with
NOAA's values (``data/ph.yaml``). Every problem is drawn as the scale in the
red cabbage's colours – red for strong acids, purple at neutral, green and
yellow for strong bases – with the things on it.

Knobs:

* ``forms`` – ``number`` (pH 3: acid, neutral or base?), ``thing`` (is
  vinegar an acid?), ``more_acidic`` (lemon juice or milk?) and ``times``
  (pH 3 and pH 5: how many times more acidic? – every step on the scale is
  ten times).

Typical mistakes: acid and base swapped, a higher pH taken for more acidic,
and the difference said instead of the ten-times.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from ..tables import ph, ph_kind

FORMS = ["number", "thing", "more_acidic", "times"]
KINDS = ["acid", "neutral", "base"]
#: things whose kind is clear enough to ask (milk and seawater are only nearly neutral)
CLEAR = ["lemon_juice", "vinegar", "soda", "black_coffee", "pure_water", "baking_soda"]


class PhScale(Engine):
    id = "ph_scale"
    grade_from, grade_to = "g5", "a"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["number"], choices=FORMS)]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "number":
            return self.number(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 7]))
        if form == "thing":
            return self.thing(rng.choice(CLEAR))
        if form == "more_acidic":
            while True:
                a, b = rng.sample(list(ph()), 2)
                if ph()[a]["ph"] != ph()[b]["ph"]:
                    return self.more_acidic(a, b)
        low = rng.choice([1, 2, 3, 4, 5, 6])
        return self.times(low, low + rng.choice([1, 2, 3]))

    def number(self, value):
        kind = ph_kind(value)
        data = {"ph": value, "choices": list(KINDS), "answer": kind}
        p = Problem(question="ph_number", data=data, answer=kind, kind=CHOICE, choices=list(KINDS),
                    steps=[Step(f"ph_rule_{kind}", data)], hints=[Step("hint_ph_seven", data)],
                    display=f"pH {value}: ?", drawing={"kind": "ph", "marks": [["", value]], "calc": {"value": 0}})
        self._swapped(p, kind)
        return p

    def thing(self, tid):
        value = ph()[tid]["ph"]
        kind = ph_kind(value)
        data = {"thing_ph": tid, "ph": value, "choices": list(KINDS), "answer": kind}
        p = Problem(question="ph_thing", data=data, answer=kind, kind=CHOICE, choices=list(KINDS),
                    steps=[Step("ph_thing_value", data), Step(f"ph_rule_{kind}", data)],
                    hints=[Step("hint_ph_taste", data), Step("hint_ph_seven", data)], display="pH ?",
                    drawing={"kind": "ph", "marks": [[tid, value]], "calc": {"value": 0}})
        self._swapped(p, kind)
        return p

    def more_acidic(self, a, b):
        pa, pb = ph()[a]["ph"], ph()[b]["ph"]
        answer = a if pa < pb else b
        data = {"thing_ph": a, "thing_ph_2": b, "ph": pa, "ph_2": pb, "choices": [a, b], "answer": answer,
                "lower": answer, "lower_ph": min(pa, pb)}
        p = Problem(question="ph_more_acidic", data=data, answer=answer, kind=CHOICE, choices=[a, b],
                    steps=[Step("ph_both_values", data), Step("ph_lower_is_more_acidic", data)],
                    hints=[Step("hint_ph_lower", data)], display="pH ? < ?",
                    drawing={"kind": "ph", "marks": [[a, pa], [b, pb]], "calc": {"value": 0}})
        p.add_mistake(b if answer == a else a, "ph_higher_is_not_more_acidic")
        return p

    def times(self, low, high):
        diff = high - low
        answer = 10 ** diff
        data = {"ph": low, "ph_2": high, "diff": diff, "answer": answer}
        p = Problem(question="ph_times", data=data, answer=answer, kind=NUMBER,
                    steps=[Step("ph_times_rule", data),
                           Step("ph_times_calc", data, ask=answer, ask_key="ph_times_calc")],
                    hints=[Step("hint_ph_ten", data)], display=f"pH {low} / pH {high}: ? ×",
                    drawing={"kind": "ph", "marks": [["", low], ["", high]], "calc": {"value": 1}})
        p.add_mistake(diff, "ph_difference")
        if diff * 10 != answer:
            p.add_mistake(diff * 10, "ph_times_ten")
        return p

    @staticmethod
    def _swapped(p, kind):
        if kind != "neutral":
            p.add_mistake("base" if kind == "acid" else "acid", "ph_swapped")

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Is vinegar an acid?" – {"thing_ph": "vinegar"}; "is pH 9 acidic?" – {"ph": 9}."""
        if data.get("thing_ph") in ph():
            return self.thing(data["thing_ph"])
        value = data.get("ph")
        if isinstance(value, (int, float)) and 0 <= value <= 14:
            return self.number(value)
        return None
