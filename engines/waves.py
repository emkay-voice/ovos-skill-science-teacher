"""Waves: speed, frequency and wavelength – and how far away the lightning is.

A wave's speed is its frequency times its wavelength: v = f · λ. The board
draws the wave with one wavelength marked, and the v-f-λ triangle (v at the
top, f and λ at the bottom) – the same triangle as Ohm's law.

Light from the lightning arrives at once; the thunder's sound comes about a
kilometre every three seconds (343 m/s in air at 20 °C, NASA Glenn). So
counting the seconds and dividing by three gives the kilometres. The board
draws the flash, the cloud and an ear, with the seconds ticking along.

Knobs:

* ``forms`` – ``thunder`` (seconds → km), ``speed`` (v = f · λ),
  ``wavelength`` (λ = v : f, sound at the school's 340 m/s) and
  ``frequency`` (f = v : λ).
* ``units`` – the unit must be said with the answer.

Typical mistakes: times three instead of divided by three, multiplying where
you divide, dividing the wrong way round.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..tables import load
from ..units import UnitCheck, tidy

FORMS = ["thunder", "speed", "wavelength", "frequency"]
SECONDS = [6, 9, 12, 15, 21, 30]  # never a single kilometre: "1 kilometres" isn't said
#: (frequency in Hz, wavelength in m) for waves on water and on a rope – the speed comes out nicely
WATER = [(2, 3), (0.5, 4), (4, 0.5), (3, 2), (5, 0.4), (10, 0.3), (0.2, 15), (1.5, 2)]
#: frequencies of sound at the school's 340 m/s – the wavelength comes out nicely
SOUND = [170, 680, 85, 1700, 3400, 136, 20]  # not 340: a wave of 1 metre


def sound_school():
    return load("constants")["sound_school"]["value"]


class Waves(UnitCheck, Engine):
    id = "waves"
    grade_from, grade_to = "g5", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["thunder"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        units = params["units"]
        if form == "thunder":
            return self.thunder(rng.choice(SECONDS), units)
        if form == "speed":
            return self.speed(*rng.choice(WATER), units)
        if form == "frequency":
            f = rng.choice(SOUND)
            return self.frequency(tidy(sound_school() / f), units)
        return self.wavelength(rng.choice(SOUND), units)

    def thunder(self, t, units=False):
        answer = tidy(t / 3)
        exact = tidy(load("constants")["sound_air"]["value"] * t / 1000)
        data = {"t": t, "answer": answer, "exact": exact, "unit": "km", "units": units}
        steps = [Step("wv_thunder_rule", data), Step("wv_thunder_calc", data, ask=answer, ask_key="wv_thunder_calc")]
        p = Problem(question="wv_thunder", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_wv_thunder", data)], display=f"{t} s → ? km",
                    drawing={"kind": "thunder", "t": t, "answer": answer, "calc": {"value": 1}})
        p.accepted.append(exact)
        p.add_mistake(t * 3, "wv_thunder_times")
        p.add_mistake(t, "wv_thunder_seconds")
        return p

    def _triangle(self, question, find, data, value, wrong_times, wrong_upside, display, units):
        data.update({"answer": value, "units": units})
        steps = [Step(f"wv_known_{find}", data), Step(f"wv_rule_{find}", data),
                 Step(f"wv_calc_{find}", data, ask=value, ask_key=f"wv_calc_{find}")]
        p = Problem(question=question, data=data, answer=value, kind=NUMBER, steps=steps,
                    hints=[Step("hint_wv_triangle", data)], display=display,
                    drawing={"kind": "wave", "f": data["f"], "l": data["l"], "v": data["v"], "find": find,
                             "calc": {"rule": 1, "value": 2}})
        if wrong_times is not None:
            p.add_mistake(wrong_times, "wv_multiplied")
        if wrong_upside is not None:
            p.add_mistake(wrong_upside, "wv_upside_down")
        return p

    def speed(self, f, l, units=False):
        v = tidy(f * l)
        data = {"f": f, "l": l, "v": v, "unit": "m/s"}
        return self._triangle("wv_speed", "v", data, v, None, tidy(f / l) if f / l != v else None,
                              f"v = {f} Hz · {l} m = ?", units)

    def wavelength(self, f, units=False):
        v = sound_school()
        l = tidy(v / f)
        data = {"f": f, "l": l, "v": v, "unit": "m"}
        return self._triangle("wv_wavelength", "l", data, l, tidy(v * f), tidy(f / v),
                              f"λ = {v} m/s : {f} Hz = ?", units)

    def frequency(self, l, units=False):
        v = sound_school()
        f = tidy(v / l)
        data = {"f": f, "l": l, "v": v, "unit": "Hz"}
        return self._triangle("wv_frequency", "f", data, f, tidy(v * l), tidy(l / v),
                              f"f = {v} m/s : {l} m = ?", units)

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"How far away is the lightning if the thunder comes after 6 seconds?" – {"t": 6};
        "what is the wavelength of a 170 hertz note?" – {"f": 170}; "what is the frequency of
        a sound wave 2 metres long?" – {"l": 2}. Sound at the school's 340 m/s."""
        if data.get("t"):
            return self.thunder(tidy(data["t"]), units=True)
        if data.get("f"):
            return self.wavelength(tidy(data["f"]), units=True)
        if data.get("l"):
            return self.frequency(tidy(data["l"]), units=True)
        return None
