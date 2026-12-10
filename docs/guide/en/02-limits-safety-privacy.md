# The ground rules, safety and privacy

These rules don't bend. Each one has a test in the code that fails if a text or an answer breaks it.

## Never a dose or an amount of medicine

The teacher never says how much medicine to take – no milligrams, no number of pills, not even a "normal" or "usual" dose. How much to take is on the package or the prescription, and the pharmacy or the doctor answers questions about medicine. A test reads every text in every language and fails on any amount.

A question about a dose – "how much Calpol can my child have?", "what's a normal dose?" – always gets a kind referral:

> The pharmacy or the doctor can answer that – it's also on the package or the prescription. Would you like the number?

That holds in a talk, in the teacher's own intents and in OVOS' common query, so the assistant as a whole doesn't answer it either.

## No diagnoses and no symptom checker

"Am I ill?", "do I have the flu?", "does my child have a fever?" are never answered. The teacher says the doctor can answer that and to tell a grown-up – and offers the numbers. The questions in the talks are about other children, never about the child, and the teacher never asks about the child's own illnesses.

## Medicine only from a grown-up

Every talk about medicine says it: medicine only comes from a grown-up, never something you find yourself, never someone else's, and it is kept where small children can't reach it.

## Always where to call

The teacher always says where to call: your own doctor, the out-of-hours service and the emergency number. The numbers come from the country (and in Denmark the region) set in Emkay's location in `mycroft.conf`. Every number has a source and the date it was last checked, and the date is written on the card on the screen. If the country is unknown – or the location is still OVOS' default, Lawrence in Kansas – the teacher says only 112. The chapter *Where to call* lists every country.

## Poisoning

"My little brother has eaten pills" or "she drank washing-up liquid" is caught by teacher-core's safety layer before anything else, even in the middle of a talk: the child is told to get a grown-up right away, the emergency number if someone is unwell or won't wake up, and the poison line where the country has one.

## When a child tells something serious

Teacher-core's shared safety layer comes first, before any of the health teacher's own rules ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)): calm and kind, a grown-up, the helpline, and the talk stops – not counted, nothing kept.

## Privacy

- Nothing about health is kept. Only *topic gone through*, with the date – no answers, no illnesses, no questions asked.
- Everything runs on the device. The teacher sends nothing anywhere.
- Parents are never taken for granted as the safe grown-up: the texts say "a grown-up".

## The warning is for grown-ups

The teacher is not reviewed yet, and that is said in the README, on PyPI, in the control panel in all 14 languages and on its card in Emkay's store. The child never hears it – a warning in the middle of a talk about hand washing would only confuse. It is up to the grown-up to decide whether to try it, and to listen along.
