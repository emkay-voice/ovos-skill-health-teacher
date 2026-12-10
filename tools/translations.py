"""Write the twelve Emkay languages besides Danish and English (those two are
written by hand) from tools/translations/<lang>.json, so they can be read and
corrected in one place.

    python tools/translations.py

They are machine translated from the English and Danish and NOT reviewed –
like every text here they need a health professional who speaks the language
before any stable release (review.json). The sources stay the Danish ones,
and the numbers to call come from care.json, whatever the language.

Each language file has:
  T      {teacher.json key: text}                          -> teacher.json
  O      {choice: [how the teacher says it, ways it is heard …]} -> opt_<choice> + opt_<choice>.voc
  V      {file (.voc/.intent): [lines]}                    -> the vocs and intents
  SKILL  {"name", "description", "examples"}               -> skill.json
  PANEL  {"health.title", …}                               -> controlpanel.json

It checks that every language has every text and file English has, with the
same {fields}. Run tools/review.py and teacher-core's controlpanel tool after it.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
SRC = ROOT / "tools" / "translations"
FIELDS = re.compile(r"{(\w+)}")
LANGS = ["ca-ES", "de-DE", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def fields(text):
    return set(FIELDS.findall(text))


def write(lang, problems):
    src = json.loads((SRC / f"{lang}.json").read_text(encoding="utf-8"))
    en = json.loads((LOCALE / "en-US" / "teacher.json").read_text(encoding="utf-8"))
    out = LOCALE / lang
    out.mkdir(exist_ok=True)
    pack = {}
    for key, lines in en.items():
        if key.startswith("opt_"):
            choice = key[4:]
            got = src["O"].get(choice)
            if not got:
                problems.append(f"{lang}: no choice {choice}")
                continue
            pack[key] = [got[0]]
            (out / f"opt_{choice}.voc").write_text("\n".join(got) + "\n", encoding="utf-8")
            continue
        text = src["T"].get(key)
        if text is None:
            problems.append(f"{lang}: no text {key}")
            continue
        if fields(text) != fields(lines[0]):
            problems.append(f"{lang}/{key}: fields {sorted(fields(text))} – English has {sorted(fields(lines[0]))}")
        pack[key] = [text]
    (out / "teacher.json").write_text(json.dumps(dict(sorted(pack.items())), ensure_ascii=False, indent=1) + "\n",
                                      encoding="utf-8")
    for p in (LOCALE / "en-US").iterdir():
        if p.suffix in (".voc", ".intent") and not p.name.startswith("opt_"):
            lines = src["V"].get(p.name)
            if not lines:
                problems.append(f"{lang}: no {p.name}")
                continue
            (out / p.name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    en_skill = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))
    skill = {**en_skill, **src["SKILL"]}
    (out / "skill.json").write_text(json.dumps(skill, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "controlpanel.json").write_text(json.dumps(src["PANEL"], ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    problems = []
    for lang in LANGS:
        if (SRC / f"{lang}.json").exists():
            write(lang, problems)
            print(lang)
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
