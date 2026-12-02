# -*- coding: utf-8 -*-
"""project.py - the single source of truth for one video.

Topic: 简易足球机器人 - a cardboard football robot built with an Arduino.

The robot is a SAFE cardboard prop: a square kraft-paper body on two toy
wheels, one small servo "leg" with a paper boot in front, an ultrasonic
"radar" eye, a tiny speaker "mouth", an LED "lantern" on its head and a
number 1 on its body.  It rolls towards a soft cloth ball, stops when the
ball is only 15 cm away, lifts its leg, kicks the ball into a cardboard goal
and cheers with its little speaker.

No cameras, no radios, no mains power and no real kicking machine: it only
turns one toy servo and rolls a couple of toy motors on the living-room
floor.
"""
import json
import os

# ---------------------------------------------------------------- output
OUTPUT_NAME = "足球机器人_制作到实测.mp4"
W, H, FPS = 1080, 1920, 30
LEAD_IN = 0.35
TAIL_PAD = 0.9

# ---------------------------------------------------------------- voices
VOICES = {
    # "male" is used for the robot's own shout so the caption pass paints it red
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
     "今天是我们的【足球机器人】出任务！它自己会找球、冲过去、抬起小腿一踢——球就飞进纸箱做的球门啦！"),
    ("L02", "parts",   "narr", 1.00, 0.26,
     "零件从哪来？Arduino 套件一套就有主板、电机和轮子，超声波传感器、小喇叭、一个小舵机，另外再准备卡纸、彩色卡纸、软软的小布球和电池盒。"),
    ("L03", "parts",   "narr", 1.00, 0.40,
     "零件都有昵称：主板是【大脑】，超声波是【小雷达】，小喇叭是【小嘴巴】，小舵机是【小腿】，LED 灯是【小灯笼】，电机是【小脚丫】。"),
    ("L04", "build",   "narr", 1.00, 0.26,
     "第一步做身体：卡纸剪一个方方的身子，下面装上两个轮子当小脚丫，前面留出一条空槽，等会儿放小腿。"),
    ("L05", "build",   "narr", 1.00, 0.26,
     "第二步做小腿：把小舵机横着装在身子前面，舵机臂上粘一只小纸鞋套，这样它就能抬起来踢一脚。"),
    ("L06", "build",   "narr", 1.00, 0.26,
     "第三步装小雷达和小嘴巴：超声波装在身子最前面量球还有多远，小喇叭塞在身子上面，进球了就喊一声，头上再粘一个小灯笼当帽子。"),
    ("L07", "build",   "narr", 1.00, 0.26,
     "第四步接线和装电池：电机驱动板接两个电机，舵机线插进主板，喇叭线插进音频口，红黑线一根根插紧；电池盒藏在身子后面，一开开关它就上场啦。"),
    ("L08", "safety",  "narr", 1.00, 0.40,
     "安全提醒：这是纸板玩具，不装摄像头也不联网；电池只用充电宝那种，别接插座；喇叭音量调到最小；别让它掉下楼梯；离花瓶和桌角远一点；家里有宠物，先让它闻闻味道；接线先断电。"),
    ("L09", "code",    "narr", 1.00, 0.26,
     "开始写程序。第一段【冲向球】：两个轮子一起往前转，足球机器人就一路冲向小布球，两个轮子一样快，它就一点不歪。"),
    ("L10", "code",    "narr", 1.00, 0.26,
     "第二段【靠近就停下】：小雷达一秒量好几次距离，小于【15 厘米】就停下脚，不然它会一脚把球踢飞。"),
    ("L11", "code",    "narr", 1.00, 0.26,
     "第三段【抬腿踢一脚】：小腿先慢慢抬到【120 度】，再猛地放下来，小脚丫就把球踢出去，同时小喇叭喊【进球啦】，还要记下这是第几个球。"),
    ("L12", "test",    "male", 1.03, 0.40,
     "【进球啦】！一号机器人，射门成功！"),
    ("L13", "test",    "narr", 1.00, 0.26,
     "开始落地实测！地上贴一条绿胶带当球场，前面摆一个软软的小布球，把一个纸箱倒过来当球门。"),
    ("L14", "test",    "narr", 1.00, 0.28,
     "先测冲向球：两个轮子转得一样快，小足球沿着胶带稳稳往前走，一点都没有歪！"),
    ("L15", "test",    "narr", 1.00, 0.28,
     "快到球了！小雷达一量，只剩十五厘米——停！小脚丫马上刹住，稳稳停在球前面。"),
    ("L16", "test",    "narr", 1.00, 0.30,
     "小腿猛地一抬再一放！小布球飞起来，咕噜咕噜滚进纸箱球门里——哇，进球啦！"),
    ("L17", "upgrade", "narr", 1.00, 0.28,
     "还能更厉害：加个迷你小风扇给球吹风；再装一块小太阳能板白天充电；换成锂电池，就能踢更多球。"),
    ("L18", "outro",   "narr", 1.00, 0.28,
     "今天你学会了：超声波是小雷达，舵机是小腿，电机是小脚丫！点赞收藏，下期做个会自己开灯的小管家。"),
]

