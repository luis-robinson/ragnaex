"""Ato IV, o Enxame Vivo (50-55; GDD design/gdd/ato4-enxame-50-55.md §0 D14, §3, §3.1, §3.2, §4.4): os monstros do enxame.

Silhueta da facção: baixa e larga, muitas patas, bolsas âmbar nas costas (`glow_*_amber`, brilho baixo), placas de quitina
cor de osso esverdeado com musgo nas juntas; inseto + fungo + coral/planta carnívora. Nada de roxo nem vermelho no corpo
(são cores de aviso), nada de bípede de 4 braços com foices nem de crista de carapaça em leque (lista proibida do §0).
Ninhadas II/III = a MESMA base + peças mutadas (um construtor por família, parâmetro `brood`).

  mob_gnawer[_b2|_b3]       Roedor: besouro-roedor de 6 patas curtas, mandíbula larga na horizontal, bolsa no dorso.
                            II Couraçado = placa grande com quilha e cravos; III Ácido = bolsas de ácido oliva e espinhos.
  mob_leaper[_b2|_b3]       Saltador: grilo-espinho sem braços, pernas traseiras enormes (joelho acima do corpo), cabeça de
                            fungo em cúpula. II Enraizante = garras e fios de raiz; III Duplo = chapéu de dois andares.
  mob_sporecaster[_b2|_b3]  Esporeiro: cogumelo que anda em 4 raízes; o chapéu abre em 3 gomos e solta a nuvem.
  mob_carapace[_b2|_b3]     Couraça: besouro-tatu em gomos de osso com musgo; enrola em bola na investida (`atk_charge`).
  mob_root_maw[_b2|_b3]     Boca-de-Raiz (parada): flor carnívora de pétalas de quitina, dentes de osso, cabo de raízes.
  mob_synapse / mob_synapse_link / mob_grand_synapse   saco(s) de coral com veias âmbar sobre 3 pernas finas de raiz.
  mob_hive_node             Nó da Colmeia (parado): casulo-coração meio enterrado, costelas de quitina, raízes em estrela.
  mob_taken_ox              Boi Tomado: boi de peças rígidas com casulos no lombo e coral num chifre.
  mob_taken_farmer          Camponês Tomado: humano do kit (roupa de lavrador, chapéu de palha, foice) com fungo-coral nos ombros.

Peças rígidas, uma malha por osso (lp.export_glb); o Camponês é skinned (ck.export_glb, HUMANOIDS). Os ossos ficam todos de
pé (x = X, y = para cima, z = -Y = a frente): rot x positivo = inclina para a frente, y = gira, z positivo = tomba para -X;
loc = (x, cima, frente). Todo clipe grava TODOS os ossos com rot/loc/escala (lumeria_bosses._sclip). Impactos =
EntityView.IMPACT_FRAME (attack 5, atk_leap 12, atk_charge 5, atk_throw 7, atk_sweep 8, cast 10, cast_ground 10, summon 11,
shout 7, maul 7, pounce 9, slam 8, roar 7, brace 6).

    mob_kit.build_all(out, only=set(swarm_mobs.BUILDERS))
    blender -b --factory-startup --python tools/blender/swarm_mobs_preview.py -- --out=<pasta absoluta> [--only=mob_gnawer,...]
        [--poses=idle:1,run:4,attack:5,die:24] [--ground] [--export=<abs assets/models>]
"""
import math

import bmesh
import bpy
from mathutils import Vector

import chibi_kit as ck
import mob_kit as mk
import lumeria_bosses as lb

V = Vector
Z0, ONE = (0, 0, 0), (1, 1, 1)
s, c = math.sin, math.cos
r = lb.r
_vine, _sweep, _sclip, _sc, _retime, _loop, _flat = lb._vine, lb._sweep, lb._sclip, lb._sc, lb._retime, lb._loop, lb._flat

# paleta (D14): osso esverdeado, musgo, âmbar. O âmbar esquenta a cada ninhada, sem chegar no vermelho-laranja dos avisos.
CHITIN = (0.6, 0.64, 0.4)             # no toon do jogo o claro estoura: valores médios para o osso esverdeado não virar branco
CHITIN_L = (0.72, 0.74, 0.5)
CHITIN_D = (0.41, 0.46, 0.27)
MOSS = (0.34, 0.47, 0.23)
MOSS_L = (0.5, 0.62, 0.3)
FLESH = (0.3, 0.29, 0.19)            # ventre/carne entre as placas: oliva-terra escuro
TOOTH = (0.95, 0.92, 0.8)
INK = (0.1, 0.09, 0.06)
ACID = (0.62, 0.7, 0.26)            # ácido: oliva fosco (§4.4), nunca verde neon nem aceso
CAP = (0.88, 0.8, 0.58)             # chapéu de fungo: osso-palha
CAP_D = (0.62, 0.55, 0.36)
CORAL = (0.93, 0.8, 0.62)           # coral das sinapses e dos Tomados: creme-pêssego claro
CORAL_D = (0.74, 0.58, 0.42)
ROOT = (0.47, 0.4, 0.26)            # raiz
ROOT_D = (0.31, 0.26, 0.17)
AMBER = {1: (0.95, 0.72, 0.28), 2: (0.97, 0.62, 0.2), 3: (0.97, 0.53, 0.15)}
AMBER_L = {1: (1.0, 0.86, 0.5), 2: (1.0, 0.78, 0.4), 3: (1.0, 0.7, 0.32)}
GLOW_E = 1.3                        # emissão das bolsas: 1,3 × 0,6 = 0,75 no toon (EntityView.mob_glow), abaixo do bloom


def _mats(cid, brood=1):
    m = lambda n, col, rough=0.85: ck.mat("m_%s_%s" % (cid, n), col, rough)
    return {"chitin": m("chitin", CHITIN, 0.7), "chitin_l": m("chitin_l", CHITIN_L, 0.7), "chitin_d": m("chitin_d", CHITIN_D, 0.75),
            "moss": m("moss", MOSS, 1.0), "moss_l": m("moss_l", MOSS_L, 1.0), "flesh": m("flesh", FLESH, 0.9), "tooth": m("tooth", TOOTH, 0.5),
            "ink": m("ink", INK, 0.6), "acid": m("acid", ACID, 0.9), "cap": m("cap", CAP, 0.8), "cap_d": m("cap_d", CAP_D, 0.9),
            "coral": m("coral", CORAL, 0.6), "coral_d": m("coral_d", CORAL_D, 0.7), "root": m("root", ROOT, 0.95), "root_d": m("root_d", ROOT_D, 0.95),
            "amber": ck.mat("glow_%s_amber" % cid, AMBER[brood], 0.35, GLOW_E), "amber_l": ck.mat("glow_%s_amber_l" % cid, AMBER_L[brood], 0.35, GLOW_E)}


class _Parts:
    """Peças rígidas por osso: no fim cada osso vira UMA malha `<cid>_<osso>` presa ao osso (normais para fora)."""

    def __init__(self, cid):
        self.cid, self.by = cid, {}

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
                bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
                b.to_mesh(o.data)
                b.free()
                sm = not o.get("flat", False)
                for p in o.data.polygons:
                    p.use_smooth = sm
            o = ck._join(objs, "%s_%s" % (self.cid, bone)) if len(objs) > 1 else objs[0]
            o.name = "%s_%s" % (self.cid, bone)
            mk.lp.attach(o, arm, bone)


class _Clips:
    """Clipes de peças rígidas (todo osso com chave em todo clipe) + cópias com o impacto noutro quadro."""

    def __init__(self, arm):
        self.arm, self.d = arm, {}

    def add(self, name, end, keys, impact=None, loop=False):
        self.d[name] = (end, keys, impact)
        _sclip(self.arm, name, end, keys, loop)

    def copy(self, name, src, impact):
        end, keys, imp = self.d[src]
        self.add(name, end + impact - imp, _retime(keys, imp, impact), impact)

    def same(self, name, src, loop=False):
        end, keys, imp = self.d[src]
        self.add(name, end, keys, imp, loop)


def _up(h, parent, ln=0.15):
    return (tuple(h), (h[0], h[1], h[2] + ln), parent)


def _dome(name, center, sc, material, cuts=2, cut=-0.2):
    """Calota: esfera achatada com o fundo cortado reto em `cut` (fração do raio)."""
    o = mk.blob(name, 1.0, (0, 0, 0), material, (1, 1, 1), cuts)
    for v in o.data.vertices:
        v.co = V((v.co.x * sc[0], v.co.y * sc[1], max(v.co.z, cut) * sc[2])) + V(center)
    return o


def _plate(name, center, sc, material, cuts=2, cut=-0.2):
    return _flat(_dome(name, center, sc, material, cuts, cut))


def _leg(name, hip, knee, foot, r0, M, shin="chitin"):
    """Pata de inseto: coxa escura, junta de musgo, canela que afina até a ponta."""
    return [ck.tube(name + "a", hip, knee, r0, r0 * 0.85, M["chitin_d"], 6), mk.blob(name + "k", r0 * 1.4, knee, M["moss"], (1, 1, 1), 1),
            mk.cone(name + "b", knee, foot, r0 * 0.95, M[shin], 6)]


def _gait(legs, n, amp, lift, step=1):
    """Passo de patas abertas para o lado: legs = [(osso, lado ±1, fase)]. Varre para trás no chão e volta erguida."""
    return {b: _loop(n, step, lambda ph, sd=sd, off=off: (r(0, sd * amp * c(ph + off), sd * lift * max(0.0, s(ph + off))), Z0)) for b, sd, off in legs}


def _splay(legs, seq):
    """seq = [(quadro, varre, ergue)] iguais para todas as patas (espelhadas pelo lado)."""
    return {b: [(f, r(0, sd * yw, sd * up), Z0) for f, yw, up in seq] for b, sd, _off in legs}


def _pulse(n, amp, step=4, ph0=0.0, cycles=1):
    return [(f, Z0, Z0, (1 + amp * s((f - 1) / (n - 1) * math.tau * cycles + ph0),) * 3) for f in list(range(1, n, step)) + [n]]


def _jaw(sd, seq):
    """Mandíbula horizontal: seq = [(quadro, graus)], > 0 = abre para fora."""
    return [(f, r(0, sd * a, 0), Z0) for f, a in seq]


def _plant(arm, skip=(), bone="root"):
    """Nada abaixo do chão: em cada quadro em que alguma peça desce de z = 0, a raiz sobe o que falta (chave em loc Y)."""
    ad = arm.animation_data
    pb = arm.pose.bones[bone]
    objs = [o for o in arm.children if o.type == "MESH"]
    for t in ad.nla_tracks:
        t.mute = True
    for t in ad.nla_tracks:
        if t.name in skip:
            continue
        act = t.strips[0].action
        ad.action = act
        if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
            ad.action_slot = act.slots[0]
        fix = {}
        for f in range(1, int(round(act.frame_range[1])) + 1):
            bpy.context.scene.frame_set(f)
            bpy.context.view_layer.update()
            low = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
            fix[f] = (pb.location.y, max(0.0, -low))
        if max(d for _y, d in fix.values()) > 0.004:
            for f, (y, d) in fix.items():
                pb.location.y = y + d
                pb.keyframe_insert("location", index=1, frame=f)
        ad.action = None
    for t in ad.nla_tracks:
        t.mute = False
    for b in arm.pose.bones:
        b.rotation_euler = (0, 0, 0)
        b.location = (0, 0, 0)
        b.scale = (1, 1, 1)
    bpy.context.scene.frame_set(1)


def _eyes(name, pts, rad, M):
    return [ck.ball("%s%d" % (name, i), rad, p, M["ink"]) for i, p in enumerate(pts)]


# ---------------------------------------------------------------------------
# Roedores
# ---------------------------------------------------------------------------
GNAWER_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0.05, 0.3), "root"),
    "head": _up((0, -0.3, 0.34), "body"),
    "jaw_r": _up((0.13, -0.52, 0.27), "head"),
    "jaw_l": _up((-0.13, -0.52, 0.27), "head"),
    "sac": _up((0, 0.18, 0.46), "body"),
}
GNAWER_LEGS = []
for _i, (_y, _dy) in enumerate(((-0.18, -0.1), (0.06, 0.0), (0.3, 0.12))):
    for _sd, _n in ((1, "r"), (-1, "l")):
        GNAWER_BONES["leg_%s%d" % (_n, _i + 1)] = _up((_sd * 0.24, _y, 0.28), "root")
        GNAWER_LEGS.append(("leg_%s%d" % (_n, _i + 1), _sd, 0.0 if (_i + (_sd > 0)) % 2 else math.pi, _y, _dy))
GNAW_GAIT = [(b, sd, off) for b, sd, off, _y, _dy in GNAWER_LEGS]


