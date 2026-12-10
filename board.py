"""The health teacher's screen: teacher-core's board, plus two calm pictures.

* **The hands** – while the hand washing buddy runs: two friendly hands, the
  place being washed now lit up (palms, backs, between the fingers, thumbs,
  fingertips and nails, wrists), soap bubbles, and a ring that counts down the
  seconds of rubbing that are left. The song line is written under it.
* **The number** – when a number to call is said: who to call, the number
  big, and small under it where the number was checked and when.

No photos of illnesses or wounds, ever. Everything else is teacher-core's
board: the line being said, written, with its source small under it.
"""
import math
from html import escape
from textwrap import wrap

from ovos_teacher_core import board as core

FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
SKIN = "#ffffff"
GLOW = "#22a7f0"
WATER = "#7fd3ff"
SOAP = "#ffffff"
GREEN, YELLOW, RED, PURPLE = "#4cd28a", "#f5c518", "#ef5b5b", "#b07cf0"

#: the steps of a hand wash, in order, and the place on the hands each one washes
STEPS = ("wet", "soap", "palms", "backs", "between", "thumbs", "nails", "wrists", "rinse", "dry")


def _frame(width, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
            f'<rect width="{width}" height="{height}" fill="{core.BACKGROUND}"/>',
            f'<rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="28" fill="{core.CARD}" '
            f'stroke="{core.LINE}" stroke-width="3"/>']


def _current(board, width, height, size=30):
    """The line being said, at the bottom, wrapped to two lines at most."""
    text = board.get("current") or ""
    rows = wrap(text, 56)[:2]
    y = height - 52 - 40 * (len(rows) - 1)
    return [f'<text x="{width / 2}" y="{y + 40 * i}" {FONT} font-size="{size}" font-weight="bold" '
            f'fill="{core.ACCENT}" text-anchor="middle">{escape(r)}</text>' for i, r in enumerate(rows)]


# ---- the hands ----------------------------------------------------------------

#: one hand (the right one, palm towards you) in a 300 x 380 box: (x, y, width, height) of each finger
FINGERS = ((70, 40, 44, 150), (122, 14, 44, 176), (174, 24, 44, 166), (226, 60, 40, 130))
PALM = (66, 150, 204, 160)          # x, y, width, height
WRIST = (104, 300, 128, 70)
THUMB = "M 70 250 C 30 238 10 200 22 176 C 32 156 56 162 70 186 Z"


def _hand(lit: str, back: bool) -> str:
    """One hand, the place ``lit`` glowing. ``back``: nails drawn, the back of the hand."""
    glow = f'fill="{GLOW}" fill-opacity="0.55"'
    out = []
    x, y, w, h = WRIST
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="{SKIN}"/>')
    x, y, w, h = PALM
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="70" fill="{SKIN}"/>')
    out.append(f'<path d="{THUMB}" fill="{SKIN}"/>')
    for fx, fy, fw, fh in FINGERS:
        out.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{fw / 2}" fill="{SKIN}"/>')
    # the place being washed now
    if lit == "palms":
        out.append(f'<ellipse cx="168" cy="235" rx="82" ry="58" {glow}/>')
    elif lit == "backs":
        out.append(f'<rect x="{PALM[0]}" y="{PALM[1]}" width="{PALM[2]}" height="{PALM[3]}" rx="70" {glow}/>')
        out += [f'<rect x="{fx}" y="{fy + fh * 0.3:.0f}" width="{fw}" height="{fh * 0.7:.0f}" rx="{fw / 2}" {glow}/>'
                for fx, fy, fw, fh in FINGERS]
    elif lit == "between":
        out += [f'<ellipse cx="{cx}" cy="{cy}" rx="11" ry="34" {glow}/>'
                for cx, cy in ((118, 160), (170, 154), (222, 164))]
    elif lit == "thumbs":
        out.append(f'<path d="{THUMB}" {glow}/>')
    elif lit == "nails":
        out += [f'<circle cx="{fx + fw / 2}" cy="{fy + 22}" r="22" {glow}/>' for fx, fy, fw, fh in FINGERS]
        out.append(f'<circle cx="30" cy="186" r="20" {glow}/>')
    elif lit == "wrists":
        out.append(f'<rect x="{WRIST[0] - 6}" y="{WRIST[1] + 6}" width="{WRIST[2] + 12}" height="44" rx="22" {glow}/>')
    if back or lit == "nails":
        # nails on the fingertips: the back of the hand, or the nails being washed
        out += [f'<rect x="{fx + 9}" y="{fy + 8}" width="{fw - 18}" height="26" rx="10" fill="{core.LINE}"/>'
                for fx, fy, fw, fh in FINGERS]
    return "".join(out)


def _bubbles(seed: int, x0: float, x1: float, y0: float, y1: float, n: int = 9) -> str:
    """A few soap bubbles, always the same for the same step."""
    out = []
    for i in range(n):
        a = (seed * 7 + i * 37) % 100 / 100
        b = (seed * 13 + i * 61) % 100 / 100
        r = 8 + (seed + i * 5) % 14
        out.append(f'<circle cx="{x0 + a * (x1 - x0):.0f}" cy="{y0 + b * (y1 - y0):.0f}" r="{r}" fill="none" '
                   f'stroke="{SOAP}" stroke-opacity="0.8" stroke-width="3"/>')
    return "".join(out)


