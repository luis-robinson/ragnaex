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


# ===============================================================================================================
# CAMPOS DO ATO V (WP4): Campos de Cinza (build_ash_fields.py) e Forjas de Bronze (build_bronze_forges.py)
# ===============================================================================================================
# Paleta dos campos. Cinza clara com crateras escuras (Campos); basalto escuro, latão nos telhados e escória em veios
# planos `glow_lava` (Forjas). O bronze dos Votivos é escuro, com pátina verde-água apagada; o pano deles é ferrugem
# seca e marrom (sangue SECO: nada vermelho saturado). Brilho só âmbar/laranja (matiz >= 22 graus: fora do vermelho).
ASH_L = (0.62, 0.61, 0.59)               # chão dos Campos de Cinza (sugestão de MapDef.ground_color)
CRATER, CRATER_IN = (0.43, 0.42, 0.42), (0.35, 0.34, 0.35)
BRONZE_D = (0.44, 0.34, 0.22)
PATINA = (0.42, 0.55, 0.5)
IRON, IRON_D, STEEL = (0.38, 0.37, 0.39), (0.25, 0.24, 0.26), (0.64, 0.64, 0.67)
BASALT = (0.4, 0.39, 0.41)               # chão das Forjas de Bronze (sugestão de MapDef.ground_color)
BASALT_D, BASALT_L = (0.28, 0.27, 0.29), (0.52, 0.5, 0.5)
SLAG = (1.0, 0.52, 0.16)                 # escória (`glow_lava`): laranja, matiz 26 graus
SLAG_CRUST = (0.25, 0.22, 0.22)
EMBER = (1.0, 0.56, 0.2)
FORGE_GLOW = (1.0, 0.62, 0.26)
VOTIVE_CLOTH, VOTIVE_RUST = (0.36, 0.28, 0.25), (0.54, 0.36, 0.26)
SCOUT = (0.46, 0.54, 0.42)               # pano dos Batedores (verde-cinza)
CLAN = PEOPLE_COL["kharzun"]             # pano dos Clãs Livres (laranja queimado)


def solid_box(z, d, x, zz, sx, sz, h=1.2, rot=0.0):
    """Colisor oculto em CAIXA girada (o `Dress.solid` grava "pillar", que a sim trata como círculo do lado maior: peça
    comprida ficava gorda). Entra na lista do `d.ok` como o `solid`."""
    z.ob("fence", x, zz, (sx, h, sz), rot, visible=False)
    d.reserve(x, zz, max(sx, sz) * 0.5)


def arena(z, d, name, c, r, ground, rings=(0.45, 0.8)):
    """Arena de chefe: clareira redonda em tons do PRÓPRIO chão (dois anéis partidos, sem cor de aviso), nada sólido dentro."""
    z.patch(name, c, r, ground, y=0.0052)
    lt, dk = act2_dress.floor_tones(d, name, ground, 0.1)
    for k, f in enumerate(rings):
        for j in range(6):
            a0 = math.tau * j / 6 + k * 0.5
            d.arc(name, dk if (j + k) % 2 else lt, c, r * f, a0, a0 + 0.7, 0.7, 0.0056 + 0.0004 * k, 0.25)
    z.block(c, r + 3.0)


def sword(d, g, p, L=1.8, lean=10.0, lean_dir=0.0, turn=0.0, s=1.0, blade=STEEL, guard=BRASS):
    """Espada fincada de ponta no chão (tubos de 4 lados: lâmina em losango). L = o que fica fora da terra; lean = graus
    de inclinação na direção `lean_dir` (graus do jogo); turn = giro da guarda. Não sorteia."""
    a, t = math.radians(lean_dir), math.radians(lean)
    ax = (math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))
    at = lambda k: (p[0] + ax[0] * L * k, ax[1] * L * k, p[1] + ax[2] * L * k)
    d.tube(g, d.m("espada_lamina_%d" % int(blade[0] * 100), blade), [at(-0.04), at(0.66)], 0.075 * s, 0.1 * s, 4)
    gx, gz = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    q = at(0.68)
    gm = d.m("espada_guarda_%d" % int(guard[0] * 100), guard)
    d.tube(g, gm, [(q[0] - gx * 0.3 * s, q[1], q[2] - gz * 0.3 * s), (q[0] + gx * 0.3 * s, q[1], q[2] + gz * 0.3 * s)], 0.05 * s, 0.05 * s, 4)
    d.tube(g, d.m("espada_cabo", (0.3, 0.25, 0.22)), [at(0.69), at(0.94)], 0.04 * s, 0.035 * s, 4)
    d.tube(g, gm, [at(0.94), at(1.0)], 0.065 * s, 0.03 * s, 4)


def tribute_sigil(d, g, c, R, y, rot, color=BRONZE, n_ring=12):
    """O símbolo do deus (nosso, GDD §0): COROA de lâminas quebradas (cinco cacos desiguais, só no arco de cima) em volta
    de uma GOTA. De pé, num plano virado para `rot` (+yb). Nunca no chão; nunca simétrico em estrela."""
    m = d.m("sigilo_%d" % int(color[0] * 100), color)
    P = lambda t, rad: (loc(c, rot, math.cos(t) * rad, 0.0)[0], y + math.sin(t) * rad, loc(c, rot, math.cos(t) * rad, 0.0)[1])
    ring = [P(math.radians(-40.0 + 260.0 * i / n_ring), R * 0.56) for i in range(n_ring + 1)]
    d.tube(g, m, ring, R * 0.07, R * 0.07, 5)
    for deg, k in ((22.0, 1.25), (58.0, 0.92), (93.0, 1.42), (126.0, 1.02), (160.0, 1.18)):
        t = math.radians(deg)
        d.tube(g, m, [P(t, R * 0.5), P(t + 0.05, R * k)], R * 0.11, R * 0.035, 4)
    d.rock(g, m, c, R * 0.2, y - R * 0.3, 1.0, sub=1)
    d.cyl(g, m, c, R * 0.17, 0.0, R * 0.42, y - R * 0.06, 6)


def craters(d, spots, ground=ASH_L):
    """Crateras: mancha escura com miolo mais escuro e uma beira de torrões claros (calombo: lê como buraco de cima)."""
    lt = act2_dress.floor_tone_colors(ground, 0.1)[0]
    for i, (x, zz) in enumerate(spots):
        r = 3.0 + 0.8 * (i % 4)
        rot = 37.0 * i
        d.blob("cratera", d.m("patch_cratera", CRATER), (x, zz), r, 0.0032, 0.16, sx=1.15, rot=rot)
        d.blob("cratera", d.m("patch_cratera_miolo", CRATER_IN), (x + 0.3, zz - 0.2), r * 0.56, 0.0036, 0.2, sx=1.15, rot=rot)
        for k in range(7):
            if (k + i) % 4 == 0:
                continue
            q = H(r * 1.08, 51.0 * k + rot, (x, zz))
            d.rock("campo", d.m("torrao", lt), q, 0.34 + 0.1 * (k % 3), -0.05, 0.5, sub=1)


def altar_ground(d, hints, ground):
    """Em volta de cada ponto de altar (o altar é o monstro): fuligem em tom do chão, cinco lâminas quebradas fincadas e
    os escudos deixados como oferta. Baixo, sem colisor."""
    dk = act2_dress.floor_tone_colors(ground, 0.13)[1]
    for i, h in enumerate(hints):
        c = h["pos"]
        d.blob("altar", d.m("patch_fuligem", tuple(k * 0.86 for k in dk)), c, 4.6, 0.0066, 0.22)
        for k in range(5):
            a = 72.0 * k + 23.0 * i
            sword(d, "altar", H(3.3 + 0.3 * (k % 2), a, c), 1.0 + 0.2 * (k % 3), 16.0, a, a + 90.0, blade=IRON, guard=BRONZE_D)
        for k in range(3):
            q = H(2.3, 120.0 * k + 40.0 * i, c)
            d.cyl("altar", d.m("oferta_escudo_%d" % (1 if k else 0), BRONZE_D if k else IRON), q, 0.42, 0.36, 0.08, 0.02, 7, 0.0, tilt=(7, 5))


