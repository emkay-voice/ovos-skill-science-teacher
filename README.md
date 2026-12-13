# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-science-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Science Teacher

> **Alpha – not reviewed yet.** None of the texts have been read through by a
> physics or chemistry teacher yet, and twelve of the fourteen languages are
> machine-translated. It is out as an alpha, marked as not reviewed here, on
> PyPI, in the control panel and in the Emkay store: try it together with the
> child, and read [the guide](https://github.com/emkay-voice/ovos-skill-science-teacher/blob/main/docs/guide/README.md)
> first. See [Review](#review).

Physics and chemistry explained and worked out together, by voice – with a
picture in your head, the steps on the board, and experiments at home with
things from the kitchen. Made for [Emkay](https://github.com/emkay-voice/emkay),
works on any [OpenVoiceOS](https://openvoiceos.org).

So far, in 14 languages – written in Danish and English, and machine-translated
into the other twelve (see [Languages](#languages)):

- **Ohm's law** – current, voltage, resistance and power, with and without
  units, decimals and milliamperes, from about 7th grade to grown-ups. The
  circuit is drawn on the board with the URI triangle next to it.
- **Weight on other worlds** – what a bathroom scale would show on the Moon,
  Mars or Jupiter, and from 7th grade the force of gravity in newtons, with
  NASA's numbers.
- **The periodic table** – which element has number 8, how many protons,
  neutrons and electrons, a metal or not, solid, liquid or a gas, and the
  chemical symbols. The element's square lights up in the whole table, or the
  atom is drawn with its nucleus and shells. All 118 elements from PubChem,
  with their names in every language from Wikidata.
- **Float or sink** – density, ρ = m : V, with the m-ρ-V triangle and a glass
  of water on the board: does ice float? does a block of 30 g and 40 cm³?
- **The pH scale** – acidic, neutral or basic, which is more acidic, and ten
  times for every step – drawn in the red cabbage's colours.
- **Temperature** – Celsius to kelvin and back, and Fahrenheit both ways,
  with two thermometers side by side on the board; "minus 40 degrees" is heard
  as -40.
- **Energy and kilowatt-hours** – what a kettle, a TV or a heater uses: watts
  into kilowatts, minutes into hours, kilowatt-hours as an area on the board –
  and joules for grown-ups.
- **Pressure** – 1 bar more for every 10 metres of water, the air's bar on
  top, and p = F : A with the p-F-A triangle.
- **Magnets** – from 2nd grade: what a magnet pulls on (not all metals!), the
  poles, and why the compass points north.
- **Waves and sound** – how far away the lightning is (a kilometre for every
  three seconds), and v = f · λ with the v-f-λ triangle for water waves and sound.
- **Speed** – kilometres per hour, how long and how far with the s-v-t
  triangle, and from 8th grade metres per second.
- **Levers and the seesaw** – from 4th grade: where dad has to sit, then
  weight times distance, and the crowbar's force.
- **Forces and Newton's law** – F = m · a, and how fast and how far a stone
  falls.
- **Half-life** – from 9th grade: halving again and again, in half-lives and
  in years.
- **For the youngest, from 1st grade** – hot and cold (what is warmer: a
  snowball or the living room?), solid, liquid and gas (and melting, freezing
  and boiling), light and shadow (does light go through baking paper? which
  side is the shadow on?), and deep and high sounds. Float or sink starts in
  2nd grade.
- **Series and parallel** – from 4th grade: one lamp breaks, does the other
  go out? From 7th grade the total resistance in series and in parallel
  (product over sum), and the current through two resistors in series.
- **Electromagnets** – from 5th grade: what makes one stronger, and what
  happens when the current is switched off.
- **Chemical reactions** – from 6th grade: is something new made (rust,
  baking soda in vinegar, bread rising, an egg cooking), or is it the same
  stuff that melted, boiled or dissolved?
- **Seventeen experiments at home** – the jumping pepper, the lid and the paper,
  the kitchen scale, the red cabbage, the fridge magnet, the cup upside down,
  ice cubes with salt, the rainbow in a glass, the ruler seesaw, the book
  on a towel, the growing shadow, the ice cube race, the cup phone, the floating egg, the magic balloon, the
  needle compass and the fizzing glass – each
  as *guess → do → see → explain*.
- **Explanations at three levels** – simple, normal and technical – for Ohm's
  law, voltage, current, resistance, power, mass and weight, gravity, static
  electricity, falling, the atom, elements, the periodic table, density, acids
  and bases, pH, magnetism, temperature, energy, pressure, the vacuum, light, sound, waves, speed,
  friction, the lever, Newton's laws, radioactivity, solid-liquid-gas, shadows,
  why the sky is blue, series and parallel circuits, the electromagnet, chemical reactions and rust. **"Explain it simpler"** and **"more technical"** always
  work – teacher-core's levels and commands, shared with the other teachers.

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers: I show you, we do one together,
you practise.

[![Build](https://github.com/emkay-voice/ovos-skill-science-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-science-teacher/actions/workflows/publish.yml)

![Ohm's law on the board](https://raw.githubusercontent.com/emkay-voice/ovos-skill-science-teacher/main/docs/guide/screens/ohms-law-en.png)

## Examples

- "Teach me physics", "teach me Ohm's law", "lær mig fysik"
- "Teach me weight on other worlds", "give me 5 Ohm's law exercises"
- "How do you work out the current when U is 9 volts and R is 3 ohms?" – homework help: the answer, then "shall I show you how to work it out?"
- "Hvordan regner man strømmen, når U er 9 volt og R er 3 ohm?"
- "What would I weigh on the Moon if I weigh 30 kilos?", "how much do you weigh on Mars?"
- "What is Ohm's law?", "what is a watt?", "what is the difference between mass and weight?"
- "Explain it simpler", "more technical" – on their own, after an answer, in a lesson or in an experiment
- "Which element has number 8?", "how many neutrons does iron have?", "is sodium a metal?", "hvor mange protoner har kulstof?"
- "Does ice float?", "what is the density of a block of 30 grams and 40 cubic centimetres?", "flyder is i vand?"
- "Is vinegar acidic?", "is pH 9 acidic or basic?", "er eddike surt?"
- "How many kelvin is 20 degrees Celsius?", "how many kilowatt hours does a 2000 watt kettle use in 6 minutes?", "hvad er trykket 30 meter under vandet?", "er kobber magnetisk?"
- "How far away is the lightning if the thunder comes after 9 seconds?", "what is the speed if I drive 120 kilometres in 2 hours?", "hvor hurtigt falder en sten efter 3 sekunder?"
- "Teach me levers", "what is friction?", "hvad er radioaktivitet?"
- "What is colder, the fridge or the freezer?", "er damp en gas?", "does light go through baking paper?", "hvorfor er himlen blå?"
- "What is the current when 12 volts go through 4 ohms and 2 ohms in series?", "hvad er en elektromagnet?", "is a nail rusting a chemical reaction?", "hvad er rust?"
- "How much is left of 800 grams after 3 half-lives?", "what is the wavelength of a 170 hertz note?"
- "Let's do an experiment", "let's do the experiment with the pepper", "lad os lave forsøget med rødkål"
- "Show me all the physics examples"
- "How am I doing in physics?", "it's Sofie's turn"
- During a lesson: "hint", "say it again", "I don't know", "stop"

With more teachers on the device, put teacher-core's **teacher pipeline**
before Padatious in `intents.pipeline`, so "teach me Ohm's law" always comes
here – see [teacher-core's docs/pipeline.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/pipeline.md).

## A guide for teachers and parents

[docs/guide/](https://github.com/emkay-voice/ovos-skill-science-teacher/blob/main/docs/guide/README.md) –
what the teacher does, topic by topic with a lesson as it goes and the screens,
the curriculum map, every explanation at its three levels, the experiments,
the data and its sources, and the questions it answers – also as a
[PDF](https://github.com/emkay-voice/ovos-skill-science-teacher/blob/main/docs/guide/emkay-science-teacher-guide.pdf).
Most of it is made from the teacher itself by `python tools/make_guide.py --pdf`.

## Ohm's law

Every problem is made by the engine – never written one by one – from a
lamp, heater, motor or resistor and numbers that come out nicely. Each has its
steps: what we know, which letter to cover in the triangle, the sum, and
milliamperes turned into amperes as a step of their own. Units count from the
"with units" level: "3" is nearly right, "3 amperes" is right. Typical
mistakes get their own answer – multiplying where you divide, dividing the
wrong way round, forgetting the milliamperes, power as voltage times
resistance, stopping at the current.

## Experiments at home

Only harmless things from an ordinary kitchen: a plastic spoon, salt and
pepper, a plate, the lid of a plastic box, kitchen roll, a kitchen scale, an
apple, red cabbage, glasses, vinegar, baking soda, tap water, a fridge magnet,
a metal spoon, kitchen foil, a plastic cup, a piece of a cereal box, a bowl,
ice cubes, two plates, white paper, a sunny window or a torch, a ruler, a
pencil, three coins, a book, a towel, a torch, a small toy, a long string,
two plastic or paper cups, a raw egg, a balloon and a sewing needle. Never fire,
sockets or chemicals that aren't in an ordinary kitchen. The teacher always
asks the child to ask a grown-up before taking the things, and a grown-up has
to be there when something is hot or sharp – in the red cabbage experiment a
grown-up cuts the cabbage, and handles the needle for the needle compass. The tests check
every experiment text for words that don't belong.

## Data and credits

Every number has a source and the date it was checked, on its own line in
[data/](https://github.com/emkay-voice/ovos-skill-science-teacher/tree/main/data):

- **Gravity** on every world: the [NASA Planetary Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/)
  (US government work).
- **Constants**: [NIST CODATA](https://physics.nist.gov/cuu/Constants/) (US government work), and the
  speed of sound in air from [NASA Glenn](https://www.grc.nasa.gov/www/k-12/airplane/sound.html) (US government work).
- **The elements**: the [PubChem Periodic Table](https://pubchem.ncbi.nlm.nih.gov/periodic-table/)
  (NIH/NLM, US government work), with their names in every language from
  [Wikidata](https://www.wikidata.org) (CC0) – written by `tools/fetch_elements.py`.
- **Mass numbers** of the most common isotopes: [NIST Atomic Weights and Isotopic Compositions](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl).
- **Densities** of the materials: Wikidata (CC0).
- **pH** of everyday things: NOAA PMEL's [pH scale with some common examples](https://www.pmel.noaa.gov/co2/file/The+pH+scale+with+some+common+examples) (US government work).
- **What a magnet pulls on**: our own small table, each line saying why
  (iron, nickel and cobalt are ferromagnetic – Wikidata).
- **How warm everyday things are, what is solid, liquid or a gas, what light
  goes through, and what is a chemical reaction**: our own small tables for the youngest, each line saying why
  (`data/warmth.yaml`, `data/states.yaml`, `data/light.yaml`, `data/reactions.yaml`).
- Our own small tables – the rules of thumb, the kitchen list – say so.
- [OpenStax](https://openstax.org) (CC BY 4.0) may be read as a source; every
  text here is our own.
- [PhET](https://phet.colorado.edu) simulations will only be linked, with
  credit, once their licence has been checked – nothing from PhET is here.
- Everything here is public domain or CC0. Data under another licence than
  Apache-2.0 would go in a separate data package with its credit, never in
  this code.

## Safe and calm

The lessons never ask about the child's own life. If a child tells something
serious anyway, teacher-core's shared safety layer takes over
([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)),
and the calm rules hold as in every teacher
([docs/calm.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/calm.md)).

## Settings

In the OVOS control panel: the learners and their grades, "answer questions"
(on or off), and the teacher-core settings every teacher shares. The panel says
the teacher is not reviewed yet, in every language.

## Review

Every text is in [review.json](https://github.com/emkay-voice/ovos-skill-science-teacher/blob/main/review.json).
A text counts as reviewed when it has a reviewer and a date – a physics or
chemistry teacher for the explanations and experiments, and someone who speaks
the language. A final release is blocked until every text in every language is
reviewed – the publish workflow's `reviewed` job. Until then it goes out only
as alphas (`v0.1.0aN`).

Reviewing needs no code: `python tools/review.py --sheet <lang> <part>` makes a
checklist of the texts not reviewed yet (with the English beside a
machine-translated language), and `--mark <lang> "Name" <part>` records the
review – see [the guide](https://github.com/emkay-voice/ovos-skill-science-teacher/blob/main/docs/guide/20-review-privacy-languages.md).

## Languages

Danish and English are written by hand. Swedish, Norwegian, German, French,
Dutch, Spanish, Italian, Portuguese (Portugal and Brazil), Catalan, Galician
and Basque are **machine-translated and not reviewed**, and are marked so in
review.json, the control panel and the store. Corrections are very welcome,
also through OVOS Localize like every other skill.

## Category
**Education**

## Tags
#education #teacher #family #physics #chemistry #science #experiments #periodic-table

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-science-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
