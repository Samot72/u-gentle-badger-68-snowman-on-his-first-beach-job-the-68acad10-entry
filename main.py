#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Original 1024x1024 picture drawn with a small span rasterizer (stdlib only,
so it runs anywhere python3 does) at 2x supersampling, then box-downsampled
and written as a PNG to /output/entry.png (or ./entry.png locally).
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = 1024 * SS          # internal canvas width/height
OUT = 1024

buf = bytearray(W * W * 3)


def _span(y, x0, x1, color):
    if y < 0 or y >= W:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def S(v):
    return v * SS


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, cx - dx, cx + dx, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def poly(points, color):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, nodes[i], nodes[i + 1], color)


def thick_line(p1, p2, width, color):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    circle(x1, y1, width / 2, color)
    circle(x2, y2, width / 2, color)


def polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        thick_line(a, b, width, color)


def arc(cx, cy, rx, ry, a0, a1, width, color, steps=40):
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
            cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / steps)))
           for i in range(steps + 1)]
    polyline(pts, width, color)


def rrect(x0, y0, x1, y1, r, color):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], color)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        circle(cx, cy, r, color)


def drip(cx, top, length, w, color):
    """A hanging melt droplet: tapered neck, round bulb at the bottom."""
    poly([(cx - w * 0.32, top), (cx + w * 0.32, top),
          (cx + w * 0.5, top + length - w * 0.5),
          (cx - w * 0.5, top + length - w * 0.5)], color)
    circle(cx, top + length - w * 0.5, w * 0.5, color)


def gradient(y0, y1, c_top, c_bot):
    for y in range(int(S(y0)), int(S(y1))):
        t = (y - S(y0)) / max(1, S(y1) - S(y0))
        color = tuple(int(a + (b - a) * t) for a, b in zip(c_top, c_bot))
        _span(y, 0, W - 1, color)


# ---------------------------------------------------------------- palette
INK = (43, 78, 108)
SNOW = (253, 254, 255)
SNOW_SHADE = (196, 226, 244)
SNOW_DEEP = (158, 203, 232)
MELT = (168, 216, 242)
CARROT = (246, 128, 38)
CARROT_D = (222, 100, 24)
PINK = (250, 160, 175)
RED = (233, 74, 74)
RED_D = (198, 48, 56)
TEAL = (24, 158, 160)
TEAL_D = (16, 122, 130)
WOOD = (176, 118, 68)
WOOD_D = (140, 88, 46)
CONE = (226, 168, 96)
CONE_D = (196, 134, 66)
STICK = (110, 72, 40)

# ---------------------------------------------------------------- sky & sea
gradient(0, 430, (58, 178, 232), (168, 232, 248))
gradient(400, 640, (26, 148, 198), (92, 206, 222))
gradient(610, 1024, (252, 224, 164), (244, 194, 118))

# sun with rays, top right
for i in range(12):
    a = math.radians(i * 30 + 8)
    a2 = math.radians(i * 30 + 22)
    poly([(858 + 108 * math.cos(a), 148 + 108 * math.sin(a)),
          (858 + 168 * math.cos((a + a2) / 2), 148 + 168 * math.sin((a + a2) / 2)),
          (858 + 108 * math.cos(a2), 148 + 108 * math.sin(a2))], (255, 186, 54))
circle(858, 148, 112, (255, 222, 120))
circle(858, 148, 96, (255, 206, 62))
circle(830, 120, 30, (255, 228, 140))

# clouds
for cx, cy, s in [(185, 118, 1.0), (560, 82, 0.72), (700, 205, 0.55)]:
    for dx, dy, r in [(-70, 14, 42), (-24, -12, 56), (34, -6, 50), (78, 16, 38)]:
        circle(cx + dx * s, cy + dy * s, r * s, (255, 255, 255))
    ellipse(cx, cy + 26 * s, 105 * s, 30 * s, (255, 255, 255))

