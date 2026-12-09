"""Acabamento das masmorras grandes do 60 (build_dg60.py; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3). Chamado
depois da rocha e antes do `z.finish`: `DRESS[<nome>](z, halls, edges, ctx)` devolve {"objects", "object_halls"} e grava
`z.data["boss_hint"]` (um por chefe, na ordem).

`arena_eterna` (rift_votive, pacote M1): o visual votivo do Ato V, o mesmo do `rift_dress.votive` (areia de cinza,
pilastras de pedra e bronze, grades, braseiros, estandartes) + a assinatura da Fenda (fendas de luz jade, o rasgo atrás do
portal de saída, o selo de jade). Cada salão ganha o tema do papel dele:

  * entrada: estrado do eco, lanterna de jade, o rasgo; salões de bando: celas / arsenal / altares / canil / forja;
  * Torneio (evento): arena com arquibancada, pousos dos duelistas na borda com a grade de cada um, braseiros;
  * chefes: Hargo (bandeiras, lâminas partidas), Lanista (aro do Desafio, 2 portões de grade), Matilheira (grades de
    canil, palha), Fundidora (8 pousos de bigorna, a fornalha no fundo), Campeão Eterno (4 pousos dos Braseiros da
    Aliança, a coroa de lâminas no fundo);
  * portas que fecham (atalhos e as duas do Torneio): dois batentes de pedra com capitel de bronze, vão de `width` m,
    colisor oculto de cada lado para dentro da rocha (quem fecha o vão é a sim, com os dados de `dungeon`).

Regras de chão (zonas.md "Cor do chão"): tinta só em tons do PRÓPRIO chão; nada vermelho/laranja saturado no chão; o
brilho quente fica em volume (brasa). Dentro de 0,85 do raio de um salão de chefe nada colide (rift_dress.CLEAR).
"""
import math

from mathutils import Vector

import act3_dress as a3
import act5_dress as a5
import rift_dress as rd
import throne_dress as th
from act3_dress import P, opposite, stains
from act4_dress import loc
from zone_lib import along

wtang = a3.tang
HEADSMAN_GATES = rd.HEADSMAN_GATES                                      # = MonstersCatalog.ACT5_HEADSMAN_GATES (relativos)
CHAMPION_BRAZIERS = rd.CHAMPION_BRAZIERS                                # = MonstersCatalog.ACT5_BRAZIERS (relativos)
FOUNDER_ANVILS = [(8.6, -7.17), (7.17, 8.6), (-8.6, 7.17), (-7.17, -8.6)]           # = MonstersCatalog.ACT5_ANVILS (relativos)
FOUNDER_ANVILS_ALT = [(11.95, 1.09), (-1.09, 11.95), (-11.95, -1.09), (1.09, -11.95)]      # = MonstersCatalog.ACT5_ANVILS_ALT
SEAMS = {"entry": 3, "trash": 3, "event": 5, "fork": 3, "boss": 5, "seal": 4, "antechamber": 4, "final": 7}


def door_gate(z, d, pos, t, width, floor_dark, hh=3.0, L=8.0):
    """Porta que a sim fecha (atalho, Torneio): dois batentes de pedra com capitel de bronze e a soleira em tom escuro do
    chão. O colisor oculto de cada lado segue `L` m para dentro da rocha: o vão de `width` m é a única passagem."""
    t = Vector(t)
    n = Vector((-t.y, t.x))
    rot = along(n.x, n.y)                                       # x local atravessa o corredor
    st = d.m("trono_pedra_%d" % int(th.STONE_D[0] * 100), th.STONE_D)
    cap = d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D)
    for s in (-1, 1):
        inner = Vector(pos) + n * s * (width * 0.5 + 0.6)
        d.box("porta", st, (inner.x, inner.y), (1.2, hh, 1.6), rot, 0.0)
        d.box("porta", cap, (inner.x, inner.y), (1.5, 0.26, 1.9), rot, hh)
        far = Vector(pos) + n * s * (width * 0.5 + L * 0.5)
        d.box("porta", st, (far.x, far.y), (L, hh * 0.8, 1.2), rot, 0.0)
        z.ob("wall", round(far.x, 2), round(far.y, 2), (L, hh, 1.8), rot, visible=False)
        d.reserve(inner.x, inner.y, 2.0)
    a, b = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
    d.strip("porta_soleira", floor_dark, [a, Vector(pos), b], 0.8, rd.Y_CRACK, 0.15)
    d.reserve(pos[0], pos[1], width * 0.5 + 0.5)


