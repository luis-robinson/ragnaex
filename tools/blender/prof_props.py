"""Props das Profissões (GDD design/gdd/profissoes.md: Pesca, Mineração, Lapidação, Cozinha). Tamanho real, 1 u = 1 m,
frente = -Y. Cada um sai como UMA malha (prop_kit.export_scene) em assets/models/prop_<nome>.glb.

Na mão (origem na EMPUNHADURA, +Z ao longo do cabo, como mount_props.pal_lance; o jogo prende no osso da mão direita):
    fishing_rod   Vara de pescar de 1,6 m (-0,18 .. +1,42): cabo de cortiça, molinete e passadores do lado -Y (o de baixo
                  quando a vara aponta para a frente), ponta levemente curvada para -Y. `tint` = a vara (tier), `tint2` = amarras
                  e carretel. A linha é do jogo: sai da ponta, ROD_TIP.
    pickaxe       Picareta de uma mão no tamanho do machado comum (axe_kit: cabo 0,54 acima / 0,13 abaixo da mão, raio 0,025):
                  cabeça no plano YZ, bico principal para -Y (a frente do boneco, como o fio do machado), cinzel curto para +Y.
                  `tint` = cabeça (tier), `tint2` = cintas; as pontas são aço claro fixo (lê "ferramenta" de longe).
    Eixo das armas do kit em repouso, no espaço do boneco: +Z local -> (0, -0.55, 0.83), -Y local -> frente/baixo.

No chão (origem no centro do chão, z = 0):
    bobber              Boia vermelha/branca; origem NA LINHA D'ÁGUA (vermelho e um anel branco acima, o resto do branco abaixo).
    vein_<tipo>         Veio de minério (copper, iron, silver, mithril, adamantite, aurora): monte de pedra de ~1,2 m com
                        faixas de minério pintadas nas faces (`tint`) e cristais/pepitas saindo (`tint`/`tint2`), uma forma de
                        cristal por tipo. As cores do tipo já vão no arquivo; o jogo pode repintar `tint`/`tint2`.
    vein_<tipo>_rich    Veio rico do tipo: mesma pedra, cristais maiores acesos (`glow_ore`) e lascas acesas no pé.
    vein_rich           Veio rico genérico (ouro claro): para repintar `tint`/`tint2`/`glow_ore` por dados.
    vein_empty          Veio esgotado: só a pedra, com as faixas escuras e cascalho.
    gem_<tipo>          Pedra bruta (ruby, sapphire, emerald, topaz, amethyst, diamond): cristais de ~0,3 m numa lasca de
                        rocha, um hábito por gema. `tint` = gema, `tint2` = facetas claras.
    lapidary_bench      Bancada do Lapidário (2,0 x 0,8 m, tampo a 0,86): rebolo com manivela, lupa de braço, bandejas de
                        gemas, gavetas, lamparina. O freguês fica do lado -Y, o NPC do lado +Y. `tint` = pano da bancada.
    cooking_station     Posto do Cozinheiro (~1,9 x 1,3 m): fogueira com tripé e panela, espetos de peixe e mesinha de
                        preparo. `tint` = caldo e pano; brasas `glow_brasa`, chama `glow_brasa_chama`.

    import prop_kit; prop_kit.build_all(out, only=set(prof_props.BUILDERS))
Prévia sem janela: tools/blender/prof_props_preview.py.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import chibi_kit as ck

V = Vector

ROD_BACK = 0.18          # da empunhadura ao pomo
ROD_FRONT = 1.42         # da empunhadura à ponta
ROD_BEND = 0.07          # quanto a ponta cai para -Y
ROD_TIP = (0.0, -ROD_BEND, ROD_FRONT)      # de onde sai a linha (no espaço do prop)
BOB_RISE = 0.045         # centro do bojo da boia acima da linha d'água (origem): sobra um anel branco fora da água
PICK_SHAFT = 0.54        # cabo acima da mão (axe_kit, machado de uma mão)
PICK_BUTT = 0.13         # cabo abaixo da mão
PICK_R = 0.025

# tipo -> cor do minério, cor clara, cor acesa (veio rico), forma do cristal, semente da pedra
ORES = {
    "copper": dict(col=(0.86, 0.47, 0.26), col2=(0.42, 0.74, 0.64), glow=(1.0, 0.55, 0.25), style="nugget", seed=11),
    "iron": dict(col=(0.27, 0.33, 0.50), col2=(0.78, 0.42, 0.26), glow=(0.65, 0.75, 0.95), style="cube", seed=23),
    "silver": dict(col=(0.94, 0.96, 1.0), col2=(0.50, 0.68, 1.0), glow=(0.85, 0.92, 1.0), style="plate", seed=37),
    "mithril": dict(col=(0.36, 0.80, 0.86), col2=(0.78, 0.97, 1.0), glow=(0.40, 0.95, 1.0), style="prism", seed=41),
    "adamantite": dict(col=(0.44, 0.30, 0.70), col2=(0.76, 0.58, 0.96), glow=(0.66, 0.42, 1.0), style="spike", seed=53),
    "aurora": dict(col=(1.0, 0.78, 0.42), col2=(1.0, 0.62, 0.76), glow=(1.0, 0.82, 0.5), style="bipyr", seed=67),
}
RICH_GENERIC = dict(col=(0.95, 0.8, 0.4), col2=(1.0, 0.93, 0.7), glow=(1.0, 0.85, 0.45), style="prism", seed=5)
GEMS = {
    "ruby": dict(col=(0.88, 0.18, 0.30), col2=(1.0, 0.55, 0.60), habit="stub"),
    "sapphire": dict(col=(0.22, 0.42, 0.92), col2=(0.60, 0.78, 1.0), habit="bipyr"),
    "emerald": dict(col=(0.20, 0.76, 0.42), col2=(0.62, 0.96, 0.70), habit="long"),
    "topaz": dict(col=(1.0, 0.70, 0.22), col2=(1.0, 0.90, 0.58), habit="wedge"),
    "amethyst": dict(col=(0.62, 0.38, 0.88), col2=(0.86, 0.72, 1.0), habit="cluster"),
    "diamond": dict(col=(0.66, 0.90, 1.0), col2=(1.0, 1.0, 1.0), habit="octa"),
}
GLOW_E = 2.0


# ---------------------------------------------------------------------------
# ajudantes
# ---------------------------------------------------------------------------
def _m(name, color, rough=0.85, emission=0.0):
    """Material com a cor posta SEMPRE (ck.mat devolve o que já existe: `tint` mudaria de dono entre um veio e outro)."""
    m = ck.mat(name, color, rough, emission)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    k = 0.45 if emission > 0 else 0.0       # só a cor da viewport (prévia no Workbench): o aceso aparece mais claro
    m.diffuse_color = (*[c + (1.0 - c) * k for c in color], 1.0)
    return m


def _mats():
    return {"wood": _m("p_wood", (0.55, 0.38, 0.24)), "wood_d": _m("p_wood_d", (0.36, 0.24, 0.16)),
            "wood_l": _m("p_wood_l", (0.72, 0.55, 0.36)), "iron": _m("p_iron", (0.3, 0.3, 0.33), 0.5),
            "steel": _m("prof_steel", (0.80, 0.83, 0.88), 0.35), "brass": _m("prof_brass", (0.90, 0.72, 0.34), 0.4),
            "cork": _m("prof_cork", (0.84, 0.68, 0.46)), "leather": _m("prof_leather", (0.45, 0.28, 0.2)),
            "stone": _m("p_stone", (0.78, 0.75, 0.7)), "stone_d": _m("p_stone_d", (0.6, 0.58, 0.55)),
            "stone_l": _m("p_stone_l", (0.88, 0.85, 0.79)), "cloth_w": _m("p_cloth_w", (0.96, 0.92, 0.84)),
            "glass": _m("prof_glass", (0.62, 0.84, 0.95), 0.15)}


def _box(name, size, center, mat, bevel=0.015, rot=None):
    o = ck.box(name, size, (0, 0, 0), mat, bevel)
    R = rot.to_4x4() if rot is not None else Matrix.Identity(4)
    for v in o.data.vertices:
        v.co = R @ v.co + V(center)
    return o


def _along(name, a, b, size, mat, bevel=0.01, side=(1, 0, 0)):
    """Caixa de a até b (seção size = (largura em `side`, espessura))."""
    a, b = V(a), V(b)
    z = (b - a).normalized()
    x = (V(side) - z * V(side).dot(z)).normalized()
    y = z.cross(x)
    R = Matrix((x, y, z)).transposed()
    return _box(name, (size[0], size[1], (b - a).length), (a + b) * 0.5, mat, bevel, R)


def _frame(axis):
    z = V(axis).normalized()
    x = z.orthogonal().normalized()
    return x, z.cross(x), z


def _crystal(name, base, axis, r, h, tip, sides, mat, twist=0.0, r_top=None, sink=0.06):
    """Cristal/prisma facetado: anel na base (afundado `sink`), anel em h (raio r_top) e ponta em h + tip (0 = topo chato)."""
    x, y, z = _frame(axis)
    base = V(base)
    r_top = r if r_top is None else r_top
    bm = bmesh.new()
    lo = [bm.verts.new(base - z * sink + (x * math.cos(twist + i * math.tau / sides) + y * math.sin(twist + i * math.tau / sides)) * r * 0.85) for i in range(sides)]
    hi = [bm.verts.new(base + z * h + (x * math.cos(twist + i * math.tau / sides) + y * math.sin(twist + i * math.tau / sides)) * r_top) for i in range(sides)]
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(lo)))
    if tip > 0:
        top = bm.verts.new(base + z * (h + tip))
        for i in range(sides):
            bm.faces.new((hi[i], hi[(i + 1) % sides], top))
    else:
        bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return ck.mesh_from(name, bm, mat)


def _hull(name, pts, mat, cuts=0):
    """Pedra facetada: casco convexo dos pontos (faces planas). cuts > 0 divide as faces (faixas de minério mais finas)."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    junk = list({e for e in res.get("geom_interior", []) + res.get("geom_unused", []) if isinstance(e, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context="VERTS")
    if cuts:
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return ck.mesh_from(name, bm, mat)


