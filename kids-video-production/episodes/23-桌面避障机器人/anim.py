# -*- coding: utf-8 -*-
"""anim.py - the animated segments for the 简易桌面避障机器人 film.

  * v09_code_run  - program 1: both wheels at 180 = drive straight ahead
  * v10_code_stop - program 2: closer than 15 cm? stop the wheels
  * v11_code_turn - program 3: back up, turn with one wheel fast, honk
  * v14_test_run  - live test: it rolls straight along the desk, not wobbly
  * v15_test_stop - live test: the radar says 15 cm, it brakes in front
  * v16_test_turn - live test: it backs up, swerves around the box and goes on

Every segment is cut to the exact length of its narration beat, so picture
and voice stay locked.  The robot is drawn - a square kraft-paper prop with
two toy wheels, two round ultrasonic eyes, a speaker mouth and one LED
lantern.  It drives on a wooden desktop.

Layout rule for this episode: every info panel lives in the top third of the
frame (y 175-525) and the robot drives on the desk below (ground 1120), so
nothing ever covers the character.
"""
import os
import math
import random
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from design import *
from project import BUILD

BOT = 1520          # content must stop here - captions live below
ANIM = os.path.join(BUILD, "anim")
os.makedirs(ANIM, exist_ok=True)

C_BOT = (54, 162, 105)     # Arduino 大脑
C_RADAR = (198, 92, 168)   # 超声波 小雷达
C_MOUTH = (255, 140, 60)   # 小喇叭 小嘴巴
C_LAMP = (255, 196, 60)    # LED 小灯笼
C_ALERT = (228, 87, 46)    # 红色
C_BLUE = (58, 76, 96)      # 深色
C_DESK = (166, 122, 74)    # 木桌面

KRAFT = (196, 160, 108)
KRAFT_D = (150, 114, 70)
KRAFT_L = (224, 196, 152)
DARK = (52, 58, 70)
DARK_L = (78, 86, 100)
WOOD = (224, 190, 140)
WOOD_D = (198, 158, 106)
WOOD_EDGE = (120, 86, 52)
BALL_D = (232, 90, 70)
GOLD = (250, 206, 96)

GROUND_Y = 1120
NOTE_TOP = 1360


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


class SegWriter:
    """Stream RGB frames straight into ffmpeg (no frame buffering)."""

    def __init__(self, name, w=W, h=H, fps=30):
        self.name = name
        self.out = os.path.join(ANIM, name + ".mp4")
        self.n = 0
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-",
               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", self.out]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def add(self, frame):
        self.p.stdin.write(frame.convert("RGB").tobytes())
        self.n += 1

    def close(self):
        self.p.stdin.close()
        self.p.wait()
        print("  anim", self.name, self.n, "frames")
        return self.out


def wipe_in(img, color, t, dur=0.30):
    """Chapter wipe: an accent sheet slides down, revealing the frame from the top."""
    if t >= dur:
        return
    k = t / dur
    sheet_h = int(H * (1.0 - k)) + 1
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([0, 0, W, sheet_h], fill=color + (255,))
    img.alpha_composite(lay)


def chip_head(img, text, color=C_DESK, fg=WHITE, size=36):
    return chip(img, MARGIN, 76, text, bg=color, fg=fg, size=size, padx=30, pady=16)


def side_chip(img, text, color=C_LAMP, fg=INK, size=28):
    """A takeaway chip in the top-right corner, opposite the chapter title."""
    d = ImageDraw.Draw(img)
    f = font(size, True)
    tw = d.textlength(text, font=f)
    x0 = W - MARGIN - tw - 44
    d.rounded_rectangle([x0, 78, W - MARGIN, 142], 32, fill=color)
    d.text((x0 + 22, 110), text, font=f, fill=fg, anchor="lm")


