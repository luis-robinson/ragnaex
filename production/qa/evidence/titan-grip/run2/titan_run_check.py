"""Confere a corrida/guarda do par de Titã no kit do Berserker montado (todas as armaduras e machados de 2 mãos):
chão (ponto mais baixo dos dois machados) e cruzamentos machado x corpo/cabeça/armadura, quadro a quadro (2 passos por quadro).

    blender -b --factory-startup --python production/qa/evidence/titan-grip/run2/titan_run_check.py -- <raiz do projeto> [--clips=run_titan,idle_titan] [--sex=male,female]

Linha: CHECK <sexo> <clipe> chao_min=<m> cruzam=<n pares malha/quadro> [malhas]. Faces dos braços (maior peso em upper_arm/forearm/hand) e luvas não contam
(o cabo fica dentro da mão). Só mede: não grava nada.
"""
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOT = ARGS[0]
sys.path.append(os.path.join(ROOT, "tools", "blender"))
import chibi_kit as ck


def arg(name, default):
    for a in ARGS:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


CLIPS = arg("--clips", "run_titan,idle_titan").split(",")
SKIP = ("gloves", "hand", "wpn_", "tmp_titan")          # a mão segura o cabo; armas não contam como corpo


ARM = ("upper_arm", "forearm", "hand")
CENTER = {}                 # id(árvore) -> centro de cada face (onde o machado cruzou, --where)


def tree(o, dg, trunk=False):
    """BVH da malha avaliada no mundo. trunk = sem as faces dos braços (vértice com o maior peso num osso do braço)."""
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    names = [g.name for g in o.vertex_groups]
    arm = set()
    if trunk:
        for v in me.vertices:
            if v.groups and names[max(v.groups, key=lambda g: g.weight).group].startswith(ARM):
                arm.add(v.index)
    polys = [tuple(p.vertices) for p in me.polygons if not arm.intersection(p.vertices)]
    co = [mw @ v.co for v in me.vertices]
    t = BVHTree.FromPolygons(co, polys, epsilon=0.0) if polys else None
    if t:
        CENTER[id(t)] = [sum((co[i] for i in p), co[0] * 0) / len(p) for p in polys]
    ev.to_mesh_clear()
    return t


for sex in arg("--sex", "male,female").split(","):
    ck.clear()
    base = ck.build_kit(sex, None, "berserker")
    rig = base["rig"]
    src = [o for o in rig.children if o.type == "MESH" and o.name.startswith("wpn_main_axe2h")]
    axes = [(o, "R") for o in src] + [(ck.mirrored_left(rig, o, "tmp_titan_%d" % i), "L") for i, o in enumerate(src)]
    body = [o for o in rig.children if o.type == "MESH" and not any(k in o.name for k in SKIP)]
    sc = bpy.context.scene
    tracks = {t.name: t for t in rig.animation_data.nla_tracks}
    for clip in CLIPS:
        for t in tracks.values():
            t.mute = t.name != clip
        act = tracks[clip].strips[0].action
        end = int(round(act.frame_range[1]))
        zmin, hits, where = 9.0, {}, {}
        f = 1.0
        while f <= end:
            sc.frame_set(int(f), subframe=f - int(f))
            dg = bpy.context.evaluated_depsgraph_get()
            bt = [(n, t) for n, t in ((o.name, tree(o, dg, True)) for o in body) if t]
            for o, side in axes:
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                zmin = min(zmin, min((ev.matrix_world @ v.co).z for v in me.vertices))
                ev.to_mesh_clear()
                at = tree(o, dg)
                for name, b in bt:
                    pairs = at.overlap(b)
                    if pairs:
                        hits.setdefault(name, set()).add(f)
                        if "--where" in ARGS and (name, side) not in where:
                            c = CENTER[id(at)][pairs[0][0]]
                            where[(name, side)] = "%s f%g %s (%.2f %.2f %.2f)" % (name, f, o.name, c.x, c.y, c.z)
            CENTER.clear()
            f += 0.5
        print("CHECK %s %s quadros=%d machados=%d corpo=%d chao_min=%.3f cruzam=%d %s" % (
            sex, clip, end, len(axes), len(body), zmin, sum(len(v) for v in hits.values()),
            " ".join("%s:%d[%s]" % (k, len(v), ",".join("%g" % x for x in sorted(v)[:6])) for k, v in sorted(hits.items()))))
        for w in where.values():
            print("  ONDE", w)
