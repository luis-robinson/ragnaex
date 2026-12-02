"""A Cidadela do Trono (throne_citadel, Ato V "O Tributo", Lv 59-60): o pátio murado atrás do Portão do Trono das
Forjas de Bronze, onde o Campeão Eterno guarda o assento do deus.
GDD design/gdd/ato5-tributo-55-60.md (§0 D9/D10/D15, §2.2, §2.3, §3.2, §3.3, §4.1, §7.2). Zona em LAÇO (como o hive_core):
tudo liga em anel, nenhum beco acidental. Chegada a SUL-SUDOESTE (as Forjas saem pelo rumo 45; aqui a garganta fica no
rumo 205), o Campeão ao NORTE e, atrás dele, o Trono.

  * SSO       Posto da Aliança na entrada (hub pequeno): frisas, pavilhões de lona, a torre de vigia. O cristal chega em
              S4 (`if hx5_champion`): `crystal_hint` + lote `s4_cristal`.
  * EIXO      Rampa de Terraços: a estrada do sul sobe ao Pátio das Lâminas e dali ao adro da Arena cruzando quatro
              terraços (muros de arrimo baixos em arco, degraus pintados na passagem). VISUAL: a sim é plana.
  * CENTRO    Pátio das Lâminas: largo redondo com cinco lâminas quebradas fincadas (a coroa do deus em volume) e a
              volta de estrada em torno.
  * OESTE     Galeria dos Campeões: seis nichos de muro baixo ao longo do anel, um por Eco Votivo (ecos FIXOS, §3.3).
  * LESTE     Câmara de Armas: pátio murado com cavaletes, bonecos de armadura e a bigorna.
  * NORTE     Arena do Campeão: arena redonda de 20 m (nada sólido dentro), muro baixo com o vão ao sul, arquibancada só
              na metade norte, os quatro pousos dos Braseiros da Aliança e, atrás, o TRONO RUBRO no alto (marco; visual).
  * NORDESTE  Porta do Trono (throne_heart, S4 = hx5_champion): folhas de bronze fechadas antes, abertas depois.
  * BORDA     as muralhas da Cidadela (9 m, torres com brasa) encostadas no penhasco.

Leitura de cima: pedra cinza com estradas e largos de laje clara, capas de bronze nos muros baixos (<= 3 m perto do
caminho), o disco claro da Arena ao norte, os arcos dos terraços no eixo. Tinta de chão só em tons do PRÓPRIO chão;
NENHUM vermelho no chão (§2.2, §4.3, AC5-24: `act5_dress.red_conflicts`). Brilho só em volume (braseiros, âmbar).

Pilha de planos (mm): manchas do vale 0,8/1,6/2,4 · faixa clara dos terraços 3,2 · sombra do arrimo 3,6 · largos e
arena 5,2 (tons da arena 5,6; pousos dos braseiros 6,0/6,4) · chão do Posto e dos lugares 6,0 · fuligem dos altares 6,6 ·
acostamento 9,8 · estrada 12 · degraus pintados dos terraços 12,8 · largos de estrada 14.

Estágios (data["stage_tags"]; lote com tag nunca colide):
  s4_cristal (hx5_champion): o pedestal do cristal no Posto
  s0_porta (até hx5_champion) / s4_porta (hx5_champion): as folhas da Porta do Trono fechadas / abertas
O mapa só abre em S3 (hx5_foundry, depois de hx5_arena): tudo Ungido (`<família>_g2`), sem troca de grau. Os altares da
Cidadela NÃO secam em S4 (§2.3: "cidadela e raide continuam").

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_throne_citadel <pasta_png> --export
    (CITADEL_POI=<arena|posto|galeria|armas|patio|rampa|porta|trono|chegada>; CITADEL_STAGE=<s3|s4> esconde, só na foto,
     os lotes do outro estágio; ZONE_POI_DIST=<m> afasta a CAM_poi; ZONE_PV_SPAWN=0 tira os discos)
"""
import json
import math
import os
import random

from mathutils import Vector

import act2_dress
import act3_fields
import act5_dress as a5
import act5_fields as af
import act5_ready
import nature
import places
import throne_dress as td
import zone_lib
from act4_dress import H, facing, loc, tang
from act5_fields import CHAMPION_Q, FOUNDRY_Q
from dress import Dress
from zone_lib import Zone, along, angdiff, poly_dist

ZONE = "throne_citadel"
ARRIVE_DEG = 115.0                       # graus do jogo (x = cos, z = sin): sul-sudoeste (rumo 205)
POST, HUB_R = (-16.0, 70.0), 12.0        # Posto da Aliança
HUB_GATES = [150.0, -110.0, -40.0]       # a chegada, o anel a oeste e o anel ao sul
COURT, COURT_R, LOOP_R = (0.0, 4.0), 9.0, 13.5         # Pátio das Lâminas e a volta de estrada
ARENA, ARENA_R = (0.0, -64.0), 20.0      # Arena do Campeão
ADRO = (0.0, -38.0)
THRONE_LM = (0.0, -102.0)                # o Trono Rubro (marco), atrás da arena
DOOR, HEART_FRONT = (76.0, -58.0), tuple(places.DUNGEONS["throne_heart"]["return"])
ARMORY, ARMORY_R = (75.0, 4.0), 11.5     # Câmara de Armas
RING = [(0.0, -38.0), (28.0, -37.0), (50.0, -28.0), (60.0, -10.0), (60.0, 14.0), (48.0, 36.0), (24.0, 48.0), (0.0, 50.0),
        (-24.0, 48.0), (-48.0, 36.0), (-60.0, 14.0), (-60.0, -10.0), (-50.0, -28.0), (-28.0, -37.0), (0.0, -38.0)]
TERRACES = [42.0, 29.0, -18.0, -28.5]    # z do eixo em que cada terraço cruza a estrada (arcos centrados no Trono)
ALTARS = [(-35.0, 15.0), (37.0, 15.0), (-34.0, -11.0)]      # entre os arcos dos terraços (nenhum em cima de muro)
BOSS_ID = td.BOSS[ZONE]
MOBS = {k: v + "_g2" for k, v in af.FAMILIES.items()}

GROUND = (0.5, 0.49, 0.48)               # pedra cinza (sugestão de MapDef.ground_color)
PAVE = (0.63, 0.61, 0.57)                # estradas e largos: laje clara
ARENA_FLOOR = (0.6, 0.58, 0.54)
POST_FLOOR = (0.7, 0.67, 0.6)


def forge_arrive():
    """Chegada nas Forjas de quem volta da Cidadela: o `arrive` da passagem futura do JSON de field_forge (WP4)."""
    with open("%s/data/zones/field_forge.json" % zone_lib.ROOT, encoding="utf-8") as f:
        d = json.load(f)
    p = next(q for q in d.get("future_portals", []) + d["portals"] if q["target_map"] == ZONE)
    return tuple(p.get("arrive") or d["arrive_from_throne_citadel"])