def hud_card(img, box, big, small, accent=C_DESK, big_size=40, small_size=26):
    """A small information card used along the top of a live-test frame."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.rounded_rectangle([x0 + 20, y0 + 20, x0 + 30, y1 - 20], 5, fill=accent)
    d.text((x0 + 48, y0 + (y1 - y0) / 2 - 22), big, font=font(big_size, True),
           fill=INK, anchor="lm")
    d.text((x0 + 48, y0 + (y1 - y0) / 2 + 26), small, font=font(small_size, False),
           fill=INK_SOFT, anchor="lm")


def code_reveal(img, box, lines, title=None, n=1):
    """Dark code card; the first n lines are typed in, one after the other."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=CODE_BG)
    d.rounded_rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], 18, outline=(58, 62, 88), width=3)
    if title:
        d.text((x0 + 48, y0 + 62), title, font=font(34, True), fill=ORANGE, anchor="lm")
        y = y0 + 126
    else:
        y = y0 + 60
    step = (y1 - y - 20) / max(1, len(lines))
    for i in range(min(n, len(lines))):
        txt, col = lines[i]
        yy = y + i * step + step / 2 - 14
        d.rounded_rectangle([x0 + 40, yy - 22, x0 + 48, yy + 20], 4, fill=col or (70, 76, 100))
        draw_code(d, x0 + 68, yy, txt)
    if 0 < n <= len(lines):
        txt = lines[n - 1][0]
        yy = y + (n - 1) * step + step / 2 - 14
        w = 0
        for chx in txt:
            w += d.textlength(chx, font=font(34, False, mono=True)) if ord(chx) <= 0x2E00 \
                else d.textlength(chx, font=font(34, False))
        d.rectangle([x0 + 68 + w + 4, yy - 16, x0 + 68 + w + 16, yy + 16], fill=(120, 230, 180))


def note_bar(img, text, sub=None, accent=ORANGE, top=NOTE_TOP):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([MARGIN, top, W - MARGIN, BOT], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.rounded_rectangle([MARGIN + 24, top + 22, MARGIN + 34, BOT - 22], 5, fill=accent)
    d.text((MARGIN + 56, top + 46), text, font=font(33, True), fill=INK, anchor="lm")
    if sub:
        d.text((MARGIN + 56, top + 96), sub, font=font(27, False), fill=INK_SOFT, anchor="lm")


def desk(d, y=GROUND_Y, x0=0, x1=W):
    """The wooden desktop the robot patrols, with a front edge to stay away from."""
    d.rectangle([x0, y, x1, BOT], fill=WOOD)
    d.rectangle([x0, y, x1, y + 14], fill=WOOD_D)
    yy = y + 64
    while yy < BOT - 60:
        d.line([(x0, yy), (x1, yy)], fill=(212, 174, 120), width=3)
        yy += 74
    # the front edge of the desk - the danger line the robot must not cross
    d.rectangle([x0, BOT - 46, x1, BOT], fill=C_DESK)
    d.rectangle([x0, BOT - 46, x1, BOT - 38], fill=WOOD_EDGE)
    d.line([(x0, BOT - 38), (x1, BOT - 38)], fill=(92, 64, 40), width=3)


def room(d, ground=GROUND_Y):
    """A cosy wall behind the desk, so the test shots have a place."""
    d.rectangle([0, 0, W, ground], fill=(223, 234, 231))
    d.rectangle([0, ground - 28, W, ground], fill=(205, 219, 215))
    d.line([(0, ground - 28), (W, ground - 28)], fill=(184, 201, 197), width=4)
    # window with a bit of sun, kept low so the HUD stays clear
    wx0, wy0, wx1, wy1 = 110, 430, 500, 830
    d.rounded_rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], 18,
                        fill=(255, 252, 244), outline=(200, 187, 163), width=5)
    d.rounded_rectangle([wx0, wy0, wx1, wy1], 10, fill=(194, 221, 238))
    d.ellipse([wx0 + 34, wy0 + 30, wx0 + 122, wy0 + 118], fill=(250, 226, 150))
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=(255, 252, 244), width=12)
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=(255, 252, 244), width=12)
    # a framed picture on the other wall, kept low for the HUD
    px0, py0, px1, py1 = 640, 620, 860, 840
    d.rounded_rectangle([px0, py0, px1, py1], 12, fill=(255, 252, 244),
                        outline=(200, 187, 163), width=5)
    d.rectangle([px0 + 24, py0 + 24, px1 - 24, py1 - 24], fill=(212, 231, 220))
    # a little robot picture in the frame
    d.ellipse([px0 + 56, py0 + 66, px0 + 124, py0 + 134], fill=(250, 248, 238),
              outline=(150, 140, 118), width=3)
    d.ellipse([px0 + 72, py0 + 90, px0 + 86, py0 + 104], fill=C_RADAR)
    d.ellipse([px0 + 94, py0 + 90, px0 + 108, py0 + 104], fill=C_RADAR)


