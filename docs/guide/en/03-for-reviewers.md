# For those who review the texts

Thank you for reading along. The Health Teacher is out only as an alpha, marked as not reviewed, until a health professional – a doctor, a nurse, a health visitor or a pharmacist – has read every text through.

## What I would like you to look for

- **Is it right?** Does the sentence say the same as its source – no more, no less?
- **Is it said so a child understands** – without frightening?
- **Is a number of medicine, a dose or a diagnosis hiding anywhere?** There must be none.
- **Is something important missing** that the sources say – or is something there that shouldn't be?
- **First aid:** are the steps for small cuts and burns right, and is it clear when to call for help?
- **The questions:** is the explanation kind whatever the child answered?
- **Where to call:** are the numbers, and when to call which, right for your country?

## How

- The chapter *The talks* shows each talk as it is said, with the source under each sentence.
- The chapter *The hand washing buddy, the referrals and everyday questions* shows what is said outside the talks.
- The *review sheet* has one line per text with an empty column for comments. Write in the PDF, in a spreadsheet or in an email – whatever suits you.
- If you would rather listen than read, the teacher can be tried on an Emkay. `python tools/transcript.py en-US germs …` prints a whole talk and `python tools/transcript.py en-US wash` the hand washing.

When a text is reviewed, it gets your name, your role (doctor, nurse, health visitor or pharmacist) and the date in `review.json`. Until every text is reviewed, the teacher is released only as an alpha – the release workflow refuses anything else. Only then does a proper release follow.

## Other languages

The 12 languages besides Danish and English are machine translated and rest on the Danish sources. Each language must be read through by a health professional who speaks it, and get its own country's sources, before it counts as reviewed.
