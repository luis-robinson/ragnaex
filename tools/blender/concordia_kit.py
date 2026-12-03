"""Ato V — Concórdia (lendários do nível 60, GDD design/gdd/ato5-conjuntos-60.md): motivos comuns dos conjuntos
`<pre>_<b>60` (ACT5_SETS de cada <classe>_sets.py), "a última armadura da aliança": placas de bronze escurecido, pano
cinza de brasa, UM símbolo pequeno de um dos cinco povos e as CINCO FITAS (uma cor apagada por povo) num ponto que se lê de cima.

Materiais: `tint` (cor do item: bronze escurecido, as placas), `tint2` (destaque: pano cinza de brasa), `tint_glow`
(brasa baixa: frestas, braseiros, rebites acesos; GearCatalog pinta por conjunto) e fixos `m_con_brass` (latão fosco, filetes),
`m_con_iron` (ferro queimado), `m_con_rib_<povo>` (as cinco fitas, ordem de RIBBONS), `m_con_horn` (chifre/presa de Kharzun),
`m_con_leaf` (folha élfica), `m_lum_porcelain` (porcelana de Lumeria), `m_con_amber` / `m_con_chitin` (Semeadura).
Símbolos dos povos: sun (Aurora, meio-sol nascente de 5 raios) · leaf (elfos) · tusk (clãs livres de Kharzun) · plaque
(Lumeria: placa de porcelana com laço de seda) · amber (Semeadura: gota de âmbar em garras de quitina).
Originalidade (AC5-18): nada de caveira, estrela de 8 pontas nem o símbolo do deus (coroa de lâminas em volta de uma gota).
cap = calota de bronze por cima de capuz de pano (onda 2: de cima todo conjunto lê "bronze").
Tudo devolve LISTAS de malhas soltas: quem chama passa por ck._rigid(bs._outward(...), rig, osso).
"""
import math
from mathutils import Vector

import lumeria_kit as lk

BRASS = (0.62, 0.5, 0.27)
IRON = (0.19, 0.18, 0.17)
HORN = (0.84, 0.78, 0.64)
LEAF = (0.33, 0.5, 0.29)
AMBER = (0.92, 0.58, 0.12)
CHITIN = (0.3, 0.33, 0.23)
# as cinco fitas (uma cor viva por povo; a ordem é fixa em todo conjunto): Aurora, elfos, Kharzun, Lumeria, Semeadura.
# Revisão da onda 1 (GDD §7): mais saturadas, para se lerem de cima sobre o bronze e o pano cinza. Nunca vermelho/laranja de
# aviso (FxManager.DANGER carmim 0,9/0,08/0,16 e a lava): a de Kharzun é vinho-ameixa escuro (matiz ~325°, valor baixo), longe
# do carmim e do laranja; a de Semeadura é amarelo-mel, mais clara e mais amarela que o latão dos filetes.
RIBBONS = (("aurora", (0.98, 0.93, 0.72)), ("elfos", (0.2, 0.64, 0.3)), ("kharzun", (0.52, 0.17, 0.4)),
           ("lumeria", (0.3, 0.42, 0.92)), ("semeadura", (0.96, 0.76, 0.12)))

place = lk.place
cut = lk.cut
silk = lk.silk
skinned = lk.skinned
locks = lk.locks


def con_mats(ck, mats):
    import berserker_sets as bs
    return {"t": mats["tint"], "t2": mats["tint2"], "glow": bs._tint_glow(ck), "brass": ck.mat("m_con_brass", BRASS, 0.45),
            "iron": ck.mat("m_con_iron", IRON, 0.55), "rib": [ck.mat("m_con_rib_" + n, c, 0.7) for n, c in RIBBONS],
            "horn": ck.mat("m_con_horn", HORN, 0.5), "leaf": ck.mat("m_con_leaf", LEAF, 0.6),
            "porc": ck.mat("m_lum_porcelain", lk.IVORY, 0.35), "amber": ck.mat("m_con_amber", AMBER, 0.25, 0.5),
            "chitin": ck.mat("m_con_chitin", CHITIN, 0.5),
            "dark": mats["dark"], "metal": mats["metal"], "leather": mats["leather"], "bs": bs}


