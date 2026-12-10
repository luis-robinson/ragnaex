"""Raide R1 "Coração da Fenda" (pacote M5 das masmorras do 60) — dois chefes novos no tema de Lumeria, de peças rígidas
(uma malha por osso, lumeria_bosses._Parts; todo osso com chave de rot/loc/ESCALA em todo clipe, lumeria_bosses._sclip):

  mob_mirror_bride      Noiva dos Espelhos (arena das ilhas de espelho): noiva de porcelana, de pé no chão. Vestido-sino de
                        seda marfim coberto de CACOS de espelho (pontas para baixo, barra em serra: não são as facetas
                        regulares do Eco nem os painéis da Condessa), cauda comprida de seda com cacos deitada no chão
                        (osso `tail`), véu que desce da tiara de cacos até o meio das costas, máscara RACHADA (riscos de
                        tinta, lasca que falta) com uma lágrima fria prata-rosa (`glow_tear`), auréola de 8 cacos atrás da
                        cabeça (osso `core`: gira e incha nas magias). Mão +X (`arm_r`) = espelho de mão; mão -X
                        (`arm_l`) = buquê de lírios de vidro. ~2,35 m no modelo (escala sugerida 1,4).
  mob_vessaline_risen   Vessaline Ascendida (a forma de transição no dossel do conservatório): a MESMA cabeça da Vessaline
                        (rosto liso sem olhos, lágrima DOURADA comprida, capuz rosa-pó, aro, chifres para trás com uma
                        argola, pente de ouro) num corpo que FLUTUA: os véus viraram uma flor de seda (6 pétalas grandes,
                        um osso cada `petal_0..5`: baixas na frente, altas atrás; mais 5 pétalas curtas por dentro), o
                        vestido virou uma coluna de seda torcida com as fitas-lâmina penduradas (osso `tail`, fica para
                        trás quando ela inclina) e 5 lanternas giram em volta (osso `orbit`). Sem asas: pétala e seda.
                        ~3,1 m no modelo, a ponta da coluna a 0,15 m do chão (escala sugerida 1,25).

Ossos de pé (x = X, y = para cima, z = -Y), braços e quadrantes da saia pendurados (como ECHO_BONES). Clipes = os do Eco
de Amarante: todos os nomes do kit de chefe (ck.MOB_BOSS_KEEP + jump/dash/block) + attack cast + os genéricos
`maul pounce slam roar brace`, com o impacto no quadro de EntityView.IMPACT_FRAME (tabela IMPACTS abaixo). `summon` tem
gesto próprio (a Noiva ergue o espelho e a auréola dá uma volta: os reflexos se dividem; a Vessaline abre as lanternas),
`cast_ground` desce as duas mãos ao chão (marca as ilhas) e `shout` abre os braços.
Chão: a Noiva fica no chão (o `root` só sobe; o osso `tail` desce o mesmo tanto e a cauda não sai do piso; os quadrantes
da saia nunca fecham para dentro); a Vessaline flutua (inclinação só no `body`, com o `root` erguido). No `die` a Noiva
desaba dentro do vestido (o osso `skirt` achata) e as pétalas da Vessaline murcham até o chão.

    import mob_kit; mob_kit.build_all(r"<abs>/assets/models", only=set(lumeria_raid.BUILDERS))
Prévia, conta de chão e export sem janela:
    blender -b --factory-startup --python tools/blender/lumeria_mobs_preview.py -- --module=lumeria_raid --out=<pasta ABSOLUTA>
        [--only=mob_mirror_bride] [--poses=idle:1,attack:5,cast_ground:10,die:30] [--ground] [--export=<abs assets/models>]
"""
import math
import random

import bmesh
import bpy
from mathutils import Quaternion, Vector

import chibi_kit as ck
import mob_kit as mk
import boss_gestures as bg
import lumeria_kit as lk
import lumeria_mobs as lm
import lumeria_bosses as lb

V = Vector
Z0 = (0, 0, 0)
ONE = (1, 1, 1)
r, p, limb = bg.r, bg.p, bg.limb
_flat = lb._flat

IVORY = (0.85, 0.83, 0.86)          # seda da noiva (o branco puro estoura no toon)
IVORY_D = (0.56, 0.57, 0.78)        # sombra lilás-prata da seda
DUSK = (0.33, 0.36, 0.6)            # azul de anoitecer por baixo dos cacos (o espelho claro salta)
SILVER = (0.8, 0.81, 0.9)
VEIL = (0.86, 0.76, 0.9)            # véu: lilás muito claro
COLD_TEAR = (0.94, 0.74, 0.9)       # lágrima prata-rosa (fria: nunca vermelho/laranja de aviso)
GLASS_GLOW = (0.8, 0.9, 1.0)        # miolo dos lírios / brilho do espelho de mão
MIRROR_ROSE = (0.8, 0.66, 0.84)
BRIDE_MIRROR = (0.56, 0.74, 0.9)    # cacos: mais fundos que lm.MIRROR (no toon o vestido inteiro claro estourava em branco)
BRIDE_MIRROR_L = (0.76, 0.87, 0.96)
LEAF_GLASS = (0.62, 0.8, 0.8)       # hastes de vidro dos lírios

# quadro do impacto de cada clipe (= EntityView.IMPACT_FRAME)
IMPACTS = {"attack": 5, "atk_claw": 6, "atk_throw": 7, "maul": 7, "atk_charge": 5, "pounce": 9, "atk_leap": 12, "cast": 10, "cast_ground": 10, "slam": 8,
           "cast_nature": 9, "summon": 11, "shout": 7, "roar": 7, "cast_bolt": 7, "cast_fire": 8, "cast_ice": 8, "cast_holy": 8, "cast_shadow": 8,
           "cast_target": 8, "buff_focus": 8, "cast_channel": 14, "atk_spin": 8, "atk_sweep": 8, "brace": 6, "buff_guard": 6, "block": 8}


def _axis_rot(axis, deg):
    """Euler XYZ (graus) de um giro de `deg` em volta de `axis` (eixos locais do osso)."""
    e = Quaternion(V(axis).normalized(), math.radians(deg)).to_euler("XYZ")
    return tuple(math.degrees(a) for a in e)


