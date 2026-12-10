"""The Science Teacher's engines, one module per kind of problem.

A new kind of problem = a new module here with an ``Engine`` subclass, its
levels in ``curriculum/levels/<id>.yaml`` and its texts in ``locale/``.
"""
from .density import Density
from .energy import Energy
from .magnetism import Magnetism
from .ohms_law import OhmsLaw
from .periodic_table import PeriodicTable
from .ph_scale import PhScale
from .planet_weight import PlanetWeight
from .pressure import Pressure
from .temperature import Temperature


def all_engines():
    return [PlanetWeight(), OhmsLaw(), PeriodicTable(), Density(), PhScale(), Temperature(), Energy(), Pressure(),
            Magnetism()]
