"""review.json: every text the health teacher says, shows or listens for, and
whether a health professional has read it through.

    python tools/review.py              add new texts, drop gone ones (marks are kept)
    python tools/review.py --check TAG  exit 1 unless every text is reviewed – or TAG is an alpha
    python tools/review.py --left       how many texts are left, per language

A text counts as reviewed when it has a reviewer (``by``), the reviewer's
profession (``role``: doctor, nurse, health visitor or pharmacist) and a
date. The release workflow's ``reviewed`` job runs ``--check`` on every tag:
until every text in every language is reviewed, only alphas (v0.1.0a1, …)
can go out.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "review.json"
ROLES = ["doctor", "nurse", "health_visitor", "pharmacist"]
ABOUT = ("Every text the health teacher says, shows or listens for, and whether a health professional has read "
         "it through. A text is reviewed when it has a reviewer ('by'), their profession ('role': one of '_roles' – "
         "a doctor, nurse, health visitor (sundhedsplejerske) or pharmacist) and a date. Languages other than da-DK "
         "and en-US are machine translated. Releases other than alphas are blocked until every text in every "
         "language is reviewed (the workflow's 'reviewed' job, tools/review.py --check).")


def names(lang_dir: Path):
    pack = json.loads((lang_dir / "teacher.json").read_text(encoding="utf-8"))
    out = [f"teacher.json:{k}" for k in pack]
    out += [p.name for p in lang_dir.iterdir() if p.name != "teacher.json"]
    return sorted(out)


def update():
    old = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
    new = {"_about": ABOUT, "_roles": ROLES}
    for lang_dir in sorted(p for p in (ROOT / "locale").iterdir() if p.is_dir()):
        was = old.get(lang_dir.name, {})
        new[lang_dir.name] = {n: was.get(n) or {"reviewed": False, "by": None, "role": None, "date": None}
                              for n in names(lang_dir)}
    FILE.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def left(review):
    out = []
    for lang, files in review.items():
        if lang.startswith("_"):
            continue
        for name, s in files.items():
            ok = s.get("reviewed") and s.get("by") and s.get("date") and s.get("role") in review["_roles"]
            if not ok:
                out.append(f"{lang}/{name}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", metavar="TAG")
    ap.add_argument("--left", action="store_true")
    a = ap.parse_args(argv)
    if a.check is None and not a.left:
        update()
        return 0
    review = json.loads(FILE.read_text(encoding="utf-8"))
    rest = left(review)
    if a.left:
        for lang in sorted({x.split("/")[0] for x in rest}):
            print(lang, sum(1 for x in rest if x.startswith(lang + "/")))
        return 0
    if not rest:
        print("every text is reviewed by a health professional")
        return 0
    if re.search(r"a[0-9]+$", a.check):
        print(f"::warning::{len(rest)} texts are not reviewed by a health professional yet – an alpha only, "
              "marked as not reviewed")
        return 0
    print(f"{len(rest)} texts are not reviewed by a health professional yet, e.g. {rest[:5]} – only an alpha "
          "can go out")
    return 1


if __name__ == "__main__":
    sys.exit(main())
