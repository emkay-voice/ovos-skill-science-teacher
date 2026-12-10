"""Writes the languages Emkay ships besides Danish and English (those are
written by hand in locale/) from tools/translations/<lang>.py, so they can be
read through and corrected in one place. They are machine-translated and
not reviewed – review.json, the README, the control panel and the store say
so. Corrections from people who speak the language are very welcome, also
through OVOS Localize. Run from the repository root:

    python tools/translations.py            # every language
    python tools/translations.py de-DE      # one

Each language file has:
  T      {teacher.json key: the line}   – everything said, as English has it
  W      {write_<key>: the line}        – the few written forms with words in them
  FILES  {"lesson.intent": [lines], …}  – the intents and vocabularies
  PANEL  {"science.title", "science.intro", "science.not_reviewed", "science.experiments"}
  SKILL  {"name", "description", "examples"} -> skill.json

The other written forms (formulas: "I = 9 V : 3 Ω = 3 A") are English's, with
":" for divide. It checks that every language has every line and file English
has, with the same {fields}.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
FIELDS = re.compile(r"{(\w+)}")
EN = "en-US"


def load(lang):
    spec = importlib.util.spec_from_file_location(lang.replace("-", "_"), ROOT / "tools" / "translations" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def core_panel(lang):
    """teacher-core's shared control-panel words, in this language."""
    import ovos_teacher_core
    path = Path(ovos_teacher_core.__file__).parent / "locale" / lang / "controlpanel.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fields(lines):
    return {f.lower() for line in lines for f in FIELDS.findall(line)}


def lines(v):
    return v if isinstance(v, list) else [v]


def write(lang):
    m = load(lang)
    en = json.loads((LOCALE / EN / "teacher.json").read_text(encoding="utf-8"))
    out, problems = {}, []
    for key, value in en.items():
        if key.startswith("write_"):
            own = getattr(m, "W", {}).get(key)
            out[key] = lines(own) if own else [v.replace("÷", ":") for v in value]
        elif key in m.T:
            out[key] = lines(m.T[key])
        else:
            problems.append(f"{lang}: no {key}")
            continue
        # a written form may leave a field out ("≈ 5 kg" without the world's name), never add one
        wrong = fields(out[key]) - fields(value) if key.startswith("write_") else fields(out[key]) ^ fields(value)
        if wrong:
            problems.append(f"{lang}: {key} has {sorted(fields(out[key]))}, English {sorted(fields(value))}")
    problems += [f"{lang}: {k} is not in English" for k in m.T if k not in en]
    folder = LOCALE / lang
    folder.mkdir(exist_ok=True)
    for name in sorted(p.name for p in (LOCALE / EN).iterdir()):
        if name in ("teacher.json", "skill.json", "controlpanel.json"):
            continue
        if name not in m.FILES:
            problems.append(f"{lang}: no {name}")
            continue
        en_fields = fields((LOCALE / EN / name).read_text(encoding="utf-8").splitlines())
        if fields(m.FILES[name]) - en_fields:
            problems.append(f"{lang}: {name} has fields English doesn't")
        (folder / name).write_text("\n".join(m.FILES[name]) + "\n", encoding="utf-8")
    with open(folder / "teacher.json", "w", encoding="utf-8") as f:
        f.write("{\n")
        items = sorted(out.items())
        for n, (k, v) in enumerate(items):
            f.write(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
                    f"{',' if n < len(items) - 1 else ''}\n")
        f.write("}\n")
    panel = {**core_panel(lang), **m.PANEL}
    (folder / "controlpanel.json").write_text(json.dumps(panel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    skill = json.loads((LOCALE / EN / "skill.json").read_text(encoding="utf-8"))
    skill.update(m.SKILL)
    (folder / "skill.json").write_text(json.dumps(skill, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return problems


if __name__ == "__main__":
    wanted = sys.argv[1:] or sorted(p.stem for p in (ROOT / "tools" / "translations").glob("*.py"))
    found = []
    for lang in wanted:
        found += write(lang)
    print("\n".join(found) or f"written: {', '.join(wanted)}")
    sys.exit(1 if found else 0)