def field_hub(z, d, d_cr, c, r, gates, style="scouts"):
    """Hub de campo (centro do vale): acampamento cercado de cavalos de frisa, com quatro vãos. style "scouts" = Posto
    dos Batedores (pavilhões de lona, torre de vigia) / "clans" = Acampamento dos Clãs Livres (tendas de couro, carroças,
    tambores, bigorna). `d_cr` = lote de estágio do pedestal do cristal. Devolve (cristal, [pontos de NPC])."""
    scouts = style == "scouts"
    trim = SCOUT if scouts else CLAN
    z.patch("hub", c, r + 2.0, (0.72, 0.68, 0.6) if scouts else (0.6, 0.55, 0.5), y=0.006)
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    n = 26
    k = 0
    for i in range(n):
        am = 360.0 * (i + 0.5) / n
        if any(abs((am - g + 180.0) % 360.0 - 180.0) < 15.0 for g in gates):
            continue
        p = H(r, am, c)
        if scouts or k % 3:
            d.spikes(p, tang(am), 3.2, color=WOOD_D)
        else:
            town_dress.wagon(d, H(r - 0.4, am, c), tang(am), CANVAS_D, g="hub")
        z.ob("fence", p[0], p[1], (3.5, 1.3, 1.5), tang(am), visible=False)
        k += 1
    for g in gates:                                           # esteios dos vãos, com tocha e flâmula
        for s in (-1, 1):
            q = H(r, g + s * 13.5, c)
            d.cyl("hub", d.m("pal_tronco_esc", WOOD_D), q, 0.26, 0.2, 3.4, 0.0, 6)
            d.cyl("hub", d.m("pal_ponta", STAKE_TIP), q, 0.2, 0.0, 0.5, 3.4, 6)
            d.cloth("hub", d.m("pano_hub_%s" % style, trim), q, 0.6, 1.2, -g + 90.0 * s, 2.0, 0.0, "swallow", None)
            z.ob("pillar", q[0], q[1], (0.7, 3.4, 0.7), visible=False)
        d.torch(H(r - 1.4, g + 17.0, c), 2.3, g="hub")
    tents = (-135.0, -45.0, 135.0)
    for a in tents:
        q = H(r - 5.4, a, c)
        if scouts:
            d.tent_aurora(q, fc(a), 1.1, color=CANVAS, trim=trim, gold=BRASS)
        else:
            d.tent_hide(q, fc(a), 1.15, color=(0.62, 0.5, 0.38), trim=trim)
        z.ob("pillar", q[0], q[1], (3.3, 3.0, 3.3), visible=False)
    tw = H(r - 4.6, 45.0, c)
    if scouts:
        watch_post(z, d, tw)
    else:                                                     # a forja de campanha dos clãs: bigorna, braseiro e a pilha de sucata de bronze
        d.box("hub", d.m("bigorna", IRON_D), tw, (1.3, 0.7, 0.6), 30.0, 0.0)
        d.box("hub", d.m("bigorna", IRON_D), tw, (1.7, 0.3, 0.7), 30.0, 0.7)
        d.brazier(loc(tw, 30.0, 2.2, 0.4), 1.2, g="hub")
        for j in range(5):
            d.cyl("hub", d.m("sucata_bronze_%d" % (j % 2), BRONZE_D if j % 2 else BRONZE), loc(tw, 30.0, -2.0 + 0.3 * j, 0.5 * (j % 2)), 0.4, 0.34, 0.08, 0.04 + 0.09 * j, 7, 0.0, tilt=(6 * j, 4))
        d.drum(H(r - 4.0, 80.0, c), 0.7, "hub", color=trim)
        d.drum(H(r - 4.6, 92.0, c), 0.55, "hub", color=(0.5, 0.4, 0.3))
        z.ob("pillar", tw[0], tw[1], (2.6, 1.2, 2.6), visible=False)
    fire = H(2.6, -60.0, c)
    d.cookfire(fire, 1.1, 20.0, g="hub")
    z.ob("pillar", fire[0], fire[1], (1.7, 1.0, 1.7), visible=False)
    tb = H(5.2, 170.0, c)                                     # mesa de mapas (lona + tinta)
    d.box("hub", d.m("torre_tabua", WOOD), tb, (2.0, 0.85, 1.1), 15.0, 0.0)
    d.box("hub", d.m("mesa_mapa", CANVAS), tb, (1.6, 0.03, 0.8), 15.0, 0.85)
    z.ob("pillar", tb[0], tb[1], (2.0, 1.0, 1.4), visible=False)
    d.weapon_rack(H(r - 3.4, 20.0, c), fc(20.0), g="hub")
    d.cargo(H(r - 3.6, -100.0, c), 5, 1.3, g="hub")
    d.woodpile(H(r - 3.0, 112.0, c), tang(112.0), 3, 2.2)
    d.flag(H(r - 2.4, -70.0, c), trim, h=5.6, rot=20.0, tatter=False, w=1.3, drop=2.0, pole=(0.5, 0.4, 0.3), g="hub")
    crystal = H(4.4, 80.0, c)
    d_cr.cyl("cristal", d_cr.m("cristal_base_esc", STONE_D), crystal, 1.5, 1.4, 0.22, 0.0, 10)
    d_cr.cyl("cristal", d_cr.m("cristal_base", STONE), crystal, 1.1, 1.0, 0.24, 0.22, 10)
    d_cr.cyl("cristal", d_cr.m("mastro_latao", BRASS), crystal, 1.12, 1.12, 0.07, 0.4, 10, cap=False)
    z.data["town"] = {"center": list(c), "radius": r, "gates": [list(H(r, g, c)) for g in gates]}
    z.data["hangouts"] = [list(H(rr, a, c)) for rr, a in ((3.8, 30.0), (4.0, 200.0), (3.6, -120.0), (7.4, 100.0), (8.0, -85.0), (10.5, 178.0),
                                                           (10.8, 2.0), (10.2, 92.0), (5.2, 50.0), (10.6, -92.0))]
    z.block(c, r + 5.0)
    return crystal, [H(5.6, -128.0, c), H(5.8, -36.0, c), H(6.4, 128.0, c)]


def field_camp(z, d, name, c, face, col, canvas=CANVAS_D, hide=False):
    """Acampamento "de lugar" (fora do hub): três barracas em ferradura aberta para `face` (a trilha), fogo, cavalete de
    armas, frisas por fora e a flâmula. Devolve (ponto do NPC, ponto do 2º NPC, frente da trilha)."""
    z.patch(name, c, 11.0, (0.66, 0.62, 0.56) if not hide else (0.56, 0.52, 0.48), y=0.006)
    base = math.degrees(math.atan2(face[1], face[0]))
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for a in (base + 100.0, base + 180.0, base + 260.0):
        q = H(7.2, a, c)
        if hide:
            d.tent_hide(q, fc(a), 1.0, color=(0.62, 0.5, 0.38), trim=col)
        else:
            d.tent_aurora(q, fc(a), 1.0, color=canvas, trim=col, gold=BRASS)
        d.solid(q[0], q[1], 3.2, 3.2, 3.0)
    d.cookfire(c, 1.0, 30.0)
    d.solid(c[0], c[1], 1.8, 1.8, 1.0)
    rack = H(6.0, base + 52.0, c)
    d.weapon_rack(rack, fc(base + 52.0))
    d.solid(rack[0], rack[1], 2.0, 0.8, 1.6, tang(base + 52.0))
    for a in (base + 130.0, base + 180.0, base + 230.0, base + 300.0):
        q = H(12.2, a, c)
        d.spikes(q, tang(a), 3.4, color=WOOD_D)
        d.solid(q[0], q[1], 3.4, 1.0, 1.2, tang(a))
    d.flag(H(9.4, base - 40.0, c), col, h=4.8, rot=-base, tatter=True, w=1.1, drop=1.7)
    d.cargo(H(8.0, base - 62.0, c), 4, 1.2)
    z.block(c, 13.5)
    return H(3.6, base + 30.0, c), H(4.2, base - 48.0, c), H(9.5, base, c)


