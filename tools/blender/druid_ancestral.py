"""Formas Ancestrais do Druida (ascensão 35, Ato II): form_ent.glb, form_alpha.glb e form_bird.glb.

Ent (Urso): árvore que anda — tronco largo, braços-galho, copa com galhada, coração de seiva aceso.
Lobo Alfa (Lobo): o lobo do druida maior e prateado, com juba, marca de lua na testa e olhos acesos.
Pássaro Arcano (Xamã): ave de luz — corpo pequeno, asas largas de penas em camadas, crista e cauda compridas, pontas acesas.
Mesmo rig dos monstros (build_monsters.MOB_BONES), então o jogo anima como as outras formas (FormModel) e os gestos têm
os mesmos nomes de druid_sets.FORM_CLIPS (maul, pounce, slam, roar, brace; impacto em EntityView.IMPACT_FRAME).
Armadura do conjunto: frm_<estilo>_<slot>_<osso>, pintada pela cor do item (materiais tint/tint2), como no Lobo/Urso.

Headless: blender -b --factory-startup --python <script que chama druid_ancestral.build(out_dir)>
"""
import math
import os
from mathutils import Vector

FORMS = ("ent", "alpha", "bird")
PREFIX = {"ent": "dru_b", "alpha": "dru_w", "bird": "dru_x"}      # conjuntos de cada build (druid_sets.DRU_SETS)


def _by_bone(ck, parts, tag):
    """Junta as partes do mesmo osso numa malha só (menos draw calls: cada boneco instancia o modelo inteiro)."""
    groups = {}
    for obj, bone in parts:
        groups.setdefault(bone, []).append(obj)
    return [(ck._join(objs, "%s_%s" % (tag, bone)), bone) for bone, objs in groups.items()]


# ---------------------------------------------------------------------------
# Ent
# ---------------------------------------------------------------------------
def ent(ck, lp, mk, bm, cid="form_ent"):
    V = Vector
    arm = lp.make_armature("rig_" + cid, mk.pivots(arm_r=(0.34, 0, 1.22), arm_l=(-0.34, 0, 1.22), head=(0, -0.1, 1.36),
                                                    leg_fr=(0.2, -0.16, 0.38), leg_fl=(-0.2, -0.16, 0.38), leg_br=(0.2, 0.16, 0.38), leg_bl=(-0.2, 0.16, 0.38)))
    bark = ck.mat("m_fent_bark", (0.42, 0.3, 0.2), 0.9)
    bark_d = ck.mat("m_fent_bark_d", (0.26, 0.18, 0.12), 0.9)
    moss = ck.mat("m_fent_moss", (0.38, 0.6, 0.28), 0.85)
    leaf = ck.mat("m_fent_leaf", (0.26, 0.5, 0.26), 0.8)
    leaf2 = ck.mat("m_fent_leaf2", (0.46, 0.74, 0.34), 0.8)
    glow = ck.mat("m_fent_glow", (0.6, 0.95, 0.3), 0.3, 1.1)
    pts = [((0, 0, 0.32), 0.44), ((0, 0.03, 0.9), 0.4), ((0, 0, 1.45), 0.31)]
    parts = [(mk.skin_body("trunk", pts, [(0, 1), (1, 2)], bark), "body")]
    # coração de seiva no peito (fenda acesa) e placas de casca
    parts.append((mk.blob("heart", 0.1, (0, -0.37, 0.98), glow, (0.7, 0.4, 1.3)), "body"))
    for i, (c, r) in enumerate([((0.22, -0.3, 1.0), 0.15), ((-0.22, -0.3, 1.0), 0.15), ((0.0, -0.36, 0.62), 0.17), ((0.1, 0.34, 0.95), 0.2), ((-0.28, 0.12, 0.55), 0.14)]):
        parts.append((mk.blob("plate%d" % i, r, c, bark_d if i < 3 else moss, (1.15, 0.45, 1.2)), "body"))
    # rosto: olhos acesos, sobrancelhas pesadas, boca talhada e barba de musgo
    for sx in (-1, 1):
        parts.append((mk.blob("eye%d" % sx, 0.065, (sx * 0.13, -0.34, 1.3), glow, (1, 0.5, 0.6)), "head"))
        parts.append((mk.blob("brow%d" % sx, 0.12, (sx * 0.14, -0.33, 1.4), bark_d, (1.3, 0.5, 0.4)), "head"))
    parts.append((mk.blob("mouth", 0.1, (0, -0.36, 1.12), bark_d, (1.5, 0.4, 0.5)), "head"))
    for k in range(5):
        x = (k - 2) * 0.07
        parts.append((mk.cone("beard%d" % k, (x, -0.36, 1.08), (x * 1.3, -0.4, 0.8 + abs(k - 2) * 0.06), 0.05, moss, 6), "head"))
    # raízes-pés: quatro raízes grossas com dedos
    for bone, sx, sy in (("leg_fr", 1, -1), ("leg_fl", -1, -1), ("leg_br", 1, 1), ("leg_bl", -1, 1)):
        top = V((sx * 0.2, sy * 0.16, 0.38))
        foot = V((sx * 0.62, sy * 0.52, 0.03))
        parts.append((ck.tube("root_" + bone, top, foot, 0.17, 0.07, bark_d, 8), bone))
        for k in (-1, 1):
            parts.append((ck.tube("toe_%s_%d" % (bone, k), foot, foot + V((sx * 0.16 - k * sy * 0.08, sy * 0.14 + k * sx * 0.08, -0.01)), 0.06, 0.015, bark_d, 6), bone))
    # braços-galho compridos com punho de nó, dedos-raiz e tufo de folhas no ombro
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        sh = V((sx * 0.34, 0, 1.22))
        el = V((sx * 0.8, -0.1, 0.95))
        hand = V((sx * 0.9, -0.28, 0.32))
        parts.append((ck.tube("branch%d" % sx, sh, el, 0.16, 0.11, bark, 8), bone))
        parts.append((ck.tube("forearm%d" % sx, el, hand, 0.11, 0.09, bark, 8), bone))
        parts.append((mk.blob("fist%d" % sx, 0.15, hand, bark_d, (1.0, 1.0, 1.1)), bone))
        for k in range(3):
            parts.append((ck.tube("finger%d_%d" % (sx, k), hand, hand + V((sx * 0.09 * (k - 1), -0.14, -0.22)), 0.05, 0.015, bark_d, 6), bone))
        parts.append((mk.blob("shoulder%d" % sx, 0.22, sh + V((sx * 0.06, 0, 0.12)), leaf2, (1.1, 1.0, 0.75)), bone))
        parts.append((mk.blob("mossarm%d" % sx, 0.13, el + V((0, 0, 0.1)), moss, (1.1, 0.8, 0.6)), bone))
    # copa em camadas + galhada que sai dela (lê de cima)
    for i, (c, r) in enumerate([((0, 0.06, 1.9), 0.6), ((-0.42, 0.1, 1.7), 0.4), ((0.44, 0.02, 1.72), 0.42), ((0.05, 0.4, 1.68), 0.38), ((0.0, -0.22, 1.78), 0.32), ((0.0, 0.05, 2.25), 0.34)]):
        parts.append((mk.blob("canopy%d" % i, r, c, leaf if i % 2 == 0 else leaf2, (1, 1, 0.8)), "head"))
    for sx in (-1, 1):
        root = V((sx * 0.2, 0.0, 2.0))
        mid = root + V((sx * 0.3, 0.02, 0.38))
        parts.append((ck.tube("horn_a%d" % sx, root, mid, 0.07, 0.05, bark_d, 6), "head"))
        parts.append((ck.tube("horn_b%d" % sx, mid, mid + V((sx * 0.2, 0.06, 0.3)), 0.05, 0.012, bark_d, 6), "head"))
        parts.append((ck.tube("horn_c%d" % sx, mid, mid + V((sx * -0.06, -0.1, 0.26)), 0.04, 0.01, bark_d, 6), "head"))
        parts.append((mk.blob("bud%d" % sx, 0.06, mid + V((sx * 0.2, 0.06, 0.32)), glow), "head"))
    mk.finish(arm, _by_bone(ck, parts, "ent"))
    bm.mob_actions(arm)
    return arm


def ent_armor(ck, lp, ds, arm, style, cfg, tint, tint2):
    """Peças do conjunto no Ent: coroa (cabeça), faixa e manto (corpo), braçadeiras (luvas) e anéis nas raízes (botas)."""
    V = Vector
    m = ds._mats(ck, cfg)
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, obj):
        groups.setdefault((slot, bone), []).append(obj)

    # coroa em volta da copa + galhada do conjunto
    for k in range(8):
        a = math.tau * k / 8
        c = V((math.cos(a) * 0.5, 0.06 + math.sin(a) * 0.5, 1.6))
        put("head", "head", ck.ball(P + "head_leaf_%d" % k, 0.13, c, tint if k % 2 == 0 else tint2, (1.0, 1.0, 0.55)))
    for o in ds._antlers(ck, P + "head_", V((-0.24, -0.1, 2.1)), V((0.24, -0.1, 2.1)), max(cfg["antlers"], 0.6) * 1.6, m["bone"]):
        put("head", "head", o)
    if cfg.get("glow"):
        put("head", "head", ck.ball(P + "head_gem", 0.07, V((0, -0.36, 1.5)), m["glow"]))
    # faixa na cintura + manto nos ombros
    put("body", "body", ck.tube(P + "body_sash", V((0, 0.01, 0.62)), V((0, 0.01, 0.78)), 0.47, 0.45, tint, 14))
    put("body", "body", ck.tube(P + "body_sash_rim", V((0, 0.01, 0.78)), V((0, 0.01, 0.82)), 0.47, 0.47, tint2, 14))
    for k in range(10):
        a = math.tau * k / 10
        mat = m["leaf"] if cfg["mantle"] == "leaves" else m["fur"]
        put("body", "body", ck.ball(P + "body_collar_%d" % k, 0.11, V((math.cos(a) * 0.34, math.sin(a) * 0.3, 1.36)), mat, (1, 1, 0.7)))
    if cfg["pauldron"] in ("skull", "bark"):
        put("body", "body", ck.ball(P + "body_trophy", 0.1, V((0, -0.42, 1.2)), m["bone"] if cfg["pauldron"] == "skull" else m["bark"], (1, 0.7, 1)))
    # braçadeiras nos antebraços
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        el = V((sx * 0.8, -0.1, 0.95))
        hand = V((sx * 0.9, -0.28, 0.32))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, el.lerp(hand, 0.35), el.lerp(hand, 0.7), 0.135, 0.125, tint, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim_%s" % bone, el.lerp(hand, 0.7), el.lerp(hand, 0.76), 0.14, 0.14, tint2, 10))
    # anéis nas raízes
    for bone, sx, sy in (("leg_fr", 1, -1), ("leg_fl", -1, -1), ("leg_br", 1, 1), ("leg_bl", -1, 1)):
        top = V((sx * 0.2, sy * 0.16, 0.38))
        foot = V((sx * 0.62, sy * 0.52, 0.03))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, top.lerp(foot, 0.35), top.lerp(foot, 0.6), 0.16, 0.13, tint, 10))
    for (slot, bone), objs in groups.items():
        obj = ck._join(objs, "frm_%s_%s_%s" % (style, slot, bone))
        ck._smooth(obj.data)
        lp.attach(obj, arm, bone)


