"""Write data/elements.yaml: the 118 elements, from PubChem and Wikidata.

    python tools/fetch_elements.py            # download and write
    python tools/fetch_elements.py DIR        # use pt.csv, names.csv and alt.csv already in DIR

* Numbers, symbols, masses, groups, states, melting and boiling points,
  densities and years: the PubChem Periodic Table (NIH/NLM, a work of the US
  government), https://pubchem.ncbi.nlm.nih.gov/periodic-table/
* The names in every language, and other names that are heard: Wikidata
  (CC0), https://www.wikidata.org

Every line says where it is from and when it was fetched. Run it again to
check the numbers; it changes nothing by hand.
"""
import csv
import datetime
import os
import re
import sys
import urllib.parse
import urllib.request
from os.path import dirname, join

import yaml

ROOT = dirname(dirname(os.path.abspath(__file__)))
OUT = join(ROOT, "data", "elements.yaml")
AGENT = {"User-Agent": "emkay-science-teacher/0.1 (https://github.com/emkay-voice/ovos-skill-science-teacher)"}
LANGS = {"da": "da-DK", "en": "en-US", "sv": "sv-SE", "nb": "nb-NO", "de": "de-DE", "fr": "fr-FR", "nl": "nl-NL",
         "es": "es-ES", "it": "it-IT", "pt": "pt-PT", "pt-br": "pt-BR", "ca": "ca-ES", "gl": "gl-ES", "eu": "eu-ES"}
PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/CSV"
SPARQL = "https://query.wikidata.org/sparql"
WIKIDATA = """SELECT ?n ?item ?lang ?label WHERE {
  ?item wdt:P31 wd:Q11344; wdt:P1086 ?n . ?item %s ?label .
  BIND(LANG(?label) AS ?lang) FILTER(?lang IN (%s)) } ORDER BY ?n"""
#: PubChem's group blocks -> metal, nonmetal or metalloid
KIND = {"Alkali metal": "metal", "Alkaline earth metal": "metal", "Transition metal": "metal",
        "Post-transition metal": "metal", "Lanthanide": "metal", "Actinide": "metal",
        "Nonmetal": "nonmetal", "Halogen": "nonmetal", "Noble gas": "nonmetal", "Metalloid": "metalloid"}


def get(url, path):
    req = urllib.request.Request(url, headers={**AGENT, "Accept": "text/csv"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def wikidata(what, path):
    langs = ",".join(f'"{lang}"' for lang in LANGS)
    get(SPARQL + "?" + urllib.parse.urlencode({"query": WIKIDATA % (what, langs)}), path)


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return int(v) if v.is_integer() else v


def heard(alt: str, symbol: str) -> bool:
    """An other name worth hearing: words only, not the symbol, not "element 6"."""
    a = alt.strip()
    return (len(a) >= 3 and a.lower() != symbol.lower() and not re.search(r"\d|element|\(|\)|,", a.lower())
            and len(a.split()) <= 3)


def main(src):
    os.makedirs(src, exist_ok=True)
    files = {n: join(src, n) for n in ("pt.csv", "names.csv", "alt.csv")}
    if not os.path.exists(files["pt.csv"]):
        get(PUBCHEM, files["pt.csv"])
    if not os.path.exists(files["names.csv"]):
        wikidata("rdfs:label", files["names.csv"])
    if not os.path.exists(files["alt.csv"]):
        wikidata("skos:altLabel", files["alt.csv"])
    today = datetime.date.today().isoformat()
    names, items, alts = {}, {}, {}
    for r in csv.DictReader(open(files["names.csv"], encoding="utf-8")):
        z = int(float(r["n"]))
        items.setdefault(z, r["item"].rsplit("/", 1)[-1])
        names.setdefault(z, {}).setdefault(LANGS[r["lang"]], r["label"])
    for r in csv.DictReader(open(files["alt.csv"], encoding="utf-8")):
        alts.setdefault(int(float(r["n"])), {}).setdefault(LANGS[r["lang"]], []).append(r["label"] if "label" in r
                                                                                          else r["alt"])
    out = {}
    for r in csv.DictReader(open(files["pt.csv"], encoding="utf-8")):
        z = int(r["AtomicNumber"])
        state = r["StandardState"].lower()
        n = names.get(z, {})
        if "pt-BR" not in n and "pt-PT" in n:
            n["pt-BR"] = n["pt-PT"]
        eid = re.sub(r"[^a-z]", "_", n.get("en-US", r["Name"]).lower())
        hear = {lang: sorted({a for a in v if heard(a, r["Symbol"]) and a.lower() != n.get(lang, "").lower()})
                for lang, v in alts.get(z, {}).items()}
        out[eid] = {
            "z": z, "symbol": r["Symbol"], "mass": num(r["AtomicWeight"]),
            "kind": KIND[r["GroupBlock"]], "block": r["GroupBlock"].lower().replace(" ", "_").replace("-", "_"),
            "state": state if state in ("solid", "liquid", "gas") else None,
            "melt_k": num(r["MeltingPoint"]), "boil_k": num(r["BoilingPoint"]), "density": num(r["Density"]),
            "year": num(r["YearDiscovered"]) if r["YearDiscovered"] != "Ancient" else "ancient",
            "names": {LANGS[k]: n[LANGS[k]] for k in LANGS if LANGS[k] in n},
            "hear": {k: v for k, v in hear.items() if v},
            "wikidata": items.get(z),
            "source": "PubChem Periodic Table (NIH/NLM); names Wikidata (CC0)",
            "checked": today,
        }
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# The 118 elements – written by tools/fetch_elements.py, not by hand.\n"
                "# Numbers: the PubChem Periodic Table (NIH/NLM, a work of the US government),\n"
                "# https://pubchem.ncbi.nlm.nih.gov/periodic-table/ – mass in u, density in g/cm³,\n"
                "# melting and boiling points in kelvin. Names in every language: Wikidata (CC0).\n"
                "# state is at room temperature (null where PubChem says it is only expected).\n")
        for eid, v in out.items():
            f.write(f"{eid}: " + yaml.safe_dump(v, allow_unicode=True, default_flow_style=True, width=100000,
                                                sort_keys=False))
    print(f"wrote {len(out)} elements to {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else join(ROOT, ".scratch", "elements"))
