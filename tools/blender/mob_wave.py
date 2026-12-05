"""Monstros humanoides do kit: os clipes novos das ondas 2 e 3 da auditoria de golpes (anim-audit-2026-12-05.md) por cima
do chibi_kit.mob_clips, sem editar o chibi_kit (onda 5, 2026-12-05).

O chibi_kit.mob_clips monta o jogo de clipes do kit (animate + animate_combat + animate_v3), copia o golpe da arma para
"attack" (impacto no quadro 5) e apaga o resto. Os clipes das ondas 2/3 (wave2_clips_data / wave3_clips_data) só entravam
nos kits de jogador. Aqui `mob_clips` embrulha o do kit: logo depois do animate_v3 (antes da cópia para "attack") grava

  - die        = morte com tranco (onda 3) em TODO humanoide; depois o pouso é adiantado (DIE_REMAP: deitado no quadro 17
                 = 0,67 s em vez do 19 = 0,75 s; o clipe continua com 30 quadros), porque o corpo começa a sumir aos 0,7 s;
  - atk_spin   = giro com recolhimento e braços esticados (onda 3; impacto no 8, igual) - só fica em quem guarda o clipe
                 (chefes, MOB_BOSS_KEEP, e quem o pede em extra_keep);
  - arco       = atk_bow / atk_shoot_multi / atk_bow_charge da onda 2 (corpo de lado, arco esticado; sem a flecha: o osso
                 arrow.R só existe no kit do Ranger);
  - duas mãos  = atk_2h (golpe de cima, impacto 10) e a varrida atk_sweep_2h gravada COM O NOME atk_sweep (impacto 8, as
                 mesmas marcas de MOB_RETIME: 5 = preparo, 7 = meio do arco), para sword2h / mace2h / axe2h;
  - machado    = atk_axe_a/b (talho de uma mão, impacto 5): o "attack" do machado de uma mão (sem escudo) sai do atk_axe_a,
                 com a duração de antes (AXE_ATTACK_END).

Nenhum quadro de impacto muda (EntityView.IMPACT_FRAME): "attack" continua no 5, os clipes de chefe nos quadros do kit.
As poses foram resolvidas para o corpo comum (male/female); corpos de monstro (troll, brute, os de Lumeria) usam as do
"male": a mão de baixo pode ficar a alguns centímetros do cabo, como já acontecia com os clipes antigos.

MOB_WAVE=0 no ambiente = clipes de antes (comparação A/B).
"""
import os

import chibi_kit as ck

TWO_HAND = ("sword2h", "mace2h", "axe2h")
BOW_CLIPS = ("atk_bow", "atk_shoot_multi", "atk_bow_charge")
# morte: quadro do clipe da onda 3 -> quadro no monstro (o trecho joelhos -> chão corre mais; fim do clipe igual)
DIE_REMAP = ((1.0, 1.0), (11.0, 10.0), (19.0, 17.0), (22.0, 20.0), (26.0, 24.0), (30.0, 30.0))
DIE_DOWN_FRAME = 17          # 1º quadro deitado (0,67 s a 24 fps)
AXE_ATTACK_END = 14          # o "attack" do machado de uma mão saía do atk_1h_a com 14 quadros; o talho novo tem 12: o clipe mantém a duração


def enabled():
    return os.environ.get("MOB_WAVE", "1") != "0"


def data_sex(sex):
    return "female" if sex == "female" else "male"


def attack_of(weapon, offhand):
    """Clipe do kit que vira o "attack" quando quem chama não escolheu um (None = a tabela do kit, MOB_ATTACK)."""
    if weapon == "axe" and offhand != "shield":
        return "atk_axe_a"
    return None


def _put(rig, data, src, dst=None):
    end, keys = data[src]
    ck._pose_action(rig, dst or src, [(f, dict(pose), hips) for f, pose, hips in keys], end)


def inject(rig, sex, weapon=None, offhand=None):
    """Grava os clipes novos no jogo completo do kit (chamar depois do animate_v3)."""
    import wave2_clips_data
    import wave3_clips_data
    w2 = wave2_clips_data.SOLVED[data_sex(sex)]
    w3 = wave3_clips_data.SOLVED[data_sex(sex)]
    _put(rig, w3, "die")
    _put(rig, w3, "atk_spin")
    if weapon == "bow":
        for name in BOW_CLIPS:
            _put(rig, w2, name)
    if weapon in TWO_HAND:
        _put(rig, w2, "atk_2h")
        _put(rig, w2, "atk_sweep_2h", "atk_sweep")
    if weapon == "axe":
        _put(rig, w2, "atk_axe_a")
        _put(rig, w2, "atk_axe_b")


def remap(rig, name, pts):
    """Remapeia o tempo das chaves de um clipe por trechos (pts = ((quadro antes, quadro depois), ...), crescente)."""
    tr = ck._tracks(rig)
    if name not in tr:
        return
    act = tr[name].strips[0].action

    def g(x):
        if x <= pts[0][0]:
            return pts[0][1] + (x - pts[0][0])
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            if x <= a1:
                return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
        return pts[-1][1] + (x - pts[-1][0])
    for fc in ck._fcurves(act):
        for kp in fc.keyframe_points:
            hl, hr = kp.handle_left.x, kp.handle_right.x
            kp.co.x = g(kp.co.x)
            kp.handle_left.x = g(hl)
            kp.handle_right.x = g(hr)
        fc.update()


def mob_clips(rig, weapon=None, offhand=None, attack=None, boss=False, extra_keep=(), sex="male"):
    """chibi_kit.mob_clips com os clipes das ondas 2/3 (ver o topo do arquivo). Mesmos argumentos + sex."""
    if not enabled():
        return ck.mob_clips(rig, weapon, offhand, attack, boss=boss, extra_keep=extra_keep)
    v3 = ck.animate_v3

    def v3_wave(r):
        v3(r)
        inject(r, sex, weapon, offhand)
    ck.animate_v3 = v3_wave
    try:
        ck.mob_clips(rig, weapon, offhand, attack or attack_of(weapon, offhand), boss=boss, extra_keep=extra_keep)
    finally:
        ck.animate_v3 = v3
    remap(rig, "die", DIE_REMAP)
    if not attack and attack_of(weapon, offhand) == "atk_axe_a":
        pad(rig, "attack", AXE_ATTACK_END)


def pad(rig, name, end):
    """Estica o fim de um clipe (a última pose fica parada) até o quadro `end`."""
    tr = ck._tracks(rig)
    strip = tr[name].strips[0]
    act = strip.action
    if act.frame_range[1] >= end:
        return
    act.use_frame_range = True
    act.frame_range = (1, end)
    strip.action_frame_end = end
    strip.frame_end = end
