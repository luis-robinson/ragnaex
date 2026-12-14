"""Masmorras Temáticas (design/gdd/masmorras-tematicas.md §3.2/§11; T4 a, metade B) — chefes finais e secretos da Biblioteca
Velada, do Santuário Afogado e das Profundas de Durgrim. Todos de peças rígidas (uma malha por osso, lp.export_glb), desenhos
nossos; nada de caveira nem estrela de 8 pontas. Tons mais escuros que o alvo (o toon do jogo clareia); só os materiais
`glow_<id>_*` brilham (energia GLOW_E).

  mob_tdg_library_secret  O Índice: golem de livros. Pernas e tronco de tomos empilhados, um grimório atravessado no peito
                          com um fichário de gavetas na barriga, a CABEÇA é um livro aberto em V (as capas `cover_r/l`
                          abrem e fecham) com a runa acesa no meio (`core`), capa de páginas nas costas (`cape`), dedos de
                          abas de fichário coloridas, e folhas soltas em volta (`pages`, 4 vezes simétricas: giram 90° por
                          laço). `summon` = as folhas se espalham (cópias).
  mob_tdg_temple_final    Nhaal, a Deusa de Coral: parada. Tronco sereno de pele verde-mar saindo de uma cauda de peixe
                          ENROLADA num trono de coral (tudo no `root`, cortado rente ao chão), halo de coral atrás da cabeça,
                          cabelo de algas (`hair`), tridente-cajado na mão +X (osso `fore_r`), a pérola acesa flutuando na
                          mão -X (`pearl`), nadadeira da cauda (`fin`), espelho d'água em volta (`tide`) e bolhas (`bubbles`).
                          `cast_ground` = maré alta (o espelho d'água abre), `summon` = bolhas.
  mob_tdg_temple_secret   O Peixe Que Sonha: flutua (a malha nasce no ar em FISH_Z; nenhum clipe ergue o `root`). Peixe
                          antigo, gordo e lento, olhos-lanterna meio fechados (`core` = olhos acesos, `lids` = pálpebras),
                          beiço e queixo (`jaw`), barbilhões, escamas com cracas, coral no dorso, vela rasgada (`dorsal`),
                          cauda em dois ossos e as bolhas de sonho que sobem do focinho (`dream`, no `root`).
                          `summon` = sonha (fecha os olhos, as bolhas incham); `shout` = acorda (olhos escancarados).
  mob_tdg_deep_final      Durgrim, o Coração-Forja: construto anão. Fornalha de ferro como tronco com a porta do coração
                          (`door_r/l` abrem; `core` = o coração aceso), foles nos ombros (`bellow_r/l`, escala y = sopra),
                          braço-martelo (+X, `fore_r`), braço-tenaz (-X), elmo de anão com barba de placas, chaminés nas costas.
                          `cast_ground` = a forja abre; `slam` = martelo no chão.
  mob_tdg_deep_secret     O Rei Sob a Pedra: parado. Rei anão de pedra fundido ao trono-rocha (base, encosto, braços do trono
                          e as pernas no `root`, cortados rente ao chão), coroa de cristais brutos acesos (`crown`), barba de
                          lajes (`beard`), punhos sobre os braços do trono e os DOIS PILARES-ALAVANCA à frente (`lever_r/l`,
                          pivô dentro do calombo parado). `summon` = puxa as duas alavancas; `cast_ground` = murro duplo, o
                          entulho (`rubble`) salta.

Clipes (todo osso com chave de rot/loc/escala em todo clipe, lumeria_bosses._sclip): idle run hit die dash jump + todos os
de ck.MOB_BOSS_KEEP + attack cast block maul pounce slam roar brace, de 6 gestos por família (swarm_bosses.FAMILIES: o impacto
cai no quadro de EntityView.IMPACT_FRAME) e alguns próprios por chefe (`own`). Parados (Nhaal, Rei): `run` = `idle` agitado,
`dash`/`jump` = um tranco do tronco. `_plant` é a rede do chão: tem de sair vazio fora do `die`.

    import mob_kit; mob_kit.build_all(r"<abs>/assets/models", only=set(theme_bosses_b.BUILDERS))
Prévia e conta de chão sem janela:
    blender -b --factory-startup --python tools/blender/swarm_bosses_preview.py -- --module=theme_bosses_b --out=<abs>
        [--only=...] [--poses=idle:1,attack:5] [--ground] [--export=<abs assets/models>]
"""
import math
import random

import bmesh
import bpy                      # noqa: F401
from mathutils import Euler, Vector

import chibi_kit as ck
import mob_kit as mk
import lumeria_bosses as lb
import swarm_bosses as sb

V = Vector
Z0 = (0, 0, 0)
ONE = (1, 1, 1)
_Parts, _sweep, _vine, _cr, _hoop, _flat, _sclip = lb._Parts, lb._sweep, lb._vine, lb._cr, lb._hoop, lb._flat, lb._sclip
K, _lp, _families, _plant, _floor, _tilt, _aim, _dome, _limb3, _pol, _add3, FR = sb.K, sb._lp, sb._families, sb._plant, sb._floor, sb._tilt, sb._aim, sb._dome, sb._limb3, sb._pol, sb._add3, sb.FR

GLOW_E = 1.5
BURIED = {}


def _mk(cid, table):
    """table = {nome: (cor[, rugosidade])} -> materiais m_<cid>_<nome>."""
    return {n: ck.mat("m_%s_%s" % (cid, n), v[0], v[1] if len(v) > 1 else 0.85) for n, v in table.items()}


def _glow(cid, n, col, e=GLOW_E):
    return ck.mat("glow_%s_%s" % (cid, n), col, 0.4, e)


# ---------------------------------------------------------------------------
# helpers de malha
# ---------------------------------------------------------------------------
def _xf(objs, c=Z0, rot=Z0):
    """Gira (graus, XYZ) em volta da origem e leva a c."""
    m = Euler([math.radians(a) for a in rot], "XYZ").to_matrix()
    c = V(c)
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for v in o.data.vertices:
            v.co = m @ v.co + c
    return objs


def _bx(name, size, c, material, rot=None, bevel=0.0):
    o = _flat(ck.box(name, size, Z0 if rot else c, material, bevel))
    if rot:
        _xf([o], c, rot)
    return o


