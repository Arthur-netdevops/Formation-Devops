"""Film réaliste « L'avance sur recours » : chronologie, découpage des plans et bande-son.

Usage : python3 -I plan.py <dossier_voix (n1.mp3 ...)> <dossier_build>
Écrit dans <dossier_build> : data.js (plans + dialogues minutés) et mix.wav (voix + musique + bruitages).
"""
import json
import subprocess
import sys

import numpy as np

VO, OUT = sys.argv[1], sys.argv[2]
SR = 44100

# ------------------------------------------------------------------ dialogues (mots minutés par ElevenLabs)
WHO = {"n": "M. NDONGO", "c": "LE CHAUFFEUR", "a": "CONSEILLÈRE GMC"}
LINES = {
    "n1": [("Eh !", .08, .69), ("Mon", .75, .8), ("frère,", .88, 1.24), ("tu", 1.36, 1.4), ("n'as", 1.44, 1.6), ("pas", 1.68, 1.76),
           ("vu", 1.84, 1.92), ("le", 1.96, 2), ("feu", 2.08, 2.2), ("rouge ?", 2.24, 2.8)],
    "c1": [("Pardon,", .08, .6), ("patron…", .72, 1.36), ("c'est", 1.6, 1.68), ("ma", 1.76, 1.84), ("faute.", 1.92, 2.44),
           ("Mon", 2.72, 2.88), ("assurance", 2.96, 3.28), ("va", 3.36, 3.44), ("payer.", 3.6, 4.08)],
    "n2": [("Payer", .08, .4), ("quand ?", .48, 1.24), ("Moi,", 1.28, 1.49), ("je", 1.55, 1.6), ("travaille", 1.68, 1.92),
           ("avec", 2, 2.16), ("cette", 2.21, 2.32), ("voiture", 2.36, 2.72), ("demain !", 2.8, 3.52)],
    "a1": [("Avec", 0, .28), ("l'avance", .35, .67), ("sur", .71, .84), ("recours,", .86, 1.28), ("pas", 1.56, 1.71),
           ("besoin", 1.75, 2.02), ("d'attendre.", 2.08, 2.97)],
    "a2": [("Votre", 0, .33), ("assureur", .35, 1.07), ("réclame", 1.13, 1.74), ("l'argent", 1.78, 2.36), ("à", 2.43, 2.5),
           ("l'assureur", 2.59, 3.15), ("du", 3.18, 3.3), ("taxi :", 3.36, 3.94), ("c'est", 4.26, 4.46), ("le", 4.49, 4.57),
           ("recours.", 4.62, 5.1), ("Il", 5.54, 5.67), ("a", 5.7, 5.72), ("trente", 5.77, 5.99), ("jours", 6.01, 6.18),
           ("pour", 6.2, 6.34), ("répondre.", 6.39, 7.2)],
    "a3": [("Dès", 0, .21), ("que", .24, .33), ("la", .36, .45), ("faute", .53, .8), ("est", .82, .91), ("reconnue,", .94, 1.64),
           ("votre", 1.92, 2.19), ("assureur", 2.24, 2.95), ("vous", 3.19, 3.38), ("avance", 3.45, 3.79), ("de", 3.81, 3.89),
           ("quoi", 3.97, 4.18), ("réparer,", 4.25, 4.88), ("jusqu'au", 5.12, 5.47), ("plafond", 5.54, 6.14), ("de", 6.17, 6.22),
           ("votre", 6.27, 6.49), ("contrat.", 6.53, 7.1), ("Le", 7.71, 7.85), ("reste", 7.9, 8.16), ("suit", 8.2, 8.5),
           ("quand", 8.55, 8.74), ("l'assureur", 8.77, 9.17), ("adverse", 9.24, 9.75), ("a", 9.8, 9.88), ("payé.", 9.97, 10.54)],
    "n3": [("Ah !", .5, 1.0), ("Ça,", 1.04, 1.4), ("c'est", 1.52, 1.68), ("l'assurance !", 1.71, 2.8)],
    "a4": [("L'avance", 0, .4), ("sur", .42, .57), ("recours", .6, 1.07), ("est", 1.14, 1.25), ("une", 1.35, 1.44),
           ("garantie", 1.47, 1.99), ("facultative :", 2.06, 3.16), ("demandez-la !", 3.48, 4.33), ("Suivez-nous", 4.71, 5.38),
           ("sur", 5.4, 5.52), ("Facebook,", 5.56, 6.25), ("sur", 6.57, 6.75), ("WhatsApp", 6.77, 7.3), ("au", 7.42, 7.58),
           ("695", 7.67, 9.18), ("40", 9.39, 10.12), ("82", 10.45, 11.32), ("24,", 11.65, 12.33), ("et", 12.57, 12.73),
           ("sur", 12.75, 12.88), ("TikTok :", 12.92, 13.53), ("@manicperl.", 13.85, 16.2), ("GMC", 16.64, 18.17),
           ("Assurances :", 18.68, 19.64), ("pour", 19.82, 20.02), ("nous,", 20.1, 20.39), ("l'essentiel,", 20.63, 21.46),
           ("c'est", 21.78, 22.02), ("vous !", 22.06, 22.66)],
}

