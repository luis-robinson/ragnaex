"""R2 "Coração da Colmeia" e R3 "O Trono Rubro" em alas (pacote M6; GDD design/gdd/m6-r2-r3-proposta.md §1, §2, §5): dados e
acabamento. Mesmo desenho do R1 (raid_r1.py): as alas 1 e 2 são mapas novos do build_raid.py (`WINGS`); a ala 3 é o mapa de
SEMPRE (places.DUNGEONS + hive_dress.heart / throne_dress.throne) com UM salão novo antes da arena, pelos ganchos `hive_w3`
e `throne_w3` do build_dungeons (`DRESS_DUNGEON`).

R2 (Ato IV: quitina, musgo, casulos, bolsas âmbar em volume; chão sempre em tons do próprio chão):
  1. `hive_heart_w1` A Garganta da Colmeia: chegada (do hive_core) -> Garganta (3 salões: ovos, casulos, raízes; 7 bandos) ->
     Gânglio (r 22; as Três Vozes: `council`, 3 pousos a 120 graus, r 9) -> porta 1 -> Corredor de Raiz (2 salões, 3 bandos)
     -> Poço de Raiz (r 18; a Boca no centro, `maw_nodes` 2 pousos a 5 m; o portal da ala 2 no fundo).
  2. `hive_heart_w2` Os Favos da Ninhada: chegada -> 2 salões (4 bandos) -> Campo Tomado (40 x 30 m; `pens` = 4 currais) ->
     porta 1 -> 1 salão (3 bandos) -> Salão dos Favos (r 22; `combs` = 5 placas r 4: centro + 4 a 11 m) -> porta 2 -> 1 salão
     (3 bandos) -> Cratera Funda (r 20; `lobes` 3 pousos; o portal da ala 3 no fundo).
  3. `hive_heart` O Coração do Coro: entrada nova (nordeste) -> 2 salões de bando (5 bandos) -> Câmara da Crisálida (r 20;
     `roots` 4 a 10 m; 2 estados pela marca `r2_casulo_aberto`) -> porta 1 -> a chegada antiga, o limiar e a arena do
     Coração, IGUAIS (centro (0, -17,5), pedestais e costuras nos mesmos pontos; 3 bandos).

R3 (Ato V: pedra cinza, bronze escurecido, pano ferrugem dobrado, brasa em volume; lava = `glow_lava` plana só nas bicas):
  1. `throne_heart_w1` O Pátio da Guarda Rubra: chegada (da throne_citadel) -> Pórtico (2 salões, 5 bandos) -> Pátio (r 22;
     os Três Juramentados: `council`) -> porta 1 -> 1 salão (3 bandos) -> Quartel (r 16; o Bruto) -> porta 2 -> 1 salão
     (3 bandos) -> Praça dos Estandartes (r 18; `standards` 4 bases; o portal da ala 2 no fundo).
  2. `throne_heart_w2` As Forjas do Juramento, na ordem do §5 do GDD: chegada -> Bicas (1 salão, 3 bandos) -> Fornalha
     (r 18; `spouts` 4 bicas a 12 m) -> porta 1 -> Galeria (2 salões, 4 bandos) -> Salão da Pesagem (r 20; `pans` 2 pratos
     r 4,5 + `pans_alt`) -> porta 2 -> 1 salão (3 bandos) -> Cadafalso (r 18; `gates` 2 portões; o portal da ala 3 no fundo).
  3. `throne_heart` A Sala do Trono: entrada nova (noroeste, o espelho do R2) -> 2 salões de bando (5 bandos) -> Salão das
     Oferendas (r 20; `altars` 4 a 10 m, `herald_retreat` no fundo, `trenches` 4 valas nas diagonais; 2 estados pela marca
     `r3_oferendas_rachado`) -> porta 1 -> a chegada antiga, o limiar e a arena do Trono, IGUAIS (3 bandos).

Pontos da mecânica = os offsets de Balance.R2_HINT_FALLBACK / R3_HINT_FALLBACK, girados para o fundo de cada salão onde isso
importa (o JSON grava pontos ABSOLUTOS; MapDef.boss_points vence o provisório). Dentro do `clear_r` de cada arena nada colide.
Pilha de planos (mm), abaixo da biomassa das masmorras (26,6): praça 14 · chão 20 · manchas 22,2-22,6 · veias 22,8 · anéis
23,0 · pousos 23,1-23,4 · placas de âmbar 23,2/23,6/24,0 · costuras 23,6 · casca no chão (Câmara aberta) 24,4/24,7 · tampa e
vala das Oferendas 24,0/24,4/24,8 · escória das bicas 30,0 (por cima: é lava, não recebe biomassa).
"""
import math

from mathutils import Vector

import act3_dress as a3
import act4_fields as af
import act5_dress as a5
import dg60_dress as dd
import dg60_rift_hive as dgh
import hive_dress as hv
import raid_r1 as r1
import rift_dress as rd
import throne_dress as th
from act3_dress import P, opposite, stains
from act4_dress import loc
from dress import Dress
from zone_lib import along, poly_dist

wtang = a3.tang
_adiff, _arena, _hint, _at_dist, _at_frac = r1._adiff, r1._arena, r1._hint, r1._at_dist, r1._at_frac
HIVE_BACK = (70.0, -44.0)              # = places.DUNGEONS["hive_heart"]["return"] (frente da Porta do Coração no hive_core)
CITADEL_BACK = (66.0, -47.0)           # = places.DUNGEONS["throne_heart"]["return"] (frente da Porta do Trono na cidadela)
R2_W3_ARRIVE = (66.75, 41.3)           # = places.DUNGEONS["hive_heart"]["arrive"] (a `entrada` nova da ala 3)
R3_W3_ARRIVE = (-66.75, 41.3)          # = places.DUNGEONS["throne_heart"]["arrive"]
R2_W1_BACK, R2_W2_ARRIVE = (47.86, 47.11), (-49.95, 72.19)       # raid_wing.arrive_back da ala 1 / spawn da ala 2 (o build imprime)
R3_W1_BACK, R3_W2_ARRIVE = (33.71, 51.77), (-5.67, 77.89)
R2_W1_FLOOR, R2_W2_FLOOR = (0.525, 0.525, 0.425), (0.575, 0.525, 0.4)      # = MapsCatalog.DUNGEON_DEFS[<ala>]["ground"] / 0,8
R3_W1_FLOOR, R3_W2_FLOOR = (0.525, 0.4625, 0.375), (0.475, 0.425, 0.375)
EARTH = (0.56, 0.49, 0.37)             # terra do Campo Tomado
WAX, WAX_D = (0.7, 0.59, 0.36), (0.58, 0.48, 0.3)      # cera/âmbar FOSCO dos favos (nunca aceso no chão)
HUSK, HUSK_D = (0.78, 0.76, 0.62), (0.62, 0.6, 0.48)    # casca da crisálida
STRAW = (0.6, 0.53, 0.36)
# offsets relativos (= Balance.R2_HINT_FALLBACK / R3_HINT_FALLBACK)
COUNCIL = [(0.0, 9.0), (7.79, -4.5), (-7.79, -4.5)]
PENS = [(-12.0, 9.0), (12.0, 9.0), (-12.0, -9.0), (12.0, -9.0)]
COMB_D, COMB_R = 11.0, 4.0
LOBE_D = 10.08
MAW_NODE_D = 5.0
ROOT_D = 10.0
STANDARDS = [(10.0, 6.0), (-10.0, 6.0), (10.0, -6.0), (-10.0, -6.0)]
PAN_D, PAN_R = 6.0, 4.5
SPOUT_D = 12.0
EXEC_GATES = [(-10.54, -12.04), (10.54, 12.04)]
ALTAR_D, TRENCH_D, RETREAT_D = 10.0, 16.0, 15.5
CHRYS_MARK, CHRYS_TAGS = "r2_casulo_aberto", ("casulo_fechado", "casulo_aberto")              # = Balance.R2_CHRYS_MARK
HERALD_MARK, HERALD_TAGS = "r3_oferendas_rachado", ("oferendas_inteiro", "oferendas_rachado")  # = Balance.R3_HERALD_MARK

