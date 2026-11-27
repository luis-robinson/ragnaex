"""Peças e acabamento das zonas do Ato IV, "O Enxame Vivo" (GDD design/gdd/ato4-enxame-50-55.md). Tudo em lote pelo `Dress`
(célula de 36 m, cor no vértice); a sim só recebe colisores ocultos, e só dos lotes neutros (lote com `tag` nunca colide:
o JSON da zona sai igual em qualquer estágio).

Paleta (D14): o enxame é osso-esverdeado, âmbar e verde-musgo; nada de roxo. O que é pintado no chão usa tons do PRÓPRIO
chão (`act2_dress.floor_tone_colors`); cor viva/brilho no chão é dos avisos de golpe. A brasa da Trincheira é peça 3D
(pedras de brasa, tochas), nunca um anel chapado.

Forte Semeadura (build_semeadura.py): `fort_wall`, `beacon_tower`, `granary`, `house`, `silos`, `broken_mill`,
`refugee_camp`, `seed_altar`, `trench`, `fields`, `postern` (o postigo sul de Lumeria).
"""
import math

from mathutils import Vector

import act2_dress
import town_dress
import zone_lib
from dress import Dress
from zone_lib import along

BONE_GREEN = (0.74, 0.78, 0.62)         # quitina clara
AMBER = (0.86, 0.64, 0.28)
MOSS = (0.42, 0.5, 0.3)
ASH = (0.5, 0.44, 0.35)                 # chão do vale queimado (sugestão de MapDef.ground_color)
CHAR = (0.31, 0.28, 0.26)               # anel queimado em volta do forte
CHAR_WOOD = (0.2, 0.18, 0.17)
STONE, STONE_D = (0.64, 0.64, 0.66), (0.5, 0.5, 0.54)       # cinza-pedra do forte
FORT_FLOOR = (0.56, 0.56, 0.58)
STAKE, STAKE_TIP = (0.52, 0.4, 0.28), (0.76, 0.64, 0.44)
STRAW = (0.8, 0.68, 0.4)
EMBER = (1.0, 0.56, 0.2)                # glow_brasa (o mesmo do resto do jogo)
WHEAT = (0.52, 0.7, 0.34)
WHEAT_L = (0.66, 0.78, 0.4)
AURORA = (0.3, 0.42, 0.72)
LUCID = (0.46, 0.58, 0.82)

# Pilha de planos do chão do Forte Semeadura (mm). A BIOMASSA (creep_view, GDD §7.4) é um plano a 6,6 mm: a faixa
# 6,2-7,0 fica LIVRE fora da máscara (raio do forte + 8 m, 10 m de lugar com NPC); nada novo entra nela.
Y_MOTTLE = 0.0008          # 0,8 / 1,6 / 2,4: manchas do vale
Y_BURNT = 0.0032           # anel queimado
Y_ASH = 0.0036             # cinza da Trincheira
Y_PLOT = 0.0040            # talhões de lavoura
Y_DITCH = 0.0044           # vala da Trincheira
Y_PATCH = 0.0052           # manchas de POI (Zone.patch com y explícito)
Y_FORT = 0.0060            # chão do forte e dos lugares (dentro da máscara da biomassa)


def H(r, deg, c=(0.0, 0.0)):
    return (round(c[0] + math.cos(math.radians(deg)) * r, 2), round(c[1] + math.sin(math.radians(deg)) * r, 2))


def facing(dx, dz):
    """Rotação (graus) com que o lado +yb local (porta, frente) aponta para a direção (dx, dz) do jogo."""
    return round(math.degrees(math.atan2(-dx, -dz)), 1)


def loc(c, rot, x, yb):
    """Ponto local (x, yb) de uma peça em `c` com rotação `rot` -> jogo (x, z)."""
    p = Dress._xf(c, rot, (0, 0))(x, yb, 0)
    return (p.x, -p.y)


def tang(deg):
    """Rotação que deita o eixo x local na tangente do círculo no ângulo `deg`."""
    a = math.radians(deg)
    return along(-math.sin(a), math.cos(a))


