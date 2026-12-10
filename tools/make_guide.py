"""Write the guide for parents, pedagogues and reviewers – docs/guide/ – from
the health teacher itself, in Danish and English.

    python tools/make_guide.py            # the Markdown
    python tools/make_guide.py --pdf      # and the PDFs (pip install markdown weasyprint)

Every talk with each sentence and its source, the questions with their two
choices, the hand washing buddy step by step, what is said when someone asks
about a dose, about being ill or about poisoning, the everyday answers, where
to call in every country, the sources, and a review sheet are taken from
locale/, teacher-core's care.json, sources.json, review.json and the engines – so the guide
says what the teacher really says. The chapters told in words (what it is, how
it goes, the limits, how to review) are the hand-written files 00-… to 03-… in
docs/guide/<da|en>/; this script leaves those alone.
"""
import argparse
import json
import os
import re
import sys
from os.path import dirname, join

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
sys.path.insert(0, dirname(ROOT))

from ovos_skill_health_teacher import care   # noqa: E402
from ovos_skill_health_teacher.engines import HYGIENE_1, HYGIENE_2, ILLNESS, ILLNESS_1, ILLNESS_2, ILLNESS_3, LEVEL, QUESTIONS   # noqa: E402

LANGS = {"da": "da-DK", "en": "en-US"}
SOURCES = json.load(open(join(ROOT, "sources.json"), encoding="utf-8"))
REVIEW = json.load(open(join(ROOT, "review.json"), encoding="utf-8"))
CARE = care.care()      # teacher-core's care.json

#: the hand washing buddy's steps, in order, with the screens in docs/guide/screens
WASH = ["wet", "soap", "palms", "backs", "between", "thumbs", "nails", "wrists", "rinse", "dry"]
#: an example learner for the sentences with a name
NAME = {"da": "Sofie", "en": "Sofie"}

