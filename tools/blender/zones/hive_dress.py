"""Peças do Ninho e acabamento das masmorras do Ato IV, "O Enxame Vivo" (GDD design/gdd/ato4-enxame-50-55.md §2.2, §4.1,
§4.3, §4.4, §7.1): Túneis da Ninhada (dg_brood), Câmaras de Digestão (dg_digest) e o Coração do Coro (hive_heart, raide).
Chamado pelo build_dungeons (tabela `DRESS`), depois da rocha e antes do `z.finish`; salões e ligações vêm de
places.DUNGEONS. As peças comuns (muro de quitina, talo de bolsa, veias, lago de ácido) também servem ao build_hive_core.

Paleta (D14): osso-esverdeado, âmbar e verde-musgo; nada de roxo. Regras de chão (§4.3/§4.4):
  * tinta de chão (anéis, pousos, veias, escamas) só em tons do PRÓPRIO chão; nenhum `glow_*` no chão, NUNCA vermelho;
  * veia no chão = tom escuro do chão, parada (quem acende em vermelho-laranja no aviso é o creep_view/BossSigView);
  * âmbar só em volume (bolsas nos talos e nos casulos), com brilho baixo e peça pequena;
  * ácido = lago fosco oliva (`agua_acida`, com water_tint) que colide; nunca verde neon. Poça pintada: `pool_glow: False`.
Dentro do raio livre da luta do chefe nada colide.

Pilha de planos nos salões (mm): praça 14 · chão do salão 20 · manchas 22,2-22,6 · veias 22,8 · anéis/pousos 23,0-23,4 ·
**faixa livre 25-28 para a BIOMASSA das masmorras** (o plano do creep_view a 6,6 mm dos campos ficaria debaixo do piso do
salão: nas masmorras ele precisa subir para ~26,6; nota para o WP-C/WP8) · borda do ácido 29,2 · ácido / poça fosca 30.

Cada função grava em data["boss_hint"] os pontos da mecânica do chefe e em data["creep_hint"] os salões com biomassa
(`creep: true` em places.DUNGEONS) e os nós deles.
"""
import math

from mathutils import Vector

import act3_dress as a3
import act4_fields as af
import zone_lib
from act2_dress import Halls, floor_tone_colors
from act3_dress import P, opposite, stains, tang
from act4_dress import loc
from dress import Dress
from zone_lib import along, angdiff

ACID = (0.43, 0.46, 0.29)           # oliva fosco
ACID_RIM = (0.33, 0.35, 0.24)
Y_VEIN = 0.0228
RING_Y = 0.0230
Y_ACID = 0.0300
EARTH_WOOD = (0.4, 0.31, 0.24)


# ----------------------------------------------------------------------------------------------------------------
# peças comuns
# ----------------------------------------------------------------------------------------------------------------
def sac_stalk(d, c, h=2.2, lean=0.0, glow=True, g="talo_bolsa", s=1.0):
    """A luz do Ninho: talo curvo de quitina com uma bolsa âmbar pequena na ponta (volume, brilho baixo)."""
    m = d.m("quitina_54", af.CHITIN_D)
    a = math.radians(lean)
    top = (c[0] + math.cos(a) * 0.5 * s, c[1] + math.sin(a) * 0.5 * s)
    d.tube(g, m, [(c[0], -0.1, c[1]), (c[0] - math.cos(a) * 0.15, h * 0.6, c[1] - math.sin(a) * 0.15), (top[0], h, top[1])], 0.13 * s, 0.06 * s, 5)
    d.cyl(g, m, c, 0.3 * s, 0.16 * s, 0.22, 0.0, 6)
    d.rock(g, d.m("glow_bolsa_ambar" if glow else "bolsa_ambar", af.SAC_GLOW if glow else af.SAC), top, 0.26 * s, h - 0.12, 0.95)


