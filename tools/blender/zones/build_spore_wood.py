"""A Mata de Esporos (field_spore, Ato IV "O Enxame Vivo", Lv 52-54): o bosque ao sul do Forte Semeadura, onde as
estrelas verdes caíram. Aqui o chão vivo é a regra. GDD design/gdd/ato4-enxame-50-55.md (§2.2, §2.3, §3, §4.1, §7).
Chegada a NORTE (o Forte sai pela garganta sul, rumo 180; a chegada fica no rumo oposto, 0).

  * CENTRO    Posto Avançado da Trincheira (hub): vala em anel com cavalos de frisa e tochas, barracas, fogo. O cristal
              chega em S2 (`if hx4_harvest`): `crystal_hint` + lote `s2_cristal`.
  * CENTRO-N  Boca do Ninho (noroeste do Posto): o sumidouro de costelas; portal para hive_core (S3, `if hx4_spores`).
  * NORTE     Recife de Quitina (nor-nordeste): entrada de dg_digest (Câmaras de Digestão; S2, `if hx4_harvest`).
  * LESTE     Cratera da Queda: arena de 18 m de raio (~36 m) do Coro Faminto, Chefe de Mundo (D15); três pontos de lobo.
  * SUL       Ninho Velho: arena de 13 m da Avó-Casulo (chefe de campo 2, nó-mãe).
  * OESTE     Bosque de Talos: cogumelos-árvore de 8-12 m, longe das estradas (peças altas: translúcidas na frente do boneco).
  * MARCO     o Pilar-esporo: torre de coral-fungo de 20 m a sudoeste, fora das estradas (nuvens de esporo = fx até S3).
  Lugares (`_check_places`): Cabana do Micólogo e Abrigo do Batedor (cabanas), Patrulha Perdida (acampamento tomado),
  Pedra dos Nomes (santuário), Recife de Quitina (masmorra). O Posto Avançado é o hub (centro): o check pede lugar a mais
  de 40 m do centro, por isso o acampamento "de lugar" é a Patrulha Perdida (mesma solução da Avenida do Cortejo).

Leitura de cima: chão musgo-osso com manchas de musgo âmbar e osso-esverdeado (tons do próprio chão); o cinza do Posto
no meio; as duas arenas redondas (a cratera a leste com a borda de pedra, o ninho ao sul com a roda de casulos velhos);
os chapéus do Bosque a oeste. A biomassa (creep_view, plano a 6,6 mm) cobre ~50% em S0: na foto do loop de layout aparece
como prévia (act4_fields.creep_preview, não exportada). Névoa de esporos = só fx (data["fx_hint"]), nunca chão saturado.

Pilha de planos (mm): ver act4_fields (manchas 0,8-2,4 · musgo 3,2/4,0 · POI/arena 5,2/5,6 · lugares 6,0 · BIOMASSA 6,6
· acostamento 9,8 · trilha 10,8 · estrada 12 · largos 14). A estrada (12) fica acima da biomassa: nota para o WP-C.

Estágios (data["stage_tags"]; lote com tag nunca colide):
  s2_cristal (hx4_harvest): o pedestal do cristal no Posto
  s0_boca (até hx4_spores) / s3_boca (hx4_spores): a membrana fechada / a Boca do Ninho aberta
  s0_esporos (até hx4_spores): os tufos de esporo no topo do Pilar
Nós da colmeia: 15, todos `unless hx4_mother` (S4: a biomassa recua; o Coro traz o próprio nó-mãe).
Ninhadas: a Mata abre em S1, então cada ponto tem `<família>_b2` (`unless hx4_spores`) e `<família>_b3` (`if hx4_spores`).

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_spore_wood <pasta_png> --export
    (SPORE_POI=<posto|boca|recife|cratera|ninho|bosque|pilar|micologo|batedor|pedra|patrulha|chegada>; SPORE_STAGE=<s0|s2|s3>
     esconde, só na foto, os lotes dos outros estágios; FIELD_PV_CREEP=0 tira a prévia da biomassa; ZONE_PV_SPAWN=0 os discos)
"""
import math
import os
import random

from mathutils import Vector

import act2_dress
import act3_fields
import act4_dress
import act4_fields as af
import act4_ready
import nature
import places
import zone_lib
from act4_dress import H, facing, loc, tang
from act4_fields import HARVEST_Q, MOTHER_Q, SPORES_Q
from dress import Dress
from zone_lib import Zone, along

ZONE = "field_spore"
SEMEADURA_ARRIVE = (0.0, 96.8)           # chegada em city_semeadura (future_portals to_field_spore "arrive")
ARRIVE_DEG = -90.0                       # graus do jogo (x = cos, z = sin): norte
HUB_R = 15.0
HUB_GATES = [-90.0, 0.0, 90.0, 180.0]
MOUTH, MOUTH_FACE = (-36.0, -50.0), (0.5, 0.87)        # Boca do Ninho (olha para sul-sudeste: a estrada e a câmera)
REEF, REEF_FACE = (50.0, -79.0), (-0.62, 0.78)         # Recife de Quitina (a boca olha para sudoeste)
CRATER, CRATER_R = (77.0, 10.0), 18.0                  # Cratera da Queda: arena do Coro Faminto
NEST, NEST_R = (4.0, 83.0), 13.0                       # Ninho Velho: arena da Avó-Casulo
GROVE, GROVE_R = (-79.0, 8.0), 19.0                    # Bosque de Talos
PILLAR = (-40.0, 54.0)                                 # o Pilar-esporo
POND, POND_R = (44.0, 52.0), 8.0                       # a Lagoa Turva
MYCO = (-57.0, -24.0)
SCOUT = (47.0, -36.0)
NAMES = (-34.0, 82.0)
LOST = (72.0, 58.0)
BOSS_ID, WORLD_BOSS_ID = "boss_cocoon_grandmother", "boss_choir"      # ids de trabalho: A Avó-Casulo / O Coro Faminto
MOBS = {"gnawer": "gnawer", "leaper": "leaper", "sporecaster": "sporecaster", "carapace": "carapace", "maw": "root_maw",
        "synapse": "synapse_b2", "link": "synapse_link", "grand": "grand_synapse_b3", "node": af.NODE_ID}