def _signature(z, d, h, T, halls, ctx, rock):
    """A assinatura da Fenda (como o rift_dress.common, com os papéis da masmorra grande): pousos dos objetos de missão
    (só nos salões de bando ANTES do selo), estrado do eco, lanterna, o rasgo, o selo de jade e as fendas."""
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
    rd.jade_lantern(d, lan, th.STONE_D)
    d.solid(lan[0], lan[1], 0.7, 0.7, 2.0)
    out = Vector(ctx["out"])
    back = Vector(ctx["exit"]) + out * 2.4
    rd.tear(d, (back.x, back.y), along(-out.y, out.x), rock)
    rd.seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], th.STONE_D, th.STONE, T[ctx["seal_hall"]][1])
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


def _banners(d, h, name, n, hh=4.4):
    for j, (p, a) in enumerate(h.rim(name, n, 1.02, 1.04, 0.5)):
        th.banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH, h=hh)


def _cells(z, d, h, name, room):
    for j, (p, a) in enumerate(h.rim(name, 9, 0.84, 0.86, 0.55)):
        if h.put(p, 2.0):
            th._cell(z, d, p, a, j)
    th._lights(d, h, name, room, 4, 0.6, 0.66)


def _arsenal(z, d, h, name, room):
    for j, (p, a) in enumerate(h.rim(name, 10, 0.8, 0.86, 0.5)):
        if not h.put(p, 1.2):
            continue
        if j % 3 == 0:
            d.weapon_rack(p, wtang(a), g="arsenal")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, wtang(a))
        elif j % 3 == 1:
            d.drill_post(p, wtang(a), g="arsenal", shield=a5.BRONZE_D)
            d.solid(p[0], p[1], 1.0, 1.0, 1.8)
        else:
            for i in range(4):
                d.cyl("arsenal", d.m("oferta_escudo_%d" % (i % 2), a5.BRONZE_D if i % 2 else a5.IRON), (p[0] + 0.12 * i, p[1] + 0.08 * i), 0.5, 0.44, 0.09, 0.1 * i, 7, 0.0, tilt=(3 * i, 2))
            d.solid(p[0], p[1], 1.4, 1.4, 1.0)
    th._lights(d, h, name, room, 3, 0.62, 0.68)


def _altars(z, d, h, name, room, objs):
    k = 0
    for q in objs:
        th.altar_ground(d, tuple(q), room["floor"], k0=k)
        k += 1
    _banners(d, h, name, 8)
    th.stands(z, d, h, name, room, rows=((0.88, 0.6),))
    th._lights(d, h, name, room, 4, 0.7, 0.74)


def _kennel(z, d, h, name, room):
    """Canil dos Rubros: grades baixas na parede (jaulas dos cães), palha e ossos roídos."""
    rnd = d.rnd
    straw = d.m("patch_palha_cela", (0.56, 0.5, 0.38))
    for j, (p, a) in enumerate(h.rim(name, 11, 0.9, 0.92, 0.5)):
        if not h.put(p, 1.4):
            continue
        th.grate(d, p, wtang(a), 3.0, 1.5, g="canil", lean=rnd.uniform(-6, 6))
        a5.solid_box(z, d, p[0], p[1], 3.0, 0.5, 1.5, wtang(a))
        q = P(room["pos"], room["r"] * 0.78, math.degrees(a) + rnd.uniform(-6, 6))
        d.blob("canil_palha", straw, q, rnd.uniform(0.9, 1.4), 0.0226, 0.25, 10)
        if j % 2:
            d.bones(q, 3, 0.7, skull=False)
    th._lights(d, h, name, room, 3, 0.62, 0.68)


