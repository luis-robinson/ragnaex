"""Peças e acabamento das zonas do Ato V, "O Tributo" (GDD design/gdd/ato5-tributo-55-60.md). Tudo em lote pelo `Dress`
(célula de 36 m, cor no vértice); a sim só recebe colisores ocultos, e só dos lotes neutros (lote com `tag` nunca colide:
o JSON da zona sai igual em qualquer estágio).

Paleta (D15): bronze escurecido, latão fosco, cinza de brasa, ferrugem seca. O chão é CINZA; o que é pintado no chão usa
tons do PRÓPRIO chão (`act2_dress.floor_tone_colors`). Vermelho saturado é dos avisos de golpe (`FxManager.DANGER*`): nenhum
material de chão ou `glow_*` com matiz 345-15 graus e saturação > 0,6 (AC5-24; `red_conflicts` confere no fim do build).
A aliança lê como LONA CLARA e madeira, com as cinco cores dos povos em pano (nunca no chão):
  Aurora azul · elfos verde · clãs livres de Kharzun laranja queimado · Lumeria lilás · Semeadura amarelo-trigo.
Originalidade (AC5-18): nada de caveira sobre X, estrela de 8 pontas, coleira de latão. Aqui não há símbolo do deus.

Acampamento da Concórdia (build_concordia.py): `palisade`, `watch_post`, `mast`, `council_table`, `people_tent`,
`stake_line`, `banner_graveyard`, `alliance_well`, `chronicler_tent`, `field_hospital`, `five_banner_stone`.
"""
import colorsys
import math

from mathutils import Vector

import act2_dress
import town_dress
import zone_lib
from act4_dress import H, facing, loc, tang
from dress import Dress
from zone_lib import along

ASH = (0.55, 0.54, 0.52)                 # chão do vale de cinza (sugestão de MapDef.ground_color)
ASH_D = (0.44, 0.43, 0.42)               # terra pisada em volta do acampamento / berma da Linha
CAMP_FLOOR = (0.75, 0.69, 0.57)          # chão batido do acampamento (claro: a ilha de lona)
PLAZA = (0.84, 0.79, 0.67)
CANVAS, CANVAS_D = (0.93, 0.89, 0.78), (0.82, 0.77, 0.66)
WOOD, WOOD_D = (0.56, 0.43, 0.29), (0.4, 0.3, 0.22)
STAKE, STAKE_TIP = (0.54, 0.42, 0.29), (0.8, 0.68, 0.48)
STONE, STONE_D = (0.68, 0.66, 0.62), (0.52, 0.51, 0.49)
BRONZE = (0.56, 0.42, 0.24)              # bronze escurecido (ferragens, aro do mastro)
BRASS = (0.74, 0.62, 0.36)               # latão fosco
SPROUT, SPROUT_L = (0.5, 0.68, 0.36), (0.64, 0.76, 0.42)
# os cinco povos da aliança: (id, cor da bandeira)
PEOPLES = (("aurora", (0.3, 0.42, 0.72)), ("elfos", (0.36, 0.62, 0.42)), ("kharzun", (0.82, 0.48, 0.2)),
           ("lumeria", (0.62, 0.5, 0.8)), ("semeadura", (0.88, 0.76, 0.36)))
PEOPLE_COL = dict(PEOPLES)

# Pilha de planos do chão da Concórdia (mm): sem biomassa neste mapa (o hub nunca tem Tributo nem enxame).
Y_MOTTLE = 0.0008          # 0,8 / 1,6 / 2,4: manchas do vale
Y_WORN = 0.0032            # anel de terra pisada em volta do acampamento
Y_BERM = 0.0036            # berma da Linha de Estacas
Y_DITCH = 0.0044           # valeta da Linha
Y_PATCH = 0.0052           # manchas de POI (Zone.patch com y explícito)
Y_CAMP = 0.0060            # chão do acampamento e dos lugares


class OneLot(Dress):
    """Lote de estágio pequeno: tudo numa malha por tipo (não uma por célula de 36 m): o hub cai no canto de 4 células."""

    def _bm(self, g, m, x, z):
        return Dress._bm(self, g, m, 0.0, 0.0)

    def _bm_cloth(self, m, x, z):
        return Dress._bm_cloth(self, m, 0.0, 0.0)


def red_conflicts(dresses, materials):
    """AC5-24: cores de chão (`patch_*`, `pave_*`, estrada) e de brilho (`glow_*`) no vermelho saturado. Devolve a lista."""
    bad = []

    def test(name, col):
        if not name.startswith(("patch_", "pave_", "glow_", "road", "street")):
            return
        h, s, _v = colorsys.rgb_to_hsv(*col[:3])
        if (h * 360.0 >= 345.0 or h * 360.0 <= 15.0) and s > 0.6:
            bad.append((name, tuple(round(k, 2) for k in col[:3])))
    for d in dresses:
        for name, col in d.colors.items():
            test(name, col)
    for name, m in materials.items():
        test(name, tuple(m.diffuse_color[:3]))
    return bad


def _muted(col, k=0.45):
    """Cor de pano surrado: puxada para o cinza de cinza (bandeiras do cemitério)."""
    g = sum(col) / 3.0
    return tuple(round(c * (1.0 - k) + (g * 0.6 + 0.3) * k, 3) for c in col)