# ---------------------------------------------------------------------------
# clipes comuns (gestos do Eco de Amarante, com ganchos por modelo)
# ---------------------------------------------------------------------------
def _boss_clips(arm, C):
    """C: `fan(seq)` = saia/pétalas ([(quadro, abre)], > 0 abre em roda) ; `glow(seq)` = núcleo ([(quadro, escala, giro)]) ;
    `lift` = quanto o root sobe (x) ; `post(nome, chaves)` = ossos que seguem outros (cauda) ; `idle`/`run`/`die` = chaves prontas ;
    `summon_arms` = braços do gesto de invocar."""
    s, c = math.sin, math.cos
    fan, glow, k_up = C["fan"], C["glow"], C["lift"]
    both = lambda seq: {"arm_r": limb("arm_r", seq), "arm_l": limb("arm_l", seq)}
    up = lambda seq: [(k[0], Z0, p(max(k[1], 0.0) * k_up if k_up < 1 else k[1], *k[2:])) for k in seq]
    _up = lb._up

    def clip(name, end, keys, loop=False):
        lb._sclip(arm, name, end, C["post"](name, dict(keys)), loop)

    def many(names, end, keys, src):
        for nm, dst in names:
            assert IMPACTS.get(nm, dst) == dst, nm
            clip(nm, end + dst - src, keys if dst == src else lb._retime(keys, src, dst))

    clip("idle", 48, C["idle"], loop=True)
    clip("run", 16, C["run"], loop=True)
    # corte (5): arma a mão +X no alto e risca em diagonal
    slash = {"root": up([(3, 0.1, -0.06), (5, 0.12, 0.16), (8, 0.1, 0.12), (12, 0.04, 0.03)]),
             "body": _up([(3, r(-5, -22)), (5, r(9, 26)), (8, r(8, 20)), (12, r(3, 5))]),
             "head": _up([(3, r(-8, 10)), (5, r(8, -12)), (10, r(3))]),
             "arm_r": limb("arm_r", [(3, -135, 30), (5, -48, -22), (8, -40, -26), (12, -14)]),
             "arm_l": limb("arm_l", [(3, 12, 26), (5, 26, 32), (12, 5)])}
    slash.update(glow([(3, 0.9, 0), (5, 1.3, 0), (10, 1.0, 0)]))
    slash.update(fan([(3, 3), (5, 11), (9, 3)]))
    many((("attack", 5), ("atk_claw", 6), ("atk_throw", 7), ("maul", 7)), 16, slash, 5)
    # bote (5): recolhe e dispara esticada para a frente
    lunge = {"root": up([(3, 0.12, -0.16), (5, 0.24, 0.5), (8, 0.24, 0.46), (12, 0.14, 0.2), (16, 0.04, 0.05)]),
             "body": _up([(3, r(-8)), (5, r(15, 8)), (8, r(14, 8)), (12, r(6)), (16, r(1))]),
             "head": _up([(3, r(10)), (5, r(-12)), (12, r(-3))]),
             "arm_r": limb("arm_r", [(3, 30, 20), (5, -100, 0), (8, -96, 0), (12, -40), (16, -8)]),
             "arm_l": limb("arm_l", [(3, -20, 20), (5, 42, 26), (8, 38, 26), (14, 5)])}
    lunge.update(glow([(3, 0.8, 0), (5, 1.2, 0), (12, 1.0, 0)]))
    lunge.update(fan([(3, -4), (5, 17), (8, 15), (13, 4)]))
    many((("atk_charge", 5), ("pounce", 9), ("atk_leap", 12)), 20, lunge, 5)
    clip("dash", 12, {"root": up([(3, 0.2, 0.3), (9, 0.2, 0.3)]), "body": _up([(3, r(15)), (9, r(15))]), "head": _up([(3, r(-10)), (9, r(-10))]),
                      "arm_r": limb("arm_r", [(3, 40, 20), (9, 40, 20)]), "arm_l": limb("arm_l", [(3, 40, 20), (9, 40, 20)]), **fan([(3, 16), (9, 16)])})
    clip("jump", 14, {"root": up([(3, -0.02, 0), (7, 0.5 if k_up >= 1 else 1.0, 0), (11, 0.1, 0)]), "body": _up([(3, r(5)), (7, r(-6)), (11, r(3))]),
                      **both([(3, -10, 5), (7, -60, 50), (11, -15, 10)]), **fan([(3, -4), (7, 16), (11, 2)])})
    # magia no chão (10): sobe com as duas mãos no alto e desce de uma vez (marca o chão)
    cg = {"root": up([(5, 0.22, 0), (8, 0.32, 0), (10, 0.08, 0.05), (14, 0.07, 0.05), (18, 0.04, 0.02)]),
          "body": _up([(5, r(-8)), (8, r(-10)), (10, r(12)), (14, r(11)), (18, r(3))]),
          "head": _up([(8, r(-15)), (10, r(14)), (16, r(4))])}
    cg.update(both([(5, -150, 30), (8, -165, 25), (10, -52, 14), (14, -48, 14), (18, -20)]))
    cg.update(glow([(5, 1.2, 0), (8, 1.6, 0), (10, 0.8, 0), (16, 1.0, 0)]))
    cg.update(fan([(5, -4), (8, -6), (10, 22), (14, 17), (18, 5)]))
    many((("cast", 10), ("cast_ground", 10), ("slam", 8), ("cast_nature", 9)), 22, cg, 10)
    # invocar (11): a mão +X sobe sozinha bem alto, o núcleo dá uma volta inteira e incha (os reflexos se dividem)
    sm = {"root": up([(4, 0.02, 0), (8, 0.16, 0), (11, 0.26, 0), (16, 0.24, 0), (21, 0.1, 0), (26, 0.0, 0)]),
          "body": _up([(4, r(6, -8)), (8, r(-6, 10)), (11, r(-10, 16)), (16, r(-9, 14)), (22, r(-2, 3))]),
          "head": _up([(4, r(8)), (8, r(-14, -8)), (11, r(-20, -12)), (16, r(-18, -10)), (22, r(-3))]),
          "arm_r": limb("arm_r", C["summon_arms"][0]), "arm_l": limb("arm_l", C["summon_arms"][1])}
    sm.update(glow([(1, 1.0, 0), (4, 0.85, -20), (8, 1.2, 90), (11, 1.75, 250), (16, 1.6, 330), (21, 1.15, 360), (26, 1.0, 360)]))
    sm.update(fan([(4, -3), (8, 8), (11, 20), (16, 18), (22, 4)]))
    clip("summon", 26, sm)
    # grito (7): o núcleo incha, os braços abrem de par em par, a cabeça sobe e treme
    sh = {"root": up([(4, 0.02, 0), (7, 0.26, 0), (13, 0.26, 0), (18, 0.08, 0)]),
          "body": _up([(4, r(8)), (7, r(-10)), (10, r(-9, 0, 3)), (13, r(-10, 0, -3)), (18, r(-3))]),
          "head": [(4, r(10), p(-0.02)), (7, r(-16, 12), p(0.04)), (10, r(-14, -12, 4), p(0.05)), (13, r(-16, 12, -4), p(0.04)), (18, r(-4), p(0.01))]}
    sh.update(glow([(4, 0.8, 0), (7, 1.45, 0), (10, 1.6, 0), (13, 1.45, 0), (18, 1.15, 0)]))
    sh.update(both([(4, -30, -10), (7, -50, 110), (10, -54, 118), (13, -48, 110), (17, -20, 30)]))
    sh.update(fan([(4, -5), (7, 18), (10, 23), (13, 18), (18, 4)]))
    many((("shout", 7), ("roar", 7), ("cast_bolt", 7), ("cast_fire", 8), ("cast_ice", 8), ("cast_holy", 8), ("cast_shadow", 8), ("cast_target", 8),
          ("buff_focus", 8), ("cast_channel", 14)), 22, sh, 7)
    # giro (8): roda inteira, a saia/flor abre em roda
    spin = {"root": [(1, Z0, Z0), (4, r(0, -40), p(0.1 * k_up)), (8, r(0, 150), p(0.18 * k_up)), (12, r(0, 330), p(0.16 * k_up)), (15, r(0, 372), p(0.08 * k_up)),
                     (19, r(0, 360), p(0.02 * k_up)), (24, r(0, 360), Z0)],
            "body": _up([(4, r(4)), (8, r(6)), (12, r(5)), (19, r(1))]),
            "head": [(8, r(-6), p(0.03)), (14, r(-4), p(0.03)), (20, Z0, Z0)],
            "arm_r": limb("arm_r", [(4, -20, 30), (8, -72, 84), (12, -70, 86), (15, -60, 60), (20, -12, 8)]),
            "arm_l": limb("arm_l", [(4, -20, 30), (8, -60, 80), (12, -58, 82), (15, -40, 50), (20, -8, 6)])}
    spin.update(glow([(4, 0.9, 0), (8, 1.3, 0), (15, 1.1, 0), (22, 1.0, 0)]))
    spin.update(fan([(4, -3), (8, 30), (12, 30), (16, 16), (21, 2)]))
    clip("atk_spin", 24, spin)
    clip("atk_sweep", 24, spin)
    # guarda (6): os braços cruzam à frente, a saia/flor fecha, o núcleo recolhe
    br = {"root": up([(6, 0.02, -0.04), (12, 0.02, -0.04)]), "body": _up([(6, r(7)), (12, r(6))]), "head": _up([(6, r(10)), (12, r(10))])}
    br.update(glow([(6, 0.7, 0), (12, 0.72, 0), (16, 1.0, 0)]))
    br.update(both([(6, -78, -34), (12, -76, -34), (15, -30, -10)]))
    br.update(fan([(6, -7), (12, -7)]))
    many((("brace", 6), ("buff_guard", 6), ("block", 8)), 18, br, 6)
    # tranco
    hit = {"root": up([(2, 0.03, -0.1), (5, 0.03, -0.04)]), "body": _up([(2, r(-9, 0, 5)), (5, r(4, 0, -3))]),
           "head": [(2, r(-16, 0, 10), p(0.02)), (5, r(6, 0, -4), Z0)]}
    hit.update(glow([(2, 0.6, 0), (6, 1.0, 0)]))
    hit.update(both([(2, -28, 22), (5, 6)]))
    hit.update(fan([(2, 9), (6, -2)]))
    clip("hit", 10, hit)
    clip("die", 32, C["die"])