def road_gaps(z, c, r):
    """Rumos (graus do jogo) em que alguma estrada cruza o círculo de raio `r` em volta de `c`."""
    c = Vector(c)
    out = []
    for poly in z.road_polys.values():
        for i in range(len(poly) - 1):
            d0, d1 = (poly[i] - c).length - r, (poly[i + 1] - c).length - r
            if (d0 < 0.0) != (d1 < 0.0):
                p = poly[i] + (poly[i + 1] - poly[i]) * (abs(d0) / max(1e-6, abs(d0) + abs(d1)))
                g = math.degrees(math.atan2(p.y - c.y, p.x - c.x))
                if all(abs((g - o + 180.0) % 360.0 - 180.0) > 8.0 for o in out):
                    out.append(g)
    return out


# ---------------------------------------------------------------------------------------------------------------
# peças
# ---------------------------------------------------------------------------------------------------------------
def post(z, d, d_s4):
    """Hub: o Posto da Aliança (o hub de campo dos Batedores, com as flâmulas de três povos). Devolve o ponto do cristal."""
    crystal, npcs = a5.field_hub(z, d, d_s4, POST, HUB_R, HUB_GATES, "scouts")
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for nid, p, a in (("citadel_post_captain", npcs[0], -128.0), ("citadel_post_quartermaster", npcs[1], -36.0), ("citadel_post_medic", npcs[2], 128.0)):
        z.npc(nid, p[0], p[1], fc(a) + 180.0)                 # ids provisórios: capitã (missões), intendente (reparo/venda), curandeira
    for k, (pid, a) in enumerate((("aurora", 20.0), ("kharzun", 95.0), ("elfos", 200.0))):
        d.flag(H(HUB_R + 1.2, a, POST), a5.PEOPLE_COL[pid], h=5.0, rot=20.0 * k, tatter=False, w=1.1, drop=1.8, pole=(0.5, 0.4, 0.3), g="hub")
    z.cam_game = POST
    return crystal


def court(z, d):
    """Pátio das Lâminas: largo redondo com cinco lâminas quebradas fincadas num soco baixo (4-6 m: a coroa do deus em
    volume, sem a gota), anéis em tons do chão e braseiros."""
    c = COURT
    z.patch("patio_laminas", c, COURT_R + 1.0, ARENA_FLOOR, y=af.Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, "patio_laminas", ARENA_FLOOR, 0.1)
    for j in range(8):
        a0 = math.tau * j / 8
        d.arc("patio_laminas", dk if j % 2 else lt, c, COURT_R - 1.4, a0 + 0.05, a0 + 0.7, 0.6, af.Y_ARENA, 0.2)
    d.cyl("patio", d.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), c, 4.4, 4.0, 0.5, 0.0, 10)
    d.cyl("patio", d.m("trono_pedra_clara", td.STONE), c, 3.4, 3.2, 0.4, 0.5, 10)
    d.tall(c)
    for k, (a, hh, ln) in enumerate(((10.0, 4.6, 10.0), (84.0, 5.8, 6.0), (150.0, 4.0, 14.0), (222.0, 6.4, 8.0), (300.0, 5.0, 12.0))):
        td.broken_blade(d, "patio", H(2.0, a, c), hh, ln, a, 0.9, a5.BRONZE_D if k % 2 else a5.BRONZE)
    d.tall()
    z.ob("pillar", c[0], c[1], (8.4, 6.0, 8.4), visible=False)
    for a in (45.0, 135.0, 225.0, 315.0):
        q = H(COURT_R - 0.6, a, c)
        td.brazier_post(d, q, 1.5, 1.1)
        d.solid(q[0], q[1], 0.9, 0.9, 2.0)
    z.block(c, LOOP_R + 3.0)


def terraces(z, d):
    """Rampa de Terraços (VISUAL: a sim é plana): quatro arcos centrados no Trono cruzam o eixo. Cada um = muro de arrimo
    baixo (1,1-1,4 m, colide) em lances com três passagens (a do eixo com degraus pintados e braseiros), a faixa clara
    do patamar de cima e a sombra do arrimo embaixo, as duas em tons do chão. Devolve a dica para o JSON."""
    T = Vector(THRONE_LM)
    lt, dk = act2_dress.floor_tone_colors(GROUND, 0.1)
    m_lt, m_dk = d.m("patch_terraco_claro", lt), d.m("patch_terraco_sombra", dk)
    s_lt, s_dk = d.m("patch_degrau_claro", act2_dress.floor_tone_colors(PAVE, 0.08)[0]), d.m("patch_degrau_esc", act2_dress.floor_tone_colors(PAVE, 0.12)[1])
    out, n_seg = [], 0
    for k, zc in enumerate(TERRACES):
        R = zc - T.y
        half = math.asin(min(0.95, 36.0 / R))
        n = max(8, int(2 * half * R / 3.0))
        pts = [Vector((T.x + math.sin(-half + 2 * half * i / n) * R, T.y + math.cos(-half + 2 * half * i / n) * R)) for i in range(n + 1)]
        d.strip("terraco", m_lt, [p + (T - p).normalized() * 1.9 for p in pts], 3.2, 0.0032, 0.25, taper=True)       # patamar de cima (lado do Trono)
        d.strip("terraco", m_dk, [p - (T - p).normalized() * 1.0 for p in pts], 1.3, 0.0036, 0.2, taper=True)        # sombra do arrimo
        for i in range(n):
            a, b = pts[i], pts[i + 1]
            mid = (a + b) * 0.5
            if any(poly_dist(mid, poly) < zone_lib.ROAD_W * 0.5 + 2.6 for poly in z.road_polys.values()):
                continue                                      # passagem das estradas
            if 15.0 < abs(mid.x) < 20.5:
                continue                                      # as duas passagens de lado (nenhum terraço fecha nada)
            if any((mid - c).length < r + 1.0 for c, r in z.blocked):
                continue
            td.low_wall(z, d, a, b, i + k, 1.25, 1.0, g="terraco_muro", stone=td.STONE_D, cap=a5.BRONZE_D)
            n_seg += 1
        for j in range(3):                                    # degraus pintados na passagem do eixo (acima da estrada)
            zz = zc + 0.9 * (j - 1)
            d.strip("degrau", s_dk if j % 2 else s_lt, [Vector((-2.6, zz)), Vector((0.0, zz - 0.05)), Vector((2.6, zz))], 0.5, 0.0128, 0.0)
        for s in (-1, 1):
            q = (s * 4.6, zc - 0.4)
            if d.ok(q[0], q[1], 0.5, road=0.2):
                td.brazier_post(d, q, 1.3, 0.9)
                d.solid(q[0], q[1], 0.9, 0.9, 2.0)
        out.append({"z": zc, "radius": round(R, 1), "half_x": round(math.sin(half) * R, 1)})
    return out, n_seg


