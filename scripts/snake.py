"""Generates a local contribution-snake SVG from data/github.json.

GitHub only renders repo SVGs through <img>, so the snake is a self-contained
SVG: a contribution grid plus a green snake that slithers across it via SMIL.
"""
import json
from pathlib import Path

from svgkit import Svg

ROOT = Path(__file__).resolve().parent.parent

LEVELS = ("#161b22", "#0e4429", "#006d32", "#26a641", "#39d353")


def _level(v):
    if v <= 0:
        return 0
    if v <= 2:
        return 1
    if v <= 5:
        return 2
    if v <= 9:
        return 3
    return 4


def snake():
    data = json.loads((ROOT / "data" / "github.json").read_text())
    weeks = data["weeks"]
    n = len(weeks)
    cell, gap = 11, 3
    pitch = cell + gap
    m = 14
    W = m * 2 + n * pitch - gap
    H = m * 2 + 7 * pitch - gap
    s = Svg(W, H, "A snake eating my contribution graph.")
    s.style("@media (prefers-reduced-motion:reduce){.smil{display:none}}")
    # card surface
    s.rect(0, 0, W, H, 12, fill="#0d1117")
    # contribution cells
    for col, wk in enumerate(weeks):
        for d, v in enumerate(wk["days"]):
            s.rect(m + col * pitch, m + d * pitch, cell, cell, 2, fill=LEVELS[_level(v)])
    # serpentine path through the cell centres
    pts = []
    for col in range(n):
        days = range(7) if col % 2 == 0 else range(6, -1, -1)
        for d in days:
            pts.append((m + col * pitch + cell / 2, m + d * pitch + cell / 2))
    parts = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    px, py = pts[0]
    for x, y in pts[1:]:
        parts.append(f"l{x - px:.1f} {y - py:.1f}")
        px, py = x, y
    path = "".join(parts)
    dur = 26
    step = 0.1  # seconds between body segments
    segs = 22
    # body: trailing circles placed behind the head using wrapped negative begins
    for i in range(segs, 0, -1):
        r = 5.2 - (segs - i) * 0.07
        col = "#2ea043" if i % 2 else "#26a641"
        begin = -(dur - i * step)
        s.add(f'<circle class="smil" r="{max(r, 3.4):.2f}" fill="{col}" fill-opacity="{1 - i * 0.02:.2f}">'
              f'<animateMotion dur="{dur}s" repeatCount="indefinite" begin="{begin:.3f}s" path="{path}"/></circle>')
    # head
    s.add(f'<circle class="smil" r="6.2" fill="#39d353">'
          f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></circle>')
    return s
