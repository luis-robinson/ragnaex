"""Kit modular chibi (estilo Tree of Savior): corpo base masculino/feminino com edge loops limpos,
rig deformável, armaduras conformadas ao corpo (mesmos pesos) e armas presas na mão.

Rodar dentro do Blender (MCP ou headless):
    import sys; sys.path.append(r"C:/Users/luisf/Desktop/projects/ragnaex/tools/blender")
    import chibi_kit as ck; ck.preview()          # monta masculino + feminino lado a lado

Ideia: o corpo nasce de um "esqueleto de vértices" + modificador Skin (+ Subdivision) -> malha só de
quads com loops nas juntas. Armaduras = cópia da região do corpo empurrada pra fora + Solidify, então
herdam os vertex groups e deformam igual ao corpo. Tudo usa o mesmo rig -> peças trocáveis.
Frente do personagem = -Y. Direita do personagem (.R) = -X.
"""
import bpy
import bmesh
import json
import math
import os
import sys
from mathutils import Euler, Matrix, Quaternion, Vector

# ---------------------------------------------------------------------------
# proporções (unidades = metros do jogo; altura total ~1.7 com a cabeça chibi)
# ---------------------------------------------------------------------------
BODIES = {
    "male": dict(shoulder=0.215, hip=0.088, pelvis=0.165, waist=0.155, chest=0.185, upper=0.17,
                 arm=0.07, elbow=0.06, wrist=0.05, hand=0.058, thigh=0.088, knee=0.072, ankle=0.064,
                 toe=0.07, neck=0.065, depth=0.8, head=0.34),
    "female": dict(shoulder=0.19, hip=0.09, pelvis=0.17, waist=0.13, chest=0.165, upper=0.15,
                   arm=0.06, elbow=0.052, wrist=0.043, hand=0.05, thigh=0.086, knee=0.066, ankle=0.056,
                   toe=0.062, neck=0.056, depth=0.8, head=0.34),
    # corpos de monstro (mob_kit.humanoid(body=...)): troll = ombros largos, braços compridos e grossos, cabeça menor;
    # brute = orc chefe, mais largo que o corpo comum. "arm_len" estica o braço a partir do ombro.
    "troll": dict(shoulder=0.3, hip=0.115, pelvis=0.2, waist=0.21, chest=0.25, upper=0.24,
                  arm=0.1, elbow=0.088, wrist=0.084, hand=0.1, thigh=0.108, knee=0.09, ankle=0.08,
                  toe=0.09, neck=0.09, depth=0.86, head=0.31, arm_len=1.3),
    "brute": dict(shoulder=0.262, hip=0.1, pelvis=0.185, waist=0.18, chest=0.22, upper=0.21,
                  arm=0.086, elbow=0.075, wrist=0.066, hand=0.076, thigh=0.1, knee=0.082, ankle=0.072,
                  toe=0.08, neck=0.08, depth=0.85, head=0.34, arm_len=1.1),
}
# alturas das juntas (z)
Z = dict(ankle=0.07, knee=0.2, hip=0.34, pelvis=0.38, waist=0.54, chest=0.7, upper=0.82,
         neck=0.9, neck_top=0.99, head=1.31)

SKIN = (0.98, 0.84, 0.72)


# ---------------------------------------------------------------------------
# cena / materiais
# ---------------------------------------------------------------------------
def clear():
    """Limpa SÓ a cena ativa (objetos + dados órfãos criados por nós)."""
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions):
        for b in list(coll):
            if b.users == 0:
                coll.remove(b)


