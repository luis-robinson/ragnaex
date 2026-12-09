"""Baile Sem Fim (`rift_lumeria`, pacote M3; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3.2): a Fenda de Lumeria
refeita em masmorra grande do 60. Carregado sozinho pelo build_dg60.py (RID, ENTRY, DRESS).

ESPIRAL em volta do Coração: a arena do Eco de Amarante fica no CENTRO do mapa, em (0, -17,5), o mesmo centro do
rift_heart (os Pedestais dos Sentidos e as ilhas do Eco são pontos ABSOLUTOS no monsters_catalog). A chegada cai no
noroeste; a ala A (foyer, adega, despensa) dá a volta por fora até o banquete de Varo (atalho 1 de volta à chegada); a
Dança dos Espelhos (evento) no oeste; a rotunda da bifurcação no sudoeste: ala B por fora, ao sul (camarins, bastidores,
o palco da Prima-Donna) e ala C por dentro (duas galerias de espelhos, o Salão da Condessa); as duas dão no salão do Selo,
no sudeste; a ala D (conservatório) contorna pelo leste até a sala de concerto da Mestra Ressoa (atalho 2 volta ao Selo);
a antessala de pétalas e, no meio de tudo, o Coração.

Bandos: só monstros do Ato III SEM escolta própria (Mestre de Cerimônias, Primeiro Bailarino, Maestro, Matriarca e Galgo
Alfa nascem com escolta e passariam de 5 por bando). Notáveis: Carpideira (`veil_singer`, canto que se interrompe) e
Incensário Vivo (`living_censer`, fumo).
"""
_FLOOR = (0.62, 0.58, 0.61)             # = build_rifts.RIFTS["rift_lumeria"]["floor"] (loading_art.ZONES espelha ×0,8)
RID = "rift_lumeria"
ENTRY = {
    "name": "Baile Sem Fim", "seed": 97, "dress": "baile_sem_fim",
    "rock": (0.58, 0.52, 0.58), "floor": _FLOOR, "top": (0.4, 0.34, 0.43), "glow": (0.96, 0.9, 0.98),
    "rift": {"boss": "boss_countess", "guardian": "boss_sylvare_echo", "act": 3, "music": "masmorra",
             "ambient": (1.0, 0.9, 0.95), "sun": 0.75,
             "mission_mobs": {"maestro": "choir_maestro", "censer": "living_censer", "guest": "masked_reveler"},
             "object_halls": ["atrio", "a1", "a2", "b1", "b2", "c1", "c2"]},
    "halls": {
        "entrada": (-58, -52, 11, "entry"),
        "atrio": (-30, -84, 12, "trash"),
        "a1": (-70, -104, 12, "trash"),
        "a2": (-102, -70, 12, "trash"),
        "boss1": (-98, -20, 18, "boss"),
        "evento": (-92, 32, 19, "event"),
        "fork": (-60, 70, 13, "fork"),
        "b1": (-40, 108, 12, "trash"),
        "b2": (2, 118, 12, "trash"),
        "boss2": (42, 108, 20, "boss"),
        "c1": (-42, 27, 12, "trash"),
        "c2": (2, 38, 12, "trash"),
        "boss3": (44, 28, 18, "boss"),
        "selo": (56, 66, 12, "seal"),
        "d1": (98, 76, 12, "trash"),
        "d2": (120, 36, 12, "trash"),
        "boss4": (92, 6, 18, "boss"),
        "antecamara": (50, -20, 14, "antechamber"),
        "final": (0, -17.5, 20, "final"),
    },
    "themes": {"atrio": "foyer", "a1": "adega", "a2": "despensa", "b1": "camarins", "b2": "bastidores",
               "c1": "espelhos", "c2": "espelhos", "d1": "harpas", "d2": "partituras"},
    "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
              ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
              ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
              ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
              ("boss1", "entrada"), ("boss4", "selo")],
    "bends": {"entrada>atrio": 0.04, "atrio>a1": 0.05, "a1>a2": 0.05, "a2>boss1": 0.04, "boss1>evento": 0.04, "evento>fork": 0.04,
              "fork>b1": 0.05, "b1>b2": 0.05, "b2>boss2": 0.04, "boss2>selo": 0.04,
              "fork>c1": -0.04, "c1>c2": -0.04, "c2>boss3": -0.04, "boss3>selo": -0.04, "fork>selo": -0.06,
              "d1>d2": 0.05, "d2>boss4": 0.05, "boss4>antecamara": 0.04, "antecamara>final": -0.04,
              "boss1>entrada": -0.05, "boss4>selo": 0.1},
    "seal": ("selo", "d1"),
    "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
    "event": {"hall": "evento", "kind": "mirrors"},
    "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
              "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
    "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                 "d1", "d2", "boss4", "antecamara", "final"],
    "packs": [
        ("entrada>atrio", [("masked_reveler", 3)], None),                        # aquecimento (sem notável)
        ("atrio", [("masked_reveler", 2), ("convert", 2)], None),
        ("atrio>a1", [("silk_hound", 4)], None),                                 # ala A (Varo): foliões e convertidos
        ("a1", [("convert", 4)], None),
        ("a1>a2", [("masked_reveler", 3)], "living_censer"),
        ("a2", [("convert", 3)], "veil_singer"),
        ("a2>boss1", [("masked_reveler", 4)], "living_censer"),
        ("fork", [("vain_reflection", 3)], "veil_singer"),                       # guarda da rotunda
        ("fork>b1", [("veil_dancer", 4)], "living_censer"),                      # ala B (Prima-Donna): bailarinos e coristas
        ("b1", [("chorister", 3)], "veil_singer"),
        ("b1>b2", [("veil_dancer", 4)], "living_censer"),
        ("b2", [("silk_hound", 3)], "veil_singer"),
        ("b2>boss2", [("chorister", 3)], "living_censer"),
        ("fork>c1", [("vain_reflection", 4)], "veil_singer"),                    # ala C (Condessa): reflexos e Veladas
        ("c1", [("seductress", 3)], "living_censer"),
        ("c1>c2", [("vain_reflection", 3)], "veil_singer"),
        ("c2", [("flayer", 4)], "living_censer"),
        ("c2>boss3", [("vain_reflection", 3)], "veil_singer"),
        ("selo>d1", [("flayer", 4)], "living_censer"),                           # ala D (Ressoa): sem bando só de atiradores (recuam para o bando seguinte)
        ("d1", [("seductress", 4)], "veil_singer"),
        ("d1>d2", [("vain_reflection", 3)], "living_censer"),
        ("d2", [("silk_hound", 4)], "veil_singer"),
        ("d2>boss4", [("flayer", 3)], "living_censer"),
        ("boss4>antecamara", [("flayer", 4)], "veil_singer"),                    # antessala: 3 bandos das Veladas
        ("antecamara", [("seductress", 4)], "living_censer"),
        ("antecamara>final", [("vain_reflection", 4)], "veil_singer"),           # guarda de honra do Eco
    ],
    "bosses": [("boss1", "boss_varo"), ("boss2", "boss_prima_donna"), ("boss3", "boss_countess"),
               ("boss4", "boss_ressoa"), ("final", "boss_sylvare_echo")],
    "shot_packs": ("p01", "p08", "p11", "p19", "p26"),
}