def chitin_wall(z, d, a, b, k=0, h=2.2, w=1.2, collide=True, g="muro_quitina"):
    """Um lance de muro baixo de quitina entre dois pontos (<= 3 m): corpo escuro, lombada clara e placas em crista."""
    a, b = Vector(a), Vector(b)
    t = b - a
    mid = (a + b) * 0.5
    rot = along(t.x, t.y)
    c = (mid.x, mid.y)
    hh = h * (0.86 + 0.14 * ((k * 5) % 3) / 2.0)
    d.box(g, d.m("quitina_54", af.CHITIN_D), c, (t.length + 0.25, hh, w), rot, 0.0)
    d.box(g, d.m("quitina_70", af.CHITIN), c, (t.length + 0.25, 0.16, w * 0.72), rot, hh)
    for u in ((-0.3, 0.3) if k % 2 else (0.0,)):               # crista: placas em dente, viradas ao longo do muro
        q = loc(c, rot, u * t.length, 0.0)
        d.cyl(g, d.m("quitina_70", af.CHITIN), q, 0.42, 0.0, 0.7 + 0.2 * (k % 3), hh + 0.1, 4, rot + 45.0, tilt=(0, 14.0 if u >= 0 else -14.0))
    if k % 4 == 1:                                            # casulo colado no pé (do lado +yb)
        af.cocoon(d, loc(c, rot, 0.2 * t.length, w * 0.5 + 0.4), 0.6, sac=k % 8 == 1)
    if collide:
        z.ob("wall", mid.x, mid.y, (t.length, hh, w + 0.2), rot, visible=False)


def chitin_ring(z, d, c, r, gaps, half=2.6, h=2.2, seg=2.8, w=1.2):
    """Anel de muro de quitina em volta de `c` com vãos (graus do jogo) de meia-largura `half` m."""
    n = max(10, int(math.tau * r / seg))
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        am = (a0 + a1) * 0.5
        if any(angdiff(am, math.radians(gdeg)) * r < half + seg * 0.5 for gdeg in gaps):
            continue
        chitin_wall(z, d, (c[0] + math.cos(a0) * r, c[1] + math.sin(a0) * r), (c[0] + math.cos(a1) * r, c[1] + math.sin(a1) * r), i, h, w)


def veins(d, c, r, m, n=7, y=Y_VEIN, r0=0.2, r1=0.9, w=0.34, start=0.0, g="veia"):
    """Veias no chão: riscos ondulados que saem do miolo para a borda, no tom ESCURO do próprio chão (paradas)."""
    rnd = d.rnd
    for k in range(n):
        a = start + math.tau * k / n + rnd.uniform(-0.2, 0.2)
        ph = rnd.uniform(0, 6.0)
        pts = []
        for i in range(8):
            f = r0 + (r1 - r0) * i / 7.0
            aa = a + 0.2 * math.sin(i * 1.3 + ph)
            pts.append(Vector((c[0] + math.cos(aa) * r * f, c[1] + math.sin(aa) * r * f)))
        d.strip(g, m, pts, w, y, 0.3, taper="point")


def acid(z, d, name, c, r, y=None, rim_y=None):
    """Lago de ácido: oliva fosco (`agua_acida` + water_tint: sem o azul padrão, sem brilho), colide como água.
    `y` None = lago de zona (Zone.lake, 25 mm); com `y` = poça de salão (acima do piso do salão)."""
    if "agua_acida" not in z.M:
        z.M["agua_acida"] = zone_lib.mat("agua_acida", ACID)
        z.water_tint("agua_acida")
    if y is None:
        z.lake(name, c, r, material="agua_acida")
        return
    d.blob("acido_borda", d.m("patch_acido_borda", ACID_RIM), c, r + 0.55, rim_y if rim_y is not None else y - 0.0008, 0.07, 28)
    zone_lib.disc(z.coll, z.P + "agua_" + name, c, r, y, z.M["agua_acida"], 28, 0.06, len(name))
    z.data["water"].append({"kind": "lake", "pos": [round(c[0], 2), round(c[1], 2)], "r": round(r, 2), "material": "agua_acida"})
    z.ob("water", c[0], c[1], (2 * (r - 0.5), 1.0, 2 * (r - 0.5)), visible=False)
    z.block(c, r + 1.0)
    d.reserve(c[0], c[1], r + 0.8)


def inward(c, p):
    """Rotação com o x local apontando de `p` para `c` (costela que curva para dentro do salão)."""
    return along(c[0] - p[0], c[1] - p[1])


def egg_clutch(d, c, n=5, s=1.0, g="ovos"):
    """Postura: ovos de quitina clara deitados numa cama de musgo (baixos: <= 0,9 m)."""
    rnd = d.rnd
    d.blob("ovos_cama", d.m("patch_ovos_cama", (0.36, 0.38, 0.27)), c, 1.3 * s, 0.0234, 0.2, 14)
    egg, egg_d = d.m("ovo", (0.82, 0.82, 0.68)), d.m("ovo_esc", (0.68, 0.7, 0.56))
    for k in range(n):
        a, rr = math.tau * k / n + rnd.uniform(-0.3, 0.3), rnd.uniform(0.2, 0.85) * s
        q = (c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr)
        d.rock(g, egg if k % 3 else egg_d, q, rnd.uniform(0.3, 0.44) * s, 0.0, 1.25, sx=0.8, rot=rnd.uniform(0, 180))
    d.rock(g, d.m("bolsa_ambar", af.SAC), (c[0] + 0.1, c[1] - 0.1), 0.16 * s, 0.5 * s, 0.9)


