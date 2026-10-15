"""
Generates the Android launcher icon: assets/icon_android.png.

flet-cli feeds icon_android.png to flutter_launcher_icons as *both* the
legacy launcher image and the adaptive-icon foreground; the adaptive
background is the flat colour in pyproject's
[tool.flet.android].adaptive_icon_background. So the PNG is a transparent
foreground whose artwork stays inside the adaptive-icon safe zone (the
central 66/108 of the canvas) — launchers crop anything outside it.

Run:  .venv/Scripts/python.exe tools/make_app_icon.py
Requires (uv sync --group assets): svglib, reportlab, rlpycairo, pillow, numpy
"""
import math
import os

from make_assets import GOLD, GOLD_HI, ROOT, render

GREEN = "#123817"  # matches [tool.flet.android].adaptive_icon_background
SIZE = 1024
C = SIZE / 2
SAFE_R = SIZE * 33 / 108  # radius of the adaptive-icon safe zone


def _star8(r, rot=0.0):
    """8-point star (Rub el Hizb) = two squares with circumradius r."""
    polys = []
    for base in (0, 45):
        pts = []
        for k in range(4):
            a = math.radians(rot + base + k * 90)
            pts.append(f"{C + r * math.cos(a):.1f},{C + r * math.sin(a):.1f}")
        polys.append(pts)
    return polys


def app_icon():
    R = SAFE_R * 0.98
    parts = []
    # gold star body
    for pts in _star8(R, rot=22.5):
        parts.append(f'<polygon points="{" ".join(pts)}" fill="{GOLD}"/>')
    # green medallion with a thin gold ring
    parts.append(f'<circle cx="{C}" cy="{C}" r="{R * 0.70:.1f}" fill="{GREEN}"/>')
    parts.append(f'<circle cx="{C}" cy="{C}" r="{R * 0.62:.1f}" fill="none" '
                 f'stroke="{GOLD_HI}" stroke-width="{R * 0.025:.1f}"/>')
    # crescent (gold disc overpainted by an offset green disc) + small star
    cr = R * 0.42
    parts.append(f'<circle cx="{C - R * 0.06:.1f}" cy="{C}" r="{cr:.1f}" '
                 f'fill="{GOLD_HI}"/>')
    parts.append(f'<circle cx="{C + R * 0.08:.1f}" cy="{C - R * 0.06:.1f}" '
                 f'r="{cr * 0.86:.1f}" fill="{GREEN}"/>')
    sx, sy, so, si = C + R * 0.14, C - R * 0.06, R * 0.13, R * 0.055
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = so if i % 2 == 0 else si
        pts.append(f"{sx + rad * math.cos(a):.1f},{sy + rad * math.sin(a):.1f}")
    parts.append(f'<polygon points="{" ".join(pts)}" fill="{GOLD_HI}"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" '
            f'height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">{"".join(parts)}</svg>')


if __name__ == "__main__":
    render("icon_android", app_icon(), os.path.join(ROOT, "assets"))
