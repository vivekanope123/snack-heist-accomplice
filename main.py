"""The Accomplice: a wordless snack-heist sight gag, drawn in code.

Gate (kit RULES.txt): main.py writes /output/entry.png, a whole PNG
of at most 1 MiB and 1024x1024. Judge brief, in order: a clueless
guard dog enthusiastically helping a tiny intruder raid snacks from
a kitchen counter, wordless; the gag readable at a glance, the dog's
misplaced pride and the thief's sneaky success; exaggerated faces
and poses; original characters; one clean uncluttered frame.

The gag in one frame: the guard dog, cap askew and badge shining,
rears up beaming and tips the whole cookie jar over the raccoon on
the counter like a waiter pouring champagne, tail wagging in motion
arcs, while the raccoon sits in the cookie fall with bulging cheeks
hugging an armful, its sack already overflowing. Standard library
only: a tiny rasteriser (ellipses, polygons, thick segments) over a
bytearray, encoded as a PNG with zlib.
"""

import math
import os
import struct
import zlib

W = H = 1024
INK = (58, 36, 28)
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = (y * W + max(0, x0)) * 3
        px[row:row + (min(W, x1) - max(0, x0)) * 3] = bytes(c) * (
            min(W, x1) - max(0, x0))


def ellipse(cx, cy, rx, ry, c, rot=0.0, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK, rot)
    # Scanline form: each row of a rotated ellipse is one interval,
    # solved from the quadratic instead of testing every pixel.
    co, si = math.cos(rot), math.sin(rot)
    reach = int(math.hypot(rx, ry)) + 2
    a = (co / rx) ** 2 + (si / ry) ** 2
    for y in range(int(cy - reach), int(cy + reach) + 1):
        if not 0 <= y < H:
            continue
        dy = y - cy
        b = 2 * dy * co * si * (1 / rx ** 2 - 1 / ry ** 2)
        cc = dy * dy * ((si / rx) ** 2 + (co / ry) ** 2) - 1
        disc = b * b - 4 * a * cc
        if disc < 0:
            continue
        root = math.sqrt(disc)
        x0 = max(0, int(cx + (-b - root) / (2 * a)))
        x1 = min(W - 1, int(cx + (-b + root) / (2 * a)))
        if x1 >= x0:
            row = (y * W + x0) * 3
            px[row:row + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def poly(points, c, outline=0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                put(x, y, c)
    if outline:
        for a, b in zip(points, points[1:] + points[:1]):
            seg(a[0], a[1], b[0], b[1], outline, INK)


def seg(x1, y1, x2, y2, width, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, c)


def arc(cx, cy, r, a0, a1, width, c):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            seg(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


def cookie(cx, cy, r):
    ellipse(cx, cy, r, r * 0.92, (196, 132, 66), outline=5)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.25),
                   (-0.5, 0.35), (0.55, 0.3)):
        ellipse(cx + dx * r, cy + dy * r, r * 0.16, r * 0.16,
                (92, 52, 30))


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, c, outline=4)


