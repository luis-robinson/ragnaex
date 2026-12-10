"""Ato V, o Tributo (55-60; GDD design/gdd/ato5-tributo-55-60.md §0 D9/D10/D12/D13/D15 + lista proibida AC5-18, §4.1 "Modelos",
§4.3): os sete chefes, os lacaios-prop das mecânicas e a montaria Corcel de Bronze. Paleta, materiais e o símbolo do deus
(coroa de lâminas quebradas em volta de uma gota) são os de votive_mobs.py. Lista proibida: nada de caveira à mostra, estrela
de 8 pontas, cão de coleira de latão, demônio vermelho liso com lâmina infernal; o deus nunca mostra rosto.

Peças rígidas (uma malha por osso, swarm_mobs._Parts; ossos de pé: x = X, y = para cima, z = -Y = a frente; rot x positivo =
o topo tomba para a FRENTE, z positivo = tomba para -X; loc = (x, cima, frente)); todo clipe grava TODOS os ossos com
rot/loc/escala (lumeria_bosses._sclip); clipes de chefe = idle run hit die dash jump + os nomes de swarm_bosses.FAMILIES
(ck.MOB_BOSS_KEEP + attack cast block maul pounce slam roar brace), o impacto de cada nome no quadro de EntityView.IMPACT_FRAME;
swarm_bosses._plant é a rede de segurança do chão (imprime `PLANT <modelo> <clipe>+<m>`).

  mob_houndmistress      A Matilheira (campo, 58): quadrúpede grande de ferro fundido, COROA de chifres de pé em volta do crânio
                         com cinta de bronze, ventre em gaiola de fornalha com a brasa (osso `core`), telhas de ferro no lombo,
                         trelas partidas penduradas nos flancos (ela é a dona do canil: nenhum cão leva coleira), rabo com a
                         lanterna de brasa. `shout` = uivo (a Caçada).
  mob_founder            A Fundidora (dg_foundry, 59): cadinho enorme num aro sobre quatro pernas de BIGORNA, dois braços de pinça
                         (osso `claw_*` = a garra que fecha), escória acesa (osso `slag`), chaminé atrás. Sem rosto.
                         `cast_ground`/`slam` = o cadinho vira e despeja (Maré de Escória); `cast_channel` = Moldar o Ungido
                         (as duas pinças no chão, o cadinho derrama devagar; impacto 14).
  mob_red_throne         O Trono Rubro (raide, 60): trono de bronze que SE LEVANTA. Repouso da malha = o trono (espaldar = o
                         tronco, braços do trono = os antebraços, a coroa de lâminas quebradas com a gota no alto do espaldar).
                         `idle_throne` (laço, dormente) -> `rise` (uma vez, 48 quadros: o tronco desencosta, os braços longos
                         saem dos apoios, a coroa sobe e flutua com a gota acesa no lugar do rosto) -> `idle` (a figura
                         sentada). Não sai do lugar (cortado rente ao chão; pernas = pilares do trono). Também tem
                         `guard_wall` (laço) e `wall_counter` (impacto 10), os nomes que EntityView._sig_base toca na Muralha.
  mob_alliance_brazier   Braseiro da Aliança (arena do Campeão): bacia de pedra clara com chama FRIA (`glow_*_cold`, azul-claro:
                         chão seguro na gramática de cor), quatro flâmulas dos povos. Parado; `cast` = a chama sobe (eco
                         consumido), `die` = apaga.
  mob_hungry_banner      Bandeira Faminta de Hargo fincada: mastro, pano rasgado com o símbolo, aro de lâminas no pé. Parado.
  mob_mount_bronze_steed Corcel de Bronze (D13: prêmio da raide): ossos, clipes (idle walk run), escala e sela do mob_horse
                         (mvp_mounts._ma_*); cavalo de chapas de bronze rebitadas, crina e rabo de lâminas, brasa nas juntas.
                         `tint` = as chapas, `tint2` = a manta.
  mob_tribute_scales     A Balança do Tributo (raide R3, M6): construto PARADO de bronze escurecido; tronco-pilar, elmo sem rosto,
                         trave nos ombros com dois pratos nas correntes (`pan_r` cheio de fichas e o peso, `pan_l` só brasa), o
                         fiel no meio e as cinco fitas da aliança queimadas nas pontas. Sem coroa de lâminas nem gota.
                         `cast_ground` = Pesagem, `atk_sweep` = varrida da trave, `summon` = um peso cai do prato.
  mob_herald_risen       O Arauto Desperto (raide R3, M6; forma de transição do mob_herald, mesma escala 2,6): rígido, paira;
                         fuligem rachada com brasa, a corneta partida e fundida no peito (osso `core`), seis correntes
                         erguidas atrás (`chain_*`). `cast_ground` = as correntes descem, `shout` = a corneta do peito sopra.

Humanoides do kit (mk.humanoid, ck.export_glb; clipes do kit de chefe + jump/dash + maul/pounce/slam/roar/brace retimados):
  mob_hargo              Hargo, o Insepulto (campo, 56): cavaleiro gigante, ELMO FECHADO de bronze (sem caveira), mortalha de
                         cinza, a bandeira rasgada como arma (glaive-estandarte).
  mob_lanista            O Lanista (dg_arena, 57): homem gordo de toga, máscara de bronze SORRIDENTE, tridente e chicote.
  mob_eternal_champion   O Campeão Eterno (cidadela, 60): guerreiro alto, armadura com peças de TODOS os povos, espada larga,
                         aro de lâminas quebradas nas costas.
  mob_herald             O Arauto do Tributo (Chefe de Mundo): cavaleiro-demônio a pé de ferro fundido, corneta de chifre, correntes.

    mob_kit.build_all(out, only=set(votive_bosses.BUILDERS))
    blender -b --factory-startup --python tools/blender/votive_bosses_preview.py -- --out=<pasta absoluta> [--only=mob_a,mob_b]
        [--poses=idle:1,attack:5,die:30] [--ground] [--export=<abs assets/models>]
"""
import math

import bmesh
import bpy
from mathutils import Vector

import chibi_kit as ck
import mob_kit as mk
import lumeria_bosses as lb
import swarm_mobs as sm
import swarm_bosses as sb
import votive_mobs as vm

V = Vector
Z0, ONE = (0, 0, 0), (1, 1, 1)
s, c = math.sin, math.cos
r = lb.r
_vine, _sweep, _sc, _loop, _flat, _sclip, _retime, _cr = lb._vine, lb._sweep, lb._sc, lb._loop, lb._flat, lb._sclip, lb._retime, lb._cr
_Parts, _up, _dome, _plate, _pulse = sm._Parts, sm._up, sm._dome, sm._plate, sm._pulse
_shard, _drop, _lathe, _ring, _crack, _rivets, _crown_flat = vm._shard, vm._drop, vm._lathe, vm._ring, vm._crack, vm._rivets, vm._crown_flat
_floor, FAMILIES = sb._floor, sb.FAMILIES
GRADE = 2                              # chefes: a brasa dos Ungidos (votive_mobs.EMBER[2], emissão 1,7)
COLD = (0.62, 0.86, 1.0)               # chama dos Braseiros da Aliança: fria (chão seguro)
COLD_L = (0.86, 0.96, 1.0)
STONE = (0.62, 0.6, 0.56)
STONE_D = (0.42, 0.41, 0.39)


def _mats(cid):
    M = vm._mats(cid, GRADE)
    M["stone"] = ck.mat("m_%s_stone" % cid, STONE, 0.95)
    M["stone_d"] = ck.mat("m_%s_stone_d" % cid, STONE_D, 0.95)
    return M


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _prism(name, pts, a, b, material, flat=True):
    """Prisma: polígono `pts` (lista de Vector no plano da 1ª tampa) extrudado pelo vetor b - a (pts já estão em `a`)."""
    d = V(b) - V(a)
    bm_ = bmesh.new()
    top = [bm_.verts.new(V(p)) for p in pts]
    bot = [bm_.verts.new(V(p) + d) for p in pts]
    bm_.faces.new(top)
    bm_.faces.new(list(reversed(bot)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm_.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    o = ck.mesh_from(name, bm_, material)
    return _flat(o) if flat else o


def _slab(name, center, size, material, taper=(1.0, 1.0), bevel=0.0):
    """Caixa com o topo afunilado (taper x, y): pilares, espaldar, blocos."""
    o = ck.box(name, size, center, material, bevel)
    cz, hz = center[2], size[2] * 0.5
    for v in o.data.vertices:
        t = (v.co.z - (cz - hz)) / (2 * hz)
        v.co.x = center[0] + (v.co.x - center[0]) * (1 + (taper[0] - 1) * t)
        v.co.y = center[1] + (v.co.y - center[1]) * (1 + (taper[1] - 1) * t)
    return _flat(o)


def _chain(name, pts, rad, M, step=0.11, mats=("iron", "iron_l")):
    """Corrente: elos (bolinhas achatadas alternadas) ao longo da curva pelos pontos."""
    cr = _cr(pts, 4)
    out, acc, k = [], 0.0, 0
    for a, b in zip(cr, cr[1:]):
        seg = (b - a).length
        while acc <= seg:
            p = a.lerp(b, acc / seg if seg > 1e-6 else 0.0)
            out.append(mk.blob("%s%d" % (name, k), rad, p, M[mats[k % 2]], (1.25, 0.8, 0.8) if k % 2 else (0.8, 0.8, 1.25), 1))
            k += 1
            acc += step
        acc -= seg
    return out


def _families(arm, G, own=None, table=FAMILIES, clip=None):
    """G[gesto] = (chaves, quadro do impacto nas chaves, fim); own = {nome do clipe: (chaves, impacto, fim)}."""
    own = own or {}
    clip = clip or _sclip
    for fam, names in table.items():
        for nm, dst in names:
            keys, src, end = own.get(nm) or G[fam]
            clip(arm, nm, end + dst - src, keys if dst == src else _retime(keys, src, dst))


def _tris(arm):
    return sum(len(p.vertices) - 2 for o in arm.children if o.type == "MESH" for p in o.data.polygons)


# ---------------------------------------------------------------------------
# A Matilheira
# ---------------------------------------------------------------------------
HM_LEGS = (("fr", 1, True, 0.0), ("fl", -1, True, 0.55), ("br", 1, False, math.pi), ("bl", -1, False, math.pi + 0.55))     # (nome, lado, dianteira?, fase)
HM_TOP = {True: (0.5, -0.62, 1.28), False: (0.46, 0.86, 1.22)}
HM_KNEE = {True: (0.55, -0.7, 0.68), False: (0.5, 1.1, 0.66)}
HM_FOOT = {True: (0.55, -0.66, 0.13), False: (0.5, 0.98, 0.13)}
HM_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0.1, 1.25), "root"),
    "core": _up((0, 0.16, 0.92), "body"),            # a brasa do ventre
    "head": _up((0, -1.0, 1.5), "body"),
    "jaw": _up((0, -1.3, 1.5), "head"),
    "tail": _up((0, 1.25, 1.36), "body"),
    "tail2": _up((0, 1.82, 1.42), "tail"),
}
for _n, _sd, _fr, _ph in HM_LEGS:
    HM_BONES["leg_" + _n] = _up((_sd * HM_TOP[_fr][0], HM_TOP[_fr][1], HM_TOP[_fr][2]), "root")
    HM_BONES["shin_" + _n] = _up((_sd * HM_KNEE[_fr][0], HM_KNEE[_fr][1], HM_KNEE[_fr][2]), "leg_" + _n)
HM_CROWN = ((-2.5, 0.5), (-1.75, 0.74), (-1.0, 0.56), (-0.2, 0.86), (0.6, 0.6), (1.4, 0.8), (2.2, 0.5))      # (azimute, altura): sete chifres desiguais, a frente aberta


def houndmistress(cid="mob_houndmistress"):
    arm = mk.lp.make_armature("rig_" + cid, HM_BONES)
    M = _mats(cid)
    P = _Parts(cid)
    # tronco: peito de barril, cintura de aros (a gaiola do ventre), anca; telhas de ferro sobrepostas no lombo
    P.add("body", mk.blob("chest", 1.0, (0, -0.52, 1.32), M["iron"], (0.62, 0.66, 0.62), 2),
          mk.blob("waist", 1.0, (0, 0.2, 1.3), M["iron_d"], (0.4, 0.62, 0.36), 2),
          mk.blob("haunch", 1.0, (0, 0.86, 1.24), M["iron"], (0.54, 0.52, 0.54), 2),
          ck.tube("neck", (0, -0.86, 1.46), (0, -1.28, 1.66), 0.34, 0.27, M["iron_d"], 8),
          mk.blob("grate_back", 1.0, (0, 0.18, 1.02), M["ink"], (0.3, 0.56, 0.2), 1))
    for k, (y, z, w, ln) in enumerate(((-0.86, 1.92, 0.5, 0.36), (-0.52, 1.99, 0.6, 0.4), (-0.14, 1.83, 0.52, 0.38), (0.22, 1.72, 0.44, 0.36), (0.6, 1.76, 0.5, 0.38), (0.96, 1.74, 0.5, 0.34))):
        P.add("body", _plate("tile%d" % k, (0, y, z - 0.13), (w, ln, 0.17), M["iron_l"]),
              _rivets("tile%d_rv" % k, [(sx * w * 0.6, y - ln * 0.4, z - 0.07) for sx in (-1, 1)], 0.035, M["bronze"]))
    for k, y in enumerate((-0.2, 0.02, 0.24, 0.46, 0.66)):            # a gaiola: aros de ferro em volta do ventre
        P.add("body", _ring("cage%d" % k, (0, y, 1.14), 0.47 - 0.02 * abs(k - 2), 0.035, M["iron_l"], 12, 4, ((1, 0, 0), (0, 0, 1))))
    P.add("body", ck.tube("cage_keel", (0, -0.26, 0.69), (0, 0.72, 0.69), 0.04, 0.04, M["iron_l"], 5))
    P.add("core", mk.blob("coals", 1.0, (0, 0.2, 0.93), M["ember"], (0.36, 0.52, 0.22), 2),
          mk.blob("coal0", 0.13, (0.12, 0.0, 0.84), M["ember_l"], (1, 1, 0.8), 1), mk.blob("coal1", 0.11, (-0.14, 0.34, 0.83), M["ember_l"], (1, 1, 0.8), 1),
          mk.blob("coal2", 0.1, (0.08, 0.52, 0.86), M["ember_l"], (1, 1, 0.8), 1))
    for sd in (1, -1):
        # rachaduras acesas no peito e na anca; gancho de trela no flanco com a corrente PARTIDA pendurada (sem coleira em ninguém)
        P.add("body", _crack("rib%d_a" % sd, [(sd * 0.5, -0.86, 1.52), (sd * 0.62, -0.6, 1.4), (sd * 0.58, -0.36, 1.22)], M, 0.03),
              _crack("rib%d_b" % sd, [(sd * 0.62, -0.6, 1.4), (sd * 0.56, -0.44, 1.62), (sd * 0.44, -0.3, 1.74)], M, 0.024, True),
              _crack("hip%d" % sd, [(sd * 0.46, 0.66, 1.52), (sd * 0.55, 0.86, 1.36), (sd * 0.5, 1.06, 1.2)], M, 0.028),
              _vine("hook%d" % sd, [(sd * 0.5, 0.44, 1.5), (sd * 0.64, 0.44, 1.48), (sd * 0.68, 0.44, 1.36), (sd * 0.6, 0.44, 1.3)], 0.04, 0.025, M["bronze"], 5, 3),
              _ring("leash_ring%d" % sd, (sd * 0.68, 0.44, 1.22), 0.1, 0.026, M["brass"], 8, 4, ((0, 1, 0), (0, 0, 1))),
              _chain("leash%d_" % sd, [(sd * 0.68, 0.46, 1.12), (sd * 0.7, 0.52, 0.94), (sd * 0.68, 0.62, 0.78)] if sd > 0 else
                     [(sd * 0.68, 0.46, 1.12), (sd * 0.71, 0.5, 0.9), (sd * 0.7, 0.58, 0.7), (sd * 0.66, 0.7, 0.56)], 0.045, M, 0.1))
    # cabeça: crânio largo, focinho facetado curto, sobrancelha de placa; quatro olhos de brasa em fenda
    hc = V((0, -1.42, 1.72))
    P.add("head", mk.blob("skull", 1.0, hc, M["iron_l"], (0.33, 0.38, 0.29), 2),
          _flat(ck.tube("snout", hc + V((0, -0.24, -0.04)), hc + V((0, -0.72, -0.14)), 0.23, 0.15, M["iron"], 6)),
          mk.blob("nose", 0.07, hc + V((0, -0.74, -0.1)), M["ink"], (1.2, 0.8, 0.8), 1),
          _plate("brow", hc + V((0, -0.16, 0.13)), (0.36, 0.26, 0.13), M["iron_d"]),
          mk.blob("gullet", 1.0, hc + V((0, -0.42, -0.2)), M["ember"], (0.11, 0.26, 0.04), 1),
          _ring("crown_band", hc + V((0, 0.06, 0.2)), 0.3, 0.05, M["bronze"], 12, 5),
          _drop("crown_drop", hc + V((0, -0.24, 0.26)), 0.075, M["brass_p"], 0.6))
    for i, (a, h) in enumerate(HM_CROWN):                              # a coroa: chifres DE PÉ em volta do crânio, abrindo para fora
        d = V((s(a), c(a) * 0.9, 0))                                  # a = 0 -> atrás (+Y)
        b0 = hc + V((0, 0.06, 0.2)) + d * 0.27
        P.add("head", _vine("horn%d" % i, [b0 + V((0, 0, -0.06)), b0 + d * 0.1 + V((0, 0, h * 0.42)), b0 + d * 0.26 + V((0, 0, h * 0.8)), b0 + d * 0.22 + V((0, 0, h * 1.12))],
                            0.075, 0.014, M["horn" if i % 2 == 0 else "horn_d"], 6, 3))
    for sd in (1, -1):
        P.add("head", mk.blob("eye%d_a" % sd, 1.0, hc + V((sd * 0.2, -0.33, 0.07)), M["ember_l"], (0.07, 0.04, 0.035), 1),
              mk.blob("eye%d_b" % sd, 1.0, hc + V((sd * 0.27, -0.22, 0.02)), M["ember_l"], (0.05, 0.035, 0.028), 1),
              mk.cone("fang%d_a" % sd, hc + V((sd * 0.11, -0.66, -0.2)), hc + V((sd * 0.11, -0.67, -0.4)), 0.05, M["horn"], 5),
              mk.cone("fang%d_b" % sd, hc + V((sd * 0.16, -0.46, -0.2)), hc + V((sd * 0.17, -0.46, -0.34)), 0.04, M["horn"], 5),
              mk.blob("cheek%d" % sd, 1.0, hc + V((sd * 0.26, -0.02, -0.12)), M["iron_d"], (0.13, 0.2, 0.17), 1))
    P.add("jaw", _flat(ck.tube("jaw", (0, -1.36, 1.5), (0, -2.06, 1.42), 0.19, 0.11, M["iron_d"], 6)),
          mk.cone("jt_r", (0.09, -1.98, 1.46), (0.09, -1.99, 1.62), 0.042, M["horn"], 5), mk.cone("jt_l", (-0.09, -1.98, 1.46), (-0.09, -1.99, 1.62), 0.042, M["horn"], 5),
          mk.cone("jt2_r", (0.15, -1.74, 1.5), (0.16, -1.74, 1.62), 0.036, M["horn"], 5), mk.cone("jt2_l", (-0.15, -1.74, 1.5), (-0.16, -1.74, 1.62), 0.036, M["horn"], 5))
    # patas de dois ossos: coxa de ferro, junta com brasa, canela escura com grevas de bronze na frente, pata de três garras
    for n, sd, fr, _ph in HM_LEGS:
        top, knee, foot = (V((sd * q[fr][0], q[fr][1], q[fr][2])) for q in (HM_TOP, HM_KNEE, HM_FOOT))
        P.add("leg_" + n, mk.blob("sh_" + n, 0.27 if fr else 0.3, top + V((sd * 0.03, 0, -0.04)), M["iron_d"], (0.8, 1, 1.1), 2),
              ck.tube("up_" + n, top, knee, 0.22 if fr else 0.26, 0.15, M["iron"], 8))
        P.add("shin_" + n, mk.blob("kn_" + n, 0.17, knee, M["iron_d"], (1, 1, 1), 1), mk.blob("kg_" + n, 0.085, knee + V((sd * 0.12, -0.06, 0)), M["ember"], (1, 1, 1), 1),
              ck.tube("lo_" + n, knee, foot, 0.13, 0.115, M["iron_d"], 7),
              mk.blob("paw_" + n, 1.0, foot + V((0, -0.1, -0.03)), M["iron"], (0.19, 0.26, 0.1), 1))
        if fr:
            P.add("shin_" + n, _plate("greave_" + n, knee.lerp(foot, 0.5) + V((0, -0.1, 0)), (0.13, 0.08, 0.26), M["bronze"]))
        for k in (-1, 0, 1):
            P.add("shin_" + n, mk.cone("%s_c%d" % (n, k), foot + V((k * 0.09, -0.28, -0.06)), foot + V((k * 0.12, -0.48, -0.115)), 0.05, M["horn"], 4))
    # rabo: vergalhão em dois ossos, a lanterna de brasa na ponta (gaiolinha de três aros)
    P.add("tail", _vine("tail", [(0, 1.24, 1.36), (0, 1.5, 1.52), (0, 1.72, 1.5), (0, 1.84, 1.42)], 0.1, 0.07, M["iron_d"], 6, 3))
    tip = V((0, 2.3, 1.02))
    P.add("tail2", _vine("tail2", [(0, 1.82, 1.43), (0, 2.02, 1.34), (0, 2.2, 1.2), tip + V((0, 0, 0.14))], 0.07, 0.04, M["iron_d"], 6, 3),
          mk.blob("lamp", 0.1, tip, M["ember"], (1, 1, 1.15), 1), mk.cone("lamp_tip", tip + V((0, 0, -0.1)), tip + V((0, 0.04, -0.3)), 0.05, M["iron"], 5))
    for k in range(3):
        a = k * math.pi / 3
        P.add("tail2", _ring("lamp_r%d" % k, tip, 0.135, 0.018, M["iron_l"], 8, 3, ((c(a), s(a), 0), (0, 0, 1))))
    P.finish(arm)
    _hm_clips(arm)
    sb._plant(arm, cid)
    return arm