# ---------------------------------------------------------------------------------------------------------------
# o Acampamento: paliçada + anel de carroças
# ---------------------------------------------------------------------------------------------------------------
def palisade(z, d, c, r, gates, towers=(), h=3.0, seg_len=2.6):
    """Paliçada de troncos afiados (lote + um colisor por trecho) com o anel de carroças de lona encostado por dentro
    (a 2,2 m; colisor próprio, sem fresta até a paliçada). Vão em cada portão (grau, meia-largura m), ladeado por dois
    esteios altos com travessa e flâmulas de lona. `towers` = graus onde uma torre de vigia toma o lugar da carroça."""
    wood, tip, dark = d.m("pal_tronco", STAKE), d.m("pal_ponta", STAKE_TIP), d.m("pal_tronco_esc", WOOD_D)
    rope = d.m("corda", (0.78, 0.7, 0.5))
    n = max(24, int(math.tau * r / seg_len))
    seg = math.tau * r / n
    for i in range(n):
        am = math.tau * (i + 0.5) / n
        if any(zone_lib.angdiff(am, math.radians(g)) * r < hw + seg * 0.5 for g, hw in gates):
            continue
        ca, sa = math.cos(am), math.sin(am)
        p = (c[0] + ca * r, c[1] + sa * r)
        rot = along(-sa, ca)
        for k in (-0.34, 0.0, 0.34):                          # três troncos por trecho, alturas desencontradas
            q = (p[0] - sa * seg * k, p[1] + ca * seg * k)
            hh = h + 0.35 * ((i * 5 + int(k * 3) + 1) % 3)
            d.cyl("pal", wood if (i + int(k * 3)) % 4 else dark, q, 0.36, 0.32, hh, 0.0, 6)
            d.cyl("pal", tip, q, 0.32, 0.0, 0.62, hh, 6)
        d.box("pal", dark, (p[0] - ca * 0.34, p[1] - sa * 0.34), (seg + 0.1, 0.16, 0.14), rot, h * 0.62)     # travessa por dentro
        d.box("pal", rope, (p[0] + ca * 0.36, p[1] + sa * 0.36), (seg + 0.1, 0.1, 0.06), rot, h * 0.78)      # amarra por fora
        if i % 4 == 0:                                        # escora inclinada por dentro
            d.cyl("pal", dark, (p[0] - ca * 1.3, p[1] - sa * 1.3), 0.1, 0.09, 2.5, 0.0, 5, rot, tilt=(-30, 0))
        z.ob("wall", p[0], p[1], (seg + 0.1, h, 1.2), rot, visible=False)
    # carroças de lona em roda (a "muralha" de dentro): na tangente, com caixotes fechando os vãos
    rw = r - 2.2
    nw = int(math.tau * rw / 5.3)
    canv = (CANVAS, CANVAS_D, (0.9, 0.86, 0.74))
    k = 0
    for i in range(nw):
        a = 360.0 * (i + 0.5) / nw
        am = math.radians(a)
        if any(zone_lib.angdiff(am, math.radians(g)) * rw < hw + 3.4 for g, hw in gates):
            continue
        if any(zone_lib.angdiff(am, math.radians(t)) * rw < 3.6 for t in towers):
            continue
        p = H(rw, a, c)
        town_dress.wagon(d, p, tang(a), canv[k % 3], g="pal_carroca")
        z.ob("wall", *H(r - 1.8, a, c), (3.5, 2.2, 2.6), tang(a), visible=False)
        q = H(rw + 0.1, a + 180.0 / nw, c)                    # o vão até a carroça seguinte
        if k % 3 == 0:
            d.crate(q, 0.9, a, 0.0, "pal_carroca")
            d.crate(H(rw - 0.3, a + 180.0 / nw + 1.4, c), 0.7, a + 30.0, 0.0, "pal_carroca")
        elif k % 3 == 1:
            d.barrel(q, 1.05, 0.0, "pal_carroca")
            d.sack(H(rw - 0.5, a + 180.0 / nw - 1.2, c), 0.9, "pal_carroca")
        else:
            d.spikes(q, tang(a + 180.0 / nw), 1.9, g="pal_carroca", color=WOOD_D)
        k += 1
    for t in towers:
        watch_post(z, d, H(r - 2.6, t, c))
    # portões: dois esteios de tronco grosso, travessa alta e duas flâmulas de lona clara (de cima: um "H" claro)
    pen = d.m("pano_portao", CANVAS)
    for g, hw in gates:
        da = math.degrees((hw + 0.9) / r)
        for s in (-1, 1):
            q = H(r, g + s * da, c)
            d.cyl("pal", dark, q, 0.62, 0.52, 4.6, 0.0, 7)
            d.cyl("pal", tip, q, 0.5, 0.0, 0.8, 4.6, 7)
            d.cyl("pal", d.m("pal_ferragem", BRONZE), q, 0.6, 0.6, 0.18, 3.2, 7, cap=False)
            d.torch(H(r - 1.5, g + s * (da + math.degrees(0.4 / r)), c), 2.4, g="pal")
            d.cloth("pal", pen, H(r + 0.6, g + s * da, c), 0.9, 1.7, -g + 90.0 * s, 2.5, 0.0, "swallow", None)
            z.ob("pillar", q[0], q[1], (1.4, 4.6, 1.4), visible=False)
        d.box("pal", dark, H(r, g, c), (2 * hw + 2.4, 0.3, 0.34), tang(g), 4.25)


def watch_post(z, d, c, h=4.6):
    """Torre de vigia de madeira na paliçada (peça alta: translúcida na frente do boneco), teto de lona."""
    d.tall(c)
    w, w2 = d.m("pal_tronco_esc", WOOD_D), d.m("torre_tabua", WOOD)
    for dx in (-1.1, 1.1):
        for dz in (-1.1, 1.1):
            d.cyl("torre", w, (c[0] + dx, c[1] + dz), 0.17, 0.15, h + 2.0, 0.0, 5)
    d.box("torre", w2, c, (2.9, 0.2, 2.9), 0.0, h)
    for k in range(4):
        q = act2_dress.P(c, 1.4, k * 90.0)
        d.box("torre", w, q, (0.12, 0.8, 2.9), k * 90.0, h + 0.2)
    d.cyl("torre", d.m("torre_lona", CANVAS), c, 2.3, 0.12, 1.3, h + 2.0, 4, 45.0)
    for yy in (1.5, 3.2):
        d.tube("torre", w, [(c[0] - 1.1, yy - 1.0, c[1] + 1.1), (c[0] + 1.1, yy + 1.0, c[1] + 1.1)], 0.05, 0.05, 4)
        d.tube("torre", w, [(c[0] + 1.1, yy - 1.0, c[1] - 1.1), (c[0] - 1.1, yy + 1.0, c[1] - 1.1)], 0.05, 0.05, 4)
    d.tall()
    z.ob("pillar", c[0], c[1], (2.6, h + 3.0, 2.6), visible=False)


