"""Explanations with a picture in your head, at three levels.

Every concept is explained three ways – ``concept_<name>_simple`` (a picture:
current is water in a pipe), ``concept_<name>_normal`` (the words and the
rule) and ``concept_<name>_technical`` (more physics, more numbers). The
levels, the start level from the learner's grade and "explain it simpler" /
"more technical" are teacher-core's (its explain.py); this module says which
concepts the science teacher has, which engine shows each, and its pictures.

``concept_<name>.voc`` holds what is asked ("hvad er ohms lov", "what is
voltage"); ``concept_title_<name>`` is written at the top of the board.
"""
from ovos_teacher_core import explain as core
from ovos_teacher_core.explain import LEVELS, move, start_level  # noqa: F401 – teacher-core's levels

#: concept -> the engine whose problems show it (None: shown by an experiment)
CONCEPTS = {
    "ohms_law": "ohms_law", "voltage": "ohms_law", "current": "ohms_law", "resistance": "ohms_law",
    "power": "ohms_law",
    "mass_weight": "planet_weight", "gravity": "planet_weight",
    "static_electricity": None, "falling": None,
    "atom": "periodic_table", "element": "periodic_table", "periodic_table": "periodic_table",
    "density": "density", "acids_bases": "ph_scale", "ph": "ph_scale",
    "magnetism": "magnetism", "temperature": "temperature", "energy": "energy", "pressure": "pressure",
    "vacuum": "pressure",
    "light": "waves", "sound": "waves", "waves": "waves", "speed": "motion", "friction": None, "lever": "lever",
    "newtons_laws": "newton", "radioactivity": "half_life",
    "states_of_matter": "states", "shadow": "light", "sky_blue": None,
    "circuits": "circuits", "electromagnet": "electromagnet", "chemical_reaction": "reactions", "rust": "reactions",
}
#: the concept a topic's lesson is about – what "explain it simpler" means there
FOR_ENGINE = {"ohms_law": "ohms_law", "planet_weight": "mass_weight", "periodic_table": "periodic_table",
              "density": "density", "ph_scale": "ph", "temperature": "temperature", "energy": "energy",
              "pressure": "pressure", "magnetism": "magnetism", "waves": "waves", "motion": "speed",
              "lever": "lever", "newton": "newtons_laws", "half_life": "radioactivity",
              "hot_cold": "temperature", "states": "states_of_matter", "light": "shadow", "sound": "sound",
              "circuits": "circuits", "electromagnet": "electromagnet", "reactions": "chemical_reaction"}
#: concepts with a picture drawn on the board while they are explained
PICTURES = {"ohms_law": "water_pipe", "voltage": "water_pipe", "current": "water_pipe",
            "resistance": "water_pipe", "atom": "atom", "ph": "ph_scale", "acids_bases": "ph_scale"}


def find(utterance: str, phrases):
    """The concept asked about – the longest phrase wins ("ohms lov" over "lov")."""
    return core.find(utterance, CONCEPTS, phrases)