# nós: (x, z, raio da biomassa). Anel de dentro (a 45-55 m do Posto) e anel de fora (a 80-95 m)
NODES = [(47.0, 17.0, 22.0), (21.0, 45.0, 22.0), (-17.0, 47.0, 22.0), (-41.0, 24.0, 22.0), (17.0, -47.0, 22.0), (27.0, -37.0, 20.0),
         (78.0, 40.0, 22.0), (40.0, 82.0, 22.0), (-52.0, 78.0, 22.0), (-73.0, 42.0, 22.0), (-84.0, -18.0, 22.0), (-69.0, -48.0, 22.0),
         (-36.0, -76.0, 22.0), (-16.0, -84.0, 20.0), (70.0, -46.0, 22.0)]

GROUND = (0.58, 0.58, 0.45)              # musgo-osso (sugestão de MapDef.ground_color)
POST_FLOOR = (0.64, 0.63, 0.6)
CAPS = [(0.78, 0.68, 0.46), (0.7, 0.73, 0.55), (0.82, 0.72, 0.5), (0.68, 0.65, 0.5)]
DEAD = [(0.7, 0.72, 0.6), (0.6, 0.6, 0.48), (0.66, 0.58, 0.42)]
STONE, STONE_D = (0.62, 0.62, 0.58), (0.48, 0.48, 0.46)

PLACES = [
    {"type": "cabin", "id": "micologo", "pos": MYCO, "face": 40.0, "npc": "mycologist", "roof": (0.6, 0.52, 0.36), "wall": (0.76, 0.72, 0.6)},
    {"type": "cabin", "id": "abrigo_batedor", "pos": SCOUT, "face": 20.0, "npc": "spore_scout", "roof": (0.46, 0.46, 0.4), "wall": (0.68, 0.64, 0.54)},
    {"type": "shrine", "id": "pedra_dos_nomes", "pos": NAMES, "npc": "names_stone", "ground": (0.66, 0.65, 0.6)},
    {"type": "camp", "id": "patrulha_perdida", "pos": LOST, "face": 215.0, "mob": "gnawer_b2", "count": 3, "cloth": (0.64, 0.62, 0.54), "respawn": 28.0,
     "ground": (0.56, 0.54, 0.44)},
]


def fc(a):
    return facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))


def outpost(z, d, d_s2):
    """Hub: o Posto Avançado da Trincheira. Vala em anel (tons do chão) com cavalos de frisa e quatro vãos com tochas,
    chão cinza batido, três pavilhões da Aurora, fogo de cozinha, carga. Em S2 ganha o pedestal do cristal."""
    z.patch("posto", (0.0, 0.0), HUB_R + 2.5, POST_FLOOR, y=af.Y_PLACE)
    lt, dk = act2_dress.floor_tone_colors(GROUND, 0.12)
    ash, ditch = d.m("patch_vala_cinza", lt), d.m("patch_vala", tuple(v * 0.62 for v in GROUND))
    n = 20
    for i in range(n):
        a = 360.0 * (i + 0.5) / n
        if any(abs((a - g + 180.0) % 360.0 - 180.0) < 15.0 for g in HUB_GATES):
            continue
        a0, a1 = math.radians(a - 9.4), math.radians(a + 9.4)
        d.arc("vala", ash, (0.0, 0.0), HUB_R + 4.4, a0, a1, 5.0, y=0.0068, wvar=0.25, step=2.0)
        d.arc("vala", ditch, (0.0, 0.0), HUB_R + 4.4, a0, a1, 2.2, y=0.0072, wvar=0.2, step=2.0)
        q = H(HUB_R, a)
        d.spikes(q, tang(a), 4.2, color=(0.36, 0.3, 0.24))
        z.ob("wall", q[0], q[1], (4.4, 1.4, 1.2), tang(a), visible=False)
    z.data["town"] = {"center": [0.0, 0.0], "radius": HUB_R, "gates": [list(H(HUB_R, g)) for g in HUB_GATES]}
    for g in HUB_GATES:
        for s in (-1, 1):
            q = H(HUB_R + 0.4, g + s * 13.5)
            d.torch(q, 2.6)
            z.ob("pillar", q[0], q[1], (0.5, 2.6, 0.5), visible=False)
    for k, a in enumerate((-135.0, -45.0, 135.0)):
        q = H(9.4, a)
        d.tent_aurora(q, fc(a), 1.0, color=(0.82, 0.82, 0.78), trim=act4_dress.AURORA, gold=act4_dress.AMBER)
        d.solid(q[0], q[1], 3.2, 3.2, 3.0)
    d.cookfire((0.0, 0.0), 1.1, 20.0)
    d.solid(0.0, 0.0, 1.9, 1.9, 1.0)
    d.cargo(H(11.0, 28.0), 5, 1.3)
    d.woodpile(H(11.6, 62.0), tang(62.0), 3, 2.4, color=act4_dress.STAKE)
    d.weapon_rack(H(11.5, -62.0), fc(-62.0))
    d.flag(H(12.4, -108.0), act4_dress.AURORA, h=5.0, rot=0.0, tatter=True, w=1.1, drop=1.8)
    plinth = H(7.4, 45.0)
    st = d_s2.m("posto_pedestal", (0.72, 0.74, 0.78))
    d_s2.cyl("cristal", st, plinth, 1.5, 1.35, 0.3, 0.0, 8)
    d_s2.cyl("cristal", st, plinth, 1.05, 0.95, 0.3, 0.3, 8)
    for k in range(4):
        d_s2.cyl("cristal", st, H(1.9, 45.0 + 90.0 * k, plinth), 0.16, 0.12, 1.1, 0.0, 5)
    z.npc("outpost_sergeant", 2.6, -2.8, -140.0)              # a Sargento do Posto (missões da Mata)
    z.npc("outpost_quartermaster", *H(8.0, 20.0), -110.0)     # intendente (mercador)
    z.npc("outpost_medic", *H(7.0, 150.0), 110.0)             # curandeiro (poções)
    z.data["hangouts"] = [list(H(r, a)) for r, a in ((3.6, 60.0), (3.8, 170.0), (3.6, -70.0), (7.5, 95.0), (8.0, -90.0), (11.0, 178.0),
                                                      (11.5, 0.0), (11.0, 100.0), (6.0, -20.0), (11.0, -120.0))]
    z.cam_game = (0.0, 0.0)
    z.block((0.0, 0.0), HUB_R + 7.0)
    return plinth