# ---------------------------------------------------------------------------
# Lobo Alfa
# ---------------------------------------------------------------------------
def alpha(ck, lp, mk, cid="form_alpha"):
    """O lobo do druida (mob_kit.quadruped) prateado + juba de espinhos de pelo, marca de lua, olhos e garras acesos."""
    V = Vector
    arm = mk.quadruped(cid, (0.56, 0.6, 0.72), (0.24, 0.26, 0.38), (0.84, 0.87, 0.95), "wolf")
    hip = 0.45
    hc = V((0, -0.74, hip + 0.28))
    dark = ck.mat("m_falpha_mane", (0.26, 0.28, 0.4), 0.85)
    glow = ck.mat("m_falpha_glow", (0.35, 0.75, 1.0), 0.3, 1.2)
    parts = []
    # juba: três fileiras de tufos do pescoço até o meio do dorso
    for i in range(7):
        y = -0.58 + i * 0.13
        h = 0.2 - abs(i - 2) * 0.02
        for sx in (-0.09, 0.0, 0.09):
            root = V((sx, y, hip + 0.3 - abs(sx) * 0.5))
            parts.append((mk.cone("mane_%d_%d" % (i, int(sx * 100)), root, root + V((sx * 0.8, 0.09, h)), 0.06, dark, 6), "body"))
    # gola de pelo no peito
    for k in range(7):
        a = math.pi * (k / 6.0)
        parts.append((mk.blob("ruff%d" % k, 0.08, V((math.cos(a) * 0.2, -0.46, hip + 0.1 - math.sin(a) * 0.14)), dark, (1, 0.8, 1.2)), "body"))
    # marca de lua na testa + olhos acesos
    parts.append((mk.blob("moon", 0.05, hc + V((0, -0.13, 0.13)), glow, (1.3, 0.5, 0.8)), "head"))
    for sx in (-1, 1):
        parts.append((mk.blob("glare%d" % sx, 0.03, hc + V((sx * 0.085, -0.17, 0.05)), glow, (1.2, 0.5, 0.8)), "head"))
        parts.append((mk.cone("crest%d" % sx, hc + V((sx * 0.12, 0.04, 0.12)), hc + V((sx * 0.2, 0.16, 0.3)), 0.05, dark, 6), "head"))
    # garras acesas
    for bone, sx, sy in (("leg_fr", 1, -1), ("leg_fl", -1, -1), ("leg_br", 1, 1), ("leg_bl", -1, 1)):
        foot = V((sx * 0.19, sy * 0.38, 0.05))
        for k in (-1, 0, 1):
            parts.append((mk.cone("claw_%s_%d" % (bone, k), foot + V((k * 0.035, -0.05, 0.0)), foot + V((k * 0.05, -0.14, -0.03)), 0.022, glow, 5), bone))
    # ponta da cauda
    parts.append((mk.blob("tailtip", 0.07, V((0, 0.92, hip + 0.22)), glow, (0.8, 1.3, 0.8)), "tail"))
    mk.finish(arm, _by_bone(ck, parts, "alpha"))
    return arm


# ---------------------------------------------------------------------------
# Pássaro Arcano
# ---------------------------------------------------------------------------
BIRD_Z = 1.0          # altura do corpo no modelo (o jogo ainda sobe o boneco: Balance.ANC_BIRD_LIFT)


def bird(ck, lp, mk, bm, cid="form_bird"):
    V = Vector
    z = BIRD_Z
    bones = mk.pivots(arm_r=(0.16, 0.0, z + 0.1), arm_l=(-0.16, 0.0, z + 0.1), head=(0, -0.2, z + 0.16),
                      leg_fr=(0.09, 0.02, z - 0.16), leg_fl=(-0.09, 0.02, z - 0.16))
    bones["tail"] = ((0, 0.26, z - 0.02), (0, 0.6, z - 0.06), "body")
    arm = lp.make_armature("rig_" + cid, bones)
    plume = ck.mat("m_fbird_plume", (0.34, 0.5, 0.92), 0.6)
    plume_d = ck.mat("m_fbird_dark", (0.2, 0.26, 0.62), 0.6)
    plume_l = ck.mat("m_fbird_light", (0.8, 0.9, 1.0), 0.5)
    gold = ck.mat("m_fbird_gold", (0.98, 0.8, 0.36), 0.4)
    glow = ck.mat("m_fbird_glow", (0.45, 0.85, 1.0), 0.3, 1.2)
    m_eye, m_white = mk.base_mats()
    parts = [(mk.blob("body", 0.24, (0, 0.02, z), plume, (0.9, 1.25, 0.95)), "body"),
             (mk.blob("chest", 0.19, (0, -0.1, z - 0.04), plume_l, (0.85, 1.0, 0.9)), "body"),
             (mk.blob("head", 0.17, (0, -0.3, z + 0.24), plume, (0.95, 1.0, 0.95)), "head"),
             (mk.blob("cheek", 0.12, (0, -0.36, z + 0.2), plume_l, (1.05, 0.8, 0.8)), "head"),
             (mk.cone("beak", (0, -0.43, z + 0.22), (0, -0.62, z + 0.16), 0.06, gold, 6), "head")]
    parts += [(o, "head") for o in mk.eyes("fbird", [(-0.09, -0.41, z + 0.29), (0.09, -0.41, z + 0.29)], 0.04, m_eye, m_white)]
    # crista: três penas compridas para trás, ponta acesa
    for k in (-1, 0, 1):
        root = V((k * 0.05, -0.26, z + 0.38))
        tip = root + V((k * 0.12, 0.3, 0.26 - abs(k) * 0.06))
        parts.append((ck.blade("crest%d" % k, root, tip, 0.09, 0.02, plume_d if k else gold, (1, 0, 0), 0.4), "head"))
        parts.append((mk.blob("crest_tip%d" % k, 0.035, tip, glow), "head"))
    # asas: osso do braço na raiz; três camadas de penas (cobertura, médias, rêmiges) abrindo para o lado, pontas acesas
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        root = V((sx * 0.16, 0.0, z + 0.1))
        parts.append((mk.blob("wing_sh%d" % sx, 0.1, root + V((sx * 0.06, 0, 0.0)), plume, (1.3, 1.0, 0.8)), bone))
        for i in range(6):                          # rêmiges: leque da frente para trás
            t = i / 5.0
            tip = root + V((sx * (1.15 - 0.5 * t), 0.1 + 0.5 * t, 0.12 - 0.1 * t))
            parts.append((ck.blade("wing_p%d_%d" % (sx, i), root + V((sx * 0.1, 0.03 * i, 0)), tip, 0.2, 0.02, plume_d if i % 2 == 0 else plume, (0, 1, 0), 0.5), bone))
            if i < 4:
                parts.append((mk.blob("wing_tip%d_%d" % (sx, i), 0.035, tip, glow, (1.2, 1.2, 0.6)), bone))
        for i in range(4):                          # cobertura clara por cima
            t = i / 3.0
            tip = root + V((sx * (0.62 - 0.2 * t), 0.04 + 0.3 * t, 0.15))
            parts.append((ck.blade("wing_c%d_%d" % (sx, i), root + V((sx * 0.06, 0.02 * i, 0.03)), tip, 0.17, 0.02, plume_l, (0, 1, 0), 0.5), bone))
        parts.append((ck.tube("wing_b%d" % sx, root, root + V((sx * 0.62, 0.0, 0.16)), 0.045, 0.02, plume, 6), bone))
    # cauda: leque de penas compridas com "olho" aceso (osso próprio: ondula)
    for k in range(-2, 3):
        root = V((k * 0.04, 0.26, z - 0.02))
        tip = V((k * 0.2, 0.95 - abs(k) * 0.1, z - 0.22 + abs(k) * 0.03))
        parts.append((ck.blade("tail%d" % k, root, tip, 0.13, 0.02, plume_d if k % 2 else plume, (1, 0, 0), 0.6), "tail"))
        parts.append((mk.blob("tail_eye%d" % k, 0.04, root.lerp(tip, 0.82), glow if k % 2 == 0 else gold, (1.2, 1.2, 0.5)), "tail"))
    # garras recolhidas
    for sx, bone in ((1, "leg_fr"), (-1, "leg_fl")):
        hipp = V((sx * 0.09, 0.02, z - 0.16))
        foot = hipp + V((0, -0.06, -0.2))
        parts.append((ck.tube("leg%d" % sx, hipp, foot, 0.035, 0.025, gold, 6), bone))
        for k in (-1, 0, 1):
            parts.append((mk.cone("talon%d_%d" % (sx, k), foot, foot + V((k * 0.05, -0.09, -0.05)), 0.02, gold, 5), bone))
    mk.finish(arm, _by_bone(ck, parts, "bird"))
    bm.mob_actions(arm, floating=True)
    return arm


def bird_armor(ck, lp, ds, arm, style, cfg, tint, tint2):
    """Peças do conjunto no Pássaro: diadema (cabeça), peitoral e colar de penas (corpo), faixas nas asas (luvas) e anilhas (botas)."""
    V = Vector
    z = BIRD_Z
    m = ds._mats(ck, cfg)
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, obj):
        groups.setdefault((slot, bone), []).append(obj)

    put("head", "head", ck.tube(P + "head_band", V((0, -0.3, z + 0.33)), V((0, -0.3, z + 0.37)), 0.15, 0.13, tint2, 12))
    put("head", "head", ck.ball(P + "head_cap", 0.12, V((0, -0.27, z + 0.36)), tint, (1.0, 1.0, 0.5)))
    for o in ds._antlers(ck, P + "head_", V((-0.08, -0.26, z + 0.38)), V((0.08, -0.26, z + 0.38)), cfg["antlers"] * 0.8, m["bone"]):
        put("head", "head", o)
    if cfg.get("glow"):
        put("head", "head", ck.ball(P + "head_gem", 0.035, V((0, -0.43, z + 0.34)), m["glow"]))
    put("body", "body", ck.ball(P + "body_plate", 0.17, V((0, -0.14, z - 0.05)), tint, (0.9, 0.8, 0.9)))
    for k in range(8):
        a = math.tau * k / 8
        mat = m["leaf"] if cfg["mantle"] == "leaves" else m["fur"]
        put("body", "body", ck.ball(P + "body_collar_%d" % k, 0.06, V((math.cos(a) * 0.16, -0.2 + math.sin(a) * 0.05, z + 0.1 + math.sin(a) * 0.12)), mat, (1, 0.8, 1)))
    put("body", "body", ck.tube(P + "body_rim", V((0, -0.02, z - 0.2)), V((0, 0.16, z - 0.2)), 0.2, 0.18, tint2, 12))
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        root = V((sx * 0.16, 0.0, z + 0.1))
        a, b = root + V((sx * 0.22, 0.0, 0.06)), root + V((sx * 0.4, 0.0, 0.11))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, a, b, 0.07, 0.06, tint, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim_%s" % bone, b, b + (b - a) * 0.2, 0.065, 0.065, tint2, 10))
    for sx, bone in ((1, "leg_fr"), (-1, "leg_fl")):
        hipp = V((sx * 0.09, 0.02, z - 0.16))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, hipp + V((0, -0.02, -0.07)), hipp + V((0, -0.035, -0.13)), 0.05, 0.05, tint, 8))
    for (slot, bone), objs in groups.items():
        obj = ck._join(objs, "frm_%s_%s_%s" % (style, slot, bone))
        ck._smooth(obj.data)
        lp.attach(obj, arm, bone)