# ---------------------------------------------------------------------------------------------------------------
# forte
# ---------------------------------------------------------------------------------------------------------------
def fort_wall(z, d, c, r, gates, h=2.6, thick=1.5, seg_len=3.1):
    """Muralha circular de pedra cinza com uma fiada de estacas afiadas no topo (lote) e um colisor por trecho. Vão em
    cada portão (grau, meia-largura m), ladeado por dois torreões de pedra com alpendre de madeira e tocha."""
    m, md = d.m("forte_pedra", STONE), d.m("forte_pedra_esc", STONE_D)
    wood, tip = d.m("forte_estaca", STAKE), d.m("forte_estaca_ponta", STAKE_TIP)
    n = max(16, int(math.tau * r / seg_len))
    seg = math.tau * r / n + 0.1
    for i in range(n):
        am = math.tau * (i + 0.5) / n
        if any(zone_lib.angdiff(am, math.radians(g)) * r < hw + seg * 0.5 for g, hw in gates):
            continue
        ca, sa = math.cos(am), math.sin(am)
        p = (c[0] + ca * r, c[1] + sa * r)
        rot = along(-sa, ca)
        d.box("muro", m, p, (seg, h, thick), rot, 0.0)
        d.box("muro", md, p, (seg, 0.28, thick + 0.3), rot, h)
        if i % 3 == 0:                                        # contraforte baixo por fora
            d.box("muro", md, (p[0] + ca * 0.9, p[1] + sa * 0.9), (0.9, h * 0.6, 0.7), rot, 0.0)
        for k in (-0.33, 0.0, 0.33):                          # estacas no topo, viradas para fora
            q = (p[0] - sa * seg * k + ca * 0.38, p[1] + ca * seg * k + sa * 0.38)
            hh = 1.0 + 0.22 * ((i * 7 + int(k * 3) + 1) % 3)
            d.cyl("muro", wood, q, 0.2, 0.17, hh, h + 0.28, 5)
            d.cyl("muro", tip, q, 0.18, 0.0, 0.42, h + 0.28 + hh, 5)
        z.ob("wall", p[0], p[1], (seg, h, thick + 0.4), rot, visible=False)
    roof = d.m("forte_alpendre", (0.5, 0.36, 0.26))
    for g, hw in gates:
        da = math.degrees((hw + 1.6) / r)
        for s in (-1, 1):
            q = H(r, g + s * da, c)
            d.cyl("muro", m, q, 1.6, 1.42, h + 1.8, 0.0, 8)
            d.cyl("muro", md, q, 1.62, 1.62, 0.3, h + 1.8, 8)
            for k in range(4):                                # alpendre: quatro esteios e telhado de tábua
                e = H(1.2, 45.0 + 90.0 * k, q)
                d.cyl("muro", wood, e, 0.1, 0.1, 1.5, h + 2.1, 4)
            d.cyl("muro", roof, q, 1.95, 0.0, 1.3, h + 3.6, 4, 45.0)
            d.torch(H(1.75, g + (180.0 if s > 0 else 0.0) + 90.0, q), 2.4, g="muro")
            z.ob("pillar", q[0], q[1], (3.2, h + 1.8, 3.2), visible=False)
        # travessa do portão (lê como arco de cima, não tapa o boneco: fica a 4,6 m)
        d.box("muro", wood, H(r, g, c), (2 * hw + 1.6, 0.34, 0.5), tang(g), h + 1.9)
        d.box("muro", md, H(r, g, c), (1.0, 0.8, 0.14), tang(g), h + 2.25)


def beacon_tower(z, d, c):
    """Marco: a Torre do Farol de Fogo (16 m). Fuste de pedra cinza com contrafortes, galeria de madeira, braseiro de
    ferro sempre aceso no topo e a flâmula âmbar comprida. Peça alta (`det_alto`: translúcida na frente do boneco)."""
    d.cyl("farol", d.m("farol_base_clara", (0.7, 0.7, 0.72)), c, 5.2, 5.0, 0.12, 0.0, 12)      # calçada em volta (lê de cima)
    d.tall(c)
    st, std = d.m("forte_pedra", STONE), d.m("forte_pedra_esc", STONE_D)
    wood = d.m("forte_estaca", STAKE)
    iron = d.m("braseiro", (0.22, 0.2, 0.2))
    d.cyl("farol", std, c, 3.6, 3.4, 0.6, 0.0, 8, 22.5)
    d.cyl("farol", st, c, 3.1, 2.5, 8.6, 0.6, 8, 22.5)
    for k in range(4):                                        # contrafortes nas diagonais
        q = H(3.0, 90.0 * k + 45.0, c)
        d.box("farol", std, q, (0.9, 4.2, 1.2), -(90.0 * k + 45.0) + 90.0, 0.0, tilt=(0, 0))
    for k in range(3):                                        # faixas de pedra escura
        d.cyl("farol", std, c, 3.0 - 0.2 * k, 2.95 - 0.2 * k, 0.26, 2.6 + 2.5 * k, 8, 22.5)
    for k in range(4):                                        # seteiras
        a = 90.0 * k
        q = H(2.72, a, c)
        d.box("farol", d.m("farol_seteira", (0.16, 0.15, 0.17)), q, (0.34, 1.1, 0.2), facing(math.cos(math.radians(a)), math.sin(math.radians(a))), 5.4)
    d.cyl("farol", wood, c, 3.5, 3.5, 0.28, 9.2, 8, 22.5)     # galeria
    for k in range(8):
        q = H(3.3, 45.0 * k + 22.5, c)
        d.cyl("farol", wood, q, 0.1, 0.1, 1.0, 9.48, 4)
        d.box("farol", wood, H(3.3, 45.0 * k + 45.0, c), (2.5, 0.1, 0.1), tang(45.0 * k + 45.0), 10.38)
    d.cyl("farol", st, c, 2.3, 2.05, 3.0, 9.48, 8, 22.5)
    d.cyl("farol", std, c, 2.4, 2.6, 0.5, 12.48, 8, 22.5)
    for k in range(4):                                        # pés do braseiro
        q = H(1.5, 90.0 * k + 45.0, c)
        d.cyl("farol", iron, q, 0.12, 0.12, 0.8, 12.98, 4)
    d.cyl("farol", iron, c, 1.25, 1.9, 0.75, 13.5, 10)
    amber = d.m("pano_farol_ambar", AMBER)
    d.cloth("farol", amber, H(3.15, 90.0, c), 1.3, 5.2, 0.0, 3.9, -0.65, "swallow", None)
    d.tall()
    fire = d.m("glow_farol_fogo", (1.0, 0.62, 0.22))          # fora da malha alta: no lote `tall` o fogo perdia o brilho (vira cor no vértice)
    d.cyl("farol", fire, c, 1.55, 0.0, 2.0, 14.1, 6)
    for k in range(3):
        q = H(0.75, 120.0 * k + 30.0, c)
        d.cyl("farol", fire, q, 0.6, 0.0, 1.2 + 0.25 * k, 14.1, 5)
    z.ob("pillar", c[0], c[1], (7.0, 16.0, 7.0), visible=False)