def _hm_clips(arm):
    L = HM_LEGS

    def legs(seq):
        """seq = [(quadro, coxa dianteira, coxa traseira, canela, sobe)]: graus (> 0 = a pata vai para TRÁS); canela dobra."""
        d = {}
        for n, _sd, fr, _ph in L:
            d["leg_" + n] = [(q[0], r(q[1] if fr else q[2]), (0, q[4] if len(q) > 4 else 0.0, 0)) for q in seq]
            d["shin_" + n] = [(q[0], r(q[3] if len(q) > 3 else 0.0), Z0) for q in seq]
        return d

    def gallop(n, amp, flex, step=1):
        d = {}
        for nm, _sd, fr, off in L:
            d["leg_" + nm] = _loop(n, step, lambda ph, off=off: (r(amp * c(ph + off)), (0, 0.2 * max(0.0, s(ph + off)), 0)))
            d["shin_" + nm] = _loop(n, step, lambda ph, off=off: (r(flex * max(0.0, s(ph + off))), Z0))
        return d

    jaw = lambda seq: [(f, r(a), Z0) for f, a in seq]
    core = lambda seq: _sc([(f, 1 + (v - 1) * 0.45) for f, v in seq])       # a brasa incha pouco: não sai da gaiola
    _sclip(arm, "idle", 56, {
        "body": _loop(56, 4, lambda ph: (r(1.2 * s(ph)), (0, 0.02 * s(ph), 0))),
        "head": _loop(56, 4, lambda ph: (r(3 + 3 * s(ph), 7 * s(2 * ph + 0.4), 2 * s(ph + 1.0)), Z0)),
        "jaw": jaw([(1, 4), (14, 11), (28, 5), (42, 13), (56, 4)]),
        "tail": _loop(56, 4, lambda ph: (r(4 * s(ph), 0, 10 * s(2 * ph)), Z0)), "tail2": _loop(56, 4, lambda ph: (r(0, 0, 14 * s(2 * ph - 0.8)), Z0)),
        "core": _pulse(56, 0.06, 4, 0.0, 2)}, loop=True)
    _sclip(arm, "run", 16, dict(gallop(16, 28, 34), **{
        "root": _loop(16, 1, lambda ph: (Z0, (0, 0.07 * max(0.0, s(2 * ph)), 0))),
        "body": _loop(16, 1, lambda ph: (r(4 * s(ph + 0.6)), (0, 0.02 * s(ph), 0))),
        "head": _loop(16, 1, lambda ph: (r(-3 - 4 * s(ph + 0.6)), Z0)),
        "jaw": jaw([(1, 10), (8, 18), (16, 10)]),
        "tail": _loop(16, 1, lambda ph: (r(12 + 8 * s(ph + 2.0)), Z0)), "tail2": _loop(16, 1, lambda ph: (r(10 * s(ph + 1.2)), Z0)),
        "core": _pulse(16, 0.05, 1, 0.0, 2)}), loop=True)
    G = {}
    # mordida (5): recolhe a cabeça, dá o bote e fecha a mandíbula
    G["strike"] = (dict({
        "body": [(3, r(-4), (0, 0.01, -0.14)), (5, r(6), (0, -0.03, 0.3)), (8, r(4), (0, -0.02, 0.2)), (14, Z0, Z0)],
        "head": [(3, r(-20), Z0), (5, r(14), Z0), (8, r(8), Z0), (14, r(3), Z0)],
        "jaw": jaw([(3, 40), (5, -3), (8, 0), (12, 10), (16, 4)]),
        "tail": [(3, r(-14), Z0), (5, r(22), Z0), (13, Z0, Z0)], "core": core([(3, 1.2), (5, 0.9), (10, 1.05), (16, 1.0)])},
        **legs([(3, 6, 4, 0), (5, -10, -12, 0), (9, -4, -5, 0), (15, 0, 0, 0)])), 5, 16)
    # salto (5): agacha, salta esticada e pousa com as patas da frente
    G["lunge"] = (dict({
        "root": [(4, r(-10), (0, 0.12, 0.08)), (7, r(-4), (0, 0.5, 0.5)), (10, r(10), (0, 0.16, 0.75)), (12, r(4), (0, 0, 0.5)), (19, Z0, Z0)],
        "body": [(2, r(5), (0, -0.1, -0.06)), (4, r(8), (0, -0.2, -0.1)), (5, r(-8), Z0), (10, r(7), Z0), (12, r(4), (0, -0.1, 0)), (19, Z0, Z0)],
        "head": [(4, r(-10), Z0), (5, r(-16), Z0), (10, r(14), Z0), (13, r(4), Z0)],
        "jaw": jaw([(4, 10), (5, 34), (9, 42), (10, -2), (13, 6)]),
        "tail": [(4, r(-18), Z0), (7, r(26), Z0), (12, r(-8), Z0), (19, Z0, Z0)], "tail2": [(7, r(20), Z0), (12, r(-10), Z0), (19, Z0, Z0)],
        "core": core([(4, 0.85), (5, 1.3), (10, 1.15), (13, 1.0)])},
        **legs([(2, 8, 6, 10, 0), (4, 16, 14, 24, 0), (5, -30, 34, 0, 0.02), (7, -44, 46, 0, 0.04), (10, -26, -16, 10, 0.02), (12, 6, -6, 14, 0), (19, 0, 0, 0, 0)])), 5, 21)
    # pisão (10): empina e desce com as duas patas da frente
    G["ground"] = (dict({
        "root": [(5, r(-14), (0, 0.08, -0.1)), (8, r(-20), (0, 0.14, -0.14)), (10, r(5), (0, 0, 0.12)), (14, r(3), (0, 0, 0.08)), (21, Z0, Z0)],
        "body": [(8, r(-4), Z0), (10, r(5), (0, -0.08, 0)), (14, r(3), (0, -0.05, 0)), (21, Z0, Z0)],
        "head": [(5, r(-10), Z0), (8, r(-18), Z0), (10, r(16), Z0), (15, r(4), Z0)],
        "jaw": jaw([(5, 20), (8, 34), (10, 4), (15, 8)]),
        "tail": [(8, r(-20), Z0), (10, r(16), Z0), (18, Z0, Z0)],
        "core": core([(5, 1.2), (8, 1.4), (10, 0.8), (16, 1.0)])},
        **{k: v for nm, _sd, fr, _ph in L for k, v in (("leg_" + nm, [(5, r(-20 if fr else 16), Z0), (8, r(-34 if fr else 22), Z0), (10, r(-6 if fr else -4), Z0), (21, Z0, Z0)]),
                                                         ("shin_" + nm, [(5, r(30 if fr else 0), Z0), (8, r(50 if fr else 0), Z0), (10, r(6 if fr else 0), Z0), (21, Z0, Z0)]))}), 10, 22)
    # uivo (7): a cabeça sobe, a boca abre, a brasa do ventre acende (a Caçada)
    G["shout"] = (dict({
        "body": [(4, r(-8), (0, 0.03, -0.05)), (7, r(-12), (0, 0.04, -0.07)), (13, r(-9), (0, 0.03, -0.05)), (19, Z0, Z0)],
        "head": [(4, r(-28), Z0), (7, r(-46, 6), Z0), (9, r(-44, -6), Z0), (11, r(-44, 5), Z0), (13, r(-42, -4), Z0), (16, r(-10), Z0), (19, r(3), Z0)],
        "jaw": jaw([(4, 20), (7, 44), (13, 40), (16, 12), (19, 4)]),
        "tail": [(7, r(30), Z0), (16, Z0, Z0)], "tail2": [(7, r(24), Z0), (16, Z0, Z0)],
        "core": core([(4, 1.15), (7, 1.6), (10, 1.4), (13, 1.55), (19, 1.0)])},
        **legs([(4, 4, -4, 0, 0), (7, 6, -6, 0, 0), (13, 5, -5, 0, 0), (19, 0, 0, 0, 0)])), 7, 22)
    # leque (8): a cabeça e o rabo-lanterna varrem de lado a lado
    G["spin"] = (dict({
        "body": [(4, r(2, 22), Z0), (8, r(2, -26), (0, -0.03, 0.12)), (12, r(1, -30), (0, -0.03, 0.1)), (19, Z0, Z0)],
        "head": [(4, r(0, 24), Z0), (8, r(4, -28), Z0), (12, r(4, -30), Z0), (19, Z0, Z0)],
        "jaw": jaw([(4, 36), (8, 30), (11, 28), (13, -2), (19, 4)]),
        "tail": [(4, r(0, -30), Z0), (8, r(0, 40), Z0), (12, r(0, 44), Z0), (19, Z0, Z0)], "tail2": [(4, r(0, -30), Z0), (8, r(0, 50), Z0), (19, Z0, Z0)],
        "core": core([(4, 1.2), (8, 0.9), (14, 1.0)])},
        **legs([(4, -6, 4, 0, 0), (8, 8, -6, 0, 0), (12, 8, -6, 0, 0), (19, 0, 0, 0, 0)])), 8, 22)
    # guarda (6): abaixa, cabeça entre as patas, coroa de chifres para a frente
    G["brace"] = (dict({
        "body": [(6, r(7), (0, -0.14, -0.06)), (12, r(6), (0, -0.13, -0.05))], "head": [(6, r(22), Z0), (12, r(20), Z0)],
        "jaw": jaw([(6, 12), (12, 10)]), "tail": [(6, r(-16), Z0), (12, r(-14), Z0)], "core": core([(6, 0.8), (12, 0.85)])},
        **legs([(6, -8, 8, 16, -0.02), (12, -7, 7, 14, -0.02)])), 6, 18)
    _families(arm, G)
    _sclip(arm, "dash", 12, dict({
        "root": [(3, r(-4), (0, 0.12, 0.3)), (9, r(-4), (0, 0.12, 0.3))], "body": [(3, r(4), Z0), (9, r(4), Z0)], "head": [(3, r(-6), Z0), (9, r(-6), Z0)],
        "jaw": jaw([(3, 26), (9, 26)]), "tail": [(3, r(26), Z0), (9, r(26), Z0)], "core": core([(3, 1.3), (9, 1.3), (12, 1.0)])},
        **legs([(3, -40, 42, 0, 0.03), (9, -40, 42, 0, 0.03), (12, 0, 0, 0, 0)])))
    _sclip(arm, "jump", 14, dict({
        "root": [(3, Z0, (0, -0.1, 0)), (7, r(-6), (0, 0.6, 0)), (11, Z0, (0, 0.04, 0))], "body": [(3, r(4), Z0), (7, r(-4), Z0), (11, r(3), Z0)],
        "head": [(7, r(-10), Z0)], "tail": [(7, r(24), Z0)], "jaw": jaw([(7, 20)])},
        **legs([(3, 8, 8, 20, 0), (7, -24, 28, 0, 0), (11, 6, 4, 12, 0)])))
    _sclip(arm, "hit", 10, dict({
        "body": [(2, r(-5, 0, 5), (0, 0.02, -0.1)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
        "head": [(2, r(-16, 0, 12), Z0), (6, r(7), Z0), (9, r(3), Z0)], "jaw": jaw([(2, 30), (7, 4)]),
        "tail": [(2, r(-20), Z0), (8, Z0, Z0)], "core": core([(2, 0.75), (5, 1.15), (9, 1.0)])}))
    # die: as patas cedem uma a uma, tomba de lado, a coroa bate no chão e a brasa do ventre apaga
    _sclip(arm, "die", 30, dict({
        "root": [(5, r(3), Z0), (11, r(0, 0, 16), (0, -0.1, 0)), (17, r(0, 0, 78), (0, -0.2, 0)), (19, r(0, 0, 73), (0, -0.2, 0)), (22, r(0, 0, 78), (0, -0.2, 0))],
        "body": [(5, r(5), (0, -0.06, 0)), (11, r(2), Z0)],
        "head": [(5, r(-22), Z0), (11, r(8), Z0), (17, r(14, 0, -14), Z0), (22, r(10, 0, -10), Z0)],
        "jaw": jaw([(5, 36), (11, 12), (17, 28)]), "tail": [(11, r(-20), Z0), (18, r(-34), Z0)], "tail2": [(11, r(-10), Z0), (18, r(-30), Z0)],
        "core": core([(5, 1.3), (10, 1.4), (15, 0.5), (20, 0.1)])},
        **legs([(5, 12, -10, 10, 0), (11, -10, 12, 30, 0), (17, 22, -18, 40, 0), (22, 16, -12, 40, 0)])))


# ---------------------------------------------------------------------------
# A Fundidora
# ---------------------------------------------------------------------------
FD_LEGS = (("fr", 1, -1, 0.0), ("fl", -1, -1, math.pi), ("br", 1, 1, math.pi), ("bl", -1, 1, 0.0))        # (nome, x, y, fase): diagonais juntas
FD_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 1.1), "root"),
    "core": _up((0, -0.98, 1.08), "body"),           # a boca da fornalha
    "pot": _up((0, 0, 1.78), "body"),                # o cadinho: gira nos munhões (rot x > 0 = despeja para a frente)
    "slag": _up((0, 0, 2.2), "pot"),
}
for _sd, _n in ((1, "r"), (-1, "l")):
    FD_BONES["arm_" + _n] = _up((_sd * 1.3, -0.2, 1.74), "body")
    FD_BONES["fore_" + _n] = _up((_sd * 1.72, -0.8, 1.3), "arm_" + _n)
    FD_BONES["claw_" + _n] = _up((_sd * 1.72, -1.5, 1.0), "fore_" + _n)
for _n, _sx, _sy, _ph in FD_LEGS:
    FD_BONES["leg_" + _n] = _up((_sx * 0.98, _sy * 0.9, 1.0), "root")
ANVIL = ((-0.34, 0.0), (0.34, 0.0), (0.34, 0.13), (0.16, 0.24), (0.16, 0.44), (0.36, 0.52), (0.8, 0.66), (0.36, 0.76), (-0.34, 0.76), (-0.34, 0.52), (-0.16, 0.44),
         (-0.16, 0.24), (-0.34, 0.13))            # perfil de bigorna (para fora, z): pé, cintura, mesa, o chifre para fora


def founder(cid="mob_founder"):
    arm = mk.lp.make_armature("rig_" + cid, FD_BONES)
    M = _mats(cid)
    P = _Parts(cid)
    # chassi: fornalha baixa de oito lados, aro que abraça o cadinho, dois garfos com os munhões, chaminé atrás
    P.add("body", _flat(_lathe("firebox", [(0.62, 0.84), (1.02, 0.94), (1.06, 1.22), (0.74, 1.34)], M["bronze_d"], 8)),
          _ring("hoop", (0, 0, 1.78), 1.2, 0.085, M["iron"], 14, 5),
          ck.box("door", (0.66, 0.1, 0.4), (0, -0.98, 1.08), M["bronze"], 0.02), ck.box("door_in", (0.54, 0.1, 0.3), (0, -1.0, 1.08), M["ink"]),
          _drop("mark", (0, -1.0, 1.36), 0.075, M["brass_p"], 0.5),
          _flat(ck.tube("stack", (0, 0.9, 1.2), (0, 1.3, 2.95), 0.24, 0.19, M["iron_d"], 8)), ck.tube("stack_rim", (0, 1.285, 2.88), (0, 1.3, 2.96), 0.23, 0.23, M["bronze"], 8),
          ck.tube("stack_soot", (0, 1.3, 2.95), (0, 1.303, 2.97), 0.17, 0.17, M["ink"], 8),
          _rivets("fb_rv", [(c(a) * 1.05, s(a) * 1.05, 1.08) for a in (0.4, 1.18, 1.96, 2.75, 3.53, 5.89)], 0.05, M["brass"]))
    for k, x in enumerate((-0.18, 0.0, 0.18)):
        P.add("body", ck.tube("bar%d" % k, (x, -1.06, 0.92), (x, -1.06, 1.24), 0.028, 0.028, M["iron_d"], 5))
    P.add("core", ck.box("fire", (0.5, 0.06, 0.27), (0, -1.02, 1.08), M["ember"]), mk.blob("fire1", 1.0, (0.08, -1.04, 1.03), M["ember_l"], (0.14, 0.03, 0.08), 1))
    for sd in (1, -1):
        P.add("body", ck.tube("fork%d" % sd, (sd * 1.0, 0, 1.1), (sd * 1.2, 0, 1.84), 0.15, 0.12, M["iron"], 7), mk.blob("hub%d" % sd, 0.2, (sd * 1.22, 0, 1.78), M["iron_l"], (0.7, 1, 1), 1),
              _crack("fb_crack%d" % sd, [(sd * 0.7, -0.76, 1.22), (sd * 0.84, -0.62, 1.08), (sd * 0.76, -0.72, 0.94)], M, 0.03))
    # o cadinho: copo grosso com bico, cinta, munhões, coroa de lâminas quebradas na borda de trás, escória escorrida
    P.add("pot", _lathe("crucible", [(0.5, 1.3), (0.86, 1.42), (1.03, 1.9), (1.1, 2.32), (0.96, 2.32), (0.9, 1.95), (0.62, 1.62)], M["bronze"], 12),
          _ring("lip", (0, 0, 2.32), 1.03, 0.07, M["brass"], 12, 5), _ring("belt", (0, 0, 1.78), 0.99, 0.06, M["iron"], 12, 4),
          _flat(ck.blade("spout", (0, -0.9, 2.26), (0, -1.56, 2.4), 0.56, 0.12, M["bronze_d"], (1, 0, 0), 0.3)),
          ck.tube("pin", (-1.22, 0, 1.78), (1.22, 0, 1.78), 0.075, 0.075, M["iron_l"], 6),
          _crack("drip", [(0, -1.3, 2.36), (0.04, -1.08, 2.1), (0, -0.96, 1.72)], M, 0.05),
          _rivets("pot_rv", [(c(a) * 1.0, s(a) * 1.0, 1.78) for a in (-0.9, -2.24, 0.5, 2.64)], 0.055, M["bronze_d"]))
    for i, (a, h) in enumerate(((0.3, 0.5), (0.95, 0.72), (1.57, 0.56), (2.2, 0.8), (2.85, 0.46))):
        d = V((c(a), s(a), 0))
        P.add("pot", _shard("crown%d" % i, d * 1.0 + V((0, 0, 2.3)), V((d.x * 0.25, d.y * 0.25, 1)), V((-d.y, d.x, 0)), h, 0.36, 0.07, M["iron_l" if i % 2 == 0 else "brass"], i))
    P.add("slag", _dome("slag0", (0, 0, 2.2), (0.93, 0.93, 0.1), M["ember"], 2, 0.0),
          mk.blob("bub0", 0.16, (0.3, -0.2, 2.28), M["ember_l"], (1, 1, 0.6), 1), mk.blob("bub1", 0.12, (-0.34, 0.26, 2.28), M["ember_l"], (1, 1, 0.6), 1),
          mk.blob("bub2", 0.1, (0.1, 0.44, 2.27), M["ember_l"], (1, 1, 0.6), 1))
    # braços de pinça: ombro no aro, cotovelo com o anel de brasa, garra de fora fixa e garra de dentro que fecha (osso `claw_*`)
    for sd, n in ((1, "r"), (-1, "l")):
        S, E, W = V((sd * 1.3, -0.2, 1.74)), V((sd * 1.72, -0.8, 1.3)), V((sd * 1.72, -1.5, 1.0))
        P.add("arm_" + n, mk.blob("sh_" + n, 0.24, S, M["iron_l"], (1, 1, 1), 2), ck.tube("up_" + n, S, E, 0.17, 0.14, M["bronze"], 7))
        P.add("fore_" + n, mk.blob("el_" + n, 0.19, E, M["iron"], (1, 1, 1), 1), ck.tube("glow_" + n, E.lerp(W, 0.12), E.lerp(W, 0.22), 0.165, 0.165, M["ember"], 7),
              ck.tube("fo_" + n, E.lerp(W, 0.18), W, 0.13, 0.15, M["bronze_d"], 7), mk.blob("wr_" + n, 0.19, W, M["iron_l"], (1, 1, 0.8), 1),
              _vine("jaw_out_" + n, [W, W + V((sd * 0.3, -0.3, -0.04)), W + V((sd * 0.34, -0.7, -0.1)), W + V((sd * 0.06, -1.0, -0.14))], 0.11, 0.035, M["iron"], 5, 3))
        P.add("claw_" + n, _vine("jaw_in_" + n, [W + V((0, -0.02, 0)), W + V((-sd * 0.3, -0.3, -0.04)), W + V((-sd * 0.34, -0.7, -0.1)), W + V((-sd * 0.06, -1.0, -0.14))], 0.1, 0.035, M["iron_l"], 5, 3))
    # pernas de bigorna: pistão curto do chassi até a mesa da bigorna, o chifre apontando para fora
    for n, sx, sy, _ph in FD_LEGS:
        ctr = V((sx * 1.02, sy * 0.94, 0))
        u = V((sx, sy * 0.9, 0)).normalized()
        w = V((-u.y, u.x, 0))
        pts = [ctr + u * a + w * 0.2 + V((0, 0, z)) for a, z in ANVIL]
        P.add("leg_" + n, _prism("anvil_" + n, pts, V((0, 0, 0)), -w * 0.4, M["iron"]),
              ck.tube("piston_" + n, ctr + V((0, 0, 0.74)), V((sx * 0.86, sy * 0.8, 1.08)), 0.17, 0.14, M["iron_d"], 7),
              ck.tube("pglow_" + n, ctr + V((0, 0, 0.76)), ctr + V((0, 0, 0.82)), 0.185, 0.185, M["ember"], 7),
              ck.box("face_" + n, (0.5, 0.36, 0.035), ctr + V((0, 0, 0.765)), M["iron_l"], 0.005))
    P.finish(arm)
    _fd_clips(arm)
    sb._plant(arm, cid)
    return arm


