"""Estágios do elemental do Elementalista (ElementalSystem; nomes em SkillsCatalog.ELEM_STAGE_NAMES): um corpo próprio
por estágio Maior (`_2`) e Ancestral (`_3`), lido pelo jogo em `EntityView.elem_model` (sem o GLB cai no modelo base).

  mob_elemental_fire_2  Salamandra   lagarto de fogo baixo e comprido: leque de chamas na nuca, quatro patas abertas, cauda em S
  mob_elemental_fire_3  Ifrit        gênio de fogo de ombros largos: dois chifres de carvão, coroa de chamas, núcleo aceso no peito
  mob_elemental_frost_2 Golem de Gelo  tronco em blocos, punhos enormes, cristas de cristal nos ombros e nas costas, pedras soltas embaixo
  mob_elemental_frost_3 Ondina       espírito de água: cabelo em onda, saia de água com barra ondulada, mangas de nadadeira, tiara de gelo
  mob_elemental_storm_2 Silfo        duende do vento: cabeça grande, dois pares de asas, antenas de raio, cauda de brisa
  mob_elemental_storm_3 Tempestade   massa de nuvem escura com olhos acesos, coroa de raios, punhos de nuvem e raios caindo

MESMO rig e MESMOS clipes do elemental base (`bm.mob_actions(floating=True)` + `mob_kit.elemental_stage_clips`): só as malhas
e os pivôs de cabeça/braço mudam (`mob_kit.pivots`: mesma direção e tamanho do osso, então duração e impacto não mudam).
O Silfo tem 4 ossos A MAIS (`wing_up_r/l`, `wing_lo_r/l`, filhos do `body`): só as asas pesam neles e `_wing_clips` grava
o bater em TODO clipe por cima das chaves do base (corpo, cabeça e braços não mudam; duração e impacto iguais).
Peças por osso viram UMA malha (`el_<osso>`). Nada abaixo do chão fora do `die`: o que desce do corpo fica acima de ~0,5 m
(o Pisão desce o corpo 0,44 m); o que fica mais baixo vai no osso `root`, que só o `die` mexe.

    mob_kit.build_all(out, only=set(elemental_stages.BUILDERS))
    blender -b --factory-startup --python tools/blender/lumeria_mobs_preview.py -- --module=elemental_stages --out=<pasta ABSOLUTA> --ground [--export=<abs assets/models>]
"""
import math

import bmesh
import bpy
from mathutils import Euler, Vector

import chibi_kit as ck
import build_monsters as bm
import mob_kit as mk

V = Vector
HUMANOIDS = ()
GLOW_E = 2.0          # emissão das peças acesas (EntityView.mob_glow: > 1,05 brilha; 2,0 x 0,6 = 1,25 no toon)


class _Parts:
    """Peças rígidas por osso; no fim cada osso vira uma malha `el_<osso>` (o nome não pode ser o do osso)."""

    def __init__(self):
        self.by = {}

    def add(self, bone, *objs):
        for o in objs:
            if isinstance(o, (list, tuple)):
                self.add(bone, *o)
            else:
                self.by.setdefault(bone, []).append(o)

    def finish(self, arm):
        for bone, objs in self.by.items():
            for o in objs:
                b = bmesh.new()
                b.from_mesh(o.data)
                bmesh.ops.recalc_face_normals(b, faces=b.faces[:])      # o toon corta a face de trás
                b.to_mesh(o.data)
                b.free()
                sm = not o.get("flat", False)
                for pl in o.data.polygons:
                    pl.use_smooth = sm
            o = ck._join(objs, "el_" + bone) if len(objs) > 1 else objs[0]
            o.name = "el_" + bone
            mk.lp.attach(o, arm, bone)


def _block(name, size, center, mat, rot=(0, 0, 0), bevel=0.04):
    """Bloco facetado (gelo): caixa chanfrada girada em graus, sombreado plano."""
    o = ck.box(name, size, (0, 0, 0), mat, bevel)
    m = Euler([math.radians(a) for a in rot], "XYZ").to_matrix()
    for v in o.data.vertices:
        v.co = m @ v.co + V(center)
    o["flat"] = True
    return o


def _shard(name, root, tip, r, mat, segs=5):
    """Cristal: prisma que afina até a ponta, sombreado plano."""
    root, tip = V(root), V(tip)
    mid = root + (tip - root) * 0.35
    a = ck.tube(name + "_a", root, mid, r * 0.7, r, mat, segs)
    b = ck.tube(name + "_b", mid, tip, r, r * 0.04, mat, segs)
    a["flat"] = True
    b["flat"] = True
    return [a, b]


def _chain(name, pts, radii, mat, segs=7, balls=True):
    """Tubo contínuo por pontos (cauda, chifre, tromba de nuvem): um troço por par + bola nas juntas."""
    out = []
    for i in range(len(pts) - 1):
        out.append(ck.tube("%s_%d" % (name, i), pts[i], pts[i + 1], radii[i], radii[i + 1], mat, segs))
        if balls and i > 0:
            out.append(mk.blob("%s_j%d" % (name, i), radii[i] * 1.0, pts[i], mat, cuts=2))
    return out


def _bolt(name, p0, d, side, n, seg, r0, mat, amp=0.07):
    """Raio em zigue-zague: n troços de `seg` m na direção d, alternando para o lado `side`."""
    p0, d, side = V(p0), V(d).normalized(), V(side).normalized()
    out = []
    p = p0
    for i in range(n):
        q = p0 + d * seg * (i + 1) + side * amp * (1 if i % 2 == 0 else -1) * (0.0 if i == n - 1 else 1.0)
        k0, k1 = 1.0 - i / n, 1.0 - (i + 1) / n
        out.append(ck.tube("%s_%d" % (name, i), p, q, r0 * (0.35 + 0.65 * k0), r0 * (0.12 + 0.65 * k1), mat, 5))
        p = q
    return out


