"""Colmeia Profunda (`rift_hive`, pacote M3; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3.2): a Fenda da Colmeia
refeita em masmorra grande do 60. Carregado sozinho pelo build_dg60.py (`RID`, `ENTRY`, `DRESS`).

Planta (x, z do jogo): a chegada cai no oeste; a ala A (túneis de raiz, viveiros) desce pelo sudoeste e volta ao Poço da
Debulhadora (atalho 1 até a chegada); o evento "Queimar a Biomassa" (3 nós vivos seguram a porta de saída) no miolo oeste;
a bifurcação no centro: ala B pelo sul (ovos, casulos: a Avó-Casulo) e ala C pelo norte (ácido, esporos: a cisterna da
Válvula-Mor), as duas dão no salão do Selo; a ala D contorna pelo nordeste até a câmara da Rainha-Ninhada (atalho 2 volta
ao Selo); antessala e o Ninho da Mãe no sudeste.

Pontos fixos dos chefes:
  * Válvula-Mor: as ilhas da Maré Ácida são pontos ABSOLUTOS na skill (skills_catalog `mob_valve_tide`, os do dg_digest):
    o salão dela TEM de ficar em (7,5, -45) com raio 20. Não mova `boss3`.
  * Rainha-Ninhada e Mãe-Ninho: lacaios em pontos `abs` do mapa de origem (dg_brood, casa 7,5/-45; hive_core, casa 0/-72):
    o boss_hint leva `abs_shift` (MapsCatalog lê por id do chefe; RiftSystem.shift_phases).
Biomassa: Debulhadora e Avó-Casulo são nó-mãe (raio 8, só o miolo da arena); os salões "no" têm um Nó da Colmeia no bando
(notável), com raio de biomassa NODE_CREEP_R em `creep_hint.nodes` (fica dentro do salão: os corredores chegam limpos).
Boca-de-Raiz não entra em bando (spawner `creep_only`).

Regras de chão: tinta só em tons do próprio chão, âmbar só em volume, ácido oliva fosco; nada vermelho/laranja no chão.
"""
import math

from mathutils import Vector

import act3_dress as a3
import act4_fields as af
import dg60_dress as dd
import hive_dress as hv
import rift_dress as rd
import throne_dress as th
from act3_dress import P, opposite, stains
from zone_lib import along

RID = "rift_hive"
NODE_CREEP_R = 8.0
VALVE_HOME = (7.5, -45.0)                 # casa da Válvula-Mor (dg_digest) = casa da Rainha no dg_brood
VALVE_ISLANDS = [(18.06, -48.73), (11.23, -34.44), (-3.06, -41.27), (3.77, -55.56)]          # ABSOLUTOS (skills_catalog mob_valve_tide)
VALVE_ISLANDS_ALT = [(18.33, -39.82), (2.32, -34.17), (-3.33, -50.18), (12.68, -55.83)]
VALVE_POOLS = [(23.74, -37.23), (-0.27, -28.76), (-8.74, -52.77), (15.27, -61.24)]           # poças do dg_digest (raio 2)
QUEEN_HOME = (7.5, -45.0)
QUEEN_NODES = rd.QUEEN_NODES             # ABSOLUTOS do dg_brood
MOTHER_HOME = rd.MOTHER_HOME
MOTHER_SYNAPSES, MOTHER_NODES = rd.MOTHER_SYNAPSES, rd.MOTHER_NODES       # relativos à Mãe-Ninho

