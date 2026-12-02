"""Prévia sem janela da aparência (looks.py): folhas de cabelos e barbas.
  blender -b --factory-startup --python tools/blender/looks_preview.py -- --out=<pasta ABSOLUTA> [--what=hair,beard] [--sex=male,female]
      [--only=afro,mane] [--views=game,close,top,back] [--cols=6] [--stack=1] [--tag=_x] [--wear=cloth] [--kit=paladin] [--female_beards=1]
Grava <pasta>/hair_<sexo>_<vista>.png (uma célula por estilo, na ordem de looks.HAIR) e beard_<sexo>_<vista>.png.
--wear=<estilo de armadura> veste a cabeça e o tronco desse estilo (kit genérico inteiro) para conferir cabelo x chapéu: só o
"cloth" deixa o cabelo aparecer no jogo (KitModel: qualquer outra peça de cabeça esconde o cabelo). Os arquivos ganham _<estilo>.
--kit=<classe> monta o kit dessa classe (com os estilos dos kits extras _a2/_a3 dela): --wear=pal_c35 --kit=paladin --what=beard
mostra as barbas sobre um peitoral de conjunto.
Vistas: game = câmera do jogo (52°, yaw 45°), close = frente em 3/4 de perto, top = de cima, back = costas em 3/4, side = perfil.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chibi_kit as ck
import looks

HAIR_COL = (0.5, 0.28, 0.12)
BEARD_COL = (0.42, 0.24, 0.1)
W, H = 300, 340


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
    cam = bpy.data.objects.get("look_cam")
    if cam is None:
        cam = bpy.data.objects.new("look_cam", bpy.data.cameras.new("look_cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def view(name, hz):
    """(olho, alvo, escala orto) de uma vista; hz = altura do centro da cabeça."""
    a = math.radians(52)
    if name == "game":
        yaw = math.radians(35)
        return (math.sin(yaw) * 6 * math.cos(a), -math.cos(yaw) * 6 * math.cos(a), 0.95 + 6 * math.sin(a)), (0, 0, 0.95), 2.3
    if name == "close":
        return (2.6, -5, hz + 1.0), (0, 0, hz - 0.08), 1.25
    if name == "top":
        return (0, -0.6, hz + 6), (0, 0.05, hz), 1.5
    if name == "back":
        return (-2.6, 5, hz + 1.6), (0, 0, hz - 0.12), 1.5
    if name == "side":
        return (6, 0, hz + 0.3), (0, 0, hz - 0.12), 1.5
    raise ValueError(name)


def sheet(paths, out, cols):
    import numpy as np
    imgs = []
    for p in paths:
        img = bpy.data.images.load(p)
        imgs.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    while len(imgs) % cols:
        imgs.append(np.zeros_like(imgs[0]))
    rows = [np.concatenate(imgs[i:i + cols], axis=1) for i in range(0, len(imgs), cols)]
    a = np.concatenate(rows[::-1], axis=0)
    res = bpy.data.images.new("look_sheet", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    bpy.data.images.remove(res)
    for p in paths:
        os.remove(p)


def stack(paths, out):
    import numpy as np
    imgs = []
    for p in paths:
        img = bpy.data.images.load(p)
        imgs.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    a = np.concatenate(imgs[::-1], axis=0)
    res = bpy.data.images.new("look_stack", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    bpy.data.images.remove(res)
    for p in paths:
        os.remove(p)


def main():
    out = arg("--out")
    what = arg("--what", "hair,beard").split(",")
    sexes = arg("--sex", "male,female").split(",")
    only = [s for s in arg("--only").split(",") if s]
    views = arg("--views", "game,close").split(",")
    cols = int(arg("--cols", "6"))
    tag = arg("--tag", "_sel" if only else "")
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.36, 0.4, 0.36)
    os.makedirs(out, exist_ok=True)
    for sex in sexes:
        wear = arg("--wear")
        if wear:
            looks.KIT_LOOKS = "all"
            cid = arg("--kit") or None
            base = ck.build_kit(sex, None, cid)
            for table in ck.ADDON_STYLES.values():        # estilos que moram nos kits extras
                for key, fn in table.items():
                    if cid is not None and ck.style_class(key) == cid and key.startswith(wear):
                        fn(base, ck._kit_mats())
            for t in base["rig"].animation_data.nla_tracks:
                t.mute = True
            base["rig"].animation_data.action = None
            for pb in base["rig"].pose.bones:
                pb.matrix_basis.identity()
            base["looks"] = [o for o in sc.objects if o.name.startswith(looks.LOOK_PREFIXES)]
            for o in sc.objects:
                if o.type == "MESH" and o.name.startswith(("arm_", "wpn_")):
                    o.hide_render = not o.name.startswith(("arm_%s_head_" % wear, "arm_%s_body_" % wear))
            tag = "_" + wear + arg("--tag", "_sel" if only else "")
        else:
            base = looks.build_looks_kit(ck, sex)
        base["rig"].hide_render = True
        paint("hair", HAIR_COL)
        paint("beard", BEARD_COL)
        paint("m_skin", (0.94, 0.76, 0.62))
        hz = base["head_c"][2]
        objs = {o.name: o for o in base["looks"]}
        for kind in what:
            if kind == "beard" and sex == "female" and not arg("--female_beards"):
                continue
            ids = [s for s in (looks.HAIR if kind == "hair" else looks.BEARDS) if not only or s in only]
            done = []
            for vw in views:
                if kind == "beard" and vw in ("top", "back"):
                    continue
                paths = []
                for sid in ids:
                    for name, o in objs.items():
                        if name.startswith("base_hair_"):
                            o.hide_render = name != ("base_hair_" + sid if kind == "hair" else "base_hair_short")
                        elif name.startswith("base_beard_"):
                            o.hide_render = kind != "beard" or name != "base_beard_" + sid
                        else:
                            o.hide_render = name not in ("base_eyes_round", "base_brows_thin", "base_mouth_smile")
                    eye, tgt, ortho = view(vw, hz)
                    if kind == "beard" and vw == "close":
                        eye, tgt, ortho = (2.2, -5, hz + 0.3), (0, 0, hz - 0.2), 1.25
                    paths.append(os.path.join(out, "_%s_%s_%s_%s.png" % (kind, sex, vw, sid)))
                    shot(paths[-1], eye, tgt, ortho)
                done.append(os.path.join(out, "%s_%s_%s%s.png" % (kind, sex, vw, tag)))
                sheet(paths, done[-1], min(cols, len(paths)))
                print("SHEET", kind, sex, vw, len(ids))
            if arg("--stack") and len(done) > 1:      # todas as vistas numa folha só (uma faixa por vista)
                stack(done, os.path.join(out, "%s_%s%s.png" % (kind, sex, tag)))


main()
