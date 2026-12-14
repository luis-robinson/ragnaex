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

Pés no chão (2026-12-14): o giro recolhe com o quadril 8 cm mais baixo e as pernas curtas do chibi quase não encurtam com o
dobrar desenhado, então as botas desciam 4-8 cm abaixo de onde ficam paradas (quadros 2-15). `plant_feet` (chamado no fim
do mob_clips e de novo no mob_kit.humanoid, depois da postura) dobra mais os joelhos quadro a quadro, com o tornozelo na
altura do quadro 1 e a sola na inclinação do quadro 1: o agachamento do tronco fica, só as pernas mudam (PLANT_CLIPS).
Segunda passada (2026-12-14): o mesmo defeito existe em quase todo clipe que agacha (cast_nature até 23 cm, pouso do atk_leap
21 cm, cast_shadow, cast_channel, buff_guard, cast_ground...; levantamento em production/qa/evidence/anim-wave5/
fix-2026-12-14/wave2/). Agora plant_feet vale para TODOS os clipes do rig menos PLANT_SKIP (die, run, idle), e o
mob_kit.build_all o chama uma última vez logo antes de exportar cada humanoide (pega os clipes que cada modelo cria depois
do mob_clips: cópias com outro tempo, gestos de chefe, postura, quadril esticado). Só desce -> chão: quadro com o pé acima
da referência (o ar do salto, a passada da investida) fica como está. dash / atk_charge / jump medem contra o idle
(PLANT_IDLE_REF), porque o quadro 1 deles já tem um calcanhar no ar ou os pés afundados.