# ---------------------------------------------------------------------------
# Noiva dos Espelhos
# ---------------------------------------------------------------------------
BRIDE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "skirt": ((0, 0, 0), (0, 0, 0.25), "root"),                # saia de cima (parada; achata no die)
    "tail": ((0, 0.5, 0), (0, 0.5, 0.2), "root"),              # cauda no chão (desce o que o root sobe)
    "body": ((0, 0, 1.05), (0, 0, 1.35), "root"),              # corpete, ombros, véu das costas: inclina na cintura
    "head": ((0, 0, 1.62), (0, 0, 1.9), "body"),
    "core": ((0, 0.3, 1.92), (0, 0.3, 2.12), "body"),          # auréola de cacos atrás da cabeça (gira no eixo da frente, incha)
    "arm_r": ((0.3, 0, 1.47), (0.3, 0, 1.12), "body"),         # +X: espelho de mão
    "arm_l": ((-0.3, 0, 1.47), (-0.3, 0, 1.12), "body"),       # -X: buquê de lírios de vidro
    "leg_fr": ((0.3, -0.3, 0.72), (0.3, -0.3, 0.42), "skirt"),  # quadrantes da barra (abrem em roda)
    "leg_fl": ((-0.3, -0.3, 0.72), (-0.3, -0.3, 0.42), "skirt"),
    "leg_br": ((0.3, 0.3, 0.72), (0.3, 0.3, 0.42), "skirt"),
    "leg_bl": ((-0.3, 0.3, 0.72), (-0.3, 0.3, 0.42), "skirt"),
}
BRIDE_LEGS = ("leg_fr", "leg_fl", "leg_br", "leg_bl")
BRIDE_TIERS = ((1.06, 0.2), (0.8, 0.42), (0.5, 0.62), (0.04, 0.82))       # (z, raio) da cintura à barra


def _lily(name, base, dirn, s, M):
    """Lírio de vidro: haste fina, cálice em cone, 5 pétalas de espelho abrindo na ponta e o miolo aceso."""
    base, d = V(base), V(dirn).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    top = base + d * s * 2.2
    out = [ck.tube(name + "_stem", base, top, s * 0.07, s * 0.06, M["stem"], 5), ck.tube(name + "_cup", top, top + d * s * 0.8, s * 0.1, s * 0.42, M["mir2"], 6),
           ck.ball(name + "_core", s * 0.2, top + d * s * 0.85, M["glass_glow"])]
    for i in range(5):
        a = math.tau * i / 5
        o = u * math.cos(a) + w * math.sin(a)
        tg = -u * math.sin(a) + w * math.cos(a)
        out.append(_flat(ck.blade("%s_p%d" % (name, i), top + d * s * 0.7 + o * s * 0.34, top + d * s * 1.3 + o * s * 1.05, s * 0.6, s * 0.08, M["mir"] if i % 2 else M["mir3"], tg, 0.4)))
    return out