# ---------------------------------------------------------------------------------------------------------------
# Campos de Cinza
# ---------------------------------------------------------------------------------------------------------------
def colossus(z, d, c, r=12.0, rot=0.0):
    """MARCO dos Campos de Cinza: o colosso de bronze caído, meio enterrado num morro. Do morro saem a cabeça de elmo
    fechado (sem rosto), a ombreira com pátina e o braço que desce a encosta até a mão fincada no chão, ainda fechada no
    punho de uma espada quebrada. `rot`: o braço desce para -yb local (rot 0 = para o sul, para a câmera)."""
    y0 = z.hill("colosso", c, r, 2, rock="cliff_rock", top="hill_grass", step=1.8)
    br, bd, pt = d.m("colosso_bronze", BRONZE), d.m("colosso_bronze_esc", BRONZE_D), d.m("colosso_patina", PATINA)
    dark = d.m("colosso_fresta", (0.14, 0.12, 0.11))
    at = lambda x, yb: loc(c, rot, x, yb)
    d.tall(c)
    head = at(3.6, 1.2)
    d.rock("colosso", br, head, 3.5, y0 - 1.6, 0.95, sub=2)                                  # o elmo, tombado, a cara para +yb
    d.cyl("colosso", bd, at(3.6, 0.2), 3.7, 3.55, 0.9, y0 + 0.2, 10, rot, tilt=(74, 0), cap=False)       # aro do elmo (gola)
    d.box("colosso", pt, head, (0.6, 1.3, 6.6), rot, y0 + 2.75, tilt=(14, 0))                # crista, da nuca à testa
    d.box("colosso", bd, at(3.6, 4.0), (4.4, 2.6, 0.5), rot, y0 + 0.2, tilt=(-24, 0))        # a viseira: placa inclinada
    d.box("colosso", dark, at(3.6, 4.35), (3.3, 0.45, 0.3), rot, y0 + 1.75, tilt=(-24, 0))   # a fresta dos olhos
    d.box("colosso", dark, at(3.6, 4.5), (0.4, 1.3, 0.3), rot, y0 + 0.5, tilt=(-24, 0))      # a fresta do nariz
    for s2 in (-1, 1):
        d.box("colosso", pt, at(3.6 + s2 * 2.5, 3.2), (0.5, 2.2, 1.6), rot, y0 + 0.1, tilt=(-12, 0))     # guardas da face
    sh = at(-3.6, 0.4)
    d.rock("colosso", pt, sh, 4.3, y0 - 2.6, 0.8, sx=1.25, rot=rot, sub=2)                   # ombreira
    d.cyl("colosso", bd, sh, 4.6, 4.5, 0.5, y0 - 0.4, 10, rot, cap=False)
    for k in range(5):                                                                        # rebites da ombreira
        d.rock("colosso", br, H(3.6, 200.0 + 34.0 * k - rot, sh), 0.42, y0 + 0.5, 0.8, sub=1)
    d.tall()
    hand = at(-2.0, -r - 4.2)
    d.tall(hand)
    P = lambda q, up: (q[0], up, q[1])
    d.tube("colosso", br, [P(at(-4.4, -2.4), y0 + 0.9), P(at(-6.4, -r + 2.0), 3.0), P(at(-4.4, -r - 1.6), 1.7), P(hand, 1.2)], 1.9, 1.35, 8)
    d.cyl("colosso", pt, at(-5.7, -r + 3.6), 2.25, 2.1, 1.1, 2.0, 8, rot + 20.0, tilt=(62, 0), cap=False)       # braçadeira
    d.rock("colosso", bd, hand, 1.9, -0.2, 0.8, sx=1.2, rot=rot, sub=2)                      # o punho fechado
    for k in range(4):
        q = loc(hand, rot, -1.5 + 1.0 * k, -1.5)
        d.tube("colosso", br, [P(loc(hand, rot, -1.5 + 1.0 * k, -0.4), 1.9), P(q, 1.7), P(loc(hand, rot, -1.4 + 0.95 * k, -1.9), 0.5)], 0.46, 0.36, 5)
    hx = loc(hand, rot, 0.0, -0.9)
    d.box("colosso", d.m("colosso_lamina", IRON), hx, (1.5, 5.4, 0.32), rot + 8.0, 0.0, tilt=(-7, 5))            # a espada quebrada
    d.box("colosso", bd, hx, (4.2, 0.5, 0.6), rot + 8.0, 2.3, tilt=(-7, 5))
    d.cyl("colosso", d.m("colosso_lamina", IRON), loc(hx, rot + 8.0, 0.3, 0.6), 0.75, 0.0, 1.1, 5.2, 4, rot + 8.0, tilt=(-7, 5))
    d.tall()
    shard = at(9.5, -r - 2.5)                                                                 # ponta da lâmina, longe, caída
    d.box("colosso", d.m("colosso_lamina", IRON), shard, (1.3, 0.3, 5.0), rot + 62.0, 0.0, tilt=(0, 4))
    d.solid(hand[0], hand[1], 5.0, 5.4, 4.0, rot)
    d.solid(*at(-5.2, -r - 0.2), 4.2, 4.4, 3.0, rot)
    solid_box(z, d, shard[0], shard[1], 1.3, 5.0, 0.6, rot + 62.0)
    z.block(c, r + 9.0)
    return y0 + 5.6


def sword_field(z, d, c, r=17.0, open_deg=90.0):
    """Campo das Espadas Fincadas: centenas de espadas de ponta no chão, em arcos de LEQUE que abrem para `open_deg`
    (graus do jogo), a partir do marco (a espada-mãe sobre o monte de pedras). De cima: um leque de riscos claros numa
    mancha escura. Só o marco colide."""
    z.patch("espadas", c, r + 2.5, (0.47, 0.455, 0.45), y=0.0052)
    lt = act2_dress.floor_tones(d, "espadas", (0.47, 0.455, 0.45), 0.13)[0]
    apex = H(r * 0.78, open_deg + 180.0, c)
    k = 0
    for j, rr in enumerate((5.0, 8.0, 11.0, 14.0, 17.0, 20.0, 23.0, 26.0)):
        half = 52.0 - j * 2.0
        if rr < r * 1.7:                                      # o risco claro de cada arco (cinza revolvida: tom do próprio chão)
            d.arc("espadas", lt, apex, rr, math.radians(open_deg - half * 0.9), math.radians(open_deg + half * 0.9), 0.9, 0.0056, 0.2, step=1.6)
        cnt = int(rr * math.radians(2 * half) / 1.5)
        for i in range(cnt):
            a = open_deg - half + 2 * half * (i + 0.5 * (j % 2)) / cnt
            p = H(rr + 0.4 * math.sin(i * 2.1 + j), a, apex)
            if math.hypot(p[0] - c[0], p[1] - c[1]) > r + 1.0 or not d.ok(p[0], p[1], 0.3, road=0.6):
                continue
            k += 1
            if k % 7 == 3:
                continue                                      # falha: alguém levou
            big = k % 19 == 5
            L = (3.2 if big else 1.5) + 0.3 * ((i * 5 + j) % 3)
            sword(d, "espadas", p, L, 6.0 + 9.0 * ((i + j) % 3), a + 40.0 * math.sin(i * 1.3), a + 90.0 + 25.0 * math.sin(i + j),
                  2.2 if big else 1.4, blade=STEEL if (i + j) % 3 else IRON, guard=BRASS if k % 4 else BRONZE_D)
    d.cairn(apex, 2.4, color=STONE_D, g="espadas")
    d.tall(apex)
    sword(d, "espadas", apex, 6.4, 5.0, open_deg, open_deg + 90.0, 3.6, blade=STEEL, guard=BRONZE)
    d.tall()
    for s in (-1, 1):
        d.flag(H(3.4, open_deg + s * 100.0, apex), VOTIVE_RUST, h=4.4, rot=-open_deg + 90.0, tatter=True, w=1.0, drop=1.6)
    z.ob("pillar", apex[0], apex[1], (3.0, 3.0, 3.0), visible=False)
    z.block(c, r)
    return apex