WINGS = {
    "hive_heart_w1": {
        "raid": "hive_heart", "wing": 1, "name": "A Garganta da Colmeia", "seed": 211, "dress": "garganta", "music": "hive_raid",
        "rock": (0.42, 0.44, 0.34), "floor": R2_W1_FLOOR, "top": (0.3, 0.32, 0.23), "glow": (0.94, 0.74, 0.36),
        "ambient": (0.95, 0.9, 0.75), "sun": 0.65,
        "prev": {"id": "out_hive_core", "map": "hive_core", "pos": HIVE_BACK, "label": "Saída"},
        "next": {"id": "to_hive_heart_w2", "map": "hive_heart_w2", "pos": R2_W2_ARRIVE, "label": "Os Favos da Ninhada"},
        "halls": {
            "entrada": (-52, 60, 11, "entry"),
            "g1": (-76, 26, 12, "trash"),
            "g2": (-72, -16, 12, "trash"),
            "g3": (-44, -48, 12, "trash"),
            "ganglio": (2, -58, 22, "boss"),
            "c1": (44, -40, 12, "trash"),
            "c2": (72, -6, 12, "trash"),
            "poco": (52, 38, 18, "final"),
        },
        "themes": {"g1": "ovos", "g2": "casulos", "g3": "no", "c1": "raizes", "c2": "acido"},
        "edges": [("entrada", "g1"), ("g1", "g2"), ("g2", "g3"), ("g3", "ganglio"), ("ganglio", "c1"), ("c1", "c2"), ("c2", "poco")],
        "bends": {"entrada>g1": -0.08, "g1>g2": -0.1, "g2>g3": -0.1, "g3>ganglio": -0.06, "ganglio>c1": -0.05, "c1>c2": -0.1, "c2>poco": -0.1},
        "gates": [("ganglio", "c1", 1)],
        "route": ["entrada", "g1", "g2", "g3", "ganglio", "c1", "c2", "poco"],
        "packs": [
            ("entrada>g1", [("gnawer_b3_chorus", 4)], None),                            # a Garganta: roedores e saltadores
            ("g1", [("gnawer_b3_chorus", 5)], None),
            ("g1>g2", [("gnawer_b3_chorus", 4)], None),
            ("g2", [("leaper_b3_chorus", 4)], None),
            ("g2>g3", [("leaper_b3_chorus", 3)], None),
            ("g3", [("sporecaster_b3_chorus", 3)], None, (-46.0, -49.5)),                               # antes do Gânglio
            ("g3>ganglio", [("gnawer_b3_chorus", 3)], "synapse_link_chorus", (-25.38, -49.39)),   # no gargalo: > 22 m de toda Voz
            ("c1", [("sporecaster_b3_chorus", 4)], None),                               # Corredor de Raiz (depois das Vozes)
            ("c2", [("carapace_b3_chorus", 3)], None),
            ("c2>poco", [("carapace_b3_chorus", 4)], None),
        ],
        "bosses": [("ganglio", "boss_r2_voice_link", 1, COUNCIL[0]), ("ganglio", "boss_r2_voice_shell", 1, COUNCIL[1]),
                   ("ganglio", "boss_r2_voice_hunger", 1, COUNCIL[2]), ("poco", "boss_r2_root_maw", 2, None)],
    },
    "hive_heart_w2": {
        "raid": "hive_heart", "wing": 2, "name": "Os Favos da Ninhada", "seed": 223, "dress": "favos", "music": "hive_raid",
        "rock": (0.44, 0.42, 0.32), "floor": R2_W2_FLOOR, "top": (0.31, 0.31, 0.22), "glow": (0.94, 0.74, 0.36),
        "ambient": (0.96, 0.88, 0.7), "sun": 0.65,
        "prev": {"id": "back_hive_heart_w1", "map": "hive_heart_w1", "pos": R2_W1_BACK, "label": "A Garganta da Colmeia"},
        "next": {"id": "to_hive_heart", "map": "hive_heart", "pos": R2_W3_ARRIVE, "label": "O Coração do Coro"},
        "halls": {
            "entrada": (-52, 70, 11, "entry"),
            "t1": (-80, 40, 11, "trash"),
            "t2": (-84, -2, 12, "trash"),
            "campo": (-30, -2, 15, "boss"),
            "t3": (34, -2, 12, "trash"),
            "favos": (62, -44, 22, "boss"),
            "t4": (4, -72, 12, "trash"),
            "cratera": (-54, -62, 20, "final"),
        },
        "shapes": {"campo": {"kind": "stadium", "len": 40.0, "w": 30.0, "deg": 0.0}},
        "floors": {"campo": EARTH},
        "themes": {"t1": "curral", "t2": "curral", "t3": "ovos", "t4": "no"},
        "edges": [("entrada", "t1"), ("t1", "t2"), ("t2", "campo"), ("campo", "t3"), ("t3", "favos"), ("favos", "t4"), ("t4", "cratera")],
        "bends": {"entrada>t1": 0.08, "t1>t2": 0.08, "t3>favos": -0.08, "favos>t4": -0.08, "t4>cratera": 0.06},
        "gates": [("campo", "t3", 1), ("favos", "t4", 2)],
        "route": ["entrada", "t1", "t2", "campo", "t3", "favos", "t4", "cratera"],
        "packs": [
            ("entrada>t1", [("taken_farmer_b1_chorus", 4)], None),                      # a caminho do Campo Tomado
            ("t1", [("taken_farmer_b1_chorus", 5)], None),
            ("t1>t2", [("taken_ox_b2_chorus", 3)], None),
            ("t2", [("taken_farmer_b1_chorus", 4)], None),
            ("campo>t3", [("root_maw_b3_chorus", 2), ("gnawer_b3_chorus", 2)], None),   # a caminho dos Favos: Bocas paradas
            ("t3", [("root_maw_b3_chorus", 1), ("leaper_b3_chorus", 3), ("hive_node_chorus", 1)], None),   # o Nó parado da Corte
            ("t3>favos", [("root_maw_b3_chorus", 2), ("gnawer_b3_chorus", 2)], None),
            ("favos>t4", [("carapace_b3_chorus", 3)], "grand_synapse_b3_chorus"),       # a caminho da Cratera: as grandes sinapses
            ("t4", [("sporecaster_b3_chorus", 3)], "grand_synapse_b3_chorus"),
            ("t4>cratera", [("carapace_b3_chorus", 3)], "grand_synapse_b3_chorus"),
        ],
        "bosses": [("campo", "boss_r2_first_taken", 1, None), ("favos", "boss_r2_comb_keeper", 2, None), ("cratera", "boss_r2_choir", 3, None)],
    },
    "throne_heart_w1": {
        "raid": "throne_heart", "wing": 1, "name": "O Pátio da Guarda Rubra", "seed": 227, "dress": "patio", "music": "throne_raid",
        "rock": (0.34, 0.31, 0.3), "floor": R3_W1_FLOOR, "top": (0.27, 0.25, 0.24), "glow": (1.0, 0.56, 0.2),
        "ambient": (1.0, 0.88, 0.76), "sun": 0.65,
        "prev": {"id": "out_throne_citadel", "map": "throne_citadel", "pos": CITADEL_BACK, "label": "Saída"},
        "next": {"id": "to_throne_heart_w2", "map": "throne_heart_w2", "pos": R3_W2_ARRIVE, "label": "As Forjas do Juramento"},
        "halls": {
            "entrada": (-52, 66, 11, "entry"),
            "p1": (-80, 36, 12, "trash"),
            "p2": (-82, -8, 12, "trash"),
            "patio": (-44, -52, 22, "boss"),
            "q1": (10, -72, 12, "trash"),
            "quartel": (58, -46, 16, "boss"),
            "s1": (74, 2, 12, "trash"),
            "praca": (40, 44, 18, "final"),
        },
        "themes": {"p1": "canil", "p2": "arsenal", "q1": "celas", "s1": "forja"},
        "edges": [("entrada", "p1"), ("p1", "p2"), ("p2", "patio"), ("patio", "q1"), ("q1", "quartel"), ("quartel", "s1"), ("s1", "praca")],
        "bends": {"entrada>p1": -0.08, "p1>p2": -0.08, "p2>patio": -0.06, "patio>q1": -0.06, "q1>quartel": -0.08, "quartel>s1": -0.08, "s1>praca": -0.08},
        "gates": [("patio", "q1", 1), ("quartel", "s1", 2)],
        "route": ["entrada", "p1", "p2", "patio", "q1", "quartel", "s1", "praca"],
        "packs": [
            ("entrada>p1", [("votive_blade_g2_guard", 4)], None),                       # o Pórtico: lâminas e cães
            ("p1", [("ember_hound_g2_guard", 5)], None),
            ("p1>p2", [("votive_blade_g2_guard", 4)], None),
            ("p2", [("votive_blade_g2_guard", 3), ("ember_hound_g2_guard", 2)], None),
            ("p2>patio", [("ember_hound_g2_guard", 4)], None),
            ("patio>q1", [("votive_bearer_g2_guard", 3)], None, (-11.36, -60.59)),                        # depois dos Juramentados
            ("q1", [("votive_bearer_g2_guard", 2), ("votive_blade_g2_guard", 2)], None),
            ("q1>quartel", [("votive_headsman_g2_guard", 3)], None),
            ("quartel>s1", [("rubro_brute_g2_guard", 3)], None),                        # depois do Bruto
            ("s1", [("rubro_brute_g2_guard", 4)], None),
            ("s1>praca", [("rubro_brute_g2_guard", 3)], None),
        ],
        "bosses": [("patio", "boss_r3_sworn_elf", 1, COUNCIL[0]), ("patio", "boss_r3_sworn_orc", 1, COUNCIL[1]),
                   ("patio", "boss_r3_sworn_lum", 1, COUNCIL[2]), ("quartel", "boss_r3_crowned_brute", 2, None),
                   ("praca", "boss_r3_standard_bearer", 3, None)],
    },
    "throne_heart_w2": {
        "raid": "throne_heart", "wing": 2, "name": "As Forjas do Juramento", "seed": 229, "dress": "forjas", "music": "throne_raid",
        "rock": (0.31, 0.29, 0.29), "floor": R3_W2_FLOOR, "top": (0.25, 0.23, 0.23), "glow": (1.0, 0.56, 0.2),
        "ambient": (1.0, 0.84, 0.7), "sun": 0.6,
        "prev": {"id": "back_throne_heart_w1", "map": "throne_heart_w1", "pos": R3_W1_BACK, "label": "O Pátio da Guarda Rubra"},
        "next": {"id": "to_throne_heart", "map": "throne_heart", "pos": R3_W3_ARRIVE, "label": "A Sala do Trono"},
        "halls": {
            "entrada": (-8, 76, 11, "entry"),
            "b1": (-40, 50, 12, "trash"),
            "fornalha": (-74, 4, 18, "boss"),
            "g1": (-70, -50, 12, "trash"),
            "g2": (-24, -76, 12, "trash"),
            "pesagem": (28, -50, 20, "boss"),
            "c1": (74, -18, 12, "trash"),
            "cadafalso": (48, 40, 18, "final"),
        },
        "themes": {"b1": "forja", "g1": "arsenal", "g2": "altares", "c1": "celas"},
        "edges": [("entrada", "b1"), ("b1", "fornalha"), ("fornalha", "g1"), ("g1", "g2"), ("g2", "pesagem"), ("pesagem", "c1"), ("c1", "cadafalso")],
        "bends": {"entrada>b1": 0.08, "b1>fornalha": 0.08, "fornalha>g1": 0.06, "g1>g2": 0.08, "g2>pesagem": 0.06, "pesagem>c1": 0.08, "c1>cadafalso": 0.08},
        "gates": [("fornalha", "g1", 1), ("pesagem", "c1", 2)],
        "route": ["entrada", "b1", "fornalha", "g1", "g2", "pesagem", "c1", "cadafalso"],
        "packs": [
            ("entrada>b1", [("votive_molten_g2_guard", 3)], None),                      # as Bicas
            ("b1", [("votive_molten_g2_guard", 4)], None),
            ("b1>fornalha", [("votive_molten_g2_guard", 3)], None),
            ("fornalha>g1", [("tribute_altar_guard", 1), ("votive_blade_g2_guard", 2)], None),     # a Galeria: altares parados
            ("g1", [("votive_headsman_g2_guard", 3)], None),
            ("g1>g2", [("tribute_altar_guard", 1), ("votive_blade_g2_guard", 2)], None),
            ("g2", [("votive_headsman_g2_guard", 4)], None),
            ("pesagem>c1", [("votive_blade_g2_guard", 4)], None),                       # a caminho do Cadafalso
            ("c1", [("votive_blade_g2_guard", 5)], None),
            ("c1>cadafalso", [("votive_blade_g2_guard", 4)], None),
        ],
        "bosses": [("fornalha", "boss_r3_living_furnace", 1, None), ("pesagem", "boss_r3_scales", 2, None),
                   ("cadafalso", "boss_r3_executioner", 3, None)],
    },
}


def _pts(v):
    return [[round(q[0], 2), round(q[1], 2)] for q in v]


def _near_portal(p, ctx, r=6.5):
    v = Vector(p)
    return (v - Vector(ctx["next"])).length < r or (v - Vector(ctx["back"])).length < r


def _quad(h, name, n=4, lean=0.0):
    """Rumo (graus) do 1º de `n` pontos em roda o mais longe possível das bocas do salão (os outros a 360/n)."""
    ms = h.mouths(name)
    base = math.degrees(opposite(h, name)) + lean
    best, score = base, -1.0
    k = 0.0
    while k < 360.0 / n:
        s = min(_adiff(math.radians(base + k + 360.0 * j / n), m) for j in range(n) for m in ms)
        if s > score + 1e-6:
            best, score = base + k, s
        k += 7.5
    return best


def _clear_of(q, keep, pk, halls):
    v = Vector(q)
    if any((v - k).length < 6.0 for k in keep) or any((v - Vector(p)).length < 4.5 for p in pk):
        return False
    for r in halls.values():
        if "shape" in r and abs(v.y - r["pos"][1]) < r["shape"]["w"] * 0.5 + 1.0 and abs(v.x - r["pos"][0]) < r["shape"]["len"] * 0.5 + 1.0:
            return False
    return True


# ----------------------------------------------------------------------------------------------------------------
# R2: a colmeia
# ----------------------------------------------------------------------------------------------------------------
def maw_door(d, pos, out, s=1.0):
    """Boca de quitina atrás de um portal (chegada / passagem para a ala seguinte): duas costelas grandes que se fecham por
    cima, pétalas de quitina no fundo e duas bolsas. Só desenho (fica na parede, atrás do portal)."""
    out = Vector(out)
    n = Vector((-out.y, out.x))
    c = Vector(pos) + out * 2.6
    for k in (-1, 1):
        q = c + n * k * 2.7 * s
        af.rib(d, (q.x, q.y), along(-n.x * k, -n.y * k), 5.0 * s, 2.5 * s, r0=0.34)
        q2 = c + n * k * 3.6 * s + out * 0.5
        af.rib(d, (q2.x, q2.y), along(-n.x * k, -n.y * k), 3.6 * s, 2.0 * s, color=af.CHITIN_D, r0=0.28)
        hv.sac_stalk(d, (q.x - out.x * 1.2, q.y - out.y * 1.2), 2.4 * s, math.degrees(math.atan2(-out.y, -out.x)), s=1.2)
    a = math.atan2(out.y, out.x)
    for k in (-1, 0, 1):
        q = c + n * k * 1.6 * s + out * 0.9
        hv.plate(d, (q.x, q.y), a + 0.2 * k, (3.6 if k == 0 else 2.8) * s, k + 1, 26.0)
    d.blob("boca_porta", d.m("patch_boca_porta", (0.3, 0.31, 0.24)), (c.x - out.x * 1.3, c.y - out.y * 1.3), 2.6 * s, 0.0226, 0.1, 14)
    d.reserve(pos[0], pos[1], 3.5)