def house(z, d, c, rot, L=5.6, W=4.2, h=2.5, wall=(0.7, 0.68, 0.66), roof=(0.46, 0.4, 0.38), name="casa"):
    """Casa/caserna baixa de duas águas (lote) + colisor oculto com a cor do telhado (minimapa)."""
    wm = d.m("parede_%d_%d" % (int(wall[0] * 100), int(wall[2] * 100)), wall)
    rm = d.m("telha_%d_%d_%d" % (int(roof[0] * 100), int(roof[1] * 100), int(roof[2] * 100)), roof)
    town_dress.gable(d, name, wm, rm, c, L, W, h, h + 1.2, rot, door=(0.4, 0.3, 0.24))
    d.box(name, d.m("chamine", (0.56, 0.54, 0.54)), loc(c, rot, L * 0.26, -W * 0.14), (0.6, 1.1, 0.6), rot, h + 0.4)
    z.ob("house", c[0], c[1], (L, h + 1.2, W), rot, visible=False, color=wall, roof=roof)


def granary(z, d, c, rot):
    """O Celeiro do forte: galpão de madeira com telhado de palha (o que sobrou da colheita está aqui)."""
    wm, rm = d.m("celeiro_tabua", (0.58, 0.44, 0.3)), d.m("celeiro_palha", STRAW)
    town_dress.gable(d, "celeiro", wm, rm, c, 9.6, 6.2, 3.2, 5.4, rot, over=0.5, door=(0.36, 0.27, 0.2))
    for sx in (-0.34, 0.34):
        d.box("celeiro", d.m("celeiro_trave", (0.4, 0.3, 0.22)), loc(c, rot, 9.6 * sx, 3.13), (0.22, 3.2, 0.12), rot, 0.0)
    for k, (x, yb) in enumerate(((-3.4, 4.3), (-2.3, 4.6), (3.2, 4.4))):
        d.sack(loc(c, rot, x, yb), 0.9 + 0.1 * k, "celeiro")
    d.hay(loc(c, rot, 4.4, 4.5), 0.8, "celeiro")
    z.ob("house", c[0], c[1], (9.6, 5.4, 6.2), rot, visible=False, color=(0.58, 0.44, 0.3), roof=STRAW)


