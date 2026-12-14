"""Ponta da arma no impacto: GLB x tabela de golpes (production/qa/evidence/attack-arcs/swing_table.json), mesma conta do
swing_compare.py (ponta = vértice mais longe da mão; espaço do modelo no Godot). Só mede.

    blender -b --factory-startup --python <este arquivo> -- --dir=<pasta ABSOLUTA dos GLB> [--kits=kit_berserker_male] [--out=<json>] [--tag=<rótulo>]

Linha `TIP <kit> <clipe> <peça> d=<m> (dx dy dz) lado tabela/agora`; `RESUMO` = média, mediana, pior, quantas > 0,10 m e
quantas linhas trocaram sweep/sweep_fast/tipo contra a tabela.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(HERE))
import swing_compare as sc

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=""):
    for a in ARGS:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def run():
    tab = json.load(open(os.path.join(sc.ROOT, "production/qa/evidence/attack-arcs/swing_table.json"), encoding="utf-8"))
    kits = arg("--kits", "kit_berserker_male").split(",")
    recs = []
    for kit in kits:
        rig, acts = sc.load(os.path.join(arg("--dir"), kit + ".glb"))
        for r in tab["rows"]:
            if r["kit"] != kit or r.get("bone") not in ("hand.R", "hand.L"):
                continue
            imp = int(r["impact_frame"])
            p = sc.path_of(rig, acts, r["clip"], r["piece"], r["bone"])
            if p is None:
                print("SEM", kit, r["clip"], r["piece"])
                continue
            n = sc.row_of(p, imp)
            t0 = next(q["p"] for q in r["path"] if q["k"] == 0)
            d = [n["tip_at_impact"][i] - t0[i] for i in range(3)]
            dist = math.sqrt(sum(c * c for c in d))
            flip = [x for x in ("sweep", "sweep_fast", "type") if r.get(x) != n[x]]
            recs.append({"kit": kit, "clip": r["clip"], "piece": r["piece"], "offhand": r.get("offhand"), "impact": imp, "table_tip": t0,
                         "tip": n["tip_at_impact"], "shift": [round(c, 3) for c in d], "dist": round(dist, 3),
                         "table": {x: r.get(x) for x in ("sweep", "sweep_fast", "type", "sweep_dx_m")},
                         "now": {x: n[x] for x in ("sweep", "sweep_fast", "type", "sweep_dx_m")}, "differs": flip, "h_min": n["h_min"]})
    recs.sort(key=lambda r: -r["dist"])
    for r in recs:
        print("TIP %-18s %-16s %-16s d=%.3f (%+.3f %+.3f %+.3f) sweep %+d/%+d fast %+d/%+d tipo %s/%s%s" % (
            r["kit"], r["clip"], r["piece"], r["dist"], *r["shift"], r["table"]["sweep"], r["now"]["sweep"],
            r["table"]["sweep_fast"], r["now"]["sweep_fast"], r["table"]["type"], r["now"]["type"], "  <<" if r["differs"] else ""))
    ds = sorted(r["dist"] for r in recs)
    if ds:
        print("RESUMO %s linhas=%d media=%.3f mediana=%.3f pior=%.3f acima_0.10=%d acima_0.20=%d difere_da_tabela=%d" % (
            arg("--tag", "-"), len(ds), sum(ds) / len(ds), ds[len(ds) // 2], ds[-1], sum(1 for d in ds if d > 0.10),
            sum(1 for d in ds if d > 0.20), sum(1 for r in recs if r["differs"])))
    if arg("--out"):
        with open(arg("--out"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(recs, fh, indent=1)


if __name__ == "__main__":
    run()