def niche(z, d, q, out_dir, k=0, echo=""):
    """Nicho da Galeria dos Campeões: muro baixo em U (2,6 m) aberto para a estrada, placa de bronze, o pouso vazio onde
    o Eco fica de pé (pintado em tons do chão) e, atrás do muro, o mastro do estandarte. Devolve o ponto do Eco."""
    rot = facing(-out_dir.x, -out_dir.y)                      # a frente (+yb) olha para a estrada
    c = (q.x, q.y)
    at = lambda x, yb: loc(c, rot, x, yb)
    td.low_wall(z, d, at(-2.6, -2.2), at(2.6, -2.2), k, 2.6, 1.0, g="nicho")
    for s in (-1, 1):
        td.low_wall(z, d, at(s * 2.8, -2.2), at(s * 2.8, 0.6), k + 1, 2.0, 0.9, g="nicho")
        td.brazier_post(d, at(s * 2.9, 1.6), 1.3, 0.9)
        d.solid(*at(s * 2.9, 1.6), 0.9, 0.9, 2.0)
    d.blob("nicho_largo", d.m("patch_galeria_piso", ARENA_FLOOR), at(0.0, 1.0), 5.4, af.Y_ARENA, 0.06, 22)      # o largo do nicho (conta de um colar)
    lt, dk = act2_dress.floor_tones(d, "nicho", ARENA_FLOOR, 0.12)
    d.blob("nicho_pouso", dk, c, 2.0, af.Y_PLACE, 0.05, 16)
    d.blob("nicho_pouso", lt, c, 1.3, af.Y_PLACE + 0.0004, 0.05, 12)
    d.box("nicho", d.m("nicho_placa", a5.BRASS), at(0.0, -1.62), (1.6, 0.5, 0.08), rot, 1.5)
    d.flag(at(0.0, -3.4), a5.VOTIVE_RUST if k % 2 else a5.VOTIVE_CLOTH, h=5.4, rot=rot, tatter=True, w=1.3, drop=2.4, pole=a5.IRON_D, g="nicho")
    d.reserve(c[0], c[1], 3.6)
    z.block(c, 5.0)
    return [round(c[0], 1), round(c[1], 1)]


def gallery(z, d, ring):
    """Galeria dos Campeões: seis nichos ao longo do trecho OESTE do anel, alternando os lados, a ~12 m um do outro
    (vizinhos a 16 m+: um Eco não puxa o outro). Devolve [(eco, ponto)]."""
    seg = [p for p in ring if p.x < -40.0 and -27.0 < p.y < 35.0]
    seg.sort(key=lambda p: p.y)
    out, acc, k, last = [], 100.0, 0, None
    for i in range(1, len(seg) - 1):
        acc += (seg[i] - seg[i - 1]).length
        if acc < 11.4 or k >= len(af.ECHOES):
            continue
        acc = 0.0
        t = (seg[i + 1] - seg[i - 1]).normalized()
        nr = Vector((-t.y, t.x))
        if (seg[i] + nr).length < seg[i].length:
            nr = -nr                                          # nr = para FORA do anel
        s = 1 if k % 2 == 0 else -1
        q = seg[i] + nr * s * 7.6
        if any(poly_dist(q, poly) < 6.0 for name, poly in z.road_polys.items() if name != "anel"):
            acc = 100.0
            continue
        out.append((af.ECHOES[k], niche(z, d, q, nr * s, k, af.ECHOES[k])))
        k += 1
    d.strip("galeria", d.m("patch_galeria_piso", ARENA_FLOOR), seg, 13.0, af.Y_PATCH, 0.1, taper=True)       # a laje da Galeria por baixo do anel
    z.data["roads"].append({"kind": "street", "w": 13.0, "pts": [[round(p.x, 2), round(p.y, 2)] for p in seg[::3]]})
    acc, j = 3.0, 0
    for i in range(1, len(seg) - 1):                          # colunata baixa (2,4 m) nas beiras da laje, fora dos nichos
        acc += (seg[i] - seg[i - 1]).length
        if acc < 6.0:
            continue
        acc = 0.0
        t = (seg[i + 1] - seg[i - 1]).normalized()
        nr = Vector((-t.y, t.x))
        for s in (-1, 1):
            q = seg[i] + nr * s * 5.4
            if any(math.hypot(q.x - e[1][0], q.y - e[1][1]) < 6.4 for e in out) or not d.ok(q.x, q.y, 0.6, road=0.6):
                continue
            d.cyl("galeria", d.m("trono_pedra_clara", td.STONE), (q.x, q.y), 0.5, 0.44, 2.2, 0.0, 8)
            d.cyl("galeria", d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), (q.x, q.y), 0.62, 0.62, 0.2, 2.2, 8)
            d.solid(q.x, q.y, 1.0, 1.0, 2.4)
            j += 1
    return out


def armory(z, d):
    """Câmara de Armas: pátio murado (muro baixo, vãos a oeste e a noroeste) com cavaletes, bonecos de armadura com
    escudo de bronze, a bigorna e a pedra de amolar no meio, caixotes de lâminas."""
    c, r = ARMORY, ARMORY_R
    z.patch("camara_armas", c, r, ARENA_FLOOR, y=af.Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, "camara_armas", ARENA_FLOOR, 0.1)
    for k in range(3):                                        # juntas das lajes
        zz = c[1] - r * 0.5 + k * r * 0.5
        d.strip("camara_armas", dk if k % 2 else lt, [Vector((c[0] - r * 0.75, zz)), Vector((c[0], zz)), Vector((c[0] + r * 0.75, zz))], 0.45, af.Y_ARENA, 0.1)
    td.wall_ring(z, d, c, r + 0.8, [180.0, 232.0], half=3.4, h=2.6, seg=3.0)
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for k, a in enumerate((-70.0, -35.0, 0.0, 35.0, 70.0, 105.0, 140.0, -105.0)):
        q = H(r - 2.2, a, c)
        if k % 2 == 0:
            d.weapon_rack(q, fc(a), g="armas")
            a5.solid_box(z, d, q[0], q[1], 2.4, 0.8, 1.6, tang(a))
        else:
            d.drill_post(q, fc(a), g="armas", shield=a5.BRONZE_D)
            d.solid(q[0], q[1], 1.0, 1.0, 1.8)
    anv = (c[0] + 1.5, c[1] - 1.0)
    d.box("armas", d.m("bigorna", a5.IRON_D), anv, (1.3, 0.7, 0.6), 30.0, 0.0)
    d.box("armas", d.m("bigorna", a5.IRON_D), anv, (1.7, 0.3, 0.7), 30.0, 0.7)
    d.cyl("armas", d.m("trono_pedra_clara", td.STONE), (c[0] - 1.4, c[1] + 1.0), 0.7, 0.7, 0.3, 0.6, 10, 0.0, tilt=(90, 0))      # pedra de amolar
    d.box("armas", d.m("cavalete", (0.4, 0.3, 0.22)), (c[0] - 1.4, c[1] + 1.0), (0.3, 0.9, 1.0), 0.0, 0.0)
    d.solid(c[0], c[1], 4.4, 3.4, 1.2)
    for k, a in enumerate((18.0, 88.0, -52.0)):
        q = H(r - 4.6, a, c)
        d.crate(q, 1.0, 20.0 * k, g="armas")
        for j in range(3):
            a5.sword(d, "armas", (q[0] + 0.25 * (j - 1), q[1] + 0.2), 1.1, 6.0 + 4.0 * j, 40.0 * j, 30.0 * j, blade=a5.STEEL, guard=a5.BRASS)
        d.solid(q[0], q[1], 1.3, 1.3, 1.0)
    for a in (-145.0, 60.0):
        d.flag(H(r + 2.6, a, c), a5.VOTIVE_RUST, h=5.2, rot=-a, tatter=True, w=1.2, drop=2.2, pole=a5.IRON_D, g="armas")
    z.block(c, r + 3.0)


