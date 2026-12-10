"""Homework and questions: the problem in what was said, as numbers and units.

"Hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?" ->
("ohms_law", {"find": "i", "u": 9, "r": 3}); "hvad vejer jeg på Månen, hvis jeg
vejer 30 kilo?" -> ("planet_weight", {"body": "moon", "m": 30}).

The words come from the teacher's own ``.voc`` files, so every language
hears its own: ``unit_<name>.voc`` for units, ``find_<i|u|r|p>.voc`` for what
is asked for ("strømmen", "the voltage"), ``body_<id>.voc`` for the worlds,
and ``ask_newton.voc`` for "in newtons".
"""
import re

from ovos_number_parser import extract_number

from .units import VOC, to_base

NUMBER = r"-?\d+(?:[.,]\d+)?"
QUANTITY = {"A": "i", "V": "u", "Ω": "r", "W": "p"}


def _number(text: str, lang: str):
    """A number at the end of ``text`` – digits, or a number said in words."""
    m = re.search(rf"({NUMBER})\s*$", text)
    if m:
        return float(m.group(1).replace(",", "."))
    words = text.split()
    for n in (3, 2, 1):                      # "tre", "two hundred and fifty"
        if len(words) >= n:
            try:
                value = extract_number(" ".join(words[-n:]), lang=lang)
            except Exception:  # noqa: BLE001
                value = False
            if value not in (False, None):
                return float(value)
    return None


def _phrases(phrases, name):
    return sorted((p.lower().strip() for p in (phrases(name) or []) if p.strip()), key=len, reverse=True)


def measures(utterance: str, lang: str, phrases):
    """Every number said with a unit: [(value in base units, symbol said)]."""
    text = " " + re.sub(r"\s+", " ", (utterance or "").lower()) + " "
    text = re.sub(r"(\d)\s*(v|a|ω|w|kg|ma)\b", r"\1 \2", text)
    # every unit phrase found, the longest first – "kilo ohm" is not "kilo"
    found = []
    for symbol, name in VOC.items():
        for p in _phrases(phrases, "unit_" + name):
            for m in re.finditer(rf"(?<![\w]){re.escape(p)}(?![\w])", text):
                found.append((m.end() - m.start(), m.start(), m.end(), symbol))
    hits, taken = [], []
    for _, start, end, symbol in sorted(found, key=lambda f: (-f[0], f[1])):
        if any(start < b and a < end for a, b in taken):
            continue
        value = _number(text[:start].rstrip(" =:"), lang)
        if value is not None:
            hits.append((start, value, symbol))
            taken.append((start, end))
    return [(v, s) for _, v, s in sorted(hits)]


def _letters(utterance: str):
    """"U er 9" / "R = 3": values given by their letter, without a unit."""
    out = {}
    for letter, value in re.findall(rf"\b([urip])\s*(?:=|er|is|es|ist|est|é|är|er lig med)\s*({NUMBER})", utterance.lower()):
        out[letter] = float(value.replace(",", "."))
    return out


def said(utterance: str, phrases, name: str) -> bool:
    low = f" {(utterance or '').lower()} "
    return any(re.search(rf"(?<![\w]){re.escape(p)}(?![\w])", low) for p in _phrases(phrases, name))


def ohms_law(utterance: str, lang: str, phrases):
    """{"find", "u", "r", "i", "milli"} for an Ohm's-law question, or None."""
    values, milli = {}, False
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        if base in QUANTITY:
            values.setdefault(QUANTITY[base], base_value)
            milli = milli or symbol == "mA"
    for letter, value in _letters(utterance).items():
        values.setdefault(letter, value)
    find = None
    for key in ("p", "i", "u", "r"):          # "effekten" before "strømmen": power may need the current first
        if said(utterance, phrases, f"find_{key}") and key not in values:
            find = key
            break
    known = {k: v for k, v in values.items() if k in ("u", "r", "i")}
    if find is None and len(known) == 2:
        find = ({"u", "r", "i"} - set(known)).pop()
    if find is None or len(known) < 2 or any(v == 0 for v in known.values()):
        return None
    return {"find": find, **known, "milli": milli}


def planet_weight(utterance: str, lang: str, phrases, bodies):
    """{"body", "m", "ask"} for "what would I weigh on the Moon?", or None.
    ``m`` is missing when no weight was said."""
    body = None
    best = 0
    for b in bodies:
        for p in _phrases(phrases, f"body_{b}"):
            if len(p) > best and said(utterance, lambda _n, p=p: [p], "x"):
                body, best = b, len(p)
    if body is None or not said(utterance, phrases, "weigh"):
        return None
    mass = None
    for value, symbol in measures(utterance, lang, phrases):
        v, base = to_base(value, symbol)
        if base == "kg":
            mass = v
            break
    if mass is None:
        m = re.search(rf"({NUMBER})", utterance)
        mass = float(m.group(1).replace(",", ".")) if m else None
    return {"body": body, "m": mass, "ask": "newton" if said(utterance, phrases, "ask_newton") else "kg"}
