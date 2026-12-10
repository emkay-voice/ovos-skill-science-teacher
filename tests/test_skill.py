"""The skill on a fake bus: questions answered in the pipeline, homework, a
lesson, and "explain it simpler" / "more technical" wherever you are."""
import json
from os.path import dirname, join

import pytest
from ovos_bus_client.message import Message
from ovos_teacher_core.lesson import Lesson
from ovos_utils.fakebus import FakeBus

from ovos_skill_science_teacher import ScienceTeacherSkill

LOCALE = join(dirname(dirname(__file__)), "locale")


def texts(lang):
    """The teacher's lines, with teacher-core's own under them ("explain_back")."""
    import ovos_teacher_core
    with open(join(dirname(ovos_teacher_core.__file__), "locale", lang, "teacher.json"), encoding="utf-8") as f:
        out = json.load(f)
    with open(join(LOCALE, lang, "teacher.json"), encoding="utf-8") as f:
        out.update(json.load(f))
    return out


@pytest.fixture
def skill(tmp_path):
    ScienceTeacherSkill.__del__ = lambda self: None
    s = ScienceTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-science-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.ask_yesno = lambda *a, **k: "no"
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    yield s
    s.shutdown()


def lang(monkeypatch, value):
    monkeypatch.setattr(ScienceTeacherSkill, "lang", property(lambda self: value))


def test_homework_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("Hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?")
    assert a["answer"] == "Strømmen er 3 ampere." and a["offer"] == "qa_offer_how" and a["conf"] >= 0.9
    lang(monkeypatch, "en-US")
    a = skill.answer_question("what would I weigh on the Moon if I weigh 30 kilograms")
    assert "5 kilograms" in a["answer"]
    a = skill.answer_question("how much do you weigh on Mars")
    assert "38 percent" in a["answer"]


