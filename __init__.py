"""The Science Teacher: physics and chemistry explained, worked out and tried at home.

Built on ovos-teacher-core, which does the teaching – the lesson (I show you,
we do one together, you practise), quick practice, homework help, the quiz,
levels, reviews and learners. This skill brings the science: the engines
(Ohm's law, weight on other worlds, the periodic table, floating and
sinking, the pH scale), explanations with a picture in your head at three
levels, experiments at home, and the circuit, the atom, the glass of water
and the pH scale on the board.

"Explain it simpler" and "more technical" always work: on their own, after
an answer, in a lesson and in an experiment. The levels and the commands are
teacher-core's (``explain_levels``); this skill adds its experiments to them.
"""
import random
from os.path import dirname, join

from ovos_teacher_core.answer import Answer
from ovos_teacher_core.engine import CHOICE, Problem
from ovos_teacher_core.explain import sentences
from ovos_teacher_core.grades import GRADE_IDS
from ovos_teacher_core.lesson import Homework, Lesson
from ovos_teacher_core.skill import TeacherSkill
from ovos_teacher_core.speech import Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.decorators import intent_handler

from . import explain, homework, speech
from .drawing import draw
from .engines import all_engines
from .engines.sound import PAIRS
from .sessions import Again, Experiment, Explain, experiment_for, experiments
from .tables import gravity, load, materials, ph

#: the things the sound questions compare
SOUND_THINGS = [t for p in PAIRS for t in p[:2]]


