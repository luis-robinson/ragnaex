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
    # Ato IV (nível 55, kit extra _a4; Balance.ACT4_COLORS, espelho à mão)
    "ber_e55": ((0.78, 0.82, 0.66), (0.66, 0.46, 0.2), (0.55, 0.78, 0.32)),
    "ber_g55": ((0.74, 0.78, 0.62), (0.62, 0.4, 0.18), (0.52, 0.74, 0.3)),
    "ber_m55": ((0.76, 0.8, 0.64), (0.7, 0.5, 0.22), (0.58, 0.8, 0.34)),
    "pal_g60": ((0.6, 0.525, 0.28), (0.44, 0.42, 0.43), (1.0, 0.52, 0.2)),
    "ber_e60": ((0.52, 0.455, 0.24), (0.36, 0.34, 0.35), (1.0, 0.46, 0.18)),
    "bis_s60": ((0.64, 0.565, 0.32), (0.62, 0.6, 0.6), (1.0, 0.62, 0.3)),
    "dru_w60": ((0.53, 0.5, 0.27), (0.4, 0.42, 0.38), (1.0, 0.56, 0.22)),
    "ran_c60": ((0.57, 0.5, 0.27), (0.42, 0.42, 0.4), (1.0, 0.55, 0.22)),
    "ass_l60": ((0.48, 0.43, 0.24), (0.38, 0.38, 0.41), (1.0, 0.6, 0.16)),
    "ele_f60": ((0.62, 0.535, 0.27), (0.46, 0.42, 0.42), (1.0, 0.45, 0.14)),
    "nec_i60": ((0.51, 0.46, 0.28), (0.42, 0.4, 0.46), (0.95, 0.5, 0.26)),
    "pal_c60": ((0.56, 0.52, 0.27), (0.42, 0.44, 0.41), (1.0, 0.56, 0.22)),
    "ber_g60": ((0.5, 0.445, 0.22), (0.35, 0.34, 0.33), (1.0, 0.58, 0.16)),
    "bis_i60": ((0.65, 0.57, 0.3), (0.6, 0.58, 0.57), (1.0, 0.6, 0.26)),
    "dru_b60": ((0.52, 0.47, 0.25), (0.4, 0.4, 0.37), (1.0, 0.6, 0.18)),
    "ran_a60": ((0.55, 0.51, 0.27), (0.4, 0.42, 0.39), (1.0, 0.55, 0.22)),
    "ass_d60": ((0.5, 0.46, 0.25), (0.37, 0.39, 0.4), (1.0, 0.56, 0.2)),
    "ele_g60": ((0.6, 0.53, 0.28), (0.47, 0.46, 0.47), (1.0, 0.62, 0.2)),
    "nec_c60": ((0.5, 0.44, 0.26), (0.4, 0.38, 0.43), (0.96, 0.48, 0.24)),
    "pal_t60": ((0.63, 0.55, 0.29), (0.45, 0.43, 0.43), (1.0, 0.54, 0.2)),
    "ber_m60": ((0.5, 0.44, 0.24), (0.36, 0.34, 0.36), (1.0, 0.48, 0.2)),
    "bis_b60": ((0.6, 0.52, 0.3), (0.58, 0.56, 0.57), (0.98, 0.52, 0.26)),
    "dru_x60": ((0.54, 0.51, 0.27), (0.41, 0.43, 0.39), (1.0, 0.58, 0.22)),
    "ran_l60": ((0.53, 0.47, 0.24), (0.4, 0.4, 0.37), (1.0, 0.6, 0.17)),
    "ass_c60": ((0.52, 0.46, 0.26), (0.4, 0.39, 0.42), (1.0, 0.55, 0.24)),
    "ele_r60": ((0.64, 0.56, 0.29), (0.47, 0.45, 0.45), (1.0, 0.6, 0.22)),
    "nec_s60": ((0.5, 0.45, 0.27), (0.42, 0.4, 0.45), (0.96, 0.52, 0.28)),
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


def _suffix(style):
    """Kit extra do estilo: …55 = Ato IV (_a4), …60 = Ato V (_a5)."""
    return "_a4" if style.endswith("55") else "_a5"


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
        base = ck.build_kit_addon(sex, None, cid, _suffix(style), only_styles=[style])
        base["rig"].hide_render = True
        for o in bpy.context.scene.objects:          # o jogo esconde o cabelo do boneco quando há peça de cabeça de conjunto
            if o.name.startswith("base_hair"):
                o.hide_render = True
        col, acc, glow = PALETTE.get(style, PALETTE["ber_e55"] if style.endswith("55") else DEFAULT)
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
        for suf in sorted({_suffix(s) for s in styles}):
            ck.build_kits_addon(exp, sorted({ck.style_class(s) for s in styles if _suffix(s) == suf}), suf)


main()