def old_trenches(z, d, lines, ground=ASH_L):
    """Trincheiras Velhas: riscos escuros em ziguezague (fita no chão em dois tons) com parapeito de sacos de areia do
    lado de fora, estacas tortas e pranchas no fundo. O parapeito colide em trechos curtos, com vãos. Só onde `d.ok`."""
    dk = act2_dress.floor_tone_colors(ground, 0.13)[1]
    m0 = d.m("patch_trincheira", tuple(k * 0.72 for k in dk))
    m1 = d.m("patch_trincheira_fundo", tuple(k * 0.56 for k in dk))
    sack, sack_d = d.m("saco_areia", (0.68, 0.63, 0.54)), d.m("saco_areia_esc", (0.56, 0.52, 0.45))
    wood = d.m("pal_tronco_esc", WOOD_D)

    def paint(run):
        if len(run) > 1:
            d.strip("trincheira", m0, run, 2.6, 0.0044, 0.2)
            d.strip("trincheira", m1, run, 1.3, 0.0048, 0.15)

    for li, pts in enumerate(lines):
        run = []
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            mid = (a + b) * 0.5
            if not d.ok(mid.x, mid.y, 1.6, road=1.2, blocked=True):
                paint(run)
                run = []
                continue
            if not run:
                run = [a]
            run.append(b)
            t = (b - a).normalized()
            nr = Vector((-t.y, t.x)) * (1 if li % 2 == 0 else -1)
            L = (b - a).length
            rot = along(t.x, t.y)
            q = mid + nr * 2.2
            if (i + li) % 3 != 2:                             # parapeito: duas fiadas de sacos
                d.box("trincheira3d", sack, (q.x, q.y), (L * 0.86, 0.42, 0.8), rot, 0.0)
                d.box("trincheira3d", sack_d, (q.x + nr.x * 0.1, q.y + nr.y * 0.1), (L * 0.7, 0.36, 0.6), rot, 0.42)
                if (i + li) % 2 == 0:
                    solid_box(z, d, q.x, q.y, L * 0.86, 0.9, 0.9, rot)
            else:
                e = mid + nr * 2.0
                d.cyl("trincheira3d", wood, (e.x, e.y), 0.08, 0.06, 1.5, 0.0, 4, rot, tilt=(24, 8))
                d.cyl("trincheira3d", wood, (e.x + t.x * 1.2, e.y + t.y * 1.2), 0.08, 0.06, 1.2, 0.0, 4, rot, tilt=(-18, 12))
            if i % 2 == 0:                                    # prancha no fundo
                d.box("trincheira3d", d.m("torre_tabua", WOOD), (mid.x, mid.y), (L * 0.5, 0.05, 0.7), rot, 0.02)
        paint(run)


def broken_altar(z, d, c, r, back=-90.0):
    """Altar Partido: a arena de Hargo (chefe de campo 1, altar-mãe). Clareira em tons do chão; na beira de `back` (graus
    do jogo), fora do raio, o altar-mor: estrado de pedra, a bacia de bronze rachada em duas metades tombadas, brasa no
    meio e, atrás, a coroa de lâminas quebradas de pé. Estandartes de pano de ferrugem em volta. Nada sólido dentro."""
    arena(z, d, "altar_partido", c, r, (0.56, 0.55, 0.53))
    q = H(r + 5.2, back, c)
    rot = facing(-math.cos(math.radians(back)), -math.sin(math.radians(back)))      # a frente olha para a arena
    st, std = d.m("altar_pedra", STONE), d.m("altar_pedra_esc", STONE_D)
    d.cyl("altar_mor", std, q, 5.2, 5.0, 0.5, 0.0, 10, rot)
    d.cyl("altar_mor", st, q, 4.1, 3.9, 0.5, 0.5, 10, rot)
    br, bd = d.m("altar_bronze", BRONZE), d.m("altar_bronze_esc", BRONZE_D)
    for s in (-1, 1):                                         # as duas metades da bacia, tombadas para fora
        h = loc(q, rot, s * 1.7, 0.0)
        d.cyl("altar_mor", bd, h, 0.9, 1.9, 1.3, 1.0, 8, rot, tilt=(0, s * 30.0), cap=False)
        d.cyl("altar_mor", br, h, 1.9, 2.0, 0.22, 2.3, 8, rot, tilt=(0, s * 30.0), cap=False)
        d.cyl("altar_mor", d.m("altar_fundo", (0.16, 0.13, 0.12)), h, 1.75, 1.75, 0.04, 2.2, 8, rot, tilt=(0, s * 30.0))
    d.cyl("altar_mor", d.m("glow_brasa", EMBER), q, 0.6, 0.0, 0.9, 1.0, 5)
    d.tall(q)
    tribute_sigil(d, "altar_mor", loc(q, rot, 0.0, -3.0), 2.6, 4.4, rot, BRONZE)
    for s in (-1, 1):
        d.cyl("altar_mor", bd, loc(q, rot, s * 1.5, -3.0), 0.22, 0.18, 3.2, 1.0, 6)
    d.tall()
    for k in range(7):                                        # estandartes em volta (fora do raio)
        a = back + 52.0 + 43.0 * k
        if abs((a - back + 180.0) % 360.0 - 180.0) < 30.0:
            continue
        p = H(r + 2.4, a, c)
        if d.ok(p[0], p[1], 0.4, road=1.0):
            d.flag(p, VOTIVE_RUST if k % 2 else VOTIVE_CLOTH, h=5.2, rot=-a, tatter=True, w=1.2, drop=2.2)
            d.solid(p[0], p[1], 0.5, 0.5, 3.0)
    z.ob("pillar", q[0], q[1], (9.6, 3.0, 9.6), visible=False)
    z.block(q, 7.0)
    return q


def fallen_tower(z, d, c, rot=0.0):
    """Torre de Vigia caída: o toco da base de pé (3 m) e o fuste tombado em três tambores ao longo de +x local, com o
    telhado de cone no fim e o entulho. Tudo baixo (<= 3,6 m); colide."""
    st, std = d.m("torre_pedra", STONE), d.m("torre_pedra_esc", STONE_D)
    d.cyl("torre_caida", std, c, 3.7, 3.5, 0.6, 0.0, 9)
    d.cyl("torre_caida", st, c, 3.1, 2.9, 2.6, 0.6, 9, jitter=0.05)
    d.cyl("torre_caida", d.m("torre_miolo", (0.2, 0.18, 0.17)), c, 2.4, 2.4, 0.05, 3.16, 9)
    for k in range(5):
        d.rock("torre_caida", st if k % 2 else std, H(2.9, 72.0 * k + 20.0, c), 0.7, 2.9, 0.8, sub=1)
    z.ob("pillar", c[0], c[1], (7.0, 3.4, 7.0), visible=False)
    for k in range(3):
        p = loc(c, rot, 7.0 + 5.4 * k, 0.5 * math.sin(k * 2.0))
        rr = 2.7 - 0.25 * k
        d.log("torre_caida", st if k % 2 == 0 else std, p, rr, 4.7, rot + 6.0 * (k - 1), rr - 0.5)
        d.solid(p[0], p[1], 4.7, rr * 2.0, 3.0, rot + 6.0 * (k - 1))
    tip = loc(c, rot, 21.2, -0.8)
    d.cyl("torre_caida", d.m("torre_telha", (0.46, 0.38, 0.36)), tip, 2.9, 0.0, 4.4, 1.9, 7, rot - 8.0, tilt=(0, 78))
    d.solid(*loc(c, rot, 23.0, -0.8), 4.4, 4.0, 2.6, rot - 8.0)
    for k in range(9):
        q = loc(c, rot, 4.0 + 2.4 * k, (3.6 if k % 2 else -3.4) + 0.5 * math.sin(k))
        d.rock("torre_caida", std if k % 3 else st, q, 0.5 + 0.2 * (k % 3), -0.1, 0.6, sub=1)
    d.flag(loc(c, rot, -4.6, 1.0), SCOUT, h=4.6, rot=rot + 90.0, tatter=True, w=1.1, drop=1.7)
    z.block(c, 6.0)
    z.block(loc(c, rot, 13.0, 0.0), 13.0)