def _fd_clips(arm):
    def arms(seq, fore=None, claw=None):
        """seq = [(quadro, direito, esquerdo, abre)]: graus para a FRENTE/cima, abre = para fora; fore igual; claw = [(quadro, abre)]."""
        k = {"arm_r": [(q[0], r(-q[1], q[3] if len(q) > 3 else 0, 0), Z0) for q in seq], "arm_l": [(q[0], r(-q[2], -(q[3] if len(q) > 3 else 0), 0), Z0) for q in seq]}
        if fore:
            k["fore_r"] = [(q[0], r(-q[1], q[3] if len(q) > 3 else 0, 0), Z0) for q in fore]
            k["fore_l"] = [(q[0], r(-q[2], -(q[3] if len(q) > 3 else 0), 0), Z0) for q in fore]
        if claw:
            k["claw_r"] = [(f, r(0, -a, 0), Z0) for f, a in claw]
            k["claw_l"] = [(f, r(0, a, 0), Z0) for f, a in claw]
        return k

    def legs(seq):
        """seq = [(quadro, sobe m, abre°)] igual nas quatro (abre = a bigorna tomba para fora)."""
        return {"leg_" + n: [(f, r(sy * o * 0.7, 0, -sx * o * 0.7), (0, up, 0)) for f, up, o in seq] for n, sx, sy, _ph in FD_LEGS}

    slag = lambda seq: [(f, Z0, Z0, (1 + (v - 1) * 0.08, v, 1 + (v - 1) * 0.08)) for f, v in seq]       # a escória cresce para CIMA
    _sclip(arm, "idle", 56, dict({
        "body": _loop(56, 4, lambda ph: (r(0.8 * s(ph), 0, 0.8 * s(ph + 1.0)), (0, 0.015 * s(ph), 0))),
        "pot": _loop(56, 4, lambda ph: (r(3 * s(ph + 0.6)), Z0)),
        "arm_r": _loop(56, 4, lambda ph: (r(-3 - 2 * s(ph)), Z0)), "arm_l": _loop(56, 4, lambda ph: (r(-3 + 2 * s(ph)), Z0)),
        "claw_r": [(1, r(0, -6, 0), Z0), (14, r(0, -24, 0), Z0), (18, r(0, -4, 0), Z0), (40, r(0, -8, 0), Z0), (56, r(0, -6, 0), Z0)],
        "claw_l": [(1, r(0, 6, 0), Z0), (30, r(0, 10, 0), Z0), (42, r(0, 26, 0), Z0), (46, r(0, 4, 0), Z0), (56, r(0, 6, 0), Z0)],
        "slag": [(f, Z0, Z0, (1, 1 + 0.5 * (0.5 + 0.5 * s((f - 1) / 55 * math.tau * 3)), 1)) for f in list(range(1, 56, 4)) + [56]],
        "core": _pulse(56, 0.08, 4, 0.5, 2)}), loop=True)
    # anda pisando duro: as diagonais sobem juntas, o chassi balança e a escória oscila
    run = {"root": _loop(20, 1, lambda ph: (Z0, (0, 0.04 * abs(s(ph)), 0))),
           "body": _loop(20, 1, lambda ph: (r(2, 0, 3.5 * s(ph)), Z0)), "pot": _loop(20, 1, lambda ph: (r(5 * s(2 * ph), 0, -3 * s(ph)), Z0)),
           "arm_r": _loop(20, 1, lambda ph: (r(-6 + 8 * c(ph)), Z0)), "arm_l": _loop(20, 1, lambda ph: (r(-6 - 8 * c(ph)), Z0)),
           "slag": [(f, Z0, Z0, (1, 1 + 0.6 * abs(s((f - 1) / 19 * math.tau)), 1)) for f in range(1, 21)], "core": _pulse(20, 0.06, 1, 0.0, 2)}
    for n, sx, sy, off in FD_LEGS:
        run["leg_" + n] = _loop(20, 1, lambda ph, off=off: (r(-9 * c(ph + off)), (0, 0.16 * max(0.0, s(ph + off)), 0)))
    _sclip(arm, "run", 20, run, loop=True)
    G = {}
    # pinçada (5): a pinça direita recua aberta, estoca e fecha
    G["strike"] = (dict({
        "body": [(3, r(-2, -10), (0, 0, -0.08)), (5, r(3, 12), (0, -0.02, 0.16)), (8, r(2, 14), (0, -0.01, 0.1)), (14, Z0, Z0)],
        "pot": [(3, r(-5), Z0), (5, r(7), Z0), (10, r(-2), Z0), (14, Z0, Z0)], "slag": slag([(3, 1.6), (5, 0.9), (10, 1.3), (16, 1.0)]),
        "claw_r": [(3, r(0, -44, 0), Z0), (5, r(0, 4, 0), Z0), (9, r(0, 2, 0), Z0), (14, r(0, -6, 0), Z0)], "core": _sc([(3, 1.2), (5, 0.9), (16, 1.0)])},
        **arms([(3, 8, 0, 34), (5, 34, -4, -8), (8, 30, -3, -8), (14, 0, 0, 0)], [(3, 4, 0, 20), (5, 22, 0, 0), (8, 18, 0, 0), (14, 0, 0, 0)])), 5, 16)
    # investida (5): as duas pinças para a frente, o chassi avança
    G["lunge"] = (dict({
        "root": [(3, Z0, (0, 0, -0.2)), (5, Z0, (0, 0.03, 0.5)), (8, Z0, (0, 0, 0.44)), (13, Z0, (0, 0, 0.16)), (18, Z0, Z0)],
        "body": [(3, r(-4), Z0), (5, r(6), (0, -0.04, 0)), (8, r(5), (0, -0.03, 0)), (14, Z0, Z0)],
        "pot": [(3, r(-8), Z0), (5, r(12), Z0), (9, r(-4), Z0), (14, Z0, Z0)], "slag": slag([(3, 1.8), (5, 0.9), (9, 1.6), (16, 1.0)]),
        "core": _sc([(3, 1.3), (5, 0.9), (14, 1.0)])},
        **dict(arms([(3, 8, 8, 36), (5, 36, 36, -10), (8, 32, 32, -10), (15, 0, 0, 0)], [(3, 4, 4, 20), (5, 24, 24, 0), (8, 20, 20, 0), (15, 0, 0, 0)],
                    [(3, 46), (6, 40), (8, -4), (12, -2), (16, 6)]),
               **{"leg_" + n: [(3, r(4 * sy), Z0), (5, r(-10), (0, 0.05, 0)), (8, r(-6), Z0), (14, Z0, Z0)] for n, _sx, sy, _ph in FD_LEGS})), 5, 20)
    # despejo (10): os braços abrem, o cadinho vira nos munhões e a escória derrama para a frente (Maré de Escória)
    G["ground"] = (dict({
        "body": [(4, r(-5), (0, 0.02, -0.04)), (8, r(3), Z0), (10, r(8), (0, -0.04, 0.06)), (15, r(8), (0, -0.04, 0.06)), (22, Z0, Z0)],
        "pot": [(4, r(-10), Z0), (8, r(34), Z0), (10, r(66), Z0), (15, r(62), Z0), (19, r(10), Z0), (23, Z0, Z0)],
        "slag": [(4, Z0, Z0, (1.05, 1.8, 1.05)), (8, Z0, Z0, ONE), (10, Z0, (0, 0, 0.3), (0.85, 1.0, 1.25)), (15, Z0, (0, 0, 0.36), (0.6, 0.8, 1.3)), (19, Z0, Z0, (0.8, 0.8, 0.8)), (24, Z0, Z0, ONE)],
        "core": _sc([(4, 1.3), (10, 1.0), (24, 1.0)])},
        **arms([(4, 6, 6, 20), (10, 10, 10, 46), (15, 10, 10, 44), (22, 0, 0, 0)], None, [(4, 20), (10, 40), (15, 38), (22, 6)])), 10, 24)
    # fervura (7): a escória sobe borbulhando, as pinças abrem para o alto
    G["shout"] = (dict({
        "body": [(4, r(-6), (0, 0.03, -0.03)), (7, r(-9), (0, 0.05, -0.04)), (13, r(-7), (0, 0.04, -0.03)), (19, Z0, Z0)],
        "pot": [(4, r(-8), Z0), (7, r(-12, 0, 5), Z0), (9, r(-11, 0, -5), Z0), (11, r(-11, 0, 4), Z0), (13, r(-10, 0, -3), Z0), (19, Z0, Z0)],
        "slag": slag([(4, 2.0), (7, 4.5), (9, 3.2), (11, 4.2), (13, 3.4), (19, 1.0)]),
        "core": _sc([(4, 1.2), (7, 1.5), (13, 1.3), (19, 1.0)])},
        **arms([(4, 14, 14, 16), (7, 30, 30, 34), (13, 26, 26, 30), (19, 0, 0, 0)], [(4, 10, 10, 0), (7, 30, 30, 0), (13, 26, 26, 0), (19, 0, 0, 0)],
               [(4, 20), (7, 48), (9, 30), (11, 48), (13, 34), (19, 6)])), 7, 22)
    # varrida (8): a pinça direita aberta varre de fora para dentro
    G["spin"] = (dict({
        "body": [(4, r(0, 20), Z0), (8, r(2, -22), (0, -0.02, 0.1)), (12, r(2, -28), (0, -0.02, 0.08)), (20, Z0, Z0)],
        "pot": [(4, r(0, 0, 6), Z0), (8, r(4, 0, -8), Z0), (14, r(0, 0, 3), Z0), (20, Z0, Z0)], "slag": slag([(4, 1.5), (8, 2.2), (14, 1.3), (20, 1.0)]),
        "arm_r": [(4, r(-10, 46, 0), Z0), (8, r(-24, -20, 0), Z0), (12, r(-22, -34, 0), Z0), (20, Z0, Z0)],
        "fore_r": [(4, r(-10, 20, 0), Z0), (8, r(-16, -10, 0), Z0), (12, r(-14, -14, 0), Z0), (20, Z0, Z0)],
        "claw_r": [(4, r(0, -48, 0), Z0), (8, r(0, -44, 0), Z0), (11, r(0, 2, 0), Z0), (20, r(0, -6, 0), Z0)],
        "arm_l": [(4, r(4, -10, 0), Z0), (8, r(6, 0, 0), Z0), (20, Z0, Z0)], "core": _sc([(4, 1.2), (8, 0.9), (14, 1.0)])}), 8, 22)
    # guarda (6): as pinças cruzam na frente do cadinho, o chassi baixa
    G["brace"] = (dict({
        "body": [(6, r(3), (0, -0.1, 0)), (12, r(3), (0, -0.1, 0))], "pot": [(6, r(-8), Z0), (12, r(-8), Z0)], "slag": slag([(6, 0.6), (12, 0.6)]),
        "core": _sc([(6, 0.8), (12, 0.8)])},
        **dict(arms([(6, 24, 24, -30), (12, 22, 22, -28)], [(6, 26, 26, -34), (12, 24, 24, -32)], [(6, 2), (12, 2)]),
               **{"leg_" + n: [(6, Z0, (0, 0.1, 0)), (12, Z0, (0, 0.1, 0))] for n, _sx, _sy, _ph in FD_LEGS})), 6, 18)
    # Moldar o Ungido (cast_channel, 14): as duas pinças descem à frente e modelam, o cadinho derrama devagar
    mold = (dict({
        "body": [(6, r(4), (0, -0.03, 0.03)), (14, r(9), (0, -0.08, 0.08)), (18, r(8), (0, -0.07, 0.08)), (22, r(9), (0, -0.08, 0.08)), (30, Z0, Z0)],
        "pot": [(6, r(10), Z0), (14, r(40), Z0), (18, r(36), Z0), (22, r(40), Z0), (27, r(8), Z0), (30, Z0, Z0)],
        "slag": [(6, Z0, Z0, (1.0, 1.6, 1.0)), (14, Z0, (0, 0, 0.16), (0.9, 1.0, 1.15)), (22, Z0, (0, 0, 0.18), (0.8, 0.9, 1.2)), (27, Z0, Z0, (0.9, 0.9, 0.9)), (30, Z0, Z0, ONE)],
        "core": _sc([(6, 1.2), (14, 1.5), (18, 1.3), (22, 1.5), (30, 1.0)])},
        **arms([(6, 8, 8, -8), (14, 14, 14, -22), (18, 10, 16, -26), (22, 16, 10, -22), (30, 0, 0, 0)],
               [(6, -6, -6, -6), (14, -12, -12, -16), (18, -8, -14, -18), (22, -14, -8, -16), (30, 0, 0, 0)],
               [(6, 30), (14, 10), (16, 34), (18, 6), (20, 34), (22, 6), (30, 6)])), 14, 32)
    _families(arm, G, {"cast_channel": mold})
    _sclip(arm, "dash", 12, dict({"root": [(3, Z0, (0, 0.03, 0.3)), (9, Z0, (0, 0.03, 0.3))], "body": [(3, r(6), Z0), (9, r(6), Z0)], "pot": [(3, r(-10), Z0), (9, r(-8), Z0)],
                                  "slag": slag([(3, 1.8), (9, 1.6), (12, 1.0)])},
                                 **arms([(3, 20, 20, 0), (9, 20, 20, 0), (12, 0, 0, 0)])))
    _sclip(arm, "jump", 14, dict({"root": [(3, Z0, (0, -0.06, 0)), (7, Z0, (0, 0.4, 0)), (11, Z0, (0, 0.03, 0))], "pot": [(3, r(4), Z0), (7, r(-8), Z0), (11, r(6), Z0)],
                                  "slag": slag([(3, 0.7), (7, 2.4), (11, 0.8)])},
                                 **dict(arms([(3, -4, -4, 4), (7, 16, 16, 20), (11, 0, 0, 0)]), **legs([(3, 0.0, 0), (7, -0.08, 8), (11, 0.0, 0)]))))
    _sclip(arm, "hit", 10, dict({"body": [(2, r(-5, 0, 4), (0, 0.01, -0.07)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
                                 "pot": [(2, r(-12, 0, 6), Z0), (5, r(6), Z0), (9, Z0, Z0)], "slag": slag([(2, 2.6), (6, 1.0)]), "core": _sc([(2, 0.75), (5, 1.15), (9, 1.0)])},
                                **arms([(2, 12, 12, 12), (6, -3, -3, 0), (9, 0, 0, 0)], None, [(2, 36), (7, 6)])))
    # die: as bigornas cedem para fora, o chassi cai sentado, o cadinho vira para a frente e a escória esfria
    _sclip(arm, "die", 32, dict({
        "root": [(5, r(-3), Z0), (12, r(3), (0, -0.2, 0)), (18, r(7), (0, -0.42, 0.04)), (21, r(6), (0, -0.4, 0.04)), (24, r(7), (0, -0.42, 0.04))],
        "body": [(5, r(-6), Z0), (12, r(4), Z0), (18, r(8, 0, 5), Z0)],
        "pot": [(5, r(-12), Z0), (12, r(20), Z0), (18, r(58), Z0), (21, r(53), Z0), (24, r(58), Z0)],
        "slag": [(5, Z0, Z0, (1.1, 3.0, 1.1)), (12, Z0, Z0, ONE), (18, Z0, (0, 0, 0.4), (0.7, 0.9, 1.3)), (23, Z0, (0, 0, 0.3), (0.3, 0.3, 0.3)), (27, Z0, Z0, (0.1, 0.1, 0.1))],
        "core": _sc([(5, 1.3), (12, 1.2), (18, 0.4), (24, 0.1)])},
        **dict(arms([(5, 16, 16, 16), (12, 8, 8, 26), (18, 4, 2, 38), (24, 4, 2, 38)], [(12, 4, 4, 0), (18, -6, -4, 0), (24, -6, -4, 0)], [(5, 40), (18, 26), (24, 30)]),
               **legs([(5, 0.02, 0), (12, 0.2, -4), (18, 0.42, -9), (24, 0.42, -9)]))))


# ---------------------------------------------------------------------------
# O Trono Rubro (repouso da malha = o trono; a figura é a pose-base TH_FIG somada a todo clipe)
# ---------------------------------------------------------------------------
TH_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "torso": _up((0, 0.6, 1.3), "root"),             # o espaldar = o tronco (dobra no quadril)
    "core": _up((0, 0.56, 2.5), "torso"),            # a fornalha do peito (apagada no trono)
    "crown": _up((0, 0.85, 3.62), "torso"),          # a coroa de lâminas quebradas (flutua na figura)
    "drop": _up((0, 0.85, 4.0), "crown"),            # a gota no lugar do rosto
}
for _sd, _n in ((1, "r"), (-1, "l")):
    TH_BONES["arm_" + _n] = _up((_sd * 1.5, 0.85, 3.3), "torso")       # braço = a coluna lateral do espaldar
    TH_BONES["fore_" + _n] = _up((_sd * 1.5, 0.85, 1.72), "arm_" + _n)  # antebraço = o apoio de braço do trono
    TH_BONES["hand_" + _n] = _up((_sd * 1.5, -1.3, 1.72), "fore_" + _n)
TH_CROWN = ((0.3, 0.62), (1.2, 0.9), (2.05, 0.6), (2.95, 1.0), (3.9, 0.7), (4.75, 0.94), (5.6, 0.54))
# a figura sentada: tronco inclinado para a frente, braços soltos dos apoios e abertos, coroa erguida, gota acesa
TH_FIG = {"torso": (r(13), (0, 0.12, 0), ONE), "crown": (Z0, (0, 0.42, 0), ONE), "drop": (Z0, Z0, (1.3, 1.3, 1.3)), "core": (Z0, Z0, ONE),
          "arm_r": (r(-24, 0, 13), Z0, ONE), "arm_l": (r(-24, 0, -13), Z0, ONE), "fore_r": (r(12, -8, 0), Z0, ONE), "fore_l": (r(12, 8, 0), Z0, ONE),
          "hand_r": (r(22), Z0, ONE), "hand_l": (r(22), Z0, ONE)}
TH_DARK = 0.06                        # escala da fornalha do peito no trono dormente


def _tclip(arm, name, end, keys, loop=False, base=TH_FIG):
    """_sclip com a pose-base somada: rot e loc somam, escala multiplica; osso da base sem chave fica na base o clipe todo."""
    full = dict(keys)
    for b, (br, bl, bs) in base.items():
        ks = [k if len(k) > 3 else tuple(k) + (ONE,) for k in (keys.get(b) or [])]
        ks = [(k[0], tuple(a + q for a, q in zip(k[1], br)), tuple(a + q for a, q in zip(k[2], bl)), tuple(a * q for a, q in zip(k[3], bs))) for k in ks]
        if not ks or ks[0][0] > 1:
            ks.insert(0, (1, br, bl, bs))
        if ks[-1][0] < end:
            ks.append((end,) + tuple(ks[-1][1:]) if name == "die" else (end, br, bl, bs))
        full[b] = ks
    _sclip(arm, name, end, full, loop)


def red_throne(cid="mob_red_throne"):
    arm = mk.lp.make_armature("rig_" + cid, TH_BONES)
    M = _mats(cid)
    P = _Parts(cid)
    # o que nunca se mexe: degraus, assento, coxas e canelas (as pernas da figura são os pilares da frente), pilares dos apoios
    P.add("root", _floor(_slab("step0", (0, -0.1, 0.13), (4.2, 4.0, 0.26), M["bronze_d"], (0.96, 0.96))), _slab("step1", (0, 0.0, 0.38), (3.6, 3.3, 0.26), M["iron"], (0.96, 0.96)),
          _slab("seat", (0, 0.25, 0.9), (2.3, 1.9, 0.8), M["bronze"], (0.97, 0.97)), _slab("seat_top", (0, 0.2, 1.33), (2.4, 2.0, 0.1), M["brass"]),
          _slab("back_base", (0, 1.25, 1.0), (2.9, 0.5, 1.1), M["bronze_d"], (0.94, 0.9)))
    for sd in (1, -1):
        P.add("root", _slab("thigh%d" % sd, (sd * 0.72, -0.3, 1.58), (0.6, 1.5, 0.42), M["bronze"], (0.94, 1.0), 0.03),
              _slab("shin%d" % sd, (sd * 0.72, -1.08, 0.98), (0.52, 0.5, 0.96), M["bronze_d"], (1.1, 1.08)),
              _plate("knee%d" % sd, (sd * 0.72, -1.12, 1.56), (0.36, 0.34, 0.3), M["brass"]),
              _slab("foot%d" % sd, (sd * 0.72, -1.48, 0.62), (0.56, 0.7, 0.24), M["iron"], (0.9, 0.86)),
              _crack("knee_c%d" % sd, [(sd * 0.5, -1.36, 1.4), (sd * 0.72, -1.4, 1.3), (sd * 0.94, -1.36, 1.4)], M, 0.035),
              _slab("rest_post%d" % sd, (sd * 1.5, -0.86, 0.98), (0.4, 0.4, 0.98), M["iron"], (0.82, 0.82)),
              _slab("rest_post_b%d" % sd, (sd * 1.5, 0.6, 0.98), (0.4, 0.4, 0.98), M["iron"], (0.82, 0.82)))
    for k, (x, y) in enumerate(((-1.75, -1.7), (1.75, -1.7), (-1.5, 1.5), (1.5, 1.5))):          # lâminas fincadas nos cantos do degrau
        P.add("root", _shard("stuck%d" % k, (x, y, 0.24), (0.1 * (1 if x < 0 else -1), 0.05, 1), (1, 0.3, 0), 0.7 + 0.2 * (k % 2), 0.22, 0.05, M["iron_l"], k))
    # o tronco/espaldar: laje alta que afina, três caneluras, ombros em bloco, a boca da fornalha no peito
    P.add("torso", _slab("back", (0, 0.86, 2.45), (2.5, 0.52, 2.34), M["bronze"], (0.86, 0.9), 0.03),
          _slab("panel", (0, 0.58, 2.5), (1.5, 0.08, 1.7), M["bronze_d"], (0.84, 1.0)),
          ck.box("furnace", (0.66, 0.08, 0.66), (0, 0.55, 2.5), M["ink"]), _ring("furnace_rim", (0, 0.52, 2.5), 0.44, 0.06, M["brass"], 8, 4, ((1, 0, 0), (0, 0, 1))),
          _slab("collar", (0, 0.85, 3.6), (1.2, 0.56, 0.16), M["iron"], (0.8, 0.9)), ck.tube("neckpit", (0, 0.85, 3.66), (0, 0.85, 3.7), 0.34, 0.34, M["ink"], 10))
    for k, x in enumerate((-0.52, 0.52)):
        P.add("torso", _slab("flute%d" % k, (x, 0.53, 2.5), (0.12, 0.05, 1.5), M["iron"], (1.0, 1.0)))
    for sd in (1, -1):
        P.add("torso", _slab("shoulder%d" % sd, (sd * 1.42, 0.85, 3.38), (0.8, 0.74, 0.62), M["bronze_d"], (0.8, 0.86), 0.04),
              _rivets("sh_rv%d" % sd, [(sd * 1.42 + dx, 0.47, 3.3) for dx in (-0.22, 0.0, 0.22)], 0.05, M["brass"]),
              _crack("back_c%d" % sd, [(sd * 0.95, 0.6, 3.3), (sd * 0.86, 0.58, 2.9), (sd * 1.0, 0.59, 2.5), (sd * 0.9, 0.6, 2.0)], M, 0.035))
    P.add("core", ck.box("fire", (0.6, 0.06, 0.6), (0, 0.53, 2.5), M["ember"]), mk.blob("fire1", 1.0, (0.06, 0.5, 2.46), M["ember_l"], (0.16, 0.03, 0.16), 1))
    # a coroa: aro de bronze + sete lâminas quebradas desiguais; a gota suspensa no meio (o deus não tem rosto)
    cc = V((0, 0.85, 3.72))
    P.add("crown", _ring("band", cc, 0.5, 0.07, M["brass"], 12, 5))
    for i, (a, h) in enumerate(TH_CROWN):
        d = V((c(a), s(a), 0))
        P.add("crown", _shard("blade%d" % i, cc + d * 0.5 + V((0, 0, -0.04)), V((d.x * 0.24, d.y * 0.24, 1)), V((-d.y, d.x, 0)), h, 0.3, 0.06, M["iron_l" if i % 3 else "brass"], i))
    P.add("drop", _drop("drop", (0, 0.85, 3.98), 0.2, M["brass_p"]), _crack("drop_c", [(0.06, 0.67, 4.06), (0.0, 0.64, 3.94), (0.05, 0.67, 3.84)], M, 0.022, True),
          mk.blob("drop_glow", 0.07, (0, 0.85, 3.8), M["ember_l"], (1, 1, 0.6), 1))
    # braços longos: o braço é a coluna do espaldar, o antebraço é o apoio do trono, a mão fecha a ponta do apoio
    for sd, n in ((1, "r"), (-1, "l")):
        x = sd * 1.5
        P.add("arm_" + n, _slab("up_" + n, (x, 0.85, 2.5), (0.5, 0.5, 1.56), M["bronze"], (1.1, 1.1), 0.03),
              _ring("up_band_" + n, (x, 0.85, 2.9), 0.36, 0.05, M["brass"], 8, 4))
        P.add("fore_" + n, mk.blob("el_" + n, 0.34, (x, 0.85, 1.72), M["iron_l"], (1, 1, 1), 2),
              _ring("el_glow_" + n, (x, 0.48, 1.72), 0.27, 0.05, M["ember"], 8, 4, ((1, 0, 0), (0, 0, 1))),
              _prism("fo_" + n, [V((x - 0.26, 0.5, 1.5)), V((x + 0.26, 0.5, 1.5)), V((x + 0.26, 0.5, 1.94)), V((x - 0.26, 0.5, 1.94))], (0, 0.5, 0), (0, -1.3, 0), M["bronze_d"]),
              _slab("fo_plate_" + n, (x, -0.4, 1.96), (0.6, 1.5, 0.08), M["brass"]),
              _rivets("fo_rv_" + n, [(x + sd * 0.27, y, 1.72) for y in (0.1, -0.4, -0.9)], 0.05, M["brass"]))
        P.add("hand_" + n, mk.blob("wr_" + n, 0.3, (x, -1.3, 1.72), M["iron_l"], (1, 1, 1), 1),
              _slab("palm_" + n, (x, -1.62, 1.72), (0.62, 0.5, 0.5), M["bronze"], (0.94, 0.94), 0.03))
        for k in (-1, 0, 1):          # três dedos em gancho, fechados sobre a ponta do apoio
            P.add("hand_" + n, _slab("fng_%s%d" % (n, k), (x + k * 0.2, -1.94, 1.66), (0.17, 0.3, 0.4), M["iron"], (0.8, 0.7)),
                  mk.cone("nail_%s%d" % (n, k), (x + k * 0.2, -2.0, 1.52), (x + k * 0.2, -1.96, 1.22), 0.07, M["iron_l"], 4))
        P.add("hand_" + n, _slab("thumb_" + n, (x - sd * 0.36, -1.6, 1.62), (0.16, 0.32, 0.3), M["iron"], (0.8, 0.8)))
    P.finish(arm)
    _th_clips(arm)
    sb._plant(arm, cid)
    return arm


def _th_clips(arm):
    def arms(seq):
        """seq = [(quadro, braço frente°, antebraço sobe°, abre°[, mão°[, yaw]])] nos dois braços (espelhados), somados à pose-base."""
        d = {}
        for n in ("r", "l"):
            d.update(one(n, seq))
        return d

    def one(n, seq):
        sd = 1 if n == "r" else -1
        return {"arm_" + n: [(q[0], r(-q[1], sd * (q[5] if len(q) > 5 else 0), sd * q[3]), Z0) for q in seq], "fore_" + n: [(q[0], r(-q[2]), Z0) for q in seq],
                "hand_" + n: [(q[0], r(-(q[4] if len(q) > 4 else 0)), Z0) for q in seq]}

    crown = lambda seq: [(f, r(0, yw, 0), (0, up, 0)) for f, up, yw in seq]
    drop = lambda seq: _sc(seq)
    # o trono dormente: tudo no repouso da malha, só um resto de brasa no peito
    _sclip(arm, "idle_throne", 48, {"core": [(f, Z0, Z0, (TH_DARK * (1 + 0.3 * s((f - 1) / 47 * math.tau)),) * 3) for f in list(range(1, 48, 4)) + [48]]}, loop=True)
    # rise: estremece, a fornalha acende, o tronco desencosta, os braços saem dos apoios, a coroa sobe e a gota acende
    F = TH_FIG
    mix = lambda b, t: (tuple(v * t for v in F[b][0]), tuple(v * t for v in F[b][1]), tuple(1 + (v - 1) * t for v in F[b][2]))
    K = lambda f, b, t, dr=Z0, dl=Z0: (f, tuple(a + q for a, q in zip(mix(b, t)[0], dr)), tuple(a + q for a, q in zip(mix(b, t)[1], dl)), mix(b, t)[2])
    rise = {"torso": [(1, Z0, Z0, ONE), (5, r(-1.5), Z0, ONE), (7, r(1), Z0, ONE), (9, r(-1.5), Z0, ONE), (12, Z0, Z0, ONE), K(22, "torso", 0.5), K(30, "torso", 1.15), K(38, "torso", 0.96), K(48, "torso", 1.0)],
            "core": [(1, Z0, Z0, (TH_DARK,) * 3), (8, Z0, Z0, (0.3,) * 3), (14, Z0, Z0, (1.5,) * 3), (22, Z0, Z0, (1.1,) * 3), (32, Z0, Z0, (1.4,) * 3), (48, Z0, Z0, ONE)],
            "crown": [(1, Z0, Z0, ONE), (22, Z0, Z0, ONE), K(34, "crown", 1.25, r(0, 120, 0)), K(42, "crown", 0.95, r(0, 330, 0)), K(48, "crown", 1.0, r(0, 360, 0))],
            "drop": [(1, Z0, Z0, ONE), (24, Z0, Z0, ONE), (34, Z0, Z0, (1.7,) * 3), (48, Z0, Z0, F["drop"][2])]}
    for n in ("r", "l"):
        sd = 1 if n == "r" else -1
        rise["arm_" + n] = [(1, Z0, Z0, ONE), (14, Z0, Z0, ONE), K(24, "arm_" + n, 0.5, r(0, 0, sd * 8)), K(32, "arm_" + n, 1.3, r(0, 0, sd * 8)), K(40, "arm_" + n, 0.95), K(48, "arm_" + n, 1.0)]
        rise["fore_" + n] = [(1, Z0, Z0, ONE), (16, Z0, Z0, ONE), K(26, "fore_" + n, 0.2, r(-30)), K(34, "fore_" + n, 0.8, r(-42)), K(42, "fore_" + n, 1.0, r(6)), K(48, "fore_" + n, 1.0)]
        rise["hand_" + n] = [(1, Z0, Z0, ONE), (16, r(-6), Z0, ONE), K(26, "hand_" + n, 0.3, r(-40)), K(36, "hand_" + n, 1.0, r(-30)), K(48, "hand_" + n, 1.0)]
    _sclip(arm, "rise", 48, rise)
    idle = dict({"torso": _loop(64, 4, lambda ph: (r(1.2 * s(ph)), (0, 0.02 * s(ph), 0))),
                 "crown": _loop(64, 4, lambda ph: (r(0, 8 * s(ph), 0), (0, 0.06 * s(ph + 0.8), 0))),
                 "drop": [(f, r(0, -30 * s((f - 1) / 63 * math.tau), 0), (0, 0.03 * s((f - 1) / 63 * math.tau * 2), 0)) for f in list(range(1, 64, 4)) + [64]],
                 "core": _pulse(64, 0.08, 4, 0.0, 2)},
                **{k: _loop(64, 4, lambda ph, sg=(1 if "_r" in k else -1): (r(-2 * s(ph + 0.4), 0, sg * 1.5 * s(ph)), Z0)) for k in ("arm_r", "arm_l")})
    _tclip(arm, "idle", 64, idle, loop=True)
    _tclip(arm, "run", 64, idle, loop=True)             # não sai do lugar
    G = {}
    # golpe (5): o braço direito sobe e desce de mão aberta à frente do trono
    G["strike"] = (dict({"torso": [(3, r(-6, -8), Z0), (5, r(12, 10), Z0), (9, r(9, 8), Z0), (16, Z0, Z0)],
                         "crown": crown([(3, 0.1, -20), (5, -0.06, 30), (16, 0, 0)]), "core": _sc([(3, 1.3), (5, 0.9), (10, 1.1), (16, 1.0)])},
                        **one("r", [(3, 96, 30, 6, -30), (5, 16, -14, 0, 24), (9, 14, -12, 0, 20), (16, 0, 0, 0, 0)])), 5, 18)
    # empurrão (5): os dois braços recolhem e empurram para a frente
    G["lunge"] = (dict({"torso": [(3, r(-8), Z0), (5, r(14), Z0), (9, r(11), Z0), (17, Z0, Z0)],
                        "crown": crown([(3, 0.12, 0), (5, -0.08, 0), (17, 0, 0)]), "core": _sc([(3, 1.4), (5, 0.9), (17, 1.0)])},
                       **arms([(3, 10, 60, 10, -30), (5, 50, -6, -4, -50), (9, 46, -4, -4, -46), (17, 0, 0, 0, 0)])), 5, 20)
    # sentença (10): os dois punhos por cima da coroa e no degrau
    G["ground"] = (dict({"torso": [(5, r(-8), Z0), (8, r(-12), (0, 0.06, 0)), (10, r(14), (0, -0.04, 0)), (14, r(11), (0, -0.03, 0)), (22, Z0, Z0)],
                         "crown": crown([(5, 0.2, 60), (8, 0.34, 140), (10, -0.1, 180), (22, 0, 360)]), "drop": drop([(8, 1.5), (10, 0.9), (16, 1.2), (22, 1.0)]),
                         "core": _sc([(5, 1.2), (8, 1.6), (10, 0.8), (16, 1.1), (22, 1.0)])},
                        **arms([(5, 70, 40, 8, -20), (8, 118, 46, 12, -30), (10, 12, -18, 4, 26), (14, 10, -16, 4, 22), (22, 0, 0, 0, 0)])), 10, 24)
    # o chamado (7): braços abertos, a coroa sobe girando, a gota e a fornalha acendem
    G["shout"] = (dict({"torso": [(4, r(-8), (0, 0.04, 0)), (7, r(-13), (0, 0.08, 0)), (14, r(-10), (0, 0.06, 0)), (21, Z0, Z0)],
                        "crown": crown([(4, 0.2, 40), (7, 0.5, 120), (10, 0.44, 200), (14, 0.5, 280), (21, 0, 360)]),
                        "drop": drop([(4, 1.2), (7, 1.7), (10, 1.4), (14, 1.65), (21, 1.0)]), "core": _sc([(4, 1.2), (7, 1.6), (10, 1.35), (14, 1.55), (21, 1.0)])},
                       **arms([(4, 20, 10, 20, -10), (7, 40, 20, 46, -30), (14, 36, 18, 42, -26), (21, 0, 0, 0, 0)])), 7, 24)
    # varrida (8): o braço direito estendido varre a frente do trono de fora para dentro
    G["spin"] = (dict({"torso": [(4, r(2, 16), Z0), (8, r(8, -16), Z0), (12, r(8, -20), Z0), (21, Z0, Z0)],
                       "crown": crown([(4, 0.06, 30), (8, 0, -40), (21, 0, 0)]), "core": _sc([(4, 1.2), (8, 0.9), (14, 1.0)])},
                      **one("r", [(4, 40, 16, 40, 0, 30), (8, 44, 4, 6, 10, -34), (12, 42, 4, 0, 10, -48), (21, 0, 0, 0, 0, 0)])), 8, 24)
    # guarda (6): os antebraços cruzam de pé na frente do peito
    G["brace"] = (dict({"torso": [(6, r(-6), Z0), (12, r(-6), Z0)], "crown": crown([(6, -0.2, 0), (12, -0.2, 0)]), "core": _sc([(6, 0.7), (12, 0.7)])},
                       **arms([(6, 26, 74, -14, -10, -8), (12, 25, 72, -14, -10, -8)])), 6, 18)
    _families(arm, G, clip=_tclip)
    # Muralha de Escudos (EntityView._sig_base: guard_wall em laço, wall_counter com o impacto no 10)
    wall = arms([(1, 26, 74, -14, -10, -8), (24, 28, 76, -15, -10, -8), (48, 26, 74, -14, -10, -8)])
    _tclip(arm, "guard_wall", 48, dict({"torso": [(1, r(-6), Z0), (24, r(-5), Z0), (48, r(-6), Z0)], "crown": crown([(1, -0.2, 0), (48, -0.2, 0)]),
                                        "core": [(1, Z0, Z0, (0.7,) * 3), (24, Z0, Z0, (0.8,) * 3), (48, Z0, Z0, (0.7,) * 3)]}, **wall), loop=True)
    _tclip(arm, "wall_counter", 24, dict({"torso": [(1, r(-6), Z0), (6, r(-12), Z0), (10, r(13), Z0), (14, r(10), Z0), (23, Z0, Z0)],
                                          "crown": crown([(1, -0.2, 0), (6, 0.3, 90), (10, -0.08, 180), (23, 0, 360)]),
                                          "core": _sc([(1, 0.7), (6, 1.6), (10, 0.9), (16, 1.1), (23, 1.0)])},
                                         **arms([(1, 26, 74, -14, -10, -8), (6, 60, 80, 10, -20, 0), (10, 30, -16, 40, 20, 30), (14, 28, -14, 38, 18, 28), (23, 0, 0, 0, 0, 0)])))
    _tclip(arm, "dash", 12, {"torso": [(3, r(6), Z0), (9, r(6), Z0)]})
    _tclip(arm, "jump", 14, {"torso": [(3, r(3), (0, -0.04, 0)), (7, r(-5), (0, 0.1, 0)), (11, r(3), Z0)], "crown": crown([(7, 0.3, 0)])})
    _tclip(arm, "hit", 10, dict({"torso": [(2, r(-7, 0, 3), Z0), (5, r(3, 0, -1), Z0), (9, Z0, Z0)], "crown": crown([(2, 0.16, 16), (6, -0.04, -6), (9, 0, 0)]),
                                 "drop": drop([(2, 0.7), (6, 1.1), (9, 1.0)]), "core": _sc([(2, 0.7), (5, 1.2), (9, 1.0)])},
                                **arms([(2, -8, 10, 8, 0), (6, 2, -2, 0, 0), (9, 0, 0, 0, 0)])))
    # die: a fornalha falha, o tronco cai de volta no encosto, os braços voltam aos apoios, a coroa tomba e a gota apaga: sobra um trono vazio
    inv = lambda b: (tuple(-v for v in TH_FIG[b][0]), tuple(-v for v in TH_FIG[b][1]))
    die = {"torso": [(5, r(10), Z0), (10, r(14, 0, 3), Z0), (20, inv("torso")[0], inv("torso")[1]), (23, r(-11), inv("torso")[1]), (26, inv("torso")[0], inv("torso")[1])],
           "core": _sc([(5, 1.5), (9, 0.6), (12, 1.3), (16, 0.4), (22, TH_DARK)]),
           "crown": [(5, r(0, 40, 0), (0, 0.2, 0)), (14, r(10, 120, 0), (0, 0.0, 0)), (22, r(60, 150, 0), (0, -0.6, 0.4)), (27, r(86, 160, 0), (0, -0.72, 0.9)), (30, r(80, 160, 0), (0, -0.7, 0.9)),
                     (33, r(86, 160, 0), (0, -0.72, 0.9))],
           "drop": _sc([(5, 1.3), (14, 0.9), (22, 0.5), (28, 0.3)])}
    for n in ("r", "l"):
        die["arm_" + n] = [(5, r(-10), Z0), (12, r(-6), Z0), (20, inv("arm_" + n)[0], Z0), (26, inv("arm_" + n)[0], Z0)]
        die["fore_" + n] = [(5, r(-16), Z0), (12, r(10), Z0), (21, inv("fore_" + n)[0], Z0), (24, r(-14), Z0), (27, inv("fore_" + n)[0], Z0)]
        die["hand_" + n] = [(5, r(-10), Z0), (22, inv("hand_" + n)[0], Z0), (27, inv("hand_" + n)[0], Z0)]
    _tclip(arm, "die", 36, die)


# ---------------------------------------------------------------------------
# lacaios-prop das mecânicas (parados)
# ---------------------------------------------------------------------------
PROP_TABLE = {"pulse": (("cast", 10), ("cast_ground", 10), ("summon", 11), ("shout", 7), ("attack", 5))}
PEOPLES = ((0.3, 0.42, 0.62), (0.4, 0.5, 0.3), (0.26, 0.5, 0.4), (0.62, 0.42, 0.52))        # humanos, clãs livres, elfos, Lumeria (tons foscos)
BRAZIER_BONES = {"root": ((0, 0, 0), (0, 0, 0.2), None), "body": _up((0, 0, 0.8), "root"), "core": _up((0, 0, 1.12), "body")}


def alliance_brazier(cid="mob_alliance_brazier"):
    """Braseiro da Aliança (arena do Campeão Eterno): pedra clara, chama FRIA (chão seguro), uma flâmula por povo."""
    arm = mk.lp.make_armature("rig_" + cid, BRAZIER_BONES)
    M = _mats(cid)
    cold = ck.mat("glow_%s_cold" % cid, COLD, 0.4, 1.5)
    cold_l = ck.mat("glow_%s_cold_l" % cid, COLD_L, 0.4, 1.5)
    P = _Parts(cid)
    P.add("root", _floor(_flat(_lathe("plinth", [(0.86, 0.0), (0.8, 0.16), (0.56, 0.2), (0.4, 0.34)], M["stone_d"], 8))),
          _flat(_lathe("column", [(0.34, 0.3), (0.26, 0.5), (0.3, 0.84), (0.42, 0.9)], M["stone"], 8)))
    for k, a in enumerate((0.785, 2.356, 3.927, 5.498)):          # quatro flâmulas dos povos em hastes curtas na borda do pedestal
        d = V((c(a), s(a), 0))
        t = V((-d.y, d.x, 0))
        cm = ck.mat("m_%s_flag%d" % (cid, k), PEOPLES[k], 0.9)
        P.add("root", ck.tube("pole%d" % k, d * 0.74 + V((0, 0, 0.1)), d * 0.8 + V((0, 0, 1.1)), 0.028, 0.022, M["iron_l"], 5),
              _flat(ck.blade("flag%d" % k, d * 0.8 + V((0, 0, 1.06)) + t * 0.02, d * 0.82 + V((0, 0, 0.56)) + t * 0.2, 0.3, 0.03, cm, t, 0.25)),
              mk.blob("knob%d" % k, 0.045, d * 0.8 + V((0, 0, 1.12)), M["brass"], (1, 1, 1), 1))
    P.add("body", _lathe("bowl", [(0.3, 0.86), (0.56, 0.96), (0.7, 1.12), (0.62, 1.12), (0.5, 1.02), (0.3, 0.96)], M["stone"], 10),
          _ring("rim", (0, 0, 1.12), 0.66, 0.045, M["brass"], 10, 4))
    P.add("core", _dome("embers", (0, 0, 1.04), (0.54, 0.54, 0.1), cold, 2, 0.0),
          _vine("flame0", [(0, 0, 1.08), (0.06, 0.02, 1.34), (-0.04, 0.0, 1.6), (0.02, 0, 1.84)], 0.22, 0.02, cold, 6, 3),
          _vine("flame1", [(0.2, 0.1, 1.08), (0.24, 0.14, 1.28), (0.16, 0.1, 1.48)], 0.12, 0.015, cold_l, 5, 3),
          _vine("flame2", [(-0.18, -0.14, 1.08), (-0.24, -0.16, 1.24), (-0.18, -0.1, 1.42)], 0.11, 0.015, cold_l, 5, 3),
          _vine("flame3", [(0, 0, 1.1), (0.02, 0.0, 1.3), (0, 0, 1.5)], 0.11, 0.02, cold_l, 5, 3))
    P.finish(arm)
    grow = lambda seq: [(f, r(0, yw, 0), Z0, (1 + (v - 1) * 0.25, v, 1 + (v - 1) * 0.25)) for f, v, yw in seq]
    lp_ = [(f, r(0, 20 * s((f - 1) / 47 * math.tau), 0), Z0, (1, 1 + 0.12 * s((f - 1) / 47 * math.tau * 3), 1)) for f in list(range(1, 48, 3)) + [48]]
    _sclip(arm, "idle", 48, {"core": lp_}, loop=True)
    _sclip(arm, "run", 48, {"core": lp_}, loop=True)
    G = {"pulse": ({"core": grow([(4, 0.8, -20), (10, 1.9, 60), (13, 1.5, 100), (16, 1.7, 140), (22, 1.0, 180)]),
                    "body": [(4, Z0, Z0, (1.02, 0.97, 1.02)), (10, Z0, (0, 0.02, 0), (0.98, 1.04, 0.98)), (14, Z0, Z0, ONE)]}, 10, 24)}
    _families(arm, G, table=PROP_TABLE)
    _sclip(arm, "hit", 10, {"core": grow([(2, 0.6, 20), (5, 1.3, -10), (9, 1.0, 0)]), "body": [(2, r(3, 0, 3), Z0), (5, r(-2, 0, -1), Z0), (9, Z0, Z0)]})
    _sclip(arm, "die", 22, {"core": [(4, Z0, Z0, (1.2, 1.6, 1.2)), (10, Z0, Z0, (0.8, 0.5, 0.8)), (16, Z0, Z0, (0.3, 0.1, 0.3)), (20, Z0, Z0, (0.05, 0.02, 0.05))],
                            "body": [(4, r(2), Z0), (10, r(-1), Z0), (14, Z0, Z0)]})
    sb._plant(arm, cid)
    return arm


BANNER_BONES = {"root": ((0, 0, 0), (0, 0, 0.2), None), "body": _up((0, 0, 0.3), "root"), "cloth": _up((0, 0, 3.3), "body"), "core": _up((0, 0, 0.3), "root")}


def hungry_banner(cid="mob_hungry_banner"):
    """A Bandeira Faminta fincada (Hargo): mastro torto num monte de cinza, pano rasgado com o símbolo, aro de lâminas no pé."""
    import oaths_mobs
    arm = mk.lp.make_armature("rig_" + cid, BANNER_BONES)
    M = _mats(cid)
    P = _Parts(cid)
    P.add("root", _floor(_dome("mound", (0, 0, 0.0), (0.7, 0.7, 0.22), M["ash"], 2, 0.0)), _floor(_dome("mound2", (0.2, 0.1, 0.0), (0.44, 0.4, 0.28), M["ash_d"], 2, 0.0)))
    for i, (a, h) in enumerate(((0.4, 0.4), (1.7, 0.56), (2.9, 0.36), (4.1, 0.6), (5.3, 0.44))):       # o aro de lâminas quebradas no pé
        d = V((c(a), s(a), 0))
        P.add("root", _shard("ring%d" % i, d * 0.62 + V((0, 0, 0.04)), V((d.x * 0.3, d.y * 0.3, 1)), V((-d.y, d.x, 0)), h, 0.2, 0.045, M["iron_l" if i % 2 else "brass"], i))
    P.add("core", mk.blob("ember0", 0.11, (0.26, -0.2, 0.2), M["ember"], (1, 1, 0.6), 1), mk.blob("ember1", 0.08, (-0.3, 0.1, 0.18), M["ember_l"], (1, 1, 0.6), 1),
          mk.blob("ember2", 0.07, (0.05, 0.34, 0.2), M["ember"], (1, 1, 0.6), 1))
    top = 3.3
    P.add("body", ck.tube("pole", (0, 0, 0.2), (0, 0, top + 0.16), 0.06, 0.045, M["iron"], 6), ck.tube("bar", (-0.62, 0, top), (0.62, 0, top), 0.04, 0.04, M["iron"], 6),
          _drop("finial", (0, 0, top + 0.26), 0.1, M["brass_p"]), ck.tube("ferrule", (0, 0, 0.24), (0, 0, 0.5), 0.085, 0.07, M["bronze_d"], 6),
          mk.blob("end_r", 0.06, (0.62, 0, top), M["brass"], (1, 1, 1), 1), mk.blob("end_l", 0.06, (-0.62, 0, top), M["brass"], (1, 1, 1), 1))
    P.add("cloth", _flat(oaths_mobs._cloth("cloth_a", (-0.58, 0, top - 0.03), (0.58, 0, top - 0.03), 0.9, M["cloth"], folds=3, depth=0.05, teeth=3, tooth=0.0)),
          _flat(oaths_mobs._cloth("cloth_b", (-0.58, 0, top - 0.9), (0.2, 0, top - 0.9), 0.5, M["cloth_d"], folds=2, depth=0.05, teeth=2, tooth=0.22)),
          _flat(ck.blade("rag", (0.34, 0.0, top - 0.9), (0.52, 0.04, top - 1.62), 0.2, 0.03, M["rust"], (1, 0, 0), 0.2)))
    for side in (-1, 1):
        P.add("cloth", _crown_flat("sym%d" % (side > 0), (0, side * 0.075, top - 0.5), 0.56, M, side))
    P.finish(arm)
    sway = {"body": _loop(56, 4, lambda ph: (r(1.5 * s(ph), 0, 1.0 * s(ph + 1.0)), Z0)), "cloth": _loop(56, 4, lambda ph: (r(3 * s(2 * ph), 5 * s(ph), 0), Z0)),
            "core": _pulse(56, 0.12, 4, 0.0, 3)}
    _sclip(arm, "idle", 56, sway, loop=True)
    _sclip(arm, "run", 56, sway, loop=True)
    G = {"pulse": ({"body": [(4, r(-3), Z0), (10, r(4), Z0), (14, r(-2), Z0), (20, Z0, Z0)],
                    "cloth": [(4, r(-8, -14, 0), Z0), (10, r(12, 20, 0), Z0, (1.12, 1.06, 1.12)), (14, r(-4, -8, 0), Z0), (20, Z0, Z0)],
                    "core": _sc([(4, 0.8), (10, 1.6), (14, 1.3), (22, 1.0)])}, 10, 24)}
    _families(arm, G, table=PROP_TABLE)
    _sclip(arm, "hit", 10, {"body": [(2, r(6, 0, 5), Z0), (5, r(-3, 0, -2), Z0), (9, Z0, Z0)], "cloth": [(2, r(-10, 16, 0), Z0), (6, r(4, -6, 0), Z0), (9, Z0, Z0)]})
    _sclip(arm, "die", 24, {"body": [(4, r(-5), Z0), (12, r(40, 0, 10), Z0), (17, r(84, 0, 14), (0, -0.06, 0)), (19, r(80, 0, 14), (0, -0.06, 0)), (21, r(84, 0, 14), (0, -0.06, 0))],
                            "cloth": [(12, r(-10, 20, 0), Z0), (17, r(-6, 30, 0), Z0, (1, 0.8, 1))], "core": _sc([(4, 1.4), (12, 0.6), (20, 0.1)])})
    sb._plant(arm, cid)
    return arm


# ---------------------------------------------------------------------------
# Corcel de Bronze (montaria; molde do mob_horse: mesmos ossos, clipes idle/walk/run, sela no mesmo lugar)
# ---------------------------------------------------------------------------
STEED_BODY = (0.3, 0.26, 0.15)          # Corcel: chapa escura de bronze envelhecido (o BRONZE_D dos Votivos, 0.29/0.2/0.11, lia marrom no toon)


def bronze_steed(cid="mob_mount_bronze_steed"):
    import mvp_mounts as mm
    h = mk.HIP
    arm = mk.lp.make_armature("rig_" + cid, mk.horse_bones())
    M = _mats(cid)
    coat = mm._ma_mat("tint", vm.BRONZE, 0.55, force=True)          # as chapas (o jogo pinta: Balance.MOUNT_DYES)
    cloth = mm._ma_mat("tint2", vm.CLOTH, 0.9, force=True)          # a manta
    dark, iron, iron_l, brass, ember, ember_l = M["bronze_d"], M["iron_d"], M["iron_l"], M["brass"], M["ember"], M["ember_l"]
    dark = ck.mat("m_%s_body" % cid, STEED_BODY, 0.6)             # tronco/pernas: bronze velho puxado para o verde (não marrom)
    blob = mk.blob
    parts = []
    add = lambda bone, *objs: parts.extend((o, bone) for o in objs)
    fl = _flat
    # tronco: barril estreito como o do cavalo (as pernas do cavaleiro aparecem), em chapas rebitadas + ventre escuro
    pts = [((0, 0.42, h + 0.1), (0.14, 0.17)), ((0, 0.1, h + 0.1), (0.15, 0.19)), ((0, -0.24, h + 0.1), (0.16, 0.2)), ((0, -0.4, h + 0.12), (0.13, 0.17))]
    add("body", mk.skin_body("bs_barrel", pts, [(0, 1), (1, 2), (2, 3)], dark),
        blob("bs_chest", 0.165, (0, -0.39, h + 0.06), coat, (0.97, 0.9, 1.12), 2), blob("bs_rump", 0.175, (0, 0.38, h + 0.14), coat, (1.0, 1.0, 0.95), 2),
        fl(_plate("bs_croup", (0, 0.36, h + 0.2), (0.18, 0.2, 0.13), coat)), fl(_plate("bs_wither", (0, -0.3, h + 0.22), (0.16, 0.14, 0.1), coat)),
        blob("bs_vent", 1.0, (0, -0.545, h + 0.08), M["ink"], (0.07, 0.03, 0.09), 1), blob("bs_vent_fire", 1.0, (0, -0.552, h + 0.08), ember, (0.05, 0.02, 0.07), 1))
    for sx in (-1, 1):
        add("body", _rivets("bs_rv%d_" % sx, [(sx * 0.165, y, h + 0.19) for y in (-0.36, 0.22, 0.34, 0.46)], 0.016, brass),
            _crack("bs_seam%d" % sx, [(sx * 0.15, -0.5, h + 0.16), (sx * 0.175, -0.42, h + 0.06), (sx * 0.15, -0.36, h - 0.04)], M, 0.011))
    for k in range(2):                                              # barras do respiro do peito
        add("body", ck.tube("bs_ventbar%d" % k, ((k - 0.5) * 0.05, -0.565, h + 0.01), ((k - 0.5) * 0.05, -0.565, h + 0.15), 0.008, 0.008, iron, 4))
    # pescoço: três anéis de chapa sobrepostos; crina = fileira de lâminas quebradas curtas (o símbolo, baixo: não toca o cavaleiro)
    n0, n1 = V((0, -0.42, h + 0.16)), V((0, -0.57, h + 0.52))
    add("neck", ck.tube("bs_neck", n0, n1, 0.115, 0.082, dark, 10), blob("bs_neck_base", 0.13, n0 + V((0, 0.02, 0.02)), coat, (0.95, 1.1, 1.0), 2))
    for k in range(3):
        a, b = n0.lerp(n1, 0.12 + k * 0.28), n0.lerp(n1, 0.36 + k * 0.28)
        add("neck", fl(ck.tube("bs_gorget%d" % k, a, b, 0.132 - k * 0.012, 0.112 - k * 0.012, coat, 8)))
    for k in range(6):
        t = 0.08 + k * 0.17
        p = n0.lerp(n1, t) + V((0, 0.085 - 0.02 * t, 0.05 - 0.02 * t))
        add("neck", _shard("bs_mane%d" % k, p, (0, 0.55, 0.75), (0, -0.4, 1.0), 0.1 + 0.035 * (k % 3), 0.07, 0.014, iron_l if k % 2 else brass, k))
    # cabeça: testeira em cunha, focinho de chapa, olhos em fenda de brasa, narinas acesas, duas aletas no lugar das orelhas
    hc = V((0, -0.67, h + 0.56))
    add("head", blob("bs_skull", 1.0, hc, coat, (0.105, 0.125, 0.115), 2), fl(ck.tube("bs_snout", hc + V((0, -0.08, -0.03)), hc + V((0, -0.33, -0.11)), 0.092, 0.062, dark, 6)),
        fl(_plate("bs_chanfron", hc + V((0, -0.1, 0.03)), (0.075, 0.2, 0.06), coat)), blob("bs_muzzle", 0.064, hc + V((0, -0.33, -0.11)), iron, (1, 0.8, 0.85), 1),
        _drop("bs_mark", hc + V((0, -0.1, 0.092)), 0.022, M["brass_p"], 0.6, 1))
    for sx in (-1, 1):
        add("head", fl(ck.blade("bs_ear%d" % sx, hc + V((sx * 0.06, 0.05, 0.08)), hc + V((sx * 0.09, 0.12, 0.22)), 0.06, 0.014, iron_l, (0, 1, 0.3), 0.4)),
            blob("bs_eye%d" % sx, 1.0, hc + V((sx * 0.093, -0.05, 0.03)), ember_l, (0.014, 0.036, 0.015), 1),
            blob("bs_nostril%d" % sx, 0.016, hc + V((sx * 0.034, -0.385, -0.1)), ember, (1, 1, 1), 1))
    # rabo: toco de ferro e três lâminas longas no lugar da crina
    add("tail", ck.tube("bs_dock", V((0, 0.5, h + 0.2)), V((0, 0.6, h + 0.08)), 0.05, 0.042, iron, 8))
    for k, (dx, ln) in enumerate(((-0.04, 0.34), (0.0, 0.42), (0.04, 0.36))):
        add("tail2", fl(ck.blade("bs_tail%d" % k, V((dx, 0.6, h + 0.1)), V((dx * 2.2, 0.6 + ln * 0.24, h + 0.1 - ln)), 0.075, 0.014, iron_l if k != 1 else brass, (1, 0, 0), 0.25)))
    # pernas: coxa em chapa, joelho com a brasa na junta, canela escura, boleto de latão e casco de ferro
    for bone, (x, yt, yk, zk, yh, front) in mk.HORSE_LEGS.items():
        top, knee, foot = V((x, yt, h + 0.02)), V((x, yk, zk)), V((x, yh, 0.0))
        fet = V((x, yh, 0.1))
        sx = 1 if x > 0 else -1
        if front:
            add(bone, blob("bs_shoulder_" + bone, 0.088, top + V((0, 0.0, -0.04)), coat, (0.8, 1.0, 1.3), 2), ck.tube("bs_arm_" + bone, top, knee, 0.075, 0.048, dark, 8))
        else:
            add(bone, blob("bs_haunch_" + bone, 0.122, top + V((0, -0.02, -0.06)), coat, (0.75, 1.1, 1.3), 2), ck.tube("bs_gaskin_" + bone, top + V((0, 0.0, -0.08)), knee, 0.08, 0.045, dark, 8))
        add(bone + "_lo", blob("bs_knee_" + bone, 0.052, knee, iron, (1, 1, 1), 1), blob("bs_kg_" + bone, 0.024, knee + V((sx * 0.04, -0.02, 0)), ember, (1, 1, 1), 1),
            ck.tube("bs_cannon_" + bone, knee, fet, 0.043, 0.038, dark, 8), ck.tube("bs_fetlock_" + bone, fet + V((0, 0, 0.035)), fet - V((0, 0, 0.01)), 0.05, 0.052, brass, 8),
            fl(ck.tube("bs_hoof_" + bone, fet - V((0, 0, 0.02)), foot, 0.05, 0.068, iron, 8)))
    # sela do cavalo, no mesmo lugar e tamanho (EntityView.SADDLE_Y serve sem mudar)
    leather = ck.mat("m_%s_saddle" % cid, vm.LEATHER, 0.8)
    add("body", blob("bs_blanket", 0.2, (0, -0.02, h + 0.19), cloth, (0.92, 1.15, 0.45), 2), blob("bs_saddle", 0.15, (0, -0.02, h + 0.27), leather, (0.85, 1.05, 0.4), 2),
        blob("bs_cantle", 0.1, (0, 0.11, h + 0.32), leather, (1.1, 0.35, 0.55), 2), _drop("bs_horn", (0, -0.15, h + 0.33), 0.028, M["brass_p"], 1.0, 1))
    for sx in (-1, 1):
        add("body", ck.tube("bs_strap%d" % sx, (sx * 0.16, -0.04, h + 0.24), (sx * 0.19, -0.04, h + 0.0), 0.012, 0.012, leather, 5),
            ck.tube("bs_stirrup%d" % sx, (sx * 0.19, -0.07, h - 0.01), (sx * 0.19, -0.01, h - 0.01), 0.022, 0.022, brass, 6))
    # uma malha por osso (como os chefes): menos nós para o RigidMerge
    by = {}
    for o, bone in parts:
        for q in (o if isinstance(o, (list, tuple)) else [o]):
            by.setdefault(bone, []).append(q)
    joined = []
    for bone, objs in by.items():
        for q in objs:
            sm_ = not q.get("flat", False)
            for pg in q.data.polygons:
                pg.use_smooth = sm_
        j = ck._join(objs, "bs_" + bone) if len(objs) > 1 else objs[0]
        j.name = "bs_" + bone
        j["ma_keep_shading"] = True
        joined.append((j, bone))
    mm._ma_finish(arm, joined)
    mm._ma_clips(arm, {
        "legs": mm._MA_LEG_SIDES,
        "idle": {"neck_p": 3.0, "neck_p0": 1.0, "neck_y": 2.0, "head_p": -3.0, "head_y": 3.0, "tail_y": 8.0, "tail2_y": 12.0, "tail_f": 2, "rest_leg": "leg_bl"},
        "walk": mk.GAITS["walk"],
        "run": (16, mm._MA_GALLOP, 0.4, 30.0, 85.0, 0.05, 6.0, 8.0),
        "run_neck": 8.0, "run_head": -6.0, "run_tail": 20.0, "drop": {"walk": 0.02},
    })
    return arm


# ---------------------------------------------------------------------------
# chefes humanoides do kit
# ---------------------------------------------------------------------------
GENERIC = (("maul", "atk_claw", 6, 7), ("pounce", "atk_leap", 12, 9), ("slam", "cast_ground", 10, 8), ("roar", "shout", 7, 7), ("brace", "buff_guard", 6, 6))
BODY = {
    # Hargo: gigante de ombros largos e braços compridos; cabeça (elmo) pequena para o corpo
    "hargo": dict(shoulder=0.3, hip=0.115, pelvis=0.2, waist=0.2, chest=0.25, upper=0.24, arm=0.1, elbow=0.088, wrist=0.08, hand=0.092, thigh=0.108, knee=0.09,
                  ankle=0.08, toe=0.09, neck=0.09, depth=0.86, head=0.3, arm_len=1.2),
    # Lanista: gordo (barriga e quadril largos), braços curtos
    "lanista": dict(shoulder=0.28, hip=0.115, pelvis=0.27, waist=0.3, chest=0.265, upper=0.21, arm=0.08, elbow=0.07, wrist=0.056, hand=0.064, thigh=0.115, knee=0.084,
                    ankle=0.068, toe=0.08, neck=0.08, depth=0.95, head=0.31, arm_len=1.08),
    # Campeão Eterno: alto, proporção de chefe (pernas e tronco esticados, cabeça menor)
    "champion": dict(shoulder=0.25, hip=0.095, pelvis=0.175, waist=0.16, chest=0.205, upper=0.19, arm=0.078, elbow=0.066, wrist=0.056, hand=0.066, thigh=0.094, knee=0.076,
                     ankle=0.066, toe=0.074, neck=0.07, depth=0.82, head=0.27, arm_len=1.14),
    # Arauto: cavaleiro-demônio pesado
    "herald": dict(shoulder=0.275, hip=0.105, pelvis=0.19, waist=0.185, chest=0.23, upper=0.22, arm=0.09, elbow=0.078, wrist=0.07, hand=0.08, thigh=0.102, knee=0.085,
                   ankle=0.074, toe=0.084, neck=0.084, depth=0.86, head=0.3, arm_len=1.14),
}
HIPS_UP = (0.0, 0.06, 0.0)
STRETCH = {"hargo": (0.08, 0.07), "lanista": (0.0, 0.04), "champion": (0.2, 0.1), "herald": (0.1, 0.07)}       # (pernas, tronco) somados a chibi_kit.Z


def _generic(rig):
    """maul/pounce/slam/roar/brace = cópias retimadas dos gestos do kit (impacto no quadro de EntityView.IMPACT_FRAME)."""
    for dst, src, src_imp, imp in GENERIC:
        old = ck.IMPACT.get(src)
        ck.IMPACT[src] = src_imp
        ck._retimed_copy(rig, src, dst, imp)
        if old is None:
            del ck.IMPACT[src]
        else:
            ck.IMPACT[src] = old


def _dims(base):
    b = base["b"]
    back = b["chest"] * b["depth"]
    return base["rig"], b, base["j"], V(base["head_c"]), b["head"], ck.Z["chest"], ck.Z["waist"], b["chest"], back, -back


def _no_face(cid):
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(cid + "_head_"):
            bpy.data.objects.remove(o, do_unlink=True)


def _drop_weapon():
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.startswith("wpn_main_"):
            bpy.data.objects.remove(o, do_unlink=True)


def _weapon(parts, name, rig, bone="hand.R"):
    flat = []
    for o in parts:
        flat += list(o) if isinstance(o, (list, tuple)) else [o]
    for o in flat:
        sm_ = not o.get("flat", False)
        for pg in o.data.polygons:
            pg.use_smooth = sm_
    obj = ck._join(flat, name)
    ck.skin_rigid(obj, rig, bone)
    return obj


def _joints(cid, M, b, j, limb, both=True):
    """Brasa nas juntas (cotovelos e joelhos), braçais e grevas de bronze: a marca da facção."""
    n = lambda x: "%s_%s" % (cid, x)
    for sfx in (".R", ".L"):
        e, w = V(j["elbow" + sfx]), V(j["wrist" + sfx])
        kn, an = V(j["knee" + sfx]), V(j["ankle" + sfx])
        fa, sh = limb.setdefault("forearm" + sfx, []), limb.setdefault("shin" + sfx, [])
        fa.append(ck.tube(n("elbow" + sfx[1]), e.lerp(w, -0.06), e.lerp(w, 0.14), b["elbow"] * 1.22, b["elbow"] * 1.2, M["ember"], 7))
        sh.append(ck.tube(n("knee" + sfx[1]), kn + V((0, 0, 0.014)), kn + V((0, 0, -0.024)), b["knee"] * 1.3, b["knee"] * 1.28, M["ember"], 7))
        if both:
            fa.append(ck.tube(n("bracer" + sfx[1]), e.lerp(w, 0.2), w, b["elbow"] * 1.42, b["wrist"] * 1.55, M["bronze"], 8))
            fa.append(ck.tube(n("bracerrim" + sfx[1]), e.lerp(w, 0.16), e.lerp(w, 0.3), b["elbow"] * 1.6, b["elbow"] * 1.6, M["brass"], 8))
            sh.append(ck.tube(n("greave" + sfx[1]), kn.lerp(an, 0.2), kn.lerp(an, 0.72), b["knee"] * 1.4, b["ankle"] * 1.5, M["bronze_d"], 8))


def _attach(rig, head, chest, limb, extra=None):
    vm._rigid(head, rig, "head")
    vm._rigid(chest, rig, "chest")
    for bone, objs in limb.items():
        vm._rigid(objs, rig, bone)
    for bone, objs in (extra or {}).items():
        vm._rigid(objs, rig, bone)


def _kit_boss(cid, kind, style, cloth, weapon, extra, after, attack, skin, clear=("hand.R", ("wpn_main_",)), carry=None, more_clear=()):
    import lumeria_mobs as lm
    ck.BODIES["vb_" + kind] = BODY[kind]
    saved = lm._stretch(*STRETCH[kind])
    try:
        rig = mk.humanoid(cid, style, cloth, weapon, skin=skin, hide_hair=True, head="none", extra=extra, after=after, attack=attack,
                          keep=ck.MOB_BOSS_KEEP + ("jump", "dash"), body="vb_" + kind)
        lm._hips_scale(rig, ck.Z["pelvis"] / 0.38)
    finally:
        ck.Z.clear()
        ck.Z.update(saved)
    _generic(rig)
    mk.act2_bosses.posture(rig, {}, HIPS_UP)          # pés maiores que os do kit: o quadril sobe o que as botas afundavam parado
    if carry:
        mk.act2_bosses.carry(rig, carry)
    mk.act2_bosses.clear_ground(rig, {"*": 0.03, "die": -0.2}, clear[0], clear[1], front=True)
    for bone, pre in more_clear:
        mk.act2_bosses.clear_ground(rig, {"*": 0.02, "die": -0.2}, bone, pre)
    lm._join(cid, rig, cid + "_body")
    return rig


# ---------------- Hargo, o Insepulto ----------------
def _hargo_parts(cid):
    def add(base, mats):
        rig, b, j, hc, hr, zc, zw, sw, back, front = _dims(base)
        M = _mats(cid)
        mats["trim"], mats["metal"], mats["belt"] = M["brass"], M["bronze_d"], M["leather_d"]
        _no_face(cid)
        n = lambda x: "%s_%s" % (cid, x)
        head, chest, limb, hips = [], [], {}, []
        # ELMO FECHADO de bronze: barril com cúpula, nervura na frente, fenda escura com duas brasas fundas, furos de respiro, aro de latão
        head += [ck.tube(n("helm"), hc + V((0, 0, -hr * 0.8)), hc + V((0, 0, hr * 0.6)), hr * 1.17, hr * 1.1, M["bronze"], 14),
                 ck.ball(n("dome"), hr * 1.1, hc + V((0, 0, hr * 0.58)), M["bronze_d"], (1.0, 1.02, 0.5)),
                 ck.tube(n("rim"), hc + V((0, 0, -hr * 0.84)), hc + V((0, 0, -hr * 0.7)), hr * 1.22, hr * 1.2, M["brass"], 14),
                 ck.tube(n("browband"), hc + V((0, 0, hr * 0.3)), hc + V((0, 0, hr * 0.42)), hr * 1.15, hr * 1.13, M["brass"], 14),
                 ck.box(n("ridge"), (hr * 0.16, hr * 0.14, hr * 1.25), hc + V((0, -hr * 1.14, -hr * 0.1)), M["brass"], 0.01)]
        for sx in (-1, 1):
            head += [ck.tube(n("slit%d" % sx), hc + V((sx * hr * 0.16, -hr * 1.15, hr * 0.12)), hc + V((sx * hr * 0.8, -hr * 0.86, hr * 0.12)), hr * 0.075, hr * 0.06, M["ink"], 5),
                     mk.blob(n("slitglow%d" % sx), hr * 0.05, hc + V((sx * hr * 0.44, -hr * 1.04, hr * 0.12)), M["ember_l"], (1.3, 0.6, 0.8), 1)]
            for k in range(3):
                head.append(mk.blob(n("vent%d_%d" % (sx, k)), hr * 0.045, hc + V((sx * hr * (0.3 + 0.17 * k), -hr * (1.12 - 0.06 * k), -hr * (0.3 + 0.05 * (k % 2)))), M["ink"], (1, 0.5, 1), 1))
        # o que sobrou da coroa: três lâminas quebradas fincadas no alto do elmo (atrás, à esquerda) e uma rachadura acesa atravessando a cúpula
        for i, (a, h) in enumerate(((1.0, 0.7), (1.7, 1.0), (2.5, 0.62))):
            d = V((c(a), s(a), 0))
            head.append(_shard(n("crown%d" % i), hc + d * (hr * 0.9) + V((0, 0, hr * 0.62)), V((d.x * 0.3, d.y * 0.3, 1)), V((-d.y, d.x, 0)), hr * h, hr * 0.36, hr * 0.08, M["iron_l" if i != 1 else "brass"], i))
        head.append(_crack(n("helmcrack"), [hc + V((-hr * 0.7, -hr * 0.84, hr * 0.5)), hc + V((-hr * 0.42, -hr * 0.6, hr * 0.94)), hc + V((-hr * 0.5, -hr * 0.1, hr * 1.04)), hc + V((-hr * 0.2, hr * 0.4, hr * 1.06))], M, hr * 0.05))
        # tronco: gorjal, duas ombreiras enormes (a esquerda com três lâminas cravadas), peitoral remendado com a gota, cinza de cova nos ombros
        chest += [ck.tube(n("gorget"), V((0, 0, ck.Z["neck"] - 0.1)), V((0, 0, ck.Z["neck"] + 0.05)), sw * 0.9, sw * 0.66, M["bronze_d"], 12),
                  ck.ball(n("plate"), 0.26, V((0, front - 0.02, zc + 0.03)), M["bronze"], (1.0, 0.42, 0.95)),
                  ck.ball(n("plate_b"), 0.16, V((-0.1, front - 0.06, zc - 0.12)), M["brass"], (1.0, 0.4, 0.8)),
                  _drop(n("drop"), V((0.02, front - 0.14, zc + 0.04)), 0.07, M["brass_p"], 0.6),
                  _crack(n("chestcrack"), [V((0.2, front - 0.11, zc + 0.2)), V((0.12, front - 0.135, zc + 0.03)), V((0.2, front - 0.11, zc - 0.12))], M, 0.018)]
        for sx in (-1, 1):
            pc = V((sx * (sw + 0.1), 0, zc + 0.24))
            chest += [ck.ball(n("pauldron%d" % sx), 0.25, pc, M["bronze"], (1.2, 1.15, 0.7)), ck.ball(n("pauldron_b%d" % sx), 0.19, pc + V((sx * 0.12, 0, -0.1)), M["bronze_d"], (1.0, 1.12, 0.6)),
                      mk.blob(n("ash%d" % sx), 1.0, pc + V((-sx * 0.06, 0.06, 0.15)), M["ash"], (0.16, 0.18, 0.06), 1)]
            chest += _rivets(n("prv%d" % sx), [pc + V((sx * 0.1, dy, 0.13)) for dy in (-0.16, 0.0, 0.16)], 0.028, M["brass"])
        for i, (dy, h) in enumerate(((-0.12, 0.3), (0.02, 0.4), (0.14, 0.26))):          # lâminas cravadas na ombreira esquerda (+X)
            chest.append(_shard(n("stuck%d" % i), V((sw + 0.14 + 0.03 * i, dy, zc + 0.34)), V((0.5, dy * 0.6, 1)), V((0, 1, 0)), h, 0.1, 0.03, M["iron_l" if i % 2 == 0 else "brass"], i))
        # mortalha: tiras de pano de cinza rasgadas nas costas e uma na frente (ferrugem seca) presa pelo cinto de corrente
        for i, (x, ln, w) in enumerate(((-0.26, 0.2, 0.2), (-0.06, 0.08, 0.24), (0.16, 0.26, 0.2), (0.32, 0.14, 0.14))):
            chest.append(_flat(ck.blade(n("shroud%d" % i), V((x, back + 0.05, zc + 0.2)), V((x * 1.3, back + 0.2 + 0.03 * (i % 2), ck.Z["knee"] + ln)), w, 0.025, M["ash_d" if i % 2 else "ash"], (1, 0, 0), 0.3)))
        hips += [_flat(ck.blade(n("tabard"), V((0, front - 0.06, zw - 0.02)), V((0.03, front - 0.1, ck.Z["knee"] + 0.02)), 0.3, 0.025, M["rust_d"], (1, 0, 0), 0.3)),
                 _flat(ck.blade(n("tabard_b"), V((0.1, front - 0.05, zw - 0.02)), V((0.2, front - 0.08, ck.Z["knee"] + 0.2)), 0.14, 0.02, M["cloth"], (1, 0, 0), 0.3))]
        hips += _chain(n("belt"), [V((c(a) * b["pelvis"] * 1.12, s(a) * b["pelvis"] * 1.0, ck.Z["pelvis"] + 0.07)) for a in (3.6, 4.2, 4.71, 5.2, 5.8)], 0.036, M, 0.075)
        _joints(cid, M, b, j, limb)
        _attach(rig, head, chest, limb, {"hips": hips})
    return add


def _hargo_banner(cid):
    """A bandeira rasgada é a arma: mastro de ferro com lâmina de alfanje no alto (glaive-estandarte), travessa com o pano rasgado e o símbolo."""
    def add(base, mats):
        import oaths_mobs
        _drop_weapon()
        M = _mats(cid)
        g = V(ck.hand_center(base, ".R"))
        up = V((-0.22, -0.12, 1.0)).normalized()           # o eixo do cajado do kit (.R)
        side = V((1, 0, 0))
        low, top = g - up * 0.55, g + up * 2.25
        bar_c = top - up * 0.22
        parts = [ck.tube("pole", low, top, 0.042, 0.036, M["iron"], 6), mk.cone("butt", low, low - up * 0.2, 0.05, M["bronze_d"], 5),
                 ck.tube("collar", top - up * 0.08, top + up * 0.06, 0.06, 0.055, M["brass"], 6),
                 _flat(ck.blade("glaive", top, top + up * 0.82, 0.36, 0.045, M["iron_l"], (0, -1, 0.1), 0.62)),
                 _flat(ck.blade("glaive_hook", top + up * 0.2, top + up * 0.3 + V((0, 0.3, 0.0)), 0.16, 0.035, M["iron"], up, 0.4)),
                 _crack("glaive_c", [top + up * 0.12 + side * 0.03, top + up * 0.4 + side * 0.03 + V((0, -0.05, 0)), top + up * 0.66 + side * 0.03], M, 0.014, True),
                 ck.tube("bar", bar_c - side * 0.46, bar_c + side * 0.46, 0.028, 0.028, M["iron"], 5),
                 _flat(oaths_mobs._cloth("cloth_a", bar_c - side * 0.42 - V((0, 0, 0.02)), bar_c + side * 0.42 - V((0, 0, 0.02)), 0.62, M["cloth"], folds=3, depth=0.04, teeth=3, tooth=0.0)),
                 _flat(oaths_mobs._cloth("cloth_b", bar_c - side * 0.42 - V((0, 0, 0.62)), bar_c + side * 0.1 - V((0, 0, 0.62)), 0.36, M["cloth_d"], folds=2, depth=0.04, teeth=2, tooth=0.18)),
                 _flat(ck.blade("rag", bar_c + side * 0.3 - V((0, 0, 0.6)), bar_c + side * 0.44 - V((0, -0.04, 1.2)), 0.16, 0.02, M["rust"], (1, 0, 0), 0.2))]
        for sx in (-1, 1):
            parts.append(mk.blob("bar_end%d" % sx, 0.045, bar_c + side * 0.47 * sx, M["brass"], (1, 1, 1), 1))
            parts += _crown_flat("sym%d" % (sx > 0), bar_c - V((0, -sx * 0.06, 0.36)), 0.4, M, sx)
        _weapon(parts, "wpn_main_staff", base["rig"])
    return add


def hargo(cid="mob_hargo"):
    return _kit_boss(cid, "hargo", "plate", vm.ASH_D, "staff", _hargo_parts(cid), _hargo_banner(cid), "atk_2h", (0.3, 0.29, 0.28))


# ---------------- O Lanista ----------------
TOGA = (0.72, 0.68, 0.6)
TOGA_D = (0.52, 0.48, 0.42)
LAN_SKIN = (0.74, 0.56, 0.45)


def _lanista_parts(cid):
    def add(base, mats):
        rig, b, j, hc, hr, zc, zw, sw, back, front = _dims(base)
        M = _mats(cid)
        mats["trim"], mats["metal"], mats["belt"] = M["brass"], M["iron_l"], M["leather_d"]
        _no_face(cid)
        skin = ck.mat("m_%s_skin" % cid, LAN_SKIN, 0.7)
        toga, toga_d = ck.mat("m_%s_toga" % cid, TOGA, 0.9), ck.mat("m_%s_toga_d" % cid, TOGA_D, 0.9)
        n = lambda x: "%s_%s" % (cid, x)
        head, chest, spine, hips, limb = [], [], [], [], {}
        # MÁSCARA DE BRONZE SORRIDENTE: oval polido, bochechas altas, boca em U, olhos em arco (sorrindo), sobrancelhas de rebite, tira de couro
        mc = hc + V((0, -hr * 0.6, -hr * 0.04))
        head += [ck.ball(n("mask"), hr * 0.86, mc, M["brass"], (0.96, 0.52, 1.1)),
                 ck.tube(n("strap"), hc + V((0, 0, hr * 0.02)), hc + V((0, 0, hr * 0.14)), hr * 1.03, hr * 1.03, M["leather_d"], 14),
                 _vine(n("smile"), [mc + V((-hr * 0.46, -hr * 0.36, -hr * 0.26)), mc + V((-hr * 0.24, -hr * 0.43, -hr * 0.5)), mc + V((0, -hr * 0.45, -hr * 0.57)),
                                    mc + V((hr * 0.24, -hr * 0.43, -hr * 0.5)), mc + V((hr * 0.46, -hr * 0.36, -hr * 0.26))], hr * 0.07, hr * 0.07, M["ink"], 5, 3),
                 mk.blob(n("nose"), hr * 0.12, mc + V((0, -hr * 0.47, -hr * 0.08)), M["bronze"], (0.8, 0.9, 1.5), 1),
                 ck.ball(n("jowl"), 1.0, hc + V((0, -hr * 0.42, -hr * 0.88)), skin, (hr * 0.76, hr * 0.54, hr * 0.3))]
        for sx in (-1, 1):
            head += [mk.blob(n("cheek%d" % sx), hr * 0.2, mc + V((sx * hr * 0.42, -hr * 0.36, -hr * 0.1)), M["brass_p"], (1, 0.6, 0.9), 1),
                     _vine(n("eye%d" % sx), [mc + V((sx * hr * 0.6, -hr * 0.33, hr * 0.2)), mc + V((sx * hr * 0.42, -hr * 0.42, hr * 0.36)), mc + V((sx * hr * 0.2, -hr * 0.44, hr * 0.2))],
                           hr * 0.055, hr * 0.055, M["ink"], 5, 3),
                     mk.blob(n("smilecorner%d" % sx), hr * 0.08, mc + V((sx * hr * 0.5, -hr * 0.34, -hr * 0.22)), M["ink"], (1, 0.7, 1), 1)]
        head += _rivets(n("mrv"), [mc + V((sx * hr * 0.64, -hr * 0.2, hr * z)) for sx in (-1, 1) for z in (0.6, -0.5)], hr * 0.05, M["bronze_d"])
        # coroa de louros que são lâminas: lascas curtas em volta da cabeça calva (a frente aberta)
        for i, a in enumerate((-0.25, 0.4, 1.0, 1.57, 2.14, 2.74, 3.4)):
            d = V((c(a), s(a), 0))
            head.append(_shard(n("laurel%d" % i), hc + d * (hr * 0.94) + V((0, 0, hr * 0.42)), V((d.x * 0.5 - d.y * 0.5, d.y * 0.5 + d.x * 0.5, 1)), V((-d.y, d.x, 0)),
                               hr * (0.36 + 0.1 * (i % 3)), hr * 0.3, hr * 0.06, M["brass" if i % 2 else "bronze"], i))
        # barrigão sob a toga, a faixa da toga do ombro esquerdo ao quadril direito com a barra de ferrugem seca, cinto com a gota
        bc, br = V((0, -0.16, zw + 0.05)), (0.33, 0.3, 0.27)
        spine.append(ck.ball(n("belly"), 1.0, bc, toga, br))
        p0, p1 = V((sw + 0.03, -0.02, zc + 0.22)), V((-(b["pelvis"] + 0.05), bc.y - 0.1, zw - 0.06))
        sash = [p0 + V((0, 0.12, -0.06)), p0, p0.lerp(p1, 0.35) + V((0, -0.2, 0.0)), p0.lerp(p1, 0.7) + V((0, -0.2, 0.0)), p1]
        spine += [_sweep(n("sash"), _cr(sash, 3), [0.085] * 13, toga_d, 6), _sweep(n("sash_hem"), _cr([q + V((0.0, -0.03, -0.07)) for q in sash[1:]], 3), [0.03] * 10, M["rust"], 5)]
        chest += [ck.ball(n("bunch"), 0.15, p0 + V((0.03, 0.02, 0.02)), toga_d, (1.1, 1.1, 0.8)),
                  _flat(ck.blade(n("drape"), p0 + V((0, 0.12, 0)), V((sw * 0.8, back + 0.2, ck.Z["knee"] + 0.12)), 0.3, 0.03, toga_d, (1, 0, 0), 0.3)),
                  ck.tube(n("collar"), V((0, 0, ck.Z["neck"] - 0.06)), V((0, 0, ck.Z["neck"] + 0.03)), sw * 0.8, sw * 0.6, toga, 12)]
        zb, rb = ck.Z["pelvis"] + 0.06, b["pelvis"] * 1.05
        hips += [ck.tube(n("belt"), V((0, 0, zb - 0.03)), V((0, 0, zb + 0.035)), rb, rb, M["leather_d"], 14), _drop(n("buckle"), V((0, -rb * b["depth"] * 0.0 - rb * 0.98, zb + 0.0)), 0.055, M["brass_p"], 0.6)]
        for s_, sx in ((".R", -1), (".L", 1)):                         # braceletes largos de bronze nos pulsos, mãos de carne
            wr, el = V(j["wrist" + s_]), V(j["elbow" + s_])
            limb.setdefault("forearm" + s_, []).append(ck.tube(n("cuff" + s_[1]), el.lerp(wr, 0.55), wr, b["wrist"] * 1.7, b["wrist"] * 1.6, M["bronze"], 8))
        # chicote enrolado na mão esquerda: três voltas de couro, cabo com pomo de latão, a ponta pendurada
        g2 = V(ck.hand_center(base, ".L"))
        whip = [ck.tube(n("whip_grip"), g2 + V((0, 0.08, 0.02)), g2 + V((0, -0.16, 0.0)), 0.026, 0.022, M["leather_d"], 6), mk.blob(n("whip_pommel"), 0.04, g2 + V((0, 0.1, 0.02)), M["brass"], (1, 1, 1), 1)]
        for k in range(3):
            whip.append(_ring(n("whip_coil%d" % k), g2 + V((0.015 * k, -0.17 - 0.012 * k, -0.13)), 0.13 - 0.012 * k, 0.02, M["leather"], 10, 4, ((0, 1, 0), (0, 0, 1))))
        whip.append(_vine(n("whip_lash"), [g2 + V((0.04, -0.2, -0.25)), g2 + V((0.06, -0.24, -0.36)), g2 + V((0.03, -0.2, -0.46))], 0.018, 0.008, M["leather"], 4, 3))
        _attach(rig, head, chest, limb, {"spine": spine, "hips": hips, "hand.L": whip})
        # a saia da toga: pano até o tornozelo com os pesos do corpo (acompanha as pernas), barra de ferrugem seca
        import lumeria_mobs as lm
        import lumeria_kit as lk
        zp = ck.Z["pelvis"]
        lk.skinned(ck, base, [lm._skirt(n("toga"), zp + 0.08, ck.Z["ankle"] + 0.12, b["pelvis"] * 1.06, b["pelvis"] * 1.32, toga, 14, 0.03, 0.0, 0.94, 3),
                              lm._skirt(n("toga_hem"), ck.Z["ankle"] + 0.2, ck.Z["ankle"] + 0.11, b["pelvis"] * 1.31, b["pelvis"] * 1.345, M["rust"], 14, 0.03, 0.0, 0.94, 1)])
    return add


def _lanista_trident(cid):
    def add(base, mats):
        _drop_weapon()
        M = _mats(cid)
        g = V(ck.hand_center(base, ".R"))
        up = V((-0.22, -0.12, 1.0)).normalized()
        side = V((1, 0.0, 0.2)).normalized()
        low, top = g - up * 0.62, g + up * 1.12
        parts = [ck.tube("pole", low, top, 0.03, 0.027, M["bronze_d"], 6), mk.cone("butt", low, low - up * 0.12, 0.036, M["brass"], 5),
                 ck.tube("collar", top - up * 0.06, top + up * 0.05, 0.05, 0.045, M["brass"], 6), ck.tube("cross", top - side * 0.17, top + side * 0.17, 0.03, 0.03, M["iron_l"], 5),
                 _flat(ck.blade("tine_c", top, top + up * 0.52, 0.09, 0.03, M["iron_l"], side, 0.7)), _drop("mark", top - up * 0.14, 0.035, M["brass_p"], 1.0, 1)]
        for sx in (-1, 1):
            parts.append(_vine("tine%d" % sx, [top + side * 0.15 * sx, top + side * 0.22 * sx + up * 0.14, top + side * 0.2 * sx + up * 0.3, top + side * 0.17 * sx + up * 0.42], 0.03, 0.008, M["iron_l"], 5, 3))
            parts.append(mk.cone("barb%d" % sx, top + side * 0.19 * sx + up * 0.34, top + side * 0.11 * sx + up * 0.26, 0.018, M["iron_l"], 4))
        _weapon(parts, "wpn_main_staff", base["rig"])
    return add


def lanista(cid="mob_lanista"):
    return _kit_boss(cid, "lanista", "leather", TOGA, "staff", _lanista_parts(cid), _lanista_trident(cid), "atk_thrust", LAN_SKIN, more_clear=(("hand.L", (cid + "_whip",)),))


# ---------------- O Campeão Eterno ----------------
STEEL = (0.36, 0.37, 0.41)            # placa humana (Aurora)
ELF_G = (0.3, 0.4, 0.3)               # folha élfica
SILK = (0.5, 0.33, 0.4)               # seda de Lumeria
CHITIN = (0.5, 0.55, 0.38)            # quitina do Enxame
HIDE = (0.3, 0.24, 0.18)              # couro e ferro dos clãs
HALO = ((-1.9, 0.42), (-1.25, 0.62), (-0.62, 0.46), (0.0, 0.74), (0.6, 0.5), (1.22, 0.66), (1.86, 0.4))      # (ângulo a partir do alto, altura): sete lâminas, o arco de baixo aberto


def _champion_parts(cid):
    def add(base, mats):
        rig, b, j, hc, hr, zc, zw, sw, back, front = _dims(base)
        M = _mats(cid)
        mats["trim"], mats["metal"], mats["belt"] = M["brass"], M["iron_l"], M["leather_d"]
        _no_face(cid)
        m = lambda nm, col, rough=0.7: ck.mat("m_%s_%s" % (cid, nm), col, rough)
        steel, elf, silk, chitin, hide = m("steel", STEEL, 0.45), m("elf", ELF_G, 0.6), m("silk", SILK, 0.85), m("chitin", CHITIN, 0.7), m("hide", HIDE, 0.9)
        n = lambda x: "%s_%s" % (cid, x)
        head, chest, hips, limb = [], [], [], {}
        # elmo fechado de aço (humano) com a viseira em bico; meia-máscara de porcelana grampeada (Lumeria) à direita de quem olha,
        # chifre-presa orc de um lado, asa de folha élfica do outro; nenhuma parte do rosto aparece
        head += [ck.ball(n("helm"), hr * 1.12, hc + V((0, hr * 0.02, hr * 0.04)), steel, (1.0, 1.04, 1.04)),
                 ck.ball(n("visor"), hr * 0.62, hc + V((0, -hr * 0.74, -hr * 0.12)), M["bronze"], (1.0, 0.72, 1.0)),
                 ck.tube(n("visor_slit"), hc + V((-hr * 0.5, -hr * 1.14, hr * 0.14)), hc + V((hr * 0.05, -hr * 1.24, hr * 0.14)), hr * 0.06, hr * 0.06, M["ember_l"], 5),
                 ck.tube(n("helm_rim"), hc + V((0, 0, -hr * 0.86)), hc + V((0, 0, -hr * 0.7)), hr * 0.95, hr * 1.0, M["brass"], 12),
                 ck.ball(n("mask"), hr * 0.6, hc + V((hr * 0.36, -hr * 0.72, -hr * 0.04)), M["porcelain"], (0.84, 0.66, 1.1)),
                 ck.ball(n("mask_eye"), hr * 0.12, hc + V((hr * 0.42, -hr * 1.1, hr * 0.1)), M["ink"], (1.3, 0.5, 0.6)),
                 ck.tube(n("staple0"), hc + V((hr * 0.1, -hr * 1.16, -hr * 0.3)), hc + V((hr * 0.36, -hr * 1.1, -hr * 0.4)), hr * 0.035, hr * 0.035, M["brass"], 4),
                 ck.tube(n("staple1"), hc + V((hr * 0.08, -hr * 1.2, hr * 0.36)), hc + V((hr * 0.34, -hr * 1.12, hr * 0.44)), hr * 0.035, hr * 0.035, M["brass"], 4),
                 _vine(n("tusk"), [hc + V((-hr * 0.9, -hr * 0.2, hr * 0.3)), hc + V((-hr * 1.4, -hr * 0.3, hr * 0.5)), hc + V((-hr * 1.6, -hr * 0.34, hr * 1.0)), hc + V((-hr * 1.4, -hr * 0.3, hr * 1.5))],
                       hr * 0.2, hr * 0.03, M["horn"], 6, 3),
                 ck.tube(n("tusk_band"), hc + V((-hr * 0.96, -hr * 0.21, hr * 0.32)), hc + V((-hr * 1.12, -hr * 0.25, hr * 0.38)), hr * 0.23, hr * 0.22, hide, 7)]
        for k in range(3):                                             # asa de três folhas (elfos), do lado oposto
            head.append(_flat(ck.blade(n("leaf%d" % k), hc + V((hr * 0.95, hr * 0.05 * k, hr * (0.2 + 0.12 * k))), hc + V((hr * (1.5 - 0.1 * k), hr * (0.5 + 0.25 * k), hr * (0.9 + 0.3 * k))),
                                       hr * 0.42, hr * 0.07, elf if k != 1 else M["brass"], (0, -0.4, 1), 0.4)))
        # tronco: peitoral de aço com filete de latão e a gota; ombreira direita orc (couro, ferro e chifres), esquerda élfica (folhas em camadas)
        chest += [ck.tube(n("gorget"), V((0, 0, ck.Z["neck"] - 0.09)), V((0, 0, ck.Z["neck"] + 0.04)), sw * 0.86, sw * 0.64, steel, 12),
                  ck.ball(n("breast"), 0.24, V((0, front - 0.02, zc + 0.04)), steel, (1.0, 0.45, 1.0)),
                  ck.tube(n("breast_trim"), V((0, front - 0.105, zc + 0.04)), V((0, front - 0.115, zc + 0.04)), 0.15, 0.15, M["brass"], 10),
                  _drop(n("drop"), V((0, front - 0.14, zc + 0.02)), 0.06, M["brass_p"], 0.6)]
        pr, pl = V((-(sw + 0.09), 0, zc + 0.22)), V((sw + 0.09, 0, zc + 0.22))
        chest += [ck.ball(n("orc_pauldron"), 0.21, pr, hide, (1.15, 1.15, 0.7)), ck.tube(n("orc_rim"), pr + V((0, 0, -0.1)), pr + V((0, 0, -0.05)), 0.225, 0.23, M["iron"], 10),
                  mk.cone(n("orc_spike0"), pr + V((-0.06, -0.06, 0.1)), pr + V((-0.2, -0.12, 0.42)), 0.06, M["horn"], 5),
                  mk.cone(n("orc_spike1"), pr + V((-0.04, 0.1, 0.1)), pr + V((-0.16, 0.2, 0.36)), 0.05, M["horn_d"], 5)]
        for k in range(3):
            chest.append(_flat(ck.blade(n("elf_leaf%d" % k), pl + V((-0.1, 0, 0.1 - 0.02 * k)), pl + V((0.22 + 0.06 * k, 0.03 * k, 0.12 - 0.12 * k)), 0.4 - 0.04 * k, 0.05, elf if k % 2 == 0 else M["brass"], (0, 1, 0), 0.5)))
        chest.append(ck.ball(n("elf_pad"), 0.17, pl, elf, (1.1, 1.1, 0.6)))
        # o aro de lâminas quebradas nas costas: arco de bronze de pé atrás dos ombros, sete lâminas desiguais para fora (a coroa do deus em halo)
        hcn = V((0, back + 0.17, zc + 0.16))
        chest += [_ring(n("halo"), hcn, 0.46, 0.035, M["bronze"], 16, 4, ((1, 0, 0), (0, 0, 1))),
                  ck.tube(n("halo_mount"), V((0, back + 0.02, zc + 0.1)), hcn, 0.05, 0.04, M["iron"], 6), _drop(n("halo_drop"), hcn + V((0, 0.03, -0.06)), 0.07, M["brass_p"], 0.5)]
        for i, (a, h) in enumerate(HALO):
            d = V((s(a), 0, c(a)))
            chest.append(_shard(n("halo_blade%d" % i), hcn + d * 0.44, d, V((c(a), 0, -s(a))), h * 0.55, 0.13, 0.035, M["iron_l" if i % 2 == 0 else "brass"], i))
        # cintura: faixa de seda de Lumeria com as pontas caídas, saiote de tiras de couro dos clãs
        zb, rb = ck.Z["pelvis"] + 0.07, b["pelvis"] * 1.08
        hips += [ck.tube(n("sash"), V((0, 0, zb - 0.04)), V((0, 0, zb + 0.05)), rb, rb * 0.98, silk, 12), mk.blob(n("sash_knot"), 0.06, V((-rb * 0.8, -rb * 0.5, zb)), silk, (1, 1, 1), 1),
                 _flat(ck.blade(n("sash_tail0"), V((-rb * 0.8, -rb * 0.52, zb)), V((-rb * 1.0, -rb * 0.66, ck.Z["knee"] + 0.1)), 0.14, 0.02, silk, (1, 0.4, 0), 0.3)),
                 _flat(ck.blade(n("sash_tail1"), V((-rb * 0.74, -rb * 0.56, zb)), V((-rb * 0.7, -rb * 0.8, ck.Z["knee"] + 0.24)), 0.11, 0.02, silk, (1, 0.4, 0), 0.3))]
        for k, a in enumerate((3.5, 3.95, 4.4, 5.0, 5.45, 5.9, 1.2, 1.57, 1.94)):
            d = V((c(a), s(a) * b["depth"], 0))
            hips.append(_flat(ck.blade(n("tasset%d" % k), d * rb + V((0, 0, zb - 0.04)), d * (rb * 1.14) + V((0, 0, zb - 0.3 - 0.03 * (k % 2))), 0.13, 0.025, hide if k % 2 else M["bronze_d"], (-d.y, d.x, 0), 0.3)))
        # membros: braçal de aço à direita, de folha élfica à esquerda; greva de quitina do Enxame numa perna, de bronze na outra; brasa nas juntas
        _joints(cid, M, b, j, limb, both=False)
        for sfx, am, gm in ((".R", steel, M["bronze_d"]), (".L", elf, chitin)):
            e, w, kn, an = V(j["elbow" + sfx]), V(j["wrist" + sfx]), V(j["knee" + sfx]), V(j["ankle" + sfx])
            limb["forearm" + sfx] += [ck.tube(n("bracer" + sfx[1]), e.lerp(w, 0.2), w, b["elbow"] * 1.42, b["wrist"] * 1.55, am, 8),
                                      ck.tube(n("bracerrim" + sfx[1]), e.lerp(w, 0.16), e.lerp(w, 0.3), b["elbow"] * 1.6, b["elbow"] * 1.6, M["brass"], 8)]
            limb["shin" + sfx] += [ck.tube(n("greave" + sfx[1]), kn.lerp(an, 0.15), kn.lerp(an, 0.72), b["knee"] * 1.45, b["ankle"] * 1.5, gm, 8),
                                   mk.blob(n("kneecap" + sfx[1]), b["knee"] * 1.2, kn + V((0, -b["knee"] * 0.9, 0.0)), gm, (1, 0.6, 1.2), 1)]
        _attach(rig, head, chest, limb, {"hips": hips})
    return add


def _champion_sword(cid):
    """Espada larga: lâmina de folha larga com a ponta cortada, vinco de latão, uma rachadura acesa, guarda reta e a gota no pomo."""
    def add(base, mats):
        _drop_weapon()
        M = _mats(cid)
        g = V(ck.hand_center(base, ".R"))
        fwd = V((0, -0.55, 0.83)).normalized()
        side = V((1, 0, 0))
        nrm = fwd.cross(side).normalized()
        parts = [ck.tube("grip", g - fwd * 0.2, g + fwd * 0.12, 0.03, 0.03, M["leather_d"], 6), _drop("pommel", g - fwd * 0.27, 0.05, M["brass_p"], 1.0, 1),
                 ck.tube("guard", g + fwd * 0.14 - side * 0.24, g + fwd * 0.14 + side * 0.24, 0.035, 0.035, M["brass"], 6),
                 _flat(ck.blade("blade", g + fwd * 0.15, g + fwd * 1.56, 0.3, 0.05, M["iron_l"], side, 0.84)),
                 _flat(ck.blade("fuller", g + fwd * 0.17 + nrm * 0.012, g + fwd * 1.2 + nrm * 0.012, 0.07, 0.04, M["brass"], side, 0.5)),
                 _flat(ck.blade("fuller_b", g + fwd * 0.17 - nrm * 0.012, g + fwd * 1.2 - nrm * 0.012, 0.07, 0.04, M["brass"], side, 0.5)),
                 _crack("blade_c", [g + fwd * 0.5 + side * 0.08 + nrm * 0.028, g + fwd * 0.8 + side * 0.03 + nrm * 0.028, g + fwd * 1.1 + side * 0.09 + nrm * 0.028], M, 0.014, True),
                 _crack("blade_c2", [g + fwd * 0.5 + side * 0.08 - nrm * 0.028, g + fwd * 0.8 + side * 0.03 - nrm * 0.028, g + fwd * 1.1 + side * 0.09 - nrm * 0.028], M, 0.014, True)]
        _weapon(parts, "wpn_main_sword2h", base["rig"])
    return add


def eternal_champion(cid="mob_eternal_champion"):
    return _kit_boss(cid, "champion", "plate", vm.BRONZE_D, "sword2h", _champion_parts(cid), _champion_sword(cid), None, (0.3, 0.24, 0.2))


# ---------------- O Arauto do Tributo ----------------
def _herald_parts(cid):
    def add(base, mats):
        rig, b, j, hc, hr, zc, zw, sw, back, front = _dims(base)
        M = _mats(cid)
        mats["trim"], mats["metal"], mats["belt"] = M["iron_l"], M["iron"], M["leather_d"]
        _no_face(cid)
        n = lambda x: "%s_%s" % (cid, x)
        head, chest, hips, limb = [], [], [], {}
        # elmo de ferro fundido: calota, a face é uma GRADE de fornalha (barras de pé, brasa atrás), chifre direito inteiro em arco para cima,
        # o esquerdo partido e encapado de bronze com a brasa no toco
        head += [ck.ball(n("helm"), hr * 1.13, hc + V((0, hr * 0.03, hr * 0.03)), M["iron"], (1.0, 1.04, 1.04)),
                 ck.box(n("grate_in"), (hr * 1.1, hr * 0.2, hr * 0.8), hc + V((0, -hr * 1.0, -hr * 0.1)), M["ink"]),
                 ck.box(n("grate_fire"), (hr * 0.96, hr * 0.08, hr * 0.66), hc + V((0, -hr * 1.08, -hr * 0.1)), M["ember"]),
                 ck.tube(n("grate_top"), hc + V((-hr * 0.62, -hr * 1.1, hr * 0.32)), hc + V((hr * 0.62, -hr * 1.1, hr * 0.32)), hr * 0.09, hr * 0.09, M["iron_l"], 5),
                 ck.tube(n("grate_bot"), hc + V((-hr * 0.56, -hr * 1.1, -hr * 0.52)), hc + V((hr * 0.56, -hr * 1.1, -hr * 0.52)), hr * 0.09, hr * 0.09, M["iron_l"], 5),
                 ck.tube(n("helm_rim"), hc + V((0, 0, -hr * 0.9)), hc + V((0, 0, -hr * 0.72)), hr * 1.0, hr * 1.06, M["iron_d"], 12),
                 _plate(n("brow"), hc + V((0, -hr * 0.7, hr * 0.42)), (hr * 0.8, hr * 0.5, hr * 0.26), M["iron_d"])]
        for k, x in enumerate((-0.4, -0.13, 0.13, 0.4)):
            head.append(ck.tube(n("bar%d" % k), hc + V((x * hr, -hr * 1.14, -hr * 0.52)), hc + V((x * hr, -hr * 1.14, hr * 0.32)), hr * 0.055, hr * 0.055, M["iron_d"], 5))
        head += [_vine(n("horn_r"), [hc + V((-hr * 0.8, hr * 0.0, hr * 0.5)), hc + V((-hr * 1.5, hr * 0.1, hr * 0.8)), hc + V((-hr * 1.8, -hr * 0.1, hr * 1.5)), hc + V((-hr * 1.4, -hr * 0.4, hr * 2.2))],
                       hr * 0.26, hr * 0.04, M["horn"], 6, 3),
                 _vine(n("horn_l"), [hc + V((hr * 0.8, hr * 0.0, hr * 0.5)), hc + V((hr * 1.3, hr * 0.08, hr * 0.72)), hc + V((hr * 1.5, hr * 0.05, hr * 1.0))], hr * 0.26, hr * 0.2, M["horn_d"], 6, 3),
                 ck.tube(n("horn_cap"), hc + V((hr * 1.42, hr * 0.06, hr * 0.9)), hc + V((hr * 1.52, hr * 0.05, hr * 1.04)), hr * 0.24, hr * 0.22, M["bronze"], 7),
                 mk.blob(n("horn_ember"), hr * 0.16, hc + V((hr * 1.54, hr * 0.05, hr * 1.07)), M["ember"], (1, 1, 0.6), 1)]
        for sx in (-1, 1):
            head.append(ck.tube(n("hornband%d" % sx), hc + V((sx * hr * 0.84, 0, hr * 0.5)), hc + V((sx * hr * 1.0, hr * 0.02, hr * 0.57)), hr * 0.3, hr * 0.29, M["iron_d"], 7))
        # tronco: couraça de placas fundidas com rachaduras acesas, ombreiras em degraus com cravos de chifre, chaminé curta nas costas
        chest += [ck.tube(n("gorget"), V((0, 0, ck.Z["neck"] - 0.1)), V((0, 0, ck.Z["neck"] + 0.05)), sw * 0.9, sw * 0.66, M["iron_d"], 12),
                  ck.ball(n("cuirass"), 0.26, V((0, front - 0.02, zc + 0.03)), M["iron_l"], (1.0, 0.44, 1.0)),
                  _crack(n("cc0"), [V((-0.2, front - 0.1, zc + 0.2)), V((-0.08, front - 0.135, zc + 0.06)), V((-0.16, front - 0.115, zc - 0.1))], M, 0.02),
                  _crack(n("cc1"), [V((-0.08, front - 0.135, zc + 0.06)), V((0.06, front - 0.135, zc + 0.1)), V((0.16, front - 0.11, zc + 0.22))], M, 0.016, True),
                  _flat(ck.tube(n("stack"), V((0.1, back + 0.02, zc + 0.05)), V((0.16, back + 0.2, zc + 0.56)), 0.1, 0.08, M["iron_d"], 7)),
                  ck.tube(n("stack_rim"), V((0.155, back + 0.185, zc + 0.52)), V((0.16, back + 0.2, zc + 0.57)), 0.095, 0.095, M["bronze"], 7),
                  mk.blob(n("stack_coal"), 1.0, V((0.162, back + 0.205, zc + 0.575)), M["ember"], (0.065, 0.065, 0.03), 1)]
        for sx in (-1, 1):
            pc = V((sx * (sw + 0.09), 0, zc + 0.22))
            chest += [ck.ball(n("pauldron%d" % sx), 0.23, pc, M["iron"], (1.2, 1.15, 0.66)), ck.ball(n("pauldron_b%d" % sx), 0.18, pc + V((sx * 0.13, 0, -0.1)), M["iron_l"], (1.0, 1.12, 0.56)),
                      mk.cone(n("ps0_%d" % sx), pc + V((sx * 0.06, -0.08, 0.1)), pc + V((sx * 0.24, -0.14, 0.42)), 0.065, M["horn"], 5),
                      mk.cone(n("ps1_%d" % sx), pc + V((sx * 0.05, 0.1, 0.1)), pc + V((sx * 0.2, 0.2, 0.34)), 0.055, M["horn_d"], 5),
                      _crack(n("pc%d" % sx), [pc + V((sx * 0.1, -0.2, 0.06)), pc + V((sx * 0.24, -0.1, -0.02)), pc + V((sx * 0.26, 0.06, -0.06))], M, 0.018)]
        # correntes: uma atravessada no peito (ombro direito -> quadril esquerdo) com a placa da gota, outra nas costas, duas pendentes com gancho
        p0, p1 = V((-(sw + 0.02), front - 0.04, zc + 0.24)), V((sw * 0.9, front - 0.03, zw + 0.0))
        chest += _chain(n("ch_f"), [p0, p0.lerp(p1, 0.5) + V((0, -0.14, 0)), p1], 0.04, M, 0.085)
        chest += _chain(n("ch_b"), [V((-(sw + 0.02), back + 0.04, zc + 0.24)), V((0, back + 0.1, zc + 0.02)), V((sw * 0.9, back + 0.03, zw))], 0.04, M, 0.085)
        mid = p0.lerp(p1, 0.5) + V((0, -0.17, -0.02))
        chest += [ck.ball(n("plaque"), 0.1, mid, M["brass"], (1.0, 0.3, 1.1)), _drop(n("plaque_drop"), mid + V((0, -0.035, -0.02)), 0.045, M["brass_p"], 0.5, 1)]
        zb, rb = ck.Z["pelvis"] + 0.07, b["pelvis"] * 1.1
        hips += [ck.tube(n("belt"), V((0, 0, zb - 0.035)), V((0, 0, zb + 0.04)), rb, rb, M["iron_d"], 12),
                 _flat(ck.blade(n("tabard"), V((0, -rb * b["depth"] - 0.02, zb)), V((0.02, -rb * b["depth"] - 0.07, ck.Z["knee"] + 0.0)), 0.28, 0.025, M["cloth"], (1, 0, 0), 0.3)),
                 _flat(ck.blade(n("tabard_bk"), V((0, rb * b["depth"] + 0.02, zb)), V((-0.03, rb * b["depth"] + 0.1, ck.Z["knee"] + 0.1)), 0.26, 0.025, M["cloth_d"], (1, 0, 0), 0.3))]
        hips += _crown_flat(n("sym"), V((0, -rb * b["depth"] - 0.075, zb - 0.2)), 0.2, M, -1)
        for k, (a, ln) in enumerate(((3.6, 0.3), (5.9, 0.4))):
            d = V((c(a) * rb, s(a) * rb * b["depth"], zb))
            hips += _chain(n("hang%d_" % k), [d, d + V((c(a) * 0.05, s(a) * 0.05, -ln * 0.5)), d + V((c(a) * 0.07, s(a) * 0.07, -ln))], 0.034, M, 0.075)
            hips.append(_vine(n("hook%d" % k), [d + V((c(a) * 0.07, s(a) * 0.07, -ln)), d + V((c(a) * 0.1, s(a) * 0.1, -ln - 0.1)), d + V((c(a) * 0.03, s(a) * 0.03 - 0.07, -ln - 0.14)),
                                                d + V((c(a) * 0.0, s(a) * 0.0 - 0.09, -ln - 0.07))], 0.026, 0.01, M["iron_l"], 5, 3))
        # membros: brasa nas juntas, braçais e grevas de ferro, corrente enrolada no antebraço direito
        _joints(cid, M, b, j, limb, both=False)
        for sfx in (".R", ".L"):
            e, w, kn, an = V(j["elbow" + sfx]), V(j["wrist" + sfx]), V(j["knee" + sfx]), V(j["ankle" + sfx])
            limb["forearm" + sfx].append(ck.tube(n("bracer" + sfx[1]), e.lerp(w, 0.2), w, b["elbow"] * 1.45, b["wrist"] * 1.6, M["iron_l"], 8))
            limb["shin" + sfx] += [ck.tube(n("greave" + sfx[1]), kn.lerp(an, 0.15), kn.lerp(an, 0.72), b["knee"] * 1.45, b["ankle"] * 1.55, M["iron"], 8),
                                   mk.cone(n("kneespike" + sfx[1]), kn + V((0, -b["knee"] * 1.0, 0.0)), kn + V((0, -b["knee"] * 2.4, 0.08)), b["knee"] * 0.6, M["horn"], 5)]
            if sfx == ".R":
                for k in range(3):
                    p = e.lerp(w, 0.35 + 0.22 * k)
                    limb["forearm.R"].append(_ring(n("wrap%d" % k), p, b["elbow"] * 1.62, 0.022, M["iron_d"], 8, 4))
        # corneta de chifre na mão esquerda: curva para cima e para a frente, três cintas de latão, boca larga com aro de bronze
        g2 = V(ck.hand_center(base, ".L"))
        pts = [g2 + V((0.0, 0.1, -0.12)), g2 + V((0.0, 0.0, -0.03)), g2 + V((0.02, -0.26, 0.02)), g2 + V((0.05, -0.5, 0.22)), g2 + V((0.08, -0.62, 0.52)), g2 + V((0.1, -0.62, 0.78))]
        cr = _cr(pts, 3)
        rad = [0.022 + 0.15 * (i / (len(cr) - 1)) ** 1.5 for i in range(len(cr))]
        horn = [_sweep(n("trumpet"), cr, rad, M["horn"], 8), _ring(n("trumpet_bell"), cr[-1], rad[-1] * 1.04, 0.03, M["bronze"], 10, 4),
                mk.blob(n("trumpet_in"), 1.0, cr[-1] + V((0, 0, -0.01)), M["ink"], (rad[-1] * 0.9, rad[-1] * 0.9, 0.03), 1),
                ck.tube(n("trumpet_mouth"), cr[0] + V((0, 0.03, -0.03)), cr[0], 0.03, 0.022, M["brass"], 6)]
        for k in (5, 9, 12):
            horn.append(_ring(n("trumpet_band%d" % k), cr[k], rad[k] * 1.08, 0.016, M["brass"], 8, 4, ((1, 0, 0), ((cr[k + 1] - cr[k - 1]).cross(V((1, 0, 0)))))))
        _attach(rig, head, chest, limb, {"hips": hips, "hand.L": horn})
    return add


def _herald_flail(cid):
    """Mangual de corrente na mão direita: cabo curto de ferro, corrente rígida em arco e o peso de ferro com cravos de chifre e a cinta de brasa."""
    def add(base, mats):
        _drop_weapon()
        M = _mats(cid)
        g = V(ck.hand_center(base, ".R"))
        fwd = V((0, -0.55, 0.83)).normalized()
        tip = g + fwd * 0.52
        wc = tip + V((0, -0.36, 0.2))
        parts = [ck.tube("haft", g - fwd * 0.14, tip, 0.032, 0.03, M["iron"], 6), mk.blob("haft_cap", 0.05, g - fwd * 0.15, M["bronze"], (1, 1, 1), 1),
                 _ring("haft_ring", tip, 0.05, 0.018, M["brass"], 8, 4, ((1, 0, 0), fwd)),
                 _chain("links", [tip, tip + V((0, -0.14, 0.14)), wc + V((0, 0.1, -0.02))], 0.036, M, 0.075),
                 mk.blob("weight", 0.15, wc, M["iron_d"], (1, 1, 1), 2), _ring("weight_glow", wc, 0.152, 0.024, M["ember"], 10, 4, ((1, 0, 0), (0, 0, 1)))]
        for k, d in enumerate(((0, -1, 0), (0, 0, 1), (0, 0, -1), (1, -0.3, 0.3), (-1, -0.3, 0.3), (0.5, -0.5, -0.7), (-0.5, -0.5, -0.7))):
            dv = V(d).normalized()
            parts.append(mk.cone("spike%d" % k, wc + dv * 0.12, wc + dv * 0.3, 0.05, M["horn" if k % 2 == 0 else "horn_d"], 5))
        _weapon(parts, "wpn_main_mace", base["rig"])
    return add


def herald(cid="mob_herald"):
    return _kit_boss(cid, "herald", "plate", vm.IRON, "mace", _herald_parts(cid), _herald_flail(cid), None, vm.IRON_D, more_clear=(("hand.L", (cid + "_trumpet",)),))


# ---------------------------------------------------------------------------
# A Balança do Tributo (raide R3, ala 2): construto parado, trave nos ombros, dois pratos nas correntes
# ---------------------------------------------------------------------------
K, _lp = sb.K, sb._lp
SC_X, SC_Y, SC_Z, SC_PAN = 1.45, 0.3, 2.62, 1.5            # meia-trave, recuo da trave (atrás do elmo), altura dela, altura do prato
SC_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),                  # pernas-coluna e bacia: nunca saem do chão
    "body": _up((0, 0, 1.4), "root"),                        # tronco-pilar: gira (rot y) e inclina pouco
    "core": _up((0, -0.6, 1.95), "body"),                    # a fresta acesa do peito
    "head": _up((0, 0, 2.6), "body"),
    "beam": _up((0, SC_Y, SC_Z), "body"),                    # a trave: rot z > 0 = o lado +X sobe
    "pan_r": _up((SC_X, SC_Y, SC_Z - 0.06), "beam"),         # prato cheio (+X): contra-gira para ficar a prumo
    "pan_l": _up((-SC_X, SC_Y, SC_Z - 0.06), "beam"),        # prato vazio (-X), só brasa
    "fire_r": _up((SC_X, SC_Y, SC_PAN + 0.04), "pan_r"),
    "fire_l": _up((-SC_X, SC_Y, SC_PAN + 0.04), "pan_l"),
    "weight": _up((SC_X + 0.1, SC_Y - 0.1, SC_PAN + 0.2), "pan_r"),      # o peso que cai do prato (summon)
}