def _ring(name, c, r, tilt, mat, n=14, thick=0.022, roll=0.0):
    """Anel de troços em volta de c, inclinado `tilt` rad em X e `roll` em Y."""
    m = Euler((tilt, roll, 0), "XYZ").to_matrix()
    c = V(c)
    out = []
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        p0 = c + m @ V((math.cos(a0) * r, math.sin(a0) * r, 0))
        p1 = c + m @ V((math.cos(a1) * r, math.sin(a1) * r, 0))
        out.append(ck.tube("%s_%d" % (name, i), p0, p1, thick, thick, mat, 5))
    return out


def _rig(cid, kind, parts, extra=None, **piv):
    """`extra` = ossos a mais só deste modelo ({nome: (cabeça, ponta, pai)}); os clipes do base não os tocam."""
    bones = mk.pivots(**piv)
    bones.update(extra or {})
    arm = mk.lp.make_armature("rig_" + cid, bones)
    parts.finish(arm)
    bm.mob_actions(arm, floating=True)
    mk.elemental_stage_clips(arm, kind)
    return arm


def _arm_bone(sx):
    return "arm_r" if sx > 0 else "arm_l"


# ---------------------------------------------------------------------------
# fogo
# ---------------------------------------------------------------------------
def _fire_mats():
    return (ck.mat("m_el_fire", (1.0, 0.4, 0.08), 0.4, 0.7), ck.mat("m_el_fire_hot", (1.0, 0.78, 0.2), 0.4, 1.2),
            ck.mat("m_el_fire_dark", (0.8, 0.15, 0.05), 0.5, 0.5), ck.mat("m_el_fire_char", (0.2, 0.08, 0.07), 0.8),
            ck.mat("glow_el_fire", (1.0, 0.86, 0.35), 0.4, GLOW_E))


def salamander(cid="mob_elemental_fire_2"):
    """Salamandra: lagarto de fogo que nada no ar, baixo e comprido; o que se lê de cima é o corpo em S, as 4 patas abertas e o leque."""
    core, hot, dark, char, glow = _fire_mats()
    m_eye, m_white = mk.base_mats()
    P = _Parts()
    # espinha: peito -> quadril -> cauda em S que sobe na ponta
    spine = [V((0, -0.36, 0.72)), V((0, -0.12, 0.66)), V((0, 0.2, 0.62)), V((0.02, 0.48, 0.6)), V((0.16, 0.78, 0.6)), V((0.34, 1.02, 0.63)),
             V((0.36, 1.26, 0.72)), V((0.2, 1.44, 0.86))]
    rad = [0.15, 0.22, 0.23, 0.17, 0.12, 0.085, 0.055, 0.03]
    P.add("body", _chain("spine", spine, rad, core, 8))
    P.add("body", mk.blob("chest", 0.2, spine[0] + V((0, 0.04, 0)), core, (1, 1.1, 0.95), 2))
    P.add("body", mk.blob("belly", 0.17, (0, 0.03, 0.55), glow, (1.0, 2.2, 0.7), 2))                  # barriga acesa
    for i, t in enumerate((0.12, 0.3, 0.48, 0.64, 0.8)):           # crista de chamas no lombo e na cauda
        k = t * (len(spine) - 2)
        a, b = spine[int(k)], spine[int(k) + 1]
        c = a.lerp(b, k - int(k))
        r_ = rad[int(k)] * 0.85
        P.add("body", mk.cone("ridge%d" % i, c + V((0, 0, r_ * 0.6)), c + V((0, 0.12, r_ + 0.2 + 0.05 * (i % 2))), 0.075, dark if i % 2 else hot, 6))
    tip = spine[-1]
    for i, (dx, dy, dz, r_, m) in enumerate(((0, 0.1, 0.3, 0.1, hot), (-0.14, 0.02, 0.2, 0.07, dark), (0.1, 0.16, 0.16, 0.07, core))):
        P.add("body", mk.cone("tailflame%d" % i, tip - V((0, 0.03, 0.03)), tip + V((dx, dy, dz)), r_, m, 6))
    # patas de trás (no corpo), abertas de lagartixa
    for sx in (-1, 1):
        hip, knee, foot = V((sx * 0.17, 0.4, 0.6)), V((sx * 0.44, 0.52, 0.56)), V((sx * 0.52, 0.34, 0.4))
        P.add("body", ck.tube("hleg%d_a" % sx, hip, knee, 0.085, 0.065, core, 6), ck.tube("hleg%d_b" % sx, knee, foot, 0.065, 0.05, dark, 6),
              mk.blob("hknee%d" % sx, 0.07, knee, core, cuts=1))
        for t in (-1, 0, 1):
            P.add("body", mk.cone("htoe%d_%d" % (sx, t), foot, foot + V((sx * 0.1 + t * 0.03, -0.1 + abs(t) * 0.02 + t * 0.06, -0.05)), 0.03, char, 5))
        # patas da frente = ossos dos braços (erguem no cuspe)
        sh, el, hand = V((sx * 0.19, -0.2, 0.66)), V((sx * 0.44, -0.3, 0.6)), V((sx * 0.5, -0.48, 0.47))
        ab = _arm_bone(sx)
        P.add(ab, ck.tube("fleg%d_a" % sx, sh, el, 0.08, 0.06, core, 6), ck.tube("fleg%d_b" % sx, el, hand, 0.06, 0.048, dark, 6),
              mk.blob("fknee%d" % sx, 0.065, el, core, cuts=1))
        for t in (-1, 0, 1):
            P.add(ab, mk.cone("ftoe%d_%d" % (sx, t), hand, hand + V((sx * 0.06 + t * 0.07, -0.12 + abs(t) * 0.03, -0.05)), 0.03, char, 5))
    # cabeça em cunha, olhos em cima (a câmera é alta), leque de chamas na nuca
    hc = V((0, -0.56, 0.82))
    head = mk.blob("head", 0.2, hc, core, (1.0, 1.25, 0.72), 3)
    for v in head.data.vertices:              # focinho afina para a frente
        t = max(0.0, (hc.y - v.co.y) / 0.25)
        v.co.x = hc.x + (v.co.x - hc.x) * (1.0 - 0.45 * min(1.0, t))
    P.add("head", head, mk.blob("jaw", 0.13, hc + V((0, -0.06, -0.08)), hot, (1.0, 1.5, 0.5), 2))
    for sx in (-1, 1):
        P.add("head", mk.blob("nostril%d" % sx, 0.022, hc + V((sx * 0.05, -0.245, 0.03)), char, cuts=1))
    P.add("head", mk.eyes("e", [hc + V((sx * 0.125, -0.07, 0.1)) for sx in (-1, 1)], 0.06, m_eye, m_white, look=(0, -0.4, 1)))
    neck = V((0, -0.4, 0.8))
    for i in range(7):                       # leque: lâminas em meia-roda, deitadas para trás
        a = math.radians(-96 + 32 * i)
        d = V((math.sin(a), 0.0, math.cos(a)))
        ln = 0.36 + 0.1 * (1 - abs(i - 3) / 3.0)
        P.add("head", ck.blade("frill%d" % i, neck + d * 0.1, neck + d * ln + V((0, 0.16, 0)), 0.17, 0.035, hot if i % 2 else dark, d.cross(V((0, 1, 0))), 0.5))
    up = 0.2                                  # folga do chão: a Pira desce o corpo 0,2 m e joga as patas da frente para trás
    for objs in P.by.values():
        for o in objs:
            for v in o.data.vertices:
                v.co.z += up
    return _rig(cid, "fire", P, head=(0, -0.38, 0.76 + up), arm_r=(0.19, -0.2, 0.66 + up), arm_l=(-0.19, -0.2, 0.66 + up))


