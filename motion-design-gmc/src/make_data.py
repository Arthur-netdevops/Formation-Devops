"""Assemble data.js (chronologie + minutage des mots) pour la page d'animation.

Usage : python3 make_data.py <timeline.json> <words.json> <data.js>
"""
import json
import sys

tl = json.load(open(sys.argv[1]))
words = json.load(open(sys.argv[2]))
# La scène 4 a été générée seule : on reporte son minutage ici.
words["4"] = [
    {"text": "Selon", "start": 0.0, "end": 0.36}, {"text": "le", "start": 0.418, "end": 0.488},
    {"text": "code", "start": 0.557, "end": 0.801}, {"text": "CIMA,", "start": 0.824, "end": 1.289},
    {"text": "l'assureur", "start": 1.37, "end": 1.858}, {"text": "adverse", "start": 1.927, "end": 2.334},
    {"text": "a", "start": 2.38, "end": 2.45}, {"text": "trente", "start": 2.519, "end": 2.786},
    {"text": "jours", "start": 2.844, "end": 3.135}, {"text": "pour", "start": 3.17, "end": 3.39},
    {"text": "répondre.", "start": 3.448, "end": 4.272},
]
out = {}
for sid, lst in words.items():
    toks = []
    for w in lst:
        if w.get("type", "word") != "word":
            continue
        txt = w["text"].strip()
        if txt in (":", "?", "!", ";") and toks:
            toks[-1]["text"] += " " + txt
            toks[-1]["end"] = w["end"]
            continue
        toks.append({"text": txt, "start": w["start"], "end": w["end"]})
    out[sid] = toks
with open(sys.argv[3], "w") as f:
    f.write("window.TL=" + json.dumps(tl) + ";\n")
    f.write("window.WORDS=" + json.dumps(out, ensure_ascii=False) + ";\n")
print({k: len(v) for k, v in out.items()})