def mast(z, d, c):
    """Marco: o Mastro das Cinco Bandeiras (16 m). Um tronco só sobre um tambor de pedra, cinco vergas em estrela de
    cinco com um estandarte comprido por povo, o aro de bronze no topo e, embaixo, a roda de cinco toldos (um por cor):
    de cima lê como um cata-vento de cinco cores na ilha de lona. Peça alta (`det_alto`)."""
    d.cyl("mastro", d.m("mastro_calcada", (0.76, 0.73, 0.66)), c, 4.9, 4.7, 0.1, 0.0, 15)        # calçada (lê de cima)
    st, std = d.m("mastro_pedra", STONE), d.m("mastro_pedra_esc", STONE_D)
    d.cyl("mastro", std, c, 2.3, 2.15, 0.45, 0.1, 10)
    d.cyl("mastro", st, c, 1.8, 1.7, 0.5, 0.55, 10)
    d.tall(c)
    wood, dark = d.m("mastro_tronco", WOOD), d.m("pal_tronco_esc", WOOD_D)
    bronze, brass = d.m("mastro_bronze", BRONZE), d.m("mastro_latao", BRASS)
    d.cyl("mastro", wood, c, 0.5, 0.3, 14.2, 1.05, 8)
    for yy in (1.3, 4.2, 9.2, 13.2):
        d.cyl("mastro", bronze, c, 0.56 - yy * 0.014, 0.56 - yy * 0.014, 0.24, yy, 8, cap=False)
    # o aro do topo: anel de latão deitado sobre cinco hastes + ponta
    d.cyl("mastro", brass, c, 0.95, 0.95, 0.16, 15.0, 10, cap=False)
    d.cyl("mastro", brass, c, 0.16, 0.0, 0.9, 15.25, 5)
    for k, (pid, col) in enumerate(PEOPLES):
        a = 72.0 * k - 90.0
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.box("mastro", dark, H(1.55, a, c), (3.1, 0.14, 0.14), -a, 13.5)            # verga
        d.tube("mastro", brass, [(c[0], 15.1, c[1]), (c[0] + ca * 0.95, 15.1, c[1] + sa * 0.95)], 0.04, 0.04, 4)
        d.tube("mastro", d.m("corda", (0.78, 0.7, 0.5)), [(c[0] + ca * 3.0, 13.6, c[1] + sa * 3.0), (c[0] + ca * 0.3, 15.0, c[1] + sa * 0.3)], 0.03, 0.03, 3)
        cm = d.m("pano_povo_" + pid, col)
        hem = d.m("pano_povo_%s_barra" % pid, tuple(k2 * 0.8 for k2 in col))
        d.cloth("mastro", cm, c, 2.3, 5.0, -a, 8.5, 0.7, "swallow", hem)            # estandarte comprido (8,5 a 13,5 m)
        # a roda de toldos: um gomo inclinado por povo (2,9 m no beiral, 4,1 m no mastro), esteio no beiral
        a0, a1 = math.radians(a - 33.0), math.radians(a + 33.0)
        f = lambda rr, ang, up: Vector((c[0] + math.cos(ang) * rr, -(c[1] + math.sin(ang) * rr), up))
        town_dress._slab(d, "mastro", cm, c, [f(0.7, a0, 4.1), f(0.7, a1, 4.1), f(4.2, a1, 2.9), f(4.2, a0, 2.9)], 0.06)
        town_dress._slab(d, "mastro", hem, c, [f(4.2, a0, 2.86), f(4.2, a1, 2.86), f(4.35, a1, 2.5), f(4.35, a0, 2.5)], 0.05)
        d.cyl("mastro", dark, H(4.1, a + 36.0, c), 0.09, 0.08, 3.0, 0.0, 5)
        d.tube("mastro", dark, [(c[0] + math.cos(math.radians(a + 36.0)) * 4.1, 3.0, c[1] + math.sin(math.radians(a + 36.0)) * 4.1),
                               (c[0] + math.cos(math.radians(a + 36.0)) * 0.6, 4.2, c[1] + math.sin(math.radians(a + 36.0)) * 0.6)], 0.05, 0.05, 4)
    d.tall()
    for k, (pid, col) in enumerate(PEOPLES):                  # cinco escudos encostados no tambor (leem na câmera do jogo)
        a = 72.0 * k - 54.0
        q = H(2.45, a, c)
        d.cyl("mastro", d.m("escudo_povo_" + pid, col), q, 0.5, 0.5, 0.09, 0.62, 8, facing(math.cos(math.radians(a)), math.sin(math.radians(a))), tilt=(68, 0))
        d.cyl("mastro", brass, q, 0.14, 0.05, 0.12, 0.64, 6, facing(math.cos(math.radians(a)), math.sin(math.radians(a))), tilt=(68, 0))
    z.ob("pillar", c[0], c[1], (4.4, 16.0, 4.4), visible=False)


def council_table(z, d, c):
    """Centro da praça: a Mesa da Concórdia. Mesa redonda de tábuas com o mapa de Ferrúndia em lona, cinco tamboretes com
    a cor de cada povo e o punhal de cada um cravado na borda. Baixa (1,3 m): não tapa ninguém."""
    wood, dark = d.m("mesa_tabua", WOOD), d.m("pal_tronco_esc", WOOD_D)
    d.cyl("mesa", dark, c, 0.5, 0.7, 0.8, 0.0, 8)
    d.cyl("mesa", wood, c, 2.0, 2.0, 0.16, 0.8, 10, 18.0)
    d.cyl("mesa", d.m("mesa_mapa", CANVAS), c, 1.5, 1.5, 0.03, 0.96, 10, 18.0)
    d.box("mesa", d.m("mesa_mapa_tinta", (0.5, 0.46, 0.4)), (c[0] + 0.2, c[1] - 0.1), (1.3, 0.035, 0.5), 25.0, 0.96)
    d.box("mesa", d.m("mesa_mapa_tinta", (0.5, 0.46, 0.4)), (c[0] - 0.3, c[1] + 0.4), (0.7, 0.035, 0.34), -40.0, 0.96)
    brass = d.m("mastro_latao", BRASS)
    for k, (pid, col) in enumerate(PEOPLES):
        a = 72.0 * k - 90.0
        q = H(2.9, a, c)
        d.cyl("mesa", dark, q, 0.34, 0.3, 0.5, 0.0, 6)
        d.cyl("mesa", d.m("escudo_povo_" + pid, col), q, 0.4, 0.4, 0.08, 0.5, 8)
        e = H(1.75, a, c)                                     # o punhal na borda, inclinado para o centro
        d.cyl("mesa", brass, e, 0.035, 0.02, 0.42, 0.94, 4, facing(math.cos(math.radians(a)), math.sin(math.radians(a))), tilt=(18, 0))
    z.ob("pillar", c[0], c[1], (4.2, 1.3, 4.2), visible=False)


def tent_site(z, c):
    """Chão reservado para a tenda de um povo: um colisor só, do lote neutro (vale em S0 com o estoque e em S1 com a tenda)."""
    z.ob("pillar", c[0], c[1], (3.8, 2.6, 3.8), visible=False)


