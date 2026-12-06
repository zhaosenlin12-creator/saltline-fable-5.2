# -*- coding: utf-8 -*-
"""project.py - the single source of truth for one video.

Topic: 简易桌面避障机器人 - a desktop obstacle-avoidance robot built with an
Arduino.  The robot is a square kraft-paper body on two toy wheels, an
ultrasonic "radar" eye on its front, a tiny speaker "mouth", an LED "lantern"
on its head and a number 1 on its body.  It patrols a tabletop, measures the
gap in front, stops when an obstacle is only 15 cm away, backs up a little,
swerves around the box and keeps going.

No cameras, no radios, no mains power and no real driving motor beyond a
couple of toy motors on a cardboard toy - it only rolls across a desk and
honks with a little speaker.
"""
import json
import os

# ---------------------------------------------------------------- output
OUTPUT_NAME = "桌面避障机器人_制作到实测.mp4"
W, H, FPS = 1080, 1920, 30
LEAD_IN = 0.35
TAIL_PAD = 0.9

# ---------------------------------------------------------------- voices
VOICES = {
    # "male" is used for the robot's own warning so the caption pass paints it red
    "narr":  "Chinese (Mandarin)_Warm_Bestie",
    "male":  "male-qn-jingying",
}
VOICE_PITCH = {"narr": "+0%", "male": "+14%"}
VOICE_BREATH = {"narr": 170, "male": 200}
VOICE_RATE_BIAS = 2

# ---------------------------------------------------------------- script
#   (id, section, voice_key, speed, gap_after_seconds, text)
# 【...】 marks a keyword: it gets highlighted in the captions.
SCRIPT = [
    ("L01", "hook",    "narr", 1.03, 0.32,
     "今天是我们的【桌面避障机器人】出任务！它自己会在桌上巡逻，小雷达一看前面有东西挡路，就停下来、转个方向，再继续往前走，一点都不会撞上去！"),
    ("L02", "parts",   "narr", 1.00, 0.26,
     "零件从哪来？Arduino 套件一套就有主板、两个电机和轮子，超声波传感器、小喇叭、一个 LED 灯，另外再准备卡纸、彩色卡纸、几个纸箱小障碍和电池盒。"),
    ("L03", "parts",   "narr", 1.00, 0.40,
     "零件都有昵称：主板是【大脑】，超声波是【小雷达】，小喇叭是【小嘴巴】，LED 灯是【小灯笼】，两个电机是【小脚丫】，电池盒是【小肚子】。"),
    ("L04", "build",   "narr", 1.00, 0.26,
     "第一步做身体：卡纸剪一个方方的身子，下面装两个轮子当小脚丫，前面留一个小孔，等会儿放小雷达。"),
    ("L05", "build",   "narr", 1.00, 0.26,
     "第二步装小雷达：超声波塞进身子最前面，像两只小眼睛一样朝前看，负责量一量前面还有多远。"),
    ("L06", "build",   "narr", 1.00, 0.26,
     "第三步装小嘴巴和小灯笼：小喇叭粘在身子上面，遇到障碍就滴一声；头顶再粘一颗 LED 小灯笼，转弯的时候闪一闪。"),
    ("L07", "build",   "narr", 1.00, 0.26,
     "第四步接线和装电池：电机驱动板接两个电机，超声波线插进主板，喇叭线插进音频口，红黑线一根根插紧；电池盒藏在身子后面，一开开关它就出发啦。"),
    ("L08", "safety",  "narr", 1.00, 0.40,
     "安全提醒：这是纸板玩具，不装摄像头也不联网；电池只用充电宝那种，别接插座；喇叭音量调到最小；这是桌上玩具，离桌子边远一点，别让它掉下去；离花瓶和水杯远一点；家里有宠物，先让它闻闻味道；接线先断电。"),
    ("L09", "code",    "narr", 1.00, 0.26,
     "开始写程序。第一段【一直往前走】：两个轮子一起往前转，机器人就在桌上稳稳前进。"),
    ("L10", "code",    "narr", 1.00, 0.26,
     "第二段【看见障碍就停下】：小雷达一秒量好几次距离，小于【15 厘米】就停住脚，不然它会一头撞上去。"),
    ("L11", "code",    "narr", 1.00, 0.26,
     "第三段【转个方向绕过去】：先往后退一点点，再让左轮快点右轮慢点，原地转一个弯，闪一闪小灯笼，再接着往前走。"),
    ("L12", "test",    "male", 1.03, 0.40,
     "【滴】！前面有障碍，我绕开啦！"),
    ("L13", "test",    "narr", 1.00, 0.26,
     "开始落地实测！桌上摆一个纸箱当障碍，再放几个纸杯，给机器人留出一条弯弯的小路。"),
    ("L14", "test",    "narr", 1.00, 0.28,
     "先测一直往前走：两个轮子转得一样快，机器人沿着桌子稳稳往前走，一点都没有歪！"),
    ("L15", "test",    "narr", 1.00, 0.28,
     "快到纸箱了！小雷达一量，只剩十五厘米——停！它马上刹住，没有撞上去。"),
    ("L16", "test",    "narr", 1.00, 0.30,
     "机器人往后退一点，小脚丫一快一慢转了个弯，小灯笼一闪一闪，绕开纸箱继续往前走——成功啦！"),
    ("L17", "upgrade", "narr", 1.00, 0.28,
     "还能更厉害：加个迷你小风扇给机器散热；再装一块小太阳能板白天充电；换成锂电池，就能巡逻更久。"),
    ("L18", "outro",   "narr", 1.00, 0.28,
     "今天你学会了：超声波是小雷达，电机是小脚丫，LED 灯是小灯笼！点赞收藏，下期做个会自己躲开桌边的小管家。"),
]

