"""O Ninho (hive_core, Ato IV "O Enxame Vivo", Lv 54-55): o interior da colmeia, atrás da Boca do Ninho da Mata de
Esporos. GDD design/gdd/ato4-enxame-50-55.md (§2.2, §2.3, §4.1, §4.3, §4.4, §7). Zona em LAÇO (como o rift_garden): tudo
liga em anel, nenhum beco acidental. Chegada ao SUL (a Boca), a Mãe ao NORTE.

  * SUL       Posto da Trincheira na Boca (hub, S3): vala em anel com cavalos de frisa e tochas, barracas, fogo. O
              cristal chega em S4 (`if hx4_mother`): `crystal_hint` + lote `s4_cristal`.
  * EIXO      Galeria de Costelas: a estrada do Posto ao Lago entre dois renques de costelas (arcos para FORA do caminho).
  * CENTRO    Lago Digestivo (colide como água; `agua_acida` fosca) com a volta de estrada em torno.
  * ANEL      seis Câmaras de Ninhada sobre a estrada do anel (~62 m do centro): clareira de osso com muro baixo de
              quitina e um vão em cada passagem de estrada (2-4 vãos: sem beco), posturas de ovos e um nó.
  * NORTE     Câmara da Mãe: arena redonda de 20 m (nada sólido dentro), costelas grandes só na metade norte, os quatro
              pousos de canto dos Nós de Câmara (F3) e, atrás, o CORAÇÃO PULSANTE no alto (marco; malha própria).
  * NORDESTE  Porta do Coração (hive_heart, S4 = hx4_mother): membrana fechada antes, aberta depois.

Leitura de cima: chão oliva com manchas de osso (tons do próprio chão), estradas e clareiras de osso claro, o disco oliva
fosco do Lago no meio, os muros baixos de quitina (<= 2,4 m perto do caminho) desenhando o anel e as câmaras. Veias no
chão = tom ESCURO do chão, paradas. Âmbar só em bolsas 3D pequenas. NENHUM vermelho, nenhum brilho no chão (§4.3/§4.4).
A biomassa (creep_view, plano a 6,6 mm) cobre ~70% em S0: na foto aparece como prévia (act4_fields.creep_preview).

Pilha de planos (mm): manchas do vale 0,8/1,6/2,4 · manchas de osso 3,2 · veias 4,0 · clareiras/arena 5,2 (tons da
arena e pousos 5,6/6,0) · chão do Posto e dos largos de porta 6,0 · BIOMASSA 6,6 (faixa 6,2-7,0 livre fora da máscara;
a vala do Posto, 6,8/7,2, fica dentro da máscara do povoado) · acostamento 9,8 · estrada 12 · lago 25.
As clareiras e a arena são `Zone.patch` a 5,2 mm (NÃO `plaza` a 14): a biomassa tem de aparecer por cima delas.

Estágios (data["stage_tags"]; lote com tag nunca colide):
  s4_cristal (hx4_mother): o pedestal do cristal no Posto
  s0_porta (até hx4_mother) / s4_porta (hx4_mother): a membrana fechada / a Porta do Coração aberta
Nós da colmeia: sem `unless` (em S4 "o Ninho continua vivo"). O mapa só abre em S3: ninhada III direto (`<família>_b3`).

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_hive_core <pasta_png> --export
    (HIVE_POI=<camara|posto|galeria|lago|ninhada|porta|coracao|chegada>; HIVE_STAGE=<s3|s4> esconde, só na foto, os lotes
     do outro estágio; FIELD_PV_CREEP=0 tira a prévia da biomassa; ZONE_PV_SPAWN=0 os discos; ZONE_PV_LIN=1 = tons do jogo)
"""
import math
import os
import random

from mathutils import Vector

import act2_dress
import act3_fields
import act4_dress
import act4_fields as af
import hive_dress as hd
import nature
import zone_lib
from act4_dress import H, facing, loc, tang
from act4_fields import MOTHER_Q
from dress import Dress
from zone_lib import Zone, along, poly_dist

ZONE = "hive_core"
SPORE_ARRIVE = (-29.02, -37.86)          # chegada em field_spore (field_spore.json -> future_portals to_hive_core "arrive")
ARRIVE_DEG = 90.0                        # graus do jogo (x = cos, z = sin): sul
POST, HUB_R = (0.0, 72.0), 12.0          # Posto da Trincheira
HUB_GATES = [-90.0, 90.0, 0.0, 180.0]    # norte (Galeria), sul (a Boca), leste e oeste (o anel)
LAKE, LAKE_R = (0.0, 4.0), 15.0          # Lago Digestivo
LOOP_R = 23.5                            # a volta de estrada do Lago
ARENA, ARENA_R = (0.0, -72.0), 20.0      # Câmara da Mãe
ADRO = (0.0, -46.0)
HEART_LM = (0.0, -98.0)                  # o Coração pulsante (marco), atrás da arena
DOOR, HEART_FRONT = (78.0, -54.0), (70.0, -44.0)       # HEART_FRONT = places.DUNGEONS["hive_heart"]["return"]
BROODS = [("ne", (50.0, -30.0)), ("l", (64.0, 8.0)), ("se", (44.0, 44.0)), ("so", (-44.0, 44.0)), ("o", (-64.0, 8.0)), ("no", (-50.0, -30.0))]
BROOD_R = 9.5
RING = [(0.0, -46.0), (26.0, -44.0), (50.0, -30.0), (62.0, -10.0), (64.0, 8.0), (58.0, 28.0), (44.0, 44.0), (22.0, 51.0), (0.0, 49.0),
        (-22.0, 51.0), (-44.0, 44.0), (-58.0, 28.0), (-64.0, 8.0), (-62.0, -10.0), (-50.0, -30.0), (-26.0, -44.0), (0.0, -46.0)]