def _puddle(name, c, radii, z, material, a0=0.0, skirt=1.04):
    """Poça de contorno irregular (um raio por vértice da borda), tampo plano em z e saia até o chão. Sem aro: não pode ler como marca de chão."""
    bm_ = bmesh.new()
    n = len(radii)
    pt = lambda i, k, zz: (c[0] + math.cos(a0 + math.tau * i / n) * radii[i] * k, c[1] + math.sin(a0 + math.tau * i / n) * radii[i] * k, zz)
    mid = bm_.verts.new((c[0], c[1], z))
    top = [bm_.verts.new(pt(i, 1.0, z)) for i in range(n)]
    bot = [bm_.verts.new(pt(i, skirt, 0.0)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm_.faces.new((mid, top[i], top[j]))
        bm_.faces.new((top[i], bot[i], bot[j], top[j]))
    return _flat(ck.mesh_from(name, bm_, material))


def _slab(name, a, b, w, t, material, wdir=(1, 0, 0), w1=None):
    """Placa retangular de a até b (largura w em a, w1 em b, no sentido wdir; espessura t)."""
    a, b = V(a), V(b)
    ax = (b - a).normalized()
    wd = V(wdir) - ax * V(wdir).dot(ax)
    wd = wd.normalized() if wd.length > 1e-4 else ax.orthogonal().normalized()
    n = ax.cross(wd).normalized() * t * 0.5
    w1 = w if w1 is None else w1
    bm_ = bmesh.new()
    pts = [a - wd * w * 0.5, a + wd * w * 0.5, b + wd * w1 * 0.5, b - wd * w1 * 0.5]
    top = [bm_.verts.new(p + n) for p in pts]
    bot = [bm_.verts.new(p - n) for p in pts]
    bm_.faces.new(top)
    bm_.faces.new(bot[::-1])
    for i in range(4):
        k = (i + 1) % 4
        bm_.faces.new((top[i], bot[i], bot[k], top[k]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    return _flat(ck.mesh_from(name, bm_, material))


def _fan(name, root, axis, spread, n, length, width, span, mats, thick=0.04, mid=0.6, jag=0.0, rnd=None):
    """Leque de n lâminas saindo de root no plano (axis, spread), abertas em `span` graus em volta de axis."""
    root, ax, sp = V(root), V(axis).normalized(), V(spread).normalized()
    out = []
    for i in range(n):
        a = math.radians(span) * ((i / (n - 1)) - 0.5) if n > 1 else 0.0
        d = ax * math.cos(a) + sp * math.sin(a)
        ln = length * (1.0 - (jag * rnd.random() if rnd else 0.0))
        out.append(_flat(ck.blade("%s%d" % (name, i), root, root + d * ln, width, thick, mats[i % len(mats)], sp * math.cos(a) - ax * math.sin(a), mid)))
    return out


def _crystal(name, base, tip, r, material, n=5):
    """Cristal bruto: prisma que afina + ponta."""
    base, tip = V(base), V(tip)
    mid = base + (tip - base) * 0.68
    return [_flat(ck.tube(name + "_a", base, mid, r * 0.72, r, material, n)), _flat(ck.tube(name + "_b", mid, tip, r, r * 0.06, material, n))]


def _book(name, w, d, h, cover, paper, gold=None, spine=-1):
    """Tomo deitado na origem: w em X, d em Y, h = grossura em Z; lombada no lado `spine` de X; fitas douradas na lombada."""
    t = min(0.06, w * 0.14)
    ct = h * 0.17
    out = [_bx(name + "_top", (w, d, ct), (0, 0, h * 0.5 - ct * 0.5), cover), _bx(name + "_bot", (w, d, ct), (0, 0, -h * 0.5 + ct * 0.5), cover),
           _bx(name + "_spine", (t, d, h), (spine * (w - t) * 0.5, 0, 0), cover),
           _bx(name + "_pages", (w - t - 0.04, d - 0.07, h - ct * 2), (spine * (0.04 - t) * 0.5 * -1 + spine * 0.0, 0, 0), paper)]
    if gold:
        for sy in (-1, 1):
            out.append(_bx("%s_band%d" % (name, sy), (t + 0.025, d * 0.1, h + 0.025), (spine * (w - t) * 0.5, sy * d * 0.3, 0), gold))
    return out


# ---------------------------------------------------------------------------
# helpers de clipe
# ---------------------------------------------------------------------------
def _arms(seq):
    """Braços de 2 ossos de pé pendurados (`arm_r/fore_r` = +X, `arm_l/fore_l` = -X).
    seq = [(quadro, R, L)], R/L = (frente°, fora°, dobra°[, gira°]); sem L = espelho de R."""
    d = {"arm_r": [], "fore_r": [], "arm_l": [], "fore_l": []}
    for q in seq:
        f, R = q[0], q[1]
        L = q[2] if len(q) > 2 else R
        d["arm_r"].append(K(f, (-R[0], R[3] if len(R) > 3 else 0, R[1])))
        d["fore_r"].append(K(f, (-R[2], 0, 0)))
        d["arm_l"].append(K(f, (-L[0], -(L[3] if len(L) > 3 else 0), -L[1])))
        d["fore_l"].append(K(f, (-L[2], 0, 0)))
    return d


def _legs_loop(n, step, amp, lift, phase=0.0):
    """Passada: pernas de pé com o pivô no quadril (filhas do root); o pé sobe `lift` m por grau para não furar o chão."""
    s = math.sin
    return {"leg_r": _lp(n, step, lambda ph: ((-amp * s(ph + phase), 0, 0), (0, lift * abs(amp * s(ph + phase)), 0), ONE)),
            "leg_l": _lp(n, step, lambda ph: ((amp * s(ph + phase), 0, 0), (0, lift * abs(amp * s(ph + phase)), 0), ONE))}


def _sc(seq):
    return [K(f, sc=v) for f, v in seq]


# ---------------------------------------------------------------------------
# O Índice (Biblioteca Velada, secreto): golem de livros
# ---------------------------------------------------------------------------
IDX_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.95), (0, 0, 1.15), "root"),
    "chest": ((0, 0, 1.58), (0, 0, 1.78), "body"),
    "head": ((0, 0.1, 2.14), (0, 0.1, 2.34), "chest"),
    "cover_r": ((0, 0.14, 2.3), (0, 0.14, 2.5), "head"),         # rot y > 0 = a capa +X abre
    "cover_l": ((0, 0.14, 2.3), (0, 0.14, 2.5), "head"),
    "core": ((0, -0.2, 2.56), (0, -0.2, 2.76), "head"),          # a runa acesa (escala)
    "cape": ((0, 0.44, 2.04), (0, 0.44, 2.24), "chest"),         # rot x > 0 = a barra abre para trás
    "arm_r": ((0.94, 0, 1.98), (0.94, 0, 2.18), "chest"),
    "fore_r": ((1.0, 0, 1.36), (1.0, 0, 1.56), "arm_r"),
    "arm_l": ((-0.94, 0, 1.98), (-0.94, 0, 2.18), "chest"),
    "fore_l": ((-1.0, 0, 1.36), (-1.0, 0, 1.56), "arm_l"),
    "leg_r": ((0.32, 0, 0.92), (0.32, 0, 1.12), "root"),
    "leg_l": ((-0.32, 0, 0.92), (-0.32, 0, 1.12), "root"),
    "pages": ((0, 0, 1.3), (0, 0, 1.5), "root"),                 # folhas soltas (4 vezes simétricas)
}
IDX_LIFT = 0.008


def library_index(cid="mob_tdg_library_secret"):
    arm = mk.lp.make_armature("rig_" + cid, IDX_BONES)
    M = _mk(cid, {"wine": ((0.4, 0.17, 0.2),), "teal": ((0.16, 0.34, 0.36),), "ochre": ((0.58, 0.42, 0.17),), "navy": ((0.17, 0.21, 0.36),),
                  "green": ((0.23, 0.34, 0.2),), "paper": ((0.78, 0.71, 0.54), 0.95), "paper_d": ((0.62, 0.55, 0.4), 0.95), "gold": ((0.7, 0.55, 0.22), 0.45),
                  "ink": ((0.1, 0.09, 0.12), 0.7), "wood": ((0.36, 0.25, 0.16),), "wood_l": ((0.5, 0.37, 0.24),), "ribbon": ((0.6, 0.26, 0.3),),
                  "tab0": ((0.72, 0.42, 0.28),), "tab1": ((0.3, 0.56, 0.5),), "tab2": ((0.76, 0.62, 0.26),), "tab3": ((0.48, 0.4, 0.62),)})
    rune = _glow(cid, "rune", (0.55, 0.72, 1.0))
    rnd = random.Random(31)
    P = _Parts()
    pp, gd = M["paper"], M["gold"]
    # ---------------- pernas: tomos empilhados sobre um tomo-pé ----------------
    for sx, bone in ((1, "leg_r"), (-1, "leg_l")):
        x = sx * 0.32
        P.add(bone, _xf(_book("foot", 0.66, 0.46, 0.16, M["navy"], pp, gd), (x, -0.1, 0.085), (0, 0, 90)))
        for k, (cv, z) in enumerate(((M["wine"], 0.3), (M["ochre"], 0.535), (M["teal"], 0.77))):
            P.add(bone, _xf(_book("shin%d" % k, 0.4, 0.42, 0.23, cv, pp, gd, 1 if k % 2 else -1), (x, 0.0, z), (0, 0, sx * (9 - 9 * k))))
    # ---------------- tronco: três tomos + fichário de gavetas ----------------
    for k, (w, d, h, cv, z, yaw) in enumerate(((1.02, 0.74, 0.26, M["green"], 1.04, 6), (0.94, 0.7, 0.22, M["wine"], 1.28, 173), (1.0, 0.72, 0.2, M["navy"], 1.49, 4))):
        P.add("body", _xf(_book("tome%d" % k, w, d, h, cv, pp, gd), (0, 0, z), (0, 0, yaw)))
    P.add("body", _bx("cabinet", (0.74, 0.18, 0.5), (0, -0.43, 1.22), M["wood"]))
    for i in range(3):
        for j in range(2):
            x, z = (i - 1) * 0.235, 1.1 + j * 0.235
            P.add("body", _bx("drawer%d%d" % (i, j), (0.2, 0.04, 0.19), (x, -0.53, z), M["wood_l"]), _bx("pull%d%d" % (i, j), (0.08, 0.035, 0.035), (x, -0.56, z - 0.02), gd),
                  _bx("label%d%d" % (i, j), (0.1, 0.02, 0.05), (x, -0.552, z + 0.05), pp))
    # ---------------- peito: grimório atravessado (lombada para a frente), ombros, fecho ----------------
    P.add("chest", _xf(_book("grimoire", 0.86, 1.56, 0.46, M["teal"], pp, gd), (0, 0, 1.82), (0, 0, 90)))
    P.add("chest", _bx("clasp", (0.3, 0.06, 0.3), (0, -0.45, 1.82), gd, (0, 45, 0)), mk.blob("clasp_gem", 1.0, (0, -0.49, 1.82), rune, (0.08, 0.04, 0.08), 1))
    for sx in (1, -1):
        P.add("chest", _xf(_book("pauldron%d" % sx, 0.52, 0.66, 0.28, M["ochre"], pp, gd, sx), (sx * 0.9, 0, 2.16), (0, sx * 12, 0)))
    P.add("chest", _xf(_book("neck", 0.44, 0.4, 0.14, M["wine"], pp), (0, 0.08, 2.12), (0, 0, 20)))
    # ---------------- cabeça: livro aberto em V, runa no meio, fita marca-página ----------------
    P.add("head", _bx("spine", (0.14, 0.1, 0.8), (0, 0.17, 2.58), M["navy"]), _bx("spine_band0", (0.17, 0.12, 0.06), (0, 0.17, 2.82), gd), _bx("spine_band1", (0.17, 0.12, 0.06), (0, 0.17, 2.34), gd),
          _slab("ribbon", (0.05, 0.05, 2.2), (0.12, -0.5, 1.84), 0.12, 0.02, M["ribbon"], (1, 0, 0), 0.09))
    for sx, bone in ((1, "cover_r"), (-1, "cover_l")):
        objs = [_bx("cover", (0.6, 0.05, 0.78), (sx * 0.3, 0, 0), M["navy"]), _bx("leaf", (0.54, 0.08, 0.7), (sx * 0.3, -0.06, 0), pp),
                _bx("corner_t", (0.14, 0.06, 0.14), (sx * 0.53, 0.0, 0.32), gd), _bx("corner_b", (0.14, 0.06, 0.14), (sx * 0.53, 0.0, -0.32), gd)]
        for k in range(4):
            objs.append(_bx("line%d" % k, (0.38 - 0.08 * (k % 2), 0.02, 0.035), (sx * (0.3 - 0.04 * (k % 2)), -0.105, 0.24 - 0.15 * k), M["ink"]))
        P.add(bone, _xf(objs, (0, 0.14, 2.58), (0, 0, -sx * 52)))
    P.add("core", mk.blob("rune", 1.0, (0, -0.2, 2.6), rune, (0.13, 0.09, 0.2), 2), _hoop("rune_ring", (0, 0, 0), 0.24, 0.025, rune, 10, 4))
    ring = P.by["core"][-1]
    for v in ring.data.vertices:                                                             # aro deitado -> de pé, virado para a frente
        v.co = V((v.co.x, -0.2 + v.co.z, 2.6 + v.co.y))
    # ---------------- capa de páginas ----------------
    for i in range(-3, 4):
        top = V((i * 0.2, 0.46 - 0.02 * abs(i), 2.04))
        bot = V((i * 0.33, 0.86 - 0.07 * abs(i), 0.5 + 0.07 * abs(i) + 0.05 * (i % 2)))
        wd = V((1, 0.12 * i, 0))
        P.add("cape", _slab("leaf%d" % i, top, bot, 0.3, 0.03, M["paper" if i % 2 == 0 else "paper_d"], wd, 0.42))
        m0, m1 = top.lerp(bot, 0.3), top.lerp(bot, 0.38)
        P.add("cape", _slab("glyph%d" % i, m0 + V((0, 0.02, 0)), m1 + V((0, 0.02, 0)), 0.2, 0.035, M["ink"], wd))
        m0, m1 = top.lerp(bot, 0.55), top.lerp(bot, 0.6)
        P.add("cape", _slab("glyph_b%d" % i, m0 + V((0, 0.02, 0)), m1 + V((0, 0.02, 0)), 0.26, 0.035, M["ink"], wd))
    P.add("cape", _bx("cape_rod", (1.5, 0.07, 0.07), (0, 0.45, 2.05), gd))
    # ---------------- braços: tomos de pé, mão de abas de fichário ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        x0, x1 = sx * 0.94, sx * 1.0
        P.add("arm_" + sfx, _xf(_book("upper", 0.38, 0.5, 0.36, M["wine"], pp, gd, sx), (x0, 0, 1.68), (90, 0, 0)), _flat(mk.blob("elbow", 1.0, (x1, 0, 1.36), gd, (0.15, 0.15, 0.15), 1)))
        hand = [_xf(_book("fore", 0.44, 0.6, 0.42, M["green"], pp, gd, sx), (x1, 0, 1.02), (90, 0, 0)), _bx("palm", (0.4, 0.3, 0.12), (x1, 0, 0.67), M["wood"]),
                _bx("thumb", (0.05, 0.09, 0.2), (x1 - sx * 0.22, -0.02, 0.53), M["tab3"])]
        for i in range(4):
            hand.append(_bx("tab%d" % i, (0.08, 0.045, 0.3 - 0.03 * abs(i - 1.5)), (x1 + (i - 1.5) * 0.098, -0.1, 0.47 + 0.015 * abs(i - 1.5)), M["tab%d" % i], (-10, 0, 0)))
            hand.append(_bx("tab_lbl%d" % i, (0.05, 0.05, 0.06), (x1 + (i - 1.5) * 0.098, -0.085, 0.4), pp, (-10, 0, 0)))
        P.add("fore_" + sfx, hand)
    # ---------------- folhas soltas (3 x 4 giros de 90°) ----------------
    for j, (rr, z, a0) in enumerate(((1.5, 0.75, 0.3), (1.78, 1.55, 1.05), (1.45, 2.35, 0.7))):
        tilt = (rnd.uniform(-35, 35), rnd.uniform(-25, 25), rnd.uniform(0, 180))
        for q in range(4):
            leaf = [_bx("loose%d_%d" % (j, q), (0.3, 0.02, 0.4), Z0, pp if (j + q) % 2 else M["paper_d"]), _bx("loose_ink%d_%d" % (j, q), (0.2, 0.03, 0.05), (0, 0, 0.08), M["ink"])]
            _xf(leaf, (rr, 0, z), tilt)
            P.add("pages", _xf(leaf, Z0, (0, 0, math.degrees(a0) + 90 * q)))
    P.finish(arm, cid)
    _index_clips(arm)
    _plant(arm, cid)
    return arm


def _index_clips(arm):
    s = math.sin
    book = lambda seq: {"cover_r": [K(f, (0, a, 0)) for f, a in seq], "cover_l": [K(f, (0, -a, 0)) for f, a in seq]}        # graus que o livro abre
    cape = lambda seq: [K(f, (a * 0.6, 0, 0)) for f, a in seq]
    pages = lambda seq: [K(q[0], (0, q[3] if len(q) > 3 else 0, 0), (0, q[2], 0), (q[1], q[4] if len(q) > 4 else 1, q[1])) for q in seq]      # (quadro, abre, sobe m[, gira°[, altura]])
    legs = lambda seq: {"leg_r": [K(f, (-a, 0, 0), (0, IDX_LIFT * abs(a), 0)) for f, a, b in seq], "leg_l": [K(f, (-b, 0, 0), (0, IDX_LIFT * abs(b), 0)) for f, a, b in seq]}

    def loop(n, step, amp):
        return {"body": _lp(n, step, lambda ph: ((1.5 * s(ph), 0, 0), (0, 0.02 * s(ph * 2), 0), ONE)),
                "chest": _lp(n, step, lambda ph: ((2 * s(ph + 0.6), 3 * s(ph), 0), Z0, ONE)),
                "head": _lp(n, step, lambda ph: ((3 * s(ph + 1.0), 5 * s(ph - 0.4), 0), Z0, ONE)),
                "cover_r": _lp(n, step, lambda ph: ((0, 5 * s(ph * 2), 0), Z0, ONE)), "cover_l": _lp(n, step, lambda ph: ((0, -5 * s(ph * 2 + 0.5), 0), Z0, ONE)),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.12 * s(ph * 2),) * 3)),
                "cape": _lp(n, step, lambda ph: ((4 + 4 * s(ph - 0.8), 0, 2 * s(ph)), Z0, ONE)),
                "arm_r": _lp(n, step, lambda ph: ((-amp * s(ph), 0, 3 + 1.5 * s(ph * 2)), Z0, ONE)), "arm_l": _lp(n, step, lambda ph: ((amp * s(ph), 0, -3 - 1.5 * s(ph * 2)), Z0, ONE)),
                "fore_r": _lp(n, step, lambda ph: ((-6 - amp * 0.5 * (1 + s(ph)), 0, 0), Z0, ONE)), "fore_l": _lp(n, step, lambda ph: ((-6 - amp * 0.5 * (1 - s(ph)), 0, 0), Z0, ONE)),
                "pages": _lp(n, step, lambda ph: ((0, 90 * ph / math.tau, 0), (0, 0.06 * s(ph * 2), 0), ONE))}
    _sclip(arm, "idle", 64, loop(64, 4, 3), loop=True)
    run = loop(24, 2, 16)
    run.update(_legs_loop(24, 2, 20, IDX_LIFT))
    run["body"] = _lp(24, 2, lambda ph: ((6, 0, 0), (0, 0.05 * abs(s(ph)), 0), ONE))
    run["cape"] = _lp(24, 2, lambda ph: ((16 + 5 * s(ph * 2), 0, 0), Z0, ONE))
    _sclip(arm, "run", 24, run, loop=True)
    G = {}
    # tapa de abas (5): o braço +X sobe e desce com os dedos de fichário abertos
    G["strike"] = ({**_arms([(3, (150, 8, 30), (-10, 6, 10)), (5, (52, 4, 4), (-16, 6, 12)), (8, (48, 4, 6), (-14, 6, 12)), (14, (0, 0, 0))]),
                    "chest": [K(3, (-8, -14, 0)), K(5, (12, 16, 0)), K(8, (10, 14, 0)), K(14, Z0)], "body": [K(3, (-3, 0, 0)), K(5, (6, 0, 0)), K(12, Z0)],
                    "head": [K(3, (-6, 0, 0)), K(5, (8, 0, 0)), K(12, Z0)], **book([(3, 14), (5, -6), (12, 0)]), "cape": cape([(3, -4), (5, 20), (12, 4)]), "core": _sc([(3, 1.3), (5, 0.9), (12, 1.0)])}, 5, 16)
    # empurrão (5): inclina e empurra com os dois antebraços
    G["lunge"] = ({**_arms([(3, (-24, 10, 50)), (5, (78, 2, 8)), (9, (72, 2, 10)), (16, (0, 0, 0))]),
                   "body": [K(3, (-5, 0, 0)), K(5, (14, 0, 0)), K(9, (12, 0, 0)), K(16, Z0)], "chest": [K(3, (-6, 0, 0)), K(5, (10, 0, 0)), K(9, (8, 0, 0)), K(16, Z0)],
                   "head": [K(3, (4, 0, 0)), K(5, (-12, 0, 0)), K(16, Z0)], **book([(3, -10), (5, 10), (14, 0)]), "cape": cape([(3, -6), (5, 30), (9, 26), (16, 4)]),
                   "core": _sc([(3, 1.3), (5, 0.9), (12, 1.0)]), "pages": pages([(5, 1.1, 0.0), (14, 1.0, 0.0)])}, 5, 20)
    # capítulo (10): os dois braços sobem, o livro abre, e descem juntos; as folhas saltam
    G["ground"] = ({**_arms([(5, (120, 16, 20)), (8, (160, 20, 30)), (10, (40, 6, 0)), (13, (38, 6, 2)), (20, (0, 0, 0))]),
                    "body": [K(8, (-6, 0, 0), (0, 0.03, 0)), K(10, (12, 0, 0), (0, -0.05, 0)), K(13, (10, 0, 0), (0, -0.04, 0)), K(20, Z0)],
                    "chest": [K(8, (-10, 0, 0)), K(10, (12, 0, 0)), K(13, (10, 0, 0)), K(20, Z0)], "head": [K(8, (-14, 0, 0)), K(10, (10, 0, 0)), K(18, Z0)],
                    **book([(5, 16), (8, 30), (10, 8), (18, 0)]), "cape": cape([(8, -6), (10, 34), (14, 20), (20, 4)]), "core": _sc([(5, 1.3), (8, 1.7), (10, 0.8), (14, 1.2), (20, 1.0)]),
                    "pages": pages([(8, 0.9, 0.0, 0), (10, 1.25, 0.3, 20), (14, 1.3, 0.2, 34), (22, 1.0, 0.0, 0)])}, 10, 24)
    # cópias (summon, 11): o livro escancara, os braços abrem, e as folhas se espalham para longe e voltam
    copies = ({**_arms([(5, (30, 30, 40)), (9, (60, 70, 30)), (11, (50, 96, 10)), (18, (46, 90, 12)), (26, (0, 0, 0))]),
               "chest": [K(9, (-10, 0, 0)), K(11, (-14, 0, 0)), K(18, (-12, 0, 0)), K(26, Z0)], "head": [K(9, (-12, 0, 0)), K(11, (-18, 0, 0)), K(18, (-16, 0, 0)), K(26, Z0)],
               **book([(5, 10), (9, 30), (11, 44), (18, 42), (26, 0)]), "cape": cape([(9, 14), (11, 40), (18, 34), (26, 4)]), "core": _sc([(5, 1.2), (9, 1.6), (11, 2.0), (18, 1.7), (26, 1.0)]),
               "pages": pages([(5, 0.9, 0.0, -10), (9, 0.8, 0.1, -30), (11, 1.6, 0.25, 40), (18, 1.75, 0.2, 110), (24, 1.2, 0.05, 160), (28, 1.0, 0.0, 180)])}, 11, 28)
    # leitura em voz alta (7): empina, livro aberto e batendo, capa abre
    G["shout"] = ({**_arms([(4, (10, 10, 30)), (7, (-20, 46, 60)), (14, (-18, 44, 58)), (20, (0, 0, 0))]),
                   "chest": [K(4, (6, 0, 0)), K(7, (-14, 0, 0)), K(14, (-12, 0, 0)), K(20, Z0)], "head": [K(4, (8, 0, 0)), K(7, (-20, 0, 0)), K(14, (-18, 0, 0)), K(20, Z0)],
                   **book([(4, -12), (7, 36), (9, 22), (11, 36), (13, 22), (15, 34), (20, 0)]), "cape": cape([(7, 30), (14, 26), (20, 4)]),
                   "core": _sc([(4, 0.9), (7, 1.8), (9, 1.4), (11, 1.8), (13, 1.4), (15, 1.7), (20, 1.0)]), "pages": pages([(7, 1.2, 0.1), (14, 1.25, 0.12), (21, 1.0, 0.0)])}, 7, 22)
    # giro (8): o peito dá uma volta inteira com os braços abertos (acaba em -360° = a mesma pose)
    G["spin"] = ({**_arms([(4, (10, 60, 10)), (8, (0, 86, 0)), (13, (0, 80, 0)), (20, (0, 0, 0))]),
                  "chest": [K(4, (0, 40, 0)), K(6, (4, -60, 0)), K(8, (4, -170, 0)), K(10, (4, -270, 0)), K(13, (2, -340, 0)), K(16, (0, -360, 0)), K(22, (0, -360, 0))],
                  "cape": cape([(4, 6), (8, 50), (13, 40), (20, 4)]), **book([(4, -8), (8, 14), (16, 0)]), "core": _sc([(4, 1.2), (8, 0.9), (16, 1.0)]),
                  "pages": pages([(4, 1.0, 0.0, 20), (8, 1.3, 0.1, -40), (14, 1.2, 0.0, -80), (22, 1.0, 0.0, -90)])}, 8, 22)
    # guarda (6): o livro fecha e os antebraços cruzam diante do peito
    G["brace"] = ({**_arms([(6, (56, -26, 96)), (12, (56, -26, 96))]), "chest": [K(6, (8, 0, 0)), K(12, (8, 0, 0))], "head": [K(6, (12, 0, 0)), K(12, (12, 0, 0))],
                   **book([(6, -34), (12, -34)]), "cape": cape([(6, -6), (12, -6)]), "core": _sc([(6, 0.5), (12, 0.5)]), "pages": pages([(6, 0.75, 0.0), (12, 0.75, 0.0)])}, 6, 18)
    _families(arm, G, {"summon": copies})
    _sclip(arm, "dash", 12, {"body": [K(3, (16, 0, 0)), K(9, (16, 0, 0))], "chest": [K(3, (8, 0, 0)), K(9, (8, 0, 0))], "cape": cape([(3, 44), (9, 44)]), **_arms([(3, (-30, 14, 30)), (9, (-30, 14, 30))]),
                             **legs([(3, 18, -14), (9, 18, -14)]), **book([(3, -20), (9, -20)])})
    _sclip(arm, "jump", 14, {"body": [K(3, (4, 0, 0), (0, -0.06, 0)), K(7, (-4, 0, 0), (0, 0.06, 0)), K(11, (4, 0, 0), (0, -0.04, 0))], "cape": cape([(3, -4), (7, 30), (11, 10)]),
                             **_arms([(3, (-10, 10, 20)), (7, (30, 40, 10)), (11, (0, 6, 10))]), **book([(7, 16), (11, 0)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-8, 0, 0)), K(5, (3, 0, 0)), K(8, Z0)], "chest": [K(2, (-10, 0, 6)), K(5, (4, 0, -2)), K(8, Z0)], "head": [K(2, (-14, 0, 0)), K(6, Z0)],
                            **book([(2, 24), (5, -6), (8, 0)]), "cape": cape([(2, -8), (5, 14), (9, 4)]), "core": _sc([(2, 0.6), (6, 1.0)]),
                            **_arms([(2, (-16, 20, 24)), (6, (0, 0, 0))]), "pages": pages([(2, 1.15, 0.0), (7, 1.0, 0.0)])})
    # die: a runa pisca e apaga, o livro se fecha, a pilha desaba: o peito tomba, os braços caem, as folhas pousam
    _sclip(arm, "die", 32, {
        "body": [K(4, (-6, 0, 0)), K(10, (8, 0, 4)), K(16, (14, 0, -6), (0, -0.2, 0)), K(22, (20, 0, -8), (0, -0.52, 0)), K(25, (19, 0, -8), (0, -0.5, 0)), K(28, (20, 0, -8), (0, -0.52, 0))],
        "chest": [K(4, (-10, 0, 0)), K(10, (10, 0, 6)), K(16, (24, 0, 10)), K(22, (40, 0, 14), (0, -0.1, 0)), K(28, (40, 0, 14), (0, -0.1, 0))],
        "head": [K(4, (-16, 0, 0)), K(10, (10, 0, 0)), K(18, (30, 0, 10)), K(24, (36, 0, 12))], **book([(4, 30), (8, 0), (12, 20), (18, -40), (24, -50)]),
        "core": _sc([(3, 1.6), (5, 0.8), (7, 1.5), (9, 0.7), (12, 1.2), (18, 0.3), (24, 0.1)]), "cape": cape([(4, -8), (12, 16), (20, -14), (26, -16)]),
        **_arms([(4, (-20, 30, 30)), (12, (20, 14, 10)), (20, (-14, 10, 4), (-20, 16, 6)), (26, (-16, 12, 2), (-22, 18, 4))]),
        "leg_r": [K(10, Z0), K(18, (-10, 0, -8), (0, 0.06, 0)), K(24, (-16, 0, -14), (0, 0.1, 0))], "leg_l": [K(10, Z0), K(18, (8, 0, 8), (0, 0.06, 0)), K(24, (12, 0, 12), (0, 0.08, 0))],
        "pages": pages([(4, 1.2, 0.1, 10), (12, 1.3, -0.1, 24, 0.8), (20, 1.4, -0.5, 34, 0.4), (27, 1.45, -0.72, 38, 0.1)])})