def draw_box(d, x, ground, s=1.0, label="纸箱"):
    """A closed cardboard box used as an obstacle on the desk."""
    w, h = 118 * s, 126 * s
    x0, x1 = x - w / 2, x + w / 2
    y0 = ground - h
    d.rounded_rectangle([x0, y0, x1, ground], 10 * s, fill=KRAFT, outline=KRAFT_D, width=4)
    # closed top flaps
    d.line([(x0 + 4, y0), (x, y0 - 18 * s)], fill=KRAFT_D, width=3)
    d.line([(x1 - 4, y0), (x, y0 - 18 * s)], fill=KRAFT_D, width=3)
    # packing tape
    d.rectangle([x - 26 * s, y0 + 4, x + 26 * s, y0 + 20], fill=(224, 210, 182),
                outline=KRAFT_D, width=2)
    d.text((x, y0 + 52 * s), label, font=font(int(26 * s), True), fill=(116, 88, 52), anchor="mm")


def draw_cup(d, x, ground, s=1.0):
    """A paper cup obstacle."""
    wt, wb, h = 52 * s, 34 * s, 82 * s
    d.polygon([(x - wt / 2, ground - h), (x + wt / 2, ground - h),
               (x + wb / 2, ground), (x - wb / 2, ground)],
              fill=(252, 250, 244), outline=(198, 192, 176), width=3)
    d.rectangle([x - wt / 2 + 7 * s, ground - h + 10, x + wt / 2 - 7 * s, ground - h + 25],
                fill=(92, 178, 224))


def turn_arrow(d, cx, cy, r=86, color=C_ALERT):
    """A curved counter-clockwise arrow - the robot turning left."""
    d.arc([cx - r, cy - r, cx + r, cy + r], start=20, end=250, fill=color, width=12)
    a = math.radians(250)
    ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
    d.polygon([(ex, ey), (ex - 22, ey - 18), (ex + 6, ey + 20)], fill=color)


