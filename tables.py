"""The teacher's small data tables (``data/*.yaml``), each line with its source and date.

Only public-domain facts and our own small tables live here (NASA's and
NIST's numbers are works of the US government). Data under another licence
never goes in this package – see ovos-teacher-core's docs/DATA.md.
"""
from functools import lru_cache
from os.path import dirname, join

import yaml

DATA = join(dirname(__file__), "data")


@lru_cache(maxsize=None)
def load(name: str) -> dict:
    with open(join(DATA, f"{name}.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def gravity() -> dict:
    """body -> {"g": m/s², "rule": [times|divide, n], "source", "checked"}"""
    return load("gravity")


def constant(name: str) -> float:
    return load("constants")[name]["value"]