# ---------------------------------------------------------------- segments
SEG_NAMES = ["v01_cover", "v02_parts_photo", "v03_parts_ai",
             "v04_step_body", "v05_step_radar", "v06_step_mouth", "v07_step_wire",
             "v08_safety",
             "v09_code_run", "v10_code_stop", "v11_code_turn",
             "v12_robot_speak", "v13_test_start",
             "v14_test_run", "v15_test_stop", "v16_test_turn",
             "v17_upgrade", "v18_cta"]

ANIM_SEGS = {"v09_code_run", "v10_code_stop", "v11_code_turn",
             "v14_test_run", "v15_test_stop", "v16_test_turn"}

AI_FILE = {
    "v01_cover":       "01_cover.png",
    "v03_parts_ai":    "02_parts.png",
    "v04_step_body":   "03_make_body.png",
    "v05_step_radar":  "04_make_radar.png",
    "v06_step_mouth":  "05_make_mouth.png",
    "v07_step_wire":   "06_make_wire.png",
    "v08_safety":      "11_safety.png",
    "v12_robot_speak": "08_hello.png",
    "v13_test_start":  "07_test_setup.png",
    "v17_upgrade":     "09_upgrade.png",
    "v18_cta":         "10_cta.png",
}

REAL_FILE = {
    "v01_cover":       "px_8294806.jpg",
    "v02_parts_photo": "px_35673081.jpg",
    "v04_step_body":   "px_35673073.jpg",
    "v05_step_radar":  "px_35673112.jpg",
    "v06_step_mouth":  "px_28169155.jpg",
    "v07_step_wire":   "px_12741836.jpg",
    "v08_safety":      "pet_golden.jpg",
    "v12_robot_speak": "px_8294806.jpg",
    "v13_test_start":  "px_32998845.jpg",
    "v17_upgrade":     "px_solar_worker.jpg",
    "v18_cta":         "px_8294806.jpg",
}

# ---------------------------------------------------------------- illustrations
IMAGE_STYLE = ("cute 3d cartoon render for children, soft rounded shapes, bright cheerful "
               "colours, friendly smiling faces, one single scene, warm plain background, "
               "soft studio lighting, no text, no letters, no words, no numbers, no captions, "
               "no labels, no infographic, no poster, no diagram, no chart, no document, "
               "no screenshot, no comic panels, no split screen, no watermark, no signature, "
               "no logo")

SHOTS = [
    ("01_cover", "a cute 3d cartoon boy proudly holding up a small handmade cardboard obstacle avoiding robot, the robot has a square kraft paper body with a number 1 on it, two tiny toy wheels at the bottom, two big round ultrasonic sensor eyes on its front, a small speaker mouth and a glowing yellow lamp on its head, sunny room, big happy smile, one single photo"),
    ("02_parts", "a cute 3d cartoon boy sitting cross-legged on a wooden floor of a playroom, smiling at the camera while holding a small blue circuit board in one hand and a tiny grey ultrasonic sensor in the other hand, a small round speaker and two small toy wheels resting on the floor next to him, a snapshot of a real moment"),
    ("03_make_body", "a cute 3d cartoon boy kneeling on a wooden floor, cutting a square brown cardboard shape with blue scissors to make the body of a little cardboard obstacle avoiding robot, two yellow toy wheels and a small paper cup lying beside him, focused happy expression, sunny room, one photo"),
    ("04_make_radar", "a cute 3d cartoon boy kneeling on a wooden floor, carefully sticking a tiny round ultrasonic sensor onto the front of a square kraft paper robot body he holds in both hands, a small blue module beside his knee, warm sunny room, one photo"),
    ("05_make_mouth", "a cute 3d cartoon boy gluing a small round speaker and a little yellow LED lamp onto the top of a square kraft paper robot body, a tiny grey speaker module beside him on the floor, excited smile, warm sunny room, one photo"),
    ("06_make_wire", "a close up of a cute 3d cartoon boy at a craft table, his small hands plugging a red and a black jumper wire into a small red motor driver board, two tiny yellow toy wheels and a battery holder resting on the wooden table, shallow depth of field close up shot, warm room"),
    ("07_test_setup", "a cute 3d cartoon boy placing a small cardboard box and a few paper cups on a wooden desk as obstacles, a little handmade cardboard robot with two wheels and two big round eyes waiting at one end of the desk, sunny room, one photo"),
    ("08_hello", "a cute 3d cartoon boy waving his hand at a small handmade cardboard obstacle avoiding robot that has stopped in front of a cardboard box obstacle on a desk, the robot raising a warning sign with a glowing yellow lamp, both smiling, sunny room, one photo"),
    ("09_upgrade", "a cute 3d cartoon boy with a big excited smile standing next to the finished cardboard obstacle avoiding robot on a sunny desk, a small solar panel and a tiny toy fan attached to the robot, colourful paper and tools on the desk, one photo"),
    ("10_cta", "a cute 3d cartoon boy hugging the finished handmade cardboard obstacle avoiding robot with its glowing yellow lamp and two round eyes, sparkles and confetti around them, clean warm plain background, big happy smile, one photo"),
    ("11_safety", "a cute 3d cartoon boy carefully placing the small cardboard obstacle avoiding robot on the middle of a wooden desk away from the edge, a friendly adult and a small dog watching nearby, warm sunny room, calm careful mood, one photo"),
]


