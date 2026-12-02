# -*- coding: utf-8 -*-
"""anim.py - the animated segments for the 简易足球机器人 film.

  * v09_code_run  - program 1: both wheels at 200 = drive straight at the ball
  * v10_code_stop - program 2: closer than 15 cm? stop the wheels
  * v11_code_kick - program 3: leg up to 120 deg, then slam it down and shout
  * v14_test_run  - live test: it rolls straight along the tape, not wobbly
  * v15_test_stop - live test: the radar says 15 cm, it brakes in front
  * v16_test_kick - live test: the leg slams, the ball flies into the goal

Every segment is cut to the exact length of its narration beat, so picture
and voice stay locked.  The robot is drawn - it is a square kraft-paper prop
with two toy wheels, one servo leg with a paper boot, an ultrasonic radar eye,
a speaker mouth and one LED lantern.

Layout rule for this episode: every info panel lives in the top third of the
frame (y 175-365 / 175-525) and the robot performs on the floor below
(ground 1120), so nothing ever covers the character.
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
C_LEG = (245, 166, 35)     # 小舵机 小腿
C_MOUTH = (255, 140, 60)   # 小喇叭 小嘴巴
C_LAMP = (255, 196, 60)    # LED 小灯笼
C_ALERT = (228, 87, 46)    # 红色
C_BLUE = (58, 76, 96)      # 深色
C_FIELD = (86, 168, 86)    # 绿胶带球场
C_GOAL = (196, 160, 108)   # 纸箱球门

CREAM_RGB = (248, 242, 228)
FLOOR_C = (231, 219, 194)
FLOOR_D = (214, 199, 170)
KRAFT = (196, 160, 108)
KRAFT_D = (150, 114, 70)
KRAFT_L = (224, 196, 152)
DARK = (52, 58, 70)
DARK_L = (78, 86, 100)
TAPE = (86, 176, 104)
TAPE_D = (58, 138, 78)
BALL_C = (252, 250, 242)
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


def chip_head(img, text, color=C_FIELD, fg=WHITE, size=36):
    return chip(img, MARGIN, 76, text, bg=color, fg=fg, size=size, padx=30, pady=16)


def side_chip(img, text, color=C_LAMP, fg=INK, size=28):
    """A takeaway chip in the top-right corner, opposite the chapter title."""
    d = ImageDraw.Draw(img)
    f = font(size, True)
    tw = d.textlength(text, font=f)
    x0 = W - MARGIN - tw - 44
    d.rounded_rectangle([x0, 78, W - MARGIN, 142], 32, fill=color)
    d.text((x0 + 22, 110), text, font=f, fill=fg, anchor="lm")


def hud_card(img, box, big, small, accent=C_FIELD, big_size=40, small_size=26):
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


def floor(d, y=GROUND_Y, x0=0, x1=W, color=FLOOR_C):
    d.rectangle([x0, y, x1, BOT], fill=color)
    d.rectangle([x0, y, x1, y + 16], fill=FLOOR_D)
    x = x0 - 40
    while x < x1 + 120:
        d.line([(x, y + 16), (x - 46, BOT)], fill=FLOOR_D, width=3)
        x += 130


def pitch(d, y, x0=80, x1=W - 80):
    """The green tape football pitch taped on the living-room floor."""
    d.rounded_rectangle([x0, y - 11, x1, y + 11], 11, fill=TAPE,
                        outline=TAPE_D, width=3)
    # halfway line + a flat centre-circle hint on the tape
    cx = (x0 + x1) / 2
    d.rectangle([cx - 3, y - 11, cx + 3, y + 11], fill=(250, 252, 246))
    d.ellipse([cx - 58, y - 14, cx + 58, y + 14], outline=(250, 252, 246), width=4)


def room(d, ground=GROUND_Y):
    """A cosy living-room wall behind the floor, so the test shots have a place."""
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
    # a small framed picture on the other wall, kept low for the HUD
    px0, py0, px1, py1 = 640, 620, 860, 840
    d.rounded_rectangle([px0, py0, px1, py1], 12, fill=(255, 252, 244),
                        outline=(200, 187, 163), width=5)
    d.rectangle([px0 + 24, py0 + 24, px1 - 24, py1 - 24], fill=(212, 231, 220))
    # a little football picture in the frame, so the room feels like home
    d.ellipse([px0 + 56, py0 + 68, px0 + 124, py0 + 136], fill=(250, 248, 238),
              outline=(150, 140, 118), width=3)
    d.ellipse([px0 + 76, py0 + 88, px0 + 104, py0 + 116], fill=BALL_D)


def pentagon(cx, cy, r, ang=0.0):
    """Points of a regular pentagon, used for the ball patches."""
    pts = []
    for k in range(5):
        a = ang + k * (2 * math.pi / 5)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_ball_xy(d, x, cy, r, rot=0.0):
    """The soft cloth ball with paper patches, drawn at an exact centre."""
    d.ellipse([x - r, cy - r, x + r, cy + r], fill=BALL_C, outline=(206, 198, 176), width=3)
    d.polygon(pentagon(x, cy, r * 0.34, rot), fill=BALL_D)
    for k in range(5):
        a = rot + (2 * math.pi / 5) * (k + 0.5)
        px, py = x + r * 0.66 * math.cos(a), cy + r * 0.66 * math.sin(a)
        d.polygon(pentagon(px, py, r * 0.17, a), fill=(70, 78, 92))


def draw_ball(d, x, ground, s=1.0, rot=0.0):
    """The soft cloth ball with paper patches, resting on the floor."""
    r = 26 * s
    # a little shadow so it sits on the floor
    d.ellipse([x - r * 0.8, ground - 6 * s, x + r * 0.8, ground + 6 * s],
              fill=(214, 200, 174))
    draw_ball_xy(d, x, ground - r, r, rot)


def draw_goal(d, x, ground, s=1.0):
    """An upside-down cardboard box used as a football goal."""
    mw, mh = 96 * s, 178 * s
    # the box body behind the opening
    d.polygon([(x - mw * 0.05, ground), (x + mw * 0.95, ground),
               (x + mw * 0.80, ground - mh * 0.94), (x - mw * 0.10, ground - mh * 0.94)],
              fill=KRAFT_D, outline=(120, 90, 54), width=4)
    # the open mouth, facing left - a dark opening with a white net
    d.rectangle([x - mw, ground - mh, x - mw * 0.02, ground], fill=(46, 56, 72),
                outline=KRAFT_D, width=5)
    for k in range(1, 5):
        yy = ground - mh * k / 5.0
        d.line([(x - mw + 6, yy), (x - mw * 0.06, yy)], fill=(226, 232, 240), width=3)
    for k in range(1, 4):
        xx = x - mw + (mw * 0.98) * k / 4.0
        d.line([(xx, ground - mh + 6), (xx, ground - 6)], fill=(226, 232, 240), width=3)
    # the open flaps of the box
    d.polygon([(x - mw, ground - mh), (x - mw - 26 * s, ground - mh - 34 * s),
               (x - mw + 6, ground - mh - 10 * s)], fill=KRAFT, outline=KRAFT_D, width=3)


def draw_bot(d, x, ground, s=1.0, led=0.0, led_col=None, leg=0.0, drive=0.0,
             back=0.0, label=None):
    """The cardboard football robot: square body, two wheels, one servo leg."""
    bob = math.sin(drive * 6.0) * 2.0 * s
    cx = x
    cy = ground - 100 * s + bob
    bw, bh = 72 * s, 66 * s

    # shadow on the floor
    d.ellipse([cx - bw * 1.15, ground - 16 * s, cx + bw * 1.15, ground + 10 * s],
              fill=(214, 200, 174))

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

    # the square kraft-paper body
    d.rounded_rectangle([cx - bw, cy - bh, cx + bw, cy + bh], 16 * s,
                        fill=KRAFT, outline=KRAFT_D, width=5)
    d.rounded_rectangle([cx - bw + 10 * s, cy - bh + 9 * s, cx + bw - 10 * s, cy + bh - 9 * s],
                        12 * s, outline=KRAFT_L, width=4)

    # the number 1 badge on the body
    d.ellipse([cx - 46 * s, cy - 8 * s, cx - 6 * s, cy + 32 * s], fill=(252, 250, 242),
              outline=KRAFT_D, width=3)
    d.text((cx - 26 * s, cy + 11 * s), "1", font=font(int(30 * s), True),
           fill=(196, 92, 48), anchor="mm")

    # the ultrasonic radar eye at the very front
    d.rounded_rectangle([cx + 34 * s, cy - 58 * s, cx + 74 * s, cy - 24 * s], 8 * s,
                        fill=(226, 232, 238), outline=(120, 132, 150), width=3)
    for k in (-1, 1):
        d.ellipse([cx + 54 * s + k * 11 * s - 6 * s, cy - 47 * s,
                   cx + 54 * s + k * 11 * s + 6 * s, cy - 35 * s], fill=C_RADAR)

    # the speaker mouth
    d.ellipse([cx + 44 * s, cy + 6 * s, cx + 66 * s, cy + 28 * s], fill=(72, 78, 92),
              outline=(48, 52, 64), width=3)
    d.ellipse([cx + 50 * s, cy + 12 * s, cx + 60 * s, cy + 22 * s], fill=(108, 114, 130))

    # the servo leg at the front - drawn after the body so it reads clearly
    hx, hy = cx + 78 * s, ground - 44 * s
    L = 66 * s
    a = math.radians(-18.0 + leg * 0.75)
    fx, fy = hx + L * math.cos(a), hy - L * math.sin(a)
    d.line([(hx, hy), (fx, fy)], fill=(126, 134, 150), width=int(14 * s))
    d.rounded_rectangle([hx - 24 * s, hy - 26 * s, hx + 24 * s, hy + 26 * s], 10 * s,
                        fill=(76, 83, 98), outline=(46, 52, 66), width=3)
    d.ellipse([hx - 9 * s, hy - 9 * s, hx + 9 * s, hy + 9 * s], fill=(168, 176, 190))
    # the little paper boot on the end of the leg
    d.rounded_rectangle([fx - 30 * s, fy - 8 * s, fx + 30 * s, fy + 24 * s], 12 * s,
                        fill=(252, 250, 242), outline=(186, 178, 158), width=3)
    d.rounded_rectangle([fx - 30 * s, fy + 8 * s, fx + 30 * s, fy + 22 * s], 8 * s,
                        fill=C_LEG, outline=(198, 140, 30), width=2)

    # the LED lantern on the head
    lc = led_col or C_LAMP
    col = mix(KRAFT_L, lc, min(1.0, max(0.0, led)))
    lx, ly = cx - 8 * s, cy - bh - 20 * s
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
    """How far the ball is, with the danger zone marked in red."""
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


def leg_gauge(d, box, angle, maxang=180):
    """How far the kicking leg has swung up."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.text((x0 + 26, y0 + 38), "小腿抬起来多少度", font=font(28, True), fill=INK_SOFT, anchor="lm")
    d.text((x1 - 26, y0 + 44), "%d°" % int(angle), font=font(42, True),
           fill=(C_LEG if angle >= 100 else INK), anchor="rm")
    bx0, bx1 = x0 + 46, x1 - 46
    by0, by1 = y0 + 68, y0 + 114
    d.rounded_rectangle([bx0, by0, bx1, by1], 22, fill=(226, 222, 212))
    mark = bx0 + (bx1 - bx0) * (120.0 / float(maxang))
    d.rounded_rectangle([bx0, by0, mark, by1], 20, fill=mix((226, 222, 212), C_LEG, 0.5))
    ratio = max(0.0, min(1.0, angle / float(maxang)))
    fx = bx0 + (bx1 - bx0) * ratio
    if fx > bx0 + 10:
        d.rounded_rectangle([bx0, by0, fx, by1], 20, fill=C_LEG)
    d.text((mark, by1 + 30), "120", font=font(24, True), fill=(196, 140, 30), anchor="mm")
    d.text((bx0, by1 + 30), "0", font=font(22, True), fill=INK_SOFT, anchor="mm")
    d.text((bx1, by1 + 30), "%d" % maxang, font=font(22, True), fill=INK_SOFT, anchor="mm")


