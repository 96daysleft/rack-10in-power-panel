#!/usr/bin/env python3
"""Label the top render (out/switched-top.png) -> out/switched-annotated.png.

Callout targets are KiCad coordinates from generate.py, so they follow the layout
as long as the board outline stays at (100, 100) 196 x 84 mm. build.sh runs this
after the renders. Needs Pillow.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "out", "switched-top.png")
DST = os.path.join(HERE, "out", "switched-annotated.png")
BX0, BY0, BW, BH = 100.0, 100.0, 196.0, 84.0  # must match generate.py
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# (label, KiCad target, label y in mm-equivalent) - left: input section, right: CH8 column
LEFT = [
    ("PWR LED", (121.7, 104.5), 98),
    ("DC jack 5.5×2.1: the brick plugs\nin through the front panel", (106.6, 107), 109),
    ("Bulk cap 470 µF", (117.5, 126), 122),
    ("TVS: surges, and blows the\nmain fuse if wired backwards", (114.5, 140), 137),
    ("Main fuse 5 A", (116, 151.7), 150),
    ("AUX fuse 1 A", (116, 159.3), 160),
    ("12 V AUX out for the GS308", (119.5, 179), 174),
]
X8 = 125 + 21 * 7
RIGHT = [
    ("Main rocker header (12 A plug):\nswitches the whole +12 V bus", (136, 105), 102),
    ("2 A blade fuse", (X8 + 10, 126.3), 124),
    ("+12 V bus", (X8 + 15, 133), 134),
    ("5 V regulator, 7805 pinout\n(socket it for easy swaps)", (X8 + 10.1, 148), 149),
    ("USB-C controller (TPS25810):\nVBUS only with a device, 1.5 A", (X8 + 8.5, 159), 160),
    ("USB-C 5 V out (power only)\nto a USB-C→micro-USB cable", (X8 + 8.5, 181), 174),
]


def board_bbox(im):
    """Board rectangle in the render: the largest run of dark-green-ish pixels."""
    px = im.convert("RGB").load()
    w, h = im.size
    def is_board(c):
        r, g, b = c
        return g > r + 8 and g < 140 and b < 120
    cy, cx = h // 2, w // 2
    x0 = next(x for x in range(w) if is_board(px[x, cy]))
    x1 = next(x for x in range(w - 1, -1, -1) if is_board(px[x, cy]))
    # parts along the edges (USB-C, plugs) hide the board in some columns: scan many
    cols = range(x0 + 5, x1 - 5, 7)
    y0 = min(next((y for y in range(h) if is_board(px[x, y])), h) for x in cols)
    y1 = max(next((y for y in range(h - 1, -1, -1) if is_board(px[x, y])), 0) for x in cols)
    return x0, y0, x1, y1


def main():
    src = Image.open(SRC).convert("RGBA")
    bx0, by0, bx1, by1 = board_bbox(src)
    pad = 12
    crop = src.crop((bx0 - pad, by0 - pad, bx1 + pad, by1 + pad))
    sx, sy = (bx1 - bx0) / BW, (by1 - by0) / BH

    ml, mr, mt, mb = 560, 600, 150, 110
    W, H = crop.width + ml + mr, crop.height + mt + mb
    out = Image.new("RGBA", (W, H), (250, 250, 248, 255))
    out.alpha_composite(crop, (ml, mt))
    d = ImageDraw.Draw(out)
    f, fb, fs = ImageFont.truetype(FONT, 26), ImageFont.truetype(BOLD, 34), ImageFont.truetype(BOLD, 24)

    def to_px(p):
        return ml + pad + (p[0] - BX0) * sx, mt + pad + (p[1] - BY0) * sy

    ink, lead = (30, 30, 30), (200, 40, 40)
    for side, items in (("L", LEFT), ("R", RIGHT)):
        for text, target, ly in items:
            tx, ty = to_px(target)
            _, py = to_px((0, ly))
            box = d.multiline_textbbox((0, 0), text, font=f, spacing=4)
            tw, th = box[2] - box[0], box[3] - box[1]
            if side == "L":
                lx, anchor_x = 40, 40 + tw + 12
            else:
                lx = ml + crop.width + 50
                anchor_x = lx - 12
            ty_text = py - th / 2
            d.multiline_text((lx, ty_text), text, font=f, fill=ink, spacing=4)
            d.line([(anchor_x, py), (tx, ty)], fill=(255, 255, 255), width=7)
            d.line([(anchor_x, py), (tx, ty)], fill=lead, width=3)
            d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=lead, outline=(255, 255, 255), width=2)

    d.text((40, 30), "Switched board v0.3: main rocker, 8 channels of fuse, 5 V regulator, USB-C controller and port", font=fb, fill=ink)
    d.text((40, 80), "196 × 84 mm, 2-layer. Input section on the left; CH1-CH8 are identical columns at a 21 mm pitch.",
           font=f, fill=(90, 90, 90))
    cx = ml + crop.width / 2
    for text, y in (("FRONT EDGE: panel side (DC jack, PWR LED, main rocker lead)", mt - 34), ("REAR EDGE: USB-C outputs + 12 V AUX", mt + crop.height + 12)):
        tw = d.textlength(text, font=fs)
        d.text((cx - tw / 2, y), text, font=fs, fill=(60, 110, 60))
    out.convert("RGB").save(DST)
    print("wrote", os.path.relpath(DST, HERE))


if __name__ == "__main__":
    sys.exit(main())
