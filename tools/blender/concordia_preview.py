"""Prévia sem janela dos conjuntos do nível 60 (Ato V, chibi_kit.A5_STYLES): frente, costas, câmera do jogo (52°, de frente e
de costas) e close da cabeça/ombros, lado a lado.
  blender -b --factory-startup --python tools/blender/concordia_preview.py -- --out=<pasta ABSOLUTA> [--styles=pal_g60,ber_e60] [--sex=male|female|class] [--export=<abs assets/models>]
Cores = as de GearCatalog.ACT5_VISUALS (espelho À MÃO em PALETTE: cor, destaque, brilho). Grava <pasta>/<estilo>_<sexo>.png.
--export = depois das fotos refaz os kits extras kit_<classe>_<sexo>_a5.glb das classes dos estilos pedidos (todas sem --styles).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chibi_kit as ck

PALETTE = {          # estilo -> (tint, tint2, tint_glow)
    "pal_g60": ((0.6, 0.525, 0.28), (0.44, 0.42, 0.43), (1.0, 0.52, 0.2)),
    "ber_e60": ((0.52, 0.455, 0.24), (0.36, 0.34, 0.35), (1.0, 0.46, 0.18)),
    "bis_s60": ((0.64, 0.565, 0.32), (0.62, 0.6, 0.6), (1.0, 0.62, 0.3)),
    "dru_w60": ((0.53, 0.5, 0.27), (0.4, 0.42, 0.38), (1.0, 0.56, 0.22)),
    "ran_c60": ((0.57, 0.5, 0.27), (0.42, 0.42, 0.4), (1.0, 0.55, 0.22)),
    "ass_l60": ((0.48, 0.43, 0.24), (0.38, 0.38, 0.41), (1.0, 0.6, 0.16)),
    "ele_f60": ((0.62, 0.535, 0.27), (0.46, 0.42, 0.42), (1.0, 0.45, 0.14)),
    "nec_i60": ((0.51, 0.46, 0.28), (0.42, 0.4, 0.46), (0.95, 0.5, 0.26)),
}
DEFAULT = ((0.58, 0.505, 0.27), (0.42, 0.41, 0.42), (1.0, 0.52, 0.2))
W, H = 400, 560


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def paint(name, col):
    m = bpy.data.materials.get(name)
    if m:
        m.diffuse_color = (*col, 1.0)


def shot(path, eye, target, ortho):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("con_cam")
    if cam is None:
        cam = bpy.data.objects.new("con_cam", bpy.data.cameras.new("con_cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def stitch(paths, out):
    import numpy as np
    rows = []
    for p in paths:
        img = bpy.data.images.load(p)
        a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        rows.append(a)
        bpy.data.images.remove(img)
    a = np.concatenate(rows, axis=1)
    res = bpy.data.images.new("con_sheet", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    bpy.data.images.remove(res)
    for p in paths:
        os.remove(p)


def main():
    out = arg("--out")
    styles = [s for s in arg("--styles").split(",") if s] or list(ck.A5_STYLES)
    sex_arg = arg("--sex", "class")
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.36, 0.4, 0.36)
    os.makedirs(out, exist_ok=True)
    for style in styles:
        cid = ck.style_class(style)
        sex = ck.CLASS_BODY[cid] if sex_arg == "class" else sex_arg
        base = ck.build_kit_addon(sex, None, cid, "_a5", only_styles=[style])
        base["rig"].hide_render = True
        for o in bpy.context.scene.objects:          # o jogo esconde o cabelo do boneco quando há peça de cabeça de conjunto
            if o.name.startswith("base_hair"):
                o.hide_render = True
        col, acc, glow = PALETTE.get(style, DEFAULT)
        paint("tint", col)
        paint("tint2", acc)
        paint("tint_glow", glow)
        paint("hair", ck.KIT_HAIR)
        tmp = [os.path.join(out, "_%s_%d.png" % (style, i)) for i in range(5)]
        shot(tmp[0], (0.9, -6, 1.5), (0, 0, 0.92), 2.35)
        shot(tmp[1], (-0.9, 6, 1.5), (0, 0, 0.92), 2.35)
        a = math.radians(52)
        shot(tmp[2], (math.sin(0.5) * 6 * math.cos(a), -math.cos(0.5) * 6 * math.cos(a), 0.9 + 6 * math.sin(a)), (0, 0, 0.9), 2.35)
        shot(tmp[3], (-math.sin(0.5) * 6 * math.cos(a), math.cos(0.5) * 6 * math.cos(a), 0.9 + 6 * math.sin(a)), (0, 0, 0.9), 2.35)
        shot(tmp[4], (1.6, -5, 2.3), (0, 0, 1.2), 1.45)
        stitch(tmp, os.path.join(out, "%s_%s.png" % (style, sex)))
        print("PREVIEW", style, sex, len([o for o in bpy.context.scene.objects if o.name.startswith("arm_")]), "malhas")
    exp = arg("--export")
    if exp:
        ck.build_kits_a5(exp, sorted({ck.style_class(s) for s in styles}))


main()
