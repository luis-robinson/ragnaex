"""Ato V, o Tributo (55-60; GDD design/gdd/ato5-tributo-55-60.md §0 D4/D15 + lista proibida AC5-18, §3, §3.1): os monstros.

Silhueta da facção. Votivos = humanoides do kit com ARMADURA REMENDADA DE BRONZE por cima da roupa do povo de origem
(humano, orc, elfo, lumeriano), brasa acesa nas juntas e a GOTA de bronze no peito. Rubros (demônios) = FERRO FUNDIDO +
CHIFRE + BRASA: pesados, de placas e grades de fornalha, rachaduras acesas, sem pele vermelha. O símbolo do deus é nosso:
COROA DE LÂMINAS QUEBRADAS EM VOLTA DE UMA GOTA (`_crown_flat` no pano, `_shard` + `_drop` no altar e nos Ungidos).
Paleta (D15): bronze escurecido, latão fosco, cinza de brasa, ferrugem seca; a brasa é âmbar-alaranjada (`glow_*_ember`),
nunca o vermelho-laranja saturado dos avisos. Lista proibida: nada de caveira, estrela de 8 pontas, coleira de latão,
demônio vermelho liso com lâmina infernal.

Graus (D4): `grade=1` Votivo, `grade=2` Ungido = a MESMA malha, os mesmos ossos e clipes + peças (placas, chifres, coroa de
lâminas) e brasa mais forte; modelo `mob_<id>` e `mob_<id>_g2`.

  mob_votive_blade[_orc|_elf|_lum][_g2]   Lâmina Votiva: kit + casquete de bronze remendado, ombreira torta, gota no peito, espada.
                                          Origens = variação de look (humano é o padrão); Ungido = coroa de lâminas no elmo.
  mob_votive_banner[_g2]                  Porta-Estandarte: kit + mastro nas costas com o pano dobrado ACIMA da cabeça (o símbolo
                                          de pé nas duas faces), maça. Ungido = braseiro no topo e flâmulas.
  mob_executioner[_g2]                    Carrasco: corpo grande, capuz de couro costurado (sem caveira), avental, machado de lua.
                                          Ungido = corrente com gancho (o `pull`), meia-máscara de bronze e lâminas no capuz.
  mob_ember_hound[_g2]                    Cão de Brasa: quadrúpede de ferro fundido, peito de fornalha com grade, chifres para trás,
                                          rabo de atiçador; SEM coleira. Ungido = segundo par de chifres, cravos no lombo, placas.
  mob_red_brute[_g2]                      Rubro Bruto: bípede curvado de ferro, punhos no chão, chifres em arco, chaminés nas costas.
  mob_molten[_g2]                         Fundido: constructo de bronze com um CADINHO no lugar da cabeça (vira e despeja), concha
                                          de fundição num braço e tenaz no outro. Ungido = coroa de lâminas na borda, escória que vaza.
  mob_tribute_altar[_g2]                  Altar do Tributo (parado): bacia de bronze com brasa sobre tripé de lâminas, coroa de
                                          lâminas quebradas na borda e a gota por cima (de cima lê o símbolo inteiro).

Peças rígidas (cão, bruto, fundido, altar): uma malha por osso (swarm_mobs._Parts), ossos de pé (x = X, y = para cima,
z = -Y = a frente; rot x positivo = inclina para a frente, z positivo = tomba para -X; loc = (x, cima, frente)), todo clipe
grava TODOS os ossos com rot/loc/escala (lumeria_bosses._sclip) e `_plant` sobe a raiz onde algo passaria do chão.
Impactos = EntityView.IMPACT_FRAME (attack 5, atk_leap 12, atk_charge 5, atk_throw 7, atk_sweep 8, cast 10, cast_ground 10,
summon 11, shout 7, maul 7, pounce 9, slam 8, roar 7, brace 6). Humanoides: clipes do kit (ck.mob_clips), ck.export_glb.

    mob_kit.build_all(out, only=set(votive_mobs.BUILDERS))
    blender -b --factory-startup --python tools/blender/votive_mobs_preview.py -- --out=<pasta absoluta> [--only=mob_a,mob_b]
        [--poses=idle:1,run:4,attack:5,die:24] [--ground] [--export=<abs assets/models>]
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

import chibi_kit as ck
import mob_kit as mk
import lumeria_bosses as lb
import swarm_mobs as sm

V = Vector
Z0, ONE = (0, 0, 0), (1, 1, 1)
s, c = math.sin, math.cos
r = lb.r
_vine, _sweep, _sc, _loop, _flat = lb._vine, lb._sweep, lb._sc, lb._loop, lb._flat
_Parts, _Clips, _up, _dome, _plate, _plant, _pulse = sm._Parts, sm._Clips, sm._up, sm._dome, sm._plate, sm._plant, sm._pulse

# paleta (D15). No toon do jogo o claro estoura: valores médios/escuros.
BRONZE = (0.44, 0.31, 0.16)          # bronze escurecido
BRONZE_D = (0.29, 0.2, 0.11)
BRASS = (0.6, 0.5, 0.25)             # latão fosco
BRASS_P = (0.74, 0.6, 0.28)          # a gota: latão um pouco mais limpo
IRON = (0.21, 0.195, 0.19)              # ferro fundido
IRON_L = (0.33, 0.31, 0.3)
IRON_D = (0.125, 0.115, 0.11)
ASH = (0.44, 0.42, 0.4)              # cinza de brasa
ASH_D = (0.29, 0.27, 0.26)
RUST = (0.42, 0.23, 0.14)            # ferrugem seca / sangue seco
RUST_D = (0.3, 0.15, 0.1)
HORN = (0.7, 0.63, 0.48)
HORN_D = (0.4, 0.33, 0.24)
LEATHER = (0.3, 0.21, 0.15)
LEATHER_D = (0.2, 0.14, 0.1)
CLOTH = (0.36, 0.17, 0.13)           # pano do estandarte: ferrugem escura (sangue seco), nunca vermelho vivo
CLOTH_D = (0.26, 0.12, 0.1)
PORCELAIN = (0.84, 0.82, 0.78)
INK = (0.07, 0.06, 0.06)
EMBER = {1: (1.0, 0.6, 0.2), 2: (1.0, 0.52, 0.14)}
EMBER_L = {1: (1.0, 0.8, 0.42), 2: (1.0, 0.72, 0.3)}
GLOW_E = {1: 1.3, 2: 1.7}            # emissão da brasa por grau (degraus do EntityView.mob_glow)


def _mats(cid, grade=1):
    m = lambda n, col, rough=0.8: ck.mat("m_%s_%s" % (cid, n), col, rough)
    return {"bronze": m("bronze", BRONZE, 0.55), "bronze_d": m("bronze_d", BRONZE_D, 0.6), "brass": m("brass", BRASS, 0.6),
            "brass_p": m("brass_p", BRASS_P, 0.4), "iron": m("iron", IRON, 0.6), "iron_l": m("iron_l", IRON_L, 0.55),
            "iron_d": m("iron_d", IRON_D, 0.7), "ash": m("ash", ASH, 1.0), "ash_d": m("ash_d", ASH_D, 1.0), "rust": m("rust", RUST, 0.95),
            "rust_d": m("rust_d", RUST_D, 0.95), "horn": m("horn", HORN, 0.6), "horn_d": m("horn_d", HORN_D, 0.7),
            "leather": m("leather", LEATHER, 0.9), "leather_d": m("leather_d", LEATHER_D, 0.9), "cloth": m("cloth", CLOTH, 0.9),
            "cloth_d": m("cloth_d", CLOTH_D, 0.9), "porcelain": m("porcelain", PORCELAIN, 0.5), "ink": m("ink", INK, 0.7),
            "ember": ck.mat("glow_%s_ember" % cid, EMBER[grade], 0.4, GLOW_E[grade]),
            "ember_l": ck.mat("glow_%s_ember_l" % cid, EMBER_L[grade], 0.4, GLOW_E[grade])}


# ---------------------------------------------------------------------------
# formas comuns
# ---------------------------------------------------------------------------
SHARD_SHAPES = (((-0.5, 0), (0.5, 0), (0.42, 0.62), (0.12, 0.78), (-0.05, 1.0), (-0.4, 0.8)),
                ((-0.5, 0), (0.5, 0), (0.4, 0.95), (0.1, 1.0), (-0.12, 0.7), (-0.42, 0.55)),
                ((-0.5, 0), (0.5, 0), (0.38, 0.72), (0.06, 0.6), (-0.2, 1.0), (-0.44, 0.9)))


def _shard(name, root, up, wd, h, w, th, material, k=0):
    """Lâmina QUEBRADA: tira chata de `root` para `up`, largura em `wd`, com o topo partido torto (3 quebras diferentes)."""
    root, up, wd = V(root), V(up).normalized(), V(wd).normalized()
    n = up.cross(wd).normalized() * th * 0.5
    pts = [root + wd * (x * w * (1 if k % 2 == 0 else -1)) + up * (y * h) for x, y in SHARD_SHAPES[k % 3]]
    bm_ = bmesh.new()
    top = [bm_.verts.new(p + n) for p in pts]
    bot = [bm_.verts.new(p - n) for p in pts]
    bm_.faces.new(top)
    bm_.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm_.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    return _flat(ck.mesh_from(name, bm_, material))


def _drop(name, center, rad, material, flat=1.0, cuts=2):
    """A gota: esfera com o alto puxado em ponta (ponta para cima); flat achata em Y."""
    o = mk.blob(name, rad, (0, 0, 0), material, (1, 1, 1), cuts)
    for v in o.data.vertices:
        t = max(0.0, v.co.z / rad)
        k = 1.0 - 0.55 * t
        v.co = V((v.co.x * k, v.co.y * k * flat, v.co.z * (1.0 + 1.3 * t * t))) + V(center)
    return o


def _lathe(name, profile, material, segs=10, center=(0, 0, 0)):
    """Torno em volta de Z: profile = [(raio, z)]; as duas pontas ganham tampa."""
    bm_ = bmesh.new()
    cx, cy, cz = center
    rings = [[bm_.verts.new((cx + c(math.tau * k / segs) * rr, cy + s(math.tau * k / segs) * rr, cz + z)) for k in range(segs)] for rr, z in profile]
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm_.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    bm_.faces.new(rings[0][::-1])
    bm_.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    return ck.mesh_from(name, bm_, material)


def _ring(name, center, rad, thick, material, n=12, segs=5, tilt=None):
    """Aro (toro) deitado em volta de Z; tilt = (eixo u, eixo w) para outro plano."""
    u, w = (V((1, 0, 0)), V((0, 1, 0))) if tilt is None else (V(tilt[0]).normalized(), V(tilt[1]).normalized())
    pts = [V(center) + u * (c(math.tau * i / n) * rad) + w * (s(math.tau * i / n) * rad) for i in range(n)]
    return _sweep(name, pts, [thick] * n, material, segs, closed=True)


def _crack(name, pts, M, r0=0.02, l=False):
    """Rachadura acesa: fio de brasa por cima da superfície."""
    return _vine(name, pts, r0, r0 * 0.45, M["ember_l" if l else "ember"], 4, 2)


def _rivets(name, pts, rad, material):
    return [mk.blob("%s%d" % (name, i), rad, p, material, (1, 1, 1), 1) for i, p in enumerate(pts)]


def _crown_flat(name, center, size, M, side=1):
    """O símbolo do deus de pé num plano XZ (pano, placa): a gota no meio e a coroa de cinco lâminas quebradas em leque por
    cima e pelos lados (alturas desiguais, vãos entre elas: uma coroa, não uma estrela). side = para que lado de Y salta."""
    ctr = V(center)
    out = [_drop(name + "_drop", ctr + V((0, side * size * 0.03, -size * 0.2)), size * 0.2, M["brass_p"], 0.4)]
    for i, (a, h) in enumerate(((-66, 0.5), (-32, 0.72), (0, 0.58), (30, 0.8), (64, 0.46))):
        a = math.radians(a)
        d = V((s(a), 0, c(a)))
        root = ctr + V((0, side * size * 0.03, -size * 0.12)) + d * (size * 0.36)
        out.append(_shard("%s_s%d" % (name, i), root, d, V((c(a), 0, -s(a))), size * h, size * 0.2, size * 0.07, M["brass"] if i % 2 else M["iron_l"], i))
    return out


# ---------------------------------------------------------------------------
# Cão de Brasa
# ---------------------------------------------------------------------------
HOUND_LEGS = (("leg_fr", 1, -0.3, 0.0), ("leg_fl", -1, -0.3, 0.7), ("leg_br", 1, 0.42, math.pi), ("leg_bl", -1, 0.42, math.pi + 0.7))
HOUND_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0.05, 0.62), "root"),
    "core": _up((0, -0.42, 0.59), "body"),          # a brasa do peito (pulsa por escala)
    "head": _up((0, -0.5, 0.8), "body"),
    "jaw": _up((0, -0.62, 0.78), "head"),
    "tail": _up((0, 0.6, 0.7), "body"),
}
for _b, _sd, _y, _ph in HOUND_LEGS:
    HOUND_BONES[_b] = _up((_sd * 0.2, _y, 0.58), "root")


def ember_hound(cid="mob_ember_hound", grade=1):
    arm = mk.lp.make_armature("rig_" + cid, HOUND_BONES)
    M = _mats(cid, grade)
    P = _Parts(cid)
    # tronco: peito de fornalha largo, cintura fina, anca; placas fundidas no lombo
    P.add("body", mk.blob("chest", 1.0, (0, -0.14, 0.64), M["iron"], (0.26, 0.36, 0.27), 2),
          mk.blob("waist", 1.0, (0, 0.24, 0.65), M["iron_d"], (0.16, 0.3, 0.17), 2),
          mk.blob("haunch", 1.0, (0, 0.46, 0.63), M["iron"], (0.22, 0.24, 0.23), 2),
          _plate("pl0", (0, -0.2, 0.74), (0.25, 0.2, 0.21), M["iron_l"]), _plate("pl1", (0, 0.08, 0.76), (0.19, 0.17, 0.11), M["iron_l"]),
          _plate("pl2", (0, 0.44, 0.72), (0.22, 0.2, 0.18), M["iron_l"]),
          ck.tube("neck", (0, -0.34, 0.72), (0, -0.56, 0.83), 0.13, 0.11, M["iron_d"], 7),
          # boca da fornalha no peito: moldura, fundo escuro e três barras de grade (a brasa fica no osso `core`)
          ck.ball("furnace", 1.0, (0, -0.44, 0.59), M["ink"], (0.16, 0.1, 0.16)),
          _ring("furnace_rim", (0, -0.5, 0.59), 0.15, 0.028, M["iron_l"], 10, 4, ((1, 0, 0), (0, 0.25, 1))))
    for k, x in enumerate((-0.075, 0.0, 0.075)):
        P.add("body", ck.tube("bar%d" % k, (x, -0.555 + abs(x) * 0.25, 0.45), (x, -0.59 + abs(x) * 0.25, 0.73), 0.018, 0.018, M["iron_d"], 5))
    P.add("core", mk.blob("core0", 0.125, (0, -0.45, 0.59), M["ember"], (1, 0.9, 1), 2), mk.blob("core1", 0.07, (0.03, -0.5, 0.63), M["ember_l"], (1, 1, 1), 1))
    for sd in (1, -1):
        P.add("body", mk.blob("sh%d" % sd, 0.105, (sd * 0.2, -0.3, 0.6), M["iron_d"], (1, 1, 1), 1), mk.blob("hp%d" % sd, 0.11, (sd * 0.19, 0.42, 0.58), M["iron_d"], (1, 1, 1), 1),
              _crack("rib%d_a" % sd, [(sd * 0.225, -0.3, 0.7), (sd * 0.262, -0.16, 0.67), (sd * 0.25, -0.02, 0.6)], M),
              _crack("rib%d_b" % sd, [(sd * 0.262, -0.16, 0.67), (sd * 0.25, -0.1, 0.76), (sd * 0.2, -0.02, 0.8)], M, 0.016, True))
    # cabeça: cunha de ferro, focinho facetado, olhos de brasa, dentes de chifre, chifres deitados para trás
    P.add("head", mk.blob("skull", 1.0, (0, -0.68, 0.87), M["iron_l"], (0.15, 0.19, 0.14), 2),
          _flat(ck.tube("snout", (0, -0.78, 0.855), (0, -1.0, 0.82), 0.1, 0.065, M["iron"], 6)),
          mk.blob("nose", 0.035, (0, -1.01, 0.835), M["ink"], (1, 1, 1), 1),
          _plate("brow", (0, -0.73, 0.94), (0.165, 0.12, 0.06), M["iron_d"]),
          mk.blob("gullet", 1.0, (0, -0.82, 0.8), M["ember"], (0.045, 0.1, 0.02), 1))
    for sd in (1, -1):
        hl = 0.9 if grade == 1 else 1.05
        P.add("head", mk.blob("eye%d" % sd, 0.03, (sd * 0.105, -0.81, 0.915), M["ember_l"], (0.8, 1, 0.8), 1),
              _vine("horn%d" % sd, [(sd * 0.1, -0.62, 0.97), (sd * 0.2, -0.62 + 0.14 * hl, 1.1), (sd * 0.24, -0.62 + 0.36 * hl, 1.14 + 0.03 * hl), (sd * 0.2, -0.62 + 0.56 * hl, 1.06)],
                    0.055, 0.012, M["horn"], 6, 3),
              mk.cone("fang%d_a" % sd, (sd * 0.05, -0.97, 0.79), (sd * 0.05, -0.975, 0.71), 0.022, M["horn"], 5),
              mk.cone("fang%d_b" % sd, (sd * 0.075, -0.88, 0.8), (sd * 0.08, -0.88, 0.735), 0.02, M["horn"], 5))
        if grade == 2:        # Ungido: segundo par de chifres, aberto para o lado
            P.add("head", _vine("horn2_%d" % sd, [(sd * 0.13, -0.66, 0.91), (sd * 0.3, -0.6, 0.99), (sd * 0.4, -0.44, 1.04), (sd * 0.42, -0.26, 1.0)], 0.042, 0.01, M["horn_d"], 6, 3))
    P.add("jaw", _flat(ck.tube("jaw", (0, -0.64, 0.79), (0, -0.97, 0.765), 0.075, 0.045, M["iron_d"], 6)),
          mk.cone("jt_r", (0.04, -0.93, 0.78), (0.04, -0.935, 0.85), 0.02, M["horn"], 5), mk.cone("jt_l", (-0.04, -0.93, 0.78), (-0.04, -0.935, 0.85), 0.02, M["horn"], 5))
    # patas: coxa de ferro, junta rachada com brasa, canela escura, pata de três garras de chifre
    for b, sd, y, _ph in HOUND_LEGS:
        front = y < 0
        top = V((sd * 0.2, y, 0.6))
        knee = V((sd * 0.22, y - 0.04, 0.34)) if front else V((sd * 0.215, y + 0.13, 0.33))
        paw = V((sd * 0.22, y - 0.02, 0.07)) if front else V((sd * 0.215, y + 0.02, 0.07))
        P.add(b, ck.tube(b + "a", top, knee, 0.085 if front else 0.115, 0.06, M["iron"], 7), mk.blob(b + "k", 0.07, knee, M["iron_d"], (1, 1, 1), 1),
              mk.blob(b + "g", 0.042, knee + V((sd * 0.045, -0.02, 0.0)), M["ember"], (1, 1, 1), 1),
              ck.tube(b + "b", knee, paw, 0.055, 0.045, M["iron_d"], 6), mk.blob(b + "p", 1.0, paw + V((0, -0.05, -0.02)), M["iron"], (0.075, 0.11, 0.05), 1))
        for k in (-1, 0, 1):
            P.add(b, mk.cone("%s_c%d" % (b, k), paw + V((k * 0.04, -0.12, -0.03)), paw + V((k * 0.05, -0.21, -0.055)), 0.022, M["horn"], 4))
    # rabo de atiçador: vergalhão de ferro com a ponta em brasa
    P.add("tail", _vine("tail", [(0, 0.62, 0.71), (0, 0.82, 0.84), (0, 1.0, 0.8), (0, 1.12, 0.66)], 0.045, 0.022, M["iron_d"], 6, 3),
          mk.cone("tail_tip", (0, 1.11, 0.67), (0, 1.22, 0.5), 0.045, M["ember"], 5))
    if grade == 2:            # Ungido: cravos no lombo, placas de bronze nos ombros, rachaduras até a anca
        for k, (y, h) in enumerate(((-0.26, 0.15), (-0.08, 0.2), (0.1, 0.17), (0.4, 0.19), (0.54, 0.12))):
            z0 = 0.93 if k < 2 else 0.86 if k == 2 else 0.88 - (y - 0.4) * 0.3
            P.add("body", mk.cone("spike%d" % k, (0, y, z0 - 0.04), (0, y + 0.09, z0 + h), 0.05, M["iron_d"], 5))
        for sd in (1, -1):
            P.add("body", _plate("guard%d" % sd, (sd * 0.24, -0.3, 0.68), (0.09, 0.17, 0.15), M["bronze"]),
                  _rivets("gr%d_" % sd, [(sd * 0.325, -0.36, 0.72), (sd * 0.325, -0.24, 0.72)], 0.02, M["brass"]),
                  _crack("flank%d" % sd, [(sd * 0.25, -0.02, 0.6), (sd * 0.17, 0.2, 0.68), (sd * 0.2, 0.38, 0.72), (sd * 0.22, 0.52, 0.66)], M, 0.018))
        P.add("body", _crack("nape", [(0.0, -0.36, 0.86), (0.03, -0.46, 0.9), (-0.01, -0.54, 0.94)], M, 0.018, True))
    P.finish(arm)
    _hound_clips(arm)
    _plant(arm)
    return arm


def _hound_clips(arm):
    C = _Clips(arm)
    _hc = lambda seq: _sc([(f, 1 + (v - 1) * 0.5) for f, v in seq])      # a brasa do peito incha pouco: não pode sair pela grade
    L = HOUND_LEGS
    gallop = lambda n, amp, lift: {b: _loop(n, 1, lambda ph, off=off: (r(amp * c(ph + off)), (0, lift * max(0.0, s(ph + off)), 0))) for b, _sd, _y, off in L}
    legs = lambda seq: {b: [(f, r(fa if y < 0 else ba), (0, up, 0)) for f, fa, ba, up in seq] for b, _sd, y, _off in L}
    jaw = lambda seq: [(f, r(a), Z0) for f, a in seq]
    C.add("idle", 48, {
        "body": _loop(48, 4, lambda ph: (r(1.5 * s(ph)), (0, 0.012 * s(ph), 0))),
        "head": _loop(48, 4, lambda ph: (r(4 + 4 * s(ph), 8 * s(2 * ph + 0.4), 3 * s(ph + 1.0)), Z0)),
        "jaw": jaw([(1, 4), (12, 12), (24, 5), (36, 14), (48, 4)]),
        "tail": _loop(48, 4, lambda ph: (r(6 * s(ph), 0, 12 * s(2 * ph)), Z0)), "core": _pulse(48, 0.1, 4, 0.0, 2)}, loop=True)
    C.add("run", 12, dict(gallop(12, 34, 0.1), **{
        "root": _loop(12, 1, lambda ph: (Z0, (0, 0.05 * max(0.0, s(2 * ph)), 0))),
        "body": _loop(12, 1, lambda ph: (r(5 * s(ph + 0.6)), (0, 0.02 * s(ph), 0))),
        "head": _loop(12, 1, lambda ph: (r(-4 - 5 * s(ph + 0.6)), Z0)),
        "jaw": jaw([(1, 12), (6, 20), (12, 12)]),
        "tail": _loop(12, 1, lambda ph: (r(14 + 10 * s(ph + 2.0)), Z0)), "core": _pulse(12, 0.08, 1, 0.0, 2)}), loop=True)
    # attack (5): recolhe, dá o bote curto e fecha a mandíbula
    C.add("attack", 14, dict({
        "body": [(3, r(-5), (0, 0.01, -0.1)), (5, r(7), (0, -0.03, 0.22)), (8, r(4), (0, -0.02, 0.14)), (13, Z0, Z0)],
        "head": [(3, r(-18), Z0), (5, r(12), Z0), (8, r(6), Z0), (13, r(4), Z0)],
        "jaw": jaw([(3, 38), (5, -2), (8, 0), (11, 10), (14, 4)]),
        "tail": [(3, r(-16), Z0), (5, r(26), Z0), (12, Z0, Z0)], "core": _hc([(3, 1.2), (5, 0.9), (9, 1.05), (14, 1.0)])},
        **legs([(3, 6, 4, 0.0), (5, -12, -14, 0.0), (9, -5, -6, 0.0), (14, 0, 0, 0.0)])), 5)
    C.copy("maul", "attack", 7)

    def leap(i, end, far=0.34):       # agacha, salta esticado e pousa mordendo
        return dict({
            "root": [(i - 1, Z0, Z0), (i, r(-12), (0, 0.1, 0.06)), (i + 3, r(-4), (0, 0.42, far * 0.7)), (i + 6, r(12), (0, 0.14, far)), (i + 8, r(4), (0, 0, far * 0.6)), (end - 1, Z0, Z0)],
            "body": [(max(2, i - 4), r(6), (0, -0.08, -0.05)), (i - 1, r(9), (0, -0.14, -0.08)), (i, r(-8), Z0), (i + 6, r(8), Z0), (i + 8, r(4), (0, -0.08, 0)), (end - 1, Z0, Z0)],
            "head": [(i - 1, r(-10), Z0), (i, r(-16), Z0), (i + 6, r(14), Z0), (i + 9, r(4), Z0)],
            "jaw": jaw([(i - 1, 10), (i, 34), (i + 5, 40), (i + 6, -2), (i + 9, 6)]),
            "tail": [(i - 1, r(-20), Z0), (i + 3, r(30), Z0), (i + 8, r(-10), Z0), (end - 1, Z0, Z0)],
            "core": _hc([(i - 1, 0.85), (i, 1.3), (i + 6, 1.15), (i + 9, 1.0)])},
            **legs([(max(2, i - 4), 10, 8, 0.0), (i - 1, 18, 16, 0.0), (i, -36, 40, 0.02), (i + 3, -50, 52, 0.04), (i + 6, -30, -20, 0.02), (i + 8, 8, -8, 0.0), (end - 1, 0, 0, 0.0)]))

    C.add("atk_leap", 26, leap(12, 26), 12)
    C.add("atk_charge", 19, leap(5, 19), 5)
    C.add("pounce", 23, leap(9, 23), 9)
    C.add("slam", 22, leap(8, 22, 0.2), 8)
    # dash: o corpo esticado de quem dispara em linha
    C.add("dash", 12, dict({
        "root": [(3, r(-4), (0, 0.1, 0.25)), (9, r(-4), (0, 0.1, 0.25))], "body": [(3, r(4), Z0), (9, r(4), Z0)], "head": [(3, r(-6), Z0), (9, r(-6), Z0)],
        "jaw": jaw([(3, 26), (9, 26)]), "tail": [(3, r(28), Z0), (9, r(28), Z0)], "core": _hc([(3, 1.3), (9, 1.3), (12, 1.0)])},
        **legs([(3, -46, 48, 0.03), (9, -46, 48, 0.03), (12, 0, 0, 0.0)])))
    # shout (7): uivo de fornalha, a brasa do peito abre
    C.add("shout", 18, {
        "body": [(4, r(-10), (0, 0.02, -0.04)), (7, r(-14), (0, 0.03, -0.05)), (12, r(-9), (0, 0.02, -0.03)), (17, Z0, Z0)],
        "head": [(4, r(-30), Z0), (7, r(-44, 6), Z0), (9, r(-42, -6), Z0), (11, r(-42, 5), Z0), (14, r(-10), Z0), (17, r(4), Z0)],
        "jaw": jaw([(4, 20), (7, 42), (11, 40), (14, 12), (17, 4)]),
        "tail": [(7, r(34), Z0), (14, Z0, Z0)], "core": _hc([(4, 1.15), (7, 1.5), (11, 1.4), (17, 1.0)])}, 7)
    C.same("roar", "shout")
    C.add("brace", 14, dict({"body": [(6, r(6), (0, -0.07, -0.05)), (10, r(5), (0, -0.06, -0.04))], "head": [(6, r(14), Z0), (10, r(12), Z0)],
                             "jaw": jaw([(6, 16), (10, 14), (14, 4)]), "core": _hc([(6, 0.8), (10, 0.85), (14, 1.0)])},
                            **legs([(6, 10, -8, 0.0), (10, 8, -6, 0.0), (14, 0, 0, 0.0)])), 6)
    C.add("hit", 10, {"body": [(2, r(-6, 0, 6), (0, 0.02, -0.09)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
                      "head": [(2, r(-18, 0, 12), Z0), (6, r(8), Z0), (9, r(4), Z0)], "jaw": jaw([(2, 30), (7, 4)]),
                      "tail": [(2, r(-24), Z0), (8, Z0, Z0)], "core": _hc([(2, 0.75), (5, 1.15), (9, 1.0)])})
    # die: as patas cedem, tomba de lado e a brasa apaga
    C.add("die", 26, dict({
        "root": [(5, r(4), Z0), (10, r(0, 0, 20), (0, -0.05, 0)), (15, r(0, 0, 82), Z0), (17, r(0, 0, 76), Z0), (19, r(0, 0, 82), Z0)],
        "body": [(5, r(6), (0, -0.05, 0)), (10, r(2), Z0)], "head": [(5, r(-24), Z0), (10, r(10), Z0), (15, r(16, 0, -16), Z0), (19, r(12, 0, -12), Z0)],
        "jaw": jaw([(5, 36), (10, 12), (15, 28)]), "tail": [(10, r(-24), Z0), (16, r(-40), Z0)],
        "core": _hc([(5, 1.3), (9, 1.4), (13, 0.5), (17, 0.15)])},
        **legs([(5, 14, -10, 0.0), (10, -10, 12, 0.0), (15, 22, -18, 0.0), (19, 16, -12, 0.0)])))


# ---------------------------------------------------------------------------
# Rubro Bruto
# ---------------------------------------------------------------------------
BRUTE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0.3, 0.85), "root"),
    "core": _up((0, -0.3, 0.98), "body"),           # a porta da fornalha na barriga
    "head": _up((0, -0.5, 1.3), "body"),
    "jaw": _up((0, -0.62, 1.22), "head"),
    "stack": _up((0, 0.36, 1.9), "body"),           # a brasa na boca das chaminés
    "arm_r": _up((0.56, -0.2, 1.4), "body"),
    "fore_r": _up((0.72, -0.42, 0.78), "arm_r"),
    "arm_l": _up((-0.56, -0.2, 1.4), "body"),
    "fore_l": _up((-0.72, -0.42, 0.78), "arm_l"),
    "leg_r": _up((0.3, 0.32, 0.8), "root"),
    "leg_l": _up((-0.3, 0.32, 0.8), "root"),
}
BRUTE_STACKS = ((-0.22, 0.26, 1.58, 0.58, 0.115), (0.2, 0.34, 1.52, 0.44, 0.1), (0.0, 0.52, 1.36, 0.36, 0.09))      # (x, y, z da base, altura, raio)


def red_brute(cid="mob_red_brute", grade=1):
    arm = mk.lp.make_armature("rig_" + cid, BRUTE_BONES)
    M = _mats(cid, grade)
    P = _Parts(cid)
    # tronco curvado: peito enorme para a frente, barriga com a porta da fornalha, placas na corcunda
    P.add("body", mk.blob("chest", 1.0, (0, -0.12, 1.3), M["iron"], (0.58, 0.46, 0.46), 2),
          mk.blob("belly", 1.0, (0, 0.12, 0.95), M["iron_d"], (0.42, 0.38, 0.36), 2),
          mk.blob("pelvis", 1.0, (0, 0.3, 0.78), M["iron"], (0.36, 0.3, 0.24), 2),
          _plate("hump0", (0, 0.12, 1.5), (0.5, 0.4, 0.3), M["iron_l"]), _plate("hump1", (0, -0.24, 1.62), (0.43, 0.3, 0.2), M["iron_l"]),
          ck.box("door", (0.42, 0.08, 0.32), (0, -0.25, 0.98), M["bronze"], 0.02), ck.box("door_in", (0.33, 0.08, 0.23), (0, -0.262, 0.98), M["ink"]),
          _crack("pec_r", [(0.34, -0.47, 1.44), (0.2, -0.55, 1.33), (0.27, -0.5, 1.17)], M, 0.024),
          _crack("pec_l", [(-0.12, -0.56, 1.5), (-0.26, -0.53, 1.36), (-0.2, -0.53, 1.22), (-0.32, -0.44, 1.12)], M, 0.024))
    for k, x in enumerate((-0.1, 0.0, 0.1)):
        P.add("body", ck.tube("bar%d" % k, (x, -0.305, 0.86), (x, -0.305, 1.1), 0.02, 0.02, M["iron_d"], 5))
    P.add("core", ck.box("fire", (0.31, 0.05, 0.21), (0, -0.285, 0.98), M["ember"]), mk.blob("fire1", 1.0, (0.04, -0.29, 0.95), M["ember_l"], (0.09, 0.03, 0.06), 1))
    # chaminés nas costas, tortas para trás; a brasa de cada boca fica no osso `stack`
    stacks = BRUTE_STACKS + (((0.02, 0.2, 1.66, 0.72, 0.125),) if grade == 2 else ())
    for k, (x, y, z, h, rr) in enumerate(stacks):
        d = V((0.12 * (1 if x > 0 else -1 if x < 0 else 0), 0.3, 1)).normalized()
        b0, b1 = V((x, y, z - 0.2)), V((x, y, z)) + d * h
        P.add("body", _flat(ck.tube("stack%d" % k, b0, b1, rr * 1.12, rr, M["iron_d"], 7)), ck.tube("rim%d" % k, b1 - d * 0.07, b1 + d * 0.012, rr * 1.2, rr * 1.2, M["bronze"], 7),
              ck.tube("soot%d" % k, b1, b1 + d * 0.016, rr * 0.86, rr * 0.86, M["ink"], 7))
        P.add("stack", mk.blob("coal%d" % k, 1.0, b1 + d * 0.02, M["ember" if k % 2 == 0 else "ember_l"], (rr * 0.74, rr * 0.74, 0.04), 1))
    # cabeça pequena e baixa entre os ombros, sobrancelha de placa, chifres em arco por cima
    P.add("head", mk.blob("skull", 1.0, (0, -0.6, 1.32), M["iron_l"], (0.2, 0.23, 0.19), 2), _plate("brow", (0, -0.7, 1.42), (0.215, 0.14, 0.08), M["iron_d"]),
          mk.blob("snout", 1.0, (0, -0.8, 1.3), M["iron"], (0.12, 0.08, 0.08), 1))
    for sd in (1, -1):
        hk = 1.0 if grade == 1 else 1.12
        P.add("head", mk.blob("eye%d" % sd, 1.0, (sd * 0.1, -0.805, 1.375), M["ember_l"], (0.042, 0.02, 0.022), 1),
              _vine("horn%d" % sd, [(sd * 0.17, -0.55, 1.46), (sd * 0.5 * hk, -0.5, 1.72), (sd * 0.52 * hk, -0.74, 2.0 * (1 + (hk - 1) * 0.5)), (sd * 0.26, -0.96, 2.06 * (1 + (hk - 1) * 0.5))],
                    0.095, 0.02, M["horn"], 6, 3),
              _ring("hornband%d" % sd, (sd * 0.2, -0.545, 1.49), 0.1, 0.022, M["iron_d"], 8, 4, ((0, 1, 0), (-sd * 0.7, 0, 0.7))))
        if grade == 2:
            P.add("head", mk.blob("horntip%d" % sd, 0.035, (sd * 0.26, -0.96, 2.06 * 1.06), M["ember"], (1, 1, 1), 1),
                  mk.cone("spur%d" % sd, (sd * 0.16, -0.72, 1.46), (sd * 0.22, -0.9, 1.62), 0.045, M["horn_d"], 5))
    P.add("jaw", mk.blob("jaw", 1.0, (0, -0.7, 1.21), M["iron_d"], (0.17, 0.16, 0.085), 2),
          mk.cone("tusk_r", (0.11, -0.8, 1.22), (0.13, -0.85, 1.37), 0.04, M["horn"], 5), mk.cone("tusk_l", (-0.11, -0.8, 1.22), (-0.13, -0.85, 1.37), 0.04, M["horn"], 5),
          mk.blob("maw", 1.0, (0, -0.72, 1.265), M["ember"], (0.1, 0.1, 0.02), 1))
    # braços até o chão: ombro de bola, cotovelo com o aro de brasa, antebraço que engrossa, punho de marreta
    for sd, n in ((1, "r"), (-1, "l")):
        S, E, W = V((sd * 0.56, -0.2, 1.4)), V((sd * 0.72, -0.42, 0.78)), V((sd * 0.74, -0.62, 0.27))
        P.add("arm_" + n, mk.blob("sh_" + n, 0.25, S + V((sd * 0.02, 0, 0.03)), M["iron_l"], (1, 1, 0.95), 2), ck.tube("up_" + n, S, E, 0.17, 0.14, M["iron"], 8))
        P.add("fore_" + n, mk.blob("el_" + n, 0.165, E, M["iron_d"], (1, 1, 1), 2), ck.tube("glow_" + n, E.lerp(W, 0.12), E.lerp(W, 0.2), 0.172, 0.172, M["ember"], 8),
              _flat(ck.tube("fo_" + n, E.lerp(W, 0.17), W, 0.15, 0.22, M["iron"], 8)),
              mk.blob("fist_" + n, 1.0, V((sd * 0.74, -0.67, 0.21)), M["iron_d"], (0.22, 0.25, 0.19), 2))
        for k in (-1, 0, 1):
            P.add("fore_" + n, mk.blob("kn_%s%d" % (n, k), 0.06, (sd * 0.74 + k * 0.12, -0.9, 0.2), M["iron_l"], (1, 1, 1), 1))
        H, K, A = V((sd * 0.3, 0.32, 0.8)), V((sd * 0.34, 0.2, 0.42)), V((sd * 0.34, 0.28, 0.13))
        P.add("leg_" + n, ck.tube("th_" + n, H, K, 0.2, 0.15, M["iron"], 8), mk.blob("knee_" + n, 0.15, K, M["iron_d"], (1, 1, 1), 1),
              mk.blob("kg_" + n, 0.05, K + V((sd * 0.1, -0.09, 0.0)), M["ember"], (1, 1, 1), 1),
              ck.tube("shin_" + n, K, A, 0.14, 0.16, M["iron_d"], 7), _dome("foot_" + n, (sd * 0.34, 0.2, 0.0), (0.19, 0.27, 0.15), M["iron"], 2, 0.0))
        if grade == 2:        # Ungido: ombreira de bronze com cravos de chifre, placa de latão nos nós dos dedos, mais rachaduras
            P.add("arm_" + n, _plate("pauldron_" + n, S + V((sd * 0.03, 0, 0.14)), (0.31, 0.31, 0.2), M["bronze"]),
                  mk.cone("ps0_" + n, S + V((sd * 0.12, -0.08, 0.28)), S + V((sd * 0.3, -0.12, 0.56)), 0.07, M["horn"], 5),
                  mk.cone("ps1_" + n, S + V((sd * 0.1, 0.12, 0.26)), S + V((sd * 0.26, 0.2, 0.48)), 0.06, M["horn_d"], 5),
                  _crack("armc_" + n, [S.lerp(E, 0.35) + V((sd * 0.15, -0.06, 0)), S.lerp(E, 0.6) + V((sd * 0.14, -0.1, 0)), S.lerp(E, 0.85) + V((sd * 0.1, -0.12, 0))], M, 0.022))
            P.add("fore_" + n, ck.box("plate_" + n, (0.4, 0.07, 0.2), (sd * 0.74, -0.925, 0.23), M["brass"], 0.02))
    if grade == 2:
        P.add("body", _crack("belly_r", [(0.26, -0.2, 1.08), (0.36, -0.1, 0.94), (0.3, -0.06, 0.8)], M, 0.022),
              _crack("belly_l", [(-0.28, -0.18, 1.1), (-0.38, -0.06, 0.98)], M, 0.022))
    P.finish(arm)
    _brute_clips(arm)
    _plant(arm)
    return arm


def _brute_clips(arm):
    C = _Clips(arm)
    _st = lambda seq: _sc([(f, 1 + (v - 1) * 0.3) for f, v in seq])      # a brasa das chaminés incha pouco: longe do pivô, escala grande a fazia voar

    def arms(seq, fore=None):          # seq = [(quadro, direito, esquerdo, abre)]: graus para a FRENTE (o punho sobe pela frente)
        k = {"arm_r": [(f, r(-a, 0, -o), Z0) for f, a, _b, o in seq], "arm_l": [(f, r(-b, 0, o), Z0) for f, _a, b, o in seq]}
        if fore:
            k["fore_r"] = [(f, r(-a), Z0) for f, a, _b in fore]
            k["fore_l"] = [(f, r(-b), Z0) for f, _a, b in fore]
        return k

    legs = lambda seq: {"leg_r": [(f, r(a), (0, up, 0)) for f, a, _b, up in seq], "leg_l": [(f, r(b), (0, up, 0)) for f, _a, b, up in seq]}
    jaw = lambda seq: [(f, r(a), Z0) for f, a in seq]
    C.add("idle", 56, {
        "body": _loop(56, 4, lambda ph: (r(1.5 * s(ph)), (0, 0.015 * s(ph), 0))),
        "head": _loop(56, 4, lambda ph: (r(3 * s(ph + 0.5), 7 * s(2 * ph)), Z0)),
        "jaw": jaw([(1, 3), (14, 10), (28, 3), (42, 12), (56, 3)]),
        "arm_r": _loop(56, 4, lambda ph: (r(-1.5 * s(ph)), Z0)), "arm_l": _loop(56, 4, lambda ph: (r(-1.5 * s(ph)), Z0)),
        "core": _pulse(56, 0.08, 4, 0.0, 2), "stack": _pulse(56, 0.16, 4, 0.8, 3)}, loop=True)
    # corrida de nós dos dedos: braço e perna em diagonal, o tronco balança
    C.add("run", 16, {
        "root": _loop(16, 1, lambda ph: (Z0, (0, 0.05 * abs(s(ph)), 0))),
        "body": _loop(16, 1, lambda ph: (r(4 + 3 * s(2 * ph), 0, 4 * s(ph)), Z0)),
        "head": _loop(16, 1, lambda ph: (r(-4 - 3 * s(2 * ph), 0, -3 * s(ph)), Z0)),
        "arm_r": _loop(16, 1, lambda ph: (r(-6 - 22 * c(ph)), (0, 0.07 * max(0.0, -s(ph)), 0))),
        "arm_l": _loop(16, 1, lambda ph: (r(-6 + 22 * c(ph)), (0, 0.07 * max(0.0, s(ph)), 0))),
        "fore_r": _loop(16, 1, lambda ph: (r(-10 * max(0.0, -s(ph))), Z0)), "fore_l": _loop(16, 1, lambda ph: (r(-10 * max(0.0, s(ph))), Z0)),
        "leg_r": _loop(16, 1, lambda ph: (r(-24 * c(ph)), (0, 0.08 * max(0.0, s(ph)), 0))),
        "leg_l": _loop(16, 1, lambda ph: (r(24 * c(ph)), (0, 0.08 * max(0.0, -s(ph)), 0))),
        "core": _pulse(16, 0.06, 1, 0.0, 2), "stack": _pulse(16, 0.2, 1, 0.0, 2)}, loop=True)

    def punch(i, end):                 # o punho direito sobe atrás e desce de marreta
        return dict({
            "body": [(i - 2, r(-10, -8), (0, 0.02, -0.06)), (i, r(12, 8), (0, -0.04, 0.12)), (i + 3, r(8, 6), (0, -0.03, 0.08)), (end - 1, Z0, Z0)],
            "head": [(i - 2, r(-8), Z0), (i, r(8), Z0), (end - 1, Z0, Z0)], "jaw": jaw([(i - 2, 16), (i, 2), (i + 5, 8), (end, 3)]),
            "core": _sc([(i - 2, 1.15), (i, 0.9), (i + 4, 1.05), (end, 1.0)]), "stack": _st([(i - 2, 0.8), (i, 1.6), (i + 4, 1.2), (end, 1.0)])},
            **dict(arms([(i - 2, 96, -8, 6), (i, 18, -4, 0), (i + 3, 14, -3, 0), (end - 1, 0, 0, 0)], [(i - 2, 40, 0), (i, -4, 0), (end - 1, 0, 0)]),
                   **legs([(i - 2, 4, -4, 0.0), (i, -8, 6, 0.0), (end - 1, 0, 0, 0.0)])))

    C.add("attack", 15, punch(5, 15), 5)
    C.add("maul", 17, punch(7, 17), 7)

    def slam(i, end):                  # os dois punhos por cima da cabeça e no chão
        return dict({
            "body": [(max(2, i - 5), r(-8), (0, 0.02, -0.04)), (i - 2, r(-22), (0, 0.06, -0.08)), (i, r(16), (0, -0.07, 0.1)), (i + 4, r(12), (0, -0.05, 0.08)), (end - 1, Z0, Z0)],
            "head": [(i - 2, r(-16), Z0), (i, r(12), Z0), (end - 1, Z0, Z0)], "jaw": jaw([(i - 2, 24), (i, 0), (i + 5, 10), (end, 3)]),
            "core": _sc([(i - 2, 1.25), (i, 0.85), (i + 4, 1.05), (end, 1.0)]), "stack": _st([(i - 2, 0.7), (i, 1.9), (i + 5, 1.3), (end, 1.0)])},
            **arms([(max(2, i - 5), 40, 40, 4), (i - 2, 118, 118, 8), (i, 20, 20, 0), (i + 4, 16, 16, 0), (end - 1, 0, 0, 0)],
                   [(i - 2, 34, 34), (i, -6, -6), (end - 1, 0, 0)]))

    C.add("slam", 22, slam(8, 22), 8)
    # atk_sweep (8): o braço direito varre de fora para dentro, rente ao chão
    C.add("atk_sweep", 20, dict({
        "body": [(4, r(4, -24), (0, -0.02, -0.03)), (6, r(6, -30), (0, -0.03, -0.03)), (8, r(8, 22), (0, -0.04, 0.08)), (11, r(6, 34), (0, -0.03, 0.06)), (19, Z0, Z0)],
        "head": [(6, r(0, 16), Z0), (8, r(4, -10), Z0), (19, Z0, Z0)], "jaw": jaw([(6, 18), (8, 4), (19, 3)]),
        "arm_r": [(4, r(-20, 0, -40), Z0), (6, r(-26, 0, -62), Z0), (8, r(-46, 0, -10), Z0), (11, r(-40, 0, 26), Z0), (19, Z0, Z0)],
        "fore_r": [(6, r(-14), Z0), (8, r(-30), Z0), (11, r(-24), Z0), (19, Z0, Z0)],
        "arm_l": [(6, r(8, 0, 6), Z0), (8, r(10), Z0), (19, Z0, Z0)],
        "core": _sc([(6, 1.2), (8, 0.9), (12, 1.05), (20, 1.0)]), "stack": _st([(6, 0.8), (8, 1.7), (12, 1.2), (20, 1.0)])}), 8)

    def charge(i, end):                # baixa os chifres, escarva e arranca
        return dict({
            "root": [(i, Z0, Z0), (i + 3, Z0, (0, 0.04, 0.3)), (i + 7, Z0, (0, 0.0, 0.42)), (i + 11, Z0, (0, 0, 0.14)), (end - 1, Z0, Z0)],
            "body": [(max(2, i - 3), r(8), (0, -0.05, -0.1)), (i, r(20), (0, -0.08, 0.06)), (i + 7, r(22), (0, -0.08, 0.08)), (i + 10, r(-6), (0, 0.02, 0)), (end - 1, Z0, Z0)],
            "head": [(max(2, i - 3), r(16), Z0), (i, r(30), Z0), (i + 7, r(30), Z0), (i + 10, r(-18), Z0), (end - 1, Z0, Z0)],
            "jaw": jaw([(i, 4), (i + 7, 6), (i + 10, 26), (end - 1, 3)]),
            "core": _sc([(i, 1.3), (i + 7, 1.3), (end - 1, 1.0)]), "stack": _st([(max(2, i - 3), 0.7), (i, 2.0), (i + 7, 1.8), (end - 1, 1.0)])},
            **dict(arms([(max(2, i - 3), 10, 10, 4), (i, -30, 34, 0), (i + 3, 34, -30, 0), (i + 7, -30, 34, 0), (i + 10, 6, 6, 8), (end - 1, 0, 0, 0)]),
                   **legs([(max(2, i - 3), 6, 6, 0.0), (i, 26, -26, 0.03), (i + 3, -26, 26, 0.05), (i + 7, 26, -26, 0.03), (i + 10, -6, -6, 0.0), (end - 1, 0, 0, 0.0)])))

    C.add("atk_charge", 20, charge(5, 20), 5)
    C.add("atk_leap", 27, charge(12, 27), 12)
    C.add("pounce", 24, charge(9, 24), 9)
    C.add("dash", 12, dict({
        "root": [(3, Z0, (0, 0.03, 0.3)), (9, Z0, (0, 0.03, 0.3))], "body": [(3, r(22), (0, -0.08, 0)), (9, r(22), (0, -0.08, 0))],
        "head": [(3, r(30), Z0), (9, r(30), Z0)], "stack": _st([(3, 2.0), (9, 1.8), (12, 1.0)]), "core": _sc([(3, 1.3), (9, 1.3), (12, 1.0)])},
        **dict(arms([(3, 30, -30, 0), (6, -30, 30, 0), (9, 30, -30, 0), (12, 0, 0, 0)]), **legs([(3, -24, 24, 0.04), (6, 24, -24, 0.04), (9, -24, 24, 0.04), (12, 0, 0, 0.0)]))))
    # shout (7): ergue o peito, abre os braços e as chaminés cospem
    C.add("shout", 20, dict({
        "body": [(4, r(-14), (0, 0.04, -0.04)), (7, r(-20), (0, 0.06, -0.06)), (13, r(-16), (0, 0.05, -0.05)), (19, Z0, Z0)],
        "head": [(4, r(-18), Z0), (7, r(-28, 8), Z0), (9, r(-26, -8), Z0), (11, r(-26, 6), Z0), (14, r(-10), Z0), (19, Z0, Z0)],
        "jaw": jaw([(4, 18), (7, 40), (12, 36), (15, 12), (19, 3)]),
        "core": _sc([(4, 1.15), (7, 1.45), (12, 1.3), (19, 1.0)]), "stack": _st([(4, 1.2), (7, 2.4), (10, 1.8), (13, 2.2), (19, 1.0)])},
        **arms([(4, 20, 20, 16), (7, 34, 34, 40), (13, 30, 30, 36), (19, 0, 0, 0)], [(7, 20, 20), (13, 16, 16), (19, 0, 0)])), 7)
    C.same("roar", "shout")
    C.add("brace", 14, dict({"body": [(6, r(10), (0, -0.08, 0)), (10, r(8), (0, -0.07, 0))], "head": [(6, r(16), Z0), (10, r(14), Z0)],
                             "core": _sc([(6, 0.8), (10, 0.85), (14, 1.0)])},
                            **arms([(6, 26, 26, -14), (10, 24, 24, -12), (14, 0, 0, 0)], [(6, 30, 30), (10, 28, 28), (14, 0, 0)])), 6)
    C.add("hit", 10, dict({"body": [(2, r(-8, 0, 5), (0, 0.02, -0.08)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
                           "head": [(2, r(-16, 0, 8), Z0), (6, r(5), Z0), (9, Z0, Z0)], "jaw": jaw([(2, 26), (7, 3)]),
                           "core": _sc([(2, 0.75), (5, 1.15), (9, 1.0)]), "stack": _st([(2, 1.8), (6, 1.0)])},
                          **arms([(2, 12, 12, 10), (6, -3, -3, 0), (9, 0, 0, 0)])))
    # die: os joelhos cedem, cai de frente sobre os punhos e a fornalha apaga
    C.add("die", 28, dict({
        "root": [(5, r(-4), Z0), (11, r(10), (0, -0.14, 0.05)), (17, r(40), (0, -0.36, 0.2)), (20, r(37), (0, -0.35, 0.2)), (23, r(40), (0, -0.36, 0.2))],
        "body": [(5, r(-10), (0, 0.03, 0)), (11, r(8), Z0), (17, r(22), (0, -0.06, 0))],
        "head": [(5, r(-18), Z0), (11, r(12), Z0), (17, r(26, 0, 14), Z0)], "jaw": jaw([(5, 34), (11, 10), (17, 24)]),
        "core": _sc([(5, 1.3), (10, 1.4), (15, 0.5), (19, 0.12)]), "stack": _st([(5, 2.2), (10, 1.6), (15, 0.5), (19, 0.1)])},
        **dict(arms([(5, 20, 20, 14), (11, 40, 34, 20), (17, 78, 70, 34), (21, 74, 66, 32), (24, 78, 70, 34)], [(11, 20, 16), (17, 34, 30)]),
               **legs([(5, 6, 6, 0.0), (11, -20, -16, 0.0), (17, -44, -40, 0.0)]))))


# ---------------------------------------------------------------------------
# Fundido
# ---------------------------------------------------------------------------
MOLT_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.72), "root"),
    "core": _up((0, -0.42, 0.95), "body"),          # a grade do peito
    "head": _up((0, 0, 1.5), "body"),               # o cadinho: gira nos munhões (despeja para a frente)
    "slag": _up((0, 0, 1.66), "head"),              # a escória acesa dentro dele
    "arm_r": _up((0.44, 0, 1.2), "body"),
    "fore_r": _up((0.6, -0.04, 0.82), "arm_r"),     # a concha de fundição
    "arm_l": _up((-0.44, 0, 1.2), "body"),
    "fore_l": _up((-0.6, -0.04, 0.82), "arm_l"),    # a tenaz
    "leg_r": _up((0.2, 0, 0.62), "root"),
    "leg_l": _up((-0.2, 0, 0.62), "root"),
}


def molten(cid="mob_molten", grade=1):
    arm = mk.lp.make_armature("rig_" + cid, MOLT_BONES)
    M = _mats(cid, grade)
    P = _Parts(cid)
    # tronco: barril de bronze rebitado com duas cintas de latão, grade de respiro, forquilha que segura o cadinho
    P.add("body", _flat(_lathe("barrel", [(0.3, 0.6), (0.4, 0.75), (0.43, 1.0), (0.38, 1.22), (0.26, 1.28)], M["bronze"], 10)),
          _ring("band0", (0, 0, 0.8), 0.415, 0.03, M["brass"], 10, 4), _ring("band1", (0, 0, 1.12), 0.415, 0.03, M["brass"], 10, 4),
          mk.blob("pelvis", 1.0, (0, 0, 0.6), M["iron"], (0.3, 0.26, 0.16), 2),
          ck.box("vent", (0.3, 0.06, 0.26), (0, -0.4, 0.95), M["brass"], 0.02), ck.box("vent_in", (0.23, 0.06, 0.19), (0, -0.412, 0.95), M["ink"]),
          _drop("mark", (0, -0.43, 1.17), 0.045, M["brass_p"], 0.5),
          _rivets("rv", [(c(a) * 0.435, s(a) * 0.435, 1.12) for a in (0.5, 1.2, 1.94, 2.64, 3.64, 4.34, 5.08, 5.78)], 0.024, M["bronze_d"]))
    for k, z in enumerate((0.89, 0.95, 1.01)):
        P.add("body", ck.tube("bar%d" % k, (-0.12, -0.446, z), (0.12, -0.446, z), 0.014, 0.014, M["iron_d"], 5))
    P.add("core", ck.box("fire", (0.21, 0.04, 0.17), (0, -0.428, 0.95), M["ember"]))
    for sd in (1, -1):
        P.add("body", ck.tube("yoke%d" % sd, (sd * 0.36, 0, 1.2), (sd * 0.41, 0, 1.52), 0.065, 0.055, M["iron"], 6),
              mk.blob("trun%d" % sd, 0.08, (sd * 0.42, 0, 1.5), M["iron_l"], (0.7, 1, 1), 1), mk.blob("hub%d" % sd, 0.15, (sd * 0.44, 0, 1.2), M["bronze_d"], (1, 1, 1), 2))
    # o cadinho: copo grosso com bico de despejo, munhões, fuligem e um fio de brasa escorrido pelo bico
    P.add("head", _lathe("crucible", [(0.17, 1.3), (0.25, 1.36), (0.33, 1.62), (0.36, 1.75), (0.3, 1.75), (0.28, 1.62), (0.2, 1.5)], M["bronze_d"], 10),
          _ring("lip", (0, 0, 1.75), 0.335, 0.036, M["brass"], 10, 4), _ring("belt", (0, 0, 1.5), 0.3, 0.03, M["iron"], 10, 4),
          _flat(ck.blade("spout", (0, -0.28, 1.72), (0, -0.52, 1.77), 0.2, 0.05, M["bronze_d"], (1, 0, 0), 0.3)),
          ck.tube("pin", (-0.4, 0, 1.5), (0.4, 0, 1.5), 0.04, 0.04, M["iron"], 6),
          _crack("drip", [(0, -0.4, 1.74), (0.015, -0.335, 1.6), (0, -0.27, 1.42)], M, 0.022))
    P.add("slag", _dome("slag0", (0, 0, 1.66), (0.285, 0.285, 0.05), M["ember"], 2, 0.0),
          mk.blob("bub0", 0.06, (0.09, -0.06, 1.7), M["ember_l"], (1, 1, 0.6), 1), mk.blob("bub1", 0.045, (-0.1, 0.08, 1.7), M["ember_l"], (1, 1, 0.6), 1))
    # braços: direito = concha de fundição (arremessa a escória); esquerdo = tenaz
    for sd, n in ((1, "r"), (-1, "l")):
        S, E, W = V((sd * 0.44, 0, 1.2)), V((sd * 0.6, -0.04, 0.82)), V((sd * 0.64, -0.12, 0.5))
        P.add("arm_" + n, ck.tube("up_" + n, S, E, 0.11, 0.09, M["bronze"], 7))
        P.add("fore_" + n, mk.blob("el_" + n, 0.11, E, M["iron"], (1, 1, 1), 1), ck.tube("glow_" + n, E.lerp(W, 0.14), E.lerp(W, 0.24), 0.105, 0.105, M["ember"], 7),
              ck.tube("fo_" + n, E.lerp(W, 0.2), W, 0.085, 0.095, M["bronze_d"], 7), _ring("cuff_" + n, W, 0.095, 0.022, M["brass"], 8, 4))
        if sd > 0:
            cup = V((0.66, -0.66, 0.4))
            P.add("fore_r", ck.tube("ladle_rod", W, cup + V((0, 0.12, 0.04)), 0.035, 0.03, M["iron"], 6),
                  _lathe("ladle", [(0.06, -0.07), (0.13, -0.01), (0.15, 0.08), (0.12, 0.08), (0.1, 0.02)], M["iron_l"], 8, cup),
                  mk.blob("ladle_slag", 1.0, cup + V((0, 0, 0.05)), M["ember"], (0.105, 0.105, 0.035), 1))
        else:
            for k, dx in enumerate((-0.09, 0.09)):
                P.add("fore_l", _vine("tong%d" % k, [W, W + V((dx, -0.18, -0.06)), W + V((dx * 1.1, -0.36, -0.1)), W + V((dx * 0.25, -0.5, -0.11))], 0.042, 0.02, M["iron"], 5, 3))
            P.add("fore_l", mk.blob("tong_pin", 0.05, W + V((0, -0.05, -0.02)), M["iron_l"], (1, 1, 1), 1))
        H, A = V((sd * 0.2, 0, 0.62)), V((sd * 0.24, 0, 0.14))
        P.add("leg_" + n, _flat(ck.tube("leg_" + n, H, A, 0.13, 0.17, M["bronze"], 7)), _ring("knee_" + n, H.lerp(A, 0.45), 0.155, 0.024, M["brass"], 8, 4),
              mk.blob("kg_" + n, 0.04, H.lerp(A, 0.45) + V((sd * 0.02, -0.15, 0.03)), M["ember"], (1, 1, 1), 1),
              _dome("foot_" + n, (sd * 0.24, -0.04, 0.0), (0.2, 0.26, 0.15), M["iron"], 2, 0.0))
        if grade == 2:        # Ungido: placa de latão no ombro, escória que vaza pela borda
            P.add("arm_" + n, _plate("pauldron_" + n, S + V((sd * 0.05, 0, 0.08)), (0.2, 0.22, 0.15), M["brass"]),
                  _rivets("prv_" + n, [S + V((sd * 0.2, -0.12, 0.12)), S + V((sd * 0.2, 0.12, 0.12))], 0.025, M["bronze_d"]))
            P.add("head", _crack("over_" + n, [(sd * 0.36, 0.1, 1.76), (sd * 0.35, 0.12, 1.62), (sd * 0.3, 0.14, 1.46)], M, 0.026, sd > 0))
    if grade == 2:            # coroa de lâminas quebradas na borda do cadinho (atrás e dos lados: a frente é do bico) e canos nas costas
        for i, (a, h) in enumerate(((0.35, 0.3), (1.05, 0.42), (1.57, 0.34), (2.1, 0.46), (2.8, 0.28))):
            d = V((c(a), s(a), 0))
            P.add("head", _shard("crown%d" % i, d * 0.35 + V((0, 0, 1.7)), V((d.x * 0.25, d.y * 0.25, 1)), V((-d.y, d.x, 0)), h, 0.15, 0.035, M["iron_l" if i % 2 == 0 else "brass"], i))
        for sd in (1, -1):
            P.add("body", _vine("pipe%d" % sd, [(sd * 0.16, 0.4, 0.8), (sd * 0.2, 0.52, 1.0), (sd * 0.18, 0.46, 1.24), (sd * 0.14, 0.3, 1.32)], 0.05, 0.045, M["iron"], 6, 3))
        P.add("body", _crack("seam", [(0.2, -0.36, 0.72), (0.3, -0.3, 0.84), (0.24, -0.36, 1.02)], M, 0.02))
    P.finish(arm)
    _molten_clips(arm)
    _plant(arm)
    return arm


def _molten_clips(arm):
    C = _Clips(arm)

    def arms(seq, fore=None):
        k = {"arm_r": [(f, r(-a, 0, -o), Z0) for f, a, _b, o in seq], "arm_l": [(f, r(-b, 0, o), Z0) for f, _a, b, o in seq]}
        if fore:
            k["fore_r"] = [(f, r(-a), Z0) for f, a, _b in fore]
            k["fore_l"] = [(f, r(-b), Z0) for f, _a, b in fore]
        return k

    legs = lambda seq: {"leg_r": [(f, r(a), (0, up, 0)) for f, a, _b, up in seq], "leg_l": [(f, r(b), (0, up, 0)) for f, _a, b, up in seq]}
    C.add("idle", 48, {
        "body": _loop(48, 4, lambda ph: (r(1.2 * s(ph), 0, 1.0 * s(ph + 1.0)), (0, 0.01 * s(ph), 0))),
        "head": _loop(48, 4, lambda ph: (r(4 * s(ph + 0.6)), Z0)),
        "arm_r": _loop(48, 4, lambda ph: (r(-3 - 2 * s(ph)), Z0)), "arm_l": _loop(48, 4, lambda ph: (r(-3 + 2 * s(ph)), Z0)),
        "slag": _pulse(48, 0.06, 4, 0.0, 3), "core": _pulse(48, 0.1, 4, 0.5, 2)}, loop=True)
    # anda bamboleando: a escória balança dentro do cadinho
    C.add("run", 16, {
        "root": _loop(16, 1, lambda ph: (Z0, (0, 0.03 * abs(s(ph)), 0))),
        "body": _loop(16, 1, lambda ph: (r(4, 0, 5 * s(ph)), Z0)),
        "head": _loop(16, 1, lambda ph: (r(5 * s(2 * ph), 0, -4 * s(ph)), Z0)),
        "arm_r": _loop(16, 1, lambda ph: (r(-6 + 16 * c(ph)), Z0)), "arm_l": _loop(16, 1, lambda ph: (r(-6 - 16 * c(ph)), Z0)),
        "leg_r": _loop(16, 1, lambda ph: (r(-22 * c(ph)), (0, 0.07 * max(0.0, s(ph)), 0))),
        "leg_l": _loop(16, 1, lambda ph: (r(22 * c(ph)), (0, 0.07 * max(0.0, -s(ph)), 0))),
        "slag": _pulse(16, 0.07, 1, 0.0, 2), "core": _pulse(16, 0.07, 1, 0.0, 2)}, loop=True)

    def swing(i, end):                 # attack: a concha vem de trás e bate de lado
        return dict({
            "body": [(i - 2, r(-4, -22), Z0), (i, r(6, 24), (0, -0.02, 0.08)), (i + 3, r(4, 30), (0, -0.01, 0.05)), (end - 1, Z0, Z0)],
            "head": [(i - 2, r(-6), Z0), (i, r(8), Z0), (end - 1, Z0, Z0)],
            "slag": _sc([(i - 2, 1.1), (i, 0.92), (i + 4, 1.05), (end, 1.0)]), "core": _sc([(i - 2, 1.2), (i, 0.9), (end, 1.0)])},
            **arms([(i - 2, -30, 6, 30), (i, 62, 0, 6), (i + 3, 54, 0, -6), (end - 1, 0, 0, 0)], [(i - 2, 10, 0), (i, 40, 0), (i + 3, 34, 0), (end - 1, 0, 0)]))

    C.add("attack", 15, swing(5, 15), 5)
    C.add("maul", 17, swing(7, 17), 7)
    C.add("pounce", 19, swing(9, 19), 9)
    # atk_throw (7): mergulha a concha no cadinho (lá em cima) e arremessa a escória
    C.add("atk_throw", 20, dict({
        "body": [(3, r(-6, -10), Z0), (5, r(-8, -14), (0, 0.01, -0.03)), (7, r(10, 16), (0, -0.02, 0.07)), (10, r(6, 20), (0, -0.01, 0.04)), (19, Z0, Z0)],
        "head": [(3, r(-8), Z0), (5, r(-10), Z0), (7, r(6), Z0), (19, Z0, Z0)],
        "slag": _sc([(3, 1.2), (5, 0.85), (7, 1.1), (12, 1.0)]), "core": _sc([(5, 1.25), (7, 0.9), (12, 1.0)])},
        **arms([(3, 120, 0, 10), (5, 150, 4, 4), (7, 70, 0, 0), (10, 30, 0, -8), (19, 0, 0, 0)], [(3, 60, 0), (5, 70, 0), (7, 10, 0), (10, 0, 0), (19, 0, 0)])), 7)

    def pour(i, end):                  # cast: os braços abrem, o cadinho vira nos munhões e despeja
        return dict({
            "body": [(max(2, i - 6), r(-6), (0, 0.01, -0.03)), (i - 2, r(4), Z0), (i, r(10), (0, -0.03, 0.05)), (i + 5, r(10), (0, -0.03, 0.05)), (end - 1, Z0, Z0)],
            "head": [(max(2, i - 6), r(-10), Z0), (i - 2, r(34), Z0), (i, r(68), Z0), (i + 5, r(64), Z0), (i + 9, r(10), Z0), (end - 1, Z0, Z0)],
            "slag": [(max(2, i - 6), Z0, Z0, (1.08, 1.3, 1.08)), (i - 2, Z0, Z0, (1.0, 1.0, 1.0)), (i, Z0, (0, 0, 0.1), (0.85, 1.0, 1.2)), (i + 5, Z0, (0, 0, 0.12), (0.6, 0.8, 1.25)), (i + 9, Z0, Z0, (0.8, 0.8, 0.8)), (end, Z0, Z0, ONE)],
            "core": _sc([(max(2, i - 6), 1.3), (i, 1.0), (end, 1.0)])},
            **arms([(max(2, i - 6), 10, 10, 20), (i, 16, 16, 44), (i + 5, 16, 16, 42), (end - 1, 0, 0, 0)]))

    C.add("cast", 24, pour(10, 24), 10)
    C.add("cast_ground", 24, pour(10, 24), 10)
    C.add("slam", 22, pour(8, 22), 8)
    C.add("shout", 18, dict({
        "body": [(4, r(-8), (0, 0.02, -0.03)), (7, r(-12), (0, 0.03, -0.04)), (12, r(-9), (0, 0.02, -0.03)), (17, Z0, Z0)],
        "head": [(4, r(-10), Z0), (7, r(-16, 0, 6), Z0), (9, r(-14, 0, -6), Z0), (11, r(-14, 0, 5), Z0), (17, Z0, Z0)],
        "slag": [(4, Z0, Z0, (1.05, 1.6, 1.05)), (7, Z0, Z0, (1.1, 3.0, 1.1)), (9, Z0, Z0, (1.05, 2.0, 1.05)), (11, Z0, Z0, (1.1, 2.8, 1.1)), (17, Z0, Z0, ONE)],
        "core": _sc([(4, 1.2), (7, 1.5), (12, 1.3), (17, 1.0)])},
        **arms([(4, 14, 14, 20), (7, 24, 24, 46), (12, 20, 20, 40), (17, 0, 0, 0)])), 7)
    C.same("roar", "shout")
    C.add("brace", 14, dict({"body": [(6, r(8), (0, -0.05, 0)), (10, r(7), (0, -0.04, 0))], "head": [(6, r(-8), Z0), (10, r(-7), Z0)],
                             "slag": _sc([(6, 0.85), (10, 0.9), (14, 1.0)])},
                            **arms([(6, 60, 60, -20), (10, 56, 56, -18), (14, 0, 0, 0)], [(6, 50, 50), (10, 46, 46), (14, 0, 0)])), 6)
    C.add("hit", 10, dict({"body": [(2, r(-8, 0, 5), (0, 0.01, -0.07)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
                           "head": [(2, r(-16, 0, 8), Z0), (5, r(8), Z0), (9, Z0, Z0)],
                           "slag": [(2, Z0, Z0, (1.1, 2.2, 1.1)), (6, Z0, Z0, ONE)], "core": _sc([(2, 0.75), (5, 1.15), (9, 1.0)])},
                          **arms([(2, 14, 14, 12), (6, -3, -3, 0), (9, 0, 0, 0)])))
    # die: as pernas cedem, senta, o cadinho vira para a frente e a escória esfria
    C.add("die", 28, dict({
        "root": [(5, r(-4), Z0), (11, r(4), (0, -0.2, 0)), (16, r(10), (0, -0.36, 0.04)), (19, r(8), (0, -0.35, 0.04)), (22, r(10), (0, -0.36, 0.04))],
        "body": [(5, r(-8), Z0), (11, r(6), Z0), (16, r(14, 0, 6), Z0)],
        "head": [(5, r(-14), Z0), (11, r(20), Z0), (16, r(84), Z0), (19, r(78), Z0), (22, r(84), Z0)],
        "slag": [(5, Z0, Z0, (1.1, 2.0, 1.1)), (11, Z0, Z0, ONE), (16, Z0, (0, 0, 0.14), (0.7, 0.9, 1.3)), (21, Z0, (0, 0, 0.1), (0.3, 0.3, 0.3)), (25, Z0, Z0, (0.1, 0.1, 0.1))],
        "core": _sc([(5, 1.3), (11, 1.2), (17, 0.4), (22, 0.12)])},
        **dict(arms([(5, 16, 16, 16), (11, -10, -10, 24), (16, -24, -20, 34), (22, -24, -20, 34)], [(11, 20, 20), (16, 44, 40)]),
               **legs([(5, 4, 4, 0.0), (11, -40, -36, 0.12), (16, -76, -70, 0.22), (22, -76, -70, 0.22)]))))


# ---------------------------------------------------------------------------
# Altar do Tributo (parado)
# ---------------------------------------------------------------------------
ALTAR_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.72), "root"),              # a bacia
    "core": _up((0, 0, 0.98), "body"),              # a brasa
    "crown": _up((0, 0, 1.02), "body"),             # a coroa de lâminas quebradas na borda
    "drop": _up((0, 0, 1.62), "root"),              # a gota por cima
    "leg_a": _up((0, -0.2, 0.74), "root"),          # o tripé de lâminas
    "leg_b": _up((0.173, 0.1, 0.74), "root"),
    "leg_c": _up((-0.173, 0.1, 0.74), "root"),
}
ALTAR_LEGS = (("leg_a", -math.pi / 2), ("leg_b", math.pi / 6), ("leg_c", math.pi * 5 / 6))
ALTAR_CROWN = ((0.3, 0.44), (1.2, 0.62), (2.05, 0.4), (2.95, 0.7), (3.9, 0.5), (4.75, 0.66), (5.6, 0.36))      # (ângulo, altura): 7 lâminas desiguais


def tribute_altar(cid="mob_tribute_altar", grade=1):
    arm = mk.lp.make_armature("rig_" + cid, ALTAR_BONES)
    M = _mats(cid, grade)
    P = _Parts(cid)
    # monte de cinza e ferrugem seca no chão, com lascas de lâmina fincadas
    P.add("root", _dome("mound", (0, 0, 0.0), (0.82, 0.82, 0.13), M["ash"], 2, 0.0), _dome("mound2", (0.2, 0.14, 0.0), (0.5, 0.44, 0.17), M["ash_d"], 2, 0.0),
          mk.blob("stain0", 1.0, (-0.3, -0.38, 0.09), M["rust_d"], (0.17, 0.12, 0.03), 1), mk.blob("stain1", 1.0, (0.44, -0.2, 0.1), M["rust_d"], (0.1, 0.13, 0.03), 1))
    for k, (a, rr, h) in enumerate(((0.7, 0.7, 0.26), (2.6, 0.74, 0.2), (4.3, 0.68, 0.3))):
        d = V((c(a), s(a), 0))
        P.add("root", _shard("stuck%d" % k, d * rr + V((0, 0, 0.03)), V((d.x * 0.3, d.y * 0.3, 1)), V((-d.y, d.x, 0.2)), h, 0.11, 0.03, M["iron_l"], k))
    # tripé: três espadões de ponta para baixo, inclinados para dentro, cruzeta de latão no alto
    for b, a in ALTAR_LEGS:
        d = V((c(a), s(a), 0))
        top, foot = d * 0.2 + V((0, 0, 0.78)), d * 0.66 + V((0, 0, 0.02))
        t = V((-d.y, d.x, 0))
        P.add(b, _flat(ck.blade(b + "_blade", top, foot, 0.2, 0.05, M["iron_l"], t, 0.25)), ck.tube(b + "_guard", top - t * 0.16, top + t * 0.16, 0.035, 0.035, M["brass"], 6),
              _flat(ck.blade(b + "_fuller", top.lerp(foot, 0.06) + d * 0.02 + V((0, 0, 0.012)), top.lerp(foot, 0.7) + d * 0.02 + V((0, 0, 0.012)), 0.05, 0.04, M["iron_d"], t, 0.3)))
    # bacia de bronze: torno com parede grossa, aro de latão, rebites, ferrugem seca escorrida
    P.add("body", _lathe("bowl", [(0.16, 0.7), (0.34, 0.76), (0.56, 0.9), (0.63, 1.03), (0.56, 1.03), (0.5, 0.94), (0.3, 0.86)], M["bronze"], 12),
          _ring("rim", (0, 0, 1.03), 0.6, 0.042, M["brass"], 12, 5),
          ck.tube("stem", (0, 0, 0.6), (0, 0, 0.74), 0.12, 0.2, M["bronze_d"], 8),
          _rivets("rv", [(c(a) * 0.6, s(a) * 0.6, 0.95) for a in (0.0, 0.9, 1.8, 2.7, 3.6, 4.5, 5.4)], 0.03, M["bronze_d"]))
    for k, a in enumerate((0.5, 2.3, 3.4, 5.0)):
        d = V((c(a), s(a), 0))
        P.add("body", _vine("run%d" % k, [d * 0.63 + V((0, 0, 1.0)), d * 0.6 + V((0, 0, 0.92)), d * (0.46 - 0.04 * (k % 2)) + V((0, 0, 0.82 - 0.03 * k))], 0.03, 0.012, M["rust" if k % 2 else "rust_d"], 5, 2))
    # brasa: leito aceso com carvões
    P.add("core", _dome("embers", (0, 0, 0.96), (0.5, 0.5, 0.09), M["ember"], 2, 0.0))
    for k, (a, rr) in enumerate(((0.4, 0.28), (1.9, 0.18), (3.2, 0.32), (4.4, 0.2), (5.5, 0.34), (2.6, 0.0))):
        P.add("core", _flat(mk.blob("coal%d" % k, 0.075 - 0.006 * k, (c(a) * rr, s(a) * rr, 1.04), M["ember_l"] if k % 2 else M["ash_d"], (1.1, 0.9, 0.7), 1)))
    # a coroa: sete lâminas quebradas de pé na borda, alturas desiguais
    gk = 1.0 if grade == 1 else 1.25
    for i, (a, h) in enumerate(ALTAR_CROWN):
        d = V((c(a), s(a), 0))
        P.add("crown", _shard("crown%d" % i, d * 0.58 + V((0, 0, 1.0)), V((d.x * 0.22, d.y * 0.22, 1)), V((-d.y, d.x, 0)), h * gk, 0.2, 0.045, M["iron_l" if i % 3 else "brass"], i))
    # a gota de bronze suspensa sobre a brasa
    P.add("drop", _drop("drop", (0, 0, 1.56), 0.15 if grade == 1 else 0.17, M["brass_p"]))
    if grade == 2:            # Ungido: coroa mais alta + anel de dentro, correntes da borda ao chão, chifres em oferenda, rachadura acesa na gota
        for i, (a, h) in enumerate(((0.75, 0.3), (2.5, 0.38), (3.45, 0.26), (5.2, 0.34))):
            d = V((c(a), s(a), 0))
            P.add("crown", _shard("crown_in%d" % i, d * 0.42 + V((0, 0, 0.98)), V((d.x * 0.1, d.y * 0.1, 1)), V((-d.y, d.x, 0)), h, 0.13, 0.035, M["brass" if i % 2 else "bronze_d"], i + 1))
        for k, a in enumerate((1.57, 3.67, 5.76)):
            d = V((c(a), s(a), 0))
            pts = [d * 0.63 + V((0, 0, 1.0)), d * 0.78 + V((0, 0, 0.62)), d * 0.98 + V((0, 0, 0.26)), d * 1.1 + V((0, 0, 0.04))]
            P.add("root" if k else "body", _vine("chain%d" % k, pts, 0.026, 0.026, M["iron_d"], 5, 3))
            for q, t in enumerate((0.3, 0.6, 0.85)):
                p = pts[0].lerp(pts[3], t) + V((0, 0, -0.1 * s(t * math.pi)))
                P.add("root", mk.blob("link%d_%d" % (k, q), 0.042, p, M["rust"], (1, 1, 1), 1))
            P.add("root", mk.cone("stake%d" % k, d * 1.1 + V((0, 0, 0.2)), d * 1.12 + V((0, 0, -0.02)), 0.05, M["iron"], 5))
        for k, (a, rr) in enumerate(((0.1, 0.84), (3.0, 0.88))):
            d = V((c(a), s(a), 0))
            P.add("root", _vine("offer%d" % k, [d * rr + V((0, 0, 0.12)), d * (rr + 0.06) + V((-d.y * 0.2, d.x * 0.2, 0.3)), d * (rr - 0.04) + V((-d.y * 0.34, d.x * 0.34, 0.44))], 0.06, 0.012, M["horn" if k else "horn_d"], 6, 3))
        P.add("drop", _crack("dropc", [(0.05, -0.135, 1.6), (0.0, -0.165, 1.52), (0.04, -0.14, 1.44)], M, 0.016, True))
    P.finish(arm)
    _altar_clips(arm)
    _plant(arm)
    return arm


def _altar_clips(arm):
    C = _Clips(arm)

    def idle(n):
        return {"core": _pulse(n, 0.07, 4, 0.0, 3),
                "drop": [(f, r(0, 40 * s((f - 1) / (n - 1) * math.tau), 0), (0, 0.04 * s((f - 1) / (n - 1) * math.tau * 2), 0)) for f in list(range(1, n, 4)) + [n]],
                "crown": _loop(n, 4, lambda ph: (r(0, 1.5 * s(ph), 0), Z0))}

    C.add("idle", 48, idle(48), loop=True)
    C.add("run", 48, idle(48), loop=True)          # não anda: se o jogo pedir, é o idle

    def pulse(i, end):                 # o chamado: a gota mergulha na brasa, a brasa estoura e a coroa abre
        return {"body": [(max(2, i - 4), Z0, (0, -0.02, 0), (1.03, 0.96, 1.03)), (i, Z0, (0, 0.03, 0), (0.97, 1.06, 0.97)), (i + 4, Z0, Z0, ONE)],
                # a brasa cresce para CIMA (de lado sairia da bacia)
                "core": [(f, Z0, Z0, (1 + (v - 1) * 0.1, 1 + (v - 1) * 2.2, 1 + (v - 1) * 0.1)) for f, v in ((max(2, i - 6), 0.85), (i - 1, 0.8), (i, 1.7), (i + 3, 1.35), (i + 6, 1.5), (end, 1.0))],
                "drop": [(max(2, i - 6), r(0, -60), (0, 0.14, 0)), (i - 1, r(0, 90), (0, -0.4, 0), (0.9, 1.15, 0.9)), (i, r(0, 180), (0, -0.44, 0), (1.15, 0.8, 1.15)),
                         (i + 4, r(0, 300), (0, 0.2, 0)), (end, r(0, 360), Z0)],
                "crown": [(max(2, i - 4), Z0, Z0, (0.96, 1.0, 0.96)), (i, r(0, 14), (0, 0.03, 0), (1.14, 1.06, 1.14)), (i + 3, r(0, 10), Z0, (1.06, 1.0, 1.06)), (end, Z0, Z0, ONE)]}

    C.add("summon", 22, pulse(11, 22), 11)
    C.add("cast", 21, pulse(10, 21), 10)
    C.add("shout", 18, pulse(7, 18), 7)
    C.add("attack", 16, pulse(5, 16), 5)
    C.add("hit", 10, {"body": [(2, r(5, 0, 4), (0, -0.01, -0.03)), (5, r(-3, 0, -2), Z0), (9, Z0, Z0)],
                      "core": _sc([(2, 0.75), (5, 1.2), (9, 1.0)]), "drop": [(2, r(0, 20, 8), (0.03, -0.05, 0)), (6, r(0, -8, -4), (0, 0.02, 0)), (9, Z0, Z0)],
                      "crown": [(2, r(3, 0, 3), Z0), (5, r(-2, 0, -2), Z0), (9, Z0, Z0)]})
    # die: uma perna do tripé cede, a bacia tomba, a brasa derrama e apaga, a gota cai
    die = {"body": [(4, r(-4), (0, 0.02, 0)), (10, r(26, 0, 6), (0, -0.14, 0.1)), (15, r(58, 0, 10), (0, -0.4, 0.3)), (18, r(54, 0, 9), (0, -0.39, 0.3)), (21, r(58, 0, 10), (0, -0.4, 0.3))],
           "core": [(4, Z0, Z0, (1.3, 1.3, 1.3)), (10, Z0, (0, 0, 0.1), (1.1, 0.8, 1.1)), (15, Z0, (0, -0.02, 0.3), (0.7, 0.4, 0.7)), (21, Z0, (0, -0.02, 0.3), (0.12, 0.12, 0.12))],
           "crown": [(10, r(4), Z0), (15, r(10, 0, 0), (0, 0, 0.04), (1.1, 1.0, 1.1))],
           "drop": [(4, Z0, (0, 0.08, 0)), (10, r(30, 0, 40), (0, -0.5, 0.3)), (15, r(80, 0, 90), (0.2, -1.42, 0.8)), (17, r(80, 0, 100), (0.22, -1.36, 0.86)), (19, r(80, 0, 110), (0.24, -1.42, 0.9))],
           "leg_a": [(4, r(-4), Z0), (10, r(-48), (0, -0.2, 0.1)), (15, r(-80), (0, -0.62, 0.2)), (21, r(-80), (0, -0.62, 0.2))],
           "leg_b": [(10, r(6, 0, -8), Z0), (15, r(20, 0, -30), (0, -0.2, 0)), (21, r(20, 0, -30), (0, -0.2, 0))],
           "leg_c": [(10, r(6, 0, 8), Z0), (15, r(20, 0, 30), (0, -0.2, 0)), (21, r(20, 0, 30), (0, -0.2, 0))]}
    C.add("die", 26, die)


# ---------------------------------------------------------------------------
# Votivos (humanoides do kit)
# ---------------------------------------------------------------------------
ORIGINS = {       # o povo de origem: roupa de baixo do kit, pele, cabelo
    "human": dict(sex="male", style="leather", cloth=(0.42, 0.37, 0.31), skin=None, eye=None),
    "orc": dict(sex="male", style="leather", cloth=(0.33, 0.28, 0.22), skin=(0.42, 0.5, 0.36), eye=None),
    "elf": dict(sex="female", style="leather", cloth=(0.3, 0.38, 0.3), skin=(0.94, 0.85, 0.74), eye=None),
    "lum": dict(sex="male", style="cloth", cloth=(0.4, 0.33, 0.38), skin=(0.9, 0.84, 0.8), eye=None),
}


def _rigid(objs, rig, bone):
    for o in objs:
        ck.skin_rigid(o, rig, bone)


def votive_parts(cid, role="blade", origin="human", grade=1):
    """Armadura remendada de bronze por cima do kit. role: blade | banner | executioner."""
    def add(base, mats):
        rig, b, j = base["rig"], base["b"], base["j"]
        hc, hr = V(base["head_c"]), b["head"]
        zc, zw = ck.Z["chest"], ck.Z["waist"]
        sw, back = b["chest"], b["chest"] * b["depth"]
        front = -back
        M = _mats(cid, grade)
        mats["trim"], mats["metal"], mats["belt"] = M["brass"], M["iron_l"], M["leather_d"]      # a arma do kit sai em ferro e latão
        head, chest, limb = [], [], {}
        n = lambda x: "%s_%s" % (cid, x)
        if role == "executioner":
            # capuz de couro costurado: cobre a cabeça toda, ponta caída para trás, fendas dos olhos com brasa, costura na frente
            head += [ck.ball(n("hood"), hr * 1.1, hc + V((0, hr * 0.02, hr * 0.04)), M["leather"], (1.0, 1.02, 1.04)),
                     ck.tube(n("hoodtip"), hc + V((0, hr * 0.5, hr * 0.92)), hc + V((0, hr * 1.5, hr * 0.5)), hr * 0.42, hr * 0.06, M["leather"], 7),
                     ck.tube(n("hoodskirt"), hc + V((0, hr * 0.05, -hr * 0.7)), hc + V((0, hr * 0.05, -hr * 1.12)), hr * 0.8, hr * 1.02, M["leather_d"], 10),
                     ck.tube(n("seam"), hc + V((0, -hr * 1.1, hr * 0.5)), hc + V((0, -hr * 1.02, -hr * 0.62)), hr * 0.035, hr * 0.035, M["leather_d"], 4),
                     ck.tube(n("browband"), hc + V((0, hr * 0.02, hr * 0.36)), hc + V((0, hr * 0.02, hr * 0.5)), hr * 1.115, hr * 1.1, M["bronze"], 14)]
            for k in range(4):
                z = hr * (0.3 - 0.24 * k)
                head.append(ck.tube(n("stitch%d" % k), hc + V((-hr * 0.12, -hr * 1.08, z)), hc + V((hr * 0.12, -hr * 1.08, z - hr * 0.05)), hr * 0.025, hr * 0.025, M["brass"], 4))
            for sx in (-1, 1):
                head.append(ck.ball(n("slit%d" % sx), hr * 0.2, hc + V((sx * hr * 0.42, -hr * 0.97, hr * 0.08)), M["ink"], (1.15, 0.45, 0.62)))
                head.append(ck.ball(n("slitglow%d" % sx), hr * 0.085, hc + V((sx * hr * 0.42, -hr * 1.06, hr * 0.08)), M["ember_l"], (1.3, 0.5, 0.7)))
            if grade == 2:    # Ungido: meia-máscara de bronze rebitada e três lâminas quebradas no capuz
                head.append(ck.ball(n("halfmask"), hr * 0.62, hc + V((hr * 0.42, -hr * 0.72, hr * 0.02)), M["bronze"], (0.9, 0.62, 1.05)))
                head += _rivets(n("mrv"), [hc + V((hr * 0.82, -hr * 0.84, hr * 0.42)), hc + V((hr * 0.9, -hr * 0.72, -hr * 0.3)), hc + V((hr * 0.16, -hr * 1.14, -hr * 0.42))], hr * 0.06, M["brass"])
                head.append(ck.ball(n("maskslit"), hr * 0.1, hc + V((hr * 0.42, -hr * 1.1, hr * 0.08)), M["ember_l"], (1.3, 0.5, 0.7)))
        else:
            # casquete de bronze remendado: calota, placa de latão rebitada por cima de um lado, nasal, uma guarda de bochecha só
            head += [ck.ball(n("coif"), hr * 1.05, hc + V((0, hr * 0.25, -hr * 0.05)), M["leather"], (0.98, 0.9, 0.7)),
                     ck.ball(n("cap"), hr * 1.09, hc + V((0, hr * 0.05, hr * 0.3)), M["bronze"], (1.0, 1.0, 0.66)),
                     ck.tube(n("caprim"), hc + V((0, hr * 0.05, hr * 0.26)), hc + V((0, hr * 0.05, hr * 0.38)), hr * 1.1, hr * 1.08, M["bronze_d"], 14),
                     ck.ball(n("capfix"), hr * 0.62, hc + V((hr * 0.5, -hr * 0.12, hr * 0.64)), M["brass"], (1.0, 1.0, 0.5)),
                     ck.box(n("nasal"), (hr * 0.17, hr * 0.1, hr * 0.5), hc + V((0, -hr * 1.07, hr * 0.3)), M["bronze_d"], 0.01),
                     ck.ball(n("cheek"), hr * 0.36, hc + V((-hr * 0.84, -hr * 0.42, -hr * 0.2)), M["bronze_d"], (0.5, 0.9, 1.15))]
            head += _rivets(n("crv"), [hc + V((hr * 0.86, -hr * 0.44, hr * 0.74)), hc + V((hr * 0.94, hr * 0.16, hr * 0.72)), hc + V((hr * 0.2, -hr * 0.5, hr * 0.98))], hr * 0.06, M["bronze_d"])
            if grade == 2:    # Ungido: a coroa de lâminas quebradas em volta do elmo (cinco, a frente fica aberta) e uma rachadura acesa na calota
                for i, (a, h) in enumerate(((-0.5, 0.62), (0.45, 0.9), (1.57, 0.7), (2.7, 0.96), (3.65, 0.58))):
                    d = V((c(a), s(a), 0))
                    head.append(_shard(n("crown%d" % i), hc + d * (hr * 0.96) + V((0, hr * 0.05, hr * 0.5)), V((d.x * 0.28, d.y * 0.28, 1)), V((-d.y, d.x, 0)), hr * h, hr * 0.36, hr * 0.08,
                                       M["iron_l" if i % 2 == 0 else "brass"], i))
                head.append(_crack(n("capcrack"), [hc + V((-hr * 0.5, -hr * 0.74, hr * 0.74)), hc + V((-hr * 0.3, -hr * 0.4, hr * 0.99)), hc + V((-hr * 0.46, 0, hr * 0.96)), hc + V((-hr * 0.2, hr * 0.4, hr * 0.98))], M, hr * 0.045))
        # o povo de origem
        if origin == "orc":
            tooth = ck.mat("m_%s_tooth" % cid, (0.93, 0.9, 0.76), 0.5)
            for sx in (-1, 1):
                head.append(mk.cone(n("tusk%d" % sx), hc + V((sx * hr * 0.32, -hr * 0.84, -hr * 0.44)), hc + V((sx * hr * 0.42, -hr * 1.04, -hr * 0.08)), hr * 0.1, tooth))
                head.append(ck.blade(n("ear%d" % sx), hc + V((sx * hr * 0.9, 0, -hr * 0.05)), hc + V((sx * hr * 1.3, hr * 0.12, hr * 0.12)), hr * 0.3, hr * 0.06, ck.mat("m_%s_skin" % cid, ORIGINS["orc"]["skin"], 0.7), (0, 0, 1), 0.4))
        elif origin == "elf":
            skin = ck.mat("m_%s_skin" % cid, ORIGINS["elf"]["skin"], 0.7)
            hm = ck.mat("m_%s_longhair" % cid, (0.72, 0.66, 0.5), 0.55)
            for sx in (-1, 1):
                root = hc + V((sx * hr * 0.94, hr * 0.05, -hr * 0.05))
                head.append(ck.blade(n("ear%d" % sx), root, root + V((sx * hr * 0.85, hr * 0.35, hr * 0.5)), hr * 0.28, hr * 0.05, skin, (0, 1, 0), 0.5))
            for i, x in enumerate((-0.5, -0.17, 0.17, 0.5)):
                root = hc + V((x * hr, hr * 0.8, -hr * 0.05))
                head.append(ck.tube(n("lock%d" % i), root, V((x * hr * 1.3, back + 0.13 + abs(x) * 0.05, zc - 0.18 - (0.07 if i % 2 else 0.0))), hr * 0.26, hr * 0.07, hm, 7))
        elif origin == "lum":
            # meia-máscara de porcelana de Lumeria, rachada e grampeada com latão; a lágrima virou gota de bronze
            head.append(ck.ball(n("mask"), hr * 0.6, hc + V((hr * 0.34, -hr * 0.66, -hr * 0.06)), M["porcelain"], (0.84, 0.66, 1.08)))
            head.append(ck.ball(n("maskeye"), hr * 0.13, hc + V((hr * 0.4, -hr * 1.03, hr * 0.06)), M["ink"], (1.3, 0.5, 0.6)))
            head.append(ck.tube(n("staple0"), hc + V((hr * 0.12, -hr * 1.06, -hr * 0.32)), hc + V((hr * 0.4, -hr * 1.0, -hr * 0.4)), hr * 0.035, hr * 0.035, M["brass"], 4))
            head.append(ck.tube(n("staple1"), hc + V((hr * 0.62, -hr * 0.9, hr * 0.34)), hc + V((hr * 0.78, -hr * 0.72, hr * 0.18)), hr * 0.035, hr * 0.035, M["brass"], 4))
            head.append(_drop(n("masktear"), hc + V((hr * 0.44, -hr * 1.04, -hr * 0.24)), hr * 0.07, M["brass_p"], 0.6, 1))
        # tronco: ombreira grande e torta no ombro esquerdo (duas lâminas), remendo no peito, a GOTA, placas nas costas
        big = 1.3 if role == "executioner" else 1.0
        chest += [ck.ball(n("pauldron"), 0.17 * big, V((sw + 0.07, 0, zc + 0.2)), M["bronze"], (1.15, 1.1, 0.66)),
                  ck.ball(n("pauldron_b"), 0.13 * big, V((sw + 0.16 * big, 0, zc + 0.11)), M["bronze_d"], (1.0, 1.1, 0.55)),
                  ck.ball(n("patch"), 0.2, V((0.03, front - 0.03, zc + 0.04)), M["bronze_d"], (0.95, 0.4, 0.95)),
                  ck.ball(n("patch_b"), 0.13, V((-0.08, front - 0.05, zc - 0.08)), M["brass"], (1.0, 0.4, 0.8)),
                  _drop(n("drop"), V((0.02, front - 0.115, zc + 0.03)), 0.058, M["brass_p"], 0.6)]
        chest += _rivets(n("prv"), [V((sw + 0.07 + dx, dy, zc + 0.31 * (1 + (big - 1) * 0.4))) for dx, dy in ((0.0, -0.11), (0.09, 0.0), (0.0, 0.11))], 0.022, M["brass"])
        chest += _rivets(n("frv"), [V((0.17, front - 0.075, zc + 0.14)), V((-0.13, front - 0.08, zc + 0.15)), V((0.16, front - 0.07, zc - 0.07))], 0.02, M["brass"])
        for k in range(2):
            chest.append(ck.box(n("backplate%d" % k), (sw * 1.5 - k * 0.05, 0.05, 0.11), (0, back + 0.045, zw + 0.12 + k * 0.13), M["bronze_d" if k else "iron"], 0.01))
        if grade == 2:        # Ungido: segunda ombreira com duas lâminas, gorjal, rachadura acesa atravessando o remendo
            chest += [ck.ball(n("pauldron_r"), 0.14 * big, V((-(sw + 0.07), 0, zc + 0.19)), M["brass"], (1.1, 1.1, 0.62)),
                      ck.tube(n("gorget"), V((0, 0, ck.Z["neck"] - 0.08)), V((0, 0, ck.Z["neck"] + 0.04)), sw * 0.84, sw * 0.62, M["bronze_d"], 12),
                      _shard(n("psh0"), V((-(sw + 0.1), -0.05, zc + 0.24)), V((-0.5, -0.1, 1)), V((0, 1, 0)), 0.2 * big, 0.09, 0.025, M["iron_l"], 0),
                      _shard(n("psh1"), V((-(sw + 0.13), 0.07, zc + 0.2)), V((-0.7, 0.1, 1)), V((0, 1, 0)), 0.15 * big, 0.08, 0.025, M["brass"], 1),
                      _crack(n("chestcrack"), [V((0.16, front - 0.1, zc + 0.16)), V((0.1, front - 0.115, zc + 0.02)), V((0.15, front - 0.1, zc - 0.1))], M, 0.014)]
        # juntas com brasa (cotovelos e joelhos), braçal e greva de bronze de um lado só (Ungido: dos dois)
        for sfx, sx in ((".R", -1), (".L", 1)):
            e, w = V(j["elbow" + sfx]), V(j["wrist" + sfx])
            kn, an = V(j["knee" + sfx]), V(j["ankle" + sfx])
            fa, sh = limb.setdefault("forearm" + sfx, []), limb.setdefault("shin" + sfx, [])
            fa.append(ck.tube(n("elbow" + sfx[1]), e.lerp(w, -0.06), e.lerp(w, 0.14), b["elbow"] * 1.22, b["elbow"] * 1.2, M["ember"], 7))
            sh.append(ck.tube(n("knee" + sfx[1]), kn + V((0, 0, 0.012)), kn + V((0, 0, -0.022)), b["knee"] * 1.3, b["knee"] * 1.28, M["ember"], 7))
            if sx > 0 or grade == 2:
                fa.append(ck.tube(n("bracer" + sfx[1]), e.lerp(w, 0.2), w, b["elbow"] * 1.42, b["wrist"] * 1.55, M["bronze"], 8))
                fa.append(ck.tube(n("bracerrim" + sfx[1]), e.lerp(w, 0.16), e.lerp(w, 0.3), b["elbow"] * 1.6, b["elbow"] * 1.6, M["brass"], 8))
            if sx < 0 or grade == 2:
                sh.append(ck.tube(n("greave" + sfx[1]), kn.lerp(an, 0.2), an, b["knee"] * 1.4, b["ankle"] * 1.5, M["bronze_d"], 8))
        if role == "banner":
            chest += _banner(cid, M, hc, hr, zw, back, grade)
        if role == "executioner":
            # avental de couro com barra de ferrugem seca; Ungido: a corrente com gancho (o `pull`) atravessada no tronco
            hips = [ck.box(n("apron"), (sw * 1.5, 0.035, 0.3), (0, front - 0.03, zw - 0.14), M["leather"], 0.008),
                    ck.box(n("apronhem"), (sw * 1.5, 0.04, 0.07), (0, front - 0.03, zw - 0.27), M["rust_d"], 0.008)]
            _rigid(hips, rig, "hips")
            chest.append(ck.box(n("bib"), (sw * 1.2, 0.035, 0.2), (0, front - 0.035, zw + 0.08), M["leather"], 0.008))
            if grade == 2:
                p0, p1 = V((-(sw + 0.02), front - 0.03, zc + 0.2)), V((sw + 0.02, front - 0.02, zw + 0.02))
                for k in range(7):
                    t = k / 6
                    chest.append(mk.blob(n("link%d" % k), 0.034, p0.lerp(p1, t) + V((0, -0.035 * s(t * math.pi), 0)), M["iron_l" if k % 2 else "iron"], (1.2, 0.8, 0.8), 1))
                for k in range(6):
                    t = k / 5
                    chest.append(mk.blob(n("blink%d" % k), 0.034, V((-(sw + 0.02) + t * (2 * sw + 0.04), back + 0.03 + 0.03 * s(t * math.pi), zc + 0.2 - t * (zc + 0.18 - zw))), M["iron" if k % 2 else "iron_l"], (1.2, 0.8, 0.8), 1))
                hook = [V((sw + 0.03, front + 0.02, zw + 0.0)), V((sw + 0.1, front + 0.0, zw - 0.14)), V((sw + 0.07, front - 0.08, zw - 0.25)), V((sw + 0.0, front - 0.1, zw - 0.19))]
                chest.append(_vine(n("hook"), hook, 0.03, 0.012, M["iron_l"], 5, 3))
        _rigid(head, rig, "head")
        _rigid(chest, rig, "chest")
        for bone, objs in limb.items():
            _rigid(objs, rig, bone)
    return add


def _banner(cid, M, hc, hr, zw, back, grade):
    """Estandarte nas costas: mastro preso ao tronco, travessa ACIMA da cabeça, pano dobrado (horde.cloth_mesh) com a coroa de
    lâminas quebradas em volta da gota nas duas faces; ponteira = a gota. Nada dele chega perto do chão."""
    zd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zones")
    if zd not in sys.path:
        sys.path.append(zd)
    import horde
    n = lambda x: "%s_%s" % (cid, x)
    y = back + 0.1
    top = hc.z + hr * 1.0 + 1.08          # travessa
    w, drop = 0.86, 0.92
    out = [ck.tube(n("pole"), (0, y, zw - 0.04), (0, y, top + 0.1), 0.034, 0.028, M["iron"], 6),
           ck.tube(n("bar"), (-w * 0.56, y, top), (w * 0.56, y, top), 0.028, 0.028, M["iron"], 6),
           ck.tube(n("socket"), (0, y, zw - 0.06), (0, y, zw + 0.1), 0.05, 0.05, M["bronze_d"], 6),
           ck.box(n("harness"), (0.3, 0.05, 0.07), (0, back + 0.05, zw + 0.3), M["leather_d"], 0.01),
           _drop(n("finial"), (0, y, top + 0.16), 0.07, M["brass_p"])]
    for sx in (-1, 1):
        out.append(mk.blob(n("barend%d" % sx), 0.045, (sx * w * 0.56, y, top), M["brass"], (1, 1, 1), 1))
    verts, faces, nh = horde.cloth_mesh(w, drop, "teeth", 6, 3, 0.03)
    bm_ = bmesh.new()
    vs = [bm_.verts.new((x - w * 0.5, y + yb * 0.7, top - drop + up)) for x, yb, up in verts]
    for i, f in enumerate(faces):
        fa = bm_.faces.new([vs[k] for k in f])
        fa.material_index = 1 if i < nh else 0
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    cloth = ck.mesh_from(n("cloth"), bm_, M["cloth"])
    cloth.data.materials.append(M["cloth_d"])
    out.append(cloth)
    for side in (-1, 1):
        out += _crown_flat(n("sym%d" % (side > 0)), (0, y + side * 0.06, top - drop * 0.42), 0.4, M, side)
    if grade == 2:            # Ungido: braseiro no topo do mastro (a gota fica dentro da brasa) e duas flâmulas de ferrugem
        out += [_lathe(n("brazier"), [(0.05, top + 0.08), (0.13, top + 0.14), (0.15, top + 0.22), (0.12, top + 0.22), (0.1, top + 0.16)], M["bronze"], 8, (0, y, 0)),
                mk.blob(n("brazier_fire"), 1.0, (0, y, top + 0.2), M["ember"], (0.11, 0.11, 0.05), 1)]
        for sx in (-1, 1):
            out.append(_flat(ck.blade(n("tail%d" % sx), (sx * w * 0.5, y + 0.01, top - 0.02), (sx * (w * 0.5 + 0.06), y + 0.05, top - drop * 1.05), 0.16, 0.02, M["rust"], (1, 0, 0), 0.2)))
            out.append(mk.blob(n("ember%d" % sx), 0.035, (sx * w * 0.56, y, top - 0.07), M["ember_l"], (1, 1, 1), 1))
    return out


MOON_AXE = {"head": "crescent", "S": 1.25, "shaft": 0.74, "butt": 0.16, "dark": True, "colors": {"trim": BRASS}}


def _humanoid(cid, role, origin, grade):
    o = ORIGINS[origin]
    eye = EMBER_L[grade] if grade == 2 else o["eye"]
    if role == "executioner":
        rig = mk.humanoid(cid, "leather", (0.24, 0.18, 0.14), "axe2h", skin=(0.72, 0.6, 0.5), eye=eye, hide_hair=True, head="none",
                          extra=votive_parts(cid, role, "human", grade), keep=("atk_sweep", "atk_finisher", "shout"), body="brute", axe=MOON_AXE)
        return mk.act2_bosses.clear_ground(rig, {"atk_sweep": 0.02, "atk_finisher": 0.02, "attack": 0.02}, "hand.R", ("wpn_main_",), front=True)
    if role == "banner":
        rig = mk.humanoid(cid, o["style"], o["cloth"], "mace", skin=o["skin"], eye=eye, hide_hair=True, head="none",
                          extra=votive_parts(cid, role, origin, grade), keep=("shout", "atk_throw", "buff_focus"), sex=o["sex"])
        return mk.act2_bosses.clear_ground(rig, {"atk_throw": 0.02}, "hand.R", ("wpn_main_",), front=True)      # a maça passava 0,19 m do chão no arremesso
    return mk.humanoid(cid, o["style"], o["cloth"], "sword", skin=o["skin"], eye=eye, hide_hair=True, head="none",
                       extra=votive_parts(cid, role, origin, grade), keep=("atk_1h_a", "atk_1h_b", "atk_thrust"), sex=o["sex"])


BUILDERS = {}
HUMANOIDS = set()
for _g, _sfx in ((1, ""), (2, "_g2")):
    for _o, _osfx in (("human", ""), ("orc", "_orc"), ("elf", "_elf"), ("lum", "_lum")):
        _id = "mob_votive_blade%s%s" % (_osfx, _sfx)
        BUILDERS[_id] = lambda cid=_id, o=_o, g=_g: _humanoid(cid, "blade", o, g)
        HUMANOIDS.add(_id)
    for _id, _role, _o in (("mob_votive_banner" + _sfx, "banner", "human"), ("mob_executioner" + _sfx, "executioner", "human")):
        BUILDERS[_id] = lambda cid=_id, ro=_role, o=_o, g=_g: _humanoid(cid, ro, o, g)
        HUMANOIDS.add(_id)
    BUILDERS["mob_ember_hound" + _sfx] = lambda cid="mob_ember_hound" + _sfx, g=_g: ember_hound(cid, g)
    BUILDERS["mob_red_brute" + _sfx] = lambda cid="mob_red_brute" + _sfx, g=_g: red_brute(cid, g)
    BUILDERS["mob_molten" + _sfx] = lambda cid="mob_molten" + _sfx, g=_g: molten(cid, g)
    BUILDERS["mob_tribute_altar" + _sfx] = lambda cid="mob_tribute_altar" + _sfx, g=_g: tribute_altar(cid, g)