def _hive_theme(z, d, h, T, name, room, theme):
    rnd = d.rnd
    x, y = room["pos"]
    if theme == "ovos":
        for (p, a) in h.rim(name, 9, 0.72, 0.84, 0.5):
            if h.put(p, 1.5):
                hv.egg_clutch(d, p, rnd.randint(4, 6), rnd.uniform(0.9, 1.2))
                d.reserve(p[0], p[1], 1.4)
        hv._lights(d, h, name, room, 4)
    elif theme == "casulos":
        for (p, a) in h.rim(name, 8, 0.74, 0.84, 0.5):
            if h.put(p, 2.2):
                af.cocoons(d, p, rnd.randint(3, 5), 1.2, 1.1)
                d.solid(p[0], p[1], 2.4, 2.4, 1.4)
        hv._lights(d, h, name, room, 4)
    elif theme == "raizes":
        for (p, a) in h.rim(name, 6, 0.86, 0.9, 0.55):
            if h.put(p, 1.6):
                af.roots(d, p, 5, 3.2, 0.2, start=a)
                d.reserve(p[0], p[1], 1.6)
        for (p, a) in h.rim(name, 5, 0.6, 0.74, 0.5):
            if h.put(p, 1.0):
                d.bones(p, rnd.randint(3, 6), 1.1)
        hv._lights(d, h, name, room, 5)
    elif theme == "acido":
        g = th._far_angles(h, name, 1, 15.0, 80.0)[0] + 45.0
        q = P((x, y), room["r"] * 0.66, g)
        if h.put(q, 2.6):
            hv.acid(z, d, "acido_" + name, q, 1.8, y=hv.Y_ACID)
        for (p, a) in h.rim(name, 6, 0.6, 0.8, 0.5):
            if h.put(p, 1.0):
                d.bones(p, rnd.randint(4, 7), 1.2)
        hv._lights(d, h, name, room, 5)
    elif theme == "no":
        for j, (p, a) in enumerate(h.rim(name, 14, 0.99, 1.04, 0.42)):
            hv.plate(d, p, a, rnd.uniform(2.2, 3.0), j)
        for j, (p, a) in enumerate(h.rim(name, 6, 0.8, 0.86, 0.5)):
            if h.put(p, 1.2):
                for i in range(3):
                    hv.sac_stalk(d, P(p, 0.5, 120.0 * i + j * 20.0), rnd.uniform(1.6, 2.6), 120.0 * i + j * 20.0, s=1.2)
                d.solid(p[0], p[1], 1.6, 1.6, 2.0)
    elif theme == "curral":                                    # sítio tomado: cercas quebradas na parede, palha, casulos no feno
        straw = d.m("patch_palha_sitio", STRAW)
        for j, (p, a) in enumerate(h.rim(name, 8, 0.8, 0.86, 0.5)):
            if not h.put(p, 1.6):
                continue
            t = Vector((-math.sin(a), math.cos(a)))
            d.fence_run((p[0] - t.x * 1.6, p[1] - t.y * 1.6), (p[0] + t.x * 1.6, p[1] + t.y * 1.6), 1.0, color=a5.WOOD_D)
            d.solid(p[0], p[1], 3.2, 0.5, 1.0, wtang(a))
            q = P((x, y), room["r"] * 0.68, math.degrees(a) + rnd.uniform(-8, 8))
            d.blob("sitio_palha", straw, q, rnd.uniform(0.9, 1.5), 0.0226, 0.3, 10)
            if j % 2:
                af.cocoon(d, q, rnd.uniform(0.6, 0.9), sac=False, lean=rnd.uniform(-10, 10))
        hv._lights(d, h, name, room, 4)


def _hive_common(z, d, h, T, halls, edges, ctx):
    """O que toda ala da colmeia tem: válvula de quitina nos vãos que a sim fecha, boca atrás de cada portal, musgo, veias,
    costelas e casulos na parede de todo salão, talos de bolsa e casulos na beira dos corredores, salões de bando com tema."""
    rnd = d.rnd
    for q in ctx["packs"]:
        d.reserve(q[0], q[1], 5.5)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        dgh.valve_gate(z, d, pos, t, width, T[near][1])
    maw_door(d, ctx["back"], ctx["out"])
    maw_door(d, ctx["next"], ctx["out2"], 1.15)
    d.reserve(ctx["entry"][0], ctx["entry"][1], 2.5)
    for name, room in halls.items():
        if "shape" in room:
            continue
        big = room["role"] in ("boss", "final")
        stains(d, h, name, room, int(room["r"] * (0.45 if big else 0.8)), "musgo", 0.06, 1.0, 2.4)
        hv.veins(d, room["pos"], room["r"], T[name][1], 7 if room["r"] < 16 else 10, r0=0.26 if room["r"] < 16 else 0.32)
        c = room["pos"]
        for j, (p, a) in enumerate(h.rim(name, int(room["r"] * 1.2), 0.99, 1.04, 0.42)):
            if not _near_portal(p, ctx):
                af.rib(d, p, hv.inward(c, p), rnd.uniform(2.0, 3.6 if big else 3.0), rnd.uniform(1.4, 2.2), color=af.CHITIN if j % 2 else af.CHITIN_D, r0=0.22)
        for j, (p, a) in enumerate(h.rim(name, int(room["r"] * 0.8), 1.0, 1.05, 0.4)):
            if not _near_portal(p, ctx):
                af.cocoon(d, p, rnd.uniform(0.9, 1.6), sac=j % 3 == 0, lean=rnd.uniform(-10, 10))
    keep = [Vector(q[0]) for q in ctx["doors"]]

    def side(q, ang):
        if not _clear_of(q, keep, ctx["packs"], halls):
            return
        k = rnd.random()
        if k < 0.4:
            hv.sac_stalk(d, q, rnd.uniform(1.9, 2.5), rnd.uniform(0, 360))
        elif k < 0.7:
            af.cocoon(d, q, rnd.uniform(0.7, 1.1), sac=rnd.random() < 0.4, lean=rnd.uniform(-10, 10))
        elif k < 0.9:
            af.rib(d, q, math.degrees(-ang) + 90.0, rnd.uniform(1.8, 2.6), 1.6)
        else:
            d.bones(q, rnd.randint(3, 5), 0.8)
    h.corridor(side, every=3.0)
    ent = ctx["entry_hall"]
    hv._lights(d, h, ent, halls[ent], 5, 0.82, 0.88, 2.6)
    h.rings(ent, T[ent], (0.6,), y=hv.RING_Y, w=0.24)
    for name, theme in ctx["themes"].items():
        _hive_theme(z, d, h, T, name, halls[name], theme)


def _flank_ribs(d, c, r, bdeg, n=3, h0=5.6, first=24.0, step=9.0):
    """Costelas grandes dos dois lados do fundo (o meio fica livre: é onde está o portal da ala seguinte)."""
    for s in (-1, 1):
        for k in range(n):
            q = P(c, r * 1.03, bdeg + s * (first + step * k))
            af.rib(d, q, hv.inward(c, q), h0 - 0.7 * k, 3.0 - 0.3 * k, r0=0.34)


def _hive_lights(d, h, name, room, n, ctx, hh=2.8):
    for (p, a) in h.rim(name, n, 0.93, 0.96, 0.5):
        if not _near_portal(p, ctx, 5.0) and h.put(p, 0.5):
            hv.sac_stalk(d, p, hh, math.degrees(a) + 180.0, s=1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)


