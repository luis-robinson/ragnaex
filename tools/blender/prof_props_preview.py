"""Prévia sem janela dos props das Profissões (prof_props.py): uma folha por prop (frente / lado / de cima / câmera do jogo
a 52°), a vara e a picareta NA MÃO do boneco (frente, lado, câmera do jogo) e filas com o boneco para a escala.
  blender -b --factory-startup --python tools/blender/prof_props_preview.py -- --out=<pasta ABSOLUTA> [--only=fishing_rod,vein_copper]
      [--export=<pasta ABSOLUTA dos GLB>] [--no_sheets] [--no_hand] [--no_lineups]
--export grava prop_<nome>.glb (prop_kit.export_scene) antes das fotos. Imprime `MODEL <nome> tris materiais` e `BOUNDS`.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chibi_kit as ck
import prop_kit
import prof_props as pp

W, H = 520, 440
HAND_AXIS = Vector((0, -0.55, 0.83)).normalized()      # eixo das armas de uma mão do kit em repouso (axe_kit.build)


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a == name:
            return "1"
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def shot(path, eye, target, ortho, res=(W, H)):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("pp_cam")
    if cam is None:
        cam = bpy.data.objects.new("pp_cam", bpy.data.cameras.new("pp_cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 200
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def stitch(paths, out, cols=0):
    import numpy as np
    tiles = []
    for p in paths:
        img = bpy.data.images.load(p)
        tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    cols = cols or len(tiles)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    a = np.concatenate(rows[::-1], axis=0)
    res = bpy.data.images.new("pp_sheet", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    bpy.data.images.remove(res)
    for p in paths:
        os.remove(p)


def game_eye(target, yaw, dist=24.0):
    a = math.radians(52)
    return (target[0] + math.sin(yaw) * dist * math.cos(a), target[1] - math.cos(yaw) * dist * math.cos(a), target[2] + dist * math.sin(a))


def bounds(objs):
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def floor(z=0.0, water=False):
    old = bpy.data.objects.get("pp_floor")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    col = (0.36, 0.6, 0.8) if water else (0.55, 0.62, 0.42)
    return ck.box("pp_floor", (30, 30, 0.02), (0, 0, z - 0.011), ck.mat("m_pp_water" if water else "m_pp_grass", col, 1.0))


def wipe():
    for o in list(bpy.context.scene.objects):
        if o.name != "pp_cam":
            bpy.data.objects.remove(o, do_unlink=True)


def piece(kind, mat4):
    """Monta o prop SEM limpar a cena, junta numa malha com materiais próprios (o `tint` do próximo não o repinta) e posiciona."""
    o = ck._join(pp.BUILDERS[kind](None), "pv_" + kind)
    for i, m in enumerate(o.data.materials):
        o.data.materials[i] = m.copy()
    o.data.transform(mat4)
    return o


def dummy(x=0.0, y=0.0):
    base = ck.build_base("pv", "male", 0.0)
    rig = base["rig"]
    rig.location = (x, y, 0)
    bpy.context.view_layer.update()
    return base


def hand_matrix(base):
    """Prop com origem na empunhadura e +Z no cabo -> mão direita em repouso, no eixo das armas do kit."""
    g = Vector(ck.hand_center(base, ".R")) + base["rig"].location
    z = HAND_AXIS
    x = Vector((1, 0, 0))
    y = z.cross(x)
    return Matrix.Translation(g) @ Matrix((x, y, z)).transposed().to_4x4()


def setup():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.36, 0.4, 0.36)


def sheets(out, only, export):
    for kind in only:
        prop_kit.build(kind)
        if export:
            prop_kit.export_scene(os.path.join(export, "prop_%s.glb" % kind), "prop_" + kind, kind)
        objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
        mats = sorted({m.name for o in objs for m in o.data.materials})
        lo, hi = bounds(objs)
        print("MODEL prop_%s %d tris materiais: %s" % (kind, tris, " ".join(mats)))
        print("BOUNDS prop_%s" % kind, [round(x, 3) for x in lo], [round(x, 3) for x in hi])
        if arg("--no_sheets"):
            continue
        held = kind in ("fishing_rod", "pickaxe")
        if not held and kind != "bobber":
            floor()
        size = hi - lo
        span = max(size.x, size.y, size.z) * 1.35
        mid = ((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, (lo.z + hi.z) * 0.5)
        tmp = [os.path.join(out, "_%s_%d.png" % (kind, i)) for i in range(4)]
        shot(tmp[0], (mid[0], -30, mid[2] + span * 0.08), mid, span)                 # frente (o lado -Y)
        shot(tmp[1], (30, mid[1], mid[2] + span * 0.08), mid, span)                  # lado (+X)
        if kind == "bobber":                 # de cima e na câmera do jogo: boiando (água na origem)
            floor(0.0, True)
        shot(tmp[2], (mid[0], mid[1], 40), (mid[0], mid[1] + 0.001, 0), span)        # de cima (frente embaixo)
        shot(tmp[3], game_eye(mid, 0.6), mid, span)                                  # câmera do jogo
        stitch(tmp, os.path.join(out, "prop_%s.png" % kind), 2)
    wipe()


def hand(out):
    for kind in ("fishing_rod", "pickaxe"):
        ck.clear()
        base = dummy()
        piece(kind, hand_matrix(base))
        floor()
        g = Vector(ck.hand_center(base, ".R"))
        print("HAND %s mao direita em repouso" % kind, [round(x, 3) for x in g])
        tall = 2.6 if kind == "fishing_rod" else 2.0
        mid = (0, -0.3 if kind == "fishing_rod" else -0.1, tall * 0.45)
        tmp = [os.path.join(out, "_hand_%s_%d.png" % (kind, i)) for i in range(4)]
        shot(tmp[0], (0, -30, mid[2]), mid, tall, (440, 520))
        shot(tmp[1], (-30, mid[1], mid[2]), mid, tall, (440, 520))
        shot(tmp[2], game_eye(mid, 0.6), mid, tall, (440, 520))
        shot(tmp[3], game_eye(mid, math.pi + 0.6), mid, tall, (440, 520))
        stitch(tmp, os.path.join(out, "hand_%s.png" % kind), 4)
    wipe()


def lineup(out, name, kinds, gap, ortho, res, rows=1, row_gap=0.0):
    """Fila na câmera do jogo (52°), com o boneco à esquerda para a escala. Linha 0 no fundo."""
    ck.clear()
    per = math.ceil(len(kinds) / rows)
    x0 = -gap * (per - 1) * 0.5 + gap * 0.4
    y0 = row_gap * (rows - 1) * 0.5
    for i, kind in enumerate(kinds):
        piece(kind, Matrix.Translation((x0 + gap * (i % per), y0 - row_gap * (i // per), 0)))
    dummy(x0 - gap * 0.85, 0)
    floor()
    mid = (0, 0, 0.4)
    shot(os.path.join(out, "lineup_%s.png" % name), game_eye(mid, 0.0), mid, ortho, res)
    wipe()


def main():
    out = arg("--out")
    os.makedirs(out, exist_ok=True)
    only = [s for s in arg("--only").split(",") if s] or list(pp.BUILDERS)
    setup()
    sheets(out, only, arg("--export"))
    if not arg("--no_hand") and not arg("--only"):
        hand(out)
    if not arg("--no_lineups") and not arg("--only"):
        ores = list(pp.ORES)
        lineup(out, "veins", ["vein_" + k for k in ores] + ["vein_empty"] + ["vein_%s_rich" % k for k in ores] + ["vein_rich"], 2.0, 17.0, (1700, 620), rows=2, row_gap=2.6)
        lineup(out, "gems", ["gem_" + k for k in pp.GEMS], 0.8, 7.0, (1400, 460))
        lineup(out, "stations", ["lapidary_bench", "cooking_station", "vein_mithril_rich", "gem_ruby", "bobber"], 2.7, 15.0, (1500, 520))
    print("preview done")


main()