def champion_arena(z, d):
    """Arena do Campeão: 20 m de raio (nada sólido dentro) em tons de laje clara; muro baixo com o vão ao sul; a
    arquibancada (dois degraus) só na metade NORTE (nada tapa a luta: a câmera olha do sul); os quatro pousos dos
    Braseiros da Aliança (a 12 m do centro, nas diagonais), pintados em tons do próprio chão. Devolve os pousos."""
    c, R = ARENA, ARENA_R
    a5.arena(z, d, "arena_campeao", c, R, ARENA_FLOOR, rings=(0.45, 0.82))
    z.patch("adro", ADRO, 6.5, ARENA_FLOOR, y=af.Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, "arena_campeao_pouso", ARENA_FLOOR, 0.13)
    braziers = [H(12.0, a, c) for a in (45.0, 135.0, 225.0, 315.0)]
    for q in braziers:
        d.blob("pouso", dk, q, 3.5, af.Y_PLACE, 0.03, 26)
        d.blob("pouso", lt, q, 2.9, af.Y_PLACE + 0.0004, 0.03, 22)
        d.arc("pouso", dk, q, 1.2, 0.0, math.tau, 0.3, af.Y_PLACE + 0.0008, 0.05, 1.0)
    d.arc("arena_campeao", dk, c, 3.0, 0.0, math.tau, 0.35, af.Y_PLACE, 0.1, 1.2)        # onde o Campeão espera
    td.wall_ring(z, d, c, R + 1.6, [90.0], half=4.8, h=2.3, seg=3.0, w=1.3)
    st, stt = d.m("degrau_%d" % int(td.STONE_D[0] * 100), td.STONE_D), d.m("degrau_topo", td.STONE)
    for k, (off, hh) in enumerate(((3.6, 3.2), (5.6, 4.2))):   # arquibancada da metade norte (atrás do muro)
        rr = R + off
        n = int(math.pi * rr / 3.4)
        for i in range(n):
            a = -172.0 + 164.0 * (i + 0.5) / n
            q = H(rr, a, c)
            d.box("arquibancada", st, q, (3.3, hh, 1.9), tang(a), 0.0)
            d.box("arquibancada", stt, q, (3.3, 0.1, 1.6), tang(a), hh)
        z.block(c, rr + 2.0)
    for i, a in enumerate(range(-160, -19, 20)):               # estandartes e braseiros altos no topo da arquibancada
        q = H(R + 7.4, float(a), c)
        if i % 2:
            d.flag(q, a5.VOTIVE_RUST, h=8.4, rot=-float(a) - 90.0, tatter=True, w=1.5, drop=3.4, pole=a5.IRON_D, g="arquibancada")
        else:
            d.cyl("arquibancada", d.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), q, 0.8, 0.6, 5.6, 0.0, 6)
            d.cyl("arquibancada", d.m("braseiro_bacia", a5.IRON_D), q, 0.7, 1.1, 0.5, 5.6, 8)
            d.cyl("arquibancada", d.m("glow_brasa", a5.EMBER), q, 0.8, 0.0, 1.4, 6.0, 6)
    for a in range(-170, -9, 8):                              # colisor da arquibancada (um arco de caixas)
        q = H(R + 4.8, float(a), c)
        z.ob("wall", q[0], q[1], (3.6, 4.0, 4.4), tang(float(a)), visible=False)
    for a in (22.0, 58.0, 122.0, 158.0):                      # metade sul: só braseiros baixos
        q = H(R + 3.4, a, c)
        td.brazier_post(d, q, 1.5, 1.1)
        z.ob("pillar", q[0], q[1], (0.9, 2.0, 0.9), visible=False)
    z.block(c, R + 9.0)
    z.block(ADRO, 8.0)
    return braziers


def throne_landmark(z, d, c=THRONE_LM):
    """MARCO: o Trono Rubro, no alto atrás da Arena (norte: nunca fica entre a câmera e a luta). Três degraus de pedra
    encostados no penhasco, o assento de bronze vazio (espaldar de 9 m, braços longos) e, por trás do espaldar, a coroa
    de cinco lâminas quebradas. Sem rosto, sem figura: o deus não está sentado aqui (ele é a raide). Malha própria
    (`d.tall`). Sim plana: só um colisor no pé. Devolve a altura."""
    stone, stone_l = d.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), d.m("trono_pedra_clara", td.STONE)
    br, brd, brass = d.m("trono_bronze", a5.BRONZE), d.m("trono_bronze_esc", a5.BRONZE_D), d.m("trono_latao", a5.BRASS)
    d.tall(c)
    for k, (sx, sz, hh) in enumerate(((30.0, 15.0, 3.6), (22.0, 11.0, 3.4), (15.0, 8.0, 3.0))):
        y0 = sum(v[2] for v in ((30.0, 15.0, 3.6), (22.0, 11.0, 3.4), (15.0, 8.0, 3.0))[:k])
        d.box("trono_rubro", stone if k % 2 == 0 else stone_l, (c[0], c[1] - 1.2 * k), (sx, hh, sz), 0.0, y0)
        d.box("trono_rubro", brd, (c[0], c[1] - 1.2 * k), (sx + 0.4, 0.28, sz + 0.4), 0.0, y0 + hh)
    for k in range(9):                                        # a escadaria do meio (visual)
        d.box("trono_rubro", stone_l, (c[0], c[1] + 8.6 - 0.9 * k), (5.0, 1.1 * (k + 1), 0.9), 0.0, 0.0)
    y = 10.0
    seat = (c[0], c[1] - 2.6)
    d.box("trono_rubro", brd, seat, (8.0, 2.6, 5.6), 0.0, y)                         # o assento
    d.box("trono_rubro", brass, (seat[0], seat[1] + 2.2), (8.3, 0.4, 1.4), 0.0, y + 2.6)
    d.box("trono_rubro", br, (seat[0], seat[1] - 2.4), (8.0, 11.6, 1.4), 0.0, y)     # o espaldar
    d.box("trono_rubro", brd, (seat[0], seat[1] - 1.66), (5.6, 8.0, 0.2), 0.0, y + 3.0)
    for s in (-1, 1):
        d.box("trono_rubro", br, (seat[0] + s * 4.6, seat[1] + 0.6), (1.5, 4.6, 6.6), 0.0, y)      # os braços longos
        d.box("trono_rubro", brass, (seat[0] + s * 4.6, seat[1] + 0.6), (1.8, 0.36, 6.9), 0.0, y + 4.6)
        d.cyl("trono_rubro", brd, (seat[0] + s * 4.6, seat[1] + 3.8), 1.0, 0.7, 1.2, y + 4.9, 6)
    a5.tribute_sigil(d, "trono_rubro", (seat[0], seat[1] - 1.5), 1.9, y + 7.2, 0.0, a5.BRASS)
    d.tall()
    d.tall(c)                                                 # a coroa de lâminas quebradas atrás do espaldar (5 cacos desiguais)
    for k, (u, hh, ln) in enumerate(((-6.4, 9.0, 12.0), (-3.3, 12.6, 6.0), (0.0, 15.0, 0.0), (3.1, 11.4, 6.0), (6.2, 13.2, 11.0))):
        m = d.m("lamina_coroa_%d" % int((a5.BRONZE_D if k % 2 else a5.BRONZE)[0] * 100), a5.BRONZE_D if k % 2 else a5.BRONZE)
        p = (seat[0] + u, seat[1] - 3.6)
        d.cyl("trono_rubro", m, p, 1.2, 0.8, hh * 0.72, y + 2.0, 4, 45.0, (0, -ln if u < 0 else ln))
        tip = (p[0] + math.sin(math.radians(ln if u >= 0 else -ln)) * hh * 0.72, p[1])
        d.cyl("trono_rubro", d.m("lamina_coroa_fio", a5.BRASS), tip, 0.8, 0.2, hh * 0.28, y + 2.0 + hh * 0.7, 4, 45.0, (6, (-ln if u < 0 else ln) + 8.0))
    d.tall()
    for s in (-1, 1):                                         # braseiros grandes nos cantos do 1º degrau (fora da malha alta: brilho)
        for k, (ox, oz) in enumerate(((12.6, 5.6), (9.2, 3.0))):
            q = (c[0] + s * ox, c[1] + oz - 1.2 * k)
            yy = 3.9 if k == 0 else 7.3
            d.cyl("trono_braseiro", d.m("braseiro_bacia", a5.IRON_D), q, 0.8, 1.3, 0.7, yy, 8)
            d.cyl("trono_braseiro", d.m("glow_brasa", a5.EMBER), q, 1.0, 0.0, 1.8, yy + 0.5, 6)
    z.ob("house", c[0], c[1], (30.0, 12.0, 15.0), 0.0, visible=False, color=td.STONE_D)
    z.block(c, 17.0)
    return 27.0