def mat(name, color, rough=0.9, emission=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    m.diffuse_color = (*color, 1.0)
    return m


def _link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def _bake(obj):
    """Aplica todos os modificadores (sem bpy.ops) e devolve o mesmo objeto."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    old = obj.data
    obj.modifiers.clear()
    obj.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return obj


def _smooth(me):
    for p in me.polygons:
        p.use_smooth = True


# ---------------------------------------------------------------------------
# rig
# ---------------------------------------------------------------------------
def joints(b):
    S, H = b["shoulder"], b["hip"]
    L = b.get("arm_len", 1.0)
    j = {
        "root": (0, 0, 0), "pelvis": (0, 0, Z["pelvis"]), "waist": (0, 0, Z["waist"]),
        "chest": (0, 0, Z["chest"]), "upper": (0, 0, Z["upper"]), "neck": (0, 0, Z["neck"]),
        "neck_top": (0, 0, Z["neck_top"]), "head_top": (0, 0, Z["head"] + b["head"]),
    }
    for side, sx in ((".R", -1), (".L", 1)):
        j["shoulder" + side] = (sx * S, 0, Z["upper"] + 0.01)
        j["elbow" + side] = (sx * (S + 0.045 * L), 0.0, Z["upper"] - 0.15 * L)
        j["wrist" + side] = (sx * (S + 0.075 * L), -0.01, Z["upper"] - 0.29 * L)
        j["hand_tip" + side] = (sx * (S + 0.085 * L), -0.02, Z["upper"] - 0.37 * L)
        j["hip" + side] = (sx * H, 0, Z["hip"])
        j["knee" + side] = (sx * H, -0.005, Z["knee"])
        j["ankle" + side] = (sx * H, 0.0, Z["ankle"])
        j["toe" + side] = (sx * H, -0.1, 0.03)
    return j


def bone_defs(j):
    """nome: (cabeça, cauda, pai)"""
    d = {
        "root": (j["root"], (0, 0, 0.12), None),
        "hips": (j["pelvis"], j["waist"], "root"),
        "spine": (j["waist"], j["chest"], "hips"),
        "chest": (j["chest"], j["neck"], "spine"),
        "neck": (j["neck"], j["neck_top"], "chest"),
        "head": (j["neck_top"], j["head_top"], "neck"),
    }
    for s in (".R", ".L"):
        d["upper_arm" + s] = (j["shoulder" + s], j["elbow" + s], "chest")
        d["forearm" + s] = (j["elbow" + s], j["wrist" + s], "upper_arm" + s)
        d["hand" + s] = (j["wrist" + s], j["hand_tip" + s], "forearm" + s)
        d["thigh" + s] = (j["hip" + s], j["knee" + s], "hips")
        d["shin" + s] = (j["knee" + s], j["ankle" + s], "thigh" + s)
        d["foot" + s] = (j["ankle" + s], j["toe" + s], "shin" + s)
    return d


def make_rig(name, j):
    arm_data = bpy.data.armatures.new(name + "_arm")
    rig = _link(bpy.data.objects.new(name, arm_data))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    defs = bone_defs(j)
    for bn, (h, t, _p) in defs.items():
        b = eb.new(bn)
        b.head, b.tail = Vector(h), Vector(t)
        b.roll = 0.0
    for bn, (_h, _t, p) in defs.items():
        if p:
            eb[bn].parent = eb[p]
            eb[bn].use_connect = (Vector(eb[bn].head) - Vector(eb[p].tail)).length < 1e-4
    eb["root"].use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    return rig


# ---------------------------------------------------------------------------
# corpo (Skin modifier -> quads com loops)
# ---------------------------------------------------------------------------
def make_body(name, b, j, m_skin):
    """Esqueleto de vértices com raio por vértice; o Skin gera o tubo contínuo, Subsurf arredonda."""
    pts = []      # (pos, raio)
    edges = []

    def v(key, r):
        pts.append((j[key], r))
        return len(pts) - 1

    pelvis = v("pelvis", b["pelvis"])
    waist = v("waist", b["waist"])
    chest = v("chest", b["chest"])
    upper = v("upper", b["upper"])
    neck = v("neck", b["neck"])
    neck_top = v("neck_top", b["neck"])
    edges += [(pelvis, waist), (waist, chest), (chest, upper), (upper, neck), (neck, neck_top)]
    for s in (".R", ".L"):
        sh = v("shoulder" + s, b["arm"])
        el = v("elbow" + s, b["elbow"])
        wr = v("wrist" + s, b["wrist"])
        ha = v("hand_tip" + s, b["hand"])
        hp = v("hip" + s, b["thigh"])
        kn = v("knee" + s, b["knee"])
        an = v("ankle" + s, b["ankle"])
        to = v("toe" + s, b["toe"])
        edges += [(upper, sh), (sh, el), (el, wr), (wr, ha), (pelvis, hp), (hp, kn), (kn, an), (an, to)]
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata([p for p, _r in pts], edges, [])
    obj = _link(bpy.data.objects.new(name, me))
    skin = obj.modifiers.new("skin", "SKIN")
    skin.branch_smoothing = 0.6
    skin.use_smooth_shade = True
    for i, (_p, r) in enumerate(pts):
        sv = me.skin_vertices[0].data[i]
        sv.radius = (r, r)
        sv.use_root = (i == pelvis)
    sub = obj.modifiers.new("sub", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    _bake(obj)
    # achata o tronco na profundidade (chibi é mais "largo que fundo") e arredonda a barriga
    for vert in obj.data.vertices:
        co = vert.co
        if Z["hip"] - 0.02 < co.z < Z["neck"] and abs(co.x) < b["shoulder"] + 0.02:
            co.y *= b["depth"]
    obj.data.materials.append(m_skin)
    _smooth(obj.data)
    return obj


def quad_sphere(name, radius, center, cuts=3):
    """Esfera só de quads (cubo subdividido projetado) — loops limpos, sem polos."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for vert in bm.verts:
        vert.co = vert.co.normalized() * radius + Vector(center)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    _smooth(me)
    return _link(bpy.data.objects.new(name, me))


def make_head(name, b, j, m_skin, m_eye, m_white):
    c = Vector(j["neck_top"]) + Vector((0, 0, b["head"] * 0.92))
    head = quad_sphere(name, b["head"], c, cuts=4)
    for vert in head.data.vertices:
        d = vert.co - c
        d.x *= 1.04
        d.y *= 0.96
        d.z *= 0.92
        if d.z < 0:            # queixo levemente afinado (rosto chibi)
            d.x *= 1.0 + d.z * 0.5
        vert.co = c + d
    head.data.materials.append(m_skin)
    parts = [head]
    # olhos grandes ovais (ToS), um pouco abaixo do centro
    for sx in (-1, 1):
        e = quad_sphere(name + "_eye", 0.06, (0, 0, 0), cuts=2)
        for vert in e.data.vertices:
            vert.co = Vector((vert.co.x * 0.85, vert.co.y * 0.35, vert.co.z * 1.35))
            vert.co += c + Vector((sx * 0.13, -b["head"] * 0.9, -0.04))
        e.data.materials.append(m_eye)
        parts.append(e)
        hl = quad_sphere(name + "_hl", 0.018, c + Vector((sx * 0.13 + 0.02, -b["head"] * 0.93, -0.0)), cuts=1)
        hl.data.materials.append(m_white)
        parts.append(hl)
    return parts, c


def make_hair(name, b, c, style, m_hair):
    """Cabelo = casca da esfera da cabeça sem a região do rosto (+ mechas)."""
    r = b["head"] * 1.07
    hair = quad_sphere(name, r, c, cuts=4)
    bm = bmesh.new()
    bm.from_mesh(hair.data)
    kill = []
    for f in bm.faces:
        d = f.calc_center_median() - Vector(c)
        long = style == "long"
        if d.y < -r * 0.25:            # frente: abre o rosto abaixo da linha do cabelo
            cut = r * 0.35
        elif d.y > r * 0.2:            # nuca: cobre até embaixo
            cut = -r * (0.95 if long else 0.62)
        else:                          # laterais
            cut = -r * (0.55 if long else 0.3)
        if d.z < cut:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(hair.data)
    bm.free()
    sol = hair.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.035
    sol.offset = 1.0
    _bake(hair)
    hair.data.materials.append(m_hair)
    _smooth(hair.data)
    parts = [hair]
    cv = Vector(c)
    if style == "long":
        # cabelo comprido atrás (cai até os ombros) + mechas laterais coladas nas bochechas
        parts.append(strand(name + "_back", cv + Vector((0, r * 0.72, -r * 0.1)), r * 1.15, r * 1.3, r * 0.42, m_hair, taper=0.4, lean=(0.0, 0.12)))
        for sx in (-1, 1):
            parts.append(strand(name + "_lock", cv + Vector((sx * r * 0.86, -r * 0.2, r * 0.25)), r * 1.15, r * 0.24, r * 0.24, m_hair, lean=(sx * 0.06, 0.0)))
    else:
        # costeletas curtas
        for sx in (-1, 1):
            parts.append(strand(name + "_side", cv + Vector((sx * r * 0.9, -r * 0.1, r * 0.2)), r * 0.55, r * 0.2, r * 0.22, m_hair))
    # franja: 3 mechas pontudas na testa, seguindo a curvatura
    for x in (-0.4, 0.0, 0.4):
        y = -math.sqrt(max(0.0, 1.0 - x * x)) * r * 0.86
        ln = r * (0.4 if x == 0.0 else 0.5)
        parts.append(strand(name + "_fringe", cv + Vector((x * r, y, r * 0.62)), ln, r * 0.62, r * 0.2, m_hair, taper=0.7, lean=(-x * 0.3, -0.25)))
    return parts


def strand(name, top, length, w, d, material, taper=0.85, lean=(0.0, 0.0)):
    """Mecha em gota: larga na raiz (top), afunila até a ponta. lean = deslocamento (x, y) da ponta / length."""
    obj = quad_sphere(name, 1.0, (0, 0, 0), cuts=2)
    for vert in obj.data.vertices:
        t = (1.0 - vert.co.z) * 0.5                     # 0 na raiz, 1 na ponta
        k = 1.0 - taper * (t ** 1.4)
        vert.co = Vector((vert.co.x * w * 0.5 * k + lean[0] * length * t,
                          vert.co.y * d * 0.5 * k + lean[1] * length * t,
                          -t * length)) + top
    obj.data.materials.append(material)
    return obj


# ---------------------------------------------------------------------------
# skinning
# ---------------------------------------------------------------------------
def skin_auto(obj, rig):
    """Pesos automáticos (bone heat)."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")


def skin_rigid(obj, rig, bone):
    """Malha inteira presa a um bone (peso 1) — cabeça, cabelo, armas. Continua sendo 'skinned'."""
    vg = obj.vertex_groups.new(name=bone)
    vg.add(range(len(obj.data.vertices)), 1.0, "REPLACE")
    obj.parent = rig
    mod = obj.modifiers.new("rig", "ARMATURE")
    mod.object = rig


def dominant_bone(obj, vert):
    best, w = None, 0.0
    for g in vert.groups:
        if g.weight > w:
            best, w = obj.vertex_groups[g.group].name, g.weight
    return best


# ---------------------------------------------------------------------------
# armaduras conformadas (herdam os pesos do corpo)
# ---------------------------------------------------------------------------
REGIONS = {
    # peça: (bones dominantes, filtro extra por vértice (co, bone) -> bool)
    "torso": ({"hips", "spine", "chest", "upper_arm.R", "upper_arm.L", "thigh.R", "thigh.L", "neck"},
              lambda co, bn: (bn not in ("upper_arm.R", "upper_arm.L") or co.z > Z["upper"] - 0.06)
              and (bn not in ("thigh.R", "thigh.L") or co.z > Z["hip"] - 0.02)
              and (bn != "neck" or co.z < Z["neck"] + 0.02)),
    "legs": ({"thigh.R", "thigh.L", "shin.R", "shin.L", "hips"},
             lambda co, bn: co.z > 0.13 and (bn != "hips" or co.z < Z["pelvis"] + 0.05)),
    "boots": ({"foot.R", "foot.L", "shin.R", "shin.L"}, lambda co, bn: co.z < 0.16),
    "gloves": ({"hand.R", "hand.L", "forearm.R", "forearm.L"},
               lambda co, bn: bn.startswith("hand") or co.z < Z["upper"] - 0.22),
}


def armor_piece(body, rig, name, region, material, push=0.018, thick=0.016, flare=0.0):
    """Copia a região do corpo, empurra pra fora (normal) e dá espessura. flare abre a barra (saia/túnica)."""
    bones, extra = REGIONS[region]
    obj = body.copy()
    obj.data = body.data.copy()
    obj.name = name
    obj.data.name = name + "_mesh"
    obj.modifiers.clear()
    _link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    deform = bm.verts.layers.deform.active
    names = {g.index: g.name for g in obj.vertex_groups}
    keep = set()
    for vert in bm.verts:
        bn, w = None, 0.0
        for gi, gw in vert[deform].items():
            if gw > w:
                bn, w = names[gi], gw
        if bn in bones and extra(vert.co, bn):
            keep.add(vert.index)
    kill = [f for f in bm.faces if not all(vv.index in keep for vv in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[vv for vv in bm.verts if not vv.link_faces], context="VERTS")
    bm.normal_update()
    for vert in bm.verts:
        vert.co += vert.normal * push
        if flare > 0 and vert.co.z < Z["waist"]:
            k = (Z["waist"] - vert.co.z) / (Z["waist"] - Z["hip"] + 0.05)
            vert.co.x *= 1.0 + flare * k
            vert.co.y *= 1.0 + flare * k
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.clear()
    obj.data.materials.append(material)
    obj.parent = None
    sol = obj.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 1.0
    sol.use_rim = True
    # o modificador de armature precisa ficar DEPOIS do solidify ao aplicar; aplicamos o solidify agora
    _bake(obj)
    _smooth(obj.data)
    obj.parent = rig
    mod = obj.modifiers.new("rig", "ARMATURE")
    mod.object = rig
    return obj


# ---------------------------------------------------------------------------
# montagem
# ---------------------------------------------------------------------------
def build_base(prefix, sex, offset_x=0.0, hair_color=(0.35, 0.22, 0.15), hair_mat_name=None):
    b = BODIES[sex]
    j = joints(b)
    rig = make_rig(prefix + "_rig", j)
    m_skin = mat("m_skin", SKIN, 0.8)
    m_eye = mat("m_eye", (0.12, 0.09, 0.16), 0.3)
    m_white = mat("m_white", (1, 1, 1), 0.3, 0.5)
    m_hair = mat(hair_mat_name or ("m_hair_" + prefix), hair_color, 0.7)
    body = make_body(prefix + "_body", b, j, m_skin)
    skin_auto(body, rig)
    head_parts, c = make_head(prefix + "_head", b, j, m_skin, m_eye, m_white)
    hair_parts = make_hair(prefix + "_hair", b, c, "long" if sex == "female" else "short", m_hair)
    for p in head_parts + hair_parts:
        skin_rigid(p, rig, "head")
    rig.location.x = offset_x
    return {"rig": rig, "body": body, "sex": sex, "b": b, "j": j, "head_c": c}


def preview():
    clear()
    m = build_base("male", "male", -0.5)
    f = build_base("female", "female", 0.5, (0.85, 0.55, 0.3))
    print("ok:", [o.name for o in bpy.context.scene.objects if o.type == "MESH"].__len__(), "meshes")
    return m, f


# ---------------------------------------------------------------------------
# peças extras
# ---------------------------------------------------------------------------
def transfer_weights(obj, body, rig):
    """Copia os pesos do corpo pela superfície mais próxima (saias, cintos, capas)."""
    for g in body.vertex_groups:
        if obj.vertex_groups.get(g.name) is None:
            obj.vertex_groups.new(name=g.name)
    dt = obj.modifiers.new("dt", "DATA_TRANSFER")
    dt.object = body
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    _bake(obj)
    obj.parent = rig
    mod = obj.modifiers.new("rig", "ARMATURE")
    mod.object = rig


def skirt(name, b, body, rig, material, bottom_z, flare=1.7, segs=16, rows=4):
    """Saia/barra de túnica: tubo de quads da cintura até bottom_z, pesos herdados do corpo."""
    top_z = Z["waist"] - 0.02
    r0 = b["waist"] * 1.18
    verts, faces = [], []
    for i in range(rows + 1):
        t = i / rows
        z = top_z + (bottom_z - top_z) * t
        r = r0 * (1.0 + (flare - 1.0) * t ** 1.2)
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((math.cos(a) * r, math.sin(a) * r * b["depth"] * 1.05, z))
    for i in range(rows):
        for k in range(segs):
            a0, a1 = i * segs + k, i * segs + (k + 1) % segs
            faces.append((a0, a1, a1 + segs, a0 + segs))
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    obj = _link(bpy.data.objects.new(name, me))
    sol = obj.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.014
    sub = obj.modifiers.new("sub", "SUBSURF")
    sub.levels = 1
    _bake(obj)
    obj.data.materials.append(material)
    _smooth(obj.data)
    transfer_weights(obj, body, rig)
    return obj


def mesh_from(name, bm, material):
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    obj = _link(bpy.data.objects.new(name, me))
    obj.data.materials.append(material)
    return obj


def box(name, size, center, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for vert in bm.verts:
        vert.co = Vector((vert.co.x * size[0], vert.co.y * size[1], vert.co.z * size[2])) + Vector(center)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES")
    return mesh_from(name, bm, material)


def tube(name, a, bpt, r_a, r_b, material, segs=8):
    """Cilindro (laterais só de quads) de a até bpt."""
    a, bpt = Vector(a), Vector(bpt)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r_a, radius2=r_b, depth=(bpt - a).length)
    rot = Vector((0, 0, 1)).rotation_difference((bpt - a).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    for vert in bm.verts:
        vert.co += (a + bpt) * 0.5
    return mesh_from(name, bm, material)


def ball(name, r, center, material, scale=(1, 1, 1)):
    o = quad_sphere(name, r, (0, 0, 0), cuts=2)
    for vert in o.data.vertices:
        vert.co = Vector((vert.co.x * scale[0], vert.co.y * scale[1], vert.co.z * scale[2])) + Vector(center)
    o.data.materials.append(material)
    return o


def _join(objs, name):
    """Junta malhas sem bpy.ops (cada arma vira 1 objeto, multi-material)."""
    bm = bmesh.new()
    mats = []
    for o in objs:
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
        tmp = o.data.copy()
        for p in tmp.polygons:
            p.material_index = mats.index(o.data.materials[p.material_index])
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        me_old = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me_old.users == 0:
            bpy.data.meshes.remove(me_old)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return _link(bpy.data.objects.new(name, me))


# ---------------------------------------------------------------------------
# armas (rígidas no bone da mão)
# ---------------------------------------------------------------------------
METAL = (0.78, 0.8, 0.86)
GOLD = (0.9, 0.7, 0.3)
WOOD = (0.5, 0.33, 0.2)
LEATHER = (0.42, 0.27, 0.17)


def hand_center(base, side):
    j = base["j"]
    return (Vector(j["wrist" + side]) + Vector(j["hand_tip" + side])) * 0.5


def weapon(base, kind, accent=(0.4, 0.7, 1.0)):
    rig = base["rig"]
    hr = hand_center(base, ".R")
    hl = hand_center(base, ".L")
    m_metal = mat("m_metal", METAL, 0.35)
    m_gold = mat("m_gold", GOLD, 0.4)
    m_wood = mat("m_wood", WOOD, 0.8)
    m_leather = mat("m_leather", LEATHER, 0.8)
    m_accent = mat("m_accent_%.2f%.2f%.2f" % accent, accent, 0.5)
    made = []
    if kind in ("sword", "sword_shield"):
        fwd = Vector((0, -0.55, 0.83)).normalized()        # lâmina pra frente/cima
        g = hr
        # armas de chibi são exageradas (ToS): lâmina larga e longa
        parts = [tube("grip", g - fwd * 0.08, g + fwd * 0.08, 0.026, 0.026, m_leather, 6),
                 ball("pommel", 0.04, g - fwd * 0.1, m_gold),
                 box("guard", (0.26, 0.055, 0.05), g + fwd * 0.1, m_gold, 0.01),
                 tube("blade", g + fwd * 0.12, g + fwd * 0.82, 0.06, 0.02, m_metal, 4)]
        made.append((_join(parts, "w_sword"), "hand.R"))
        if kind == "sword_shield":
            # escudo redondo à frente do antebraço esquerdo, virado pra frente/fora
            c = Vector(base["j"]["wrist.L"]) * 0.55 + Vector(base["j"]["elbow.L"]) * 0.45 + Vector((0.06, -0.09, 0.02))
            sh = ball("shield", 0.23, (0, 0, 0), m_accent, (1.0, 0.22, 1.0))
            boss = ball("boss", 0.065, (0, -0.05, 0), m_gold, (1, 0.6, 1))
            rim = tube("rim", (0, 0.02, 0), (0, -0.03, 0), 0.24, 0.24, m_metal, 16)
            shield = _join([sh, boss, rim], "w_shield")
            rot = Matrix.Rotation(math.radians(-35), 4, "Z")    # gira a face pra fora (+X)
            for vert in shield.data.vertices:
                vert.co = rot @ vert.co + c
            made.append((shield, "forearm.L"))
    elif kind == "axe2h":
        import axe_kit
        up = Vector(axe_kit.COMMON_2H_AXIS).normalized()
        side = Vector((1, 0, 0))
        parts = axe_kit.axe_parts(sys.modules[__name__], "w_axe_", Vector(hr), up, -up.cross(side).normalized(), side,
                                  {"tint": m_accent, "tint2": m_accent, "trim": m_gold, "wood": m_wood, "metal": m_metal, "leather": m_leather},
                                  axe_kit.COMMON["axe2h"], True)
        made.append((_join(parts, "w_axe"), "hand.R"))
    elif kind in ("staff", "wand"):
        ln = 1.15 if kind == "staff" else 0.42
        g = hr
        up = Vector((-0.22, -0.12, 1.0)).normalized()          # inclinado pra fora do corpo (lado .R = -X)
        top = g + up * (ln * (0.55 if kind == "staff" else 0.75))
        parts = [tube("shaft", g - up * (ln * (0.45 if kind == "staff" else 0.25)), top, 0.022, 0.028, m_wood, 6),
                 tube("cap", top, top + up * 0.05, 0.045, 0.035, m_gold, 8),
                 ball("orb", 0.085 if kind == "staff" else 0.05, top + up * 0.13,
                      mat("m_orb_%.2f%.2f%.2f" % accent, accent, 0.2, 2.0))]
        made.append((_join(parts, "w_" + kind), "hand.R"))
    elif kind == "bow":
        g = hl
        pts = [g + Vector((0.0, -0.12 * (1 - t * t) + 0.02, t * 0.45)) for t in [i / 4 - 1 for i in range(9)]]
        parts = [tube("limb%d" % i, pts[i], pts[i + 1], 0.018, 0.018, m_wood, 6) for i in range(8)]
        parts.append(tube("string", pts[0], pts[-1], 0.004, 0.004, mat("m_string", (0.95, 0.95, 0.9)), 4))
        made.append((_join(parts, "w_bow"), "hand.L"))
    elif kind == "daggers":
        for side in (".R", ".L"):
            g = hand_center(base, side)
            fwd = Vector((0, -1, 0.3)).normalized()
            parts = [tube("grip", g - fwd * 0.05, g + fwd * 0.05, 0.018, 0.018, m_leather, 6),
                     box("guard", (0.1, 0.03, 0.03), g + fwd * 0.06, m_gold, 0.006),
                     tube("blade", g + fwd * 0.07, g + fwd * 0.3, 0.026, 0.006, m_metal, 4)]
            made.append((_join(parts, "w_dagger" + side), "hand" + side))
    elif kind == "scythe":
        g = hr
        top = g + Vector((0, 0, 0.85))
        parts = [tube("shaft", g - Vector((0, 0, 0.3)), top, 0.022, 0.022, mat("m_darkwood", (0.25, 0.2, 0.25), 0.8), 6)]
        prev = top
        for i in range(1, 7):
            a = i / 6
            p = top + Vector((0, -0.55 * a, 0.08 * math.sin(a * math.pi) - 0.18 * a * a))
            parts.append(tube("blade%d" % i, prev, p, 0.05 * (1 - a) + 0.008, 0.05 * (1 - a * 0.9) + 0.006, m_metal, 4))
            prev = p
        made.append((_join(parts, "w_scythe"), "hand.R"))
    out = []
    for obj, bone in made:
        _smooth(obj.data)
        skin_rigid(obj, rig, bone)
        out.append(obj)
    return out


# ---------------------------------------------------------------------------
# conjuntos de armadura
# ---------------------------------------------------------------------------
ARMOR_SETS = {
    # nome: lista de (peça, cor, opções). Peça = região do corpo (REGIONS) | skirt | pauldrons | belt
    "plate": [("torso", (0.75, 0.78, 0.85), dict(push=0.022, flare=0.12)),
              ("skirt", (0.55, 0.15, 0.18), dict(bottom=Z["knee"] + 0.07, flare=1.35)),
              ("legs", (0.3, 0.28, 0.35), dict(push=0.01)),
              ("boots", (0.62, 0.64, 0.7), dict(push=0.022)),
              ("gloves", (0.62, 0.64, 0.7), dict(push=0.01)),
              ("pauldrons", (0.75, 0.78, 0.85), {})],
    "robe": [("torso", (0.95, 0.95, 0.92), dict(push=0.014)),
             ("skirt", (0.95, 0.95, 0.92), dict(bottom=0.08, flare=1.9)),
             ("boots", (0.5, 0.42, 0.6), dict(push=0.014)),
             ("belt", (0.85, 0.68, 0.3), {})],
    "leather": [("torso", (0.45, 0.3, 0.2), dict(push=0.016, flare=0.15)),
                ("legs", (0.32, 0.4, 0.3), dict(push=0.01)),
                ("boots", (0.35, 0.22, 0.14), dict(push=0.02)),
                ("gloves", (0.35, 0.22, 0.14), dict(push=0.007)),
                ("belt", (0.25, 0.17, 0.1), {})],
}


def equip(base, set_name, tint=None):
    """Veste um conjunto. tint (r,g,b) pinta as peças de tecido do conjunto (TINTED) — ex.: cor da classe."""
    rig, body, b = base["rig"], base["body"], base["b"]
    prefix = rig.name.replace("_rig", "")
    out = []
    for piece, color, opt in ARMOR_SETS[set_name]:
        if tint and piece in TINTED.get(set_name, ()):
            color = tint
        m = mat("m_%s_%s_%.2f%.2f%.2f" % (set_name, piece, *color), color, 0.5 if set_name == "plate" else 0.85)
        name = "%s_%s_%s" % (prefix, set_name, piece)
        if piece in REGIONS:
            out.append(armor_piece(body, rig, name, piece, m, opt.get("push", 0.018), 0.016, opt.get("flare", 0.0)))
        elif piece == "skirt":
            out.append(skirt(name, b, body, rig, m, opt["bottom"], opt["flare"]))
        elif piece == "pauldrons":
            for s in (".R", ".L"):
                sh = Vector(base["j"]["shoulder" + s])
                p = ball(name + s, b["arm"] * 1.9, sh + Vector((0, 0, 0.02)), m, (1.1, 1.0, 0.75))
                _smooth(p.data)
                skin_rigid(p, rig, "upper_arm" + s)
                out.append(p)
        elif piece == "belt":
            r = b["waist"] * 1.12
            bt = tube(name, (0, 0, Z["waist"] - 0.035), (0, 0, Z["waist"] + 0.035), r, r, m, 16)
            for vert in bt.data.vertices:
                vert.co.y *= b["depth"] * 1.05
            _smooth(bt.data)
            transfer_weights(bt, body, rig)
            out.append(bt)
    return out


# ---------------------------------------------------------------------------
# animações (nomes que o Godot procura: idle run attack cast hit die block)
# Convenções medidas no rig: membros (apontam pra baixo) -X = balança pra FRENTE;
# coluna/cabeça +X = inclina pra frente; .R +Z = abre pra fora (.L usa -Z); Y = torção.
# ---------------------------------------------------------------------------
## Mãos chaveadas em quaternião: o Euler XYZ por canal passava perto de Y=±90° e a mão dava voltas inteiras entre
## duas poses (600-1900° num clipe de 1 s). Em quaternião (mesmo hemisfério da chave anterior) o caminho é o giro
## mais curto entre as MESMAS poses. O modo vale para todas as actions do osso (o export amostra com ele).
QUAT_BONES = ("hand.R", "hand.L", "arrow.R")       # arrow.R: flecha na mão da corda, só no kit do Ranger (add_arrow_bone)
HAND_MAX_TURN = 75.0      # graus por quadro (24 fps) entre chaves da mão; acima disso a arma "vira" num piscar (154-176° em 1-2 quadros)


def _reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION" if pb.name in QUAT_BONES else "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)


def _key_rot(pb, rot, frame, prev):
    """Chave de rotação (graus XYZ); mãos viram quaternião contínuo (prev: osso -> (quadro, quaternião) da chave anterior),
    girando no máximo HAND_MAX_TURN por quadro: a chave seguinte volta a mirar a pose escrita."""
    e = [math.radians(a) for a in rot]
    if pb.name not in QUAT_BONES:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = e
        pb.keyframe_insert("rotation_euler", frame=frame)
        return
    q = Euler(e, "XYZ").to_quaternion()
    last = prev.get(pb.name)
    if last is not None:
        f0, p = last
        if p.dot(q) < 0.0:
            q.negate()
        ang = math.degrees(p.rotation_difference(q).angle)
        cap = HAND_MAX_TURN * max(1, frame - f0)
        if ang > cap:
            q = p.slerp(q, cap / ang)
    prev[pb.name] = (frame, q.copy())
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = q
    pb.keyframe_insert("rotation_quaternion", frame=frame)


def _action(rig, name, keys, frame_end):
    """keys = {bone: [(frame, (rx, ry, rz) graus, (lx, ly, lz) | None), ...]} -> Action numa NLA track."""
    ad = rig.animation_data or rig.animation_data_create()
    _reset_pose(rig)
    act = bpy.data.actions.new(name)
    ad.action = act
    prev = {}
    for bone, frames in keys.items():
        pb = rig.pose.bones[bone]
        for frame, rot, loc in sorted(frames, key=lambda k: k[0]):
            _key_rot(pb, rot, frame, prev)
            if loc is not None:
                pb.location = loc
                pb.keyframe_insert("location", frame=frame)
    act.use_frame_range = True
    act.frame_range = (1, frame_end)
    track = ad.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, act)
    strip.name = name
    ad.action = None
    _reset_pose(rig)
    return act


def animate(rig, style="melee"):
    """style: melee | caster | bow | dagger. Loops: idle, run, block (o jogo marca loop ao carregar)."""
    r = lambda f, x=0, y=0, z=0: (f, (x, y, z), None)
    up = lambda f, x=0, y=0, z=0, h=0.0: (f, (x, y, z), (0, h, 0))     # loc no eixo do bone (hips: Y = cima)
    _action(rig, "idle", {
        "hips": [up(1), up(25, h=0.012), up(49)],
        "spine": [r(1, 2), r(25, 4), r(49, 2)],
        "head": [r(1), r(25, -3, 0, 2), r(49)],
        "upper_arm.R": [r(1, 0, 0, 8), r(25, 3, 0, 11), r(49, 0, 0, 8)],
        "upper_arm.L": [r(1, 0, 0, -8), r(25, 3, 0, -11), r(49, 0, 0, -8)],
        "forearm.R": [r(1, -18), r(49, -18)],
        "forearm.L": [r(1, -18), r(49, -18)],
    }, 49)
    _action(rig, "run", {
        "hips": [up(1), up(5, h=0.035), up(9), up(13, h=0.035), up(17)],
        "spine": [r(1, 12, 6), r(9, 12, -6), r(17, 12, 6)],
        "head": [r(1, -8), r(17, -8)],
        "thigh.R": [r(1, -45), r(9, 38), r(17, -45)],
        "thigh.L": [r(1, 38), r(9, -45), r(17, 38)],
        "shin.R": [r(1, 15), r(5, 25), r(11, 75), r(17, 15)],
        "shin.L": [r(1, 75), r(3, 70), r(9, 15), r(13, 25), r(17, 75)],
        "upper_arm.R": [r(1, 35, 0, 10), r(9, -40, 0, 10), r(17, 35, 0, 10)],
        "upper_arm.L": [r(1, -40, 0, -10), r(9, 35, 0, -10), r(17, -40, 0, -10)],
        "forearm.R": [r(1, -55), r(17, -55)],
        "forearm.L": [r(1, -55), r(17, -55)],
    }, 17)
    attacks = {
        "bow": {"upper_arm.L": [r(1, -85, 0, -5), r(8, -90, 0, -5), r(14, 0, 0, -8)],
                "forearm.L": [r(1, 0), r(14, -18)],
                "upper_arm.R": [r(1, -80, 0, 20), r(6, -85, 0, 40), r(9, -75, 0, 10), r(14, 0, 0, 8)],
                "forearm.R": [r(1, -90), r(6, -110), r(9, -40), r(14, -18)],
                "spine": [r(1, 0, -35), r(9, 0, -40), r(14, 2)]},
        "dagger": {"upper_arm.R": [r(1, 30, 0, 15), r(5, -95, 0, 0), r(14, 0, 0, 8)],
                   "forearm.R": [r(1, -100), r(5, -5), r(14, -18)],
                   "upper_arm.L": [r(1, -40), r(7, 30), r(10, -90), r(14, 0, 0, -8)],
                   "forearm.L": [r(1, -40), r(10, -5), r(14, -18)],
                   "spine": [r(1, 5, 25), r(5, 15, -20), r(10, 15, 20), r(14, 2)]},
        # melee/caster: golpe de cima pra baixo com a mão direita
        "melee": {"upper_arm.R": [r(1, -155, 0, 15), r(5, -25, 0, 5), r(14, 0, 0, 8)],
                  "forearm.R": [r(1, -40), r(5, -5), r(14, -18)],
                  "spine": [r(1, -6, 25), r(5, 18, -22), r(14, 2)],
                  "head": [r(1, -6), r(5, 8), r(14)],
                  "thigh.R": [r(1), r(5, -25), r(14)], "shin.R": [r(1), r(5, 20), r(14)]},
    }
    if style == "all":
        # kit modular: o jogo escolhe a variante pela arma (attack / attack_bow / attack_dagger)
        _action(rig, "attack", attacks["melee"], 14)
        _action(rig, "attack_bow", attacks["bow"], 14)
        _action(rig, "attack_dagger", attacks["dagger"], 14)
    else:
        _action(rig, "attack", attacks.get(style, attacks["melee"]), 14)
    _action(rig, "cast", {
        "upper_arm.R": [r(1, 0, 0, 8), r(6, -110, 0, 20), r(16, -85, 0, 10)],
        "upper_arm.L": [r(1, 0, 0, -8), r(6, -110, 0, -20), r(16, -85, 0, -10)],
        "forearm.R": [r(1, -18), r(6, -10), r(16, -15)],
        "forearm.L": [r(1, -18), r(6, -10), r(16, -15)],
        "spine": [r(1, 2), r(6, -10), r(16, 4)],
        "head": [r(1), r(6, -12), r(16)],
    }, 16)
    _action(rig, "hit", {
        "spine": [r(1, -22), r(9, 2)],
        "head": [r(1, -25, 0, 8), r(9)],
        "upper_arm.R": [r(1, 20, 0, 30), r(9, 0, 0, 8)],
        "upper_arm.L": [r(1, 20, 0, -30), r(9, 0, 0, -8)],
    }, 9)
    _action(rig, "die", {
        "root": [(1, (0, 0, 0), (0, 0, 0)), (10, (-60, 0, 0), (0, 0.02, -0.05)), (20, (-88, 0, 0), (0, 0.0, -0.1))],
        "spine": [r(1), r(20, -10)],
        "head": [r(1), r(20, -20, 0, 25)],
        "upper_arm.R": [r(1), r(14, -30, 0, 70)],
        "upper_arm.L": [r(1), r(14, -30, 0, -70)],
        "thigh.R": [r(1), r(20, -15)], "shin.R": [r(1), r(20, 30)],
    }, 20)
    _action(rig, "block", {
        "spine": [r(1, 8), r(25, 10), r(49, 8)],
        "upper_arm.L": [r(1, -75, 0, -15), r(49, -75, 0, -15)],
        "forearm.L": [r(1, -70), r(49, -70)],
        "upper_arm.R": [r(1, 15, 0, 15), r(49, 15, 0, 15)],
        "forearm.R": [r(1, -40), r(49, -40)],
        "thigh.R": [r(1, -15), r(49, -15)], "shin.R": [r(1, 20), r(49, 20)],
        "thigh.L": [r(1, 12), r(49, 12)],
    }, 49)


# ---------------------------------------------------------------------------
# animações de combate v2: poses completas (todo bone em todo key) a partir de uma base "em guarda".
# Cada golpe: antecipação -> impacto rápido -> follow-through -> volta à guarda.
# O jogo lê o frame de impacto de IMPACT e acelera/desacelera o clip para o impacto bater
# com o momento do dano da skill (startup).
# Convenções (medidas): membros -X = pra frente/cima; coluna +X = inclina pra frente;
# coluna +Y = gira o peito pra ESQUERDA do personagem (-Y = pro lado da espada);
# braço .R levantado: +Y = mão pra fora (direita), -Y = cruza pra esquerda; antebraço -X = dobra o cotovelo.
# ---------------------------------------------------------------------------
FPS = 24
POSE_BONES = ["root", "hips", "spine", "chest", "neck", "head", "upper_arm.R", "forearm.R", "hand.R",
              "upper_arm.L", "forearm.L", "hand.L", "thigh.R", "shin.R", "foot.R", "thigh.L", "shin.L", "foot.L"]
READY = {"spine": (6, 0, 0), "head": (-4, 0, 0),
         "upper_arm.R": (-30, 10, 0), "forearm.R": (-35, 0, 0), "hand.R": (60, 0, -30),
         "upper_arm.L": (-12, 0, -14), "forearm.L": (-40, 0, 0),
         "thigh.R": (-10, 0, 0), "shin.R": (14, 0, 0), "thigh.L": (8, 0, 0), "shin.L": (10, 0, 0)}
# frame (1-based) do impacto de cada golpe
IMPACT = {"atk_1h_a": 7, "atk_1h_b": 7, "atk_2h": 10, "atk_dual_a": 5, "atk_dual_b": 5, "atk_dagger": 5,
          "atk_bow": 8, "atk_staff": 7, "atk_spin": 8, "atk_thrust": 6, "cast": 10, "cast_buff": 8}


# Cabeça enorme: tronco dobrado demais vira a cabeça de ponta-cabeça e giro demais esconde braço e arma.
TAMED_CLIPS = ("atk_1h", "atk_2h", "atk_dual", "atk_dagger", "atk_thrust", "atk_staff", "atk_bow", "atk_shoot", "atk_leap", "atk_charge", "atk_throw",
               "atk_sweep", "atk_finisher", "atk_flurry", "atk_claw", "shout", "cast", "summon", "buff")
BODY_PITCH = (-14.0, 26.0)      # inclinação somada de spine + chest (frente positiva)
BODY_YAW = 40.0                 # giro somado de spine + chest
HEAD_PITCH = (-12.0, 12.0)      # para onde a cabeça aponta no fim
HEAD_YAW = 14.0


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _tame(pose, base):
    """Limita tronco e faz a cabeça compensar (continua olhando pra frente)."""
    get = lambda bn: pose.get(bn, base.get(bn, (0, 0, 0)))
    sp, ch, hd = get("spine"), get("chest"), get("head")
    pitch, yaw = sp[0] + ch[0], sp[1] + ch[1]
    kp = _clamp(pitch, *BODY_PITCH) / pitch if abs(pitch) > 0.01 else 1.0
    ky = _clamp(yaw, -BODY_YAW, BODY_YAW) / yaw if abs(yaw) > 0.01 else 1.0
    sp2 = (sp[0] * kp, sp[1] * ky, sp[2])
    ch2 = (ch[0] * kp, ch[1] * ky, ch[2])
    bp, by = sp2[0] + ch2[0], sp2[1] + ch2[1]
    hd2 = (_clamp(bp + hd[0], *HEAD_PITCH) - bp, _clamp(by + hd[1], -HEAD_YAW, HEAD_YAW) - by, hd[2])
    return dict(pose, spine=sp2, chest=ch2, head=hd2)


def _pose_action(rig, name, keys, frame_end, base=None):
    """keys = [(frame, {bone: (rx, ry, rz)}, hips_loc | None)]. Bones ausentes usam `base` (guarda)."""
    base = READY if base is None else base
    ad = rig.animation_data or rig.animation_data_create()
    for t in list(ad.nla_tracks):        # substitui clip de mesmo nome (ex.: "hit" de animate())
        if t.name == name:
            ad.nla_tracks.remove(t)
    act = bpy.data.actions.new(name)
    ad.action = act
    prev = {}
    for frame, pose, hips_loc in sorted(keys, key=lambda k: k[0]):
        if name.startswith(TAMED_CLIPS):
            pose = _tame(pose, base)
        for bn in POSE_BONES:
            pb = rig.pose.bones.get(bn)
            if pb is None:
                continue
            _key_rot(pb, pose.get(bn, base.get(bn, (0, 0, 0))), frame, prev)
        hp = rig.pose.bones["hips"]
        hp.location = hips_loc if hips_loc is not None else (0, 0, 0)
        hp.keyframe_insert("location", frame=frame)
    act.use_frame_range = True
    act.frame_range = (1, frame_end)
    track = ad.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, act)
    strip.name = name
    ad.action = None
    _reset_pose(rig)
    return act


def _mirror(pose):
    """Espelha uma pose (direita <-> esquerda): troca .R/.L e inverte Y/Z."""
    out = {}
    for bn, (x, y, z) in pose.items():
        if bn.endswith(".R"):
            nb = bn[:-2] + ".L"
        elif bn.endswith(".L"):
            nb = bn[:-2] + ".R"
        else:
            nb = bn
        out[nb] = (x, -y, -z)
    return out


def animate_combat(rig):
    """Golpes por família de arma + magias + giro/estocada de skills. Chama depois de animate(rig, 'all')."""
    R = READY
    # --- 1 mão: corte horizontal (direita -> esquerda) e revés (esquerda -> direita): combo de 2 ---
    slash_wind = {"spine": (2, -38, 0), "head": (-4, 22, 0), "upper_arm.R": (-70, 70, 0), "forearm.R": (-70, 0, 0),
                  "hand.R": (45, 90, -60), "upper_arm.L": (-35, 0, -25), "forearm.L": (-55, 0, 0)}
    slash_hit = {"spine": (14, 34, 0), "head": (-2, -18, 0), "upper_arm.R": (-50, 10, 0), "forearm.R": (-70, 0, 0),
                 "hand.R": (75, 90, -75), "upper_arm.L": (-10, 0, -35), "forearm.L": (-30, 0, 0),
                 "thigh.R": (-32, 0, 0), "shin.R": (26, 0, 0), "thigh.L": (18, 0, 0), "shin.L": (14, 0, 0)}
    slash_follow = {"spine": (12, 44, 0), "head": (-2, -24, 0), "upper_arm.R": (-80, -40, 0), "forearm.R": (-5, 0, 0), "hand.R": (60, 75, -75),
                    "upper_arm.L": (-8, 0, -30), "thigh.R": (-30, 0, 0), "shin.R": (24, 0, 0), "thigh.L": (16, 0, 0)}
    # meio do arco: lâmina horizontal à frente-direita (sem passar por trás do corpo)
    slash_mid = dict(slash_hit)
    slash_mid.update({"spine": (8, -5, 0), "head": (-3, 6, 0), "upper_arm.R": (-90, 40, 0), "forearm.R": (-20, 0, 0), "hand.R": (60, 90, -60)})
    _pose_action(rig, "atk_1h_a", [(1, R, None), (4, slash_wind, (0, 0, -0.03)), (6, slash_mid, (0, -0.01, 0.04)), (7, slash_hit, (0, -0.02, 0.07)),
                                   (10, slash_follow, (0, -0.02, 0.06)), (16, R, None)], 16)
    back_wind = {"spine": (4, 36, 0), "head": (-4, -20, 0), "upper_arm.R": (-110, -50, 0), "forearm.R": (-5, 0, 0),
                 "hand.R": (90, 45, -60), "upper_arm.L": (-15, 0, -30)}
    back_hit = {"spine": (12, -30, 0), "head": (-2, 16, 0), "upper_arm.R": (-100, -30, 0), "forearm.R": (-5, 0, 0),
                "hand.R": (-15, 45, -75), "upper_arm.L": (-30, 0, -15), "forearm.L": (-50, 0, 0),
                "thigh.L": (-28, 0, 0), "shin.L": (24, 0, 0), "thigh.R": (14, 0, 0)}
    back_follow = {"spine": (10, -40, 0), "upper_arm.R": (-40, 30, 0), "forearm.R": (-50, 0, 0), "hand.R": (-90, -45, -75), "thigh.L": (-26, 0, 0), "shin.L": (22, 0, 0)}
    back_mid = dict(back_hit)
    back_mid.update({"spine": (8, 5, 0), "upper_arm.R": (-110, -40, 0), "forearm.R": (-5, 0, 0), "hand.R": (30, 75, -75)})
    _pose_action(rig, "atk_1h_b", [(1, R, None), (4, back_wind, (0, 0, -0.02)), (6, back_mid, (0, -0.01, 0.04)), (7, back_hit, (0, -0.02, 0.06)),
                                   (10, back_follow, (0, -0.02, 0.05)), (16, R, None)], 16)
    # --- 2 mãos: golpe de cima pra baixo, as duas mãos na arma ---
    over_wind = {"spine": (-18, -8, 0), "head": (-14, 0, 0), "upper_arm.R": (-150, 20, 0), "forearm.R": (-5, 0, 0),
                 "hand.R": (75, 30, -30), "upper_arm.L": (-150, -28, 0), "forearm.L": (-8, 0, 0),
                 "thigh.R": (-6, 0, 0), "thigh.L": (12, 0, 0)}
    over_hit = {"spine": (34, 4, 0), "head": (10, 0, 0), "upper_arm.R": (-80, 0, 0), "forearm.R": (-5, 0, 0),
                "hand.R": (45, 90, -75), "upper_arm.L": (-80, -18, 0), "forearm.L": (-10, 0, 0),
                "thigh.R": (-42, 0, 0), "shin.R": (48, 0, 0), "thigh.L": (28, 0, 0), "shin.L": (30, 0, 0)}
    _pose_action(rig, "atk_2h", [(1, R, None), (7, over_wind, (0, 0.04, -0.04)), (10, over_hit, (0, -0.09, 0.1)),
                                 (14, over_hit, (0, -0.09, 0.1)), (20, R, None)], 20)
    # --- duas armas: corte rápido da direita e da esquerda (alternados no jogo) ---
    dual_r_wind = {"spine": (4, -30, 0), "upper_arm.R": (-70, 60, 0), "forearm.R": (-70, 0, 0),
                   "upper_arm.L": (-60, 0, -20), "forearm.L": (-80, 0, 0)}
    dual_r_hit = {"spine": (12, 28, 0), "upper_arm.R": (-85, -45, 0), "forearm.R": (-10, 0, 0),
                  "upper_arm.L": (-50, 0, -30), "forearm.L": (-90, 0, 0), "thigh.R": (-28, 0, 0), "shin.R": (22, 0, 0)}
    # revisão 2026-11: o par de cortes era quase só cotovelo; agora a lâmina sobe por fora, o tronco torce e varre até o outro
    # lado (a outra mão fica em guarda na frente e recua no golpe), com passo e acompanhamento antes de voltar
    dual_r_wind = dict(dual_r_wind, **{"spine": (2, -38, 0), "chest": (0, -10, 0), "head": (0, 30, 0), "upper_arm.R": (-100, 80, 0),
                                       "forearm.R": (-75, 0, 0), "upper_arm.L": (-70, -10, 0), "forearm.L": (-85, 0, 0),
                                       "thigh.R": (6, 0, 0), "thigh.L": (-12, 0, 0), "shin.L": (14, 0, 0)})
    dual_r_hit = dict(dual_r_hit, **{"spine": (14, 32, 0), "chest": (4, 8, 0), "head": (0, -28, 0), "upper_arm.R": (-72, -55, 0),
                                     "forearm.R": (-15, 0, 0), "upper_arm.L": (-25, 15, -30), "forearm.L": (-75, 0, 0),
                                     "thigh.R": (-34, 0, 0), "shin.R": (28, 0, 0), "thigh.L": (20, 0, 0), "shin.L": (14, 0, 0)})
    dual_r_follow = dict(dual_r_hit, **{"spine": (12, 40, 0), "head": (0, -32, 0), "upper_arm.R": (-58, -72, 0), "forearm.R": (-28, 0, 0)})
    for nm, mir in (("atk_dual_a", lambda p: p), ("atk_dual_b", _mirror)):
        _pose_action(rig, nm, [(1, R, None), (3, mir(dual_r_wind), (0, -0.01, -0.03)), (4, mir(_blend(dual_r_wind, dual_r_hit, 0.45)), (0, -0.02, 0.03)),
                               (5, mir(dual_r_hit), (0, -0.03, 0.08)), (7, mir(dual_r_follow), (0, -0.03, 0.08)), (12, R, None)], 12)
    # --- adaga: estocada ---
    stab_back = {"spine": (0, -22, 0), "upper_arm.R": (0, 90, 0), "forearm.R": (-70, 0, 0), "hand.R": (-30, -90, 75),
                 "upper_arm.L": (-45, 0, -20)}
    stab_hit = {"spine": (14, 22, 0), "upper_arm.R": (-80, 10, 0), "forearm.R": (-5, 0, 0), "hand.R": (90, 60, -15),
                "upper_arm.L": (5, 0, -25), "thigh.R": (-36, 0, 0), "shin.R": (30, 0, 0), "thigh.L": (20, 0, 0)}
    # revisão 2026-11 (docs/animations_review.md): a estocada mal saía do lugar (braço curto do chibi). Agora o tronco gira
    # para trás com a adaga na cintura e a mão livre na frente, e o bote leva o corpo junto (passo longo, ombro à frente).
    stab_coil = dict(stab_back, **{"spine": (2, -34, 0), "chest": (0, -10, 0), "head": (-2, 30, 0), "upper_arm.R": (25, 80, 0),
                                   "forearm.R": (-85, 0, 0), "upper_arm.L": (-62, -15, 0), "forearm.L": (-55, 0, 0),
                                   "thigh.R": (10, 0, 0), "shin.R": (16, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (22, 0, 0)})
    stab_lunge = dict(stab_hit, **{"spine": (16, 32, 0), "chest": (6, 8, 0), "head": (-4, -30, 0), "upper_arm.R": (-86, 4, 0),
                                   "forearm.R": (-2, 0, 0), "upper_arm.L": (35, 0, -30), "forearm.L": (-40, 0, 0),
                                   "thigh.R": (-50, 0, 0), "shin.R": (46, 0, 0), "thigh.L": (32, 0, 0), "shin.L": (18, 0, 0)})
    stab_reach = dict(stab_lunge, **{"spine": (18, 38, 0), "upper_arm.R": (-90, 0, 0)})
    _pose_action(rig, "atk_dagger", [(1, R, None), (3, stab_coil, (0, -0.02, -0.05)), (4, _blend(stab_coil, stab_lunge, 0.4), (0, -0.03, 0.03)),
                                     (5, stab_lunge, (0, -0.05, 0.16)), (7, stab_reach, (0, -0.05, 0.17)), (9, _blend(stab_lunge, R, 0.5), (0, -0.02, 0.07)),
                                     (12, R, None)], 12)
    _pose_action(rig, "atk_thrust", [(1, R, None), (3, stab_coil, (0, -0.04, -0.07)), (5, _blend(stab_coil, stab_lunge, 0.4), (0, -0.05, 0.04)),
                                     (6, stab_lunge, (0, -0.06, 0.22)), (9, stab_reach, (0, -0.06, 0.23)), (12, _blend(stab_lunge, R, 0.5), (0, -0.03, 0.1)),
                                     (16, R, None)], 16)
    # --- arco: corpo de lado, braço esquerdo estica o arco, direito puxa a corda e solta ---
    # (resolvido numericamente: arco vertical com a barriga pra frente; mão direita na corda -> bochecha)
    bow_aim = {"spine": (2, 40, 0), "head": (0, -38, 0), "upper_arm.L": (-85, 30, 30), "forearm.L": (0, 0, 0),
               "hand.L": (90, 30, 0), "upper_arm.R": (-70, 30, 0), "forearm.R": (-80, 0, 0),
               "thigh.R": (14, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (14, 0, 0)}
    bow_draw = dict(bow_aim)
    bow_draw.update({"upper_arm.R": (-90, -90, 0), "forearm.R": (-110, 0, 0), "spine": (-4, 44, 0)})
    bow_release = dict(bow_aim)
    bow_release.update({"upper_arm.R": (-80, -40, 0), "forearm.R": (-55, 0, 0), "spine": (-2, 46, 0)})
    _pose_action(rig, "atk_bow", [(1, R, None), (4, bow_aim, None), (7, bow_draw, None), (8, bow_release, (0, 0.01, -0.02)),
                                  (11, bow_release, None), (16, R, None)], 16)
    # --- cajado/varinha: puxa e projeta a arma pra frente (projétil mágico) ---
    staff_wind = {"spine": (-8, -24, 0), "upper_arm.R": (-110, 80, 0), "forearm.R": (-60, 0, 0), "hand.R": (90, 90, -45),
                  "upper_arm.L": (-40, 0, -25), "forearm.L": (-60, 0, 0)}
    staff_hit = {"spine": (12, 16, 0), "upper_arm.R": (-110, 20, 0), "forearm.R": (-5, 0, 0), "hand.R": (90, 60, -45),
                 "upper_arm.L": (-70, 0, -10), "forearm.L": (-10, 0, 0), "thigh.R": (-24, 0, 0), "shin.R": (20, 0, 0)}
    _pose_action(rig, "atk_staff", [(1, R, None), (4, staff_wind, None), (7, staff_hit, (0, 0, 0.05)), (10, staff_hit, (0, 0, 0.04)),
                                    (16, R, None)], 16)
    # --- magia em área: ergue as mãos e empurra pra frente ---
    cast_up = {"spine": (-14, 0, 0), "head": (-16, 0, 0), "upper_arm.R": (-155, 0, 28), "forearm.R": (-22, 0, 0),
               "upper_arm.L": (-155, 0, -28), "forearm.L": (-22, 0, 0)}
    cast_hit = {"spine": (16, 0, 0), "head": (4, 0, 0), "upper_arm.R": (-78, 0, 10), "forearm.R": (-4, 0, 0),
                "upper_arm.L": (-78, 0, -10), "forearm.L": (-4, 0, 0), "thigh.R": (-22, 0, 0), "shin.R": (18, 0, 0)}
    _pose_action(rig, "cast", [(1, R, None), (6, cast_up, (0, 0.03, 0)), (10, cast_hit, (0, -0.02, 0.05)), (13, cast_hit, None),
                               (20, R, None)], 20)
    # --- buff/cura: braços abertos pro alto ---
    buff_up = {"spine": (-16, 0, 0), "head": (-22, 0, 0), "upper_arm.R": (-150, 0, 50), "forearm.R": (-15, 0, 0),
               "upper_arm.L": (-150, 0, -50), "forearm.L": (-15, 0, 0)}
    _pose_action(rig, "cast_buff", [(1, R, None), (8, buff_up, (0, 0.05, 0)), (12, buff_up, (0, 0.05, 0)), (18, R, None)], 18)
    # --- giro (skills físicas em volta de si) ---
    spin_arms = {"spine": (10, 0, 0), "upper_arm.R": (-82, 70, 0), "forearm.R": (-10, 0, 0),
                 "upper_arm.L": (-60, -50, 0), "forearm.L": (-20, 0, 0), "thigh.R": (-20, 0, 0), "shin.R": (20, 0, 0)}
    keys = [(1, R, None), (3, dict(spin_arms, root=(0, 0, 0)), (0, -0.04, 0))]
    for i, ang in enumerate((-120, -240, -360)):
        keys.append((3 + (i + 1) * 3, dict(spin_arms, root=(0, ang, 0)), (0, -0.04, 0)))
    keys.append((16, dict(R, root=(0, -360, 0)), None))
    _pose_action(rig, "atk_spin", keys, 16)
    # --- reações ---
    hit = {"spine": (-22, 8, 0), "head": (-28, 0, 10), "upper_arm.R": (10, 0, 35), "forearm.R": (-60, 0, 0),
           "upper_arm.L": (10, 0, -35), "forearm.L": (-60, 0, 0), "thigh.R": (12, 0, 0)}
    _pose_action(rig, "hit", [(1, R, None), (3, hit, (0, 0, -0.08)), (9, R, None)], 9)


# ---------------------------------------------------------------------------
# animações v3: ciclos procedurais (seno com fases defasadas = movimento sobreposto) para idle/corrida,
# pulo/queda/pouso, dash, reações com mais quadros e golpes com antecipação + acomodação.
# Os frames de impacto (IMPACT) não mudam: o tempo de dano do jogo continua igual.
# ---------------------------------------------------------------------------
def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _blend(a, b, w):
    """Pose entre a e b (w=0 -> a, w=1 -> b); bones ausentes usam READY."""
    out = {}
    for bn in set(a) | set(b):
        pa = a.get(bn, READY.get(bn, (0, 0, 0)))
        pb = b.get(bn, READY.get(bn, (0, 0, 0)))
        out[bn] = tuple(x + (y - x) * w for x, y in zip(pa, pb))
    return out


def _cycle(rig, name, frames, pose_at, step=2):
    """Ciclo fechado: amostra pose_at(fase 0..2π) a cada `step` frames; o último frame = o primeiro."""
    keys = []
    f = 1
    while f <= frames + 1:
        ph = math.tau * (f - 1) / frames
        pose, hips = pose_at(ph)
        keys.append((f, pose, hips))
        f += step
    if keys[-1][0] != frames + 1:
        pose, hips = pose_at(math.tau)
        keys.append((frames + 1, pose, hips))
    _pose_action(rig, name, keys, frames + 1, base={})


def _idle_pose(ph):
    s, s2 = math.sin(ph), math.sin(2 * ph)
    p = {
        "hips": (0, 2 * s, 0),
        "spine": (6 + 1.5 * math.sin(ph + 0.4), -2 * s, 0),
        "chest": (2.5 * math.sin(ph + 0.8), -1.5 * s, 0),          # respiração
        "neck": (0, 0, 0),
        "head": (-4 - 2 * math.sin(ph + 1.2), 5 * math.sin(ph * 1 + 2.0), 1.5 * s),
        "upper_arm.R": _add(READY["upper_arm.R"], (3 * math.sin(ph + 0.9), 0, 0)),
        "forearm.R": _add(READY["forearm.R"], (-4 * math.sin(ph + 1.3), 0, 0)),
        "hand.R": READY["hand.R"],
        "upper_arm.L": _add(READY["upper_arm.L"], (3 * math.sin(ph + 1.1), 0, -2 * math.sin(ph + 1.4))),
        "forearm.L": _add(READY["forearm.L"], (-5 * math.sin(ph + 1.5), 0, 0)),
        "hand.L": (0, 0, 0),
        "thigh.R": _add(READY["thigh.R"], (-2 * s, 0, 0)), "shin.R": _add(READY["shin.R"], (3 * s, 0, 0)),
        "thigh.L": _add(READY["thigh.L"], (2 * s, 0, 0)), "shin.L": _add(READY["shin.L"], (2 * s, 0, 0)),
        "foot.R": (0, 0, 0), "foot.L": (0, 0, 0),
    }
    return p, (0.012 * s, -0.012 + 0.008 * s2, 0)


def _run_pose(ph):
    s, c = math.sin(ph), math.cos(ph)
    swing_r = max(0.0, c) ** 1.4           # perna direita passando pra frente (no ar)
    swing_l = max(0.0, -c) ** 1.4
    p = {
        "root": (0, 0, 0),
        "hips": (0, 9 * s, 3 * c),
        "spine": (20, -15 * s, 0),
        "chest": (4, -7 * s, -2 * c),
        "neck": (0, 4 * s, 0),
        "head": (-12, 14 * s, 2 * c),          # cabeça estável olhando pra frente
        # pernas curtas do chibi: passada ampla (±62°) e joelho bem dobrado na volta
        "thigh.R": (-62 * s, 0, 0), "shin.R": (16 + 100 * swing_r, 0, 0), "foot.R": (-26 * swing_r + 18 * max(0.0, -s), 0, 0),
        "thigh.L": (62 * s, 0, 0), "shin.L": (16 + 100 * swing_l, 0, 0), "foot.L": (-26 * swing_l + 18 * max(0.0, s), 0, 0),
        # braço da arma balança pouco (lâmina estável, em guarda); o do escudo balança mais
        "upper_arm.R": (READY["upper_arm.R"][0] + 18 * s, 14, 0), "forearm.R": (-55 + 8 * c, 0, 0), "hand.R": READY["hand.R"],
        "upper_arm.L": (-46 * s - 14, -14, 0), "forearm.L": (-62 - 16 * c, 0, 0), "hand.L": (0, 0, 0),
    }
    return p, (0, 0.03 * math.cos(2 * ph) - 0.012, 0)


def _rolled(euler_deg, roll_deg):
    """Euler (graus) com um giro extra no eixo do osso."""
    q = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_quaternion() @ Quaternion((0, 1, 0), math.radians(roll_deg))
    return tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def _block_pose(ph):
    """Guarda sem escudo. Revisão 2026-11-23 (pacote C9): era uma pose parada (2-3° em 4 ossos). Agora respira (peito e
    ombros, fases defasadas) e troca o peso entre os pés: o quadril vai e volta para o lado e afunda, o joelho da frente
    dobra, o tronco torce um pouco e a cabeça compensa (continua olhando o golpe); os braços da guarda sobem e descem juntos."""
    s = math.sin(ph)
    b = math.sin(ph + 0.6)           # respiração (peito)
    w = math.sin(ph - 0.9)           # peso: atrasado em relação à respiração
    p = {
        "hips": (0, 3.5 * w, 1.5 * w),
        "spine": (10 + 2.5 * s, -6 - 4 * w, 0), "chest": (1 + 3.5 * b, -2.5 * w, 0), "neck": (0, 2 * w, 0),
        "head": (-2 - 2.5 * b, 4 + 4.5 * w, -1.5 * w),
        "upper_arm.L": (-58 + 4.5 * b, -22, 0), "forearm.L": (-78 - 5 * math.sin(ph + 1.4), 0, 0), "hand.L": (0, 0, 0),
        "upper_arm.R": (-74 + 4 * math.sin(ph + 0.3), 34 - 3 * w, 0), "forearm.R": (-62 - 5.5 * math.sin(ph + 1.0), 0, 0), "hand.R": (150, 0, -60),
        "thigh.R": (-20 - 5 * w, 0, 0), "shin.R": (26 + 8 * w, 0, 0), "foot.R": (-3 * w, 0, 0),
        "thigh.L": (14 + 3.5 * w, 0, 0), "shin.L": (14 - 4.5 * w, 0, 0),
    }
    return p, (0.014 * w, -0.04 - 0.012 * w, 0.006 * s)


def _shield_guard_pose(ph):
    """Guarda de escudo: antebraço atravessado na frente do peito, escudo de pé com a face para o golpe. Corpo atrás do escudo,
    peso no pé de trás. Braço achado por busca no rig (tools/blender/shield_mount.py --guard): face à frente, sem tocar tronco/cabeça."""
    s = math.sin(ph)
    p = {
        "spine": (12 + 1.5 * s, -10, 0), "chest": (3 + 2 * math.sin(ph + 0.6), -6, 0), "head": (-4, 8, 0),
        "upper_arm.L": (-60 + 2 * s, 22.5, -37.5), "forearm.L": _rolled((-67.5, 0, 0), -15), "hand.L": (0, 0, 0),
        "upper_arm.R": (-40, 25, 0), "forearm.R": (-45 - 3 * s, 0, 0), "hand.R": READY["hand.R"],
        "thigh.R": (-24, 0, 0), "shin.R": (30 + 2 * s, 0, 0), "thigh.L": (18, 0, 0), "shin.L": (16, 0, 0),
    }
    return p, (0, -0.05 - 0.006 * s, 0)


# Escudos altos (shield_kit.TALL): guarda com o braço 15 graus mais baixo e a placa mais inclinada (as cristas dos elmos
# de conjunto ficam livres) e corrida com o braço do escudo quieto e mais à frente (balanço de 15 graus em vez de 46: o
# canto de cima da placa não entra no elmo). Só o braço esquerdo muda; poses achadas em
# production/qa/tall-shield-guard-study-2026-11-15.md. No jogo: KitModel.TALL_CLIPS.
TALL_SHIELD_CLIPS = {"run": "run_shield_tall", "block_shield": "block_shield_tall"}


def _shield_guard_tall_pose(ph):
    p, hips = _shield_guard_pose(ph)
    return dict(p, **{"upper_arm.L": (-45 + 2 * math.sin(ph), 22.5, -37.5), "forearm.L": _rolled((-67.5, 0, 0), -30)}), hips


def _run_shield_tall_pose(ph):
    p, hips = _run_pose(ph)
    s, c = math.sin(ph), math.cos(ph)
    return dict(p, **{"upper_arm.L": (-15 * s - 38, -14, 0), "forearm.L": (-62 - 16 * 15 / 46 * c, 0, 0)}), hips


# Guarda montada do escudo alto (clipe block_ride_tall; no jogo RidePose.GUARD_CLIP_TALL). A guarda montada comum soma um
# giro à guarda a pé (RidePose.GUARD_DELTA) e põe o escudo acima do pescoço do cavalo; a placa de 1 m a 1,6 m não cabe lá
# e atravessava pescoço e cernelha. Aqui o braço abre para o lado esquerdo e a placa desce de pé por fora do ombro do
# cavalo, com a face virada para a frente o quanto dá (uns 30 graus). Braço achado por tools/blender/shield_ride_solve.py
# -- solve --mount=mob_horse,mob_dire_wolf_mount (sem cruzar cavalo nem lobo no idle e no galope, 8 cm de folga, nem o
# corpo do cavaleiro, nos escudos altos); tronco ereto, quadril na sela. Montaria nova ou escudo alto novo: -- check.
SHIELD_RIDE_TALL = {"upper_arm.L": (5.0, 10.0, -87.5), "forearm.L": ((-85.0, 0, 0), -75)}


def _shield_ride_tall_pose(ph):
    p, _hips = _shield_guard_tall_pose(ph)
    s = math.sin(ph)
    ua, (fa, roll) = SHIELD_RIDE_TALL["upper_arm.L"], SHIELD_RIDE_TALL["forearm.L"]
    return dict(p, **{"spine": (3 + 1.5 * s, -10, 0), "upper_arm.L": (ua[0] + 2 * s, ua[1], ua[2]), "forearm.L": _rolled(fa, roll)}), (0, 0, 0)


def animate_tall_shield(rig):
    """Clipes dos escudos altos. Fora do animate_v3 de propósito: só os kits de quem empunha escudo (build_kit) ganham,
    os outros kits e os monstros (mob_clips) não mudam."""
    _cycle(rig, "block_shield_tall", 32, _shield_guard_tall_pose, step=4)
    _cycle(rig, "run_shield_tall", 16, _run_shield_tall_pose, step=1)
    _cycle(rig, "block_ride_tall", 32, _shield_ride_tall_pose, step=4)


# Sequência de duas mãos do Golpe do Cruzado (skill pal_crusader_strike, efeito "strikes"): um clipe por golpe.
# Impactos nos quadros em que EntityView._strike_step os espera (preparos de 0,16 / 0,21 / 0,24 s: os clipes tocam a ~1x).
CHAIN_CLASSES = ("paladin",)                                 # só o kit de quem tem a skill ganha os clipes
IMPACT.update({"atk_2h_chain_a": 5, "atk_2h_chain_b": 6, "atk_2h_chain_c": 7})


def animate_crusader(rig, sex):
    """Corte largo (direita -> esquerda), revés (esquerda -> direita) e golpe de cima com passo à frente, as duas mãos no
    cabo e os pés plantados. Poses resolvidas por FK em crusader_chain_solve.py (desenho das chaves lá), gravadas em
    crusader_chain_data.py. Fora do animate_v3: os outros kits e os monstros não mudam."""
    import crusader_chain_data
    for name, (end, keys) in crusader_chain_data.SOLVED[sex].items():
        _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)


# Clipes de arquétipo do pacote C2 (2026-11-23): gesto próprio por tipo de skill, só nos kits das classes que usam.
# Quadro de impacto (= EntityView.IMPACT_FRAME) e kits que levam cada um (None = todos, inclusive os genéricos de NPC).
C2_IMPACT = {"cast_heal_nature": 8, "cast_curse": 8, "cast_wind": 9, "summon_rise": 11, "summon_call": 9, "atk_bow_charge": 12,
             "atk_pistol_pair": 6, "atk_pistol_fan": 6, "atk_scythe_reap": 8, "shout_rally": 7}
C2_CLASSES = {"cast_heal_nature": ("druid",), "cast_curse": ("necromancer",), "cast_wind": ("druid", "elementalist", "ranger"),
              "summon_rise": ("necromancer",), "summon_call": ("druid", "ranger", "elementalist"), "atk_bow_charge": ("ranger",),
              "atk_pistol_pair": ("assassin",), "atk_pistol_fan": ("assassin",), "atk_scythe_reap": ("necromancer",), "shout_rally": None}
# kits em que o clipe sai ESPELHADO: o Ranger leva o arco na esquerda, então assobia com a direita e ergue o arco
C2_MIRROR = {"summon_call": ("ranger",)}
IMPACT.update(C2_IMPACT)


def animate_archetypes(rig, sex, class_id=None):
    """Clipes de arquétipo (cura da natureza, maldição, vento, erguer/chamar invocação, tiro carregado, par e leque de
    pistola, ceifada, grito de aliado). Poses resolvidas por FK em archetype_clips_solve.py (desenho das chaves lá),
    gravadas em archetype_clips_data.py. Fora do animate_v3: os monstros e os clipes que já existiam não mudam."""
    import archetype_clips_data
    for name, (end, keys) in archetype_clips_data.SOLVED[sex].items():
        own = C2_CLASSES.get(name)
        if own is None or class_id in own:
            if class_id in C2_MIRROR.get(name, ()):
                keys = [(f, _mirror(pose), (-hips[0], hips[1], hips[2])) for f, pose, hips in keys]
            _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)


# Onda 2 da auditoria de golpes (production/qa/anim-audit-2026-12-05.md): clipes resolvidos por FK em wave2_clips_solve.py
# (desenho das chaves lá), gravados em wave2_clips_data.py. Só nos kits das classes que usam (os outros kits, os genéricos de
# NPC e os monstros não mudam). Os que já existiam (atk_bow, atk_shoot_multi, atk_bow_charge, atk_2h) são SUBSTITUÍDOS no kit
# da classe, com o impacto no mesmo quadro; atk_axe_a/b e atk_sweep_2h são novos (EntityView precisa mandar para eles).
W2_IMPACT = {"atk_axe_a": 5, "atk_axe_b": 5, "atk_sweep_2h": 8}
W2_CLASSES = {"atk_bow": ("ranger",), "atk_shoot_multi": ("ranger",), "atk_bow_charge": ("ranger",),
              "atk_axe_a": ("berserker",), "atk_axe_b": ("berserker",),
              "atk_sweep_2h": ("berserker", "paladin", "druid"), "atk_2h": ("berserker", "paladin", "druid")}
IMPACT.update(W2_IMPACT)
# Flecha na mão da corda: osso arrow.R (filho de hand.R) só no kit do Ranger. A malha da flecha vai soldada em CADA arco
# (0 malhas a mais) com peso 1 nesse osso, modelada ARROW_K vezes menor em volta da junta: com o osso em repouso (escala 1)
# ela some dentro do punho, e os clipes de arco chaveiam escala ARROW_K do encaixe até o disparo (o quadro do impacto já
# sai sem ela). Todo clipe do kit grava o osso (o export amostra todos), então clipe interrompido não deixa flecha na mão.
ARROW_CLASSES = ("ranger",)
ARROW_BONE = "arrow.R"
ARROW_K = 40.0
ARROW_LEN = 0.7                 # do encaixe (2 cm atrás da mão) à ponta


def add_arrow_bone(base):
    """Osso da flecha no rig (chame logo depois do build_base, antes das armas): junta no centro da mão direita, eixo Y do
    osso = para onde a flecha aponta (frente, no repouso)."""
    rig = base["rig"]
    g = hand_center(base, ".R")
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    b = eb.new(ARROW_BONE)
    b.head = g
    b.tail = g + Vector((0, -0.06, 0))
    b.roll = 0.0
    b.parent = eb["hand.R"]
    b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")


def attach_arrow(base, bow, mats):
    """Solda a flecha (peso 1 em arrow.R) na malha de um arco. Sem o osso no rig (kits que não são do Ranger) não faz nada."""
    rig = base["rig"]
    if ARROW_BONE not in rig.data.bones:
        return
    g = hand_center(base, ".R")
    f = Vector((0, -1, 0))
    L = ARROW_LEN
    wh = mats.get("white") or mat("m_white", (0.96, 0.94, 0.88))
    parts = [tube("arw_shaft", g + f * -0.02, g + f * (L - 0.1), 0.013, 0.013, mats["wood"], 5),
             tube("arw_head", g + f * (L - 0.1), g + f * L, 0.034, 0.004, mats["metal"], 4),
             box("arw_fl_a", (0.085, 0.14, 0.012), g + f * 0.07, wh), box("arw_fl_b", (0.012, 0.14, 0.085), g + f * 0.07, wh)]
    obj = _join(parts, "arw_tmp")
    for v in obj.data.vertices:
        v.co = g + (v.co - g) / ARROW_K
    skin_rigid(obj, rig, ARROW_BONE)
    with bpy.context.temp_override(active_object=bow, object=bow, selected_objects=[bow, obj], selected_editable_objects=[bow, obj]):
        bpy.ops.object.join()


def _arrow_keys(rig, name, keys):
    """Chaves do osso da flecha num clipe: keys = [(quadro, giro XYZ em graus, visível)] (escala ARROW_K ou 1)."""
    pb = rig.pose.bones.get(ARROW_BONE)
    if pb is None:
        return
    ad = rig.animation_data
    act = next(t.strips[0].action for t in ad.nla_tracks if t.name == name)
    ad.action = act
    try:
        if act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    prev = {}
    for frame, rot, on in sorted(keys, key=lambda k: k[0]):
        _key_rot(pb, rot, frame, prev)
        k = ARROW_K if on else 1.0
        pb.scale = (k, k, k)
        pb.keyframe_insert("scale", frame=frame)
    for fc in _fcurves(act):
        if fc.data_path.endswith('"%s"].scale' % ARROW_BONE):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    ad.action = None
    _reset_pose(rig)
    pb.scale = (1, 1, 1)


def animate_wave2(rig, sex, class_id=None):
    """Arco (corpo de lado, arco esticado e inclinado, flecha na mão, soltar e acompanhar), machadadas alternadas, varrida
    de duas mãos e o golpe de cima de duas mãos. Poses de wave2_clips_solve.py -> wave2_clips_data.py."""
    import wave2_clips_data
    for name, (end, keys) in wave2_clips_data.SOLVED[sex].items():
        if class_id not in W2_CLASSES.get(name, ()):
            continue
        _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)
        if class_id in ARROW_CLASSES:
            _arrow_keys(rig, name, [(f, pose.get(ARROW_BONE, (0, 0, 0)), bool(pose.get("arrow_on"))) for f, pose, hips in keys])


# Onda 3 da auditoria de golpes (anim-audit-2026-12-05.md A5, §5, §7.4, §8): clipes de wave3_clips_solve.py -> wave3_clips_data.py.
# atk_spin e die SUBSTITUEM os do animate_combat/animate_v3 em todo kit de jogador/NPC (classe None = todos; os monstros
# humanoides do mob_kit não passam por aqui e ficam como estavam); atk_rifle substitui o do kit do Ranger (impacto no mesmo
# quadro); atk_scythe_a/b (ceifada curta do básico da foice) e atk_hammer_ground (martelada no chão do Templário) são novos.
W3_IMPACT = {"atk_scythe_a": 7, "atk_scythe_b": 7, "atk_hammer_ground": 8}
W3_CLASSES = {"atk_spin": None, "die": None, "atk_rifle": ("ranger",), "atk_scythe_a": ("necromancer",), "atk_scythe_b": ("necromancer",),
              "atk_hammer_ground": ("paladin", "bishop")}      # Bispo (onda 5): a maça no chão do Clérigo de Batalha (Tremor Sagrado)
IMPACT.update(W3_IMPACT)


def animate_wave3(rig, sex, class_id=None):
    """Giro com recolhimento e braços esticados, morte com tranco, coice do mosquete, ceifada curta e martelada no chão."""
    import wave3_clips_data
    for name, (end, keys) in wave3_clips_data.SOLVED[sex].items():
        own = W3_CLASSES.get(name)
        if own is None or class_id in own:
            _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)


# Onda 5 (anim-audit-2026-12-05.md A6): par de golpes básicos das garras do Berserker Punhos, de wave5_clips_solve.py ->
# wave5_clips_data.py. Soco-rasgo com as lâminas deitadas apontando para a frente e a garra por FORA do corpo (antes o básico
# era o atk_dual_a/b: as garras sumiam atrás da aba do elmo). Novos: EntityView precisa mandar o básico de garra para eles
# (sem o clipe no kit, atk_dual_a/b). Mesmo impacto (5) e preparo (3) do atk_dual_a/b.
W5_IMPACT = {"atk_claw_a": 5, "atk_claw_b": 5}
W5_CLASSES = {"atk_claw_a": ("berserker",), "atk_claw_b": ("berserker",)}
IMPACT.update(W5_IMPACT)


def animate_wave5(rig, sex, class_id=None):
    """Soco-rasgo das garras: atk_claw_a (direita) e atk_claw_b (esquerda, espelho)."""
    import wave5_clips_data
    for name, (end, keys) in wave5_clips_data.SOLVED[sex].items():
        if class_id in W5_CLASSES.get(name, ()):
            _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)


# Empunhadura de Titã (Berserker ascendido: machado de duas mãos em CADA mão; no jogo o da esquerda é o da direita espelhado
# no osso hand.L, KitModel._ensure_off_twohand). Antes o par tocava o atk_sweep, em que a mão esquerda segura o MESMO cabo: o
# 2º machado ficava em cima do 1º ou atrás das costas. Clipes só do kit do Berserker, de titan_clips_solve.py ->
# titan_clips_data.py (desenho das chaves lá): atk_titan_a (talho largo do machado direito), atk_titan_b (espelho, o esquerdo),
# atk_titan_x (tesoura: os dois abrem e cruzam na frente; golpes em leque das skills), atk_titan_slam (os dois de cima; no
# lugar do atk_finisher), a guarda do par parado (idle_titan: um machado de cada lado, em pé, lâminas para fora) e a corrida
# (run_titan, 2026-12-07 a pedido do jogador: carga com os DOIS machados à frente do peito, titan_run_pose). Todos começam e acabam na guarda do par (não na READY). EntityView.titan_clip escolhe; impactos = IMPACT_FRAME.
# Onda 2 do par (2026-12-07): reações/movimento (TITAN_REACT: o corpo do clipe comum com os braços do par; KitModel.TITAN_CLIPS)
# e os golpes de skill que ainda tocavam o clipe comum (salto, investida, giro, rajada, rasgar, arremesso, brado, força;
# EntityView.TITAN_SKILL_CLIP). Mesmos quadros-chave, duração e impacto do clipe comum de cada um.
TITAN_IMPACT = {"atk_titan_a": 8, "atk_titan_b": 8, "atk_titan_x": 8, "atk_titan_slam": 10,
                "atk_titan_leap": 12, "atk_titan_charge": 5, "atk_titan_spin": 8, "atk_titan_flurry": 5, "atk_titan_claw": 6,
                "atk_titan_throw": 7, "shout_titan": 7, "buff_power_titan": 7}
TITAN_REACT = ("hit_titan", "jump_titan", "fall_titan", "land_titan", "dash_titan", "block_titan", "die_titan")
TITAN_CLASSES = ("berserker",)
TITAN_ARMS = ("upper_arm.R", "forearm.R", "hand.R", "upper_arm.L", "forearm.L", "hand.L")
TITAN_RUN_SWING = 3.0           # graus que cada braço balança alternado na corrida (machado pesado: quase parado)
TITAN_RUN_PUMP = 5.0            # graus que os DOIS braços sobem e descem juntos a cada passada
TITAN_RUN_LAG = 0.7             # atraso (rad) do soco dos braços em relação ao tranco do quadril
TITAN_RUN_LEAN = 8.0            # graus a mais de tronco deitado que a corrida comum
TITAN_RUN_TWIST = 0.3           # torção do tronco/quadril x a da corrida comum
TITAN_RUN_SPREAD = 7.0          # graus que cada coxa abre para o lado
TITAN_RUN_BOB = 0.04            # tranco vertical do quadril (m; a corrida comum tem 0,03)
TITAN_RUN_DROP = 0.025          # quadril mais baixo (m)
IMPACT.update(TITAN_IMPACT)


def animate_titan(rig, sex, class_id=None):
    """Golpes e guarda do par de machados de duas mãos (Empunhadura de Titã). Fora do animate_v3: só o kit do Berserker."""
    if class_id not in TITAN_CLASSES:
        return
    import titan_clips_data
    solved = titan_clips_data.SOLVED[sex]
    for name in tuple(TITAN_IMPACT) + TITAN_REACT:
        end, keys = solved[name]
        _pose_action(rig, name, [(f, dict(pose), hips) for f, pose, hips in keys], end)
    carry_i = solved["idle_titan"][1][0][1]
    carry_r = solved["run_titan"][1][0][1]
    _cycle(rig, "idle_titan", 48, lambda ph: titan_idle_pose(carry_i, ph), step=3)
    _cycle(rig, "run_titan", 16, lambda ph: titan_run_pose(carry_r, ph), step=1)


def titan_idle_pose(carry, ph):
    """Guarda do par parado: o idle do kit com os braços da chave resolvida (respiração leve nos ombros)."""
    p, h = _idle_pose(ph)
    for b in TITAN_ARMS:
        p[b] = carry[b]
    p["upper_arm.R"] = _add(carry["upper_arm.R"], (2.0 * math.sin(ph + 0.9), 0, 0))
    p["upper_arm.L"] = _add(carry["upper_arm.L"], (2.0 * math.sin(ph + 1.4), 0, 0))
    return p, h


def titan_run_pose(carry, ph):
    """Corrida do par (carga do Berserker): os dois machados À FRENTE do peito, cabeças para a frente e para cima. Corpo pesado:
    tronco mais deitado e quase sem torção (os machados não varrem de lado), quadril mais baixo com tranco maior a cada passo,
    pernas abertas; os dois braços socam juntos a cada passada (2x por ciclo, um pouco atrasados: o peso dos machados)."""
    p, h = _run_pose(ph)
    s, c = math.sin(ph), math.cos(ph)
    k = TITAN_RUN_TWIST
    p["hips"] = (0, 9 * k * s, 3 * c)
    p["spine"] = (20 + TITAN_RUN_LEAN, -15 * k * s, 0)
    p["chest"] = (4, -7 * k * s, -2 * c)
    p["neck"] = (0, 4 * k * s, 0)
    p["head"] = (-12 - TITAN_RUN_LEAN * 0.7, 14 * k * s, 2 * c)
    for side, sx in ((".R", -1.0), (".L", 1.0)):
        th = p["thigh" + side]
        p["thigh" + side] = (th[0], th[1], sx * TITAN_RUN_SPREAD)
    pump = TITAN_RUN_PUMP * math.cos(2 * ph - TITAN_RUN_LAG)
    for b in TITAN_ARMS:
        p[b] = carry[b]
    p["upper_arm.R"] = _add(carry["upper_arm.R"], (pump + TITAN_RUN_SWING * s, 0, 0))
    p["upper_arm.L"] = _add(carry["upper_arm.L"], (pump - TITAN_RUN_SWING * s, 0, 0))
    return p, (h[0], TITAN_RUN_BOB * math.cos(2 * ph) - 0.012 - TITAN_RUN_DROP, h[2])


def mirrored_left(rig, src, name):
    """Cópia espelhada (X do rig) de uma arma da mão direita, presa em hand.L: o machado esquerdo da Empunhadura de Titã como
    o jogo o monta. Só para medir/ver (folga do chão, folhas de revisão): quem chama apaga antes do export."""
    me = src.data.copy()
    o = bpy.data.objects.new(name, me)
    src.users_collection[0].objects.link(o)
    bpy.context.view_layer.update()
    m = rig.matrix_world.inverted() @ src.matrix_world
    for v in me.vertices:
        c = m @ v.co
        v.co = (-c.x, c.y, c.z)
    me.flip_normals()
    o.matrix_world = rig.matrix_world.copy()
    o.vertex_groups.clear()                  # os grupos vêm junto com a malha copiada (hand.R)
    skin_rigid(o, rig, "hand.L")
    return o


def clear_titan(rig, class_id=None):
    """Folga do chão do machado ESQUERDO nos golpes do par (o kit não traz a malha: espelha cada wpn_main_axe2h*, mede e apaga)."""
    if class_id not in TITAN_CLASSES:
        return {}
    clips = [n for n in _tracks(rig) if (n in TITAN_IMPACT or n in TITAN_REACT) and not n.startswith(GROUND_SKIP)]
    src = [o for o in rig.children if o.type == "MESH" and o.name.startswith("wpn_main_axe2h")]
    if not clips or not src:
        return {}
    tmp = [mirrored_left(rig, o, "tmp_titan_%d" % i) for i, o in enumerate(src)]
    out = clear_ground(rig, [("hand.L", tmp, "turn")], clips)
    for o in tmp:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    return out


# Postura por classe (auditoria 4.4, opção B de production/qa/evidence/anim-wave3/code/stance-layer-proposal.md; onda 5): antes
# todo kit tocava golpes byte a byte iguais (um Berserker batia como um Bispo). Aqui cada classe ganha um DELTA de pose
# somado aos clipes de golpe/skill do kit dela, depois de todos os animate_* e ANTES da folga do chão (clear_weapons):
#   lean  = graus de inclinação do tronco para a frente (no osso spine, no referencial do quadril: vale com o tronco torcido);
#           a cabeça compensa `head` do giro (não vira para o chão) e os BRAÇOS compensam `arms` dele em volta da linha dos
#           ombros (giro rígido dos dois braços + arma: as duas mãos continuam no cabo). Com arms = 0 a arma mergulhava com o
#           tronco e a folga do chão (clear_ground) passava a girar a mão em +48% dos quadros do Berserker, mudando o lado de
#           golpes da tabela; com a compensação a arma guarda a direção que o clipe desenhou, só um pouco mais à frente e abaixo;
#   drop  = quadril desce (m) e `back` = recua (m): agachado, com o peso atrás do tronco inclinado;
#   wide  = cada pé abre para o lado (m);
#   ease  = (p0, p1), opcional: a inclinação entra inteira com o tronco do clipe a até p0 graus para a frente e some em p1
#           (p1 - p0 >= lean: o tronco nunca volta para trás no meio do golpe). Berserker (2026-12-14): nas machadadas de cima
#           (atk_axe_a/b, atk_2h; tronco a 23-26° no impacto) a ponta do machado já encosta no chão, e QUALQUER inclinação a
#           mais (5° bastava) a afundava 4-9 cm; a folga do chão girava então a mão 20-45° e a ponta caía 0,40-0,56 m longe
#           de onde a tabela de golpes a mediu. Baixar só o `lean` não resolvia (11 -> 7 -> 5: mesmos 0,45 m). Com ease a
#           postura fica na guarda, no preparo e nos golpes de tronco em pé, e o golpe já dobrado bate como foi desenhado
#           (medidas em production/qa/evidence/anim-wave5/berlean-2026-12-14/).
# Os pés ficam PLANTADOS onde o clipe original os punha (mais a abertura): coxa e canela são resolvidas por quadro até o
# tornozelo voltar ao lugar e o pé guarda a orientação que tinha. O delta entra e sai em rampa (STANCE_IN / STANCE_OUT quadros),
# então o 1º e o último quadro do clipe continuam na guarda comum (emenda com idle/corrida igual). Quadros de impacto, duração
# e o lado de cada golpe (WeaponArcs.CLIP_ARC / swing_table.json) NÃO mudam: o delta só inclina/abaixa o corpo inteiro.
# Só os kits de classe de STANCE passam por aqui (build_kit); genéricos de NPC, monstros humanoides e formas ficam como eram.
STANCE = {
    "berserker": {"lean": 7.0, "drop": 0.02, "back": 0.03, "wide": 0.08, "head": 0.6, "arms": 0.85, "ease": (8.0, 16.0)},  # baixo e largo, tronco para a frente
    "assassin": {"lean": 17.0, "drop": 0.03, "back": 0.05, "wide": 0.02, "head": 0.65, "arms": 0.85},     # agachado, bem inclinado
    "paladin": {"lean": -6.0, "drop": 0.01, "back": 0.0, "wide": 0.045, "head": 0.5, "arms": 0.85},           # ereto e plantado
    "druid": {"lean": 6.0, "drop": 0.02, "back": 0.015, "wide": 0.03, "head": 0.6, "arms": 0.85},           # firme no chão, leve para a frente
}
# prefixo do clipe -> quanto do delta ele leva (golpes inteiro; brados, buffs, magias e invocações uma parte). Laços e reações
# (idle, run, block*, hit, die, jump, fall, land, dash) ficam fora.
STANCE_CLIPS = (("atk_", 1.0), ("shout", 0.6), ("buff", 0.5), ("cast", 0.5), ("summon", 0.5))
# classe -> clipes (nome exato) que ficam SEM o delta: com ele a folga do chão mudava o lado do golpe medido na tabela de golpes
# (Druida, atk_claw com o malho de duas mãos: a ponta ia de +0,30 m para -0,10 m entre IMPACTO-2 e IMPACTO+1; CLIP_ARC "atk_claw|mace2h")
STANCE_SKIP = {"druid": ("atk_claw",)}
STANCE_IN = 2                   # quadros de rampa na entrada (o delta está inteiro no quadro 3: antes de todo preparo)
STANCE_OUT = 3                  # ... e na saída
STANCE_PITCH = (-16.0, 40.0)    # inclinação do peito (graus, frente +) que o delta não ultrapassa
STANCE_HIPS = (0.20, 0.32)      # altura do quadril (m): abaixo do 1º o delta não desce nada, acima do 2º desce inteiro (repouso 0,38)
# graus a mais que os braços podem girar (em volta da linha dos ombros) para o punho guardar a altura. 0 = DESLIGADO: com 14 a
# folga do chão caía abaixo da de antes da postura (Berserker 393 -> 373 quadros), mas a arma passava a seguir o clipe desenhado
# e não o corrigido de sempre, e 5 linhas com arco trocavam de lado na tabela de golpes (com 0 são 2, só no passo mais rápido)
STANCE_LIFT = 0.0
STANCE_LOG = {}                 # (classe, clipe) -> pior resto do pé (m) da última passada


def stance_weight(name):
    for pre, w in STANCE_CLIPS:
        if name.startswith(pre):
            return w
    return 0.0


def apply_stance(rig, class_id):
    """Soma a postura da classe (STANCE) aos clipes de golpe/skill do rig. Devolve {clipe: pior resto do pé em m}
    (quanto o tornozelo ficou fora do lugar do clipe original, sem contar a abertura)."""
    cfg = STANCE.get(class_id)
    if not cfg:
        return {}
    ad = rig.animation_data
    sc = bpy.context.scene
    bones = rig.data.bones
    legs = [("thigh" + s, "shin" + s, "foot" + s, sx) for s, sx in ((".R", -1.0), (".L", 1.0))]
    need = ["root", "hips", "spine", "chest", "head", "upper_arm.R", "upper_arm.L", "forearm.R", "forearm.L", "hand.R", "hand.L"] + [b for leg in legs for b in leg[:3]]
    rel = {b: (bones[b].parent.matrix_local.inverted() @ bones[b].matrix_local) if bones[b].parent else bones[b].matrix_local.copy()
           for b in need}
    root_inv = rel["root"].inverted()                               # espaço do rig <- eixos do osso root
    hips_rel3 = (rel["root"] @ rel["hips"]).to_3x3().inverted()     # deslocamento escrito no espaço do rig -> location do quadril
    rx = lambda deg: Matrix.Rotation(math.radians(deg), 4, "X")
    out = {}
    frame0 = sc.frame_current
    for name, track in _tracks(rig).items():
        k = stance_weight(name)
        if k <= 0.0 or name in STANCE_SKIP.get(class_id, ()):
            continue
        act = track.strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        end = int(round(act.frame_range[1]))
        samples = []
        for f in range(1, end + 1):                                 # pose original, quadro a quadro
            sc.frame_set(f)
            samples.append({b: rig.pose.bones[b].matrix_basis.copy() for b in need})
        worst = 0.0
        prev = {}
        for f, B in zip(range(1, end + 1), samples):
            t = max(0.0, min(1.0, (f - 1) / STANCE_IN, (end - f) / STANCE_OUT))
            w = k * t * t * (3.0 - 2.0 * t)
            m_root = rel["root"] @ B["root"]
            m_hips0 = m_root @ rel["hips"] @ B["hips"]
            # limites: quadril que o clipe já pôs perto do chão não desce mais (golpe de cima agachado, pouso) e o tronco
            # que o clipe já dobrou não passa de STANCE_PITCH (a cabeça enorme viraria para o chão)
            body = (m_root @ root_inv).to_3x3()
            up = body.inverted() @ ((m_hips0 @ rel["spine"] @ B["spine"] @ rel["chest"] @ B["chest"]).to_3x3() @ Vector((0, 1, 0)))
            pitch0 = math.degrees(math.atan2(-up.y, up.z))
            lean = cfg["lean"] * w
            ease = cfg.get("ease")                                 # (p0, p1): tronco que o clipe já dobrou p1 graus não ganha inclinação nenhuma
            if ease and lean > 0.0:
                lean *= max(0.0, min(1.0, (ease[1] - pitch0) / max(1e-6, ease[1] - ease[0])))
            lean = min(lean, max(0.0, STANCE_PITCH[1] - pitch0)) if lean > 0 else max(lean, min(0.0, STANCE_PITCH[0] - pitch0))
            low = max(0.0, min(1.0, (m_hips0.to_translation().z - STANCE_HIPS[0]) / (STANCE_HIPS[1] - STANCE_HIPS[0])))
            # quadril: desce e recua no referencial do boneco (frente = -Y, cima = +Z)
            d = hips_rel3 @ Vector((0.0, cfg["back"] * w, -cfg["drop"] * w * low))
            loc = B["hips"].to_translation() + d
            b_hips = Matrix.Translation(loc) @ B["hips"].to_3x3().to_4x4()
            m_hips = m_root @ rel["hips"] @ b_hips
            new = {"spine": rx(lean) @ B["spine"], "head": rx(-lean * cfg["head"]) @ B["head"]}
            # braços: giro rígido em volta da linha dos ombros (os dois ombros estão no eixo: as mãos não se afastam uma da
            # outra), desfazendo `arms` da parte da inclinação que cai nesse eixo
            m_chest = m_hips @ rel["spine"] @ new["spine"] @ rel["chest"] @ B["chest"]
            sh = {a: (m_chest @ rel[a]).to_translation() for a in ("upper_arm.R", "upper_arm.L")}
            line = (sh["upper_arm.L"] - sh["upper_arm.R"]).normalized()
            lean_axis = ((m_hips @ rel["spine"]).to_3x3() @ Vector((1, 0, 0))).normalized()
            undo0 = math.radians(-lean * cfg.get("arms", 0.0) * line.dot(lean_axis))
            # ... e mais um pouco (até STANCE_LIFT graus) para o punho que estava mais baixo voltar à ALTURA que tinha: o ombro
            # desceu com o quadril e a inclinação, e sem isto a arma do golpe baixo (machadada, golpe de cima) entrava na folga
            # do chão, que girava a mão e desviava a ponta até 0,5 m no impacto
            m_chest0 = m_hips0 @ rel["spine"] @ B["spine"] @ rel["chest"] @ B["chest"]
            wrist0 = {a: (m_chest0 @ rel["upper_arm" + a] @ B["upper_arm" + a] @ rel["forearm" + a] @ B["forearm" + a] @ rel["hand" + a]).to_translation()
                      for a in (".R", ".L")}
            low_arm = min(wrist0, key=lambda a: wrist0[a].z)
            arm_rel = (B["upper_arm" + low_arm] @ rel["forearm" + low_arm] @ B["forearm" + low_arm] @ rel["hand" + low_arm]).to_translation()
            frame_l = m_chest @ rel["upper_arm" + low_arm]
            off = frame_l.to_3x3() @ arm_rel                         # ombro -> punho, antes do giro dos braços

            def wrist_z(extra):
                return (sh["upper_arm" + low_arm] + Matrix.Rotation(undo0 + extra, 3, line) @ off).z

            lift, lim = 0.0, math.radians(STANCE_LIFT)
            if wrist_z(0.0) < wrist0[low_arm].z - 1e-4:
                sgn = 1.0 if wrist_z(0.02) > wrist_z(-0.02) else -1.0
                lo_a, hi_a = 0.0, lim
                for _i in range(18):                                 # bisseção: a altura sobe com o giro neste trecho
                    mid = (lo_a + hi_a) * 0.5
                    if wrist_z(sgn * mid) < wrist0[low_arm].z:
                        lo_a = mid
                    else:
                        hi_a = mid
                lift = sgn * hi_a if wrist_z(sgn * lim) >= wrist_z(0.0) else 0.0
            undo = Matrix.Rotation(undo0 + lift, 3, line)
            for a in ("upper_arm.R", "upper_arm.L"):
                frame = (m_chest @ rel[a]).to_3x3()
                new[a] = (frame.inverted() @ undo @ frame @ B[a].to_3x3()).to_4x4()
            side_axis = body @ Vector((1, 0, 0))                    # esquerda do boneco, com o giro do root
            for thigh, shin, foot, sx in legs:
                m_th0 = m_hips0 @ rel[thigh] @ B[thigh]
                m_sh0 = m_th0 @ rel[shin] @ B[shin]
                m_ft0 = m_sh0 @ rel[foot] @ B[foot]
                tgt = m_ft0.to_translation() + side_axis * (sx * cfg["wide"] * w)
                e_th = B[thigh].to_euler("XYZ")
                e_sh = B[shin].to_euler("XYZ")
                base_th = m_hips @ rel[thigh]

                def leg(v):
                    b_th = Euler((e_th.x + v[0], e_th.y, e_th.z + v[1]), "XYZ").to_matrix().to_4x4()
                    b_sh = Euler((e_sh.x + v[2], e_sh.y, e_sh.z), "XYZ").to_matrix().to_4x4()
                    m_sh = base_th @ b_th @ rel[shin] @ b_sh
                    return b_th, b_sh, m_sh

                def cost(v):
                    m_sh = leg(v)[2]
                    a = (m_sh @ rel[foot]).to_translation()
                    over = min(0.0, e_sh.x + v[2])                  # joelho não dobra ao contrário
                    e = a - tgt
                    lat = e.dot(side_axis)                          # perna que não alcança cede na ABERTURA (25x mais barata),
                    e = e - side_axis * lat                         # não levanta nem escorrega o pé para a frente
                    return 25.0 * e.length_squared + lat * lat + over * over + 1e-5 * (v[0] * v[0] + v[1] * v[1] + v[2] * v[2])

                v = [0.0, 0.0, 0.0]
                c = cost(v)
                step = math.radians(8.0)
                while step > math.radians(0.02):
                    better = False
                    for i in range(3):
                        for sgn in (-1.0, 1.0):
                            u = list(v)
                            u[i] += sgn * step
                            cu = cost(u)
                            if cu < c - 1e-12:
                                v, c, better = u, cu, True
                    if not better:
                        step *= 0.5
                b_th, b_sh, m_sh = leg(v)
                e = (m_sh @ rel[foot]).to_translation() - tgt
                worst = max(worst, (e - side_axis * e.dot(side_axis)).length)       # resto fora da abertura (pé que saiu do lugar)
                b_ft = (m_sh @ rel[foot]).to_3x3().inverted() @ m_ft0.to_3x3()        # o pé guarda a orientação que tinha
                new[thigh], new[shin], new[foot] = b_th, b_sh, b_ft.to_4x4()
            hp = rig.pose.bones["hips"]
            hp.location = loc
            hp.keyframe_insert("location", frame=f)
            for b, m in new.items():
                pb = rig.pose.bones[b]
                e = m.to_euler("XYZ", prev[b]) if b in prev else m.to_euler("XYZ")
                prev[b] = e
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = e
                pb.keyframe_insert("rotation_euler", frame=f)
        out[name] = worst
        STANCE_LOG[(class_id, name)] = worst
    ad.action = None
    sc.frame_set(frame0)
    _reset_pose(rig)
    return out


def shield_clip(style, clip):
    """Clipe que o escudo de estilo `style` toca no lugar de `clip` (as medidas de montagem conferem nesse)."""
    import shield_kit
    return TALL_SHIELD_CLIPS.get(clip, clip) if style in shield_kit.TALL else clip


def animate_v3(rig):
    """Chama depois de animate(rig, 'all') e animate_combat(rig): substitui/adiciona clipes."""
    R = READY
    _cycle(rig, "idle", 48, _idle_pose, step=3)
    _cycle(rig, "run", 16, _run_pose, step=1)
    _cycle(rig, "block", 32, _block_pose, step=4)
    _cycle(rig, "block_shield", 32, _shield_guard_pose, step=4)
    # tiro de mosquete: mira no ombro (braços à frente, cabeça encostada), coice para trás e volta
    aim = {"spine": (4, 0, 0), "head": (-2, -10, 0), "upper_arm.R": (-80, 10, 0), "forearm.R": (-20, 0, 0), "hand.R": (0, 0, 0),
           "upper_arm.L": (-75, -35, 0), "forearm.L": (-30, 0, 0), "thigh.R": (-12, 0, 0), "shin.R": (16, 0, 0), "thigh.L": (10, 0, 0), "shin.L": (12, 0, 0)}
    # coice (revisão 2026-11): o cano sobe, ombros e cabeça vão para trás, o pé de trás segura o tranco; antes era um tremor de 8°
    kick = dict(aim, **{"spine": (-14, 4, 0), "chest": (-4, 0, 0), "head": (-12, -10, 0), "upper_arm.R": (-108, 14, 0), "upper_arm.L": (-102, -35, 0),
                        "thigh.R": (-6, 0, 0), "thigh.L": (16, 0, 0), "shin.L": (18, 0, 0)})
    _pose_action(rig, "atk_rifle", [(1, R, None), (3, _blend(R, aim, 0.75), (0, 0.0, 0.0)), (5, aim, (0, -0.01, 0.01)), (6, kick, (0, 0.02, -0.07)),
                                    (8, _blend(kick, aim, 0.6), (0, 0.0, -0.04)), (10, aim, (0, -0.01, -0.01)), (13, R, None)], 13)
    # --- pulo: impulso (pernas estendem, braços sobem) -> encolhe no alto ---
    # braços sobem PRA FORA (Z abre), não na frente do rosto; no alto, encolhe as pernas
    push = {"spine": (-8, 0, 0), "head": (-16, 0, 0), "thigh.R": (-6, 0, 0), "shin.R": (4, 0, 0), "thigh.L": (8, 0, 0),
            "shin.L": (4, 0, 0), "foot.R": (34, 0, 0), "foot.L": (34, 0, 0),
            **ARM_V}
    tuck = {"spine": (20, 0, 0), "head": (-10, 0, 0), "thigh.R": (-80, 0, 0), "shin.R": (108, 0, 0), "thigh.L": (-50, 0, 0),
            "shin.L": (96, 0, 0), "foot.R": (-14, 0, 0), "foot.L": (-14, 0, 0),
            **ARM_SIDE}
    _pose_action(rig, "jump", [(1, _blend(R, push, 0.6), (0, -0.04, 0)), (3, push, (0, 0.02, 0)), (8, tuck, (0, 0.06, 0)),
                               (12, tuck, (0, 0.06, 0))], 12)
    # --- queda (loop): pernas se esticam pro pouso, braços abertos balançando ---
    fall_a = {"spine": (6, 0, 0), "head": (6, 0, 0), "thigh.R": (-34, 0, 0), "shin.R": (40, 0, 0), "thigh.L": (-12, 0, 0),
              "shin.L": (28, 0, 0), **ARM_SIDE}
    fall_b = dict(fall_a, **_blend(ARM_SIDE, ARM_V, 0.35), **{"thigh.R": (-28, 0, 0), "thigh.L": (-18, 0, 0)})
    _pose_action(rig, "fall", [(1, fall_a, None), (7, fall_b, None), (13, fall_a, None)], 13)
    # --- pouso: amortece (agacha) e volta à guarda ---
    crouch = {"spine": (26, 0, 0), "head": (-14, 0, 0), "thigh.R": (-56, 0, 0), "shin.R": (82, 0, 0), "foot.R": (-24, 0, 0),
              "thigh.L": (-38, 0, 0), "shin.L": (70, 0, 0), "foot.L": (-26, 0, 0),
              **ARM_FRONT}
    _pose_action(rig, "land", [(1, crouch, (0, -0.16, 0.02)), (3, crouch, (0, -0.18, 0.02)), (6, _blend(crouch, R, 0.7), (0, -0.05, 0)),
                               (8, R, None)], 8)
    # --- dash: inclina baixo pra frente, braços pra trás (ninja), pernas em tesoura ---
    dash = {"spine": (34, 0, 0), "chest": (8, 0, 0), "head": (-24, 0, 0), "thigh.R": (-50, 0, 0), "shin.R": (60, 0, 0),
            "thigh.L": (40, 0, 0), "shin.L": (50, 0, 0), "upper_arm.R": (60, 0, 0), "forearm.R": (-20, 0, 0),
            "upper_arm.L": (60, 0, 0), "forearm.L": (-20, 0, 0)}
    # meio do dash: as pernas trocam a tesoura, braços batem atrás e o corpo sobe/desce (antes ficava parado do 3 ao 7)
    dash_b = dict(dash, **{"spine": (38, 0, 0), "chest": (10, 0, 0), "thigh.R": (34, 0, 0), "shin.R": (58, 0, 0), "thigh.L": (-48, 0, 0),
                           "shin.L": (66, 0, 0), "upper_arm.R": (72, 0, 8), "upper_arm.L": (50, 0, -8)})
    _pose_action(rig, "dash", [(1, _blend(R, dash, 0.5), (0, -0.04, 0.04)), (3, dash, (0, -0.1, 0.1)), (5, dash_b, (0, -0.07, 0.11)),
                               (7, dash, (0, -0.1, 0.1)), (10, _blend(dash, R, 0.6), (0, -0.04, 0.02))], 10)
    # --- reação a golpe: estalo pra trás, recua e se recompõe com pequeno balanço ---
    hit = {"spine": (-24, 10, 0), "chest": (-6, 0, 0), "head": (-30, -8, 12), "upper_arm.R": (10, 0, 38), "forearm.R": (-62, 0, 0),
           "upper_arm.L": (12, 0, -36), "forearm.L": (-62, 0, 0), "thigh.R": (14, 0, 0), "shin.R": (20, 0, 0), "thigh.L": (-10, 0, 0)}
    _pose_action(rig, "hit", [(1, R, None), (2, _blend(R, hit, 0.8), (0, 0, -0.06)), (3, hit, (0, -0.02, -0.1)),
                              (6, _blend(hit, R, 0.55), (0, -0.01, -0.05)), (8, _blend(R, hit, -0.12), None), (11, R, None)], 11)
    # --- morte: cambaleia, os joelhos cedem, cai de costas e assenta ---
    stagger = dict(hit, **{"spine": (-14, 18, 0)})
    kneel = {"spine": (18, 10, 0), "head": (20, 0, 8), "thigh.R": (-70, 0, 0), "shin.R": (110, 0, 0), "thigh.L": (-50, 0, 0),
             "shin.L": (95, 0, 0), "upper_arm.R": (20, 0, 0), "forearm.R": (-30, 0, 0), "upper_arm.L": (20, 0, 0), "forearm.L": (-30, 0, 0)}
    # deitado: a cabeça enorme apoia no chão (raiz -76°, não -86°; queixo no peito; quadril sem empurrar para baixo).
    # Antes a cabeça afundava ~0,3 m no chão nos últimos quadros (anim_probe: head_min -0,12 m).
    down = {"root": (-76, 0, 6), "spine": (-6, 0, 0), "head": (10, 20, 25), "thigh.R": (-30, 0, 0), "shin.R": (40, 0, 0),
            "thigh.L": (-10, 0, 0), "shin.L": (14, 0, 0), "upper_arm.R": (-80, 80, 0), "forearm.R": (-10, 0, 0),
            "upper_arm.L": (-70, -85, 0), "forearm.L": (-25, 0, 0)}
    bounce = dict(down, **{"root": (-69, 0, 6), "head": (16, 20, 25), "upper_arm.R": (-95, 70, 0), "upper_arm.L": (-85, -75, 0)})
    _pose_action(rig, "die", [(1, R, None), (4, stagger, (0, 0, -0.08)), (11, kneel, (0, -0.32, 0.04)),
                              (19, down, (0, -0.04, 0.0)), (22, bounce, (0, -0.03, 0.0)), (26, down, (0, -0.04, 0.0)),
                              (30, down, (0, -0.04, 0.0))], 30)
    _settle_attacks(rig)
    _ranged_and_magic(rig)
    _skill_clips(rig)
    _family_clips(rig)


# Poses de braço resolvidas numericamente (busca em grade no rig: mão no alvo, antebraço -15°).
# hand.R: também resolvido (a arma da mão direita continua apontando pra cima/frente em cada pose).
# Chibi: ombro a 0,83 m, topo da cabeça a 1,65 m, braço ~0,3 m -> "braços pro alto" = V ao lado da cabeça.
ARM_V = {"upper_arm.R": (160, -60, -30), "forearm.R": (-15, 0, 0), "hand.R": (-135, -15, -15), "upper_arm.L": (160, 60, 30), "forearm.L": (-15, 0, 0)}
ARM_FRONT = {"upper_arm.R": (-90, 10, -30), "forearm.R": (-15, 0, 0), "hand.R": (-150, 165, -15), "upper_arm.L": (-90, -10, 30), "forearm.L": (-15, 0, 0)}
ARM_SIDE = {"upper_arm.R": (140, -70, -60), "forearm.R": (-15, 0, 0), "hand.R": (90, -150, -60), "upper_arm.L": (140, 70, 60), "forearm.L": (-15, 0, 0)}
ARM_CHEST = {"upper_arm.R": (-80, -30, 30), "forearm.R": (-15, 0, 0), "hand.R": (-60, -180, -60), "upper_arm.L": (-80, 30, -30), "forearm.L": (-15, 0, 0)}


def _ranged_and_magic(rig):
    """Arco (arco na mão ESQUERDA, direita puxa a corda), cajado/varinha e magias, com poses mais legíveis.
    Braço levantado: +Y abre o .R pra fora, -Y abre o .L pra fora (não usar Z para abrir)."""
    R = READY
    # --- arco: de lado pro alvo; mira -> puxa até a bochecha (devagar) -> solta (estalo) -> recuo -> guarda ---
    side = {"spine": (2, 48, 0), "chest": (0, 8, 0), "head": (0, -50, 0),
            "thigh.R": (16, 0, 0), "shin.R": (8, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (16, 0, 0)}
    aim = dict(side, **{"upper_arm.L": (-88, 28, 30), "forearm.L": (0, 0, 0), "hand.L": (90, 30, 0),
                         "upper_arm.R": (-75, 20, 0), "forearm.R": (-70, 0, 0)})
    draw = dict(aim, **{"upper_arm.R": (-95, -95, 0), "forearm.R": (-135, 0, 0), "spine": (-2, 52, 0), "chest": (-4, 10, 0)})
    release = dict(aim, **{"upper_arm.R": (-115, -60, 0), "forearm.R": (-10, 0, 0), "spine": (-6, 56, 0), "head": (-4, -50, 0)})
    recoil = dict(release, **{"upper_arm.L": (-80, 28, 30), "spine": (-2, 50, 0)})
    _pose_action(rig, "atk_bow", [(1, R, None), (3, _blend(R, aim, 0.7), (0, -0.02, 0)), (5, aim, (0, -0.03, 0)),
                                  (7, draw, (0, -0.04, -0.02)), (8, release, (0, -0.02, -0.04)), (10, recoil, (0, -0.02, -0.03)),
                                  (13, _blend(recoil, R, 0.6), None), (16, R, None)], 16)
    # --- cajado/varinha: ergue por trás (antecipação), arremessa a ponta pra frente com o corpo, segura e volta ---
    staff_wind = {"spine": (-12, -30, 0), "chest": (-4, -8, 0), "head": (-10, 20, 0),
                  "upper_arm.R": (-140, 70, 0), "forearm.R": (-55, 0, 0), "hand.R": (90, 90, -45),
                  "upper_arm.L": (-50, -30, 0), "forearm.L": (-50, 0, 0),
                  "thigh.R": (6, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (12, 0, 0)}
    staff_hit = {"spine": (18, 18, 0), "chest": (6, 6, 0), "head": (-6, -14, 0),
                 "upper_arm.R": (-105, 20, 0), "forearm.R": (-5, 0, 0), "hand.R": (90, 60, -45),
                 "upper_arm.L": (-75, -20, 0), "forearm.L": (-10, 0, 0),
                 "thigh.R": (-34, 0, 0), "shin.R": (30, 0, 0), "thigh.L": (18, 0, 0), "shin.L": (12, 0, 0)}
    _pose_action(rig, "atk_staff", [(1, R, None), (3, _blend(R, staff_wind, 0.6), (0, 0.01, -0.02)), (5, staff_wind, (0, 0.02, -0.04)),
                                    (7, staff_hit, (0, -0.03, 0.08)), (10, staff_hit, (0, -0.03, 0.07)),
                                    (13, _blend(staff_hit, R, 0.6), (0, -0.01, 0.03)), (16, R, None)], 16)
    # --- magia em área: junta energia no peito, ergue os braços abertos e empurra as duas mãos pra frente ---
    gather = dict(ARM_CHEST, **{"spine": (10, 0, 0), "head": (4, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (14, 0, 0),
                                "thigh.L": (-10, 0, 0), "shin.L": (14, 0, 0)})
    cast_up = dict(ARM_V, **{"spine": (-16, 0, 0), "chest": (-6, 0, 0), "head": (-14, 0, 0)})
    cast_push = dict(ARM_FRONT, **{"spine": (18, 0, 0), "chest": (6, 0, 0), "head": (2, 0, 0), "thigh.R": (-26, 0, 0),
                                   "shin.R": (22, 0, 0), "thigh.L": (14, 0, 0)})
    _pose_action(rig, "cast", [(1, R, None), (3, gather, (0, -0.03, 0)), (6, cast_up, (0, 0.04, 0)), (8, cast_up, (0, 0.05, 0)),
                               (10, cast_push, (0, -0.03, 0.06)), (14, cast_push, (0, -0.03, 0.05)),
                               (17, _blend(cast_push, R, 0.6), None), (20, R, None)], 20)
    # --- buff/cura: recolhe, abre os braços pro alto (cabeça erguida) e desce devagar ---
    buff_up = dict(ARM_V, **{"spine": (-18, 0, 0), "chest": (-8, 0, 0), "head": (-22, 0, 0)})
    _pose_action(rig, "cast_buff", [(1, R, None), (3, gather, (0, -0.03, 0)), (8, buff_up, (0, 0.06, 0)), (12, buff_up, (0, 0.07, 0)),
                                    (15, _blend(buff_up, R, 0.5), (0, 0.02, 0)), (18, R, None)], 18)
    # --- idles por arma: arco baixo na mão esquerda; cajado em pé ao lado do corpo ---
    def idle_bow(ph):
        p, h = _idle_pose(ph)
        s = math.sin(ph)
        p.update({"upper_arm.L": (-8 + 2 * s, -8, 0), "forearm.L": (-28, 0, 0), "hand.L": (20, 0, 0),
                  "upper_arm.R": (-6 + 2 * math.sin(ph + 0.8), 8, 0), "forearm.R": (-22, 0, 0), "hand.R": (0, 0, 0),
                  "spine": (3 + 1.5 * s, 0, 0)})
        return p, h
    _cycle(rig, "idle_bow", 48, idle_bow, step=3)

    def idle_staff(ph):
        p, h = _idle_pose(ph)
        s = math.sin(ph)
        p.update({"upper_arm.R": (-22 + 2 * s, 18, 0), "forearm.R": (-62, 0, 0), "hand.R": (75, 0, -10),
                  "upper_arm.L": (-10, -6, 0), "forearm.L": (-30 - 3 * s, 0, 0), "spine": (3 + 1.5 * s, 0, 0)})
        return p, h
    _cycle(rig, "idle_staff", 48, idle_staff, step=3)


# mais poses resolvidas (mão no alvo + arma alinhada; .L = espelho)
ARM_LOW_FRONT_R = {"upper_arm.R": (-70, -30, 60), "forearm.R": (-15, 0, 0), "hand.R": (150, 165, 0)}
ARM_BACK_HIGH_R = {"upper_arm.R": (90, -50, 75), "forearm.R": (-15, 0, 0), "hand.R": (150, -165, 30)}
ARM_SIDE_LOW_R = {"upper_arm.R": (-20, 80, 15), "forearm.R": (-15, 0, 0), "hand.R": (-75, 165, 45)}
# frame (1-based) do impacto dos clipes de skill
IMPACT.update({"cast_ground": 10, "cast_channel": 14, "cast_target": 8, "atk_leap": 12, "atk_charge": 5, "atk_throw": 7,
               "atk_shoot_multi": 8, "summon": 11, "atk_pistol": 6, "atk_slash_shot": 9})


def _both(right):
    """Pose .R + o espelho .L (os dois braços fazem o mesmo)."""
    out = dict(right)
    out.update(_mirror(right))
    return out


def _skill_clips(rig):
    """Clipes pela FORMA da skill (EntityView._action_clip): chão, canalizar, alvo, salto, investida, arremesso, leque, invocar."""
    R = READY
    legs_wide = {"thigh.R": (-14, 0, 0), "shin.R": (16, 0, 0), "thigh.L": (12, 0, 0), "shin.L": (12, 0, 0)}
    # --- magia no chão: ergue os braços em V e crava as duas mãos pra baixo/frente ---
    up = dict(ARM_V, **{"spine": (-14, 0, 0), "chest": (-6, 0, 0), "head": (-16, 0, 0)}, **legs_wide)
    down = dict(_both(ARM_LOW_FRONT_R), **{"spine": (30, 0, 0), "chest": (8, 0, 0), "head": (14, 0, 0),
                                           "thigh.R": (-36, 0, 0), "shin.R": (40, 0, 0), "thigh.L": (18, 0, 0), "shin.L": (20, 0, 0)})
    _pose_action(rig, "cast_ground", [(1, R, None), (5, up, (0, 0.05, 0)), (8, up, (0, 0.06, 0)), (10, down, (0, -0.1, 0.05)),
                                      (14, down, (0, -0.1, 0.05)), (18, _blend(down, R, 0.6), None), (22, R, None)], 22)
    # --- canalizar: mãos no peito juntando energia (tremendo), abre e empurra ---
    gather = dict(ARM_CHEST, **{"spine": (8, 0, 0), "head": (6, 0, 0)}, **legs_wide)
    shake = dict(gather, **{"spine": (10, 3, 0), "chest": (2, -3, 0)})
    push = dict(ARM_FRONT, **{"spine": (16, 0, 0), "chest": (6, 0, 0), "head": (2, 0, 0), "thigh.R": (-28, 0, 0), "shin.R": (24, 0, 0), "thigh.L": (14, 0, 0)})
    # revisão 2026-11-23 (pacote C9): as mãos tremiam 3° no peito, escondidas pela cabeça (de cima e de lado não lia).
    # Agora o corpo pulsa duas vezes: encolhe baixo com as mãos no peito e abre os braços para os lados subindo e torcendo
    # (a silhueta alarga, dá para ver de cima), e só então empurra. Impacto (14) e duração (24) iguais.
    sink = {"thigh.R": (-34, 0, 0), "shin.R": (46, 0, 0), "thigh.L": (-22, 0, 0), "shin.L": (40, 0, 0)}
    gather = dict(ARM_CHEST, **{"spine": (16, -6, 0), "chest": (4, -2, 0), "head": (10, 4, 0)}, **sink)
    swell_a = dict(_both(ARM_SIDE_LOW_R), **{"spine": (0, 12, 0), "chest": (-6, 4, 0), "head": (-10, -8, 0)}, **legs_wide)
    gather_b = dict(_blend(ARM_CHEST, ARM_FRONT, 0.3), **{"spine": (18, 6, 0), "chest": (4, 2, 0), "head": (10, -4, 0)}, **sink)
    swell_b = dict(_both(ARM_SIDE_LOW_R), **{"spine": (-2, -12, 0), "chest": (-6, -4, 0), "head": (-10, 8, 0)}, **legs_wide)
    push_b = dict(push, **{"spine": (20, 0, 0), "chest": (8, 0, 0), "thigh.R": (-32, 0, 0), "shin.R": (28, 0, 0)})
    _pose_action(rig, "cast_channel", [(1, R, None), (4, gather, (0, -0.09, 0)), (7, swell_a, (0, -0.01, 0)), (10, gather_b, (0, -0.1, -0.02)),
                                       (12, swell_b, (0, 0.0, -0.02)), (14, push, (0, -0.02, 0.06)), (16, push_b, (0, -0.04, 0.08)),
                                       (19, push, (0, -0.02, 0.05)), (24, R, None)], 24)
    # --- no alvo: estende o braço da arma pro alvo, o outro pra trás ---
    point = dict(R, **{"upper_arm.R": ARM_FRONT["upper_arm.R"], "forearm.R": (-5, 0, 0), "hand.R": ARM_FRONT["hand.R"],
                       "upper_arm.L": (30, 0, -20), "forearm.L": (-30, 0, 0), "spine": (6, 22, 0), "chest": (2, 8, 0), "head": (0, -18, 0),
                       "thigh.R": (-26, 0, 0), "shin.R": (22, 0, 0), "thigh.L": (16, 0, 0)})
    wind = dict(point, **{"upper_arm.R": ARM_BACK_HIGH_R["upper_arm.R"], "hand.R": ARM_BACK_HIGH_R["hand.R"], "spine": (-4, -20, 0)})
    _pose_action(rig, "cast_target", [(1, R, None), (5, wind, None), (8, point, (0, -0.02, 0.05)), (12, point, (0, -0.02, 0.04)),
                                      (18, R, None)], 18)
    # --- salto e esmagar: agacha, sobe com a arma no alto, cai cravando ---
    crouch = dict(R, **{"spine": (24, 0, 0), "thigh.R": (-60, 0, 0), "shin.R": (90, 0, 0), "thigh.L": (-50, 0, 0), "shin.L": (84, 0, 0),
                        "upper_arm.R": (-30, 20, 0), "forearm.R": (-60, 0, 0), "upper_arm.L": (-20, -10, 0)})
    air = dict(_both({"upper_arm.R": (160, -60, -30), "forearm.R": (-15, 0, 0), "hand.R": (-135, -15, -15)}),
               **{"spine": (-18, 0, 0), "head": (-12, 0, 0), "thigh.R": (-40, 0, 0), "shin.R": (70, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (50, 0, 0)})
    slam = dict(_both(ARM_LOW_FRONT_R), **{"spine": (40, 0, 0), "chest": (10, 0, 0), "head": (16, 0, 0),
                                           "thigh.R": (-60, 0, 0), "shin.R": (80, 0, 0), "thigh.L": (-30, 0, 0), "shin.L": (60, 0, 0)})
    _pose_action(rig, "atk_leap", [(1, R, None), (4, crouch, (0, -0.14, 0)), (7, air, (0, 0.45, 0.2)), (10, air, (0, 0.38, 0.35)),
                                   (12, slam, (0, -0.16, 0.4)), (16, slam, (0, -0.16, 0.4)), (22, R, None)], 22)
    # --- investida: abaixa e avança com o ombro/arma à frente ---
    lean = dict(R, **{"spine": (36, -10, 0), "chest": (8, 0, 0), "head": (-26, 8, 0),
                      "upper_arm.R": ARM_FRONT["upper_arm.R"], "forearm.R": (-10, 0, 0), "hand.R": ARM_FRONT["hand.R"],
                      "upper_arm.L": (-40, -30, 0), "forearm.L": (-70, 0, 0),
                      "thigh.R": (-56, 0, 0), "shin.R": (50, 0, 0), "thigh.L": (42, 0, 0), "shin.L": (46, 0, 0)})
    # revisão 2026-11-23 (pacote C9): a pose `lean` ficava parada do quadro 3 ao 10 (só o quadril andava 4 cm). Agora é uma
    # passada de carga: recolhe a arma com o joelho da frente alto (3), bate com o ombro e o braço esticado (5 = impacto,
    # igual), o corpo passa do ponto e afunda com o braço solto atrasado atrás (7), as pernas trocam e o corpo sobe (10) e
    # só então desarma. O tronco torce de um lado para o outro e a cabeça acompanha atrasada.
    coil = dict(lean, **{"spine": (36, -24, 0), "chest": (8, -8, 0), "head": (-26, 20, 0),
                         "forearm.R": (-46, 0, 0),      # só o cotovelo recolhe: a mão fica na pose resolvida (arma longa não vira no chão)
                         "upper_arm.L": (-58, -30, 0), "forearm.L": (-82, 0, 0),
                         "thigh.R": (-40, 0, 0), "shin.R": (62, 0, 0), "thigh.L": (30, 0, 0), "shin.L": (32, 0, 0)})
    ram = dict(lean, **{"spine": (36, 12, 0), "chest": (8, 8, 0), "head": (-26, -12, 0), "forearm.R": (-4, 0, 0),
                        "upper_arm.L": (14, 0, -24), "forearm.L": (-50, 0, 0),
                        "thigh.R": (-60, 0, 0), "shin.R": (42, 0, 0), "thigh.L": (48, 0, 0), "shin.L": (34, 0, 0)})
    carry = dict(ram, **{"spine": (36, 22, 0), "chest": (8, 10, 0), "head": (-18, -20, 0), "forearm.R": (-9, 0, 0),
                         "upper_arm.L": (28, 0, -30), "forearm.L": (-36, 0, 0),
                         "thigh.R": (-34, 0, 0), "shin.R": (56, 0, 0), "thigh.L": (22, 0, 0), "shin.L": (62, 0, 0)})
    stride = dict(lean, **{"spine": (36, -10, 0), "chest": (8, -4, 0), "head": (-26, 8, 0), "forearm.R": (-18, 0, 0),
                           "upper_arm.L": (-46, -30, 0), "forearm.L": (-76, 0, 0),
                           "thigh.R": (36, 0, 0), "shin.R": (42, 0, 0), "thigh.L": (-52, 0, 0), "shin.L": (62, 0, 0)})
    _pose_action(rig, "atk_charge", [(1, _blend(R, lean, 0.4), (0, -0.04, 0)), (3, coil, (0, -0.11, 0.08)), (5, ram, (0, -0.08, 0.19)),
                                     (7, carry, (0, -0.11, 0.21)), (10, stride, (0, -0.05, 0.15)), (14, _blend(stride, R, 0.6), (0, -0.03, 0.05)),
                                     (18, R, None)], 18)
    # --- arremesso: arma pra trás no alto e lança pra frente com o corpo ---
    cock = dict(R, **ARM_BACK_HIGH_R, **{"spine": (-6, -30, 0), "chest": (-4, -8, 0), "head": (0, 22, 0),
                                       "upper_arm.L": ARM_FRONT["upper_arm.L"], "forearm.L": (-20, 0, 0),
                                       "thigh.R": (10, 0, 0), "thigh.L": (-24, 0, 0), "shin.L": (20, 0, 0)})
    throw = dict(R, **ARM_LOW_FRONT_R, **{"spine": (22, 26, 0), "chest": (8, 8, 0), "head": (6, -16, 0),
                                       "upper_arm.L": (20, 0, -25), "forearm.L": (-30, 0, 0),
                                       "thigh.R": (-30, 0, 0), "shin.R": (26, 0, 0), "thigh.L": (18, 0, 0)})
    _pose_action(rig, "atk_throw", [(1, R, None), (4, cock, (0, 0, -0.04)), (6, _blend(cock, throw, 0.5), (0, -0.02, 0.03)),
                                    (7, throw, (0, -0.03, 0.08)), (11, throw, (0, -0.03, 0.07)), (16, R, None)], 16)
    # --- arco em leque: mira, puxa e varre o corpo soltando ---
    side = {"spine": (2, 48, 0), "chest": (0, 8, 0), "head": (0, -50, 0), "thigh.R": (16, 0, 0), "shin.R": (8, 0, 0),
            "thigh.L": (-18, 0, 0), "shin.L": (16, 0, 0)}
    aim = dict(side, **{"upper_arm.L": (-88, 28, 30), "forearm.L": (0, 0, 0), "hand.L": (90, 30, 0), "upper_arm.R": (-75, 20, 0), "forearm.R": (-70, 0, 0)})
    draw = dict(aim, **{"upper_arm.R": (-95, -95, 0), "forearm.R": (-135, 0, 0), "spine": (-2, 58, 0)})
    rel_a = dict(aim, **{"upper_arm.R": (-115, -60, 0), "forearm.R": (-10, 0, 0), "spine": (-4, 62, 0)})
    rel_b = dict(rel_a, **{"spine": (-4, 30, 0), "head": (0, -26, 0)})
    _pose_action(rig, "atk_shoot_multi", [(1, R, None), (4, aim, None), (7, draw, (0, -0.03, 0)), (8, rel_a, (0, -0.02, -0.03)),
                                          (11, rel_b, (0, -0.02, -0.03)), (14, _blend(rel_b, R, 0.5), None), (18, R, None)], 18)
    # --- invocar: ergue a arma/braços, segura e abre os braços pra baixo (o chamado sai do chão) ---
    raise_ = dict(ARM_V, **{"spine": (-18, 0, 0), "chest": (-8, 0, 0), "head": (-24, 0, 0)}, **legs_wide)
    open_ = dict(_both(ARM_SIDE_LOW_R), **{"spine": (10, 0, 0), "head": (8, 0, 0), "thigh.R": (-20, 0, 0), "shin.R": (22, 0, 0), "thigh.L": (14, 0, 0)})
    _pose_action(rig, "summon", [(1, R, None), (6, raise_, (0, 0.06, 0)), (9, raise_, (0, 0.07, 0)), (11, open_, (0, -0.06, 0)),
                                 (16, open_, (0, -0.06, 0)), (22, R, None)], 22)
    # --- pistola (Corsário): ombro esquerdo à frente, braço esquerdo esticado no alvo, coice para cima; sabre baixo atrás ---
    # ângulos medidos no rig (braço esquerdo para -Y, cano da pistola_parts alinhado com ele, cão para cima)
    pistol_aim = dict(R, **{"upper_arm.L": (-110, -35, 45), "forearm.L": (-6, 0, 0), "hand.L": (45, 45, -15),
                            "upper_arm.R": (30, 0, 20), "forearm.R": (-30, 0, 0), "spine": (4, -24, 0), "chest": (2, -10, 0), "head": (0, 20, 0),
                            "thigh.L": (-26, 0, 0), "shin.L": (22, 0, 0), "thigh.R": (16, 0, 0), "shin.R": (10, 0, 0)})
    pistol_kick = dict(pistol_aim, **{"upper_arm.L": (-113, -35, 45), "forearm.L": (-10, 0, 0), "hand.L": (42, 45, -15),
                                      "spine": (0, -22, 0), "chest": (-2, -9, 0), "head": (-4, 19, 0)})
    _pose_action(rig, "atk_pistol", [(1, R, None), (3, _blend(R, pistol_aim, 0.8), None), (5, pistol_aim, (0, -0.02, 0.02)),
                                     (6, pistol_kick, (0, -0.01, -0.04)), (9, pistol_kick, (0, -0.01, -0.03)),
                                     (12, _blend(pistol_kick, R, 0.5), None), (16, R, None)], 16)
    # --- corte e tiro: sabre de cima pra baixo e, no embalo, a pistola encostada no alvo ---
    sab_up = dict(R, **ARM_BACK_HIGH_R, **{"spine": (-4, 18, 0), "chest": (-2, 6, 0), "head": (0, -14, 0),
                                         "upper_arm.L": (-20, 0, -20), "forearm.L": (-50, 0, 0)})
    sab_down = dict(R, **ARM_LOW_FRONT_R, **{"spine": (16, -6, 0), "chest": (6, -4, 0), "head": (6, 4, 0),
                                           "upper_arm.L": (-40, 0, -10), "forearm.L": (-60, 0, 0),
                                           "thigh.R": (-30, 0, 0), "shin.R": (26, 0, 0), "thigh.L": (14, 0, 0)})
    close = dict(pistol_aim, **{"upper_arm.L": (-95, -35, 45), "forearm.L": (-20, 0, 0), "upper_arm.R": ARM_LOW_FRONT_R["upper_arm.R"],
                                "forearm.R": (-25, 0, 0), "hand.R": ARM_LOW_FRONT_R["hand.R"], "spine": (10, -26, 0)})
    close_kick = dict(close, **{"upper_arm.L": (-100, -35, 45), "forearm.L": (-26, 0, 0), "hand.L": (33, 45, -15), "spine": (2, -22, 0), "head": (-4, 18, 0)})
    _pose_action(rig, "atk_slash_shot", [(1, R, None), (3, sab_up, (0, 0.01, -0.02)), (5, sab_down, (0, -0.06, 0.08)),
                                         (7, close, (0, -0.04, 0.1)), (9, close_kick, (0, -0.03, 0.06)), (12, close_kick, (0, -0.03, 0.05)),
                                         (18, R, None)], 18)


IMPACT.update({"atk_sweep": 8, "atk_finisher": 10, "atk_flurry": 5, "atk_claw": 6, "shout": 7, "cast_fire": 8, "cast_ice": 8, "cast_bolt": 7,
               "cast_holy": 8, "cast_shadow": 8, "cast_nature": 9, "buff_power": 7, "buff_guard": 6, "buff_focus": 8})


def _arms(right, left):
    """Junta o braço direito de uma pose com o esquerdo de outra."""
    out = {k: v for k, v in right.items() if k.endswith(".R") and k.split(".")[0] in ("upper_arm", "forearm", "hand")}
    out.update({k: v for k, v in left.items() if k.endswith(".L") and k.split(".")[0] in ("upper_arm", "forearm", "hand")})
    return out


def _family_clips(rig):
    """Clipes por FAMÍLIA de skill (EntityView._action_clip): cada elemento e cada tipo de buff tem o próprio gesto."""
    R = READY
    lunge = {"thigh.R": (-46, 0, 0), "shin.R": (48, 0, 0), "thigh.L": (32, 0, 0), "shin.L": (26, 0, 0)}
    low = {"thigh.R": (-60, 0, 0), "shin.R": (86, 0, 0), "thigh.L": (-48, 0, 0), "shin.L": (80, 0, 0)}
    wide = {"thigh.R": (-18, 0, 0), "shin.R": (20, 0, 0), "thigh.L": (14, 0, 0), "shin.L": (16, 0, 0)}
    front_both = _arms(ARM_FRONT, ARM_FRONT)
    down_both = _both(ARM_LOW_FRONT_R)
    open_both = _both(ARM_SIDE_LOW_R)
    # --- golpe largo: torce todo o corpo pra trás e varre até passar do alvo ---
    wind = dict(_arms(ARM_BACK_HIGH_R, ARM_FRONT), **{"spine": (6, -58, 0), "chest": (0, -22, 0), "head": (0, 44, 0)}, **wide)
    hit = dict(_arms(ARM_FRONT, ARM_SIDE_LOW_R), **{"spine": (16, 52, 0), "chest": (4, 22, 0), "head": (2, -38, 0)}, **lunge)
    follow = dict(hit, **{"spine": (14, 78, 0), "chest": (4, 26, 0), "head": (2, -54, 0)})
    _pose_action(rig, "atk_sweep", [(1, R, None), (5, wind, (0, -0.02, -0.05)), (7, _blend(wind, hit, 0.45), (0, -0.05, 0.02)), (8, hit, (0, -0.08, 0.1)),
                                    (12, follow, (0, -0.08, 0.1)), (17, _blend(follow, R, 0.6), (0, -0.03, 0.04)), (22, R, None)], 22)
    # --- finalizador: agacha, sobe com tudo no alto e crava ---
    gather = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (30, 0, 0), "head": (-12, 0, 0)}, **low)
    top = dict(ARM_V, **{"spine": (-24, 0, 0), "chest": (-10, 0, 0), "head": (-14, 0, 0), "thigh.R": (-30, 0, 0), "shin.R": (54, 0, 0), "thigh.L": (-8, 0, 0), "shin.L": (40, 0, 0)})
    crash = dict(down_both, **{"spine": (46, 0, 0), "chest": (12, 0, 0), "head": (18, 0, 0)}, **low)
    _pose_action(rig, "atk_finisher", [(1, R, None), (5, gather, (0, -0.16, 0)), (8, top, (0, 0.2, 0.05)), (9, top, (0, 0.22, 0.1)), (10, crash, (0, -0.2, 0.18)),
                                       (15, crash, (0, -0.2, 0.18)), (19, _blend(crash, R, 0.55), (0, -0.08, 0.08)), (24, R, None)], 24)
    # --- rajada: três estocadas alternadas com o tronco girando ---
    sa = dict(_arms(ARM_FRONT, ARM_SIDE_LOW_R), **{"spine": (16, 26, 0), "chest": (4, 10, 0), "head": (0, -28, 0)}, **lunge)
    sb = dict(_arms(ARM_SIDE_LOW_R, ARM_FRONT), **{"spine": (16, -26, 0), "chest": (4, -10, 0), "head": (0, 28, 0)}, **dict(lunge, **{"thigh.R": (28, 0, 0), "shin.R": (24, 0, 0), "thigh.L": (-44, 0, 0), "shin.L": (46, 0, 0)}))
    coil = dict(_arms(ARM_BACK_HIGH_R, ARM_CHEST), **{"spine": (4, -18, 0), "head": (0, 14, 0)}, **wide)
    _pose_action(rig, "atk_flurry", [(1, R, None), (3, coil, (0, -0.02, -0.05)), (5, sa, (0, -0.08, 0.1)), (7, coil, (0, -0.04, 0.0)), (9, sb, (0, -0.08, 0.14)),
                                     (11, coil, (0, -0.04, 0.04)), (13, sa, (0, -0.1, 0.18)), (17, _blend(sa, R, 0.6), (0, -0.03, 0.06)), (21, R, None)], 21)
    # --- garras: abre os dois braços no alto e rasga em X ---
    rear = dict(ARM_V, **{"spine": (-16, 0, 0), "chest": (-8, 0, 0), "head": (-6, 0, 0)}, **wide)
    rake = dict(down_both, **{"spine": (34, 0, 0), "chest": (10, 0, 0), "head": (-6, 0, 0)}, **lunge)
    _pose_action(rig, "atk_claw", [(1, R, None), (4, rear, (0, 0.04, -0.04)), (6, rake, (0, -0.1, 0.12)), (10, rake, (0, -0.1, 0.12)), (15, _blend(rake, R, 0.6), (0, -0.04, 0.05)), (19, R, None)], 19)
    # --- grito: encolhe e estufa o peito, cabeça pra trás ---
    crunch = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (32, 0, 0), "chest": (6, 0, 0), "head": (22, 0, 0)}, **low)
    roar = dict(open_both, **{"spine": (-24, 0, 0), "chest": (-14, 0, 0), "head": (-36, 0, 0)}, **wide)
    roar2 = dict(roar, **{"spine": (-24, 4, 0), "chest": (-14, -4, 0)})
    _pose_action(rig, "shout", [(1, R, None), (4, crunch, (0, -0.1, 0)), (7, roar, (0, 0.05, 0)), (10, roar2, (0, 0.05, 0)), (13, roar, (0, 0.05, 0)), (16, _blend(roar, R, 0.5), None), (21, R, None)], 21)
    # --- fogo: puxa a mão pra trás e arremessa com o corpo todo ---
    pull = dict(_arms(ARM_BACK_HIGH_R, ARM_FRONT), **{"spine": (-6, -42, 0), "chest": (-2, -14, 0), "head": (0, 34, 0)}, **wide)
    thrust = dict(_arms(ARM_FRONT, ARM_BACK_HIGH_R), **{"spine": (18, 16, 0), "chest": (6, 6, 0), "head": (0, -16, 0)}, **lunge)
    thrust["upper_arm.L"], thrust["forearm.L"] = (30, 0, -30), (-30, 0, 0)
    _pose_action(rig, "cast_fire", [(1, R, None), (5, pull, (0, -0.03, -0.05)), (7, _blend(pull, thrust, 0.5), (0, -0.05, 0.02)), (8, thrust, (0, -0.08, 0.1)), (12, thrust, (0, -0.07, 0.09)),
                                    (16, _blend(thrust, R, 0.6), (0, -0.03, 0.04)), (21, R, None)], 21)
    # --- gelo: dois braços varrem de um lado ao outro, em leque ---
    ia = dict(front_both, **{"spine": (6, -54, 0), "chest": (0, -18, 0), "head": (0, 40, 0)}, **wide)
    ib = dict(front_both, **{"spine": (12, 50, 0), "chest": (2, 18, 0), "head": (0, -36, 0)}, **lunge)
    _pose_action(rig, "cast_ice", [(1, R, None), (5, ia, (0, -0.02, 0)), (8, ib, (0, -0.06, 0.06)), (12, ib, (0, -0.06, 0.05)), (17, _blend(ib, R, 0.6), None), (21, R, None)], 21)
    # --- raio: aponta pro céu e crava o braço, chamando o raio ---
    call = dict(_arms(ARM_V, ARM_CHEST), **{"spine": (-18, -16, 0), "chest": (-8, 0, 0), "head": (-26, 8, 0)}, **wide)
    strike = dict(_arms(ARM_LOW_FRONT_R, ARM_SIDE_LOW_R), **{"spine": (32, 14, 0), "chest": (10, 0, 0), "head": (6, -8, 0)}, **lunge)
    _pose_action(rig, "cast_bolt", [(1, R, None), (5, call, (0, 0.05, 0)), (7, strike, (0, -0.09, 0.09)), (11, strike, (0, -0.08, 0.08)), (15, _blend(strike, R, 0.6), (0, -0.03, 0.03)), (19, R, None)], 19)
    # --- sagrado: mãos juntas de cabeça baixa, abre pro alto ---
    pray = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (18, 0, 0), "head": (26, 0, 0)}, **low)
    glory = dict(ARM_V, **{"spine": (-20, 0, 0), "chest": (-10, 0, 0), "head": (-28, 0, 0)}, **wide)
    _pose_action(rig, "cast_holy", [(1, R, None), (4, pray, (0, -0.1, 0)), (6, pray, (0, -0.12, 0)), (8, glory, (0, 0.1, 0)), (13, glory, (0, 0.12, 0)), (17, _blend(glory, R, 0.6), (0, 0.03, 0)), (21, R, None)], 21)
    # --- sombra: se fecha sobre si e atira os braços pra fora ---
    hunch = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (34, 0, 0), "chest": (12, 0, 0), "head": (24, 0, 0)}, **low)
    fling = dict(open_both, **{"spine": (-8, 0, 0), "chest": (-6, 0, 0), "head": (-4, 0, 0)}, **lunge)
    # revisão 2026-11-23 (pacote C9): os braços iam só para os lados e para baixo (de perfil sumiam atrás do corpo). Agora o
    # corpo se fecha torcido, as duas mãos rasgam para a frente e para baixo no impacto (8, igual: lê de lado, com o bote),
    # e no embalo os braços abrem alto para os lados com o tronco arqueado para trás (asas: lê de frente e de cima).
    hunch = dict(hunch, **{"spine": (34, -16, 0), "chest": (12, -6, 0), "head": (24, 12, 0)})
    rip = dict(down_both, **{"spine": (28, 6, 0), "chest": (10, 2, 0), "head": (4, -4, 0)}, **lunge)
    spread = dict(ARM_SIDE, **{"spine": (-14, 0, 0), "chest": (-8, 0, 0), "head": (-12, 0, 0),
                               "thigh.R": (-30, 0, 0), "shin.R": (30, 0, 0), "thigh.L": (22, 0, 0), "shin.L": (20, 0, 0)})
    spread_b = dict(spread, **{"spine": (-8, 6, 0), "chest": (-6, 2, 0), "head": (-8, -4, 0)})
    _pose_action(rig, "cast_shadow", [(1, R, None), (3, _blend(R, hunch, 0.6), (0, -0.08, -0.01)), (5, hunch, (0, -0.16, -0.03)), (8, rip, (0, -0.06, 0.1)),
                                      (11, spread, (0, 0.03, 0.08)), (14, spread_b, (0, -0.01, 0.06)), (17, _blend(spread_b, R, 0.6), (0, -0.01, 0.02)),
                                      (21, R, None)], 21)
    # --- natureza: mãos no chão e puxa a terra pra cima ---
    reach = dict(down_both, **{"spine": (48, 0, 0), "chest": (12, 0, 0), "head": (-10, 0, 0)}, **low)
    lift = dict(front_both, **{"spine": (-10, 0, 0), "chest": (-6, 0, 0), "head": (-14, 0, 0)}, **wide)
    _pose_action(rig, "cast_nature", [(1, R, None), (5, reach, (0, -0.2, 0.04)), (7, reach, (0, -0.21, 0.04)), (9, lift, (0, 0.06, 0)), (13, lift, (0, 0.07, 0)), (18, _blend(lift, R, 0.6), None), (22, R, None)], 22)
    # --- buffs: força (flexiona e explode), guarda (finca os pés), foco (mão no rosto e solta) ---
    flex = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (28, 0, 0), "head": (16, 0, 0)}, **low)
    burst = dict(open_both, **{"spine": (-18, 0, 0), "chest": (-12, 0, 0), "head": (-20, 0, 0)}, **wide)
    _pose_action(rig, "buff_power", [(1, R, None), (4, flex, (0, -0.12, 0)), (7, burst, (0, 0.06, 0)), (12, burst, (0, 0.06, 0)), (16, _blend(burst, R, 0.5), None), (20, R, None)], 20)
    brace = dict(front_both, **{"spine": (16, 0, 0), "chest": (6, 0, 0), "head": (-10, 0, 0)}, **low)
    _pose_action(rig, "buff_guard", [(1, R, None), (3, _blend(R, brace, 0.5), (0, 0.04, 0)), (6, brace, (0, -0.15, 0)), (12, brace, (0, -0.14, 0)), (15, _blend(brace, R, 0.5), None), (19, R, None)], 19)
    breathe = dict(_arms(ARM_CHEST, ARM_CHEST), **{"spine": (14, 0, 0), "head": (10, 0, 0)}, **low)
    loose = dict(_arms(ARM_V, ARM_SIDE_LOW_R), **{"spine": (-12, 14, 0), "chest": (-4, 6, 0), "head": (-12, -8, 0)}, **wide)
    # revisão 2026-11-23 (pacote C9): soltava com um braço ao lado da cabeça e o outro ao lado do corpo (de perfil e de cima
    # não se via braço nenhum). Agora recolhe torcido e baixo e solta (8, igual) destorcendo: a mão livre espalmada à frente
    # (lê de lado e de cima) e a arma erguida (lê de frente), corpo na ponta dos pés; depois assenta com um balanço.
    breathe = dict(breathe, **{"spine": (16, -22, 0), "chest": (2, -8, 0), "head": (10, 18, 0)})
    loose = dict(_arms(ARM_V, ARM_FRONT), **{"spine": (-12, 18, 0), "chest": (-6, 8, 0), "head": (-10, -14, 0), "forearm.L": (-6, 0, 0),
                                             "foot.R": (16, 0, 0), "foot.L": (16, 0, 0)}, **wide)
    loose_b = dict(loose, **{"spine": (-6, 10, 0), "chest": (-2, 4, 0), "head": (-6, -8, 0), "forearm.L": (-22, 0, 0), "foot.R": (0, 0, 0), "foot.L": (0, 0, 0)})
    _pose_action(rig, "buff_focus", [(1, R, None), (3, _blend(R, breathe, 0.6), (0, -0.06, 0)), (5, breathe, (0, -0.12, -0.02)), (8, loose, (0, 0.07, 0.03)),
                                     (10, loose, (0, 0.09, 0.03)), (13, loose_b, (0, 0.02, 0.02)), (16, _blend(loose_b, R, 0.5), (0, -0.02, 0)), (20, R, None)], 20)

def _settle_attacks(rig):
    """Golpes com antecipação (meio caminho pra preparação) e acomodação (meio caminho de volta) — impacto igual."""
    acts = {t.name: t for t in (rig.animation_data.nla_tracks if rig.animation_data else [])}
    for name in ("atk_1h_a", "atk_1h_b", "atk_2h", "atk_dual_a", "atk_dual_b", "atk_dagger", "atk_thrust", "atk_staff", "cast", "cast_buff"):
        tr = acts.get(name)
        if tr is None or not tr.strips:
            continue
        act = tr.strips[0].action
        end = int(act.frame_range[1])
        imp = IMPACT.get(name, 6)
        for fc in _fcurves(act):
            kps = fc.keyframe_points
            if len(kps) < 3:
                continue
            # acomodação: um key entre o último golpe e a volta, com leve passagem do ponto (overshoot)
            f_set = min(end - 1, imp + max(3, (end - imp) * 2 // 3))
            v_end = fc.evaluate(end)
            v_follow = fc.evaluate(imp + 2)
            fc.keyframe_points.insert(f_set, v_end + (v_end - v_follow) * 0.08, options={"FAST"})
            # antecipação: pequena contração antes do preparo
            v0 = fc.evaluate(1)
            v_wind = fc.evaluate(max(2, imp - 3))
            fc.keyframe_points.insert(2, v0 - (v_wind - v0) * 0.12, options={"FAST"})
            fc.update()


def _fcurves(act):
    """fcurves da action (Blender 5: dentro de layers/strips/channelbags)."""
    fcs = list(getattr(act, "fcurves", []) or [])
    if fcs:
        return fcs
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out


# ---------------------------------------------------------------------------
# chão: a ponta da arma (ou a pata de uma forma) não pode atravessar o plano z = 0 num golpe
# ---------------------------------------------------------------------------
GROUND_MARGIN = 0.03            # folga da arma sobre o chão (m)
GROUND_TURN = 100.0             # giro máximo da mão por quadro depois da correção (graus; run_tests._check_hand_twist pede < 112)
GROUND_PITCH = 110.0            # modo "pitch" (pata/cabeça de forma): giro máximo a partir da pose original (graus)
GROUND_PITCH_STEP = 40.0        # ... e quanto esse giro pode mudar de um quadro para o outro (graus por quadro de 24)
GROUND_EASE_END = ("dash",)     # clipes em que a correção da mão sai em rampa nos últimos quadros (ver clear_ground, "Saída da correção")
GROUND_EASE_FRAMES = 4          # ... em quantos quadros
GROUND_EASE_MIN = 20.0          # ... e só quando o último quadro está girado mais que isto (graus) além do menor giro que livra o chão
GROUND_TRACE = {}               # (clipe, osso) -> ([giro da correção por quadro, graus], [folga da pose original por quadro, m]) da última passada
GROUND_SKIP = ("idle", "run", "block", "hit", "die", "attack")     # prefixos de clipe que a folga não toca (laços, tranco, morte, v1)


# Classes cujo kit leva TODAS as armas comuns (fora de CLASS_WEAPONS): na folga do chão só contam as que a classe empunha
# (ClassDef.weapon_types / offhand_types), senão a lança que o Druida nunca usa mandava nos clipes dele.
CLASS_WIELDS = {"druid": (("staff", "mace", "mace2h"), ("mace",)), "elementalist": (("staff",), ()), "necromancer": (("scythe",), ())}


def kit_weapon_pieces(rig, class_id=None):
    """[(osso da mão, [malhas wpn_* presas só nele], "turn")] do kit montado (escudo e alça ficam no antebraço: shield_mount)."""
    out = {}
    wields = CLASS_WIELDS.get(class_id)
    for o in rig.children:
        if o.type != "MESH" or not o.name.startswith("wpn_"):
            continue
        part = o.name.split("_")
        if wields and len(part) > 2 and part[2] not in wields[0 if part[1] == "main" else 1]:
            continue
        groups = [g.name for g in o.vertex_groups if g.name != ARROW_BONE]      # a flecha soldada no arco não conta
        if len(groups) == 1 and groups[0] in QUAT_BONES[:2]:
            out.setdefault(groups[0], []).append(o)
    return [(b, out[b], "turn") for b in QUAT_BONES[:2] if b in out]


def _qangle(a, b):
    """Ângulo pelo caminho curto entre dois quaterniões (q e -q são a mesma rotação), em radianos."""
    return 2.0 * math.acos(min(1.0, abs(a.dot(b))))


def clear_ground(rig, spec, clips, margin=GROUND_MARGIN, sub=4, step=2.0, limit=120.0, sweeps=40, idle_ref=True):
    """Folga do chão para peças rígidas, sem mexer em duração, impacto ou no resto do corpo.
    spec = [(osso, [malhas presas só nele: peso 1 ou parenteadas], modo)], pai antes de filho. Modos:
      "turn"  gira o osso em volta da própria junta pelo menor giro que livra o chão (arma na mão);
      "pitch" idem, mas só no eixo X do rig, para o lado que pede menos (cabeça); "pitch-" prefere levar a ponta para a
              frente (pata dianteira) e "pitch+" para trás (pata traseira): o outro lado só ganha se pedir 20° a menos;
      "lift"  sobe o osso (corpo que afunda).
    A folga de cada peça é min(margin, altura dela no quadro 1 do "idle"): o que já encosta no chão parado (pata, arco
    comprido) continua encostando, só não desce mais. idle_ref=False = folga `margin` cheia (clear_bows: o arco que parado
    encosta no chão não pode ARRASTAR nele num gesto em que o braço vai para trás).
    O glTF sai amostrado por quadro e o Godot interpola entre as amostras: a conta é feita nessas amostras (cinemática
    direta própria, `sub` passos por quadro), porque uma arma comprida atravessava o chão ENTRE dois quadros bons. O osso
    corrigido fica com chave em todo quadro do clipe. Devolve {clipe: {osso: (quadros mexidos, pior resto em m, pior giro
    por quadro em graus)}}."""
    import numpy as np
    ad = rig.animation_data
    tracks = _tracks(rig)
    sc = bpy.context.scene
    bones = rig.data.bones
    frame0 = sc.frame_current

    def zero():
        for pb in rig.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)

    zero()
    ad.action = None
    muted = [(t, t.mute) for t in ad.nla_tracks]
    for t, _m in muted:
        t.mute = True
    bpy.context.view_layer.update()
    inv = np.array(rig.matrix_world.inverted())
    local, owner, chain = {}, {}, {}
    for bone, objs, _mode in spec:               # pontos no espaço do osso, medidos no repouso
        pts, own = [], []
        for i, o in enumerate(objs):
            co = np.empty(len(o.data.vertices) * 3, dtype=np.float64)
            o.data.vertices.foreach_get("co", co)
            mw = inv @ np.array(o.matrix_world)
            pts.append(co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3])
            own.append(np.full(len(o.data.vertices), i))
        p = np.concatenate(pts)
        bi = np.array(bones[bone].matrix_local.inverted())
        local[bone] = p @ bi[:3, :3].T + bi[:3, 3]
        owner[bone] = np.concatenate(own)
        ch, b = [], bones[bone]
        while b:
            ch.insert(0, b.name)
            b = b.parent
        chain[bone] = ch
    need = []
    for ch in chain.values():
        need += [b for b in ch if b not in need]
    rel = {b: (bones[b].parent.matrix_local.inverted() @ bones[b].matrix_local) if bones[b].parent else bones[b].matrix_local.copy() for b in need}
    ref = {}                                     # altura de cada peça parada (quadro 1 do idle; sem idle, o repouso)
    if "idle" in tracks:
        ad.action = tracks["idle"].strips[0].action
        try:
            if ad.action.slots:
                ad.action_slot = ad.action.slots[0]
        except Exception:
            pass
        sc.frame_set(1)
    for bone, _objs, _mode in spec:
        m = np.array(rig.pose.bones[bone].matrix)
        z = local[bone] @ m[2, :3] + m[2, 3]
        ref[bone] = np.array([min(margin, float(z[owner[bone] == i].min())) if idle_ref else margin for i in range(int(owner[bone].max()) + 1)])[owner[bone]]
    report = {}
    for clip in clips:
        if clip not in tracks:
            continue
        act = tracks[clip].strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        end = int(round(act.frame_range[1]))
        Bq = {b: [None] for b in need}           # amostras por quadro (índice = quadro)
        Bl = {b: [None] for b in need}
        for f in range(1, end + 1):
            sc.frame_set(f)
            for b in need:
                mb = rig.pose.bones[b].matrix_basis
                Bq[b].append(mb.to_quaternion())
                Bl[b].append(mb.to_translation())
        L0 = {b: [l.copy() if l else None for l in Bl[b]] for b in need}
        samples = [(f, k / sub) for f in range(1, end) for k in range(sub)] + [(end, 0.0)]

        def basis(b, f, t):
            if t == 0.0:
                return Bq[b][f], Bl[b][f]
            return Bq[b][f].slerp(Bq[b][f + 1], t), Bl[b][f].lerp(Bl[b][f + 1], t)

        def parent_frame(bone, f, t):            # matriz do pai × repouso relativo: onde a base do osso é aplicada
            P = Matrix.Identity(4)
            for c in chain[bone]:
                A = P @ rel[c]
                if c != bone:
                    q, l = basis(c, f, t)
                    P = A @ Matrix.Translation(l) @ q.to_matrix().to_4x4()
            return A

        Q0 = {b: [q.copy() if q else None for q in Bq[b]] for b, _o, _m in spec}
        lifter = next((b for b, _o, m in spec if m == "lift"), None)
        for _round in range(4):                  # osso que não livra só girando (junta baixa demais): o corpo sobe o que falta e refaz
            short = {}
            report.pop(clip, None)
            for b, _o, m in spec:
                if m != "lift":
                    Bq[b] = [q.copy() if q else None for q in Q0[b]]
            for bone, _objs, mode in spec:
                pts = local[bone]
                A = {s: parent_frame(bone, *s) for s in samples}

                def world(s):
                    q, l = basis(bone, *s)
                    return np.array(A[s] @ Matrix.Translation(l) @ q.to_matrix().to_4x4())

                floor = ref[bone]

                def gap(m3, pz):                      # (pior folga, índice do ponto) com a rotação m3 e a junta na altura pz
                    d = pts @ m3[2] + pz - floor
                    i = int(d.argmin())
                    return float(d[i]), i

                def lean(arm):                        # para onde a peça sobe: o lado para o qual já pende; reto para baixo = frente
                    h = Vector((arm.x, arm.y, 0.0))
                    return h if h.length >= 0.15 * arm.length else Vector((0, -1, 0))

                order = [s for s in samples if s[1] == 0.0] + [s for s in samples if s[1] != 0.0]      # quadros primeiro, depois os meios
                touched = set()
                def slew():
                    """Giro da mão por quadro limitado a GROUND_TURN (o teste mede 45° por passo de 60 Hz = 112° por quadro de
                    24): onde a correção entra ou sai de uma vez, o quadro MENOS corrigido cede para o vizinho, e a folga se
                    espalha em rampa pelos quadros antes e depois do trecho corrigido. O 1º e o último quadro não cedem."""
                    q, q0 = Bq[bone], Q0[bone]
                    mag = [0.0] + [_qangle(q[f], q0[f]) for f in range(1, end + 1)]
                    mag[1] = mag[end] = 1e9
                    cap, moved = math.radians(GROUND_TURN), False
                    for _n in range(60):
                        again = False
                        for f in list(range(1, end)) + list(range(end - 1, 0, -1)):
                            a = _qangle(q[f], q[f + 1])
                            if a <= cap + 1e-4:
                                continue
                            v, o = (f + 1, f) if mag[f + 1] <= mag[f] else (f, f + 1)
                            if mag[v] > 1e8:
                                continue
                            q[v] = q[o].slerp(q[v], cap / a)
                            mag[v] = _qangle(q[v], q0[v])
                            touched.add(v)
                            again = moved = True
                        if not again:
                            break
                    return moved

                if mode.startswith("pitch"):
                    # Um ângulo por quadro, sempre para o MESMO lado no clipe inteiro e medido a partir da pose original. A passada
                    # por amostra (abaixo, usada no "turn") somava giro sobre giro nos dois quadros de cada meio-passo: a pata do
                    # lobo dava 150-170° de um quadro para o outro (anim_probe: 69°/passo no pounce) e o clipe acabava virado.
                    def rot(f, ax, a):
                        a3 = A[(f, 0.0)].to_3x3()
                        return (a3.inverted() @ Matrix.Rotation(math.radians(a), 3, ax) @ a3).to_quaternion() @ Q0[bone][f]

                    def g_at(s):
                        m = world(s)
                        return gap(m[:3, :3], m[2, 3])[0]

                    def put(ax, th):
                        for f in range(1, end + 1):
                            Bq[bone][f] = rot(f, ax, th[f]) if th[f] else Q0[bone][f].copy()

                    def solve(ax):
                        th = [0.0] * (end + 2)
                        put(ax, th)
                        for f in range(1, end + 1):   # menor giro que livra cada quadro; sem solução, o que mais levanta
                            if g_at((f, 0.0)) >= -0.004:
                                continue
                            top, a = (-1e9, 0.0), 0.0
                            while a < GROUND_PITCH:
                                a += step
                                Bq[bone][f] = rot(f, ax, a)
                                g = g_at((f, 0.0))
                                if g > top[0]:
                                    top = (g, a)
                                if g >= 0.0:
                                    break
                            th[f] = top[1]
                        for _n in range(40):
                            for _k in range(end):         # rampa: vizinhos a no máximo GROUND_PITCH_STEP um do outro (o menor sobe)
                                again = False
                                for f in range(1, end):
                                    lo, hi = (f, f + 1) if th[f] < th[f + 1] else (f + 1, f)
                                    if th[hi] - th[lo] > GROUND_PITCH_STEP + 1e-6:
                                        th[lo] = th[hi] - GROUND_PITCH_STEP
                                        again = True
                                if not again:
                                    break
                            put(ax, th)
                            bad = False
                            for s in samples:             # meio-passos (e quadros que a rampa encostou): sobe o lado menos girado
                                if g_at(s) >= -0.004:
                                    continue
                                v = min((s[0],) if s[1] == 0.0 else (s[0], s[0] + 1), key=lambda x: th[x])
                                if th[v] < GROUND_PITCH:
                                    th[v] = min(GROUND_PITCH, th[v] + 4.0)
                                    bad = True
                            if not bad:
                                break
                        put(ax, th)
                        worst = min(0.0, min(g_at(s) for s in samples) + 0.004)
                        return th, round(-worst, 2)

                    axes = [Vector((-1 if mode == "pitch-" else 1, 0, 0)), Vector((1 if mode == "pitch-" else -1, 0, 0))]
                    best = None
                    for n, ax in enumerate(axes):
                        th, miss = solve(ax)
                        cand = (miss, max(th) + (20.0 if n and mode != "pitch" else 0.0), n, th, ax)
                        if best is None or cand[:3] < best[:3]:
                            best = cand
                        if not miss and max(th) == 0.0:
                            break
                    put(best[4], best[3])
                    touched.update(f for f in range(1, end + 1) if best[3][f] > 0.0)
                for _ease in range(0 if mode.startswith("pitch") else 10):               # folga -> rampa -> folga...: a rampa pode encostar um quadro vizinho no chão
                    for _sweep in range(sweeps):
                        changed = False
                        for s in order:
                            m = world(s)
                            m3, piv = m[:3, :3], m[:3, 3]
                            g, i = gap(m3, piv[2])
                            if g >= -0.004:
                                continue
                            f, t = s
                            ends = (f,) if t == 0.0 else (f, f + 1)
                            a3 = A[s].to_3x3()
                            if mode == "lift":
                                d = a3.inverted() @ Vector((0, 0, -g))
                                for e in ends:
                                    Bl[bone][e] = Bl[bone][e] + d
                            else:
                                pre = Matrix.Identity(3)
                                if mode == "turn" and t == 0.0 and f > 1:
                                    # o quadro anterior está rente ao chão (já corrigido): a peça fica na direção que tinha lá. Com um
                                    # giro novo por quadro a arma sambava de lado enquanto a mão seguia girando para baixo.
                                    mp = world((f - 1, 0.0))
                                    if -0.004 <= gap(mp[:3, :3], mp[2, 3])[0] < 0.06:
                                        pre = Matrix(mp[:3, :3].tolist()) @ Matrix(m3.tolist()).inverted()
                                        m3 = mp[:3, :3]
                                        g, i = gap(m3, piv[2])
                                axes = [Vector((-1 if mode == "pitch-" else 1, 0, 0)), Vector((1 if mode == "pitch-" else -1, 0, 0))] if mode.startswith("pitch") else [lean(Vector(m3 @ pts[i])).cross(Vector((0, 0, 1)))]
                                best = None                # (livrou, graus, folga, eixo): o menor giro que livra; senão o que mais levanta
                                for n, ax in enumerate(axes if g < 0.0 else ()):
                                    ax = ax.normalized()
                                    top, a, ok = (g, 0.0), 0.0, False
                                    while a < limit:
                                        a += step
                                        g2 = gap(np.array(Matrix.Rotation(math.radians(a), 3, ax)) @ m3, piv[2])[0]
                                        if g2 > top[0]:
                                            top = (g2, a)
                                        if g2 >= 0.0:
                                            ok = True
                                            break
                                    cand = (ok, top[1], top[0], ax, top[1] + (20.0 if n and mode != "pitch" else 0.0))
                                    if best is None or (cand[0], -cand[4] if cand[0] else cand[2]) > (best[0], -best[4] if best[0] else best[2]):
                                        best = cand
                                if (best is None or best[1] <= 0.0) and g < 0.0 and pre == Matrix.Identity(3):
                                    continue
                                rw = (Matrix.Rotation(math.radians(best[1]), 3, best[3]) if best else Matrix.Identity(3)) @ pre
                                d = (a3.inverted() @ rw @ a3).to_quaternion()
                                for e in ends:
                                    Bq[bone][e] = d @ Bq[bone][e]
                            touched.update(ends)
                            changed = True
                        if not changed:
                            break
                    if mode != "turn" or not slew():
                        break
                if touched and mode == "turn":
                    # encurta o caminho: quadro corrigido vai para o meio dos vizinhos enquanto a folga deixar (a correção quadro a
                    # quadro deixava um zigue-zague: a mão girava 10% a mais no atk_flurry, e o teste limita o total do clipe)
                    for _n in range(4):
                        for f in sorted(touched):
                            if f <= 1 or f >= end:
                                continue
                            old = Bq[bone][f]
                            Bq[bone][f] = old.slerp(Bq[bone][f - 1].slerp(Bq[bone][f + 1], 0.5), 0.5)
                            near = [x for x in samples if f - 1 <= x[0] + x[1] <= f + 1]
                            if min(gap(world(x)[:3, :3], world(x)[2, 3])[0] for x in near) < -0.004:
                                Bq[bone][f] = old
                if touched and mode == "turn" and clip in GROUND_EASE_END:
                    # Saída da correção no fim do clipe. A passada acima segura a direção da arma de um quadro para o outro
                    # (`pre`), então a arma fica onde foi posta enquanto a pose original segue no chão: no dash o braço volta
                    # para a frente nos últimos quadros e a arma continuava apontada para trás/para o lado (mão do Berserker a
                    # 152° da pose desenhada no último quadro, 171° do primeiro; a do Paladino a 37° num quadro que nem
                    # precisava de correção, depois de um tranco de 100°). Aqui os últimos GROUND_EASE_FRAMES quadros levam a
                    # arma, em rampa, até a pose original do último quadro com o MENOR giro que livra o chão (zero se ela já
                    # livra). O caminho mais curto entre as duas orientações passa com a ponta por baixo do chão, então a volta
                    # é em dois giros: a PONTA vai de lado (rumo e inclinação, cada um na sua rampa: rasante, por fora do corpo)
                    # e o resto é rolagem em torno do próprio eixo da arma. Onde ainda encostar, o menor giro que levanta
                    # (quadro e meios-passos); se nem assim couber no limite de giro por quadro, a rampa encurta (x0,95...).
                    # Só entra quando sobra giro no último quadro (GROUND_EASE_MIN): kit cuja mão já acaba rente não muda.
                    tip = Vector(pts[int((pts * pts).sum(1).argmax())]).normalized()       # eixo da arma: o vértice mais longe da junta

                    def rig_rot(f, q):                # orientação do osso no espaço do rig com a base q no quadro f
                        return A[(f, 0.0)].to_3x3() @ q.to_matrix()

                    def turn_rig(f, r):               # aplica no quadro f um giro r dado no espaço do rig
                        a3 = A[(f, 0.0)].to_3x3()
                        Bq[bone][f] = (a3.inverted() @ r @ a3).to_quaternion() @ Bq[bone][f]

                    tip_np = np.array(tip)

                    def climb(s, frames):             # sobe a amostra s girando `frames` aos poucos, sempre pelo giro que mais levanta
                        for _k in range(40):          # (lado, frente ou rolagem no eixo da arma: a lâmina do machado também desce)
                            m = world(s)
                            g = gap(m[:3, :3], m[2, 3])[0]
                            if g >= -0.002:
                                return True
                            t_now = Vector(m[:3, :3] @ tip_np)
                            keep = {e: Bq[bone][e] for e in frames}
                            best = None
                            for ax in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), t_now, -t_now):
                                r = Matrix.Rotation(math.radians(3.0), 3, ax)
                                for e in frames:
                                    turn_rig(e, r)
                                m2 = world(s)
                                g2 = gap(m2[:3, :3], m2[2, 3])[0]
                                for e in frames:
                                    Bq[bone][e] = keep[e]
                                if best is None or g2 > best[0]:
                                    best = (g2, r)
                            if best[0] <= g + 1e-5:
                                return False
                            for e in frames:
                                turn_rig(e, best[1])
                        return False

                    def raise_at(s):                  # menor giro que livra a amostra s; False = não deu. Meio-passo: primeiro só o quadro
                        if s[1] == 0.0:               # de ANTES cede (o de depois está mais perto do fim, a pose que se quer), depois os dois
                            return climb(s, (s[0],))
                        return climb(s, (s[0],)) or climb(s, (s[0], s[0] + 1))

                    saved = [q.copy() if q else None for q in Bq[bone]]
                    cap = math.radians(GROUND_TURN)
                    n_ease = min(GROUND_EASE_FRAMES, end - 2)
                    first = end - n_ease + 1
                    Bq[bone][end] = Q0[bone][end].copy()
                    done = raise_at((end, 0.0))
                    goal_q = Bq[bone][end]            # último quadro: pose original + o menor giro que livra
                    Bq[bone][end] = saved[end].copy()
                    if done and _qangle(saved[end], Q0[bone][end]) - _qangle(goal_q, Q0[bone][end]) > math.radians(GROUND_EASE_MIN):
                        # cada quadro da rampa anda uma fração do giro (no rig) que leva a arma de onde ELE a tem até a
                        # orientação final: ponta pelo arco (swing) + rolagem no eixo da arma (twist)
                        r_goal = rig_rot(end, goal_q)
                        t_goal = r_goal @ tip
                        ok = False
                        for scale in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7, 0.6, 0.5, 0.4):
                            Bq[bone] = [q.copy() if q else None for q in saved]
                            for f in range(first, end + 1):
                                w = scale * float(f - first + 1) / n_ease
                                r_cur = rig_rot(f, Bq[bone][f])
                                t_cur = r_cur @ tip
                                # a ponta vai de lado, não pelo arco mais curto (que entre duas direções quase rasantes
                                # e distantes mergulha): rumo e inclinação andam cada um na sua rampa
                                az0, az1 = math.atan2(t_cur.y, t_cur.x), math.atan2(t_goal.y, t_goal.x)
                                daz = (az1 - az0 + math.pi) % (2.0 * math.pi) - math.pi
                                el0, el1 = math.asin(max(-1.0, min(1.0, t_cur.z))), math.asin(max(-1.0, min(1.0, t_goal.z)))
                                az, el = az0 + daz * w, el0 + (el1 - el0) * w
                                t_w = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
                                full = t_cur.rotation_difference(t_goal).to_matrix()
                                twist = (r_goal @ (full @ r_cur).inverted()).to_quaternion()
                                tw_an = twist.angle if twist.angle <= math.pi else twist.angle - 2.0 * math.pi
                                if Vector(twist.axis).dot(t_goal) < 0.0:
                                    tw_an = -tw_an
                                turn_rig(f, Matrix.Rotation(tw_an * w, 3, t_w) @ t_cur.rotation_difference(t_w).to_matrix())
                            good = True
                            for _n in range(12):
                                good = all([raise_at(s) for s in samples if first - 1 <= s[0] + s[1] <= end])
                                if all(gap(world(s)[:3, :3], world(s)[2, 3])[0] >= -0.004 for s in samples if first - 1 <= s[0] + s[1] <= end):
                                    break
                            else:
                                good = False
                            if good and max(_qangle(Bq[bone][f], Bq[bone][f + 1]) for f in range(max(1, first - 2), end)) <= cap + 1e-4:
                                ok = True
                                break
                        print("clear_ground ease", rig.name, clip, bone, "fim: %.0f -> %.0f graus da pose original (menor giro %.0f), rampa x%.2f%s" % (
                            math.degrees(_qangle(saved[end], Q0[bone][end])), math.degrees(_qangle(Bq[bone][end], Q0[bone][end])) if ok else -1.0,
                            math.degrees(_qangle(goal_q, Q0[bone][end])), scale, "" if ok else " SEM SAIDA"))
                        if ok:
                            touched.update(range(first, end + 1))
                            if first > 1 and _qangle(Bq[bone][first - 1], saved[first - 1]) > 1e-5:
                                touched.add(first - 1)
                        else:
                            Bq[bone] = saved
                if touched and mode == "turn":
                    cur = [q.copy() if q else None for q in Bq[bone]]
                    Bq[bone] = [q.copy() if q else None for q in Q0[bone]]
                    raw_gap = [round(min(gap(world(x)[:3, :3], world(x)[2, 3])[0] for x in samples if abs(x[0] + x[1] - f) < 0.6), 3) for f in range(1, end + 1)]
                    Bq[bone] = cur
                    GROUND_TRACE[(clip, bone)] = ([round(math.degrees(_qangle(Bq[bone][f], Q0[bone][f]))) for f in range(1, end + 1)], raw_gap)
                if touched:
                    rest = 0.0
                    for s in samples:
                        m = world(s)
                        g = gap(m[:3, :3], m[2, 3])[0]
                        rest = min(rest, g)
                        if g < -0.006 and mode != "lift":
                            for e in ((s[0],) if s[1] == 0.0 else (s[0], s[0] + 1)):
                                short[e] = max(short.get(e, 0.0), -g)
                    turn = max(_qangle(Bq[bone][f], Bq[bone][f + 1]) for f in range(1, end)) if mode == "turn" else 0.0
                    report.setdefault(clip, {})[bone] = (len(touched), round(rest, 3), round(math.degrees(turn)))
            if not short or lifter is None or _round == 3:
                break
            for f, dz in short.items():
                Bl[lifter][f] = Bl[lifter][f] + parent_frame(lifter, f, 0.0).to_3x3().inverted() @ Vector((0, 0, dz))
            report.setdefault(clip, {})
        dirty = [(b, m) for b, _o, m in spec if (m == "lift" and any((Bl[b][f] - L0[b][f]).length > 1e-6 for f in range(1, end + 1)))
                 or (m != "lift" and any(_qangle(Bq[b][f], Q0[b][f]) > 1e-5 for f in range(1, end + 1)))]
        for bone, mode in dirty:                  # grava o osso corrigido em todo quadro (é o que o glTF amostra)
            pb = rig.pose.bones[bone]
            quat = pb.rotation_mode == "QUATERNION"
            prev = None
            for f in range(1, end + 1):
                if mode == "lift":
                    pb.location = Bl[bone][f]
                    pb.keyframe_insert("location", frame=f)
                    continue
                q = Bq[bone][f].copy()
                if quat:
                    if prev is not None and prev.dot(q) < 0.0:
                        q.negate()
                    pb.rotation_quaternion = q
                    pb.keyframe_insert("rotation_quaternion", frame=f)
                    prev = q
                else:
                    e = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
                    pb.rotation_euler = e
                    pb.keyframe_insert("rotation_euler", frame=f)
                    prev = e
    ad.action = None
    for t, m in muted:
        t.mute = m
    zero()
    sc.frame_set(frame0)                         # o próximo modelo da sessão é montado no quadro em que a cena estava
    for clip, d in report.items():
        print("clear_ground", rig.name, clip, d)
    return report


def clear_weapons(rig, class_id=None):
    """Passada do kit do jogador: nenhum vértice de arma abaixo de GROUND_MARGIN nos golpes, magias, dash e pouso (tudo menos
    GROUND_SKIP). Vale para TODAS as armas do kit de uma vez (o clipe é um só por kit): a mais comprida manda, então o kit
    com lança ou montante levanta mais a mão."""
    spec = kit_weapon_pieces(rig, class_id)
    clips = [n for n in _tracks(rig) if not n.startswith(GROUND_SKIP)]
    wields = dict(CLIP_WIELDS)
    wields.update(CLASS_CLIP_WIELDS.get(class_id, {}))
    out = clear_ground(rig, spec, [n for n in clips if not n.startswith(tuple(wields))])
    for pre, types in wields.items():            # clipe de uma família de arma: só as armas que o tocam mandam na folga
        sub = [(b, [o for o in objs if o.name.split("_")[2] in types], m) for b, objs, m in spec]
        sub = [x for x in sub if x[1]]
        mine = [n for n in clips if n.startswith(pre)]
        if sub and mine:
            out.update(clear_ground(rig, sub, mine))
    return out


# Arco que arrasta (auditoria da ascensão, 2026-12-07): os arcos de conjunto do Ranger passam do chão parados (até 0,23 m) e
# a folga comum respeita isso (idle_ref). No cast_target (Mergulho do falcão, ran_dive) o braço do arco vai para trás e a
# ponta de baixo riscava o chão do quadro 4 ao fim. Classe -> {clipe: folga cheia (m)}: só a mão do arco muda, só nesses clipes.
BOW_CLEAR = {"ranger": {"cast_target": 0.08}}


def clear_bows(rig, class_id=None):
    """Passada extra, depois do clear_weapons: nos clipes de BOW_CLEAR nenhum arco do kit desce abaixo da folga pedida."""
    out = {}
    spec = [(b, [o for o in objs if o.name.split("_")[2] == "bow"], m) for b, objs, m in kit_weapon_pieces(rig, class_id)]
    spec = [x for x in spec if x[1]]
    for clip, margin in BOW_CLEAR.get(class_id, {}).items():
        if spec and clip in _tracks(rig):
            out.update(clear_ground(rig, spec, [clip], margin=margin, idle_ref=False))
    return out


# Torreta de Campo (ran_turret, Atirador ascendido; auditoria da ascensão 2026-12-07): a skill tocava o atk_throw e o
# mosquete, que mora na mão direita, saía "arremessado" como um dardo. deploy_turret: recolhe o mosquete de pé junto ao ombro,
# leva a mão livre ao cinto, ajoelha e crava a torreta à frente com a esquerda (a torreta nasce no ponto mirado no quadro do
# impacto). Só no kit do Ranger; impacto e preparo iguais aos do atk_throw (7 e 4): o tempo da skill não muda.
DEPLOY_IMPACT = {"deploy_turret": 7}
DEPLOY_CLASSES = ("ranger",)
IMPACT.update(DEPLOY_IMPACT)


def animate_deploy(rig, class_id=None):
    """Montar a torreta (deploy_turret): ajoelha e crava com a mão esquerda; o mosquete fica de pé na direita."""
    if class_id not in DEPLOY_CLASSES:
        return
    R = READY
    tuck = {"upper_arm.R": (14, 14, 0), "forearm.R": (-96, 0, 0), "hand.R": (60, 0, -30)}        # mosquete recolhido, cano para cima
    reach = dict(R, **tuck, **{"spine": (2, 20, 0), "chest": (0, 8, 0), "head": (-2, -16, 0),
                               "upper_arm.L": (34, 0, -22), "forearm.L": (-70, 0, 0),
                               "thigh.R": (-22, 0, 0), "shin.R": (30, 0, 0), "thigh.L": (4, 0, 0), "shin.L": (26, 0, 0)})
    kneel = {"thigh.R": (-78, 0, 0), "shin.R": (88, 0, 0), "thigh.L": (12, 0, 0), "shin.L": (96, 0, 0)}
    low_l = _blend(_mirror(ARM_LOW_FRONT_R), _mirror(ARM_SIDE_LOW_R), 0.35)      # um pouco para fora: de cima a mão sai de baixo da cabeça
    plant = dict(R, **tuck, **low_l, **kneel, **{"spine": (20, -24, 0), "chest": (6, -8, 0), "head": (6, 20, 0)})
    press = dict(plant, **{"spine": (24, -28, 0), "forearm.L": (-4, 0, 0), "head": (10, 22, 0)})
    rise = _blend(plant, R, 0.6)
    _pose_action(rig, "deploy_turret", [(1, R, None), (4, reach, (0, -0.04, 0)), (7, plant, (0, -0.16, 0.04)), (9, press, (0, -0.175, 0.05)),
                                        (13, plant, (0, -0.16, 0.04)), (17, rise, (0, -0.06, 0.01)), (22, R, None)], 22)


# Clipes que só tocam com certas armas (prefixo do clipe -> tipos de arma): sem isto o machado de duas mãos do kit do Berserker
# girava a mão direita até 140° nas machadadas de UMA mão (ele é o mais comprido do kit, mas nunca toca esse clipe).
CLIP_WIELDS = {"atk_axe_": ("axe",), "atk_claw_": ("claw",), "atk_bow": ("bow",), "atk_shoot_multi": ("bow",),
               "atk_hammer_ground": ("mace",)}       # martelada no chão: só a maça/martelo manda na folga (com as espadas na conta a
                                                      # cabeça do martelo parava a 0,4 m do chão; a espada do Templário finca a ponta)


# O mesmo, só no kit de uma classe (onda 5): com a postura da classe (STANCE) a mão desce uns centímetros e a arma mais
# comprida do kit, que nunca toca o golpe de duas armas, passava a girar a mão nele (Druida: cajado/malho no atk_dual_b,
# 5 quadros a 100° por quadro; Berserker: machado de duas mãos).
CLASS_CLIP_WIELDS = {"druid": {"atk_dual_": ("mace",)}, "berserker": {"atk_dual_": ("axe", "claw"), "atk_titan_": ("axe2h",)}}
# clipes do par sem o prefixo atk_titan_ (reações e brados): também só o machado de 2 mãos manda na folga
CLASS_CLIP_WIELDS["berserker"].update({n: ("axe2h",) for n in tuple(TITAN_IMPACT) + TITAN_REACT if not n.startswith("atk_titan_")})


# ---------------------------------------------------------------------------
# monstros humanoides (bandidos, elfos, esqueletos, lich...): o mesmo rig do kit, mas só 7 clipes com os nomes do bicho
# (idle run attack cast hit die block). Antes eram os clipes v1 de animate() (3 chaves, golpe de cima sem preparo).
# ---------------------------------------------------------------------------
MOB_ATTACK = {"sword": "atk_1h_a", "mace": "atk_1h_a", "axe": "atk_1h_a", "dagger": "atk_dagger", "sword2h": "atk_2h", "mace2h": "atk_2h",
              "axe2h": "atk_sweep", "scythe": "atk_sweep", "bow": "atk_bow", "staff": "atk_staff", "wand": "atk_staff", "scepter": "atk_staff",
              "rifle": "atk_rifle", None: "atk_claw"}
MOB_IMPACT = 5           # EntityView.IMPACT_FRAME["attack"]: o "attack" dos monstros bate no quadro 5
# Golpes largos encolhidos para o impacto no quadro 5 (pacote C9, 2026-11-23): por igual, o braço da arma varria ~180° em
# 1,7 quadro (68-72° por quadro de 60 Hz no Durgash, Ghar, Senhor da Guerra, Carniçal Gigante e Lança-Pedras). Aqui o recuo
# fica mais curto e a descida do golpe ganha os quadros: {quadro do clipe do kit: quadro no "attack"}; o impacto continua no 5.
MOB_RETIME = {"atk_sweep": {5: 2.6, 7: 4.0},      # 5 = preparo, 7 = meio do arco (antes 3,29 e 4,43)
              "atk_throw": {4: 2.5, 6: 4.0}}      # 4 = braço atrás, 6 = meio do arremesso (antes 3 e 4,33)
MOB_KEEP = ("idle", "run", "attack", "cast", "hit", "die", "block")
# chefes humanoides guardam também os gestos das skills especiais (EntityView._action_clip pede pelo nome do kit)
MOB_BOSS_KEEP = ("atk_spin", "atk_charge", "atk_leap", "atk_sweep", "atk_throw", "atk_claw", "cast_ground", "cast_channel", "cast_target",
                 "summon", "shout", "buff_focus", "buff_guard", "cast_fire", "cast_ice", "cast_shadow", "cast_nature", "cast_holy", "cast_bolt")


def _tracks(rig):
    return {t.name: t for t in rig.animation_data.nla_tracks}


def _rename_track(rig, src, dst):
    tr = _tracks(rig)
    if dst in tr:
        rig.animation_data.nla_tracks.remove(tr[dst])
    t = _tracks(rig)[src]
    t.name = dst
    t.strips[0].name = dst
    t.strips[0].action.name = dst


def _retimed_copy(rig, src, dst, impact_to, marks=None):
    """Cópia do clipe `src` com o impacto (IMPACT[src]) movido para o quadro `impact_to`: a preparação encolhe/estica
    por igual, o resto do clipe mantém o tempo. marks = {quadro do src: quadro na cópia} (antes do impacto): a preparação
    é remapeada por trechos em vez de por igual (MOB_RETIME: o golpe em si fica com mais quadros que o recuo)."""
    act = _tracks(rig)[src].strips[0].action
    imp = IMPACT.get(src, 6)
    end = act.frame_range[1]
    k1 = (impact_to - 1) / max(1.0, imp - 1)
    pts = sorted([(1.0, 1.0), (float(imp), float(impact_to))] + [(float(a), float(b)) for a, b in (marks or {}).items() if 1 < a < imp])

    def g(f):
        if f > imp:
            return impact_to + (f - imp)
        if not marks:
            return 1 + (f - 1) * k1
        if f <= 1:
            return 1 + (f - 1) * k1
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            if f <= a1:
                return b0 + (f - a0) * (b1 - b0) / (a1 - a0)
        return float(impact_to)
    new = act.copy()
    new.name = dst
    for fc in _fcurves(new):
        for kp in fc.keyframe_points:
            x = kp.co.x
            kp.co.x = g(x)
            kp.handle_left.x = g(kp.handle_left.x) if kp.handle_left.x >= 1 else kp.co.x - 0.3
            kp.handle_right.x = g(kp.handle_right.x)
        fc.update()
    new.frame_range = (1, g(end))
    tr = _tracks(rig)
    if dst in tr:
        rig.animation_data.nla_tracks.remove(tr[dst])
    t = rig.animation_data.nla_tracks.new()
    t.name = dst
    s = t.strips.new(dst, 1, new)
    s.name = dst


def mob_clips(rig, weapon=None, offhand=None, attack=None, boss=False, extra_keep=()):
    """Clipes de monstro humanoide a partir do jogo completo do kit (v3): golpe da arma com impacto no quadro 5, magia,
    idle da arma (arco baixo, cajado em pé), guarda de escudo, corrida/tranco/morte do kit.
    boss=True: guarda também MOB_BOSS_KEEP (giro, investida, salto, arremesso, magias por tema...)."""
    keep = MOB_KEEP + (MOB_BOSS_KEEP if boss else ()) + tuple(extra_keep)     # extra: gesto de skill própria (estocada da Horda)
    animate(rig, "melee")
    animate_combat(rig)
    animate_v3(rig)
    src = attack or ("atk_dual_a" if offhand in ("dagger", "sword", "axe", "mace") else MOB_ATTACK.get(weapon, "atk_1h_a"))
    _retimed_copy(rig, src, "attack", MOB_IMPACT, MOB_RETIME.get(src))
    idle = {"bow": "idle_bow", "staff": "idle_staff", "wand": "idle_staff", "scythe": "idle_staff", "scepter": "idle_staff"}.get(weapon)
    if idle:
        _rename_track(rig, idle, "idle")
    if offhand == "shield":
        _rename_track(rig, "block_shield", "block")
    for t in list(rig.animation_data.nla_tracks):
        if t.name not in keep:
            rig.animation_data.nla_tracks.remove(t)
    if boss:
        missing = [n for n in MOB_BOSS_KEEP if n not in _tracks(rig)]
        if missing:
            print("mob_clips: faltam clipes de chefe", missing)


# ---------------------------------------------------------------------------
# elenco: classe -> (sexo, conjunto, cor da classe, arma, estilo de animação, cor do cabelo)
# cores = data/catalog/classes_catalog.gd
# ---------------------------------------------------------------------------
CLASSES = {
    "paladin": ("male", "plate", (0.95, 0.85, 0.45), "sword_shield", "melee", (0.85, 0.65, 0.3)),
    "berserker": ("male", "leather", (0.85, 0.3, 0.25), "axe2h", "melee", (0.55, 0.2, 0.12)),
    "bishop": ("female", "robe", (0.95, 0.95, 0.9), "staff", "caster", (0.95, 0.85, 0.55)),
    "druid": ("female", "leather", (0.45, 0.8, 0.35), "staff", "caster", (0.4, 0.28, 0.16)),
    "ranger": ("female", "leather", (0.5, 0.75, 0.55), "bow", "bow", (0.75, 0.4, 0.2)),
    "assassin": ("male", "leather", (0.55, 0.35, 0.75), "daggers", "dagger", (0.2, 0.18, 0.25)),
    "elementalist": ("female", "robe", (0.35, 0.6, 0.95), "wand", "caster", (0.25, 0.3, 0.55)),
    "necromancer": ("male", "robe", (0.4, 0.85, 0.65), "scythe", "melee", (0.85, 0.85, 0.9)),
    "npc_villager": ("male", "leather", (0.8, 0.75, 0.6), None, "melee", (0.45, 0.3, 0.18)),
}
# qual peça de cada conjunto recebe a cor da classe
TINTED = {"plate": {"skirt"}, "robe": {"torso", "skirt"}, "leather": {"torso"}}


def build_class(cid):
    sex, armor, color, wpn, style, hair = CLASSES[cid]
    base = build_base(cid, sex, 0.0, hair)
    equip(base, armor, color)
    if wpn:
        weapon(base, wpn, color)
    animate(base["rig"], style)
    return base


def deselect_everything():
    """Desmarca TUDO, objeto a objeto: select_all não alcança coleção escondida, e o que fica marcado lá entra no GLB
    (os chãos das zonas chegaram a ir dentro dos modelos de monstro)."""
    for o in bpy.data.objects:
        try:
            o.select_set(False)
        except RuntimeError:
            pass


def export_glb(rig, path):
    # slide_to_zero: sem ele o glTF começa no quadro 0 (cópia parada do quadro 1): todo clipe ganhava 1 quadro morto,
    # o impacto saía 1/24 s atrasado e idle/corrida davam um tranco na costura do loop (há check: _check_loop_seams)
    deselect_everything()
    rig.hide_set(False)
    rig.select_set(True)
    for c in rig.children_recursive:
        c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=False,
                              export_animations=True, export_animation_mode="NLA_TRACKS", export_anim_slide_to_zero=True,
                              export_yup=True, export_materials="EXPORT", export_skins=True)
    print("exported", path)


def build_all(out_dir, only=None):
    import os
    os.makedirs(out_dir, exist_ok=True)
    for cid in CLASSES:
        if only and cid not in only:
            continue
        clear()
        base = build_class(cid)
        export_glb(base["rig"], os.path.join(out_dir, cid + ".glb"))
    print("characters done")


def preview_kit():
    """Masculino de placa + espada/escudo, feminina de manto + cajado (para avaliar o visual)."""
    clear()
    m = build_base("male", "male", -0.45)
    equip(m, "plate")
    weapon(m, "sword_shield", (0.2, 0.35, 0.75))
    f = build_base("female", "female", 0.45, (0.85, 0.55, 0.3))
    equip(f, "robe")
    weapon(f, "staff", (0.5, 0.8, 1.0))
    for o in bpy.context.scene.objects:
        if o.type == "ARMATURE":
            o.hide_set(True)
    return m, f


# ===========================================================================
# KIT MODULAR: um GLB por corpo (kit_male / kit_female) com TODAS as peças, todas no mesmo rig.
# O jogo (EntityView) mostra só as peças do equipamento e pinta pela cor do item.
# Nomes (viram nós no Godot; sem "."):
#   base_*                          corpo/cabeça/olhos (sempre visíveis)
#   base_hair*                      cabelo (material "hair": cor da classe; some com elmo/capuz)
#   arm_<estilo>_<slot>_<parte>     estilo plate|leather|cloth · slot head|body|gloves|boots
#   wpn_main_<tipo> / wpn_off_<tipo>
# Material "tint" = recebe a cor do item no jogo.
# ===========================================================================
KIT_HAIR = (0.5, 0.36, 0.22)
TINT_BASE = (0.85, 0.85, 0.85)
KIT_STYLES = {
    "plate": {"body": [("torso", {"push": 0.022, "flare": 0.12}), ("skirt", {"bottom": Z["knee"] + 0.07, "flare": 1.35}),
                       ("pauldrons", {}), ("belt", {"mat": "trim"}), ("collar", {"mat": "trim"})],
              "legs": [("legs", {"push": 0.01})],
              "gloves": [("gloves", {"push": 0.012})], "boots": [("boots", {"push": 0.022})]},
    "leather": {"body": [("torso", {"push": 0.016, "flare": 0.15}), ("belt", {"mat": "belt"}),
                         ("mantle", {"mat": "tint2"}), ("strap", {"mat": "belt"}), ("pouch", {"mat": "leather"})],
                "legs": [("legs", {"push": 0.01})],
                "gloves": [("gloves", {"push": 0.008})], "boots": [("boots", {"push": 0.02})]},
    "cloth": {"body": [("torso", {"push": 0.014}), ("skirt", {"bottom": 0.08, "flare": 1.9}), ("belt", {"mat": "belt"}),
                        ("mantle", {"mat": "tint2"}), ("sash", {"mat": "tint2"})],
              "legs": [("legs", {"push": 0.008})],
              "gloves": [("gloves", {"push": 0.006})], "boots": [("boots", {"push": 0.012})]},
}
KIT_STYLES["cape"] = {"cape": [("cape", {})]}       # capa é peça própria, igual para todas as classes
KIT_MAIN = ["sword", "sword2h", "mace", "mace2h", "axe", "axe2h", "dagger", "bow", "staff", "wand", "scythe", "scepter", "rifle", "spear", "claw"]
KIT_OFF = ["shield", "orb", "sword", "mace", "axe", "dagger", "claw"]       # pistola: só no kit do Assassino (CLASS_WEAPONS)


def _kit_mats():
    return {"tint": mat("tint", TINT_BASE, 0.6), "tint2": mat("tint2", TINT_BASE, 0.6), "pants": mat("pants", (0.3, 0.27, 0.33), 0.9),
            "belt": mat("belt", (0.36, 0.23, 0.14), 0.8), "trim": mat("trim", GOLD, 0.4),
            "metal": mat("m_metal", METAL, 0.35), "wood": mat("m_wood", WOOD, 0.8), "leather": mat("m_leather", LEATHER, 0.8),
            "white": mat("m_set_white", (0.93, 0.92, 0.96), 0.5), "dark": mat("m_set_dark", (0.2, 0.16, 0.3), 0.5),
            "band": mat("m_set_band", (0.66, 0.62, 0.74), 0.6)}


def kit_piece(base, style, slot, part, opt, mats):
    rig, body, b = base["rig"], base["body"], base["b"]
    name = "arm_%s_%s_%s" % (style, slot, part)
    m = mats[opt.get("mat", "tint")]
    if part in REGIONS:
        return [armor_piece(body, rig, name, part, m, opt["push"], 0.016, opt.get("flare", 0.0))]
    if part == "skirt":
        return [skirt(name, b, body, rig, m, opt["bottom"], opt["flare"])]
    if part == "pauldrons":
        out = []
        for s, tag in ((".R", "R"), (".L", "L")):
            p = ball("%s_%s" % (name, tag), b["arm"] * 1.9, Vector(base["j"]["shoulder" + s]) + Vector((0, 0, 0.02)), m, (1.1, 1.0, 0.75))
            _smooth(p.data)
            skin_rigid(p, rig, "upper_arm" + s)
            out.append(p)
        return out
    if part == "belt":
        r = b["waist"] * 1.12
        bt = tube(name, (0, 0, Z["waist"] - 0.035), (0, 0, Z["waist"] + 0.035), r, r, m, 16)
        for vert in bt.data.vertices:
            vert.co.y *= b["depth"] * 1.05
        _smooth(bt.data)
        transfer_weights(bt, body, rig)
        return [bt]
    if part == "collar":
        p = tube(name, (0, 0, Z["neck"] - 0.03), (0, 0, Z["neck"] + 0.04), b["neck"] * 2.0, b["neck"] * 1.55, m, 16)
        _smooth(p.data)
        skin_rigid(p, rig, "chest")
        return [p]
    if part == "mantle":                # manto curto: é o que mais aparece de cima
        p = ball(name, b["shoulder"] * 1.25, (0, 0.01, Z["upper"] + 0.03), m, (1.05, 0.85, 0.38))
        _smooth(p.data)
        skin_rigid(p, rig, "chest")
        return [p]
    if part == "cape":
        return [_cape(name, b, rig, m)]
    if part == "strap":                 # bandoleira do ombro ao quadril
        y = -(b["chest"] * b["depth"] + 0.012)
        pts = [Vector((b["shoulder"] * (0.75 - 1.4 * t), y * (1.0 - 0.18 * math.sin(t * math.pi) * -1.0), Z["upper"] + (Z["waist"] - Z["upper"]) * t)) for t in (0.0, 0.34, 0.67, 1.0)]
        st = _join([tube("%s%d" % (name, i), pts[i], pts[i + 1], 0.024, 0.024, m, 6) for i in range(3)], name)
        _smooth(st.data)
        transfer_weights(st, body, rig)
        return [st]
    if part == "pouch":
        p = box(name, (0.1, 0.07, 0.1), (b["waist"] * 0.92, -b["waist"] * b["depth"] * 0.6, Z["waist"] - 0.07), m, 0.015)
        skin_rigid(p, rig, "hips")
        return [p]
    if part == "sash":                  # faixa na frente do cinto
        p = box(name, (0.13, 0.03, 0.34), (0, -(b["waist"] * b["depth"] * 1.28), Z["waist"] - 0.19), m, 0.01)
        skin_rigid(p, rig, "hips")
        return [p]
    return []


def _cape(name, b, rig, material):
    """Capa nas costas (frente do boneco é -Y), presa ao peito: de cima/atrás é a maior área do personagem."""
    rows, cols = 6, 6
    top, bottom = Z["upper"] + 0.05, Z["knee"]
    verts, faces = [], []
    for r in range(rows + 1):
        t = r / rows
        half = b["shoulder"] * (0.72 + 0.5 * t)
        for c in range(cols + 1):
            s = c / cols * 2.0 - 1.0
            y = b["chest"] * b["depth"] + 0.04 + 0.12 * t * t - 0.05 * s * s + 0.012 * math.cos(s * 9.0) * t
            verts.append((s * half, y, top + (bottom - top) * t))
    for r in range(rows):
        for c in range(cols):
            a = r * (cols + 1) + c
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.02
    _bake(o)
    o.data.materials.append(material)
    _smooth(o.data)
    skin_rigid(o, rig, "chest")
    return o


def _shell(name, c, r, face_top, back_bottom, side_bottom, thick, material):
    """Casca esférica com abertura do rosto (elmo/capuz)."""
    o = quad_sphere(name, r, c, cuts=4)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    kill = []
    for f in bm.faces:
        d = f.calc_center_median() - Vector(c)
        if d.y < -r * 0.25:
            cut = face_top
        elif d.y > r * 0.2:
            cut = back_bottom
        else:
            cut = side_bottom
        if d.z < cut * r:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 1.0
    _bake(o)
    o.data.materials.append(material)
    _smooth(o.data)
    return o


def kit_head(base, style, mats):
    """Elmo (placa), capuz (couro) ou tiara (tecido). Rígidos no bone da cabeça."""
    c = Vector(base["head_c"])
    r = base["b"]["head"]
    n = "arm_%s_head_" % style
    parts = []
    if style == "plate":
        parts.append(_shell(n + "helm", c, r * 1.17, 0.18, -0.6, -0.35, 0.03, mats["tint"]))
        parts.append(box(n + "crest", (0.045, r * 1.3, 0.07), c + Vector((0, 0.0, r * 1.2)), mats["trim"], 0.01))
        parts.append(box(n + "nose", (0.04, 0.03, r * 0.5), c + Vector((0, -r * 1.12, r * 0.05)), mats["trim"], 0.008))
        parts.append(tube(n + "brow", c + Vector((0, 0, r * 0.24)), c + Vector((0, 0, r * 0.38)), r * 1.27, r * 1.235, mats["trim"], 24))
        # crista de ponta a ponta do elmo: de cima, a cabeça é o que mais aparece
        parts.append(ball(n + "ridge", r, c + Vector((0, r * 0.14, r * 0.92)), mats["tint2"], (0.2, 1.08, 0.72)))
    elif style == "leather":
        parts.append(_shell(n + "hood", c, r * 1.16, 0.38, -0.85, -0.45, 0.03, mats["tint"]))
        parts.append(strand(n + "tip", c + Vector((0, r * 0.75, r * 0.55)), r * 0.8, r * 0.5, r * 0.4, mats["tint"], taper=0.9, lean=(0.0, 0.7)))
        parts.append(tube(n + "trim", c + Vector((0, 0, r * 0.44)), c + Vector((0, 0, r * 0.56)), r * 1.21, r * 1.16, mats["tint2"], 24))
        parts.append(ball(n + "knot", r * 0.28, c + Vector((0, r * 0.2, r * 1.24)), mats["tint2"], (1.0, 1.3, 0.6)))
    else:
        ring_r = r * 1.1
        parts.append(tube(n + "band", c + Vector((0, 0, r * 0.4)), c + Vector((0, 0, r * 0.5)), ring_r, ring_r * 0.97, mats["trim"], 20))
        parts.append(ball(n + "gem", 0.04, c + Vector((0, -ring_r, r * 0.47)), mats["tint"], (1, 0.6, 1.2)))
    for p in parts:
        _smooth(p.data)
        skin_rigid(p, base["rig"], "head")
    return parts




# Montagem do escudo no antebraço esquerdo. A COMUM (resolvida no rig por tools/blender/shield_mount.py) é a afastada de
# antes: escudo de pé com a ponta para baixo e a face para fora (um pouco para cima: a câmera é alta), 0,29 m para fora
# do antebraço e 0,32 m abaixo dele. Hoje só os monstros com escudo próprio a usam (kharzun_mobs.tower_shield).
SHIELD_TURN = 88.1      # graus em Z
SHIELD_TILT = -12.2     # graus em X
SHIELD_SPIN = -86.4     # graus em Y (no plano do escudo)
SHIELD_OFFSET = (0.298, 0.310, 0.042)     # centro do escudo a partir do antebraço, no repouso
SHIELD_SCALE = 1.16     # chibi pede equipamento exagerado
SHIELD_OUTLINE = 0.016  # espessura do contorno soldado (shield_kit.hull)
# Montagem RENTE por estilo: (TURN, TILT, SPIN, OFFSET). Todo escudo do jogador tem a dele (decisão 2026-11-15): a placa
# encosta no antebraço até onde o tamanho dela deixa sem tocar o corpo em idle/corrida/guarda (escudo grande fica mais
# afastado: na guarda a cabeça chibi avança sobre o peito). Mesma rotação da comum, muda só o OFFSET, achado por
# tools/blender/shield_mount_study.py (procura gap/drop/along por estilo, mede e fotografa antes/depois) e gravado aqui
# por shield_mount_apply.py. O escudo de recruta ("tabuas", chato e pequeno) tem face própria, virada um pouco para a
# frente (shield_mount.STYLE_MOUNT): espelhe a rotação dele em tools/icons/shield_icons.gd (MOUNTS).
# Escudo novo: rode o estudo (-- --out=<pasta> --only=<estilo>) e o apply; sem entrada ele cai na comum, afastado.
# SHIELD_MOUNTS: início (gerado por shield_mount_apply.py a partir de shield_mount_study.py; não edite à mão)
SHIELD_MOUNTS = {
    "bastiao": (88.1, -12.2, -86.4, (0.156, 0.329, -0.072)),     # gap 0.127 drop 0.34 along 0.08
    "juramento": (88.1, -12.2, -86.4, (0.135, 0.335, 0.005)),   # gap 0.122 drop 0.34 along 0.00
    "asa": (88.1, -12.2, -86.4, (0.156, 0.249, -0.066)),         # gap 0.130 drop 0.26 along 0.08
    "sol": (88.1, -12.2, -86.4, (0.150, 0.335, 0.009)),         # gap 0.138 drop 0.34 along -0.00
    "presa": (88.1, -12.2, -86.4, (0.169, 0.249, -0.063)),       # gap 0.144 drop 0.26 along 0.08
    "relicario": (88.1, -12.2, -86.4, (0.140, 0.335, 0.006)),   # gap 0.127 drop 0.34 along 0.00
    "prisma": (88.1, -12.2, -86.4, (0.153, 0.334, 0.009)),      # gap 0.141 drop 0.34 along 0.00
    "gaia": (88.1, -12.2, -86.4, (0.119, 0.296, 0.005)),        # gap 0.108 drop 0.30 along -0.00
    "tabuas": (78.9, 1.8, -88.3, (0.160, 0.193, -0.010)),      # face própria (shield_mount.STYLE_MOUNT)
    "ferro": (88.1, -12.2, -86.4, (0.146, 0.212, -0.025)),       # gap 0.130 drop 0.22 along 0.04
    "ossario": (88.1, -12.2, -86.4, (0.093, 0.257, 0.002)),     # gap 0.083 drop 0.26 along -0.00
    "escama": (88.1, -12.2, -86.4, (0.167, 0.329, -0.069)),      # gap 0.138 drop 0.34 along 0.08
    "coluna": (88.1, -12.2, -86.4, (0.151, 0.295, 0.011)),      # gap 0.140 drop 0.30 along 0.00
    "perdao": (88.1, -12.2, -86.4, (0.142, 0.335, 0.007)),      # gap 0.129 drop 0.34 along -0.00
    "veredito": (88.1, -12.2, -86.4, (0.161, 0.329, -0.071)),    # gap 0.132 drop 0.34 along 0.08
    "serpente": (88.1, -12.2, -86.4, (0.173, 0.329, -0.068)),    # gap 0.144 drop 0.34 along 0.08
    "cruel": (88.1, -12.2, -86.4, (0.151, 0.255, 0.014)),       # gap 0.142 drop 0.26 along 0.00
    "asa_negra": (88.1, -12.2, -86.4, (0.169, 0.249, -0.063)),   # gap 0.144 drop 0.26 along 0.08
    "suspiros": (88.1, -12.2, -86.4, (0.170, 0.329, -0.069)),    # gap 0.141 drop 0.34 along 0.08
    "pal1": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),        # gap 0.132 drop 0.22 along 0.04
    "pal_g10": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),     # gap 0.132 drop 0.22 along 0.04
    "pal_g15": (88.1, -12.2, -86.4, (0.128, 0.293, -0.034)),     # gap 0.108 drop 0.30 along 0.04
    "pal_g20": (88.1, -12.2, -86.4, (0.119, 0.296, 0.005)),     # gap 0.108 drop 0.30 along -0.00
    "pal_g25": (88.1, -12.2, -86.4, (0.151, 0.330, -0.073)),     # gap 0.121 drop 0.34 along 0.08
    "pal_g30": (88.1, -12.2, -86.4, (0.172, 0.329, -0.068)),     # gap 0.143 drop 0.34 along 0.08
    "pal_t5": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),      # gap 0.132 drop 0.22 along 0.04
    "pal_t10": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),     # gap 0.132 drop 0.22 along 0.04
    "pal_t15": (88.1, -12.2, -86.4, (0.117, 0.336, 0.001)),     # gap 0.104 drop 0.34 along 0.00
    "pal_t20": (88.1, -12.2, -86.4, (0.119, 0.296, 0.005)),     # gap 0.108 drop 0.30 along -0.00
    "pal_t25": (88.1, -12.2, -86.4, (0.117, 0.336, 0.001)),     # gap 0.104 drop 0.34 along 0.00
    "pal_t30": (88.1, -12.2, -86.4, (0.135, 0.330, -0.076)),     # gap 0.105 drop 0.34 along 0.08
    "bis_s5": (88.1, -12.2, -86.4, (0.129, 0.213, -0.028)),      # gap 0.113 drop 0.22 along 0.04
    "bis_s10": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),     # gap 0.132 drop 0.22 along 0.04
    "bis_s15": (88.1, -12.2, -86.4, (0.131, 0.213, -0.028)),     # gap 0.115 drop 0.22 along 0.04
    "bis_s20": (88.1, -12.2, -86.4, (0.138, 0.210, -0.067)),     # gap 0.114 drop 0.22 along 0.08
    "bis_s25": (88.1, -12.2, -86.4, (0.152, 0.290, -0.070)),     # gap 0.124 drop 0.30 along 0.08
    "bis_s30": (88.1, -12.2, -86.4, (0.172, 0.329, -0.068)),     # gap 0.143 drop 0.34 along 0.08
    "bis_b5": (88.1, -12.2, -86.4, (0.138, 0.210, -0.067)),      # gap 0.114 drop 0.22 along 0.08
    "bis_b10": (88.1, -12.2, -86.4, (0.147, 0.212, -0.024)),     # gap 0.132 drop 0.22 along 0.04
    "bis_b15": (88.1, -12.2, -86.4, (0.139, 0.295, 0.009)),     # gap 0.128 drop 0.30 along -0.00
    "bis_b20": (88.1, -12.2, -86.4, (0.159, 0.209, -0.063)),     # gap 0.135 drop 0.22 along 0.08
    "bis_b25": (88.1, -12.2, -86.4, (0.133, 0.290, -0.074)),     # gap 0.105 drop 0.30 along 0.08
    "bis_b30": (88.1, -12.2, -86.4, (0.155, 0.329, -0.072)),     # gap 0.126 drop 0.34 along 0.08
}
# SHIELD_MOUNTS: fim


def _shield_mount(style=None):
    return SHIELD_MOUNTS.get(style, (SHIELD_TURN, SHIELD_TILT, SHIELD_SPIN, SHIELD_OFFSET))


def _shield_rot(style=None):
    """Rotação do escudo no repouso (face = -Y do modelo, topo = +Z)."""
    turn, tilt, spin, _ = _shield_mount(style)
    return (Matrix.Rotation(math.radians(turn), 3, "Z") @ Matrix.Rotation(math.radians(tilt), 3, "X")
            @ Matrix.Rotation(math.radians(spin), 3, "Y"))


def _shield_anchor(base, style=None):
    """Ponto do antebraço e centro do escudo: o suporte liga um ao outro."""
    arm = Vector(base["j"]["wrist.L"]) * 0.55 + Vector(base["j"]["elbow.L"]) * 0.45
    return arm, arm + Vector(_shield_mount(style)[3])     # colado no lado de fora do antebraço


STRAP_CLIP = True               # a alça é aparada na silhueta da placa (False = alça inteira, para comparar em foto)
STRAP_MARGIN = 0.012            # recuo da alça para dentro da borda da placa, no lado aparado (o contorno soldado das duas é igual)
STRAP_STEP = 0.006              # passo da grade que procura a borda
STRAP_HOLES = ("pal_g30",)      # escudos com um vão grande bem na frente do braço (argola): a alça aparecia por dentro dele


def _strap_window(tree, arm, n, a_p, u, box, holes=False):
    """Maior retângulo (s0, s1, u0, u1) da caixa da alça que a placa cobre vista de frente (ao longo de n).
    s = ao longo do antebraço, u = atravessado, os dois no plano da placa. Furo no meio da placa (costela, anel) conta
    como coberto: só a borda de fora apara a alça; holes=True (STRAP_HOLES) = o furo também apara."""
    st = STRAP_STEP
    far = 1.0                                         # varre além da caixa para achar a silhueta de fora
    i0, i1 = int(math.floor((box[0] - far) / st)), int(math.ceil((box[1] + far) / st))
    j0, j1 = int(math.floor((box[2] - far) / st)), int(math.ceil((box[3] + far) / st))
    ni, nj = i1 - i0 + 1, j1 - j0 + 1
    hit = [[tree.ray_cast(arm + a_p * ((i0 + i) * st) + u * ((j0 + j) * st) + n * 3.0, -n)[0] is not None for j in range(nj)]
           for i in range(ni)]
    lo_j, hi_j = [nj] * ni, [-1] * ni                 # por linha de s: primeiro e último u cobertos
    lo_i, hi_i = [ni] * nj, [-1] * nj
    for i in range(ni):
        for j in range(nj):
            if hit[i][j]:
                lo_j[i], hi_j[i] = min(lo_j[i], j), max(hi_j[i], j)
                lo_i[j], hi_i[j] = min(lo_i[j], i), max(hi_i[j], i)
    ok = (lambda i, j: hit[i][j]) if holes else (lambda i, j: lo_j[i] <= j <= hi_j[i] and lo_i[j] <= i <= hi_i[j])
    # grade só da caixa: pontos de dentro para fora, o retângulo vale se todos os pontos dele estão cobertos
    a0, a1 = int(math.ceil(box[0] / st)) - i0, int(math.floor(box[1] / st)) - i0
    b0, b1 = int(math.ceil(box[2] / st)) - j0, int(math.floor(box[3] / st)) - j0
    best = None
    for ia in range(a0, a1 + 1):
        row = [True] * (b1 - b0 + 1)
        for ib in range(ia, a1 + 1):
            row = [row[k] and ok(ib, b0 + k) for k in range(len(row))]
            k = 0
            while k < len(row):
                if not row[k]:
                    k += 1
                    continue
                k2 = k
                while k2 + 1 < len(row) and row[k2 + 1]:
                    k2 += 1
                area = (ib - ia) * (k2 - k)
                if best is None or area > best[0]:
                    best = (area, ia, ib, b0 + k, b0 + k2)
                k = k2 + 1
            if not any(row):
                break
    inside = lambda s, uu: ok(min(max(int(round(s / st)) - i0, 0), ni - 1), min(max(int(round(uu / st)) - j0, 0), nj - 1))
    if best is None or best[0] == 0:
        return None, None, inside
    full = (best[1] == a0, best[2] == a1, best[3] == b0, best[4] == b1)     # lado que chegou à borda da caixa: sem corte
    return ((i0 + best[1]) * st, (i0 + best[2]) * st, (j0 + best[3]) * st, (j0 + best[4]) * st), full, inside


def _strap_cut(obj, co, no):
    """Tira da alça o que fica além do plano (co, no) e fecha o corte."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no, clear_outer=True)
    edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    if edges:
        for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
            near = [g for e in f.edges for g in e.link_faces if g is not f]
            if near:
                f.material_index = near[0].material_index
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()


STRAP_LOG = {}                  # estilo -> o que foi aparado (lido por quem monta os kits, para saber que ícones refazer)
STRAP_OUT = {}                  # estilo -> vértices da alça fora da silhueta da placa vista de frente (antes de aparar, depois, total)


def kit_shield_strap(base, style, mats, plate=None):
    """Alça do escudo: tira de couro no antebraço e dois calços curtos de ferro até as costas da placa. kit_shield solda
    esta peça na malha do escudo (SHIELD_STRAP_JOINED): nenhum nó a mais no kit e o jogo não precisa ligar suporte nenhum.
    plate = a placa já no lugar: a alça é aparada na silhueta dela (escudo estreito ou com o braço perto da borda: a tira
    passava da placa e aparecia de frente e no ícone); vira meia braçadeira ou fica mais curta, sempre atrás da placa."""
    arm, c = _shield_anchor(base, style)
    wrist, elbow = Vector(base["j"]["wrist.L"]), Vector(base["j"]["elbow.L"])
    n = (_shield_rot(style) @ Vector((0, -1, 0))).normalized()
    back = arm + n * ((c - arm).dot(n) + 0.01)          # um pouco para dentro da placa: sem fresta
    along = (wrist - elbow).normalized()
    parts = [tube("strap_faixa", arm + (wrist - arm) * 0.45, arm + (elbow - arm) * 0.45, 0.083, 0.086, mats["leather"], 10)]
    for k in (-1, 1):
        parts.append(tube("strap_calco_%d" % k, arm + along * k * 0.06, back + along * k * 0.06, 0.04, 0.045, mats["metal"], 6))
    if plate is None:
        return _join(parts, "wpn_off_strap_" + style)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co for v in plate.data.vertices], [tuple(pl.vertices) for pl in plate.data.polygons])
    outside = lambda: sum(1 for o in parts for v in o.data.vertices if tree.ray_cast(v.co + n * 3.0, -n)[0] is None)
    before = outside()
    a_p = (along - n * along.dot(n)).normalized()
    u = n.cross(a_p).normalized()
    m = STRAP_MARGIN                                    # só apara o lado em que a peça passa da placa; aí recua m da borda
    cuts = []
    for o in parts if STRAP_CLIP else ():               # cada peça (tira, calços) contra a silhueta, na própria caixa
        ss = [(v.co - arm).dot(a_p) for v in o.data.vertices]
        us = [(v.co - arm).dot(u) for v in o.data.vertices]
        win, full, inside = _strap_window(tree, arm, n, a_p, u, (min(ss), max(ss), min(us), max(us)), style in STRAP_HOLES)
        if all(inside(a, b) for a, b in zip(ss, us)):   # a peça inteira já fica atrás da placa (a caixa dela tem canto vazio)
            continue
        if win is None:                                 # nada desta peça cabe atrás da placa
            o.data.clear_geometry()
            cuts.append("%s some" % o.name[6:])
            continue
        s0, s1, u0, u1 = win
        for lim, ax, sign, whole, tag in ((s0, a_p, -1, full[0], "cotovelo"), (s1, a_p, 1, full[1], "punho"), (u0, u, -1, full[2], "u-"), (u1, u, 1, full[3], "u+")):
            if not whole:
                _strap_cut(o, arm + ax * (lim - sign * m), ax * sign)
                cuts.append("%s %s %.3f" % (o.name[6:], tag, lim - sign * m))
    STRAP_OUT[style] = (before, outside(), sum(len(o.data.vertices) for o in parts))
    if cuts:
        STRAP_LOG[style] = ", ".join(cuts)
        print("STRAP", style, STRAP_LOG[style], flush=True)
    return _join(parts, "wpn_off_strap_" + style)