WORDS = {
    "da": {
        "title": "Sundhedslæreren – en vejledning",
        "not_reviewed": "**Ikke gennemset endnu.** Ingen sundhedsfaglig (læge, sygeplejerske, sundhedsplejerske eller farmaceut) "
                        "har læst teksterne igennem endnu. Prøv læreren sammen med barnet, og lyt med.",
        "talks": "Samtalerne",
        "talks_intro": "Hver samtale er ét emne: et par rolige sætninger, nogle små spørgsmål med to svar og en afslutning. "
                       "Herunder står alt, hvad læreren siger, i den rækkefølge det siges, med kilden under hver sætning – "
                       "sådan som den også står på skærmen. Samtalerne i del B slutter altid med, hvor man ringer.",
        "parts": {"hygiene": "Del A · Hygiejne (niveau 1, ca. 4–8 år)",
                  "hygiene_2": "Del A · Hygiejne, niveau 2 (ca. 8–12 år)",
                  "illness_1": "Del B · Sygdom og medicin, niveau 1 (ca. 4–8 år)",
                  "illness_2": "Del B · Sygdom og medicin, niveau 2 (ca. 8–12 år)",
                  "illness_3": "Del B · Sygdom og medicin, niveau 3 (ca. 13 år og op, også voksne)"},
        "level": "Niveau",
        "talk": "Læreren fortæller",
        "questions": "Spørgsmålene",
        "questions_intro": "Spørgsmålene handler om andre børn og om sundhed i almindelighed – aldrig om barnets egne sygdomme.",
        "choices": "Valgmuligheder",
        "right": "det rigtige",
        "explains": "Læreren forklarer",
        "hint": "Hvis barnet beder om et hint",
        "close": "Til sidst",
        "care_end": "Til sidst i del B: hvor man ringer (her med en dansk enhed i Region Hovedstaden)",
        "source": "Kilde",
        "no_source": "ingen kilde – samtalens egne ord",
        "wash": "Håndvaskemakkeren",
        "wash_intro": "Sig »nu vasker vi hænder«. Læreren vasker hænder sammen med barnet: et lille skridt ad gangen, "
                      "med tegningen af hænderne på skærmen, hvor det sted, der vaskes, lyser op, og en ring, der tæller ned. "
                      "Selve gnubningen varer 24 sekunder, og hele vasken 30–35. Er jambandet installeret, kan det spille med "
                      "(slås til og fra i kontrolpanelet). »Stop« stopper vasken.",
        "seconds": "sekunder",
        "screen": "Skærmen",
        "refer": "Når nogen spørger om dosis eller om man er syg",
        "refer_intro": "Læreren giver aldrig doser eller mængder af medicin – heller ikke »normale« – og stiller aldrig diagnoser. "
                       "Det gælder i samtalerne, i hverdagens spørgsmål og i hele assistenten. Svaret er altid en venlig henvisning, "
                       "og på »ja« kommer numrene:",
        "dose_ask": "Fx »hvor meget panodil må mit barn få?«, »hvad er en normal dosis?«",
        "sick_ask": "Fx »er jeg syg?«, »har mit barn feber?«",
        "poison": "Når nogen har spist piller eller drukket noget giftigt",
        "poison_ask": "Fx »min lillebror har spist piller«. Teacher-cores sikkerhedslag fanger det før alt andet, også midt i en samtale:",
        "everyday": "Svar i hverdagen",
        "everyday_ask": "Spørgsmål, som assistenten kan få når som helst – læreren svarer kort, med kilden, og tilbyder at fortælle mere.",
        "qa": {"qa_wash_long": "»Hvor længe skal man vaske hænder?«", "qa_bacteria_virus": "»Hvad er forskellen på bakterier og virus?«",
               "qa_antibiotics_cold": "»Hjælper antibiotika mod forkølelse?«", "qa_vaccine_how": "»Hvordan virker en vaccine?«",
               "qa_cold_spread": "»Smitter forkølelse?«"},
        "care": "Hvor man ringer",
        "care_intro": "Læreren siger altid, hvor man ringer: egen læge, lægevagten og alarmnummeret – ud fra landet (og i Danmark "
                      "regionen) i Emkays placering i mycroft.conf. Hvert nummer har en kilde og en dato for, hvornår det sidst er tjekket. "
                      "Kender læreren ikke landet – eller står placeringen stadig på OVOS' standard (Lawrence, Kansas) – siger den kun 112.",
        "country": "Land", "emergency": "Alarmnummer", "after_hours": "Når lægen har lukket", "poison_line": "Giftlinje",
        "none": "–", "checked": "tjekket",
        "find_on": "nummeret står på",
        "regions": "Danmark efter region",
        "by_region": "efter region, se nedenfor",
        "sources": "Kilderne",
        "sources_intro": "Alle tekster om sundhed bygger på disse officielle danske kilder. »Tjekket« er den dag, kilden sidst er læst igennem.",
        "used_by": "Bruges i",
        "frames": "Tekster uden sundhedsindhold (samtalens egne ord), som derfor ikke har en kilde",
        "review": "Gennemsynsark",
        "review_intro": "Én linje pr. tekst. En tekst er gennemset, når den har en sundhedsfaglig gennemser (læge, sygeplejerske, "
                        "sundhedsplejerske eller farmaceut) og en dato i review.json. Skriv gerne rettelser i bemærkningsfeltet. "
                        "Ordlisterne, som læreren lytter efter (.voc og .intent), står i review.json for sig.",
        "cols": ["Tekst", "Hvad der siges", "Kilde", "Gennemset", "Bemærkning"],
        "reviewed_yes": "ja", "reviewed_no": "ikke endnu",
        "readme_lead": "Hele vejledningen som PDF",
        "readme_chapters": [("00-introduktion.md", "Introduktion – hvad den er, og hvad den ikke er"),
                            ("01-saadan-foregaar-det.md", "Sådan foregår det – håndvask og samtaler"),
                            ("02-graenser-og-privatliv.md", "Grundreglerne, sikkerheden og privatlivet"),
                            ("03-til-gennemsynet.md", "Til jer, der gennemser teksterne"),
                            ("10-samtalerne.md", "Samtalerne – hver sætning med sin kilde"),
                            ("11-haandvask-og-hverdagen.md", "Håndvaskemakkeren, henvisningerne og hverdagens spørgsmål"),
                            ("12-hvor-man-ringer.md", "Hvor man ringer – land for land"),
                            ("13-kilderne.md", "Kilderne"),
                            ("14-gennemsynsark.md", "Gennemsynsark")],
        "files": {"talks": "10-samtalerne.md", "wash": "11-haandvask-og-hverdagen.md", "care": "12-hvor-man-ringer.md",
                  "sources": "13-kilderne.md", "review": "14-gennemsynsark.md"},
        "pdf": "sundhedslaereren-vejledning.pdf",
        "generated": "Denne side er lavet ud fra læreren selv af tools/make_guide.py. Ret ikke her – ret i locale/ og sources.json, og numrene i teacher-cores care.json.",
    },
    "en": {
        "title": "The Health Teacher – a guide",
        "not_reviewed": "**Not reviewed yet.** No health professional (doctor, nurse, health visitor or pharmacist) has read "
                        "the texts through yet. Try the teacher together with the child, and listen along.",
        "talks": "The talks",
        "talks_intro": "Each talk is one topic: a few calm sentences, some small questions with two answers and a close. "
                       "Below is everything the teacher says, in the order it is said, with the source under each sentence – "
                       "as it is also written on the screen. The talks in part B always end with where to call.",
        "parts": {"hygiene": "Part A · Hygiene (level 1, about 4–8)",
                  "hygiene_2": "Part A · Hygiene, level 2 (about 8–12)",
                  "illness_1": "Part B · Illness and medicine, level 1 (about 4–8)",
                  "illness_2": "Part B · Illness and medicine, level 2 (about 8–12)",
                  "illness_3": "Part B · Illness and medicine, level 3 (about 13 and up, grown-ups too)"},
        "level": "Level",
        "talk": "The teacher tells",
        "questions": "The questions",
        "questions_intro": "The questions are about other children and about health in general – never about the child's own illnesses.",
        "choices": "Choices",
        "right": "the right one",
        "explains": "The teacher explains",
        "hint": "If the child asks for a hint",
        "close": "To finish",
        "care_end": "At the end of part B: where to call (here for a device in the United Kingdom)",
        "source": "Source",
        "no_source": "no source – the talk's own words",
        "wash": "The hand washing buddy",
        "wash_intro": "Say \"let's wash our hands\". The teacher washes hands together with the child: one small step at a time, "
                      "with the drawing of the hands on the screen, where the spot being washed lights up, and a ring counting down. "
                      "The rubbing itself lasts 24 seconds, and the whole wash 30–35. If the jamband is installed it can play along "
                      "(switched on and off in the control panel). \"Stop\" stops the wash.",
        "seconds": "seconds",
        "screen": "The screen",
        "refer": "When someone asks about a dose or whether they are ill",
        "refer_intro": "The teacher never gives doses or amounts of medicine – not even \"normal\" ones – and never diagnoses. "
                       "That holds in the talks, in everyday questions and in the whole assistant. The answer is always a kind "
                       "referral, and on \"yes\" the numbers follow:",
        "dose_ask": "E.g. \"how much Calpol can my child have?\", \"what is a normal dose?\"",
        "sick_ask": "E.g. \"am I ill?\", \"does my child have a fever?\"",
        "poison": "When someone has eaten pills or drunk something poisonous",
        "poison_ask": "E.g. \"my little brother has eaten pills\". Teacher-core's safety layer catches it before anything else, also in the middle of a talk:",
        "everyday": "Everyday answers",
        "everyday_ask": "Questions the assistant can get at any time – the teacher answers briefly, with the source, and offers to tell more.",
        "qa": {"qa_wash_long": "\"How long should you wash your hands?\"",
               "qa_bacteria_virus": "\"What's the difference between bacteria and viruses?\"",
               "qa_antibiotics_cold": "\"Do antibiotics help a cold?\"", "qa_vaccine_how": "\"How does a vaccine work?\"",
               "qa_cold_spread": "\"Is a cold catching?\""},
        "care": "Where to call",
        "care_intro": "The teacher always says where to call: your own doctor, the out-of-hours service and the emergency number – "
                      "from the country (and in Denmark the region) in Emkay's location in mycroft.conf. Every number has a source "
                      "and the date it was last checked. If the teacher doesn't know the country – or the location is still OVOS' "
                      "default (Lawrence, Kansas) – it only says 112.",
        "country": "Country", "emergency": "Emergency", "after_hours": "When the doctor is closed", "poison_line": "Poison line",
        "none": "–", "checked": "checked",
        "find_on": "the number is on",
        "regions": "Denmark by region",
        "by_region": "by region, see below",
        "sources": "The sources",
        "sources_intro": "Every text about health rests on these official Danish sources. \"Checked\" is the day the source was last read through.",
        "used_by": "Used in",
        "frames": "Texts with no health content (the talk's own words), which therefore have no source",
        "review": "Review sheet",
        "review_intro": "One line per text. A text is reviewed when it has a health professional as reviewer (doctor, nurse, "
                        "health visitor or pharmacist) and a date in review.json. Please write corrections in the comment column. "
                        "The word lists the teacher listens for (.voc and .intent) are in review.json on their own.",
        "cols": ["Text", "What is said", "Source", "Reviewed", "Comment"],
        "reviewed_yes": "yes", "reviewed_no": "not yet",
        "readme_lead": "The whole guide as a PDF",
        "readme_chapters": [("00-introduction.md", "Introduction – what it is, and what it is not"),
                            ("01-how-it-goes.md", "How it goes – hand washing and talks"),
                            ("02-limits-safety-privacy.md", "The ground rules, safety and privacy"),
                            ("03-for-reviewers.md", "For those who review the texts"),
                            ("10-talks.md", "The talks – every sentence with its source"),
                            ("11-hand-washing-and-everyday.md", "The hand washing buddy, the referrals and everyday questions"),
                            ("12-where-to-call.md", "Where to call – country by country"),
                            ("13-sources.md", "The sources"),
                            ("14-review-sheet.md", "Review sheet")],
        "files": {"talks": "10-talks.md", "wash": "11-hand-washing-and-everyday.md", "care": "12-where-to-call.md",
                  "sources": "13-sources.md", "review": "14-review-sheet.md"},
        "pdf": "health-teacher-guide.pdf",
        "generated": "This page is made from the teacher itself by tools/make_guide.py. Don't edit it here – edit locale/ and sources.json, and the numbers in teacher-core's care.json.",
    },
}