def garganta(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1811)
    rnd = d.rnd
    hints, arenas = [], {}
    gan, poco = halls["ganglio"], halls["poco"]
    spots = [b["pos"] for b in gan["bosses"]]
    for q in spots:
        d.reserve(q[0], q[1], 2.8)
    pdeg = math.degrees(opposite(h, "poco"))
    nodes = [P(poco["pos"], MAW_NODE_D, pdeg + 90.0), P(poco["pos"], MAW_NODE_D, pdeg - 90.0)]
    for q in nodes:
        d.reserve(q[0], q[1], 2.8)
    _hive_common(z, d, h, T, halls, edges, ctx)
    # ---- o Gânglio: as Três Vozes, uma por pouso; cordões de nervo do miolo a cada pouso ----
    name = "ganglio"
    x, y = gan["pos"]
    r = gan["r"]
    clear = round(r * rd.CLEAR, 1)
    bdeg = math.degrees(opposite(h, name))
    tones = T[name]
    h.rings(name, tones, (0.2, 0.62, 0.8), y=hv.RING_Y, w=0.28)
    d.blob("ganglio_miolo", tones[1], (x, y), 3.0, 0.0231, 0.1, 24)
    d.blob("ganglio_miolo", tones[0], (x, y), 1.7, 0.0234, 0.1, 18)
    for q in spots:
        v = Vector(q) - Vector((x, y))
        mid = Vector((x, y)) + v * 0.5 + Vector((-v.y, v.x)).normalized() * 1.2
        d.strip("nervo", tones[1], [Vector((x, y)) + v * 0.2, mid, Vector(q)], 0.6, hv.Y_VEIN + 0.0003, 0.3)
        dgh._node_pad(d, tuple(q), tones, 2.5)
    dgh._back_ribs(d, (x, y), r, bdeg, 4, 6.4)
    kq = P((x, y), r * 1.05, bdeg)                             # o gânglio no fundo (na parede, fora da luta)
    d.cyl("ganglio", d.m("quitina_54", af.CHITIN_D), kq, 3.4, 2.5, 1.4, 0.0, 9, jitter=0.1)
    for k in range(3):
        d.rock("ganglio", d.m("casulo", af.COCOON), P(kq, 1.1, 120.0 * k + 30.0), 1.5, 1.6, 0.85)
    for k in range(5):
        d.rock("ganglio", d.m("glow_bolsa_ambar", af.SAC_GLOW), P(kq, 2.3, 72.0 * k), 0.4, 2.0 + 0.5 * (k % 2), 0.95)
    _hive_lights(d, h, name, gan, 10, ctx)
    for b in gan["bosses"]:
        hints.append(_hint(b["id"], b["pos"], gan, clear, hall=name, center=[x, y], council=[list(q) for q in spots],
                           note="As Tres Vozes: 3 chefes, um por pouso (`council`: 120 graus, a 9 m do centro `center`); o ganglio fica na parede do fundo, fora de clear_r"))
    arenas[name] = _arena(gan, clear, council=[list(q) for q in spots])
    # ---- o Poço de Raiz: a Boca no centro; raízes pintadas em leque; 2 pousos dos nós-mãe ----
    name = "poco"
    x, y = poco["pos"]
    r = poco["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    h.rings(name, tones, (0.34, 0.86), y=hv.RING_Y, w=0.26)
    d.blob("poco_boca", tones[1], (x, y), 4.4, 0.0231, 0.2, 22)
    d.blob("poco_boca", d.m("patch_poco_fundo", tuple(c * 0.74 for c in poco["floor"])), (x, y), 3.0, 0.0234, 0.2, 18)
    for k in range(10):
        a = 36.0 * k + rnd.uniform(-8, 8)
        d.strip("raiz_poco", tones[1], [Vector(P((x, y), r * 0.2, a)), Vector(P((x, y), r * 0.52, a + rnd.uniform(-10, 10))), Vector(P((x, y), r * 0.9, a + rnd.uniform(-8, 8)))],
                0.8, hv.Y_VEIN + 0.0003, 0.4, taper="point")
    for q in nodes:
        dgh._node_pad(d, q, tones, 2.6)
    for (p, a) in h.rim(name, 10, 0.93, 0.97, 0.5):
        if not _near_portal(p, ctx) and h.put(p, 1.2):
            af.roots(d, p, 4, 3.0, 0.22, start=math.degrees(a) + 45.0)
            d.reserve(p[0], p[1], 1.4)
    _flank_ribs(d, (x, y), r, pdeg)
    _hive_lights(d, h, name, poco, 8, ctx)
    hints.append(_hint("boss_r2_root_maw", poco["pos"], poco, clear, hall=name, maw_nodes=[list(q) for q in nodes],
                       note="Boca-de-Raiz Ancia: parada no centro; `maw_nodes` = 2 pousos dos nos-mae (40%), a 5 m, dos dois lados; portal da ala 2 no fundo"))
    arenas[name] = _arena(poco, clear, maw_nodes=[list(q) for q in nodes])
    d.flush()
    return {"hints": hints, "arenas": arenas, "creep": True}


def _hex(d, g, m, q, r, y, rot=0.0):
    d.blob(g, m, q, r, y, 0.0, 6, rot=rot)


def favos(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1823)
    rnd = d.rnd
    hints, arenas = [], {}
    campo, fav, cra = halls["campo"], halls["favos"], halls["cratera"]
    sh = campo["shape"]
    cx, cy = campo["pos"]
    u = Vector((math.cos(math.radians(sh["deg"])), math.sin(math.radians(sh["deg"]))))
    nn = Vector((-u.y, u.x))
    at = lambda s, t: (cx + u.x * s + nn.x * t, cy + u.y * s + nn.y * t)
    pens = [at(s, t) for s, t in PENS]
    for q in pens:
        d.reserve(q[0], q[1], 2.6)
    fdeg = math.degrees(opposite(h, "favos"))
    combs = [tuple(fav["pos"])] + [P(fav["pos"], COMB_D, fdeg + 90.0 * k) for k in range(4)]
    cdeg = math.degrees(opposite(h, "cratera"))
    lobes = [P(cra["pos"], LOBE_D, cdeg + 180.0 + 120.0 * k) for k in range(3)]
    for q in lobes:
        d.reserve(q[0], q[1], 3.0)
    _hive_common(z, d, h, T, halls, edges, ctx)
    # ---- o Campo Tomado: sítio de 40 x 30 m; sulcos de arado, 4 currais nas paredes, celeiro tomado ----
    name = "campo"
    tones = T[name]
    L2, W2 = sh["len"] * 0.5, sh["w"] * 0.5
    arot = along(u.x, u.y)
    for t in range(-12, 13, 3):                                # sulcos: riscos escuros do próprio chão, abertos nos currais e no miolo
        for s0, s1 in ((-L2 + 4.0, -5.0), (5.0, L2 - 4.0)):
            if abs(abs(t) - 9) < 2:
                s0, s1 = (s0, -15.5) if s0 < 0 else (15.5, s1)
            if abs(s1 - s0) > 2.0:
                d.strip("sulco", tones[1], [Vector(at(s0, t)), Vector(at((s0 + s1) * 0.5, t + rnd.uniform(-0.3, 0.3))), Vector(at(s1, t))], 0.5, 0.0222, 0.3)
    d.blob("campo_miolo", tones[1], (cx, cy), 3.2, 0.0226, 0.2, 20)
    straw = d.m("patch_palha_sitio", STRAW)
    for k, (s, t) in enumerate(PENS):
        sd = 1 if t > 0 else -1
        q = at(s, t)
        d.blob("curral", tones[1], q, 2.4, rd.Y_PAD, 0.1, 18)
        d.blob("curral", straw, q, 1.5, rd.Y_PAD + 0.0003, 0.3, 12)
        for e in (-1, 1):                                      # curral: duas cercas do pouso até a parede e o cocho no fundo
            d.fence_run(at(s + e * 3.4, sd * (abs(t) + 1.4)), at(s + e * 3.4, sd * (W2 + 0.3)), 1.1, color=a5.WOOD_D)
            d.solid(*at(s + e * 3.4, sd * (W2 - 1.4)), 0.5, 3.4, 1.1, arot)
        d.box("curral_cocho", d.m("sitio_madeira", a5.WOOD_D), at(s, sd * (W2 - 0.2)), (3.0, 0.6, 0.8), arot, 0.0)
        af.cocoon(d, at(s + 1.6, sd * (W2 + 0.3)), 1.2, sac=k % 2 == 0, lean=8.0 * sd)
    for sd in (-1, 1):                                         # paredes compridas: celeiro (norte) / silo de casulos (sul), cercas e luz
        p = at(0.0, sd * (W2 + 1.6))
        if sd > 0:
            d.box("celeiro", d.m("sitio_madeira", a5.WOOD_D), p, (9.0, 3.4, 2.4), arot, 0.0)
            d.box("celeiro", d.m("sitio_telhado", (0.42, 0.33, 0.27)), at(0.0, sd * (W2 + 1.0)), (9.8, 0.3, 2.8), arot, 3.4, tilt=(0, 16))
            d.box("celeiro", d.m("sitio_vao", (0.2, 0.17, 0.14)), at(0.0, sd * (W2 + 0.38)), (2.6, 2.6, 0.1), arot, 0.0)
            af.cocoons(d, at(-3.4, sd * (W2 + 0.2)), 3, 1.0, 1.0)
        else:
            af.cocoons(d, p, 5, 2.2, 1.5)
            for k in range(3):
                d.rock("silo", d.m("glow_bolsa_ambar", af.SAC_GLOW), at(-1.2 + 1.2 * k, sd * (W2 + 1.0)), 0.3, 2.2 + 0.3 * k, 0.95)
        for s in (-L2 + 2.5, -5.5, 5.5, L2 - 2.5):
            q = at(s, sd * (W2 - 0.7))
            hv.sac_stalk(d, q, 2.6, math.degrees(math.atan2(-sd * nn.y, -sd * nn.x)), s=1.2)
            d.solid(q[0], q[1], 0.5, 0.5, 2.0)
        for s in (-L2 + 6.0, L2 - 6.0):
            af.rib(d, at(s, sd * (W2 + 0.5)), along(-sd * nn.x, -sd * nn.y), 3.4, 2.2, r0=0.26)
    clear = 12.0
    b = campo["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], campo, clear, hall=name, pens=[list(q) for q in pens], arena={"len": sh["len"], "w": sh["w"], "deg": sh["deg"]},
                       note="Primeiro Tomado: sitio de 40 x 30 m (eixo `arena.deg`); `pens` = 4 currais ABSOLUTOS (2 por lado), a boca de cada um a 9 m do eixo; cercas so por fora dos pousos"))
    arenas[name] = _arena(campo, clear, pens=[list(q) for q in pens], shape=dict(sh))
    # ---- o Salão dos Favos: 5 placas de âmbar fosco (centro + 4 a 11 m), favos de cera na parede ----
    name = "favos"
    x, y = fav["pos"]
    r = fav["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    wax, wax_d = d.m("patch_favo_cera", WAX), d.m("patch_favo_cera_e", WAX_D)
    h.rings(name, tones, (0.74, 0.92), y=hv.RING_Y, w=0.24)
    for i in range(46):                                        # ladrilho de alvéolos no chão (só o tom escuro do próprio chão)
        q = P((x, y), rnd.uniform(3.0, r * 0.86), rnd.uniform(0, 360))
        if all(math.dist(q, c) > COMB_R + 1.4 for c in combs):
            _hex(d, "alveolo", tones[1], q, rnd.uniform(0.8, 1.3), 0.0224, 30.0)
    for k, q in enumerate(combs):
        _hex(d, "placa_ambar", tones[1], q, COMB_R + 0.4, rd.Y_PAD, fdeg)
        _hex(d, "placa_ambar", wax, q, COMB_R, rd.Y_PAD + 0.0004, fdeg)
        for j in range(6):
            _hex(d, "placa_ambar", wax_d, P(q, COMB_R * 0.56, fdeg + 30.0 + 60.0 * j), COMB_R * 0.24, rd.Y_PAD + 0.0008, fdeg)
        _hex(d, "placa_ambar", wax_d, q, COMB_R * 0.24, rd.Y_PAD + 0.0008, fdeg)
        d.reserve(q[0], q[1], COMB_R + 0.5)
    cera, cera_d = d.m("favo_cera", WAX), d.m("favo_cera_e", WAX_D)
    for j, (p, a) in enumerate(h.rim(name, 30, 1.0, 1.05, 0.4)):   # favos na parede: prismas de 6 lados em cacho
        for i in range(3):
            q = P(p, 0.75 * (i > 0), math.degrees(a) + 90.0 + 180.0 * i)
            hh = rnd.uniform(1.4, 3.6)
            d.cyl("favo", cera if (i + j) % 2 else cera_d, q, 0.72, 0.72, hh, 0.0, 6, 30.0)
            if (i + j) % 4 == 0:
                d.rock("favo", d.m("glow_bolsa_ambar", af.SAC_GLOW), q, 0.34, hh - 0.1, 0.8)
    dgh._back_ribs(d, (x, y), r, fdeg, 3, 5.6)
    _hive_lights(d, h, name, fav, 8, ctx)
    b = fav["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], fav, clear, hall=name, combs=[list(q) for q in combs], comb_r=COMB_R,
                       note="Guardia dos Favos: `combs` = 5 placas de ambar fosco (r 4): centro + 4 a 11 m; so tinta, nada colide"))
    arenas[name] = _arena(fav, clear, combs=[list(q) for q in combs], comb_r=COMB_R)
    # ---- a Cratera Funda: degraus pintados para o miolo, 3 pousos dos lobos, placas de rocha na parede ----
    name = "cratera"
    x, y = cra["pos"]
    r = cra["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    for i, (f, k) in enumerate(((0.8, 0.96), (0.56, 0.91), (0.32, 0.87))):
        d.blob("cratera_degrau", d.m("patch_cratera_%d" % i, tuple(c * k for c in cra["floor"])), (x, y), r * f, 0.0222 + 0.0003 * i, 0.06, 40)
    h.rings(name, tones, (0.32, 0.56, 0.8), y=hv.RING_Y + 0.0002, w=0.22)
    for q in lobes:
        dgh._node_pad(d, q, tones, 2.8)
    side_m, top_m = d.m("cratera_rocha_e", tuple(c * 0.62 for c in cra["floor"])), d.m("cratera_rocha", tuple(c * 0.86 for c in cra["floor"]))
    for (p, a) in h.rim(name, 16, 0.94, 0.99, 0.45):
        if not _near_portal(p, ctx) and h.put(p, 1.6):
            d.slab("cratera_borda", side_m, top_m, p, rnd.uniform(1.3, 2.0), rnd.uniform(0.5, 1.0), rot=rnd.uniform(0, 180))
            d.solid(p[0], p[1], 2.4, 2.4, 1.2)
    _flank_ribs(d, (x, y), r, cdeg, 4, 6.2)
    _hive_lights(d, h, name, cra, 8, ctx)
    b = cra["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], cra, clear, hall=name, lobes=[list(q) for q in lobes],
                       note="Coro Faminto: `lobes` = 3 pousos dos lobos (120 graus, a 10 m; o 1o do lado da boca); portal da ala 3 no fundo"))
    arenas[name] = _arena(cra, clear, lobes=[list(q) for q in lobes])
    d.flush()
    return {"hints": hints, "arenas": arenas, "creep": True}


# ----------------------------------------------------------------------------------------------------------------
# R3: o Trono
# ----------------------------------------------------------------------------------------------------------------
def _st(d):
    return d.m("trono_pedra_%d" % int(th.STONE_D[0] * 100), th.STONE_D), d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D)


def bronze_door(d, pos, out, s=1.0):
    """Porta de bronze atrás de um portal: batentes de pedra com capitel, verga, as duas folhas fechadas e o selo do Tributo
    no alto. Só desenho (fica na parede, atrás do portal)."""
    out = Vector(out)
    c = Vector(pos) + out * 2.6
    cc = (c.x, c.y)
    rot = along(-out.y, out.x)
    st, cap = _st(d)
    for k in (-1, 1):
        q = loc(cc, rot, k * 2.3 * s, 0.0)
        d.box("porta_bronze", st, q, (0.9, 4.2 * s, 0.9), rot, 0.0)
        d.box("porta_bronze", cap, q, (1.2, 0.24, 1.2), rot, 4.2 * s)
        q2 = loc(cc, rot, k * 3.5 * s, 0.0)
        th.brazier_post(d, (q2[0] - out.x * 1.4, q2[1] - out.y * 1.4), 1.6, 1.1)
    d.box("porta_bronze", st, cc, (5.5 * s, 0.7, 0.9), rot, 4.2 * s + 0.24)
    d.box("porta_bronze", cap, cc, (5.8 * s, 0.2, 1.1), rot, 4.2 * s + 0.94)
    d.box("porta_bronze", d.m("porta_bronze_folha", a5.BRONZE_D), cc, (3.7 * s, 4.1 * s, 0.16), rot, 0.05)
    d.box("porta_bronze", d.m("porta_bronze_vao", (0.17, 0.15, 0.14)), cc, (0.14, 4.0 * s, 0.2), rot, 0.05)
    for yy in (1.2, 2.9):
        d.box("porta_bronze", d.m("porta_bronze_cinta", a5.BRASS), cc, (3.7 * s, 0.16, 0.2), rot, yy * s)
    a5.tribute_sigil(d, "porta_bronze", cc, 1.0 * s, 4.2 * s + 2.0, rot, a5.BRASS)
    d.reserve(pos[0], pos[1], 3.5)


def _banners(d, h, name, n, ctx, hh=4.4):
    for j, (p, a) in enumerate(h.rim(name, n, 1.02, 1.04, 0.5)):
        if not _near_portal(p, ctx, 7.5):
            th.banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH, h=hh)


