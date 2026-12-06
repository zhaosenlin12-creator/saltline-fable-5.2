# -*- coding: utf-8 -*-
"""Close-up art for step 3: the speaker mouth and the LED lantern."""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets", "ai", "05_make_mouth.png")
S = 2
W, H = 1024 * S, 1536 * S


def sc(v):
    return int(v * S)


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def star(d, x, y, r, color=(255, 244, 180)):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.34
        pts.append((sc(x + math.cos(a) * rr), sc(y + math.sin(a) * rr)))
    d.polygon(pts, fill=color)


def main():
    im = Image.new("RGB", (W, H), (255, 231, 176))
    d = ImageDraw.Draw(im)

    # warm vertical gradient
    for y in range(H):
        t = y / H
        r = int(255 - 12 * t)
        g = int(231 - 52 * t)
        b = int(176 - 100 * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))

    # soft halo behind the robot
    halo = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(170, 430, 854, 1260), fill=90)
    halo = halo.filter(ImageFilter.GaussianBlur(sc(90)))
    im = Image.composite(Image.new("RGB", (W, H), (255, 246, 210)), im, halo)
    d = ImageDraw.Draw(im)

    # desk
    d.rectangle(box(0, 1260, 1024, 1536), fill=(201, 138, 75))
    d.rectangle(box(0, 1260, 1024, 1292), fill=(224, 164, 96))
    d.ellipse(box(255, 1236, 769, 1300), fill=(171, 111, 55))

    # body shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(box(292, 742, 732, 1252), radius=sc(46),
                         fill=(90, 55, 25, 80))
    sh = sh.filter(ImageFilter.GaussianBlur(sc(26)))
    im = Image.alpha_composite(im.convert("RGBA"), sh)
    d = ImageDraw.Draw(im)

    # wheels peeking out
    for cx in (360, 664):
        d.ellipse(box(cx - 62, 1206, cx + 62, 1330), fill=(58, 52, 48),
                  outline=(38, 33, 30), width=sc(7))
        d.ellipse(box(cx - 27, 1241, cx + 27, 1295), fill=(244, 186, 60))
        d.ellipse(box(cx - 12, 1256, cx + 12, 1280), fill=(120, 82, 35))

    # body
    d.rounded_rectangle(box(300, 730, 724, 1240), radius=sc(44),
                        fill=(217, 160, 91), outline=(122, 74, 33), width=sc(9))
    d.rounded_rectangle(box(300, 730, 724, 790), radius=sc(30),
                        fill=(232, 180, 110))
    d.line([(sc(320), sc(1210)), (sc(704), sc(1210))],
           fill=(178, 118, 58), width=sc(10))

    # eyes
    for cx in (438, 586):
        d.ellipse(box(cx - 43, 828, cx + 43, 914), fill=(255, 252, 242),
                  outline=(122, 74, 33), width=sc(5))
        d.ellipse(box(cx - 19, 856, cx + 19, 894), fill=(54, 41, 32))
        d.ellipse(box(cx - 6, 860, cx + 6, 872), fill=(255, 255, 255))
    # smile
    d.arc(box(470, 918, 554, 970), start=15, end=165,
          fill=(122, 74, 33), width=sc(7))

    # speaker mouth
    d.ellipse(box(412, 986, 612, 1186), fill=(78, 78, 82),
              outline=(48, 48, 52), width=sc(7))
    d.ellipse(box(438, 1012, 586, 1160), fill=(112, 112, 116))
    d.ellipse(box(468, 1042, 556, 1130), fill=(70, 70, 74))
    for i in range(8):
        a = math.pi * 2 * i / 8
        hx = 512 + math.cos(a) * 38
        hy = 1068 + math.sin(a) * 22
        d.ellipse(box(hx - 5, hy - 5, hx + 5, hy + 5), fill=(190, 190, 194))
    # sound waves
    for rr, wd in ((150, 6), (176, 5)):
        d.arc(box(512 - rr, 1086 - rr * 0.62, 512 + rr, 1086 + rr * 0.62),
              start=-52, end=52, fill=(255, 154, 64), width=sc(wd))

    # LED stalk and bulb
    d.rounded_rectangle(box(498, 628, 526, 744), radius=sc(12),
                        fill=(120, 120, 124), outline=(78, 78, 82), width=sc(5))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for rr, a in ((150, 40), (112, 60), (78, 90)):
        gd.ellipse(box(512 - rr, 568 - rr, 512 + rr, 568 + rr),
                   fill=(255, 214, 64, a))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(26)))
    im = Image.alpha_composite(im.convert("RGBA"), glow)
    d = ImageDraw.Draw(im)
    d.ellipse(box(466, 522, 558, 614), fill=(255, 205, 55),
              outline=(214, 148, 24), width=sc(6))
    d.ellipse(box(486, 540, 516, 570), fill=(255, 250, 210))
    d.rounded_rectangle(box(500, 610, 524, 640), radius=sc(6), fill=(150, 150, 154))

    # sparkles
    for x, y, r in ((330, 560, 22), (700, 500, 26), (740, 640, 16),
                    (290, 700, 14), (650, 430, 14)):
        star(d, x, y, r)

    im = im.convert("RGB").resize((1024, 1536), Image.LANCZOS)
    im.save(OUT, compress_level=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
