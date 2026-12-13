"""One Image: The Cat Is Innocent.

A flat-shape picture drawn entirely with code: a prim white cat sits with
its paws together and its eyes rolled skyward, wearing a pink frosting
moustache, beside a birthday cake with a paw-shaped scoop torn out of it.
A trail of pink pawprints crosses the floor from the cake to the cat.
One clue, readable at thumbnail size: the frosting is on the cat.

Writes /output/entry.png (1024x1024) using only the standard library.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Palette: deep plum room so the white cat and loud pink frosting pop at
# thumbnail size, teal floor.
CREAM = (52, 44, 78)
WALL_LINE = (66, 57, 96)
TEAL = (24, 96, 100)
TEAL_DARK = (17, 74, 78)
WHITE = (255, 253, 248)
CAT_SHADE = (232, 226, 216)
INK = (43, 38, 52)
PINK = (244, 84, 140)
PINK_DARK = (214, 51, 110)
PINK_LIGHT = (255, 166, 201)
CAKE = (255, 214, 150)
CAKE_DARK = (232, 168, 92)
CHERRY = (214, 40, 57)
GOLD = (245, 183, 49)
GREY = (120, 116, 130)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        y0 = max(0, int(y0)); y1 = min(self.h - 1, int(y1))
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1], y, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, color):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            x = cx + rx * math.cos(a)
            y = cy + ry * math.sin(a)
            if prev is not None:
                self.thick_line(prev[0], prev[1], x, y, width, color)
            prev = (x, y)

    def pawprint(self, cx, cy, scale, color, angle_deg=0):
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)

        def place(dx, dy, rx, ry):
            x = cx + (dx * ca - dy * sa) * scale
            y = cy + (dx * sa + dy * ca) * scale
            self.ellipse(x, y, rx * scale, ry * scale, color)

        place(0, 8, 17, 13)          # main pad
        place(-20, -8, 7.5, 10)      # toes
        place(-7, -15, 7.5, 10)
        place(7, -15, 7.5, 10)
        place(20, -8, 7.5, 10)

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


def draw_room(c):
    c.rect(0, 0, W - 1, 700, CREAM)
    # subtle wall panels
    for x in (128, 384, 640, 896):
        c.rect(x, 60, x + 6, 640, WALL_LINE)
    c.rect(0, 700, W - 1, H - 1, TEAL)
    c.rect(0, 700, W - 1, 716, TEAL_DARK)
    # rug under the scene
    c.ellipse(512, 905, 470, 105, (34, 122, 124))
    c.ellipse(512, 905, 420, 88, (44, 138, 138))
    # a few flat stars on the wall: night, cake was for tomorrow
    for x, y, r in ((120, 110, 7), (880, 90, 8), (760, 180, 6),
                    (90, 300, 6), (940, 320, 7), (560, 90, 6)):
        c.circle(x, y, r, GOLD)


def draw_cake(c):
    # Plate and stand on the right.
    c.ellipse(735, 838, 255, 42, (210, 216, 224))
    c.ellipse(735, 830, 255, 42, WHITE)
    c.rect(712, 848, 758, 892, GREY)
    c.ellipse(735, 898, 95, 18, GREY)
    # Cake body: two sponge layers with pink frosting.
    c.rect(520, 640, 950, 825, CAKE)
    c.rect(520, 725, 950, 758, PINK_LIGHT)
    c.ellipse(735, 825, 215, 34, CAKE_DARK)
    c.rect(520, 640, 950, 690, PINK)
    c.ellipse(735, 640, 215, 46, PINK)
    # Frosting drips down the front.
    for x, length in ((560, 52), (640, 78), (725, 46), (880, 66), (935, 44)):
        c.rect(x - 17, 668, x + 17, 668 + length, PINK)
        c.circle(x, 668 + length, 17, PINK)
    # Cherries that survived.
    for x, y in ((772, 600), (905, 610)):
        c.thick_line(x, y - 8, x + 14, y - 34, 6, (70, 130, 70))
        c.circle(x, y, 27, CHERRY)
        c.circle(x - 9, y - 9, 8, (255, 140, 150))
    # THE SCOOP: a whole wedge gouged out of the top-left of the cake.
    # Bare sponge shows where frosting should be, the top edge is scalloped
    # like a bite, and one dark pawprint is pressed into the wound.
    c.polygon([(520, 640), (700, 612), (660, 725), (520, 725)], CAKE)
    c.polygon([(520, 640), (700, 612), (688, 668), (520, 690)],
              (255, 228, 178))
    for x, y, r in ((545, 622, 34), (605, 606, 38), (668, 600, 34)):
        c.circle(x, y, r, CREAM)  # bite scallops eating the top edge
    c.pawprint(592, 668, 1.7, PINK_DARK, angle_deg=-16)
    c.ellipse(516, 712, 16, 44, PINK)   # smear down the side
    c.circle(518, 762, 15, PINK)
    # A fallen cherry and frosting blob on the plate.
    c.circle(560, 838, 22, CHERRY)
    c.ellipse(655, 848, 46, 15, PINK)


def draw_cat(c):
    # Tail curling around the front, tip dipped in pink frosting.
    c.arc(305, 800, 215, 100, 160, 20, 48, INK)
    c.arc(305, 800, 215, 100, 160, 20, 38, WHITE)
    c.arc(305, 800, 215, 100, -18, 20, 38, PINK)
    # Sitting body, prim and upright, ink-outlined against the dark wall.
    c.ellipse(300, 700, 176, 213, INK)
    c.ellipse(300, 700, 168, 205, WHITE)
    c.ellipse(300, 730, 118, 160, (255, 250, 240))
    # Haunches and front legs pressed neatly together.
    c.ellipse(178, 845, 82, 62, WHITE)
    c.ellipse(422, 845, 82, 62, WHITE)
    c.rect(252, 700, 292, 885, WHITE)
    c.rect(308, 700, 348, 885, WHITE)
    c.ellipse(272, 892, 42, 24, WHITE)
    c.ellipse(328, 892, 42, 24, WHITE)
    # Leg seams so the prim front legs read against the belly.
    c.thick_line(252, 712, 252, 878, 6, CAT_SHADE)
    c.thick_line(348, 712, 348, 878, 6, CAT_SHADE)
    c.thick_line(300, 730, 300, 872, 6, CAT_SHADE)
    # Toe lines.
    for x in (258, 276):
        c.thick_line(x, 880, x, 900, 5, CAT_SHADE)
    # One front paw is pink to the wrist. It is raised a fraction, as if
    # it has just been caught mid-lick and hastily put back down.
    c.ellipse(328, 892, 42, 24, PINK)
    c.rect(308, 838, 348, 885, PINK)
    for x in (314, 332):
        c.thick_line(x, 880, x, 900, 5, PINK_DARK)
    # Ears, ink-outlined.
    c.polygon([(158, 340), (192, 152), (308, 262)], INK)
    c.polygon([(442, 340), (408, 152), (292, 262)], INK)
    c.polygon([(168, 330), (196, 168), (300, 268)], WHITE)
    c.polygon([(432, 330), (404, 168), (300, 268)], WHITE)
    c.polygon([(196, 300), (212, 212), (272, 272)], PINK_LIGHT)
    c.polygon([(404, 300), (388, 212), (328, 272)], PINK_LIGHT)
    # Head, held high.
    c.circle(300, 380, 180, INK)
    c.circle(300, 380, 172, WHITE)
    # Eyes rolled up and away from the cake: butter would not melt.
    # Big pupils parked in the top corner of each eye, lids half lowered.
    c.ellipse(232, 372, 38, 44, WHITE)
    c.ellipse(368, 372, 38, 44, WHITE)
    c.arc(232, 372, 38, 44, 180, 360, 7, INK)
    c.arc(368, 372, 38, 44, 180, 360, 7, INK)
    c.circle(210, 340, 19, INK)
    c.circle(346, 340, 19, INK)
    c.circle(203, 333, 7, WHITE)
    c.circle(339, 333, 7, WHITE)
    # Raised innocent brows, high and hopeful.
    c.arc(232, 308, 42, 24, 205, 335, 10, INK)
    c.arc(368, 308, 42, 24, 205, 335, 10, INK)
    # THE BEARD: pink frosting smeared across the muzzle, dripping off the
    # chin in three slow drips the cat is pretending not to notice.
    c.ellipse(300, 468, 96, 36, PINK)
    c.ellipse(236, 456, 48, 26, PINK)
    c.ellipse(364, 456, 48, 26, PINK)
    for x, length in ((252, 58), (300, 84), (348, 50)):
        c.rect(x - 15, 486, x + 15, 486 + length, PINK)
        c.circle(x, 486 + length, 15, PINK)
    c.circle(208, 486, 14, PINK)
    c.circle(394, 478, 12, PINK)
    # Nose stays visible above the frosting; mouth is a tiny smug line.
    c.polygon([(280, 424), (320, 424), (300, 448)], PINK_DARK)
    c.arc(300, 452, 20, 12, 20, 160, 7, INK)
    # A halo, worn with total sincerity. It is slightly too small.
    c.arc(300, 118, 118, 30, 0, 360, 17, GOLD)
    c.arc(300, 118, 118, 30, 0, 360, 7, (255, 214, 110))
    # Whiskers poking through the frosting.
    for (x0, y0, x1, y1) in ((210, 440, 92, 416), (212, 468, 100, 482),
                             (390, 440, 508, 416), (388, 468, 500, 482)):
        c.thick_line(x0, y0, x1, y1, 6, GREY)


def draw_trail(c):
    # Pink pawprints: cake -> cat. The prosecution rests.
    c.pawprint(520, 920, 1.15, PINK, angle_deg=24)
    c.pawprint(448, 952, 1.05, PINK, angle_deg=-14)
    c.pawprint(392, 918, 0.95, PINK_DARK, angle_deg=20)


def main():
    c = Canvas(W, H, CREAM)
    draw_room(c)
    draw_cake(c)
    draw_cat(c)
    draw_trail(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    c.save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
