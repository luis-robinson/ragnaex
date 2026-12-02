"""Conta de toque das barbas longas no peitoral (GDD aparencia-ampliada §3.2 / critério 8.3), no molde do shield_mount.py -- --check.

  blender -b --factory-startup --python tools/blender/beard_check.py -- [--sex=male,female] [--kits=generic,paladin,...]
      [--beards=wizard,braided] [--step=2] [--clips=idle,run] [--where] [--strict] [--long=wizard:0.44:0.16,braided:0.42:0.14]

--long experimenta outro looks.BEARD_LONG (desce, avança) sem editar o arquivo. `baixo` = quanto a barba desce abaixo do centro
da cabeça (m, em repouso).
Monta cada kit (com TODAS as armaduras da classe, inclusive as dos kits extras _a2/_a3), põe as barbas pedidas na cabeça e,
em cada clipe de pé (tudo menos `die`), a cada --step quadros, conta as faces da barba que cruzam o TRONCO de uma peça de
tronco (`base_body` e toda `arm_*_body_*`: faces que pesam em hips/spine/chest). Faces que pesam no pescoço ou na cabeça não
contam: a barba nasce ali (queixo sobre o pescoço), como a "full" de sempre. Faces de braço/mão/perna/ombreira vão em
`membros` (pior quadro; informativo: a mão passa na frente do queixo em vários golpes, com ou sem barba). Alvo: pior=0 em tudo.
Gola: face de peça de tronco que, em repouso, fica inteira ACIMA da base do pescoço (osso `neck`) é gorjal/gola alta, não
peitoral: ela ocupa o lugar do queixo e toda barba de mandíbula encosta nela (a `full` de sempre também). Vai em `gola`
(pior quadro; informativo) com a peça em `golas`; --strict conta a gola como peitoral.
Ponta: `longa` = o mesmo que `pior`, mas só com as faces da barba que ficam ABAIXO de onde a `full` de sempre chega (a parte
que é comprimento novo; a `full` é montada só para medir). É o número do critério 8.3: o que o COMPRIMENTO da barba cruza.
`pior` > 0 com `longa` = 0 é peça que sobe até a mandíbula (pele/gola de conjunto, máscara): as barbas antigas também cruzam.
Linha por kit e barba:  BEARD <kit> <barba> pior=<n> longa=<n> gola=<n> membros=<n> baixo=<m> clipes={clipe: n} onde={peça:osso: n} golas=[peças]
Fim:                    BEARD_TOTAL <soma dos piores>  BEARD_LONG_TOTAL <soma das longas>   (BEARD_LONG_TOTAL 0 = passou)
Barba encurtada/afastada: looks.BEARD_LONG (quanto desce, quanto avança).
"""
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import chibi_kit as ck
import looks

SKIP_CLIPS = ("die",)
FREE_BONES = ("neck", "head")
TORSO_BONES = ("hips", "spine", "chest")       # o peitoral; braço/mão que passa na frente do rosto num golpe vai em "membros" (informativo)


def arg(name, default=""):
    for a in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


def flag(name):
    return name in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def actions(rig):
    act = {t.name: t.strips[0].action for t in rig.animation_data.nla_tracks if t.strips}
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    return act


def set_clip(rig, action, frame):
    ad = rig.animation_data
    ad.action = action
    try:
        if action.slots:
            ad.action_slot = action.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def torso_faces(o, neck_z=None):
    """Índices das faces da peça que NÃO pesam no pescoço/cabeça (as que contam como peitoral) e o osso de cada uma:
    um de TORSO_BONES, "collar" (tronco inteiro acima de neck_z em repouso: gorjal) ou "limb"."""
    names = {g.index: g.name for g in o.vertex_groups}
    dom = []
    for v in o.data.vertices:
        best, w = "", 0.0
        for g in v.groups:
            if g.weight > w:
                best, w = names.get(g.group, ""), g.weight
        dom.append(best)
    keep, bones = [], []
    for p in o.data.polygons:
        free = sum(1 for k in p.vertices if dom[k] in FREE_BONES)
        if free * 2 <= len(p.vertices):
            keep.append(p.index)
            # tronco só se TODOS os vértices pesam no tronco: face de saia com um vértice colado na mão estica até o rosto
            # quando o braço sobe (pesos herdados do corpo) e não é peitoral
            if not all(dom[k] in TORSO_BONES for k in p.vertices):
                bones.append("limb")
            elif neck_z is not None and all((o.matrix_world @ o.data.vertices[k].co).z > neck_z for k in p.vertices):
                bones.append("collar")
            else:
                bones.append(dom[p.vertices[0]])
    return keep, bones


def tree(o, dg, faces=None):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in me.vertices]
    polys = [tuple(me.polygons[i].vertices) for i in faces] if faces is not None else [tuple(p.vertices) for p in me.polygons]
    t = BVHTree.FromPolygons(vs, polys) if polys else None
    e.to_mesh_clear()
    return t


def add_beards(base, styles):
    m = ck.mat("beard", ck.KIT_HAIR, 0.8)
    out = {}
    for st in styles:
        old = bpy.data.objects.get("base_beard_" + st)
        if old is not None:
            out[st] = old
            continue
        obj = ck._join(looks.beard(ck, base["b"], base["head_c"], st, m), "base_beard_" + st)
        ck.skin_rigid(obj, base["rig"], "head")
        out[st] = obj
    return out


