"""Folhas grandes dos chefes da raide R1 (lumeria_raid.py): <modelo>_views.png (frente, costas, lado), <modelo>_game.png
(câmera do jogo 52 graus, frente e costas) e <modelo>_poses_N.png (câmera do jogo + lado por pose).
  blender -b --factory-startup --python production/qa/evidence/dg60/m5/models/preview.py -- [--only=a,b] [--poses=idle:1,attack:5]"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "..", "..", "..", "..", "tools", "blender"))
import chibi_kit as ck
import mob_kit as mk
import lumeria_raid as lr
import lumeria_mobs as lm

def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default

def shot(path, eye, target, ortho, res):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho; cam.data.clip_end = 200
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def stitch(paths, out):
    rows = []
    for q in paths:
        img = bpy.data.images.load(q)
        rows.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    a = np.concatenate(rows, axis=1)
    res = bpy.data.images.new("sheet", a.shape[1], a.shape[0], alpha=True)
    res.pixels = a.ravel().tolist(); res.filepath_raw = out; res.file_format = "PNG"; res.save()
    bpy.data.images.remove(res)
    for q in paths:
        os.remove(q)

def eye52(t, yaw, dist=14.0):
    a = math.radians(52)
    return (t[0] + math.sin(yaw) * dist * math.cos(a), t[1] - math.cos(yaw) * dist * math.cos(a), t[2] + dist * math.sin(a))

def play(rig, clip, frame):
    ad = rig.animation_data
    for t in ad.nla_tracks:
        t.mute = True
    for pb in rig.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    if clip is None:
        ad.action = None
    else:
        act = ck._tracks(rig)[clip].strips[0].action
        ad.action = act
        if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
            ad.action_slot = act.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()

sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "FLAT" if arg("--flat") else "STUDIO"; sh.color_type = "MATERIAL"; sh.show_object_outline = True; sh.show_cavity = True
sc.view_settings.view_transform = "Standard"
sc.world = sc.world or bpy.data.worlds.new("w")
only = [s for s in arg("--only").split(",") if s] or list(lr.BUILDERS)
poses = [q.split(":") for q in arg("--poses", "idle:1,attack:5,cast_ground:10,summon:11,shout:7,die:30").split(",") if q]
for name in only:
    ck.clear()
    rig = lr.BUILDERS[name]()
    ck.box("floor", (16, 16, 0.02), (0, 0, -0.011), ck.mat("m_floor", (0.3, 0.33, 0.3), 1.0))
    if arg("--ref"):
        ref = lm.vessaline("ref"); ref.location = (3.2, 0, 0)
    play(rig, None, 1)
    zs = [(o.matrix_world @ Vector(c)).z for o in rig.children if o.type == "MESH" for c in o.bound_box]
    hgt = max(zs)
    mid = (0, 0.3 if "bride" in name else 0, hgt * 0.5)
    orth = hgt * 1.45
    T = lambda i: os.path.join(HERE, "_%s_%d.png" % (name, i))
    shot(T(0), (0.6, -14, hgt * 0.7), mid, orth, (640, 720)); shot(T(1), (-0.6, 14, hgt * 0.7), mid, orth, (640, 720)); shot(T(2), (-14, 0.3, hgt * 0.7), mid, orth * 1.25, (800, 720))
    stitch([T(0), T(1), T(2)], os.path.join(HERE, name + "_views.png"))
    shot(T(0), eye52(mid, 0.45), mid, orth * 1.25, (760, 720)); shot(T(1), eye52(mid, math.pi - 0.6), mid, orth * 1.25, (760, 720))
    hc = (0, -0.1, hgt * 0.82)
    shot(T(2), (1.5, -9, hgt * 0.95), hc, hgt * 0.45, (560, 720))
    stitch([T(0), T(1), T(2)], os.path.join(HERE, name + "_game.png"))
    for n0 in range(0, len(poses), 3):
        tp = []
        for i, (clip, fr) in enumerate(poses[n0:n0 + 3]):
            play(rig, clip, int(fr))
            shot(T(10 + i * 2), eye52(mid, 0.7), mid, orth * 1.4, (560, 640)); tp.append(T(10 + i * 2))
            shot(T(11 + i * 2), (-14, -2.5, 1.2), (0, 0, hgt * 0.45), orth * 1.4, (480, 640)); tp.append(T(11 + i * 2))
        stitch(tp, os.path.join(HERE, "%s_poses_%d.png" % (name, n0 // 3 + 1)))
print("preview done")
