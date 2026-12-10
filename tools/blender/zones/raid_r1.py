"""R1 "Coração da Fenda" (pacote M5; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §5.4, tabela "Para o construtor de
mapas"): dados e acabamento das 3 alas. As alas 1 e 2 são mapas novos (build_raid.py: `WINGS`, formato das entradas do
build_dg60); a ala 3 é o `rift_heart` (places.DUNGEONS + act3_dress.heart) e `heart_w3` é o gancho do build_dungeons.

  1. `rift_heart_w1` Os Salões da Corte: chegada (da Porta do Coração do rift_garden) -> Galeria (3 salões: vestíbulo,
     espelhos, camarins; 6 bandos) -> Salão de Baile (r 22; o Conselho: 3 pousos a 120 graus, a 9 m do centro) -> porta 1
     -> Corredor das Veladas (2 salões, 4 bandos) -> Adega da Sede (r 18; 4 fontes de vinho a 12 m, nas diagonais; o portal
     para a ala 2 no fundo).
  2. `rift_heart_w2` O Desfile dos Espelhos: chegada -> Canis (2 salas pequenas, 3 bandos de galgos) -> 2 salões da avenida
     (4 bandos) -> Avenida do Desfile (50 x 20 m; 4 canis nas laterais, 12 m entre os dois de cada lado) -> porta 1 ->
     margens (2 salões, 3 bandos) -> Lago dos Espelhos (r 22; 5 ilhas de espelho; o portal para a ala 3 no fundo).
  3. `rift_heart` O Coração do Jardim (decisão do usuário 2026-12-10: o mapa de SEMPRE + só a Estufa; a borda passa a
     260 m para caber): entrada nova (nordeste) -> 2 salões de bando (5 bandos) -> Estufa da Vessaline (r 20; 2 estados de
     chão pela marca `r1_estufa_partida`) -> porta 1 -> a chegada antiga (0, 44), o limiar, o gargalo e a arena do Eco,
     IGUAIS (mesmo acabamento e sorteio; centro (0, -17,5), pedestais e ilhas nos mesmos pontos ABSOLUTOS; 3 bandos).

LAGO DOS ESPELHOS (decisão, igual ao GDD): ilhas PLANAS sobre um espelho d'água raso e ANDÁVEL. A "água" é só tinta fosca e
escura no chão (nenhum colisor, nada em data["water"]); as 5 ilhas (r 4: centro + 4 a 11 m, vão de 3 m entre as bordas)
são discos de espelho com aro de ouro velho e as "pontes de porcelana" são faixas pintadas. A mecânica `islands` marca os
círculos seguros; ninguém fica preso numa ponte estreita.

Bandos: a Corte (`*_court`, MonstersCatalog.RAID_COURTS; o GDD acrescenta origens: masked_reveler, seductress, flayer,
silk_hound, veil_dancer, living_censer, convert, chorister). Notável (do 5º bando em diante) = Carpideira / Maestro da
Corte sozinho no 2º spawner (canal "interrompa!"). O Galgo Alfa da Corte só na ala 2.

Regras de chão: tinta só em tons do PRÓPRIO chão ou fosca e dessaturada (vinho, água parada, vidro); nada vermelho/laranja
saturado; brilho só em volume (vela, cristal). Dentro do `clear_r` de cada arena nada colide.
Pilha de planos (mm): praça 14 · chão do salão 20 · xadrez 21,2 · manchas/faixas 22,2-22,6 · anéis 23,0 · pousos 23,2-23,4 ·
soleira 23,6 · ilhas de espelho 23,2/23,8/24,4 · cacos de vidro no chão (Estufa partida) 26,0/26,4.
"""
import math

from mathutils import Vector

import act3_dress as a3
import build_lumeria as bl
import dg60_rift_lumeria as lm
import rift_dress as rd
import throne_dress as th
from act3_dress import P, opposite
from dress import Dress
from zone_lib import along

wtang = a3.tang
GARDEN_BACK = (74.0, -47.0)            # = places.DUNGEONS["rift_heart"]["return"] (frente da Porta do Coração no rift_garden)
HEART_ARRIVE = (66.75, 41.3)           # = places.DUNGEONS["rift_heart"]["arrive"] (a `entrada` nova da ala 3)
W1_ARRIVE_BACK = (47.86, 47.11)           # = raid.arrive_back da ala 1 (o build imprime; quem volta da ala 2 cai aqui)
W2_ARRIVE = (-6.41, 78.54)             # = spawn da ala 2 (o build imprime)
W2_ARRIVE_BACK = (31.91, 45.42)           # = raid.arrive_back da ala 2 (a sim usa se a ala 3 ganhar portal de volta)
W1_FLOOR, W2_FLOOR = (0.66, 0.62, 0.63), (0.62, 0.63, 0.69)
LAKE = (0.3, 0.33, 0.43)               # espelho d'água: tinta fosca e escura (andável)
PORCELAIN = (0.88, 0.86, 0.9)
WINE_A, WINE_B = lm.WINE_A, lm.WINE_B
SILK = [(0.94, 0.8, 0.86), (0.86, 0.8, 0.94), (0.96, 0.9, 0.84)]
LEAF, LEAF_D = (0.44, 0.58, 0.46), (0.34, 0.46, 0.38)
FONT_D, FONT_S = 12.0, 0.7             # fontes da Adega: distância do centro / escala da fonte (colisor de 3,8 m)
CELLAR_CLEAR = 9.8                     # raio livre da Adega (por dentro das fontes)
KENNEL_S, KENNEL_IN = 6.0, 7.5         # canis: +-6 m ao longo do eixo (12 m entre os dois do lado) / pouso a 7,5 m do eixo
ISLAND_D, ISLAND_R = 11.0, 4.0
COUNCIL_R = 9.0
COUNCIL = [(0.0, -9.0), (7.79, 4.5), (-7.79, 4.5)]      # pousos do Conselho (relativos ao centro do baile): 120 graus, r 9
NOTABLE = ("veil_singer_court", "choir_maestro_court")

