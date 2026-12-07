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
  run_titan        corrida = CARGA (2026-12-07, pedido do jogador: "deveria correr com os dois machados na frente"; antes os
                   machados iam baixos para trás, um de cada lado, e a corrida lia como a de um Assassino): mãos à frente
                   do peito, os dois machados apontados para a frente e um pouco para cima, quase paralelos (9° abertos:
                   cabeças adiante da cabeça do boneco, uma de cada lado dela na câmera do jogo), fios para fora e para
                   cima, como chifres. Uma chave: os braços; o corpo pesado
                   (tronco deitado, pernas abertas, tranco) e o soco dos braços são de chibi_kit.titan_run_pose.
Recuperação longa (14 quadros depois do impacto): o básico do par é 25% mais lento (Stats.titan_speed) e o clipe de duas
armas de uma mão acabava antes e parava.

Convenções: personagem olha para -Y, direita dele = -X. Tronco: `yaw` + = vira para a ESQUERDA dele. az(phi, el): phi 0 =
frente, + = direita dele.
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


# corrida (carga): tronco médio de chibi_kit.titan_run_pose, mãos à frente do peito, machados para a frente e um pouco para cima.
# Medido no kit com todas as armaduras (production/qa/evidence/titan-grip/run2/titan_run_check.py: 0 cruzamentos): mais de 9°
# de abertura e o pé do cabo entra na armadura do quadril; fio para fora e para BAIXO e a 2ª lâmina do machado comum (duas
# lâminas) entra nas presas do elmo ber_e35 quando o tronco torce; por isso o fio sobe 25°.
RUN_T = T((20 + ck.TITAN_RUN_LEAN, 0), (4, 0), (-12 - ck.TITAN_RUN_LEAN * 0.7, 0))
RUN_HIPS = (0, -0.012 - ck.TITAN_RUN_DROP, 0)
RUN_R = A("sw", (-0.19, -0.27, -0.2), az(9, 18), bend=(-70, -2), lead=az(100, 25))
# dash: sai e chega com os machados baixos para trás (a corrida de antes): o arrasto do dash não cruza o corpo
DASH_R = A("sw", (-0.15, 0.04, -0.34), az(152, 20), lead=(-0.75, 0.2, 0.62))


# ---------------------------------------------------------------------------
# Onda 2 do par: reações, movimento e golpes de skill. O CORPO (tronco, quadril, pernas, pés) vem do clipe comum do kit, lido
# quadro a quadro das curvas dele (mesmos quadros-chave, mesmo impacto, mesma duração: o tempo do dano não muda); aqui só se
# desenham os BRAÇOS do par em cima. `src` = clipe comum; `arms` = {quadro: (direita, esquerda)}; "hold" = braços das outras
# chaves do clipe comum. Quadro fora das chaves do comum vira chave nova (corpo interpolado das curvas).
# ---------------------------------------------------------------------------
ARM_BONES = ("upper_arm", "forearm", "hand")
BODY = [b for b in ck.POSE_BONES if b.split(".")[0] not in ARM_BONES]


def D(src, arms, **kw):
    return dict(src=src, arms=arms, tame=False, wr="axe2h", wl="axe2h", **kw)


def build_sources(rig, sex):
    """Clipes comuns do kit do Berserker como o build_kit os monta (antes da postura e da folga do chão)."""
    ck.animate(rig, "all")
    ck.animate_combat(rig)
    ck.animate_v3(rig)
    for fn in (ck.animate_archetypes, ck.animate_wave2, ck.animate_wave3, ck.animate_wave5):
        fn(rig, sex, "berserker")


def source(rig, clip):
    """(quadro final, quadros-chave, f -> (pose do corpo em graus, quadril)) de um clipe comum."""
    act = next(t for t in rig.animation_data.nla_tracks if t.name == clip).strips[0].action
    rot, loc = {}, {}
    for fc in ck._fcurves(act):
        bone = fc.data_path.split('"')[1]
        if fc.data_path.endswith("rotation_euler"):
            rot[(bone, fc.array_index)] = fc
        elif fc.data_path.endswith("location") and bone == "hips":
            loc[fc.array_index] = fc
    frames = sorted({int(round(k.co.x)) for k in rot[("spine", 0)].keyframe_points})

    def at(f):
        pose = {b: tuple(round(math.degrees(rot[(b, i)].evaluate(f)), 2) for i in range(3)) for b in BODY if (b, 0) in rot}
        return pose, tuple(round(loc[i].evaluate(f), 4) if i in loc else 0.0 for i in range(3))
    return int(round(act.frame_range[1])), frames, at


