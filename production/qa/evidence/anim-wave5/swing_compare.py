"""Onda 5: o delta de postura (chibi_kit.STANCE) mudou por onde a arma passa? Mede a ponta da arma nos kits de ANTES e DEPOIS
com a mesma conta da tabela de golpes (production/qa/evidence/attack-arcs/swing_table.json: sweep = sinal do x da ponta de
IMPACTO-2 a IMPACTO+1, sweep_fast = sinal do x do passo mais rápido, tipo pelas partes do passo mais rápido) e lista as linhas
da tabela em que o lado ou o tipo mudou. Também mede as linhas dos clipes novos (atk_claw_a/b) e grava tudo em json.

    blender -b --factory-startup --python production/qa/evidence/anim-wave5/swing_compare.py -- --old=<pasta dos GLB de antes>
            --new=<pasta dos GLB de depois> --out=<json> [--kits=kit_berserker_male,...]

Coordenadas como na tabela (espaço do modelo no Godot): x = esquerda do boneco, y = cima, z = frente. Só mede, não julga e
não escreve na tabela.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))


def arg(name, default=""):
    for a in ARGS:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


NEW_ROWS = [("kit_berserker_male", "atk_claw_a", "wpn_main_claw", "hand.R", "main", 5), ("kit_berserker_male", "atk_claw_a", "wpn_off_claw", "hand.L", "off", 5),
            ("kit_berserker_male", "atk_claw_b", "wpn_main_claw", "hand.R", "main", 5), ("kit_berserker_male", "atk_claw_b", "wpn_off_claw", "hand.L", "off", 5),
            ("kit_berserker_male", "atk_dual_a", "wpn_main_claw", "hand.R", "main", 5), ("kit_berserker_male", "atk_dual_b", "wpn_off_claw", "hand.L", "off", 5),
            ("kit_bishop_male", "atk_hammer_ground", "wpn_main_mace", "hand.R", "main", 8)]


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    acts = {}
    for a in bpy.data.actions:
        acts[a.name.split(".")[0]] = a
        acts.setdefault(a.name, a)
    return rig, acts


def bone_name(rig, name):
    for n in (name, name.replace(".", "_")):
        if n in rig.pose.bones:
            return n
    return None


def piece_obj(name):
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and (o.name == name or o.name.split(".")[0] == name):
            return o
    return None


def path_of(rig, acts, clip, piece, bone):
    """{quadro: ponta (x, y, z) no espaço do Godot} ou None."""
    act = acts.get(clip)
    obj = piece_obj(piece)
    bn = bone_name(rig, bone)
    if act is None or obj is None or bn is None:
        return None
    ad = rig.animation_data or rig.animation_data_create()
    for t in ad.nla_tracks:
        t.mute = True
    ad.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    b = rig.data.bones[bn]
    inv = rig.matrix_world.inverted()
    head = b.head_local
    pts = [inv @ (obj.matrix_world @ v.co) for v in obj.data.vertices]
    tip = max(pts, key=lambda p: (p - head).length)
    local = b.matrix_local.inverted() @ tip
    ad.action = act
    try:
        if act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    end = int(round(act.frame_range[1]))
    out = {}
    for f in range(1, end + 1):
        bpy.context.scene.frame_set(f)
        p = rig.pose.bones[bn].matrix @ local
        out[f] = (p.x, p.z, -p.y)
    ad.action = None
    return out


def row_of(p, imp):
    last = max(p)
    fr = lambda f: p[max(1, min(last, f))]
    a, b = fr(imp - 2), fr(imp + 1)
    dx = b[0] - a[0]
    steps = [(f, [fr(f + 1)[i] - fr(f)[i] for i in range(3)]) for f in range(max(1, imp - 2), imp + 1)]
    f_fast, sv = max(steps, key=lambda s: sum(c * c for c in s[1]))
    n2 = sum(c * c for c in sv) or 1e-9
    sh = [sv[0] ** 2 / n2, sv[1] ** 2 / n2, sv[2] ** 2 / n2]
    typ = "static" if math.sqrt(n2) < 0.15 else "horizontal" if sh[0] >= 0.5 else "overhead" if sh[1] >= 0.5 else "thrust" if sh[2] >= 0.5 else "diagonal"
    win = [fr(f) for f in range(imp - 4, imp + 3)]
    return {"sweep": 0 if abs(dx) < 0.10 else (1 if dx > 0 else -1), "sweep_dx_m": round(dx, 2),
            "sweep_fast": 0 if abs(sv[0]) < 0.10 else (1 if sv[0] > 0 else -1), "type": typ,
            "share_lateral": round(sh[0], 2), "share_vertical": round(sh[1], 2), "share_forward": round(sh[2], 2),
            "strike_vec": [round(c, 2) for c in sv], "fast_step": [f_fast, f_fast + 1],
            "tip_at_impact": [round(c, 3) for c in p[min(last, imp)]], "h_min": round(min(w[1] for w in win), 2),
            "reach_at_impact": round(math.hypot(p[min(last, imp)][0], p[min(last, imp)][2]), 2), "impact_frame": imp,
            "path": [{"k": f - imp, "p": [round(c, 3) for c in fr(f)]} for f in range(max(1, imp - 4), min(last, imp + 2) + 1)]}


def run():
    tab = json.load(open(os.path.join(ROOT, "production/qa/evidence/attack-arcs/swing_table.json"), encoding="utf-8"))
    kits = [k for k in arg("--kits", "kit_berserker_male,kit_assassin_male,kit_paladin_male,kit_druid_male,kit_bishop_male").split(",") if k]
    want = {}
    for r in tab["rows"]:
        if r["kit"] in kits and r.get("bone") in ("hand.R", "hand.L"):
            want.setdefault(r["kit"], []).append((r["kit"], r["clip"], r["piece"], r["bone"], r["hand"], int(r["impact_frame"]), r))
    for nr in NEW_ROWS:
        if nr[0] in kits:
            want.setdefault(nr[0], []).append(nr + (None,))
    meas = {"old": {}, "new": {}}
    for tag in ("old", "new"):
        for kit in kits:
            path = os.path.join(arg("--" + tag), kit + ".glb")
            if not os.path.exists(path):
                continue
            rig, acts = load(path)
            for (k, clip, piece, bone, hand, imp, _r) in want.get(kit, []):
                p = path_of(rig, acts, clip, piece, bone)
                if p is not None:
                    meas[tag][(k, clip, piece)] = row_of(p, imp)
                    if "%s:%s:%s" % (k, clip, piece) in arg("--trace").split(","):       # --trace=kit:clipe:peça,...: a ponta quadro a quadro
                        print("TRACE %s %s %s %s imp=%d %s" % (tag, k, clip, piece, imp, " ".join("f%d(%.2f %.2f %.2f)" % ((f,) + p[f]) for f in sorted(p))))
    out = {"changed": [], "same": 0, "new_rows": [], "all": []}
    for kit in kits:
        for (k, clip, piece, bone, hand, imp, r) in want.get(kit, []):
            key = (k, clip, piece)
            o, n = meas["old"].get(key), meas["new"].get(key)
            if n is None:
                continue
            base = {"kit": k, "clip": clip, "piece": piece, "bone": bone, "hand": hand}
            if o is None:
                out["new_rows"].append(dict(base, **n))
                print("NOVO   %-18s %-18s %-22s sweep %+d fast %+d tipo %-10s dx %+.2f passo %s ponta %s" % (
                    k, clip, piece, n["sweep"], n["sweep_fast"], n["type"], n["sweep_dx_m"], n["strike_vec"], n["tip_at_impact"]))
                continue
            d = [n["tip_at_impact"][i] - o["tip_at_impact"][i] for i in range(3)]
            rec = dict(base, old={x: o[x] for x in ("sweep", "sweep_fast", "type", "sweep_dx_m", "strike_vec", "tip_at_impact", "h_min")},
                       new={x: n[x] for x in ("sweep", "sweep_fast", "type", "sweep_dx_m", "strike_vec", "tip_at_impact", "h_min")},
                       tip_shift=[round(c, 3) for c in d], table=None if r is None else {x: r.get(x) for x in ("sweep", "sweep_fast", "type")})
            out["all"].append(rec)
            if (o["sweep"], o["sweep_fast"], o["type"]) != (n["sweep"], n["sweep_fast"], n["type"]):
                out["changed"].append(rec)
                print("MUDOU  %-18s %-18s %-22s sweep %+d->%+d fast %+d->%+d tipo %s->%s dx %+.2f->%+.2f ponta %s->%s" % (
                    k, clip, piece, o["sweep"], n["sweep"], o["sweep_fast"], n["sweep_fast"], o["type"], n["type"], o["sweep_dx_m"], n["sweep_dx_m"],
                    o["tip_at_impact"], n["tip_at_impact"]))
            else:
                out["same"] += 1
    shifts = sorted(out["all"], key=lambda r: -math.sqrt(sum(c * c for c in r["tip_shift"])))
    for r in shifts[:12]:
        print("PONTA  %-18s %-18s %-22s desvio no impacto (x, y, z) = %s" % (r["kit"], r["clip"], r["piece"], r["tip_shift"]))
    print("RESUMO iguais=%d mudaram=%d novos=%d" % (out["same"], len(out["changed"]), len(out["new_rows"])))
    if arg("--out"):
        with open(arg("--out"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    run()
