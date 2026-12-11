"""Fridge at 3 A.M. -- the pickles' poker night.

The joke, told by the food itself: deep in the fridge, by the light of a
stolen birthday candle, four pickles play poker; the milk carton stands guard
with a flashlight; the cake hides behind a jar with frosting on its face,
because the candle on the table is its own.

Pure standard library: the picture is rasterised by hand and encoded as PNG
with zlib, so it runs anywhere python3 does (the grader has no Pillow and no
network). It writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT = os.path.join(OUT_DIR, "entry.png")


class Canvas:
    """An RGB pixel buffer with the few primitives a flat cartoon needs."""

    def __init__(self, w, h, bg=(0, 0, 0)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, c, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i:i + 3] = bytes(c)
            else:
                p = self.px
                p[i] = int(p[i] + (c[0] - p[i]) * a)
                p[i + 1] = int(p[i + 1] + (c[1] - p[i + 1]) * a)
                p[i + 2] = int(p[i + 2] + (c[2] - p[i + 2]) * a)

    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.put(x, y, c, a)

    def ellipse(self, cx, cy, rx, ry, c, a=1.0):
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            span = rx * math.sqrt(max(0.0, 1 - dy * dy))
            for x in range(max(0, int(cx - span)), min(self.w, int(cx + span) + 1)):
                self.put(x, y, c, a)

    def round_rect(self, x0, y0, x1, y1, r, c, a=1.0):
        self.rect(x0 + r, y0, x1 - r, y1, c, a)
        self.rect(x0, y0 + r, x1, y1 - r, c, a)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.ellipse(cx, cy, r, r, c, a)

    def poly(self, pts, c, a=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            xs, yc = [], y + 0.5
            n = len(pts)
            for i in range(n):
                (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[i])), min(self.w, int(xs[i + 1]) + 1)):
                    self.put(x, y, c, a)

    def line(self, x0, y0, x1, y1, wd, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / n
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wd / 2, wd / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, wd, c):
        steps = max(8, int(abs(a1 - a0)))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), wd / 2, wd / 2, c)

    def glow(self, cx, cy, r, c, peak):
        for y in range(max(0, int(cy - r)), min(self.h, int(cy + r))):
            for x in range(max(0, int(cx - r)), min(self.w, int(cx + r))):
                d = math.hypot(x - cx, y - cy) / r
                if d < 1:
                    self.put(x, y, c, peak * (1 - d) ** 2)

    def png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)                                  # filter: none
            raw += self.px[y * stride:(y + 1) * stride]
        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# ------------------------------------------------------------------ palette
WALL, WALL_DARK, SHELF, SHELF_EDGE = (86, 98, 112), (44, 54, 66), (140, 152, 164), (78, 90, 102)
PICKLE, PICKLE_DARK, PICKLE_LIGHT = (118, 156, 64), (74, 102, 40), (150, 186, 96)
FELT, FELT_DARK, WOOD = (56, 104, 76), (38, 72, 52), (96, 60, 40)
CAKE_A, CAKE_B, CREAM = (238, 198, 152), (244, 148, 176), (252, 236, 214)
MILK, MILK_SHADE, MILK_CAP = (246, 246, 240), (214, 220, 226), (80, 120, 180)
WARM, WHITE, INK = (255, 226, 150), (252, 252, 250), (26, 30, 32)


# ------------------------------------------------------------------ the room
def room(c):
    """Fridge interior: cold back wall, perspective walls, two shelves, bulb."""
    for y in range(H):
        t = y / H
        c.rect(0, y, W, y + 1, (int(96 - 40 * t), int(110 - 40 * t), int(124 - 34 * t)))
    c.poly([(0, 0), (118, 58), (118, H - 58), (0, H)], WALL_DARK)
    c.poly([(W, 0), (W - 118, 58), (W - 118, H - 58), (W, H)], WALL_DARK)
    c.poly([(0, 0), (W, 0), (W - 118, 58), (118, 58)], (58, 70, 84))
    c.poly([(0, H), (W, H), (W - 118, H - 58), (118, H - 58)], (34, 42, 52))
    for y in (392, 742):
        c.rect(96, y, W - 96, y + 28, SHELF)
        c.rect(96, y + 28, W - 96, y + 46, SHELF_EDGE)
        c.rect(96, y, W - 96, y + 4, (196, 208, 218))
    # the bulb in its socket, and the light it throws
    c.round_rect(468, 0, 556, 38, 6, (118, 128, 138))
    c.glow(512, 84, 470, WARM, 0.55)
    c.ellipse(512, 74, 58, 44, (255, 246, 205))
    c.ellipse(512, 74, 34, 27, (255, 255, 250))
    clock(c, 196, 250, 62)


def clock(c, cx, cy, r):
    """It is three o'clock -- the hour that names the whole scene."""
    c.ellipse(cx, cy, r, r, (236, 242, 246))
    c.ellipse(cx, cy, r - 6, r - 6, (214, 222, 230))
    c.ellipse(cx, cy, r, r, (236, 242, 246))
    c.ellipse(cx, cy, r - 9, r - 9, (236, 242, 246))
    for i in range(12):
        a = i * math.pi / 6
        c.line(cx + (r - 14) * math.sin(a), cy - (r - 14) * math.cos(a),
               cx + (r - 22) * math.sin(a), cy - (r - 22) * math.cos(a), 4, (90, 106, 118))
    c.line(cx, cy, cx + r * 0.5, cy, 9, (40, 50, 60))      # hour hand: 3
    c.line(cx, cy, cx, cy - r * 0.42, 7, (40, 50, 60))     # minute hand: 12
    c.ellipse(cx, cy, 6, 6, (40, 50, 60))