def nest_mouth(z, d, d_shut, d_open, c, face):
    """Boca do Ninho: um sumidouro. Monte baixo de quitina, a boca escura virada para `face`, costelas em arco dos dois
    lados e raízes que saem dela. Até S3 a membrana fecha a boca; depois ela abre (brilho pálido). Devolve (portal, frente)."""
    rot = facing(*face)
    md, m = d.m("quitina_54", af.CHITIN_D), d.m("quitina_70", af.CHITIN)
    d.cyl("boca", md, c, 7.4, 5.4, 2.2, 0.0, 11, jitter=0.1)
    d.cyl("boca", m, loc(c, rot, 0.0, -0.8), 5.2, 2.6, 1.8, 2.2, 9, jitter=0.12)
    mouth = loc(c, rot, 0.0, 6.6)
    d.box("boca", d.m("dungeon_boca", (0.04, 0.04, 0.03)), mouth, (4.6, 3.0, 1.6), rot, 0.0)
    d.box("boca", md, loc(c, rot, 0.0, 6.9), (6.2, 0.9, 1.2), rot, 3.0)
    for s in (-1, 1):
        for k in range(3):
            q = loc(c, rot, s * (2.9 + 1.1 * k), 7.2 + 1.5 * k)
            af.rib(d, q, rot + (180.0 if s > 0 else 0.0), 4.4 - 0.7 * k, 2.6 - 0.3 * k, r0=0.3)
        z.ob("pillar", *loc(c, rot, s * 3.4, 7.6), (1.0, 3.0, 2.4), rot, visible=False)
    af.roots(d, c, 9, 12.0, 0.36, start=15.0, arch=0.4, r_in=7.0)
    af.cocoons(d, loc(c, rot, 8.6, 2.0), 4, 1.5, 1.1)
    af.cocoons(d, loc(c, rot, -8.4, 3.0), 3, 1.4, 1.0)
    d_shut.box("boca", d_shut.m("casulo", af.COCOON), loc(c, rot, 0.0, 7.5), (4.2, 2.8, 0.3), rot, 0.0, tilt=(-6, 0))
    for k in range(3):
        d_shut.box("boca", d_shut.m("casulo_musgo", af.MOSS), loc(c, rot, -1.4 + 1.4 * k, 7.72), (0.16, 2.7, 0.1), rot + 8.0 * (k - 1), 0.0, tilt=(-6, 0))
    d_open.box("boca", d_open.m("glow_boca_ninho", (0.82, 0.86, 0.6)), loc(c, rot, 0.0, 7.36), (3.6, 2.5, 0.1), rot, 0.06)
    for s in (-1, 1):
        d_open.box("boca", d_open.m("casulo", af.COCOON), loc(c, rot, s * 2.3, 7.7), (1.1, 2.4, 0.2), rot + s * 34.0, 0.0, tilt=(-14, 0))
    z.ob("hill", c[0], c[1], (14.0, 4.0, 14.0), visible=False)
    z.block(c, 12.0)
    return loc(c, rot, 0.0, 9.6), loc(c, rot, 0.0, 14.0)


def chitin_reef(z, d, c, face):
    """Recife de Quitina: placas e leques de quitina clara que sobem do chão como um recife seco, agulhas de coral, bolsas
    âmbar; a boca (dg_digest) abre na base, virada para `face`. Devolve (portal, frente)."""
    rot = facing(*face)
    m, md = d.m("quitina_70", af.CHITIN), d.m("quitina_54", af.CHITIN_D)
    coral = d.m("coral_osso", (0.78, 0.74, 0.6))
    d.tall(c)
    d.cyl("recife", md, c, 7.0, 5.0, 2.4, 0.0, 10, jitter=0.12)
    for k in range(9):                                        # leques: placas em arco atrás da boca
        a = -70.0 + 17.5 * k
        x, yb = math.sin(math.radians(a)) * 5.6, -1.0 - math.cos(math.radians(a)) * 2.6
        hh = 4.4 + 2.6 * math.cos(math.radians(a)) + (k % 3) * 0.7
        d.box("recife", m if k % 2 else md, loc(c, rot, x, yb), (2.6, hh, 0.5), rot - a * 0.6, 1.2, tilt=(8.0, a * 0.22))
        d.cyl("recife", coral, loc(c, rot, x * 1.1, yb - 1.5), 0.6, 0.0, hh + 1.6, 0.6, 5, k * 20.0, tilt=(6.0, a * 0.2))
    for k, (x, yb, s) in enumerate(((-3.6, 2.2, 0.5), (3.8, 2.0, 0.44), (0.0, -1.0, 0.6), (2.0, -3.4, 0.4))):
        d.rock("recife", d.m("bolsa_ambar", af.SAC), loc(c, rot, x, yb), s, 3.0 + k * 0.5, 0.95)
    d.tall()
    mouth = loc(c, rot, 0.0, 5.6)
    d.box("recife", d.m("dungeon_boca", (0.04, 0.04, 0.03)), mouth, (4.2, 3.0, 1.4), rot, 0.0)
    d.box("recife", d.m("glow_dg_digest", (0.8, 0.86, 0.56)), loc(c, rot, 0.0, 6.32), (3.2, 2.5, 0.1), rot, 0.06)
    d.box("recife", md, loc(c, rot, 0.0, 6.0), (6.0, 0.9, 1.2), rot, 3.0)
    for s in (-1, 1):
        af.rib(d, loc(c, rot, s * 2.8, 6.6), rot + (180.0 if s > 0 else 0.0), 4.0, 2.4)
        d.box("recife", m, loc(c, rot, s * 4.6, 5.0), (2.0, 3.4, 0.5), rot + s * 30.0, 0.0, tilt=(0, s * 8.0))
        z.ob("lamp", *loc(c, rot, s * 4.4, 10.5), (0.4, 2.8, 0.4))
    z.ob("hill", c[0], c[1], (14.0, 6.0, 12.0), rot, visible=False)
    z.block(c, 12.0)
    return loc(c, rot, 0.0, 8.6), loc(c, rot, 0.0, 13.0)


