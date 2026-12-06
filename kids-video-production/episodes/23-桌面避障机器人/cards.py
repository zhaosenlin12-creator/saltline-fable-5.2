# -*- coding: utf-8 -*-
"""cards.py - the static cards for the 简易桌面避障机器人 film.

Cream paper ground, one idea per card, real photos as evidence and crayon
illustrations as process, content stops above BOT (1520) so the burned-in
captions never collide.

The spine of this film is a six-part team:
    Arduino 主板   = 大脑   (deciding when to run, stop and turn)
    超声波传感器   = 小雷达 (the radar that measures what is in front)
    小喇叭         = 小嘴巴 (the little voice that honks 滴)
    LED 灯         = 小灯笼 (blinks while the robot turns)
    电机 x2        = 小脚丫 (the two toy wheels it rolls on)
    电池盒         = 小肚子 (the little tummy full of power)
"""
import os

from PIL import Image, ImageDraw

from design import *
from project import AI_FILE, AI, REAL

BOT = 1520          # content must stop here - captions live below

C_BOT = (54, 162, 105)     # Arduino 大脑
C_RADAR = (198, 92, 168)   # 超声波传感器 小雷达
C_MOUTH = (255, 140, 60)   # 小喇叭 小嘴巴
C_LAMP = (255, 196, 60)    # LED 灯 小灯笼
C_KRAFT = (193, 142, 92)   # 卡纸
C_BLUE = (58, 76, 96)      # 底盘深色
C_ALERT = (228, 87, 46)    # 红色警示
C_BOARD = C_BOT           # 兼容设计系统里的默认色名
C_BRUSH = C_MOUTH         # 兼容旧名
C_FOOT = (150, 110, 70)     # 电机 小脚丫
C_DESK = (166, 122, 74)    # 木桌面
C_BOX = (196, 160, 108)    # 纸箱障碍


def top_chip(img, text, color=ORANGE, fg=INK, x=MARGIN, y=76, size=38):
    return chip(img, x, y, text, bg=color, fg=fg, size=size, padx=30, pady=16)


def badge_step(img, x, y, num, label, color=BLUE):
    d = ImageDraw.Draw(img)
    r = 40
    d.ellipse([x, y, x + r * 2, y + r * 2], fill=color, outline=WHITE, width=5)
    d.text((x + r, y + r), str(num), font=font(52, True), fill=WHITE, anchor="mm")
    f = font(44, True)
    tw = text_w(d, label, f)
    rounded(img, [x + r * 2 + 16, y + 8, x + r * 2 + 16 + tw + 40, y + r * 2 - 8],
            (r * 2 - 16) // 2, fill=WHITE, outline=color, width=4)
    d.text((x + r * 2 + 36, y + r), label, font=f, fill=color, anchor="lm")


def paper_card(img, box, radius=28, alpha=250):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, radius=radius, fill=(255, 253, 246, alpha),
                                          outline=(228, 216, 192, 255), width=3)
    shadowed(img, box, radius, blur=26, alpha=44, offset=(0, 10))
    img.alpha_composite(lay)


def banner(img, box, text, sub=None, accent=ORANGE, size=44):
    paper_card(img, box, radius=26)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + 26, y0 + 24, x0 + 36, y1 - 24], 5, fill=accent)
    cy = y0 + (y1 - y0) / 2 - (14 if sub else 0)
    d.text((x0 + 58, cy), text, font=font(size, True), fill=INK, anchor="lm")
    if sub:
        d.text((x0 + 58, cy + 46), sub, font=font(30, False), fill=INK_SOFT, anchor="lm")


def illus(img, path, box, feather=34, radius=30, frame=True):
    """Drop a whole illustration into the box as a framed picture."""
    x0, y0, x1, y1 = [int(v) for v in box]
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    tw, th = x1 - x0, y1 - y0
    scale = min(tw / float(sw), th / float(sh))
    nw, nh = max(1, int(sw * scale + 0.5)), max(1, int(sh * scale + 0.5))
    im = im.resize((nw, nh), Image.LANCZOS)
    mask = Image.new("L", (nw, nh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, nw - 1, nh - 1], radius=radius, fill=255)
    px = x0 + (tw - nw) // 2
    py = y0 + (th - nh) // 2
    shadowed(img, [px, py, px + nw, py + nh], radius, blur=22, alpha=46, offset=(0, 12))
    img.paste(im, (px, py), mask)
    if frame:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([px, py, px + nw - 1, py + nh - 1], radius=radius,
                            outline=(228, 216, 192), width=3)
    return img


