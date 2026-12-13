#!/usr/bin/env python3
"""The Cat Is Innocent.

A saintly orange tabby sits primly with eyes serenely closed and paws
neatly together -- while its own tail tip is still hooked through the
string of five plump sausages it has dragged across the floor.

Pure Python standard library only: a small supersampling rasterizer
(drawn at 2048x2048, box-downsampled to 1024x1024) plus a PNG encoder
built on zlib/struct. No network, no Pillow, no text in the image.
"""

import math
import os
import struct
import zlib

SS = 2                      # supersampling factor
W = H = 1024                # final size
SW, SH = W * SS, H * SS     # supersampled canvas

# Palette: bold flat shapes, high contrast, warm and simple.
WALL = (246, 231, 200)      # warm cream
FLOOR = (46, 107, 98)       # deep teal floor band
FLOOR_LINE = (34, 84, 77)
RUG = (196, 74, 58)         # muted red rug
RUG_RING = (232, 178, 106)
SHADOW = (30, 74, 68)
INK = (62, 36, 22)          # dark brown outlines
ORANGE = (242, 140, 40)     # tabby coat
ORANGE_DARK = (201, 102, 24)
CREAM = (255, 240, 214)     # muzzle / belly / paws
PINK = (244, 150, 160)
SAUSAGE = (176, 44, 38)
SAUSAGE_DARK = (128, 30, 28)
SAUSAGE_HI = (232, 120, 96)
STRING = (90, 60, 36)

buf = bytearray(SW * SH * 3)


def put(x, y, color):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(color)


