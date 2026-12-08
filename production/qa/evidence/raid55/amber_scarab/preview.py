"""Prévia sem janela do Escaravelho de Âmbar (mvp_mounts._as_mount), com um boneco-régua na sela e o cavalo e o rinoceronte ao lado.
  blender -b --factory-startup --python production/qa/evidence/raid55/amber_scarab/preview.py -- --out=<pasta ABSOLUTA> [--export=<abs assets/models>]
Imprime MODEL (malhas, materiais, tris), GROUND por clipe (z mínimo) e RIDER por clipe (vértices de cabeça/pescoço dentro do
volume do cavaleiro: tem de dar 0)."""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
sys.path.append(os.path.join(ROOT, "tools", "blender"))
os.environ["MVP_MOUNT_BARDING"] = "none"
import chibi_kit as ck
import mob_kit as mk
import mvp_mounts as mm

CID = "mob_mount_amber_scarab"
W, H = 900, 900


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a == name:
            return "1"
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def shot(path, eye, target, ortho, res=(W, H)):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("pv_cam")
    if cam is None:
        cam = bpy.data.objects.new("pv_cam", bpy.data.cameras.new("pv_cam"))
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


def game_eye(target, yaw_deg, dist=12.0):
    a, yaw = math.radians(52), math.radians(yaw_deg)
    return (target[0] + math.sin(yaw) * dist * math.cos(a), target[1] - math.cos(yaw) * dist * math.cos(a), target[2] + dist * math.sin(a))


def meshes(rig):
    return [o for o in rig.children if o.type == "MESH"]


def play(rig, clip, frame):
    ad = rig.animation_data
    for t in ad.nla_tracks:
        t.mute = True
    act = ck._tracks(rig)[clip].strips[0].action
    ad.action = act
    if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
        ad.action_slot = act.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def world_verts(rig, names=None):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in meshes(rig):
        if names is not None and o.name not in names:
            continue
        ev = o.evaluated_get(dg)
        gold = {i for pg in ev.data.polygons if ev.data.materials[pg.material_index].name == "tint2" for i in pg.vertices}     # rédeas (vão à mão do cavaleiro)
        vm = {i: ev.data.materials[pg.material_index].name for pg in ev.data.polygons for i in pg.vertices}
        out += [(ev.matrix_world @ v.co, o.name if v.index not in gold else o.name + "_rein", vm.get(v.index, "")) for v in ev.data.vertices]
    return out


def rider(x0=0.0):
    """Boneco-régua (1,7 m do jogo / HORSE_SCALE 1,75 = 0,97 nas unidades da montaria), sentado onde o jogo o põe."""
    m = ck.mat("m_pv_rider", (0.55, 0.62, 0.8), 1.0)
    hs = mk.HIP
    out = [ck.box("pv_torso", (0.3, 0.2, 0.34), (x0, -0.02, hs + 0.5), m), mk.blob("pv_head", 0.19, (x0, -0.03, hs + 0.83), m)]
    for sx in (-1, 1):
        out.append(ck.tube("pv_leg%d" % sx, (x0 + sx * 0.1, -0.02, hs + 0.36), (x0 + sx * 0.2, -0.06, hs + 0.02), 0.06, 0.07, m, 6))
        out.append(ck.tube("pv_arm%d" % sx, (x0 + sx * 0.17, -0.02, hs + 0.62), (x0 + sx * 0.08, -0.2, hs + 0.42), 0.045, 0.045, m, 6))
    return out