# ---------------------------------------------------------------------------
# Nhaal, a Deusa de Coral (Santuário Afogado, final): parada, cauda enrolada num trono de coral
# ---------------------------------------------------------------------------
NH_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 1.3), (0, 0, 1.5), "root"),                  # tronco a partir da cintura
    "head": ((0, 0, 2.42), (0, 0, 2.62), "body"),
    "hair": ((0, 0.2, 2.7), (0, 0.2, 2.9), "head"),              # algas (rot x > 0 = abrem para trás)
    "arm_r": ((0.46, 0, 2.18), (0.46, 0, 2.38), "body"),
    "fore_r": ((0.7, 0.02, 1.7), (0.7, 0.02, 1.9), "arm_r"),     # antebraço + o tridente
    "arm_l": ((-0.46, 0, 2.18), (-0.46, 0, 2.38), "body"),
    "fore_l": ((-0.7, 0.02, 1.7), (-0.7, 0.02, 1.9), "arm_l"),
    "pearl": ((-0.84, -0.4, 1.98), (-0.84, -0.4, 2.18), "fore_l"),
    "fin": ((1.32, -0.62, 0.42), (1.32, -0.62, 0.62), "root"),   # nadadeira da ponta da cauda
    "tide": ((0, 0, 0.0), (0, 0, 0.2), "root"),                  # espelho d'água (escala x/z = a maré sobe)
    "bubbles": ((0, 0, 1.4), (0, 0, 1.6), "root"),
}
NH_TRI = (0.82, -0.36)                # x, y do cabo do tridente em repouso (antes de NH_UP)
NH_UP = 1.24                          # o tronco (tudo acima da cintura) é modelado pequeno e ampliado em volta da cintura
NH_WAIST = V((0, 0, 1.3))
NH_UPPER = ("head", "hair", "arm_r", "fore_r", "arm_l", "fore_l", "pearl")
NH_BASE = dict(NH_BONES)
for _b in NH_UPPER:
    _h = NH_WAIST + (V(NH_BASE[_b][0]) - NH_WAIST) * NH_UP
    NH_BONES[_b] = (tuple(_h), tuple(_h + V((0, 0, 0.2))), NH_BASE[_b][2])


def temple_nhaal(cid="mob_tdg_temple_final"):
    arm = mk.lp.make_armature("rig_" + cid, NH_BONES)
    M = _mk(cid, {"skin": ((0.42, 0.62, 0.56), 0.7), "skin_d": ((0.3, 0.48, 0.45), 0.7), "scale": ((0.14, 0.36, 0.4), 0.6), "scale_l": ((0.24, 0.5, 0.5), 0.6),
                  "coral": ((0.76, 0.44, 0.4), 0.8), "coral_l": ((0.86, 0.62, 0.52), 0.8), "coral_d": ((0.52, 0.3, 0.32), 0.85), "pearl": ((0.8, 0.76, 0.7), 0.35),
                  "gold": ((0.72, 0.58, 0.26), 0.4), "kelp": ((0.16, 0.32, 0.22), 0.9), "kelp_l": ((0.26, 0.42, 0.26), 0.9), "stone": ((0.36, 0.4, 0.4), 0.95),
                  "stone_d": ((0.25, 0.29, 0.3), 0.95), "water": ((0.08, 0.16, 0.18), 0.95), "bubble": ((0.66, 0.84, 0.86), 0.3),
                  "ink": ((0.08, 0.14, 0.16), 0.7), "fin": ((0.7, 0.52, 0.42), 0.7)})
    glow = _glow(cid, "pearl", (0.7, 0.96, 0.9))
    rnd = random.Random(77)
    P = _Parts()
    # ---------------- trono de coral (root, rente ao chão) ----------------
    P.add("root", _floor(_flat(mk.blob("mound", 1.0, (0, 0.1, 0), M["stone"], (1.5, 1.5, 0.62), 2))), _floor(_dome("mound_top", (0, 0.1, 0.3), (1.0, 1.0, 0.5), M["stone_d"], 2)))
    for k in range(7):                                                                       # encosto: corais ramificados em meia-lua atrás
        a = math.radians(28 + 124 * k / 6)
        hgt = 1.2 + 0.9 * math.sin(math.pi * k / 6) + rnd.uniform(-0.1, 0.1)
        base = _pol(a, 1.18, 0.15)
        top = _pol(a, 1.36, hgt)
        mat = M["coral" if k % 2 == 0 else "coral_d"]
        P.add("root", _limb3("coral%d" % k, [base, _pol(a, 1.3, hgt * 0.5), top], [0.2, 0.15, 0.09], mat, 5))
        for j, t in enumerate((0.45, 0.7)):
            p0 = base.lerp(top, t)
            tang = V((-math.sin(a), math.cos(a), 0)) * (1 if (j + k) % 2 else -1)
            tip = p0 + tang * 0.42 + V((0, 0, 0.5)) + _pol(a, 0.14)
            P.add("root", _limb3("coral%d_%d" % (k, j), [p0, p0 + tang * 0.32 + V((0, 0, 0.14)), tip], [0.11, 0.09, 0.05], mat, 4), _dome("coral_tip%d_%d" % (k, j), tip, (0.08, 0.08, 0.08), M["coral_l"], 1))
        P.add("root", _dome("coral_top%d" % k, top, (0.12, 0.12, 0.12), M["coral_l"], 1))
    for sx in (1, -1):                                                                       # duas conchas-leque à frente
        P.add("root", _fan("shell%d" % sx, (sx * 1.02, -0.92, 0.2), (sx * 0.45, -0.5, 0.75), (sx * 0.75, 0.66, 0), 7, 0.62, 0.2, 150, [M["pearl"], M["coral_l"]], 0.05, 0.75))
    # cauda enrolada: desce da cintura dando uma volta e um quarto pelo trono
    path, radii = [], []
    for i in range(15):
        t = i / 14
        a = FR + 0.3 + t * math.tau * 1.22
        path.append(_pol(a, 0.34 + 0.98 * min(1.0, t * 1.5), 1.02 - 0.72 * t ** 0.8))
        radii.append(0.48 - 0.38 * t)
    cr = _cr(path, 2)
    P.add("root", _sweep("tail", cr, [radii[0] + (radii[-1] - radii[0]) * i / (len(cr) - 1) for i in range(len(cr))], M["scale"], 8))
    for i in range(1, len(cr) - 1, 2):                                                       # cristas claras ao longo do dorso da cauda
        t = i / (len(cr) - 1)
        P.add("root", _dome("ridge%d" % i, cr[i] + V((0, 0, (0.5 - 0.36 * t) * 0.9)), (0.14 - 0.06 * t, 0.14 - 0.06 * t, 0.1), M["scale_l"], 1))
    P.add("root", mk.blob("hips", 1.0, (0, 0, 1.2), M["scale"], (0.5, 0.42, 0.42), 2), _hoop("hip_belt", (0, 0, 1.34), 0.44, 0.06, M["gold"], 12, 4, 0.86))
    # ---------------- nadadeira da cauda ----------------
    tip = V(NH_BONES["fin"][0])
    P.add("fin", _fan("fluke", tip, (0.3, -0.25, 1.0), (0.6, 0.5, 0.0), 5, 0.86, 0.28, 120, [M["fin"], M["coral_l"]], 0.04, 0.7), _dome("fluke_root", tip, (0.16, 0.16, 0.16), M["scale_l"], 1))
    # ---------------- tronco ----------------
    P.add("body", mk.blob("torso", 1.0, (0, 0, 1.78), M["skin"], (0.4, 0.29, 0.52), 2), mk.blob("chest", 1.0, (0, -0.03, 2.02), M["skin"], (0.44, 0.3, 0.3), 2),
          ck.tube("neck", (0, 0, 2.22), (0, 0, 2.44), 0.13, 0.11, M["skin_d"], 6), _hoop("collar", (0, 0, 2.27), 0.24, 0.05, M["gold"], 10, 4, 0.8))
    for sx in (1, -1):
        P.add("body", _fan("bra%d" % sx, (sx * 0.19, -0.26, 1.9), (0, -0.25, 1), (sx, 0, 0), 5, 0.26, 0.1, 150, [M["pearl"]], 0.05, 0.7),
              _dome("pauldron%d" % sx, (sx * 0.48, 0, 2.24), (0.19, 0.19, 0.15), M["coral"], 1),
              _limb3("pauldron_horn%d" % sx, [(sx * 0.52, 0, 2.3), (sx * 0.74, 0.02, 2.42), (sx * 0.8, 0.02, 2.62)], [0.08, 0.06, 0.03], M["coral_l"], 4))
    P.add("body", mk.blob("chest_pearl", 1.0, (0, -0.3, 2.14), glow, (0.07, 0.05, 0.07), 1))
    for k in range(5):                                                                       # saiote de barbatanas sobre os quadris
        a = FR + (k - 2) * 0.62
        P.add("body", _slab("sash%d" % k, _pol(a, 0.4, 1.36), _pol(a, 0.62, 0.98), 0.3, 0.03, M["fin" if k % 2 else "coral_l"], (-math.sin(a), math.cos(a), 0), 0.16))
    # ---------------- cabeça: rosto sereno, halo de coral, tiara ----------------
    hc = V((0, -0.02, 2.66))
    P.add("head", mk.blob("skull", 1.0, hc, M["skin"], (0.3, 0.3, 0.33), 2), _dome("nose", hc + V((0, -0.3, -0.04)), (0.035, 0.04, 0.06), M["skin_d"], 1, False),
          mk.blob("lips", 1.0, hc + V((0, -0.27, -0.16)), M["coral"], (0.07, 0.03, 0.025), 1), _hoop("tiara", hc + V((0, 0, 0.2)), 0.27, 0.035, M["gold"], 12, 4),
          mk.blob("tiara_pearl", 1.0, hc + V((0, -0.28, 0.2)), glow, (0.06, 0.05, 0.08), 1))
    for sx in (1, -1):                                                                       # olhos fechados (dois traços) e orelhas de barbatana
        P.add("head", mk.blob("eye%d" % sx, 1.0, hc + V((sx * 0.13, -0.265, 0.02)), M["ink"], (0.07, 0.025, 0.014), 1),
              _fan("ear%d" % sx, hc + V((sx * 0.27, 0.02, 0.0)), (sx, 0.5, 0.3), (0, 0, 1), 3, 0.3, 0.1, 80, [M["fin"]], 0.03, 0.6))
    for k in range(7):                                                                       # halo: raios de coral num leque de pé atrás da cabeça
        a = math.radians(-6 + 192 * k / 6)
        d = V((math.cos(a), 0.14, math.sin(a)))
        ln = 0.62 + 0.3 * math.sin(math.pi * k / 6)
        p0 = hc + V((0, 0.2, 0.06)) + d * 0.3
        mat = M["coral" if k % 2 else "coral_l"]
        P.add("head", _limb3("halo%d" % k, [p0, p0 + d * ln * 0.55 + V((0, 0.06, 0)), p0 + d * ln], [0.075, 0.06, 0.03], mat, 4))
        if k % 2 == 0:
            side = V((-math.sin(a), 0.1, math.cos(a)))
            P.add("head", _limb3("halo_b%d" % k, [p0 + d * ln * 0.5, p0 + d * ln * 0.72 + side * 0.18, p0 + d * ln * 0.92 + side * 0.28], [0.05, 0.04, 0.02], mat, 4))
    # ---------------- cabelo de algas ----------------
    for k in range(6):
        x = (k - 2.5) * 0.13
        pts = [(x, 0.22, 2.82), (x * 1.5, 0.46, 2.5), (x * 1.9, 0.5 + 0.03 * (k % 2), 1.95), (x * 2.2 + 0.05 * (k % 2), 0.56, 1.42 + 0.1 * (k % 3))]
        cr2 = _cr(pts, 2)
        for i in range(len(cr2) - 1):
            P.add("hair", _slab("kelp%d_%d" % (k, i), cr2[i], cr2[i + 1], 0.15 - 0.012 * i, 0.03, M["kelp" if k % 2 else "kelp_l"], (1, 0, 0), 0.15 - 0.012 * (i + 1)))
    P.add("hair", _dome("hair_cap", (0, 0.1, 2.8), (0.3, 0.28, 0.2), M["kelp"], 1, False))
    # ---------------- braços, tridente e pérola ----------------
    tx, ty = NH_TRI
    for sx, sfx in ((1, "r"), (-1, "l")):
        sh, el = V((sx * 0.46, 0, 2.18)), V((sx * 0.7, 0.02, 1.7))
        hand = V((tx, ty, 1.86)) if sx > 0 else V((-0.84, -0.4, 1.66))
        P.add("arm_" + sfx, _sweep("upper", [sh, el], (0.1, 0.085), M["skin"], 6), mk.blob("elbow", 1.0, el, M["skin"], (0.095, 0.095, 0.095), 1))
        P.add("fore_" + sfx, _sweep("fore", [el, hand], (0.085, 0.07), M["skin"], 6), mk.blob("hand", 1.0, hand, M["skin_d"], (0.1, 0.1, 0.09), 1),
              _hoop("bracelet", Z0, 0.1, 0.03, M["gold"], 8, 4))
        _aim([P.by["fore_" + sfx][-1]], el.lerp(hand, 0.7), hand - el)
    # tridente-cajado: cabo de coral, três dentes de ouro, pérola na forquilha, laço de alga
    P.add("fore_r", ck.tube("staff", (tx, ty, 0.62), (tx, ty, 2.86), 0.05, 0.045, M["coral_d"], 6), _dome("staff_butt", (tx, ty, 0.62), (0.08, 0.08, 0.1), M["gold"], 1),
          _bx("fork", (0.62, 0.09, 0.09), (tx, ty, 2.86), M["gold"]), mk.blob("fork_pearl", 1.0, (tx, ty, 2.98), glow, (0.09, 0.09, 0.09), 1),
          _slab("staff_kelp", (tx, ty + 0.05, 2.78), (tx + 0.16, ty + 0.2, 2.2), 0.1, 0.02, M["kelp_l"], (1, 0, 0), 0.04))
    for i, (dx, hz) in enumerate(((-0.28, 0.5), (0.0, 0.74), (0.28, 0.5))):
        P.add("fore_r", _flat(ck.tube("prong%d" % i, (tx + dx, ty, 2.86), (tx + dx * 1.12, ty, 2.86 + hz), 0.05, 0.012, M["gold"], 5)))
    P.add("fore_l", _fan("palm_shell", (-0.84, -0.4, 1.72), (0, 0, 1), (1, 0, 0), 5, 0.17, 0.08, 170, [M["pearl"]], 0.03, 0.6))
    pc = V(NH_BASE["pearl"][0])
    P.add("pearl", mk.blob("pearl", 1.0, pc, glow, (0.15, 0.15, 0.15), 2), _hoop("pearl_ring", pc, 0.23, 0.02, M["gold"], 12, 4))
    # ---------------- espelho d'água e bolhas ----------------
    # poça escura e FOSCA de contorno irregular, sem aro de espuma (disco ciano de borda clara lia como marca "segura" da gramática de aviso)
    P.add("tide", _puddle("pool", (0, 0.1, 0.0), (1.7, 1.56, 1.74, 1.6, 1.5, 1.66, 1.78, 1.58, 1.52, 1.68, 1.6, 1.76, 1.54, 1.64, 1.72, 1.52, 1.62, 1.76), 0.035, M["water"], 0.15))
    rn2 = random.Random(177)                                                                 # entulho do recife na borda (root: não escala com a maré) quebra o contorno
    for k in range(9):
        a, rr, q = math.radians(200 + 150 * k / 8 + rn2.uniform(-7, 7)), rn2.uniform(1.52, 1.86), rn2.uniform(0.11, 0.2)
        P.add("root", _floor(_dome("rubble%d" % k, (math.cos(a) * rr, 0.1 + math.sin(a) * rr, 0.02), (q * rn2.uniform(1.0, 1.5), q, q * 0.8), M["stone" if k % 3 else "stone_d"], 1)))
    for k, (deg, rr) in enumerate(((172, 1.7), (12, 1.72), (236, 1.84))):
        a = math.radians(deg)
        b0 = V((math.cos(a) * rr, 0.1 + math.sin(a) * rr, 0.0))
        P.add("root", _floor(_limb3("stub%d" % k, [b0, b0 + V((0.04, 0.02, 0.2)), b0 + V((math.cos(a) * 0.12, math.sin(a) * 0.12, 0.38))], [0.09, 0.07, 0.04], M["coral_d"], 4)))
    for k in range(10):
        a, rr = math.tau * k / 10 + rnd.uniform(-0.2, 0.2), rnd.uniform(1.25, 1.95)
        q = rnd.uniform(0.06, 0.15)
        P.add("bubbles", mk.blob("bubble%d" % k, 1.0, (math.cos(a) * rr, math.sin(a) * rr - 0.2, rnd.uniform(0.5, 2.7)), M["bubble"], (q, q, q), 1))
    for bone in NH_UPPER + ("body",):                                                        # amplia o tronco em volta da cintura
        for o in P.by[bone]:
            for v in o.data.vertices:
                v.co = NH_WAIST + (v.co - NH_WAIST) * NH_UP
    P.finish(arm, cid)
    _nhaal_clips(arm)
    _plant(arm, cid)
    return arm


