# Data and sources

Every number the teacher uses has a source and the date it was checked, on its own line in [data/](../../data). The tests check that every line has both. Data under another licence than Apache-2.0 will never be in this code, but in a separate data package with its credit.

## Gravity

| World | g (m/s²) | Rule of thumb | Source | Checked |
|---|---|---|---|---|
| Mercury | 3.7 | × 0.4 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Venus | 8.9 | × 0.9 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Earth | 9.8 | – | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Moon | 1.6 | ÷ 6 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Mars | 3.7 | × 0.4 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Jupiter | 23.1 | × 2.4 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Saturn | 9.0 | × 0.9 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Uranus | 8.7 | × 0.9 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Neptune | 11.0 | × 1.1 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |
| Pluto | 0.6 | ÷ 16 | NASA Planetary Fact Sheet, nssdc.gsfc.nasa.gov/planetary/factsheet | 2026-12-10 |

## Constants

| | Value | Source | Checked |
|---|---|---|---|
| Standard acceleration of gravity (exact, by definition) | 9.80665 m/s² | NIST CODATA, physics.nist.gov/cuu/Constants | 2026-12-10 |
| G rounded for working out in your head – our own rounding, not a constant | 10 m/s² | own | 2026-12-10 |
| Elementary charge (exact, by definition) | 1.602176634e-19 C | NIST CODATA, physics.nist.gov/cuu/Constants | 2026-12-10 |
| Speed of sound in dry air at 20 °C | 343 m/s | NASA Glenn Research Center, Speed of Sound, grc.nasa.gov/www/k-12/airplane/sound.html | 2026-12-10 |
| Speed of sound rounded for working out in your head – our own rounding | 340 m/s | own | 2026-12-10 |
| Speed of light in vacuum (exact, by definition) | 299792458 m/s | NIST CODATA, physics.nist.gov/cuu/Constants | 2026-12-10 |

## The elements

All 118 elements are in [data/elements.yaml](../../data/elements.yaml), written by [tools/fetch_elements.py](../../tools/fetch_elements.py) from the PubChem Periodic Table (NIH/NLM, a work of the US government) with their names in every language from Wikidata (CC0). The lower levels use the first twenty and the ones from everyday life:

| Z | Symbol | Name | Metal or not | At 20 °C | Most common mass number (NIST) |
|---|---|---|---|---|---|
| 1 | H | hydrogen | nonmetal | gas | 1 |
| 2 | He | helium | nonmetal | gas | 4 |
| 3 | Li | lithium | metal | solid | 7 |
| 4 | Be | beryllium | metal | solid | 9 |
| 5 | B | boron | metalloid | solid | 11 |
| 6 | C | carbon | nonmetal | solid | 12 |
| 7 | N | nitrogen | nonmetal | gas | 14 |
| 8 | O | oxygen | nonmetal | gas | 16 |
| 9 | F | fluorine | nonmetal | gas | 19 |
| 10 | Ne | neon | nonmetal | gas | 20 |
| 11 | Na | sodium | metal | solid | 23 |
| 12 | Mg | magnesium | metal | solid | 24 |
| 13 | Al | aluminium | metal | solid | 27 |
| 14 | Si | silicon | metalloid | solid | 28 |
| 15 | P | phosphorus | nonmetal | solid | 31 |
| 16 | S | sulfur | nonmetal | solid | 32 |
| 17 | Cl | chlorine | nonmetal | gas | 35 |
| 18 | Ar | argon | nonmetal | gas | 40 |
| 19 | K | potassium | metal | solid | 39 |
| 20 | Ca | calcium | metal | solid | 40 |
| 26 | Fe | iron | metal | solid | 56 |
| 29 | Cu | copper | metal | solid | 63 |
| 30 | Zn | zinc | metal | solid | 64 |
| 47 | Ag | silver | metal | solid | 107 |
| 50 | Sn | tin | metal | solid | – |
| 53 | I | iodine | nonmetal | solid | 127 |
| 79 | Au | gold | metal | solid | 197 |
| 80 | Hg | mercury | metal | liquid | – |
| 82 | Pb | lead | metal | solid | 208 |
| 92 | U | uranium | metal | solid | 238 |

## Float or sink

| Material | Density (g/cm³) | Source | Checked |
|---|---|---|---|
| water | 1.0 | Wikidata Q283 (0.99997 at 4 °C) | 2026-12-10 |
| ice | 0.917 | Wikidata Q23392 | 2026-12-10 |
| PP plastic | 0.9 | Wikidata Q146174 | 2026-12-10 |
| aluminium | 2.7 | Wikidata Q663 | 2026-12-10 |
| iron | 7.874 | Wikidata Q677 | 2026-12-10 |
| copper | 8.94 | Wikidata Q753 | 2026-12-10 |
| silver | 10.49 | Wikidata Q1090 | 2026-12-10 |
| lead | 11.34 | Wikidata Q708 | 2026-12-10 |
| gold | 19.32 | Wikidata Q897 | 2026-12-10 |

## The pH scale

| Thing | pH, about | Source | Checked |
|---|---|---|---|
| lemon juice | 2 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |
| vinegar | 3 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |
| fizzy drink | 3 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |
| black coffee | 5 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |
| milk | 6.5 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |
| pure water | 7 | own: neutral by definition | 2026-12-10 |
| seawater | 8.1 | NOAA PMEL, The pH scale with some common examples (average surface ocean) | 2026-12-10 |
| baking soda dissolved in water | 9 | NOAA PMEL, The pH scale with some common examples | 2026-12-10 |

## What a magnet pulls on

| Thing | Magnetic | Source | Checked |
|---|---|---|---|
| nail | yes | own: iron is ferromagnetic (Wikidata Q677, Q184742) | 2026-12-10 |
| steel spoon | yes | own: most steel is mostly iron and ferromagnetic (Wikidata Q11427); some stainless steel is not | 2026-12-10 |
| paper clip | yes | own: paper clips are steel wire (Wikidata Q11427) | 2026-12-10 |
| tin can | yes | own: tin cans are tin-plated steel (Wikidata Q11427) | 2026-12-10 |
| kitchen foil | no | own: aluminium is paramagnetic, not ferromagnetic (Wikidata Q663) | 2026-12-10 |
| copper wire | no | own: copper is diamagnetic (Wikidata Q753) | 2026-12-10 |
| gold ring | no | own: gold is diamagnetic (Wikidata Q897) | 2026-12-10 |
| silver ring | no | own: silver is diamagnetic (Wikidata Q1090) | 2026-12-10 |
| plastic spoon | no | own: plastic is not magnetic | 2026-12-10 |
| wooden spoon | no | own: wood is not magnetic | 2026-12-10 |
| glass | no | own: glass is not magnetic | 2026-12-10 |
| paper | no | own: paper is not magnetic | 2026-12-10 |

## Other sources

- **OpenStax** (CC BY 4.0) may be read as a source; every text here is our own.
- **PhET** simulations will only ever be a link, with credit, once their licence has been checked – nothing from PhET is in the teacher.
- PubChem's and NOAA's numbers are works of the US government, Wikidata is CC0 – so they can be in the teacher itself, each with its source. Nothing under another licence is.
