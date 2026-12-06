# -*- coding: utf-8 -*-
"""Copy the approved series illustrations into this episode's AI slots.

The MiniMax image/TTS endpoints were out of Token Plan allowance, so the
episode reuses the channel's already-approved cardboard-robot cast and gives
each source a high-resolution, sharpened pass for 1080x1920 output.
"""
import os
import shutil

from PIL import Image, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
AI = os.path.join(ROOT, "assets", "ai")
PATROL = r"D:\codex\Codex++\巡逻机器人视频\assets\ai"
SMART = r"D:\codex\Codex++\智能小车视频\assets\ai"

MAP = {
    "01_cover.png":       os.path.join(PATROL, "01_cover.png"),
    "02_parts.png":       os.path.join(PATROL, "02_parts.png"),
    "03_make_body.png":   os.path.join(PATROL, "03_make_base.png"),
    "04_make_radar.png":  os.path.join(PATROL, "04_make_eye.png"),
    "06_make_wire.png":   os.path.join(PATROL, "06_make_wire.png"),
    "07_test_setup.png":  os.path.join(PATROL, "07_test_setup.png"),
    "08_hello.png":       os.path.join(PATROL, "08_hello.png"),
    "09_upgrade.png":     os.path.join(PATROL, "09_upgrade.png"),
    "10_cta.png":         os.path.join(PATROL, "10_cta.png"),
    "11_safety.png":      os.path.join(PATROL, "11_safety.png"),
}


def polish(src, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 200000:
        return
    im = Image.open(src).convert("RGB")
    if os.path.basename(dst) == "01_cover.png":
        # the cover art has wide cream margins; keep the two characters large
        im = im.crop((60, 675, 710, 1175)).resize((1300, 1000), Image.LANCZOS)
    elif im.size != (1024, 1536):
        im = im.resize((1024, 1536), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=110, threshold=2))
    im = ImageEnhance.Color(im).enhance(1.04)
    im.save(dst, compress_level=1)


def main():
    os.makedirs(AI, exist_ok=True)
    for name, src in MAP.items():
        if not os.path.exists(src):
            raise SystemExit("missing source: " + src)
        polish(src, os.path.join(AI, name))
        print("ok", name, "<-", os.path.basename(src), flush=True)


if __name__ == "__main__":
    main()