def derive(S, spec):
    """Chaves K de um clipe derivado: corpo do comum + alvos dos braços do par."""
    end, frames, at = source(S["base"]["rig"], spec["src"])
    arms = spec["arms"]
    hold = arms.get("hold")
    keys = []
    for f in sorted(set(frames) | {k for k in arms if k != "hold"}):
        r_l = arms.get(f, hold)
        if r_l is None or f > end:
            continue
        pose, hips = at(f)
        keys.append(K(f, raw=pose, hips=hips, R=r_l[0], L=r_l[1]))
    return dict(spec, end=end, keys=keys)


GG = (G_R, G_L)
DASH_ARMS = (DASH_R, mirror_spec(DASH_R))
OUT = az(70, -30)                       # fio para fora e para baixo (o da guarda)


def _reaction_clips():
    """hit, jump, fall, land, dash, block, die com o par (KitModel.TITAN_CLIPS)."""
    flung = both(A("sw", (-0.3, 0.04, 0.02), az(105, 48), lead=az(60, -30)))          # tranco: os dois abrem para fora e para trás
    mid = both(A("sw", (-0.3, -0.04, -0.08), az(88, 56), lead=OUT))
    up = both(A("sw", (-0.3, -0.02, 0.14), az(92, 64), lead=OUT))                     # impulso do pulo: machados sobem em V
    tuck = both(A("sw", (-0.33, 0.0, 0.0), az(98, 42), lead=OUT))
    fall_a = both(A("sw", (-0.34, 0.0, 0.04), az(95, 46), lead=OUT))
    fall_b = both(A("sw", (-0.32, 0.0, 0.12), az(92, 56), lead=OUT))
    low = both(A("sw", (-0.3, -0.08, -0.1), az(78, 34), lead=OUT))                    # pouso: mãos baixas, cabeças para fora e para cima
    trail = both(A("sw", (-0.2, 0.14, -0.2), az(158, 22), lead=(-0.75, 0.2, 0.62)))   # dash: os dois arrastados atrás
    trail_b = both(A("sw", (-0.22, 0.12, -0.16), az(150, 30), lead=(-0.75, 0.2, 0.62)))
    # guarda: os dois cruzados em X na frente do peito (o direito na frente), fios para fora
    cross = (A("sw", (0.1, -0.31, -0.12), az(-32, 50), lead=az(-80, 0)), A("sw", (-0.1, -0.23, -0.16), az(32, 50), lead=az(80, 0)))
    drop = both(A("sw", (-0.3, -0.04, -0.06), az(92, 26), lead=OUT))                  # joelhos cedem: os machados tombam para os lados
    # deitado de costas (root -76°: a frente do corpo aponta para cima): braços abertos, machados deitados para os lados, lâmina chata
    lie = both(A("sw", (-0.33, -0.05, 0.02), (-1, -0.1, 0.12), bend=(-60, -2), lead=(0, 0, -1)))
    lie_b = both(A("sw", (-0.33, -0.08, 0.02), (-1, -0.2, 0.12), bend=(-60, -2), lead=(0, 0, -1)))
    return {
        "hit_titan": D("hit", {1: GG, 2: flung, 3: flung, 6: mid, 8: GG, 11: GG}),
        "jump_titan": D("jump", {1: GG, 3: up, 8: tuck, 12: tuck}),
        "fall_titan": D("fall", {1: fall_a, 7: fall_b, 13: fall_a}),
        "land_titan": D("land", {1: low, 3: low, 6: mid, 8: GG}),
        "dash_titan": D("dash", {1: DASH_ARMS, 3: trail, 5: trail_b, 7: trail, 10: DASH_ARMS}),
        "block_titan": D("block", {"hold": cross}),
        "die_titan": D("die", {1: GG, 3: flung, 5: flung, 11: drop, 19: lie, 22: lie_b, 26: lie, 30: lie}),
    }


