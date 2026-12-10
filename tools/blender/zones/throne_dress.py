"""Peças da Cidadela do Trono e acabamento das masmorras do Ato V, "O Tributo" (GDD design/gdd/ato5-tributo-55-60.md §0
D15/AC5-18, §2.2, §3.3, §4.1, §4.3, §7.2): Arena dos Mil Juramentos (dg_arena), Fundição de Almas (dg_foundry) e O Trono
Rubro (throne_heart, raide). Chamado pelo build_dungeons (tabela `DRESS`), depois da rocha e antes do `z.finish`; salões e
ligações vêm de places.DUNGEONS. As peças comuns (muro baixo de pedra e bronze, grade, pilar de braseiro, estandarte)
também servem ao build_throne_citadel.

Paleta (D15): pedra cinza, bronze escurecido, latão fosco, ferro, ferrugem seca no pano. Regras de chão (§4.3, AC5-24):
  * tinta de chão (anéis, pousos, costuras, areia remexida) só em tons do PRÓPRIO chão; nenhum vermelho, nenhum aro vivo;
  * brilho só âmbar/laranja (matiz >= 22 graus) e em VOLUME (braseiro, boca de fornalha); a única luz plana é a escória
    (`glow_lava`, regra de zonas.md), em calhas finas e poças que colidem como água;
  * escória fria = tinta fosca (`pool_glow: False` em places.DUNGEONS; crosta `Dress.slab`);
  * o símbolo do deus (coroa de lâminas quebradas em volta de uma gota, `act5_dress.tribute_sigil`) só de pé, em parede.
Originalidade (AC5-18): nada de caveira sobre X, estrela de 8 pontas, coleira de latão; ossos não aparecem.
Dentro do raio livre da luta do chefe (`clear_r`) nada colide.

Pilha de planos nos salões (mm), a mesma do Ato IV: praça 14 · chão do salão 20 · manchas 22,2-22,6 · anéis 23,0 ·
fuligem do altar 23,1 · pousos 23,2-23,4 · costuras das metades 23,6/23,8 · **faixa livre 25-28 (BIOMASSA da F3 do Trono
Rubro: creep_hint.plane_y_mm 26,6)** · borda da escória 29,2 · escória / crosta 30.

Cada função grava em data["boss_hint"] os pontos da mecânica do chefe, em data["altar_hints"] o altar do salão marcado
(`altar: True` em places.DUNGEONS; spawner `tribute_altar` + 2 Lâminas de guarda) e em data["monster_hint"] os ids.
"""
import math

from mathutils import Vector

import act2_dress
import act3_dress as a3
import act5_dress as a5
import act5_fields as af
import zone_lib
from act2_dress import Halls, floor_tone_colors
from act3_dress import P, opposite, stains
from act4_dress import loc
from dress import Dress
from zone_lib import along, angdiff

wtang = a3.tang                      # rotação de peça na parede (ângulo em rad): a frente (+yb) olha para o centro
STONE, STONE_D, STONE_L = (0.56, 0.55, 0.54), (0.42, 0.41, 0.41), (0.68, 0.67, 0.65)
SAND = (0.5, 0.45, 0.38)             # areia escura da Arena
BRONZE_FLOOR = (0.5, 0.43, 0.33)     # piso de bronze do Trono Rubro (tons próprios)
RING_Y, Y_SOOT, Y_PAD, Y_SEAM, Y_SLAG = 0.0230, 0.0231, 0.0232, 0.0236, 0.0300
BOSS = {"dg_arena": "boss_lanista", "dg_foundry": "boss_founder", "throne_citadel": "boss_eternal_champion", "throne_heart": "boss_red_throne"}
BRAZIER_ID = "alliance_brazier"      # Braseiro da Aliança (modelo mob_alliance_brazier; id de trabalho do WP8)


# ----------------------------------------------------------------------------------------------------------------
# peças comuns
# ----------------------------------------------------------------------------------------------------------------
def low_wall(z, d, a, b, k=0, h=2.2, w=1.1, collide=True, g="muro_trono", stone=STONE_D, cap=a5.BRONZE_D):
    """Um lance de muro baixo (<= 3 m) entre dois pontos: corpo de pedra, lombada de bronze e ameias desencontradas."""
    a, b = Vector(a), Vector(b)
    t = b - a
    mid = (a + b) * 0.5
    rot = along(t.x, t.y)
    c = (mid.x, mid.y)
    hh = h * (0.9 + 0.1 * ((k * 5) % 3) / 2.0)
    d.box(g, d.m("trono_pedra_%d" % int(stone[0] * 100), stone), c, (t.length + 0.2, hh, w), rot, 0.0)
    d.box(g, d.m("trono_capa_%d" % int(cap[0] * 100), cap), c, (t.length + 0.3, 0.14, w + 0.16), rot, hh)
    for u in ((-0.28, 0.28) if k % 2 else (0.0,)):
        d.box(g, d.m("trono_pedra_clara", STONE), loc(c, rot, u * t.length, 0.0), (0.8, 0.42, w * 0.8), rot, hh + 0.14)
    if collide:
        z.ob("wall", mid.x, mid.y, (t.length, hh, w + 0.2), rot, visible=False)


def wall_ring(z, d, c, r, gaps, half=3.0, h=2.2, seg=3.0, w=1.1, **kw):
    """Anel de muro baixo em volta de `c` com vãos (graus do jogo) de meia-largura `half` m."""
    n = max(10, int(math.tau * r / seg))
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        am = (a0 + a1) * 0.5
        if any(angdiff(am, math.radians(gdeg)) * r < half + seg * 0.5 for gdeg in gaps):
            continue
        low_wall(z, d, (c[0] + math.cos(a0) * r, c[1] + math.sin(a0) * r), (c[0] + math.cos(a1) * r, c[1] + math.sin(a1) * r), i, h, w, **kw)


