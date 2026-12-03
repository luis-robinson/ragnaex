"""Folha de SILHUETAS dos conjuntos do nível 60 (Ato V, chibi_kit.A5_STYLES; GDD ato5-conjuntos-60 §10): cada build em
preenchimento chapado escuro, na câmera do jogo (52°), de frente e de costas, lado a lado: a build tem de ser reconhecida
só pelo contorno.
  blender -b --factory-startup --python tools/blender/concordia_silhouette.py -- --out=<pasta ABSOLUTA> [--styles=a,b] [--cols=8] [--name=silhouette]
Grava <pasta>/<name>.png (linha de cima = de frente, linha de baixo = de costas, na ordem de --styles / A5_STYLES) e imprime a ordem.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chibi_kit as ck

W, H = 250, 270


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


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


def load(p):
    import numpy as np
    img = bpy.data.images.load(p)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
    bpy.data.images.remove(img)
    os.remove(p)
    return a


def main():
    import numpy as np
    out = arg("--out")
    styles = [s for s in arg("--styles").split(",") if s] or sorted(ck.A5_STYLES)
    cols = int(arg("--cols", "8"))
    os.makedirs(out, exist_ok=True)
    tiles = []
    for style in styles:
        cid = ck.style_class(style)
        ck.build_kit_addon(ck.CLASS_BODY[cid], None, cid, "_a5", only_styles=[style])
        sc = bpy.context.scene          # clear() troca a cena: a configuração é refeita a cada estilo
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.film_transparent = False
        sc.view_settings.view_transform = "Standard"
        sh = sc.display.shading
        sh.light = "FLAT"
        sh.color_type = "SINGLE"
        sh.single_color = (0.03, 0.035, 0.05)
        sh.show_object_outline = False
        sh.show_cavity = False
        sh.show_shadows = False
        sc.world = sc.world or bpy.data.worlds.new("w")
        sc.world.color = (0.62, 0.72, 0.6)
        for o in sc.objects:
            if o.name.startswith("base_hair") or o.type == "ARMATURE":
                o.hide_render = True
        a = math.radians(52)
        pair = []
        for k, sgn in enumerate((1, -1)):
            p = os.path.join(out, "_sil_%s_%d.png" % (style, k))
            shot(p, (sgn * math.sin(0.5) * 6 * math.cos(a), -sgn * math.cos(0.5) * 6 * math.cos(a), 0.95 + 6 * math.sin(a)), (0, 0, 0.95), 2.5)
            pair.append(load(p))
        tiles.append(np.concatenate([pair[1], pair[0]], axis=0))          # imagem do Blender: linha 0 = de baixo
    while len(tiles) % cols:
        tiles.append(np.ones_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    a = np.concatenate(rows[::-1], axis=0)
    res = bpy.data.images.new("sil", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = os.path.join(out, arg("--name", "silhouette") + ".png")
    res.file_format = "PNG"
    res.save()
    print("SILHOUETTE", ",".join(styles))


main()
