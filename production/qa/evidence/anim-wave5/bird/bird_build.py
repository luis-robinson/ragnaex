"""Pássaro Arcano (form_bird): monta, mede os golpes novos (basic_a / basic_b / heavy) e, com --export, grava o GLB.

    blender -b --factory-startup --python production/qa/evidence/anim-wave5/bird/bird_build.py -- [--export=<abs assets/models>]

Linhas (espaço do modelo no Blender: frente = -Y, direita do bicho = -X, cima = +Z; no jogo frente = +Z, x igual):
  CLIP <clipe> quadros=<n>
  LOW  <clipe> min_z=<m> quadro=<n> peca=<malha>         ponto mais baixo de qualquer malha no clipe (o pássaro paira: > 0)
  HIT  <clipe> quadro=<impacto> <peça>: jogo x=<m> z=<m> altura=<m>     ponta da asa / garras no quadro do impacto
"""
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
sys.path.append(os.path.join(ROOT, "tools", "blender"))
import chibi_kit as ck
import druid_ancestral as da
import druid_sets as ds

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--export=")), None)

da.build(None, only=["bird"])
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
sc = bpy.context.scene
ad = arm.animation_data
tracks = ck._tracks(arm)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]


def world(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    e.to_mesh_clear()
    mw = np.array(e.matrix_world)
    return co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]


def base_of(bone):
    """Malha do corpo presa a um osso (a primeira, sem as armaduras frm_*)."""
    return [o for o in meshes if o.parent_bone == bone and not o.name.startswith("frm_")]


for t in ad.nla_tracks:
    t.mute = True
for clip in ds.FORM_STRIKES:
    act = tracks[clip].strips[0].action
    ad.action = act
    try:
        if act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    end = int(round(act.frame_range[1]))
    print("CLIP", clip, "quadros=%d" % end)
    best = (1e9, 0, "")
    for f in range(1, end + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        for o in meshes:
            zmin = float(world(o)[:, 2].min())
            if zmin < best[0]:
                best = (zmin, f, o.name)
    print("LOW ", clip, "min_z=%.3f quadro=%d peca=%s" % best)
    imp = ds.FORM_STRIKE_IMPACT[clip]
    sc.frame_set(imp)
    bpy.context.view_layer.update()
    for label, bone in (("asa direita", "arm_r"), ("asa esquerda", "arm_l"), ("garra direita", "leg_fr"), ("garra esquerda", "leg_fl")):
        w = np.concatenate([world(o) for o in base_of(bone)])
        i = int(w[:, 1].argmin())                 # ponto mais à frente (-Y)
        print("HIT ", clip, "quadro=%d %s: jogo x=%.2f z=%.2f altura=%.2f" % (imp, label, w[i, 0], -w[i, 1], w[i, 2]))
ad.action = None
for t in ad.nla_tracks:
    t.mute = False
if out:
    da.build(out, only=["bird"])
print("BIRD done")