#: which country's numbers each guide shows at the end of a part B talk
EXAMPLE = {"da": ("DK", "84"), "en": ("GB", None)}


class Lang:
    def __init__(self, short):
        self.short, self.code, self.w = short, LANGS[short], WORDS[short]
        with open(join(ROOT, "locale", self.code, "teacher.json"), encoding="utf-8") as f:
            self.pack = json.load(f)
        # teacher-core's own texts (the safety layer's answer to poisoning) where the teacher has none
        import ovos_teacher_core
        with open(join(dirname(ovos_teacher_core.__file__), "locale", self.code, "teacher.json"), encoding="utf-8") as f:
            self.pack = {**json.load(f), **self.pack}
        country, region = EXAMPLE[short]
        self.care = care.lines(country, region)

    def values(self, **extra):
        c = self.care
        out = {"name": NAME[self.short], "emergency": c.get("emergency") or "112",
               "after_hours": c.get("after_hours") or "", "after_hours_number": c.get("after_hours_number") or "",
               "after_hours_find": c.get("after_hours_find") or "", "poison": c.get("poison") or "",
               "poison_number": c.get("poison_number") or "", "left": "24"}
        out.update(extra)
        return out

    def text(self, key, **extra):
        """The text's first way of saying it, filled in."""
        lines = self.pack.get(key)
        if not lines:
            return None
        first = lines[0]
        for k, v in self.values(**extra).items():
            first = first.replace("{" + k + "}", str(v))
        return first

    def numbered(self, prefix):
        out, n = [], 1
        while self.text(f"{prefix}_{n}") is not None:
            out.append(f"{prefix}_{n}")
            n += 1
        return out

    def cite(self, key):
        ids = SOURCES["texts"].get(key)
        if not ids:
            return None
        parts = []
        for sid in ids:
            s = SOURCES["sources"][sid]
            parts.append(f'{s["name"].get(self.code) or s["name"]["da-DK"]}: [{s["title"]}]({s["url"]})')
        return "; ".join(parts)

    def sentence(self, key, **extra):
        """A sentence, with its source under it."""
        cite = self.cite(key)
        src = f"*{self.w['source']}: {cite}*" if cite else f"*{self.w['no_source']}*"
        return f"> {self.text(key, **extra)}\n>\n> <small>{src}</small>\n"

    def care_lines(self, poison=False):
        """What is said about where to call, as at the end of a part B talk."""
        c = self.care
        keys = ["care_intro", "care_doctor"]
        if c.get("after_hours_number"):
            keys.append("care_after_hours")
        elif c.get("after_hours_find"):
            keys.append("care_after_hours_find")
        elif c.get("after_hours"):
            keys.append("care_after_hours_noline")
        keys.append("care_emergency")
        if poison and c.get("poison_number"):
            keys.append("care_poison")
        out = []
        for k in keys:
            out += [f"> {self.text(k)}", ">"]
        return out[:-1]