def tribute_scales(cid="mob_tribute_scales"):
    import concordia_kit
    arm = mk.lp.make_armature("rig_" + cid, SC_BONES)
    M = _mats(cid)
    P = _Parts(cid)
    # ---------------- pernas-coluna, bacia e saiote (root: parados) ----------------
    for sd in (1, -1):
        P.add("root", _flat(_lathe("col%d" % sd, [(0.46, 0.0), (0.46, 0.1), (0.34, 0.2), (0.29, 0.5), (0.27, 0.95), (0.38, 1.08), (0.38, 1.2)], M["bronze_d"], 8, (sd * 0.5, 0, 0))),
              _ring("colband%d" % sd, (sd * 0.5, 0, 0.22), 0.35, 0.05, M["iron_l"], 8, 4), _ring("colcap%d" % sd, (sd * 0.5, 0, 1.0), 0.33, 0.05, M["brass"], 8, 4),
              _crack("colcrack%d" % sd, [(sd * 0.5 - 0.1, -0.3, 0.85), (sd * 0.5 + 0.04, -0.33, 0.62), (sd * 0.5 - 0.04, -0.36, 0.4)], M, 0.025))
    P.add("root", _flat(_lathe("pelvis", [(0.6, 1.12), (0.92, 1.2), (0.92, 1.4), (0.6, 1.46)], M["iron"], 8)))
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        d = V((c(a), s(a) * 0.8, 0))
        P.add("root", _flat(ck.blade("tasset%d" % k, d * 0.86 + V((0, 0, 1.36)), d * 1.0 + V((0, 0, 0.82 + 0.08 * (k % 2))), 0.5, 0.05, M["bronze" if k % 2 else "iron_l"], (-d.y, d.x, 0), 0.25)))
    # ---------------- tronco-pilar ----------------
    P.add("body", _flat(_lathe("pillar", [(0.6, 1.38), (0.72, 1.5), (0.6, 1.72), (0.56, 2.16), (0.76, 2.34), (0.84, 2.48), (0.52, 2.6)], M["bronze"], 8)),
          _ring("band0", (0, 0, 1.52), 0.71, 0.055, M["iron"], 8, 4), _ring("band1", (0, 0, 2.3), 0.74, 0.055, M["iron"], 8, 4),
          ck.box("slot_in", (0.2, 0.1, 0.56), (0, -0.56, 1.94), M["ink"]), ck.box("slot_frame", (0.34, 0.06, 0.7), (0, -0.53, 1.94), M["brass"], 0.01),
          _rivets("rv", [(c(a) * 0.6, s(a) * 0.6, 1.76) for a in (-0.5, -2.64, 0.6, 2.54, 1.57)], 0.05, M["brass"]),
          _crack("cr0", [(0.3, -0.5, 2.2), (0.22, -0.54, 2.0), (0.34, -0.48, 1.78)], M, 0.025), _crack("cr1", [(-0.26, -0.52, 1.74), (-0.36, -0.5, 1.58), (-0.28, -0.62, 1.48)], M, 0.022, True))
    for sd in (1, -1):
        P.add("body", _plate("pauldron%d" % sd, (sd * 0.78, 0.04, 2.4), (0.36, 0.38, 0.26), M["iron_l"]), _plate("pauldron_b%d" % sd, (sd * 0.92, 0.04, 2.3), (0.3, 0.34, 0.2), M["iron"]))
    P.add("core", ck.box("slot_fire", (0.15, 0.06, 0.5), (0, -0.585, 1.94), M["ember"]), mk.blob("slot_hot", 1.0, (0, -0.6, 1.84), M["ember_l"], (0.06, 0.03, 0.12), 1))
    # ---------------- elmo sem rosto: chapa lisa, uma cinta, nenhum olho ----------------
    P.add("head", _lathe("helm", [(0.3, 2.56), (0.38, 2.68), (0.38, 2.96), (0.3, 3.1), (0.12, 3.18)], M["bronze_d"], 10),
          _ring("helm_band", (0, 0, 2.8), 0.385, 0.04, M["brass"], 10, 4), _ring("gorget", (0, 0, 2.6), 0.36, 0.07, M["iron"], 10, 4),
          _slab("faceplate", (0, -0.36, 2.86), (0.44, 0.07, 0.36), M["iron_l"], (0.8, 1.0), 0.01), mk.blob("helm_knob", 0.09, (0, 0, 3.2), M["brass"], (1, 1, 0.8), 1))
    # ---------------- a trave, o fiel, os braços que a seguram e as cinco fitas ----------------
    P.add("beam", _slab("beam", (0, SC_Y, SC_Z), (2 * SC_X + 0.1, 0.22, 0.2), M["iron"], (1.0, 0.8), 0.02), ck.box("boss", (0.56, 0.36, 0.32), (0, SC_Y, SC_Z), M["bronze"], 0.03),
          _flat(ck.blade("needle", (0, SC_Y, SC_Z + 0.12), (0, SC_Y, SC_Z + 0.98), 0.2, 0.06, M["brass_p"], (1, 0, 0), 0.25)), mk.blob("needle_hub", 0.11, (0, SC_Y - 0.19, SC_Z), M["brass"], (1, 0.6, 1), 1))
    for sd in (1, -1):
        S, G = V((sd * 0.8, 0.06, 2.4)), V((sd * 0.96, SC_Y, SC_Z - 0.02))
        P.add("beam", ck.box("endcap%d" % sd, (0.2, 0.3, 0.28), (sd * SC_X, SC_Y, SC_Z), M["bronze"], 0.02), _ring("hook%d" % sd, (sd * SC_X, SC_Y, SC_Z - 0.16), 0.08, 0.03, M["brass"], 8, 4, ((1, 0, 0), (0, 0, 1))),
              ck.tube("arm%d" % sd, S, G, 0.19, 0.15, M["bronze_d"], 7), mk.blob("fist%d" % sd, 0.21, G, M["iron_l"], (1.0, 1.1, 1.0), 1), _ring("cuff%d" % sd, S.lerp(G, 0.62), 0.17, 0.035, M["brass"], 8, 4, ((0, 1, 0.3), (0, -0.3, 1))))
    for k, ((_n, col), x) in enumerate(zip(concordia_kit.RIBBONS, (-1.27, -0.64, 0.0, 0.64, 1.27))):
        rm = ck.mat("m_%s_rib_%s" % (cid, _n), col, 0.75)
        y0 = SC_Y - 0.13 if x else SC_Y + 0.2
        fw = -1 if x else 1                                                                    # a do meio pende atrás, no pé do fiel
        P.add("beam", ck.box("ribwrap%d" % k, (0.15, 0.27, 0.25) if x else (0.6, 0.12, 0.12), (x, SC_Y, SC_Z) if x else (0, SC_Y + 0.14, SC_Z + 0.2), rm, 0.01))
        for j, dx in enumerate((-0.07, 0.08)):
            top, end = V((x + dx * 0.5, y0, SC_Z - 0.06)), V((x + dx * 1.6, y0 + fw * 0.07, SC_Z - 0.56 - 0.1 * j))
            P.add("beam", _flat(ck.blade("rib%d_%d" % (k, j), top, end, 0.12, 0.02, rm, (1, 0, 0), 0.5)),
                  _flat(ck.blade("ribburn%d_%d" % (k, j), end + V((0, 0, 0.07)), end + V((dx * 0.3, 0, -0.07)), 0.09, 0.022, M["ink"], (1, 0, 0), 0.4)))     # ponta queimada
    # ---------------- os dois pratos nas correntes ----------------
    for sd, n in ((1, "r"), (-1, "l")):
        cx = sd * SC_X
        P.add("pan_" + n, _lathe("dish_" + n, [(0.1, SC_PAN - 0.08), (0.46, SC_PAN - 0.06), (0.6, SC_PAN + 0.08), (0.565, SC_PAN + 0.1), (0.44, SC_PAN + 0.0), (0.08, SC_PAN - 0.01)], M["brass"], 12, (cx, SC_Y, 0)),
              _ring("dishrim_" + n, (cx, SC_Y, SC_PAN + 0.09), 0.58, 0.035, M["bronze"], 12, 4), mk.blob("dishboss_" + n, 0.1, (cx, SC_Y, SC_PAN - 0.1), M["bronze_d"], (1, 1, 0.7), 1))
        for k in range(3):
            a = math.pi / 2 + k * math.tau / 3
            rim = V((cx + c(a) * 0.53, SC_Y + s(a) * 0.53, SC_PAN + 0.1))
            top = V((cx, SC_Y, SC_Z - 0.22))
            P.add("pan_" + n, _chain("chain_%s%d_" % (n, k), [top, top.lerp(rim, 0.5) + V((c(a) * 0.06, s(a) * 0.06, 0)), rim], 0.05, M, 0.115))
    # prato cheio (+X): monte de fichas de latão com brasa nas frestas; o peso de bronze em cima (osso `weight`)
    cx = SC_X
    P.add("pan_r", _plate("heap", (cx, SC_Y, SC_PAN), (0.4, 0.4, 0.2), M["brass_p"], 2, 0.0))
    for k, (a, rr, z) in enumerate(((0.3, 0.3, 0.12), (1.5, 0.36, 0.08), (2.7, 0.26, 0.13), (3.8, 0.38, 0.07), (5.0, 0.3, 0.11), (0.9, 0.1, 0.2))):
        p = V((cx + c(a) * rr, SC_Y + s(a) * rr, SC_PAN + z))
        P.add("pan_r", _flat(ck.tube("token%d" % k, p, p + V((c(a) * 0.02, s(a) * 0.02, 0.035)), 0.1, 0.1, M["brass" if k % 2 else "bronze"], 8)))
    P.add("fire_r", [mk.blob("glow_r%d" % k, 1.0, (cx + c(a) * 0.36, SC_Y + s(a) * 0.36, SC_PAN + 0.07), M["ember"], (0.09, 0.09, 0.05), 1) for k, a in enumerate((0.9, 2.1, 3.2, 4.4, 5.6))])
    wc = V(SC_BONES["weight"][0])
    P.add("weight", _flat(_lathe("weight", [(0.17, -0.02), (0.21, 0.03), (0.15, 0.24), (0.07, 0.28)], M["bronze_d"], 8, tuple(wc))), _ring("weight_band", wc + V((0, 0, 0.05)), 0.2, 0.025, M["iron_l"], 8, 4),
          _ring("weight_ring", wc + V((0, 0, 0.33)), 0.07, 0.022, M["iron_l"], 8, 4, ((1, 0, 0), (0, 0, 1))))
    # prato vazio (-X): só a brasa (laranja-âmbar baixo, nunca o vermelho de aviso) e uns carvões
    cx = -SC_X
    P.add("fire_l", _dome("embers", (cx, SC_Y, SC_PAN), (0.4, 0.4, 0.14), M["ember"], 2, 0.0))
    for k, (a, rr) in enumerate(((0.4, 0.16), (2.3, 0.22), (4.3, 0.2))):
        p = V((cx + c(a) * rr, SC_Y + s(a) * rr, SC_PAN + 0.1))
        P.add("fire_l", mk.cone("tongue%d" % k, p, p + V((0.02, 0, 0.26 + 0.06 * k)), 0.09, M["ember_l"], 5))
    for k, (a, rr) in enumerate(((1.3, 0.3), (3.3, 0.34), (5.4, 0.3), (0.2, 0.36))):
        P.add("pan_l", _flat(mk.blob("coal%d" % k, 1.0, (cx + c(a) * rr, SC_Y + s(a) * rr, SC_PAN + 0.1), M["ash_d" if k % 2 else "ink"], (0.11, 0.09, 0.07), 1)))
    P.finish(arm)
    _sc_clips(arm)
    sb._plant(arm, cid)
    return arm


