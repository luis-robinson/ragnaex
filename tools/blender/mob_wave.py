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

Terceira passada (2026-12-14, levantamento em .../fix-2026-12-14/wave3/):
  - arma no chão: a maça do Chefe dos Bandidos entrava 0,63 m no chão no cast_nature, e o mesmo em 34 modelos (armas de duas
    mãos e cajados dos chefes nos clipes que agacham, escudos e arcos compridos até no idle/run). `clear_held`, chamado no
    mob_kit.build_all antes de exportar, gira o osso da peça no máximo HELD_CAP graus por quadro, nunca para trás do tronco,
    com rampa nos quadros vizinhos e chave em todo quadro; o que o teto não livra continua abaixo do chão (a câmera de 52
    graus quase não vê) - a 1ª versão, de giro livre, trocava o chão por poses erradas.
  - pés que flutuam: quando o quadril SOBE (cast_holy até 20 cm, buff_focus, cast_nature, summon...) os dois pés subiam junto,
    porque a perna do chibi já está reta. plant_feet(floats=True) (só na passada final do build_all) trata o quadro em que os
    DOIS tornozelos ficam acima da guarda, fora dos clipes de FLOAT_SKIP: os dois pés descem o que o mais baixo está acima
    dela - a perna estica o que tem (joelho dobrado) e o pé faz ponta (até FLOAT_TOE_MAX graus). O quadril não muda, então
    o que passa do alcance da perna CONTINUA no ar (cast_holy: ~10 cm de 12); zerar isso pede baixar o quadril do clipe.
    MOB_FLOAT=0 = sem isto.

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
# pés que FLUTUAM (2026-12-14, 3ª passada): clipes em que os dois pés saem do chão DE PROPÓSITO (salto, bote, passada da
# investida, o pulo do atk_finisher antes da pancada) - nos outros, quadro com os DOIS tornozelos acima da guarda desce
HELD_HANDS = ("hand.R", "hand.L")
HELD_CAP = 35.0              # clear_held: giro máximo por quadro, em graus (o que faltar fica abaixo do chão)
HELD_RAMP = 2                # quadros vizinhos de cada lado que entram/saem do giro em rampa
HELD_BACK = 0.10             # arma: o centro da peça pode ir até tanto para trás (m); escudo: nada
HELD_EPS = 0.005             # peça até 5 mm abaixo do chão não conta
HELD_LOG = []
FLOAT_SKIP = PLANT_SKIP + ("jump", "fall", "land", "atk_leap", "pounce", "dash", "atk_charge", "atk_finisher")
FLOAT_TOE_MAX = 25.0         # ponta de pé: no máximo tantos graus (o pé do chibi é curto: 25 graus dão ~1,5 cm, 60 dariam 2,5 e
                             # o pé ficava em pé); o que faltar fica no ar e sai no relatório
FLOAT_EPS = 0.002            # os dois pés até 2 mm acima da guarda não contam
FLOAT_LOG = []               # (rig, clipe, quadros, quanto desceu, quanto faltou) da última montagem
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