def grate(d, c, rot, w=3.0, h=2.4, g="grade", lean=0.0):
    """Grade de ferro: barras em pé entre duas travessas (o x local corre pela grade)."""
    iron = d.m("grade_ferro", a5.IRON_D)
    n = max(3, int(w / 0.45))
    for k in range(n + 1):
        d.cyl(g, iron, loc(c, rot, -w * 0.5 + w * k / n, 0.0), 0.05, 0.05, h, 0.0, 4, rot, tilt=(lean, 0))
    for yy in (0.22, h - 0.16):
        d.box(g, iron, c, (w + 0.1, 0.09, 0.09), rot, yy, tilt=(lean, 0))


def brazier_post(d, c, h=1.5, s=1.0, g="braseiro_trono"):
    """Luz das masmorras do Ato V: pilar curto de pedra com cinta de bronze e a bacia de brasa em cima (volume, âmbar)."""
    d.cyl(g, d.m("trono_pedra_%d" % int(STONE_D[0] * 100), STONE_D), c, 0.42 * s, 0.34 * s, h, 0.0, 6)
    d.cyl(g, d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), c, 0.4 * s, 0.4 * s, 0.14, h * 0.62, 6, cap=False)
    d.cyl(g, d.m("braseiro_bacia", a5.IRON_D), c, 0.36 * s, 0.6 * s, 0.34, h, 8)
    d.cyl(g, d.m("glow_brasa", a5.EMBER), c, 0.46 * s, 0.0, 0.8 * s, h + 0.26, 6)


def banner(d, p, a, col=a5.VOTIVE_RUST, h=4.4, w=1.2, drop=2.4):
    """Estandarte dobrado (Dress.cloth) num mastro encostado na parede, no ângulo `a` (rad) do salão: o pano cai virado
    para o centro."""
    d.flag(p, col, h=h, rot=wtang(a), tatter=True, w=w, drop=drop, pole=a5.IRON_D)


def pilaster(d, p, a, h=3.2, g="pilastra", cap=a5.BRONZE_D):
    """Pilastra de pedra na parede com capitel de bronze."""
    rot = wtang(a)
    d.box(g, d.m("trono_pedra_%d" % int(STONE_D[0] * 100), STONE_D), p, (1.2, h, 1.0), rot, 0.0)
    d.box(g, d.m("trono_pedra_clara", STONE), p, (1.5, 0.3, 1.2), rot, 0.0)
    d.box(g, d.m("trono_capa_%d" % int(cap[0] * 100), cap), p, (1.5, 0.26, 1.2), rot, h)


def broken_blade(d, g, p, h, lean=8.0, lean_dir=0.0, w=1.0, col=a5.BRONZE_D):
    """Lâmina quebrada gigante fincada (a coroa do deus em volume): tronco de 4 lados que afina e acaba num corte torto."""
    m = d.m("lamina_coroa_%d" % int(col[0] * 100), col)
    a = math.radians(lean_dir)
    tilt = (lean * math.cos(a), lean * math.sin(a))
    d.cyl(g, m, p, 0.62 * w, 0.4 * w, h * 0.7, 0.0, 4, lean_dir + 45.0, tilt)
    q = (p[0] + math.cos(a) * math.sin(math.radians(lean)) * h * 0.7, p[1] + math.sin(a) * math.sin(math.radians(lean)) * h * 0.7)
    d.cyl(g, d.m("lamina_coroa_fio", a5.BRASS), q, 0.4 * w, 0.12 * w, h * 0.3, h * 0.69, 4, lean_dir + 45.0, (tilt[0] + 9.0, tilt[1] - 6.0))


def wall_pts(h, name, n, off=1.6, gap=0.42):
    """[(ponto, ângulo)] NA PAREDE do salão (raio + `off` m: a rocha começa em r + 0,3 e é recortada), fora das bocas."""
    r = h.rooms[name]["r"]
    k = (r + off) / r
    return h.rim(name, n, k, k, gap)


def _lights(d, h, name, room, n, k0=0.9, k1=0.94, hh=1.5, skip=None):
    out = []
    for (p, a) in h.rim(name, n, k0, k1, 0.5):
        if skip is not None and abs(math.atan2(math.sin(a - skip[0]), math.cos(a - skip[0]))) < skip[1]:
            continue
        if not h.put(p, 0.6):
            continue
        brazier_post(d, p, hh)
        d.solid(p[0], p[1], 0.9, 0.9, 2.0)
        out.append(p)
    return out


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


def altar_ground(d, c, floor, y=Y_SOOT, k0=0):
    """Em volta do ponto do altar (o altar é o monstro): fuligem em tom do chão, cinco lâminas quebradas fincadas e os
    escudos deixados como oferta. Baixo, sem colisor."""
    dk = floor_tone_colors(floor, 0.13)[1]
    d.blob("altar", d.m("patch_fuligem_altar", tuple(k * 0.86 for k in dk)), c, 4.2, y, 0.22)
    for k in range(5):
        a = 72.0 * k + 23.0 * k0
        q = P(c, 3.0 + 0.3 * (k % 2), a)
        a5.sword(d, "altar", q, 1.0 + 0.2 * (k % 3), 16.0, a, a + 90.0, blade=a5.IRON, guard=a5.BRONZE_D)
    for k in range(3):
        q = P(c, 2.1, 120.0 * k + 40.0 * k0)
        d.cyl("altar", d.m("oferta_escudo_%d" % (1 if k else 0), a5.BRONZE_D if k else a5.IRON), q, 0.42, 0.36, 0.08, 0.02, 7, 0.0, tilt=(7, 5))


