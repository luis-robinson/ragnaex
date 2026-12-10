"""Masmorras grandes do 60 (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §2, §3.1, §11): mapa de 360 x 360 m no
tamanho de uma masmorra do WoW. Mesma receita das Fendas (build_rifts.py / build_dungeons.build_graph): salões + ligações
por dados, rocha sólida entre as alas, metros de verdade (sem SCALE). Uma entrada de DG60 por masmorra: a de laboratório
`dg60_spike` (pacote M0: BLOCAGEM, cores lisas, sem acabamento; NÃO entra no maps_catalog, a sonda lê o JSON) e a Arena
Eterna `rift_votive` (pacote M1, ver "Masmorra de verdade" abaixo).

Sem janela:

    blender -b --factory-startup --python tools/blender/zones/build_dg60.py -- [--only=dg60_spike] [--export]
                                                                              [--shots=<pasta ABSOLUTA>] [--dump=<pasta>]

Saída: `assets/models/map_<id>.glb` + `data/zones/<id>.json`. Além dos campos de sempre, o JSON leva o bloco `"dungeon"`:

    "dungeon": {
      "halls": {"nome": [x, z, r, papel]},     papel = entry | trash | event | fork | boss | seal | antechamber | final
      "route": ["salão", ...],                 a ordem de UMA corrida válida (bifurcação: ala B e depois ala C). Dois
                                               salões seguidos da rota têm sempre um corredor em "edges"; salão pode repetir
                                               (a volta selo -> bifurcação antes da ala C)
      "edges": [["a", "b"], ...],              todo corredor, atalhos inclusive
      "shortcuts": [{"from", "to", "after_boss"}],     corredor que só abriria depois do chefe N (no M0 está aberto)
      "packs": [{"id": "p01", "at": "salão" | "a>b", "pos": [x, z], "spawners": [índices de "spawners"],
                 "notable": bool, "order": 1..N na rota}],
      "bosses": [{"order", "hall", "id", "spawner"}],
      "path_len_m": float,                     entrada -> final andando a rota inteira pelas polilinhas dos corredores
      -- extras (fora do contrato mínimo) --
      "path_len_one_wing_m": float,            idem, mas com uma ala só da bifurcação (o caminho mais curto entrada -> final)
      "corridors": [{"a", "b", "mid": [x, z], "choke": [x, z, rot], "len": m, "w": m, "shortcut": bool}],   mesma ordem
                                               de "edges"; `mid` = ponto de controle (onde fica o bando de corredor);
                                               `choke` = meio do vão entre os dois salões + rotação Y de uma caixa cujo x
                                               local atravessa o corredor (uma caixa [9, alto, 1,6] ali fecha a passagem)
      "seal": {"edge": ["a", "b"], "pos": [x, z], "width": m, "rot": graus}      o vão do selo (aberto no M0)
    }

Masmorra de verdade (pacote M1; entrada com a chave `"rift"`: hoje `rift_votive`, a Arena Eterna): o mesmo id e os mesmos
arquivos da Fenda (o build_rifts.py pula o id), acabamento de `dg60_dress.DRESS[<dress>]`, portal `rift_exit`, e o JSON leva
também o bloco `"rift"` do build_rifts (as mesmas chaves, para o RiftSystem e as missões da Mítica), `"boss_hint"` (um por
chefe, na ordem) e, dentro de `"dungeon"`:

      "shortcuts": [{..., "choke": [x, z, rot, width]}]     a porta do atalho: FECHADA até o chefe `after_boss` cair. Uma
                                               caixa [width + 1, alto, 1,6] com essa rotação fecha o vão (batentes sólidos
                                               de cada lado, como no selo)
      "event": {"hall", "kind": "tournament", "doors": [[x, z, rot, width], ...] (entrada e saída, na ordem da rota),
                "spots": [[x, z], ...] (6-8 pousos na borda: onde entram as levas), "braziers": [[x, z], ...]}
      "bosses": [{..., "fork": true}]          nos chefes 2 e 3 (qualquer ordem)
      "seal"                                   aqui fica no MEIO do vão entre os dois salões (no M0: logo depois da boca)

`--dump=<pasta ABSOLUTA>` grava `<pasta>/<id>.json` sem exportar (para os conferidores, com DG60_JSON_DIR=<pasta>).

Regras do molde (conferidas por tools/blender/zones/check_dg60_json.py): bando = 1-2 spawners no mesmo ponto, raio
PACK_R (3-5 monstros a <= 6 m); >= 14 m entre as bordas de dois bandos; do 5º em diante todo bando tem 1 notável; bandos
e chefes não renascem (RESPAWN_NEVER). Chão: só tons do próprio chão; nada vermelho/laranja saturado.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from mathutils import Vector

import build_dungeons as bd
from zone_lib import Zone, along, box, poly_dist

MAP_SIZE = 360.0
RIM_R = 154.0             # borda do vale (Fendas: 92 num mapa de 236): mesma folga de ~19 m para as montanhas
CORRIDOR_W = bd.WALKWAY + 1.0      # 6,75 m
SEAL_ROAD_W = 5.6         # fita do corredor do selo
SEAL_W = 5.0              # vão livre entre os batentes do selo
PACK_R = 3.0              # raio do spawner de um bando (3-5 monstros a <= 6 m)
RESPAWN_NEVER = 99999.0
DOOR_W = 6.0              # vão livre de uma porta que fecha (atalho, evento): entre dois batentes sólidos
ENTRY_GAP = 5.0           # = MapsCatalog.RIFT_ENTRY_GAP: do portal de saída até a chegada, para dentro
EXIT_MAP, EXIT_POS = "city_concordia", (2.49, 10.36)      # = MapsCatalog.rift_exit_place() (frente da Pedra das Fendas)
ROCK_R, ROCK_STEP = 4.0, 5.6       # rocha fina (junto do chão): igual à do build_dungeons._rock_fill
BIG_R, BIG_STEP = 10.0, 14.0       # rocha grossa (longe de tudo): mapa 4x maior sem 4x os colisores


def _tone(c, k):
    return tuple(round(min(1.0, v * k), 3) for v in c)


_FLOOR = (0.5, 0.46, 0.4)
# id -> dados. `halls`: nome -> (x, z, r, papel). `edges`: (a, b) na ordem; `bends`: curvatura por "a>b" (fração do
# comprimento, como nas Fendas). `packs`: na ORDEM DA ROTA: (onde, [(monstro, n), ...], notável ou None); onde = salão
# (bando no centro) ou "a>b" (bando no ponto de controle do corredor). `bosses`: na ordem, (salão, id).
DG60 = {
    # Laboratório do M0. ESPIRAL: a ala A sobe pelo oeste e volta ao Chefe 1 (o atalho 1 desce até a entrada); evento e
    # bifurcação no eixo; alas B (norte) e C (sul) em laço, cada uma acaba no seu chefe, e os dois chefes dão no salão do
    # Selo; a ala D contorna pelo leste até o Chefe 4 (o atalho 2 volta ao Selo); antessala e arena final ao nordeste.
    "dg60_spike": {
        "name": "Masmorra de Laboratório (M0)", "seed": 107,
        "rock": (0.36, 0.34, 0.32), "floor": _FLOOR, "top": (0.27, 0.26, 0.25), "glow": (0.8, 0.74, 0.62),
        "halls": {
            "entrada": (-104, -70, 11, "entry"),
            "atrio": (-104, -29, 12, "trash"),
            "a1": (-99, 14, 12, "trash"),
            "a2": (-58, 12, 12, "trash"),
            "boss1": (-58, -34, 17, "boss"),
            "evento": (-22, -34, 16, "event"),
            "fork": (12, -34, 13, "fork"),
            "b1": (0, 6, 12, "trash"),
            "b2": (28, 36, 12, "trash"),
            "boss2": (54, 4, 17, "boss"),
            "c1": (0, -74, 12, "trash"),
            "c2": (28, -104, 12, "trash"),
            "boss3": (54, -72, 17, "boss"),
            "selo": (70, -34, 11, "seal"),
            "d1": (110, -44, 12, "trash"),
            "d2": (126, -6, 12, "trash"),
            "boss4": (106, 36, 17, "boss"),
            "antecamara": (94, 80, 14, "antechamber"),
            "final": (58, 100, 20, "final"),
        },
        "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
                  ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
                  ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
                  ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
                  ("boss1", "entrada"), ("boss4", "selo")],
        "bends": {"entrada>atrio": 0.05, "atrio>a1": -0.05, "a1>a2": 0.06, "a2>boss1": -0.05,
                  "fork>b1": 0.05, "b1>b2": -0.06, "b2>boss2": -0.06, "boss2>selo": 0.05,
                  "fork>c1": -0.05, "c1>c2": 0.06, "c2>boss3": 0.06, "boss3>selo": -0.05,
                  "d1>d2": -0.06, "d2>boss4": -0.05, "boss4>antecamara": 0.05, "antecamara>final": -0.04,
                  "boss1>entrada": -0.1, "boss4>selo": -0.06},
        "seal": ("selo", "d1"),
        "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
        "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
                  "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
        "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                     "d1", "d2", "boss4", "antecamara", "final"],
        "packs": [
            ("entrada>atrio", [("votive_blade_g2", 3)], None),                       # aquecimento (sem notável)
            ("atrio", [("votive_blade_g2", 2), ("ember_hound_g2", 2)], None),
            ("atrio>a1", [("ember_hound_g2", 4)], None),                             # ala A
            ("a1", [("votive_blade_g2", 4)], None),
            ("a1>a2", [("votive_blade_g2", 3)], "votive_bearer_g2"),
            ("a2", [("votive_molten_g2", 3)], "votive_headsman_g2"),
            ("a2>boss1", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("fork>b1", [("votive_blade_g2", 4)], "votive_headsman_g2"),             # ala B
            ("b1", [("votive_molten_g2", 3)], "votive_bearer_g2"),
            ("b1>b2", [("rubro_brute_g2", 2)], "votive_headsman_g2"),
            ("b2", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("fork>c1", [("votive_molten_g2", 3)], "votive_headsman_g2"),            # ala C
            ("c1", [("votive_blade_g2", 4)], "votive_bearer_g2"),
            ("c1>c2", [("ember_hound_g2", 3)], "votive_headsman_g2"),
            ("c2", [("rubro_brute_g2", 3)], "votive_bearer_g2"),
            ("selo>d1", [("votive_blade_g2", 4)], "votive_headsman_g2"),             # ala D
            ("d1", [("votive_molten_g2", 4)], "votive_bearer_g2"),
            ("d1>d2", [("rubro_brute_g2", 3)], "votive_headsman_g2"),
            ("d2", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("d2>boss4", [("votive_molten_g2", 3)], "votive_headsman_g2"),
            ("boss4>antecamara", [("rubro_brute_g2", 4)], "votive_headsman_g2"),     # antessala: 3 bandos de elite
            ("antecamara", [("rubro_brute_g2", 4)], "votive_bearer_g2"),
        ],
        "bosses": [("boss1", "boss_hargo"), ("boss2", "boss_lanista"), ("boss3", "boss_houndmistress"),
                   ("boss4", "boss_founder"), ("final", "boss_eternal_champion")],
    },
    # Arena Eterna (M1, GDD §3.2): a Fenda Votiva refeita em masmorra grande. COMPLEXO DE ARENA: a chegada cai nas galerias
    # do noroeste; a ala A dá a volta pelas celas e volta ao pátio de Hargo (atalho 1 até a chegada); o Torneio no
    # sudoeste; a bifurcação no eixo: ala B pelo sul (arsenal, a arena do Lanista) e ala C pelo miolo (o canil da
    # Matilheira), as duas dão no salão do Selo; a ala D contorna pelo leste até a Fundidora (atalho 2 volta ao Selo);
    # antessala e a arena do Campeão Eterno no nordeste.
    "rift_votive": {
        "name": "Arena Eterna", "seed": 109, "dress": "arena_eterna",
        "rock": (0.36, 0.34, 0.32), "floor": _FLOOR, "top": (0.27, 0.26, 0.25), "glow": (1.0, 0.56, 0.2),
        "rift": {"boss": "boss_lanista", "guardian": "boss_eternal_champion", "act": 5, "music": "votive_arena",
                 "ambient": (0.98, 0.87, 0.75), "sun": 0.7, "mission_mobs": {"herald": "herald_echo", "altar": "tribute_altar"},
                 "object_halls": ["atrio", "a1", "a2", "b1", "b2", "c1", "c2"]},
        "halls": {
            "entrada": (-70, -14, 11, "entry"),
            "atrio": (-42, -48, 12, "trash"),
            "a1": (-80, -68, 12, "trash"),
            "a2": (-114, -38, 12, "trash"),
            "boss1": (-104, 22, 18, "boss"),
            "evento": (-64, 50, 19, "event"),
            "fork": (-16, 36, 13, "fork"),
            "b1": (-6, 78, 12, "trash"),
            "b2": (20, 112, 12, "trash"),
            "boss2": (44, 78, 20, "boss"),
            "c1": (-24, -7, 12, "trash"),
            "c2": (2, -42, 12, "trash"),
            "boss3": (30, -8, 18, "boss"),
            "selo": (42, 36, 12, "seal"),
            "d1": (86, 50, 12, "trash"),
            "d2": (122, 26, 12, "trash"),
            "boss4": (88, -2, 18, "boss"),
            "antecamara": (100, -48, 14, "antechamber"),
            "final": (64, -80, 20, "final"),
        },
        "themes": {"atrio": "celas", "a1": "arsenal", "a2": "altares", "b1": "arsenal", "b2": "celas", "c1": "canil", "c2": "canil",
                   "d1": "forja", "d2": "arsenal"},
        "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
                  ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
                  ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
                  ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
                  ("boss1", "entrada"), ("boss4", "selo")],
        "bends": {"entrada>atrio": 0.04, "atrio>a1": -0.05, "a1>a2": -0.05, "a2>boss1": -0.04,
                  "fork>b1": 0.05, "b1>b2": -0.05, "b2>boss2": -0.05, "boss2>selo": 0.04,
                  "fork>c1": -0.05, "c1>c2": 0.05, "c2>boss3": 0.05, "boss3>selo": -0.04,
                  "d1>d2": -0.05, "d2>boss4": -0.05, "boss4>antecamara": 0.05, "antecamara>final": -0.04,
                  "boss1>entrada": 0.05, "boss4>selo": 0.04},
        "seal": ("selo", "d1"),
        "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
        "event": {"hall": "evento", "kind": "tournament"},
        "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
                  "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
        "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                     "d1", "d2", "boss4", "antecamara", "final"],
        "packs": [
            ("entrada>atrio", [("votive_blade_g2", 3)], None),                       # aquecimento (sem notável)
            ("atrio", [("votive_blade_g2", 2), ("ember_hound_g2", 2)], None),
            ("atrio>a1", [("ember_hound_g2", 4)], None),                             # ala A
            ("a1", [("votive_blade_g2", 4)], None),
            ("a1>a2", [("votive_blade_g2", 3)], "votive_bearer_g2"),
            ("a2", [("votive_molten_g2", 3)], "votive_headsman_g2"),
            ("a2>boss1", [("votive_blade_g2", 4)], "votive_bearer_g2"),
            ("fork", [("rubro_brute_g2", 3)], "votive_bearer_g2"),                   # guarda da bifurcação (26 bandos: decisão 2026-12-08)
            ("fork>b1", [("votive_blade_g2", 4)], "votive_headsman_g2"),             # ala B (Lanista): gladiadores
            ("b1", [("votive_molten_g2", 3)], "votive_bearer_g2"),
            ("b1>b2", [("votive_blade_g2", 4)], "votive_headsman_g2"),
            ("b2", [("rubro_brute_g2", 3)], "votive_headsman_g2"),
            ("b2>boss2", [("votive_blade_g2", 3)], "votive_bearer_g2"),
            ("fork>c1", [("ember_hound_g2", 4)], "votive_headsman_g2"),              # ala C (Matilheira): cães
            ("c1", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("c1>c2", [("ember_hound_g2", 3)], "votive_headsman_g2"),
            ("c2", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("c2>boss3", [("ember_hound_g2", 3)], "votive_headsman_g2"),
            ("selo>d1", [("votive_blade_g2", 4)], "votive_headsman_g2"),             # ala D (Fundidora)
            ("d1", [("votive_molten_g2", 4)], "votive_bearer_g2"),
            ("d1>d2", [("rubro_brute_g2", 3)], "votive_headsman_g2"),
            ("d2", [("ember_hound_g2", 4)], "votive_bearer_g2"),
            ("d2>boss4", [("votive_molten_g2", 3)], "votive_headsman_g2"),
            ("boss4>antecamara", [("rubro_brute_g2", 4)], "votive_headsman_g2"),     # antessala: 3 bandos de elite
            ("antecamara", [("rubro_brute_g2", 4)], "votive_bearer_g2"),
            ("antecamara>final", [("votive_blade_g2", 4)], "votive_headsman_g2"),    # guarda de honra do Campeão
        ],
        "bosses": [("boss1", "boss_hargo"), ("boss2", "boss_lanista"), ("boss3", "boss_houndmistress"),
                   ("boss4", "boss_founder"), ("final", "boss_eternal_champion")],
        "shot_packs": ("p01", "p08", "p11", "p19", "p26"),
    },
}
# Pacote M3: uma masmorra por arquivo (agentes em paralelo sem mexer aqui): tools/blender/zones/dg60_<id>.py define RID, ENTRY
# (a entrada do DG60, mesmo formato da rift_votive) e DRESS = {nome: função} (mesma assinatura de dg60_dress.arena_eterna; entra
# em dg60_dress.DRESS); ENTRY["dress"] aponta o nome.
def _load_entries():
    import glob
    import importlib
    import dg60_dress
    for path in sorted(glob.glob(os.path.join(HERE, "dg60_rift_*.py"))):
        mod = importlib.import_module(os.path.splitext(os.path.basename(path))[0])
        DG60[mod.RID] = mod.ENTRY
        dg60_dress.DRESS.update(getattr(mod, "DRESS", {}))


_load_entries()
# tom do chão de cada papel (só valor, sempre a cor do próprio chão): lê o papel do salão de cima
ROLE_TONE = {"entry": 1.1, "trash": 1.0, "event": 1.14, "fork": 1.06, "boss": 0.9, "seal": 1.08, "antechamber": 0.95, "final": 0.84}


def _key(a, b):
    return "%s>%s" % (a, b)


def _poly_len(poly):
    return sum((poly[i + 1] - poly[i]).length for i in range(len(poly) - 1))


def _at_dist(poly, c, d):
    """1º ponto da polilinha a >= d m do ponto c + a tangente ali."""
    for i in range(len(poly) - 1):
        if (poly[i] - c).length >= d:
            return poly[i], (poly[i + 1] - poly[max(0, i - 1)]).normalized()
    return poly[-1], (poly[-1] - poly[-2]).normalized()


def _choke(poly, a, ra, b, rb):
    """Ponto da polilinha no meio do vão entre as bordas dos dois salões + a tangente."""
    i = min(range(1, len(poly) - 1), key=lambda k: abs(((poly[k] - a).length - ra) - ((poly[k] - b).length - rb)))
    return poly[i], (poly[i + 1] - poly[i - 1]).normalized()


def _rock_fill(z, did, RIM_R=RIM_R):
    """Rocha em tudo que não é chão (é o que sela as alas). Duas grades hexagonais: grossa (BIG_R) longe de qualquer chão
    e fina (ROCK_R, a do build_dungeons) no resto; a fina pula o que a grossa já cobre. Anel fino junto do penhasco.
    `RIM_R` = raio da borda do mapa (as alas de raide do build_raid.py usam um vale menor)."""
    polys = list(z.road_polys.values())
    reach = bd.WALKWAY * 0.5 + 0.3

    def hexgrid(step):
        n = int(RIM_R / step) + 3
        for row in range(-n, n + 1):
            for col in range(-n, n + 1):
                yield (col + 0.5 * (row % 2)) * step, row * step * 0.87

    big = [Vector((x, y)) for x, y in hexgrid(BIG_STEP)
           if Vector((x, y)).length < RIM_R - BIG_R - 6.0 and z.free(x, y, BIG_R + reach)
           and all((Vector((x, y)) - c).length >= cr + BIG_R - ROCK_R for c, cr in z.blocked)]
    cell = {}
    for q in big:
        cell.setdefault((int(q.x // 20), int(q.y // 20)), []).append(q)

    def covered(p):
        cx, cy = int(p.x // 20), int(p.y // 20)
        return any((p - q).length <= BIG_R - ROCK_R + 0.6 for i in (-1, 0, 1) for j in (-1, 0, 1) for q in cell.get((cx + i, cy + j), ()))

    small = []
    for x, y in hexgrid(ROCK_STEP):
        p = Vector((x, y))
        if not covered(p) and z.free(x, y, ROCK_R + reach):
            small.append(p)
    k = int(math.tau * RIM_R / 3.2)
    for i in range(k):
        a = math.tau * i / k
        rr = z.rim_r(a) - 1.8
        p = Vector((math.cos(a) * rr, math.sin(a) * rr))
        if any((p - c).length < cr for c, cr in z.blocked) or any(poly_dist(p, poly) <= ROCK_R + reach for poly in polys):
            continue
        small.append(p)
    rnd = random.Random(len(did) * 7)
    for i, p in enumerate(big):
        z.terrace("paredao_%d" % i, (round(p.x, 1), round(p.y, 1)), BIG_R, rnd.choice((1, 2)))
    for i, p in enumerate(small):
        z.terrace("parede_%d" % i, (round(p.x, 1), round(p.y, 1)), ROCK_R, 1)
    objs = [o for o in z.coll.objects if o.name.startswith(z.P + "morro_")]      # uma malha só por material
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    print("dg60", did, "rochas grossas:", len(big), "finas:", len(small))


def _mouth_out(halls, edges, name):
    """Para onde olha o portal de saída do salão de chegada: o lado oposto às bocas (duas bocas opostas: de lado, para a borda)."""
    c = Vector(halls[name]["pos"])
    dirs = [(Vector(halls[b if a == name else a]["pos"]) - c).normalized() for a, b in edges if name in (a, b)]
    s = sum(dirs, Vector((0.0, 0.0)))
    if s.length > 0.5:
        return (-s).normalized()
    p = Vector((-dirs[0].y, dirs[0].x))
    return p if p.dot(c) >= 0 else -p


def _turn(v, deg):
    a = math.radians(deg)
    return Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a)))


def _ring_pts(hall, mouths, n, frac, off_deg, gap):
    """`n` pontos em roda no salão (fração do raio), menos os que caem a menos de `gap` rad de uma boca."""
    x, y = hall["pos"]
    out = []
    for k in range(n):
        a = math.radians(off_deg + 360.0 * k / n)
        if any(abs(math.atan2(math.sin(a - m), math.cos(a - m))) < gap for m in mouths):
            continue
        out.append([round(x + math.cos(a) * hall["r"] * frac, 2), round(y + math.sin(a) * hall["r"] * frac, 2)])
    return out


def build_one(did, g, export=False):
    halls = {k: {"pos": (float(v[0]), float(v[1])), "r": float(v[2]), "role": v[3], "floor": _tone(g["floor"], ROLE_TONE[v[3]])}
             for k, v in g["halls"].items()}
    edges = [tuple(e) for e in g["edges"]]
    shortcut_keys = {_key(a, b) for a, b, _ in g["shortcuts"]}
    seal_edge = tuple(g["seal"])
    ent_name = next(k for k, v in halls.items() if v["role"] == "entry")
    final_name = next(k for k, v in halls.items() if v["role"] == "final")
    entry = halls[ent_name]["pos"]
    rift = g.get("rift")                                          # masmorra de verdade (M1): portal, acabamento, portas
    ev = g.get("event") if rift else None
    if rift:
        ent = halls[ent_name]
        out = _mouth_out(halls, edges, ent_name)
        exit_pos = (round(ent["pos"][0] + out.x * (ent["r"] - 3.0), 2), round(ent["pos"][1] + out.y * (ent["r"] - 3.0), 2))
        entry = (round(exit_pos[0] - out.x * ENTRY_GAP, 2), round(exit_pos[1] - out.y * ENTRY_GAP, 2))
    z = Zone(did, size=MAP_SIZE, rim=(RIM_R, 3.0, 2.0, 1.5), seed=g["seed"], spawn=entry, palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(c * 1.1 for c in g["rock"]),
        "hill_grass": tuple(g["top"]), "road": g["floor"], "street": g["floor"],
    })
    if rift:
        z.data["portals"].append({"id": "rift_exit", "pos": list(exit_pos), "radius": 2.0, "target_map": EXIT_MAP,
                                  "target_pos": list(EXIT_POS), "label": "Sair da Fenda"})
        z.block(exit_pos, 7)
    bends = g.get("bends", {})
    polys, corridors, mids = {}, [], {}
    seal, seal_ctx = None, None
    door_at = {}                                                  # "a>b" -> (ponto, tangente) das portas que fecham
    for i, (a, b) in enumerate(edges):
        (ax, ay), (bx, by) = halls[a]["pos"], halls[b]["pos"]
        key = _key(a, b)
        bend = bends.get(key, 0.0)
        mid = ((ax + bx) / 2 + (by - ay) * bend, (ay + by) / 2 - (bx - ax) * bend)
        w = SEAL_ROAD_W if (a, b) == seal_edge else CORRIDOR_W
        poly = z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=w, end_clearing=False)
        polys[key] = poly
        mids[key] = (round(mid[0], 2), round(mid[1], 2))
        cp, ct = _choke(poly, Vector((ax, ay)), halls[a]["r"], Vector((bx, by)), halls[b]["r"])
        corridors.append({"a": a, "b": b, "mid": list(mids[key]), "choke": [round(cp.x, 2), round(cp.y, 2), round(along(-ct.y, ct.x), 1)],
                          "len": round(_poly_len(poly), 1), "w": w, "shortcut": key in shortcut_keys})
        if rift and (key in shortcut_keys or (ev and ev["hall"] in (a, b))):
            door_at[key] = (cp, ct)
        if (a, b) == seal_edge and rift:                          # o selo no meio do vão (os batentes são do acabamento)
            seal_ctx = (cp, ct)
            seal = {"edge": [a, b], "pos": [round(cp.x, 2), round(cp.y, 2)], "width": SEAL_W, "rot": round(along(-ct.y, ct.x), 1)}
        elif (a, b) == seal_edge:                                 # batentes logo depois da boca do salão do selo
            sp, st = _at_dist(poly, Vector((ax, ay)), halls[a]["r"] + 3.5)
            perp = Vector((-st.y, st.x))
            rot = along(-st.y, st.x)
            for k in (-1, 1):                                     # caixa de 10 m de cada lado (entra na rocha): só o vão passa
                q = sp + perp * k * (SEAL_W * 0.5 + 5.0)
                z.ob("wall", round(q.x, 2), round(q.y, 2), (10.0, 3.3, 1.8), rot, visible=False)
                box(z.coll, z.P + "muro_selo_%d" % (k + 1), (q.x, q.y), (10.0, 3.3, 1.8), rot, z.M["cliff_rock_d"])
            seal = {"edge": [a, b], "pos": [round(sp.x, 2), round(sp.y, 2)], "width": SEAL_W, "rot": round(rot, 1)}
    for name, hall in halls.items():
        x, y = hall["pos"]
        z.plaza(name, (x, y), hall["r"], "road")
        bd._room_dress(z, name, hall, halls, edges)               # só a mancha de chão do papel (blocagem: sem decor)
        z.block((x, y), hall["r"] + 4.3)                          # raio do salão + raio da rocha: a parede encosta na borda
    # bandos na ordem da rota; os dois spawners de um bando ficam no mesmo ponto
    packs = []
    for n, (at, mobs, notable) in enumerate(g["packs"], 1):
        pos = mids[at] if ">" in at else halls[at]["pos"]
        idx = []
        for mob, cnt in mobs + ([(notable, 1)] if notable else []):
            idx.append(len(z.data["spawners"]))
            z.spawner(mob, round(pos[0], 2), round(pos[1], 2), PACK_R, cnt, RESPAWN_NEVER)
        packs.append({"id": "p%02d" % n, "at": at, "pos": [round(pos[0], 2), round(pos[1], 2)], "spawners": idx,
                      "notable": bool(notable), "order": n})
    bosses = []
    for n, (hall, bid) in enumerate(g["bosses"], 1):
        x, y = halls[hall]["pos"]
        bosses.append({"order": n, "hall": hall, "id": bid, "spawner": len(z.data["spawners"])})
        z.spawner(bid, x, y, 2, 1, RESPAWN_NEVER)
    z.cliffs(snow=False)
    _rock_fill(z, did)
    z.data["hangouts"] = []

    def walk(route):
        return sum(_poly_len(polys.get(_key(a, b)) or polys[_key(b, a)]) for a, b in zip(route, route[1:]))

    dng = {
        "halls": {n: [h["pos"][0], h["pos"][1], h["r"], h["role"]] for n, h in halls.items()},
        "route": list(g["route"]),
        "edges": [list(e) for e in edges],
        "shortcuts": [{"from": a, "to": b, "after_boss": n} for a, b, n in g["shortcuts"]],
        "packs": packs,
        "bosses": bosses,
        "path_len_m": round(walk(g["route"]), 1),
        "path_len_one_wing_m": round(walk(g["one_wing"]), 1),
        "corridors": corridors,
        "seal": seal,
    }
    poi_hall = final_name
    if rift:
        import dg60_dress
        door = lambda key: [round(door_at[key][0].x, 2), round(door_at[key][0].y, 2), round(along(-door_at[key][1].y, door_at[key][1].x), 1), DOOR_W]
        for sc in dng["shortcuts"]:
            sc["choke"] = door(_key(sc["from"], sc["to"]))
        for b in bosses:
            halls[b["hall"]]["boss"] = b["id"]
            if b["order"] in g.get("fork_bosses", (2, 3)):
                b["fork"] = True
        eh = halls[ev["hall"]]
        ms = [math.atan2(halls[b if a == ev["hall"] else a]["pos"][1] - eh["pos"][1], halls[b if a == ev["hall"] else a]["pos"][0] - eh["pos"][0])
              for a, b in edges if ev["hall"] in (a, b)]
        first = {}
        for i, hn in enumerate(g["route"]):
            first.setdefault(hn, i)
        ev_keys = sorted((k for k in door_at if ev["hall"] in k.split(">")), key=lambda k: min(first[n] for n in k.split(">") if n != ev["hall"]))
        dng["event"] = {"hall": ev["hall"], "kind": ev["kind"], "doors": [door(k) for k in ev_keys],
                        "spots": _ring_pts(eh, ms, 8, 0.78, 22.5, 0.4), "braziers": _ring_pts(eh, ms, 8, 0.9, 0.0, 0.42)}
        ent = halls[ent_name]
        echo = Vector(ent["pos"]) + _turn(out, 40.0) * (ent["r"] - 4.0)
        lan = Vector(ent["pos"]) + _turn(out, -32.0) * (ent["r"] - 1.8)
        look = Vector(entry) - echo
        ctx = {"entry": entry, "exit": exit_pos, "out": (out.x, out.y), "echo": (round(echo.x, 2), round(echo.y, 2)),
               "lantern": (round(lan.x, 2), round(lan.y, 2)), "entry_hall": ent_name,
               "seal_pos": (round(seal_ctx[0].x, 2), round(seal_ctx[0].y, 2)), "seal_t": (seal_ctx[1].x, seal_ctx[1].y), "seal_w": SEAL_W,
               "seal_hall": seal_edge[0], "doors": [((p.x, p.y), (t.x, t.y), DOOR_W) for p, t in door_at.values()],
               "packs": [p["pos"] for p in packs], "event": dng["event"], "themes": g.get("themes", {}),
               "bosses": [(b["hall"], b["id"]) for b in bosses], "object_halls": rift["object_halls"], "glow": g["glow"]}
        info = dg60_dress.DRESS[g["dress"]](z, halls, edges, ctx)
        hall = lambda n: [halls[n]["pos"][0], halls[n]["pos"][1], halls[n]["r"]]
        boss_name = next(b["hall"] for b in bosses if b["id"] == rift["boss"])
        role = {"entry": "entry", "boss": "boss", "final": "guardian"}
        z.data["rift"] = {
            "entry": list(entry), "exit": list(exit_pos),
            "echo_npc": [ctx["echo"][0], ctx["echo"][1], round(math.degrees(math.atan2(look.x, look.y)), 1)],
            "seal": [seal["pos"][0], seal["pos"][1], SEAL_W, seal["rot"]],
            "boss_hall": hall(boss_name), "guardian_hall": hall(final_name),
            "objects": info["objects"], "object_halls": info["object_halls"],
            "halls": {n: hall(n) + [role.get(halls[n]["role"], "mid")] for n in halls},
            "boss": rift["boss"], "guardian": rift["guardian"],
            "mission_mobs": rift.get("mission_mobs", {}),
            "catalog_hint": {"name": g["name"], "act": rift["act"], "ground": [round(c * 0.8, 2) for c in g["floor"]],
                             "ambient": list(rift["ambient"]), "sun": rift["sun"], "music": rift["music"],
                             "note": "ground = loading_art.ZONES[<id>]['ground'] (o check _check_loading_art compara com MapDef.ground_color)"},
        }
    z.data["dungeon"] = dng
    z.cam_game = tuple(halls[ent_name]["pos"]) if rift else tuple(entry)
    data = z.finish(export, poi=halls[poi_hall]["pos"], ground=g["floor"])
    d = data["dungeon"]
    print("dg60", did, "saloes:", len(halls), "corredores:", len(edges), "bandos:", len(packs),
          "monstros:", sum(s["count"] for s in data["spawners"]), "colisores:", len(data["obstacles"]),
          "caminho:", d["path_len_m"], "uma ala:", d["path_len_one_wing_m"])
    return z, halls, data


def shots(z, halls, out_dir, did, names=None):
    """Fotos de revisão: de cima (ortográfica, só o vale) e a câmera do jogo (52 graus, 24 m) em alguns salões/bandos."""
    import render_views
    os.makedirs(out_dir, exist_ok=True)
    d = z.data["dungeon"]
    spots = {n: halls[n]["pos"] for n in (names or [h for h, v in halls.items() if v["role"] != "trash"] + ["a1"])}
    spots["selo_vao"] = tuple(d["seal"]["pos"])
    for i, sc in enumerate(d["shortcuts"]):                       # portas dos atalhos (M1)
        if "choke" in sc:
            spots["atalho_%d" % (i + 1)] = tuple(sc["choke"][:2])
    for p in d["packs"]:
        if p["id"] in DG60[did].get("shot_packs", ("p01", "p10", "p21")):      # bandos de corredor (aquecimento, ala B, elite)
            spots["bando_" + p["id"]] = tuple(p["pos"])
    cams = []
    for name, pos in spots.items():
        cd = bpy.data.cameras.new("CAM_h_" + name)
        cd.lens_unit = "FOV"
        cd.angle = math.radians(56)
        cd.clip_start = 2.0
        co = bpy.data.objects.new("CAM_h_" + name, cd)
        tgt = Vector((pos[0], -pos[1], 0.8))
        co.location = tgt + Vector((0, -math.cos(math.radians(52)) * 24, math.sin(math.radians(52)) * 24))
        co.rotation_euler = (math.radians(38), 0, 0)
        z.sc.collection.objects.link(co)
        cams.append(co.name)
    bpy.data.objects["CAM_top"].data.ortho_scale = 2.0 * (RIM_R + 8.0)
    render_views.render(out_dir, did, cams=("CAM_top",), size=1600)
    render_views.render(out_dir, did, cams=tuple(cams), size=900)


def build(export=False, only=None, shots_dir=None, dump_dir=None):
    for did, g in DG60.items():
        if only and did not in only:
            continue
        z, halls, data = build_one(did, g, export)
        if dump_dir:                                              # o JSON sem exportar (para os conferidores)
            import json
            os.makedirs(dump_dir, exist_ok=True)
            with open(os.path.join(dump_dir, did + ".json"), "w", encoding="utf-8") as f:
                json.dump(data, f)
        if shots_dir:
            shots(z, halls, shots_dir, did)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--only=")), None)
    sdir = next((a.split("=", 1)[1] for a in args if a.startswith("--shots=")), None)
    ddir = next((a.split("=", 1)[1] for a in args if a.startswith("--dump=")), None)
    build(export="--export" in args, only=only, shots_dir=sdir, dump_dir=ddir)
