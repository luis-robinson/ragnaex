"""Forja Profunda de Kharzun (`rift_kharzun`, pacote M3; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3.2): a Fenda
de Kharzun refeita em masmorra grande. O build_dg60.py carrega este arquivo sozinho (RID, ENTRY, DRESS).

FORTALEZA-FORJA: a chegada cai nas galerias do oeste; a ala A dá a volta pelos tambores, pelo acampamento e pelo paiol e
volta ao pátio de tiro do Mestre Besteiro (atalho 1 até a chegada); a Ponte da Forja (o evento, "O Anão Ferreiro") cruza o
canal de escória em linha reta até a bifurcação; ala B pelo norte (o covil do Clã do Lobo, Ulgra) e ala C pelo miolo (as
fornalhas, Kragmar), as duas dão no salão do Selo; a ala D contorna pelo leste até o pátio de guerra de Ghar (atalho 2
volta ao Selo); a guarda dos clãs e o trono de Durgash no sudeste.

Evento `escort`: `dungeon.event.route` = o caminho do anão de uma porta à outra, pelo MEIO da ponte (o 1º e o último ponto
ficam 3 m para dentro de cada porta, fora da caixa que a fecha). A escória é superfície plana `glow_lava` (th.slag_pool,
colide como água) dos dois lados da ponte, com parapeito sólido: nunca no caminho.

Regras de chão (zonas.md "Cor do chão"): tinta só em tons do próprio chão; vermelho da Horda só em pano (volume).
"""
import math

from mathutils import Vector

import act2_dress
import act3_dress as a3
import act5_dress as a5
import rift_dress as rd
import throne_dress as th
from act2_dress import floor_tone_colors
from act3_dress import P, opposite, stains
from act4_dress import loc
from dg60_dress import door_gate
from rift_dress import (EMBER, K_BRONZE, K_HIDE, K_IRON, K_RED, K_STONE, K_STONE_D, K_STONE_L, K_WOOD, anvil, furnace, ingots,
                        war_drum)
from zone_lib import along

RID = "rift_kharzun"
wtang = a3.tang
BONE = (0.86, 0.82, 0.7)
TOTEM = (K_RED, BONE, K_BRONZE)
SEAMS = {"entry": 3, "trash": 3, "event": 4, "fork": 3, "boss": 5, "seal": 4, "antechamber": 4, "final": 7}
BRIDGE_HALF = 3.6            # do eixo da ponte até o parapeito
POOL_OFF, POOL_STEP, POOL_R = 7.8, 6.6, 3.7      # canal de escória: 3 discos de cada lado da ponte