def fall_crater(z, d, c, r, gaps=(180.0, 60.0, -60.0)):
    """Cratera da Queda: bacia rasa de terra escura (tons do chão), borda de pedra revirada com três vãos (o da estrada a
    oeste), lascas da 'estrela verde' cravadas na borda e os três assentos dos lobos do Coro. Nada sólido dentro do raio.
    Devolve os pontos dos lobos."""
    floor = (0.5, 0.5, 0.4)
    af.arena(z, d, "cratera", c, r, floor, rings=(0.32, 0.62, 0.9))
    rock, rock_l = d.m("cratera_pedra", (0.5, 0.48, 0.42)), d.m("cratera_pedra_clara", (0.64, 0.62, 0.54))
    shard = d.m("estrela_lasca", (0.7, 0.8, 0.62))
    n = 26
    for i in range(n):
        a = 360.0 * i / n
        if any(abs((a - g + 180.0) % 360.0 - 180.0) < (16.0 if g == gaps[0] else 9.0) for g in gaps):
            continue
        q = H(r + 2.6, a, c)
        s = 2.0 + 0.5 * ((i * 7) % 3)
        d.rock("cratera", rock if i % 2 else rock_l, q, s, -0.2, 0.62, sx=1.3, rot=tang(a))
        d.rock("cratera", rock_l if i % 2 else rock, H(r + 5.0, a + 5.0, c), s * 0.6, -0.1, 0.6)
        z.ob("hill", q[0], q[1], (s * 2.2, 1.6, s * 1.5), tang(a), visible=False)
        if i % 5 == 2:
            d.cyl("cratera", shard, H(r + 2.2, a + 4.0, c), 0.5, 0.0, 3.2, 0.6, 5, a, tilt=(18.0, 12.0))
    lobes = [H(r * 0.56, a, c) for a in (-90.0, 30.0, 150.0)]
    lt, dk = act2_dress.floor_tones(d, "cratera", floor, 0.1)
    for k, q in enumerate(lobes):
        d.slab("cratera", dk, lt, q, 2.6, 0.1, 0.18)
    d.blob("cratera", dk, c, 4.2, af.Y_ARENA + 0.001, 0.25)
    z.block(c, r + 8.0)
    return lobes


def old_nest(z, d, c, r, gap=-90.0):
    """Ninho Velho: a arena da Avó-Casulo. Clareira em tons do chão, roda de casulos velhos e rachados (grandes, por fora
    do raio) ligados por fios, com o vão para o norte (a estrada). Nada sólido dentro do raio."""
    af.arena(z, d, "ninho_velho", c, r, (0.6, 0.58, 0.46))
    web = d.m("ninho_fio", (0.82, 0.82, 0.72))
    old = d.m("casulo_velho", (0.8, 0.78, 0.64))
    prev = None
    for i in range(14):
        a = 360.0 * i / 14 + 12.0
        if abs((a - gap + 180.0) % 360.0 - 180.0) < 26.0:
            prev = None
            continue
        q = H(r + 2.4, a, c)
        s = 1.7 + 0.5 * ((i * 5) % 3)
        d.cyl("ninho", old, q, 0.6 * s, 0.75 * s, 0.9 * s, 0.0, 7, jitter=0.08)
        d.cyl("ninho", old, q, 0.75 * s, 0.3 * s, 1.0 * s, 0.9 * s, 7, jitter=0.1)
        d.box("ninho", d.m("ninho_racha", (0.2, 0.19, 0.15)), H(0.66 * s, a + 180.0, q), (0.2, 1.1 * s, 0.1), tang(a), 0.4 * s, tilt=(0, 12.0))
        z.ob("pillar", q[0], q[1], (1.5 * s, 1.9 * s, 1.5 * s), visible=False)
        if prev:
            mid = ((q[0] + prev[0]) * 0.5, (q[1] + prev[1]) * 0.5)
            d.tube("ninho", web, [(prev[0], prev[2], prev[1]), (mid[0], 1.0, mid[1]), (q[0], 1.7 * s, q[1])], 0.06, 0.06, 4)
        prev = (q[0], q[1], 1.7 * s)
    af.roots(d, H(r + 3.0, 90.0, c), 7, 7.0, 0.3, start=200.0, arch=0.4, r_in=1.0)


