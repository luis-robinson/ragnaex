"""Fotos sem janela, câmera do jogo (52 graus), dos GLB prontos (antes/depois da correção de 2026-12-14).
  blender -b --factory-startup --python render52.py -- --what=banner --models=<abs assets/models> --out=<abs png>
  blender -b --factory-startup --python render52.py -- --what=sylph  --models=<abs assets/models> --out=<abs pasta>
banner: o estandarte no lugar do jogo (MountGear.BANNER_AT/TILT/TURN) atrás de um cavaleiro de mentira (cavalo do jogo +
bola na cabeça), em 8 direções do cavaleiro (0 = olhando para a câmera... 90 = para a direita da tela).
sylph: uma tira por clipe com os quadros pedidos (--clips=idle:1+4+7+10,run:1+3+5+7,...).
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def setup():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.33, 0.5, 0.33)
    sc.render.film_transparent = False
    return sc


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    m.diffuse_color = n.inputs["Base Color"].default_value
    return new


def shot(path, target, yaw_deg, ortho, res, dist=24.0):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam52")
    if cam is None:
        cam = bpy.data.objects.new("cam52", bpy.data.cameras.new("cam52"))
        sc.collection.objects.link(cam)
    a, y = math.radians(52), math.radians(yaw_deg)
    t = Vector(target)
    eye = t + Vector((math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), math.sin(a))) * dist
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 200
    cam.location = eye
    cam.rotation_euler = (t - eye).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def stitch(paths, out, cols):
    import numpy as np
    tiles = []
    for p in paths:
        img = bpy.data.images.load(p)
        tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    a = np.concatenate(list(reversed(rows)), axis=0)
    res = bpy.data.images.new("sheet", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist()
    res.filepath_raw = out
    res.file_format = "PNG"
    res.save()
    for p in paths:
        os.remove(p)


# Godot (x, y, z) -> Blender (x, -z, y)
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def godot_basis(tilt_deg, turn_deg):
    """MountGear.banner_transform: Basis.from_euler(tilt, YXZ) * Basis(UP, turn), levado para os eixos do Blender."""
    tx, ty, tz = [math.radians(v) for v in tilt_deg]
    b = Euler((tx, ty, tz), "YXZ").to_matrix() @ Matrix.Rotation(math.radians(turn_deg), 3, "Y")
    return C @ b @ C.inverted()


def banner():
    sc = setup()
    models, out = arg("--models"), arg("--out")
    turn = float(arg("--turn", "45"))
    root = bpy.data.objects.new("rider", None)
    sc.collection.objects.link(root)
    horse = load(os.path.join(models, "mob_horse.glb"))
    for o in horse:
        if o.parent is None:
            o.parent = root
    # cavaleiro de mentira: tronco + cabeça chibi (sela ~1,0 m)
    seat = float(arg("--seat", "1.0"))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.36, location=(0, 0, seat + 1.05), segments=16, ring_count=8)
    head = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.7, location=(0, 0, seat + 0.4), vertices=10)
    body = bpy.context.active_object
    m = bpy.data.materials.new("proxy")
    m.diffuse_color = (0.8, 0.8, 0.86, 1)
    for o in (head, body):
        o.data.materials.append(m)
        o.parent = root
    prop = load(os.path.join(models, arg("--prop", "prop_pal_banner.glb")))
    at = C @ Vector((0.3, 0.34, -0.42)) + Vector((0, 0, seat))
    for o in prop:
        if o.parent is None:
            o.parent = root
            o.matrix_world = Matrix.Translation(at) @ godot_basis((-9.0, 0.0, -4.0), turn).to_4x4() @ o.matrix_world
    tmp = []
    for i, yaw in enumerate(range(0, 360, 45)):
        root.rotation_euler = (0, 0, math.radians(yaw))
        bpy.context.view_layer.update()
        p = out + "_%d.png" % i
        shot(p, (0, 0.1, 2.3), 0, 4.0, (420, 420))
        tmp.append(p)
    stitch(tmp, out, 4)


def sylph():
    sc = setup()
    models, out = arg("--models"), arg("--out")
    os.makedirs(out, exist_ok=True)
    objs = load(os.path.join(models, arg("--model", "mob_elemental_storm_2") + ".glb"))
    rig = next(o for o in objs if o.type == "ARMATURE")
    yaw = float(arg("--yaw", "30"))
    clips = [c.split(":") for c in arg("--clips", "idle:1+4+7+10+13+16,run:1+3+5+7+9+11,attack:1+3+5+7+10+13,elem_arc:1+3+5+7+10+13,elem_chain:1+3+6+8+11+15,hit:1+3+5+8,die:1+8+16+24+30").split(",")]
    acts = {a.name.split(".")[0]: a for a in bpy.data.actions}
    for clip, frames in clips:
        if clip not in acts:
            print("SEM CLIPE", clip, sorted(acts))
            continue
        ad = rig.animation_data
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        for pb in rig.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)
            pb.scale = (1, 1, 1)
        ad.action = acts[clip]
        if getattr(ad, "action_slot", None) is None and getattr(acts[clip], "slots", None):
            ad.action_slot = acts[clip].slots[0]
        tmp = []
        for f in frames.split("+"):
            sc.frame_set(int(f))
            p = os.path.join(out, "_%s_%s.png" % (clip, f))
            shot(p, (0, 0.1, 1.05), yaw, 3.0, (360, 360))
            tmp.append(p)
        stitch(tmp, os.path.join(out, "sylph_%s.png" % clip), len(tmp))


{"banner": banner, "sylph": sylph}[arg("--what", "banner")]()
print("render52 done")