def _wall_cocoons(d, h, name, room, per_m=1.5, k0=1.0, k1=1.05):
    rnd = d.rnd
    for j, (p, a) in enumerate(h.rim(name, int(room["r"] * per_m), k0, k1, 0.4)):
        af.cocoon(d, p, rnd.uniform(0.9, 1.6), sac=j % 3 == 0, lean=rnd.uniform(-10, 10))


def _wall_ribs(d, h, name, room, per_m=1.3, hmax=3.0, color=af.CHITIN):
    rnd = d.rnd
    c = room["pos"]
    for j, (p, a) in enumerate(h.rim(name, int(room["r"] * per_m), 0.99, 1.04, 0.42)):
        af.rib(d, p, inward(c, p), rnd.uniform(2.0, hmax), rnd.uniform(1.4, 2.2), color=color if j % 2 else af.CHITIN_D, r0=0.22)


def _lights(d, h, name, room, n, k0=0.9, k1=0.94, hh=2.3):
    out = []
    for (p, a) in h.rim(name, n, k0, k1, 0.5):
        if not h.put(p, 0.5):
            continue
        sac_stalk(d, p, hh, math.degrees(a) + 180.0)
        d.solid(p[0], p[1], 0.5, 0.5, 2.0)
        out.append(p)
    return out


def _node(z, d, name, room, deg, frac=0.34, tones=None):
    """Nó da colmeia de um salão com biomassa: spawner + pouso (terra revolvida em tons do chão). Devolve [x, z, raio]."""
    q = P(room["pos"], room["r"] * frac, deg)
    q = (round(q[0], 1), round(q[1], 1))
    z.spawner(af.NODE_ID, q[0], q[1], 1.0, 1, 90.0)
    if tones:
        d.blob("pouso_no", tones[1], q, 2.6, 0.0231, 0.25, 18)
        d.blob("pouso_no", tones[0], q, 1.5, 0.0234, 0.2, 14)
    d.reserve(q[0], q[1], 2.6)
    return [q[0], q[1], round(room["r"] * (1.0 + frac) + 1.0, 1)]


def _creep_hint(z, rooms, nodes, **extra):
    hint = {"plane_y_mm": 26.6, "rooms": [{"room": n, "pos": [round(r["pos"][0], 2), round(r["pos"][1], 2)], "r": round(r["r"], 2)}
                                          for n, r in rooms.items() if r.get("creep")],
            "nodes": nodes,
            "note": "rooms = saloes com `creep: true` (GDD 2.2/7.1); nodes = [x, z, raio da biomassa] dos spawners hive_node. "
                    "O piso do salao fica a 20-23,4 mm: o plano da biomassa precisa subir para a faixa livre 25-28 mm"}
    hint.update(extra)
    z.data["creep_hint"] = hint


def _corridor_mouth(z, rooms, edges, a, b, out=2.2):
    """Ponto e tangente do corredor (a -> b) logo depois de sair do salão `a`."""
    i = next(k for k, e in enumerate(edges) if (e[0], e[1]) in ((a, b), (b, a)))
    poly = z.road_polys["corredor_%d" % i]
    c = Vector(rooms[a]["pos"])
    lim = rooms[a]["r"] + out
    best = min(range(1, len(poly) - 1), key=lambda j: abs((poly[j] - c).length - lim))
    t = (poly[best + 1] - poly[best - 1]).normalized()
    if (poly[best] + t - c).length < (poly[best] - c).length:
        t = -t
    return poly[best], t