# ---------------------------------------------------------------- segments
SEG_NAMES = ["v01_cover", "v02_parts_photo", "v03_parts_ai",
             "v04_step_body", "v05_step_leg", "v06_step_radar", "v07_step_wire",
             "v08_safety",
             "v09_code_run", "v10_code_stop", "v11_code_kick",
             "v12_robot_speak", "v13_test_start",
             "v14_test_run", "v15_test_stop", "v16_test_kick",
             "v17_upgrade", "v18_cta"]

ANIM_SEGS = {"v09_code_run", "v10_code_stop", "v11_code_kick",
             "v14_test_run", "v15_test_stop", "v16_test_kick"}

AI_FILE = {
    "v01_cover":       "01_cover.png",
    "v03_parts_ai":    "02_parts.png",
    "v04_step_body":   "03_make_body.png",
    "v05_step_leg":    "04_make_leg.png",
    "v06_step_radar":  "05_make_radar.png",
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
    "v05_step_leg":    "px_2589555.jpg",
    "v06_step_radar":  "px_35673112.jpg",
    "v07_step_wire":   "px_25655715.jpg",
    "v08_safety":      "pet_golden.jpg",
    "v12_robot_speak": "px_8294806.jpg",
    "v13_test_start":  "px_32998845.jpg",
    "v17_upgrade":     "px_solar_worker.jpg",
    "v18_cta":         "px_32998845.jpg",
}

# ---------------------------------------------------------------- illustrations
# Every shot is ONE photographed moment.  Long lists of parts or step-by-step
# wording make the model answer with an infographic, so each prompt keeps to a
# single subject doing a single thing.
IMAGE_STYLE = ("cute 3d cartoon render for children, soft rounded shapes, bright cheerful "
               "colours, friendly smiling faces, one single scene, warm plain background, "
               "soft studio lighting, no text, no letters, no words, no numbers, no captions, "
               "no labels, no infographic, no poster, no diagram, no chart, no document, "
               "no screenshot, no comic panels, no split screen, no watermark, no signature, "
               "no logo")