# ---- DRESS ----
import math

from mathutils import Vector

import act3_dress as a3
import build_lumeria as bl
import rift_dress as rd
import throne_dress as th
from act3_dress import P, opposite, stains
from zone_lib import along

wtang = a3.tang
L_STONE, L_STONE_D, L_STONE_L = rd.L_STONE, rd.L_STONE_D, rd.L_STONE_L
ROCK_D = (0.42, 0.38, 0.46)                                    # base das lascas de jade (a do rift_dress.lumeria)
VARO_ADDS = [(-3.61, -9.32), (7.53, -6.59), (8.76, 4.82)]      # = monsters_catalog boss_varo F2 `summon.at` (relativos)
RESSOA_ADDS = [(-7.78, 7.78), (-7.78, -7.78), (7.78, -7.78), (7.78, 7.78)]      # = boss_ressoa F2 `summon.at` (relativos)
SEAMS = {"entry": 3, "trash": 3, "event": 4, "fork": 3, "boss": 4, "seal": 4, "antechamber": 4, "final": 7}
WINE_A, WINE_B = (0.38, 0.26, 0.33), (0.44, 0.3, 0.37)         # respingos de vinho FOSCOS (os do act3_dress.cellars)
MIRROR_R = 2.2                                                 # espelho de chão da Dança (raio do disco)