# ----------------------------------------------------------------------------------------------------------------
# Túneis da Ninhada (dg_brood, 51-52): túnel de raiz -> viveiro de ovos (biomassa) -> câmara da Rainha-Ninhada; de lado,
# o porão do Celeiro Inchado. Terra escura, raízes, casulos nas paredes, poças foscas.
# ----------------------------------------------------------------------------------------------------------------
def brood(z, rooms, edges):
    a3._floors(z, rooms)
    d = Dress(z, 811)
    rnd = d.rnd
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.1) for name in rooms}
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * 0.8), "terra", 0.07, 0.8, 2.0)
        _wall_cocoons(d, h, name, room, 1.5 if name != "tunel" else 0.7)
        if name != "chegada":
            veins(d, room["pos"], room["r"], T[name][1], 6 if room["r"] < 14 else 9, start=rnd.uniform(0, 1.0))

    def side(q, ang):
        k = rnd.random()
        if k < 0.3:
            sac_stalk(d, q, rnd.uniform(1.8, 2.3), math.degrees(ang) + 90.0)
        elif k < 0.65:
            af.cocoon(d, q, rnd.uniform(0.7, 1.2), sac=rnd.random() < 0.4, lean=rnd.uniform(-12, 12))
        else:
            af.roots(d, q, 3, 2.4, 0.16, arch=0.3, r_in=0.2, start=math.degrees(ang) + 60.0)
    h.corridor(side, every=3.0)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        sac_stalk(d, (cx + s * 4.6, cy + 2.0), 2.6, 90.0, s=1.2)
        af.roots(d, (cx + s * 6.0, cy - 2.0), 4, 4.0, 0.3, arch=0.5, r_in=0.3, start=90.0 - s * 60.0)
    # ---- túnel de raiz: raízes grossas saindo da parede e afundando no chão (baixas), tocos de trave do celeiro ----
    room = rooms["tunel"]
    for j, (p, a) in enumerate(h.rim("tunel", 12, 0.92, 0.98, 0.5)):
        af.roots(d, p, 3, room["r"] * 0.34, 0.34, color=af.ROOT_D if j % 2 else af.ROOT, arch=0.6, r_in=0.2, start=math.degrees(a) + 180.0 - 40.0)
    _lights(d, h, "tunel", room, 5)
    # ---- viveiro de ovos (biomassa): posturas em volta do miolo, o nó e a poça fosca do centro (places: pool_glow False) ----
    room = rooms["viveiro"]
    for (p, a) in h.rim("viveiro", 9, 0.56, 0.8, 0.45):
        if h.put(p, 1.4):
            egg_clutch(d, p, rnd.randint(4, 6), rnd.uniform(0.9, 1.2))
            d.solid(p[0], p[1], 1.7, 1.7, 0.9)
    _lights(d, h, "viveiro", room, 6)
    nodes = [_node(z, d, "viveiro", room, math.degrees(opposite(h, "viveiro")) + 30.0, 0.36, T["viveiro"])]
    # ---- porão do Celeiro Inchado (lateral): o que caiu do celeiro de cima; traves, feno, sacas, a carroça ----
    room = rooms["porao"]
    wood = d.m("porao_trave", EARTH_WOOD)
    for j, (p, a) in enumerate(h.rim("porao", 9, 0.76, 0.86, 0.5)):
        if not h.put(p, 1.2):
            continue
        if j % 3 == 0:
            d.log("porao", wood, p, 0.16, 3.2, tang(a) + rnd.uniform(-25, 25), 0.16)
            d.log("porao", wood, (p[0] + 0.4, p[1] + 0.3), 0.14, 2.4, tang(a) + rnd.uniform(40, 80), 0.4)
            d.solid(p[0], p[1], 2.6, 1.2, 0.8, tang(a))
        elif j % 3 == 1:
            d.hay(p, 0.8, "porao")
            d.sack((p[0] + 0.9, p[1] + 0.2), 0.9, "porao", color=(0.62, 0.56, 0.42))
            d.solid(p[0], p[1], 1.8, 1.4, 1.0)
        else:
            d.crate(p, rnd.uniform(0.9, 1.1), rnd.uniform(0, 90), g="porao")
            af.cocoon(d, (p[0] + 0.8, p[1] - 0.5), 0.8, sac=True)
            d.solid(p[0], p[1], 1.4, 1.4, 1.0)
    _lights(d, h, "porao", room, 4)
    # ---- câmara da Rainha-Ninhada: miolo livre; o leito de casulos no fundo (na parede), anéis em tons do chão e os
    #      quatro pousos de canto onde os nós da F2 nascem ----
    room = rooms["camara"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["camara"]
    h.rings("camara", tones, (0.34, 0.62), y=RING_Y, w=0.26)
    back = opposite(h, "camara")
    bq = P((x, y), r * 0.99, math.degrees(back))
    m, md = d.m("quitina_70", af.CHITIN), d.m("quitina_54", af.CHITIN_D)
    d.cyl("leito", md, bq, 4.4, 3.2, 1.2, 0.0, 10, jitter=0.1)
    d.cyl("leito", d.m("leito_musgo", af.MOSS), bq, 3.2, 2.4, 0.4, 1.2, 9, jitter=0.1)
    for k in range(5):
        q = P(bq, 2.0, math.degrees(back) + 180.0 - 70.0 + 35.0 * k)
        af.cocoon(d, q, 1.5 + 0.2 * (k % 2), 1.0, g="leito", sac=k % 2 == 0)
    for s in (-1, 1):
        for k in range(3):
            q = P((x, y), r * 0.99, math.degrees(back) + s * (17.0 + 9.0 * k))
            af.rib(d, q, inward((x, y), q), 4.6 - 0.6 * k, 2.6 - 0.3 * k, r0=0.3)
    d.solid(bq[0], bq[1], 8.0, 5.0, 2.0, tang(back))
    corners = [P((x, y), r * 0.7, math.degrees(back) + k) for k in (45.0, 135.0, 225.0, 315.0)]
    for q in corners:
        d.blob("pouso", tones[1], q, 1.8, 0.0231, 0.2, 18)
        d.blob("pouso", tones[0], q, 1.1, 0.0234, 0.2, 14)
    for (p, a) in h.rim("camara", 8, 0.93, 0.96, 0.6):
        if abs(math.atan2(math.sin(a - back), math.cos(a - back))) > 0.6:
            sac_stalk(d, p, 2.6, math.degrees(a) + 180.0, s=1.15)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    a3._hint(z, room, "boss_brood_queen", clear_r=round(r * 0.8, 1), corner_nodes=corners,
             note="F2 (65%): o salao vira biomassa; 4 hive_node (lacaios do chefe, ward 0,5 com >= 1 vivo) nos pontos "
                  "`corner_nodes`. Ovo Pesado (soak, R-B): alvo random, nada fixo. Leito de casulos no fundo, fora de clear_r")
    z.data["boss_hint"].update({"name": "A Rainha-Ninhada", "level": 52, "node_id": af.NODE_ID, "creep_on_phase": 2})
    _creep_hint(z, rooms, nodes, boss_room="camara")
    return d.flush()


# ----------------------------------------------------------------------------------------------------------------
# Câmaras de Digestão (dg_digest, 53-54): em cadeia. Estômago (poças de ácido) -> duas câmaras de válvula (biomassa: o
# nó de cada uma segura a válvula da saída) -> a cisterna da Válvula-Mor (4 ilhas de válvula, maré de ácido).
# ----------------------------------------------------------------------------------------------------------------
def _valve(z, d, p, t, k=0, half=3.4):
    """Válvula: dois lábios de músculo-quitina e costelas em leque dos dois lados da passagem (o vão do meio fica livre).
    Só visual: a porta que fecha é regra da sim (valve_hint)."""
    rot = along(t.x, t.y)
    c = (p.x, p.y)
    lip = d.m("valvula_labio", (0.6, 0.58, 0.46))
    for s in (-1, 1):
        q = loc(c, rot, 0.0, s * (half + 0.5))
        d.cyl("valvula", lip, q, 1.3, 0.9, 1.5, 0.0, 8, jitter=0.1)
        d.cyl("valvula", d.m("quitina_54", af.CHITIN_D), q, 0.9, 0.5, 0.9, 1.5, 7, jitter=0.1)
        for j in (-1, 0, 1):
            e = loc(c, rot, j * 0.9, s * (half + 0.2))
            af.rib(d, e, rot + (90.0 if s > 0 else -90.0) + j * 14.0, 3.0 - 0.3 * abs(j), 1.9, r0=0.2)
    return {"id": "valve_%d" % (k + 1), "pos": [round(p.x, 2), round(p.y, 2)], "rot": round(rot, 1), "width": round(half * 2.0, 2),
            "size": [1.6, 3.0, 12.0]}       # caixa que sela a passagem (conferida por enchente: 12 m de largura fecha as duas)


def _far_angles(h, name, n, step=15.0, sep=70.0):
    """`n` rumos (graus) do salão o mais longe possível das bocas e separados entre si."""
    ms = h.mouths(name)
    cand = sorted(range(0, 360, int(step)), key=lambda g: -min(abs(math.atan2(math.sin(math.radians(g) - m), math.cos(math.radians(g) - m))) for m in ms))
    out = []
    for g in cand:
        if all(abs((g - o + 180.0) % 360.0 - 180.0) >= sep for o in out):
            out.append(float(g))
        if len(out) >= n:
            break
    return out


def digest(z, rooms, edges):
    a3._floors(z, rooms)
    d = Dress(z, 813)
    rnd = d.rnd
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.1) for name in rooms}
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * 0.8), "muco", 0.06, 0.8, 2.2)
        _wall_ribs(d, h, name, room, 1.2 if name != "cisterna" else 0.9)
        if name != "chegada":
            veins(d, room["pos"], room["r"], T[name][1], 7 if room["r"] < 14 else 10, start=rnd.uniform(0, 1.0))

    def side(q, ang):
        k = rnd.random()
        if k < 0.32:
            sac_stalk(d, q, rnd.uniform(1.8, 2.3), math.degrees(ang) + 90.0)
        elif k < 0.7:
            af.rib(d, q, math.degrees(-ang) + (90.0 if rnd.random() < 0.5 else -90.0), rnd.uniform(1.6, 2.4), 1.2, r0=0.16)
        else:
            d.bones(q, rnd.randint(3, 5), 0.9)
    h.corridor(side, every=3.0)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        sac_stalk(d, (cx + s * 4.6, cy + 2.0), 2.6, 90.0, s=1.2)
        af.rib(d, (cx + s * 5.6, cy - 2.5), 0.0 if s < 0 else 180.0, 3.0, 2.0)
    # ---- estômago: duas poças de ácido (colidem) longe das bocas, ossos do que foi digerido ----
    room = rooms["estomago"]
    pools = []
    for k, g in enumerate(_far_angles(h, "estomago", 2, sep=100.0)):
        q = P(room["pos"], room["r"] * 0.56, g)
        acid(z, d, "estomago_%d" % k, q, 2.9, Y_ACID)
        pools.append([round(q[0], 2), round(q[1], 2), 2.9])
    for (p, a) in h.rim("estomago", 7, 0.5, 0.8, 0.5):
        if h.put(p, 1.0):
            d.bones(p, rnd.randint(4, 7), 1.2)
    _lights(d, h, "estomago", room, 6)
    # ---- câmaras de válvula (biomassa): o nó, uma poça pequena e a válvula na saída ----
    nodes, valves = [], []
    chain = [("valvula_1", "valvula_2"), ("valvula_2", "cisterna")]
    for k, (name, nxt) in enumerate(chain):
        room = rooms[name]
        nodes.append(_node(z, d, name, room, math.degrees(opposite(h, name)), 0.3, T[name]))
        g = _far_angles(h, name, 1)[0] + 40.0
        q = P(room["pos"], room["r"] * 0.62, g)
        if h.put(q, 2.4):
            acid(z, d, "%s_poca" % name, q, 1.9, Y_ACID)
            pools.append([round(q[0], 2), round(q[1], 2), 1.9])
        _lights(d, h, name, room, 4)
        p, t = _corridor_mouth(z, rooms, edges, name, nxt)
        v = _valve(z, d, p, t, k)
        v.update({"node_room": name, "node": nodes[-1][:2], "to": nxt})
        valves.append(v)
    # ---- cisterna da Válvula-Mor: miolo livre. O poço do centro é pintado (o chefe é o buraco: places `pool`); oito
    #      pousos de ilha (dois jogos de 4: as ilhas mudam de lugar a cada maré) em tons claros do chão; quatro poças de
    #      ácido encostadas na parede, fora do raio livre ----
    room = rooms["cisterna"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["cisterna"]
    h.rings("cisterna", tones, (0.42, 0.8), y=RING_Y, w=0.26)
    back = math.degrees(opposite(h, "cisterna"))
    set_a = [P((x, y), r * 0.56, back + k) for k in (0.0, 90.0, 180.0, 270.0)]
    set_b = [P((x, y), r * 0.6, back + k) for k in (45.0, 135.0, 225.0, 315.0)]
    for j, q in enumerate(set_a + set_b):                    # aro fino claro (a ilha tem 3 m); o jogo A leva também o miolo
        d.arc("ilha", tones[0], q, 2.8, 0.0, math.tau, 0.3, 0.0234, 0.1, 1.2)
        if j < 4:
            d.blob("ilha", tones[0], q, 1.0, 0.0232, 0.08, 12)
    rim_pools = []
    ms = h.mouths("cisterna")
    for k in range(4):
        a = math.radians(back + 45.0 + 90.0 * k)
        if any(abs(math.atan2(math.sin(a - m), math.cos(a - m))) < 0.55 for m in ms):
            continue
        q = P((x, y), r * 0.9, math.degrees(a))
        acid(z, d, "cisterna_%d" % k, q, 2.0, Y_ACID)
        rim_pools.append([round(q[0], 2), round(q[1], 2), 2.0])
    lip = d.m("valvula_labio", (0.6, 0.58, 0.46))              # o anel de músculo em volta do poço (baixo, sem colisor: o chefe nasce aqui)
    for k in range(10):
        q = P((x, y), r * 0.17, 36.0 * k)
        d.rock("poco", lip, q, 0.75, 0.0, 0.5, sx=1.5, rot=-36.0 * k + 90.0)
    for (p, a) in h.rim("cisterna", 9, 0.94, 0.97, 0.6):
        if h.put(p, 0.5):
            sac_stalk(d, p, 2.6, math.degrees(a) + 180.0, s=1.15)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    a3._hint(z, room, "boss_grand_valve", clear_r=round(r * 0.8, 1), islands=set_a, islands_alt=set_b, island_r=3.0,
             note="Mare Acida (R-A invert): so 4 ilhas seguras por mare, alternando `islands` / `islands_alt` (pousos pintados em "
                  "tom claro do chao). O chefe e o poco do centro (pool pintado, sem colisor). Pocas de acido que colidem: `acid_pools`")
    z.data["boss_hint"].update({"name": "A Válvula-Mor", "level": 54, "pit_r": round(r * 0.14, 2), "acid_pools": rim_pools})
    z.data["valve_hint"] = {"valves": valves,
                            "note": "valvula = porta na saida do salao `node_room`, abre com a morte do no dele (regra da sim: nao existe "
                                    "ferramenta pronta; plano B = so o visual). pos/rot/size = caixa (x ao longo do corredor) que sela a passagem"}
    _creep_hint(z, rooms, nodes, acid_pools=pools + rim_pools)
    return d.flush()


# ----------------------------------------------------------------------------------------------------------------
# O Coração do Coro (hive_heart, raide 55): limiar e a arena redonda de 40 m. Piso de quitina fosca em escamas, rede de
# raízes (veias em tom do chão), 4 pousos dos pedestais-sinapse; a biomassa liga/desliga por metade (Maré Viva).
# ----------------------------------------------------------------------------------------------------------------
def plate(d, p, a, hh, k=0, lean=22.0, g="placa"):
    """Pétala de quitina na parede (o coração-flor): cone de 4 lados deitado para fora."""
    m = d.m("quitina_70", af.CHITIN) if k % 2 else d.m("quitina_62", (0.62, 0.66, 0.53))
    d.cyl(g, m, p, 1.5, 0.55, hh * 0.7, 0.0, 4, tang(a) + 45.0, (lean * 0.7, lean * 0.7))
    d.cyl(g, d.m("quitina_54", af.CHITIN_D), p, 1.15, 0.0, hh * 0.5, 0.0, 4, tang(a) + 45.0, (-lean * 0.4, -lean * 0.4))


def heart(z, rooms, edges, skip=None):
    """`skip(p)` (raid_m6.hive_w3): peça de parede/chegada que cairia numa boca nova vai para um lote à parte que não é
    fechado (os mesmos sorteios, o resto do salão sai igual)."""
    a3._floors(z, rooms)
    d = Dress(z, 817)
    rnd = d.rnd
    scrap = Dress(z, 0)
    scrap.rnd = rnd
    at = lambda p: scrap if skip and skip(p) else d
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.08) for name in rooms}
    for name, room in rooms.items():                        # escamas de quitina fosca: dois tons do próprio chão
        x, y = room["pos"]
        tones = T[name]
        for i in range(int(room["r"] * 1.5)):
            q = P((x, y), rnd.uniform(0.5, room["r"] * 0.86), rnd.uniform(0, 360))
            d.blob(name, tones[i % 2], q, rnd.uniform(1.0, 2.2), 0.0222 + (i % 2) * 0.0004, 0.1, rnd.randint(6, 7), sx=rnd.uniform(1.0, 1.4), rot=rnd.uniform(0, 180))
        for j, (p, a) in enumerate(h.rim(name, int(room["r"] * 1.8), 1.0, 1.04, 0.36)):
            plate(at(p), p, a, rnd.uniform(1.8, 2.6), j)
        for j, (p, a) in enumerate(h.rim(name, int(room["r"] * 1.2), 1.1, 1.16, 0.3)):
            plate(at(p), p, a, rnd.uniform(2.8, 3.8), j + 1, 30.0)

    def side(q, ang):
        if rnd.random() < 0.5:
            sac_stalk(d, q, rnd.uniform(1.8, 2.4), math.degrees(ang) + 90.0)
        else:
            af.cocoon(d, q, rnd.uniform(0.7, 1.1), sac=False, lean=rnd.uniform(-10, 10))
    h.corridor(side, every=2.8)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        sac_stalk(at((cx + s * 4.8, cy + 1.5)), (cx + s * 4.8, cy + 1.5), 2.8, 90.0, s=1.3)
    for (p, a) in h.rim("limiar", 5, 0.86, 0.92, 0.6):
        sac_stalk(d, p, 2.2, math.degrees(a) + 180.0)
        d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    room = rooms["coracao"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["coracao"]
    h.rings("coracao", tones, (0.3, 0.6, 0.9), y=RING_Y, w=0.3)
    veins(d, (x, y), r, tones[1], 12, y=Y_VEIN, r0=0.12, r1=0.94, w=0.5)                 # a rede de raízes do coração-flor
    for j in range(8):                                       # rosácea do centro (onde o coração-flor abre)
        d.blob("rosacea", tones[1], P((x, y), 2.4, 45.0 * j), 1.0, 0.0232, 0.05, 12, sx=1.9, rot=-45.0 * j)
    for k, (ax, ay) in enumerate(((1.0, 0.0), (0.0, 1.0))):  # costuras dos eixos N-S e L-O (as metades da Maré Viva), tom claro
        pts = [Vector((x + ax * r * f, y + ay * r * f)) for f in (-0.93, -0.5, -0.2)]
        d.strip("costura", tones[0], pts, 0.34, 0.0236 + 0.0002 * k, 0.15)
        pts = [Vector((x + ax * r * f, y + ay * r * f)) for f in (0.2, 0.5, 0.93)]
        d.strip("costura", tones[0], pts, 0.34, 0.0236 + 0.0002 * k, 0.15)
    back = opposite(h, "coracao")
    ped = [P((x, y), r * 0.6, math.degrees(back) + k) for k in (45.0, 135.0, 225.0, 315.0)]
    for q in ped:                                            # pousos dos 4 pedestais-sinapse (o lacaio é o pedestal)
        d.blob("pouso", tones[1], q, 2.0, 0.0240, 0.03, 20)
        d.blob("pouso", tones[0], q, 1.3, 0.0243, 0.03, 16)
    # no fundo, na parede (fora da luta): o arco de costelas grandes e as bolsas do Coro
    kq = P((x, y), r * 1.06, math.degrees(back))
    for s in (-1, 1):
        for k in range(4):
            q = P((x, y), r * 1.03, math.degrees(back) + s * (9.0 + 8.0 * k))
            af.rib(d, q, inward((x, y), q), 6.4 - 0.9 * k, 3.0 - 0.3 * k, r0=0.36)
    for k in range(5):
        d.rock("coro", d.m("glow_bolsa_ambar", af.SAC_GLOW), P(kq, 1.6, 72.0 * k), 0.42, 4.2 + 0.5 * (k % 2), 0.95)
    d.cyl("coro", d.m("quitina_54", af.CHITIN_D), kq, 3.0, 2.2, 1.6, 0.0, 9, jitter=0.1)
    d.cyl("coro", d.m("quitina_70", af.CHITIN), kq, 2.2, 1.7, 1.6, 1.6, 8, jitter=0.1)
    d.cyl("coro", d.m("casulo", af.COCOON), kq, 1.7, 0.5, 1.4, 3.2, 8, jitter=0.08)
    for (p, a) in h.rim("coracao", 10, 0.95, 0.98, 0.6):
        if abs(math.atan2(math.sin(a - back), math.cos(a - back))) > 0.5:
            sac_stalk(d, p, 2.8, math.degrees(a) + 180.0, s=1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    a3._hint(z, room, "boss_choir_heart", clear_r=round(r * 0.93, 1), pedestals=ped,
             auras=["elo", "casca", "fome", "eco"],
             note="F2 (70%): 4 pedestais-sinapse (lacaios parados, ward 0,6 com >= 1 vivo) em `pedestals`, uma aura por pedestal na "
                  "ordem de `auras`. Mare Viva: CreepSystem.set_region(center=pos, radius=arena_r, half N/S depois E/W); costuras "
                  "claras no chao marcam os dois eixos. F3: marca dupla soak/spread, nada fixo")
    z.data["boss_hint"].update({"name": "O Coração do Coro", "level": 55, "halves": ["N", "S", "E", "W"]})
    z.data["creep_hint"] = {"plane_y_mm": 26.6, "rooms": [{"room": "coracao", "pos": [round(x, 2), round(y, 2)], "r": round(r, 2)}], "nodes": [],
                            "toggle": True,
                            "note": "sem no: a biomassa da arena liga/desliga por metade (D10, set_region). Piso do salao a 20-24,3 mm: "
                                    "o plano da biomassa precisa da faixa livre 25-28 mm"}
    return d.flush()


DRESS = {"dg_brood": brood, "dg_digest": digest, "hive_heart": heart}