def five(ck, name, starts, ends, wdir, w0, w1, M, sway=(0, 0, 0), n=3, thick=0.014, knots=0.0):
    """As cinco fitas: uma de cada cor de RIBBONS, de starts[i] a ends[i] (largura no sentido wdir, ou um wdir por fita).
    knots > 0 = nó de latão desse raio na raiz de cada uma."""
    out = []
    for i in range(5):
        wd = wdir[i] if isinstance(wdir, list) else wdir
        sw = sway[i] if isinstance(sway, list) else sway
        out.append(lk.silk(ck, "%s%d" % (name, i), starts[i], ends[i], wd, w0, w1, M["rib"][i], sw, n, thick))
        if knots > 0:
            out.append(ck.ball("%s_knot%d" % (name, i), knots, starts[i], M["brass"]))
    return out


def five_arc(ck, name, c, r0, r1, a0, a1, drop, w0, w1, M, stagger=0.0, n=3, knots=0.0, sway=0.03):
    """As cinco fitas em leque: azimutes de a0 a a1 (graus; 0 = costas +Y, 90 = esquerda +X), nascem no raio r0 em volta de c
    e acabam no raio r1, drop abaixo (stagger = quanto as pares ficam mais curtas). Largura na tangente."""
    c = Vector(c)
    starts, ends, wd, sw = [], [], [], []
    for i in range(5):
        a = math.radians(a0 + (a1 - a0) * i / 4.0)
        dv = Vector((math.sin(a), math.cos(a), 0))
        starts.append(c + dv * r0)
        ends.append(c + dv * r1 + Vector((0, 0, -drop + (stagger if i % 2 else 0.0))))
        wd.append(Vector((dv.y, -dv.x, 0)))
        sw.append(dv * sway)
    return five(ck, name, starts, ends, wd, w0, w1, M, sw, n, knots=knots)


def five_bar(ck, name, c, half, drop, w, M, facing=(0, 1, 0), stagger=0.05, bar=True, n=3):
    """As cinco fitas penduradas lado a lado numa vareta de latão (meio-comprimento half) centrada em c, viradas para facing."""
    c = Vector(c)
    f = Vector(facing).normalized()
    side = Vector((f.y, -f.x, 0)).normalized()
    starts = [c + side * half * (i - 2) / 2.2 for i in range(5)]
    ends = [p + f * 0.05 + Vector((0, 0, -drop + (stagger if i % 2 else 0.0))) for i, p in enumerate(starts)]
    out = five(ck, name, starts, ends, side, w, w * 1.15, M, f * 0.025, n)
    if bar:
        out += [ck.tube(name + "_bar", c - side * half * 1.12, c + side * half * 1.12, w * 0.16, w * 0.16, M["brass"], 6),
                ck.ball(name + "_bar_a", w * 0.26, c - side * half * 1.14, M["brass"]), ck.ball(name + "_bar_b", w * 0.26, c + side * half * 1.14, M["brass"])]
    return out


def sun(ck, name, c, rad, M, facing=(0, -1, 0), rays=5, spread=70.0, ray_m=None, core=True):
    """Meio-sol nascente da Aurora (raio rad) em pé: meia-roda de latão sobre a linha do horizonte e `rays` raios curtos em
    leque só para cima (de -spread a +spread graus). core = miolo aceso (tint_glow). Nunca roda inteira de 8 pontas."""
    brass = M["brass"]
    out = lk.cut([ck.ball(name + "_disc", 1.0, (0, 0, 0), brass, (rad, rad * 0.22, rad))], (0, 0, 0), (0, 0, -1))
    out.append(ck.box(name + "_horizon", (rad * 2.9, rad * 0.3, rad * 0.2), (0, 0, -rad * 0.04), brass, rad * 0.05))
    for k in range(rays):
        a = math.radians(-spread + 2 * spread * k / (rays - 1))
        dv = Vector((math.sin(a), 0, math.cos(a)))
        out.append(ck.blade(name + "_ray%d" % k, dv * rad * 1.08, dv * rad * (1.95 if k % 2 == 0 else 1.6), rad * 0.5, rad * 0.16, ray_m or brass, (dv.z, 0, -dv.x), 0.3))
    if core:
        out += lk.cut([ck.ball(name + "_core", 1.0, (0, -rad * 0.1, 0), M["glow"], (rad * 0.5, rad * 0.22, rad * 0.5))], (0, 0, 0), (0, 0, -1))
    return lk.place(out, c, facing)