_SYN, _GRAND, _NODE = "synapse_link", "grand_synapse_b3", "hive_node"
ENTRY = {
    "name": "Colmeia Profunda", "seed": 113, "dress": "colmeia_profunda",
    "rock": (0.37, 0.37, 0.28), "floor": (0.52, 0.52, 0.41), "top": (0.28, 0.3, 0.2), "glow": (0.94, 0.74, 0.36),
    "rift": {"boss": "boss_brood_queen", "guardian": "boss_nest_mother", "act": 4, "music": "hive",
             "ambient": (0.92, 0.94, 0.78), "sun": 0.7, "mission_mobs": {"synapse": ["synapse_link", "grand_synapse_b3"], "node": "hive_node"},
             "object_halls": ["atrio", "a1", "a2", "b1", "b2", "c1", "c2"]},
    "halls": {
        "entrada": (-95.9, 25.4, 11, "entry"),
        "atrio": (-94.4, 69.3, 12, "trash"),
        "a1": (-64.3, 101.8, 12, "trash"),
        "a2": (-21.0, 102.3, 12, "trash"),
        "boss1": (-43.4, 65.2, 17, "boss"),
        "evento": (-39.3, 19.7, 18, "event"),
        "fork": (1.6, 4.0, 13, "fork"),
        "b1": (-1.5, 50.5, 12, "trash"),
        "b2": (46.0, 66.0, 12, "trash"),
        "boss2": (56.8, 22.5, 17, "boss"),
        "c1": (-33.5, -23.1, 12, "trash"),
        "c2": (-31.8, -68.4, 12, "trash"),
        "boss3": (7.5, -45.0, 20, "boss"),
        "selo": (42.6, -20.9, 12, "seal"),
        "d1": (50.3, -69.5, 12, "trash"),
        "d2": (94.4, -69.4, 12, "trash"),
        "boss4": (103.8, -25.9, 20, "boss"),
        "antecamara": (108.9, 19.1, 14, "antechamber"),
        "final": (92.4, 61.4, 20, "final"),
    },
    "themes": {"atrio": "raizes", "a1": "ovos", "a2": "no", "b1": "ovos", "b2": "no", "c1": "acido", "c2": "no", "d1": "casulos", "d2": "no"},
    "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
              ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
              ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
              ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
              ("boss1", "entrada"), ("boss4", "selo")],
    "bends": {"entrada>atrio": -0.05, "atrio>a1": -0.05, "a1>a2": 0.05, "a2>boss1": -0.08, "boss1>evento": -0.08,
              "evento>fork": 0.05, "fork>b1": -0.05, "b1>b2": 0.05, "b2>boss2": -0.05, "boss2>selo": -0.05,
              "fork>c1": -0.08, "c1>c2": 0.05, "c2>boss3": 0.05, "boss3>selo": -0.05, "fork>selo": -0.08,
              "selo>d1": 0.05, "d1>d2": -0.05, "d2>boss4": 0.05, "boss4>antecamara": -0.08, "antecamara>final": 0.08,
              "boss1>entrada": -0.05, "boss4>selo": 0.05},
    "seal": ("selo", "d1"),
    "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
    "event": {"hall": "evento", "kind": "nodes"},
    "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
              "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
    "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                 "d1", "d2", "boss4", "antecamara", "final"],
    "packs": [
        ("entrada>atrio", [("gnawer_b2", 3)], None),                             # aquecimento (sem notável)
        ("atrio", [("gnawer_b2", 2), ("leaper_b2", 2)], None),
        ("atrio>a1", [("leaper_b2", 4)], None),                                  # ala A: túneis de raiz, Ninhada II
        ("a1", [("gnawer_b2", 4)], None),
        ("a1>a2", [("gnawer_b3", 3)], _SYN),
        ("a2", [("carapace_b2", 3)], _NODE),                                     # câmara com nó: biomassa no salão
        ("a2>boss1", [("leaper_b3", 3)], _GRAND),
        ("fork", [("carapace_b3", 3)], _SYN),                                    # guarda da bifurcação
        ("fork>b1", [("carapace_b2", 4)], _GRAND),                               # ala B (Avó-Casulo): couraças e ovos
        ("b1", [("sporecaster_b2", 3)], _SYN),
        ("b1>b2", [("carapace_b3", 3)], _GRAND),
        ("b2", [("gnawer_b3", 3)], _NODE),
        ("b2>boss2", [("carapace_b3", 3)], _SYN),
        ("fork>c1", [("sporecaster_b2", 4)], _GRAND),                            # ala C (Válvula-Mor): esporeiros e ácido
        ("c1", [("sporecaster_b3", 3)], _SYN),
        ("c1>c2", [("leaper_b3", 3)], _GRAND),
        ("c2", [("sporecaster_b3", 3)], _NODE),
        ("c2>boss3", [("gnawer_b3", 4)], _SYN),
        ("selo>d1", [("gnawer_b3", 4)], _GRAND),                                 # ala D (Rainha-Ninhada): a ninhada III
        ("d1", [("leaper_b3", 4)], _SYN),
        ("d1>d2", [("carapace_b3", 3)], _GRAND),
        ("d2", [("gnawer_b3", 3)], _NODE),
        ("d2>boss4", [("leaper_b3", 3)], _SYN),
        ("boss4>antecamara", [("carapace_b3", 4)], _GRAND),                      # antessala: 3 bandos de elite
        ("antecamara", [("sporecaster_b3", 4)], _GRAND),
        ("antecamara>final", [("leaper_b3", 4)], _SYN),                          # a guarda do coração
    ],
    "bosses": [("boss1", "boss_thresher"), ("boss2", "boss_cocoon_grandmother"), ("boss3", "boss_grand_valve"),
               ("boss4", "boss_brood_queen"), ("final", "boss_nest_mother")],
    "shot_packs": ("p01", "p06", "p11", "p19", "p26"),
}


