"""Arenas PvP (GDD design/gdd/arenas-pvp.md §3.2): três mapas pequenos, instanciados, um por processo.

    blender -b --factory-startup --python tools/blender/zones/build_pvp.py -- --only=<id> [--export] [--shots=<pasta ABSOLUTA>]
    ids: pvp_pit (Fosso de Aldara) · pvp_bridge (Ponte de Kharzun) · pvp_garden (Jardim de Lumeria)
    (worktree: defina RAGNAEX_ROOT=<raiz> antes; sem isso o zone_lib grava no projeto principal)

Saída: `assets/models/map_<id>.glb` + `data/zones/<id>.json`. Tudo plano (a sim é plana); time A a OESTE (x < 0), time B a
LESTE; a runa fica em (0, 0). Sem monstros, sem NPCs, sem portais (a instância põe e tira os jogadores).

CONTRATO com a sim (coordenadas do jogo x, z; -z = norte). Os vazios vão DENTRO do GLB e espelhados em `data["markers"]`:
  SPAWN_pvp_a_01..05 / SPAWN_pvp_b_01..05   nascimento de cada time, no curral atrás do portão (`dir` = para onde olham)
  SPAWN_player_01                           = SPAWN_pvp_a_01 (e `data["spawn"]`)
  SPAWN_rune_01                             runa de cura, no centro
  SPAWN_fire_center_01                      centro do círculo de fogo (= runa); `radius` = raio que cobre a arena e os currais
  SPAWN_gate_a / SPAWN_gate_b               meio do vão de cada portão
  OB_circle_<peça>_NN                       cobertura redonda (pilar, braseiro, fonte): `radius`, `height`
`data["arena"]` resume: id, name, shape ("round" + radius | "rect" + half [hx, hz]), center, rune, fire {center, radius},
spawns {a, b}, facing {a, b}, pens {a, b: {min, max}}, cover [{kind, pos, r | size + rot}],
gates {a, b: {pos, rot, width, choke [x, z, rot, largura], grate}} e `catalog_hint` (nome, chão, luz, música sugeridos).
O PORTÃO NÃO TEM COLISOR FIXO no JSON: quem tranca na preparação é a sim, com uma caixa [largura + 1, alto, 1,6] na
`choke` (o mesmo formato de `dungeon.gates[i].choke` do build_raid). A grade é uma peça à parte, com a origem no chão
(`Z_<id>_portao_<a|b>_grade`), para o jogo levantar quando a luta começa.

Tinta de chão só em tons do PRÓPRIO chão (act2_dress.floor_tone_colors): anel vivo/cheio/brilhante é aviso de golpe.
A lava da Ponte é cenário plano (`glow_lava`) FORA da área andável.

Pilha de planos (mm):
  pvp_pit     pátio 5,0 · caminhos 6,4 · areia 8,0 · manchas 10,0/10,8 · piso dos currais 11,8 · tinta 14,0 · laje da runa 15,0/16,0/17,0
  pvp_bridge  abismo 4,5 · encostas e fundo 5,2 · névoa 6,0 · crosta 6,8 · lava 7,6 · currais 11,0 · tabuleiro 12,0 ·
              lajes 13,0/13,8 · juntas e tinta 14,6 · laje da runa 15,4/16,2/17,0
  pvp_garden  relva de fora 0,8/1,6 (manchas) · relva da arena 5,0 · manchas 6,0/6,8 · currais 9,0 · passeios 12,0 ·
              mosaico 13,0/13,8 · laje da runa 15,0/16,0/17,0

No fim o build roda o `walk_check` (grade de 0,5 m): com os portões abertos todo ponto livre da arena liga com os dez
nascimentos e a runa (nenhum bolsão, também com folga de 1,2 m); com os portões fechados os currais ficam selados.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
import bmesh
from mathutils import Vector

import act2_dress
import nature
from dress import Dress
from zone_lib import Zone, B, along, catmull, mat, mat_c, ribbon

GATE_HALF = 3.0            # meio vão livre do portão
POST_W = 1.4
IDS = ("pvp_pit", "pvp_bridge", "pvp_garden")
NAMES = {"pvp_pit": "Fosso de Aldara", "pvp_bridge": "Ponte de Kharzun", "pvp_garden": "Jardim de Lumeria"}

IRON = (0.30, 0.29, 0.32)
CROWD = [(0.86, 0.5, 0.48), (0.5, 0.66, 0.86), (0.94, 0.82, 0.5), (0.6, 0.78, 0.6), (0.78, 0.62, 0.86), (0.93, 0.89, 0.78),
         (0.72, 0.5, 0.36), (0.56, 0.6, 0.7)]
SKIN = [(0.98, 0.84, 0.72), (0.9, 0.72, 0.58), (0.7, 0.52, 0.4)]
HAIR = [(0.36, 0.26, 0.2), (0.86, 0.72, 0.4), (0.2, 0.18, 0.2), (0.7, 0.36, 0.24), (0.8, 0.8, 0.78)]


def P(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def L(deg, radial, lateral=0.0):
    """Ponto no quadro do rumo `deg` (0 = leste, 90 = sul): `radial` m para fora, `lateral` m na tangente."""
    a = math.radians(deg)
    return (radial * math.cos(a) - lateral * math.sin(a), radial * math.sin(a) + lateral * math.cos(a))


def RR(deg):
    return -deg


def RT(deg):
    return -deg - 90.0


def V(x, zz):
    return Vector((x, zz))


def rect(z, name, x0, x1, zc, w, y, mname, color):
    """Retângulo de chão pintado (eixo x), objeto próprio com material `patch_*`/`pave_*`."""
    if mname not in z.M:
        z.M[mname] = mat(mname, color)
    return ribbon(z.coll, z.P + "chao_" + name, [V(x0, zc), V(x1, zc)], w, y, z.M[mname])


def street(z, c, r):
    z.data["roads"].append({"kind": "street", "w": 0, "pts": [[round(c[0], 2), round(c[1], 2)]], "r": round(r, 2)})


def brazier_on(d, c, y0, s=1.0, fire="glow_brasa", color=(1.0, 0.56, 0.2)):
    """Braseiro baixo em cima de muro/pilar."""
    iron = d.m("braseiro", (0.22, 0.2, 0.2))
    d.cyl("tocha", iron, c, 0.12 * s, 0.12 * s, 0.3 * s, y0, 5)
    d.cyl("tocha", iron, c, 0.3 * s, 0.5 * s, 0.32 * s, y0 + 0.3 * s, 8)
    d.cyl("tocha", d.m(fire, color), c, 0.4 * s, 0.0, 0.75 * s, y0 + 0.56 * s, 6)


def figure(d, c, y0, k, s=1.0, cheer=False, rot=0.0):
    """Espectador parado (chibi de 3 peças: corpo, cabeça grande, cabelo)."""
    body = d.m("torcida_roupa_%d" % (k % len(CROWD)), CROWD[k % len(CROWD)])
    d.cyl("torcida", body, c, 0.3 * s, 0.2 * s, 0.55 * s, y0, 6, k * 17.0)
    d.cyl("torcida", d.m("torcida_pele_%d" % (k % 3), SKIN[k % 3]), c, 0.25 * s, 0.27 * s, 0.4 * s, y0 + 0.55 * s, 6, k * 17.0)
    d.cyl("torcida", d.m("torcida_cabelo_%d" % (k % 5), HAIR[k % 5]), c, 0.29 * s, 0.12 * s, 0.2 * s, y0 + 0.93 * s, 6, k * 17.0)
    if cheer:
        for sd in (-1, 1):
            q = (c[0] + math.cos(math.radians(-rot)) * sd * 0.3 * s, c[1] + math.sin(math.radians(-rot)) * sd * 0.3 * s)
            d.box("torcida", body, q, (0.11 * s, 0.5 * s, 0.11 * s), rot, y0 + 0.4 * s, tilt=(0, sd * 22))


def grate(z, tag, pos, deg, h=3.35, color=IRON):
    """Grade (portcullis) como objeto próprio, origem no chão do portão, barras ao longo da tangente do rumo `deg`."""
    bm = bmesh.new()
    a = math.radians(RT(deg))
    ca, sa = math.cos(a), math.sin(a)

    def add(cx, y0, sx, hh, sz):
        v = []
        for up in (y0, y0 + hh):
            for ux, uz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                lx, lz = cx + ux * sx * 0.5, uz * sz * 0.5
                v.append(bm.verts.new((lx * ca - lz * sa, lx * sa + lz * ca, up)))
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([v[i] for i in f])

    w = GATE_HALF * 2
    for i in range(8):
        add(-w * 0.5 + w * (i + 0.5) / 8, 0.05, 0.13, h, 0.13)
    for k in range(4):
        add(0.0, 0.55 + k * (h - 0.8) / 3.0, w, 0.16, 0.09)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("grade_mesh")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_c("ferro_grade_%d" % int(color[0] * 100), color))
    o = bpy.data.objects.new(z.P + "portao_%s_grade" % tag, me)
    o.location = B(pos[0], pos[1])
    z.coll.objects.link(o)
    return o.name


def rune_spot(d, floor, r=2.3, y=0.015):
    """Laje da runa no centro: disco raso em tons do chão, aro tracejado e quatro losangos (o brilho da runa é do jogo)."""
    light, dark = act2_dress.floor_tone_colors(floor, 0.1)
    d.blob("runa", d.m("patch_runa_esc", dark), (0, 0), r + 0.3, y, 0.03, 28)
    d.blob("runa", d.m("patch_runa", light), (0, 0), r, y + 0.001, 0.03, 28)
    for k in range(8):
        a0 = math.tau * k / 8 + 0.1
        d.arc("runa", d.m("patch_runa_esc", dark), (0, 0), r * 0.62, a0, a0 + math.tau / 8 - 0.2, 0.16, y + 0.002, 0.0, 0.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        d.strip("runa", d.m("patch_runa_esc", dark), [V(*P(0.3, a)), V(*P(0.75, a)), V(*P(1.2, a))], 0.42, y + 0.002, taper="point")


def spawn_points(gx, s):
    """Cinco nascimentos no curral do lado s (-1 = A/oeste, +1 = B/leste); gx = x da face de fora do portão."""
    f, b = gx + 3.4, gx + 6.6
    return [(s * f, 0.0), (s * f, -3.0), (s * f, 3.0), (s * b, -1.8), (s * b, 1.8)]


def markers(z, arena, circles):
    """Vazios do contrato dentro da Collection (saem no GLB) + data["markers"] + data["arena"]."""
    out = {}

    def put(name, pos, kind="PLAIN_AXES", size=1.0, extra=None):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = B(pos[0], pos[1], 0.0)
        z.coll.objects.link(e)
        out[name] = dict({"pos": [round(pos[0], 2), round(pos[1], 2)]}, **(extra or {}))

    put("SPAWN_player_01", arena["spawns"]["a"][0])
    for t, s in (("a", 1), ("b", -1)):
        for i, p in enumerate(arena["spawns"][t]):
            put("SPAWN_pvp_%s_%02d" % (t, i + 1), p, "ARROWS", 1.0, {"dir": [float(s), 0.0], "team": t})
        put("SPAWN_gate_" + t, arena["gates"][t]["pos"], "CUBE", 0.5, {"width": arena["gates"][t]["width"]})
    put("SPAWN_rune_01", arena["rune"], "SPHERE", 1.0)
    put("SPAWN_fire_center_01", arena["fire"]["center"], "CIRCLE", arena["fire"]["radius"], {"radius": arena["fire"]["radius"]})
    count = {}
    for kind, x, zz, r, h in circles:
        count[kind] = count.get(kind, 0) + 1
        put("OB_circle_%s_%02d" % (kind, count[kind]), (x, zz), "CIRCLE", r, {"radius": r, "height": h})
    for pen in arena["pens"].values():
        for k in ("min", "max"):
            pen[k] = [round(v, 2) for v in pen[k]]
    z.data["markers"] = out
    z.data["arena"] = arena
    z.data["spawn"] = [round(v, 2) for v in arena["spawns"]["a"][0]]
    z.data["hangouts"] = []


def gate_info(z, tag, x, grate_name):
    s = -1 if tag == "a" else 1
    return {"pos": [round(s * x, 2), 0.0], "rot": 90.0, "width": GATE_HALF * 2,
            "choke": [round(s * x, 2), 0.0, 90.0, GATE_HALF * 2], "grate": grate_name}


# ---------------------------------------------------------------------------------------------------------------------
# conferência: tudo anda, nada de bolsão
# ---------------------------------------------------------------------------------------------------------------------
def _blocked(obs, x, zz, pad):
    for kind, ox, oz, sx, sz, ca, sa in obs:
        dx, dz = x - ox, zz - oz
        if kind == "c":
            if dx * dx + dz * dz < (sx + pad) ** 2:
                return True
        else:
            lx, lz = dx * ca - dz * sa, dx * sa + dz * ca
            if abs(lx) < sx + pad and abs(lz) < sz + pad:
                return True
    return False


def walk_check(data, inside, pads=(0.5, 1.2), step=0.5):
    """Grade de `step` m: com os portões abertos, todo ponto livre de `inside` liga com o nascimento A01 (e os 10
    nascimentos e a runa estão nele); com os portões fechados o curral A não chega à runa. Imprime PVP_CHECK."""
    CIRC = ("tree", "rock", "pillar", "well", "fountain", "lamp", "statue", "pine", "dead_tree", "stump", "hill")
    obs = []
    for o in data["obstacles"]:
        if not o.get("solid", True) or o["kind"] == "cliff":
            continue
        a = math.radians(o["rot"])
        if o["kind"] in CIRC:
            obs.append(("c", o["pos"][0], o["pos"][1], o["size"][0] * 0.5, 0.0, 1.0, 0.0))
        else:
            obs.append(("b", o["pos"][0], o["pos"][1], o["size"][0] * 0.5, o["size"][2] * 0.5, math.cos(a), math.sin(a)))
    ar = data["arena"]
    R = int(ar["fire"]["radius"] / step) + 4
    ok = True

    def flood(obs2, pad):
        free = set()
        for i in range(-R, R + 1):
            for j in range(-R, R + 1):
                x, zz = i * step, j * step
                if inside(x, zz) and not _blocked(obs2, x, zz, pad):
                    free.add((i, j))
        s0 = ar["spawns"]["a"][0]
        start = (int(round(s0[0] / step)), int(round(s0[1] / step)))
        seen, todo = {start}, [start]
        while todo:
            i, j = todo.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q in free and q not in seen:
                    seen.add(q)
                    todo.append(q)
        return free, seen

    key = lambda p: (int(round(p[0] / step)), int(round(p[1] / step)))
    for pad in pads:
        free, seen = flood(obs, pad)
        lost = free - seen
        pts = ar["spawns"]["a"] + ar["spawns"]["b"] + [ar["rune"]]
        miss = [p for p in pts if key(p) not in seen]
        if lost or miss:
            ok = False
            sample = sorted(lost)[:6]
            print("PVP_CHECK %s FALHA folga=%.1f bolsao=%d celulas %s sem_acesso=%s"
                  % (data["zone"], pad, len(lost), [(i * step, j * step) for i, j in sample], miss))
        else:
            print("PVP_CHECK %s folga=%.1f livres=%d (%.0f m2) tudo ligado" % (data["zone"], pad, len(free), len(free) * step * step))
    closed = list(obs)
    for g in ar["gates"].values():
        closed.append(("b", g["pos"][0], g["pos"][1], 0.8, g["width"] * 0.5 + 0.5, 1.0, 0.0))
    free, seen = flood(closed, 0.5)
    if key(ar["rune"]) in seen or key(ar["spawns"]["b"][0]) in seen:
        ok = False
        print("PVP_CHECK %s FALHA: com os portoes fechados o curral A chega na arena (muro aberto)" % data["zone"])
    else:
        print("PVP_CHECK %s portoes fechados: curral selado (%d celulas)" % (data["zone"], len(seen)))
    print("PVP_CHECK %s %s" % (data["zone"], "ok" if ok else "FALHA"))
    return ok


# =====================================================================================================================
# pvp_pit — Fosso de Aldara
# =====================================================================================================================
PIT_R = 24.0
PIT_WALL_IN, PIT_WALL_OUT, PIT_WALL_H = 24.3, 25.9, 2.4
PIT_PEN_END = 35.6
PIT_PEN_HALF = 6.0
PIT_PILLARS = [(-10.5, -7.0), (10.5, -7.0), (-10.5, 7.0), (10.5, 7.0)]
PIT_PILLAR_D, PIT_PILLAR_H = 3.4, 3.2
PIT_GATES = {"a": 180.0, "b": 0.0}

SAND = (0.80, 0.69, 0.50)
YARD = (0.67, 0.57, 0.42)
PATH = (0.74, 0.65, 0.50)
GRASS = (0.50, 0.66, 0.40)
STONE = (0.76, 0.71, 0.63)
STONE_D = (0.61, 0.56, 0.51)
STONE_L = (0.88, 0.84, 0.75)
WOOD = (0.56, 0.42, 0.28)
WOOD_D = (0.42, 0.31, 0.22)
WOOD_L = (0.70, 0.56, 0.38)
ROOF = (0.74, 0.40, 0.33)
# panos NEUTROS (nenhum time): creme, cinza-ardósia, areia
N_CREAM = (0.93, 0.89, 0.78)
N_SLATE = (0.55, 0.58, 0.64)
N_SAND = (0.84, 0.76, 0.58)
TREES = [(0.34, 0.56, 0.34), (0.42, 0.62, 0.36), (0.5, 0.66, 0.36), (0.72, 0.6, 0.34)]


def pit_floor(z, d):
    z.patch("patio", (0, 0), 39.0, YARD, y=0.0050)
    z.patch("arena", (0, 0), PIT_R + 0.5, SAND, y=0.0080)
    rnd = d.rnd
    pm = d.m("patch_caminho", PATH)
    ring = [V(*P(36.0 + math.sin(math.radians(a) * 5.0) * 0.5, a)) for a in range(0, 361, 6)]
    d.strip("caminho", pm, ring, 3.0, 0.0064, 0.3)
    light, dark = tuple(min(1.0, c * 1.05) for c in SAND), tuple(c * 0.93 for c in SAND)
    tones = [d.m("patch_areia_clara", light), d.m("patch_areia_esc", dark)]
    for i in range(30):
        q = P(rnd.uniform(0.0, PIT_R - 3.0), rnd.uniform(0, 360))
        d.blob("mancha", tones[i % 2], q, rnd.uniform(1.2, 3.0), 0.0100 + (i % 2) * 0.0008, 0.3, sx=rnd.uniform(1.0, 1.8), rot=rnd.uniform(0, 180))
    for g in PIT_GATES.values():                                  # pisoteio na boca de cada portão
        for k in range(4):
            d.blob("mancha", tones[1], L(g, 22.6 - k * 2.4, rnd.uniform(-0.5, 0.5)), 2.2 - k * 0.4, 0.0108, 0.3, sx=1.3, rot=RR(g))
    for (x, zz) in PIT_PILLARS:                                   # sombra gasta em volta dos pilares
        d.blob("mancha", tones[1], (x, zz), PIT_PILLAR_D * 0.5 + 1.0, 0.0108, 0.12, 24)
    t_light, t_dark = act2_dress.floor_tones(d, "fosso", SAND, 0.15)
    for r, n, w in ((5.0, 12, 0.34), (16.5, 32, 0.28)):          # dois aros tracejados em tons da areia
        for j in range(n):
            a0 = math.tau * j / n + 0.05
            a1 = math.tau * (j + 1) / n - 0.05
            d.arc("tinta", (t_light, t_dark)[j % 2], (0, 0), r, a0, a1, w, 0.0140, 0.15, 0.9)
    for k in range(8):
        a = k * 45.0 + 22.5
        d.strip("tinta", t_dark if k % 2 else t_light, [V(*P(6.2, a)), V(*P(7.6, a)), V(*P(9.0, a))], 0.3, 0.0140)
    for g in PIT_GATES.values():                                  # linha de largada diante de cada portão
        for s in (-1, 1):
            d.strip("tinta", t_dark, [V(*L(g, 21.2, s * 0.6)), V(*L(g, 21.2, s * 1.7)), V(*L(g, 21.2, s * 2.8))], 0.28, 0.0140)
    rune_spot(d, STONE, 2.3, 0.0150)


def pit_wall(z, d):
    """Muro baixo de pedra (2,4 m), contrafortes com braseiro e panos neutros na face de dentro."""
    stone, dark, cap = d.m("muro", STONE), d.m("muro_esc", STONE_D), d.m("muro_capa", STONE_L)
    rm = (PIT_WALL_IN + PIT_WALL_OUT) * 0.5
    thick = PIT_WALL_OUT - PIT_WALL_IN
    cols = [N_CREAM, N_SLATE, N_SAND]
    cloth = [(d.m("pano_neutro_%d" % i, c), d.m("pano_neutro_%d_barra" % i, tuple(k * 0.8 for k in c))) for i, c in enumerate(cols)]
    a_post = math.degrees(math.asin((GATE_HALF + POST_W) / rm))
    for gi, g in enumerate(sorted(PIT_GATES.values())):
        a0, a1 = g + a_post, g + 180.0 - a_post
        n = 30
        step = (a1 - a0) / n
        for i in range(n):
            am = a0 + step * (i + 0.5)
            seg = math.radians(step) * PIT_WALL_OUT + 0.06
            d.box("muro", dark, P(rm, am), (seg, 0.5, thick + 0.3), RT(am), 0.0)
            d.box("muro", stone, P(rm, am), (seg, PIT_WALL_H - 0.25, thick), RT(am), 0.0)
            d.box("muro", cap, P(rm, am), (seg, 0.25, thick + 0.24), RT(am), PIT_WALL_H - 0.25)
            if i % 2 == 0:
                d.box("muro", stone, P(PIT_WALL_OUT - 0.3, am), (seg * 0.62, 0.42, 0.5), RT(am), PIT_WALL_H)
        c0, c1 = g + a_post - 2.0, g + 180.0 - a_post + 2.0
        m = 34
        cs = (c1 - c0) / m
        for i in range(m):
            am = c0 + cs * (i + 0.5)
            z.ob("wall", *P(rm + 0.1, am), (math.radians(cs) * (PIT_WALL_OUT + 0.4) + 0.3, PIT_WALL_H, thick + 0.4), RT(am), visible=False)
        mid = g + 90.0
        for off in (-66.0, -44.0, -22.0, 0.0, 22.0, 44.0, 66.0):      # contrafortes com braseiro
            am = mid + off
            d.box("muro", stone, P(rm + 0.15, am), (1.3, PIT_WALL_H + 0.35, thick + 0.7), RT(am), 0.0)
            d.box("muro", cap, P(rm + 0.15, am), (1.5, 0.22, thick + 0.9), RT(am), PIT_WALL_H + 0.35)
            brazier_on(d, P(rm + 0.15, am), PIT_WALL_H + 0.57, 0.95)
        for j, off in enumerate((-55.0, -33.0, -11.0, 11.0, 33.0, 55.0)):   # panos neutros entre os contrafortes
            am = mid + off
            w = 1.3
            cm, hm = cloth[(j + gi) % 3]
            d.box("muro", d.m("ferro_esc", IRON), L(am, PIT_WALL_IN - 0.06, 0.0), (w + 0.3, 0.07, 0.07), RT(am), PIT_WALL_H - 0.36)
            d.cloth("flamula", cm, L(am, PIT_WALL_IN - 0.07, -w * 0.5), w, 1.4, RT(am) + 180.0, PIT_WALL_H - 0.36 - 1.4, 0.0, "swallow", hm)


def pit_gate(z, d, tag, g):
    """Portão: dois pilares, verga, curral de espera murado atrás (o time nasce ali) e a grade no vão."""
    stone, dark, cap = d.m("muro", STONE), d.m("muro_esc", STONE_D), d.m("muro_capa", STONE_L)
    rm = (PIT_WALL_IN + PIT_WALL_OUT) * 0.5
    lat = GATE_HALF + POST_W * 0.5
    for s in (-1, 1):
        c = L(g, rm + 0.1, s * lat)
        d.box("portao", dark, c, (2.3, 0.6, POST_W + 0.3), RR(g), 0.0)
        d.box("portao", stone, c, (2.0, 4.3, POST_W), RR(g), 0.0)
        d.box("portao", cap, c, (2.3, 0.26, POST_W + 0.3), RR(g), 4.3)
        d.cyl("portao", d.m("telha", ROOF), c, 1.05, 0.0, 0.8, 4.56, 4, RR(g) + 45.0)
        z.ob("wall", *c, (2.4, 4.3, POST_W + 0.2), RR(g), visible=False)
        d.box("portao", stone, L(g, rm + 0.1, s * (GATE_HALF - 0.35)), (1.5, 0.5, 0.7), RR(g), 3.25)
        # parede do curral (do muro até o fundo) e o fecho entre o pilar do portão e ela
        n0, n1 = PIT_WALL_IN + 0.5, PIT_PEN_END + 1.2
        cn = L(g, (n0 + n1) * 0.5, s * (PIT_PEN_HALF + 0.6))
        d.box("curral", dark, cn, (n1 - n0, 0.5, 1.5), RR(g), 0.0)
        d.box("curral", stone, cn, (n1 - n0, 2.6, 1.2), RR(g), 0.0)
        d.box("curral", cap, cn, (n1 - n0 + 0.1, 0.22, 1.44), RR(g), 2.6)
        z.ob("wall", *cn, (n1 - n0, 2.6, 1.4), RR(g), visible=False)
        cf = L(g, PIT_WALL_OUT - 0.5, s * (lat + (PIT_PEN_HALF + 0.6 - lat) * 0.5 + 0.3))
        d.box("curral", stone, cf, (1.6, 2.6, PIT_PEN_HALF + 0.6 - lat + 0.6), RR(g), 0.0)
        z.ob("wall", *cf, (1.8, 2.6, PIT_PEN_HALF + 0.6 - lat + 0.8), RR(g), visible=False)
        brazier_on(d, L(g, PIT_PEN_END + 0.6, s * (PIT_PEN_HALF + 0.6)), 2.82, 0.9)
        d.weapon_rack(L(g, PIT_PEN_END - 0.9, s * 3.6), RT(g))
    cb = L(g, PIT_PEN_END + 0.6)
    d.box("curral", dark, cb, (1.5, 0.5, PIT_PEN_HALF * 2 + 2.4), RR(g), 0.0)
    d.box("curral", stone, cb, (1.2, 2.6, PIT_PEN_HALF * 2 + 2.4), RR(g), 0.0)
    d.box("curral", cap, cb, (1.44, 0.22, PIT_PEN_HALF * 2 + 2.5), RR(g), 2.6)
    z.ob("wall", *cb, (1.4, 2.6, PIT_PEN_HALF * 2 + 2.6), RR(g), visible=False)
    d.box("portao", stone, L(g, rm + 0.1), (0.9, 0.7, GATE_HALF * 2 + 0.2), RR(g), 3.7)
    d.box("portao", cap, L(g, rm + 0.1), (1.15, 0.18, GATE_HALF * 2 + 0.6), RR(g), 4.4)
    d.cyl("portao", d.m("brasao_neutro", N_CREAM), L(g, rm - 0.42), 0.55, 0.55, 0.12, 4.05, 8, RT(g), tilt=(90, 0))
    d.cyl("portao", d.m("brasao_neutro_miolo", N_SLATE), L(g, rm - 0.46), 0.3, 0.3, 0.12, 4.05, 4, RT(g), tilt=(90, 0))
    # piso do curral: laje escura
    rect_c = L(g, (PIT_WALL_IN + PIT_PEN_END) * 0.5 + 0.3)
    d.box("curral", d.m("patch_curral", act2_dress.floor_tone_colors(STONE_D, 0.1)[1]), rect_c,
          (PIT_PEN_END - PIT_WALL_IN + 0.6, 0.004, PIT_PEN_HALF * 2 + 0.2), RR(g), 0.0118)
    return grate(z, tag, L(g, rm + 0.1), g)


def pit_pillars(z, d):
    stone, dark, cap = d.m("muro", STONE), d.m("muro_esc", STONE_D), d.m("muro_capa", STONE_L)
    cols = [N_CREAM, N_SLATE]
    for i, (x, zz) in enumerate(PIT_PILLARS):
        r = PIT_PILLAR_D * 0.5
        d.cyl("pilar", dark, (x, zz), r, r - 0.08, 0.4, 0.0, 10, 18.0)
        d.cyl("pilar", stone, (x, zz), r - 0.22, r - 0.32, PIT_PILLAR_H - 0.8, 0.4, 10, 18.0)
        d.cyl("pilar", d.m("pano_pilar_%d" % (i % 2), cols[i % 2]), (x, zz), r - 0.2, r - 0.24, 0.3, 1.7, 10, 18.0, cap=False)
        d.cyl("pilar", cap, (x, zz), r - 0.2, r - 0.02, 0.4, PIT_PILLAR_H - 0.4, 10, 18.0)
        d.cyl("pilar", dark, (x, zz), r - 0.5, r - 0.9, 0.25, PIT_PILLAR_H, 10, 18.0)
        z.ob("pillar", x, zz, (PIT_PILLAR_D, PIT_PILLAR_H, PIT_PILLAR_D), visible=False)


def pit_stands(d):
    """Arquibancadas (norte e sul, por fora do muro) com a torcida sentada; flâmulas neutras atrás."""
    wood, dark, light = d.m("arq_madeira", WOOD), d.m("arq_madeira_esc", WOOD_D), d.m("arq_tabua", WOOD_L)
    rnd = d.rnd
    k = 0
    for qi, mid in enumerate((-90.0, 90.0)):
        span, n = 58.0, 18
        for t in range(4):
            r = 27.4 + t * 1.3
            h = 0.55 + t * 0.6
            for i in range(n):
                am = mid - span + (2 * span) * (i + 0.5) / n
                seg = math.radians(2 * span / n) * (r + 0.65) + 0.04
                d.box("arquibancada", wood if (i + t) % 2 else dark, P(r, am), (seg, h, 1.3), RT(am), 0.0)
                d.box("arquibancada", light, P(r, am), (seg, 0.09, 1.15), RT(am), h)
                for u in (-0.27, 0.27):                           # dois lugares por lance
                    if rnd.random() < 0.62:
                        k += 1
                        au = am + u * (2 * span / n)
                        figure(d, P(r + 0.05, au), h + 0.09, k + rnd.randrange(8), rnd.uniform(1.15, 1.3), rnd.random() < 0.3, RT(au))
        rb = 27.4 + 4 * 1.3 - 0.45
        for i in range(n + 1):
            am = mid - span + (2 * span) * i / n
            d.cyl("arquibancada", dark, P(rb, am), 0.09, 0.08, 3.35, 0.0, 5)
        for i in range(n):
            am = mid - span + (2 * span) * (i + 0.5) / n
            d.box("arquibancada", dark, P(rb, am), (math.radians(2 * span / n) * rb, 0.1, 0.08), RT(am), 3.15)
        for j, off in enumerate((-span - 3.0, -span * 0.5, 0.0, span * 0.5, span + 3.0)):
            col = (N_CREAM, N_SLATE, N_SAND)[(j + qi) % 3]
            end = abs(off) > span
            d.flag(P(28.4 if end else 33.6, mid + off), col, 4.8 if end else 5.6, RT(mid + off), pole=WOOD_D, tatter=False, w=1.3, drop=1.9)
    return k


def build_pit(export):
    zid = "pvp_pit"
    z = Zone(zid, size=110.0, rim=(49.0, 1.6, 1.0, 0.6), seed=71, spawn=(0.0, 0.0), palette={
        "road": PATH, "street": STONE, "cliff_rock": (0.66, 0.56, 0.5), "cliff_rock_d": (0.52, 0.43, 0.4),
        "cliff_grass": GRASS, "hill_grass": (0.58, 0.7, 0.42), "wood": WOOD, "roof": ROOF,
    })
    d = Dress(z, 71)
    z.cam_game = (0.0, 0.0)
    pit_floor(z, d)
    pit_wall(z, d)
    grates = {tag: pit_gate(z, d, tag, g) for tag, g in PIT_GATES.items()}
    pit_pillars(z, d)
    crowd = pit_stands(d)
    for a in (-155.0, -25.0, 25.0, 155.0):                        # tochas do pátio nas pontas das arquibancadas
        d.torch(P(34.5, a), 2.5)
    d.flush()
    z.cliffs(snow=False)
    z.block((0, 0), 39.5)
    z.scatter("tree", [((0, 0), 47.0, 60)], 0, (1.8, 4.2, 1.8), TREES, margin=2.5, spacing=3.8)
    nrnd = random.Random(72)
    obs = z.data["obstacles"]
    nature.fix_trees(obs, nrnd, pine_frac=0.25)
    for o in obs:
        if o["kind"] == "dead_tree":
            o["kind"] = "pine"
            o["color"] = list(nature.PINE_COLS[nrnd.randrange(len(nature.PINE_COLS))])
    nature.scatter(z.ob, lambda x, zz, m: z.free(x, zz, m, 0.0), nrnd, "bush", [((0, 0), 47.0, 30)], (1.5, 0.8, 1.5),
                   nature.BUSH_COLS, solid=False, margin=1.5, spacing=2.6, avoid=obs)
    gx = PIT_WALL_OUT
    arena = {
        "id": zid, "name": NAMES[zid], "shape": "round", "center": [0.0, 0.0], "radius": PIT_R, "wall_inner": PIT_WALL_IN,
        "rune": [0.0, 0.0], "fire": {"center": [0.0, 0.0], "radius": 37.0},
        "spawns": {"a": [list(p) for p in spawn_points(gx, -1)], "b": [list(p) for p in spawn_points(gx, 1)]},
        "facing": {"a": [1.0, 0.0], "b": [-1.0, 0.0]},
        "pens": {"a": {"min": [-PIT_PEN_END, -PIT_PEN_HALF], "max": [-PIT_WALL_OUT, PIT_PEN_HALF]},
                 "b": {"min": [PIT_WALL_OUT, -PIT_PEN_HALF], "max": [PIT_PEN_END, PIT_PEN_HALF]}},
        "gates": {t: gate_info(z, t, (PIT_WALL_IN + PIT_WALL_OUT) * 0.5 + 0.1, grates[t]) for t in ("a", "b")},
        "cover": [{"kind": "pillar", "pos": [x, zz], "r": PIT_PILLAR_D * 0.5, "h": PIT_PILLAR_H} for x, zz in PIT_PILLARS],
        "catalog_hint": {"name": NAMES[zid], "ground": list(GRASS), "ambient": [0.8, 0.8, 0.78], "sun": 1.0, "music": "arena",
                         "grass": "fora do pátio (o JSON tira a grama até 39 m do centro)"},
    }
    markers(z, arena, [("pillar", x, zz, PIT_PILLAR_D * 0.5, PIT_PILLAR_H) for x, zz in PIT_PILLARS])
    data = z.finish(export, poi=(-22.0, 0.0), ground=GRASS)
    inside = lambda x, zz: math.hypot(x, zz) < PIT_WALL_IN + 1.9 or (abs(zz) < PIT_PEN_HALF + 0.2 and abs(x) < PIT_PEN_END + 0.2)
    print("pvp_pit: torcida %d" % crowd)
    return z, data, inside, {"top": 84.0, "spots": {"centro": (0, 0), "portao_a": (-24, 0), "portao_b": (24, 0), "norte": (0, -14), "sul": (0, 14)}}


# =====================================================================================================================
# pvp_bridge — Ponte de Kharzun
# =====================================================================================================================
BR_HX, BR_HZ = 35.0, 13.0             # meio comprimento / meia largura do tabuleiro (70 x 26 m)
BR_PAR = 13.6                         # eixo do parapeito
BR_END = 35.7                         # eixo do muro das pontas (portão)
BR_PEN_END = 45.6
BR_PEN_HALF = 6.0
BR_STATUES = [(0.0, -6.2), (0.0, 6.2)]
BR_STATUE_W = 3.4
BR_BRAZIERS = [(-17.5, -6.5), (17.5, -6.5), (-17.5, 6.5), (17.5, 6.5)]
BR_BRAZIER_D = 2.2

BASALT = (0.3, 0.28, 0.31)
BASALT_L = (0.43, 0.4, 0.43)
BASALT_D = (0.21, 0.2, 0.23)
DECK = (0.5, 0.46, 0.46)
ABYSS = (0.17, 0.14, 0.16)
ABYSS_D = (0.11, 0.09, 0.11)
MIST = (0.24, 0.2, 0.23)
SLOPE = (0.36, 0.31, 0.31)
CRUST = (0.17, 0.14, 0.14)
LAVA = (1.0, 0.46, 0.14)
BONE = (0.86, 0.8, 0.62)
HIDE = (0.5, 0.42, 0.36)
BRONZE = (0.55, 0.42, 0.25)
LAVA_N = [(-17.0, -64.0), (-12.0, -44.0), (-7.0, -27.0), (-3.5, -14.4)]
LAVA_S = [(3.5, 14.4), (7.0, 27.0), (12.0, 44.0), (17.0, 64.0)]


def bridge_chasm(z, d):
    """O abismo: chão escuro, mais fundo junto do rio de lava que passa por baixo; névoa em manchas; encostas nas pontas."""
    z.patch("abismo", (0, 0), 66.0, ABYSS, y=0.0045)
    rnd = d.rnd
    deep, mist, crust = d.m("patch_abismo_fundo", ABYSS_D), d.m("patch_abismo_nevoa", MIST), d.m("patch_crosta", CRUST)
    lava = d.m("glow_lava", LAVA)
    for pts in (LAVA_N, LAVA_S):
        poly = catmull(pts, 2.0)
        d.strip("abismo", deep, poly, 24.0, 0.0052, 0.35)
        d.strip("abismo", crust, poly, 8.6, 0.0068, 0.4)
        d.strip("lava", lava, poly, 4.2, 0.0076, 0.45)
        for i in range(2, len(poly) - 1, 3):                      # crostas boiando na lava
            p = poly[i]
            d.slab("lava", d.m("crosta_lado", CRUST), d.m("crosta_topo", (0.27, 0.22, 0.22)), (p.x + rnd.uniform(-1.2, 1.2), p.y),
                   rnd.uniform(0.5, 0.95), 0.14, 0.25, rnd.uniform(1.0, 1.6), rnd.uniform(0, 180), 0.008)
    for i in range(46):                                           # névoa: manchas mais claras, longe do rio
        a = rnd.uniform(0, 360)
        q = P(rnd.uniform(20.0, 56.0), a)
        if abs(q[1]) < 17.0 and abs(q[0]) < 38.0:
            continue
        if abs(q[0] - (q[1] * 0.27)) < 14.0:
            continue
        d.blob("abismo", mist, q, rnd.uniform(2.5, 6.0), 0.0060, 0.35, sx=rnd.uniform(1.4, 2.6), rot=rnd.uniform(-20, 20))
    for s in (-1, 1):                                             # encostas: a rocha de onde a ponte sai
        z.patch("encosta_%s" % ("a" if s < 0 else "b"), (s * 59.0, 0.0), 25.0, SLOPE, y=0.0052)
    # agulhas de rocha que sobem do fundo (baixas ao sul: a câmera olha de lá)
    rock, top = d.m("agulha", BASALT), d.m("agulha_topo", BASALT_L)
    for i in range(22):
        a = rnd.uniform(0, 360)
        q = P(rnd.uniform(22.0, 48.0), a)
        if abs(q[1]) < 20.0 or abs(q[0]) > 40.0 or abs(q[0] - (q[1] * 0.27)) < 8.0:
            continue
        hh = rnd.uniform(1.6, 3.0) if q[1] > 0 else rnd.uniform(3.0, 6.5)
        rr = rnd.uniform(1.2, 2.2)
        d.cyl("agulha", rock, q, rr * 1.25, rr * 0.7, hh, 0.0, 7, rnd.uniform(0, 50), jitter=0.14)
        d.cyl("agulha", top, q, rr * 0.7, rr * 0.5, 0.25, hh, 7, rnd.uniform(0, 50), jitter=0.1)


def bridge_deck(z, d):
    rect(z, "tabuleiro", -BR_HX - 0.4, BR_HX + 0.4, 0.0, BR_HZ * 2 + 0.6, 0.0120, "patch_tabuleiro", DECK)
    rnd = d.rnd
    light, dark = act2_dress.floor_tone_colors(DECK, 0.07)
    tl, td = d.m("patch_laje_clara", light), d.m("patch_laje_esc", dark)
    for i in range(14):                                           # lajes: fiadas de 5 m alternadas, três faixas
        for j in range(3):
            if (i + j) % 2 == 0:
                continue
            xc, zc = -BR_HX + 2.5 + i * 5.0, (j - 1) * 8.4
            d.strip("laje", tl if (i * 3 + j) % 4 else td, [V(xc - 2.4, zc), V(xc + 2.4, zc)], 8.2, 0.0130 + ((i + j) % 3 == 0) * 0.0008)
    jl, jd = act2_dress.floor_tones(d, "ponte", DECK, 0.16)
    for i in range(1, 14):                                        # juntas transversais
        x = -BR_HX + i * 5.0
        d.strip("junta", jd, [V(x, -BR_HZ + 0.4), V(x, 0.0), V(x, BR_HZ - 0.4)], 0.14, 0.0146)
    for zc in (-4.2, 4.2):                                        # duas juntas ao comprido
        d.strip("junta", jd, [V(-BR_HX + 0.5, zc), V(0.0, zc), V(BR_HX - 0.5, zc)], 0.12, 0.0146)
    for k in range(16):                                           # rachaduras
        x, zc = rnd.uniform(-32, 32), rnd.uniform(-11, 11)
        a = rnd.uniform(0, 360)
        pts = [V(x + math.cos(math.radians(a + j * 14)) * j * 0.8, zc + math.sin(math.radians(a + j * 14)) * j * 0.8) for j in range(4)]
        d.strip("junta", jd, pts, 0.1, 0.0146, taper="point")
    for s in (-1, 1):                                             # faixa de largada (tons do tabuleiro) diante de cada portão
        for t in (-1, 1):
            d.strip("junta", jl, [V(s * 31.5, t * 0.6), V(s * 31.5, t * 1.8), V(s * 31.5, t * 3.0)], 0.3, 0.0146)
    for r, n in ((5.2, 12),):                                     # aro tracejado em volta da runa
        for j in range(n):
            a0 = math.tau * j / n + 0.06
            d.arc("junta", (jl, jd)[j % 2], (0, 0), r, a0, a0 + math.tau / n - 0.12, 0.3, 0.0146, 0.1, 0.9)
    rune_spot(d, DECK, 2.3, 0.0154)


def bridge_walls(z, d):
    stone, cap, dark = d.m("pedra", BASALT), d.m("pedra_capa", BASALT_L), d.m("pedra_esc", BASALT_D)
    rnd = d.rnd
    for sg in (-1, 1):
        for i in range(14):
            xc = -BR_HX + 2.5 + i * 5.0
            broken = sg < 0 and i in (9, 10)
            if broken:                                            # trecho partido (só visual: o colisor continua)
                d.box("parapeito", stone, (xc, sg * BR_PAR), (5.02, 0.55 if i == 9 else 0.85, 1.2), 0.0, 0.0)
                for k in range(4):
                    d.rock("parapeito", stone if k % 2 else cap, (xc + rnd.uniform(-2, 2), sg * (BR_PAR + rnd.uniform(-0.1, 0.5))), rnd.uniform(0.3, 0.55), 0.5, 0.7)
            else:
                d.box("parapeito", stone, (xc, sg * BR_PAR), (5.02, 1.3, 1.2), 0.0, 0.0)
                d.box("parapeito", cap, (xc, sg * BR_PAR), (5.02, 0.18, 1.45), 0.0, 1.3)
            if not (sg < 0 and i == 10):
                d.box("parapeito", stone, (xc + 2.5, sg * BR_PAR), (0.9, 1.8, 1.45), 0.0, 0.0)
                d.cyl("parapeito", cap, (xc + 2.5, sg * BR_PAR), 0.7, 0.0, 0.5, 1.8, 4, 45.0)
        for i in range(7):
            z.ob("wall", -BR_HX + 5.0 + i * 10.0, sg * (BR_PAR + 0.1), (10.2, 1.3, 1.4), 0.0, visible=False)
        for x in (-24.0, -8.0, 8.0, 24.0):                        # pilares da ponte: torres baixas por fora do parapeito
            c = (x, sg * (BR_PAR + 1.5))
            d.box("pilar_ponte", stone, c, (3.4, 2.2, 2.4), 0.0, 0.0)
            d.box("pilar_ponte", cap, c, (3.7, 0.22, 2.7), 0.0, 2.2)
            d.box("pilar_ponte", dark, (x, sg * (BR_PAR + 3.0)), (2.2, 1.4, 1.2), 0.0, 0.0, tilt=(-sg * 0, 0))
            forge_bowl(d, c, 2.42, 0.85)
    for s in (-1, 1):                                             # muros das pontas e portão de orc
        for t in (-1, 1):
            cz = t * (GATE_HALF + POST_W + (BR_PAR + 0.7 - GATE_HALF - POST_W) * 0.5)
            ln = BR_PAR + 0.7 - GATE_HALF - POST_W
            d.box("ponta", stone, (s * BR_END, cz), (1.4, 3.0, ln), 0.0, 0.0)
            d.box("ponta", cap, (s * BR_END, cz), (1.7, 0.22, ln), 0.0, 3.0)
            for k in range(3):                                    # dentes no alto do muro
                d.cyl("ponta", dark, (s * BR_END, cz + (k - 1) * ln * 0.3), 0.5, 0.0, 0.9, 3.22, 4, 45.0)
            z.ob("wall", s * BR_END, cz, (1.6, 3.0, ln + 0.3), 0.0, visible=False)
            cp = (s * BR_END, t * (GATE_HALF + POST_W * 0.5))
            d.box("ponta", dark, cp, (2.4, 0.6, POST_W + 0.3), 0.0, 0.0)
            d.box("ponta", stone, cp, (2.1, 4.4, POST_W), 0.0, 0.0)
            d.box("ponta", cap, cp, (2.4, 0.26, POST_W + 0.3), 0.0, 4.4)
            d.cyl("ponta", d.m("presa", BONE), (cp[0], cp[1]), 0.34, 0.0, 1.9, 4.5, 5, 0.0, tilt=(-t * 24, 0))     # presas no alto
            z.ob("wall", cp[0], cp[1], (2.4, 4.4, POST_W + 0.2), 0.0, visible=False)
            # curral: parede de lado
            n0, n1 = BR_END + 0.4, BR_PEN_END + 1.2
            cn = (s * (n0 + n1) * 0.5, t * (BR_PEN_HALF + 0.6))
            d.box("curral", stone, cn, (n1 - n0, 2.6, 1.2), 0.0, 0.0)
            d.box("curral", cap, cn, (n1 - n0 + 0.1, 0.2, 1.44), 0.0, 2.6)
            z.ob("wall", cn[0], cn[1], (n1 - n0 + 0.4, 2.6, 1.4), 0.0, visible=False)
            for k in range(4):                                    # estacas de osso no alto da parede
                d.cyl("curral", d.m("presa", BONE), (s * (n0 + 1.2 + k * 2.6), t * (BR_PEN_HALF + 0.6)), 0.16, 0.0, 0.8, 2.8, 4)
            forge_bowl(d, (s * (BR_PEN_END + 0.6), t * (BR_PEN_HALF + 0.6)), 2.8, 0.8)
        cb = (s * (BR_PEN_END + 0.6), 0.0)
        d.box("curral", stone, cb, (1.2, 2.6, BR_PEN_HALF * 2 + 2.4), 0.0, 0.0)
        d.box("curral", cap, cb, (1.44, 0.2, BR_PEN_HALF * 2 + 2.5), 0.0, 2.6)
        z.ob("wall", cb[0], cb[1], (1.4, 2.6, BR_PEN_HALF * 2 + 2.6), 0.0, visible=False)
        d.box("ponta", d.m("viga", (0.33, 0.27, 0.24)), (s * BR_END, 0.0), (1.5, 0.8, GATE_HALF * 2 + 0.4), 0.0, 3.7)        # verga
        d.cyl("ponta", d.m("bronze", BRONZE), (s * (BR_END - 0.8), 0.0), 0.6, 0.6, 0.14, 4.1, 6, 90.0, tilt=(90, 0))
        hm = d.m("pano_couro", HIDE)
        hh = d.m("pano_couro_barra", tuple(k * 0.8 for k in HIDE))
        for t in (-1, 1):                                         # couros pendurados na face de dentro, um de cada lado do portão
            d.cloth("flamula", hm, (s * (BR_END - 0.75), t * 8.6 - 0.7), 1.4, 1.9, 90.0, 0.9, 0.0, "teeth", hh)
        rect(z, "curral_%s" % ("a" if s < 0 else "b"), s * (BR_END + 0.4), s * (BR_PEN_END + 0.2), 0.0, BR_PEN_HALF * 2 + 0.2, 0.0110,
             "patch_curral_ponte", act2_dress.floor_tone_colors(DECK, 0.12)[1])


def forge_bowl(d, c, y0, s=1.0):
    """Braseiro de forja de orc: cuba de bronze escuro com dentes, brasa dentro."""
    iron = d.m("forja_ferro", (0.24, 0.2, 0.2))
    d.cyl("tocha", iron, c, 0.34 * s, 0.7 * s, 0.5 * s, y0, 6, 30.0)
    for k in range(6):
        a = math.radians(k * 60.0)
        d.cyl("tocha", iron, (c[0] + math.cos(a) * 0.62 * s, c[1] + math.sin(a) * 0.62 * s), 0.13 * s, 0.0, 0.42 * s, y0 + 0.44 * s, 4)
    d.cyl("tocha", d.m("glow_brasa", (1.0, 0.56, 0.2)), c, 0.5 * s, 0.0, 0.9 * s, y0 + 0.4 * s, 6)


def bridge_cover(z, d):
    """Duas estátuas partidas de guerreiro orc (cobertura do meio) e quatro braseiros de forja sólidos."""
    stone, cap, dark = d.m("estatua", (0.6, 0.57, 0.56)), d.m("estatua_clara", (0.72, 0.69, 0.66)), d.m("pedra_esc", BASALT_D)
    bronze, bone = d.m("bronze", BRONZE), d.m("presa", BONE)
    w = BR_STATUE_W
    for i, (x, zz) in enumerate(BR_STATUES):                      # de frente para o sul (a câmera)
        d.box("estatua", dark, (x, zz), (w, 0.35, w), 0.0, 0.0)
        d.box("estatua", d.m("pedra", BASALT), (x, zz), (w - 0.4, 1.0, w - 0.4), 0.0, 0.35)
        d.box("estatua", d.m("pedra_capa", BASALT_L), (x, zz), (w - 0.2, 0.18, w - 0.2), 0.0, 1.35)
        d.box("estatua", bronze, (x, zz + w * 0.5 - 0.18), (1.5, 0.5, 0.1), 0.0, 0.6)                       # placa do pedestal
        if i == 0:                                                # a do norte: de pé, sem cabeça nem o braço direito
            for sx in (-1, 1):
                d.box("estatua", stone, (x + sx * 0.6, zz), (0.85, 1.3, 0.95), 0.0, 1.53)
            d.box("estatua", cap, (x, zz), (2.2, 0.55, 1.2), 0.0, 2.83)                                      # saiote
            d.box("estatua", bronze, (x, zz + 0.56), (0.6, 0.6, 0.12), 0.0, 2.8)                             # fivela
            d.cyl("estatua", stone, (x, zz), 1.0, 1.45, 1.05, 3.38, 4, 45.0)                                 # tronco em cunha
            d.rock("estatua", cap, (x - 1.3, zz), 0.52, 4.05, 0.8)                                           # ombreira
            d.box("estatua", stone, (x - 1.5, zz + 0.1), (0.5, 1.3, 0.55), 0.0, 2.95)                        # braço do machado
            d.cyl("estatua", dark, (x - 1.5, zz + 0.5), 0.09, 0.09, 2.5, 1.53, 5)                            # cabo
            d.box("estatua", bronze, (x - 1.5, zz + 0.5), (1.1, 0.7, 0.14), 0.0, 3.5)                        # lâmina
            d.cyl("estatua", stone, (x + 1.2, zz), 0.42, 0.2, 0.4, 4.1, 5, 0.0, tilt=(0, -30), jitter=0.2)   # toco do braço
            d.cyl("estatua", cap, (x, zz), 0.42, 0.26, 0.3, 4.43, 5, 0.0, jitter=0.25)                       # pescoço partido
        else:                                                     # a do sul: partida nos joelhos, o tronco e a cabeça caídos no pedestal
            d.box("estatua", stone, (x - 0.6, zz - 0.3), (0.85, 0.75, 0.95), 0.0, 1.53, tilt=(0, 4))
            d.box("estatua", stone, (x + 0.6, zz - 0.3), (0.85, 0.45, 0.95), 0.0, 1.53, tilt=(6, 0))
            d.cyl("estatua", cap, (x + 0.55, zz - 0.95), 0.9, 1.25, 0.95, 1.6, 4, 20.0, tilt=(0, 62))        # tronco tombado
            d.rock("estatua", cap, (x - 0.75, zz + 0.85), 0.62, 1.5, 0.9)                                    # cabeça
            for sx in (-1, 1):
                d.cyl("estatua", bone, (x - 0.75 + sx * 0.3, zz + 1.38), 0.11, 0.0, 0.5, 1.75, 4, 0.0, tilt=(35, 0))
        z.ob("wall", x, zz, (w, 4.7 if i == 0 else 2.8, w), 0.0, visible=False)
        for k in range(5):                                        # cascalho ao pé (sem colisão, dentro de 0,5 m do pedestal)
            a = k * 72.0 + i * 31.0
            q = (x + math.cos(math.radians(a)) * (w * 0.5 + 0.35), zz + math.sin(math.radians(a)) * (w * 0.5 + 0.35))
            d.rock("mini", stone, q, 0.18 + 0.05 * (k % 3), 0.0, 0.6)
    r = BR_BRAZIER_D * 0.5
    for (x, zz) in BR_BRAZIERS:
        d.cyl("forja", dark, (x, zz), r, r - 0.1, 0.35, 0.0, 8, 22.5)
        d.cyl("forja", d.m("pedra", BASALT), (x, zz), r - 0.2, r - 0.3, 0.7, 0.35, 8, 22.5)
        d.cyl("forja", d.m("pedra_capa", BASALT_L), (x, zz), r - 0.12, r - 0.12, 0.15, 1.05, 8, 22.5)
        forge_bowl(d, (x, zz), 1.2, 1.0)
        z.ob("pillar", x, zz, (BR_BRAZIER_D, 2.2, BR_BRAZIER_D), visible=False)


def build_bridge(export):
    zid = "pvp_bridge"
    z = Zone(zid, size=130.0, rim=(57.0, 2.0, 1.2, 0.8), seed=73, spawn=(0.0, 0.0), palette={
        "road": DECK, "street": DECK, "cliff_rock": BASALT, "cliff_rock_d": BASALT_D, "cliff_grass": (0.36, 0.33, 0.36),
        "hill_grass": (0.22, 0.21, 0.25), "wood": (0.33, 0.31, 0.35), "glow_lava": LAVA,
    })
    d = Dress(z, 73)
    z.cam_game = (0.0, 0.0)
    bridge_chasm(z, d)
    bridge_deck(z, d)
    bridge_walls(z, d)
    bridge_cover(z, d)
    grates = {t: grate(z, t, (s * BR_END, 0.0), 0.0 if s > 0 else 180.0, 3.4, (0.26, 0.22, 0.22)) for t, s in (("a", -1), ("b", 1))}
    d.flush()
    z.cliffs(snow=False)
    arena = {
        "id": zid, "name": NAMES[zid], "shape": "rect", "center": [0.0, 0.0], "half": [BR_HX, BR_HZ],
        "rune": [0.0, 0.0], "fire": {"center": [0.0, 0.0], "radius": 48.0},
        "spawns": {"a": [list(p) for p in spawn_points(BR_END + 0.7, -1)], "b": [list(p) for p in spawn_points(BR_END + 0.7, 1)]},
        "facing": {"a": [1.0, 0.0], "b": [-1.0, 0.0]},
        "pens": {"a": {"min": [-BR_PEN_END, -BR_PEN_HALF], "max": [-BR_END - 0.7, BR_PEN_HALF]},
                 "b": {"min": [BR_END + 0.7, -BR_PEN_HALF], "max": [BR_PEN_END, BR_PEN_HALF]}},
        "gates": {t: gate_info(z, t, BR_END, grates[t]) for t in ("a", "b")},
        "cover": [{"kind": "statue", "pos": [x, zz], "size": [BR_STATUE_W, BR_STATUE_W], "rot": 0.0} for x, zz in BR_STATUES]
                 + [{"kind": "brazier", "pos": [x, zz], "r": BR_BRAZIER_D * 0.5, "h": 2.2} for x, zz in BR_BRAZIERS],
        "catalog_hint": {"name": NAMES[zid], "ground": list(ABYSS), "ambient": [0.62, 0.56, 0.58], "sun": 0.8, "music": "citadel",
                         "grass": "nenhuma (o JSON tira a grama do mapa inteiro: disco de 66 m)",
                         "note": "o abismo é pintado (a sim é plana): chão do mapa na cor ABYSS para a borda não aparecer"},
    }
    markers(z, arena, [("brazier", x, zz, BR_BRAZIER_D * 0.5, 2.2) for x, zz in BR_BRAZIERS])
    data = z.finish(export, poi=(-30.0, 0.0), ground=ABYSS)
    inside = lambda x, zz: (abs(x) < BR_END and abs(zz) < BR_PAR) or (abs(zz) < BR_PEN_HALF + 0.2 and abs(x) < BR_PEN_END + 0.2)
    return z, data, inside, {"top": 104.0, "spots": {"centro": (0, 0), "portao_a": (-32, 0), "portao_b": (32, 0), "meio_a": (-17, 0), "meio_b": (17, 0)}}


# =====================================================================================================================
# pvp_garden — Jardim de Lumeria
# =====================================================================================================================
GD_H = 26.0                           # meia largura do jardim (52 m)
GD_WALL = 26.75                       # eixo da sebe de fora
GD_PEN_END = 36.6
GD_PEN_HALF = 6.0
GD_LOW_H = 1.4                        # sebes de dentro (baixas: a câmera vê por cima; para a sim tapam a linha de visão)
# sebes de dentro: (a, b) num quadrante; espelhadas nos eixos x e z (as que ficam sobre um eixo, só no outro)
GD_HEDGES = [((17.0, -4.0), (17.0, 4.0), "x"),          # biombo diante de cada portão
             ((6.0, 10.5), (15.0, 10.5), "xz"),         # corredores do meio
             ((8.0, 18.0), (19.0, 18.0), "xz"),         # corredores de fora
             ((0.0, 14.0), (0.0, 21.0), "z")]           # espigão norte / sul
GD_URNS = [(4.95, 4.95), (-4.95, 4.95), (4.95, -4.95), (-4.95, -4.95)]
GD_URN_D = 2.0

LAWN = (0.72, 0.78, 0.7)
MARBLE = (0.9, 0.88, 0.87)
MARBLE_D = (0.78, 0.76, 0.78)
HEDGE = [(0.26, 0.46, 0.34), (0.3, 0.52, 0.38)]
HEDGE_TOP = (0.4, 0.62, 0.46)
PEARL = (0.98, 0.93, 0.88)
OLD_GOLD = (0.8, 0.68, 0.42)
PORCELAIN = (0.95, 0.93, 0.9)
FLOWERS = [(0.96, 0.5, 0.66), (0.98, 0.76, 0.42), (0.72, 0.56, 0.94), (0.98, 0.92, 0.94)]
G_TREES = [(0.94, 0.76, 0.82), (0.84, 0.76, 0.94), (0.56, 0.74, 0.6), (0.96, 0.88, 0.7)]


def hedge(z, d, a, b, k=0, h=2.2, w=1.3, collide=True):
    """Lance de sebe aparada (o desenho do build_rift.hedge): corpo, topo claro, flores miúdas em alguns lances."""
    a, b = Vector(a), Vector(b)
    t = b - a
    mid = (a + b) * 0.5
    rot = along(t.x, t.y)
    c = (mid.x, mid.y)
    d.box("sebe", d.m("sebe_%d" % (k % 2), HEDGE[k % 2]), c, (t.length + 0.2, h, w), rot, 0.0)
    d.box("sebe", d.m("sebe_topo", HEDGE_TOP), c, (t.length + 0.2, 0.14, w * 0.78), rot, h)
    if k % 3 == 0:
        col = FLOWERS[(k // 3) % len(FLOWERS)]
        fm = d.m("sebe_flor_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col)
        f = Dress._xf(c, rot, (0, 0))
        for u in (-0.3, 0.05, 0.34):
            q = f(u * t.length, 0.2 if u > 0 else -0.25, 0)
            d.box("sebe", fm, (q.x, -q.y), (0.34, 0.16, 0.34), rot + 45.0, h + 0.1)
    if collide:
        z.ob("wall", mid.x, mid.y, (t.length, h, w + 0.2), rot, visible=False)


def hedge_run(z, d, a, b, k0=0, h=2.2, w=1.3, seg=4.4):
    """Sebe comprida em lances de ~`seg` m (cor alternada) com UM colisor."""
    a, b = Vector(a), Vector(b)
    n = max(1, int(round((b - a).length / seg)))
    for i in range(n):
        hedge(z, d, a + (b - a) * (i / n), a + (b - a) * ((i + 1) / n), k0 + i, h, w, collide=False)
    mid, t = (a + b) * 0.5, b - a
    z.ob("wall", mid.x, mid.y, (t.length + 0.2, h, w + 0.2), along(t.x, t.y), visible=False)


def lantern(d, c, h=3.0, y0=0.0):
    """Lanterna de pérola num poste claro (a luz de Lumeria)."""
    d.cyl("lanterna", d.m("lanterna_poste", MARBLE_D), c, 0.14, 0.09, h, y0, 6)
    d.cyl("lanterna", d.m("lanterna_poste", MARBLE_D), c, 0.3, 0.2, 0.25, y0, 6)
    d.box("lanterna", d.m("glow_lanterna_perola", PEARL), c, (0.46, 0.56, 0.46), 45.0, y0 + h)
    d.cyl("lanterna", d.m("lanterna_tampa", OLD_GOLD), c, 0.42, 0.0, 0.34, y0 + h + 0.56, 4, 45.0)


def urn_post(d, c, h=1.7):
    """Remate de porcelana na ponta de uma sebe: pilarete com filete de ouro velho e lanterna pequena."""
    d.box("porcelana", d.m("porcelana", PORCELAIN), c, (1.0, h, 1.0), 0.0, 0.0)
    d.box("porcelana", d.m("ouro_velho", OLD_GOLD), c, (1.1, 0.12, 1.1), 0.0, h - 0.3)
    d.box("porcelana", d.m("glow_lanterna_perola", PEARL), c, (0.4, 0.42, 0.4), 45.0, h)
    d.cyl("porcelana", d.m("ouro_velho", OLD_GOLD), c, 0.36, 0.0, 0.28, h + 0.42, 4, 45.0)


def garden_floor(z, d):
    rnd = d.rnd
    tones = act2_dress.floor_tone_colors(LAWN, 0.06)
    d.mottle([("relva_clara", tones[0]), ("relva_esc", tones[1])], [((0, 0), 50, 70)], y=0.0008, rmin=3.0, rmax=7.0)
    rect(z, "relva", -GD_H - 0.6, GD_H + 0.6, 0.0, GD_H * 2 + 1.2, 0.0050, "patch_relva_arena", LAWN)
    street(z, (0, 0), 39.0)
    lt, dk = d.m("patch_relva_a", tones[0]), d.m("patch_relva_b", tones[1])
    for i in range(46):
        q = (rnd.uniform(-24, 24), rnd.uniform(-24, 24))
        d.blob("mancha", (lt, dk)[i % 2], q, rnd.uniform(1.4, 3.2), 0.0060 + (i % 2) * 0.0008, 0.3, sx=rnd.uniform(1.0, 1.7), rot=rnd.uniform(0, 180))
    # passeios de mármore: o eixo portão-portão, o eixo norte-sul, o largo do centro e a volta por dentro da sebe
    rect(z, "passeio_eixo", -GD_PEN_END, GD_PEN_END, 0.0, 5.0, 0.0120, "patch_marmore", MARBLE)
    z.patch("largo", (0, 0), 8.4, MARBLE, y=0.0124)
    for t in (-1, 1):
        ribbon(z.coll, z.P + "chao_volta_z%d" % t, [V(-GD_H, t * 23.6), V(GD_H, t * 23.6)], 3.0, 0.0120, z.M["patch_marmore"])
        ribbon(z.coll, z.P + "chao_volta_x%d" % t, [V(t * 23.6, -GD_H), V(t * 23.6, -2.5)], 3.0, 0.0120, z.M["patch_marmore"])
        ribbon(z.coll, z.P + "chao_volta_xs%d" % t, [V(t * 23.6, 2.5), V(t * 23.6, GD_H)], 3.0, 0.0120, z.M["patch_marmore"])
    ml, md = act2_dress.floor_tones(d, "jardim", MARBLE, 0.1)
    for i in range(-7, 8):                                        # ladrilhos do eixo (tons do mármore)
        if i % 2:
            d.strip("mosaico", md, [V(i * 3.2 - 0.9, 0.0), V(i * 3.2 + 0.9, 0.0)], 4.4, 0.0130)
    for r, n, w in ((4.6, 16, 0.5), (7.6, 24, 0.36)):             # mosaico do largo: dois aros tracejados
        for j in range(n):
            a0 = math.tau * j / n + 0.04
            d.arc("mosaico", (ml, md)[j % 2], (0, 0), r, a0, a0 + math.tau / n - 0.08, w, 0.0138, 0.0, 0.6)
    for k in range(8):
        a = k * 45.0
        d.strip("mosaico", md, [V(*P(2.9, a)), V(*P(3.5, a)), V(*P(4.1, a))], 0.3, 0.0138, taper="point")
    for s in (-1, 1):                                             # pétalas de largada diante de cada portão
        for t in (-1, 1):
            d.strip("mosaico", md, [V(s * 22.0, t * 0.6), V(s * 22.0, t * 1.5), V(s * 22.0, t * 2.4)], 0.3, 0.0138)
    rune_spot(d, MARBLE, 2.2, 0.0150)


def garden_hedges(z, d):
    k = 0
    # sebe de fora (2,3 m), fechada em toda a volta menos nos dois portões
    W, hh = GD_WALL, 2.3
    for t in (-1, 1):
        hedge_run(z, d, (-W - 0.75, t * W), (W + 0.75, t * W), k, hh, 1.5)
        k += 5
        for s in (-1, 1):
            hedge_run(z, d, (s * W, t * (GATE_HALF + POST_W)), (s * W, t * W), k, hh, 1.5)
            k += 3
            # curral: sebe de lado
            hedge_run(z, d, (s * (W + 0.6), t * (GD_PEN_HALF + 0.75)), (s * (GD_PEN_END + 1.5), t * (GD_PEN_HALF + 0.75)), k, hh, 1.5)
            k += 2
    for s in (-1, 1):
        hedge_run(z, d, (s * (GD_PEN_END + 0.75), -GD_PEN_HALF - 0.75), (s * (GD_PEN_END + 0.75), GD_PEN_HALF + 0.75), k, hh, 1.5)
        k += 3
    fl = [d.m("pe_flor_%d" % i, c) for i, c in enumerate(FLOWERS)]      # flores miúdas ao pé da sebe de fora (sem colisão, rentes)
    n = 0
    for t in (-1, 1):
        for i in range(-10, 11):
            for u in (-0.5, 0.4):
                n += 1
                d.rock("mini", fl[(n // 3) % 4], (i * 2.4 + u, t * (GD_H - 0.28)), 0.2, 0.0, 0.8)
                if abs(i * 2.4 + u) > GATE_HALF + POST_W + 0.6:
                    d.rock("mini", fl[(n // 3 + 2) % 4], (t * (GD_H - 0.28), i * 2.4 + u), 0.2, 0.0, 0.8)
    # sebes de dentro (baixas), espelhadas
    ends = []
    for a, b, mir in GD_HEDGES:
        for sx in ((1, -1) if "x" in mir else (1,)):
            for sz in ((1, -1) if "z" in mir else (1,)):
                pa, pb = (a[0] * sx, a[1] * sz), (b[0] * sx, b[1] * sz)
                hedge_run(z, d, pa, pb, k, GD_LOW_H, 1.2, 3.2)
                k += 4
                ends += [pa, pb]
    for q in ends:                                                # remate de porcelana em cada ponta (dentro do colisor da sebe)
        urn_post(d, q, GD_LOW_H + 0.35)
        z.ob("pillar", q[0], q[1], (1.3, GD_LOW_H + 0.5, 1.3), visible=False)
    return ends


def garden_gate(z, d, tag, s):
    """Portão: dois pilares de porcelana com lanterna, arco de ouro velho; piso do curral em mármore escuro."""
    por, gold = d.m("porcelana", PORCELAIN), d.m("ouro_velho", OLD_GOLD)
    for t in (-1, 1):
        cp = (s * GD_WALL, t * (GATE_HALF + POST_W * 0.5))
        d.box("portao", d.m("marmore_esc", MARBLE_D), cp, (2.2, 0.5, POST_W + 0.3), 0.0, 0.0)
        d.box("portao", por, cp, (1.9, 3.6, POST_W), 0.0, 0.0)
        d.box("portao", gold, cp, (2.05, 0.16, POST_W + 0.15), 0.0, 3.0)
        d.box("portao", d.m("marmore_esc", MARBLE_D), cp, (2.2, 0.22, POST_W + 0.3), 0.0, 3.6)
        lantern(d, cp, 0.9, 3.82)
        z.ob("wall", cp[0], cp[1], (2.2, 3.6, POST_W + 0.2), 0.0, visible=False)
    for k in range(7):                                            # arco: sete aduelas de ouro velho
        a = math.radians(180.0 * (k + 0.5) / 7)
        zc, up = math.cos(a) * (GATE_HALF + 0.3), 3.3 + math.sin(a) * 1.3
        d.box("portao", gold, (s * GD_WALL, zc), (0.5, 0.34, 1.45), 0.0, up, tilt=(-math.degrees(a) + 90.0, 0))
    rect(z, "curral_%s" % tag, s * (GD_WALL + 0.75), s * (GD_PEN_END + 0.1), 0.0, GD_PEN_HALF * 2 + 0.2, 0.0090, "patch_marmore_curral", MARBLE_D)
    for t in (-1, 1):
        lantern(d, (s * (GD_PEN_END - 0.4), t * (GD_PEN_HALF - 0.5)), 2.6)
    return grate(z, tag, (s * GD_WALL, 0.0), 0.0 if s > 0 else 180.0, 3.0, OLD_GOLD)


def garden_centre(z, d):
    """Quatro fontes-urna de porcelana em volta do largo (cobertura redonda) — a runa fica livre no meio."""
    por, gold = d.m("porcelana", PORCELAIN), d.m("ouro_velho", OLD_GOLD)
    r = GD_URN_D * 0.5
    for i, (x, zz) in enumerate(GD_URNS):
        d.cyl("fonte", d.m("marmore_esc", MARBLE_D), (x, zz), r + 0.1, r, 0.3, 0.0, 8, 22.5)
        d.cyl("fonte", por, (x, zz), r - 0.12, r - 0.02, 0.5, 0.3, 8, 22.5)
        d.cyl("fonte", d.m("glow_lanterna_perola", PEARL), (x, zz), r - 0.14, r - 0.14, 0.04, 0.78, 8, 22.5)       # água de pérola
        d.cyl("fonte", gold, (x, zz), 0.16, 0.12, 0.9, 0.8, 6)
        d.cyl("fonte", por, (x, zz), 0.2, 0.5, 0.3, 1.6, 8, 22.5)
        d.cyl("fonte", d.m("glow_lanterna_perola", PEARL), (x, zz), 0.34, 0.0, 0.5, 1.9, 6)
        z.ob("pillar", x, zz, (GD_URN_D, 2.3, GD_URN_D), visible=False)


def garden_outside(z, d):
    """Por fora da sebe: lanternas, topiarias, flores gigantes e canteiros (só cenário; ninguém chega lá)."""
    rnd = d.rnd
    for t in (-1, 1):
        for i in range(-3, 4):
            lantern(d, (i * 8.4, t * (GD_WALL + 1.6)), 3.0)
        for i in (-2, -1, 1, 2):
            if abs(i) == 1:
                continue
            lantern(d, (t * (GD_WALL + 1.6), i * 8.4), 3.0)
    hm = [d.m("sebe_0", HEDGE[0]), d.m("sebe_1", HEDGE[1])]
    for i in range(26):                                           # topiarias em volta
        a = i * (360.0 / 26) + 7.0
        q = P(rnd.uniform(40.5, 44.0), a)
        if abs(q[1]) < 9.0 and abs(q[0]) > 30.0:
            continue
        d.cyl("topiaria", d.m("topiaria_pe", (0.5, 0.4, 0.34)), q, 0.14, 0.12, 0.5, 0.0, 5)
        if i % 2:
            d.cyl("topiaria", hm[i % 2], q, 0.95, 0.0, 2.1, 0.4, 7, i * 13.0)
        else:
            d.rock("topiaria", hm[(i // 2) % 2], q, 0.85, 0.45, 0.95)
            d.rock("topiaria", hm[(i // 2) % 2], q, 0.55, 1.55, 0.95)
    stem = d.m("flor_caule", (0.42, 0.62, 0.46))
    for i, (x, zz) in enumerate(((-32.0, -31.0), (32.0, -31.0), (-33.0, 30.0), (33.0, 30.0), (0.0, -33.5), (-16.0, -32.0), (16.0, -32.0))):
        hh = 3.4 + (i % 3) * 0.5                                  # flores gigantes: só ao norte e nos cantos (nada alto ao sul do jardim)
        if zz > 0:
            hh = 2.4
        col = FLOWERS[i % len(FLOWERS)]
        d.tube("flor", stem, [(x, 0.0, zz), (x + 0.3, hh * 0.55, zz + 0.2), (x, hh, zz)], 0.17, 0.1, 5)
        pm = d.m("flor_petala_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col)
        for k in range(6):
            a = 60.0 * k + i * 17.0
            q = (x + math.cos(math.radians(a)) * 0.82, zz + math.sin(math.radians(a)) * 0.82)
            d.box("flor", pm, q, (1.45, 0.14, 0.82), -a, hh, (0, -20))
        d.rock("flor", d.m("flor_miolo", OLD_GOLD), (x, zz), 0.44, hh + 0.02, 0.7)
    for t in (-1, 1):                                             # canteiros encostados por fora da sebe norte e sul
        for i in (-2, -1, 0, 1, 2):
            c = (i * 9.6 + 4.8 * 0, t * (GD_WALL + 4.4))
            d.box("canteiro", hm[0], c, (4.2, 0.55, 3.0), 0.0, 0.0)
            d.box("canteiro", d.m("canteiro_terra", (0.52, 0.44, 0.42)), c, (3.5, 0.6, 2.3), 0.0, 0.0)
            for k in range(6):
                col = FLOWERS[(i + k) % len(FLOWERS)]
                d.rock("canteiro", d.m("canteiro_flor_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col),
                       (c[0] - 1.1 + (k % 3) * 1.1, c[1] - 0.5 + (k // 3) * 1.0), 0.44, 0.5, 0.6)


def build_garden(export):
    zid = "pvp_garden"
    z = Zone(zid, size=110.0, rim=(50.0, 1.6, 1.0, 0.6), seed=79, spawn=(0.0, 0.0), palette={
        "road": (0.88, 0.86, 0.84), "street": (0.86, 0.85, 0.85), "cliff_rock": (0.8, 0.74, 0.86), "cliff_rock_d": (0.68, 0.62, 0.78),
        "cliff_grass": (0.44, 0.62, 0.5), "hill_grass": (0.56, 0.7, 0.58), "leaf": (0.5, 0.68, 0.56), "wood": (0.86, 0.82, 0.8),
    })
    d = Dress(z, 79)
    z.cam_game = (0.0, 0.0)
    garden_floor(z, d)
    ends = garden_hedges(z, d)
    grates = {t: garden_gate(z, d, t, s) for t, s in (("a", -1), ("b", 1))}
    garden_centre(z, d)
    garden_outside(z, d)
    d.flush()
    z.cliffs(snow=False)
    z.block((0, 0), 45.5)
    z.scatter("tree", [((0, 0), 48.5, 30)], 0, (1.8, 4.2, 1.8), G_TREES, margin=2.5, spacing=4.2)
    for o in z.data["obstacles"]:                                 # encosta sem neve nasce com árvore seca: vira copa pastel
        if o["kind"] == "dead_tree":
            o["kind"] = "tree"
            o["color"] = list(G_TREES[int(abs(o["pos"][0]) * 7) % len(G_TREES)])
    covers = []
    for a, b, mir in GD_HEDGES:
        for sx in ((1, -1) if "x" in mir else (1,)):
            for sz in ((1, -1) if "z" in mir else (1,)):
                pa, pb = (a[0] * sx, a[1] * sz), (b[0] * sx, b[1] * sz)
                covers.append({"kind": "hedge", "a": list(pa), "b": list(pb), "w": 1.4, "h": GD_LOW_H})
    arena = {
        "id": zid, "name": NAMES[zid], "shape": "rect", "center": [0.0, 0.0], "half": [GD_H, GD_H],
        "rune": [0.0, 0.0], "fire": {"center": [0.0, 0.0], "radius": 39.0},
        "spawns": {"a": [list(p) for p in spawn_points(GD_WALL + 0.75, -1)], "b": [list(p) for p in spawn_points(GD_WALL + 0.75, 1)]},
        "facing": {"a": [1.0, 0.0], "b": [-1.0, 0.0]},
        "pens": {"a": {"min": [-GD_PEN_END, -GD_PEN_HALF], "max": [-GD_WALL - 0.75, GD_PEN_HALF]},
                 "b": {"min": [GD_WALL + 0.75, -GD_PEN_HALF], "max": [GD_PEN_END, GD_PEN_HALF]}},
        "gates": {t: gate_info(z, t, GD_WALL, grates[t]) for t in ("a", "b")},
        "cover": covers + [{"kind": "fountain", "pos": [x, zz], "r": GD_URN_D * 0.5, "h": 2.3} for x, zz in GD_URNS],
        "catalog_hint": {"name": NAMES[zid], "ground": list(LAWN), "ambient": [0.86, 0.82, 0.88], "sun": 1.0, "music": "lumeria",
                         "grass": "fora do jardim (o JSON tira a grama até 39 m do centro)"},
    }
    markers(z, arena, [("fountain", x, zz, GD_URN_D * 0.5, 2.3) for x, zz in GD_URNS])
    data = z.finish(export, poi=(-20.0, 0.0), ground=LAWN)
    inside = lambda x, zz: (abs(x) < GD_WALL and abs(zz) < GD_WALL) or (abs(zz) < GD_PEN_HALF + 0.2 and abs(x) < GD_PEN_END + 0.2)
    return z, data, inside, {"top": 86.0, "spots": {"centro": (0, 0), "portao_a": (-22, 0), "portao_b": (22, 0), "norte": (0, -15), "sul": (0, 15)}}


# =====================================================================================================================
BUILDERS = {"pvp_pit": build_pit, "pvp_bridge": build_bridge, "pvp_garden": build_garden}


def _pv_vcol():
    """Só para a foto: a cor de vértice dos lotes vira material da MESMA cor crua dos materiais comuns (o render_views
    lineariza só os lotes, e a mancha de chão a 93% do tom saía quase preta ao lado da areia)."""
    cache = {}
    for o in bpy.context.scene.objects:
        me = o.data if o.type == "MESH" else None
        if me is None or not me.materials or me.materials[0] is None or not me.materials[0].name.startswith("det_vcol"):
            continue
        att = me.color_attributes.get("Col")
        if att is None:
            continue
        me.materials.clear()
        slots = {}
        for poly in me.polygons:
            c = att.data[poly.loop_start].color
            key = (round(c[0], 3), round(c[1], 3), round(c[2], 3))
            if key not in slots:
                if key not in cache:
                    m = bpy.data.materials.new("pv_det_%d" % len(cache))
                    m.diffuse_color = (key[0], key[1], key[2], 1.0)
                    cache[key] = m
                slots[key] = len(me.materials)
                me.materials.append(cache[key])
            poly.material_index = slots[key]


def shots(z, out_dir, zid, view):
    """Fotos de revisão: de cima (ortográfica, só a arena) e a câmera do jogo (52 graus, 24 m) em cada ponto + uma com
    o giro de 45 graus do jogo no centro."""
    import render_views
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    _pv_vcol()
    for o in list(sc.collection.objects):                         # os vazios de colisão atrapalham nada na foto; só as câmeras velhas
        if o.name.startswith("CAM_h_"):
            bpy.data.objects.remove(o, do_unlink=True)
    cams = []
    for name, pos in view["spots"].items():
        for yaw in ((0.0, 45.0) if name == "centro" else (0.0,)):
            cn = "CAM_h_%s%s" % (name, "_yaw45" if yaw else "")
            cd = bpy.data.cameras.new(cn)
            cd.lens_unit = "FOV"
            cd.angle = math.radians(56)
            cd.clip_start = 2.0
            co = bpy.data.objects.new(cn, cd)
            tgt = Vector((pos[0], -pos[1], 0.8))
            ya = math.radians(yaw)
            back = Vector((math.sin(ya), -math.cos(ya), 0.0)) * (math.cos(math.radians(52)) * 24)
            co.location = tgt + back + Vector((0, 0, math.sin(math.radians(52)) * 24))
            co.rotation_euler = (math.radians(38), 0, ya)
            sc.collection.objects.link(co)
            cams.append(cn)
    bpy.data.objects["CAM_top"].data.ortho_scale = view["top"]
    render_views.render(out_dir, zid, cams=("CAM_top",), size=1400)
    render_views.render(out_dir, zid, cams=tuple(cams), size=900)


def build(export=False, only=None, shots_dir=None):
    for zid in IDS:
        if only and zid not in only:
            continue
        z, data, inside, view = BUILDERS[zid](export)
        for o in list(z.sc.collection.objects):                   # o nome do contrato para cobertura redonda é OB_circle_*
            if o.name.startswith("OB_box_pillar_"):
                bpy.data.objects.remove(o, do_unlink=True)
        walk_check(data, inside)
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in z.coll.objects if o.type == "MESH")
        print("%s: %d objetos, %d triangulos, %d colisores" % (zid, len(z.coll.objects), tris, sum(1 for o in data["obstacles"] if not o["visible"])))
        if shots_dir:
            shots(z, shots_dir, zid, view)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--only=")), None)
    sdir = next((a.split("=", 1)[1] for a in args if a.startswith("--shots=")), None)
    if not only or len(only) != 1 or only[0] not in IDS:
        print("build_pvp: passe --only=<um id> (um mapa por processo): " + ", ".join(IDS))
    else:
        build(export="--export" in args, only=only, shots_dir=sdir)