def _forge(z, d, h, name, room):
    """Forja votiva: braseiros grandes em roda (fora do miolo, onde nasce o bando) e cavaletes na parede."""
    x, y = room["pos"]
    for k in range(5):
        p = P((x, y), room["r"] * 0.62, 72.0 * k + 18.0)
        if h.put(p, 0.9):
            th.brazier_post(d, p, 1.3, 1.5)
            d.solid(p[0], p[1], 1.3, 1.3, 2.0)
    for j, (p, a) in enumerate(h.rim(name, 8, 0.84, 0.88, 0.5)):
        if h.put(p, 1.2) and j % 2 == 0:
            d.weapon_rack(p, wtang(a), g="arsenal")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, wtang(a))
    _banners(d, h, name, 6)


def _arena_shell(z, d, h, T, name, room, rings, lights=8, banners=10):
    """O que toda arena tem: anéis em tons da areia, arquibancada na parede (sem colisor), braseiros e estandartes."""
    h.rings(name, T[name], rings, y=a3.RING_Y, w=0.28)
    th.stands(z, d, h, name, room, rows=((0.93, 0.6), (0.99, 1.2)), gap=0.42, solid=False)
    if lights:
        th._lights(d, h, name, room, lights, 0.9, 0.92)
    _banners(d, h, name, banners, 5.2)


