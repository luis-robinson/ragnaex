"""Peças comuns dos dois campos do Ato IV, "O Enxame Vivo" (Campos Vivos e Mata de Esporos; GDD ato4-enxame-50-55 §2,
§3, §4.1, §7): borda, conta da biomassa pelos nós (a mesma máscara do §7.1.2), prévia da biomassa só na foto, ninhadas por
estágio nos spawners, e as peças do enxame (casulo, costela, raiz, cogumelo-árvore, arena de chefe) em lote pelo `Dress`.

Paleta (D14): osso-esverdeado, âmbar e verde-musgo; nada de roxo. No chão só tons do PRÓPRIO chão: anel, raio ou mancha
saturada no chão é aviso de golpe. O âmbar aceso fica em peças 3D pequenas (bolsas de esporo), nunca chapado no chão.

Pilha de planos do chão dos dois campos (mm): manchas do vale 0,8/1,6/2,4 · retalhos de lavoura / musgo 3,2 e 4,0 ·
manchas de POI e arenas 5,2 (tons da arena 5,6) · chão dos lugares 6,0 · **BIOMASSA 6,6 (creep_view, GDD §7.4): a faixa
6,2-7,0 fica livre fora da máscara** · acostamento 9,8 · trilha 10,8 · estrada 12 · largos 14.
(Como no Forte Semeadura: a estrada, a 12 mm, fica ACIMA do plano da biomassa. "O enxame come a estrada" depende do
creep_view / de baixar a estrada na máscara: fica anotado para o WP-C, não é resolvido aqui.)
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

import act2_dress
import nature
import zone_lib
from act4_dress import AMBER, BONE_GREEN, MOSS, H, facing, loc, tang
from zone_lib import along, poly_dist

Y_MOTTLE, Y_PLOT, Y_PLOT2, Y_PATCH, Y_ARENA, Y_PLACE, Y_CREEP = 0.0008, 0.0032, 0.0040, 0.0052, 0.0056, 0.0060, 0.0066
WALL_Q, HARVEST_Q, SPORES_Q, MOTHER_Q, EPILOGUE_Q = "hx4_wall", "hx4_harvest", "hx4_spores", "hx4_mother", "hx4_epilogue"
NODE_ID = "hive_node"                # id provisório do Nó da Colmeia (WP3: MonsterDef.creep_node.radius)
CREEP_CELL, CREEP_TOWN_MARGIN, CREEP_SAFE_R = 4.0, 8.0, 10.0      # Balance.CREEP_* do GDD §7.7 (espelho para a conta)
CHITIN, CHITIN_D = (0.7, 0.74, 0.6), (0.54, 0.58, 0.46)
COCOON = (0.8, 0.8, 0.66)
SAC = (0.84, 0.66, 0.34)             # bolsa de esporo fosca
SAC_GLOW = (0.94, 0.74, 0.36)        # bolsa acesa (peça 3D pequena, nunca no chão)
ROOT, ROOT_D = (0.38, 0.36, 0.26), (0.29, 0.28, 0.21)
SWARM_MULT = 1.6 * 1.5               # Balance.SPAWN_COUNT_MULT x SWARM_SPAWN_MULT (GDD §11.2: pior caso da conta de vivos)


def polar(z, deg, inset):
    a = math.radians(deg)
    r = z.rim_r(a) - inset
    return (round(math.cos(a) * r, 1), round(math.sin(a) * r, 1))


def ring(z, ledge="bush", cols=((0.4, 0.52, 0.3), (0.48, 0.58, 0.32)), boulder=(0.6, 0.58, 0.5)):
    """Borda: anel de morros em patamares (nature.mountain_ring) com a vegetação da zona + corrente de colisão."""
    mats = [z.M["cliff_rock"], z.M["cliff_rock_d"], z.M["cliff_grass"], None]
    nature.mountain_ring(z.coll, z.P + "penhascos", z.rim_r, z.portal_angles, mats, z.ob, seed=z.seed, ledge_trees=ledge,
                         tree_cols=list(cols), boulder_col=boulder)
    for i in range(0, 180, 2):
        a = math.tau * (i + 1) / 180
        r0 = z.rim_r(a) + 3.5
        seg = r0 * math.tau / 180 * 2 * 1.25
        z.ob("cliff", math.cos(a) * r0, math.sin(a) * r0, (seg, 6.0, 7.0), along(-math.sin(a), math.cos(a)), visible=False)


# ---------------------------------------------------------------------------------------------------------------
# monstros: ninhadas por estágio e nós
# ---------------------------------------------------------------------------------------------------------------
def brood(z, family, x, zz, r, n, respawn, stages, route=None):
    """Um ponto, uma família, um spawner por ninhada: stages = [(sufixo, when)], ex. [("b1", {"unless": WALL_Q}),
    ("b2", {"if": WALL_Q})]. Só um vale por vez (o `if`/`unless` é lido no nascimento, GDD §2.4)."""
    for suf, when in stages:
        z.spawner("%s_%s" % (family, suf) if suf else family, x, zz, r, n, respawn, route=route, when=when or None)


def live_count(z, quests=(), mult=SWARM_MULT):
    """Vivos no estágio `quests` (ids feitos), com o multiplicador de bando; o nó e o chefe contam 1."""
    done = set(quests)
    ids = lambda v: v if isinstance(v, list) else [v]
    n = 0
    for s in z.data["spawners"]:
        if "if" in s and not all(q in done for q in ids(s["if"])):
            continue
        if "unless" in s and any(q in done for q in ids(s["unless"])):
            continue
        c = s["count"]
        n += int(math.ceil(c * mult)) if c > 1 else 1
    return n


def nodes(z, pts, when, block=5.0):
    """Nós da colmeia: pts = [(x, z, raio da biomassa)]. O raio vai em data["creep_hint"] (o spawner só diz onde nasce)."""
    for x, zz, _r in pts:
        z.spawner(NODE_ID, x, zz, 1.0, 1, 90.0, when=when)
        z.block((x, zz), block)


def creep_cover(z, node_pts, safe, cell=CREEP_CELL):
    """Conta da biomassa cheia (S0) pela máscara do GDD §7.1.2: casa de 4 m cujo centro não é sólido nem água, fora do
    povoado + 8 m e a mais de 10 m dos pontos seguros (`safe`: cristal, chegadas, NPC de serviço, lugar com NPC).
    Devolve (casas cobertas, casas do vale = dentro da borda, casas da máscara, lista das cobertas)."""
    half = z.size * 0.5
    n = int(z.size / cell)
    solids = [o for o in z.data["obstacles"] if o.get("solid", True) and o["kind"] != "cliff"]
    lakes = [(Vector(w["pos"]), w["r"]) for w in z.data["water"] if w.get("kind") == "lake"]
    town = z.data["town"]
    tc, tr = Vector(town["center"]), town["radius"]
    cover, valley, mask, cells = 0, 0, 0, []
    for iz in range(n):
        for ix in range(n):
            p = Vector((-half + (ix + 0.5) * cell, -half + (iz + 0.5) * cell))
            if p.length > z.rim_r(math.atan2(p.y, p.x)) - 1.0:
                continue
            valley += 1
            if tr > 0.0 and (p - tc).length < tr + CREEP_TOWN_MARGIN:
                continue
            if any((p - Vector(s[:2])).length < CREEP_SAFE_R for s in safe):
                continue
            if any((p - c).length < r for c, r in lakes):
                continue
            if any(poly_dist(p, rv) < z.river_ws[k] * 0.5 for k, rv in enumerate(z.rivers)):
                continue
            hit = False
            for o in solids:
                dx, by = p.x - o["pos"][0], -(p.y - o["pos"][1])
                if abs(dx) > 12.0 or abs(by) > 12.0:
                    continue
                a = math.radians(o.get("rot", 0.0))
                ca, sa = math.cos(a), math.sin(a)
                if abs(dx * ca + by * sa) <= o["size"][0] * 0.5 and abs(-dx * sa + by * ca) <= o["size"][2] * 0.5:
                    hit = True
                    break
            if hit:
                continue
            mask += 1
            if any((p.x - x) ** 2 + (p.y - zz) ** 2 <= r * r for x, zz, r in node_pts):
                cover += 1
                cells.append((p.x, p.y))
    return cover, valley, mask, cells


def creep_preview(z, cells, color=(0.3, 0.33, 0.2), cell=CREEP_CELL):
    """SÓ para a foto do loop de layout (coleção PREVIEW, não exportada): as casas de biomassa em oliva escuro a 6,6 mm.
    No jogo quem pinta é o creep_view. FIELD_PV_CREEP=0 desliga."""
    if os.environ.get("FIELD_PV_CREEP", "1") == "0" or not cells:
        return
    pc = bpy.data.collections.get("PREVIEW_" + z.zone)
    bm = bmesh.new()
    h = cell * 0.5
    for x, zz in cells:
        vs = [bm.verts.new((x + sx * h, -(zz + sz * h), Y_CREEP)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(vs)
    me = bpy.data.meshes.new("PV_creep")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(zone_lib.mat("pv_creep_" + z.zone, color))
    o = bpy.data.objects.new("PV_creep", me)
    (pc or z.sc.collection).objects.link(o)


def stage_hide(z, env, table):
    """Só para a foto (depois do export): esconde os lotes `det_<tag>_` dos outros estágios. table = {estágio: (tags)}."""
    for o in z.coll.objects:
        if any(("det_%s_" % t) in o.name for t in table.get(os.environ.get(env, ""), ())):
            o.hide_render = True


# ---------------------------------------------------------------------------------------------------------------
# peças do enxame (lote; baixas perto do caminho)
# ---------------------------------------------------------------------------------------------------------------
def cocoon(d, c, s=1.0, y=0.0, g="casulo", sac=True, lean=0.0):
    """Casulo: ovo de quitina clara de pé, costuras de musgo e (opcional) a bolsa âmbar fosca no topo."""
    m, md = d.m("casulo", COCOON), d.m("casulo_musgo", MOSS)
    d.cyl(g, m, c, 0.5 * s, 0.62 * s, 0.7 * s, y, 7, tilt=(lean, 0), jitter=0.06)
    d.cyl(g, m, c, 0.62 * s, 0.18 * s, 0.9 * s, y + 0.7 * s, 7, tilt=(lean, 0), jitter=0.06)
    d.cyl(g, md, c, 0.56 * s, 0.56 * s, 0.1 * s, y + 0.02, 7)
    if sac:
        d.rock(g, d.m("bolsa_ambar", SAC), c, 0.22 * s, y + 1.45 * s, 0.9)


def cocoons(d, c, n=4, spread=1.6, s=1.0, g="casulo"):
    for k in range(n):
        a, r = d.rnd.uniform(0, math.tau), d.rnd.uniform(0.3, spread)
        cocoon(d, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r), s * d.rnd.uniform(0.6, 1.1), sac=k % 2 == 0, lean=d.rnd.uniform(-10, 10))


def roots(d, c, n=6, L=5.0, r0=0.28, g="raiz", color=ROOT, start=0.0, arch=0.5, r_in=0.6):
    """Raízes em estrela que saem de `c`, sobem um pouco e afundam no chão (baixas: <= arch m)."""
    m = d.m("raiz_%d" % int(color[0] * 100), color)
    for k in range(n):
        a = math.radians(start + 360.0 * k / n + d.rnd.uniform(-12, 12))
        b = a + d.rnd.uniform(-0.35, 0.35)
        ll = L * d.rnd.uniform(0.7, 1.15)
        p0 = (c[0] + math.cos(a) * r_in, 0.15, c[1] + math.sin(a) * r_in)
        p1 = (c[0] + math.cos(a) * ll * 0.45, arch, c[1] + math.sin(a) * ll * 0.45)
        p2 = (c[0] + math.cos(b) * ll * 0.8, arch * 0.5, c[1] + math.sin(b) * ll * 0.8)
        p3 = (c[0] + math.cos(b) * ll, -0.1, c[1] + math.sin(b) * ll)
        d.tube(g, m, [p0, p1, p2, p3], r0, r0 * 0.3, 5)


def rib(d, c, rot, h=3.0, span=2.4, g="costela", color=CHITIN, r0=0.26):
    """Costela de quitina: arco que nasce em `c`, sobe e curva para o lado +x local (a ponta afina)."""
    m = d.m("quitina_%d" % int(color[0] * 100), color)
    P = lambda x, up: (loc(c, rot, x, 0.0)[0], up, loc(c, rot, x, 0.0)[1])
    d.tube(g, m, [P(0.0, -0.1), P(span * 0.1, h * 0.55), P(span * 0.5, h * 0.95), P(span, h * 0.8)], r0, r0 * 0.25, 5)


def node_ground(d, pts, ground):
    """Em volta de cada nó: terra revolvida em dois tons do próprio chão e raízes baixas em estrela (o nó é o monstro)."""
    lt, dk = act2_dress.floor_tone_colors(ground, 0.1)
    for i, (x, zz, _r) in enumerate(pts):
        d.blob("revolvida", d.m("patch_revolvida_%d" % (i % 2), dk if i % 2 else lt), (x, zz), 6.0, Y_PATCH, 0.3)
        roots(d, (x, zz), 7, 6.5, 0.24, color=ROOT_D if i % 2 else ROOT, start=17.0 * i, r_in=1.8, arch=0.35)
        for k in range(3):
            q = H(3.4 + 0.5 * k, 40.0 + 120.0 * k + 23.0 * i, (x, zz))
            cocoon(d, q, 0.55 + 0.1 * k, sac=k == 0)


def fungus_tree(z, d, c, h=10.0, cap=(0.66, 0.6, 0.42), stalk=(0.8, 0.8, 0.68), k=0, solid=True):
    """Cogumelo-árvore (8-12 m): talo de osso-esverdeado que afina e entorta, chapéu largo em dois andares, lamelas
    escuras por baixo e bolsas âmbar foscas na beira. Peça alta (`det_alto`: translúcida na frente do boneco)."""
    d.tall(c)
    sm = d.m("talo_%d" % int(stalk[0] * 100), stalk)
    cm = d.m("chapeu_%d_%d" % (int(cap[0] * 100), int(cap[2] * 100)), cap)
    cd = d.m("chapeu_%d_%d_esc" % (int(cap[0] * 100), int(cap[2] * 100)), tuple(v * 0.72 for v in cap))
    lean = ((k * 37) % 9 - 4) * 1.6
    rr = 0.5 + h * 0.035
    d.cyl("talo", sm, c, rr * 1.5, rr, h * 0.25, 0.0, 7, k * 31.0, (lean, 0), jitter=0.08)
    d.cyl("talo", sm, c, rr, rr * 0.7, h * 0.62, h * 0.25, 7, k * 31.0, (lean, 0))
    top = (c[0], c[1] - math.sin(math.radians(lean)) * h * 0.5)
    R = h * 0.34
    d.cyl("talo", cd, top, R * 0.5, R, h * 0.06, h * 0.8, 9)
    d.cyl("talo", cm, top, R, R * 0.62, h * 0.09, h * 0.86, 9, jitter=0.05)
    d.cyl("talo", cm, top, R * 0.62, R * 0.16, h * 0.1, h * 0.95, 9)
    d.cyl("talo", cd, (top[0] + R * 0.5, top[1] + R * 0.2), R * 0.42, R * 0.2, h * 0.07, h * 0.6, 7)        # chapéu-filho no talo
    for j in range(4):
        q = H(R * 0.92, 90.0 * j + 20.0 * k, top)
        d.rock("talo", d.m("bolsa_ambar", SAC), q, 0.3 + 0.02 * h, h * 0.8, 0.9)
    d.tall()
    if solid:
        z.ob("pillar", c[0], c[1], (rr * 2.6, h, rr * 2.6), visible=False)


def arena(z, d, name, c, r, ground, rings=(0.45, 0.8)):
    """Arena de chefe: clareira redonda em tons do PRÓPRIO chão (dois anéis partidos, sem cor de aviso), nada sólido dentro."""
    z.patch(name, c, r, ground, y=Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, name, ground, 0.1)
    for k, f in enumerate(rings):
        for j in range(6):
            a0 = math.tau * j / 6 + k * 0.5
            d.arc(name, dk if (j + k) % 2 else lt, c, r * f, a0, a0 + 0.7, 0.7, Y_ARENA + 0.0004 * k, 0.25)
    z.block(c, r + 3.0)