# ------------------------------------------------------------------- actors
def pickle(c, cx, cy, w, h, eyes="wide", mouth="smirk", tilt=0.0):
    """A pickle with a face. tilt shifts its top for a leaning pose."""
    top = cx + tilt
    c.round_rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.36, PICKLE_DARK)
    c.round_rect(cx - w / 2 + 5, cy - h / 2 + 5, cx + w / 2 - 5, cy + h / 2 - 5, w * 0.34, PICKLE)
    for bx, by, br in [(-0.3, -0.3, 9), (0.28, -0.38, 7), (-0.34, 0.0, 6),
                       (0.3, -0.05, 10), (-0.24, 0.3, 8), (0.28, 0.28, 6)]:
        c.ellipse(cx + bx * w + tilt * by * 0.4, cy + by * h, br, br, PICKLE_LIGHT)
    c.ellipse(cx - w * 0.2, cy - h * 0.34, w * 0.1, h * 0.08, (170, 204, 120))
    ew, eh = {"wide": (16, 18), "narrow": (13, 7), "shock": (19, 21)}[eyes]
    for ex in (-0.19, 0.19):
        px = cx + ex * w + tilt * 0.5
        c.ellipse(px, cy - h * 0.12, ew, eh, WHITE)
        c.ellipse(px, cy - h * 0.12, ew, eh, PICKLE_DARK, 0.0)
        c.ellipse(px, cy - h * 0.12, ew + 1, eh + 1, (60, 80, 40), 0.25)
        c.ellipse(px + 2, cy - h * 0.1, 6, 7, INK)
    if mouth == "smirk":
        c.arc(cx, cy + h * 0.1, w * 0.16, h * 0.05, 20, 160, 5, PICKLE_DARK)
    elif mouth == "grim":
        c.arc(cx, cy + h * 0.17, w * 0.16, h * 0.04, 200, 340, 5, PICKLE_DARK)
    else:
        c.ellipse(cx, cy + h * 0.14, w * 0.05, h * 0.03, PICKLE_DARK)


def milk_carton(c, cx, cy, w, h):
    """The guard: a stern carton with a flashlight."""
    c.poly([(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2),
            (cx + w / 2, cy - h * 0.2), (cx, cy - h / 2),
            (cx - w / 2, cy - h * 0.2)], (150, 158, 166))
    c.poly([(cx - w / 2 + 3, cy + h / 2 - 3), (cx + w / 2 - 3, cy + h / 2 - 3),
            (cx + w / 2 - 3, cy - h * 0.2), (cx, cy - h / 2 + 4),
            (cx - w / 2 + 3, cy - h * 0.2)], MILK)
    c.poly([(cx - w / 2, cy - h * 0.2), (cx, cy - h / 2), (cx + w / 2, cy - h * 0.2)],
           MILK_SHADE)
    c.rect(cx - w / 2, cy + h * 0.34, cx + w / 2, cy + h / 2, MILK_CAP)
    # stern face
    for ex in (-0.16, 0.16):
        c.ellipse(cx + ex * w, cy - h * 0.04, w * 0.08, h * 0.05, WHITE)
        c.ellipse(cx + ex * w, cy - h * 0.04, w * 0.08, h * 0.05, (60, 70, 80), 0.3)
        c.ellipse(cx + ex * w + 1, cy - h * 0.02, w * 0.035, h * 0.025, INK)
    c.line(cx - w * 0.24, cy - h * 0.12, cx - w * 0.08, cy - h * 0.08, 6, (60, 70, 80))
    c.line(cx + w * 0.24, cy - h * 0.12, cx + w * 0.08, cy - h * 0.08, 6, (60, 70, 80))
    c.arc(cx, cy + h * 0.16, w * 0.12, h * 0.05, 200, 340, 5, (60, 70, 80))
    # flashlight with its beam pointing down at the table
    c.round_rect(cx + w * 0.16, cy + h * 0.22, cx + w * 0.46, cy + h * 0.3, 6, (70, 76, 84))
    c.ellipse(cx + w * 0.42, cy + h * 0.26, w * 0.05, h * 0.06, (250, 240, 180))