def _chitin(d):
    return d.m("quitina_54", af.CHITIN_D), d.m("quitina_70", af.CHITIN)


def valve_gate(z, d, pos, t, width, floor_dark, hh=3.0, L=8.0):
    """Porta que a sim fecha (atalho, evento), no jeito da colmeia: dois batentes de quitina com costelas em leque e a
    soleira em tom escuro do chão. Colisores iguais aos do dg60_dress.door_gate (o vão de `width` m é a única passagem)."""
    t = Vector(t)
    n = Vector((-t.y, t.x))
    rot = along(n.x, n.y)                                       # x local atravessa o corredor
    dark, light = _chitin(d)
    lip = d.m("valvula_labio", (0.6, 0.58, 0.46))
    for s in (-1, 1):
        inner = Vector(pos) + n * s * (width * 0.5 + 0.6)
        d.box("porta", dark, (inner.x, inner.y), (1.2, hh, 1.6), rot, 0.0)
        d.box("porta", light, (inner.x, inner.y), (1.5, 0.26, 1.9), rot, hh)
        d.cyl("porta", lip, (inner.x, inner.y), 0.95, 0.6, 0.7, hh + 0.26, 7, jitter=0.1)
        far = Vector(pos) + n * s * (width * 0.5 + L * 0.5)
        d.box("porta", dark, (far.x, far.y), (L, hh * 0.8, 1.2), rot, 0.0)
        z.ob("wall", round(far.x, 2), round(far.y, 2), (L, hh, 1.8), rot, visible=False)
        for j in (-1, 1):                                       # costelas dos dois lados do batente, curvando para o vão
            e = inner + t * j * 1.5 + n * s * 0.9
            af.rib(d, (e.x, e.y), along(-n.x * s, -n.y * s), 3.2, 1.7, r0=0.2)
        d.reserve(inner.x, inner.y, 2.0)
    a, b = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
    d.strip("porta_soleira", floor_dark, [a, Vector(pos), b], 0.8, rd.Y_CRACK, 0.15)
    d.reserve(pos[0], pos[1], width * 0.5 + 0.5)