# ---------------------------------------------------------------------------------------------------------------
# lugares
# ---------------------------------------------------------------------------------------------------------------
def silo(z, d, c, r=3.0, h=8.0, state="burnt", k=0):
    """Silo de pedra: base clara, corpo chamuscado com faixas de fuligem; `burnt` = teto só com os caibros pretos,
    `fallen` = meio corpo e o entulho, `roof` = ainda com o cone de telha (o único que sobrou)."""
    base = d.m("silo_base", (0.6, 0.57, 0.52))
    body = d.m("silo_corpo", (0.4, 0.36, 0.33))
    soot = d.m("silo_fuligem", (0.22, 0.2, 0.2))
    char = d.m("silo_caibro", CHAR_WOOD)
    if state == "fallen":
        h *= 0.42
    d.cyl("silo", base, c, r * 1.06, r, 1.3, 0.0, 10)
    d.cyl("silo", body, c, r, r * 0.96, h - 1.3, 1.3, 10, jitter=0.03 if state == "fallen" else 0.0)
    for j in range(2):                                        # fuligem: mais preta para cima
        yy = 1.3 + (h - 1.3) * (0.5 + 0.28 * j)
        d.cyl("silo", soot, c, r * 0.985 + 0.03, r * 0.97 + 0.03, (h - 1.3) * 0.2, yy, 10, cap=False)
    d.cyl("silo", soot, c, r * 0.9, r * 0.9, 0.05, h - 0.4, 10)                      # o fundo preto (de cima lê oco)
    d.box("silo", soot, H(r * 0.99, 90.0 + 25.0 * k, c), (1.2, 2.0, 0.2), tang(90.0 + 25.0 * k), 0.0)      # porta queimada
    if state == "roof":
        d.cyl("silo", d.m("silo_telha", (0.5, 0.33, 0.28)), c, r * 1.12, 0.0, 2.6, h, 10)
    elif state == "burnt":
        for j in range(7):                                    # caibros que sobraram do cone
            if j in (2, 5):
                continue
            a = 360.0 / 7 * j + 12.0 * k
            d.cyl("silo", char, H(r * 0.96, a, c), 0.11, 0.07, r * 1.25, h, 4, facing(-math.cos(math.radians(a)), -math.sin(math.radians(a))), tilt=(-52, 0))
    else:
        for j in range(5):                                    # entulho do lado que caiu
            a = 200.0 + 28.0 * j + 20.0 * k
            d.rock("silo", body if j % 2 else base, H(r + 0.8 + 0.5 * (j % 3), a, c), 0.7 + 0.15 * (j % 2), 0.0, 0.6)
        d.log("silo", char, H(r + 1.6, 250.0 + 20.0 * k, c), 0.13, 3.0, 40.0 + 30.0 * k, 0.2)
    d.rock("silo", d.m("silo_grao_queimado", (0.34, 0.28, 0.2)), H(r + 0.9, 90.0 + 25.0 * k, c), 0.9, 0.0, 0.45, sx=1.4, rot=tang(90.0 + 25.0 * k))
    z.ob("pillar", c[0], c[1], (r * 2.0, h, r * 2.0), visible=False)


def silos(z, d, c):
    """Silos Queimados (POI norte): quatro silos em arco ao norte do terreiro, carroça queimada, sacos perdidos."""
    spots = (((-11.5, -7.5), 3.0, 8.6, "burnt"), ((-3.6, -12.6), 3.3, 9.6, "roof"), ((5.2, -12.4), 3.0, 8.0, "burnt"), ((12.6, -6.4), 3.2, 8.4, "fallen"))
    for k, (o, r, h, state) in enumerate(spots):
        silo(z, d, (c[0] + o[0], c[1] + o[1]), r, h, state, k)
    d.cart((c[0] - 6.5, c[1] + 2.5), 35.0, g="silo", broken=True, color=(0.24, 0.21, 0.2))
    for k, (dx, dz) in enumerate(((4.5, -5.5), (5.6, -4.6), (-1.5, -6.5), (8.6, 1.6))):
        d.sack((c[0] + dx, c[1] + dz), 0.85, "silo", color=(0.4, 0.34, 0.26) if k % 2 else (0.7, 0.62, 0.46))
    lad = d.m("silo_escada", (0.5, 0.38, 0.26))                # escada de mão encostada no silo que ainda tem teto
    q = (c[0] - 3.6, c[1] - 9.0)
    for sx in (-0.3, 0.3):
        d.cyl("silo", lad, (q[0] + sx, q[1]), 0.05, 0.05, 6.2, 0.0, 4, 0.0, tilt=(16, 0))
    out = [(c[0] + o[0], c[1] + o[1]) for o, _r, _h, _s in spots]
    return out


