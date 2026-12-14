import sys, os, math, hashlib, importlib
import bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
root, out, tag = A[0], A[1], A[2]
sys.path.append(os.path.join(root, "tools", "blender"))
import chibi_kit as ck
import mob_kit as mk
MODELS = [("theme_bosses_a", "mob_tdg_ship_secret", [("cast_ground", 15)]), ("theme_bosses_b", "mob_tdg_temple_final", [("cast_ground", 13)])]

def play(rig, clip, frame):
    ad = rig.animation_data
    for t in ad.nla_tracks:
        t.mute = True
    act = ck._tracks(rig)[clip].strips[0].action
    for pb in rig.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    ad.action = act
    if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
        ad.action_slot = act.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()

def shot(path, target, yaw, ortho, pitch=52, res=(900, 760)):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam52")
    if cam is None:
        cam = bpy.data.objects.new("cam52", bpy.data.cameras.new("cam52")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho; cam.data.clip_end = 200
    a = math.radians(pitch); D = 30
    eye = Vector((target[0] + math.sin(yaw) * D * math.cos(a), target[1] - math.cos(yaw) * D * math.cos(a), target[2] + D * math.sin(a)))
    cam.location = eye
    cam.rotation_euler = (Vector(target) - eye).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_object_outline = True; sh.show_cavity = False; sh.show_shadows = False
sc.world = sc.world or bpy.data.worlds.new("w")
sc.world.color = (0.3, 0.5, 0.3)
os.makedirs(out, exist_ok=True)
for mod, name, extra in MODELS:
    m = importlib.import_module(mod)
    ck.clear()
    rig = m.BUILDERS[name]()
    ms = [o for o in rig.children if o.type == "MESH"]
    tris = sum(len(p.vertices) - 2 for o in ms for p in o.data.polygons)
    h = hashlib.md5()
    for clip in sorted(ck._tracks(rig)):
        act = ck._tracks(rig)[clip].strips[0].action
        fcs = []
        try:
            fcs = list(act.fcurves)
        except Exception:
            for l in act.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        fcs += list(cb.fcurves)
        h.update(clip.encode()); h.update(repr(tuple(act.frame_range)).encode())
        for fc in sorted(fcs, key=lambda f: (f.data_path, f.array_index)):
            h.update(("%s%d" % (fc.data_path, fc.array_index)).encode())
            for k in fc.keyframe_points:
                h.update(("%.4f,%.5f;" % (k.co[0], k.co[1])).encode())
    print("FINGER", tag, name, "malhas", len(ms), "tris", tris, "clipes", len(ck._tracks(rig)), "bones", ",".join(sorted(b.name for b in rig.data.bones)), "animhash", h.hexdigest())
    for o in ms:
        print("  MESH", tag, o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
    ck.box("floor52", (30, 30, 0.02), (0, 0, -0.011), ck.mat("m_floor52", (0.3, 0.52, 0.3), 1.0))
    ck.box("ref52", (0.55, 0.45, 1.7), (-3.0, 0, 0.85), ck.mat("m_ref52", (0.6, 0.2, 0.25), 1.0))
    play(rig, "idle", 1)
    tgt = (-0.6, 0, 1.0)
    shot(os.path.join(out, "%s_%s_game52.png" % (name, tag)), tgt, 0.0, 8.5)
    shot(os.path.join(out, "%s_%s_game52_q.png" % (name, tag)), tgt, 0.7, 8.5)
    shot(os.path.join(out, "%s_%s_top.png" % (name, tag)), tgt, 0.0, 8.5, 89.9)
    for clip, fr in extra:
        play(rig, clip, fr)
        shot(os.path.join(out, "%s_%s_%s%d.png" % (name, tag, clip, fr)), tgt, 0.0, 8.5)
print("shot52 done")