def main():
    out = arg("--out")
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.36, 0.4, 0.36)
    ck.clear()
    rig = mm.BUILDERS[CID]()
    for o in bpy.context.scene.objects:
        if "." in o.name:
            o.name = o.name.replace(".", "_")
    if arg("--export"):
        mk.lp.export_glb(os.path.join(arg("--export"), CID + ".glb"), [rig])
    ms = meshes(rig)
    tris = sum(len(p.vertices) - 2 for o in ms for p in o.data.polygons)
    mats = sorted({m.name for o in ms for m in o.data.materials})
    print("MODEL", CID, len(ms), "malhas", len(rig.data.bones), "ossos", tris, "tris", len(mats), "materiais:", " ".join(mats), "| clipes:", " ".join(sorted(ck._tracks(rig))))
    print("MESHES", " ".join("%s:%d" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in sorted(ms, key=lambda q: q.name)))
    for clip in sorted(ck._tracks(rig)):
        act = ck._tracks(rig)[clip].strips[0].action
        worst, wf, low, inside, near, who = 1e9, 0, "", 0, 1e9, {}
        for f in range(1, int(round(act.frame_range[1])) + 1):
            play(rig, clip, f)
            # o cavaleiro acompanha o osso body: mede no espaço dele
            inv = (rig.matrix_world @ rig.pose.bones["body"].matrix).inverted() @ (rig.matrix_world @ rig.data.bones["body"].matrix_local)
            for p, n, mt in world_verts(rig):
                if p.z < worst:
                    worst, wf, low = p.z, f, n
                if n in ("as_head", "as_neck"):
                    q = inv @ p
                    # volume do cavaleiro: tronco, braços e cabeça chibi acima da sela
                    d = max(abs(q.x) - 0.3, -0.3 - q.y, q.y - 0.3, (mk.HIP + 0.3) - q.z)
                    near = min(near, d)
                    inside += d < 0
                    if d < 0:
                        who[n + "/" + mt] = who.get(n + "/" + mt, 0) + 1
        print("GROUND %s %-5s %.4f (quadro %d) %s" % (CID, clip, worst, wf, low))
        print("RIDER  %s %-5s dentro=%d folga=%.3f %s" % (CID, clip, inside, near, who))
    ck.box("pv_floor", (14, 14, 0.02), (0, 0, -0.011), ck.mat("m_pv_floor", (0.5, 0.52, 0.46), 1.0))
    play(rig, "idle", 1)
    mid = (0, -0.05, 0.75)
    orth = 2.7
    shot(os.path.join(out, "side.png"), (-12, mid[1], 0.9), mid, orth)
    shot(os.path.join(out, "front.png"), (0.0, -12, 1.0), (0, 0, 0.85), orth)
    shot(os.path.join(out, "back.png"), (0.0, 12, 1.0), (0, 0, 0.85), orth)
    shot(os.path.join(out, "top.png"), (0, mid[1], 20), (0, mid[1] - 0.001, 0), orth)
    shot(os.path.join(out, "game_front_norider.png"), game_eye(mid, 45), mid, orth)
    dummy = rider()
    for yaw, tag in ((45, "front"), (135, "back"), (-90, "side")):
        shot(os.path.join(out, "game_%s.png" % tag), game_eye(mid, yaw), mid, orth)
    shot(os.path.join(out, "side_rider.png"), (-12, mid[1], 0.9), mid, orth)
    shot(os.path.join(out, "front_rider.png"), (0.0, -12, 1.0), (0, 0, 0.85), orth)
    for clip, fr in (("run", 5), ("run", 11), ("walk", 6), ("walk", 20)):
        play(rig, clip, fr)
        shot(os.path.join(out, "pose_%s_%02d.png" % (clip, fr)), (-12, mid[1], 0.9), mid, orth)
        shot(os.path.join(out, "pose_%s_%02d_game.png" % (clip, fr)), game_eye(mid, 45), mid, orth)
    play(rig, "idle", 1)
    # ao lado do cavalo e do Rinoceronte Couraçado (mesma câmera do jogo): tem de ler como outro bicho
    for i, (x, make) in enumerate(((1.7, mk.horse), (-1.8, mm.BUILDERS["mob_mount_armored_rhino"]))):
        for n in ("tint", "tint2"):
            if n in bpy.data.materials:
                bpy.data.materials[n].name = "pv%d_%s" % (i, n)
        other = make()
        other.location.x = x
        play(other, "idle", 1)
        dummy += rider(x)
    play(rig, "idle", 1)
    c2 = (0.0, -0.05, 0.75)
    shot(os.path.join(out, "compare_game.png"), game_eye(c2, 45), c2, 5.6, (1600, 900))
    shot(os.path.join(out, "compare_game_far.png"), game_eye(c2, 30), c2, 11.0, (1600, 900))
    shot(os.path.join(out, "compare_top.png"), (0, -0.05, 20), (0, -0.051, 0), 5.6, (1600, 900))
    print("preview done")


main()