def gnawer(cid="mob_gnawer", brood=1):
    arm = mk.lp.make_armature("rig_" + cid, GNAWER_BONES)
    M = _mats(cid, brood)
    P = _Parts(cid)
    # corpo: ventre escuro, três placas sobrepostas, musgo nas juntas, toco de cauda
    P.add("body", mk.blob("belly", 1.0, (0, 0.06, 0.3), M["flesh"], (0.27, 0.43, 0.17), 2),
          _plate("pl0", (0, -0.14, 0.33), (0.3, 0.2, 0.19), M["chitin"]), _plate("pl1", (0, 0.1, 0.34), (0.33, 0.21, 0.2), M["chitin_l"]),
          _plate("pl2", (0, 0.34, 0.32), (0.27, 0.21, 0.17), M["chitin"]),
          mk.cone("tail", (0, 0.48, 0.32), (0, 0.68, 0.22), 0.09, M["chitin_d"], 6))
    for b, sd, _off, y, dy in GNAWER_LEGS:
        P.add("body", mk.blob("hip_" + b, 0.075, (sd * 0.25, y, 0.29), M["moss"], (1, 1, 0.8), 1))
        P.add(b, _leg(b, (sd * 0.24, y, 0.28), (sd * 0.43, y + dy, 0.36), (sd * 0.52, y + dy * 2.0, 0.0), 0.05, M))
    # bolsa de esporo
    sac_c = V((0, 0.2, 0.5)) if brood != 2 else V((0, 0.52, 0.4))
    sac_r = 0.17 if brood != 2 else 0.12
    P.add("sac", mk.blob("sac0", sac_r, sac_c, M["amber"], (1, 1.1, 0.95), 2),
          mk.blob("sac1", sac_r * 0.5, sac_c + V((0.13, 0.1, -0.05)), M["amber_l"], (1, 1, 1), 1),
          mk.blob("sac2", sac_r * 0.42, sac_c + V((-0.12, 0.12, -0.05)), M["amber"], (1, 1, 1), 1))
    # cabeça: escudo largo e baixo, olhinhos de tinta, antenas curtas
    P.add("head", _plate("shield", (0, -0.44, 0.31), (0.26, 0.2, 0.15), M["chitin_l"]),
          ck.ball("mouth", 1.0, (0, -0.57, 0.27), M["ink"], (0.13, 0.06, 0.05)),
          _eyes("eye", [(sx * x, y, z) for sx in (1, -1) for x, y, z in ((0.16, -0.59, 0.34), (0.22, -0.5, 0.36))], 0.034, M))
    for sd in (1, -1):
        P.add("head", mk.cone("feel%d" % sd, (sd * 0.08, -0.56, 0.4), (sd * 0.16, -0.72, 0.52), 0.022, M["chitin_d"], 5))
        j = "jaw_r" if sd > 0 else "jaw_l"
        P.add(j, _vine(j, [(sd * 0.13, -0.52, 0.27), (sd * 0.3, -0.64, 0.265), (sd * 0.29, -0.82, 0.255), (sd * 0.1, -0.92, 0.25)], 0.062, 0.014, M["tooth"], 6, 3),
              mk.cone(j + "_t", (sd * 0.25, -0.72, 0.26), (sd * 0.1, -0.76, 0.25), 0.03, M["tooth"], 5),
              mk.blob(j + "_m", 0.07, (sd * 0.14, -0.53, 0.27), M["moss"], (1, 1, 0.8), 1))
    if brood == 2:        # Couraçado: placa grande de quilha por cima do dorso, cravos na borda, testa reforçada
        P.add("body", _plate("armor", (0, 0.16, 0.36), (0.39, 0.42, 0.25), M["chitin_l"], 2, -0.1),
              _flat(ck.blade("keel", (0, -0.24, 0.57), (0, 0.6, 0.5), 0.1, 0.06, M["chitin_d"], (0, 0, 1), 0.4)))
        for sd in (1, -1):
            for k in range(3):
                y = -0.12 + 0.24 * k
                P.add("body", mk.cone("stud%d_%d" % (sd, k), (sd * 0.34, y, 0.42), (sd * 0.5, y + 0.03, 0.5), 0.05, M["chitin_d"], 5))
        for sd in (1, -1):               # âmbar que vaza pelas frestas da placa (a bolsa foi para trás: sem isto não se via âmbar de frente)
            for k, (x, y, z, rr) in enumerate(((0.14, 0.0, 0.57, 0.075), (0.16, 0.3, 0.565, 0.07), (0.2, -0.14, 0.48, 0.065))):
                P.add("sac", mk.blob("seam%d_%d" % (sd, k), rr, (sd * x, y, z), M["amber_l"] if k == 1 else M["amber"], (1, 1.1, 0.9), 1))
        P.add("head", _plate("brow", (0, -0.4, 0.37), (0.28, 0.16, 0.12), M["chitin"]),
              mk.cone("nose", (0, -0.56, 0.4), (0, -0.74, 0.47), 0.05, M["chitin_d"], 5))
    if brood == 3:        # Ácido: bolsas de ácido oliva nas bochechas e nos flancos, baba, espinhos no dorso
        for sd in (1, -1):
            P.add("head", mk.blob("cheek%d" % sd, 0.1, (sd * 0.21, -0.46, 0.25), M["acid"], (1, 1, 0.9), 2))
            for k, y in enumerate((-0.04, 0.2)):
                P.add("body", mk.blob("flank%d_%d" % (sd, k), 0.1 - 0.015 * k, (sd * 0.29, y, 0.25), M["acid"], (1, 1.15, 0.9), 2))
        P.add("head", ck.tube("drool", (0.03, -0.6, 0.25), (0.04, -0.62, 0.17), 0.024, 0.012, M["acid"], 5),
              mk.blob("drop", 0.03, (0.04, -0.62, 0.155), M["acid"], (1, 1, 1.3), 1))
        for k, (y, h) in enumerate(((-0.2, 0.14), (0.0, 0.18), (0.38, 0.2), (0.5, 0.13))):
            P.add("body", mk.cone("spine%d" % k, (0, y, 0.46 if k < 2 else 0.42), (0, y + 0.07, 0.5 + h), 0.045, M["chitin_d"], 5))
    P.finish(arm)
    _gnawer_clips(arm)
    _plant(arm)
    return arm