ENTRY = {
    "name": "Forja Profunda de Kharzun", "seed": 113, "dress": "forja_profunda",
    "rock": (0.31, 0.28, 0.29), "floor": (0.45, 0.4, 0.38), "top": (0.23, 0.21, 0.22), "glow": (1.0, 0.56, 0.2),
    "rift": {"boss": "boss_ghar", "guardian": "boss_durgash", "act": 2, "music": "masmorra",
             "ambient": (1.0, 0.82, 0.68), "sun": 0.65, "mission_mobs": {"shaman": "stone_shaman"},
             "object_halls": ["atrio", "a1", "a2", "b1", "b2", "c1", "c2"]},
    "halls": {
        "entrada": (-70, 16, 11, "entry"),
        "atrio": (-42, 48, 12, "trash"),
        "a1": (-80, 68, 12, "trash"),
        "a2": (-114, 38, 12, "trash"),
        "boss1": (-108, -24, 18, "boss"),
        "evento": (-60, -33, 21, "event"),
        "fork": (-16, -36, 13, "fork"),
        "b1": (-6, -78, 12, "trash"),
        "b2": (20, -112, 12, "trash"),
        "boss2": (44, -78, 20, "boss"),
        "c1": (-24, 7, 12, "trash"),
        "c2": (2, 42, 12, "trash"),
        "boss3": (30, 8, 18, "boss"),
        "selo": (42, -36, 12, "seal"),
        "d1": (86, -50, 12, "trash"),
        "d2": (127, -24, 12, "trash"),
        "boss4": (94, 2, 20, "boss"),
        "antecamara": (100, 48, 14, "antechamber"),
        "final": (64, 80, 22, "final"),
    },
    "themes": {"atrio": "tambores", "a1": "acampamento", "a2": "paiol", "b1": "covil", "b2": "acampamento", "c1": "fornalhas",
               "c2": "escoria", "d1": "moldes", "d2": "tambores"},
    "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
              ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
              ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
              ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
              ("boss1", "entrada"), ("boss4", "selo")],
    "bends": {"entrada>atrio": -0.04, "atrio>a1": 0.05, "a1>a2": 0.05, "a2>boss1": 0.04,
              "fork>b1": -0.05, "b1>b2": 0.05, "b2>boss2": 0.05, "boss2>selo": -0.04,
              "fork>c1": 0.05, "c1>c2": -0.05, "c2>boss3": -0.05, "boss3>selo": 0.04,
              "d1>d2": 0.05, "d2>boss4": 0.05, "boss4>antecamara": -0.05, "antecamara>final": 0.04,
              "boss1>entrada": -0.05, "boss4>selo": -0.04},
    "seal": ("selo", "d1"),
    "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
    "event": {"hall": "evento", "kind": "escort"},
    "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
              "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
    "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                 "d1", "d2", "boss4", "antecamara", "final"],
    "packs": [
        ("entrada>atrio", [("orc_warrior", 3)], None),                           # aquecimento (sem notável)
        ("atrio", [("orc_warrior", 2), ("orc_archer", 2)], None),
        ("atrio>a1", [("orc_archer", 4)], None),                                 # ala A (Mestre Besteiro): atiradores
        ("a1", [("orc_warrior", 4)], None),
        ("a1>a2", [("orc_crossbow", 3)], "orc_warlord"),
        ("a2", [("orc_crossbow", 3)], "goblin_slayer"),
        ("a2>boss1", [("orc_archer", 4)], "orc_warlord"),
        ("fork", [("troll_brute", 3)], "orc_warlord"),                           # guarda da bifurcação
        ("fork>b1", [("dire_wolf", 4)], "goblin_slayer"),                        # ala B (Ulgra): o Clã do Lobo
        ("b1", [("dire_wolf_rider", 3)], "orc_warlord"),
        ("b1>b2", [("dire_wolf", 4)], "goblin_slayer"),
        ("b2", [("wolf_raider", 3)], "orc_warlord"),
        ("b2>boss2", [("dire_wolf_rider", 3)], "goblin_slayer"),
        ("fork>c1", [("lava_salamander", 4)], "basalt_golem"),                   # ala C (Kragmar): a forja
        ("c1", [("orc_fire_archer", 4)], "basalt_golem"),
        ("c1>c2", [("lava_salamander", 3)], "orc_warlord"),
        ("c2", [("troll_thrower", 3)], "basalt_golem"),
        ("c2>boss3", [("lava_salamander", 3)], "basalt_golem"),
        ("selo>d1", [("orc_warrior", 4)], "orc_warlord"),                        # ala D (Ghar): o pátio de guerra
        ("d1", [("troll_brute", 3)], "basalt_golem"),
        ("d1>d2", [("goblin_assassin", 3)], "goblin_slayer"),
        ("d2", [("orc_warrior", 4)], "orc_warlord"),
        ("d2>boss4", [("troll_thrower", 3)], "orc_warlord"),
        ("boss4>antecamara", [("clan_guard", 4)], "orc_warlord"),                # antessala: 3 bandos de elite (Guarda de Clã)
        ("antecamara", [("clan_guard", 4)], "basalt_golem"),
        ("antecamara>final", [("clan_guard", 4)], "goblin_slayer"),              # guarda do trono
    ],
    "bosses": [("boss1", "boss_crossbow_master"), ("boss2", "boss_ulgra"), ("boss3", "boss_kragmar"),
               ("boss4", "boss_ghar"), ("final", "boss_durgash")],
    "shot_packs": ("p01", "p09", "p14", "p19", "p26"),
}