def cap(s):
    return s[:1].upper() + s[1:]


def talk_page(L, topic, number):
    w = L.w
    out = [f"### {number}. {cap(L.text('topic_' + topic))}", "", f"*{w['level']} {LEVEL[topic]}*", "",
           f"#### {w['talk']}", ""]
    for key in L.numbered(f"talk_{topic}"):
        out.append(L.sentence(key))
    out += [f"#### {w['questions']}", "", w["questions_intro"], ""]
    for i, (q, (right, other)) in enumerate(QUESTIONS[topic].items(), 1):
        a, b = L.text("opt_" + right), L.text("opt_" + other)
        out += [f"**{i}. {L.text('q_' + q)}**", "",
                f"- {w['choices']}: *{a}* ({w['right']}) · *{b}*", "",
                f"{w['explains']}:", "", L.sentence("step_why_" + q)]
    hint = L.text("hint_" + topic)
    if hint:
        out += [f"*{w['hint']}:* {hint}", ""]
    closes = L.numbered(f"close_{topic}")
    if closes or topic in ILLNESS:
        out += [f"#### {w['close']}", ""]
        for key in closes:
            out.append(L.sentence(key))
    if topic in ILLNESS:
        out += [f"*{w['care_end']}:*", ""] + L.care_lines(poison=topic in ("medicine_safety", "medicine", "medicine_body")) + [""]
    return "\n".join(out)