# seagulls
for cx, cy, s in [(330, 150, 1.0), (455, 105, 0.7), (120, 235, 0.8)]:
    arc(cx - 26 * s, cy, 28 * s, 16 * s, 200, 340, 6, INK, 16)
    arc(cx + 26 * s, cy, 28 * s, 16 * s, 200, 340, 6, INK, 16)

# sea sparkles + foam scallops at the shoreline
seed = 7
for _ in range(70):
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    x = 20 + seed % 984
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    y = 425 + seed % 180
    ellipse(x, y, 16 + seed % 22, 4, (196, 240, 250))
for i in range(18):
    circle(30 + i * 58, 618 + (10 if i % 2 else -4), 34, (255, 255, 255))
ellipse(512, 640, 560, 26, (255, 248, 228))

# little sailboat, left
poly([(96, 512), (196, 512), (176, 544), (116, 544)], RED_D)
thick_line((146, 512), (146, 428), 7, WOOD_D)
poly([(152, 436), (152, 504), (198, 504)], (255, 255, 255))
poly([(140, 448), (140, 504), (106, 504)], (255, 224, 150))

# sand speckles
for _ in range(160):
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    x = 15 + seed % 994
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    y = 665 + seed % 340
    circle(x, y, 3 + seed % 4, (232, 176, 102))

# ---------------------------------------------------------------- puddle
ellipse(398, 892, 272, 58, INK)
ellipse(398, 888, 264, 54, MELT)
ellipse(398, 884, 220, 42, (196, 232, 250))
for rx, ry in [(150, 26), (96, 17)]:
    ellipse(300, 890, rx, ry, (140, 200, 236))
    ellipse(300, 890, rx - 9, ry - 5, (196, 232, 250))
circle(648, 902, 13, MELT)
circle(700, 884, 9, MELT)
circle(140, 908, 11, MELT)

# ---------------------------------------------------------------- snowman
# waving left stick arm (behind body)
polyline([(262, 612), (176, 520), (138, 428)], 17, STICK)
for ex, ey in [(104, 392), (140, 382), (172, 402)]:
    thick_line((138, 428), (ex, ey), 11, STICK)

# body: outline, snow, belly shade, melt drips down the sides
ellipse(398, 668, 196, 222, INK)
ellipse(398, 668, 188, 214, SNOW)
ellipse(462, 724, 128, 158, SNOW_SHADE)
ellipse(438, 706, 118, 146, SNOW)
for cx, top, ln, w in [(232, 640, 120, 34), (566, 626, 96, 30), (268, 730, 92, 28)]:
    drip(cx, top, ln, w, SNOW)
    drip(cx, top, ln, w - 12, (240, 248, 255))

# head, tipped a little to his left as it softens
ellipse(424, 372, 158, 152, INK)
ellipse(424, 372, 150, 144, SNOW)
ellipse(486, 420, 92, 88, SNOW_SHADE)
ellipse(466, 404, 88, 84, SNOW)
# melt drips off the chin and cheek
drip(330, 478, 74, 30, SNOW)
drip(512, 462, 58, 26, SNOW)
circle(330, 566, 10, MELT)
circle(512, 534, 8, MELT)

# paper seller hat, sliding sideways
poly([(330, 272), (356, 176), (500, 150), (540, 262), (354, 318)], INK)
poly([(338, 266), (362, 184), (494, 160), (532, 258), (360, 308)], (255, 255, 255))
poly([(344, 282), (526, 240), (532, 258), (360, 308)], RED)
poly([(372, 196), (486, 174), (492, 196), (380, 220)], (255, 214, 214))
thick_line((400, 186), (412, 262), 6, (214, 232, 244))
thick_line((452, 176), (466, 252), 6, (214, 232, 244))