WINGS = {
    "rift_heart_w1": {
        "raid": "rift_heart", "wing": 1, "name": "Os Salões da Corte", "seed": 131, "dress": "corte",
        "rock": (0.64, 0.54, 0.6), "floor": W1_FLOOR, "top": (0.42, 0.35, 0.44), "glow": (0.96, 0.9, 0.98),
        "ambient": (1.0, 0.9, 0.94), "sun": 0.75,
        "prev": {"id": "out_rift_garden", "map": "rift_garden", "pos": GARDEN_BACK, "label": "Saída"},
        "next": {"id": "to_rift_heart_w2", "map": "rift_heart_w2", "pos": W2_ARRIVE, "label": "O Desfile dos Espelhos"},
        "halls": {
            "entrada": (-52, 60, 11, "entry"),
            "g1": (-76, 26, 12, "trash"),
            "g2": (-72, -16, 12, "trash"),
            "g3": (-44, -48, 12, "trash"),
            "baile": (2, -58, 22, "boss"),
            "c1": (44, -40, 12, "trash"),
            "c2": (72, -6, 12, "trash"),
            "adega": (52, 38, 18, "final"),
        },
        "themes": {"g1": "foyer", "g2": "espelhos", "g3": "camarins", "c1": "bastidores", "c2": "despensa"},
        "edges": [("entrada", "g1"), ("g1", "g2"), ("g2", "g3"), ("g3", "baile"), ("baile", "c1"), ("c1", "c2"), ("c2", "adega")],
        "bends": {"entrada>g1": -0.08, "g1>g2": -0.1, "g2>g3": -0.1, "g3>baile": -0.06, "baile>c1": -0.05, "c1>c2": -0.1, "c2>adega": -0.1},
        "gates": [("baile", "c1", 1)],
        "route": ["entrada", "g1", "g2", "g3", "baile", "c1", "c2", "adega"],
        "packs": [
            ("entrada>g1", [("masked_reveler_court", 3)], None),                        # Galeria: foliões (aquecimento, sem notável)
            ("g1", [("masked_reveler_court", 4)], None),
            ("g1>g2", [("veil_singer_court", 3)], None),                                # antes do baile
            ("g2", [("veil_singer_court", 2), ("masked_reveler_court", 2)], None),
            ("g2>g3", [("first_dancer_court", 3)], "veil_singer_court"),
            ("g3", [("masked_reveler_court", 3)], "choir_maestro_court"),
            ("c1", [("seductress_court", 4)], "veil_singer_court"),                     # Corredor das Veladas (depois do Conselho)
            ("c1>c2", [("flayer_court", 3)], "choir_maestro_court"),
            ("c2", [("seductress_court", 3)], "veil_singer_court"),
            ("c2>adega", [("flayer_court", 4)], "choir_maestro_court"),
        ],
        "bosses": [("baile", "boss_host_ceremony", 1, COUNCIL[0]), ("baile", "boss_host_dancer", 1, COUNCIL[1]),
                   ("baile", "boss_host_maestro", 1, COUNCIL[2]), ("adega", "boss_thirst_matriarch", 2, None)],
    },
    "rift_heart_w2": {
        "raid": "rift_heart", "wing": 2, "name": "O Desfile dos Espelhos", "seed": 137, "dress": "desfile",
        "rock": (0.68, 0.57, 0.66), "floor": W2_FLOOR, "top": (0.42, 0.36, 0.46), "glow": (0.96, 0.9, 0.98),
        "ambient": (1.0, 0.89, 0.94), "sun": 0.75,
        "prev": {"id": "back_rift_heart_w1", "map": "rift_heart_w1", "pos": W1_ARRIVE_BACK, "label": "Os Salões da Corte"},
        "next": {"id": "to_rift_heart", "map": "rift_heart", "pos": HEART_ARRIVE, "label": "O Coração do Jardim"},
        "halls": {
            "entrada": (-8, 76, 11, "entry"),
            "k1": (-28, 44, 10, "trash"),
            "k2": (-60, 14, 10, "trash"),
            "a1": (-82, -22, 12, "trash"),
            "a2": (-58, -56, 12, "trash"),
            "desfile": (0, -56, 10, "boss"),
            "m1": (58, -56, 12, "trash"),
            "m2": (74, -14, 12, "trash"),
            "lago": (40, 34, 22, "final"),
        },
        "shapes": {"desfile": {"kind": "stadium", "len": 50.0, "w": 20.0, "deg": 0.0}},
        "floors": {"lago": LAKE},
        "themes": {"k1": "canil", "k2": "canil", "a1": "bastidores", "a2": "foyer", "m1": "espelhos", "m2": "espelhos"},
        "edges": [("entrada", "k1"), ("k1", "k2"), ("k2", "a1"), ("a1", "a2"), ("a2", "desfile"), ("desfile", "m1"), ("m1", "m2"), ("m2", "lago")],
        "bends": {"entrada>k1": 0.08, "k1>k2": 0.08, "k2>a1": 0.08, "a1>a2": -0.1, "m1>m2": -0.1, "m2>lago": -0.08},
        "gates": [("desfile", "m1", 1)],
        "route": ["entrada", "k1", "k2", "a1", "a2", "desfile", "m1", "m2", "lago"],
        "packs": [
            ("k1", [("silk_hound_court", 4)], None),                                    # Canis: galgos (sem notável)
            ("k1>k2", [("silk_hound_court", 3)], None),
            ("k2", [("silk_hound_court", 4)], None),
            ("k2>a1", [("parade_alpha_court", 3)], None),                               # a caminho da Avenida
            ("a1", [("veil_dancer_court", 3)], "veil_singer_court"),
            ("a1>a2", [("parade_alpha_court", 3)], "choir_maestro_court"),
            ("a2", [("veil_dancer_court", 4)], "veil_singer_court"),
            ("m1", [("vain_reflection_court", 4)], "choir_maestro_court"),              # margens do Lago (depois do Alfa)
            ("m1>m2", [("vain_reflection_court", 3)], "veil_singer_court"),
            ("m2", [("vain_reflection_court", 4)], "choir_maestro_court"),
        ],
        "bosses": [("desfile", "boss_parade_alpha", 1, None), ("lago", "boss_mirror_bride", 2, None)],
    },
}


def _adiff(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def _arena(room, clear_r, **extra):
    bs = room.get("bosses", [])
    out = {"pos": [round(room["pos"][0], 2), round(room["pos"][1], 2)], "r": room["r"], "clear_r": clear_r,
           "encounter": bs[0]["encounter"] if bs else 0, "bosses": [b["id"] for b in bs]}
    for k, v in extra.items():
        out[k] = [[round(q[0], 2), round(q[1], 2)] for q in v] if isinstance(v, list) and v and isinstance(v[0], (list, tuple)) else v
    return out


def _hint(bid, pos, room, clear_r, **extra):
    h = {"id": bid, "pos": [round(pos[0], 2), round(pos[1], 2)], "arena_r": round(room["r"], 2), "clear_r": clear_r}
    for k, v in extra.items():
        h[k] = [[round(q[0], 2), round(q[1], 2)] for q in v] if isinstance(v, list) and v and isinstance(v[0], (list, tuple)) else v
    return h


def door_arch(d, pos, out, s=1.0):
    """Porta de espelho atrás de um portal (chegada / passagem para a ala seguinte): moldura de mármore e ouro velho com
    o vidro fosco e a máscara no alto. Só desenho (fica na parede, atrás do portal)."""
    out = Vector(out)
    c = Vector(pos) + out * 2.6
    cc = (c.x, c.y)
    rot = along(-out.y, out.x)
    if (Vector(bl.loc(cc, rot, 0.0, 1.0)) - Vector(pos)).length > (c - Vector(pos)).length:      # a frente (+yb) olha para o salão
        rot += 180.0
    st, gold = d.m("baile_marmore_c", lm.L_STONE_L), d.m("moldura", bl.OLD_GOLD)
    for k in (-1, 1):
        q = bl.loc(cc, rot, k * 2.3 * s, 0.0)
        d.box("porta_espelho", st, q, (0.9, 4.2 * s, 0.9), rot, 0.0)
        d.box("porta_espelho", gold, q, (1.2, 0.24, 1.2), rot, 4.2 * s)
    d.box("porta_espelho", st, cc, (5.5 * s, 0.7, 0.9), rot, 4.2 * s + 0.24)
    d.box("porta_espelho", gold, cc, (5.8 * s, 0.2, 1.1), rot, 4.2 * s + 0.94)
    d.box("porta_espelho", d.m("espelho_fosco", a3.GLASS), cc, (3.7 * s, 4.1 * s, 0.12), rot, 0.05)
    d.box("porta_espelho", d.m("espelho_fosco_c", (0.84, 0.88, 0.94)), bl.loc(cc, rot, -0.5 * s, 0.08), (0.9 * s, 3.2 * s, 0.05), rot, 0.5, (0, 6))
    bl.mask(d, "porta_espelho", bl.loc(cc, rot, 0.0, 0.5), 4.2 * s + 1.9, rot, 1.1)
    d.reserve(pos[0], pos[1], 3.0)


def _kennel_room(z, d, h, T, name, room):
    """Canil (sala pequena): baias com grade de ouro velho na parede, palha fosca em tom do chão, tigelas."""
    rnd = d.rnd
    for (p, a) in h.rim(name, 8, 0.3, 0.7):
        d.blob(name, T[name][0], p, rnd.uniform(0.8, 1.6), 0.0224, 0.4)
    for j, (p, a) in enumerate(h.rim(name, 9, 1.02, 1.04, 0.5)):
        _kennel(d, p, wtang(a), j, 0.72)
    for j, (p, a) in enumerate(h.rim(name, 6, 0.8, 0.86, 0.55)):
        if not h.put(p, 0.8):
            continue
        if j % 2:
            d.cyl("canil_tigela", d.m("moldura", bl.OLD_GOLD), p, 0.34, 0.44, 0.2, 0.0, 8)
            d.cyl("canil_tigela", d.m("canil_vao", (0.2, 0.17, 0.22)), p, 0.36, 0.36, 0.02, 0.19, 8)
        else:
            a3.candelabra(d, p, 2.0, 1.1)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)