def leaf(ck, name, root, tip, width, M, wdir=(1, 0, 0), material=None, thick=0.022):
    """Folha élfica de root a tip: lâmina verde com nervura de latão."""
    root, tip = Vector(root), Vector(tip)
    w = Vector(wdir).normalized()
    nrm = (tip - root).cross(w).normalized() * thick * 0.55
    return [ck.blade(name, root, tip, width, thick, material or M["leaf"], wdir, 0.42),
            ck.tube(name + "_rib", root + nrm, root.lerp(tip, 0.92) + nrm, width * 0.07, width * 0.03, M["brass"], 4),
            ck.tube(name + "_rib_b", root - nrm, root.lerp(tip, 0.92) - nrm, width * 0.07, width * 0.03, M["brass"], 4)]


def tusk(ck, name, p0, p1, bend, r0, M, cap=False, n=4):
    """Presa/chifre dos clãs livres de Kharzun: curva de p0 a p1, aro de latão na raiz; cap = ponta serrada com tampa de latão."""
    bs = M["bs"]
    p0, p1 = Vector(p0), Vector(p1)
    out = bs._tusk(ck, name, p0, p1, bend, r0, M["horn"], n)
    ax = (p1 - p0).normalized()
    out.append(ck.tube(name + "_band", p0 + ax * r0 * 0.2, p0 + ax * r0 * 1.0, r0 * 1.2, r0 * 1.08, M["brass"], 8))
    if cap:
        out.append(ck.ball(name + "_cap", r0 * 0.5, p1, M["brass"]))
    return out


def plaque(ck, name, c, rad, M, facing=(0, -1, 0), bow=True):
    """Placa redonda de porcelana de Lumeria com aro de latão e um laço de seda (a fita de Lumeria) embaixo. Sem lágrima: a
    lágrima pintada é do conjunto do 50."""
    silk_m = M["rib"][3]
    out = [ck.ball(name + "_porc", 1.0, (0, -rad * 0.05, 0), M["porc"], (rad, rad * 0.2, rad)),
           ck.ball(name + "_rim", 1.0, (0, rad * 0.06, 0), M["brass"], (rad * 1.16, rad * 0.16, rad * 1.16)),
           ck.ball(name + "_dot", rad * 0.2, (0, -rad * 0.22, 0), M["brass"], (1, 0.5, 1))]
    if bow:
        for sx in (-1, 1):
            out += [ck.blade(name + "_bow%d" % sx, (0, -rad * 0.1, -rad * 1.05), (sx * rad * 1.05, -rad * 0.1, -rad * 0.8), rad * 0.62, rad * 0.14, silk_m, (0, 0, 1), 0.6),
                    ck.blade(name + "_tail%d" % sx, (0, -rad * 0.1, -rad * 1.05), (sx * rad * 0.55, -rad * 0.1, -rad * 2.1), rad * 0.4, rad * 0.1, silk_m, (1, 0, 0), 0.7)]
        out.append(ck.ball(name + "_bow_knot", rad * 0.2, (0, -rad * 0.14, -rad * 1.05), silk_m))
    return lk.place(out, c, facing)


def amber(ck, name, c, s, M, up=(0, 0, 1), claws=3):
    """Gota de âmbar de Semeadura (meia-altura s) presa por garras de quitina, com tampa de quitina no alto."""
    c = Vector(c)
    u = Vector(up).normalized()
    a_ = u.orthogonal().normalized()
    b_ = u.cross(a_)
    out = [ck.ball(name + "_amber", s * 0.72, c, M["amber"], (1, 1, 1.0) if abs(u.z) < 0.5 else (1, 1, 1.3)),
           ck.tube(name + "_cap", c + u * s * 0.55, c + u * s * 1.05, s * 0.6, s * 0.25, M["chitin"], 6)]
    for k in range(claws):
        a = math.tau * k / claws
        dv = a_ * math.cos(a) + b_ * math.sin(a)
        out.append(ck.tube(name + "_claw%d" % k, c + u * s * 0.7 + dv * s * 0.5, c - u * s * 0.5 + dv * s * 0.72, s * 0.16, s * 0.04, M["chitin"], 4))
    return out