def broken_mill(z, d, c, rot):
    """Moinho Partido (cabana, POI leste): torre redonda de pedra, capelo de madeira meio queimado, duas pás inteiras com o
    pano em tiras, uma partida e outra caída no chão; a casa do moleiro encostada. Devolve (ponto do NPC, frente)."""
    st, std = d.m("moinho_pedra", (0.72, 0.68, 0.6)), d.m("moinho_pedra_esc", (0.56, 0.52, 0.47))
    wood, char = d.m("moinho_madeira", (0.5, 0.38, 0.27)), d.m("moinho_queimado", CHAR_WOOD)
    sail = d.m("moinho_pano", (0.86, 0.82, 0.7))
    d.tall(c)
    d.cyl("moinho", std, c, 2.95, 2.8, 0.5, 0.0, 10)
    d.cyl("moinho", st, c, 2.7, 2.0, 6.2, 0.5, 10)
    d.cyl("moinho", std, c, 2.08, 2.08, 0.25, 6.7, 10)
    d.cyl("moinho", wood, c, 2.3, 0.4, 2.2, 6.95, 8, rot)                            # capelo
    d.cyl("moinho", char, loc(c, rot, -0.9, -0.5), 1.2, 0.2, 1.3, 7.3, 5, rot + 20.0)      # o lado queimado
    hub = loc(c, rot, 0.0, 2.45)
    d.cyl("moinho", wood, loc(c, rot, 0.0, 1.2), 0.22, 0.2, 1.5, 7.2, 6, rot, tilt=(-90, 0))
    for k, (ang, kind) in enumerate(((35.0, "full"), (125.0, "stub"), (215.0, "full"), (305.0, "gone"))):
        if kind == "gone":
            continue
        L = 5.0 if kind == "full" else 1.8
        d.box("moinho", wood, hub, (0.2, L, 0.14), rot, 7.2, tilt=(0, ang))
        if kind == "full":
            d.box("moinho", sail, hub, (1.15, L * 0.92, 0.05), rot, 7.2, tilt=(0, ang + 7.0))
            d.box("moinho", wood, hub, (1.25, 0.12, 0.09), rot, 7.2, tilt=(0, ang + 7.0))
    d.box("moinho", d.m("moinho_porta", (0.34, 0.25, 0.2)), loc(c, rot, 0.0, 2.72), (1.1, 1.9, 0.14), rot, 0.5)
    d.tall()
    fallen = loc(c, rot, 5.4, 4.2)                           # a pá caída
    d.box("moinho", wood, fallen, (5.0, 0.16, 0.2), rot + 28.0, 0.02)
    d.box("moinho", sail, loc(fallen, rot + 28.0, 0.2, 0.55), (4.4, 0.06, 1.0), rot + 28.0, 0.02)
    stone = loc(c, rot, -4.6, 3.6)                           # a mó partida
    d.cyl("moinho", std, stone, 0.95, 0.95, 0.3, 0.0, 10)
    d.cyl("moinho", st, loc(stone, rot, 0.9, 0.7), 0.95, 0.95, 0.3, 0.1, 10, rot, tilt=(18, 0))
    hc = loc(c, rot, -6.8, -1.6)
    house(z, d, hc, rot, 5.2, 4.0, 2.4, wall=(0.74, 0.68, 0.58), roof=(0.5, 0.36, 0.28), name="moinho")
    for k, (x, yb) in enumerate(((3.6, 1.8), (4.4, 0.9), (3.4, 0.6))):
        d.sack(loc(c, rot, x, yb), 0.9, "moinho", color=(0.82, 0.78, 0.66))
    z.ob("pillar", c[0], c[1], (5.6, 9.0, 5.6), visible=False)
    return loc(c, rot, 1.8, 5.2), loc(c, rot, 0.0, 6.6)


def ridge_tent(d, c, rot, col, patch=None, L=3.2, W=2.6, g="acampamento"):
    """Barraca de lona de duas águas (refugiado): de cima um retângulo de cor surrada com um remendo."""
    k = "%d_%d" % (int(col[0] * 100), int(col[2] * 100))
    cm = d.m("barraca_" + k, col)
    town_dress.gable(d, g, d.m("barraca_boca", (0.2, 0.17, 0.16)), cm, c, L, W * 0.5, 0.12, 1.75, rot, over=0.5)
    if patch:
        d.box(g, d.m("barraca_remendo_%d" % int(patch[0] * 100), patch), loc(c, rot, L * 0.18, W * 0.42), (0.7, 0.05, 0.55), rot, 0.92, tilt=(-52, 0))
    for sx in (-1, 1):
        d.cyl(g, d.m("tenda_vara", (0.36, 0.28, 0.2)), loc(c, rot, sx * (L * 0.5 + 0.4), 0.0), 0.05, 0.04, 1.95, 0.0, 4)


def refugee_camp(z, d, c, face):
    """Acampamento dos Refugiados (POI oeste, chegada de Lumeria): roda de barracas remendadas em volta do fogo de
    cozinha, varais, esteiras, a carroça de Verdália com o que deu para trazer. Devolve o ponto do NPC (a Anciã)."""
    cols = [(0.8, 0.72, 0.56), (0.68, 0.64, 0.66), (0.76, 0.62, 0.5), (0.7, 0.72, 0.6), (0.82, 0.76, 0.66), (0.62, 0.58, 0.52)]
    base = math.degrees(math.atan2(face[1], face[0]))
    tents = []
    for k in range(6):
        a = base + 52.0 + 51.0 * k                             # a boca da roda olha para `face` (a trilha)
        q = H(7.2 if k % 2 else 8.0, a, c)
        rot = facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
        ridge_tent(d, q, rot, cols[k], patch=cols[(k + 2) % 6])
        z.ob("pillar", q[0], q[1], (3.0, 1.7, 2.6), rot, visible=False)
        tents.append(q)
    d.cookfire(c, 1.1, 20.0, g="acampamento")
    z.ob("pillar", c[0], c[1], (1.6, 1.0, 1.6), visible=False)
    for k, a in enumerate((base + 100.0, base + 205.0, base + 258.0)):
        town_dress.bedroll(d, H(3.6, a, c), -a + 90.0, k, bundle=k != 1)
    d.laundry(H(10.4, base + 78.0, c), H(10.6, base + 104.0, c), 2.3)
    d.laundry(H(10.2, base + 232.0, c), H(10.6, base + 256.0, c), 2.3)
    cart = H(10.8, base - 34.0, c)
    d.cart(cart, base + 60.0, g="acampamento", color=(0.52, 0.4, 0.28), load=(0.74, 0.66, 0.5))
    z.ob("pillar", cart[0], cart[1], (2.6, 1.6, 1.8), base + 60.0, visible=False)
    d.cargo(H(9.6, base + 32.0, c), 5, 1.4, g="acampamento")
    d.sack(H(4.6, base - 60.0, c), 0.9, "acampamento")
    d.flag(H(11.6, base + 16.0, c), AURORA, h=4.6, rot=-base, tatter=True, w=1.1, drop=1.6)
    return H(3.4, base + 18.0, c), tents


