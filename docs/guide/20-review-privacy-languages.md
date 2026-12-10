# Review, privacy, languages and trying it

## Review

Every text is in `review.json`. A text counts as reviewed when it has a
reviewer and a date – a physics or chemistry teacher for the explanations and
experiments, and someone who speaks the language. Until every text in every
language is reviewed, the publish workflow's `reviewed` job refuses a final
release: only alphas (`v0.1.0aN`) go out, marked as not reviewed in the README,
this guide, PyPI, the control panel and the Emkay store.

I'd like to ask physics and chemistry teachers to read the explanations and
experiments through – the experiments most of all, since they are done at home.

### How to review

You don't need to know any code. I make a checklist of the texts you are
reviewing and send it to you; you tick what is right and write how the rest
should be:

    python tools/review.py --sheet da-DK experiments > review-da-experiments.md

The parts are `explanations` (every idea at its three levels), `experiments`
(what to do at home, and why it happens) and `lessons` (the questions, steps
and answers). In a machine-translated language the English stands beside every
text. When it comes back, I correct the texts and mark them as reviewed by you:

    python tools/review.py --mark da-DK "Your name" experiments

## Privacy

Everything happens on the device: the problems, the texts, the drawings and
the tables. Nothing is sent anywhere. The teacher keeps only which topics a
learner has gone through – never an answer, a score or a mistake.

## Languages

Danish and English are written by hand. Swedish, Norwegian, German, French,
Dutch, Spanish, Italian, Portuguese (Portugal and Brazil), Catalan, Galician
and Basque are **machine-translated and not reviewed**, and are marked so in
`review.json`, the control panel and the store. Corrections are very welcome,
also through OVOS Localize like every other skill.

Numbers are said and written with a decimal comma in every language but
English. The division sign on the board is "÷" in English and ":" everywhere
else.

## Trying it

    pip install ovos-skill-science-teacher

Then say "teach me physics", "what is Ohm's law?", "let's do an experiment"
or "how much would I weigh on the Moon?".
