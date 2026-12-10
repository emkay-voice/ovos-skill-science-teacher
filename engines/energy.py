"""Energy: how many kilowatt-hours – what the electricity bill counts.

Energy is power times time. A 2000-watt kettle on for half an hour uses
2 kW · 0.5 h = 1 kWh. The steps are the ones children trip over: watts into
kilowatts, minutes into hours, then multiply. For grown-ups also joules:
one watt for one second is one joule.

The board draws it as a rectangle: the power up, the time along, and the
energy is the area – a big kettle for a short while can use as much as a
small lamp for days.

Knobs:

* ``forms`` – ``kwh_hours`` (the time in hours), ``kwh_minutes`` (in
  minutes) and ``joules`` (watts and seconds).
* ``units`` – the unit must be said with the answer.

Typical mistakes: forgetting to divide by 1000, forgetting that minutes
aren't hours, and both at once.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step

from ..units import UnitCheck, tidy

FORMS = ["kwh_hours", "kwh_minutes", "joules"]
#: everyday devices and their power in watts – round numbers on the label
DEVICES = {"kettle": 2000, "led_bulb": 10, "tv": 100, "vacuum": 800, "heater": 1500, "washer": 2000,
           "charger": 20, "toaster": 900, "computer": 50}
# never a single hour or a single kilowatt-hour: "1 hours" isn't said
HOURS = {"kettle": [0.25, 1.5], "led_bulb": [5, 10, 50], "tv": [2, 3, 5], "vacuum": [0.5, 2],
         "heater": [2, 3, 5, 8], "washer": [2, 3], "charger": [2, 5, 10, 25], "toaster": [0.5],
         "computer": [4, 10, 30]}
MINUTES = {"kettle": [3, 6, 15, 45], "vacuum": [15, 30, 45], "toaster": [3, 6, 12], "heater": [30, 90, 120],
           "tv": [30, 90], "washer": [90, 120]}
SECONDS = [2, 5, 10, 30, 60]


class Energy(UnitCheck, Engine):
    id = "energy"
    grade_from, grade_to = "g8", "a"
    voice_fit = BOTH
    explain_after_right = False
    params = [
        Param("forms", "list", default=["kwh_hours"], choices=FORMS),
        Param("units", "bool", default=False),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        if form == "kwh_minutes":
            device = rng.choice(sorted(MINUTES))
            return self.kwh(device, DEVICES[device], rng.choice(MINUTES[device]), True, params["units"])
        device = rng.choice(sorted(DEVICES))
        if form == "joules":
            return self.joules(device, DEVICES[device], rng.choice(SECONDS), params["units"])
        return self.kwh(device, DEVICES[device], rng.choice(HOURS[device]), False, params["units"])

    def kwh(self, device, watts, time, minutes=False, units=False):
        kw = tidy(watts / 1000)
        hours = tidy(time / 60) if minutes else tidy(time)
        answer = tidy(kw * hours)
        data = {"device": device, "w": watts, "kw": kw, "t": time, "hours": hours, "answer": answer,
                "unit": "kWh", "units": units}
        steps = [Step("en_known" + ("_minutes" if minutes else ""), data),
                 Step("en_to_kw", data, ask=kw, ask_key="en_to_kw")]
        if minutes:
            steps.append(Step("en_to_hours", data, ask=hours, ask_key="en_to_hours"))
        steps.append(Step("en_calc", data, ask=answer, ask_key="en_calc"))
        p = Problem(question="en_kwh" + ("_minutes" if minutes else ""), data=data, answer=answer, kind=NUMBER,
                    steps=steps, hints=[Step("hint_en_kw", data), Step("hint_en_times", data)],
                    display=f"{watts} W · {time} {'min' if minutes else 'h'} = ? kWh",
                    drawing={"kind": "energy", "w": watts, "hours": hours, "answer": answer, "unit": "kWh",
                             "calc": {"value": len(steps) - 1}})
        p.add_mistake(tidy(watts * hours), "en_forgot_kw")
        if minutes:
            p.add_mistake(tidy(kw * time), "en_forgot_hours")
            p.add_mistake(tidy(watts * time), "en_forgot_both")
        return p

    def joules(self, device, watts, seconds, units=False):
        answer = watts * seconds
        data = {"device": device, "w": watts, "t": seconds, "answer": answer, "unit": "J", "units": units}
        steps = [Step("en_joule_rule", data), Step("en_joule_calc", data, ask=answer, ask_key="en_joule_calc")]
        p = Problem(question="en_joules", data=data, answer=answer, kind=NUMBER, steps=steps,
                    hints=[Step("hint_en_joule", data)], display=f"{watts} W · {seconds} s = ? J",
                    drawing={"kind": "energy", "w": watts, "hours": seconds, "answer": answer, "unit": "J",
                             "seconds": True, "calc": {"value": 1}})
        p.add_mistake(tidy(watts / seconds), "en_divided")
        p.add_mistake(tidy(watts * seconds / 1000), "en_divided_by_1000")
        return p

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"How many kWh does a 2000-watt kettle use in 6 minutes?" – {"w": 2000, "hours": 0.1,
        "minutes": 6} (the minutes when they were said in minutes)."""
        watts, hours = data.get("w"), data.get("hours")
        if not watts or not hours:
            return None
        if data.get("minutes"):
            return self.kwh("device", tidy(watts), tidy(data["minutes"]), True, units=True)
        return self.kwh("device", tidy(watts), tidy(hours), False, units=True)
