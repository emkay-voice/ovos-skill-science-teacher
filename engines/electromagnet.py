"""The electromagnet: a magnet you can switch on and off.

A wire wound round an iron nail becomes a magnet when a current goes through
it – and stops being one when the current is switched off. It gets stronger
with more turns of wire, with more current, and with an iron core rather than
none. Electromagnets are in cranes at the scrapyard, in doorbells, and in
every electric motor.

The board draws the electromagnets – the nail, the turns of wire and the
battery – and, when the answer is given, how many paper clips each one holds.

Knobs:

* ``forms`` – ``stronger`` (which of two is stronger?), ``weaker`` (which is
  weaker?) and ``off`` (the current is switched off – does it still hold the
  paper clips?).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

FORMS = ["stronger", "weaker", "off"]
#: what makes it stronger: (the stronger choice, the weaker choice)
PROPS = {"turns": ("more_turns", "fewer_turns"), "current": ("more_current", "less_current"),
         "core": ("iron_core", "no_core")}
OFF = ["still_holds", "lets_go"]


class Electromagnet(Engine):
    id = "electromagnet"
    grade_from, grade_to = "g5", "a"
    voice_fit = BOTH
    params = [Param("forms", "list", default=["stronger"], choices=FORMS)]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "off":
            return self.off()
        return self.compare(rng.choice(sorted(PROPS)), form)

    def compare(self, prop, form="stronger"):
        strong, weak = PROPS[prop]
        choices = [strong, weak]
        answer = strong if form == "stronger" else weak
        data = {"prop": prop, "choices": choices, "answer": answer}
        p = Problem(question=f"em_{form}_{prop}", data=data, answer=answer, kind=CHOICE, choices=choices,
                    steps=[Step(f"em_why_{prop}", data)], hints=[Step("hint_em_stronger", data)],
                    display="⚡ ? ⚡",
                    drawing={"kind": "electromagnet", "prop": prop, "calc": {"value": 0}})
        p.add_mistake(weak if answer == strong else strong, "em_swapped")
        return p

    def off(self):
        data = {"choices": OFF, "answer": "lets_go"}
        p = Problem(question="em_off", data=data, answer="lets_go", kind=CHOICE, choices=OFF,
                    steps=[Step("em_why_off", data)], hints=[Step("hint_em_off", data)], display="⚡ off → ?",
                    drawing={"kind": "electromagnet", "prop": "off", "calc": {"value": 0}})
        p.add_mistake("still_holds", "em_off_stays")
        return p