THEMES = dict(lm.THEMES, canil=_kennel_room)


def _common(z, d, h, T, halls, edges, ctx, skip_floor=()):
    """O que toda ala tem: porta de mármore nos vãos que a sim fecha, xadrez e pilastras, luz e espelhos nos corredores,
    a porta de espelho atrás de cada portal, e os salões de bando com o tema deles."""
    rnd = d.rnd
    for q in ctx["packs"]:                                     # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        lm.marble_gate(z, d, pos, t, width, T[near][1])
    door_arch(d, ctx["back"], ctx["out"])
    door_arch(d, ctx["next"], ctx["out2"], 1.15)
    for name, room in halls.items():
        if "shape" in room or name in skip_floor:
            continue
        a3.checker(d, room, T[name][1], 2.0 if room["r"] < 16 else 2.5)
        big = room["role"] in ("boss", "final")
        for (p, a) in th.wall_pts(h, name, int(room["r"] * (0.5 if big else 0.8))):
            if (Vector(p) - Vector(ctx["next"])).length < 6.0 or (Vector(p) - Vector(ctx["back"])).length < 6.0:
                continue
            lm._pilaster(d, p, a, rnd.uniform(2.6, 3.1))
    keep = [Vector(q[0]) for q in ctx["doors"]]

    def side(q, ang):
        v = Vector(q)
        if any((v - k).length < 6.0 for k in keep) or any((v - Vector(p)).length < 4.5 for p in ctx["packs"]):
            return
        if any("shape" in r and abs(v.y - r["pos"][1]) < r["shape"]["w"] * 0.5 + 1.0 and abs(v.x - r["pos"][0]) < r["shape"]["len"] * 0.5 + 1.0
               for r in halls.values()):
            return
        k = rnd.random()
        if k < 0.42:
            a3.standing_mirror(d, q, math.degrees(-ang), rnd.uniform(2.4, 2.9), 1.3, rnd.random() < 0.3)
        elif k < 0.78:
            a3.candelabra(d, q, 1.9)
        else:
            d.flag(q, bl.BUNTING[rnd.randrange(len(bl.BUNTING))], 3.8, math.degrees(-ang), tatter=False, w=0.9, drop=1.6)
    h.corridor(side, every=3.1)
    ent = ctx["entry_hall"]
    lm._candles(d, h, ent, 4, 0.8, 0.86, 2.1)
    lm._bunting(d, h, ent, 6)
    h.rings(ent, T[ent], (0.6,), y=a3.RING_Y, w=0.24)
    for name, theme in ctx["themes"].items():
        THEMES[theme](z, d, h, T, name, halls[name])


# ----------------------------------------------------------------------------------------------------------------
# Ala 1: Os Salões da Corte
# ----------------------------------------------------------------------------------------------------------------
def _throne(d, p, rot, s=1.0):
    d.box("trono", d.m("trono_veludo", a3.VELVET), p, (1.7 * s, 0.9, 1.4 * s), rot, 0.0)
    d.box("trono", d.m("trono_veludo", a3.VELVET), bl.loc(p, rot, 0.0, -0.55 * s), (1.7 * s, 2.8 * s, 0.3), rot, 0.0)
    d.box("trono", d.m("trono_ouro", bl.OLD_GOLD), bl.loc(p, rot, 0.0, -0.57 * s), (2.0 * s, 0.28, 0.36), rot, 2.8 * s)
    bl.mask(d, "trono", bl.loc(p, rot, 0.0, -0.38 * s), 2.8 * s + 0.9, rot, 1.1 * s)
    d.solid(p[0], p[1], 2.2 * s, 1.8 * s, 3.0, rot)


