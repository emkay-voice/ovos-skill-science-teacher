"""Explanations with a picture in your head, at three levels.

Every concept is explained three ways – ``concept_<name>_simple`` (a picture:
current is water in a pipe), ``concept_<name>_normal`` (the words and the
rule) and ``concept_<name>_technical`` (more physics, more numbers). The
level to start at follows the learner's grade; "explain it simpler" and
"more technical" move one level and always work: after an answer, in a
lesson, in an experiment, or on their own.

``concept_<name>.voc`` holds what is asked ("hvad er ohms lov", "what is
voltage"); ``concept_title_<name>`` is written at the top of the board.
"""
import re

from ovos_teacher_core.grades import GRADE_IDS

LEVELS = ["simple", "normal", "technical"]

#: concept -> the engine whose problems show it (None: shown by an experiment)
CONCEPTS = {
    "ohms_law": "ohms_law", "voltage": "ohms_law", "current": "ohms_law", "resistance": "ohms_law",
    "power": "ohms_law",
    "mass_weight": "planet_weight", "gravity": "planet_weight",
    "static_electricity": None, "falling": None,
}
#: the concept a topic's lesson is about – what "explain it simpler" means there
FOR_ENGINE = {"ohms_law": "ohms_law", "planet_weight": "mass_weight"}
#: concepts with a picture drawn on the board while they are explained
PICTURES = {"ohms_law": "water_pipe", "voltage": "water_pipe", "current": "water_pipe",
            "resistance": "water_pipe"}


def start_level(grade) -> str:
    """Where to start: the picture for the youngest, the technical one for grown-ups."""
    if not grade or grade not in GRADE_IDS:
        return "normal"
    i = GRADE_IDS.index(grade)
    if i <= GRADE_IDS.index("g4"):
        return "simple"
    if i >= GRADE_IDS.index("g10"):
        return "technical"
    return "normal"


def move(level: str, way: str):
    """One level simpler (way -1) or more technical (+1) – None at the end."""
    i = LEVELS.index(level) + way
    return LEVELS[i] if 0 <= i < len(LEVELS) else None


def find(utterance: str, phrases):
    """The concept asked about – the longest phrase wins ("ohms lov" over "lov")."""
    low = f" {(utterance or '').lower()} "
    best, best_len = None, 0
    for name in CONCEPTS:
        for phrase in phrases(f"concept_{name}") or []:
            p = phrase.lower().strip()
            if p and len(p) > best_len and re.search(rf"(?<!\w){re.escape(p)}(?!\w)", low):
                best, best_len = name, len(p)
    return best
