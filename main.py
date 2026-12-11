"""Fridge at 3 A.M. -- the pickles' poker night, drawn with PIL.

The joke, told by the food itself: deep in the fridge, lit by the bulb and a
stolen birthday candle, four pickles play poker; the milk carton stands guard
with a flashlight; the cake hides behind a jar, frosting on its face, because
the candle on the table is its own.

The program writes exactly one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT = os.path.join(OUT_DIR, "entry.png")


# ---------------------------------------------------------------- small tools
def stamp(base, size, draw_fn, center, angle=0.0):
    """Draw on a transparent layer of `size`, rotate it, paste at `center`."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), size)
    if angle:
        resample = getattr(Image, "Resampling", Image).BICUBIC
        layer = layer.rotate(angle, expand=True, resample=resample)
    base.alpha_composite(layer, (int(center[0] - layer.width / 2),
                                int(center[1] - layer.height / 2)))


def soft_glow(size, peak, color):
    """A blurred radial glow as an RGBA layer (PIL only, no numpy)."""
    small = Image.new("L", (96, 96), 0)
    sd = ImageDraw.Draw(small)
    sd.ellipse([4, 4, 92, 92], fill=peak)
    small = small.filter(ImageFilter.GaussianBlur(16)).resize(size)
    layer = Image.new("RGBA", size, color + (0,))
    layer.putalpha(small)
    return layer


def vignette(img, strength=175):
    """Darken the frame's edges so the lit middle reads first."""
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-W * 0.25, -H * 0.2, W * 1.25, H * 1.2], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(150))
    mask = mask.point(lambda v: int((255 - v) * strength / 255))
    dark = Image.new("RGBA", (W, H), (10, 16, 24, 255))
    dark.putalpha(mask)
    img.alpha_composite(dark)


# ------------------------------------------------------------------ the room
def fridge(img):
    d = ImageDraw.Draw(img)
    # back panel: cool gradient, brighter near the bulb
    for y in range(H):
        t = y / H
        c = (int(104 - 46 * t), int(120 - 46 * t), int(132 - 40 * t), 255)
        d.line([(0, y), (W, y)], fill=c)
    # side walls (perspective)
    d.polygon([(0, 0), (120, 60), (120, H - 60), (0, H)], fill=(42, 54, 66, 255))
    d.polygon([(W, 0), (W - 120, 60), (W - 120, H - 60), (W, H)], fill=(42, 54, 66, 255))
    d.polygon([(0, 0), (W, 0), (W - 120, 60), (120, 60)], fill=(52, 66, 80, 255))
    d.polygon([(0, H), (W, H), (W - 120, H - 60), (120, H - 60)], fill=(30, 40, 50, 255))
    # shelves
    for y in (392, 742):
        d.rectangle([96, y, W - 96, y + 26], fill=(150, 166, 178, 255))
        d.rectangle([96, y + 26, W - 96, y + 44], fill=(84, 98, 110, 255))
        d.line([(96, y + 2), (W - 96, y + 2)], fill=(196, 210, 220, 255), width=3)
    # the bulb
    d.rounded_rectangle([468, 0, 556, 40], fill=(120, 130, 140, 255))
    d.ellipse([452, 30, 572, 118], fill=(255, 246, 205, 255))
    d.ellipse([478, 48, 546, 102], fill=(255, 255, 250, 255))
    img.alpha_composite(soft_glow((900, 900), 165, (255, 226, 150)), (62, -360))
    # wall clock: it is three o'clock
    stamp(img, (150, 150), clock, (196, 250))


def clock(d, size):
    cx = cy = size[0] / 2
    r = size[0] / 2 - 8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 242, 246), outline=(70, 86, 98), width=6)
    for i in range(12):
        a = i * math.pi / 6
        d.line([(cx + (r - 12) * math.sin(a), cy - (r - 12) * math.cos(a)),
                (cx + (r - 20) * math.sin(a), cy - (r - 20) * math.cos(a))],
               fill=(90, 106, 118), width=4)
    d.line([(cx, cy), (cx + r * 0.5, cy)], fill=(40, 50, 60), width=9)   # hour: 3
    d.line([(cx, cy), (cx, cy - r * 0.42)], fill=(40, 50, 60), width=7)  # minute: 12