def plant_feet(rig, clips=None, floats=False):
    """Prende os pés ao chão nos clipes `clips` (None = PLANT_CLIPS; PLANT_CLIPS None = todos menos PLANT_SKIP): em cada quadro
    em que um tornozelo desce abaixo da altura que tem no quadro 1 do próprio clipe (a guarda; nos de PLANT_IDLE_REF, no quadro
    1 do idle), a perna dobra mais (coxa X/Z + canela X, o menor ajuste que põe o tornozelo no mesmo lugar em planta, na altura
    da referência) e o pé fica com a sola da referência, só girada em volta do eixo vertical como o clipe girou (misturada com
    a do clipe nos primeiros PLANT_BLEND m). Quadro com o pé NO AR (acima da referência: salto, passada) não é tocado.
    Quadril, tronco, braços, duração e impacto não mudam; as seis curvas das pernas ganham chave em todo quadro.
    Sem nada a corrigir não grava nada (chamar duas vezes dá o mesmo clipe). Devolve {clipe: (quadros mexidos, pior descida em m)}."""
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix, Quaternion, Vector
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
    floats = floats and os.environ.get("MOB_FLOAT", "1") != "0" and os.environ.get("MOB_PLANT") != "spin"
    # sola de cada pé (pontas de pé dos pés que flutuam): vértices que pesam >= 0,5 no osso do pé, no espaço do osso em
    # repouso (só a rotação: pontos em volta do tornozelo); toes = para onde os dedos apontam; a altura da sola no chão
    # (sole0) sai do quadro de referência de cada clipe
    feet_pts, toes = {}, {}
    if floats:
        inv_w = rig.matrix_world.inverted()
        for _thigh, _shin, foot in legs:
            rest = bones[foot].matrix_local
            cloud = []
            for o in sc.objects:
                if o.type != "MESH" or foot not in o.vertex_groups or not any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers):
                    continue
                gi = o.vertex_groups[foot].index
                to_bone = rest.inverted() @ inv_w @ o.matrix_world
                for vert in o.data.vertices:
                    if any(g.group == gi and g.weight >= 0.5 for g in vert.groups):
                        cloud.append(to_bone @ vert.co)
            if len(cloud) >= 8:
                feet_pts[foot] = np.array([list(c) for c in cloud])
                mid = sum(cloud, Vector()) / len(cloud)
                toes[foot] = mid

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
        soles = {}
        ref = dict(idle_ref) if name in PLANT_IDLE_REF else {}
        own = not ref                                                # referência = quadro 1 do próprio clipe
        can_float = floats and name not in FLOAT_SKIP and not act.get("mob_floated")
        if can_float:
            act["mob_floated"] = 1                                   # uma vez só por clipe (a ponta de pé somaria)
        lowered, top, left, did, tip = 0, 0.0, 0.0, 0, 0.0
        for f, S in zip(range(1, end + 1), samples):
            N = {}
            pre = {}
            for thigh, shin, foot in legs:
                base_th = S["par" + thigh] @ rel[thigh]
                m_ft0 = base_th @ S[thigh] @ rel[shin] @ S[shin] @ rel[foot] @ S[foot]
                if f == 1 and own:
                    ref[foot] = m_ft0.copy()
                if f == 1 and can_float and foot in feet_pts:
                    r0 = np.array(ref[foot].to_3x3())
                    soles[foot] = (feet_pts[foot], ref[foot].to_translation().z + float((feet_pts[foot] @ r0.T)[:, 2].min()))
                pre[foot] = (base_th, m_ft0)
            # os DOIS pés acima da guarda num gesto de chão: os dois descem o que o mais baixo está acima dela
            drop = min(pre[foot][1].to_translation().z - ref[foot].to_translation().z for _t, _s, foot in legs) if can_float else 0.0
            if drop <= FLOAT_EPS:
                drop = 0.0
            else:
                lowered += 1
                top = max(top, drop)
            for thigh, shin, foot in legs:
                base_th, m_ft0 = pre[foot]
                a0 = m_ft0.to_translation()
                sink = ref[foot].to_translation().z - a0.z
                if not drop and sink <= PLANT_EPS:
                    N[thigh], N[shin], N[foot] = S[thigh], S[shin], S[foot]
                    continue
                tgt = a0.copy()
                if drop:
                    tgt.z = a0.z - drop
                else:
                    moved += 1
                    worst = max(worst, sink)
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
                if drop:
                    # a perna estica o que dá (quase nada: o chibi já está de perna reta) com a sola do clipe; o que falta
                    # é ponta de pé: o pé gira em volta do tornozelo, dedos para baixo, até a sola tocar onde tocaria
                    ank = (m_sh @ rel[foot]).to_translation()
                    gain = a0.z - ank.z
                    r_ft = m_ft0.to_3x3()
                    deg, gap = 0.0, 0.0
                    if foot in soles:
                        pts, sole0 = soles[foot]
                        low = lambda r: ank.z + float((pts @ np.array(r).T)[:, 2].min())
                        want = max(a0.z + float((pts @ np.array(r_ft).T)[:, 2].min()) - drop, sole0)
                        toe = r_ft @ toes[foot]
                        toe.z = 0.0
                        if low(r_ft) > want + 0.001 and toe.length > 1e-4:
                            axis = Vector((0.0, 0.0, 1.0)).cross(toe.normalized())
                            turn = lambda d: Matrix.Rotation(math.radians(d), 3, axis) @ r_ft
                            lo, hi = 0.0, FLOAT_TOE_MAX
                            if low(turn(hi)) > want:
                                lo = hi
                            for _i in range(14):
                                if hi - lo < 0.02:
                                    break
                                mid = 0.5 * (lo + hi)
                                if low(turn(mid)) > want:
                                    lo = mid
                                else:
                                    hi = mid
                            deg = lo
                            r_ft = turn(deg)
                        gap = max(0.0, low(r_ft) - want)
                    if gain < 5e-4 and deg < 0.05:                   # nada a fazer (ou já feito numa passada anterior)
                        N[thigh], N[shin], N[foot] = S[thigh], S[shin], S[foot]
                        left = max(left, gap)
                        continue
                    did += 1
                    tip = max(tip, deg)
                    left = max(left, gap)
                    N[thigh], N[shin] = b_th, b_sh
                    N[foot] = ((m_sh @ rel[foot]).to_3x3().inverted() @ r_ft).to_4x4()
                    continue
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
        if moved or did:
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
            if moved:
                print("plant_feet", rig.name, name, "pernas-quadro=%d pior=%.3f" % (moved, worst))
            if did:
                FLOAT_LOG.append((rig.name, name, lowered, top, tip, left))
                print("ground_feet", rig.name, name, "quadros=%d desce=%.3f ponta=%.0f sobra=%.3f" % (lowered, top, tip, left))
    ad.action = None
    for t, m in muted:
        t.mute = m
    sc.frame_set(frame0)
    ck._reset_pose(rig)
    return out


