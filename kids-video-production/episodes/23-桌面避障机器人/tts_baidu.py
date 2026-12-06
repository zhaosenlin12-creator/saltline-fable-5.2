# -*- coding: utf-8 -*-
"""Local fallback for s2_tts.py when the MiniMax Token Plan is exhausted.

Uses Baidu's public Mandarin TTS endpoint, then reuses the skill's silence
trimming and timeline layout so every downstream stage sees the same
build/timeline.json contract.
"""
import os
import re
import subprocess
import sys
import time
import urllib.parse

import requests

sys.path.insert(0, r"C:\Users\15701\.codex\skills\kids-video-production\scripts")

import s2_tts
from common import load_project, dump_json

API = "https://fanyi.baidu.com/gettts"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def speed_to_spd(speed):
    # project speed 1.00 -> Baidu 6, 1.03 -> 7 (lively but still clear)
    return max(5, min(7, int(round(6 + (speed - 1.0) * 30))))


def fetch(text, spd, out_path):
    params = {"lan": "zh", "text": text, "spd": str(spd), "source": "web"}
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            r.raise_for_status()
            data = r.content
            if len(data) < 1000 or data[:1] in (b"{", b"["):
                raise RuntimeError("bad payload %d bytes" % len(data))
            with open(out_path, "wb") as f:
                f.write(data)
            return True
        except Exception as e:
            print("  baidu retry %d: %s" % (attempt + 1, e), flush=True)
            time.sleep(1.5 + attempt * 1.5)
    return False


def make_robot_voice(src, dst):
    """Raise the pitch a little so the robot line reads as a character."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", src,
         "-filter:a", "asetrate=16000*1.18,aresample=16000,atempo=1/1.18",
         "-b:a", "128k", dst],
        check=True, capture_output=True)


def main():
    p = load_project()
    voice_dir = os.path.join(p.BUILD, "voice")
    os.makedirs(voice_dir, exist_ok=True)
    lines = []
    for bid, sec, vkey, speed, gap, text in p.SCRIPT:
        mp3 = os.path.join(voice_dir, bid + ".mp3")
        if not (os.path.exists(mp3) and os.path.getsize(mp3) > 1000):
            print("TTS", bid, vkey, "spd", speed_to_spd(speed), flush=True)
            raw = mp3 + ".raw.mp3"
            if not fetch(s2_tts.clean(text), speed_to_spd(speed), raw):
                raise SystemExit("tts failed for " + bid)
            if vkey == "male":
                make_robot_voice(raw, mp3)
                os.remove(raw)
            else:
                os.replace(raw, mp3)
        wav = os.path.join(voice_dir, bid + ".wav")
        s2_tts.trim_silence(mp3, wav)
        dur = s2_tts._dur(wav)
        lines.append({"id": bid, "section": sec, "voice": "baidu-fanyi",
                      "voice_key": vkey, "speed": speed, "text": text,
                      "plain": s2_tts.clean(text), "mp3": mp3, "wav": wav,
                      "dur": round(dur, 3), "gap": gap})
        print("  %s %6.2fs %s" % (bid, dur, sec), flush=True)

    t = 0.0
    for i, ln in enumerate(lines):
        t = p.LEAD_IN if i == 0 else t + lines[i - 1]["gap"]
        ln["start"] = round(t, 3)
        t += ln["dur"]
        ln["end"] = round(t, 3)
    total = t + p.TAIL_PAD
    dump_json(os.path.join(p.BUILD, "timeline.json"),
              {"lines": lines, "total": round(total, 3)})
    chars = sum(len(l["plain"]) for l in lines)
    print("TOTAL %.2fs  speech %.2fs  chars %d  rate %.2f chars/s"
          % (total, t, chars, chars / total))


if __name__ == "__main__":
    main()