# ------------------------------------------------------------------- actors
def pickle(d, size, eyes="wide", mouth="smirk"):
    w, h = size
    body = [w * 0.16, h * 0.03, w * 0.84, h * 0.97]
    d.rounded_rectangle(body, radius=w * 0.34, fill=(122, 162, 66), outline=(66, 96, 36), width=6)
    # warty skin
    for bx, by, br in [(0.32, 0.22, 9), (0.62, 0.16, 7), (0.26, 0.46, 6),
                       (0.7, 0.4, 10), (0.36, 0.66, 8), (0.64, 0.62, 6),
                       (0.3, 0.84, 9), (0.66, 0.86, 7)]:
        d.ellipse([bx * w - br, by * h - br, bx * w + br, by * h + br],
                  fill=(102, 140, 52))
    d.ellipse([w * 0.18, h * 0.06, w * 0.42, h * 0.2], fill=(152, 192, 96))  # sheen
    # eyes
    cfg = {"wide": (18, 20), "narrow": (14, 8), "shock": (22, 24)}
    ew, eh = cfg.get(eyes, (18, 20))
    for ex in (0.38, 0.62):
        cx, cy = ex * w, 0.38 * h
        d.ellipse([cx - ew, cy - eh, cx + ew, cy + eh], fill=(250, 250, 245), outline=(60, 80, 40), width=3)
        d.ellipse([cx - 6, cy - 4, cx + 8, cy + 10], fill=(24, 28, 24))
    # mouth
    if mouth == "smirk":
        d.arc([w * 0.36, h * 0.5, w * 0.64, h * 0.6], 200, 340, fill=(60, 80, 40), width=5)
    elif mouth == "grim":
        d.arc([w * 0.36, h * 0.52, w * 0.64, h * 0.62], 20, 160, fill=(60, 80, 40), width=5)
    else:  # "o"
        d.ellipse([w * 0.45, h * 0.52, w * 0.55, h * 0.58], fill=(60, 80, 40))


def card(d, size, suit=(196, 40, 50)):
    w, h = size
    d.rounded_rectangle([2, 2, w - 3, h - 3], radius=10, fill=(250, 248, 240), outline=(90, 96, 104), width=3)
    cx, cy, r = w / 2, h / 2, w * 0.18
    d.polygon([(cx, cy + r), (cx - r, cy - r * 0.2), (cx, cy - r), (cx + r, cy - r * 0.2)], fill=suit)
    d.ellipse([cx - r * 0.62, cy - r * 1.15, cx - r * 0.02, cy - r * 0.55], fill=suit)
    d.ellipse([cx + r * 0.02, cy - r * 1.15, cx + r * 0.62, cy - r * 0.55], fill=suit)


def chip(d, size, color):
    w = size[0]
    d.ellipse([2, 2, w - 3, w - 3], fill=color, outline=(250, 250, 250), width=6)
    d.ellipse([w * 0.3, w * 0.3, w * 0.7, w * 0.7], fill=(250, 250, 250))
    d.ellipse([w * 0.4, w * 0.4, w * 0.6, w * 0.6], fill=color)


def milk(d, size):
    w, h = size
    d.polygon([(w * 0.1, h), (w * 0.9, h), (w * 0.9, h * 0.3), (w * 0.5, h * 0.06), (w * 0.1, h * 0.3)],
              fill=(246, 246, 240), outline=(150, 158, 166))
    d.polygon([(w * 0.1, h * 0.3), (w * 0.5, h * 0.06), (w * 0.9, h * 0.3)], fill=(226, 230, 236))
    d.rectangle([w * 0.1, h * 0.86, w * 0.9, h], fill=(80, 120, 180))
    # stern guard face
    d.ellipse([w * 0.26, h * 0.44, w * 0.42, h * 0.56], fill=(255, 255, 255), outline=(60, 70, 80), width=3)
    d.ellipse([w * 0.58, h * 0.44, w * 0.74, h * 0.56], fill=(255, 255, 255), outline=(60, 70, 80), width=3)
    d.ellipse([w * 0.32, h * 0.48, w * 0.40, h * 0.55], fill=(24, 28, 30))
    d.ellipse([w * 0.64, h * 0.48, w * 0.72, h * 0.55], fill=(24, 28, 30))
    d.line([(w * 0.26, h * 0.4), (w * 0.42, h * 0.44)], fill=(60, 70, 80), width=6)
    d.line([(w * 0.74, h * 0.4), (w * 0.58, h * 0.44)], fill=(60, 70, 80), width=6)
    d.arc([w * 0.36, h * 0.6, w * 0.64, h * 0.7], 20, 160, fill=(60, 70, 80), width=5)
    # flashlight
    d.rounded_rectangle([w * 0.62, h * 0.72, w * 0.86, h * 0.8], radius=8, fill=(70, 76, 84))
    d.ellipse([w * 0.82, h * 0.7, w * 0.98, h * 0.82], fill=(250, 240, 180))