def mirror_bride(cid="mob_mirror_bride"):
    arm = mk.lp.make_armature("rig_" + cid, BRIDE_BONES)
    m = lambda n, col, rough=0.7, em=0.0: ck.mat("m_%s_%s" % (cid, n), col, rough, em)
    M = {"body": m("porc", lm.PORC, 0.4), "porc": m("mask", lm.MASK, 0.3), "gold": m("gold", lm.OLD_GOLD, 0.4), "gold2": m("gold2", lm.BRIGHT_GOLD, 0.35),
         "ink": m("ink", lm.INK, 0.6), "glow": m("glow_tear", COLD_TEAR, 0.3, 2.2), "mir": m("mirror", BRIDE_MIRROR, 0.15), "mir2": m("mirror2", BRIDE_MIRROR_L, 0.15),
         "mir3": m("mirror3", MIRROR_ROSE, 0.15), "ivory": m("silk", IVORY, 0.8), "ivory_d": m("silk_d", IVORY_D, 0.8), "silver": m("silver", SILVER, 0.35),
         "veil": m("veil", VEIL, 0.8), "dusk": m("dusk", DUSK, 0.8), "glass_glow": m("glow_glass", GLASS_GLOW, 0.3, 1.6), "stem": m("stem", LEAF_GLASS, 0.2)}
    M["glass"] = M["mir2"]
    mir, mir2, mir3, ivory, ivory_d, silver, veil, gold, gold2, ink = (M[k] for k in ("mir", "mir2", "mir3", "ivory", "ivory_d", "silver", "veil", "gold", "gold2", "ink"))
    P = lb._Parts()
    rnd = random.Random(60)

    # ---------------- vestido-sino: seda marfim com cacos de espelho ----------------
    T = BRIDE_TIERS
    for k in range(2):                                     # duas camadas de cima paradas (osso skirt)
        (za, ra), (zb, rb) = T[k], T[k + 1]
        P.add("skirt", ck.tube("silk%d" % k, (0, 0, za), (0, 0, zb), ra, rb, ivory if k == 0 else ivory_d, 16))
        n = 7 if k == 0 else 10
        for i in range(n):
            a = math.tau * (i + 0.5 * k + rnd.uniform(-0.12, 0.12)) / n
            o, tg = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
            t0, t1 = rnd.uniform(0.02, 0.2), rnd.uniform(0.86, 1.12)
            f = lambda t, off: o * (ra + (rb - ra) * t + off) + V((0, 0, za + (zb - za) * t))
            P.add("skirt", _flat(ck.blade("shard%d_%d" % (k, i), f(t0, 0.02), f(t1, 0.035), math.tau * (ra + rb) * 0.5 / n * rnd.uniform(0.62, 0.9), 0.022,
                                          (mir, mir2, mir3)[(i + k) % 3], tg, rnd.uniform(0.25, 0.45))))
    P.add("skirt", lb._hoop("ridge0", (0, 0, T[1][0]), T[1][1] + 0.012, 0.022, silver, 20), ck.tube("under", (0, 0, T[2][0] + 0.02), (0, 0, 0.12), T[2][1] - 0.04, T[3][1] - 0.1, ink, 14))
    (za, ra), (zb, rb) = T[2], T[3]
    n = 16
    for i in range(n):                                     # barra: painéis de seda + cacos compridos em serra, por quadrante
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        am = (a0 + a1) * 0.5
        bone = "leg_%s%s" % ("b" if math.sin(am) > 0 else "f", "r" if math.cos(am) > 0 else "l")
        o, tg = V((math.cos(am), math.sin(am), 0)), V((-math.sin(am), math.cos(am), 0))
        P.add(bone, lb._facet("panel%d" % i, a0, a1, ra, za + 0.03, rb, zb, M["dusk"] if i % 2 else ivory_d, 0.02, 0.0))
        L = rnd.uniform(0.0, 0.2)
        P.add(bone, _flat(ck.blade("hem%d" % i, o * (ra + 0.03) + V((0, 0, za + 0.06)), o * (rb + 0.05) + V((0, 0, zb + L)), rb * math.tau / n * rnd.uniform(0.6, 0.85), 0.026,
                                   (mir2, mir, mir3, mir)[i % 4], tg, rnd.uniform(0.28, 0.42))))
    P.add("leg_fr", [])
    # ---------------- cauda: seda no chão com cacos deitados; a descida da cintura fica na saia ----------------
    P.add("tail", _flat(lm._floor_plate("train", [(-0.6, 0.55), (-0.98, 1.5), (-0.74, 2.45), (0, 2.95), (0.74, 2.45), (0.98, 1.5), (0.6, 0.55)], 0.012, 0.022, ivory)),
          _flat(lm._floor_plate("train_in", [(-0.4, 0.62), (-0.68, 1.5), (-0.5, 2.25), (0, 2.6), (0.5, 2.25), (0.68, 1.5), (0.4, 0.62)], 0.03, 0.014, ivory_d)))
    for i in range(15):
        t = rnd.uniform(0.08, 1.0)
        y = 0.7 + t * 2.1
        half = (0.5 + 0.4 * math.sin(min(1.0, t * 1.6) * math.pi * 0.62)) * (1.0 - 0.75 * max(0.0, t - 0.75) / 0.25)
        x = rnd.uniform(-1, 1) * half
        rr, a = rnd.uniform(0.1, 0.2), rnd.uniform(0, math.tau)
        k = rnd.choice((3, 4, 4, 5))
        pts = [(x + math.cos(a + math.tau * j / k) * rr * (1.0 if j % 2 else 0.62), y + math.sin(a + math.tau * j / k) * rr) for j in range(k)]
        P.add("tail", _flat(lm._floor_plate("train_shard%d" % i, pts, 0.044 + 0.004 * (i % 3), 0.014, (mir2, mir, mir3)[i % 3])))
    rim = [(-0.6, 0.55), (-0.98, 1.5), (-0.74, 2.45), (0, 2.95), (0.74, 2.45), (0.98, 1.5), (0.6, 0.55)]
    for i in range(len(rim) - 1):                          # beira da cauda em serra: cacos deitados apontando para fora
        for t in (0.25, 0.75):
            q = V(rim[i] + (0,)).lerp(V(rim[i + 1] + (0,)), t)
            e = (V(rim[i + 1] + (0,)) - V(rim[i] + (0,))).normalized()
            o = V((e.y, -e.x, 0))
            if o.dot(q - V((0, 1.6, 0))) < 0:
                o = -o
            L = rnd.uniform(0.16, 0.3)
            w = rnd.uniform(0.1, 0.17)
            P.add("tail", _flat(lm._floor_plate("train_rim%d_%d" % (i, int(t * 4)), [(q.x - e.x * w - o.x * 0.05, q.y - e.y * w - o.y * 0.05), (q.x + e.x * w - o.x * 0.05, q.y + e.y * w - o.y * 0.05),
                                                                                    (q.x + o.x * L, q.y + o.y * L)], 0.02, 0.016, mir if (i + int(t * 4)) % 2 else mir2)))
    P.add("skirt", lm._band("drape", [V((0, 0.2, 1.0)), V((0, 0.5, 0.72)), V((0, 0.82, 0.36)), V((0, 1.02, 0.06))], [0.34, 0.7, 1.0, 1.2], 0.02, ivory))
    P.add("skirt", lm._bow("back_bow", V((0, 0.24, 1.04)), (0, 1, 0), 0.4, ivory_d, silver, ivory))

    # ---------------- corpete, colo de porcelana, ombros ----------------
    P.add("body", lm._ring("bodice", 1.04, 1.44, 0.19, 0.27, ivory, 0.8, 12), lb._hoop("waist", (0, 0, 1.06), 0.205, 0.028, silver, 16, 5, 0.8),
          lm._ring("bust", 1.4, 1.5, 0.27, 0.2, M["body"], 0.8, 12), ck.tube("neck", (0, 0, 1.48), (0, 0, 1.64), 0.075, 0.065, M["body"], 8),
          lb._hoop("choker", (0, 0, 1.58), 0.072, 0.018, silver, 12), ck.ball("choker_gem", 0.032, (0, -0.07, 1.57), M["glow"], (0.8, 0.6, 1.5)))
    P.add("body", _flat(ck.blade("heart", (0, -0.235, 1.46), (0, -0.17, 1.1), 0.26, 0.03, mir2, (1, 0, 0), 0.3)),
          _flat(ck.blade("heart_rim", (0, -0.222, 1.49), (0, -0.155, 1.06), 0.32, 0.03, silver, (1, 0, 0), 0.3)))
    for sx in (-1, 1):
        P.add("body", ck.ball("puff%d" % sx, 0.13, (sx * 0.32, 0.0, 1.45), ivory, (1.1, 1.0, 0.9)),
              _flat(ck.blade("pauldron%d" % sx, (sx * 0.26, 0.0, 1.56), (sx * 0.56, 0.04, 1.66), 0.2, 0.03, mir, (0, 1, 0), 0.4)))
    # véu das costas: da tiara até o meio das costas, largo; dois véus de lado
    P.add("body", lm._veil("veil_back", V((0, 0.36, 2.0)), V((0, 0.74, 0.8)), 0.44, 0.84, veil, (0, 0.07, 0), 6, 0.7),
          lm._veil("veil_trim", V((0, 0.635, 1.1)), V((0, 0.752, 0.78)), 0.8, 0.86, silver, (0, 0.012, 0), 2, 0.7, 0.01))
    for i in range(5):                                     # cacos pendurados na barra do véu
        x = (i - 2) * 0.15
        P.add("body", _flat(ck.blade("veil_shard%d" % i, (x, 0.75, 0.82), (x * 1.15, 0.8, 0.5 + 0.06 * abs(i - 2)), 0.12, 0.02, mir2 if i % 2 == 0 else mir3, (1, 0, 0), 0.3)))

    # ---------------- cabeça: porcelana, máscara rachada, touca de véu, tiara de cacos ----------------
    c, hr = V((0, 0, 1.88)), 0.3
    P.add("head", ck.ball("skull", hr, c, M["body"]))
    mc, ms = c + V((0, -hr * 0.76, -hr * 0.1)), hr * 0.74
    P.add("head", lk.mask(ck, cid + "_mask", mc, ms, M, tears=(1,), eyes=True, tear_len=0.7))
    surf = lambda x, z: -0.34 * ms * math.sqrt(max(1.0 - (x / (0.82 * ms)) ** 2 - (z / ms) ** 2, 0.0)) - 0.012
    mp = lambda x, z: mc + V((x * ms, surf(x * ms, z * ms), z * ms))
    for k, path in enumerate((((-0.34, 0.9), (-0.2, 0.52), (-0.36, 0.2), (-0.18, -0.18), (-0.3, -0.55), (-0.16, -0.86)),          # racha principal (lado sem lágrima)
                              ((-0.36, 0.2), (-0.56, 0.06), (-0.66, -0.16)), ((-0.2, 0.52), (0.02, 0.66), (0.12, 0.9)), ((-0.18, -0.18), (0.04, -0.34)))):
        pts = [mp(*q) for q in path]
        P.add("head", _flat(lm._band("crack%d" % k, pts, [0.024 if k == 0 else 0.016] * (len(pts) - 1) + [0.006], 0.01, ink, (1, 0, 0))))
    P.add("head", ck.ball("chip", 1.0, mp(-0.52, 0.7) + V((0, 0.012, 0)), ink, (ms * 0.2, 0.012, ms * 0.17)))                       # lasca que falta
    hc = c + V((0, hr * 0.28, hr * 0.1))
    hood = ck.ball("hood", hr * 1.12, hc, veil)
    bm_ = bmesh.new()
    bm_.from_mesh(hood.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.calc_center_median().y < c.y - hr * 0.05], context="FACES")
    bm_.to_mesh(hood.data)
    bm_.free()
    P.add("head", hood, lm._ring("circlet", c.z + hr * 0.4, c.z + hr * 0.5, hr * 0.96, hr * 0.93, silver, 1.0, 14, c.y - hr * 0.02))
    for i in range(7):                                     # tiara: leque de cacos em pé sobre a testa
        a = math.radians((i - 3) * 24)
        o = V((math.sin(a), -math.cos(a) * 0.9, 0))
        hgt = (0.46, 0.34, 0.26, 0.2)[abs(i - 3)]
        base = c + V((o.x * hr * 0.86, o.y * hr * 0.86, hr * 0.62))
        P.add("head", _flat(ck.blade("tiara%d" % i, base, base + V((o.x * 0.08, o.y * 0.05, hgt)), 0.14, 0.024, mir2 if i % 2 == 0 else mir, V((-o.y, o.x, 0)), 0.3)))
    P.add("head", ck.ball("tiara_gem", 0.04, c + V((0, -hr * 0.9, hr * 0.56)), M["glow"], (1, 0.7, 1.3)))
    for sx in (-1, 1):                                     # rosas de vidro nas têmporas
        P.add("head", ck.ball("rose%d" % sx, 0.07, c + V((sx * hr * 0.98, -hr * 0.1, hr * 0.3)), mir3, (0.7, 1, 1)),
              ck.ball("rose_in%d" % sx, 0.035, c + V((sx * hr * 1.1, -hr * 0.1, hr * 0.3)), M["glass_glow"]))

    # ---------------- auréola de cacos (core) ----------------
    cc = V((0, 0.34, 1.96))
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 2
        o = V((math.cos(a), 0, math.sin(a)))
        long_ = i % 2 == 0
        P.add("core", _flat(ck.blade("halo%d" % i, cc + o * 0.42, cc + o * (0.98 if long_ else 0.76), 0.2 if long_ else 0.15, 0.024, mir2 if long_ else mir3, (-o.z, 0, o.x), 0.3)))
        a2 = a + math.tau / 16
        P.add("core", ck.ball("halo_gem%d" % i, 0.03, cc + V((math.cos(a2), 0, math.sin(a2))) * 0.47, M["glow"]))
    P.add("core", lb._sweep("halo_ring", [cc + V((math.cos(math.tau * k / 20), 0, math.sin(math.tau * k / 20))) * 0.44 for k in range(20)], [0.016] * 20, silver, 5, True))

    # ---------------- braços: luvas compridas; espelho de mão (+X) e buquê de lírios de vidro (-X) ----------------
    for bone, sx in (("arm_r", 1), ("arm_l", -1)):
        top, el, wr = V((sx * 0.33, 0.0, 1.45)), V((sx * 0.43, -0.02, 1.2)), V((sx * 0.4, -0.26, 1.1))
        fist = wr + (wr - el).normalized() * 0.06
        P.add(bone, ck.tube("upper%d" % sx, top, el, 0.062, 0.05, M["body"], 8), ck.ball("elbow%d" % sx, 0.052, el, ivory), ck.tube("glove%d" % sx, el, wr, 0.054, 0.045, ivory, 8),
              ck.tube("cuff%d" % sx, el + (wr - el) * 0.0, el + (wr - el) * 0.16, 0.064, 0.06, silver, 8), ck.ball("fist%d" % sx, 0.07, fist, ivory, (1, 1, 1.05)))
        if sx > 0:
            up_ = V((0, -0.3, 1)).normalized()
            mc_ = fist + up_ * 0.47
            P.add(bone, ck.tube("hm_grip", fist - up_ * 0.1, fist + up_ * 0.24, 0.024, 0.02, silver, 6), ck.ball("hm_pommel", 0.034, fist - up_ * 0.11, gold2),
                  lk.mirror(ck, "hm", mc_, 0.21, dict(M, gold=silver), (0, -1, -0.22), 0, False), ck.ball("hm_glint", 1.0, mc_ + V((0.05, -0.04, 0.05)), M["glass_glow"], (0.07, 0.02, 0.09)),
                  _flat(ck.blade("hm_crown", mc_ + up_ * 0.21, mc_ + up_ * 0.42, 0.14, 0.024, mir3, (1, 0, 0), 0.35)))
        else:
            for k, (dx, dy, dz, sc_) in enumerate(((0, -0.3, 1, 0.115), (0.5, -0.35, 0.9, 0.1), (-0.5, -0.4, 0.9, 0.1), (0.2, -0.85, 0.75, 0.09), (-0.25, -0.8, 0.8, 0.09))):
                P.add(bone, _lily("lily%d" % k, fist - V((dx, dy, dz)).normalized() * 0.05, (dx, dy, dz), sc_, M))
            P.add(bone, lm._bow("bq_bow", fist + V((0, -0.06, 0.02)), (0, -1, 0), 0.2, ivory_d, silver, ivory),
                  lm._veil("bq_ribbon", fist + V((0, -0.03, -0.02)), fist + V((0.02, -0.05, -0.42)), 0.09, 0.06, veil, (0, -0.03, 0), 3, 0.3))
    P.finish(arm, cid)
    _bride_clips(arm)
    return arm