def buried_coliseum(z, d, c, face):
    """Coliseu enterrado: entrada de dg_arena (a Arena dos Mil Juramentos). Só a boca do anfiteatro ficou de fora da
    cinza: três anéis de arquibancada descendo para a areia escura, colunas partidas na metade de `face`, dunas de cinza
    cobrindo a outra metade, e o portão (boca escura + brilho). Devolve (portal, frente)."""
    rot = facing(*face)
    base = math.degrees(math.atan2(face[1], face[0]))
    st, std, stl = d.m("coliseu_pedra", STONE), d.m("coliseu_pedra_esc", STONE_D), d.m("coliseu_pedra_clara", (0.76, 0.74, 0.7))
    d.cyl("coliseu", d.m("coliseu_areia", (0.36, 0.33, 0.31)), c, 6.0, 6.0, 0.06, 0.0, 16)
    for k, (rr, tr, hh, m) in enumerate(((11.6, 1.7, 1.3, st), (8.8, 1.3, 0.75, stl), (6.6, 1.0, 0.3, std))):
        ring = [(c[0] + math.cos(math.tau * i / 24) * rr, hh, c[1] + math.sin(math.tau * i / 24) * rr) for i in range(25)]
        d.tube("coliseu", m, ring, tr, tr, 6)
    d.tall(c)
    for i in range(9):                                        # colunas partidas na metade da frente, com vergas
        a = base - 96.0 + 24.0 * i
        if abs(a - base) < 13.0:
            continue
        q = H(12.6, a, c)
        hh = 5.8 - 1.5 * ((i * 3) % 4) * 0.5
        d.cyl("coliseu", stl, q, 0.8, 0.66, hh, 0.0, 6)
        d.box("coliseu", std, q, (1.9, 0.45, 1.9), -a, hh)
        if i % 3 == 1:
            d.box("coliseu", st, H(12.6, a + 12.0, c), (5.6, 0.7, 1.2), tang(a + 12.0), min(hh, 4.0))
    d.tall()
    for k, a in enumerate((base + 130.0, base + 172.0, base + 215.0, base + 250.0)):          # a cinza que cobre a metade de trás
        q = H(10.6, a, c)
        d.rock("coliseu", d.m("duna_cinza", (0.66, 0.65, 0.62)), q, 5.2 - 0.5 * (k % 2), -0.4, 0.42, sx=1.4, rot=-a + 90.0, sub=2)
    gate = loc(c, rot, 0.0, 12.2)
    d.box("coliseu", std, gate, (7.0, 4.6, 2.2), rot, 0.0)
    d.box("coliseu", stl, gate, (7.8, 0.6, 2.8), rot, 4.6)
    d.box("coliseu", d.m("dungeon_boca", (0.04, 0.035, 0.03)), loc(c, rot, 0.0, 13.2), (3.8, 3.5, 0.5), rot, 0.0)
    d.box("coliseu", d.m("glow_dg_arena", (0.94, 0.76, 0.46)), loc(c, rot, 0.0, 13.42), (3.0, 2.9, 0.1), rot, 0.06)
    for s in (-1, 1):
        d.cloth("coliseu", d.m("pano_coliseu", VOTIVE_RUST), loc(c, rot, s * 2.9, 13.4), 1.1, 3.0, rot + 90.0 - 90.0 * s, 1.5, 0.0, "teeth", None)
        z.ob("lamp", *loc(c, rot, s * 4.6, 17.0), (0.4, 2.8, 0.4))
    z.ob("hill", c[0], c[1], (26.4, 4.0, 26.4), visible=False)
    z.ob("fence", gate[0], gate[1], (7.0, 4.6, 2.6), rot, visible=False)
    z.block(c, 16.0)
    return loc(c, rot, 0.0, 15.6), loc(c, rot, 0.0, 20.5)


def thousand_tombs(d, c, r0=10.5, r1=21.0, n=5):
    """Santuário das Mil Tumbas: em volta da roda de pedras (places.shrine), arcos de covas rasas com a lápide baixa e,
    aqui e ali, a espada do morto. Baixo, sem colisor; só onde `d.ok` (a trilha fica livre)."""
    earth, stone = d.m("cova_terra", (0.58, 0.56, 0.53)), d.m("cova_pedra", STONE_D)
    k = 0
    for j in range(n):
        rr = r0 + (r1 - r0) * j / (n - 1)
        cnt = int(math.tau * rr / 3.1)
        for i in range(cnt):
            a = 360.0 * (i + 0.5 * (j % 2)) / cnt
            p = H(rr + 0.4 * math.sin(i * 1.9 + j), a, c)
            if not d.ok(p[0], p[1], 0.9, road=0.9):
                continue
            k += 1
            d.rock("cova", earth, p, 0.5, -0.05, 0.28, sx=1.8, rot=-a, sub=1)
            head = H(rr + 1.15, a, c)
            if k % 6 == 2:
                sword(d, "cova", head, 1.1, 8.0, a, a + 90.0, blade=IRON, guard=BRONZE_D)
            else:
                d.box("cova", stone, head, (0.55, 0.55 + 0.12 * (k % 3), 0.14), tang(a) + 7.0 * math.sin(k), 0.0, tilt=(4.0 * math.sin(k * 1.7), 0))
    return k


def gravedigger_yard(d, c, face):
    """Quintal da Cabana do Coveiro (ao lado da casa de places.cabin): covas abertas, a pá fincada e as lápides por
    gravar. Baixo; sem colisor."""
    base = math.degrees(math.atan2(face[1], face[0]))
    for k in range(3):
        q = H(10.5 + 0.6 * (k % 2), base + 62.0 + 16.0 * k, c)
        if not d.ok(q[0], q[1], 1.0, road=0.8):
            continue
        d.box("cova", d.m("patch_cova_aberta", CRATER_IN), q, (2.0, 0.0, 1.0), -base + 20.0, 0.0064)
        d.rock("cova", d.m("cova_terra", (0.58, 0.56, 0.53)), loc(q, -base + 20.0, 0.0, 1.1), 0.6, -0.05, 0.4, sx=1.6, rot=-base + 20.0, sub=1)
    sp = H(9.6, base + 52.0, c)
    d.cyl("cova", d.m("pal_tronco_esc", WOOD_D), sp, 0.035, 0.03, 1.3, 0.0, 4, 0.0, tilt=(9, 4))
    d.box("cova", d.m("ferro", (0.6, 0.62, 0.66)), sp, (0.26, 0.3, 0.04), 20.0, 0.0, tilt=(9, 4))
    for k in range(4):
        q = H(9.8, base - 58.0 - 7.0 * k, c)
        d.box("cova", d.m("cova_pedra", STONE_D), q, (0.55, 0.7, 0.14), 12.0 * k, 0.0, tilt=(14.0 if k % 2 else 0.0, 0))


# ---------------------------------------------------------------------------------------------------------------
# Forjas de Bronze
# ---------------------------------------------------------------------------------------------------------------
def slag_river(z, pts, w=7.0):
    """Rio de Escória: para a sim é um rio (colide; vão só onde uma estrada cruza); para o jogo, superfície plana
    `glow_lava` (regra de zonas.md) com crosta escura nas margens. Precedente: build_kharzun.lava_river."""
    poly = z.river(pts, w=w, material="glow_lava")
    z.data["water"][-1]["lava"] = True
    zone_lib.ribbon(z.coll, z.P + "escoria_crosta_%d" % len(z.rivers), poly, w + 3.6, 0.0092, z.M["patch_escoria_crosta"])
    for p in poly[::2]:
        z.data["roads"].append({"kind": "street", "w": 0, "pts": [[round(p.x, 2), round(p.y, 2)]], "r": round(w * 0.5 + 2.0, 2)})
    return poly