SHOTS = [
    ("01_cover", "a cute 3d cartoon boy proudly holding up a small handmade cardboard football robot, the robot has a square kraft paper body with a number 1 on it, two tiny toy wheels at the bottom, a little servo leg with a paper boot in front, a small round speaker mouth and a glowing yellow lamp on its head, sunny living room, big happy smile, one single photo"),
    ("02_parts", "a cute 3d cartoon boy sitting cross-legged on a wooden floor of a playroom, smiling at the camera while holding a small blue circuit board in one hand and a tiny grey ultrasonic sensor in the other hand, a small round speaker and a small grey servo motor resting on the floor next to him, a snapshot of a real moment"),
    ("03_make_body", "a cute 3d cartoon boy kneeling on a wooden floor, cutting a square brown cardboard shape with blue scissors to make the body of a little cardboard football robot, a yellow toy wheel and a strip of green tape lying beside him, focused happy expression, sunny room, one photo"),
    ("04_make_leg", "a cute 3d cartoon boy gluing a small white paper boot onto the arm of a small grey servo motor, a square kraft paper robot body waiting next to him on the floor, excited smile, warm sunny room, one photo"),
    ("05_make_radar", "a cute 3d cartoon boy kneeling on a wooden floor, carefully sticking a tiny round ultrasonic sensor onto the front of a square kraft paper robot body he holds in both hands, a small speaker module beside his knee, warm sunny room, one photo"),
    ("06_make_wire", "a close up of a cute 3d cartoon boy at a craft table, his small hands plugging a red and a black jumper wire into a small red motor driver board, a tiny grey servo motor and a battery holder resting on the wooden table, shallow depth of field close up shot, warm room"),
    ("07_test_setup", "a cute 3d cartoon boy kneeling on a clean living-room floor laying a green tape line on the floor as a football pitch, a soft white cloth ball and an upside down cardboard box used as a goal in front of it, a cute cardboard football robot waiting at the start, sunny room"),
    ("08_hello", "a cute 3d cartoon boy waving his hand at a small handmade cardboard football robot that is raising its little servo leg in a kicking pose, a glowing yellow lamp on the robot head, both smiling at each other in a sunny living room, one photo"),
    ("09_upgrade", "a cute 3d cartoon boy with a big excited smile standing next to the finished cardboard football robot on a sunny craft table, a small solar panel and a tiny toy fan attached to the robot, colourful paper and tools on the table, one photo"),
    ("10_cta", "a cute 3d cartoon boy hugging the finished handmade cardboard football robot with its glowing yellow lamp and little servo leg, sparkles and confetti around them, clean warm plain background, big happy smile, one photo"),
    ("11_safety", "a cute 3d cartoon boy carefully placing the small cardboard football robot on the floor next to a small friendly dog, a friendly adult waving in the background, warm sunny room, calm careful mood, one photo"),
]


# ---------------------------------------------------------------- music
BPM = 128.0
CHORDS = [                                   # I - V - vi - IV in D major
    (50, [62, 66, 69]),
    (45, [57, 61, 64]),
    (47, [59, 62, 66]),
    (43, [55, 59, 62]),
]
MELODY = [                                   # (bar offset in beats, midi, length in beats)
    (0, 74, 1.0), (1, 76, 1.0), (2, 78, 1.5), (4, 74, 1.0),
    (6, 71, 1.0), (8, 74, 1.5), (10, 69, 1.0), (12, 67, 1.0),
    (16, 69, 1.0), (18, 74, 1.0), (20, 76, 1.5), (22, 74, 1.0),
    (24, 71, 1.0), (26, 69, 1.0), (28, 66, 1.5), (30, 62, 1.5),
]

# ---------------------------------------------------------------- sound effects
# ding / whoosh / beep / chime are transition markers whose attack is placed in
# the silent gap before the line; "kick" is the boot hitting the ball and
# "roll" is the ball rolling across the floor into the goal.
SFX_CUES = {
    "ding":   [("L02", -0.30, 0.30), ("L04", -0.38, 0.30),
               ("L07", -0.24, 0.30), ("L12", -0.22, 0.32),
               ("L16", -0.26, 0.30)],
    "whoosh": [("L05", -0.30, 0.22), ("L08", -0.22, 0.24),
               ("L11", 4.30, 0.26), ("L14", -0.34, 0.22),
               ("L17", -0.26, 0.22)],
    "beep":   [("L09", 2.60, 0.28), ("L10", 3.60, 0.26),
               ("L13", 1.20, 0.28), ("L15", 4.80, 0.28)],
    "chime":  [("L11", 8.70, 0.26), ("L16", 6.20, 0.28), ("L18", 6.60, 0.26)],
    "kick":   [("L11", 5.30, 0.55), ("L16", 1.50, 0.55)],
    "roll":   [("L16", 2.50, 0.40), ("L16", 4.10, 0.32)],
}

SFX_EXTRA = {"kick": "build/sfx/kick.wav", "roll": "build/sfx/roll.wav"}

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
QA_KEYWORDS = ["足球机器人", "Arduino", "超声波传感器", "小喇叭", "舵机",
               "LED 灯", "电机驱动板", "电池盒", "卡纸", "大脑", "小雷达",
               "小嘴巴", "小腿", "小灯笼", "小脚丫", "15 厘米", "120",
               "冲向球", "靠近就停下", "抬腿踢一脚", "落地实测", "点赞",
               "安全", "不联网", "接线先断电", "进球啦", "球门", "停下",
               "布球"]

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
