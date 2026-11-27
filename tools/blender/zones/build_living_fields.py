"""Os Campos Vivos (field_living, Ato IV "O Enxame Vivo", Lv 50-52): a lavoura de Verdália a leste do Forte Semeadura,
comida pelo enxame. GDD design/gdd/ato4-enxame-50-55.md (§2.2, §2.3, §3, §4.1, §7.1.2, §7.4).
Chegada a OESTE (o Forte sai pela garganta leste, rumo 90; a chegada fica no rumo oposto, 270).

  * CENTRO    Granja do Velho Tomé (hub pequeno, SEM cristal): terreiro cercado de 15 m, casa, paiol, poço, quatro porteiras.
  * OESTE     Trigal Carnívoro: fileiras de trigo alto que se inclinam para quem passa, entre a estrada da chegada e o laço
              sudoeste.
  * NORTE     Celeiro Inchado: o celeirão estourado de casulos, entrada de dg_brood (Túneis da Ninhada; passagem futura).
  * CENTRO-N  Poço de Raiz (nordeste do terreiro): arena de 14 m da Debulhadora (chefe de campo 1, nó-mãe).
  * LESTE     Capela da Colheita (santuário tomado).
  * SUL       Posto dos Ceifeiros (acampamento da milícia) e o açude a sudoeste.
  * MARCO     o Espantalho Gigante (13 m com o morro) coberto de casulos, num morro a sudeste, fora das estradas.
  Lugares (`_check_places`): Apiário da Viúva Alda e Casebre do Vigia do Trigal (cabanas), Posto dos Ceifeiros
  (acampamento), Capela da Colheita (santuário), Celeiro Inchado (masmorra). A Granja é o hub (centro): o check pede lugar
  a mais de 40 m do centro e 2+ cabanas, por isso as duas cabanas de fora (mesma solução da Avenida do Cortejo).

Leitura de cima: retalhos de lavoura em faixas retas (palha, verde-pálido, terra) numa grade inclinada; estradas de terra
clara em laço; cerca quebrada; o terreiro claro da Granja no meio. As manchas oliva da biomassa são do jogo (creep_view,
plano a 6,6 mm): na foto do loop de layout aparecem como prévia (act4_fields.creep_preview, não exportada).

Pilha de planos (mm): ver act4_fields (manchas 0,8-2,4 · retalhos 3,2/4,0 · POI/arena 5,2/5,6 · lugares 6,0 · BIOMASSA
6,6 · acostamento 9,8 · trilha 10,8 · estrada 12 · largos 14). A estrada (12) fica acima da biomassa: nota para o WP-C.

Estágios (data["stage_tags"]; lote com tag nunca colide, o JSON não muda):
  s0_lavoura (até hx4_epilogue) / s4_trigo (hx4_epilogue): leiras roídas / trigo verde ("A Colheita Volta")
  s2_colheita (hx4_harvest): medas, sacas e a carroça carregada (os camponeses voltam a colher)
Nós da colmeia: 12 (data["creep_hint"]); 6 com `unless hx4_harvest` (os de perto da Granja) e 6 com `unless hx4_mother`.
Ninhadas: cada ponto tem um spawner `<família>_b1` (`unless hx4_wall`) e um `<família>_b2` (`if hx4_wall`).

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_living_fields <pasta_png> --export
    (LIVING_POI=<granja|trigal|celeiro|poco|capela|posto|espantalho|chegada|apiario|vigia>; LIVING_STAGE=<s0|s2|s4> esconde,
     só na foto, os lotes dos outros estágios; FIELD_PV_CREEP=0 tira a prévia da biomassa; ZONE_PV_SPAWN=0 os discos)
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
import town_dress
import zone_lib
from act4_dress import H, facing, loc, tang
from act4_fields import EPILOGUE_Q, HARVEST_Q, MOTHER_Q, WALL_Q
from dress import Dress
from zone_lib import Zone, along, mat

ZONE = "field_living"
SEMEADURA_ARRIVE = (91.3, 0.0)           # chegada em city_semeadura (future_portals to_field_living "arrive")
ARRIVE_DEG = 180.0                       # graus do jogo (x = cos, z = sin): oeste
HUB_R = 15.0
HUB_GATES = [180.0, 0.0, 90.0, -90.0]
TRIGAL, TRIGAL_R = (-45.0, 31.0), 17.0
BARN = (-6.0, -86.0)                     # Celeiro Inchado (a boca olha para o sul)
WELL, WELL_R = (36.0, -48.0), 14.0       # Poço de Raiz: arena da Debulhadora
CHAPEL = (84.0, 6.0)
POST = (14.0, 82.0)                      # Posto dos Ceifeiros
POND, POND_R = (-27.0, 80.0), 8.0        # o açude
SCARECROW, SCARECROW_R = (76.0, 54.0), 9.0
APIARY = (-50.0, -56.0)
WATCH = (-86.0, 34.0)
BOSS_ID = "boss_thresher"                # id de trabalho: A Debulhadora (Velha Ceifa), chefe de campo 1 (nó-mãe)
MOBS = {"gnawer": "gnawer", "leaper": "leaper", "carapace": "carapace", "farmer": "taken_farmer_b1", "ox": "taken_ox_b2",
        "maw": "root_maw", "synapse": "synapse_b2", "node": af.NODE_ID}
# nós: (x, z, raio da biomassa). A = perto da Granja e das estradas, somem na Colheita (S2); B = ficam até o Silêncio (S4)
NODES_A = [(-31.0, -34.0, 18.0), (44.0, 25.0, 18.0), (-20.0, 46.0, 16.0), (41.0, -14.0, 15.0), (-60.0, -24.0, 18.0), (26.0, 46.0, 15.0)]
NODES_B = [(60.0, -72.0, 21.0), (26.0, -84.0, 18.0), (86.0, -32.0, 19.0), (90.0, 30.0, 18.0), (50.0, 82.0, 20.0), (-56.0, 80.0, 20.0)]

GROUND = (0.68, 0.66, 0.44)              # palha-verde pálida (sugestão de MapDef.ground_color)
YARD = (0.76, 0.7, 0.54)
LOT_TONES = [(0.77, 0.7, 0.46), (0.6, 0.65, 0.42), (0.62, 0.54, 0.4), (0.72, 0.64, 0.44), (0.66, 0.7, 0.46)]
PLANK, THATCH = (0.56, 0.42, 0.3), (0.74, 0.64, 0.42)
STONE, STONE_D = (0.72, 0.7, 0.64), (0.56, 0.54, 0.5)
MILITIA = (0.8, 0.68, 0.34)              # pano dos Ceifeiros (trigo)
TREES = [(0.44, 0.56, 0.32), (0.52, 0.6, 0.34), (0.6, 0.62, 0.36)]

PLACES = [
    {"type": "cabin", "id": "apiario", "pos": APIARY, "face": 20.0, "npc": "beekeeper_alda", "roof": (0.62, 0.5, 0.3), "wall": (0.8, 0.74, 0.6)},
    {"type": "cabin", "id": "vigia_trigal", "pos": WATCH, "face": 20.0, "npc": "trigal_watchman", "roof": (0.5, 0.4, 0.32), "wall": (0.72, 0.64, 0.5)},
    {"type": "shrine", "id": "capela_colheita", "pos": CHAPEL, "npc": "harvest_chapel", "ground": (0.7, 0.68, 0.6)},
]


def fc(a, c=(0.0, 0.0)):
    return facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))


def farmstead(z, d, d_s2):
    """Hub: a Granja do Velho Tomé. Terreiro de terra batida cercado (quatro porteiras), casa de telha, paiol de palha,
    poço no meio, horta, galinheiro. Sem cristal (GDD §2.2)."""
    z.patch("granja", (0.0, 0.0), HUB_R + 2.0, YARD, y=af.Y_PLACE)
    n = 30
    for i in range(n):
        a0, a1 = 360.0 * i / n, 360.0 * (i + 1) / n
        am = (a0 + a1) * 0.5
        if any(abs((am - g + 180.0) % 360.0 - 180.0) < 13.0 for g in HUB_GATES):
            continue
        p0, p1, pm = H(HUB_R, a0), H(HUB_R, a1), H(HUB_R, am)
        d.fence_run(p0, p1, h=1.15, color=(0.56, 0.44, 0.3), gap=1.6)
        z.ob("fence", pm[0], pm[1], (3.2, 1.0, 0.4), tang(am), visible=False)
    for g in HUB_GATES:                                       # mourões das porteiras, com lanterna
        for s in (-1, 1):
            q = H(HUB_R, g + s * 12.0)
            d.cyl("cerca", d.m("mourao", (0.44, 0.34, 0.24)), q, 0.2, 0.17, 2.3, 0.0, 6)
            d.box("cerca", d.m("glow_lanterna", (1.0, 0.82, 0.5)), q, (0.3, 0.3, 0.3), 45.0, 2.3)
            z.ob("pillar", q[0], q[1], (0.6, 2.3, 0.6), visible=False)
    z.data["town"] = {"center": [0.0, 0.0], "radius": HUB_R, "gates": [list(H(HUB_R, g)) for g in HUB_GATES]}
    act4_dress.house(z, d, H(9.4, -135.0), fc(-135.0), 6.4, 4.6, 2.6, wall=(0.84, 0.78, 0.64), roof=(0.62, 0.36, 0.28), name="granja")
    pc = H(9.6, -45.0)
    town_dress.gable(d, "granja", d.m("paiol_tabua", PLANK), d.m("paiol_palha", THATCH), pc, 6.2, 4.6, 3.0, 4.8, fc(-45.0), over=0.45, door=(0.36, 0.27, 0.2))
    z.ob("house", pc[0], pc[1], (6.2, 4.8, 4.6), fc(-45.0), visible=False, color=PLANK, roof=THATCH)
    z.ob("well", 0.0, 0.0, (1.8, 1.4, 1.8))
    d.cyl("granja", d.m("patch_tom_poco", act2_dress.floor_tone_colors(YARD, 0.1)[1]), (0.0, 0.0), 3.4, 3.4, 0.0, 0.0145, 14)
    coop = H(10.2, 132.0)                                     # galinheiro e horta (sudoeste)
    d.box("granja", d.m("paiol_tabua", PLANK), coop, (2.6, 1.3, 1.8), fc(132.0), 0.3)
    d.box("granja", d.m("paiol_palha", THATCH), coop, (3.0, 0.14, 2.2), fc(132.0), 1.6, tilt=(10, 0))
    d.solid(coop[0], coop[1], 2.6, 1.8, 1.6, fc(132.0))
    green = d.m("horta", (0.46, 0.6, 0.34))
    for k in range(3):
        q = H(9.2 + 1.4 * k, 52.0 - 4.0 * k)
        d.box("granja", d.m("patch_horta_terra", (0.56, 0.46, 0.34)), q, (4.0, 0.0, 0.9), tang(52.0), 0.0146)
        for j in range(5):
            d.tuft("horta3d", green, loc(q, tang(52.0), -1.6 + 0.8 * j, 0.0), 0.2, 0.42, 4)
    d.woodpile(H(12.6, -158.0), tang(-158.0), 3, 2.2)
    d.cart(H(7.6, 20.0), 70.0, g="granja", color=(0.52, 0.4, 0.28))
    d.solid(*H(7.6, 20.0), 2.6, 1.8, 1.6, 70.0)
    d.hay(H(12.2, -64.0), 0.8, "granja")
    for k, a in enumerate((-72.0, -20.0)):
        d.sack(H(12.0, a), 0.9, "granja")
    # S2 (a Colheita): medas, sacas e a carroça carregada no terreiro (sem colisor: peça de estágio)
    for k, a in enumerate((70.0, 110.0, 155.0, 200.0)):
        d_s2.hay(H(11.6 + (k % 2), a), 0.85, "colheita")
        d_s2.sack(H(9.6, a + 9.0), 0.9, "colheita", color=(0.84, 0.76, 0.52))
    d_s2.cart(H(6.4, -110.0), -30.0, g="colheita", color=(0.52, 0.4, 0.28), load=(0.86, 0.74, 0.4))
    z.npc("old_tome", *H(5.2, -142.0), fc(-142.0) + 180.0)              # o Velho Tomé, na porta de casa (missões dos Campos)
    z.npc("granja_hand", *H(6.0, -40.0), fc(-40.0) + 180.0)             # a peoa do paiol (mantimentos: mercador simples)
    z.npc("granja_healer", *H(7.4, 100.0), fc(100.0) + 180.0)           # a benzedeira (poções)
    z.data["hangouts"] = [list(H(r, a)) for r, a in ((3.8, 60.0), (4.0, 170.0), (3.8, -70.0), (7.0, 80.0), (8.0, -90.0), (11.0, 176.0),
                                                      (11.5, 4.0), (10.5, 96.0), (6.0, 140.0), (11.0, -100.0))]
    z.cam_game = (0.0, 0.0)
    z.block((0.0, 0.0), HUB_R + 5.0)


def swollen_barn(z, d, c, face=(0.0, 1.0)):
    """Celeiro Inchado: o celeirão comunal estourado por dentro. Tábuas abertas, casulos saindo do telhado e das paredes,
    raízes no pé; as portas arrancadas dão para o escuro (dg_brood). Devolve (portal, frente)."""
    rot = facing(*face)
    wm, rm = d.m("celeirao_tabua", PLANK), d.m("celeirao_palha", (0.68, 0.6, 0.42))
    d.tall(c)
    town_dress.gable(d, "celeirao", wm, rm, c, 13.0, 9.0, 4.2, 7.2, rot, over=0.6)
    for k, (x, yb, up, s) in enumerate(((-4.2, 1.6, 5.6, 1.9), (0.6, -1.8, 6.2, 2.3), (4.4, 1.2, 5.4, 1.7), (2.2, 2.6, 4.8, 1.3), (-2.0, -2.6, 5.0, 1.5))):
        q = loc(c, rot, x, yb)                                # casulos estourando o telhado
        d.rock("celeirao", d.m("casulo", af.COCOON), q, s, up - s * 0.4, 0.9)
        d.rock("celeirao", d.m("bolsa_ambar", af.SAC), loc(c, rot, x + 0.5, yb + 0.3), s * 0.3, up + s * 0.55, 0.9)
    for k, x in enumerate((-5.6, -3.4, 3.6, 5.8)):            # tábuas arrancadas
        d.box("celeirao", wm, loc(c, rot, x, 4.9), (0.5, 3.6, 0.1), rot, 0.4, tilt=(-18.0 + 9.0 * k, (k % 2) * 14.0 - 7.0))
    d.tall()
    d.box("celeirao", d.m("dungeon_boca", (0.04, 0.04, 0.03)), loc(c, rot, 0.0, 4.45), (4.0, 3.6, 0.5), rot, 0.0)
    d.box("celeirao", d.m("glow_dg_brood", (0.8, 0.86, 0.56)), loc(c, rot, 0.0, 4.72), (3.0, 2.9, 0.1), rot, 0.06)
    for s in (-1, 1):
        d.box("celeirao", wm, loc(c, rot, s * 3.3, 5.6), (0.16, 3.4, 2.2), rot + s * 28.0, 0.0)          # as folhas da porta, abertas
        af.rib(d, loc(c, rot, s * 3.0, 5.0), rot + (180.0 if s > 0 else 0.0), 4.2, 2.6)
        af.cocoons(d, loc(c, rot, s * 8.4, 2.5), 4, 1.6, 1.2)
        z.ob("lamp", *loc(c, rot, s * 4.4, 9.5), (0.4, 2.8, 0.4))
    af.roots(d, c, 8, 10.5, 0.34, start=10.0, arch=0.4, r_in=6.6)
    z.ob("house", c[0], c[1], (13.0, 7.2, 9.0), rot, visible=False, color=PLANK, roof=(0.68, 0.6, 0.42))
    z.block(c, 11.0)
    return loc(c, rot, 0.0, 7.4), loc(c, rot, 0.0, 12.0)


def root_well(z, d, c, r):
    """Poço de Raiz: a arena da Debulhadora. Clareira de terra revolvida (anéis em tons do chão), o velho poço de pedra na
    beira norte arrebentado por raízes que correm rentes ao chão para dentro da arena. Nada sólido dentro do raio."""
    soil = (0.58, 0.52, 0.38)
    af.arena(z, d, "poco_raiz", c, r, soil)
    w = (c[0] - 2.0, c[1] - r - 1.0)
    st, std = d.m("poco_pedra", STONE), d.m("poco_pedra_esc", STONE_D)
    d.cyl("poco", std, w, 2.7, 2.5, 0.5, 0.0, 10)
    d.cyl("poco", st, w, 2.4, 2.3, 0.9, 0.5, 10, cap=False)
    d.cyl("poco", d.m("poco_fundo", (0.12, 0.11, 0.09)), w, 2.0, 2.0, 0.05, 0.9, 10)
    m = d.m("raiz_52", (0.52, 0.44, 0.32))
    for k in range(8):                                        # raízes rentes ao chão, sinuosas (deitadas: não leem como patas)
        a0 = 28.0 + 41.0 * k
        into = 55.0 < a0 % 360.0 < 125.0                      # as que apontam para o sul entram na arena
        L = r * 0.95 if into else 4.5 + (k % 3)
        pts = []
        for j in range(6):
            t = j / 5.0
            q = H(1.9 + L * t, a0 + 16.0 * math.sin(t * 5.0 + k * 1.7), w)
            pts.append((q[0], 0.34 * (1.0 - t) ** 2 + 0.02, q[1]))
        d.tube("raiz", m, pts, 0.46 if into else 0.36, 0.07, 6)
    z.ob("pillar", w[0], w[1], (5.2, 1.4, 5.2), visible=False)
    for k in range(7):                                        # casulos e mós na beira (fora do raio)
        a = 25.0 + 44.0 * k
        if 240.0 < a % 360.0 < 300.0:
            continue
        q = H(r + 2.2, a, c)
        if all((Vector(q) - p).length > 3.4 for poly in z.road_polys.values() for p in poly):
            af.cocoon(d, q, 1.0 + 0.2 * (k % 3), sac=k % 2 == 0)
            d.solid(q[0], q[1], 1.3, 1.3, 1.6)


def giant_scarecrow(z, d, c, r):
    """MARCO: o Espantalho Gigante sobre o morro. Mastro de 9 m, travessa, saco de estopa remendado, cabeça de palha com
    chapéu de abas, e os casulos do enxame pendurados nos braços (bolsas âmbar). Peça alta."""
    y0 = z.hill("espantalho", c, r, 2, rock="cliff_rock", top="hill_grass", step=1.8)
    wood = d.m("esp_pau", (0.44, 0.34, 0.24))
    cloth, patch = d.m("esp_estopa", (0.72, 0.62, 0.42)), d.m("esp_remendo", (0.52, 0.44, 0.5))
    straw = d.m("feno", (0.86, 0.74, 0.4))
    rot = facing(-0.3, 1.0)                                   # olha para o sul-sudoeste (para a câmera e para a Granja)
    d.tall(c)
    d.cyl("espantalho", wood, c, 0.42, 0.3, 9.4, y0, 6)
    d.box("espantalho", wood, c, (9.0, 0.34, 0.34), rot, y0 + 6.4, tilt=(0, 5))
    d.cyl("espantalho", cloth, c, 1.7, 1.2, 3.4, y0 + 3.4, 7, rot, jitter=0.08)                # o corpo de estopa
    d.box("espantalho", patch, loc(c, rot, 0.5, 1.45), (1.0, 1.1, 0.12), rot, y0 + 4.2)
    d.cyl("espantalho", straw, c, 1.9, 1.5, 0.7, y0 + 2.8, 9, rot, jitter=0.15)                # palha saindo por baixo
    for s in (-1, 1):                                         # mangas e mãos de palha
        d.box("espantalho", cloth, loc(c, rot, s * 2.6, 0.0), (3.2, 0.9, 0.8), rot, y0 + 6.0, tilt=(0, 5))
        d.cyl("espantalho", straw, loc(c, rot, s * 4.5, 0.0), 0.3, 0.75, 1.0, y0 + 5.9 - s * 0.38, 6, rot, tilt=(0, s * 80.0))
    d.rock("espantalho", cloth, c, 1.25, y0 + 7.3, 0.95, sub=1)                                # a cabeça
    d.cyl("espantalho", d.m("esp_chapeu", (0.36, 0.28, 0.22)), c, 2.3, 2.1, 0.16, y0 + 9.0, 10, rot, tilt=(8, 0))
    d.cyl("espantalho", d.m("esp_chapeu", (0.36, 0.28, 0.22)), c, 1.15, 0.5, 1.5, y0 + 9.1, 8, rot, tilt=(8, 0))
    for k, (x, drop, s) in enumerate(((-4.0, 2.6, 1.3), (-2.4, 1.6, 0.9), (2.8, 2.2, 1.1), (4.2, 3.0, 1.4), (1.2, 4.4, 0.9))):
        q = loc(c, rot, x, 0.5 if k % 2 else -0.4)            # casulos pendurados na travessa
        d.tube("espantalho", d.m("raiz_38", af.ROOT), [(q[0], y0 + 6.4, q[1]), (q[0], y0 + 6.4 - drop, q[1])], 0.07, 0.05, 4)
        d.rock("espantalho", d.m("casulo", af.COCOON), q, 0.62 * s, y0 + 6.2 - drop - 1.1 * s, 1.5)
        d.rock("espantalho", d.m("glow_bolsa_ambar", af.SAC_GLOW), q, 0.2 * s, y0 + 5.2 - drop - 1.3 * s, 1.0)
    d.tall()
    af.cocoons(d, H(r + 1.6, 100.0, c), 4, 1.4, 1.1)
    af.cocoons(d, H(r + 1.8, 200.0, c), 3, 1.2, 1.0)
    z.ob("pillar", c[0], c[1], (1.4, y0 + 9.4, 1.4), visible=False)
    z.block(c, r + 9.0)                                       # nada alto em volta: o marco lê de longe e de perto


def reaper_post(z, d, c, face):
    """Posto dos Ceifeiros (acampamento da milícia): três barracas cor de trigo em ferradura aberta para `face` (a estrada),
    fogo de cozinha, cavalete de foices, cavalos de frisa por fora e a flâmula. Devolve os pontos dos NPCs."""
    z.patch("posto_ceifeiros", c, 11.5, (0.7, 0.64, 0.5), y=af.Y_PLACE)
    base = math.degrees(math.atan2(face[1], face[0]))
    for k, a in enumerate((base + 100.0, base + 180.0, base + 260.0)):
        q = H(7.4, a, c)
        d.tent_aurora(q, facing(-math.cos(math.radians(a)), -math.sin(math.radians(a))), 1.0, color=(0.82, 0.76, 0.58), trim=(0.6, 0.46, 0.28), gold=MILITIA)
        d.solid(q[0], q[1], 3.2, 3.2, 3.0)
    d.cookfire(c, 1.0, 30.0)
    d.solid(c[0], c[1], 1.8, 1.8, 1.0)
    rack = H(6.0, base + 52.0, c)
    d.weapon_rack(rack, facing(-math.cos(math.radians(base + 52.0)), -math.sin(math.radians(base + 52.0))))
    d.solid(rack[0], rack[1], 2.0, 0.8, 1.6, tang(base + 52.0))
    for k, a in enumerate((base + 130.0, base + 180.0, base + 230.0, base + 300.0)):
        q = H(12.6, a, c)
        d.spikes(q, tang(a), 3.4)
        d.solid(q[0], q[1], 3.4, 1.0, 1.2, tang(a))
    d.flag(H(9.6, base - 40.0, c), MILITIA, h=4.8, rot=-base, tatter=True, w=1.1, drop=1.7)
    d.cargo(H(8.2, base - 62.0, c), 4, 1.2)
    d.drill_post(H(9.0, base + 28.0, c), 0.0, shield=MILITIA)
    z.block(c, 14.0)
    return H(3.6, base + 30.0, c), H(4.2, base - 48.0, c)


def lots(z, ang=18.0, L=14.0, W=8.0, gap=2.6, rmin=24.0):
    """Retalhos de lavoura numa grade inclinada: só entra o talhão inteiro livre de estrada, lugar, água e encosta."""
    a = math.radians(ang)
    u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
    rot = along(u.x, u.y)
    out = []
    for j in range(-12, 13):
        for i in range(-8, 9):
            p = u * (i * (L + gap) + (0.5 * (L + gap) if j % 2 else 0.0)) + v * (j * (W + gap))
            if p.length < rmin:
                continue
            bad = [1 for sx in (-1, 0, 1) for sy in (-1, 0, 1) if not z.free(*loc((p.x, p.y), rot, sx * L * 0.5, sy * W * 0.5), 2.9)]
            if not bad:
                out.append(((round(p.x, 2), round(p.y, 2)), rot, i * 3 + j))
    return out


def fields(dn, d_sick, d_green, plots, L=14.0, W=8.0, rows=4):
    """dn: o chão do talhão (cinco tons de lavoura) e a cerca quebrada. d_sick (`s0_lavoura`): leiras roídas, palha
    caída. d_green (`s4_trigo`): as mesmas leiras em trigo verde. Mesmos pontos nos dois lotes; nenhum colide."""
    tones = [dn.m("patch_talhao_%d" % k, c) for k, c in enumerate(LOT_TONES)]
    stub, straw = d_sick.m("leira_roida", (0.52, 0.47, 0.34)), d_sick.m("leira_palha", (0.74, 0.66, 0.42))
    wheat, wheat_l = d_green.m("trigo", act4_dress.WHEAT), d_green.m("trigo_claro", act4_dress.WHEAT_L)
    for k, (p, rot, key) in enumerate(plots):
        a, b = Vector(loc(p, rot, -L * 0.5, 0.0)), Vector(loc(p, rot, L * 0.5, 0.0))
        dn.strip("talhao", tones[key % len(tones)], [a, (a + b) * 0.5, b], W, af.Y_PLOT if key % 2 else af.Y_PLOT2, 0.05)
        for j in range(rows):
            yb = (j - (rows - 1) * 0.5) * (W / rows)
            q = loc(p, rot, 0.0, yb)
            if (j + key) % 4 != 3:                            # leira roída: falha uma em quatro
                d_sick.box("campo", stub, q, (L * (0.9 if (j + key) % 3 else 0.55), 0.12, 0.4), rot, 0.0)
            d_green.box("campo", wheat if (j + key) % 2 else wheat_l, q, (L * 0.92, 0.36, 0.5), rot, 0.0)
            for t in range(4):
                e = loc(p, rot, (t - 1.5) * (L * 0.9 / 4.0) + (0.6 if j % 2 else -0.5), yb)
                if (t + j + key) % 3 == 0:
                    d_sick.tuft("campo", straw, e, 0.3, 0.5, 4)
                if (t + j) % 2 == 0:
                    d_green.tuft("campo", wheat_l if (t + j) % 4 else wheat, e, 0.36, 0.9, 5)
        if key % 3 == 0:                                      # cerca quebrada num dos lados compridos (falta um pano)
            for s0, s1 in ((-0.5, -0.12), (0.2, 0.5)):
                dn.fence_run(loc(p, rot, s0 * L, W * 0.5 + 0.9), loc(p, rot, s1 * L, W * 0.5 + 0.9), h=0.95, gap=2.4)
        elif key % 3 == 1 and k % 2 == 0:
            dn.scarecrow(loc(p, rot, L * 0.22, 0.0), rot + 20.0 * (k % 5))


def carnivorous_wheat(z, d, c, r):
    """Trigal Carnívoro: fileiras de trigo alto (0,9 m: não tapa o boneco) que se inclinam todas para o caminho mais perto,
    com falhas de passagem, tufos de 'bocas' de osso-esverdeado e casulos. Só visual."""
    lt, dk = act2_dress.floor_tone_colors((0.66, 0.6, 0.38), 0.1)
    z.patch("trigal", c, r + 2.5, (0.66, 0.6, 0.38), grass=True, y=af.Y_PATCH)
    gold, gold_d = d.m("trigal", (0.8, 0.68, 0.36)), d.m("trigal_esc", (0.66, 0.54, 0.3))
    maw = d.m("trigal_boca", af.BONE_GREEN)
    gap = 2.3
    n = int(r / gap)
    for j in range(-n, n + 1):
        zz = c[1] + j * gap
        half = math.sqrt(max(0.0, r * r - (j * gap) ** 2))
        x = c[0] - half
        k = 0
        while x < c[0] + half - 1.0:
            seg = 3.4 + ((j * 7 + k * 3) % 4) * 0.5
            wob = 0.5 * math.sin(x * 0.22 + j)
            q = (x + seg * 0.5, zz + wob)
            if (k + j * 2) % 6 != 5 and d.ok(q[0], q[1], 1.2, road=0.8):
                lean = (4.0 * math.sin(j * 0.9 + k * 0.5), 10.0 + 6.0 * math.sin(k + j))
                d.box("trigal", gold if (j + k) % 2 else gold_d, q, (seg * 0.92, 0.9, 0.55), 4.0 * math.sin(j + k * 0.7), 0.0, tilt=lean)
                if (k + j) % 3 == 0:
                    d.tuft("trigal", maw, (q[0] + 0.6, q[1] + 0.3), 0.3, 1.25, 4, lean=(0.25, 0.2), w=0.12)
            x += seg
            k += 1
    for k, a in enumerate((20.0, 140.0, 255.0)):
        q = H(r * 0.55, a, c)
        af.cocoons(d, q, 3, 1.2, 1.0, g="trigal")
    z.block(c, r)


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=61, palette={
        "road": (0.82, 0.74, 0.58), "street": (0.8, 0.74, 0.6), "water": (0.5, 0.68, 0.72),
        "cliff_rock": (0.54, 0.56, 0.38), "cliff_rock_d": (0.44, 0.47, 0.33), "cliff_grass": (0.56, 0.64, 0.4),
        "hill_grass": (0.62, 0.66, 0.42), "wood": PLANK,
    })
    z.trail_color = (0.76, 0.68, 0.52)
    dn = Dress(z, seed=411)
    d_sick = Dress(z, seed=412, tag="s0_lavoura", when={"unless": EPILOGUE_Q})
    d_green = Dress(z, seed=413, tag="s4_trigo", when={"if": EPILOGUE_Q})
    d_s2 = Dress(z, seed=414, tag="s2_colheita", when={"if": HARVEST_Q})

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (oeste) e a volta para o Forte ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 17)
    z.data["spawn"] = list(arrive)
    z.portal("to_city_semeadura", portal, "city_semeadura", SEMEADURA_ARRIVE, "Forte Semeadura (Lv 50-55)")
    z.block(arrive, 8.0)
    print("BACK field_living (target_pos do portal leste do Forte; act4_ready.ARRIVE)", arrive)
    farmstead(z, dn, d_s2)

    # ---------- estradas: quatro raios e quatro laços (sem beco) ----------
    gate = lambda g: H(HUB_R - 1.0, g)
    j_w, j_n, j_e, j_s = (-74.0, -5.0), (-6.0, -70.0), (68.0, 3.0), (11.0, 68.0)
    road("oeste", [portal, arrive, j_w, (-56.0, 4.0), (-36.0, -3.0), gate(180.0)])
    road("norte", [gate(-90.0), (4.0, -34.0), (-3.0, -52.0), j_n])
    road("leste", [gate(0.0), (34.0, 6.0), (52.0, -2.0), j_e])
    road("sul", [gate(90.0), (-4.0, 34.0), (4.0, 52.0), j_s])
    road("laco_no", [j_n, (-26.0, -73.0), (-46.0, -72.0), (-66.0, -54.0), (-76.0, -28.0), j_w], w=3.6)
    road("laco_ne", [j_n, (12.0, -67.0), (22.0, -66.0), (48.0, -68.0), (58.0, -50.0), (58.0, -28.0), (62.0, -12.0), j_e], w=3.6)
    road("laco_se", [j_e, (64.0, 22.0), (56.0, 40.0), (42.0, 58.0), (26.0, 68.0), j_s], w=3.6)
    road("laco_so", [j_s, (-8.0, 62.0), (-28.0, 60.0), (-48.0, 57.0), (-66.0, 50.0), (-73.0, 34.0), (-77.0, 14.0), j_w], w=3.6)
    z.arrival(arrive, toward=portal, r=6.0)
    z.plaza("largo_celeiro", (j_n[0], j_n[1] - 2.0), 6.0, "road")
    z.plaza("largo_capela", j_e, 5.0, "road")
    z.plaza("largo_posto", j_s, 5.0, "road")
    z.lake("acude", POND, POND_R)

    # ---------- chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.07)
    dn.mottle([("campo_claro", tones[0]), ("campo_esc", tones[1]), ("campo_palha", (0.74, 0.7, 0.48))], [((0, 0), 104, 130)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.0)

    # ---------- POIs ----------
    barn_portal, barn_front = swollen_barn(z, dn, BARN)
    root_well(z, dn, WELL, WELL_R)
    giant_scarecrow(z, dn, SCARECROW, SCARECROW_R)
    carnivorous_wheat(z, dn, TRIGAL, TRIGAL_R)
    post_face = Vector((j_s[0] - POST[0], j_s[1] - POST[1])).normalized()
    cap, qm = reaper_post(z, dn, POST, (post_face.x, post_face.y))
    z.npc("reaper_captain", cap[0], cap[1], facing(post_face.x, post_face.y))
    z.npc("reaper_quartermaster", qm[0], qm[1], facing(post_face.x, post_face.y))
    places._trail(z, "posto_ceifeiros", Vector(POST), (POST[0] + post_face.x * 9.0, POST[1] + post_face.y * 9.0))
    places.build(z, PLACES)
    z.data["places"] += [{"id": "posto_ceifeiros", "type": "camp", "pos": list(POST), "npc": "reaper_captain"},
                         {"id": "celeiro_inchado", "type": "dungeon", "pos": list(BARN)}]
    # Capela da Colheita: o que sobrou da capela atrás da roda de pedras (campanário partido, casulos nas pedras)
    st, std = dn.m("capela_pedra", STONE), dn.m("capela_pedra_esc", STONE_D)
    bell = (CHAPEL[0] + 9.5, CHAPEL[1] - 6.0)
    dn.tall(bell)
    dn.cyl("capela", std, bell, 2.2, 2.0, 0.5, 0.0, 8, 22.5)
    dn.cyl("capela", st, bell, 1.8, 1.6, 5.2, 0.5, 8, 22.5, jitter=0.04)
    dn.cyl("capela", dn.m("capela_telha", (0.54, 0.36, 0.3)), (bell[0] - 0.3, bell[1]), 2.1, 0.0, 2.0, 5.7, 4, 45.0, tilt=(0, 16))
    dn.rock("capela", dn.m("casulo", af.COCOON), (bell[0] + 0.9, bell[1] + 0.8), 1.2, 4.2, 1.2)
    dn.tall()
    z.ob("pillar", bell[0], bell[1], (4.0, 6.0, 4.0), visible=False)
    for k, a in enumerate((40.0, 160.0, 250.0)):
        af.cocoon(dn, H(7.6, a, CHAPEL), 0.9 + 0.15 * k, sac=k != 1)
    dn.box("capela", std, (CHAPEL[0] + 2.4, CHAPEL[1] - 8.6), (5.0, 1.6, 0.6), 8.0, 0.0)          # pano de parede caído
    dn.solid(CHAPEL[0] + 2.4, CHAPEL[1] - 8.6, 5.0, 0.8, 1.6, 8.0)
    # Apiário: colmeias de palha em fila
    for k in range(5):
        q = (APIARY[0] - 9.0 + k * 1.7, APIARY[1] + 8.4 - k * 0.5)
        dn.cyl("apiario", dn.m("colmeia_banco", PLANK), q, 0.5, 0.5, 0.4, 0.0, 4, 45.0)
        dn.cyl("apiario", dn.m("colmeia_palha", (0.84, 0.72, 0.42)), q, 0.42, 0.2, 0.75, 0.4, 7)

    # ---------- relevo: morros de borda, patamares, cerca-viva ----------
    for i, (c, r, lv) in enumerate([((-94.0, -52.0), 7.5, 2), ((70.0, -94.0), 7.0, 2), ((98.0, -8.0), 6.0, 1), ((-96.0, 62.0), 7.0, 2),
                                     ((20.0, 104.0), 6.0, 1), ((-36.0, -102.0), 6.5, 1)]):
        z.hill("morro_%d" % i, c, r, lv, rock="cliff_rock", top="hill_grass", step=1.7)
    for i, (c, r) in enumerate([((22.0, 22.0), 3.6), ((-26.0, -20.0), 3.4), ((60.0, 74.0), 4.0)]):
        z.terrace("afloramento_%d" % i, c, r, 1, top="cliff_grass")

    # ---------- lavoura (reserva o chão antes da vegetação) ----------
    plots = lots(z)
    fields(dn, d_sick, d_green, plots)
    print("talhoes: %d" % len(plots))
    for p, _rot, _k in plots:
        z.block(p, 7.5)

    # ---------- nós da colmeia e monstros ----------
    af.nodes(z, NODES_A, {"unless": HARVEST_Q})
    af.nodes(z, NODES_B, {"unless": MOTHER_Q})
    G = [("b1", {"unless": WALL_Q}), ("b2", {"if": WALL_Q})]
    M = MOBS
    for x, zz in ((-52.0, -34.0), (30.0, 30.0), (-34.0, 62.0), (70.0, -54.0), (52.0, 72.0), (-70.0, 66.0)):      # Roedores: cardumes
        af.brood(z, M["gnawer"], x, zz, 7.0, 2, 24.0, G)
    for x, zz in ((-40.0, -50.0), (46.0, 10.0), (78.0, -28.0), (-8.0, 46.0)):                                   # Saltadores
        af.brood(z, M["leaper"], x, zz, 7.0, 2, 26.0, G)
    for x, zz in ((22.0, -34.0), (80.0, 28.0), (-64.0, -40.0), (38.0, 86.0)):                                   # Couraças
        af.brood(z, M["carapace"], x, zz, 6.0, 1, 40.0, G)
    for x, zz in ((TRIGAL[0] - 4.0, TRIGAL[1] + 2.0), (-31.0, 28.0), (44.0, -30.0), (-44.0, -8.0)):             # Tomados (somem em S2)
        z.spawner(M["farmer"], x, zz, 7.0, 2, 26.0, when={"unless": WALL_Q})
        z.spawner(M["ox"], x, zz, 6.0, 1, 40.0, when={"if": WALL_Q, "unless": HARVEST_Q})
    for (x, zz, _r), q in ((NODES_A[0], HARVEST_Q), (NODES_A[1], HARVEST_Q), (NODES_B[0], MOTHER_Q), (NODES_B[3], MOTHER_Q), (NODES_B[5], MOTHER_Q)):
        k = (9.0 if q == HARVEST_Q else -9.0) / math.hypot(x, zz)      # Bocas-de-Raiz: dentro da biomassa de um nó, somem com ele
        px, pz = round(x + x * k, 1), round(zz + zz * k, 1)            # (nós de perto: para fora, 40+ m da Granja; de longe: para dentro)
        z.spawner(M["maw"] + "_b1", px, pz, 4.0, 1, 45.0, when={"unless": [WALL_Q, q]})
        z.spawner(M["maw"] + "_b2", px, pz, 4.0, 1, 45.0, when={"if": WALL_Q, "unless": q})
    for x, zz in ((66.0, -74.0), (-62.0, 70.0)):               # Sinapses (S1+; a escolta é do MonsterDef)
        z.spawner(M["synapse"], x, zz, 5.0, 1, 150.0, when={"if": WALL_Q})
    z.data["boss_hint"] = [{"id": BOSS_ID, "name": "A Debulhadora (Velha Ceifa)", "level": 51, "pos": list(WELL), "arena_r": WELL_R, "mother_node": True,
                            "note": "chefe de campo 1 (trio); nó-mãe (D11); F2 invoca 4 Roedores + 1 Nó"}]
    for name, quests in (("S0", ()), ("S1", (WALL_Q,)), ("S2", (WALL_Q, HARVEST_Q)), ("S4", (WALL_Q, HARVEST_Q, MOTHER_Q, EPILOGUE_Q))):
        print("vivos %s: %d (x%.1f) / %d (x1,6)" % (name, af.live_count(z, quests), af.SWARM_MULT, af.live_count(z, quests, 1.6)))

    # ---------- borda e vegetação ----------
    af.ring(z, "bush", cols=((0.4, 0.52, 0.3), (0.48, 0.58, 0.32), (0.56, 0.6, 0.34)), boulder=(0.6, 0.6, 0.48))
    obs = z.data["obstacles"]
    z.scatter("tree", [((-70.0, -82.0), 16, 5), ((84.0, -70.0), 16, 5), ((90.0, 70.0), 16, 5), ((-84.0, 80.0), 14, 4), ((0.0, 100.0), 14, 4),
                       ((-100.0, 20.0), 10, 3), ((100.0, 20.0), 10, 3), ((40.0, -100.0), 12, 3)], 0, (1.7, 4.2, 1.7), TREES, margin=6.0, spacing=7.0, hub_r=40.0)
    z.rim_belt(60, (1.6, 4.4, 1.6), TREES)
    nrnd = random.Random(611)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5, HUB_R + 5.0)
    nature.fix_trees(obs, nrnd)
    nature.scatter(z.ob, free, nrnd, "bush", [((0, 0), 104, 46)], (1.5, 0.85, 1.5), [(0.46, 0.56, 0.32), (0.56, 0.6, 0.36), (0.62, 0.58, 0.36)],
                   solid=False, margin=2.6, spacing=3.4, avoid=obs)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 104, 16)], (1.4, 1.0, 1.2), [(0.66, 0.64, 0.56), (0.58, 0.56, 0.5)],
                   margin=3.8, spacing=4.0, scale=(0.7, 1.4), avoid=obs)
    nature.clear_banks(obs, [], [(POND, POND_R)], 0.0)
    nature.shore(z.ob, nrnd, [], [(POND, POND_R)], list(z.road_polys.values()), 0.0, colors=[(0.54, 0.62, 0.38), (0.62, 0.62, 0.4)], keep=0.6)

    # ---------- acabamento (sorteio próprio: a sim não muda) ----------
    dn.road_edges((0.74, 0.68, 0.5), extra=1.5, wvar=0.4)
    dn.roadside(dn.m("seixo", (0.7, 0.68, 0.6)), dn.m("capim_beira", (0.62, 0.64, 0.4)), every=8.0, tuft_h=0.6)
    af.node_ground(dn, NODES_A + NODES_B, GROUND)
    rnd = random.Random(613)
    for q in dn.spots([((0, 0), 100, 26)], r=1.4, spacing=14.0, blocked=True, road=2.0):      # o que ficou para trás: medas, carroças, arados
        if any(math.hypot(q[0] - s["pos"][0], q[1] - s["pos"][1]) < 4.0 for s in z.data["spawners"]):
            continue
        k = rnd.random()
        if k < 0.4:
            dn.hay(q, rnd.uniform(0.8, 1.1))
            dn.solid(q[0], q[1], 1.6, 1.6, 1.4)
        elif k < 0.6:
            dn.cart(q, rnd.uniform(0, 180), broken=True)
            dn.solid(q[0], q[1], 2.6, 1.8, 1.4)
        elif k < 0.8:
            af.cocoons(dn, q, 3, 1.2, 0.9)
        else:
            dn.cargo(q, 3, 1.0)
    for k, (name, frac) in enumerate((("oeste", 0.3), ("norte", 0.55), ("leste", 0.5), ("sul", 0.55), ("laco_se", 0.5), ("laco_no", 0.5))):
        poly = z.road_polys[name]
        i = int(len(poly) * frac)
        t = (poly[i + 1] - poly[i - 1]).normalized()
        q = poly[i] + Vector((-t.y, t.x)) * 3.6
        if dn.ok(q.x, q.y, 0.5, road=0.4):
            dn.signpost((q.x, q.y), along(t.x, t.y))
    for q in ((POND[0] + 9.6, POND[1] - 3.0), (POND[0] - 3.0, POND[1] - 9.8)):
        dn.fishing_pole(q, 200.0)

    # ---------- dados para a integração (WP5) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data["future_portals"] = [{"id": "to_dg_brood", "pos": r2(barn_portal), "arrive": r2(barn_front), "target_map": "dg_brood",
                                 "label": "Túneis da Ninhada (Lv 51-52)", "level": 51}]
    z.data["stage_tags"] = [{"tag": "s0_lavoura", "unless": EPILOGUE_Q}, {"tag": "s4_trigo", "if": EPILOGUE_Q}, {"tag": "s2_colheita", "if": HARVEST_Q}]
    z.data["poi"] = {"granja": [0.0, 4.0], "trigal": [TRIGAL[0], TRIGAL[1] + 4.0], "celeiro": [BARN[0], BARN[1] + 12.0], "poco": [WELL[0], WELL[1] + 2.0],
                     "capela": [CHAPEL[0] - 4.0, CHAPEL[1] + 2.0], "posto": [POST[0], POST[1] - 2.0], "espantalho": [SCARECROW[0] - 8.0, SCARECROW[1] + 11.0],
                     "apiario": [APIARY[0] + 3.0, APIARY[1] + 6.0], "vigia": [WATCH[0] + 4.0, WATCH[1] + 6.0], "chegada": list(arrive)}
    z.data["landmark"] = {"id": "espantalho_gigante", "pos": list(SCARECROW), "height": 13.0, "reach": [SCARECROW[0] - 8.0, SCARECROW[1] + 11.0]}
    z.data["monster_ids"] = dict(MOBS, boss=BOSS_ID, broods="<família>_b1 (unless hx4_wall) / <família>_b2 (if hx4_wall)")
    safe = [arrive, barn_front] + [v[:2] for v in z.data["npcs"].values()]
    allp = NODES_A + NODES_B
    cov, valley, mask, cells = af.creep_cover(z, allp, safe)
    cov_b = af.creep_cover(z, NODES_B, safe)[0]
    print("BIOMASSA S0: %d casas = %.1f%% do vale (%d casas; mascara %d) | S2 (so os nos B): %.1f%%" % (cov, 100.0 * cov / valley, valley, mask, 100.0 * cov_b / valley))
    z.data["creep_hint"] = {"plane_y_mm": 6.6, "target_pct": 30, "s0_pct": round(100.0 * cov / valley, 1), "s2_pct": round(100.0 * cov_b / valley, 1),
                            "nodes": [[x, zz, r, HARVEST_Q] for x, zz, r in NODES_A] + [[x, zz, r, MOTHER_Q] for x, zz, r in NODES_B],
                            "note": "nodes = [x, z, raio da biomassa (creep_node.radius), quest do `unless`]; % = casas de 4 m cobertas / casas dentro da borda, com a mascara do GDD 7.1.2"}
    z.data["living_hint"] = [
        {"id": "field_reaper_a", "carry": "carry_sack", "route": [list(H(11.0, 100.0)) + [5.0], [-4.0, 34.0], [-18.0, 30.0, 8.0], [-4.0, 34.0]], "if": HARVEST_Q},
        {"id": "field_reaper_b", "carry": "carry_sack", "route": [list(H(11.0, -20.0)) + [5.0], [34.0, 6.0], [40.0, 16.0, 8.0], [34.0, 6.0]], "if": HARVEST_Q},
        {"id": "harvest_cart", "carry": "cart", "flow": True, "route": [list(H(HUB_R - 3.0, 180.0)) + [8.0], [-36.0, -3.0], [-56.0, 4.0], list(j_w), [-56.0, 4.0], [-36.0, -3.0]], "if": HARVEST_Q},
    ]
    z.data["gather_hint"] = [
        {"item": "Quitina Viva", "shape": "shell", "pos": [WELL[0] - 20.0, WELL[1] + 4.0], "radius": 7.0, "count": 3},
        {"item": "Quitina Viva", "shape": "shell", "pos": [SCARECROW[0] - 12.0, SCARECROW[1] + 12.0], "radius": 7.0, "count": 3},
        {"item": "espiga sã (missão do Velho Tomé)", "shape": "herb", "pos": [TRIGAL[0] + 20.0, TRIGAL[1] - 12.0], "radius": 7.0, "count": 4},
        {"item": "mel do apiário (missão da Viúva Alda)", "shape": "crate", "pos": [APIARY[0] - 4.0, APIARY[1] + 9.0], "radius": 4.0, "count": 3},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "palha-verde palida; retalhos de lavoura (patch_talhao_*) em 5 tons; sem cristal"}
    z.data["hangouts"] += [[j_n[0] + 3.0, j_n[1] + 3.0], [j_e[0] - 4.0, j_e[1] + 3.0], [j_s[0] - 3.0, j_s[1] - 4.0], [j_w[0] + 4.0, j_w[1] + 4.0]]

    act4_ready.promote(z.data)
    for d in (dn, d_sick, d_green, d_s2):
        d.flush()
    cams = dict(z.data["poi"], espantalho=[SCARECROW[0], SCARECROW[1] + 5.0])      # alvo da CAM_poi (só foto)
    poi = cams.get(os.environ.get("LIVING_POI", "poco"), cams["poco"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(WELL), "marco": z.data["landmark"]["reach"]})
    af.creep_preview(z, cells)
    af.stage_hide(z, "LIVING_STAGE", {"s0": ("s4_trigo", "s2_colheita"), "s2": ("s4_trigo",), "s4": ("s0_lavoura",)})
    return data