SHIELD_STRAP_JOINED = True      # a alça mora dentro da malha do escudo (lido por shield_mount_study.py)


def kit_shield(base, style, name, mats, close=True):
    """Escudo de uma família de shield_kit.py, preso no antebraço esquerdo, com a alça dele na mesma malha.
    close=False (monstros humanoides, mob_kit.humanoid): a montagem comum afastada e sem alça, como sempre foi; a rente
    foi medida no corpo do jogador (shield_mount_study.py), não nos corpos dos monstros."""
    import shield_kit
    gold = dict(mats, trim=mat("m_escudo_ouro", (0.95, 0.66, 0.16), 0.32))     # ouro mais fundo que o filete das armaduras
    obj = _join(shield_kit.FAMILIES[style](sys.modules[__name__], name, gold), name)
    mount = style if close else None
    rot = _shield_rot(mount).to_4x4()
    c = _shield_anchor(base, mount)[1]
    inner = shield_kit.INNER.get(style, 1.0)
    for vert in obj.data.vertices:
        co = vert.co * SHIELD_SCALE * shield_kit.SIZES.get(style, 1.0)
        co.x *= inner if co.x < 0.0 else 1.0
        if close:
            co = shield_kit.elbow_trim(style, co)       # canto do cotovelo aparado (só alguns escudos altos)
        vert.co = rot @ co + c
    if close:
        strap = kit_shield_strap(base, style, mats, obj)
        if len(strap.data.vertices):
            obj = _join([obj, strap], name)
        else:                                               # nada da alça cabe atrás da placa
            bpy.data.objects.remove(strap, do_unlink=True)
    shield_kit.hull(obj, SHIELD_OUTLINE, mat("m_contorno", (0.12, 0.1, 0.16), 0.9))
    skin_rigid(obj, base["rig"], "forearm.L")
    if close and SHIELD_TIP_BONE in base["rig"].data.bones:
        skin_shield_tip(obj, _shield_anchor(base, mount)[0], (rot.to_3x3() @ Vector((0, 0, 1))).normalized())
    return obj