def people_tent(d, pid, c, rot):
    """A tenda de um povo da aliança (lote de estágio `s1_povos`: só visual). `rot` = a porta olha para lá (facing)."""
    col = PEOPLE_COL[pid]
    a = math.radians(rot)
    front = (-math.sin(a), -math.cos(a))                      # +yb local
    side = (math.cos(a), -math.sin(a))
    at = lambda x, yb: (c[0] + side[0] * x + front[0] * yb, c[1] + side[1] * x + front[1] * yb)
    g = "tenda"
    if pid == "aurora":
        d.tent_aurora(c, rot, 1.25, color=CANVAS, trim=col)
        d.weapon_rack(at(3.2, 1.0), rot + 90.0, g)
    elif pid == "elfos":
        # pavilhão élfico: esguio, dois telhados em degrau (pagode), lona verde-água com barra verde-folha
        cm, tm = d.m("lona_elfo", (0.82, 0.88, 0.76)), d.m("lona_elfo_barra", col)
        silver = d.m("lona_elfo_prata", (0.82, 0.86, 0.86))
        d.cyl(g, cm, c, 1.7, 1.6, 1.3, 0.0, 6, rot, cap=False)
        d.cyl(g, tm, c, 2.25, 1.5, 0.5, 1.2, 6, rot, cap=False)
        d.cyl(g, cm, c, 1.5, 0.9, 1.1, 1.7, 6, rot)
        d.cyl(g, tm, c, 1.3, 0.8, 0.4, 2.7, 6, rot, cap=False)
        d.cyl(g, cm, c, 0.8, 0.0, 1.7, 3.1, 6, rot)
        d.cyl(g, silver, c, 0.05, 0.03, 1.0, 4.6, 4)
        d.cyl(g, silver, c, 0.2, 0.0, 0.3, 5.5, 4)
        d.box(g, d.m("tenda_boca", (0.12, 0.1, 0.1)), at(0.0, 1.5), (0.8, 1.15, 0.14), rot, 0.0)
        for s in (-1, 1):                                     # dois vasos com muda (a floresta veio junto)
            q = at(s * 1.5, 2.1)
            d.cyl(g, d.m("vaso_barro", (0.62, 0.5, 0.4)), q, 0.26, 0.34, 0.45, 0.0, 6)
            d.cyl(g, d.m("muda_elfa", (0.4, 0.62, 0.42)), q, 0.36, 0.0, 1.1, 0.45, 5)
    elif pid == "kharzun":
        d.tent_hide(c, rot, 1.2, color=(0.62, 0.48, 0.36), trim=col)
        d.drum(at(2.6, 1.6), 0.6, g, color=col)
        d.weapon_rack(at(-3.0, 0.8), rot + 90.0, g)
    elif pid == "lumeria":
        # pavilhão redondo de porcelana: saia branca, sanefa lilás em bicos, coifa lilás e dois lampiões de papel
        cm, tm = d.m("lona_lum", (0.95, 0.93, 0.9)), d.m("lona_lum_barra", col)
        gold = d.m("lona_lum_ouro", (0.9, 0.8, 0.5))
        d.cyl(g, cm, c, 1.9, 1.9, 1.5, 0.0, 10, rot, cap=False)
        d.cyl(g, tm, c, 2.2, 1.9, 0.36, 1.4, 10, rot, cap=False)
        d.cyl(g, cm, c, 2.0, 0.2, 1.5, 1.7, 10, rot)
        d.cyl(g, tm, c, 0.8, 0.16, 0.6, 2.75, 10, rot)
        d.cyl(g, gold, c, 0.14, 0.0, 0.5, 3.3, 5)
        for k in range(10):
            q = H(2.12, 36.0 * k + 18.0, c)
            d.cyl(g, tm, q, 0.26, 0.0, 0.42, 1.42, 3, 0.0, tilt=(180, 0))
        d.box(g, d.m("tenda_boca", (0.12, 0.1, 0.1)), at(0.0, 1.82), (0.9, 1.25, 0.14), rot, 0.0)
        for s in (-1, 1):
            q = at(s * 1.7, 2.5)
            d.cyl(g, d.m("tenda_vara", (0.36, 0.28, 0.2)), q, 0.05, 0.04, 2.3, 0.0, 4)
            d.cyl(g, d.m("lampiao_papel", (0.97, 0.88, 0.66)), q, 0.24, 0.24, 0.42, 1.9, 6)
            d.cyl(g, gold, q, 0.26, 0.26, 0.05, 2.32, 6)
    else:
        # semeadura: barraca de duas águas de lona cor de palha, faixa amarelo-trigo, sacas e feixes
        cm = d.m("lona_sem", (0.86, 0.8, 0.62))
        town_dress.gable(d, g, d.m("barraca_boca", (0.2, 0.17, 0.16)), cm, c, 3.8, 3.0, 0.14, 2.3, rot + 90.0, over=0.5)
        d.box(g, d.m("lona_sem_faixa", col), c, (4.9, 0.07, 0.7), rot + 90.0, 2.3)            # cumeeira amarelo-trigo
        for sx in (-1, 1):
            d.cyl(g, d.m("tenda_vara", (0.36, 0.28, 0.2)), at(0.0, sx * 2.4), 0.06, 0.05, 2.5, 0.0, 4)
        d.hay(at(2.6, 1.0), 0.6, g)
        d.hay(at(2.9, -0.4), 0.5, g)
        d.sack(at(-2.5, 1.2), 1.0, g, color=(0.82, 0.74, 0.5))
        d.sack(at(-2.8, 0.3), 0.9, g, color=(0.78, 0.7, 0.5))
    # tapete na porta em tom de lona (a cor do povo fica no pano em pé, nunca no chão) e o estandarte do povo
    d.box(g, d.m("esteira_porta", (0.78, 0.72, 0.6)), at(0.0, 3.0), (2.0, 0.03, 1.3), rot, 0.02)
    d.flag(at(-2.6, 2.6), col, h=5.2, rot=rot + 90.0, tatter=False, w=1.2, drop=2.0, pole=(0.5, 0.4, 0.3))


def stockpile(d, c, rot, k=0):
    """S0, no chão de uma tenda de povo: o estoque do cerco (estacas por afiar, caixotes, barris) à espera de quem vem."""
    if k % 2 == 0:
        d.woodpile(c, rot, 3, 2.8, color=STAKE)
        d.crate(loc(c, rot, 0.4, 1.7), 0.9, rot + 12.0, 0.0, "estoque")
    else:
        d.cargo(c, 5, 1.3, g="estoque")
        d.woodpile(loc(c, rot, -0.3, -1.4), rot + 20.0, 2, 2.4, color=STAKE)


