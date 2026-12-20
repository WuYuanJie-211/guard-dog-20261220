#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist - wordless 1024x1024 entry.

Standard library only. Renders a flat sticker-style scene with a small
rasterizer at 2x supersampling, downscales, and writes a PNG.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
SW = W * SS
SH = W * SS

OUT = (45, 35, 32)
WALL = (250, 235, 207)
TILE = (241, 221, 184)
COUNTER = (192, 133, 80)
CABINET = (31, 95, 99)
CAB_DARK = (24, 74, 78)
FLOOR = (200, 154, 103)
DOG = (246, 174, 69)
MUZZLE = (255, 227, 166)
EAR = (216, 134, 42)
RED = (226, 75, 51)
BRASS = (245, 197, 66)
RAC = (140, 151, 166)
MASK = (46, 53, 64)
RMUZ = (237, 240, 244)
RING = (94, 104, 117)
PINK = (240, 139, 168)
GLASS = (205, 232, 245)
COOKIE = (222, 184, 120)
CHIP = (107, 72, 40)
TONGUE = (242, 130, 150)
WHITE = (255, 255, 255)
MOUTH = (90, 45, 40)
BLUSH = (245, 160, 140)
DOUGH = (235, 200, 150)

buf = bytearray(SW * SH * 3)


def _set(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def _blend(x, y, c, a):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def fill_rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    for y in range(max(0, y0), min(SH, y1)):
        base = y * SW * 3
        for x in range(max(0, x0), min(SW, x1)):
            i = base + x * 3
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]


def fill_ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    x0, x1 = int(cx - rx), int(cx + rx)
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(max(0, y0), min(SH, y1 + 1)):
        dy = (y - cy) / ry if ry else 0
        if dy * dy > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        xa, xb = int(cx - dx), int(cx + dx)
        base = y * SW * 3
        for x in range(max(0, xa), min(SW, xb + 1)):
            i = base + x * 3
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]


def blend_ellipse(cx, cy, rx, ry, c, a):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    x0, x1 = int(cx - rx), int(cx + rx)
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(max(0, y0), min(SH, y1 + 1)):
        dy = (y - cy) / ry if ry else 0
        if dy * dy > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        xa, xb = int(cx - dx), int(cx + dx)
        for x in range(max(0, xa), min(SW, xb + 1)):
            _blend(x, y, c, a)


def oellipse(cx, cy, rx, ry, c, o=6):
    fill_ellipse(cx, cy, rx + o, ry + o, OUT)
    fill_ellipse(cx, cy, rx, ry, c)


def ocircle(cx, cy, r, c, o=6):
    oellipse(cx, cy, r, r, c, o)


def fill_poly(pts, c):
    sp = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in sp]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(sp)
    for y in range(max(0, y0), min(SH, y1 + 1)):
        xs = []
        for i in range(n):
            x1, yy1 = sp[i]
            x2, yy2 = sp[(i + 1) % n]
            if yy1 == yy2:
                continue
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa, xb = int(xs[k]), int(xs[k + 1])
            base = y * SW * 3
            for x in range(max(0, xa), min(SW, xb + 1)):
                i = base + x * 3
                buf[i] = c[0]
                buf[i + 1] = c[1]
                buf[i + 2] = c[2]


def thick_line(x0, y0, x1, y1, w, c):
    x0, y0, x1, y1, w = x0 * SS, y0 * SS, x1 * SS, y1 * SS, w * SS
    r = w / 2
    xa, xb = int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 1)
    ya, yb = int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 1)
    dx, dy = x1 - x0, y1 - y0
    ln2 = dx * dx + dy * dy or 1
    for y in range(max(0, ya), min(SH, yb + 1)):
        for x in range(max(0, xa), min(SW, xb + 1)):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / ln2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                _set(x, y, c)


def oline(x0, y0, x1, y1, w, c, o=6):
    thick_line(x0, y0, x1, y1, w + 2 * o, OUT)
    thick_line(x0, y0, x1, y1, w, c)


def polyline(pts, w, c):
    for i in range(len(pts) - 1):
        thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c)


def opolyline(pts, w, c, o=6):
    polyline(pts, w + 2 * o, OUT)
    polyline(pts, w, c)


def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [
        (cx + rx * math.cos(a0 + (a1 - a0) * i / n),
         cy + ry * math.sin(a0 + (a1 - a0) * i / n))
        for i in range(n + 1)
    ]


def rounded_rect(x0, y0, x1, y1, r, c, o=6):
    fill_rect(x0 + r, y0 - o, x1 - r, y1 + o, OUT)
    fill_rect(x0 - o, y0 + r, x1 + o, y1 - r, OUT)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_ellipse(cx, cy, r + o, r + o, OUT)
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_ellipse(cx, cy, r, r, c)


