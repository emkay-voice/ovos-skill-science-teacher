"""See the board as it will look: one worked example, a picture per line said.

    python tools/board_preview.py ohms_law current da-DK out/       # one level
    python tools/board_preview.py ohms_law all en-US out/ --seed 3  # every level

Writes out/<level>-<n>.svg (and .png when ImageMagick is there) and prints
what is said with each picture. For checking how it looks, and for the guide.
"""
import argparse
import shutil
import subprocess
from os import makedirs
from os.path import dirname, join

from ovos_teacher_core import curriculum
from ovos_teacher_core.lesson import Session, Teacher
from ovos_teacher_core.progress import Progress
from ovos_teacher_core.speech import AnswerReader, Renderer

from ovos_skill_science_teacher import speech
from ovos_skill_science_teacher.drawing import draw
from ovos_skill_science_teacher.engines import all_engines

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")


WORDS = {}


def teacher(lang: str) -> Teacher:
    words = WORDS.setdefault(lang, Renderer(lang, [LOCALE]))
    engines = {e.id: e for e in all_engines()}
    curriculum.load(join(ROOT, "curriculum"), list(engines.values()))
    r = Renderer(lang, [LOCALE], lambda v, f, lg: speech.say_value(v, f, lg, words.line),
                 write_value=lambda v, f, lg: speech.write_value(v, f, lg, words.line))
    return Teacher(id="science", engines=engines, renderer=r,
                   reader=AnswerReader(lang, lambda u, p, lg: None, [LOCALE]), progress=Progress(None, owner="science"))


def example(t: Teacher, engine_id: str, level: str, seed: int):
    """(said, board) for "I show you": the question, the steps, the answer."""
    s = Session(t, seed)
    engine = t.engines[engine_id]
    p = s.problem(engine, level)
    s.say("q_" + p.question, p.data)
    s.steps(p)
    s.answer(p)
    return list(zip(s._out, s._boards))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("engine")
    ap.add_argument("level", help="a level id, or 'all'")
    ap.add_argument("lang")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    makedirs(args.out, exist_ok=True)
    t = teacher(args.lang)
    engine = t.engines[args.engine]
    levels = [lv.id for lv in engine.levels] if args.level == "all" else [args.level]
    magick = shutil.which("magick")
    for level in levels:
        for n, (said, board) in enumerate(example(t, args.engine, level, args.seed)):
            path = join(args.out, f"{level}-{n}.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(draw(board, args.lang, WORDS[args.lang].line))
            if magick:
                subprocess.run([magick, "-density", "96", path, path[:-4] + ".png"], check=True)
            print(f"{level}-{n}: {said}")


if __name__ == "__main__":
    main()