def cake(c, cx, cy, w, h):
    """The guilty one: a bite out of it, a frosting smear on its face."""
    c.round_rect(cx - w / 2, cy - h * 0.2, cx + w / 2, cy + h / 2, 14, CAKE_A)
    c.round_rect(cx - w / 2, cy - h * 0.34, cx + w / 2, cy + h * 0.02, 14, CAKE_B)
    for i in range(5):
        x = cx - w / 2 + w * (0.14 + i * 0.18)
        c.ellipse(x, cy + h * 0.06, w * 0.04, h * 0.07, CAKE_B)
    # the bite
    c.ellipse(cx + w * 0.38, cy - h * 0.16, w * 0.12, h * 0.14, WALL)
    c.ellipse(cx + w * 0.4, cy - h * 0.12, w * 0.07, h * 0.08, CAKE_A)
    # guilty eyes, a worried mouth
    for ex in (-0.14, 0.06):
        c.ellipse(cx + ex * w, cy + h * 0.09, w * 0.06, h * 0.05, WHITE)
        c.ellipse(cx + ex * w + 1, cy + h * 0.1, w * 0.025, h * 0.025, INK)
    c.arc(cx - w * 0.04, cy + h * 0.18, w * 0.07, h * 0.03, 200, 340, 4, (120, 70, 90))
    c.ellipse(cx + w * 0.16, cy + h * 0.16, w * 0.05, h * 0.03, CREAM)


def card(c, cx, cy, w, h, angle):
    """A playing card, its heart pip drawn on a rotated local grid."""
    ca, sa = math.cos(angle), math.sin(angle)
    def t(x, y):
        return cx + x * ca - y * sa, cy + x * sa + y * ca
    c.round_rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 8, (90, 96, 104))
    c.round_rect(cx - w / 2 + 3, cy - h / 2 + 3, cx + w / 2 - 3, cy + h / 2 - 3, 7, (250, 248, 240))
    r = w * 0.18
    c.poly([t(0, r), t(-r, -r * 0.2), t(0, -r), t(r, -r * 0.2)], (196, 40, 50))
    c.ellipse(*t(-r * 0.3, -r * 0.8), r * 0.34, r * 0.34, (196, 40, 50))
    c.ellipse(*t(r * 0.3, -r * 0.8), r * 0.34, r * 0.34, (196, 40, 50))


def chip(c, cx, cy, r, color):
    c.ellipse(cx, cy, r, r, (250, 250, 250))
    c.ellipse(cx, cy, r - 4, r - 4, color)
    c.ellipse(cx, cy, r * 0.45, r * 0.45, (250, 250, 250))
    c.ellipse(cx, cy, r * 0.25, r * 0.25, color)


def candle(c, cx, cy, w, h):
    c.glow(cx, cy - h * 0.7, 260, (255, 190, 90), 0.5)
    c.round_rect(cx - w / 2, cy - h * 0.2, cx + w / 2, cy + h / 2, 5, (238, 234, 226))
    c.rect(cx - w / 2, cy + h * 0.05, cx + w / 2, cy + h * 0.12, (200, 196, 188))
    c.line(cx, cy - h * 0.2, cx, cy - h * 0.45, 4, (60, 50, 40))
    c.ellipse(cx, cy - h * 0.58, w * 0.1, h * 0.12, (255, 170, 40))
    c.ellipse(cx, cy - h * 0.6, w * 0.06, h * 0.08, (255, 230, 140))


# -------------------------------------------------------------------- scene
def scene():
    c = Canvas(W, H)
    room(c)

    # top shelf: the milk on guard, the cake hiding behind a jar
    milk_carton(c, 300, 238, 200, 300)
    cake(c, 742, 300, 190, 170)

    # the flashlight beam sweeping down toward the table
    c.poly([(330, 310), (650, 480), (612, 570), (286, 392)], (255, 236, 150), 0.16)

    # bottom shelf: the poker table
    c.ellipse(512, 886, 300, 80, (40, 58, 46))
    c.ellipse(512, 856, 282, 80, WOOD)
    c.ellipse(512, 856, 264, 68, FELT)
    c.ellipse(512, 850, 236, 56, (66, 122, 86))

    # chips and cards on the felt
    for x, y, col in [(360, 900, (200, 60, 60)), (390, 906, (60, 90, 190)),
                     (420, 900, (230, 230, 220)), (626, 892, (200, 60, 60)),
                     (654, 900, (60, 90, 190))]:
        chip(c, x, y, 27, col)
    for x, y, a in [(470, 880, 0.30), (498, 876, 0.10), (526, 880, -0.24)]:
        card(c, x, y, 72, 98, a)

    # the players: big flat shapes so the joke reads at thumbnail size
    pickle(c, 296, 772, 180, 290, eyes="narrow", mouth="smirk", tilt=10)
    pickle(c, 512, 748, 180, 290, eyes="wide", mouth="grim")
    pickle(c, 712, 766, 180, 290, eyes="shock", mouth="o", tilt=-10)
    pickle(c, 614, 716, 112, 180, eyes="wide", mouth="smirk", tilt=-4)

    # the candle they are all sitting around
    candle(c, 512, 866, 44, 96)

    # edge falloff, so the lit middle reads first
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            d = min(1.0, math.hypot(dx, dy * 0.9) / 1.25)
            a = 0.55 * d ** 3
            if a > 0.02:
                c.rect(x, y, x + 2, y + 2, (10, 16, 24), a)
    return c


def main():
    img = scene()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(img.png())
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