def brazier(ck, name, c, s, M, legs=False):
    """Braseiro pequeno (meia-largura s): tigela de ferro queimado com aro de latão e a brasa baixa (tint_glow) dentro."""
    c = Vector(c)
    out = [ck.tube(name + "_bowl", c + Vector((0, 0, -s * 0.6)), c + Vector((0, 0, s * 0.1)), s * 0.55, s, M["iron"], 8),
           ck.tube(name + "_rim", c + Vector((0, 0, s * 0.04)), c + Vector((0, 0, s * 0.22)), s * 1.08, s * 1.08, M["brass"], 8),
           ck.ball(name + "_coal", s * 0.86, c + Vector((0, 0, s * 0.2)), M["glow"], (1, 1, 0.5))]
    for k in range(3):
        a = math.tau * (k + 0.2) / 3
        out.append(ck.ball(name + "_ember%d" % k, s * 0.32, c + Vector((math.cos(a) * s * 0.42, math.sin(a) * s * 0.42, s * 0.44)), M["glow"], (1, 1, 0.9)))
    if legs:
        out.append(ck.tube(name + "_foot", c + Vector((0, 0, -s * 1.0)), c + Vector((0, 0, -s * 0.55)), s * 0.7, s * 0.4, M["brass"], 8))
    return out


def lames(ck, name, c, r, n, M, out_dir, step=0.05, grow=0.16, squash=0.5, rim=True, mats=None):
    """Ombreira de lâminas sobrepostas: n calotas de bronze, a de cima menor, descendo e abrindo para out_dir, cada uma com
    filete de latão na borda."""
    c = Vector(c)
    o = Vector(out_dir).normalized()
    res = []
    for k in range(n):
        rk = r * (1.0 + grow * k)
        ck_ = c + o * (step * 0.9 * k) + Vector((0, 0, -step * k))
        m_ = (mats or [M["t"]])[k % len(mats or [M["t"]])]
        res.append(ck.ball(name + "_lame%d" % k, rk, ck_, m_, (1.0, 1.08, squash)))
        if rim:
            res.append(ck.tube(name + "_lame_rim%d" % k, ck_ + Vector((0, 0, -rk * squash * 0.42)), ck_ + Vector((0, 0, -rk * squash * 0.2)), rk * 1.0, rk * 0.99, M["brass"], 12))
    return res


