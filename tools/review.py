"""review.json: every text the Science Teacher says, shows or hears, and who has read it through.

A text is reviewed when it has a reviewer and a date – for the explanations
and experiments that should be a physics or chemistry teacher; for a
language, someone who speaks it:

    "da-DK": {"_machine_translated": false,
              "texts": {"concept_ohms_law_simple": {"by": null, "date": null}, …}}

The texts are every line in ``locale/<lang>/teacher.json`` (by key) and every
other file in ``locale/<lang>/`` (by file name). Languages other than Danish
and English are machine-translated, and say so here.

    python tools/review.py           # add new texts, drop gone ones, keep every review given
    python tools/review.py --check   # exit 1 if review.json is out of date (the tests do this)

A final release needs every text reviewed: the publish workflow's
``reviewed`` job refuses a tag without a/b/rc before that. Alphas may go out,
marked as not reviewed in the README, the guide, PyPI, the control panel and
the Emkay store.
"""
import json
import sys
from os import listdir
from os.path import dirname, isdir, join

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
PATH = join(ROOT, "review.json")
WRITTEN_BY_HAND = ("da-DK", "en-US")
ABOUT = ("Every text the Science Teacher says, shows or hears, and who has read it through. A text is "
         "reviewed when it has a reviewer and a date – a physics or chemistry teacher for the explanations "
         "and experiments, and someone who speaks the language. Danish and English are written by hand, the "
         "other twelve languages are machine-translated. Only alphas go out until every text in every "
         "language is reviewed (tools/review.py).")


def langs():
    return sorted(d for d in listdir(LOCALE) if isdir(join(LOCALE, d)))


def names(lang):
    """Every text in a language: teacher.json's keys, then the other files."""
    d = join(LOCALE, lang)
    out = []
    try:
        with open(join(d, "teacher.json"), encoding="utf-8") as f:
            out += sorted(json.load(f))
    except FileNotFoundError:
        pass
    out += sorted(n for n in listdir(d) if n != "teacher.json")
    return out


def build(old: dict) -> dict:
    out = {"_about": ABOUT}
    for lang in langs():
        was = ((old.get(lang) or {}).get("texts")) or {}
        out[lang] = {"_machine_translated": lang not in WRITTEN_BY_HAND,
                     "texts": {n: was.get(n) or {"by": None, "date": None} for n in names(lang)}}
    return out


def left(review: dict) -> list:
    """The texts not reviewed yet: ["da-DK/concept_ohms_law_simple", …]."""
    return [f"{lang}/{name}" for lang, part in review.items() if not lang.startswith("_")
            for name, state in part["texts"].items() if not (state.get("by") and state.get("date"))]


def load() -> dict:
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


if __name__ == "__main__":
    old = load()
    new = build(old)
    if "--check" in sys.argv:
        sys.exit(0 if new == old else "review.json is out of date: run python tools/review.py")
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(left(new))} texts not reviewed yet")