def illus_cover(img, path, box, focus=(0.5, 0.5), radius=30, frame=True):
    """Crop-fill an illustration into the box, so the subject fills the frame."""
    x0, y0, x1, y1 = [int(v) for v in box]
    tw, th = x1 - x0, y1 - y0
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(tw / float(sw), th / float(sh))
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = int((nw - tw) * focus[0])
    top = int((nh - th) * focus[1])
    im = im.crop((left, top, left + tw, top + th))
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius, fill=255)
    shadowed(img, [x0, y0, x1, y1], radius, blur=22, alpha=46, offset=(0, 12))
    img.paste(im, (x0, y0), mask)
    if frame:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=radius,
                            outline=(228, 216, 192), width=3)
    return img


def fade_top(img, height=200, power=2.0):
    """Soft dark gradient at the top so a chip stays readable over a photo."""
    grad = Image.new("L", (1, height), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(height):
        gd.point((0, i), fill=int(96 * (1 - i / float(height)) ** power))
    grad = grad.resize((img.size[0], height))
    lay = Image.new("RGBA", (img.size[0], height), (0, 0, 0, 0))
    lay.putalpha(grad)
    img.alpha_composite(lay, (0, 0))


def fade_bottom(img, top, height=240):
    """Fade the photo into the cream paper, so the cut is not a hard grey edge."""
    grad = Image.new("L", (1, height), 255)
    gd = ImageDraw.Draw(grad)
    for i in range(height):
        gd.point((0, i), fill=int(255 - 255 * (i / float(height)) ** 1.4))
    grad = grad.resize((img.size[0], height))
    lay = Image.new("RGBA", (img.size[0], height), (0, 0, 0, 0))
    lay.putalpha(grad)
    img.alpha_composite(lay, (0, top))


def speech_bubble(img, box, big, small=None, color=(245, 166, 35), tail=(160, 210, 120),
                  up=False):
    """A comic speech bubble with a tail (down-left by default, up-left if up)."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    shadowed(img, box, 40, blur=26, alpha=40, offset=(0, 10))
    d.rounded_rectangle([x0, y0, x1, y1], 40, fill=WHITE, outline=(228, 216, 192), width=4)
    tx, ty, tipx, tipy = tail
    dy = -6 if up else 6
    d.polygon([(tx, ty), (tipx, tipy), (tx + 72, ty + dy)], fill=WHITE)
    d.polygon([(tx, ty), (tipx, tipy), (tx + 72, ty + dy)], outline=(228, 216, 192), width=4)
    cy = (y0 + y1) / 2 - (20 if small else 0)
    d.text(((x0 + x1) / 2, cy), big, font=font(60, True), fill=color, anchor="mm")
    if small:
        d.text(((x0 + x1) / 2, cy + 52), small, font=font(30, True), fill=INK, anchor="mm")


_CARDS = {}


def save(img, name):
    """Collect a finished card; the pipeline writes it to build/cards/."""
    _CARDS[name] = img


def photo_note(img, path, head, line2, line3, focus=(0.5, 0.5), accent=BLUE):
    """Cream strip with one real photo and three lines of caption."""
    d = ImageDraw.Draw(img)
    paper_card(img, [MARGIN, 1290, W - MARGIN, BOT], radius=26)
    paste_cover(img, os.path.join(REAL, path),
                (MARGIN + 24, 1310, MARGIN + 224, 1500), radius=18, focus=focus)
    d.text((MARGIN + 254, 1340), head, font=font(35, True), fill=INK, anchor="lm")
    d.text((MARGIN + 254, 1400), line2, font=font(25, False), fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 254, 1444), line3, font=font(24, False), fill=accent, anchor="lm")


def role_rows(img, box, rows, title=None, accent=C_BOT, fs=28, ns=27):
    """A list of 'part = nickname' lines with a coloured dot on the left."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    paper_card(img, box, radius=26)
    if title:
        d.text((x0 + 40, y0 + 44), title, font=font(30, True), fill=INK_SOFT, anchor="lm")
        y = y0 + 92
    else:
        y = y0 + 40
    step = (y1 - y - 30) / len(rows)
    for col, a, b in rows:
        d.ellipse([x0 + 40, y + 4, x0 + 82, y + 46], fill=col)
        d.text((x0 + 61, y + 25), a[0], font=font(26, True), fill=WHITE, anchor="mm")
        d.text((x0 + 104, y + 25), a, font=font(fs, True), fill=INK, anchor="lm")
        tw = text_w(d, b, font(ns, True))
        d.text((x1 - 40 - tw, y + 25), b, font=font(ns, True), fill=col, anchor="lm")
        y += step


def step_text_card(img, box, title, lines, accent=C_BOT, ts=36, ls=27):
    """Right-hand column of a step card: a headline plus short lines."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    paper_card(img, box, radius=28)
    d.rounded_rectangle([x0 + 26, y0 + 30, x0 + 36, y1 - 30], 5, fill=accent)
    d.text((x0 + 60, y0 + 62), title, font=font(ts, True), fill=INK, anchor="lm")
    d.line([(x0 + 60, y0 + 112), (x1 - 40, y0 + 112)], fill=(228, 216, 192), width=3)
    y = y0 + 170
    for ln in lines:
        d.ellipse([x0 + 62, y - 8, x0 + 78, y + 8], fill=accent)
        d.text((x0 + 98, y), ln, font=font(ls, False), fill=INK_SOFT, anchor="lm")
        y += 62


def part_grid_n(img, box, items, cols=3, rows=3):
    """A dense grid of numbered parts, used for the nine-piece kit list."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    cw = (x1 - x0) / cols
    ch = (y1 - y0) / rows
    for i, (col, name, note) in enumerate(items):
        cx = x0 + (i % cols) * cw
        cy = y0 + (i // cols) * ch
        box2 = [cx + 8, cy + 8, cx + cw - 8, cy + ch - 12]
        paper_card(img, box2, radius=22)
        r = 27
        d.ellipse([box2[0] + 18, box2[1] + 18, box2[0] + 18 + r * 2, box2[1] + 18 + r * 2],
                  fill=col)
        d.text((box2[0] + 18 + r, box2[1] + 18 + r), str(i + 1), font=font(28, True),
               fill=WHITE, anchor="mm")
        d.text((box2[0] + 18 + r * 2 + 14, box2[1] + 30), name, font=font(26, True),
               fill=INK, anchor="lm")
        d.text((box2[0] + 18 + r * 2 + 14, box2[1] + 68), note, font=font(19, False),
               fill=INK_SOFT, anchor="lm")


def rule_rows(img, box, rows, title=None):
    """Safety rules: a warning triangle for the first ones, a tick for the good one."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    if title:
        d.text((x0, y0 - 44), title, font=font(34, True), fill=INK, anchor="lm")
    step = (y1 - y0) / len(rows)
    for i, (kind, head, sub) in enumerate(rows):
        y = y0 + i * step
        paper_card(img, [x0, y + 6, x1, y + step - 12], radius=22)
        cx, cy = x0 + 58, y + 6 + (step - 18) / 2
        if kind == "ok":
            check_icon(d, cx, cy, 30, color=GREEN, width=6)
            col = GREEN
        else:
            warn_icon(d, cx, cy, 30, color=RED, width=6)
            col = RED
        d.text((x0 + 104, cy - 18), head, font=font(30, True), fill=INK, anchor="lm")
        d.text((x0 + 104, cy + 20), sub, font=font(23, False), fill=INK_SOFT, anchor="lm")


# ------------------------------------------------------------------ cards

# ------------------------------------------------------------------ v01
def c_cover():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "今天 · 会躲障碍的小家伙", C_DESK, WHITE, size=34)
    d.text((MARGIN, 188), "桌面避障机器人", font=font(84, True), fill=INK, anchor="lm")
    d.text((MARGIN + 6, 272), "会看路、会绕开障碍的小巡逻手", font=font(34, True), fill=C_DESK, anchor="lm")
    paper_card(img, [MARGIN, 330, W - MARGIN, 1140], radius=30)
    illus_cover(img, os.path.join(AI, AI_FILE["v01_cover"]),
                (MARGIN + 18, 348, W - MARGIN - 18, 1122), focus=(0.50, 0.50), radius=24)
    banner(img, (MARGIN, 1180, W - MARGIN, BOT), "今天咱们做一个会躲开障碍的小巡逻手！",
           sub="卡纸 + Arduino + 小雷达小脚丫", accent=C_ALERT, size=34)
    save(img, "v01_cover")


def c_parts_photo():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "零件从哪来", BLUE, WHITE)
    paste_cover(img, os.path.join(REAL, "px_35673081.jpg"),
                (MARGIN, 170, 520, 660), radius=22, focus=(0.5, 0.5))
    paste_cover(img, os.path.join(REAL, "px_7868822.jpg"),
                (550, 170, W - MARGIN, 660), radius=22, focus=(0.5, 0.45))
    d.text((MARGIN + 10, 696), "Arduino 套件一套就有", font=font(29, True), fill=INK, anchor="lm")
    d.text((560, 696), "主板电机和轮子", font=font(29, True), fill=C_BOT, anchor="lm")
    rule_rows(img, (MARGIN, 770, W - MARGIN, 1230), [
        ("warn", "套件一套就有主板电机轮子", "超声波传感器、小喇叭和 LED 灯另外买"),
        ("warn", "电池只用充电宝那种", "千万别接插座，也不要用湿手碰"),
        ("ok", "先不接电机，用卡纸拼好", "再一根一根把线插紧，最后才通电"),
    ])
    banner(img, (MARGIN, 1260, W - MARGIN, BOT), "文具店和网上都能买到",
           sub="卡纸、彩色卡纸和电池盒家里就有", accent=C_BOT, size=38)
    save(img, "v02_parts_photo")


def c_parts_ai():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "零件清单和昵称", GREEN, WHITE)
    illus_cover(img, os.path.join(AI, AI_FILE["v03_parts_ai"]),
                (MARGIN + 150, 140, W - MARGIN - 150, 780), focus=(0.50, 0.55))
    part_grid_n(img, (MARGIN, 800, W - MARGIN, 1198), [
        (C_BOT, "Arduino", "大脑"),
        (C_RADAR, "超声波", "小雷达"),
        (C_MOUTH, "小喇叭", "小嘴巴"),
        (C_LAMP, "LED 灯", "小灯笼"),
        (C_FOOT, "电机", "小脚丫"),
        (C_KRAFT, "卡纸身子", "小身体"),
        (C_BOX, "纸箱", "小障碍"),
        (C_DESK, "木桌面", "小操场"),
        (C_KRAFT, "电池盒", "小肚子"),
    ])
    paper_card(img, [MARGIN, 1226, W - MARGIN, BOT], radius=26)
    paste_cover(img, os.path.join(REAL, "px_28136812.jpg"),
                (MARGIN + 24, 1246, MARGIN + 224, 1500), radius=18, focus=(0.5, 0.5))
    d.text((MARGIN + 254, 1290), "这就是 Arduino 主板", font=font(33, True), fill=INK, anchor="lm")
    d.text((MARGIN + 254, 1348), "大脑就装在它身上，", font=font(25, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 254, 1392), "剩下的自己动手做。", font=font(25, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 254, 1444), "动手做的东西最棒啦！", font=font(25, True),
           fill=C_BOT, anchor="lm")
    save(img, "v03_parts_ai")


def c_step_body():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "第一步 · 做身体", ORANGE)
    illus_cover(img, os.path.join(AI, AI_FILE["v04_step_body"]),
                (MARGIN + 120, 150, W - MARGIN - 120, 760), focus=(0.50, 0.55))
    step_text_card(img, (MARGIN, 790, W - MARGIN, 1180), "剪身子、装小脚丫", [
        "卡纸剪一个方方的身子",
        "下面装上两个轮子当小脚丫",
        "前面留一个小孔放小雷达",
        "身子矮一点，跑起来才稳",
    ], accent=C_KRAFT)
    photo_note(img, "px_35673073.jpg", "卡纸剪一剪就行",
               "身子剪成方方的形状", "前面再留一个小孔", accent=C_KRAFT)
    save(img, "v04_step_body")


def c_step_radar():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "第二步 · 装小雷达", C_RADAR, WHITE, size=36)
    illus_cover(img, os.path.join(AI, AI_FILE["v05_step_radar"]),
                (MARGIN + 120, 150, W - MARGIN - 120, 760), focus=(0.50, 0.55))
    step_text_card(img, (MARGIN, 790, W - MARGIN, 1180), "两只小眼睛朝前看", [
        "超声波塞进身子最前面",
        "像两只小眼睛一样朝前看",
        "负责量一量前面还有多远",
        "粘牢一点，别让它歪",
    ], accent=C_RADAR)
    photo_note(img, "px_35673112.jpg", "手上的模块是真的",
               "超声波传感器长这样", "接上就是小雷达", accent=C_RADAR)
    save(img, "v05_step_radar")


def c_step_mouth():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "第三步 · 小嘴巴和小灯笼", C_MOUTH, WHITE, size=32)
    illus_cover(img, os.path.join(AI, AI_FILE["v06_step_mouth"]),
                (MARGIN + 120, 150, W - MARGIN - 120, 760), focus=(0.50, 0.58))
    step_text_card(img, (MARGIN, 790, W - MARGIN, 1180), "会喊也会闪", [
        "小喇叭粘在身子上面负责滴一声",
        "遇到障碍就滴滴报警",
        "头顶再粘一颗 LED 小灯笼",
        "转弯的时候闪一闪",
    ], accent=C_MOUTH)
    photo_note(img, "px_28169155.jpg", "真的电路板呢",
               "喇叭和灯都接在这里", "装上去就会喊会闪", accent=C_MOUTH)
    save(img, "v06_step_mouth")


def c_step_wire():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "第四步 · 接线和装电池", C_BLUE, WHITE, size=32)
    illus(img, os.path.join(AI, AI_FILE["v07_step_wire"]),
          (MARGIN + 120, 150, W - MARGIN - 120, 760))
    step_text_card(img, (MARGIN, 790, W - MARGIN, 1180), "让小脚丫动起来", [
        "电机驱动板接两个电机",
        "超声波线插进主板，喇叭线插音频口",
        "红黑线一根根插紧，别碰在一起",
        "电池盒藏在身子后面，一开就出发",
    ], accent=C_BLUE)
    photo_note(img, "px_12741836.jpg", "真的在接小马达",
               "红黑线一根根插紧", "插错了它就不会跑", accent=C_BLUE)
    save(img, "v07_step_wire")


def c_safety():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "安全第一", RED, WHITE)
    illus_cover(img, os.path.join(AI, AI_FILE["v08_safety"]),
                (MARGIN + 240, 140, W - MARGIN - 240, 700), focus=(0.50, 0.58))
    rule_rows(img, (MARGIN, 760, W - MARGIN, 1300), [
        ("warn", "不装摄像头，也不联网", "它只是家里的一台小玩具"),
        ("warn", "电池只用充电宝那种", "千万别接插座，也别用湿手碰"),
        ("warn", "离桌子边远一点", "别让它掉下桌，也离水杯远点"),
        ("warn", "家里有宠物，先让它闻闻", "别对着它大喊喇叭"),
        ("ok", "音量最小、慢慢试", "旁边有大人看着更棒"),
    ])
    banner(img, (MARGIN, 1320, W - MARGIN, BOT), "接线之前，一定要先断电",
           sub="通电前再检查一遍每一根线", accent=GREEN, size=34)
    save(img, "v08_safety")


def c_robot_speak():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "机器人自己喊话", C_DESK, WHITE)
    illus_cover(img, os.path.join(AI, AI_FILE["v12_robot_speak"]),
                (MARGIN + 130, 140, W - MARGIN - 130, 820), focus=(0.50, 0.56))
    speech_bubble(img, (MARGIN + 40, 840, W - MARGIN - 40, 1030),
                  "滴！", "前面有障碍，我绕开啦！",
                  color=RED, tail=(MARGIN + 120, 1030, MARGIN + 60, 1100))
    paper_card(img, [MARGIN, 1110, W - MARGIN, BOT], radius=26)
    paste_cover(img, os.path.join(REAL, "px_8294806.jpg"),
                (MARGIN + 22, 1130, MARGIN + 282, 1500), radius=16, focus=(0.76, 0.42))
    d.text((MARGIN + 312, 1188), "机器人就是这样跟人玩的", font=font(33, True), fill=INK, anchor="lm")
    d.text((MARGIN + 312, 1244), "看到障碍，小喇叭", font=font(25, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 312, 1288), "就滴一声报警。", font=font(25, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 312, 1344), "咱们也来做一个！", font=font(26, True),
           fill=C_BOT, anchor="lm")
    save(img, "v12_robot_speak")


def c_test_start():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    paste_cover(img, os.path.join(REAL, "px_32998845.jpg"), (0, 0, W, 600), focus=(0.5, 0.42))
    fade_top(img, 200)
    fade_bottom(img, 600, 220)
    top_chip(img, "落地实测 · 准备", GREEN, WHITE)
    illus_cover(img, os.path.join(AI, AI_FILE["v13_test_start"]),
                (MARGIN + 170, 630, W - MARGIN - 170, 1280), focus=(0.50, 0.60))
    banner(img, (MARGIN, 1300, W - MARGIN, BOT), "桌上摆个纸箱当障碍",
           sub="再放几个纸杯，留一条弯弯的小路", accent=RED, size=36)
    save(img, "v13_test_start")


def c_upgrade():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    top_chip(img, "升级：更厉害的桌面避障机器人", GREEN, WHITE, size=30)
    illus_cover(img, os.path.join(AI, AI_FILE["v17_upgrade"]),
                (MARGIN + 180, 160, W - MARGIN - 180, 880), focus=(0.50, 0.50))
    y = 910
    ups = [(C_MOUTH, "迷你小风扇", "给机器吹吹风", "风"),
           (C_LAMP, "小太阳能板", "白天晒太阳充电", "光"),
           (C_BOT, "锂电池", "巡逻更久啦", "电")]
    for i, (col, big, small, glyph) in enumerate(ups):
        x = MARGIN + i * ((W - 2 * MARGIN) / 3)
        cw = (W - 2 * MARGIN) / 3 - 16
        cxx = x + cw / 2
        paper_card(img, [x, y, x + cw, y + 210], radius=26)
        d.ellipse([cxx - 37, y + 32, cxx + 37, y + 106], fill=col)
        d.text((cxx, y + 69), glyph, font=font(40, True), fill=WHITE, anchor="mm")
        d.text((cxx, y + 150), big, font=font(25, True), fill=INK, anchor="mm")
        d.text((cxx, y + 188), small, font=font(21, False), fill=INK_SOFT, anchor="mm")
    paste_cover(img, os.path.join(REAL, "px_solar_worker.jpg"),
                (MARGIN, 1150, MARGIN + 300, 1490), radius=20, focus=(0.5, 0.4))
    d.text((MARGIN + 330, 1196), "小太阳能板长这样", font=font(33, True), fill=INK, anchor="lm")
    d.text((MARGIN + 330, 1250), "升级件接上去，", font=font(28, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 330, 1296), "白天就能自己充电。", font=font(28, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 330, 1350), "动手改一改，超有成就感！", font=font(28, True),
           fill=C_BOT, anchor="lm")
    save(img, "v17_upgrade")


def c_cta():
    img = paper().convert("RGBA")
    d = ImageDraw.Draw(img)
    illus_cover(img, os.path.join(AI, AI_FILE["v18_cta"]),
                (150, 140, W - 150, 720), focus=(0.50, 0.62), radius=34)
    sparkle_field(d, seed=13, n=22, box=(80, 130, W - 80, 720))
    role_rows(img, (MARGIN, 740, W - MARGIN, 1140), [
        (C_RADAR, "超声波传感器", "小雷达"),
        (C_FOOT, "电机", "小脚丫"),
        (C_LAMP, "LED 灯", "小灯笼"),
        (C_MOUTH, "小喇叭", "小嘴巴"),
    ])
    d.text((W / 2, 1240), "点赞  收藏", font=font(68, True), fill=ORANGE, anchor="mm",
           stroke_width=8, stroke_fill=(190, 120, 10))
    paper_card(img, [MARGIN, 1290, W - MARGIN, BOT], radius=24)
    paste_cover(img, os.path.join(REAL, "px_8294806.jpg"),
                (MARGIN + 20, 1310, MARGIN + 190, 1500), radius=14, focus=(0.5, 0.45))
    d.text((MARGIN + 216, 1342), "下期：会自己躲开桌边的小管家", font=font(30, True),
           fill=INK, anchor="lm")
    d.text((MARGIN + 216, 1400), "和爸爸妈妈一起做，", font=font(26, False),
           fill=INK_SOFT, anchor="lm")
    d.text((MARGIN + 216, 1444), "动手做的东西最棒啦！", font=font(26, False),
           fill=INK_SOFT, anchor="lm")
    save(img, "v18_cta")


CARD_FUNCS = [c_cover, c_parts_photo, c_parts_ai, c_step_body, c_step_radar,
              c_step_mouth, c_step_wire, c_safety, c_robot_speak,
              c_test_start, c_upgrade, c_cta]


def build_cards():
    """Return {segment_name: PIL.Image} for every static segment."""
    _CARDS.clear()
    for fn in CARD_FUNCS:
        fn()
    return dict(_CARDS)


if __name__ == "__main__":
    for name, im in build_cards().items():
        print("  card", name)
