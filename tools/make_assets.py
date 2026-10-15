"""
Asset generator for the Shadhiliyya Azkar app.

Defines every home-screen visual element (icons + decorative pieces) as SVG,
then rasterises each to a high-resolution transparent PNG under assets/.

Run:  .venv/Scripts/python.exe tools/make_assets.py
Requires (uv sync --group assets): svglib, reportlab, rlpycairo, pillow
"""
import os
import numpy as np
from PIL import Image as PILImage
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(ROOT, "assets", "icons")
IMAGES = os.path.join(ROOT, "assets", "images")
os.makedirs(ICONS, exist_ok=True)
os.makedirs(IMAGES, exist_ok=True)

# Palette (matches the green/gold reference design)
GOLD = "#D4AA4E"
GOLD_HI = "#EBD489"
GOLD_DK = "#B5862F"

VB = 120  # viewBox units


# ---------- SVG primitives ----------
def circle(cx, cy, r, fill=GOLD):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'


def _circle_path(cx, cy, r):
    return (f"M{cx - r},{cy} a{r},{r} 0 1,0 {2 * r},0 "
            f"a{r},{r} 0 1,0 {-2 * r},0 Z")


def crescent(cx, cy, R, ox, oy, r, fill=GOLD):
    """Filled crescent = big circle minus an offset circle (evenodd)."""
    d = _circle_path(cx, cy, R) + " " + _circle_path(cx + ox, cy + oy, r)
    return f'<path fill-rule="evenodd" d="{d}" fill="{fill}"/>'


def rays(cx, cy, r_in, r_out, n=8, w=5, fill=GOLD):
    import math
    out = [f'<g stroke="{fill}" stroke-width="{w}" stroke-linecap="round">']
    for i in range(n):
        a = (2 * math.pi * i) / n - math.pi / 2
        x1, y1 = cx + r_in * math.cos(a), cy + r_in * math.sin(a)
        x2, y2 = cx + r_out * math.cos(a), cy + r_out * math.sin(a)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    out.append("</g>")
    return "".join(out)


def rrect(x, y, w, h, rx, fill=GOLD):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'


def svg(body, size=120):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="256" height="256" viewBox="0 0 {size} {size}">{body}</svg>')


# ---------- Icon definitions ----------
def icon_morning_evening():
    sun = circle(40, 44, 14, GOLD_HI) + rays(40, 44, 18, 27, n=8, w=5, fill=GOLD_HI)
    moon = crescent(80, 78, 22, 7, -6, 18, GOLD)
    return svg(moon + sun)


def icon_mosque():
    parts = []
    # base platform
    parts.append(rrect(18, 86, 84, 12, 3))
    # left & right minarets
    parts.append(rrect(22, 44, 9, 44, 3))
    parts.append(rrect(89, 44, 9, 44, 3))
    parts.append(circle(26.5, 42, 6))
    parts.append(circle(93.5, 42, 6))
    parts.append(crescent(26.5, 33, 4, 1.5, -1, 3, GOLD_HI))
    parts.append(crescent(93.5, 33, 4, 1.5, -1, 3, GOLD_HI))
    # central dome
    parts.append('<path d="M34,86 V58 A26,26 0 0,1 86,58 V86 Z" fill="' + GOLD + '"/>')
    # dome highlight
    parts.append('<path d="M60,32 A26,26 0 0,1 86,58 H72 A12,12 0 0,0 60,46 Z" fill="' + GOLD_HI + '"/>')
    # finial crescent
    parts.append(crescent(60, 24, 6, 2, -2, 4.5, GOLD_HI))
    # central arched doorway (cut look via darker is not possible on transparent; use highlight arch)
    parts.append('<path d="M52,86 V70 A8,8 0 0,1 68,70 V86 Z" fill="' + GOLD_DK + '"/>')
    return svg("".join(parts))