def _skill_clips():
    """Golpes de skill do Berserker que ainda tocavam o clipe comum com o par (EntityView.TITAN_SKILL_CLIP)."""
    high = both(A("sw", (-0.14, -0.04, 0.3), (-0.34, 0.36, 0.87), bend=(-70, -2), lead=(-0.2, -0.9, 0.4)))     # os dois no alto, por fora da cabeça
    back = both(A("sw", (-0.26, 0.1, -0.12), az(140, 30), lead=az(50, 0)))                                # recolhidos atrás, baixos
    rec = both(A("sw", (-0.04, -0.26, -0.18), az(14, 42), lead=az(60, -20)))                              # volta pela frente
    # --- salto (atk_leap, impacto 12): agacha com os dois atrás, sobe com os dois no alto, crava os dois abertos em V ---
    crash = both(A("sw", (-0.08, -0.36, -0.08), az(24, -8), bend=(-40, -2), lead=az(24, -98)))
    crash_b = both(A("sw", (-0.08, -0.34, -0.12), az(28, -10), bend=(-50, -2), lead=az(28, -100)))
    leap = D("atk_leap", {1: GG, 4: back, 7: high, 10: high, 12: crash, 16: crash_b, 22: GG})
    # --- investida (atk_charge, impacto 5): os dois apontados para a frente como chifres, fios para fora ---
    horn_in = both(A("sw", (-0.2, -0.12, -0.1), az(40, 16), lead=az(100, 0)))
    horn = both(A("sw", (-0.1, -0.35, -0.02), az(10, 8), bend=(-40, -2), lead=az(100, 0)))
    horn_b = both(A("sw", (-0.14, -0.33, -0.04), az(26, 6), bend=(-40, -2), lead=az(110, 0)))
    wide = both(A("sw", (-0.32, -0.06, -0.06), az(104, 22), lead=OUT))
    charge = D("atk_charge", {1: GG, 3: horn_in, 5: horn, 7: horn_b, 10: wide, 14: mid_guard(), 18: GG})
    # --- giro (atk_spin, impacto 8): o recolhimento e os braços esticados do giro comum, com os machados de 2 mãos ---
    def out(r_az, l_az, el=4):
        return (A("sw", az(r_az, el) * 0.37, az(r_az, el + 2), bend=(-30, -2), lead=az(r_az + 90, 0)),
                A("sw", az(l_az, el) * 0.37, az(l_az, el + 2), bend=(-30, -2), lead=az(l_az + 90, 0)))
    coil = (A("s", (0.2, -0.22, 0.04), az(-78, 46), lead=az(10, 0)), A("sw", (0.16, 0.14, -0.02), az(-160, 34), bend=(-60, -2), lead=az(-70, 0)))
    spin = D("atk_spin", {1: GG, 3: coil, 5: out(56, -124), "hold": out(80, -100), 11: out(88, -92), 13: out(120, -64, 2), 16: GG})
    # --- rajada (atk_flurry, impacto 5): três machadadas de cima alternadas (direito, esquerdo, direito) ---
    chop = A("sw", (-0.02, -0.36, -0.04), az(6, -6), bend=(-40, -2), lead=az(6, -96))
    cock = A("sw", (-0.22, 0.02, 0.2), (-0.4, 0.4, 0.82), bend=(-70, -2), lead=(-0.2, -0.9, 0.4))
    rest = A("sw", (-0.3, 0.06, -0.02), az(118, 30), lead=az(40, 0))                 # o outro abre para o lado (contrapeso)
    ready = A("sw", (-0.26, -0.1, -0.12), az(70, 50), lead=OUT)
    M = mirror_spec
    flurry = D("atk_flurry", {1: GG, 3: (cock, M(ready)), 5: (chop, M(rest)), 7: (rest, M(cock)), 9: (rest, M(chop)), 11: (cock, M(rest)),
                              13: (chop, M(rest)), 17: (rec[0], M(ready)), 21: GG})
    # --- rasgar (atk_claw, impacto 6): os dois no alto abertos e descem cruzando em X ---
    rear = both(A("sw", (-0.2, -0.02, 0.26), (-0.5, 0.2, 0.84), bend=(-70, -2), lead=(-0.3, -0.8, 0.5)))
    rake = (A("sw", (0.08, -0.34, -0.1), az(-30, -10), bend=(-40, -2), lead=az(-110, -30)),
            A("sw", (-0.08, -0.3, -0.2), az(30, -14), bend=(-40, -2), lead=az(110, -30)))
    rake_b = (A("sw", (0.2, -0.28, -0.12), az(-62, -8), lead=az(-150, -20)), A("sw", (-0.2, -0.24, -0.22), az(62, -12), lead=az(150, -20)))
    claw = D("atk_claw", {1: GG, 4: rear, 6: rake, 10: rake_b, 15: rec, 19: GG})
    # --- arremesso (atk_throw, impacto 7): o direito vai atrás no alto e desce à frente; o esquerdo aponta e abre ---
    t_cock = A("sw", (-0.16, 0.1, 0.24), (-0.3, 0.6, 0.74), bend=(-80, -2), lead=(-0.2, -0.9, 0.4))
    t_aim = A("sw", (0.16, -0.26, -0.02), az(-20, 30), lead=az(-70, -20))
    t_mid = A("sw", (-0.14, -0.2, 0.2), az(10, 50), bend=(-60, -2), lead=az(10, -40))
    t_rel = A("sw", (-0.02, -0.36, -0.02), az(4, -10), bend=(-40, -2), lead=az(4, -100))
    t_fol = A("sw", (0.1, -0.3, -0.14), az(-30, -14), lead=az(-30, -104))
    throw = D("atk_throw", {1: GG, 4: (t_cock, t_aim), 6: (t_mid, t_aim), 7: (t_rel, M(rest)), 11: (t_fol, M(rest)), 16: GG})
    # --- brado (shout, impacto 7): encolhe com os dois baixos e abre os dois no alto, peito para fora ---
    hunch = both(A("sw", (-0.16, -0.2, -0.14), az(60, 20), lead=OUT))
    roar = both(A("sw", (-0.32, 0.02, 0.1), az(100, 55), lead=az(40, -20)))
    roar_b = both(A("sw", (-0.32, 0.02, 0.13), az(100, 62), lead=az(40, -20)))
    shout = D("shout", {1: GG, 4: hunch, 7: roar, 10: roar_b, 13: roar, 16: mid_guard(), 21: GG})
    # --- força (buff_power, impacto 7): cruza os dois no peito e ergue os dois para o céu ---
    cross = (A("sw", (0.12, -0.3, -0.02), az(-30, 60), lead=az(-80, 0)), A("sw", (-0.12, -0.22, -0.06), az(30, 60), lead=az(80, 0)))
    sky = both(A("sw", (-0.16, -0.02, 0.3), (-0.4, 0.1, 0.91), bend=(-70, -2), lead=(-0.9, -0.3, 0.2)))
    power = D("buff_power", {1: GG, 4: cross, 7: sky, 12: sky, 16: mid_guard(), 20: GG})
    return {"atk_titan_leap": leap, "atk_titan_charge": charge, "atk_titan_spin": spin, "atk_titan_flurry": flurry, "atk_titan_claw": claw,
            "atk_titan_throw": throw, "shout_titan": shout, "buff_power_titan": power}