def draw_bot(d, x, ground, s=1.0, led=0.0, led_col=None, drive=0.0, back=0.0, turn=0.0):
    """The cardboard obstacle-avoiding robot: square body, two wheels, two eyes."""
    bob = math.sin(drive * 6.0) * 2.0 * s
    cx = x
    cy = ground - 100 * s + bob
    bw, bh = 72 * s, 66 * s

    # shadow on the desk
    d.ellipse([cx - bw * 1.15, ground - 16 * s, cx + bw * 1.15, ground + 10 * s],
              fill=(198, 158, 106))

    # wheels (behind the body)
    for wx in (cx - 52 * s, cx + 52 * s):
        r = 26 * s
        wy = ground - 24 * s
        d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=DARK, outline=DARK_L, width=3)
        spin = drive * 8.0
        d.line([(wx - r * 0.58 * math.cos(spin), wy - r * 0.58 * math.sin(spin)),
                (wx + r * 0.58 * math.cos(spin), wy + r * 0.58 * math.sin(spin))],
               fill=(150, 156, 168), width=int(5 * s))
        d.ellipse([wx - r * 0.26, wy - r * 0.26, wx + r * 0.26, wy + r * 0.26],
                  fill=(92, 100, 114))

    # the square kraft-paper body, with a slight lean while it turns
    lean = 10 * s * min(1.0, max(0.0, turn))
    d.polygon([(cx - bw, cy + bh), (cx + bw, cy + bh),
               (cx + bw - lean, cy - bh), (cx - bw - lean, cy - bh)],
              fill=KRAFT, outline=KRAFT_D, width=5)
    d.polygon([(cx - bw + 10 * s, cy + bh - 9 * s), (cx + bw - 10 * s, cy + bh - 9 * s),
               (cx + bw - 10 * s - lean, cy - bh + 9 * s), (cx - bw - 10 * s - lean, cy - bh + 9 * s)],
              outline=KRAFT_L, width=4)

    # the number 1 badge
    d.ellipse([cx - 46 * s - lean * 0.5, cy - 8 * s, cx - 6 * s - lean * 0.5, cy + 32 * s],
              fill=(252, 250, 242), outline=KRAFT_D, width=3)
    d.text((cx - 26 * s - lean * 0.5, cy + 11 * s), "1", font=font(int(30 * s), True),
           fill=(196, 92, 48), anchor="mm")

    # two round ultrasonic eyes at the very front
    for k in (-1, 1):
        ex = cx + 48 * s + k * 17 * s - lean
        ey = cy - 40 * s
        d.ellipse([ex - 14 * s, ey - 14 * s, ex + 14 * s, ey + 14 * s],
                  fill=(250, 252, 252), outline=(90, 110, 130), width=3)
        d.ellipse([ex - 7 * s, ey - 7 * s, ex + 7 * s, ey + 7 * s], fill=C_RADAR)
        d.ellipse([ex - 4 * s, ey - 5 * s, ex - 1 * s, ey - 2 * s], fill=(246, 250, 252))

    # the speaker mouth below the eyes
    d.ellipse([cx + 32 * s - lean, cy + 8 * s, cx + 54 * s - lean, cy + 30 * s],
              fill=(72, 78, 92), outline=(48, 52, 64), width=3)
    d.ellipse([cx + 39 * s - lean, cy + 14 * s, cx + 47 * s - lean, cy + 22 * s],
              fill=(108, 114, 130))

    # the LED lantern on the head
    lc = led_col or C_LAMP
    col = mix(KRAFT_L, lc, min(1.0, max(0.0, led)))
    lx, ly = cx - 8 * s - lean, cy - bh - 20 * s
    d.ellipse([lx - 17 * s, ly - 17 * s, lx + 17 * s, ly + 17 * s], fill=col,
              outline=mix(col, KRAFT_D, 0.45), width=3)
    if led > 0.15:
        d.ellipse([lx - 26 * s, ly - 26 * s, lx + 26 * s, ly + 26 * s],
                  outline=mix((255, 255, 255), col, 0.5), width=3)

    # a soft "backing up" arrow when it reverses
    if back > 0.5:
        d.polygon([(cx - bw - 8 * s, cy - 6 * s), (cx - bw - 46 * s, cy - 22 * s),
                   (cx - bw - 46 * s, cy + 10 * s)], fill=C_ALERT)