def hall_altar(z, d, h, name, room, guard, frac=0.5):
    """Altar do Tributo do salão marcado (GDD §7.2): no rumo mais longe das bocas, a `frac` do raio. Spawner próprio
    (respawn 120 s) + 2 Lâminas de guarda. Devolve a dica para data["altar_hints"]."""
    deg = math.degrees(opposite(h, name)) + 28.0
    q = P(room["pos"], room["r"] * frac, deg)
    q = (round(q[0], 1), round(q[1], 1))
    z.spawner(af.ALTAR_ID, q[0], q[1], 1.0, 1, af.ALTAR_RESPAWN_S)
    z.spawner(guard, q[0], q[1], 4.5, 2, 40.0)
    altar_ground(d, q, room["floor"])
    d.reserve(q[0], q[1], 3.2)
    return {"id": "altar_1", "room": name, "pos": [q[0], q[1]], "guards": 2, "guard_id": guard, "respawn": af.ALTAR_RESPAWN_S}


def slag_pool(z, d, name, c, r):
    """Poça de escória (colide como água): superfície plana `glow_lava` (regra de zonas.md) com borda de crosta fosca."""
    if "glow_lava" not in z.M:
        z.M["glow_lava"] = zone_lib.mat("glow_lava", a5.SLAG)
        z.water_tint("glow_lava")
    d.blob("escoria_borda", d.m("patch_escoria_borda", a5.SLAG_CRUST), c, r + 0.6, Y_SLAG - 0.0008, 0.08, 26)
    zone_lib.disc(z.coll, z.P + "agua_" + name, c, r, Y_SLAG, z.M["glow_lava"], 26, 0.06, len(name))
    z.data["water"].append({"kind": "lake", "pos": [round(c[0], 2), round(c[1], 2)], "r": round(r, 2), "material": "glow_lava"})
    z.ob("water", c[0], c[1], (2 * (r - 0.5), 1.0, 2 * (r - 0.5)), visible=False)
    z.block(c, r + 1.0)
    d.reserve(c[0], c[1], r + 0.8)
    return [round(c[0], 2), round(c[1], 2), r]


def seams(d, c, r, m, y=Y_SEAM, w=0.34, f0=0.2, f1=0.93):
    """Costuras dos eixos N-S e L-O (as metades das marés): tom claro do próprio chão, abertas no miolo."""
    x, y0 = c
    for k, (ax, ay) in enumerate(((1.0, 0.0), (0.0, 1.0))):
        for s in (-1, 1):
            pts = [Vector((x + ax * r * f * s, y0 + ay * r * f * s)) for f in (f0, (f0 + f1) * 0.5, f1)]
            d.strip("costura", m, pts, w, y + 0.0002 * k, 0.15)


def stands(z, d, h, name, room, rows=((0.8, 0.5), (0.9, 1.0)), skip=None, gap=0.5, L=3.0, col=STONE_D, solid=True):
    """Arquibancada: degraus em arco encostados na parede (fração do raio, altura), fora das bocas. `skip` = (rumo, meia
    abertura) em rad sem degrau (a tribuna)."""
    x, y = room["pos"]
    r = room["r"]
    ms = h.mouths(name)
    m, mt = d.m("degrau_%d" % int(col[0] * 100), col), d.m("degrau_topo", STONE)
    for k, (f, hh) in enumerate(rows):
        n = max(6, int(math.tau * r * f / (L + 0.25)))
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            if any(abs(math.atan2(math.sin(a - mo), math.cos(a - mo))) < gap for mo in ms):
                continue
            if skip is not None and abs(math.atan2(math.sin(a - skip[0]), math.cos(a - skip[0]))) < skip[1]:
                continue
            q = (x + math.cos(a) * r * f, y + math.sin(a) * r * f)
            d.box("arquibancada", m, q, (L, hh, 1.3), wtang(a), 0.0)
            d.box("arquibancada", mt, q, (L, 0.08, 1.1), wtang(a), hh)
            if solid:
                a5.solid_box(z, d, q[0], q[1], L, 1.3, hh + 0.6, wtang(a))


def _finish(z, d):
    """AC5-24 antes de fechar o lote: nenhum material de chão ou `glow_*` no vermelho saturado."""
    bad = a5.red_conflicts((d,), z.M)
    for name, col in bad:
        print("RED_CONFLICT %s: %s %s (AC5-24: vermelho saturado no chão/brilho)" % (z.zone, name, col))
    print("RED_CHECK %s: %d materiais do lote + %d da zona, conflitos: %d" % (z.zone, len(d.colors), len(z.M), len(bad)))
    return d.flush()


def _monster_hint(z, did, **mobs):
    z.data["monster_hint"] = dict(mobs, altar=af.ALTAR_ID, boss=BOSS[did],
                                  note="ids do WP3 (MonstersCatalog); o id do chefe e de trabalho (WP8). Masmorra nao troca de grau por estagio")
    z.data["tribute"] = True


# ----------------------------------------------------------------------------------------------------------------
# Arena dos Mil Juramentos (dg_arena, 56-57): celas -> arquibancada (salão marcado: altar) -> a arena do Lanista; de lado,
# o arsenal dos gladiadores. Areia escura, grades de ferro, estandartes dobrados.
# ----------------------------------------------------------------------------------------------------------------
def _cell(z, d, p, a, k=0):
    """Cela na parede: dois pilares, a grade da frente meio aberta, palha e a corrente partida largada no chão."""
    rot = wtang(a)
    st = d.m("trono_pedra_%d" % int(STONE_D[0] * 100), STONE_D)
    for s in (-1, 1):
        d.box("cela", st, loc(p, rot, s * 1.9, 0.0), (0.6, 2.6, 2.2), rot, 0.0)
    d.box("cela", d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), p, (4.6, 0.22, 2.4), rot, 2.6)
    if k % 3 == 0:                                            # porta aberta, girada para fora
        grate(d, loc(p, rot, -0.9, 1.1), rot, 1.6, 2.3)
        grate(d, loc(p, rot, 1.2, 1.9), rot + 70.0, 1.6, 2.3)
    else:
        grate(d, loc(p, rot, 0.0, 1.1), rot, 3.2, 2.3)
    d.blob("cela_palha", d.m("patch_palha_cela", (0.56, 0.5, 0.38)), loc(p, rot, 0.2, 0.0), 1.2, 0.0226, 0.25, 10)
    e = loc(p, rot, 0.6, 2.2)
    d.tube("cela", d.m("grade_ferro", a5.IRON_D), [(e[0], 0.06, e[1]), (e[0] + 0.5, 0.1, e[1] + 0.3), (e[0] + 0.9, 0.06, e[1] - 0.1), (e[0] + 1.4, 0.07, e[1] + 0.25)], 0.05, 0.05, 4)
    a5.solid_box(z, d, p[0], p[1], 4.6, 2.6, 2.6, rot)