# face: brave grin, raised brows, drooping carrot
arc(356, 330, 34, 20, 195, 330, 9, INK, 20)
arc(474, 322, 34, 20, 210, 345, 9, INK, 20)
circle(360, 366, 17, INK)
circle(478, 360, 17, INK)
circle(366, 359, 6, (255, 255, 255))
circle(484, 353, 6, (255, 255, 255))
ellipse(318, 428, 34, 20, PINK)
ellipse(522, 414, 32, 19, PINK)
# carrot nose, wilting downward in the heat
poly([(414, 384), (520, 414), (566, 452), (516, 448), (410, 416)], INK)
poly([(416, 390), (514, 418), (552, 448), (514, 440), (414, 412)], CARROT)
thick_line((452, 404), (458, 424), 6, CARROT_D)
thick_line((492, 420), (498, 438), 6, CARROT_D)
drip(548, 452, 40, 16, MELT)
# open grin with tongue
poly([(336, 446), (392, 486), (452, 484), (486, 442),
      (452, 462), (392, 464), (352, 458)], (146, 44, 52))
ellipse(414, 478, 34, 14, (246, 120, 140))
arc(410, 438, 78, 52, 18, 162, 10, INK, 36)

# bow tie + apron
poly([(398, 528), (344, 502), (344, 556)], RED)
poly([(398, 528), (452, 502), (452, 556)], RED)
circle(398, 528, 17, RED_D)
thick_line((348, 540), (336, 606), 13, TEAL_D)   # apron neck straps
thick_line((450, 540), (462, 606), 13, TEAL_D)
poly([(316, 586), (482, 586), (512, 806), (286, 806)], INK)
poly([(324, 594), (474, 594), (502, 798), (296, 798)], TEAL)
poly([(324, 594), (474, 594), (478, 640), (320, 640)], (255, 255, 255))
for i in range(6):  # red stitching along the apron hem
    thick_line((312 + i * 32, 778), (330 + i * 32, 778), 6, (255, 214, 214))
rrect(362, 682, 436, 752, 12, TEAL_D)
rrect(370, 690, 428, 744, 10, (36, 178, 180))
poly([(388, 716), (410, 716), (399, 740)], CONE)  # mini cone in the pocket
circle(399, 706, 14, PINK)

# right stick arm reaching out, proudly offering a cone
polyline([(548, 636), (636, 576), (700, 508)], 17, STICK)
for ex, ey in [(726, 486), (700, 470)]:
    thick_line((700, 508), (ex, ey), 10, STICK)
drip(636, 584, 52, 20, MELT)

# ---------------------------------------------------------------- ice-cream cart
# poles + striped awning with scalloped edge
thick_line((612, 700), (612, 548), 12, WOOD_D)
thick_line((902, 700), (902, 548), 12, WOOD_D)
poly([(566, 560), (948, 560), (892, 466), (622, 466)], INK)
for i in range(8):
    x0 = 622 + i * 33.75
    x1 = 566 + i * 47.75
    col = RED if i % 2 == 0 else (255, 255, 255)
    poly([(x0, 474), (x0 + 33.75, 474), (x1 + 47.75, 552), (x1, 552)], col)
for i in range(8):
    circle(590 + i * 47.75, 560, 24, RED if i % 2 == 0 else (255, 255, 255))
    circle(590 + i * 47.75, 552, 20, RED if i % 2 == 0 else (255, 255, 255))

# cart body
rrect(588, 688, 926, 872, 22, INK)
rrect(596, 696, 918, 864, 18, (255, 251, 240))
rrect(596, 696, 918, 748, 18, TEAL)
poly([(596, 730), (918, 730), (918, 748), (596, 748)], TEAL)
# big ice-cream emblem on the cart front (no text, no logo)
poly([(726, 786), (788, 786), (757, 856)], CONE)
thick_line((738, 800), (772, 832), 5, CONE_D)
thick_line((776, 800), (744, 832), 5, CONE_D)
circle(757, 762, 42, PINK)
circle(728, 782, 24, PINK)
circle(786, 782, 24, PINK)
circle(757, 716, 13, RED)
# wheels + handle
circle(664, 884, 40, INK)
circle(664, 884, 26, (255, 251, 240))
circle(664, 884, 10, RED)
circle(856, 884, 40, INK)
circle(856, 884, 26, (255, 251, 240))
circle(856, 884, 10, RED)
thick_line((596, 800), (548, 838), 12, WOOD_D)