def distance_bar(d, box, cm, thresh=15, maxcm=60, label="小雷达量的距离"):
    """How far the obstacle is, with the danger zone marked in red."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.text((x0 + 26, y0 + 38), label, font=font(28, True), fill=INK_SOFT, anchor="lm")
    d.text((x1 - 26, y0 + 44), "%d cm" % int(cm), font=font(42, True),
           fill=(C_ALERT if cm <= thresh else C_RADAR), anchor="rm")
    bx0, bx1 = x0 + 46, x1 - 46
    by0, by1 = y0 + 68, y0 + 114
    d.rounded_rectangle([bx0, by0, bx1, by1], 22, fill=(226, 222, 212))
    danger = bx0 + (bx1 - bx0) * (thresh / float(maxcm))
    d.rounded_rectangle([bx0, by0, danger, by1], 20, fill=mix((226, 222, 212), C_ALERT, 0.45))
    ratio = max(0.0, min(1.0, cm / float(maxcm)))
    fx = bx0 + (bx1 - bx0) * ratio
    if fx > bx0 + 10:
        d.rounded_rectangle([bx0, by0, fx, by1], 20,
                            fill=C_ALERT if cm <= thresh else C_RADAR)
    d.text((danger, by1 + 30), "%d" % thresh, font=font(24, True), fill=C_ALERT, anchor="mm")
    d.text((bx0, by1 + 30), "0", font=font(22, True), fill=INK_SOFT, anchor="mm")
    d.text((bx1, by1 + 30), "%d" % maxcm, font=font(22, True), fill=INK_SOFT, anchor="mm")


def wheel_cards(d, box, left, right):
    """Both wheel speeds side by side - one fast, one slow makes the turn."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.text((x0 + 26, y0 + 36), "两个小脚丫的速度", font=font(28, True), fill=INK_SOFT, anchor="lm")
    for i, (name, val, col) in enumerate((("左轮", left, C_BOT), ("右轮", right, C_DESK))):
        yy = y0 + 78 + i * 48
        d.text((x0 + 26, yy + 16), name, font=font(25, True), fill=INK, anchor="lm")
        bx0, bx1 = x0 + 116, x1 - 110
        d.rounded_rectangle([bx0, yy, bx1, yy + 28], 14, fill=(226, 222, 212))
        r = max(0.0, min(1.0, val / 255.0))
        if r > 0.02:
            d.rounded_rectangle([bx0, yy, bx0 + (bx1 - bx0) * r, yy + 28], 14, fill=col)
        d.text((bx1 + 14, yy + 16), "%d" % int(val), font=font(25, True),
               fill=INK_SOFT, anchor="lm")


