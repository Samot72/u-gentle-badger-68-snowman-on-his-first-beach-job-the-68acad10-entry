#!/usr/bin/env python3
"""First Shift, Still Smiling - an original PIL-drawn 1024x1024 picture.

A proud snowman ice-cream seller on his first beach shift: he shades the
cones with his parasol while he himself melts into a puddle, grinning.
Writes /output/entry.png (falls back to ./entry.png locally).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor, downscaled at the end for smooth edges
W = H = 1024 * S
random.seed(68)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, top, bottom, y0, y1):
    d = ImageDraw.Draw(img)
    for y in range(int(sc(y0)), int(sc(y1))):
        t = (y - sc(y0)) / max(1, sc(y1) - sc(y0))
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t))


def ellipse(d, xy, fill=None, outline=None, width=1):
    d.ellipse(box(*xy), fill=fill, outline=outline, width=int(sc(width)))


def rounded(d, xy, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box(*xy), radius=sc(r), fill=fill, outline=outline,
                        width=int(sc(width)))


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill, outline=outline,
              width=int(sc(width)))


def line(d, pts, fill, width=4):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)),
           joint="curve")


def soft_shadow(base, xy, alpha=90, blur=18):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(*xy), fill=(60, 40, 20, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def cone(d, cx, cy, size=1.0, scoop=(255, 138, 171), scoop2=None):
    """Ice-cream cone with tip down, scoop centre near (cx, cy)."""
    w = 34 * size
    poly(d, [(cx - w, cy + 18 * size), (cx + w, cy + 18 * size),
             (cx, cy + 118 * size)], fill=(214, 145, 74),
         outline=(160, 98, 44), width=3 * size)
    for i in range(-2, 3):  # waffle cross-hatch
        line(d, [(cx + i * 13 * size, cy + 26 * size),
                 (cx + i * 4 * size, cy + 92 * size)], (176, 112, 54), 3 * size)
        line(d, [(cx - 26 * size, cy + 40 * size + abs(i) * 8 * size),
                 (cx + 26 * size, cy + 62 * size + abs(i) * 8 * size)],
             (176, 112, 54), 3 * size)
    ellipse(d, (cx - 44 * size, cy - 42 * size, cx + 44 * size, cy + 34 * size),
            fill=scoop, outline=(120, 70, 60), width=3 * size)
    for dx in (-30, -10, 12, 30):  # drippy scoop edge
        ellipse(d, (cx + dx * size - 11 * size, cy + 16 * size,
                    cx + dx * size + 11 * size, cy + 44 * size), fill=scoop)
    ellipse(d, (cx - 30 * size, cy - 34 * size, cx - 4 * size, cy - 14 * size),
             fill=(255, 255, 255))
    if scoop2:
        ellipse(d, (cx - 30 * size, cy - 78 * size, cx + 30 * size,
                    cy - 30 * size), fill=scoop2, outline=(120, 70, 60),
                width=3 * size)
    # cherry
    ellipse(d, (cx - 11 * size, cy - 58 * size, cx + 13 * size, cy - 34 * size),
            fill=(225, 40, 70), outline=(150, 20, 45), width=2.5 * size)
    line(d, [(cx + 2 * size, cy - 54 * size), (cx + 16 * size, cy - 76 * size)],
         (90, 60, 30), 4 * size)


def draw():
    img = Image.new("RGBA", (W, H), (135, 206, 250, 255))
    # --- sky, sea, sand -------------------------------------------------
    gradient(img, (64, 164, 240), (196, 236, 255), 0, 470)
    gradient(img, (18, 140, 190), (86, 205, 225), 430, 610)
    gradient(img, (250, 222, 158), (242, 199, 120), 600, 1024)
    d = ImageDraw.Draw(img)

    # sun with rays, top right - the villain of the piece
    sx, sy = 862, 148
    for i in range(12):
        a = i * math.pi / 6 + 0.25
        line(d, [(sx + 96 * math.cos(a), sy + 96 * math.sin(a)),
                 (sx + 148 * math.cos(a), sy + 148 * math.sin(a))],
             (255, 190, 40), 17)
    ellipse(d, (sx - 92, sy - 92, sx + 92, sy + 92), fill=(255, 214, 64),
            outline=(245, 166, 35), width=6)
    ellipse(d, (sx - 58, sy - 62, sx + 30, sy + 6), fill=(255, 236, 140))
    # sun's smug face
    ellipse(d, (sx - 38, sy - 22, sx - 14, sy + 2), fill=(120, 70, 10))
    ellipse(d, (sx + 16, sy - 22, sx + 40, sy + 2), fill=(120, 70, 10))
    d.arc(box(sx - 34, sy + 4, sx + 38, sy + 52), start=15, end=165,
          fill=(120, 70, 10), width=int(sc(7)))

    # clouds
    for cx, cy, s in [(170, 120, 1.0), (470, 80, 0.7), (660, 210, 0.55)]:
        for dx, dy, r in [(-70, 10, 46), (0, -16, 62), (72, 8, 48), (0, 18, 56)]:
            ellipse(d, (cx + (dx - r) * s, cy + (dy - r * 0.62) * s,
                        cx + (dx + r) * s, cy + (dy + r * 0.62) * s),
                    fill=(255, 255, 255))
    # distant sailboat + gulls
    poly(d, [(96, 512), (196, 512), (172, 540), (118, 540)], fill=(200, 70, 60))
    poly(d, [(146, 506), (146, 420), (196, 506)], fill=(255, 255, 255),
         outline=(180, 190, 200), width=3)
    poly(d, [(138, 506), (138, 440), (102, 506)], fill=(255, 214, 90))
    for gx, gy, s in [(330, 180, 1), (410, 140, 0.7), (560, 250, 0.8)]:
        d.arc(box(gx - 34 * s, gy - 16 * s, gx, gy + 16 * s), 200, 340,
              fill=(50, 80, 110), width=int(sc(5 * s)))
        d.arc(box(gx, gy - 16 * s, gx + 34 * s, gy + 16 * s), 200, 340,
              fill=(50, 80, 110), width=int(sc(5 * s)))
    # sea sparkles + foam edge
    for _ in range(70):
        x, y = random.uniform(10, 1010), random.uniform(445, 595)
        ln = random.uniform(14, 44)
        line(d, [(x, y), (x + ln, y)], (210, 245, 255), 4)
    for x in range(-20, 1040, 46):
        ellipse(d, (x, 588 + 8 * math.sin(x / 90), x + 70, 626),
                fill=(255, 255, 255))
    # sand speckles, shells, starfish
    for _ in range(260):
        x, y = random.uniform(0, 1024), random.uniform(640, 1015)
        ellipse(d, (x, y, x + random.uniform(3, 8), y + 3), fill=(226, 182, 104))
    for cx, cy, col in [(120, 930, (255, 150, 170)), (905, 955, (255, 190, 120)),
                        (70, 800, (200, 170, 255))]:
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            line(d, [(cx, cy), (cx + 30 * math.cos(a), cy + 30 * math.sin(a))],
                 col, 15)
        ellipse(d, (cx - 10, cy - 10, cx + 10, cy + 10), fill=col)

    # --- ice-cream cart (left) ------------------------------------------
    soft_shadow(img, (60, 872, 470, 940), 80)
    d = ImageDraw.Draw(img)
    # parasol pole tilted so the shade covers the cones, not the seller
    line(d, [(300, 700), (238, 300)], (120, 80, 50), 12)
    # striped canopy
    canopy = [(38, 392), (120, 268), (300, 222), (452, 300), (478, 392)]
    poly(d, canopy, fill=(255, 255, 255), outline=(170, 60, 70), width=5)
    stripes = [(255, 90, 110), (255, 255, 255)]
    for i in range(7):
        x0 = 52 + i * 60
        top_y = 392 - 150 * math.sin(math.pi * (i + 0.5) / 7)
        poly(d, [(x0, 392), (x0 + 30, top_y + 14), (x0 + 60, 392)],
             fill=stripes[i % 2])
    for x in range(44, 478, 54):  # scalloped valance
        ellipse(d, (x, 372, x + 54, 424), fill=(255, 90, 110) if (x // 54) % 2
                else (255, 255, 255), outline=(170, 60, 70), width=3)
    ellipse(d, (244, 196, 276, 232), fill=(255, 200, 60),
            outline=(200, 140, 30), width=4)
    # cart body
    rounded(d, (92, 560, 438, 852), 26, fill=(255, 251, 242),
            outline=(170, 90, 80), width=6)
    rounded(d, (92, 560, 438, 640), 26, fill=(255, 120, 140))
    d.rectangle(box(92, 612, 438, 640), fill=(255, 120, 140))
    # glass case with tubs of flavours
    rounded(d, (118, 452, 412, 566), 18, fill=(205, 240, 255),
            outline=(110, 160, 190), width=6)
    flavours = [(255, 138, 171), (150, 230, 170), (255, 214, 90), (170, 190, 255)]
    for i, col in enumerate(flavours):
        x = 140 + i * 70
        rounded(d, (x, 500, x + 58, 552), 8, fill=(240, 240, 240),
                outline=(150, 150, 160), width=3)
        ellipse(d, (x + 2, 478, x + 56, 516), fill=col)
        ellipse(d, (x + 12, 484, x + 30, 498), fill=(255, 255, 255))
    line(d, [(150, 470), (230, 548)], (255, 255, 255), 12)  # glass shine
    # big cone sign on the cart front (picture, no words)
    cone(d, 196, 690, 0.95, scoop=(255, 138, 171), scoop2=(150, 230, 170))
    # price-star badge + coin slot
    cx, cy = 356, 716
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 52 if i % 2 == 0 else 24
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(d, pts, fill=(255, 200, 60), outline=(200, 140, 30), width=4)
    ellipse(d, (cx - 17, cy - 17, cx + 17, cy + 17), fill=(255, 226, 130),
            outline=(200, 140, 30), width=3)
    # wheels + handle
    for wx in (150, 380):
        ellipse(d, (wx - 44, 822, wx + 44, 910), fill=(70, 60, 70),
                outline=(40, 35, 45), width=5)
        ellipse(d, (wx - 16, 850, wx + 16, 882), fill=(230, 230, 235))
    line(d, [(438, 640), (496, 606)], (120, 80, 50), 11)

    # --- the snowman seller (centre-right, hero) ------------------------
    soft_shadow(img, (470, 880, 900, 972), 70)
    d = ImageDraw.Draw(img)
    # his melt puddle, with a brave little reflection blob
    ellipse(d, (478, 884, 892, 968), fill=(170, 225, 250),
            outline=(120, 195, 235), width=5)
    ellipse(d, (540, 906, 800, 950), fill=(205, 242, 255))
    for x, y, r in [(512, 920, 16), (842, 914, 13), (700, 946, 10)]:
        ellipse(d, (x - r, y - r // 2, x + r, y + r // 2), fill=(255, 255, 255))
    # slumping body: wide melting base, round belly, head
    body = (252, 253, 255)
    shade = (205, 228, 248)
    ellipse(d, (512, 668, 848, 934), fill=body, outline=(150, 185, 220), width=6)
    ellipse(d, (540, 520, 820, 790), fill=body, outline=(150, 185, 220), width=6)
    ellipse(d, (560, 300, 800, 548), fill=body, outline=(150, 185, 220), width=6)
    # melting drips running down his sides
    for x, y, ln in [(566, 470, 90), (792, 452, 120), (600, 700, 80),
                     (760, 690, 96), (676, 540, 60)]:
        rounded(d, (x - 13, y, x + 13, y + ln), 13, fill=body)
        ellipse(d, (x - 17, y + ln - 8, x + 17, y + ln + 26), fill=body)
    # soft blue shading on the sun side + belly highlight
    ellipse(d, (586, 336, 664, 424), fill=(255, 255, 255))
    ellipse(d, (584, 560, 668, 656), fill=(255, 255, 255))
    # coal buttons, one sliding down in the melt
    for bx, by in [(680, 586), (684, 652), (700, 742)]:
        ellipse(d, (bx - 15, by - 15, bx + 15, by + 15), fill=(45, 48, 66))
        ellipse(d, (bx - 6, by - 8, bx + 3, by + 1), fill=(150, 160, 190))
    line(d, [(700, 716), (700, 742)], shade, 7)  # melt trail of slipped button

    # employee bow tie + star name badge (first day!)
    poly(d, [(680, 556), (612, 528), (612, 584)], fill=(235, 60, 90),
         outline=(170, 35, 65), width=4)
    poly(d, [(680, 556), (748, 528), (748, 584)], fill=(235, 60, 90),
         outline=(170, 35, 65), width=4)
    ellipse(d, (664, 540, 696, 572), fill=(200, 40, 75))
    rounded(d, (736, 596, 806, 646), 10, fill=(255, 214, 90),
            outline=(200, 150, 40), width=4)
    ellipse(d, (756, 610, 786, 638), fill=(255, 138, 171))

    # twig arms: left waves proudly holding a cone, right gives thumbs-up
    # (drawn as a mitten-ish twig hand) while dripping
    line(d, [(566, 606), (452, 520), (408, 428)], (110, 72, 40), 15)
    line(d, [(408, 428), (378, 392)], (110, 72, 40), 10)
    line(d, [(408, 428), (436, 390)], (110, 72, 40), 10)
    cone(d, 408, 330, 1.05, scoop=(255, 170, 90), scoop2=(255, 138, 171))
    line(d, [(796, 612), (884, 556), (922, 470)], (110, 72, 40), 15)
    line(d, [(922, 470), (896, 424)], (110, 72, 40), 10)
    line(d, [(922, 470), (950, 430)], (110, 72, 40), 10)
    line(d, [(922, 470), (928, 416)], (110, 72, 40), 10)
    for x, y in [(896, 452), (940, 520), (884, 596)]:  # melt drops off arm
        poly(d, [(x, y), (x - 11, y + 26), (x + 11, y + 26)], fill=(170, 225, 250))
        ellipse(d, (x - 11, y + 14, x + 11, y + 38), fill=(170, 225, 250))

    # face: brave grin, rosy cheeks, one eyebrow up - "not melting!"
    for ex in (628, 716):
        ellipse(d, (ex - 17, 398, ex + 17, 438), fill=(40, 42, 60))
        ellipse(d, (ex - 7, 404, ex + 5, 418), fill=(255, 255, 255))
    line(d, [(604, 382), (652, 374)], (90, 70, 60), 8)    # raised brow
    line(d, [(694, 388), (740, 392)], (90, 70, 60), 8)
    # carrot nose, drooping a little in the heat
    poly(d, [(668, 440), (668, 470), (772, 486)], fill=(248, 128, 40),
         outline=(205, 95, 25), width=4)
    line(d, [(706, 452), (712, 472)], (205, 95, 25), 5)
    line(d, [(736, 462), (740, 480)], (205, 95, 25), 5)
    # wide grin with coal-dot smile corners
    d.arc(box(612, 438, 736, 520), start=20, end=160, fill=(70, 60, 70),
          width=int(sc(9)))
    for mx, my in [(618, 476), (730, 476)]:
        ellipse(d, (mx - 8, my - 8, mx + 8, my + 8), fill=(70, 60, 70))
    for cx2 in (590, 762):  # blush
        ellipse(d, (cx2 - 30, 462, cx2 + 30, 500), fill=(255, 178, 190))
    # a melt drop sliding off his chin, ignored
    poly(d, [(706, 528), (694, 556), (718, 556)], fill=(170, 225, 250))
    ellipse(d, (694, 544, 718, 570), fill=(170, 225, 250))

    # oversized employee cap, tilting as he melts
    d.pieslice(box(548, 196, 812, 420), start=180, end=360, fill=(255, 90, 110),
               outline=(190, 55, 80), width=int(sc(6)))
    for i in range(5):  # cap stripes
        x = 592 + i * 44
        line(d, [(x, 306 - 66 * math.sin(math.pi * i / 4)), (x + 6, 306)],
             (255, 255, 255), 13)
    ellipse(d, (664, 182, 700, 216), fill=(255, 214, 90),
            outline=(200, 150, 40), width=4)
    # brim
    ellipse(d, (520, 288, 846, 352), fill=(235, 60, 90),
            outline=(190, 55, 80), width=5)
    ellipse(d, (556, 296, 700, 330), fill=(255, 120, 145))
    # tiny cone emblem on the cap
    ellipse(d, (646, 222, 714, 290), fill=(255, 255, 255), outline=(190, 55, 80), width=4)
    cone(d, 680, 248, 0.30, scoop=(255, 138, 171))

    # --- queue of customers: two crabs and a gull -----------------------
    def crab(cx, cy, s=1.0, coin=False):
        for side in (-1, 1):
            for i in range(3):
                line(d, [(cx + side * 30 * s, cy + 18 * s),
                         (cx + side * (58 + i * 8) * s, cy + (34 + i * 4) * s)],
                     (220, 80, 60), 8 * s)
            # claw
            ellipse(d, (cx + side * 62 * s - 24 * s, cy - 44 * s,
                        cx + side * 62 * s + 24 * s, cy + 2 * s),
                    fill=(245, 100, 70), outline=(190, 60, 45), width=4 * s)
            poly(d, [(cx + side * 62 * s, cy - 44 * s),
                     (cx + side * 88 * s, cy - 66 * s),
                     (cx + side * 44 * s, cy - 60 * s)], fill=(245, 100, 70))
        ellipse(d, (cx - 52 * s, cy - 30 * s, cx + 52 * s, cy + 34 * s),
                fill=(250, 120, 80), outline=(190, 60, 45), width=4 * s)
        for ex in (-20, 20):
            line(d, [(cx + ex * s, cy - 26 * s), (cx + ex * s, cy - 52 * s)],
                 (190, 60, 45), 6 * s)
            ellipse(d, (cx + ex * s - 11 * s, cy - 70 * s, cx + ex * s + 11 * s,
                        cy - 46 * s), fill=(255, 255, 255),
                    outline=(190, 60, 45), width=3 * s)
            ellipse(d, (cx + ex * s - 5 * s, cy - 62 * s, cx + ex * s + 5 * s,
                        cy - 50 * s), fill=(40, 40, 55))
        d.arc(box(cx - 20 * s, cy - 6 * s, cx + 20 * s, cy + 24 * s), 15, 165,
              fill=(140, 45, 35), width=int(sc(5 * s)))
        if coin:  # holding up a coin to pay
            ellipse(d, (cx + 66 * s, cy - 96 * s, cx + 106 * s, cy - 56 * s),
                    fill=(255, 214, 90), outline=(200, 150, 40), width=4 * s)
            ellipse(d, (cx + 78 * s, cy - 84 * s, cx + 94 * s, cy - 68 * s),
                    fill=(255, 236, 150))

    crab(548, 946, 0.92, coin=True)
    crab(150, 972, 0.72)
    # gull on the cart corner, waiting its turn
    gx, gy = 150, 232
    ellipse(d, (gx - 44, gy - 30, gx + 40, gy + 26), fill=(255, 255, 255),
            outline=(170, 185, 200), width=4)
    ellipse(d, (gx + 18, gy - 58, gx + 62, gy - 16), fill=(255, 255, 255),
            outline=(170, 185, 200), width=4)
    poly(d, [(gx + 58, gy - 40), (gx + 92, gy - 30), (gx + 58, gy - 22)],
         fill=(248, 160, 40))
    ellipse(d, (gx + 38, gy - 46, gx + 50, gy - 34), fill=(40, 42, 60))
    d.arc(box(gx - 38, gy - 26, gx + 26, gy + 22), 300, 80,
          fill=(170, 185, 200), width=int(sc(5)))
    line(d, [(gx - 6, gy + 24), (gx - 6, gy + 44)], (248, 160, 40), 5)
    line(d, [(gx + 12, gy + 24), (gx + 12, gy + 44)], (248, 160, 40), 5)

    # heat shimmer squiggles around the hero
    for hx, hy in [(520, 360), (842, 330), (872, 640), (492, 640)]:
        pts = [(hx + 12 * math.sin(t / 14), hy + t) for t in range(0, 74, 6)]
        line(d, pts, (255, 170, 90), 6)

    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    return img


def main():
    img = draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "entry.png"
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
