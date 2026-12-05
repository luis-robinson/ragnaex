"""Acabamento das 5 Fendas do 60 (GDD design/gdd/fim-de-jogo-60.md §2, pacote E3). Chamado pelo build_rifts depois da
rocha e antes do `z.finish`: `DRESS[<id>](z, rooms, edges, ctx)` devolve {"objects", "object_halls"}.

Cada Fenda é a memória de um ato e reusa as peças do ato (act2/act3/hive/throne/archive_dress): a identidade vem do
chão, das peças na parede e da luz. O que as cinco têm em comum é a ASSINATURA DA FENDA (`common`):
  * fendas de luz jade no chão (`glow_fenda`, fita fina com borda fosca em tom escuro do próprio chão) que nascem na
    parede e entram no salão, e lascas de jade (volume) na raiz de cada uma;
  * o rasgo jade de pé atrás do portal de saída;
  * o selo do Guardião: dois batentes de pedra do ato com veios de jade, soleira de luz jade e o vão de `seal_w` m;
  * o estrado do eco (NPC das missões) na chegada, com uma lanterna de jade;
  * os pousos dos objetos de missão nos salões do meio (tom do chão; nada nasce em cima).
Jade (0,25, 1,0, 0,6) = a cor Ancestral (MapsCatalog.RIFT_STONE_COLOR). Fina e parada: não é aviso de golpe.

Regras de chão (zonas.md "Cor do chão"): tinta só em tons do PRÓPRIO chão (`Halls.tones`); nenhum vermelho/laranja
saturado no chão; brilho quente só em volume (brasa, vela, bolsa), a não ser a escória `glow_lava` (poças pequenas na
parede, que colidem como água). Dentro do raio livre dos dois chefes (0,85 r) nada colide.

Pilha de planos nos salões (mm): praça 14 · chão do salão 20 · xadrez 21,2 · manchas 22,2-22,6 · anéis 23,0 · pousos
23,2-23,4 · borda da fenda 23,6 · fenda jade 23,9 · faixa livre 25-28 (biomassa da rift_hive: creep_hint.plane_y_mm
26,6) · poça de ácido/escória 30.

Pontos das mecânicas dos chefes: data["boss_hint"] = lista com os dois (1º chefe e Guardião): pos, arena_r, clear_r e os
pontos que o catálogo usa (relativos à casa do chefe, ou absolutos quando o monsters_catalog usa `abs`).
"""
import math

from mathutils import Vector

import act2_dress
import act3_dress as a3
import act4_fields as af
import act5_dress as a5
import build_lumeria as bl
import hive_dress as hv
import throne_dress as th
from act2_dress import Halls, floor_tone_colors
from act3_dress import P, opposite, stains
from act4_dress import loc
from dress import Dress
from zone_lib import along

wtang = a3.tang                      # peça na parede (ângulo em rad): a frente (+yb) olha para o centro
JADE = (0.25, 1.0, 0.6)              # = MapsCatalog.RIFT_STONE_COLOR
JADE_CORE = (0.74, 1.0, 0.86)
Y_PAD, Y_CRACK, Y_SEAM = 0.0232, 0.0236, 0.0239
CLEAR = 0.85                         # fração do raio do salão de chefe sem colisor


