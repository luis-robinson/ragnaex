"""Antes/depois da 3ª passada (arma fora do chão + pés que flutuam): uma folha por modelo, linha de cima = antes
(MOB_HELD=0 MOB_FLOAT=0), de baixo = depois.
Cada pose pedida sai de lado e de frente em 3/4, com o chão opaco em z = 0 (o que afunda some).
  blender -b --factory-startup --python production/qa/evidence/anim-wave5/fix-2026-12-14/wave3/render.py --
      --only=mob_bandit_chief --poses=cast_nature:6,atk_leap:13 [--out=<pasta ABSOLUTA>]"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
sys.path.append(os.path.join(ROOT, "tools", "blender"))
import chibi_kit as ck
import mob_kit as mk

ARGS = sys.argv[sys.argv.index("--") + 1:]


def arg(name, default=""):
    for a in ARGS:
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
    return default


OUT = arg("out", HERE)
POSES = [p.split(":") for p in arg("poses").split(",") if p]
W, H = 380, 460


def shot(path, eye, target, ortho):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("w3_cam")
    if cam is None:
        cam = bpy.data.objects.new("w3_cam", bpy.data.cameras.new("w3_cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 200
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load(p):
    img = bpy.data.images.load(p)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    os.remove(p)
    return a


def row(rig, name, tag):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.36, 0.4, 0.36)
    if bpy.data.objects.get("w3_floor") is None:
        ck.box("w3_floor", (14, 14, 0.02), (0, 0, -0.01), ck.mat("m_w3_floor", (0.5, 0.52, 0.46), 1.0))
    ad = rig.animation_data
    tracks = ck._tracks(rig)
    muted = [(t, t.mute) for t in ad.nla_tracks]
    for t, _m in muted:
        t.mute = True
    tiles = []
    for clip, fr in POSES:
        if clip not in tracks:
            continue
        act = tracks[clip].strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        sc.frame_set(int(fr))
        bpy.context.view_layer.update()
        hgt = float(arg("height", "1.9"))
        for i, eye in enumerate(((-12, -1.0, 0.75), (5.5, -10.5, 1.5))):
            p = os.path.join(tempfile.gettempdir(), "_w3_%s_%s_%s_%d.png" % (name, tag, clip, i))
            shot(p, eye, (0, 0, hgt * 0.42), hgt * 1.25)
            tiles.append(load(p))
    ad.action = None
    for t, m in muted:
        t.mute = m
    return np.concatenate(tiles, axis=1)


def main():
    names = [n for n in arg("only").split(",") if n]
    real = ck.export_glb
    rows = {}

    def export(rig, path):
        rows.setdefault(os.path.basename(path)[:-4], []).append(row(rig, os.path.basename(path)[:-4], os.environ.get("MOB_HELD", "all")))
    ck.export_glb = export
    try:
        for mode in ("1", "0"):                       # pixels do Blender: linha 0 = base da imagem -> depois embaixo, antes em cima
            os.environ["MOB_HELD"] = mode
            os.environ["MOB_FLOAT"] = mode
            mk.build_all(tempfile.mkdtemp(), only=set(names))
    finally:
        ck.export_glb = real
    for name, rr in rows.items():
        a = np.concatenate(rr, axis=0)
        img = bpy.data.images.new("w3", a.shape[1], a.shape[0], alpha=True)
        img.pixels = a.ravel()
        img.filepath_raw = os.path.join(OUT, "compare_%s.png" % name)
        img.file_format = "PNG"
        img.save()
        print("COMPARE", name, " ".join("%s:%s" % (c, f) for c, f in POSES))


main()