def _gnawer_clips(arm):
    C = _Clips(arm)
    G = GNAW_GAIT
    jaws = lambda seq: {"jaw_r": _jaw(1, seq), "jaw_l": _jaw(-1, seq)}
    C.add("idle", 48, dict({
        "body": _loop(48, 4, lambda ph: (r(1.5 * s(ph)), (0, 0.012 * s(ph), 0))),
        "head": _loop(48, 4, lambda ph: (r(3 * s(ph + 1.0), 7 * s(2 * ph)), Z0)),
        "sac": _pulse(48, 0.07, 4, 0.5)}, **jaws([(1, 0), (10, 9), (16, -3), (24, 0), (34, 11), (40, -3), (48, 0)])), loop=True)
    C.add("run", 12, dict(_gait(G, 12, 24, 20), **{
        "body": _loop(12, 1, lambda ph: (r(3 + 2 * s(2 * ph), 0, 2.5 * s(ph)), (0, 0.018 * abs(s(ph)), 0))),
        "head": _loop(12, 1, lambda ph: (r(-4 + 3 * s(2 * ph)), Z0)),
        "jaw_r": _jaw(1, [(1, 10), (6, 2), (12, 10)]), "jaw_l": _jaw(-1, [(1, 10), (6, 2), (12, 10)]),
        "sac": _pulse(12, 0.05, 1, 0.0, 2)}), loop=True)

    def bite(back, fwd, hop=0.0, rear=0.0, i=5):
        k = dict({
            "body": [(i - 2, r(-6 - rear), (0, 0.02, -back)), (i, r(8), (0, -0.02, fwd)), (i + 3, r(5), (0, -0.01, fwd * 0.6)), (i + 8, Z0, Z0)],
            "head": [(i - 2, r(-14 - rear * 0.5), Z0), (i, r(10), Z0), (i + 4, r(4), Z0), (i + 8, Z0, Z0)],
            "sac": _sc([(i - 2, 1.12), (i, 0.9), (i + 4, 1.05), (i + 9, 1.0)])},
            **jaws([(i - 2, 40), (i, -10), (i + 3, -6), (i + 6, 8), (i + 9, 0)]))
        if hop:
            k["root"] = [(max(2, i - 3), Z0, Z0), (i - 1, r(-8), (0, hop, 0.08)), (i + 1, r(3), (0, 0.07, 0.14)), (i + 5, Z0, (0, 0, 0.04)), (i + 9, Z0, Z0)]
            k.update(_splay(G, [(max(2, i - 3), 0, 0), (i - 1, 14, 20), (i + 1, -6, 4), (i + 5, 0, 0)]))
        return k

    C.add("attack", 14, bite(0.07, 0.17), 5)
    C.copy("maul", "attack", 7)
    C.add("pounce", 20, bite(0.08, 0.2, hop=0.24, i=9), 9)
    C.add("slam", 18, bite(0.05, 0.14, rear=16, i=8), 8)
    C.add("roar", 18, dict({
        "body": [(4, r(-14), (0, 0.03, -0.05)), (7, r(-17), (0, 0.04, -0.05)), (12, r(-12), (0, 0.02, -0.03)), (17, Z0, Z0)],
        "head": [(4, r(-20), Z0), (7, r(-24, 8), Z0), (9, r(-22, -8), Z0), (11, r(-22, 6), Z0), (14, r(-8), Z0)],
        "sac": _sc([(4, 1.1), (7, 1.25), (12, 1.1), (17, 1.0)])}, **jaws([(4, 30), (7, 48), (9, 40), (11, 48), (14, 14), (17, 0)])), 7)
    C.add("brace", 14, dict({
        "body": [(3, r(4), (0, -0.04, -0.03)), (6, r(6), (0, -0.08, -0.04)), (10, r(4), (0, -0.06, -0.02))],
        "head": [(6, r(3), Z0), (10, r(2), Z0)], "sac": _sc([(6, 0.85), (10, 0.9), (14, 1.0)])},
        **dict(jaws([(6, -10), (10, -8)]), **_splay(G, [(6, 0, -6), (10, 0, -5)]))), 6)
    C.add("hit", 10, dict({
        "body": [(2, r(-10, 0, 7), (0, 0.02, -0.09)), (5, r(4, 0, -3), (0, 0, -0.02)), (9, Z0, Z0)],
        "head": [(2, r(-18, 0, 8), Z0), (6, r(5), Z0)], "sac": _sc([(2, 0.8), (5, 1.1), (9, 1.0)])}, **jaws([(2, 24), (7, 0)])))
    die = dict({
        "body": [(4, r(-12), (0, 0.06, -0.05)), (9, r(6, 0, 10), (0, -0.09, 0)), (13, r(4, 0, 16), (0, -0.12, 0)), (16, r(4, 0, 13), (0, -0.11, 0)), (19, r(4, 0, 16), (0, -0.12, 0))],
        "head": [(4, r(-20), Z0), (9, r(12), Z0), (13, r(14, 0, 8), Z0)],
        "sac": _sc([(4, 1.25), (8, 1.32), (11, 0.3), (14, 0.12)])}, **jaws([(4, 42), (9, 10), (14, 28)]))
    for i, (b, sd, _off) in enumerate(G):
        die[b] = [(4, r(0, 0, sd * 24), Z0), (9, r(0, sd * 8, sd * 4), Z0), (14, r(0, sd * (-8 + 6 * (i // 2)), sd * 44), Z0), (18, r(0, sd * (-8 + 6 * (i // 2)), sd * 36), Z0),
                  (21, r(0, sd * (-8 + 6 * (i // 2)), sd * 40), Z0)]
    C.add("die", 24, die)


# ---------------------------------------------------------------------------
# Saltadores
# ---------------------------------------------------------------------------
LEAPER_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0.05, 0.5), "root"),
    "head": _up((0, -0.22, 0.6), "body"),
    "sac": _up((0, 0.3, 0.6), "body"),
    "leg_fr": _up((0.14, -0.12, 0.44), "root"),
    "leg_fl": _up((-0.14, -0.12, 0.44), "root"),
    "hind_r": _up((0.2, 0.18, 0.5), "root"),
    "hind_l": _up((-0.2, 0.18, 0.5), "root"),
    "shin_r": _up((0.37, 0.5, 0.98), "hind_r"),
    "shin_l": _up((-0.37, 0.5, 0.98), "hind_l"),
}


def leaper(cid="mob_leaper", brood=1):
    arm = mk.lp.make_armature("rig_" + cid, LEAPER_BONES)
    M = _mats(cid, brood)
    P = _Parts(cid)
    # tórax e abdômen afinando para trás, fileira de espinhos no dorso
    P.add("body", mk.blob("thorax", 1.0, (0, -0.02, 0.5), M["flesh"], (0.19, 0.3, 0.18), 2),
          _plate("pl0", (0, -0.1, 0.54), (0.21, 0.2, 0.17), M["chitin_l"]), _plate("pl1", (0, 0.12, 0.55), (0.2, 0.18, 0.16), M["chitin"]),
          mk.cone("abdomen", (0, 0.16, 0.5), (0, 0.74, 0.36), 0.17, M["chitin"], 8),
          mk.blob("hipm_r", 0.085, (0.2, 0.18, 0.5), M["moss"], (1, 1, 1), 1), mk.blob("hipm_l", 0.085, (-0.2, 0.18, 0.5), M["moss"], (1, 1, 1), 1),
          ck.tube("neck", (0, -0.2, 0.56), (0, -0.32, 0.62), 0.08, 0.07, M["flesh"], 6))
    for k, (y, h) in enumerate(((-0.06, 0.12), (0.12, 0.18), (0.42, 0.2), (0.56, 0.14))):
        z0 = 0.66 if k < 2 else 0.5 - (y - 0.4) * 0.25
        if k == 1 and brood == 1:
            continue                      # o lugar da bolsa
        P.add("body", mk.cone("spine%d" % k, (0, y, z0), (0, y + 0.1, z0 + h), 0.04, M["chitin_d"], 5))
    P.add("sac", mk.blob("sac0", 0.13, (0, 0.28, 0.63), M["amber"], (1, 1.15, 0.9), 2), mk.blob("sac1", 0.07, (0.07, 0.42, 0.56), M["amber_l"], (1, 1, 1), 1))
    # cabeça: cúpula de fungo, lamelas escuras, olhinhos sob a aba, dois palpos
    hc = V((0, -0.36, 0.66))
    P.add("head", _dome("cap", hc, (0.31, 0.31, 0.25), M["cap"], 2, -0.12), mk.blob("gills", 1.0, hc + V((0, 0, -0.04)), M["cap_d"], (0.26, 0.26, 0.05), 2),
          mk.blob("face", 1.0, hc + V((0, -0.05, -0.1)), M["flesh"], (0.13, 0.13, 0.1), 2),
          _eyes("eye", [hc + V((x, -0.16 + abs(x) * 0.25, -0.1)) for x in (-0.09, -0.03, 0.03, 0.09)], 0.026, M))
    for k, (a, rr) in enumerate(((0.4, 0.14), (1.9, 0.17), (3.3, 0.1), (4.6, 0.18), (5.6, 0.07))):
        P.add("head", mk.blob("spot%d" % k, 1.0, hc + V((c(a) * rr, s(a) * rr, 0.25 * math.sqrt(max(0.05, 1 - (rr / 0.31) ** 2)) - 0.005)), M["moss_l"],
                              (0.055 - 0.004 * k, 0.055 - 0.004 * k, 0.02), 1))
    for sd in (1, -1):
        P.add("head", mk.cone("palp%d" % sd, hc + V((sd * 0.06, -0.12, -0.14)), hc + V((sd * 0.13, -0.3, -0.2)), 0.03, M["tooth"], 5))
        # patas da frente (finas) e pernas traseiras: coxa sobe até o joelho acima do corpo, canela desce reta com espinhos
        fb = "leg_fr" if sd > 0 else "leg_fl"
        P.add(fb, _leg(fb, (sd * 0.14, -0.12, 0.44), (sd * 0.3, -0.24, 0.36), (sd * 0.32, -0.36, 0.0), 0.04, M))
        hb, sb = ("hind_r", "shin_r") if sd > 0 else ("hind_l", "shin_l")
        knee, foot = V((sd * 0.37, 0.5, 0.98)), V((sd * 0.41, 0.3, 0.03))
        P.add(hb, ck.tube(hb, (sd * 0.2, 0.18, 0.5), knee, 0.105, 0.06, M["chitin"], 7),
              _flat(ck.blade(hb + "_fin", (sd * 0.24, 0.3, 0.58), knee + V((0, 0.05, 0.02)), 0.16, 0.05, M["chitin_l"], (0, 0.8, -0.6), 0.45)))
        P.add(sb, mk.blob(sb + "_k", 0.085, knee, M["moss"], (1, 1, 1), 1), ck.tube(sb, knee, foot, 0.052, 0.036, M["chitin_d"], 6),
              mk.cone(sb + "_toe", foot, foot + V((0, -0.24, -0.03)), 0.045, M["chitin_d"], 5), mk.cone(sb + "_heel", foot, foot + V((0, 0.12, -0.03)), 0.04, M["chitin_d"], 5))
        for k in range(3 if brood < 3 else 5):
            t = 0.2 + 0.6 * k / (2 if brood < 3 else 4)
            p = knee.lerp(foot, t)
            P.add(sb, mk.cone("%s_sp%d" % (sb, k), p, p + V((sd * 0.02, 0.13, 0.06)), 0.026, M["tooth"], 4))
        if brood == 2:    # Enraizante: garras de raiz abertas no pé e fios de raiz que arrastam
            for k, (dx, dy) in enumerate(((0.16, -0.14), (-0.1, -0.2), (0.14, 0.12))):
                P.add(sb, _vine("%s_claw%d" % (sb, k), [foot, foot + V((sd * dx * 0.6, dy * 0.6, 0.05)), foot + V((sd * dx, dy, -0.03))], 0.036, 0.012, M["root"], 5, 2))
            P.add("body", _vine("trail%d" % sd, [(sd * 0.06, 0.6, 0.4), (sd * 0.12, 0.78, 0.26), (sd * 0.1, 0.92, 0.08)], 0.028, 0.01, M["root"], 5, 2))
    if brood == 2:
        P.add("head", _vine("sprout", [hc + V((0, 0, 0.23)), hc + V((0.03, 0.02, 0.36)), hc + V((0.1, 0.06, 0.44))], 0.03, 0.012, M["root"], 5, 2),
              mk.blob("mosscap", 1.0, hc + V((-0.08, 0.1, 0.19)), M["moss"], (0.13, 0.11, 0.045), 1))
        P.add("body", _vine("beard", [(0, -0.12, 0.36), (0.02, -0.1, 0.22), (-0.02, -0.04, 0.1)], 0.026, 0.008, M["root"], 5, 2))
    if brood == 3:        # Duplo: chapéu de dois andares e bolsa gêmea
        P.add("head", ck.tube("stalk2", hc + V((0, 0.02, 0.2)), hc + V((0, 0.03, 0.36)), 0.07, 0.06, M["cap_d"], 6),
              _dome("cap2", hc + V((0, 0.03, 0.38)), (0.19, 0.19, 0.16), M["cap"], 2, -0.12),
              mk.blob("gills2", 1.0, hc + V((0, 0.03, 0.355)), M["cap_d"], (0.16, 0.16, 0.035), 1),
              mk.blob("spot9", 1.0, hc + V((0.05, 0.0, 0.53)), M["moss_l"], (0.045, 0.045, 0.02), 1))
        P.add("sac", mk.blob("sac2", 0.11, (-0.09, 0.2, 0.67), M["amber_l"], (1, 1.1, 0.9), 2))
    P.finish(arm)
    _leaper_clips(arm)
    _plant(arm)
    return arm


def _leaper_clips(arm):
    C = _Clips(arm)
    hind = lambda seq: {"hind_r": [(f, r(a), Z0) for f, a, _b in seq], "hind_l": [(f, r(a), Z0) for f, a, _b in seq],
                        "shin_r": [(f, r(b), Z0) for f, _a, b in seq], "shin_l": [(f, r(b), Z0) for f, _a, b in seq]}
    front = lambda seq: {"leg_fr": [(f, r(a), (0, up, 0)) for f, a, up in seq], "leg_fl": [(f, r(a), (0, up, 0)) for f, a, up in seq]}
    C.add("idle", 48, {
        "body": _loop(48, 4, lambda ph: (r(-4 + 2 * s(ph)), (0, 0.012 * s(ph), 0))),
        "head": _loop(48, 4, lambda ph: (r(4 * s(ph + 0.8), 9 * s(2 * ph + 0.5), 3 * s(ph)), Z0)),
        "sac": _pulse(48, 0.08, 4, 0.5)}, loop=True)
    # corrida aos pulinhos: as duas traseiras empurram juntas, a raiz sobe e as da frente recolhem
    C.add("run", 12, dict({
        "root": _loop(12, 1, lambda ph: (r(-5 * s(ph)), (0, 0.2 * max(0.0, s(ph)), 0))),
        "body": _loop(12, 1, lambda ph: (r(-6 + 7 * c(ph)), Z0)),
        "head": _loop(12, 1, lambda ph: (r(-6 * c(ph)), Z0)),
        "leg_fr": _loop(12, 1, lambda ph: (r(-26 * s(ph)), (0, 0.05 * max(0.0, s(ph)), 0))),
        "leg_fl": _loop(12, 1, lambda ph: (r(-26 * s(ph + 0.5)), (0, 0.05 * max(0.0, s(ph + 0.5)), 0))),
        "sac": _pulse(12, 0.06, 1, 0.0, 2)},
        **{b: _loop(12, 1, lambda ph, k=k: (r(k * max(0.0, s(ph)) + (-10 if k < 0 else 6) * max(0.0, -s(ph))), Z0)) for b, k in (("hind_r", -30), ("hind_l", -30), ("shin_r", 40), ("shin_l", 40))}), loop=True)
    # attack (5): cabeçada de chapéu com os palpos
    C.add("attack", 14, dict({
        "body": [(3, r(-12), (0, 0.02, -0.07)), (5, r(16), (0, -0.03, 0.16)), (8, r(10), (0, -0.02, 0.1)), (13, Z0, Z0)],
        "head": [(3, r(-18), Z0), (5, r(22), Z0), (8, r(12), Z0), (13, Z0, Z0)],
        "sac": _sc([(3, 1.12), (5, 0.9), (9, 1.05), (14, 1.0)])}, **hind([(3, 8, -6), (5, -10, 8), (9, -4, 3), (13, 0, 0)])), 5)
    C.copy("maul", "attack", 7)
    # atk_leap (12): agacha fundo (joelhos sobem), dispara, voa com as pernas esticadas para trás e pousa amassando
    C.add("atk_leap", 26, dict({
        "root": [(11, Z0, Z0), (12, r(-10), (0, 0.06, 0.04)), (15, r(-4), (0, 0.62, 0.2)), (18, r(14), (0, 0.3, 0.26)), (20, r(6), (0, 0.0, 0.2)), (23, Z0, (0, 0, 0.06)), (26, Z0, Z0)],
        "body": [(4, r(6), (0, -0.07, 0)), (10, r(12), (0, -0.15, -0.03)), (12, r(-16), (0, 0.0, 0.04)), (15, r(-10), Z0), (18, r(12), Z0), (20, r(8), (0, -0.12, 0)), (23, r(2), (0, -0.04, 0))],
        "head": [(10, r(-14), Z0), (12, r(12), Z0), (18, r(-8), Z0), (20, r(14), Z0), (24, Z0, Z0)],
        "sac": _sc([(10, 0.8), (12, 1.25), (18, 1.1), (20, 0.85), (24, 1.0)])},
        **dict(hind([(4, 10, -6), (10, 22, -14), (12, -40, 42), (15, -58, 62), (18, -20, 30), (20, 20, -12), (23, 6, -4), (26, 0, 0)]),
               **front([(10, 0, 0.0), (12, -30, 0.02), (15, -50, 0.04), (18, -20, 0.02), (20, 10, 0.0), (23, 0, 0)]))), 12)
    C.copy("atk_charge", "atk_leap", 5)
    C.copy("pounce", "atk_leap", 9)
    C.copy("slam", "atk_leap", 8)
    C.add("roar", 18, {
        "body": [(4, r(-18), (0, 0.03, -0.04)), (7, r(-22), (0, 0.04, -0.04)), (12, r(-14), (0, 0.02, -0.02)), (17, Z0, Z0)],
        "head": [(4, r(-16), Z0), (7, r(-22, 10), Z0), (9, r(-20, -10), Z0), (11, r(-20, 8), Z0), (14, r(-6), Z0)],
        "sac": _sc([(4, 1.1), (7, 1.3), (12, 1.1), (17, 1.0)])}, 7)
    C.add("brace", 14, dict({
        "body": [(6, r(10), (0, -0.12, -0.02)), (10, r(8), (0, -0.1, -0.02))], "head": [(6, r(14), Z0), (10, r(10), Z0)],
        "sac": _sc([(6, 0.85), (10, 0.9), (14, 1.0)])}, **hind([(6, 16, -10), (10, 13, -8), (14, 0, 0)])), 6)
    C.add("hit", 10, dict({
        "body": [(2, r(-14, 0, 8), (0, 0.02, -0.08)), (5, r(5, 0, -3), (0, 0, -0.02)), (9, Z0, Z0)],
        "head": [(2, r(-20, 0, 10), Z0), (6, r(6), Z0)], "sac": _sc([(2, 0.8), (5, 1.1), (9, 1.0)])}, **hind([(2, 10, -8), (6, -3, 2), (9, 0, 0)])))
    # die: salta de susto, cai de lado e as pernas dobram
    C.add("die", 24, dict({
        "root": [(4, r(-8), (0, 0.16, -0.04)), (9, r(0, 0, 40), (0, 0.06, -0.02)), (13, r(0, 0, 84), (0.1, 0.17, 0)), (16, r(0, 0, 78), (0.1, 0.18, 0)), (19, r(0, 0, 84), (0.1, 0.17, 0))],
        "body": [(4, r(-10), Z0), (13, r(6), Z0)], "head": [(4, r(-18), Z0), (9, r(10), Z0), (13, r(14, 0, -10), Z0)],
        "sac": _sc([(4, 1.25), (8, 1.3), (11, 0.3), (14, 0.12)])},
        **dict(hind([(4, -30, 30), (9, 10, -10), (13, 34, -50), (18, 28, -42), (21, 32, -48)]), **front([(4, -30, 0), (13, 30, 0), (18, 24, 0)]))))


# ---------------------------------------------------------------------------
# Esporeiros
# ---------------------------------------------------------------------------
SPORE_TOP = 1.3                     # ápice do chapéu (as dobradiças dos gomos)
SPORE_LOBES = (("cap_a", -math.pi / 2), ("cap_b", math.pi / 6), ("cap_c", math.pi * 5 / 6))      # gomo da frente e os dois de trás
SPORE_LEGS = (("leg_fr", 1, -1, 0.0), ("leg_fl", -1, -1, math.pi), ("leg_br", 1, 1, math.pi), ("leg_bl", -1, 1, 0.0))
SPORE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.3), "root"),
    "head": _up((0, 0, 1.0), "body"),
    "sac": _up((0, 0, 0.95), "body"),
}
for _b, _a in SPORE_LOBES:
    SPORE_BONES[_b] = _up((0, 0, SPORE_TOP), "head")
for _b, _sx, _sy, _ph in SPORE_LEGS:
    SPORE_BONES[_b] = _up((_sx * 0.13, _sy * 0.13, 0.36), "root")


def _cap_lobe(name, a0, a1, rad, hgt, top, M, cols=4, rows=4, curl=0.3, thick=0.05):
    """Gomo de chapéu: setor de calota do ápice (`top`) até a aba, que enrola para baixo; casca com espessura e lamela escura."""
    bm_ = bmesh.new()
    grid = []
    for layer in (0, 1):
        k = 1.0 if layer == 0 else 1.0 - thick / rad
        g = []
        for j in range(rows + 1):
            ph = 0.1 + (math.pi / 2 + curl - 0.1) * j / rows
            g.append([bm_.verts.new((c(a0 + (a1 - a0) * i / cols) * rad * k * s(ph), s(a0 + (a1 - a0) * i / cols) * rad * k * s(ph),
                                     top - hgt + hgt * k * c(ph) - (0.0 if layer == 0 else 0.004))) for i in range(cols + 1)])
        grid.append(g)
    out, inn = grid
    for j in range(rows):
        for i in range(cols):
            bm_.faces.new((out[j][i], out[j][i + 1], out[j + 1][i + 1], out[j + 1][i]))
            f = bm_.faces.new((inn[j][i + 1], inn[j][i], inn[j + 1][i], inn[j + 1][i + 1]))
            f.material_index = 1
    for j in range(rows):
        bm_.faces.new((out[j][0], out[j + 1][0], inn[j + 1][0], inn[j][0]))
        bm_.faces.new((out[j + 1][cols], out[j][cols], inn[j][cols], inn[j + 1][cols]))
    for i in range(cols):
        bm_.faces.new((out[rows][i], out[rows][i + 1], inn[rows][i + 1], inn[rows][i]))
        bm_.faces.new((out[0][i + 1], out[0][i], inn[0][i], inn[0][i + 1]))
    o = ck.mesh_from(name, bm_, M["cap"])
    o.data.materials.append(M["cap_d"])
    return _flat(o)


def _on_cap(a, ph, rad, hgt, top, k=1.0):
    return V((c(a) * rad * k * s(ph), s(a) * rad * k * s(ph), top - hgt + hgt * k * c(ph)))


def sporecaster(cid="mob_sporecaster", brood=1):
    arm = mk.lp.make_armature("rig_" + cid, SPORE_BONES)
    M = _mats(cid, brood)
    P = _Parts(cid)
    rad, hgt = 0.5, 0.34
    # pé do cogumelo: bulbo, cabo claro, anel, a fenda escura por onde sopra e dois olhinhos
    P.add("body", mk.blob("bulb", 1.0, (0, 0, 0.36), M["cap_d"], (0.25, 0.25, 0.17), 2),
          _vine("stalk", [(0, 0, 0.3), (0, 0.03, 0.62), (0, -0.01, 1.0)], 0.2, 0.14, M["chitin_l"], 8, 3),
          _dome("ring", (0, 0.01, 0.74), (0.25, 0.25, 0.08), M["cap_d"], 2, -0.5),
          ck.ball("vent", 1.0, (0, -0.165, 0.6), M["ink"], (0.055, 0.03, 0.1)),
          _eyes("eye", [(0.075, -0.15, 0.8), (-0.075, -0.15, 0.8)], 0.032, M),
          mk.blob("moss0", 1.0, (0.12, 0.12, 0.47), M["moss"], (0.13, 0.12, 0.06), 1), mk.blob("moss1", 1.0, (-0.16, -0.04, 0.44), M["moss"], (0.1, 0.11, 0.05), 1))
    # raízes-pernas
    for b, sx, sy, _ph in SPORE_LEGS:
        P.add(b, _vine(b, [(sx * 0.13, sy * 0.13, 0.36), (sx * 0.36, sy * 0.34, 0.34), (sx * 0.5, sy * 0.47, 0.14), (sx * 0.56, sy * 0.52, 0.0)], 0.085, 0.028, M["root"], 6, 3),
              mk.cone(b + "_t", (sx * 0.47, sy * 0.44, 0.17), (sx * 0.38, sy * 0.62, 0.0), 0.035, M["root_d"], 5),
              mk.blob(b + "_k", 0.075, (sx * 0.36, sy * 0.34, 0.35), M["moss"], (1, 1, 0.8), 1))
    # bolsas penduradas sob o chapéu e o miolo que aparece quando ele abre
    n_sac = 5 if brood == 1 else 7
    for k in range(n_sac):
        a = 0.4 + math.tau * k / n_sac
        P.add("sac", mk.blob("sac%d" % k, 0.085 + 0.012 * (k % 2) + 0.01 * (brood - 1), (c(a) * 0.21, s(a) * 0.21, 0.98 - 0.03 * (k % 2)), M["amber"] if k % 3 else M["amber_l"], (1, 1, 1.2), 2))
    P.add("head", _dome("hub", (0, 0, 1.06), (0.17, 0.17, 0.16), M["cap_d"], 2, -0.3), mk.blob("core", 0.085, (0, 0, 1.2), M["amber_l"], (1, 1, 1), 2))
    for i, (b, a) in enumerate(SPORE_LOBES):
        w = math.pi / 3 - 0.05
        P.add(b, _cap_lobe(b, a - w, a + w, rad, hgt, SPORE_TOP, M))
        for k, (da, ph) in enumerate(((-0.5, 0.75), (0.35, 1.05), (0.1, 0.45), (-0.2, 1.3))):
            p = _on_cap(a + da, ph, rad, hgt, SPORE_TOP, 1.0)
            if brood == 3 and k % 2 == 0:      # Pestilento: pústulas oliva no lugar de metade das pintas
                P.add(b, mk.blob("%s_pus%d" % (b, k), 0.065, p, M["acid"], (1, 1, 0.8), 1))
            else:
                P.add(b, mk.blob("%s_spot%d" % (b, k), 1.0, p, M["moss_l"], (0.05, 0.05, 0.03), 1))
        if brood == 2:        # Nebuloso: bufas-de-lobo claras em cima de cada gomo
            for k, (da, ph, rr) in enumerate(((-0.3, 0.5, 0.09), (0.3, 0.85, 0.07))):
                P.add(b, mk.blob("%s_puff%d" % (b, k), rr, _on_cap(a + da, ph, rad, hgt, SPORE_TOP, 1.05), M["chitin_l"], (1, 1, 0.9), 1))
        if brood == 3:        # espinhos na aba
            for k in range(3):
                aa = a + (k - 1) * 0.6
                p = _on_cap(aa, math.pi / 2 + 0.1, rad, hgt, SPORE_TOP)
                P.add(b, mk.cone("%s_thorn%d" % (b, k), p, p + V((c(aa) * 0.14, s(aa) * 0.14, -0.1)), 0.035, M["tooth"], 5))
    if brood >= 2:            # gola de folhas caídas sob o chapéu (segundo andar)
        for k in range(6):
            a = math.tau * k / 6 + 0.3
            P.add("body", _flat(ck.blade("frill%d" % k, (c(a) * 0.12, s(a) * 0.12, 0.9), (c(a) * 0.36, s(a) * 0.36, 0.72), 0.2, 0.03, M["cap_d"] if k % 2 else M["cap"], (-s(a), c(a), 0), 0.5)))
    if brood == 3:
        P.add("body", ck.tube("drip", (0.05, -0.17, 0.52), (0.06, -0.18, 0.36), 0.022, 0.012, M["acid"], 5),
              mk.blob("blot0", 1.0, (0.13, -0.1, 0.84), M["acid"], (0.06, 0.05, 0.07), 1), mk.blob("blot1", 1.0, (-0.1, 0.13, 0.6), M["acid"], (0.07, 0.06, 0.08), 1))
    P.finish(arm)
    _spore_clips(arm)
    _plant(arm)
    return arm


def _spore_clips(arm):
    C = _Clips(arm)

    def lobes(seq, wob=0.0):          # seq = [(quadro, abre°)]
        return {b: [(f, r(th * s(a), 0, th * c(a)), Z0) for f, th in seq] for b, a in SPORE_LOBES}

    def walk(n, amp, lift):
        return {b: _loop(n, 1, lambda ph, off=off: (r(amp * c(ph + off)), (0, lift * max(0.0, s(ph + off)), 0))) for b, _sx, _sy, off in SPORE_LEGS}

    C.add("idle", 48, dict({
        "body": _loop(48, 4, lambda ph: (r(2 * s(ph), 0, 2 * s(ph + 1.2)), (0, 0.012 * s(2 * ph), 0))),
        "head": _loop(48, 4, lambda ph: (r(3 * s(ph + 0.7), 5 * s(ph)), Z0)),
        "sac": _pulse(48, 0.08, 4, 0.0, 2)}, **lobes([(1, 2), (12, 7), (24, 2), (36, 7), (48, 2)])), loop=True)
    C.add("run", 16, dict(walk(16, 20, 0.07), **dict({
        "body": _loop(16, 1, lambda ph: (r(7 + 2 * s(2 * ph), 0, 4 * s(ph)), (0, 0.02 * abs(s(ph)), 0))),
        "head": _loop(16, 1, lambda ph: (r(3 * c(2 * ph), 0, -3 * s(ph)), Z0)),
        "sac": _pulse(16, 0.05, 1, 0.0, 2)}, **lobes([(1, 3), (4, 9), (8, 3), (12, 9), (16, 3)]))), loop=True)

    def spit(i, open_, lean, end):    # recua fechando, chicoteia para a frente e o chapéu estala aberto
        return dict({
            "body": [(max(2, i - 3), r(-lean), (0, -0.03, -0.03)), (i, r(lean * 1.4), (0, 0.02, 0.06)), (i + 3, r(lean * 0.8), (0, 0, 0.04)), (end - 1, Z0, Z0)],
            "head": [(max(2, i - 3), r(-10), Z0), (i, r(14), Z0), (i + 4, r(6), Z0), (end - 1, Z0, Z0)],
            "sac": _sc([(max(2, i - 3), 1.3), (i, 0.7), (i + 4, 0.9), (end - 1, 1.0)])},
            **lobes([(max(2, i - 3), -5), (i, open_), (i + 3, open_ * 0.7), (end - 1, 2)]))

    C.add("attack", 14, spit(5, 26, 9, 14), 5)
    C.add("atk_throw", 16, spit(7, 34, 12, 16), 7)
    C.copy("maul", "attack", 7)
    C.copy("pounce", "attack", 9)
    # cast / cast_ground (10): agacha inchando as bolsas, estica e o chapéu abre inteiro soltando a nuvem
    cloud = dict({
        "body": [(5, r(6), (0, -0.07, 0), (1.07, 0.9, 1.07)), (10, r(-6), (0, 0.06, 0), (0.95, 1.1, 0.95)), (14, r(-3), (0, 0.03, 0), ONE), (20, Z0, Z0, ONE)],
        "head": [(5, r(8), Z0), (10, r(-10), Z0), (15, r(-4), Z0)],
        "sac": _sc([(5, 1.45), (9, 1.6), (10, 0.6), (14, 0.75), (21, 1.0)])},
        **dict(lobes([(5, -6), (9, -4), (10, 58), (13, 50), (17, 30), (22, 2)]),
               **{b: [(5, r(0), (0, 0, 0)), (10, r(-6 * sy), Z0), (16, Z0, Z0)] for b, _sx, sy, _o in SPORE_LEGS}))
    C.add("cast", 22, cloud, 10)
    C.same("cast_ground", "cast")
    C.copy("slam", "cast", 8)
    C.copy("roar", "cast", 7)
    C.add("brace", 14, dict({
        "body": [(6, r(5), (0, -0.08, 0), (1.06, 0.92, 1.06)), (10, r(4), (0, -0.06, 0), (1.04, 0.94, 1.04))], "head": [(6, r(6), Z0), (10, r(5), Z0)],
        "sac": _sc([(6, 0.8), (10, 0.85), (14, 1.0)])}, **lobes([(6, -8), (10, -7), (14, 2)])), 6)
    C.add("hit", 10, dict({
        "body": [(2, r(-12, 0, 6), (0, 0, -0.05)), (5, r(5, 0, -3), Z0), (9, Z0, Z0)], "head": [(2, r(-14, 0, 8), Z0), (6, r(5), Z0)],
        "sac": _sc([(2, 0.75), (5, 1.1), (9, 1.0)])}, **lobes([(2, 22), (5, 6), (9, 2)])))
    # die: incha, o chapéu se abre e cai murcho, o cabo tomba para trás
    C.add("die", 26, dict({
        "root": [(6, r(6), Z0), (11, r(-26), (0, 0.02, -0.04)), (16, r(-84), (0, 0.16, -0.1)), (18, r(-78), (0, 0.16, -0.1)), (20, r(-84), (0, 0.16, -0.1))],
        "body": [(4, r(4), (0, 0.03, 0), (0.95, 1.08, 0.95)), (9, r(-8), Z0, ONE), (16, r(-4), Z0, (1.05, 0.9, 1.05))],
        "head": [(4, r(8), Z0), (11, r(-14), Z0), (16, r(8, 0, 10), Z0)],
        "sac": _sc([(4, 1.5), (7, 1.6), (9, 0.3), (13, 0.1)])},
        **dict(lobes([(4, -4), (8, 50), (12, 70), (16, 84), (18, 78), (20, 84)]),
               **{b: [(6, r(0), Z0), (11, r(18 * sy), (0, 0.02, 0)), (16, r(30 * sy, 0, -sx * 14), Z0)] for b, sx, sy, _o in SPORE_LEGS})))


# ---------------------------------------------------------------------------
# Couraças
# ---------------------------------------------------------------------------
CARA_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.5), "root"),               # centro do casco: a bola gira em volta dele
    "seg_f": _up((0, -0.2, 0.5), "body"),           # gomos da frente (fecham por baixo)
    "seg_b": _up((0, 0.2, 0.5), "body"),            # gomos de trás
    "head": _up((0, -0.56, 0.34), "seg_f"),
    "sac": _up((0, 0, 0.8), "body"),
}
CARA_LEGS = []
for _i, _y in enumerate((-0.4, 0.0, 0.4)):
    for _sd, _n in ((1, "r"), (-1, "l")):
        CARA_BONES["leg_%s%d" % (_n, _i + 1)] = _up((_sd * 0.38, _y, 0.3), "body")
        CARA_LEGS.append(("leg_%s%d" % (_n, _i + 1), _sd, 0.0 if (_i + (_sd > 0)) % 2 else math.pi, _y))