def fill_rect(x0, y0, x1, y1, color):
    x0, y0 = max(0, int(x0 * SS)), max(0, int(y0 * SS))
    x1, y1 = min(SW, int(x1 * SS)), min(SH, int(y1 * SS))
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * SW + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    x0, x1 = int(cx - rx), int(cx + rx) + 1
    y0, y1 = int(cy - ry), int(cy + ry) + 1
    for y in range(max(0, y0), min(SH, y1)):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        span = rx * math.sqrt(1 - dy * dy)
        xa, xb = max(0, int(cx - span)), min(SW, int(cx + span) + 1)
        i = (y * SW + xa) * 3
        buf[i:i + (xb - xa) * 3] = bytes(color) * (xb - xa)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(SH, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1):
        nodes = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                nodes.append(x1 + (y - yy1) / (yy2 - yy1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = max(0, int(nodes[i])), min(SW, int(nodes[i + 1]) + 1)
            j = (y * SW + xa) * 3
            buf[j:j + (xb - xa) * 3] = bytes(color) * (xb - xa)


def capsule(x1, y1, x2, y2, radius, color):
    """Thick line segment with round caps (distance-to-segment test)."""
    x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, radius * SS
    xa, xb = max(0, int(min(x1, x2) - r)), min(SW, int(max(x1, x2) + r) + 1)
    ya, yb = max(0, int(min(y1, y2) - r)), min(SH, int(max(y1, y2) + r) + 1)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    col = bytes(color)
    for y in range(ya, yb):
        base = y * SW * 3
        for x in range(xa, xb):
            t = ((x - x1) * dx + (y - y1) * dy) / length2
            t = 0.0 if t < 0 else (1.0 if t > 1 else t)
            px, py = x1 + t * dx - x, y1 + t * dy - y
            if px * px + py * py <= r * r:
                i = base + x * 3
                buf[i:i + 3] = col


def polyline(points, radius, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        capsule(x1, y1, x2, y2, radius, color)
    for x, y in points:
        ellipse(x, y, radius, radius, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, radius, color, steps=40):
    pts = []
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, radius, color)


def outlined_ellipse(cx, cy, rx, ry, fill, outline=INK, width=7):
    ellipse(cx, cy, rx + width, ry + width, outline)
    ellipse(cx, cy, rx, ry, fill)


def sausage(cx, cy, angle_deg, length=178, width=80):
    """One plump sausage: dark casing outline, red body, glossy highlight,
    and a little tied nub at each end where the string passes through."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    hx, hy = ux * (length / 2 - width / 2), uy * (length / 2 - width / 2)
    # tied nubs
    for s in (-1, 1):
        nx, ny = cx + s * ux * (length / 2 + 4), cy + s * uy * (length / 2 + 4)
        ellipse(nx, ny, 13, 13, SAUSAGE_DARK)
    capsule(cx - hx, cy - hy, cx + hx, cy + hy, width / 2 + 6, INK)
    capsule(cx - hx, cy - hy, cx + hx, cy + hy, width / 2, SAUSAGE)
    # shading along the lower edge and a highlight along the upper edge
    px, py = -uy, ux  # perpendicular
    capsule(cx - hx * 0.8 + px * width * 0.26, cy - hy * 0.8 + py * width * 0.26,
            cx + hx * 0.8 + px * width * 0.26, cy + hy * 0.8 + py * width * 0.26,
            9, SAUSAGE_DARK)
    capsule(cx - hx * 0.72 - px * width * 0.22, cy - hy * 0.72 - py * width * 0.22,
            cx + hx * 0.72 - px * width * 0.22, cy + hy * 0.72 - py * width * 0.22,
            10, SAUSAGE_HI)


def draw():
    # --- room: warm cream wall, deep teal floor, oval rug -------------
    fill_rect(0, 0, W, H, WALL)
    fill_rect(0, 742, W, H, FLOOR)
    fill_rect(0, 742, W, 756, FLOOR_LINE)
    ellipse(512, 880, 470, 118, RUG)
    ellipse(512, 880, 420, 96, RUG_RING)
    ellipse(512, 880, 372, 76, RUG)
    ellipse(512, 838, 330, 52, SHADOW)          # soft contact shadow

    # --- the evidence: a string of five plump sausages ----------------
    # Trailing in a gentle arc across the floor, in front of the rug,
    # passing behind the cat's paws. String first, sausages over it.
    centers = [(128, 902, -14), (322, 928, 10), (512, 940, -8),
               (702, 928, 12), (892, 900, -16)]
    string_pts = [(36, 878)] + [(c[0], c[1]) for c in centers] + [(982, 872)]
    polyline(string_pts, 5, STRING)
    for cx, cy, ang in centers:
        sausage(cx, cy, ang)

    # --- tail: curls around the cat's right side, tip hooked through --
    # the string between the fourth and fifth sausages.
    tail = [(700, 700), (792, 716), (848, 772), (852, 838),
            (820, 884), (782, 892), (766, 862), (790, 838)]
    polyline(tail, 34, INK)
    polyline(tail, 27, ORANGE)
    # tabby rings on the tail
    for (x, y) in [(806, 724), (850, 800), (838, 866)]:
        ellipse(x, y, 27, 15, ORANGE_DARK)
    polyline(tail[-3:], 27, ORANGE)             # restore the hooked tip
    ellipse(790, 838, 27, 27, ORANGE)
    # string loop visibly threaded around the tail tip
    arc(796, 884, 34, 22, 200, 520, 5, STRING)

    # --- body: big prim pear, sitting upright --------------------------
    outlined_ellipse(512, 628, 272, 252, ORANGE)
    # haunches
    outlined_ellipse(292, 742, 104, 116, ORANGE)
    outlined_ellipse(732, 742, 104, 116, ORANGE)
    # cream belly
    ellipse(512, 676, 150, 176, CREAM)
    # tabby stripes on the flanks: short diagonal dashes hugging the body
    for s in (-1, 1):
        for dy in (-84, -14, 56):
            capsule(512 + s * 252, 612 + dy, 512 + s * 196, 640 + dy,
                    11, ORANGE_DARK)
    # front legs, straight and proper, paws neatly together
    for s in (-1, 1):
        capsule(512 + s * 62, 640, 512 + s * 62, 806, 44, INK)
        capsule(512 + s * 62, 640, 512 + s * 62, 806, 37, ORANGE)
        outlined_ellipse(512 + s * 62, 826, 58, 40, CREAM)
        for t in (-22, 0, 22):                   # toe lines
            capsule(512 + s * 62 + t, 806, 512 + s * 62 + t, 838, 4, INK)

    # Tail wrapped around the right haunch, drawn in front so the joke
    # is unmissable: it ends in a clear loop hooked through the sausage
    # string between the fourth and fifth sausages.
    wrap = [(776, 618), (812, 672), (844, 732), (862, 800),
            (846, 858), (806, 882), (770, 868), (762, 832), (788, 812)]
    polyline(wrap, 30, INK)
    polyline(wrap, 23, ORANGE)
    for (x, y) in [(838, 752), (856, 820)]:
        ellipse(x, y, 13, 22, ORANGE_DARK)
    polyline(wrap[-3:], 23, ORANGE)              # clean hooked tip
    arc(800, 878, 40, 20, 15, 195, 6, STRING)    # string threaded on tip

    # --- head: chin up, eyes serenely closed ---------------------------
    # ears (behind the head disc)
    for s in (-1, 1):
        polygon([(512 + s * 62, 196), (512 + s * 196, 58),
                 (512 + s * 212, 238)], INK)
        polygon([(512 + s * 78, 192), (512 + s * 182, 92),
                 (512 + s * 192, 224)], ORANGE)
        polygon([(512 + s * 104, 184), (512 + s * 168, 122),
                 (512 + s * 172, 206)], PINK)
    outlined_ellipse(512, 348, 216, 196, ORANGE)
    # forehead tabby stripes
    for dx, tilt in ((-72, -14), (0, 0), (72, 14)):
        capsule(512 + dx, 176, 512 + dx + tilt, 238, 12, ORANGE_DARK)
    # cheek stripes
    for s in (-1, 1):
        capsule(512 + s * 196, 380, 512 + s * 138, 396, 10, ORANGE_DARK)
        capsule(512 + s * 192, 428, 512 + s * 140, 434, 10, ORANGE_DARK)
    # cream muzzle
    ellipse(512, 448, 118, 82, CREAM)
    # blush: the picture of innocence
    ellipse(356, 448, 42, 26, PINK)
    ellipse(668, 448, 42, 26, PINK)
    # closed, saintly eyes: calm downward curves with tiny lashes
    for s in (-1, 1):
        arc(512 + s * 96, 356, 52, 34, 15, 165, 9, INK)
        capsule(512 + s * 146, 372, 512 + s * 162, 386, 6, INK)
    # nose and a small, smug mouth
    polygon([(488, 424), (536, 424), (512, 452)], PINK)
    arc(488, 452, 24, 18, 0, 150, 6, INK, steps=24)
    arc(536, 452, 24, 18, 30, 180, 6, INK, steps=24)
    # whiskers
    for s in (-1, 1):
        for dy, tilt in ((-16, -22), (6, 0), (28, 22)):
            capsule(512 + s * 96, 446 + dy, 512 + s * 248, 446 + dy + tilt,
                    5, INK)


def downsample():
    """Box-downsample the supersampled buffer to 1024x1024 RGB rows."""
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        top = (2 * y) * SW * 3
        bot = (2 * y + 1) * SW * 3
        for x in range(W):
            i = top + 2 * x * 3
            j = bot + 2 * x * 3
            o = x * 3
            row[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) // 4
            row[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) // 4
            row[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) // 4
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + r for r in rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rows = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        size = write_png(path, rows)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        size = write_png(path, rows)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    main()
