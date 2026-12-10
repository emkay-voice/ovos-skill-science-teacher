"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown and the boards
    python tools/make_guide.py --pdf      # and the PDF (needs weasyprint and markdown)

Every topic, its levels, a lesson as it goes with the boards as Emkay shows
them, the curriculum map, every explanation at its three levels, the
experiments, the tables with their sources and the questions it answers are
taken from the code, the data and the English texts, so the guide says what
the teacher really does. The chapters told in words – the introduction, how
it teaches, review, privacy and languages – are the hand-written files in
docs/guide/ (00-…, 01-…, 20-…); this script leaves those alone and writes the
rest.

It needs the skill and ovos-teacher-core installed (pip install -e ".[test]").
"""
import argparse
import os
import re
import shutil
import tempfile
from os.path import dirname, join

from ovos_teacher_core import curriculum as cur
from ovos_teacher_core.lesson import Lesson
from ovos_utils.fakebus import FakeBus

from ovos_skill_science_teacher import ScienceTeacherSkill, explain
from ovos_skill_science_teacher.sessions import Explain, experiments
from ovos_skill_science_teacher.tables import gravity, load

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
PICS = join(GUIDE, "boards")
LANG = "en-US"
PREFIX = {"ohms_law": "oh_", "planet_weight": "pw_", "periodic_table": "pt_", "density": "dn_", "ph_scale": "ph_",
          "temperature": "tc_", "energy": "en_", "pressure": "pr_", "magnetism": "mg_",
          "waves": "wv_", "motion": "mo_", "lever": "lv_", "newton": "nw_", "half_life": "hl_",
          "hot_cold": "hc_", "states": "st_", "light": "li_", "sound": "so_",
          "circuits": "cc_", "electromagnet": "em_", "reactions": "rc_"}
#: the topics in the guide, and the level whose lesson is shown
SHOWN = [("ohms_law", "with_units"), ("planet_weight", "moon_and_mars"), ("periodic_table", "protons"),
         ("density", "float_or_sink"), ("ph_scale", "more_acidic"), ("temperature", "fahrenheit"),
         ("energy", "minutes"), ("pressure", "with_the_air"), ("magnetism", "what_sticks"),
         ("waves", "thunder"), ("motion", "all_three"), ("lever", "where_to_sit"), ("newton", "falling"),
         ("half_life", "years"), ("hot_cold", "warmer"), ("states", "melting_and_freezing"), ("light", "shadows"),
         ("sound", "deep"), ("circuits", "parallel"), ("electromagnet", "on_and_off"), ("reactions", "new_substance")]
GENERATED = ["10-topics.md", "11-curriculum-map.md", "12-explanations.md", "13-experiments.md",
             "14-data-and-sources.md", "15-questions.md"]

ScienceTeacherSkill.lang = property(lambda self: LANG)
ScienceTeacherSkill.__del__ = lambda self: None
SKILL = ScienceTeacherSkill(bus=FakeBus(), skill_id="guide.science")
SKILL.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
SKILL.initialize()
BY_ID = SKILL.engines
MAP = cur.load(join(ROOT, "curriculum"), list(BY_ID.values()))


def teacher(seed=3):
    import random
    t = SKILL._teacher()
    t.renderer.rng = random.Random(seed)
    return t


R = teacher().renderer


def line(key, data=None):
    try:
        return R.line(key, data or {})
    except KeyError:
        return None


def cap(text):
    return text[:1].upper() + text[1:] if text else text


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def board_svg(b, name):
    os.makedirs(PICS, exist_ok=True)
    with open(join(PICS, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(SKILL.draw_board(b))
    return f"boards/{name}.svg"


def wrong(answer):
    """A wrong answer a learner might give: the right number doubled."""
    try:
        return f"{float(answer) * 2:g}"
    except (TypeError, ValueError):
        return "1"


def lesson(eid, level):
    """A lesson as it goes – shown, done together, then alone, the second
    answer wrong on purpose – and two of its boards."""
    t = teacher()
    t.practice_count = 2
    learner = t.progress.add("Ida", BY_ID[eid].level(level).grade)
    session = Lesson(t, learner, eid, level=level, mode="lesson", count=2, seed=11)
    turn, asked, out, boards = session.start(), 0, [], []
    read, heard_as, step_asks = t.reader.read, [], {}

    def answer(heard, problem):
        """The learner answers what is really asked – a step (asked without a
        problem, in order) or the problem itself, with its unit when it has one."""
        if heard in ("RIGHT", "WRONG"):
            if problem is None:
                p = session.last_problem
                n = step_asks[id(p)] = step_asks.get(id(p), -1) + 1
                asks = [s.ask for s in p.steps if s.ask is not None]
                value = asks[min(n, len(asks) - 1)]
            else:
                value = problem.answer
            heard = R.say(value, "answer") if heard == "RIGHT" else wrong(value)
            if problem is not None and problem.data.get("units") and value == problem.answer:
                heard += " " + R.say(problem.data["unit"], "unit")
        heard_as.append(heard)
        return read(heard, problem)

    t.reader.read = answer
    while True:
        for said, b in zip(turn.lines, turn.boards or [None] * len(turn.lines)):
            out.append(f"> **Emkay:** {said}  ")
            if b and b.get("drawing"):
                boards.append(b)
        if turn.done or not turn.expect:
            break
        asked += 1
        heard_as.clear()
        turn_out = session.respond("WRONG" if asked == 2 else "RIGHT")
        out.append(f"> *Learner:* {heard_as[0] if heard_as else '…'}  ")
        turn = turn_out
        if asked > 12:
            break
    asking = [b for b in boards if b.get("solving") or b.get("step", -1) < 0]
    shown = [b for b in boards if b.get("step", -1) >= 0 and not b.get("solving")]
    picks = (asking[:1] + shown[-1:]) or boards[:1]
    return out, [board_svg(b, f"{eid}-{level}-{n}") for n, b in enumerate(picks)]


def doc_of(e):
    doc = type(e).__doc__ or ""
    return re.sub(r"\s+", " ", doc.strip()).replace("``", "`")


def topic_page(e, n, level):
    out = [f"## {n}. {cap(line('topic_' + e.id))}", ""]
    intro = line("intro_" + e.id)
    if intro:
        out += [f"*{intro}*", ""]
    doc = doc_of(e)
    if doc:
        out += [doc, ""]
    out += ["| Level | Grade | What is asked |", "|---|---|---|"]
    seen = set()
    for lvl in e.levels:
        if lvl.id in seen:
            continue
        seen.add(lvl.id)
        items = []
        for k, v in lvl.params.items():
            if v is True:
                items.append(k)
            elif v is not False:
                items.append(f"{k}: {', '.join(map(str, v)) if isinstance(v, list) else v}")
        out.append(f"| {lvl.id.replace('_', ' ')} | {line('grade_' + lvl.grade)} | {'; '.join(items)} |")
    said, pics = lesson(e.id, level)
    out += ["", "**A lesson, as it goes** (the learner's second answer is wrong on purpose):", "", *said, ""]
    if pics:
        out += ["**On the screen:**", "", " ".join(f"![]({p})" for p in pics), ""]
    return "\n".join(out)


def topics_page():
    out = ["# The topics", "", "Every topic is taught the same way – I show you, we do one together, you "
           "practise. The problems are made by the engine, never written one by one, so there are always new "
           "ones; every step is said and drawn on the board, and a typical mistake gets its own answer. "
           "The examples are in English; the Danish texts say the same.", ""]
    for n, (eid, level) in enumerate(SHOWN, 1):
        out += [topic_page(BY_ID[eid], n, level), ""]
    out += ["## Typical mistakes", "", "When an answer is wrong in a way we know, the teacher says what probably "
            "happened instead of just \"no\":", ""]
    import json
    with open(join(ROOT, "locale", LANG, "teacher.json"), encoding="utf-8") as f:
        names = sorted(k for k in json.load(f) if k.startswith("mistake_name_"))
    for e in BY_ID.values():
        out += ["", f"**{cap(line('topic_' + e.id))}:**", ""]
        for k in names:
            m = k[len("mistake_name_"):]
            if m.startswith(PREFIX[e.id]) or (m in ("forgot_unit", "wrong_unit") and e.id in ("ohms_law", "planet_weight", "density", "temperature", "energy", "pressure", "waves", "motion", "lever", "newton", "circuits")):
                out.append(f"- **{line(k)}**")
    return "\n".join(out)


def map_page():
    out = ["# The curriculum map", "", "Our own reading of what a science lesson can cover, grade by grade, on "
           "teacher-core's one ladder for all countries – not a country's curriculum. The practical goals are "
           "experiments at home.", ""]
    for g, goals in MAP.goals.items():
        out += [f"## {cap(line('grade_' + g))}", ""]
        for goal in goals:
            if goal.practise:
                games = ", ".join(f"{line('topic_' + ref.split('/')[0])} ({ref.split('/')[1].replace('_', ' ')})"
                                  for ref in goal.practise)
                out.append(f"- {games}")
            elif getattr(goal, "activity", None):
                out.append(f"- *{line(goal.activity)}*")
        out.append("")
    return "\n".join(out)


def explanations_page():
    out = ["# The explanations", "", "Every idea is explained at three levels, with a picture in your head. "
           "The teacher starts at the level that fits the learner's grade (simple up to 4th grade, technical "
           "from 10th) – and **\"explain it simpler\"** or **\"more technical\"** always works: on its own, "
           "after an answer, in the middle of a lesson and in an experiment. At either end it says so.", ""]
    for concept in explain.CONCEPTS:
        out += [f"## {line('concept_title_' + concept)}", ""]
        for lv in explain.LEVELS:
            out += [f"**{cap(lv)}.** {line(f'concept_{concept}_{lv}')}", ""]
    t = teacher()
    s = Explain(t, "ohms_law", "simple", offers=False)
    turn = s.start()
    pics = [board_svg(b, f"explain-ohms_law-{n}") for n, b in enumerate(turn.boards or []) if b and b.get("drawing")]
    if pics:
        out += ["## The picture in your head", "", "Ohm's law is drawn as water in a pipe while it is said:", "",
                f"![]({pics[-1]})", ""]
    return "\n".join(out)


def experiments_page():
    out = ["# The experiments", "", f"{len(experiments())} experiments at home, each as **guess → do → see → explain**. Only "
           "harmless things from an ordinary kitchen – never fire, sockets or chemicals that aren't in an "
           "ordinary kitchen. The teacher always asks the child to ask a grown-up before taking the things, and a "
           "grown-up has to be there when something is hot or sharp. The tests check "
           "every text for words that don't belong.", "",
           "The guess is never wrong: whatever the child guessed, the teacher says what happened and why, and "
           "\"you thought something else – that's what experiments are for\".", ""]
    for eid, e in experiments().items():
        things = ", ".join(line("kitchen_" + x) for x in e["things"])
        out += [f"## {line(f'exp_{eid}_title')}", "",
                f"*{line(f'exp_{eid}_intro')}*", "",
                f"**Grade:** {line('grade_' + e['grade'])} · **About:** {line('concept_title_' + e['concept'])} · "
                f"**Grown-up:** {'needed' if e['adult'] != 'none' else 'ask first'}", "",
                f"**You need:** {things}.", "",
                f"**Guess.** {line(f'q_exp_{eid}_guess')}", ""]
        for n in range(1, e["do"] + 1):
            out.append(f"{n}. {line(f'exp_{eid}_do_{n}')}")
        out += ["", f"**See.** {line(f'q_exp_{eid}_see')} – {line(f'exp_{eid}_result')}", "",
                "**Explain** (at the learner's level):", ""]
        for lv in explain.LEVELS:
            out.append(f"- *{cap(lv)}:* {line(f'exp_{eid}_why_{lv}')}")
        out.append("")
    return "\n".join(out)


def data_page():
    out = ["# Data and sources", "", "Every number the teacher uses has a source and the date it was checked, "
           "on its own line in [data/](../../data). The tests check that every line has both. Data under another "
           "licence than Apache-2.0 will never be in this code, but in a separate data package with its credit.",
           "", "## Gravity", "", "| World | g (m/s²) | Rule of thumb | Source | Checked |", "|---|---|---|---|---|"]
    for body, v in gravity().items():
        how, n = v.get("rule") or ("", "")
        rule = {"divide": f"÷ {n}", "times": f"× {n}"}.get(how, "–") if body != "earth" else "–"
        out.append(f"| {line('board_body_' + body)} | {v['g']} | {rule} | {v['source']} | "
                   f"{v['checked']} |")
    out += ["", "## Constants", "", "| | Value | Source | Checked |", "|---|---|---|---|"]
    for name, v in load("constants").items():
        out.append(f"| {cap(v['name'])} | {v['value']} {v['unit']} | {v['source']} | {v['checked']} |")
    from ovos_skill_science_teacher.tables import FIRST_20, EVERYDAY, elements, isotopes, materials, ph
    out += ["", "## The elements", "", f"All {len(elements())} elements are in [data/elements.yaml](../../data/elements.yaml), "
            "written by [tools/fetch_elements.py](../../tools/fetch_elements.py) from the PubChem Periodic Table "
            "(NIH/NLM, a work of the US government) with their names in every language from Wikidata (CC0). The "
            "lower levels use the first twenty and the ones from everyday life:", "",
            "| Z | Symbol | Name | Metal or not | At 20 °C | Most common mass number (NIST) |", "|---|---|---|---|---|---|"]
    for eid in FIRST_20 + EVERYDAY:
        e = elements()[eid]
        a = isotopes().get(eid, {}).get("a", "–")
        out.append(f"| {e['z']} | {e['symbol']} | {e['names']['en-US']} | {line('board_' + e['kind'])} | "
                   f"{line('board_' + e['state']) if e['state'] else '–'} | {a} |")
    out += ["", "## Float or sink", "", "| Material | Density (g/cm³) | Source | Checked |", "|---|---|---|---|"]
    for mid, v in materials().items():
        name = line("board_material_" + mid) or mid
        out.append(f"| {name} | {v['density']} | {v['source']} | {v['checked']} |")
    out += ["", "## The pH scale", "", "| Thing | pH, about | Source | Checked |", "|---|---|---|---|"]
    for tid, v in ph().items():
        out.append(f"| {line('phthing_' + tid)} | {v['ph']} | {v['source']} | {v['checked']} |")
    out += ["", "## What a magnet pulls on", "", "| Thing | Magnetic | Source | Checked |", "|---|---|---|---|"]
    for tid, v in load("magnetic").items():
        out.append(f"| {line('board_material_m_' + tid)} | {'yes' if v['magnetic'] else 'no'} | {v['source']} | "
                   f"{v['checked']} |")
    out += ["", "## Other sources", "",
            "- **OpenStax** (CC BY 4.0) may be read as a source; every text here is our own.",
            "- **PhET** simulations will only ever be a link, with credit, once their licence has been checked – "
            "nothing from PhET is in the teacher.",
            "- PubChem's and NOAA's numbers are works of the US government, Wikidata is CC0 – so they can be in the "
            "teacher itself, each with its source. Nothing under another licence is."]
    return "\n".join(out)


def questions_page():
    asked = ["How do you work out the current when U is 9 volts and R is 3 ohms?",
             "What is the voltage if R is 4 ohms and I is 2 amperes?",
             "How much would I weigh on the Moon if I weigh 30 kilos?",
             "How much do you weigh on Mars?", "What is Ohm's law?", "What is a watt?",
             "What is the difference between mass and weight?", "What is static electricity?",
             "Which element has the atomic number 8?", "How many protons does carbon have?",
             "How many neutrons does iron have?", "Is sodium a metal?", "Does ice float?",
             "What is the density of a block of 30 grams and 40 cubic centimetres?", "Is vinegar acidic?",
             "What is pH?", "How many kelvin is 20 degrees Celsius?",
             "How many kilowatt hours does a 2000 watt kettle use in 6 minutes?",
             "What is the pressure 30 metres under water?", "Is copper magnetic?", "What is a vacuum?",
             "How far away is the lightning if the thunder comes after 9 seconds?",
             "What is the speed if I drive 120 kilometres in 2 hours?",
             "What is the force on 3 kilos with an acceleration of 2 metres per second squared?",
             "How fast does a stone fall after 3 seconds?", "What is friction?", "What is a lever?",
             "What is radioactivity?", "What is the wavelength of a 170 hertz note?",
             "On a seesaw 30 kilograms sit 2 metres out, where must 40 kilograms sit?",
             "How much is left of 800 grams after 3 half-lives?", "What is colder, the fridge or the freezer?",
             "Is steam a gas?", "Does light go through baking paper?", "Which sounds deeper, a big drum or a small drum?",
             "Why is the sky blue?", "What is the total resistance of 6 ohms and 3 ohms in parallel?",
             "What is the current when 12 volts go through 4 ohms and 2 ohms in series?", "What is an electromagnet?", "Is a nail rusting a chemical reaction?", "What is rust?"]
    out = ["# Questions it answers", "", "Asked of the assistant at any time – not only in a lesson – the science "
           "teacher answers these through OpenVoiceOS' common query, before Wikipedia and the like, with the same "
           "lines the lessons say, and then offers more: to show how it's worked out, an experiment, or a lesson. "
           "Parents can switch it off in the control panel (\"Answer questions\").", ""]
    for q in asked:
        a = SKILL.answer_question(q)
        if a:
            offer = f" – then: *{line(a['offer'], a.get('offer_data'))}*" if a.get("offer") else ""
            out.append(f"- \"{q}\" → \"{a['answer']}\"{offer}")
    return "\n".join(out) + "\n"


def index():
    hand = sorted(f for f in os.listdir(GUIDE) if re.match(r"(0\d|2\d)-.*\.md$", f))
    titles = {}
    for f in hand + GENERATED:
        with open(join(GUIDE, f), encoding="utf-8") as fh:
            titles[f] = fh.readline().lstrip("# ").strip()
    out = ["# Emkay's science teacher – a guide for teachers and parents", "",
           "> **Alpha, not reviewed yet** – none of the texts have been read through by a physics or chemistry "
           "teacher yet, and twelve of the fourteen languages are machine-translated. Try it together.", "",
           "**[Download the whole guide as a PDF](emkay-science-teacher-guide.pdf)** – or read it here:", ""]
    out += [f"{n}. [{titles[f]}]({f})" for n, f in enumerate(sorted(titles), 1)]
    out += ["", "Most of this guide is made from the teacher itself by "
            "[`tools/make_guide.py`](../../tools/make_guide.py), so it says what the teacher really does. "
            "The chapters told in words are the hand-written files here."]
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "Noto Sans", "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 16pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 5pt; vertical-align: top; text-align: left; word-break: break-word; }
th { background: #eef3f8; }
blockquote { margin: 4pt 0; padding: 1pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 1pt 0; }
img { width: 48%; margin: 2pt 0.5%; border-radius: 6px; }
blockquote, tr, img { page-break-inside: avoid; }
"""


def build_pdf():
    import markdown
    from weasyprint import HTML
    files = [join(GUIDE, f) for f in sorted(os.listdir(GUIDE)) if re.match(r"\d\d-.*\.md$", f)]
    text = "\n\n".join(open(f, encoding="utf-8").read() for f in files)
    html = markdown.markdown(text, extensions=["tables"])
    out = join(GUIDE, "emkay-science-teacher-guide.pdf")
    HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>",
         base_url=GUIDE).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF")
    args = ap.parse_args()
    shutil.rmtree(PICS, ignore_errors=True)
    pages = [topics_page, map_page, explanations_page, experiments_page, data_page, questions_page]
    for name, page in zip(GENERATED, pages):
        write(join(GUIDE, name), page())
    write(join(GUIDE, "README.md"), index())
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf()
    SKILL.shutdown()