def _sc_clips(arm):
    def beam(seq):
        """seq = [(quadro, tomba°[, prato +X desce m[, prato -X desce m[, pratos para fora°[, pratos para a frente°]]]])]: tomba > 0 = o prato
        vazio (-X) desce. Os pratos contra-giram para ficar a prumo."""
        d = {"beam": [], "pan_r": [], "pan_l": []}
        for q in seq:
            t, dr, dl, out, fw = (list(q[1:]) + [0, 0, 0, 0])[:5]
            t -= 6                                                                           # as chaves abaixo foram escritas com o repouso em 4: o repouso é -2 (o prato CHEIO pesa mais)
            d["beam"].append(K(q[0], (0, 0, t)))
            d["pan_r"].append(K(q[0], (-fw, 0, -t + out), (0, -dr, 0)))
            d["pan_l"].append(K(q[0], (-fw, 0, -t - out), (0, -dl, 0)))
        return d
    fire = lambda seq: {"fire_r": [K(f, sc=(1, v, 1)) for f, v in seq], "fire_l": [K(f, sc=(1 + (v - 1) * 0.15, v, 1 + (v - 1) * 0.15)) for f, v in seq], "core": [K(f, sc=(1, 1 + (v - 1) * 0.3, 1)) for f, v in seq]}

    def loop(n, step, amp, yaw):
        d = {"body": _lp(n, step, lambda ph: ((0.6 * s(ph), yaw * s(ph), 0), Z0, ONE)), "head": _lp(n, step, lambda ph: ((0, 2.5 * yaw * s(ph - 0.8), 0), Z0, ONE)),
             "beam": _lp(n, step, lambda ph: ((0, 0, -2 + amp * s(ph)), Z0, ONE)), "pan_r": _lp(n, step, lambda ph: ((0, 0, 2 - amp * s(ph) + 1.5 * s(ph * 2)), Z0, ONE)),
             "pan_l": _lp(n, step, lambda ph: ((0, 0, 2 - amp * s(ph) - 1.5 * s(ph * 2 + 0.7)), Z0, ONE)),
             "fire_r": _lp(n, step, lambda ph: (Z0, Z0, (1, 1 + 0.2 * s(ph * 3), 1))), "fire_l": _lp(n, step, lambda ph: (Z0, Z0, (1, 1 + 0.22 * s(ph * 3 + 1.0), 1))),
             "core": _lp(n, step, lambda ph: (Z0, Z0, (1, 1 + 0.06 * s(ph * 2), 1)))}
        return d
    # idle: a trave pesa devagar (o lado vazio, que já pagou tudo, fica um pouco mais baixo); run = o mesmo mais agitado (ela não anda)
    _sclip(arm, "idle", 64, loop(64, 4, 3.0, 1.5), loop=True)
    _sclip(arm, "run", 24, loop(24, 2, 6.0, 3.0), loop=True)
    G = {}
    # pancada de prato (5): o tronco gira e o prato cheio vem para a frente como um mangual
    G["strike"] = (dict({"body": [K(3, (-2, 16, 0)), K(5, (4, -30, 0)), K(8, (3, -32, 0)), K(15, Z0)], "head": [K(3, (0, -10, 0)), K(5, (4, 12, 0)), K(12, Z0)]},
                        **beam([(3, 10, 0, 0, 6, -12), (5, -8, 0.1, 0, 24, 34), (8, -6, 0.08, 0, 16, 26), (11, 2, 0, 0, -6, -8), (15, 4)]), **fire([(3, 1.2), (5, 1.8), (10, 1.0)])), 5, 16)
    # empurrão (5): o tronco tomba para a frente e os dois pratos balançam juntos adiante
    G["lunge"] = (dict({"body": [K(3, (-5, 0, 0)), K(5, (10, 0, 0)), K(8, (9, 0, 0)), K(15, Z0)], "head": [K(3, (-4, 0, 0)), K(5, (8, 0, 0)), K(12, Z0)]},
                       **beam([(3, 4, 0, 0, 0, -16), (5, 4, 0.06, 0.06, 6, 40), (8, 4, 0.05, 0.05, 4, 30), (12, 4, 0, 0, 0, -8), (16, 4)]), **fire([(3, 1.2), (5, 1.7), (11, 1.0)])), 5, 20)
    # Pesagem (cast_ground, 10): o prato cheio sobe alto e DESCE com força até quase o chão; o vazio dispara para cima
    G["ground"] = (dict({"body": [K(5, (-2, 6, -3)), K(8, (-3, 8, -4)), K(10, (3, -6, 5)), K(13, (2, -5, 4)), K(21, Z0)], "head": [K(8, (-6, 8, 0)), K(10, (8, -8, 0)), K(16, Z0)]},
                        **beam([(5, 20), (8, 26), (10, -27, 0.16), (12, -22, 0.08), (14, -25, 0.13), (19, -4), (23, 4)]), **fire([(5, 1.3), (8, 1.6), (10, 2.4), (14, 1.6), (20, 1.0)])), 10, 24)
    # um peso cai do prato (summon, 11): a trave pende para o lado cheio, o peso salta e cai no chão à frente; outro nasce no monte
    drop = (dict({"body": [K(6, (0, -8, 3)), K(11, (2, -10, 4)), K(17, (1, -6, 2)), K(24, Z0)], "head": [K(6, (4, -14, 0)), K(11, (10, -18, 0)), K(17, (8, -14, 0)), K(24, Z0)],
                  "weight": [K(5, Z0), K(8, (0, 0, -30), (0.1, 0.34, 0.1)), K(11, (40, 0, -80), (0.5, -1.3, 0.7)), K(12, (46, 0, -84), (0.56, -1.24, 0.76)), K(13, (48, 0, -86), (0.6, -1.3, 0.8)),
                             K(18, (48, 0, -86), (0.6, -1.3, 0.8)), K(20, (48, 0, -86), (0.6, -1.3, 0.8), (0.02, 0.02, 0.02)), K(21, Z0, Z0, (0.02, 0.02, 0.02)), K(26, Z0)]},
                 **beam([(5, -6), (8, -12, 0.04), (11, 2), (14, -3), (18, 4), (26, 4)]), **fire([(8, 1.5), (11, 2.0), (16, 1.2), (22, 1.0)])), 11, 26)
    # a balança range (7): o elmo ergue, a trave bate de um lado para o outro, as brasas sobem
    G["shout"] = (dict({"body": [K(4, (-4, 0, 0)), K(7, (-7, 0, 0)), K(15, (-6, 0, 0)), K(21, Z0)], "head": [K(4, (-8, 0, 0)), K(7, (-18, 0, 0)), K(15, (-16, 0, 0)), K(21, Z0)]},
                       **beam([(4, 4), (7, 16, 0, 0, 8), (9, -8, 0, 0, 8), (11, 15, 0, 0, 8), (13, -7, 0, 0, 8), (15, 13, 0, 0, 6), (17, -3), (21, 4)]),
                       **fire([(4, 1.2), (7, 2.6), (9, 2.0), (11, 2.6), (13, 2.0), (15, 2.4), (21, 1.0)])), 7, 22)
    # varrida da trave (atk_sweep, 8): arma para um lado e gira o tronco inteiro; os pratos abrem para fora na ponta das correntes
    G["spin"] = (dict({"body": [K(4, (-2, 58, 0)), K(6, (2, 0, 0)), K(8, (3, -70, 0)), K(11, (3, -96, 0)), K(15, (1, -60, 0)), K(22, Z0)],
                       "head": [K(4, (0, -30, 0)), K(8, (0, 20, 0)), K(12, (0, 30, 0)), K(20, Z0)]},
                      **beam([(4, 6, 0, 0, 8, -14), (6, 2, 0, 0, 26, 10), (8, 0, 0, 0, 36, 24), (11, 0, 0, 0, 30, 10), (15, 3, 0, 0, 12, -8), (19, 4, 0, 0, -4), (22, 4)]),
                      **fire([(4, 1.3), (8, 2.0), (14, 1.2), (20, 1.0)])), 8, 22)
    # guarda (6): a trave nivela e os pratos fecham à frente do tronco
    G["brace"] = (dict({"body": [K(6, (3, 0, 0)), K(12, (3, 0, 0))], "head": [K(6, (10, 0, 0)), K(12, (10, 0, 0))]}, **beam([(6, 0, 0, 0, -14, 22), (12, 0, 0, 0, -14, 22)]), **fire([(6, 0.6), (12, 0.6)])), 6, 18)
    _families(arm, G, {"summon": drop})
    jolt = dict({"body": [K(3, (2, 0, 0), Z0, (1.02, 0.97, 1.02)), K(9, (2, 0, 0), Z0, (1.02, 0.97, 1.02))]}, **beam([(3, 4, 0, 0, 0, 14), (9, 4, 0, 0, 0, 10)]))
    _sclip(arm, "dash", 12, jolt)
    _sclip(arm, "jump", 14, dict({"body": [K(3, Z0, Z0, (1.02, 0.96, 1.02)), K(7, Z0, Z0, (0.98, 1.04, 0.98)), K(11, Z0, Z0, (1.02, 0.97, 1.02))]}, **beam([(3, 4), (7, 4, -0.12, -0.12, 8), (11, 4, 0.05, 0.05)])))
    _sclip(arm, "hit", 10, dict({"body": [K(2, (-5, 0, 3)), K(5, (2, 0, -2)), K(9, Z0)], "head": [K(2, (-10, 0, 5)), K(6, Z0)]}, **beam([(2, -8, 0, 0, 6, -10), (5, 10, 0, 0, 0, 6), (8, 2), (10, 4)]), **fire([(2, 0.6), (6, 1.2), (9, 1.0)])))
    # die: a balança tomba para o lado vazio; o tronco pende junto, o elmo cai sobre o peito e as brasas apagam
    _sclip(arm, "die", 34, dict({
        "body": [K(4, (-4, 0, -3)), K(10, (2, 0, 6)), K(16, (4, 0, 14)), K(21, (5, 0, 17)), K(24, (5, 0, 16)), K(27, (5, 0, 17))],
        "head": [K(4, (-10, 0, 0)), K(12, (8, 0, 8)), K(18, (22, 0, 14)), K(23, (26, 0, 16))],
        "beam": [K(4, (0, 0, -10)), K(10, (0, 0, 18)), K(16, (0, 0, 30)), K(21, (0, 0, 34)), K(24, (0, 0, 32)), K(27, (0, 0, 34))],
        "pan_l": [K(4, (0, 0, 10)), K(10, (0, 0, -22)), K(16, (0, 0, -14)), K(21, (0, 0, -6)), K(27, (0, 0, -6))],
        "pan_r": [K(4, (0, 0, 10)), K(10, (0, 0, -30)), K(16, (0, 0, -58)), K(19, (0, 0, -40)), K(22, (0, 0, -54)), K(25, (0, 0, -47)), K(29, (0, 0, -51))],
        "weight": [K(8, Z0), K(12, (0, 0, 30), (-0.3, 0.1, 0)), K(16, (0, 0, 70), (-0.7, -0.2, 0), (0.02, 0.02, 0.02)), K(30, (0, 0, 70), (-0.7, -0.2, 0), (0.02, 0.02, 0.02))],
        "fire_r": [K(4, sc=(1, 1.6, 1)), K(12, sc=(1, 0.6, 1)), K(20, sc=(1, 0.15, 1)), K(28, sc=(1, 0.1, 1))],
        "fire_l": [K(4, sc=(1.1, 2.2, 1.1)), K(12, sc=(1, 1.0, 1)), K(20, sc=(0.8, 0.3, 0.8)), K(28, sc=(0.6, 0.1, 0.6))],
        "core": [K(4, sc=(1, 1.3, 1)), K(14, sc=(1, 0.6, 1)), K(24, sc=(0.3, 0.1, 0.3))]}))


