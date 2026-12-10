"""The Science Teacher's own sessions, on teacher-core's Session.

* :class:`Explain` – a concept explained with a picture in your head, at the
  learner's level, then an example worked through or an experiment, if they
  want one.
* :class:`Experiment` – guess → do → see → explain, with things from the
  kitchen. Nothing is right or wrong in a guess; what happened is explained
  either way, and nothing is kept.

"Explain it simpler" and "more technical" are teacher-core's: they work in
both, and in teacher-core's lessons too (its session_command).
"""
from ovos_teacher_core import explain as core
from ovos_teacher_core.engine import CHOICE, TEXT, Problem
from ovos_teacher_core.explain import sentences
from ovos_teacher_core.lesson import Session

from . import explain
from .tables import load


STAGES = ["guess", "do", "see", "explain"]


def experiments() -> dict:
    return load("experiments")["experiments"]


def experiment_for(concept: str):
    """The experiment that shows a concept, if there is one."""
    return next((eid for eid, e in experiments().items() if e["concept"] == concept), None)


class _Said(Session):
    """A few helpers the two sessions share."""

    def paragraph(self, key, data=None):
        """Say a long line sentence by sentence, each written on the board as it is said."""
        said, written = self.r.pair(key, data)
        for s in sentences(said):
            self._emit((s, s))

    def wait_ready(self, line):
        """Say ``line`` and wait for anything at all – "færdig", "ja", "okay"."""
        kind, value = yield from self.ask(line, Problem(question="ready", data={}, answer="", kind=TEXT))
        return kind, value

    def choose(self, line, choices):
        """Ask a choice; the choice heard, or None (something else was said)."""
        p = Problem(question="choice", data={}, answer=choices[0], kind=CHOICE, choices=list(choices))
        kind, value = yield from self.ask(line, p)
        return value if kind == "answer" and value in choices else None


class Explain(_Said, core.Explain):
    """What a concept is – teacher-core's explanation, with its picture – then
    an experiment or an example worked through, if they want one."""

    def __init__(self, teacher, concept: str, level: str, seed=None, on_explained=None, offers=True):
        picture = explain.PICTURES.get(concept)
        core.Explain.__init__(self, teacher, concept, level, seed=seed, on_explained=on_explained,
                              drawing={"kind": "picture", "name": picture} if picture else None)
        self.offers = offers
        self.engine = teacher.engines.get(explain.CONCEPTS.get(concept) or "")

    def after(self):
        if not self.offers:
            return
        eid = experiment_for(self.concept)
        if eid:
            kind, value = yield from self.ask(self.r.pair("offer_experiment"))
            if kind == "command" and value == "yes":
                yield from Experiment.steps_of(self, eid)
                return
        elif self.engine is not None:
            kind, value = yield from self.ask(self.r.pair("concept_offer"))
            if kind == "command" and value == "yes":
                level = self.engine.levels[0].id
                p = self.problem(self.engine, level)
                self.say("concept_example")
                self.say("q_" + p.question, p.data)
                self.steps(p)
                self.answer(p)
        self.say("bye", {})


class Again(_Said):
    """An experiment's "why" said again at another level – "explain it simpler" on its own."""

    def __init__(self, teacher, key: str, title: str, seed=None):
        super().__init__(teacher, seed)
        self.key = key
        self.board.clear(title)

    def _run(self):
        self.paragraph(self.key)
        yield from ()


class Experiment(_Said):
    """Guess → do → see → explain."""

    def __init__(self, teacher, eid: str, level: str = "normal", seed=None, on_explained=None):
        super().__init__(teacher, seed)
        self.eid, self.level = eid, level
        self.on_explained = on_explained

    def _run(self):
        yield from self.steps_of(self, self.eid)
        self.say("exp_bye")

    @staticmethod
    def steps_of(s: _Said, eid: str):
        """The experiment, in any session (an explanation can go on into one)."""
        e = experiments()[eid]
        level = getattr(s, "level", "normal")
        # the four stages along the bottom of the board, the one we are at lit up
        s.board.clear(s.r.pair(f"exp_{eid}_title")[1])
        s.board.plan = {"steps": [s.r.pair("exp_stage_" + k)[1] for k in STAGES], "at": 0}
        s.say(f"exp_{eid}_intro")
        things = s.r.join([s.r.line("kitchen_" + t) for t in e["things"]])
        s.say("exp_things", {"things": things})
        if e.get("adult", "none") != "none":
            s.say("exp_adult_" + e["adult"])
        yield from s.wait_ready(s.r.pair("exp_ready"))
        # guess
        s.plan_at(0)
        guess = yield from s.choose(s.r.pair(f"q_exp_{eid}_guess"), e["guess"])
        s.say("exp_guess_noted")
        # do
        s.plan_at(1)
        for n in range(1, e["do"] + 1):
            yield from s.wait_ready(s.r.pair(f"exp_{eid}_do_{n}"))
        # see
        s.plan_at(2)
        seen = yield from s.choose(s.r.pair(f"q_exp_{eid}_see"), e["see"])
        if seen == e["expected"]:
            s.say("exp_saw_it")
        else:
            s.say("exp_saw_other")
            s.say(f"exp_{eid}_result")
        # explain – and the guess, kindly whatever it was
        s.plan_at(3)
        s.paragraph(f"exp_{eid}_why_{level}")
        on = getattr(s, "on_explained", None)
        if on:
            on("exp:" + eid, level)
        s.say("exp_guessed_it" if guess == e["expected"] else "exp_guessed_other")
        if not s.t.told.get("explain_tip"):
            s.t.told["explain_tip"] = True
            s.say("explain_tip")