def _lump(name, rnd, c, r, mat, n=9, squash=1.0):
    """Pepita/cascalho: casco de pontos sorteados num elipsoide."""
    pts = []
    for _ in range(n):
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        d = d.normalized() * rnd.uniform(0.7, 1.0) if d.length > 1e-4 else V((0, 0, 1))
        pts.append(V(c) + V((d.x * r, d.y * r, d.z * r * squash)))
    return _hull(name, pts, mat)


def _rock_pts(rnd, c, R, H):
    """Pontos de um bloco de pedra de pé firme (base chata em z = 0), ombro largo e topo torto."""
    lean = (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1))
    pts = []
    for z, r, n in ((0.0, 1.0, 7), (0.22, 1.05, 6), (0.62, 0.86, 5), (0.9, 0.55, 5), (1.0, 0.22, 3)):
        a0 = rnd.uniform(0, math.tau)
        for i in range(n):
            a = a0 + (i + rnd.uniform(-0.25, 0.25)) * math.tau / n
            rr = R * r * rnd.uniform(0.78, 1.0)
            zz = 0.0 if z == 0.0 else H * (z + rnd.uniform(-0.05, 0.05))
            pts.append((c[0] + math.cos(a) * rr + lean[0] * z * H, c[1] + math.sin(a) * rr + lean[1] * z * H, zz))
    return pts


def _tree(obj):
    me = obj.data
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def _cast(trees, origin, direction):
    best = None
    for t in trees:
        hit = t.ray_cast(V(origin), V(direction).normalized())
        if hit[0] is not None and (best is None or hit[3] < best[3]):
            best = hit
    return best