def _bride_clips(arm):
    L = BRIDE_LEGS
    s, c = math.sin, math.cos

    def fan(seq):
        return {g: lb._splay(g, [(k[0], max(k[1], 0.0)) for k in seq]) for g in L}

    def glow(seq):
        return {"core": [(f, r(0, 0, sp), Z0, (sc_, sc_, sc_)) for f, sc_, sp in seq]}

    def post(name, keys):
        if "tail" not in keys and "root" in keys:              # a cauda fica no chão: desce o que o root sobe
            keys["tail"] = [(k[0], Z0, (0, -k[2][1], 0)) for k in keys["root"]]
        return keys

    idle = {"body": lb._loop(48, 4, lambda ph: (r(1.5 * s(ph + 0.5), 3 * s(ph), 1.5 * s(ph + 1.1)), Z0)),
            "head": lb._loop(48, 4, lambda ph: (r(3 * s(ph + 0.7), -6 + 7 * s(ph), 5 + 3 * c(ph)), Z0)),      # cabeça de lado: olha o espelho
            "core": [(f, r(0, 0, 6 * s((f - 1) / 47 * math.tau)), p(0.02 * s((f - 1) / 47 * math.tau * 2)), (1 + 0.06 * s((f - 1) / 47 * math.tau * 2),) * 3) for f in list(range(1, 48, 4)) + [48]],
            "arm_r": lb._loop(48, 4, lambda ph: ((-34 - 8 * s(ph + 1.0), 0, -(4 + 3 * s(ph + 0.4))), Z0)),      # espelho erguido à frente do ombro
            "arm_l": lb._loop(48, 4, lambda ph: ((-10 - 4 * s(ph + 2.2), 0, 4 + 3 * s(ph + 1.6)), Z0)),
            "tail": lb._loop(48, 4, lambda ph: (r(0, 2.5 * s(ph + 0.6)), Z0))}
    for i, g in enumerate(L):
        fs, ss = (-1 if g[4] == "f" else 1), (-1 if g.endswith("r") else 1)
        idle[g] = lb._loop(48, 4, lambda ph, i=i, fs=fs, ss=ss: ((fs * 0.7 * (2.5 + 2.5 * s(ph + i * 1.6)), 0, ss * 0.7 * (2.5 + 2.5 * s(ph + i * 1.6))), Z0))
    run = {"root": lb._loop(16, 2, lambda ph: (Z0, p(0.03 + 0.03 * s(ph)))),
           "body": lb._loop(16, 2, lambda ph: (r(9 + 1.5 * s(ph), 0, 2 * c(ph)), Z0)),
           "head": lb._loop(16, 2, lambda ph: (r(-5, 0, -2 * c(ph)), Z0)),
           "core": lb._loop(16, 2, lambda ph: (r(0, 0, 5 * s(ph)), Z0)),
           "arm_r": lb._loop(16, 2, lambda ph: ((-24 + 5 * s(ph), 0, -8), Z0)), "arm_l": lb._loop(16, 2, lambda ph: ((14 + 6 * s(ph + 1.2), 0, 10), Z0)),
           "tail": lb._loop(16, 2, lambda ph: (r(0, 4 * s(ph + 0.8)), (0, -(0.03 + 0.03 * s(ph)), 0)))}
    for g in L:
        k_ = 11 if g[4] == "b" else 3
        fs, ss = (-1 if g[4] == "f" else 1), (-1 if g.endswith("r") else 1)
        run[g] = lb._loop(16, 2, lambda ph, k_=k_, fs=fs, ss=ss: ((fs * 0.7 * (k_ + 2.5 * s(ph)), 0, ss * 0.7 * (k_ + 2.5 * s(ph))), Z0))
    # die: a auréola estilhaça, o vestido desaba em roda e ela cai de costas sobre a cauda, a máscara rachada para cima
    sq = lambda f, y: (f, Z0, Z0, (1, y, 1))
    die = {"skirt": [sq(1, 1), sq(10, 1.03), sq(16, 0.8), sq(21, 0.4), sq(24, 0.44), sq(27, 0.42)],
           "body": [(4, r(10, 0, -4), Z0), (10, r(-8, 0, 5), p(0.02)), (16, r(-30, 0, 6), p(-0.22, -0.1)), (21, r(-80, 0, 4), p(-0.72, -0.3)), (24, r(-75, 0, 4), p(-0.7, -0.3)),
                    (27, r(-78, 0, 4), p(-0.71, -0.3))],
           "head": lb._up([(4, r(12, 10)), (10, r(-14, -14, 6)), (16, r(-10, -10, 8)), (21, r(14, 18, 6)), (27, r(12, 18, 6))]),
           "core": [(1, Z0, Z0, ONE), (4, r(0, 0, 30), Z0, (1.5,) * 3), (8, r(0, 0, 80), p(0.05), (1.9,) * 3), (12, r(0, 0, 140), p(0.0), (1.2,) * 3), (16, r(0, 0, 170), p(0.0), (0.3,) * 3),
                    (18, r(0, 0, 180), p(0.0), (0.001,) * 3)],
           "arm_r": limb("arm_r", [(4, -70, 30), (10, -110, 20), (16, -90, 50), (21, -30, 80), (27, -32, 80)]),
           "arm_l": limb("arm_l", [(4, -40, 40), (10, -60, 40), (16, -60, 60), (21, -30, 76), (27, -32, 76)]),
           "tail": [(10, r(0, 3), Z0), (21, r(0, -2), Z0)]}
    die.update({g: lb._splay(g, [(4, 5), (10, 0), (16, 14), (21, 44), (24, 40), (27, 42)]) for g in L})
    _boss_clips(arm, {"fan": fan, "glow": glow, "lift": 0.45, "post": post, "idle": idle, "run": run, "die": die,
                      "summon_arms": ([(4, -30, 10), (8, -120, 26), (11, -168, 12), (16, -164, 12), (21, -70, 8), (26, -30)],
                                      [(4, -14, 12), (8, -30, 44), (11, -36, 62), (16, -34, 58), (22, -12, 10)])})