CARA_GAIT = [(b, sd, off) for b, sd, off, _y in CARA_LEGS]
CARA_BANDS = ((-0.5, 0.74, "seg_f"), (-0.26, 0.93, "seg_f"), (0.0, 1.0, "body"), (0.26, 0.93, "seg_b"), (0.5, 0.74, "seg_b"))     # (y, tamanho, osso)


def carapace(cid="mob_carapace", brood=1):
    arm = mk.lp.make_armature("rig_" + cid, CARA_BONES)
    M = _mats(cid, brood)
    P = _Parts(cid)
    P.add("body", mk.blob("belly", 1.0, (0, 0, 0.38), M["flesh"], (0.44, 0.6, 0.24), 2))
    for i, (y, k, bone) in enumerate(CARA_BANDS):
        # gomo: arco de osso de um lado ao outro; entre um e outro, a junta de musgo
        P.add(bone, _plate("band%d" % i, (0, y, 0.22), (0.6 * k, 0.185, 0.7 * k), M["chitin_l"] if i % 2 == 0 else M["chitin"], 2, -0.22))
        if i < 4:
            y2, k2 = (y + CARA_BANDS[i + 1][0]) * 0.5, (k + CARA_BANDS[i + 1][1]) * 0.5
            P.add("body" if i in (1, 2) else bone, _dome("moss%d" % i, (0, y2, 0.22), (0.57 * k2, 0.07, 0.665 * k2), M["moss"], 2, -0.22))
        if brood == 2:        # Espinhenta: três espinhos por gomo
            for j, a in enumerate((-0.75, 0.0, 0.75)):
                p = V((s(a) * 0.6 * k, y, 0.22 + c(a) * 0.7 * k))
                P.add(bone, mk.cone("thorn%d_%d" % (i, j), p - V((s(a), 0, c(a))) * 0.05, p + V((s(a) * 0.24, 0.05 * (1 if y > 0 else -1), c(a) * 0.24)), 0.06, M["tooth"], 5))
        if brood == 3:        # Rolante: quilha escura em cada gomo (banda de rodagem) e cravos baixos
            P.add(bone, _plate("keel%d" % i, (0, y, 0.22), (0.635 * k, 0.05, 0.74 * k), M["chitin_d"], 2, -0.22))
            for j, a in enumerate((-1.0, -0.35, 0.35, 1.0)):
                p = V((s(a) * 0.63 * k, y, 0.22 + c(a) * 0.735 * k))
                P.add(bone, mk.blob("stud%d_%d" % (i, j), 0.055, p, M["tooth"], (1, 1, 1), 1))
    # bolsas nas frestas do alto do casco
    for k, (x, y, rr) in enumerate(((0.15, -0.13, 0.11), (-0.2, 0.13, 0.12), (0.12, 0.13, 0.085), (-0.1, -0.13, 0.08)) + (((0.0, 0.38, 0.1),) if brood > 1 else ())):
        P.add("sac", mk.blob("sac%d" % k, rr, (x, y, 0.22 + 0.69 * math.sqrt(max(0.1, 1 - (x / 0.58) ** 2)) * (0.93 if abs(y) < 0.2 else 0.84)), M["amber"] if k % 2 == 0 else M["amber_l"], (1, 1, 1), 2))
    # cabeça baixa: cunha, testa-aríete, mandíbulas curtas na horizontal
    P.add("head", _plate("wedge", (0, -0.7, 0.28), (0.25, 0.22, 0.17), M["chitin"]), _plate("ram", (0, -0.74, 0.37), (0.2, 0.15, 0.1), M["chitin_d"]),
          ck.ball("mouth", 1.0, (0, -0.86, 0.24), M["ink"], (0.12, 0.05, 0.05)),
          _eyes("eye", [(sx * 0.17, -0.84, 0.31) for sx in (1, -1)] + [(sx * 0.22, -0.76, 0.33) for sx in (1, -1)], 0.034, M))
    for sd in (1, -1):
        P.add("head", _vine("jaw%d" % sd, [(sd * 0.12, -0.84, 0.22), (sd * 0.24, -0.94, 0.21), (sd * 0.2, -1.06, 0.2), (sd * 0.07, -1.1, 0.2)], 0.055, 0.014, M["tooth"], 6, 3))
    for b, sd, _off, y in CARA_LEGS:
        P.add(b, _leg(b, (sd * 0.38, y, 0.3), (sd * 0.62, y * 1.08, 0.36), (sd * 0.68, y * 1.14, 0.0), 0.075, M))
    if brood == 3:
        P.add("seg_b", mk.blob("knob", 0.12, (0, 0.72, 0.3), M["chitin_d"], (1, 1, 1), 1))
    P.finish(arm)
    _cara_clips(arm)
    _plant(arm)
    return arm


