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
    python tools/review.py --sheet da-DK experiments > review-da.md
                                     # the texts not reviewed yet, to read through – with the
                                     # English beside them for a machine-translated language
    python tools/review.py --mark da-DK "Name" experiments
                                     # those texts reviewed by Name today (or name the texts: KEY …)

The parts are ``explanations`` (concept_*), ``experiments`` (exp_*, q_exp_*,
activity_*, kitchen_*) and ``lessons`` (everything else); ``all`` is every text.

A final release needs every text reviewed: the publish workflow's
``reviewed`` job refuses a tag without a/b/rc before that. Alphas may go out,
marked as not reviewed in the README, the guide, PyPI, the control panel and
the Emkay store.
"""
import json
import sys
from datetime import date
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


PARTS = {"explanations": ("concept_",), "experiments": ("exp_", "q_exp_", "activity_", "kitchen_")}


def part_of(name: str) -> str:
    for part, prefixes in PARTS.items():
        if name.startswith(prefixes):
            return part
    return "lessons"


def chosen(lang: str, review: dict, which: list) -> list:
    """The texts of a language named in ``which``: a part ("experiments", "all") or the texts' own names."""
    texts = review[lang]["texts"]
    if which in (["all"], []):
        return list(texts)
    if len(which) == 1 and which[0] in (*PARTS, "lessons"):
        return [n for n in texts if part_of(n) == which[0]]
    unknown = [n for n in which if n not in texts]
    if unknown:
        sys.exit(f"{lang} has no text {', '.join(unknown)}")
    return which


def _text(lang: str, name: str) -> str:
    path = join(LOCALE, lang, "teacher.json")
    with open(path, encoding="utf-8") as f:
        texts = json.load(f)
    if name in texts:
        return " / ".join(texts[name])
    with open(join(LOCALE, lang, name), encoding="utf-8") as f:
        return " / ".join(ln.strip() for ln in f if ln.strip())


def sheet(lang: str, review: dict, which: list) -> str:
    """A checklist of the texts not reviewed yet, to read through and correct."""
    beside = review[lang]["_machine_translated"]
    out = [f"# Review: {lang} – {' '.join(which) or 'all'}", "",
           "Tick a text when it is right, or write how it should be. Machine-translated: the English is beside it."
           if beside else "Tick a text when it is right, or write how it should be.", ""]
    for name in chosen(lang, review, which):
        state = review[lang]["texts"][name]
        if state.get("by") and state.get("date"):
            continue
        out.append(f"- [ ] `{name}`: {_text(lang, name)}")
        if beside:
            out.append(f"  - en-US: {_text('en-US', name)}")
    return "\n".join(out) + "\n"


def mark(lang: str, review: dict, by: str, which: list) -> int:
    names = chosen(lang, review, which)
    for name in names:
        review[lang]["texts"][name] = {"by": by, "date": date.today().isoformat()}
    return len(names)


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
    if "--sheet" in sys.argv:
        k = sys.argv.index("--sheet")
        sys.stdout.write(sheet(sys.argv[k + 1], new, sys.argv[k + 2:]))
        sys.exit(0)
    if "--mark" in sys.argv:
        k = sys.argv.index("--mark")
        print(f"{mark(sys.argv[k + 1], new, sys.argv[k + 2], sys.argv[k + 3:])} texts marked as reviewed")
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(left(new))} texts not reviewed yet")