# ---------------------------------------------------------------------------
# O Arauto Desperto (raide R3, ala 3; forma de transição do Arauto): paira, fuligem rachada, corneta fundida no peito,
# as correntes erguidas atrás em seis pontas
# ---------------------------------------------------------------------------
SOOT = (0.15, 0.14, 0.14)
SOOT_L = (0.25, 0.23, 0.22)
HR_HOV = 0.2                           # os pés nunca tocam o chão
HR_CHAINS = (      # (osso, lado, ponta relativa ao pivô, arco para fora): alto, meio, baixo de cada lado
    ("chain_ru", 1, (0.5, 0.2, 1.12), 0.16), ("chain_rm", 1, (1.0, 0.16, 0.6), 0.2), ("chain_rd", 1, (1.08, 0.14, 0.0), 0.22),
    ("chain_lu", -1, (-0.5, 0.2, 1.12), 0.16), ("chain_lm", -1, (-1.0, 0.16, 0.6), 0.2), ("chain_ld", -1, (-1.08, 0.14, 0.0), 0.22))
HR_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.98), "root"),                       # quadril (paira: sobe e desce aqui)
    "chest": _up((0, 0, 1.2), "body"),
    "head": _up((0, 0, 1.64), "chest"),
    "core": _up((0, -0.28, 1.32), "chest"),                  # a boca da corneta fundida no peito (escala = sopro)
    "shroud": _up((0, 0, 0.96), "body"),                     # mortalha rasgada pendurada
    "leg_r": _up((0.16, 0, 0.94), "body"), "leg_l": _up((-0.16, 0, 0.94), "body"),
    "arm_r": _up((0.44, 0, 1.46), "chest"), "fore_r": _up((0.58, -0.02, 1.16), "arm_r"),
    "arm_l": _up((-0.44, 0, 1.46), "chest"), "fore_l": _up((-0.58, -0.02, 1.16), "arm_l"),       # -X: o braço do mangual (como o Arauto de campo)
}
for _hn, _hs, _ht, _hb in HR_CHAINS:
    HR_BONES[_hn] = _up((_hs * 0.14, 0.24, 1.44), "chest")