def cookie(cx, cy, r, seed=1):
    ocircle(cx, cy, r, COOKIE, 5)
    # deterministic per-cookie chip scatter (LCG on the seed, no runtime RNG)
    s = (seed * 2654435761 + 97) & 0xFFFFFFFF

    def nxt():
        nonlocal s
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        return s / 4294967296.0

    n = 5 + int(nxt() * 3)
    for _ in range(n):
        ang = nxt() * 2 * math.pi
        dist = (0.12 + 0.48 * nxt()) * r
        cr = r * (0.10 + 0.09 * nxt())
        fill_ellipse(cx + dist * math.cos(ang), cy + dist * math.sin(ang),
                     cr, cr * (0.8 + 0.35 * nxt()), CHIP)


def draw():
    # room
    fill_rect(0, 0, W, 901, WALL)
    fill_rect(0, 901, W, W, FLOOR)
    # backsplash tile band, raised to y=300, low contrast; raccoon head
    # (x<=604) stays against clean wall, so the band starts at x=610
    fill_rect(610, 300, W, 570, TILE)
    for gx in (780, 950):
        fill_rect(gx - 4, 300, gx + 4, 570, WALL)
    fill_rect(610, 431, W, 439, WALL)
    # window upper left: cream frame, pale-blue glass, cross mullion, swag
    fill_rect(89, 64, 391, 366, OUT)
    fill_rect(95, 70, 385, 360, MUZZLE)
    fill_rect(119, 94, 361, 336, GLASS)
    fill_rect(233, 94, 247, 336, MUZZLE)
    fill_rect(119, 208, 361, 222, MUZZLE)
    swag = [(119, 94), (361, 94)]
    swag += [(361 - 242 * i / 16, 106 + 46 * math.sin(math.pi * i / 16))
             for i in range(17)]
    fill_poly(swag, MUZZLE)
    polyline(swag[2:], 10, OUT)
    fold = [(361 - 242 * i / 16, 122 + 40 * math.sin(math.pi * i / 16))
            for i in range(17)]
    polyline(fold, 7, OUT)
    fill_rect(74, 354, 406, 386, OUT)
    fill_rect(80, 360, 400, 380, COUNTER)
    # wall clock upper right: wood rim, cream face, 10:10, tick dots only
    ocircle(825, 170, 70, COUNTER, 6)
    fill_ellipse(825, 170, 56, 56, MUZZLE)
    for k in range(12):
        ta = k * math.pi / 6
        fill_ellipse(825 + 44 * math.cos(ta), 170 + 44 * math.sin(ta),
                     5, 5, MASK)
    thick_line(825, 170, 825 + 30 * math.cos(3.75), 170 + 30 * math.sin(3.75),
               10, OUT)
    thick_line(825, 170, 825 + 42 * math.cos(-0.52), 170 + 42 * math.sin(-0.52),
               8, OUT)
    fill_ellipse(825, 170, 6, 6, OUT)
    # cabinet + counter
    fill_rect(655, 620, W, 901, CABINET)
    fill_rect(685, 655, 825, 865, CAB_DARK)
    fill_rect(855, 655, 995, 865, CAB_DARK)
    fill_rect(690, 660, 820, 860, CABINET)
    fill_rect(860, 660, 990, 860, CABINET)
    fill_ellipse(800, 760, 9, 9, BRASS)
    fill_ellipse(880, 760, 9, 9, BRASS)
    fill_rect(600, 570, W, 625, OUT)
    fill_rect(600, 576, W, 619, COUNTER)
    thick_line(0, 901, W, 901, 7, OUT)
    # soft shadows
    blend_ellipse(470, 885, 270, 26, (120, 85, 50), 0.35)
    blend_ellipse(795, 600, 95, 12, (90, 60, 35), 0.30)

    # dog tail raised in front of the cabinet, wag arcs hugging its tip
    opolyline([(706, 786), (726, 758), (748, 712), (761, 678), (765, 662)],
              44, DOG, 6)
    polyline(arc_pts(766, 682, 31, 44, -0.62, 0.62), 12, OUT)
    polyline(arc_pts(768, 682, 66, 76, -0.55, 0.55), 12, OUT)

    # dog body prone: smooth blob, back dips under raccoon weight
    body = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        px = 468 + 252 * math.cos(a)
        py = 768 + 116 * math.sin(a)
        if math.sin(a) < -0.55:
            py += 14 * math.exp(-((px - 528) / 70) ** 2)
        body.append((px, py))
    fill_poly(body, DOG)
    polyline(body + [body[0]], 12, OUT)
    fill_poly(body, DOG)
    # neck joining head to body (fill only, seamless with body)
    fill_ellipse(298, 682, 74, 62, DOG)
    # front paw stretched forward, back paw
    oellipse(255, 862, 62, 24, DOG, 6)
    oellipse(648, 864, 58, 23, DOG, 6)
    polyline(arc_pts(238, 862, 7, 10, 0.2 * math.pi, 0.8 * math.pi), 6, OUT)
    polyline(arc_pts(264, 862, 7, 10, 0.2 * math.pi, 0.8 * math.pi), 6, OUT)

    # raccoon tail: ONE continuous plump silhouette with a rounded tip,
    # sweeping down-left across the dog's gold flank; the dark rings are
    # bands clipped inside the single outline, never separate segments
    tail_c = [(508, 612), (482, 652), (458, 694), (438, 734),
              (420, 768), (408, 788)]

    def _catmull(pts, nseg=12):
        ext = [pts[0]] + pts + [pts[-1]]
        out = []
        for i in range(len(ext) - 3):
            p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
            for j in range(nseg):
                t = j / nseg
                t2 = t * t
                t3 = t2 * t
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                           + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                           + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                           + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                           + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                out.append((x, y))
        out.append(pts[-1])
        return out

    tc = _catmull(tail_c)
    tn = len(tc)

    def _tail_side(i, expand):
        x, y = tc[i]
        t = i / (tn - 1)
        hw = 24 - 10 * t + expand
        xa, ya = tc[max(0, i - 1)]
        xb, yb = tc[min(tn - 1, i + 1)]
        dx, dy = xb - xa, yb - ya
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        return (x + nx * hw, y + ny * hw), (x - nx * hw, y - ny * hw)

    def _tail_poly(expand):
        left = []
        right = []
        for i in range(tn):
            lpt, rpt = _tail_side(i, expand)
            left.append(lpt)
            right.append(rpt)
        ex, ey = tc[-1]
        xa, ya = tc[-3]
        dx, dy = ex - xa, ey - ya
        ln = math.hypot(dx, dy) or 1
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        hw = 14 + expand
        tip = []
        for k in range(9):
            a = math.pi * k / 8
            tip.append((ex + hw * (math.cos(a) * nx + math.sin(a) * ux),
                        ey + hw * (math.cos(a) * ny + math.sin(a) * uy)))
        return left + tip + right[::-1]

    fill_poly(_tail_poly(6), OUT)
    fill_poly(_tail_poly(0), RAC)

    def _tail_band(t0, t1):
        i0 = int(t0 * (tn - 1))
        i1 = int(t1 * (tn - 1))
        left = []
        right = []
        for i in range(i0, i1 + 1):
            lpt, rpt = _tail_side(i, 0)
            left.append(lpt)
            right.append(rpt)
        fill_poly(left + right[::-1], MASK)

    for band in ((0.30, 0.40), (0.50, 0.60), (0.68, 0.78), (0.85, 0.94)):
        _tail_band(*band)

    # cookie jar: glass body, cookies visible inside
    rounded_rect(745, 415, 890, 594, 30, GLASS, 6)
    cookie(800, 525, 33, seed=11)
    cookie(850, 548, 28, seed=23)
    cookie(822, 478, 27, seed=37)
    blend_ellipse(817, 505, 72, 89, GLASS, 0.28)
    polyline([(745, 445), (745, 564)], 11, OUT)
    polyline([(890, 445), (890, 564)], 11, OUT)
    polyline([(775, 594), (860, 594)], 11, OUT)
    polyline(arc_pts(817, 445, 72, 30, math.pi, 2 * math.pi), 11, OUT)
    polyline(arc_pts(817, 445, 72, 30, 0, math.pi), 9, OUT)

    # raccoon body on dog back
    blend_ellipse(525, 662, 62, 10, (120, 80, 30), 0.30)
    oellipse(525, 575, 60, 88, RAC, 6)
    oellipse(525, 600, 34, 52, RMUZ, 0)
    oellipse(495, 652, 20, 11, MASK, 4)
    oellipse(558, 652, 20, 11, MASK, 4)
    # arm reaching into jar: two segments with a dropped elbow bend
    opolyline([(565, 522), (638, 530), (718, 472), (760, 458)], 24, RAC, 5)
    ocircle(768, 460, 17, MASK, 4)
    # arm hugging cookie to chest
    cookie(502, 572, 32, seed=41)
    oline(488, 542, 500, 578, 20, RAC, 5)
    ocircle(504, 586, 13, MASK, 4)
    # raccoon head with rounded ears
    oellipse(482, 338, 21, 25, RAC, 5)
    oellipse(582, 338, 21, 25, RAC, 5)
    fill_ellipse(482, 342, 10, 13, RMUZ)
    fill_ellipse(582, 342, 10, 13, RMUZ)
    ocircle(532, 400, 72, RAC, 6)
    fill_ellipse(532, 395, 64, 30, MASK)
    fill_ellipse(503, 362, 11, 7, RMUZ)
    thick_line(550, 357, 573, 349, 11, RMUZ)
    for ecx, sgn in ((508, 1), (556, -1)):
        eye = []
        for i in range(17):
            t = i / 16
            exx = ecx - 22 + 44 * t
            eyy = 398 + 11 * math.sin(math.pi * t)
            if sgn > 0:
                eyy -= 4 * max(0.0, 1 - 2 * t)
            else:
                eyy -= 4 * max(0.0, 2 * t - 1)
            eye.append((exx, eyy))
        polyline(eye, 12, RMUZ)
    oellipse(532, 438, 37, 25, RMUZ, 0)
    fill_ellipse(532, 426, 10, 7, MASK)
    smirk = []
    for i in range(13):
        t = i / 12
        smirk.append((522 + 36 * t, 444 + 9 * math.sin(math.pi * t) - 7 * t * t))
    polyline(smirk, 6, OUT)
    fill_ellipse(560, 438, 6, 6, CHIP)

    # jar lid: domed, tilted with the raccoon side lifted
    lid = []
    for (lx, ly) in arc_pts(817, 432, 82, 40, math.pi, 2 * math.pi, 20):
        lid.append((lx, ly - (817 - lx) * 0.27))
    lid += [(899, 445), (735, 408)]
    fill_poly(lid, RED)
    polyline(lid + [lid[0]], 11, OUT)
    fill_poly(lid, RED)
    oellipse(825, 384, 14, 10, RED, 5)

    # loose + mid-air cookies, donut accent
    cookie(650, 570, 22, seed=53)
    cookie(665, 530, 16, seed=67)
    cookie(705, 500, 13, seed=71)
    ocircle(935, 558, 37, DOUGH, 6)
    fill_ellipse(935, 550, 33, 26, PINK)
    ocircle(935, 556, 13, WALL, 4)

    # dog head lifted, tilted up-right toward raccoon; far ear peeks
    # from behind the head's upper-right side (drawn first, head over it)
    oellipse(330, 542, 21, 40, EAR, 6)
    fill_ellipse(338, 550, 9, 22, (240, 190, 110))
    ocircle(205, 622, 133, DOG, 7)
    oellipse(112, 552, 40, 74, EAR, 6)
    fill_ellipse(112, 562, 20, 48, (240, 190, 110))
    # red collar band across the neck, under the jaw
    oline(300, 692, 348, 778, 28, RED, 6)
    oellipse(260, 690, 82, 56, MUZZLE, 0)
    # brass shield tag hanging from the collar (shape only)
    shield = [(338, 758), (368, 758), (368, 786), (353, 806), (338, 786)]
    fill_poly(shield, BRASS)
    polyline(shield + [shield[0]], 8, OUT)
    fill_poly(shield, BRASS)
    blend_ellipse(138, 676, 22, 13, BLUSH, 0.55)
    blend_ellipse(315, 696, 20, 12, BLUSH, 0.55)
    # grin: open mouth + tongue over lower lip, no teeth
    fill_ellipse(248, 726, 56, 38, MOUTH)
    polyline(arc_pts(248, 708, 56, 38, 0, math.pi), 8, OUT)
    oellipse(248, 760, 29, 22, TONGUE, 5)
    thick_line(248, 746, 248, 770, 5, (205, 95, 115))
    fill_ellipse(312, 648, 24, 17, MASK)
    fill_ellipse(305, 642, 8, 5, WHITE)
    # eyes looking up-right + raised brows
    for ex, ey in ((178, 596), (248, 590)):
        oellipse(ex, ey, 23, 27, WHITE, 6)
        fill_ellipse(ex + 7, ey - 8, 16, 16, MASK)
        fill_ellipse(ex + 12, ey - 13, 4, 4, WHITE)
    polyline(arc_pts(178, 556, 26, 12, 1.15 * math.pi, 1.85 * math.pi), 10, OUT)
    polyline(arc_pts(248, 550, 26, 12, 1.15 * math.pi, 1.85 * math.pi), 10, OUT)


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            r = g = b = 0
            for dy in (0, 1):
                base = ((y * 2 + dy) * SW + x * 2) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            i = (y * W + x) * 3
            out[i] = r // 4
            out[i + 1] = g // 4
            out[i + 2] = b // 4
    return out


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path, pixels):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        raw.extend(pixels[y * W * 3:(y + 1) * W * 3])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return png


def main():
    draw()
    pixels = downscale()
    out_path = os.environ.get("ENTRY_OUT", "/output/entry.png")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    png = write_png(out_path, pixels)
    with open(out_path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), "bad dimensions"
    assert len(data) <= 1024 * 1024, "PNG over 1 MiB"
    assert data == png, "readback mismatch"


if __name__ == "__main__":
    main()
