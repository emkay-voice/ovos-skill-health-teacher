"""Where every text comes from (sources.json).

Each text the teacher says about health names the official sources it builds
on – sundhed.dk, Sundhedsstyrelsen (the Danish Health Authority) and Statens
Serum Institut – with the date the source was last read through. While a
sentence is said, its source is written small under it on the screen, and
the sources are said once at the end of a talk (teacher-core's Talk).

A text with no source is a "frame": it says nothing about health ("would you
like to practise?"). A test checks that every text is one or the other.

The sources are Danish. A country's own sources come with its language when
the texts in that language are reviewed (see README).
"""
import json
from os.path import dirname, join
from typing import Dict, List, Optional

FILE = join(dirname(__file__), "sources.json")


class Sources:
    def __init__(self, path: str = FILE):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.sources: Dict[str, dict] = data["sources"]
        self.texts: Dict[str, List[str]] = data["texts"]
        self.frames = set(data.get("frames", []))

    def of(self, key: str) -> List[str]:
        """The source ids of the text ``key`` ("talk_hands_3")."""
        return list(self.texts.get(key, []))

    def name(self, sid: str, lang: str) -> str:
        """Short, as said and written under a sentence: "Sundhedsstyrelsen"."""
        names = self.sources[sid]["name"]
        return names.get(lang) or names.get("en-US") or names["da-DK"]

    def cite(self, sid: str, lang: str) -> dict:
        """The whole source, for a screen or a page that can show it."""
        s = self.sources[sid]
        return {"name": self.name(sid, lang), "title": s["title"], "url": s["url"], "checked": s["checked"]}

    def for_talk(self, lang: str):
        """teacher-core's Talk wants ``sources(key) -> [cite, …]`` (or None)."""
        def get(key: str) -> Optional[List[dict]]:
            ids = self.of(key)
            return [self.cite(sid, lang) for sid in ids] or None
        return get