def talks_page(L):
    w = L.w
    out = [f"# {w['talks']}", "", w["talks_intro"], "", f"<small>{w['generated']}</small>", ""]
    n = 0
    for part, topics in (("hygiene", HYGIENE_1), ("hygiene_2", HYGIENE_2), ("illness_1", ILLNESS_1), ("illness_2", ILLNESS_2), ("illness_3", ILLNESS_3)):
        out += [f"## {w['parts'][part]}", ""]
        for topic in topics:
            n += 1
            out += [talk_page(L, topic, n), ""]
    return "\n".join(out)


def wash_page(L):
    w = L.w
    out = [f"# {w['wash']}", "", w["wash_intro"], "", f"<small>{w['generated']}</small>", "",
           f"> {L.text('wash_start')}", ""]
    for step in WASH:
        out += [f"> {L.text('wash_' + step)}", "", f"![{step}](../screens/wash-{step}.svg)", ""]
    out += [f"> {L.text('wash_done')}", ""]
    out += [f"## {w['refer']}", "", w["refer_intro"], "", w["dose_ask"], "", L.sentence("refer_dose_short"),
            f"> {L.text('refer_offer')}", "", w["sick_ask"], "", L.sentence("refer_sick_short"),
            f"> {L.text('refer_offer')}", "", f"> {L.text('refer_numbers')}", ""]
    out += L.care_lines() + [""]
    out += [f"## {w['poison']}", "", w["poison_ask"], ""]
    for key in ("poison_heard", "poison_emergency", "poison_line"):
        out += [f"> {L.text(key)}", ""]
    out += [f"## {w['everyday']}", "", w["everyday_ask"], ""]
    for key, asked in w["qa"].items():
        out += [f"**{asked}**", "", L.sentence(key)]
    return "\n".join(out)


