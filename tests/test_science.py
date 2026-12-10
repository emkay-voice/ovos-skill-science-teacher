"""The Science Teacher: its engines and texts, its tables, the experiments'
safety rules, homework and questions, and its sessions as text in, text out."""
import json
import re
from os import listdir
from os.path import dirname, isdir, join

import pytest
import yaml
from ovos_teacher_core import curriculum
from ovos_teacher_core.lesson import Teacher
from ovos_teacher_core.progress import Progress
from ovos_teacher_core.speech import AnswerReader, Renderer
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale

from ovos_skill_science_teacher import explain, homework, speech
from ovos_skill_science_teacher.drawing import draw
from ovos_skill_science_teacher.engines import all_engines
from ovos_skill_science_teacher.sessions import Experiment, Explain, experiments
from ovos_skill_science_teacher.tables import gravity, load
from ovos_skill_science_teacher.units import Measured

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
LANGS = sorted(d for d in listdir(LOCALE) if isdir(join(LOCALE, d)))
ENGINES = all_engines()
curriculum.load(CURRICULUM, ENGINES)


def texts(lang):
    with open(join(LOCALE, lang, "teacher.json"), encoding="utf-8") as f:
        return json.load(f)


def voc(lang):
    def phrases(name):
        try:
            with open(join(LOCALE, lang, f"{name}.voc"), encoding="utf-8") as f:
                return [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        except FileNotFoundError:
            return []
    return phrases


# ---- the engines, texts and curriculum ------------------------------------------------

@pytest.mark.parametrize("engine", ENGINES, ids=lambda e: e.id)
def test_engine(engine):
    assert check_engine(engine, curriculum=CURRICULUM) == []


def test_dialogs():
    assert check_dialogs(ENGINES, LOCALE, LANGS) == []


def test_locale():
    assert check_locale(LOCALE, LANGS) == []


def test_curriculum():
    assert check_curriculum(CURRICULUM, ENGINES) == []


def test_every_activity_is_said():
    for lang in LANGS:
        t = texts(lang)
        for goals in yaml.safe_load(open(join(CURRICULUM, "map.yaml"))).values():
            for g in goals:
                if g.get("activity"):
                    assert g["activity"] in t, (lang, g["activity"])


# ---- explanations ------------------------------------------------------------------------

@pytest.mark.parametrize("lang", LANGS)
def test_every_concept_at_three_levels(lang):
    t = texts(lang)
    for name in explain.CONCEPTS:
        assert f"concept_title_{name}" in t, (lang, name)
        assert voc(lang)(f"concept_{name}"), (lang, name)
        for level in explain.LEVELS:
            assert t.get(f"concept_{name}_{level}"), (lang, name, level)
        # simpler is shorter than technical: a picture first, more physics last
        assert len(t[f"concept_{name}_simple"][0]) < len(t[f"concept_{name}_technical"][0]), (lang, name)


def test_levels_move_and_stop():
    assert explain.move("normal", -1) == "simple" and explain.move("simple", -1) is None
    assert explain.move("normal", +1) == "technical" and explain.move("technical", +1) is None
    assert explain.start_level("g2") == "simple" and explain.start_level("g7") == "normal"
    assert explain.start_level("a") == "technical" and explain.start_level(None) == "normal"


def test_concepts_are_found():
    assert explain.find("Hvad er Ohms lov?", voc("da-DK")) == "ohms_law"
    assert explain.find("what is voltage", voc("en-US")) == "voltage"
    assert explain.find("hvad er forskellen på masse og vægt", voc("da-DK")) == "mass_weight"
    assert explain.find("hvad er klokken", voc("da-DK")) is None


# ---- the tables: a source and a date on every line ------------------------------------------

def test_every_line_has_a_source_and_a_date():
    for name in ("gravity", "constants"):
        for key, line in load(name).items():
            assert line.get("source") and str(line.get("checked", "")).startswith("20"), (name, key)


def test_gravity_is_nasas():
    g = gravity()
    assert g["earth"]["g"] == 9.8 and g["moon"]["g"] == 1.6 and g["jupiter"]["g"] == 23.1


# ---- the experiments: harmless, from the kitchen ------------------------------------------

#: never in an experiment, in any language: fire, sockets, chemicals outside the kitchen
FORBIDDEN = {
    "da-DK": r"\b(ild|tænd(stik|er)|lighter|stearinlys|flamme|brænd|stikkontakt|strømstik|ledning i væggen|"
             r"blegemiddel|klorin|rensebenzin|syre fra|kemikalie|batterisyre)",
    "en-US": r"\b(fire|match(es)?\b|(a|the) lighter\b|candle|flame|burn|socket|mains|plug it in|bleach|chlorine|"
             r"white spirit|chemical|battery acid)",
}
#: words that need a grown-up there
HOT = {"da-DK": r"\b(varm|kog|komfur|ovn|kogende)", "en-US": r"\b(hot|boil|stove|oven)"}
SHARP = {"da-DK": r"\b(kniv|saks|skarp|nål)", "en-US": r"\b(knife|scissors|sharp|needle)"}


def experiment_texts(lang, eid):
    t = texts(lang)
    return {k: " ".join(v) for k, v in t.items() if f"exp_{eid}_" in k or k.startswith(f"q_exp_{eid}_")}


def test_only_kitchen_things():
    kitchen = set(load("experiments")["kitchen"])
    for eid, e in experiments().items():
        assert set(e["things"]) <= kitchen, eid
        assert e["adult"] in ("none", "hot", "sharp"), eid
        assert e["expected"] in e["see"] and set(e["guess"]) == set(e["see"]), eid


@pytest.mark.parametrize("lang", LANGS)
def test_experiments_are_harmless(lang):
    for eid, e in experiments().items():
        for key, text in experiment_texts(lang, eid).items():
            if "why_technical" in key or "why_normal" in key:
                continue        # the explanation may say what happens in a lightning bolt – not what to do
            low = text.lower()
            if lang in FORBIDDEN:
                assert not re.search(FORBIDDEN[lang], low), (lang, key, text)
                if re.search(HOT[lang], low):
                    assert e["adult"] == "hot", (lang, key, "hot without a grown-up")
                if re.search(SHARP[lang], low):
                    assert e["adult"] == "sharp", (lang, key, "sharp without a grown-up")


@pytest.mark.parametrize("lang", LANGS)
def test_every_experiment_has_all_its_texts(lang):
    t = texts(lang)
    for eid, e in experiments().items():
        keys = [f"exp_{eid}_title", f"exp_{eid}_intro", f"q_exp_{eid}_guess", f"q_exp_{eid}_see",
                f"exp_{eid}_result"] + [f"exp_{eid}_do_{n}" for n in range(1, e["do"] + 1)] + \
               [f"exp_{eid}_why_{lv}" for lv in explain.LEVELS] + [f"kitchen_{x}" for x in e["things"]]
        for k in keys:
            assert t.get(k), (lang, k)
        for c in set(e["guess"]) | set(e["see"]):
            assert voc(lang)(f"opt_{c}"), (lang, c)


# ---- hearing answers and homework --------------------------------------------------------

def test_answers_with_units():
    a = speech.parse_answer("3 ampere", None, "da-DK", voc("da-DK"))
    assert float(a) == 3 and a.unit == "A"
    a = speech.parse_answer("det er 250 milliampere", None, "da-DK", voc("da-DK"))
    assert float(a) == 250 and a.unit == "mA"
    a = speech.parse_answer("tre", None, "da-DK", voc("da-DK"))
    assert float(a) == 3 and a.unit is None
    a = speech.parse_answer("it's a 3 kilo ohms", None, "en-US", voc("en-US"))
    assert float(a) == 3 and a.unit == "kΩ"


def test_units_are_checked():
    e = next(x for x in ENGINES if x.id == "ohms_law")
    p = e.build("current", 3, 3, units=True)           # 9 V, 3 Ω -> 3 A
    assert e.check(p, Measured(3, "A")).right
    assert e.check(p, Measured(3000, "mA")).right
    assert e.check(p, Measured(3, None)).mistake == "forgot_unit"
    assert e.check(p, Measured(3, "V")).mistake == "wrong_unit"
    assert e.check(p, Measured(27, "A")).mistake == "oh_multiplied"
    m = e.build("current", 220, 0.02, milli=True)
    assert e.check(m, Measured(20, None)).mistake == "oh_say_milli"


def test_homework_ohms_law():
    d = homework.ohms_law("hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?", "da-DK", voc("da-DK"))
    assert d == {"find": "i", "u": 9, "r": 3, "milli": False}
    d = homework.ohms_law("what is the resistance if the voltage is 12 volts and the current is 250 milliamps",
                          "en-US", voc("en-US"))
    assert d["find"] == "r" and d["u"] == 12 and d["i"] == 0.25 and d["milli"]
    d = homework.ohms_law("hvad er effekten ved 230 volt og 10 ampere", "da-DK", voc("da-DK"))
    assert d["find"] == "p"
    assert homework.ohms_law("hvad er klokken", "da-DK", voc("da-DK")) is None
    p = next(x for x in ENGINES if x.id == "ohms_law").problem_for({"find": "i", "u": 9, "r": 3})
    assert p.answer == 3


def test_homework_planet_weight():
    d = homework.planet_weight("hvad vejer jeg på månen, hvis jeg vejer 30 kilo", "da-DK", voc("da-DK"), list(gravity()))
    assert d == {"body": "moon", "m": 30, "ask": "kg"}
    d = homework.planet_weight("how much would I weigh on Mars", "en-US", voc("en-US"), list(gravity()))
    assert d["body"] == "mars" and d["m"] is None
    p = next(x for x in ENGINES if x.id == "planet_weight").problem_for({"body": "moon", "m": 30})
    assert p.answer == 5


# ---- sessions, text in and text out ---------------------------------------------------------

def teacher(lang):
    words = Renderer(lang, [LOCALE])
    r = Renderer(lang, [LOCALE], lambda v, f, lg: speech.say_value(v, f, lg, words.line),
                 write_value=lambda v, f, lg: speech.write_value(v, f, lg, words.line))
    reader = AnswerReader(lang, lambda u, p, lg: speech.parse_answer(u, p, lg, voc(lg)), [LOCALE])
    return Teacher(id="science", engines={e.id: e for e in ENGINES}, renderer=r, reader=reader,
                   progress=Progress(None, owner="science"))


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("eid", list(experiments()))
def test_experiment_runs(lang, eid):
    said = []
    explained = []
    s = Experiment(teacher(lang), eid, "simple", seed=1, on_explained=lambda c, lv: explained.append((c, lv)))
    turn = s.start()
    answers = iter([voc(lang)("opt_" + experiments()[eid]["expected"])[0]] * 20)
    while not s.done:
        said += turn.lines
        assert turn.boards and all(b.get("plan") for b in turn.boards if b)
        turn = s.respond(next(answers))
    said += turn.lines
    t = texts(lang)
    assert t[f"exp_{eid}_why_simple"][0].split(".")[0] in " ".join(said)
    assert explained == [("exp:" + eid, "simple")]


@pytest.mark.parametrize("lang", LANGS)
def test_explain_draws_its_picture(lang):
    s = Explain(teacher(lang), "ohms_law", "simple", offers=False)
    turn = s.start()
    assert s.done and len(turn.lines) > 3
    svg = draw(turn.boards[0], lang, Renderer(lang, [LOCALE]).line)
    assert "<svg" in svg and texts(lang)["pic_pressure"][0].split(" ")[0] in svg


@pytest.mark.parametrize("lang", LANGS)
def test_boards_draw(lang):
    words = Renderer(lang, [LOCALE]).line
    for e in ENGINES:
        for lvl in e.levels:
            p = e.generate(lvl.id, 2)
            for step in range(-1, len(p.steps) + 1):
                board = {"title": p.display, "lines": [], "current": "x", "drawing": p.drawing,
                         "step": step, "ask_step": None, "solving": False}
                assert draw(board, lang, words).startswith("<svg"), (e.id, lvl.id, step)


# ---- review -------------------------------------------------------------------------------

def test_review_is_up_to_date():
    import subprocess
    import sys
    r = subprocess.run([sys.executable, join(ROOT, "tools", "review.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_machine_translations_are_marked():
    with open(join(ROOT, "review.json"), encoding="utf-8") as f:
        review = json.load(f)
    for lang in LANGS:
        assert review[lang]["_machine_translated"] == (lang not in ("da-DK", "en-US")), lang
        panel = json.load(open(join(LOCALE, lang, "controlpanel.json"), encoding="utf-8"))
        assert panel.get("science.not_reviewed"), lang
