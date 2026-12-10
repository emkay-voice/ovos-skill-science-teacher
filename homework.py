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

from .units import VOC, tidy, to_base

NUMBER = r"-?\d+(?:[.,]\d+)?"
QUANTITY = {"A": "i", "V": "u", "Ω": "r", "W": "p"}


#: "minus" in Emkay's languages – "minus 40 grader"
MINUS = r"(?:minus|moins|menos|meno|menys|ken)"


def _number(text: str, lang: str):
    """A number at the end of ``text`` – digits, or a number said in words; "minus 40" is -40."""
    m = re.search(rf"({NUMBER})\s*$", text)
    if m:
        value = float(m.group(1).replace(",", "."))
        if value > 0 and re.search(rf"\b{MINUS}\s*$", text[:m.start()]):
            value = -value
        return value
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


def _longest(utterance: str, candidates: dict):
    """The id whose phrase is said, the longest phrase winning: {id: [phrases]} -> id or None."""
    low = f" {(utterance or '').lower()} "
    best, best_len = None, 0
    for key, phrases in candidates.items():
        for p in phrases:
            p = p.lower().strip()
            if p and len(p) > best_len and re.search(rf"(?<![\w]){re.escape(p)}(?![\w])", low):
                best, best_len = key, len(p)
    return best


def _numbers(utterance: str):
    return [float(n.replace(",", ".")) for n in re.findall(NUMBER, utterance or "")]


def periodic(utterance: str, lang: str, phrases):
    """{"form", "element" or "z"} for "which element has number 8?", "how many
    protons does carbon have?", "is sodium a metal?" – or None."""
    from .tables import by_z, elements, heard_as
    eid = _longest(utterance, {e: heard_as(e, lang) for e in elements()})
    z = None
    for n in _numbers(utterance):
        if n.is_integer() and int(n) in by_z():
            z = int(n)
            break
    if z is None and said(utterance, phrases, "number_word"):
        after = re.split("|".join(re.escape(p) for p in _phrases(phrases, "number_word")), utterance.lower())[-1]
        n = _number(after.strip().split(" ")[0] if after.strip() else "", lang)
        if n and float(n).is_integer() and int(n) in by_z():
            z = int(n)
    for form in ("neutrons", "electrons", "protons"):
        if said(utterance, phrases, f"find_{form}") and eid:
            return {"form": form, "element": eid}
    if said(utterance, phrases, "find_element") and z:
        return {"form": "name", "z": z}
    if eid and said(utterance, phrases, "find_number"):
        return {"form": "number", "element": eid}
    if eid and said(utterance, phrases, "find_kind"):
        return {"form": "kind", "element": eid}
    return None


def density(utterance: str, lang: str, phrases, materials):
    """{"material"} for "does ice float?", {"m", "v", "float"} for "what is the
    density of a block of 200 g and 250 cm³?" – or None."""
    floating = said(utterance, phrases, "find_float")
    if floating:
        mid = _longest(utterance, {m: phrases(f"material_{m}") or [] for m in materials})
        if mid:
            return {"material": mid}
    if not (floating or said(utterance, phrases, "find_density")):
        return None
    m = v = None
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        if base == "kg" and m is None:
            m = base_value * 1000
        elif base == "cm³" and v is None:
            v = base_value
    if m and v:
        return {"m": round(m, 6), "v": round(v, 6), "float": floating and not said(utterance, phrases, "find_density")}
    return None


def ph_question(utterance: str, lang: str, phrases, things):
    """{"thing_ph"} for "is vinegar an acid?", {"ph"} for "is pH 9 acidic?" – or None."""
    if not said(utterance, phrases, "find_ph"):
        return None
    tid = _longest(utterance, {t: phrases(f"opt_{t}") or [] for t in things})
    if tid:
        return {"thing_ph": tid}
    if re.search(r"\bph\b", (utterance or "").lower()):
        numbers = _numbers(utterance)
        if numbers and 0 <= numbers[0] <= 14:
            return {"ph": int(numbers[0]) if numbers[0].is_integer() else numbers[0]}
    return None


TEMPERATURES = ("°C", "K", "°F")


def _units_named(utterance: str, phrases, symbols):
    """The units among ``symbols`` that are named, with or without a number, in the order said."""
    text = " " + re.sub(r"\s+", " ", (utterance or "").lower()) + " "
    found = []
    for symbol in symbols:
        for p in _phrases(phrases, "unit_" + VOC[symbol]):
            for m in re.finditer(rf"(?<![\w]){re.escape(p)}(?![\w])", text):
                found.append((m.end() - m.start(), m.start(), m.end(), symbol))
    named, taken = [], []
    for _, start, end, symbol in sorted(found, key=lambda f: (-f[0], f[1])):
        if not any(start < b and a < end for a, b in taken):
            named.append((start, symbol))
            taken.append((start, end))
    return [s for _, s in sorted(named)]