def bubble(d, box, big, small=None, color=C_ALERT, tail=(520, 980)):
    """A comic speech bubble for the robot's warning honk."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 34, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=4)
    d.polygon([(tail[0], tail[1]), (tail[0] - 56, tail[1] + 46), (tail[0] + 16, tail[1] + 10)],
              fill=(255, 253, 246), outline=(228, 216, 192), width=4)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 - (16 if small else 0)), big,
           font=font(46, True), fill=color, anchor="mm")
    if small:
        d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 40), small, font=font(28, True),
               fill=INK, anchor="mm")


# ------------------------------------------------------------------ v09
def v09_code_run(dur):
    w = SegWriter("v09_code_run")
    lines = [
        ("motor.write(180);   // 两个轮子一起转", ORANGE),
        ("// 机器人就在桌上稳稳前进", None),
        ("// 两轮一样快，一点都不歪", (150, 190, 255)),
    ]
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 1.3 else (2 if t < 3.4 else 3)
        chip_head(img, "程序 ① 一直往前走", C_DESK, WHITE)
        side_chip(img, "两轮一样快", C_DESK, WHITE, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        wheel_cards(d, (MARGIN, 550, W - MARGIN, 735), 180, 180)
        desk(d, 1120)
        cx = 240 + 430 * min(1.0, t / max(1.0, dur * 0.85))
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.45 * abs(math.sin(t * 4.0)),
                 led_col=C_LAMP, drive=t * 3.0)
        note_bar(img, "两个轮子一样快，机器人就直直往前走", "一点都没有歪", accent=C_DESK)
        wipe_in(img, C_DESK, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v10
def v10_code_stop(dur):
    w = SegWriter("v10_code_stop")
    lines = [
        ("d = sonar.read();   // 量一次距离", ORANGE),
        ("if (d < 15) { stop(); }", None),
        ("// 不然会一头撞上去", (150, 190, 255)),
    ]
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 1.4 else (2 if t < 3.8 else 3)
        chip_head(img, "程序 ② 看见障碍就停下", C_RADAR, WHITE, size=34)
        side_chip(img, "小于 15 厘米就停", C_ALERT, WHITE, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        phase = t / max(1.0, dur)
        cm = 58 - 43 * min(1.0, phase / 0.66)
        distance_bar(d, (MARGIN, 550, W - MARGIN, 735), cm, thresh=15, maxcm=60)
        desk(d, 1120)
        draw_box(d, 720, 1120, s=1.1)
        stop_at = 0.60
        cx = 250 + 270 * min(1.0, phase / stop_at)
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.45 * abs(math.sin(t * 4.0)),
                 led_col=C_LAMP, drive=t * 3.0)
        if phase >= stop_at:
            d.rounded_rectangle([W - MARGIN - 300, 790, W - MARGIN, 880], 26, fill=C_ALERT)
            d.text((W - MARGIN - 150, 835), "停！", font=font(40, True), fill=WHITE, anchor="mm")
        note_bar(img, "小雷达一直量，够近就刹车", "不然会一头撞上纸箱", accent=C_RADAR)
        wipe_in(img, C_RADAR, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v11
def v11_code_turn(dur):
    w = SegWriter("v11_code_turn")
    lines = [
        ("back(200);         // 先退一点点", ORANGE),
        ("turnLeft(300);     // 左轮快右轮慢", None),
        ("led.blink(); say(\"滴\");", (150, 190, 255)),
    ]
    BACK_A, BACK_B = 1.70, 2.40
    TURN_A, TURN_B = 2.60, 4.20
    GO_A = 4.60
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 1.5 else (2 if t < 3.6 else 3)
        chip_head(img, "程序 ③ 转个方向绕过去", C_MOUTH, INK, size=34)
        side_chip(img, "一快一慢，原地转弯", C_MOUTH, INK, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        wheel_cards(d, (MARGIN, 550, W - MARGIN, 735), 300, 100)
        desk(d, 1120)
        if t < BACK_A:
            cx = 560
        elif t < BACK_B:
            cx = 560 - 130 * ((t - BACK_A) / (BACK_B - BACK_A))
        elif t < TURN_A:
            cx = 430
        elif t < TURN_B:
            cx = 430
        else:
            cx = 430 + 300 * min(1.0, (t - GO_A) / max(1.0, dur - GO_A))
        turning = 1.0 if (TURN_A <= t < TURN_B) else 0.0
        backing = 1.0 if (BACK_A <= t < BACK_B) else 0.0
        led = 0.9 if turning else 0.35 + 0.45 * abs(math.sin(t * 4.0))
        draw_bot(d, cx, 1120, s=1.25, led=led, led_col=C_LAMP,
                 drive=t * 1.2, back=backing, turn=turning)
        if TURN_A <= t < TURN_B:
            turn_arrow(d, cx, 1120 - 150, r=88)
        note_bar(img, "左轮快、右轮慢，原地转一个弯", "小灯笼一闪一闪，再接着往前走", accent=C_MOUTH)
        wipe_in(img, C_MOUTH, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v14
def v14_test_run(dur):
    w = SegWriter("v14_test_run")
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        room(d, 1120)
        desk(d, 1120)
        chip_head(img, "实测 ① 一直往前走", C_DESK, WHITE)
        side_chip(img, "稳稳地直线走", C_DESK, WHITE, 26)
        hud_card(img, (MARGIN, 175, MARGIN + 420, 290), "左轮 180", "右轮 180，轮子一样快",
                 accent=C_BOT, big_size=38, small_size=23)
        hud_card(img, (MARGIN + 450, 175, W - MARGIN, 290), "一点都没有歪", "沿着桌子往前跑",
                 accent=C_DESK, big_size=34, small_size=23)
        k = min(1.0, t / max(1.0, dur * 0.88))
        cx = 230 + 400 * k
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.5 * abs(math.sin(t * 6.0)),
                 led_col=C_LAMP, drive=t * 3.0)
        draw_box(d, 930, 1120, s=1.05)
        draw_cup(d, 650, 1120, s=1.0)
        note_bar(img, "两个轮子转得一样快", "机器人沿着桌子稳稳往前走，一点都不歪", accent=C_DESK)
        wipe_in(img, C_DESK, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v15
def v15_test_stop(dur):
    w = SegWriter("v15_test_stop")
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        room(d, 1120)
        desk(d, 1120)
        chip_head(img, "实测 ② 靠近就停下", C_RADAR, WHITE, size=34)
        side_chip(img, "只剩 15 厘米", C_ALERT, WHITE, 26)
        phase = t / max(1.0, dur)
        stop_at = 0.64
        if phase < stop_at:
            cm = 55 - 40 * (phase / stop_at)
            cx = 250 + 270 * (phase / stop_at)
        else:
            cm = 15
            cx = 520
        draw_bot(d, cx, 1120, s=1.25, led=(0.9 if phase >= stop_at else 0.35),
                 led_col=(C_ALERT if phase >= stop_at else C_LAMP),
                 drive=t * 3.0)
        draw_box(d, 720, 1120, s=1.1)
        distance_bar(d, (MARGIN, 175, W - MARGIN, 360), cm, thresh=15, maxcm=60)
        if phase >= stop_at:
            d.rounded_rectangle([W - MARGIN - 330, 400, W - MARGIN, 480], 22, fill=C_ALERT)
            d.text((W - MARGIN - 165, 440), "停！刹住了", font=font(29, True),
                   fill=WHITE, anchor="mm")
        note_bar(img, "只剩十五厘米，小脚丫马上刹住", "稳稳停在纸箱前面，一点都没撞到", accent=C_RADAR)
        wipe_in(img, C_RADAR, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v16
def v16_test_turn(dur):
    w = SegWriter("v16_test_turn")
    BACK_A, BACK_B = 1.40, 2.30
    TURN_A, TURN_B = 2.50, 3.90
    GO_A, GO_B = 4.10, 7.30
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        room(d, 1120)
        desk(d, 1120)
        chip_head(img, "实测 ③ 转个方向绕过去", C_MOUTH, INK)
        side_chip(img, "滴！我绕开啦！", C_LAMP, INK, 26)
        draw_box(d, 720, 1120, s=1.1)
        draw_cup(d, 340, 1120, s=1.0)
        if t < BACK_A:
            cx, cy = 520, 1120
        elif t < BACK_B:
            cx = 520 - 110 * ((t - BACK_A) / (BACK_B - BACK_A))
            cy = 1120
        elif t < TURN_A:
            cx, cy = 410, 1120
        elif t < TURN_B:
            cx, cy = 410, 1120
        else:
            k = min(1.0, (t - GO_A) / (GO_B - GO_A))
            cx = 410 + 470 * k
            cy = 1120 + 54 * math.sin(math.pi * k)
        turning = 1.0 if (TURN_A <= t < TURN_B) else 0.0
        backing = 1.0 if (BACK_A <= t < BACK_B) else 0.0
        led = 0.95 if (turning or t >= GO_A) else 0.4 + 0.5 * abs(math.sin(t * 6.0))
        draw_bot(d, cx, cy, s=1.25, led=led, led_col=C_LAMP,
                 drive=t * 1.6, back=backing, turn=turning)
        if TURN_A <= t < TURN_B:
            turn_arrow(d, cx, 1120 - 150, r=88)
        if t >= TURN_B:
            bubble(d, (MARGIN + 20, 430, MARGIN + 320, 560), "滴！",
                   color=C_ALERT, tail=(MARGIN + 110, 560, MARGIN + 60, 620))
        note_bar(img, "小脚丫一快一慢转了个弯，绕开纸箱继续往前走", "小灯笼一闪一闪——成功啦！", accent=C_MOUTH)
        wipe_in(img, C_MOUTH, t, 0.30)
        w.add(img)
    return w.close()


def build_anims(segdur):
    """Render every animated segment to its exact narration length."""
    return {
        "v09_code_run": v09_code_run(segdur["v09_code_run"]),
        "v10_code_stop": v10_code_stop(segdur["v10_code_stop"]),
        "v11_code_turn": v11_code_turn(segdur["v11_code_turn"]),
        "v14_test_run": v14_test_run(segdur["v14_test_run"]),
        "v15_test_stop": v15_test_stop(segdur["v15_test_stop"]),
        "v16_test_turn": v16_test_turn(segdur["v16_test_turn"]),
    }