BOSS_ID = "boss_nest_mother"             # id de trabalho (WP8): A Mãe-Ninho
MOBS = {"gnawer": "gnawer_b3", "leaper": "leaper_b3", "sporecaster": "sporecaster_b3", "carapace": "carapace_b3", "maw": "root_maw_b3",
        "grand": "grand_synapse_b3", "link": "synapse_link", "node": af.NODE_ID, "chamber_node": af.NODE_ID}
# nós: (x, z, raio da biomassa). Um por Câmara de Ninhada (para o lado de fora da clareira), quatro em volta do Lago e o
# anel de fora. Nenhum a menos de 46 m do centro da arena: a Câmara da Mãe começa LIMPA (a biomassa dela é da F3).
NODE_OFF = 5.6                           # o nó da câmara: fora do eixo da estrada, para o lado de fora da clareira
NODES = ([(round(c[0] * (1.0 + NODE_OFF / math.hypot(*c)), 1), round(c[1] * (1.0 + NODE_OFF / math.hypot(*c)), 1), 24.0) for _n, c in BROODS]
         + [H(35.0, a, LAKE) + (24.0,) for a in (40.0, 140.0, 220.0, 320.0)]
         + [H(87.0, a) + (24.0,) for a in (2.0, 32.0, 58.0, 122.0, 148.0, 178.0, 208.0, 236.0, -54.0)]
         + [(26.0, -28.0, 18.0), (-26.0, -28.0, 18.0), (-13.0, 39.0, 16.0), (13.0, -40.0, 14.0)])

GROUND = (0.5, 0.52, 0.4)                # oliva (sugestão de MapDef.ground_color)
BONE = (0.63, 0.63, 0.5)                 # clareiras e arena: osso (tom do chão puxado para claro)
POST_FLOOR = (0.62, 0.61, 0.57)
PATH = (0.7, 0.69, 0.57)
DEAD = [(0.72, 0.74, 0.62), (0.62, 0.64, 0.52), (0.68, 0.62, 0.46)]
CAPS = [(0.76, 0.68, 0.46), (0.68, 0.71, 0.54), (0.8, 0.72, 0.5)]
HEART_FLESH = (0.82, 0.66, 0.42)           # o Coração: âmbar-ocre fosco (volume; nunca vermelho)


def fc(a):
    return facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))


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
    """Hub: o Posto da Trincheira na Boca. Vala em anel (tons do chão) com cavalos de frisa e quatro vãos com tochas, chão
    cinza batido, dois pavilhões da Aurora, fogo, carga. Em S4 ganha o pedestal do cristal. Devolve o ponto do cristal."""
    c = POST
    z.patch("posto", c, HUB_R + 2.5, POST_FLOOR, y=af.Y_PLACE)
    lt, _dk = act2_dress.floor_tone_colors(GROUND, 0.12)
    ash, ditch = d.m("patch_vala_cinza", lt), d.m("patch_vala", tuple(v * 0.62 for v in GROUND))
    n = 16
    for i in range(n):
        a = 360.0 * (i + 0.5) / n
        if any(abs((a - g + 180.0) % 360.0 - 180.0) < 20.0 for g in HUB_GATES):
            continue
        a0, a1 = math.radians(a - 11.6), math.radians(a + 11.6)
        d.arc("vala", ash, c, HUB_R + 4.2, a0, a1, 4.6, y=0.0068, wvar=0.25, step=2.0)
        d.arc("vala", ditch, c, HUB_R + 4.2, a0, a1, 2.0, y=0.0072, wvar=0.2, step=2.0)
        q = H(HUB_R, a, c)
        d.spikes(q, tang(a), 3.6, color=(0.36, 0.3, 0.24))
        z.ob("wall", q[0], q[1], (3.8, 1.4, 1.2), tang(a), visible=False)
    z.data["town"] = {"center": list(c), "radius": HUB_R, "gates": [list(H(HUB_R, g, c)) for g in HUB_GATES]}
    for g in HUB_GATES:
        for s in (-1, 1):
            q = H(HUB_R + 0.4, g + s * 19.0, c)
            d.torch(q, 2.6)
            z.ob("pillar", q[0], q[1], (0.5, 2.6, 0.5), visible=False)
    for a in (-135.0, -45.0):
        q = H(8.0, a, c)
        d.tent_aurora(q, fc(a), 0.9, color=(0.82, 0.82, 0.78), trim=act4_dress.AURORA, gold=act4_dress.AMBER)
        d.solid(q[0], q[1], 2.9, 2.9, 3.0)
    fire = (c[0] + 3.6, c[1] + 1.2)
    d.cookfire(fire, 1.0, 20.0)
    d.solid(fire[0], fire[1], 1.8, 1.8, 1.0)
    d.cargo(H(9.2, 40.0, c), 5, 1.2)
    d.weapon_rack(H(9.4, 140.0, c), fc(140.0))
    d.woodpile(H(9.6, 62.0, c), tang(62.0), 3, 2.2, color=act4_dress.STAKE)
    d.flag(H(HUB_R + 0.6, -64.0, c), act4_dress.AURORA, h=4.6, rot=0.0, tatter=True, w=1.1, drop=1.6)
    plinth = H(6.4, 118.0, c)
    st = d_s4.m("posto_pedestal", (0.78, 0.78, 0.74))
    d_s4.cyl("cristal", st, plinth, 1.4, 1.25, 0.3, 0.0, 8)
    d_s4.cyl("cristal", st, plinth, 1.0, 0.9, 0.3, 0.3, 8)
    z.npc("hive_trench_captain", c[0] - 1.6, c[1] - 1.0, 180.0)          # capitã do Posto (missões do Ninho; id provisório)
    z.npc("hive_trench_quartermaster", *H(6.4, 30.0, c), -110.0)         # intendente (mercador/reparo)
    z.npc("hive_trench_medic", *H(6.2, 160.0, c), 110.0)                 # curandeira (alquimista)
    z.data["hangouts"] = [list(H(r, a, c)) for r, a in ((2.6, 60.0), (3.4, 200.0), (5.2, -10.0), (9.0, 90.0), (8.8, -90.0), (9.4, 5.0),
                                                        (9.4, 178.0), (5.0, 250.0), (6.6, 300.0), (4.4, 150.0))]
    z.cam_game = c
    z.block(c, HUB_R + 6.0)
    return plinth