def arena_eterna(z, halls, edges, ctx):
    d, h, T = rd.begin(z, halls, edges, 1607)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    for q in ctx["packs"]:                                      # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    for q in ctx["event"]["spots"]:
        d.reserve(q[0], q[1], 2.0)
    info = _signature(z, d, h, T, halls, ctx, rock)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        door_gate(z, d, pos, t, width, T[near][1])
    big = ("boss", "final", "event")
    for name, room in halls.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if room["role"] in big else 0.9)), "areia", 0.06, 0.8, 2.0)
        for (p, a) in th.wall_pts(h, name, int(room["r"] * 0.9)):
            th.pilaster(d, p, a, rnd.uniform(2.6, 3.2))

    def side(q, ang):
        k = rnd.random()
        if k < 0.3:
            d.torch(q, 2.3)
        elif k < 0.6:
            d.flag(q, a5.VOTIVE_RUST if rnd.random() < 0.6 else a5.VOTIVE_CLOTH, h=3.8, rot=math.degrees(-ang), tatter=True, w=1.0, drop=1.8, pole=a5.IRON_D)
        elif k < 0.85:
            a5.sword(d, "corredor", q, rnd.uniform(1.0, 1.4), 14.0, rnd.uniform(0, 360), rnd.uniform(0, 180), blade=a5.IRON, guard=a5.BRONZE_D)
        else:
            d.cyl("corredor", d.m("oferta_escudo_1", a5.BRONZE_D), q, 0.42, 0.36, 0.08, 0.02, 7, 0.0, tilt=(8, 5))
    h.corridor(side, every=3.2)
    # ---- entrada, bifurcação, selo, antessala ----
    for name, room in halls.items():
        role = room["role"]
        if role == "entry":
            th._lights(d, h, name, room, 4, 0.8, 0.86)
            _banners(d, h, name, 6)
        elif role == "fork":
            h.rings(name, T[name], (0.55,), y=a3.RING_Y, w=0.26)
            th._lights(d, h, name, room, 4, 0.86, 0.9)
            _banners(d, h, name, 8)
        elif role == "seal":
            h.rings(name, T[name], (0.6,), y=a3.RING_Y, w=0.26)
            th._lights(d, h, name, room, 3, 0.86, 0.9)
        elif role == "antechamber":
            th.stands(z, d, h, name, room, rows=((0.92, 0.6),), solid=False)
            th._lights(d, h, name, room, 5, 0.84, 0.88)
            _banners(d, h, name, 8, 5.0)
            back = math.degrees(opposite(h, name))
            for k in (-1, 1):
                th.broken_blade(d, "antessala", P(room["pos"], room["r"] * 1.03, back + 26.0 * k), 5.0, 8.0, back + 180.0, 1.0)
    # ---- salões de bando: um tema por salão ----
    for name, theme in ctx["themes"].items():
        room = halls[name]
        if theme == "celas":
            _cells(z, d, h, name, room)
        elif theme == "arsenal":
            _arsenal(z, d, h, name, room)
        elif theme == "altares":
            _altars(z, d, h, name, room, [q for q, n in zip(info["objects"], info["object_halls"]) if n == name])
        elif theme == "canil":
            _kennel(z, d, h, name, room)
        elif theme == "forja":
            _forge(z, d, h, name, room)
    # ---- o Torneio: arena fechada; pousos dos duelistas na borda, cada um na frente da sua grade; braseiros ----
    ev = ctx["event"]
    room = halls[ev["hall"]]
    x, y = room["pos"]
    _arena_shell(z, d, h, T, ev["hall"], room, (0.42, 0.74), lights=0, banners=12)
    d.arc("torneio", T[ev["hall"]][1], (x, y), 5.0, 0.0, math.tau, 0.3, rd.Y_PAD, 0.1, 1.2)
    rd.pads(d, T[ev["hall"]], [tuple(q) for q in ev["spots"]], 1.5, g="pouso_torneio")
    for q in ev["spots"]:
        ang = math.atan2(q[1] - y, q[0] - x)
        th.grate(d, P((x, y), room["r"] * 0.97, math.degrees(ang)), wtang(ang), 3.2, 2.6)
    for q in ev["braziers"]:
        th.brazier_post(d, tuple(q), 1.7, 1.3)
        d.solid(q[0], q[1], 1.2, 1.2, 2.2)
    # ---- chefes ----
    hints = []
    for (name, bid) in ctx["bosses"]:
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        back = math.degrees(opposite(h, name))
        if bid == "boss_hargo":                               # o Insepulto: bandeiras rasgadas altas e lâminas partidas no fundo
            _arena_shell(z, d, h, T, name, room, (0.5, 0.8), banners=0)
            for j, (p, a) in enumerate(h.rim(name, 12, 1.02, 1.04, 0.5)):
                th.banner(d, p, a, a5.VOTIVE_RUST, h=6.2, w=1.5, drop=3.2)
            for k in range(3):
                th.broken_blade(d, "hargo", P((x, y), r * 1.03, back - 18.0 + 18.0 * k), 4.6 + 1.4 * (k == 1), 9.0, back + 180.0, 1.1)
            th.altar_ground(d, P((x, y), r * 0.9, back), room["floor"])
            hints.append(rd.boss_hint(room, note="Hargo: sem pontos fixos (Bandeira Faminta = raio em volta dele; Laminas nascem em volta)"))
        elif bid == "boss_lanista":                           # aro do Desafio + os 2 portões dos Carrascos
            _arena_shell(z, d, h, T, name, room, (0.5, 0.8))
            d.arc("desafio", T[name][1], (x, y), 6.0, 0.0, math.tau, 0.3, rd.Y_PAD, 0.1, 1.2)
            gates = rd.rel(room, HEADSMAN_GATES)
            rd.pads(d, T[name], gates, 1.6)
            for q in gates:
                ang = math.atan2(q[1] - y, q[0] - x)
                th.grate(d, P((x, y), r * 0.97, math.degrees(ang)), wtang(ang), 3.4, 2.6)
            hints.append(rd.boss_hint(room, headsman_gates=gates, challenge_ring={"pos": [x, y], "r": 6.0}, tribute_arena=True,
                                      note="Lanista: Carrascos nos `headsman_gates` (ACT5_HEADSMAN_GATES, relativos)"))
        elif bid == "boss_houndmistress":                     # canil: grades na parede, palha, ossos
            _arena_shell(z, d, h, T, name, room, (0.55, 0.82), banners=6)
            straw = d.m("patch_palha_cela", (0.56, 0.5, 0.38))
            for j, (p, a) in enumerate(h.rim(name, 14, 0.965, 0.975, 0.5)):
                th.grate(d, p, wtang(a), 3.2, 1.7, g="canil", lean=rnd.uniform(-5, 5))
                q = P((x, y), r * 0.9, math.degrees(a))
                d.blob("canil_palha", straw, q, rnd.uniform(0.9, 1.3), 0.0226, 0.25, 10)
                if j % 3 == 0:
                    d.bones(q, 3, 0.7, skull=False)
            hints.append(rd.boss_hint(room, note="Matilheira: sem pontos fixos (Cacada = faixa ate quem esta longe; caes nascem em volta)"))
        elif bid == "boss_founder":                           # 8 pousos de bigorna (2 jogos de 4) e a fornalha no fundo
            _arena_shell(z, d, h, T, name, room, (0.42, 0.8), lights=6, banners=6)
            th.seams(d, (x, y), r, T[name][0])
            set_a, set_b = rd.rel(room, FOUNDER_ANVILS), rd.rel(room, FOUNDER_ANVILS_ALT)
            for j, q in enumerate(set_a + set_b):
                d.arc("bigorna", T[name][0], q, 2.8, 0.0, math.tau, 0.3, rd.Y_PAD + 0.0002, 0.1, 1.2)
                d.box("bigorna", T[name][0] if j < 4 else T[name][1], q, (1.5, 0.0004, 0.8), 45.0 * (j >= 4), rd.Y_PAD)
            kq = P((x, y), r * 1.06, back)
            rot = wtang(math.radians(back))
            d.box("fornalha_mor", d.m("fornalha_corpo", a5.BASALT_D), kq, (8.0, 4.0, 3.0), rot, 0.0)
            d.box("fornalha_mor", d.m("fornalha_capelo_1", a5.BRASS), kq, (8.6, 0.4, 3.4), rot, 4.0)
            d.box("fornalha_mor", d.m("glow_forja", a5.FORGE_GLOW), loc(kq, rot, 0.0, 1.56), (3.2, 1.8, 0.1), rot, 0.5)
            hints.append(rd.boss_hint(room, anvils=set_a, anvils_alt=set_b, anvil_r=3.0,
                                      note="Fundidora: Mare de Escoria alterna `anvils` / `anvils_alt` (ACT5_ANVILS / ACT5_ANVILS_ALT, relativos)"))
        else:                                                 # Campeão Eterno: os 4 Braseiros da Aliança e a coroa de lâminas
            _arena_shell(z, d, h, T, name, room, (0.32, 0.58, 0.82))
            braz = rd.rel(room, CHAMPION_BRAZIERS)
            rd.pads(d, T[name], braz, 3.5)
            for k in range(5):
                q = P((x, y), r * 1.02, back - 32.0 + 16.0 * k)
                th.broken_blade(d, "coroa", q, 5.0 + 1.6 * (2 - abs(k - 2)), 8.0, back + 180.0, 1.2)
            hints.append(rd.boss_hint(room, braziers=braz, brazier_r=3.5, brazier_id="alliance_brazier", tribute_arena=True,
                                      note="Campeao Eterno: Braseiros da Alianca em `braziers` (ACT5_BRAZIERS, relativos)"))
    z.data["boss_hint"] = hints
    th._finish(z, d)
    return info


DRESS = {"arena_eterna": arena_eterna}