def ifrit(cid="mob_elemental_fire_3"):
    """Ifrit: gênio de fogo de ombros largos, sem pernas (o tronco afina num rabo de chama); chifres de carvão e coroa de chamas."""
    core, hot, dark, char, glow = _fire_mats()
    m_eye, m_white = mk.base_mats()
    P = _Parts()
    zc = 1.16
    chest = mk.blob("chest", 0.4, (0, 0, 0), core, (1.25, 0.82, 1.0), 4)
    for v in chest.data.vertices:            # tronco em V: largo em cima
        k = 1.0 + 0.4 * v.co.z / 0.4
        v.co.x *= k
        v.co.y *= 0.9 + 0.2 * max(0.0, v.co.z / 0.4)
        v.co.z += zc
    P.add("body", chest)
    P.add("body", _chain("waist", [V((0, 0, 0.98)), V((0, 0.03, 0.78)), V((0.05, 0.1, 0.62)), V((0.02, 0.2, 0.52))], [0.27, 0.2, 0.12, 0.03], dark, 8))
    P.add("body", _ring("belt", (0, 0.01, 0.9), 0.26, 0.0, char, 10, 0.045))
    for i in range(6):                       # saiote de labaredas na cintura
        a = math.tau * (i + 0.5) / 6
        d = V((math.cos(a), math.sin(a), 0))
        P.add("body", mk.cone("skirt%d" % i, V((0, 0.01, 0.86)) + d * 0.2, V((0, 0.03, 0.6)) + d * 0.3, 0.09, core if i % 2 else hot, 6))
    # núcleo aceso no peito com aro de carvão
    P.add("body", mk.blob("heart", 0.17, (0, -0.3, zc + 0.02), glow, (1.0, 0.45, 1.0), 2))
    P.add("body", _ring("heart_rim", (0, -0.33, zc + 0.02), 0.185, math.pi * 0.5, char, 10, 0.03))
    for i in range(5):                       # juba de chamas nas costas
        x = (i - 2) * 0.17
        P.add("body", mk.cone("mane%d" % i, V((x, 0.24, zc + 0.2)), V((x * 1.3, 0.5, zc + 0.55 - abs(i - 2) * 0.08)), 0.11, dark if i % 2 else core, 6))
    for sx in (-1, 1):
        sh = V((sx * 0.56, 0, zc + 0.2))
        ab = _arm_bone(sx)
        P.add("body", mk.blob("pad%d" % sx, 0.23, sh + V((0, 0, 0.03)), char, (1.1, 1.0, 0.8), 2))                 # ombreira de carvão
        P.add("body", mk.cone("pad_spike%d" % sx, sh + V((sx * 0.05, 0, 0.12)), sh + V((sx * 0.3, 0.04, 0.46)), 0.1, hot, 6))
        el, wr = sh + V((sx * 0.12, -0.02, -0.34)), sh + V((sx * 0.16, -0.16, -0.6))
        P.add(ab, ck.tube("uarm%d" % sx, sh + V((0, 0, -0.08)), el, 0.14, 0.12, core, 7), mk.blob("elbow%d" % sx, 0.125, el, core, cuts=1),
              ck.tube("farm%d" % sx, el, wr, 0.125, 0.165, dark, 7), ck.tube("bracer%d" % sx, el.lerp(wr, 0.45), el.lerp(wr, 0.85), 0.175, 0.19, char, 8),
              mk.blob("fist%d" % sx, 0.19, wr + V((sx * 0.01, -0.03, -0.1)), hot, (1, 1, 0.95), 2))
    # cabeça: queixo de carvão com presas, sobrancelha brava, chifres e coroa
    hc = V((0, -0.06, zc + 0.5))
    P.add("head", mk.blob("head", 0.24, hc, core, (1.0, 0.95, 0.95), 3), mk.blob("jaw", 0.17, hc + V((0, -0.07, -0.13)), char, (1.05, 0.95, 0.6), 2))
    for sx in (-1, 1):
        P.add("head", mk.cone("tusk%d" % sx, hc + V((sx * 0.1, -0.19, -0.14)), hc + V((sx * 0.12, -0.24, 0.0)), 0.035, hot, 6))
        P.add("head", ck.tube("brow%d" % sx, hc + V((sx * 0.2, -0.2, 0.15)), hc + V((sx * 0.03, -0.25, 0.07)), 0.035, 0.03, char, 5))
        horn = [hc + V((sx * 0.17, 0.0, 0.13)), hc + V((sx * 0.38, 0.03, 0.24)), hc + V((sx * 0.5, -0.03, 0.46)), hc + V((sx * 0.44, -0.12, 0.7))]
        P.add("head", _chain("horn%d" % sx, horn, [0.09, 0.08, 0.06, 0.015], char, 7))
        P.add("head", mk.cone("horn_tip%d" % sx, horn[2].lerp(horn[3], 0.5), horn[3] + V((-sx * 0.03, -0.03, 0.06)), 0.035, hot, 6))
    P.add("head", mk.eyes("e", [hc + V((sx * 0.095, -0.215, 0.03)) for sx in (-1, 1)], 0.05, m_eye, m_white))
    for i in range(5):                       # coroa de chamas entre os chifres
        x = (i - 2) * 0.1
        h = 0.5 - abs(i - 2) * 0.1
        P.add("head", mk.cone("crown%d" % i, hc + V((x, 0.02, 0.16)), hc + V((x * 1.3, 0.08, 0.2 + h)), 0.085, hot if i % 2 == 0 else core, 6))
    return _rig(cid, "fire", P, head=(0, -0.03, zc + 0.3), arm_r=(0.56, 0, zc + 0.16), arm_l=(-0.56, 0, zc + 0.16))