def _nhaal_clips(arm):
    s = math.sin
    tide = lambda seq: [K(q[0], Z0, (0, q[2] if len(q) > 2 else 0, 0), (q[1], 1, q[1])) for q in seq]                       # (quadro, raio x[, sobe m])
    bub = lambda seq: [K(q[0], (0, q[3] if len(q) > 3 else 0, 0), (0, q[2], 0), q[1]) for q in seq]                         # (quadro, escala, sobe m[, gira°])
    pearl = lambda seq: [K(q[0], Z0, (0, q[2] if len(q) > 2 else 0, 0), q[1]) for q in seq]
    hair = lambda seq: [K(f, (a, 0, 0)) for f, a in seq]
    REST = ((0, 0, 0), (0, 0, 0))

    def tri(seq):
        """seq = [(quadro, braço +X (frente°, fora°), tridente tomba p/ frente°[, p/ fora°[, sobe m]]), L=(frente, fora, dobra)]"""
        d = {"arm_r": [], "fore_r": [], "arm_l": [], "fore_l": []}
        for q in seq:
            f, R, L = q[0], q[1], q[2] if len(q) > 2 else (0, 0, 0)
            d["arm_r"].append(K(f, (-R[0], 0, R[1])))
            d["fore_r"].append(K(f, (R[2] + R[0], 0, -(R[3] if len(R) > 3 else 0) - R[1]), (0, R[4] if len(R) > 4 else 0, 0)))
            d["arm_l"].append(K(f, (-L[0], 0, -L[1])))
            d["fore_l"].append(K(f, (-L[2], 0, 0)))
        return d

    def loop(n, step, k):
        return {"body": _lp(n, step, lambda ph: ((1.5 * k * s(ph + 0.4), 3 * k * s(ph), 1.5 * k * s(ph * 2)), Z0, (1, 1 + 0.012 * s(ph * 2), 1))),
                "head": _lp(n, step, lambda ph: ((2 * s(ph + 1.2), -2 * k * s(ph), 2 * s(ph * 2 + 0.5)), Z0, ONE)),
                "hair": _lp(n, step, lambda ph: ((5 + 4 * k * s(ph - 0.9), 0, 3 * s(ph * 2)), Z0, ONE)),
                "arm_r": _lp(n, step, lambda ph: ((0, 0, 2 + 1.5 * s(ph)), Z0, ONE)), "fore_r": _lp(n, step, lambda ph: ((1.5 * k * s(ph + 0.5), 0, -2 - 1.5 * s(ph)), Z0, ONE)),
                "arm_l": _lp(n, step, lambda ph: ((-3 * s(ph + 0.8), 0, -3 - 2 * s(ph)), Z0, ONE)), "fore_l": _lp(n, step, lambda ph: ((-5 - 4 * s(ph + 0.3), 0, 0), Z0, ONE)),
                "pearl": _lp(n, step, lambda ph: ((0, 20 * s(ph), 0), (0, 0.05 * s(ph * 2 + 1), 0), (1 + 0.1 * s(ph * 2),) * 3)),
                "fin": _lp(n, step, lambda ph: ((6 * s(ph * 2), 14 * k * s(ph), 0), Z0, ONE)),
                "tide": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.025 * k * s(ph * 2), 1, 1 + 0.025 * k * s(ph * 2 + 1)))),
                "bubbles": _lp(n, step, lambda ph: ((0, 8 * s(ph), 0), (0, 0.08 * k * s(ph * 2), 0), ONE))}
    _sclip(arm, "idle", 64, loop(64, 4, 1.0), loop=True)
    _sclip(arm, "run", 32, loop(32, 2, 2.0), loop=True)
    G = {}
    # estocada (5): recolhe o tridente e crava à frente, dentes para a frente
    G["strike"] = ({**tri([(3, (-24, 14, 30, 0, 0.1), (10, 10, 20)), (5, (38, 4, 82), (-10, 16, 10)), (8, (34, 4, 80), (-10, 16, 10)), (14, *REST)]),
                    "body": [K(3, (-6, -14, 0)), K(5, (12, 12, 0)), K(8, (10, 10, 0)), K(14, Z0)], "head": [K(3, (2, 8, 0)), K(5, (-6, -6, 0)), K(12, Z0)],
                    "hair": hair([(3, -4), (5, 22), (12, 5)]), "pearl": pearl([(3, 1.2), (5, 0.9), (12, 1.0)]), "fin": [K(3, (0, -20, 0)), K(5, (0, 24, 0)), K(12, Z0)]}, 5, 16)
    # varrida longa (5): o tronco se lança à frente e o tridente deita
    G["lunge"] = ({**tri([(3, (-30, 30, 20, 0, 0.1), (20, 30, 30)), (5, (50, 10, 88), (-20, 40, 10)), (9, (46, 10, 86), (-18, 38, 10)), (16, *REST)]),
                   "body": [K(3, (-8, -10, 0)), K(5, (22, 8, 0)), K(9, (20, 6, 0)), K(16, Z0)], "head": [K(3, (4, 0, 0)), K(5, (-14, 0, 0)), K(9, (-12, 0, 0)), K(16, Z0)],
                   "hair": hair([(3, -6), (5, 30), (9, 24), (16, 5)]), "pearl": pearl([(3, 1.2), (5, 0.9), (12, 1.0)]), "fin": [K(3, (0, -24, 0)), K(5, (10, 30, 0)), K(14, Z0)],
                   "tide": tide([(5, 1.08), (14, 1.0)])}, 5, 20)
    # Maré Alta (cast_ground, 10): ergue o tridente e a pérola, crava o cabo no trono: o espelho d'água abre
    G["ground"] = ({**tri([(5, (10, 20, 0, 0, 0.2), (40, 30, 40)), (8, (16, 28, 0, 0, 0.36), (70, 40, 30)), (10, (4, 8, 0, 0, -0.06), (60, 50, 10)), (14, (4, 8, 0, 0, -0.04), (56, 48, 12)), (22, *REST)]),
                    "body": [K(5, (-4, 0, 0), Z0, (1, 1.03, 1)), K(8, (-8, 0, 0), Z0, (1, 1.06, 1)), K(10, (6, 0, 0), Z0, (1, 0.97, 1)), K(14, (4, 0, 0)), K(22, Z0)],
                    "head": [K(8, (-12, 0, 0)), K(10, (6, 0, 0)), K(18, Z0)], "hair": hair([(8, -4), (10, 26), (14, 18), (22, 5)]),
                    "pearl": pearl([(5, 1.3), (8, 1.7), (10, 1.0), (14, 1.3), (22, 1.0)]), "fin": [K(8, (12, -20, 0)), K(10, (-8, 20, 0)), K(16, Z0)],
                    "tide": tide([(5, 0.94), (8, 0.86), (10, 1.5, 0.03), (13, 1.9, 0.05), (18, 1.8, 0.04), (24, 1.0)]),
                    "bubbles": bub([(8, 0.9, 0.0), (10, 1.2, 0.25), (16, 1.2, 0.3), (24, 1.0, 0.0)])}, 10, 26)
    # Bolhas (summon, 11): a mão da pérola sobe ao alto, a pérola incha, as bolhas crescem e sobem girando
    blow = ({**tri([(5, (0, 6, 0), (40, 20, 60)), (9, (0, 8, 0), (110, 24, 30)), (11, (0, 8, 0), (140, 20, 10)), (18, (0, 8, 0), (136, 20, 12)), (26, *REST)]),
             "body": [K(9, (-6, -8, 0)), K(11, (-8, -10, 0)), K(18, (-7, -9, 0)), K(26, Z0)], "head": [K(9, (-10, -14, 0)), K(11, (-16, -18, 0)), K(18, (-14, -16, 0)), K(26, Z0)],
             "hair": hair([(9, 12), (18, 14), (26, 5)]), "pearl": pearl([(5, 1.2), (9, 1.6), (11, 2.1, 0.1), (14, 1.7, 0.1), (18, 1.9, 0.1), (26, 1.0)]),
             "bubbles": bub([(5, 0.9, 0.0, -10), (9, 0.8, -0.05, -20), (11, 1.5, 0.2, 20), (18, 1.9, 0.5, 70), (24, 1.3, 0.2, 86), (28, 1.0, 0.0, 90)]),
             "tide": tide([(11, 1.1), (20, 1.0)])}, 11, 28)
    # canto (7): braços abertos, cabeça para trás, o halo e as algas abrem
    G["shout"] = ({**tri([(4, (10, 6, 0), (10, 10, 30)), (7, (-10, 40, -10, 0, 0.14), (-16, 60, 20)), (14, (-8, 38, -8, 0, 0.12), (-14, 58, 22)), (20, *REST)]),
                   "body": [K(4, (6, 0, 0)), K(7, (-12, 0, 0), Z0, (1, 1.04, 1)), K(14, (-10, 0, 0), Z0, (1, 1.03, 1)), K(20, Z0)],
                   "head": [K(4, (8, 0, 0)), K(7, (-22, 0, 0)), K(9, (-20, 4, 0)), K(11, (-22, -4, 0)), K(14, (-20, 0, 0)), K(20, Z0)],
                   "hair": hair([(4, -4), (7, 32), (10, 24), (14, 30), (20, 5)]), "pearl": pearl([(4, 0.9), (7, 1.7), (10, 1.4), (14, 1.7), (20, 1.0)]),
                   "fin": [K(7, (16, 0, 0)), K(14, (14, 0, 0)), K(20, Z0)], "tide": tide([(7, 1.12), (14, 1.14), (21, 1.0)]),
                   "bubbles": bub([(7, 1.2, 0.1), (14, 1.25, 0.14), (21, 1.0, 0.0)])}, 7, 22)
    # varredura (8): o tronco gira de um lado ao outro com o tridente deitado à frente (não dá a volta: a cauda está enrolada)
    G["spin"] = ({**tri([(4, (20, 30, 60, 0, 0.08), (10, 30, 20)), (8, (40, 16, 84), (0, 50, 10)), (12, (40, 16, 84), (0, 50, 10)), (20, *REST)]),
                  "body": [K(4, (-4, -56, 0)), K(8, (8, 30, 0)), K(12, (8, 62, 0)), K(16, (4, 30, 0)), K(21, Z0)], "head": [K(4, (0, 20, 0)), K(8, (0, -10, 0)), K(16, Z0)],
                  "hair": hair([(4, 6), (8, 30), (12, 24), (20, 5)]), "pearl": pearl([(4, 1.2), (8, 0.9), (16, 1.0)]), "fin": [K(4, (0, 30, 0)), K(8, (0, -30, 0)), K(16, Z0)],
                  "tide": tide([(8, 1.1), (16, 1.0)])}, 8, 22)
    # guarda (6): o tridente atravessado diante do peito, a pérola recolhida, as bolhas fecham
    G["brace"] = ({**tri([(6, (30, -20, 10, 50), (50, -10, 90)), (12, (30, -20, 10, 50), (50, -10, 90))]), "body": [K(6, (6, 0, 0), Z0, (1, 0.97, 1)), K(12, (6, 0, 0), Z0, (1, 0.97, 1))],
                   "head": [K(6, (12, 0, 0)), K(12, (12, 0, 0))], "hair": hair([(6, -4), (12, -4)]), "pearl": pearl([(6, 0.6), (12, 0.6)]),
                   "bubbles": bub([(6, 0.72, 0.0), (12, 0.72, 0.0)]), "tide": tide([(6, 0.9), (12, 0.9)])}, 6, 18)
    _families(arm, G, {"summon": blow})
    sq = (1.03, 0.95, 1.03)
    sb._still_extras(arm, sq, {"hair": hair([(3, 16), (9, 16)]), "tide": tide([(3, 1.1), (9, 1.1)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-8, 6, 0)), K(5, (3, -2, 0)), K(8, Z0)], "head": [K(2, (-12, 0, 6)), K(6, Z0)], "hair": hair([(2, -8), (5, 14), (9, 5)]),
                            "pearl": pearl([(2, 0.6), (6, 1.0)]), "bubbles": bub([(2, 1.15, 0.0), (7, 1.0, 0.0)]), **tri([(2, (-8, 12, 6), (-10, 16, 20)), (7, *REST)])})
    # die: a pérola apaga e cai, o tridente tomba para fora, o tronco se dobra à frente, as bolhas estouram, a água recua
    _sclip(arm, "die", 32, {
        "body": [K(4, (-10, 0, 0)), K(10, (6, 8, 0)), K(18, (30, 12, -6)), K(24, (46, 14, -8)), K(27, (44, 14, -8)), K(30, (46, 14, -8))],
        "head": [K(4, (-16, 0, 0)), K(10, (8, 0, 0)), K(18, (22, 0, 8)), K(24, (30, 0, 12))], "hair": hair([(4, -8), (10, 14), (18, -8), (24, -20)]),
        **tri([(4, (-10, 20, -6, 0, 0.1), (-10, 30, 30)), (10, (6, 24, 0, 20), (10, 20, 10)), (18, (20, 20, -20, 60, -0.1), (30, 10, 0)), (24, (30, 16, -30, 84, -0.2), (40, 6, 0)), (30, (30, 16, -30, 86, -0.2), (40, 6, 0))]),
        "pearl": [K(3, sc=1.6), K(6, sc=0.8), K(9, sc=1.4), K(14, Z0, (0, -0.2, 0), 0.6), K(20, Z0, (0, -0.5, 0), 0.3), K(26, Z0, (0, -0.6, 0), 0.2)],
        "fin": [K(4, (10, -20, 0)), K(12, (-6, 20, 0)), K(20, (-20, 0, 0)), K(26, (-28, 0, 0))],
        "tide": tide([(4, 1.1), (12, 0.9), (20, 0.6), (28, 0.45)]), "bubbles": bub([(4, 1.2, 0.1), (10, 1.3, 0.2), (14, 0.5, 0.25), (18, 0.05, 0.3), (30, 0.05, 0.3)])})


# ---------------------------------------------------------------------------
# O Peixe Que Sonha (Santuário Afogado, secreto): peixe antigo que flutua meio dormindo
# ---------------------------------------------------------------------------
FISH_Z = 1.7
_FZ = FISH_Z
FISH_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, _FZ), (0, 0, _FZ + 0.2), "root"),
    "head": ((0, -0.9, _FZ), (0, -0.9, _FZ + 0.2), "body"),
    "jaw": ((0, -1.25, _FZ - 0.32), (0, -1.25, _FZ - 0.12), "head"),          # rot x > 0 = abre
    "core": ((0, -1.4, _FZ + 0.2), (0, -1.4, _FZ + 0.4), "head"),             # os dois olhos-lanterna (escala)
    "lids": ((0, -1.4, _FZ + 0.36), (0, -1.4, _FZ + 0.56), "head"),           # pálpebras (loc y < 0 = fecham)
    "barb_r": ((0.36, -1.86, _FZ - 0.3), (0.36, -1.86, _FZ - 0.1), "head"),
    "barb_l": ((-0.36, -1.86, _FZ - 0.3), (-0.36, -1.86, _FZ - 0.1), "head"),
    "fin_r": ((0.8, -0.45, _FZ - 0.3), (0.8, -0.45, _FZ - 0.1), "body"),      # rot z > 0 = a nadadeira +X sobe
    "fin_l": ((-0.8, -0.45, _FZ - 0.3), (-0.8, -0.45, _FZ - 0.1), "body"),
    "dorsal": ((0, 0.1, _FZ + 0.85), (0, 0.1, _FZ + 1.05), "body"),
    "tail1": ((0, 0.95, _FZ), (0, 0.95, _FZ + 0.2), "body"),
    "tail2": ((0, 1.85, _FZ), (0, 1.85, _FZ + 0.2), "tail1"),
    "dream": ((0, -1.7, _FZ + 0.75), (0, -1.7, _FZ + 0.95), "root"),          # bolhas de sonho
}