def test_a_concept_offers_an_experiment(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("hvad er statisk elektricitet")
    assert a["experiment"] == "pepper_spoon" and a["offer"] == "offer_experiment"
    assert a["answer"] == texts("da-DK")["concept_static_electricity_normal"][0]
    assert skill.answer_question("hvad er klokken") is None


def test_yes_shows_how(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("hvordan finder man modstanden når spændingen er 12 volt og strømmen er 2 ampere")
    skill.answers = ["nej", "nej"]
    skill.after_answer({"kind": "own", **a})
    said = " ".join(x for x in skill.said if x)
    assert "R = 12 divideret med 2, det giver 6 ohm." in said


def test_simpler_and_more_technical_on_their_own(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    t = texts("da-DK")
    skill.remember_explained("ohms_law", "normal")
    skill.handle_explain_simpler(Message("x", {"utterance": "forklar det lettere"}))
    said = " ".join(x for x in skill.said if x)
    assert t["concept_ohms_law_simple"][0].split(".")[0] in said
    skill.said.clear()
    skill.handle_explain_simpler(Message("x", {"utterance": "forklar det lettere"}))
    assert t["explain_no_simpler"][0] in skill.said
    skill.said.clear()
    skill.handle_explain_technical(Message("x", {"utterance": "mere teknisk"}))
    assert t["concept_ohms_law_normal"][0].split(".")[0] in " ".join(skill.said)


def test_simpler_in_a_lesson(skill, monkeypatch):
    """Said in the middle of a lesson, it is heard by the teacher – not taken as an answer."""
    lang(monkeypatch, "da-DK")
    t = texts("da-DK")
    learner = skill.progress.add("Sofie", "g8")
    skill._session = Lesson(skill._teacher(), learner, "ohms_law")
    assert skill.converse(Message("x", {"utterances": ["kan du forklare det lettere"]}))
    said = " ".join(skill.said)
    assert t["concept_ohms_law_simple"][0].split(".")[0] in said and t["explain_back"][0] in said
    assert skill._heard.empty()                     # the lesson never got it
    skill.said.clear()
    assert skill.converse(Message("x", {"utterances": ["mere teknisk tak"]}))
    assert t["concept_ohms_law_normal"][0].split(".")[0] in " ".join(skill.said)
    # an answer still goes to the lesson
    assert skill.converse(Message("x", {"utterances": ["3 ampere"]}))
    assert skill._heard.get_nowait() == "3 ampere"
    skill._session = None


def test_a_lesson_runs(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    skill.answers = ["Sofie", "eighth grade"] + ["I don't know"] * 20
    skill.handle_lesson(Message("x", {"utterance": "teach me ohm's law", "topic": "ohm's law"}))
    said = " ".join(x for x in skill.said if x)
    assert "Ohm's law" in said and "We know" in said


def test_matter_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.answer_question("hvor mange protoner har kulstof")["answer"] == "Carbon har 6 protoner."
    assert skill.answer_question("hvilket grundstof har nummer 8")["answer"] == "Grundstof nummer 8 er ilt."
    assert skill.answer_question("flyder is i vand")["answer"] == "Is flyder i vand."
    assert skill.answer_question("er eddike surt")["answer"].startswith("Eddike er surt")
    a = skill.answer_question("hvad er ph")
    assert a["experiment"] == "red_cabbage"
    lang(monkeypatch, "en-US")
    assert skill.answer_question("does gold float")["answer"] == "Gold sinks in water."
    assert "26 protons" in skill.answer_question("how many protons does iron have")["answer"]


def test_forces_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.answer_question("hvor mange kelvin er 20 grader celsius")["answer"] == "20 grader celsius er 293 kelvin."
    assert skill.answer_question("er kobber magnetisk")["answer"] == "En kobbertråd: magneten trækker ikke i det."
    assert skill.answer_question("hvad er trykket 30 meter under vandet")["answer"] == "Trykket er omkring 3 bar større."
    assert skill.answer_question("hvad er tryk")["experiment"] == "upside_glass"
    assert skill.answer_question("hvad er magnetisme")["experiment"] == "fridge_magnet"
    lang(monkeypatch, "en-US")
    a = skill.answer_question("how many kilowatt hours does a 2000 watt kettle use in 6 minutes")
    assert a["answer"] == "It uses 0.2 kilowatt-hours."


def test_motion_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("hvor langt væk er lynet, hvis tordenen kommer efter 6 sekunder")
    assert a["answer"] == "Lynet er omkring 2 kilometer væk."
    assert skill.answer_question("hvad er farten, hvis man kører 120 kilometer på 2 timer")["answer"] == \
        "Farten er 60 kilometer i timen."
    assert skill.answer_question("hvad er friktion")["experiment"] == "book_friction"
    assert skill.answer_question("hvad er en vægtstang")["experiment"] == "ruler_seesaw"
    lang(monkeypatch, "en-US")
    assert skill.answer_question("what is light")["experiment"] == "rainbow_glass"
    assert skill.answer_question("what is the force when 2 kilograms speeds up by 3 metres per second squared")[
        "answer"] == "The force is 6 newtons."


def test_little_ones_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.answer_question("hvad er varmest, en kop kakao eller badevand")["answer"] == "En kop kakao er varmest."
    steam = skill.answer_question("er damp en gas")
    assert steam["answer"] == "Damp er en gas."
    # nothing to work out: an experiment that shows it, not "shall I show you how to work it out?"
    assert steam["offer"] == "offer_experiment" and steam["experiment"] == "ice_race" and "problem" not in steam
    assert skill.answer_question("hvorfor er himlen blå")["concept"] == "sky_blue"
    assert skill.answer_question("hvad er en skygge")["experiment"] == "shadow_torch"
    assert skill.answer_question("hvor meget er der tilbage af 800 gram efter 3 halveringstider")["answer"] == \
        "Der er 100 gram tilbage."
    lang(monkeypatch, "en-US")
    assert skill.answer_question("does light go through baking paper")["answer"] == \
        "Light goes through baking paper: a little."
    assert skill.answer_question("which sounds deeper, a big drum or a small drum")["answer"] == \
        "A big drum sounds deeper."


def test_circuits_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    # two resistors: not Ohm's law with only one of them
    a = skill.answer_question("hvad er strømmen, når 12 volt går gennem 4 ohm og 2 ohm i serie")
    assert a["engine"] == "circuits" and a["answer"] == "Strømmen er 2 ampere."
    assert skill.answer_question("hvad er en elektromagnet")["concept"] == "electromagnet"


def test_reactions_answered_in_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    a = skill.answer_question("er det en kemisk reaktion når is smelter")
    assert a["answer"] == "Is, der smelter: stoffet er det samme." and a.get("experiment") == "fizzing_glass"
    assert skill.answer_question("hvad er en kemisk reaktion")["experiment"] == "fizzing_glass"