# ---------------------------------------------------------------- music
BPM = 126.0
CHORDS = [                                   # I - V - vi - IV in C major
    (48, [60, 64, 67]),
    (43, [55, 59, 62]),
    (45, [57, 60, 64]),
    (41, [53, 57, 60]),
]
MELODY = [                                   # (bar offset in beats, midi, length in beats)
    (0, 72, 1.0), (1, 74, 1.0), (2, 76, 1.5), (4, 72, 1.0),
    (6, 69, 1.0), (8, 72, 1.5), (10, 67, 1.0), (12, 64, 1.0),
    (16, 67, 1.0), (18, 72, 1.0), (20, 74, 1.5), (22, 72, 1.0),
    (24, 69, 1.0), (26, 67, 1.0), (28, 64, 1.5), (30, 60, 1.5),
]

# ---------------------------------------------------------------- sound effects
# ding / whoosh / beep / chime are transition markers whose attack is placed in
# the silent gap before the line; "di" is the robot's warning honk.
SFX_CUES = {
    "ding":   [("L02", -0.30, 0.30), ("L04", -0.38, 0.30),
               ("L07", -0.24, 0.30), ("L12", -0.22, 0.32),
               ("L16", -0.26, 0.30)],
    "whoosh": [("L05", -0.30, 0.22), ("L08", -0.22, 0.24),
               ("L11", 6.00, 0.26), ("L14", -0.34, 0.22),
               ("L17", -0.26, 0.22)],
    "beep":   [("L09", 2.60, 0.28), ("L10", 3.60, 0.26),
               ("L13", 1.20, 0.28), ("L15", 4.80, 0.28)],
    "chime":  [("L11", 8.00, 0.26), ("L16", 6.20, 0.28), ("L18", 6.60, 0.26)],
    "di":     [("L06", 3.40, 0.42), ("L12", -0.10, 0.48), ("L16", 4.60, 0.42)],
}

SFX_EXTRA = {"di": "build/sfx/di.wav"}

BGM_GAIN = 0.20
DUCK_DEPTH = 0.90

# ---------------------------------------------------------------- QA
QA_DURATION = (145.0, 215.0)
QA_MIN_CUTS = 16
QA_MIN_CAPTIONS = 44
QA_MIN_CHARS = 800
QA_RATE_RANGE = (4.0, 6.8)
QA_MIN_SEPARATION_DB = 6.0
QA_MIN_AI = 10
QA_MIN_REAL = 18
QA_KEYWORDS = ["桌面避障机器人", "Arduino", "超声波传感器", "小喇叭", "LED 灯",
               "电机驱动板", "电池盒", "卡纸", "大脑", "小雷达", "小嘴巴",
               "小灯笼", "小脚丫", "小肚子", "15 厘米", "一直往前走",
               "看见障碍就停下", "转个方向绕过去", "落地实测", "点赞", "安全",
               "不联网", "接线先断电", "滴", "障碍", "停下", "绕开", "纸箱"]

# ---------------------------------------------------------------- runtime
ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, "build")
AI = os.path.join(ROOT, "assets", "ai")
REAL = os.path.join(ROOT, "assets", "real")


def build_plan():
    """One visual segment per narration line; boundaries come from the timeline."""
    with open(os.path.join(BUILD, "timeline.json"), encoding="utf-8") as f:
        tl = json.load(f)
    lines, total = tl["lines"], tl["total"]
    plan = []
    for i, name in enumerate(SEG_NAMES):
        start = lines[i]["start"]
        end = lines[i + 1]["start"] if i + 1 < len(lines) else total
        plan.append({"name": name, "start": round(start, 3),
                     "dur": round(end - start, 3),
                     "kind": "anim" if name in ANIM_SEGS else "static",
                     "line": lines[i]["id"]})
    return plan, total


def segment_durations():
    """name -> duration, so animations can be cut to exactly match the voice."""
    plan, _ = build_plan()
    return {s["name"]: s["dur"] for s in plan}