def limbs(ck, base, mats, P, M, kind, boots_m=None, fist_m=None, ember=True):
    """Luvas e botas da família. kind: plate (braçal de bronze com cotoveleira redonda e joelheira com rebite aceso) | cloth
    (manga cinza com punho de bronze) | leather (braçadeira de bronze com duas cintas de ferro sobre faixa de pano cinza)."""
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, brass, iron, glow, bs = M["t"], M["t2"], M["brass"], M["iron"], M["glow"], M["bs"]
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        el, wr = V(j["elbow" + s]), V(j["wrist" + s])
        if kind == "plate":
            g = [ck.tube(P + "gloves_cuff" + tag, el.lerp(wr, 0.2), wr + V((0, 0, 0.01)), 0.086, 0.118, t, 12),
                 ck.tube(P + "gloves_rim" + tag, wr + V((0, 0, 0.0)), wr + V((0, 0, 0.03)), 0.126, 0.126, brass, 12),
                 ck.tube(P + "gloves_wrap" + tag, el.lerp(wr, 0.16), el.lerp(wr, 0.34), 0.084, 0.094, t2, 12),
                 ck.ball(P + "gloves_cop" + tag, 0.075, el + V((sx * 0.02, 0.02, 0)), t, (1.0, 1.0, 0.85)),
                 ck.tube(P + "gloves_cop_rim" + tag, el + V((sx * 0.02, 0.02, -0.02)), el + V((sx * 0.02, 0.02, 0.0)), 0.08, 0.08, brass, 10)]
            if ember:
                g.append(ck.ball(P + "gloves_ember" + tag, 0.022, el.lerp(wr, 0.62) + V((sx * 0.112, -0.02, 0)), glow, (0.6, 1.0, 1.5)))
        elif kind == "cloth":
            g = [ck.tube(P + "gloves_sleeve" + tag, el.lerp(wr, 0.2), wr + V((0, 0, -0.012)), 0.074, 0.112, t2, 12),
                 ck.tube(P + "gloves_cuff" + tag, wr + V((0, 0, 0.03)), wr + V((0, 0, -0.02)), 0.116, 0.118, t, 12),
                 ck.tube(P + "gloves_cuff_rim" + tag, wr + V((0, 0, 0.03)), wr + V((0, 0, 0.045)), 0.112, 0.112, brass, 12)]
            if ember:
                g.append(ck.ball(P + "gloves_ember" + tag, 0.02, wr + V((sx * 0.115, -0.02, 0.005)), glow, (0.6, 1.0, 1.3)))
        else:
            g = [ck.tube(P + "gloves_wrap" + tag, el.lerp(wr, 0.12), wr + V((0, 0, 0.0)), 0.068, 0.08, t2, 10),
                 ck.tube(P + "gloves_bracer" + tag, el.lerp(wr, 0.32), el.lerp(wr, 0.92), 0.08, 0.09, t, 10),
                 ck.tube(P + "gloves_band0" + tag, el.lerp(wr, 0.36), el.lerp(wr, 0.46), 0.087, 0.089, iron, 10),
                 ck.tube(P + "gloves_band1" + tag, el.lerp(wr, 0.78), el.lerp(wr, 0.88), 0.093, 0.095, iron, 10)]
            if ember:
                g.append(ck.ball(P + "gloves_ember" + tag, 0.018, el.lerp(wr, 0.62) + V((sx * 0.09, -0.02, 0)), glow, (0.6, 1.0, 1.4)))
        ck._rigid(bs._outward(g), rig, "forearm" + s)
        hc = V(ck.hand_center(base, s))
        fm = fist_m or (t if kind == "plate" else (t2 if kind == "cloth" else M["leather"]))
        fist = [ck.ball(P + "gloves_fist" + tag, b["hand"] * (1.42 if kind == "plate" else 1.18), hc, fm, (1, 1, 1.1))]
        if kind == "plate":
            fist.append(ck.box(P + "gloves_knuckle" + tag, (0.085, 0.03, 0.03), hc + V((sx * 0.01, -0.066, 0.025)), brass, 0.008))
        ck._rigid(fist, rig, "hand" + s)
    ck.armor_piece(body, rig, P + "boots_shell", "boots", boots_m or (t if kind == "plate" else iron), 0.026 if kind == "plate" else 0.02, 0.015)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        kn, an = V(j["knee" + s]), V(j["ankle" + s])
        k = [ck.tube(P + "boots_cuff" + tag, an + V((0, 0, 0.06)), an + V((0, 0, 0.096)), 0.09, 0.096, brass, 12)]
        if kind == "plate":
            k += [ck.ball(P + "boots_knee" + tag, 0.078, kn + V((0, -0.075, 0.01)), t, (1.05, 0.7, 1.0)),
                  ck.tube(P + "boots_knee_rim" + tag, kn + V((0, -0.06, 0.01)), kn + V((0, -0.072, 0.01)), 0.086, 0.086, brass, 10)]
            if ember:
                k.append(ck.ball(P + "boots_knee_ember" + tag, 0.024, kn + V((0, -0.132, 0.01)), glow, (1.0, 0.6, 1.0)))
        else:
            k.append(ck.tube(P + "boots_wrap" + tag, an + V((0, 0, 0.096)), an + V((0, 0, 0.125)), 0.088, 0.08, t2 if kind == "cloth" else t, 10))
            if ember:
                k.append(ck.ball(P + "boots_ember" + tag, 0.018, an + V((0, -0.09, 0.078)), glow, (0.8, 0.6, 1.2)))
        ck._rigid(bs._outward(k), rig, "shin" + s)


def cap_pt(c, r, hood_r, ang, y=0.0, z0=0.55, k=1.0):
    """Ponto na linha do meio da calota de `cap` (ang em graus a partir do alto; negativo = testa, positivo = nuca)."""
    a = math.radians(ang)
    return Vector(c) + Vector((0, y * r + math.sin(a) * hood_r * 0.95 * k, z0 * r + math.cos(a) * (hood_r + 0.07 * r - z0 * r) * k))