# ---------------------------------------------------------------------------
# na mão
# ---------------------------------------------------------------------------
def fishing_rod(_m_=None):
    m = _mats()
    tint = _m("tint", (0.45, 0.62, 0.36), 0.6)
    tint2 = _m("tint2", (0.92, 0.78, 0.4), 0.6)
    parts = [ck.ball("pommel", 0.03, (0, 0, -ROD_BACK), m["wood_d"], (1, 1, 0.8)),
             ck.tube("cork_lo", (0, 0, -ROD_BACK + 0.01), (0, 0, 0.115), 0.026, 0.024, m["cork"], 8),
             ck.tube("cork_ring_a", (0, 0, -0.045), (0, 0, -0.03), 0.028, 0.028, m["wood_d"], 8),
             ck.tube("cork_ring_b", (0, 0, 0.1), (0, 0, 0.125), 0.03, 0.028, tint2, 8),
             # assento do molinete e cortiça de cima
             ck.tube("seat", (0, 0, 0.125), (0, 0, 0.27), 0.022, 0.022, m["iron"], 8),
             ck.tube("cork_hi", (0, 0, 0.27), (0, 0, 0.36), 0.027, 0.024, m["cork"], 8),
             ck.tube("cork_ring_c", (0, 0, 0.355), (0, 0, 0.375), 0.027, 0.025, tint2, 8)]
    # molinete: pé, tambor de eixo X do lado -Y, carretel de linha, manivela do lado +X
    ry = -0.075
    rz = 0.2
    parts += [_along("reel_foot", (0, -0.018, rz), (0, ry + 0.03, rz), (0.022, 0.03), m["iron"], 0.004),
              ck.tube("reel_drum", (-0.03, ry, rz), (0.03, ry, rz), 0.05, 0.05, m["brass"], 10),
              ck.tube("reel_spool", (-0.018, ry, rz), (0.018, ry, rz), 0.056, 0.056, tint2, 10),
              ck.tube("reel_hub", (0.03, ry, rz), (0.045, ry, rz), 0.016, 0.014, m["iron"], 6),
              _along("reel_arm", (0.046, ry - 0.036, rz + 0.012), (0.046, ry + 0.012, rz - 0.004), (0.012, 0.008), m["iron"], 0.002, (0, 0, 1)),
              ck.tube("reel_knob", (0.046, ry - 0.036, rz + 0.012), (0.075, ry - 0.036, rz + 0.012), 0.012, 0.014, m["wood_d"], 6)]
    # vara em 5 trechos, curvando para -Y até a ponta
    n = 5
    z0 = 0.37
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append(V((0, -ROD_BEND * t * t, z0 + (ROD_FRONT - z0) * t)))
    for k in range(n):
        r0 = 0.023 - 0.014 * k / n
        r1 = 0.023 - 0.014 * (k + 1) / n
        parts.append(ck.tube("blank%d" % k, pts[k], pts[k + 1], r0, r1, tint, 6))
    parts.append(ck.ball("tip", 0.015, ROD_TIP, tint2))
    # passadores: aro fino do lado -Y + amarra na cor de destaque
    for k, t in enumerate((0.16, 0.42, 0.66, 0.86)):
        c = V((0, -ROD_BEND * t * t, z0 + (ROD_FRONT - z0) * t))
        rr = 0.034 - 0.014 * t
        parts.append(ck.tube("wrap%d" % k, c - V((0, 0, 0.03)), c + V((0, 0, 0.03)), 0.027 - 0.014 * t, 0.026 - 0.014 * t, tint2, 6))
        parts.append(ck.tube("guide_leg%d" % k, c, c + V((0, -rr * 0.9, 0)), 0.005, 0.005, m["iron"], 4))
        ring = c + V((0, -rr * 1.7, 0))
        segs = 8
        for i in range(segs):
            a0, a1 = i * math.tau / segs, (i + 1) * math.tau / segs
            parts.append(ck.tube("guide%d_%d" % (k, i), ring + V((math.cos(a0), math.sin(a0), 0)) * rr, ring + V((math.cos(a1), math.sin(a1), 0)) * rr,
                                 0.005, 0.005, m["iron"], 4))
    for o in parts:
        ck._smooth(o.data)
    return parts