def herald_risen(cid="mob_herald_risen"):
    arm = mk.lp.make_armature("rig_" + cid, HR_BONES)
    M = _mats(cid)
    M["soot"], M["soot_l"] = ck.mat("m_%s_soot" % cid, SOOT, 1.0), ck.mat("m_%s_soot_l" % cid, SOOT_L, 1.0)
    P = _Parts(cid)
    so, sol = M["soot"], M["soot_l"]
    # ---------------- quadril, mortalha, pernas penduradas ----------------
    P.add("body", mk.blob("pelvis", 1.0, (0, 0, 0.98), so, (0.27, 0.2, 0.18), 2), _ring("belt", (0, 0, 1.04), 0.26, 0.04, M["iron_d"], 10, 4),
          _crack("pcrack", [(-0.14, -0.19, 1.0), (0.0, -0.21, 0.92), (0.12, -0.19, 0.98)], M, 0.018))
    for k, (a, ln, w) in enumerate(((-1.57, 0.62, 0.26), (-0.5, 0.46, 0.2), (0.6, 0.56, 0.2), (1.57, 0.7, 0.28), (2.5, 0.5, 0.2), (3.7, 0.58, 0.2))):
        d = V((c(a) * 0.25, s(a) * 0.19, 0))
        P.add("shroud", _flat(ck.blade("rag%d" % k, d + V((0, 0, 1.0)), d * 1.5 + V((0.03 * (k % 3 - 1), 0, 1.0 - ln)), w, 0.02, M["cloth" if k % 2 == 0 else "cloth_d"], (-d.y, d.x, 0), 0.3)))
    for sd, n in ((1, "r"), (-1, "l")):
        H, Kn, An, T = V((sd * 0.16, 0, 0.94)), V((sd * 0.18, -0.05, 0.64)), V((sd * 0.18, 0.0, 0.38)), V((sd * 0.18, -0.07, HR_HOV))
        P.add("leg_" + n, ck.tube("thigh_" + n, H, Kn, 0.12, 0.095, so, 7), _ring("kneeglow_" + n, Kn, 0.1, 0.024, M["ember"], 8, 4),
              ck.tube("greave_" + n, Kn + V((0, 0, -0.04)), An, 0.11, 0.085, M["iron"], 7), mk.cone("toe_" + n, An, T, 0.085, M["iron_d"], 6),
              mk.cone("kneespike_" + n, Kn + V((0, -0.08, 0)), Kn + V((0, -0.24, 0.05)), 0.05, M["horn"], 5))
    # ---------------- tronco de fuligem rachado, o que sobrou da couraça, ombreiras ----------------
    P.add("chest", mk.blob("torso", 1.0, (0, 0, 1.28), so, (0.36, 0.25, 0.32), 2), mk.blob("waist", 1.0, (0, 0, 1.08), sol, (0.24, 0.18, 0.16), 2),
          _plate("cuirass", (-0.16, -0.13, 1.36), (0.2, 0.14, 0.2), M["iron_l"]), ck.tube("gorget", (0, 0, 1.52), (0, 0, 1.64), 0.26, 0.19, M["iron_d"], 10),
          _crack("tc0", [(0.3, -0.12, 1.46), (0.24, -0.2, 1.3), (0.3, -0.16, 1.14)], M, 0.022), _crack("tc1", [(0.24, -0.2, 1.3), (0.14, -0.235, 1.2), (0.1, -0.2, 1.06)], M, 0.018, True),
          _crack("tc2", [(-0.3, -0.13, 1.2), (-0.2, -0.2, 1.12), (-0.08, -0.19, 1.02)], M, 0.02), _crack("tb0", [(-0.2, 0.2, 1.46), (-0.06, 0.245, 1.3), (-0.14, 0.2, 1.1)], M, 0.022),
          _crack("tb1", [(0.22, 0.19, 1.4), (0.1, 0.24, 1.26), (0.2, 0.2, 1.08)], M, 0.02, True))
    for sd in (1, -1):
        pc = V((sd * 0.45, 0, 1.5))
        P.add("chest", _plate("pauldron%d" % sd, pc, (0.25, 0.24, 0.16), M["iron"]), _plate("pauldron_b%d" % sd, pc + V((sd * 0.12, 0, -0.08)), (0.19, 0.21, 0.12), M["iron_l"]),
              mk.cone("ps0_%d" % sd, pc + V((sd * 0.06, -0.08, 0.08)), pc + V((sd * 0.24, -0.14, 0.36)), 0.06, M["horn"], 5),
              mk.cone("ps1_%d" % sd, pc + V((sd * 0.05, 0.1, 0.08)), pc + V((sd * 0.2, 0.2, 0.3)), 0.05, M["horn_d"], 5),
              _crack("pc%d" % sd, [pc + V((sd * 0.1, -0.2, 0.04)), pc + V((sd * 0.24, -0.1, -0.02)), pc + V((sd * 0.26, 0.06, -0.05))], M, 0.018))
    # a corneta PARTIDA e FUNDIDA no peito: a boca virada para a frente no esterno, o corpo do chifre sobe pelo ombro +X e quebra;
    # o outro pedaço ficou soldado nas costas; bronze escorrido em volta da boca
    bell = V((0.04, -0.25, 1.32))
    pts = [bell + V((0, 0.03, 0)), V((0.14, -0.2, 1.44)), V((0.3, -0.08, 1.6)), V((0.4, 0.1, 1.68))]
    cr = _cr(pts, 3)
    rad = [0.15 - 0.09 * (i / (len(cr) - 1)) ** 0.8 for i in range(len(cr))]
    P.add("chest", _sweep("trumpet", cr, rad, M["horn"], 8), _ring("trumpet_bell", bell + V((0, -0.035, 0)), 0.165, 0.035, M["bronze"], 10, 4, ((1, 0, 0), (0, 0, 1))),
          mk.blob("trumpet_in", 1.0, bell + V((0, -0.03, 0)), M["ink"], (0.14, 0.03, 0.14), 1), mk.blob("trumpet_break", 0.075, cr[-1], M["ember"], (1, 1, 0.7), 1),
          _ring("trumpet_band0", cr[3], rad[3] * 1.08, 0.016, M["brass"], 8, 4, ((1, 0, 0), (cr[4] - cr[2]).cross(V((1, 0, 0))))),
          _ring("trumpet_band1", cr[6], rad[6] * 1.1, 0.014, M["brass"], 8, 4, ((1, 0, 0), (cr[7] - cr[5]).cross(V((1, 0, 0))))),
          _vine("trumpet_piece", [(0.34, 0.2, 1.58), (0.3, 0.3, 1.44), (0.18, 0.31, 1.26)], 0.065, 0.02, M["horn_d"], 6, 2))
    for k, a in enumerate((0.5, 1.9, 3.3, 4.4, 5.5)):                                         # bronze escorrido / rachaduras em volta da boca
        d = V((c(a), 0, s(a)))
        P.add("chest", _crack("melt%d" % k, [bell + d * 0.17 + V((0, -0.02, 0)), bell + d * 0.27 + V((0, 0.0, -0.03)), bell + d * 0.34 + V((0.02, 0.03, -0.1))], M, 0.022, k % 2 == 0))
    P.add("core", mk.blob("blast", 1.0, bell + V((0, -0.045, 0)), M["ember"], (0.105, 0.03, 0.105), 2), mk.blob("blast_hot", 1.0, bell + V((0, -0.06, -0.02)), M["ember_l"], (0.05, 0.025, 0.05), 1))
    # ---------------- elmo do Arauto: grade de fornalha no lugar do rosto, chifre -X inteiro, o +X partido; a calota agora rachada ----------------
    hc, hr = V((0, 0, 1.9)), 0.3
    P.add("head", ck.ball("helm", hr * 1.13, hc + V((0, hr * 0.03, hr * 0.03)), M["iron"], (1.0, 1.04, 1.04)),
          ck.box("grate_in", (hr * 1.1, hr * 0.2, hr * 0.8), hc + V((0, -hr * 1.0, -hr * 0.1)), M["ink"]),
          ck.box("grate_fire", (hr * 0.96, hr * 0.08, hr * 0.66), hc + V((0, -hr * 1.08, -hr * 0.1)), M["ember"]),
          ck.tube("grate_top", hc + V((-hr * 0.62, -hr * 1.1, hr * 0.32)), hc + V((hr * 0.62, -hr * 1.1, hr * 0.32)), hr * 0.09, hr * 0.09, M["iron_l"], 5),
          ck.tube("grate_bot", hc + V((-hr * 0.56, -hr * 1.1, -hr * 0.52)), hc + V((hr * 0.56, -hr * 1.1, -hr * 0.52)), hr * 0.09, hr * 0.09, M["iron_l"], 5),
          ck.tube("helm_rim", hc + V((0, 0, -hr * 0.9)), hc + V((0, 0, -hr * 0.72)), hr * 1.0, hr * 1.06, M["iron_d"], 12),
          _plate("brow", hc + V((0, -hr * 0.7, hr * 0.42)), (hr * 0.8, hr * 0.5, hr * 0.26), M["iron_d"]),
          _vine("horn_a", [hc + V((-hr * 0.8, 0, hr * 0.5)), hc + V((-hr * 1.5, hr * 0.1, hr * 0.8)), hc + V((-hr * 1.8, -hr * 0.1, hr * 1.5)), hc + V((-hr * 1.4, -hr * 0.4, hr * 2.2))], hr * 0.26, hr * 0.04, M["horn"], 6, 3),
          _vine("horn_b", [hc + V((hr * 0.8, 0, hr * 0.5)), hc + V((hr * 1.3, hr * 0.08, hr * 0.72)), hc + V((hr * 1.5, hr * 0.05, hr * 1.0))], hr * 0.26, hr * 0.2, M["horn_d"], 6, 3),
          ck.tube("horn_cap", hc + V((hr * 1.42, hr * 0.06, hr * 0.9)), hc + V((hr * 1.52, hr * 0.05, hr * 1.04)), hr * 0.24, hr * 0.22, M["bronze"], 7),
          mk.blob("horn_ember", hr * 0.16, hc + V((hr * 1.54, hr * 0.05, hr * 1.07)), M["ember"], (1, 1, 0.6), 1),
          _crack("hc0", [hc + V((-0.06, -0.2, 0.3)), hc + V((0.04, -0.02, 0.36)), hc + V((-0.03, 0.18, 0.31))], M, 0.022, True),
          _crack("hc1", [hc + V((0.04, -0.02, 0.36)), hc + V((0.2, 0.04, 0.28)), hc + V((0.28, 0.14, 0.16))], M, 0.018))
    for k, x in enumerate((-0.4, -0.13, 0.13, 0.4)):
        P.add("head", ck.tube("bar%d" % k, hc + V((x * hr, -hr * 1.14, -hr * 0.52)), hc + V((x * hr, -hr * 1.14, hr * 0.32)), hr * 0.055, hr * 0.055, M["iron_d"], 5))
    # ---------------- braços: fuligem, brasa nos cotovelos, braçais; mão de garras (+X), mangual (-X) ----------------
    for sd, n in ((1, "r"), (-1, "l")):
        S, E, W = V((sd * 0.44, 0, 1.46)), V((sd * 0.58, -0.02, 1.16)), V((sd * 0.6, -0.1, 0.86))
        P.add("arm_" + n, ck.tube("up_" + n, S, E, 0.115, 0.095, so, 7), _crack("ac_" + n, [S.lerp(E, 0.2) + V((sd * 0.09, -0.06, 0)), S.lerp(E, 0.5) + V((sd * 0.1, -0.02, 0)), S.lerp(E, 0.8) + V((sd * 0.07, -0.07, 0))], M, 0.016))
        P.add("fore_" + n, _ring("elglow_" + n, E, 0.1, 0.026, M["ember"], 8, 4, ((1, 0, 0), (0, 1, 0.2))), ck.tube("bracer_" + n, E.lerp(W, 0.2), W, 0.12, 0.1, M["iron_l"], 7),
              mk.blob("hand_" + n, 0.105, W + V((0, -0.01, -0.06)), M["iron"], (1, 1, 1.1), 1))
        if sd == 1:
            for k in range(3):
                b0 = W + V(((k - 1) * 0.06, -0.04, -0.12))
                P.add("fore_r", mk.cone("claw%d" % k, b0, b0 + V(((k - 1) * 0.03, -0.08, -0.16)), 0.035, M["horn_d"], 4))
        else:
            for k in range(3):
                P.add("fore_l", _ring("wrap%d" % k, E.lerp(W, 0.35 + 0.22 * k), 0.125, 0.022, M["iron_d"], 8, 4))
            g = W + V((0, -0.04, -0.08))
            fwd = V((0, -0.8, 0.6)).normalized()
            tip = g + fwd * 0.4
            wc = tip + V((0, -0.3, 0.12))
            P.add("fore_l", ck.tube("haft", g - fwd * 0.12, tip, 0.032, 0.03, M["iron"], 6), _chain("links", [tip, tip + V((0, -0.12, 0.12)), wc + V((0, 0.1, -0.02))], 0.036, M, 0.075),
                  mk.blob("weight", 0.15, wc, M["iron_d"], (1, 1, 1), 2), _ring("weight_glow", wc, 0.152, 0.024, M["ember"], 10, 4, ((1, 0, 0), (0, 0, 1))))
            for k, d in enumerate(((0, -1, 0), (0, 0, 1), (0, 0, -1), (1, -0.3, 0.3), (-1, -0.3, 0.3), (0.5, -0.5, -0.7), (-0.5, -0.5, -0.7))):
                dv = V(d).normalized()
                P.add("fore_l", mk.cone("spike%d" % k, wc + dv * 0.12, wc + dv * 0.29, 0.05, M["horn" if k % 2 == 0 else "horn_d"], 5))
    # ---------------- as seis correntes erguidas: elos grossos em arco, gancho e brasa na ponta ----------------
    P.add("chest", _plate("chainhub", (0, 0.24, 1.44), (0.24, 0.1, 0.16), M["iron_d"]), mk.blob("chainhub_glow", 1.0, (0, 0.3, 1.44), M["ember"], (0.08, 0.04, 0.08), 1))
    for n, sd, t, bow in HR_CHAINS:
        p0 = V(HR_BONES[n][0])
        tip = p0 + V(t)
        mid = p0.lerp(tip, 0.5) + V((sd * bow * 0.5, 0.06, bow))
        dirn = (tip - mid).normalized()
        P.add(n, _chain("lk_" + n, [p0, mid, tip], 0.05, M, 0.1), _ring("tipglow_" + n, tip, 0.06, 0.024, M["ember"], 8, 4, (dirn.orthogonal(), dirn.cross(dirn.orthogonal()))),
              mk.cone("hook_" + n, tip, tip + dirn * 0.3, 0.06, M["iron_l"], 5),
              _flat(mk.cone("barb_" + n, tip + dirn * 0.1, tip + dirn * 0.02 + V((sd * 0.12, 0, -0.14)), 0.035, M["iron_l"], 4)))
    P.finish(arm)
    _hr_clips(arm)
    sb._plant(arm, cid)
    return arm


