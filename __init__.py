"""The Science Teacher: physics and chemistry explained, worked out and tried at home.

Built on ovos-teacher-core, which does the teaching – the lesson (I show you,
we do one together, you practise), quick practice, homework help, the quiz,
levels, reviews and learners. This skill brings the science: the engines
(Ohm's law, weight on other worlds), explanations with a picture in your
head at three levels, experiments at home, and the circuit on the board.

"Explain it simpler" and "more technical" always work: on their own, after
an answer, in a lesson and in an experiment – heard here (converse) before
the lesson gets the sentence.
"""
import random
from os.path import dirname, join

from ovos_teacher_core.engine import Problem
from ovos_teacher_core.grades import GRADE_IDS
from ovos_teacher_core.lesson import Homework
from ovos_teacher_core.skill import TeacherSkill
from ovos_teacher_core.speech import Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.decorators import intent_handler

from . import explain, homework, speech
from .drawing import draw
from .engines import all_engines
from .sessions import Again, Experiment, Explain, experiment_for, experiments, sentences
from .tables import gravity


class ScienceTeacherSkill(TeacherSkill):
    teacher_id = "science"

    def __init__(self, *args, **kwargs):
        self._explained = None        # (concept, level) – what "explain it simpler" is about
        self._level_pref = None       # the level asked for last ("simpler" / "more technical"), while the skill runs
        super().__init__(*args, **kwargs)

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
        reader = self._teacher(lang).reader
        return speech.parse_answer(utterance, problem, lang, self._phrases(lang),
                                   lambda u, name: reader.said(u, name, core=True) > 0)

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

    # ---- the level of an explanation ---------------------------------------------
    def _level(self) -> str:
        if self._level_pref:
            return self._level_pref
        learner = self.progress.learner() if getattr(self, "progress", None) else None
        return explain.start_level((learner or {}).get("grade"))

    def _remember(self, concept, level):
        self._explained = (concept, level)

    # ---- homework, words and questions -------------------------------------------
    def _problem_in(self, utterance):
        """(engine_id, Problem) for a problem in what was said, or None."""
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
        return None

    def homework_problem(self, utterance):
        # "hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?"
        return self._problem_in(utterance)

    def concept(self, utterance):
        # "hvad er spænding?": the word explained at the learner's level
        name = explain.find(utterance, self._phrases())
        return (f"{name}_{self._level()}", explain.CONCEPTS[name]) if name else None

    def answer_question(self, utterance):
        """Questions asked of the whole assistant: worked out when there are
        numbers, explained when it is a concept – with an offer to show how,
        to practise or to try it at home."""
        r = self._teacher().renderer
        found = self._problem_in(utterance)
        if found:
            eid, p = found
            return {"answer": r.line("answer_" + p.question, p.data), "conf": 0.9, "engine": eid,
                    "offer": "qa_offer_how", "problem": p.to_dict()}
        weight = homework.planet_weight(utterance, self.lang, self._phrases(), list(gravity()))
        if weight and weight["body"] != "earth":
            # "hvor meget vejer man på Mars?" – no weight said: how much it shows, with an example
            g = gravity()[weight["body"]]["g"]
            pct = round(g / gravity()["earth"]["g"] * 100)
            return {"answer": r.line("qa_pw_general", {"body": weight["body"], "pct": pct,
                                                       "example": round(30 * pct / 100)}),
                    "conf": 0.85, "engine": "planet_weight"}
        name = explain.find(utterance, self._phrases())
        if name:
            level = self._level()
            out = {"answer": r.line(f"concept_{name}_{level}"), "conf": 0.85, "concept": name, "level": level}
            eid = experiment_for(name)
            if eid:
                out.update({"offer": "offer_experiment", "experiment": eid, "lesson": False})
            elif explain.CONCEPTS.get(name):
                out["engine"] = explain.CONCEPTS[name]
            return out
        return None

    def handle_question_action(self, message):
        data = (message.data or {}).get("callback_data") or {}
        if message.data.get("skill_id") == self.skill_id and data.get("concept"):
            self._remember(data["concept"], data.get("level") or "normal")
        super().handle_question_action(message)

    def after_answer(self, data):
        if data.get("problem") and data.get("engine") in self.engines:
            # "yes, show me how": the problem worked through, as homework
            self.run(Homework(self._teacher(), data["engine"], Problem.from_dict(data["problem"])))
            return
        if data.get("experiment"):
            self._experiment(data["experiment"])
            return
        super().after_answer(data)

    def handle_concept(self, message):
        # "hvad er Ohms lov?", "forklar spænding": with its picture, then an offer
        said = " ".join(x for x in (message.data.get("utterance"), message.data.get("concept")) if x)
        name = explain.find(said, self._phrases())
        if not name:
            return super().handle_concept(message)
        self.run(Explain(self._teacher(), name, self._level(), on_explained=self._remember))

    # ---- "explain it simpler" / "more technical" -----------------------------------
    @intent_handler("explain_simpler.intent")
    def handle_simpler(self, message):
        self._explain_again(-1, message.data.get("utterance", ""))

    @intent_handler("explain_technical.intent")
    def handle_technical(self, message):
        self._explain_again(+1, message.data.get("utterance", ""))

    def _way(self, utterance):
        """-1 for "explain it simpler", +1 for "more technical", else None."""
        reader = self._teacher().reader
        simpler, technical = reader.said(utterance, "explain_simpler"), reader.said(utterance, "explain_technical")
        if not simpler and not technical:
            return None
        return -1 if simpler >= technical else +1

    def converse(self, message=None):
        if self._session is not None and message is not None:
            utterance = (message.data.get("utterances") or [""])[0]
            way = self._way(utterance)
            if way:
                self._explain_again(way, utterance, in_session=True)
                return True
        return super().converse(message)

    def _now_explained(self):
        """What "simpler" is about now: the experiment, the explanation or the
        lesson's topic running – or the last thing explained."""
        s, last = self._session, self._explained
        if isinstance(s, Experiment):
            return "exp:" + s.eid, last[1] if last and last[0] == "exp:" + s.eid else s.level
        if isinstance(s, Explain):
            return s.concept, last[1] if last and last[0] == s.concept else s.level
        engine = getattr(s, "engine", None)
        if engine is not None and engine.id in explain.FOR_ENGINE:
            concept = explain.FOR_ENGINE[engine.id]
            return concept, last[1] if last and last[0] == concept else "normal"
        return last or (None, None)

    def _explain_again(self, way, utterance="", in_session=False):
        r = self._teacher().renderer
        named = explain.find(utterance, self._phrases())
        concept, level = (named, self._level()) if named else self._now_explained()
        if not concept:
            self.say(r.line("explain_which"))
            return
        new = explain.move(level or "normal", way)
        if new is None:
            self.say(r.line("explain_no_simpler" if way < 0 else "explain_no_more_technical"),
                     expect_response=in_session)
            return
        self._level_pref = new
        self._remember(concept, new)
        if concept.startswith("exp:"):
            key, title = f"exp_{concept[4:]}_why_{new}", r.pair(f"exp_{concept[4:]}_title")[1]
        else:
            key, title = f"concept_{concept}_{new}", r.pair("concept_title_" + concept)[1]
        if not in_session:
            self.run(Again(self._teacher(), key, title, explain.PICTURES.get(concept)))
            return
        # in a lesson or an experiment: said and written now, then back to it
        picture = explain.PICTURES.get(concept)
        lines = []
        for s in sentences(r.line(key)):
            lines.append(s)
            self.show_board({"title": title, "lines": lines[-6:], "asking": False, "current": s,
                             "drawing": {"kind": "picture", "name": picture} if picture else None,
                             "step": -1, "ask_step": None, "solving": False})
            self.say(s)
        self.say(r.line("explain_back"), expect_response=True)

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
        self.run(Experiment(self._teacher(), eid, self._level(), on_explained=self._remember))