def corte(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1741)
    rnd = d.rnd
    hints, arenas = [], {}
    baile, adega = halls["baile"], halls["adega"]
    spots = [b["pos"] for b in baile["bosses"]]
    for q in spots:
        d.reserve(q[0], q[1], 2.5)
    aback = opposite(h, "adega")
    fa = [aback + math.radians(45.0 + 90.0 * k) for k in range(4)]
    fonts = [P(adega["pos"], FONT_D, math.degrees(a)) for a in fa]
    for q in fonts:
        d.reserve(q[0], q[1], 2.6)
    _common(z, d, h, T, halls, edges, ctx)
    # ---- Salão de Baile: o Conselho dos três Anfitriões ----
    name = "baile"
    x, y = baile["pos"]
    r = baile["r"]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    h.rings(name, T[name], (0.2, 0.62, 0.8), y=a3.RING_Y, w=0.28)
    d.blob("baile_roseta", T[name][0], (x, y), 3.0, rd.Y_PAD - 0.0004, 0.02, 32)
    for k in range(12):                                       # roseta: raios em tom escuro do próprio chão
        a = math.tau * k / 12
        d.strip("baile_roseta", T[name][1], [Vector(P((x, y), 0.6, math.degrees(a))), Vector(P((x, y), 2.9, math.degrees(a)))], 0.22, rd.Y_PAD, 0.0, True)
    rd.pads(d, T[name], [tuple(q) for q in spots], 2.0)
    lm._wall_mirrors(d, h, name, 30, 4.6, 2.1, "baile_parede")
    lm._candles(d, h, name, 12, 0.93, 0.96, 2.5)
    lm._bunting(d, h, name, 12, 5.6, 1.06)
    thrones = [P((x, y), r * 0.965, math.degrees(back + da)) for da in (-0.26, 0.0, 0.26)]
    for k, da in enumerate((-0.26, 0.0, 0.26)):               # os três cadeirões dos Anfitriões no fundo (na parede)
        _throne(d, thrones[k], wtang(back + da), 1.0 if k != 1 else 1.2)
    for b in baile["bosses"]:
        hints.append(_hint(b["id"], b["pos"], baile, clear, hall=name, center=[x, y], council=[list(q) for q in spots],
                           note="Conselho dos Anfitrioes: 3 chefes, um por pouso (`council`: 120 graus, a %.0f m do centro `center`); cadeiroes na parede, fora de clear_r" % COUNCIL_R))
    arenas[name] = _arena(baile, clear, council=[list(q) for q in spots], thrones=thrones)
    # ---- Adega da Sede: a Matriarca e as 4 fontes de vinho nas diagonais ----
    name = "adega"
    x, y = adega["pos"]
    r = adega["r"]
    wine = [d.m("patch_vinho_fosco_a", WINE_A), d.m("patch_vinho_fosco_b", WINE_B)]
    h.rings(name, T[name], (0.3, 0.86), y=a3.RING_Y, w=0.26)
    for i in range(12):
        p = P((x, y), rnd.uniform(3.0, r * 0.8), rnd.uniform(0, 360))
        if all(math.dist(p, q) > 3.6 for q in fonts):
            d.blob(name, wine[rnd.randrange(2)], p, rnd.uniform(0.4, 1.0), 0.0226, 0.45)
    for k, q in enumerate(fonts):
        d.blob("pouso_fonte", T[name][1], q, 3.3, rd.Y_PAD, 0.04, 26)
        bl.wine_fountain(z, d, q, FONT_S, "mask" if k % 2 == 0 else "jar")
    ms = h.mouths(name)
    n = 22
    for j in range(n):                                        # tonéis e castiçais na parede, fora das bocas e do portal
        a = math.tau * (j + 0.5) / n
        if any(_adiff(a, m) < 0.5 for m in ms) or _adiff(a, aback) < 0.42:
            continue
        p = P((x, y), r * 0.92, math.degrees(a))
        if j % 3 == 2:
            a3.candelabra(d, p, 2.2, 1.2)
            d.solid(p[0], p[1], 0.55, 0.55, 2.0)
        else:
            rot = wtang(a) + 90.0
            a3.tun(d, p, rot, 1.2, 2.4)
            d.solid(p[0], p[1], 2.4, 2.4, 2.6, rot)
    lm._bunting(d, h, name, 8, 5.0, 1.07)
    hints.append(_hint("boss_thirst_matriarch", adega["pos"], adega, CELLAR_CLEAR, hall=name, fonts=[list(q) for q in fonts], font_r=round(2.7 * FONT_S, 2),
                       note="Matriarca da Sede: 4 fontes de vinho (bacia com colisor, lote det_vcol_vinho) nas diagonais, a %.0f m do centro (`fonts`); clear_r fica por dentro delas; portal da ala 2 no fundo" % FONT_D))
    arenas[name] = _arena(adega, CELLAR_CLEAR, fonts=[list(q) for q in fonts], font_r=round(2.7 * FONT_S, 2))
    th._finish(z, d)
    return {"hints": hints, "arenas": arenas}


# ----------------------------------------------------------------------------------------------------------------
# Ala 2: O Desfile dos Espelhos
# ----------------------------------------------------------------------------------------------------------------
def _kennel(d, p, rot, k=0, s=1.0, flags=False):
    """Canil na parede: vão escuro com grade de ouro velho, frontão com a máscara e (na avenida) duas flâmulas."""
    gold, dark = d.m("moldura", bl.OLD_GOLD), d.m("canil_vao", (0.2, 0.17, 0.22))
    st = d.m("baile_marmore_c", lm.L_STONE_L)
    d.box("canil", st, p, (4.2 * s, 2.9 * s, 1.6), rot, 0.0)
    d.box("canil", dark, bl.loc(p, rot, 0.0, 0.72), (3.0 * s, 2.2 * s, 0.2), rot, 0.0)
    for i in range(6):
        d.cyl("canil", gold, bl.loc(p, rot, (-1.25 + i * 0.5) * s, 0.86), 0.06, 0.06, 2.2 * s, 0.0, 4)
    d.box("canil", gold, bl.loc(p, rot, 0.0, 0.86), (3.2 * s, 0.14, 0.14), rot, 2.2 * s)
    d.box("canil", gold, p, (4.5 * s, 0.24, 1.9), rot, 2.9 * s)
    d.cyl("canil", st, p, 1.5 * s, 0.0, 1.2 * s, 2.9 * s + 0.24, 4, rot + 45.0)
    bl.mask(d, "canil", bl.loc(p, rot, 0.0, 0.84), 3.2 * s, rot, 0.7 * s)
    if flags:
        col = bl.BUNTING[k % len(bl.BUNTING)]
        for sd in (-1, 1):
            d.flag(bl.loc(p, rot, sd * 2.5, 0.2), col, 4.6, rot, tatter=False, w=0.9, drop=1.8)


def _parade(z, d, T, name, room, hints, arenas):
    """Avenida do Desfile: passarela de 50 x 20 m. Xadrez, o tapete do desfile no eixo (tons do chão), 4 canis nas
    laterais (2 por lado) com o pouso de cada um, arquibancadas e bandeirolas na parede (por fora do chão)."""
    sh = room["shape"]
    c = Vector(room["pos"])
    u = Vector((math.cos(math.radians(sh["deg"])), math.sin(math.radians(sh["deg"]))))
    n = Vector((-u.y, u.x))
    L2, W2 = sh["len"] * 0.5, sh["w"] * 0.5
    at = lambda s, t: (c.x + u.x * s + n.x * t, c.y + u.y * s + n.y * t)
    arot = along(u.x, u.y)                                     # x local = eixo da avenida

    def facing(p):                                             # rotação de uma peça na parede lateral: a frente (+yb) olha para o eixo
        return arot if (Vector(bl.loc(p, arot, 0.0, 1.0)) - c).length < (Vector(p) - c).length else arot + 180.0
    tones = T[name]
    step = 2.5
    for i in range(-int(L2 / step) - 1, int(L2 / step) + 2):
        for j in range(-int(W2 / step) - 1, int(W2 / step) + 2):
            s, t = i * step, j * step
            if (i + j) % 2 or abs(t) > W2 * 0.86 - step * 0.5 or abs(t) < 3.4:
                continue
            if abs(s) > L2 - W2 and math.hypot(abs(s) - (L2 - W2), t) > W2 * 0.86 - step * 0.6:
                continue
            d.box("xadrez", tones[1], at(s, t), (step, 0.0006, step), arot, 0.0212)
    d.strip("desfile_tapete", tones[0], [Vector(at(s, 0.0)) for s in (-L2 + 3.0, -L2 * 0.5, 0.0, L2 * 0.5, L2 - 3.0)], 6.0, 0.0222, 0.0)
    for t in (-3.0, 3.0):
        d.strip("desfile_tapete", tones[1], [Vector(at(s, t)) for s in (-L2 + 3.0, 0.0, L2 - 3.0)], 0.3, 0.0226, 0.0)
    for s in (-18.0, -12.0, 12.0, 18.0):                       # losangos do tapete
        d.blob("desfile_tapete", tones[1], at(s, 0.0), 1.2, 0.0226, 0.0, 4, sx=1.5, rot=arot)
    d.blob("desfile_tapete", tones[1], at(0.0, 0.0), 2.6, 0.0226, 0.0, 28)
    d.blob("desfile_tapete", tones[0], at(0.0, 0.0), 2.1, 0.023, 0.0, 28)
    kennels, k = [], 0
    for s in (-KENNEL_S, KENNEL_S):
        for sd in (-1, 1):
            wall = at(s, sd * (W2 + 0.5))
            _kennel(d, wall, facing(wall), k, 1.0, True)
            q = at(s, sd * KENNEL_IN)
            d.blob("pouso_canil", tones[1], q, 1.9, rd.Y_PAD, 0.04, 20)
            d.blob("pouso_canil", tones[0], q, 1.2, rd.Y_PAD + 0.0002, 0.04, 16)
            d.reserve(q[0], q[1], 2.2)
            kennels.append(q)
            k += 1
    wood, cush = d.m("bancada", a3.WOOD), d.m("bancada_almofada", (0.56, 0.44, 0.62))
    for sd in (-1, 1):
        for s0 in (-19.0, -13.0, 13.0, 19.0):                  # arquibancadas na parede (por fora do chão), longe dos canis
            for row, (off, hh) in enumerate(((1.3, 1.7), (2.3, 2.4))):
                p = at(s0, sd * (W2 + off))
                d.box("bancada", wood, p, (5.0, hh, 1.0), arot, 0.0)
                d.box("bancada", cush, p, (4.5, 0.1, 0.7), arot, hh)
        for j, s in enumerate((-22.0, -16.0, -10.5, 0.0, 10.5, 16.0, 22.0)):
            p = at(s, sd * (W2 + 0.4))
            d.flag(p, bl.BUNTING[(j + (sd > 0)) % len(bl.BUNTING)], 5.4, facing(p) + 90.0, tatter=False, w=1.0, drop=2.0)
        for s in (-21.0, -10.5, 0.0, 10.5, 21.0):               # castiçais na beira (fora da faixa livre)
            p = at(s, sd * (W2 - 0.7))
            a3.candelabra(d, p, 2.4, 1.3)
            d.solid(p[0], p[1], 0.6, 0.6, 2.2)
    clear = 8.5
    b = room["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], room, clear, hall=name, kennels=[list(q) for q in kennels], arena={"len": sh["len"], "w": sh["w"], "deg": sh["deg"]},
                       note="Alfa do Desfile: avenida de 50 x 20 m (eixo `arena.deg`); 4 canis nas laterais, pousos ABSOLUTOS em `kennels` (2 por lado, 12 m entre eles, a %.1f m do eixo); clear_r = meia largura livre" % KENNEL_IN))
    arenas[name] = _arena(room, clear, kennels=[list(q) for q in kennels], shape=dict(sh))


