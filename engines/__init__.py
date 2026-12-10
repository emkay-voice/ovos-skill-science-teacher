"""The Science Teacher's engines, one module per kind of problem.

A new kind of problem = a new module here with an ``Engine`` subclass, its
levels in ``curriculum/levels/<id>.yaml`` and its texts in ``locale/``.
"""
from .circuits import Circuits
from .density import Density
from .electromagnet import Electromagnet
from .energy import Energy
from .half_life import HalfLife
from .hot_cold import HotCold
from .lever import Lever
from .light import Light
from .magnetism import Magnetism
from .motion import Motion
from .newton import Newton
from .ohms_law import OhmsLaw
from .periodic_table import PeriodicTable
from .ph_scale import PhScale
from .planet_weight import PlanetWeight
from .pressure import Pressure
from .reactions import Reactions
from .sound import Sound
from .states import States
from .temperature import Temperature
from .waves import Waves


def all_engines():
    return [PlanetWeight(), OhmsLaw(), PeriodicTable(), Density(), PhScale(), Temperature(), Energy(), Pressure(),
            Magnetism(), Waves(), Motion(), Lever(), Newton(), HalfLife(),
            HotCold(), States(), Light(), Sound(), Circuits(), Electromagnet(), Reactions()]