def temperature(utterance: str, lang: str, phrases):
    """{"value", "from", "to"} for "how many kelvin is 20 degrees Celsius?" – or None."""
    given = [(v, s) for v, s in measures(utterance, lang, phrases) if s in TEMPERATURES]
    if not given:
        return None
    value, src = given[0]
    dst = next((s for s in _units_named(utterance, phrases, TEMPERATURES) if s != src), None)
    return {"value": value, "from": src, "to": dst} if dst else None


def energy(utterance: str, lang: str, phrases):
    """{"w", "hours", "minutes"} for "how many kWh does a 2000 W kettle use in 6 minutes?" – or None."""
    if not said(utterance, phrases, "find_energy"):
        return None
    watts = hours = minutes = None
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        if base == "W" and watts is None:
            watts = base_value
        elif base == "h" and hours is None:
            hours = base_value
            minutes = value if symbol == "min" else None
    return {"w": watts, "hours": hours, "minutes": minutes} if watts and hours else None


def pressure(utterance: str, lang: str, phrases):
    """{"h"} for "what is the pressure 30 metres under water?", {"f", "a"} for
    "what is the pressure when 600 N presses on 2 m²?" – or None."""
    if not (said(utterance, phrases, "find_pressure") or said(utterance, phrases, "under_water")):
        return None
    got = {}
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        got.setdefault(base, base_value)
    if got.get("N") and got.get("m²"):
        return {"f": got["N"], "a": got["m²"]}
    if got.get("m") and said(utterance, phrases, "under_water"):
        return {"h": got["m"]}
    return None


def magnetic(utterance: str, phrases, things):
    """{"material_m"} for "is copper magnetic?" – or None."""
    if not said(utterance, phrases, "find_magnetic"):
        return None
    tid = _longest(utterance, {t: phrases(f"material_m_{t}") or [] for t in things})
    return {"material_m": tid} if tid else None


def thunder(utterance: str, lang: str, phrases):
    """{"t"} for "how far away is the lightning if the thunder comes after 6 seconds?" – or None."""
    if not said(utterance, phrases, "find_thunder"):
        return None
    seconds = [v for v, s in measures(utterance, lang, phrases) if s == "s"]
    return {"t": seconds[0]} if seconds else None


def motion(utterance: str, lang: str, phrases):
    """Two of {"s" (km), "t" (h), "v" (km/h)} for "what is the speed if you drive 120 km in
    2 hours?", or {"kmh"} for "how many metres per second is 72 km/h?" – or None."""
    if not said(utterance, phrases, "find_motion") and not said(utterance, phrases, "unit_metre_per_second"):
        return None
    got = {}
    for value, symbol in measures(utterance, lang, phrases):
        if symbol == "km":
            got.setdefault("s", value)
        elif symbol in ("h", "min"):
            got.setdefault("t", to_base(value, symbol)[0])
        elif symbol == "km/h":
            got.setdefault("v", value)
    if len(got) >= 2:
        return got
    if list(got) == ["v"] and said(utterance, phrases, "unit_metre_per_second"):
        return {"kmh": got["v"]}
    return None


def newton(utterance: str, lang: str, phrases):
    """{"m", "a"} for "what is the force when 2 kg speeds up by 3 m/s²?", {"f", "m"} for the
    acceleration, {"t", "fall"} for "how fast does a stone fall after 3 seconds?" – or None."""
    got = {}
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        got.setdefault({"kg": "m", "m/s²": "a", "N": "f", "h": "t"}.get(base, base), base_value)
    if got.get("m") and got.get("a") and said(utterance, phrases, "find_force"):
        return {"m": got["m"], "a": got["a"]}
    if got.get("f") and got.get("m") and said(utterance, phrases, "find_acceleration"):
        return {"f": got["f"], "m": got["m"]}
    if got.get("t") and said(utterance, phrases, "find_fall"):
        far = said(utterance, phrases, "find_fall_distance")
        return {"t": tidy(got["t"] * 3600), "fall": "distance" if far else "speed"}
    return None


