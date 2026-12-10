"""How the Science Teacher's values are said and written, and how answers are heard.

* Numbers are said and written as the language writes them: 1,5 in Danish,
  1.5 in English (``units.written``).
* Ids become words from the teacher's dialogs: the thing in the circuit
  ("thing": "lamp" -> "en lampe"), the unit ("unit": "A" -> "ampere"), the
  planet ("body": "moon" -> "Månen").
* An answer is the number said, with the unit said with it – "3 ampere",
  "250 milliampere", "tre" – as a :class:`units.Measured`, or an element
  named (by its name in the language, another name for it, or its English one). The units are heard
  by ``unit_<name>.voc``; the longest phrase wins, so "milliampere" isn't
  taken for "ampere".
"""
from ovos_teacher_core.engine import CHOICE, NUMBER
from ovos_teacher_core.skill import default_parse
from ovos_teacher_core.speech import found as speech_found

from .units import VOC, Measured, written

#: data fields that hold an id, and the dialog that says it
WORDS = {"thing": "thing_", "body": "body_", "unit": "unitword_", "kind": "word_", "state": "word_",
         "material": "material_", "thing_ph": "phthing_", "thing_ph_2": "phthing_", "lower": "phthing_",
         "shape": "shape_", "device": "device_", "material_m": "material_m_", "pole_a": "pole_", "pole_b": "pole_",
         "item": "item_", "item_2": "item_", "warm": "item_", "cold": "item_", "deep": "item_", "high": "item_",
         "side": "word_"}
#: fields whose value may be any choice: an element, a thing on the pH scale or a word
CHOICE_FIELDS = ("answer", "choices")


def word(value, lang, line):
    """A choice said: an element's name, a thing on the pH scale, ``word_<id>`` – or an
    everyday thing, ``item_<id>`` ("which is warmer: the oven or the fridge?")."""
    from .tables import elements, name, ph
    if value in elements():
        return name(value, lang)
    for prefix in ("phthing_" if value in ph() else "word_", "item_"):
        try:
            return line(prefix + value)
        except KeyError:
            pass
    return None


def say_value(value, field, lang, line):
    """How a value is said; ``line(key)`` gives a line from the teacher's dialogs."""
    if field == "element" and isinstance(value, str):
        from .tables import name
        return name(value, lang)
    if field == "symbol" and isinstance(value, str):
        return " ".join(value.upper())       # spelt: "F E"
    if field in CHOICE_FIELDS and isinstance(value, list):
        names = [word(v, lang, line) or str(v) for v in value]
        if len(names) < 2:
            return names[0] if names else ""
        return f'{", ".join(names[:-1])} {line("word_or")} {names[-1]}'
    if field in CHOICE_FIELDS and isinstance(value, str):
        return word(value, lang, line)
    if field in WORDS and isinstance(value, str):
        key = VOC.get(value, value) if field == "unit" else value
        try:
            return line(WORDS[field] + key)
        except KeyError:
            return None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return written(value, lang)
    return None


def write_value(value, field, lang, line):
    if field in ("unit", "symbol") and isinstance(value, str):
        return value                       # the symbol: A, V, Ω, Fe
    if (field in WORDS or field in CHOICE_FIELDS or field == "element") and isinstance(value, (str, list)):
        return say_value(value, field, lang, line)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return written(value, lang)
    return None


def parse_answer(utterance, problem, lang, phrases):
    """The number said, and the unit with it – or the element named. Other
    named choices are heard by teacher-core from opt_<choice>.voc."""
    if problem is not None and problem.kind == CHOICE:
        from .tables import elements, heard_as
        if any(c in elements() for c in problem.choices):
            found = speech_found(utterance, {c: heard_as(c, lang) for c in problem.choices if c in elements()})
            if found:
                return max(found, key=lambda hit: len(hit[2]))[0]
        return default_parse(utterance, problem, lang)
    if problem is not None and problem.kind != NUMBER:
        return default_parse(utterance, problem, lang)
    from .homework import measures            # a number followed by its unit: "3 ampere", "250 mA"
    found = measures(utterance, lang, phrases)
    if found:
        value, unit = found[-1]
        return Measured(int(value) if float(value).is_integer() else value, unit)
    value = default_parse(utterance, problem, lang)
    if value is None:
        return None
    return Measured(value, None)