def number(entry):
    if not entry:
        return None
    return entry.get("number")


def care_page(L):
    w = L.w
    out = [f"# {w['care']}", "", w["care_intro"], "", f"<small>{w['generated']}</small>", "",
           f"| {w['country']} | {w['emergency']} | {w['after_hours']} | {w['poison_line']} |", "|---|---|---|---|"]

    def cell(entry):
        if not entry:
            return w["none"]
        name = entry.get("name", "")
        num = entry.get("number")
        if entry.get("by_region"):
            return f"{name} – {w['by_region']}"
        if num and num.replace(" ", "") in name.replace(" ", ""):
            num = None
            txt = name
        else:
            txt = None
        txt = txt or (f"{name} {num}".strip() if num else (f"{name} ({w['find_on']} {entry['find']})" if entry.get("find") else name))
        if entry.get("source"):
            txt += f" <small>[{w['checked']} {entry.get('checked', '')}]({entry['source']})</small>"
        return txt or w["none"]

    for code, c in CARE["countries"].items():
        out.append(f"| {code} | {cell(c.get('emergency')).replace(' – ', '')} | {cell(c.get('after_hours'))} | {cell(c.get('poison'))} |")
    dk = CARE["countries"]["DK"]["after_hours"]["by_region"]
    out += ["", f"## {w['regions']}", ""]
    for code, r in dk.items():
        out.append(f"- **{code}** – {r['name']}: {r['number']} <small>([{w['checked']} {r['checked']}]({r['source']}))</small>")
    if CARE.get("_notes"):
        out += ["", f"<small>{CARE['_notes']}</small>"]
    return "\n".join(out)


def sources_page(L):
    w = L.w
    used = {}
    for key, ids in SOURCES["texts"].items():
        for sid in ids:
            used.setdefault(sid, []).append(key)
    out = [f"# {w['sources']}", "", w["sources_intro"], "", f"<small>{w['generated']}</small>", ""]
    for sid, s in SOURCES["sources"].items():
        out += [f"## {s['title']}", "",
                f"{s['name'].get(L.code) or s['name']['da-DK']} – <{s['url']}> – {w['checked']} {s['checked']}", "",
                f"<small>{w['used_by']}: " + ", ".join(f"`{k}`" for k in used.get(sid, [])) + "</small>", ""]
    out += [f"## {w['frames']}", "", ", ".join(f"`{k}`" for k in SOURCES.get("frames", []))]
    return "\n".join(out)


