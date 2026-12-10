"""The Science Teacher's engines, one module per kind of problem.

A new kind of problem = a new module here with an ``Engine`` subclass, its
levels in ``curriculum/levels/<id>.yaml`` and its texts in ``locale/``.
"""
from .ohms_law import OhmsLaw
from .planet_weight import PlanetWeight


def all_engines():
    return [PlanetWeight(), OhmsLaw()]