# ---------------------------------------------------------------------------
# Vessaline Ascendida
# ---------------------------------------------------------------------------
RISEN_PETALS = 6
RISEN_PIVOT_Z, RISEN_PIVOT_R = 1.62, 0.22
RISEN_ORBIT = 5                     # lanternas: o giro do idle vai de 0 a 360/5 graus e emenda sozinho


def _petal_angle(i):
    return math.tau * i / RISEN_PETALS


def _petal_rest(i):
    """Elevação de repouso (graus): baixa na frente (-Y), alta atrás."""
    return 16.0 + 26.0 * math.sin(_petal_angle(i))


RISEN_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),                    # só sobe/desce e gira (flutua)
    "body": ((0, 0, 1.72), (0, 0, 2.0), "root"),               # tronco, miolo da flor: inclina na cintura
    "head": ((0, 0, 2.16), (0, 0, 2.45), "body"),
    "core": ((0, -0.2, 1.93), (0, -0.2, 2.1), "body"),         # lágrima-coração dourada no peito (escala = pulso)
    "arm_r": ((0.27, 0, 2.03), (0.27, 0, 1.7), "body"),
    "arm_l": ((-0.27, 0, 2.03), (-0.27, 0, 1.7), "body"),
    "tail": ((0, 0, 1.62), (0, 0, 1.82), "body"),              # coluna de seda (desfaz parte da inclinação do tronco: fica para trás)
    "orbit": ((0, 0, 2.0), (0, 0, 2.2), "root"),               # lanternas em volta
}
for _i in range(RISEN_PETALS):
    _a = _petal_angle(_i)
    RISEN_BONES["petal_%d" % _i] = ((math.cos(_a) * RISEN_PIVOT_R, math.sin(_a) * RISEN_PIVOT_R, RISEN_PIVOT_Z),
                                    (math.cos(_a) * RISEN_PIVOT_R, math.sin(_a) * RISEN_PIVOT_R, RISEN_PIVOT_Z + 0.2), "body")