# Ponta do escudo que não fura o chão. O chibi tem o cotovelo a ~0,55 m do chão e os escudos têm de 0,7 m a 1,6 m: presos
# rente ao antebraço, todos passavam do chão (de 0,05 m a 0,8 m, conforme o clipe). Nos kits de quem empunha escudo o rig
# ganha o osso SHIELD_TIP_BONE (filho do antebraço esquerdo, sem chave em clipe nenhum) e a parte da placa abaixo do braço
# pesa nele em rampa: 0 em SHIELD_TIP_PIVOT abaixo do eixo do antebraço, 1 no ponto mais baixo da placa. No jogo
# (game/entities/shield_ground.gd) o osso sobe ao longo da placa só o que falta para a ponta ficar no chão: a parte de
# baixo encolhe em linha reta, a de cima (alça, canto do cotovelo, tudo que foi medido contra o corpo) não muda. Com o
# osso no repouso o escudo é o de sempre (medidas de montagem, ícones, monstros).
SHIELD_TIP_BONE = "shield_tip.L"
SHIELD_TIP_PIVOT = 0.06


def add_shield_tip(rig):
    """Osso da ponta do escudo no rig do kit (chame antes de montar os escudos)."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    fore = eb["forearm.L"]
    b = eb.new(SHIELD_TIP_BONE)
    b.head = Vector(fore.tail)
    b.tail = Vector(fore.tail) + (Vector(fore.tail) - Vector(fore.head)).normalized() * 0.06
    b.roll = fore.roll
    b.parent = fore
    b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")


def skin_shield_tip(obj, arm, up):
    """Pesos da ponta: h = altura do vértice ao longo da placa a partir do antebraço; rampa de -SHIELD_TIP_PIVOT ao mais baixo."""
    hs = [(v.co - arm).dot(up) for v in obj.data.vertices]
    top, low = -SHIELD_TIP_PIVOT, min(hs)
    if top - low < 0.05:
        return
    fore = obj.vertex_groups["forearm.L"]
    tip = obj.vertex_groups.new(name=SHIELD_TIP_BONE)
    for i, h in enumerate(hs):
        w = max(0.0, min(1.0, (top - h) / (top - low)))
        if w > 0.0:
            tip.add([i], w, "REPLACE")
            fore.add([i], 1.0 - w, "REPLACE")


def _mace_1h(g, fwd, mm, mg, ml, mt):
    """Maça de flanges: cabo grosso com tiras, colar de ouro, cabeça com 6 flanges em volta de um núcleo e tampa."""
    side = Vector((1, 0, 0))
    ridge = fwd.cross(side).normalized()
    hc = g + fwd * 0.54
    parts = [tube("shaft", g - fwd * 0.13, g + fwd * 0.44, 0.03, 0.028, ml, 8), ball("pommel", 0.045, g - fwd * 0.15, mg),
             tube("collar", g + fwd * 0.36, g + fwd * 0.4, 0.045, 0.045, mg, 10),
             tube("core", hc - fwd * 0.12, hc + fwd * 0.12, 0.08, 0.08, mt, 10), ball("cap", 0.08, hc + fwd * 0.14, mg, (1, 1, 0.8))]
    for k in range(3):
        parts.append(tube("wrap%d" % k, g + fwd * (-0.08 + k * 0.07), g + fwd * (-0.06 + k * 0.07), 0.034, 0.034, mg, 8))
    for k in range(6):
        a = math.tau * k / 6
        d = side * math.cos(a) + ridge * math.sin(a)
        parts.append(_flange("flange%d" % k, hc, fwd, d, 0.18, 0.28, 0.03, mm))
    return parts


def _maul_2h(g, fwd, mm, mg, ml, mt):
    """Malho de duas mãos: cabo longo com tiras e ponteira, cabeça larga chanfrada com faixas de ouro e espigão."""
    side = Vector((1, 0, 0))
    hc = g + fwd * 0.94
    parts = [tube("shaft", g - fwd * 0.34, g + fwd * 0.84, 0.032, 0.03, ml, 8), tube("butt", g - fwd * 0.4, g - fwd * 0.33, 0.04, 0.036, mm, 8),
             tube("collar", g + fwd * 0.78, g + fwd * 0.84, 0.05, 0.05, mg, 10),
             tube("head", hc - side * 0.2, hc + side * 0.2, 0.12, 0.12, mm, 8)]
    for sx in (-1, 1):
        parts += [tube("face%d" % sx, hc + side * sx * 0.2, hc + side * sx * 0.25, 0.115, 0.09, mm, 8),
                  tube("band%d" % sx, hc + side * sx * 0.12, hc + side * sx * 0.17, 0.128, 0.128, mt, 8)]
    parts.append(tube("spike", hc + fwd * 0.1, hc + fwd * 0.26, 0.05, 0.004, mg, 8))
    for k in range(4):
        parts.append(tube("wrap%d" % k, g + fwd * (-0.26 + k * 0.12), g + fwd * (-0.235 + k * 0.12), 0.037, 0.037, mg, 8))
    return parts


def _flange(name, c, fwd, d, out, length, thick, material):
    """Flange da maça: lâmina em trapézio saindo do núcleo na direção `d`, ao longo de `fwd`."""
    bm = bmesh.new()
    n = fwd.cross(d).normalized() * thick * 0.5
    pts = [c - fwd * length * 0.5 + d * 0.05, c + fwd * length * 0.5 + d * 0.05,
           c + fwd * length * 0.3 + d * out, c - fwd * length * 0.3 + d * out]
    top = [bm.verts.new(p + n) for p in pts]
    bot = [bm.verts.new(p - n) for p in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(4):
        k = (i + 1) % 4
        bm.faces.new((top[i], top[k], bot[k], bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_from(name, bm, material)


def kit_weapon(base, wtype, hand, mats, cfg=None):
    """Arma do kit na mão principal (.R; arco na .L) ou secundária (.L; escudo no antebraço). cfg: só machados (axe_kit)."""
    if wtype in ("axe", "axe2h"):
        import axe_kit
        return axe_kit.kit_axe(sys.modules[__name__], base, mats, wtype, hand, cfg)
    side = ".L" if (hand == "off" or wtype == "bow") else ".R"
    sx = 1.0 if side == ".L" else -1.0
    g = hand_center(base, side)
    fwd = Vector((0, -0.55, 0.83)).normalized()
    mm, mg, mw, ml, mt = mats["metal"], mats["trim"], mats["wood"], mats["leather"], mats["tint"]
    bone = "hand" + side
    parts = []
    if wtype == "sword":
        parts = [tube("grip", g - fwd * 0.08, g + fwd * 0.08, 0.026, 0.026, ml, 6), ball("pommel", 0.04, g - fwd * 0.1, mg),
                 box("guard", (0.26, 0.055, 0.05), g + fwd * 0.1, mg, 0.01), tube("blade", g + fwd * 0.12, g + fwd * 0.82, 0.06, 0.02, mm, 4)]
    elif wtype == "sword2h":
        parts = [tube("grip", g - fwd * 0.18, g + fwd * 0.1, 0.028, 0.028, ml, 6), ball("pommel", 0.045, g - fwd * 0.2, mg),
                 box("guard", (0.36, 0.06, 0.06), g + fwd * 0.12, mg, 0.012), tube("blade", g + fwd * 0.14, g + fwd * 1.18, 0.085, 0.025, mm, 4)]
    elif wtype == "mace":
        parts = _mace_1h(g, fwd, mm, mg, ml, mt)
    elif wtype == "mace2h":
        parts = _maul_2h(g, fwd, mm, mg, ml, mt)
    elif wtype == "dagger":
        f2 = Vector((0, -1, 0.3)).normalized()
        parts = [tube("grip", g - f2 * 0.05, g + f2 * 0.05, 0.018, 0.018, ml, 6), box("guard", (0.1, 0.03, 0.03), g + f2 * 0.06, mg, 0.006),
                 tube("blade", g + f2 * 0.07, g + f2 * 0.32, 0.03, 0.006, mm, 4)]
    elif wtype == "claw":                 # soqueira com garras (Berserker Punhos de Fúria; berserker_sets.claw_parts)
        import berserker_sets
        parts = berserker_sets._outward(berserker_sets.claw_parts(sys.modules[__name__], "cl_", g, mats, {"blades": 3, "len": 0.32}, None, None,
                                                                   Vector(base["j"]["hand_tip" + side]) - Vector(base["j"]["wrist" + side])))
    elif wtype == "bow":
        pts = [g + Vector((0.0, -0.12 * (1 - t * t) + 0.02, t * 0.45)) for t in [i / 4 - 1 for i in range(9)]]
        parts = [tube("limb%d" % i, pts[i], pts[i + 1], 0.018, 0.018, mw, 6) for i in range(8)]
        parts.append(tube("string", pts[0], pts[-1], 0.004, 0.004, mat("m_string", (0.95, 0.95, 0.9)), 4))
    elif wtype in ("staff", "wand"):
        ln = 1.15 if wtype == "staff" else 0.42
        up = Vector((0.22 * sx, -0.12, 1.0)).normalized()
        top = g + up * (ln * (0.55 if wtype == "staff" else 0.75))
        parts = [tube("shaft", g - up * (ln * (0.45 if wtype == "staff" else 0.25)), top, 0.022, 0.028, mw, 6),
                 tube("cap", top, top + up * 0.05, 0.045, 0.035, mg, 8),
                 ball("orb", 0.085 if wtype == "staff" else 0.05, top + up * 0.13, mt)]
    elif wtype == "scepter":
        import bishop_sets
        up = Vector((0.22 * sx, -0.12, 1.0)).normalized()
        parts = bishop_sets.scepter_parts(sys.modules[__name__], "sc_", g, up, mats, {"head": "orb"}, mt)
    elif wtype == "rifle":
        import ranger_sets
        parts = ranger_sets.rifle_parts(sys.modules[__name__], "rf_", g, mats, {"bands": 2})
    elif wtype == "spear":
        import ranger_sets
        parts = ranger_sets.spear_parts(sys.modules[__name__], "sp_", g, Vector(ranger_sets.SPEAR_AXIS).normalized(), mats, {"head": "leaf", "tassel": True})
    elif wtype == "scythe":
        top = g + Vector((0, 0, 0.85))
        parts = [tube("shaft", g - Vector((0, 0, 0.3)), top, 0.022, 0.022, mat("m_darkwood", (0.25, 0.2, 0.25), 0.8), 6)]
        prev = top
        for i in range(1, 7):
            a = i / 6
            p = top + Vector((0, -0.55 * a, 0.08 * math.sin(a * math.pi) - 0.18 * a * a))
            parts.append(tube("blade%d" % i, prev, p, 0.05 * (1 - a) + 0.008, 0.05 * (1 - a * 0.9) + 0.006, mm, 4))
            prev = p
    elif wtype == "shield":
        bone = "forearm.L"
        return kit_shield(base, "juramento", "wpn_%s_shield" % hand, mats, close=base.get("player_kit", False))
    elif wtype == "pistol":
        import assassin_sets
        parts = assassin_sets.pistol_parts(sys.modules[__name__], "ps_", g, mats, {})
    elif wtype == "orb":
        oc = g + Vector((0.05 * sx, -0.1, 0.13))
        parts = [ball("orb", 0.085, oc, mt), tube("ring", oc + Vector((0, 0, -0.012)), oc + Vector((0, 0, 0.012)), 0.11, 0.11, mg, 16)]
    obj = _join(parts, "wpn_%s_%s" % (hand, wtype))
    _smooth(obj.data)
    skin_rigid(obj, base["rig"], bone)
    if wtype == "bow":
        attach_arrow(base, obj, mats)
    return obj


# ---------------------------------------------------------------------------
# conjuntos lendários com visual próprio (estilo do kit = id curto; o item usa armor_style igual)
# referência: reference/<classe>/set_N/frente.PNG e costas.PNG
# ---------------------------------------------------------------------------
def blade(name, root, tip, width, thick, material, wdir=(1, 0, 0), mid=0.45):
    """Lâmina/aleta afinando até a ponta: losango alongado de root a tip, largura no sentido wdir."""
    root, tip = Vector(root), Vector(tip)
    w = Vector(wdir).normalized() * width * 0.5
    ax = tip - root
    n = ax.cross(w).normalized() * thick * 0.5
    m = root + ax * mid
    bm = bmesh.new()
    pts = [root - w * 0.55, m - w, tip, m + w, root + w * 0.55]
    top = [bm.verts.new(p + n) for p in pts]
    bot = [bm.verts.new(p - n) for p in pts]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        k = (i + 1) % len(pts)
        bm.faces.new((top[i], top[k], bot[k], bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_from(name, bm, material)


def _rigid(objs, rig, bone):
    for o in objs:
        _smooth(o.data)
        skin_rigid(o, rig, bone)
    return objs


def kit_set_pal1(base, mats):
    """Paladino lv5 (reference/paladin/set_1): placa roxa (tint = cor do item) sobre traje branco canelado.
    Elmo com crista central e duas aletas tipo orelha, viseira até o queixo; ombreiras em bloco;
    emblema em V no peito e nas costas; manoplas grandes com punho escuro; faldas laterais; joelheiras; botas."""
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, wh = mats["tint"], mats["white"]
    dark = mats["dark"]
    P = "arm_pal1_"
    # ---------- cabeça ----------
    c = Vector(base["head_c"])
    r = b["head"]
    head = [_shell(P + "head_helm", c, r * 1.16, 0.12, -0.62, -0.3, 0.035, t),
            box(P + "head_visor", (r * 1.2, 0.09, r * 0.62), c + Vector((0, -r * 1.02, -r * 0.42)), t, 0.04),
            box(P + "head_slit", (r * 0.14, 0.1, r * 0.66), c + Vector((0, -r * 1.08, -r * 0.4)), wh, 0.012),
            box(P + "head_brow", (r * 1.55, 0.05, 0.06), c + Vector((0, -r * 1.08, r * 0.14)), wh, 0.015),
            blade(P + "head_crest", c + Vector((0, -r * 0.95, r * 0.3)), c + Vector((0, -r * 0.1, r * 1.85)), r * 0.42, 0.09, t, (0, 1, 0)),
            blade(P + "head_crest_in", c + Vector((0, -r * 1.0, r * 0.4)), c + Vector((0, -r * 0.3, r * 1.55)), r * 0.16, 0.11, wh, (0, 1, 0))]
    for sx in (-1, 1):
        head.append(blade(P + "head_ear_%d" % sx, c + Vector((sx * r * 0.6, r * 0.05, r * 0.55)),
                          c + Vector((sx * r * 1.0, r * 0.25, r * 1.85)), r * 0.55, 0.08, t, (1, -0.35 * sx, 0)))
        head.append(blade(P + "head_ear_in_%d" % sx, c + Vector((sx * r * 0.66, r * 0.0, r * 0.75)),
                          c + Vector((sx * r * 0.94, r * 0.18, r * 1.6)), r * 0.2, 0.1, wh, (1, -0.35 * sx, 0)))
        head.append(blade(P + "head_spike_%d" % sx, c + Vector((sx * r * 1.08, -r * 0.2, r * 0.05)),
                          c + Vector((sx * r * 1.35, -r * 0.15, r * 0.2)), 0.07, 0.04, t, (0, 0, 1)))
    _rigid(head, rig, "head")
    # ---------- corpo: traje branco + placas ----------
    armor_piece(body, rig, P + "body_suit", "torso", wh, 0.012, 0.012, 0.05)
    armor_piece(body, rig, P + "body_legs", "legs", wh, 0.008, 0.012)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    chest = [box(P + "body_emblem", (0.15, 0.05, 0.08), (0, front, Z["chest"] + 0.06), t, 0.02),
             blade(P + "body_emblem_v_l", (-0.075, front - 0.005, Z["chest"] + 0.1), (0, front - 0.01, Z["chest"] - 0.04), 0.06, 0.05, t, (0, 1, 0)),
             blade(P + "body_emblem_v_r", (0.075, front - 0.005, Z["chest"] + 0.1), (0, front - 0.01, Z["chest"] - 0.04), 0.06, 0.05, t, (0, 1, 0)),
             ball(P + "body_gem", 0.022, (0, front - 0.035, Z["chest"] + 0.06), wh),
             box(P + "body_back", (0.17, 0.05, 0.12), (0, b["chest"] * d + 0.03, Z["chest"] + 0.02), t, 0.02),
             blade(P + "body_back_v", (0, b["chest"] * d + 0.06, Z["chest"] + 0.08), (0, b["chest"] * d + 0.07, Z["chest"] - 0.1), 0.09, 0.05, dark, (1, 0, 0)),
             box(P + "body_collar", (0.2, 0.17, 0.04), (0, 0, Z["neck"] - 0.01), wh, 0.015)]
    _rigid(chest, rig, "chest")
    belt = tube(P + "body_belt", (0, 0, Z["waist"] - 0.03), (0, 0, Z["waist"] + 0.03), b["waist"] * 1.14, b["waist"] * 1.14, mats["band"], 16)
    for v in belt.data.vertices:
        v.co.y *= d * 1.05
    _smooth(belt.data)
    transfer_weights(belt, body, rig)
    for s, sx in ((".R", -1), (".L", 1)):
        sh = Vector(j["shoulder" + s])
        pa = [box(P + "body_pauldron" + s.replace(".", "_"), (0.22, 0.25, 0.15), sh + Vector((sx * 0.05, 0, 0.03)), t, 0.035),
              box(P + "body_pauldron_rim" + s.replace(".", "_"), (0.23, 0.26, 0.04), sh + Vector((sx * 0.055, 0, -0.055)), wh, 0.014),
              box(P + "body_pauldron_top" + s.replace(".", "_"), (0.13, 0.16, 0.05), sh + Vector((sx * 0.04, 0, 0.12)), t, 0.018),
              box(P + "body_pauldron_stud" + s.replace(".", "_"), (0.05, 0.05, 0.05), sh + Vector((sx * 0.165, -0.06, 0.05)), wh, 0.01)]
        _rigid(pa, rig, "upper_arm" + s)
        hp = Vector(j["hip" + s])
        tas = [box(P + "body_tasset" + s.replace(".", "_"), (0.035, 0.13, 0.17), hp + Vector((sx * (b["thigh"] + 0.03), 0, -0.05)), t, 0.012),
               box(P + "body_tasset_rim" + s.replace(".", "_"), (0.03, 0.15, 0.19), hp + Vector((sx * (b["thigh"] + 0.015), 0, -0.05)), wh, 0.01)]
        _rigid(tas, rig, "thigh" + s)
    # ---------- manoplas ----------
    for s, sx in ((".R", -1), (".L", 1)):
        el, wr = Vector(j["elbow" + s]), Vector(j["wrist" + s])
        mid = el.lerp(wr, 0.55)
        g = [box(P + "gloves_cuff" + s.replace(".", "_"), (0.2, 0.2, 0.17), mid + Vector((sx * 0.015, 0, 0.01)), t, 0.035),
             tube(P + "gloves_band" + s.replace(".", "_"), wr + Vector((0, 0, 0.015)), wr + Vector((0, 0, 0.05)), 0.09, 0.09, wh, 12),
             box(P + "gloves_plate" + s.replace(".", "_"), (0.06, 0.13, 0.11), mid + Vector((sx * 0.11, 0, 0.02)), wh, 0.018),
             box(P + "gloves_top" + s.replace(".", "_"), (0.14, 0.15, 0.04), el.lerp(wr, 0.15) + Vector((sx * 0.01, 0, 0.0)), t, 0.015)]
        _rigid(g, rig, "forearm" + s)
        fist = ball(P + "gloves_fist" + s.replace(".", "_"), b["hand"] * 1.45, hand_center(base, s), t, (1, 1, 1.1))
        _rigid([fist], rig, "hand" + s)
    # ---------- botas e joelheiras ----------
    armor_piece(body, rig, P + "boots_shell", "boots", t, 0.026, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        kn, an = Vector(j["knee" + s]), Vector(j["ankle" + s])
        k = [box(P + "boots_knee" + s.replace(".", "_"), (0.18, 0.09, 0.14), kn + Vector((0, -0.08, 0.01)), t, 0.03),
             box(P + "boots_knee_rim" + s.replace(".", "_"), (0.19, 0.08, 0.035), kn + Vector((0, -0.085, -0.07)), wh, 0.012),
             box(P + "boots_knee_side" + s.replace(".", "_"), (0.04, 0.15, 0.13), kn + Vector((sx * 0.085, 0, 0.01)), t, 0.012),
             box(P + "boots_cuff" + s.replace(".", "_"), (0.14, 0.15, 0.04), an + Vector((0, 0, 0.07)), t, 0.012)]
        _rigid(k, rig, "shin" + s)


SET_STYLES = {"pal1": kit_set_pal1}
SET_WEAPONS = {}
# Estilos que vão no kit EXTRA da classe (kit_<classe>_<sexo>_a2.glb, build_kit_a2), fora do kit principal: o jogo só o
# carrega quando uma peça dessas é vestida (KitModel). Hoje: armaduras do Ato II do Paladino (o kit dele está no teto de malhas).
A2_STYLES = {}
import paladin_sets as _paladin_sets      # demais conjuntos do Paladino (construtor paramétrico)
_paladin_sets.register(sys.modules[__name__])
_paladin_sets.register_a2(sys.modules[__name__])
import berserker_sets as _berserker_sets  # conjuntos e machados do Berserker
_berserker_sets.register(sys.modules[__name__])
import bishop_sets as _bishop_sets        # conjuntos, maças, escudos e cetros do Bispo
_bishop_sets.register(sys.modules[__name__])
import druid_sets as _druid_sets          # conjuntos, cajados e maças do Druida (formas: druid_sets.build_forms)
_druid_sets.register(sys.modules[__name__])
import ranger_sets as _ranger_sets        # conjuntos, arcos e mosquetes do Ranger
_ranger_sets.register(sys.modules[__name__])
import assassin_sets as _assassin_sets    # conjuntos, adagas e espadas do Assassino
_assassin_sets.register(sys.modules[__name__])
import elementalist_sets as _elementalist_sets    # conjuntos e cajados do Elementalista
_elementalist_sets.register(sys.modules[__name__])
import necromancer_sets as _necromancer_sets      # conjuntos e foices do Necromancer
_necromancer_sets.register(sys.modules[__name__])
# Ato III (nível 50, tema Lumeria): estilos <pre>_<b>50 de ACT3_SETS de cada <classe>_sets.py, TODOS no kit extra
# kit_<classe>_<sexo>_a3.glb (build_kit_a3); o kit principal não ganha malha. fn(base, mats), 1 malha por slot.
A3_STYLES = {}
for _m in (_paladin_sets, _berserker_sets, _bishop_sets, _druid_sets, _ranger_sets, _assassin_sets, _elementalist_sets, _necromancer_sets):
    for _st, _fn in getattr(_m, "ACT3_SETS", {}).items():
        A3_STYLES[_st] = (lambda st, f: (lambda base, mats: (f(sys.modules[__name__], base, mats, st), _paladin_sets.join_slots("arm_%s_" % st))))(_st, _fn)
# Ato V (nível 60, "a última armadura da aliança", design/gdd/ato5-conjuntos-60.md): estilos <pre>_<b>60 de ACT5_SETS de cada
# <classe>_sets.py, no kit extra kit_<classe>_<sexo>_a5.glb (build_kit_a5); motivos em concordia_kit.py. fn(base, mats), 1 malha por slot.
A5_STYLES = {}
for _m in (_paladin_sets, _berserker_sets, _bishop_sets, _druid_sets, _ranger_sets, _assassin_sets, _elementalist_sets, _necromancer_sets):
    for _st, _fn in getattr(_m, "ACT5_SETS", {}).items():
        A5_STYLES[_st] = (lambda st, f: (lambda base, mats: (f(sys.modules[__name__], base, mats, st), _paladin_sets.join_slots("arm_%s_" % st))))(_st, _fn)
# Ato IV (nível 55, "o Enxame Vivo"; pedido do jogador 2026-12-14): estilos <pre>_<b>55 de ACT4_SETS de cada <classe>_sets.py,
# no kit extra kit_<classe>_<sexo>_a4.glb (build_kit_a4). Build sem entrada no 55 veste a malha do 50 na cor do 55.
A4_STYLES = {}
for _m in (_paladin_sets, _berserker_sets, _bishop_sets, _druid_sets, _ranger_sets, _assassin_sets, _elementalist_sets, _necromancer_sets):
    for _st, _fn in getattr(_m, "ACT4_SETS", {}).items():
        A4_STYLES[_st] = (lambda st, f: (lambda base, mats: (f(sys.modules[__name__], base, mats, st), _paladin_sets.join_slots("arm_%s_" % st))))(_st, _fn)
ADDON_STYLES = {"_a2": A2_STYLES, "_a3": A3_STYLES, "_a4": A4_STYLES, "_a5": A5_STYLES}          # sufixo do arquivo -> estilos (KitModel.ADDON_SUFFIXES)
# Onda 4: armas despertas do nível 50 (wpn_main_<tipo>_<estilo> / wpn_off_<tipo>_<estilo>) também no kit extra _a3.
# ACT3_WEAPONS de cada <classe>_sets.py = {chave que começa pelo estilo: fn(ck, base, mats)}; o kit principal não muda.
A3_WEAPONS = {}
for _m in (_paladin_sets, _berserker_sets, _bishop_sets, _druid_sets, _ranger_sets, _assassin_sets, _elementalist_sets, _necromancer_sets):
    for _k, _fn in getattr(_m, "ACT3_WEAPONS", {}).items():
        A3_WEAPONS[_k] = (lambda f: (lambda base, mats: f(sys.modules[__name__], base, mats)))(_fn)
ADDON_WEAPONS = {"_a3": A3_WEAPONS}                           # sufixo do arquivo -> armas do kit extra


# Kit por classe: corpo + peças comuns + só os conjuntos/armas/escudos da classe. O kit_<male|female> genérico (NPCs) não
# leva nada de conjunto. Cada boneco instancia o kit inteiro, então o tamanho do kit é o custo de GPU por personagem.
CLASS_BODY = {"paladin": "male", "berserker": "male", "bishop": "female", "druid": "female", "ranger": "female",
              "assassin": "male", "elementalist": "female", "necromancer": "male"}
# Armas comuns no kit da classe: só as que ela empunha (as classes com muitos conjuntos estouram as 200 malhas).
# Classe fora daqui leva todas (KIT_MAIN / KIT_OFF).
CLASS_WEAPONS = {"paladin": (["sword", "sword2h", "mace", "mace2h"], ["shield"]), "bishop": (["scepter", "mace"], ["shield"]),
                 "ranger": (["bow", "rifle", "spear"], []), "berserker": (["axe", "axe2h", "claw"], ["axe", "claw"]),
                 "assassin": (["dagger", "sword"], ["dagger", "sword", "pistol"])}
CLASS_PREFIX = {"paladin": "pal", "berserker": "ber", "bishop": "bis", "druid": "dru", "ranger": "ran", "assassin": "ass", "elementalist": "ele", "necromancer": "nec"}        # prefixo dos estilos de conjunto de cada classe
SHIELD_CLASSES = ("paladin", "bishop")                       # só eles empunham escudo


def style_class(key):
    """Classe dona de um estilo/arma de conjunto (pelo prefixo), ou None se for peça comum."""
    for cid, pre in CLASS_PREFIX.items():
        if key.startswith(pre):
            return cid
    return None


def join_style_slots(prefix):
    """Junta as peças de cada slot (prefix + <slot>_*) numa malha só, mantendo os pesos por bone."""
    for slot in ("head", "body", "legs", "gloves", "boots"):
        objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("%s%s_" % (prefix, slot))]
        if len(objs) < 2:
            continue
        with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()
        objs[0].name = "%s%s_all" % (prefix, slot)


def build_kit(sex, out_dir=None, class_id=None):
    """Monta um kit (corpo + peças + armas + animações). class_id: kit da classe (com os conjuntos dela); None = genérico.
    Exporta kit_<classe>.glb (ou kit_<sexo>.glb) se out_dir."""
    import os
    clear()
    base = build_base("base", sex, 0.0, KIT_HAIR, "hair")
    base["player_kit"] = True             # escudo sem estilo também vai rente ao antebraço (kit_weapon -> kit_shield)
    if class_id in ARROW_CLASSES:
        add_arrow_bone(base)                  # flecha na mão da corda (attach_arrow solda a malha em cada arco)
    import looks                          # cabelos, barbas e olhos da criação de personagem
    looks.build_looks(sys.modules[__name__], base, looks.KIT_LOOKS)      # "legacy" = os de sempre no kit; "none" = só no kit_looks
    mats = _kit_mats()
    for style, slots in KIT_STYLES.items():
        for slot, plist in slots.items():
            for part, opt in plist:
                kit_piece(base, style, slot, part, opt, mats)
        if style != "cape":
            kit_head(base, style, mats)
        join_style_slots("arm_%s_" % style)       # armadura comum: 1 malha por slot (o jogo liga por slot)
    for key, fn in SET_STYLES.items():
        if class_id is not None and style_class(key) == class_id:
            fn(base, mats)
    mains, offs = CLASS_WEAPONS.get(class_id, (KIT_MAIN, KIT_OFF)) if class_id else (KIT_MAIN, KIT_OFF)
    for t in mains:
        kit_weapon(base, t, "main", mats)
    for t in offs:
        kit_weapon(base, t, "off", mats)
    for key, fn in SET_WEAPONS.items():      # armas próprias dos conjuntos (wpn_main_<tipo>_<estilo>)
        if class_id is not None and style_class(key) == class_id:
            fn(base, mats)
    import shield_kit
    if class_id in SHIELD_CLASSES:
        add_shield_tip(base["rig"])           # ponta do escudo que encolhe no chão (skin_shield_tip)
        for style in shield_kit.FAMILIES:
            if style_class(style) in (None, class_id):
                kit_shield(base, style, "wpn_off_shield_" + style, mats)
    animate(base["rig"], "all")
    animate_combat(base["rig"])
    animate_v3(base["rig"])
    if class_id in SHIELD_CLASSES:
        animate_tall_shield(base["rig"])      # corrida e guarda dos escudos altos (shield_kit.TALL)
    if class_id in CHAIN_CLASSES:
        animate_crusader(base["rig"], sex)    # sequência de duas mãos do Golpe do Cruzado (atk_2h_chain_a/b/c)
    animate_archetypes(base["rig"], sex, class_id)   # pacote C2: gestos por arquétipo (C2_CLASSES)
    animate_wave2(base["rig"], sex, class_id)        # onda 2 da auditoria de golpes (arco, machados, duas mãos)
    animate_wave3(base["rig"], sex, class_id)        # onda 3: giro, morte, coice do mosquete, ceifada curta, martelada no chão
    animate_wave5(base["rig"], sex, class_id)        # onda 5: soco-rasgo das garras (Berserker Punhos)
    animate_titan(base["rig"], sex, class_id)        # Empunhadura de Titã: golpes e guarda do par de machados de 2 mãos (Berserker)
    animate_deploy(base["rig"], class_id)            # Torreta de Campo: ajoelha e crava (deploy_turret, só o Ranger)
    apply_stance(base["rig"], class_id)             # onda 5: postura da classe nos golpes (STANCE), antes da folga do chão
    clear_weapons(base["rig"], class_id)  # golpes de cima cravavam a ponta no chão (espada -0,2 m, montante -0,5 m, lança -0,9 m)
    clear_bows(base["rig"], class_id)     # Mergulho (cast_target do Ranger): o arco não arrasta no chão atrás do corpo
    clear_titan(base["rig"], class_id)    # ... e o machado esquerdo do par (espelho do direito, só medido)
    # Godot não aceita "." em nome de nó
    for o in bpy.context.scene.objects:
        if "." in o.name:
            o.name = o.name.replace(".", "_")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        export_glb(base["rig"], os.path.join(out_dir, ("kit_%s_%s.glb" % (class_id, sex)) if class_id else "kit_%s.glb" % sex))
    return base


def addon_classes(suffix="_a2"):
    """Classes com kit extra desse sufixo (alguma entrada em ADDON_STYLES[suffix])."""
    return [cid for cid in CLASS_BODY if any(style_class(k) == cid for k in ADDON_STYLES[suffix])]


def a2_classes():
    """Classes com kit extra (alguma entrada em A2_STYLES)."""
    return addon_classes("_a2")


def build_kit_addon(sex, out_dir=None, class_id=None, suffix="_a2", only_styles=None):
    """Kit extra da classe: só as malhas arm_<estilo>_<slot>_all de ADDON_STYLES[suffix], presas ao MESMO esqueleto do kit
    principal (mesmos ossos, na mesma ordem: o jogo funde as peças dos dois arquivos numa malha só). Sem corpo, sem armas,
    sem clipes. Exporta kit_<classe>_<sexo><suffix>.glb se out_dir. only_styles = só esses estilos (prévia; não exporte assim)."""
    import os
    clear()
    base = build_base("base", sex, 0.0, KIT_HAIR, "hair")
    base["player_kit"] = True
    if class_id in ARROW_CLASSES:
        add_arrow_bone(base)                  # mesmo osso extra (e na mesma posição da lista) do kit principal
    mats = _kit_mats()
    for key, fn in ADDON_STYLES[suffix].items():
        if style_class(key) == class_id and (only_styles is None or key in only_styles):
            fn(base, mats)
    for key, fn in ADDON_WEAPONS.get(suffix, {}).items():     # armas do kit extra (onda 4): chave = <estilo>_<...>
        if style_class(key) == class_id and (only_styles is None or any(key.startswith(st) for st in only_styles)):
            fn(base, mats)
    if class_id in SHIELD_CLASSES:
        add_shield_tip(base["rig"])           # mesmo osso extra (e na mesma posição da lista) do kit principal
    rig = base["rig"]
    keep = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("arm_")]
    keep += [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("wpn_")]      # armas do kit extra
    for o in keep:
        if "." in o.name:
            o.name = o.name.replace(".", "_")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "kit_%s_%s%s.glb" % (class_id, sex, suffix))
        deselect_everything()
        rig.hide_set(False)
        rig.select_set(True)
        for o in keep:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=False,
                                  export_animations=False, export_yup=True, export_materials="EXPORT", export_skins=True)
        print("exported", path, len(keep), "malhas")
    return base


def build_kit_a2(sex, out_dir=None, class_id=None):
    """Kit extra do Ato II (kit_<classe>_<sexo>_a2.glb): ver build_kit_addon."""
    return build_kit_addon(sex, out_dir, class_id, "_a2")


def build_kit_a3(sex, out_dir=None, class_id=None):
    """Kit extra do Ato III, nível 50 (kit_<classe>_<sexo>_a3.glb): ver build_kit_addon."""
    return build_kit_addon(sex, out_dir, class_id, "_a3")


def build_kits_addon(out_dir, only=None, suffix="_a2"):
    """Kits extras (kit_<classe>_<sexo><suffix>.glb) das classes de addon_classes(suffix). only = lista de classes."""
    for cid in addon_classes(suffix):
        if only is None or cid in only:
            for sex in ("male", "female"):
                build_kit_addon(sex, out_dir, cid, suffix)
    print("%s kits done" % suffix.strip("_"))


def build_kits_a2(out_dir, only=None):
    build_kits_addon(out_dir, only, "_a2")


def build_kits_a3(out_dir, only=None):
    build_kits_addon(out_dir, only, "_a3")


def build_kit_a4(sex, out_dir=None, class_id=None):
    """Kit extra do Ato IV, nível 55 (kit_<classe>_<sexo>_a4.glb): ver build_kit_addon."""
    return build_kit_addon(sex, out_dir, class_id, "_a4")


def build_kits_a4(out_dir, only=None):
    build_kits_addon(out_dir, only, "_a4")


def build_kit_a5(sex, out_dir=None, class_id=None):
    """Kit extra do Ato V, nível 60 (kit_<classe>_<sexo>_a5.glb): ver build_kit_addon."""
    return build_kit_addon(sex, out_dir, class_id, "_a5")


def build_kits_a5(out_dir, only=None):
    build_kits_addon(out_dir, only, "_a5")


def build_kit_looks(sex, out_dir=None):
    """Arquivo de aparência (kit_looks_<sexo>.glb): todos os cabelos, barbas, olhos, sobrancelhas, bocas e marcas no esqueleto
    do kit, sem corpo nem clipes (looks.build_looks_kit; GDD aparencia-ampliada §3.7)."""
    import looks
    return looks.build_looks_kit(sys.modules[__name__], sex, out_dir)


def build_kits_looks(out_dir):
    for sex in ("male", "female"):
        build_kit_looks(sex, out_dir)
    print("looks kits done")


def build_kits(out_dir, only=None):
    """Kits genéricos (NPCs) e um por classe. only = lista de classes (e/ou "male"/"female") para refazer só essas;
    "looks" em only (ou only None) refaz também os arquivos de aparência kit_looks_<sexo>.glb."""
    if only is None or "looks" in only:
        build_kits_looks(out_dir)
    for sex in ("male", "female"):
        if only is None or sex in only:
            build_kit(sex, out_dir)
    for cid in CLASS_BODY:                    # cada classe nos dois sexos (escolha na criação)
        if only is None or cid in only:
            for sex in ("male", "female"):
                build_kit(sex, out_dir, cid)
    build_kits_a2(out_dir, only)              # kits extras (Ato II do Paladino)
    build_kits_a3(out_dir, only)              # kits extras do nível 50 (Ato III, todas as classes)
    build_kits_a4(out_dir, only)              # kits extras do nível 55 (Ato IV)
    build_kits_a5(out_dir, only)              # kits extras do nível 60 (Ato V)
    print("kits done")