def mid_guard():
    return both(A("sw", (-0.3, -0.04, -0.08), az(88, 56), lead=OUT))


def build_clips():
    ka = _cleave_keys()
    two = dict(wr="axe2h", wl="axe2h")
    return {"atk_titan_a": dict(end=22, keys=ka, **two),
            "atk_titan_b": dict(end=22, keys=mirror_keys(ka), **two),
            "atk_titan_x": dict(end=22, keys=_cross_keys(), **two),
            "atk_titan_slam": dict(end=24, keys=_slam_keys(), **two),
            "idle_titan": dict(end=1, keys=[G(1)], tame=False, **two),
            "run_titan": dict(end=1, keys=[K(1, RUN_T, RUN_HIPS, RUN_R, mirror_spec(RUN_R))], tame=False, **two),
            **_reaction_clips(), **_skill_clips()}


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
    build_sources(base["rig"], sex)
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
    clips = dict(clips)
    for name, n, fn in (("idle_titan", 48, ck.titan_idle_pose), ("run_titan", 16, ck.titan_run_pose)):
        if name in clips:                 # laços: a folha mostra o ciclo inteiro como o chibi_kit.animate_titan o monta
            carry = clips[name][1][0][1]
            clips[name] = (n + 1, [(f, *fn(carry, math.tau * (f - 1) / n)) for f in range(1, n + 2)])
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
            if "src" in spec:
                spec = derive(S, spec)
            data[sex][clip] = (spec["end"], w3.solve_clip(S, clip, spec))
    if arg("--shots"):
        shots(S, data[sexes[-1]], arg("--shots"), only)
    if "--dry" in ARGS or only or len(sexes) < 2:
        return
    write({"male": data["male"], "female": data["female"]})


if __name__ == "__main__":
    run()
