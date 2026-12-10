"""The teacher's small data tables (``data/*.yaml``), each line with its source and date.

Only public-domain or CC0 facts and our own small tables live here: NASA's,
NIST's, NOAA's and PubChem's numbers are works of the US government, and
Wikidata is CC0. Data under another licence never goes in this package – see
ovos-teacher-core's docs/DATA.md.
"""
from functools import lru_cache
from os.path import dirname, join

import yaml

DATA = join(dirname(__file__), "data")

#: the elements the lower levels use: the first twenty, and the ones from everyday life
FIRST_20 = ["hydrogen", "helium", "lithium", "beryllium", "boron", "carbon", "nitrogen", "oxygen", "fluorine",
            "neon", "sodium", "magnesium", "aluminium", "silicon", "phosphorus", "sulfur", "chlorine", "argon",
            "potassium", "calcium"]
EVERYDAY = ["iron", "copper", "zinc", "silver", "tin", "iodine", "gold", "mercury", "lead", "uranium"]


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    with open(join(DATA, f"{name}.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def gravity() -> dict:
    """body -> {"g": m/s², "rule": [times|divide, n], "source", "checked"}"""
    return load("gravity")


def constant(name: str) -> float:
    return load("constants")[name]["value"]


def elements() -> dict:
    """element id ("oxygen") -> {"z", "symbol", "mass", "kind", "state", "names", "hear", …}"""
    return load("elements")


def element_pool(name: str) -> list:
    """"first_20", "common" (the first twenty and the everyday ones) or "all"."""
    if name == "first_20":
        return list(FIRST_20)
    if name == "common":
        return FIRST_20 + EVERYDAY
    return list(elements())


@lru_cache(maxsize=None)
def by_z() -> dict:
    return {v["z"]: k for k, v in elements().items()}


def name(eid: str, lang: str) -> str:
    names = elements()[eid]["names"]
    return names.get(lang) or names.get("en-US") or eid


def heard_as(eid: str, lang: str) -> list:
    """Every name an element is heard by in a language: its name, the other
    names Wikidata gives, and its English name (many say "oxygen" in any language)."""
    e = elements()[eid]
    out = [e["names"].get(lang), *e.get("hear", {}).get(lang, []), e["names"].get("en-US")]
    return sorted({n.lower() for n in out if n}, key=len, reverse=True)


def place(z: int):
    """(period, group, f_column) as the element stands in the table: group 1–18,
    or for the lanthanides and actinides group None and their column 0–14 in the
    two rows under the table."""
    ends = [2, 10, 18, 36, 54, 86, 118]
    period = next(i + 1 for i, end in enumerate(ends) if z <= end)
    start = ([0] + ends)[period - 1] + 1
    k = z - start
    if period == 1:
        return 1, 1 if z == 1 else 18, None
    if period in (2, 3):
        return period, k + 1 if k < 2 else k + 11, None
    if period in (4, 5):
        return period, k + 1, None
    if k < 2:
        return period, k + 1, None
    if k < 17:                          # lanthanides 57–71, actinides 89–103
        return period, None, k - 2
    return period, k - 13, None


def isotopes() -> dict:
    """element id -> {"a": the most common isotope's mass number, "source", "checked"}"""
    return load("isotopes")


def materials() -> dict:
    """material -> {"density": g/cm³, "floats": bool (None for water), "source", "checked"}"""
    return load("materials")


def ph() -> dict:
    """thing -> {"ph", "source", "checked"}"""
    return load("ph")


def ph_kind(value: float) -> str:
    """acid below 7, neutral at 7, base above."""
    return "acid" if value < 7 else "neutral" if value == 7 else "base"
