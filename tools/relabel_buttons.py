"""Re-render the baked-in Arabic label on each home grid-button PNG using the
app's Amiri font, so every button's text matches (the source art used mixed
fonts).

For each button: (1) locate the gold label band in the bottom ~30% of the card,
(2) cover the old text by refilling that band with the card's green — per row,
horizontally interpolating between the green margins just inside the gold frame
(captures the card's left→right + top→bottom gradient), then (3) draw the label
shaped (arabic_reshaper + bidi) in Amiri-Regular, in the sampled gold, centred.

Preview first:  RELABEL_PREVIEW=1 .venv/Scripts/python.exe tools/relabel_buttons.py
Commit in place: .venv/Scripts/python.exe tools/relabel_buttons.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'Amiri-Regular.ttf')
PREVIEW = os.environ.get('RELABEL_PREVIEW') == '1'
ONLY = os.environ.get('RELABEL_ONLY')  # process just this one image when set

LABELS = {
    'azkar': 'الأذكار',
    'awrad': 'الأوراد',
    'adeya': 'أدعية مختارة',
    'pray_times': 'أوقات الصلاة',
    'moaqibat_salah': 'معقبات الصلاة',
    'ahzab': 'الأحزاب',
}


def _is_green(px):
    r, g, b, a = px
    return a > 180 and g >= r - 6 and g >= b - 2


def relabel(name, text):
    path = os.path.join(ROOT, 'assets', 'icons', f'{name}.png')
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    R, G, B, A = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]

    gold = (A > 180) & (R > 140) & (G > 100) & (B < 130) & (R > B + 40) & (G > B + 20)
    # label band = bottom-most gold cluster (emblems sit higher up)
    cx0, cx1 = int(W * 0.15), int(W * 0.85)
    y_lo = int(H * 0.70)
    band_rows = np.where(gold[y_lo:, cx0:cx1].sum(1) > 3)[0]
    y0, y1 = band_rows.min() + y_lo, band_rows.max() + y_lo
    cols = np.where(gold[y0:y1 + 1, :].sum(0) > 2)[0]
    xL, xR = int(cols.min()), int(cols.max())

    # gold colour for the new text = mean of the brightest ~third of the old
    # glyph pixels, so the redrawn text keeps the original's vivid gold.
    gp = a[gold & (np.arange(H)[:, None] >= y0) & (np.arange(H)[:, None] <= y1)]
    thresh = np.percentile(gp[:, :3].sum(1), 66)
    bright = gp[gp[:, :3].sum(1) >= thresh]
    gold_rgb = tuple(int(v) for v in bright[:, :3].mean(0))

    out = np.asarray(im).copy()
    pad = 6
    by0, by1 = max(0, y0 - pad), min(H - 1, y1 + pad)
    card_min, card_max = None, None
    for y in range(by0, by1 + 1):
        row = a[y]
        inside = np.where(row[:, 3] > 180)[0]
        if len(inside) < 20:
            continue
        xmin, xmax = inside.min() + 8, inside.max() - 8
        if xmax - xmin < 20:
            continue
        # green anchor colours just inside the frame on each side
        left = _green_patch(a, y, xmin, xmin + 22)
        right = _green_patch(a, y, xmax - 22, xmax)
        if left is None or right is None:
            continue
        xs = np.arange(xmin, xmax)
        t = (xs - xmin) / max(1, (xmax - xmin - 1))
        fill = (left[None, :] * (1 - t[:, None]) + right[None, :] * t[:, None])
        out[y, xmin:xmax, :3] = fill.astype(np.uint8)
        out[y, xmin:xmax, 3] = 255
        card_min = xmin if card_min is None else min(card_min, xmin)
        card_max = xmax if card_max is None else max(card_max, xmax)

    # Faithful in-place swap: match the ORIGINAL label's box (centre + size).
    img = Image.fromarray(out, 'RGBA')
    _draw_label(img, text, (xL + xR) // 2, (y0 + y1) // 2,
                target_w=(xR - xL), target_h=(y1 - y0), color=gold_rgb)

    if PREVIEW:
        os.makedirs(os.path.join(ROOT, 'tools', '_relabel'), exist_ok=True)
        img.save(os.path.join(ROOT, 'tools', '_relabel', f'{name}.png'))
    else:
        img.save(path)
    print(f'  {name:16} band y={y0}-{y1} gold={gold_rgb}')


def _green_patch(a, y, x0, x1):
    px = a[y, x0:x1]
    mask = (px[:, 3] > 180) & (px[:, 1] >= px[:, 0] - 6) & (px[:, 1] >= px[:, 2] - 2)
    if mask.sum() < 3:
        return None
    return px[mask][:, :3].mean(0)


def _draw_label(img, text, cx, cy, target_w, target_h, color):
    shaped = get_display(arabic_reshaper.reshape(text))
    draw = ImageDraw.Draw(img)
    size = target_h
    for _ in range(24):
        font = ImageFont.truetype(FONT, size)
        l, t, r, b = draw.textbbox((0, 0), shaped, font=font)
        w, h = r - l, b - t
        if w <= target_w and h <= target_h:
            break
        size = int(size * min(target_w / max(1, w), target_h / max(1, h)) * 0.97)
        if size < 8:
            break
    font = ImageFont.truetype(FONT, size)
    draw.text((cx, cy), shaped, font=font, fill=color + (255,), anchor='mm')


if __name__ == '__main__':
    targets = {ONLY: LABELS[ONLY]} if ONLY else LABELS
    for n, t in targets.items():
        relabel(n, t)
    print('Preview.' if PREVIEW else 'Done (in place).')