def scene():
    # Kitchen: warm wall, floor, night window, cabinets.
    rect(0, 0, W, H, (250, 226, 178))
    rect(0, 880, W, H, (176, 118, 78))
    for x in range(0, W, 128):
        seg(x, 880, x - 60, H, 5, (146, 94, 58))
    rect(716, 64, 972, 330, (38, 52, 96))
    poly([(716, 64), (972, 64), (972, 330), (716, 330)], (38, 52, 96),
         outline=10)
    ellipse(884, 140, 44, 44, (252, 240, 190))
    ellipse(862, 128, 40, 40, (38, 52, 96))
    for sx, sy in ((760, 110), (800, 210), (756, 280), (930, 250),
                   (900, 300)):
        star(sx, sy, 10, (252, 240, 190))
    seg(844, 64, 844, 330, 10, INK)
    seg(716, 197, 972, 197, 10, INK)
    rect(40, 70, 470, 250, (116, 158, 140))
    for x in (40, 183, 326, 470):
        seg(x, 70, x, 250, 8, INK)
    seg(40, 70, 470, 70, 8, INK)
    seg(40, 250, 470, 250, 8, INK)
    for x in (160, 303, 446):
        ellipse(x, 160, 9, 9, (240, 200, 90), outline=3)

    # Counter the raccoon raids, cabinets below.
    rect(452, 618, W, 656, (240, 214, 170))
    seg(452, 618, W, 618, 9, INK)
    seg(452, 656, W, 656, 9, INK)
    rect(470, 656, W, 884, (116, 158, 140))
    for x in (470, 650, 830, 1006):
        seg(x, 656, x, 884, 8, INK)
    for x in (560, 740, 918):
        seg(x - 34, 700, x + 34, 700, 10, (240, 200, 90))

    # Snack props on the counter: cheese, donut stack, banana.
    poly([(486, 618), (566, 618), (486, 566)], (250, 196, 64),
         outline=6)
    for hx, hy, hr in ((512, 600, 11), (532, 606, 8), (500, 584, 7)):
        ellipse(hx, hy, hr, hr, (232, 168, 44))
    arc(620, 560, 52, 0.25, 2.5, 17, (250, 214, 64))
    arc(620, 560, 52, 0.25, 2.5, 5, INK)

    # Overflowing sack beside the raccoon.
    poly([(884, 618), (896, 512), (930, 478), (972, 512),
          (984, 618)], (150, 104, 66), outline=7)
    seg(896, 516, 972, 516, 12, (110, 72, 42))
    cookie(918, 492, 30)
    cookie(954, 500, 26)
    cookie(936, 466, 24)

    # ---- The dog: rearing up, beaming, tail wagging ----
    gold, cream, dark = (232, 168, 88), (252, 232, 196), (196, 128, 60)
    # Wagging tail with motion arcs, clear of the body.
    seg(216, 712, 122, 652, 58, INK)
    seg(216, 712, 122, 652, 44, gold)
    seg(122, 652, 78, 566, 52, INK)
    seg(122, 652, 78, 566, 38, gold)
    ellipse(74, 556, 30, 28, cream, outline=6)
    for r in (176, 214):
        arc(216, 712, r, -2.75, -2.05, 9, (196, 128, 60))
    # Hind legs and feet planted proudly.
    seg(268, 760, 238, 900, 74, gold)
    seg(402, 760, 438, 900, 74, gold)
    ellipse(232, 918, 66, 30, gold, outline=7)
    ellipse(452, 918, 66, 30, gold, outline=7)
    for tx in (196, 232, 268, 416, 452, 488):
        seg(tx, 900, tx, 928, 6, INK)
    # Body leaning toward the counter, cream belly.
    ellipse(338, 640, 158, 228, gold, rot=0.22, outline=8)
    ellipse(376, 672, 104, 172, cream, rot=0.22)
    # Front legs reaching up to tip the jar.
    seg(430, 540, 556, 386, 62, gold)
    seg(446, 616, 592, 448, 62, gold)
    ellipse(562, 380, 42, 34, gold, rot=-0.5, outline=7)
    ellipse(598, 446, 42, 34, gold, rot=-0.5, outline=7)
    # Collar with a shining guard badge.
    arc(352, 452, 118, 0.35, 2.75, 30, (206, 64, 64))
    star(438, 528, 34, (252, 206, 64))
    # Head: huge, dopey, delighted.
    ellipse(352, 330, 158, 142, gold, outline=8)
    ellipse(214, 316, 52, 118, dark, rot=0.35, outline=7)   # ear
    ellipse(492, 300, 46, 100, dark, rot=-0.4, outline=7)   # ear
    ellipse(408, 392, 104, 74, cream, outline=6)            # muzzle
    ellipse(452, 356, 38, 28, (70, 44, 40), outline=5)      # nose
    ellipse(440, 346, 12, 8, (255, 255, 255))
    # Big proud grin, tongue lolling from the corner.
    arc(392, 398, 62, 0.25, 2.75, 13, INK)
    ellipse(448, 452, 28, 42, (244, 130, 150), rot=0.25, outline=6)
    seg(448, 422, 456, 480, 5, (206, 96, 118))
    # Eyes wide with pride, looking at the raccoon; raised brows.
    for ex in (318, 414):
        ellipse(ex, 300, 27, 32, (255, 255, 255), outline=6)
        ellipse(ex + 10, 304, 13, 15, INK)
        ellipse(ex + 15, 297, 5, 5, (255, 255, 255))
    arc(318, 258, 36, 3.5, 5.9, 10, INK)
    arc(414, 258, 36, 3.5, 5.9, 10, INK)
    ellipse(262, 384, 30, 18, (244, 160, 130))              # blush
    # Guard cap, worn at a proud tilt.
    poly([(252, 238), (286, 150), (430, 128), (478, 214),
          (470, 246), (262, 268)], (44, 64, 120), outline=7)
    ellipse(478, 232, 74, 20, (32, 48, 96), rot=0.18, outline=6)
    star(362, 192, 26, (252, 206, 64))

    # ---- Cookie jar, tipped like champagne over the raccoon ----
    poly([(512, 306), (638, 248), (706, 392), (580, 452)],
         (196, 228, 238), outline=8)
    cookie(578, 356, 36)
    cookie(624, 316, 30)
    cookie(612, 402, 28)
    ellipse(672, 320, 74, 30, (226, 244, 250), rot=1.12, outline=7)
    ellipse(672, 320, 52, 18, (150, 200, 220), rot=1.12)
    # Cookies pouring in an arc onto the raccoon.
    for cx, cy, r in ((706, 392, 30), (736, 444, 27), (692, 486, 24),
                      (724, 332, 24), (806, 512, 22), (664, 540, 22)):
        cookie(cx, cy, r)

    # ---- The raccoon: tiny, stuffed, thoroughly pleased ----
    grey, lgrey = (128, 132, 142), (206, 210, 218)
    # Striped tail curling up behind.
    arc(848, 584, 58, -1.2, 1.1, 48, grey)
    for a in (-0.8, -0.25, 0.3, 0.8):
        tx, ty = 848 + 58 * math.cos(a), 584 + 58 * math.sin(a)
        seg(tx - 14, ty - 20, tx + 14, ty + 20, 15, (70, 74, 84))
    ellipse(782, 548, 84, 76, grey, outline=8)              # body
    ellipse(772, 566, 54, 52, lgrey)                        # belly
    ellipse(712, 606, 40, 20, grey, outline=6)              # feet
    ellipse(836, 606, 40, 20, grey, outline=6)
    # Arms hugging an armful of cookies to its chest.
    cookie(742, 520, 34)
    cookie(792, 512, 30)
    cookie(766, 486, 27)
    seg(716, 540, 752, 500, 34, grey)
    seg(830, 540, 796, 500, 34, grey)
    ellipse(752, 498, 20, 16, (70, 74, 84), outline=5)
    ellipse(796, 498, 20, 16, (70, 74, 84), outline=5)
    # Head with mask, bulging cheeks, cookie in mouth.
    ellipse(776, 402, 86, 74, grey, outline=8)
    poly([(716, 356), (700, 300), (756, 330)], grey, outline=6)
    poly([(820, 348), (852, 298), (862, 360)], grey, outline=6)
    ellipse(724, 330, 15, 20, (244, 170, 180), rot=0.4)
    ellipse(844, 330, 15, 20, (244, 170, 180), rot=-0.4)
    ellipse(776, 396, 82, 40, (62, 66, 78))                 # mask
    ellipse(712, 452, 42, 36, lgrey, outline=6)             # cheek
    ellipse(842, 452, 42, 36, lgrey, outline=6)             # cheek
    ellipse(776, 452, 44, 34, lgrey, outline=5)             # muzzle
    ellipse(776, 430, 17, 12, (40, 36, 40))                  # nose
    cookie(776, 486, 30)                                    # in mouth
    for ex in (740, 814):                                   # smug eyes
        arc(ex, 398, 17, 3.4, 6.0, 8, (255, 255, 255))
    arc(740, 362, 20, 3.6, 5.8, 7, INK)
    arc(814, 362, 20, 3.6, 5.8, 7, INK)
    ellipse(700, 430, 20, 13, (244, 160, 150))
    ellipse(854, 430, 20, 13, (244, 160, 150))
    # Crumbs and a dropped cookie on the counter.
    cookie(668, 600, 24)
    for cx, cy in ((700, 612), (820, 614), (880, 606), (640, 610)):
        ellipse(cx, cy, 6, 5, (196, 132, 66))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1_048_576, len(png)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    target = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                          "entry.png")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    write_png(target)


if __name__ == "__main__":
    main()