# ---------------------------------------------------------------------------
# gelo
# ---------------------------------------------------------------------------
def _frost_mats():
    return (ck.mat("m_el_frost", (0.42, 0.75, 1.0), 0.15, 0.4), ck.mat("m_el_frost_ice", (0.75, 0.93, 1.0), 0.1, 0.2),
            ck.mat("m_el_frost_deep", (0.2, 0.45, 0.95), 0.2, 0.3), ck.mat("glow_el_frost", (0.7, 0.95, 1.0), 0.2, GLOW_E))


def ice_golem(cid="mob_elemental_frost_2"):
    """Golem de Gelo: blocos facetados, punhos enormes, cristas de cristal; duas pedras soltas embaixo (osso root) no lugar das pernas."""
    core, ice, deep, glow = _frost_mats()
    m_eye, m_white = mk.base_mats()
    P = _Parts()
    zc = 1.12
    P.add("body", _block("torso", (0.8, 0.58, 0.5), (0, 0, zc), core, (0, 0, 0), 0.07))
    P.add("body", _block("chest", (1.02, 0.62, 0.3), (0, -0.01, zc + 0.3), deep, (4, 0, 0), 0.07))
    P.add("body", _block("belly", (0.52, 0.44, 0.26), (0, 0.01, zc - 0.34), ice, (0, 0, 8), 0.06))
    P.add("body", _block("rune", (0.2, 0.06, 0.2), (0, -0.3, zc + 0.03), glow, (0, 45, 0), 0.02))       # cristal aceso no peito
    for i, (x, h, lean) in enumerate(((-0.3, 0.5, -0.2), (-0.1, 0.66, -0.05), (0.12, 0.6, 0.08), (0.32, 0.46, 0.22))):      # cristas nas costas
        P.add("body", _shard("back%d" % i, (x, 0.22, zc + 0.3), (x + lean, 0.46, zc + 0.3 + h), 0.1, ice if i % 2 else glow))
    for sx in (-1, 1):
        sh = V((sx * 0.62, 0, zc + 0.28))
        ab = _arm_bone(sx)
        P.add("body", _block("pad%d" % sx, (0.38, 0.44, 0.34), sh + V((0, 0, 0.04)), ice, (0, sx * 14, 0), 0.06))
        for i, (dx, dy, h) in enumerate(((0.06, -0.1, 0.34), (0.16, 0.08, 0.42))):
            P.add("body", _shard("pad_sh%d_%d" % (sx, i), sh + V((sx * dx * 0.6, dy, 0.14)), sh + V((sx * (dx + 0.14), dy * 1.4, 0.14 + h)), 0.075, deep if i else ice))
        P.add(ab, _block("uarm%d" % sx, (0.22, 0.24, 0.3), sh + V((sx * 0.06, 0, -0.26)), deep, (0, 0, 0), 0.04))
        fc = sh + V((sx * 0.1, -0.06, -0.56))
        P.add(ab, _block("fist%d" % sx, (0.36, 0.4, 0.38), fc, core, (0, sx * 6, 0), 0.07))
        P.add(ab, _block("knuckle%d" % sx, (0.38, 0.14, 0.14), fc + V((0, -0.2, -0.06)), ice, (0, 0, 0), 0.03))
        P.add(ab, _shard("fist_sh%d" % sx, fc + V((sx * 0.12, 0.05, 0.1)), fc + V((sx * 0.34, 0.12, 0.32)), 0.065, ice))
        # pedras soltas no chão (não descem com o corpo no Pisão)
        P.add("root", _block("rock%d" % sx, (0.3, 0.32, 0.3), (sx * 0.24, 0.02, 0.26), deep, (10, sx * 12, sx * 20), 0.06))
        P.add("root", _block("pebble%d" % sx, (0.14, 0.14, 0.14), (sx * 0.5, 0.14 * sx, 0.14), ice, (30, 20, 40), 0.03))
    # cabeça pequena afundada entre os ombros, viseira escura com os olhos
    hc = V((0, -0.1, zc + 0.56))
    P.add("head", _block("head", (0.34, 0.32, 0.26), hc, ice, (0, 0, 0), 0.06), _block("brow", (0.38, 0.12, 0.08), hc + V((0, -0.14, 0.09)), deep, (12, 0, 0), 0.02))
    P.add("head", mk.eyes("e", [hc + V((sx * 0.085, -0.165, -0.01)) for sx in (-1, 1)], 0.048, m_eye, m_white))
    for i, (x, h) in enumerate(((-0.1, 0.24), (0.0, 0.34), (0.1, 0.24))):
        P.add("head", _shard("crest%d" % i, hc + V((x, 0.04, 0.1)), hc + V((x * 1.6, 0.14, 0.1 + h)), 0.06, glow if i == 1 else ice))
    return _rig(cid, "frost", P, head=(0, -0.08, zc + 0.42), arm_r=(0.62, 0, zc + 0.24), arm_l=(-0.62, 0, zc + 0.24))