def cake(d, size):
    w, h = size
    d.rounded_rectangle([w * 0.06, h * 0.42, w * 0.94, h], radius=14, fill=(236, 196, 150))
    d.rounded_rectangle([w * 0.06, h * 0.36, w * 0.94, h * 0.62], radius=14, fill=(246, 150, 176))
    d.rounded_rectangle([w * 0.06, h * 0.58, w * 0.94, h * 0.72], radius=10, fill=(246, 150, 176))
    # drips
    for i in range(5):
        x = w * (0.14 + i * 0.18)
        d.ellipse([x, h * 0.64, x + w * 0.08, h * 0.78], fill=(246, 150, 176))
    # the bite: a notch cut out of the right side
    d.ellipse([w * 0.74, h * 0.3, w * 0.98, h * 0.56], fill=(88, 102, 114))
    d.ellipse([w * 0.78, h * 0.36, w * 0.92, h * 0.5], fill=(236, 196, 150))
    # guilty face
    d.ellipse([w * 0.2, h * 0.66, w * 0.34, h * 0.76], fill=(255, 255, 255), outline=(120, 70, 90), width=3)
    d.ellipse([w * 0.4, h * 0.66, w * 0.54, h * 0.76], fill=(255, 255, 255), outline=(120, 70, 90), width=3)
    d.ellipse([w * 0.25, h * 0.69, w * 0.31, h * 0.75], fill=(30, 24, 28))
    d.ellipse([w * 0.45, h * 0.69, w * 0.51, h * 0.75], fill=(30, 24, 28))
    d.arc([w * 0.28, h * 0.76, w * 0.48, h * 0.84], 20, 160, fill=(120, 70, 90), width=4)
    # frosting smear on the cheek
    d.ellipse([w * 0.56, h * 0.74, w * 0.66, h * 0.8], fill=(250, 190, 210))


def candle(d, size):
    w, h = size
    d.rounded_rectangle([w * 0.36, h * 0.35, w * 0.64, h], radius=6,
                        fill=(240, 236, 228), outline=(190, 186, 178), width=3)
    d.line([(w * 0.5, h * 0.35), (w * 0.5, h * 0.18)], fill=(60, 50, 40), width=4)
    d.ellipse([w * 0.4, h * 0.0, w * 0.6, h * 0.22], fill=(255, 190, 60))


# -------------------------------------------------------------------- scene
def scene():
    img = Image.new("RGBA", (W, H), (60, 74, 88, 255))
    fridge(img)

    # ---- top shelf: the milk on guard, the cake in hiding
    stamp(img, (230, 330), milk, (300, 240))
    stamp(img, (200, 210), cake, (740, 300), angle=-6)

    # the flashlight beam sweeping the shelf below
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(300, 300), (640, 470), (600, 560), (250, 380)], fill=(255, 236, 150, 70))
    beam = beam.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(beam)

    # ---- bottom shelf: the poker table
    d = ImageDraw.Draw(img)
    d.ellipse([212, 806, 812, 966], fill=(40, 58, 46, 255))      # table shadow
    d.ellipse([230, 776, 794, 936], fill=(54, 104, 74, 255), outline=(96, 60, 40, 255), width=14)
    d.ellipse([266, 800, 758, 912], fill=(66, 122, 86, 255))

    # chips and cards on the felt
    for x, y, c in [(360, 870, (200, 60, 60)), (388, 878, (60, 90, 190)), (416, 870, (230, 230, 220)),
                    (620, 862, (200, 60, 60)), (648, 872, (60, 90, 190))]:
        stamp(img, (54, 54), lambda dd, s, c=c: chip(dd, s, c), (x, y))
    for x, y, a in [(470, 842, 18), (498, 838, 6), (526, 842, -14)]:
        stamp(img, (74, 100), card, (x, y), angle=a)

    # the players (big, flat shapes so the joke reads at thumbnail size)
    stamp(img, (190, 300), lambda dd, s: pickle(dd, s, eyes="narrow", mouth="smirk"), (300, 712), angle=10)
    stamp(img, (190, 300), lambda dd, s: pickle(dd, s, eyes="wide", mouth="grim"), (505, 688))
    stamp(img, (190, 300), lambda dd, s: pickle(dd, s, eyes="shock", mouth="o"), (704, 708), angle=-12)
    # a fourth, smaller one peeking over the table's far edge
    stamp(img, (120, 190), lambda dd, s: pickle(dd, s, eyes="wide", mouth="smirk"), (612, 668), angle=-4)

    # the candle in the middle of the table
    stamp(img, (90, 190), candle, (512, 812))
    img.alpha_composite(soft_glow((420, 420), 150, (255, 190, 90)), (302, 580))

    vignette(img)
    return img.convert("RGB")


def main():
    img = scene()
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT, "PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
