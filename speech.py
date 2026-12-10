"""How the Science Teacher's values are said and written, and how answers are heard.

* Numbers are said and written as the language writes them: 1,5 in Danish,
  1.5 in English (``units.written``).
* Ids become words from the teacher's dialogs: the thing in the circuit
  ("thing": "lamp" -> "en lampe"), the unit ("unit": "A" -> "ampere"), the
  planet ("body": "moon" -> "Månen").
* An answer is the number said, with the unit said with it – "3 ampere",
  "250 milliampere", "tre" – as a :class:`units.Measured`. The units are heard
  by ``unit_<name>.voc``; the longest phrase wins, so "milliampere" isn't
  taken for "ampere".
"""
from ovos_teacher_core.engine import CHOICE, NUMBER
from ovos_teacher_core.skill import default_parse
from ovos_teacher_core.speech import found as speech_found

from .units import VOC, Measured, written

#: data fields that hold an id, and the dialog that says it
WORDS = {"thing": "thing_", "body": "body_", "unit": "unitword_"}


def say_value(value, field, lang, line):
    """How a value is said; ``line(key)`` gives a line from the teacher's dialogs."""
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
    if field == "unit" and isinstance(value, str):
        return value                       # the symbol: A, V, Ω
    if field in WORDS and isinstance(value, str):
        return say_value(value, field, lang, line)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return written(value, lang)
    return None


def parse_answer(utterance, problem, lang, phrases, found_core=lambda utterance, name: False):
    """The number said, and the unit with it – or the choice said.
    ``found_core(utterance, name)``: is a phrase of teacher-core's own voc said."""
    if problem is not None and problem.kind == CHOICE:
        # a guess in an experiment: opt_<choice>.voc, or "the first one" (teacher-core's words)
        found = speech_found(utterance, {c: phrases(f"opt_{c}") or [] for c in problem.choices})
        if found:
            return max(found, key=lambda hit: len(hit[2]))[0]
        for n, word in enumerate(("choice_first", "choice_second", "choice_third")):
            if n < len(problem.choices) and found_core(utterance, word):
                return problem.choices[n]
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