def throne_door(z, d, d_shut, d_open):
    """Porta do Trono (throne_heart): bastião de pedra com a boca virada para o largo, dois pilones com brasa e o símbolo
    na verga. Até hx5_champion as folhas de bronze fecham a boca; depois abrem (brilho âmbar pálido, peça 3D).
    Devolve (portal, frente)."""
    f = Vector(HEART_FRONT) - Vector(DOOR)
    rot = facing(f.x, f.y)
    c = DOOR
    at = lambda x, yb: loc(c, rot, x, yb)
    stone, stone_l = d.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), d.m("trono_pedra_clara", td.STONE)
    z.patch("porta_trono", HEART_FRONT, 6.5, ARENA_FLOOR, y=af.Y_PLACE)
    d.tall(c)
    d.box("porta", stone, c, (14.0, 6.0, 8.0), rot, 0.0)
    d.box("porta", d.m("trono_bronze_esc", a5.BRONZE_D), c, (14.5, 0.4, 8.5), rot, 6.0)
    d.box("porta", stone_l, at(0.0, 0.6), (9.0, 2.2, 5.0), rot, 6.4)
    a5.tribute_sigil(d, "porta", at(0.0, 4.2), 1.3, 7.4, rot, a5.BRASS)
    d.tall()
    d.box("porta", d.m("dungeon_boca", (0.04, 0.035, 0.03)), at(0.0, 3.9), (4.6, 4.6, 0.5), rot, 0.0)
    for s in (-1, 1):
        p = at(s * 5.2, 5.2)
        d.tall(p)
        d.cyl("porta", stone_l, p, 1.6, 1.3, 7.4, 0.0, 6, rot)
        d.cyl("porta", d.m("trono_bronze", a5.BRONZE), p, 1.5, 1.5, 0.4, 4.8, 6, rot, cap=False)
        d.cyl("porta", d.m("glow_brasa", a5.EMBER), p, 0.8, 0.0, 1.3, 7.4, 5)
        d.tall()
        z.ob("pillar", p[0], p[1], (3.2, 7.4, 3.2), visible=False)
        q = at(s * 1.2, 4.3)
        d_shut.box("porta", d_shut.m("portao_folha", a5.BRONZE_D), q, (2.3, 4.4, 0.3), rot, 0.0)
        for yy in (1.0, 2.4, 3.6):
            d_shut.box("porta", d_shut.m("portao_cinta", a5.BRASS), loc(q, rot, 0.0, 0.2), (2.2, 0.22, 0.1), rot, yy)
        qo = at(s * 3.0, 5.2)
        d_open.box("porta", d_open.m("portao_folha", a5.BRONZE_D), qo, (2.3, 4.4, 0.3), rot + s * 76.0, 0.0)
    d_open.box("porta", d_open.m("glow_porta_trono", (1.0, 0.72, 0.4)), at(0.0, 4.2), (4.0, 4.0, 0.1), rot, 0.1)
    for k in range(3):                                        # a escada
        d.box("porta", stone_l, at(0.0, 4.6 + 0.7 * k), (6.2, 0.42 - 0.14 * k, 0.8), rot, 0.0)
    z.ob("house", c[0], c[1], (14.0, 6.0, 8.0), rot, visible=False, color=td.STONE_D)
    z.block(c, 11.0)
    z.block(HEART_FRONT, 7.0)
    return at(0.0, 6.4), HEART_FRONT


def curtain(z, d, n=96, gate_deg=ARRIVE_DEG):
    """As muralhas da Cidadela: cortina de 8-9 m encostada no penhasco (o colisor é o do penhasco), ameias, capa de
    bronze, uma torre com brasa a cada 30 graus e a porta de entrada (duas torres e a verga) na garganta da chegada."""
    stone, stone_l = d.m("muralha_pedra", (0.46, 0.45, 0.45)), d.m("muralha_pedra_clara", (0.56, 0.55, 0.54))
    cap = d.m("muralha_capa", a5.BRONZE_D)
    pt = lambda a, inset=0.6: (math.cos(a) * (z.rim_r(a) - inset), math.sin(a) * (z.rim_r(a) - inset))
    towers = 0
    ga = math.radians(gate_deg)
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        am = (a0 + a1) * 0.5
        if i % 8 == 0 and angdiff(a0, ga) > math.radians(14.0):
            p = pt(a0, 1.2)
            d.cyl("muralha", stone_l, p, 3.4, 3.0, 12.0, 0.0, 8)
            d.cyl("muralha", cap, p, 3.5, 3.5, 0.5, 12.0, 8)
            d.cyl("muralha", d.m("muralha_telha", a5.BRONZE), p, 3.2, 0.3, 3.0, 12.5, 8)
            d.cyl("muralha", d.m("glow_brasa", a5.EMBER), (p[0] - math.cos(a0) * 3.3, p[1] - math.sin(a0) * 3.3), 0.5, 0.0, 0.9, 9.4, 5)
            towers += 1
        if angdiff(am, ga) < math.radians(5.5):
            continue
        p0, p1 = Vector(pt(a0)), Vector(pt(a1))
        t = p1 - p0
        mid = (p0 + p1) * 0.5
        rot = along(t.x, t.y)
        hh = 8.4 + 0.8 * (i % 3 == 0)
        d.box("muralha", stone, (mid.x, mid.y), (t.length + 0.5, hh, 2.4), rot, 0.0)
        d.box("muralha", cap, (mid.x, mid.y), (t.length + 0.6, 0.3, 2.8), rot, hh)
        for u in (-0.3, 0.3):
            d.box("muralha", stone_l, loc((mid.x, mid.y), rot, u * t.length, 0.0), (1.6, 0.9, 2.4), rot, hh + 0.3)
    for s in (-1, 1):                                         # a porta de entrada
        a = ga + s * math.radians(7.5)
        p = pt(a, 1.6)
        d.tall(p)
        d.cyl("muralha_porta", stone_l, p, 3.6, 3.2, 12.6, 0.0, 8)
        d.cyl("muralha_porta", cap, p, 3.7, 3.7, 0.5, 12.6, 8)
        d.cyl("muralha_porta", d.m("glow_brasa", a5.EMBER), p, 1.2, 0.0, 1.8, 13.1, 6)
        d.tall()
        z.ob("pillar", p[0], p[1], (6.6, 12.0, 6.6), visible=False)
        q = (math.cos(a) * (z.rim_r(a) - 4.6) - math.cos(ga) * 1.0, math.sin(a) * (z.rim_r(a) - 4.6) - math.sin(ga) * 1.0)
        d.flag(q, a5.VOTIVE_RUST, h=6.4, rot=-gate_deg + 90.0, tatter=True, w=1.4, drop=2.8, pole=a5.IRON_D, g="muralha_porta")
    return towers