def wheel_cards(d, box, left, right):
    """Both wheel speeds side by side - they have to be the same to go straight."""
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 253, 246),
                        outline=(228, 216, 192), width=3)
    d.text((x0 + 26, y0 + 36), "两个小脚丫的速度", font=font(28, True), fill=INK_SOFT, anchor="lm")
    for i, (name, val, col) in enumerate((("左轮", left, C_BOT), ("右轮", right, C_FIELD))):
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
    """A comic speech bubble for the robot's shout."""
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
        ("motor.write(200);   // 两个轮子一起转", ORANGE),
        ("// 小足球一路冲向小布球", None),
        ("// 两轮一样快，一点都不歪", (150, 190, 255)),
    ]
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 1.3 else (2 if t < 3.4 else 3)
        chip_head(img, "程序 ① 冲向球", C_FIELD, WHITE)
        side_chip(img, "两轮一样快", C_FIELD, WHITE, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        wheel_cards(d, (MARGIN, 550, W - MARGIN, 735), 200, 200)
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        cx = 240 + 430 * min(1.0, t / max(1.0, dur * 0.85))
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.45 * abs(math.sin(t * 4.0)),
                 led_col=C_LAMP, drive=t * 3.0)
        draw_ball(d, cx + 210, 1120, s=1.1, rot=t * 2.0)
        note_bar(img, "两个轮子一样快，足球机器人就直直往前走", "一点都没有歪", accent=C_FIELD)
        wipe_in(img, C_FIELD, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v10
def v10_code_stop(dur):
    w = SegWriter("v10_code_stop")
    lines = [
        ("d = sonar.read();   // 量一次距离", ORANGE),
        ("if (d < 15) { stop(); }", None),
        ("// 不然一脚就把球踢飞啦", (150, 190, 255)),
    ]
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 1.4 else (2 if t < 3.8 else 3)
        chip_head(img, "程序 ② 靠近就停下", C_RADAR, WHITE, size=34)
        side_chip(img, "小于 15 厘米就停", C_ALERT, WHITE, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        phase = t / max(1.0, dur)
        cm = 58 - 43 * min(1.0, phase / 0.66)
        distance_bar(d, (MARGIN, 550, W - MARGIN, 735), cm, thresh=15, maxcm=60)
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        stop_at = 0.60
        cx = 250 + 430 * min(1.0, phase / stop_at)
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.45 * abs(math.sin(t * 4.0)),
                 led_col=C_LAMP, drive=t * 3.0 if phase < stop_at else t * 3.0)
        draw_ball(d, cx + 205, 1120, s=1.1)
        if phase >= stop_at:
            d.rounded_rectangle([W - MARGIN - 300, 790, W - MARGIN, 880], 26, fill=C_ALERT)
            d.text((W - MARGIN - 150, 835), "停！", font=font(40, True), fill=WHITE, anchor="mm")
        note_bar(img, "小雷达一直量，够近就刹车", "不然一脚会把球踢飞", accent=C_RADAR)
        wipe_in(img, C_RADAR, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v11
def v11_code_kick(dur):
    w = SegWriter("v11_code_kick")
    lines = [
        ("leg.write(120);   // 小腿抬到 120 度", ORANGE),
        ("leg.write(60);    // 再猛地放下来", None),
        ("say(\"进球啦\"); count++;", (150, 190, 255)),
    ]
    RAISE_A, RAISE_B = 1.90, 4.00     # 小腿慢慢抬到 120 度
    SLAM_A, SLAM_B = 4.30, 5.25       # 再猛地放下来 -> 球被踢飞
    SHOUT = 8.70                      # 小喇叭喊进球啦
    COUNT = 9.40                      # 记下这是第几个球
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        n = 1 if t < 2.0 else (2 if t < 4.4 else 3)
        chip_head(img, "程序 ③ 抬腿踢一脚", C_LEG, INK, size=34)
        side_chip(img, "抬起来，再放下去", C_LEG, INK, 26)
        code_reveal(img, (MARGIN, 175, W - MARGIN, 525), lines, n=n)
        if t < RAISE_A:
            ang = 0.0
        elif t < RAISE_B:
            ang = 120.0 * ((t - RAISE_A) / (RAISE_B - RAISE_A))
        elif t < SLAM_A:
            ang = 120.0
        elif t < SLAM_B:
            ang = 120.0 - 102.0 * ((t - SLAM_A) / (SLAM_B - SLAM_A))
        else:
            ang = 18.0
        leg_gauge(d, (MARGIN, 550, W - MARGIN, 735), ang)
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        cx = 380
        led = 0.95 if t >= SHOUT else 0.35 + 0.45 * abs(math.sin(t * 4.0))
        draw_bot(d, cx, 1120, s=1.25, led=led, led_col=C_LAMP, leg=ang, drive=t * 1.2)
        if t < SLAM_B:
            draw_ball(d, cx + 205, 1120, s=1.1)
        else:
            k = min(1.0, (t - SLAM_B) / 1.15)
            bx = cx + 205 + 330 * k
            arc = 200 * math.sin(math.pi * k)
            draw_ball_xy(d, bx, 1120 - 26 - arc, 26, t * 3.0)
        if t >= SHOUT:
            d.rounded_rectangle([MARGIN + 20, 790, MARGIN + 330, 880], 26, fill=C_ALERT)
            d.text((MARGIN + 175, 835), "进球啦！", font=font(38, True), fill=WHITE, anchor="mm")
        if t >= COUNT:
            hud_card(img, (W - MARGIN - 330, 790, W - MARGIN, 880), "第 1 个球",
                     "进球要记数", accent=C_BOT, big_size=36, small_size=24)
        note_bar(img, "小腿抬到 120 度，再猛地放下来", "小喇叭喊进球啦，还要记下第几个球", accent=C_LEG)
        wipe_in(img, C_LEG, t, 0.30)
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
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        chip_head(img, "实测 ① 冲向球", C_FIELD, WHITE)
        side_chip(img, "稳稳地直线走", C_FIELD, WHITE, 26)
        hud_card(img, (MARGIN, 175, MARGIN + 420, 290), "左轮 200", "右轮 200，轮子一样快",
                 accent=C_BOT, big_size=38, small_size=23)
        hud_card(img, (MARGIN + 450, 175, W - MARGIN, 290), "一点都没有歪", "沿着绿胶带往前跑",
                 accent=C_FIELD, big_size=34, small_size=23)
        k = min(1.0, t / max(1.0, dur * 0.88))
        cx = 230 + 420 * k
        draw_bot(d, cx, 1120, s=1.25, led=0.35 + 0.5 * abs(math.sin(t * 6.0)),
                 led_col=C_LAMP, drive=t * 3.0)
        draw_ball(d, cx + 210, 1120, s=1.1, rot=t * 1.2)
        note_bar(img, "两个轮子转得一样快", "小足球沿着胶带稳稳往前走，一点都不歪", accent=C_FIELD)
        wipe_in(img, C_FIELD, t, 0.30)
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
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        chip_head(img, "实测 ② 靠近就停下", C_RADAR, WHITE, size=34)
        side_chip(img, "只剩 15 厘米", C_ALERT, WHITE, 26)
        phase = t / max(1.0, dur)
        stop_at = 0.64
        if phase < stop_at:
            cm = 55 - 40 * (phase / stop_at)
            cx = 250 + 300 * (phase / stop_at)
        else:
            cm = 15
            cx = 550
        draw_bot(d, cx, 1120, s=1.25, led=(0.9 if phase >= stop_at else 0.35),
                 led_col=(C_ALERT if phase >= stop_at else C_LAMP),
                 drive=t * 3.0)
        draw_ball(d, cx + 205, 1120, s=1.1)
        distance_bar(d, (MARGIN, 175, W - MARGIN, 360), cm, thresh=15, maxcm=60)
        if phase >= stop_at:
            d.rounded_rectangle([W - MARGIN - 330, 400, W - MARGIN, 480], 22, fill=C_ALERT)
            d.text((W - MARGIN - 165, 440), "停！刹住了", font=font(29, True),
                   fill=WHITE, anchor="mm")
        note_bar(img, "只剩十五厘米，小脚丫马上刹住", "稳稳停在球前面，一点都没踢到", accent=C_RADAR)
        wipe_in(img, C_RADAR, t, 0.30)
        w.add(img)
    return w.close()


# ------------------------------------------------------------------ v16
def v16_test_kick(dur):
    w = SegWriter("v16_test_kick")
    RAISE_A, RAISE_B = 0.50, 1.05     # 小腿猛地一抬
    SLAM_A, SLAM_B = 1.15, 1.45       # 再一放 -> 球飞出去
    FLY_B = 2.45                      # 飞起来
    IN_B = 4.60                       # 滚进球门
    SHOUT = 6.20                      # 哇，进球啦
    GOAL_X = 960
    for i in range(int(dur * FPS)):
        t = i / float(FPS)
        img = paper().convert("RGBA")
        d = ImageDraw.Draw(img)
        room(d, 1120)
        floor(d, 1120)
        pitch(d, 1120 + 16, MARGIN + 20, W - MARGIN - 20)
        chip_head(img, "实测 ③ 抬腿一脚", C_LEG, INK)
        side_chip(img, "咕噜咕噜，进球啦！", C_LAMP, INK, 26)
        draw_goal(d, GOAL_X, 1120, s=1.05)
        cx = 520
        if t < RAISE_A:
            ang = 0.0
        elif t < RAISE_B:
            ang = 120.0 * ((t - RAISE_A) / (RAISE_B - RAISE_A))
        elif t < SLAM_A:
            ang = 120.0
        elif t < SLAM_B:
            ang = 120.0 - 102.0 * ((t - SLAM_A) / (SLAM_B - SLAM_A))
        else:
            ang = 18.0
        led = 0.95 if t >= SHOUT else 0.4 + 0.5 * abs(math.sin(t * 6.0))
        draw_bot(d, cx, 1120, s=1.25, led=led, led_col=C_LAMP, leg=ang, drive=t * 1.6)
        if t < SLAM_B:
            draw_ball(d, cx + 205, 1120, s=1.1)
        elif t < FLY_B:
            k = (t - SLAM_B) / (FLY_B - SLAM_B)
            bx = cx + 205 + 120 * k
            arc = 210 * math.sin(math.pi * k)
            draw_ball_xy(d, bx, 1120 - 26 - arc, 26, t * 3.0)
        elif t < IN_B:
            k = (t - FLY_B) / (IN_B - FLY_B)
            bx = cx + 325 + 45 * k
            draw_ball_xy(d, bx, 1120 - 26, 26, t * 3.0)
        if t >= SHOUT:
            bubble(d, (W - MARGIN - 340, 380, W - MARGIN, 530), "进球啦！",
                   color=C_ALERT, tail=(W - MARGIN - 250, 530, W - MARGIN - 300, 590))
            hud_card(img, (MARGIN, 175, MARGIN + 420, 290), "第 1 个球",
                     "进球要记数", accent=C_BOT, big_size=38, small_size=25)
        note_bar(img, "小腿猛地一抬再一放，小布球飞进球门", "咕噜咕噜——哇，进球啦！", accent=C_LEG)
        wipe_in(img, C_LEG, t, 0.30)
        w.add(img)
    return w.close()


def build_anims(segdur):
    """Render every animated segment to its exact narration length."""
    return {
        "v09_code_run": v09_code_run(segdur["v09_code_run"]),
        "v10_code_stop": v10_code_stop(segdur["v10_code_stop"]),
        "v11_code_kick": v11_code_kick(segdur["v11_code_kick"]),
        "v14_test_run": v14_test_run(segdur["v14_test_run"]),
        "v15_test_stop": v15_test_stop(segdur["v15_test_stop"]),
        "v16_test_kick": v16_test_kick(segdur["v16_test_kick"]),
    }
