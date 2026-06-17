"""Generate a soft drop-shadow texture for the home grid buttons.

A black rounded-rectangle blob with a real Gaussian blur and transparent margins,
so it can be stretched behind each button (offset slightly down) to read as a
soft, directional shadow. Alpha-based, so it works on any background.

Run: .venv/Scripts/python.exe tools/make_card_shadow.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "card_shadow.png")

W, H = 360, 230          # ~button aspect (0.64)
MARGIN = 46              # transparent room for the blur to spread into
RADIUS = 40
BLUR = 26
ALPHA = 150              # peak shadow opacity


def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([MARGIN, MARGIN, W - MARGIN, H - MARGIN],
                        radius=RADIUS, fill=(0, 0, 0, ALPHA))
    img = img.filter(ImageFilter.GaussianBlur(BLUR))
    img.save(OUT)
    print(f"wrote {OUT} ({W}x{H}, blur {BLUR})")


if __name__ == "__main__":
    main()
