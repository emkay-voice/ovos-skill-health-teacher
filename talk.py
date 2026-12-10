"""A talk: how the health teacher goes through one topic – and where to call.

It is teacher-core's Talk (docs/talk.md): a few calm sentences, small
"what do you do?" and "true or false?" questions explained kindly whatever
was chosen, the sources once at the end, and only "topic gone through" kept.
On top of that:

* **Where to call.** Every topic in part B (illness and medicine) ends with
  where to call: tell a grown-up, your own doctor, the out-of-hours line,
  and the emergency number – the medicine topics also the poison line. The
  numbers are the country's (care.py), each said, written big on the screen,
  and with the page it was checked against and the date small under it.
* **The country's emergency number in the texts.** "For big burns you call
  {emergency}" says 112, 999, 911 or 113 – whatever the country's is.

The talk never asks about the learner's own body, illnesses or medicine. If
someone says something serious – or that someone has swallowed something –
the safety layer takes over (safety.py), and the talk stops there.
"""
from datetime import date
from typing import Callable, List, Optional
from urllib.parse import urlparse

from ovos_teacher_core.lesson import Talk
from ovos_teacher_core.safety import said_number

#: topics that also give the poison line
POISON_TOPICS = ("medicine_safety", "medicine")

MONTHS = {
    "da": ("jan.", "feb.", "mar.", "apr.", "maj", "jun.", "jul.", "aug.", "sep.", "okt.", "nov.", "dec."),
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
}


def when(iso: str, lang: str) -> str:
    """"2026-12-10" as "10. dec. 2026" / "10 Dec 2026" – ISO for other languages."""
    try:
        d = date.fromisoformat(iso)
    except (TypeError, ValueError):
        return iso or ""
    months = MONTHS.get((lang or "").split("-")[0])
    if not months:
        return d.isoformat()
    m = months[d.month - 1]
    return f"{d.day}. {m} {d.year}" if lang.startswith("da") else f"{d.day} {m} {d.year}"


def fill(care: dict) -> dict:
    """The care fields texts can use, the numbers as they are said."""
    return {"emergency": said_number(care.get("emergency", "112"))}


def checked_label(r, source: Optional[str], checked: Optional[str]) -> str:
    """ "Tjekket 10. dec. 2026 · regionh.dk": where a number was checked, and when."""
    return r.pair("care_checked", {"date": when(checked, r.lang),
                                   "site": urlparse(source or "").netloc.replace("www.", "")})[1]


def care_lines(r, care: dict, poison: bool = False) -> List[tuple]:
    """[(said, written, drawing or None)]: who to call, as said, written, and
    the number card on the screen (with where and when it was checked)."""
    out = []

    def add(key, data=None, number=None, name=None, source=None, checked=None):
        data = data or {}
        said = r.pair(key, {k: said_number(v) if k.endswith(("number", "emergency")) else v
                            for k, v in data.items()})[0]
        written = r.pair(key, data)[1]
        drawing = None
        if number:
            label = checked_label(r, source, checked)
            drawing = {"kind": "number", "name": name or "", "number": number, "checked_label": label,
                       "source": source, "checked": checked}
        out.append((said, written, drawing))

    add("care_intro")
    add("care_doctor")
    if care.get("after_hours_number"):
        add("care_after_hours", {"after_hours": care["after_hours"], "after_hours_number": care["after_hours_number"]},
            number=care["after_hours_number"], name=care["after_hours"],
            source=care.get("after_hours_source"), checked=care.get("after_hours_checked"))
    elif care.get("after_hours_find"):
        add("care_after_hours_find", {"after_hours": care["after_hours"], "after_hours_find": care["after_hours_find"]})
    elif care.get("after_hours"):
        add("care_after_hours_noline", {"after_hours": care["after_hours"]})
    add("care_emergency", {"emergency": care["emergency"]}, number=care["emergency"],
        name=r.pair("care_emergency_name")[1], source=care.get("emergency_source"), checked=care.get("emergency_checked"))
    if poison and care.get("poison_number"):
        add("care_poison", {"poison": care["poison"], "poison_number": care["poison_number"]},
            number=care["poison_number"], name=care["poison"],
            source=care.get("poison_source"), checked=care.get("poison_checked"))
    return out


class HealthTalk(Talk):
    """teacher-core's Talk, with the country's numbers in the texts and, for
    part B, where to call at the end. ``care`` is care.lines(); ``with_care``
    says whether this topic ends with where to call."""

    def __init__(self, teacher, learner: dict, engine_id: str, covered: Optional[Callable] = None,
                 questions: Optional[list] = None, sources: Optional[Callable] = None,
                 care: Optional[dict] = None, with_care: bool = False, seed: Optional[int] = None):
        super().__init__(teacher, learner, engine_id, covered=covered, questions=questions, sources=sources,
                         seed=seed)
        self.care = care or {"emergency": "112"}
        self.with_care = with_care
        self.fill = fill(self.care)
        self.written_fill = {"emergency": self.care.get("emergency", "112")}

    def say_text(self, key: str, data=None):
        found = self.sources(key) if self.sources else None
        for x in found or []:
            if x not in self.used:
                self.used.append(x)
        said = self.r.pair(key, {**(data or {}), **self.fill})[0]
        written = self.r.pair(key, {**(data or {}), **self.written_fill})[1]
        self._emit((said, written))
        if found:
            names = []
            for x in found:
                if x.get("name") and x["name"] not in names:
                    names.append(x["name"])
            snap = self._boards[-1]
            snap["source"] = [dict(x) for x in found]
            snap["source_label"] = self.r.pair("source_line", {"sources": self.r.join(names)})[1]

    def question(self, p):
        return (self.r.pair("q_" + p.question, {**p.data, **self.fill})[0],
                self.r.pair("q_" + p.question, {**p.data, **self.written_fill})[1])

    def _run(self):
        yield from super()._run()
        if self.with_care:
            self.say_care()

    def say_care(self):
        title = self.r.pair("care_title")[1]
        for said, written, drawing in care_lines(self.r, self.care, self.engine.id in POISON_TOPICS):
            self.board.clear(title, drawing)
            self._emit((said, written))