def arena(z, rooms, edges):
    a3._floors(z, rooms)
    d = Dress(z, 911)
    rnd = d.rnd
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.1) for name in rooms}
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if "boss" in room else 0.9)), "areia", 0.05 if "boss" in room else 0.07, 0.8, 2.0)
        for j, (p, a) in enumerate(wall_pts(h, name, int(room["r"] * 0.9))):      # pilastras na parede
            pilaster(d, p, a, rnd.uniform(2.6, 3.2))

    def side(q, ang):
        k = rnd.random()
        if k < 0.3:
            d.torch(q, 2.3)
        elif k < 0.55:
            d.flag(q, a5.VOTIVE_RUST if rnd.random() < 0.6 else a5.VOTIVE_CLOTH, h=3.8, rot=math.degrees(-ang), tatter=True, w=1.0, drop=1.8, pole=a5.IRON_D)
        elif k < 0.8:
            a5.sword(d, "corredor", q, rnd.uniform(1.0, 1.4), 14.0, rnd.uniform(0, 360), rnd.uniform(0, 180), blade=a5.IRON, guard=a5.BRONZE_D)
        else:
            d.cyl("corredor", d.m("oferta_escudo_1", a5.BRONZE_D), q, 0.42, 0.36, 0.08, 0.02, 7, 0.0, tilt=(8, 5))
    h.corridor(side, every=3.0)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        brazier_post(d, (cx + s * 4.6, cy + 2.0), 1.6, 1.1)
        d.flag((cx + s * 5.6, cy - 2.6), a5.VOTIVE_RUST, h=4.6, rot=90.0, tatter=True, w=1.1, drop=2.0, pole=a5.IRON_D)
    # ---- celas: jaulas em volta, na parede ----
    room = rooms["celas"]
    for j, (p, a) in enumerate(h.rim("celas", 9, 0.86, 0.86, 0.6)):
        if h.put(p, 2.0):
            _cell(z, d, p, a, j)
    _lights(d, h, "celas", room, 5, 0.6, 0.66)
    # ---- arsenal (lateral): cavaletes de armas, bonecos de treino, escudos empilhados ----
    room = rooms["arsenal"]
    for j, (p, a) in enumerate(h.rim("arsenal", 9, 0.76, 0.84, 0.5)):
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
            d.crate((p[0] + 1.0, p[1] - 0.4), 0.9, rnd.uniform(0, 90), g="arsenal")
            d.solid(p[0], p[1], 1.8, 1.4, 1.0)
    _lights(d, h, "arsenal", room, 3, 0.9, 0.94)
    # ---- arquibancada (salão marcado): degraus em arco, estandartes e o Altar do Tributo ----
    room = rooms["arquibancada"]
    stands(z, d, h, "arquibancada", room)
    for j, (p, a) in enumerate(h.rim("arquibancada", 7, 0.97, 0.99, 0.5)):
        banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH)
    altar = hall_altar(z, d, h, "arquibancada", room, "votive_blade_g1", 0.36)
    _lights(d, h, "arquibancada", room, 4, 0.66, 0.7)
    # ---- a arena do Lanista: miolo livre. Anéis e o aro do Desafio em tons da areia; arquibancada na parede; a tribuna
    #      do Lanista no fundo (toldo de pano, o símbolo de pé); dois portões de grade nos lados (por onde os Carrascos
    #      da F3 entram) ----
    room = rooms["arena"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["arena"]
    h.rings("arena", tones, (0.5, 0.8), y=RING_Y, w=0.28)
    d.arc("desafio", tones[1], (x, y), 6.0, 0.0, math.tau, 0.3, Y_PAD, 0.1, 1.2)          # onde o Desafio costuma fechar (6 m)
    for j in range(8):                                       # areia remexida no miolo (tom claro: pisada)
        q = P((x, y), rnd.uniform(0.5, 4.6), rnd.uniform(0, 360))
        d.blob("desafio", tones[0], q, rnd.uniform(0.5, 0.9), 0.0227, 0.3, 9)
    back = opposite(h, "arena")
    bdeg = math.degrees(back)
    stands(z, d, h, "arena", room, rows=((0.93, 0.6), (1.0, 1.2)), skip=(back, 0.42), gap=0.42)
    tq = P((x, y), r * 0.99, bdeg)                            # a tribuna
    rot = wtang(back)
    d.box("tribuna", d.m("trono_pedra_%d" % int(STONE_D[0] * 100), STONE_D), tq, (8.0, 1.8, 3.6), rot, 0.0)
    d.box("tribuna", d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), tq, (8.3, 0.2, 3.9), rot, 1.8)
    for s in (-1, 1):
        d.cyl("tribuna", d.m("grade_ferro", a5.IRON_D), loc(tq, rot, s * 3.6, 1.5), 0.1, 0.08, 3.0, 1.8, 5)
        brazier_post(d, loc(tq, rot, s * 5.2, 1.0), 1.7, 1.2)
    d.box("tribuna", d.m("pano_tribuna", a5.VOTIVE_RUST), loc(tq, rot, 0.0, 0.6), (8.0, 0.1, 3.4), rot, 4.7, tilt=(8, 0))
    d.cloth("tribuna", d.m("pano_tribuna", a5.VOTIVE_RUST), loc(tq, rot, 0.0, 1.9), 3.0, 1.6, rot, 0.2, 0.0, "teeth", d.m("pano_tribuna_barra", a5.VOTIVE_CLOTH))
    d.box("tribuna", d.m("trono_capa_%d" % int(a5.BRASS[0] * 100), a5.BRASS), loc(tq, rot, 0.0, -0.4), (1.5, 1.6, 1.1), rot, 2.0)      # a cadeira do Lanista
    a5.tribute_sigil(d, "tribuna", loc(tq, rot, 0.0, -1.5), 1.3, 6.4, rot, a5.BRASS)
    a5.solid_box(z, d, tq[0], tq[1], 8.4, 4.0, 3.0, rot)
    gates = []
    for s in (-1, 1):
        ga = back + s * math.pi * 0.5
        gp = P((x, y), r * 0.985, math.degrees(ga))
        if any(abs(math.atan2(math.sin(ga - mo), math.cos(ga - mo))) < 0.5 for mo in h.mouths("arena")):
            continue
        grate(d, gp, wtang(ga), 3.6, 2.8)
        for e in (-1, 1):
            d.box("portao_fera", d.m("trono_pedra_clara", STONE), loc(gp, wtang(ga), e * 2.2, 0.0), (0.8, 3.2, 1.2), wtang(ga), 0.0)
        gates.append(P((x, y), r * 0.8, math.degrees(ga)))
    for j, (p, a) in enumerate(h.rim("arena", 8, 1.03, 1.05, 0.4)):
        if abs(math.atan2(math.sin(a - back), math.cos(a - back))) > 0.5:
            banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH, h=5.2, w=1.3, drop=2.6)
    a3._hint(z, room, BOSS["dg_arena"], clear_r=round(r * 0.86, 1), headsman_gates=gates,
             note="Desafio (anel de 6 m, roxo = controle, desenhado pelo jogo): o aro em tom da areia no centro (`challenge_ring`) e so "
                  "referencia; o anel fecha em volta do chefe e do desafiado onde estiverem. F3: 2 Carrascos nos pontos `headsman_gates` "
                  "(portoes de grade dos lados). Tribuna do Lanista e arquibancada na parede, fora de clear_r")
    z.data["boss_hint"].update({"name": "O Lanista", "level": 57, "challenge_ring": {"pos": [round(x, 2), round(y, 2)], "r": 6.0},
                                "tribune": [round(tq[0], 2), round(tq[1], 2)], "tribute_arena": True})
    z.data["altar_hints"] = [altar]
    _monster_hint(z, "dg_arena", blade="votive_blade_g1", brute="rubro_brute_g1", headsman="votive_headsman_g1")
    return _finish(z, d)