def _signature(z, d, h, T, halls, ctx, rock):
    """A assinatura da Fenda (igual ao dg60_dress._signature, com a pedra de Kharzun): pousos dos objetos de missão (só nos
    salões de bando ANTES do selo), estrado do eco, lanterna, o rasgo, o selo de jade e as fendas."""
    rnd = d.rnd
    objs, names = [], []
    for name in ctx["object_halls"]:
        room = halls[name]
        for deg in th._far_angles(h, name, 2, 15.0, 80.0):
            q = P(room["pos"], room["r"] * 0.56, deg)
            q = (round(q[0], 1), round(q[1], 1))
            rd.object_pad(d, q, T[name])
            objs.append([q[0], q[1]])
            names.append(name)
    ent = ctx["entry_hall"]
    e = ctx["echo"]
    d.blob("eco", T[ent][0], e, 1.9, rd.Y_PAD, 0.06, 20)
    d.arc("eco", T[ent][1], e, 1.9, 0.0, math.tau, 0.24, rd.Y_PAD + 0.0003, 0.1, 1.0)
    d.reserve(e[0], e[1], 2.2)
    lan = ctx["lantern"]
    rd.jade_lantern(d, lan, K_STONE_D)
    d.solid(lan[0], lan[1], 0.7, 0.7, 2.0)
    out = Vector(ctx["out"])
    back = Vector(ctx["exit"]) + out * 2.4
    rd.tear(d, (back.x, back.y), along(-out.y, out.x), rock)
    rd.seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], K_STONE_D, K_STONE_L, T[ctx["seal_hall"]][1])
    for name, room in halls.items():
        for (p, a) in h.rim(name, SEAMS[room["role"]], 0.95, 0.98, 0.5):
            rd.seam(d, p, a + math.pi + rnd.uniform(-0.45, 0.45), room["r"] * rnd.uniform(0.3, 0.55), T[name][1])
            rd.shard(d, P(room["pos"], room["r"] * 1.03, math.degrees(a)), rnd.uniform(0.9, 1.5), 3, rock)
    keep = [Vector(ctx["seal_pos"])] + [Vector(q[0]) for q in ctx["doors"]]
    for name, poly in z.road_polys.items():
        for i in range(5, len(poly) - 5, 11):
            t = (poly[i + 1] - poly[i - 1]).normalized()
            nrm = Vector((-t.y, t.x)) * rnd.choice((-1, 1))
            if any((poly[i] - Vector(r["pos"])).length < r["r"] + 1.5 for r in halls.values()):
                continue
            if any((poly[i] - q).length < 5.0 for q in keep):
                continue
            st = poly[i] + nrm * 3.3
            rd.seam(d, (st.x, st.y), math.atan2(-nrm.y, -nrm.x) + rnd.uniform(-0.5, 0.5), rnd.uniform(3.0, 5.5), T[ent][1], 0.17, False)
            if rnd.random() < 0.5:
                rd.shard(d, (st.x + nrm.x * 0.5, st.y + nrm.y * 0.5), rnd.uniform(0.7, 1.1), 2, rock)
    return {"objects": objs, "object_halls": names}


def _flags(d, h, name, n, hh=4.6, k=1.0):
    for (p, a) in h.rim(name, n, 0.985 * k, 1.0 * k, 0.5):
        d.flag(p, K_RED, hh, wtang(a), pole=K_WOOD, tatter=True, w=1.2, drop=hh * 0.48)


def _braziers(d, h, name, n, k0=0.9, k1=0.94, s=1.1):
    rd.ring_lights(d, h, name, n, lambda p, a: d.brazier(p, s), k0, k1, 1.0)


def _drums(z, d, h, name, room):
    """Roda de tambores de guerra, totens e um couro estendido (fora do miolo, onde nasce o bando)."""
    rnd = d.rnd
    x, y = room["pos"]
    lt, dk = floor_tone_colors(room["floor"], 0.12)
    d.rug((x, y), 6.4, 4.4, 20.0, dk, lt, g="couro")
    for j, (p, a) in enumerate(h.rim(name, 9, 0.76, 0.82, 0.5)):
        if not h.put(p, 1.3):
            continue
        if j % 3 == 2:
            d.totem(p, 4.0, wtang(a), cols=TOTEM)
            d.solid(p[0], p[1], 1.0, 1.0, 3.0)
        else:
            war_drum(d, p, rnd.uniform(1.0, 1.3))
            d.solid(p[0], p[1], 2.2, 2.2, 1.2)
    _braziers(d, h, name, 4)