def _adiff(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def marble_gate(z, d, pos, t, width, floor_dark, hh=3.0, L=8.0):
    """Porta que a sim fecha (atalhos e as duas da Dança), como o dg60_dress.door_gate, em mármore e ouro velho: dois
    batentes com remate de ouro e a soleira em tom escuro do chão; o colisor oculto de cada lado entra `L` m na rocha."""
    t = Vector(t)
    n = Vector((-t.y, t.x))
    rot = along(n.x, n.y)
    st, sl = d.m("baile_marmore_e", L_STONE_D), d.m("baile_marmore_c", L_STONE_L)
    gold = d.m("moldura", bl.OLD_GOLD)
    for s in (-1, 1):
        inner = Vector(pos) + n * s * (width * 0.5 + 0.6)
        d.box("porta", sl, (inner.x, inner.y), (1.2, hh, 1.6), rot, 0.0)
        d.box("porta", gold, (inner.x, inner.y), (1.5, 0.24, 1.9), rot, hh)
        d.cyl("porta", gold, (inner.x, inner.y), 0.34, 0.0, 0.5, hh + 0.24, 4, rot + 45.0)
        far = Vector(pos) + n * s * (width * 0.5 + L * 0.5)
        d.box("porta", st, (far.x, far.y), (L, hh * 0.8, 1.2), rot, 0.0)
        z.ob("wall", round(far.x, 2), round(far.y, 2), (L, hh, 1.8), rot, visible=False)
        d.reserve(inner.x, inner.y, 2.0)
    a, b = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
    d.strip("porta_soleira", floor_dark, [a, Vector(pos), b], 0.8, rd.Y_CRACK, 0.15)
    d.reserve(pos[0], pos[1], width * 0.5 + 0.5)


def _signature(z, d, h, T, halls, ctx):
    """A assinatura da Fenda (dg60_dress._signature com a pedra de Lumeria): pousos dos objetos de missão (só nos salões
    de bando antes do selo), estrado do eco, lanterna, o rasgo, o selo de jade e as fendas."""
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
    rd.jade_lantern(d, lan, L_STONE_D)
    d.solid(lan[0], lan[1], 0.7, 0.7, 2.0)
    out = Vector(ctx["out"])
    back = Vector(ctx["exit"]) + out * 2.4
    rd.tear(d, (back.x, back.y), along(-out.y, out.x), ROCK_D)
    rd.seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], L_STONE_D, L_STONE_L, T[ctx["seal_hall"]][1])
    for name, room in halls.items():
        for (p, a) in h.rim(name, SEAMS[room["role"]], 0.95, 0.98, 0.5):
            rd.seam(d, p, a + math.pi + rnd.uniform(-0.45, 0.45), room["r"] * rnd.uniform(0.3, 0.5), T[name][1])
            rd.shard(d, P(room["pos"], room["r"] * 1.03, math.degrees(a)), rnd.uniform(0.9, 1.5), 3, ROCK_D)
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
                rd.shard(d, (st.x + nrm.x * 0.5, st.y + nrm.y * 0.5), rnd.uniform(0.7, 1.1), 2, ROCK_D)
    return {"objects": objs, "object_halls": names}


def _pilaster(d, p, a, hh=3.0):
    """Pilastra de mármore na parede com remate de ouro velho."""
    rot = wtang(a)
    d.box("pilastra", d.m("baile_marmore", L_STONE), p, (1.1, hh, 0.9), rot, 0.0)
    d.box("pilastra", d.m("baile_marmore_c", L_STONE_L), p, (1.4, 0.3, 1.1), rot, 0.0)
    d.box("pilastra", d.m("moldura", bl.OLD_GOLD), p, (1.4, 0.22, 1.1), rot, hh)


def _bunting(d, h, name, n, hh=4.8, k=1.0):
    for j, (p, a) in enumerate(h.rim(name, n, k, k + 0.02, 0.5)):
        d.flag(p, bl.BUNTING[j % len(bl.BUNTING)], hh, wtang(a), tatter=False, w=1.0, drop=2.0)


def _candles(d, h, name, n, k0=0.92, k1=0.95, hh=2.3):
    rd.ring_lights(d, h, name, n, lambda p, a: a3.candelabra(d, p, hh, 1.25), k0, k1, 0.55)


def _wall_mirrors(d, h, name, n, hh=4.2, w=2.0, g="espelho_parede"):
    """Espelhos altos NA parede (só desenho: ficam por fora do chão do salão)."""
    for j, (p, a) in enumerate(h.rim(name, n, 1.0, 1.03, 0.4)):
        a3.standing_mirror(d, p, wtang(a), hh, w, j % 4 == 1, g=g)