def pickaxe(_m_=None):
    m = _mats()
    tint = _m("tint", (0.42, 0.46, 0.56), 0.5)
    tint2 = _m("tint2", (0.9, 0.72, 0.34), 0.5)
    r = PICK_R
    zh = PICK_SHAFT - 0.06                    # centro da cabeça (como o machado: 6 cm abaixo do topo do cabo)
    smooth = [ck.tube("shaft", (0, 0, -PICK_BUTT), (0, 0, PICK_SHAFT), r * 1.08, r * 0.95, m["wood"], 8),
              ck.tube("butt", (0, 0, -PICK_BUTT - 0.045), (0, 0, -PICK_BUTT + 0.01), r * 1.7, r * 1.25, m["wood_d"], 8),
              ck.tube("grip", (0, 0, -0.078), (0, 0, 0.065), r * 1.22, r * 1.22, m["leather"], 8)]
    for z in (-0.078, 0.065):
        smooth.append(ck.tube("ring%d" % (z > 0), (0, 0, z - 0.012), (0, 0, z + 0.012), r * 1.5, r * 1.5, tint2, 8))
    for sg in (-1, 1):
        smooth.append(ck.tube("collar%d" % (sg > 0), (0, 0, zh + sg * 0.05 - 0.012), (0, 0, zh + sg * 0.05 + 0.012), r * 1.8, r * 1.8, tint2, 8))
    for o in smooth:
        ck._smooth(o.data)
    flat = [_box("eye", (0.085, 0.1, 0.085), (0, 0, zh), tint, 0.012)]

    def horn(name, pts, sizes, mats):
        out = []
        for k in range(len(pts) - 1):
            a, b = V(pts[k]), V(pts[k + 1])
            x = V((1, 0, 0))
            z = (b - a).normalized()
            y = z.cross(x)
            bm = bmesh.new()
            vs = []
            for p, (w, t) in ((a, sizes[k]), (b, sizes[k + 1])):
                vs.append([bm.verts.new(p + x * sx * w * 0.5 + y * sy * t * 0.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
            bm.faces.new(list(reversed(vs[0])))
            bm.faces.new(vs[1])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            out.append(ck.mesh_from("%s%d" % (name, k), bm, mats[k]))
        return out

    # bico principal (-Y): desce em arco e afina; último trecho em aço claro
    flat += horn("pick", [(0, -0.03, zh + 0.004), (0, -0.15, zh + 0.012), (0, -0.25, zh - 0.02), (0, -0.335, zh - 0.085)],
                 [(0.075, 0.07), (0.062, 0.058), (0.048, 0.044), (0.006, 0.006)], [tint, tint, m["steel"]])
    # cinzel de trás (+Y): mais curto, acaba numa lâmina deitada
    flat += horn("adze", [(0, 0.03, zh + 0.004), (0, 0.13, zh + 0.01), (0, 0.2, zh - 0.015), (0, 0.25, zh - 0.06)],
                 [(0.075, 0.07), (0.06, 0.054), (0.07, 0.034), (0.085, 0.006)], [tint, tint, m["steel"]])
    return smooth + flat


# ---------------------------------------------------------------------------
# pesca
# ---------------------------------------------------------------------------
def bobber(_m_=None):
    red = _m("prof_bob_red", (0.9, 0.2, 0.18), 0.5)
    white = _m("prof_bob_white", (0.97, 0.96, 0.92), 0.5)
    dark = _m("p_iron", (0.3, 0.3, 0.33), 0.5)
    body = ck.quad_sphere("body", 1.0, (0, 0, 0), cuts=3)
    body.data.materials.append(red)
    body.data.materials.append(white)
    for v in body.data.vertices:
        k = 1.25 if v.co.z > 0 else 1.0       # gota: mais alta em cima
        v.co = V((v.co.x * 0.062, v.co.y * 0.062, v.co.z * 0.062 * k + BOB_RISE))
    for p in body.data.polygons:
        p.material_index = 0 if p.center.z > BOB_RISE + 0.02 else 1
    parts = [body,
             ck.tube("stem", (0, 0, BOB_RISE + 0.07), (0, 0, BOB_RISE + 0.125), 0.009, 0.007, white, 6),
             ck.ball("stem_tip", 0.016, (0, 0, BOB_RISE + 0.132), red),
             ck.tube("keel", (0, 0, BOB_RISE - 0.06), (0, 0, BOB_RISE - 0.095), 0.012, 0.007, white, 6),
             ck.tube("eyelet", (0, 0, BOB_RISE - 0.095), (0, 0, BOB_RISE - 0.105), 0.009, 0.009, dark, 6)]
    for o in parts:
        ck._smooth(o.data)
    return parts


# ---------------------------------------------------------------------------
# mineração
# ---------------------------------------------------------------------------
def _ore_piece(name, rnd, style, base, axis, s, mat):
    """Um cristal/pepita do tipo, com o pé em `base`, saindo ao longo de `axis`. s = tamanho (m)."""
    base, axis = V(base), V(axis).normalized()
    if style == "nugget":
        return _lump(name, rnd, base + axis * s * 0.25, s * 0.62, mat, 10)
    if style == "cube":
        x, y, z = _frame(axis)
        R = Matrix((x, y, z)).transposed() @ Matrix.Rotation(rnd.uniform(0, 1.5), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.35, 0.35), 3, "X")
        return _box(name, (s * 0.85, s * 0.85, s * 0.85), base + axis * s * 0.22, mat, s * 0.06, R)
    if style == "plate":
        return _crystal(name, base, axis, s * 0.62, s * 0.3, s * 0.16, 5, mat, rnd.uniform(0, 6), s * 0.46, 0.05)
    if style == "prism":
        return _crystal(name, base, axis, s * 0.34, s * 0.95, s * 0.3, 6, mat, rnd.uniform(0, 6))
    if style == "spike":
        return _crystal(name, base, axis, s * 0.3, s * 0.35, s * 1.25, 4, mat, rnd.uniform(0, 6), s * 0.26)
    return _crystal(name, base, axis, s * 0.24, s * 0.5, s * 0.7, 5, mat, rnd.uniform(0, 6), s * 0.42)      # bipyr: alarga e fecha em ponta


def _vein(cfg, rich=False, empty=False):
    rnd = random.Random(cfg["seed"])
    rock = _m("prof_rock", (0.47, 0.44, 0.44), 0.95)
    rock_d = _m("prof_rock_d", (0.31, 0.30, 0.35), 0.95)
    rock_l = _m("prof_rock_l", (0.61, 0.58, 0.54), 0.95)
    tint = _m("tint", cfg["col"], 0.55)
    tint2 = _m("tint2", cfg["col2"], 0.45)
    glow = _m("glow_ore", cfg["glow"], 0.3, GLOW_E)
    # três blocos: o maior no meio, ombro baixo à esquerda/atrás, degrau à direita/frente (~1,2 m de largura)
    blocks = [((0.06, 0.04), 0.46, 0.66), ((-0.36, 0.14), 0.3, 0.4), ((0.3, -0.26), 0.27, 0.3)]
    rocks = []
    for i, (c, R, H) in enumerate(blocks):
        o = _hull("rock%d" % i, _rock_pts(rnd, c, R, H), rock, 1)
        o.data.materials.append(rock_l)
        o.data.materials.append(rock_d if empty else tint)
        o.data.materials.append(rock_d)
        rocks.append(o)
    # faixas de minério: faces da pedra entre dois planos inclinados (lê "veio" de cima); topo claro, pé escuro
    bands = []
    for _ in range(3):
        a = rnd.uniform(0, math.tau)
        n = V((math.cos(a), math.sin(a), rnd.uniform(-0.5, 0.5))).normalized()
        bands.append((n, rnd.uniform(-0.12, 0.2), rnd.uniform(0.045, 0.07)))
    for o in rocks:
        for p in o.data.polygons:
            c = p.center
            if p.normal.z > 0.62:
                p.material_index = 1
            elif c.z < 0.1 and p.normal.z < 0.3:
                p.material_index = 3
            if p.normal.z > -0.2 and c.z > 0.06 and any(abs(c.dot(n) - d) < w for n, d, w in bands):
                p.material_index = 2
    parts = list(rocks)
    for i in range(6):                        # cascalho no pé
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.5, 0.62)
        s = rnd.uniform(0.06, 0.11)
        parts.append(_lump("chip%d" % i, rnd, (math.cos(a) * d, math.sin(a) * d * 0.85, s * 0.5), s, rock_d if i % 2 else rock, 8, 0.8))
    if empty:
        return parts
    trees = [_tree(o) for o in rocks]
    style = cfg["style"]
    k = 0
    # cristais no topo (o que a câmera alta vê): raios de cima para baixo
    spots = [(0.06, 0.02), (-0.14, 0.18), (0.24, 0.12), (-0.36, 0.12), (0.3, -0.24), (0.0, -0.2), (-0.2, -0.08), (0.2, -0.05)]
    for i, (x, y) in enumerate(spots[:8 if rich else 6]):
        hit = _cast(trees, (x + rnd.uniform(-0.04, 0.04), y + rnd.uniform(-0.04, 0.04), 3.0), (0, 0, -1))
        if hit is None:
            continue
        axis = (hit[1] * 0.55 + V((0, 0, 1)) + V((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0))).normalized()
        s = rnd.uniform(0.13, 0.19) * (1.45 if rich and i < 4 else 1.0)
        mat = glow if rich and i < 5 else (tint2 if i % 3 == 1 else tint)
        parts.append(_ore_piece("ore_top%d" % k, rnd, style, hit[0], axis, s, mat))
        k += 1
    # cristais nos lados: raios para dentro, a meia altura
    for i in range(7 if rich else 5):
        a = i * math.tau / (7 if rich else 5) + rnd.uniform(-0.3, 0.3)
        z = rnd.uniform(0.12, 0.3)
        o3 = V((math.cos(a) * 2.0, math.sin(a) * 2.0, z))
        hit = _cast(trees, o3, V((0.0, 0.0, z)) - o3)
        if hit is None:
            continue
        axis = (hit[1] + V((0, 0, 0.7))).normalized()
        s = rnd.uniform(0.1, 0.15) * (1.3 if rich and i % 2 == 0 else 1.0)
        mat = glow if rich and i % 2 == 0 else (tint2 if i % 2 else tint)
        parts.append(_ore_piece("ore_side%d" % k, rnd, style, hit[0], axis, s, mat))
        k += 1
    if rich:                                  # lascas acesas no chão em volta
        for i in range(4):
            a = i * math.tau / 4 + rnd.uniform(0.2, 1.0)
            d = rnd.uniform(0.56, 0.68)
            parts.append(_crystal("shard%d" % i, (math.cos(a) * d, math.sin(a) * d * 0.85, 0.0),
                                  (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1), 0.045, 0.07, 0.11, 5, glow, rnd.uniform(0, 6), 0.05, 0.02))
    return parts


def _gem(cfg, seed):
    rnd = random.Random(seed)
    rock = _m("prof_rock", (0.47, 0.44, 0.44), 0.95)
    rock_d = _m("prof_rock_d", (0.31, 0.30, 0.35), 0.95)
    tint = _m("tint", cfg["col"], 0.3)
    tint2 = _m("tint2", cfg["col2"], 0.25)
    parts = [_hull("matrix", [(math.cos(a) * 0.15 * rnd.uniform(0.8, 1.0), math.sin(a) * 0.12 * rnd.uniform(0.8, 1.0), 0.0) for a in [i * math.tau / 7 for i in range(7)]]
                   + [(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.06, 0.06), rnd.uniform(0.06, 0.09)) for _ in range(5)], rock),
             _lump("chip", rnd, (0.13, -0.09, 0.025), 0.04, rock_d, 7, 0.8)]
    h = cfg["habit"]
    if h == "stub":           # rubi: prismas hexagonais curtos de topo chato
        for i, (x, y, s, mt) in enumerate(((0.0, 0.0, 0.1, tint), (-0.07, 0.03, 0.07, tint2), (0.07, -0.02, 0.06, tint))):
            parts.append(_crystal("g%d" % i, (x, y, 0.06), (x * 2.5, y * 2.5, 1), s * 0.8, s * 1.5, s * 0.25, 6, mt, i * 0.5, s * 0.7))
    elif h == "bipyr":        # safira: barril que fecha em ponta
        for i, (x, y, s, mt) in enumerate(((0.0, 0.0, 0.11, tint), (0.08, 0.03, 0.07, tint2), (-0.07, -0.03, 0.06, tint))):
            parts.append(_crystal("g%d" % i, (x, y, 0.05), (x * 3, y * 3, 1), s * 0.5, s * 1.1, s * 1.3, 6, mt, i * 0.4, s * 0.85))
    elif h == "long":         # esmeralda: colunas hexagonais compridas
        for i, (x, y, s, mt) in enumerate(((0.0, 0.0, 0.3, tint), (-0.06, 0.02, 0.2, tint2), (0.06, -0.03, 0.16, tint), (0.02, 0.06, 0.12, tint))):
            parts.append(_crystal("g%d" % i, (x, y, 0.05), (x * 4, y * 4, 1), 0.04, s, 0.02, 6, mt, i * 0.3))
    elif h == "wedge":        # topázio: prisma de 4 lados com ponta
        for i, (x, y, s, mt) in enumerate(((0.0, 0.0, 0.12, tint), (0.08, 0.0, 0.08, tint2), (-0.07, 0.04, 0.07, tint))):
            parts.append(_crystal("g%d" % i, (x, y, 0.05), (x * 3, y * 3, 1), s * 0.55, s * 1.4, s * 0.7, 4, mt, 0.4 + i * 0.6))
    elif h == "cluster":      # ametista: drusa de muitas pontas
        for i in range(8):
            a = i * math.tau / 7
            d = 0.0 if i == 0 else 0.075
            s = 0.11 if i == 0 else rnd.uniform(0.06, 0.09)
            parts.append(_crystal("g%d" % i, (math.cos(a) * d, math.sin(a) * d * 0.8, 0.05), (math.cos(a) * d * 6, math.sin(a) * d * 6, 1),
                                  s * 0.42, s * 0.9, s * 1.2, 6, tint2 if i % 3 == 1 else tint, i * 0.7))
    else:                     # diamante: octaedros
        for i, (x, y, s, mt) in enumerate(((0.0, 0.0, 0.11, tint), (0.09, 0.02, 0.07, tint2), (-0.08, -0.02, 0.06, tint))):
            parts.append(_crystal("g%d" % i, (x, y, 0.05), (x * 2, y * 2, 1), s * 0.25, s * 0.9, s * 1.0, 4, mt, i * 0.7, s * 0.9, 0.0))
    return parts