def temple_dream_fish(cid="mob_tdg_temple_secret"):
    arm = mk.lp.make_armature("rig_" + cid, FISH_BONES)
    M = _mk(cid, {"hide": ((0.2, 0.3, 0.38), 0.7), "hide_l": ((0.3, 0.42, 0.48), 0.7), "hide_d": ((0.13, 0.2, 0.27), 0.75), "belly": ((0.62, 0.6, 0.5), 0.8),
                  "scale": ((0.26, 0.38, 0.42), 0.55), "scale_l": ((0.4, 0.52, 0.5), 0.55), "fin": ((0.6, 0.44, 0.24), 0.8), "fin_d": ((0.4, 0.28, 0.18), 0.8),
                  "barnacle": ((0.7, 0.66, 0.54), 0.95), "ink": ((0.07, 0.09, 0.12), 0.7), "lip": ((0.56, 0.42, 0.4), 0.7), "kelp": ((0.18, 0.34, 0.22), 0.9),
                  "kelp_l": ((0.28, 0.44, 0.26), 0.9), "coral": ((0.74, 0.44, 0.4), 0.8), "coral_l": ((0.84, 0.6, 0.5), 0.8), "bubble": ((0.66, 0.84, 0.86), 0.3)})
    lamp = _glow(cid, "lantern", (1.0, 0.82, 0.42))
    rnd = random.Random(404)
    P = _Parts()
    Z = FISH_Z
    BR = V((0.88, 1.5, 0.98))

    def surf(az, el, k=1.0):
        d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        return V((d.x * BR.x, d.y * BR.y, d.z * BR.z)) * k + V((0, 0, Z)), V((d.x / BR.x, d.y / BR.y, d.z / BR.z)).normalized()
    # ---------------- corpo gordo, barriga clara, escamas-placa com cracas ----------------
    P.add("body", mk.blob("trunk", 1.0, (0, 0, Z), M["hide"], tuple(BR), 3), mk.blob("belly", 1.0, (0, -0.1, Z - 0.3), M["belly"], (0.8, 1.42, 0.72), 3))
    for sx in (1, -1):
        for row, el in enumerate((0.55, 0.2, -0.12)):
            for k in range(5):
                az = (0 if sx > 0 else math.pi) + sx * (-0.95 + 0.44 * k + 0.2 * (row % 2))
                pos, nrm = surf(az, el)
                P.add("body", _aim([_flat(mk.blob("scale%d_%d_%d" % (sx, row, k), 1.0, (0, 0, 0.01), M["scale_l" if (row + k) % 3 == 0 else "scale"], (0.25, 0.3, 0.07), 1))], pos, nrm))
    for k in range(11):                                                                      # cracas no dorso
        az, el = rnd.uniform(0, math.tau), rnd.uniform(0.75, 1.3)
        pos, nrm = surf(az, el)
        q = rnd.uniform(0.07, 0.13)
        P.add("body", _aim([_flat(ck.tube("barn%d" % k, (0, 0, -0.03), (0, 0, q * 1.2), q, q * 0.55, M["barnacle"], 6)), mk.blob("barn_in%d" % k, 1.0, (0, 0, q * 1.2), M["ink"], (q * 0.4, q * 0.4, 0.015), 1)], pos, nrm))
    cb, _n = surf(math.radians(150), 1.0)                                                    # um coral crescido no dorso, do lado -X
    P.add("body", _limb3("coral", [cb, cb + V((-0.14, 0.05, 0.4)), cb + V((-0.3, 0.12, 0.78))], [0.12, 0.09, 0.05], M["coral"], 5),
          _limb3("coral_b", [cb + V((-0.1, 0.04, 0.3)), cb + V((0.1, 0.16, 0.52)), cb + V((0.16, 0.24, 0.8))], [0.08, 0.06, 0.035], M["coral"], 4),
          _limb3("coral_c", [cb + V((-0.2, 0.08, 0.52)), cb + V((-0.44, -0.04, 0.62)), cb + V((-0.54, -0.08, 0.86))], [0.07, 0.05, 0.03], M["coral_l"], 4))
    for k in range(6):                                                                       # algas penduradas na barriga
        y = -0.8 + 0.34 * k
        x = 0.24 * (1 if k % 2 else -1)
        P.add("body", _slab("kelp%d" % k, (x, y, Z - 0.9), (x * 1.3, y + 0.16, Z - 1.16 - 0.1 * (k % 3)), 0.12, 0.025, M["kelp" if k % 2 else "kelp_l"], (1, 0, 0), 0.04))
    for sx in (1, -1):                                                                       # nadadeiras ventrais pequenas
        P.add("body", _fan("ventral%d" % sx, (sx * 0.4, 0.5, Z - 0.8), (sx * 0.4, 0.6, -0.7), (0, 1, 0.5), 3, 0.42, 0.16, 70, [M["fin"], M["fin_d"]], 0.035))
    # ---------------- cabeça: testa, beiço, olhos-lanterna, pálpebras ----------------
    P.add("head", mk.blob("skull", 1.0, (0, -1.22, Z + 0.02), M["hide_l"], (0.76, 0.74, 0.82), 3), _dome("brow", (0, -1.5, Z + 0.56), (0.5, 0.36, 0.2), M["hide"], 2, False),
          mk.blob("lip_up", 1.0, (0, -1.9, Z - 0.2), M["lip"], (0.46, 0.2, 0.13), 2), _dome("nostril_r", (0.16, -1.96, Z + 0.06), (0.05, 0.04, 0.04), M["ink"], 1),
          _dome("nostril_l", (-0.16, -1.96, Z + 0.06), (0.05, 0.04, 0.04), M["ink"], 1))
    for k in range(4):                                                                       # cracas na testa
        P.add("head", _flat(ck.tube("brow_barn%d" % k, (-0.3 + 0.2 * k, -1.44 - 0.05 * (k % 2), Z + 0.68), (-0.3 + 0.2 * k, -1.46 - 0.05 * (k % 2), Z + 0.82), 0.08, 0.045, M["barnacle"], 6)))
    P.add("jaw", mk.blob("chin", 1.0, (0, -1.62, Z - 0.46), M["belly"], (0.52, 0.46, 0.2), 2), mk.blob("lip_lo", 1.0, (0, -1.96, Z - 0.4), M["lip"], (0.42, 0.17, 0.11), 2))
    for sx in (1, -1):
        ec = V((sx * 0.62, -1.42, Z + 0.22))
        P.add("core", mk.blob("eye%d" % sx, 1.0, ec, lamp, (0.2, 0.3, 0.3), 2))
        P.add("head", _hoop("socket%d" % sx, Z0, 0.33, 0.07, M["hide_d"], 12, 4), mk.blob("pupil%d" % sx, 1.0, ec + V((sx * 0.19, -0.02, -0.02)), M["ink"], (0.04, 0.05, 0.16), 1))
        sock = P.by["head"][-2]
        for v in sock.data.vertices:                                                         # aro deitado -> de pé no plano YZ, na lateral
            v.co = V((ec.x + sx * 0.04 + v.co.z, ec.y + v.co.x, ec.z + v.co.y))
        lid = mk.blob("lid%d" % sx, 1.0, ec + V((sx * 0.02, 0, 0.02)), M["hide_d"], (0.24, 0.35, 0.34), 2)
        for v in lid.data.vertices:                                                          # meia-calota de cima: meio dormindo
            if v.co.z < ec.z + 0.02:
                v.co.z = ec.z + 0.02
        P.add("lids", lid)
    for sx, bone in ((1, "barb_r"), (-1, "barb_l")):
        P.add(bone, _vine("barb", [(sx * 0.36, -1.86, Z - 0.3), (sx * 0.6, -2.0, Z - 0.6), (sx * 0.78, -1.8, Z - 0.98), (sx * 0.7, -1.5, Z - 1.25)], 0.055, 0.016, M["lip"], 5, 3))
    # ---------------- nadadeiras ----------------
    for sx, bone in ((1, "fin_r"), (-1, "fin_l")):
        P.add(bone, _fan("pect", (sx * 0.8, -0.45, Z - 0.3), (sx * 0.86, 0.3, -0.42), (0, 1, 0.1), 5, 1.0, 0.3, 96, [M["fin"], M["fin_d"]], 0.045, 0.66, 0.2, rnd),
              _dome("pect_root", (sx * 0.8, -0.45, Z - 0.3), (0.16, 0.2, 0.16), M["hide_d"], 1, False))
    for k in range(7):                                                                       # vela rasgada no dorso
        y = -0.62 + 0.25 * k
        zb = Z + BR.z * math.sqrt(max(0.05, 1 - (y / BR.y) ** 2)) - 0.08
        ln = (0.5 + 0.5 * math.sin(math.pi * (k + 0.6) / 7.2)) * (1.0 - 0.25 * rnd.random())
        P.add("dorsal", _flat(ck.blade("sail%d" % k, (0, y, zb), (0, y + 0.3, zb + ln), 0.3, 0.04, M["fin" if k % 2 else "fin_d"], (0, 1, -0.2), 0.5)))
    # ---------------- cauda em dois ossos ----------------
    P.add("tail1", mk.blob("tail_a", 1.0, (0, 1.36, Z), M["hide"], (0.62, 0.78, 0.76), 2), mk.blob("tail_belly", 1.0, (0, 1.3, Z - 0.2), M["belly"], (0.44, 0.58, 0.46), 2))
    P.add("tail2", mk.blob("tail_b", 1.0, (0, 2.0, Z), M["hide_d"], (0.36, 0.5, 0.48), 2),
          _fan("fluke", (0, 2.25, Z), (0, 1, 0), (0, 0, 1), 7, 1.05, 0.34, 130, [M["fin"], M["fin_d"]], 0.045, 0.7, 0.18, rnd))
    # ---------------- bolhas de sonho ----------------
    for k, (x, y, z, q) in enumerate(((0.1, -1.98, Z + 0.36, 0.06), (-0.04, -1.9, Z + 0.62, 0.09), (0.1, -1.76, Z + 0.95, 0.13), (-0.06, -1.6, Z + 1.38, 0.2))):
        P.add("dream", mk.blob("dream%d" % k, 1.0, (x, y, z), M["bubble"], (q, q, q), 2 if k == 3 else 1))
    P.add("dream", mk.blob("dream_mote", 1.0, (-0.06, -1.6, Z + 1.38), lamp, (0.07, 0.07, 0.07), 1))
    P.finish(arm, cid)
    _fish_clips(arm)
    _plant(arm, cid)
    return arm


def _fish_clips(arm):
    s = math.sin
    tail = lambda seq: {"tail1": [K(q[0], (q[2] if len(q) > 2 else 0, q[1], 0)) for q in seq], "tail2": [K(q[0], ((q[2] if len(q) > 2 else 0) * 0.6, q[1] * 1.4, 0)) for q in seq]}     # (quadro, bate°[, sobe°])
    fins = lambda seq: {"fin_r": [K(q[0], (0, q[2] if len(q) > 2 else 0, q[1])) for q in seq], "fin_l": [K(q[0], (0, -(q[2] if len(q) > 2 else 0), -q[1])) for q in seq]}             # (quadro, sobe°[, varre°])
    jaw = lambda seq: [K(f, (a, 0, 0)) for f, a in seq]
    lids = lambda seq: [K(f, Z0, (0, v, 0)) for f, v in seq]                                 # > 0 = abre, < 0 = fecha
    dream = lambda seq: [K(q[0], Z0, (0, q[2] if len(q) > 2 else 0, 0), q[1]) for q in seq]
    barb = lambda seq: {"barb_r": [K(f, (a, 0, b)) for f, a, b in seq], "barb_l": [K(f, (a, 0, -b)) for f, a, b in seq]}

    def loop(n, step, k, pitch=0.0):
        return {"body": _lp(n, step, lambda ph: ((pitch + 1.5 * s(ph + 0.5), 2 * k * s(ph), 2 * s(ph * 2)), (0, 0.08 * s(ph - 0.4), 0), ONE)),
                "head": _lp(n, step, lambda ph: ((0, -2.5 * k * s(ph), 0), Z0, ONE)),
                "tail1": _lp(n, step, lambda ph: ((0, 9 * k * s(ph - 0.9), 0), Z0, ONE)), "tail2": _lp(n, step, lambda ph: ((0, 14 * k * s(ph - 1.7), 0), Z0, ONE)),
                "fin_r": _lp(n, step, lambda ph: ((0, 6 * s(ph), 8 * k * s(ph * 2)), Z0, ONE)), "fin_l": _lp(n, step, lambda ph: ((0, -6 * s(ph), -8 * k * s(ph * 2 + 0.6)), Z0, ONE)),
                "dorsal": _lp(n, step, lambda ph: ((0, 0, 5 * s(ph * 2 - 0.6)), Z0, ONE)),
                "jaw": _lp(n, step, lambda ph: ((4 + 4 * s(ph * 2), 0, 0), Z0, ONE)), "lids": _lp(n, step, lambda ph: (Z0, (0, -0.03 + 0.03 * s(ph), 0), ONE)),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.06 * s(ph * 2),) * 3)),
                "barb_r": _lp(n, step, lambda ph: ((6 * s(ph * 2), 0, 5 * s(ph)), Z0, ONE)), "barb_l": _lp(n, step, lambda ph: ((6 * s(ph * 2 + 0.7), 0, 5 * s(ph)), Z0, ONE)),
                "dream": _lp(n, step, lambda ph: (Z0, (0, 0.07 * s(ph), 0), (1 + 0.1 * s(ph * 2 + 1),) * 3))}
    _sclip(arm, "idle", 80, loop(80, 4, 1.0), loop=True)
    _sclip(arm, "run", 40, loop(40, 2, 2.2, 4.0), loop=True)
    G = {}
    # bocada (5): recua de boca aberta e fecha o beiço à frente
    G["strike"] = ({"body": [K(3, (-8, 0, 0), (0, 0.06, -0.2)), K(5, (8, 0, 0), (0, -0.06, 0.42)), K(8, (6, 0, 0), (0, -0.04, 0.36)), K(15, Z0)],
                    "head": [K(3, (-10, 0, 0)), K(5, (6, 0, 0)), K(12, Z0)], "jaw": jaw([(3, 34), (5, -2), (8, 0), (14, 4)]), "lids": lids([(3, 0.1), (5, 0.04), (14, 0)]),
                    "core": _sc([(3, 1.25), (5, 0.95), (12, 1.0)]), **tail([(3, 18), (5, -22), (9, -10), (15, 0)]), **fins([(3, 30), (5, -24, 20), (9, -12, 10), (15, 0)]),
                    **barb([(3, -20, 10), (5, 30, 0), (12, 0, 0)]), "dream": dream([(5, 0.7), (12, 1.0)])}, 5, 18)
    # arremesso (5): o corpo inteiro avança de cabeça, a cauda chicoteia
    G["lunge"] = ({"root": [K(3, Z0, (0, 0, -0.3)), K(5, Z0, (0, 0, 0.95)), K(9, Z0, (0, 0, 0.9)), K(15, Z0, (0, 0, 0.3)), K(20, Z0)],
                   "body": [K(3, (-10, 0, 0)), K(5, (10, 0, 0)), K(9, (8, 0, 0)), K(16, Z0)], "jaw": jaw([(3, 10), (5, 28), (9, 24), (15, 4)]), "lids": lids([(5, 0.12), (10, 0.1), (16, 0)]),
                   "core": _sc([(3, 1.3), (5, 0.9), (12, 1.0)]), **tail([(3, 26), (5, -30), (7, 22), (9, -16), (12, 10), (16, 0)]), **fins([(3, 34), (5, -10, 40), (9, -8, 36), (16, 0)]),
                   "dorsal": [K(5, (0, 0, 10)), K(9, (0, 0, -8)), K(14, Z0)], **barb([(3, -10, 6), (5, 40, -6), (9, 36, -6), (16, 0, 0)]),
                   "dream": dream([(3, 1.0, 0.0), (5, 0.6, 0.0), (14, 0.8, 0.0), (20, 1.0, 0.0)])}, 5, 22)
    # barrigada (10): sobe devagar e desce de barriga; as nadadeiras batem para baixo
    G["ground"] = ({"body": [K(5, (-6, 0, 0), (0, 0.2, 0)), K(8, (-10, 0, 0), (0, 0.36, 0)), K(10, (4, 0, 0), (0, -0.4, 0), (1.06, 0.92, 1.06)), K(13, (3, 0, 0), (0, -0.3, 0), (1.03, 0.96, 1.03)), K(22, Z0)],
                    "jaw": jaw([(8, 16), (10, 0), (16, 4)]), "lids": lids([(8, 0.08), (10, -0.06), (18, 0)]), "core": _sc([(5, 1.2), (8, 1.5), (10, 0.8), (16, 1.0)]),
                    **tail([(5, 8, 10), (8, 12, 18), (10, -6, -16), (14, 0, -8), (22, 0, 0)]), **fins([(5, 30), (8, 52), (10, -30), (13, -22), (22, 0)]),
                    "dorsal": [K(8, (0, 0, 8)), K(10, (0, 0, -6)), K(16, Z0)], **barb([(8, -16, 8), (10, 24, 14), (18, 0, 0)]),
                    "dream": dream([(8, 1.1, 0.1), (10, 1.3, -0.1), (16, 1.1, 0.0), (22, 1.0, 0.0)])}, 10, 26)
    # sonha (summon, 11): fecha os olhos de vez, para de nadar e as bolhas de sonho incham e sobem
    sleep = ({"body": [K(5, (2, 0, 0), (0, -0.05, 0)), K(11, (4, 0, 3), (0, -0.1, 0)), K(20, (4, 0, -3), (0, -0.08, 0)), K(28, Z0)],
              "jaw": jaw([(5, 2), (9, 22), (11, 26), (20, 18), (28, 4)]), "lids": lids([(5, -0.1), (9, -0.2), (20, -0.2), (28, 0)]), "core": _sc([(5, 0.9), (9, 0.7), (20, 0.7), (28, 1.0)]),
              **tail([(11, 4), (20, -4), (28, 0)]), **fins([(9, -14), (20, -16), (28, 0)]), **barb([(11, 8, 4), (20, 10, 4), (28, 0, 0)]),
              "dream": dream([(5, 0.9, 0.0), (9, 1.2, 0.05), (11, 1.8, 0.2), (15, 1.6, 0.25), (20, 1.9, 0.3), (25, 1.3, 0.1), (29, 1.0, 0.0)])}, 11, 30)
    # acorda (7): os olhos escancaram, a boca abre, o corpo estremece
    G["shout"] = ({"body": [K(4, (4, 0, 0)), K(7, (-10, 0, 4), Z0, (1.04, 1.04, 1.04)), K(9, (-10, 0, -4)), K(11, (-9, 0, 4)), K(13, (-9, 0, -4)), K(15, (-8, 0, 0)), K(21, Z0)],
                   "head": [K(7, (-8, 0, 0)), K(15, (-6, 0, 0)), K(21, Z0)], "jaw": jaw([(4, 0), (7, 44), (15, 40), (21, 4)]), "lids": lids([(4, -0.08), (7, 0.24), (15, 0.22), (21, 0)]),
                   "core": _sc([(4, 0.8), (7, 1.5), (9, 1.3), (11, 1.5), (13, 1.3), (15, 1.45), (21, 1.0)]), **tail([(7, 14, 10), (10, -14, 10), (13, 14, 10), (16, -8, 4), (21, 0, 0)]),
                   **fins([(4, -10), (7, 40), (9, 30), (11, 40), (13, 30), (15, 38), (21, 0)]), "dorsal": [K(7, (0, 0, 8)), K(9, (0, 0, -8)), K(11, (0, 0, 8)), K(13, (0, 0, -8)), K(18, Z0)],
                   **barb([(7, -30, 24), (15, -26, 22), (21, 0, 0)]), "dream": dream([(7, 0.2, 0.0), (15, 0.2, 0.0), (22, 1.0, 0.0)])}, 7, 24)
    # rabanada (8): uma volta inteira devagar, a cauda varre (acaba em -360°)
    G["spin"] = ({"body": [K(4, (0, 36, -6)), K(6, (2, -60, 6)), K(8, (2, -170, 6)), K(10, (2, -270, 4)), K(13, (1, -340, 0)), K(16, (0, -360, 0)), K(24, (0, -360, 0))],
                  **tail([(4, -26), (6, 30), (10, 34), (14, 14), (20, 0)]), **fins([(4, 20), (8, 8, 20), (13, 8, 14), (20, 0)]), "jaw": jaw([(4, 10), (8, 4)]),
                  "lids": lids([(6, 0.08), (16, 0)]), "core": _sc([(4, 1.2), (8, 0.9), (16, 1.0)]), "dream": dream([(4, 0.8), (16, 0.8), (24, 1.0)])}, 8, 26)
    # guarda (6): fecha os olhos, dobra as nadadeiras para a frente e encolhe
    G["brace"] = ({"body": [K(6, (-4, 0, 0), (0, 0, -0.1), (0.97, 0.97, 0.97)), K(12, (-4, 0, 0), (0, 0, -0.1), (0.97, 0.97, 0.97))], "jaw": jaw([(6, -2), (12, -2)]),
                   "lids": lids([(6, -0.2), (12, -0.2)]), "core": _sc([(6, 0.7), (12, 0.7)]), **fins([(6, -20, -40), (12, -20, -40)]), **tail([(6, 20), (12, 20)]),
                   **barb([(6, 20, -10), (12, 20, -10)]), "dream": dream([(6, 0.6), (12, 0.6)])}, 6, 18)
    _families(arm, G, {"summon": sleep})
    _sclip(arm, "dash", 14, {"root": [K(3, Z0, (0, 0, 0.3)), K(11, Z0, (0, 0, 0.3))], "body": [K(3, (6, 0, 0)), K(11, (6, 0, 0))], **tail([(3, -24), (6, 24), (9, -20), (12, 10)]),
                             **fins([(3, -8, 40), (11, -8, 40)]), "lids": lids([(3, 0.1), (11, 0.1)]), **barb([(3, 36, -6), (11, 36, -6)])})
    _sclip(arm, "jump", 16, {"body": [K(3, (4, 0, 0), (0, -0.1, 0)), K(8, (-8, 0, 0), (0, 0.5, 0)), K(13, (4, 0, 0), (0, 0.06, 0))], **fins([(3, 36), (6, -24), (10, 20), (14, 0)]),
                             **tail([(3, 0, 12), (8, 0, -14), (13, 0, 0)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-6, 0, 8), (0, -0.04, -0.14)), K(5, (2, 0, -3), (0, 0, -0.04)), K(8, Z0)], "jaw": jaw([(2, 22), (6, 4)]), "lids": lids([(2, 0.16), (7, 0)]),
                            "core": _sc([(2, 0.7), (6, 1.0)]), **tail([(2, 16), (6, 0)]), **fins([(2, 30), (5, -6), (9, 0)]), **barb([(2, -20, 14), (7, 0, 0)]), "dream": dream([(2, 0.5), (8, 1.0)])})
    # die: estremece, as lanternas piscam e apagam, afunda devagar e deita de lado; as bolhas estouram
    _sclip(arm, "die", 36, {
        "body": [K(4, (-8, 0, 6), (0, 0.1, 0)), K(10, (4, 0, -6), (0, -0.1, 0)), K(16, (2, 0, 14), (0, -0.3, 0)), K(22, (0, 0, 30), (0, -0.48, 0)), K(27, (0, 0, 40), (0, -0.55, 0)),
                 K(30, (0, 0, 39), (0, -0.54, 0)), K(33, (0, 0, 40), (0, -0.55, 0))],
        "head": [K(10, (0, 6, 0)), K(22, (0, 0, 6)), K(28, (0, 0, 8))], "jaw": jaw([(4, 30), (10, 10), (20, 22), (28, 26)]), "lids": lids([(4, 0.2), (10, 0), (18, -0.14), (26, -0.21)]),
        "core": _sc([(3, 1.5), (6, 0.8), (9, 1.4), (12, 0.7), (16, 1.0), (22, 0.5), (28, 0.3)]), **tail([(4, 20), (9, -20), (14, 14), (20, -6, -10), (27, 0, -16), (33, 0, -16)]),
        **fins([(4, 40), (9, -20), (14, 26), (20, 40, 40), (27, 50, 66), (33, 50, 66)]), "dorsal": [K(10, (0, 0, 8)), K(22, (0, 0, -14)), K(28, (0, 0, -18))],
        **barb([(4, -24, 16), (14, 10, 6), (24, 30, 0), (30, 34, 0)]), "dream": dream([(4, 1.3, 0.1), (8, 1.6, 0.2), (11, 0.05, 0.25), (34, 0.05, 0.25)])})