def cap(ck, name, c, r, hood_r, M, y=0.0, z0=0.55, rim=True, seam=None, studs=0, wide=1.0):
    """Calota de bronze por cima de um capuz de pano (onda 2, GDD §8.1: de cima o conjunto lê "bronze"). hood_r = raio de
    FORA do capuz (raio da casca + espessura): a calota é um elipsoide um pouco mais estreito que o capuz e mais alto, que
    sai dele do meio da cabeça para cima (sem borda serrilhada). rim = aba de latão; seam = (a0, a1, n) costura de latão na
    linha do meio; studs = n rebites de latão no alto."""
    c = Vector(c)
    a_, h = hood_r * 0.95, hood_r + 0.07 * r - z0 * r
    cc_ = c + Vector((0, y * r, z0 * r))
    out = [ck.ball(name, 1.0, cc_, M["t"], (a_ * wide, a_ * 1.02, h))]          # wide < 1 = faixa de bronze só na linha do meio (o pano aparece dos lados)
    if rim and wide >= 1.0:
        out.append(ck.tube(name + "_rim", cc_ + Vector((0, 0, -r * 0.1)), cc_ + Vector((0, 0, r * 0.0)), a_ * 1.035, a_ * 1.02, M["brass"], 18))
    if seam:
        a0, a1, n = seam
        for k in range(n):
            out.append(ck.tube("%s_seam%d" % (name, k), cap_pt(c, r, hood_r, a0 + (a1 - a0) * k / n, y, z0, 1.02), cap_pt(c, r, hood_r, a0 + (a1 - a0) * (k + 1) / n, y, z0, 1.02), r * 0.06, r * 0.06, M["brass"], 5))
    for k in range(studs):
        out.append(ck.ball("%s_stud%d" % (name, k), r * 0.085, cap_pt(c, r, hood_r, -44 + 88 * k / max(1, studs - 1), y, z0, 1.02), M["brass"]))
    return out


def ring(ck, name, c, rad, thick, material, axis=(0, 1, 0), n=12, a0=0.0, a1=360.0):
    """Aro (ou arco de a0 a a1 graus) de raio rad em volta de c, no plano perpendicular a axis, em n trechos retos."""
    c = Vector(c)
    ax = Vector(axis).normalized()
    u = ax.orthogonal().normalized() if abs(ax.z) > 0.9 else ax.cross(Vector((0, 0, 1))).normalized()
    v = ax.cross(u)
    out = []
    for k in range(n):
        b0 = math.radians(a0 + (a1 - a0) * k / n)
        b1 = math.radians(a0 + (a1 - a0) * (k + 1) / n)
        out.append(ck.tube("%s%d" % (name, k), c + (u * math.cos(b0) + v * math.sin(b0)) * rad, c + (u * math.cos(b1) + v * math.sin(b1)) * rad, thick, thick, material, 6))
    return out


def urn(ck, name, c, s, M, band=3):
    """Urna de porcelana de Lumeria (meia-altura s) de pé em c: bojo, gargalo, tampa de latão e uma faixa de seda (fita `band`)."""
    c = Vector(c)
    V = Vector
    return [ck.ball(name + "_belly", s * 0.74, c + V((0, 0, -s * 0.12)), M["porc"], (1, 1, 1.05)),
            ck.tube(name + "_neck", c + V((0, 0, s * 0.45)), c + V((0, 0, s * 0.8)), s * 0.42, s * 0.5, M["porc"], 8),
            ck.tube(name + "_lid", c + V((0, 0, s * 0.8)), c + V((0, 0, s * 0.98)), s * 0.58, s * 0.3, M["brass"], 8),
            ck.ball(name + "_knob", s * 0.16, c + V((0, 0, s * 1.06)), M["brass"]),
            ck.tube(name + "_foot", c + V((0, 0, -s * 1.0)), c + V((0, 0, -s * 0.76)), s * 0.5, s * 0.36, M["brass"], 8),
            ck.tube(name + "_sash", c + V((0, 0, -s * 0.22)), c + V((0, 0, 0.0)), s * 0.76, s * 0.76, M["rib"][band], 10)]
