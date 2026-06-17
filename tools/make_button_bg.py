"""Generate a 9-patch-friendly button background: solid green fill with a gold
accent frame. Designed for Kivy's BorderImage `border` insets so the gold edge
never stretches/warps when the button resizes.

The corner insets (~BORDER px) contain the rounded gold frame; the center is a
flat tileable green so BorderImage can stretch it freely.

Run: .venv/Scripts/python.exe tools/make_button_bg.py
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "btn_green_gold.png")

SIZE = 120          # px square
RADIUS = 22         # corner radius of the frame
GOLD = (203, 161, 53, 255)        # #CBA135 accent frame
GOLD_HI = (235, 212, 137, 255)    # inner highlight line
GREEN = (16, 70, 45, 255)         # #10462D solid fill
GREEN_HI = (22, 92, 60, 255)      # subtle inner gradient top


def rounded(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


def main():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Outer gold frame.
    rounded(d, [0, 0, SIZE - 1, SIZE - 1], RADIUS, GOLD)
    # Inner gold highlight ring.
    rounded(d, [3, 3, SIZE - 4, SIZE - 4], RADIUS - 3, GOLD_HI)
    # Green body (leaves a ~6px gold frame all around).
    rounded(d, [6, 6, SIZE - 7, SIZE - 7], RADIUS - 6, GREEN)
    # Faint top sheen for depth.
    sheen = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    rounded(sd, [8, 8, SIZE - 9, SIZE // 2], RADIUS - 8, (GREEN_HI[0], GREEN_HI[1], GREEN_HI[2], 90))
    img = Image.alpha_composite(img, sheen)

    img.save(OUT)
    print(f"wrote {OUT} ({SIZE}x{SIZE}); use BorderImage border ~{RADIUS}")


if __name__ == "__main__":
    main()