# ---------------------------------------------------------------------------
# bancada do Lapidário
# ---------------------------------------------------------------------------
def lapidary_bench(_m_=None):
    m = _mats()
    rnd = random.Random(3)
    tint = _m("tint", (0.35, 0.3, 0.6), 0.9)
    felt = _m("prof_felt", (0.22, 0.2, 0.3), 0.95)
    glow = _m("glow_lamparina", (1.0, 0.8, 0.45), 0.3, GLOW_E)
    W, D, T = 2.0, 0.8, 0.86
    parts = [_box("top", (W, D, 0.08), (0, 0, T - 0.04), m["wood_l"], 0.02),
             _box("apron_f", (W - 0.16, 0.05, 0.16), (0, -D * 0.5 + 0.09, T - 0.16), m["wood"], 0.01),
             _box("apron_b", (W - 0.16, 0.05, 0.16), (0, D * 0.5 - 0.09, T - 0.16), m["wood"], 0.01),
             _box("shelf", (W - 0.2, D - 0.2, 0.04), (0, 0, 0.2), m["wood"], 0.01),
             _box("back_rail", (W, 0.05, 0.12), (0, D * 0.5 - 0.025, T + 0.06), m["wood"], 0.012)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_box("leg%d%d" % (sx, sy), (0.1, 0.1, T - 0.08), (sx * (W * 0.5 - 0.08), sy * (D * 0.5 - 0.08), (T - 0.08) * 0.5), m["wood_d"], 0.015))
    # gaveteiro à esquerda, do lado do NPC (+Y): gavetas com puxador de latão
    parts.append(_box("drawers", (0.5, 0.5, 0.42), (-0.62, 0.06, T - 0.29), m["wood"], 0.015))
    for i in range(2):
        z = T - 0.19 - 0.2 * i
        for y, tag in ((-0.2, "f"), (0.32, "b")):
            parts.append(_box("drawer%d%s" % (i, tag), (0.42, 0.03, 0.16), (-0.62, y, z), m["wood_l"], 0.008))
            parts.append(ck.ball("pull%d%s" % (i, tag), 0.022, (-0.62, y + (-0.02 if tag == "f" else 0.02), z), m["brass"]))
    # pano da bancada (cor da capital) caindo na frente
    parts.append(_box("cloth", (0.86, D + 0.03, 0.014), (-0.12, 0, T + 0.007), tint, 0.004))
    parts.append(_box("cloth_drop", (0.86, 0.014, 0.2), (-0.12, -D * 0.5 - 0.012, T - 0.09), tint, 0.004))
    parts.append(_box("cloth_trim", (0.86, 0.018, 0.035), (-0.12, -D * 0.5 - 0.014, T - 0.17), m["brass"], 0.004))
    # bandejas de gemas sobre o pano: 6 cores (as do GDD) e uma bandeja de pedras brutas
    gem_cols = [GEMS[k]["col"] for k in ("ruby", "sapphire", "emerald", "topaz", "amethyst", "diamond")]
    gmats = [_m("prof_gem_%d" % i, c, 0.25) for i, c in enumerate(gem_cols)]
    tx, ty = -0.3, -0.12
    parts.append(_box("tray", (0.4, 0.3, 0.035), (tx, ty, T + 0.03), m["wood_d"], 0.008))
    parts.append(_box("tray_felt", (0.35, 0.25, 0.012), (tx, ty, T + 0.046), felt, 0.002))
    for i in range(6):
        gx = tx - 0.11 + 0.11 * (i % 3)
        gy = ty - 0.06 + 0.12 * (i // 3)
        parts.append(_crystal("gem%d" % i, (gx, gy, T + 0.05), (0, 0, 1), 0.02, 0.014, 0.03, 6, gmats[i], i * 0.4, 0.04, 0.0))
    parts.append(_box("tray2", (0.26, 0.2, 0.03), (0.14, 0.14, T + 0.028), m["wood_d"], 0.008))
    for i in range(5):
        parts.append(_lump("rough%d" % i, rnd, (0.14 + rnd.uniform(-0.08, 0.08), 0.14 + rnd.uniform(-0.05, 0.05), T + 0.065), rnd.uniform(0.028, 0.04),
                           gmats[(i * 2 + 1) % 6], 8))
    # lupa de braço: base de latão, braço em dois trechos, aro com vidro inclinado para o freguês
    lx, ly = 0.12, -0.14
    parts += [ck.tube("loupe_base", (lx, ly + 0.14, T + 0.014), (lx, ly + 0.14, T + 0.05), 0.07, 0.055, m["brass"], 10),
              ck.tube("loupe_arm_a", (lx, ly + 0.14, T + 0.05), (lx + 0.02, ly + 0.1, T + 0.34), 0.014, 0.012, m["iron"], 6),
              ck.ball("loupe_joint", 0.022, (lx + 0.02, ly + 0.1, T + 0.34), m["brass"]),
              ck.tube("loupe_arm_b", (lx + 0.02, ly + 0.1, T + 0.34), (lx, ly - 0.02, T + 0.3), 0.012, 0.01, m["iron"], 6)]
    lc = V((lx, ly - 0.12, T + 0.27))
    ln = V((0, -0.45, 1)).normalized()
    parts.append(ck.tube("loupe_rim", lc - ln * 0.012, lc + ln * 0.012, 0.115, 0.115, m["brass"], 12))
    parts.append(ck.tube("loupe_glass", lc - ln * 0.016, lc + ln * 0.016, 0.095, 0.095, m["glass"], 12))
    # rebolo à direita: cavalete, eixo em X, disco de pedra em pé, manivela e cocho d'água
    wx, wz, wr = 0.68, T + 0.3, 0.25
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_along("wheel_leg%d%d" % (sx, sy), (wx + sx * 0.14, sy * 0.2, T), (wx + sx * 0.14, sy * 0.03, wz + 0.03), (0.05, 0.045), m["wood_d"], 0.008))
    parts += [ck.tube("wheel_axle", (wx - 0.2, 0, wz), (wx + 0.22, 0, wz), 0.022, 0.022, m["iron"], 6),
              ck.tube("wheel", (wx - 0.045, 0, wz), (wx + 0.045, 0, wz), wr, wr, m["stone_l"], 14),
              ck.tube("wheel_face_a", (wx - 0.052, 0, wz), (wx - 0.045, 0, wz), wr * 0.72, wr * 0.72, m["stone"], 14),
              ck.tube("wheel_face_b", (wx + 0.045, 0, wz), (wx + 0.052, 0, wz), wr * 0.72, wr * 0.72, m["stone"], 14),
              ck.tube("wheel_hub_a", (wx - 0.065, 0, wz), (wx + 0.065, 0, wz), 0.06, 0.06, m["brass"], 8),
              _along("crank", (wx + 0.22, 0, wz), (wx + 0.22, -0.1, wz + 0.1), (0.022, 0.016), m["iron"], 0.004),
              ck.tube("crank_knob", (wx + 0.215, -0.1, wz + 0.1), (wx + 0.29, -0.1, wz + 0.1), 0.02, 0.022, m["wood_d"], 6),
              _box("trough", (0.2, 0.44, 0.07), (wx, 0, T + 0.035), m["wood_d"], 0.01),
              _box("trough_water", (0.15, 0.39, 0.01), (wx, 0, T + 0.068), _m("p_water", (0.45, 0.72, 0.92), 0.1, 0.3), 0.002)]
    # ferramentas: martelinho e pinça no pano, lamparina no canto esquerdo
    parts += [ck.tube("hammer_h", (-0.5, -0.27, T + 0.03), (-0.3, -0.31, T + 0.03), 0.012, 0.012, m["wood_d"], 5),
              _box("hammer_head", (0.035, 0.09, 0.04), (-0.3, -0.31, T + 0.035), m["iron"], 0.006),
              _along("tweezer_a", (0.0, -0.3, T + 0.022), (0.17, -0.27, T + 0.022), (0.012, 0.006), m["steel"], 0.002, (0, 0, 1)),
              _along("tweezer_b", (0.0, -0.3, T + 0.022), (0.17, -0.3, T + 0.022), (0.012, 0.006), m["steel"], 0.002, (0, 0, 1))]
    px, py = -0.82, 0.2
    parts += [ck.tube("lamp_base", (px, py, T), (px, py, T + 0.05), 0.07, 0.05, m["brass"], 8),
              ck.tube("lamp_body", (px, py, T + 0.05), (px, py, T + 0.13), 0.05, 0.06, m["brass"], 8),
              ck.tube("lamp_glass", (px, py, T + 0.13), (px, py, T + 0.27), 0.05, 0.035, glow, 8),
              ck.tube("lamp_cap", (px, py, T + 0.27), (px, py, T + 0.31), 0.045, 0.015, m["brass"], 8)]
    # banco do NPC atrás (+Y)
    sy = D * 0.5 + 0.38
    parts.append(ck.tube("stool_seat", (-0.1, sy, 0.46), (-0.1, sy, 0.52), 0.2, 0.2, m["wood"], 10))
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        parts.append(ck.tube("stool_leg%d" % i, (-0.1 + math.cos(a) * 0.1, sy + math.sin(a) * 0.1, 0.47), (-0.1 + math.cos(a) * 0.18, sy + math.sin(a) * 0.18, 0.0),
                             0.03, 0.025, m["wood_d"], 5))
    return parts


