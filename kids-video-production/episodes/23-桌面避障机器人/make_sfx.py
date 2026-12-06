# -*- coding: utf-8 -*-
"""Regenerate the extra sound effect this episode needs.

  build/sfx/di.wav - the robot's little warning honk ("滴")

The pipeline's built-in SFX set (ding / whoosh / beep / chime) has no clean
single "di" honk, so this episode ships its own.  Run once before s5_audio.py:

    python make_sfx.py
"""
import os
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build", "sfx")


def di():
    """A short friendly electronic honk: one note with a quick fall."""
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    freq = 1320.0 - 260.0 * (t / (n / float(SR)))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.exp(-t * 18.0)
    env[:int(0.008 * SR)] = np.linspace(0, 1, int(0.008 * SR))
    return sig * env


def write(name, sig, peak=0.55):
    path = os.path.join(OUT, name)
    data = (np.clip(sig / (np.abs(sig).max() + 1e-9) * peak, -1, 1) * 32767).astype(np.int16)
    w = wave.open(path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(data.tobytes())
    w.close()
    print("wrote", path, "%.2fs" % (len(data) / SR))


def main():
    os.makedirs(OUT, exist_ok=True)
    write("di.wav", di(), 0.55)


if __name__ == "__main__":
    main()