def _slabs(d, name, room, tone):
    """Lajes de bronze em fiadas concêntricas (o piso do Trono Rubro): só o tom ESCURO do chão em lajes alternadas."""
    x, y = room["pos"]
    r = room["r"]
    rings = max(3, int(r / 3.0))
    for i in range(1, rings + 1):
        r1_ = r * 0.9 * i / rings
        r0 = r1_ - r * 0.9 / rings
        rm, w = (r0 + r1_) * 0.5, (r1_ - r0) - 0.14
        n = max(4, int(math.tau * rm / 4.2)) // 2 * 2
        for j in range(0, n, 2):
            a0 = math.tau * (j + 0.5 * (i % 2)) / n + 0.02
            a1 = a0 + math.tau / n - 0.04
            k = max(3, int((a1 - a0) * rm / 1.2))
            pts = [Vector((x + math.cos(a0 + (a1 - a0) * q / k) * rm, y + math.sin(a0 + (a1 - a0) * q / k) * rm)) for q in range(k + 1)]
            d.strip(name, tone, pts, w, 0.0222 + (i % 2) * 0.0004, 0.0)


def _shell(z, d, h, T, name, room, rings, ctx, lights=8, banners=10, stands=True):
    """O que toda arena do Trono tem: lajes, anéis em tons do chão, arquibancada na parede (sem colisor), braseiros e
    estandartes; tudo aberto no rumo do portal (se o salão tem um)."""
    x, y = room["pos"]
    skip = None
    for q in (ctx["next"], ctx["back"]):
        v = Vector(q) - Vector((x, y))
        if v.length < room["r"] + 1.0:
            skip = (math.atan2(v.y, v.x), 0.44)
    _slabs(d, name, room, T[name][1])
    h.rings(name, T[name], rings, y=a3.RING_Y, w=0.28)
    if stands:
        th.stands(z, d, h, name, room, rows=((0.93, 0.6), (0.99, 1.2)), gap=0.42, solid=False, skip=skip)
    if lights:
        th._lights(d, h, name, room, lights, 0.9, 0.92, skip=skip)
    _banners(d, h, name, banners, ctx, 5.2)


def _throne_common(z, d, h, T, halls, edges, ctx):
    """O que toda ala do Trono tem: porta de pedra e bronze nos vãos que a sim fecha, porta de bronze atrás de cada portal,
    pilastras na parede, braseiros/estandartes/espadas na beira dos corredores, salões de bando com tema."""
    rnd = d.rnd
    for q in ctx["packs"]:
        d.reserve(q[0], q[1], 5.5)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        dd.door_gate(z, d, pos, t, width, T[near][1])
    bronze_door(d, ctx["back"], ctx["out"])
    bronze_door(d, ctx["next"], ctx["out2"], 1.15)
    d.reserve(ctx["entry"][0], ctx["entry"][1], 2.5)
    for name, room in halls.items():
        big = room["role"] in ("boss", "final")
        stains(d, h, name, room, int(room["r"] * (0.4 if big else 0.9)), "laje", 0.06, 0.8, 2.0)
        for (p, a) in th.wall_pts(h, name, int(room["r"] * (0.6 if big else 0.9))):
            if not _near_portal(p, ctx):
                th.pilaster(d, p, a, rnd.uniform(2.6, 3.2))
    keep = [Vector(q[0]) for q in ctx["doors"]]

    def side(q, ang):
        if not _clear_of(q, keep, ctx["packs"], halls):
            return
        k = rnd.random()
        if k < 0.3:
            th.brazier_post(d, q, rnd.uniform(1.3, 1.6), 0.9)
        elif k < 0.6:
            d.flag(q, a5.VOTIVE_RUST if rnd.random() < 0.6 else a5.VOTIVE_CLOTH, h=3.8, rot=math.degrees(-ang), tatter=True, w=1.0, drop=1.8, pole=a5.IRON_D)
        elif k < 0.85:
            a5.sword(d, "corredor", q, rnd.uniform(1.0, 1.4), 14.0, rnd.uniform(0, 360), rnd.uniform(0, 180), blade=a5.IRON, guard=a5.BRONZE_D)
        else:
            d.cyl("corredor", d.m("oferta_escudo_1", a5.BRONZE_D), q, 0.42, 0.36, 0.08, 0.02, 7, 0.0, tilt=(8, 5))
    h.corridor(side, every=3.2)
    ent = ctx["entry_hall"]
    th._lights(d, h, ent, halls[ent], 4, 0.8, 0.86)
    _banners(d, h, ent, 6, ctx)
    h.rings(ent, T[ent], (0.6,), y=a3.RING_Y, w=0.24)
    for name, theme in ctx["themes"].items():
        room = halls[name]
        if theme == "celas":
            dd._cells(z, d, h, name, room)
        elif theme == "arsenal":
            dd._arsenal(z, d, h, name, room)
        elif theme == "canil":
            dd._kennel(z, d, h, name, room)
        elif theme == "forja":
            dd._forge(z, d, h, name, room)
        elif theme == "altares":                               # galeria de ofertas: fuligem, escudos e lâminas em volta, estandartes
            for k, deg in enumerate(th._far_angles(h, name, 2, 15.0, 80.0)):
                q = P(room["pos"], room["r"] * 0.62, deg)
                if h.put(q, 2.0):
                    th.altar_ground(d, q, room["floor"], k0=k)
            dd._banners(d, h, name, 8)
            th._lights(d, h, name, room, 4, 0.8, 0.86)


def _socket(d, q, tones, k=0):
    """Base de estandarte / pouso de peça: laje escura com aro de bronze BAIXO (6 cm: anda-se por cima, sem colisor)."""
    d.blob("base_estandarte", tones[1], q, 2.0, rd.Y_PAD, 0.03, 20)
    d.blob("base_estandarte", tones[0], q, 1.2, rd.Y_PAD + 0.0003, 0.03, 16)
    d.cyl("base_estandarte", d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), q, 0.5, 0.42, 0.06, 0.0, 8, 22.5 * k, cap=False)


def patio(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1831)
    rnd = d.rnd
    hints, arenas = [], {}
    pat, qua, pra = halls["patio"], halls["quartel"], halls["praca"]
    spots = [b["pos"] for b in pat["bosses"]]
    stds = rd.rel(pra, STANDARDS)
    for q in spots + stds:
        d.reserve(q[0], q[1], 2.6)
    _throne_common(z, d, h, T, halls, edges, ctx)
    # ---- o Pátio: os Três Juramentados, um por pouso; as três pedras de juramento no fundo ----
    name = "patio"
    x, y = pat["pos"]
    r = pat["r"]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    bdeg = math.degrees(back)
    tones = T[name]
    _shell(z, d, h, T, name, pat, (0.2, 0.62, 0.8), ctx, lights=10, banners=12)
    d.arc("juramento", tones[1], (x, y), 3.4, 0.0, math.tau, 0.3, rd.Y_PAD, 0.05, 1.2)
    for q in spots:
        v = Vector(q) - Vector((x, y))
        d.strip("juramento", tones[1], [Vector((x, y)) + v * 0.4, Vector((x, y)) + v * 0.6, Vector((x, y)) + v * 0.78], 0.3, rd.Y_PAD, 0.0)
    rd.pads(d, tones, [tuple(q) for q in spots], 2.0)
    st, cap = _st(d)
    for k, da in enumerate((-0.24, 0.0, 0.24)):                # três pedras de juramento (uma por povo) na parede do fundo
        q = P((x, y), r * 1.04, math.degrees(back + da))
        rot = wtang(back + da)
        hh = 4.4 if k == 1 else 3.6
        d.box("pedra_juramento", st, q, (2.2, hh, 1.2), rot, 0.0)
        d.box("pedra_juramento", cap, q, (2.5, 0.26, 1.4), rot, hh)
        d.box("pedra_juramento", d.m("pano_juramento_%d" % k, (a5.VOTIVE_RUST, a5.VOTIVE_CLOTH, a5.BRONZE)[k]), loc(q, rot, 0.0, 0.64), (1.3, hh * 0.6, 0.06), rot, hh * 0.3)
    for b in pat["bosses"]:
        hints.append(_hint(b["id"], b["pos"], pat, clear, hall=name, center=[x, y], council=[list(q) for q in spots],
                           note="Os Tres Juramentados: 3 chefes, um por pouso (`council`: 120 graus, a 9 m do centro `center`); pedras de juramento na parede do fundo"))
    arenas[name] = _arena(pat, clear, council=[list(q) for q in spots])
    # ---- o Quartel: o Bruto Coroado; catres e cabides na parede (por fora do raio livre) ----
    name = "quartel"
    x, y = qua["pos"]
    r = qua["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    _shell(z, d, h, T, name, qua, (0.5, 0.82), ctx, lights=6, banners=6, stands=False)
    d.arc("quartel_roda", tones[1], (x, y), 5.0, 0.0, math.tau, 0.3, rd.Y_PAD, 0.1, 1.2)
    wood, cloth = d.m("sitio_madeira", a5.WOOD_D), d.m("catre_pano", a5.VOTIVE_CLOTH)
    for j, (p, a) in enumerate(h.rim(name, 12, 0.93, 0.95, 0.5)):
        if not h.put(p, 1.4):
            continue
        rot = wtang(a)
        if j % 3 == 0:
            d.weapon_rack(p, rot, g="arsenal")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, rot)
        elif j % 3 == 1:
            d.box("catre", wood, p, (2.2, 0.5, 1.0), rot, 0.0)
            d.box("catre", cloth, p, (2.0, 0.12, 0.9), rot, 0.5)
            a5.solid_box(z, d, p[0], p[1], 2.2, 1.0, 0.9, rot)
        else:
            d.drill_post(p, rot, g="arsenal", shield=a5.BRONZE_D)
            d.solid(p[0], p[1], 1.0, 1.0, 1.8)
    b = qua["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], qua, clear, hall=name, tribute_arena=True,
                       note="Bruto Coroado: sem pontos fixos (corrida de dano; death_atk por queda). Catres e cabides so na parede, fora de clear_r"))
    arenas[name] = _arena(qua, clear)
    # ---- a Praça dos Estandartes: 4 bases de estandarte; mastros altos na parede ----
    name = "praca"
    x, y = pra["pos"]
    r = pra["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    _shell(z, d, h, T, name, pra, (0.36, 0.86), ctx, lights=8, banners=0)
    th.seams(d, (x, y), r, tones[0])
    for k, q in enumerate(stds):
        _socket(d, q, tones, k)
    for j, (p, a) in enumerate(h.rim(name, 14, 1.02, 1.04, 0.5)):
        if not _near_portal(p, ctx, 7.5):
            th.banner(d, p, a, a5.VOTIVE_RUST if j % 3 else a5.VOTIVE_CLOTH, h=6.4, w=1.5, drop=3.2)
    b = pra["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], pra, clear, hall=name, standards=[list(q) for q in stds], tribute_arena=True,
                       note="Porta-Estandarte: `standards` = 4 bases (laje + aro de bronze de 6 cm, sem colisor) onde nascem os sworn_standard; portal da ala 2 no fundo"))
    arenas[name] = _arena(pra, clear, standards=[list(q) for q in stds])
    th._finish(z, d)
    return {"hints": hints, "arenas": arenas}


