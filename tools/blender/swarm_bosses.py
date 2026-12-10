"""Ato IV (50-55) — chefes do Enxame Vivo e as peças deles (design/gdd/ato4-enxame-50-55.md §4.1; WP7b). Todos de peças
rígidas (uma malha por osso, lp.export_glb), silhuetas nossas: inseto + fungo + coral, baixas e largas, sem bípede de foices,
sem crista em leque, sem roxo (lista proibida do §0). Paleta D14: quitina osso-esverdeada, musgo, âmbar só em bolsas/veias
(volumes, brilho baixo), carne em salmão fosco, ácido oliva FOSCO.

  mob_thresher            A Debulhadora (campo, 51): besouro-debulhador do tamanho de uma carroça. Escudo largo na frente,
                          dois élitros com palha e espigas presas nas frestas, feixe de trigo atravessado nas costas e as
                          mandíbulas em PENTE HORIZONTAL (duas barras com dentes virados para dentro; abrem para os lados).
  mob_cocoon_grandmother  A Avó-Casulo (campo, 53): aranha-fungo gorda, sem olhos (placa lisa de quitina com prateleiras de
                          fungo), abdômen enorme forrado de casulos de seda (os acesos pulsam: osso `core`), 8 patas curtas.
  mob_hive_egg            Ovo da Avó (lacaio parado): ovo de seda numa almofada de raízes, 3 abas de quitina; `hatch` abre.
  mob_brood_queen         A Rainha-Ninhada (dg_brood, 52): vespa-larva DEITADA em ferradura, anéis gordos, asas atrofiadas
                          que só tremem, cauda que dá a volta pelo lado e acaba num ferrão de osso.
  mob_grand_valve         A Válvula-Mor (dg_digest, 54): anel de músculo em volta de um poço de ácido (o chefe é o buraco),
                          4 abas de quitina que fecham o poço e 6 tentáculos em volta.
  mob_nest_mother         A Mãe-Ninho (hive_core, 55): colina de carne e quitina com favos nos flancos, o CORAÇÃO exposto no
                          topo dentro de costelas que abrem, e 4 braços-raiz que saem do chão em volta (dedos rombudos).
  mob_hungry_choir        O Coro Faminto (chefe de mundo, 55): cérebro-coral gigante meio enterrado, três lobos que pulsam
                          fora de ritmo, fenda acesa no meio e anéis de zumbido no ar. Nunca levanta.
  mob_choir_lobe          Lobo-Sinapse (lacaio parado do Coro): um lobo de cérebro-coral num pé de raízes, com anel de zumbido.
  mob_choir_heart         O Coração do Coro (raide, 55): coração-flor de 6 pétalas de quitina no meio de uma rede de raízes,
                          4 raízes-chicote em volta.
  mob_synapse_pedestal[_link|_shell|_hunger|_echo]   Pedestais-sinapse da raide (lacaios parados): haste de quitina com uma
                          taça de coral e o núcleo aceso na cor da aura (sem sufixo = âmbar).
  mob_comb_keeper         A Guardiã dos Favos (raide R2, M6): tatuzinho de seis patas, baixo e largo, com a MONTANHA DE FAVOS nas
                          costas (células acesas em âmbar, larvas no osso `core`, o pico `cap` abre, fios de mel `drip`).
                          `cast_ground` = Mel que Queima, `summon` = os favos se abrem, `shout` = os favos vibram.
  mob_choir_moth          A Mariposa do Coro (raide R2, M6; sai da Crisálida): flutua; tórax de cérebro-coral com a fenda acesa,
                          quatro asas com olhos de âmbar desenhados (foscos), antenas plumosas, cacos da casca nas patas, pó
                          no `root`. `cast_ground` = Bater de Asas, `atk_charge` = Rasante, `cast` = sacode o pó.

Clipes (todo osso tem chave de rot/loc/escala em todo clipe: o Godot não herda pose). Chefes: idle run hit die dash jump +
todos os nomes do kit de chefe (ck.MOB_BOSS_KEEP + block) + os genéricos maul pounce slam roar brace, feitos de 6 gestos por
família (FAMILIES: o impacto cai no quadro de EntityView.IMPACT_FRAME) e alguns próprios por chefe (ver cada `_clips`).
Lacaios parados: idle run attack cast cast_ground shout hit die (+ `hatch` no ovo, `cast_channel` no lobo).
Meio enterrados (Coro, Lobo, Válvula, Mãe-Ninho, Coração): a malha é CORTADA rente ao chão (`_floor`), nada fica abaixo de
z = 0; os que não saem do lugar têm `run` = `idle` mais agitado e `dash`/`jump` = um tranco do corpo.

    import mob_kit; mob_kit.build_all(r"<abs>/assets/models", only=set(swarm_bosses.BUILDERS))
Prévia e conta de chão sem janela: tools/blender/swarm_bosses_preview.py -- --out=<abs> [--only=...] [--ground] [--export=<abs>]
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import chibi_kit as ck
import mob_kit as mk
import lumeria_bosses as lb

V = Vector
Z0 = (0, 0, 0)
ONE = (1, 1, 1)
_Parts, _sweep, _vine, _cr, _hoop, _flat, _sclip, _retime = lb._Parts, lb._sweep, lb._vine, lb._cr, lb._hoop, lb._flat, lb._sclip, lb._retime

# paleta (D14). Tons mais escuros que o "osso" pede: o toon do jogo clareia, e quitina 0,7+ virava branco (lineup --toon)
CHITIN = (0.55, 0.62, 0.43)         # quitina osso-esverdeada
CHITIN_L = (0.72, 0.75, 0.55)
CHITIN_D = (0.32, 0.4, 0.27)
MOSS = (0.33, 0.44, 0.22)
MOSS_D = (0.19, 0.27, 0.15)
AMBER = (0.96, 0.63, 0.2)           # bolsas e veias (volumes; emissão baixa)
FLESH = (0.7, 0.48, 0.41)          # carne: salmão fosco, nunca vermelho cheio
FLESH_D = (0.55, 0.36, 0.33)
FLESH_L = (0.8, 0.61, 0.52)
CORAL = (0.8, 0.65, 0.48)          # coral claro (cristas do cérebro)
CORAL_D = (0.56, 0.5, 0.36)
SILK = (0.82, 0.8, 0.68)             # seda dos casulos
SILK_D = (0.64, 0.64, 0.53)
STRAW = (0.85, 0.72, 0.36)
WHEAT = (0.93, 0.79, 0.4)
BONE = (0.84, 0.79, 0.62)
INK = (0.1, 0.12, 0.09)
ACID = (0.43, 0.47, 0.2)            # ácido oliva fosco (sem emissão)
ACID_L = (0.56, 0.6, 0.3)
FUNGUS = (0.66, 0.56, 0.4)
FUNGUS_L = (0.78, 0.71, 0.54)
ROOT = (0.36, 0.3, 0.2)
ROOT_L = (0.5, 0.43, 0.29)
GLOW_E = 1.5                        # energia das peças acesas: 0,9 no toon (abaixo do bloom; §4.4 brilho baixo)

BURIED = {}                         # modelo -> z mínimo em repouso aceito (peças enterradas de propósito)


def _mats(cid):
    m = lambda n, col, rough=0.8, em=0.0: ck.mat("m_%s_%s" % (cid, n), col, rough, em)
    return {"chitin": m("chitin", CHITIN, 0.6), "chitin_l": m("chitin_l", CHITIN_L, 0.6), "chitin_d": m("chitin_d", CHITIN_D, 0.7),
            "moss": m("moss", MOSS, 0.95), "moss_d": m("moss_d", MOSS_D, 0.95), "flesh": m("flesh", FLESH, 0.7), "flesh_d": m("flesh_d", FLESH_D, 0.75),
            "flesh_l": m("flesh_l", FLESH_L, 0.7), "coral": m("coral", CORAL, 0.8), "coral_d": m("coral_d", CORAL_D, 0.85),
            "silk": m("silk", SILK, 0.9), "silk_d": m("silk_d", SILK_D, 0.9), "straw": m("straw", STRAW, 0.95), "wheat": m("wheat", WHEAT, 0.9),
            "bone": m("bone", BONE, 0.5), "ink": m("ink", INK, 0.7), "acid": m("acid", ACID, 0.5), "acid_l": m("acid_l", ACID_L, 0.5),
            "fungus": m("fungus", FUNGUS, 0.9), "fungus_l": m("fungus_l", FUNGUS_L, 0.9), "root": m("root", ROOT, 0.95), "root_l": m("root_l", ROOT_L, 0.95),
            "amber": ck.mat("glow_%s_amber" % cid, AMBER, 0.35, GLOW_E), "_m": m}


# ---------------------------------------------------------------------------
# helpers de malha
# ---------------------------------------------------------------------------
def _dome(name, c, size, material, cuts=2, flat=True):
    """Calombo/placa: esfera achatada (size = meios-eixos). flat = facetada (quitina); False = lisa (carne)."""
    o = mk.blob(name, 1.0, c, material, size, cuts)
    return _flat(o) if flat else o


def _limb3(name, pts, radii, material, segs=5):
    """Pata/dedo anguloso: tubo pelos pontos SEM arredondar as curvas (junta de inseto)."""
    return _flat(_sweep(name, pts, radii, material, segs))


def _tuft(name, c, n, length, material, rnd, up=(0, 0, 1), spread=0.6, w=0.07):
    """Tufo de palha: n lâminas finas saindo de c, abertas em volta de `up`."""
    out = []
    up = V(up).normalized()
    s1 = up.orthogonal().normalized()
    s2 = up.cross(s1)
    for i in range(n):
        a = rnd.uniform(0, math.tau)
        d = (up + (s1 * math.cos(a) + s2 * math.sin(a)) * rnd.uniform(0.15, spread)).normalized()
        tip = V(c) + d * length * rnd.uniform(0.7, 1.1)
        out.append(_flat(ck.blade("%s%d" % (name, i), c, tip, w, 0.02, material, d.cross(up) if d.cross(up).length > 1e-3 else s1, 0.3)))
    return out


def _wheat(name, root, tip, M, r=0.06):
    """Espiga presa: haste fina de palha + espiga gordinha na ponta."""
    root, tip = V(root), V(tip)
    d = (tip - root).normalized()
    return [ck.tube(name + "_stalk", root, tip, 0.016, 0.014, M["straw"], 4),
            _flat(mk.blob(name + "_ear", 1.0, tip + d * r * 1.6, M["wheat"], (r, r, r * 2.4), 1))]


def _aim(objs, c, d):
    """Peças modeladas na origem ao longo de +Z levadas a c com +Z virado para d."""
    q = V((0, 0, 1)).rotation_difference(V(d).normalized())
    c = V(c)
    for o in objs:
        for v in o.data.vertices:
            v.co = q @ v.co + c
    return objs


def _sac(name, c, r, M, d=(0, 0, 1)):
    """Bolsa âmbar: gomo aceso num colarinho de carne."""
    return _aim([mk.blob(name + "_collar", 1.0, (0, 0, -r * 0.25), M["flesh_d"], (r * 1.05, r * 1.05, r * 0.6), 1),
                 mk.blob(name, 1.0, (0, 0, r * 0.25), M["amber"], (r * 0.86, r * 0.86, r), 2)], c, d)


def _shelf(name, c, r, M, d=(0, -1, 0), n=3):
    """Prateleiras de fungo (orelha-de-pau): n discos meio-lua empilhados saindo da superfície na direção d."""
    out = []
    d = V(d).normalized()
    for i in range(n):
        k = 1.0 - 0.22 * i
        cc = V(c) + V((0, 0, r * 0.42 * i)) + d * r * 0.25 * (1 - k)
        out.append(_flat(mk.blob("%s%d" % (name, i), 1.0, cc + d * r * 0.35 * k, M["fungus" if i % 2 == 0 else "fungus_l"], (r * k, r * k, r * 0.13), 1)))
    return out


# ---------------------------------------------------------------------------
# helpers de clipe
# ---------------------------------------------------------------------------
def K(f, rot=Z0, loc=Z0, sc=ONE):
    if not isinstance(sc, (tuple, list)):
        sc = (sc, sc, sc)
    return (f, tuple(rot), tuple(loc), tuple(sc))


def _lp(n, step, fn):
    """Laço de n quadros: fn(fase 0..tau) -> (rot, loc, escala); a última chave repete a primeira."""
    out = []
    for f in list(range(1, n, step)) + [n]:
        v = fn((f - 1) / (n - 1) * math.tau)
        out.append(K(f, *v))
    return out


def _side(bone):
    """+1 para o lado +X (`_r`), -1 para o -X (`_l`)."""
    return 1 if bone.endswith("r") else -1


def _leg(bone, seq):
    """Pata de inseto (osso de pé no quadril): seq = [(quadro, frente°, sobe°)] -> chaves espelhadas pelo lado."""
    s = _side(bone)
    return [K(k[0], (0, -s * k[1], s * (k[2] if len(k) > 2 else 0.0))) for k in seq]


FAMILIES = {          # gesto -> [(nome do clipe, quadro do impacto = EntityView.IMPACT_FRAME)]
    "strike": (("attack", 5), ("atk_claw", 6), ("atk_throw", 7), ("maul", 7)),
    "lunge": (("atk_charge", 5), ("pounce", 9), ("atk_leap", 12)),
    "ground": (("cast", 10), ("cast_ground", 10), ("summon", 11), ("slam", 8), ("cast_nature", 9)),
    "shout": (("shout", 7), ("roar", 7), ("cast_bolt", 7), ("cast_fire", 8), ("cast_ice", 8), ("cast_holy", 8), ("cast_shadow", 8), ("cast_target", 8),
              ("buff_focus", 8), ("cast_channel", 14)),
    "spin": (("atk_spin", 8), ("atk_sweep", 8)),
    "brace": (("brace", 6), ("buff_guard", 6), ("block", 8)),
}
MINION = {"pulse": (("cast", 10), ("cast_ground", 10), ("shout", 7), ("attack", 5))}


def _families(arm, G, own=None, table=FAMILIES):
    """G[gesto] = (chaves, quadro do impacto nas chaves, fim). own = {nome do clipe: (chaves, impacto, fim)} = gesto próprio
    desse nome (vence o da família, retimado para o impacto do nome)."""
    own = own or {}
    for fam, names in table.items():
        for nm, dst in names:
            keys, src, end = own.get(nm) or G[fam]
            _sclip(arm, nm, end + dst - src, keys if dst == src else _retime(keys, src, dst))


def _plant(arm, cid, floor=0.0, tol=0.012):
    """Rede de segurança do chão: em todo clipe, nos quadros em que alguma malha passa de `floor`, o `root` sobe o que
    falta (chave quadro a quadro só nesse trecho). Os gestos já são desenhados para não furar; isto tira o resto."""
    import numpy as np
    ad = arm.animation_data
    sc = bpy.context.scene
    meshes = [o for o in arm.children if o.type == "MESH"]
    cos = []
    for o in meshes:
        a = np.empty(len(o.data.vertices) * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", a)
        cos.append(np.concatenate([a.reshape(-1, 3), np.ones((len(a) // 3, 1), dtype=np.float32)], axis=1))
    root = arm.pose.bones["root"]
    tracks = list(ad.nla_tracks)
    for t in tracks:
        t.mute = True
    fixed = []
    for t in tracks:
        act = t.strips[0].action
        ad.action = act
        if getattr(ad, "action_slot", None) is None and getattr(act, "slots", None):
            ad.action_slot = act.slots[0]
        end = int(round(act.frame_range[1]))
        lim = floor - (0.03 if t.name == "die" else 0.0)
        rows = []
        for f in range(1, end + 1):
            sc.frame_set(f)
            bpy.context.view_layer.update()
            z = min(float((np.array(o.matrix_world)[2] @ c.T).min()) for o, c in zip(meshes, cos))
            rows.append((f, tuple(root.location), tuple(root.rotation_euler), max(0.0, lim - z)))
        bad = [r[0] for r in rows if r[3] > tol]
        if bad:
            for f, loc, rot, d in rows:
                if bad[0] - 1 <= f <= bad[-1] + 1:
                    root.location = (loc[0], loc[1] + d, loc[2])
                    root.rotation_euler = rot
                    root.keyframe_insert("location", frame=f)
            fixed.append("%s+%.2f" % (t.name, max(r[3] for r in rows)))
        ad.action = None
    for pb in arm.pose.bones:
        pb.location, pb.rotation_euler, pb.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    for t in tracks:
        t.mute = False
    sc.frame_set(1)
    if fixed:
        print("PLANT", cid, " ".join(fixed))


# ---------------------------------------------------------------------------
# A Debulhadora (Velha Ceifa): besouro-debulhador
# ---------------------------------------------------------------------------
THRESHER_BONES = {           # todos de pé (x = X, y = para cima, z = -Y = frente)
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0.25, 0.75), (0, 0.25, 1.05), "root"),            # casco: élitros, feixe, palha
    "core": ((0, 0.95, 1.2), (0, 0.95, 1.4), "body"),              # bolsas âmbar entre os élitros (escala = pulso)
    "head": ((0, -0.95, 0.62), (0, -0.95, 0.9), "body"),           # escudo da frente + cabeça
    "jaw_r": ((0.5, -1.5, 0.42), (0.5, -1.5, 0.62), "head"),       # pente +X: Y+ = abre
    "jaw_l": ((-0.5, -1.5, 0.42), (-0.5, -1.5, 0.62), "head"),     # pente -X: Y- = abre
    "leg_fr": ((0.72, -0.62, 0.62), (0.72, -0.62, 0.82), "root"),
    "leg_fl": ((-0.72, -0.62, 0.62), (-0.72, -0.62, 0.82), "root"),
    "leg_mr": ((0.86, 0.2, 0.62), (0.86, 0.2, 0.82), "root"),
    "leg_ml": ((-0.86, 0.2, 0.62), (-0.86, 0.2, 0.82), "root"),
    "leg_br": ((0.76, 1.0, 0.62), (0.76, 1.0, 0.82), "root"),
    "leg_bl": ((-0.76, 1.0, 0.62), (-0.76, 1.0, 0.82), "root"),
}
THRESHER_LEGS = ("leg_fr", "leg_fl", "leg_mr", "leg_ml", "leg_br", "leg_bl")


def thresher(cid="mob_thresher"):
    arm = mk.lp.make_armature("rig_" + cid, THRESHER_BONES)
    M = _mats(cid)
    rnd = random.Random(51)
    P = _Parts()
    ch, chl, chd, ink = M["chitin"], M["chitin_l"], M["chitin_d"], M["ink"]
    # ---------------- casco ----------------
    P.add("body", _dome("belly", (0, 0.3, 0.62), (0.86, 1.5, 0.42), chd, 2))
    for sx in (1, -1):
        P.add("body", _dome("elytron%d" % sx, (sx * 0.4, 0.55, 0.95), (0.66, 1.42, 0.62), ch, 2))
        for k, (x, w) in enumerate(((0.36, 0.05), (0.72, 0.045))):                 # nervuras ao longo do élitro
            pts = [(sx * x * (1 - 0.5 * t * t), -0.6 + 2.3 * t, 0.95 + 0.62 * math.sqrt(max(0.0, 1 - (x * 1.25 - 0.4) ** 2 * 1.1)) * math.sin(math.pi * (0.16 + 0.76 * t)) ** 0.6 - 0.02)
                   for t in [i / 7 for i in range(8)]]
            P.add("body", _sweep("rib%d_%d" % (sx, k), pts, [w] * 8, chl, 4))
    P.add("body", _dome("seam", (0, 0.55, 1.28), (0.09, 1.3, 0.2), ink, 1))
    P.add("body", _dome("pronotum", (0, -0.72, 0.95), (0.98, 0.56, 0.5), chl, 2))            # escudo do tórax, mais largo que os élitros
    P.add("body", _dome("pronotum_rim", (0, -0.86, 0.76), (1.06, 0.5, 0.2), chd, 1))
    for sx in (1, -1):                                                                       # musgo nas bordas de trás
        P.add("body", _dome("moss%d" % sx, (sx * 0.78, 1.25, 0.82), (0.3, 0.5, 0.2), M["moss"], 1, False))
    # palha e trigo presos nas frestas + o feixe atravessado
    for k, (x, y, z) in enumerate(((0, -0.2, 1.38), (0.05, 0.4, 1.5), (-0.04, 1.5, 1.34), (0.66, -0.3, 1.2), (-0.7, -0.26, 1.2), (0.86, 0.7, 1.12), (-0.9, 0.9, 1.08))):
        P.add("body", _tuft("straw%d_" % k, (x, y, z), 5, 0.5, M["straw"], rnd, (x * 0.6, 0.5, 1), 0.7))
    for k, (x, y, z, dx, dy) in enumerate(((0.1, 0.1, 1.5, 0.3, 0.2), (-0.12, 0.9, 1.5, -0.35, 0.3), (0.5, 1.5, 1.25, 0.3, 0.5), (-0.6, -0.34, 1.3, -0.4, -0.1),
                                           (0.72, 0.2, 1.3, 0.5, 0.1), (-0.3, 1.7, 1.2, -0.2, 0.6))):
        P.add("body", _wheat("wheat%d" % k, (x, y, z - 0.1), (x + dx, y + dy, z + 0.42), M))
    sheaf = [ck.tube("sheaf", (0, 0, -0.62), (0, 0, 0.5), 0.2, 0.15, M["straw"], 7), ck.tube("sheaf_band", (0, 0, -0.08), (0, 0, 0.06), 0.2, 0.2, M["root"], 7)]
    sheaf += _tuft("sheaf_top", (0, 0, 0.46), 9, 0.5, M["wheat"], rnd, (0, 0, 1), 0.55, 0.1) + _tuft("sheaf_end", (0, 0, -0.6), 6, 0.26, M["straw"], rnd, (0, 0, -1), 0.5)
    P.add("body", _aim(sheaf, (0.08, 0.72, 1.6), (0.93, 0.25, 0.26)))
    # bolsas âmbar (pulsam)
    for k, (x, y, z, rr) in enumerate(((0.0, 1.62, 1.14, 0.2), (0.24, 1.84, 0.98, 0.15), (-0.24, 1.82, 1.0, 0.16))):
        P.add("core", _sac("sac%d" % k, (x, y, z), rr, M, (x, 0.75, 0.6)))
    # ---------------- cabeça ----------------
    P.add("head", _dome("head", (0, -1.3, 0.56), (0.5, 0.42, 0.3), chd, 2))
    P.add("head", _dome("brow", (0, -1.42, 0.72), (0.62, 0.34, 0.14), chl, 1))               # pala chata sobre a boca (sem crista)
    P.add("head", _dome("mouth", (0, -1.62, 0.44), (0.3, 0.16, 0.14), ink, 1))
    for sx in (1, -1):
        P.add("head", mk.blob("eye%d" % sx, 0.085, (sx * 0.4, -1.52, 0.6), M["amber"], (1, 0.8, 0.8), 1))
        P.add("head", _limb3("feeler%d" % sx, [(sx * 0.3, -1.55, 0.74), (sx * 0.5, -1.86, 0.98), (sx * 0.74, -2.0, 0.9)], [0.035, 0.028, 0.015], chd, 4))
    # ---------------- mandíbulas em pente ----------------
    for bone, sx in (("jaw_r", 1), ("jaw_l", -1)):
        bar = [V((sx * 0.5, -1.5, 0.42)), V((sx * 0.86, -1.95, 0.4)), V((sx * 0.92, -2.5, 0.38)), V((sx * 0.74, -2.95, 0.36))]
        P.add(bone, _limb3("comb_bar", bar, [0.15, 0.13, 0.1, 0.06], chl, 5), _dome("comb_knuckle", bar[0], (0.19, 0.19, 0.17), chd, 1))
        cr = _cr(bar, 4)
        for i in range(3, len(cr) - 1, 1):                                                   # dentes do pente: para dentro, quase horizontais
            c = cr[i]
            t = i / (len(cr) - 1)
            ln = 0.62 - 0.3 * abs(t - 0.6)
            P.add(bone, _flat(mk.cone("tine%d" % i, c + V((-sx * 0.04, 0, -0.03 + 0.06 * (i % 2))), c + V((-sx * ln, -0.1, -0.05 + 0.06 * (i % 2))), 0.05, M["bone"], 4)))
        P.add(bone, _tuft("jawstraw", bar[2] + V((0, 0, 0.06)), 3, 0.3, M["straw"], rnd, (sx * 0.5, 0.3, 1), 0.6))
    # ---------------- patas ----------------
    for bone, (h, t, _p) in THRESHER_BONES.items():
        if not bone.startswith("leg_"):
            continue
        sx = _side(bone)
        fy = {"f": -0.36, "m": 0.02, "b": 0.42}[bone[4]]
        hip = V(h)
        knee = hip + V((sx * 0.62, fy * 0.6, 0.36))
        foot = V((hip.x + sx * 0.98, hip.y + fy, 0.0))
        P.add(bone, _limb3("thigh", [hip + V((-sx * 0.1, 0, -0.06)), knee], [0.15, 0.1], ch, 5), _limb3("shin", [knee, foot + V((0, 0, 0.14)), foot], [0.1, 0.07, 0.015], chd, 5),
              _dome("knee", knee, (0.13, 0.13, 0.12), chl, 1))
        for k in range(3):                                                                   # serrilha da tíbia (debulha)
            c = knee + (foot - knee) * (0.25 + 0.2 * k)
            P.add(bone, _flat(mk.cone("spur%d" % k, c, c + V((sx * 0.16, 0, 0.1)), 0.035, M["bone"], 4)))
    P.finish(arm, cid)
    _thresher_clips(arm)
    _plant(arm, cid)
    return arm


def _thresher_clips(arm):
    L = THRESHER_LEGS
    s, c = math.sin, math.cos
    tri = {"leg_fr": 0, "leg_ml": 0, "leg_br": 0, "leg_fl": 1, "leg_mr": 1, "leg_bl": 1}       # tripé alternado
    legs = lambda seq: {g: _leg(g, seq) for g in L}
    # pentes: [(quadro, abre°[, ergue°])]; ergue compensa a cabeça que baixa (os pentes ficam rentes, nunca furam o chão)
    jaws = lambda seq: {"jaw_r": [K(k[0], (-(k[2] if len(k) > 2 else 0), k[1], 0)) for k in seq], "jaw_l": [K(k[0], (-(k[2] if len(k) > 2 else 0), -k[1], 0)) for k in seq]}
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    # idle: respira, os pentes abrem e fecham devagar, as bolsas pulsam
    keys = {"body": _lp(48, 4, lambda ph: ((1.2 * s(ph), 0, 0), (0, 0.025 * s(ph), 0), ONE)),
            "head": _lp(48, 4, lambda ph: ((3 * s(ph + 0.6), 4 * s(ph * 2), 0), Z0, ONE)),
            "jaw_r": _lp(48, 4, lambda ph: ((0, 10 + 8 * s(ph * 2), 0), Z0, ONE)), "jaw_l": _lp(48, 4, lambda ph: ((0, -10 - 8 * s(ph * 2 + 0.5), 0), Z0, ONE)),
            "core": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.1 * s(ph * 2),) * 3))}
    _sclip(arm, "idle", 48, keys, loop=True)
    # run: tripé alternado, o casco ginga, pentes semi-abertos
    keys = {"root": _lp(16, 2, lambda ph: (Z0, (0, 0.03 * abs(s(ph)), 0), ONE)),
            "body": _lp(16, 2, lambda ph: ((3, 0, 3 * s(ph)), Z0, ONE)), "head": _lp(16, 2, lambda ph: ((4, -3 * s(ph), 0), Z0, ONE)),
            "jaw_r": _lp(16, 2, lambda ph: ((0, 22 + 6 * s(ph * 2), 0), Z0, ONE)), "jaw_l": _lp(16, 2, lambda ph: ((0, -22 - 6 * s(ph * 2), 0), Z0, ONE)),
            "core": _lp(16, 2, lambda ph: (Z0, Z0, (1 + 0.08 * s(ph * 2),) * 3))}
    for g in L:
        o = tri[g] * math.pi
        sd = _side(g)
        keys[g] = _lp(16, 1, lambda ph, o=o, sd=sd: ((0, -sd * 20 * s(ph + o), sd * max(0.0, 16 * c(ph + o))), Z0, ONE))
    _sclip(arm, "run", 16, keys, loop=True)
    G = {}
    # mordida de pente (5): abre os dois pentes e fecha de uma vez, a cabeça dá o bote
    G["strike"] = ({"body": [K(3, (-4, 0, 0), (0, 0, -0.08)), K(5, (1, 0, 0), (0, 0, 0.22)), K(8, (1, 0, 0), (0, 0, 0.16)), K(13, (0, 0, 0))],
                    "head": [K(3, (-10, 0, 0)), K(5, (6, 0, 0), (0, 0, 0.1)), K(9, (3, 0, 0))],
                    "core": core([(3, 1.15), (5, 0.9), (10, 1.0)]),
                    **jaws([(3, 58, 4), (5, -4, 8), (6, 2, 8), (8, -3, 5), (12, 8)]), **legs([(3, -6, 0), (5, 8, 0), (10, 2, 0)])}, 5, 16)
    # investida (5): recua e baixa, dispara rente ao chão com os pentes escancarados e fecha no fim
    G["lunge"] = ({"root": [K(3, Z0, (0, -0.02, -0.25)), K(5, Z0, (0, 0, 0.6)), K(8, Z0, (0, 0, 0.55)), K(13, Z0, (0, 0, 0.2)), K(17, Z0, (0, 0, 0.04))],
                   "body": [K(3, (-7, 0, 0), (0, -0.05, 0)), K(5, (2, 0, 0), (0, -0.08, 0)), K(8, (2, 0, 0), (0, -0.07, 0)), K(13, (0, 0, 0))],
                   "head": [K(3, (-8, 0, 0)), K(5, (5, 0, 0)), K(8, (4, 0, 0)), K(13, (1, 0, 0))],
                   "core": core([(3, 1.25), (5, 0.85), (12, 1.0)]),
                   **jaws([(3, 40), (5, 66, 6), (7, 62, 6), (9, -4, 6), (11, 2, 4), (15, 8)]),
                   **legs([(3, -16, 0), (5, 24, 8), (8, 20, 0), (13, 6, 0)])}, 5, 20)
    # pisão (10): empina a frente e desce com o escudo no chão
    G["ground"] = ({"body": [K(5, (-14, 0, 0), (0, 0.1, -0.05)), K(8, (-18, 0, 0), (0, 0.14, -0.06)), K(10, (3, 0, 0), (0, -0.14, 0.1)), K(13, (2, 0, 0), (0, -0.1, 0.08)), K(18, (0, 0, 0))],
                    "head": [K(5, (-12, 0, 0)), K(8, (-16, 0, 0)), K(10, (7, 0, 0)), K(15, (2, 0, 0))],
                    "core": core([(5, 1.2), (8, 1.35), (10, 0.8), (16, 1.0)]),
                    **jaws([(5, 30), (8, 46), (10, 30, 12), (16, 10)]),
                    "leg_fr": _leg("leg_fr", [(5, 14, 30), (8, 18, 42), (10, 6, 0), (15, 0, 0)]), "leg_fl": _leg("leg_fl", [(5, 14, 30), (8, 18, 42), (10, 6, 0), (15, 0, 0)]),
                    "leg_mr": _leg("leg_mr", [(5, 4, 6), (8, 5, 8), (10, 0, 0)]), "leg_ml": _leg("leg_ml", [(5, 4, 6), (8, 5, 8), (10, 0, 0)]),
                    "leg_br": _leg("leg_br", [(5, -6, 0), (8, -8, 0), (10, 0, 0)]), "leg_bl": _leg("leg_bl", [(5, -6, 0), (8, -8, 0), (10, 0, 0)])}, 10, 22)
    # zumbido (7): pentes abertos tremendo, o casco chacoalha a palha, as bolsas incham
    G["shout"] = ({"body": [K(4, (-6, 0, 0), (0, 0.04, 0)), K(7, (-9, 0, 3), (0, 0.07, 0)), K(9, (-9, 0, -3), (0, 0.07, 0)), K(11, (-9, 0, 3), (0, 0.07, 0)), K(13, (-8, 0, -2), (0, 0.06, 0)), K(18, (-2, 0, 0))],
                   "head": [K(4, (-8, 0, 0)), K(7, (-16, 6, 0)), K(10, (-16, -6, 0)), K(13, (-14, 5, 0)), K(18, (-3, 0, 0))],
                   "core": core([(4, 0.9), (7, 1.5), (10, 1.35), (13, 1.5), (18, 1.1)]),
                   **jaws([(4, 20), (7, 62), (9, 52), (11, 62), (13, 54), (18, 14)]), **legs([(4, 0, 0), (7, 0, 5), (13, 0, 5), (18, 0, 0)])}, 7, 22)
    # leque (8): a cabeça varre de um lado ao outro com os pentes abertos (mandíbula em leque)
    G["spin"] = ({"body": [K(4, (2, 26, 0)), K(8, (1, -30, 0), (0, -0.03, 0.12)), K(12, (1, -34, 0), (0, -0.03, 0.1)), K(18, (0, -6, 0))],
                  "head": [K(4, (0, 22, 0)), K(8, (2, -26, 0)), K(12, (2, -28, 0)), K(18, (0, -4, 0))],
                  "core": core([(4, 1.2), (8, 0.9), (14, 1.0)]),
                  **jaws([(4, 60, 2), (8, 56, 4), (11, 50, 4), (14, -2, 3), (18, 8)]),
                  **legs([(4, -8, 0), (8, 10, 0), (12, 10, 0), (18, 2, 0)])}, 8, 22)
    # guarda (6): baixa o escudo, fecha os pentes na frente, encolhe as patas
    G["brace"] = ({"body": [K(6, (2, 0, 0), (0, -0.16, 0)), K(12, (2, 0, 0), (0, -0.16, 0))], "head": [K(6, (8, 0, 0)), K(12, (8, 0, 0))],
                   "core": core([(6, 0.8), (12, 0.8)]), **jaws([(6, -6, 4), (12, -6, 4)]),
                   **{g: [K(6, _leg(g, [(6, 0, 10)])[0][1], (0, -0.1, 0)), K(12, _leg(g, [(12, 0, 10)])[0][1], (0, -0.1, 0))] for g in L}}, 6, 18)
    _families(arm, G)
    _sclip(arm, "dash", 12, {"root": [K(3, Z0, (0, 0, 0.3)), K(9, Z0, (0, 0, 0.3))], "body": [K(3, (2, 0, 0), (0, -0.08, 0)), K(9, (2, 0, 0), (0, -0.08, 0))],
                             "head": [K(3, (2, 0, 0)), K(9, (2, 0, 0))], **jaws([(3, 64, 8), (9, 64, 8)]), **legs([(3, -22, 0), (6, 22, 6), (9, -18, 0)])})
    _sclip(arm, "jump", 14, {"root": [K(3, Z0, (0, -0.06, 0)), K(7, Z0, (0, 0.5, 0)), K(11, Z0, (0, 0.06, 0))], "body": [K(3, (4, 0, 0)), K(7, (-8, 0, 0)), K(11, (4, 0, 0))],
                             **jaws([(7, 30)]), **legs([(3, 0, 4), (7, 0, -24), (11, 0, 3)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-6, 0, 4), (0, 0, -0.08)), K(5, (3, 0, -2)), K(8, (-1, 0, 0))], "head": [K(2, (-12, 0, 6)), K(5, (5, 0, -3))],
                            "core": core([(2, 0.7), (6, 1.0)]), **jaws([(2, 34), (6, 8)]), **legs([(2, 0, 5), (6, 0, 0)])})
    # die: o casco arria e aderna, as patas escorregam para fora uma a uma, os pentes caem abertos, as bolsas murcham
    die = {"body": [K(4, (-8, 0, -3), (0, 0.06, 0)), K(10, (2, 0, 5), (0, -0.14, 0)), K(16, (2, 0, 9), (0, -0.2, 0)), K(20, (2, 0, 11), (0, -0.22, 0)), K(23, (2, 0, 10), (0, -0.21, 0)),
                    K(26, (2, 0, 11), (0, -0.22, 0))],
           "head": [K(4, (-14, 0, 0)), K(10, (2, 6, 0)), K(16, (3, 10, 2)), K(20, (3, 12, 3))],
           "core": core([(4, 1.4), (10, 0.9), (16, 0.5), (20, 0.3)]),
           **jaws([(4, 50), (10, 20, 6), (16, 44, 12), (20, 56, 14), (23, 52, 14), (26, 56, 14)])}
    for i, g in enumerate(L):
        f0 = 5 + 2 * i
        fw = -14 if g[4] == "b" else 14
        die[g] = [K(4, _leg(g, [(4, 0, 6)])[0][1]), K(f0, _leg(g, [(f0, 0, 4)])[0][1]), K(f0 + 5, _leg(g, [(0, fw, 14)])[0][1], (0, -0.2, 0)),
                  K(f0 + 8, _leg(g, [(0, fw, 16)])[0][1], (0, -0.24, 0))]
    _sclip(arm, "die", 30, die)


def _tilt(a, deg):
    """Rotação de um osso de pé que tomba o topo `deg` graus na direção do azimute a (rad; 0 = +X, pi/2 = +Y)."""
    return (-math.sin(a) * deg, 0, -math.cos(a) * deg)


# ---------------------------------------------------------------------------
# A Avó-Casulo: aranha-fungo gorda, abdômen de casulos, sem olhos
# ---------------------------------------------------------------------------
GRANNY_HIPS = (-1.02, -0.66, -0.3, 0.06)
GRANNY_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, -0.4, 0.72), (0, -0.4, 1.0), "root"),             # cefalotórax
    "head": ((0, -1.2, 0.62), (0, -1.2, 0.82), "body"),            # quelíceras + bico de cuspir
    "tail": ((0, 0.1, 0.9), (0, 0.1, 1.2), "body"),                # abdômen de casulos: X+ = ergue
    "core": ((0, 1.2, 1.7), (0, 1.2, 1.9), "tail"),                # casulos acesos (escala = pulso)
}
for _i, _y in enumerate(GRANNY_HIPS):
    for _s, _n in ((1, "r"), (-1, "l")):
        GRANNY_BONES["leg_%d%s" % (_i + 1, _n)] = ((_s * 0.6, _y, 0.7), (_s * 0.6, _y, 0.9), "root")
GRANNY_LEGS = tuple(b for b in GRANNY_BONES if b.startswith("leg_"))


def cocoon_grandmother(cid="mob_cocoon_grandmother"):
    arm = mk.lp.make_armature("rig_" + cid, GRANNY_BONES)
    M = _mats(cid)
    rnd = random.Random(53)
    P = _Parts()
    ch, chl, chd, ink = M["chitin"], M["chitin_l"], M["chitin_d"], M["ink"]
    # ---------------- cefalotórax (sem olhos: placa lisa) ----------------
    P.add("body", _dome("thorax", (0, -0.55, 0.78), (0.78, 0.8, 0.46), chd, 2))
    P.add("body", _dome("faceplate", (0, -0.9, 0.9), (0.6, 0.5, 0.36), chl, 2))              # a "cara": só quitina lisa
    P.add("body", _dome("backplate", (0, -0.2, 1.0), (0.56, 0.5, 0.3), ch, 1))
    for k, (x, y, z, rr, dx) in enumerate(((0.62, -0.7, 0.86, 0.3, 1), (-0.64, -0.5, 0.9, 0.34, -1), (0.4, -0.1, 1.12, 0.24, 0.6), (-0.3, -1.0, 1.1, 0.2, -0.5))):
        P.add("body", _shelf("shelf%d_" % k, (x, y, z), rr, M, (dx, -0.3, 0.1)))
    P.add("body", _dome("moss_neck", (0, 0.05, 1.12), (0.5, 0.3, 0.2), M["moss"], 1, False))
    # ---------------- boca ----------------
    P.add("head", _dome("maw", (0, -1.3, 0.56), (0.3, 0.2, 0.2), ink, 1), _flat(ck.tube("spitter", (0, -1.28, 0.56), (0, -1.6, 0.5), 0.12, 0.08, M["flesh_d"], 6)),
          mk.blob("spit_drop", 0.07, (0, -1.62, 0.5), M["acid_l"], (1, 1, 1), 1))
    for sx in (1, -1):
        P.add("head", _limb3("fang%d" % sx, [(sx * 0.26, -1.22, 0.66), (sx * 0.3, -1.52, 0.5), (sx * 0.12, -1.6, 0.26)], [0.12, 0.09, 0.02], M["bone"], 5))
        P.add("head", _limb3("palp%d" % sx, [(sx * 0.44, -1.1, 0.6), (sx * 0.56, -1.5, 0.52), (sx * 0.46, -1.74, 0.3)], [0.08, 0.06, 0.03], chd, 4))
    # ---------------- abdômen de casulos ----------------
    ac = V((0, 1.25, 1.22))
    ar = V((1.4, 1.5, 1.12))
    P.add("tail", mk.blob("abdomen", 1.0, ac, M["fungus_l"], tuple(ar), 3))
    P.add("tail", _dome("abdomen_under", ac + V((0, 0, -0.5)), (1.26, 1.36, 0.6), M["fungus"], 2, False))
    P.add("tail", _dome("waist", (0, 0.05, 0.9), (0.44, 0.4, 0.36), M["flesh_d"], 1, False))
    spots = []
    for i in range(60):                                                                      # casulos espalhados na metade de cima
        az, el = rnd.uniform(0, math.tau), rnd.uniform(0.18, 1.45)
        d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        if d.y < -0.75:
            continue
        pos = ac + V((d.x * ar.x, d.y * ar.y, d.z * ar.z))
        if all((pos - q).length > 0.52 for q, _d in spots):
            spots.append((pos, d))
    lit = sorted(range(len(spots)), key=lambda i: -spots[i][0].z + 0.4 * abs(spots[i][0].x))[1::3][:5]
    for i, (pos, d) in enumerate(spots):
        rr = rnd.uniform(0.22, 0.32)
        nrm = V((d.x / ar.x, d.y / ar.y, d.z / ar.z)).normalized()
        if i in lit:
            P.add("core", _aim([mk.blob("cocoon_lit%d" % i, 1.0, (0, 0, rr * 0.5), M["amber"], (rr * 0.8, rr * 0.8, rr * 1.25), 2),
                                _flat(ck.tube("cocoon_band%d" % i, (0, 0, rr * 0.3), (0, 0, rr * 0.62), rr * 0.84, rr * 0.8, M["silk"], 6))], pos, nrm))
        else:
            P.add("tail", _aim([mk.blob("cocoon%d" % i, 1.0, (0, 0, rr * 0.45), M["silk" if i % 3 else "silk_d"], (rr * 0.82, rr * 0.82, rr * 1.25), 2)], pos, nrm))
    for k in range(7):                                                                       # fios de seda de um casulo a outro
        a_, b_ = spots[(k * 3) % len(spots)][0], spots[(k * 3 + 1) % len(spots)][0]
        mid = (a_ + b_) * 0.5
        mid += (mid - ac).normalized() * 0.3
        P.add("tail", _sweep("thread%d" % k, _cr([a_, mid, b_], 3), [0.022] * 7, M["silk"], 4))
    for k, (az, rr) in enumerate(((0.3, 0.3), (1.2, 0.24), (2.2, 0.32), (3.0, 0.22), (-0.5, 0.26))):      # chapéus de fungo na cintura do abdômen
        d = V((math.cos(az), math.sin(az), 0))
        base = ac + V((d.x * ar.x * 0.97, d.y * ar.y * 0.97, -0.25))
        P.add("tail", ck.tube("cap_stem%d" % k, base - d * 0.1, base + d * 0.12 + V((0, 0, rr * 0.9)), rr * 0.28, rr * 0.22, M["fungus_l"], 5),
              _flat(mk.blob("cap%d" % k, 1.0, base + d * 0.14 + V((0, 0, rr * 1.0)), M["fungus"], (rr, rr, rr * 0.42), 1)))
    P.add("tail", _dome("spinneret", ac + V((0, ar.y * 0.96, -0.5)), (0.22, 0.26, 0.2), M["flesh_d"], 1, False))
    # ---------------- patas curtas e grossas ----------------
    for bone in GRANNY_LEGS:
        sx = _side(bone)
        i = int(bone[4]) - 1
        hip = V(GRANNY_BONES[bone][0])
        fy = (-0.55, -0.2, 0.2, 0.6)[i]
        knee = hip + V((sx * 0.62, fy * 0.55, 0.62))
        foot = V((hip.x + sx * 1.22, hip.y + fy * 1.3, 0.0))
        P.add(bone, _limb3("thigh", [hip + V((-sx * 0.12, 0, -0.05)), knee], [0.17, 0.13], chd, 5), _limb3("shin", [knee, foot + (knee - foot) * 0.3, foot], [0.13, 0.1, 0.03], ch, 5),
              _dome("knee", knee, (0.17, 0.17, 0.15), chl, 1), _dome("knee_fungus", knee + V((0, 0, 0.13)), (0.14, 0.14, 0.06), M["fungus"], 1))
    P.finish(arm, cid)
    _granny_clips(arm)
    _plant(arm, cid)
    return arm


def _granny_clips(arm):
    L = GRANNY_LEGS
    s, c = math.sin, math.cos
    grp = lambda g: (int(g[4]) + (0 if g.endswith("r") else 1)) % 2
    legs = lambda seq: {g: _leg(g, seq) for g in L}
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    keys = {"body": _lp(64, 4, lambda ph: ((1.0 * s(ph), 0, 0), (0, 0.02 * s(ph), 0), ONE)),
            "head": _lp(64, 4, lambda ph: ((4 * s(ph * 2), 3 * s(ph), 0), Z0, ONE)),
            "tail": _lp(64, 4, lambda ph: ((1.5 * s(ph + 1.0), 0, 0), Z0, (1 + 0.025 * s(ph), 1 + 0.025 * s(ph), 1 + 0.04 * s(ph + 0.5)))),
            "core": _lp(64, 4, lambda ph: (Z0, Z0, (1 + 0.12 * s(ph * 3),) * 3))}
    _sclip(arm, "idle", 64, keys, loop=True)
    # run: arrasta-se devagar (laço de 24), o abdômen balança
    keys = {"root": _lp(24, 2, lambda ph: (Z0, (0, 0.025 * abs(s(ph)), 0), ONE)),
            "body": _lp(24, 2, lambda ph: ((1, 0, 2.5 * s(ph)), Z0, ONE)), "head": _lp(24, 2, lambda ph: ((3, -3 * s(ph), 0), Z0, ONE)),
            "tail": _lp(24, 2, lambda ph: ((2 * s(ph * 2), 3 * s(ph + 0.8), -3 * s(ph)), Z0, ONE)),
            "core": _lp(24, 2, lambda ph: (Z0, Z0, (1 + 0.1 * s(ph * 2),) * 3))}
    for g in L:
        o = grp(g) * math.pi
        sd = _side(g)
        keys[g] = _lp(24, 1, lambda ph, o=o, sd=sd: ((0, -sd * 13 * s(ph + o), sd * max(0.0, 12 * c(ph + o))), Z0, ONE))
    _sclip(arm, "run", 24, keys, loop=True)
    G = {}
    # cuspe (5): empina a frente, o abdômen espreme, a boca dispara
    G["strike"] = ({"body": [K(3, (-9, 0, 0), (0, 0.05, -0.06)), K(5, (3, 0, 0), (0, 0, 0.12)), K(9, (2, 0, 0), (0, 0, 0.08)), K(14, Z0)],
                    "head": [K(3, (-22, 0, 0)), K(5, (8, 0, 0), (0, 0, 0.14)), K(8, (4, 0, 0), (0, 0, 0.08)), K(13, Z0)],
                    "tail": [K(3, (2, 0, 0), Z0, (1.06, 1.06, 1.08)), K(5, (-2, 0, 0), Z0, (0.95, 0.95, 0.9)), K(10, Z0, Z0, (1.01, 1.01, 1.02))],
                    "core": core([(3, 1.3), (5, 0.8), (10, 1.0)]),
                    "leg_1r": _leg("leg_1r", [(3, 6, 16), (5, 10, 0), (10, 0, 0)]), "leg_1l": _leg("leg_1l", [(3, 6, 16), (5, 10, 0), (10, 0, 0)])}, 5, 17)
    # bote (5): o corpo todo dá um tranco para a frente, presas abertas
    G["lunge"] = ({"root": [K(3, Z0, (0, 0, -0.16)), K(5, Z0, (0, 0, 0.42)), K(8, Z0, (0, 0, 0.38)), K(13, Z0, (0, 0, 0.14)), K(17, Z0, (0, 0, 0.03))],
                   "body": [K(3, (-6, 0, 0)), K(5, (3, 0, 0)), K(13, (1, 0, 0))], "head": [K(3, (-18, 0, 0)), K(5, (10, 0, 0)), K(9, (6, 0, 0)), K(14, Z0)],
                   "tail": [K(3, (-3, 0, 0)), K(5, (6, 0, 0)), K(9, (3, 0, 0)), K(15, Z0)], "core": core([(3, 1.2), (5, 0.85), (12, 1.0)]),
                   **legs([(3, -10, 0), (5, 14, 6), (8, 12, 0), (14, 2, 0)])}, 5, 20)
    # nuvem (10): o abdômen incha devagar e solta de uma vez
    G["ground"] = ({"body": [K(5, (3, 0, 0), (0, -0.05, 0)), K(8, (4, 0, 0), (0, -0.07, 0)), K(10, (-3, 0, 0), (0, 0.04, 0)), K(15, Z0)],
                    "head": [K(5, (6, 0, 0)), K(8, (8, 0, 0)), K(10, (-10, 0, 0)), K(16, Z0)],
                    "tail": [K(5, (3, 0, 0), Z0, (1.08, 1.08, 1.12)), K(8, (5, 0, 0), Z0, (1.13, 1.13, 1.2)), K(10, (-2, 0, 0), Z0, (0.92, 0.92, 0.84)), K(13, (0, 0, 0), Z0, (1.03, 1.03, 1.05)),
                             K(18, Z0, Z0, ONE)],
                    "core": core([(5, 1.3), (8, 1.6), (10, 0.7), (16, 1.0)]), **legs([(5, 0, -2), (8, 0, -3), (10, 0, 4), (15, 0, 0)])}, 10, 22)
    # estalo (7): bate as presas, o abdômen treme, os casulos acendem
    G["shout"] = ({"body": [K(4, (4, 0, 0), (0, -0.04, 0)), K(7, (-8, 0, 0), (0, 0.06, 0)), K(13, (-7, 0, 0), (0, 0.05, 0)), K(18, (-2, 0, 0))],
                   "head": [K(4, (8, 0, 0)), K(7, (-20, 0, 0)), K(9, (-12, 0, 0)), K(11, (-20, 0, 0)), K(13, (-12, 0, 0)), K(18, (-3, 0, 0))],
                   "tail": [K(4, (-2, 0, 0)), K(7, (5, 0, 4)), K(9, (5, 0, -4)), K(11, (5, 0, 4)), K(13, (5, 0, -4)), K(18, (1, 0, 0))],
                   "core": core([(4, 0.9), (7, 1.6), (10, 1.4), (13, 1.6), (18, 1.1)]),
                   "leg_1r": _leg("leg_1r", [(4, 0, 0), (7, 8, 34), (13, 8, 30), (18, 0, 0)]), "leg_1l": _leg("leg_1l", [(4, 0, 0), (7, 8, 34), (13, 8, 30), (18, 0, 0)])}, 7, 22)
    # giro (8): roda o abdômen pesado de um lado ao outro
    G["spin"] = ({"body": [K(4, (0, 16, 0)), K(8, (2, -20, 0)), K(12, (2, -22, 0)), K(18, (0, -4, 0))],
                  "head": [K(4, (-6, 10, 0)), K(8, (6, -14, 0)), K(14, (2, -4, 0))],
                  "tail": [K(4, (2, 14, -4)), K(8, (3, -24, 6)), K(12, (3, -20, 5)), K(18, (0, -3, 0))], "core": core([(4, 1.2), (8, 0.9), (14, 1.0)]),
                  **legs([(4, -8, 0), (8, 10, 5), (12, 10, 0), (18, 2, 0)])}, 8, 22)
    # guarda (6): encolhe as patas e baixa a placa
    G["brace"] = ({"body": [K(6, (5, 0, 0), (0, -0.14, 0)), K(12, (5, 0, 0), (0, -0.14, 0))], "head": [K(6, (12, 0, 0)), K(12, (12, 0, 0))],
                   "tail": [K(6, (3, 0, 0), Z0, (0.97, 0.97, 0.95)), K(12, (3, 0, 0), Z0, (0.97, 0.97, 0.95))], "core": core([(6, 0.75), (12, 0.75)]),
                   **{g: [K(6, _leg(g, [(0, 0, 8)])[0][1], (0, -0.08, 0)), K(12, _leg(g, [(0, 0, 8)])[0][1], (0, -0.08, 0))] for g in L}}, 6, 18)
    # Postura (summon, 11): ergue o abdômen, agacha e empurra em três pulsos; o ovo sai atrás
    lay = ({"body": [K(4, (6, 0, 0), (0, 0.03, 0)), K(8, (10, 0, 0), (0, -0.04, 0)), K(11, (7, 0, 0), (0, -0.1, 0)), K(14, (9, 0, 0), (0, -0.06, 0)), K(17, (7, 0, 0), (0, -0.1, 0)), K(22, (2, 0, 0))],
            "head": [K(4, (-6, 0, 0)), K(11, (-12, 0, 0)), K(17, (-10, 0, 0)), K(22, Z0)],
            "tail": [K(4, (8, 0, 0), Z0, (1.04, 1.04, 1.06)), K(8, (14, 0, 0), Z0, (1.1, 1.1, 1.14)), K(11, (4, 0, 0), Z0, (0.94, 0.98, 0.86)), K(14, (9, 0, 0), Z0, (1.06, 1.06, 1.1)),
                     K(17, (4, 0, 0), Z0, (0.95, 0.98, 0.88)), K(22, (1, 0, 0), Z0, ONE)],
            "core": core([(4, 1.2), (8, 1.5), (11, 0.7), (14, 1.3), (17, 0.75), (22, 1.0)]),
            **legs([(4, 0, 0), (8, 0, -2), (11, 0, 5), (14, 0, 0), (17, 0, 5), (22, 0, 0)])}, 11, 26)
    _families(arm, G, {"summon": lay})
    _sclip(arm, "dash", 12, {"root": [K(3, Z0, (0, 0, 0.2)), K(9, Z0, (0, 0, 0.2))], "body": [K(3, (3, 0, 0)), K(9, (3, 0, 0))], "tail": [K(3, (5, 0, 0)), K(9, (5, 0, 0))],
                             **legs([(3, -14, 0), (6, 14, 5), (9, -12, 0)])})
    _sclip(arm, "jump", 14, {"root": [K(3, Z0, (0, -0.05, 0)), K(7, Z0, (0, 0.32, 0)), K(11, Z0, (0, 0.04, 0))], "tail": [K(3, (-3, 0, 0)), K(7, (5, 0, 0)), K(11, (-2, 0, 0))],
                             **legs([(3, 0, 4), (7, 0, -14), (11, 0, 3)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-4, 0, 3), (0, 0.02, -0.06)), K(5, (2, 0, -2)), K(8, Z0)], "head": [K(2, (-14, 0, 5)), K(5, (5, 0, -3))],
                            "tail": [K(2, (3, 0, -4), Z0, (1.03, 1.03, 0.95)), K(5, (-1, 0, 2))], "core": core([(2, 0.7), (6, 1.0)]), **legs([(2, 0, 5), (6, 0, 0)])})
    # die: tomba, as patas encolhem para cima como aranha morta, o abdômen murcha e os casulos apagam
    die = {"body": [K(4, (-8, 0, -3), (0, 0.05, 0)), K(10, (3, 0, 5), (0, -0.2, 0)), K(16, (4, 0, 8), (0, -0.28, 0)), K(20, (4, 0, 9), (0, -0.3, 0)), K(23, (4, 0, 8.5), (0, -0.29, 0)),
                    K(26, (4, 0, 9), (0, -0.3, 0))],
           "head": [K(4, (-20, 0, 0)), K(10, (6, 8, 0)), K(16, (10, 12, 4)), K(20, (12, 14, 5))],
           "tail": [K(4, (4, 0, 0), Z0, (1.06, 1.06, 1.1)), K(10, (-2, 0, 4), Z0, (1.0, 1.0, 0.9)), K(16, (-4, 0, 7), Z0, (1.04, 1.04, 0.72)), K(20, (-5, 0, 8), Z0, (1.06, 1.06, 0.62)),
                    K(23, (-5, 0, 8), Z0, (1.05, 1.05, 0.64)), K(26, (-5, 0, 8), Z0, (1.06, 1.06, 0.62))],
           "core": core([(4, 1.7), (9, 0.8), (13, 1.2), (18, 0.3)])}
    for i, g in enumerate(L):
        f0 = 4 + i
        die[g] = [K(f0, _leg(g, [(0, 0, 10)])[0][1]), K(f0 + 6, _leg(g, [(0, 0, 44)])[0][1], (0, -0.2, 0)), K(f0 + 10, _leg(g, [(0, 0, 58)])[0][1], (0, -0.3, 0)),
                  K(f0 + 13, _leg(g, [(0, 0, 54)])[0][1], (0, -0.3, 0))]
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# Ovo da Avó (lacaio parado): `hatch` = abre e choca; `die` = esmagado
# ---------------------------------------------------------------------------
EGG_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.1), (0, 0, 0.4), "root"),
    "core": ((0, 0, 0.5), (0, 0, 0.7), "body"),
}
EGG_LIDS = (math.radians(-90), math.radians(30), math.radians(150))
for _i, _a in enumerate(EGG_LIDS):
    EGG_BONES["lid_%s" % "abc"[_i]] = ((math.cos(_a) * 0.3, math.sin(_a) * 0.3, 0.4), (math.cos(_a) * 0.3, math.sin(_a) * 0.3, 0.6), "body")


def hive_egg(cid="mob_hive_egg"):
    """Ovo de seda (~1,0 m) numa almofada de raízes: casca clara, miolo âmbar que aparece pelas frestas entre as 3 abas de quitina."""
    arm = mk.lp.make_armature("rig_" + cid, EGG_BONES)
    M = _mats(cid)
    P = _Parts()
    P.add("root", _floor(_dome("pad", (0, 0, 0.03), (0.5, 0.5, 0.07), M["moss_d"], 1, False)))
    for k in range(5):
        a = math.tau * (k + 0.3) / 5
        d = V((math.cos(a), math.sin(a), 0))
        P.add("root", _vine("rootlet%d" % k, [d * 0.2 + V((0, 0, 0.16)), d * 0.5 + V((0, 0, 0.1)), d * (0.7 + 0.1 * (k % 2)) + V((0, 0, 0.01))], 0.07, 0.02, M["root"], 5, 2))
    P.add("body", mk.blob("shell", 1.0, (0, 0, 0.5), M["silk"], (0.36, 0.36, 0.48), 2), _flat(ck.tube("collar", (0, 0, 0.1), (0, 0, 0.26), 0.3, 0.34, M["flesh_d"], 8)))
    P.add("core", mk.blob("yolk", 1.0, (0, 0, 0.56), M["amber"], (0.33, 0.33, 0.47), 2))
    for i, a in enumerate(EGG_LIDS):
        d = V((math.cos(a), math.sin(a), 0))
        t = V((-d.y, d.x, 0))
        P.add("lid_%s" % "abc"[i], _flat(ck.blade("lid", d * 0.36 + V((0, 0, 0.34)), d * 0.04 + V((0, 0, 1.04)), 0.62, 0.07, M["chitin"], t, 0.4)),
              _flat(ck.blade("lid_rib", d * 0.4 + V((0, 0, 0.36)), d * 0.1 + V((0, 0, 0.98)), 0.14, 0.09, M["chitin_l"], t, 0.4)))
    P.finish(arm, cid)
    s = math.sin
    lids = lambda seq: {"lid_%s" % "abc"[i]: [K(f, _tilt(a, d)) for f, d in seq] for i, a in enumerate(EGG_LIDS)}
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    _sclip(arm, "idle", 48, {"core": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.07 * s(ph * 2),) * 3)),
                             "body": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.02 * s(ph * 2), 1 - 0.02 * s(ph * 2), 1 + 0.02 * s(ph * 2)))),
                             **{"lid_%s" % "abc"[i]: _lp(48, 4, lambda ph, a=a, i=i: (_tilt(a, 3 + 3 * s(ph * 2 + i)), Z0, ONE)) for i, a in enumerate(EGG_LIDS)}}, loop=True)
    _sclip(arm, "run", 16, {}, loop=True)
    pulse = ({"body": [K(6, Z0, Z0, (1.06, 0.92, 1.06)), K(10, Z0, Z0, (0.95, 1.1, 0.95)), K(14, Z0, Z0, (1.02, 0.98, 1.02)), K(18, Z0, Z0, ONE)],
              "core": core([(6, 0.8), (10, 1.3), (14, 1.1), (20, 1.0)]), **lids([(6, 0), (10, 24), (14, 12), (20, 0)])}, 10, 22)
    _families(arm, {"pulse": pulse}, table=MINION)
    _sclip(arm, "hit", 10, {"body": [K(2, (-8, 0, 5), Z0, (1.05, 0.92, 1.05)), K(5, (4, 0, -3)), K(8, Z0)], "core": core([(2, 0.8), (6, 1.0)]), **lids([(2, 14), (6, 0)])})
    # hatch: treme, as abas abrem como flor, o miolo incha e sai (some): a cria nasce ali
    _sclip(arm, "hatch", 26, {"body": [K(3, (0, 0, 5)), K(5, (0, 0, -5)), K(7, (0, 0, 5)), K(9, (0, 0, -4)), K(12, Z0, Z0, (1.1, 0.86, 1.1)), K(16, Z0, Z0, (1.04, 0.6, 1.04)), K(26, Z0, Z0, (1.04, 0.56, 1.04))],
                              "core": [K(4, sc=1.1), K(9, sc=1.3), K(12, Z0, (0, 0.2, 0), 1.5), K(15, Z0, (0, 0.4, 0), 0.6), K(17, Z0, (0, 0.3, 0), 0.001), K(26, Z0, (0, 0.3, 0), 0.001)],
                              **lids([(9, 6), (12, 70), (15, 96), (18, 88), (21, 94), (26, 92)])})
    # die: esmagado. A casca afunda, as abas caem para fora, o miolo apaga
    _sclip(arm, "die", 24, {"body": [K(3, (0, 0, 6), Z0, (1.1, 0.85, 1.1)), K(8, (0, 0, -3), Z0, (1.25, 0.45, 1.25)), K(12, Z0, Z0, (1.3, 0.3, 1.3)), K(15, Z0, Z0, (1.28, 0.33, 1.28)), K(18, Z0, Z0, (1.3, 0.3, 1.3))],
                            "core": core([(3, 1.3), (8, 0.5), (12, 0.001)]),
                            **lids([(3, 10), (8, 50), (12, 84), (15, 78), (18, 84)])})
    _plant(arm, cid)
    return arm


# ---------------------------------------------------------------------------
# A Rainha-Ninhada: vespa-larva deitada em ferradura
# ---------------------------------------------------------------------------
QUEEN_DX = 0.3
QUEEN_PATH = [(0.5, -1.25, 0.72), (0.62, -0.5, 0.66), (0.7, 0.4, 0.68), (0.3, 1.3, 0.66), (-0.6, 1.72, 0.6), (-1.42, 1.25, 0.55), (-1.84, 0.35, 0.55), (-1.86, -0.55, 0.62),
              (-1.74, -1.1, 0.72)]
QUEEN_R = [0.56, 0.74, 0.86, 0.84, 0.72, 0.6, 0.47, 0.36, 0.27]
QUEEN_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0.9, 0.3, 0.3), (0.9, 0.3, 0.6), "root"),            # tórax + os anéis gordos
    "head": ((0.8, -1.3, 0.7), (0.8, -1.3, 0.9), "body"),
    "wing_r": ((1.22, -0.5, 1.2), (1.22, -0.5, 1.4), "body"),
    "wing_l": ((0.6, -0.5, 1.26), (0.6, -0.5, 1.46), "body"),
    "core": ((1.2, 0.8, 1.0), (1.2, 0.8, 1.2), "body"),            # bolsas de ovos no flanco (escala = pulso)
    "seg1": ((0.3, 1.5, 0.4), (0.3, 1.5, 0.6), "body"),            # a volta de trás
    "seg2": ((-1.1, 1.2, 0.4), (-1.1, 1.2, 0.6), "seg1"),          # a cauda que vem para a frente: Y+ = fecha para dentro, X- = ergue
    "seg3": ((-1.55, -0.1, 0.5), (-1.55, -0.1, 0.7), "seg2"),
    "sting": ((-1.46, -0.95, 0.66), (-1.46, -0.95, 0.86), "seg3"),
}
QUEEN_CUTS = (0.44, 0.66, 0.84, 0.955)       # fração do caminho em que cada osso da cauda começa (seg1, seg2, seg3, sting)


def brood_queen(cid="mob_brood_queen"):
    arm = mk.lp.make_armature("rig_" + cid, QUEEN_BONES)
    M = _mats(cid)
    P = _Parts()
    ch, chl, chd, ink = M["chitin"], M["chitin_l"], M["chitin_d"], M["ink"]
    off = V((QUEEN_DX, 0, 0))
    path = [V(q) + off for q in QUEEN_PATH]
    sub = 6
    cr = _cr(path, sub)
    rad = lambda t: (lambda x: QUEEN_R[min(int(x), len(QUEEN_R) - 2)] * (1 - (x - min(int(x), len(QUEEN_R) - 2))) + QUEEN_R[min(int(x), len(QUEEN_R) - 2) + 1] * (x - min(int(x), len(QUEEN_R) - 2)))(t * (len(QUEEN_R) - 1))
    # anéis: um a cada ~0,55 raio ao longo do caminho
    dist, acc = [0.0], 0.0
    for i in range(1, len(cr)):
        acc += (cr[i] - cr[i - 1]).length
        dist.append(acc)

    def at(d):
        for i in range(1, len(cr)):
            if dist[i] >= d:
                k = (d - dist[i - 1]) / max(1e-6, dist[i] - dist[i - 1])
                return cr[i - 1].lerp(cr[i], k), (cr[i] - cr[i - 1]).normalized()
        return cr[-1], (cr[-1] - cr[-2]).normalized()

    d, n = 0.25, 0
    while d < acc - 0.1:
        t = d / acc
        rr = rad(t)
        pos, tg = at(d)
        bone = "body" if t < QUEEN_CUTS[0] else "seg1" if t < QUEEN_CUTS[1] else "seg2" if t < QUEEN_CUTS[2] else "seg3" if t < QUEEN_CUTS[3] else "sting"
        yaw = math.atan2(tg.y, tg.x)
        ring = [mk.blob("ring%d" % n, 1.0, (0, 0, 0), M["flesh_l" if n % 2 else "flesh"], (rr * 0.5, rr, rr * 0.86), 2),
                _flat(mk.blob("plate%d" % n, 1.0, (0, 0, rr * 0.42), ch if n % 2 else chl, (rr * 0.44, rr * 0.86, rr * 0.56), 1)),
                mk.blob("dot%d_a" % n, rr * 0.1, (0, rr * 0.9, rr * 0.2), M["amber"], (1, 0.5, 1), 1), mk.blob("dot%d_b" % n, rr * 0.1, (0, -rr * 0.9, rr * 0.2), M["amber"], (1, 0.5, 1), 1)]
        q = V((1, 0, 0)).rotation_difference(V((math.cos(yaw), math.sin(yaw), 0)))
        for o in ring:
            for v in o.data.vertices:
                v.co = q @ v.co + V((pos.x, pos.y, max(pos.z, rr * 0.86)))
        P.add(bone, ring)
        d += rr * 0.6
        n += 1
    # tórax: placa maior + toquinhos de pata
    th = path[0] + V((0.02, 0.2, 0))
    P.add("body", _dome("thorax", th + V((0, 0, 0.14)), (0.62, 0.66, 0.6), chd, 2), _dome("thorax_plate", th + V((0, 0.05, 0.46)), (0.54, 0.56, 0.3), chl, 1))
    for k, (sx, y) in enumerate(((1, -0.2), (-1, -0.2), (1, 0.2), (-1, 0.2), (1, 0.55), (-1, 0.55))):
        P.add("body", _limb3("stub%d" % k, [th + V((sx * 0.45, y, -0.2)), th + V((sx * 0.8, y - 0.1, -0.3)), V((th.x + sx * 0.86, th.y + y - 0.14, 0.0))], [0.09, 0.07, 0.02], chd, 4))
    # bolsas de ovos (âmbar) no flanco de fora dos anéis gordos
    for k, (x, y, z, rr) in enumerate(((1.58, 0.3, 0.86, 0.26), (1.36, 0.95, 0.96, 0.22), (1.5, -0.3, 0.8, 0.2), (0.9, 1.6, 0.98, 0.2))):
        P.add("core", _sac("eggsac%d" % k, (x + QUEEN_DX * 0.0, y, z), rr, M, (x - 0.9, y - 0.4, 0.7)))
    # cabeça de vespa
    hc = path[0] + V((0.0, -0.62, 0.1))
    P.add("head", _dome("head", hc, (0.44, 0.38, 0.4), chl, 2), _dome("brow", hc + V((0, -0.1, 0.26)), (0.4, 0.3, 0.14), ch, 1))
    for sx in (1, -1):
        P.add("head", mk.blob("eye%d" % sx, 1.0, hc + V((sx * 0.33, -0.12, 0.06)), ink, (0.16, 0.2, 0.25), 2),
              mk.blob("eye_glint%d" % sx, 0.05, hc + V((sx * 0.42, -0.24, 0.16)), M["amber"], (1, 1, 1), 1),
              _limb3("mandible%d" % sx, [hc + V((sx * 0.2, -0.3, -0.2)), hc + V((sx * 0.3, -0.6, -0.3)), hc + V((sx * 0.06, -0.74, -0.36))], [0.1, 0.07, 0.015], M["bone"], 4),
              _limb3("antenna%d" % sx, [hc + V((sx * 0.14, -0.22, 0.34)), hc + V((sx * 0.3, -0.5, 0.62)), hc + V((sx * 0.42, -0.74, 0.5))], [0.035, 0.028, 0.012], chd, 4))
    # asas atrofiadas: dois pares curtos e amassados
    for bone, sx in (("wing_r", 1), ("wing_l", -1)):
        w0 = V(QUEEN_BONES[bone][0]) + V((0, 0, -0.06))
        P.add(bone, _flat(ck.blade("wing_a", w0, w0 + V((sx * 0.74, 0.5, 0.34)), 0.36, 0.02, M["silk"], (0, 1, -0.2), 0.55)),
              _flat(ck.blade("wing_b", w0 + V((0, 0.14, -0.04)), w0 + V((sx * 0.5, 0.74, 0.12)), 0.26, 0.02, M["silk_d"], (sx * 0.6, -0.4, 0.2), 0.5)),
              _limb3("wing_vein", [w0, w0 + V((sx * 0.4, 0.24, 0.24)), w0 + V((sx * 0.7, 0.46, 0.33))], [0.03, 0.022, 0.01], chd, 3))
    # ferrão de osso
    tip0 = path[-1]
    P.add("sting", _dome("sting_bulb", tip0 + V((0.04, -0.14, 0.06)), (0.27, 0.3, 0.26), chd, 1),
          _sweep("sting", _cr([tip0 + V((0.06, -0.3, 0.1)), tip0 + V((0.16, -0.72, 0.2)), tip0 + V((0.3, -1.06, 0.12)), tip0 + V((0.4, -1.3, -0.08))], 3), (0.15, 0.012), M["bone"], 5),
          mk.blob("venom", 0.06, tip0 + V((0.4, -1.32, -0.12)), M["acid_l"], (1, 1, 1.3), 1))
    for k, y in enumerate((-0.4, -0.6)):
        P.add("sting", _flat(mk.cone("barb%d" % k, tip0 + V((0.1, y, 0.14)), tip0 + V((0.02, y + 0.2, 0.36)), 0.05, M["bone"], 4)))
    P.finish(arm, cid)
    _queen_clips(arm)
    _plant(arm, cid)
    return arm


def _queen_clips(arm):
    s, c = math.sin, math.cos
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    # cauda: [(quadro, fecha°, ergue°)] repartidos por seg2/seg3/sting (fecha = para dentro, na direção da frente da cabeça)
    tail = lambda seq, w=(0.42, 0.33, 0.25): {b: [K(k[0], (-(k[2] if len(k) > 2 else 0) * w[i] * 1.4, k[1] * w[i], 0)) for k in seq] for i, b in enumerate(("seg2", "seg3", "sting"))}
    wings = lambda seq: {"wing_r": [K(f, (0, 0, a)) for f, a in seq], "wing_l": [K(f, (0, 0, -a)) for f, a in seq]}
    buzz = lambda f0, f1, lo=10, hi=42: [(f, hi if (f - f0) % 2 == 0 else lo) for f in range(f0, f1 + 1)]
    keys = {"body": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.02 * s(ph), 1 + 0.03 * s(ph), 1 + 0.02 * s(ph)))),
            "head": _lp(48, 4, lambda ph: ((4 * s(ph + 0.5), 8 * s(ph), 0), Z0, ONE)),
            "seg1": _lp(48, 4, lambda ph: ((0, 2 * s(ph + 0.6), 0), Z0, (1 + 0.025 * s(ph + 0.8),) * 3)),
            "seg2": _lp(48, 4, lambda ph: ((-2 * s(ph), 3 * s(ph + 1.2), 0), Z0, ONE)),
            "seg3": _lp(48, 4, lambda ph: ((-3 * s(ph + 0.5), 4 * s(ph + 1.8), 0), Z0, ONE)),
            "sting": _lp(48, 4, lambda ph: ((-5 * s(ph + 1.0), 6 * s(ph + 2.4), 0), Z0, ONE)),
            "wing_r": _lp(48, 2, lambda ph: ((0, 0, 5 + 5 * s(ph * 6)), Z0, ONE)), "wing_l": _lp(48, 2, lambda ph: ((0, 0, -5 - 5 * s(ph * 6 + 1)), Z0, ONE)),
            "core": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.1 * s(ph * 2),) * 3))}
    _sclip(arm, "idle", 48, keys, loop=True)
    # run: rasteja em ondas (os anéis incham de trás para a frente), as asas zunem sem levantar nada
    keys = {"root": _lp(20, 2, lambda ph: (Z0, (0, 0, 0.05 * s(ph)), ONE)),
            "body": _lp(20, 2, lambda ph: ((0, 4 * s(ph), 0), Z0, (1 + 0.03 * s(ph + 1.0), 1 + 0.05 * s(ph + 1.0), 1 - 0.03 * s(ph + 1.0)))),
            "head": _lp(20, 2, lambda ph: ((3 * s(ph * 2), -5 * s(ph), 0), Z0, ONE)),
            "seg1": _lp(20, 2, lambda ph: ((0, -5 * s(ph + 0.7), 0), Z0, (1 + 0.05 * s(ph + 2.0),) * 3)),
            "seg2": _lp(20, 2, lambda ph: ((-3, 5 * s(ph + 1.4), 0), Z0, (1 + 0.04 * s(ph + 3.0),) * 3)),
            "seg3": _lp(20, 2, lambda ph: ((-4, 5 * s(ph + 2.1), 0), Z0, ONE)), "sting": _lp(20, 2, lambda ph: ((-6, 6 * s(ph + 2.8), 0), Z0, ONE)),
            "wing_r": _lp(20, 1, lambda ph: ((0, 0, 22 + 16 * s(ph * 5)), Z0, ONE)), "wing_l": _lp(20, 1, lambda ph: ((0, 0, -22 - 16 * s(ph * 5)), Z0, ONE)),
            "core": _lp(20, 2, lambda ph: (Z0, Z0, (1 + 0.08 * s(ph * 2),) * 3))}
    _sclip(arm, "run", 20, keys, loop=True)
    G = {}
    # ferroada (5): a cauda arma para fora e para o alto e espeta à frente da cabeça
    G["strike"] = ({"body": [K(3, (0, -4, 0)), K(5, (0, 5, 0), (0, 0, 0.1)), K(9, (0, 3, 0), (0, 0, 0.06)), K(14, Z0)],
                    "head": [K(3, (-8, 10, 0)), K(5, (6, -8, 0)), K(10, Z0)], "seg1": [K(3, (0, -6, 0)), K(5, (0, 10, 0)), K(8, (0, 8, 0)), K(14, Z0)],
                    **tail([(3, -34, 26), (5, 76, 6), (7, 72, 5), (10, 40, 8), (14, 6, 0)]), **wings([(3, 30), (5, 8), (10, 6)]), "core": core([(3, 1.15), (5, 0.9), (10, 1.0)])}, 5, 17)
    # bote (5): a cabeça recua e morde longe, o corpo estica
    G["lunge"] = ({"root": [K(3, Z0, (0, 0, -0.2)), K(5, Z0, (0, 0, 0.5)), K(8, Z0, (0, 0, 0.45)), K(13, Z0, (0, 0, 0.16)), K(17, Z0, (0, 0, 0.03))],
                   "body": [K(3, Z0, Z0, (1.04, 0.94, 1.04)), K(5, Z0, Z0, (0.96, 1.08, 0.97)), K(9, Z0, Z0, (0.98, 1.04, 0.98)), K(15, Z0, Z0, ONE)],
                   "head": [K(3, (-16, 0, 0), (0, 0.04, -0.1)), K(5, (8, 0, 0), (0, 0, 0.2)), K(8, (6, 0, 0), (0, 0, 0.16)), K(14, Z0)],
                   **tail([(3, 6, 8), (5, -14, 4), (9, -8, 2), (15, 0, 0)]), **wings([(3, 34), (5, 44), (7, 20), (9, 40), (13, 8)]), "core": core([(3, 1.2), (5, 0.9), (12, 1.0)])}, 5, 20)
    # golpe de cauda no chão (10): ergue a cauda bem alto e desce na frente
    G["ground"] = ({"body": [K(5, (0, -3, 0)), K(8, (0, -5, 0)), K(10, (0, 6, 0)), K(16, Z0)], "head": [K(5, (-6, 6, 0)), K(8, (-10, 8, 0)), K(10, (8, -6, 0)), K(16, Z0)],
                    "seg1": [K(5, (0, -5, 0)), K(8, (0, -8, 0)), K(10, (0, 10, 0)), K(13, (0, 8, 0)), K(18, Z0)],
                    **tail([(5, -10, 40), (8, 6, 62), (10, 66, -2), (13, 60, 0), (18, 8, 0)]), **wings([(5, 20), (8, 40), (10, 6), (14, 4)]),
                    "core": core([(5, 1.2), (8, 1.35), (10, 0.8), (16, 1.0)])}, 10, 22)
    # zumbido (7): a cabeça ergue, as asas atrofiadas vibram, o ferrão chocalha
    G["shout"] = ({"body": [K(4, Z0, Z0, (1.03, 1.0, 1.03)), K(7, (0, 0, 0), Z0, (1.05, 1.0, 1.06)), K(13, Z0, Z0, (1.05, 1.0, 1.06)), K(18, Z0, Z0, ONE)],
                   "head": [K(4, (8, 0, 0)), K(7, (-24, 8, 0), (0, 0.06, 0)), K(10, (-22, -8, 0), (0, 0.06, 0)), K(13, (-24, 6, 0), (0, 0.06, 0)), K(18, (-4, 0, 0))],
                   **tail([(4, 0, 6), (7, -10, 30), (9, 4, 26), (11, -10, 30), (13, 4, 26), (18, 0, 4)]), **wings(buzz(5, 15) + [(18, 6)]),
                   "core": core([(4, 0.9), (7, 1.5), (10, 1.35), (13, 1.5), (18, 1.1)])}, 7, 22)
    # varredura (8): a cauda abre larga e varre a frente toda de fora para dentro
    G["spin"] = ({"body": [K(4, (0, -6, 0)), K(8, (0, 8, 0)), K(12, (0, 9, 0)), K(18, (0, 1, 0))], "head": [K(4, (0, 12, 0)), K(8, (0, -10, 0)), K(14, Z0)],
                  "seg1": [K(4, (0, -12, 0)), K(8, (0, 14, 0)), K(12, (0, 16, 0)), K(18, (0, 2, 0))],
                  **tail([(4, -52, 10), (8, 70, 4), (12, 96, 4), (15, 60, 6), (20, 8, 0)]), **wings([(4, 26), (8, 6), (14, 6)]), "core": core([(4, 1.2), (8, 0.9), (14, 1.0)])}, 8, 24)
    # guarda (6): enrola a cauda por cima da frente, esconde a cabeça
    G["brace"] = ({"body": [K(6, Z0, Z0, (1.03, 0.97, 0.98)), K(12, Z0, Z0, (1.03, 0.97, 0.98))], "head": [K(6, (14, 16, 0), (0, -0.04, -0.1)), K(12, (14, 16, 0), (0, -0.04, -0.1))],
                   "seg1": [K(6, (0, 8, 0)), K(12, (0, 8, 0))], **tail([(6, 60, 4), (12, 60, 4)]), **wings([(6, -4), (12, -4)]), "core": core([(6, 0.75), (12, 0.75)])}, 6, 18)
    # Postura (summon, 11): uma onda incha os anéis de frente para trás, a cauda ergue e segura, as bolsas espremem
    lay = ({"body": [K(4, Z0, Z0, (1.06, 0.98, 1.08)), K(8, Z0, Z0, (0.97, 1.03, 0.96)), K(11, Z0, Z0, (1.03, 0.98, 1.04)), K(16, Z0, Z0, (0.98, 1.02, 0.98)), K(22, Z0, Z0, ONE)],
            "head": [K(4, (-10, 0, 0)), K(11, (6, 6, 0)), K(18, (-3, 0, 0)), K(24, Z0)],
            "seg1": [K(4, Z0, Z0, 1.0), K(8, (0, -3, 0), Z0, 1.12), K(11, (0, -2, 0), Z0, 0.95), K(14, Z0, Z0, 1.08), K(17, Z0, Z0, 0.96), K(22, Z0, Z0, 1.0)],
            "seg2": [K(4, (-4, 0, 0)), K(8, (-10, -4, 0), Z0, 1.0), K(11, (-12, -6, 0), Z0, 1.14), K(14, (-10, -5, 0), Z0, 0.95), K(17, (-11, -6, 0), Z0, 1.1), K(20, (-8, -3, 0), Z0, 0.97),
                     K(25, Z0, Z0, 1.0)],
            "seg3": [K(8, (-8, -4, 0)), K(11, (-12, -6, 0)), K(14, (-12, -6, 0), Z0, 1.12), K(17, (-10, -5, 0), Z0, 0.96), K(20, (-8, -4, 0), Z0, 1.08), K(25, Z0, Z0, 1.0)],
            "sting": [K(8, (-10, -6, 0)), K(11, (-16, -10, 0)), K(20, (-14, -8, 0)), K(25, Z0)],
            **wings([(4, 10), (8, 26), (11, 6), (14, 22), (17, 6), (22, 4)]), "core": core([(4, 1.2), (8, 1.45), (11, 0.7), (14, 1.3), (17, 0.75), (22, 1.0)])}, 11, 28)
    _families(arm, G, {"summon": lay})
    _sclip(arm, "dash", 12, {"root": [K(3, Z0, (0, 0, 0.25)), K(9, Z0, (0, 0, 0.25))], "body": [K(3, Z0, Z0, (0.96, 1.08, 0.97)), K(9, Z0, Z0, (0.96, 1.08, 0.97))],
                             "head": [K(3, (8, 0, 0)), K(9, (8, 0, 0))], **tail([(3, -16, 6), (9, -16, 6)]), **wings(buzz(2, 10, 14, 44))})
    _sclip(arm, "jump", 14, {"root": [K(3, Z0, (0, -0.03, 0)), K(7, Z0, (0, 0.3, 0)), K(11, Z0, (0, 0.03, 0))], "head": [K(7, (-8, 0, 0))], **tail([(7, 10, 10)]), **wings(buzz(3, 11, 14, 46))})
    _sclip(arm, "hit", 10, {"body": [K(2, (0, -3, 0), (0, 0, -0.06), (1.04, 0.96, 1.03)), K(5, (0, 2, 0)), K(8, Z0)], "head": [K(2, (-14, 10, 0)), K(5, (5, -4, 0))],
                            "seg1": [K(2, (0, -5, 0)), K(5, (0, 3, 0))], **tail([(2, -14, 12), (5, 6, 0), (8, 0, 0)]), **wings([(2, 36), (4, 10), (6, 24), (8, 4)]),
                            "core": core([(2, 0.7), (6, 1.0)])})
    # die: desenrola e desaba: a cauda abre para fora e cai, os anéis murcham, as asas arriam, a cabeça tomba de lado
    die = {"body": [K(4, Z0, Z0, (1.05, 0.98, 1.08)), K(10, (0, -3, 0), Z0, (1.02, 1.0, 0.92)), K(16, (0, -5, 0), Z0, (1.05, 1.0, 0.78)), K(20, (0, -6, 0), Z0, (1.06, 1.0, 0.72)),
                    K(23, (0, -6, 0), Z0, (1.06, 1.0, 0.74)), K(26, (0, -6, 0), Z0, (1.06, 1.0, 0.72))],
           "head": [K(4, (-22, 0, 0), (0, 0.06, 0)), K(10, (4, 14, 10)), K(16, (10, 24, 22), (0, -0.06, 0)), K(20, (12, 28, 28), (0, -0.1, 0)), K(23, (12, 27, 27), (0, -0.1, 0)),
                    K(26, (12, 28, 28), (0, -0.1, 0))],
           "seg1": [K(4, (0, 6, 0)), K(10, (0, -8, 0)), K(16, (0, -14, 0)), K(20, (0, -16, 0))],
           **tail([(4, 30, 30), (9, -10, 34), (14, -40, 10), (18, -56, -4), (21, -52, -2), (24, -56, -4)]),
           **wings([(4, 40), (6, 12), (8, 36), (10, 8), (14, -10), (18, -16)]), "core": core([(4, 1.6), (9, 0.9), (13, 1.2), (18, 0.3)])}
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# helpers dos chefes parados (peças em roda: abas, costelas, pétalas, tentáculos, braços)
# ---------------------------------------------------------------------------
FR = -math.pi / 2                    # azimute da frente (-Y)


def _add3(*vs):
    return tuple(sum(v[i] for v in vs) for i in range(3))


def _pol(a, r, z=0.0):
    return V((math.cos(a) * r, math.sin(a) * r, z))


def _floor(o, z=0.0):
    """Corta rente ao chão (peça meio enterrada: o que passaria do chão fica no plano z)."""
    for v in o.data.vertices:
        if v.co.z < z:
            v.co.z = z
    return o


def _spin(objs, a):
    """Peças modeladas no azimute 0 (+X) giradas em volta de Z para o azimute a."""
    ca, sa = math.cos(a), math.sin(a)
    for o in objs:
        for v in o.data.vertices:
            v.co = V((v.co.x * ca - v.co.y * sa, v.co.x * sa + v.co.y * ca, v.co.z))
    return objs


def _tl(az, seq):
    """Osso de pé que tomba: seq = [(quadro, para fora°[, para a frente°[, escala]])] (fora = azimute az da peça)."""
    return [K(q[0], _add3(_tilt(az, q[1]), _tilt(FR, q[2] if len(q) > 2 else 0.0)), Z0, q[3] if len(q) > 3 else ONE) for q in seq]


def _two(pairs, seq):
    """Membro de 2 ossos de pé (base, ponta): pairs = {(osso da base, osso da ponta): azimute de fora};
    seq = [(quadro, base fora°, ponta fora°[, frente°[, tangente°]])] (a ponta leva metade da frente/tangente)."""
    d = {}
    for (a, b), az in pairs.items():
        ka, kb = [], []
        for q in seq:
            fw = q[3] if len(q) > 3 else 0.0
            tn = q[4] if len(q) > 4 else 0.0
            ka.append(K(q[0], _add3(_tilt(az, q[1]), _tilt(FR, fw), _tilt(az + math.pi / 2, tn))))
            kb.append(K(q[0], _add3(_tilt(az, q[2]), _tilt(FR, fw * 0.5), _tilt(az + math.pi / 2, tn * 0.5))))
        d[a], d[b] = ka, kb
    return d


def _brain(name, c, size, M, rnd, n=8, r=0.11, top=1.2):
    """Lobo de cérebro-coral: miolo escuro liso + cristas claras que descem em meandros do topo até a base."""
    c = V(c)
    out = [_floor(mk.blob(name, 1.0, c, M["coral_d"], tuple(size), 3))]
    for j in range(n):
        az0 = math.tau * (j + 0.4 * rnd.random()) / n
        ph, fq, amp = rnd.uniform(0, math.tau), rnd.uniform(5.0, 8.0), rnd.uniform(0.2, 0.32)
        pts = []
        for i in range(8):
            t = i / 7
            el = top - (top - 0.1) * t
            az = az0 + amp * math.sin(t * fq + ph) * (0.5 + 0.5 * t)
            p = c + V((math.cos(az) * math.cos(el) * size[0], math.sin(az) * math.cos(el) * size[1], math.sin(el) * size[2])) * 1.01
            if p.z < r * 0.7:
                break
            pts.append(p)
        if len(pts) >= 3:
            cr = _cr(pts, 2)
            out.append(_sweep("%s_ridge%d" % (name, j), cr, [r] * len(cr), M["coral"], 4))
    out.append(_dome(name + "_knot", c + V((0, 0, size[2] * 0.97)), (r * 2.6, r * 2.6, r * 1.3), M["coral"], 1, False))
    return out


def _hum(name, c, radii, gap, M, d=(0, 0, 1), thick=0.035):
    """Anéis de zumbido: aros finos e claros empilhados no ar a partir de c, ao longo de d."""
    out = []
    for i, rr in enumerate(radii):
        out.append(_hoop("%s%d" % (name, i), (0, 0, gap * i), rr, thick, M["silk"], 14, 4))
    return _aim(out, c, d)


def _still_extras(arm, squash, extra=None):
    """dash/jump de chefe que não sai do lugar: só um tranco do corpo (extra = chaves a mais, iguais nos dois)."""
    extra = extra or {}
    _sclip(arm, "dash", 12, {"body": [K(3, Z0, Z0, squash), K(9, Z0, Z0, squash)], **extra})
    _sclip(arm, "jump", 14, {"body": [K(3, Z0, Z0, squash), K(7, Z0, Z0, (2 - squash[0], 2 - squash[1], 2 - squash[2])), K(11, Z0, Z0, squash)], **extra})


# ---------------------------------------------------------------------------
# A Válvula-Mor: anel de músculo em volta de um poço de ácido, 4 abas, 6 tentáculos
# ---------------------------------------------------------------------------
VALVE_T = tuple(FR + math.pi / 6 + k * math.pi / 3 for k in range(6))      # 0 e 5 = par da frente, 1 e 4 = lados, 2 e 3 = trás
VALVE_F = tuple(math.pi / 4 + k * math.pi / 2 for k in range(4))
VALVE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),                 # o anel (escala = contrai)
    "core": ((0, 0, 0.9), (0, 0, 1.1), "body"),                  # glândulas âmbar no alto do anel
    "acid": ((0, 0, 0.5), (0, 0, 0.7), "root"),                  # o ácido do poço: sobe (loc Y) e alarga
}
for _i, _a in enumerate(VALVE_F):
    VALVE_BONES["flap_%s" % "abcd"[_i]] = (tuple(_pol(_a, 1.2, 0.85)), tuple(_pol(_a, 1.2, 1.05)), "body")
for _i, _a in enumerate(VALVE_T):
    VALVE_BONES["t%da" % _i] = (tuple(_pol(_a, 2.0, 0.3)), tuple(_pol(_a, 2.0, 0.5)), "root")      # pivô DENTRO do calombo parado: a base não fura o chão
    VALVE_BONES["t%db" % _i] = (tuple(_pol(_a, 2.05, 1.2)), tuple(_pol(_a, 2.05, 1.4)), "t%da" % _i)
VALVE_PAIRS = {("t%da" % i, "t%db" % i): a for i, a in enumerate(VALVE_T)}


def grand_valve(cid="mob_grand_valve"):
    arm = mk.lp.make_armature("rig_" + cid, VALVE_BONES)
    M = _mats(cid)
    P = _Parts()
    ch, chl, chd = M["chitin"], M["chitin_l"], M["chitin_d"]
    # ---------------- anel de músculo ----------------
    P.add("body", _floor(_hoop("ring", (0, 0, 0.45), 1.55, 0.52, M["flesh"], 16, 6)))
    for k in range(8):
        a = math.tau * k / 8
        P.add("body", _floor(mk.blob("lobe%d" % k, 1.0, _pol(a, 1.6, 0.48), M["flesh_l"], (0.47, 0.47, 0.56), 2)))
        P.add("body", _spin([_floor(_dome("plate%d" % k, (2.04, 0, 0.3), (0.2, 0.52, 0.4), chd if k % 2 else ch, 1))], a + math.pi / 8))
        P.add("body", _spin([_floor(_dome("moss%d" % k, (2.2, 0.3, 0.05), (0.2, 0.26, 0.12), M["moss"], 1, False))], a + 0.2))
    for k in range(14):                                                                      # dentes da garganta
        a = math.tau * k / 14
        P.add("body", _flat(mk.cone("tooth%d" % k, _pol(a, 1.16, 0.84), _pol(a, 0.8, 0.66 - 0.05 * (k % 2)), 0.07, M["bone"], 4)))
    P.add("acid", mk.blob("acid", 1.0, (0, 0, 0.56), M["acid"], (1.1, 1.1, 0.12), 2))
    for k, (x, y, rr) in enumerate(((0.3, -0.2, 0.17), (-0.4, 0.3, 0.13), (0.1, 0.55, 0.1), (-0.2, -0.5, 0.09), (0.55, 0.3, 0.08))):
        P.add("acid", mk.blob("bubble%d" % k, rr, (x, y, 0.66), M["acid_l"], (1, 1, 0.6), 1))
    for k, a in enumerate(VALVE_T):
        P.add("core", _sac("gland%d" % k, _pol(a, 1.62, 1.0), 0.2, M, (math.cos(a) * 0.5, math.sin(a) * 0.5, 1)))
    # ---------------- 4 abas de quitina ----------------
    for i, a in enumerate(VALVE_F):
        t = V((-math.sin(a), math.cos(a), 0))
        h, tip = _pol(a, 1.2, 0.85), _pol(a, 1.52, 1.82)
        o = (tip - h).normalized().cross(t).normalized() * 0.05
        parts = [_flat(ck.blade("flap", h - V((0, 0, 0.1)), tip, 1.2, 0.1, ch, t, 0.42)),
                 _flat(ck.blade("flap_rib", h + o, h.lerp(tip, 0.9) + o, 0.34, 0.1, chl, t, 0.4)),
                 _dome("flap_hinge", h, (0.22, 0.22, 0.18), chd, 1)]
        for j in (-1, 0, 1):
            c = h.lerp(tip, 0.82 - 0.1 * abs(j)) + t * 0.3 * j
            parts.append(_flat(mk.cone("flap_tooth%d" % j, c, c + (tip - h).normalized() * 0.3 + t * 0.06 * j, 0.06, M["bone"], 4)))
        P.add("flap_%s" % "abcd"[i], parts)
    # ---------------- 6 tentáculos ----------------
    rz = [(2.0, 0.3), (2.16, 0.7), (2.05, 1.2), (1.84, 1.72), (1.98, 2.1), (2.3, 2.14)]
    for i, a in enumerate(VALVE_T):
        pts = [_pol(a, r, z) for r, z in rz]
        P.add("t%da" % i, _vine("tent_lo", pts[:3], 0.27, 0.2, M["flesh_d"], 6, 3))
        P.add("root", _floor(_dome("tent_foot%d" % i, _pol(a, 2.0, 0.0), (0.46, 0.46, 0.44), chd, 1)))
        up = [_vine("tent_up", pts[2:], 0.2, 0.045, M["flesh"], 6, 3), mk.blob("tent_joint", 1.0, pts[2], M["flesh_l"], (0.23, 0.23, 0.2), 1),
              _flat(mk.cone("tent_hook", pts[5], pts[5] + _pol(a, 0.26, -0.16), 0.055, M["bone"], 4))]
        for j, q in enumerate((0.25, 0.5, 0.72)):                                            # ventosas de osso viradas para dentro
            c = pts[2].lerp(pts[3], q * 2) if q < 0.5 else pts[3].lerp(pts[4], (q - 0.5) * 2)
            up.append(mk.blob("sucker%d" % j, 0.06, c - _pol(a, 0.15 - 0.03 * j), M["bone"], (1, 1, 1), 1))
        P.add("t%db" % i, up)
    P.finish(arm, cid)
    _valve_clips(arm)
    _plant(arm, cid)
    return arm


def _valve_clips(arm):
    s = math.sin
    names = ["flap_%s" % n for n in "abcd"]
    flaps = lambda seq: {n: _tl(VALVE_F[i], [(f, -105.0 * c) for f, c in seq]) for i, n in enumerate(names)}     # c: 0 = aberta, 1 = fechada sobre o poço
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    pair = lambda ks: {k: v for k, v in VALVE_PAIRS.items() if int(k[0][1]) in ks}
    ALL, FRONT, SIDE = (0, 1, 2, 3, 4, 5), (0, 5), (1, 4)
    sq = lambda v: (1 + (1 - v) * 0.35, v, 1 + (1 - v) * 0.35)             # espreme (v = altura)

    def loop(n, step, amp, speed):
        keys = {"body": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.025 * s(ph), 1 + 0.04 * s(ph + 1.5), 1 + 0.025 * s(ph)))),
                "acid": _lp(n, step, lambda ph: (Z0, (0, 0.03 * s(ph + 0.8), 0), ONE)),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.05 * s(ph * 2),) * 3))}
        for i, nm in enumerate(names):
            keys[nm] = _lp(n, step, lambda ph, i=i: (_tilt(VALVE_F[i], -105 * (0.07 + 0.06 * s(ph * speed + i * 1.6))), Z0, ONE))
        for i, a in enumerate(VALVE_T):
            keys["t%da" % i] = _lp(n, step, lambda ph, i=i, a=a: (_add3(_tilt(a, amp * s(ph + i * 1.1)), _tilt(a + math.pi / 2, amp * 0.8 * s(ph * speed + i * 1.7))), Z0, ONE))
            keys["t%db" % i] = _lp(n, step, lambda ph, i=i, a=a: (_add3(_tilt(a, amp * 1.4 * s(ph + i * 1.1 - 0.9)), _tilt(a + math.pi / 2, amp * s(ph * speed + i * 1.7 - 0.9))), Z0, ONE))
        return keys
    _sclip(arm, "idle", 64, loop(64, 4, 6, 2), loop=True)
    _sclip(arm, "run", 24, loop(24, 2, 10, 2), loop=True)
    G = {}
    # chicotada (5): o par da frente arma para trás e desce na frente
    G["strike"] = ({**_two(pair(FRONT), [(3, -24, -30, -8), (5, 46, 40, 14), (8, 42, 36, 12), (13, 4, 4)]),
                    **_two(pair(SIDE), [(3, -6, -8), (5, 8, 10, 6), (11, 0, 0)]),
                    "body": [K(3, Z0, Z0, sq(1.06)), K(5, Z0, Z0, sq(0.94)), K(10, Z0, Z0, ONE)], **flaps([(3, 0.2), (5, 0.0), (10, 0.07)]), "core": core([(3, 1.12), (5, 0.94), (10, 1.0)])}, 5, 16)
    # puxão (5): a frente e os lados esticam longe para a frente e agarram
    G["lunge"] = ({**_two(pair(FRONT), [(3, -28, -34, -10), (5, 42, 30, 16), (8, 40, 28, 14), (11, 20, -10, 6), (16, 4, 0)]),
                   **_two(pair(SIDE), [(3, -8, -12, -14), (5, 16, 18, 44), (8, 14, 16, 40), (11, 4, -8, 12), (16, 0, 0)]),
                   "root": [K(3, Z0, (0, 0, -0.05)), K(5, Z0, (0, 0, 0.12)), K(9, Z0, (0, 0, 0.1)), K(16, Z0)],
                   "body": [K(3, Z0, Z0, sq(1.05)), K(5, Z0, Z0, sq(0.93)), K(12, Z0, Z0, ONE)], **flaps([(3, 0.25), (5, 0.0), (11, 0.5), (16, 0.1)]), "core": core([(3, 1.12), (5, 0.94), (12, 1.0)])}, 5, 20)
    # Maré Ácida (10): as abas fecham devagar, o anel espreme e o poço transborda quando abrem de uma vez
    G["ground"] = ({**_two(pair(ALL), [(5, -10, -14), (8, -16, -22), (10, 30, 22), (14, 20, 14), (20, 2, 0)]),
                    "body": [K(5, Z0, Z0, sq(1.05)), K(8, Z0, Z0, sq(1.1)), K(10, Z0, Z0, sq(0.86)), K(14, Z0, Z0, sq(0.95)), K(20, Z0, Z0, ONE)],
                    "acid": [K(5, Z0, (0, -0.08, 0), 0.96), K(8, Z0, (0, -0.14, 0), 0.92), K(10, Z0, (0, 0.34, 0), (1.3, 1.0, 1.3)), K(14, Z0, (0, 0.24, 0), (1.22, 1.0, 1.22)), K(20, Z0, (0, 0.04, 0), ONE)],
                    **flaps([(5, 0.6), (8, 1.0), (10, -0.12), (13, 0.02), (20, 0.08)]), "core": core([(5, 1.1), (8, 1.2), (10, 0.9), (16, 1.0)])}, 10, 24)
    # ronco (7): os tentáculos erguem e tremem, as abas batem
    G["shout"] = ({**_two(pair(ALL), [(4, 8, 6), (7, -12, -18, 0, 8), (9, -12, -18, 0, -8), (11, -12, -18, 0, 8), (13, -12, -18, 0, -8), (18, 0, 0)]),
                   "body": [K(4, Z0, Z0, sq(0.95)), K(7, Z0, Z0, sq(1.1)), K(13, Z0, Z0, sq(1.08)), K(18, Z0, Z0, ONE)],
                   "acid": [K(7, Z0, (0, 0.1, 0)), K(9, Z0, (0, 0.04, 0)), K(11, Z0, (0, 0.1, 0)), K(13, Z0, (0, 0.04, 0)), K(18, Z0)],
                   **flaps([(4, 0.3), (7, -0.1), (9, 0.3), (11, -0.1), (13, 0.3), (18, 0.08)]), "core": core([(4, 0.95), (7, 1.25), (10, 1.15), (13, 1.25), (18, 1.05)])}, 7, 22)
    # varredura (8): todos os tentáculos deitam e varrem em roda
    G["spin"] = ({**_two(pair(ALL), [(4, 12, 10, 0, -34), (8, 34, 30, 0, 48), (12, 36, 30, 0, 56), (16, 16, 10, 0, 20), (20, 0, 0)]),
                  "body": [K(4, (0, -6, 0)), K(8, (0, 8, 0)), K(12, (0, 9, 0)), K(20, Z0)], **flaps([(4, 0.3), (8, 0.0), (14, 0.08)]), "core": core([(4, 1.12), (8, 0.94), (14, 1.0)])}, 8, 22)
    # guarda (6): fecha as abas sobre o poço e encolhe os tentáculos
    G["brace"] = ({**_two(pair(ALL), [(6, -12, -40), (12, -12, -40)]), "body": [K(6, Z0, Z0, sq(0.92)), K(12, Z0, Z0, sq(0.92))],
                   "acid": [K(6, Z0, (0, -0.12, 0), 0.9), K(12, Z0, (0, -0.12, 0), 0.9)], **flaps([(6, 1.0), (12, 1.0)]), "core": core([(6, 0.85), (12, 0.85)])}, 6, 18)
    # Digerir (cast_channel, 14): abas fechadas, o anel bombeia em ondas (repete na fase ativa)
    pump = [(6, 0.95), (10, 1.07), (14, 0.9), (18, 1.07), (22, 0.92), (26, 1.04)]
    digest = ({**_two(pair(ALL), [(6, -8, -16), (10, -4, -24), (14, -10, -12), (18, -4, -24), (22, -10, -12), (30, 0, 0)]),
               "body": [K(f, Z0, Z0, sq(v)) for f, v in pump] + [K(32, Z0, Z0, ONE)],
               "acid": [K(6, Z0, (0, -0.1, 0)), K(14, Z0, (0, 0.06, 0)), K(22, Z0, (0, 0.1, 0)), K(32, Z0)],
               **flaps([(6, 0.96), (10, 0.9), (14, 1.0), (18, 0.9), (22, 1.0), (26, 0.9), (32, 0.08)]), "core": core([(6, 1.1), (10, 0.9), (14, 1.25), (18, 0.9), (22, 1.25), (30, 1.0)])}, 14, 34)
    _families(arm, G, {"cast_channel": digest})
    _still_extras(arm, sq(0.93), flaps([(3, 0.4), (9, 0.4)]))
    _sclip(arm, "hit", 10, {**_two(pair(ALL), [(2, -10, -16), (5, 4, 6), (8, 0, 0)]), "body": [K(2, Z0, Z0, sq(0.9)), K(5, Z0, Z0, sq(1.03)), K(8, Z0, Z0, ONE)],
                            "acid": [K(2, Z0, (0, 0.1, 0)), K(6, Z0)], **flaps([(2, 0.4), (6, 0.05)]), "core": core([(2, 0.8), (6, 1.0)])})
    # die: as abas caem abertas para fora, os tentáculos desabam um a um, o anel murcha e o poço seca
    die = {"body": [K(4, Z0, Z0, sq(1.1)), K(10, Z0, Z0, sq(0.85)), K(16, Z0, Z0, sq(0.68)), K(20, Z0, Z0, sq(0.62)), K(23, Z0, Z0, sq(0.64)), K(26, Z0, Z0, sq(0.62))],
           "acid": [K(4, Z0, (0, 0.14, 0), 1.1), K(10, Z0, (0, -0.1, 0), 0.9), K(18, Z0, (0, -0.3, 0), 0.75)],
           **flaps([(4, 0.5), (9, -0.3), (14, -0.72), (17, -0.62), (20, -0.72)]), "core": core([(4, 1.4), (9, 0.9), (13, 1.1), (18, 0.3)])}
    for i in range(6):
        f0 = 4 + 2 * i
        die.update(_two(pair((i,)), [(4, -10, -16), (f0, -6, -10), (f0 + 6, 56, 20), (f0 + 9, 66, 16), (f0 + 11, 63, 16), (f0 + 13, 66, 16)]))
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# A Mãe-Ninho: colina de carne e quitina, favos nos flancos, coração exposto dentro de costelas, 4 braços-raiz
# ---------------------------------------------------------------------------
NEST_R = (1.75, 1.85, 1.55)
NEST_RIBS = tuple(math.radians(30 + 60 * k) for k in range(6))
NEST_ARMS = {"fr": FR + 0.8, "fl": FR - 0.8, "br": -FR - 0.8, "bl": -FR + 0.8}
NEST_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),                 # a colina (escala = respira)
    "core": ((0, 0, 1.95), (0, 0, 2.15), "body"),                # o coração (escala = batida)
}
for _i, _a in enumerate(NEST_RIBS):
    NEST_BONES["rib_%s" % "abcdef"[_i]] = (tuple(_pol(_a, 0.82, 1.42)), tuple(_pol(_a, 0.82, 1.62)), "body")
for _n, _a in NEST_ARMS.items():
    NEST_BONES["arm_" + _n] = (tuple(_pol(_a, 2.15, 0.42)), tuple(_pol(_a, 2.15, 0.62)), "root")      # pivô dentro do calombo parado
    NEST_BONES["fore_" + _n] = (tuple(_pol(_a, 2.5, 1.55)), tuple(_pol(_a, 2.5, 1.75)), "arm_" + _n)
NEST_PAIRS = {("arm_" + n, "fore_" + n): a for n, a in NEST_ARMS.items()}


def _comb(name, M, rnd, rows=3, cols=4, r=0.15):
    """Favo: células de 6 lados numa placa (modelado no plano XY, +Z para fora); algumas cheias de âmbar."""
    out = []
    for i in range(rows):
        for j in range(cols):
            if rnd.random() < 0.12:
                continue
            x, y = (j - (cols - 1) / 2 + 0.5 * (i % 2)) * r * 1.8, (i - (rows - 1) / 2) * r * 1.56
            out.append(_flat(ck.tube("%s_w%d_%d" % (name, i, j), (x, y, -0.08), (x, y, 0.12), r * 1.05, r * 0.98, M["fungus_l"], 6)))
            lit = rnd.random() < 0.3
            out.append(mk.blob("%s_c%d_%d" % (name, i, j), 1.0, (x, y, 0.12), M["amber" if lit else "ink"], (r * 0.7, r * 0.7, r * 0.4 if lit else 0.03), 1))
    return out


def nest_mother(cid="mob_nest_mother"):
    arm = mk.lp.make_armature("rig_" + cid, NEST_BONES)
    M = _mats(cid)
    rnd = random.Random(55)
    P = _Parts()
    ch, chl, chd = M["chitin"], M["chitin_l"], M["chitin_d"]
    R = V(NEST_R)

    def surf(az, el, k=1.0):
        d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        return V((d.x * R.x, d.y * R.y, d.z * R.z)) * k, V((d.x / R.x, d.y / R.y, d.z / R.z)).normalized()
    # ---------------- colina ----------------
    P.add("body", _floor(mk.blob("hill", 1.0, (0, 0, 0), M["flesh"], tuple(R), 3)))
    P.add("body", _floor(_dome("skirt", (0, 0, 0), (2.0, 2.1, 0.5), M["flesh_d"], 2, False)))
    for k in range(9):                                                                       # telhas de quitina na saia
        pos, nrm = surf(math.tau * k / 9 + 0.2, 0.2)
        P.add("body", [_floor(o) for o in _aim([_flat(mk.blob("plate_lo%d" % k, 1.0, (0, 0, 0.03), chd if k % 2 else ch, (0.52, 0.46, 0.16), 1))], pos, nrm)])
    combs = (0.12, math.pi - 0.12, math.pi / 2)
    for k, az in enumerate(combs):                                                           # favos nos flancos e atrás
        pos, nrm = surf(az, 0.62)
        P.add("body", _aim(_comb("comb%d" % k, M, rnd), pos, nrm))
    for k, az in enumerate((FR, FR + 0.95, FR - 0.95, math.pi / 2 + 0.85, math.pi / 2 - 0.85)):      # placas claras no alto, entre os favos
        pos, nrm = surf(az, 0.68)
        P.add("body", _aim([_flat(mk.blob("plate_hi%d" % k, 1.0, (0, 0, 0.03), chl, (0.5, 0.44, 0.15), 1))], pos, nrm))
    for k, az in enumerate((FR + 0.48, FR - 0.48, math.pi / 2 + 0.42, math.pi / 2 - 0.42)):          # veias âmbar que descem do coração
        pts = [surf(az + 0.12 * math.sin(el * 7 + k), el, 1.015)[0] for el in (1.12, 0.95, 0.78, 0.6, 0.42, 0.26)]
        cr = _cr(pts, 2)
        P.add("body", _sweep("vein%d" % k, cr, (0.075, 0.035), M["amber"], 4))
    for k in range(6):
        P.add("body", _floor(_dome("moss%d" % k, _pol(math.tau * k / 6 + 0.5, 2.0, 0.06), (0.34, 0.3, 0.16), M["moss" if k % 2 else "moss_d"], 1, False)))
    P.add("body", _hoop("collar", (0, 0, 1.45), 0.74, 0.2, M["flesh_d"], 12, 5))
    # ---------------- coração exposto ----------------
    hc = V((0, 0, 1.98))
    P.add("core", mk.blob("heart", 1.0, hc, M["amber"], (0.5, 0.46, 0.6), 3),
          _hoop("heart_band0", hc + V((0, 0, -0.2)), 0.47, 0.07, M["flesh_d"], 10, 4), _hoop("heart_band1", hc + V((0, 0, 0.22)), 0.42, 0.06, M["flesh_d"], 10, 4),
          ck.tube("aorta0", hc + V((0.12, 0, 0.45)), hc + V((0.3, 0.1, 0.86)), 0.13, 0.1, M["flesh"], 5), ck.tube("aorta1", hc + V((-0.14, 0.05, 0.45)), hc + V((-0.28, -0.06, 0.78)), 0.11, 0.08, M["flesh_l"], 5))
    # ---------------- costelas que abrem ----------------
    for i, a in enumerate(NEST_RIBS):
        pts = [_pol(a, r, z) for r, z in ((0.82, 1.4), (1.1, 1.95), (0.9, 2.55), (0.46, 2.86))]
        P.add("rib_%s" % "abcdef"[i], _sweep("rib", _cr(pts, 3), (0.13, 0.035), M["bone"], 5), _dome("rib_root", pts[0], (0.19, 0.19, 0.16), chd, 1))
    # ---------------- 4 braços-raiz ----------------
    for n, a in NEST_ARMS.items():
        t = V((-math.sin(a), math.cos(a), 0))
        base, mid, elbow, wrist, hand = _pol(a, 2.15, 0.42), _pol(a, 2.2, 0.8), _pol(a, 2.5, 1.55), _pol(a, 2.92, 0.98), _pol(a, 3.1, 0.42)
        P.add("root", _floor(_dome("arm_mound_" + n, _pol(a, 2.15, 0.0), (0.62, 0.62, 0.58), M["flesh_d"], 1, False)))
        P.add("arm_" + n, _limb3("upper", [base, mid, elbow], [0.36, 0.3, 0.24], M["root"], 6),
              _dome("arm_plate", mid - _pol(a, -0.2), (0.24, 0.3, 0.4), ch, 1))
        fore = [_limb3("fore", [elbow, wrist, hand], [0.24, 0.21, 0.18], M["root_l"], 6), _dome("elbow", elbow, (0.31, 0.31, 0.28), chl, 1),
                _dome("elbow_moss", elbow + V((0, 0, 0.2)), (0.22, 0.22, 0.1), M["moss"], 1, False), _dome("palm", hand, (0.24, 0.24, 0.2), M["root"], 1)]
        for j in (-1, 0, 1):                                                                 # dedos rombudos
            tip = hand + _pol(a, 0.46 - 0.06 * abs(j), -0.26) + t * 0.26 * j
            fore += [ck.tube("finger%d" % j, hand + t * 0.1 * j, tip, 0.12, 0.1, M["root_l"], 5), _dome("nail%d" % j, tip, (0.12, 0.12, 0.11), M["bone"], 1)]
        P.add("fore_" + n, fore)
    P.finish(arm, cid)
    _nest_clips(arm)
    _plant(arm, cid)
    return arm


def _nest_clips(arm):
    s = math.sin
    rn = ["rib_%s" % n for n in "abcdef"]
    ribs = lambda seq: {n: _tl(NEST_RIBS[i], [(f, d) for f, d in seq]) for i, n in enumerate(rn)}                # graus para fora (abre)
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    pair = lambda ks: {k: v for k, v in NEST_PAIRS.items() if k[0][4:] in ks}
    ALL, FRONT, BACK = ("fr", "fl", "br", "bl"), ("fr", "fl"), ("br", "bl")
    hill = lambda v: (1 + (1 - v) * 0.35, v, 1 + (1 - v) * 0.35)

    def loop(n, step, amp, beat):
        keys = {"body": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.012 * s(ph), 1 + 0.025 * s(ph + 1.2), 1 + 0.012 * s(ph)))),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.1 * max(s(ph * beat), 0.6 * s(ph * beat - 1.3)),) * 3))}
        for i, nm in enumerate(rn):
            keys[nm] = _lp(n, step, lambda ph, i=i: (_tilt(NEST_RIBS[i], 5 + 5 * s(ph * beat - 0.5 + 0.3 * i)), Z0, ONE))
        for i, (nm, a) in enumerate(NEST_ARMS.items()):
            keys["arm_" + nm] = _lp(n, step, lambda ph, i=i, a=a: (_add3(_tilt(a, -amp * 0.5 * (1 + s(ph + i * 1.57))), _tilt(a + math.pi / 2, amp * 0.6 * s(ph + i * 1.57 + 1))), Z0, ONE))
            keys["fore_" + nm] = _lp(n, step, lambda ph, i=i, a=a: (_tilt(a, -amp * (1 + s(ph + i * 1.57 - 0.8))), Z0, ONE))
        return keys
    _sclip(arm, "idle", 64, loop(64, 4, 3, 2), loop=True)
    _sclip(arm, "run", 24, loop(24, 2, 8, 2), loop=True)
    G = {}
    # golpe de garra (5): os dois braços da frente erguem e descem juntos na frente
    G["strike"] = ({**_two(pair(FRONT), [(3, -12, -58, -6), (5, 0, -40, 20), (8, 0, -38, 18), (13, 0, -6, 2)]),
                    "body": [K(3, Z0, Z0, hill(1.03)), K(5, Z0, Z0, hill(0.97)), K(11, Z0)], **ribs([(3, 14), (5, 2), (10, 6)]), "core": core([(3, 1.2), (5, 0.9), (10, 1.0)])}, 5, 16)
    # alcance (5): a colina tomba para a frente e os braços da frente esticam longe
    G["lunge"] = ({**_two(pair(FRONT), [(3, -8, -62, -4), (5, 0, -66, 21), (8, 0, -64, 20), (14, 0, -8, 4)]),
                   **_two(pair(BACK), [(3, 2, -6), (5, -4, -16, 4), (9, -4, -16, 4), (15, 0, 0)]),
                   "body": [K(3, Z0, Z0, hill(1.04)), K(5, Z0, Z0, hill(0.95)), K(9, Z0, Z0, hill(0.97)), K(15, Z0)], **ribs([(3, 16), (5, 0), (12, 6)]),
                   "core": core([(3, 1.2), (5, 0.9), (12, 1.0)])}, 5, 20)
    # Pulso do Coração (10): as costelas abrem, o coração incha, e na batida os quatro braços descem no chão
    G["ground"] = ({**_two(pair(ALL), [(5, -10, -40), (8, -14, -56), (10, 4, -22, 0, 0), (13, 3, -24), (19, 0, -4)]),
                    "body": [K(5, Z0, Z0, hill(1.03)), K(8, Z0, Z0, hill(1.06)), K(10, Z0, Z0, hill(0.93)), K(14, Z0, Z0, hill(0.98)), K(20, Z0, Z0, ONE)],
                    **ribs([(5, 24), (8, 44), (10, 30), (14, 36), (20, 8)]), "core": core([(5, 1.25), (8, 1.6), (10, 0.75), (12, 1.3), (14, 0.9), (20, 1.0)])}, 10, 24)
    # ronco (7): os braços erguem, as costelas batem, o coração dispara
    G["shout"] = ({**_two(pair(ALL), [(4, 2, -10), (7, -12, -60, 0, 6), (9, -12, -54, 0, -6), (11, -12, -60, 0, 6), (13, -12, -54, 0, -6), (18, 0, -8)]),
                   "body": [K(4, Z0, Z0, hill(0.97)), K(7, Z0, Z0, hill(1.05)), K(13, Z0, Z0, hill(1.04)), K(18, Z0, Z0, ONE)],
                   **ribs([(4, 0), (7, 38), (9, 22), (11, 38), (13, 22), (18, 8)]), "core": core([(4, 0.9), (7, 1.5), (9, 1.2), (11, 1.5), (13, 1.2), (18, 1.05)])}, 7, 22)
    # varredura (8): os quatro braços erguem um pouco e varrem em roda rente ao chão
    G["spin"] = ({**_two(pair(ALL), [(4, -6, -34, 0, -22), (8, 0, -26, 0, 30), (12, 0, -26, 0, 36), (16, -2, -16, 0, 14), (20, 0, 0)]),
                  "body": [K(4, (0, -5, 0)), K(8, (0, 7, 0)), K(12, (0, 8, 0)), K(20, Z0)], **ribs([(4, 16), (8, 4), (14, 6)]), "core": core([(4, 1.2), (8, 0.9), (14, 1.0)])}, 8, 22)
    # guarda (6): fecha as costelas sobre o coração e cruza os braços da frente diante da colina
    G["brace"] = ({**_two(pair(FRONT), [(6, -16, -30, -6), (12, -16, -30, -6)]), **_two(pair(BACK), [(6, -10, -14), (12, -10, -14)]),
                   "body": [K(6, Z0, Z0, hill(0.96)), K(12, Z0, Z0, hill(0.96))], **ribs([(6, -14), (12, -14)]), "core": core([(6, 0.78), (12, 0.78)])}, 6, 18)
    # chamado (summon, 11): as costelas escancaram e os braços de trás batem duas vezes
    call = ({**_two(pair(BACK), [(4, -8, -40), (8, -12, -56), (11, 2, -24), (14, -8, -44), (17, 2, -24), (24, 0, 0)]),
             **_two(pair(FRONT), [(8, -6, -20), (11, -8, -30), (20, -4, -14), (26, 0, 0)]),
             "body": [K(8, Z0, Z0, hill(1.05)), K(11, Z0, Z0, hill(0.95)), K(14, Z0, Z0, hill(1.03)), K(17, Z0, Z0, hill(0.96)), K(24, Z0, Z0, ONE)],
             **ribs([(4, 10), (8, 46), (11, 34), (14, 46), (17, 34), (24, 8)]), "core": core([(4, 1.2), (8, 1.5), (11, 0.8), (14, 1.4), (17, 0.8), (24, 1.0)])}, 11, 28)
    _families(arm, G, {"summon": call})
    _still_extras(arm, hill(0.96), ribs([(3, 12), (9, 12)]))
    _sclip(arm, "hit", 10, {**_two(pair(ALL), [(2, -6, -22), (5, 0, -4), (8, 0, 0)]), "body": [K(2, Z0, Z0, hill(0.95)), K(5, Z0, Z0, hill(1.02)), K(8, Z0)],
                            **ribs([(2, -10), (5, 10), (8, 5)]), "core": core([(2, 0.7), (5, 1.15), (8, 1.0)])})
    # die: o coração dispara e apaga, as costelas caem abertas, os braços desabam para fora um a um, a colina arria
    die = {"body": [K(4, Z0, Z0, hill(1.05)), K(10, Z0, Z0, hill(0.92)), K(16, Z0, Z0, hill(0.8)), K(20, Z0, Z0, hill(0.76)), K(23, Z0, Z0, hill(0.77)), K(26, Z0, Z0, hill(0.76))],
           **ribs([(4, 40), (8, 10), (12, 48), (17, 66), (20, 60), (23, 66)]),
           "core": core([(3, 1.5), (5, 1.0), (7, 1.5), (9, 1.0), (11, 1.4)]) + [K(15, Z0, (0, -0.15, 0), 0.7), K(20, Z0, (0, -0.36, 0), 0.4)]}
    for i, nm in enumerate(ALL):
        f0 = 5 + 3 * i
        die.update(_two(pair((nm,)), [(4, -10, -44), (f0, -8, -30), (f0 + 6, 40, -84), (f0 + 9, 54, -102), (f0 + 11, 51, -99), (f0 + 13, 54, -102)]))
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# O Coro Faminto: cérebro-coral gigante meio enterrado, três lobos fora de ritmo, fenda acesa, anéis de zumbido
# ---------------------------------------------------------------------------
CHOIR_AZ = (FR, FR + math.tau / 3, FR + 2 * math.tau / 3)       # lobo a = frente, b = trás-direita, c = trás-esquerda
CHOIR_SIZE = (1.36, 1.36, 1.3)
CHOIR_LEAN = math.radians(24)


def _choir_top(a, k=1.0):
    n = V((math.cos(a) * math.sin(CHOIR_LEAN), math.sin(a) * math.sin(CHOIR_LEAN), math.cos(CHOIR_LEAN)))
    return _pol(a, 1.18, 0.5) + V((n.x * CHOIR_SIZE[0], n.y * CHOIR_SIZE[1], n.z * CHOIR_SIZE[2])) * k, n


CHOIR_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),
    "core": ((0, 0, 0.5), (0, 0, 0.7), "body"),                  # a fenda acesa entre os lobos
}
for _i, _a in enumerate(CHOIR_AZ):
    CHOIR_BONES["lobe_%s" % "abc"[_i]] = (tuple(_pol(_a, 1.18, 0.0)), tuple(_pol(_a, 1.18, 0.2)), "body")
    _t = _choir_top(_a, 1.25)[0]
    CHOIR_BONES["ring_%s" % "abc"[_i]] = (tuple(_t), tuple(_t + V((0, 0, 0.2))), "body")


def hungry_choir(cid="mob_hungry_choir"):
    arm = mk.lp.make_armature("rig_" + cid, CHOIR_BONES)
    M = _mats(cid)
    rnd = random.Random(550)
    P = _Parts()
    # ---------------- base na cratera ----------------
    P.add("body", _floor(_dome("base", (0, 0, 0), (2.55, 2.55, 0.62), M["flesh_d"], 2, False)))
    for k in range(11):                                                                      # colar de telhas de quitina
        a = math.tau * k / 11
        P.add("body", _spin([_floor(_flat(ck.blade("collar%d" % k, (2.2, 0, 0.0), (2.62, 0, 0.78), 1.1, 0.16, M["chitin_d" if k % 2 else "chitin"], (0, 1, 0), 0.4)))], a))
    for k in range(8):                                                                       # raízes que afundam em volta
        a = math.tau * (k + 0.5) / 8
        P.add("body", _floor(_vine("root%d" % k, [_pol(a, 2.2, 0.4), _pol(a + 0.1, 2.8, 0.3), _pol(a + 0.05 * (k % 3 - 1), 3.3 + 0.2 * (k % 2), 0.1)], 0.2, 0.06, M["root"], 5, 3)))
        P.add("body", _floor(_dome("moss%d" % k, _pol(a + 0.35, 2.75, 0.05), (0.3, 0.26, 0.14), M["moss" if k % 2 else "moss_d"], 1, False)))
    # ---------------- três lobos ----------------
    for i, a in enumerate(CHOIR_AZ):
        P.add("lobe_%s" % "abc"[i], _brain("lobe", _pol(a, 1.18, 0.5), CHOIR_SIZE, M, rnd, 9, 0.12))
        top, n = _choir_top(a, 1.25)
        P.add("ring_%s" % "abc"[i], _hum("hum", top, (0.78, 0.5), 0.36, M, n))
    # ---------------- fenda acesa ----------------
    P.add("core", mk.blob("cleft_heart", 1.0, (0, 0, 0.9), M["amber"], (0.46, 0.46, 0.7), 2))
    for k in range(3):
        a = FR + math.tau / 6 + k * math.tau / 3
        P.add("core", _spin([mk.blob("cleft%d" % k, 1.0, (1.0, 0, 0.72), M["amber"], (1.0, 0.2, 0.62), 2)], a))
    P.finish(arm, cid)
    _choir_clips(arm)
    _plant(arm, cid)
    return arm


def _choir_clips(arm):
    s = math.sin
    LB, RG = ("lobe_a", "lobe_b", "lobe_c"), ("ring_a", "ring_b", "ring_c")
    lv = lambda v: (v, 1 + (v - 1) * 1.4, v)                                               # o lobo incha mais para cima
    lobes = lambda seq, which=LB: {n: [K(f, Z0, Z0, lv(v)) for f, v in seq] for n in which}
    rings = lambda seq, which=RG: {n: [K(f, Z0, (0, up, 0), v) for f, v, up in seq] for n in which}
    core = lambda seq: [K(f, sc=(v, 1 + (v - 1) * 0.5, v)) for f, v in seq]

    def loop(n, step, amp):
        keys = {"core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.06 * s(ph * 2), 1 + 0.03 * s(ph * 2), 1 + 0.06 * s(ph * 2))))}
        for i in range(3):
            keys[LB[i]] = _lp(n, step, lambda ph, i=i: (Z0, Z0, lv(1 + amp * s(ph * (1, 2, 3)[i] + i * 1.9))))               # três ritmos diferentes
            keys[RG[i]] = _lp(n, step, lambda ph, i=i: (Z0, (0, 0.1 * s(ph * (1, 2, 3)[i] + i * 1.9 - 1.2), 0), (1 + 0.22 * s(ph * (1, 2, 3)[i] + i * 1.9 - 1.2),) * 3))
        return keys
    _sclip(arm, "idle", 72, loop(72, 3, 0.045), loop=True)
    _sclip(arm, "run", 24, loop(24, 2, 0.06), loop=True)
    G = {}
    # estalo (5): o lobo da frente encolhe e estoura, o anel dele dispara
    G["strike"] = ({**lobes([(3, 0.9), (5, 1.16), (8, 1.08), (13, 1.0)], ("lobe_a",)), **lobes([(3, 1.03), (5, 0.97), (11, 1.0)], ("lobe_b", "lobe_c")),
                    **rings([(3, 0.6, -0.1), (5, 1.6, 0.2), (9, 1.9, 0.3), (10, 0.6, 0.0), (14, 1.0, 0.0)], ("ring_a",)), "core": core([(3, 1.2), (5, 0.9), (10, 1.0)])}, 5, 16)
    # bote (5): a massa inteira tomba para a frente e volta
    G["lunge"] = ({"body": [K(3, Z0, Z0, (1.0, 1.03, 0.98)), K(5, Z0, Z0, (1.0, 0.97, 1.03)), K(9, Z0, Z0, (1.0, 0.98, 1.02)), K(16, Z0)],
                   "lobe_a": [K(3, Z0, Z0, (0.95, 1.0, 0.88)), K(5, Z0, Z0, (1.06, 1.1, 1.3)), K(9, Z0, Z0, (1.04, 1.06, 1.2)), K(15, Z0)], **rings([(3, 0.7, 0.0), (5, 1.5, 0.2), (10, 1.0, 0.0)]), "core": core([(3, 1.2), (5, 0.9), (12, 1.0)])}, 5, 20)
    # pulso (10): os três encolhem juntos e incham de uma vez, os anéis disparam
    G["ground"] = ({**lobes([(5, 0.93), (8, 0.88), (10, 1.15), (13, 1.06), (20, 1.0)]), **rings([(5, 0.7, -0.1), (8, 0.5, -0.16), (10, 1.7, 0.2), (14, 2.1, 0.36), (15, 0.5, 0.0), (20, 1.0, 0.0)]),
                    "body": [K(8, Z0, Z0, (0.98, 1.04, 0.98)), K(10, Z0, Z0, (1.04, 0.95, 1.04)), K(16, Z0, Z0, ONE)], "core": core([(5, 1.2), (8, 1.5), (10, 0.8), (16, 1.0)])}, 10, 24)
    # Uníssono (7): os três vibram NO MESMO ritmo (o único momento em que afinam), os anéis bombeiam
    G["shout"] = ({**lobes([(4, 0.94), (7, 1.12), (9, 1.02), (11, 1.12), (13, 1.02), (15, 1.1), (19, 1.0)]),
                   **rings([(4, 0.7, 0.0), (7, 1.5, 0.2), (9, 0.8, 0.0), (11, 1.5, 0.2), (13, 0.8, 0.0), (15, 1.5, 0.2), (19, 1.0, 0.0)]),
                   "core": core([(4, 0.9), (7, 1.5), (9, 1.2), (11, 1.5), (13, 1.2), (15, 1.5), (19, 1.05)])}, 7, 22)
    # roda (8): os lobos incham um depois do outro em volta
    G["spin"] = ({**lobes([(4, 1.12), (8, 0.96), (14, 1.0)], ("lobe_c",)), **lobes([(4, 0.96), (6, 1.12), (10, 0.96), (14, 1.0)], ("lobe_b",)),
                  **lobes([(4, 0.94), (8, 1.15), (12, 1.04), (18, 1.0)], ("lobe_a",)),
                  **rings([(4, 1.5, 0.2), (8, 0.8, 0.0), (14, 1.0, 0.0)], ("ring_c",)), **rings([(6, 1.5, 0.2), (10, 0.8, 0.0), (14, 1.0, 0.0)], ("ring_b",)),
                  **rings([(4, 0.7, 0.0), (8, 1.7, 0.24), (12, 1.9, 0.3), (13, 0.6, 0.0), (18, 1.0, 0.0)], ("ring_a",)),
                  "body": [K(4, (0, -5, 0)), K(8, (0, 6, 0)), K(12, (0, 7, 0)), K(20, Z0)], "core": core([(4, 1.2), (8, 0.9), (14, 1.0)])}, 8, 22)
    # guarda (6): os lobos encolhem, os anéis baixam e apertam
    G["brace"] = ({**lobes([(6, 0.9), (12, 0.9)]), **rings([(6, 0.55, -0.3), (12, 0.55, -0.3)]), "core": core([(6, 0.7), (12, 0.7)])}, 6, 18)
    # canal do Uníssono (cast_channel, 14): pulso afinado e contínuo (repete na fase ativa)
    chan = ({**lobes([(4, 0.95), (6, 1.1), (10, 1.0), (14, 1.12), (18, 1.0), (22, 1.1), (26, 1.0)]),
             **rings([(4, 0.7, 0.0), (6, 1.3, 0.14), (10, 1.9, 0.3), (11, 0.6, 0.0), (14, 1.3, 0.14), (18, 1.9, 0.3), (19, 0.6, 0.0), (22, 1.3, 0.14), (26, 1.8, 0.3), (27, 0.7, 0.0), (30, 1.0, 0.0)]),
             "core": core([(4, 0.9), (6, 1.4), (10, 1.1), (14, 1.5), (18, 1.1), (22, 1.4), (28, 1.0)])}, 14, 32)
    _families(arm, G, {"cast_channel": chan})
    _still_extras(arm, (1.02, 0.96, 1.02))
    _sclip(arm, "hit", 10, {**lobes([(2, 0.92), (5, 1.04), (8, 1.0)]), **rings([(2, 0.6, -0.1), (6, 1.0, 0.0)]), "body": [K(2, Z0, Z0, (1.02, 0.96, 1.02)), K(5, Z0, Z0, (0.99, 1.02, 0.99)), K(8, Z0)], "core": core([(2, 0.7), (6, 1.0)])})
    # die: os lobos murcham um a um, os anéis encolhem e somem, a fenda apaga
    die = {"body": [K(4, Z0, Z0, (1.0, 1.04, 1.0)), K(14, Z0, Z0, (1.02, 0.9, 1.02)), K(22, Z0, Z0, (1.03, 0.84, 1.03))], "core": core([(3, 1.5), (6, 1.0), (9, 1.4), (14, 0.6), (20, 0.25)])}
    for i in range(3):
        f0 = 4 + 5 * i
        die[LB[i]] = [K(f0, Z0, Z0, lv(1.1)), K(f0 + 5, Z0, Z0, (1.04, 0.72, 1.04)), K(f0 + 9, Z0, Z0, (1.07, 0.56, 1.07)), K(f0 + 11, Z0, Z0, (1.06, 0.6, 1.06)), K(f0 + 13, Z0, Z0, (1.07, 0.57, 1.07))]
        die[RG[i]] = [K(f0, Z0, (0, 0.2, 0), 1.6), K(f0 + 5, Z0, (0, -0.4, 0), 0.5), K(f0 + 8, Z0, (0, -0.7, 0), 0.001)]
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# Lobo-Sinapse (lacaio parado do Coro): um lobo de cérebro-coral num pé de raízes, com anel de zumbido
# ---------------------------------------------------------------------------
LOBE_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),                 # pé de raízes + lobo
    "core": ((0, 0, 1.45), (0, 0, 1.65), "body"),                # fenda acesa do lobo
    "ring": ((0, 0, 2.4), (0, 0, 2.6), "body"),
}


def choir_lobe(cid="mob_choir_lobe"):
    arm = mk.lp.make_armature("rig_" + cid, LOBE_BONES)
    M = _mats(cid)
    rnd = random.Random(551)
    P = _Parts()
    P.add("root", _floor(_dome("pad", (0, 0, 0), (0.74, 0.74, 0.34), M["moss_d"], 1, False)))
    for k in range(6):
        a = math.tau * (k + 0.3) / 6
        P.add("root", _floor(_vine("rootlet%d" % k, [_pol(a, 0.2, 0.3), _pol(a + 0.15, 0.7, 0.2), _pol(a, 1.05 + 0.15 * (k % 2), 0.05)], 0.13, 0.04, M["root"], 5, 2)))
    for k in range(3):                                                                       # três raízes trançadas sobem até o lobo
        a = math.tau * k / 3
        P.add("body", _vine("stalk%d" % k, [_pol(a, 0.24, 0.22), _pol(a + 1.0, 0.24, 0.5), _pol(a + 2.0, 0.26, 0.8), _pol(a + 2.8, 0.42, 1.1)], 0.18, 0.13, M["root_l" if k == 1 else "root"], 5, 3))
    P.add("body", _dome("cup", (0, 0, 1.05), (0.6, 0.6, 0.26), M["chitin_d"], 1))
    P.add("body", _brain("lobe", (0, 0, 1.45), (0.78, 0.78, 0.7), M, rnd, 8, 0.085))
    P.add("core", mk.blob("cleft", 1.0, (0, 0, 1.47), M["amber"], (0.2, 0.85, 0.78), 2))
    P.add("ring", _hum("hum", (0, 0, 2.4), (0.6, 0.38), 0.3, M))
    P.finish(arm, cid)
    s = math.sin
    lv = lambda v: (v, 1 + (v - 1) * 1.3, v)
    body = lambda seq: [K(f, Z0, Z0, lv(v)) for f, v in seq]
    ring = lambda seq: [K(f, Z0, (0, up, 0), v) for f, v, up in seq]
    core = lambda seq: [K(f, sc=(1 + (v - 1) * 2.0, v, v)) for f, v in seq]
    _sclip(arm, "idle", 48, {"body": _lp(48, 4, lambda ph: ((0, 0, 1.5 * s(ph)), Z0, lv(1 + 0.03 * s(ph * 2)))), "core": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.16 * s(ph * 2), 1 + 0.04 * s(ph * 2), 1 + 0.04 * s(ph * 2)))),
                             "ring": _lp(48, 4, lambda ph: (Z0, (0, 0.08 * s(ph * 2 - 1), 0), (1 + 0.2 * s(ph * 2 - 1),) * 3))}, loop=True)
    _sclip(arm, "run", 16, {}, loop=True)
    pulse = ({"body": body([(6, 0.93), (10, 1.1), (14, 1.03), (20, 1.0)]), "core": core([(6, 0.9), (10, 1.25), (14, 1.1), (20, 1.0)]),
              "ring": ring([(6, 0.6, -0.1), (10, 1.6, 0.16), (14, 2.0, 0.3), (15, 0.6, 0.0), (20, 1.0, 0.0)])}, 10, 22)
    # canal do Uníssono (cast_channel, 14): o lobo vibra e o anel bombeia sem parar (repete na fase ativa)
    chan = ({"body": body([(4, 0.95), (6, 1.08), (10, 1.0), (14, 1.1), (18, 1.0), (22, 1.08), (26, 1.0)]),
             "core": core([(4, 0.9), (6, 1.2), (10, 1.05), (14, 1.25), (18, 1.05), (22, 1.2), (28, 1.0)]),
             "ring": ring([(4, 0.7, 0.0), (6, 1.3, 0.1), (10, 1.9, 0.26), (11, 0.6, 0.0), (14, 1.3, 0.1), (18, 1.9, 0.26), (19, 0.6, 0.0), (22, 1.3, 0.1), (26, 1.8, 0.26), (27, 0.7, 0.0), (30, 1.0, 0.0)])}, 14, 32)
    _families(arm, {"pulse": pulse}, {"cast_channel": chan}, {"pulse": MINION["pulse"] + (("cast_channel", 14),)})
    _sclip(arm, "hit", 10, {"body": [K(2, (-5, 0, 4), Z0, lv(0.93)), K(5, (3, 0, -2)), K(8, Z0)], "core": core([(2, 0.8), (6, 1.0)]), "ring": ring([(2, 0.6, -0.1), (6, 1.0, 0.0)])})
    # die: o lobo murcha e tomba de lado no pé, o anel some
    _sclip(arm, "die", 24, {"body": [K(3, Z0, Z0, lv(1.1)), K(8, (0, 0, 8), Z0, (1.04, 0.8, 1.04)), K(13, (0, 0, 16), Z0, (1.06, 0.62, 1.06)), K(16, (0, 0, 14), Z0, (1.06, 0.65, 1.06)), K(19, (0, 0, 16), Z0, (1.06, 0.62, 1.06))],
                            "core": core([(3, 1.3), (8, 0.6), (13, 0.2)]), "ring": ring([(3, 1.5, 0.2), (8, 0.5, -0.3), (11, 0.001, -0.5)])})
    _plant(arm, cid)
    return arm


# ---------------------------------------------------------------------------
# O Coração do Coro (raide): coração-flor de 6 pétalas de quitina numa rede de raízes, 4 raízes-chicote
# ---------------------------------------------------------------------------
HEART_PETALS = tuple(math.radians(60 * k) for k in range(6))
HEART_WHIPS = {"fr": FR + math.pi / 4, "fl": FR - math.pi / 4, "br": -FR - math.pi / 4, "bl": -FR + math.pi / 4}
HEART_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),                 # cálice + rede de raízes
    "core": ((0, 0, 1.15), (0, 0, 1.35), "body"),                # o coração (escala = batida)
}
for _i, _a in enumerate(HEART_PETALS):
    HEART_BONES["petal_%s" % "abcdef"[_i]] = (tuple(_pol(_a, 0.9, 0.45)), tuple(_pol(_a, 0.9, 0.65)), "body")
for _n, _a in HEART_WHIPS.items():
    HEART_BONES["whip_" + _n] = (tuple(_pol(_a, 2.3, 0.25)), tuple(_pol(_a, 2.3, 0.45)), "root")      # pivô dentro do calombo parado
    HEART_BONES["tip_" + _n] = (tuple(_pol(_a, 2.25, 1.4)), tuple(_pol(_a, 2.25, 1.6)), "whip_" + _n)
HEART_PAIRS = {("whip_" + n, "tip_" + n): a for n, a in HEART_WHIPS.items()}


def choir_heart(cid="mob_choir_heart"):
    arm = mk.lp.make_armature("rig_" + cid, HEART_BONES)
    M = _mats(cid)
    rnd = random.Random(552)
    P = _Parts()
    ch, chl, chd = M["chitin"], M["chitin_l"], M["chitin_d"]
    # ---------------- cálice + rede de raízes ----------------
    P.add("body", _floor(_dome("calyx", (0, 0, 0), (1.42, 1.42, 0.62), M["flesh_d"], 2, False)))
    for k in range(9):
        a = math.tau * (k + 0.5) / 9
        P.add("body", _floor(_vine("net%d" % k, [_pol(a, 1.1, 0.34), _pol(a + 0.12, 1.8, 0.16), _pol(a - 0.08, 2.5, 0.13), _pol(a + 0.06, 3.1 + 0.15 * (k % 2), 0.06)], 0.17, 0.05, M["root"], 5, 3)))
    for k, (rr, th) in enumerate(((1.85, 0.09), (2.6, 0.07))):                               # as raízes que ligam a rede em roda
        P.add("body", _floor(_sweep("net_ring%d" % k, [_pol(math.tau * j / 18, rr + 0.1 * math.sin(j * 2.3 + k), 0.12) for j in range(18)], [th] * 18, M["root_l"], 4, True)))
    for k in range(6):
        P.add("body", _floor(_dome("moss%d" % k, _pol(math.tau * k / 6 + 0.5, 2.2, 0.05), (0.26, 0.22, 0.12), M["moss" if k % 2 else "moss_d"], 1, False)))
    # ---------------- coração ----------------
    hc = V((0, 0, 1.15))
    hs = (0.5, 0.48, 0.66)
    P.add("core", mk.blob("heart", 1.0, hc, M["amber"], hs, 3))
    for j in range(5):                                                                       # cristas de coral por cima do coração (é do Coro)
        az0 = math.tau * j / 5
        pts = [hc + V((math.cos(az0 + 0.25 * math.sin(el * 6 + j)) * math.cos(el) * hs[0], math.sin(az0 + 0.25 * math.sin(el * 6 + j)) * math.cos(el) * hs[1], math.sin(el) * hs[2])) * 1.02
               for el in (1.25, 0.9, 0.5, 0.1, -0.3, -0.7)]
        cr = _cr(pts, 2)
        P.add("core", _sweep("heart_ridge%d" % j, cr, [0.055] * len(cr), M["coral"], 4))
    P.add("core", ck.tube("aorta0", hc + V((0.1, 0, 0.5)), hc + V((0.22, 0.08, 0.86)), 0.11, 0.08, M["flesh"], 5), ck.tube("aorta1", hc + V((-0.12, 0.04, 0.5)), hc + V((-0.24, -0.06, 0.8)), 0.09, 0.07, M["flesh_l"], 5))
    # ---------------- 6 pétalas de quitina ----------------
    for i, a in enumerate(HEART_PETALS):
        t = V((-math.sin(a), math.cos(a), 0))
        h, tip = _pol(a, 0.9, 0.45), _pol(a, 1.75, 2.3)
        ax = (tip - h).normalized()
        o = ax.cross(t).normalized()
        if o.z < 0:
            o = -o                                                                           # o = para dentro/para cima (a face de dentro)
        P.add("petal_%s" % "abcdef"[i], _flat(ck.blade("petal", h - ax * 0.1, tip, 1.3, 0.12, ch if i % 2 else chd, t, 0.42)),
              _flat(ck.blade("petal_in", h + o * 0.07, h.lerp(tip, 0.84) + o * 0.07, 0.9, 0.06, M["flesh_l"], t, 0.42)),
              _flat(ck.blade("petal_rib", h - o * 0.07, h.lerp(tip, 0.95) - o * 0.07, 0.3, 0.1, chl, t, 0.4)),
              _flat(mk.cone("petal_tip", tip - ax * 0.1, tip + ax * 0.36, 0.08, M["bone"], 4)), _dome("petal_hinge", h, (0.24, 0.24, 0.2), chd, 1))
    # ---------------- 4 raízes-chicote ----------------
    rz = [(2.3, 0.25), (2.44, 0.75), (2.25, 1.4), (2.04, 2.1), (2.2, 2.72), (2.52, 2.96)]
    for n, a in HEART_WHIPS.items():
        pts = [_pol(a, r, z) for r, z in rz]
        P.add("whip_" + n, _vine("whip_lo", pts[:3], 0.19, 0.13, M["root"], 5, 3))
        P.add("root", _floor(_dome("whip_foot_" + n, _pol(a, 2.3, 0.0), (0.36, 0.36, 0.36), M["flesh_d"], 1, False)))
        up = [_vine("whip_up", pts[2:], 0.13, 0.03, M["root_l"], 5, 3), _dome("whip_knot", pts[2], (0.17, 0.17, 0.15), chl, 1),
              _flat(mk.cone("whip_barb", pts[5], pts[5] + _pol(a, 0.34, -0.1), 0.06, M["bone"], 4))]
        for j, q in enumerate((0.3, 0.7)):
            c = pts[3].lerp(pts[4], q)
            up.append(_flat(mk.cone("thorn%d" % j, c, c + _pol(a, 0.2, 0.08), 0.04, M["bone"], 4)))
        P.add("tip_" + n, up)
    P.finish(arm, cid)
    _heart_clips(arm)
    _plant(arm, cid)
    return arm


def _heart_clips(arm):
    s = math.sin
    pn = ["petal_%s" % n for n in "abcdef"]
    deg = lambda v: v * 62.0 if v > 0 else v * 44.0                                         # +1 = aberta deitada, -1 = botão fechado
    petals = lambda seq: {n: _tl(HEART_PETALS[i], [(f, deg(v)) for f, v in seq]) for i, n in enumerate(pn)}
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    pair = lambda ks: {k: v for k, v in HEART_PAIRS.items() if k[0][5:] in ks}
    ALL, FRONT, BACK = ("fr", "fl", "br", "bl"), ("fr", "fl"), ("br", "bl")
    cal = lambda v: (1 + (1 - v) * 0.35, v, 1 + (1 - v) * 0.35)

    def loop(n, step, amp):
        keys = {"body": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.01 * s(ph), 1 + 0.03 * s(ph + 1.2), 1 + 0.01 * s(ph)))),
                "core": _lp(n, step, lambda ph: (Z0, Z0, (1 + 0.1 * max(s(ph * 2), 0.6 * s(ph * 2 - 1.3)),) * 3))}
        for i, nm in enumerate(pn):
            keys[nm] = _lp(n, step, lambda ph, i=i: (_tilt(HEART_PETALS[i], deg(0.1 + 0.1 * s(ph * 2 - 0.6 + 0.5 * (i % 2)))), Z0, ONE))
        for i, (nm, a) in enumerate(HEART_WHIPS.items()):
            keys["whip_" + nm] = _lp(n, step, lambda ph, i=i, a=a: (_add3(_tilt(a, amp * s(ph + i * 1.57)), _tilt(a + math.pi / 2, amp * s(ph * 2 + i * 1.57))), Z0, ONE))
            keys["tip_" + nm] = _lp(n, step, lambda ph, i=i, a=a: (_add3(_tilt(a, amp * 1.6 * s(ph + i * 1.57 - 0.9)), _tilt(a + math.pi / 2, amp * 1.4 * s(ph * 2 + i * 1.57 - 0.9))), Z0, ONE))
        return keys
    _sclip(arm, "idle", 64, loop(64, 4, 5), loop=True)
    _sclip(arm, "run", 24, loop(24, 2, 9), loop=True)
    G = {}
    # chicotada (5): os chicotes da frente armam para trás e estalam na frente
    G["strike"] = ({**_two(pair(FRONT), [(3, -20, -32, -14), (5, 14, 24, 30), (8, 12, 22, 28), (13, 4, 4, 2)]),
                    **petals([(3, 0.3), (5, -0.1), (10, 0.1)]), "core": core([(3, 1.2), (5, 0.9), (10, 1.0)])}, 5, 16)
    # bote (5): o cálice tomba para a frente, os chicotes da frente esticam longe
    G["lunge"] = ({**_two(pair(FRONT), [(3, -22, -38, -18), (5, 18, 22, 38), (8, 16, 20, 36), (14, 6, 4, 4)]), **_two(pair(BACK), [(3, 6, 8), (5, -8, -14, 10), (9, -8, -14, 10), (15, 0, 0)]),
                   "body": [K(3, Z0, Z0, cal(1.04)), K(5, Z0, Z0, cal(0.94)), K(9, Z0, Z0, cal(0.97)), K(15, Z0)], **petals([(3, 0.36), (5, -0.2), (12, 0.1)]), "core": core([(3, 1.2), (5, 0.9), (12, 1.0)])}, 5, 20)
    # Maré Viva (10): fecha em botão, e na batida a flor escancara e os quatro chicotes descem para fora
    G["ground"] = ({**_two(pair(ALL), [(5, -10, -22), (8, -14, -30), (10, 40, 34), (14, 34, 28), (20, 2, 0)]),
                    "body": [K(5, Z0, Z0, cal(1.03)), K(8, Z0, Z0, cal(1.06)), K(10, Z0, Z0, cal(0.92)), K(14, Z0, Z0, cal(0.98)), K(20, Z0, Z0, ONE)],
                    **petals([(5, -0.5), (8, -0.92), (10, 1.0), (13, 0.84), (16, 0.9), (22, 0.12)]), "core": core([(5, 0.9), (8, 0.8), (10, 1.5), (12, 1.0), (14, 1.3), (20, 1.0)])}, 10, 24)
    # ronco (7): as pétalas batem, o coração dispara, os chicotes erguem e tremem
    G["shout"] = ({**_two(pair(ALL), [(4, 6, 6), (7, -12, -20, 0, 8), (9, -12, -20, 0, -8), (11, -12, -20, 0, 8), (13, -12, -20, 0, -8), (18, 0, 0)]),
                   **petals([(4, -0.2), (7, 0.6), (9, 0.3), (11, 0.6), (13, 0.3), (18, 0.12)]), "core": core([(4, 0.9), (7, 1.5), (9, 1.2), (11, 1.5), (13, 1.2), (18, 1.05)])}, 7, 22)
    # varredura (8): os quatro chicotes deitam e varrem em roda
    G["spin"] = ({**_two(pair(ALL), [(4, 10, 8, 0, -36), (8, 26, 20, 0, 46), (12, 28, 20, 0, 52), (16, 14, 10, 0, 20), (20, 0, 0)]),
                  "body": [K(4, (0, -6, 0)), K(8, (0, 8, 0)), K(12, (0, 9, 0)), K(20, Z0)], **petals([(4, 0.3), (8, 0.0), (14, 0.1)]), "core": core([(4, 1.2), (8, 0.9), (14, 1.0)])}, 8, 22)
    # guarda (6): botão fechado sobre o coração, chicotes encolhidos
    G["brace"] = ({**_two(pair(ALL), [(6, -12, -42), (12, -12, -42)]), **petals([(6, -1.0), (12, -1.0)]), "core": core([(6, 0.75), (12, 0.75)])}, 6, 18)
    _families(arm, G)
    _still_extras(arm, cal(0.96), petals([(3, -0.3), (9, -0.3)]))
    _sclip(arm, "hit", 10, {**_two(pair(ALL), [(2, -10, -18), (5, 4, 6), (8, 0, 0)]), "body": [K(2, Z0, Z0, cal(0.95)), K(5, Z0, Z0, cal(1.02)), K(8, Z0)],
                            **petals([(2, -0.4), (5, 0.2), (8, 0.1)]), "core": core([(2, 0.7), (5, 1.15), (8, 1.0)])})
    # die: o coração dispara e apaga, as pétalas murcham para fora uma a uma, os chicotes desabam
    die = {"body": [K(4, Z0, Z0, cal(1.04)), K(14, Z0, Z0, cal(0.88)), K(22, Z0, Z0, cal(0.8))],
           "core": core([(3, 1.5), (5, 1.0), (7, 1.5), (9, 1.0), (11, 1.4)]) + [K(15, Z0, (0, -0.3, 0), 0.7), K(20, Z0, (0, -0.62, 0), 0.4)]}
    for i, nm in enumerate(pn):
        f0 = 5 + 2 * i
        die[nm] = _tl(HEART_PETALS[i], [(4, deg(-0.3)), (f0, deg(0.2)), (f0 + 6, deg(1.2)), (f0 + 9, deg(1.14)), (f0 + 11, deg(1.2))])
    for i, nm in enumerate(ALL):
        f0 = 5 + 3 * i
        die.update(_two(pair((nm,)), [(4, -10, -18), (f0, -6, -10), (f0 + 6, 52, 22), (f0 + 9, 62, 18), (f0 + 11, 59, 18), (f0 + 13, 62, 18)]))
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# Pedestais-sinapse da raide (lacaios parados): haste de quitina, taça de coral, núcleo aceso na cor da aura
# ---------------------------------------------------------------------------
PEDESTAL_GLOW = {            # variante -> cor do núcleo (a forma do enfeite também muda: não depende só da cor)
    "": AMBER,                          # sem aura (genérico)
    "link": (0.84, 0.86, 0.3),          # Elo: verde-limão; dois cordões por cima do núcleo
    "shell": (0.62, 0.86, 0.8),         # Casca: verde-água claro; gaiola de placas de quitina
    "hunger": (0.96, 0.52, 0.56),       # Fome: rosa-salmão; coroa de dentes
    "echo": (0.46, 0.7, 0.95),          # Eco: azul-céu; anéis de zumbido
}
PEDESTAL_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, 0.01), (0, 0, 0.3), "root"),                 # haste + taça
    "core": ((0, 0, 1.62), (0, 0, 1.82), "body"),                # núcleo aceso (escala = pulso)
    "ring": ((0, 0, 1.62), (0, 0, 1.82), "body"),                # enfeite da aura (gira/abre)
}


def synapse_pedestal(cid="mob_synapse_pedestal", kind=""):
    arm = mk.lp.make_armature("rig_" + cid, PEDESTAL_BONES)
    M = _mats(cid)
    glow = ck.mat("glow_%s_core" % cid, PEDESTAL_GLOW[kind], 0.35, GLOW_E)
    P = _Parts()
    ch, chl, chd = M["chitin"], M["chitin_l"], M["chitin_d"]
    P.add("root", _floor(_dome("pad", (0, 0, 0), (0.5, 0.5, 0.1), M["moss_d"], 1, False)))
    for k in range(5):
        a = math.tau * (k + 0.3) / 5
        P.add("root", _floor(_vine("rootlet%d" % k, [_pol(a, 0.14, 0.24), _pol(a + 0.2, 0.5, 0.14), _pol(a, 0.8 + 0.1 * (k % 2), 0.04)], 0.1, 0.03, M["root"], 5, 2)))
    for k, (z0, z1, r0, r1) in enumerate(((0.06, 0.52, 0.2, 0.14), (0.5, 0.9, 0.17, 0.12), (0.88, 1.22, 0.15, 0.11))):       # haste em três gomos
        P.add("body", _flat(ck.tube("stem%d" % k, (0, 0, z0), (0, 0, z1), r0, r1, ch if k % 2 == 0 else chd, 6)), _dome("stem_knot%d" % k, (0, 0, z1), (r1 * 1.5, r1 * 1.5, 0.09), chl, 1))
    P.add("body", _dome("bowl", (0, 0, 1.3), (0.42, 0.42, 0.24), M["coral_d"], 1, False))
    for k in range(6):                                                                       # taça de coral: 6 folhas abertas
        a = math.tau * k / 6
        t = V((-math.sin(a), math.cos(a), 0))
        P.add("body", _flat(ck.blade("cup%d" % k, _pol(a, 0.16, 1.2), _pol(a, 0.66, 1.72), 0.52, 0.08, M["coral" if k % 2 else "coral_d"], t, 0.5)),
              _sweep("cup_ridge%d" % k, [_pol(a, 0.2, 1.3), _pol(a, 0.46, 1.5), _pol(a, 0.68, 1.76)], [0.045, 0.04, 0.02], M["coral" if k % 2 == 0 else "coral_d"], 4))
    P.add("core", mk.blob("nucleus", 1.0, (0, 0, 1.62), glow, (0.3, 0.3, 0.34), 2))
    spin = True
    if kind == "link":                                                                       # Elo: dois cordões cruzados por cima do núcleo + conta acesa
        for k in range(2):
            a = math.pi / 2 * k + 0.4
            P.add("body", _vine("cord%d" % k, [_pol(a, 0.6, 1.66), _pol(a, 0.44, 2.1), V((0, 0, 2.3)), _pol(a + math.pi, 0.44, 2.1), _pol(a + math.pi, 0.6, 1.66)], 0.05, 0.05, M["root_l"], 4, 3))
        P.add("ring", mk.blob("bead", 0.13, (0, 0, 2.36), glow, (1, 1, 1.2), 1))
        spin = False
    elif kind == "shell":                                                                    # Casca: 4 placas de quitina em pé em volta do núcleo
        for k in range(4):
            a = math.tau * k / 4 + 0.4
            t = V((-math.sin(a), math.cos(a), 0))
            P.add("ring", _flat(ck.blade("shellp%d" % k, _pol(a, 0.62, 1.3), _pol(a, 0.5, 2.24), 0.5, 0.08, chl if k % 2 else ch, t, 0.45)))
    elif kind == "hunger":                                                                   # Fome: coroa de dentes de osso virados para dentro
        for k in range(8):
            a = math.tau * k / 8
            P.add("ring", _flat(mk.cone("fang%d" % k, _pol(a, 0.6, 1.66), _pol(a, 0.3 + 0.08 * (k % 2), 2.2 - 0.1 * (k % 2)), 0.08, M["bone"], 4)))
        spin = False
    elif kind == "echo":                                                                     # Eco: anéis de zumbido
        P.add("ring", _hum("hum", (0, 0, 2.1), (0.56, 0.36), 0.28, M))
    else:
        P.add("ring", _dome("cap", (0, 0, 2.16), (0.2, 0.2, 0.09), M["coral"], 1), mk.blob("cap_bead", 0.06, (0, 0, 2.0), glow, (1, 1, 1), 1))
    P.finish(arm, cid)
    s = math.sin
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    ring = lambda seq: [K(f, Z0, (0, up, 0), v) for f, v, up in seq]
    body = lambda seq: [K(f, Z0, Z0, (2 - v, v, 2 - v)) for f, v in seq]
    turn = (lambda ph: 360.0 * ph / math.tau) if spin else (lambda ph: 0.0)
    _sclip(arm, "idle", 48, {"body": _lp(48, 4, lambda ph: ((0, 0, 1.2 * s(ph)), Z0, ONE)), "core": _lp(48, 4, lambda ph: (Z0, Z0, (1 + 0.1 * s(ph * 2),) * 3)),
                             "ring": _lp(48, 4, lambda ph: ((0, turn(ph), 0), (0, 0.04 * s(ph * 2), 0), (1 + 0.05 * s(ph * 2 - 1),) * 3))}, loop=True)
    _sclip(arm, "run", 16, {}, loop=True)
    pulse = ({"body": body([(6, 0.96), (10, 1.05), (14, 1.0)]), "core": core([(6, 0.8), (10, 1.4), (14, 1.15), (20, 1.0)]),
              "ring": ring([(6, 0.85, -0.05), (10, 1.3, 0.12), (14, 1.15, 0.06), (20, 1.0, 0.0)])}, 10, 22)
    _families(arm, {"pulse": pulse}, table=MINION)
    _sclip(arm, "hit", 10, {"body": [K(2, (-6, 0, 5)), K(5, (3, 0, -3)), K(8, Z0)], "core": core([(2, 0.75), (6, 1.0)]), "ring": ring([(2, 0.85, -0.05), (6, 1.0, 0.0)])})
    # die: o núcleo apaga, o enfeite cai dentro da taça e a haste verga
    _sclip(arm, "die", 24, {"body": [K(3, (-4, 0, 0)), K(8, (6, 0, 6), Z0, (1.02, 0.95, 1.02)), K(13, (10, 0, 12), Z0, (1.04, 0.86, 1.04)), K(16, (9, 0, 11), Z0, (1.04, 0.87, 1.04)),
                                     K(19, (10, 0, 12), Z0, (1.04, 0.86, 1.04))],
                            "core": core([(3, 1.4), (8, 0.6), (13, 0.15)]), "ring": ring([(3, 1.2, 0.1), (8, 0.8, -0.2), (12, 0.5, -0.4)])})
    _plant(arm, cid)
    return arm


# ---------------------------------------------------------------------------
# A Guardiã dos Favos (raide R2, ala 2): tatuzinho de seis patas com a montanha de favos nas costas
# ---------------------------------------------------------------------------
WAX = (0.76, 0.68, 0.47)            # cera clara e fosca (o âmbar aceso das células precisa saltar dela)
WAX_L = (0.86, 0.79, 0.58)
WAX_D = (0.5, 0.43, 0.28)
KEEPER_LEGS = ("leg_fr", "leg_fl", "leg_mr", "leg_ml", "leg_br", "leg_bl")
KEEPER_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0.1, 0.6), (0, 0.1, 0.9), "root"),                # couraça de placas
    "hive": ((0, 0.4, 0.98), (0, 0.4, 1.18), "body"),              # a montanha de favos
    "cap": ((0, 1.02, 1.78), (0, 1.02, 1.98), "hive"),               # o pico: tampa que abre para trás (rot x < 0)
    "core": ((0, 0.4, 1.45), (0, 0.4, 1.65), "hive"),              # larvas e potes de mel (escala = pulso)
    "drip": ((0, 0.4, 1.16), (0, 0.4, 1.36), "hive"),              # fios de mel pela couraça (escala y = escorre)
    "head": ((0, -1.3, 0.56), (0, -1.3, 0.8), "body"),
    "palp_r": ((0.2, -1.66, 0.5), (0.2, -1.66, 0.7), "head"),      # palpos: rot x > 0 = baixa
    "palp_l": ((-0.2, -1.66, 0.5), (-0.2, -1.66, 0.7), "head"),
    "leg_fr": ((0.78, -0.8, 0.5), (0.78, -0.8, 0.7), "root"),
    "leg_fl": ((-0.78, -0.8, 0.5), (-0.78, -0.8, 0.7), "root"),
    "leg_mr": ((0.94, 0.1, 0.5), (0.94, 0.1, 0.7), "root"),
    "leg_ml": ((-0.94, 0.1, 0.5), (-0.94, 0.1, 0.7), "root"),
    "leg_br": ((0.8, 1.0, 0.5), (0.8, 1.0, 0.7), "root"),
    "leg_bl": ((-0.8, 1.0, 0.5), (-0.8, 1.0, 0.7), "root"),
}
KEEPER_LUMPS = (          # (osso, centro, meios-eixos, material, [(elevação°, células)])
    ("hive", (0, 0.4, 0.98), (1.0, 1.16, 0.6), "wax_d", ((14, 13), (40, 10))),
    ("hive", (0.04, 0.5, 1.4), (0.72, 0.84, 0.52), "wax", ((22, 9), (52, 6))),
    ("cap", (0, 0.62, 1.8), (0.45, 0.52, 0.42), "wax", ((26, 6), (88, 1))),
)


def _cells(name, c, size, rings, M, rnd, r=0.15, lit=0.66):
    """Células de favo na metade de cima de um calombo: tubo sextavado de cera + tampa (âmbar acesa ou vazia, escura)."""
    out = []
    c = V(c)
    for j, (el, n) in enumerate(rings):
        el = math.radians(el)
        for i in range(n):
            az = math.tau * (i + 0.5 * (j % 2) + 0.2 * rnd.random()) / n
            d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            p = c + V((d.x * size[0], d.y * size[1], d.z * size[2]))
            nv = V((d.x / size[0], d.y / size[1], d.z / size[2])).normalized()
            h = rnd.uniform(0.07, 0.17)
            rr = r * rnd.uniform(0.85, 1.1)
            out.append(_flat(ck.tube("%s%d_%d" % (name, j, i), p - nv * 0.08, p + nv * h, rr, rr * 0.94, M["wax_l"], 6)))
            out.append(_flat(ck.tube("%s%d_%dc" % (name, j, i), p + nv * (h - 0.02), p + nv * (h + 0.014), rr * 0.84, rr * 0.8, M["amber" if rnd.random() < lit else "wax_k"], 6)))
    return out


def comb_keeper(cid="mob_comb_keeper"):
    arm = mk.lp.make_armature("rig_" + cid, KEEPER_BONES)
    M = _mats(cid)
    M["wax"], M["wax_l"], M["wax_d"], M["wax_k"] = M["_m"]("wax", WAX, 0.9), M["_m"]("wax_l", WAX_L, 0.9), M["_m"]("wax_d", WAX_D, 0.95), M["_m"]("wax_k", (0.2, 0.16, 0.1), 0.95)
    rnd = random.Random(604)
    P = _Parts()
    ch, chl, chd, ink = M["chitin"], M["chitin_l"], M["chitin_d"], M["ink"]
    # ---------------- couraça: sete faixas largas que se sobrepõem (tatuzinho) ----------------
    P.add("body", _dome("belly", (0, 0.2, 0.46), (0.96, 1.6, 0.32), chd, 2))
    for i in range(7):
        t = i / 6
        y = -1.0 + 2.6 * t
        w = 1.2 * (0.74 + 0.26 * math.sin(math.pi * (0.12 + 0.8 * t)))
        P.add("body", _dome("band%d" % i, (0, y, 0.6 + 0.07 * math.sin(math.pi * t)), (w, 0.5, 0.42), ch if i % 2 == 0 else chl, 2))
        P.add("body", _dome("lip%d" % i, (0, y + 0.3, 0.56 + 0.07 * math.sin(math.pi * t)), (w * 1.02, 0.2, 0.36), chd, 1))
        for sx in (1, -1):                                                                   # bico de cada faixa na borda (serrilha da saia)
            P.add("body", _flat(mk.cone("nub%d_%d" % (i, sx), (sx * w * 0.9, y, 0.5), (sx * (w + 0.2), y + 0.1, 0.3), 0.1, M["bone"], 4)))
    for sx in (1, -1):
        P.add("body", _dome("moss%d" % sx, (sx * 0.7, 1.5, 0.74), (0.3, 0.34, 0.16), M["moss"], 1, False))
    # ---------------- a montanha de favos ----------------
    for k, (bone, c, size, mat, rings) in enumerate(KEEPER_LUMPS):
        P.add(bone, _dome("lump%d" % k, c, size, M[mat], 2, False), _cells("cell%d_" % k, c, size, rings, M, rnd, 0.19 - 0.02 * k))
    P.add("hive", mk.blob("well", 1.0, (0, 0.6, 1.78), M["amber"], (0.32, 0.38, 0.16), 2))                # o mel debaixo da tampa (só aparece quando ela abre)
    for k, (x, y, z) in enumerate(((0.62, -0.42, 1.0), (-0.66, -0.3, 1.0), (0.5, 1.36, 1.02), (-0.44, 1.4, 1.04))):      # cera escorrida que prende a montanha na couraça
        P.add("hive", _dome("foot%d" % k, (x, y, z), (0.3, 0.3, 0.2), M["wax_d"], 1, False))
    # larvas nas células grandes + dois potes de mel (pulsam)
    for k, (az, el, lump) in enumerate(((-1.2, 34, 1), (0.5, 40, 1), (2.6, 30, 0), (-2.4, 34, 0), (-0.3, 28, 0))):
        _b, c, size, _m2, _r = KEEPER_LUMPS[lump]
        el = math.radians(el)
        d = V((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        p = V(c) + V((d.x * size[0], d.y * size[1], d.z * size[2]))
        P.add("core", _aim([_flat(ck.tube("grubcell%d" % k, (0, 0, -0.08), (0, 0, 0.1), 0.2, 0.19, M["wax_l"], 6)), mk.blob("grub%d" % k, 1.0, (0, 0, 0.14), M["silk"], (0.13, 0.13, 0.17), 2),
                              mk.blob("grubring%d" % k, 1.0, (0, 0, 0.16), M["silk_d"], (0.14, 0.14, 0.035), 1), mk.blob("grubhead%d" % k, 0.06, (0, 0, 0.3), M["flesh"], (1, 1, 0.7), 1)], p, d))
    for sx in (1, -1):
        P.add("core", _sac("pot%d" % sx, (sx * 0.86, 0.5, 1.02), 0.2, M, (sx, 0, 0.5)))
    # fios de mel que descem pela couraça (esticam para baixo: o pivô fica acima)
    for k, (az, ln) in enumerate(((0.25, 0.26), (1.0, 0.18), (2.2, 0.22), (2.9, 0.28), (3.7, 0.2), (4.5, 0.24), (5.5, 0.2))):
        a = V((math.cos(az) * 0.96, 0.4 + math.sin(az) * 1.1, 1.06))
        b = V((math.cos(az) * 1.12, 0.4 + math.sin(az) * 1.28, 1.06 - ln))
        P.add("drip", _vine("drip%d" % k, [a, a.lerp(b, 0.5) + V((0, 0, 0.05)), b], 0.05, 0.028, M["amber"], 5, 2), mk.blob("drop%d" % k, 1.0, b + V((0, 0, -0.04)), M["amber"], (0.06, 0.06, 0.09), 1))
    # ---------------- cabeça pequena e cega ----------------
    P.add("head", _dome("head", (0, -1.44, 0.5), (0.36, 0.36, 0.26), chd, 2), _dome("brow", (0, -1.5, 0.66), (0.44, 0.32, 0.11), chl, 1),
          _dome("mouth", (0, -1.74, 0.42), (0.2, 0.1, 0.1), ink, 1))
    for sx in (1, -1):
        P.add("head", _limb3("feeler%d" % sx, [(sx * 0.3, -1.6, 0.68), (sx * 0.56, -1.8, 0.86), (sx * 0.8, -1.82, 0.72)], [0.035, 0.026, 0.014], chd, 4))
    for bone, sx in (("palp_r", 1), ("palp_l", -1)):
        tip = V((sx * 0.2, -2.1, 0.58))
        P.add(bone, _limb3("palp", [(sx * 0.2, -1.66, 0.5), (sx * 0.28, -1.92, 0.6), tip], [0.075, 0.06, 0.035], chl, 5), mk.blob("resin", 1.0, tip, M["amber"], (0.07, 0.07, 0.085), 1),
              mk.blob("resin_drop", 1.0, tip + V((0, 0, -0.1)), M["amber"], (0.035, 0.035, 0.06), 1))
    # ---------------- seis patas curtas ----------------
    for bone in KEEPER_LEGS:
        sx = _side(bone)
        fy = {"f": -0.34, "m": 0.02, "b": 0.36}[bone[4]]
        hip = V(KEEPER_BONES[bone][0])
        knee = hip + V((sx * 0.46, fy * 0.5, 0.2))
        foot = V((hip.x + sx * 0.7, hip.y + fy, 0.0))
        P.add(bone, _limb3("thigh", [hip + V((-sx * 0.16, 0, -0.04)), knee], [0.16, 0.12], ch, 5), _limb3("shin", [knee, foot + V((0, 0, 0.12)), foot], [0.12, 0.085, 0.02], chd, 5),
              _dome("knee", knee, (0.15, 0.15, 0.13), chl, 1))
    P.finish(arm, cid)
    _keeper_clips(arm)
    _plant(arm, cid)
    return arm


def _keeper_clips(arm):
    L = KEEPER_LEGS
    s, c = math.sin, math.cos
    tri = {"leg_fr": 0, "leg_ml": 0, "leg_br": 0, "leg_fl": 1, "leg_mr": 1, "leg_bl": 1}
    legs = lambda seq: {g: _leg(g, seq) for g in L}
    palps = lambda seq: {"palp_r": [K(f, (min(a, 8), 4, 0)) for f, a in seq], "palp_l": [K(f, (min(a, 8), -4, 0)) for f, a in seq]}     # para baixo só um pouco (o chão)
    core = lambda seq: [K(f, sc=v) for f, v in seq]
    drip = lambda seq: [K(f, sc=(1, min(v, 2.0), 1)) for f, v in seq]                                 # escorre: estica para baixo
    cap = lambda seq: [K(f, (-a, 0, 0)) for f, a in seq]                                    # graus que a tampa abre
    hive = lambda seq: [K(q[0], (q[1], 0, q[2]), Z0, (1, q[3] if len(q) > 3 else 1, 1)) for q in seq]       # (quadro, frente°, lado°[, altura])
    # idle: respira; a montanha se mexe sozinha (as larvas batem lá dentro), os palpos pingam
    _sclip(arm, "idle", 48, {
        "body": _lp(48, 4, lambda ph: ((1.0 * s(ph), 0, 0), (0, 0.02 * s(ph), 0), ONE)),
        "hive": _lp(48, 2, lambda ph: ((0.8 * s(ph * 3 + 0.4), 0, 1.4 * s(ph * 2)), Z0, (1, 1 + 0.015 * s(ph * 4), 1))),
        "cap": _lp(48, 2, lambda ph: ((-3 * max(0.0, s(ph * 2 + 1.0)), 0, 0), Z0, ONE)),
        "core": _lp(48, 2, lambda ph: (Z0, Z0, (1 + 0.07 * s(ph * 3), 1 + 0.1 * s(ph * 3 + 1.2), 1 + 0.07 * s(ph * 3)))),
        "drip": _lp(48, 4, lambda ph: (Z0, Z0, (1, 1 + 0.12 * s(ph), 1))),
        "head": _lp(48, 4, lambda ph: ((3 * s(ph + 0.6), 5 * s(ph), 0), Z0, ONE)),
        "palp_r": _lp(48, 4, lambda ph: ((-4 + 8 * s(ph * 2), 4, 0), Z0, ONE)), "palp_l": _lp(48, 4, lambda ph: ((-4 + 8 * s(ph * 2 + 1.1), -4, 0), Z0, ONE))}, loop=True)
    # run: tripé alternado pesado, a montanha balança atrasada
    keys = {"root": _lp(20, 2, lambda ph: (Z0, (0, 0.025 * abs(s(ph)), 0), ONE)),
            "body": _lp(20, 2, lambda ph: ((2, 0, 2.5 * s(ph)), Z0, ONE)), "hive": _lp(20, 2, lambda ph: ((1.5 * s(ph * 2), 0, -3.5 * s(ph - 0.7)), Z0, ONE)),
            "cap": _lp(20, 2, lambda ph: ((-4 * abs(s(ph)), 0, 0), Z0, ONE)),
            "core": _lp(20, 2, lambda ph: (Z0, Z0, (1 + 0.08 * s(ph * 2),) * 3)), "drip": _lp(20, 2, lambda ph: (Z0, Z0, (1, 1.1 + 0.15 * s(ph * 2), 1))),
            "head": _lp(20, 2, lambda ph: ((4, -4 * s(ph), 0), Z0, ONE)),
            "palp_r": _lp(20, 2, lambda ph: ((-8 + 8 * s(ph * 2), 4, 0), Z0, ONE)), "palp_l": _lp(20, 2, lambda ph: ((-8 - 8 * s(ph * 2), -4, 0), Z0, ONE))}
    for g in L:
        o = tri[g] * math.pi
        sd = _side(g)
        keys[g] = _lp(20, 1, lambda ph, o=o, sd=sd: ((0, -sd * 17 * s(ph + o), sd * max(0.0, 15 * c(ph + o))), Z0, ONE))
    _sclip(arm, "run", 20, keys, loop=True)
    front = lambda seq: {"leg_fr": _leg("leg_fr", seq), "leg_fl": _leg("leg_fl", seq)}
    rest = lambda seq: {g: _leg(g, seq) for g in L[2:]}
    G = {}
    # patada (5): empina a frente, as duas patas da frente sobem e descem juntas com a cabeça
    G["strike"] = ({"body": [K(3, (-6, 0, 0), (0, 0.07, -0.08)), K(5, (3, 0, 0), (0, -0.02, 0.2)), K(8, (3, 0, 0), (0, -0.02, 0.14)), K(13, Z0)],
                    "head": [K(3, (-14, 0, 0)), K(5, (6, 0, 0)), K(9, (3, 0, 0))], "hive": hive([(3, -4, 0), (5, 5, 0, 0.96), (8, -2, 0), (12, 0, 0)]),
                    "cap": cap([(3, 0), (6, 10), (9, 0)]), "core": core([(3, 1.15), (5, 0.9), (10, 1.0)]), **palps([(3, -30), (5, 24), (10, 0)]),
                    **front([(3, 20, 46), (5, 30, 0), (9, 8, 0), (13, 0, 0)]), **rest([(3, -6, 0), (5, 6, 0), (10, 0, 0)])}, 5, 16)
    # investida (5): baixa a cabeça e avança de couraça
    G["lunge"] = ({"root": [K(3, Z0, (0, 0, -0.22)), K(5, Z0, (0, 0, 0.55)), K(8, Z0, (0, 0, 0.5)), K(13, Z0, (0, 0, 0.18)), K(17, Z0, (0, 0, 0.03))],
                   "body": [K(3, (-5, 0, 0)), K(5, (3, 0, 0), (0, -0.02, 0)), K(8, (3, 0, 0), (0, -0.02, 0)), K(13, Z0)],
                   "head": [K(3, (-6, 0, 0)), K(5, (5, 0, 0)), K(8, (4, 0, 0)), K(13, (1, 0, 0))], "hive": hive([(3, 5, 0), (5, -7, 0), (8, 4, 0), (12, -2, 0), (16, 0, 0)]),
                   "cap": cap([(5, 14), (8, 4), (11, 8), (14, 0)]), "core": core([(3, 1.2), (5, 0.85), (12, 1.0)]), "drip": drip([(5, 1.5), (12, 1.0)]),
                   **palps([(3, -20), (5, 30), (12, 0)]), **legs([(3, -14, 0), (5, 22, 6), (8, 18, 0), (13, 4, 0)])}, 5, 20)
    # pisão genérico (10): empina e desce com a couraça
    G["ground"] = ({"body": [K(5, (-6, 0, 0), (0, 0.1, -0.04)), K(8, (-8, 0, 0), (0, 0.13, -0.05)), K(10, (2, 0, 0), (0, -0.04, 0.06)), K(13, (1, 0, 0), (0, -0.03, 0.04)), K(18, Z0)],
                    "head": [K(5, (-10, 0, 0)), K(8, (-14, 0, 0)), K(10, (4, 0, 0)), K(15, (1, 0, 0))], "hive": hive([(5, -3, 0), (8, -4, 0), (10, 5, 0, 0.92), (13, -2, 0, 1.03), (18, 0, 0)]),
                    "cap": cap([(8, 0), (11, 16), (14, 2), (17, 0)]), "core": core([(5, 1.2), (8, 1.3), (10, 0.8), (16, 1.0)]), "drip": drip([(8, 1.0), (10, 1.7), (16, 1.0)]),
                    **palps([(5, -20), (10, 20), (16, 0)]), **front([(5, 12, 34), (8, 16, 44), (10, 6, 0), (15, 0, 0)]), **rest([(5, -4, 0), (8, -6, 0), (10, 0, 0)])}, 10, 22)
    # Mel que Queima (cast_ground, 10): bate as patas uma a uma e depois todas; a montanha afunda e os favos escorrem
    stomp = {}
    for i, g in enumerate(L):
        f0 = 2 + (i * 5) % 6
        stomp[g] = sorted({q[0]: q for q in _leg(g, [(f0, 0, 0), (f0 + 1, 0, 26), (f0 + 2, 0, 0), (8, 0, 30), (10, 0, 0), (12, 0, 12), (14, 0, 0)])}.values())
    honey = ({"body": [K(4, Z0, (0, 0.03, 0)), K(8, (-3, 0, 0), (0, 0.1, 0)), K(10, (1, 0, 0), (0, -0.07, 0)), K(13, Z0, (0, -0.04, 0)), K(20, Z0)],
              "head": [K(4, (4, 0, 0)), K(8, (-10, 0, 0)), K(10, (6, 0, 0)), K(16, (2, 0, 0))],
              "hive": hive([(4, 0, 2, 1.03), (6, 0, -2, 1.03), (8, 0, 0, 1.1), (10, 0, 0, 0.82), (13, 0, 0, 0.9), (17, 0, 0, 1.03), (22, 0, 0)]),
              "cap": cap([(8, 4), (10, 0), (12, 20), (15, 4), (18, 0)]), "core": core([(4, 1.06), (8, 1.2), (10, 0.85), (16, 1.06), (22, 1.0)]),
              "drip": drip([(4, 1.1), (8, 0.9), (10, 2.3), (15, 2.6), (20, 1.5), (24, 1.0)]), **palps([(4, 10), (8, -24), (10, 26), (16, 0)]), **stomp}, 10, 26)
    # os favos se abrem (summon, 11): agacha, o pico abre para trás e as larvas incham para fora
    hatch = ({"body": [K(5, (1, 0, 0), (0, -0.05, 0)), K(11, (2, 0, 0), (0, -0.07, 0)), K(17, (2, 0, 0), (0, -0.07, 0)), K(23, Z0)],
              "head": [K(5, (4, 0, 0)), K(11, (5, 0, 0)), K(17, (4, 0, 0)), K(23, Z0)],
              "hive": hive([(3, 0, 3), (5, 0, -3), (7, 0, 3), (9, 0, -2, 1.05), (11, 0, 0, 1.08), (17, 0, 0, 1.05), (23, 0, 0)]),
              "cap": cap([(5, 6), (8, 12), (11, 74), (13, 66), (17, 70), (21, 14), (24, 0)]), "core": core([(5, 1.06), (9, 1.12), (11, 1.28), (14, 1.18), (17, 1.24), (23, 1.0)]),
              "drip": drip([(11, 1.6), (17, 1.8), (24, 1.0)]), **palps([(5, 14), (11, 20), (17, 16), (23, 0)]), **legs([(5, 0, 8), (11, 0, 10), (17, 0, 10), (23, 0, 0)])}, 11, 26)
    # os favos vibram (shout, 7): a montanha treme de um lado para o outro, a tampa chocalha, os palpos abrem
    G["shout"] = ({"body": [K(4, (-5, 0, 0), (0, 0.03, 0)), K(7, (-7, 0, 0), (0, 0.05, 0)), K(15, (-6, 0, 0), (0, 0.04, 0)), K(20, Z0)],
                   "head": [K(4, (-8, 0, 0)), K(7, (-16, 5, 0)), K(10, (-16, -5, 0)), K(13, (-14, 4, 0)), K(19, (-2, 0, 0))],
                   "hive": hive([(4, 0, 0, 1.04), (7, 0, 5, 1.06), (8, 0, -5, 1.06), (9, 0, 5, 1.06), (10, 0, -5, 1.06), (11, 0, 5, 1.06), (12, 0, -5, 1.06), (13, 0, 4, 1.05), (14, 0, -4, 1.04), (15, 0, 3), (16, 0, -2), (19, 0, 0)]),
                   "cap": cap([(4, 0), (7, 14), (8, 4), (9, 14), (10, 4), (11, 14), (12, 4), (13, 12), (14, 3), (17, 0)]),
                   "core": core([(4, 0.94), (7, 1.22), (10, 1.12), (13, 1.22), (19, 1.03)]), "drip": drip([(7, 1.4), (13, 1.5), (20, 1.0)]),
                   **palps([(4, -10), (7, -40), (10, -34), (13, -40), (19, 0)]), **legs([(4, 0, 0), (7, 0, 6), (13, 0, 6), (19, 0, 0)])}, 7, 22)
    # varrida (8): gira a frente de um lado ao outro, a montanha chega atrasada
    G["spin"] = ({"body": [K(4, (2, 24, 0)), K(8, (1, -28, 0), (0, -0.02, 0.1)), K(12, (1, -32, 0), (0, -0.02, 0.08)), K(18, (0, -6, 0))],
                  "head": [K(4, (0, 20, 0)), K(8, (4, -24, 0)), K(12, (4, -26, 0)), K(18, (0, -4, 0))], "hive": hive([(4, 0, -5), (8, 0, 8), (12, 0, 5), (16, 0, -2), (20, 0, 0)]),
                  "cap": cap([(8, 12), (12, 4), (16, 0)]), "core": core([(4, 1.2), (8, 0.9), (14, 1.0)]), "drip": drip([(8, 1.6), (14, 1.2), (20, 1.0)]),
                  **palps([(4, -24), (8, 10), (14, 0)]), **legs([(4, -8, 0), (8, 10, 0), (12, 10, 0), (18, 2, 0)])}, 8, 22)
    # guarda (6): encolhe as patas, a couraça assenta, a cabeça entra debaixo da primeira placa
    G["brace"] = ({"body": [K(6, (1, 0, 0), (0, -0.07, 0)), K(12, (1, 0, 0), (0, -0.07, 0))], "head": [K(6, (5, 0, 0), (0, 0, -0.2)), K(12, (5, 0, 0), (0, 0, -0.2))],
                   "hive": hive([(6, 0, 0, 0.94), (12, 0, 0, 0.94)]), "core": core([(6, 0.8), (12, 0.8)]), **palps([(6, 30), (12, 30)]),
                   **{g: [K(6, _leg(g, [(6, 0, 12)])[0][1], (0, -0.08, 0)), K(12, _leg(g, [(12, 0, 12)])[0][1], (0, -0.08, 0))] for g in L}}, 6, 18)
    _families(arm, G, {"cast_ground": honey, "summon": hatch})
    _sclip(arm, "dash", 12, {"root": [K(3, Z0, (0, 0, 0.28)), K(9, Z0, (0, 0, 0.28))], "body": [K(3, (2, 0, 0), (0, -0.02, 0)), K(9, (2, 0, 0), (0, -0.02, 0))],
                             "head": [K(3, (5, 0, 0)), K(9, (5, 0, 0))], "hive": hive([(3, -6, 0), (9, -4, 0)]), "cap": cap([(3, 12), (9, 8)]), **legs([(3, -20, 0), (6, 20, 6), (9, -16, 0)])})
    _sclip(arm, "jump", 14, {"root": [K(3, Z0, (0, -0.05, 0)), K(7, Z0, (0, 0.36, 0)), K(11, Z0, (0, 0.04, 0))], "body": [K(3, (3, 0, 0)), K(7, (-6, 0, 0)), K(11, (3, 0, 0))],
                             "hive": hive([(3, 0, 0, 0.94), (7, 0, 0, 1.06), (11, 0, 0, 0.92)]), "cap": cap([(7, 18), (11, 0)]), **legs([(3, 0, 4), (7, 0, -20), (11, 0, 3)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-5, 0, 4), (0, 0, -0.07)), K(5, (3, 0, -2)), K(8, (-1, 0, 0))], "head": [K(2, (-12, 0, 6)), K(5, (5, 0, -3))],
                            "hive": hive([(2, -5, -6), (5, 3, 4), (8, 0, -1)]), "cap": cap([(2, 16), (6, 0)]), "core": core([(2, 0.7), (6, 1.0)]), "drip": drip([(2, 1.5), (8, 1.0)]),
                            **palps([(2, -30), (6, 0)]), **legs([(2, 0, 5), (6, 0, 0)])})
    # die: as patas cedem, a couraça assenta de lado; os favos racham (a tampa escorrega para trás, a montanha murcha) e o âmbar escorre
    die = {"body": [K(4, (-6, 0, -2), (0, 0.05, 0)), K(10, (2, 0, 4), (0, -0.08, 0)), K(16, (2, 0, 7), (0, -0.12, 0)), K(20, (2, 0, 8), (0, -0.13, 0)), K(23, (2, 0, 7.5), (0, -0.125, 0)), K(26, (2, 0, 8), (0, -0.13, 0))],
           "head": [K(4, (-12, 0, 0)), K(10, (10, 6, 0)), K(16, (16, 10, 2)), K(20, (18, 12, 3))],
           "hive": hive([(4, 0, 4, 1.06), (8, 0, -5, 1.02), (12, 3, 4, 0.94), (16, 5, -3, 0.84), (20, 6, -4, 0.74), (26, 6, -4, 0.7)]),
           "cap": [K(4, (-10, 0, 0)), K(10, (-30, 0, 6), (0, -0.05, -0.1)), K(16, (-62, 0, 14), (0, -0.2, -0.24)), K(20, (-80, 0, 16), (0, -0.3, -0.3)), K(24, (-78, 0, 16), (0, -0.3, -0.3))],
           "core": core([(4, 1.2), (8, 1.0), (10, 1.15), (14, 0.8), (20, 0.62), (26, 0.55)]), "drip": drip([(4, 1.2), (10, 1.9), (16, 2.5), (22, 2.9), (28, 3.0)]),
           **palps([(4, -30), (10, 20), (16, 36), (20, 40)])}
    for i, g in enumerate(L):
        f0 = 5 + 2 * i
        fw = -12 if g[4] == "b" else 12
        die[g] = [K(4, _leg(g, [(4, 0, 6)])[0][1]), K(f0, _leg(g, [(f0, 0, 4)])[0][1]), K(f0 + 5, _leg(g, [(0, fw, 12)])[0][1], (0, -0.1, 0)),
                  K(f0 + 8, _leg(g, [(0, fw, 14)])[0][1], (0, -0.13, 0))]
    _sclip(arm, "die", 30, die)


# ---------------------------------------------------------------------------
# A Mariposa do Coro (raide R2, ala 3; forma de transição da Crisálida): flutua, tórax de cérebro-coral, quatro asas
# ---------------------------------------------------------------------------
MOTH_Z = 1.55                         # altura do corpo em repouso (a malha já nasce no ar: nenhum clipe precisa erguer o root)
MOTH_S = 0.84                         # tamanho das asas (contornos abaixo em metros × MOTH_S)
MOTH_BONES = {
    "root": ((0, 0, 0), (0, 0, 0.2), None),
    "body": ((0, 0, MOTH_Z), (0, 0, MOTH_Z + 0.2), "root"),
    "core": ((0, 0, MOTH_Z + 0.4), (0, 0, MOTH_Z + 0.6), "body"),          # a fenda acesa no alto do tórax
    "head": ((0, -0.74, MOTH_Z + 0.02), (0, -0.74, MOTH_Z + 0.22), "body"),
    "ant_r": ((0.16, -0.98, MOTH_Z + 0.24), (0.16, -0.98, MOTH_Z + 0.44), "head"),
    "ant_l": ((-0.16, -0.98, MOTH_Z + 0.24), (-0.16, -0.98, MOTH_Z + 0.44), "head"),
    "tail": ((0, 0.62, MOTH_Z - 0.04), (0, 0.62, MOTH_Z + 0.16), "body"),
    "legs": ((0, -0.1, MOTH_Z - 0.34), (0, -0.1, MOTH_Z - 0.14), "body"),  # patas penduradas com os restos da casca (rot x < 0 = para a frente)
    "wing_fr": ((0.42, -0.22, MOTH_Z + 0.24), (0.42, -0.22, MOTH_Z + 0.44), "body"),      # rot z > 0 = a asa +X sobe; rot y > 0 = varre para trás
    "wing_fl": ((-0.42, -0.22, MOTH_Z + 0.24), (-0.42, -0.22, MOTH_Z + 0.44), "body"),
    "wing_br": ((0.4, 0.3, MOTH_Z + 0.18), (0.4, 0.3, MOTH_Z + 0.38), "body"),
    "wing_bl": ((-0.4, 0.3, MOTH_Z + 0.18), (-0.4, 0.3, MOTH_Z + 0.38), "body"),
    "dust": ((0, 0, 0.9), (0, 0, 1.1), "root"),                            # o pó das asas: flocos soltos em volta
}
MOTH_FORE = ((0.0, 0.3), (0.0, -0.22), (0.7, -0.78), (1.5, -1.16), (2.15, -1.22), (2.34, -0.92), (2.24, -0.36), (1.92, 0.12), (1.2, 0.36), (0.5, 0.4))
MOTH_HIND = ((0.0, -0.16), (0.8, -0.22), (1.6, -0.1), (1.98, 0.3), (1.92, 0.86), (1.56, 1.36), (1.1, 1.62), (0.74, 1.46), (0.44, 1.1), (0.1, 0.6))
MOTH_EYES = {"f": ((1.5, -0.52), 0.36), "b": ((1.16, 0.62), 0.31)}
WING = (0.4, 0.38, 0.25)              # asa: oliva-terra fosca
WING_D = (0.25, 0.25, 0.16)
WING_L = (0.74, 0.69, 0.52)
EYESPOT = (0.86, 0.56, 0.2)           # olho de âmbar DESENHADO (fosco, sem emissão)
DUST = (0.9, 0.74, 0.42)


def _wing(name, root, outline, sx, M, eye, lift=0.1, thick=0.035):
    """Asa chata de mariposa: contorno (x para fora, y) a partir da raiz, diedro `lift` (m por m), nervuras, borda em
    escamas claras e o olho desenhado (discos foscos empilhados). sx = lado."""
    root = V(root)
    pt = lambda x, y, dz=0.0: root + V((sx * x * MOTH_S, y * MOTH_S, lift * x * MOTH_S + dz))
    pts = [pt(x, y) for x, y in outline]
    cx, cy = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
    bm_ = bmesh.new()
    n = len(pts)
    up, dn = V((0, 0, thick * 0.5)), V((0, 0, -thick * 0.5))
    top = [bm_.verts.new(p + up) for p in pts]
    bot = [bm_.verts.new(p + dn) for p in pts]
    ct, cb = bm_.verts.new(pt(cx, cy) + up), bm_.verts.new(pt(cx, cy) + dn)
    for i in range(n):
        j = (i + 1) % n
        bm_.faces.new((ct, top[i], top[j]))
        bm_.faces.new((cb, bot[j], bot[i]))
        bm_.faces.new((top[i], bot[i], bot[j], top[j]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces[:])
    out = [_flat(ck.mesh_from(name, bm_, M["wing"]))]
    for k in range(2, n - 1):                                                                # nervuras da raiz até a borda
        x, y = outline[k]
        out.append(_sweep("%s_vein%d" % (name, k), [pt(0.05, 0.05, 0.02), pt(x * 0.5, y * 0.5 + 0.03, 0.028), pt(x * 0.96, y * 0.96, 0.02)], [0.03, 0.022, 0.01], M["wing_d"], 4))
    for k in range(2, n - 2):                                                                # escamas claras na borda de fora
        for t in (0.0, 0.5):
            x = outline[k][0] + (outline[k + 1][0] - outline[k][0]) * t
            y = outline[k][1] + (outline[k + 1][1] - outline[k][1]) * t
            out.append(_flat(mk.blob("%s_sc%d_%d" % (name, k, int(t * 2)), 1.0, pt(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9, 0.012), M["wing_l"], (0.16 * MOTH_S, 0.16 * MOTH_S, 0.022), 1)))
    (ex, ey), er = eye
    for k, (rr, mat) in enumerate(((1.0, "ink"), (0.82, "wing_l"), (0.62, "eyespot"), (0.24, "ink"))):
        out.append(ck.tube("%s_eye%d" % (name, k), pt(ex, ey, 0.0), pt(ex, ey, 0.024 + 0.007 * k), er * rr * MOTH_S, er * rr * MOTH_S, M[mat], 12))
    out.append(_dome(name + "_root", pt(0.12, 0.06, 0.0), (0.2, 0.26, 0.09), M["wing_d"], 1, False))
    return out


def _plume(name, pts, sx, M):
    """Antena plumosa: haste em arco com barbas dos dois lados."""
    cr = _cr(pts, 3)
    out = [_sweep(name, cr, (0.035, 0.012), M["chitin_d"], 4)]
    for i in range(2, len(cr) - 1):
        t = (cr[i + 1] - cr[i - 1]).normalized()
        w = t.cross(V((0, 0, 1))).normalized()
        ln = 0.2 * math.sin(math.pi * i / (len(cr) - 1)) + 0.05
        for sd in (1, -1):
            out.append(_flat(ck.blade("%s_b%d_%d" % (name, i, sd), cr[i], cr[i] + w * sd * ln + t * 0.05, 0.05, 0.012, M["fungus_l"], t, 0.4)))
    return out


def choir_moth(cid="mob_choir_moth"):
    arm = mk.lp.make_armature("rig_" + cid, MOTH_BONES)
    M = _mats(cid)
    for nm, col in (("wing", WING), ("wing_d", WING_D), ("wing_l", WING_L), ("eyespot", EYESPOT), ("dust", DUST)):
        M[nm] = M["_m"](nm, col, 0.9)
    rnd = random.Random(660)
    P = _Parts()
    Z = MOTH_Z
    # ---------------- tórax: cérebro-coral com a fenda acesa ao comprido ----------------
    brain = _brain("thorax", (0, 0, Z), (0.6, 0.78, 0.5), M, rnd, 9, 0.07, 1.25)
    bpy.data.objects.remove(brain.pop())                                                     # sem o nó do alto: ali fica a fenda
    P.add("body", brain)
    P.add("body", _dome("belly", (0, 0.05, Z - 0.2), (0.5, 0.72, 0.34), M["flesh_d"], 2, False))
    P.add("core", mk.blob("cleft", 1.0, (0, 0.02, Z + 0.45), M["amber"], (0.13, 0.66, 0.16), 2))
    P.add("body", _tuft("ruff", (0, -0.62, Z + 0.12), 12, 0.36, M["silk"], rnd, (0, -0.5, 1), 1.3, 0.12))                 # gola de pelo de seda
    # ---------------- cabeça, olhos cegos de tinta, antenas plumosas ----------------
    P.add("head", mk.blob("head", 1.0, (0, -0.86, Z + 0.04), M["fungus_l"], (0.3, 0.28, 0.27), 2), _dome("mouth", (0, -1.1, Z - 0.1), (0.12, 0.08, 0.1), M["ink"], 1))
    for sx in (1, -1):
        P.add("head", mk.blob("eye%d" % sx, 1.0, (sx * 0.2, -0.98, Z + 0.1), M["ink"], (0.14, 0.13, 0.15), 2),
              _limb3("palp%d" % sx, [(sx * 0.1, -1.08, Z - 0.08), (sx * 0.14, -1.24, Z - 0.2), (sx * 0.08, -1.22, Z - 0.36)], [0.045, 0.035, 0.015], M["fungus"], 4))
    for bone, sx in (("ant_r", 1), ("ant_l", -1)):
        P.add(bone, _plume("ant", [(sx * 0.16, -0.98, Z + 0.24), (sx * 0.4, -1.32, Z + 0.52), (sx * 0.78, -1.5, Z + 0.6), (sx * 1.08, -1.46, Z + 0.46)], sx, M))
    # ---------------- abdômen em gomos ----------------
    for k, (y, rr) in enumerate(((0.72, 0.42), (1.08, 0.37), (1.4, 0.3), (1.66, 0.21), (1.84, 0.12))):
        z = Z - 0.06 - 0.02 * k
        P.add("tail", mk.blob("seg%d" % k, 1.0, (0, y, z), M["fungus" if k % 2 == 0 else "flesh"], (rr, 0.26, rr * 0.9), 2))
        if k < 4:
            ring = _hoop("segring%d" % k, (0, 0, 0), rr * 0.86, 0.03, M["chitin_d"], 10, 4)
            for v in ring.data.vertices:                                                     # aro deitado -> de pé em volta do abdômen
                v.co = V((v.co.x, y + 0.2 + v.co.z, z + v.co.y * 0.9))
            P.add("tail", ring)
    # ---------------- patas penduradas com os restos da casca da Crisálida ----------------
    for k, (x, y) in enumerate(((0.26, -0.5), (0.34, -0.1), (0.28, 0.3))):
        for sx in (1, -1):
            hip = V((sx * x, y, Z - 0.34))
            knee = hip + V((sx * 0.2, -0.06, -0.24))
            foot = knee + V((-sx * 0.06, -0.1 + 0.08 * k, -0.34))
            P.add("legs", _limb3("leg%d_%d" % (k, sx), [hip, knee, foot], [0.055, 0.045, 0.02], M["chitin_d"], 4))
            if (k + (sx > 0)) % 2 == 0:                                                      # caco de casca pendurado por um fio de seda
                P.add("legs", _flat(ck.blade("shard%d_%d" % (k, sx), foot + V((0, 0, 0.04)), foot + V((sx * 0.05, 0.06, -0.26)), 0.24, 0.04, M["chitin_l"], (1, 0.5 * sx, 0), 0.4)),
                      ck.tube("silk%d_%d" % (k, sx), knee, foot + V((sx * 0.03, 0.04, -0.1)), 0.014, 0.01, M["silk"], 4))
    P.add("legs", _dome("husk", (0, 0.36, Z - 0.78), (0.3, 0.36, 0.16), M["chitin"], 1), _dome("husk_in", (0, 0.36, Z - 0.74), (0.24, 0.3, 0.1), M["silk_d"], 1, False),
          ck.tube("husk_silk0", (0.2, 0.3, Z - 0.56), (0.12, 0.36, Z - 0.72), 0.016, 0.012, M["silk"], 4), ck.tube("husk_silk1", (-0.2, 0.3, Z - 0.56), (-0.12, 0.36, Z - 0.72), 0.016, 0.012, M["silk"], 4))
    # ---------------- quatro asas ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        P.add("wing_f" + sfx, _wing("fore", MOTH_BONES["wing_f" + sfx][0], MOTH_FORE, sx, M, MOTH_EYES["f"]))
        P.add("wing_b" + sfx, _wing("hind", V(MOTH_BONES["wing_b" + sfx][0]) + V((0, 0, -0.05)), MOTH_HIND, sx, M, MOTH_EYES["b"], 0.07))
    # ---------------- o pó (flocos soltos em volta, no root) ----------------
    for k in range(18):
        a, rr = rnd.uniform(0, math.tau), rnd.uniform(0.7, 2.0)
        z = rnd.uniform(0.45, 1.35) if rr > 1.0 else rnd.uniform(0.3, 0.6)
        q = rnd.uniform(0.03, 0.055)
        P.add("dust", _flat(mk.blob("fleck%d" % k, 1.0, (math.cos(a) * rr, math.sin(a) * rr, z), M["dust"], (q, q, q * 0.5), 1)))
    P.finish(arm, cid)
    _moth_clips(arm)
    _plant(arm, cid)
    return arm


def _moth_clips(arm):
    s, c = math.sin, math.cos

    def wings(seq):
        """seq = [(quadro, dianteiras sobem°, traseiras sobem°[, varre para trás°[, traseiras varrem°]])]."""
        d = {"wing_fr": [], "wing_fl": [], "wing_br": [], "wing_bl": []}
        for q in seq:
            sw = q[3] if len(q) > 3 else 0.0
            sb_ = q[4] if len(q) > 4 else sw * 0.4
            d["wing_fr"].append(K(q[0], (0, sw, q[1])))
            d["wing_fl"].append(K(q[0], (0, -sw, -q[1])))
            d["wing_br"].append(K(q[0], (0, sb_, q[2])))
            d["wing_bl"].append(K(q[0], (0, -sb_, -q[2])))
        return d

    def flap(n, step, a, mid=4.0, sweep=0.0, cycles=1):
        d = {}
        for nm, sd, lag, k in (("wing_fr", 1, 0.0, 1.0), ("wing_fl", -1, 0.0, 1.0), ("wing_br", 1, 0.7, 0.8), ("wing_bl", -1, 0.7, 0.8)):
            d[nm] = _lp(n, step, lambda ph, sd=sd, lag=lag, k=k: ((0, sd * sweep * (1.0 if k == 1.0 else 0.4), sd * (mid + a * k * s(ph * cycles - lag))), Z0, ONE))
        return d
    ants = lambda seq: {"ant_r": [K(f, (a, b, 0)) for f, a, b in seq], "ant_l": [K(f, (a, -b, 0)) for f, a, b in seq]}       # (quadro, frente°, abre°)
    core = lambda seq: [K(f, sc=(v, 1 + (v - 1) * 0.6, v)) for f, v in seq]
    dust = lambda seq: [K(q[0], (0, q[3] if len(q) > 3 else 0, 0), (0, q[2], 0), (q[1], q[4] if len(q) > 4 else 1, q[1])) for q in seq]              # (quadro, abre, sobe m[, gira°[, altura]])
    # idle: bater de asas lento, o corpo sobe quando as asas descem, o pó deriva
    _sclip(arm, "idle", 48, {
        "body": _lp(48, 2, lambda ph: ((2 * s(ph + 0.5), 0, 0), (0, -0.07 * s(ph - 0.5), 0), ONE)), **flap(48, 2, 16),
        "tail": _lp(48, 4, lambda ph: ((-5 * s(ph - 1.0), 0, 0), Z0, ONE)), "legs": _lp(48, 4, lambda ph: ((6 * s(ph - 1.4), 0, 0), Z0, ONE)),
        "head": _lp(48, 4, lambda ph: ((3 * s(ph), 4 * s(ph * 2), 0), Z0, ONE)),
        "ant_r": _lp(48, 4, lambda ph: ((6 * s(ph * 2), 5 * s(ph), 0), Z0, ONE)), "ant_l": _lp(48, 4, lambda ph: ((6 * s(ph * 2 + 0.8), -5 * s(ph), 0), Z0, ONE)),
        "core": _lp(48, 2, lambda ph: (Z0, Z0, (1 + 0.08 * s(ph * 2), 1 + 0.05 * s(ph * 2), 1 + 0.08 * s(ph * 2)))),
        "dust": _lp(48, 4, lambda ph: ((0, 10 * s(ph), 0), (0, 0.06 * s(ph * 2), 0), ONE))}, loop=True)
    # run: voo para a frente, o corpo deita, batidas curtas e rápidas, o abdômen fica para trás
    _sclip(arm, "run", 16, {
        "body": _lp(16, 1, lambda ph: ((12 + 2 * s(ph), 0, 0), (0, -0.09 * s(ph - 0.5), 0), ONE)), **flap(16, 1, 26, 6.0, 8.0),
        "tail": _lp(16, 2, lambda ph: ((-12 - 4 * s(ph - 1.0), 0, 0), Z0, ONE)), "legs": _lp(16, 2, lambda ph: ((22 + 6 * s(ph - 1.4), 0, 0), Z0, ONE)),
        "head": _lp(16, 2, lambda ph: ((-8, 0, 0), Z0, ONE)), "ant_r": _lp(16, 2, lambda ph: ((-16 + 5 * s(ph), 8, 0), Z0, ONE)), "ant_l": _lp(16, 2, lambda ph: ((-16 + 5 * s(ph), -8, 0), Z0, ONE)),
        "core": _lp(16, 2, lambda ph: (Z0, Z0, (1 + 0.08 * s(ph * 2),) * 3)), "dust": _lp(16, 2, lambda ph: ((0, 14 * s(ph), 0), (0, 0.05 * s(ph * 2), -0.2), ONE))}, loop=True)
    G = {}
    # patada (5): as asas sobem, o corpo mergulha e as patas da frente rasgam
    G["strike"] = ({"body": [K(3, (-10, 0, 0), (0, 0.12, -0.1)), K(5, (20, 0, 0), (0, -0.16, 0.28)), K(8, (16, 0, 0), (0, -0.12, 0.22)), K(14, Z0)],
                    "legs": [K(3, (24, 0, 0)), K(5, (-56, 0, 0)), K(8, (-40, 0, 0)), K(14, Z0)], "head": [K(3, (-10, 0, 0)), K(5, (12, 0, 0)), K(10, Z0)],
                    "tail": [K(3, (8, 0, 0)), K(5, (-14, 0, 0)), K(12, Z0)], "core": core([(3, 1.2), (5, 0.9), (10, 1.0)]),
                    **ants([(3, -14, 10), (5, 18, 0), (12, 0, 0)]), **wings([(3, 42, 34), (5, -12, -8), (8, -6, -4), (14, 4, 4)])}, 5, 16)
    # Rasante (atk_charge, 5): recua e sobe, mergulha rente ao chão com as asas varridas para trás
    G["lunge"] = ({"root": [K(3, Z0, (0, 0.16, -0.32)), K(5, Z0, (0, -0.3, 0.9)), K(8, Z0, (0, -0.29, 0.84)), K(13, Z0, (0, -0.1, 0.3)), K(18, Z0, (0, 0, 0.04))],
                   "body": [K(3, (-14, 0, 0)), K(5, (20, 0, 0)), K(8, (18, 0, 0)), K(13, (4, 0, 0)), K(18, Z0)],
                   "legs": [K(3, (10, 0, 0)), K(5, (16, 0, 0), (0, 0.16, 0), (1, 0.7, 1)), K(8, (14, 0, 0), (0, 0.16, 0), (1, 0.7, 1)), K(14, Z0)], "tail": [K(3, (10, 0, 0)), K(5, (-18, 0, 0)), K(8, (-16, 0, 0)), K(14, Z0)],
                   "head": [K(3, (-8, 0, 0)), K(5, (-14, 0, 0)), K(8, (-12, 0, 0)), K(14, Z0)], "core": core([(3, 1.3), (5, 0.9), (12, 1.0)]),
                   "dust": dust([(3, 1.0, -0.16), (5, 1.25, 0.3), (8, 1.2, 0.3), (13, 1.1, 0.1), (18, 1.0, 0.0)]),      # o pó é do root: compensa o mergulho
                   **ants([(3, -10, 8), (5, -40, 4), (8, -36, 4), (14, 0, 0)]), **wings([(3, 46, 36, -8), (5, 8, 4, 38), (8, 6, 4, 36), (13, 18, 14, 10), (18, 4, 4, 0)])}, 5, 20)
    # Bater de Asas (cast_ground, 10): as quatro asas sobem alto e descem de uma vez; o corpo sobe com o golpe, o pó salta
    G["ground"] = ({"body": [K(5, (-6, 0, 0), (0, -0.08, 0)), K(8, (-10, 0, 0), (0, -0.14, 0)), K(10, (6, 0, 0), (0, 0.3, 0)), K(13, (4, 0, 0), (0, 0.22, 0)), K(20, Z0)],
                    "legs": [K(8, (-12, 0, 0)), K(10, (16, 0, 0)), K(16, Z0)], "tail": [K(8, (10, 0, 0)), K(10, (-14, 0, 0)), K(16, Z0)],
                    "head": [K(8, (-10, 0, 0)), K(10, (8, 0, 0)), K(16, Z0)], "core": core([(5, 1.2), (8, 1.5), (10, 0.8), (16, 1.0)]),
                    "dust": dust([(5, 0.9, 0.0), (8, 0.8, 0.06), (10, 1.5, -0.2), (14, 1.7, -0.3), (19, 1.2, -0.1), (22, 1.0, 0.0)]),
                    **ants([(8, -20, 14), (10, 16, 0), (16, 0, 0)]), **wings([(5, 50, 40), (8, 64, 54), (10, -28, -22), (13, -20, -16), (20, 4, 4)])}, 10, 24)
    # sacode o pó (cast, 10): o corpo treme de lado a lado com as asas meio erguidas e o pó se abre e cai
    shake = ({"body": [K(4, (-6, 0, 0), (0, 0.06, 0)), K(6, (-6, 0, 12)), K(8, (-6, 0, -12)), K(10, (-4, 0, 12)), K(12, (-4, 0, -10)), K(14, (-2, 0, 6)), K(18, Z0)],
              "tail": [K(6, (0, 0, -10)), K(8, (0, 0, 10)), K(10, (0, 0, -10)), K(12, (0, 0, 8)), K(16, Z0)], "legs": [K(6, (0, 0, -12)), K(8, (0, 0, 12)), K(10, (0, 0, -12)), K(14, Z0)],
              "core": core([(4, 1.2), (10, 1.5), (16, 1.0)]), "dust": dust([(4, 1.0, 0.04), (8, 1.2, 0.08, 20), (10, 1.6, -0.1, 40), (14, 1.8, -0.36, 60), (19, 1.3, -0.2, 30), (24, 1.0, 0.0, 0)]),
              **ants([(4, -10, 10), (10, -16, 16), (16, 0, 0)]),
              **wings([(4, 30, 24), (6, 36, 20), (8, 26, 30), (10, 36, 20), (12, 26, 30), (14, 32, 24), (20, 4, 4)])}, 10, 26)
    # zumbido (7): empina, as asas tremem abertas no alto, a fenda acende
    G["shout"] = ({"body": [K(4, (-10, 0, 0), (0, 0.05, 0)), K(7, (-18, 0, 0), (0, 0.1, 0)), K(15, (-16, 0, 0), (0, 0.08, 0)), K(20, Z0)],
                   "legs": [K(7, (-20, 0, 0)), K(15, (-16, 0, 0)), K(20, Z0)], "tail": [K(7, (14, 0, 0)), K(15, (12, 0, 0)), K(20, Z0)],
                   "head": [K(7, (-12, 0, 0)), K(15, (-10, 0, 0)), K(20, Z0)], "core": core([(4, 0.9), (7, 1.5), (9, 1.3), (11, 1.5), (13, 1.3), (15, 1.5), (20, 1.05)]),
                   "dust": dust([(7, 1.2, 0.1), (15, 1.3, 0.14), (21, 1.0, 0.0)]),
                   **ants([(4, -10, 8), (7, -30, 24), (15, -28, 22), (20, 0, 0)]),
                   **wings([(4, 20, 16), (7, 34, 28), (8, 24, 20), (9, 34, 28), (10, 24, 20), (11, 34, 28), (12, 24, 20), (13, 34, 28), (14, 24, 20), (15, 32, 26), (20, 4, 4)])}, 7, 22)
    # giro (8): uma volta inteira no ar com as asas abertas como lâminas (acaba em -360° = a mesma pose)
    G["spin"] = ({"body": [K(4, (0, 40, -8)), K(6, (4, -70, 8)), K(8, (4, -170, 8)), K(10, (4, -270, 6)), K(13, (2, -340, 0)), K(16, (0, -360, 0)), K(22, (0, -360, 0))],
                  "legs": [K(4, (10, 0, 0)), K(8, (30, 0, 0)), K(14, Z0)], "tail": [K(4, (-6, 0, 0)), K(8, (-14, 0, 0)), K(14, Z0)], "core": core([(4, 1.2), (8, 0.9), (14, 1.0)]),
                  "dust": dust([(4, 1.0, 0.0, -20), (8, 1.4, 0.0, 90), (13, 1.2, 0.0, 30), (18, 1.0, 0.0, 0)]),
                  **wings([(4, 20, 16), (6, 8, 6, -6), (10, 8, 6, -6), (14, 14, 10), (20, 4, 4)])}, 8, 22)
    # guarda (6): as asas dianteiras fecham na frente como um biombo, o corpo recua
    G["brace"] = ({"body": [K(6, (-12, 0, 0), (0, 0, -0.12)), K(12, (-12, 0, 0), (0, 0, -0.12))], "legs": [K(6, (20, 0, 0)), K(12, (20, 0, 0))],
                   "core": core([(6, 0.7), (12, 0.7)]), **ants([(6, 20, -6), (12, 20, -6)]), **wings([(6, -18, 6, -44, 10), (12, -18, 6, -44, 10)])}, 6, 18)
    _families(arm, G, {"cast": shake})
    _sclip(arm, "dash", 12, {"root": [K(3, Z0, (0, -0.2, 0.3)), K(9, Z0, (0, -0.2, 0.3))], "body": [K(3, (18, 0, 0)), K(9, (18, 0, 0))], "legs": [K(3, (14, 0, 0), (0, 0.14, 0), (1, 0.7, 1)), K(9, (14, 0, 0), (0, 0.14, 0), (1, 0.7, 1))],
                             "tail": [K(3, (-16, 0, 0)), K(9, (-16, 0, 0))], **ants([(3, -36, 4), (9, -36, 4)]), **wings([(3, 8, 4, 36), (9, 8, 4, 36)])})
    _sclip(arm, "jump", 14, {"root": [K(3, Z0, (0, -0.1, 0)), K(7, Z0, (0, 0.6, 0)), K(11, Z0, (0, 0.1, 0))], "body": [K(3, (4, 0, 0)), K(7, (-8, 0, 0)), K(11, (4, 0, 0))],
                             "legs": [K(7, (14, 0, 0)), K(11, Z0)], **wings([(3, 50, 40), (5, -24, -18), (7, 30, 24), (9, -16, -12), (12, 6, 6)])})
    _sclip(arm, "hit", 10, {"body": [K(2, (-10, 0, 8), (0, -0.06, -0.14)), K(5, (4, 0, -4), (0, 0, -0.04)), K(8, Z0)], "legs": [K(2, (-20, 0, 0)), K(6, Z0)],
                            "tail": [K(2, (12, 0, 6)), K(6, Z0)], "core": core([(2, 0.7), (6, 1.0)]), "dust": dust([(2, 1.2, 0.0), (7, 1.0, 0.0)]),
                            **ants([(2, -24, 16), (6, 0, 0)]), **wings([(2, 36, 28), (5, -6, -4), (9, 4, 4)])})
    # die: bate as asas fora de ritmo, perde altura, pousa; as asas se fecham para trás sobre o corpo e o pó cai como neve parada
    _sclip(arm, "die", 34, {
        "body": [K(4, (-12, 0, 6), (0, 0.14, 0)), K(9, (8, 0, -8), (0, -0.3, 0)), K(13, (-4, 0, 6), (0, -0.2, 0)), K(19, (6, 0, -3), (0, -0.86, 0)), K(23, (2, 0, 0), (0, -1.0, 0)), K(26, (2, 0, 0), (0, -0.97, 0)),
                 K(29, (2, 0, 0), (0, -1.0, 0))],
        "legs": [K(4, (-16, 0, 0)), K(13, (10, 0, 0)), K(19, (8, 0, 0), (0, 0.06, 0), (1.05, 0.5, 1.05)), K(23, (0, 0, 0), (0, 0.12, 0), (1.15, 0.2, 1.15)), K(29, (0, 0, 0), (0, 0.12, 0), (1.15, 0.2, 1.15))],
        "tail": [K(4, (12, 0, 0)), K(13, (-8, 0, 0)), K(19, (4, 0, 0)), K(23, (-3, 0, 0)), K(29, (-3, 0, 0))],
        "head": [K(4, (-14, 0, 0)), K(13, (6, 0, 0)), K(23, (16, 0, 6)), K(29, (16, 0, 6))], "core": core([(4, 1.5), (9, 1.0), (13, 1.3), (19, 0.6), (25, 0.2), (30, 0.15)]),
        "dust": dust([(4, 1.2, 0.1), (13, 1.3, -0.1, 20), (19, 1.4, -0.4, 30, 0.6), (25, 1.5, -0.74, 36, 0.2), (30, 1.5, -0.84, 38, 0.04)]),
        **ants([(4, -24, 16), (13, 10, 6), (23, 40, -4), (29, 40, -4)]),
        **wings([(4, 52, 30), (7, -16, 20), (10, 40, -10), (13, 10, 30), (16, 34, 8), (19, 16, 10, 20, 6), (23, -4, -3, 52, 16), (26, -7, -5, 60, 18), (29, -8, -6, 62, 18)])})


BUILDERS = {
    "mob_thresher": thresher,
    "mob_cocoon_grandmother": cocoon_grandmother,
    "mob_hive_egg": hive_egg,
    "mob_brood_queen": brood_queen,
    "mob_grand_valve": grand_valve,
    "mob_nest_mother": nest_mother,
    "mob_hungry_choir": hungry_choir,
    "mob_choir_lobe": choir_lobe,
    "mob_choir_heart": choir_heart,
    "mob_synapse_pedestal": synapse_pedestal,
    "mob_synapse_pedestal_link": lambda: synapse_pedestal("mob_synapse_pedestal_link", "link"),
    "mob_synapse_pedestal_shell": lambda: synapse_pedestal("mob_synapse_pedestal_shell", "shell"),
    "mob_synapse_pedestal_hunger": lambda: synapse_pedestal("mob_synapse_pedestal_hunger", "hunger"),
    "mob_synapse_pedestal_echo": lambda: synapse_pedestal("mob_synapse_pedestal_echo", "echo"),
    "mob_comb_keeper": comb_keeper,
    "mob_choir_moth": choir_moth,
}
HUMANOIDS = set()                   # todos de peças rígidas (lp.export_glb)
