#!/usr/bin/env python3
"""The Cat Is Innocent: one picture, drawn with the standard library only.

A perfectly composed orange cat raises one paw as if swearing it did
nothing. The pads of that paw are bright magenta paint, and a trail of
magenta pawprints leads across the floor straight to where it sits.
No caption: the single clue carries the joke.
"""
import math
import os
import struct
import zlib

W, H, SS = 1200, 900, 2          # design canvas, in scene units
OUT_W, OUT_H = 1024, 768         # submitted image, inside the size gate
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

CREAM = (250, 238, 214)
WALL_DOT = (244, 224, 188)
FLOOR = (38, 122, 124)
FLOOR_DARK = (30, 102, 105)
BASEBOARD = (255, 251, 240)
ORANGE = (238, 138, 44)
ORANGE_DARK = (205, 102, 28)
ORANGE_LIGHT = (250, 172, 84)
CREAM_FUR = (255, 240, 214)
PINK = (244, 150, 160)
NOSE = (224, 96, 110)
MAGENTA = (214, 24, 132)
MAGENTA_DARK = (178, 14, 108)
INK = (46, 34, 30)
WHITE = (255, 255, 255)
GOLD = (244, 190, 64)
SHADOW = (24, 86, 90)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = [int(v * SS) for v in (x0, y0, x1, y1)]
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        if not 0 <= y < CH:
            continue
        dy = y - cy
        # solve the rotated-ellipse row span analytically
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * dy * cr * sr * (1 / rx ** 2 - 1 / ry ** 2)
        cc = dy * dy * ((sr / rx) ** 2 + (cr / ry) ** 2) - 1
        disc = b * b - 4 * a * cc
        if disc < 0:
            continue
        root = math.sqrt(disc)
        xa = int(cx + (-b - root) / (2 * a))
        xb = int(cx + (-b + root) / (2 * a))
        xa, xb = max(0, xa), min(CW - 1, xb)
        if xb < xa:
            continue
        i = (y * CW + xa) * 3
        n = (xb - xa + 1) * 3
        px[i:i + n] = bytes(c) * (xb - xa + 1)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def polygon(points, c):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = max(0, int(nodes[i])), min(CW - 1, int(nodes[i + 1]))
            if xb >= xa:
                j = (y * CW + xa) * 3
                px[j:j + (xb - xa + 1) * 3] = bytes(c) * (xb - xa + 1)


def capsule(x1, y1, x2, y2, r, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def arc(cx, cy, rx, ry, a0, a1, r, c):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 3))
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        circle(cx + rx * math.cos(t), cy + ry * math.sin(t), r, c)