def undine(cid="mob_elemental_frost_3"):
    """Ondina: espírito de água esguio; saia de água com a barra ondulada, cabelo em onda penteado para trás, mangas de nadadeira."""
    core, ice, deep, glow = _frost_mats()
    foam = ck.mat("m_el_frost_foam", (0.93, 0.98, 1.0), 0.2, 0.3)
    aqua = ck.mat("m_el_frost_aqua", (0.25, 0.78, 0.9), 0.15, 0.4)
    m_eye, m_white = mk.base_mats()
    P = _Parts()
    zc = 1.3
    P.add("body", mk.blob("torso", 0.19, (0, 0, zc), ice, (1.0, 0.8, 1.25), 3))
    P.add("body", ck.tube("waist", (0, 0, zc - 0.12), (0, 0, zc - 0.3), 0.14, 0.11, aqua, 8))
    skirt = mk.blob("skirt", 0.3, (0, 0, 0), aqua, cuts=4)
    for v in skirt.data.vertices:            # sino de água: fecha na cintura, abre e ondula na barra
        a = math.atan2(v.co.y, v.co.x)
        if v.co.z < 0:
            t = -v.co.z / 0.3
            k = 1.0 + 0.2 * t + 0.75 * t * t
            v.co.x *= k
            v.co.y *= k + 0.3 * t * (1 if v.co.y > 0 else 0)          # arrasta para trás
            v.co.z = -(t ** 0.7) * 0.3 + 0.07 * math.sin(a * 5) * t * t
        else:
            k = 1.0 - 0.62 * (v.co.z / 0.3)
            v.co.x *= k
            v.co.y *= k
            v.co.z *= 0.75
        v.co.z += zc - 0.4
    P.add("body", skirt)
    for i in range(6):                       # espuma na barra
        a = math.tau * (i + 0.5) / 6
        P.add("body", mk.blob("foam%d" % i, 0.075, (math.cos(a) * 0.5, math.sin(a) * 0.56 + 0.06, zc - 0.68 + 0.03 * math.sin(a * 5)), foam, (1.2, 1.2, 0.7), 1))
    P.add("body", mk.blob("core", 0.11, (0, 0.0, zc - 0.56), glow, (1, 1, 1.2), 2))            # gota acesa dentro do sino
    P.add("body", mk.blob("gem", 0.05, (0, -0.15, zc + 0.08), glow, (1, 0.6, 1.2), 1))
    # redemoinho no chão (root) com três gotas
    P.add("root", _ring("swirl", (0, 0.03, 0.06), 0.34, 0.0, aqua, 12, 0.035))
    P.add("root", _ring("swirl_in", (0, 0.03, 0.1), 0.19, 0.0, foam, 9, 0.028))
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        c = V((math.cos(a) * 0.4, math.sin(a) * 0.4 + 0.03, 0.2 + 0.06 * i))
        P.add("root", mk.blob("drop%d" % i, 0.06, c, ice, (1, 1, 1.25), 1), mk.cone("drop_t%d" % i, c + V((0, 0, 0.04)), c + V((0, 0, 0.17)), 0.04, ice, 6))
    for sx in (-1, 1):
        sh = V((sx * 0.22, 0, zc + 0.14))
        ab = _arm_bone(sx)
        el, hand = sh + V((sx * 0.14, -0.02, -0.24)), sh + V((sx * 0.2, -0.12, -0.46))
        P.add(ab, ck.tube("uarm%d" % sx, sh, el, 0.06, 0.05, ice, 6), ck.tube("farm%d" % sx, el, hand, 0.05, 0.04, ice, 6), mk.blob("hand%d" % sx, 0.055, hand, foam, cuts=1))
        P.add(ab, ck.blade("sleeve%d" % sx, el + V((0, 0.02, 0.04)), hand + V((sx * 0.14, 0.34, -0.04)), 0.26, 0.03, aqua, (0, 0, 1), 0.4))      # manga-nadadeira
        P.add("body", ck.blade("ribbon%d" % sx, V((sx * 0.14, 0.1, zc + 0.14)), V((sx * 0.5, 0.62, zc - 0.1)), 0.16, 0.025, deep, (0, 0, 1), 0.5))   # fita de água nas costas
    # cabeça: rosto claro, cabelo em onda (massa escura penteada para trás + crista de espuma que quebra para a frente)
    hc = V((0, -0.02, zc + 0.42))
    P.add("head", mk.blob("head", 0.2, hc, ice, (1.0, 0.96, 0.98), 3))
    P.add("head", mk.blob("hair_cap", 0.215, hc + V((0, 0.035, 0.03)), deep, (1.03, 1.0, 0.98), 3))
    wave = [hc + V((0, 0.1, 0.16)), hc + V((0, 0.34, 0.24)), hc + V((0, 0.56, 0.12)), hc + V((0, 0.7, -0.14)), hc + V((0, 0.72, -0.42)), hc + V((0, 0.6, -0.66))]
    for sx, off in ((0, 0.0), (-1, 0.16), (1, 0.16)):
        pts = [q + V((sx * off * (1.0 + 0.5 * i / 5), -abs(sx) * 0.05, -abs(sx) * 0.05)) for i, q in enumerate(wave)]
        P.add("head", _chain("hair%d" % sx, pts, [0.14, 0.17, 0.16, 0.13, 0.09, 0.03] if sx == 0 else [0.11, 0.13, 0.12, 0.1, 0.07, 0.025], deep if sx == 0 else core, 7))
    curl = [hc + V((0, 0.02, 0.18)), hc + V((0, -0.05, 0.36)), hc + V((0, 0.07, 0.5)), hc + V((0, 0.22, 0.47))]      # crista que quebra para trás (para a frente tapava o rosto)
    P.add("head", _chain("curl", curl, [0.1, 0.09, 0.065, 0.03], foam, 7))
    for sx in (-1, 1):
        P.add("head", ck.blade("fin%d" % sx, hc + V((sx * 0.17, 0.02, 0.0)), hc + V((sx * 0.4, 0.14, 0.12)), 0.16, 0.025, aqua, (0, 0, 1), 0.4))       # orelha-nadadeira
    for i, x in enumerate((-0.09, 0.0, 0.09)):      # tiara de gelo
        P.add("head", _shard("tiara%d" % i, hc + V((x, -0.15, 0.1)), hc + V((x * 1.4, -0.21, 0.24 + (0.07 if i == 1 else 0))), 0.035, glow if i == 1 else foam, 4))
    P.add("head", mk.eyes("e", [hc + V((sx * 0.085, -0.18, -0.01)) for sx in (-1, 1)], 0.05, m_eye, m_white))
    return _rig(cid, "frost", P, head=(0, -0.02, zc + 0.24), arm_r=(0.22, 0, zc + 0.14), arm_l=(-0.22, 0, zc + 0.14))


