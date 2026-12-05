"""Poses dos clipes da onda 3 da auditoria de golpes (production/qa/anim-audit-2026-12-05.md, A5, §5, §7.4, §8):
atk_spin (giro com recolhimento e braços esticados; todos os kits), die (tranco para trás antes da queda; todos os kits),
atk_rifle (coice do mosquete; Ranger), atk_scythe_a/b (ceifada curta do golpe básico da foice, ida e volta; Necromante) e
atk_hammer_ground (martelada no chão do Templário; Paladino).

    blender -b --factory-startup --python tools/blender/wave3_clips_solve.py                 (resolve e grava wave3_clips_data.py)
    blender -b --factory-startup --python tools/blender/wave3_clips_solve.py -- --dry        (só o relatório)
    ... -- [--dry] --shots=<pasta ABSOLUTA> [--clips=a,b] [--step=1] [--sex=male] [--tag=_x] [--show=wpn_main_axe2h] [--ground]
                                (folha por clipe: câmera do jogo 52° de frente e de costas, lado, frente; impacto com fundo amarelo)

Mesmo vocabulário do wave2_clips_solve.py (K, A, T; mãos por ALVO resolvidas por FK no rig do kit). O que este tem a mais:
  - cada clipe diz a arma de cada mão (WPN) e se a esquerda segura o cabo da direita (`two`);
  - `tame: False` = pose escrita sem o limite de tronco/cabeça do chibi_kit._tame (die: o corpo deita).
O resultado vai para wave3_clips_data.py, lido por chibi_kit.animate_wave3. Mudou uma chave: rode de novo, refaça os kits das
classes de chibi_kit.W3_CLASSES (atk_spin e die = TODOS os kits de classe e os genéricos) e `--import`.

REGRA DA CÂMERA (auditoria §0/§4.5): a 24 m / 52° o boneco tem ~70 px e a cabeça cobre o que fica na altura do peito. O que se
lê é a arma FORA do disco da cabeça, o quadril andando e o contraste de tempo.

Convenções: personagem olha para -Y, direita dele = -X. Tronco: `yaw` + = vira para a ESQUERDA dele.
Impactos (chibi_kit.IMPACT / W3_IMPACT = EntityView.IMPACT_FRAME): atk_spin 8 e atk_rifle 6 não mudam.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import chibi_kit as ck
import archetype_clips_solve as ac
import wave2_clips_solve as w2
from wave2_clips_solve import A, K, T, az, mirror_keys, solve_arm, solve_legs, V, R, ARGS, arg, FWD, LUNGE, DEEP_R, BACK_R, BACK_L, WIDE

RIFLE_TOP = -FWD.cross(V((1, 0, 0))).normalized()          # lado de cima do cano (ranger_sets.rifle_parts: `up`)
# armas: (eixo no repouso, alcance a partir da mão, eixo do fio / do lado de cima no repouso)
WPN = {"axe": w2.WPN["axe"], "rifle": (FWD, 0.85, RIFLE_TOP), "scythe": (V((0, 0, 1)), 0.85, V((0, -1, 0))), "mace": (FWD, 0.68, None)}
GRIP = A("w", (0, 0, 0), grip=-0.14)                        # mão esquerda no cabo, abaixo da direita


# ---------------------------------------------------------------------------
# GIRO (atk_spin; skills físicas em volta de si, 16 quadros, impacto 8; ACTIVE_LOOP repete o clipe do começo). Antes: braços
# numa pose fixa na altura do peito e o root girando = de cima, um chapéu virando. Agora: recolhe um quarto de volta para o
# lado contrário com as armas cruzadas (3), ABRE os dois braços esticados na horizontal (5) e gira no sentido horário com as
# armas para fora do disco da cabeça (a ponta a ~1,1 m do eixo), tronco inclinado para dentro do giro, e acomoda com as armas
# ainda passando (13). O sentido do giro não mudou (WeaponArcs: aro horário).
# ---------------------------------------------------------------------------
def _spin_keys():
    def out(f, root, hips, lean=12, r_az=72, l_az=-112, el=3, legs=WIDE):
        return K(f, T((lean, -6), (2, -2), (-8, 6), root=root), hips,
                 A("sw", az(r_az, el) * 0.37, az(r_az, el + 2), bend=(-30, -2), lead=az(r_az + 90, 0)),
                 A("sw", az(l_az, el) * 0.37, az(l_az, el + 2), bend=(-30, -2), lead=az(l_az + 90, 0)), legs=legs)
    low = {"thigh.R": (-30, 0, 0), "shin.R": (40, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (30, 0, 0)}
    return [
        K(1, raw=R),
        # 3 = recolhe: corpo um quarto de volta para a esquerda, agachado; a arma da direita cruza para o ombro esquerdo e a da
        # esquerda vai para trás, as duas ainda meio em pé (deitadas aqui, o machado comprido de conjunto passava pelo chão entre
        # a guarda e o recolhimento e a folga do chão girava a mão já no quadro 1 = tranco na emenda do laço)
        K(3, T((10, 26), (2, 10), (-6, -22), root=58, hy=8), (0, -0.08, -0.02),
          A("s", (0.2, -0.22, 0.04), az(-78, 46), lead=az(10, 0)),
          A("sw", (0.16, 0.14, -0.02), az(-160, 34), bend=(-60, -2), lead=az(-70, 0)), legs=low),
        out(5, -30, (0, -0.06, 0.02), lean=14, r_az=50, l_az=-128),
        out(6, -92, (0, -0.05, 0.03)),
        out(7, -156, (0, -0.05, 0.03)),
        out(8, -220, (0, -0.05, 0.03)),
        out(9, -282, (0, -0.05, 0.03)),
        out(10, -336, (0, -0.05, 0.02)),
        out(11, -372, (0, -0.05, 0.01), lean=10, r_az=84, l_az=-100),
        # 13 = acomoda: o corpo parou de frente e as armas ainda passam (a direita vai para trás, a esquerda para a frente)
        out(13, -366, (0, -0.04, 0.0), lean=8, r_az=122, l_az=-62, el=-6),      # sem baixar: machado de conjunto comprido raspava o chão (folga girava a mão 86°)
        K(16, raw=dict(R, root=(0, -360, 0))),
    ]


# ---------------------------------------------------------------------------
# MORTE (die; 30 quadros, o mesmo comprimento: o corpo deita nos mesmos quadros 19-30, pose final igual). Antes: cambaleia
# devagar (4), ajoelha (11), deita (19). Agora o golpe que mata ARREMESSA: no quadro 3 o tronco e a cabeça estalam para trás,
# os braços abrem para os lados (fora do disco da cabeça) e o corpo recua 0,16 m; segura um instante (5) e só então os
# joelhos cedem (11, já mais atrás) e ele cai de costas como antes.
# ---------------------------------------------------------------------------
def _die_keys():
    flung = ck._blend(ck.ARM_SIDE, ck.ARM_V, 0.35)
    recoil = dict(flung, **{"spine": (-30, 10, 0), "chest": (-10, 0, 0), "head": (-28, -8, 12),
                            "thigh.R": (22, 0, 0), "shin.R": (26, 0, 0), "thigh.L": (-22, 0, 0), "shin.L": (8, 0, 0), "foot.L": (-20, 0, 0)})
    hang = dict(ck._blend(recoil, R, 0.3), **{"spine": (-22, 18, 0), "chest": (-8, 0, 0), "head": (-20, -8, 14),
                                             "thigh.R": (26, 0, 0), "shin.R": (34, 0, 0), "thigh.L": (-6, 0, 0), "shin.L": (20, 0, 0)})
    kneel = {"spine": (18, 10, 0), "head": (20, 0, 8), "thigh.R": (-70, 0, 0), "shin.R": (110, 0, 0), "thigh.L": (-50, 0, 0),
             "shin.L": (95, 0, 0), "upper_arm.R": (20, 0, 0), "forearm.R": (-30, 0, 0), "upper_arm.L": (20, 0, 0), "forearm.L": (-30, 0, 0)}
    down = {"root": (-76, 0, 6), "spine": (-6, 0, 0), "head": (10, 20, 25), "thigh.R": (-30, 0, 0), "shin.R": (40, 0, 0),
            "thigh.L": (-10, 0, 0), "shin.L": (14, 0, 0), "upper_arm.R": (-80, 80, 0), "forearm.R": (-10, 0, 0),
            "upper_arm.L": (-70, -85, 0), "forearm.L": (-25, 0, 0)}
    bounce = dict(down, **{"root": (-69, 0, 6), "head": (16, 20, 25), "upper_arm.R": (-95, 70, 0), "upper_arm.L": (-85, -75, 0)})
    return [
        K(1, raw=R),
        K(3, raw=recoil, hips=(0, 0.04, -0.16)),
        K(5, raw=hang, hips=(0, 0.0, -0.21)),
        K(11, raw=kneel, hips=(0, -0.32, -0.12)),
        K(19, raw=down, hips=(0, -0.04, 0.0)),
        K(22, raw=bounce, hips=(0, -0.03, 0.0)),
        K(26, raw=down, hips=(0, -0.04, 0.0)),
        K(30, raw=down, hips=(0, -0.04, 0.0)),
    ]


# ---------------------------------------------------------------------------
# MOSQUETE (atk_rifle; 13 quadros, impacto 6). Corpo de lado (ombro esquerdo para o alvo), coronha no ombro direito, cano
# deitado para a frente (0,85 m fora do disco da cabeça), a esquerda segurando o cano. No 6 (o tiro) o corpo está apoiado
# para a FRENTE; o coice vem logo depois (7-8): cano sobe ~40°, ombros e cabeça estalam para trás, o corpo todo recua
# 0,2 m com o pé de trás escorregando, e volta à mira antes da guarda.
# ---------------------------------------------------------------------------
def _rifle_keys():
    hold = A("w", (0, 0, 0), grip=0.22)                # esquerda no cano, 22 cm à frente da direita
    side = lambda lean, tw=1.0, root=0.0: T((lean, -20 * tw), (lean * 0.3, -8 * tw), (-2, 20 * tw), root=root, hy=-10 * tw)
    f_aim = ((-0.13, 0.13, 0.07), (0.1, -0.15, 0.07))                 # esquerdo na frente
    f_kick = ((-0.14, 0.3, 0.07), (0.1, -0.08, 0.1, 0.07))            # o de trás escorrega, o da frente levanta a ponta
    return [
        K(1, raw=R),
        K(3, side(4, 0.7), (0, -0.01, 0.0), A("sw", (0.12, -0.17, -0.04), az(0, 24), lead=(0, 0, 1)), hold, feet=f_aim),
        K(5, side(10), (0, -0.04, 0.05), A("sw", (0.13, -0.2, 0.05), az(0, 0), lead=(0, 0, 1)), hold, feet=f_aim),
        K(6, side(12), (0, -0.05, 0.07), A("sw", (0.13, -0.21, 0.05), az(0, -1), lead=(0, 0, 1)), hold, feet=f_aim),
        K(7, side(-14, 1.15, root=-8), (0, 0.02, -0.13), A("sw", (0.11, -0.13, 0.1), az(6, 40), lead=(0, 0, 1)), hold, feet=f_kick),
        K(8, side(-12, 1.1, root=-8), (0, 0.0, -0.19), A("sw", (0.11, -0.14, 0.08), az(5, 30), lead=(0, 0, 1)), hold, feet=f_kick),
        K(10, side(2, 0.9, root=-3), (0, -0.03, -0.08), A("sw", (0.13, -0.19, 0.03), az(0, 6), lead=(0, 0, 1)), hold,
          feet=((-0.13, 0.2, 0.07), (0.1, -0.12, 0.07))),
        K(13, raw=R),
    ]


# ---------------------------------------------------------------------------
# CEIFADA CURTA (atk_scythe_a/b; golpe básico da foice, 16 quadros, impacto 7 = os do atk_staff que ele substitui). a = a
# foice vai para trás à direita com o corpo torcido e varre BAIXO da direita para a esquerda (as duas mãos no cabo, a lâmina
# na frente); b = a volta, da esquerda para a direita. É a ceifada longa (atk_scythe_reap, 24 quadros, de skill) encurtada:
# menos giro de corpo (o root volta a 0) e sem a segunda meia-volta.
# ---------------------------------------------------------------------------
FR, FL = ac.FR, ac.FL


def _scythe_keys():
    a = [
        K(1, raw=R),
        K(3, T((0, -22), (0, -9), (-2, 12), root=-12), (0, 0.01, -0.03), A("s", (0.1, -0.2, -0.04), az(126, 30)), GRIP, feet=(FR, FL)),
        K(5, T((4, -28), (0, -12), (0, 14), root=-28), (0, -0.05, -0.06), A("s", (0.06, -0.16, -0.1), az(150, 10)), GRIP,
          feet=((-0.12, 0.0, 0.07), (0.12, -0.1, 0.1, 0.07))),
        K(6, T((14, -6), (4, -2), (0, 2), root=-2), (0, -0.1, 0.05), A("s", (0.12, -0.24, -0.2), az(72, -14), lead=az(-18, 0)), GRIP,
          feet=((-0.12, 0.02, 0.07), (0.13, -0.24, 0.07))),
        K(7, T((18, 16), (6, 6), (0, -10), root=22), (0, -0.12, 0.13), A("s", (0.17, -0.26, -0.22), az(6, -18), lead=az(-84, 0)), GRIP,
          feet=((-0.12, 0.06, 0.08, 0.07), (0.13, -0.24, 0.07))),
        K(9, T((16, 28), (6, 12), (0, -14), root=58), (0, -0.12, 0.13), A("s", (0.22, -0.24, -0.2), az(-70, -8), lead=az(-160, 0)), GRIP,
          feet=((-0.12, 0.08, 0.09, 0.08), (0.13, -0.24, 0.07))),
        K(11, T((12, 28), (4, 12), (-2, -14), root=70), (0, -0.09, 0.11), A("s", (0.24, -0.2, -0.14), az(-118, 6)), GRIP,
          feet=((-0.12, 0.08, 0.09, 0.08), (0.13, -0.22, 0.07))),
        K(13, blend=0.6, hips=(0, -0.03, 0.04)),
        K(16, raw=R),
    ]
    b = [
        K(1, raw=R),
        K(3, T((2, 22), (0, 9), (-2, -12), root=22), (0, 0.0, -0.02), A("s", (0.24, -0.2, -0.1), az(-112, 14)), GRIP, feet=(FR, FL)),
        K(5, T((4, 28), (0, 12), (0, -14), root=40), (0, -0.05, -0.05), A("s", (0.25, -0.18, -0.12), az(-140, 4)), GRIP,
          feet=((-0.12, -0.1, 0.1, 0.07), (0.12, 0.02, 0.07))),
        K(6, T((12, 8), (4, 2), (0, -4), root=10), (0, -0.09, 0.05), A("s", (0.2, -0.26, -0.2), az(-64, -12)), GRIP,
          feet=((-0.13, -0.24, 0.07), (0.12, 0.04, 0.07))),
        K(7, T((18, -14), (6, -6), (0, 10), root=-16), (0, -0.12, 0.13), A("s", (0.1, -0.28, -0.22), az(-2, -18)), GRIP,
          feet=((-0.13, -0.24, 0.07), (0.12, 0.07, 0.08, 0.07))),
        K(9, T((16, -26), (6, -11), (0, 14), root=-46), (0, -0.12, 0.13), A("s", (-0.02, -0.26, -0.16), az(74, -6)), GRIP,
          feet=((-0.13, -0.24, 0.07), (0.12, 0.09, 0.09, 0.08))),
        K(11, T((12, -26), (4, -11), (-2, 14), root=-56), (0, -0.09, 0.11), A("s", (-0.06, -0.2, -0.1), az(122, 10)), GRIP,
          feet=((-0.13, -0.22, 0.07), (0.12, 0.09, 0.09, 0.08))),
        K(13, blend=0.6, hips=(0, -0.03, 0.04)),
        K(16, raw=R),
    ]
    return a, b


# ---------------------------------------------------------------------------
# MARTELADA NO CHÃO (atk_hammer_ground; Templário, maça/martelo ou espada + escudo; 22 quadros, impacto 8 e preparo 4 = os do
# cast_holy que ele substitui nas skills de martelo no cursor). Ergue a arma reta ACIMA da cabeça na ponta dos pés (4-6: fora
# do disco por cima), desce de uma vez e CRAVA no chão à frente com o corpo indo junto (8), o escudo abrindo para o lado como
# contrapeso; segura cravado (8-13: é quando o martelo de luz cai no cursor) e levanta.
# ---------------------------------------------------------------------------
def _hammer_keys():
    tip = {"foot.R": (16, 0, 0), "foot.L": (16, 0, 0)}
    sh_guard = A("sw", (-0.04, -0.24, -0.08), bend=(-110, -30))             # escudo à frente do corpo
    sh_open = A("sw", (0.26, 0.02, -0.02), bend=(-70, -10), elbow=(1, 0.4, 0.1))       # escudo aberto para a esquerda
    return [
        K(1, raw=R),
        K(4, T((-8, -14), (-3, -5), (-6, 12), hy=-4), (0, 0.04, -0.03), A("s", (-0.02, -0.1, 0.28), (-0.12, 0.34, 0.93)), sh_guard,
          legs=dict(BACK_R, **tip)),
        K(6, T((-12, -16), (-4, -6), (-8, 14), hy=-4), (0, 0.07, -0.04), A("s", (-0.03, -0.06, 0.3), (-0.08, 0.12, 0.99)), sh_guard,
          legs=dict(BACK_R, **tip)),
        K(7, T((6, -2), (2, 0), (-4, 2)), (0, 0.0, 0.07), A("s", (0.06, -0.26, 0.16), az(2, 50)), sh_open, legs=LUNGE),
        K(8, T((20, 8), (6, 3), (-10, -8), hy=3), (0, -0.13, 0.17), A("s", (0.1, -0.3, -0.2), az(2, -52), bend=(-50, -2)), sh_open, legs=DEEP_R),
        K(10, T((18, 8), (5, 3), (-9, -8), hy=3), (0, -0.12, 0.17), A("s", (0.1, -0.3, -0.18), az(2, -46), bend=(-50, -2)), sh_open, legs=DEEP_R),
        K(13, T((20, 8), (6, 3), (-10, -8), hy=3), (0, -0.13, 0.17), A("s", (0.1, -0.3, -0.2), az(2, -50), bend=(-50, -2)), sh_open, legs=DEEP_R),
        K(17, blend=0.55, hips=(0, -0.05, 0.07)),
        K(22, raw=R),
    ]


def build_clips():
    sa, sb = _scythe_keys()
    return {
        "atk_spin": dict(end=16, keys=_spin_keys(), wr="axe", wl="axe"),
        "die": dict(end=30, keys=_die_keys(), tame=False),
        "atk_rifle": dict(end=13, keys=_rifle_keys(), wr="rifle", two=True),
        "atk_scythe_a": dict(end=16, keys=sa, wr="scythe", two=True),
        "atk_scythe_b": dict(end=16, keys=sb, wr="scythe", two=True),
        "atk_hammer_ground": dict(end=22, keys=_hammer_keys(), wr="mace"),
    }


CLIPS = build_clips()
# o que cada clipe mostra na folha de revisão (malhas wpn_* visíveis)
SHOW = {"atk_spin": ("wpn_main_axe", "wpn_off_axe"), "die": ("wpn_main_sword",), "atk_rifle": ("wpn_main_rifle",),
        "atk_scythe_a": ("wpn_main_scythe",), "atk_scythe_b": ("wpn_main_scythe",), "atk_hammer_ground": ("wpn_main_mace", "wpn_off_shield")}


def setup(sex):
    return ac.setup(sex)


def solve_clip(S, clip, spec):
    out = []
    keys = spec["keys"]
    wr = WPN.get(spec.get("wr"))
    wl = WPN.get(spec.get("wl"))
    two = spec.get("two", False)
    tame = spec.get("tame", True)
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
        if tame:
            pose = ck._tame(pose, R)
        hips = k["hips"]
        line = "%-17s f%-2d" % (clip, k["f"])
        if k["feet"]:
            e = solve_legs(S, pose, hips, k["feet"])
            line += " pes=%.3f/%.3f" % tuple(e)
        weapon = None
        a = k["R"]
        if isinstance(a, dict) and "space" in a:
            v, info = solve_arm(S, pose, hips, ".R", a, seed_r, wr)
            pose["upper_arm.R"], pose["forearm.R"] = tuple(v[0:3]), (v[3], 0, 0)
            if len(v) > 4:
                pose["hand.R"] = tuple(v[4:7])
            seed_r = v + seed_r[len(v):]
            weapon = (info["g"], info["u"])
            line += " R: err=%.3f dir=%.0f fio=%.0f cabeca=%.2f mao=(%.2f %.2f %.2f)" % (info["pos"], info["dir"], info["lead"], info["head"], *info["g"])
            if wr and a["dir"] is not None:
                line += " ponta=(%.2f %.2f %.2f)" % tuple(info["g"] + info["u"] * wr[1])
        a = k["L"]
        if isinstance(a, dict) and "space" in a:
            v, info = solve_arm(S, pose, hips, ".L", a, seed_l, wl, weapon)
            pose["upper_arm.L"], pose["forearm.L"] = tuple(v[0:3]), (v[3], 0, 0)
            if len(v) > 4:
                pose["hand.L"] = tuple(v[4:7])
            elif two:
                pose["hand.L"] = (pose["hand.R"][0], -pose["hand.R"][1], -pose["hand.R"][2])
            seed_l = v + seed_l[len(v):]
            line += " L: err=%.3f dir=%.0f cabeca=%.2f mao=(%.2f %.2f %.2f)" % (info["pos"], info["dir"], info["head"], *info["g"])
            if wl and a["dir"] is not None:
                line += " ponta=(%.2f %.2f %.2f)" % tuple(info["g"] + info["u"] * wl[1])
        print(line)
        pose = {b: tuple(round(x, 1) for x in pose[b]) for b in ck.POSE_BONES if b in pose}
        prev = pose
        out.append((k["f"], pose, hips))
    return out


def write(data):
    lines = ['"""GERADO por wave3_clips_solve.py: poses resolvidas dos clipes da onda 3 da auditoria de golpes. Não edite à mão."""',
             "# sexo -> clipe -> (quadro final, [(quadro, pose, quadril)])", "SOLVED = {"]
    for sex, clips in data.items():
        lines.append('    "%s": {' % sex)
        for clip, (end, out) in clips.items():
            lines.append('        "%s": (%d, [' % (clip, end))
            for f, pose, hips in out:
                body_s = ", ".join('"%s": (%s)' % (k, ", ".join("%g" % round(x, 1) for x in pose[k])) for k in ck.POSE_BONES if k in pose)
                lines.append("            (%d, {%s}, (%s))," % (f, body_s, ", ".join("%g" % x for x in hips)))
            lines.append("        ]),")
        lines.append("    },")
    lines.append("}")
    with open(os.path.join(HERE, "wave3_clips_data.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("gravado wave3_clips_data.py")


def shots(S, clips, out_dir, only):
    """Folha de revisão do wave2 (4 câmeras) com as armas destes clipes."""
    base = S["base"]
    mats = ck._kit_mats()
    for t in ("sword", "rifle", "scythe", "mace"):
        ck.kit_weapon(base, t, "main", mats)
    if "claw" in arg("--show"):
        ck.kit_weapon(base, "claw", "main", mats)
        ck.kit_weapon(base, "claw", "off", mats)
    base["player_kit"] = True
    ck.kit_weapon(base, "shield", "off", mats)
    w2.SHOW = dict(SHOW)
    if arg("--show"):                          # --show=wpn_main_axe2h,...: outras armas na folha (com --ground: a folga do chão delas)
        for c in clips:
            w2.SHOW[c] = tuple(arg("--show").split(","))
    w2.shots(S, clips, out_dir, only)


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
        for clip, spec in CLIPS.items():
            if only and clip not in only:
                continue
            data[sex][clip] = (spec["end"], solve_clip(S, clip, spec))
    if arg("--shots"):
        shots(S, data[sexes[-1]], arg("--shots"), only)
    if "--dry" in ARGS or only or len(sexes) < 2:
        return
    write({"male": data["male"], "female": data["female"]})


if __name__ == "__main__":
    run()
