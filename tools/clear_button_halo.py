"""Remove the light 'plate'/halo around the designed grid-button PNGs.

The source art places the green card + gold flaps on a light rounded-rectangle
plate. A plain corner flood-fill (process_button_images.py) only clears the
true-white *outside* that plate; the plate itself is sealed behind a thin dark
outline, so it survives and reads as a white halo on the app's cream background.

This pass removes the plate too, robustly:
  1. Flood-fill from the corners AND from auto-detected light pixels in the
     border band (seeds *inside* the plate, which the corners can't reach).
  2. Dilate the resulting mask into adjacent light/fringe pixels (constrained to
     low-saturation, bright pixels) so the thin anti-aliased halo ring is eaten,
     while saturated green/gold and the green-enclosed text/emblem are kept.

Idempotent. Run: .venv/Scripts/python.exe tools/clear_button_halo.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [
    "assets/icons/azkar.png",
    "assets/icons/awrad.png",
    "assets/icons/adeya.png",
    "assets/icons/pray_times.png",
    "assets/icons/moaqibat_salah.png",
    "assets/icons/ahzab.png",
]
SENT = (255, 0, 255)   # sentinel colour absent from the artwork
BAND = 0.16            # border fraction to search for plate seeds
FILL_THRESH = 58       # flood tolerance vs the white seed
DILATE_STEPS = 3       # fringe-eroding passes


def clear_halo(rel):
    path = os.path.join(ROOT, rel)
    im = Image.open(path).convert("RGB")
    w, h = im.size
    arr = np.asarray(im).astype(int)
    mx, mn = arr.max(2), arr.min(2)
    sat, bright = mx - mn, mx
    light_core = (bright > 195) & (sat < 28)    # plate body (seed candidates)
    light_relax = (bright > 165) & (sat < 55)   # plate + fringe (dilation limit)

    work = im.copy()
    seeds = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
             (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]
    ys, xs = np.where(light_core)
    inband = (xs < w * BAND) | (xs > w * (1 - BAND)) | \
             (ys < h * BAND) | (ys > h * (1 - BAND))
    pts = list(zip(xs[inband], ys[inband]))
    step = max(1, len(pts) // 120) if len(pts) else 1
    seeds += [(int(x), int(y)) for x, y in pts[::step]]
    for s in seeds:
        try:
            ImageDraw.floodfill(work, s, SENT, thresh=FILL_THRESH)
        except Exception:
            pass

    m = np.asarray(work)
    mask = (m[:, :, 0] == 255) & (m[:, :, 1] == 0) & (m[:, :, 2] == 255)
    mimg = Image.fromarray((mask * 255).astype("uint8"))
    for _ in range(DILATE_STEPS):
        grown = np.asarray(mimg.filter(ImageFilter.MaxFilter(3))) > 0
        mask = mask | (grown & light_relax)
        mimg = Image.fromarray((mask * 255).astype("uint8"))

    rgba = np.dstack([np.asarray(im), np.full((h, w), 255, np.uint8)]).copy()
    rgba[mask] = [255, 255, 255, 0]
    Image.fromarray(rgba, "RGBA").save(path)
    print(f"  {rel:34} -> cleared {100.0 * mask.sum() / (w * h):4.1f}% to transparent")


if __name__ == "__main__":
    for t in TARGETS:
        clear_halo(t)
    print("Done.")