# ---------------------------------------------------------------------------
# Ato II (druid_sets.ACT2_SETS): UMA armadura por forma ancestral, a do visual do Ato II da build. Cor (tint), destaque
# (tint2) e brilho (tint_glow) vêm do nível no jogo (FormModel). Ficam FORA da conta de chão (skip nas passadas): os
# clipes e os contatos medidos (production/qa/attack-arcs-wave6-spec.md D/E) ficam iguais aos de antes.
# ---------------------------------------------------------------------------
ACT2_STYLE = {"ent": "dru_b35", "alpha": "dru_w35", "bird": "dru_x35"}


def _attach2(ck, lp, arm, style, groups):
    import bmesh
    for (slot, bone), objs in groups.items():
        for o in objs:                   # normais para fora (o toon corta a face de trás)
            b = bmesh.new()
            b.from_mesh(o.data)
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            b.to_mesh(o.data)
            b.free()
        obj = ck._join(objs, "frm_%s_%s_%s" % (style, slot, bone))
        ck._smooth(obj.data)
        lp.attach(obj, arm, bone)


def ent_armor2(ck, lp, ds, arm, style, tint, tint2):
    """Montanha Viva no Ent: coroa de lajes de pedra com cristais acesos e crista de musgo (cabeça), cinturão de pedra,
    gola de rochas e casco de lajes nas costas (corpo), braçadeiras de pedra com laje e cristal no ombro (luvas), anéis de
    pedra nas raízes (botas)."""
    V = Vector
    m = ds._a2_mats(ck)
    rock, glow = m["rock"], m["glow"]
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, obj):
        groups.setdefault((slot, bone), []).append(obj)

    for k in range(8):                   # coroa de lajes em volta da copa
        a = math.tau * (k + 0.5) / 8
        c = V((math.cos(a) * 0.68, 0.06 + math.sin(a) * 0.64, 1.5 + 0.06 * (k % 2)))
        wide = abs(math.sin(a)) > 0.7
        put("head", "head", ck.box(P + "head_slab_%d" % k, (0.34, 0.16, 0.24) if wide else (0.16, 0.34, 0.24), c, tint if k % 2 == 0 else rock, 0.035))
    for k, (x, y, h) in enumerate(((0.0, -0.3, 0.6), (-0.34, -0.1, 0.46), (0.34, -0.1, 0.46))):     # cristais na frente da copa
        root = V((x, y, 2.02 - abs(x) * 0.5))
        put("head", "head", ck.blade(P + "head_crystal_%d" % k, root, root + V((x * 0.5, -0.1, h)), 0.3, 0.22, glow, (1, 0, 0), 0.4))
    for k in range(4):                   # crista de musgo por cima da copa
        put("head", "head", ck.ball(P + "head_moss_%d" % k, 0.15, V((0, -0.12 + k * 0.2, 2.5 - k * 0.07)), tint2, (1.3, 1.0, 0.6)))
    # cinturão de pedra + gola de rochas + casco nas costas
    put("body", "body", ck.tube(P + "body_belt", V((0, 0.01, 0.6)), V((0, 0.01, 0.8)), 0.48, 0.46, tint, 14))
    put("body", "body", ck.tube(P + "body_belt_rim", V((0, 0.01, 0.8)), V((0, 0.01, 0.84)), 0.48, 0.48, tint2, 14))
    put("body", "body", ck.box(P + "body_buckle", (0.2, 0.08, 0.2), V((0, -0.47, 0.7)), rock, 0.03))
    put("body", "body", ck.ball(P + "body_buckle_gem", 0.06, V((0, -0.52, 0.7)), glow))
    for k in range(10):
        a = math.tau * k / 10
        put("body", "body", ck.ball(P + "body_collar_%d" % k, 0.12, V((math.cos(a) * 0.35, math.sin(a) * 0.31, 1.37)), tint2 if k in (3, 7) else rock, (1, 1, 0.75)))
    for k in range(3):                   # casco: lajes em duas fileiras, cristal e musgo na espinha
        z = 0.95 + k * 0.17
        for sx in (-1, 1):
            put("body", "body", ck.box(P + "body_shell_%d_%d" % (k, sx), (0.26, 0.1, 0.2), V((sx * 0.15, 0.42 - abs(k - 1) * 0.04, z)), rock if k != 1 else tint, 0.03))
        root = V((0, 0.44 - abs(k - 1) * 0.04, z))
        put("body", "body", ck.blade(P + "body_crystal_%d" % k, root, root + V((0.03 * (k - 1), 0.26 - abs(k - 1) * 0.05, 0.14)), 0.15, 0.11, glow, (1, 0, 0), 0.4))
    put("body", "body", ck.ball(P + "body_moss", 0.12, V((0.06, 0.44, 0.86)), tint2, (1.6, 0.6, 0.8)))
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):          # braçadeira no antebraço + laje e cristal no ombro
        sh = V((sx * 0.34, 0, 1.22))
        el = V((sx * 0.8, -0.1, 0.95))
        hand = V((sx * 0.9, -0.28, 0.32))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, el.lerp(hand, 0.3), el.lerp(hand, 0.72), 0.145, 0.135, tint, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim_%s" % bone, el.lerp(hand, 0.72), el.lerp(hand, 0.78), 0.15, 0.15, tint2, 10))
        top = sh + V((sx * 0.1, 0, 0.3))
        put("gloves", bone, ck.box(P + "gloves_slab_%s" % bone, (0.34, 0.36, 0.1), top, rock, 0.035))
        put("gloves", bone, ck.box(P + "gloves_slab2_%s" % bone, (0.24, 0.28, 0.08), top + V((sx * 0.04, 0, 0.08)), tint, 0.03))
        put("gloves", bone, ck.blade(P + "gloves_crystal_%s" % bone, top + V((sx * 0.06, 0, 0.08)), top + V((sx * 0.24, 0.04, 0.4)), 0.15, 0.12, glow, (0, 1, 0), 0.4))
    for bone, sx, sy in (("leg_fr", 1, -1), ("leg_fl", -1, -1), ("leg_br", 1, 1), ("leg_bl", -1, 1)):
        top = V((sx * 0.2, sy * 0.16, 0.38))
        foot = V((sx * 0.62, sy * 0.52, 0.03))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, top.lerp(foot, 0.3), top.lerp(foot, 0.55), 0.165, 0.14, tint, 10))
        put("boots", bone, ck.tube(P + "boots_rim_%s" % bone, top.lerp(foot, 0.27), top.lerp(foot, 0.3), 0.175, 0.175, tint2, 10))
    _attach2(ck, lp, arm, style, groups)


def bird_armor2(ck, lp, ds, arm, style, tint, tint2):
    """Xamã da Estepe no Pássaro: casquete de crânio de carneiro com chifres enrolados e cocar de penas (cabeça), peitoral
    com colar de dentes, conta acesa e a trilha do cocar pelo dorso (corpo), faixas com penas e talismã nas asas (luvas),
    anilhas (botas)."""
    V = Vector
    z = BIRD_Z
    m = ds._a2_mats(ck)
    bone_m, glow = m["bone"], m["glow"]
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, obj):
        groups.setdefault((slot, bone), []).append(obj)

    hc = V((0, -0.3, z + 0.24))
    put("head", "head", ck.ball(P + "head_skull", 0.15, hc + V((0, 0.03, 0.125)), bone_m, (1.0, 1.0, 0.45)))
    put("head", "head", ck.tube(P + "head_band", hc + V((0, 0.02, 0.105)), hc + V((0, 0.02, 0.14)), 0.152, 0.138, tint, 12))
    put("head", "head", ck.ball(P + "head_gem", 0.04, hc + V((0, -0.12, 0.15)), glow))
    for sx in (-1, 1):
        for o in ds._ram_horn(ck, P + "head_horn%d" % sx, hc + V((sx * 0.12, 0.02, 0.06)), sx, 0.085, 0.036, bone_m, 1.4, 7):
            put("head", "head", o)
    for k in range(7):                   # cocar: leque de penas de orelha a orelha, pontas claras
        a = math.pi * (k / 6.0)
        dv = V((math.cos(a), 0.35, math.sin(a) * 0.9 + 0.25)).normalized()
        root = hc + V((math.cos(a) * 0.13, 0.08, 0.1 + math.sin(a) * 0.05))
        tip = root + dv * (0.2 + 0.08 * math.sin(a))
        put("head", "head", ck.blade(P + "head_feather_%d" % k, root, tip, 0.075, 0.016, tint2, (dv.z, 0, -dv.x) if abs(dv.x) > 0.05 else (1, 0, 0), 0.5))
        put("head", "head", ck.ball(P + "head_tip_%d" % k, 0.022, tip, bone_m))
    put("body", "body", ck.ball(P + "body_plate", 0.175, V((0, -0.13, z - 0.05)), tint, (0.92, 0.8, 0.92)))
    put("body", "body", ck.ball(P + "body_sun", 0.04, V((0, -0.27, z - 0.03)), glow))
    put("body", "body", ck.tube(P + "body_rim", V((0, 0.02, z - 0.02)), V((0, 0.14, z - 0.02)), 0.235, 0.23, tint, 12))
    for k in range(7):                   # colar de dentes
        a = math.pi * (0.1 + 0.8 * k / 6.0)
        p = V((math.cos(a) * 0.15, -0.2 - math.sin(a) * 0.03, z + 0.07 - math.sin(a) * 0.1))
        put("body", "body", ck.tube(P + "body_tooth_%d" % k, p, p + V((0, -0.02, -0.07)), 0.018, 0.003, bone_m, 5))
    for k in range(4):                   # trilha do cocar pelo dorso
        root = V((0, -0.08 + k * 0.1, z + 0.2 - k * 0.02))
        tip = root + V((0.03 * (k % 2 * 2 - 1), 0.17, 0.09))
        put("body", "body", ck.blade(P + "body_trail_%d" % k, root, tip, 0.085, 0.016, tint2, (1, 0, 0), 0.5))
        put("body", "body", ck.ball(P + "body_trail_tip_%d" % k, 0.022, tip, bone_m))
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        root = V((sx * 0.16, 0.0, z + 0.1))
        a, b = root + V((sx * 0.2, 0.0, 0.055)), root + V((sx * 0.38, 0.0, 0.105))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, a, b, 0.072, 0.062, tint, 10))
        for k in range(3):               # penas e talismã pendurados na faixa
            p = a.lerp(b, 0.2 + 0.3 * k) + V((0, 0.03, 0.05))
            put("gloves", bone, ck.blade(P + "gloves_feather%d_%s" % (k, bone), p, p + V((sx * 0.03, 0.2, 0.05)), 0.065, 0.014, tint2, (1, 0, 0), 0.5))
        put("gloves", bone, ck.ball(P + "gloves_bone_%s" % bone, 0.035, b + V((0, -0.03, 0.05)), bone_m, (1.0, 1.0, 0.8)))
    for sx, bone in ((1, "leg_fr"), (-1, "leg_fl")):
        hipp = V((sx * 0.09, 0.02, z - 0.16))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, hipp + V((0, -0.02, -0.07)), hipp + V((0, -0.035, -0.13)), 0.052, 0.052, tint, 8))
        put("boots", bone, ck.ball(P + "boots_bead_%s" % bone, 0.022, hipp + V((sx * 0.05, -0.03, -0.1)), tint2))
    _attach2(ck, lp, arm, style, groups)