def _drops(seed: int, x0: float, x1: float, y0: float, y1: float, n: int = 10) -> str:
    out = []
    for i in range(n):
        a = (seed * 11 + i * 29) % 100 / 100
        b = (seed * 3 + i * 47) % 100 / 100
        x, y = x0 + a * (x1 - x0), y0 + b * (y1 - y0)
        out.append(f'<path d="M{x:.0f} {y - 14:.0f} C{x + 9:.0f} {y:.0f} {x + 9:.0f} {y + 8:.0f} {x:.0f} {y + 8:.0f} '
                   f'C{x - 9:.0f} {y + 8:.0f} {x - 9:.0f} {y:.0f} {x:.0f} {y - 14:.0f} Z" fill="{WATER}"/>')
    return "".join(out)


def _ring(cx, cy, r, left, total) -> str:
    """The seconds of rubbing left, in a ring that empties as they go."""
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{core.LINE}" stroke-width="16"/>']
    share = max(0.0, min(1.0, left / total)) if total else 0.0
    if share >= 0.999:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GREEN}" stroke-width="16"/>')
    elif share > 0:
        a = 2 * math.pi * share
        x, y = cx + r * math.sin(a), cy - r * math.cos(a)
        big = 1 if share > 0.5 else 0
        out.append(f'<path d="M{cx} {cy - r} A{r} {r} 0 {big} 1 {x:.1f} {y:.1f}" fill="none" stroke="{GREEN}" '
                   f'stroke-width="16" stroke-linecap="round"/>')
    out.append(f'<text x="{cx}" y="{cy + 26}" {FONT} font-size="76" font-weight="bold" fill="{core.TEXT}" '
               f'text-anchor="middle">{int(math.ceil(left))}</text>')
    return "".join(out)


def wash(board: dict, width: int = 960, height: int = 600) -> str:
    d = board.get("drawing") or {}
    step = d.get("step", "wet")
    seed = STEPS.index(step) if step in STEPS else 0
    out = _frame(width, height)
    out.append(f'<text x="48" y="78" {FONT} font-size="40" font-weight="bold" fill="{core.TEXT}">'
               f'{escape(board.get("title") or "")}</text>')
    # the steps along the top, the one now lit
    for i, s in enumerate(STEPS):
        x = 48 + i * 30
        done, now = i < seed, i == seed
        colour = GREEN if done else (core.ACCENT if now else core.LINE)
        out.append(f'<circle cx="{x + 8}" cy="104" r="{9 if now else 6}" fill="{colour}"/>')
    # two hands: the left one is the right one mirrored
    lit = step if step in ("palms", "backs", "between", "thumbs", "nails", "wrists") else ""
    back = step == "backs"
    hand = _hand(lit, back)
    out.append(f'<g transform="translate(90 130) scale(1.05)">{hand}</g>')
    out.append(f'<g transform="translate(670 130) scale(-1.05 1.05)">{hand}</g>')
    if step in ("soap", "palms", "backs", "between", "thumbs", "nails", "wrists"):
        out.append(_bubbles(seed, 120, 640, 140, 470))
    if step in ("wet", "rinse"):
        out.append(_drops(seed, 120, 640, 130, 470))
    if step == "dry":
        out.append(f'<rect x="160" y="400" width="440" height="80" rx="18" fill="{PURPLE}"/>'
                   f'<path d="M180 426 H580 M180 454 H580" stroke="#fff" stroke-opacity="0.5" stroke-width="6"/>')
    left, total = d.get("left"), d.get("total")
    if left is not None and total:
        out.append(_ring(800, 270, 92, left, total))
        out.append(f'<text x="800" y="400" {FONT} font-size="24" fill="{core.DIM}" text-anchor="middle">'
                   f'{escape(d.get("left_label") or "")}</text>')
    elif step == "dry":
        out.append(f'<circle cx="800" cy="270" r="92" fill="{GREEN}"/>'
                   f'<path d="M756 272 L788 304 L846 238" stroke="#fff" stroke-width="18" fill="none" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
    out += _current(board, width, height)
    out.append("</svg>")
    return "".join(out)


# ---- the number to call -----------------------------------------------------------

def number(board: dict, width: int = 960, height: int = 600) -> str:
    d = board.get("drawing") or {}
    out = _frame(width, height)
    if board.get("title"):
        out.append(f'<text x="{width / 2}" y="92" {FONT} font-size="40" font-weight="bold" fill="{core.TEXT}" '
                   f'text-anchor="middle">{escape(board["title"])}</text>')
    out.append(f'<text x="{width / 2}" y="190" {FONT} font-size="44" fill="{core.DIM}" text-anchor="middle">'
               f'{escape(str(d.get("name", "")))}</text>')
    out.append(f'<text x="{width / 2}" y="330" {FONT} font-size="120" font-weight="bold" fill="{core.TEXT}" '
               f'text-anchor="middle">{escape(str(d.get("number", "")))}</text>')
    if d.get("checked_label"):
        out.append(f'<text x="{width / 2}" y="390" {FONT} font-size="22" font-style="italic" fill="{core.DIM}" '
                   f'text-anchor="middle">{escape(d["checked_label"])}</text>')
    out += _current(board, width, height)
    out.append("</svg>")
    return "".join(out)


def svg(board: dict, width: int = 960, height: int = 600) -> str:
    kind = (board.get("drawing") or {}).get("kind")
    if kind == "wash":
        return wash(board, width, height)
    if kind == "number":
        return number(board, width, height)
    return core.svg(board, width, height)