# Début de chaque réplique (s). Le choc a lieu à CRASH.
CRASH = 3.7
START = {"n1": 5.5, "c1": 8.75, "n2": 13.25, "a1": 17.4, "a2": 20.75, "a3": 28.4, "n3": 39.75, "a4": 43.2}
TOTAL = round(START["a4"] + 22.7 + 2.6, 2)


def w(line, i):
    """Instant absolu du début du i-ème mot d'une réplique."""
    return START[line] + LINES[line][i][1]


# ------------------------------------------------------------------ plans : image, début, fin, mouvement de caméra
# zoom : (échelle début, échelle fin) ; pan : déplacement (x, y) en fraction ; fy : point d'intérêt vertical (format carré)
SHOTS = [
    dict(img="x1", a=0.0, b=2.1, zoom=(1.18, 1.04), pan=(0.0, 0.04), fy=0.5),
    dict(img="x2", a=2.1, b=CRASH, zoom=(1.05, 1.16), pan=(0.02, 0.0), fy=0.35),
    dict(img="s1", a=CRASH, b=START["n1"] - 0.05, zoom=(1.25, 1.12), pan=(-0.03, 0.02), fy=0.55, shake=True),
    dict(img="s2", a=START["n1"] - 0.05, b=START["c1"] - 0.1, zoom=(1.06, 1.16), pan=(0.0, -0.02), fy=0.3),
    dict(img="s3", a=START["c1"] - 0.1, b=START["n2"] - 0.1, zoom=(1.14, 1.04), pan=(0.0, 0.0), fy=0.3),
    dict(img="s4", a=START["n2"] - 0.1, b=START["a1"] - 0.35, zoom=(1.05, 1.15), pan=(-0.02, 0.0), fy=0.45),
    dict(img="s5", a=START["a1"] - 0.35, b=START["a2"] - 0.1, zoom=(1.12, 1.03), pan=(0.0, 0.0), fy=0.3, fade=0.35),
    dict(img="x4", a=START["a2"] - 0.1, b=w("a2", 8) - 0.05, zoom=(1.04, 1.12), pan=(0.0, 0.0), fy=0.3),
    dict(img="x3", a=w("a2", 8) - 0.05, b=w("a2", 11) - 0.1, zoom=(1.1, 1.03), pan=(0.0, 0.0), fy=0.35),
    dict(img="s6", a=w("a2", 11) - 0.1, b=START["a3"] - 0.1, zoom=(1.06, 1.18), pan=(0.0, 0.02), fy=0.6),
    dict(img="s7", a=START["a3"] - 0.1, b=w("a3", 13) - 0.1, zoom=(1.04, 1.14), pan=(0.0, 0.0), fy=0.45),
    dict(img="s5", a=w("a3", 13) - 0.1, b=w("a3", 18) - 0.15, zoom=(1.25, 1.35), pan=(0.0, -0.04), fy=0.25),
    dict(img="x4", a=w("a3", 18) - 0.15, b=START["n3"] - 1.4, zoom=(1.16, 1.06), pan=(0.0, 0.0), fy=0.3),
    dict(img="x5", a=START["n3"] - 1.4, b=START["n3"] + 0.2, zoom=(1.08, 1.2), pan=(0.0, 0.0), fy=0.5, fade=0.35),
    dict(img="s8", a=START["n3"] + 0.2, b=START["a4"] - 0.3, zoom=(1.04, 1.13), pan=(0.0, 0.0), fy=0.35),
    dict(img="s9", a=START["a4"] - 0.3, b=w("a4", 8) - 0.25, zoom=(1.1, 1.02), pan=(0.0, 0.0), fy=0.3, fade=0.35),
    dict(img="end", a=w("a4", 8) - 0.25, b=TOTAL, zoom=(1.0, 1.0), pan=(0.0, 0.0), fy=0.3, fade=0.4),
]