# ---------------------------------------------------------------------------
# raio
# ---------------------------------------------------------------------------
def _storm_mats():
    return (ck.mat("m_el_storm", (0.45, 0.45, 1.0), 0.3, 0.7), ck.mat("m_el_storm_bolt", (1.0, 0.88, 0.25), 0.3, 1.4),
            ck.mat("m_el_storm_cloud", (0.35, 0.38, 0.6), 0.6, 0.3), ck.mat("glow_el_storm", (1.0, 0.95, 0.55), 0.3, GLOW_E))


def _wing_bone(nm, sx):
    return "wing_%s_%s" % (nm, "r" if sx > 0 else "l")


# Gesto das asas por clipe de golpe: (quadro, varre, sobe) em graus do par de CIMA (varre + = ponta para a frente, sobe + =
# ponta para cima); o par de baixo acompanha mais fraco (WING_LOW). Batida forte no quadro do impacto do clipe
# (attack 5 = EntityView.IMPACT_FRAME, elem_arc 7 e elem_chain 8 = mob_kit.ELEM_STAGE_IMPACT); começa e acaba em repouso.
WING_GESTURES = {
    "attack": [(1, 0, 0), (3, -30, 22), (5, 36, -14), (7, 26, -8), (9, -12, 8), (11, 12, -4), (13, -5, 3), (16, 0, 0)],
    "elem_arc": [(1, 0, 0), (3, -22, 14), (5, -34, 24), (7, 36, -14), (9, 24, -8), (11, -10, 6), (13, 8, -2), (16, 0, 0)],
    "elem_chain": [(1, 0, 0), (3, -24, 18), (6, -38, 28), (8, 36, -16), (10, 26, -10), (12, -14, 8), (14, 12, -4), (16, -6, 2), (20, 0, 0)],
}
WING_LOW = (0.7, 0.6)            # par de baixo nos golpes: fração do varre e do sobe do par de cima
WING_IDLE = (8, 16.0, 6.0)       # parado: batidas por laço, graus de varre e de sobe (o par de baixo bate ao contrário: tesoura)
WING_RUN = (3, 22.0, 8.0, -18.0)  # correndo: batidas por laço, varre, sobe e o quanto as asas ficam deitadas para trás


def _wing_clips(arm):
    """Grava os 4 ossos de asa em TODO clipe do rig (osso sem chave num clipe herdaria no jogo a pose do clipe anterior).
    As chaves entram nas Actions que `bm.mob_actions`/`mk.elemental_stage_clips` já criaram: os outros ossos não mudam."""
    rz = lambda a: Euler((0, 0, math.radians(a)), "XYZ").to_matrix()
    ry = lambda a: Euler((0, math.radians(a), 0), "XYZ").to_matrix()

    def pose(sx, sweep, lift):           # giro no espaço do rig em repouso (Z = de pé, Y = para trás) -> eixos do osso
        return rz(-sx * sweep) @ ry(-sx * lift)

    ad = arm.animation_data
    bpy.context.view_layer.objects.active = arm
    for clip, track in ck._tracks(arm).items():
        act = track.strips[0].action
        end = int(round(act.frame_range[1]))
        if clip == "idle":
            n, sw, lf = WING_IDLE
            up = [(f, sw * math.sin(ph), lf * math.sin(ph)) for f in range(1, end + 1) for ph in [(f - 1) / (end - 1) * math.tau * n]]
            lo = [(f, -0.6 * s, 0.8 * l) for f, s, l in up]
        elif clip == "run":
            n, sw, lf, back = WING_RUN
            up = [(f, back + sw * math.sin(ph), lf * math.sin(ph)) for f in range(1, end + 1) for ph in [(f - 1) / (end - 1) * math.tau * n]]
            lo = [(f, back - 0.6 * (s - back), 0.8 * l) for f, s, l in up]
        elif clip == "die":              # abre num susto, fecha para trás e fica murcha
            up = [(1, 0, 0), (max(2, round(end * 0.2)), -22, 22), (round(end * 0.55), -48, -18), (end, -56, -26)]
            lo = [(f, s * 0.8, -abs(l) * 0.5) for f, s, l in up]
        elif clip == "hit":              # tranco: as asas vão para trás e voltam tremendo
            up = [(1, -26, 16), (max(2, round(end * 0.4)), 10, -4), (max(3, round(end * 0.7)), -4, 2), (end, 0, 0)]
            lo = [(f, s * WING_LOW[0], l * WING_LOW[1]) for f, s, l in up]
        else:
            up = [k for k in WING_GESTURES.get(clip, [(1, 0, 0), (end, 0, 0)]) if k[0] <= end]
            lo = [(f, s * WING_LOW[0], l * WING_LOW[1]) for f, s, l in up]
        ad.action = act
        if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
            ad.action_slot = act.slots[0]
        for nm, keys in (("up", up), ("lo", lo)):
            for sx in (-1, 1):
                pb = arm.pose.bones[_wing_bone(nm, sx)]
                rest = arm.data.bones[pb.name].matrix_local.to_3x3()
                pb.rotation_mode = "XYZ"
                pb.location = (0, 0, 0)
                for f, sweep, lift in keys:
                    pb.rotation_euler = (rest.inverted() @ pose(sx, sweep, lift) @ rest).to_euler("XYZ")
                    pb.keyframe_insert("rotation_euler", frame=f)
                    pb.keyframe_insert("location", frame=f)
                pb.rotation_euler = (0, 0, 0)
        ad.action = None


