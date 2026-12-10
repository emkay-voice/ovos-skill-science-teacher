"""The periodic table: which element, how many protons, neutrons and electrons, metal or not.

Everything is made from the PubChem table (``data/elements.yaml``) – the names
are Wikidata's, in every language. The element is drawn on the board as its
square in the periodic table, with where it stands; for protons, neutrons
and electrons the atom is drawn too: the nucleus, and the electrons in their
shells.

Knobs:

* ``forms`` – what is asked: ``name`` (which element has number 8?),
  ``number`` (what is carbon's atomic number?), ``protons``, ``electrons``,
  ``neutrons`` (from the most common isotope's mass number, NIST),
  ``kind`` (a metal, a nonmetal or a metalloid?), ``state`` (solid, liquid or
  a gas at room temperature?) and ``symbol`` (which element is Fe?).
* ``elements`` – "first_20", "common" (the first twenty and iron, copper,
  zinc, silver, tin, iodine, gold, mercury, lead and uranium) or "all".
* ``choices`` – for ``name`` and ``symbol``: three elements are said to choose
  from. Without it the name is said freely.

Typical mistakes: the mass for the protons, the neighbour in the table, the
protons for the neutrons, the mass number for the neutrons, and adding where
you take away.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

from ..tables import by_z, element_pool, elements, isotopes, place

FORMS = ["name", "number", "protons", "electrons", "neutrons", "kind", "state", "symbol"]
KINDS = ["metal", "nonmetal", "metalloid"]
STATES = ["solid", "liquid", "gas"]


def celsius(kelvin):
    return None if kelvin is None else round(kelvin - 273.15)


class PeriodicTable(Engine):
    id = "periodic_table"
    grade_from, grade_to = "g6", "a"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["number"], choices=FORMS),
        Param("elements", "choice", default="first_20", choices=["first_20", "common", "all"]),
        Param("choices", "bool", default=True),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        pool = element_pool(params["elements"])
        if form == "neutrons":
            pool = [e for e in pool if e in isotopes()] or list(isotopes())
        if form == "state":
            pool = [e for e in pool if elements()[e]["state"]]
        eid = rng.choice(pool)
        others = []
        if form in ("name", "symbol") and params["choices"]:
            others = rng.sample([e for e in pool if e != eid], 2)
        return self.build(form, eid, others, rng)

    def build(self, form, eid, others=(), rng=None):
        e = elements()[eid]
        z = e["z"]
        period, group, fcol = place(z)
        data = {"element": eid, "z": z, "symbol": e["symbol"], "mass": e["mass"], "period": period,
                "group": group if group else "–", "kind": e["kind"], "state": e["state"] or "solid",
                "melt": celsius(e.get("melt_k")), "boil": celsius(e.get("boil_k"))}
        drawing = {"kind": "element", "element": eid, "form": form, "calc": {"value": 1}}
        mass_round = round(e["mass"])
        if form in ("name", "symbol"):
            choices = list(others) + [eid]
            if rng:
                rng.shuffle(choices)
            data["choices"] = choices
            said = "_choices" if others else ""
            steps = [Step(f"pt_{form}_rule", data)]
            hints = [Step("hint_pt_place", data)] if form == "name" else [Step("hint_pt_symbol", data)]
            p = Problem(question=f"pt_{form}{said}", data=data, answer=eid, kind=CHOICE,
                        choices=choices if others else element_pool("all"), steps=steps, hints=hints,
                        display=f"{z} = ?" if form == "name" else f"{e['symbol']} = ?", drawing=drawing)
            for n in (z - 1, z + 1):
                if n in by_z():
                    p.add_mistake(by_z()[n], "pt_neighbour")
            return p
        if form == "number":
            steps = [Step("pt_number_rule", data)]
            p = Problem(question="pt_number", data=data, answer=z, kind=NUMBER, steps=steps,
                        hints=[Step("hint_pt_place", data)], display=f"{e['symbol']}: Z = ?", drawing=drawing)
            p.add_mistake(mass_round, "pt_gave_mass")
            return p
        if form in ("protons", "electrons"):
            steps = [Step("pt_protons_rule", data)] if form == "protons" else \
                [Step("pt_protons_rule", data), Step("pt_electrons_rule", data)]
            drawing["calc"] = {"value": len(steps) - 1}
            p = Problem(question=f"pt_{form}", data=data, answer=z, kind=NUMBER, steps=steps,
                        hints=[Step("hint_pt_protons", data)],
                        display=f"{e['symbol']}: {'p' if form == 'protons' else 'e'} = ?", drawing=drawing)
            p.add_mistake(mass_round, "pt_gave_mass")
            if form == "electrons":
                p.add_mistake(2 * z, "pt_added")
            return p
        if form == "neutrons":
            a = isotopes()[eid]["a"]
            data.update({"a": a, "n": a - z})
            drawing["a"] = a
            steps = [Step("pt_neutrons_known", data),
                     Step("pt_neutrons_calc", data, ask=a - z, ask_key="pt_neutrons_calc")]
            drawing["calc"] = {"value": 1}
            p = Problem(question="pt_neutrons", data=data, answer=a - z, kind=NUMBER, steps=steps,
                        hints=[Step("hint_pt_neutrons", data)], display=f"{a}{e['symbol']}: n = ?",
                        drawing=drawing)
            p.add_mistake(z, "pt_neutrons_are_protons")
            p.add_mistake(a, "pt_neutrons_mass")
            p.add_mistake(a + z, "pt_added")
            return p
        if form == "kind":
            data["choices"] = list(KINDS)
            p = Problem(question="pt_kind", data=data, answer=e["kind"], kind=CHOICE, choices=list(KINDS),
                        steps=[Step(f"pt_kind_{e['kind']}", data)], hints=[Step("hint_pt_kind", data)],
                        display=f"{e['symbol']}: ?", drawing=drawing)
            return p
        if form == "state":
            state = e["state"]
            data["choices"] = list(STATES)
            steps = [Step(f"pt_state_{state}", data)]
            p = Problem(question="pt_state", data=data, answer=state, kind=CHOICE, choices=list(STATES),
                        steps=steps, hints=[Step("hint_pt_state", data)], display=f"{e['symbol']}: 20 °C → ?",
                        drawing=drawing)
            return p
        raise ValueError(form)

    # ---- homework help ---------------------------------------------------------
    def problem_for(self, data):
        """"Which element has number 8?" – {"form": "name", "z": 8}; "how many
        protons has carbon?" – {"form": "protons", "element": "carbon"}."""
        form, eid = data.get("form"), data.get("element")
        if eid is None and data.get("z") in by_z():
            eid = by_z()[data["z"]]
        if form not in FORMS or eid not in elements():
            return None
        if form == "neutrons" and eid not in isotopes():
            return None
        if form == "state" and not elements()[eid]["state"]:
            return None
        return self.build(form, eid)