# ---------------------------------------------------------------------------
# Ato III, nível 50 (druid_sets.ACT3_SETS, onda 4): a armadura do conjunto 50 da build em cada forma ancestral, no tema de
# Lumeria (lumeria_kit). Postas DEPOIS dos clipes e da conta de chão (build): nenhuma chave de animação muda.
#   Ent (dru_b50, Guarda da Colheita Mascarada): máscara de urso em porcelana sobre o rosto do tronco (a barba de musgo sai
#       por baixo), coroa de folhas de ouro e porcelana em volta da copa, lanternas-cabaça penduradas na galhada e na faixa
#       de seda da cintura, lajes de casca envernizada com aro de ouro nos braços e nas costas, fitas verde-musgo (tint2).
#   Lobo Alfa (dru_w50): a mesma do lobo (druid_sets.form_armor3), desde a onda 1.
#   Pássaro (dru_x50, Céu de Lanternas): chapéu de abas largas de seda (tint2) com lanternas de papel na aba e crescente no
#       alto (a crista sai por trás da copa como penacho), broche de lua, manto estrelado no dorso, lanterna de papel
#       pendurada em cada asa, fitas de seda. O Xamã não usa lobo/urso: dru_x50 só existe aqui.
# ---------------------------------------------------------------------------
ACT3_STYLE = {"ent": "dru_b50", "alpha": "dru_w50", "bird": "dru_x50"}


def _lum(ck, tint, tint2):
    import lumeria_kit as lk
    return lk, lk.lum_mats(ck, {"tint": tint, "tint2": tint2, "dark": ck.mat("m_set_dark", (0.2, 0.16, 0.3), 0.5),
                                "metal": ck.mat("m_metal", ck.METAL, 0.35), "leather": ck.mat("m_leather", ck.LEATHER, 0.8)})


def ent_armor3(ck, lp, ds, arm, style, tint, tint2):
    """Guarda da Colheita Mascarada no Ent (frm_<estilo>_<slot>_<osso>; mesmos slots/ossos de ent_armor2)."""
    V = Vector
    lk, M = _lum(ck, tint, tint2)
    gold, porc, glow = M["gold"], M["porc"], M["glow"]
    bark = ds._lum_bark(ck)
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, objs):
        groups.setdefault((slot, bone), []).extend(objs if isinstance(objs, list) else [objs])

    # cabeça: máscara de urso no rosto, coroa da colheita em volta da copa, cabaças na galhada, laço atrás
    put("head", "head", lk.mask(ck, P + "head_mask", V((0, -0.47, 1.3)), 0.3, M, facing=(0, -0.94, 0.34), kind="bear", tears=(1,), wide=1.2, tear_len=0.3))
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        dv = V((math.cos(a), math.sin(a), 0))
        root = V((dv.x * 0.74, 0.06 + dv.y * 0.6, 1.5))          # franja por baixo da copa, abrindo para fora
        put("head", "head", ck.blade(P + "head_leaf%d" % k, root, root + dv * 0.36 + V((0, 0, 0.2)), 0.4, 0.06, gold if k % 2 == 0 else porc, (-dv.y, dv.x, 0), 0.45))
    for sx in (-1, 1):
        tip = V((sx * 0.7, 0.08, 2.68))
        put("head", "head", lk.gourd(ck, P + "head_gourd%d" % sx, tip + V((sx * 0.03, 0, -0.3)), 0.13, M, hang=tip))
        p0 = V((sx * 0.14, 0.6, 1.72))
        put("head", "head", lk.silk(ck, P + "head_tail%d" % sx, p0, p0 + V((sx * 0.26, 0.34, -0.66)), (1, 0, 0), 0.2, 0.3, tint2, (0, 0.08, 0), 3, 0.03))
    put("head", "head", ck.ball(P + "head_knot", 0.13, V((0, 0.62, 1.72)), tint2, (1.5, 0.6, 0.8)))
    # corpo: faixa de seda com aros de ouro e cabaças, gola de seda com contas, lajes de casca nas costas, pano na frente
    put("body", "body", ck.tube(P + "body_sash", V((0, 0.01, 0.6)), V((0, 0.01, 0.8)), 0.48, 0.46, tint2, 14))
    put("body", "body", ck.tube(P + "body_sash_top", V((0, 0.01, 0.8)), V((0, 0.01, 0.84)), 0.48, 0.48, gold, 14))
    put("body", "body", ck.tube(P + "body_sash_low", V((0, 0.01, 0.57)), V((0, 0.01, 0.61)), 0.5, 0.5, gold, 14))
    # Cabaças presas NA faixa (não penduradas abaixo dela) e pano curto: o tronco tomba para a frente no slam e o que pendia
    # abaixo da faixa descia 0,15 m no chão (_check_form_leg_twist mede todas as malhas, armadura também).
    for k, deg in enumerate((-152, -118, -62, -28)):          # cabaças na cintura, pela frente
        a = math.radians(deg)
        put("body", "body", lk.gourd(ck, P + "body_gourd%d" % k, V((math.cos(a) * 0.53, math.sin(a) * 0.53, 0.7)), 0.085 if k in (0, 3) else 0.072, M,
                                     hang=V((math.cos(a) * 0.48, math.sin(a) * 0.48, 0.84))))
    put("body", "body", lk.silk(ck, P + "body_loin", V((0, -0.49, 0.62)), V((0, -0.52, 0.5)), (1, 0, 0), 0.2, 0.24, tint, (0, -0.01, 0), 2, 0.03))
    for k in range(10):
        a = math.tau * k / 10
        put("body", "body", ck.ball(P + "body_collar_%d" % k, 0.12, V((math.cos(a) * 0.35, math.sin(a) * 0.31, 1.37)), tint2, (1, 1, 0.75)))
        put("body", "body", ck.ball(P + "body_bead_%d" % k, 0.045, V((math.cos(a + 0.31) * 0.43, math.sin(a + 0.31) * 0.39, 1.36)), gold))
    for k in range(3):                   # costas: três lajes de casca envernizada sobrepostas, aro de ouro
        pc = V((0, 0.43 - abs(k - 1) * 0.03, 0.92 + k * 0.19))
        put("body", "body", ck.ball(P + "body_bark%d" % k, 1.0, pc, bark, (0.31 - k * 0.02, 0.075, 0.14)))
        put("body", "body", ck.ball(P + "body_bark_rim%d" % k, 1.0, pc + V((0, -0.022, 0)), gold, (0.33 - k * 0.02, 0.055, 0.158)))
    put("body", "body", ck.ball(P + "body_dish", 0.1, V((0, 0.5, 1.12)), porc, (1.0, 0.32, 1.1)))
    put("body", "body", ck.ball(P + "body_dish_tear", 0.035, V((0, 0.535, 1.12)), glow, (0.7, 0.5, 1.9)))
    # braços: lajes de casca do ombro ao cotovelo, braçadeira de casca com aro de ouro e lágrima, cabaça (esq.) / folhas (dir.), fitas
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        sh = V((sx * 0.34, 0, 1.22))
        el = V((sx * 0.8, -0.1, 0.95))
        hand = V((sx * 0.9, -0.28, 0.32))
        for k in range(3):
            pc = sh.lerp(el, 0.3 + k * 0.3) + V((sx * 0.03, 0, 0.19))
            put("gloves", bone, ck.ball(P + "gloves_bark%d_%s" % (k, bone), 1.0, pc, bark, (0.19 - k * 0.012, 0.24 - k * 0.02, 0.075)))
            put("gloves", bone, ck.ball(P + "gloves_bark_rim%d_%s" % (k, bone), 1.0, pc + V((0, 0, -0.024)), gold, (0.205 - k * 0.012, 0.256 - k * 0.02, 0.055)))
        top = el + V((sx * 0.06, 0, 0.27))
        if bone == "arm_l":
            put("gloves", bone, lk.gourd(ck, P + "gloves_gourd_%s" % bone, top + V((0, 0, 0.12)), 0.14, M))
        else:
            for k in range(3):
                put("gloves", bone, ck.blade(P + "gloves_leaf%d_%s" % (k, bone), top + V((0, (k - 1) * 0.08, -0.04)), top + V((sx * 0.16, (k - 1) * 0.2, 0.26)), 0.16, 0.035, gold, (0, 1, 0), 0.45))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, el.lerp(hand, 0.3), el.lerp(hand, 0.72), 0.145, 0.135, bark, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim_%s" % bone, el.lerp(hand, 0.72), el.lerp(hand, 0.78), 0.152, 0.152, gold, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim2_%s" % bone, el.lerp(hand, 0.25), el.lerp(hand, 0.31), 0.156, 0.156, gold, 10))
        put("gloves", bone, ck.ball(P + "gloves_tear_%s" % bone, 0.04, el.lerp(hand, 0.5) + V((sx * 0.14, 0, 0)), glow, (0.6, 1.0, 1.7)))
        for i, sy in enumerate((-1, 1)):
            p0 = el + V((sx * 0.1, sy * 0.1, -0.02))
            put("gloves", bone, lk.silk(ck, P + "gloves_ribbon%d_%s" % (i, bone), p0, p0 + V((sx * 0.14, sy * 0.08 + 0.06, -0.46 - i * 0.08)), (1, sy * 0.7, 0), 0.13, 0.18, tint2, (sx * 0.06, 0, 0), 3, 0.025))
    for bone, sx, sy in (("leg_fr", 1, -1), ("leg_fl", -1, -1), ("leg_br", 1, 1), ("leg_bl", -1, 1)):
        top = V((sx * 0.2, sy * 0.16, 0.38))
        foot = V((sx * 0.62, sy * 0.52, 0.03))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, top.lerp(foot, 0.3), top.lerp(foot, 0.55), 0.165, 0.14, bark, 10))
        put("boots", bone, ck.tube(P + "boots_rim_%s" % bone, top.lerp(foot, 0.26), top.lerp(foot, 0.3), 0.176, 0.176, gold, 10))
        put("boots", bone, ck.ball(P + "boots_tear_%s" % bone, 0.036, top.lerp(foot, 0.42) + V((0, 0, 0.15)), glow, (1.0, 1.0, 0.7)))
    _attach2(ck, lp, arm, style, groups)