def _island(d, q, rot, r=ISLAND_R):
    """Ilha de espelho: disco de vidro FOSCO deitado com aro de ouro velho (anda-se por cima)."""
    d.blob("ilha_espelho", d.m("patch_ilha_aro", bl.OLD_GOLD), q, r + 0.26, rd.Y_PAD, 0.0, 36)
    d.blob("ilha_espelho", d.m("patch_ilha_vidro", a3.GLASS), q, r, rd.Y_PAD + 0.0006, 0.0, 36)
    d.blob("ilha_espelho", d.m("patch_ilha_brilho", (0.84, 0.88, 0.94)), (q[0] - r * 0.22, q[1] - r * 0.2), r * 0.42, rd.Y_PAD + 0.0012, 0.2, 14, sx=1.6, rot=rot + 30.0)
    d.blob("ilha_espelho", d.m("patch_ilha_brilho", (0.84, 0.88, 0.94)), (q[0] + r * 0.36, q[1] + r * 0.34), r * 0.16, rd.Y_PAD + 0.0012, 0.2, 10, sx=1.8, rot=rot + 30.0)
    d.reserve(q[0], q[1], r + 0.5)


def _lake(z, d, h, T, name, room, ctx, hints, arenas):
    """Lago dos Espelhos: espelho d'água raso (tinta fosca escura, ANDÁVEL) com 5 ilhas de espelho e pontes de porcelana
    pintadas; espelhos altos, cristais e castiçais na parede."""
    rnd = d.rnd
    x, y = room["pos"]
    r = room["r"]
    tones = T[name]
    back = opposite(h, name)
    bdeg = math.degrees(back)
    isl = [(x, y)] + [P((x, y), ISLAND_D, bdeg + 45.0 + 90.0 * k) for k in range(4)]
    for q in isl:
        d.reserve(q[0], q[1], ISLAND_R + 0.5)
    h.rings(name, tones, (0.78, 0.86, 0.93), y=a3.RING_Y, w=0.16)                 # ondas paradas (tons da própria água)
    for i in range(30):                                        # reflexos: riscos curtos e finos em tom claro da água
        q = P((x, y), rnd.uniform(4.5, r * 0.84), rnd.uniform(0, 360))
        if any(math.dist(q, s) < ISLAND_R + 1.2 for s in isl):
            continue
        d.strip("lago_reflexo", tones[0], [Vector((q[0] - 0.9, q[1])), Vector(q), Vector((q[0] + 0.9, q[1]))], 0.14, 0.0226, 0.0, "point")
    por, por_d = d.m("patch_porcelana", PORCELAIN), d.m("patch_porcelana_e", tuple(c * 0.84 for c in PORCELAIN))

    def bridge(a, b):
        d.strip("lago_ponte", por_d, [Vector(a), Vector(b)], 1.9, 0.0222, 0.0)
        d.strip("lago_ponte", por, [Vector(a), Vector(b)], 1.4, 0.0226, 0.0)
    for q in isl[1:]:                                          # pontes de porcelana (pintadas): centro -> cada ilha
        bridge((x, y), q)
    ends = [P((x, y), r * 0.97, math.degrees(m)) for m in h.mouths(name)] + [tuple(ctx["next"])]
    for e in ends:                                             # cais de cada boca (e do portal) até a ilha mais próxima
        bridge(e, min(isl[1:], key=lambda s: math.dist(s, e)))
    for k, q in enumerate(isl):
        _island(d, q, 40.0 * k)
    lm._wall_mirrors(d, h, name, 30, 4.8, 2.2, "lago_parede")
    for j, (p, a) in enumerate(h.rim(name, 14, 0.93, 0.96, 0.5)):
        if _adiff(a, back) < 0.4 or not h.put(p, 0.9):
            continue
        if j % 2:
            d.crystal(p, rnd.uniform(1.1, 1.5), (0.86, 0.9, 0.98))
            d.solid(p[0], p[1], 1.2, 1.2, 2.0)
        else:
            a3.candelabra(d, p, 2.5, 1.3)
            d.solid(p[0], p[1], 0.6, 0.6, 2.2)
    clear = round(r * 0.8, 1)
    b = room["bosses"][0]
    hints.append(_hint(b["id"], b["pos"], room, clear, hall=name, islands=[list(q) for q in isl], island_r=ISLAND_R, walkable_water=True,
                       note="Noiva dos Espelhos: 5 ilhas de espelho FIXAS (`islands`: centro + 4 a %.0f m, raio %.0f, vao de %.0f m entre as bordas). O lago e chao ANDAVEL (agua pintada, sem colisor); portal da ala 3 no fundo" % (ISLAND_D, ISLAND_R, ISLAND_D - 2 * ISLAND_R)))
    arenas[name] = _arena(room, clear, islands=[list(q) for q in isl], island_r=ISLAND_R, walkable_water=True)


def desfile(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1759)
    hints, arenas = [], {}
    av = halls["desfile"]
    d.reserve(av["pos"][0], av["pos"][1], 3.0)
    _common(z, d, h, T, halls, edges, ctx, skip_floor=("lago",))
    _parade(z, d, T, "desfile", av, hints, arenas)
    _lake(z, d, h, T, "lago", halls["lago"], ctx, hints, arenas)
    th._finish(z, d)
    return {"hints": hints, "arenas": arenas}