def slag_veins(d, starts, rnd, L=(5.0, 11.0)):
    """Veios de escória: riscos planos `glow_lava` (0,25-0,45 m) sobre uma mancha de calor escura, a partir de pontos
    `starts` = [((x, z), rumo em graus)]. Finos: não são poça nem aviso (nada de anel ou disco aceso no chão)."""
    vein, heat = d.m("glow_lava", SLAG), d.m("patch_escoria_calor", SLAG_CRUST)
    for (x, zz), deg in starts:
        n = rnd.randint(1, 2)
        for j in range(n):
            a = math.radians(deg + rnd.uniform(-28, 28))
            ll = rnd.uniform(*L)
            pts, p = [], Vector((x, zz))
            for i in range(5):
                pts.append(p.copy())
                a += rnd.uniform(-0.45, 0.45)
                p = p + Vector((math.cos(a), math.sin(a))) * (ll / 4.0)
            if not all(d.ok(q.x, q.y, 0.4, road=1.4, water=-1.5) for q in pts[1:]):
                continue
            d.strip("escoria", heat, pts, 1.7, 0.0071, 0.4, taper=True)
            d.strip("escoria", vein, pts, rnd.uniform(0.25, 0.45), 0.0112, 0.3, taper=True)


def chimney(z, d, c, h=18.0, s=1.0, k=0):
    """Chaminé de bronze (MARCO das Forjas: 18 m, brasa no topo). Base de basalto, fuste de bronze que afina, três cintas
    de latão, coroa aberta com a brasa (`glow_brasa`: o jogo põe luz, faísca e fumaça). Peça alta; colide."""
    d.tall(c)
    d.cyl("chamine", d.m("chamine_base", BASALT_D), c, 2.7 * s, 2.3 * s, 1.8, 0.0, 8, 22.5 * k)
    d.cyl("chamine", d.m("chamine_bronze_%d" % (k % 2), BRONZE if k % 2 == 0 else BRONZE_D), c, 1.75 * s, 1.15 * s, h - 3.4, 1.8, 8, 22.5 * k)
    brass = d.m("chamine_latao", BRASS)
    for f in (0.2, 0.5, 0.8):
        yy = 1.8 + (h - 3.4) * f
        rr = (1.75 - 0.6 * f) * s + 0.08
        d.cyl("chamine", brass, c, rr, rr, 0.4, yy, 8, 22.5 * k, cap=False)
    d.cyl("chamine", d.m("chamine_coroa", BRONZE_D), c, 1.15 * s, 1.75 * s, 1.3, h - 1.6, 8, 22.5 * k, cap=False)
    d.cyl("chamine", d.m("chamine_fuligem", (0.14, 0.12, 0.12)), c, 1.6 * s, 1.6 * s, 0.05, h - 0.5, 8, 22.5 * k)
    d.cyl("chamine", d.m("glow_brasa", EMBER), c, 1.3 * s, 0.25 * s, 1.5, h - 0.45, 6)
    d.tall()
    z.ob("pillar", c[0], c[1], (4.8 * s, h, 4.8 * s), visible=False)


def mother_forge(z, d, c, face):
    """Forja-Mãe (POI norte): o galpão de basalto com telhado de latão, a boca acesa, os contrafortes e, atrás, as três
    chaminés de bronze (o marco). No pátio, a bigorna-mãe. Devolve (frente, bica de escória)."""
    rot = facing(*face)
    at = lambda x, yb: loc(c, rot, x, yb)
    front = at(0.0, 13.0)
    z.patch("forja_mae", at(0.0, 9.0), 9.5, BASALT_L, y=0.0052)
    wall, roof = d.m("forja_parede", BASALT_D), d.m("forja_telhado", BRASS)
    d.tall(c)
    town_dress.gable(d, "forja_mae", wall, roof, c, 14.0, 9.0, 4.6, 7.6, rot, over=0.7)
    d.box("forja_mae", d.m("forja_cumeeira", BRONZE_D), c, (15.6, 0.3, 0.7), rot, 7.5)
    for x in (-5.0, -1.7, 1.7, 5.0):                          # respiros na cumeeira (de cima: quatro quadrados escuros com brasa)
        d.box("forja_mae", d.m("forja_cumeeira", BRONZE_D), at(x, 0.0), (1.5, 0.9, 1.5), rot, 7.4)
        d.box("forja_mae", d.m("glow_forja", FORGE_GLOW), at(x, 0.0), (0.9, 0.08, 0.9), rot, 8.3)
    for s in (-1, 1):                                         # cinta de bronze no beiral
        d.box("forja_mae", d.m("forja_cumeeira", BRONZE_D), at(0.0, s * 5.15), (15.2, 0.3, 0.3), rot, 4.45)
    for s in (-1, 1):
        for x in (2.8, 6.4):
            d.box("forja_mae", d.m("forja_contraforte", BASALT), at(s * x, 4.8), (1.1, 3.6, 1.2), rot, 0.0, tilt=(-10, 0))
    d.tall()
    d.box("forja_mae", d.m("dungeon_boca", (0.04, 0.035, 0.03)), at(0.0, 4.6), (4.4, 3.5, 0.5), rot, 0.0)
    d.box("forja_mae", d.m("glow_forja", FORGE_GLOW), at(0.0, 4.82), (3.5, 2.6, 0.1), rot, 0.05)
    d.box("forja_mae", d.m("forja_grade", IRON_D), at(0.0, 4.95), (4.0, 0.3, 0.14), rot, 2.4)
    for k, (x, yb, hh) in enumerate(((-5.6, -8.0, 18.0), (0.0, -9.6, 20.0), (5.6, -8.0, 17.0))):
        chimney(z, d, at(x, yb), hh, 1.0, k)
    an = at(5.2, 9.4)                                         # a bigorna-mãe (2,2 m)
    iron = d.m("bigorna", IRON_D)
    d.cyl("forja_mae", d.m("chamine_base", BASALT_D), an, 1.6, 1.4, 0.7, 0.0, 8)
    d.box("forja_mae", iron, an, (1.1, 1.0, 0.8), rot + 20.0, 0.7)
    d.box("forja_mae", iron, an, (2.6, 0.5, 1.0), rot + 20.0, 1.7)
    z.ob("pillar", an[0], an[1], (3.0, 2.2, 3.0), visible=False)
    for s in (-1, 1):
        d.brazier(at(s * 3.6, 7.2), 1.3, g="forja_mae")
        z.ob("pillar", *at(s * 3.6, 7.2), (1.0, 1.6, 1.0), visible=False)
    spout = at(7.6, 1.0)                                      # a bica: calha de bronze na parede oeste, que verte no veio
    d.box("forja_mae", d.m("chamine_coroa", BRONZE_D), spout, (2.0, 0.5, 0.9), rot, 1.0, tilt=(0, -14))
    d.box("forja_mae", d.m("glow_lava", SLAG), spout, (1.9, 0.06, 0.5), rot, 1.48, tilt=(0, -14))
    z.ob("house", c[0], c[1], (14.0, 7.6, 9.0), rot, visible=False, color=BASALT_D, roof=BRASS)
    z.block(c, 15.0)
    z.block(at(0.0, 9.0), 10.0)
    return front, at(9.4, 1.0)