def _camp(z, d, h, name, room):
    """Acampamento de guerra: tendas de couro na parede, cavalos de frisa, fogo de cozinha e cavaletes."""
    for j, (p, a) in enumerate(h.rim(name, 8, 0.78, 0.82, 0.55)):
        if not h.put(p, 2.0):
            continue
        if j % 2 == 0:
            d.tent_hide(p, wtang(a), 1.0, color=K_HIDE, trim=K_RED)
            d.solid(p[0], p[1], 3.4, 3.4, 2.4)
        elif j % 4 == 1:
            d.spikes(p, wtang(a), 2.6)
            d.solid(p[0], p[1], 2.4, 2.4, 1.4)
        else:
            d.weapon_rack(p, wtang(a), g="acampamento")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, wtang(a))
    q = P(room["pos"], room["r"] * 0.5, math.degrees(opposite(h, name)))
    if h.put(q, 1.2):
        d.cookfire(q, 1.0)
        d.solid(q[0], q[1], 1.4, 1.4, 1.0)
    _flags(d, h, name, 5, 4.2)
    _braziers(d, h, name, 3)


def _store(z, d, h, name, room, bolts=False):
    """Paiol / sala dos moldes: cavaletes de armas, vagonetes, lingotes, caixas (e alvos de tiro no paiol dos besteiros)."""
    for j, (p, a) in enumerate(h.rim(name, 11, 0.78, 0.84, 0.5)):
        if not h.put(p, 1.3):
            continue
        rot = wtang(a)
        if j % 4 == 0:
            d.weapon_rack(p, rot, g="moldes")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, rot)
        elif j % 4 == 1 and bolts:
            d.target(p, rot, g="moldes")
            d.solid(p[0], p[1], 1.2, 1.2, 1.6)
        elif j % 4 == 1:
            d.ore_cart(p, rot, g="moldes", ore=K_BRONZE)
            d.solid(p[0], p[1], 1.8, 1.8, 1.2)
        elif j % 4 == 2:
            ingots(d, p, rot, 6)
            anvil(d, loc(p, rot, 1.6, 0.4), rot + 30.0)
            d.solid(p[0], p[1], 2.2, 2.2, 0.9)
        else:
            d.cargo(p, 4, 1.0, g="moldes")
            d.solid(p[0], p[1], 2.0, 2.0, 1.2)
    _braziers(d, h, name, 4, 0.92, 0.95)


def _den(z, d, h, name, room):
    """Covil do Clã do Lobo: peles estendidas, ossos roídos, estacas e totens de presa."""
    rnd = d.rnd
    lt, dk = floor_tone_colors(room["floor"], 0.12)
    for j, (p, a) in enumerate(h.rim(name, 10, 0.78, 0.84, 0.5)):
        if not h.put(p, 1.3):
            continue
        if j % 3 == 0:
            d.totem(p, 3.6, wtang(a), cols=(BONE, K_HIDE, K_RED))
            d.solid(p[0], p[1], 1.0, 1.0, 3.0)
        elif j % 3 == 1:
            d.rug(p, 3.0, 2.0, rnd.uniform(0, 180), dk, lt, g="couro")
            d.bones(p, 4, 1.2)
        else:
            d.spikes(p, wtang(a), 2.4)
            d.solid(p[0], p[1], 2.2, 2.2, 1.4)
    _braziers(d, h, name, 3)


def _furnaces(z, d, h, name, room, pools=2):
    """Fornalhas: bocas de brasa na parede, bigornas, montes de carvão e poças de escória junto da parede."""
    rnd = d.rnd
    for j, (p, a) in enumerate(h.rim(name, 7, 0.93, 0.96, 0.5)):
        if h.put(p, 1.6):
            furnace(z, d, p, a, j)
    k = 0
    for j, (p, a) in enumerate(h.rim(name, 6, 0.66, 0.72, 0.6)):
        if not h.put(p, 2.4):
            continue
        if k < pools and (j % 2 == 0 or pools > 2):
            th.slag_pool(z, d, "escoria_%s_%d" % (name, k), p, 1.5)
            k += 1
        else:
            anvil(d, p, rnd.uniform(0, 180))
            d.solid(p[0], p[1], 1.2, 1.2, 1.0)
            d.rock("carvao", d.m("forja_carvao", act2_dress.KH_COAL), loc(p, 0.0, 1.6, 0.6), 0.7, 0.0, 0.6)