# ---------------------------------------------------------------------------
# Durgrim, o Coração-Forja (Profundas de Durgrim, final): construto-fornalha anão
# ---------------------------------------------------------------------------
DG_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.95), (0, 0, 1.15), "root"),
    "head": ((0, -0.2, 2.34), (0, -0.2, 2.54), "body"),
    "door_r": ((0.42, -0.9, 1.56), (0.42, -0.9, 1.76), "body"),          # rot y > 0 = a folha +X abre
    "door_l": ((-0.42, -0.9, 1.56), (-0.42, -0.9, 1.76), "body"),
    "core": ((0, -0.72, 1.56), (0, -0.72, 1.76), "body"),               # o coração da forja (escala)
    "bellow_r": ((0.82, 0.12, 2.2), (0.82, 0.12, 2.4), "body"),         # foles (escala y = sopra)
    "bellow_l": ((-0.82, 0.12, 2.2), (-0.82, 0.12, 2.4), "body"),
    "arm_r": ((1.24, 0, 1.92), (1.24, 0, 2.12), "body"),
    "fore_r": ((1.4, 0, 1.3), (1.4, 0, 1.5), "arm_r"),                  # o martelo
    "arm_l": ((-1.24, 0, 1.92), (-1.24, 0, 2.12), "body"),
    "fore_l": ((-1.4, 0, 1.3), (-1.4, 0, 1.5), "arm_l"),                # a tenaz
    "leg_r": ((0.46, 0, 0.9), (0.46, 0, 1.1), "root"),
    "leg_l": ((-0.46, 0, 0.9), (-0.46, 0, 1.1), "root"),
}
DG_LIFT = 0.009


def deep_durgrim(cid="mob_tdg_deep_final"):
    arm = mk.lp.make_armature("rig_" + cid, DG_BONES)
    M = _mk(cid, {"iron": ((0.27, 0.28, 0.32), 0.55), "iron_l": ((0.4, 0.42, 0.46), 0.5), "iron_d": ((0.16, 0.17, 0.2), 0.6), "brass": ((0.64, 0.5, 0.22), 0.4),
                  "copper": ((0.58, 0.36, 0.24), 0.45), "leather": ((0.42, 0.27, 0.17), 0.95), "leather_d": ((0.28, 0.18, 0.12), 0.95), "wood": ((0.36, 0.25, 0.16), 0.9),
                  "soot": ((0.08, 0.07, 0.08), 0.9), "stone": ((0.4, 0.38, 0.36), 0.95)})
    ember = _glow(cid, "ember", (1.0, 0.62, 0.22))
    P = _Parts()
    ir, irl, ird, br = M["iron"], M["iron_l"], M["iron_d"], M["brass"]
    # ---------------- fornalha (tronco) ----------------
    P.add("body", _flat(ck.tube("barrel", (0, 0, 0.98), (0, 0, 2.16), 0.86, 0.8, ir, 10)), _dome("cap", (0, 0, 2.14), (0.8, 0.8, 0.26), ird, 2), _bx("pelvis", (1.06, 0.74, 0.3), (0, 0, 0.94), ird, None, 0.05))
    for k, z in enumerate((1.08, 2.06)):
        P.add("body", _hoop("band%d" % k, (0, 0, z), 0.86 - 0.05 * k, 0.065, br, 14, 4))
        for j in range(8):
            a = math.tau * (j + 0.5) / 8
            P.add("body", _dome("rivet%d_%d" % (k, j), _pol(a, 0.92 - 0.05 * k, z), (0.05, 0.05, 0.05), irl, 1))
    P.add("body", _bx("frame", (1.02, 0.24, 1.02), (0, -0.76, 1.56), irl, None, 0.05), _bx("recess", (0.8, 0.1, 0.8), (0, -0.85, 1.56), M["soot"]),
          _bx("lintel", (1.14, 0.3, 0.14), (0, -0.78, 2.12), br), _bx("sill", (1.14, 0.34, 0.12), (0, -0.8, 1.0), br))
    # coração da forja: dois gomos e uma ponta, numa grelha
    P.add("core", mk.blob("heart_a", 1.0, (0.12, -0.8, 1.64), ember, (0.19, 0.1, 0.2), 2), mk.blob("heart_b", 1.0, (-0.12, -0.8, 1.64), ember, (0.19, 0.1, 0.2), 2),
          _flat(ck.tube("heart_c", (0, -0.8, 1.6), (0, -0.8, 1.26), 0.26, 0.02, ember, 6)))
    for sx, bone in ((1, "door_r"), (-1, "door_l")):
        x = sx * 0.21
        P.add(bone, _bx("leaf", (0.4, 0.07, 0.8), (x, -0.92, 1.56), ir), _bx("strap_t", (0.42, 0.09, 0.08), (x, -0.925, 1.82), br), _bx("strap_b", (0.42, 0.09, 0.08), (x, -0.925, 1.3), br),
              _bx("hinge", (0.07, 0.11, 0.84), (sx * 0.43, -0.92, 1.56), ird), _dome("knob", (sx * 0.07, -0.97, 1.56), (0.05, 0.05, 0.05), br, 1))
        for j in range(3):                                                                   # frestas por onde o coração vaza
            P.add(bone, _bx("slit%d" % j, (0.22, 0.03, 0.045), (x, -0.962, 1.46 + 0.1 * j), ember))
    # costas: caldeira de cobre e duas chaminés
    P.add("body", _flat(ck.tube("boiler", (-0.52, 0.86, 1.42), (0.52, 0.86, 1.42), 0.3, 0.3, M["copper"], 8)), _hoop("boiler_band", Z0, 0.31, 0.04, br, 10, 4))
    bb = P.by["body"][-1]
    for v in bb.data.vertices:
        v.co = V((v.co.z, 0.86 + v.co.x, 1.42 + v.co.y))
    for sx in (1, -1):
        b0, b1 = V((sx * 0.36, 0.56, 1.9)), V((sx * 0.5, 0.78, 3.0))
        P.add("body", _flat(ck.tube("stack%d" % sx, b0, b1, 0.18, 0.14, ird, 7)), _flat(ck.tube("stack_rim%d" % sx, b1 + V((0, 0, -0.1)), b1 + V((0, 0, 0.04)), 0.19, 0.19, br, 7)),
              mk.blob("stack_fire%d" % sx, 1.0, b1 + V((0, 0, 0.03)), ember, (0.11, 0.11, 0.05), 1),
              ck.tube("pipe%d" % sx, (sx * 0.5, 0.86, 1.5), (sx * 0.62, 0.5, 2.05), 0.06, 0.06, M["copper"], 5))
    # ---------------- foles nos ombros ----------------
    for sx, bone in ((1, "bellow_r"), (-1, "bellow_l")):
        c = V((sx * 0.82, 0.12, 2.2))
        parts = [_dome("board_lo", c + V((0, 0, 0.03)), (0.42, 0.42, 0.06), M["wood"], 1)]
        for j in range(4):
            rr = 0.4 if j % 2 == 0 else 0.3
            parts.append(_flat(mk.blob("pleat%d" % j, 1.0, c + V((0, 0, 0.14 + 0.115 * j)), M["leather" if j % 2 == 0 else "leather_d"], (rr, rr, 0.075), 1)))
        parts += [_dome("board_hi", c + V((0, 0, 0.6)), (0.42, 0.42, 0.06), M["wood"], 1), _bx("handle", (0.1, 0.5, 0.08), c + V((0, 0, 0.68)), br),
                  ck.tube("nozzle", c + V((0, -0.3, 0.06)), c + V((-sx * 0.3, -0.52, -0.08)), 0.09, 0.05, br, 6)]
        P.add(bone, parts)
    # ---------------- cabeça: elmo de anão, viseira acesa, barba de placas ----------------
    hc = V((0, -0.3, 2.58))
    P.add("head", _flat(mk.blob("helm", 1.0, hc, irl, (0.36, 0.36, 0.36), 1)), _bx("crest", (0.1, 0.66, 0.14), hc + V((0, 0.02, 0.36)), br), _bx("nasal", (0.08, 0.08, 0.3), hc + V((0, -0.36, -0.02)), br),
          _bx("brow", (0.62, 0.1, 0.09), hc + V((0, -0.33, 0.12)), br), ck.tube("neck", (0, -0.14, 2.24), (0, -0.2, 2.4), 0.2, 0.18, ird, 6))
    for sx in (1, -1):
        P.add("head", _bx("eye%d" % sx, (0.15, 0.04, 0.055), hc + V((sx * 0.16, -0.345, 0.02)), ember),
              _flat(ck.tube("horn%d" % sx, hc + V((sx * 0.32, 0, 0.12)), hc + V((sx * 0.62, 0.04, 0.44)), 0.1, 0.03, br, 5)))
    for i in range(-2, 3):
        ln = 0.52 - 0.09 * abs(i)
        P.add("head", _slab("beard%d" % i, hc + V((i * 0.13, -0.36, -0.16)), hc + V((i * 0.17, -0.5, -0.16 - ln * 1.15)), 0.13, 0.05, br if i % 2 == 0 else M["copper"], (1, 0, 0), 0.07))
    # ---------------- braços: martelo (+X) e tenaz (-X) ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        sh, el = V((sx * 1.24, 0, 1.92)), V((sx * 1.4, 0, 1.3))
        P.add("arm_" + sfx, _flat(mk.blob("shoulder", 1.0, sh, ird, (0.3, 0.3, 0.3), 1)), _flat(ck.tube("piston", sh, el, 0.13, 0.13, irl, 6)),
              _flat(ck.tube("sleeve", sh.lerp(el, 0.12), sh.lerp(el, 0.62), 0.19, 0.19, br, 7)), _flat(mk.blob("elbow", 1.0, el, ird, (0.23, 0.23, 0.23), 1)))
    el = V((1.4, 0, 1.3))
    P.add("fore_r", _flat(ck.tube("haft", el, (1.42, -0.1, 0.78), 0.17, 0.15, M["wood"], 6)), _bx("head", (0.62, 1.04, 0.62), (1.42, -0.2, 0.52), ird, None, 0.06),
          _bx("face_f", (0.54, 0.1, 0.54), (1.42, -0.74, 0.52), irl), _bx("face_b", (0.54, 0.1, 0.54), (1.42, 0.34, 0.52), irl),
          _bx("hband_f", (0.68, 0.1, 0.68), (1.42, -0.52, 0.52), br), _bx("hband_b", (0.68, 0.1, 0.68), (1.42, 0.12, 0.52), br),
          _bx("hrune", (0.2, 0.3, 0.04), (1.42, -0.2, 0.84), ember), _hoop("hcollar", (1.41, -0.06, 0.96), 0.2, 0.05, br, 8, 4))
    el = V((-1.4, 0, 1.3))
    wr = V((-1.42, -0.1, 0.82))
    P.add("fore_l", _flat(ck.tube("fore", el, wr, 0.18, 0.2, ir, 6)), _flat(mk.blob("wrist", 1.0, wr, br, (0.24, 0.24, 0.18), 1)))
    for sx in (1, -1):
        P.add("fore_l", _limb3("jaw%d" % sx, [wr + V((sx * 0.12, -0.02, -0.06)), wr + V((sx * 0.3, -0.3, -0.26)), wr + V((sx * 0.07, -0.62, -0.42))], [0.1, 0.09, 0.045], irl, 5))
    # ---------------- pernas curtas de pistão ----------------
    for sx, bone in ((1, "leg_r"), (-1, "leg_l")):
        hip, ank = V((sx * 0.46, 0, 0.88)), V((sx * 0.5, 0, 0.3))
        P.add(bone, _flat(mk.blob("hip", 1.0, hip, ird, (0.26, 0.26, 0.24), 1)), _flat(ck.tube("thigh", hip, ank, 0.16, 0.16, irl, 6)), _flat(ck.tube("shin", hip.lerp(ank, 0.45), ank, 0.23, 0.25, ir, 7)),
              _bx("foot", (0.54, 0.8, 0.26), (sx * 0.5, -0.1, 0.13), ird, None, 0.04), _bx("toe", (0.58, 0.2, 0.2), (sx * 0.5, -0.44, 0.1), br))
    P.finish(arm, cid)
    _durgrim_clips(arm)
    _plant(arm, cid)
    return arm