# ---------------------------------------------------------------------------------------------------------------
# a Linha de Estacas (o trecho do cerco, ao norte)
# ---------------------------------------------------------------------------------------------------------------
def stake_line(z, dn, d0, d1, c, r, a0, a1, gap=-90.0, gap_half=5.5):
    """Arco de estacas grandes inclinadas para fora, sobre uma berma de terra com valeta, com o vão da estrada em `gap`.
    Só visual (sem colisor: a leva para ali porque é o alvo da rota; jogador e bots cruzam em qualquer ponto).
      dn  neutro: berma e valeta em tons do chão, metade das estacas (trechos de 5), um cavalo de frisa sim, um não,
          dois estrados de vigia.
      d0  `pal_estacas_obra` (até hx5_line): pilhas de estacas por pôr, cavaletes, cordas de marcação, tochas apagadas.
      d1  `pal_estacas_pronta` (hx5_line): a outra metade das estacas, frisa completa, tochas acesas e as flâmulas dos povos.
    Devolve os pontos (dentro da linha) onde ficam os sentinelas."""
    lt, dk = act2_dress.floor_tone_colors(ASH, 0.1)
    berm, ditch = dn.m("patch_linha_berma", tuple(k * 0.9 for k in dk)), dn.m("patch_linha_valeta", tuple(k * 0.68 for k in dk))
    gdeg = math.degrees(gap_half / r)
    posts = []
    j = 0
    for lo, hi in ((a0, gap - gdeg), (gap + gdeg, a1)):
        dn.arc("linha", berm, c, r, math.radians(lo), math.radians(hi), 6.4, y=Y_BERM, wvar=0.3, step=2.0)
        dn.arc("linha", ditch, c, r + 3.0, math.radians(lo), math.radians(hi), 2.2, y=Y_DITCH, wvar=0.25, step=2.0)
        m = int(math.radians(hi - lo) * r / 0.95)
        for i in range(m):                                    # as estacas: 2,6 m, inclinadas 28 graus para fora
            a = lo + (hi - lo) * (i + 0.5) / m
            dd = dn if (i // 5) % 2 == 0 else d1
            q = H(r + 0.4, a, c)
            hh = 2.5 + 0.3 * ((i * 5) % 3)
            dd.cyl("estacada", dd.m("pal_tronco", STAKE), q, 0.2, 0.15, hh, 0.0, 5, tang(a), tilt=(-28, 0))
            tipq = H(r + 0.4 + math.sin(math.radians(28.0)) * hh, a, c)
            dd.cyl("estacada", dd.m("pal_ponta", STAKE_TIP), tipq, 0.15, 0.0, 0.5, math.cos(math.radians(28.0)) * hh, 5, tang(a), tilt=(-28, 0))
            if i % 5 == 2:                                    # travessa baixa por dentro, segurando o trecho
                dd.box("estacada", dd.m("pal_tronco_esc", WOOD_D), H(r - 0.1, a, c), (5.6, 0.14, 0.14), tang(a), 0.7)
        n = int(math.radians(hi - lo) * r / 4.2)
        for i in range(n):
            a = lo + (hi - lo) * (i + 0.5) / n
            rt = tang(a)
            (dn if i % 2 == 0 else d1).spikes(H(r + 5.4, a, c), rt, 3.0, color=WOOD_D)
            pi = H(r - 2.6, a, c)
            if i % 3 == 1:
                d0.cyl("tocha", d0.m("tocha_haste", (0.3, 0.24, 0.2)), pi, 0.09, 0.07, 2.4, 0.0, 5)
                d0.cyl("tocha", d0.m("tocha_copa", (0.22, 0.2, 0.2)), pi, 0.12, 0.26, 0.3, 2.4, 6)
                d1.torch(pi, 2.4)
            if i % 2 == 1:                                    # S0: o trecho por fazer (pilha de estacas, cavalete, corda)
                d0.woodpile(H(r - 3.2, a, c), rt, 3, 2.6, color=STAKE)
                e0, e1 = H(r + 0.4, a - 2.4, c), H(r + 0.4, a + 2.4, c)
                for e in (e0, e1):
                    d0.cyl("obra", d0.m("obra_piquete", WOOD), e, 0.06, 0.05, 1.0, 0.0, 4)
                d0.tube("obra", d0.m("corda", (0.78, 0.7, 0.5)), [(e0[0], 0.9, e0[1]), (e1[0], 0.9, e1[1])], 0.025, 0.025, 3)
            if i % 4 == 2:
                d1.flag(H(r - 1.6, a, c), PEOPLES[j % 5][1], h=4.6, rot=-a, tatter=False, w=1.1, drop=1.7, pole=(0.5, 0.4, 0.3))
                j += 1
            if i % 5 == 2:
                posts.append(H(r - 5.0, a, c))
    plat, dark = dn.m("torre_tabua", WOOD), dn.m("pal_tronco_esc", WOOD_D)
    for s in (-1, 1):                                         # o vão da estrada: frisa em bisel, estrado de vigia e braseiro
        a = gap + s * (gdeg + math.degrees(1.6 / r))
        dn.spikes(H(r + 1.2, a, c), tang(a) + s * 35.0, 3.0, color=WOOD_D)
        p = H(r - 3.0, gap + s * (gdeg + math.degrees(3.4 / r)), c)
        for dx in (-1.0, 1.0):
            for dz in (-0.8, 0.8):
                dn.cyl("estrado", dark, loc(p, tang(a), dx, dz), 0.1, 0.1, 1.5, 0.0, 5)
        dn.box("estrado", plat, p, (2.6, 0.14, 2.0), tang(a), 1.5)
        dn.box("estrado", dark, loc(p, tang(a), 0.0, 0.95), (2.6, 0.7, 0.1), tang(a), 1.64)
        z.ob("pillar", p[0], p[1], (2.6, 2.3, 2.0), tang(a), visible=False)
        b = H(r - 1.2, gap + s * (gdeg - math.degrees(0.6 / r)), c)
        iron = d0.m("braseiro", (0.22, 0.2, 0.2))
        for k in range(3):
            d0.cyl("tocha", iron, H(0.4, 120.0 * k, b), 0.06, 0.06, 0.9, 0.0, 4)
        d0.cyl("tocha", iron, b, 0.4, 0.62, 0.4, 0.8, 8)
        d1.brazier(b, 1.0)
    return posts


# ---------------------------------------------------------------------------------------------------------------
# POIs e lugares
# ---------------------------------------------------------------------------------------------------------------
def banner_graveyard(z, d, c, r=13.0, entry=180.0):
    """Cemitério de Bandeiras (POI leste): cada cova é um montinho de cinza com o estandarte do morto fincado (pano
    surrado nas cinco cores, desbotadas), em fileiras tortas em volta do marco de pedra. De cima: dezenas de pontos de
    cor apagada num chão mais escuro. Só o marco colide."""
    earth = d.m("cova_terra", (0.58, 0.56, 0.53))
    pole = d.m("cova_haste", (0.44, 0.36, 0.28))
    stone = d.m("cova_pedra", STONE_D)
    iron = d.m("ferro", (0.6, 0.62, 0.66))
    k = 0
    for ring, (rr, cnt) in enumerate(((4.6, 7), (7.6, 11), (10.6, 15))):
        for i in range(cnt):
            a = entry + 360.0 * (i + 0.5 * (ring % 2)) / cnt
            if abs((a - entry + 180.0) % 360.0 - 180.0) < (30.0 if ring else 0.0) / (1.0 + 0.4 * ring) + 9.0:
                continue                                      # o corredor da entrada até o marco
            q = H(rr + 0.5 * math.sin(i * 2.3 + ring), a, c)
            rot = tang(a) + 14.0 * math.sin(i * 1.7)
            d.rock("cova", earth, q, 0.5, -0.04, 0.3, sx=1.9, rot=-a, sub=2)
            head = H(rr + 1.2, a, c)
            d.cyl("cova", stone, head, 0.16, 0.12, 0.3, 0.0, 5)
            kind = (i * 3 + ring * 2) % 7
            if kind == 5:                                     # lança quebrada e escudo encostado, sem pano
                d.cyl("cova", pole, head, 0.045, 0.04, 1.7, 0.0, 4, rot, tilt=(8, 6))
                d.cyl("cova", iron, loc(head, rot, 0.5, 0.0), 0.36, 0.36, 0.07, 0.34, 7, rot, tilt=(70, 0))
            else:
                col = _muted(PEOPLES[k % 5][1], 0.4)                  # cinco panos desbotados (poucos materiais de pano por célula)
                hh = 2.5 + 0.35 * (kind % 3)
                lean = (6.0 * math.sin(i * 1.3 + ring), 5.0 * math.cos(i * 2.1))
                d.cyl("cova", pole, head, 0.055, 0.045, hh, 0.0, 4, tilt=lean)
                cm = d.m("pano_cova_%d_%d" % (int(col[0] * 100), int(col[2] * 100)), col)
                d.cloth("cova", cm, head, 0.85, 1.25, rot, hh - 1.45, 0.06, "teeth", d.m("pano_cova_%d_%d_barra" % (int(col[0] * 100), int(col[2] * 100)), tuple(x * 0.82 for x in col)))
                k += 1
    # o marco: pilha de pedras com os cinco panos amarrados num mastro curto
    d.cyl("cova", stone, c, 1.5, 1.35, 0.3, 0.0, 9)
    d.cairn(c, 1.7, color=STONE, g="cova")
    d.cyl("cova", pole, c, 0.08, 0.06, 3.6, 0.6, 5)
    for i, (pid, col) in enumerate(PEOPLES):
        d.cloth("cova", d.m("pano_povo_" + pid, col), c, 0.7, 0.9, 72.0 * i, 3.1 - 0.12 * i, 0.07, "swallow", None)
    z.ob("pillar", c[0], c[1], (2.6, 3.0, 2.6), visible=False)
    # cerca baixa em dois arcos (não fecha: é lugar de passagem) e o pórtico da entrada
    for a_lo in (entry + 40.0, entry + 200.0):
        for i in range(5):
            d.fence_run(H(r + 0.6, a_lo + 24.0 * i, c), H(r + 0.6, a_lo + 24.0 * (i + 1), c), 0.9, g="cova", color=WOOD_D, gap=2.4)
    for s in (-1, 1):
        q = H(r + 0.4, entry + s * 11.0, c)
        d.cyl("cova", d.m("pal_tronco_esc", WOOD_D), q, 0.16, 0.13, 3.0, 0.0, 5)
    d.box("cova", d.m("pal_tronco_esc", WOOD_D), H(r + 0.4, entry, c), (2 * (r + 0.4) * math.sin(math.radians(11.0)) + 0.5, 0.14, 0.14), tang(entry), 2.9)
    for i in range(5):                                        # cinco fitas no pórtico
        q = H(r + 0.4, entry - 7.0 + 3.5 * i, c)
        d.cloth("cova", d.m("pano_povo_" + PEOPLES[i][0], PEOPLES[i][1]), q, 0.4, 0.8, -entry + 90.0, 2.05, 0.0, "swallow", None)


def alliance_well(z, d, c, face):
    """Poço da Aliança (POI sul): boca de pedra larga com sarilho, calçada clara e cinco marcos de pedra em roda, cada um
    com a faixa de pano de um povo ("cada povo cavou um palmo"). Cochos e baldes. A boca do poço é o colisor."""
    st, std = d.m("poco_pedra", STONE), d.m("poco_pedra_esc", STONE_D)
    wood = d.m("pal_tronco_esc", WOOD_D)
    d.cyl("poco", std, c, 2.5, 2.4, 0.2, 0.0, 12)
    d.cyl("poco", st, c, 2.0, 1.9, 0.9, 0.2, 12, cap=False)
    d.cyl("poco", std, c, 2.05, 2.05, 0.16, 1.1, 12, cap=False)
    d.cyl("poco", d.m("poco_agua", (0.34, 0.46, 0.52)), c, 1.7, 1.7, 0.05, 0.72, 12)
    base = math.degrees(math.atan2(face[1], face[0]))
    for s in (-1, 1):
        d.cyl("poco", wood, H(2.2, base + 90.0 * s, c), 0.13, 0.11, 3.0, 0.0, 5)
    d.box("poco", wood, c, (4.6, 0.16, 0.16), -(base + 90.0), 2.9)
    d.cyl("poco", d.m("torre_tabua", WOOD), c, 0.22, 0.22, 1.6, 2.5, 6, -(base + 90.0) + 90.0, tilt=(0, 0))
    d.tube("poco", d.m("corda", (0.78, 0.7, 0.5)), [(c[0], 2.6, c[1]), (c[0], 1.3, c[1])], 0.03, 0.03, 3)
    d.cyl("poco", d.m("torre_tabua", WOOD), c, 0.2, 0.26, 0.34, 1.0, 6)
    for k, (pid, col) in enumerate(PEOPLES):                  # os cinco marcos (fora do vão que olha para a estrada)
        a = base + 36.0 + 72.0 * k
        q = H(5.0, a, c)
        hh = 1.5 + 0.2 * (k % 2)
        d.cyl("poco", st if k % 2 else std, q, 0.42, 0.32, hh, 0.0, 5, 20.0 * k)
        d.cyl("poco", d.m("pano_povo_" + pid, col), q, 0.4, 0.37, 0.26, hh * 0.62, 5, 20.0 * k, cap=False)
        z.ob("pillar", q[0], q[1], (0.9, hh, 0.9), visible=False)
    for k, a in enumerate((base + 130.0, base - 120.0)):      # cochos de tábua com água e baldes
        q = H(3.6, a, c)
        d.box("poco", wood, q, (2.0, 0.5, 0.7), tang(a), 0.0)
        d.box("poco", d.m("poco_agua", (0.34, 0.46, 0.52)), q, (1.8, 0.04, 0.5), tang(a), 0.48)
        d.cyl("poco", d.m("torre_tabua", WOOD), H(3.4, a + 24.0, c), 0.2, 0.26, 0.34, 0.0, 6)
    z.ob("pillar", c[0], c[1], (4.4, 1.3, 4.4), visible=False)


def chronicler_tent(z, d, c, rot):
    """Tenda do Cronista (cabana): barraca grande de duas águas aberta na frente, escrivaninha com rolos, o cavalete com
    o mapa da campanha e a estante de rolos; flâmula lilás (o cronista veio de Lumeria). Devolve (ponto do NPC, frente)."""
    at = lambda x, yb: loc(c, rot, x, yb)
    cm = d.m("lona_cronista", CANVAS)
    town_dress.gable(d, "cronista", d.m("barraca_boca", (0.2, 0.17, 0.16)), cm, c, 5.4, 4.0, 0.16, 2.9, rot, over=0.6)
    d.box("cronista", d.m("lona_cronista_faixa", PEOPLE_COL["lumeria"]), c, (6.7, 0.07, 0.8), rot, 2.9)       # cumeeira lilás
    for s in (-1, 1):
        d.cyl("cronista", d.m("tenda_vara", (0.36, 0.28, 0.2)), at(s * 3.3, 0.0), 0.07, 0.06, 3.1, 0.0, 4)
    wood, dark = d.m("torre_tabua", WOOD), d.m("pal_tronco_esc", WOOD_D)
    paper = d.m("rolo_papel", (0.94, 0.9, 0.78))
    desk = at(-1.2, 4.4)
    d.box("cronista", wood, desk, (2.2, 0.1, 1.0), rot, 0.85)
    for sx in (-0.95, 0.95):
        d.box("cronista", dark, loc(desk, rot, sx, 0.0), (0.12, 0.85, 0.9), rot, 0.0)
    for k in range(4):
        d.log("cronista", paper, loc(desk, rot, -0.7 + 0.42 * k, 0.1 * (k % 2)), 0.07, 0.6, rot + 70.0 + 14.0 * k, 0.97)
    d.box("cronista", paper, loc(desk, rot, 0.3, -0.1), (0.7, 0.02, 0.5), rot + 8.0, 0.955)
    easel = at(2.6, 4.6)
    for sx in (-0.6, 0.6):
        d.cyl("cronista", dark, loc(easel, rot, sx, 0.0), 0.05, 0.04, 2.2, 0.0, 4, rot, tilt=(-12, 0))
    d.box("cronista", paper, loc(easel, rot, 0.0, 0.1), (1.6, 1.1, 0.05), rot, 0.9, tilt=(-12, 0))
    d.box("cronista", d.m("mesa_mapa_tinta", (0.5, 0.46, 0.4)), loc(easel, rot, 0.1, 0.16), (0.9, 0.5, 0.03), rot, 1.2, tilt=(-12, 0))
    shelf = at(-3.6, 3.2)
    d.box("cronista", dark, shelf, (0.5, 1.5, 1.6), rot, 0.0)
    for k in range(5):
        d.log("cronista", paper, loc(shelf, rot, 0.0, -0.6 + 0.3 * k), 0.08, 0.62, rot, 1.58)
    d.crate(at(3.8, 2.6), 0.8, rot + 10.0, 0.0, "cronista")
    d.flag(at(-4.2, 5.4), PEOPLE_COL["lumeria"], h=5.0, rot=rot + 90.0, tatter=False, w=1.2, drop=1.9, pole=(0.5, 0.4, 0.3))
    d.torch(at(4.2, 5.0), 2.2, g="cronista")
    z.ob("pillar", c[0], c[1], (5.6, 2.9, 4.4), rot, visible=False)
    z.ob("pillar", desk[0], desk[1], (2.2, 1.0, 1.0), rot, visible=False)
    return at(0.6, 5.6), at(0.4, 8.2)


def field_hospital(z, d, c, face):
    """Acampamento dos Feridos (acampamento): duas filas de barracas brancas com a faixa azul da Aurora, esteiras ao ar
    livre, varais de ataduras, o fogo com o caldeirão e os barris de água. Devolve (curandeira, [feridos], frente)."""
    base = math.degrees(math.atan2(face[1], face[0]))
    rot = facing(*face)                                       # +yb local = a frente (a trilha)
    at = lambda x, yb: loc(c, rot, x, yb)
    white, blue = (0.94, 0.93, 0.88), PEOPLE_COL["aurora"]
    cm = d.m("lona_ferido", white)
    for row, yb in enumerate((-6.6, -1.4)):
        for k in range(3):
            q = at(-6.0 + 6.0 * k, yb - (0.5 if k == 1 else 0.0))
            town_dress.gable(d, "feridos", d.m("barraca_boca", (0.2, 0.17, 0.16)), cm, q, 3.4, 1.9, 0.12, 2.2, rot + 90.0, over=0.45)
            d.box("feridos", d.m("lona_ferido_faixa", blue), q, (4.4, 0.07, 0.5), rot + 90.0, 2.2)         # cumeeira azul
            z.ob("pillar", q[0], q[1], (2.8, 1.8, 3.6), rot, visible=False)
    wounded = []
    for k, (x, yb) in enumerate(((-7.2, 3.6), (-4.6, 4.4), (4.4, 4.4), (7.0, 3.4))):
        q = at(x, yb)
        town_dress.bedroll(d, q, rot + 90.0 + 8.0 * (k % 2), k, bundle=k % 2 == 0)
        wounded.append(q)
    fire = at(0.0, 3.2)
    d.cookfire(fire, 1.1, rot + 20.0, g="feridos")
    z.ob("pillar", fire[0], fire[1], (1.6, 1.0, 1.6), visible=False)
    band = ((0.95, 0.94, 0.9), (0.88, 0.86, 0.8), (0.93, 0.9, 0.82))
    d.laundry(at(-9.4, -3.0), at(-9.8, 1.8), 2.3, g="feridos", cols=band)
    d.laundry(at(9.4, -3.4), at(9.8, 1.4), 2.3, g="feridos", cols=band)
    for k in range(3):
        d.barrel(at(2.6 + 0.9 * k, 6.2 - 0.3 * (k % 2)), 1.05, 0.0, "feridos", color=(0.5, 0.4, 0.3))
    # a padiola: duas varas e a lona
    st = at(-2.6, 6.4)
    for s in (-1, 1):
        d.log("feridos", d.m("tenda_vara", (0.36, 0.28, 0.2)), loc(st, rot, 0.0, s * 0.36), 0.04, 2.3, rot, 0.34)
    d.box("feridos", d.m("lona_ferido", white), st, (1.8, 0.03, 0.7), rot, 0.34)
    d.flag(at(8.8, 7.2), blue, h=4.8, rot=rot + 90.0, tatter=False, w=1.2, drop=1.8, pole=(0.5, 0.4, 0.3))
    d.crate(at(-8.6, 6.6), 0.9, rot + 8.0, 0.0, "feridos")
    d.sack(at(-7.6, 7.0), 0.9, "feridos")
    return at(1.9, 4.8), wounded, at(0.0, 10.5)


def five_banner_stone(z, d, c, face):
    """Pedra das Cinco Bandeiras (santuário): o rochedo chato onde a aliança foi jurada, num estrado baixo de pedra, com as
    cinco bandeiras pequenas em roda (vão para `face`), velas e as armas deixadas como promessa."""
    st, std = d.m("pedra5_clara", (0.74, 0.72, 0.67)), d.m("pedra5_esc", STONE_D)
    d.cyl("pedra5", std, c, 4.4, 4.3, 0.14, 0.0, 14)
    d.cyl("pedra5", st, c, 3.6, 3.5, 0.14, 0.14, 14)
    d.rock("pedra5", st, c, 1.9, 0.2, 0.42, sx=1.3, rot=30.0, sub=2)
    d.rock("pedra5", std, (c[0] + 1.2, c[1] - 0.8), 0.8, 0.2, 0.5, sub=1)
    base = math.degrees(math.atan2(face[1], face[0]))
    wax, flame = d.m("vela_cera", (0.93, 0.9, 0.8)), d.m("glow_vela", (1.0, 0.82, 0.5))
    for k, (pid, col) in enumerate(PEOPLES):
        a = base + 36.0 + 72.0 * k
        q = H(5.2, a, c)
        d.cyl("pedra5", std, q, 0.5, 0.42, 0.34, 0.0, 6)
        d.flag(q, col, h=4.2, rot=-a + 90.0, tatter=False, w=1.1, drop=1.7, pole=(0.5, 0.4, 0.3), g="pedra5")
        z.ob("pillar", q[0], q[1], (0.9, 1.0, 0.9), visible=False)
        e = H(2.9, a, c)                                      # a arma deixada e uma vela
        d.cyl("pedra5", d.m("ferro", (0.6, 0.62, 0.66)), e, 0.02, 0.05, 1.0, 0.28, 4, 0.0, tilt=(7.0 * (k - 2), 5.0 * k))
        d.box("pedra5", d.m("mastro_latao", BRASS), e, (0.34, 0.05, 0.07), 72.0 * k, 1.08)
        v = H(3.1, a + 14.0, c)
        d.cyl("pedra5", wax, v, 0.07, 0.07, 0.24, 0.28, 5)
        d.cyl("pedra5", flame, v, 0.05, 0.0, 0.14, 0.52, 4)
    z.ob("pillar", c[0], c[1], (4.2, 1.4, 3.4), visible=False)


def gorge_post(z, d, arrive, out_deg, kind="guarda", solid=True):
    """Posto numa garganta (só visual + um colisor pequeno do toldo): toldo de lona com caixotes, duas tochas e o varal das
    cinco fitas atravessando a entrada (lê "Concórdia" de qualquer chegada). `out_deg` = rumo da garganta (graus do jogo).
    Devolve os dois pontos de sentinela (um de cada lado da trilha)."""
    a = math.radians(out_deg)
    out, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    at = lambda f, s: (arrive[0] + out[0] * f + side[0] * s, arrive[1] + out[1] * f + side[1] * s)
    dark = d.m("pal_tronco_esc", WOOD_D)
    p0, p1 = at(4.6, -4.4), at(4.6, 4.4)
    for p in (p0, p1):
        d.cyl("posto", dark, p, 0.2, 0.16, 4.2, 0.0, 6)
        d.cyl("posto", d.m("pal_ponta", STAKE_TIP), p, 0.16, 0.0, 0.5, 4.2, 6)
    mid = at(4.6, 0.0)
    d.tube("posto", d.m("corda", (0.78, 0.7, 0.5)), [(p0[0], 3.9, p0[1]), (mid[0], 3.5, mid[1]), (p1[0], 3.9, p1[1])], 0.03, 0.03, 3)
    for i, (pid, col) in enumerate(PEOPLES):
        q = at(4.6, -2.8 + 1.4 * i)
        d.cloth("posto", d.m("pano_povo_" + pid, col), q, 0.6, 1.0, -out_deg + 90.0, 2.55 + 0.12 * abs(i - 2), -0.3, "swallow", None)
    tent = at(-1.0, 7.2)
    d.awning(tent, 3.2, 2.6, facing(-side[0], -side[1]), CANVAS, g="posto", stripes=BRONZE)
    d.crate(at(-1.6, 7.4), 0.9, 12.0, 0.0, "posto")
    d.barrel(at(-0.2, 7.8), 1.0, 0.0, "posto")
    d.torch(at(3.2, -4.8), 2.3, g="posto")
    d.torch(at(3.2, 4.8), 2.3, g="posto")
    if kind == "frisa":                                       # garganta de campo hostil: frisas em bisel dos dois lados da trilha
        for s in (-1, 1):
            d.spikes(at(7.2, s * 4.4), -out_deg + 90.0 + s * 28.0, 3.0, g="posto", color=WOOD_D)
    if solid:                                                 # lote de estágio não colide: passe solid=False
        z.ob("pillar", tent[0], tent[1], (2.6, 2.4, 2.2), visible=False)
    return at(0.6, 4.2), at(0.6, -4.2)


def ash_dunes(z, d, spots):
    """Dunas baixas de cinza (relevo pequeno pelo vale: lê de cima como calombos claros). Cada uma tem colisor oculto."""
    lt = d.m("duna_cinza", (0.66, 0.65, 0.62))
    dk = d.m("duna_cinza_esc", (0.5, 0.49, 0.47))
    for i, (x, zz) in enumerate(spots):
        r = 2.6 + 0.5 * (i % 4)
        rot = 23.0 * i
        d.rock("duna", dk, (x, zz), r * 1.08, -0.12, 0.3, sx=1.5, rot=rot, sub=2)
        d.rock("duna", lt, (x + 0.3, zz - 0.2), r * 0.86, 0.1, 0.36, sx=1.45, rot=rot, sub=2)
        d.solid(x, zz, r * 2.2, r * 1.5, 1.2, rot)
        if i % 2 == 0:
            d.cyl("duna", d.m("toco_cinza", (0.3, 0.28, 0.27)), (x + r * 0.9, zz + r * 0.5), 0.16, 0.08, 1.6, 0.0, 5, 40.0 * i, tilt=(14, 6))


def service_props(d, c, H0):
    """Adereços dos serviços da praça (só visual, baixos): `H0(r, grau)` = ponto em volta do centro."""
    wood, dark = d.m("torre_tabua", WOOD), d.m("pal_tronco_esc", WOOD_D)
    paper = d.m("rolo_papel", (0.94, 0.9, 0.78))
    brass = d.m("mastro_latao", BRASS)
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    # líder da aliança: toldo de comando com o estandarte de lona das cinco fitas
    d.awning(H0(12.2, -105.0), 3.6, 2.4, fc(-105.0), CANVAS, g="servico", stripes=BRASS)
    q = H0(12.8, -118.0)
    d.cyl("servico", dark, q, 0.08, 0.06, 4.4, 0.0, 5)
    d.cloth("servico", d.m("pano_portao", CANVAS), q, 1.2, 1.9, 15.0, 2.4, 0.06, "swallow", None)
    for i, (pid, col) in enumerate(PEOPLES):
        d.cloth("servico", d.m("pano_povo_" + pid, col), q, 0.3, 0.5 + 0.08 * i, 72.0 * i, 3.8 - 0.1 * i, 0.07, "swallow", None)
    # quadro de caçadas: dois esteios, tábua e papéis
    q = H0(12.0, -72.0)
    rot = fc(-72.0)
    for sx in (-1.0, 1.0):
        d.cyl("servico", dark, loc(q, rot, sx, 0.0), 0.09, 0.08, 2.3, 0.0, 5)
    d.box("servico", wood, q, (2.3, 1.2, 0.1), rot, 0.9)
    for k, (sx, yy) in enumerate(((-0.7, 1.5), (-0.1, 1.2), (0.5, 1.6), (0.75, 1.05))):
        d.box("servico", paper, loc(q, rot, sx, 0.07), (0.4, 0.5, 0.03), rot + 6.0 * (k - 1.5), yy)
    # mestre de skills: cavalete de armas e alvo
    d.weapon_rack(H0(12.4, -14.0), fc(-14.0), g="servico")
    d.target(H0(12.6, -3.0), fc(-3.0), g="servico")
    # relicária: arca com ferragem de latão sobre estrado
    q = H0(12.0, -134.0)
    rot = fc(-134.0)
    d.box("servico", dark, q, (1.9, 0.14, 1.2), rot, 0.0)
    d.box("servico", wood, q, (1.4, 0.7, 0.8), rot, 0.14)
    d.box("servico", brass, q, (1.46, 0.1, 0.86), rot, 0.6)
    d.box("servico", brass, loc(q, rot, 0.0, 0.42), (0.2, 0.26, 0.06), rot, 0.42)
    # intendente das caçadas: varal de troféus (peles e chifres em tons de osso e couro)
    q = H0(12.4, -164.0)
    rot = fc(-164.0)
    for sx in (-1.1, 1.1):
        d.cyl("servico", dark, loc(q, rot, sx, 0.0), 0.08, 0.07, 2.2, 0.0, 5)
    d.box("servico", dark, q, (2.4, 0.08, 0.08), rot, 2.1)
    for k, sx in enumerate((-0.7, 0.0, 0.7)):
        d.box("servico", d.m("trofeu_%d" % k, ((0.62, 0.5, 0.38), (0.86, 0.82, 0.72), (0.5, 0.44, 0.4))[k]), loc(q, rot, sx, 0.0), (0.5, 0.8 - 0.1 * k, 0.05), rot, 1.25 + 0.1 * k)