def _bridge(z, d, h, T, name, room, ev):
    """A Ponte da Forja (evento da escolta): tabuleiro de pedra de porta a porta, canal de escória dos dois lados (plano
    `glow_lava`, colide), parapeito sólido, trilho de vagonete no eixo. Grava `ev["route"]`."""
    x, y = room["pos"]
    r = room["r"]
    c = Vector((x, y))
    d1, d2 = Vector(ev["doors"][0][:2]), Vector(ev["doors"][1][:2])
    ax = (d2 - d1).normalized()
    n = Vector((-ax.y, ax.x))
    rot = along(ax.x, ax.y)                                     # x local ao longo da ponte
    span = POOL_STEP + POOL_R                                   # meia ponte (até onde vai o canal)
    k = 0
    for s in (-1, 1):
        for i in (-1, 0, 1):
            q = c + ax * (i * POOL_STEP) + n * (s * POOL_OFF)
            th.slag_pool(z, d, "ponte_%d" % k, (round(q.x, 2), round(q.y, 2)), POOL_R)
            k += 1
    stone, cap = d.m("forja_pedra_e", K_STONE_D), d.m("forja_pedra_c", K_STONE_L)
    iron = d.m("forja_ferro", K_IRON)
    d.strip("ponte_tabuleiro", T[name][1], [c - ax * (r * 0.9), c, c + ax * (r * 0.9)], BRIDGE_HALF * 2.0 - 0.6, rd.Y_PAD, 0.05)
    for s in (-1, 1):
        side = c + n * (s * BRIDGE_HALF)
        # um colisor só do parapeito até a borda de fora do canal: sem fresta entre o parapeito e a escória nem entre os discos
        w0, w1 = BRIDGE_HALF - 0.35, POOL_OFF + POOL_R - 0.5
        hull = c + n * (s * (w0 + w1) * 0.5)
        a5.solid_box(z, d, round(hull.x, 2), round(hull.y, 2), 2.0 * span, w1 - w0, 1.2, rot)
        for i in range(-3, 4):
            q = side + ax * (i * span / 3.5)
            d.box("ponte", stone, (q.x, q.y), (span / 3.5 - 0.3, 0.7, 0.6), rot, 0.0)
            d.box("ponte", cap, (q.x, q.y), (span / 3.5 - 0.1, 0.14, 0.8), rot, 0.7)
        for i in (-1, 1):                                       # pilar de cabeceira com brasa (volume)
            q = side + ax * (i * (span + 0.6))
            d.box("ponte", stone, (q.x, q.y), (1.3, 2.4, 1.3), rot, 0.0)
            d.box("ponte", cap, (q.x, q.y), (1.6, 0.24, 1.6), rot, 2.4)
            d.cyl("ponte", d.m("glow_brasa", EMBER), (q.x, q.y), 0.42, 0.1, 0.6, 2.64, 6)
            d.solid(q.x, q.y, 1.3, 1.3, 2.4)
        for i in (-2, 0, 2):                                    # correntes de ferro sobre o canal (do parapeito à parede)
            a0 = side + ax * (i * span / 3.0)
            a1 = a0 + n * (s * (POOL_OFF + POOL_R - BRIDGE_HALF + 1.0))
            mid = (a0 + a1) * 0.5
            d.tube("ponte_corrente", iron, [(a0.x, 0.84, a0.y), (mid.x, 0.5, mid.y), (a1.x, 0.9, a1.y)], 0.07, 0.07, 4)
            d.box("ponte", stone, (a1.x, a1.y), (0.7, 1.0, 0.7), rot, 0.0)
    d.rails([tuple(c - ax * (r * 0.82)), tuple(c), tuple(c + ax * (r * 0.82))], g="ponte_trilho")
    for i, f in enumerate((-0.62, 0.62)):                       # vagonetes parados nas cabeceiras, fora do eixo
        q = c + ax * (r * f) + n * (2.2 if i else -2.2)
        d.ore_cart((q.x, q.y), rot + 8.0, g="ponte", ore=K_BRONZE)
    # bocas de fornalha e bigornas na parede (fora dos pousos e das bocas)
    for j, (p, a) in enumerate(h.rim(name, 12, 0.955, 0.975, 0.45)):
        if not h.put(p, 1.7):
            continue
        if j % 2 == 0:
            furnace(z, d, p, a, j)
        else:
            anvil(d, p, wtang(a) + 20.0)
            ingots(d, loc(p, wtang(a), 1.5, 0.2), wtang(a), 5)
            d.solid(p[0], p[1], 1.4, 1.4, 1.0)
    rd.pads(d, T[name], [tuple(q) for q in ev["spots"]], 1.4, g="pouso_escolta")
    for q in ev["braziers"]:
        if h.put(tuple(q), 0.7):
            d.brazier(tuple(q), 1.2)
            d.solid(q[0], q[1], 1.0, 1.0, 1.6)
    _flags(d, h, name, 8, 5.0)
    inner = lambda dp: dp + (c - dp).normalized() * 3.0
    pts = [inner(d1), c - ax * (r * 0.8), c - ax * (span * 0.55), c, c + ax * (span * 0.55), c + ax * (r * 0.8), inner(d2)]
    ev["route"] = [[round(q.x, 2), round(q.y, 2)] for q in pts]
    for q in pts:
        d.reserve(q.x, q.y, 1.6)