# ----------------------------------------------------------------------------------------------------------------
# Fundição de Almas (dg_foundry, 58-59): em cadeia. Fornalhas -> moldes (salão marcado: altar) -> o cadinho da Fundidora
# (4 bigornas seguras por maré, dois jogos; poças de escória na parede). Basalto, latão, escória fosca; luz = `glow_lava`.
# ----------------------------------------------------------------------------------------------------------------
def _furnace(z, d, p, a, k=0):
    """Fornalha na parede: bloco de basalto com capelo de latão, boca acesa virada para o salão e a calha de escória
    (fita plana `glow_lava` sobre a mancha de calor) até a pia de crosta."""
    rot = wtang(a)
    d.box("fornalha", d.m("fornalha_corpo", a5.BASALT_D), p, (3.4, 2.6, 2.6), rot, 0.0)
    d.box("fornalha", d.m("fornalha_capelo_%d" % (k % 2), a5.BRASS if k % 2 else a5.BRONZE), p, (3.8, 0.3, 3.0), rot, 2.6)
    d.cyl("fornalha", d.m("fornalha_capelo_esc", a5.BRONZE_D), loc(p, rot, 0.0, -0.4), 1.0, 0.6, 1.5, 2.9, 6)
    d.box("fornalha", d.m("dungeon_boca", (0.05, 0.04, 0.035)), loc(p, rot, 0.0, 1.2), (1.9, 1.5, 0.3), rot, 0.3)
    d.box("fornalha", d.m("glow_forja", a5.FORGE_GLOW), loc(p, rot, 0.0, 1.32), (1.5, 1.1, 0.1), rot, 0.45)
    g0, g1 = loc(p, rot, 0.0, 1.5), loc(p, rot, 0.6 if k % 2 else -0.6, 4.4)
    pts = [Vector(g0), (Vector(g0) + Vector(g1)) * 0.5, Vector(g1)]
    d.strip("escoria", d.m("patch_escoria_calor", a5.SLAG_CRUST), pts, 1.5, 0.0226, 0.2)
    d.strip("escoria", d.m("glow_lava", a5.SLAG), pts, 0.42, 0.0234, 0.2)
    d.slab("escoria3d", d.m("escoria_crosta", a5.SLAG_CRUST), d.m("escoria_crosta_topo", (0.34, 0.3, 0.3)), g1, 1.3, 0.12)
    d.blob("escoria", d.m("glow_lava", a5.SLAG), g1, 0.6, 0.13, 0.2, 9)
    a5.solid_box(z, d, p[0], p[1], 3.6, 2.8, 2.8, rot)


def _mould(d, p, rot, k=0):
    """Molde de areia aberto (duas metades) com a peça de bronze dentro: lâmina, escudo ou braço de armadura."""
    sand = d.m("molde_areia", (0.5, 0.46, 0.4))
    d.box("molde", sand, p, (2.3, 0.34, 1.2), rot, 0.0)
    d.box("molde", d.m("molde_areia_esc", (0.4, 0.37, 0.33)), loc(p, rot, 0.0, 1.5), (2.3, 0.34, 1.2), rot, 0.0, tilt=(-14, 0))
    br = d.m("molde_bronze", a5.BRONZE)
    if k % 3 == 0:
        d.box("molde", br, p, (1.8, 0.08, 0.2), rot, 0.34)
        d.box("molde", br, loc(p, rot, -0.5, 0.0), (0.1, 0.08, 0.6), rot, 0.34)
    elif k % 3 == 1:
        d.cyl("molde", br, p, 0.46, 0.4, 0.08, 0.34, 8)
    else:
        d.box("molde", br, p, (1.2, 0.12, 0.36), rot, 0.34)
        d.box("molde", br, loc(p, rot, 0.75, 0.0), (0.4, 0.14, 0.5), rot, 0.34)