def spore_pillar(z, d, d_cloud, c):
    """MARCO: o Pilar-esporo (20 m). Torre de coral-fungo em gomos tortos, prateleiras de orelha-de-pau, bolsas âmbar e a
    coroa aberta em taça; até S3 solta tufos de esporo (lote `s0_esporos` + fx do jogo). Peça alta."""
    body, body_d = d.m("pilar_coral", (0.86, 0.85, 0.7)), d.m("pilar_coral_esc", (0.72, 0.71, 0.56))
    shelf = d.m("pilar_orelha", (0.68, 0.58, 0.38))
    d.cyl("pilar", body_d, c, 5.4, 4.6, 0.5, 0.0, 10, jitter=0.1)                 # sapata baixa (lê de cima)
    d.tall(c)
    y, r = 0.3, 3.3
    for k in range(6):
        h = 3.6 - 0.2 * k
        off = (c[0] + 0.5 * math.sin(k * 1.9), c[1] + 0.45 * math.cos(k * 1.3))
        d.cyl("pilar", body if k % 2 else body_d, off, r, r * 0.84, h, y, 8, k * 23.0, jitter=0.07)
        for j in range(3):                                    # prateleiras
            a = 120.0 * j + 47.0 * k
            q = H(r * 0.86, a, off)
            d.cyl("pilar", shelf, q, 1.5 - 0.12 * k, 0.5, 0.36, y + h * (0.35 + 0.2 * j), 6, a)
        if k % 2 == 0:
            q = H(r * 0.9, 80.0 + 70.0 * k, off)
            d.rock("pilar", d.m("glow_bolsa_ambar", af.SAC_GLOW), q, 0.5, y + h * 0.5, 1.0)
        y += h * 0.94
        r *= 0.86
    d.cyl("pilar", body, c, r, r * 2.3, 1.5, y, 9, jitter=0.08)                   # a taça
    d.cyl("pilar", body_d, c, r * 2.3, r * 2.0, 0.3, y + 1.5, 9, cap=False)
    d.tall()
    puff = d_cloud.m("esporo_tufo", (0.84, 0.82, 0.66))
    d_cloud.tall(c)
    for k in range(5):
        q = H(1.2 + 0.5 * k, 72.0 * k, c)
        d_cloud.rock("pilar", puff, q, 0.9 - 0.1 * k, y + 1.8 + 0.7 * k, 0.8)
    d_cloud.tall()
    af.roots(d, c, 8, 9.0, 0.4, start=5.0, arch=0.5, r_in=4.4, color=(0.58, 0.58, 0.46))
    z.ob("pillar", c[0], c[1], (7.4, 20.0, 7.4), visible=False)
    z.block(c, 11.0)
    return y + 1.8


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=67, palette={
        "road": (0.72, 0.68, 0.56), "street": (0.7, 0.68, 0.6), "agua_turva": (0.42, 0.5, 0.44),
        "cliff_rock": (0.64, 0.66, 0.54), "cliff_rock_d": (0.5, 0.52, 0.43), "cliff_grass": (0.6, 0.57, 0.4),
        "hill_grass": (0.62, 0.6, 0.44), "wood": (0.5, 0.42, 0.32),
    })
    z.trail_color = (0.66, 0.62, 0.5)
    dn = Dress(z, seed=431)
    d_s2 = Dress(z, seed=432, tag="s2_cristal", when={"if": HARVEST_Q})
    d_shut = Dress(z, seed=433, tag="s0_boca", when={"unless": SPORES_Q})
    d_open = Dress(z, seed=434, tag="s3_boca", when={"if": SPORES_Q})
    d_cloud = Dress(z, seed=435, tag="s0_esporos", when={"unless": SPORES_Q})

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (norte) e a volta para o Forte ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 17)
    z.data["spawn"] = list(arrive)
    z.portal("to_city_semeadura", portal, "city_semeadura", SEMEADURA_ARRIVE, "Forte Semeadura (Lv 50-55)")
    z.block(arrive, 8.0)
    print("BACK field_spore (target_pos do portal sul do Forte; act4_ready.ARRIVE)", arrive)
    crystal = outpost(z, dn, d_s2)

    # ---------- POIs com frente (antes das estradas: elas chegam na frente de cada boca) ----------
    mouth_portal, mouth_front = nest_mouth(z, dn, d_shut, d_open, MOUTH, MOUTH_FACE)
    reef_portal, reef_front = chitin_reef(z, dn, REEF, REEF_FACE)

    # ---------- estradas: quatro raios e quatro laços (sem beco) ----------
    gate = lambda g: H(HUB_R - 1.0, g)
    j_n, j_w, j_s, j_e = (2.0, -60.0), (-52.0, 2.0), (4.0, 62.0), (51.0, 8.0)
    mf, rf = (round(mouth_front[0], 1), round(mouth_front[1], 1)), (round(reef_front[0], 1), round(reef_front[1], 1))
    road("norte", [portal, arrive, (-4.0, -76.0), j_n, (5.0, -46.0), (-2.0, -30.0), gate(-90.0)])
    road("oeste", [gate(180.0), (-32.0, 5.0), j_w])
    road("sul", [gate(90.0), (4.0, 30.0), (-3.0, 46.0), j_s])
    road("leste", [gate(0.0), (30.0, -4.0), (44.0, 4.0), j_e])
    road("laco_no", [j_n, (-12.0, -51.0), mf, (-40.0, -23.0), (-47.0, -10.0), j_w], w=3.6)
    road("laco_so", [j_w, (-55.0, 22.0), (-60.0, 42.0), (-52.0, 62.0), (-32.0, 68.0), (-12.0, 66.0), j_s], w=3.6)
    road("laco_se", [j_s, (20.0, 66.0), (36.0, 68.0), (54.0, 66.0), (60.0, 46.0), (56.0, 26.0), j_e], w=3.6)
    road("laco_ne", [j_e, (56.0, -10.0), (60.0, -30.0), (54.0, -52.0), rf, (24.0, -68.0), j_n], w=3.6)
    z.arrival(arrive, toward=portal, r=6.0)
    z.plaza("largo_boca", mf, 5.0, "road")
    z.plaza("largo_recife", rf, 5.0, "road")
    z.plaza("largo_cratera", j_e, 5.0, "road")
    z.plaza("largo_ninho", j_s, 5.0, "road")
    z.water_tint("agua_turva")
    z.lake("lagoa_turva", POND, POND_R, material="agua_turva")

    # ---------- chão: musgo âmbar e osso-esverdeado em tons do próprio chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.08)
    dn.mottle([("mata_claro", tones[0]), ("mata_esc", tones[1]), ("mata_ambar", (0.64, 0.59, 0.42))], [((0, 0), 104, 150)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.5)
    dn.mottle([("mata_osso", (0.66, 0.68, 0.56)), ("mata_musgo", (0.5, 0.54, 0.38))], [((0, 0), 100, 44)], y=af.Y_PLOT, rmin=2.2, rmax=5.0, group="musgo")

    # ---------- arenas, marco e lugares ----------
    lobes = fall_crater(z, dn, CRATER, CRATER_R)
    old_nest(z, dn, NEST, NEST_R)
    pillar_top = spore_pillar(z, dn, d_cloud, PILLAR)
    places.build(z, PLACES)
    z.data["places"].append({"id": "recife_quitina", "type": "dungeon", "pos": list(REEF)})
    # Pedra dos Nomes: a laje do memorial no meio da roda, com as fitas dos que o enxame levou
    dn.box("memorial", dn.m("memorial_laje", STONE), NAMES, (1.6, 2.6, 0.5), 15.0, 0.0, tilt=(4, 0))
    dn.box("memorial", dn.m("memorial_base", STONE_D), NAMES, (2.4, 0.3, 1.2), 15.0, 0.0)
    for k, a in enumerate((30.0, 110.0, 200.0, 290.0)):
        dn.flag(H(5.0, a, NAMES), [(0.82, 0.8, 0.7), act4_dress.AURORA, (0.8, 0.68, 0.34), (0.7, 0.72, 0.62)][k], h=2.6, rot=-a, tatter=True, w=0.6, drop=1.3)
    # Cabana do Micólogo: estantes de cogumelos secando e frascos
    for k in range(4):
        q = (MYCO[0] - 8.6 + k * 1.5, MYCO[1] + 8.8 - k * 0.6)
        dn.box("micologo", dn.m("micologo_estante", (0.5, 0.4, 0.3)), q, (1.2, 1.3, 0.4), 12.0, 0.0)
        dn.mushroom((q[0], q[1] + 0.1), 1.4, cap=CAPS[k], g="micologo", glow=False)
    # Patrulha Perdida: o que o enxame deixou do acampamento (casulos entre as barracas, estandarte caído)
    af.cocoons(dn, (LOST[0] + 1.5, LOST[1] - 2.0), 5, 3.4, 1.0)
    dn.box("patrulha", dn.m("pano_caido", act4_dress.AURORA), (LOST[0] - 3.0, LOST[1] + 2.4), (2.4, 0.06, 1.1), 30.0, 0.02)

    # ---------- Bosque de Talos e cogumelos soltos (peças altas; longe das estradas) ----------
    grnd = random.Random(671)
    stalks = []
    for _ in range(400):
        if len(stalks) >= 15:
            break
        a, rr = grnd.uniform(0, math.tau), GROVE_R * math.sqrt(grnd.random())
        q = (GROVE[0] + math.cos(a) * rr, GROVE[1] + math.sin(a) * rr)
        if z.free(q[0], q[1], 8.0) and all(math.hypot(q[0] - s[0], q[1] - s[1]) > 6.5 for s in stalks):
            stalks.append(q)
    for k, q in enumerate(stalks):
        af.fungus_tree(z, dn, q, 8.0 + (k * 7) % 5, CAPS[k % 4], k=k)
    z.patch("bosque", GROVE, GROVE_R + 3.0, (0.54, 0.55, 0.42), grass=True, y=af.Y_PATCH)
    z.block(GROVE, GROVE_R + 2.0)
    print("bosque: %d cogumelos-arvore" % len(stalks))

    # ---------- relevo ----------
    for i, (c, r, lv) in enumerate([((-92.0, -56.0), 7.0, 2), ((86.0, -72.0), 6.5, 2), ((96.0, 62.0), 6.0, 1), ((-88.0, 66.0), 7.0, 2),
                                     ((-22.0, 104.0), 6.0, 1), ((30.0, -100.0), 6.0, 1)]):
        z.hill("morro_%d" % i, c, r, lv, rock="cliff_rock", top="hill_grass", step=1.7)
    for i, (c, r) in enumerate([((24.0, 20.0), 3.6), ((-24.0, 24.0), 3.4), ((26.0, -18.0), 3.2)]):
        z.terrace("afloramento_%d" % i, c, r, 1, top="cliff_grass")

    # ---------- nós da colmeia e monstros (ninhada II até S3, III depois) ----------
    af.nodes(z, NODES, {"unless": MOTHER_Q})
    G = [("b2", {"unless": SPORES_Q}), ("b3", {"if": SPORES_Q})]
    M = MOBS
    for x, zz in ((30.0, 30.0), (-30.0, 40.0), (-62.0, -40.0), (38.0, -56.0), (-10.0, -70.0)):       # Roedores: cardumes
        af.brood(z, M["gnawer"], x, zz, 7.0, 2, 24.0, G)
    for x, zz in ((44.0, 30.0), (-46.0, -32.0), (27.0, 87.0), (-64.0, 56.0)):                         # Saltadores
        af.brood(z, M["leaper"], x, zz, 7.0, 2, 26.0, G)
    for x, zz in ((-58.0, 12.0), (24.0, -52.0), (62.0, -18.0), (-20.0, 58.0), (40.0, 76.0)):          # Esporeiros (à distância)
        af.brood(z, M["sporecaster"], x, zz, 7.0, 2, 26.0, G)
    for x, zz in ((-44.0, 44.0), (72.0, 34.0), (-74.0, -34.0), (10.0, -44.0)):                        # Couraças
        af.brood(z, M["carapace"], x, zz, 6.0, 1, 40.0, G)
    for i in (0, 3, 6, 9, 12):                                                                        # Bocas-de-Raiz: na biomassa de um nó
        x, zz, _r = NODES[i]
        k = (9.0 if i < 6 else -9.0) / math.hypot(x, zz)       # anel de dentro: para fora (40+ m do Posto); anel de fora: para dentro
        px, pz = round(x + x * k, 1), round(zz + zz * k, 1)
        z.spawner(M["maw"] + "_b2", px, pz, 4.0, 1, 45.0, when={"unless": [SPORES_Q, MOTHER_Q]})
        z.spawner(M["maw"] + "_b3", px, pz, 4.0, 1, 45.0, when={"if": SPORES_Q, "unless": MOTHER_Q})
    for x, zz in ((-66.0, 30.0), (34.0, -44.0)):               # Sinapses (II)
        z.spawner(M["synapse"], x, zz, 5.0, 1, 150.0)
    for x, zz in ((64.0, 50.0), (-50.0, -62.0)):               # Sinapses-Elo (53)
        z.spawner(M["link"], x, zz, 5.0, 1, 170.0)
    for x, zz in ((-30.0, 62.0), (70.0, -34.0)):               # Grandes Sinapses (III, S3+)
        z.spawner(M["grand"], x, zz, 5.0, 1, 190.0, when={"if": SPORES_Q})
    z.data["boss_hint"] = [{"id": BOSS_ID, "name": "A Avó-Casulo", "level": 53, "pos": list(NEST), "arena_r": NEST_R, "mother_node": True,
                            "note": "chefe de campo 2 (trio); nó-mãe (D11); Eclosão: 4-6 ovos em volta"}]
    z.data["world_boss_hint"] = [{"id": WORLD_BOSS_ID, "name": "O Coro Faminto", "level": 55, "pos": list(CRATER), "radius": 2.0, "arena_r": CRATER_R,
                                  "lobes": [list(q) for q in lobes], "mother_node": True, "respawn": "Balance.WORLD_BOSS_RESPAWN_S",
                                  "note": "Chefe de Mundo (D15): sinapse-mãe + nó-mãe; 3 Lobos-Sinapse parados em `lobes`"}]
    for name, quests in (("S1", ()), ("S2", (HARVEST_Q,)), ("S3", (HARVEST_Q, SPORES_Q)), ("S4", (HARVEST_Q, SPORES_Q, MOTHER_Q))):
        print("vivos %s: %d (x%.1f) / %d (x1,6)" % (name, af.live_count(z, quests), af.SWARM_MULT, af.live_count(z, quests, 1.6)))

    # ---------- borda e vegetação (galhos secos de coral, pedras, tocos) ----------
    af.ring(z, "dead_tree", cols=DEAD, boulder=(0.62, 0.64, 0.54))
    obs = z.data["obstacles"]
    z.scatter("dead_tree", [((-60.0, -80.0), 16, 6), ((80.0, -60.0), 14, 5), ((92.0, 40.0), 12, 4), ((-80.0, 70.0), 14, 5), ((20.0, 100.0), 14, 4),
                            ((-98.0, -20.0), 10, 3), ((0.0, 0.0), 100, 16)], 0, (1.8, 4.6, 1.8), DEAD, margin=5.0, spacing=6.0, hub_r=42.0)
    z.rim_belt(64, (1.8, 4.8, 1.8), DEAD, kind="dead_tree")
    nrnd = random.Random(673)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5, HUB_R + 7.0)
    nature.scatter(z.ob, free, nrnd, "bush", [((0, 0), 104, 50)], (1.5, 0.85, 1.5), [(0.56, 0.56, 0.36), (0.64, 0.56, 0.36), (0.5, 0.54, 0.38)],
                   solid=False, margin=2.6, spacing=3.4, avoid=obs)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 104, 26)], (1.4, 1.0, 1.2), [(0.66, 0.68, 0.58), (0.56, 0.58, 0.5)],
                   margin=3.8, spacing=4.0, scale=(0.7, 1.5), avoid=obs)
    nature.scatter(z.ob, free, nrnd, "stump", [((0, 0), 100, 18)], (1.1, 0.8, 1.1), [(0.6, 0.6, 0.48), (0.5, 0.48, 0.38)], margin=3.2, spacing=3.6, avoid=obs)
    nature.clear_banks(obs, [], [(POND, POND_R)], 0.0)
    nature.shore(z.ob, nrnd, [], [(POND, POND_R)], list(z.road_polys.values()), 0.0, colors=[(0.56, 0.58, 0.4), (0.64, 0.58, 0.4)], keep=0.6)

    # ---------- acabamento (sorteio próprio: a sim não muda) ----------
    dn.road_edges((0.64, 0.62, 0.5), extra=1.5, wvar=0.45)
    dn.roadside(dn.m("seixo", (0.66, 0.66, 0.6)), dn.m("capim_beira", (0.6, 0.58, 0.4)), every=8.0, tuft_h=0.55)
    af.node_ground(dn, NODES, GROUND)
    rnd = random.Random(677)
    k = 0
    for q in dn.spots([((0, 0), 100, 34)], r=1.6, spacing=12.0, blocked=True, road=2.2):      # cogumelos médios, casulos, costelas soltas
        if any(math.hypot(q[0] - s["pos"][0], q[1] - s["pos"][1]) < s["radius"] * 0.6 for s in z.data["spawners"]):
            continue
        u = rnd.random()
        if u < 0.35 and dn.ok(q[0], q[1], 2.0, tall=True):
            af.fungus_tree(z, dn, q, rnd.uniform(4.2, 6.0), CAPS[k % 4], k=k)
            dn.reserve(q[0], q[1], 2.0)
        elif u < 0.65:
            af.cocoons(dn, q, 3, 1.3, 0.9)
        elif u < 0.85:
            for j in range(3):
                af.rib(dn, (q[0] + j * 1.1 - 1.1, q[1] + 0.3 * j), 20.0 + 15.0 * j + 90.0 * (k % 4), 1.8 + 0.3 * j, 1.4, r0=0.16)
        else:
            dn.outcrop(q, 2.0, 3, color=(0.6, 0.62, 0.52))
            dn.solid(q[0], q[1], 2.6, 2.6, 1.4)
        k += 1
    for q in dn.spots([((0, 0), 100, 60)], r=0.5, spacing=6.0, blocked=True, road=0.8):       # cogumelinhos foscos (sem brilho)
        dn.mushroom(q, rnd.uniform(0.9, 1.6), cap=CAPS[rnd.randrange(4)], glow=False)
        dn.mushroom((q[0] + 0.5, q[1] + 0.3), rnd.uniform(0.6, 1.0), cap=CAPS[rnd.randrange(4)], glow=False)
    for i, (name, frac) in enumerate((("norte", 0.3), ("oeste", 0.6), ("sul", 0.55), ("leste", 0.5), ("laco_se", 0.5), ("laco_no", 0.3))):
        poly = z.road_polys[name]
        j = int(len(poly) * frac)
        t = (poly[j + 1] - poly[j - 1]).normalized()
        q = poly[j] + Vector((-t.y, t.x)) * 3.6
        if dn.ok(q.x, q.y, 0.5, road=0.4):
            dn.signpost((q.x, q.y), along(t.x, t.y)) if i % 2 == 0 else dn.torch((q.x, q.y), 2.4)

    # ---------- dados para a integração (WP5) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data.setdefault("future_portals", [])
    z.data["future_portals"] += [
        {"id": "to_dg_digest", "pos": r2(reef_portal), "arrive": r2(reef_front), "target_map": "dg_digest", "label": "Câmaras de Digestão (Lv 53-54)",
         "level": 53, "if": HARVEST_Q},
        {"id": "to_hive_core", "pos": r2(mouth_portal), "arrive": r2(mouth_front), "target_map": "hive_core", "label": "O Ninho (Lv 54-55)",
         "level": 54, "if": SPORES_Q},
    ]
    z.data["stage_tags"] = [{"tag": "s2_cristal", "if": HARVEST_Q}, {"tag": "s0_boca", "unless": SPORES_Q}, {"tag": "s3_boca", "if": SPORES_Q},
                            {"tag": "s0_esporos", "unless": SPORES_Q}]
    z.data["crystal_hint"] = {"pos": r2(crystal), "if": HARVEST_Q}
    z.data["fx_hint"] = [{"kind": "spore_cloud", "pos": list(PILLAR), "height": round(pillar_top, 1), "unless": SPORES_Q,
                          "note": "nuvem de esporos do Pilar (só partícula, cor fosca); para em S3"}]
    z.data["poi"] = {"posto": [0.0, 5.0], "boca": r2(mouth_front), "recife": r2(reef_front), "cratera": [CRATER[0] - 4.0, CRATER[1] + 2.0],
                     "ninho": [NEST[0], NEST[1] - 3.0], "bosque": [GROVE[0] + 16.0, GROVE[1] + 8.0], "pilar": [PILLAR[0] + 2.0, PILLAR[1] + 12.0],
                     "micologo": [MYCO[0] + 4.0, MYCO[1] + 6.0], "batedor": [SCOUT[0] + 3.0, SCOUT[1] + 6.0], "pedra": [NAMES[0] + 3.0, NAMES[1] - 10.0],
                     "patrulha": [LOST[0] - 6.0, LOST[1] - 5.0], "chegada": list(arrive)}
    z.data["landmark"] = {"id": "pilar_esporo", "pos": list(PILLAR), "height": 20.0}
    z.data["monster_ids"] = dict(MOBS, boss=BOSS_ID, world_boss=WORLD_BOSS_ID, camp="gnawer_b2",
                                 broods="<família>_b2 (unless hx4_spores) / <família>_b3 (if hx4_spores)")
    safe = [arrive, crystal, reef_front, mouth_front] + [v[:2] for v in z.data["npcs"].values()]
    cov, valley, mask, cells = af.creep_cover(z, NODES, safe)
    print("BIOMASSA S0-S3: %d casas = %.1f%% do vale (%d casas; mascara %d)" % (cov, 100.0 * cov / valley, valley, mask))
    z.data["creep_hint"] = {"plane_y_mm": 6.6, "target_pct": 50, "s0_pct": round(100.0 * cov / valley, 1),
                            "nodes": [[x, zz, r, MOTHER_Q] for x, zz, r in NODES],
                            "note": "nodes = [x, z, raio da biomassa (creep_node.radius), quest do `unless`]; % = casas de 4 m cobertas / casas dentro da borda, com a mascara do GDD 7.1.2"}
    z.data["gather_hint"] = [
        {"item": "Glândula de Sinapse (rara) / Quitina Viva", "shape": "shell", "pos": [CRATER[0] - 30.0, CRATER[1] + 22.0], "radius": 7.0, "count": 3},
        {"item": "Quitina Viva", "shape": "shell", "pos": [NEST[0] - 22.0, NEST[1] - 12.0], "radius": 7.0, "count": 3},
        {"item": "cogumelo de amostra (missão do Micólogo)", "shape": "mushroom", "pos": [GROVE[0] + 24.0, GROVE[1] - 6.0], "radius": 8.0, "count": 5},
        {"item": "plaqueta de soldado (missão da Pedra dos Nomes)", "shape": "relic", "pos": [LOST[0] - 10.0, LOST[1] - 8.0], "radius": 6.0, "count": 3},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "musgo-osso; agua_turva = lagoa fosca (water_tint); cristal do Posto so em S2"}
    z.data["hangouts"] += [[mf[0] + 3.0, mf[1] + 4.0], [j_e[0] - 4.0, j_e[1] + 3.0], [j_s[0] - 3.0, j_s[1] - 4.0], [j_w[0] + 4.0, j_w[1] + 4.0]]

    act4_ready.promote(z.data)
    for d in (dn, d_s2, d_shut, d_open, d_cloud):
        d.flush()
    cams = dict(z.data["poi"], boca=[mouth_front[0] - 3.0, mouth_front[1] - 5.0], pilar=[PILLAR[0] + 3.0, PILLAR[1] + 3.0])      # alvo da CAM_poi (só foto)
    poi = cams.get(os.environ.get("SPORE_POI", "cratera"), cams["cratera"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(NEST)})
    af.creep_preview(z, cells)
    af.stage_hide(z, "SPORE_STAGE", {"s0": ("s2_cristal", "s3_boca"), "s2": ("s3_boca",), "s3": ("s0_boca", "s0_esporos")})
    return data
