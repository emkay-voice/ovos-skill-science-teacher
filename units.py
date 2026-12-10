"""Units, and answers that carry one.

An answer is heard as a number *and* the unit said with it ("3 ampere",
"250 milliampere", "tre"). :class:`Measured` is a float that remembers the
unit, so everything in teacher-core that compares numbers still works, and
an engine's ``check`` can say "right number – but which unit?".

``unit`` is the unit's symbol ("A", "mA", "V", "kg") when one was said,
``None`` when none was, and the attribute is missing on a plain number
(a test, or a step asked as a small question) – then only the number counts.
"""

#: symbol -> (base unit, factor to the base unit)
UNITS = {
    "A": ("A", 1), "mA": ("A", 0.001),
    "V": ("V", 1), "mV": ("V", 0.001), "kV": ("V", 1000),
    "Ω": ("Ω", 1), "kΩ": ("Ω", 1000),
    "W": ("W", 1), "kW": ("W", 1000),
    "kg": ("kg", 1), "g": ("kg", 0.001),
    "N": ("N", 1),
    "g/cm³": ("g/cm³", 1), "kg/m³": ("g/cm³", 0.001),
    "cm³": ("cm³", 1), "ml": ("cm³", 1), "l": ("cm³", 1000),
    "°C": ("°C", 1), "K": ("K", 1), "°F": ("°F", 1),
    "kWh": ("kWh", 1), "Wh": ("kWh", 0.001), "J": ("J", 1), "kJ": ("J", 1000), "MJ": ("J", 1000000),
    "Pa": ("Pa", 1), "kPa": ("Pa", 1000), "bar": ("Pa", 100000),
    "m²": ("m²", 1), "cm²": ("m²", 0.0001),
    "h": ("h", 1), "min": ("h", 1 / 60), "s": ("h", 1 / 3600), "m": ("m", 1),
    "km": ("m", 1000), "km/h": ("m/s", 1 / 3.6), "m/s": ("m/s", 1), "m/s²": ("m/s²", 1), "Hz": ("Hz", 1),
}

#: the voc file that hears each unit (locale/<lang>/unit_<name>.voc)
VOC = {"A": "ampere", "mA": "milliampere", "V": "volt", "mV": "millivolt", "kV": "kilovolt",
       "Ω": "ohm", "kΩ": "kiloohm", "W": "watt", "kW": "kilowatt",
       "kg": "kilogram", "g": "gram", "N": "newton",
       "g/cm³": "gram_per_cm3", "kg/m³": "kilogram_per_m3", "cm³": "cubic_centimetre", "ml": "millilitre",
       "l": "litre", "°C": "celsius", "K": "kelvin", "°F": "fahrenheit", "kWh": "kilowatt_hour",
       "Wh": "watt_hour", "J": "joule", "kJ": "kilojoule", "MJ": "megajoule", "Pa": "pascal", "kPa": "kilopascal",
       "bar": "bar", "m²": "square_metre", "cm²": "square_centimetre", "h": "hour", "min": "minute", "s": "second", "m": "metre",
       "km": "kilometre", "km/h": "kilometre_per_hour", "m/s": "metre_per_second", "m/s²": "metre_per_second_squared",
       "Hz": "hertz"}


class Measured(float):
    """A number heard with the unit said after it (or None: no unit said)."""

    def __new__(cls, value, unit=None):
        obj = super().__new__(cls, value)
        obj.unit = unit
        return obj

    def __repr__(self):
        return f"Measured({float(self)!r}, {self.unit!r})"


class UnitCheck:
    """``check`` for an engine whose answers have a unit (``problem.data["unit"]``).
    A right value in another unit of the same quantity counts (300 kPa for 3 bar).

    A right number in another unit of the same kind (250 mA for 0.25 A) is
    right. A right number with a unit of another kind ("3 volt" for a current)
    is nearly – ``wrong_unit``. With ``problem.data["units"]`` the unit must be
    said: a right number without one is nearly – ``forgot_unit``."""

    def check(self, problem, answer):
        from ovos_teacher_core.engine import Check, Engine, Verdict
        if answer is None:
            return Check(Verdict.WRONG)
        if problem.choices:                      # a named choice – nothing to measure
            return Engine.check(self, problem, answer)
        unit = getattr(answer, "unit", "?")
        want = problem.data.get("unit")
        value = float(answer)
        if unit not in ("?", None) and unit in UNITS:
            value, base = to_base(value, unit)
            if want in UNITS and UNITS[want][0] == base:
                value, base = round(value / UNITS[want][1], 9), want     # 300 kPa for 3 bar
            if base != want:
                plain = Engine.check(self, problem, tidy(value))
                if plain.right:
                    return Check(Verdict.NEARLY, "wrong_unit")
                return Check(Verdict.WRONG, plain.mistake or "wrong_unit")
        verdict = Engine.check(self, problem, tidy(value))
        if verdict.right and unit is None and problem.data.get("units"):
            return Check(Verdict.NEARLY, "forgot_unit")
        return verdict


def to_base(value: float, unit: str):
    """(value in the base unit, base unit): 250 mA -> (0.25, "A")."""
    base, factor = UNITS[unit]
    return round(value * factor, 9), base


def tidy(x: float):
    """A whole number as an int, else rounded to three decimals."""
    x = round(float(x), 6)
    return int(x) if x.is_integer() else round(x, 3)


def written(x, lang: str) -> str:
    """A number as it is written in the language: 1,5 in Danish, 1.5 in English."""
    x = tidy(x)
    text = str(x)
    if isinstance(x, float) and lang.split("-")[0] not in ("en",):
        text = text.replace(".", ",")
    return text