def sylph(cid="mob_elemental_storm_2"):
    """Silfo: duende do vento pequeno e leve: cabeça grande, corpo em gota, dois pares de asas em X, antenas de raio, cauda de brisa."""
    core, bolt, cloud, glow = _storm_mats()
    pale = ck.mat("m_el_storm_pale", (0.82, 0.84, 1.0), 0.3, 0.4)
    wing = ck.mat("m_el_storm_wing", (0.86, 0.95, 1.0), 0.15, 0.6)
    m_eye, m_white = mk.base_mats()
    P = _Parts()
    zc = 1.08
    body = mk.blob("body", 0.17, (0, 0, 0), pale, cuts=3)
    for v in body.data.vertices:             # gota: afina para baixo
        if v.co.z < 0:
            k = 1.0 + 0.5 * v.co.z / 0.17
            v.co.x *= k
            v.co.y *= k
            v.co.z *= 1.5
        v.co.z += zc
    P.add("body", body)
    tail = [V((0, 0.0, zc - 0.2)), V((0.0, 0.1, zc - 0.36)), V((0.08, 0.22, zc - 0.46)), V((0.02, 0.36, zc - 0.5)), V((-0.08, 0.42, zc - 0.42))]
    P.add("body", _chain("tail", tail, [0.085, 0.07, 0.05, 0.035, 0.012], core, 6))
    P.add("body", mk.blob("gem", 0.055, (0, -0.14, zc + 0.02), glow, (1, 0.6, 1.1), 1))
    P.add("body", _ring("breeze", (0, 0, zc - 0.1), 0.3, 0.35, wing, 12, 0.02, 0.2))            # anel de brisa
    back = V((0, 0.12, zc + 0.08))
    wing_bones = {}
    for sx in (-1, 1):                       # asas: par de cima grande, par de baixo menor, veia de raio
        for nm, tipv, w in (("up", V((sx * 0.86, 0.34, 0.58)), 0.34), ("lo", V((sx * 0.66, 0.4, -0.2)), 0.24)):
            tp = back + tipv
            wb = _wing_bone(nm, sx)            # cada asa no seu osso (pivô na raiz da asa): `_wing_clips` bate as quatro
            wing_bones[wb] = (tuple(back + V((sx * 0.04, 0, 0))), tuple(back + V((sx * 0.04, 0, 0.25))), "body")
            P.add(wb, ck.blade("wing_%s%d" % (nm, sx), back + V((sx * 0.04, 0, 0)), tp, w, 0.022, wing, V((0, 0.5, 1)) if nm == "up" else V((0, 0.5, -1)), 0.55))
            P.add(wb, ck.tube("vein_%s%d" % (nm, sx), back + V((sx * 0.06, -0.015, 0)), back + (tp - back) * 0.8 + V((0, -0.015, 0)), 0.02, 0.006, bolt, 5))
        sh = V((sx * 0.16, -0.02, zc + 0.06))
        P.add(_arm_bone(sx), ck.strand("arm%d" % sx, sh, 0.3, 0.08, 0.07, pale, taper=0.9, lean=(sx * 0.5, -0.3)),
              mk.blob("spark%d" % sx, 0.045, sh + V((sx * 0.16, -0.1, -0.3)), glow, cuts=1))
    # cabeça grande, tufo penteado pelo vento, orelhas pontudas, antenas de raio
    hc = V((0, -0.03, zc + 0.36))
    P.add("head", mk.blob("head", 0.23, hc, pale, (1.0, 0.96, 0.95), 3))
    for i, (x, ln, up) in enumerate(((-0.12, 0.34, 0.1), (0.0, 0.46, 0.2), (0.12, 0.34, 0.1))):
        P.add("head", mk.cone("tuft%d" % i, hc + V((x, 0.06, 0.14)), hc + V((x * 1.5, 0.1 + ln, 0.14 + up)), 0.1, core, 6))
    for sx in (-1, 1):
        P.add("head", ck.blade("ear%d" % sx, hc + V((sx * 0.19, 0.0, 0.02)), hc + V((sx * 0.46, 0.1, 0.16)), 0.13, 0.03, pale, (0, 0, 1), 0.35))
        P.add("head", _bolt("antenna%d" % sx, hc + V((sx * 0.09, -0.06, 0.2)), (sx * 0.45, -0.2, 1.0), (sx, 0, -0.3), 3, 0.15, 0.03, bolt, 0.06))
        P.add("head", mk.blob("antenna_tip%d" % sx, 0.045, hc + V((sx * 0.09, -0.06, 0.2)) + V((sx * 0.45, -0.2, 1.0)).normalized() * 0.47, glow, cuts=1))
    P.add("head", mk.eyes("e", [hc + V((sx * 0.1, -0.205, 0.0)) for sx in (-1, 1)], 0.06, m_eye, m_white))
    arm = _rig(cid, "storm", P, extra=wing_bones, head=(0, -0.02, zc + 0.16), arm_r=(0.16, -0.02, zc + 0.06), arm_l=(-0.16, -0.02, zc + 0.06))
    _wing_clips(arm)
    return arm