def icon_quran():
    parts = []
    # crescent above
    parts.append(crescent(60, 22, 11, 4, -3, 9, GOLD_HI))
    # open book: two pages
    parts.append('<path d="M60,46 C46,38 30,38 20,42 V92 C30,88 46,88 60,96 Z" fill="' + GOLD + '"/>')
    parts.append('<path d="M60,46 C74,38 90,38 100,42 V92 C90,88 74,88 60,96 Z" fill="' + GOLD_HI + '"/>')
    # page lines
    parts.append('<g stroke="' + GOLD_DK + '" stroke-width="2.4" stroke-linecap="round">'
                 '<line x1="28" y1="54" x2="50" y2="58"/>'
                 '<line x1="28" y1="64" x2="50" y2="68"/>'
                 '<line x1="28" y1="74" x2="50" y2="78"/>'
                 '<line x1="70" y1="58" x2="92" y2="54"/>'
                 '<line x1="70" y1="68" x2="92" y2="64"/>'
                 '<line x1="70" y1="78" x2="92" y2="74"/></g>')
    return svg("".join(parts))


def icon_dua_hands():
    parts = []
    # two cupped palms meeting in the middle
    left = ('<path d="M58,52 '
            'C50,40 40,36 34,40 C30,43 31,50 35,56 '
            'C28,54 22,56 22,62 C22,70 30,82 44,92 '
            'C52,98 58,98 60,96 V58 Z" fill="' + GOLD + '"/>')
    right = ('<path d="M62,52 '
             'C70,40 80,36 86,40 C90,43 89,50 85,56 '
             'C92,54 98,56 98,62 C98,70 90,82 76,92 '
             'C68,98 62,98 60,96 V58 Z" fill="' + GOLD_HI + '"/>')
    parts.append(left)
    parts.append(right)
    # small radiance above (du'a)
    parts.append(rays(60, 34, 6, 13, n=5, w=3.2, fill=GOLD_HI))
    return svg("".join(parts))


def icon_tasbih():
    import math
    parts = ['<g>']
    # oval ring of beads
    cx, cy, rx, ry, n = 60, 54, 34, 30, 18
    for i in range(n):
        a = 2 * math.pi * i / n
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a)
        parts.append(circle(round(x, 1), round(y, 1), 5.2, GOLD if i % 2 else GOLD_HI))
    parts.append("</g>")
    # leader bead + tassel at bottom
    parts.append(circle(60, 92, 6.5, GOLD_HI))
    parts.append('<path d="M57,98 L63,98 L62,114 L58,114 Z" fill="' + GOLD + '"/>')
    return svg("".join(parts))


def icon_tasbih_green():
    """Thin green prayer-bead loop with a leader bead + tassel (card accent)."""
    GREEN = "#1E6B52"
    parts = [f'<ellipse cx="60" cy="48" rx="33" ry="38" fill="none" '
             f'stroke="{GREEN}" stroke-width="7"/>']
    # leader bead + short tassel hanging at the bottom
    parts.append(f'<circle cx="60" cy="92" r="8" fill="{GREEN}"/>')
    parts.append(f'<path d="M56,99 L64,99 L62,114 L58,114 Z" fill="{GREEN}"/>')
    return svg("".join(parts))


def icon_nav_home():
    parts = []
    parts.append('<path d="M60,24 L100,58 H88 V96 H72 V72 H48 V96 H32 V58 H20 Z" fill="' + GOLD + '"/>')
    parts.append(crescent(60, 50, 8, 3, -2, 6.5, GOLD_HI))
    return svg("".join(parts))


def icon_nav_wird():
    # bookmark / ribbon
    parts = ['<path d="M34,18 H86 V104 L60,84 L34,104 Z" fill="' + GOLD + '"/>']
    parts.append(crescent(60, 50, 13, 4, -3, 11, GOLD_HI))
    return svg("".join(parts))


def icon_nav_search():
    parts = ['<circle cx="52" cy="52" r="26" fill="none" stroke="' + GOLD +
             '" stroke-width="9"/>']
    parts.append('<line x1="72" y1="72" x2="98" y2="98" stroke="' + GOLD +
                 '" stroke-width="11" stroke-linecap="round"/>')
    return svg("".join(parts))


def icon_nav_more():
    return svg(circle(30, 60, 9) + circle(60, 60, 9) + circle(90, 60, 9))


# ---------- Decorative pieces ----------
def deco_crescent_star():
    parts = [crescent(58, 60, 40, 14, -10, 33, GOLD)]
    # 5-point star
    import math
    cx, cy, R, r = 92, 50, 16, 7
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append(f"{cx + rad * math.cos(ang):.1f},{cy + rad * math.sin(ang):.1f}")
    parts.append(f'<polygon points="{" ".join(pts)}" fill="{GOLD_HI}"/>')
    return svg("".join(parts))


