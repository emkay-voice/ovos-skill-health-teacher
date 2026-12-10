"""teacher-core's safety layer, plus what a health teacher must never answer.

Everything teacher-core's layer does happens first and is never changed here:
self-harm, someone who hurts you, afraid at home – and poisoning ("my little
brother has eaten pills"): get a grown-up now, the emergency number, the
country's poison line (teacher-core's safety.py and care.py). The only thing
added to that is the number card under each number – the number big, and the
page it was checked against and the date small under it – as on every other
number this teacher shows.

And in the middle of a talk, a question about a dose ("how much paracetamol
can I take?") or about whether someone is ill ("do I have flu?") is never
answered: the talk stops kindly with "the pharmacy or the doctor can answer
that" and where to call (``refer_dose`` / ``refer_sick``). Outside a talk the
skill's own intents and its common-query answer do the same.
"""
from typing import List, Optional, Tuple

from ovos_teacher_core.board import Board
from ovos_teacher_core.safety import Safety
from ovos_teacher_core.speech import _read_lines, _words, find_file, lang_dir

from . import care as care_lines


class HealthSafety(Safety):
    def __init__(self, lang: str, country: Optional[str] = None, region: Optional[str] = None,
                 locale_root: Optional[str] = None):
        super().__init__(lang, country, region)
        self.care = care_lines.lines(country, region)
        d = lang_dir(locale_root, lang) if locale_root else None
        self.refer = {}
        for kind, voc in (("refer_dose", "ask_dose.voc"), ("refer_sick", "ask_sick.voc")):
            path = find_file(d, voc) if d else None
            self.refer[kind] = [_words(p) for p in _read_lines(path)] if path else []

    def heard(self, utterance: str, in_lesson: bool = False) -> Optional[str]:
        kind = super().heard(utterance, in_lesson)      # self-harm and poisoning first, always
        if kind is None and in_lesson:
            text = f" {_words(utterance or '')} "
            for refer, phrases in self.refer.items():
                if any(p and f" {p} " in text for p in phrases):
                    return refer
        return kind

    def response(self, kind: str, renderer, danger: bool = False,
                 grownup: bool = False) -> List[Tuple[str, dict]]:
        if kind in ("refer_dose", "refer_sick"):
            return self.referral(kind, renderer)
        return super().response(kind, renderer, danger, grownup)

    def poison_response(self, renderer) -> List[Tuple[str, dict]]:
        """teacher-core's answer to poisoning, with a number card – and where and
        when the number was checked – on the screen under each number."""
        from .talk import checked_label
        out = super().poison_response(renderer)
        c, r = self.care, renderer
        cards = [(c.get("emergency"), r.pair("care_emergency_name")[1], c.get("emergency_source"),
                  c.get("emergency_checked"))]
        if c.get("poison_number"):
            cards.append((c["poison_number"], c.get("poison", ""), c.get("poison_source"), c.get("poison_checked")))
        for _, snap in out:
            shown = snap.get("current") or ""
            for number, name, source, checked in cards:
                if number and number in shown:
                    snap["drawing"] = {"kind": "number", "number": number, "name": name or "",
                                       "checked_label": checked_label(r, source, checked) if source else None}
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