def champion_statue(z, d, c, k=0):
    """Estátua de um campeão sem nome (3,4 m com o soco; fora das estradas): soco de pedra, figura de bronze sem rosto
    (elmo fechado), espada fincada à frente."""
    rot = 40.0 * k
    d.box("estatua", d.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), c, (1.8, 1.0, 1.8), rot, 0.0)
    br = d.m("estatua_bronze_%d" % (k % 2), a5.BRONZE if k % 2 else a5.BRONZE_D)
    d.cyl("estatua", br, c, 0.55, 0.42, 1.3, 1.0, 6, rot)
    d.cyl("estatua", br, c, 0.62, 0.3, 0.6, 2.3, 6, rot)
    d.rock("estatua", br, c, 0.34, 2.75, 1.0, sub=1)
    a5.sword(d, "estatua", loc(c, rot, 0.0, 0.7), 1.5, 0.0, 0.0, rot, blade=a5.BRONZE, guard=a5.BRASS, s=1.2)
    d.solid(c[0], c[1], 1.8, 1.8, 3.2)


# ---------------------------------------------------------------------------------------------------------------
def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=83, palette={
        "road": PAVE, "street": PAVE, "cliff_rock": (0.4, 0.39, 0.4), "cliff_rock_d": (0.3, 0.29, 0.3), "cliff_grass": (0.46, 0.45, 0.45),
        "hill_grass": (0.56, 0.55, 0.53), "wood": (0.4, 0.36, 0.33),
    })
    z.trail_color = (0.58, 0.56, 0.52)
    dn = Dress(z, seed=561)
    d_s4 = a5.OneLot(z, seed=562, tag="s4_cristal")
    d_shut = a5.OneLot(z, seed=563, tag="s0_porta")
    d_open = a5.OneLot(z, seed=564, tag="s4_porta")
    d_throne = Dress(z, seed=565, tag="trono_rubro")           # sem `when`: sempre visível; a tag só dá nome próprio ao nó

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (SSO) e a volta para as Forjas de Bronze ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 17)
    z.data["spawn"] = list(arrive)
    z.portal("to_field_forge", portal, "field_forge", forge_arrive(), "Forjas de Bronze (Lv 57-59)")
    z.block(arrive, 8.0)
    print("BACK throne_citadel (target_pos do Portão do Trono das Forjas; act5_ready.ARRIVE['throne_citadel'])", arrive)
    crystal = post(z, dn, d_s4)

    # ---------- estradas: o anel, a volta do Pátio, o eixo da Rampa, dois raios e as duas pernas da Porta ----------
    gate = lambda g: H(HUB_R - 1.0, g, POST)
    loop = [H(LOOP_R, a, COURT) for a in range(90, 451, 45)]
    ring = road("anel", RING, w=5.0)
    road("volta_patio", loop, w=4.6)
    road("entrada", [portal, arrive, gate(HUB_GATES[0])])
    road("posto_oeste", [gate(HUB_GATES[1]), (-22.0, 55.0), (-24.0, 48.0)], w=3.6)
    road("posto_sul", [gate(HUB_GATES[2]), (-3.0, 57.0), (0.0, 50.0)], w=3.6)
    road("rampa", [(0.0, 50.0), (1.5, 38.0), (-1.0, 27.0), H(LOOP_R, 90.0, COURT)], w=4.6)
    road("norte", [H(LOOP_R, -90.0, COURT), (1.2, -20.0), (-1.0, -30.0), ADRO], w=4.6)
    road("leste", [H(LOOP_R, 0.0, COURT), (36.0, 6.0), (60.0, 2.0), (ARMORY[0] - ARMORY_R + 2.0, ARMORY[1])])
    road("oeste", [H(LOOP_R, 180.0, COURT), (-36.0, 1.0), (-60.0, 2.0)])
    road("trono_sul", [(50.0, -28.0), (60.0, -35.0), HEART_FRONT], w=3.6)
    road("trono_norte", [(28.0, -37.0), (44.0, -47.0), (56.0, -50.0), HEART_FRONT], w=3.6)
    road("arena", [ADRO, (0.0, -45.0)])
    z.arrival(arrive, toward=portal, r=5.5)
    a5.gorge_post(z, dn, arrive, ARRIVE_DEG, kind="frisa")     # a guarda da Aliança na garganta (varal das cinco fitas)

    # ---------- chão: pedra cinza em manchas (tons do próprio chão) ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.05)
    dn.mottle([("cidadela_claro", tones[0]), ("cidadela_esc", tones[1]), ("cidadela_po", (0.5, 0.48, 0.44))], [((0, 0), 104, 150)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.5)

    # ---------- POIs ----------
    court(z, dn)
    braziers = champion_arena(z, dn)
    throne_top = throne_landmark(z, d_throne)
    door_portal, door_front = throne_door(z, dn, d_shut, d_open)
    armory(z, dn)
    echoes = gallery(z, dn, ring)
    print("nichos da Galeria: %d %s" % (len(echoes), [e[1] for e in echoes]))
    terr, n_seg = terraces(z, dn)
    print("terracos: %d arcos, %d lances de muro" % (len(terr), n_seg))

    # ---------- altares e monstros (tudo Ungido; o mapa abre em S3). Teto: <= 110 vivos ----------
    sp = z.spawner
    M = MOBS
    hints = []
    for i, (x, zz) in enumerate(ALTARS):                      # os altares da Cidadela não secam em S4 (§2.3)
        sp(af.ALTAR_ID, x, zz, 1.0, 1, af.ALTAR_RESPAWN_S)
        sp(M["blade"], x, zz, 4.5, 2, 40.0)
        z.block((x, zz), 6.0)
        hints.append({"id": "altar_%d" % (i + 1), "pos": [x, zz], "guards": 2, "guard_id": M["blade"], "respawn": af.ALTAR_RESPAWN_S})
    for x, zz in ((30.0, -18.0), (58.0, 62.0)):                # Estandarte Ungido + 3 Lâminas
        sp(M["bearer"], x, zz, 4.0, 1, 60.0)
        sp(M["blade"], x, zz, 5.0, 3, 30.0)
    for x, zz in ((-82.0, 32.0), (-42.0, -62.0), (22.0, 36.0)):       # Bruto Ungido + 2 Lâminas
        sp(M["brute"], x, zz, 5.0, 1, 50.0)
        sp(M["blade"], x, zz, 6.0, 2, 30.0)
    for x, zz in ((-86.0, -12.0), (88.0, 34.0), (17.0, -24.0)):       # Cães Ungidos: matilhas de 3
        sp(M["hound"], x, zz, 7.0, 3, 30.0)
    for x, zz in ((30.0, 80.0), (88.0, -22.0), (-66.0, 60.0)):        # Fundidos Ungidos
        sp(M["molten"], x, zz, 6.0, 2, 30.0)
    for x, zz in ((ARMORY[0], ARMORY[1] + 3.0), (-72.0, -50.0)):      # Carrasco Ungido + 2 Fundidos (a Câmara de Armas e o canto noroeste)
        sp(M["headsman"], x, zz, 4.0, 1, 90.0)
        sp(M["molten"], x, zz, 5.0, 2, 30.0)
    for eid, q in echoes:                                     # ecos FIXOS da Galeria (§3.3): um por nicho, parado no pouso
        sp(eid, q[0], q[1], 1.0, 1, 240.0)
    af.wave(z, 25, 24.0, 48.0, ids=af.ECHOES, route=[(24.0, 48.0), (48.0, 36.0), (60.0, 14.0), (60.0, -10.0), (50.0, -28.0)])
    for x, zz in ((2.0, 34.0), (-38.0, 2.0)):
        z.data["spawners"].append({"monster_id": M["hound"], "pos": [x, zz], "radius": 5.0, "count": 3, "respawn": 90.0, "tribute_min": 50})
    af.wave(z, 75, 26.0, 4.0, ids=[e + "_elite" for e in af.ECHOES])
    sp(BOSS_ID, ARENA[0], ARENA[1], 2, 1, 600.0)              # o Campeão Eterno (chefe principal, grupo de 4)
    print("vivos: %d (x%.2f) | com o Tributo em 100: %d  [teto 110]" % (af.live_count(z), af.VOTIVE_MULT, af.live_count(z, tribute=100)))

    # ---------- borda: penhasco + as muralhas ----------
    z.cliffs(snow=False)
    print("muralha: %d torres" % curtain(z, dn))
    dead = [(0.36, 0.34, 0.33), (0.42, 0.39, 0.37)]
    z.rim_belt(30, (1.8, 4.4, 1.8), dead, kind="dead_tree")
    obs = z.data["obstacles"]
    nrnd = random.Random(831)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 102, 34)], (1.5, 1.0, 1.3), [(0.46, 0.45, 0.45), (0.38, 0.37, 0.38), (0.54, 0.53, 0.52)], margin=3.8,
                   spacing=4.0, scale=(0.7, 1.5), avoid=obs)

    # ---------- acabamento (sorteio próprio: a sim só ganha colisores no fim) ----------
    dn._solid = None
    dn.road_edges((0.56, 0.55, 0.52), extra=1.4, wvar=0.35)
    stone_m = dn.m("seixo_cidadela", (0.42, 0.41, 0.42))
    dn.roadside(stone_m, None, every=9.0)
    alt_d = [dict(h) for h in hints]
    a5.altar_ground(dn, alt_d, GROUND)
    rnd = random.Random(833)
    for name, poly in z.road_polys.items():                   # braseiros de pedra ao longo das estradas (a 3,6 m da beira)
        if name in ("volta_patio", "arena", "entrada", "rampa", "norte"):      # o eixo já tem os braseiros dos terraços
            continue
        acc, k = 0.0, 0
        for i in range(3, len(poly) - 3):
            acc += (poly[i] - poly[i - 1]).length
            if acc < 19.0:
                continue
            acc = 0.0
            t = (poly[i + 1] - poly[i - 1]).normalized()
            q = poly[i] + Vector((-t.y, t.x)) * (zone_lib.ROAD_W * 0.5 + 2.0) * (1 if k % 2 else -1)
            k += 1
            if dn.ok(q.x, q.y, 0.6, road=0.8, blocked=True):
                td.brazier_post(dn, (q.x, q.y), 1.4, 1.0)
                dn.solid(q.x, q.y, 0.9, 0.9, 2.0)
    k = 0
    for q in dn.spots([((0, 0), 98, 46)], r=2.0, spacing=13.0, blocked=True, road=2.6, rim=7.0):       # estátuas, colunas partidas, entulho
        if any(math.hypot(q[0] - s["pos"][0], q[1] - s["pos"][1]) < s["radius"] * 0.7 for s in z.data["spawners"]):
            continue
        u = rnd.random()
        if u < 0.3:
            champion_statue(z, dn, q, k)
        elif u < 0.6:                                         # coluna partida: toco de pé + tambores caídos
            dn.cyl("ruina", dn.m("trono_pedra_clara", td.STONE), q, 0.8, 0.74, rnd.uniform(1.2, 2.6), 0.0, 8)
            for j in range(2):
                e = (q[0] + 1.6 + 1.3 * j, q[1] + 0.5 * j)
                dn.cyl("ruina", dn.m("trono_pedra_%d" % int(td.STONE_D[0] * 100), td.STONE_D), e, 0.7, 0.7, 1.0, 0.7, 8, 30.0 * k, tilt=(90, 0))
            dn.solid(q[0] + 0.8, q[1], 3.6, 2.0, 1.6)
        elif u < 0.82:
            dn.outcrop(q, 2.0, 3, color=(0.5, 0.49, 0.49))
            dn.solid(q[0], q[1], 2.6, 2.6, 1.4)
        else:                                                 # monte de escudos e lâminas (oferta velha)
            for j in range(5):
                dn.cyl("oferta", dn.m("oferta_escudo_%d" % (j % 2), a5.BRONZE_D if j % 2 else a5.IRON), (q[0] + 0.3 * (j % 3), q[1] + 0.25 * (j % 2)), 0.5, 0.44, 0.09, 0.08 * j, 7, 0.0, tilt=(4 * j, 3))
            for j in range(3):
                a5.sword(dn, "oferta", (q[0] + 1.0 + 0.3 * j, q[1] - 0.4 + 0.3 * j), 1.1, 12.0, 60.0 * j, 40.0 * j, blade=a5.IRON, guard=a5.BRONZE_D)
        k += 1
    for i, (x, zz) in enumerate(dn.spots([((0, 0), 100, 70)], r=0.8, spacing=7.0, blocked=True, road=1.2)):      # lajes soltas e lâminas fincadas (baixo)
        if i % 3 == 0:
            a5.sword(dn, "campo", (x, zz), rnd.uniform(0.9, 1.4), rnd.uniform(6, 20), rnd.uniform(0, 360), rnd.uniform(0, 180), blade=a5.IRON, guard=a5.BRONZE_D)
        else:
            dn.slab("campo", dn.m("laje_solta", td.STONE_D), dn.m("laje_solta_topo", td.STONE), (x, zz), rnd.uniform(0.7, 1.3), 0.12, sx=rnd.uniform(1.0, 1.5), rot=rnd.uniform(0, 180))
        dn.pebbles("campo", stone_m, (x + 0.7, zz + 0.3), 3, 0.8)

    # ---------- dados para a integração (sim) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data["future_portals"] = [
        {"id": "to_throne_heart", "pos": r2(door_portal), "arrive": r2(door_front), "target_map": "throne_heart",
         "label": "O Trono Rubro (raide, Lv 60)", "level": 60, "if": CHAMPION_Q},
    ]
    z.data["portal_gate_hint"] = {"to_field_forge": {"note": "a volta é livre; a ida (field_forge/to_throne_citadel) pede nível 59 + hx5_foundry"}}
    z.data["arrive_from_field_forge"] = list(arrive)
    z.data["places"] = [{"id": "posto_alianca", "type": "camp", "pos": list(POST), "npc": "citadel_post_captain"},
                        {"id": "porta_trono", "type": "dungeon", "pos": list(DOOR), "dungeon": "throne_heart"}]
    z.data["boss_hint"] = [{"id": BOSS_ID, "name": "O Campeão Eterno", "level": 60, "pos": list(ARENA), "radius": 2.0, "arena_r": ARENA_R,
                            "clear_r": ARENA_R + 0.5, "respawn": 600.0, "tribute_arena": True,
                            "braziers": [list(q) for q in braziers], "brazier_r": 3.5, "brazier_id": td.BRAZIER_ID,
                            "entry": [ARENA[0], ARENA[1] + ARENA_R], "throne": {"pos": list(THRONE_LM), "height": round(throne_top, 1)},
                            "note": "Gloria Sem Fim: o Tributo da arena comeca em 40; eco-lacaio morto a <= 8 m do Campeao = +15, morto dentro de "
                                    "um dos 4 Braseiros da Alianca (`braziers`, circulos fixos de raio `brazier_r`, cor fria: o desenho e do jogo; "
                                    "aqui so o pouso em tom do chao) = -25. Braseiros a 12 m do centro: fora do raio de 8 m do `tribute_feed` "
                                    "com o chefe no centro. Arquibancada e Trono ao norte, fora de clear_r"}]
    z.data["echo_hints"] = [{"id": eid, "pos": q, "respawn": 240.0} for eid, q in echoes]
    z.data["terrace_hint"] = {"steps": terr, "center": list(THRONE_LM),
                              "note": "Rampa de Terracos = VISUAL (a sim e plana): arcos de muro de arrimo baixo com 3 passagens cada"}
    z.data["stage_tags"] = [{"tag": "s4_cristal", "if": CHAMPION_Q}, {"tag": "s0_porta", "unless": CHAMPION_Q}, {"tag": "s4_porta", "if": CHAMPION_Q}]
    z.data["crystal_hint"] = {"pos": r2(crystal), "if": CHAMPION_Q}
    z.data["altar_hints"] = hints
    z.data["tribute"] = True
    z.data["tribute_hint"] = {"altars": len(hints), "safe_r": af.ALTAR_SAFE_R,
                              "waves": "spawners com tribute_min: 25 = patrulha de eco no anel (monster_ids, rota), 50 = matilhas de Cães Ungidos, 75 = eco elite",
                              "note": "S4 (hx5_champion): os altares da Cidadela NAO secam (GDD 2.3); o Arauto pode vir para ca (D12)"}
    z.data["monster_hint"] = dict(MOBS, altar=af.ALTAR_ID, boss=BOSS_ID, brazier=td.BRAZIER_ID, echoes=af.ECHOES,
                                  echoes_elite=[e + "_elite" for e in af.ECHOES],
                                  note="ids do WP3; tudo Ungido (o mapa abre em S3). Chefe e braseiro = ids de trabalho (WP8)")
    z.data["fx_hint"] = [{"kind": "throne_landmark", "pos": list(THRONE_LM), "height": round(throne_top, 1), "node": "det_trono_rubro_alto",
                          "note": "o Trono (marco) sao malhas proprias `det_trono_rubro_alto_*` (assento + coroa), origem no pe"}]
    z.data["hangouts"] += [[ADRO[0] - 3.0, ADRO[1] + 3.0], [HEART_FRONT[0] - 3.0, HEART_FRONT[1] + 3.0], [3.0, 46.0], [-20.0, 4.0]]
    z.data["poi"] = {"posto": [POST[0], POST[1] + 3.0], "arena": [ARENA[0], ARENA[1] + 6.0], "galeria": [-56.0, 4.0], "armas": [ARMORY[0] - 3.0, ARMORY[1]],
                     "patio": [COURT[0], COURT[1] + LOOP_R], "rampa": [0.0, 34.0], "porta": [HEART_FRONT[0] + 1.0, HEART_FRONT[1] + 1.0],
                     "trono": [ARENA[0], ARENA[1] - 12.0], "chegada": list(arrive)}
    z.data["landmark"] = {"id": "trono_rubro", "pos": list(THRONE_LM), "height": round(throne_top, 1), "reach": [ARENA[0], ARENA[1] + ARENA_R]}
    z.data["gather_hint"] = [
        {"item": "Bronze Jurado", "shape": "ore", "pos": [-84.0, 10.0], "radius": 5.0, "count": 3},
        {"item": "Bronze Jurado", "shape": "ore", "pos": [44.0, 70.0], "radius": 5.0, "count": 3},
        {"item": "Brasa de Juramento", "shape": "star", "pos": [-22.0, -50.0], "radius": 5.0, "count": 2},
        {"item": "Brasa de Juramento", "shape": "star", "pos": [90.0, -6.0], "radius": 4.0, "count": 2},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "mounts": True,
                             "note": "pedra cinza; estradas/largos de laje clara (road, patch_arena_campeao, patch_patio_laminas); sem agua; "
                                     "cristal do Posto so em S4; nada vermelho no chao (AC5-24)"}
    safe = [("chegada", arrive), ("cristal", crystal), ("frente da Porta", door_front)] + [("npc " + k, v) for k, v in z.data["npcs"].items()]
    for b in af.altar_conflicts(z, hints, safe):
        print("ALTAR_CONFLICT %s: %s (mínimo %.0f m)" % (ZONE, b, af.ALTAR_SAFE_R))

    act5_ready.promote(z.data)
    lots = (dn, d_s4, d_shut, d_open, d_throne)
    for name, col in a5.red_conflicts(lots, z.M):
        print("RED_CONFLICT %s: %s %s (AC5-24: vermelho saturado no chão/brilho)" % (ZONE, name, col))
    for d in lots:
        d.flush()
    cams = dict(z.data["poi"], arena=[ARENA[0], ARENA[1] + 2.0], galeria=[-58.0, 4.0], armas=list(ARMORY), patio=list(COURT), trono=[0.0, -86.0],
                porta=[HEART_FRONT[0] + 3.0, HEART_FRONT[1] - 3.0])
    poi = cams.get(os.environ.get("CITADEL_POI", "arena"), cams["arena"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(ARENA), "porta": r2(door_portal), "armas": [ARMORY[0] - 4.0, ARMORY[1]],
                                        **{"eco_%d" % i: q for i, (_e, q) in enumerate(echoes)}, **{"braseiro_%d" % i: list(q) for i, q in enumerate(braziers)}})
    af.markers(z)
    af.poi_camera()
    af.stage_hide(z, "CITADEL_STAGE", {"s3": ("s4_cristal", "s4_porta"), "s4": ("s0_porta",)})
    return data