def _durgrim_clips(arm):
    s = math.sin
    doors = lambda seq: {"door_r": [K(f, (0, a, 0)) for f, a in seq], "door_l": [K(f, (0, -a, 0)) for f, a in seq]}
    bel = lambda seq: {"bellow_r": [K(q[0], sc=(1, q[1], 1)) for q in seq], "bellow_l": [K(q[0], sc=(1, q[2] if len(q) > 2 else q[1], 1)) for q in seq]}
    legs = lambda seq: {"leg_r": [K(f, (-a, 0, 0), (0, DG_LIFT * abs(a), 0)) for f, a, b in seq], "leg_l": [K(f, (-b, 0, 0), (0, DG_LIFT * abs(b), 0)) for f, a, b in seq]}

    def loop(n, step, amp, beat):
        return {"body": _lp(n, step, lambda ph: ((1.2 * s(ph), 0, 0), (0, 0.015 * s(ph * beat), 0), ONE)),
                "head": _lp(n, step, lambda ph: ((2 * s(ph + 1.0), 6 * s(ph), 0), Z0, ONE)),
                "bellow_r": _lp(n, step, lambda ph: (Z0, Z0, (1, 0.8 + 0.22 * s(ph * beat), 1))), "bellow_l": _lp(n, step, lambda ph: (Z0, Z0, (1, 0.8 - 0.22 * s(ph * beat), 1))),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.1 * abs(s(ph * beat)),) * 3)),
                "door_r": _lp(n, step, lambda ph: ((0, 3 * max(0, s(ph * beat)), 0), Z0, ONE)), "door_l": _lp(n, step, lambda ph: ((0, -3 * max(0, -s(ph * beat)), 0), Z0, ONE)),
                "arm_r": _lp(n, step, lambda ph: ((-amp * s(ph), 0, 3), Z0, ONE)), "arm_l": _lp(n, step, lambda ph: ((amp * s(ph), 0, -3), Z0, ONE)),
                "fore_r": _lp(n, step, lambda ph: ((-4 - amp * 0.3 * (1 + s(ph)), 0, 0), Z0, ONE)), "fore_l": _lp(n, step, lambda ph: ((-8 - amp * 0.5 * (1 - s(ph)), 0, 0), Z0, ONE))}
    _sclip(arm, "idle", 48, loop(48, 3, 2.5, 2), loop=True)
    run = loop(24, 2, 12, 2)
    run.update(_legs_loop(24, 2, 18, DG_LIFT))
    run["body"] = _lp(24, 2, lambda ph: ((5, 3 * s(ph), 2.5 * s(ph)), (0, 0.04 * abs(s(ph)), 0), ONE))
    _sclip(arm, "run", 24, run, loop=True)
    G = {}
    # martelada (5): o martelo sobe por cima do ombro e desce à frente
    G["strike"] = ({**_arms([(3, (150, 6, 24), (-14, 8, 20)), (5, (46, 2, 0), (-20, 8, 26)), (8, (42, 2, 2), (-18, 8, 24)), (15, (0, 0, 0))]),
                    "body": [K(3, (-6, -12, 0)), K(5, (10, 14, 0)), K(8, (8, 12, 0)), K(15, Z0)], "head": [K(3, (-6, 6, 0)), K(5, (8, -6, 0)), K(12, Z0)],
                    **bel([(3, 1.15, 1.0), (5, 0.6, 0.9), (12, 0.85)]), "core": _sc([(3, 1.3), (5, 0.9), (12, 1.0)]), **doors([(3, 8), (5, 0)])}, 5, 18)
    # tenazada (5): inclina e a tenaz avança e fecha; o martelo fica atrás como contrapeso
    G["lunge"] = ({**_arms([(3, (-10, 10, 10), (-24, 12, 60)), (5, (-30, 12, 6), (84, 2, 6)), (9, (-28, 12, 6), (78, 2, 8)), (16, (0, 0, 0))]),
                   "body": [K(3, (-6, 10, 0)), K(5, (16, -14, 0)), K(9, (14, -12, 0)), K(16, Z0)], "head": [K(3, (4, -8, 0)), K(5, (-10, 10, 0)), K(9, (-8, 8, 0)), K(16, Z0)],
                   **bel([(3, 1.1), (5, 0.6), (12, 0.85)]), "core": _sc([(3, 1.3), (5, 0.9), (12, 1.0)])}, 5, 20)
    # A Forja Abre (cast_ground, 10): os foles enchem, a porta escancara, o coração incha e os dois foles sopram de uma vez
    G["ground"] = ({**_arms([(5, (-10, 26, 20)), (8, (-16, 40, 30)), (10, (10, 52, 6)), (15, (8, 50, 8)), (24, (0, 0, 0))]),
                    "body": [K(5, (-4, 0, 0)), K(8, (-10, 0, 0), (0, 0.03, 0)), K(10, (4, 0, 0), (0, -0.04, 0)), K(15, (2, 0, 0)), K(24, Z0)],
                    "head": [K(8, (-14, 0, 0)), K(10, (-6, 0, 0)), K(15, (-6, 0, 0)), K(22, Z0)], **doors([(5, 20), (8, 70), (10, 116), (16, 112), (21, 40), (25, 0)]),
                    **bel([(5, 1.2), (8, 1.36), (10, 0.42), (13, 0.5), (16, 1.0), (19, 0.5), (24, 0.85)]), "core": _sc([(5, 1.3), (8, 1.7), (10, 2.1), (13, 1.8), (16, 2.0), (21, 1.3), (25, 1.0)])}, 10, 26)
    # martelo no chão (slam, 8): as duas mãos no alto e o martelo desce no chão à frente; a fornalha salta
    pound = ({**_arms([(4, (150, 4, 20), (130, -10, 30)), (7, (166, 4, 30), (140, -10, 36)), (8, (58, 0, -8), (40, -6, 30)), (11, (56, 0, -8), (38, -6, 30)), (20, (0, 0, 0))]),
              "body": [K(4, (-8, 0, 0), (0, 0.03, 0)), K(7, (-12, 0, 0), (0, 0.05, 0)), K(8, (18, 0, 0), (0, -0.06, 0)), K(11, (16, 0, 0), (0, -0.05, 0)), K(20, Z0)],
              "head": [K(7, (-10, 0, 0)), K(8, (10, 0, 0)), K(16, Z0)], **doors([(7, 6), (8, 26), (12, 10), (18, 0)]), **bel([(4, 1.2), (7, 1.3), (8, 0.5), (14, 0.9)]),
              "core": _sc([(4, 1.2), (7, 1.5), (8, 0.9), (10, 1.4), (16, 1.0)])}, 8, 22)
    # brado (7): os braços flexionam para cima, os foles enchem e tremem, a porta entreabre
    G["shout"] = ({**_arms([(4, (10, 10, 30)), (7, (30, 70, 80)), (14, (28, 68, 78)), (20, (0, 0, 0))]),
                   "body": [K(4, (6, 0, 0)), K(7, (-10, 0, 0)), K(14, (-8, 0, 0)), K(20, Z0)], "head": [K(4, (8, 0, 0)), K(7, (-22, 0, 0)), K(9, (-20, 6, 0)), K(11, (-22, -6, 0)), K(14, (-20, 0, 0)), K(20, Z0)],
                   **doors([(4, 0), (7, 28), (9, 18), (11, 28), (13, 18), (15, 26), (20, 0)]), **bel([(4, 0.7), (7, 1.35), (9, 1.2), (11, 1.35), (13, 1.2), (15, 1.3), (20, 0.85)]),
                   "core": _sc([(4, 0.9), (7, 1.6), (9, 1.3), (11, 1.6), (13, 1.3), (15, 1.5), (20, 1.0)])}, 7, 22)
    # rodopio (8): o tronco dá uma volta inteira sobre o quadril com o martelo estendido (acaba em -360°)
    G["spin"] = ({**_arms([(4, (10, 50, 0), (0, 30, 30)), (8, (0, 84, -6), (0, 60, 10)), (13, (0, 78, -4), (0, 56, 12)), (20, (0, 0, 0))]),
                  "body": [K(4, (0, 40, 0)), K(6, (3, -60, 0)), K(8, (3, -170, 0)), K(10, (3, -270, 0)), K(13, (1, -340, 0)), K(16, (0, -360, 0)), K(22, (0, -360, 0))],
                  "head": [K(4, (0, -20, 0)), K(8, (0, 10, 0)), K(14, Z0)], **bel([(4, 1.2), (8, 0.6), (14, 0.85)]), "core": _sc([(4, 1.2), (8, 0.9), (16, 1.0)])}, 8, 22)
    # guarda (6): martelo e tenaz cruzados diante da porta fechada
    G["brace"] = ({**_arms([(6, (50, -30, 60), (54, -28, 84)), (12, (50, -30, 60), (54, -28, 84))]), "body": [K(6, (6, 0, 0), (0, -0.03, 0)), K(12, (6, 0, 0), (0, -0.03, 0))],
                   "head": [K(6, (12, 0, 0)), K(12, (12, 0, 0))], **bel([(6, 0.55), (12, 0.55)]), "core": _sc([(6, 0.6), (12, 0.6)])}, 6, 18)
    _families(arm, G, {"slam": pound})
    _sclip(arm, "dash", 12, {"body": [K(3, (16, 0, 0)), K(9, (16, 0, 0))], "head": [K(3, (-10, 0, 0)), K(9, (-10, 0, 0))], **_arms([(3, (-30, 12, 20)), (9, (-30, 12, 20))]),
                             **legs([(3, 16, -12), (9, 16, -12)]), **bel([(3, 0.5), (9, 0.5)]), "core": _sc([(3, 1.4), (9, 1.4)])})
    _sclip(arm, "jump", 14, {"body": [K(3, (4, 0, 0), (0, -0.05, 0)), K(7, (-4, 0, 0), (0, 0.05, 0)), K(11, (4, 0, 0), (0, -0.04, 0))], **_arms([(3, (-10, 10, 20)), (7, (20, 40, 10)), (11, (0, 6, 10))]),
                             **bel([(3, 0.5), (7, 1.3), (11, 0.7)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-7, 0, 4)), K(5, (3, 0, -2)), K(8, Z0)], "head": [K(2, (-12, 0, 6)), K(6, Z0)], **doors([(2, 20), (5, 0)]), **bel([(2, 0.5), (6, 0.85)]),
                            "core": _sc([(2, 0.6), (6, 1.0)]), **_arms([(2, (-14, 18, 20)), (7, (0, 0, 0))])})
    # die: o coração dispara e apaga, a porta cai aberta, os foles murcham, os braços despencam e a fornalha arria para a frente
    _sclip(arm, "die", 32, {
        "body": [K(4, (-6, 0, 0)), K(10, (4, 0, 3)), K(16, (6, 0, -3), (0, -0.05, 0)), K(22, (10, 0, -4), (0, -0.1, 0)), K(25, (9, 0, -4), (0, -0.09, 0)), K(28, (10, 0, -4), (0, -0.1, 0))],
        "head": [K(4, (-16, 0, 0)), K(10, (6, 8, 0)), K(18, (24, 10, 6)), K(24, (32, 12, 8))], **doors([(4, 30), (8, 6), (12, 60), (18, 120), (21, 110), (24, 118)]),
        **bel([(3, 1.3, 0.5), (6, 0.5, 1.3), (9, 1.3, 0.5), (12, 0.6, 1.2), (18, 0.4, 0.5), (24, 0.3, 0.34)]),
        "core": _sc([(3, 1.8), (5, 1.0), (7, 1.9), (9, 1.0), (11, 1.7), (14, 0.9), (18, 0.4), (24, 0.15)]),
        **_arms([(4, (-16, 24, 30)), (10, (20, 16, 10)), (18, (-8, 10, 6), (-12, 14, 10)), (24, (-12, 8, 10), (-16, 16, 12))]),
        "leg_r": [K(12, Z0), K(20, (0, 0, -6)), K(24, (0, 0, -8))], "leg_l": [K(12, Z0), K(20, (0, 0, 6)), K(24, (0, 0, 8))]})


# ---------------------------------------------------------------------------
# O Rei Sob a Pedra (Profundas de Durgrim, secreto): rei anão de pedra fundido ao trono-rocha, duas alavancas
# ---------------------------------------------------------------------------
KG_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 1.25), (0, 0, 1.45), "root"),
    "head": ((0, -0.05, 2.34), (0, -0.05, 2.54), "body"),
    "crown": ((0, -0.05, 2.94), (0, -0.05, 3.14), "head"),              # cristais acesos (escala)
    "beard": ((0, -0.4, 2.36), (0, -0.4, 2.56), "head"),                # rot x < 0 = a barba levanta para a frente
    "arm_r": ((0.92, 0, 2.08), (0.92, 0, 2.28), "body"),
    "fore_r": ((1.2, 0.0, 1.5), (1.2, 0.0, 1.7), "arm_r"),
    "arm_l": ((-0.92, 0, 2.08), (-0.92, 0, 2.28), "body"),
    "fore_l": ((-1.2, 0.0, 1.5), (-1.2, 0.0, 1.7), "arm_l"),
    "lever_r": ((1.95, -1.25, 0.3), (1.95, -1.25, 0.5), "root"),        # pivô dentro do calombo parado
    "lever_l": ((-1.95, -1.25, 0.3), (-1.95, -1.25, 0.5), "root"),
    "rubble": ((0, 0, 0.0), (0, 0, 0.2), "root"),                       # entulho em volta (loc y = salta)
}