def seed_altar(z, d, c, face):
    """Altar da Primeira Semente (santuário): estrado de pedra, roda de menires baixos com o vão para `face`, oferendas
    (feixes, sacas) e o único canteiro verde do vale (a primeira semente rebrotando)."""
    st, std = d.m("altar_pedra", (0.7, 0.68, 0.62)), d.m("altar_pedra_esc", (0.55, 0.53, 0.5))
    d.cyl("altar", std, c, 3.3, 3.2, 0.14, 0.0, 12)
    d.cyl("altar", st, c, 2.7, 2.6, 0.16, 0.14, 12)
    base = math.degrees(math.atan2(face[1], face[0]))
    for k in range(8):
        a = base + 22.5 + 45.0 * k
        if k in (0, 7):
            continue                                          # o vão
        q = H(6.2, a, c)
        hh = 1.6 + 0.5 * (k % 3)
        d.box("altar", st if k % 2 else std, q, (0.9, hh, 0.6), tang(a), 0.0, tilt=((k % 3 - 1) * 4.0, 0))
        d.box("altar", std, q, (1.0, 0.16, 0.7), tang(a), hh)
        z.ob("pillar", q[0], q[1], (0.9, hh, 0.9), visible=False)
    green, green_l = d.m("altar_broto", WHEAT), d.m("altar_broto_claro", WHEAT_L)
    for k in range(7):                                        # o canteiro verde atrás da pedra
        q = H(4.2, base + 180.0 - 54.0 + 18.0 * k, c)
        d.tuft("mini", green if k % 2 else green_l, q, 0.45, 0.8, 6)
    for k, a in enumerate((base + 60.0, base - 64.0, base + 120.0)):
        d.hay(H(3.9, a, c), 0.45, "altar")
        d.sack(H(4.5, a + 14.0, c), 0.7, "altar", color=(0.78, 0.7, 0.5))
    d.brazier(H(3.6, base + 28.0, c), 0.8, g="altar")
    d.brazier(H(3.6, base - 28.0, c), 0.8, g="altar")