# Mentions à l'écran (texte, début, fin)
CALLOUTS = [
    dict(txt="LE RECOURS", a=w("a2", 8), b=w("a2", 11) - 0.15),
    dict(txt="30 JOURS POUR RÉPONDRE", a=w("a2", 13), b=START["a3"] - 0.2),
    dict(txt="L'ASSUREUR VOUS AVANCE L'ARGENT", a=w("a3", 8), b=w("a3", 13) - 0.2),
    dict(txt="JUSQU'AU PLAFOND DU CONTRAT", a=w("a3", 14), b=w("a3", 18) - 0.2),
    dict(txt="LE RESTE APRÈS PAIEMENT ADVERSE", a=w("a3", 19), b=START["n3"] - 1.5),
    dict(txt="GARANTIE FACULTATIVE", a=w("a4", 5), b=w("a4", 8) - 0.3),
]

subs = []
for k, st in START.items():
    subs.append(dict(who=WHO[k[0]], a=st, words=[dict(t=t, s=st + s, e=st + e) for t, s, e in LINES[k]]))
END = dict(a=w("a4", 8) - 0.25, fb=w("a4", 10), wa=w("a4", 12), tt=w("a4", 20), slogan=w("a4", 22))
data = dict(TOTAL=TOTAL, CRASH=CRASH, SHOTS=SHOTS, CALLOUTS=CALLOUTS, SUBS=subs, END=END)
with open(f"{OUT}/data.js", "w") as f:
    f.write("window.D=" + json.dumps(data, ensure_ascii=False) + ";\n")

# ------------------------------------------------------------------ audio
N = int(TOTAL * SR)
rng = np.random.default_rng(11)


def load(p):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def add(buf, sig, at, g=1.0):
    a = int(at * SR)
    if a >= len(buf):
        return
    b = min(len(buf), a + len(sig))
    buf[a:b] += g * sig[: b - a]


def env(n, attack=0.005, decay=0.3):
    tt = np.arange(n) / SR
    return np.minimum(tt / attack, 1.0) * np.exp(-tt / decay)


def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


voice = np.zeros(N)
for k, st in START.items():
    add(voice, load(f"{VO}/{k}.mp3"), st)

# Musique : nappe chaude + percussions afro légères, coupée net au choc puis reprise douce
music = np.zeros(N)
BPM = 96
beat = 60 / BPM
notes = {"C": 130.81, "D": 146.83, "E": 164.81, "F": 174.61, "G": 196.0, "A": 220.0, "B": 246.94}
prog = [["C", "E", "G"], ["A", "C", "E"], ["F", "A", "C"], ["G", "B", "D"]]


def pad(freqs, dur):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for d in (-0.4, 0.0, 0.4):
            s += np.sin(2 * np.pi * (f + d) * tt) + 0.3 * np.sin(2 * np.pi * 2 * (f + d) * tt)
    a = np.minimum(tt / 0.8, 1) * np.minimum((dur - tt) / 0.8, 1)
    return 0.025 * s * a


def marimba(freq, vol=0.1):
    n = int(0.5 * SR)
    tt = np.arange(n) / SR
    return vol * (np.sin(2 * np.pi * freq * tt) + 0.25 * np.sin(2 * np.pi * freq * 4 * tt) * np.exp(-tt / 0.05)) * env(n, 0.002, 0.2)


def kick(vol=0.3):
    n = int(0.3 * SR)
    tt = np.arange(n) / SR
    f = 100 * np.exp(-tt * 16) + 42
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12)


def shaker(vol):
    n = int(0.05 * SR)
    return vol * np.diff(rng.standard_normal(n), prepend=0) * env(n, 0.001, 0.015)