def anointed_yard(z, d, c, r=15.0):
    """Pátio dos Ungidos (POI oeste): praça de laje escura onde os Votivos são ungidos. Fileiras de pedestais com a bacia
    de bronze, bonecos de treino com escudo de bronze, o estandarte-mor no centro (mastro de 8 m com a coroa de lâminas)
    e dois braseiros na entrada (leste). Pedestais e o mastro colidem."""
    z.patch("patio_ungidos", c, r, (0.46, 0.45, 0.46), y=0.0052)
    lt, dk = act2_dress.floor_tones(d, "patio_ungidos", (0.46, 0.45, 0.46), 0.1)
    for k in range(4):                                        # juntas das lajes: faixas em tons do chão
        zz = c[1] - r * 0.6 + k * r * 0.4
        d.strip("patio_ungidos", dk if k % 2 else lt, [Vector((c[0] - r * 0.8, zz)), Vector((c[0], zz)), Vector((c[0] + r * 0.8, zz))], 0.5, 0.0056, 0.1)
    for a0 in (20.0, 110.0, 200.0, 290.0):
        d.arc("patio_ungidos", dk, c, r - 1.2, math.radians(a0), math.radians(a0 + 62.0), 0.8, 0.0056, 0.15)
    block, br = d.m("ungido_pedestal", BASALT_D), d.m("ungido_bacia", BRONZE)
    for i in range(4):
        for j in range(4):
            q = (c[0] - 7.5 + 5.0 * j, c[1] - 9.0 + 6.0 * i + (0.0 if i < 2 else 0.0))
            if abs(q[1] - c[1]) < 3.5:
                continue                                      # a nave central fica livre (o caminho do ungido)
            d.box("ungidos", block, q, (1.3, 0.6, 1.3), 0.0, 0.0)
            d.cyl("ungidos", br, q, 0.42, 0.62, 0.34, 0.6, 8, cap=False)
            d.cyl("ungidos", d.m("altar_fundo", (0.16, 0.13, 0.12)), q, 0.56, 0.56, 0.03, 0.86, 8)
            d.solid(q[0], q[1], 1.3, 1.3, 1.0)
    for k, a in enumerate((150.0, 210.0)):
        d.drill_post(H(r - 3.0, a, c), facing(1.0, 0.0), shield=BRONZE_D)
    st = d.m("chamine_base", BASALT_D)
    mast = (c[0] - 6.0, c[1])
    d.cyl("ungidos", st, mast, 2.2, 2.0, 0.5, 0.0, 8)
    d.cyl("ungidos", st, mast, 1.5, 1.4, 0.5, 0.5, 8)
    d.tall(mast)
    d.cyl("ungidos", d.m("altar_bronze_esc", BRONZE_D), mast, 0.26, 0.18, 7.4, 1.0, 6)
    tribute_sigil(d, "ungidos", mast, 1.5, 8.6, facing(1.0, 0.0), BRONZE)
    d.cloth("ungidos", d.m("pano_ungidos", VOTIVE_RUST), mast, 1.5, 4.4, 0.0, 3.4, 0.2, "teeth", d.m("pano_ungidos_barra", VOTIVE_CLOTH))
    d.tall()
    z.ob("pillar", mast[0], mast[1], (3.6, 8.0, 3.6), visible=False)
    for s in (-1, 1):
        q = (c[0] + r - 1.0, c[1] + s * 4.6)
        d.brazier(q, 1.4, g="ungidos")
        d.solid(q[0], q[1], 1.1, 1.1, 1.6)
    z.block(c, r + 2.0)


def rubro_kennel(z, d, c, r, back=90.0):
    """Canil dos Rubros: a arena da Matilheira (chefe de campo 2, altar-mãe). Clareira em tons do chão; na beira de `back`,
    fora do raio, as baias de ferro abertas para a arena (grades tortas, corrente partida no chão: nada de coleira), os
    cochos de bronze e os ossos roídos. Nada sólido dentro."""
    arena(z, d, "canil", c, r, (0.46, 0.44, 0.45))
    iron = d.m("canil_ferro", IRON_D)
    for k in range(5):
        a = back - 56.0 + 28.0 * k
        q = H(r + 4.2, a, c)
        rot = tang(a)
        if not d.ok(q[0], q[1], 2.0, road=1.0):
            continue
        for sx in (-1.7, 1.7):                                # as laterais da baia (para a arena fica aberta)
            for sy in (-1.5, 1.5):
                d.cyl("canil", iron, loc(q, rot, sx, sy), 0.1, 0.09, 2.3, 0.0, 5)
            for yy in (0.5, 1.2, 1.9):
                d.box("canil", iron, loc(q, rot, sx, 0.0), (0.07, 0.07, 3.0), rot, yy)
        for j in range(5):                                    # o fundo: barras tortas
            d.cyl("canil", iron, loc(q, rot, -1.6 + 0.8 * j, -1.5), 0.05, 0.05, 2.2, 0.0, 4, rot, tilt=(6.0 * math.sin(j * 2.0 + k), 5.0 * math.cos(j + k)))
        d.box("canil", iron, loc(q, rot, 0.0, -1.5), (3.5, 0.1, 0.1), rot, 2.2)
        d.box("canil", d.m("canil_teto", BASALT_D), q, (3.9, 0.14, 3.4), rot, 2.3, tilt=(8, 0))
        d.solid(q[0], q[1], 3.8, 3.3, 2.4, rot)
        e = H(r + 0.9, a + 6.0, c)                            # corrente partida, largada no chão
        d.tube("canil", iron, [(e[0], 0.06, e[1]), (e[0] + 0.5, 0.1, e[1] + 0.3), (e[0] + 0.9, 0.06, e[1] - 0.1), (e[0] + 1.5, 0.08, e[1] + 0.2)], 0.06, 0.06, 4)
        if k % 2 == 0:
            d.bones(H(r + 1.4, a - 7.0, c), 4, 1.0, skull=False)
    for s in (-1, 1):                                         # cochos de bronze nas pontas do arco
        q = H(r + 3.0, back + s * 84.0, c)
        if d.ok(q[0], q[1], 1.6, road=1.0):
            d.box("canil", d.m("altar_bronze_esc", BRONZE_D), q, (3.0, 0.6, 1.1), tang(back + s * 84.0), 0.0)
            d.box("canil", d.m("altar_fundo", (0.16, 0.13, 0.12)), q, (2.7, 0.04, 0.8), tang(back + s * 84.0), 0.58)
            solid_box(z, d, q[0], q[1], 3.0, 1.1, 0.8, tang(back + s * 84.0))
        p = H(r + 2.6, back + s * 118.0, c)
        if d.ok(p[0], p[1], 0.5, road=1.2):
            d.brazier(p, 1.3, g="canil")
            d.solid(p[0], p[1], 1.0, 1.0, 1.6)
    z.block(H(r + 4.2, back, c), 8.0)