def _signature(z, d, h, T, halls, ctx, rock):
    """A assinatura da Fenda (igual à do dg60_dress, com pedra = quitina): pousos dos objetos de missão (só nos salões de
    bando antes do selo), estrado do eco, lanterna, o rasgo, o selo de jade e as fendas."""
    rnd = d.rnd
    objs, names = [], []
    for name in ctx["object_halls"]:
        room = halls[name]
        for deg in th._far_angles(h, name, 2, 15.0, 80.0):
            q = P(room["pos"], room["r"] * 0.6, deg)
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
    rd.jade_lantern(d, lan, af.CHITIN_D)
    d.solid(lan[0], lan[1], 0.7, 0.7, 2.0)
    out = Vector(ctx["out"])
    back = Vector(ctx["exit"]) + out * 2.4
    rd.tear(d, (back.x, back.y), along(-out.y, out.x), rock)
    rd.seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], af.CHITIN_D, af.CHITIN, T[ctx["seal_hall"]][1])
    for name, room in halls.items():
        for (p, a) in h.rim(name, dd.SEAMS[room["role"]], 0.95, 0.98, 0.5):
            rd.seam(d, p, a + math.pi + rnd.uniform(-0.45, 0.45), room["r"] * rnd.uniform(0.3, 0.5), T[name][1])
            rd.shard(d, P(room["pos"], room["r"] * 1.03, math.degrees(a)), rnd.uniform(0.9, 1.5), 3, rock)
    keep = [Vector(ctx["seal_pos"])] + [Vector(q[0]) for q in ctx["doors"]]
    for name, poly in z.road_polys.items():
        for i in range(5, len(poly) - 5, 13):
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


def _node_pad(d, q, tones, r=2.6):
    """Pouso de um nó vivo: terra revolvida em tons do chão."""
    d.blob("pouso_no", tones[1], q, r, 0.0231, 0.25, 18)
    d.blob("pouso_no", tones[0], q, r * 0.58, 0.0234, 0.2, 14)


def _back_ribs(d, c, r, back, n=4, h0=6.0, step=8.0):
    """Arco de costelas grandes no fundo do salão (na parede, fora da luta)."""
    for s in (-1, 1):
        for k in range(n):
            q = P(c, r * 1.03, back + s * (7.0 + step * k))
            af.rib(d, q, hv.inward(c, q), h0 - 0.8 * k, 3.0 - 0.3 * k, r0=0.34)