def tempest(cid="mob_elemental_storm_3"):
    """Tempestade: bigorna de nuvem escura com olhos acesos, coroa de raios, punhos de nuvem, raios caindo e anel elétrico."""
    core, bolt, cloud, glow = _storm_mats()
    light = ck.mat("m_el_storm_cloud_l", (0.56, 0.6, 0.82), 0.6, 0.3)
    P = _Parts()
    zc = 1.2
    P.add("body", mk.blob("mass", 0.44, (0, 0, zc), cloud, (1.1, 1.0, 0.95), 3))
    for i in range(7):                       # gomos em volta
        a = math.tau * i / 7 + 0.2
        r_ = 0.25 + 0.05 * (i % 3)
        if math.sin(a) < -0.5:               # a cara fica livre
            continue
        P.add("body", mk.blob("puff%d" % i, r_, (math.cos(a) * 0.4, math.sin(a) * 0.36, zc - 0.08 + 0.1 * (i % 2)), cloud if i % 2 else light, (1.1, 1.1, 0.85), 2))
    for i in range(6):                       # topo de bigorna, mais claro e largo
        a = math.tau * i / 6
        P.add("body", mk.blob("top%d" % i, 0.27, (math.cos(a) * 0.36, math.sin(a) * 0.3 + 0.14, zc + 0.36), light, (1.25, 1.2, 0.6), 2))
    P.add("body", mk.blob("top_c", 0.3, (0, 0.12, zc + 0.44), light, (1.2, 1.1, 0.55), 2))
    funnel = [V((0, 0.02, zc - 0.34)), V((0.05, 0.08, zc - 0.5)), V((-0.03, 0.14, zc - 0.62)), V((0.03, 0.2, zc - 0.7))]      # funil embaixo
    P.add("body", _chain("funnel", funnel, [0.26, 0.17, 0.09, 0.02], cloud, 7))
    P.add("body", mk.blob("face", 0.34, (0, -0.2, zc - 0.02), cloud, (1.1, 1.0, 0.9), 3))
    P.add("body", mk.blob("core", 0.2, (0, -0.47, zc - 0.03), core, (1.3, 0.4, 0.85), 2))          # fenda azul da cara
    for sx in (-1, 1):                       # olhos acesos e bravos
        e = mk.blob("eye%d" % sx, 0.115, (sx * 0.16, -0.56, zc + 0.04), glow, (1.25, 0.6, 0.7), 2)
        m = Euler((0, math.radians(-sx * 22), 0), "XYZ").to_matrix()
        c = V((sx * 0.16, -0.56, zc + 0.04))
        for v in e.data.vertices:
            v.co = m @ (v.co - c) + c
        P.add("body", e)
    for i, (x, y) in enumerate(((-0.3, -0.1), (0.28, -0.14), (-0.12, 0.26), (0.2, 0.24))):      # raios caindo da base
        P.add("body", _bolt("rain%d" % i, (x, y, zc - 0.3), (x * 0.25, y * 0.25, -1.0), (1, 0.3, 0) if i % 2 else (-0.3, 1, 0), 3, 0.12, 0.04, bolt if i % 2 else glow, 0.07))
    P.add("body", _ring("ring", (0, 0, zc - 0.05), 0.78, 0.3, bolt, 16, 0.028, 0.12))
    for sx in (-1, 1):
        sh = V((sx * 0.6, -0.02, zc + 0.02))
        ab = _arm_bone(sx)
        el, fc = sh + V((sx * 0.14, -0.04, -0.2)), sh + V((sx * 0.2, -0.14, -0.44))
        P.add(ab, mk.blob("uarm%d" % sx, 0.17, sh + V((sx * 0.04, 0, -0.04)), cloud, cuts=2), mk.blob("farm%d" % sx, 0.19, el, light, cuts=2),
              mk.blob("fist%d" % sx, 0.25, fc, cloud, (1.0, 1.05, 0.9), 2))
        P.add(ab, _ring("cuff%d" % sx, el.lerp(fc, 0.35), 0.21, 0.25, bolt, 9, 0.024, sx * 0.3))
        P.add(ab, _bolt("spark%d" % sx, fc + V((sx * 0.1, -0.1, -0.05)), (sx * 0.6, -0.5, -0.3), (0, 0, 1), 2, 0.12, 0.035, glow, 0.05))
    # coroa de raios que estala (osso da cabeça: balança sobre o topo)
    top = V((0, 0.12, zc + 0.52))
    for i in range(7):
        a = math.tau * i / 7 + 0.45
        d = V((math.cos(a), math.sin(a), 0))
        P.add("head", _bolt("crown%d" % i, top + d * 0.26, d * 0.5 + V((0, 0, 1.0)), d.cross(V((0, 0, 1))), 3, 0.15 + 0.03 * (i % 2), 0.045, glow if i % 2 else bolt, 0.07))
    P.add("head", _ring("crown_base", top + V((0, 0, 0.02)), 0.27, 0.0, bolt, 10, 0.03))
    return _rig(cid, "storm", P, head=(0, 0.0, zc + 0.3), arm_r=(0.6, -0.02, zc + 0.06), arm_l=(-0.6, -0.02, zc + 0.06))


BUILDERS = {
    "mob_elemental_fire_2": salamander,
    "mob_elemental_fire_3": ifrit,
    "mob_elemental_frost_2": ice_golem,
    "mob_elemental_frost_3": undine,
    "mob_elemental_storm_2": sylph,
    "mob_elemental_storm_3": tempest,
}
