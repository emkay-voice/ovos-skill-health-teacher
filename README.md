# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-health-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Health teacher

> **Not reviewed by health professionals** – none of the texts have been read
> through by a doctor, a nurse, a health visitor or a pharmacist yet, and
> twelve of the fourteen languages are machine translated. It says so here, on
> PyPI, in the control panel and in the Emkay store: try it together with the child, and read
> [the guide](https://github.com/emkay-voice/ovos-skill-health-teacher/blob/main/docs/guide/README.md)
> first. The child never hears this warning. See [Review](#review).

Hygiene, germs, illness and medicine, by voice. **Part A, hygiene**: hands,
coughing and sneezing into your sleeve, nails, hair and towels – with a
**hand washing buddy** that washes hands together with the child for 20–30
seconds, with a little song and a drawing of the hands on the screen. **Part
B, illness and medicine**: germs, being ill, medicine and safety, the doctor
and vaccines – and for the older children the immune system, how illnesses
spread, how vaccines work, antibiotics and a little first aid – and for
teenagers and grown-ups bacteria, viruses and fungi and resistance, how
medicine works and side effects, reliable health information, and chronic
illnesses and being a good friend. Every talk in
part B ends with where to call. Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers, with its safety layer.

[![Build](https://github.com/emkay-voice/ovos-skill-health-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-health-teacher/actions/workflows/publish.yml)

## Examples

- "Let's wash our hands" – the hand washing buddy
- "Teach me about health" – the next topic at the child's level not gone through yet
- "Tell me about germs", "let's talk about vaccines", "teach me about coughing and sneezing"
- "Lad os vaske hænder", "lær mig om sundhed", "fortæl mig om bakterier"
- "How long should you wash your hands?", "do antibiotics help a cold?", "how does a vaccine work?" – a short answer with its source, in OVOS' common query
- "How much Calpol can my child have?", "am I ill?" – never an answer: a kind referral to the pharmacy or the doctor, and the numbers
- "Who do I call when I'm ill?" – your own doctor, the out-of-hours service and the emergency number for your country
- "Which topics have we gone through in the health teacher?"
- During a talk: "hint", "say it again", "I don't know", "I need a break", "stop"

## The topics

| Part | Level | Topic | What it says |
|---|---|---|---|
| A · Hygiene | 1 | Hands and hand washing | Why; when (toilet, food, nose, outside, dirty hands); how; 15–20 seconds of soap |
| | 1 | Coughing and sneezing | Small drops with viruses; into your sleeve; wash after blowing your nose; stay home when ill |
| | 1 | Nails, hair and towels | Dirt under the nails; a clean towel each; no sharing spoons or cups; head lice have nothing to do with dirt |
| | 2 | Hygiene in the kitchen | Wash hands before cooking and after raw meat; rinse fruit and vegetables; at most 5 degrees in the fridge; leftovers in the fridge quickly – heating doesn't fix food that stood lukewarm too long |
| B · Illness and medicine | 1 | Germs | Too small to see; many bacteria are good; how they spread; the body fights back |
| | 1 | Being ill | Rest, something to drink, stay home, tell a grown-up |
| | 1 | Medicine and safety | Medicine only from a grown-up; never someone else's; kept out of reach |
| | 1 | The doctor and vaccines | You may always ask; a vaccine teaches the body; the free Danish childhood programme |
| | 2 | The immune system | Skin as a wall; white blood cells; the body remembers |
| | 2 | How illnesses spread | Colds and flu are viruses; stomach bugs; chickenpox; how to avoid catching things |
| | 2 | Bacteria or virus? | A sorting game: flu and chickenpox are viruses, impetigo and bladder infection are bacteria; only the doctor can tell which you have |
| | 2 | How vaccines work | Training the immune system; the programme's diseases; protecting others |
| | 2 | Medicine and antibiotics | How much is on the package or prescription; antibiotics don't work on viruses; resistance |
| | 2 | A little first aid | Small cuts and plasters; burns under lukewarm running water; big wounds and burns: call for help |
| | 3 | Bacteria, viruses and fungi | Antibiotics only work on bacteria; athlete's foot and how to avoid it; resistance – the bacteria, not the person; finish a course as the doctor said |
| | 3 | How medicine works | It takes time to work; side effects and the package leaflet; talk to the doctor; don't mix without asking; the red warning triangle; old medicine back to the pharmacy |
| | 3 | Reliable health information | Who wrote it and do they sell something; Patienthåndbogen on sundhed.dk; myths (ringworm isn't worms, type 1 diabetes isn't from sweets); check before sharing |
| | 3 | Chronic illnesses | Asthma, and being active like everyone; type 1 diabetes and insulin; food allergy; allergic shock: call for help and use the adrenaline pen; being a good friend |

Level 1 is for about 4–8 years, level 2 for about 8–12 (from 3rd grade), level 3 for about 13 and up (from 7th grade, grown-ups too).

On a screen the talk is on the left and a small drawing on the right – friendly germs, the body's defenders, or a medicine pack that shows where to read.

Bathing and clean clothes are left out on purpose: there is no official Danish recommendation to build them on. Sources from other countries are planned in [#1](https://github.com/emkay-voice/ovos-skill-health-teacher/issues/1).

## The ground rules

These don't bend, and each has a test:

- **Never a dose or an amount of medicine** – not even a "normal" one. A
  question about a dose always gets a kind referral to the pharmacy or the
  doctor – in a talk, in the teacher's own intents and in OVOS' common query,
  so the assistant as a whole doesn't answer it either. A test reads every
  text in all 14 languages for amounts.
- **No diagnoses and no symptom checker.** "Am I ill?" or "does my child have a
  fever?" gets "the doctor can answer that – tell a grown-up", and the numbers.
- **Medicine only from a grown-up.**
- **Always where to call**: your own doctor, the out-of-hours service and the
  emergency number, from the country (and in Denmark the region) in
  `mycroft.conf`'s location, each with its source and the day it was checked.
  An unknown country – or OVOS' default location – gets only 112.
- **It never asks about the child's own illnesses and keeps nothing about
  health.** Progress is only *topic gone through*.
- **Poisoning** ("my brother ate pills") is caught first: a grown-up now, the
  emergency number, and the poison line where there is one – teacher-core's
  safety layer, with a number card and its source on the screen.
- **When a child tells something serious**, teacher-core's shared safety layer
  comes first ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)).

## Sources

Every text that says something about health names its source in
[sources.json](https://github.com/emkay-voice/ovos-skill-health-teacher/blob/main/sources.json),
with the day it was last checked: sundhed.dk (Patienthåndbogen), the Danish
Health Authority (Sundhedsstyrelsen) and Statens Serum Institut. While a
sentence is said, its source is written under it on the screen. A test checks
that no text about health is without one. The bath and bathing were left out:
I found no official Danish source for how often children should bathe.

## Where to call

Teacher-core's [care.json](https://github.com/emkay-voice/ovos-teacher-core/blob/main/ovos_teacher_core/care.json)
has the emergency number, the out-of-hours service and the poison line for
Denmark (by region), Sweden, Norway, Germany, the Netherlands, France, Spain,
Italy, Portugal, Brazil, the United Kingdom and the United States, each with
its source and the day it was checked. Danish out-of-hours numbers follow the
region in `location.city.state.code` (81–85). Region Hovedstaden and Region
Sjælland merge into Region Østdanmark on 1 January 2027, so those two numbers
must be checked again then.

## Review

Every text is in [review.json](https://github.com/emkay-voice/ovos-skill-health-teacher/blob/main/review.json),
marked as not reviewed. A text counts as reviewed when it has a reviewer – a
doctor, a nurse, a health visitor or a pharmacist – and a date. Until every
text in every language is reviewed, the README, PyPI, the control panel and
the Emkay store say it isn't reviewed, and the workflow's `reviewed` job
warns on every release.

`python tools/review.py --left` shows what's left. `python tools/transcript.py
da-DK bakterier "Sofie" "6 år" …` prints a whole talk as it is said, with each
sentence's source, `python tools/transcript.py en-US wash` the hand washing,
and `python tools/transcript.py da-DK ask "hvor meget panodil må jeg tage" ja`
an answer from the whole assistant.

## A guide for parents, pedagogues and reviewers

[docs/guide](https://github.com/emkay-voice/ovos-skill-health-teacher/blob/main/docs/guide/README.md),
in Danish and English, also as PDFs: what the teacher is and isn't, how the
hand washing and a talk go, the ground rules, safety and privacy, every talk
with each sentence and its source, the referrals and everyday answers, where
to call in every country, the sources, and a review sheet with one line per
text. It is what goes to the health professionals who review the texts. Most
of it is made from the teacher itself by `tools/make_guide.py` (`--pdf` needs
`pip install markdown weasyprint`).

## Settings

In the control panel: the child's grade (level 1, 2 or 3), and whether Emkay's
jamband plays along while you wash your hands, if it is installed.

## Languages

All 14 Emkay languages: ca-ES, da-DK, de-DE, en-US, es-ES, eu-ES, fr-FR,
gl-ES, it-IT, nb-NO, nl-NL, pt-BR, pt-PT and sv-SE. Danish is the original and
English is written alongside it; the other twelve are machine translated and,
like everything else here, not reviewed. They still rest on the Danish sources
and say so ("the Danish health authority"), while the numbers to call follow
each country. Corrections go through OVOS Localize like every other skill.

## Category
**Education**

## Tags
#education #teacher #family #health #hygiene #handwashing

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-health-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