def deep_king(cid="mob_tdg_deep_secret"):
    arm = mk.lp.make_armature("rig_" + cid, KG_BONES)
    M = _mk(cid, {"stone": ((0.37, 0.36, 0.36), 0.95), "stone_l": ((0.5, 0.48, 0.46), 0.9), "stone_d": ((0.23, 0.23, 0.25), 0.95), "slate": ((0.3, 0.33, 0.38), 0.9),
                  "gold": ((0.62, 0.5, 0.22), 0.5), "moss": ((0.26, 0.36, 0.2), 0.95), "brass": ((0.56, 0.42, 0.2), 0.5), "soot": ((0.08, 0.08, 0.1), 0.9),
                  "crystal_d": ((0.2, 0.42, 0.42), 0.4)})
    cry = _glow(cid, "crystal", (0.45, 0.95, 0.78))
    rnd = random.Random(909)
    P = _Parts()
    st, stl, std = M["stone"], M["stone_l"], M["stone_d"]
    # ---------------- trono-rocha (root, rente ao chão) ----------------
    P.add("root", _floor(_flat(mk.blob("base", 1.0, (0, 0.25, 0), std, (2.0, 1.9, 0.86), 2))), _floor(_flat(mk.blob("base_b", 1.0, (0.3, 0.6, 0.1), st, (1.5, 1.2, 1.0), 1))))
    for k, (x, y, sz) in enumerate(((1.7, 0.9, 0.6), (-1.75, 0.7, 0.7), (-1.3, 1.6, 0.55), (1.2, 1.7, 0.5), (0.1, 2.0, 0.6))):
        P.add("root", _floor(_flat(mk.blob("boulder%d" % k, 1.0, (x, y, 0.05), st if k % 2 else std, (sz, sz * 0.9, sz * 0.8), 1))))
    P.add("root", _bx("back", (1.8, 0.5, 3.3), (0, 1.02, 1.85), st, (-5, 0, 0), 0.1), _bx("back_cap", (1.2, 0.46, 0.5), (0, 1.12, 3.55), stl, (-5, 0, 6), 0.08))
    for sx in (1, -1):
        P.add("root", _bx("back_side%d" % sx, (0.5, 0.56, 2.5), (sx * 1.06, 0.98, 1.35), std, (-4, 0, sx * 4), 0.08),
              _bx("armrest%d" % sx, (0.62, 1.3, 0.56), (sx * 1.22, -0.2, 0.86), stl, (0, 0, sx * 3), 0.06), _bx("armrest_foot%d" % sx, (0.56, 0.5, 0.6), (sx * 1.22, -0.72, 0.36), st, None, 0.06),
              _crystal("back_cry%d" % sx, (sx * 0.94, 0.98, 2.5), (sx * 1.22, 1.08, 3.3), 0.16, M["crystal_d"]),
              _crystal("back_cry_b%d" % sx, (sx * 1.1, 0.9, 2.5), (sx * 1.5, 0.94, 2.96), 0.11, M["crystal_d"]))
    # colo, joelhos e pés fundidos na rocha
    P.add("root", _flat(mk.blob("lap", 1.0, (0, -0.25, 0.98), st, (0.95, 0.8, 0.44), 1)), _bx("apron", (0.6, 0.1, 0.74), (0, -1.02, 0.8), M["slate"], (12, 0, 0)),
          _bx("apron_trim", (0.64, 0.12, 0.1), (0, -1.1, 0.46), M["gold"], (12, 0, 0)))
    for sx in (1, -1):
        P.add("root", _bx("knee%d" % sx, (0.5, 0.7, 0.56), (sx * 0.5, -0.8, 0.78), stl, None, 0.07), _floor(_bx("shin%d" % sx, (0.46, 0.5, 0.8), (sx * 0.5, -1.02, 0.36), st, None, 0.05)),
              _floor(_bx("foot%d" % sx, (0.52, 0.66, 0.34), (sx * 0.5, -1.36, 0.14), std, None, 0.05)))
    # ---------------- tronco ----------------
    P.add("body", _bx("torso", (1.5, 0.84, 1.02), (0, 0.02, 1.82), stl, None, 0.12), _bx("belt", (1.36, 0.8, 0.2), (0, -0.02, 1.34), M["gold"], None, 0.04),
          _bx("buckle", (0.34, 0.1, 0.3), (0, -0.44, 1.36), M["brass"], (0, 45, 0)), _bx("collar", (1.0, 0.2, 0.3), (0, -0.4, 2.14), M["gold"], (10, 0, 0), 0.04),
          _crystal("chest_gem", (0, -0.44, 1.66), (0, -0.52, 1.96), 0.11, cry, 4))
    for sx in (1, -1):
        P.add("body", _flat(mk.blob("pauldron%d" % sx, 1.0, (sx * 0.9, 0, 2.3), std, (0.46, 0.46, 0.34), 1)), _hoop("pauldron_ring%d" % sx, (sx * 0.9, 0, 2.16), 0.44, 0.05, M["gold"], 10, 4),
              _dome("moss%d" % sx, (sx * 0.96, 0.12, 2.56), (0.26, 0.24, 0.1), M["moss"], 1, False))
    # ---------------- cabeça, coroa de cristais, barba de lajes ----------------
    hc = V((0, -0.05, 2.62))
    P.add("head", _bx("skull", (0.66, 0.64, 0.62), hc, stl, None, 0.09), _bx("brow", (0.72, 0.22, 0.15), hc + V((0, -0.28, 0.13)), std, (10, 0, 0)), _bx("nose", (0.17, 0.2, 0.24), hc + V((0, -0.38, -0.05)), st),
          _bx("neck", (0.5, 0.5, 0.2), (0, -0.02, 2.36), st), _hoop("crown_band", hc + V((0, 0, 0.3)), 0.4, 0.07, M["gold"], 10, 4))
    for sx in (1, -1):
        P.add("head", _bx("eye%d" % sx, (0.14, 0.04, 0.05), hc + V((sx * 0.18, -0.325, 0.02)), cry), _slab("mustache%d" % sx, hc + V((sx * 0.06, -0.38, -0.17)), hc + V((sx * 0.46, -0.36, -0.36)), 0.16, 0.08, st, (0, 0, 1), 0.07))
    for k in range(7):                                                                       # coroa: cristais brutos em roda, um alto no meio da frente
        a = FR + math.tau * k / 7
        ln = 0.74 if k == 0 else rnd.uniform(0.36, 0.56)
        b0 = hc + V((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.28))
        P.add("crown", _crystal("crown_cry%d" % k, b0, b0 + V((math.cos(a) * 0.16, math.sin(a) * 0.16, ln)), 0.1 if k else 0.12, cry))
    P.add("crown", _crystal("crown_mid", hc + V((0, 0.04, 0.3)), hc + V((0.03, 0.06, 0.9)), 0.13, cry))
    for i in range(-2, 3):
        ln = 0.98 - 0.14 * abs(i)
        top = hc + V((i * 0.14, -0.36, -0.26))
        P.add("beard", _slab("beard%d" % i, top, top + V((i * 0.07, -0.14, -ln)), 0.17, 0.1, stl if i % 2 else st, (1, 0, 0), 0.1),
              _bx("beard_ring%d" % i, (0.16, 0.13, 0.07), top + V((i * 0.045, -0.09, -ln * 0.62)), M["gold"]))
    # ---------------- braços: punhos nos braços do trono ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        sh, el, wr = V((sx * 0.92, 0, 2.08)), V((sx * 1.2, 0.0, 1.5)), V((sx * 1.22, -0.5, 1.42))
        P.add("arm_" + sfx, _limb3("upper", [sh, sh.lerp(el, 0.5) + V((sx * 0.04, 0, 0)), el], [0.3, 0.28, 0.26], st, 5), _flat(mk.blob("elbow", 1.0, el, std, (0.3, 0.3, 0.3), 1)))
        P.add("fore_" + sfx, _limb3("fore", [el, el.lerp(wr, 0.5), wr], [0.26, 0.27, 0.28], stl, 5), _bx("fist", (0.52, 0.52, 0.46), wr + V((0, -0.2, -0.02)), st, None, 0.08),
              _bx("bracer", (0.6, 0.26, 0.6), el.lerp(wr, 0.62), M["gold"], (-10, 0, 0), 0.04), _bx("knuckle", (0.54, 0.1, 0.16), wr + V((0, -0.47, 0.08)), std))
    # ---------------- os dois pilares-alavanca ----------------
    for sx, bone in ((1, "lever_r"), (-1, "lever_l")):
        x, y = sx * 1.95, -1.25
        P.add("root", _floor(_dome("socket%d" % sx, (x, y, 0), (0.56, 0.56, 0.5), std, 1)), _bx("slot%d" % sx, (0.2, 0.7, 0.06), (x, y, 0.47), M["soot"]))
        P.add(bone, _flat(ck.tube("pillar", (x, y, 0.3), (x, y, 2.05), 0.2, 0.17, stl, 6)), _hoop("lcollar0", (x, y, 0.74), 0.22, 0.05, M["brass"], 8, 4), _hoop("lcollar1", (x, y, 1.78), 0.2, 0.05, M["brass"], 8, 4),
              _bx("grip", (0.62, 0.14, 0.14), (x, y, 2.0), M["brass"]), _bx("lcap", (0.36, 0.36, 0.14), (x, y, 2.12), st, None, 0.03), _crystal("knob", (x, y, 2.16), (x, y, 2.6), 0.12, cry),
              _bx("lrune", (0.1, 0.04, 0.5), (x, y - 0.19, 1.28), cry))
    # ---------------- entulho ----------------
    for k in range(9):
        a = FR + (k - 4) * 0.36 + rnd.uniform(-0.08, 0.08)
        rr = rnd.uniform(2.5, 3.0)
        q = rnd.uniform(0.12, 0.22)
        P.add("rubble", _floor(_bx("rock%d" % k, (q * 2, q * 1.6, q * 1.4), (math.cos(a) * rr, math.sin(a) * rr - 0.2, q * 0.6), st if k % 2 else std, (rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90)))))
    P.finish(arm, cid)
    _king_clips(arm)
    _plant(arm, cid)
    return arm


def _king_clips(arm):
    s = math.sin
    lev = lambda seq: {"lever_r": [K(q[0], (q[1], 0, -(q[3] if len(q) > 3 else 0))) for q in seq], "lever_l": [K(q[0], (q[2], 0, (q[3] if len(q) > 3 else 0))) for q in seq]}       # (quadro, +X p/ frente°, -X p/ frente°[, para fora°])
    rub = lambda seq: [K(q[0], (0, q[2] if len(q) > 2 else 0, 0), (0, q[1], 0)) for q in seq]                                                                                   # (quadro, sobe m[, gira°])
    beard = lambda seq: [K(f, (a, 0, 0)) for f, a in seq]
    crown = _sc

    def loop(n, step, k):
        return {"body": _lp(n, step, lambda ph: ((0.8 * k * s(ph + 0.4), 1.5 * k * s(ph), 0), Z0, (1, 1 + 0.01 * s(ph * 2), 1))),
                "head": _lp(n, step, lambda ph: ((2 * s(ph * 2 + 1.0), 5 * k * s(ph), 0), Z0, ONE)),
                "crown": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.07 * k * s(ph * 2),) * 3)), "beard": _lp(n, step, lambda ph: ((-2 + 2 * k * s(ph * 2 - 0.8), 0, 0), Z0, ONE)),
                "arm_r": _lp(n, step, lambda ph: ((0, 0, 1 + k * s(ph)), Z0, ONE)), "arm_l": _lp(n, step, lambda ph: ((0, 0, -1 - k * s(ph + 1.0)), Z0, ONE)),
                "fore_r": _lp(n, step, lambda ph: ((-1 - k * (1 + s(ph * 2)), 0, 0), Z0, ONE)), "fore_l": _lp(n, step, lambda ph: ((-1 - k * (1 + s(ph * 2 + 1.4)), 0, 0), Z0, ONE)),
                "lever_r": _lp(n, step, lambda ph: ((1.2 * k * s(ph * 2), 0, 0), Z0, ONE)), "lever_l": _lp(n, step, lambda ph: ((1.2 * k * s(ph * 2 + 1.6), 0, 0), Z0, ONE)),
                "rubble": _lp(n, step, lambda ph: (Z0, (0, 0.012 * (k - 1) * (1 + s(ph * 4)), 0), ONE))}
    _sclip(arm, "idle", 72, loop(72, 4, 1.0), loop=True)
    _sclip(arm, "run", 32, loop(32, 2, 2.4), loop=True)
    G = {}
    # murro (5): o punho +X sobe do braço do trono e desce à frente
    G["strike"] = ({**_arms([(3, (96, 10, 40), (0, 2, 4)), (5, (44, 4, 0), (-4, 2, 6)), (8, (40, 4, 2), (-4, 2, 6)), (15, (0, 0, 0))]),
                    "body": [K(3, (-5, -12, 0)), K(5, (10, 14, 0)), K(8, (8, 12, 0)), K(15, Z0)], "head": [K(3, (-4, 6, 0)), K(5, (8, -8, 0)), K(12, Z0)],
                    "beard": beard([(3, 6), (5, -16), (12, -2)]), "crown": crown([(3, 1.3), (5, 0.9), (12, 1.0)]), "rubble": rub([(5, 0.0), (7, 0.12), (10, 0.0)])}, 5, 18)
    # dois punhos (5): o tronco se lança à frente e os dois punhos empurram
    G["lunge"] = ({**_arms([(3, (30, 14, 70)), (5, (74, 0, 4)), (9, (70, 0, 6)), (17, (0, 0, 0))]),
                   "body": [K(3, (-8, 0, 0)), K(5, (16, 0, 0)), K(9, (14, 0, 0)), K(17, Z0)], "head": [K(3, (6, 0, 0)), K(5, (-12, 0, 0)), K(9, (-10, 0, 0)), K(17, Z0)],
                   "beard": beard([(3, 8), (5, -24), (9, -18), (17, -2)]), "crown": crown([(3, 1.3), (5, 0.9), (12, 1.0)]), "rubble": rub([(5, 0.0), (7, 0.1), (10, 0.0)])}, 5, 20)
    # murro duplo (cast_ground, 10): os dois punhos sobem alto e descem nos braços do trono; o entulho salta e as alavancas tremem
    G["ground"] = ({**_arms([(5, (70, 16, 60)), (8, (110, 20, 70)), (10, (-3, 0, -3)), (13, (0, 0, 0)), (22, (0, 0, 0))]),
                    "body": [K(5, (-4, 0, 0), Z0, (1, 1.02, 1)), K(8, (-8, 0, 0), Z0, (1, 1.04, 1)), K(10, (5, 0, 0), Z0, (1, 0.96, 1)), K(14, (2, 0, 0)), K(22, Z0)],
                    "head": [K(8, (-14, 0, 0)), K(10, (10, 0, 0)), K(18, Z0)], "beard": beard([(8, 10), (10, -20), (14, -8), (22, -2)]),
                    "crown": crown([(5, 1.3), (8, 1.7), (10, 0.9), (13, 1.4), (22, 1.0)]), **lev([(10, 0, 0), (12, 8, -8), (14, -6, 6), (16, 4, -4), (20, 0, 0)]),
                    "rubble": rub([(10, 0.0), (13, 0.6, 14), (16, 0.5, 22), (20, 0.06, 28), (23, 0.0, 30), (24, 0.0, 0)])}, 10, 24)
    # as duas alavancas (summon, 11): aponta com os dois punhos e os dois pilares tombam para a frente de uma vez
    pull = ({**_arms([(5, (40, 30, 50)), (9, (70, 36, 20)), (11, (50, 30, 60)), (18, (48, 30, 58)), (26, (0, 0, 0))]),
             "body": [K(9, (-6, 0, 0)), K(11, (6, 0, 0)), K(18, (5, 0, 0)), K(26, Z0)], "head": [K(9, (-10, 0, 0)), K(11, (6, 0, 0)), K(18, (4, 0, 0)), K(26, Z0)],
             "beard": beard([(9, 6), (11, -12), (18, -6), (26, -2)]), "crown": crown([(5, 1.2), (9, 1.4), (11, 1.6), (18, 1.45), (26, 1.0)]),
             **lev([(5, -4, -4), (9, -10, -10), (11, 34, 34), (13, 30, 30), (15, 34, 34), (20, 32, 32), (27, 0, 0)]), "rubble": rub([(11, 0.0), (13, 0.16), (16, 0.0)])}, 11, 28)
    # ronco da pedra (7): cabeça para trás, a barba ergue, a coroa acende, o entulho flutua
    G["shout"] = ({**_arms([(4, (0, 4, 10)), (7, (10, 34, 50)), (14, (8, 32, 48)), (20, (0, 0, 0))]),
                   "body": [K(4, (5, 0, 0)), K(7, (-10, 0, 0), Z0, (1, 1.04, 1)), K(14, (-8, 0, 0), Z0, (1, 1.03, 1)), K(20, Z0)],
                   "head": [K(4, (8, 0, 0)), K(7, (-24, 0, 0)), K(9, (-22, 5, 0)), K(11, (-24, -5, 0)), K(14, (-22, 0, 0)), K(20, Z0)],
                   "beard": beard([(4, 4), (7, -30), (9, -22), (11, -30), (13, -22), (15, -28), (20, -2)]), "crown": crown([(4, 0.9), (7, 1.7), (9, 1.4), (11, 1.7), (13, 1.4), (15, 1.6), (20, 1.0)]),
                   **lev([(7, 0, 0), (9, 5, -5), (11, -5, 5), (13, 5, -5), (16, 0, 0)]), "rubble": rub([(4, 0.0), (7, 0.4, 10), (14, 0.46, 24), (19, 0.04, 30), (20, 0.0, 30), (22, 0.0, 0)])}, 7, 22)
    # varrida (8): o tronco torce de um lado ao outro com os braços estendidos (preso ao trono: não dá a volta)
    G["spin"] = ({**_arms([(4, (30, 50, 10), (20, 20, 40)), (8, (60, 30, 0), (10, 60, 10)), (12, (40, 10, 0), (30, 70, 0)), (20, (0, 0, 0))]),
                  "body": [K(4, (-2, -44, 0)), K(8, (6, 20, 0)), K(12, (6, 48, 0)), K(16, (3, 24, 0)), K(21, Z0)], "head": [K(4, (0, 16, 0)), K(8, (0, -8, 0)), K(16, Z0)],
                  "beard": beard([(4, 0), (8, -14), (16, -2)]), "crown": crown([(4, 1.2), (8, 0.9), (16, 1.0)]), "rubble": rub([(8, 0.0), (11, 0.14), (14, 0.0)])}, 8, 22)
    # guarda (6): os antebraços cruzam diante do peito, a cabeça baixa, as alavancas fecham para dentro
    G["brace"] = ({**_arms([(6, (60, -24, 84)), (12, (60, -24, 84))]), "body": [K(6, (5, 0, 0), Z0, (1, 0.97, 1)), K(12, (5, 0, 0), Z0, (1, 0.97, 1))],
                   "head": [K(6, (14, 0, 0)), K(12, (14, 0, 0))], "beard": beard([(6, 6), (12, 6)]), "crown": crown([(6, 0.6), (12, 0.6)]), **lev([(6, 0, 0, -14), (12, 0, 0, -14)])}, 6, 18)
    _families(arm, G, {"summon": pull})
    sb._still_extras(arm, (1.02, 0.96, 1.02), {**lev([(3, 6, 6), (9, 6, 6)]), "rubble": rub([(3, 0.1), (9, 0.1)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-6, 4, 0)), K(5, (2, -2, 0)), K(8, Z0)], "head": [K(2, (-12, 0, 5)), K(6, Z0)], "beard": beard([(2, 8), (5, -8), (9, -2)]),
                            "crown": crown([(2, 0.6), (6, 1.0)]), **_arms([(2, (10, 10, 16)), (7, (0, 0, 0))]), **lev([(2, -5, 5), (5, 3, -3), (8, 0, 0)]), "rubble": rub([(2, 0.08), (6, 0.0)])})
    # die: a coroa pisca e apaga, a cabeça pende, os punhos escorregam dos braços do trono, as alavancas caem para fora
    _sclip(arm, "die", 32, {
        "body": [K(4, (-6, 0, 0)), K(10, (4, 4, 0)), K(18, (12, 6, -3)), K(24, (16, 8, -4)), K(27, (15, 8, -4)), K(30, (16, 8, -4))],
        "head": [K(4, (-16, 0, 0)), K(10, (6, 0, 0)), K(18, (28, 0, 8)), K(24, (36, 0, 10)), K(27, (34, 0, 10)), K(30, (36, 0, 10))],
        "beard": beard([(4, 10), (10, -10), (18, -24), (24, -30)]), "crown": crown([(3, 1.7), (5, 0.9), (7, 1.6), (9, 0.8), (12, 1.3), (18, 0.5), (24, 0.25)]),
        **_arms([(4, (30, 24, 50)), (10, (10, 10, 10)), (18, (-6, 30, -30), (-4, 24, -24)), (24, (-8, 36, -40), (-6, 28, -32))]),
        **lev([(6, 4, -4, 0), (12, -4, 4, 10), (18, 6, -6, 46), (22, 10, -10, 74), (25, 9, -9, 70), (28, 10, -10, 74)]),
        "rubble": rub([(4, 0.14, 6), (8, 0.0, 10), (12, 0.08, 14), (16, 0.0, 16)])})


BUILDERS = {
    "mob_tdg_library_secret": library_index,
    "mob_tdg_temple_final": temple_nhaal,
    "mob_tdg_temple_secret": temple_dream_fish,
    "mob_tdg_deep_final": deep_durgrim,
    "mob_tdg_deep_secret": deep_king,
}
HUMANOIDS = set()                   # todos de peças rígidas (lp.export_glb)