# ---------------------------------------------------------------------------
# posto do Cozinheiro
# ---------------------------------------------------------------------------
def _fish(name, c, yaw, s, body, belly, rot_axis=None):
    """Peixinho deitado (corpo em losango + rabo), comprimento s ao longo de X antes do giro."""
    out = [ck.ball(name + "_body", 1.0, (0, 0, 0), body, (s * 0.36, s * 0.14, s * 0.07)),
           ck.ball(name + "_belly", 1.0, (s * 0.04, 0, -s * 0.02), belly, (s * 0.27, s * 0.12, s * 0.06)),
           _crystal(name + "_tail", (-s * 0.3, 0, 0), (-1, 0, 0), s * 0.03, s * 0.16, 0.0, 4, body, math.pi / 4, s * 0.13, 0.0)]
    for v in out[2].data.vertices:           # rabo achatado
        v.co.z *= 0.35
    R = Matrix.Rotation(yaw, 4, "Z")
    if rot_axis is not None:
        R = rot_axis.to_4x4() @ R
    for o in out:
        for v in o.data.vertices:
            v.co = R @ v.co + V(c)
        ck._smooth(o.data)
    return out


def cooking_station(_m_=None):
    m = _mats()
    rnd = random.Random(9)
    tint = _m("tint", (0.86, 0.5, 0.26), 0.7)
    ember = _m("glow_brasa", (1.0, 0.42, 0.14), 0.4, GLOW_E)
    flame = _m("glow_brasa_chama", (1.0, 0.72, 0.28), 0.4, GLOW_E)
    fish_a = _m("prof_fish", (0.55, 0.72, 0.82), 0.5)
    fish_b = _m("prof_fish_belly", (0.93, 0.9, 0.82), 0.5)
    fish_c = _m("prof_fish_roast", (0.82, 0.55, 0.3), 0.7)
    green = _m("prof_herb", (0.45, 0.72, 0.36), 0.9)
    fx = -0.38                                 # fogueira à esquerda, mesa à direita
    parts = []
    for i in range(9):                         # anel de pedras
        a = i * math.tau / 9
        parts.append(_lump("stone%d" % i, rnd, (fx + math.cos(a) * 0.42, math.sin(a) * 0.42, 0.07), rnd.uniform(0.1, 0.13),
                           (m["stone"], m["stone_d"], m["stone_l"])[i % 3], 9, 0.8))
    parts.append(ck.tube("ash", (fx, 0, 0.0), (fx, 0, 0.03), 0.38, 0.36, _m("prof_ash", (0.3, 0.28, 0.28), 1.0), 10))
    for i in range(4):                         # lenha em estrela + brasas
        a = i * math.tau / 4 + 0.4
        parts.append(ck.tube("log%d" % i, (fx + math.cos(a) * 0.3, math.sin(a) * 0.3, 0.06), (fx - math.cos(a) * 0.05, -math.sin(a) * 0.05, 0.14), 0.055, 0.05, m["wood_d"], 6))
    parts.append(_lump("embers", rnd, (fx, 0, 0.08), 0.15, ember, 10, 0.5))
    for i, (dx, dy, h, r) in enumerate(((0, 0, 0.3, 0.1), (0.09, 0.05, 0.2, 0.065), (-0.08, -0.06, 0.22, 0.07), (0.02, -0.1, 0.16, 0.05))):
        parts.append(_crystal("flame%d" % i, (fx + dx, dy, 0.1), (dx * 0.3, dy * 0.3, 1), r, h * 0.3, h * 0.7, 5, flame if i else ember, i * 0.8, r * 0.8, 0.02))
    # tripé de ferro com gancho e corrente
    apex = V((fx, 0, 1.5))
    for i in range(3):
        a = i * math.tau / 3 + math.pi / 2
        parts.append(ck.tube("tripod%d" % i, (fx + math.cos(a) * 0.62, math.sin(a) * 0.62, 0.0), apex + V((math.cos(a) * 0.03, math.sin(a) * 0.03, 0.06)), 0.028, 0.022, m["iron"], 5))
    parts.append(ck.ball("tripod_knot", 0.05, apex, m["leather"]))
    parts.append(ck.tube("chain", apex, (fx, 0, 0.98), 0.012, 0.012, m["iron"], 4))
    # panela pendurada: bojo de ferro, borda, caldo (tint), alça em arco e concha
    pz = 0.66
    pot = ck.ball("pot", 1.0, (0, 0, 0), m["iron"], (0.3, 0.3, 0.24))
    for v in pot.data.vertices:
        v.co.z = min(v.co.z, 0.1)
        v.co += V((fx, 0, pz))
    parts += [pot,
              ck.tube("pot_rim", (fx, 0, pz + 0.09), (fx, 0, pz + 0.13), 0.285, 0.3, m["iron"], 12),
              ck.tube("stew", (fx, 0, pz + 0.1), (fx, 0, pz + 0.138), 0.262, 0.262, tint, 12)]
    for i in range(6):                         # alça: meio arco de lado a lado
        a0, a1 = math.pi * i / 6, math.pi * (i + 1) / 6
        parts.append(ck.tube("bail%d" % i, (fx + math.cos(a0) * 0.29, 0, pz + 0.11 + math.sin(a0) * 0.22), (fx + math.cos(a1) * 0.29, 0, pz + 0.11 + math.sin(a1) * 0.22),
                             0.012, 0.012, m["iron"], 4))
    for i, (dx, dy, mt) in enumerate(((0.08, 0.06, fish_b), (-0.1, 0.02, green), (0.0, -0.12, _m("prof_carrot", (0.95, 0.55, 0.25), 0.8)))):
        parts.append(ck.ball("bit%d" % i, 0.045, (fx + dx, dy, pz + 0.142), mt, (1, 1, 0.5)))
    parts += [ck.tube("ladle", (fx + 0.12, -0.1, pz + 0.14), (fx + 0.38, -0.3, pz + 0.36), 0.013, 0.013, m["wood"], 5),
              ck.ball("ladle_end", 0.022, (fx + 0.38, -0.3, pz + 0.36), m["wood_d"])]
    # espetos de peixe fincados em volta do fogo, inclinados para a brasa
    for i, a in enumerate((math.radians(215), math.radians(250), math.radians(145))):
        foot = V((fx + math.cos(a) * 0.56, math.sin(a) * 0.56, 0.0))
        top = V((fx + math.cos(a) * 0.3, math.sin(a) * 0.3, 0.62))
        parts.append(ck.tube("skewer%d" % i, foot, top, 0.012, 0.01, m["wood_l"], 4))
        d = (top - foot).normalized()
        x, y, z = _frame(d)
        R = Matrix((z, x, y)).transposed()     # o X do peixe ao longo do espeto
        parts += _fish("skfish%d" % i, foot + d * 0.42, 0.0, 0.3, fish_c, fish_b, R)
    # mesinha de preparo à direita: tampo, pernas, pano (tint), tábua com peixe e cutelo, tigelas e ervas
    tx, T = 0.6, 0.72
    parts.append(_box("table", (0.74, 0.58, 0.06), (tx, 0.02, T - 0.03), m["wood_l"], 0.015))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(_box("tleg%d%d" % (sx, sy), (0.07, 0.07, T - 0.06), (tx + sx * 0.3, 0.02 + sy * 0.22, (T - 0.06) * 0.5), m["wood_d"], 0.01))
    parts.append(_box("tshelf", (0.62, 0.46, 0.03), (tx, 0.02, 0.22), m["wood"], 0.008))
    parts.append(_box("tcloth", (0.26, 0.6, 0.012), (tx + 0.2, 0.02, T + 0.006), tint, 0.003))
    parts.append(_box("tcloth_drop", (0.26, 0.012, 0.14), (tx + 0.2, -0.28, T - 0.06), tint, 0.003))
    parts.append(_box("board", (0.36, 0.26, 0.025), (tx - 0.14, -0.06, T + 0.013), m["wood"], 0.006))
    parts += _fish("fish", (tx - 0.14, -0.06, T + 0.05), 0.35, 0.3, fish_a, fish_b)
    parts += [_box("cleaver", (0.13, 0.012, 0.085), (tx - 0.14, 0.17, T + 0.05), m["steel"], 0.003, Matrix.Rotation(0.5, 3, "Z") @ Matrix.Rotation(1.35, 3, "X")),
              ck.tube("cleaver_h", (tx - 0.08, 0.2, T + 0.03), (tx + 0.01, 0.25, T + 0.03), 0.014, 0.014, m["wood_d"], 5)]
    for i in range(3):                         # pilha de tigelas
        parts.append(ck.tube("bowl%d" % i, (tx + 0.2, 0.14, T + 0.012 + 0.03 * i), (tx + 0.2, 0.14, T + 0.05 + 0.03 * i), 0.055, 0.09, m["cloth_w"], 9))
    parts += [ck.tube("bowl_f", (tx + 0.2, -0.12, T + 0.012), (tx + 0.2, -0.12, T + 0.06), 0.06, 0.1, m["wood"], 9),
              ck.tube("bowl_soup", (tx + 0.2, -0.12, T + 0.05), (tx + 0.2, -0.12, T + 0.066), 0.088, 0.088, tint, 9)]
    for i in range(3):                         # maço de ervas
        parts.append(ck.ball("herb%d" % i, 0.05, (tx - 0.02 + 0.045 * i, 0.2 - 0.03 * i, T + 0.035), green, (1.2, 0.8, 0.6)))
    # embaixo: cesto de peixe e lenha empilhada
    parts.append(ck.tube("basket", (tx - 0.1, 0.02, 0.235), (tx - 0.1, 0.02, 0.42), 0.14, 0.18, m["cork"], 9))
    parts.append(ck.tube("basket_rim", (tx - 0.1, 0.02, 0.41), (tx - 0.1, 0.02, 0.44), 0.19, 0.19, m["wood"], 9))
    parts += _fish("bfish0", (tx - 0.12, 0.02, 0.45), 0.8, 0.26, fish_a, fish_b)
    parts += _fish("bfish1", (tx - 0.06, 0.05, 0.47), 2.2, 0.24, fish_a, fish_b)
    for i in range(3):
        parts.append(ck.tube("wood%d" % i, (tx + 0.08 + 0.1 * (i % 2) + 0.05 * (i // 2), -0.16, 0.285 + 0.085 * (i // 2)), (tx + 0.08 + 0.1 * (i % 2) + 0.05 * (i // 2), 0.2, 0.285 + 0.085 * (i // 2)),
                             0.05, 0.05, m["wood_d"], 6))
    return parts


# ---------------------------------------------------------------------------
BUILDERS = {"fishing_rod": fishing_rod, "bobber": bobber, "pickaxe": pickaxe, "lapidary_bench": lapidary_bench, "cooking_station": cooking_station}
for _k, _cfg in ORES.items():
    BUILDERS["vein_" + _k] = (lambda _m_=None, c=_cfg: _vein(c))
    BUILDERS["vein_%s_rich" % _k] = (lambda _m_=None, c=_cfg: _vein(c, rich=True))
BUILDERS["vein_rich"] = lambda _m_=None: _vein(RICH_GENERIC, rich=True)
BUILDERS["vein_empty"] = lambda _m_=None: _vein(dict(RICH_GENERIC, seed=11), empty=True)
for _i, (_k, _cfg) in enumerate(GEMS.items()):
    BUILDERS["gem_" + _k] = (lambda _m_=None, c=_cfg, s=_i: _gem(c, 100 + s))