def _foyer(z, d, h, T, name, room):
    x, y = room["pos"]
    d.arc("foyer", T[name][0], (x, y), room["r"] * 0.5, 0.0, math.tau, 0.5, a3.RING_Y, 0.1, 1.2)
    for j, (p, a) in enumerate(h.rim(name, 14, 0.84, 0.88)):
        if not h.put(p, 1.0):
            continue
        if j % 2 == 0:
            a3.standing_mirror(d, p, wtang(a), 3.0, 1.7, j % 6 == 4)
            d.solid(p[0], p[1], 1.9, 0.7, 3.0, wtang(a))
        else:
            a3.candelabra(d, p, 2.2, 1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    _bunting(d, h, name, 8)


def _cellar(z, d, h, T, name, room):
    """Adega: tonéis deitados em volta da parede (a tampa olha para dentro), respingos de vinho foscos."""
    rnd = d.rnd
    wine = [d.m("patch_vinho_fosco_a", WINE_A), d.m("patch_vinho_fosco_b", WINE_B)]
    for (p, a) in h.rim(name, 9, 0.45, 0.8):
        d.blob(name, wine[rnd.randrange(2)], p, rnd.uniform(0.4, 1.0), 0.0226, 0.45)
    for j, (p, a) in enumerate(h.rim(name, 15, 0.84, 0.88)):
        if not h.put(p, 1.5):
            continue
        if j % 4 == 3:
            a3.candelabra(d, p, 2.0)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
        else:
            rot = wtang(a) + 90.0
            a3.tun(d, p, rot, rnd.uniform(1.1, 1.35), 2.6)
            d.solid(p[0], p[1], 2.6, 2.6, 2.6, rot)


def _pantry(z, d, h, T, name, room):
    """Despensa do banquete: estantes de garrafas, sacas, caixas e barris."""
    rnd = d.rnd
    for j, (p, a) in enumerate(h.rim(name, 12, 0.8, 0.86)):
        if not h.put(p, 1.2):
            continue
        rot = wtang(a)
        if j % 3 == 0:
            d.box("despensa", d.m("estante", a3.WOOD), p, (2.4, 2.2, 0.6), rot, 0.0)
            for row in range(3):
                for k in range(5):
                    q = bl.loc(p, rot, -0.9 + k * 0.45, 0.32)
                    d.cyl("despensa", d.m("garrafa", (0.3, 0.44, 0.36)) if (k + row) % 3 else d.m("garrafa_b", (0.5, 0.3, 0.38)), q, 0.09, 0.05, 0.36, 0.3 + row * 0.66, 5)
            d.solid(p[0], p[1], 2.4, 0.9, 2.2, rot)
        elif j % 3 == 1:
            d.cargo(p, 4, 1.0, g="despensa")
            d.solid(p[0], p[1], 1.9, 1.9, 1.2)
        else:
            d.barrel(p, 1.1, g="despensa", color=(0.5, 0.36, 0.3))
            d.sack((p[0] + 0.8, p[1] + 0.4), 0.9, g="despensa", color=(0.66, 0.58, 0.5))
            d.solid(p[0], p[1], 1.6, 1.6, 1.0)
    _candles(d, h, name, 3, 0.6, 0.66, 2.0)


def _dressing(z, d, h, T, name, room, stage=False):
    """Camarins / bastidores: penteadeiras, biombos e araras de fantasias; nos bastidores entram baús e máscaras em haste."""
    for j, (p, a) in enumerate(h.rim(name, 13, 0.8, 0.86)):
        if not h.put(p, 1.2):
            continue
        rot = wtang(a)
        kind = j % 3
        if kind == 0 and not stage:
            d.box("camarim", d.m("penteadeira", (0.86, 0.8, 0.78)), p, (1.7, 0.8, 0.6), rot, 0.0)
            d.cyl("camarim", d.m("moldura", bl.OLD_GOLD), bl.loc(p, rot, 0.0, -0.2), 0.55, 0.55, 0.08, 1.45, 8, rot, tilt=(90, 0))
            d.cyl("camarim", d.m("espelho_fosco", a3.GLASS), bl.loc(p, rot, 0.0, -0.14), 0.44, 0.44, 0.04, 1.45, 8, rot, tilt=(90, 0))
            d.cyl("camarim", d.m("banquinho", a3.VELVET), bl.loc(p, rot, 0.2, 0.9), 0.26, 0.22, 0.45, 0.0, 6)
            d.solid(p[0], p[1], 1.8, 1.8, 1.4)
        elif kind == 0:
            d.crate(p, 1.2, rot, g="camarim")
            d.crate(bl.loc(p, rot, 1.1, 0.2), 0.9, rot + 20.0, g="camarim")
            d.cyl("camarim", d.m("arara", a3.WOOD_D), bl.loc(p, rot, -1.0, 0.3), 0.05, 0.05, 2.0, 0.0, 4)
            bl.mask(d, "camarim", bl.loc(p, rot, -1.0, 0.36), 2.2, rot, 0.8)
            d.solid(p[0], p[1], 2.6, 1.6, 1.2, rot)
        elif kind == 1:
            for k in (-1, 0, 1):
                col = bl.BUNTING[(j + k) % len(bl.BUNTING)]
                d.box("camarim", d.m("biombo_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col), bl.loc(p, rot, k * 0.95, 0.2 * abs(k)), (1.0, 2.1, 0.07), rot + k * 24.0, 0.05)
            d.solid(p[0], p[1], 2.6, 0.8, 2.0, rot)
        else:
            a0, a1 = bl.loc(p, rot, -1.1, 0.0), bl.loc(p, rot, 1.1, 0.0)
            for q in (a0, a1):
                d.cyl("camarim", d.m("arara", a3.WOOD_D), q, 0.05, 0.05, 1.8, 0.0, 4)
            d.tube("camarim", d.m("arara", a3.WOOD_D), [(a0[0], 1.8, a0[1]), (a1[0], 1.8, a1[1])], 0.04, 0.04, 4)
            for k in range(4):
                col = bl.BUNTING[(j + k) % len(bl.BUNTING)]
                d.cloth("camarim", d.m("pano_fantasia_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col), bl.loc(p, rot, -1.0 + k * 0.52, 0.0), 0.46, 1.3, rot, 0.45, 0.0, "swallow")
            d.solid(p[0], p[1], 2.4, 0.8, 1.8, rot)
    _candles(d, h, name, 4, 0.93, 0.96, 2.2)
    if stage:
        _bunting(d, h, name, 8)


def _gallery(z, d, h, T, name, room):
    """Galeria de espelhos: espelhos altos na parede e uma roda de espelhos rachados fora do miolo (onde nasce o bando)."""
    x, y = room["pos"]
    r = room["r"]
    for j, (p, a) in enumerate(h.rim(name, 20, 0.87, 0.9, 0.42)):
        if h.put(p, 1.0):
            a3.standing_mirror(d, p, wtang(a), 3.2, 1.8, j % 5 == 2)
            d.solid(p[0], p[1], 2.0, 0.7, 3.0, wtang(a))
    for k in range(5):
        ang = 72.0 * k + 18.0
        p = P((x, y), r * 0.6, ang)
        if h.put(p, 0.9):
            a3.standing_mirror(d, p, wtang(math.radians(ang)) + 180.0, 2.6, 1.4, True, g="roda")
            d.solid(p[0], p[1], 1.6, 0.7, 2.6, wtang(math.radians(ang)))


def _music(z, d, h, T, name, room, harps=True):
    """Conservatório: bancadas na parede, tubos de órgão por fora e harpas (ou estantes de partitura) em roda."""
    rnd = d.rnd
    x, y = room["pos"]
    h.rings(name, T[name], (0.5, 0.62, 0.74), y=a3.RING_Y, w=0.16)              # pauta
    a3._benches(d, h, name, room)
    for j, (p, a) in enumerate(h.rim(name, 9, 0.99, 1.03, 0.5)):
        a3.organ_pipes(d, p, wtang(a), 5, 1.8, rnd.uniform(3.0, 4.2), 0.2)
    gold = d.m("orgao_tubo", bl.OLD_GOLD)
    for k in range(5):
        q = P((x, y), room["r"] * 0.6, 20.0 + 72.0 * k)
        if not h.put(q, 0.9, 0.4):
            continue
        if harps:
            d.tube("harpa", gold, [(q[0] - 0.5, 0.1, q[1]), (q[0] - 0.4, 2.0, q[1]), (q[0] + 0.5, 1.6, q[1]), (q[0] + 0.55, 0.1, q[1])], 0.07, 0.06, 5)
            for i in range(5):
                d.box("harpa", d.m("harpa_corda", (0.9, 0.88, 0.8)), (q[0] - 0.3 + i * 0.18, q[1]), (0.02, 1.7 - i * 0.1, 0.02), 0.0, 0.12)
            d.box("harpa", gold, q, (1.3, 0.14, 0.4), 0.0, 0.0)
            d.solid(q[0], q[1], 1.3, 0.6, 2.0)
        else:
            d.cyl("estante", d.m("arara", a3.WOOD_D), q, 0.04, 0.04, 1.3, 0.0, 4)
            d.box("estante", d.m("partitura", (0.92, 0.9, 0.84)), q, (0.6, 0.45, 0.04), 72.0 * k, 1.2, (-24, 0))
            d.solid(q[0], q[1], 0.5, 0.5, 1.4)


THEMES = {"foyer": _foyer, "adega": _cellar, "despensa": _pantry, "camarins": _dressing,
          "bastidores": lambda z, d, h, T, name, room: _dressing(z, d, h, T, name, room, True),
          "espelhos": _gallery, "harpas": _music, "partituras": lambda z, d, h, T, name, room: _music(z, d, h, T, name, room, False)}


def floor_mirror(d, q, rot, tones):
    """Espelho de chão da Dança: disco oval de vidro FOSCO deitado, aro de ouro velho baixo (anda-se por cima)."""
    d.blob("danca_espelho", tones[1], q, MIRROR_R + 0.7, rd.Y_PAD, 0.02, 24, sx=1.25, rot=rot)
    d.blob("danca_espelho", d.m("moldura", bl.OLD_GOLD), q, MIRROR_R + 0.22, rd.Y_PAD + 0.0006, 0.0, 24, sx=1.25, rot=rot)
    d.blob("danca_espelho", d.m("espelho_fosco", a3.GLASS), q, MIRROR_R, rd.Y_PAD + 0.0012, 0.0, 24, sx=1.25, rot=rot)
    d.blob("danca_espelho", d.m("espelho_fosco_c", (0.84, 0.88, 0.94)), (q[0] - 0.3, q[1] - 0.3), MIRROR_R * 0.42, rd.Y_PAD + 0.0018, 0.2, 10, sx=1.6, rot=rot + 30.0)
    d.reserve(q[0], q[1], MIRROR_R + 1.0)


def baile_sem_fim(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1613)
    rnd = d.rnd
    for q in ctx["packs"]:                                      # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    ev = ctx["event"]
    for q in ev["spots"]:
        d.reserve(q[0], q[1], 2.0)
    eroom = halls[ev["hall"]]
    ex, ey = eroom["pos"]
    in_deg = math.degrees(math.atan2(ev["doors"][0][1] - ey, ev["doors"][0][0] - ex))
    mirrors = [[round(v, 2) for v in P((ex, ey), eroom["r"] * 0.5, in_deg + 36.0 + 72.0 * k)] for k in range(5)]
    ev["mirrors"] = mirrors                                     # os 5 espelhos da Dança (contrato `mirrors` do check_dg60_json)
    for q in mirrors:
        d.reserve(q[0], q[1], MIRROR_R + 1.0)
    info = _signature(z, d, h, T, halls, ctx)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        marble_gate(z, d, pos, t, width, T[near][1])
    big = ("boss", "final", "event")
    for name, room in halls.items():
        a3.checker(d, room, T[name][1], 2.0 if room["r"] < 16 else 2.5)
        if room["role"] != "final":
            for (p, a) in th.wall_pts(h, name, int(room["r"] * (0.5 if room["role"] in big else 0.8))):
                _pilaster(d, p, a, rnd.uniform(2.6, 3.1))
    keep = [Vector(ctx["seal_pos"])] + [Vector(q[0]) for q in ctx["doors"]]

    def side(q, ang):
        v = Vector(q)
        if any((v - k).length < 6.0 for k in keep) or any((v - Vector(p)).length < 4.5 for p in ctx["packs"]):
            return
        k = rnd.random()
        if k < 0.42:
            a3.standing_mirror(d, q, math.degrees(-ang), rnd.uniform(2.4, 2.9), 1.3, rnd.random() < 0.3)
        elif k < 0.78:
            a3.candelabra(d, q, 1.9)
        else:
            d.flag(q, bl.BUNTING[rnd.randrange(len(bl.BUNTING))], 3.8, math.degrees(-ang), tatter=False, w=0.9, drop=1.6)
    h.corridor(side, every=3.1)
    # ---- chegada, rotunda, selo, antessala ----
    for name, room in halls.items():
        role = room["role"]
        x, y = room["pos"]
        if role == "entry":
            _candles(d, h, name, 4, 0.8, 0.86, 2.1)
            _bunting(d, h, name, 6)
        elif role == "fork":                                    # rotunda: anel de mármore, espelhos e castiçais alternados
            h.rings(name, T[name], (0.55, 0.8), y=a3.RING_Y, w=0.26)
            for j, (p, a) in enumerate(h.rim(name, 12, 0.88, 0.92, 0.55)):
                if not h.put(p, 1.0):
                    continue
                if j % 2:
                    a3.standing_mirror(d, p, wtang(a), 3.2, 1.7, False)
                    d.solid(p[0], p[1], 1.9, 0.7, 3.0, wtang(a))
                else:
                    a3.candelabra(d, p, 2.3, 1.25)
                    d.solid(p[0], p[1], 0.55, 0.55, 2.0)
            _bunting(d, h, name, 8)
        elif role == "seal":
            h.rings(name, T[name], (0.6,), y=a3.RING_Y, w=0.26)
            _candles(d, h, name, 5, 0.86, 0.9)
        elif role == "antechamber":                             # limiar do Coração: borda de pétalas e cristais
            h.rings(name, T[name], (0.5, 0.78), y=a3.RING_Y, w=0.26)
            for j, (p, a) in enumerate(h.rim(name, int(room["r"] * 1.9), 1.0, 1.04, 0.36)):
                a3.petal(d, p, a, rnd.uniform(2.2, 3.4), a3.PETALS[j % 3])
            for j, (p, a) in enumerate(h.rim(name, 6, 0.86, 0.9, 0.55)):
                if h.put(p, 0.9):
                    d.crystal(p, rnd.uniform(1.0, 1.4), (0.96, 0.86, 0.94))
                    d.solid(p[0], p[1], 1.2, 1.2, 2.0)
    # ---- salões de bando: um tema por salão ----
    for name, theme in ctx["themes"].items():
        THEMES[theme](z, d, h, T, name, halls[name])
    # ---- a Dança dos Espelhos: salão de baile fechado; 5 espelhos de chão em roda, pousos na borda, castiçais ----
    name = ev["hall"]
    h.rings(name, T[name], (0.3, 0.72), y=a3.RING_Y, w=0.28)
    d.blob("danca", T[name][0], (ex, ey), 3.2, rd.Y_PAD - 0.0004, 0.02, 32)
    d.arc("danca", T[name][1], (ex, ey), 3.2, 0.0, math.tau, 0.3, rd.Y_PAD, 0.1, 1.2)
    for k, q in enumerate(mirrors):
        floor_mirror(d, q, in_deg + 36.0 + 72.0 * k + 90.0, T[name])
    rd.pads(d, T[name], [tuple(q) for q in ev["spots"]], 1.4, g="pouso_danca")
    for q in ev.get("braziers", []):
        if h.put(q, 0.6):
            a3.candelabra(d, tuple(q), 2.6, 1.4)
            d.solid(q[0], q[1], 0.6, 0.6, 2.2)
    _wall_mirrors(d, h, name, 26, 4.4, 2.1, "danca_parede")
    _bunting(d, h, name, 10, 5.4, 1.06)
    # ---- chefes ----
    hints = []
    for (name, bid) in ctx["bosses"]:
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        back = opposite(h, name)
        bdeg = math.degrees(back)
        rot = wtang(back)
        ms = h.mouths(name)
        if bid == "boss_varo":                                # o banquete: mesas na parede, o cadeirão no fundo, vinho fosco
            h.rings(name, T[name], (0.3, 0.52, 0.74), y=a3.RING_Y, w=0.26)
            wine = [d.m("patch_vinho_fosco_a", WINE_A), d.m("patch_vinho_fosco_b", WINE_B)]
            for (p, a) in h.rim(name, 12, 0.4, 0.8):
                d.blob(name, wine[rnd.randrange(2)], p, rnd.uniform(0.4, 1.0), 0.0226, 0.45)
            tq = P((x, y), r * 0.95, bdeg)
            d.box("trono", d.m("trono_veludo", a3.VELVET), tq, (1.9, 0.9, 1.5), rot, 0.0)
            d.box("trono", d.m("trono_veludo", a3.VELVET), bl.loc(tq, rot, 0.0, -0.6), (1.9, 3.0, 0.3), rot, 0.0)
            d.box("trono", d.m("trono_ouro", bl.OLD_GOLD), bl.loc(tq, rot, 0.0, -0.62), (2.2, 0.3, 0.36), rot, 3.0)
            bl.mask(d, "trono", bl.loc(tq, rot, 0.0, -0.42), 3.9, rot, 1.3)
            d.solid(tq[0], tq[1], 2.4, 1.8, 3.0, rot)
            for j in range(16):
                a = math.tau * (j + 0.5) / 16
                if _adiff(a, back) < 0.3 or any(_adiff(a, m) < 0.5 for m in ms):
                    continue
                if j % 2 == 0:
                    p = P((x, y), r * 0.99, math.degrees(a))
                    bl.banquet(z, d, p, wtang(a), 4.6)
                    d.reserve(p[0], p[1], 2.6)
                else:
                    p = P((x, y), r * 0.94, math.degrees(a))
                    a3.candelabra(d, p, 2.3, 1.3)
                    d.solid(p[0], p[1], 0.6, 0.6, 2.2)
                    d.flag(P((x, y), r * 1.03, math.degrees(a)), a3.VELVET, 5.4, wtang(a), tatter=False, w=1.2, drop=2.2)
            adds = rd.rel(room, VARO_ADDS)
            rd.pads(d, T[name], adds, 1.3)
            hints.append(rd.boss_hint(room, adds=adds, note="Varo: F2 = 3 reveler_guest nos pontos `adds` (deslocamentos do catalogo, relativos); mesas e cadeirao fora de clear_r"))
        elif bid == "boss_prima_donna":                       # o teatro: o palco no fundo (na parede), plateia em arco, bandeirolas
            h.rings(name, T[name], (0.34, 0.6, 0.8), y=a3.RING_Y, w=0.26)
            bl.stage(z, d, P((x, y), r * 1.09, bdeg), rot)
            fq = P((x, y), r * 1.09 + 3.2, bdeg)                 # fecha a fresta entre o fundo do palco e a rocha (a luta encostava e o grupo prendia)
            d.solid(fq[0], fq[1], 9.4, 5.2, 1.2, rot)
            a3._benches(d, h, name, room, rows=((0.9, 0.45), (0.96, 0.9)), skip=lambda a: _adiff(a, back) < 0.5)
            _bunting(d, h, name, 12, 5.6, 1.06)
            hints.append(rd.boss_hint(room, stage=[[round(v, 2) for v in P((x, y), r * 1.09, bdeg)]],
                                      note="Prima-Donna: sem pontos fixos (Aria e Notas em volta dela; o Coro nasce perto de quem esta longe); o palco e so cenario, fora de clear_r"))
        elif bid == "boss_countess":                          # o Salão Espelhado: espelhos altos na parede, castiçais, os 3 pousos
            h.rings(name, T[name], (0.26, 0.5, 0.74), y=a3.RING_Y, w=0.26)
            _wall_mirrors(d, h, name, 28, 4.4, 2.1, "salao")
            _candles(d, h, name, 10, 0.92, 0.95, 2.4)
            cover = rd.rel(room, rd.COUNTESS_COVER)
            for q in cover:
                d.blob("pouso_chefe", T[name][1], q, 1.7, rd.Y_PAD, 0.03, 20, sx=1.25, rot=rnd.uniform(0, 180))
                d.blob("pouso_chefe", T[name][0], q, 1.0, rd.Y_PAD + 0.0002, 0.03, 16, sx=1.25)
            hints.append(rd.boss_hint(room, cover=cover, cover_r=2.5, note="Condessa: 3 standing_mirror nos pontos `cover` (deslocamentos do catalogo, relativos)"))
        elif bid == "boss_ressoa":                            # a sala de concerto: o órgão grande no fundo, bancadas, estrado
            h.rings(name, T[name], (0.34, 0.5, 0.66), y=a3.RING_Y, w=0.16)
            d.blob("estrado", T[name][0], (x, y), 3.4, rd.Y_PAD - 0.0004, 0.02, 32)
            a3._benches(d, h, name, room, rows=((0.9, 0.45), (0.96, 0.9)), skip=lambda a: _adiff(a, back) < 1.25)
            n = 23
            for k in range(n):
                u = (k - (n - 1) * 0.5) / ((n - 1) * 0.5)
                p = P((x, y), r * 1.02, math.degrees(back + u * 1.1))
                hh = 7.0 - 4.2 * abs(u)
                d.cyl("orgao", d.m("orgao_tubo", bl.OLD_GOLD) if k % 2 else d.m("orgao_tubo_esc", (0.66, 0.56, 0.36)), p, 0.34, 0.34, hh, 0.0, 6)
                d.cyl("orgao", d.m("orgao_tubo_esc", (0.66, 0.56, 0.36)), p, 0.4, 0.22, 0.4, hh, 6)
            cq = P((x, y), r * 0.98, bdeg)
            d.box("orgao", d.m("orgao_console", a3.WOOD_D), cq, (3.6, 1.3, 1.2), rot, 0.0)
            d.box("orgao", d.m("orgao_teclas", (0.94, 0.92, 0.86)), bl.loc(cq, rot, 0.0, 0.5), (3.0, 0.1, 0.4), rot, 1.0, (12, 0))
            bl.mask(d, "orgao", P((x, y), r * 1.02, bdeg), 5.4, rot, 1.6)
            d.solid(cq[0], cq[1], 3.6, 1.3, 1.4, rot)
            adds = rd.rel(room, RESSOA_ADDS)
            rd.pads(d, T[name], adds, 1.3)
            hints.append(rd.boss_hint(room, adds=adds, note="Ressoa: F2 = 4 organ_pipe (lacaios parados) nos pontos `adds` (deslocamentos do catalogo, relativos)"))
        else:                                                 # O Coração (Eco de Amarante): pétalas, pousos dos Pedestais e das ilhas, a Coroa Vazia
            h.rings(name, T[name], (0.3, 0.56, 0.82), y=a3.RING_Y, w=0.26)
            for j, (p, a) in enumerate(h.rim(name, 34, 1.0, 1.05, 0.36)):
                a3.petal(d, p, a, rnd.uniform(2.2, 3.6), a3.PETALS[j % 3])
            for j, (p, a) in enumerate(h.rim(name, 24, 1.1, 1.16, 0.3)):
                a3.petal(d, p, a, rnd.uniform(3.6, 5.0), a3.PETALS[(j + 1) % 3], 30.0)
            _candles(d, h, name, 9, 0.92, 0.95, 2.4)
            islands = rd.rel(room, rd.ECHO_ISLANDS)
            for q in islands:
                d.blob("ilha", T[name][0], q, 4.0, rd.Y_PAD - 0.0004, 0.05, 28)
            rd.pads(d, T[name], rd.ECHO_PEDESTALS, 1.6)
            kq = P((x, y), r * 1.08, bdeg)
            gold = d.m("coroa_ouro", bl.OLD_GOLD)
            for k in range(10):
                q = P(kq, 1.8, 36.0 * k)
                d.box("coroa", gold, q, (1.2, 0.5, 0.2), -36.0 * k + 90.0, 7.2)
                d.cyl("coroa", d.m("glow_coroa", (0.98, 0.92, 0.98)), q, 0.26, 0.0, 1.5, 7.7, 4)
            for k in range(7):
                q = P(kq, 1.5, 180.0 + bdeg - 75.0 + 25.0 * k)
                d.cloth("coroa", d.m("pano_espelho", (0.82, 0.86, 0.92)), q, 0.8, 5.0 - abs(k - 3) * 0.5, rot, 2.0 + abs(k - 3) * 0.5, -0.4, "teeth")
            hints.append(rd.boss_hint(room, pedestals=[tuple(q) for q in rd.ECHO_PEDESTALS], islands=islands, island_r=4.0,
                                      senses=["sense_sight", "sense_hearing", "sense_smell", "sense_taste"],
                                      note="Eco: `pedestals` sao os pontos ABSOLUTOS do monsters_catalog (o salao tem o mesmo centro do rift_heart); `islands` = os do rift_heart"))
    z.data["boss_hint"] = hints
    th._finish(z, d)
    return info


DRESS = {"baile_sem_fim": baile_sem_fim}
