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
from ovos_teacher_core.testing import (check_choices, check_concepts, check_curriculum, check_dialogs, check_engine,
                                      check_locale)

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


def test_concepts_and_choices():
    """teacher-core's own checks: every concept at three levels, every named choice heard."""
    assert check_concepts(LOCALE, LANGS) == []
    from ovos_skill_science_teacher.tables import elements
    missing = check_choices(ENGINES, LOCALE, LANGS)
    # the elements are heard by their names in every language (tables.heard_as), not by an opt_ voc
    assert [m for m in missing if m.split("opt_", 1)[1].split(".voc")[0] not in elements()] == []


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
    for name in ("gravity", "constants", "elements", "isotopes", "materials", "ph", "magnetic", "warmth", "states",
                 "light", "reactions"):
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



# ---- milestone 2: the periodic table, floating and sinking, the pH scale ------------------

def test_the_elements_are_pubchems():
    from ovos_skill_science_teacher.tables import by_z, elements, place
    e = elements()
    assert len(e) == 118 and sorted(by_z()) == list(range(1, 119))
    assert e["oxygen"]["z"] == 8 and e["iron"]["symbol"] == "Fe" and e["mercury"]["state"] == "liquid"
    assert e["sodium"]["kind"] == "metal" and e["silicon"]["kind"] == "metalloid" and e["neon"]["kind"] == "nonmetal"
    assert e["carbon"]["names"]["da-DK"] and e["oxygen"]["names"]["de-DE"] == "Sauerstoff"
    for eid, v in e.items():
        assert all(lang in v["names"] for lang in LANGS), eid
    assert place(1) == (1, 1, None) and place(2) == (1, 18, None) and place(26) == (4, 8, None)
    assert place(72) == (6, 4, None) and place(86) == (6, 18, None) and place(57) == (6, None, 0)


def test_isotopes_fit_the_elements():
    from ovos_skill_science_teacher.tables import elements, isotopes
    for eid, v in isotopes().items():
        assert v["a"] > elements()[eid]["z"] or eid == "hydrogen", eid


@pytest.mark.parametrize("lang", ["da-DK", "en-US"])
def test_element_names_are_heard(lang):
    from ovos_teacher_core.engine import CHOICE, Problem
    p = Problem(question="x", data={}, answer="oxygen", kind=CHOICE, choices=["oxygen", "carbon", "iron"])
    said = {"da-DK": "det er ilt", "en-US": "it's oxygen"}[lang]
    assert speech.parse_answer(said, p, lang, voc(lang)) == "oxygen"
    assert speech.parse_answer("oxygen", p, lang, voc(lang)) == "oxygen"


def test_density_units():
    a = speech.parse_answer("2,5 gram pr. kubikcentimeter", None, "da-DK", voc("da-DK"))
    assert float(a) == 2.5 and a.unit == "g/cm³"
    a = speech.parse_answer("2500 kilo pr. kubikmeter", None, "da-DK", voc("da-DK"))
    assert a.unit == "kg/m³"
    d = [e for e in ENGINES if e.id == "density"][0]
    p = d.block("compute", 100, 40, units=True)
    assert d.check(p, a).right
    assert not d.check(p, Measured(2.5, None)).right          # nearly: the unit


@pytest.mark.parametrize("lang,said,engine,data", [
    ("da-DK", "hvilket grundstof har nummer 8", "periodic", {"form": "name", "z": 8}),
    ("da-DK", "hvor mange neutroner har jern", "periodic", {"form": "neutrons", "element": "iron"}),
    ("en-US", "how many electrons does oxygen have", "periodic", {"form": "electrons", "element": "oxygen"}),
    ("da-DK", "flyder is i vand", "density", {"material": "ice"}),
    ("en-US", "what is the density of a block of 30 grams and 40 cubic centimetres", "density",
     {"m": 30, "v": 40, "float": False}),
    ("da-DK", "er eddike surt", "ph", {"thing_ph": "vinegar"}),
    ("en-US", "is ph 9 acidic", "ph", {"ph": 9}),
])
def test_matter_homework(lang, said, engine, data):
    from ovos_skill_science_teacher.tables import materials, ph
    found = {"periodic": lambda: homework.periodic(said, lang, voc(lang)),
             "density": lambda: homework.density(said, lang, voc(lang), list(materials())),
             "ph": lambda: homework.ph_question(said, lang, voc(lang), list(ph()))}[engine]()
    assert found == data