def foundry_gate(z, d, d_shut, d_open, c, face):
    """Fundição: entrada de dg_foundry (a Fundição de Almas). Bloco de basalto em dois andares com telhado de latão, duas
    chaminés de 11 m nos cantos de trás, calhas de escória descendo dos lados para duas poças planas, a escada e a boca.
    d_shut (`unless hx5_arena`): a grade de bronze descida; d_open (`if hx5_arena`): a boca acesa. Devolve (portal, frente)."""
    rot = facing(*face)
    at = lambda x, yb: loc(c, rot, x, yb)
    wall, wall_l = d.m("fundicao_parede", BASALT_D), d.m("fundicao_parede_clara", BASALT)
    d.tall(c)
    d.box("fundicao", wall, c, (13.0, 5.0, 9.0), rot, 0.0)
    d.box("fundicao", wall_l, c, (9.4, 3.0, 6.4), rot, 5.0)
    d.box("fundicao", d.m("forja_telhado", BRASS), c, (10.4, 0.4, 7.4), rot, 8.0)
    d.box("fundicao", d.m("forja_telhado", BRASS), c, (14.0, 0.3, 10.0), rot, 5.0)
    d.box("fundicao", wall, c, (9.4, 0.5, 6.4), rot, 5.3)
    tribute_sigil(d, "fundicao", at(0.0, 4.72), 1.1, 5.9, rot, BRASS)
    d.tall()
    for s in (-1, 1):
        chimney(z, d, at(s * 5.0, -5.6), 11.0, 0.7, 1 if s > 0 else 0)
        d.box("fundicao", wall_l, at(s * 3.4, 5.2), (1.2, 4.2, 1.4), rot, 0.0)            # ombreiras da boca
        g0, g1 = at(s * 6.6, 1.0), at(s * 10.0, 3.6)                                       # calha e poça
        d.strip("escoria", d.m("patch_escoria_calor", SLAG_CRUST), [Vector(g0), (Vector(g0) + Vector(g1)) * 0.5, Vector(g1)], 1.8, 0.0071, 0.2)
        d.strip("escoria", d.m("glow_lava", SLAG), [Vector(g0), (Vector(g0) + Vector(g1)) * 0.5, Vector(g1)], 0.5, 0.0112, 0.2)
        d.slab("escoria3d", d.m("escoria_crosta", SLAG_CRUST), d.m("escoria_crosta_topo", (0.34, 0.3, 0.3)), g1, 2.3, 0.16)
        d.blob("escoria", d.m("glow_lava", SLAG), g1, 1.2, 0.17, 0.2)
        d.solid(g1[0], g1[1], 3.4, 3.4, 0.6)
    for k in range(3):                                        # a escada
        d.box("fundicao", wall_l, at(0.0, 5.6 + 0.7 * k), (5.6, 0.45 - 0.15 * k, 0.8), rot, 0.0)
    d.box("fundicao", d.m("dungeon_boca", (0.04, 0.035, 0.03)), at(0.0, 4.6), (4.2, 3.9, 0.5), rot, 0.0)
    d_open.box("fundicao", d_open.m("glow_dg_foundry", FORGE_GLOW), at(0.0, 4.86), (3.4, 3.2, 0.1), rot, 0.3)
    bars = d_shut.m("fundicao_grade", BRONZE_D)
    for k in range(6):
        d_shut.box("fundicao", bars, at(-1.75 + 0.7 * k, 4.9), (0.2, 3.7, 0.2), rot, 0.3)
    for yy in (1.3, 2.9):
        d_shut.box("fundicao", bars, at(0.0, 4.9), (4.0, 0.22, 0.16), rot, yy)
    for s in (-1, 1):
        z.ob("lamp", *at(s * 4.4, 10.0), (0.4, 2.8, 0.4))
    z.ob("house", c[0], c[1], (13.0, 8.4, 9.0), rot, visible=False, color=BASALT_D, roof=BRASS)
    z.block(c, 14.0)
    return at(0.0, 7.8), at(0.0, 12.4)


def throne_gate(z, d, d_shut, d_open, arrive, out_deg):
    """Portão do Trono (garganta nordeste; passagem para throne_citadel): dois pilones de basalto de 12 m com cintas de
    bronze e brasa no topo, a verga com a coroa de lâminas quebradas, e as duas folhas de bronze: fechadas (d_shut,
    `unless hx5_foundry`) ou abertas (d_open, `if hx5_foundry`). As folhas não colidem (o portão é do PORTAL_GATES)."""
    a = math.radians(out_deg)
    out, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    at = lambda f, s: (arrive[0] + out[0] * f + side[0] * s, arrive[1] + out[1] * f + side[1] * s)
    rot = facing(-out[0], -out[1])                             # a face do portão olha para dentro do vale
    wall, br = d.m("portao_basalto", BASALT_D), d.m("portao_bronze", BRONZE)
    for s in (-1, 1):
        p = at(5.4, s * 6.4)
        d.tall(p)
        d.cyl("portao_trono", d.m("portao_basalto_claro", BASALT), p, 2.9, 2.6, 1.4, 0.0, 6, rot)
        d.cyl("portao_trono", wall, p, 2.4, 1.9, 10.6, 1.4, 6, rot)
        for f in (0.25, 0.6, 0.9):
            rr = 2.4 - 0.5 * f + 0.07
            d.cyl("portao_trono", br, p, rr, rr, 0.45, 1.4 + 10.6 * f, 6, rot, cap=False)
        d.cyl("portao_trono", d.m("glow_brasa", EMBER), p, 1.0, 0.0, 1.4, 12.0, 5)
        d.tall()
        z.ob("pillar", p[0], p[1], (5.2, 12.0, 5.2), visible=False)
        d.flag(at(2.0, s * 8.6), VOTIVE_RUST, h=6.0, rot=rot + 90.0, tatter=True, w=1.3, drop=2.6)
    mid = at(5.4, 0.0)
    d.tall(mid)
    d.box("portao_trono", wall, mid, (11.6, 1.5, 2.2), rot, 9.2)
    d.box("portao_trono", br, mid, (12.2, 0.3, 2.6), rot, 10.7)
    tribute_sigil(d, "portao_trono", loc(mid, rot, 0.0, 1.3), 1.6, 9.9, rot, BRASS)
    d.tall()
    for s in (-1, 1):
        q = at(5.4, s * 2.0)
        d_shut.box("portao_trono", d_shut.m("portao_folha", BRONZE_D), q, (3.9, 8.6, 0.5), rot, 0.0)
        for yy in (1.6, 4.2, 6.8):
            d_shut.box("portao_trono", d_shut.m("portao_cinta", BRASS), loc(q, rot, 0.0, 0.3), (3.7, 0.3, 0.14), rot, yy)
        qo = at(3.5, s * 4.6)
        d_open.box("portao_trono", d_open.m("portao_folha", BRONZE_D), qo, (3.9, 8.6, 0.5), rot + s * 78.0, 0.0)
        for yy in (1.6, 4.2, 6.8):
            d_open.box("portao_trono", d_open.m("portao_cinta", BRASS), qo, (3.7, 0.3, 0.64), rot + s * 78.0, yy)
    return at(-1.0, 4.4), at(-1.0, -4.4)


def broken_oath(z, d, c):
    """Pedra do Juramento Quebrado (santuário): dentro da roda de pedras de places.shrine, do lado oposto à trilha, o
    monólito de basalto rachado ao meio (duas metades tombando para fora) e as lâminas dos que quebraram o voto."""
    poly = z.road_polys.get("trilha_juramento_quebrado")
    e = min(poly, key=lambda q: abs((q - Vector(c)).length - 7.5)) if poly else Vector((c[0], c[1] + 7.5))
    back = math.degrees(math.atan2(c[1] - e.y, c[0] - e.x))
    q = H(3.8, back, c)
    st = d.m("juramento_pedra", BASALT_D)
    rot = tang(back)
    for s in (-1, 1):
        d.cyl("juramento", st, loc(q, rot, s * 0.75, 0.0), 0.7, 0.42, 3.3, -0.1, 5, rot, tilt=(0, s * 15.0), jitter=0.1)
    d.cyl("juramento", d.m("altar_bronze_esc", BRONZE_D), q, 0.5, 0.0, 0.5, 0.02, 6)
    d.solid(q[0], q[1], 2.6, 1.4, 3.0, rot)
    for k in range(6):
        a = back + 70.0 + 44.0 * k
        if abs((a - back) % 360.0 - 180.0) < 40.0:
            continue
        sword(d, "juramento", H(4.6, a, c), 1.2, 14.0, a, a + 90.0, blade=IRON, guard=BRONZE_D)


def basalt_columns(z, d, spots):
    """Órgãos de basalto: feixes de colunas sextavadas de alturas desencontradas (relevo pequeno do vale; colide)."""
    for i, (x, zz) in enumerate(spots):
        for k in range(6):
            q = H(0.95 if k else 0.0, 72.0 * k + 20.0 * i, (x, zz))
            hh = 1.2 + 0.55 * ((k * 3 + i) % 5)
            d.cyl("basalto", d.m("basalto_coluna_%d" % ((k + i) % 2), BASALT_D if (k + i) % 2 else BASALT), q, 0.62, 0.6, hh, -0.1, 6, 30.0 * (k % 2))
            d.cyl("basalto", d.m("basalto_topo", BASALT_L), q, 0.56, 0.5, 0.08, hh - 0.1, 6, 30.0 * (k % 2))
        d.solid(x, zz, 3.2, 3.2, 2.6)