def _petal(name, base, d, length, e0, curl, width, mats, n=6, rib=True):
    """Pétala de seda: folha larga que sai de `base` na direção `d` (horizontal), elevação e0 na raiz e e0 + curl na ponta.
    mats = (pano, miolo escuro da raiz, nervura)."""
    base, d = V(base), V(d).normalized()
    tg = V((-d.y, d.x, 0))
    pts, nrm = [base], []
    for i in range(n):
        e = math.radians(e0 + curl * (i + 0.5) / n)
        pts.append(pts[-1] + (d * math.cos(e) + V((0, 0, math.sin(e)))) * (length / n))
    for i in range(n + 1):
        e = math.radians(e0 + curl * i / n)
        nrm.append(-d * math.sin(e) + V((0, 0, math.cos(e))))
    prof = [0.2, 0.62, 0.9, 1.0, 0.86, 0.56, 0.06]
    widths = [width * prof[min(len(prof) - 1, int(round(i * (len(prof) - 1) / n)))] for i in range(n + 1)]
    out = [lm._band(name, pts, widths, 0.024, mats[0], tg)]
    k = max(2, n // 2)
    out.append(lm._band(name + "_base", [pts[i] + nrm[i] * 0.016 for i in range(k + 1)], [widths[i] * 0.62 for i in range(k)] + [0.02], 0.012, mats[1], tg))
    if rib:
        out.append(lm._band(name + "_rib", [pts[i] + nrm[i] * 0.024 for i in range(n + 1)], [0.05] * n + [0.02], 0.012, mats[2], tg))
        out.append(ck.ball(name + "_tip", 0.05, pts[-1] + nrm[-1] * 0.01, mats[2], (1, 1, 1.4)))
    return out


def vessaline_risen(cid="mob_vessaline_risen"):
    arm = mk.lp.make_armature("rig_" + cid, RISEN_BONES)
    m = lambda n, col, rough=0.7, em=0.0: ck.mat("m_%s_%s" % (cid, n), col, rough, em)
    pal = lm.KINDS["vessaline"]["pal"]
    M = {"body": m("porc", lm.PORC, 0.4), "porc": m("mask", lm.MASK, 0.3), "gold": m("gold", lm.OLD_GOLD, 0.4), "gold2": m("gold2", lm.BRIGHT_GOLD, 0.35),
         "ink": m("ink", lm.INK, 0.6), "glow": m("glow_tear", lm.GOLD_TEAR, 0.3, 2.2), "rose": m("veil", pal[0], 0.8), "deep": m("veil2", pal[1], 0.8),
         "pale": m("veil3", pal[2], 0.8), "steel": m("blade", lm.STEEL, 0.3)}
    rose, deep, pale, gold, gold2, glow, steel = M["rose"], M["deep"], M["pale"], M["gold"], M["gold2"], M["glow"], M["steel"]
    P = lb._Parts()

    # ---------------- cabeça: a da Vessaline (rosto liso, lágrima dourada comprida, capuz, aro, chifres, pente) ----------------
    c, hr = V((0, 0, 2.5)), 0.38
    P.add("head", ck.ball("skull", hr, c, M["body"]))
    mk_ = lk.mask(ck, cid + "_mask", c + V((0, -hr * 0.76, -hr * 0.1)), hr * 0.74, M, tears=(1,), eyes=False, tear_len=0.85, wide=0.96, tall=1.08)
    for o in [o for o in mk_ if "_lid" in o.name]:
        mk_.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
    P.add("head", mk_)
    hc = c + V((0, hr * 0.28, hr * 0.1))
    hood = ck.ball("hood", hr * 1.12, hc, rose)
    bm_ = bmesh.new()
    bm_.from_mesh(hood.data)
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.calc_center_median().y < c.y - hr * 0.05], context="FACES")
    bm_.to_mesh(hood.data)
    bm_.free()
    P.add("head", hood, lm._ring("circlet", c.z + hr * 0.4, c.z + hr * 0.5, hr * 0.96, hr * 0.93, gold, 1.0, 14, c.y - hr * 0.02))
    hl, hrr = lm.KINDS["vessaline"]["horn"]
    P.add("head", lm._horns(cid, c, hr, M, hl, hrr, 1))
    for i in range(7):                                     # pente de ouro: o da Vessaline, aberto em leque maior
        a = (i - 3) * 0.27
        q = hc + V((math.sin(a) * hr * 0.55, hr * 0.6, hr * 0.8))
        P.add("head", ck.blade("comb%d" % i, q, q + V((math.sin(a) * hr * 1.0, hr * 0.8, hr * (0.62 - 0.1 * abs(i - 3)))), hr * 0.3, 0.018, gold2, (math.cos(a), 0, -math.sin(a) * 0.3), 0.55))
    P.add("head", lm._veil("veilmid", c + V((0, hr * 1.3, -hr * 0.36)), V((0, 0.62, 1.86)), hr * 1.5, hr * 1.2, pale, (0, 0.09, 0), 5, 0.4))
    for sx in (-1, 1):
        P.add("head", lm._veil("veil%d" % sx, c + V((sx * hr * 0.55, hr * 1.2, -hr * 0.42)), V((sx * 0.5, 0.56, 1.95)), hr * 0.7, hr * 0.5, rose, (sx * 0.05, 0.08, 0)))

    # ---------------- tronco de porcelana: faixa do peito, gola, leques da gola, cinto com a lágrima ----------------
    P.add("body", lm._ring("torso", 1.68, 1.92, 0.125, 0.19, M["body"], 0.8, 12), lm._ring("wrap", 1.88, 2.1, 0.2, 0.19, rose, 0.8, 12),
          ck.ball("shoulders", 1.0, (0, 0, 2.08), M["body"], (0.29, 0.14, 0.09)), ck.tube("neck", (0, 0, 2.08), (0, 0, 2.22), 0.07, 0.06, M["body"], 8),
          lm._ring("collar", 2.1, 2.16, 0.13, 0.1, gold, 0.9), lm._ring("belt", 1.66, 1.71, 0.185, 0.165, gold, 0.85, 12),
          ck.ball("beltgem", 0.036, (0, -0.15, 1.66), glow, (0.8, 0.6, 1.5)))
    for sx in (-1, 1):
        P.add("body", ck.blade("collarfan%d" % sx, (sx * 0.1, 0.07, 2.1), (sx * 0.4, 0.22, 2.36), 0.24, 0.018, gold, (0, 1, 0.2), 0.5))
    P.add("body", lm._skirt("peplum", 1.69, 1.5, 0.19, 0.36, gold, 14, 0.09, 0.0, 0.9, 2))
    # miolo da flor: 5 pétalas curtas (nenhuma na frente), mais em pé
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        if abs(math.sin(a) + 1.0) < 0.01:
            continue
        d = V((math.cos(a), math.sin(a), 0))
        P.add("body", _petal("inner%d" % i, d * 0.18 + V((0, 0, RISEN_PIVOT_Z + 0.02)), d, 0.82, 30 + 22 * max(0.0, math.sin(a)), 26, 0.5, (pale, rose, gold), 4, False))
    # lágrima-coração no peito (core)
    cc = V((0, -0.2, 1.97))
    P.add("core", ck.ball("heart", 0.062, cc + V((0, -0.01, -0.01)), glow, (0.95, 0.6, 1.35)), ck.ball("heart_top", 0.034, cc + V((0, -0.005, 0.08)), glow, (0.8, 0.6, 1.6)),
          ck.ball("heart_rim", 0.062, cc + V((0, 0.02, -0.01)), gold2, (1.3, 0.5, 1.6)))

    # ---------------- as seis pétalas grandes (um osso cada) ----------------
    for i in range(RISEN_PETALS):
        a = _petal_angle(i)
        d = V((math.cos(a), math.sin(a), 0))
        back = math.sin(a)
        length = 1.42 + 0.2 * back if back > -0.5 else 1.12
        P.add("petal_%d" % i, _petal("petal%d" % i, d * RISEN_PIVOT_R + V((0, 0, RISEN_PIVOT_Z)), d, length, _petal_rest(i), 22, 1.04 + 0.1 * back, (rose if i % 2 == 0 else pale, deep, gold2)))

    # ---------------- coluna de seda torcida + fitas-lâmina penduradas (tail) ----------------
    P.add("tail", lb._sweep("column", lb._cr([(0, 0, 1.64), (0.05, 0.03, 1.25), (-0.05, 0.07, 0.86), (0.04, 0.1, 0.48), (0, 0.12, 0.16)], 3), (0.24, 0.012), rose, 8))
    for k in range(3):                                     # faixas claras em espiral
        pts = []
        for j in range(9):
            t = j / 8
            z = 1.56 - 1.3 * t
            rr = 0.25 * (1 - t) + 0.035
            a = math.tau * (k / 3 + t * 0.9)
            pts.append(V((math.cos(a) * rr, math.sin(a) * rr + 0.1 * t, z)))
        P.add("tail", lb._sweep("twist%d" % k, pts, (0.04, 0.012), pale if k != 1 else deep, 5))
    for i in range(7):
        a = math.pi / 2 + (i - 3) * 0.62
        o = V((math.cos(a), math.sin(a), 0))
        zl = 0.34 + 0.11 * abs(i - 3) + (0.08 if i % 2 else 0.0)
        p0, p1 = o * 0.21 + V((0, 0, 1.58)), o * (0.3 + 0.03 * abs(i - 3)) + V((0, 0.08, zl + 0.3))
        P.add("tail", lm._band("ribbon%d" % i, [p0, p0.lerp(p1, 0.35) + o * 0.1, p0.lerp(p1, 0.7) + o * 0.08, p1], [0.11, 0.12, 0.1, 0.08], 0.014, steel if i % 2 == 0 else rose,
                               V((-o.y, o.x, 0))))
        P.add("tail", ck.blade("ribbon_blade%d" % i, p1 + V((0, 0, 0.03)), p1 + V((0, 0, -0.3)), 0.15, 0.016, gold2, V((-o.y, o.x, 0)), 0.35))

    # ---------------- braços compridos abertos, mangas de véu, garras de ouro ----------------
    for bone, sx in (("arm_r", 1), ("arm_l", -1)):
        top, el, wr = V((sx * 0.29, 0.0, 2.04)), V((sx * 0.6, 0.02, 1.92)), V((sx * 0.92, -0.26, 1.88))
        dr = (wr - el).normalized()
        tip = wr + dr * 0.12
        P.add(bone, ck.tube("upper%d" % sx, top, el, 0.062, 0.052, M["body"], 8), ck.ball("elbow%d" % sx, 0.055, el, M["body"]), ck.tube("fore%d" % sx, el, wr, 0.052, 0.044, M["body"], 8),
              ck.tube("bracelet%d" % sx, wr - dr * 0.12, wr - dr * 0.01, 0.062, 0.07, gold, 8), ck.ball("hand%d" % sx, 0.068, wr + dr * 0.05, M["body"], (1, 1, 1)),
              lm._veil("sleeve%d" % sx, wr + V((0, 0.02, 0.03)), wr + V((sx * 0.18, 0.4, -0.2)), 0.16, 0.34, pale, (0, 0.02, 0.05), 3, 0.2))
        for k in (-1, 0, 1):
            P.add(bone, mk.cone("claw%d_%d" % (sx, k), tip + V((0, 0, k * 0.026)), tip + dr * 0.24 + V((0, -0.03, k * 0.07 - 0.06)), 0.026, gold2, 5))

    # ---------------- lanternas em volta (orbit) ----------------
    for i in range(RISEN_ORBIT):
        a = math.tau * (i + 0.25) / RISEN_ORBIT
        q = V((math.cos(a) * 1.72, math.sin(a) * 1.72, 2.36))
        P.add("orbit", lk.lantern(ck, "lantern%d" % i, q, 0.13, M), lm._veil("lantern_tail%d" % i, q + V((0, 0, -0.13)), q + V((0, 0, -0.5)), 0.07, 0.05, rose, (0.02, 0.02, 0), 3, 0.2))
    P.finish(arm, cid)
    _risen_clips(arm)
    return arm