@pytest.mark.parametrize("lang,said,engine,data", [
    ("da-DK", "hvor mange kelvin er 20 grader celsius", "temperature", {"value": 20, "from": "°C", "to": "K"}),
    ("da-DK", "hvad er minus 40 grader celsius i fahrenheit", "temperature",
     {"value": -40, "from": "°C", "to": "°F"}),
    ("en-US", "how many degrees celsius is 300 kelvin", "temperature", {"value": 300, "from": "K", "to": "°C"}),
    ("da-DK", "hvor mange kilowatttimer bruger 2000 watt i 6 minutter", "energy",
     {"w": 2000, "hours": 0.1, "minutes": 6}),
    ("en-US", "how many kilowatt hours does a 100 watt tv use in 3 hours", "energy",
     {"w": 100, "hours": 3, "minutes": None}),
    ("da-DK", "hvad er trykket 30 meter under vandet", "pressure", {"h": 30}),
    ("en-US", "what is the pressure when 600 newtons press on 2 square metres", "pressure", {"f": 600, "a": 2}),
    ("da-DK", "er kobber magnetisk", "magnetic", {"material_m": "copper_wire"}),
    ("en-US", "is a paper clip magnetic", "magnetic", {"material_m": "paper_clip"}),
])
def test_forces_homework(lang, said, engine, data):
    from ovos_skill_science_teacher.tables import load
    found = {"temperature": lambda: homework.temperature(said, lang, voc(lang)),
             "energy": lambda: homework.energy(said, lang, voc(lang)),
             "pressure": lambda: homework.pressure(said, lang, voc(lang)),
             "magnetic": lambda: homework.magnetic(said, voc(lang), list(load("magnetic")))}[engine]()
    assert found == data
    eid = {"magnetic": "magnetism"}.get(engine, engine)
    assert next(e for e in ENGINES if e.id == eid).problem_for(found) is not None


def test_forces_answers():
    by = {e.id: e for e in ENGINES}
    assert by["temperature"].problem_for({"value": 20, "from": "°C", "to": "K"}).answer == 293
    assert by["temperature"].problem_for({"value": -40, "from": "°C", "to": "°F"}).answer == -40
    assert by["energy"].problem_for({"w": 2000, "hours": 0.1, "minutes": 6}).answer == 0.2
    assert by["pressure"].problem_for({"f": 600, "a": 2}).answer == 300
    assert by["pressure"].problem_for({"h": 30}).answer == 3
    assert by["magnetism"].problem_for({"material_m": "copper_wire"}).answer == "not_attracted"


@pytest.mark.parametrize("lang,said,engine,data", [
    ("da-DK", "hvor langt væk er lynet, hvis tordenen kommer efter 6 sekunder", "thunder", {"t": 6}),
    ("en-US", "how far away is the lightning if the thunder comes after 9 seconds", "thunder", {"t": 9}),
    ("da-DK", "hvad er farten, hvis man kører 120 kilometer på 2 timer", "motion", {"s": 120, "t": 2}),
    ("en-US", "how long does it take to drive 90 kilometres at 60 kilometres per hour", "motion", {"s": 90, "v": 60}),
    ("da-DK", "hvor mange meter i sekundet er 72 kilometer i timen", "motion", {"kmh": 72}),
    ("en-US", "what is the force when 2 kilograms speeds up by 3 metres per second squared", "newton",
     {"m": 2, "a": 3}),
    ("da-DK", "hvor hurtigt falder en sten efter 3 sekunder", "newton", {"t": 3, "fall": "speed"}),
])
def test_motion_homework(lang, said, engine, data):
    found = getattr(homework, engine)(said, lang, voc(lang))
    assert found == data
    eid = {"thunder": "waves"}.get(engine, engine)
    assert next(e for e in ENGINES if e.id == eid).problem_for(found) is not None


@pytest.mark.parametrize("lang,said,data", [
    ("da-DK", "hvad er bølgelængden af en tone på 170 hertz", {"f": 170}),
    ("en-US", "what is the frequency of a sound wave 2 metres long", {"l": 2}),
])
def test_wave_homework(lang, said, data):
    found = homework.wave(said, lang, voc(lang))
    assert found == data
    assert next(e for e in ENGINES if e.id == "waves").problem_for(found) is not None