MOB_WAVE=0 no ambiente = clipes de antes (comparação A/B). MOB_PLANT=0 = sem os pés no chão (A/B só disso); MOB_PLANT=spin =
só o atk_spin, como na primeira passada.
"""
import math
import os

import chibi_kit as ck

TWO_HAND = ("sword2h", "mace2h", "axe2h")
BOW_CLIPS = ("atk_bow", "atk_shoot_multi", "atk_bow_charge")
# morte: quadro do clipe da onda 3 -> quadro no monstro (o trecho joelhos -> chão corre mais; fim do clipe igual)
DIE_REMAP = ((1.0, 1.0), (11.0, 10.0), (19.0, 17.0), (22.0, 20.0), (26.0, 24.0), (30.0, 30.0))
DIE_DOWN_FRAME = 17          # 1º quadro deitado (0,67 s a 24 fps)
PLANT_CLIPS = None           # clipes em que os pés são presos ao chão (plant_feet); None = todos os do rig menos PLANT_SKIP
# fora: a morte (o corpo deita e afunda de propósito), a corrida (ciclo: o quadro 1 tem um pé no ar e nada desce abaixo do
# chão) e o idle (respiração, <= 2 cm)
PLANT_SKIP = ("die", "run", "idle")
# clipes que começam em passada ou agachados (um calcanhar levantado ou os dois pés já afundados no quadro 1): o chão deles é
# o tornozelo do quadro 1 do idle, e o quadro 1 também é corrigido
PLANT_IDLE_REF = ("dash", "atk_charge", "jump")
PLANT_EPS = 0.002            # tornozelo até 2 mm abaixo da referência não conta
PLANT_BLEND = 0.015          # a sola vai da inclinação do clipe à da referência nos primeiros 1,5 cm de descida (sem estalo no pé)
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
    plant_feet(rig)


def plant_feet(rig, clips=None):
    """Prende os pés ao chão nos clipes `clips` (None = PLANT_CLIPS; PLANT_CLIPS None = todos menos PLANT_SKIP): em cada quadro
    em que um tornozelo desce abaixo da altura que tem no quadro 1 do próprio clipe (a guarda; nos de PLANT_IDLE_REF, no quadro
    1 do idle), a perna dobra mais (coxa X/Z + canela X, o menor ajuste que põe o tornozelo no mesmo lugar em planta, na altura
    da referência) e o pé fica com a sola da referência, só girada em volta do eixo vertical como o clipe girou (misturada com
    a do clipe nos primeiros PLANT_BLEND m). Quadro com o pé NO AR (acima da referência: salto, passada) não é tocado.
    Quadril, tronco, braços, duração e impacto não mudam; as seis curvas das pernas ganham chave em todo quadro.
    Sem nada a corrigir não grava nada (chamar duas vezes dá o mesmo clipe). Devolve {clipe: (quadros mexidos, pior descida em m)}."""
    import bpy
    from mathutils import Euler, Matrix, Quaternion
    out = {}
    if os.environ.get("MOB_PLANT", "1") == "0":
        return out
    ad = rig.animation_data
    tracks = ck._tracks(rig)
    bones = rig.data.bones
    legs = [("thigh" + s, "shin" + s, "foot" + s) for s in (".R", ".L")]
    if any(b not in bones for leg in legs for b in leg):
        return out
    rel = {b: bones[b].parent.matrix_local.inverted() @ bones[b].matrix_local for leg in legs for b in leg}
    sc = bpy.context.scene
    frame0 = sc.frame_current
    muted = [(t, t.mute) for t in ad.nla_tracks]
    for t, _m in muted:
        t.mute = True
    if clips is None:
        clips = ("atk_spin",) if os.environ.get("MOB_PLANT") == "spin" else PLANT_CLIPS
    if clips is None:
        clips = [n for n in tracks if n not in PLANT_SKIP]

    def use(name):
        act = tracks[name].strips[0].action
        ad.action = act
        try:
            if act.slots:
                ad.action_slot = act.slots[0]
        except Exception:
            pass
        return act

    idle_ref = {}
    if "idle" in tracks and any(n in PLANT_IDLE_REF for n in clips):
        use("idle")
        sc.frame_set(1)
        bpy.context.view_layer.update()
        for _thigh, _shin, foot in legs:
            idle_ref[foot] = rig.pose.bones[foot].matrix.copy()
    for name in clips:
        if name not in tracks:
            continue
        act = use(name)
        end = int(round(act.frame_range[1]))
        samples = []
        for f in range(1, end + 1):                                  # pose de antes, quadro a quadro
            sc.frame_set(f)
            bpy.context.view_layer.update()
            S = {}
            for thigh, shin, foot in legs:
                S[thigh] = rig.pose.bones[thigh].matrix_basis.copy()
                S[shin] = rig.pose.bones[shin].matrix_basis.copy()
                S[foot] = rig.pose.bones[foot].matrix_basis.copy()
                S["par" + thigh] = rig.pose.bones[thigh].parent.matrix.copy()
            samples.append(S)
        new = []
        moved, worst = 0, 0.0
        ref = dict(idle_ref) if name in PLANT_IDLE_REF else {}
        own = not ref                                                # referência = quadro 1 do próprio clipe
        for f, S in zip(range(1, end + 1), samples):
            N = {}
            for thigh, shin, foot in legs:
                base_th = S["par" + thigh] @ rel[thigh]
                m_ft0 = base_th @ S[thigh] @ rel[shin] @ S[shin] @ rel[foot] @ S[foot]
                if f == 1 and own:
                    ref[foot] = m_ft0.copy()
                a0 = m_ft0.to_translation()
                sink = ref[foot].to_translation().z - a0.z
                if sink <= PLANT_EPS:
                    N[thigh], N[shin], N[foot] = S[thigh], S[shin], S[foot]
                    continue
                moved += 1
                worst = max(worst, sink)
                tgt = a0.copy()
                tgt.z = ref[foot].to_translation().z
                e_th = S[thigh].to_euler("XYZ")
                e_sh = S[shin].to_euler("XYZ")

                def leg(v):
                    b_th = Euler((e_th.x + v[0], e_th.y, e_th.z + v[1]), "XYZ").to_matrix().to_4x4()
                    b_sh = Euler((e_sh.x + v[2], e_sh.y, e_sh.z), "XYZ").to_matrix().to_4x4()
                    return b_th, b_sh, base_th @ b_th @ rel[shin] @ b_sh

                def cost(v):
                    e = (leg(v)[2] @ rel[foot]).to_translation() - tgt
                    over = min(0.0, e_sh.x + v[2])                   # joelho não dobra ao contrário
                    return e.length_squared + over * over + 1e-6 * (v[0] * v[0] + 4.0 * v[1] * v[1] + v[2] * v[2])

                v = [0.0, 0.0, 0.0]
                c = cost(v)
                step = math.radians(8.0)
                while step > math.radians(0.01):
                    better = False
                    for i in range(3):
                        for sgn in (-1.0, 1.0):
                            u = list(v)
                            u[i] += sgn * step
                            cu = cost(u)
                            if cu < c - 1e-14:
                                v, c, better = u, cu, True
                    if not better:
                        step *= 0.5
                b_th, b_sh, m_sh = leg(v)
                # sola: a do quadro 1, girada em volta do eixo vertical o que o pé girou no clipe (torção em Z da diferença)
                q = (m_ft0.to_3x3() @ ref[foot].to_3x3().inverted()).to_quaternion()
                tw = Quaternion((q.w, 0.0, 0.0, q.z))
                tw = tw.normalized() if tw.magnitude > 1e-6 else Quaternion()
                r_ft = tw.to_matrix() @ ref[foot].to_3x3()
                w = (sink - PLANT_EPS) / PLANT_BLEND
                if w < 1.0:
                    r_ft = m_ft0.to_3x3().to_quaternion().slerp(r_ft.to_quaternion(), max(0.0, w)).to_matrix()
                N[thigh], N[shin] = b_th, b_sh
                N[foot] = ((m_sh @ rel[foot]).to_3x3().inverted() @ r_ft).to_4x4()
            new.append(N)
        if moved:
            prev = {}
            for f, N in zip(range(1, end + 1), new):
                for b, m in N.items():
                    pb = rig.pose.bones[b]
                    if pb.rotation_mode == "QUATERNION":
                        qn = m.to_quaternion()
                        if b in prev and prev[b].dot(qn) < 0.0:
                            qn.negate()
                        prev[b] = qn
                        pb.rotation_quaternion = qn
                        pb.keyframe_insert("rotation_quaternion", frame=f)
                    else:
                        e = m.to_euler("XYZ", prev[b]) if b in prev else m.to_euler("XYZ")
                        prev[b] = e
                        pb.rotation_euler = e
                        pb.keyframe_insert("rotation_euler", frame=f)
            out[name] = (moved, worst)
            print("plant_feet", rig.name, name, "pernas-quadro=%d pior=%.3f" % (moved, worst))
    ad.action = None
    for t, m in muted:
        t.mute = m
    sc.frame_set(frame0)
    ck._reset_pose(rig)
    return out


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