def _risen_clips(arm):
    s, c = math.sin, math.cos
    PET = ["petal_%d" % i for i in range(RISEN_PETALS)]
    ax = lambda i: (s(_petal_angle(i)), 0, c(_petal_angle(i)))          # eixo local do "levantar" de cada pétala

    def pet(i, deg, scale=ONE):
        return (_axis_rot(ax(i), deg), Z0, scale)

    def fan(seq):
        """> 0 = a flor ABRE (as pétalas descem e espalham); < 0 = fecha em botão."""
        return {b: [(k[0],) + pet(i, -1.15 * k[1]) for k in seq] for i, b in enumerate(PET)}

    def glow(seq):
        out = {"core": [(f, Z0, Z0, (sc_, sc_, sc_)) for f, sc_, sp in seq]}
        if any(abs(sc_ - 1.0) > 0.25 for f, sc_, sp in seq):         # as lanternas abrem com o núcleo (e giram no `summon`)
            out["orbit"] = [(f, r(0, sp * 0.4), p(0.1 * (sc_ - 1.0)), (1 + (sc_ - 1.0) * 0.45,) * 3) for f, sc_, sp in seq]
        return out

    def post(name, keys):
        if "tail" not in keys and "body" in keys:              # a coluna fica para trás: desfaz parte da inclinação do tronco
            keys["tail"] = [(k[0], (-0.6 * k[1][0], 0, -0.6 * k[1][2]), Z0) for k in keys["body"]]
        return keys

    step = 360.0 / RISEN_ORBIT
    idle = {"root": lb._loop(48, 4, lambda ph: (Z0, p(0.08 + 0.07 * s(ph)))),
            "body": lb._loop(48, 4, lambda ph: (r(2 * s(ph + 0.5), 3 * s(ph), 1.5 * s(ph + 1.1)), Z0)),
            "head": lb._loop(48, 4, lambda ph: (r(-3 + 3 * s(ph + 0.7), 5 * s(ph), 2 * c(ph)), Z0)),
            "core": [(f, Z0, Z0, (1 + 0.14 * s((f - 1) / 47 * math.tau * 2),) * 3) for f in list(range(1, 48, 4)) + [48]],
            "arm_r": lb._loop(48, 4, lambda ph: ((-6 - 5 * s(ph + 1.0), 0, -(-4 + 7 * s(ph + 0.4))), Z0)),
            "arm_l": lb._loop(48, 4, lambda ph: ((-6 - 5 * s(ph + 2.2), 0, -4 + 7 * s(ph + 1.6)), Z0)),
            "tail": lb._loop(48, 4, lambda ph: (r(-3 + 3 * s(ph - 0.9), 0, 3 * s(ph + 0.4)), Z0)),
            "orbit": [(f, r(0, step * (f - 1) / 47.0), p(0.05 * s((f - 1) / 47 * math.tau)), ONE) for f in list(range(1, 48, 4)) + [48]]}
    for i, b in enumerate(PET):                                # as pétalas respiram em onda em volta dela
        idle[b] = [(f,) + pet(i, 5 * s((f - 1) / 47 * math.tau - _petal_angle(i))) for f in list(range(1, 48, 4)) + [48]]
    run = {"root": lb._loop(16, 2, lambda ph: (Z0, p(0.14 + 0.04 * s(ph)))),
           "body": lb._loop(16, 2, lambda ph: (r(12 + 1.5 * s(ph), 0, 2 * c(ph)), Z0)),
           "head": lb._loop(16, 2, lambda ph: (r(-8, 0, -2 * c(ph)), Z0)),
           "arm_r": lb._loop(16, 2, lambda ph: ((26 + 6 * s(ph), 0, -6), Z0)), "arm_l": lb._loop(16, 2, lambda ph: ((26 + 6 * s(ph + 1.2), 0, 6), Z0)),
           "tail": lb._loop(16, 2, lambda ph: (r(-16 + 3 * s(ph - 1.0), 0, 3 * s(ph)), Z0)),
           "orbit": lb._loop(16, 2, lambda ph: (r(-6), p(0.03 * s(ph))))}
    for i, b in enumerate(PET):                                # as de trás deitam com o vento, as da frente fecham um pouco
        k_ = -12 if s(_petal_angle(i)) > 0.1 else 6
        run[b] = [(f,) + pet(i, k_ + 3 * s((f - 1) / 15 * math.tau + i)) for f in list(range(1, 16, 2)) + [16]]
    # die: as lanternas apagam e caem, a flor fecha num último botão e murcha; ela desce até o chão dentro das pétalas caídas
    sq = lambda f, rot, y: (f, rot, Z0, (1, y, 1))
    die = {"root": [(4, Z0, p(0.14)), (10, Z0, p(0.22)), (16, Z0, p(-0.3)), (22, Z0, p(-1.2)), (25, Z0, p(-1.16)), (28, Z0, p(-1.18))],
           "body": lb._up([(4, r(-10, 0, -4)), (10, r(6, 0, 5)), (16, r(-4, 0, 4)), (22, r(3, 0, 2)), (25, r(2, 0, 2)), (28, r(3, 0, 2))]),
           "head": lb._up([(4, r(-16, 10)), (10, r(10, -14, 6)), (16, r(24, -10, 12)), (22, r(38, -8, 16)), (28, r(36, -8, 16))]),
           "core": lb._sc([(4, 1.6), (8, 2.2), (12, 1.4), (17, 0.4), (20, 0.001)]),
           "arm_r": limb("arm_r", [(4, -60, 40), (10, -30, 10), (16, 0, -10), (22, 10, -28), (28, 8, -28)]),
           "arm_l": limb("arm_l", [(4, -60, 40), (10, -30, 10), (16, 0, -10), (22, 10, -28), (28, 8, -28)]),
           "tail": [sq(4, Z0, 1.0), sq(10, r(4), 1.04), sq(16, r(-6, 0, 6), 0.7), sq(22, r(-10, 0, 10), 0.3), sq(28, r(-9, 0, 10), 0.31)],
           "orbit": [(1, Z0, Z0, ONE), (4, r(0, 20), p(0.2), (1.25,) * 3), (10, r(0, 60), p(0.1), (1.1,) * 3), (16, r(0, 90), p(-0.3), (0.9,) * 3), (22, r(0, 104), p(-0.66), (0.72,) * 3),
                     (25, r(0, 108), p(-0.62), (0.72,) * 3), (28, r(0, 108), p(-0.64), (0.72,) * 3)]}
    for i, b in enumerate(PET):
        e0 = _petal_rest(i)
        droop = -27 - e0                                       # deitadas no chão: a ponta encosta com o pivô a ~0,45 m
        lag = i % 3
        die[b] = [(4 + lag,) + pet(i, 14), (10 + lag,) + pet(i, 30), (16 + lag,) + pet(i, droop * 0.45), (22 + min(lag, 2),) + pet(i, droop), (25 + min(lag, 2),) + pet(i, droop + 4),
                  (29,) + pet(i, droop + 2)]
    _boss_clips(arm, {"fan": fan, "glow": glow, "lift": 1.0, "post": post, "idle": idle, "run": run, "die": die,
                      "summon_arms": ([(4, -20, 10), (8, -110, 50), (11, -160, 40), (16, -156, 42), (21, -60, 20), (26, 0)],
                                      [(4, -20, 10), (8, -110, 50), (11, -160, 40), (16, -156, 42), (21, -60, 20), (26, 0)])})


BUILDERS = {
    "mob_mirror_bride": mirror_bride,
    "mob_vessaline_risen": vessaline_risen,
}
HUMANOIDS = set()                   # os dois são de peças rígidas (lp.export_glb)