def gallery(z, d, poly, ring, k0=0):
    """Galeria de Costelas: renque de costelas dos dois lados da estrada (o arco curva para FORA: nada por cima do boneco),
    com lances de muro baixo entre elas (dois em cada três) e bolsas âmbar pequenas a cada quarto par."""
    acc, k = 0.0, k0
    off = zone_lib.ROAD_W * 0.5 + 1.5
    out = []
    for i in range(2, len(poly) - 2):
        acc += (poly[i] - poly[i - 1]).length
        if acc < 3.0:
            continue
        acc = 0.0
        t = (poly[i + 1] - poly[i - 1]).normalized()
        nr = Vector((-t.y, t.x))
        for s in (-1, 1):
            q = poly[i] + nr * s * off
            if ((Vector(LAKE) - q).length < LOOP_R + 4.0 or (Vector(POST) - q).length < HUB_R + 7.0 or poly_dist(q, ring) < 5.6
                    or (Vector(ADRO) - q).length < 8.5):
                continue
            af.rib(d, (q.x, q.y), along(nr.x * s, nr.y * s), 3.5 + 0.6 * (k % 2), 2.5, r0=0.36, color=af.CHITIN if k % 2 else (0.62, 0.66, 0.53))
            d.cyl("costela", d.m("quitina_54", af.CHITIN_D), (q.x, q.y), 0.55, 0.3, 0.5, 0.0, 6)
            z.ob("pillar", q.x, q.y, (0.9, 3.0, 0.9), visible=False)
            if k % 4 == 1:
                hd.sac_stalk(d, (q.x + nr.x * s * 1.3, q.y + nr.y * s * 1.3), 2.0, math.degrees(math.atan2(nr.y * s, nr.x * s)))
            out.append((q, s, k))
        k += 1
    for j in range(len(out) - 2):
        (q0, s0, ka), (q1, s1, k1) = out[j], out[j + 2]
        if s0 != s1 or k1 != ka + 1 or ka % 3 == 2:
            continue
        hd.chitin_wall(z, d, (q0.x, q0.y), (q1.x, q1.y), ka, 1.2, 0.8)
    return len(out)


def brood_chamber(z, d, name, c, k=0):
    """Câmara de Ninhada: clareira de osso com muro baixo de quitina em volta e um vão em cada passagem de estrada (sem
    beco), posturas de ovos e casulos encostados no muro. O nó fica para o lado de fora da clareira (NODES)."""
    z.patch("ninhada_" + name, c, BROOD_R, BONE, y=af.Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, "ninhada", BONE, 0.1)
    for j in range(5):
        a0 = math.tau * j / 5 + k * 0.4
        d.arc("ninhada", dk if j % 2 else lt, c, BROOD_R * 0.62, a0, a0 + 0.8, 0.5, af.Y_ARENA, 0.25)
    gaps = road_gaps(z, c, BROOD_R + 1.2)
    hd.chitin_ring(z, d, c, BROOD_R + 1.2, gaps, half=3.6, h=2.2, seg=2.7)
    n = 0
    for j in range(8):
        a = 45.0 * j + 22.5 + 13.0 * k
        q = H(BROOD_R - 2.3, a, c)
        if any(abs((a - g + 180.0) % 360.0 - 180.0) < 34.0 for g in gaps) or not d.ok(q[0], q[1], 1.2, road=1.2):
            continue
        if any(math.hypot(q[0] - x, q[1] - zz) < 3.6 for x, zz, _r in NODES):
            continue
        if n % 2 == 0:
            hd.egg_clutch(d, q, 5, 1.05)
            d.solid(q[0], q[1], 1.7, 1.7, 0.9)
        else:
            af.cocoons(d, q, 3, 0.9, 1.0)
            d.solid(q[0], q[1], 1.6, 1.6, 1.4)
        n += 1
    for g in gaps:                                            # um talo de bolsa de cada lado de cada vão
        for s in (-1, 1):
            q = H(BROOD_R + 1.4, g + s * 27.0, c)
            hd.sac_stalk(d, q, 2.4, g + 180.0, s=1.1)
    z.block(c, BROOD_R + 3.0)
    return gaps


def mother_chamber(z, d):
    """Câmara da Mãe: arena de 20 m (nada sólido dentro) em tons de osso; muro baixo de quitina com o vão ao sul; costelas
    grandes só na metade NORTE (nada tapa a luta: a câmera olha do sul); quatro pousos de canto (Nós de Câmara, F3) e dois
    pousos das Sinapses (F2), pintados em tons do próprio chão. Devolve (cantos, sinapses)."""
    c, R = ARENA, ARENA_R
    af.arena(z, d, "camara_mae", c, R, BONE, rings=(0.45, 0.8))
    z.patch("adro", ADRO, 6.5, BONE, y=af.Y_PATCH)
    lt, dk = act2_dress.floor_tones(d, "camara_mae_pouso", BONE, 0.13)
    corners = [H(14.0, a, c) for a in (45.0, 135.0, 225.0, 315.0)]
    for q in corners:
        d.blob("pouso", dk, q, 1.7, af.Y_ARENA, 0.2, 18)
        d.blob("pouso", lt, q, 1.0, af.Y_ARENA + 0.0004, 0.2, 14)
    syn = [H(8.0, a, c) for a in (0.0, 180.0)]
    for q in syn:
        d.blob("pouso", dk, q, 1.2, af.Y_ARENA, 0.15, 14)
    hd.veins(d, c, R, dk, 10, y=af.Y_ARENA, r0=0.5, r1=0.76, w=0.45, start=0.3)
    hd.veins(d, c, R, dk, 7, y=af.Y_ARENA, r0=0.08, r1=0.4, w=0.45, start=0.1)
    hd.chitin_ring(z, d, c, R + 1.6, [90.0], half=4.6, h=2.3, seg=3.0, w=1.4)
    for i, a in enumerate(range(-168, -11, 12)):              # costelas grandes da metade norte, curvando para FORA
        q = H(R + 3.4, float(a), c)
        v = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        hh = 6.2 - 2.6 * abs((a + 90.0) / 78.0)
        af.rib(d, q, along(v[0], v[1]), hh, 2.8, r0=0.42, color=af.CHITIN if i % 2 else af.CHITIN_D)
        z.ob("pillar", q[0], q[1], (1.2, 3.0, 1.2), visible=False)
    for a in (22.0, 58.0, 122.0, 158.0):                      # metade sul: só talos de bolsa baixos
        q = H(R + 3.2, a, c)
        hd.sac_stalk(d, q, 2.6, a + 180.0, s=1.2)
        z.ob("pillar", q[0], q[1], (0.5, 2.4, 0.5), visible=False)
    z.block(c, R + 6.0)
    z.block(ADRO, 8.0)
    return corners, syn


