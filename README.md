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
- **Three experiments at home** – the jumping pepper, the lid and the paper,
  and the kitchen scale – each as *guess → do → see → explain*.
- **Explanations at three levels** – simple, normal and technical – for Ohm's
  law, voltage, current, resistance, power, mass and weight, gravity, static
  electricity and falling. **"Explain it simpler"** and **"more technical"**
  always work.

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
- "Let's do an experiment", "let's do the experiment with the pepper"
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
pepper, a plate, the lid of a plastic box, kitchen roll, a kitchen scale and an
apple. Never fire, sockets or chemicals that aren't in an ordinary kitchen.
The teacher always asks the child to ask a grown-up before taking the things,
and a grown-up has to be there when something is hot or sharp. The tests check
every experiment text for words that don't belong.

## Data and credits

Every number has a source and the date it was checked, on its own line in
[data/](https://github.com/emkay-voice/ovos-skill-science-teacher/tree/main/data):

- **Gravity** on every world: the [NASA Planetary Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/)
  (US government work).
- **Constants**: [NIST CODATA](https://physics.nist.gov/cuu/Constants/) (US government work).
- Our own small tables – the rules of thumb, the kitchen list – say so.
- [OpenStax](https://openstax.org) (CC BY 4.0) may be read as a source; every
  text here is our own.
- [PhET](https://phet.colorado.edu) simulations will only be linked, with
  credit, once their licence has been checked – nothing from PhET is here.
- The elements ([PubChem Periodic Table](https://pubchem.ncbi.nlm.nih.gov/periodic-table/))
  and their names ([Wikidata](https://www.wikidata.org)) come in the next
  milestone. Data under another licence than Apache-2.0 goes in a separate
  data package with its credit, never in this code.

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

## Languages

Danish and English are written by hand. Swedish, Norwegian, German, French,
Dutch, Spanish, Italian, Portuguese (Portugal and Brazil), Catalan, Galician
and Basque are **machine-translated and not reviewed**, and are marked so in
review.json, the control panel and the store. Corrections are very welcome,
also through OVOS Localize like every other skill.

## Category
**Education**

## Tags
#education #teacher #family #physics #chemistry #science #experiments

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