def forja_profunda(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1723)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    ev = ctx["event"]
    for q in ctx["packs"]:                                      # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    for q in ev["spots"]:
        d.reserve(q[0], q[1], 2.0)
    eroom = halls[ev["hall"]]
    ec = Vector(eroom["pos"])
    eax = (Vector(ev["doors"][1][:2]) - Vector(ev["doors"][0][:2])).normalized()
    for i in range(-8, 9):                                      # o tabuleiro da ponte fica livre (o caminho do anão)
        q = ec + eax * (i * eroom["r"] / 8.0)
        d.reserve(q.x, q.y, BRIDGE_HALF + 0.2)
    info = _signature(z, d, h, T, halls, ctx, rock)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        door_gate(z, d, pos, t, width, T[near][1])
    big = ("boss", "final", "event")
    for name, room in halls.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if room["role"] in big else 0.8)), "fuligem", 0.07, 1.0, 2.6)
        h.basalt(name, 1.3, K_STONE_D)

    def side(q, ang):
        k = rnd.random()
        if k < 0.4:
            d.torch(q, 2.3)
        elif k < 0.6:
            d.totem(q, 3.2, math.degrees(-ang), cols=TOTEM, horns=False)
        elif k < 0.8:
            d.flag(q, K_RED, 4.0, math.degrees(-ang), pole=K_WOOD, tatter=True, w=1.0, drop=1.8)
        else:
            act2_dress.basalt_columns(d, q, 3, 0.7, (0.8, 1.8), K_STONE_D)
    h.corridor(side, every=3.2)
    # ---- entrada, bifurcação, selo, antessala ----
    for name, room in halls.items():
        role = room["role"]
        x, y = room["pos"]
        if role == "entry":
            _braziers(d, h, name, 4, 0.8, 0.86)
            for (p, a) in h.rim(name, 4, 0.9, 0.94, 0.6):
                if h.put(p, 0.8):
                    d.totem(p, 4.2, wtang(a), cols=TOTEM)
                    d.solid(p[0], p[1], 1.0, 1.0, 3.0)
        elif role == "fork":
            h.rings(name, T[name], (0.55,), y=a3.RING_Y, w=0.26)
            _braziers(d, h, name, 4, 0.86, 0.9)
            _flags(d, h, name, 6, 4.6)
        elif role == "seal":
            h.rings(name, T[name], (0.6,), y=a3.RING_Y, w=0.26)
            _braziers(d, h, name, 3, 0.86, 0.9)
        elif role == "antechamber":                             # a guarda dos clãs: tambores grandes, estandartes, frisas
            h.rings(name, T[name], (0.62,), y=a3.RING_Y, w=0.28)
            for j, (p, a) in enumerate(h.rim(name, 10, 0.86, 0.9, 0.5)):
                if not h.put(p, 1.4):
                    continue
                if j % 2:
                    war_drum(d, p, 1.4)
                    d.solid(p[0], p[1], 2.6, 2.6, 1.4)
                else:
                    d.spikes(p, wtang(a), 2.6)
                    d.solid(p[0], p[1], 2.4, 2.4, 1.4)
            _flags(d, h, name, 8, 5.4)
            _braziers(d, h, name, 4, 0.93, 0.96, 1.3)
    # ---- salões de bando: um tema por salão ----
    for name, theme in ctx["themes"].items():
        room = halls[name]
        if theme == "tambores":
            _drums(z, d, h, name, room)
        elif theme == "acampamento":
            _camp(z, d, h, name, room)
        elif theme == "paiol":
            _store(z, d, h, name, room, bolts=True)
        elif theme == "moldes":
            _store(z, d, h, name, room)
        elif theme == "covil":
            _den(z, d, h, name, room)
        elif theme == "fornalhas":
            _furnaces(z, d, h, name, room, 2)
        elif theme == "escoria":
            _furnaces(z, d, h, name, room, 4)
    # ---- a Ponte da Forja (evento) ----
    _bridge(z, d, h, T, ev["hall"], eroom, ev)
    # ---- chefes ----
    hints = []
    for (name, bid) in ctx["bosses"]:
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        back = opposite(h, name)
        bdeg = math.degrees(back)
        rot = wtang(back)
        if bid == "boss_crossbow_master":                     # pátio de tiro: alvos, barris de pólvora e andaimes dos atiradores
            h.rings(name, T[name], (0.5, 0.8), y=a3.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 14, 0.94, 0.965, 0.45)):
                if not h.put(p, 1.2):
                    continue
                if j % 3 == 0:
                    d.target(p, wtang(a), g="tiro")
                    d.solid(p[0], p[1], 1.2, 1.2, 1.6)
                elif j % 3 == 1:
                    for i in range(3):
                        d.barrel(loc(p, wtang(a), (i - 1) * 0.8, 0.0), 1.0, g="tiro", color=(0.4, 0.3, 0.24))
                    a5.solid_box(z, d, p[0], p[1], 2.6, 1.0, 1.2, wtang(a))
                else:
                    d.brazier(p, 1.3)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.4)
            for s in (-1, 1):                                 # dois andaimes na parede do fundo ("Atiradores, nos telhados!")
                q = P((x, y), r * 1.04, bdeg + s * 30.0)
                d.scaffold(q, wtang(math.radians(bdeg + s * 30.0)), 5.0, 4.0, g="tiro", cloth=K_RED)
            _flags(d, h, name, 7, 5.0)
            hints.append(rd.boss_hint(room, note="Vorgul: sem pontos fixos (atiradores nascem longe do alvo; barris e chuva de fogo miram jogadores)"))
        elif bid == "boss_ulgra":                             # covil do Clã do Lobo: peles, ossos, totens de presa, estacas
            h.rings(name, T[name], (0.5, 0.8), y=a3.RING_Y, w=0.3)
            lt, dk = floor_tone_colors(room["floor"], 0.12)
            for j, (p, a) in enumerate(h.rim(name, 16, 0.94, 0.965, 0.45)):
                if not h.put(p, 1.2):
                    continue
                if j % 4 == 0:
                    d.totem(p, 4.4, wtang(a), cols=(BONE, K_HIDE, K_RED))
                    d.solid(p[0], p[1], 1.0, 1.0, 3.0)
                elif j % 4 == 2:
                    d.spikes(p, wtang(a), 2.6)
                    d.solid(p[0], p[1], 2.4, 2.4, 1.4)
                else:
                    d.bones(P((x, y), r * 0.9, math.degrees(a)), 4, 1.2)
                    d.brazier(p, 1.2)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.4)
            for s in (-1, 0, 1):                              # tendas de couro por fora da parede do fundo
                q = P((x, y), r * 1.07, bdeg + s * 24.0)
                d.tent_hide(q, wtang(math.radians(bdeg + s * 24.0)), 1.2 + 0.2 * (s == 0), color=K_HIDE, trim=K_RED)
            _flags(d, h, name, 8, 5.0)
            hints.append(rd.boss_hint(room, note="Ulgra: sem pontos fixos (Estouro e investida miram jogadores; ginetes nascem em volta)"))
        elif bid == "boss_kragmar":                           # a forja-mor: bocas de fornalha em toda a parede, a fornalha grande no fundo
            h.rings(name, T[name], (0.45, 0.8), y=a3.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 9, 0.99, 1.01, 0.5)):
                if abs(math.atan2(math.sin(a - back), math.cos(a - back))) > 0.5 and h.put(p, 1.6):
                    furnace(z, d, p, a, j)
            kq = P((x, y), r * 1.1, bdeg)
            d.box("fornalha_mor", d.m("forja_pedra_e", K_STONE_D), kq, (8.0, 4.0, 3.0), rot, 0.0)
            d.box("fornalha_mor", d.m("forja_pedra_c", K_STONE_L), kq, (8.6, 0.4, 3.4), rot, 4.0)
            d.box("fornalha_mor", d.m("forja_ferro", K_IRON), loc(kq, rot, 0.0, 1.5), (4.0, 2.4, 0.2), rot, 0.2)
            d.box("fornalha_mor", d.m("glow_brasa", EMBER), loc(kq, rot, 0.0, 1.6), (3.0, 1.7, 0.1), rot, 0.5)
            for s in (-1, 1):
                d.cyl("fornalha_mor", d.m("forja_pedra_e", K_STONE_D), loc(kq, rot, s * 2.6, -0.4), 0.8, 0.6, 2.4, 4.4, 6)
                aq = P((x, y), r * 0.93, bdeg + s * 20.0)
                anvil(d, aq, rot + s * 25.0)
                d.solid(aq[0], aq[1], 1.2, 1.2, 1.0)
            a5.solid_box(z, d, kq[0], kq[1], 7.0, 3.0, 3.0, rot)
            hints.append(rd.boss_hint(room, forge=[kq], note="Kragmar: sem pontos fixos (Ondas de Lava miram jogadores; golens nascem em volta); a fornalha-mor fica em `forge`"))
        elif bid == "boss_ghar":                              # pátio de guerra: miolo livre para a Muralha; frisas, bonecos e estandartes
            h.rings(name, T[name], (0.45, 0.78), y=a3.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 16, 0.945, 0.965, 0.45)):
                if not h.put(p, 1.2):
                    continue
                if j % 3 == 0:
                    d.brazier(p, 1.3)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.4)
                elif j % 3 == 1:
                    d.spikes(p, wtang(a), 2.6)
                    d.solid(p[0], p[1], 2.2, 2.2, 1.4)
                else:
                    d.drill_post(p, wtang(a), g="patio", shield=K_RED)
                    d.solid(p[0], p[1], 1.0, 1.0, 1.8)
            _flags(d, h, name, 10, 5.0)
            hints.append(rd.boss_hint(room, note="Ghar: Vanguarda e Muralha relativas ao chefe; miolo livre"))
        else:                                                 # Durgash: o trono de basalto no fundo, tambores grandes, braseiros
            h.rings(name, T[name], (0.32, 0.56, 0.8), y=a3.RING_Y, w=0.3)
            q = P((x, y), r * 1.04, bdeg)
            d.box("trono", d.m("forja_pedra_e", K_STONE_D), q, (6.4, 0.6, 3.6), rot, 0.0)
            d.box("trono", d.m("forja_pedra_c", K_STONE_L), loc(q, rot, 0.0, -0.3), (2.6, 1.3, 2.0), rot, 0.6)
            d.box("trono", d.m("forja_pedra_e", K_STONE_D), loc(q, rot, 0.0, -1.3), (3.2, 4.4, 0.8), rot, 0.6)
            for s in (-1, 1):
                e = loc(q, rot, s * 1.9, -1.2)
                e1, e2 = loc(q, rot, s * 2.6, -1.0), loc(q, rot, s * 1.7, -0.6)
                d.tube("trono", d.m("osso", (0.9, 0.87, 0.78)), [(e[0], 0.6, e[1]), (e1[0], 3.0, e1[1]), (e2[0], 5.2, e2[1])], 0.32, 0.05, 5)
                d.flag(P((x, y), r * 0.985, bdeg + s * 20.0), K_RED, 5.6, rot, pole=K_WOOD, tatter=True, w=1.3, drop=2.8)
                dq = P((x, y), r * 0.95, bdeg + s * 34.0)
                war_drum(d, dq, 1.4)
                d.solid(dq[0], dq[1], 2.6, 2.6, 1.4)
            a5.solid_box(z, d, q[0], q[1], 6.4, 3.6, 3.0, rot)
            pads = [P((x, y), r * 0.5, bdeg + 180.0 + k * 120.0) for k in range(3)]      # onde cabem os 3 estandartes de clã
            rd.pads(d, T[name], pads, 1.8, g="pouso_estandarte")
            rd.ring_lights(d, h, name, 10, lambda p, a: d.brazier(p, 1.3), 0.945, 0.965, 1.2)
            _flags(d, h, name, 8, 5.4)
            hints.append(rd.boss_hint(room, throne=[q], banner_pads=pads,
                                      note="Durgash: estandartes de cla nascem em volta do chefe (sem ponto fixo; `banner_pads` = 3 marcas pintadas a meio raio, so sugestao); trono na parede do fundo"))
    z.data["boss_hint"] = hints
    th._finish(z, d)
    return info


DRESS = {"forja_profunda": forja_profunda}
