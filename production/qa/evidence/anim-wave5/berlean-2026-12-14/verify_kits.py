"""Confere os kits do Berserker antes x depois: nº de malhas, nomes e duração dos clipes, pés (tornozelo por quadro) e
tronco/quadril no impacto dos golpes.
    blender -b --factory-startup --python <este arquivo> -- --old=<pasta ABSOLUTA> --new=<pasta ABSOLUTA> [--kits=kit_berserker_male,kit_berserker_female]"""
import math, os, sys
import bpy
from mathutils import Vector
ARGS = sys.argv[sys.argv.index("--") + 1:]
arg = lambda n, d="": next((a.split("=", 1)[1] for a in ARGS if a.startswith(n + "=")), d)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "tools", "blender")))
import chibi_kit as ck


def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    sc = bpy.context.scene
    rig = next(o for o in sc.objects if o.type == "ARMATURE")
    meshes = sum(1 for o in sc.objects if o.type == "MESH")
    ad = rig.animation_data or rig.animation_data_create()
    for t in ad.nla_tracks:
        t.mute = True
    bn = lambda n: n if n in rig.pose.bones else n.replace(".", "_")
    out = {}
    for a in bpy.data.actions:
        name = a.name.split(".")[0] if a.name.split(".")[-1].isdigit() else a.name
        ad.action = a
        try:
            if a.slots:
                ad.action_slot = a.slots[0]
        except Exception:
            pass
        end = int(round(a.frame_range[1]))
        fr = {}
        for f in range(1, end + 1):
            sc.frame_set(f)
            pb = rig.pose.bones
            up = pb[bn("chest")].matrix.to_3x3() @ Vector((0, 1, 0))
            fr[f] = (pb[bn("foot.R")].matrix.to_translation().copy(), pb[bn("foot.L")].matrix.to_translation().copy(),
                     math.degrees(math.atan2(-up.y, up.z)), pb[bn("hips")].matrix.to_translation().z)
        out[name] = (end, fr)
    return meshes, out


for kit in arg("--kits", "kit_berserker_male,kit_berserker_female").split(","):
    mo, o = read(os.path.join(arg("--old"), kit + ".glb"))
    mn, n = read(os.path.join(arg("--new"), kit + ".glb"))
    same_len = all(o[c][0] == n[c][0] for c in o if c in n)
    foot = 0.0
    foot_clip = ""
    for c in o:
        if c not in n:
            continue
        for f in o[c][1]:
            if f in n[c][1]:
                d = max((o[c][1][f][i] - n[c][1][f][i]).length for i in (0, 1))
                if d > foot:
                    foot, foot_clip = d, "%s@%d" % (c, f)
    print("VERIFY %s malhas %d -> %d | clipes %d -> %d nomes_iguais=%s duracoes_iguais=%s | pior diferenca de tornozelo antes x depois = %.4f m (%s)" % (
        kit, mo, mn, len(o), len(n), sorted(o) == sorted(n), same_len, foot, foot_clip))
    for c in sorted(n):
        imp = ck.IMPACT.get(c, 0)
        if ck.stance_weight(c) >= 1.0 and imp and c in o and imp in n[c][1]:
            a, b = o[c][1][imp], n[c][1][imp]
            pk = max(range(1, n[c][0] + 1), key=lambda f: abs(n[c][1][f][2] - o[c][1][f][2]))
            print("POSE %s %-18s imp=%2d tronco %5.1f -> %5.1f graus | quadril_z %.3f -> %.3f | maior mudanca de tronco no clipe: quadro %d (%.1f -> %.1f)" % (
                kit, c, imp, a[2], b[2], a[3], b[3], pk, o[c][1][pk][2], n[c][1][pk][2]))
