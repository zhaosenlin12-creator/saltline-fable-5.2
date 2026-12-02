# -*- coding: utf-8 -*-
"""Regenerate the two extra sound effects this episode needs.

  build/sfx/kick.wav - the paper boot hitting the ball (a soft low thump)
  build/sfx/roll.wav - the ball rolling across the floor into the goal

The pipeline's built-in SFX set (ding / whoosh / beep / chime) has neither,
so this episode ships its own.  Both are short, soft and fade in and out so
they never click.  Run once before s5_audio.py:

    python make_sfx.py
"""
import os
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build", "sfx")


def kick():
    """The boot kicking the ball: a low thump with a short woody knock."""
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    rng = np.random.RandomState(7)
    # the body of the thump: a sine that slides down quickly
    freq = 190 - 120 * (t / (n / float(SR)))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(ph) + 0.30 * np.sin(2 * ph)
    # the knock: a very short burst of filtered noise
    x = rng.randn(n)
    lp = np.zeros(n)
    for i in range(n):
        lp[i] = lp[i - 1] * 0.72 + x[i] * 0.28 if i else x[i] * 0.28
    knock = (x - lp) * np.exp(-t * 190.0)
    env = np.exp(-t * 16.0)
    sig = body * env * 0.85 + knock * 0.30
    return sig


def roll():
    """The ball rolling on the floor: soft rumble with a little bounce."""
    n = int(0.80 * SR)
    t = np.arange(n) / SR
    rng = np.random.RandomState(13)
    x = rng.randn(n)
    lp1 = np.zeros(n)
    lp2 = np.zeros(n)
    for i in range(n):
        lp1[i] = lp1[i - 1] * 0.86 + x[i] * 0.14 if i else x[i] * 0.14
        lp2[i] = lp2[i - 1] * 0.60 + lp1[i] * 0.40 if i else lp1[i] * 0.40
    rumble = lp2 * 2.6
    # a slow wobble, so it sounds like it is rolling rather than hissing
    wob = 0.70 + 0.30 * np.sin(2 * np.pi * 7.0 * t)
    # two small bumps along the way
    bump = np.zeros(n)
    for start, amp in ((0.10, 1.0), (0.42, 0.7)):
        i0 = int(start * SR)
        m = int(0.07 * SR)
        bump[i0:i0 + m] += np.sin(2 * np.pi * 260 * np.arange(m) / SR) * np.exp(
            -np.arange(m) / (0.012 * SR)) * amp * 0.5
    env = np.clip(np.sin(np.pi * np.clip(t / (n / float(SR)), 0, 1)) ** 0.7, 0, 1)
    return (rumble * wob + bump) * env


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
    write("kick.wav", kick(), 0.62)
    write("roll.wav", roll(), 0.42)


if __name__ == "__main__":
    main()
