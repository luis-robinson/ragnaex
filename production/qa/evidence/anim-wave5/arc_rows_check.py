"""Onda 5: das linhas medidas por swing_compare.py (stance/swing_compare.json), quais têm arco no jogo (WeaponArcs.CLIP_ARC /
DUAL_ARC) e mudaram de lado (sweep / sweep_fast) entre os kits de antes e depois da postura por classe. Só relata.

    python production/qa/evidence/anim-wave5/arc_rows_check.py [--all]      (--all: também as linhas sem arco)
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
src = open(os.path.join(ROOT, "game/fx/weapon_arcs.gd"), encoding="utf-8").read()


def block(name):
    i = src.index("const %s := {" % name)
    return src[i:src.index("\n}", i)]


clip = dict(re.findall(r'"([a-z0-9_]+\|[a-z0-9_*]+)":\s*(\[[^\]\[]*\])', block("CLIP_ARC")))
dual = dict(re.findall(r'"([a-z0-9_]+\|[a-z0-9_*]+)":\s*(\[\[[^\]]*\],\s*\[[^\]]*\]\])', block("DUAL_ARC")))
d = json.load(open(os.path.join(ROOT, "production/qa/evidence/anim-wave5/stance/swing_compare.json"), encoding="utf-8"))
seen, flips, soft = set(), 0, 0
for r in d["all"]:
    fam = r["piece"].split("_")[2]
    key = r["clip"] + "|" + fam
    o, n = r["old"], r["new"]
    row = None
    if r["hand"] == "main" and key in clip:
        row = ("CLIP_ARC", clip[key])
    if key in dual:
        row = ("DUAL_ARC[%s]" % r["hand"], dual[key])
    if row is None and r["hand"] == "main" and (r["clip"] + "|*") in clip:
        row = ("CLIP_ARC*", clip[r["clip"] + "|*"])
    if row is None and "--all" not in sys.argv:
        continue
    k = (r["kit"], key, r["hand"], r["piece"])
    if k in seen:
        continue
    seen.add(k)
    if o["sweep"] != n["sweep"] or o["sweep_fast"] != n["sweep_fast"]:
        hard = o["sweep"] * n["sweep"] < 0 or o["sweep_fast"] * n["sweep_fast"] < 0        # trocou de sinal (não só passou do limiar de 0,10 m)
        flips += hard
        soft += not hard
        print("%s %-18s %-22s %-5s %-22s %s %s | sweep %+d->%+d fast %+d->%+d dx %+.2f->%+.2f tipo %s->%s" % (
            "TROCOU " if hard else "limiar ", r["kit"], key, r["hand"], r["piece"], row[0] if row else "-", row[1] if row else "",
            o["sweep"], n["sweep"], o["sweep_fast"], n["sweep_fast"], o["sweep_dx_m"], n["sweep_dx_m"], o["type"], n["type"]))
print("%d linhas conferidas: %d trocaram de sinal, %d só cruzaram o limiar de 0,10 m" % (len(seen), flips, soft))