@pytest.mark.parametrize("lang,said,data", [
    ("da-DK", "hvor langt ude skal en på 40 kilo sidde på vippen, hvis en på 30 kilo sidder 2 meter ude",
     {"m1": 30, "a1": 2, "m2": 40}),
    ("en-US", "on a seesaw 30 kilograms sit 2 metres out, where must 40 kilograms sit", {"m1": 30, "a1": 2, "m2": 40}),
])
def test_seesaw_homework(lang, said, data):
    found = homework.seesaw(said, lang, voc(lang))
    assert found == data
    assert next(e for e in ENGINES if e.id == "lever").problem_for(found).answer == 1.5


@pytest.mark.parametrize("lang,said", [
    ("da-DK", "hvor meget er der tilbage af 800 gram efter 3 halveringstider"),
    ("en-US", "how much is left of 800 grams after 3 half-lives"),
])
def test_half_life_homework(lang, said):
    found = homework.half_life(said, lang, voc(lang))
    assert found == {"start": 800, "n": 3}
    assert next(e for e in ENGINES if e.id == "half_life").problem_for(found).answer == 100


def test_little_ones_homework():
    da, en = voc("da-DK"), voc("en-US")
    warmth, states, light = list(load("warmth")), list(load("states")), list(load("light"))
    assert homework.compare("hvad er varmest, en kop kakao eller badevand", da, warmth, "warmer", "colder") == \
        {"item": "hot_cocoa", "item_2": "bath_water", "form": "warmer"}
    assert homework.compare("what is colder, the fridge or the freezer", en, warmth, "warmer", "colder") == \
        {"item": "fridge", "item_2": "freezer", "form": "colder"}
    assert homework.item_question("er damp en gas", da, states, "state") == {"item": "steam"}
    assert homework.item_question("does light go through baking paper", en, light, "light") == {"item": "baking_paper"}
    by = {e.id: e for e in ENGINES}
    assert by["hot_cold"].problem_for({"item": "fridge", "item_2": "freezer", "form": "colder"}).answer == "freezer"
    assert by["states"].problem_for({"item": "steam"}).answer == "gas"
    assert by["light"].problem_for({"item": "baking_paper"}).answer == "a_little"
    assert by["sound"].problem_for({"item": "small_drum", "item_2": "big_drum"}).answer == "big_drum"
    # never two things the youngest can't tell apart without a thermometer
    from ovos_skill_science_teacher.engines.hot_cold import pairs
    assert ("bath_water", "your_body") not in pairs()


def test_review_sheet_and_mark():
    import importlib.util
    spec = importlib.util.spec_from_file_location("review", join(ROOT, "tools", "review.py"))
    review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(review)
    r = review.build(review.load())
    assert "`exp_ice_race_title`" in review.sheet("sv-SE", r, ["experiments"])
    assert "en-US: The ice cube race" in review.sheet("sv-SE", r, ["experiments"])
    assert "concept_" not in review.sheet("da-DK", r, ["experiments"])
    assert review.mark("da-DK", r, "A teacher", ["exp_ice_race_title"]) == 1
    assert "exp_ice_race_title" not in review.sheet("da-DK", r, ["experiments"])
    assert "da-DK/exp_ice_race_title" not in review.left(r)


@pytest.mark.parametrize("lang,said,data,answer", [
    ("da-DK", "hvad er den samlede modstand af 6 ohm og 3 ohm i parallel", {"layout": "parallel", "r1": 6, "r2": 3}, 2),
    ("en-US", "what is the total resistance of 4 ohms and 2 ohms in series", {"layout": "series", "r1": 4, "r2": 2}, 6),
    ("da-DK", "hvad er strømmen, når 12 volt går gennem 4 ohm og 2 ohm i serie",
     {"layout": "series", "r1": 4, "r2": 2, "u": 12}, 2),
])
def test_circuit_homework(lang, said, data, answer):
    found = homework.circuit(said, lang, voc(lang))
    assert found == data
    assert next(e for e in ENGINES if e.id == "circuits").problem_for(found).answer == answer


def test_reactions_homework():
    da, en = voc("da-DK"), voc("en-US")
    reactions = list(load("reactions"))
    assert homework.item_question("er rust en kemisk reaktion", da, reactions, "reaction") == {"item": "iron_rusting"}
    assert homework.item_question("is ice melting a chemical reaction", en, reactions, "reaction") == {"item": "ice_melting"}
    by = {e.id: e for e in ENGINES}
    assert by["reactions"].problem_for({"item": "iron_rusting"}).answer == "reaction"
    assert by["reactions"].problem_for({"item": "sugar_dissolving"}).answer == "no_reaction"