def wave(utterance: str, lang: str, phrases):
    """{"f"} for "what is the wavelength of a 170 hertz note?", {"l"} for "what is the
    frequency of a sound wave 2 metres long?" – or None."""
    got = {}
    for value, symbol in measures(utterance, lang, phrases):
        got.setdefault(symbol, value)
    if got.get("Hz") and said(utterance, phrases, "find_wavelength"):
        return {"f": got["Hz"]}
    if got.get("m") and said(utterance, phrases, "find_frequency"):
        return {"l": got["m"]}
    return None


def seesaw(utterance: str, lang: str, phrases):
    """{"m1", "a1", "m2"} for "where must 40 kilos sit on the seesaw, if 30 kilos sit 2 metres
    out?" – the weight said just before the distance is the one sitting there. Or None."""
    if not said(utterance, phrases, "find_lever"):
        return None
    said_in_order = [to_base(v, s) for v, s in measures(utterance, lang, phrases)]
    said_in_order = [(base, value) for value, base in said_in_order if base in ("kg", "m")]
    if sorted(b for b, _ in said_in_order) != ["kg", "kg", "m"]:
        return None
    k = [b for b, _ in said_in_order].index("m")
    if k == 0:
        return None
    m1 = said_in_order[k - 1][1]
    m2 = next(v for i, (b, v) in enumerate(said_in_order) if b == "kg" and i != k - 1)
    return {"m1": m1, "a1": said_in_order[k][1], "m2": m2}


def half_life(utterance: str, lang: str, phrases):
    """{"start", "n"} for "how much is left of 800 grams after 3 half-lives?" – or None."""
    if not said(utterance, phrases, "find_half_life"):
        return None
    grams = [to_base(v, s)[0] * 1000 for v, s in measures(utterance, lang, phrases) if to_base(v, s)[1] == "kg"]
    if not grams:
        return None
    start = tidy(grams[0])
    others = [n for n in _numbers(utterance) if n != start]
    if not others:
        low = (utterance or "").lower()
        p = next((p for p in _phrases(phrases, "find_half_life") if p in low), None)
        n = _number(low.split(p)[0], lang) if p else None
        others = [n] if n else []
    return {"start": start, "n": others[0]} if others else None


def _items_said(utterance: str, phrases, ids):
    """The everyday things named (heard by opt_<id>.voc), in the order said, the longest phrase first."""
    low = f" {(utterance or '').lower()} "
    found = []
    for i in ids:
        for p in _phrases(phrases, f"opt_{i}"):
            for m in re.finditer(rf"(?<![\w]){re.escape(p)}(?![\w])", low):
                found.append((m.end() - m.start(), m.start(), m.end(), i))
    named, taken = [], []
    for _, start, end, i in sorted(found, key=lambda f: (-f[0], f[1])):
        if not any(start < b and a < end for a, b in taken) and i not in [n for _, n in named]:
            named.append((start, i))
            taken.append((start, end))
    return [i for _, i in sorted(named)]


def compare(utterance: str, phrases, ids, more: str, less: str):
    """{"item", "item_2", "form"} for "what is warmer, tea or bath water?" (``more`` and
    ``less`` name the forms, heard by find_<form>.voc) – or None."""
    form = more if said(utterance, phrases, f"find_{more}") else less if said(utterance, phrases, f"find_{less}") \
        else None
    items = _items_said(utterance, phrases, ids) if form else []
    return {"item": items[0], "item_2": items[1], "form": form} if len(items) >= 2 else None


def item_question(utterance: str, phrases, ids, find: str):
    """{"item"} for "is steam a gas?" (find_state) or "does light go through baking paper?"
    (find_light) – or None."""
    if not said(utterance, phrases, f"find_{find}"):
        return None
    items = _items_said(utterance, phrases, ids)
    return {"item": items[0]} if items else None


def circuit(utterance: str, lang: str, phrases):
    """{"layout", "r1", "r2"} for "what is the total resistance of 6 ohm and 3 ohm in parallel?",
    with "u" for "what is the current when 12 volts go through 4 ohm and 2 ohm in series?" – or None."""
    layout = "parallel" if said(utterance, phrases, "find_parallel") else \
        "series" if said(utterance, phrases, "find_series") else None
    if not layout:
        return None
    ohms, volts = [], []
    for value, symbol in measures(utterance, lang, phrases):
        base_value, base = to_base(value, symbol)
        if base == "Ω":
            ohms.append(base_value)
        elif base == "V":
            volts.append(base_value)
    if len(ohms) != 2:
        return None
    found = {"layout": layout, "r1": ohms[0], "r2": ohms[1]}
    if volts and layout == "series":
        found["u"] = volts[0]
    return found
