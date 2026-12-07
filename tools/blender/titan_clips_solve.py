"""Poses dos clipes da Empunhadura de Titã (Berserker ascendido: um machado de DUAS mãos em cada mão). Só no kit do Berserker.

    blender -b --factory-startup --python tools/blender/titan_clips_solve.py                 (resolve e grava titan_clips_data.py)
    blender -b --factory-startup --python tools/blender/titan_clips_solve.py -- --dry        (só o relatório)
    ... -- [--dry] --shots=<pasta ABSOLUTA> [--clips=a,b] [--step=1] [--sex=male] [--tag=_x] [--ground]
                                (folha por clipe: câmera do jogo 52° de frente e de costas, lado, frente; impacto com fundo amarelo)

Mesmo vocabulário do wave2/wave3/wave5_clips_solve.py (K, A, T; mãos por ALVO resolvidas por FK no rig do kit). O machado da
esquerda é o da direita espelhado no osso hand.L (no jogo: KitModel._ensure_off_twohand; aqui: chibi_kit.mirrored_left), então
o eixo e o fio dele são os do direito espelhados (x = 0 nos dois: iguais). O resultado vai para titan_clips_data.py, lido por
chibi_kit.animate_titan. Mudou uma chave: rode de novo, refaça os kits do Berserker (chibi_kit.TITAN_CLASSES) e `--import`.

POR QUE: com o par o jogo tocava o atk_sweep, o talho de duas mãos em que a esquerda segura o MESMO cabo da direita: o 2º
machado ficava em cima do 1º ou escondido atrás das costas e só se via um machado bater. Parado e correndo o esquerdo pendia
para baixo/para trás. Aqui cada machado tem o seu trabalho e os dois aparecem da câmera do jogo (fora do disco da cabeça):
  GUARD            guarda do par: uma mão de cada lado do quadril, machados em pé abertos em V, lâminas para fora. É a pose
                   de idle_titan, o 1º e o último quadro de todos os golpes (o par nunca passa pela READY de uma arma só).
  atk_titan_a      talho largo do machado DIREITO, da direita para a esquerda na altura do peito (lado +1); o esquerdo abre
                   para trás e para fora do outro lado (contrapeso, já armado para o b). Impacto 8, preparo 5.
  atk_titan_b      espelho: o machado ESQUERDO, da esquerda para a direita (lado -1).
  atk_titan_x      tesoura: os dois abrem para trás e fecham cruzando na frente (direito por cima). Golpes em leque das skills.
                   Impacto 8, preparo 5.
  atk_titan_slam   os dois sobem por fora da cabeça e descem juntos à frente. No lugar do atk_finisher. Impacto 10, preparo 5.
  run_titan        corrida: machados baixos, cabeças para trás e para fora, lâminas deitadas (uma chave: os braços; o resto é
                   a corrida do kit, chibi_kit.animate_titan).
Recuperação longa (14 quadros depois do impacto): o básico do par é 25% mais lento (Stats.titan_speed) e o clipe de duas
armas de uma mão acabava antes e parava.

Convenções: personagem olha para -Y, direita dele = -X. Tronco: `yaw` + = vira para a ESQUERDA dele. az(phi, el): phi 0 =
frente, + = direita dele.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import chibi_kit as ck
import archetype_clips_solve as ac
import wave2_clips_solve as w2
import wave3_clips_solve as w3
from wave2_clips_solve import A, K, T, az, mirror_keys, mirror_spec, ARGS, arg, WIDE, LUNGE, DEEP_R, BACK_R, SINK

V = Vector
DOWN = (0, 0, -1)


def both(spec):
    """(direita, esquerda espelhada) do mesmo alvo."""
    return spec, mirror_spec(spec)


# guarda do par: mãos ao lado do quadril, machados em pé abertos em V (cabeças por fora do disco da cabeça), fio para fora
G_R = A("w", (-0.36, -0.12, 0.62), az(78, 60), lead=az(70, -30))
G_L = mirror_spec(G_R)
G_T = T((6, 0), (0, 0), (-4, 0))


def G(f):
    return K(f, G_T, (0, 0, 0), G_R, G_L)


def _cleave_keys():
    """Talho do machado direito (a). A esquerda: abre para fora e para trás, contrapeso, e fica armada."""
    return [
        G(1),
        # 3 = o direito sai da guarda para o lado, o esquerdo vem à frente (contrapeso do recuo)
        K(3, T((2, -18), (0, -6), (-4, 18), hy=-8), (0, -0.01, -0.02),
          A("sw", (-0.3, -0.04, 0.02), az(105, 38), lead=az(20, 0)),
          A("sw", (0.22, -0.16, -0.14), az(-50, 52), lead=az(-60, -30)), legs=WIDE),
        # 5 = PREPARO: braço direito aberto para trás, machado deitado apontando para trás e para fora, peso atrás
        K(5, T((2, -30), (0, -10), (-4, 30), hy=-16), (-0.02, -0.02, -0.06),
          A("sw", (-0.34, 0.08, 0.06), az(138, 12), bend=(-60, -2), lead=az(48, 0)),
          A("sw", (0.2, -0.24, -0.1), az(-30, 46), lead=az(-60, -30)), legs=BACK_R),
        # 7 = borrão: o machado passa pelo lado direito
        K(7, T((8, -8), (2, -2), (-6, 8), hy=-4), (0, -0.05, 0.03),
          A("sw", (-0.24, -0.26, 0.02), az(66, 2), bend=(-50, -2), lead=az(-24, 0)),
          A("sw", (0.28, -0.08, -0.08), az(-80, 40), lead=az(-80, -30)), legs=LUNGE),
        # 8 = IMPACTO: braço esticado à frente, machado deitado apontando para a frente; passo fundo; o esquerdo abriu para o lado
        K(8, T((12, 16), (4, 6), (-8, -16), hy=6), (0.02, -0.08, 0.13),
          A("sw", (0.0, -0.36, -0.05), az(4, -6), bend=(-40, -2), lead=az(-86, 0)),
          A("sw", (0.32, 0.06, -0.02), az(-118, 30), lead=az(-40, 0)), legs=DEEP_R),
        # 10 = acompanhamento: o machado segue para a esquerda, o tronco gira junto
        K(10, T((14, 28), (4, 10), (-8, -26), hy=12), (0.03, -0.08, 0.14),
          A("sw", (0.2, -0.28, -0.08), az(-62, -6), lead=az(-152, 0)),
          A("sw", (0.34, 0.1, 0.02), az(-132, 24), lead=az(-45, 0)), legs=DEEP_R),
        # 12 = fim do arco: o machado direito do lado esquerdo, baixo; segura o peso
        K(12, T((12, 30), (4, 10), (-8, -28), hy=16), (0.03, -0.07, 0.13),
          A("sw", (0.27, -0.2, -0.1), az(-104, 0), lead=az(166, 0)),
          A("sw", (0.34, 0.1, 0.02), az(-136, 26), lead=az(-45, 0)), legs=DEEP_R),
        # 17 = recolhe pela frente, os dois subindo para a guarda
        K(17, T((8, 12), (2, 4), (-6, -10), hy=6), (0.01, -0.03, 0.05),
          A("sw", (0.04, -0.24, -0.2), az(-12, 44), lead=az(-60, -20)),
          A("sw", (0.22, -0.04, -0.2), az(-96, 50), lead=az(-70, -30)), legs=LUNGE),
        G(22),
    ]


def _cross_keys():
    """Tesoura: abre os dois para trás, fecha cruzando na frente (direito por cima)."""
    op_r, op_l = both(A("sw", (-0.34, 0.06, 0.08), az(128, 16), bend=(-60, -2), lead=az(38, 0)))
    mid_r, mid_l = both(A("sw", (-0.26, -0.24, 0.02), az(64, 4), bend=(-50, -2), lead=az(-26, 0)))
    up_r, up_l = both(A("sw", (-0.3, -0.04, 0.0), az(104, 36), lead=az(20, 0)))
    return [
        G(1),
        K(3, T((0, 0), (-2, 0), (-4, 0)), (0, 0.0, -0.02), up_r, up_l, legs=WIDE),
        # 5 = PREPARO: peito aberto, os dois machados deitados para trás e para fora, joelhos dobrados
        K(5, T((-6, 0), (-4, 0), (-2, 0)), (0, 0.03, -0.06), op_r, op_l, legs=WIDE),
        K(7, T((6, 0), (2, 0), (-6, 0)), (0, -0.04, 0.03), mid_r, mid_l, legs=LUNGE),
        # 8 = IMPACTO: os dois à frente já cruzando (direito por cima), braços esticados, passo fundo
        K(8, T((16, 4), (6, 2), (-10, -6)), (0, -0.09, 0.14),
          A("sw", (0.06, -0.36, 0.0), az(-18, -2), bend=(-40, -2), lead=az(-108, 0)),
          A("sw", (-0.06, -0.34, -0.14), az(18, -10), bend=(-40, -2), lead=az(108, 0)), legs=DEEP_R),
        # 10 = braços cruzados em X na frente do peito, cabeças dos machados para os lados
        K(10, T((20, 6), (6, 2), (-10, -8)), (0, -0.1, 0.15),
          A("sw", (0.2, -0.28, -0.02), az(-66, -2), lead=az(-156, 0)),
          A("sw", (-0.2, -0.26, -0.16), az(66, -12), lead=az(156, 0)), legs=DEEP_R),
        K(13, T((18, 6), (6, 2), (-10, -8)), (0, -0.09, 0.14),
          A("sw", (0.24, -0.24, -0.04), az(-84, 2), lead=az(-170, 0)),
          A("sw", (-0.24, -0.22, -0.18), az(84, -8), lead=az(170, 0)), legs=DEEP_R),
        # 18 = descruza pela frente, subindo para a guarda
        K(18, T((10, 0), (2, 0), (-6, 0)), (0, -0.04, 0.06),
          A("sw", (-0.02, -0.26, -0.18), az(14, 42), lead=az(60, -20)),
          A("sw", (0.02, -0.26, -0.2), az(-14, 42), lead=az(-60, -20)), legs=LUNGE),
        G(22),
    ]


def _slam_keys():
    """Os dois de cima: sobem por fora da cabeça, descem juntos à frente."""
    ga_r, ga_l = both(A("sw", (-0.16, 0.0, 0.16), (-0.5, 0.45, 0.74), lead=(-0.3, -0.8, 0.5)))
    top_r, top_l = both(A("sw", (-0.14, -0.04, 0.3), (-0.34, 0.36, 0.87), bend=(-70, -2), lead=(-0.2, -0.9, 0.4)))
    blur_r, blur_l = both(A("sw", (-0.1, -0.28, 0.24), az(14, 46), bend=(-50, -2), lead=az(10, -44)))
    hit_r, hit_l = both(A("sw", (-0.04, -0.36, -0.14), az(10, -16), bend=(-40, -2), lead=az(10, -106)))
    sink_r, sink_l = both(A("sw", (-0.04, -0.34, -0.2), az(12, -18), bend=(-50, -2), lead=az(10, -108)))
    rise_r, rise_l = both(A("sw", (-0.12, -0.26, -0.2), az(40, 30), lead=az(40, -50)))
    return [
        G(1),
        # 5 = PREPARO: agacha, os machados sobem para trás por fora dos ombros
        K(5, T((-6, 0), (-4, 0), (-4, 0)), (0, 0.0, -0.09), ga_r, ga_l, legs=SINK),
        # 8 = no alto: corpo esticado, machados em pé por fora da cabeça
        K(8, T((-12, 0), (-2, 0), (-8, 0)), (0, 0.05, -0.02), top_r, top_l, legs=dict(BACK_R, **{"foot.R": (14, 0, 0), "foot.L": (14, 0, 0)})),
        K(9, T((8, 0), (2, 0), (-4, 0)), (0, -0.02, 0.08), blur_r, blur_l, legs=LUNGE),
        # 10 = IMPACTO: os dois à frente, cabeças perto do chão, tronco dobrado
        K(10, T((20, 0), (6, 0), (-10, 0)), (0, -0.1, 0.16), hit_r, hit_l, legs=DEEP_R),
        K(13, T((22, 0), (4, 0), (-10, 0)), (0, -0.12, 0.17), sink_r, sink_l, legs=DEEP_R),
        K(18, T((12, 0), (2, 0), (-6, 0)), (0, -0.05, 0.08), rise_r, rise_l, legs=LUNGE),
        G(24),
    ]


# corrida: tronco da corrida do kit (média), machados baixos apontando para trás e para fora, lâminas deitadas
RUN_T = T((20, 0), (4, 0), (-12, 0))
RUN_R = A("sw", (-0.15, 0.04, -0.34), az(152, 20), lead=(-0.75, 0.2, 0.62))


def build_clips():
    ka = _cleave_keys()
    two = dict(wr="axe2h", wl="axe2h")
    return {"atk_titan_a": dict(end=22, keys=ka, **two),
            "atk_titan_b": dict(end=22, keys=mirror_keys(ka), **two),
            "atk_titan_x": dict(end=22, keys=_cross_keys(), **two),
            "atk_titan_slam": dict(end=24, keys=_slam_keys(), **two),
            "idle_titan": dict(end=1, keys=[G(1)], tame=False, **two),
            "run_titan": dict(end=1, keys=[K(1, RUN_T, (0, -0.012, 0), RUN_R, mirror_spec(RUN_R))], tame=False, **two)}


CLIPS = build_clips()
PAIR = ("wpn_main_axe2h", "wpn_off_axe2h")
SHOW = {c: PAIR for c in CLIPS}


def setup(sex):
    S = ac.setup(sex)
    base = S["base"]
    mats = ck._kit_mats()
    ck.kit_weapon(base, "axe2h", "main", mats)
    ck.mirrored_left(base["rig"], bpy.data.objects["wpn_main_axe2h"], "wpn_off_axe2h")
    w3.WPN["axe2h"] = w2.WPN["axe2h"]
    return S


def write(data):
    lines = ['"""GERADO por titan_clips_solve.py: poses resolvidas dos clipes da Empunhadura de Titã (par de machados de 2 mãos). Não edite à mão."""',
             "# sexo -> clipe -> (quadro final, [(quadro, pose, quadril)]); idle_titan/run_titan = uma chave (os braços da guarda/corrida)",
             "SOLVED = {"]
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
    with open(os.path.join(HERE, "titan_clips_data.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("gravado titan_clips_data.py")


def shots(S, clips, out_dir, only):
    """Folha do wave2 (4 câmeras) com o par. --ground: folga do chão dos DOIS machados (como chibi_kit.clear_weapons/clear_titan)."""
    w2.SHOW = dict(SHOW)
    ck.IMPACT.update(ck.TITAN_IMPACT)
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
            data[sex][clip] = (spec["end"], w3.solve_clip(S, clip, spec))
    if arg("--shots"):
        shots(S, data[sexes[-1]], arg("--shots"), only)
    if "--dry" in ARGS or only or len(sexes) < 2:
        return
    write({"male": data["male"], "female": data["female"]})


if __name__ == "__main__":
    run()