def colmeia_profunda(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1709)
    rnd = d.rnd
    rock = (0.3, 0.31, 0.24)
    for q in ctx["packs"]:                                      # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    ev = ctx["event"]
    ev.pop("braziers", None)                                    # braseiros são do Torneio/Velas: aqui o evento são os 3 nós
    for q in ev["spots"]:
        d.reserve(q[0], q[1], 2.0)
    info = _signature(z, d, h, T, halls, ctx, rock)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        valve_gate(z, d, pos, t, width, T[near][1])
    big = ("boss", "final", "event")
    for name, room in halls.items():                            # o que todo salão tem: musgo, veias, costelas e casulos na parede
        isbig = room["role"] in big
        stains(d, h, name, room, int(room["r"] * (0.45 if isbig else 0.8)), "musgo", 0.06, 1.0, 2.4)
        hv.veins(d, room["pos"], room["r"], T[name][1], 7 if room["r"] < 16 else 10, r0=0.26 if room["r"] < 16 else 0.32)
        hv._wall_ribs(d, h, name, room, 1.2, 3.6 if isbig else 3.0)
        hv._wall_cocoons(d, h, name, room, 0.8)

    def side(q, ang):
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
    far = lambda name, n=1, sep=80.0: th._far_angles(h, name, n, 15.0, sep)
    nodes = []
    # ---- entrada, bifurcação, selo, antessala ----
    for name, room in halls.items():
        role = room["role"]
        x, y = room["pos"]
        if role == "entry":
            hv._lights(d, h, name, room, 5, 0.82, 0.88, 2.6)
        elif role == "fork":
            h.rings(name, T[name], (0.55,), y=hv.RING_Y, w=0.26)
            hv._lights(d, h, name, room, 5, 0.88, 0.92)
        elif role == "seal":
            h.rings(name, T[name], (0.6,), y=hv.RING_Y, w=0.26)
            hv._lights(d, h, name, room, 4, 0.86, 0.9)
            for j, (p, a) in enumerate(h.rim(name, 12, 1.0, 1.04, 0.42)):
                hv.plate(d, p, a, rnd.uniform(2.0, 2.8), j)
        elif role == "antechamber":                             # o limiar do coração: pétalas altas, costelas no fundo
            h.rings(name, T[name], (0.5, 0.82), y=hv.RING_Y, w=0.28)
            for j, (p, a) in enumerate(h.rim(name, 18, 1.0, 1.04, 0.4)):
                hv.plate(d, p, a, rnd.uniform(2.6, 3.6), j, 28.0)
            _back_ribs(d, (x, y), room["r"], math.degrees(opposite(h, name)), 3, 5.0)
            hv._lights(d, h, name, room, 6, 0.86, 0.9, 2.6)
    # ---- salões de bando: um tema por salão ----
    for name, theme in ctx["themes"].items():
        room = halls[name]
        x, y = room["pos"]
        if theme == "ovos":                                     # viveiro: posturas de ovos em volta
            for (p, a) in h.rim(name, 9, 0.72, 0.84, 0.5):
                if h.put(p, 1.5):
                    hv.egg_clutch(d, p, rnd.randint(4, 6), rnd.uniform(0.9, 1.2))
                    d.reserve(p[0], p[1], 1.4)
            hv._lights(d, h, name, room, 4)
        elif theme == "casulos":                                # cachos de casulos (colidem) na borda
            for (p, a) in h.rim(name, 8, 0.74, 0.84, 0.5):
                if h.put(p, 2.2):
                    af.cocoons(d, p, rnd.randint(3, 5), 1.2, 1.1)
                    d.solid(p[0], p[1], 2.4, 2.4, 1.4)
            hv._lights(d, h, name, room, 4)
        elif theme == "raizes":                                 # túnel de raiz: raízes em leque na parede, ossos
            for (p, a) in h.rim(name, 6, 0.86, 0.9, 0.55):
                if h.put(p, 1.6):
                    af.roots(d, p, 5, 3.2, 0.2, start=a)
                    d.reserve(p[0], p[1], 1.6)
            for (p, a) in h.rim(name, 5, 0.6, 0.74, 0.5):
                if h.put(p, 1.0):
                    d.bones(p, rnd.randint(3, 6), 1.1)
            hv._lights(d, h, name, room, 5)
        elif theme == "acido":                                  # estômago: uma poça de ácido na parede, ossos do que foi digerido
            g = far(name)[0] + 45.0
            q = P((x, y), room["r"] * 0.66, g)
            if h.put(q, 2.6):
                hv.acid(z, d, "acido_" + name, q, 1.8, y=hv.Y_ACID)
            for (p, a) in h.rim(name, 6, 0.6, 0.8, 0.5):
                if h.put(p, 1.0):
                    d.bones(p, rnd.randint(4, 7), 1.2)
            hv._lights(d, h, name, room, 5)
        elif theme == "no":                                     # câmara com nó (o nó nasce com o bando no centro): pétalas e bolsas
            _node_pad(d, (x, y), T[name], 3.4)
            nodes.append([x, y, NODE_CREEP_R])
            for j, (p, a) in enumerate(h.rim(name, 14, 0.99, 1.04, 0.42)):
                hv.plate(d, p, a, rnd.uniform(2.2, 3.0), j)
            for j, (p, a) in enumerate(h.rim(name, 6, 0.8, 0.86, 0.5)):
                if h.put(p, 1.2):
                    for i in range(3):
                        hv.sac_stalk(d, P(p, 0.5, 120.0 * i + j * 20.0), rnd.uniform(1.6, 2.6), 120.0 * i + j * 20.0, s=1.2)
                    d.solid(p[0], p[1], 1.6, 1.6, 2.0)
    # ---- Queimar a Biomassa: 3 nós vivos no salão; a raiz de cada um corre até a porta de saída (é ela que os nós seguram) ----
    room = halls[ev["hall"]]
    x, y = room["pos"]
    r = room["r"]
    h.rings(ev["hall"], T[ev["hall"]], (0.3, 0.86), y=hv.RING_Y, w=0.3)
    exit_door = Vector(ev["doors"][-1][:2])
    pts = []
    base = math.degrees(math.atan2(exit_door.y - y, exit_door.x - x)) + 180.0      # o 1º nó no fundo, longe da porta de saída
    for k in range(3):
        q = P((x, y), r * 0.5, base + 120.0 * k)
        q = (round(q[0], 2), round(q[1], 2))
        pts.append([q[0], q[1]])
        _node_pad(d, q, T[ev["hall"]], 3.0)
        d.reserve(q[0], q[1], 3.2)
        mid = (Vector(q) + exit_door) * 0.5 + Vector((y - q[1], q[0] - x)).normalized() * 2.0
        d.strip("raiz_no", T[ev["hall"]][1], [Vector(q), mid, Vector((x, y)) + (exit_door - Vector((x, y))) * 0.93], 0.6, hv.Y_VEIN + 0.0003, 0.4, taper="point")
    ev["nodes"] = pts
    rd.pads(d, T[ev["hall"]], [tuple(q) for q in ev["spots"]], 1.4, g="pouso_evento")
    for j, (p, a) in enumerate(h.rim(ev["hall"], 22, 1.0, 1.04, 0.4)):
        hv.plate(d, p, a, rnd.uniform(2.4, 3.4), j)
    for (p, a) in h.rim(ev["hall"], 9, 0.93, 0.96, 0.55):
        if h.put(p, 0.6):
            hv.sac_stalk(d, p, 2.7, math.degrees(a) + 180.0, s=1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    # ---- chefes ----
    hints = []
    for (name, bid) in ctx["bosses"]:
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        tones = T[name]
        back = math.degrees(opposite(h, name))
        if bid == "boss_thresher":                              # o Poço de Raiz: palha, raízes em estrela, o miolo é biomassa (nó-mãe)
            h.rings(name, tones, (0.47, 0.82), y=hv.RING_Y, w=0.3)
            straw = d.m("patch_palha_colmeia", (0.58, 0.55, 0.4))
            for (p, a) in h.rim(name, 12, 0.88, 0.93, 0.5):
                d.blob("palha", straw, p, rnd.uniform(1.0, 1.6), 0.0226, 0.3, 10)
            for k in (-1, 0, 1):
                q = P((x, y), r * 1.02, back + 24.0 * k)
                af.roots(d, q, 5, 4.4, 0.3, start=math.radians(back + 180.0 + 24.0 * k) - 0.9)
            _back_ribs(d, (x, y), r, back, 3, 5.0, 10.0)
            hv._lights(d, h, name, room, 7, 0.92, 0.95, 2.6)
            hints.append(rd.boss_hint(room, creep_r=8.0, mother_node=True,
                                      note="Debulhadora: no-mae (Balance.ACT4_THRESHER_CREEP_R = 8 m: o miolo vira biomassa, a borda fica limpa); "
                                           "Raiz Que Sobe bate em quem pisa na biomassa; F2 = 4 Roedores + 1 no em volta dela (sem pontos fixos)"))
        elif bid == "boss_cocoon_grandmother":                  # o Ninho Velho: casulos e posturas velhas na parede
            h.rings(name, tones, (0.47, 0.82), y=hv.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 13, 0.9, 0.94, 0.5)):
                if j % 2:
                    hv.egg_clutch(d, p, rnd.randint(4, 6), rnd.uniform(0.9, 1.2))
                else:
                    af.cocoons(d, P((x, y), r * 0.97, math.degrees(a)), 3, 1.0, 1.2)
            for k in range(7):
                af.cocoons(d, P((x, y), r * 1.03, back - 30.0 + 10.0 * k), 3, 1.0, 1.3 + 0.2 * (k % 2))
            hv._lights(d, h, name, room, 7, 0.93, 0.96, 2.6)
            hints.append(rd.boss_hint(room, creep_r=8.0, mother_node=True, egg_ring_note="Balance.ACT4_HATCH_RING",
                                      note="Avo-Casulo: no-mae (ACT4_GRANNY_CREEP_R = 8 m); Eclosao poe os ovos num anel em volta dela "
                                           "(sem pontos fixos; o salao inteiro e chao livre)"))
        elif bid == "boss_grand_valve":                         # a cisterna: ilhas ABSOLUTAS da Maré Ácida, poças na parede, o poço
            h.rings(name, tones, (0.42, 0.8), y=hv.RING_Y, w=0.26)
            for j, q in enumerate(VALVE_ISLANDS + VALVE_ISLANDS_ALT):
                d.arc("ilha", tones[0], q, 2.8, 0.0, math.tau, 0.3, 0.0234, 0.1, 1.2)
                if j < 4:
                    d.blob("ilha", tones[0], q, 1.0, 0.0232, 0.08, 12)
            ms = h.mouths(name)
            pools = []
            for k, q in enumerate(VALVE_POOLS):
                a = math.atan2(q[1] - y, q[0] - x)
                if any(abs(math.atan2(math.sin(a - m), math.cos(a - m))) < 0.6 for m in ms):
                    continue
                hv.acid(z, d, "cisterna_%d" % k, q, 2.0, hv.Y_ACID)
                pools.append([q[0], q[1], 2.0])
            lip = d.m("valvula_labio", (0.6, 0.58, 0.46))       # o anel de músculo em volta do poço (baixo, sem colisor)
            for k in range(10):
                d.rock("poco", lip, P((x, y), r * 0.17, 36.0 * k), 0.75, 0.0, 0.5, sx=1.5, rot=-36.0 * k + 90.0)
            for (p, a) in h.rim(name, 10, 0.94, 0.97, 0.6):
                if h.put(p, 0.5):
                    hv.sac_stalk(d, p, 2.6, math.degrees(a) + 180.0, s=1.15)
                    d.solid(p[0], p[1], 0.5, 0.5, 2.0)
            hint = rd.boss_hint(room, islands=VALVE_ISLANDS, islands_alt=VALVE_ISLANDS_ALT, island_r=3.0, pit_r=round(r * 0.14, 2),
                                note="Valvula-Mor: Mare Acida alterna `islands` / `islands_alt`, pontos ABSOLUTOS da skill mob_valve_tide "
                                     "(os do dg_digest): este salao fica em (7.5, -45) como a cisterna de la. `acid_pools` colidem")
            hint["acid_pools"] = pools
            hint["clear_r"] = 16.0                              # como no dg_digest (as poças ficam a 18 m do centro)
            hints.append(hint)
        elif bid == "boss_brood_queen":                         # câmara da Rainha: pousos dos 4 nós, leito de casulos no fundo
            h.rings(name, tones, (0.5, 0.8), y=hv.RING_Y, w=0.3)
            shift = (round(x - QUEEN_HOME[0], 2), round(y - QUEEN_HOME[1], 2))
            cn = [(round(q[0] + shift[0], 2), round(q[1] + shift[1], 2)) for q in QUEEN_NODES]
            rd.pads(d, tones, cn, 2.4, "pouso_no")
            for k in range(7):
                af.cocoons(d, P((x, y), r * 0.94, back - 36.0 + 12.0 * k), 3, 1.0, 1.2)
            _back_ribs(d, (x, y), r, back, 3, 5.4, 16.0)
            hv._lights(d, h, name, room, 8, 0.93, 0.96, 2.6)
            hints.append(rd.boss_hint(room, corner_nodes=cn, abs_shift=list(shift), node_id="hive_node", creep_on_phase=2,
                                      note="Rainha-Ninhada: os Nos da Ninhada no monsters_catalog sao pontos ABSOLUTOS do dg_brood (casa em "
                                           "7.5, -45): aqui some `abs_shift` a cada um (= `corner_nodes`)"))
        else:                                                   # o Ninho da Mãe: costelas altas, pousos das 2 sinapses e dos 4 nós, o coração no fundo
            h.rings(name, tones, (0.34, 0.6, 0.84), y=hv.RING_Y, w=0.3)
            syn, cn = rd.rel(room, MOTHER_SYNAPSES), rd.rel(room, MOTHER_NODES)
            rd.pads(d, tones, syn, 1.8, "pouso_no")
            rd.pads(d, tones, cn, 2.4, "pouso_no")
            for j, (p, a) in enumerate(h.rim(name, 22, 0.98, 1.03, 0.4)):
                af.rib(d, p, hv.inward((x, y), p), rnd.uniform(3.6, 4.8), rnd.uniform(2.0, 2.8), color=af.CHITIN if j % 2 else af.CHITIN_D, r0=0.3)
            kq = P((x, y), r * 1.08, back)                      # o coração no alto da colina de carne, na parede do fundo
            dark, light = _chitin(d)
            d.cyl("coracao", dark, kq, 3.4, 2.4, 1.8, 0.0, 9, jitter=0.1)
            d.cyl("coracao", light, kq, 2.4, 1.8, 1.6, 1.8, 8, jitter=0.1)
            d.cyl("coracao", d.m("casulo", af.COCOON), kq, 1.8, 0.6, 1.5, 3.4, 8, jitter=0.08)
            for k in range(5):
                d.rock("coracao", d.m("glow_bolsa_ambar", af.SAC_GLOW), P(kq, 1.7, 72.0 * k), 0.44, 4.4 + 0.5 * (k % 2), 0.95)
            _back_ribs(d, (x, y), r, back, 4, 6.6)
            hv._lights(d, h, name, room, 9, 0.93, 0.96, 2.8)
            shift = [round(x - MOTHER_HOME[0], 2), round(y - MOTHER_HOME[1], 2)]
            hints.append(rd.boss_hint(room, synapses=syn, corner_nodes=cn, abs_shift=shift, node_id="hive_node", synapse_id="grand_synapse_b3",
                                      pulse_r=20.0,
                                      note="Mae-Ninho: os pontos dela no monsters_catalog sao ABSOLUTOS do hive_core (casa em 0, -72): aqui some "
                                           "`abs_shift` a cada um (= `synapses`/`corner_nodes`). Pulso do Coracao: creep_all no raio 20 = o salao"))
    z.data["boss_hint"] = hints
    z.data["creep_hint"] = {
        "plane_y_mm": 26.6, "nodes": nodes, "node_radius": NODE_CREEP_R,
        "rooms": [{"room": n, "pos": [round(halls[n]["pos"][0], 2), round(halls[n]["pos"][1], 2)], "r": round(halls[n]["r"], 2)}
                  for n in halls if ctx["themes"].get(n) == "no" or halls[n]["role"] in ("boss", "final", "event")],
        "boss_room": "boss4", "guardian_room": "final",
        "note": "nodes = [x, z, raio da biomassa] dos Nos da Colmeia que nascem com o bando do salao (spawner hive_node no mesmo ponto); "
                "os nos do evento (dungeon.event.nodes) sao da regra do evento. Piso do salao a 20-23,4 mm: plano da biomassa na faixa 25-28 mm"}
    th._finish(z, d)
    return info


DRESS = {"colmeia_profunda": colmeia_profunda}
