"""Poses dos clipes da onda 5 da auditoria de golpes (production/qa/anim-audit-2026-12-05.md, A6): o par de golpes básicos das
GARRAS do Berserker Punhos, atk_claw_a (direita) e atk_claw_b (esquerda, espelho). Só no kit do Berserker.

    blender -b --factory-startup --python tools/blender/wave5_clips_solve.py                 (resolve e grava wave5_clips_data.py)
    blender -b --factory-startup --python tools/blender/wave5_clips_solve.py -- --dry        (só o relatório)
    ... -- [--dry] --shots=<pasta ABSOLUTA> [--clips=a,b] [--step=1] [--sex=male] [--tag=_x] [--ground]
                                (folha por clipe: câmera do jogo 52° de frente e de costas, lado, frente; impacto com fundo amarelo)

Mesmo vocabulário do wave2/wave3_clips_solve.py (K, A, T; mãos por ALVO resolvidas por FK no rig do kit). O que este tem a mais:
a garra de cada mão tem o SEU eixo (medido na malha do kit: lâminas = da mão para as pontas; `lead` = costas da mão, a normal do
leque de lâminas), então `lead=(0, 0, 1)` deita o leque (as três lâminas lado a lado vistas de cima, não empilhadas num risco).
O resultado vai para wave5_clips_data.py, lido por chibi_kit.animate_wave5. Mudou uma chave: rode de novo, refaça os kits do
Berserker (chibi_kit.W5_CLASSES) e `--import`.

POR QUE (auditoria A6): com garras o básico era o atk_dual_a/b, corte de lâmina: a mão passa na altura do peito por baixo do
disco da cabeça e a guarda (READY) deixa as lâminas apontando para CIMA: da câmera do jogo as garras sumiam atrás da aba do
elmo em 6 de 8 quadros. Aqui o golpe é um soco-rasgo: recolhe a garra ao lado do quadril, PARA FORA do corpo (as lâminas já
apontam para a frente e aparecem ao lado do disco da cabeça), estoca para a frente e para fora com o braço esticado (as pontas
passam do disco da cabeça à frente) e rasga para dentro e para baixo; a outra garra fica armada do outro lado, também para fora.
O lado do golpe é o do atk_dual_a/b (a: a garra direita vai da direita para a esquerda; b: espelho), impacto 5 e preparo 3 iguais.

Convenções: personagem olha para -Y, direita dele = -X. Tronco: `yaw` + = vira para a ESQUERDA dele.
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
from wave2_clips_solve import A, K, T, az, mirror_keys, R, ARGS, arg, LUNGE, DEEP_R, BACK_R

UP = (0, 0, 1)


def _claw_keys():
    return [
        K(1, raw=R),
        # 3 = recolhe: garra direita ao lado do quadril, fora do corpo, lâminas para a frente; tronco torcido para a direita,
        # peso atrás; a esquerda em guarda à frente e para fora
        K(3, T((0, -30), (0, -10), (-4, 28), hy=-10), (0.0, -0.03, -0.05),
          A("sw", (-0.24, 0.08, -0.12), az(22, 6), bend=(-125, -40), lead=UP),
          A("sw", (0.2, -0.2, -0.04), az(-30, 24), lead=UP), legs=BACK_R),
        # 4 = borrão: a garra já a meio caminho, ainda por fora
        K(4, T((6, -6), (2, -2), (-4, 6), hy=-2), (0, -0.03, 0.05),
          A("sw", (-0.22, -0.12, -0.04), az(16, 2), lead=UP),
          A("sw", (0.22, -0.1, -0.08), az(-34, 16), lead=UP), legs=LUNGE),
        # 5 = IMPACTO: braço esticado para a frente e para fora, lâminas deitadas apontando para a frente; passo fundo; a
        # esquerda recua para o lado do quadril esquerdo (armada para o golpe b)
        K(5, T((16, 24), (4, 8), (-8, -24), hy=8), (0.02, -0.06, 0.17),
          A("sw", (-0.14, -0.3, 0.0), az(8, -2), bend=(-30, -2), lead=UP),
          A("sw", (0.24, 0.08, -0.12), az(-26, 6), bend=(-125, -40), lead=UP), legs=DEEP_R),
        # 7 = rasga: a garra desce e cruza para dentro (as pontas ainda à frente), o tronco segue girando
        K(7, T((18, 30), (4, 10), (-8, -28), hy=12), (0.03, -0.07, 0.18),
          A("sw", (0.04, -0.28, -0.16), az(-24, -16), bend=(-60, -2), lead=UP),
          A("sw", (0.24, 0.06, -0.1), az(-28, 8), lead=UP), legs=DEEP_R),
        # 9 = recolhe pela frente
        K(9, T((8, 10), (2, 4), (-6, -10), hy=4), (0.01, -0.03, 0.08),
          A("sw", (-0.06, -0.2, -0.1), az(0, 20)), A("sw", (0.2, -0.02, -0.06), az(-22, 22)), legs=LUNGE),
        K(12, raw=R),
    ]


def build_clips():
    ka = _claw_keys()
    return {"atk_claw_a": dict(end=12, keys=ka, wr="claw_r", wl="claw_l"),
            "atk_claw_b": dict(end=12, keys=mirror_keys(ka), wr="claw_r", wl="claw_l")}


CLIPS = build_clips()
SHOW = {"atk_claw_a": ("wpn_main_claw", "wpn_off_claw"), "atk_claw_b": ("wpn_main_claw", "wpn_off_claw")}


def claw_axes(base, hand):
    """(eixo das lâminas, alcance, costas da mão) da garra comum do kit nessa mão, medidos na malha em repouso."""
    import numpy as np
    side = ".R" if hand == "main" else ".L"
    g = Vector(ck.hand_center(base, side))
    o = bpy.data.objects["wpn_%s_claw" % hand]
    co = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) - np.array(g)
    d = np.linalg.norm(co, axis=1)
    reach = float(d.max())
    tips = co[d > reach * 0.9]
    axis = Vector(tips.mean(axis=0)).normalized()
    far = co[d > reach * 0.45]                                   # só as lâminas: o leque é quase plano
    far = far - far.mean(axis=0)
    _w, vec = np.linalg.eigh(far.T @ far)
    n = Vector(vec[:, 0])
    n = (n - axis * n.dot(axis)).normalized()
    wrist = Vector(base["j"]["wrist" + side])
    out = Vector((-1.0 if side == ".R" else 1.0, 0, 0))          # costas da mão: para fora do corpo no repouso
    if n.dot(out) < 0:
        n = -n
    print("garra %s eixo=(%.2f %.2f %.2f) alcance=%.2f costas=(%.2f %.2f %.2f) pulso->mao=(%.2f %.2f %.2f)" % (
        hand, *axis, reach, *n, *(g - wrist)))
    return (axis, reach, n)


def setup(sex):
    S = ac.setup(sex)
    base = S["base"]
    mats = ck._kit_mats()
    ck.kit_weapon(base, "claw", "main", mats)
    ck.kit_weapon(base, "claw", "off", mats)
    w3.WPN["claw_r"] = claw_axes(base, "main")
    w3.WPN["claw_l"] = claw_axes(base, "off")
    return S


def write(data):
    lines = ['"""GERADO por wave5_clips_solve.py: poses resolvidas dos clipes da onda 5 da auditoria de golpes (garras). Não edite à mão."""',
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
    with open(os.path.join(HERE, "wave5_clips_data.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("gravado wave5_clips_data.py")


def shots(S, clips, out_dir, only):
    w3.SHOW.update(SHOW)
    w3.shots(S, clips, out_dir, only)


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