# cones lined up on the cart counter
for cx, scoop in [(652, (250, 160, 175)), (757, (168, 230, 196)), (862, (150, 96, 64))]:
    poly([(cx - 30, 640), (cx + 30, 640), (cx, 712)], CONE)
    thick_line((cx - 18, 656), (cx + 8, 688), 5, CONE_D)
    thick_line((cx + 18, 656), (cx - 8, 688), 5, CONE_D)
    circle(cx, 616, 38, scoop)
    circle(cx - 26, 634, 20, scoop)
    circle(cx + 26, 634, 20, scoop)
    circle(cx - 12, 600, 10, (255, 255, 255))

# the cone he is offering, with sparkles
poly([(700, 452), (756, 452), (728, 534)], CONE)
thick_line((712, 470), (740, 504), 5, CONE_D)
thick_line((744, 470), (718, 504), 5, CONE_D)
circle(728, 424, 42, (250, 160, 175))
circle(698, 444, 23, (250, 160, 175))
circle(758, 444, 23, (250, 160, 175))
circle(728, 376, 14, RED)
drip(762, 452, 44, 18, (250, 160, 175))
for cx, cy, r in [(648, 392, 16), (812, 420, 13), (782, 330, 11)]:
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], (255, 206, 62))

# his offering arm emerges over the awning so the cone is clearly held out,
# and bigger melt drips run down his sunny side while he pretends all is fine
polyline([(586, 612), (652, 552), (700, 508)], 17, STICK)
for ex, ey in [(726, 486), (698, 468)]:
    thick_line((700, 508), (ex, ey), 10, STICK)
drip(652, 560, 56, 20, MELT)
drip(578, 330, 92, 30, SNOW)
drip(578, 330, 92, 18, (240, 248, 255))
circle(578, 438, 9, MELT)
drip(282, 436, 62, 24, SNOW)
circle(282, 512, 8, MELT)

# ---------------------------------------------------------------- beach props
# beach ball, bottom right
circle(946, 934, 58, INK)
circle(946, 934, 52, (255, 255, 255))
for a0, col in [(200, RED), (290, (255, 206, 62)), (20, TEAL), (110, (250, 160, 175))]:
    pts = [(946, 934)]
    for i in range(13):
        a = math.radians(a0 + i * 7.5)
        pts.append((946 + 52 * math.cos(a), 934 + 52 * math.sin(a)))
    poly(pts, col)
circle(946, 934, 13, (255, 255, 255))

# little crab, bottom left, eyeing the puddle
ellipse(112, 946, 46, 30, RED)
for dx in (-30, -12, 12, 30):
    thick_line((112 + dx, 962), (112 + dx * 1.7, 986), 8, RED_D)
circle(64, 916, 20, RED)
circle(160, 916, 20, RED)
thick_line((88, 930), (68, 918), 9, RED)
thick_line((136, 930), (156, 918), 9, RED)
thick_line((98, 922), (94, 898), 6, RED_D)
thick_line((126, 922), (130, 898), 6, RED_D)
circle(94, 894, 9, (255, 255, 255))
circle(130, 894, 9, (255, 255, 255))
circle(94, 896, 4, INK)
circle(130, 896, 4, INK)
arc(112, 946, 16, 10, 20, 160, 5, INK, 16)

# falling melt drops in the hot air
for cx, cy in [(206, 560), (596, 420), (262, 356)]:
    drip(cx, cy, 34, 18, MELT)

# ---------------------------------------------------------------- output
def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * OUT * 3
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) // 4
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) // 4
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) // 4
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    pixels = downsample()
    target = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    size = write_png(target, pixels)
    print(f"wrote {target}: {OUT}x{OUT}, {size} bytes")


if __name__ == "__main__":
    main()