DRESS = {"corte": corte, "desfile": desfile}


# ----------------------------------------------------------------------------------------------------------------
# Ala 3: rift_heart (build_dungeons). DECISÃO DO USUÁRIO 2026-12-10: o mapa de sempre + só a Estufa. A `chegada` antiga, o
# limiar, o gargalo e a arena do Eco saem do act3_dress.heart com os MESMOS salões, ligações e sorteio de antes (pétalas,
# lascas, cristais, coroa: iguais); aqui entram a `entrada` nova, 2 salões de bando, a Estufa da Vessaline, a porta, os 8
# bandos e os blocos "dungeon" / "raid_wing". Os salões novos usam a mesma linguagem (espelho fosco + borda de pétalas).
# ----------------------------------------------------------------------------------------------------------------
ESTUFA_MARK = "r1_estufa_partida"              # WorldState: ligada na transição da Vessaline (GDD R-N2 `world_mark`)
ESTUFA_TAGS = ("estufa_inteira", "estufa_partida")      # lotes de estado (malhas det_<tag>_*): no_mark / mark
ESTUFA_RING = 15.0                             # roda de mastros da estufa (m do centro)
BUD_D, STAGE_D, STAGE_R, RETREAT_D = 10.0, 10.0, 3.0, 14.0
OLD_ROOMS = ("limiar", "coracao", "chegada")   # a ordem do build de antes (o sorteio do acabamento depende dela)
OLD_ROADS = ("corredor_0", "corredor_1")
# (onde, fração do corredor a partir do 1º salão | None = centro do salão, monstros, notável)
W3_PACKS = [
    ("entrada>a1", 0.5, [("living_censer_court", 3)], None),                            # até a Estufa: 3 de incensários + 2 de convertidos
    ("a1", None, [("convert_court", 4)], None),
    ("a1>a2", 0.5, [("living_censer_court", 4)], None),
    ("a2", None, [("convert_court", 3)], None),
    ("a2>estufa", 0.4, [("living_censer_court", 3)], "veil_singer_court"),
    ("estufa>chegada", 0.52, [("chorister_court", 3)], "choir_maestro_court"),          # depois da Vessaline: coristas + 2 de elite
    ("chegada", None, [("convert_court", 4)], "veil_singer_court"),
    ("limiar>coracao", 0.34, [("convert_court", 4)], "choir_maestro_court"),            # guarda de honra do Eco (o gargalo, z ~ 14)
]
W3_ROUTE = ["entrada", "a1", "a2", "estufa", "chegada", "limiar", "coracao"]
W3_ROLES = {"entrada": "entry", "a1": "trash", "a2": "trash", "estufa": "boss", "chegada": "trash", "limiar": "trash", "coracao": "final"}
W3_GATE = ("gate_1", "estufa", "chegada")      # abre quando a Vessaline cai (logo depois da boca da Estufa)