class ScienceTeacherSkill(TeacherSkill):
    teacher_id = "science"
    explain_levels = True                     # teacher-core's "explain it simpler" / "more technical"
    concept_for_engine = explain.FOR_ENGINE
    concept_drawings = {c: {"kind": "picture", "name": p} for c, p in explain.PICTURES.items()}

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    def make_engines(self):
        return all_engines()

    # ---- how values are said, written, drawn and heard --------------------------
    def say_value(self, value, field, lang):
        return speech.say_value(value, field, lang, self._line(lang))

    def write_value(self, value, field, lang):
        return speech.write_value(value, field, lang, self._line(lang))

    def parse_answer(self, utterance, problem, lang):
        return speech.parse_answer(utterance, problem, lang, self._phrases(lang))

    def draw_board(self, board):
        return draw(board, self.lang, self._line(self.lang))

    def _line(self, lang):
        """Lines from the teacher's own dialogs ("thing_lamp" -> "en lampe"), per language.
        A plain renderer, without say_value – so saying a word never calls itself."""
        if not hasattr(self, "_words"):
            self._words = {}
        if lang not in self._words:
            self._words[lang] = Renderer(lang, [join(self.res_dir, "locale")])
        return self._words[lang].line

    def _phrases(self, lang=None):
        lang = lang or self.lang
        return lambda name: self.voc_list(name, lang=lang)

    # ---- homework, words and questions -------------------------------------------
    def _problem_in(self, utterance):
        """(engine_id, Problem) for a problem in what was said, or None."""
        # two resistors in series or parallel – before Ohm's law, which would take only one of them
        found = homework.circuit(utterance, self.lang, self._phrases())
        p = self.engines["circuits"].problem_for(found) if found else None
        if p:
            return "circuits", p
        found = homework.ohms_law(utterance, self.lang, self._phrases())
        if found:
            p = self.engines["ohms_law"].problem_for(found)
            if p:
                return "ohms_law", p
        found = homework.planet_weight(utterance, self.lang, self._phrases(), list(gravity()))
        if found and found.get("m"):
            p = self.engines["planet_weight"].problem_for(found)
            if p:
                return "planet_weight", p
        for eid, find in (("periodic_table", lambda u: homework.periodic(u, self.lang, self._phrases())),
                          ("density", lambda u: homework.density(u, self.lang, self._phrases(), list(materials()))),
                          ("ph_scale", lambda u: homework.ph_question(u, self.lang, self._phrases(), list(ph()))),
                          ("temperature", lambda u: homework.temperature(u, self.lang, self._phrases())),
                          ("energy", lambda u: homework.energy(u, self.lang, self._phrases())),
                          ("pressure", lambda u: homework.pressure(u, self.lang, self._phrases())),
                          ("magnetism", lambda u: homework.magnetic(u, self._phrases(), list(load("magnetic")))),
                          ("waves", lambda u: homework.thunder(u, self.lang, self._phrases())),
                          ("motion", lambda u: homework.motion(u, self.lang, self._phrases())),
                          ("newton", lambda u: homework.newton(u, self.lang, self._phrases())),
                          ("waves", lambda u: homework.wave(u, self.lang, self._phrases())),
                          ("lever", lambda u: homework.seesaw(u, self.lang, self._phrases())),
                          ("half_life", lambda u: homework.half_life(u, self.lang, self._phrases())),
                          ("hot_cold", lambda u: homework.compare(u, self._phrases(), list(load("warmth")),
                                                                  "warmer", "colder")),
                          ("sound", lambda u: homework.compare(u, self._phrases(), SOUND_THINGS, "deeper", "higher")),
                          ("states", lambda u: homework.item_question(u, self._phrases(), list(load("states")),
                                                                      "state")),
                          ("light", lambda u: homework.item_question(u, self._phrases(), list(load("light")),
                                                                     "light")),
                          ("reactions", lambda u: homework.item_question(u, self._phrases(), list(load("reactions")),
                                                                         "reaction"))):
            found = find(utterance)
            p = self.engines[eid].problem_for(found) if found else None
            if p:
                return eid, p
        return None

    def homework_problem(self, utterance):
        # "hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?"
        return self._problem_in(utterance)

    def concept(self, utterance):
        # "hvad er spænding?": the word explained at the learner's level
        name = explain.find(utterance, self._phrases())
        return (f"{name}_{self.explain_level()}", explain.CONCEPTS[name]) if name else None

    def answer_question(self, utterance):
        """Questions asked of the whole assistant: worked out when there are
        numbers, explained when it is a concept – with an offer to show how,
        to practise or to try it at home (teacher-core's Answer)."""
        r = self._teacher().renderer
        found = self._problem_in(utterance)
        if found:
            eid, p = found
            a = Answer(r.line("topic_" + eid) if r.has("topic_" + eid) else "", conf=0.9)
            a.add(r.pair("answer_" + p.question, p.data))
            if p.kind != CHOICE:
                a.offer, a.then = "qa_offer_how", "example"
                a.offer_data = {"engine": eid, "problem": p.to_dict()}
                return a
            # "is steam a gas?": nothing to work out – an experiment that shows it, or a lesson
            return self._offer(a, experiment_for(explain.FOR_ENGINE.get(eid)), eid)
        weight = homework.planet_weight(utterance, self.lang, self._phrases(), list(gravity()))
        if weight and weight["body"] != "earth":
            # "hvor meget vejer man på Mars?" – no weight said: how much it shows, with an example
            g = gravity()[weight["body"]]["g"]
            pct = round(g / gravity()["earth"]["g"] * 100)
            a = Answer(r.line("topic_planet_weight") if r.has("topic_planet_weight") else "", conf=0.85)
            a.add(r.pair("qa_pw_general", {"body": weight["body"], "pct": pct, "example": round(30 * pct / 100)}))
            return self._offer(a, None, "planet_weight")
        name = explain.find(utterance, self._phrases())
        if name:
            # the explanation at the learner's level, sentence by sentence, with its picture beside it
            level = self.explain_level()
            a = Answer(r.pair("concept_title_" + name)[1], conf=0.85, kind=f"concept:{name}:{level}",
                       drawing=self.concept_drawings.get(name))
            for sentence in sentences(r.line(f"concept_{name}_{level}")):
                a.add(sentence)
            return self._offer(a, experiment_for(name), explain.CONCEPTS.get(name))
        return None

    def _offer(self, a: Answer, experiment, eid) -> Answer:
        """An experiment that shows it, or else a lesson in the topic."""
        r = self._teacher().renderer
        if experiment:
            a.offer, a.then, a.offer_data = "offer_experiment", "experiment", {"experiment": experiment}
        elif eid in self.engines:
            # emkay-voice/ovos-teacher-core#60: core could offer the lesson itself
            a.offer, a.then = "qa_offer_lesson", "lesson"
            a.offer_data = {"topic": r.line("topic_" + eid) if r.has("topic_" + eid) else eid, "eid": eid}
        return a

    def handle_question_action(self, message):
        # emkay-voice/ovos-teacher-core#62: "explain it simpler" after an answer about a concept
        data = (message.data or {}).get("callback_data") or {}
        kind = data.get("answer_kind") or ""
        if message.data.get("skill_id") == self.skill_id and kind.startswith("concept:"):
            _, concept, level = kind.split(":")
            self.remember_explained(concept, level)
        super().handle_question_action(message)

    def then_example(self, data):
        """"Yes, show me how": the problem worked through, as homework."""
        d = data.get("offer_data") or {}
        if d.get("engine") in self.engines and d.get("problem"):
            self.run(Homework(self._teacher(), d["engine"], Problem.from_dict(d["problem"])))

    def then_experiment(self, data):
        self._experiment((data.get("offer_data") or {}).get("experiment"))

    def then_lesson(self, data):
        eid = (data.get("offer_data") or {}).get("eid")
        learner = self._learner() if eid in self.engines else None
        if learner:
            self.run(Lesson(self._teacher(), learner, eid))

    def handle_concept(self, message):
        # "hvad er Ohms lov?", "forklar spænding": with its picture, then an offer
        said = " ".join(x for x in (message.data.get("utterance"), message.data.get("concept")) if x)
        name = explain.find(said, self._phrases())
        if not name:
            return super().handle_concept(message)
        self.explain_concept(name)

    def explain_concept(self, concept, level=None):
        # teacher-core's explanation, then an experiment or an example
        self.run(Explain(self._teacher(), concept, level or self.explain_level(),
                         on_explained=self.remember_explained))

    # ---- "explain it simpler" / "more technical" – also about an experiment ----------
    def now_explained(self):
        s, last = self._session, self._explained
        if isinstance(s, Experiment):
            return "exp:" + s.eid, last[1] if last and last[0] == "exp:" + s.eid else s.level
        return super().now_explained()

    def explain_again(self, way, utterance="", in_session=False):
        concept, level = (None, None) if explain.find(utterance, self._phrases()) else self.now_explained()
        if not (concept or "").startswith("exp:"):
            return super().explain_again(way, utterance, in_session)
        # an experiment's "why", one level simpler or more technical
        r = self._teacher().renderer
        new = explain.move(level or "normal", way)
        if new is None:
            self.say(r.line("explain_no_simpler" if way < 0 else "explain_no_more_technical"))
            if in_session:
                self.resume(back=None)
            return
        self._level_pref = new
        self.remember_explained(concept, new)
        key, title = f"exp_{concept[4:]}_why_{new}", r.pair(f"exp_{concept[4:]}_title")[1]
        if not in_session:
            self.run(Again(self._teacher(), key, title))
            return
        lines = []
        for s in sentences(r.line(key)):
            lines.append(s)
            self.show_board({"title": title, "lines": lines[-6:], "asking": False, "current": s,
                             "drawing": None, "step": -1, "ask_step": None, "solving": False})
            self.say(s)
        self.resume()

    # ---- experiments -----------------------------------------------------------------
    @intent_handler("experiment.intent")
    def handle_experiment(self, message):
        said = message.data.get("utterance", "")
        eid = next((e for e in experiments() if self.voc_match(said, f"exp_{e}")), None)
        if eid is None:
            name = explain.find(said, self._phrases())
            eid = experiment_for(name) if name else None
        if eid is None:
            # none named: one that suits the learner's level
            grade = (self.progress.learner() or {}).get("grade") or "g4"
            fits = [e for e, x in experiments().items()
                    if GRADE_IDS.index(x["grade"]) <= GRADE_IDS.index(grade)] or list(experiments())
            eid = random.choice(fits)
        self._experiment(eid)

    def _experiment(self, eid):
        self.run(Experiment(self._teacher(), eid, self.explain_level(), on_explained=self.remember_explained))