def forjas(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1847)
    rnd = d.rnd
    hints, arenas = [], {}
    forn, pes, cad = halls["fornalha"], halls["pesagem"], halls["cadafalso"]
    sdeg = _quad(h, "fornalha")
    spouts = [P(forn["pos"], SPOUT_D, sdeg + 90.0 * k) for k in range(4)]
    pdeg = math.degrees(opposite(h, "pesagem"))
    pans = [P(pes["pos"], PAN_D, pdeg + 90.0), P(pes["pos"], PAN_D, pdeg - 90.0)]
    pans_alt = [P(pes["pos"], PAN_D, pdeg + 180.0), P(pes["pos"], PAN_D, pdeg)]
    gates = rd.rel(cad, EXEC_GATES)
    for q in spouts + gates:
        d.reserve(q[0], q[1], 2.4)
    for q in pans + pans_alt:
        d.reserve(q[0], q[1], PAN_R + 0.4)
    _throne_common(z, d, h, T, halls, edges, ctx)
    st, cap = _st(d)
    # ---- a Fornalha Viva: 4 bicas de bronze na parede; a escória corre plana da bica até o ponto (r 12) ----
    name = "fornalha"
    x, y = forn["pos"]
    r = forn["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    _shell(z, d, h, T, name, forn, (0.34, 0.9), ctx, lights=0, banners=6, stands=False)
    d.blob("fornalha_miolo", tones[1], (x, y), 3.6, rd.Y_PAD, 0.03, 24)
    lava, crust = d.m("glow_lava", a5.SLAG), d.m("patch_escoria_borda", a5.SLAG_CRUST)
    for k, q in enumerate(spouts):
        deg = sdeg + 90.0 * k
        a = math.radians(deg)
        d.strip("calha", tones[1], [Vector(P((x, y), 4.0, deg)), Vector(P((x, y), 8.0, deg)), Vector(q)], 1.6, rd.Y_PAD - 0.0004, 0.0)      # a calha até o miolo: tom do chão
        d.strip("bica_escoria", crust, [Vector(P((x, y), SPOUT_D - 0.9, deg)), Vector(P((x, y), r * 0.84, deg)), Vector(P((x, y), r * 0.99, deg))], 1.7, th.Y_SLAG - 0.0008, 0.1)
        d.strip("bica_escoria", lava, [Vector(P((x, y), SPOUT_D, deg)), Vector(P((x, y), r * 0.84, deg)), Vector(P((x, y), r * 0.99, deg))], 0.8, th.Y_SLAG, 0.15)
        d.blob("bica_escoria", crust, q, 1.5, th.Y_SLAG - 0.0008, 0.1, 16)
        d.blob("bica_escoria", lava, q, 0.9, th.Y_SLAG, 0.15, 12)
        w = P((x, y), r * 1.05, deg)                           # a bica: corpo de fornalha na parede com o bico de bronze
        rot = wtang(a)
        d.box("bica", d.m("fornalha_corpo", a5.BASALT_D), w, (4.2, 3.6, 2.4), rot, 0.0)
        d.box("bica", d.m("fornalha_capelo_1", a5.BRASS), w, (4.6, 0.36, 2.8), rot, 3.6)
        d.box("bica", cap, loc(w, rot, 0.0, 1.5), (1.2, 0.5, 1.4), rot, 0.7, tilt=(0, -12))
        d.box("bica", d.m("glow_forja", a5.FORGE_GLOW), loc(w, rot, 0.0, 1.24), (2.0, 1.2, 0.1), rot, 1.5)
    for (p, a) in h.rim(name, 8, 0.93, 0.95, 0.5):
        if all(_adiff(a, math.radians(sdeg + 90.0 * k)) > 0.3 for k in range(4)) and h.put(p, 0.8):
            th.brazier_post(d, p, 1.5)
            d.solid(p[0], p[1], 0.9, 0.9, 2.0)
    b = forn["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], forn, clear, hall=name, spouts=[list(q) for q in spouts],
                       note="Fornalha Viva: `spouts` = 4 bicas (a 12 m); a faixa do golpe vai do ponto ate a casa do chefe. Escoria = glow_lava plana da parede ate o ponto (so tinta, anda-se por cima)"))
    arenas[name] = _arena(forn, clear, spouts=[list(q) for q in spouts])
    # ---- o Salão da Pesagem: 2 pratos (ilhas r 4,5) de um lado e do outro; 2 pousos alternativos; a balança na parede ----
    name = "pesagem"
    x, y = pes["pos"]
    r = pes["r"]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    tones = T[name]
    _shell(z, d, h, T, name, pes, (0.62, 0.9), ctx, lights=8, banners=8)
    d.strip("fiel", tones[1], [Vector(pans[0]), Vector((x, y)), Vector(pans[1])], 0.5, rd.Y_PAD - 0.0004, 0.0)             # o fiel da balança
    d.blob("fiel", tones[1], (x, y), 1.6, rd.Y_PAD, 0.02, 20)
    for q in pans:
        d.blob("prato", tones[1], q, PAN_R + 0.3, rd.Y_PAD, 0.0, 36)
        d.blob("prato", tones[0], q, PAN_R, rd.Y_PAD + 0.0004, 0.0, 36)
        d.arc("prato", tones[1], q, PAN_R * 0.62, 0.0, math.tau, 0.2, rd.Y_PAD + 0.0008, 0.0, 1.0)
        d.arc("prato", tones[1], q, PAN_R * 0.3, 0.0, math.tau, 0.2, rd.Y_PAD + 0.0008, 0.0, 1.0)
    for q in pans_alt:
        d.arc("prato_alt", tones[1], q, PAN_R, 0.0, math.tau, 0.3, rd.Y_PAD, 0.0, 1.0)
        d.arc("prato_alt", tones[1], q, PAN_R * 0.5, 0.0, math.tau, 0.2, rd.Y_PAD, 0.0, 1.0)
    kq = P((x, y), r * 1.05, pdeg)                             # a balança grande na parede do fundo
    rot = wtang(back)
    d.box("balanca", st, kq, (2.0, 6.4, 1.4), rot, 0.0)
    d.box("balanca", cap, loc(kq, rot, 0.0, 0.3), (11.0, 0.4, 0.5), rot, 6.0, tilt=(0, 0))
    for k in (-1, 1):
        pq = loc(kq, rot, k * 5.0, 0.3)
        d.cyl("balanca", d.m("grade_ferro", a5.IRON_D), pq, 0.05, 0.05, 2.6, 3.4, 4)
        d.cyl("balanca", d.m("balanca_prato", a5.BRASS), pq, 1.5, 1.1, 0.3, 3.1 if k < 0 else 3.5, 12)
    for j, (p, a) in enumerate(h.rim(name, 8, 0.93, 0.95, 0.5)):   # pesos de bronze na parede
        if _adiff(a, back) > 0.5 and h.put(p, 1.2):
            d.cyl("peso", cap, p, 0.7, 0.5, 0.9 + 0.3 * (j % 2), 0.0, 8)
            d.cyl("peso", d.m("balanca_prato", a5.BRASS), p, 0.2, 0.2, 0.3, 0.9 + 0.3 * (j % 2), 6)
            d.solid(p[0], p[1], 1.4, 1.4, 1.4)
    b = pes["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], pes, clear, hall=name, pans=[list(q) for q in pans], pans_alt=[list(q) for q in pans_alt], pan_r=PAN_R,
                       note="Balanca do Tributo: `pans` = 2 pratos (ilhas r 4,5, 12 m entre os centros, de um lado e do outro da entrada); `pans_alt` = os 2 pousos do outro eixo; so tinta"))
    arenas[name] = _arena(pes, clear, pans=[list(q) for q in pans], pans_alt=[list(q) for q in pans_alt], pan_r=PAN_R)
    # ---- o Cadafalso: aro do duelo, 2 portões dos Carrascos, o estrado e o cepo na parede ----
    name = "cadafalso"
    x, y = cad["pos"]
    r = cad["r"]
    clear = round(r * rd.CLEAR, 1)
    tones = T[name]
    _shell(z, d, h, T, name, cad, (0.5, 0.8), ctx, lights=8, banners=8)
    d.arc("desafio", tones[1], (x, y), 6.0, 0.0, math.tau, 0.3, rd.Y_PAD, 0.1, 1.2)
    rd.pads(d, tones, gates, 1.6)
    for q in gates:
        ang = math.atan2(q[1] - y, q[0] - x)
        th.grate(d, P((x, y), r * 0.99, math.degrees(ang)), wtang(ang), 3.4, 2.6)
    sdeg2 = th._far_angles(h, name, 1, 15.0, 80.0)[0]
    best = max((sdeg2 + k for k in (60.0, -60.0, 110.0, -110.0)),
               key=lambda g: min([math.dist(P((x, y), r, g), ctx["next"])] + [math.dist(P((x, y), r, g), q) for q in gates]))
    sq = P((x, y), r * 1.02, best)                             # o estrado do carrasco (na parede, longe do portal e dos portões)
    rot = wtang(math.radians(best))
    wood = d.m("sitio_madeira", a5.WOOD_D)
    d.box("estrado", wood, sq, (6.0, 1.1, 3.0), rot, 0.0)
    d.box("estrado", d.m("estrado_topo", a5.WOOD), sq, (6.2, 0.12, 3.2), rot, 1.1)
    d.cyl("estrado", d.m("cepo", (0.3, 0.24, 0.2)), loc(sq, rot, 0.0, 0.4), 0.5, 0.56, 0.6, 1.22, 8)
    a5.sword(d, "estrado", loc(sq, rot, 1.4, 0.3), 2.0, 10.0, best, 0.0, s=1.5, blade=a5.IRON, guard=a5.BRONZE_D)
    b = cad["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], cad, clear, hall=name, gates=[list(q) for q in gates], challenge_ring={"pos": [x, y], "r": 6.0}, tribute_arena=True,
                       note="Executor do Trono: `gates` = 2 portoes dos Carrascos (relativos de R3_HINT_FALLBACK); aro do duelo r 6; portal da ala 3 no fundo"))
    arenas[name] = _arena(cad, clear, gates=[list(q) for q in gates])
    th._finish(z, d)
    return {"hints": hints, "arenas": arenas}


DRESS = {"garganta": garganta, "favos": favos, "patio": patio, "forjas": forjas}


# ----------------------------------------------------------------------------------------------------------------
# Ala 3 das duas raides: o mapa de sempre + um salão novo antes da arena (ganchos do build_dungeons)
# ----------------------------------------------------------------------------------------------------------------
OLD_ROADS = ("corredor_0", "corredor_1")