def clear_held(rig):
    """Arma, escudo e adereço na mão fora do chão em todos os clipes menos o die (3ª passada, 2026-12-14; revisão do mesmo
    dia: o giro livre do act2_bosses.clear_ground trocava o chão por poses erradas - escudo atrás do corpo, arma deitada de
    lado, quadro vizinho deformado). Toda malha rígida (peso >= 0,99 num osso só) em hand.R / hand.L e o escudo (nome com
    "shield") no forearm.L:
      - em cada quadro com a peça abaixo do chão o osso gira em volta da própria junta, no MÁXIMO HELD_CAP graus: pela frente
        (o que aponta para baixo sobe para a frente, eixo -X), para trás ou pelo menor giro, o que livrar com menos graus
        (a frente ganha o empate); giro que leva a peça para trás do tronco não vale (escudo: nunca mais para trás do que
        estava; arma: até HELD_BACK m). Se o teto não livra, fica o giro que mais levanta e o resto CONTINUA abaixo do chão;
      - os vizinhos (HELD_RAMP quadros para cada lado) ganham o mesmo giro em rampa, e o osso ganha chave em TODO quadro do
        clipe (a pose de antes onde não há giro): o que fica entre as chaves não muda de forma.
    Clipe sem peça abaixo do chão não é tocado. Duração, quadril e impacto não mudam. Chamado no mob_kit.build_all logo antes
    de exportar. MOB_HELD=0 = sem isto (A/B). Devolve {osso: [malhas]}; HELD_LOG = (rig, clipe, osso, quadros, maior giro, pior depois)."""
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    out = {}
    if os.environ.get("MOB_HELD", "1") == "0":
        return out
    bones = rig.data.bones
    inv_w = rig.matrix_world.inverted()
    pts = {}
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.vertices or not any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers):
            continue
        names = {g.index: g.name for g in o.vertex_groups}
        found = set()
        for v in o.data.vertices:
            top = max(v.groups, key=lambda g: g.weight, default=None)
            if top is None or top.weight < 0.99:
                found = None
                break
            found.add(names[top.group])
            if len(found) > 1:
                break
        if not found or len(found) != 1:
            continue
        bone = next(iter(found))
        if bone in HELD_HANDS or (bone == "forearm.L" and "shield" in o.name):
            out.setdefault(bone, []).append(o.name)
            to_bone = np.array(bones[bone].matrix_local.inverted() @ inv_w @ o.matrix_world)
            co = np.empty(len(o.data.vertices) * 3, dtype=np.float64)
            o.data.vertices.foreach_get("co", co)
            pts.setdefault(bone, []).append(co.reshape(-1, 3) @ to_bone[:3, :3].T + to_bone[:3, 3])
    if not out:
        return out
    ad = rig.animation_data
    tracks = ck._tracks(rig)
    sc = bpy.context.scene
    frame0 = sc.frame_current
    muted = [(t, t.mute) for t in ad.nla_tracks]
    for t, _m in muted:
        t.mute = True
    torso = rig.pose.bones.get("chest") or rig.pose.bones.get("hips")
    for bone in sorted(out):                                         # forearm.L antes de hand.L: o pai primeiro
        P = np.concatenate(pts[bone])
        pb = rig.pose.bones[bone]
        back = 0.0 if bone.startswith("forearm") else HELD_BACK
        for name in tracks:
            if name == "die":
                continue
            act = tracks[name].strips[0].action
            ad.action = act
            try:
                if act.slots:
                    ad.action_slot = act.slots[0]
            except Exception:
                pass
            end = int(round(act.frame_range[1]))
            S = []                                                   # (matriz do osso, base, y do tronco) de antes, por quadro
            for f in range(1, end + 1):
                sc.frame_set(f)
                bpy.context.view_layer.update()
                S.append((pb.matrix.copy(), pb.matrix_basis.copy(), torso.matrix.to_translation().y if torso else 0.0))

            def world(m):
                a = np.array(m)
                return P @ a[:3, :3].T + a[:3, 3]

            def turned(m, vec):
                ang = vec.length
                if ang < 1e-6:
                    return m
                piv = m.to_translation()
                return Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, vec / ang) @ Matrix.Translation(-piv) @ m

            lows = [float(world(m)[:, 2].min()) for m, _b, _y in S]
            if min(lows) >= -HELD_EPS:
                continue
            need = [Vector((0.0, 0.0, 0.0)) for _m in S]
            for i, (m, _b, ty) in enumerate(S):
                if lows[i] >= -HELD_EPS:
                    continue
                w = world(m)
                piv = m.to_translation()
                k = int(w[:, 2].argmin())
                arm = Vector([float(x) for x in w[k]]) - piv
                cy = float(w[:, 1].mean())
                side = arm.cross(Vector((0.0, 0.0, 1.0)))
                axes = [Vector((-1.0, 0.0, 0.0)), Vector((1.0, 0.0, 0.0))] + ([side.normalized()] if side.length > 1e-4 else [])
                best = None                                          # (livrou, -graus ou mínimo, eixo, graus)
                for n, ax in enumerate(axes):
                    top = (lows[i], 0)
                    done = None
                    for deg in range(1, int(HELD_CAP) + 1):
                        w2 = world(turned(m, ax * math.radians(deg)))
                        if float(w2[:, 1].mean()) > max(cy + back, ty + 0.02 if back else cy) + 1e-4:     # frente = -Y: y maior = mais para trás
                            break
                        z = float(w2[:, 2].min())
                        if z > top[0]:
                            top = (z, deg)
                        if z >= 0.0:
                            done = deg
                            break
                    if done is not None:
                        cand = (1, -(done * (0.66 if n == 0 else 1.0)), ax, done)                 # a frente ganha se custar até 1,5x
                    else:
                        cand = (0, top[0], ax, top[1])
                    if best is None or cand[:2] > best[:2]:
                        best = cand
                if best and best[3]:
                    need[i] = best[2] * math.radians(best[3])
            if not any(v.length > 0.0 for v in need):
                continue
            # rampa nos vizinhos: cada quadro fica com o maior giro (dele ou de um vizinho, já atenuado); o giro emprestado
            # só vale se não baixar a peça
            use = list(need)
            for i in range(len(S)):
                for d in range(1, HELD_RAMP + 1):
                    k = 1.0 - d / (HELD_RAMP + 1.0)
                    for g in (i - d, i + d):
                        if 0 <= g < len(S) and need[g].length * k > use[i].length:
                            cand = need[g] * k
                            while cand.length > math.radians(0.5) and float(world(turned(S[i][0], cand))[:, 2].min()) < min(lows[i], 0.0) - 1e-4:
                                cand = cand * 0.5
                            if cand.length > use[i].length:
                                use[i] = cand
            prev = None
            quat = pb.rotation_mode == "QUATERNION"
            after = 0.0
            for i, (m, basis, _ty) in enumerate(S):
                sc.frame_set(i + 1)
                if use[i].length > 0.0:
                    m2 = turned(m, use[i])
                    after = min(after, float(world(m2)[:, 2].min()))
                    pb.matrix = m2
                    bpy.context.view_layer.update()
                    basis = pb.matrix_basis.copy()
                else:
                    after = min(after, lows[i])
                if quat:
                    q = basis.to_quaternion()
                    if prev is not None and prev.dot(q) < 0.0:
                        q.negate()
                    prev = q
                    pb.rotation_quaternion = q
                    pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                else:
                    e = basis.to_euler("XYZ", prev) if prev is not None else basis.to_euler("XYZ")
                    prev = e
                    pb.rotation_euler = e
                    pb.keyframe_insert("rotation_euler", frame=i + 1)
            n = sum(1 for v in use if v.length > 0.0)
            top = math.degrees(max(v.length for v in use))
            HELD_LOG.append((rig.name, name, bone, n, top, after))
            print("clear_held", rig.name, name, bone, "quadros=%d giro=%.0f antes=%.3f depois=%.3f" % (n, top, min(lows), after))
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