def section(t0, t1, perc=True):
    bar, t = 0, t0
    while t < t1 - 0.05:
        chord = prog[bar % 4]
        add(music, pad([notes[c] for c in chord], min(4 * beat, t1 - t) + 0.6), t)
        if perc:
            for j, pos in enumerate([0, 0.75, 1.5, 2.5, 3.0]):
                if t + pos * beat < t1:
                    add(music, marimba(notes[chord[j % 3]] * 4), t + pos * beat)
            for pos in (0, 2, 2.75):
                if t + pos * beat < t1:
                    add(music, kick(), t + pos * beat)
            for j in range(16):
                if t + j * beat / 4 < t1:
                    add(music, shaker(0.03 * [1, .4, .7, .4][j % 4]), t + j * beat / 4)
        bar += 1
        t += 4 * beat


section(0.0, CRASH - 0.05, perc=True)           # ambiance insouciante
section(START["a1"] - 0.6, TOTAL, perc=True)     # solution GMC
fi = int(0.6 * SR)
music[:fi] *= np.linspace(0, 1, fi)
fo = int(2.5 * SR)
music[-fo:] *= np.linspace(1, 0, fo)
music /= max(1e-9, np.abs(music).max())

# Tension sourde pendant la dispute (drone grave)
n = int((START["a1"] - CRASH) * SR)
tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * np.minimum(tt / 2, 1) * np.minimum((n / SR - tt) / 1.2, 1)
add(music, 0.35 * drone, CRASH + 0.3)

# Bruitages
sfx = np.zeros(N)
n = int(1.6 * SR)
tt = np.arange(n) / SR
crash = 0.9 * np.sin(2 * np.pi * (70 * np.exp(-tt * 3) + 30) * tt) * np.exp(-tt / 0.4) \
    + 0.6 * rng.standard_normal(n) * np.exp(-tt / 0.12) + 0.25 * lowpass(rng.standard_normal(n), 3) * np.exp(-tt / 0.6)
skid = int(0.7 * SR)
ts = np.arange(skid) / SR
add(sfx, 0.18 * np.sin(2 * np.pi * (900 + 300 * np.sin(ts * 40)) * ts) * np.hanning(skid), CRASH - 0.7)
add(sfx, crash, CRASH)
# ambiance de rue (bruit filtré + klaxons) pendant la dispute
n = int((START["a1"] - CRASH) * SR)
street = lowpass(rng.standard_normal(n), 60) * 0.5
add(sfx, street * np.minimum(np.arange(n) / SR / 0.5, 1) * np.minimum((n / SR - np.arange(n) / SR) / 0.8, 1), CRASH)
for at, f in ((CRASH + 2.2, 420), (START["c1"] + 4.3, 380), (START["n2"] + 3.6, 460)):
    m = int(0.35 * SR)
    hm = np.arange(m) / SR
    add(sfx, 0.08 * np.sign(np.sin(2 * np.pi * f * hm)) * np.hanning(m), at)
# whoosh aux transitions clés
def whoosh(d=0.7):
    m = int(d * SR)
    return 0.3 * lowpass(rng.standard_normal(m), 25) * np.hanning(m)
for at in (START["a1"] - 0.75, START["n3"] - 1.75, START["a4"] - 0.65, END["a"] - 0.35):
    add(sfx, whoosh(), at)
# tampon (insert s6)
m = int(0.3 * SR)
hm = np.arange(m) / SR
add(sfx, 0.5 * np.sin(2 * np.pi * 80 * hm) * np.exp(-hm / 0.06) + 0.12 * rng.standard_normal(m) * np.exp(-hm / 0.02), w("a2", 11) + 0.4)


def ding(f, v=0.12):
    m = int(0.9 * SR)
    hm = np.arange(m) / SR
    return v * (np.sin(2 * np.pi * f * hm) + 0.5 * np.sin(2 * np.pi * f * 2.01 * hm)) * env(m, 0.002, 0.3)


for at in (END["fb"], END["wa"], END["tt"]):
    add(sfx, ding(1320, 0.07), at)
add(sfx, ding(1760), END["slogan"])

# Mixage : musique baissée sous les voix (side-chain simple par enveloppe)
venv = lowpass(np.abs(voice), int(0.15 * SR))
duck = 1 - 0.7 * np.clip(venv / 0.05, 0, 1)
mix = voice * 1.0 + music * 0.20 * duck + sfx * 0.8
mix = mix / max(1e-9, np.abs(mix).max()) * 0.95
p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), f"{OUT}/mix.wav"],
                   input=mix.astype(np.float32).tobytes())
assert p.returncode == 0
print("TOTAL", TOTAL, "plans", len(SHOTS))
