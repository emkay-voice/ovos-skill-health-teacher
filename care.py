"""Where to call about health: the country's own doctor, out-of-hours line,
emergency number and poison line (care.json).

The country – and in Denmark the region, because each region has its own
out-of-hours line – comes from the location in mycroft.conf, never from the
language. Every number has the page it was checked against and the date, and
both are written on the screen when the number is said.

OpenVoiceOS' default location is Lawrence, Kansas. On a device nobody has set
a location on, that would give a Danish child an American emergency number,
so that location counts as unknown here (as in the rights teacher): then
"your doctor" with no number, and teacher-core's default emergency number.
"""
import json
from os.path import dirname, join
from typing import Optional

from ovos_teacher_core.safety import DEFAULT_EMERGENCY, country_of

with open(join(dirname(__file__), "care.json"), encoding="utf-8") as _f:
    CARE = json.load(_f)


def is_ovos_default(location: Optional[dict]) -> bool:
    try:
        city = location["city"]
        return city["name"] == "Lawrence" and city["state"]["code"] == "KS"
    except (KeyError, TypeError):
        return False


def where(location: Optional[dict]):
    """("DK", "84") from the location – (None, None) when there is none, or
    when it is OpenVoiceOS' default that nobody chose."""
    if is_ovos_default(location):
        return None, None
    country = country_of(location)
    try:
        region = str(location["city"]["state"]["code"])
    except (KeyError, TypeError):
        region = None
    return country, region


def lines(country: Optional[str], region: Optional[str] = None) -> dict:
    """The fields the care dialogs are filled with.

    Always ``emergency`` (with ``emergency_source`` / ``emergency_checked`` when
    the country is known). ``after_hours`` / ``after_hours_number`` when the
    country (or Danish region) has one line to call; ``after_hours_find`` when
    there is a line but we don't know which (a Danish device with no region):
    "the number is on sundhed.dk". ``poison`` / ``poison_number`` when the
    country has one national poison line."""
    entry = CARE["countries"].get((country or "").upper())
    if not entry:
        return {"emergency": DEFAULT_EMERGENCY, "known": False}
    out = {"known": True, "country": country.upper(),
           "emergency": entry["emergency"]["number"],
           "emergency_source": entry["emergency"]["source"],
           "emergency_checked": entry["emergency"]["checked"]}
    after = entry.get("after_hours")
    if after and "by_region" in after:
        line = after["by_region"].get(region or "")
        if line:
            after = line
        else:
            out["after_hours"] = after["name"]
            out["after_hours_find"] = after.get("find")
            after = None
    if after:
        out["after_hours"] = after["name"]
        if after.get("number"):
            out.update(after_hours_number=after["number"], after_hours_source=after["source"],
                       after_hours_checked=after["checked"])
    poison = entry.get("poison")
    if poison:
        out.update(poison=poison["name"], poison_number=poison["number"],
                   poison_source=poison["source"], poison_checked=poison["checked"])
    return out