def _wing3(z, rooms, edges, S):
    """Comum às duas alas 3: o acabamento de SEMPRE só com os salões/ligações/corredores de antes (mesmo sorteio), depois
    corredores novos, porta, bandos, blocos `dungeon` e `raid_wing`. `S` = a ficha da raide (W3)."""
    import build_dg60 as dg
    hall, final = S["hall"], S["final"]
    old_rooms = ("limiar", final, "chegada")
    roads = z.road_polys
    new_polys = [poly for k, poly in roads.items() if k not in OLD_ROADS]
    z.road_polys = {k: roads[k] for k in OLD_ROADS}
    S["old_dress"](z, {k: rooms[k] for k in old_rooms}, edges[:2],
                   skip=lambda p: any(poly_dist(Vector(p), poly) < 4.6 for poly in new_polys))      # a boca nova na chegada antiga
    z.road_polys = roads
    old_hint = z.data["boss_hint"]
    d, h, T = rd.begin(z, rooms, edges, S["seed"])
    rnd = d.rnd
    corridors, lens, polys = [], {}, {}
    for i, (a, b) in enumerate(edges):
        poly = list(z.road_polys["corredor_%d" % i])
        ca, cb = Vector(rooms[a]["pos"]), Vector(rooms[b]["pos"])
        if (poly[0] - ca).length > (poly[-1] - ca).length:
            poly.reverse()
        cp, ct = dg._choke(poly, ca, rooms[a]["r"], cb, rooms[b]["r"])
        mid = min(poly, key=lambda q: abs((q - ca).length - (q - cb).length))
        polys[dg._key(a, b)] = poly
        lens[frozenset((a, b))] = dg._poly_len(poly)
        corridors.append({"a": a, "b": b, "mid": [round(mid.x, 2), round(mid.y, 2)], "choke": [round(cp.x, 2), round(cp.y, 2), round(along(-ct.y, ct.x), 1)],
                          "len": round(dg._poly_len(poly), 1), "w": 6.75, "shortcut": False})
    gp, gt = _at_dist(polys[dg._key(hall, "chegada")], Vector(rooms[hall]["pos"]), rooms[hall]["r"] + 4.0)
    S["gate"](z, d, (gp.x, gp.y), (gt.x, gt.y), dg.DOOR_W, T[hall][1])
    gates = [{"id": "gate_1", "from": hall, "to": "chegada", "after_encounter": 1, "after_ids": [S["boss"]],
              "choke": [round(gp.x, 2), round(gp.y, 2), round(along(-gt.y, gt.x), 1), dg.DOOR_W]}]
    packs = []
    for n, (at, frac, mobs, notable) in enumerate(S["packs"], 1):
        at = at.replace("HALL", hall).replace("FINAL", final)
        if ">" in at:
            q = _at_frac(polys[at], frac)
            pos = (round(q.x, 2), round(q.y, 2))
        else:
            pos = tuple(round(v, 2) for v in rooms[at]["pos"])
        idx = []
        for mob, cnt in mobs + ([(notable, 1)] if notable else []):
            idx.append(len(z.data["spawners"]))
            z.spawner(mob, pos[0], pos[1], dg.PACK_R, cnt, dg.RESPAWN_NEVER)
        packs.append({"id": "p%02d" % n, "at": at, "pos": list(pos), "spawners": idx, "notable": bool(notable), "order": n})
        d.reserve(pos[0], pos[1], 5.5)
    sp = z.data["spawners"]
    find = lambda bid: next(i for i, s in enumerate(sp) if s["monster_id"] == bid)
    x, y = rooms[hall]["pos"]
    bosses = [{"order": 1, "encounter": 1, "hall": hall, "id": S["boss"], "spawner": find(S["boss"]), "pos": [round(x, 2), round(y, 2)]},
              {"order": 2, "encounter": 2, "hall": final, "id": S["final_boss"], "spawner": find(S["final_boss"]), "pos": [round(v, 2) for v in rooms[final]["pos"]]}]
    route = ["entrada", "a1", "a2", hall, "chegada", "limiar", final]
    roles = {"entrada": "entry", "a1": "trash", "a2": "trash", hall: "boss", "chegada": "trash", "limiar": "trash", final: "final"}
    walk = sum(lens[frozenset(e)] for e in zip(route, route[1:]))
    z.data["dungeon"] = {
        "halls": {n: [round(rooms[n]["pos"][0], 2), round(rooms[n]["pos"][1], 2), rooms[n]["r"], roles[n]] for n in route},
        "route": route, "edges": [list(e) for e in edges], "shortcuts": [], "gates": gates, "packs": packs, "bosses": bosses,
        "path_len_m": round(walk, 1), "path_len_one_wing_m": round(walk, 1), "corridors": corridors,
    }
    spawn = Vector(z.data["spawn"])
    ex = Vector(z.data["portals"][0]["pos"])
    S["door"](d, (ex.x, ex.y), tuple((ex - spawn).normalized()))
    d.reserve(spawn.x, spawn.y, 2.5)
    S["rooms"](z, d, h, T, {n: rooms[n] for n in ("entrada", "a1", "a2")}, ex)
    keep = [Vector(pk["pos"]) for pk in packs] + [gp]
    for poly in new_polys:                                      # beira dos corredores novos (a mesma regra do Halls.corridor)
        acc = 0.0
        for i in range(2, len(poly) - 2):
            acc += (poly[i] - poly[i - 1]).length
            if acc < 2.8:
                continue
            acc = 0.0
            t = (poly[i + 1] - poly[i - 1]).normalized()
            s = 1 if rnd.random() < 0.5 else -1
            q = poly[i] + Vector((-t.y, t.x)) * s * (6.75 * 0.5 - rnd.uniform(0.1, 0.5))
            if any((q - Vector(rm["pos"])).length < rm["r"] + 0.5 for rm in rooms.values()) or any((q - k).length < 6.0 for k in keep):
                continue
            S["side"](d, (q.x, q.y), math.atan2(t.y, t.x))
    hint, states = S["hall_dress"](z, d, h, T, rooms, hall)     # fecha o lote `d` e faz os lotes de estado
    z.data[S["hint_key"]] = hint                                # o `boss_hint` do mapa continua o dicionário do chefe final
    arenas = {
        hall: dict({k: v for k, v in hint.items() if k not in ("id", "note", "hall", "arena_r")}, r=rooms[hall]["r"], encounter=1, bosses=[S["boss"]]),
        final: dict({k: v for k, v in old_hint.items() if k not in ("id", "note", "arena_r", "name", "level")}, r=old_hint["arena_r"], encounter=2,
                    bosses=[S["final_boss"]]),
    }
    z.data["raid_wing"] = {
        "id": S["raid"], "wing": 3, "name": S["name"], "prev": S["prev"], "next": "",
        "arrive": list(z.data["spawn"]), "arrive_back": list(z.data["spawn"]), "portals": {p["id"]: list(p["pos"]) for p in z.data["portals"]},
        "arenas": arenas, "gates": gates, "floor_states": states,
    }
    print("raid %s (ala 3): chegada" % S["raid"], z.data["spawn"], hall, rooms[hall]["pos"], "porta", gates[0]["choke"], "bandos", [(p["at"], p["pos"]) for p in packs],
          "caminho", round(walk, 1))


def _mark_piles(z, piles, mark):
    for q in piles:                                            # colisor baixo de estágio: só vale com a marca
        z.data["obstacles"].append({"kind": "pillar", "pos": [round(q[0], 2), round(q[1], 2)], "size": [2.2, 1.0, 2.2], "rot": 0.0,
                                    "visible": False, "mark": mark})


# ---- R2: a Câmara da Crisálida ----
def _hive_rooms(z, d, h, T, rooms, ex):
    """Entrada e os 2 salões de bando da ala 3: a linguagem do Coração (escamas de quitina fosca + borda de pétalas)."""
    rnd = d.rnd
    for name, rm in rooms.items():
        for i in range(int(rm["r"] * 1.5)):
            q = P(rm["pos"], rnd.uniform(0.5, rm["r"] * 0.86), rnd.uniform(0, 360))
            d.blob(name, T[name][i % 2], q, rnd.uniform(1.0, 2.2), 0.0222 + (i % 2) * 0.0004, 0.1, rnd.randint(6, 7), sx=rnd.uniform(1.0, 1.4), rot=rnd.uniform(0, 180))
        for j, (p, a) in enumerate(h.rim(name, int(rm["r"] * 1.8), 1.0, 1.04, 0.36)):
            if (Vector(p) - ex).length > 6.5:
                hv.plate(d, p, a, rnd.uniform(1.8, 2.6), j)
        for j, (p, a) in enumerate(h.rim(name, int(rm["r"] * 1.2), 1.1, 1.16, 0.3)):
            if (Vector(p) - ex).length > 6.5:
                hv.plate(d, p, a, rnd.uniform(2.8, 3.8), j + 1, 30.0)
        for (p, a) in h.rim(name, 5, 0.86, 0.92, 0.6):
            if (Vector(p) - ex).length > 5.0 and h.put(p, 0.6):
                hv.sac_stalk(d, p, 2.2, math.degrees(a) + 180.0)
                d.solid(p[0], p[1], 0.5, 0.5, 2.0)


def _hive_side(d, q, ang):
    if d.rnd.random() < 0.5:
        hv.sac_stalk(d, q, d.rnd.uniform(1.8, 2.4), math.degrees(ang) + 90.0)
    else:
        af.cocoon(d, q, d.rnd.uniform(0.7, 1.1), sac=False, lean=d.rnd.uniform(-10, 10))


