"""Make the outer white background of the user-supplied button/card PNGs
transparent, so they sit cleanly on the app background.

Uses a flood fill from the image borders, so only the *outer* connected white
region is removed - interior light/gold/cream details are preserved. Idempotent
(re-running on an already-processed file is harmless).

Run: .venv/Scripts/python.exe tools/process_button_images.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [
    "assets/images/daily_wird.png",
    "assets/icons/azkar.png",
    "assets/icons/awrad.png",
    "assets/icons/adeya.png",
    "assets/icons/pray_times.png",
    "assets/icons/moaqibat_salah.png",
    "assets/icons/ahzab.png",
]
SENT = (255, 0, 255)  # sentinel colour absent from the artwork


def make_white_transparent(rel, thresh=24):
    path = os.path.join(ROOT, rel)
    im = Image.open(path).convert("RGB")
    w, h = im.size
    work = im.copy()
    seeds = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
             (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]
    for s in seeds:
        ImageDraw.floodfill(work, s, SENT, thresh=thresh)
    marked = np.asarray(work)
    mask = (marked[:, :, 0] == 255) & (marked[:, :, 1] == 0) & (marked[:, :, 2] == 255)
    rgba = np.dstack([np.asarray(im), np.full((h, w), 255, np.uint8)]).copy()
    rgba[mask] = [255, 255, 255, 0]
    Image.fromarray(rgba, "RGBA").save(path)
    pct = 100.0 * mask.sum() / (w * h)
    print(f"  {rel:34} -> transparent {pct:4.1f}% of pixels")


if __name__ == "__main__":
    for t in TARGETS:
        make_white_transparent(t)
    print("Done.")