def _planter(d, p, rot, k=0):
    """Canteiro de roseira na parede: caixa de mármore, a moita e as rosas (pétalas do Coração)."""
    d.box("canteiro", d.m("baile_marmore_c", lm.L_STONE_L), p, (2.2, 0.6, 1.0), rot, 0.0)
    d.rock("canteiro", d.m("roseira", LEAF), p, 0.85, 0.5, 0.8, 1.2, rot)
    d.rock("canteiro", d.m("roseira_e", LEAF_D), bl.loc(p, rot, 0.5, 0.0), 0.6, 0.6, 0.8)
    for i in range(5):
        q = bl.loc(p, rot, -0.8 + i * 0.4, 0.25 if i % 2 else -0.2)
        col = a3.PETALS[(i + k) % 3]
        d.cyl("canteiro", d.m("petala_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col), q, 0.16, 0.05, 0.2, 1.05 + 0.12 * (i % 2), 5)


def _at_dist(poly, c, dist):
    """Ponto (e tangente) da polilinha onde ela cruza a distância `dist` de `c`, andando do começo."""
    for a, b in zip(poly, poly[1:]):
        da, db = (a - c).length, (b - c).length
        if (da - dist) * (db - dist) <= 0.0 and da != db:
            k = (dist - da) / (db - da)
            return a + (b - a) * k, (b - a).normalized()
    return poly[len(poly) // 2], (poly[-1] - poly[0]).normalized()


def _at_frac(poly, f):
    """Ponto da polilinha na fração `f` do comprimento."""
    total = sum((b - a).length for a, b in zip(poly, poly[1:]))
    acc = 0.0
    for a, b in zip(poly, poly[1:]):
        seg = (b - a).length
        if acc + seg >= total * f and seg > 0.0:
            return a + (b - a) * ((total * f - acc) / seg)
        acc += seg
    return poly[-1]


def heart_w3(z, rooms, edges):
    """Gancho do build_dungeons para o rift_heart: o acabamento de sempre (chegada antiga, limiar, arena do Eco) e a ala 3."""
    import build_dg60 as dg
    from zone_lib import poly_dist
    # ---- o mapa de sempre: mesmos salões, ligações e corredores de antes (o resto do mapa não entra no sorteio) ----
    roads = z.road_polys
    new_polys = [poly for k, poly in roads.items() if k not in OLD_ROADS]
    z.road_polys = {k: roads[k] for k in OLD_ROADS}
    a3.heart(z, {k: rooms[k] for k in OLD_ROOMS}, edges[:2],
             skip=lambda p: any(poly_dist(Vector(p), poly) < 4.6 for poly in new_polys))      # a boca nova na chegada antiga
    z.road_polys = roads
    eco_hint = z.data["boss_hint"]
    d, h, T = rd.begin(z, rooms, edges, 1777)
    rnd = d.rnd
    name = "estufa"
    room = rooms[name]
    x, y = room["pos"]
    r = room["r"]
    tones = T[name]
    clear = round(r * rd.CLEAR, 1)
    back = opposite(h, name)
    bdeg = math.degrees(back)
    # ---- corredores, porta e bandos ----
    corridors, lens, polys = [], {}, {}
    for i, (a, b) in enumerate(edges):
        poly = list(z.road_polys["corredor_%d" % i])
        ca, cb = Vector(rooms[a]["pos"]), Vector(rooms[b]["pos"])
        if (poly[0] - ca).length > (poly[-1] - ca).length:
            poly.reverse()
        cp, ct = dg._choke(poly, ca, rooms[a]["r"], cb, rooms[b]["r"])
        mid = min(poly, key=lambda q: abs((q - ca).length - (q - cb).length))
        key = dg._key(a, b)
        polys[key] = poly
        lens[frozenset((a, b))] = dg._poly_len(poly)
        corridors.append({"a": a, "b": b, "mid": [round(mid.x, 2), round(mid.y, 2)], "choke": [round(cp.x, 2), round(cp.y, 2), round(along(-ct.y, ct.x), 1)],
                          "len": round(dg._poly_len(poly), 1), "w": 6.75, "shortcut": False})
    gid, ga, gb = W3_GATE
    gp, gt = _at_dist(polys[dg._key(ga, gb)], Vector(rooms[ga]["pos"]), rooms[ga]["r"] + 4.0)
    lm.marble_gate(z, d, (gp.x, gp.y), (gt.x, gt.y), dg.DOOR_W, T[ga][1])
    gates = [{"id": gid, "from": ga, "to": gb, "after_encounter": 1, "after_ids": ["boss_vessaline"],
              "choke": [round(gp.x, 2), round(gp.y, 2), round(along(-gt.y, gt.x), 1), dg.DOOR_W]}]
    packs = []
    for n, (at, frac, mobs, notable) in enumerate(W3_PACKS, 1):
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
    bosses = [{"order": 1, "encounter": 1, "hall": "estufa", "id": "boss_vessaline", "spawner": find("boss_vessaline"), "pos": [round(x, 2), round(y, 2)]},
              {"order": 2, "encounter": 2, "hall": "coracao", "id": "boss_sylvare_echo", "spawner": find("boss_sylvare_echo"),
               "pos": [round(v, 2) for v in rooms["coracao"]["pos"]]}]
    walk = sum(lens[frozenset(e)] for e in zip(W3_ROUTE, W3_ROUTE[1:]))
    z.data["dungeon"] = {
        "halls": {n: [round(rooms[n]["pos"][0], 2), round(rooms[n]["pos"][1], 2), rooms[n]["r"], W3_ROLES[n]] for n in W3_ROUTE},
        "route": list(W3_ROUTE), "edges": [list(e) for e in edges], "shortcuts": [], "gates": gates, "packs": packs, "bosses": bosses,
        "path_len_m": round(walk, 1), "path_len_one_wing_m": round(walk, 1), "corridors": corridors,
    }
    # ---- entrada e os 2 salões de bando: a linguagem do Coração (lascas de espelho fosco + borda de pétalas), a porta de
    # espelho atrás do portal da chegada e castiçais; os corredores novos com cristais e pétalas, como os de sempre ----
    spawn = Vector(z.data["spawn"])
    ex = Vector(z.data["portals"][0]["pos"])
    door_arch(d, (ex.x, ex.y), tuple((ex - spawn).normalized()))
    for n2 in ("entrada", "a1", "a2"):
        rm = rooms[n2]
        for i in range(int(rm["r"] * 2.2)):
            q = P(rm["pos"], rnd.uniform(0.5, rm["r"] * 0.84), rnd.uniform(0, 360))
            d.blob(n2, T[n2][i % 2], q, rnd.uniform(1.2, 3.0), 0.0222 + (i % 2) * 0.0004, 0.12, rnd.randint(4, 6), sx=rnd.uniform(1.0, 1.6), rot=rnd.uniform(0, 180))
        for j, (p, a) in enumerate(h.rim(n2, int(rm["r"] * 1.9), 1.0, 1.04, 0.36)):
            if (Vector(p) - ex).length > 6.5:
                a3.petal(d, p, a, rnd.uniform(2.4, 3.6), a3.PETALS[j % 3])
        for j, (p, a) in enumerate(h.rim(n2, int(rm["r"] * 1.3), 1.1, 1.16, 0.3)):
            if (Vector(p) - ex).length > 6.5:
                a3.petal(d, p, a, rnd.uniform(3.6, 5.0), a3.PETALS[(j + 1) % 3], 30.0)
        for j, (p, a) in enumerate(h.rim(n2, 5, 0.86, 0.9, 0.55)):
            if (Vector(p) - ex).length > 5.0 and h.put(p, 0.8):
                a3.candelabra(d, p, 2.1, 1.1)
                d.solid(p[0], p[1], 0.5, 0.5, 2.0)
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
            if rnd.random() < 0.5:
                d.crystal((q.x, q.y), rnd.uniform(0.7, 1.1), (0.96, 0.86, 0.94))
            else:
                a3.petal(d, (q.x, q.y), math.atan2(t.y, t.x), rnd.uniform(1.2, 2.0), a3.PETALS[rnd.randrange(3)], 10.0)
    # ---- a Estufa: pontos da mecânica, chão, parede ----
    retreat = P((x, y), RETREAT_D, bdeg)
    buds = [P((x, y), BUD_D, bdeg + 90.0 * k) for k in range(4)]
    stages = [P((x, y), STAGE_D, bdeg + 45.0 + 90.0 * k) for k in range(4)]
    for q in buds + stages + [retreat]:
        d.reserve(q[0], q[1], 3.2)
    a3.checker(d, room, tones[1], 2.5)
    h.rings(name, tones, (0.26, 0.9), y=a3.RING_Y, w=0.26)
    d.blob("estufa_estrado", tones[0], (x, y), 3.2, rd.Y_PAD - 0.0004, 0.02, 32)
    for q in stages:                                           # os 4 palcos seguros (r 3)
        d.blob("ilha", tones[1], q, STAGE_R, rd.Y_PAD - 0.0004, 0.04, 26)
        d.blob("ilha", tones[0], q, STAGE_R - 0.35, rd.Y_PAD, 0.04, 26)
    soil = d.m("patch_canteiro_terra", (0.42, 0.36, 0.38))
    for q in buds:                                             # os 4 canteiros dos botões (pouso baixo, sem colisor: o lacaio nasce aqui)
        d.blob("canteiro_botao", tones[1], q, 2.2, rd.Y_PAD, 0.03, 22)
        d.blob("canteiro_botao", soil, q, 1.6, rd.Y_PAD + 0.0004, 0.06, 18)
        for k in range(8):
            d.cyl("canteiro_botao", d.m("baile_marmore_c", lm.L_STONE_L), P(q, 1.75, 45.0 * k), 0.32, 0.26, 0.22, 0.0, 5, 45.0 * k)
    d.blob("estufa_recuo", tones[1], retreat, 2.0, rd.Y_PAD, 0.03, 20)                  # o pouso do recuo (fundo)
    d.blob("estufa_recuo", tones[0], retreat, 1.3, rd.Y_PAD + 0.0002, 0.03, 16)
    lm._wall_mirrors(d, h, name, 24, 4.8, 2.5, "estufa_vidro")  # as vidraças da estufa (na parede)
    for j, (p, a) in enumerate(h.rim(name, 30, 1.1, 1.16, 0.3)):
        a3.petal(d, p, a, rnd.uniform(3.4, 4.8), a3.PETALS[j % 3], 30.0)
    ms = h.mouths(name)
    n = 20
    for j in range(n):                                         # canteiros de roseira e castiçais na parede (fora de clear_r)
        a = math.tau * (j + 0.5) / n
        if any(_adiff(a, m) < 0.45 for m in ms):
            continue
        p = P((x, y), r * 0.925, math.degrees(a))
        if j % 4 == 3:
            a3.candelabra(d, p, 2.4, 1.25)
            d.solid(p[0], p[1], 0.6, 0.6, 2.2)
        else:
            _planter(d, p, wtang(a), j)
            d.solid(p[0], p[1], 2.2, 1.0, 1.4, wtang(a))
    # a roda de mastros (lote neutro, sem colisor): 16 mastros com o varal; vãos abertos nas bocas
    N = 16
    gold = d.m("moldura", bl.OLD_GOLD)
    pole = [P((x, y), ESTUFA_RING, bdeg + 360.0 * (k + 0.5) / N) for k in range(N)]
    for q in pole:
        d.cyl("estufa_mastro", gold, q, 0.11, 0.08, 3.3, 0.0, 6)
        d.cyl("estufa_mastro", gold, q, 0.2, 0.0, 0.4, 3.3, 4, 45.0)
        d.cyl("estufa_mastro", d.m("baile_marmore_c", lm.L_STONE_L), q, 0.3, 0.22, 0.16, 0.0, 6)

    def open_span(k):                                          # vão virado para uma boca fica aberto
        am = math.radians(bdeg + 360.0 * (k + 1.0) / N)
        return any(_adiff(am, m) < 0.3 for m in ms)
    spans = [k for k in range(N) if not open_span(k)]
    th._finish(z, d)
    # Estado 1 (no_mark): o vidro inteiro = faixa de vidraça fosca entre os mastros e sanefas de seda. Estado 2 (mark): o vidro
    # caiu = cacos no chão (tinta fosca) e montes de cacos de pé com colisor BAIXO de estágio, por fora dos palcos e dos
    # canteiros. Lotes com `tag` são só desenho; os colisores dos cacos levam `mark` (MapGeometry.stage_on / WorldState).
    d1 = Dress(z, 1783, tag=ESTUFA_TAGS[0])
    d2 = Dress(z, 1787, tag=ESTUFA_TAGS[1])
    glass1 = d1.m("espelho_fosco", a3.GLASS)
    for k in spans:
        a, b = Vector(pole[k]), Vector(pole[(k + 1) % N])
        col = SILK[k % 3]
        rot = along((b - a).x, (b - a).y)
        L = (b - a).length
        mid = (a + b) * 0.5
        d1.box("estufa_vidraca", glass1, (mid.x, mid.y), (L - 0.3, 1.0, 0.06), rot, 2.25)
        d1.box("estufa_vidraca", d1.m("moldura", bl.OLD_GOLD), (mid.x, mid.y), (L - 0.2, 0.08, 0.1), rot, 2.2)
        d1.box("estufa_vidraca", d1.m("moldura", bl.OLD_GOLD), (mid.x, mid.y), (L - 0.2, 0.08, 0.1), rot, 3.25)
        cm = d1.m("pano_seda_%d" % (k % 3), col)
        hm = d1.m("pano_seda_%d_barra" % (k % 3), tuple(c * 0.84 for c in col))
        d1.cloth("estufa_sanefa", cm, (a.x, a.y), L, 0.9, rot, 1.3, 0.0, "swallow", hm)
        for s in (0.25, 0.75):                                 # estado 2: tocos de vidro no varal
            q = a + (b - a) * s
            d2.box("estufa_toco", d2.m("espelho_fosco", a3.GLASS), (q.x, q.y), (0.5, 0.45, 0.06), rot, 2.8, (0, 18 if s < 0.5 else -22))
    shards, glass2, glass2d = [], d2.m("patch_caco", a3.GLASS), d2.m("patch_caco_e", tuple(c * 0.8 for c in a3.GLASS))
    rnd2 = d2.rnd
    for k in range(8):                                         # 8 montes de cacos entre palcos e canteiros (r 14,2), menos nas bocas
        ang = bdeg + 22.5 + 45.0 * k
        if any(_adiff(math.radians(ang), m) < 0.32 for m in ms):
            continue
        q = P((x, y), 14.2, ang)
        if math.dist(q, retreat) < 4.5:
            continue
        for i in range(5):
            s = P(q, rnd2.uniform(0.0, 0.8), rnd2.uniform(0, 360))
            d2.cyl("estufa_caco", d2.m("espelho_fosco", a3.GLASS), s, rnd2.uniform(0.22, 0.4), 0.0, rnd2.uniform(0.6, 1.3), 0.0, 3, rnd2.uniform(0, 120), (rnd2.uniform(-22, 22), rnd2.uniform(-22, 22)))
        shards.append(q)
    for i in range(60):                                        # cacos deitados (tinta fosca), fora dos palcos, canteiros e do miolo
        q = P((x, y), rnd2.uniform(4.0, r * 0.84), rnd2.uniform(0, 360))
        if any(math.dist(q, s) < STAGE_R + 0.6 for s in stages) or any(math.dist(q, s) < 2.6 for s in buds):
            continue
        d2.blob("estufa_caco_chao", glass2 if i % 3 else glass2d, q, rnd2.uniform(0.3, 0.75), 0.026 + (i % 2) * 0.0004, 0.5, 5, sx=rnd2.uniform(1.2, 2.4), rot=rnd2.uniform(0, 180))
    d1.flush()
    d2.flush()
    for q in shards:                                           # colisor baixo de estágio: só vale com a marca
        z.data["obstacles"].append({"kind": "pillar", "pos": [round(q[0], 2), round(q[1], 2)], "size": [2.2, 1.0, 2.2], "rot": 0.0,
                                    "visible": False, "mark": ESTUFA_MARK})
    z.data["stage_tags"] = [{"tag": ESTUFA_TAGS[0], "no_mark": ESTUFA_MARK}, {"tag": ESTUFA_TAGS[1], "mark": ESTUFA_MARK}]
    vess = {"id": "boss_vessaline", "pos": [round(x, 2), round(y, 2)], "arena_r": r, "clear_r": clear, "hall": name,
            "vess_retreat": [round(retreat[0], 2), round(retreat[1], 2)],
            "buds": [[round(q[0], 2), round(q[1], 2)] for q in buds], "islands": [[round(q[0], 2), round(q[1], 2)] for q in stages], "island_r": STAGE_R,
            "shards": [[round(q[0], 2), round(q[1], 2)] for q in shards], "shard_r": 1.1, "mark": ESTUFA_MARK, "risen": "boss_vessaline_risen",
            "note": "Vessaline: `vess_retreat` no fundo (%.0f m do centro); `buds` = 4 canteiros dos veil_bud (r %.0f); `islands` = 4 palcos do Palco Seguro (r %.0f, no chao partido); `shards` = montes de cacos com colisor baixo so com a marca `mark` (fora dos palcos)" % (RETREAT_D, BUD_D, STAGE_R)}
    z.data["boss_hint_vessaline"] = vess                        # o `boss_hint` do mapa continua o dicionário do Eco (testes e catálogo leem assim)
    arenas = {
        "estufa": dict({k: v for k, v in vess.items() if k not in ("id", "note", "hall", "arena_r")}, r=r, encounter=1, bosses=["boss_vessaline"]),
        "coracao": {"pos": list(eco_hint["pos"]), "r": eco_hint["arena_r"], "clear_r": eco_hint["clear_r"], "encounter": 2, "bosses": ["boss_sylvare_echo"],
                    "pedestals": eco_hint["pedestals"], "islands": eco_hint["islands"], "island_r": eco_hint["island_r"]},
    }
    z.data["raid_wing"] = {
        "id": "rift_heart", "wing": 3, "name": "O Coração do Jardim", "prev": "rift_heart_w2", "next": "",
        "arrive": list(z.data["spawn"]), "arrive_back": list(z.data["spawn"]), "portals": {p["id"]: list(p["pos"]) for p in z.data["portals"]},
        "arenas": arenas, "gates": gates,
        "floor_states": [{"hall": "estufa", "mark": ESTUFA_MARK, "tags": {"no_mark": ESTUFA_TAGS[0], "mark": ESTUFA_TAGS[1]},
                          "note": "malhas det_<tag>_*: estufa_inteira (vidraca e sanefas no varal) some com a marca; estufa_partida (cacos) aparece com ela. Tambem em data['stage_tags']"}],
    }
    print("raid rift_heart (ala 3): chegada", z.data["spawn"], "estufa", room["pos"], "porta", gates[0]["choke"], "bandos", [(p["at"], p["pos"]) for p in packs],
          "caminho", round(walk, 1))


DRESS_DUNGEON = {"rift_heart": heart_w3}