# ----------------------------------------------------------------------------------------------------------------
# assinatura da Fenda
# ----------------------------------------------------------------------------------------------------------------
def seam(d, start, ang, L, dark, w=0.2, branch=True):
    """Fenda no chão: risco quebrado de luz jade com borda fosca escura (tom do chão)."""
    rnd = d.rnd
    n = max(3, int(L / 1.1))
    pts, a = [Vector(start)], ang
    for _ in range(n):
        a += rnd.uniform(-0.5, 0.5)
        pts.append(pts[-1] + Vector((math.cos(a), math.sin(a))) * (L / n))
    d.strip("fenda_borda", dark, pts, w * 3.4, Y_CRACK, 0.3, taper="point")
    d.strip("fenda", d.m("glow_fenda", JADE), pts, w, Y_SEAM, 0.2, taper="point")
    if branch and L > 4.0:
        seam(d, tuple(pts[n // 2]), a + rnd.choice((-1.0, 1.0)), L * 0.45, dark, w * 0.8, False)


def shard(d, p, s=1.0, n=3, rock=(0.3, 0.3, 0.32), g="fenda_lasca"):
    """Lascas de jade (volume aceso) numa base de rocha escura."""
    rnd = d.rnd
    m = d.m("glow_fenda", JADE)
    d.rock(g, d.m("fenda_rocha_%d" % int(rock[0] * 100), rock), p, 0.5 * s, 0.0, 0.5)
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        q = (p[0] + math.cos(a) * 0.34 * s * (i > 0), p[1] + math.sin(a) * 0.34 * s * (i > 0))
        hh = s * (1.5 if i == 0 else rnd.uniform(0.6, 1.0))
        d.cyl(g, m, q, 0.2 * s, 0.0, hh, 0.1, 4, rnd.uniform(0, 90), (rnd.uniform(-14, 14), rnd.uniform(-14, 14)))


def tear(d, c, rot, rock, h=4.2, w=2.2):
    """O rasgo: lente de luz jade de pé (o x local corre pela lente), entre duas presas de rocha e cacos soltos no ar."""
    rnd = d.rnd
    glow, core = d.m("glow_fenda", JADE), d.m("glow_fenda_miolo", JADE_CORE)
    rk = d.m("fenda_rocha_%d" % int(rock[0] * 100), rock)
    n = 7
    for k in range(n):
        f = (k + 0.5) / n
        wk = max(0.2, w * math.sin(math.pi * f) ** 0.8)
        off = rnd.uniform(-0.1, 0.1) * w
        d.box("rasgo", glow, loc(c, rot, off, 0.0), (wk, h / n + 0.02, 0.14), rot, 0.45 + h * k / n)
        d.box("rasgo", core, loc(c, rot, off, 0.0), (max(0.08, wk * 0.36), h / n + 0.02, 0.22), rot, 0.45 + h * k / n)
    for s in (-1, 1):
        d.cyl("rasgo", rk, loc(c, rot, s * (w * 0.5 + 0.8), 0.0), 0.75, 0.22, h * 0.86, -0.1, 5, rot, (0, s * 13.0), jitter=0.15)
        d.cyl("rasgo", rk, loc(c, rot, s * (w * 0.5 + 1.7), 0.3), 0.55, 0.16, h * 0.5, -0.1, 5, rot + 30.0, (6.0, s * 8.0), jitter=0.15)
    for k in range(5):
        q = loc(c, rot, rnd.uniform(-w * 0.9, w * 0.9), rnd.uniform(-0.3, 0.3))
        d.rock("rasgo", rk, q, rnd.uniform(0.2, 0.42), rnd.uniform(h * 0.8, h + 1.3), 1.0)


def jade_lantern(d, c, stone, h=1.5):
    d.cyl("fenda_lanterna", d.m("fenda_pedra_%d" % int(stone[0] * 100), stone), c, 0.34, 0.26, h, 0.0, 6)
    d.cyl("fenda_lanterna", d.m("glow_fenda", JADE), c, 0.24, 0.0, 0.7, h + 0.02, 4, 45.0)


def object_pad(d, q, tones):
    d.blob("pouso", tones[1], q, 1.5, Y_PAD, 0.12, 16)
    d.blob("pouso", tones[0], q, 0.9, Y_PAD + 0.0002, 0.1, 12)
    d.reserve(q[0], q[1], 1.7)


def seal_gate(z, d, pos, t, width, stone, stone_l, floor_dark, hh=3.3):
    """O selo do Guardião: dois batentes sólidos que deixam o vão de `width` m no corredor (t = direção do corredor).
    O colisor de cada lado segue 10 m para dentro da rocha: o vão é a única passagem."""
    t = Vector(t)
    n = Vector((-t.y, t.x))
    rot = along(n.x, n.y)                                       # x local atravessa o corredor
    st, sl = d.m("selo_pedra_%d" % int(stone[0] * 100), stone), d.m("selo_pedra_c_%d" % int(stone_l[0] * 100), stone_l)
    glow = d.m("glow_fenda", JADE)
    L = 4.6
    for s in (-1, 1):
        c = Vector(pos) + n * s * (width * 0.5 + L * 0.5)
        cc = (c.x, c.y)
        d.box("selo", st, cc, (L, hh, 1.7), rot, 0.0)
        d.box("selo", sl, cc, (L + 0.3, 0.3, 2.0), rot, 0.0)
        d.box("selo", sl, cc, (L + 0.2, 0.26, 1.9), rot, hh)
        inner = Vector(pos) + n * s * (width * 0.5 + 0.55)      # ombreira: o pilar que marca o vão
        d.box("selo", sl, (inner.x, inner.y), (1.1, hh + 0.9, 2.1), rot, 0.0)
        d.cyl("selo", glow, (inner.x, inner.y), 0.36, 0.0, 1.0, hh + 0.9, 4, rot + 45.0)
        for k, u in enumerate((-1.2, 0.2, 1.4)):                # veios de jade nas duas faces do batente
            for f in (-1, 1):
                q = loc(cc, rot, u + s * 0.3, f * 0.87)
                d.box("selo", glow, q, (0.1, hh * (0.5 + 0.14 * k), 0.05), rot, 0.3 + 0.2 * k, (0, 14.0 * (1 if k % 2 else -1)))
        far = Vector(pos) + n * s * (width * 0.5 + 5.0)
        z.ob("wall", round(far.x, 2), round(far.y, 2), (10.0, hh, 1.8), rot, visible=False)
        d.reserve(c.x, c.y, 3.0)
    a, b = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
    d.strip("fenda_borda", floor_dark, [a, Vector(pos), b], 0.9, Y_CRACK, 0.2)
    d.strip("fenda", glow, [a, Vector(pos), b], 0.26, Y_SEAM, 0.25)
    d.reserve(pos[0], pos[1], width * 0.5 + 0.5)


def begin(z, rooms, edges, seed):
    a3._floors(z, rooms)
    d = Dress(z, seed)
    h = Halls(d, rooms, edges)
    T = {name: h.tones(name, 0.1) for name in rooms}
    return d, h, T


def common(z, d, h, T, rooms, ctx, stone, stone_l, rock):
    """Tudo que é da Fenda (ver o cabeçalho). Chamar ANTES das peças do ato: os pousos e o selo ficam reservados."""
    rnd = d.rnd
    objs, halls = [], []
    for name in ctx["mid"]:                                     # pousos dos objetos de missão: 3 por salão do meio
        room = rooms[name]
        for deg in th._far_angles(h, name, 3, 15.0, 80.0):
            q = P(room["pos"], room["r"] * 0.52, deg)
            q = (round(q[0], 1), round(q[1], 1))
            object_pad(d, q, T[name])
            objs.append([q[0], q[1]])
            halls.append(name)
    ent = rooms[ctx["entry_hall"]]
    out = Vector(ctx["out"])
    e = ctx["echo"]                                             # estrado do eco
    d.blob("eco", T[ctx["entry_hall"]][0], e, 1.9, Y_PAD, 0.06, 20)
    d.arc("eco", T[ctx["entry_hall"]][1], e, 1.9, 0.0, math.tau, 0.24, Y_PAD + 0.0003, 0.1, 1.0)
    d.reserve(e[0], e[1], 2.2)
    lan = Vector(e) + Vector((-out.y, out.x)) * 2.0 + out * 1.0
    jade_lantern(d, (lan.x, lan.y), stone)
    d.solid(lan.x, lan.y, 0.7, 0.7, 2.0)
    back = Vector(ctx["exit"]) + out * 2.4                      # o rasgo atrás do portal de saída
    tear(d, (back.x, back.y), along(-out.y, out.x), rock)
    seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], stone, stone_l, T[ctx["guardian"]][1])
    for name, room in rooms.items():                            # fendas: da parede para dentro do salão
        role = room["role"]
        n = {"entry": 3, "mid": 4, "boss": 5, "guardian": 7}[role]
        for (p, a) in h.rim(name, n, 0.95, 0.98, 0.5):
            seam(d, p, a + math.pi + rnd.uniform(-0.45, 0.45), room["r"] * rnd.uniform(0.3, 0.55), T[name][1])
            q = P(room["pos"], room["r"] * 1.03, math.degrees(a))
            shard(d, q, rnd.uniform(0.9, 1.5), 3, rock)
    for name, poly in z.road_polys.items():                     # fendas que cruzam os corredores
        for i in range(5, len(poly) - 5, 9):
            t = (poly[i + 1] - poly[i - 1]).normalized()
            nrm = Vector((-t.y, t.x)) * rnd.choice((-1, 1))
            if any((poly[i] - Vector(r["pos"])).length < r["r"] + 1.5 for r in rooms.values()):
                continue
            if (poly[i] - Vector(ctx["seal_pos"])).length < 4.0:
                continue
            st = poly[i] + nrm * 3.3
            seam(d, (st.x, st.y), math.atan2(-nrm.y, -nrm.x) + rnd.uniform(-0.5, 0.5), rnd.uniform(3.0, 5.5), T[ctx["entry_hall"]][1], 0.17, False)
            if rnd.random() < 0.6:
                shard(d, (st.x + nrm.x * 0.5, st.y + nrm.y * 0.5), rnd.uniform(0.7, 1.1), 2, rock)
    return {"objects": objs, "object_halls": halls}


def ring_lights(d, h, name, n, fn, k0=0.9, k1=0.94, solid=0.6, hh=2.0):
    for (p, a) in h.rim(name, n, k0, k1, 0.5):
        if not h.put(p, 0.6):
            continue
        fn(p, a)
        if solid:
            d.solid(p[0], p[1], solid, solid, hh)


def pads(d, tones, pts, r=1.7, g="pouso_chefe"):
    for q in pts:
        d.blob(g, tones[1], q, r, Y_PAD, 0.04, 18)
        d.blob(g, tones[0], q, r * 0.6, Y_PAD + 0.0002, 0.04, 14)


def rel(room, offs):
    return [(round(room["pos"][0] + o[0], 2), round(room["pos"][1] + o[1], 2)) for o in offs]


def boss_hint(room, **extra):
    x, y = room["pos"]
    hint = {"id": room["boss"], "pos": [round(x, 2), round(y, 2)], "arena_r": round(room["r"], 2), "clear_r": round(room["r"] * CLEAR, 1)}
    for k, v in extra.items():
        hint[k] = [[round(q[0], 2), round(q[1], 2)] for q in v] if isinstance(v, list) and v and isinstance(v[0], (list, tuple)) else v
    return hint


# ----------------------------------------------------------------------------------------------------------------
# rift_velthar (Ato I): cripta. Pedra cinza-violeta, colunata na nave, lápides na parede, chama fria (violeta nos salões
# de Vel'Thar, azul no santuário do Lich).
# ----------------------------------------------------------------------------------------------------------------
V_STONE, V_STONE_D, V_STONE_L = (0.5, 0.47, 0.54), (0.36, 0.33, 0.41), (0.64, 0.61, 0.68)
V_IRON = (0.26, 0.24, 0.3)
V_SOUL, V_LICH = (0.75, 0.55, 0.95), (0.55, 0.8, 1.0)
V_CLOTH = (0.4, 0.26, 0.52)


def soul_candle(d, c, h=1.7, col=V_SOUL, key="velthar", s=1.0):
    iron = d.m("cripta_ferro", V_IRON)
    d.cyl("luz", iron, c, 0.22 * s, 0.08 * s, 0.14, 0.0, 6)
    d.cyl("luz", iron, c, 0.05 * s, 0.05 * s, h, 0.1, 5)
    d.cyl("luz", iron, c, 0.1 * s, 0.26 * s, 0.18, h, 6)
    d.cyl("luz", d.m("glow_espirito_" + key, col), c, 0.19 * s, 0.0, 0.55 * s, h + 0.16, 5)


def sarcophagus(d, p, rot, s=1.0, ajar=False, g="sarcofago"):
    d.box(g, d.m("cripta_pedra_e", V_STONE_D), p, (2.5 * s, 0.75, 1.15 * s), rot, 0.0)
    q = loc(p, rot, 0.25 * s, 0.3 * s) if ajar else p
    r2 = rot + (14.0 if ajar else 0.0)
    d.box(g, d.m("cripta_pedra_c", V_STONE_L), q, (2.6 * s, 0.2, 1.25 * s), r2, 0.75)
    d.box(g, d.m("cripta_pedra", V_STONE), q, (1.7 * s, 0.14, 0.5 * s), r2, 0.95)


def tombstone(d, p, rot, hh=1.5, w=1.0, g="lapide"):
    st = d.m("cripta_pedra", V_STONE) if int(hh * 10) % 2 else d.m("cripta_pedra_c", V_STONE_L)
    d.box(g, d.m("cripta_pedra_e", V_STONE_D), p, (w + 0.3, 0.2, 0.6), rot, 0.0)
    d.box(g, st, p, (w, hh, 0.3), rot, 0.2)
    d.cyl(g, st, p, w * 0.5, w * 0.5, 0.3, hh + 0.1, 8, rot, (90, 0))


def column(d, p, hh=3.4, s=1.0, broken=False):
    st, sl = d.m("cripta_pedra", V_STONE), d.m("cripta_pedra_c", V_STONE_L)
    d.cyl("coluna", sl, p, 0.75 * s, 0.66 * s, 0.4, 0.0, 8)
    d.cyl("coluna", st, p, 0.5 * s, 0.46 * s, hh if not broken else hh * 0.45, 0.4, 8)
    if not broken:
        d.cyl("coluna", sl, p, 0.5 * s, 0.76 * s, 0.4, hh + 0.4, 8)
    d.solid(p[0], p[1], 1.3 * s, 1.3 * s, hh)


def velthar(z, rooms, edges, ctx):
    d, h, T = begin(z, rooms, edges, 1201)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    info = common(z, d, h, T, rooms, ctx, V_STONE_D, V_STONE_L, rock)
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * 0.8), "laje", 0.06, 1.0, 2.4)
        for j, (p, a) in enumerate(th.wall_pts(h, name, int(room["r"] * 1.5), 1.3, 0.42)):      # lápides na parede
            tombstone(d, p, wtang(a), rnd.uniform(1.3, 2.3), rnd.uniform(0.9, 1.2))

    def side(q, ang):
        k = rnd.random()
        if k < 0.4:
            soul_candle(d, q, rnd.uniform(1.5, 1.9))
        elif k < 0.7:
            tombstone(d, q, math.degrees(-ang) + rnd.uniform(-12, 12), rnd.uniform(1.0, 1.5), 0.8)
        else:
            d.bones(q, rnd.randint(3, 5), 0.8)
    h.corridor(side, every=3.2)
    cx, cy = rooms["entrada"]["pos"]
    for s in (-1, 1):
        soul_candle(d, (cx + s * 5.2, cy + 3.5), 2.1, s=1.3)
        d.flag((cx + s * 6.4, cy - 3.2), V_CLOTH, 4.6, 90.0, pole=V_IRON, tatter=True, w=1.0, drop=1.9)
    # ---- nave: passadeira em tom do chão no eixo e colunata dos dois lados ----
    room = rooms["nave"]
    x, y = room["pos"]
    r = room["r"]
    d.strip("nave", T["nave"][0], [Vector((x, y + r * 0.86)), Vector((x, y)), Vector((x, y - r * 0.86))], 3.4, 0.0224)
    for s in (-1, 1):
        for k, dz in enumerate((-9.0, -5.2, 5.2, 9.0)):
            p = (x + s * 5.4, y + dz)
            if h.put(p, 0.7):
                column(d, p, 3.4, 1.0, broken=(k + (s > 0)) % 4 == 1)
    ring_lights(d, h, "nave", 6, lambda p, a: soul_candle(d, p, 1.9, s=1.2), 0.84, 0.9, 0.5)
    # ---- ossário: poço de ossos fosco no miolo, sarcófagos em volta ----
    room = rooms["ossario"]
    x, y = room["pos"]
    d.blob("ossario", T["ossario"][1], (x, y), 3.4, 0.0228, 0.16, 22)
    d.arc("ossario", T["ossario"][0], (x, y), 3.7, 0.0, math.tau, 0.5, 0.0231, 0.3, 1.2)
    for k in range(7):
        d.bones(P((x, y), rnd.uniform(0.4, 2.6), rnd.uniform(0, 360)), rnd.randint(3, 6), 0.9, skull=k % 2 == 0)
    for j, (p, a) in enumerate(h.rim("ossario", 10, 0.78, 0.84, 0.5)):
        if h.put(p, 1.5):
            sarcophagus(d, p, wtang(a), 1.0, ajar=j % 3 == 0)
            d.solid(p[0], p[1], 2.4, 2.4, 1.0)
            if j % 2:
                d.bones(loc(p, wtang(a), 0.0, 1.5), 3, 0.6)
    ring_lights(d, h, "ossario", 4, lambda p, a: soul_candle(d, p, 1.8), 0.62, 0.68, 0.5)
    # ---- capela: altar no fundo, bancos em fileiras viradas para ele, flâmulas ----
    room = rooms["capela"]
    x, y = room["pos"]
    r = room["r"]
    back = opposite(h, "capela")
    bdeg = math.degrees(back)
    rot = wtang(back)
    q = P((x, y), r * 0.76, bdeg)
    d.box("capela", d.m("cripta_pedra_e", V_STONE_D), q, (4.4, 0.3, 2.6), rot, 0.0)
    d.box("capela", d.m("cripta_pedra_c", V_STONE_L), q, (3.2, 1.1, 1.3), rot, 0.3)
    d.box("capela", d.m("cripta_pano", V_CLOTH), q, (1.2, 0.05, 1.5), rot, 1.4)
    for s in (-1, 1):
        soul_candle(d, loc(q, rot, s * 2.0, 0.0), 2.2, s=1.3)
        d.flag(P((x, y), r * 0.93, bdeg + s * 24.0), V_CLOTH, 4.8, rot, pole=V_IRON, tatter=True, w=1.1, drop=2.2)
    d.solid(q[0], q[1], 4.4, 2.6, 1.4, rot)
    wood = d.m("cripta_banco", (0.36, 0.29, 0.3))
    for row in range(3):
        for s in (-1, 1):
            p = loc(q, rot, s * 2.6, 4.2 + row * 2.3)
            if h.put(p, 1.0):
                d.box("capela", wood, p, (2.6, 0.5, 0.6), rot, 0.0)
                d.box("capela", wood, loc(p, rot, 0.0, 0.3), (2.6, 1.0, 0.12), rot, 0.0)
    ring_lights(d, h, "capela", 5, lambda p, a: soul_candle(d, p, 1.9, s=1.2), 0.86, 0.9, 0.5)
    # ---- cruzeiro (Conde Vargo): anéis em tons do chão, ataúdes de pé e o trono vazio na parede ----
    room = rooms["cruzeiro"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("cruzeiro", T["cruzeiro"], (0.45, 0.78), y=a3.RING_Y, w=0.3)
    for j, (p, a) in enumerate(h.rim("cruzeiro", 14, 0.93, 0.96, 0.45)):
        if not h.put(p, 1.0):
            continue
        if j % 2:
            d.box("cruzeiro", d.m("cripta_pedra_e", V_STONE_D), p, (1.4, 3.0, 0.8), wtang(a), 0.0, (-6, 0))
            d.box("cruzeiro", d.m("cripta_pedra_c", V_STONE_L), loc(p, wtang(a), 0.0, 0.45), (1.0, 2.5, 0.12), wtang(a), 0.2, (-6, 0))
            d.solid(p[0], p[1], 1.5, 1.5, 3.0)
        else:
            soul_candle(d, p, 2.3, s=1.4)
            d.solid(p[0], p[1], 0.6, 0.6, 2.0)
    for j, (p, a) in enumerate(h.rim("cruzeiro", 8, 0.985, 1.0, 0.5)):
        d.flag(p, V_CLOTH, 5.2, wtang(a), pole=V_IRON, tatter=True, w=1.2, drop=2.6)
    # ---- santuário (Lich-Rei): obeliscos de runa azul na parede, braseiros de alma, o estrado do filactério ----
    room = rooms["santuario"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("santuario", T["santuario"], (0.3, 0.55, 0.8), y=a3.RING_Y, w=0.3)
    for j, (p, a) in enumerate(h.rim("santuario", 16, 0.93, 0.96, 0.42)):
        if not h.put(p, 1.0):
            continue
        if j % 2:
            d.standing_stone(p, rnd.uniform(3.4, 4.4), V_STONE_D, rune=V_LICH, g="obelisco", lean=3.0)
            d.solid(p[0], p[1], 1.3, 1.3, 3.4)
        else:
            d.brazier(p, 1.25, g="luz", fire="glow_espirito_lich", color=V_LICH)
            d.solid(p[0], p[1], 1.2, 1.2, 1.4)
    back = opposite(h, "santuario")
    q = P((x, y), r * 1.0, math.degrees(back))
    for k, (rr, hh) in enumerate(((2.6, 0.3), (1.9, 0.6), (1.2, 0.9))):
        d.cyl("filacterio", d.m("cripta_pedra_c" if k % 2 else "cripta_pedra_e", V_STONE_L if k % 2 else V_STONE_D), q, rr, rr * 0.94, 0.3, hh - 0.3, 8)
    d.crystal(q, 1.5, V_LICH, g="filacterio", n=4)
    d.solid(q[0], q[1], 4.0, 4.0, 2.0)
    z.data["boss_hint"] = [boss_hint(rooms["cruzeiro"], note="Conde Vargo: sem ponto fixo; miolo livre"),
                           boss_hint(rooms["santuario"], phylactery=[q], note="Lich-Rei: sem ponto fixo; estrado do filacterio na parede do fundo")]
    d.flush()
    return info


# ----------------------------------------------------------------------------------------------------------------
# rift_kharzun (Ato II): forja orc. Basalto quente, tambores de guerra, bocas de fornalha na parede, estandartes.
# ----------------------------------------------------------------------------------------------------------------
K_STONE, K_STONE_D, K_STONE_L = (0.44, 0.4, 0.4), (0.32, 0.29, 0.31), (0.56, 0.51, 0.5)
K_IRON, K_WOOD, K_HIDE = (0.28, 0.27, 0.29), (0.42, 0.31, 0.23), (0.62, 0.48, 0.34)
K_RED = (0.62, 0.22, 0.17)           # pano da Horda (só em volume: tambor, estandarte)
K_BRONZE = (0.58, 0.44, 0.26)
EMBER = (1.0, 0.56, 0.2)


def anvil(d, p, rot):
    d.cyl("bigorna", d.m("forja_toco", K_WOOD), p, 0.42, 0.38, 0.5, 0.0, 7)
    iron = d.m("forja_ferro", K_IRON)
    d.box("bigorna", iron, p, (0.5, 0.22, 0.34), rot, 0.5)
    d.box("bigorna", iron, p, (1.0, 0.22, 0.4), rot, 0.72)
    d.cyl("bigorna", iron, loc(p, rot, 0.5, 0.0), 0.16, 0.0, 0.5, 0.83, 4, rot, (0, -90))


def furnace(z, d, p, a, k=0):
    """Boca de fornalha encostada na parede: bloco de pedra, boca de brasa (volume) e chaminé curta."""
    rot = wtang(a)
    d.box("fornalha", d.m("forja_pedra_e", K_STONE_D), p, (3.6, 2.6, 2.4), rot, 0.0)
    d.box("fornalha", d.m("forja_pedra_c", K_STONE_L), p, (3.9, 0.3, 2.7), rot, 2.6)
    d.box("fornalha", d.m("forja_ferro", K_IRON), loc(p, rot, 0.0, 1.2), (2.2, 1.6, 0.2), rot, 0.2)
    d.box("fornalha", d.m("glow_brasa", EMBER), loc(p, rot, 0.0, 1.28), (1.5, 1.0, 0.16), rot, 0.4)
    d.cyl("fornalha", d.m("forja_pedra_e", K_STONE_D), loc(p, rot, 0.6 if k % 2 else -0.6, -0.3), 0.6, 0.45, 2.0, 2.9, 6)
    a5.solid_box(z, d, p[0], p[1], 3.6, 2.4, 2.6, rot)


def ingots(d, p, rot, n=5):
    m = d.m("forja_lingote", K_BRONZE)
    for k in range(n):
        d.box("lingote", m, loc(p, rot, (k % 3 - 1) * 0.5 + 0.2 * (k // 3), 0.0), (0.42, 0.18, 0.9), rot + (0 if k < 3 else 90), 0.19 * (k // 3))


def war_drum(d, p, r=1.0):
    for k in range(3):
        d.cyl("tambor", d.m("forja_toco", K_WOOD), P(p, r * 0.8, 120.0 * k), 0.08, 0.08, 0.5, 0.0, 4)
    d.drum(p, r, color=K_RED)


def kharzun(z, rooms, edges, ctx):
    d, h, T = begin(z, rooms, edges, 1301)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    info = common(z, d, h, T, rooms, ctx, K_STONE_D, K_STONE_L, rock)
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * 0.8), "fuligem", 0.07, 1.0, 2.6)
        h.basalt(name, 1.3, K_STONE_D)

    def side(q, ang):
        k = rnd.random()
        if k < 0.4:
            d.torch(q, 2.3)
        elif k < 0.6:
            d.totem(q, 3.2, math.degrees(-ang), cols=(K_RED, (0.86, 0.82, 0.7), K_BRONZE), horns=False)
        elif k < 0.8:
            d.flag(q, K_RED, 4.0, math.degrees(-ang), pole=K_WOOD, tatter=True, w=1.0, drop=1.8)
        else:
            act2_dress.basalt_columns(d, q, 3, 0.7, (0.8, 1.8), K_STONE_D)
    h.corridor(side, every=3.2)
    cx, cy = rooms["entrada"]["pos"]
    for s in (-1, 1):
        d.brazier((cx + s * 5.2, cy + 3.4), 1.2)
        d.totem((cx + s * 6.4, cy - 3.0), 4.2, 0.0, cols=(K_RED, (0.86, 0.82, 0.7), K_BRONZE))
    # ---- tambores: roda de tambores de guerra, totens e um couro estendido no miolo ----
    room = rooms["tambores"]
    x, y = room["pos"]
    lt, dk = floor_tone_colors(room["floor"], 0.12)
    d.rug((x, y), 6.4, 4.4, 20.0, dk, lt, g="couro")
    for j, (p, a) in enumerate(h.rim("tambores", 9, 0.76, 0.82, 0.5)):
        if not h.put(p, 1.3):
            continue
        if j % 3 == 2:
            d.totem(p, 4.0, wtang(a), cols=(K_RED, (0.86, 0.82, 0.7), K_BRONZE))
            d.solid(p[0], p[1], 1.0, 1.0, 3.0)
        else:
            war_drum(d, p, rnd.uniform(1.0, 1.3))
            d.solid(p[0], p[1], 2.2, 2.2, 1.2)
    ring_lights(d, h, "tambores", 5, lambda p, a: d.brazier(p, 1.1), 0.9, 0.94, 1.0)
    # ---- fornalhas: bocas de brasa na parede, bigornas, montes de carvão e duas poças de escória junto da parede ----
    room = rooms["fornalhas"]
    x, y = room["pos"]
    r = room["r"]
    for j, (p, a) in enumerate(h.rim("fornalhas", 7, 0.93, 0.96, 0.5)):
        if h.put(p, 1.6):
            furnace(z, d, p, a, j)
    k = 0
    for j, (p, a) in enumerate(h.rim("fornalhas", 6, 0.66, 0.72, 0.6)):
        if not h.put(p, 2.4):
            continue
        if k < 2 and j % 2 == 0:
            th.slag_pool(z, d, "escoria_%d" % k, p, 1.5)
            k += 1
        else:
            anvil(d, p, rnd.uniform(0, 180))
            d.solid(p[0], p[1], 1.2, 1.2, 1.0)
            d.rock("carvao", d.m("forja_carvao", act2_dress.KH_COAL), loc(p, 0.0, 1.6, 0.6), 0.7, 0.0, 0.6)
    # ---- moldes: cavaletes de armas, vagonetes, lingotes e caixas ----
    for j, (p, a) in enumerate(h.rim("moldes", 11, 0.78, 0.84, 0.5)):
        if not h.put(p, 1.3):
            continue
        rot = wtang(a)
        if j % 4 == 0:
            d.weapon_rack(p, rot, g="moldes")
            a5.solid_box(z, d, p[0], p[1], 2.4, 0.8, 1.6, rot)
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
    ring_lights(d, h, "moldes", 4, lambda p, a: d.brazier(p, 1.1), 0.92, 0.95, 1.0)
    # ---- pátio de guerra (Ghar): anéis em tons do chão, cavalos de frisa e estandartes na parede ----
    room = rooms["patio"]
    h.rings("patio", T["patio"], (0.45, 0.78), y=a3.RING_Y, w=0.3)
    for j, (p, a) in enumerate(h.rim("patio", 16, 0.93, 0.96, 0.45)):
        if not h.put(p, 1.2):
            continue
        if j % 3 == 0:
            d.brazier(p, 1.3)
            d.solid(p[0], p[1], 1.2, 1.2, 1.4)
        elif j % 3 == 1:
            d.spikes(p, wtang(a), 2.6)
            d.solid(p[0], p[1], 2.4, 2.4, 1.4)
        else:
            d.drill_post(p, wtang(a), g="patio", shield=K_RED)
            d.solid(p[0], p[1], 1.0, 1.0, 1.8)
    for j, (p, a) in enumerate(h.rim("patio", 9, 0.985, 1.0, 0.5)):
        d.flag(p, K_RED, 5.0, wtang(a), pole=K_WOOD, tatter=True, w=1.2, drop=2.4)
    # ---- trono (Durgash): o trono de basalto no fundo, braseiros, tambores grandes dos dois lados ----
    room = rooms["trono"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("trono", T["trono"], (0.32, 0.56, 0.8), y=a3.RING_Y, w=0.3)
    back = opposite(h, "trono")
    bdeg = math.degrees(back)
    rot = wtang(back)
    q = P((x, y), r * 1.04, bdeg)
    d.box("trono", d.m("forja_pedra_e", K_STONE_D), q, (6.4, 0.6, 3.6), rot, 0.0)
    d.box("trono", d.m("forja_pedra_c", K_STONE_L), loc(q, rot, 0.0, -0.3), (2.6, 1.3, 2.0), rot, 0.6)
    d.box("trono", d.m("forja_pedra_e", K_STONE_D), loc(q, rot, 0.0, -1.3), (3.2, 4.4, 0.8), rot, 0.6)
    for s in (-1, 1):
        e = loc(q, rot, s * 1.9, -1.2)
        d.tube("trono", d.m("osso", (0.9, 0.87, 0.78)), [(e[0], 0.6, e[1]), (loc(q, rot, s * 2.6, -1.0)[0], 3.0, loc(q, rot, s * 2.6, -1.0)[1]),
                                                        (loc(q, rot, s * 1.7, -0.6)[0], 5.2, loc(q, rot, s * 1.7, -0.6)[1])], 0.32, 0.05, 5)
        d.flag(P((x, y), r * 0.97, bdeg + s * 22.0), K_RED, 5.6, rot, pole=K_WOOD, tatter=True, w=1.3, drop=2.8)
        war_drum(d, P((x, y), r * 0.94, bdeg + s * 38.0), 1.4)
        dq = P((x, y), r * 0.94, bdeg + s * 38.0)
        d.solid(dq[0], dq[1], 2.6, 2.6, 1.4)
    a5.solid_box(z, d, q[0], q[1], 6.4, 3.6, 3.0, rot)
    ring_lights(d, h, "trono", 9, lambda p, a: d.brazier(p, 1.3), 0.93, 0.96, 1.2)
    z.data["boss_hint"] = [boss_hint(rooms["patio"], note="Ghar: Vanguarda e Muralha relativas ao chefe; miolo livre"),
                           boss_hint(rooms["trono"], throne=[q], note="Durgash: estandartes de cla nascem em volta do chefe (sem ponto fixo); trono na parede do fundo")]
    d.flush()
    return info


# ----------------------------------------------------------------------------------------------------------------
# rift_lumeria (Ato III): o baile. Piso xadrez em tons do chão, espelhos de pé, castiçais, bandeirolas pastel.
# ----------------------------------------------------------------------------------------------------------------
L_STONE, L_STONE_D, L_STONE_L = (0.74, 0.68, 0.72), (0.56, 0.5, 0.57), (0.88, 0.84, 0.86)
COUNTESS_COVER = [(-7.97, 4.6), (0.0, -9.2), (7.97, 4.6)]              # = boss_hint.cover do dg_mirrors - pos da Condessa
ECHO_PEDESTALS = [(8.49, -25.99), (8.49, -9.01), (-8.49, -9.01), (-8.49, -25.99)]      # ABSOLUTOS (monsters_catalog, `abs`)
ECHO_ISLANDS = [(0.0, -10.0), (8.66, 5.0), (-8.66, 5.0)]               # = boss_hint.islands do rift_heart - pos do Eco


def lumeria(z, rooms, edges, ctx):
    d, h, T = begin(z, rooms, edges, 1401)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    info = common(z, d, h, T, rooms, ctx, L_STONE_D, L_STONE_L, (0.42, 0.38, 0.46))
    for name, room in rooms.items():
        a3.checker(d, room, T[name][1], 2.0 if room["r"] < 16 else 2.5)

    def side(q, ang):
        if rnd.random() < 0.55:
            a3.standing_mirror(d, q, math.degrees(-ang), rnd.uniform(2.4, 2.9), 1.3, rnd.random() < 0.3)
        else:
            a3.candelabra(d, q, 1.9)
    h.corridor(side, every=3.0)
    cx, cy = rooms["entrada"]["pos"]
    for s in (-1, 1):
        a3.candelabra(d, (cx + s * 5.2, cy + 3.4), 2.1, 1.2)
        d.flag((cx + s * 6.4, cy - 3.0), bl.BUNTING[2 + s], 5.0, 90.0, tatter=False, w=1.0, drop=1.8)
    # ---- foyer: tapete redondo em tom do chão, espelhos e castiçais em volta, bandeirolas ----
    x, y = rooms["foyer"]["pos"]
    d.blob("foyer", T["foyer"][0], (x, y), 4.6, 0.0224, 0.04, 40)
    h.rings("foyer", T["foyer"], (0.4,), y=a3.RING_Y, w=0.22)
    for j, (p, a) in enumerate(h.rim("foyer", 14, 0.84, 0.88)):
        if not h.put(p, 1.0):
            continue
        if j % 2 == 0:
            a3.standing_mirror(d, p, wtang(a), 3.0, 1.7, j % 6 == 4)
            d.solid(p[0], p[1], 1.9, 1.9, 3.0)
        else:
            a3.candelabra(d, p, 2.2, 1.2)
            d.solid(p[0], p[1], 0.5, 0.5, 2.0)
    for j, (p, a) in enumerate(h.rim("foyer", 8, 0.99, 1.01, 0.5)):
        d.flag(p, bl.BUNTING[j % len(bl.BUNTING)], 4.8, wtang(a), tatter=False, w=1.0, drop=2.0)
    # ---- sala dos espelhos: espelhos altos na parede e uma roda de espelhos rachados no miolo ----
    x, y = rooms["espelhos"]["pos"]
    r = rooms["espelhos"]["r"]
    for j, (p, a) in enumerate(h.rim("espelhos", 20, 0.87, 0.9, 0.42)):
        if h.put(p, 1.0):
            a3.standing_mirror(d, p, wtang(a), 3.2, 1.8, j % 5 == 2)
            d.solid(p[0], p[1], 2.0, 2.0, 3.0)
    for k in range(5):
        p = P((x, y), r * 0.26, 72.0 * k + 18.0)
        if h.put(p, 0.9):
            a3.standing_mirror(d, p, wtang(math.radians(72.0 * k + 18.0)) + 180.0, 2.6, 1.4, True, g="roda")
            d.solid(p[0], p[1], 1.6, 1.6, 2.6)
    # ---- camarins: penteadeiras, biombos e araras de fantasias ----
    for j, (p, a) in enumerate(h.rim("camarins", 13, 0.8, 0.86)):
        if not h.put(p, 1.2):
            continue
        rot = wtang(a)
        if j % 3 == 0:
            d.box("camarim", d.m("penteadeira", (0.86, 0.8, 0.78)), p, (1.7, 0.8, 0.6), rot, 0.0)
            d.cyl("camarim", d.m("moldura", bl.OLD_GOLD), bl.loc(p, rot, 0.0, -0.2), 0.55, 0.55, 0.08, 1.45, 8, rot, tilt=(90, 0))
            d.cyl("camarim", d.m("espelho_fosco", a3.GLASS), bl.loc(p, rot, 0.0, -0.14), 0.44, 0.44, 0.04, 1.45, 8, rot, tilt=(90, 0))
            d.cyl("camarim", d.m("banquinho", a3.VELVET), bl.loc(p, rot, 0.2, 0.9), 0.26, 0.22, 0.45, 0.0, 6)
            d.solid(p[0], p[1], 1.8, 1.8, 1.4)
        elif j % 3 == 1:
            for k in (-1, 0, 1):
                col = bl.BUNTING[(j + k) % len(bl.BUNTING)]
                d.box("camarim", d.m("biombo_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col), bl.loc(p, rot, k * 0.95, 0.2 * abs(k)), (1.0, 2.1, 0.07), rot + k * 24.0, 0.05)
            d.solid(p[0], p[1], 2.6, 2.6, 2.0)
        else:
            a0, a1 = bl.loc(p, rot, -1.1, 0.0), bl.loc(p, rot, 1.1, 0.0)
            for q in (a0, a1):
                d.cyl("camarim", d.m("arara", a3.WOOD_D), q, 0.05, 0.05, 1.8, 0.0, 4)
            d.tube("camarim", d.m("arara", a3.WOOD_D), [(a0[0], 1.8, a0[1]), (a1[0], 1.8, a1[1])], 0.04, 0.04, 4)
            for k in range(4):
                col = bl.BUNTING[(j + k) % len(bl.BUNTING)]
                d.cloth("camarim", d.m("pano_fantasia_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col), bl.loc(p, rot, -1.0 + k * 0.52, 0.0), 0.46, 1.3, rot, 0.45, 0.0, "swallow")
            d.solid(p[0], p[1], 2.4, 2.4, 1.8)
    ring_lights(d, h, "camarins", 4, lambda p, a: a3.candelabra(d, p, 2.2, 1.2), 0.93, 0.96, 0.5)
    # ---- Salão da Condessa: espelhos altos NA parede (só desenho), castiçais, anéis e os 3 pousos dos Espelhos de Pé ----
    room = rooms["salao"]
    h.rings("salao", T["salao"], (0.26, 0.5, 0.74), y=a3.RING_Y, w=0.26)
    for j, (p, a) in enumerate(h.rim("salao", 30, 1.0, 1.03, 0.4)):
        a3.standing_mirror(d, p, wtang(a), 4.4, 2.1, j % 3 == 1, g="salao")
    ring_lights(d, h, "salao", 10, lambda p, a: a3.candelabra(d, p, 2.4, 1.3), 0.92, 0.95, 0.5)
    cover = rel(room, COUNTESS_COVER)
    for q in cover:
        d.blob("pouso_chefe", T["salao"][1], q, 1.7, Y_PAD, 0.03, 20, sx=1.25, rot=rnd.uniform(0, 180))
        d.blob("pouso_chefe", T["salao"][0], q, 1.0, Y_PAD + 0.0002, 0.03, 16, sx=1.25)
    # ---- O Coração (Eco de Amarante): borda de pétalas, castiçais, pousos dos 4 Pedestais e das 3 ilhas ----
    room = rooms["coracao"]
    h.rings("coracao", T["coracao"], (0.3, 0.56, 0.82), y=a3.RING_Y, w=0.26)
    for j, (p, a) in enumerate(h.rim("coracao", 34, 1.0, 1.05, 0.36)):
        a3.petal(d, p, a, rnd.uniform(2.2, 3.6), a3.PETALS[j % len(a3.PETALS)])
    ring_lights(d, h, "coracao", 9, lambda p, a: a3.candelabra(d, p, 2.4, 1.3), 0.92, 0.95, 0.5)
    islands = rel(room, ECHO_ISLANDS)
    for q in islands:
        d.blob("ilha", T["coracao"][0], q, 4.0, Y_PAD - 0.0004, 0.05, 28)
    pads(d, T["coracao"], ECHO_PEDESTALS, 1.6)
    z.data["boss_hint"] = [
        boss_hint(room=rooms["salao"], cover=cover, cover_r=2.5, note="Condessa: 3 standing_mirror nos pontos `cover` (deslocamentos do catalogo, relativos)"),
        boss_hint(room=rooms["coracao"], pedestals=[tuple(q) for q in ECHO_PEDESTALS], islands=islands, island_r=4.0,
                  note="Eco: `pedestals` sao os pontos ABSOLUTOS do monsters_catalog (o salao tem o mesmo centro do rift_heart)")]
    d.flush()
    return info


# ----------------------------------------------------------------------------------------------------------------
# rift_hive (Ato IV): a colmeia. Paredes altas de casca, costelas e casulos de quitina, veias no chão, bolsas âmbar.
# ----------------------------------------------------------------------------------------------------------------
QUEEN_NODES = [(21.47, -44.07), (6.57, -31.03), (-6.47, -45.93), (8.43, -58.97)]       # ABSOLUTOS (monsters_catalog, `abs`): dg_brood
MOTHER_SYNAPSES = [(8.0, 0.0), (-8.0, 0.0)]                             # = hive_core boss_hint - pos da Mãe-Ninho (0, -72)
MOTHER_NODES = [(9.9, 9.9), (-9.9, 9.9), (-9.9, -9.9), (9.9, -9.9)]
MOTHER_HOME = (0.0, -72.0)                                              # casa da Mãe-Ninho no hive_core (os pontos dela no catálogo são `abs`)


def hive(z, rooms, edges, ctx):
    d, h, T = begin(z, rooms, edges, 1501)
    rnd = d.rnd
    info = common(z, d, h, T, rooms, ctx, af.CHITIN_D, af.CHITIN, (0.3, 0.31, 0.24))
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * 0.7), "musgo", 0.06, 1.0, 2.4)
        hv.veins(d, room["pos"], room["r"], T[name][1], 7 if room["r"] < 16 else 10, r0=0.24 if room["r"] < 16 else 0.3)
        hv._wall_ribs(d, h, name, room, 1.2, 3.4 if room["r"] >= 16 else 3.0)
        hv._wall_cocoons(d, h, name, room, 0.8)

    def side(q, ang):
        k = rnd.random()
        if k < 0.45:
            hv.sac_stalk(d, q, rnd.uniform(1.9, 2.5), rnd.uniform(0, 360))
        elif k < 0.75:
            af.cocoon(d, q, rnd.uniform(0.7, 1.1), sac=rnd.random() < 0.4, lean=rnd.uniform(-10, 10))
        else:
            af.rib(d, q, math.degrees(-ang) + 90.0, rnd.uniform(1.8, 2.6), 1.6)
    h.corridor(side, every=3.0)
    cx, cy = rooms["entrada"]["pos"]
    for s in (-1, 1):
        hv.sac_stalk(d, (cx + s * 5.2, cy + 3.4), 2.6, 90.0 + s * 60.0, s=1.3)
        af.cocoons(d, (cx + s * 6.2, cy - 3.2), 3, 1.0)
    nodes = []
    far = lambda name: th._far_angles(h, name, 3, 15.0, 80.0)
    # ---- viveiro: posturas de ovos em volta; um nó ----
    for j, (p, a) in enumerate(h.rim("viveiro", 9, 0.7, 0.82, 0.5)):
        if h.put(p, 1.5):
            hv.egg_clutch(d, p, rnd.randint(4, 6), rnd.uniform(0.9, 1.2))
            d.reserve(p[0], p[1], 1.4)
    nodes.append(hv._node(z, d, "viveiro", rooms["viveiro"], far("viveiro")[0] + 60.0, 0.3, T["viveiro"]))
    hv._lights(d, h, "viveiro", rooms["viveiro"], 5)
    # ---- casulos: cachos de casulos, raízes em estrela no miolo e uma poça de ácido junto da parede; um nó ----
    x, y = rooms["casulos"]["pos"]
    af.roots(d, (x, y), 7, 5.5, 0.26)
    k = 0
    for j, (p, a) in enumerate(h.rim("casulos", 9, 0.72, 0.82, 0.5)):
        if not h.put(p, 2.2):
            continue
        if k == 0:
            hv.acid(z, d, "acido_casulos", p, 1.7, y=hv.Y_ACID)
            k += 1
        else:
            af.cocoons(d, p, rnd.randint(3, 5), 1.2, 1.1)
            d.solid(p[0], p[1], 2.4, 2.4, 1.4)
    nodes.append(hv._node(z, d, "casulos", rooms["casulos"], far("casulos")[0] + 60.0, 0.34, T["casulos"]))
    hv._lights(d, h, "casulos", rooms["casulos"], 4)
    # ---- sinapse: pétalas de quitina na parede, corais de bolsas no anel; dois nós ----
    for j, (p, a) in enumerate(h.rim("sinapse", 16, 0.99, 1.04, 0.42)):
        hv.plate(d, p, a, rnd.uniform(2.2, 3.2), j)
    for j, (p, a) in enumerate(h.rim("sinapse", 7, 0.76, 0.84, 0.5)):
        if h.put(p, 1.2):
            for i in range(3):
                hv.sac_stalk(d, P(p, 0.5, 120.0 * i + j * 20.0), rnd.uniform(1.6, 2.8), 120.0 * i + j * 20.0, s=1.3)
            d.solid(p[0], p[1], 1.6, 1.6, 2.0)
    fa = far("sinapse")
    nodes.append(hv._node(z, d, "sinapse", rooms["sinapse"], fa[0] + 60.0, 0.3, T["sinapse"]))
    nodes.append(hv._node(z, d, "sinapse", rooms["sinapse"], fa[0] + 240.0, 0.3, T["sinapse"]))
    # ---- câmara da Rainha-Ninhada: pousos dos 4 nós (pontos absolutos do catálogo), leito de casulos no fundo ----
    room = rooms["camara"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("camara", T["camara"], (0.5, 0.8), y=hv.RING_Y, w=0.3)
    pads(d, T["camara"], QUEEN_NODES, 2.4, "pouso_no")
    back = math.degrees(opposite(h, "camara"))
    for k in range(7):
        q = P((x, y), r * 0.93, back - 36.0 + 12.0 * k)
        af.cocoons(d, q, 3, 1.0, 1.2)
    hv._lights(d, h, "camara", room, 8)
    # ---- o Ninho (Mãe-Ninho): costelas altas, pousos das 2 sinapses e dos 4 nós de câmara ----
    room = rooms["ninho"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("ninho", T["ninho"], (0.34, 0.6, 0.84), y=hv.RING_Y, w=0.3)
    syn, cn = rel(room, MOTHER_SYNAPSES), rel(room, MOTHER_NODES)
    pads(d, T["ninho"], syn, 1.8, "pouso_no")
    pads(d, T["ninho"], cn, 2.4, "pouso_no")
    for j, (p, a) in enumerate(h.rim("ninho", 22, 0.98, 1.03, 0.4)):
        af.rib(d, p, hv.inward((x, y), p), rnd.uniform(3.4, 4.6), rnd.uniform(2.0, 2.8), color=af.CHITIN if j % 2 else af.CHITIN_D, r0=0.3)
    hv._lights(d, h, "ninho", room, 9)
    hv._creep_hint(z, rooms, nodes, boss_room="camara", guardian_room="ninho")
    shift = [round(room["pos"][0] - MOTHER_HOME[0], 2), round(room["pos"][1] - MOTHER_HOME[1], 2)]
    z.data["boss_hint"] = [
        boss_hint(rooms["camara"], corner_nodes=[tuple(q) for q in QUEEN_NODES], node_id="hive_node", creep_on_phase=2,
                  note="Rainha-Ninhada: `corner_nodes` sao os pontos ABSOLUTOS do monsters_catalog (a camara tem o mesmo centro do dg_brood)"),
        boss_hint(rooms["ninho"], synapses=syn, corner_nodes=cn, abs_shift=shift, node_id="hive_node", synapse_id="grand_synapse_b3",
                  note="Mae-Ninho: os pontos dela no monsters_catalog sao ABSOLUTOS do hive_core (casa em 0, -72): nesta Fenda some `abs_shift` a cada um (= `synapses`/`corner_nodes` daqui)")]
    d.flush()
    return info


# ----------------------------------------------------------------------------------------------------------------
# rift_votive (Ato V): a arena votiva. Areia de cinza, pilastras de pedra e bronze, grades, braseiros, estandartes.
# ----------------------------------------------------------------------------------------------------------------
HEADSMAN_GATES = [(-10.54, -12.04), (10.54, 12.04)]                     # = MonstersCatalog.ACT5_HEADSMAN_GATES (relativos)
CHAMPION_BRAZIERS = [(8.49, 8.49), (-8.49, 8.49), (-8.49, -8.49), (8.49, -8.49)]       # = MonstersCatalog.ACT5_BRAZIERS (relativos)


def votive(z, rooms, edges, ctx):
    d, h, T = begin(z, rooms, edges, 1601)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    info = common(z, d, h, T, rooms, ctx, th.STONE_D, th.STONE, rock)
    for name, room in rooms.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if room["role"] in ("boss", "guardian") else 0.9)), "areia", 0.06, 0.8, 2.0)
        for j, (p, a) in enumerate(th.wall_pts(h, name, int(room["r"] * 0.9))):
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
    h.corridor(side, every=2.8)
    cx, cy = rooms["entrada"]["pos"]
    for s in (-1, 1):
        th.brazier_post(d, (cx + s * 5.2, cy + 3.4), 1.6, 1.1)
        d.flag((cx + s * 6.4, cy - 3.0), a5.VOTIVE_RUST, h=4.6, rot=90.0, tatter=True, w=1.1, drop=2.0, pole=a5.IRON_D)
    # ---- celas: jaulas em volta, na parede ----
    for j, (p, a) in enumerate(h.rim("celas", 10, 0.84, 0.86, 0.55)):
        if h.put(p, 2.0):
            th._cell(z, d, p, a, j)
    th._lights(d, h, "celas", rooms["celas"], 5, 0.58, 0.64)
    # ---- altares: em volta de cada pouso de objeto, o chão de um altar (fuligem, lâminas fincadas, escudos); estandartes ----
    room = rooms["altares"]
    k = 0
    for q, name in zip(info["objects"], info["object_halls"]):
        if name == "altares":
            th.altar_ground(d, tuple(q), room["floor"], k0=k)
            k += 1
    for j, (p, a) in enumerate(h.rim("altares", 8, 0.97, 0.99, 0.5)):
        th.banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH)
    th.stands(z, d, h, "altares", room, rows=((0.86, 0.6),))
    th._lights(d, h, "altares", room, 4, 0.7, 0.74)
    # ---- braseiros: roda de braseiros grandes, cavaletes de armas e escudos empilhados na parede ----
    room = rooms["braseiros"]
    x, y = room["pos"]
    d.arc("braseiros", T["braseiros"][1], (x, y), room["r"] * 0.3, 0.0, math.tau, 0.3, a3.RING_Y, 0.1, 1.2)
    for k in range(6):
        p = P((x, y), room["r"] * 0.3, 60.0 * k + 30.0)
        if h.put(p, 0.8):
            th.brazier_post(d, p, 1.3, 1.5)
            d.solid(p[0], p[1], 1.3, 1.3, 2.0)
    for j, (p, a) in enumerate(h.rim("braseiros", 10, 0.8, 0.86, 0.5)):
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
    # ---- arena do Lanista: arquibancada na parede, anéis e o aro do Desafio em tons da areia, os 2 portões de grade ----
    room = rooms["arena"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("arena", T["arena"], (0.5, 0.8), y=a3.RING_Y, w=0.28)
    d.arc("desafio", T["arena"][1], (x, y), 6.0, 0.0, math.tau, 0.3, Y_PAD, 0.1, 1.2)
    th.stands(z, d, h, "arena", room, rows=((0.93, 0.6), (0.99, 1.2)), gap=0.42, solid=False)
    gates = rel(room, HEADSMAN_GATES)
    pads(d, T["arena"], gates, 1.6)
    for q in gates:
        ang = math.atan2(q[1] - y, q[0] - x)
        th.grate(d, P((x, y), r * 0.97, math.degrees(ang)), wtang(ang), 3.4, 2.6)
    th._lights(d, h, "arena", room, 8, 0.9, 0.92)
    for j, (p, a) in enumerate(h.rim("arena", 10, 1.02, 1.04, 0.5)):
        th.banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH, h=5.2)
    # ---- Glória Sem Fim (Campeão Eterno): arquibancada, os 4 pousos dos Braseiros da Aliança, a coroa de lâminas no fundo ----
    room = rooms["gloria"]
    x, y = room["pos"]
    r = room["r"]
    h.rings("gloria", T["gloria"], (0.32, 0.58, 0.82), y=a3.RING_Y, w=0.28)
    th.stands(z, d, h, "gloria", room, rows=((0.93, 0.6), (0.99, 1.2)), gap=0.42, solid=False)
    braz = rel(room, CHAMPION_BRAZIERS)
    pads(d, T["gloria"], braz, 3.5)
    back = math.degrees(opposite(h, "gloria"))
    for k in range(5):
        q = P((x, y), r * 1.02, back - 32.0 + 16.0 * k)
        th.broken_blade(d, "coroa", q, 5.0 + 1.6 * (2 - abs(k - 2)), 8.0, back + 180.0, 1.2)
    th._lights(d, h, "gloria", room, 8, 0.9, 0.92)
    for j, (p, a) in enumerate(h.rim("gloria", 10, 1.02, 1.04, 0.5)):
        th.banner(d, p, a, a5.VOTIVE_RUST if j % 2 else a5.VOTIVE_CLOTH, h=5.2)
    z.data["boss_hint"] = [
        boss_hint(rooms["arena"], headsman_gates=gates, challenge_ring={"pos": [x, y], "r": 6.0}, tribute_arena=True,
                  note="Lanista: Carrascos nos `headsman_gates` (ACT5_HEADSMAN_GATES, relativos)"),
        boss_hint(rooms["gloria"], braziers=braz, brazier_r=3.5, brazier_id="alliance_brazier", tribute_arena=True,
                  note="Campeao Eterno: Braseiros da Alianca em `braziers` (ACT5_BRAZIERS, relativos)")]
    z.data["boss_hint"][0]["challenge_ring"]["pos"] = [rooms["arena"]["pos"][0], rooms["arena"]["pos"][1]]
    th._finish(z, d)
    return info


DRESS = {"rift_velthar": velthar, "rift_kharzun": kharzun, "rift_lumeria": lumeria, "rift_hive": hive, "rift_votive": votive}