def _chrysalis_hall(z, d, h, T, rooms, name):
    rnd = d.rnd
    room = rooms[name]
    x, y = room["pos"]
    r = room["r"]
    tones = T[name]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    bdeg = math.degrees(back)
    ms = h.mouths(name)
    rdeg = _quad(h, name)
    roots = [P((x, y), ROOT_D, rdeg + 90.0 * k) for k in range(4)]
    for q in roots:
        d.reserve(q[0], q[1], 3.0)
    for i in range(int(r * 1.5)):                               # escamas de quitina fosca (como a arena do Coração)
        q = P((x, y), rnd.uniform(0.5, r * 0.86), rnd.uniform(0, 360))
        d.blob(name, tones[i % 2], q, rnd.uniform(1.0, 2.2), 0.0222 + (i % 2) * 0.0004, 0.1, rnd.randint(6, 7), sx=rnd.uniform(1.0, 1.4), rot=rnd.uniform(0, 180))
    h.rings(name, tones, (0.3, 0.6, 0.9), y=hv.RING_Y, w=0.3)
    d.blob("berco", tones[1], (x, y), 3.6, 0.0232, 0.05, 24)   # o berço da crisálida (o chefe nasce aqui)
    d.blob("berco", tones[0], (x, y), 2.4, 0.0235, 0.05, 18)
    for q in roots:                                            # as 4 raízes: pouso + a raiz pintada do berço até a parede
        v = (Vector(q) - Vector((x, y))).normalized()
        nrm = Vector((-v.y, v.x))
        d.strip("raiz_crisalida", tones[1], [Vector((x, y)) + v * 3.4, Vector((x, y)) + v * 6.5 + nrm * 0.8, Vector(q), Vector((x, y)) + v * 14.0 - nrm * 0.9, Vector((x, y)) + v * r * 0.94],
                0.7, hv.Y_VEIN + 0.0003, 0.3)
        dgh._node_pad(d, q, tones, 2.6)
    for j, (p, a) in enumerate(h.rim(name, int(r * 1.8), 1.0, 1.04, 0.36)):
        hv.plate(d, p, a, rnd.uniform(1.8, 2.6), j)
    for j, (p, a) in enumerate(h.rim(name, int(r * 1.2), 1.1, 1.16, 0.3)):
        hv.plate(d, p, a, rnd.uniform(2.8, 3.8), j + 1, 30.0)
    dgh._back_ribs(d, (x, y), r, bdeg, 4, 6.2)
    for (p, a) in h.rim(name, 10, 0.95, 0.98, 0.6):
        if h.put(p, 0.5):
            hv.sac_stalk(d, p, 2.8, math.degrees(a) + 180.0, s=1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    d.flush()
    # Estado 1 (no_mark): o casulo fechado = 8 amarras de seda do alto da crisálida até âncoras no chão (r 13,5), sem colisor.
    # Estado 2 (mark): a casca abriu = amarras partidas, lascas de casca no chão (tinta fosca) e montes de casca de pé com
    # colisor BAIXO de estágio (r 14,2), por fora das raízes. Lotes com `tag` são só desenho.
    d1 = Dress(z, S_HIVE["seed"] + 6, tag=CHRYS_TAGS[0])
    d2 = Dress(z, S_HIVE["seed"] + 10, tag=CHRYS_TAGS[1])
    silk = lambda dx: dx.m("casulo", af.COCOON)
    for k in range(8):
        ang = bdeg + 22.5 + 45.0 * k
        q = P((x, y), 13.5, ang)
        m3 = P((x, y), 7.0, ang)
        d1.tube("amarra", silk(d1), [(x, 4.6, y), (m3[0], 2.6, m3[1]), (q[0], 0.0, q[1])], 0.1, 0.06, 4)
        d1.rock("amarra", silk(d1), q, 0.5, 0.0, 0.7)
        d2.tube("amarra_partida", silk(d2), [(q[0], 0.0, q[1]), ((q[0] * 3 + m3[0]) / 4, 0.9, (q[1] * 3 + m3[1]) / 4), ((q[0] + m3[0]) / 2, 0.2, (q[1] + m3[1]) / 2)], 0.09, 0.03, 4)
        d2.rock("amarra_partida", silk(d2), q, 0.5, 0.0, 0.7)
    piles, husk, husk_d = [], d2.m("casca", HUSK), d2.m("casca_e", HUSK_D)
    rnd2 = d2.rnd
    for k in range(8):
        ang = bdeg + 45.0 * k
        if any(_adiff(math.radians(ang), m) < 0.32 for m in ms):
            continue
        q = P((x, y), 14.2, ang)
        if any(math.dist(q, s) < 3.6 for s in roots):
            continue
        for i in range(4):
            s = P(q, rnd2.uniform(0.0, 0.7), rnd2.uniform(0, 360))
            d2.cyl("casca_monte", husk if i % 2 else husk_d, s, rnd2.uniform(0.5, 0.8), 0.0, rnd2.uniform(0.7, 1.3), 0.0, 4, rnd2.uniform(0, 90), (rnd2.uniform(-24, 24), rnd2.uniform(-24, 24)))
        piles.append(q)
    fl, fl_d = d2.m("patch_casca", HUSK_D), d2.m("patch_casca_e", tuple(c * 0.84 for c in HUSK_D))
    for i in range(50):
        q = P((x, y), rnd2.uniform(3.6, r * 0.84), rnd2.uniform(0, 360))
        if any(math.dist(q, s) < 2.9 for s in roots):
            continue
        d2.blob("casca_chao", fl if i % 3 else fl_d, q, rnd2.uniform(0.3, 0.8), 0.0244 + (i % 2) * 0.0003, 0.4, 5, sx=rnd2.uniform(1.2, 2.2), rot=rnd2.uniform(0, 180))
    d1.flush()
    d2.flush()
    _mark_piles(z, piles, CHRYS_MARK)
    z.data["stage_tags"] = [{"tag": CHRYS_TAGS[0], "no_mark": CHRYS_MARK}, {"tag": CHRYS_TAGS[1], "mark": CHRYS_MARK}]
    hint = {"id": "boss_r2_chrysalis", "pos": [round(x, 2), round(y, 2)], "arena_r": r, "clear_r": clear, "hall": name,
            "chrysalis": [round(x, 2), round(y, 2)], "roots": _pts(roots), "shards": _pts(piles), "shard_r": 1.1, "mark": CHRYS_MARK, "risen": "boss_r2_moth",
            "note": "Crisalida do Coro: parada no centro (`chrysalis`); `roots` = 4 raizes a 10 m (pousos dos chrysalis_node); `shards` = montes de casca com colisor baixo so com a marca `mark` (a Mariposa); lotes det_casulo_fechado / det_casulo_aberto"}
    states = [{"hall": name, "mark": CHRYS_MARK, "tags": {"no_mark": CHRYS_TAGS[0], "mark": CHRYS_TAGS[1]},
               "note": "malhas det_<tag>_*: casulo_fechado (amarras de seda) some com a marca; casulo_aberto (casca partida) aparece com ela. Tambem em data['stage_tags']"}]
    return hint, states


W3_PACKS_HIVE = [("entrada>a1", 0.5, [("carapace_b3_chorus", 3)], None), ("a1", None, [("carapace_b3_chorus", 4)], None),
                 ("a1>a2", 0.5, [("sporecaster_b3_chorus", 3)], None), ("a2", None, [("carapace_b3_chorus", 3)], None),
                 ("a2>HALL", 0.4, [("sporecaster_b3_chorus", 4)], None),
                 ("HALL>chegada", 0.52, [("carapace_b3_chorus", 3)], "grand_synapse_b3_chorus"),
                 ("chegada", None, [("leaper_b3_chorus", 5)], None),
                 ("limiar>FINAL", 0.34, [("leaper_b3_chorus", 5)], None)]
S_HIVE = {"raid": "hive_heart", "name": "O Coração do Coro", "prev": "hive_heart_w2", "hall": "crisalida", "final": "coracao", "seed": 1861,
          "boss": "boss_r2_chrysalis", "final_boss": "boss_choir_heart", "hint_key": "boss_hint_chrysalis", "packs": W3_PACKS_HIVE,
          "old_dress": hv.heart, "gate": dgh.valve_gate, "door": maw_door, "rooms": _hive_rooms, "side": _hive_side, "hall_dress": _chrysalis_hall}


def hive_w3(z, rooms, edges):
    """Gancho do build_dungeons para o hive_heart: o acabamento de sempre e a ala 3 (Câmara da Crisálida)."""
    _wing3(z, rooms, edges, S_HIVE)      # creep_hint fica o de sempre (só o Coração): a sim não lê `rooms`, a Câmara não tem nó


# ---- R3: o Salão das Oferendas ----
def _throne_rooms(z, d, h, T, rooms, ex):
    """Entrada e os 2 salões de bando da ala 3: lajes de bronze e pilastras, como a antessala do Trono."""
    rnd = d.rnd
    for name, rm in rooms.items():
        _slabs(d, name, rm, T[name][1])
        for j, (p, a) in enumerate(th.wall_pts(h, name, int(rm["r"] * 0.8), 1.4, 0.4)):
            if (Vector(p) - ex).length > 6.5:
                th.pilaster(d, p, a, rnd.uniform(3.0, 3.8), cap=a5.BRASS if j % 2 else a5.BRONZE_D)
        for (p, a) in h.rim(name, 5, 0.86, 0.92, 0.6):
            if (Vector(p) - ex).length > 5.0 and h.put(p, 0.6):
                th.brazier_post(d, p, 1.5)
                d.solid(p[0], p[1], 0.9, 0.9, 2.0)


def _throne_side(d, q, ang):
    if d.rnd.random() < 0.5:
        th.brazier_post(d, q, d.rnd.uniform(1.3, 1.6), 0.9)
    else:
        a5.sword(d, "corredor", q, d.rnd.uniform(1.2, 1.7), 12.0, d.rnd.uniform(0, 360), d.rnd.uniform(0, 180), blade=a5.BRONZE, guard=a5.BRASS, s=1.3)


def _offering_hall(z, d, h, T, rooms, name):
    rnd = d.rnd
    room = rooms[name]
    x, y = room["pos"]
    r = room["r"]
    tones = T[name]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    bdeg = math.degrees(back)
    altars = [P((x, y), ALTAR_D, bdeg + 90.0 * k) for k in range(4)]
    trenches = [P((x, y), TRENCH_D, bdeg + 45.0 + 90.0 * k) for k in range(4)]
    retreat = P((x, y), RETREAT_D, bdeg)
    for q in altars + [retreat]:
        d.reserve(q[0], q[1], 3.0)
    _slabs(d, name, room, tones[1])
    h.rings(name, tones, (0.3, 0.6, 0.9), y=th.RING_Y, w=0.3)
    d.blob("oferendas_miolo", tones[1], (x, y), 3.2, th.Y_PAD, 0.03, 24)
    d.arc("oferendas_miolo", tones[0], (x, y), 3.6, 0.0, math.tau, 0.3, th.Y_PAD + 0.0002, 0.05, 1.2)
    for k, q in enumerate(altars):                             # os 4 pousos dos altares (o altar é o lacaio)
        _socket(d, q, tones, k)
    d.blob("oferendas_recuo", tones[1], retreat, 2.0, th.Y_PAD, 0.03, 20)
    d.blob("oferendas_recuo", tones[0], retreat, 1.3, th.Y_PAD + 0.0002, 0.03, 16)
    for j, (p, a) in enumerate(th.wall_pts(h, name, int(r * 0.8), 1.4, 0.4)):
        th.pilaster(d, p, a, rnd.uniform(3.0, 3.8), cap=a5.BRASS if j % 2 else a5.BRONZE_D)
    th.stands(z, d, h, name, room, rows=((0.95, 0.6), (1.0, 1.2)), gap=0.42, solid=False, skip=(back, 0.4))
    for (p, a) in h.rim(name, 10, 0.93, 0.95, 0.6):
        if _adiff(a, back) > 0.5 and all(_adiff(a, math.radians(bdeg + 45.0 + 90.0 * k)) > 0.16 for k in range(4)) and h.put(p, 0.6):
            th.brazier_post(d, p, 1.7, 1.2)
            d.solid(p[0], p[1], 0.9, 0.9, 2.0)
    kq = P((x, y), r * 1.06, bdeg)                             # no fundo, na parede: a mesa das oferendas e a bacia de brasa
    rot = wtang(back)
    st, cap = _st(d)
    d.box("mesa_oferendas", st, kq, (9.0, 1.3, 2.2), rot, 0.0)
    d.box("mesa_oferendas", cap, kq, (9.4, 0.22, 2.6), rot, 1.3)
    d.cyl("mesa_oferendas", d.m("braseiro_bacia", a5.IRON_D), kq, 1.2, 1.9, 0.7, 1.52, 10)
    d.cyl("mesa_oferendas", d.m("glow_brasa", a5.EMBER), kq, 1.5, 0.0, 1.6, 2.1, 6)
    for k in (-1, 1):
        for i in range(3):
            d.cyl("mesa_oferendas", d.m("oferta_escudo_%d" % (i % 2), a5.BRONZE_D if i % 2 else a5.IRON), loc(kq, rot, k * (2.6 + 0.5 * i), 0.3), 0.5, 0.44, 0.09, 1.54 + 0.1 * i, 7, 0.0, tilt=(4 * i, 3))
        d.flag(loc(kq, rot, k * 6.0, 1.0), a5.VOTIVE_RUST, h=6.0, rot=rot, tatter=True, w=1.4, drop=3.0, pole=a5.IRON_D)
    th._finish(z, d)
    # Estado 1 (no_mark): as valas fechadas = tampas de bronze (faixa escura com travessas) nas 4 diagonais. Estado 2 (mark):
    # o chão rachou = as valas de brasa (crosta fosca + `glow_lava` plana e fina) da parede até o miolo. Só desenho: a faixa
    # do golpe (`trenches` -> casa do chefe) é a sim que marca.
    d1 = Dress(z, S_THRONE["seed"] + 6, tag=HERALD_TAGS[0])
    d2 = Dress(z, S_THRONE["seed"] + 10, tag=HERALD_TAGS[1])
    lid = d1.m("patch_tampa_vala", tuple(c * 0.8 for c in room["floor"]))
    bar = d1.m("patch_tampa_trava", tuple(c * 0.64 for c in room["floor"]))
    crust, lava = d2.m("patch_escoria_borda", a5.SLAG_CRUST), d2.m("glow_lava", a5.SLAG)
    rnd2 = d2.rnd
    for k, q in enumerate(trenches):
        v = (Vector(q) - Vector((x, y))).normalized()
        nrm = Vector((-v.y, v.x))
        c0, c1 = Vector((x, y)) + v * 4.0, Vector((x, y)) + v * (r * 0.9)
        d1.strip("tampa_vala", lid, [c0, (c0 + c1) * 0.5, c1], 2.2, 0.0240, 0.0)
        for f in (0.1, 0.3, 0.5, 0.7, 0.9):
            m3 = c0 + (c1 - c0) * f
            d1.strip("tampa_vala", bar, [m3 - nrm * 1.1, m3, m3 + nrm * 1.1], 0.24, 0.0244, 0.0)
        pts = [c0 + (c1 - c0) * (i / 6.0) + nrm * rnd2.uniform(-0.35, 0.35) * (0 < i < 6) for i in range(7)]
        d2.strip("vala_brasa", crust, pts, 2.4, 0.0244, 0.25)
        d2.strip("vala_brasa", lava, pts, 0.7, 0.0248, 0.3)
        for i in (1, 3, 5):
            d2.blob("vala_brasa", crust, tuple(pts[i] + nrm * rnd2.choice((-1.5, 1.5))), rnd2.uniform(0.5, 0.9), 0.0244, 0.4, 6, sx=1.6, rot=rnd2.uniform(0, 180))
    th._finish(z, d1)
    th._finish(z, d2)
    z.data["stage_tags"] = [{"tag": HERALD_TAGS[0], "no_mark": HERALD_MARK}, {"tag": HERALD_TAGS[1], "mark": HERALD_MARK}]
    hint = {"id": "boss_r3_herald", "pos": [round(x, 2), round(y, 2)], "arena_r": r, "clear_r": clear, "hall": name,
            "altars": _pts(altars), "trenches": _pts(trenches), "herald_retreat": [round(retreat[0], 2), round(retreat[1], 2)],
            "mark": HERALD_MARK, "risen": "boss_r3_herald_risen", "tribute_arena": True,
            "note": "Arauto do Tributo: `altars` = 4 pousos dos offering_altar (a 10 m: fundo, lados, frente); `herald_retreat` no fundo (15,5 m); `trenches` = 4 pontos nas diagonais (a 16 m): a faixa das Valas vai de cada um ate a casa do chefe; lotes det_oferendas_inteiro / det_oferendas_rachado pela marca `mark`"}
    states = [{"hall": name, "mark": HERALD_MARK, "tags": {"no_mark": HERALD_TAGS[0], "mark": HERALD_TAGS[1]},
               "note": "malhas det_<tag>_*: oferendas_inteiro (tampas das valas) some com a marca; oferendas_rachado (valas de brasa) aparece com ela. Tambem em data['stage_tags']"}]
    return hint, states


W3_PACKS_THRONE = [("entrada>a1", 0.5, [("ember_hound_g2_guard", 4)], None), ("a1", None, [("ember_hound_g2_guard", 5)], None),
                   ("a1>a2", 0.5, [("rubro_brute_g2_guard", 3)], None), ("a2", None, [("ember_hound_g2_guard", 4)], None),
                   ("a2>HALL", 0.4, [("rubro_brute_g2_guard", 3)], None),
                   ("HALL>chegada", 0.52, [("votive_bearer_g2_guard", 4)], None),
                   ("chegada", None, [("votive_headsman_g2_guard", 4)], None),
                   ("limiar>FINAL", 0.34, [("votive_headsman_g2_guard", 4)], None)]
S_THRONE = {"raid": "throne_heart", "name": "A Sala do Trono", "prev": "throne_heart_w2", "hall": "oferendas", "final": "trono", "seed": 1871,
            "boss": "boss_r3_herald", "final_boss": "boss_red_throne", "hint_key": "boss_hint_herald", "packs": W3_PACKS_THRONE,
            "old_dress": th.throne, "gate": dd.door_gate, "door": bronze_door, "rooms": _throne_rooms, "side": _throne_side, "hall_dress": _offering_hall}


def throne_w3(z, rooms, edges):
    """Gancho do build_dungeons para o throne_heart: o acabamento de sempre e a ala 3 (Salão das Oferendas)."""
    _wing3(z, rooms, edges, S_THRONE)


DRESS_DUNGEON = {"hive_heart": hive_w3, "throne_heart": throne_w3}
