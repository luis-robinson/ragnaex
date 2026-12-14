"""Monstros humanoides do kit: refaz (ou só mede) os GLBs com os clipes das ondas 2/3 (mob_wave.py) e imprime, por modelo,
o que os clipes tocados fazem com o chão e quando o corpo deita na morte.

    blender -b --factory-startup --python tools/blender/mob_wave_check.py -- [--only=mob_a,mob_b] [--export=<abs assets/models>]
                                                                           [--part=i/n] [--list] [--trace=clipe,clipe] [--survey]
    MOB_WAVE=0 no ambiente = clipes de antes (A/B; não use com --export).

Sem --only: todos os humanoides do kit com clipes de monstro (mob_kit.build_all(list_only=True)); --part=i/n = a fatia i de n
(vários Blender em paralelo). Linhas:
  CLIPS <modelo> <clipe>:<quadros> ...
  LOW   <modelo> <clipe> min=<m> quadro=<n> peca=<malha>     (ponto mais baixo de qualquer malha nos clipes de golpe tocados)
  SINK  <modelo> <clipe> ... worst=<m> (--survey: quanto o tornozelo desce abaixo do quadro 1, em TODOS os clipes; R/L/H em cm por quadro)
  DIE   <modelo> deitado=<quadro> (<s>) cabeca: <z por quadro, de 2 em 2>   (deitado = 1º quadro com o peito a <= 0,05 m do pouso)
"""
import os
import sys
import tempfile

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import chibi_kit as ck
import mob_kit as mk

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CHECK = ("attack", "atk_spin", "atk_sweep", "atk_2h", "atk_bow", "atk_shoot_multi", "atk_bow_charge", "atk_axe_a", "atk_axe_b", "atk_throw", "die")
TRACE = [a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--trace=")]
TRACE = TRACE[0] if TRACE else []


def arg(name, default=None):
    for a in ARGS:
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
    return default


def _lowest(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    best = (1e9, "")
    for o in objs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        e.to_mesh_clear()
        mw = np.array(e.matrix_world)
        z = float((co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])[:, 2].min())
        if z < best[0]:
            best = (z, o.name)
    return best


def survey(rig, name, tracks):
    """Tornozelos de TODOS os clipes contra o quadro 1 do próprio clipe (linhas SINK; cm por quadro: pé R, pé L, quadril)."""
    ad = rig.animation_data
    sc = bpy.context.scene
    feet = [b for b in ("foot.R", "foot.L") if b in rig.pose.bones]
    if len(feet) < 2 or "hips" not in rig.pose.bones:
        print("SINK ", name, "sem pernas do kit")
        return
    idle = None
    for clip in ["idle"] + sorted(n for n in tracks if n != "idle"):
        if clip not in tracks:
            continue
        act = tracks[clip].strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        end = int(round(act.frame_range[1]))
        rows = []
        for f in range(1, end + 1):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            rows.append([(rig.matrix_world @ rig.pose.bones[b].matrix).to_translation().z for b in feet + ["hips"]])
        if idle is None:
            idle = rows[0]
        ref = rows[0]
        worst = (0.0, 1, "-")
        vsidle = 0.0                                                  # o mesmo contra o quadro 1 do idle (mob_wave.PLANT_IDLE_REF)
        for i, r in enumerate(rows):
            for k in (0, 1):
                d = r[k] - ref[k]
                vsidle = min(vsidle, r[k] - idle[k])
                if d < worst[0]:
                    worst = (d, i + 1, feet[k])
        print("SINK ", name, clip, "end=%d ref=%.3f/%.3f idle=%.3f/%.3f worst=%.3f quadro=%d pe=%s vsidle=%.3f" % (end, ref[0], ref[1], idle[0], idle[1], worst[0], worst[1], worst[2], vsidle),
              "R=" + ",".join("%.0f" % ((r[0] - ref[0]) * 100) for r in rows),
              "L=" + ",".join("%.0f" % ((r[1] - ref[1]) * 100) for r in rows),
              "H=" + ",".join("%.0f" % ((r[2] - ref[2]) * 100) for r in rows))
    ad.action = None


def measure(rig, name):
    ad = rig.animation_data
    tracks = ck._tracks(rig)
    print("CLIPS", name, " ".join("%s:%d" % (n, round(t.strips[0].action.frame_range[1])) for n, t in sorted(tracks.items())))
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    muted = [(t, t.mute) for t in ad.nla_tracks]
    for t, _m in muted:
        t.mute = True
    sc = bpy.context.scene
    if "--survey" in ARGS:
        survey(rig, name, tracks)
    for clip in CHECK:
        if clip not in tracks:
            continue
        act = tracks[clip].strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        end = int(round(act.frame_range[1]))
        if clip == "die":
            head, chest = [], []
            for f in range(1, end + 1):
                sc.frame_set(f)
                bpy.context.view_layer.update()
                head.append((rig.matrix_world @ rig.pose.bones["head"].matrix).to_translation().z)
                chest.append((rig.matrix_world @ rig.pose.bones["chest"].matrix).to_translation().z)
            land = min(chest[14:])
            down = next(i + 1 for i, z in enumerate(chest) if z <= land + 0.05)
            print("DIE  ", name, "deitado=%d (%.2f s)" % (down, (down - 1) / 24.0), "cabeca:", " ".join("%.2f" % z for z in head[::2]))
            continue
        best = (1e9, 0, "")
        for f in range(1, end + 1):
            sc.frame_set(f)
            z, o = _lowest(objs)
            if z < best[0]:
                best = (z, f, o)
        print("LOW  ", name, clip, "min=%.3f quadro=%d peca=%s" % best)
        if clip in TRACE:
            row = []
            for f in range(1, end + 1):
                sc.frame_set(f)
                z, _o = _lowest(objs)
                ank = min((rig.matrix_world @ rig.pose.bones[b].matrix).to_translation().z for b in ("foot.R", "foot.L"))
                row.append("%d:%.3f/%.3f" % (f, z, ank))
            print("TRACE", name, clip, "(quadro:min/tornozelo)", " ".join(row))
    ad.action = None
    for t, m in muted:
        t.mute = m
    ck._reset_pose(rig)
    sc.frame_set(1)


def main():
    names = mk.build_all(None, list_only=True)
    only = arg("only")
    if only:
        names = [n for n in names if n in only.split(",")]
    part = arg("part")
    if part:
        i, n = [int(x) for x in part.split("/")]
        names = names[i - 1::n]
    if "--list" in ARGS:
        print("HUMANOIDS", len(names), ",".join(names))
        return
    out = arg("export")
    real = ck.export_glb

    def export(rig, path):
        measure(rig, os.path.basename(path)[:-4])
        if out:
            real(rig, path)
    ck.export_glb = export
    try:
        mk.build_all(out or tempfile.mkdtemp(), only=set(names))
    finally:
        ck.export_glb = real
    print("MOB_WAVE_CHECK done", len(names))


main()
