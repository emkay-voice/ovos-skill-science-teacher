"""Motion: speed, distance and time – and km/h into m/s.

Speed is distance divided by time: v = s : t. The board draws a road with a
car, the distance along it and the clock, and the s-v-t triangle (s at the
top, v and t at the bottom) – cover what you want, and the rest shows how.

km/h into m/s: a kilometre is 1000 metres and an hour 3600 seconds, so you
divide by 3.6 – 36 km/h is 10 m/s.

Knobs:

* ``forms`` – ``speed`` (v = s : t), ``time`` (t = s : v), ``distance``
  (s = v · t) and ``convert`` (km/h → m/s).
* ``units`` – the unit must be said with the answer.

Typical mistakes: multiplying where you divide, dividing the wrong way round,
and times 3.6 instead of divided by 3.6.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["speed", "time", "distance", "convert"]
#: (km, hours) – walking, cycling, driving and the train; the speed comes out whole
TRIPS = [(10, 2), (30, 2), (120, 2), (240, 3), (45, 3), (15, 3), (200, 4), (90, 1.5), (60, 0.5), (300, 2.5),
         (8, 2), (50, 0.5)]
KMH = [36, 72, 90, 108, 18, 54, 144, 7.2]


class Motion(UnitCheck, Engine):
    id = "motion"
    grade_from, grade_to = "g5", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["speed"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "convert":
            return self.convert(rng.choice(KMH), params["units"])
        s, t = rng.choice(TRIPS)
        return self.trip(form, s, t, params["units"])

    def trip(self, find, s, t, units=False):
        v = tidy(s / t)
        answer = {"speed": v, "time": t, "distance": s}[find]
        unit = {"speed": "km/h", "time": "h", "distance": "km"}[find]
        data = {"s": s, "t": t, "v": v, "answer": answer, "unit": unit, "units": units}
        steps = [Step(f"mo_known_{find}", data), Step(f"mo_rule_{find}", data),
                 Step(f"mo_calc_{find}", data, ask=answer, ask_key=f"mo_calc_{find}")]
        shown = {"speed": f"v = {s} km : {t} h = ?", "time": f"t = {s} km : {v} km/h = ?",
                 "distance": f"s = {v} km/h · {t} h = ?"}[find]
        p = Problem(question=f"mo_{find}", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_mo_triangle", data)], display=shown,
                    drawing={"kind": "trip", "s": s, "t": t, "v": v, "find": find, "calc": {"rule": 1, "value": 2}})
        if find == "distance":
            for wrong in (tidy(v / t), tidy(t / v)):
                if wrong != answer:
                    p.add_mistake(wrong, "mo_divided")
        else:
            other = t if find == "speed" else v
            if tidy(s * other) != answer:
                p.add_mistake(tidy(s * other), "mo_multiplied")
            if tidy(other / s) != answer:
                p.add_mistake(tidy(other / s), "mo_upside_down")
        return p

    def convert(self, kmh, units=False):
        answer = tidy(kmh / 3.6)
        data = {"kmh": kmh, "answer": answer, "unit": "m/s", "units": units}
        steps = [Step("mo_convert_rule", data), Step("mo_convert_calc", data, ask=answer, ask_key="mo_convert_calc")]
        p = Problem(question="mo_convert", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_mo_convert", data)], display=f"{kmh} km/h = ? m/s",
                    drawing={"kind": "speedometer", "kmh": kmh, "answer": answer, "calc": {"value": 1}})
        p.add_mistake(tidy(kmh * 3.6), "mo_convert_times")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """Two of distance (km), time (h) and speed (km/h) – the third is worked out;
        or {"kmh"} alone for km/h into m/s."""
        s, t, v = data.get("s"), data.get("t"), data.get("v")
        if s and t:
            return self.trip("speed", tidy(s), tidy(t), units=True)
        if s and v:
            return self.trip("time", tidy(s), tidy(s / v), units=True)
        if v and t:
            return self.trip("distance", tidy(v * t), tidy(t), units=True)
        if data.get("kmh"):
            return self.convert(tidy(data["kmh"]), units=True)
        return None