def bird_armor3(ck, lp, ds, arm, style, tint, tint2):
    """Céu de Lanternas no Pássaro (frm_<estilo>_<slot>_<osso>; mesmos slots/ossos de bird_armor2)."""
    from mathutils import Quaternion
    V = Vector
    z = BIRD_Z
    lk, M = _lum(ck, tint, tint2)
    gold, porc, glow, silk = M["gold"], M["porc"], M["glow"], M["silk"]
    P = "frm_%s_" % style
    groups = {}

    def put(slot, bone, objs):
        groups.setdefault((slot, bone), []).extend(objs if isinstance(objs, list) else [objs])

    hc = V((0, -0.3, z + 0.24))
    # cabeça: chapéu de abas largas inclinado para trás (o rosto aparece na câmera alta), lanternas na aba, crescente no alto
    q = Quaternion((1, 0, 0), math.radians(-12))
    hat0 = hc + V((0, 0.02, 0.105))
    R = 0.33

    def hp(x, y, zz):
        return hat0 + q @ V((x, y, zz))

    hat = [ck.tube(P + "head_brim", V((0, 0, 0)), V((0, 0, 0.05)), R, 0.17, tint2, 16),
           ck.tube(P + "head_brim_rim", V((0, 0, -0.008)), V((0, 0, 0.01)), R * 1.03, R * 1.02, gold, 16),
           ck.tube(P + "head_crown", V((0, 0, 0.04)), V((0, 0, 0.2)), 0.175, 0.055, tint2, 14),
           ck.tube(P + "head_crown_band", V((0, 0, 0.042)), V((0, 0, 0.085)), 0.184, 0.146, gold, 14),
           ck.ball(P + "head_crown_knob", 0.028, V((0, 0, 0.21)), gold)]
    for k in range(5):                   # lua crescente de ouro em pé no alto
        a0, a1 = math.radians(-150 + k * 60), math.radians(-150 + (k + 1) * 60)
        rr = 0.07
        w0, w1 = 0.005 + 0.018 * math.sin(math.pi * k / 5), 0.005 + 0.018 * math.sin(math.pi * (k + 1) / 5)
        hat.append(ck.tube(P + "head_moon%d" % k, V((math.sin(a0) * rr, 0, 0.3 - math.cos(a0) * rr)), V((math.sin(a1) * rr, 0, 0.3 - math.cos(a1) * rr)), w0, w1, gold, 6))
    hat.append(ck.ball(P + "head_moon_star", 0.022, V((0, 0, 0.305)), glow))
    for k in range(6):                   # estrelas na aba
        a = math.tau * k / 6
        rr = 0.25
        hat.append(ck.ball(P + "head_star%d" % k, 0.02, V((math.sin(a) * rr, -math.cos(a) * rr, 0.05 * (R - rr) / (R - 0.17) + 0.004)), gold if k % 2 else glow, (1, 1, 0.4)))
    # broche de lua na frente da copa: metade porcelana com lágrima, metade noite
    hat += [ck.ball(P + "head_badge", 0.04, V((-0.012, -0.172, 0.085)), porc, (1, 0.45, 1)), ck.ball(P + "head_badge_night", 0.038, V((0.014, -0.176, 0.087)), silk, (0.8, 0.45, 1)),
            ck.ball(P + "head_badge_tear", 0.012, V((-0.026, -0.19, 0.07)), glow, (0.8, 0.6, 1.8))]
    for o in hat:
        for v in o.data.vertices:
            v.co = hat0 + q @ v.co
    put("head", "head", hat)
    for k in range(6):                   # lanternas de papel penduradas na beira da aba (nenhuma bem na frente do bico)
        a = math.tau * (k + 0.5) / 6
        s_ = 0.048 if k % 2 == 0 else 0.04
        top = hp(math.sin(a) * R * 0.97, -math.cos(a) * R * 0.97, -0.004)
        put("head", "head", ds._paper_lantern(ck, P + "head_lantern%d" % k, top + V((0, 0, -0.035 - s_)), s_, M, hang=top))
    # corpo: manto de seda estrelado no dorso com barra de ouro, gola com contas, broche de lua no peito, duas pontas de seda
    put("body", "body", ck.ball(P + "body_cloak", 1.0, V((0, 0.06, z + 0.045)), tint2, (0.226, 0.3, 0.215)))
    put("body", "body", ck.ball(P + "body_cloak_hem", 1.0, V((0, 0.06, z + 0.025)), gold, (0.236, 0.31, 0.05)))
    for k, (x, y) in enumerate(((0.0, -0.1), (0.1, 0.02), (-0.11, 0.05), (0.03, 0.16), (-0.07, 0.24), (0.12, 0.22), (-0.14, -0.08))):
        k2 = 1.0 - (x / 0.226) ** 2 - ((y - 0.06) / 0.3) ** 2
        put("body", "body", ck.ball(P + "body_star%d" % k, 0.026 if k % 3 else 0.034, V((x, y, z + 0.045 + 0.215 * math.sqrt(max(k2, 0.0)))), glow if k % 2 == 0 else gold, (1, 1, 0.45)))
    for k in range(8):
        a = math.tau * k / 8
        put("body", "body", ck.ball(P + "body_collar_%d" % k, 0.05, V((math.cos(a) * 0.16, -0.2 + math.sin(a) * 0.05, z + 0.1 + math.sin(a) * 0.12)), gold if k % 2 else tint, (1, 0.8, 1)))
    put("body", "body", [ck.ball(P + "body_brooch", 0.05, V((-0.012, -0.275, z - 0.03)), porc, (1, 0.45, 1)), ck.ball(P + "body_brooch_night", 0.047, V((0.016, -0.28, z - 0.027)), silk, (0.8, 0.45, 1)),
                         ck.ball(P + "body_brooch_tear", 0.015, V((-0.03, -0.3, z - 0.05)), glow, (0.8, 0.6, 1.8))])
    for sx in (-1, 1):
        p0 = V((sx * 0.07, 0.3, z + 0.1))
        put("body", "body", lk.silk(ck, P + "body_train%d" % sx, p0, p0 + V((sx * 0.13, 0.36, -0.02)), (1, 0, 0), 0.1, 0.15, tint2, (0, 0, 0.04), 3))
    # asas: faixa de seda com aros de ouro, lanterna de papel pendurada e uma fita para trás
    for sx, bone in ((1, "arm_r"), (-1, "arm_l")):
        root = V((sx * 0.16, 0.0, z + 0.1))
        a, b = root + V((sx * 0.2, 0.0, 0.055)), root + V((sx * 0.38, 0.0, 0.105))
        put("gloves", bone, ck.tube(P + "gloves_band_%s" % bone, a, b, 0.072, 0.062, tint2, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim_%s" % bone, b, b + (b - a) * 0.16, 0.068, 0.068, gold, 10))
        put("gloves", bone, ck.tube(P + "gloves_rim2_%s" % bone, a - (b - a) * 0.16, a, 0.078, 0.078, gold, 10))
        hang = b + V((sx * 0.03, -0.05, -0.02))
        put("gloves", bone, ds._paper_lantern(ck, P + "gloves_lantern_%s" % bone, hang + V((0, 0, -0.1)), 0.055, M, hang=hang))
        p0 = a.lerp(b, 0.5) + V((0, 0.04, 0.05))
        put("gloves", bone, lk.silk(ck, P + "gloves_ribbon_%s" % bone, p0, p0 + V((sx * 0.06, 0.34, 0.03)), (1, 0, 0), 0.07, 0.1, tint2, (0, 0, 0.03), 3))
    for sx, bone in ((1, "leg_fr"), (-1, "leg_fl")):
        hipp = V((sx * 0.09, 0.02, z - 0.16))
        put("boots", bone, ck.tube(P + "boots_band_%s" % bone, hipp + V((0, -0.02, -0.07)), hipp + V((0, -0.035, -0.13)), 0.052, 0.052, gold, 8))
        put("boots", bone, ck.ball(P + "boots_bead_%s" % bone, 0.024, hipp + V((sx * 0.05, -0.03, -0.1)), glow))
    _attach2(ck, lp, arm, style, groups)


# ---------------------------------------------------------------------------
# Clipes: laços próprios do pássaro e os cinco gestos (mesmos nomes de druid_sets.FORM_CLIPS)
# Eixos do rig (build_monsters.combat_actions): corpo loc Y = cima, Z = frente; corpo/cabeça +X = inclina para a frente;
# braço -X = levanta para a frente; braço Z = abre para o lado (direito -, esquerdo +).
# ---------------------------------------------------------------------------
def bird_loops(lp, arm):
    """idle (paira batendo as asas devagar) e run (voo inclinado, batida funda) por cima dos laços genéricos."""
    z = (0, 0, 0)
    tau = math.tau
    for name, n, beats, lean, amp in (("idle", 24, 1, 0.0, 32.0), ("run", 16, 1, 22.0, 46.0)):
        old = __import__("bpy").data.actions.get(name)
        keys = {b: [] for b in ("body", "head", "arm_r", "arm_l", "tail", "leg_fr", "leg_fl")}
        for f in range(1, n + 1):
            ph = (f - 1) / (n - 1) * tau * beats
            s, c = math.sin(ph), math.cos(ph)
            keys["body"].append((f, (lean + 3 * c, 0, 0), (0, 0.07 * s, 0)))                     # sobe quando a asa desce
            keys["head"].append((f, (-lean * 0.7 - 3 * c, 0, 0), z))
            keys["arm_r"].append((f, (-6 + 8 * c, 0, -8 - amp * s), z))                          # batida: abre para cima / fecha para baixo
            keys["arm_l"].append((f, (-6 + 8 * c, 0, 8 + amp * s), z))
            keys["tail"].append((f, (-lean * 0.5 + 7 * math.sin(ph - 0.9), 0, 0), z))
            keys["leg_fr"].append((f, (30 + lean, 0, 0), z))
            keys["leg_fl"].append((f, (30 + lean, 0, 0), z))
        _replace(lp, arm, name, keys, n, True)


def _replace(lp, arm, name, keys, end, loop):
    """Troca a ação `name` (trilha NLA e Action) pela nova."""
    import bpy
    ad = arm.animation_data
    if ad:
        for tr in list(ad.nla_tracks):
            if tr.name == name:
                ad.nla_tracks.remove(tr)
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    lp.add_action(arm, name, keys, end, loop=loop)


def clips(lp, arm, kind):
    z = (0, 0, 0)

    def r(x=0.0, y=0.0, zz=0.0):
        return (x, y, zz)

    def p(up=0.0, fwd=0.0):
        return (0, up, fwd)

    if kind == "ent":
        kl = 0.4          # pernas do ent: pivô longe da raiz, giro pequeno
        # golpe de galho: recolhe, levanta o braço direito bem alto e desce cruzando (impacto no 7)
        lp.add_action(arm, "maul", {
            "body": [(1, z, z), (3, r(-8, 0, -8), p(0.02, -0.05)), (5, r(-14, 0, -14), p(0.05, -0.08)), (7, r(20, 0, 12), p(-0.04, 0.16)), (10, r(16, 0, 10), p(-0.04, 0.14)),
                     (14, r(6, 0, 3), p(-0.01, 0.05)), (18, r(-2), p(0.01)), (20, z, z)],
            "head": [(1, z, z), (5, r(-12, 0, -8), z), (7, r(16, 0, 8), z), (10, r(12, 0, 4), z), (16, r(-3), z), (20, z, z)],
            "arm_r": [(1, z, z), (3, r(-70, 0, -20), z), (5, r(-165, 0, -24), z), (7, r(-38, 0, 22), z), (10, r(-30, 0, 20), z), (15, r(-8, 0, 4), z), (20, z, z)],
            "arm_l": [(1, z, z), (5, r(20, 0, 18), z), (7, r(-22, 0, 10), z), (12, r(-10, 0, 6), z), (20, z, z)],
            "leg_fr": [(1, z, z), (5, r(8 * kl), z), (7, r(-22 * kl), z), (14, r(-6 * kl), z), (20, z, z)],
            "leg_bl": [(1, z, z), (5, r(-6 * kl), z), (7, r(12 * kl), z), (20, z, z)]}, 20, loop=False)
        # marcha do ent: recua e avança de ombro, os dois braços na frente (impacto no 9)
        lp.add_action(arm, "pounce", {
            "body": [(1, z, z), (4, r(-10), p(0.0, -0.12)), (6, r(-12), p(-0.03, -0.16)), (9, r(26), p(0.03, 0.5)), (12, r(20), p(0.0, 0.42)), (16, r(8), p(0.0, 0.16)), (21, z, z)],
            "head": [(1, z, z), (6, r(-10), z), (9, r(18), z), (12, r(10), z), (21, z, z)],
            "arm_r": [(1, z, z), (6, r(30, 0, -14), z), (9, r(-95, 0, 14), z), (12, r(-85, 0, 12), z), (17, r(-20), z), (21, z, z)],
            "arm_l": [(1, z, z), (6, r(30, 0, 14), z), (9, r(-95, 0, -14), z), (12, r(-85, 0, -12), z), (17, r(-20), z), (21, z, z)],
            "leg_fr": [(1, z, z), (6, r(16 * kl), z), (9, r(-34 * kl), z), (14, r(-10 * kl), z), (21, z, z)],
            "leg_fl": [(1, z, z), (6, r(-10 * kl), z), (9, r(-26 * kl), z), (14, r(-8 * kl), z), (21, z, z)],
            "leg_br": [(1, z, z), (6, r(-12 * kl), z), (9, r(26 * kl), z), (21, z, z)],
            "leg_bl": [(1, z, z), (6, r(-12 * kl), z), (9, r(22 * kl), z), (21, z, z)]}, 21, loop=False)
        # tremor de raízes: os dois braços sobem acima da copa e desabam no chão, o tronco afunda e quica (impacto no 8)
        lp.add_action(arm, "slam", {
            "body": [(1, z, z), (3, r(4), p(-0.03)), (5, r(-18), p(0.1, -0.06)), (6, r(-20), p(0.11, -0.06)), (8, r(28), p(-0.12, 0.14)), (10, r(24), p(-0.1, 0.12)),
                     (13, r(14), p(-0.05, 0.06)), (17, r(3), p(0.02)), (20, r(-2), p(0.01)), (23, z, z)],
            "head": [(1, z, z), (5, r(-20), z), (8, r(20), z), (11, r(12, 0, 5), z), (15, r(4, 0, -4), z), (23, z, z)],
            "arm_r": [(1, z, z), (3, r(-40, 0, -16), z), (5, r(-172, 0, -18), z), (6, r(-176, 0, -16), z), (8, r(-48, 0, 6), z), (11, r(-44, 0, 6), z), (17, r(-12), z), (23, z, z)],
            "arm_l": [(1, z, z), (3, r(-40, 0, 16), z), (5, r(-172, 0, 18), z), (6, r(-176, 0, 16), z), (8, r(-48, 0, -6), z), (11, r(-44, 0, -6), z), (17, r(-12), z), (23, z, z)],
            "leg_fr": [(1, z, z), (5, r(10 * kl, 0, 0), z), (8, r(-20 * kl, 0, 14), z), (14, r(-8 * kl, 0, 8), z), (23, z, z)],
            "leg_fl": [(1, z, z), (5, r(10 * kl, 0, 0), z), (8, r(-20 * kl, 0, -14), z), (14, r(-8 * kl, 0, -8), z), (23, z, z)],
            "leg_br": [(1, z, z), (5, r(-8 * kl), z), (8, r(14 * kl, 0, 10), z), (23, z, z)],
            "leg_bl": [(1, z, z), (5, r(-8 * kl), z), (8, r(14 * kl, 0, -10), z), (23, z, z)]}, 23, loop=False)
        # chamado: recolhe e abre os braços para o alto, a copa treme (impacto no 7; gritos, buffs e invocações)
        lp.add_action(arm, "roar", {
            "body": [(1, z, z), (4, r(10), p(-0.05)), (7, r(-14), p(0.06)), (9, r(-13, 0, 3), p(0.06)), (11, r(-14, 0, -3), p(0.06)), (13, r(-13, 0, 2), p(0.05)),
                     (17, r(3), p(-0.01)), (22, z, z)],
            "head": [(1, z, z), (4, r(14), z), (7, r(-24, 0, 7), z), (9, r(-22, 0, -7), z), (11, r(-24, 0, 7), z), (13, r(-20, 0, -4), z), (18, r(4), z), (22, z, z)],
            "arm_r": [(1, z, z), (4, r(-20, 0, 14), z), (7, r(-120, 0, -58), z), (9, r(-126, 0, -54), z), (11, r(-120, 0, -58), z), (13, r(-116, 0, -52), z), (18, r(-14, 0, -6), z), (22, z, z)],
            "arm_l": [(1, z, z), (4, r(-20, 0, -14), z), (7, r(-120, 0, 58), z), (9, r(-126, 0, 54), z), (11, r(-120, 0, 58), z), (13, r(-116, 0, 52), z), (18, r(-14, 0, 6), z), (22, z, z)],
            "leg_fr": [(1, z, z), (7, r(0, 0, 10), z), (13, r(0, 0, 10), z), (22, z, z)],
            "leg_fl": [(1, z, z), (7, r(0, 0, -10), z), (13, r(0, 0, -10), z), (22, z, z)]}, 22, loop=False)
        # casca: crava as raízes abertas, abaixa e cruza os braços na frente (impacto no 6; buffs de defesa)
        lp.add_action(arm, "brace", {
            "body": [(1, z, z), (3, r(-5), p(0.03)), (6, r(10), p(-0.12)), (9, r(8), p(-0.1)), (12, r(10), p(-0.12)), (16, r(-2), p(0.01)), (19, z, z)],
            "head": [(1, z, z), (3, r(-8), z), (6, r(14), z), (12, r(12), z), (19, z, z)],
            "arm_r": [(1, z, z), (3, r(-30, 0, -20), z), (6, r(-78, 0, 34), z), (12, r(-76, 0, 32), z), (16, r(-16, 0, 6), z), (19, z, z)],
            "arm_l": [(1, z, z), (3, r(-30, 0, 20), z), (6, r(-78, 0, -34), z), (12, r(-76, 0, -32), z), (16, r(-16, 0, -6), z), (19, z, z)],
            "leg_fr": [(1, z, z), (6, r(-10 * kl, 0, 16), z), (12, r(-10 * kl, 0, 16), z), (19, z, z)],
            "leg_fl": [(1, z, z), (6, r(-10 * kl, 0, -16), z), (12, r(-10 * kl, 0, -16), z), (19, z, z)],
            "leg_br": [(1, z, z), (6, r(10 * kl, 0, 14), z), (12, r(10 * kl, 0, 14), z), (19, z, z)],
            "leg_bl": [(1, z, z), (6, r(10 * kl, 0, -14), z), (12, r(10 * kl, 0, -14), z), (19, z, z)]}, 19, loop=False)
        return
    # ---- pássaro: as asas são os braços (Z abre/fecha; X leva para a frente) ----
    up, down = 58.0, 34.0
    # pena cortante: recolhe a asa direita atrás e corta para a frente, o corpo gira junto (impacto no 7)
    lp.add_action(arm, "maul", {
        "body": [(1, z, z), (3, r(-10, 0, -10), p(0.06, -0.06)), (5, r(-14, 0, -16), p(0.1, -0.1)), (7, r(18, 0, 14), p(-0.02, 0.2)), (10, r(12, 0, 8), p(0.0, 0.14)),
                 (14, r(3), p(0.03, 0.03)), (18, z, z)],
        "head": [(1, z, z), (5, r(-8, 0, 12), z), (7, r(12, 0, -10), z), (12, r(4), z), (18, z, z)],
        "arm_r": [(1, z, z), (3, r(20, 0, -up * 0.7), z), (5, r(34, 0, -up), z), (7, r(-70, 0, 12), z), (10, r(-58, 0, 10), z), (14, r(-10, 0, -14), z), (18, z, z)],
        "arm_l": [(1, z, z), (5, r(10, 0, up * 0.5), z), (7, r(16, 0, down * 0.6), z), (12, r(0, 0, 14), z), (18, z, z)],
        "tail": [(1, z, z), (5, r(14), z), (7, r(-18), z), (12, r(-6), z), (18, z, z)]}, 18, loop=False)
    # mergulho: sobe, fecha as asas e mergulha de bico, abre e freia (impacto no 9)
    lp.add_action(arm, "pounce", {
        "body": [(1, z, z), (4, r(-16), p(0.16, -0.1)), (6, r(-10), p(0.26, -0.08)), (9, r(46), p(-0.26, 0.5)), (11, r(34), p(-0.22, 0.44)), (14, r(-8), p(0.02, 0.18)),
                 (18, r(-3), p(0.04, 0.04)), (21, z, z)],
        "head": [(1, z, z), (6, r(10), z), (9, r(-26), z), (11, r(-18), z), (15, r(4), z), (21, z, z)],
        "arm_r": [(1, z, z), (4, r(0, 0, -up), z), (6, r(4, 0, -up * 0.9), z), (9, r(30, 0, down + 8), z), (11, r(26, 0, down), z), (14, r(-14, 0, -up * 0.8), z), (18, r(-4, 0, -12), z), (21, z, z)],
        "arm_l": [(1, z, z), (4, r(0, 0, up), z), (6, r(4, 0, up * 0.9), z), (9, r(30, 0, -down - 8), z), (11, r(26, 0, -down), z), (14, r(-14, 0, up * 0.8), z), (18, r(-4, 0, 12), z), (21, z, z)],
        "tail": [(1, z, z), (6, r(18), z), (9, r(-30), z), (14, r(16), z), (21, z, z)]}, 21, loop=False)
    # tempestade: sobe com as asas no alto e bate as duas para baixo de uma vez (impacto no 8; magia no chão)
    lp.add_action(arm, "slam", {
        "body": [(1, z, z), (3, r(4), p(-0.04)), (5, r(-18), p(0.24, -0.04)), (6, r(-20), p(0.27, -0.04)), (8, r(16), p(-0.1, 0.06)), (10, r(12), p(-0.07, 0.05)),
                 (13, r(4), p(0.03, 0.02)), (16, r(-2), p(0.02)), (18, z, z)],
        "head": [(1, z, z), (5, r(-16), z), (8, r(18), z), (12, r(6), z), (18, z, z)],
        "arm_r": [(1, z, z), (3, r(-6, 0, down * 0.6), z), (5, r(-16, 0, -up - 14), z), (6, r(-18, 0, -up - 18), z), (8, r(-30, 0, down + 12), z), (10, r(-26, 0, down + 6), z), (14, r(-6, 0, -18), z), (18, z, z)],
        "arm_l": [(1, z, z), (3, r(-6, 0, -down * 0.6), z), (5, r(-16, 0, up + 14), z), (6, r(-18, 0, up + 18), z), (8, r(-30, 0, -down - 12), z), (10, r(-26, 0, -down - 6), z), (14, r(-6, 0, 18), z), (18, z, z)],
        "tail": [(1, z, z), (5, r(-20), z), (8, r(24), z), (13, r(6), z), (18, z, z)]}, 18, loop=False)
    # canto arcano: abre as asas inteiras, peito para cima, as pontas tremem (impacto no 7; raios, curas e buffs; curto depois do impacto: invocação tem recuperação curta)
    lp.add_action(arm, "roar", {
        "body": [(1, z, z), (4, r(8), p(-0.05)), (7, r(-22), p(0.14)), (9, r(-20, 0, 3), p(0.15)), (11, r(-22, 0, -3), p(0.14)), (13, r(-20), p(0.13)), (15, r(2), p(0.02)), (17, z, z)],
        "head": [(1, z, z), (4, r(12), z), (7, r(-20), z), (9, r(-18, 0, 6), z), (11, r(-20, 0, -6), z), (13, r(-16), z), (17, z, z)],
        "arm_r": [(1, z, z), (4, r(6, 0, down * 0.7), z), (7, r(-22, 0, -up), z), (9, r(-24, 0, -up + 9), z), (11, r(-22, 0, -up), z), (13, r(-24, 0, -up + 9), z), (15, r(-6, 0, -14), z), (17, z, z)],
        "arm_l": [(1, z, z), (4, r(6, 0, -down * 0.7), z), (7, r(-22, 0, up), z), (9, r(-24, 0, up - 9), z), (11, r(-22, 0, up), z), (13, r(-24, 0, up - 9), z), (15, r(-6, 0, 14), z), (17, z, z)],
        "tail": [(1, z, z), (7, r(-26), z), (10, r(-22), z), (13, r(-26), z), (17, z, z)]}, 17, loop=False)
    # resguardo: fecha as asas em volta do corpo e encolhe (impacto no 6; buffs de defesa)
    lp.add_action(arm, "brace", {
        "body": [(1, z, z), (3, r(-6), p(0.05)), (6, r(12), p(-0.08)), (10, r(10), p(-0.06)), (13, r(12), p(-0.08)), (16, r(-2), p(0.02)), (18, z, z)],
        "head": [(1, z, z), (6, r(16), z), (13, r(14), z), (18, z, z)],
        "arm_r": [(1, z, z), (3, r(0, 0, -up * 0.6), z), (6, r(-46, 0, down + 20), z), (13, r(-44, 0, down + 18), z), (16, r(-8, 0, -10), z), (18, z, z)],
        "arm_l": [(1, z, z), (3, r(0, 0, up * 0.6), z), (6, r(-46, 0, -down - 20), z), (13, r(-44, 0, -down - 18), z), (16, r(-8, 0, 10), z), (18, z, z)],
        "tail": [(1, z, z), (6, r(20), z), (13, r(18), z), (18, z, z)]}, 18, loop=False)


def bird_strikes(lp, ds, arm):
    """Básico e golpe pesado do Pássaro Arcano (onda 5; mesmos nomes de druid_sets.FORM_STRIKES, impacto 5 / 5 / 9).
    basic_a = bofetada de asa: a asa direita recolhe atrás e no alto e corta para a frente, o corpo gira junto (versão curta
    do maul); basic_b = o mesmo com a asa esquerda; heavy = golpe de garras: empina com as asas no alto, joga as garras para
    a frente e bate as asas para baixo freando. O pássaro paira (BIRD_Z + Balance.ANC_BIRD_LIFT): nenhum toca o chão.
    As pernas ficam recolhidas a 30° nos laços (bird_loops): o heavy começa e acaba nelas."""
    z = (0, 0, 0)
    r = lambda x=0.0, y=0.0, zz=0.0: (x, y, zz)
    p = lambda up=0.0, fwd=0.0: (0, up, fwd)
    up, down = 58.0, 34.0
    e = 15
    buffet = {
        "body": [(1, z, z), (3, r(-10, 0, -14), p(0.08, -0.08)), (5, r(18, 0, 14), p(-0.02, 0.2)), (8, r(12, 0, 8), p(0.0, 0.14)), (12, r(3), p(0.03, 0.03)), (e, z, z)],
        "head": [(1, z, z), (3, r(-8, 0, 12), z), (5, r(12, 0, -10), z), (10, r(4), z), (e, z, z)],
        "arm_r": [(1, z, z), (3, r(34, 0, -up), z), (5, r(-72, 0, 12), z), (8, r(-58, 0, 10), z), (12, r(-10, 0, -14), z), (e, z, z)],
        "arm_l": [(1, z, z), (3, r(10, 0, up * 0.5), z), (5, r(16, 0, down * 0.6), z), (10, r(0, 0, 14), z), (e, z, z)],
        "tail": [(1, z, z), (3, r(14), z), (5, r(-18), z), (10, r(-6), z), (e, z, z)]}
    lp.add_action(arm, "basic_a", buffet, e, loop=False)
    lp.add_action(arm, "basic_b", ds.mirror_keys(buffet), e, loop=False)
    e = 22
    # O osso do corpo gira em volta da raiz (no chão), não do peito: empinar 28° leva o bicho ~0,47 m para trás e 0,12 m para
    # baixo; o avanço (Z) e a subida (Y) do corpo compensam. Pernas: X- joga as garras para a frente; rabo X+ levanta.
    tuck = r(30)
    lp.add_action(arm, "heavy", {
        "body": [(1, z, z), (3, r(4), p(-0.04, 0.0)), (6, r(-8), p(0.2, -0.2)), (7, r(-10), p(0.24, -0.22)), (9, r(-28), p(0.06, 0.95)), (11, r(-24), p(0.05, 0.84)),
                 (15, r(-8), p(0.05, 0.28)), (19, r(2), p(0.02, 0.0)), (e, z, z)],
        "head": [(1, z, z), (6, r(6), z), (9, r(24), z), (11, r(20), z), (16, r(4), z), (e, z, z)],
        "arm_r": [(1, z, z), (3, r(-4, 0, down * 0.5), z), (6, r(-10, 0, -up - 12), z), (7, r(-12, 0, -up - 16), z), (9, r(10, 0, -22), z), (11, r(6, 0, down * 0.7), z),
                  (15, r(-6, 0, -up * 0.5), z), (19, r(-2, 0, -10), z), (e, z, z)],
        "arm_l": [(1, z, z), (3, r(-4, 0, -down * 0.5), z), (6, r(-10, 0, up + 12), z), (7, r(-12, 0, up + 16), z), (9, r(10, 0, 22), z), (11, r(6, 0, -down * 0.7), z),
                  (15, r(-6, 0, up * 0.5), z), (19, r(-2, 0, 10), z), (e, z, z)],
        "tail": [(1, z, z), (6, r(6), z), (9, r(34), z), (11, r(28), z), (16, r(6), z), (e, z, z)],
        "leg_fr": [(1, tuck, z), (6, r(40), z), (9, r(-75, 0, -8), z), (11, r(-66, 0, -8), z), (15, r(0), z), (e, tuck, z)],
        "leg_fl": [(1, tuck, z), (6, r(40), z), (9, r(-75, 0, 8), z), (11, r(-66, 0, 8), z), (15, r(0), z), (e, tuck, z)]}, e, loop=False)


def ent_strikes(lp, ds, arm):
    """Básico e golpe pesado do Ent (mesmos nomes de druid_sets.FORM_STRIKES; impacto 5 / 5 / 9).
    basic_a = talho do galho direito de cima para baixo (versão curta do maul), basic_b = o mesmo com o galho esquerdo,
    heavy = varredura: enrosca o tronco para a direita com o galho aberto atrás e varre na horizontal até cruzar a frente.
    Braço: X- levanta para a frente, Y gira o braço erguido na horizontal (+ = para o lado -X), Z abre no plano de frente."""
    z = (0, 0, 0)
    r = lambda x=0.0, y=0.0, zz=0.0: (x, y, zz)
    p = lambda up=0.0, fwd=0.0: (0, up, fwd)
    kl = 0.4
    e = 17
    chop = {
        "body": [(1, z, z), (3, r(-12, 10), p(0.04, -0.08)), (5, r(20, -12), p(-0.04, 0.2)), (8, r(16, -10), p(-0.04, 0.17)), (12, r(5, -3), p(-0.01, 0.05)),
                 (15, r(-2), p(0.01)), (e, z, z)],
        "head": [(1, z, z), (3, r(-12), z), (5, r(16), z), (8, r(10), z), (13, r(-2), z), (e, z, z)],
        "arm_r": [(1, z, z), (3, r(-168, 0, -22), z), (5, r(-42, 0, 16), z), (8, r(-36, 0, 14), z), (12, r(-10, 0, 4), z), (e, z, z)],
        "arm_l": [(1, z, z), (3, r(24, 0, 16), z), (5, r(-16, 0, 8), z), (10, r(-6, 0, 4), z), (e, z, z)],
        "leg_fr": [(1, z, z), (3, r(8 * kl), z), (5, r(-22 * kl), z), (11, r(-6 * kl), z), (e, z, z)],
        "leg_bl": [(1, z, z), (3, r(-6 * kl), z), (5, r(12 * kl), z), (e, z, z)]}
    lp.add_action(arm, "basic_a", chop, e, loop=False)
    lp.add_action(arm, "basic_b", ds.mirror_keys(chop), e, loop=False)
    e = 24
    lp.add_action(arm, "heavy", {
        "body": [(1, z, z), (3, r(-4, 12), p(0.02, -0.04)), (6, r(-10, 30), p(0.05, -0.1)), (9, r(14, -34), p(-0.05, 0.2)), (11, r(12, -40), p(-0.05, 0.18)),
                 (14, r(8, -28), p(-0.03, 0.12)), (19, r(2, -8), p(0, 0.03)), (e, z, z)],
        "head": [(1, z, z), (6, r(-6, -16), z), (9, r(8, 14), z), (14, r(4, 8), z), (e, z, z)],
        "arm_r": [(1, z, z), (3, r(-40, -30), z), (6, r(-80, -85), z), (9, r(-86, 10), z), (11, r(-82, 28), z), (14, r(-60, 14), z), (19, r(-14), z), (e, z, z)],
        "arm_l": [(1, z, z), (3, r(-10, 0, 20), z), (6, r(-40, 0, 50), z), (9, r(20, 0, 30), z), (11, r(24, 0, 26), z), (14, r(10, 0, 14), z), (e, z, z)],
        "leg_fr": [(1, z, z), (6, r(10 * kl), z), (9, r(-24 * kl), z), (15, r(-6 * kl), z), (e, z, z)],
        "leg_fl": [(1, z, z), (6, r(-8 * kl), z), (9, r(-10 * kl), z), (e, z, z)],
        "leg_br": [(1, z, z), (6, r(-8 * kl), z), (9, r(14 * kl), z), (e, z, z)],
        "leg_bl": [(1, z, z), (6, r(-8 * kl), z), (9, r(14 * kl), z), (e, z, z)]}, e, loop=False)


# ---------------------------------------------------------------------------
ENT_GROUND_CLIPS = ("basic_a", "basic_b", "heavy", "maul", "pounce", "slam", "attack")      # só os golpes; os novos ANTES (ver druid_sets.FORM_GROUND_CLIPS)
ENT_ARM_BONE, ENT_ARM_CLIPS = "arm_l", ("maul", "attack")    # braço que furava o chão e em que clipes (ver clear_ent_ground)
GROUND_REPORT = {}                                           # forma -> relatório da última passada de chão (chibi_kit.clear_ground)


def ds_strikes():
    import druid_sets
    return druid_sets.FORM_STRIKES


def clear_ent_ground(ck, arm, skip=None):
    """Raízes-pés do Ent: são filhas do tronco, então quando ele tomba/afunda no golpe as raízes iam junto para baixo do chão
    (até 0,47 m no slam; 0,15-0,40 em attack/maul/pounce, e as de trás no recuo). Passada de chibi_kit.clear_ground SÓ nos
    quatro ossos das pernas (dianteiras abrem para a frente, traseiras para trás) até a raiz voltar à altura em que pisa parada.
    O tronco NÃO sobe (sem modo "lift") e o braço direito não entra: o contato dos punhos (slam f8, maul f7 do braço +X) fica
    igual, ao mm. O braço esquerdo só é erguido em maul/attack, onde furava o chão.
    skip = prefixo de malhas que ficam fora da conta (armadura do Ato II: os clipes não mudam por causa dela)."""
    by_bone = {}
    for o in arm.children:
        if o.type == "MESH" and o.parent_type == "BONE" and not (skip and o.name.startswith(skip)):
            by_bone.setdefault(o.parent_bone, []).append(o)
    modes = (("leg_fr", "pitch-"), ("leg_fl", "pitch-"), ("leg_br", "pitch+"), ("leg_bl", "pitch+"))
    spec = [(b, by_bone[b], m) for b, m in modes if b in by_bone]
    rep = ck.clear_ground(arm, spec, [n for n in ENT_GROUND_CLIPS if n in ck._tracks(arm)], margin=0.0)
    # golpes novos (basic_a/basic_b/heavy, onda 3): os DOIS braços entram, só nesses clipes (os de antes ficam iguais);
    # esta passada vem ANTES da do braço esquerdo, que continua sendo a última (o rig acaba na mesma pose de sempre)
    arms = [(b, by_bone[b], "pitch") for b in ("arm_r", "arm_l") if b in by_bone]
    new = [n for n in ds_strikes() if n in ck._tracks(arm)]
    if arms and new:
        for clip, d in ck.clear_ground(arm, arms, new, margin=0.0).items():
            rep.setdefault(clip, {}).update(d)
    # braço esquerdo (-X do modelo): o gancho baixo do maul entrava 0,12 m no chão (f7-f10) e a volta do attack 0,06 m (f7-f8).
    # Só esse osso, só nesses dois clipes, girando no eixo X o mínimo que livra: para rente ao chão. O braço direito não entra.
    if ENT_ARM_BONE in by_bone:
        for clip, d in ck.clear_ground(arm, [(ENT_ARM_BONE, by_bone[ENT_ARM_BONE], "pitch")], [n for n in ENT_ARM_CLIPS if n in ck._tracks(arm)], margin=0.0).items():
            rep.setdefault(clip, {}).update(d)
    return rep


def build(out_dir, only=None):
    """form_ent.glb, form_alpha.glb e form_bird.glb com a armadura de cada conjunto da build."""
    import bpy
    import chibi_kit as ck
    import lowpoly_lib as lp
    import mob_kit as mk
    import build_monsters as bm
    import druid_sets as ds
    for kind in FORMS:
        if only and kind not in only:
            continue
        ck.clear()
        tint, tint2, saved = ds.form_tints(ck)          # base fixa (ver druid_sets.form_tints)
        if kind == "ent":
            arm = ent(ck, lp, mk, bm)
        elif kind == "alpha":
            arm = alpha(ck, lp, mk)
        else:
            arm = bird(ck, lp, mk, bm)
        for style, cfg in ds.DRU_SETS.items():
            if not style.startswith(PREFIX[kind]):
                continue
            if kind == "ent":
                ent_armor(ck, lp, ds, arm, style, cfg, tint, tint2)
            elif kind == "alpha":
                ds.form_armor(ck, lp, arm, "wolf", style, cfg, tint, tint2)
            else:
                bird_armor(ck, lp, ds, arm, style, cfg, tint, tint2)
        a2 = ACT2_STYLE[kind]                          # Ato II: fora da conta de chão (skip)
        if kind == "ent":
            ent_armor2(ck, lp, ds, arm, a2, tint, tint2)
        elif kind == "alpha":
            ds.form_armor2(ck, lp, arm, "wolf", a2, tint, tint2)
        else:
            bird_armor2(ck, lp, ds, arm, a2, tint, tint2)
        if kind == "alpha":
            ds.form_clips(lp, arm, "wolf")
            ds.form_strikes(lp, arm, "wolf")          # básico A/B e golpe pesado (onda 3), os mesmos do lobo
            # Mesmos clipes do lobo, mesma passada. As garras acesas (alpha_leg_*, malhas nos ossos das pernas) ENTRAM na conta:
            # sem elas as chaves saem iguais às do form_wolf, mas as garras furam o chão 24-30 mm em maul/pounce/slam. Com elas
            # nada desce do chão; o preço é a perna dianteira já sair girada 34-42° no 1º quadro (lobo: 12-24°).
            # Folga própria para as garras (paradas ficam 19 mm acima do chão) foi testada e recusada: o bote acabava com a
            # perna 48° fora da pose (tranco na volta ao idle).
            GROUND_REPORT[kind] = ds.clear_form_ground(ck, arm, skip="frm_%s_" % a2)
            restore = ds.rest_pose(arm)          # armadura do 50/60 presa com o rig em repouso
            for a3, form in ds.ACT3_FORM.items():          # nível 50 (Ato III): o Alfa veste a armadura do lobo, posta DEPOIS da conta de chão
                if form == "wolf":
                    ds.form_armor3(ck, lp, arm, "wolf", a3, tint, tint2)
            for a4, form in ds.ACT4_FORM.items():          # nível 55 (Ato IV): idem
                if form == "wolf":
                    ds.form_armor4(ck, lp, arm, "wolf", a4, tint, tint2)
            for a5, form in ds.ACT5_FORM.items():          # nível 60 (Ato V): idem, a armadura do lobo DEPOIS da conta de chão
                if form == "wolf":
                    ds.form_armor5(ck, lp, arm, "wolf", a5, tint, tint2)
            restore()
        else:
            if kind == "bird":
                bird_loops(lp, arm)
            clips(lp, arm, kind)
            if kind == "bird":
                bird_strikes(lp, ds, arm)          # básico A/B e golpe pesado (onda 5): no ar, sem conta de chão
            if kind == "ent":
                ent_strikes(lp, ds, arm)
                GROUND_REPORT[kind] = clear_ent_ground(ck, arm, skip="frm_%s_" % a2)
            # nível 50 (Ato III, onda 4): posta DEPOIS dos clipes e da conta de chão, as chaves não mudam
            restore = ds.rest_pose(arm)
            if kind == "ent":
                ent_armor3(ck, lp, ds, arm, ACT3_STYLE[kind], tint, tint2)
            else:
                bird_armor3(ck, lp, ds, arm, ACT3_STYLE[kind], tint, tint2)
            restore()
        bpy.ops.object.mode_set(mode="OBJECT")
        for o in bpy.context.scene.objects:
            if "." in o.name:
                o.name = o.name.replace(".", "_")
        if out_dir:                      # None = só monta a cena (prévia)
            lp.export_glb(os.path.join(out_dir, "form_%s.glb" % kind), [arm])
        ds.restore_tints(saved)
    print("ancestral forms done")