def heart_landmark(z, d, c=HEART_LM):
    """MARCO: o Coração pulsante, no alto atrás da Câmara da Mãe (norte: nunca fica entre a câmera e a luta). Monte de
    quitina, quatro costelas-mestras que sobem e seguram o coração (âmbar-ocre fosco, bolsas âmbar pequenas acesas).
    Malha própria (`d.tall`): o jogo pode pulsar a escala do nó (fx_hint). Sim plana: só um colisor no pé."""
    md, m = d.m("quitina_54", af.CHITIN_D), d.m("quitina_70", af.CHITIN)
    d.cyl("coracao_pe", md, c, 6.2, 4.4, 2.6, 0.0, 11, jitter=0.1)
    d.cyl("coracao_pe", m, c, 4.2, 2.6, 1.6, 2.6, 9, jitter=0.1)
    af.roots(d, c, 7, 9.0, 0.4, start=20.0, arch=0.5, r_in=5.6, color=(0.5, 0.5, 0.38))
    d.tall(c)
    for k in range(4):                                        # costelas-mestras
        a = math.radians(45.0 + 90.0 * k)
        px, pz = c[0] + math.cos(a) * 4.6, c[1] + math.sin(a) * 4.6
        tx, tz = c[0] + math.cos(a) * 3.2, c[1] + math.sin(a) * 3.2
        d.tube("coracao", m, [(px, 1.0, pz), (px + math.cos(a) * 1.6, 7.0, pz + math.sin(a) * 1.6), (tx, 12.2, tz), (c[0] + math.cos(a) * 1.2, 15.4, c[1] + math.sin(a) * 1.2)], 0.6, 0.16, 6)
    flesh, flesh_d = d.m("coracao_carne", HEART_FLESH), d.m("coracao_carne_esc", (0.7, 0.58, 0.4))
    d.rock("coracao", flesh, c, 3.3, 8.2, 1.15, sub=2)
    d.rock("coracao", flesh_d, (c[0] + 1.3, c[1] + 0.6), 2.1, 10.6, 1.0, sub=1)
    d.rock("coracao", flesh_d, (c[0] - 1.5, c[1] + 0.4), 1.8, 7.6, 1.0, sub=1)
    for k in range(3):                                        # os vasos que descem para o monte
        a = math.radians(120.0 * k + 80.0)
        d.tube("coracao", flesh_d, [(c[0] + math.cos(a) * 1.4, 8.6, c[1] + math.sin(a) * 1.4), (c[0] + math.cos(a) * 2.6, 5.4, c[1] + math.sin(a) * 2.6),
                                    (c[0] + math.cos(a) * 2.0, 3.6, c[1] + math.sin(a) * 2.0)], 0.4, 0.2, 5)
    d.tall()
    for k in range(4):                                        # bolsas acesas pequenas (fora da malha alta: mantêm o brilho)
        q = H(2.9, 90.0 * k + 10.0, c)
        d.rock("coracao_bolsa", d.m("glow_bolsa_ambar", af.SAC_GLOW), q, 0.46, 9.0 + 0.9 * (k % 2), 0.95)
    z.ob("pillar", c[0], c[1], (9.0, 16.0, 7.0), visible=False)
    z.block(c, 8.0)
    return 15.4