def _cara_clips(arm):
    C = _Clips(arm)
    G = CARA_GAIT
    NIL = (0.05, 0.05, 0.05)
    C.add("idle", 56, {
        "body": _loop(56, 4, lambda ph: (r(1.2 * s(ph)), (0, 0.012 * s(ph), 0))),
        "seg_f": _loop(56, 4, lambda ph: (r(2 * s(ph + 0.6)), Z0)), "seg_b": _loop(56, 4, lambda ph: (r(-2 * s(ph + 1.2)), Z0)),
        "head": _loop(56, 4, lambda ph: (r(3 * s(ph), 8 * s(2 * ph)), Z0)),
        "sac": _pulse(56, 0.07, 4, 0.5)}, loop=True)
    C.add("run", 16, dict(_gait(G, 16, 18, 15), **{
        "body": _loop(16, 1, lambda ph: (r(0, 0, 2.5 * s(ph)), (0, 0.02 * abs(s(ph)), 0))),
        "seg_f": _loop(16, 1, lambda ph: (r(3 * s(2 * ph)), Z0)), "seg_b": _loop(16, 1, lambda ph: (r(3 * s(2 * ph)), Z0)),
        "head": _loop(16, 1, lambda ph: (r(-3 + 3 * s(2 * ph + 1)), Z0)),
        "sac": _pulse(16, 0.05, 1, 0.0, 2)}), loop=True)
    # attack (5): recua e mete a testa-aríete
    C.add("attack", 15, {
        "body": [(3, r(-5), (0, 0.02, -0.12)), (5, r(6), (0, 0, 0.22)), (8, r(4), (0, 0, 0.14)), (14, Z0, Z0)],
        "seg_f": [(3, r(-12), Z0), (5, r(12), Z0), (9, r(6), Z0), (14, Z0, Z0)],
        "head": [(3, r(-16), Z0), (5, r(8), Z0), (9, r(4), Z0), (14, Z0, Z0)],
        "sac": _sc([(3, 1.12), (5, 0.9), (9, 1.05), (14, 1.0)])}, 5)
    C.copy("maul", "attack", 7)

    def curl(i, spin, end):           # enrola até o quadro i, gira `spin` graus para a frente e desenrola
        legs = {b: [(max(2, i - 3), Z0, Z0, ONE), (i, r(0, 0, sd * -30), Z0, NIL), (i + 12, r(0, 0, sd * -30), Z0, NIL), (i + 16, Z0, Z0, ONE)] for b, sd, _o in G}
        k = {"body": [(max(2, i - 3), r(-6), (0, 0.02, -0.06)), (i, r(0), (0, 0.08, 0)), (i + 12, r(spin), (0, 0.08, 0)), (i + 15, r(spin), (0, 0.03, 0)), (i + 18, r(spin), Z0)],
             "seg_f": [(max(2, i - 3), r(20), Z0), (i, r(64), Z0), (i + 12, r(64), Z0), (i + 16, r(10), Z0), (i + 18, Z0, Z0)],
             "seg_b": [(max(2, i - 3), r(-20), Z0), (i, r(-64), Z0), (i + 12, r(-64), Z0), (i + 16, r(-10), Z0), (i + 18, Z0, Z0)],
             "head": [(max(2, i - 3), r(10), Z0), (i, r(40), Z0), (i + 12, r(40), Z0), (i + 16, r(0), Z0)],
             "sac": _sc([(max(2, i - 3), 1.1), (i, 0.8), (i + 12, 0.8), (i + 17, 1.0)])}
        k.update(legs)
        return k

    C.add("atk_charge", 24, curl(5, 720, 24), 5)
    C.add("atk_leap", 31, curl(12, 720, 31), 12)
    C.add("pounce", 28, curl(9, 720, 28), 9)
    C.add("slam", 27, curl(8, 360, 27), 8)
    C.add("roar", 18, {
        "body": [(4, r(-12), (0, 0.05, -0.05)), (7, r(-15), (0, 0.06, -0.05)), (12, r(-10), (0, 0.03, -0.03)), (17, Z0, Z0)],
        "seg_f": [(4, r(-16), Z0), (7, r(-20), Z0), (12, r(-10), Z0), (17, Z0, Z0)],
        "head": [(4, r(-14), Z0), (7, r(-18, 10), Z0), (9, r(-16, -10), Z0), (11, r(-16, 8), Z0), (14, r(-6), Z0)],
        "sac": _sc([(4, 1.1), (7, 1.3), (12, 1.1), (17, 1.0)])}, 7)
    C.add("brace", 14, {
        "body": [(6, Z0, (0, -0.06, 0)), (10, Z0, (0, -0.05, 0))], "seg_f": [(6, r(26), Z0), (10, r(22), Z0)], "seg_b": [(6, r(-26), Z0), (10, r(-22), Z0)],
        "head": [(6, r(14), Z0), (10, r(12), Z0)], "sac": _sc([(6, 0.8), (10, 0.85), (14, 1.0)])}, 6)
    C.add("hit", 10, {
        "body": [(2, r(-6, 0, 5), (0, 0.02, -0.08)), (5, r(3, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
        "seg_f": [(2, r(-10), Z0), (6, r(3), Z0)], "head": [(2, r(-14, 0, 6), Z0), (6, r(4), Z0)], "sac": _sc([(2, 0.8), (5, 1.1), (9, 1.0)])})
    die = {
        "body": [(4, r(-8), (0, 0.06, -0.04)), (9, r(4, 0, 6), (0, -0.1, 0)), (13, r(2, 0, 9), (0, -0.17, 0)), (16, r(2, 0, 7), (0, -0.16, 0)), (19, r(2, 0, 9), (0, -0.17, 0))],
        "seg_f": [(4, r(-14), Z0), (9, r(10), Z0), (13, r(-8), Z0)], "seg_b": [(4, r(10), Z0), (9, r(-10), Z0), (13, r(9), Z0)],
        "head": [(4, r(-18), Z0), (9, r(12), Z0), (13, r(6, 0, 10), Z0)],
        "sac": _sc([(4, 1.25), (8, 1.32), (11, 0.3), (14, 0.12)])}
    for i, (b, sd, _off) in enumerate(G):
        die[b] = [(4, r(0, 0, sd * 20), Z0), (9, r(0, sd * 6, sd * 6), Z0), (13, r(0, sd * (-10 + 8 * (i // 2)), sd * 40), Z0), (17, r(0, sd * (-10 + 8 * (i // 2)), sd * 33), Z0),
                  (20, r(0, sd * (-10 + 8 * (i // 2)), sd * 37), Z0)]
    C.add("die", 24, die)


# ---------------------------------------------------------------------------
# Bocas-de-Raiz (paradas)
# ---------------------------------------------------------------------------
MAW_PETALS = (("pet_f", 0, -1), ("pet_b", 0, 1), ("pet_r", 1, 0), ("pet_l", -1, 0))
MAW_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.2), "root"),               # cabo de raízes
    "head": _up((0, 0, 0.95), "body"),              # cálice
    "sac": _up((0, 0, 1.08), "head"),               # garganta acesa
    "arm_r": _up((0.55, 0.1, 0.05), "root"),        # raízes-chicote
    "arm_l": _up((-0.55, 0.1, 0.05), "root"),
}
for _b, _dx, _dy in MAW_PETALS:
    MAW_BONES[_b] = _up((_dx * 0.2, _dy * 0.2, 1.0), "head")


def root_maw(cid="mob_root_maw", brood=1):
    arm = mk.lp.make_armature("rig_" + cid, MAW_BONES)
    M = _mats(cid, brood)
    P = _Parts(cid)
    # monte de terra e raízes em estrela
    P.add("root", _dome("mound", (0, 0, 0), (0.5, 0.5, 0.22), M["root_d"], 2, 0.0))
    for k in range(6):
        a = 0.3 + math.tau * k / 6 + 0.25 * s(k * 2.3)
        far = 0.82 + 0.1 * s(k * 1.7)
        P.add("root", _vine("star%d" % k, [(c(a) * 0.28, s(a) * 0.28, 0.16), (c(a) * 0.58, s(a) * 0.58, 0.13), (c(a + 0.12) * far, s(a + 0.12) * far, 0.0)], 0.085, 0.03, M["root"], 6, 2))
        if k % 2 == 0:
            P.add("root", mk.blob("rmoss%d" % k, 1.0, (c(a + 0.5) * 0.4, s(a + 0.5) * 0.4, 0.14), M["moss"], (0.13, 0.12, 0.06), 1))
    # cabo: três raízes torcidas, espinhos
    for k in range(3):
        a = math.tau * k / 3
        P.add("body", _vine("stem%d" % k, [(c(a) * 0.13, s(a) * 0.13, 0.14), (c(a + 1.1) * 0.11, s(a + 1.1) * 0.11, 0.45), (c(a + 2.2) * 0.09, s(a + 2.2) * 0.09, 0.75), (c(a + 3.0) * 0.05, s(a + 3.0) * 0.05, 0.98)],
                            0.115, 0.095, M["root"] if k else M["root_d"], 6, 3))
        P.add("body", mk.cone("thorn%d" % k, (c(a + 1.6) * 0.14, s(a + 1.6) * 0.14, 0.5 + 0.1 * k), (c(a + 1.6) * 0.3, s(a + 1.6) * 0.3, 0.6 + 0.1 * k), 0.04, M["tooth"], 5))
    # cálice: taça escura, anel de dentes de osso, garganta âmbar
    P.add("head", mk.blob("cup", 1.0, (0, 0, 1.0), M["chitin_d"], (0.27, 0.27, 0.17), 2), mk.blob("gullet", 1.0, (0, 0, 1.09), M["ink"], (0.21, 0.21, 0.06), 2),
          mk.blob("collar", 1.0, (0, 0, 0.9), M["moss"], (0.2, 0.2, 0.08), 1))
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        P.add("head", mk.cone("tooth%d" % k, (c(a) * 0.2, s(a) * 0.2, 1.08), (c(a) * 0.1, s(a) * 0.1, 1.27), 0.04, M["tooth"], 5))
    P.add("sac", mk.blob("throat", 0.1 if brood == 1 else 0.14, (0, 0, 1.11), M["amber_l"], (1, 1, 0.9), 2))
    # pétalas de quitina com dentes na borda
    for b, dx, dy in MAW_PETALS:
        d, t = V((dx, dy, 0)), V((-dy, dx, 0))
        base, tip = d * 0.2 + V((0, 0, 1.0)), d * 0.46 + V((0, 0, 1.58))
        P.add(b, _flat(ck.blade(b, base, tip, 0.42, 0.075, M["chitin_l"], t, 0.5)),
              _flat(ck.blade(b + "_in", base + V((0, 0, 0.04)) - d * 0.03, tip - d * 0.06 - V((0, 0, 0.08)), 0.3, 0.05, M["flesh"], t, 0.5)),
              mk.cone(b + "_tip", tip - V((0, 0, 0.05)), tip + d * -0.1 + V((0, 0, 0.12)), 0.04, M["tooth"], 5))
        for sgn in (1, -1):
            for k, f in enumerate((0.38, 0.62)):
                p = base.lerp(tip, f) + t * sgn * (0.2 - 0.07 * k) - d * 0.03
                P.add(b, mk.cone("%s_t%d_%d" % (b, sgn, k), p, p - d * 0.13 + V((0, 0, 0.03)), 0.032, M["tooth"], 4))
        if brood == 3:        # Antiga: espinho nas costas de cada pétala
            mid = base.lerp(tip, 0.5) + d * 0.05
            P.add(b, mk.cone(b + "_spur", mid, mid + d * 0.2 + V((0, 0, 0.1)), 0.05, M["chitin_d"], 5), mk.blob(b + "_moss", 1.0, base.lerp(tip, 0.25) + d * 0.04, M["moss"], (0.1, 0.1, 0.07), 1))
    # raízes-chicote dos lados
    for sd, b in ((1, "arm_r"), (-1, "arm_l")):
        P.add(b, _vine(b, [(sd * 0.55, 0.1, 0.0), (sd * 0.66, 0.04, 0.4), (sd * 0.58, -0.16, 0.74), (sd * 0.42, -0.38, 0.9), (sd * 0.34, -0.5, 0.8)], 0.075, 0.018, M["root"], 6, 3),
              mk.cone(b + "_th", (sd * 0.64, 0.02, 0.5), (sd * 0.8, 0.02, 0.58), 0.03, M["tooth"], 4),
              mk.blob(b + "_m", 0.09, (sd * 0.56, 0.1, 0.05), M["moss"], (1, 1, 0.7), 1))
    if brood >= 2:            # Faminta: sépalas de musgo caídas entre as pétalas e baba âmbar na borda
        for k in range(4):
            a = math.pi / 4 + math.tau * k / 4
            P.add("head", _flat(ck.blade("sepal%d" % k, (c(a) * 0.2, s(a) * 0.2, 0.98), (c(a) * 0.52, s(a) * 0.52, 0.86), 0.2, 0.04, M["moss_l"] if k % 2 else M["moss"], (-s(a), c(a), 0), 0.5)))
            P.add("sac", mk.blob("drool%d" % k, 0.085, (c(a) * 0.25, s(a) * 0.25, 1.1), M["amber"], (1, 1, 1.3), 1))
    if brood == 2:            # dois casulos pequenos no monte (a Antiga tem quatro grandes)
        for k, a in enumerate((2.4, 5.5)):
            P.add("root", mk.blob("pod%d" % k, 0.09, (c(a) * 0.43, s(a) * 0.43, 0.16), M["amber_l"] if k else M["amber"], (1, 1, 1.15), 2))
    if brood == 3:            # Antiga: placas de casca no cabo e casulos de ninhada no monte
        for k in range(3):
            a = 0.9 + math.tau * k / 3
            P.add("body", _plate("bark%d" % k, (c(a) * 0.13, s(a) * 0.13, 0.42 + 0.14 * k), (0.13, 0.13, 0.15), M["chitin"], 1, -0.6))
        for k in range(4):
            a = 0.8 + math.tau * k / 4
            P.add("root", mk.blob("pod%d" % k, 0.12 - 0.01 * k, (c(a) * 0.45, s(a) * 0.45, 0.17), M["amber"] if k % 2 else M["amber_l"], (1, 1, 1.15), 2),
                  mk.cone("podc%d" % k, (c(a) * 0.6, s(a) * 0.6, 0.05), (c(a) * 0.53, s(a) * 0.53, 0.34), 0.035, M["chitin_d"], 4))
    P.finish(arm)
    _maw_clips(arm)
    _plant(arm)
    return arm


def _maw_clips(arm):
    C = _Clips(arm)
    pet = lambda seq: {b: [(f, r(th * -dy, 0, th * -dx), Z0) for f, th in seq] for b, dx, dy in MAW_PETALS}
    whip = lambda seq: {"arm_r": [(f, r(x, 0, -o), Z0) for f, x, o in seq], "arm_l": [(f, r(x, 0, o), Z0) for f, x, o in seq]}      # x = para a frente, o = abre para fora
    idle = dict({
        "body": _loop(56, 4, lambda ph: (r(6 + 4 * s(ph), 5 * s(ph + 1.0), 4 * s(2 * ph)), Z0)),
        "head": _loop(56, 4, lambda ph: (r(10 + 5 * s(ph + 0.8), 0, 4 * s(ph)), Z0)),
        "sac": _pulse(56, 0.12, 4, 0.0, 2),
        "arm_r": _loop(56, 4, lambda ph: (r(6 * s(ph), 0, -4 - 5 * s(ph + 0.5)), Z0)), "arm_l": _loop(56, 4, lambda ph: (r(6 * s(ph + 1.5), 0, 4 + 5 * s(ph + 2.0)), Z0))},
        **pet([(1, 14), (14, 24), (28, 14), (42, 24), (56, 14)]))
    C.add("idle", 56, idle, loop=True)
    C.add("run", 56, idle, loop=True)
    # attack (5): abre, dá o bote para a frente e fecha de estalo
    C.add("attack", 16, dict({
        "body": [(3, r(-14), Z0), (5, r(34), Z0), (8, r(28), Z0), (15, r(6), Z0)],
        "head": [(3, r(-6), Z0), (5, r(40), Z0), (8, r(34), Z0), (15, r(10), Z0)],
        "sac": _sc([(3, 1.4), (5, 0.7), (9, 0.9), (15, 1.0)])},
        **dict(pet([(1, 14), (3, 56), (5, -12), (8, -9), (12, 10), (16, 14)]), **whip([(3, -14, 14), (5, 20, 4), (10, 6, 4)]))), 5)
    C.copy("maul", "attack", 7)
    C.copy("pounce", "attack", 9)
    # atk_sweep (8): Bocada de Raiz -- as raízes-chicote recuam e açoitam para a frente enquanto a boca escancara
    C.add("atk_sweep", 20, dict({
        "body": [(4, r(-12), Z0), (8, r(20), Z0), (12, r(14), Z0), (19, r(6), Z0)],
        "head": [(4, r(-10), Z0), (8, r(24), Z0), (12, r(16), Z0), (19, r(10), Z0)],
        "sac": _sc([(4, 1.3), (8, 0.8), (13, 1.0)])},
        **dict(pet([(1, 14), (4, 40), (8, 62), (11, 50), (15, 20), (20, 14)]), **whip([(4, -34, 26), (8, 74, -6), (10, 66, -4), (14, 24, 4), (19, 0, 4)]))), 8)
    C.same("slam", "atk_sweep")
    # summon (11): engole em seco, incha a garganta e cospe para cima
    C.add("summon", 22, dict({
        "body": [(5, r(4), Z0, (1.1, 0.84, 1.1)), (9, r(2), Z0, (1.12, 0.82, 1.12)), (11, r(-6), Z0, (0.92, 1.14, 0.92)), (15, r(0), Z0, ONE), (21, r(6), Z0, ONE)],
        "head": [(5, r(0), Z0), (11, r(-10), Z0), (16, r(4), Z0), (21, r(10), Z0)],
        "sac": _sc([(5, 1.5), (9, 1.8), (11, 0.5), (15, 0.8), (21, 1.0)])},
        **dict(pet([(1, 14), (5, -8), (9, -10), (11, 70), (14, 58), (18, 26), (22, 14)]), **whip([(9, -10, 16), (11, 0, 30), (16, 0, 8)]))), 11)
    C.copy("roar", "summon", 7)
    C.add("brace", 14, dict({
        "body": [(6, r(8), Z0, (1.06, 0.88, 1.06)), (10, r(8), Z0, (1.05, 0.9, 1.05))], "head": [(6, r(14), Z0), (10, r(12), Z0)],
        "sac": _sc([(6, 0.7), (10, 0.75), (14, 1.0)])}, **dict(pet([(1, 14), (6, -12), (10, -11), (14, 14)]), **whip([(6, 20, -10), (10, 18, -9)]))), 6)
    C.add("hit", 10, dict({
        "body": [(2, r(-16, 0, 8), Z0), (5, r(10, 0, -4), Z0), (9, r(6), Z0)], "head": [(2, r(-14, 0, 10), Z0), (6, r(12), Z0)],
        "sac": _sc([(2, 0.7), (5, 1.15), (9, 1.0)])}, **dict(pet([(1, 14), (2, 40), (6, 10), (10, 14)]), **whip([(2, -16, 20), (6, 4, 2)]))))
    # die: estremece, as pétalas caem abertas e o cabo desaba murcho
    C.add("die", 26, dict({
        "body": [(4, r(-10), Z0, ONE), (8, r(12, 0, 8), Z0, ONE), (13, r(40, 0, 14), Z0, (1.05, 0.8, 1.05)), (18, r(66, 0, 18), Z0, (1.1, 0.62, 1.1)), (20, r(62, 0, 18), Z0, (1.1, 0.64, 1.1)),
                 (22, r(66, 0, 18), Z0, (1.1, 0.62, 1.1))],
        "head": [(4, r(-12), Z0), (8, r(16), Z0), (13, r(24), Z0), (18, r(18, 0, 10), Z0)],
        "sac": _sc([(4, 1.5), (7, 1.6), (10, 0.3), (14, 0.08)])},
        **dict(pet([(1, 14), (4, 50), (8, 20), (13, 70), (18, 86), (20, 80), (22, 86)]), **whip([(4, -20, 24), (9, 10, 30), (14, 30, 62), (18, 36, 80), (21, 36, 76)]))))


# ---------------------------------------------------------------------------
# Nó da Colmeia (parado)
# ---------------------------------------------------------------------------
NODE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),         # raízes em estrela
    "body": _up((0, 0, 0.05), "root"),              # casulo-coração (pulsa)
    "core": _up((0, 0, 0.7), "body"),               # veias e janela âmbar
    "head": _up((0, 0, 1.3), "body"),               # boca de cima (cospe os Roedores)
    "arm_r": _up((0.86, 0.2, 0.25), "root"),        # casulos dos lados
    "arm_l": _up((-0.8, -0.3, 0.25), "root"),
}


def hive_node(cid="mob_hive_node"):
    arm = mk.lp.make_armature("rig_" + cid, NODE_BONES)
    M = _mats(cid, 1)
    husk = ck.mat("m_%s_husk" % cid, (0.56, 0.5, 0.33), 0.9)
    husk_d = ck.mat("m_%s_husk_d" % cid, (0.4, 0.36, 0.23), 0.9)
    P = _Parts(cid)
    n = 7
    for k in range(n):        # raízes em estrela que afundam no chão
        a = 0.2 + math.tau * k / n + 0.2 * s(k * 2.3)
        far = 1.3 + 0.16 * s(k * 1.7)
        P.add("root", _vine("star%d" % k, [(c(a) * 0.5, s(a) * 0.5, 0.3), (c(a) * 0.86, s(a) * 0.86, 0.26), (c(a + 0.1) * 1.12, s(a + 0.1) * 1.12, 0.1), (c(a + 0.16) * far, s(a + 0.16) * far, 0.0)],
                            0.17, 0.045, M["root"] if k % 2 else M["root_d"], 6, 3))
        P.add("root", mk.cone("fork%d" % k, (c(a) * 0.92, s(a) * 0.92, 0.2), (c(a - 0.3) * 1.2, s(a - 0.3) * 1.2, 0.0), 0.06, M["root_d"], 5))
        if k % 2 == 0:
            P.add("root", mk.blob("rmoss%d" % k, 1.0, (c(a) * 0.72, s(a) * 0.72, 0.36), M["moss"], (0.16, 0.14, 0.07), 1))
    # casulo: cúpula alta meio enterrada, bojo torto
    P.add("body", _dome("husk", (0, 0, 0), (0.78, 0.78, 1.32), husk, 3, 0.0), mk.blob("bulge0", 1.0, (0.3, 0.36, 0.5), husk_d, (0.42, 0.4, 0.42), 2),
          mk.blob("bulge1", 1.0, (-0.4, -0.2, 0.42), husk_d, (0.4, 0.42, 0.38), 2))
    ribs = 5
    for k in range(ribs):     # costelas de quitina que abraçam o casulo; entre elas, veias acesas
        a = -math.pi / 2 + math.tau * (k + 0.5) / ribs
        P.add("body", _flat(_vine("rib%d" % k, [(c(a) * 0.84, s(a) * 0.84, 0.0), (c(a) * 0.86, s(a) * 0.86, 0.5), (c(a) * 0.66, s(a) * 0.66, 1.0), (c(a) * 0.3, s(a) * 0.3, 1.33)], 0.115, 0.07, M["chitin_l"], 6, 3)),
              mk.blob("ribm%d" % k, 0.14, (c(a) * 0.86, s(a) * 0.86, 0.1), M["moss"], (1, 1, 0.8), 1),
              mk.cone("ribs%d" % k, (c(a) * 0.82, s(a) * 0.82, 0.62), (c(a) * 1.02, s(a) * 1.02, 0.8), 0.06, M["chitin_d"], 5))
        a2 = a + math.pi / ribs
        if k != 0:            # k = 0 fica de frente: lá vai a janela
            P.add("core", _vine("vein%d" % k, [(c(a2) * 0.8, s(a2) * 0.8, 0.14), (c(a2 + 0.12) * 0.78, s(a2 + 0.12) * 0.78, 0.5), (c(a2 - 0.1) * 0.62, s(a2 - 0.1) * 0.62, 0.92), (c(a2) * 0.36, s(a2) * 0.36, 1.2)],
                                0.045, 0.025, M["amber"], 5, 3))
    P.add("core", mk.blob("window", 1.0, (0, -0.7, 0.55), M["amber_l"], (0.2, 0.13, 0.3), 2), mk.blob("window2", 1.0, (0.1, -0.6, 0.95), M["amber"], (0.1, 0.08, 0.13), 2))
    # boca de cima: anel de lascas de quitina em volta do buraco
    P.add("head", mk.blob("hole", 1.0, (0, 0, 1.31), M["ink"], (0.2, 0.2, 0.06), 2))
    for k in range(6):
        a = math.tau * k / 6 + 0.2
        P.add("head", _flat(ck.blade("lip%d" % k, (c(a) * 0.22, s(a) * 0.22, 1.27), (c(a) * 0.3, s(a) * 0.3, 1.56 + 0.05 * (k % 2)), 0.2, 0.05, M["chitin"] if k % 2 else M["chitin_l"], (-s(a), c(a), 0), 0.4)))
    for sd, b, (x, y) in ((1, "arm_r", (0.86, 0.2)), (-1, "arm_l", (-0.8, -0.3))):
        P.add(b, mk.blob(b, 0.22, (x, y, 0.27), M["amber"], (1, 1, 1.15), 2), mk.blob(b + "_s", 0.11, (x + sd * 0.12, y + 0.2, 0.14), M["amber_l"], (1, 1, 1.1), 2))
        for k in range(3):
            a = math.tau * k / 3 + 0.5
            P.add(b, mk.cone("%s_c%d" % (b, k), (x + c(a) * 0.24, y + s(a) * 0.24, 0.0), (x + c(a) * 0.16, y + s(a) * 0.16, 0.44), 0.05, M["chitin_d"], 5))
    P.finish(arm)
    C = _Clips(arm)
    bsc = lambda seq: [(f, Z0, Z0, (w, h, w)) for f, w, h in seq]
    idle = {"body": bsc([(1, 1.0, 1.0), (16, 1.03, 0.985), (24, 1.0, 1.0), (32, 1.02, 0.99), (64, 1.0, 1.0)]),
            "core": _sc([(1, 1.0), (16, 1.12), (24, 0.98), (32, 1.08), (64, 1.0)]), "head": _sc([(1, 1.0), (18, 1.06), (64, 1.0)]),
            "arm_r": _pulse(64, 0.07, 4, 0.0, 2), "arm_l": _pulse(64, 0.07, 4, 1.5, 2)}
    C.add("idle", 64, idle, loop=True)
    C.add("run", 64, idle, loop=True)
    C.add("attack", 14, {"body": bsc([(3, 1.05, 0.95), (5, 0.96, 1.05), (9, 1.02, 0.99), (14, 1.0, 1.0)]), "core": _sc([(3, 0.85), (5, 1.3), (10, 1.05), (14, 1.0)]),
                         "head": _sc([(3, 0.9), (5, 1.2), (10, 1.0)])}, 5)
    C.copy("maul", "attack", 7)
    C.copy("pounce", "attack", 9)
    C.copy("slam", "attack", 8)
    # summon (11): espreme e cospe pela boca de cima
    C.add("summon", 22, {"body": bsc([(5, 1.07, 0.92), (9, 1.09, 0.9), (11, 0.94, 1.1), (15, 1.02, 0.98), (21, 1.0, 1.0)]),
                         "core": _sc([(5, 1.2), (9, 1.4), (11, 0.7), (16, 1.0)]),
                         "head": [(5, Z0, Z0, (0.85, 1.0, 0.85)), (9, Z0, Z0, (0.8, 0.95, 0.8)), (11, Z0, Z0, (1.45, 1.25, 1.45)), (15, Z0, Z0, (1.2, 1.1, 1.2)), (21, Z0, Z0, ONE)],
                         "arm_r": _sc([(9, 1.2), (11, 0.8), (16, 1.0)]), "arm_l": _sc([(9, 1.2), (11, 0.8), (16, 1.0)])}, 11)
    C.copy("roar", "summon", 7)
    C.add("brace", 14, {"body": bsc([(6, 1.04, 0.94), (10, 1.03, 0.95), (14, 1.0, 1.0)]), "core": _sc([(6, 0.8), (10, 0.85), (14, 1.0)])}, 6)
    C.add("hit", 10, {"body": [(2, r(0, 0, 3), Z0, (1.05, 0.95, 1.05)), (4, r(0, 0, -2.5), Z0, (0.98, 1.02, 0.98)), (6, r(0, 0, 1.5), Z0, ONE), (9, Z0, Z0, ONE)],
                      "core": _sc([(2, 0.7), (5, 1.15), (9, 1.0)]), "arm_r": _sc([(2, 0.85), (6, 1.0)]), "arm_l": _sc([(2, 0.85), (6, 1.0)])})
    # die: incha, estoura e murcha no chão; as veias apagam, os casulos dos lados estouram
    C.add("die", 28, {"body": [(5, r(0, 0, 2), Z0, (1.08, 1.04, 1.08)), (9, r(0, 0, -2), Z0, (1.12, 1.06, 1.12)), (13, Z0, Z0, (1.1, 0.7, 1.1)), (19, r(0, 0, 3), Z0, (1.16, 0.36, 1.16)),
                               (22, r(0, 0, 3), Z0, (1.14, 0.4, 1.14)), (25, r(0, 0, 3), Z0, (1.16, 0.36, 1.16))],
                      "core": _sc([(5, 1.3), (9, 1.5), (12, 0.5), (17, 0.06)]), "head": [(9, Z0, Z0, (1.3, 1.1, 1.3)), (13, r(10), Z0, (1.5, 0.8, 1.5)), (19, r(16, 0, 8), Z0, (1.3, 0.7, 1.3))],
                      "arm_r": _sc([(7, 1.3), (10, 0.2), (14, 0.06)]), "arm_l": _sc([(10, 1.3), (13, 0.2), (17, 0.06)])})
    _plant(arm)
    return arm


# ---------------------------------------------------------------------------
# Sinapses
# ---------------------------------------------------------------------------
SYN = {"base": {"h": 0.8, "foot": 0.62, "sacs": 1}, "link": {"h": 0.98, "foot": 0.68, "sacs": 2}, "grand": {"h": 1.14, "foot": 0.78, "sacs": 3}}
SYN_LEGS = (("leg_a", -math.pi / 2, 0.0), ("leg_b", math.pi / 6, math.tau / 3), ("leg_c", math.pi * 5 / 6, 2 * math.tau / 3))
SYN_SACS = ("sac", "sac_b", "sac_c")


def _coral_sac(P, bone, name, ctr, rx, rz, M, veins=4, twist=0.0, nubs=4):
    """Saco de coral: ovo claro, veias âmbar por fora (pulsam com o osso), janela acesa na frente e galhinhos de coral em cima."""
    ctr = V(ctr)
    P.add(bone, mk.blob(name, 1.0, ctr, M["coral"], (rx, rx, rz), 3))
    on = lambda a, t, k=1.04: ctr + V((c(a) * rx * k * s(t), s(a) * rx * k * s(t), rz * k * c(t)))
    for i in range(veins):
        a = twist + math.tau * i / veins
        P.add(bone, _vine("%s_v%d" % (name, i), [on(a + 0.35 * s(t * 3 + i), t) for t in (2.75, 2.2, 1.6, 1.0, 0.45)], 0.03, 0.016, M["amber"], 5, 2))
    P.add(bone, mk.blob(name + "_w", 1.0, on(-math.pi / 2 + 0.2, 1.7, 0.93), M["amber_l"], (rx * 0.3, rx * 0.2, rz * 0.34), 2))
    for i in range(nubs):
        a = twist + 0.8 + math.tau * i / nubs
        p = on(a, 0.5, 0.95)
        q = p + V((c(a) * 0.07, s(a) * 0.07, 0.13 + 0.03 * (i % 2)))
        P.add(bone, ck.tube("%s_n%d" % (name, i), p, q, 0.04, 0.03, M["coral_d"], 5), mk.blob("%s_nt%d" % (name, i), 0.042, q, M["coral"], (1, 1, 1), 1))


def synapse(cid="mob_synapse", kind="base"):
    cfg = SYN[kind]
    H, F = cfg["h"], cfg["foot"]
    bones = {"root": ((0, 0, 0), (0, 0, 0.2), None), "body": _up((0, 0, H), "root"), "sac": _up((0, 0, H + 0.1), "body")}
    for b in SYN_SACS[1:cfg["sacs"]]:
        bones[b] = _up((0, 0, H + 0.1), "body")
    for b, a, _ph in SYN_LEGS:
        bones[b] = _up((c(a) * 0.1, s(a) * 0.1, H), "body")
    arm = mk.lp.make_armature("rig_" + cid, bones)
    M = _mats(cid, {"base": 2, "link": 2, "grand": 3}[kind])
    P = _Parts(cid)
    # anel de quitina onde as pernas se juntam, musgo, um ferrão mole para baixo
    P.add("body", _plate("collar", (0, 0, H - 0.03), (0.22, 0.22, 0.15), M["chitin"], 2, -0.4), mk.cone("stinger", (0, 0, H - 0.04), (0, 0.03, H - 0.36), 0.09, M["flesh"], 6))
    for b, a, _ph in SYN_LEGS:
        d = V((c(a), s(a), 0))
        P.add(b, _vine(b, [d * 0.1 + V((0, 0, H)), d * 0.42 + V((0, 0, H + 0.16)), d * F * 0.86 + V((0, 0, H * 0.5)), d * F + V((0, 0, 0))], 0.055, 0.018, M["root"], 6, 3),
              mk.blob(b + "_k", 0.07, d * 0.42 + V((0, 0, H + 0.16)), M["moss"], (1, 1, 1), 1),
              mk.cone(b + "_sp", d * F * 0.7 + V((0, 0, H * 0.8)), d * (F * 0.7 + 0.14) + V((0, 0, H * 0.8 + 0.08)), 0.025, M["root_d"], 4))
        P.add("body", mk.blob(b + "_m", 0.075, d * 0.16 + V((0, 0, H + 0.02)), M["moss"], (1, 1, 0.8), 1))
    if kind == "base":
        _coral_sac(P, "sac", "s0", (0, 0, H + 0.5), 0.33, 0.46, M)
    elif kind == "link":      # dois sacos ligados por um cordão
        _coral_sac(P, "sac", "s0", (0.1, 0.03, H + 0.56), 0.31, 0.44, M)
        _coral_sac(P, "sac_b", "s1", (-0.44, -0.02, H + 0.22), 0.2, 0.27, M, 3, 0.6, 2)
        P.add("sac_b", _vine("cord", [(0.0, 0.0, H + 0.98), (-0.3, 0.0, H + 1.02), (-0.56, -0.01, H + 0.8), (-0.48, -0.02, H + 0.47)], 0.04, 0.03, M["amber"], 6, 3),
              mk.blob("cord_k", 0.06, (-0.3, 0.0, H + 1.02), M["coral_d"], (1, 1, 1), 1))
    else:                     # três sacos em coroa em volta de um miolo aceso
        for i, b in enumerate(SYN_SACS):
            a = math.pi / 2 + math.tau * i / 3
            _coral_sac(P, b, "s%d" % i, (c(a) * 0.3, s(a) * 0.3, H + 0.5 + 0.05 * (i == 0)), 0.25, 0.4, M, 3, a, 3)
        P.add("body", mk.blob("heart", 0.17, (0, 0, H + 0.34), M["amber_l"], (1, 1, 1.2), 2))
        for i in range(3):
            a = -math.pi / 2 + math.tau * i / 3
            P.add("body", _vine("crown%d" % i, [(c(a) * 0.1, s(a) * 0.1, H + 0.3), (c(a) * 0.2, s(a) * 0.2, H + 0.7), (c(a) * 0.12, s(a) * 0.12, H + 1.12)], 0.05, 0.015, M["coral_d"], 5, 2))
    P.finish(arm)
    _syn_clips(arm, cfg)
    _plant(arm)
    return arm


def _syn_clips(arm, cfg):
    C = _Clips(arm)
    H = cfg["h"]
    sacs = SYN_SACS[:cfg["sacs"]]
    sq = lambda d: (1.0, (H + d) / H, 1.0)          # as pernas são filhas do corpo: esticam/encolhem o que ele sobe/desce (pés no chão)

    def pulse(seq, lag=0):            # seq = [(quadro, escala)]; cada saco um pouco depois do outro
        return {b: _sc([(f + (lag * i if 1 < f else 0), v) for f, v in seq]) for i, b in enumerate(sacs)}

    def stand(seq):                   # seq = [(quadro, rot do corpo, desce)] -> corpo + pernas plantadas
        k = {"body": [(f, rot, (0, d, 0)) for f, rot, d in seq]}
        for b, _a, _ph in SYN_LEGS:
            k[b] = [(f, Z0, Z0, sq(d)) for f, _rot, d in seq]
        return k

    idle = stand([(f, r(2 * s((f - 1) / 47 * math.tau), 0, 2 * c((f - 1) / 47 * math.tau)), 0.025 * s((f - 1) / 47 * math.tau * 2)) for f in list(range(1, 48, 4)) + [48]])
    for i, b in enumerate(sacs):
        idle[b] = _pulse(48, 0.09, 4, i * 1.3, 2)
    C.add("idle", 48, idle, loop=True)
    # anda como tripé: uma perna de cada vez
    run = {"body": _loop(18, 1, lambda ph: (r(5 + 2 * s(3 * ph), 0, 3 * s(ph)), (0, 0.02 * s(3 * ph), 0)))}
    for b, a, off in SYN_LEGS:
        run[b] = [(f, r(13 * c(ph + off) * -s(a) + 0, 0, 13 * c(ph + off) * c(a) * 0), (0, 0.09 * max(0.0, s(ph + off)), 0), ONE)
                  for f, ph in ((f, (f - 1) / 17 * math.tau) for f in range(1, 19))]
    for i, b in enumerate(sacs):
        run[b] = _pulse(18, 0.06, 1, i * 1.3, 3)
    C.add("run", 18, run, loop=True)
    C.add("attack", 14, dict(stand([(3, r(-8), 0.03), (5, r(12), -0.03), (8, r(6), -0.01), (13, Z0, 0.0)]), **pulse([(3, 1.2), (5, 0.8), (9, 1.05), (14, 1.0)])), 5)
    C.copy("maul", "attack", 7)
    C.copy("pounce", "attack", 9)
    # cast / cast_ground (10): agacha, os sacos incham um atrás do outro e soltam o pulso
    C.add("cast", 22, dict(stand([(5, r(4), -0.1), (9, r(2), -0.13), (10, r(-6), 0.05), (14, r(-3), 0.02), (21, Z0, 0.0)]), **pulse([(5, 1.2), (9, 1.36), (10, 0.76), (14, 0.94), (21, 1.0)])), 10)
    C.same("cast_ground", "cast")
    C.copy("slam", "cast", 8)
    # shout (7; Pulso do Coro, canal de 3 s): ergue-se nas pernas e os sacos batem em coro
    C.add("shout", 24, dict(stand([(4, r(-4), 0.05), (7, r(-6), 0.08), (12, r(-5), 0.06), (17, r(-6), 0.08), (23, Z0, 0.0)]),
                            **pulse([(4, 1.15), (7, 1.4), (10, 1.1), (13, 1.36), (16, 1.1), (19, 1.3), (24, 1.0)], 1)), 7)
    C.same("roar", "shout")
    C.add("brace", 14, dict(stand([(6, r(4), -0.12), (10, r(3), -0.1), (14, Z0, 0.0)]), **pulse([(6, 0.82), (10, 0.86), (14, 1.0)])), 6)
    C.add("hit", 10, dict(stand([(2, r(-10, 0, 6), -0.04), (5, r(5, 0, -3), 0.0), (9, Z0, 0.0)]), **pulse([(2, 0.75), (5, 1.12), (9, 1.0)])))
    # die: as pernas cedem, o corpo senta no chão e os sacos murcham
    die = stand([(4, r(-8), 0.04), (9, r(8, 0, 6), -H * 0.45), (14, r(14, 0, 10), -H + 0.34), (17, r(12, 0, 10), -H + 0.36), (20, r(14, 0, 10), -H + 0.34)])
    for i, b in enumerate(sacs):
        die[b] = [(4, Z0, Z0, (1.25, 1.2, 1.25)), (8 + i, Z0, Z0, (1.3, 1.25, 1.3)), (11 + i, r(0, 0, 8 - 8 * i), Z0, (1.1, 0.5, 1.1)), (16 + i, r(0, 0, 14 - 14 * i), Z0, (1.15, 0.22, 1.15))]
    C.add("die", 26, die)


# ---------------------------------------------------------------------------
# Tomados: o Boi (peças rígidas) e o Camponês (kit)
# ---------------------------------------------------------------------------
HIDE = (0.55, 0.44, 0.33)
HIDE_D = (0.38, 0.3, 0.23)
HIDE_L = (0.78, 0.7, 0.58)
OX_LEGS = (("leg_fr", 1, -0.36, 0.0), ("leg_fl", -1, -0.36, math.pi), ("leg_br", 1, 0.44, math.pi), ("leg_bl", -1, 0.44, 0.0))
OX_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": _up((0, 0, 0.62), "root"),
    "head": _up((0, -0.5, 0.72), "body"),
    "sac": _up((0, 0.12, 0.92), "body"),
    "tail": _up((0, 0.66, 0.78), "body"),
}
for _b, _sd, _y, _ph in OX_LEGS:
    OX_BONES[_b] = _up((_sd * 0.21, _y, 0.56), "root")


def _coral_tuft(name, base, M, n=4, h=0.28, spread=0.14, seed=0.0, tip="amber"):
    """Tufo de fungo-coral: galhos claros que abrem em leque irregular, com a ponta acesa."""
    base = V(base)
    out = []
    for i in range(n):
        a = seed + math.tau * i / n + 0.4 * s(i * 2.1 + seed)
        hh = h * (0.7 + 0.3 * abs(s(i * 1.7 + seed)))
        q = base + V((c(a) * spread, s(a) * spread, hh))
        out.append(_vine("%s_%d" % (name, i), [base, base + V((c(a) * spread * 0.3, s(a) * spread * 0.3, hh * 0.55)), q], 0.04, 0.026, M["coral"] if i % 2 else M["coral_d"], 5, 2))
        out.append(mk.blob("%s_t%d" % (name, i), 0.04, q, M[tip], (1, 1, 1), 1))
    return out


def taken_ox(cid="mob_taken_ox"):
    arm = mk.lp.make_armature("rig_" + cid, OX_BONES)
    M = _mats(cid, 2)
    hide, hide_d, hide_l = ck.mat("m_%s_hide" % cid, HIDE, 0.9), ck.mat("m_%s_hide_d" % cid, HIDE_D, 0.9), ck.mat("m_%s_hide_l" % cid, HIDE_L, 0.9)
    P = _Parts(cid)
    P.add("body", mk.blob("barrel", 1.0, (0, 0.04, 0.68), hide, (0.35, 0.64, 0.33), 3), mk.blob("hump", 1.0, (0, -0.3, 0.86), hide_d, (0.27, 0.27, 0.22), 2),
          mk.blob("rump", 1.0, (0, 0.46, 0.72), hide, (0.31, 0.3, 0.3), 2), mk.blob("dewlap", 1.0, (0, -0.44, 0.5), hide_l, (0.12, 0.2, 0.16), 2),
          mk.blob("patch", 1.0, (0.24, 0.2, 0.72), hide_l, (0.14, 0.22, 0.2), 2),
          ck.tube("neck", (0, -0.4, 0.74), (0, -0.62, 0.7), 0.2, 0.17, hide, 8))
    # casulos no lombo: gomos de quitina com musgo; as bolsas ficam no osso `sac`
    for k, (x, y, rr) in enumerate(((0.1, 0.02, 0.2), (-0.14, 0.26, 0.17), (0.08, 0.46, 0.15))):
        P.add("body", _plate("cocoon%d" % k, (x, y, 0.92), (rr, rr * 1.15, rr * 1.2), M["chitin_l"] if k % 2 == 0 else M["chitin"], 2, -0.5),
              mk.blob("cmoss%d" % k, 1.0, (x, y, 0.94), M["moss"], (rr * 1.12, rr * 1.25, 0.05), 1))
        P.add("sac", mk.blob("sac%d" % k, rr * 0.62, (x + 0.02, y, 0.95 + rr * 1.05), M["amber"] if k % 2 == 0 else M["amber_l"], (1, 1, 1.1), 2))
    P.add("body", _coral_tuft("shoulder", (-0.2, -0.3, 0.98), M, 4, 0.3, 0.15, 0.4), _coral_tuft("flank", (0.3, -0.1, 0.84), M, 3, 0.2, 0.13, 1.6),
          mk.blob("moss_a", 1.0, (-0.3, 0.1, 0.8), M["moss"], (0.1, 0.2, 0.12), 1), mk.blob("moss_b", 1.0, (0.2, 0.5, 0.92), M["moss_l"], (0.14, 0.12, 0.07), 1))
    # cabeça baixa: um chifre de verdade, o outro virou coral; olhos acesos
    hc = V((0, -0.76, 0.66))
    P.add("head", mk.blob("skull", 1.0, hc, hide, (0.18, 0.25, 0.19), 2), mk.blob("muzzle", 1.0, hc + V((0, -0.22, -0.09)), hide_l, (0.135, 0.13, 0.115), 2),
          mk.blob("poll", 1.0, hc + V((0, 0.02, 0.16)), hide_d, (0.16, 0.12, 0.07), 1),
          ck.ball("nose0", 0.022, hc + V((0.05, -0.345, -0.07)), M["ink"]), ck.ball("nose1", 0.022, hc + V((-0.05, -0.345, -0.07)), M["ink"]),
          mk.blob("eye_r", 0.04, hc + V((0.15, -0.14, 0.05)), M["amber_l"], (0.6, 1, 1), 1), mk.blob("eye_l", 0.04, hc + V((-0.15, -0.14, 0.05)), M["amber_l"], (0.6, 1, 1), 1),
          _vine("horn", [hc + V((0.14, 0.02, 0.14)), hc + V((0.34, 0.0, 0.2)), hc + V((0.42, -0.12, 0.36))], 0.055, 0.012, M["tooth"], 6, 3),
          ck.tube("stump", hc + V((-0.14, 0.02, 0.14)), hc + V((-0.26, 0.01, 0.19)), 0.055, 0.05, M["tooth"], 6),
          _coral_tuft("hornc", hc + V((-0.25, 0.01, 0.18)), M, 4, 0.26, 0.13, 2.2),
          _flat(ck.blade("ear_r", hc + V((0.16, 0.08, 0.06)), hc + V((0.36, 0.14, 0.0)), 0.12, 0.03, hide_d, (0, 1, 0), 0.5)),
          _flat(ck.blade("ear_l", hc + V((-0.16, 0.08, 0.06)), hc + V((-0.36, 0.14, 0.0)), 0.12, 0.03, hide_d, (0, 1, 0), 0.5)))
    for b, sd, y, _ph in OX_LEGS:
        top, knee, hoof = V((sd * 0.21, y, 0.58)), V((sd * 0.23, y + (0.02 if y < 0 else 0.06), 0.32)), V((sd * 0.23, y, 0.09))
        P.add(b, ck.tube(b + "a", top, knee, 0.115, 0.08, hide, 7), ck.tube(b + "b", knee, hoof, 0.075, 0.065, hide_d, 7),
              mk.blob(b + "h", 1.0, hoof + V((0, -0.02, -0.035)), M["ink"], (0.085, 0.1, 0.06), 1))
    P.add("leg_bl", mk.blob("leg_moss", 0.07, (-0.24, 0.5, 0.34), M["moss"], (1, 1, 1.2), 1))
    P.add("tail", ck.tube("tail", (0, 0.68, 0.8), (0, 0.76, 0.42), 0.035, 0.02, hide_d, 5), _vine("tailroot", [(0, 0.76, 0.42), (0.03, 0.8, 0.26), (-0.02, 0.84, 0.12)], 0.03, 0.01, M["root"], 5, 2))
    P.finish(arm)
    _ox_clips(arm)
    _plant(arm)
    return arm


def _ox_clips(arm):
    C = _Clips(arm)
    trot = lambda n, amp, lift: {b: _loop(n, 1, lambda ph, off=off: (r(amp * c(ph + off)), (0, lift * max(0.0, s(ph + off)), 0))) for b, _sd, _y, off in OX_LEGS}
    legs = lambda seq: {b: [(f, r(fa if y < 0 else ba), (0, up, 0)) for f, fa, ba, up in seq] for b, _sd, y, _off in OX_LEGS}
    C.add("idle", 56, {
        "body": _loop(56, 4, lambda ph: (r(1.2 * s(ph)), (0, 0.01 * s(ph), 0))),
        "head": _loop(56, 4, lambda ph: (r(10 + 5 * s(ph), 6 * s(2 * ph + 0.4), 5 * s(ph + 1.0)), Z0)),
        "tail": _loop(56, 4, lambda ph: (r(0, 0, 14 * s(2 * ph)), Z0)), "sac": _pulse(56, 0.08, 4, 0.0, 2)}, loop=True)
    C.add("run", 14, dict(trot(14, 26, 0.09), **{
        "body": _loop(14, 1, lambda ph: (r(3 * s(2 * ph), 0, 2 * s(ph)), (0, 0.03 * abs(s(ph)), 0))),
        "head": _loop(14, 1, lambda ph: (r(14 + 5 * s(2 * ph + 1.0)), Z0)),
        "tail": _loop(14, 1, lambda ph: (r(-20 + 8 * s(2 * ph), 0, 10 * s(ph)), Z0)), "sac": _pulse(14, 0.05, 1, 0.0, 2)}), loop=True)
    # attack (5): recua a cabeça e chifra de baixo para cima
    C.add("attack", 15, dict({
        "body": [(3, r(4), (0, -0.02, -0.1)), (5, r(-5), (0, 0.02, 0.2)), (8, r(-3), (0, 0.01, 0.12)), (14, Z0, Z0)],
        "head": [(3, r(34), Z0), (5, r(-26, 0, 12), Z0), (8, r(-14, 0, 6), Z0), (14, r(8), Z0)],
        "tail": [(3, r(-20), Z0), (5, r(-50), Z0), (12, Z0, Z0)], "sac": _sc([(3, 1.12), (5, 0.9), (9, 1.05), (14, 1.0)])},
        **legs([(3, 6, 4, 0.0), (5, -10, -12, 0.0), (9, -5, -6, 0.0), (14, 0, 0, 0.0)])), 5)
    C.copy("maul", "attack", 7)

    def charge(i, end):               # escarva, baixa a cabeça e arranca de chifre na frente
        return dict({
            "body": [(max(2, i - 3), r(6), (0, -0.04, -0.12)), (i, r(8), (0, -0.02, 0.2)), (i + 3, r(-6), (0, 0.06, 0.3)), (i + 6, r(8), (0, -0.02, 0.26)), (i + 10, r(2), (0, 0, 0.08)), (end - 1, Z0, Z0)],
            "head": [(max(2, i - 3), r(30), Z0), (i, r(42), Z0), (i + 6, r(40), Z0), (i + 10, r(-10), Z0), (end - 1, r(8), Z0)],
            "tail": [(i, r(-60), Z0), (i + 8, r(-50), Z0), (end - 1, Z0, Z0)], "sac": _sc([(i, 0.85), (i + 3, 1.15), (i + 6, 0.9), (end - 1, 1.0)])},
            **legs([(max(2, i - 3), 8, 6, 0.0), (i, -26, 22, 0.02), (i + 3, 30, -30, 0.05), (i + 6, -24, 22, 0.02), (i + 10, -6, -4, 0.0), (end - 1, 0, 0, 0.0)]))

    C.add("atk_charge", 20, charge(5, 20), 5)
    C.add("atk_leap", 27, charge(12, 27), 12)
    C.add("pounce", 24, charge(9, 24), 9)
    C.add("slam", 23, charge(8, 23), 8)
    C.add("roar", 18, {
        "body": [(4, r(-5), (0, 0.02, -0.04)), (7, r(-7), (0, 0.03, -0.04)), (12, r(-4), Z0), (17, Z0, Z0)],
        "head": [(4, r(-20), Z0), (7, r(-32, 8), Z0), (9, r(-30, -8), Z0), (11, r(-30, 6), Z0), (14, r(-6), Z0), (17, r(8), Z0)],
        "tail": [(7, r(-40), Z0), (14, Z0, Z0)], "sac": _sc([(4, 1.1), (7, 1.3), (12, 1.1), (17, 1.0)])}, 7)
    C.add("brace", 14, dict({"body": [(6, r(5), (0, -0.05, -0.04)), (10, r(4), (0, -0.04, -0.03))], "head": [(6, r(32), Z0), (10, r(28), Z0)],
                             "sac": _sc([(6, 0.85), (10, 0.9), (14, 1.0)])}, **legs([(6, 8, -6, 0.0), (10, 6, -5, 0.0), (14, 0, 0, 0.0)])), 6)
    C.add("hit", 10, {"body": [(2, r(-5, 0, 5), (0, 0.02, -0.08)), (5, r(2, 0, -2), (0, 0, -0.02)), (9, Z0, Z0)],
                      "head": [(2, r(-16, 0, 10), Z0), (6, r(12), Z0)], "tail": [(2, r(-40), Z0), (8, Z0, Z0)], "sac": _sc([(2, 0.8), (5, 1.1), (9, 1.0)])})
    # die: os joelhos cedem e o boi tomba de lado
    C.add("die", 26, dict({
        "root": [(5, r(4), Z0), (10, r(0, 0, 18), (0, -0.06, 0)), (15, r(0, 0, 80), Z0), (17, r(0, 0, 74), Z0), (19, r(0, 0, 80), Z0)],
        "body": [(5, r(6), (0, -0.05, 0)), (10, r(2), Z0)], "head": [(5, r(26), Z0), (10, r(-10), Z0), (15, r(14, 0, -18), Z0), (19, r(10, 0, -14), Z0)],
        "tail": [(10, r(-30), Z0), (16, r(10), Z0)], "sac": _sc([(5, 1.25), (9, 1.3), (12, 0.3), (15, 0.12)])},
        **legs([(5, 14, -10, 0.0), (10, -10, 12, 0.0), (15, 24, -20, 0.0), (19, 18, -14, 0.0)])))


def taken_farmer_parts(cid):
    def add(base, mats):
        rig, b = base["rig"], base["b"]
        hc, hr = V(base["head_c"]), b["head"]
        zc, back, sw = ck.Z["chest"], b["chest"] * b["depth"], b["chest"]
        M = _mats(cid, 1)
        straw = ck.mat("m_%s_straw" % cid, (0.87, 0.74, 0.42), 0.9)
        straw_d = ck.mat("m_%s_straw_d" % cid, (0.62, 0.5, 0.28), 0.9)
        head, chest = [], []
        # chapéu de palha de aba larga (é o que a câmera alta vê), furado pelo fungo de um lado
        top = hc + V((0, 0.02, hr * 0.42))
        head.append(_flat(_dome(cid + "_brim", top, (hr * 1.38, hr * 1.38, hr * 0.16), straw, 2, -0.4)))
        head.append(_dome(cid + "_crown", top + V((0, 0, hr * 0.05)), (hr * 0.95, hr * 0.95, hr * 0.62), straw, 2, 0.0))
        head.append(ck.tube(cid + "_band", top + V((0, 0, hr * 0.1)), top + V((0, 0, hr * 0.24)), hr * 0.93, hr * 0.88, straw_d, 12))
        head += _coral_tuft(cid + "_hatc", top + V((hr * 1.0, hr * 0.3, hr * 0.02)), M, 4, hr * 0.9, hr * 0.42, 0.7)
        head.append(mk.blob(cid + "_hatmoss", 1.0, top + V((-hr * 0.9, -hr * 0.6, hr * 0.1)), M["moss"], (hr * 0.4, hr * 0.34, hr * 0.1), 1))
        # ombros: fungo-coral saindo dos dois lados (o esquerdo maior), bolsa nas costas, musgo no peito
        chest += _coral_tuft(cid + "_shl", (-(sw + 0.05), 0.0, zc + 0.14), M, 5, 0.34, 0.17, 0.2)
        chest += _coral_tuft(cid + "_shr", (sw + 0.04, 0.03, zc + 0.13), M, 3, 0.22, 0.12, 1.9)
        chest.append(mk.blob(cid + "_sac", 0.15, (0.03, back + 0.1, zc + 0.03), M["amber"], (1, 0.85, 1.15), 2))
        chest.append(mk.blob(cid + "_sac2", 0.08, (-0.12, back + 0.09, zc - 0.12), M["amber_l"], (1, 0.85, 1.1), 1))
        chest.append(_plate(cid + "_scab", (0.03, back + 0.05, zc + 0.02), (0.2, 0.1, 0.24), M["chitin"], 1, -0.9))
        chest.append(mk.blob(cid + "_moss", 1.0, (-0.08, -back - 0.02, zc + 0.02), M["moss"], (0.12, 0.05, 0.1), 1))
        for o in head:
            ck.skin_rigid(o, rig, "head")
        for o in chest:
            ck.skin_rigid(o, rig, "chest")
    return add


def taken_farmer(cid="mob_taken_farmer"):
    return mk.humanoid(cid, "leather", (0.63, 0.53, 0.35), "scythe", skin=(0.66, 0.71, 0.56), eye=AMBER_L[1], hide_hair=True, head="none",
                       extra=taken_farmer_parts(cid), keep=("atk_sweep",))


BUILDERS = {
    "mob_gnawer": lambda: gnawer("mob_gnawer", 1),
    "mob_gnawer_b2": lambda: gnawer("mob_gnawer_b2", 2),
    "mob_gnawer_b3": lambda: gnawer("mob_gnawer_b3", 3),
    "mob_leaper": lambda: leaper("mob_leaper", 1),
    "mob_leaper_b2": lambda: leaper("mob_leaper_b2", 2),
    "mob_leaper_b3": lambda: leaper("mob_leaper_b3", 3),
    "mob_sporecaster": lambda: sporecaster("mob_sporecaster", 1),
    "mob_sporecaster_b2": lambda: sporecaster("mob_sporecaster_b2", 2),
    "mob_sporecaster_b3": lambda: sporecaster("mob_sporecaster_b3", 3),
    "mob_carapace": lambda: carapace("mob_carapace", 1),
    "mob_carapace_b2": lambda: carapace("mob_carapace_b2", 2),
    "mob_carapace_b3": lambda: carapace("mob_carapace_b3", 3),
    "mob_root_maw": lambda: root_maw("mob_root_maw", 1),
    "mob_root_maw_b2": lambda: root_maw("mob_root_maw_b2", 2),
    "mob_root_maw_b3": lambda: root_maw("mob_root_maw_b3", 3),
    "mob_hive_node": lambda: hive_node(),
    "mob_synapse": lambda: synapse("mob_synapse", "base"),
    "mob_synapse_link": lambda: synapse("mob_synapse_link", "link"),
    "mob_grand_synapse": lambda: synapse("mob_grand_synapse", "grand"),
    "mob_taken_ox": lambda: taken_ox(),
    "mob_taken_farmer": lambda: taken_farmer(),
}
HUMANOIDS = {"mob_taken_farmer"}