def deco_mandala():
    """Concentric geometric gold mandala for the top corners (faint ornament)."""
    import math
    cx = cy = 100
    p = [f'<g fill="none" stroke="{GOLD}" stroke-width="2">']
    p.append('<circle cx="100" cy="100" r="95"/>')
    p.append('<circle cx="100" cy="100" r="80"/>')
    p.append('<circle cx="100" cy="100" r="42"/>')
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        p.append('<circle cx="%.1f" cy="%.1f" r="11"/>' % (cx + 61 * math.cos(a),
                                                           cy + 61 * math.sin(a)))
        p.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (
            cx + 42 * math.cos(a), cy + 42 * math.sin(a),
            cx + 80 * math.cos(a), cy + 80 * math.sin(a)))
    p.append('</g>')
    # central 8-point star (two overlaid squares)
    for rot in (0, 45):
        pts = []
        for k in range(4):
            a = math.radians(rot + k * 90)
            pts.append('%.1f,%.1f' % (cx + 30 * math.cos(a), cy + 30 * math.sin(a)))
        p.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{GOLD}" '
                 f'stroke-width="2"/>')
    return svg("".join(p), size=200)


def deco_pattern_tile():
    """A simple seamless 8-point star lattice, thin gold lines, low opacity."""
    import math
    S = 120
    body = [f'<g stroke="{GOLD}" stroke-width="1.4" fill="none" opacity="0.5">']
    step = 40
    for gx in range(0, S + 1, step):
        for gy in range(0, S + 1, step):
            # 8-point star = two overlaid squares rotated 45deg
            for rot in (0, 45):
                pts = []
                for k in range(4):
                    a = math.radians(rot + k * 90)
                    pts.append(f"{gx + 16 * math.cos(a):.1f},{gy + 16 * math.sin(a):.1f}")
                body.append(f'<polygon points="{" ".join(pts)}"/>')
    body.append("</g>")
    return svg("".join(body), size=S)


# ---------- Render ----------
def render(name, svg_str, folder):
    """Rasterise with true alpha via the two-background recovery trick.

    renderPM cannot emit alpha, so we render the same drawing on a white and a
    black background, then solve  pixel = a*color + (1-a)*bg  for both a and the
    un-premultiplied color. This yields clean anti-aliased transparency.
    """
    path_svg = os.path.join(folder, name + ".svg")
    path_png = os.path.join(folder, name + ".png")
    with open(path_svg, "w", encoding="utf-8") as f:
        f.write(svg_str)
    drawing = svg2rlg(path_svg)

    img_w = renderPM.drawToPIL(drawing, bg=0xFFFFFF).convert("RGB")
    img_b = renderPM.drawToPIL(drawing, bg=0x000000).convert("RGB")
    w = np.asarray(img_w, dtype=np.float64)
    b = np.asarray(img_b, dtype=np.float64)

    # (1-a)*255 == w - b  (constant across channels) -> a = 1 - (w-b)/255
    alpha = 255.0 - (w - b).mean(axis=2)
    alpha = np.clip(alpha, 0, 255)
    a_norm = np.clip(alpha / 255.0, 1e-6, 1.0)[..., None]
    color = np.clip(b / a_norm, 0, 255)  # un-premultiply (b == a*color)

    rgba = np.dstack([color, alpha]).astype(np.uint8)
    PILImage.fromarray(rgba, "RGBA").save(path_png)
    os.remove(path_svg)
    print("  wrote", os.path.relpath(path_png, ROOT))


ICON_SET = {
    "ic_morning_evening": icon_morning_evening,
    "ic_mosque": icon_mosque,
    "ic_quran": icon_quran,
    "ic_dua_hands": icon_dua_hands,
    "ic_tasbih": icon_tasbih,
    "ic_tasbih_green": icon_tasbih_green,
    "ic_nav_home": icon_nav_home,
    "ic_nav_wird": icon_nav_wird,
    "ic_nav_search": icon_nav_search,
    "ic_nav_more": icon_nav_more,
}
IMAGE_SET = {
    "crescent_star": deco_crescent_star,
    "pattern_tile": deco_pattern_tile,
    "mandala": deco_mandala,
}

if __name__ == "__main__":
    print("Icons:")
    for n, fn in ICON_SET.items():
        render(n, fn(), ICONS)
    print("Images:")
    for n, fn in IMAGE_SET.items():
        render(n, fn(), IMAGES)
    print("Done.")