def heart_door(z, d, d_shut, d_open):
    """Porta do Coração (hive_heart): monte de quitina com a boca virada para o largo, costelas em leque dos dois lados.
    Até hx4_mother a membrana fecha a boca; depois abre (brilho pálido, peça 3D). Devolve (portal, frente)."""
    f = Vector(HEART_FRONT) - Vector(DOOR)
    rot = facing(f.x, f.y)
    c = DOOR
    md, m = d.m("quitina_54", af.CHITIN_D), d.m("quitina_70", af.CHITIN)
    z.patch("porta_coracao", HEART_FRONT, 6.0, BONE, y=af.Y_PLACE)
    d.cyl("porta", md, c, 6.4, 4.8, 2.4, 0.0, 11, jitter=0.1)
    d.cyl("porta", m, loc(c, rot, 0.0, -0.8), 4.6, 2.4, 1.9, 2.4, 9, jitter=0.12)
    d.box("porta", d.m("dungeon_boca", (0.04, 0.04, 0.03)), loc(c, rot, 0.0, 5.7), (4.4, 3.2, 1.5), rot, 0.0)
    d.box("porta", md, loc(c, rot, 0.0, 6.0), (6.0, 0.9, 1.2), rot, 3.2)
    for s in (-1, 1):
        for k in range(3):
            q = loc(c, rot, s * (2.9 + 1.1 * k), 6.4 + 1.2 * k)
            af.rib(d, q, rot + (180.0 if s > 0 else 0.0), 4.6 - 0.7 * k, 2.6 - 0.3 * k, r0=0.3)
        z.ob("pillar", *loc(c, rot, s * 3.4, 6.8), (1.0, 3.0, 2.2), rot, visible=False)
    af.roots(d, c, 8, 11.0, 0.34, start=15.0, arch=0.4, r_in=6.2)
    d_shut.box("porta", d_shut.m("casulo", af.COCOON), loc(c, rot, 0.0, 6.5), (4.0, 3.0, 0.3), rot, 0.0, tilt=(-6, 0))
    for k in range(3):
        d_shut.box("porta", d_shut.m("casulo_musgo", af.MOSS), loc(c, rot, -1.3 + 1.3 * k, 6.72), (0.16, 2.9, 0.1), rot + 8.0 * (k - 1), 0.0, tilt=(-6, 0))
    d_open.box("porta", d_open.m("glow_boca_coracao", (0.84, 0.86, 0.62)), loc(c, rot, 0.0, 6.4), (3.6, 2.7, 0.1), rot, 0.06)
    for s in (-1, 1):
        d_open.box("porta", d_open.m("casulo", af.COCOON), loc(c, rot, s * 2.2, 6.7), (1.1, 2.6, 0.2), rot + s * 34.0, 0.0, tilt=(-14, 0))
    z.ob("hill", c[0], c[1], (10.4, 4.0, 10.4), rot, visible=False)
    for s in (-1, 1):
        q = loc(c, rot, s * 5.8, 10.4)
        hd.sac_stalk(d, q, 2.8, 0.0, s=1.25)
        z.ob("pillar", q[0], q[1], (0.5, 2.6, 0.5), visible=False)
    z.block(c, 10.0)
    z.block(HEART_FRONT, 7.0)
    return loc(c, rot, 0.0, 8.6), HEART_FRONT


def chitin_spire(z, d, c, hh, k=0):
    """Agulha de quitina da borda (as "paredes de quitina" do Ninho): presa clara que sai do chão, com uma lasca ao lado."""
    body = d.m("quitina_borda_%d" % (k % 2), [(0.72, 0.75, 0.62), (0.64, 0.67, 0.54)][k % 2])
    tilt = (((k * 7) % 5) - 2) * 4.0, (((k * 3) % 5) - 2) * 4.0
    d.cyl("agulha", body, c, 1.2, 0.5, hh * 0.6, 0.0, 6, k * 23.0, tilt, jitter=0.08)
    d.cyl("agulha", d.m("quitina_borda_ponta", (0.8, 0.8, 0.68)), c, 0.5, 0.0, hh * 0.4, hh * 0.6, 6, k * 23.0, tilt)
    q = (c[0] + 1.3 * math.cos(k * 1.7), c[1] + 1.3 * math.sin(k * 1.7))
    d.cyl("agulha", body, q, 0.6, 0.0, hh * 0.45, 0.0, 5, k * 41.0, (10, -8))
    z.ob("pillar", c[0], c[1], (2.4, hh, 2.4), visible=False)