def _hr_clips(arm):
    CH = [(n, sd, {"u": 1.0, "m": 0.8, "d": 0.55}[n[-1]], i) for i, (n, sd, _t, _b) in enumerate(HR_CHAINS)]

    def chains(seq, only=None):
        """seq = [(quadro, para a frente°, abre°)] nas seis (a de cima leva tudo, a do meio 0,8, a de baixo 0,55)."""
        return {n: [K(q[0], (q[1] * k, 0, -sd * q[2])) for q in seq] for n, sd, k, _i in CH if only is None or n[-1] in only}

    def arms(seq):
        """seq = [(quadro, +X frente°, -X frente°[, abre°[, antebraços dobram°]])]: frente = o braço sobe para a frente."""
        d = {"arm_r": [], "arm_l": [], "fore_r": [], "fore_l": []}
        for q in seq:
            o = q[3] if len(q) > 3 else 0
            fo = q[4] if len(q) > 4 else 0
            d["arm_r"].append(K(q[0], (-q[1], 0, o)))
            d["arm_l"].append(K(q[0], (-q[2], 0, -o)))
            d["fore_r"].append(K(q[0], (-fo, 0, 0)))
            d["fore_l"].append(K(q[0], (-fo, 0, 0)))
        return d
    legs = lambda seq: {"leg_r": [K(f, (a, 0, 2)) for f, a, b in seq], "leg_l": [K(f, (b, 0, -2)) for f, a, b in seq], "shroud": [K(f, ((a + b) * 0.35, 0, 0)) for f, a, b in seq]}       # graus para TRÁS
    core = lambda seq: [K(f, sc=(v, v, 1 + (v - 1) * 1.5)) for f, v in seq]                # o sopro cresce e sai para a frente (z do osso = frente)

    def loop(n, step, lean, sway, trail):
        d = {"root": _lp(n, step, lambda ph: (Z0, (0, 0.04 * s(ph), 0), ONE)), "body": _lp(n, step, lambda ph: ((lean + 1.5 * s(ph + 0.6), 0, 0), Z0, ONE)),
             "chest": _lp(n, step, lambda ph: ((1.5 * s(ph), 0, 0), Z0, (1 + 0.012 * s(ph), 1, 1 + 0.012 * s(ph)))), "head": _lp(n, step, lambda ph: ((-lean * 0.7 + 2 * s(ph - 0.8), 3 * s(ph), 0), Z0, ONE)),
             "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.1 * s(ph * 2), 1, 1 + 0.1 * s(ph * 2)))),
             "leg_r": _lp(n, step, lambda ph: ((trail + 5 * s(ph - 1.0), 0, 2), Z0, ONE)), "leg_l": _lp(n, step, lambda ph: ((trail * 0.7 + 5 * s(ph - 1.6), 0, -2), Z0, ONE)),
             "shroud": _lp(n, step, lambda ph: ((trail * 0.8 + 4 * s(ph - 1.3), 0, 0), Z0, ONE)),
             "arm_r": _lp(n, step, lambda ph: ((trail * 0.5 + 3 * s(ph - 0.5), 0, 4), Z0, ONE)), "arm_l": _lp(n, step, lambda ph: ((trail * 0.3 - 3 * s(ph - 0.5), 0, -4), Z0, ONE)),
             "fore_r": _lp(n, step, lambda ph: ((-8, 0, 0), Z0, ONE)), "fore_l": _lp(n, step, lambda ph: ((-10 - 3 * s(ph), 0, 0), Z0, ONE))}
        for nm, sd, k, i in CH:                                                            # as correntes ondulam em onda, de cima para baixo
            d[nm] = _lp(n, step, lambda ph, sd=sd, i=i: ((-trail * 0.6 + sway * s(ph - 0.7 * (i % 3)), 0, -sd * sway * 0.8 * s(ph - 0.7 * (i % 3) + 1.0)), Z0, ONE))
        return d
    _sclip(arm, "idle", 56, loop(56, 4, 0.0, 5.0, 0.0), loop=True)
    _sclip(arm, "run", 20, loop(20, 2, 12.0, 4.0, 24.0), loop=True)
    G = {}
    # golpe de mangual (5): o braço -X recua alto e desce à frente
    G["strike"] = (dict({"body": [K(3, (-6, 10, 0)), K(5, (10, -14, 0), (0, 0, 0.1)), K(8, (8, -12, 0), (0, 0, 0.08)), K(14, Z0)], "chest": [K(3, (-6, 14, 0)), K(5, (8, -16, 0)), K(8, (6, -14, 0)), K(14, Z0)],
                         "head": [K(3, (4, -10, 0)), K(5, (-4, 10, 0)), K(12, Z0)], "core": core([(3, 1.2), (5, 0.9), (10, 1.0)])},
                        **arms([(3, 0, -70, 16, 20), (5, 10, 80, 6, 10), (8, 8, 70, 6, 10), (14, 0, 0, 0, 0)]), **legs([(3, -6, -4), (5, 12, 8), (12, 0, 0)]),
                        **chains([(3, -10, 8), (5, 16, 2), (9, 6, 0), (14, 0, 0)])), 5, 16)
    # avanço (atk_charge, 5): recolhe as correntes e dispara de peito, a corneta à frente
    G["lunge"] = (dict({"root": [K(3, Z0, (0, 0.04, -0.2)), K(5, Z0, (0, -0.04, 0.6)), K(8, Z0, (0, -0.04, 0.56)), K(13, Z0, (0, 0, 0.2)), K(18, Z0, (0, 0, 0.03))],
                        "body": [K(3, (-10, 0, 0)), K(5, (20, 0, 0)), K(8, (18, 0, 0)), K(14, Z0)], "chest": [K(3, (-6, 0, 0)), K(5, (8, 0, 0)), K(8, (7, 0, 0)), K(14, Z0)],
                        "head": [K(3, (6, 0, 0)), K(5, (-18, 0, 0)), K(8, (-16, 0, 0)), K(14, Z0)], "core": core([(3, 1.3), (5, 1.6), (9, 1.2), (14, 1.0)])},
                       **arms([(3, 20, 20, 10, 10), (5, -50, -50, 14, 0), (8, -46, -46, 14, 0), (14, 0, 0, 0, 0)]), **legs([(3, -10, -8), (5, 34, 26), (8, 30, 24), (14, 0, 0)]),
                       **chains([(3, 14, 10), (5, -34, -8), (8, -30, -6), (14, 0, 0)])), 5, 20)
    # as correntes descem (cast_ground, 10): sobem abertas, e as seis batem no chão à frente dele
    G["ground"] = (dict({"root": [K(5, Z0, (0, 0.1, 0)), K(8, Z0, (0, 0.16, 0)), K(10, Z0, (0, 0.02, 0)), K(14, Z0, (0, 0.04, 0)), K(22, Z0)],
                         "body": [K(5, (-5, 0, 0)), K(8, (-8, 0, 0)), K(10, (10, 0, 0)), K(14, (8, 0, 0)), K(22, Z0)], "chest": [K(5, (-6, 0, 0)), K(8, (-10, 0, 0)), K(10, (10, 0, 0)), K(14, (8, 0, 0)), K(22, Z0)],
                         "head": [K(8, (-10, 0, 0)), K(10, (6, 0, 0)), K(18, Z0)], "core": core([(5, 1.2), (8, 1.4), (10, 0.9), (18, 1.0)])},
                        **arms([(5, 40, 40, 24, 20), (8, 110, 110, 30, 10), (10, 20, 20, 8, 30), (14, 16, 16, 8, 30), (22, 0, 0, 0, 0)]), **legs([(8, -8, -6), (10, 10, 8), (18, 0, 0)]),
                        **chains([(5, -14, 14), (8, -22, 20), (10, 116, 6), (12, 108, 6), (14, 114, 6), (19, 30, 4), (23, 0, 0)])), 10, 24)
    # a corneta do peito sopra (shout, 7): o peito abre para o alto, os braços caem para trás, a boca acende e pulsa, as correntes eriçam
    G["shout"] = (dict({"root": [K(7, Z0, (0, 0.08, 0)), K(15, Z0, (0, 0.06, 0)), K(21, Z0)], "body": [K(4, (4, 0, 0)), K(7, (-8, 0, 0)), K(15, (-7, 0, 0)), K(21, Z0)],
                        "chest": [K(4, (6, 0, 0), Z0, (0.97, 1, 0.97)), K(7, (-12, 0, 0), Z0, (1.08, 1, 1.08)), K(9, (-11, 0, 0), Z0, (1.03, 1, 1.03)), K(11, (-12, 0, 0), Z0, (1.08, 1, 1.08)),
                                  K(13, (-11, 0, 0), Z0, (1.03, 1, 1.03)), K(15, (-12, 0, 0), Z0, (1.07, 1, 1.07)), K(21, Z0)],
                        "head": [K(4, (8, 0, 0)), K(7, (-14, 0, 0)), K(15, (-12, 0, 0)), K(21, Z0)], "core": core([(4, 0.7), (7, 2.2), (9, 1.6), (11, 2.2), (13, 1.6), (15, 2.1), (21, 1.0)])},
                       **arms([(4, 10, 10, 4, 20), (7, -30, -30, 30, 0), (15, -28, -28, 28, 0), (21, 0, 0, 0, 0)]), **legs([(7, 10, 8), (15, 9, 7), (21, 0, 0)]),
                       **chains([(4, 6, -4), (7, -12, 20), (8, -8, 14), (9, -12, 20), (10, -8, 14), (11, -12, 20), (12, -8, 14), (13, -12, 20), (15, -10, 18), (21, 0, 0)])), 7, 22)
    # Correntes (cast_target, 8): a mão de garras aponta e as duas correntes de cima apontam junto por cima dos ombros
    mark = (dict({"body": [K(5, (-4, 0, 0)), K(8, (6, 0, 0)), K(14, (5, 0, 0)), K(20, Z0)], "chest": [K(5, (-4, 10, 0)), K(8, (4, -12, 0)), K(14, (4, -10, 0)), K(20, Z0)],
                  "head": [K(8, (4, 6, 0)), K(14, (4, 6, 0)), K(20, Z0)], "core": core([(5, 1.2), (8, 1.5), (14, 1.2), (20, 1.0)])},
                 **arms([(5, 30, 0, 20, 30), (8, 84, -10, 4, 0), (14, 80, -10, 4, 0), (20, 0, 0, 0, 0)]), **legs([(8, 6, 4), (20, 0, 0)]),
                 **dict(chains([(5, -10, 12), (8, 4, 8), (14, 2, 8), (20, 0, 0)], "md"), **chains([(5, -16, 10), (8, 74, -4), (11, 68, -4), (14, 72, -4), (20, 0, 0)], "u"))), 8, 22)
    # talho (atk_sweep, 8): o tronco arma para um lado e o mangual varre de fora a fora; as correntes seguem atrasadas
    G["spin"] = (dict({"body": [K(4, (0, -30, 0)), K(8, (6, 40, 0), (0, 0, 0.08)), K(12, (5, 52, 0), (0, 0, 0.06)), K(21, Z0)], "chest": [K(4, (0, -26, 0)), K(8, (4, 30, 0)), K(12, (4, 34, 0)), K(21, Z0)],
                       "head": [K(4, (0, 24, 0)), K(8, (0, -20, 0)), K(12, (0, -24, 0)), K(20, Z0)], "core": core([(4, 1.2), (8, 0.9), (14, 1.0)]),
                       "arm_l": [K(4, (-40, 0, -70)), K(8, (-70, 0, -30)), K(12, (-60, 0, 10)), K(21, Z0)], "fore_l": [K(4, (-10, 0, 0)), K(8, (-6, 0, 0)), K(21, Z0)],
                       "arm_r": [K(4, (10, 0, 10)), K(8, (20, 0, 30)), K(12, (18, 0, 26)), K(21, Z0)]},
                      **legs([(4, 4, -4), (8, 10, 14), (12, 8, 12), (20, 0, 0)]), **chains([(4, 0, 12), (8, -8, 16), (12, 8, 6), (17, -3, 2), (21, 0, 0)])), 8, 22)
    # guarda (6): os braços cruzam na frente da corneta e as correntes fecham à frente como grades
    G["brace"] = (dict({"body": [K(6, (4, 0, 0)), K(12, (4, 0, 0))], "chest": [K(6, (6, 0, 0)), K(12, (6, 0, 0))], "head": [K(6, (8, 0, 0)), K(12, (8, 0, 0))], "core": core([(6, 0.6), (12, 0.6)])},
                       **arms([(6, 50, 50, -30, 70), (12, 48, 48, -30, 70)]), **legs([(6, -8, -6), (12, -8, -6)]), **chains([(6, 46, -10), (12, 44, -10)])), 6, 18)
    _families(arm, G, {"cast_target": mark})
    _sclip(arm, "dash", 12, dict({"root": [K(3, Z0, (0, -0.03, 0.3)), K(9, Z0, (0, -0.03, 0.3))], "body": [K(3, (18, 0, 0)), K(9, (18, 0, 0))], "head": [K(3, (-14, 0, 0)), K(9, (-14, 0, 0))]},
                                 **arms([(3, -46, -46, 12), (9, -46, -46, 12)]), **legs([(3, 30, 24), (9, 30, 24)]), **chains([(3, -30, -6), (9, -30, -6)])))
    _sclip(arm, "jump", 14, dict({"root": [K(3, Z0, (0, -0.06, 0)), K(7, Z0, (0, 0.5, 0)), K(11, Z0, (0, 0.04, 0))], "body": [K(3, (6, 0, 0)), K(7, (-6, 0, 0)), K(11, (4, 0, 0))]},
                                 **arms([(3, -10, -10, 6), (7, 30, 30, 30), (11, 0, 0, 6)]), **legs([(3, -10, -8), (7, 16, 12), (11, -4, -4)]), **chains([(3, 10, -4), (7, -20, 14), (11, 6, 0)])))
    _sclip(arm, "hit", 10, dict({"body": [K(2, (-8, 0, 4), (0, 0, -0.08)), K(5, (3, 0, -2)), K(9, Z0)], "chest": [K(2, (-8, 6, 0)), K(5, (4, -3, 0)), K(9, Z0)], "head": [K(2, (-12, 0, 6)), K(6, Z0)],
                                 "core": core([(2, 0.6), (6, 1.0)])}, **arms([(2, 20, 20, 16), (6, 0, 0, 0)]), **legs([(2, -12, -10), (6, 0, 0)]), **chains([(2, -18, 12), (5, 8, -2), (9, 0, 0)])))
    # die: as correntes caem uma a uma para trás; ele desce até o chão, as pernas cedem, o tronco pende e a corneta do peito apaga (silêncio)
    die = dict({"root": [K(6, Z0, (0, 0.06, 0)), K(14, Z0, (0, -0.16, 0)), K(22, Z0, (0, -0.19, 0)), K(30, Z0, (0, -0.19, 0))],
                "body": [K(6, (-6, 0, 0)), K(14, (4, 0, 3), (0, -0.2, 0)), K(22, (8, 0, 5), (0, -0.4, 0)), K(26, (7, 0, 5), (0, -0.38, 0)), K(30, (8, 0, 5), (0, -0.4, 0))],
                "chest": [K(6, (-10, 0, 0)), K(14, (10, 0, -4)), K(22, (26, 0, -8)), K(26, (24, 0, -8)), K(30, (26, 0, -8))],
                "head": [K(6, (-14, 0, 0)), K(14, (10, 0, 0)), K(22, (30, 0, 8)), K(27, (34, 0, 10))], "core": core([(4, 1.8), (8, 1.0), (11, 1.4), (16, 0.6), (22, 0.2), (28, 0.05)]),
                "leg_r": [K(8, (-8, 0, 2)), K(14, (-30, 0, 6), Z0, (1, 0.9, 1)), K(22, (-74, 0, 10), (0, 0.04, 0), (1, 0.8, 1)), K(30, (-74, 0, 10), (0, 0.04, 0), (1, 0.8, 1))],
                "leg_l": [K(8, (-6, 0, -2)), K(14, (-24, 0, -6), Z0, (1, 0.9, 1)), K(22, (-66, 0, -12), (0, 0.04, 0), (1, 0.8, 1)), K(30, (-66, 0, -12), (0, 0.04, 0), (1, 0.8, 1))],
                "shroud": [K(14, (-10, 0, 0), Z0, (1.1, 0.7, 1.1)), K(22, (-20, 0, 0), Z0, (1.3, 0.4, 1.3)), K(30, (-20, 0, 0), Z0, (1.3, 0.4, 1.3))]},
               **arms([(6, 20, 20, 20, 0), (14, -4, -4, 8, 0), (22, 14, 10, 6, 20), (30, 14, 10, 6, 20)]))
    for n, sd, k, i in CH:
        f0 = 4 + 3 * ((i % 3) * 2 + (0 if sd > 0 else 1))
        fall = {"u": -126, "m": -104, "d": -62}[n[-1]]
        die[n] = [K(max(2, f0 - 2), (8, 0, -sd * 6)), K(f0, (-10, 0, -sd * 4)), K(f0 + 6, (fall, 0, sd * 8)), K(f0 + 8, (fall + 9, 0, sd * 8)), K(f0 + 10, (fall, 0, sd * 8))]
    _sclip(arm, "die", 34, die)


BUILDERS = {
    "mob_hargo": hargo,
    "mob_houndmistress": houndmistress,
    "mob_lanista": lanista,
    "mob_founder": founder,
    "mob_eternal_champion": eternal_champion,
    "mob_herald": herald,
    "mob_red_throne": red_throne,
    "mob_alliance_brazier": alliance_brazier,
    "mob_hungry_banner": hungry_banner,
    "mob_mount_bronze_steed": bronze_steed,
    "mob_tribute_scales": tribute_scales,
    "mob_herald_risen": herald_risen,
}
HUMANOIDS = {"mob_hargo", "mob_lanista", "mob_eternal_champion", "mob_herald"}      # saem por chibi_kit.export_glb (malha skinned)