def foundry(z, rooms, edges):
    a3._floors(z, rooms)
    d = Dress(z, 913)
    rnd = d.rnd
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.1) for name in rooms}
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if "boss" in room else 0.9)), "fuligem", 0.05 if "boss" in room else 0.07, 0.8, 2.0)
        for (p, a) in wall_pts(h, name, int(room["r"] * 1.5), 1.3):       # órgãos de basalto NA parede (fora do chão do salão)
            act2_dress.basalt_columns(d, p, rnd.randint(3, 6), rnd.uniform(0.9, 1.5), (1.0, 3.2), a5.BASALT_D)

    def side(q, ang):
        k = rnd.random()
        if k < 0.3:
            brazier_post(d, q, rnd.uniform(1.2, 1.5), 0.85)
        elif k < 0.55:                                        # lingotes empilhados
            for i in range(4):
                d.box("corredor", d.m("lingote_%d" % (i % 2), a5.BRONZE if i % 2 else a5.BRONZE_D), (q[0] + 0.1 * (i % 2), q[1]), (0.9, 0.2, 0.34), math.degrees(-ang) + 90.0 * (i % 2), 0.2 * i)
        elif k < 0.8:
            d.slab("corredor", d.m("escoria_crosta", a5.SLAG_CRUST), d.m("escoria_crosta_topo", (0.34, 0.3, 0.3)), q, rnd.uniform(0.7, 1.1), 0.12)
        else:
            _mould(d, q, math.degrees(-ang), rnd.randint(0, 2))
    h.corridor(side, every=3.0)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        brazier_post(d, (cx + s * 4.6, cy + 2.0), 1.6, 1.1)
        d.flag((cx + s * 5.6, cy - 2.6), a5.VOTIVE_RUST, h=4.6, rot=90.0, tatter=True, w=1.1, drop=2.0, pole=a5.IRON_D)
    # ---- fornalhas: as bocas acesas em volta, calhas de escória descendo para as pias; o poço fosco no centro vem de
    #      places (`pool`, pool_glow False) ----
    room = rooms["fornalhas"]
    n_f = 0
    for j, (p, a) in enumerate(h.rim("fornalhas", 8, 0.88, 0.88, 0.62)):
        if h.put(p, 2.2):
            _furnace(z, d, p, a, j)
            n_f += 1
    _lights(d, h, "fornalhas", room, 4, 0.5, 0.56, 1.3)
    # ---- moldes (salão marcado): fileiras de moldes de areia, o guindaste da concha e o Altar do Tributo ----
    room = rooms["moldes"]
    x, y = room["pos"]
    r = room["r"]
    altar = hall_altar(z, d, h, "moldes", room, "votive_blade_g2", 0.42)
    k = 0
    for j, (p, a) in enumerate(h.rim("moldes", 10, 0.6, 0.82, 0.5)):
        if not h.put(p, 1.8) or math.hypot(p[0] - altar["pos"][0], p[1] - altar["pos"][1]) < 6.0:
            continue
        _mould(d, p, wtang(a) + 90.0, k)
        a5.solid_box(z, d, p[0], p[1], 2.4, 2.6, 0.8, wtang(a) + 90.0)
        k += 1
    for j, (p, a) in enumerate(h.rim("moldes", 4, 0.9, 0.93, 0.6)):       # conchas de vazar em cavaletes de ferro
        if not h.put(p, 1.4):
            continue
        rot = wtang(a)
        for s in (-1, 1):
            d.cyl("concha", d.m("grade_ferro", a5.IRON_D), loc(p, rot, s * 1.1, 0.0), 0.1, 0.08, 2.4, 0.0, 5)
        d.box("concha", d.m("grade_ferro", a5.IRON_D), p, (2.5, 0.12, 0.12), rot, 2.4)
        d.cyl("concha", d.m("fornalha_capelo_esc", a5.BRONZE_D), p, 0.42, 0.66, 0.7, 1.2, 8, cap=False)
        d.cyl("concha", d.m("glow_forja", a5.FORGE_GLOW), p, 0.56, 0.56, 0.04, 1.78, 8)
        d.solid(p[0], p[1], 2.4, 1.2, 2.4)
    _lights(d, h, "moldes", room, 3, 0.94, 0.97)
    # ---- o cadinho da Fundidora: miolo livre. Oito pousos de bigorna (dois jogos de 4: mudam de lugar a cada maré) em
    #      tons claros do chão; costuras das metades; quatro poças de escória na parede; a calha em arco no fundo ----
    room = rooms["cadinho"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["cadinho"]
    h.rings("cadinho", tones, (0.42, 0.8), y=RING_Y, w=0.26)
    seams(d, (x, y), r, tones[0])
    back = math.degrees(opposite(h, "cadinho"))
    set_a = [P((x, y), r * 0.56, back + k) for k in (0.0, 90.0, 180.0, 270.0)]
    set_b = [P((x, y), r * 0.6, back + k) for k in (45.0, 135.0, 225.0, 315.0)]
    for j, q in enumerate(set_a + set_b):                    # pouso da bigorna: aro claro de 3 m + miolo quadrado
        d.arc("bigorna", tones[0], q, 2.8, 0.0, math.tau, 0.3, Y_PAD + 0.0002, 0.1, 1.2)
        d.box("bigorna", tones[0] if j < 4 else tones[1], q, (1.5, 0.0004, 0.8), back + 45.0 * (j >= 4), Y_PAD)
    pools = []
    ms = h.mouths("cadinho")
    for k in range(4):
        a = math.radians(back + 45.0 + 90.0 * k)
        if any(abs(math.atan2(math.sin(a - mo), math.cos(a - mo))) < 0.55 for mo in ms):
            continue
        pools.append(slag_pool(z, d, "cadinho_%d" % k, P((x, y), r * 0.9, math.degrees(a)), 2.0))
    ba = math.radians(back)
    d.arc("escoria", d.m("patch_escoria_calor", a5.SLAG_CRUST), (x, y), r * 0.955, ba - 0.5, ba + 0.5, 1.5, 0.0226, 0.15)
    d.arc("escoria", d.m("glow_lava", a5.SLAG), (x, y), r * 0.955, ba - 0.46, ba + 0.46, 0.5, 0.0234, 0.15)
    kq = P((x, y), r * 1.03, back)                            # a grande fornalha do fundo (na parede, fora da luta)
    rot = wtang(ba)
    d.box("fornalha_mor", d.m("fornalha_corpo", a5.BASALT_D), kq, (9.0, 4.2, 3.0), rot, 0.0)
    d.box("fornalha_mor", d.m("fornalha_capelo_1", a5.BRASS), kq, (9.6, 0.4, 3.4), rot, 4.2)
    d.box("fornalha_mor", d.m("glow_forja", a5.FORGE_GLOW), loc(kq, rot, 0.0, 1.56), (3.6, 2.0, 0.1), rot, 0.5)
    for s in (-1, 1):
        d.cyl("fornalha_mor", d.m("fornalha_capelo_esc", a5.BRONZE_D), loc(kq, rot, s * 3.2, -0.2), 0.9, 0.6, 2.6, 4.6, 6)
        d.cyl("fornalha_mor", d.m("glow_brasa", a5.EMBER), loc(kq, rot, s * 3.2, -0.2), 0.5, 0.0, 0.9, 7.2, 5)
    a5.tribute_sigil(d, "fornalha_mor", loc(kq, rot, 0.0, 1.6), 1.2, 3.6, rot, a5.BRASS)
    for (p, a) in h.rim("cadinho", 10, 0.95, 0.98, 0.6):
        if abs(math.atan2(math.sin(a - ba), math.cos(a - ba))) > 0.62 and h.put(p, 0.6):
            brazier_post(d, p, 1.6, 1.1)
            d.solid(p[0], p[1], 0.9, 0.9, 2.0)
    a3._hint(z, room, BOSS["dg_foundry"], clear_r=round(r * 0.8, 1), anvils=set_a, anvils_alt=set_b, anvil_r=3.0,
             note="Mare de Escoria (R-A invert): so 4 bigornas seguras por mare, alternando `anvils` / `anvils_alt` (pousos pintados em "
                  "tom claro do chao; a bigorna em si e o desenho frio do aviso). `halves` = metades N/S e L/O (costuras claras) se a "
                  "mare vier por metade. Moldar o Ungido (R-C): canal sobre o corpo de um lacaio, nada fixo. Pocas que colidem: `slag_pools`")
    z.data["boss_hint"].update({"name": "A Fundidora", "level": 59, "halves": ["N", "S", "E", "W"], "slag_pools": pools})
    z.data["altar_hints"] = [altar]
    _monster_hint(z, "dg_foundry", molten="votive_molten_g2", headsman="votive_headsman_g2", blade="votive_blade_g2", brute="rubro_brute_g2")
    print("fornalhas: %d  pocas do cadinho: %d" % (n_f, len(pools)))
    return _finish(z, d)


# ----------------------------------------------------------------------------------------------------------------
# O Trono Rubro (throne_heart, raide 60): limiar e a arena redonda de 40 m. Piso de bronze em lajes (tons próprios),
# costuras das metades (F3: biomassa numa metade que troca de lado), nada no miolo: o chefe é o Trono, no centro, com
# 20 m livres atrás dele (F1: Muralha de Escudos = ir para as costas). No fundo, na parede, a coroa de lâminas quebradas.
# ----------------------------------------------------------------------------------------------------------------
def throne(z, rooms, edges, skip=None):
    """`skip(p)` (raid_m6.throne_w3): peça de parede/chegada que cairia numa boca nova vai para um lote à parte que não é
    fechado (os mesmos sorteios, o resto do salão sai igual)."""
    a3._floors(z, rooms)
    d = Dress(z, 917)
    rnd = d.rnd
    scrap = Dress(z, 0)
    scrap.rnd = rnd
    at = lambda p: scrap if skip and skip(p) else d
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.07) for name in rooms}
    for name, room in rooms.items():                        # lajes de bronze: fiadas concêntricas, só o tom ESCURO em lajes alternadas
        x, y = room["pos"]
        tones = T[name]
        r = room["r"]
        rings = max(3, int(r / 3.0))
        for i in range(1, rings + 1):
            r1 = r * 0.9 * i / rings
            r0 = r1 - r * 0.9 / rings
            rm, w = (r0 + r1) * 0.5, (r1 - r0) - 0.14
            n = max(4, int(math.tau * rm / 4.2)) // 2 * 2
            for j in range(0, n, 2):
                a0 = math.tau * (j + 0.5 * (i % 2)) / n + 0.02
                a1 = a0 + math.tau / n - 0.04
                k = max(3, int((a1 - a0) * rm / 1.2))
                pts = [Vector((x + math.cos(a0 + (a1 - a0) * q / k) * rm, y + math.sin(a0 + (a1 - a0) * q / k) * rm)) for q in range(k + 1)]
                d.strip(name, tones[1], pts, w, 0.0222 + (i % 2) * 0.0004, 0.0)
        for j, (p, a) in enumerate(wall_pts(h, name, int(r * 0.8), 1.4, 0.4)):
            pilaster(at(p), p, a, rnd.uniform(3.0, 3.8), cap=a5.BRASS if j % 2 else a5.BRONZE_D)

    def side(q, ang):
        if rnd.random() < 0.5:
            brazier_post(d, q, rnd.uniform(1.3, 1.6), 0.9)
        else:
            a5.sword(d, "corredor", q, rnd.uniform(1.2, 1.7), 12.0, rnd.uniform(0, 360), rnd.uniform(0, 180), blade=a5.BRONZE, guard=a5.BRASS, s=1.3)
    h.corridor(side, every=2.8)
    cx, cy = rooms["chegada"]["pos"]
    for s in (-1, 1):
        brazier_post(at((cx + s * 4.8, cy + 1.5)), (cx + s * 4.8, cy + 1.5), 1.7, 1.2)
        at((cx + s * 5.8, cy - 2.6)).flag((cx + s * 5.8, cy - 2.6), a5.VOTIVE_RUST, h=5.0, rot=90.0, tatter=True, w=1.2, drop=2.4, pole=a5.IRON_D)
    for (p, a) in h.rim("limiar", 5, 0.86, 0.92, 0.6):
        if h.put(p, 0.6):
            brazier_post(d, p, 1.5)
            d.solid(p[0], p[1], 0.9, 0.9, 2.0)
    room = rooms["trono"]
    x, y = room["pos"]
    r = room["r"]
    tones = T["trono"]
    h.rings("trono", tones, (0.3, 0.6, 0.9), y=RING_Y, w=0.3)
    seams(d, (x, y), r, tones[0], w=0.4)
    d.blob("assento", tones[1], (x, y), 3.4, Y_PAD, 0.03, 24)          # onde o Trono está sentado (o chefe nasce aqui)
    d.arc("assento", tones[0], (x, y), 3.8, 0.0, math.tau, 0.3, Y_PAD + 0.0002, 0.05, 1.2)
    back = opposite(h, "trono")
    bdeg = math.degrees(back)
    kq = P((x, y), r * 1.06, bdeg)                            # no fundo, na parede (fora da luta): a coroa de lâminas quebradas
    rot = wtang(back)
    d.box("coroa", d.m("trono_pedra_%d" % int(STONE_D[0] * 100), STONE_D), kq, (13.0, 1.4, 3.4), rot, 0.0)
    d.box("coroa", d.m("trono_capa_%d" % int(a5.BRONZE_D[0] * 100), a5.BRONZE_D), kq, (13.4, 0.24, 3.8), rot, 1.4)
    for k, (u, hh, ln) in enumerate(((-5.0, 6.4, -9.0), (-2.6, 8.4, -4.0), (0.0, 10.2, 0.0), (2.4, 7.6, 5.0), (4.8, 9.0, 10.0))):      # cinco cacos desiguais
        broken_blade(d, "coroa", loc(kq, rot, u, -0.3), hh, abs(ln) + 3.0, bdeg + 90.0 * (1 if ln >= 0 else -1), 1.25, a5.BRONZE_D if k % 2 else a5.BRONZE)
    a5.tribute_sigil(d, "coroa", loc(kq, rot, 0.0, 1.8), 1.5, 3.6, rot, a5.BRASS)
    for s in (-1, 1):
        d.flag(loc(kq, rot, s * 7.6, 1.2), a5.VOTIVE_RUST, h=6.4, rot=rot, tatter=True, w=1.5, drop=3.2, pole=a5.IRON_D)
    for (p, a) in h.rim("trono", 10, 0.95, 0.98, 0.6):
        if abs(math.atan2(math.sin(a - back), math.cos(a - back))) > 0.5 and h.put(p, 0.6):
            brazier_post(d, p, 1.7, 1.2)
            d.solid(p[0], p[1], 0.9, 0.9, 2.0)
    marks = [P((x, y), r * 0.6, bdeg + k) for k in (45.0, 135.0, 225.0, 315.0)]
    for q in marks:                                          # pousos dos quartos (referência para dividir/afastar: F2)
        d.blob("pouso", tones[1], q, 1.8, 0.0240, 0.03, 20)
        d.blob("pouso", tones[0], q, 1.1, 0.0243, 0.03, 16)
    a3._hint(z, room, BOSS["throne_heart"], clear_r=round(r * 0.93, 1), quarters=marks,
             note="O chefe e o Trono, no centro (`pos`), de frente para a boca do corredor (`faces`): 20 m livres em toda a volta. "
                  "F1 Muralha de Escudos: ir para as costas (`behind` = ponto atras dele). F2 marca dupla soak/spread: nada fixo; "
                  "`quarters` = 4 pousos em tom do chao. F3: biomassa numa metade (CreepSystem.set_region, centro = pos, raio = "
                  "arena_r, `halves` N/S depois L/O; costuras claras no chao marcam os dois eixos). F4: as tres juntas")
    front = math.degrees(back) + 180.0
    z.data["boss_hint"].update({"name": "O Trono Rubro", "level": 60, "halves": ["N", "S", "E", "W"], "tribute_arena": True,
                                "faces": [round(v, 2) for v in P((x, y), 6.0, front)], "behind": [round(v, 2) for v in P((x, y), 8.0, bdeg)]})
    z.data["creep_hint"] = {"plane_y_mm": 26.6, "rooms": [{"room": "trono", "pos": [round(x, 2), round(y, 2)], "r": round(r, 2)}], "nodes": [],
                            "toggle": True,
                            "note": "sem no: a biomassa da arena liga/desliga por metade (F3, set_region). Piso do salao a 20-24,3 mm: "
                                    "o plano da biomassa usa a faixa livre 25-28 mm (como hive_heart)"}
    z.data["altar_hints"] = []
    _monster_hint(z, "throne_heart")
    return _finish(z, d)


DRESS = {"dg_arena": arena, "dg_foundry": foundry, "throne_heart": throne}
