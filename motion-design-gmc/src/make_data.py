"""Assemble data.js (chronologie + minutage des mots) pour la page d'animation.

Usage : python3 make_data.py <timeline.json> <words.json> <data.js>
"""
import json
import sys

tl = json.load(open(sys.argv[1]))
words = json.load(open(sys.argv[2]))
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