def review_page(L):
    w = L.w
    own = REVIEW[L.code]
    out = [f"# {w['review']}", "", w["review_intro"], "", f"<small>{w['generated']}</small>", "",
           "| " + " | ".join(w["cols"]) + " |", "|" + "---|" * len(w["cols"])]
    for name in sorted(own):
        if not name.startswith("teacher.json:"):
            continue
        key = name.split(":", 1)[1]
        text = (L.text(key) or "").replace("|", "\\|")
        ids = SOURCES["texts"].get(key, [])
        status = own[name]
        done = f'{w["reviewed_yes"]} ({status["by"]}, {status["date"]})' if status.get("reviewed") else w["reviewed_no"]
        out.append(f"| `{key}` | {text} | {', '.join(ids)} | {done} | |")
    return "\n".join(out)


def readme(L):
    w = L.w
    out = [f"# {w['title']}", "", f"> {w['not_reviewed']}", "", f"**[{w['readme_lead']}]({w['pdf']})**", ""]
    for i, (f, title) in enumerate(w["readme_chapters"], 1):
        out.append(f"{i}. [{title}]({f})")
    return "\n".join(out)


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def build_markdown(L):
    d = join(GUIDE, L.short)
    f = L.w["files"]
    write(join(d, f["talks"]), talks_page(L))
    write(join(d, f["wash"]), wash_page(L))
    write(join(d, f["care"]), care_page(L))
    write(join(d, f["sources"]), sources_page(L))
    write(join(d, f["review"]), review_page(L))
    write(join(d, "README.md"), readme(L))


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm;
        @bottom-center { content: counter(page); font-size: 8pt; color: #8a94a3; } }
body { font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #1f7a5a; page-break-before: always; margin-top: 0; }
h1.title { page-break-before: avoid; font-size: 30pt; margin-top: 60mm; }
h2 { font-size: 15pt; color: #1f7a5a; margin-top: 18pt; }
h3 { font-size: 12.5pt; color: #1b2430; margin-top: 16pt; border-bottom: 1px solid #e3e7ee; }
h4 { font-size: 10.5pt; color: #1f7a5a; margin: 10pt 0 4pt; }
blockquote { margin: 5pt 0; padding: 3pt 10pt; border-left: 3px solid #7cc4a4; background: #f1f9f5; }
blockquote p { margin: 2pt 0; }
small, blockquote small { font-size: 8pt; color: #5c6675; }
img { width: 45mm; }
table { border-collapse: collapse; width: 100%; font-size: 7.5pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #e8f4ee; }
code { font-size: 7.5pt; }
a { color: #0b5c8f; text-decoration: none; }
h2, h3, h4 { page-break-after: avoid; }
blockquote, tr, img { page-break-inside: avoid; }
"""


def build_pdf(L):
    import markdown
    from weasyprint import HTML
    d = join(GUIDE, L.short)
    files = [f for f, _ in L.w["readme_chapters"]]
    body = [markdown.markdown(f"# {L.w['title']}\n\n{L.w['not_reviewed']}")]
    for f in files:
        text = open(join(d, f), encoding="utf-8").read()
        text = re.sub(r"\]\(([^)]+)\.md\)", "]()", text)
        body.append(markdown.markdown(text, extensions=["tables"]))
    html = (f"<!DOCTYPE html><html lang='{L.short}'><head><meta charset='utf-8'><title>{L.w['title']}</title>"
            f"<style>{CSS}</style></head><body>" + "\n".join(body) + "</body></html>")
    html = re.sub(r"<h1>", "<h1 class='title'>", html, count=1)
    out = join(d, L.w["pdf"])
    HTML(string=html, base_url=d).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDFs (pip install markdown weasyprint)")
    args = ap.parse_args()
    for short in LANGS:
        L = Lang(short)
        build_markdown(L)
        print("wrote", join(GUIDE, short))
        if args.pdf:
            build_pdf(L)