def check_kit(sex, cid, styles, step, only_clips, where, strict=False):
    base = ck.build_kit(sex, None, cid)
    mats = ck._kit_mats()
    for suffix, table in ck.ADDON_STYLES.items():          # armaduras dos kits extras (_a2, _a3) da classe
        for key, fn in table.items():
            if cid is not None and ck.style_class(key) == cid:
                fn(base, mats)
    rig = base["rig"]
    act = actions(rig)
    beards = add_beards(base, styles)
    low = {st: base["head_c"][2] - min((o.matrix_world @ v.co).z for v in o.data.vertices) for st, o in beards.items()}
    ref = beards.get("full") or add_beards(base, ["full"])["full"]         # até onde a barba antiga mais comprida chega
    line = min((ref.matrix_world @ v.co).z for v in ref.data.vertices)
    if "full" not in styles:
        ref.hide_viewport = ref.hide_render = True
    tip = {st: {p.index for p in o.data.polygons if (o.matrix_world @ p.center).z < line} for st, o in beards.items()}
    longw = {st: 0 for st in styles}
    tips = {st: {} for st in styles}
    body = [o for o in bpy.context.scene.objects if o.type == "MESH" and (o.name == "base_body" or (o.name.startswith("arm_") and "_body_" in o.name))]
    for t in rig.animation_data.nla_tracks:
        t.mute = True
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    neck_z = None if strict else (rig.matrix_world @ rig.data.bones["neck"].head_local).z      # base do pescoço em repouso
    faces = {o.name: torso_faces(o, neck_z) for o in body}
    collar = {st: 0 for st in styles}
    collars = {st: set() for st in styles}
    kit = "%s_%s" % (cid or "generic", sex)
    worst = {st: 0 for st in styles}
    clips = {st: {} for st in styles}
    spots = {st: {} for st in styles}
    limbs = {st: 0 for st in styles}
    names = [n for n in sorted(act) if not n.startswith(SKIP_CLIPS) and (not only_clips or n in only_clips)]
    for name in names:
        a = act[name]
        f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
        for fr in range(f0, f1 + 1, step):
            set_clip(rig, a, fr)
            dg = bpy.context.evaluated_depsgraph_get()
            bt = {st: tree(o, dg) for st, o in beards.items()}
            hits = {st: 0 for st in styles}
            lhits = {st: 0 for st in styles}
            for o in body:
                t = tree(o, dg, faces[o.name][0])
                if t is None:
                    continue
                for st in styles:
                    pairs = bt[st].overlap(t)
                    bones = faces[o.name][1]
                    k = len({i for i, j in pairs if bones[j] in TORSO_BONES})
                    limb = len({i for i, j in pairs if bones[j] == "limb"})
                    limbs[st] = max(limbs[st], limb)
                    col = len({i for i, j in pairs if bones[j] == "collar"})
                    if col:
                        collar[st] = max(collar[st], col)
                        collars[st].add(o.name)
                    lk = len({i for i, j in pairs if bones[j] in TORSO_BONES and i in tip[st]})
                    if lk:
                        lhits[st] += lk
                        tips[st][o.name] = max(tips[st].get(o.name, 0), lk)
                    if k:
                        hits[st] += k
                        for bone in {bones[j] for _, j in pairs if bones[j] in TORSO_BONES}:      # peça:osso das faces tocadas
                            key = "%s:%s" % (o.name, bone)
                            spots[st][key] = max(spots[st].get(key, 0), k)
            for st in styles:
                longw[st] = max(longw[st], lhits[st])
                if hits[st]:
                    clips[st][name] = max(clips[st].get(name, 0), hits[st])
                    worst[st] = max(worst[st], hits[st])
    total = 0
    ltotal = 0
    for st in styles:
        total += worst[st]
        ltotal += longw[st]
        print("BEARD %-22s %-9s pior=%d longa=%d gola=%d membros=%d baixo=%.3f clipes=%s%s%s%s" % (kit, st, worst[st], longw[st], collar[st], limbs[st], low[st], clips[st], (" ponta=%s" % tips[st]) if tips[st] else "", (" onde=%s" % spots[st]) if where or worst[st] else "",
                                                                       (" golas=%s" % sorted(collars[st])) if collars[st] else ""))
    print("BEARD_KIT %s pecas=%d clipes=%d" % (kit, len(body), len(names)))
    return total, ltotal


def main():
    sexes = arg("--sex", "male").split(",")
    kits = arg("--kits", "generic," + ",".join(ck.CLASS_BODY)).split(",")
    styles = arg("--beards", "wizard,braided").split(",")
    step = int(arg("--step", "2"))
    only_clips = [c for c in arg("--clips").split(",") if c]
    for item in [x for x in arg("--long").split(",") if x]:
        st, drop, fwd = item.split(":")
        looks.BEARD_LONG[st] = (float(drop), float(fwd))
    print("BEARD_LONG", looks.BEARD_LONG)
    total = 0
    ltotal = 0
    for sex in sexes:
        for k in kits:
            a, b = check_kit(sex, None if k == "generic" else k, styles, step, only_clips, flag("--where"), flag("--strict"))
            total += a
            ltotal += b
    print("BEARD_TOTAL %d" % total)
    print("BEARD_LONG_TOTAL %d" % ltotal)


main()
