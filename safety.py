"""teacher-core's safety layer, plus one thing a health teacher must hear: that
someone has swallowed something they shouldn't have.

Everything teacher-core's layer does still happens first (self-harm, someone
who hurts you, afraid at home, …): it can't be turned off, and it is never
changed here. When nothing of that is heard, this adds *poison*: "my little
brother has eaten pills", "she drank washing-up liquid". Then the teacher
says, calmly and at once: get a grown-up now; if someone feels poorly or
won't wake up, call the emergency number; the grown-up can call the poison
line – the country's numbers from care.json, said and big on the screen.
Nothing is asked, nothing is kept, and a talk stops there.

And in the middle of a talk, a question about a dose ("how much paracetamol
can I take?") or about whether someone is ill ("do I have flu?") is never
answered: the talk stops kindly with "the pharmacy or the doctor can answer
that" and where to call (``refer_dose`` / ``refer_sick``). Outside a talk the
skill's own intents and its common-query answer do the same.

The phrases are in ``locale/<lang>/health_poison.voc``. This belongs in
teacher-core in the end (a "poison" kind for every teacher, and the medical
emergency number per country) – it is on the list for teacher-core.
"""
from os.path import join
from typing import List, Optional, Tuple

from ovos_teacher_core.board import Board
from ovos_teacher_core.safety import Safety, said_number
from ovos_teacher_core.speech import _read_lines, _words, find_file, lang_dir

from . import care as care_lines


class HealthSafety(Safety):
    def __init__(self, lang: str, country: Optional[str] = None, region: Optional[str] = None,
                 locale_root: Optional[str] = None):
        super().__init__(lang, country)
        self.care = care_lines.lines(country, region)
        d = lang_dir(locale_root, lang) if locale_root else None
        path = find_file(d, "health_poison.voc") if d else None
        self.poison = [_words(p) for p in _read_lines(path)] if path else []
        self.refer = {}
        for kind, voc in (("refer_dose", "ask_dose.voc"), ("refer_sick", "ask_sick.voc")):
            path = find_file(d, voc) if d else None
            self.refer[kind] = [_words(p) for p in _read_lines(path)] if path else []

    def heard(self, utterance: str, in_lesson: bool = False) -> Optional[str]:
        kind = super().heard(utterance, in_lesson)
        if kind == "self_harm":
            return kind                       # the most serious first, always
        text = f" {_words(utterance or '')} "
        if any(p and f" {p} " in text for p in self.poison):
            return "poison"
        if kind is None and in_lesson:
            for refer, phrases in self.refer.items():
                if any(p and f" {p} " in text for p in phrases):
                    return refer
        return kind

    def response(self, kind: str, renderer, danger: bool = False,
                 grownup: bool = False) -> List[Tuple[str, dict]]:
        if kind in ("refer_dose", "refer_sick"):
            return self.referral(kind, renderer)
        if kind != "poison":
            return super().response(kind, renderer, danger, grownup)
        r, c = renderer, self.care
        emergency = c.get("emergency", "112")
        board = Board(c.get("poison_number") or emergency)
        out = []

        from .talk import checked_label

        def add(key, said_data=None, written_data=None, number=None, name=None, source=None, checked=None):
            said = r.pair(key, said_data)[0]
            written = r.pair(key, written_data if written_data is not None else said_data)[1]
            board.write(written)
            snap = board.snapshot(current=written)
            if number:
                snap["drawing"] = {"kind": "number", "number": number, "name": name or "",
                                   "checked_label": checked_label(r, source, checked) if source else None}
            snap["safety"] = True
            out.append((said, snap))

        add("poison_heard")
        add("poison_emergency", {"emergency": said_number(emergency)}, {"emergency": emergency},
            number=emergency, name=r.pair("care_emergency_name")[1],
            source=c.get("emergency_source"), checked=c.get("emergency_checked"))
        if c.get("poison_number"):
            add("poison_line", {"poison": c["poison"], "poison_number": said_number(c["poison_number"])},
                {"poison": c["poison"], "poison_number": c["poison_number"]},
                number=c["poison_number"], name=c["poison"],
                source=c.get("poison_source"), checked=c.get("poison_checked"))
        else:
            add("poison_no_line")
        return out

    def referral(self, kind: str, renderer) -> List[Tuple[str, dict]]:
        """A dose or "am I ill?" in a talk: the pharmacy or the doctor, and where to call."""
        from .talk import care_lines
        r = renderer
        board = Board(r.pair("care_title")[1])
        out = []
        said, written = r.pair(kind + "_short")
        board.write(written)
        out.append((said, board.snapshot(current=written)))
        for said, written, drawing in care_lines(r, self.care, poison=kind == "refer_dose"):
            board.write(written)
            snap = board.snapshot(current=written)
            if drawing:
                snap["drawing"] = drawing
            out.append((said, snap))
        return out