def roadside_walls(z, d, poly, gap_every=7, gap=3, off=zone_lib.ROAD_W * 0.5 + 2.8):
    """Muro baixo de quitina por FORA do anel (o lado longe do centro), em lances com falhas largas: desenha o anel de cima
    sem fechar nada."""
    n = 0
    for i in range(0, len(poly) - 2, 2):
        if (i // 2) % gap_every >= gap_every - gap:
            continue
        pts = []
        for j in (i, i + 2):
            t = (poly[min(len(poly) - 1, j + 1)] - poly[max(0, j - 1)]).normalized()
            nr = Vector((-t.y, t.x))
            if (poly[j] + nr).length < poly[j].length:
                nr = -nr
            pts.append(poly[j] + nr * off)
        mid = (pts[0] + pts[1]) * 0.5
        if any((mid - c).length < r + 1.0 for c, r in z.blocked):
            continue
        if any(poly_dist(mid, other) < zone_lib.ROAD_W * 0.5 + 2.2 for other in z.road_polys.values() if other is not poly):
            continue
        if any((mid - Vector(s["pos"])).length < 3.0 for s in z.data["spawners"]):
            continue
        hd.chitin_wall(z, d, pts[0], pts[1], i // 2, 1.9)
        n += 1
    return n


# ---------------------------------------------------------------------------------------------------------------
def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=71, palette={
        "road": PATH, "street": PATH, "cliff_rock": (0.6, 0.63, 0.5), "cliff_rock_d": (0.46, 0.49, 0.38), "cliff_grass": (0.56, 0.56, 0.4),
        "hill_grass": (0.58, 0.58, 0.43), "wood": (0.5, 0.42, 0.32),
    })
    z.trail_color = (0.66, 0.64, 0.52)
    dn = Dress(z, seed=471)
    d_s4 = Dress(z, seed=472, tag="s4_cristal", when={"if": MOTHER_Q})
    d_shut = Dress(z, seed=473, tag="s0_porta", when={"unless": MOTHER_Q})
    d_open = Dress(z, seed=474, tag="s4_porta", when={"if": MOTHER_Q})
    d_heart = Dress(z, seed=475, tag="coracao_pulsante")       # sem `when`: sempre visível; a tag só dá nome próprio ao nó

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (sul: a Boca) e a volta para a Mata de Esporos ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 15)
    z.data["spawn"] = list(arrive)
    z.portal("to_field_spore", portal, "field_spore", SPORE_ARRIVE, "Mata de Esporos (Lv 52-54)")
    z.block(arrive, 7.0)
    print("BACK hive_core (target_pos do portal da Boca do Ninho; act4_ready.ARRIVE['hive_core'])", arrive)
    crystal = post(z, dn, d_s4)

    # ---------- estradas: o anel das câmaras, a volta do Lago, quatro raios e as duas pernas da Porta (nenhum beco) ----------
    gate = lambda g: H(HUB_R - 1.0, g, POST)
    loop = [H(LOOP_R, a, LAKE) for a in range(90, 451, 45)]
    ring = road("anel", RING, w=5.0)
    road("volta_lago", loop, w=4.6)
    road("boca", [portal, arrive, gate(90.0)])
    gal = road("galeria", [gate(-90.0), (0.0, 49.0), (1.5, 38.0), H(LOOP_R, 90.0, LAKE)], w=4.6)
    gal_n = road("norte", [H(LOOP_R, -90.0, LAKE), (-1.5, -33.0), ADRO], w=4.6)
    road("leste", [H(LOOP_R, 0.0, LAKE), (43.0, 7.0), (64.0, 8.0)])
    road("oeste", [H(LOOP_R, 180.0, LAKE), (-43.0, 7.0), (-64.0, 8.0)])
    road("posto_leste", [gate(0.0), (20.0, 66.0), (34.0, 54.0), (44.0, 44.0)], w=3.6)
    road("posto_oeste", [gate(180.0), (-20.0, 66.0), (-34.0, 54.0), (-44.0, 44.0)], w=3.6)
    road("coracao_sul", [(50.0, -30.0), (61.0, -34.0), HEART_FRONT], w=3.6)
    road("coracao_norte", [(26.0, -44.0), (44.0, -52.0), (58.0, -50.0), HEART_FRONT], w=3.6)
    road("camara", [ADRO, (0.0, -53.0)])
    z.arrival(arrive, toward=portal, r=5.5)
    hd.acid(z, dn, "digestivo", LAKE, LAKE_R)

    # ---------- chão: oliva com manchas de osso, veias escuras (tudo em tons do próprio chão) ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.08)
    dn.mottle([("ninho_claro", tones[0]), ("ninho_esc", tones[1]), ("ninho_musgo", (0.46, 0.5, 0.36))], [((0, 0), 104, 150)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.5)
    dn.mottle([("ninho_osso", (0.58, 0.59, 0.46)), ("ninho_osso_b", (0.55, 0.55, 0.42))], [((0, 0), 100, 40)], y=af.Y_PLOT, rmin=2.2, rmax=5.0, group="osso")
    vein = dn.m("patch_veia_ninho", tuple(v * 0.8 for v in GROUND))
    hd.veins(dn, LAKE, 46.0, vein, 14, y=af.Y_PLOT2, r0=0.36, r1=0.98, w=0.6, start=0.2)

    # ---------- POIs ----------
    corners, syn = mother_chamber(z, dn)
    heart_top = heart_landmark(z, d_heart)
    heart_portal, heart_front = heart_door(z, dn, d_shut, d_open)
    gaps = {}
    for k, (name, c) in enumerate(BROODS):
        gaps[name] = brood_chamber(z, dn, name, c, k)
    print("vaos das camaras:", {n: len(g) for n, g in gaps.items()})
    print("costelas da galeria:", gallery(z, dn, gal, ring), "+", gallery(z, dn, gal_n, ring, 1))
    for k, (a, rr) in enumerate(((20.0, 6.0), (150.0, 8.5), (260.0, 5.0))):       # ossadas meio afundadas no Lago (só visual, sem brilho)
        q = H(rr, a, LAKE)
        for j in range(4):
            e = (q[0] + (j - 1.5) * 0.9, q[1] + 0.25 * j)
            af.rib(dn, e, 90.0 + 20.0 * k, 1.5 + 0.25 * (j % 2), 1.3, r0=0.18, color=(0.74, 0.74, 0.62))
    bub = dn.m("patch_acido_bolha", (0.5, 0.53, 0.35))        # manchas mais claras na superfície (tom do próprio ácido)
    for k in range(9):
        q = H(3.0 + 1.2 * k, 77.0 * k, LAKE)
        dn.blob("acido", bub, q, 0.9 + 0.12 * (k % 3), 0.0262, 0.25, 10)
    for k in range(10):                                       # dentes do Lago: costelas curtas na margem, curvando para a água
        a = 36.0 * k + 12.0
        q = H(LAKE_R + 2.6, a, LAKE)
        af.rib(dn, q, along(-math.cos(math.radians(a)), -math.sin(math.radians(a))), 2.2 + 0.4 * (k % 2), 2.0, r0=0.24)
        dn.reserve(q[0], q[1], 0.8)

    # ---------- nós da colmeia e monstros (ninhada III; o mapa abre em S3). Teto do GDD §11.2: <= 110 vivos ----------
    af.nodes(z, NODES, None, block=4.0)
    M = MOBS
    sp = z.spawner
    for name, c in (BROODS[0], BROODS[2], BROODS[3], BROODS[5]):       # Roedores Ácidos: nas câmaras das diagonais
        sp(M["gnawer"], c[0], c[1], 7.0, 2, 24.0)
    for x, zz in ((64.0, 8.0), (-64.0, 8.0), (32.0, -20.0), (-32.0, -20.0)):      # Saltadores Duplos: câmaras L/O e dentro do anel
        sp(M["leaper"], x, zz, 7.0, 2, 26.0)
    for x, zz in ((84.0, -20.0), (-84.0, -20.0), (68.0, 60.0)):    # Esporeiros Pestilentos: cantos abertos de fora
        sp(M["sporecaster"], x, zz, 7.0, 2, 26.0)
    for x, zz in ((27.0, 31.0), (-27.0, 31.0), (38.0, -62.0), (-40.0, -60.0), (82.0, 28.0)):      # Couraças Rolantes
        sp(M["carapace"], x, zz, 6.0, 1, 40.0)
    for i in (6, 8, 10, 12, 15):                              # Bocas-de-Raiz Antigas: só na biomassa (`creep_only`), ao pé de um nó
        x, zz, _r = NODES[i]
        k = -8.0 / math.hypot(x, zz)
        sp(M["maw"], round(x + x * k, 1), round(zz + zz * k, 1), 4.0, 1, 45.0, when={"creep_only": True})
    for x, zz in ((78.0, -30.0), (-78.0, -30.0)):      # Grandes Sinapses (III; cada uma com escolta de 5: conta no teto)
        sp(M["grand"], x, zz, 5.0, 1, 190.0)
    sp(M["link"], -64.0, 62.0, 5.0, 1, 170.0)                 # Sinapse-Elo
    sp(BOSS_ID, ARENA[0], ARENA[1], 2, 1, 600.0)              # A Mãe-Ninho (chefe principal, grupo de 4)
    esc = 5 * sum(1 for s in z.data["spawners"] if s["monster_id"] in (M["grand"], M["link"]))      # 4 Roedores + 1 Saltador por sinapse (GDD §3.1)
    print("vivos: %d (x%.1f) / %d (x1,6), com as escoltas das sinapses  [teto 110]" % (af.live_count(z) + esc, af.SWARM_MULT, af.live_count(z, (), 1.6) + esc))

    # ---------- borda: morros de quitina, agulhas e galhos secos de coral ----------
    af.ring(z, "dead_tree", cols=DEAD, boulder=(0.62, 0.64, 0.54))
    rnd = random.Random(711)
    n_sp = 0
    for k in range(52):
        a = math.tau * (k + rnd.uniform(-0.3, 0.3)) / 52
        r = z.rim_r(a) - rnd.uniform(4.5, 9.0)
        q = (math.cos(a) * r, math.sin(a) * r)
        if dn.ok(q[0], q[1], 1.6, road=4.0, blocked=True, rim=1.0):
            chitin_spire(z, dn, q, rnd.uniform(4.5, 7.5), k)
            dn.reserve(q[0], q[1], 2.0)
            z.block(q, 3.0)
            n_sp += 1
    print("agulhas da borda:", n_sp)
    obs = z.data["obstacles"]
    z.scatter("dead_tree", [((-82.0, -62.0), 14, 5), ((84.0, 44.0), 12, 4), ((-80.0, 62.0), 14, 5), ((22.0, 98.0), 10, 3), ((0.0, 0.0), 100, 12)],
              0, (1.8, 4.4, 1.8), DEAD, margin=5.5, spacing=7.0, hub_r=0.0)
    z.rim_belt(56, (1.8, 4.8, 1.8), DEAD, kind="dead_tree")
    nrnd = random.Random(713)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 104, 30)], (1.4, 1.0, 1.2), [(0.66, 0.68, 0.56), (0.56, 0.58, 0.48)],
                   margin=3.8, spacing=4.0, scale=(0.7, 1.5), avoid=obs)
    nature.scatter(z.ob, free, nrnd, "stump", [((0, 0), 100, 14)], (1.1, 0.8, 1.1), [(0.6, 0.6, 0.48), (0.5, 0.5, 0.38)], margin=3.2, spacing=3.6, avoid=obs)
    nature.clear_banks(obs, [], [(LAKE, LAKE_R)], 0.0)

    # ---------- acabamento (sorteio próprio: a sim não muda) ----------
    dn.road_edges((0.6, 0.6, 0.47), extra=1.4, wvar=0.45)
    print("lances de muro no anel:", roadside_walls(z, dn, ring))
    af.node_ground(dn, NODES, GROUND)
    k = 0
    for q in dn.spots([((0, 0), 100, 40)], r=1.6, spacing=11.0, blocked=True, road=2.2):      # casulos, costelas soltas, cogumelos médios
        if any(math.hypot(q[0] - s["pos"][0], q[1] - s["pos"][1]) < s["radius"] * 0.6 for s in z.data["spawners"]):
            continue
        u = rnd.random()
        if u < 0.4:
            af.cocoons(dn, q, 4, 1.4, 1.0)
        elif u < 0.72:
            for j in range(3):
                af.rib(dn, (q[0] + j * 1.1 - 1.1, q[1] + 0.3 * j), 20.0 + 15.0 * j + 90.0 * (k % 4), 1.8 + 0.3 * j, 1.4, r0=0.16)
        elif u < 0.86 and dn.ok(q[0], q[1], 2.0, tall=True):
            af.fungus_tree(z, dn, q, rnd.uniform(4.0, 5.4), CAPS[k % 3], k=k)
            dn.reserve(q[0], q[1], 2.0)
        else:
            dn.outcrop(q, 2.0, 3, color=(0.62, 0.64, 0.52))
            dn.solid(q[0], q[1], 2.6, 2.6, 1.4)
        k += 1
    for q in dn.spots([((0, 0), 100, 44)], r=0.5, spacing=6.5, blocked=True, road=0.8):       # cogumelinhos e bolsas foscas (sem brilho)
        if rnd.random() < 0.6:
            dn.mushroom(q, rnd.uniform(0.9, 1.5), cap=CAPS[rnd.randrange(3)], glow=False)
        else:
            af.cocoon(dn, q, rnd.uniform(0.4, 0.6), sac=True)
    for i, (name, frac) in enumerate((("leste", 0.5), ("oeste", 0.5), ("norte", 0.5), ("posto_leste", 0.5), ("posto_oeste", 0.5), ("coracao_sul", 0.5))):
        poly = z.road_polys[name]
        j = int(len(poly) * frac)
        t = (poly[j + 1] - poly[j - 1]).normalized()
        q = poly[j] + Vector((-t.y, t.x)) * 3.6
        if dn.ok(q.x, q.y, 0.5, road=0.4):
            hd.sac_stalk(dn, (q.x, q.y), 2.4, math.degrees(math.atan2(t.y, t.x)) + 90.0, s=1.1)
            dn.solid(q.x, q.y, 0.5, 0.5, 2.0)

    # ---------- dados para a integração (WP5/WP8) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data["future_portals"] = [
        {"id": "to_hive_heart", "pos": r2(heart_portal), "arrive": r2(heart_front), "target_map": "hive_heart",
         "label": "O Coração do Coro (raide, Lv 55)", "level": 55, "if": MOTHER_Q},
    ]
    z.data["places"] = [{"id": "posto_trincheira", "type": "camp", "pos": list(POST)},
                        {"id": "porta_coracao", "type": "dungeon", "pos": list(DOOR), "dungeon": "hive_heart"}]
    z.data["boss_hint"] = {"id": BOSS_ID, "name": "A Mãe-Ninho", "level": 55, "pos": list(ARENA), "radius": 2.0, "arena_r": ARENA_R,
                           "clear_r": ARENA_R + 0.5, "respawn": 600.0, "corner_nodes": [list(q) for q in corners], "node_id": af.NODE_ID,
                           "synapses": [list(q) for q in syn], "synapse_id": MOBS["grand"], "entry": [ARENA[0], ARENA[1] + ARENA_R],
                           "heart": {"pos": list(HEART_LM), "height": round(heart_top, 1)},
                           "note": "F2: 2 Sinapses nos pontos `synapses` (ward 0,5). F3: 4 Nos de Camara (no-mae) em `corner_nodes`, a 14 m do "
                                   "centro; 4 nos x 4 casas/tick enchem a arena (~79 casas de 4 m) em ~10 s. A arena comeca LIMPA: nenhum no "
                                   "do mapa chega a ela. Pulso do Coracao: creep_all no raio da arena"}
    z.data["stage_tags"] = [{"tag": "s4_cristal", "if": MOTHER_Q}, {"tag": "s0_porta", "unless": MOTHER_Q}, {"tag": "s4_porta", "if": MOTHER_Q}]
    z.data["crystal_hint"] = {"pos": r2(crystal), "if": MOTHER_Q}
    z.data["fx_hint"] = [{"kind": "heart_pulse", "pos": list(HEART_LM), "height": round(heart_top, 1), "node": "Z_hive_core_det_coracao_pulsante_alto_1_0",
                          "note": "o Coracao pulsante e malha propria (origem no pe): pulsar a escala ~3% a cada batida; no aviso do Pulso do "
                                  "Coracao quem acende sao as veias da biomassa (creep_view), nao este no"}]
    z.data["hangouts"] += [[ADRO[0] - 3.0, ADRO[1] + 2.0], [HEART_FRONT[0] - 3.0, HEART_FRONT[1] + 3.0], [3.0, 46.0], [-27.0, 4.0]]
    z.data["poi"] = {"posto": [POST[0], POST[1] + 3.0], "camara": [ARENA[0], ARENA[1] + 6.0], "galeria": [0.0, 40.0], "lago": [LAKE[0], LAKE[1] + 22.0],
                     "ninhada": [BROODS[2][1][0] - 2.0, BROODS[2][1][1] + 2.0], "porta": [HEART_FRONT[0] + 1.0, HEART_FRONT[1] + 1.0],
                     "coracao": [HEART_LM[0], HEART_LM[1] + 6.0], "chegada": list(arrive)}
    z.data["landmark"] = {"id": "coracao_pulsante", "pos": list(HEART_LM), "height": round(heart_top, 1)}
    z.data["monster_ids"] = dict(MOBS, boss=BOSS_ID)
    safe = [arrive, crystal, heart_front] + [v[:2] for v in z.data["npcs"].values()]
    cov, valley, mask, cells = af.creep_cover(z, NODES, safe)
    in_arena = sum(1 for x, zz in cells if math.hypot(x - ARENA[0], zz - ARENA[1]) < ARENA_R)
    print("BIOMASSA S3-S4: %d casas = %.1f%% do vale (%d casas; mascara %d); casas dentro da arena: %d" % (cov, 100.0 * cov / valley, valley, mask, in_arena))
    z.data["creep_hint"] = {"plane_y_mm": 6.6, "target_pct": 70, "s0_pct": round(100.0 * cov / valley, 1),
                            "nodes": [[x, zz, r, ""] for x, zz, r in NODES], "arena_cells_at_start": in_arena,
                            "note": "nodes = [x, z, raio da biomassa (creep_node.radius), quest do `unless` (vazio: o Ninho continua vivo em S4)]; "
                                    "% = casas de 4 m cobertas / casas dentro da borda, com a mascara do GDD 7.1.2"}
    z.data["gather_hint"] = [
        {"item": "Quitina Viva", "shape": "shell", "pos": [78.0, -8.0], "radius": 5.0, "count": 3},
        {"item": "Quitina Viva", "shape": "shell", "pos": [-78.0, -8.0], "radius": 5.0, "count": 3},
        {"item": "Glândula de Sinapse (rara)", "shape": "mushroom", "pos": [LAKE[0] + 30.0, LAKE[1] + 24.0], "radius": 6.0, "count": 2},
        {"item": "Glândula de Sinapse (rara)", "shape": "mushroom", "pos": [-36.0, -52.0], "radius": 6.0, "count": 2},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "mounts": True,
                             "note": "oliva; estradas/clareiras de osso (road, patch_ninhada_*, patch_camara_mae); agua_acida = lago fosco "
                                     "(water_tint); cristal do Posto so em S4; ceu fechado/âmbar baixo no ambiente do MapDef"}

    for d in (dn, d_s4, d_shut, d_open, d_heart):
        d.flush()
    cams = dict(z.data["poi"])
    poi = cams.get(os.environ.get("HIVE_POI", "camara"), cams["camara"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(ARENA), "porta": list(HEART_FRONT), "lago_volta": list(H(LOOP_R, 45.0, LAKE)),
                                        **{"ninhada_" + n: list(c) for n, c in BROODS}})
    af.creep_preview(z, cells)
    af.stage_hide(z, "HIVE_STAGE", {"s3": ("s4_cristal", "s4_porta"), "s4": ("s0_porta",)})
    return data