# ---------------------------------------------------------------------------------------------------------------
# a Trincheira de Fogo
# ---------------------------------------------------------------------------------------------------------------
def trench(z, dn, d0, d1, c, r, a0, a1, gap=90.0, gap_half=5.5):
    """Arco de vala em volta do lado sul do forte, com o vão da estrada em `gap` (graus). Só visual (sem colisor: a leva
    para ali porque é o alvo da rota; o jogador e os bots cruzam em qualquer ponto).
      dn  neutro: cinza e vala em tons do chão, lenha queimada na vala, um cavalo de frisa sim, um não.
      d0  `pal_trincheira_obra` (até hx4_wall): carvão frio, tochas apagadas, pilhas de lenha e de estacas por pôr.
      d1  `pal_trincheira_pronta` (hx4_wall): brasa acesa (pedras de brasa 3D), tochas e braseiros acesos, frisa completa.
    Devolve os pontos (dentro da linha) onde ficam os sentinelas."""
    ash_c, ditch_c = (0.58, 0.55, 0.52), (0.22, 0.2, 0.19)     # cinza clara (neutra) e o fundo da vala: lê de cima nos dois estágios
    ash, ditch = dn.m("patch_vala_cinza", ash_c), dn.m("patch_vala", ditch_c)
    charw = dn.m("vala_lenha", CHAR_WOOD)
    coal = d0.m("vala_carvao", (0.17, 0.16, 0.16))
    coal1 = d1.m("vala_carvao", (0.17, 0.16, 0.16))
    ember = d1.m("glow_brasa", EMBER)
    iron0 = d0.m("braseiro", (0.22, 0.2, 0.2))
    gdeg = math.degrees(gap_half / r)
    posts = []
    for lo, hi in ((a0, gap - gdeg), (gap + gdeg, a1)):
        dn.arc("vala", ash, c, r, math.radians(lo), math.radians(hi), 7.6, y=Y_ASH, wvar=0.3, step=2.0)
        dn.arc("vala", ditch, c, r, math.radians(lo), math.radians(hi), 3.0, y=Y_DITCH, wvar=0.2, step=2.0)
        m = int(math.radians(hi - lo) * r / 1.05)              # fiada de estacas baixas na borda de fora: metade já posta (neutro),
        for j in range(m):                                    # a outra metade só com a Trincheira pronta (trechos de 6 estacas)
            a = lo + (hi - lo) * (j + 0.5) / m
            dd = dn if (j // 6) % 2 == 0 else d1
            q = H(r + 1.75, a, c)
            hh = 1.15 + 0.2 * ((j * 5) % 3)
            dd.cyl("estacada", dd.m("forte_estaca", STAKE), q, 0.17, 0.14, hh, 0.0, 5, tilt=(0, 0))
            dd.cyl("estacada", dd.m("forte_estaca_ponta", STAKE_TIP), q, 0.15, 0.0, 0.36, hh, 5)
        n = int(math.radians(hi - lo) * r / 3.0)
        for i in range(n):
            a = lo + (hi - lo) * (i + 0.5) / n
            p, po, pi = H(r, a, c), H(r + 2.5, a, c), H(r - 2.3, a, c)
            rt = tang(a)
            dn.log("vala", charw, p, 0.15, 2.0, rt + (22.0 if i % 2 else -16.0), 0.08)
            if i % 2 == 0:
                dn.spikes(H(r + 3.6, a, c), rt, 2.7)
            else:
                d1.spikes(H(r + 3.6, a, c), rt, 2.7)
            # S0: frio
            d0.rock("vala", coal, p, 0.36, 0.0, 0.5, sx=1.5, rot=rt)
            if i % 3 == 1:
                d0.cyl("tocha", d0.m("tocha_haste", (0.3, 0.24, 0.2)), pi, 0.09, 0.07, 2.4, 0.0, 5)
                d0.cyl("tocha", d0.m("tocha_copa", (0.22, 0.2, 0.2)), pi, 0.12, 0.26, 0.3, 2.4, 6)
            if i % 4 == 3:
                d0.woodpile(H(r - 3.4, a, c), rt, 3, 2.2, color=STAKE)
            # S1: aceso
            d1.rock("vala", coal1, p, 0.34, 0.0, 0.45, sx=1.5, rot=rt)
            for k in (-1, 0, 1):
                q = H(r + 0.25 * k, a + math.degrees(0.85 * k / r), c)
                d1.rock("vala", ember, q, 0.3 if k else 0.36, 0.1, 0.5)
            if i % 3 == 1:
                d1.torch(pi, 2.4)
            if i % 6 == 3:
                posts.append(H(r - 5.0, a, c))
    for s in (-1, 1):                                         # o vão da estrada: frisa em bisel e um braseiro de cada lado
        a = gap + s * (gdeg + math.degrees(1.6 / r))
        q = H(r + 1.2, a, c)
        dn.spikes(q, tang(a) + s * 35.0, 3.0)
        b = H(r - 1.2, gap + s * (gdeg - math.degrees(0.6 / r)), c)
        for k in range(3):
            e = H(0.4, 120.0 * k, b)
            d0.cyl("tocha", iron0, e, 0.06, 0.06, 0.9, 0.0, 4)
        d0.cyl("tocha", iron0, b, 0.4, 0.62, 0.4, 0.8, 8)
        d1.brazier(b, 1.0)
        d1.flag(H(r - 2.4, gap + s * (gdeg + math.degrees(1.2 / r)), c), AMBER, h=4.4, rot=-gap + 90.0, tatter=False, w=1.0, drop=1.7)
    return posts


# ---------------------------------------------------------------------------------------------------------------
# lavoura: talhões queimados (até o epílogo) / trigo verde (A Colheita Volta)
# ---------------------------------------------------------------------------------------------------------------
def plots(z, c, radii=(58.0, 73.0, 88.0), L=13.0, W=8.6, south=(24.0, 156.0)):
    """Talhões de lavoura em anéis em volta do forte, fora do setor sul (a terra depois da Trincheira é do enxame).
    Só entra o talhão inteiro livre de estrada, rio, lugar e encosta. Reserva cada um (`z.block`). Sem sorteio."""
    out = []
    for ring, rr in enumerate(radii):
        n = int(math.tau * rr / (L + 4.0))
        for i in range(n):
            deg = 360.0 * (i + 0.5) / n + 9.0 * ring
            if south[0] < deg % 360.0 < south[1]:
                continue
            p = H(rr, deg, c)
            rot = tang(deg)
            if all(z.free(*loc(p, rot, sx * L * 0.5, sy * W * 0.5), 3.4) for sx in (-1, 0, 1) for sy in (-1, 0, 1)):
                out.append((p, rot, deg))
    for p, _rot, _deg in out:
        z.block(p, L * 0.62)
    return out


def fields(dn, d_burnt, d_green, lots, L=13.0, W=8.6, rows=5):
    """dn: o chão do talhão em dois tons do próprio chão. d_burnt (`s0_restolho`): leiras de restolho preto e tocos de
    palha. d_green (`s4_trigo`): as mesmas leiras em trigo verde. Mesmos pontos nos dois lotes; nenhum colide."""
    lt, dk = act2_dress.floor_tone_colors(ASH, 0.1)
    tones = (dn.m("patch_talhao_claro", lt), dn.m("patch_talhao_esc", dk))
    stub, straw = d_burnt.m("restolho", (0.27, 0.24, 0.21)), d_burnt.m("restolho_palha", (0.56, 0.48, 0.34))
    wheat, wheat_l, earth = d_green.m("trigo", WHEAT), d_green.m("trigo_claro", WHEAT_L), d_green.m("patch_trigo_terra", (0.5, 0.42, 0.3))
    for k, (p, rot, _deg) in enumerate(lots):
        a, b = Vector(loc(p, rot, -L * 0.5, 0.0)), Vector(loc(p, rot, L * 0.5, 0.0))
        dn.strip("talhao", tones[k % 2], [a, (a + b) * 0.5, b], W, Y_PLOT, 0.08)
        d_green.strip("talhao", earth, [a, (a + b) * 0.5, b], W * 0.96, Y_PLOT + 0.0006, 0.06)
        for j in range(rows):
            yb = (j - (rows - 1) * 0.5) * (W / rows)
            q = loc(p, rot, 0.0, yb)
            d_burnt.box("campo", stub, q, (L * 0.92, 0.1, 0.42), rot, 0.0)
            d_green.box("campo", wheat if (j + k) % 2 else wheat_l, q, (L * 0.92, 0.34, 0.5), rot, 0.0)
            for t in range(6):
                e = loc(p, rot, (t - 2.5) * (L * 0.92 / 6.0) + (0.5 if j % 2 else -0.4), yb)
                if (t + j + k) % 3 == 0:
                    d_burnt.tuft("campo", straw, e, 0.3, 0.38, 4)
                d_green.tuft("campo", wheat_l if (t + j) % 2 else wheat, e, 0.36, 0.86, 5)


# ---------------------------------------------------------------------------------------------------------------
# Lumeria: o postigo sul (portal para o Forte Semeadura)
# ---------------------------------------------------------------------------------------------------------------
def postern(d, c, rot, stone=(0.9, 0.85, 0.76), stone_d=(0.76, 0.7, 0.62)):
    """Postigo: arco de pedra creme com uma porta de carvalho aberta e a passagem escura atrás, duas flâmulas dos Lúcidos
    e um marco de estrada. Só visual (lote à parte: não gasta sorteio dos outros nem cria colisor)."""
    m, md = d.m("postigo_pedra", stone), d.m("postigo_pedra_esc", stone_d)
    dark = d.m("postigo_vao", (0.16, 0.14, 0.16))
    oak = d.m("postigo_porta", (0.46, 0.34, 0.26))
    for s in (-1, 1):
        d.box("postigo", m, loc(c, rot, s * 2.1, 0.0), (1.1, 3.6, 1.2), rot, 0.0)
        d.box("postigo", md, loc(c, rot, s * 2.1, 0.0), (1.3, 0.3, 1.4), rot, 3.6)
        d.box("postigo", oak, loc(c, rot, s * 1.9, 0.9), (0.14, 2.8, 1.5), rot + s * 12.0, 0.0)        # as folhas abertas
    d.box("postigo", m, c, (5.6, 0.9, 1.2), rot, 3.9)
    d.box("postigo", md, c, (6.0, 0.28, 1.5), rot, 4.8)
    for k in (-2, 0, 2):
        d.box("postigo", m, loc(c, rot, k * 1.05, 0.0), (0.8, 0.5, 1.3), rot, 5.08)
    d.box("postigo", dark, loc(c, rot, 0.0, -0.35), (3.1, 3.9, 0.2), rot, 0.0)
    for s in (-1, 1):
        d.flag(loc(c, rot, s * 3.4, 0.9), LUCID, h=4.8, rot=rot + 90.0, tatter=False, w=1.0, drop=1.7, pole=(0.7, 0.72, 0.78))
    d.cyl("postigo", md, loc(c, rot, 3.6, 3.2), 0.3, 0.22, 0.9, 0.0, 6)                            # marco: "Verdália, ao sul"
    d.box("postigo", d.m("postigo_marco_verde", (0.62, 0.74, 0.5)), loc(c, rot, 3.6, 3.2), (0.34, 0.14, 0.34), rot, 0.9)
