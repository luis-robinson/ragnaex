"""Poses dos clipes da onda 2 da auditoria de golpes (production/qa/anim-audit-2026-12-05.md):
atk_bow, atk_shoot_multi, atk_bow_charge (Ranger; substituem os do kit), atk_axe_a/b (machadadas alternadas, novos),
atk_sweep_2h (varrida de duas mãos, novo) e atk_2h (golpe de cima de duas mãos; substitui o do kit nas classes que o usam).

    blender -b --factory-startup --python tools/blender/wave2_clips_solve.py                 (resolve e grava wave2_clips_data.py)
    blender -b --factory-startup --python tools/blender/wave2_clips_solve.py -- --dry        (só o relatório)
    ... -- [--dry] --shots=<pasta ABSOLUTA> [--clips=a,b] [--step=1] [--sex=male]   (folha por clipe: câmera do jogo 52° de frente
                                                                 e de costas, lado, frente; impacto com fundo amarelo)

O desenho de cada chave fica AQUI (CLIPS), com o mesmo vocabulário do archetype_clips_solve.py (K, A, T): tronco e quadril
à mão; mãos por ALVO (posição + direção da arma), resolvidas por FK no rig do kit. O que este arquivo tem a mais:
  - arma na mão ESQUERDA com direção (arco: a barriga aponta para o alvo e as pontas ficam inclinadas; machado da esquerda);
  - `lead` vale para qualquer arma (fio do machado na frente do golpe);
  - flecha: chave com arrow=True resolve o osso arrow.R apontando da mão da corda para o arco (chibi_kit.add_arrow_bone).
O resultado vai para wave2_clips_data.py, lido por chibi_kit.animate_wave2. Mudou uma chave: rode de novo, refaça os kits das
classes de chibi_kit.W2_CLASSES e `--import`.

REGRA DA CÂMERA (auditoria §0): a 24 m / 52° o boneco tem ~70 px e a cabeça cobre o que fica na altura do peito. Cada pose
daqui é desenhada para a silhueta vista de cima: a arma sai do disco da cabeça (braço esticado para fora ou para a frente),
o quadril anda 0,12-0,18 m no impacto e o acompanhamento continua para o outro lado em vez de voltar.

Convenções: personagem olha para -Y, direita dele = -X. Tronco: `yaw` + = vira para a ESQUERDA dele.
Impactos (chibi_kit.IMPACT / W2_IMPACT = EntityView.IMPACT_FRAME): não mudam nos clipes que já existiam.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import chibi_kit as ck
import archetype_clips_solve as ac
from archetype_clips_solve import K, T, az, fk, climb, seg_dist, near, target, solve_legs, TRUNK, HEAD_C, HEAD_R

ARGS = ac.ARGS
arg = ac.arg
R = ck.READY
V = Vector

# armas: (eixo no repouso, alcance a partir da mão, eixo do fio/da frente no repouso)
FWD = V((0, -0.55, 0.83)).normalized()
EDGE = -FWD.cross(V((1, 0, 0))).normalized()          # fio do machado (axe_kit.build: a lâmina aponta para a frente)
WPN = {"axe": (FWD, 0.6, EDGE), "axe2h": (FWD, 1.05, EDGE), "sword2h": (FWD, 1.2, None),
       "bow": (V((0, -1, 0)), 0.2, V((0, 0, 1)))}       # arco: eixo = barriga (para o alvo), "fio" = ponta de cima
BOW_BELLY = 0.1                                        # o meio do arco fica 10 cm à frente da mão (kit_weapon "bow")


def A(space, pos, dir=None, bend=(-125, -4), elbow=None, hand=None, grip=None, lead=None):
    return ac.A(space, pos, dir, bend, elbow, hand, grip, lead)


def KA(f, *a, arrow=False, **kw):
    k = K(f, *a, **kw)
    k["arrow"] = arrow
    return k


WIDE, LUNGE, LUNGE_L, SINK = ac.WIDE, ac.LUNGE, ac.LUNGE_L, ac.SINK
DEEP_R = {"thigh.R": (-56, 0, 0), "shin.R": (62, 0, 0), "thigh.L": (38, 0, 0), "shin.L": (30, 0, 0)}       # passo fundo, pé direito
DEEP_L = {"thigh.L": (-56, 0, 0), "shin.L": (62, 0, 0), "thigh.R": (38, 0, 0), "shin.R": (30, 0, 0)}
BACK_R = {"thigh.R": (12, 0, 0), "shin.R": (18, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (20, 0, 0)}       # peso no pé de trás (direito)
BACK_L = {"thigh.L": (12, 0, 0), "shin.L": (18, 0, 0), "thigh.R": (-16, 0, 0), "shin.R": (20, 0, 0)}

# ---------------------------------------------------------------------------
# ARCO. Corpo de lado (ombro ESQUERDO para o alvo: o tronco vira para a DIREITA, parte no quadril para o _tame não comer),
# braço do arco esticado para o alvo na altura do ombro, arco inclinado ~35° (de cima um arco em pé é um risco; inclinado é
# uma curva), cotovelo da corda para trás e para fora na altura do ombro, e ao soltar a mão da corda voa para trás: os dois
# braços ficam esticados numa linha só (a pose que o jogador vê, porque o jogo encolhe o preparo).
# ---------------------------------------------------------------------------
AIM = az(0, 2)
CANT = V((-0.78, 0, 0.62))                # ponta de cima do arco: inclinada para a direita dele
F_BOW = ((-0.13, 0.12, 0.07), (0.1, -0.15, 0.07))        # pés: esquerdo na frente


def bow_body(turn, lean=0.0, head=None, hy=None, root=0.0):
    """turn = quanto o corpo vira para a direita (graus, 0-75): 40% no quadril, o resto em spine/chest (até os 40 do _tame)."""
    hy = -turn * 0.42 if hy is None else hy
    rest = -turn - hy
    hd = (-2 - lean * 0.5, turn * 0.72, 0) if head is None else head
    return T((2 + lean, rest * 0.72), (lean * 0.4, rest * 0.28), hd, root=root, hy=hy)


def bow_arm(reach=0.36, drop=0.0, out=0.02, cant=CANT, aim=AIM):
    """Braço do arco: mão a `reach` do ombro esquerdo na direção do alvo (eixos do corpo todo, não do peito)."""
    return A("sw", (out, -reach, drop), aim, bend=(-40, -2), lead=cant)


def bow_keys(charge=False, multi=False):
    """As chaves comuns: (nock, aim, draw, release, follow)."""
    nock = dict(trunk=bow_body(34, 2), hips=(0, -0.02, -0.01),
                L=bow_arm(0.26, -0.14, 0.05, V((-0.3, 0, 0.95))),
                R=A("sw", (-0.1, 0.13, -0.3), elbow=(-1, 0.4, 0.2)), feet=F_BOW)        # mão da corda na aljava do quadril, para trás
    aim = dict(trunk=bow_body(62, 0), hips=(0, -0.03, -0.01), L=bow_arm(0.35, -0.02),
               R=A("w", (0.0, -0.3, 0.86), elbow=(-0.8, 0.5, 0.3)), feet=F_BOW)          # mão na corda, logo atrás do arco
    draw = dict(trunk=bow_body(72, -5), hips=(0, -0.05, -0.04), L=bow_arm(0.36, 0.01),
                R=A("s", (0.1, -0.1, 0.03), bend=(-140, -60), elbow=(-0.5, 1, 0.45)), feet=F_BOW)       # mão no ombro/queixo, cotovelo para trás
    rel = dict(trunk=bow_body(74, -9), hips=(0, -0.03, -0.07), L=bow_arm(0.37, -0.05, cant=V((-0.45, 0, 0.9)), aim=az(0, -8)),
               R=A("sw", (-0.1, 0.27, 0.07), bend=(-40, -2), elbow=(-0.6, 0.6, -0.4)), feet=F_BOW)       # a mão voa para trás, aberta
    follow = dict(trunk=bow_body(76, -7), hips=(0, -0.03, -0.06), L=bow_arm(0.37, -0.07, cant=V((-0.38, 0, 0.93)), aim=az(0, -12)),
                  R=A("sw", (-0.12, 0.32, 0.0), bend=(-25, -2), elbow=(-0.6, 0.6, -0.4)), feet=F_BOW)
    return nock, aim, draw, rel, follow


def _bow_clips():
    nock, aim, draw, rel, follow = bow_keys()
    hold = dict(follow, trunk=bow_body(74, -4), hips=(0, -0.03, -0.05))
    # desarma: o arco desce inclinado pela frente (chave escrita: misturar ângulos com a guarda rodava o arco deitado)
    lower = dict(trunk=bow_body(30, 0), hips=(0, -0.01, -0.02), L=bow_arm(0.25, -0.2, 0.06, V((-0.3, 0, 0.95)), aim=az(0, -25)),
                 R=A("sw", (-0.05, -0.14, -0.22)), feet=F_BOW)
    out = {}
    # tiro básico e de skill: encaixa (3), mira (5), puxa até o fim (7), SOLTA (8 = impacto), segura os braços abertos (10-12)
    out["atk_bow"] = ("bow", 16, [
        K(1, raw=R),
        KA(3, arrow=True, **nock),
        KA(5, arrow=True, **aim),
        KA(7, arrow=True, **draw),
        KA(8, **rel),
        KA(10, **follow),
        KA(12, **hold),
        KA(14, **lower),
        K(16, raw=R),
    ])
    # leque: puxa mirando para a esquerda e solta varrendo o corpo TODO (root) para a direita: 50° de varrida que o _tame não come
    def rt(d, r):
        t = dict(d["trunk"])
        t["root"] = (0, r, 0)
        return dict(d, trunk=t)
    out["atk_shoot_multi"] = ("bow", 18, [
        K(1, raw=R),
        KA(4, arrow=True, **rt(aim, 14)),
        KA(7, arrow=True, **rt(draw, 26)),
        KA(8, **rt(rel, 20)),
        KA(10, **rt(follow, -6)),
        KA(12, **rt(hold, -26)),
        KA(15, **lower),
        K(18, raw=R),
    ])
    # tiro carregado: base funda, puxa até o fim e SEGURA arqueando para trás com o arco apontado para o alto; ao soltar (12) o
    # arco cai para a linha do alvo e o corpo salta para trás
    f_deep = ((-0.15, 0.2, 0.07), (0.11, -0.2, 0.07))
    full = dict(draw, trunk=bow_body(74, -9), hips=(0, -0.13, -0.08), feet=f_deep, L=bow_arm(0.36, 0.08, aim=az(0, 16)))
    strain = dict(draw, trunk=bow_body(76, -12), hips=(0, -0.15, -0.11), feet=f_deep, L=bow_arm(0.36, 0.11, aim=az(0, 22)),
                  R=A("s", (0.07, -0.06, 0.03), bend=(-145, -60), elbow=(-0.5, 1, 0.45)))
    loose = dict(rel, trunk=bow_body(74, -2), hips=(0, -0.1, -0.05), feet=f_deep)
    kick = dict(follow, trunk=bow_body(76, -10), hips=(0, 0.02, -0.15), feet=((-0.15, 0.24, 0.07), (0.11, -0.12, 0.09)),
                L=bow_arm(0.37, 0.06, cant=V((-0.3, 0, 0.95)), aim=az(0, 14)))
    rest = dict(follow, trunk=bow_body(70, -3), hips=(0, -0.03, -0.09), feet=((-0.14, 0.2, 0.07), (0.1, -0.12, 0.07)))
    out["atk_bow_charge"] = ("bow", 24, [
        K(1, raw=R),
        KA(3, arrow=True, **nock),
        KA(5, arrow=True, **aim),
        KA(8, arrow=True, **full),
        KA(10, arrow=True, **strain),
        KA(11, arrow=True, **full),
        KA(12, **loose),
        KA(14, **kick),
        KA(17, **rest),
        KA(20, **lower),
        K(24, raw=R),
    ])
    return out


# ---------------------------------------------------------------------------
# MACHADADA (um machado por mão; a = direita, b = esquerda, espelho). Golpe de cima em diagonal: o machado sobe para trás e
# para FORA do ombro (a cabeça dele aparece por cima e por fora do elmo), desce com o braço esticado até a cintura à frente
# (fora do contorno do corpo) com o corpo indo junto, e continua até o quadril do outro lado. O machado da outra mão fica em
# guarda baixa à frente, recua no golpe (contrapeso) e já sobe no acompanhamento: a e b emendam.
# ---------------------------------------------------------------------------
def _axe_keys():
    return [
        K(1, raw=R),
        # 3 = preparo: braço alto e para trás, tronco torcido para a direita, peso atrás
        K(3, T((-4, -26), (-2, -10), (-4, 26), hy=-10), (0.0, -0.03, -0.05),
          A("sw", (-0.2, 0.12, 0.3), (-0.45, 0.62, 0.64), elbow=(-1, 0.3, 0.1), lead=(-0.2, 0.5, -0.8)),
          A("sw", (0.12, -0.24, -0.12), az(-28, 22)), legs=BACK_R),
        # 4 = borrão: braço a 45° à frente, a cabeça do machado na frente
        K(4, T((6, -6), (2, -2), (-4, 6), hy=-2), (0, -0.03, 0.05),
          A("sw", (-0.1, -0.2, 0.26), az(8, 48), lead=az(0, -40)),
          A("sw", (0.15, -0.1, -0.16), az(-40, 24)), legs=LUNGE),
        # 5 = IMPACTO: braço esticado para baixo e para a frente, machado passando do contorno do corpo, passo fundo
        K(5, T((20, 20), (6, 8), (-10, -20), hy=8), (0.02, -0.07, 0.17),
          A("sw", (0.03, -0.33, -0.1), az(-10, -24), bend=(-40, -2), lead=az(-10, -80)),
          A("sw", (0.17, 0.1, -0.2), az(-70, 10)), legs=DEEP_R),
        # 7 = acompanhamento: o machado vai até o quadril esquerdo, o tronco segue girando; a outra mão já sobe
        K(7, T((22, 30), (6, 10), (-10, -28), hy=12), (0.03, -0.08, 0.18),
          A("sw", (0.2, -0.22, -0.24), az(-64, -24), lead=az(-110, -30)),
          A("sw", (0.2, 0.12, 0.02), (0.4, 0.5, 0.6)), legs=DEEP_R),
        # 9 = recolhe: o machado volta pela frente (sem abrir o braço), a outra mão fica armada no alto
        K(9, T((10, 12), (2, 4), (-6, -10), hy=4), (0.01, -0.03, 0.08),
          A("sw", (0.1, -0.22, -0.15), az(-25, 22)), A("sw", (0.16, -0.02, 0.0), (0.2, 0.2, 0.9)), legs=LUNGE),
        K(12, raw=R),
    ]


def mirror_spec(a):
    if not (isinstance(a, dict) and "space" in a):
        return a
    m = dict(a)
    for k in ("pos", "dir", "lead"):
        if m[k] is not None:
            m[k] = V((-m[k].x, m[k].y, m[k].z))
    if m["elbow"]:
        m["elbow"] = (-m["elbow"][0], m["elbow"][1], m["elbow"][2])
    return m


def mirror_keys(keys):
    out = []
    for k in keys:
        m = dict(k)
        if k["trunk"]:
            m["trunk"] = {b: (r[0], -r[1], -r[2]) for b, r in k["trunk"].items()}
        m["hips"] = (-k["hips"][0], k["hips"][1], k["hips"][2])
        m["R"], m["L"] = mirror_spec(k["L"]), mirror_spec(k["R"])
        if k["legs"]:
            m["legs"] = ck._mirror(k["legs"])
        if k["feet"]:
            m["feet"] = tuple((-f[0],) + tuple(f[1:]) for f in (k["feet"][1], k["feet"][0]))
        out.append(m)
    return out


# ---------------------------------------------------------------------------
# DUAS MÃOS. As duas mãos no cabo (esquerda abaixo da direita), como na sequência do Cruzado.
# ---------------------------------------------------------------------------
GRIP = A("w", (0, 0, 0), grip=-0.14)


def _two_hand_clips():
    out = {}
    # varrida horizontal da direita para a esquerda: a arma DEITADA, a cabeça dela para fora na altura do ombro no preparo
    # (0,6-0,8 m do corpo: livra o disco da cabeça), passa pela frente no impacto e continua até o lado esquerdo
    out["atk_sweep_2h"] = ("axe2h", 22, [
        K(1, raw=R),
        K(3, T((2, -22), (0, -8), (-4, 20), hy=-8), (0, -0.02, -0.02), A("s", (0.02, -0.2, 0.02), az(70, 30), lead=az(160, 0)), GRIP, legs=WIDE),
        K(5, T((2, -30), (0, -10), (-4, 30), hy=-16), (-0.02, -0.03, -0.06), A("s", (-0.06, -0.14, 0.03), az(128, 8), lead=az(40, 0)), GRIP, legs=BACK_R),
        K(7, T((8, -8), (2, -2), (-6, 8), hy=-4), (0, -0.05, 0.03), A("s", (0.06, -0.27, -0.03), az(58, 0), lead=az(-32, 0)), GRIP, legs=LUNGE),
        K(8, T((12, 16), (4, 6), (-8, -16), hy=6), (0.02, -0.08, 0.13), A("s", (0.13, -0.3, -0.07), az(2, -6), lead=az(-88, 0)), GRIP, legs=DEEP_R),
        K(10, T((14, 28), (4, 10), (-8, -26), hy=12), (0.03, -0.08, 0.14), A("s", (0.2, -0.27, -0.08), az(-62, -4), lead=az(-152, 0)), GRIP, legs=DEEP_R),
        K(12, T((12, 30), (4, 10), (-8, -28), hy=16), (0.03, -0.07, 0.13), A("s", (0.25, -0.2, -0.06), az(-112, 2), lead=az(158, 0)), GRIP, legs=DEEP_R),
        K(17, blend=0.6, hips=(0.01, -0.03, 0.05)),
        K(22, raw=R),
    ])
    # golpe de cima: recolhe a arma por cima do ombro direito apontando para trás e para FORA (4), sobe ao alto (7), desce
    # inteiro em dois quadros (9 = borrão) até a horizontal na cintura com o corpo indo junto (10 = impacto, igual), e
    # CONTINUA até o quadril esquerdo com a ponta perto do chão (12) em vez de segurar a pose e subir de volta
    out["atk_2h"] = ("sword2h", 20, [
        K(1, raw=R),
        K(4, T((-8, -22), (-4, -8), (-4, 22), hy=-6), (0, -0.01, -0.05), A("s", (-0.02, -0.14, 0.12), (-0.62, 0.55, 0.56)), GRIP, legs=BACK_R),
        K(7, T((-12, -8), (-2, -2), (-8, 8), hy=-2), (0, 0.04, -0.03), A("s", (0.09, -0.24, 0.2), (-0.14, 0.3, 0.94)), GRIP,
          legs=dict(BACK_R, **{"foot.R": (14, 0, 0), "foot.L": (14, 0, 0)})),
        K(9, T((8, 2), (2, 0), (-4, -2)), (0, -0.02, 0.08), A("s", (0.12, -0.28, 0.14), az(3, 62)), GRIP, legs=LUNGE),
        K(10, T((20, 6), (6, 2), (-10, -6), hy=2), (0, -0.06, 0.16), A("s", (0.15, -0.32, -0.1), az(2, -8), bend=(-40, -2)), GRIP, legs=DEEP_R),
        K(12, T((22, 16), (4, 6), (-10, -14), hy=6), (0.02, -0.08, 0.17), A("s", (0.22, -0.26, -0.17), az(-42, -15)), GRIP, legs=DEEP_R),
        K(15, blend=0.5, hips=(0.01, -0.06, 0.08)),
        K(20, raw=R),
    ])
    return out


def build_clips():
    out = {}
    out.update(_bow_clips())
    ak = _axe_keys()
    out["atk_axe_a"] = ("axe", 12, ak)
    out["atk_axe_b"] = ("axe", 12, mirror_keys(ak))
    out.update(_two_hand_clips())
    return out


CLIPS = build_clips()
# o que cada clipe mostra na folha de revisão: (malhas wpn_* visíveis)
SHOW = {"atk_bow": ("wpn_main_bow",), "atk_shoot_multi": ("wpn_main_bow",), "atk_bow_charge": ("wpn_main_bow",),
        "atk_axe_a": ("wpn_main_axe", "wpn_off_axe"), "atk_axe_b": ("wpn_main_axe", "wpn_off_axe"),
        "atk_sweep_2h": ("wpn_main_axe2h",), "atk_2h": ("wpn_main_sword2h",)}
SEEDS_R = ac.SEEDS_R
HAND_SEEDS = ac.HAND_SEEDS + [(90, 30, 0), (0, 90, 0), (0, -90, 0), (180, 0, 0), (-90, 0, 0)]


def setup(sex):
    ck.clear()
    base = ck.build_base("base", sex, 0.0, ck.KIT_HAIR, "hair")
    ck.add_arrow_bone(base)
    B = base["rig"].data.bones
    S = {"B": B, "REST": {b.name: b.matrix_local.copy() for b in B}, "PAR": {b.name: (b.parent.name if b.parent else None) for b in B},
         "ORDER": [b.name for b in B], "g.R": ck.hand_center(base, ".R"), "g.L": ck.hand_center(base, ".L"), "base": base}
    S["RINV"] = {k: m.inverted() for k, m in S["REST"].items()}
    return S


def msign(side, e):
    return tuple(e) if side == ".R" else (e[0], -e[1], -e[2])


def solve_arm(S, pose, hips, side, spec, seed, wpn, weapon=None):
    """Resolve upper_arm/forearm (+ a mão quando a chave dá a direção da arma dessa mão). wpn = (eixo, alcance, eixo do fio)."""
    chain = TRUNK + ("upper_arm" + side, "forearm" + side, "hand" + side)
    M0 = fk(S, pose, hips, TRUNK)
    rootR = (M0["root"] @ S["RINV"]["root"]).to_3x3()
    if spec["grip"] is not None and weapon is not None:
        tpos = weapon[0] + weapon[1] * spec["grip"]
    else:
        tpos = target(S, M0, side, spec)
    head_c = (M0["head"] @ S["RINV"]["head"]) @ HEAD_C
    tdir = None if spec["dir"] is None else (rootR @ spec["dir"]).normalized()
    lead = None if spec["lead"] is None else (rootR @ spec["lead"]).normalized()
    sx = 1.0 if side == ".L" else -1.0
    hint = rootR @ (V(spec["elbow"]) if spec["elbow"] else V((sx * 0.6, 0.35, -1.0))).normalized()
    lo, hi = spec["bend"]
    g0 = S["g" + side]
    axis, reach, edge = wpn if wpn else (FWD, 0.5, None)
    use_hand = tdir is not None
    n = 7 if use_hand else 4

    def parts(v):
        p = dict(pose)
        p["upper_arm" + side], p["forearm" + side] = tuple(v[0:3]), (v[3], 0, 0)
        if use_hand:
            p["hand" + side] = tuple(v[4:7])
        Mg = fk(S, p, hips, chain)
        D = Mg["hand" + side] @ S["RINV"]["hand" + side]
        return Mg, D @ g0, D.to_3x3()

    def raw(v):
        Mg, g, R3 = parts(v)
        c = 40 * (g - tpos).length_squared + (0 if lo <= v[3] <= hi else 1 + 0.01 * min(abs(v[3] - lo), abs(v[3] - hi)))
        c += 8 * max(0.0, HEAD_R - 0.04 - (g - head_c).length) ** 2
        if use_hand:
            u = R3 @ axis
            c += 2.5 * (1 - u.dot(tdir))
            if reach > 0.3:
                c += 6 * max(0.0, HEAD_R - seg_dist(g, g + u * reach, head_c)) ** 2
            if lead is not None and edge is not None:
                c += 0.6 * (1 - (R3 @ edge).dot(lead))
        sh_p, el = Mg["upper_arm" + side].to_translation(), Mg["forearm" + side].to_translation()
        mid = (sh_p + g) * 0.5
        d = el - mid
        if d.length > 1e-4:
            c += 0.01 * (1 - d.normalized().dot(hint))
        return c

    def ev(v):
        return raw(v) + 2e-6 * sum((a - b) ** 2 for a, b in zip(v, seed))

    c, v = climb(ev, list(seed[:n]))
    best = (raw(v), v)
    Mg, g, R3 = parts(v)

    def is_bad(g, R3):
        if (g - tpos).length > 0.02:
            return True
        if use_hand and math.degrees(math.acos(max(-1, min(1, (R3 @ axis).dot(tdir))))) > 8:
            return True
        return use_hand and lead is not None and edge is not None and (R3 @ edge).dot(lead) < 0.6
    if is_bad(g, R3):
        for s in SEEDS_R:
            for hs in (HAND_SEEDS if use_hand else [None]):
                st = list(msign(side, s)) + [-30.0] + (list(msign(side, hs)) if use_hand else [])
                c2, v2 = climb(raw, st, 24.0, 1.5)
                if c2 < best[0] - 1e-4:
                    best = (c2, v2)
                if not use_hand:
                    break
        c2, v2 = climb(raw, best[1], 4.0, 0.3)
        v = v2
    v = list(near(seed[0:3], v[0:3])) + [v[3]] + list(v[4:])
    v = [round(x, 1) for x in v]
    Mg, g, R3 = parts(v)
    info = {"pos": (g - tpos).length, "g": g, "u": R3 @ axis, "R3": R3,
            "dir": math.degrees(math.acos(max(-1, min(1, (R3 @ axis).dot(tdir))))) if use_hand else 0.0,
            "lead": math.degrees(math.acos(max(-1, min(1, (R3 @ edge).dot(lead))))) if (use_hand and lead is not None and edge is not None) else 0.0,
            "head": (g - head_c).length}
    return v, info


def solve_arrow(S, pose, hips, tip):
    """Giro XYZ (graus) do osso da flecha para o eixo Y dele apontar da mão da corda para `tip` (mundo)."""
    chain = TRUNK + ("upper_arm.R", "forearm.R", "hand.R", ck.ARROW_BONE)
    p = dict(pose)
    p[ck.ARROW_BONE] = (0, 0, 0)
    Mg = fk(S, p, hips, chain)
    W = Mg[ck.ARROW_BONE]                       # sem giro próprio: mundo <- osso
    d = (W.to_3x3().inverted() @ (tip - W.to_translation())).normalized()
    q = V((0, 1, 0)).rotation_difference(d)
    return tuple(round(math.degrees(a), 1) for a in q.to_euler("XYZ"))


def solve_clip(S, clip, wkey, keys):
    out = []
    two = wkey in ("axe2h", "sword2h")
    wr = None if wkey == "bow" else WPN[wkey]
    wl = WPN["bow"] if wkey == "bow" else (WPN["axe"] if wkey == "axe" else None)
    seed_r = [-30, 10, 0, -35, 60, 0, -30]
    seed_l = [-12, 0, -14, -40, 0, 0, 0]
    prev = dict(R)
    for k in keys:
        if k["blend"] is not None:
            pose = ck._blend({b: v for b, v in prev.items() if b in ck.POSE_BONES}, R, k["blend"])
            out.append((k["f"], pose, k["hips"]))
            continue
        pose = dict(R)
        if k["raw"]:
            pose.update(k["raw"])
        if k["trunk"]:
            pose.update(k["trunk"])
        if k["legs"]:
            for b in ("foot.R", "foot.L"):
                pose[b] = (0, 0, 0)
            pose.update(k["legs"])
        pose = ck._tame(pose, R)
        hips = k["hips"]
        line = "%-16s f%-2d" % (clip, k["f"])
        if k["feet"]:
            e = solve_legs(S, pose, hips, k["feet"])
            line += " pes=%.3f/%.3f" % tuple(e)
        weapon = None
        spec = k["R"]
        if isinstance(spec, dict) and "space" in spec:
            v, info = solve_arm(S, pose, hips, ".R", spec, seed_r, wr)
            pose["upper_arm.R"], pose["forearm.R"] = tuple(v[0:3]), (v[3], 0, 0)
            if len(v) > 4:
                pose["hand.R"] = tuple(v[4:7])
            seed_r = v + seed_r[len(v):]
            weapon = (info["g"], info["u"])
            line += " R: err=%.3f dir=%.0f fio=%.0f cabeca=%.2f mao=(%.2f %.2f %.2f)" % (info["pos"], info["dir"], info["lead"], info["head"], *info["g"])
            if wr and spec["dir"] is not None:
                line += " ponta=(%.2f %.2f %.2f)" % tuple(info["g"] + info["u"] * wr[1])
        spec = k["L"]
        gl = None
        if isinstance(spec, dict) and "space" in spec:
            v, info = solve_arm(S, pose, hips, ".L", spec, seed_l, wl, weapon)
            pose["upper_arm.L"], pose["forearm.L"] = tuple(v[0:3]), (v[3], 0, 0)
            if len(v) > 4:
                pose["hand.L"] = tuple(v[4:7])
            elif two:
                pose["hand.L"] = (pose["hand.R"][0], -pose["hand.R"][1], -pose["hand.R"][2])
            seed_l = v + seed_l[len(v):]
            gl = (info["g"], info["u"])
            line += " L: err=%.3f dir=%.0f fio=%.0f cabeca=%.2f mao=(%.2f %.2f %.2f)" % (info["pos"], info["dir"], info["lead"], info["head"], *info["g"])
        if wkey == "bow":
            if k.get("arrow") and gl is not None:
                pose[ck.ARROW_BONE] = solve_arrow(S, pose, hips, gl[0] + gl[1] * BOW_BELLY)
                pose["arrow_on"] = (1, 0, 0)
            elif "arrow.R" in prev and not k["raw"]:
                pose[ck.ARROW_BONE] = prev[ck.ARROW_BONE]          # some sem girar
        print(line)
        pose = {b: tuple(round(x, 1) for x in pose[b]) for b in list(ck.POSE_BONES) + [ck.ARROW_BONE, "arrow_on"] if b in pose}
        prev = pose
        out.append((k["f"], pose, hips))
    return out


def write(data):
    lines = ['"""GERADO por wave2_clips_solve.py: poses resolvidas dos clipes da onda 2 da auditoria de golpes. Não edite à mão."""',
             "# sexo -> clipe -> (quadro final, [(quadro, pose, quadril)]); arrow.R / arrow_on = osso da flecha (só o kit do Ranger lê)",
             "SOLVED = {"]
    order = list(ck.POSE_BONES) + [ck.ARROW_BONE, "arrow_on"]
    for sex, clips in data.items():
        lines.append('    "%s": {' % sex)
        for clip, (end, out) in clips.items():
            lines.append('        "%s": (%d, [' % (clip, end))
            for f, pose, hips in out:
                body_s = ", ".join('"%s": (%s)' % (k, ", ".join("%g" % round(x, 1) for x in pose[k])) for k in order if k in pose)
                lines.append("            (%d, {%s}, (%s))," % (f, body_s, ", ".join("%g" % x for x in hips)))
            lines.append("        ]),")
        lines.append("    },")
    lines.append("}")
    with open(os.path.join(HERE, "wave2_clips_data.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("gravado wave2_clips_data.py")


# ---------------------------------------------------------------------------
# folha de revisão (sem janela): o clipe quadro a quadro em quatro câmeras
# ---------------------------------------------------------------------------
TW, TH = [int(x) for x in arg("--tile", "170x210").split("x")]


def shots(S, clips, out_dir, only):
    import numpy as np
    base = S["base"]
    rig = base["rig"]
    mats = ck._kit_mats()
    for t in ("sword2h", "axe", "axe2h", "bow"):
        ck.kit_weapon(base, t, "main", mats)
    ck.kit_weapon(base, "axe", "off", mats)
    for name, col in (("tint", (0.55, 0.75, 0.95)), ("hair", ck.KIT_HAIR)):
        m = bpy.data.materials.get(name)
        if m:
            m.diffuse_color = (*col, 1.0)
    for m in bpy.data.materials:
        try:
            bsdf = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
        except Exception:
            pass
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = TW, TH
    sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("floor", me)
    fm = bpy.data.materials.new("floor")
    fm.diffuse_color = (0.42, 0.5, 0.4, 1)
    me.materials.append(fm)
    sc.collection.objects.link(fl)
    cam = bpy.data.objects.new("w2_cam", bpy.data.cameras.new("w2_cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = float(arg("--ortho", "3.0"))
    sc.camera = cam
    rig.hide_render = True
    a = math.radians(52)

    def game(yaw_deg):
        y = math.radians(yaw_deg)
        return ((math.sin(y) * 8 * math.cos(a), -math.cos(y) * 8 * math.cos(a), 0.8 + 8 * math.sin(a)), (0, 0, 0.8))
    views = [game(35), game(215),                       # câmera do jogo: boneco de frente e de costas (3/4)
             ((-8, -0.6, 1.6), (0, 0, 0.85)),            # lado direito
             ((0.5, -8, 1.6), (0, 0, 0.85))]             # frente
    os.makedirs(out_dir, exist_ok=True)
    step = int(arg("--step", "1"))
    for clip, (end, keys) in clips.items():
        if only and clip not in only:
            continue
        ck._pose_action(rig, clip, [(f, dict(p), h) for f, p, h in keys], end)
        ck._arrow_keys(rig, clip, [(f, p.get(ck.ARROW_BONE, (0, 0, 0)), bool(p.get("arrow_on"))) for f, p, h in keys])
        ad = rig.animation_data
        for o in rig.children:
            if o.name.startswith("wpn_"):
                o.hide_render = o.name not in SHOW[clip]
        if "--ground" in ARGS:
            spec = [(b, [o for o in objs if not o.hide_render], m) for b, objs, m in ck.kit_weapon_pieces(rig)]
            spec = [s for s in spec if s[1]]
            print("clear_ground", clip, ck.clear_ground(rig, spec, [clip]).get(clip))
        for t in ad.nla_tracks:
            t.mute = t.name != clip
        imp = ck.IMPACT.get(clip, 0)
        frames = sorted(set(list(range(1, end + 1, step)) + [imp, end]))
        if arg("--frames"):
            frames = [int(x) for x in arg("--frames").split(",")]
        rows = []
        for eye, tgt in views:
            tiles = []
            for f in frames:
                sc.frame_set(f)
                sc.world.color = (0.62, 0.56, 0.2) if f == imp else (0.33, 0.36, 0.4)
                cam.location = V(eye)
                cam.rotation_euler = (V(tgt) - V(eye)).to_track_quat("-Z", "Y").to_euler()
                path = os.path.join(out_dir, "_t.png")
                sc.render.filepath = path
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(path)
                tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
                bpy.data.images.remove(img)
            rows.append(np.concatenate(tiles, axis=1))
        sheet = np.concatenate(rows[::-1], axis=0)
        res = bpy.data.images.new("w2_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
        res.pixels = sheet.ravel().tolist()
        res.filepath_raw = os.path.join(out_dir, "%s%s.png" % (clip, arg("--tag", "")))
        res.file_format = "PNG"
        res.save()
        bpy.data.images.remove(res)
        print("folha", clip, "quadros", frames, "impacto", imp)
    if os.path.exists(os.path.join(out_dir, "_t.png")):
        os.remove(os.path.join(out_dir, "_t.png"))


def run():
    only = [c for c in arg("--clips").split(",") if c]
    data = {}
    S = None
    sexes = ("female", "male") if not arg("--shots") else ("male",)
    if arg("--sex"):
        sexes = (arg("--sex"),)
    for sex in sexes:
        S = setup(sex)
        data[sex] = {}
        for clip, (wkey, end, keys) in CLIPS.items():
            if only and clip not in only:
                continue
            data[sex][clip] = (end, solve_clip(S, clip, wkey, keys))
    if arg("--shots"):
        shots(S, data[sexes[-1]], arg("--shots"), only)
    if "--dry" in ARGS or only or len(sexes) < 2:
        return
    write({"male": data["male"], "female": data["female"]})


if __name__ == "__main__":
    run()
