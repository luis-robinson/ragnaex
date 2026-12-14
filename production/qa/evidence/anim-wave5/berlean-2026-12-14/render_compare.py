"""Folhas lado a lado dos kits do Berserker (GLB de verdade): por clipe, de cima para baixo
  lado: SEM postura / ANTES (lean 11) / DEPOIS  e  câmera do jogo (52°) de frente: SEM / ANTES / DEPOIS;
colunas = quadros IMPACTO-3 .. IMPACTO+2 (impacto com fundo amarelo). Faixa de cor à esquerda: cinza = sem, vermelho = antes, verde = depois.
    blender -b --factory-startup --python <este arquivo> -- --dirs=<sem>,<antes>,<depois> --out=<pasta ABSOLUTA> [--kit=kit_berserker_male]
            [--shots=atk_axe_a:wpn_main_axe+wpn_off_axe,atk_2h:wpn_main_axe2h]"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector
ARGS = sys.argv[sys.argv.index("--") + 1:]
arg = lambda n, d="": next((a.split("=", 1)[1] for a in ARGS if a.startswith(n + "=")), d)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "tools", "blender")))
import chibi_kit as ck
TW, TH = 230, 250
KEEP = ("base_body", "base_head", "arm_leather_body_all", "arm_leather_legs_legs", "arm_leather_boots_boots", "arm_leather_gloves_gloves")
A52 = math.radians(52)
VIEWS = [((-8, -0.35, 1.3), (0, -0.35, 0.75)), ((math.sin(0.6) * 8 * math.cos(A52), -math.cos(0.6) * 8 * math.cos(A52), 0.8 + 8 * math.sin(A52)), (0, -0.2, 0.7))]
SHOTS = [s.split(":") for s in arg("--shots", "atk_axe_a:wpn_main_axe+wpn_off_axe,atk_axe_b:wpn_main_axe+wpn_off_axe,atk_2h:wpn_main_axe2h,"
                                   "atk_sweep_2h:wpn_main_axe2h,atk_1h_a:wpn_main_axe+wpn_off_axe,atk_spin:wpn_main_axe2h").split(",")]
BARS = [(0.45, 0.45, 0.45), (0.8, 0.25, 0.2), (0.25, 0.7, 0.3)]


def tiles_of(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    sc = bpy.context.scene
    rig = next(o for o in sc.objects if o.type == "ARMATURE")
    for m in bpy.data.materials:
        try:
            bsdf = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
        except Exception:
            pass
        if m.name.split(".")[0] == "tint":
            m.diffuse_color = (0.55, 0.42, 0.3, 1)
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = TW, TH
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_object_outline, sh.show_cavity = "STUDIO", "MATERIAL", True, True
    sc.world = bpy.data.worlds.new("w")
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("floor", me)
    fm = bpy.data.materials.new("floor")
    fm.diffuse_color = (0.42, 0.5, 0.4, 1)
    me.materials.append(fm)
    sc.collection.objects.link(fl)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 3.2
    sc.camera = cam
    ad = rig.animation_data or rig.animation_data_create()
    for t in ad.nla_tracks:
        t.mute = True
    acts = {(a.name.split(".")[0] if a.name.split(".")[-1].isdigit() else a.name): a for a in bpy.data.actions}
    out = {}
    for clip, pieces in SHOTS:
        show = KEEP + tuple(pieces.split("+"))
        for o in sc.objects:
            if o.type == "MESH" and o.name != "floor":
                o.hide_render = o.name not in show
        a = acts[clip]
        ad.action = a
        try:
            if a.slots:
                ad.action_slot = a.slots[0]
        except Exception:
            pass
        imp = ck.IMPACT[clip]
        for vi, (eye, tgt) in enumerate(VIEWS):
            row = []
            for f in range(imp - 3, imp + 3):
                sc.frame_set(max(1, f))
                sc.world.color = (0.62, 0.56, 0.2) if f == imp else (0.33, 0.36, 0.4)
                cam.location = Vector(eye)
                cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
                p = os.path.join(arg("--out"), "_t.png")
                sc.render.filepath = p
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(p)
                row.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
                bpy.data.images.remove(img)
            out[(clip, vi)] = np.concatenate(row, axis=1)
    return out


os.makedirs(arg("--out"), exist_ok=True)
kit = arg("--kit", "kit_berserker_male")
sets = [tiles_of(os.path.join(d, kit + ".glb")) for d in arg("--dirs").split(",")]
for clip, _p in SHOTS:
    rows = []
    for vi in range(len(VIEWS)):
        for si, s in enumerate(sets):
            r = s[(clip, vi)].copy()
            r[:, :10, :3] = BARS[si % 3]
            rows.append(r)
    sheet = np.concatenate(rows[::-1], axis=0)
    res = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    res.pixels = sheet.ravel().tolist()
    res.filepath_raw = os.path.join(arg("--out"), "%s_%s.png" % (kit.replace("kit_", ""), clip))
    res.file_format = "PNG"
    res.save()
t = os.path.join(arg("--out"), "_t.png")
if os.path.exists(t):
    os.remove(t)
print("SHEETS done")