def pawprint(cx, cy, size, angle, c):
    """One paint pawprint: a main pad with four toes, pointing along angle."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    x, y = place(0, size * 0.38)
    ellipse(x, y, size * 0.58, size * 0.42, c, rot=angle)
    for dx, dy, s in ((-0.82, -0.30, 0.27), (-0.30, -0.66, 0.30),
                      (0.30, -0.66, 0.30), (0.82, -0.30, 0.27)):
        x, y = place(dx * size, dy * size)
        ellipse(x, y, s * size, s * size * 1.25, c, rot=angle)


def scene():
    # Room: warm wall, teal floor, one baseboard line. Nothing else.
    rect(0, 0, W, H, CREAM)
    for gy in range(70, 620, 92):
        for gx in range(56 + (gy // 92 % 2) * 46, W, 92):
            circle(gx, gy, 7, WALL_DOT)
    rect(0, 636, W, 664, BASEBOARD)
    rect(0, 664, W, H, FLOOR)
    for i in range(6):
        rect(0, 700 + i * 38, W, 704 + i * 38, FLOOR_DARK)

    # The clue: a magenta pawprint trail from off-frame to the cat.
    trail = [(58, 852, 44), (178, 798, 46), (296, 844, 48),
             (408, 790, 50), (500, 826, 50)]
    for i, (x, y, s) in enumerate(trail):
        pawprint(x, y, s, -0.28 if i % 2 else 0.18, MAGENTA)

    # Soft shadow under the cat.
    ellipse(742, 842, 258, 40, SHADOW)

    # Tail curled neatly around the base, tip pointing at the last print.
    arc(742, 764, 238, 82, math.radians(8), math.radians(196), 30, ORANGE)
    arc(742, 764, 238, 82, math.radians(150), math.radians(196), 30, ORANGE_DARK)
    arc(742, 764, 238, 82, math.radians(96), math.radians(112), 30, ORANGE_DARK)

    # Sitting body: upright, prim, symmetrical.
    ellipse(742, 622, 196, 224, ORANGE)
    ellipse(742, 668, 118, 158, CREAM_FUR)
    for sx in (-1, 1):
        ellipse(742 + sx * 168, 716, 62, 104, ORANGE, rot=sx * 0.22)
        ellipse(742 + sx * 150, 806, 66, 34, ORANGE_LIGHT)

    # Front leg kept down, paw placed exactly and tidily.
    capsule(688, 640, 682, 796, 34, ORANGE)
    ellipse(682, 808, 44, 28, CREAM_FUR)
    for tx in (-18, 0, 18):
        capsule(682 + tx, 792, 682 + tx, 818, 3, ORANGE_DARK)

    # Head: round, calm, a little too calm.
    polygon([(596, 300), (612, 142), (706, 238)], ORANGE)
    polygon([(888, 300), (872, 142), (778, 238)], ORANGE)
    polygon([(622, 268), (630, 184), (678, 240)], PINK)
    polygon([(862, 268), (854, 184), (806, 240)], PINK)
    ellipse(742, 372, 196, 168, ORANGE)
    # Forehead stripes.
    for dx, ln in ((-58, 44), (0, 54), (58, 44)):
        capsule(742 + dx, 222, 742 + dx, 222 + ln, 10, ORANGE_DARK)
    # Cheek stripes.
    for sx in (-1, 1):
        capsule(742 + sx * 178, 392, 742 + sx * 132, 404, 9, ORANGE_DARK)
        capsule(742 + sx * 172, 436, 742 + sx * 130, 440, 9, ORANGE_DARK)
    ellipse(742, 452, 104, 76, CREAM_FUR)

    # Halo, tilted just slightly: innocence, overdone.
    arc(742, 128, 104, 26, 0, math.tau, 9, GOLD)

    # Big glossy eyes looking up and away from the evidence.
    for sx in (-1, 1):
        ex = 742 + sx * 78
        ellipse(ex, 368, 34, 42, WHITE)
        ellipse(ex - 8, 356, 21, 27, INK)
        circle(ex - 15, 344, 8, WHITE)
        circle(ex + 2, 368, 4, WHITE)
        arc(ex, 352, 38, 40, math.radians(195), math.radians(345), 6, INK)
    # Raised brows of pure surprise.
    arc(664, 306, 40, 20, math.radians(200), math.radians(340), 6, ORANGE_DARK)
    arc(820, 306, 40, 20, math.radians(200), math.radians(340), 6, ORANGE_DARK)

    # Nose and a small, serene mouth.
    polygon([(724, 430), (760, 430), (742, 452)], NOSE)
    arc(724, 452, 20, 14, math.radians(15), math.radians(150), 5, INK)
    arc(760, 452, 20, 14, math.radians(30), math.radians(165), 5, INK)
    # Whiskers, perfectly level.
    for sx in (-1, 1):
        for dy, tilt in ((-16, -10), (2, 0), (20, 10)):
            capsule(742 + sx * 74, 446 + dy, 742 + sx * 196, 446 + dy + tilt, 4, INK)
    # Rosy cheeks.
    ellipse(612, 448, 30, 18, PINK)
    ellipse(872, 448, 30, 18, PINK)

    # Raised foreleg, drawn last so nothing hides it: the oath. The paw
    # is held high beside the head, pads to the viewer, painted magenta
    # in exactly the colour of the trail on the floor.
    capsule(862, 606, 986, 500, 37, ORANGE)
    capsule(986, 500, 1012, 424, 35, ORANGE)
    ellipse(1018, 386, 64, 78, ORANGE, rot=-0.14)
    ellipse(1018, 416, 35, 29, MAGENTA, rot=-0.14)
    for dx, dy in ((-44, -40), (-16, -62), (16, -62), (44, -40)):
        ellipse(1018 + dx, 386 + dy, 15, 21, MAGENTA, rot=-0.14)
    ellipse(1004, 408, 12, 8, MAGENTA_DARK, rot=-0.4)


def downscale():
    """Area-average the supersampled canvas down to OUT_W x OUT_H."""
    out = bytearray(OUT_W * OUT_H * 3)
    x_ratio = CW / OUT_W
    y_ratio = CH / OUT_H
    for y in range(OUT_H):
        y0, y1 = int(y * y_ratio), int((y + 1) * y_ratio)
        for x in range(OUT_W):
            x0, x1 = int(x * x_ratio), int((x + 1) * x_ratio)
            count = (x1 - x0) * (y1 - y0)
            i = (y * OUT_W + x) * 3
            for ch in range(3):
                total = 0
                for sy in range(y0, y1):
                    base = (sy * CW + x0) * 3 + ch
                    for sx in range(x0, x1):
                        total += px[base + (sx - x0) * 3]
                out[i + ch] = total // count
    return bytes(out)


def write_png(path, raw):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    stride = OUT_W * 3
    scan = b"".join(b"\x00" + raw[y * stride:(y + 1) * stride]
                    for y in range(OUT_H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    raw = downscale()
    targets = ["entry.png"]
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        pass
    if os.path.isdir("/output"):
        targets.append("/output/entry.png")
    for target in targets:
        try:
            size = write_png(target, raw)
            print(f"wrote {target} {OUT_W}x{OUT_H} {size} bytes")
        except OSError as exc:
            print(f"could not write {target}: {exc}")


if __name__ == "__main__":
    main()
