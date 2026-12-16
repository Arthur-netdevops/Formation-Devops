"""Construit la chronologie, la musique de fond et les bruitages du film GMC.

Usage : python3 build_audio.py <dossier_vo> <dossier_sortie>
  <dossier_vo> contient s1.mp3 ... s9.mp3 (voix off ElevenLabs)
Produit : timeline.json, music.wav, sfx.wav, voice.wav dans <dossier_sortie>.
"""
import json
import subprocess
import sys

import numpy as np

SR = 44100
LEAD_IN, GAP, TAIL = 0.5, 0.55, 1.6

vo_dir, out_dir = sys.argv[1], sys.argv[2]


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


# ---------------------------------------------------------------- chronologie
scenes, t = [], LEAD_IN
for i in range(1, 10):
    d = duration(f"{vo_dir}/s{i}.mp3")
    scenes.append({"id": i, "start": round(t, 3), "dur": round(d, 3)})
    t += d + (GAP if i < 9 else 0)
TOTAL = round(t + TAIL, 3)
json.dump({"scenes": scenes, "total": TOTAL}, open(f"{out_dir}/timeline.json", "w"), indent=1)
N = int(TOTAL * SR)
start = {s["id"]: s["start"] for s in scenes}

# ---------------------------------------------------------------- voix off
voice = np.zeros(N)
for s in scenes:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{vo_dir}/s{s['id']}.mp3",
                                   "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    clip = np.frombuffer(raw, dtype=np.float32)
    a = int(s["start"] * SR)
    voice[a:a + len(clip)] += clip[: N - a]


def env(n, attack=0.005, decay=0.3):
    tt = np.arange(n) / SR
    return np.minimum(tt / attack, 1.0) * np.exp(-tt / decay)


def add(buf, sig, at):
    a = int(at * SR)
    if a >= len(buf):
        return
    b = min(len(buf), a + len(sig))
    buf[a:b] += sig[: b - a]


rng = np.random.default_rng(7)

# ---------------------------------------------------------------- musique (afro douce, 104 BPM)
BPM = 104
beat = 60 / BPM
music = np.zeros(N)
notes = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0, "A": 440.0, "B": 493.88}
prog = [("C", ["C", "E", "G"]), ("G", ["G", "B", "D"]), ("A", ["A", "C", "E"]), ("F", ["F", "A", "C"])]
marimba_pattern = [0, 0.75, 1.5, 2, 2.75, 3.5]          # positions dans la mesure (en temps)
shaker_accent = [1, 0.4, 0.7, 0.4]


def marimba(freq, dur=0.45, vol=0.18):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * tt) + 0.25 * np.sin(2 * np.pi * freq * 4 * tt) * np.exp(-tt / 0.05)
    return vol * s * env(n, 0.002, 0.18)


bar = 0
t_bar = 0.0
while t_bar < TOTAL:
    root, chord = prog[bar % 4]
    for k, pos in enumerate(marimba_pattern):
        nname = chord[k % 3]
        f = notes[nname] * (2 if k % 2 else 1)
        add(music, marimba(f), t_bar + pos * beat)
    # basse
    for pos in (0, 1.5, 2.5):
        n = int(0.5 * SR)
        tt = np.arange(n) / SR
        add(music, 0.22 * np.sin(2 * np.pi * notes[root] / 4 * tt) * env(n, 0.01, 0.25), t_bar + pos * beat)
    # kick doux
    for pos in (0, 2):
        n = int(0.25 * SR)
        tt = np.arange(n) / SR
        f = 110 * np.exp(-tt * 18) + 45
        add(music, 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.09), t_bar + pos * beat)
    # shaker (bruit filtré, doubles croches)
    for j in range(16):
        n = int(0.06 * SR)
        noise = rng.standard_normal(n)
        noise = np.diff(noise, prepend=0)              # passe-haut simple
        add(music, 0.035 * shaker_accent[j % 4] * noise * env(n, 0.001, 0.02), t_bar + j * beat / 4)
    bar += 1
    t_bar += 4 * beat

fade_in, fade_out = int(1.0 * SR), int(2.5 * SR)
music[:fade_in] *= np.linspace(0, 1, fade_in)
music[-fade_out:] *= np.linspace(1, 0, fade_out)

# ---------------------------------------------------------------- bruitages
sfx = np.zeros(N)


def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return 0.25 * np.sin(2 * np.pi * (600 + 900 * tt / 0.12) * tt) * env(n, 0.002, 0.04)


def whoosh(d=0.6):
    n = int(d * SR); noise = rng.standard_normal(n)
    k = np.hanning(n)
    sm = np.convolve(noise, np.ones(30) / 30, mode="same")
    return 0.35 * sm * k


def boom():
    n = int(0.9 * SR); tt = np.arange(n) / SR
    low = np.sin(2 * np.pi * (90 * np.exp(-tt * 4) + 35) * tt) * np.exp(-tt / 0.35)
    crash = rng.standard_normal(n) * np.exp(-tt / 0.18)
    return 0.6 * low + 0.25 * crash


def stamp():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 80 * tt) * np.exp(-tt / 0.06) + 0.15 * rng.standard_normal(n) * np.exp(-tt / 0.02)


def ding(f=1320):
    n = int(0.8 * SR); tt = np.arange(n) / SR
    return 0.16 * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.01 * tt)) * env(n, 0.002, 0.25)


def cash():
    return np.concatenate([ding(1760)[: int(0.09 * SR)], ding(2349)])


def tick():
    n = int(0.03 * SR)
    return 0.12 * rng.standard_normal(n) * env(n, 0.0005, 0.006)


events = {
    1: [(2.6, pop), (4.1, pop)],
    2: [(1.3, whoosh), (2.1, boom), (3.1, ding), (7.2, pop)],
    3: [(1.5, pop), (3.1, whoosh), (6.8, pop)],
    4: [(0.8, pop), (3.5, ding)] + [(0.9 + k * 0.09, tick) for k in range(29)],
    5: [(0.4, stamp), (7.6, cash), (10.7, ding)],
    6: [(0.0, pop), (5.5, pop), (7.3, pop), (10.4, cash), (12.1, cash)],
    7: [(0.0, whoosh), (3.4, stamp)],
    8: [(0.3, pop), (2.0, pop), (3.6, pop), (5.9, pop)],
    9: [(0.0, whoosh), (0.35, pop), (0.6, pop), (0.85, pop), (1.1, pop), (19.9, ding)],
}
for sid, lst in events.items():
    for off, fn in lst:
        add(sfx, fn(), start[sid] + off)


def write(name, sig):
    sig = np.clip(sig, -1, 1).astype(np.float32)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        f"{out_dir}/{name}"], input=sig.tobytes())
    assert p.returncode == 0


write("voice.wav", voice)
write("music.wav", music / max(1e-9, np.abs(music).max()) * 0.8)
write("sfx.wav", sfx)
print("total", TOTAL, [(s["id"], s["start"]) for s in scenes])
