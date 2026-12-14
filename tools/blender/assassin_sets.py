"""Conjuntos lendários do Assassino (12), adagas das Lâminas e espadas do Duelista, por construtor paramétrico (desenho original).

Lâminas (duas adagas): capuz justo com máscara de pano na boca, lenço com pontas soltas, colete curto de couro com tiras
cruzadas, frascos de veneno no cinto, faixas nos antebraços e joelhos, capa curta rasgada. Silhueta magra e escura.
Corsário (sabre + pistola): chapéu grande (tricórnio de abas viradas, bicorne atravessado ou bandana), casaca longa aberta
com abas atrás, faixa na cintura, boldrié, punhos e canos de bota dobrados, tapa-olho, dragonas, papagaio (CORSAIR_SETS,
build_corsair); pistolas de pederneira na mão esquerda (CORSAIR_PISTOLS, pistol_parts, que também desenha a pistola comum).
Duelista (duas espadas): esgrimista — chapéu de aba com pluma, bandana ou máscara de baile; casaca de abas compridas
atrás, gola alta, faixa na cintura com ponta caída, meia-capa num ombro, punhos largos nas luvas, botas de cano dobrado.
Peças: arm_<estilo>_<head|body|gloves|boots>_*; armas: wpn_main_<dagger|sword>_<estilo> e wpn_off_<dagger|sword|pistol>_<estilo>.
"""
import math
from mathutils import Vector

# head: hood_mask | cowl | mask_band | horned_hood (Lâminas) ; plume_hat | bandana | domino | circlet (Duelista)
# cape: comprimento (0 = sem) ; vials: frascos no cinto ; tails: pontas do lenço/faixa ; glow: cor do brilho
ASS_SETS = {
    # ---- Lâminas (duas adagas, veneno, furtividade) ----
    "ass_l5": {"kind": "blades", "head": "hood_mask", "cape": 0.0, "vials": 1, "tails": 2},
    "ass_l10": {"kind": "blades", "head": "mask_band", "cape": 0.2, "vials": 2, "tails": 2},
    "ass_l15": {"kind": "blades", "head": "cowl", "cape": 0.26, "vials": 2, "tails": 3, "glow": (0.55, 1.0, 0.35)},
    "ass_l20": {"kind": "blades", "head": "horned_hood", "cape": 0.3, "vials": 3, "tails": 2, "glow": (0.75, 0.45, 1.0)},
    "ass_l25": {"kind": "blades", "head": "cowl", "cape": 0.34, "vials": 3, "tails": 3, "glow": (0.4, 1.0, 0.75), "spikes": True},
    "ass_l30": {"kind": "blades", "head": "horned_hood", "cape": 0.4, "vials": 4, "tails": 4, "glow": (0.9, 0.35, 1.0), "spikes": True},
    # ---- Duelista (duas espadas, equilibrado) ----
    "ass_d5": {"kind": "duel", "head": "bandana", "cape": 0.0, "coat": 0.16, "tails": 2},
    "ass_d10": {"kind": "duel", "head": "plume_hat", "cape": 0.22, "coat": 0.2, "tails": 2, "plumes": 1},
    "ass_d15": {"kind": "duel", "head": "domino", "cape": 0.26, "coat": 0.22, "tails": 2},
    "ass_d20": {"kind": "duel", "head": "plume_hat", "cape": 0.3, "coat": 0.26, "tails": 3, "plumes": 2, "glow": (1.0, 0.45, 0.4)},
    "ass_d25": {"kind": "duel", "head": "circlet", "cape": 0.34, "coat": 0.28, "tails": 3, "glow": (0.55, 0.8, 1.0)},
    "ass_d30": {"kind": "duel", "head": "plume_hat", "cape": 0.4, "coat": 0.32, "tails": 3, "plumes": 3, "glow": (1.0, 0.85, 0.45)},
}
VIAL = (0.45, 0.95, 0.4)
PLUME = (0.96, 0.95, 0.92)


def _mask(ck, name, c, r, top, material):
    """Máscara de pano: só a metade de baixo e da frente da casca (boca e nariz cobertos, olhos livres)."""
    import bmesh
    o = ck.quad_sphere(name, r, c, cuts=4)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    kill = [f for f in bm.faces if (f.calc_center_median() - Vector(c)).z > top * r or (f.calc_center_median() - Vector(c)).y > r * 0.35]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.025
    sol.offset = 1.0
    ck._bake(o)
    o.data.materials.append(material)
    ck._smooth(o.data)
    return o


def build(ck, base, mats, style, cfg):
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, gold, wh, dark, leather = mats["tint"], mats["tint2"], mats["trim"], mats["white"], mats["dark"], mats["leather"]
    glow = ck.mat("m_ass_glow_%d" % int(sum(cfg["glow"]) * 100), cfg["glow"], 0.3, 2.6) if cfg.get("glow") else None
    vial = glow or ck.mat("m_ass_vial", VIAL, 0.2, 1.6)
    plume = ck.mat("m_ass_plume", PLUME, 0.85)
    blades = cfg["kind"] == "blades"
    P = "arm_%s_" % style
    c = V(base["head_c"])
    r = b["head"]
    # ---------------- cabeça ----------------
    hk = cfg["head"]
    head = []
    if hk in ("mask_band", "domino", "circlet", "plume_hat"):   # peça aberta: o elmo esconde o cabelo, então o kit desenha um cabelo curto (cor da classe)
        import bpy
        hair = bpy.data.materials.get("hair") or t
        head += [ck._shell(P + "head_hair", c + V((0, r * 0.04, r * 0.02)), r * 1.06, 0.25, -0.75, -0.2, 0.04, hair),
                 ck.strand(P + "head_tuft", c + V((0, r * 0.7, -r * 0.2)), r * 0.6, r * 0.3, r * 0.22, hair, taper=0.9, lean=(0.0, 0.9))]
    if hk in ("hood_mask", "cowl", "horned_hood"):      # capuz justo, aberto só nos olhos
        head.append(ck._shell(P + "head_hood", c, r * 1.15, 0.32, -1.0, -0.55, 0.035, t))
        if hk == "cowl":                                 # ponta longa caída nas costas
            head.append(ck.strand(P + "head_tail", c + V((0, r * 0.8, r * 0.4)), r * 1.3, r * 0.45, r * 0.3, t, taper=0.95, lean=(0.0, 1.0)))
        if hk == "horned_hood":                          # duas pontas como orelhas/chifres curtos
            for sx in (-1, 1):
                head.append(ck.blade(P + "head_horn_%d" % sx, c + V((sx * r * 0.55, r * 0.1, r * 0.8)), c + V((sx * r * 0.9, r * 0.35, r * 1.45)),
                                     r * 0.28, 0.03, t, (0, 1, 0)))
    if hk in ("hood_mask", "cowl", "horned_hood", "mask_band"):   # máscara de pano na boca e no nariz
        head.append(_mask(ck, P + "head_mask", c, r * 1.06, -0.4, t2 if hk == "mask_band" else dark))
    if hk == "mask_band":                                # faixa na testa com pontas soltas atrás
        head.append(ck.tube(P + "head_band", c + V((0, 0, r * 0.32)), c + V((0, 0, r * 0.46)), r * 1.11, r * 1.1, t2, 24))
    if hk == "bandana":
        head += [ck._shell(P + "head_bandana", c + V((0, r * 0.05, r * 0.05)), r * 1.1, 0.4, -0.2, 0.1, 0.03, t),
                 ck.ball(P + "head_knot", r * 0.18, c + V((0, r * 1.05, r * 0.25)), t2)]
    if hk == "domino":                                   # máscara de baile nos olhos + cabelo preso
        head.append(ck.blade(P + "head_domino", c + V((-r * 0.62, -r * 0.98, -0.03)), c + V((r * 0.62, -r * 0.98, -0.03)), 0.16, 0.02, dark, (0, 0, 1), 0.7))
        head.append(ck.tube(P + "head_band", c + V((0, 0, r * 0.12)), c + V((0, 0, r * 0.22)), r * 1.06, r * 1.05, dark, 24))
    if hk == "circlet":                                  # aro fino com pedra
        head += [ck.tube(P + "head_circlet", c + V((0, 0, r * 0.38)), c + V((0, 0, r * 0.48)), r * 1.1, r * 1.09, gold, 24),
                 ck.ball(P + "head_gem", 0.035, c + V((0, -r * 1.11, r * 0.44)), glow or t2, (1, 0.6, 1.3))]
    if hk == "plume_hat":                                # chapéu de aba larga virada de um lado, com plumas
        head += [ck._shell(P + "head_crown", c + V((0, 0, r * 0.2)), r * 1.0, 0.5, 0.25, 0.3, 0.035, t),
                 ck.tube(P + "head_brim", c + V((0, 0, r * 0.55)), c + V((0, 0, r * 0.6)), r * 1.6, r * 1.55, t, 28),
                 ck.tube(P + "head_band", c + V((0, 0, r * 0.62)), c + V((0, 0, r * 0.74)), r * 1.0, r * 0.98, t2, 24)]
        for k in range(cfg.get("plumes", 1)):
            head.append(ck.blade(P + "head_plume_%d" % k, c + V((r * 0.7, r * 0.1, r * 0.75)),
                                 c + V((r * (1.2 + k * 0.1), r * (1.0 + k * 0.15), r * (1.5 - k * 0.12))), r * 0.62, 0.012,
                                 plume if k % 2 == 0 else (glow or t2), (1, 0, 0.15), 0.4))
    if hk in ("mask_band", "bandana"):                   # pontas soltas atrás da cabeça
        for k in range(cfg["tails"]):
            x = (k - (cfg["tails"] - 1) / 2) * r * 0.25
            head.append(ck.blade(P + "head_tail_%d" % k, c + V((x, r * 1.0, r * 0.35)), c + V((x * 1.8, r * 1.6, -r * 0.4 - k * r * 0.12)),
                                 r * 0.2, 0.015, t2, (1, 0, 0), 0.25))
    ck._rigid(head, rig, "head")
    # ---------------- corpo ----------------
    ck.armor_piece(body, rig, P + "body_vest", "torso", t if blades else t, 0.012, 0.014, 0.02)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark if blades else leather, 0.008, 0.012)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc = ck.Z["chest"]
    zn = ck.Z["neck"]
    chest = []
    if blades:
        # tiras cruzadas no peito com fivelas, lenço com pontas
        for sx in (-1, 1):
            chest.append(ck.tube(P + "body_strap_%d" % sx, (sx * 0.15, front + 0.02, zc + 0.14), (-sx * 0.12, front + 0.02, ck.Z["waist"] + 0.05), 0.016, 0.016, leather, 6))
        chest.append(ck.box(P + "body_buckle", (0.045, 0.02, 0.045), (0, front + 0.005, zc - 0.03), gold, 0.006))
        chest.append(ck.tube(P + "body_scarf", V((0, 0, zn - 0.04)), V((0, 0, zn + 0.03)), b["chest"] * 0.56, b["chest"] * 0.5, t2, 14))
        for k in range(cfg["tails"]):
            x = 0.04 + k * 0.03
            chest.append(ck.blade(P + "body_scarf_tail_%d" % k, (x, back + 0.0, zn - 0.03), (x + 0.04 + k * 0.02, back + 0.1, zn - 0.2 - k * 0.05), 0.05, 0.012, t2, (1, 0, 0), 0.2))
        if cfg.get("spikes"):                       # espinhos de metal no colarinho
            for k in range(5):
                a = math.pi * (0.2 + 0.6 * k / 4)
                p = V((math.cos(a) * b["chest"] * 0.55, math.sin(a) * b["chest"] * 0.5, zn - 0.02))
                chest.append(ck.tube(P + "body_spike_%d" % k, p, p + V((math.cos(a) * 0.03, math.sin(a) * 0.05, 0.07)), 0.014, 0.002, mats["metal"], 6))
        if cfg["cape"] > 0.0:                       # capa curta rasgada, pontas desiguais
            L = cfg["cape"]
            for k in range(5):
                x = (k - 2) * 0.065
                chest.append(ck.blade(P + "body_cape_%d" % k, (x * 0.8, back + 0.02, zn - 0.05), (x * 1.25, back + 0.08, zn - 0.05 - L * (0.75 + 0.25 * ((k * 3) % 4) / 3)),
                                      0.085, 0.014, dark if k % 2 == 0 else t, (1, 0, 0), 0.15))
    else:
        # gola alta, botões dourados, abas da casaca atrás, meia-capa no ombro esquerdo
        chest.append(ck.tube(P + "body_collar", V((0, 0, zn - 0.03)), V((0, 0, zn + 0.06)), b["chest"] * 0.55, b["chest"] * 0.6, t2, 16))
        for k in range(4):
            chest.append(ck.ball(P + "body_button_%d" % k, 0.016, (0.035, front - 0.005, zc + 0.1 - k * 0.06), gold))
        chest.append(ck.box(P + "body_lapel", (0.05, 0.015, 0.22), (-0.03, front - 0.002, zc), t2, 0.004))
        L = cfg["coat"]
        for sx in (-1, 1):                          # duas abas compridas atrás
            chest.append(ck.blade(P + "body_coattail_%d" % sx, (sx * 0.06, back - 0.01, ck.Z["waist"] + 0.02), (sx * 0.1, back + 0.05, ck.Z["waist"] - L - 0.08),
                                  0.11, 0.014, t, (1, 0, 0), 0.6))
            chest.append(ck.blade(P + "body_coattrim_%d" % sx, (sx * 0.06, back + 0.0, ck.Z["waist"] - L * 0.8), (sx * 0.1, back + 0.055, ck.Z["waist"] - L - 0.085),
                                  0.115, 0.016, gold, (1, 0, 0), 0.6))
        if cfg["cape"] > 0.0:                       # meia-capa caindo do ombro esquerdo
            Lc = cfg["cape"]
            sh = V(j["shoulder.L"])
            for k in range(3):
                chest.append(ck.blade(P + "body_halfcape_%d" % k, sh + V((-0.02 - k * 0.05, 0.04 + k * 0.03, 0.04)), sh + V((0.04 - k * 0.07, 0.14 + k * 0.02, -Lc - k * 0.03)),
                                      0.1, 0.014, t2 if k != 1 else t, (1, 0, 0.3), 0.3))
            chest.append(ck.ball(P + "body_clasp", 0.03, sh + V((-0.08, -0.05, 0.02)), glow or gold))
    if glow:
        chest.append(ck.ball(P + "body_charm", 0.024, (-0.07, front - 0.02, zc + 0.08), glow))
    ck._rigid(chest, rig, "chest")
    belt = ck.tube(P + "body_belt", (0, 0, ck.Z["waist"] - 0.035), (0, 0, ck.Z["waist"] + 0.03), b["waist"] * 1.18, b["waist"] * 1.18, leather if blades else t2, 16)
    for v in belt.data.vertices:
        v.co.y *= d * 1.05
    ck._smooth(belt.data)
    ck.transfer_weights(belt, body, rig)
    wf = -b["waist"] * d * 1.18
    hips = []
    if blades:                                      # frascos de veneno pendurados no cinto
        for k in range(cfg["vials"]):
            a = -0.9 + k * 0.45
            p = V((math.sin(a) * b["waist"] * 1.25, math.cos(a) * wf, ck.Z["waist"] - 0.06))
            hips += [ck.ball(P + "body_vial_%d" % k, 0.03, p, vial, (0.8, 0.8, 1.25)),
                     ck.ball(P + "body_vial_cap_%d" % k, 0.014, p + V((0, 0, 0.045)), dark)]
        hips.append(ck.box(P + "body_loin", (0.1, 0.014, 0.16), (0, wf - 0.012, ck.Z["waist"] - 0.12), dark, 0.004))
    else:                                           # faixa da cintura com ponta caída de lado
        hips.append(ck.ball(P + "body_sash_knot", 0.04, (0.13, wf * 0.7, ck.Z["waist"]), t2, (1, 0.8, 1)))
        for k in range(cfg["tails"] - 1):
            hips.append(ck.blade(P + "body_sash_%d" % k, (0.13, wf * 0.7, ck.Z["waist"] - 0.02), (0.17 + k * 0.03, wf * 0.6, ck.Z["waist"] - 0.24 - k * 0.04),
                                 0.06, 0.012, t2, (0, 1, 0), 0.3))
    ck._rigid(hips, rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):
        sh = V(j["shoulder" + s])
        if blades:                                  # ombreira pequena de couro só no direito
            if s == ".R":
                ck._rigid([ck.ball(P + "body_pauldron", b["arm"] * 1.7, sh + V((sx * 0.05, 0, 0.04)), leather, (1.1, 1.05, 0.55)),
                           ck.ball(P + "body_pauldron_rim", b["arm"] * 1.76, sh + V((sx * 0.05, 0, 0.02)), t2, (1.12, 1.07, 0.14))], rig, "upper_arm" + s)
        elif s == ".R":                             # dragona do esgrimista
            pa = [ck.ball(P + "body_epaulet", b["arm"] * 2.1, sh + V((sx * 0.05, 0, 0.05)), t2, (1.15, 1.0, 0.4))]
            for k in range(5):
                pa.append(ck.tube(P + "body_fringe_%d" % k, sh + V((sx * 0.1, (k - 2) * 0.025, 0.04)), sh + V((sx * 0.13, (k - 2) * 0.027, -0.04)), 0.008, 0.006, gold, 4))
            ck._rigid(pa, rig, "upper_arm" + s)
    # ---------------- braços ----------------
    for s in (".R", ".L"):
        tag = s.replace(".", "_")
        el, wr = V(j["elbow" + s]), V(j["wrist" + s])
        if blades:                                  # faixas enroladas no antebraço
            g = [ck.tube(P + "gloves_wrap%s_%d" % (tag, k), el.lerp(wr, 0.2 + k * 0.22), el.lerp(wr, 0.32 + k * 0.22), 0.072, 0.074, t2 if k % 2 else dark, 10) for k in range(4)]
        else:                                       # punho largo de luva de esgrima
            g = [ck.tube(P + "gloves_cuff" + tag, el.lerp(wr, 0.45), wr + V((0, 0, 0.01)), 0.1, 0.075, t, 14),
                 ck.tube(P + "gloves_cuff_rim" + tag, el.lerp(wr, 0.45), el.lerp(wr, 0.5), 0.104, 0.1, gold, 14)]
        ck._rigid(g, rig, "forearm" + s)
        fist = ck.ball(P + "gloves_fist" + tag, b["hand"] * 1.22, ck.hand_center(base, s), dark if blades else leather, (1, 1, 1.1))
        ck._rigid([fist], rig, "hand" + s)
    # ---------------- botas: uma por conjunto (o nível escolhe tiras, cano, biqueira, joelheira, cravos/esporas e asinhas) ----------------
    tier = LEVELS.index(int(style[5:]))
    boots(ck, base, mats, P, blades, tier, glow)


# variantes de bota por nível (0..5): cada nível liga uma combinação diferente
BOOT_VARIANTS = [
    {"straps": 1, "cuff": 0.1, "toe": False, "knee": False, "spikes": 0, "wing": False},
    {"straps": 2, "cuff": 0.13, "toe": True, "knee": False, "spikes": 0, "wing": False},
    {"straps": 3, "cuff": 0.16, "toe": False, "knee": True, "spikes": 0, "wing": False},
    {"straps": 2, "cuff": 0.18, "toe": True, "knee": True, "spikes": 1, "wing": False},
    {"straps": 1, "cuff": 0.2, "toe": True, "knee": False, "spikes": 2, "wing": True},
    {"straps": 3, "cuff": 0.22, "toe": True, "knee": True, "spikes": 2, "wing": True},
]
LEVELS = [5, 10, 15, 20, 25, 30]


def boots(ck, base, mats, P, blades, tier, glow):
    """Botas do conjunto: Lâminas = enroladas em faixas com cravos; Duelista = cano dobrado com esporas. Variam por nível."""
    V = Vector
    rig, body, j = base["rig"], base["body"], base["j"]
    t, t2, gold, dark, leather, metal = mats["tint"], mats["tint2"], mats["trim"], mats["dark"], mats["leather"], mats["metal"]
    bv = BOOT_VARIANTS[tier]
    ck.armor_piece(body, rig, P + "boots_shell", "boots", dark if blades else leather, 0.022, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        an = V(j["ankle" + s])
        top = bv["cuff"]
        k = []
        if blades:                                   # faixas cruzadas subindo pela canela
            for i in range(bv["straps"] + 1):
                z = 0.02 + i * (top / (bv["straps"] + 1))
                k.append(ck.tube(P + "boots_wrap%s_%d" % (tag, i), an + V((0, 0, z)), an + V((0, 0, z + 0.022)), 0.078 + i * 0.003, 0.078 + i * 0.003, t2 if i % 2 else t, 12))
        else:                                        # cano dobrado na altura do nível, fivelas
            k.append(ck.tube(P + "boots_fold" + tag, an + V((0, 0, top)), an + V((0, 0, top + 0.06)), 0.09, 0.1 + tier * 0.004, t, 12))
            for i in range(bv["straps"]):
                z = 0.03 + i * 0.045
                k += [ck.tube(P + "boots_strap%s_%d" % (tag, i), an + V((0, 0, z)), an + V((0, 0, z + 0.016)), 0.081, 0.081, leather if i % 2 else t2, 12),
                      ck.box(P + "boots_buckle%s_%d" % (tag, i), (0.024, 0.01, 0.02), an + V((sx * 0.07, -0.03, z + 0.008)), gold, 0.003)]
        if bv["knee"]:                               # joelheira
            k.append(ck.ball(P + "boots_knee" + tag, 0.05, an + V((0, -0.06, top + 0.08)), metal if blades else t2, (1.0, 0.6, 1.1)))
        for i in range(bv["spikes"]):                # cravos na canela (Lâminas) / esporas no calcanhar (Duelista)
            if blades:
                k.append(ck.tube(P + "boots_spike%s_%d" % (tag, i), an + V((0, -0.07, 0.05 + i * 0.05)), an + V((0, -0.13, 0.08 + i * 0.05)), 0.016, 0.002, metal, 6))
            else:
                k.append(ck.tube(P + "boots_spur%s_%d" % (tag, i), an + V((sx * 0.02 * i, 0.07, 0.01)), an + V((sx * 0.03 * i, 0.13, 0.0)), 0.012, 0.004, gold, 6))
        if bv["wing"]:                               # asinha no tornozelo
            k.append(ck.blade(P + "boots_wing" + tag, an + V((sx * 0.07, 0.01, 0.06)), an + V((sx * 0.13, 0.06, 0.14)), 0.06, 0.012, glow or t2, (0, 1, 0), 0.3))
        ck._rigid(k, rig, "shin" + s)
        if bv["toe"]:                                # biqueira de metal
            ck._rigid([ck.ball(P + "boots_toe" + tag, 0.045, V(j["toe" + s]) if ("toe" + s) in j else an + V((0, -0.1, -0.04)), metal if blades else gold, (1.0, 1.2, 0.6))], rig,
                      "foot" + s if ("foot" + s) in rig.data.bones else "shin" + s)


# ---------------------------------------------------------------------------
# Armas: um par por conjunto (as duas mãos usam o mesmo desenho). dagger: lâmina curta para a frente; sword: florete/sabre fino.
# shape: straight | leaf | kris (ondulada) | fang (larga na ponta) ; guard: bar | hook | ring | cup | swept ; core = filete de veneno/brilho
ASS_WEAPONS = {
    "ass_l5": {"type": "dagger", "shape": "straight", "guard": "bar"},
    "ass_l10": {"type": "dagger", "shape": "leaf", "guard": "bar", "core": True},
    "ass_l15": {"type": "dagger", "shape": "kris", "guard": "hook", "core": True},
    "ass_l20": {"type": "dagger", "shape": "fang", "guard": "hook", "dark": True, "core": True},
    "ass_l25": {"type": "dagger", "shape": "kris", "guard": "hook", "dark": True, "core": True, "gem": True},
    "ass_l30": {"type": "dagger", "shape": "fang", "guard": "hook", "dark": True, "core": True, "gem": True},
    "ass_d5": {"type": "sword", "shape": "straight", "guard": "bar"},
    "ass_d10": {"type": "sword", "shape": "straight", "guard": "ring"},
    "ass_d15": {"type": "sword", "shape": "leaf", "guard": "cup"},
    "ass_d20": {"type": "sword", "shape": "straight", "guard": "swept", "core": True},
    "ass_d25": {"type": "sword", "shape": "fang", "guard": "cup", "gem": True, "core": True},
    "ass_d30": {"type": "sword", "shape": "straight", "guard": "swept", "gem": True, "core": True},
    # Corsário: sabre de abordagem (cutelo largo na ponta, guarda de concha/cesto) na direita; a pistola é CORSAIR_PISTOLS
    "ass_c5": {"type": "sword", "shape": "cutlass", "guard": "ring"},
    "ass_c10": {"type": "sword", "shape": "cutlass", "guard": "cup", "gem": True},
    "ass_c15": {"type": "sword", "shape": "cutlass", "guard": "swept"},
    "ass_c20": {"type": "sword", "shape": "cutlass", "guard": "cup", "core": True, "gem": True},
    "ass_c25": {"type": "sword", "shape": "cutlass", "guard": "swept", "dark": True, "core": True},
    "ass_c30": {"type": "sword", "shape": "cutlass", "guard": "swept", "gem": True, "core": True},
}
SHAPES = {"straight": (1.0, 0.85, 0.0), "leaf": (0.8, 1.25, 0.0), "kris": (1.0, 0.9, 1.0), "fang": (0.9, 1.45, 0.0),
          "cutlass": (1.05, 1.7, 0.0)}   # base, ponta, onda


def build_weapon(ck, base, mats, style, cfg, hand):
    """Adaga ou espada do conjunto na mão (main = direita, off = esquerda), 1 malha."""
    import paladin_sets
    V = Vector
    tag = ".R" if hand == "main" else ".L"
    g = V(ck.hand_center(base, tag))
    if hand == "off":                                # par misto (Trapaceiro): a mão esquerda tem tipo/forma/guarda próprios
        cfg = dict(cfg, type=cfg.get("off_type", cfg["type"]), shape=cfg.get("off_shape", cfg["shape"]), guard=cfg.get("off_guard", cfg["guard"]))
    wt = cfg["type"]
    dag = wt == "dagger"
    fwd = (V((0, -1, 0.3)) if dag else V((0, -0.55, 0.83))).normalized()
    side = V((1, 0, 0))
    ridge = fwd.cross(side).normalized()
    t, t2, gold = mats["tint"], mats["tint2"], mats["trim"]
    metal = mats["dark"] if cfg.get("dark") else mats["metal"]
    b0, b1, wave = SHAPES[cfg["shape"]]
    L, G = (0.27, 0.055) if dag else (0.66, 0.08)
    L *= cfg.get("long", 1.0)
    w = 0.034 if dag else 0.026
    n = "w_%s_%s_" % (style, hand)
    start = G + 0.025
    parts = [paladin_sets._blade(ck, n + "blade", g, fwd, side, start, L, w * b0, w * b1, 0.08 if dag else 0.1, 0.013, wave * 0.01, metal)]
    if cfg.get("core"):
        gm = ck.mat("m_ass_wpn_glow_%s" % ("v" if dag else "d"), (0.5, 1.0, 0.35) if dag else (1.0, 0.85, 0.55), 0.3, 2.3)
        if cfg.get("glow") == "tint":                # Ato II: o jogo pinta o filete com a cor do nível (KitModel, material tint_glow)
            import berserker_sets
            gm = berserker_sets._tint_glow(ck)
        for sg in (-1, 1):
            parts.append(paladin_sets._blade(ck, n + "core_%d" % sg, g + ridge * sg * 0.011, fwd, side, start + 0.02, L * 0.8, w * 0.3, w * 0.25, 0.03, 0.003, 0.0, gm))
    parts.append(ck.tube(n + "grip", g - fwd * G, g + fwd * G, 0.021, 0.021, mats["leather"], 8))
    if cfg.get("ring"):                              # pomo em argola (kunai)
        parts.append(ck.tube(n + "pommel", g - fwd * (G + 0.045) - ridge * 0.008, g - fwd * (G + 0.045) + ridge * 0.008, 0.042, 0.042, metal, 10))
    elif cfg.get("skull"):                           # pomo de caveira
        parts += [ck.ball(n + "pommel", 0.042, g - fwd * (G + 0.03), bone_mat(ck), (1, 0.9, 1)),
                  ck.ball(n + "pommel_jaw", 0.026, g - fwd * (G + 0.062), bone_mat(ck), (1, 0.8, 0.8))]
    else:
        parts.append(ck.ball(n + "pommel", 0.03 if dag else 0.036, g - fwd * (G + 0.025), gold))
    for k in range(2 if dag else 3):
        z = -G + (k + 0.5) * 2 * G / (2 if dag else 3)
        parts.append(ck.tube(n + "wrap_%d" % k, g + fwd * (z - 0.006), g + fwd * (z + 0.006), 0.025, 0.025, t2, 8))
    gc = g + fwd * (G + 0.012)
    gd = cfg["guard"]
    if gd in ("bar", "hook", "cup", "swept", "ring"):
        parts.append(ck.tube(n + "guard", gc - side * 0.09, gc + side * 0.09, 0.016, 0.016, gold, 8))
    if gd == "hook":                                 # gancho para trás de um lado (pega a lâmina do inimigo)
        parts.append(ck.blade(n + "hook", gc + side * 0.08, gc + side * 0.13 + fwd * 0.08, 0.03, 0.012, metal, ridge))
    if gd == "cup" or cfg.get("cup"):                # concha em volta da mão
        parts.append(ck.ball(n + "cup", 0.075, gc - fwd * 0.015, t, (1.0, 1.0, 0.45)))
    if gd in ("ring", "swept"):                      # arco da mão: da guarda até o pomo, por fora dos dedos
        pts = [gc + side * 0.0 - ridge * 0.0]
        for i in range(7):
            a = math.pi * i / 6
            pts.append(g + fwd * (G * math.cos(a) * 1.05) + ridge * (math.sin(a) * 0.075))
        for i in range(len(pts) - 1):
            parts.append(ck.tube(n + "bow_%d" % i, pts[i], pts[i + 1], 0.009, 0.009, gold, 6))
    if gd == "swept":                                # aros curvos extras dos dois lados
        for sx in (-1, 1):
            for i in range(5):
                a0, a1 = math.pi * i / 5, math.pi * (i + 1) / 5
                parts.append(ck.tube(n + "swept_%d_%d" % (sx, i), gc + side * sx * 0.05 * (1 + math.sin(a0)) + fwd * 0.05 * (math.cos(a0) - 1),
                                     gc + side * sx * 0.05 * (1 + math.sin(a1)) + fwd * 0.05 * (math.cos(a1) - 1), 0.008, 0.008, gold, 6))
    if cfg.get("gem"):
        for sg in (-1, 1):
            parts.append(ck.ball(n + "gem_%d" % sg, 0.024, gc + ridge * sg * 0.022, t2, (1, 0.6, 1.2)))
    name = ("wpn_main_%s_%s" if hand == "main" else "wpn_off_%s_%s") % (wt, style)
    obj = ck._join(parts, name)
    ck._smooth(obj.data)
    ck.skin_rigid(obj, base["rig"], "hand" + tag)
    return obj


# ---------------------------------------------------------------------------
# Corsário (sabre + pistola): de cima lê-se o CHAPÉU grande (tricórnio de abas viradas, bicorne atravessado, bandana) e a
# CASACA longa aberta na frente com abas largas atrás; faixa colorida na cintura, boldrié cruzado, punhos e canos de bota
# dobrados. Tapa-olho em alguns níveis, dragonas douradas no capitão, papagaio no ombro do Coral.
# head: bandana | tricorn | bicorne | bandana_tricorn | captain | ghost ; plumes: penas no chapéu ; coat: comprimento da casaca
# eyepatch: tapa-olho ; epaulets: dragonas ; parrot: papagaio no ombro ; glow: brilho (fantasma/almirante)
CORSAIR_SETS = {
    "ass_c5": {"head": "bandana", "plumes": 0, "coat": 0.2, "eyepatch": False, "epaulets": False, "tails": 2},
    "ass_c10": {"head": "tricorn", "plumes": 1, "coat": 0.24, "eyepatch": False, "epaulets": False, "tails": 2},
    "ass_c15": {"head": "bandana_tricorn", "plumes": 1, "coat": 0.26, "eyepatch": True, "epaulets": False, "tails": 2, "parrot": True},
    "ass_c20": {"head": "bicorne", "plumes": 2, "coat": 0.3, "eyepatch": False, "epaulets": True, "tails": 3, "glow": (1.0, 0.55, 0.3)},
    "ass_c25": {"head": "ghost", "plumes": 1, "coat": 0.32, "eyepatch": True, "epaulets": True, "tails": 3, "glow": (0.45, 1.0, 0.85)},
    "ass_c30": {"head": "captain", "plumes": 3, "coat": 0.36, "eyepatch": False, "epaulets": True, "tails": 3, "glow": (1.0, 0.85, 0.4)},
}
PARROT = [(0.2, 0.75, 0.3), (0.95, 0.25, 0.2), (0.25, 0.45, 0.95), (1.0, 0.85, 0.2)]


def _open_skirt(ck, name, b, body, rig, material, bottom_z, flare, gap=0.62, segs=20, rows=4):
    """Barra da casaca: como chibi_kit.skirt, mas aberta na frente (some o arco com sin(a) < -gap; a frente é -Y)."""
    import bpy
    top_z = ck.Z["waist"] - 0.02
    r0 = b["waist"] * 1.22
    verts, faces = [], []
    for i in range(rows + 1):
        t = i / rows
        z = top_z + (bottom_z - top_z) * t
        r = r0 * (1.0 + (flare - 1.0) * t ** 1.2)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            verts.append((math.cos(a) * r, math.sin(a) * r * b["depth"] * 1.08 + 0.012 * t, z))
    for i in range(rows):
        for k in range(segs):
            a = 2 * math.pi * (k + 0.5) / segs
            if math.sin(a) < -gap:
                continue
            a0, a1 = i * (segs + 1) + k, i * (segs + 1) + k + 1
            faces.append((a0, a1, a1 + segs + 1, a0 + segs + 1))
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    obj = ck._link(bpy.data.objects.new(name, me))
    sol = obj.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.016
    sub = obj.modifiers.new("sub", "SUBSURF")
    sub.levels = 1
    ck._bake(obj)
    obj.data.materials.append(material)
    ck._smooth(obj.data)
    ck.transfer_weights(obj, body, rig)
    return obj


def _brim(ck, name, c, r_in, size, lift, material, segs=48, thick=0.03, edge=0.0):
    """Aba de tricórnio: anel em volta da copa com três pontas (uma para a frente, -Y). Entre as pontas a borda vira para
    cima (`lift`) e encolhe; nas pontas fica baixa e comprida. `edge` > 0 = só o debrum (faixa fina na borda)."""
    import bpy
    verts, faces = [], []
    for k in range(segs):
        a = math.tau * k / segs
        f = (math.cos(3 * (a + math.pi / 2)) + 1.0) * 0.5          # 1 nas pontas (frente e ±120°), 0 no meio dos lados
        ro = r_in * (1.0 + (size - 1.0) * (0.72 + 0.28 * f))
        ri = ro - edge if edge > 0.0 else r_in
        zo = lift * (1.0 - f) ** 1.3
        zi = zo * 0.85 if edge > 0.0 else 0.0
        verts += [(c.x + math.cos(a) * ri, c.y + math.sin(a) * ri, c.z + zi), (c.x + math.cos(a) * ro, c.y + math.sin(a) * ro, c.z + zo)]
    for k in range(segs):
        i0, i1 = 2 * k, 2 * ((k + 1) % segs)
        faces.append((i0, i1, i1 + 1, i0 + 1))
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    obj = ck._link(bpy.data.objects.new(name, me))
    sol = obj.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 0.0
    ck._bake(obj)
    obj.data.materials.append(material)
    ck._smooth(obj.data)
    return obj


def _tricorn(ck, P, c, r, t, trim, size, upturn=1.0):
    """Tricórnio: copa + aba larga de três pontas (uma para a frente) virada para cima entre elas, com debrum dourado."""
    V = Vector
    base = c + V((0, 0, r * 0.52))
    return [ck._shell(P + "head_crown", c + V((0, 0, r * 0.2)), r * 1.06, 0.5, 0.25, 0.3, 0.035, t),
            _brim(ck, P + "head_brim", base, r * 1.0, size, r * 0.75 * upturn, t, thick=0.035),
            _brim(ck, P + "head_brimtrim", base + V((0, 0, 0.004)), r * 1.0, size + 0.03, r * 0.75 * upturn + 0.006, trim, thick=0.05, edge=r * 0.14)]


def build_corsair(ck, base, mats, style, cfg):
    import bpy
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, gold, wh, dark, leather, metal = mats["tint"], mats["tint2"], mats["trim"], mats["white"], mats["dark"], mats["leather"], mats["metal"]
    glow = ck.mat("m_ass_glow_%d" % int(sum(cfg["glow"]) * 100), cfg["glow"], 0.3, 2.6) if cfg.get("glow") else None
    plume = ck.mat("m_ass_plume", PLUME, 0.85)
    bone = bone_mat(ck)
    P = "arm_%s_" % style
    c = V(base["head_c"])
    r = b["head"]
    hk = cfg["head"]
    tier = LEVELS.index(int(style[5:]))
    # ---------------- cabeça ----------------
    head = []
    hair = bpy.data.materials.get("hair") or t
    if hk != "bandana":                                  # cabelo por baixo do chapéu (cor da classe), rabo preso atrás
        head += [ck._shell(P + "head_hair", c + V((0, r * 0.04, r * 0.02)), r * 1.06, 0.25, -0.75, -0.2, 0.04, hair),
                 ck.strand(P + "head_tail", c + V((0, r * 0.95, -r * 0.1)), r * 0.7, r * 0.28, r * 0.22, hair, taper=0.9, lean=(0.0, 0.5))]
    if hk in ("bandana", "bandana_tricorn"):             # lenço amarrado na cabeça, nó e pontas soltas atrás
        bcol = t if hk == "bandana" else t2
        head += [ck._shell(P + "head_bandana", c + V((0, r * 0.05, r * 0.03)), r * 1.11, 0.36, -0.3, 0.05, 0.03, bcol),
                 ck.ball(P + "head_knot", r * 0.2, c + V((r * 0.25, r * 1.04, r * 0.2)), bcol)]
        for k in range(cfg["tails"]):
            head.append(ck.blade(P + "head_btail_%d" % k, c + V((r * 0.25, r * 1.05, r * 0.15)),
                                 c + V((r * (0.45 + 0.25 * k), r * 1.6, -r * (0.5 + 0.2 * k))), r * 0.28, 0.015, bcol, (1, 0, 0), 0.3))
        if hk == "bandana":                              # brinco de argola
            head.append(ck.tube(P + "head_earring", c + V((r * 0.98, -r * 0.05, -r * 0.35)), c + V((r * 0.98, -r * 0.05, -r * 0.29)), r * 0.13, r * 0.13, gold, 10))
    if hk in ("tricorn", "bandana_tricorn"):
        head += _tricorn(ck, P, c + V((0, 0, r * (0.05 if hk == "bandana_tricorn" else 0.0))), r, t, gold, 1.75)
        head.append(ck.tube(P + "head_band", c + V((0, 0, r * 0.55)), c + V((0, 0, r * 0.68)), r * 1.07, r * 1.05, t2, 24))
    if hk == "captain":                                  # tricórnio enorme de almirante, debrum largo e roseta
        head += _tricorn(ck, P, c + V((0, 0, r * 0.05)), r, t, gold, 2.05, 1.15)
        head += [ck.tube(P + "head_band", c + V((0, 0, r * 0.58)), c + V((0, 0, r * 0.74)), r * 1.09, r * 1.06, gold, 24),
                 ck.ball(P + "head_rosette", r * 0.24, c + V((-r * 0.7, -r * 0.75, r * 0.95)), t2, (1, 0.5, 1)),
                 ck.ball(P + "head_rosette_gem", r * 0.1, c + V((-r * 0.72, -r * 0.84, r * 0.95)), glow or gold, (1, 0.6, 1))]
    if hk == "ghost":                                    # tricórnio rasgado do navio fantasma com caveira na frente
        head += _tricorn(ck, P, c, r, dark, t2, 1.8)
        head += [ck.ball(P + "head_skull", r * 0.2, c + V((0, -r * 1.35, r * 0.95)), bone, (1.0, 0.6, 0.95)),
                 ck.ball(P + "head_skull_jaw", r * 0.12, c + V((0, -r * 1.39, r * 0.8)), bone, (1.0, 0.6, 0.8))]
        for sx in (-1, 1):
            head.append(ck.ball(P + "head_skull_eye_%d" % sx, r * 0.05, c + V((sx * r * 0.07, -r * 1.47, r * 0.98)), glow or dark))
        for k in range(4):                               # rasgos: pontas caídas no fim das abas
            a = math.tau * (k + 0.5) / 4 + math.pi / 4
            p = c + V((math.cos(a) * r * 1.3, math.sin(a) * r * 1.3, r * 0.75))
            head.append(ck.blade(P + "head_rag_%d" % k, p, p + V((math.cos(a) * r * 0.2, math.sin(a) * r * 0.2, -r * 0.45)), r * 0.3, 0.015, dark, (-math.sin(a), math.cos(a), 0), 0.3))
    if hk == "bicorne":                                  # bicorne atravessado: meia-lua alta de orelha a orelha, debrum e roseta
        head += [ck._shell(P + "head_crown", c + V((0, 0, r * 0.12)), r * 1.06, 0.45, 0.2, 0.25, 0.035, t),
                 ck.ball(P + "head_bicorne", r * 1.0, c + V((0, 0, r * 0.82)), t, (2.15, 0.42, 0.85)),
                 ck.ball(P + "head_bicorne_trim", r * 1.02, c + V((0, 0, r * 0.8)), gold, (2.2, 0.36, 0.86)),
                 ck.ball(P + "head_cockade", r * 0.24, c + V((-r * 0.9, -r * 0.42, r * 0.95)), t2, (1, 0.45, 1)),
                 ck.ball(P + "head_cockade_c", r * 0.1, c + V((-r * 0.9, -r * 0.5, r * 0.95)), glow or gold, (1, 0.6, 1))]
    for k in range(cfg["plumes"]):                       # plumas presas de um lado da copa, caindo para trás
        root = c + V((r * 0.75, r * 0.15, r * 0.95))
        tip = c + V((r * (1.35 + 0.12 * k), r * (1.15 + 0.25 * k), r * (1.75 - 0.22 * k)))
        head.append(ck.blade(P + "head_plume_%d" % k, root, tip, r * 0.62, 0.014, plume if k % 2 == 0 else (glow or t2), (1, 0, 0.2), 0.4))
    if cfg.get("eyepatch"):                              # tapa-olho no olho direito + correia em volta da cabeça
        head += [ck.ball(P + "head_patch", r * 0.2, c + V((-r * 0.36, -r * 1.0, r * 0.08)), dark, (1.0, 0.35, 0.85)),
                 ck.tube(P + "head_patch_strap", c + V((0, 0, r * 0.16)), c + V((0, 0, r * 0.22)), r * 1.06, r * 1.06, dark, 24)]
    ck._rigid(head, rig, "head")
    # ---------------- corpo: casaca aberta, abas atrás, babado, boldrié e faixa ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t, 0.013, 0.015, 0.03)
    ck.armor_piece(body, rig, P + "body_legs", "legs", leather if tier % 2 == 0 else dark, 0.008, 0.012)
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    L = cfg["coat"]
    _open_skirt(ck, P + "body_coatskirt", b, body, rig, t, zw - L, 1.55 + 0.1 * tier)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    chest = [ck.box(P + "body_shirt", (0.1, 0.02, 0.24), (0, front + 0.006, zc - 0.02), wh, 0.006)]      # camisa branca aparecendo na abertura
    for k in range(3):                                   # babado (jabô) no pescoço
        chest.append(ck.blade(P + "body_jabot_%d" % k, (0.0, front - 0.004, zn - 0.03 - k * 0.035), ((k - 1) * 0.03, front - 0.03, zn - 0.08 - k * 0.04),
                              0.07 - k * 0.01, 0.012, wh, (1, 0, 0), 0.4))
    for sx in (-1, 1):                                   # lapelas largas dobradas com debrum, botões dourados
        chest += [ck.box(P + "body_lapel_%d" % sx, (0.045, 0.018, 0.26), (sx * 0.075, front - 0.002, zc - 0.02), t2, 0.006),
                  ck.box(P + "body_lapel_trim_%d" % sx, (0.01, 0.02, 0.26), (sx * 0.1, front - 0.006, zc - 0.02), gold, 0.002)]
        for k in range(3):
            chest.append(ck.ball(P + "body_button_%d_%d" % (sx, k), 0.013, (sx * 0.075, front - 0.012, zc + 0.06 - k * 0.07), gold))
    chest.append(ck.tube(P + "body_collar", V((0, 0, zn - 0.04)), V((0, 0, zn + 0.05)), b["chest"] * 0.55, b["chest"] * 0.62, t, 16))
    s0, s1 = V((-0.15, front + 0.005, zc + 0.15)), V((0.15, front * 1.05, zw - 0.02))      # boldrié: ombro direito ao quadril esquerdo
    chest += [ck.tube(P + "body_baldric", s0, s1, 0.02, 0.02, leather, 6),
              ck.tube(P + "body_baldric_b", V((-0.15, back - 0.005, zc + 0.15)), V((0.15, back, zw - 0.02)), 0.02, 0.02, leather, 6),
              ck.box(P + "body_baldric_buckle", (0.045, 0.02, 0.04), s0.lerp(s1, 0.45) + V((0, -0.016, 0)), gold, 0.005)]
    for sx in (-1, 1):                                   # abas compridas da casaca atrás, com debrum
        chest += [ck.blade(P + "body_coattail_%d" % sx, (sx * 0.07, back - 0.01, zw + 0.03), (sx * 0.13, back + 0.08, zw - L - 0.16),
                           0.15, 0.016, t, (1, 0, 0), 0.6),
                  ck.blade(P + "body_coattrim_%d" % sx, (sx * 0.08, back + 0.0, zw - L * 0.7), (sx * 0.135, back + 0.085, zw - L - 0.165),
                           0.155, 0.018, gold, (1, 0, 0), 0.6)]
    if glow:
        chest.append(ck.ball(P + "body_brooch", 0.026, (0.07, front - 0.02, zn - 0.06), glow))
    if cfg.get("parrot"):                                # papagaio no ombro direito (de cima, uma mancha de cor viva)
        pm = [ck.mat("m_ass_parrot_%d" % i, c_, 0.6) for i, c_ in enumerate(PARROT)]
        sh = V(j["shoulder.R"]) + V((-0.03, 0.03, 0.12))
        S = 1.6
        chest += [ck.ball(P + "body_parrot", 0.055 * S, sh + V((0, 0, 0.04 * S)), pm[1], (0.9, 1.0, 1.25)),
                  ck.ball(P + "body_parrot_head", 0.04 * S, sh + V((0, -0.02 * S, 0.11 * S)), pm[1]),
                  ck.tube(P + "body_parrot_beak", sh + V((0, -0.055 * S, 0.11 * S)), sh + V((0, -0.085 * S, 0.09 * S)), 0.016 * S, 0.003, pm[3], 6),
                  ck.blade(P + "body_parrot_wing", sh + V((-0.05 * S, 0.0, 0.07 * S)), sh + V((-0.06 * S, 0.06 * S, -0.02)), 0.06 * S, 0.015, pm[2], (0, 1, 0), 0.4),
                  ck.blade(P + "body_parrot_wing2", sh + V((0.05 * S, 0.0, 0.07 * S)), sh + V((0.06 * S, 0.06 * S, -0.02)), 0.06 * S, 0.015, pm[2], (0, 1, 0), 0.4),
                  ck.blade(P + "body_parrot_tail", sh + V((0, 0.04 * S, 0.0)), sh + V((0, 0.14 * S, -0.12 * S)), 0.05 * S, 0.012, pm[0], (1, 0, 0), 0.3)]
    ck._rigid(chest, rig, "chest")
    sash = ck.tube(P + "body_sash", (0, 0, zw - 0.04), (0, 0, zw + 0.04), b["waist"] * 1.24, b["waist"] * 1.24, t2, 16)      # faixa larga na cintura
    for v in sash.data.vertices:
        v.co.y *= d * 1.08
    ck._smooth(sash.data)
    ck.transfer_weights(sash, body, rig)
    wf = -b["waist"] * d * 1.24
    hips = [ck.ball(P + "body_sash_knot", 0.04, (-0.13, wf * 0.75, zw), t2, (1, 0.8, 1))]
    for k in range(cfg["tails"]):                        # pontas da faixa caindo do lado esquerdo do quadril
        hips.append(ck.blade(P + "body_sash_tail_%d" % k, (-0.13, wf * 0.75, zw - 0.02), (-0.17 - k * 0.03, wf * 0.6, zw - 0.2 - k * 0.05),
                             0.06, 0.012, t2, (0, 1, 0), 0.3))
    hips.append(ck.box(P + "body_holster", (0.05, 0.03, 0.1), (0.15, wf * 0.45, zw - 0.08), leather, 0.01))       # coldre vazio do lado da pistola
    ck._rigid(hips, rig, "hips")
    if cfg.get("epaulets"):                              # dragonas douradas com franja nos dois ombros
        for s, sx in ((".R", -1), (".L", 1)):
            sh = V(j["shoulder" + s])
            pa = [ck.ball(P + "body_epaulet" + s.replace(".", "_"), b["arm"] * 2.0, sh + V((sx * 0.04, 0, 0.05)), gold, (1.15, 1.0, 0.35))]
            for k in range(5):
                pa.append(ck.tube(P + "body_fringe%s_%d" % (s.replace(".", "_"), k), sh + V((sx * 0.1, (k - 2) * 0.025, 0.04)),
                                  sh + V((sx * 0.12, (k - 2) * 0.027, -0.05)), 0.008, 0.006, gold, 4))
            ck._rigid(pa, rig, "upper_arm" + s)
    # ---------------- braços: punho largo virado da casaca ----------------
    for s in (".R", ".L"):
        tag = s.replace(".", "_")
        el, wr = V(j["elbow" + s]), V(j["wrist" + s])
        g = [ck.tube(P + "gloves_cuff" + tag, el.lerp(wr, 0.35), wr + V((0, 0, 0.01)), 0.078, 0.112, t, 14),
             ck.tube(P + "gloves_cuff_rim" + tag, wr + V((0, 0, 0.0)), wr + V((0, 0, 0.018)), 0.114, 0.114, gold, 14),
             ck.tube(P + "gloves_ruffle" + tag, wr - V((0, 0, 0.012)), wr - V((0, 0, 0.03)), 0.07, 0.085, wh, 12)]
        ck._rigid(g, rig, "forearm" + s)
        ck._rigid([ck.ball(P + "gloves_fist" + tag, b["hand"] * 1.22, ck.hand_center(base, s), leather, (1, 1, 1.1))], rig, "hand" + s)
    # ---------------- botas de cano alto dobrado (balde), fivela; cano sobe com o nível ----------------
    ck.armor_piece(body, rig, P + "boots_shell", "boots", dark, 0.022, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        kn, an = V(j["knee" + s]), V(j["ankle" + s])
        top = an.lerp(kn, 0.7 + 0.05 * min(tier, 4))
        k = [ck.tube(P + "boots_bucket" + tag, top - V((0, 0, 0.02)), top + V((0, 0, 0.05)), 0.095, 0.12 + tier * 0.004, leather, 14),
             ck.tube(P + "boots_bucket_rim" + tag, top + V((0, 0, 0.045)), top + V((0, 0, 0.06)), 0.121 + tier * 0.004, 0.121 + tier * 0.004, t2, 14),
             ck.tube(P + "boots_strap" + tag, an + V((0, 0, 0.04)), an + V((0, 0, 0.058)), 0.083, 0.083, leather, 12),
             ck.box(P + "boots_buckle" + tag, (0.026, 0.01, 0.022), an + V((sx * 0.07, -0.03, 0.05)), gold, 0.003)]
        if tier >= 3:
            k.append(ck.tube(P + "boots_spur" + tag, an + V((0, 0.07, 0.02)), an + V((0, 0.13, 0.01)), 0.012, 0.004, gold, 6))
        ck._rigid(k, rig, "shin" + s)


# Pistolas de pederneira (mão esquerda). Coronha na mão, cano saindo da frente do punho.
# barrel: comprimento ; double: dois canos ; bell: boca de bacamarte ; carved: coronha na cor do item ; dark: metal escuro
# skull: caveira no pomo ; gem: pedra no fecho ; glow: filete brilhante no cano
def pistol_parts(ck, n, g, mats, cfg, glow=None):
    """Partes da pistola no eixo das armas do kit: `fwd` = eixo do punho (como o cabo de uma espada), o cano sai
    perpendicular, para a frente (onde aponta o braço esticado)."""
    V = Vector
    fwd = V((0, -0.55, 0.83)).normalized()
    side = V((1, 0, 0))
    bar = -fwd.cross(side).normalized()                  # para a frente/baixo com o braço solto; para o alvo com ele esticado
    t, t2, gold = mats["tint"], mats["tint2"], mats["trim"]
    wood = t if cfg.get("carved") else mats["wood"]
    metal = mats["dark"] if cfg.get("dark") else mats["metal"]
    Lb = cfg.get("barrel", 0.3)
    top = g + fwd * 0.07                                 # culatra (em cima do punho)
    parts = [ck.tube(n + "grip", g - fwd * 0.07 - bar * 0.035, top - bar * 0.01, 0.026, 0.021, wood, 8),
             ck.ball(n + "butt", 0.032, g - fwd * 0.08 - bar * 0.04, mats["dark"] if cfg.get("skull") else gold, (1, 1, 1.2)),
             ck.box(n + "lock", (0.03, 0.07, 0.045), top + bar * 0.01, metal, 0.006),
             ck.tube(n + "stock", top - bar * 0.02 - fwd * 0.012, top + bar * Lb * 0.62 - fwd * 0.012, 0.024, 0.02, wood, 8),
             ck.blade(n + "hammer", top - bar * 0.025 + fwd * 0.015, top - bar * 0.055 + fwd * 0.065, 0.025, 0.012, metal, side),
             ck.tube(n + "guard", g + bar * 0.035 + fwd * 0.0, top + bar * 0.05 - fwd * 0.03, 0.007, 0.007, gold, 6),
             ck.tube(n + "trigger", top + bar * 0.02 - fwd * 0.02, top + bar * 0.025 - fwd * 0.045, 0.006, 0.004, gold, 4)]
    barrels = (-0.018, 0.018) if cfg.get("double") else (0.0,)
    for bx in barrels:
        a = top + side * bx + fwd * 0.006
        parts += [ck.tube(n + "barrel%d" % int(bx * 1000), a - bar * 0.02, a + bar * Lb, 0.019, 0.017, metal, 8),
                  ck.tube(n + "muzzle%d" % int(bx * 1000), a + bar * (Lb - 0.02), a + bar * (Lb + 0.01), 0.04 if cfg.get("bell") else 0.024,
                          0.05 if cfg.get("bell") else 0.026, gold, 10)]
    for k in range(2):
        z = 0.12 + k * 0.1
        parts.append(ck.tube(n + "band%d" % k, top + bar * z - fwd * 0.004, top + bar * (z + 0.016) - fwd * 0.004, 0.028, 0.028, gold, 8))
    if cfg.get("skull"):
        parts.append(ck.ball(n + "skull", 0.03, g - fwd * 0.11 - bar * 0.05, ck.mat("m_ass_beak", (0.9, 0.86, 0.74), 0.6), (1, 0.9, 1)))
    if cfg.get("gem"):
        parts.append(ck.ball(n + "gem", 0.016, top + side * 0.02 + bar * 0.01, t2, (0.5, 1, 1)))
    if glow and cfg.get("glow"):
        parts.append(ck.tube(n + "rune", top + bar * 0.05 + fwd * 0.024, top + bar * (Lb - 0.03) + fwd * 0.024, 0.008, 0.008, glow, 6))
    return parts


def build_pistol(ck, base, mats, style, cfg):
    V = Vector
    g = V(ck.hand_center(base, ".L"))
    glow = ck.mat("m_ass_pistol_glow_g", (0.45, 1.0, 0.85), 0.3, 2.5) if cfg.get("ghost") else ck.mat("m_ass_pistol_glow", (1.0, 0.7, 0.3), 0.3, 2.5)
    if cfg.get("glow") == "tint":                    # Ato II: runa do cano na cor do nível
        import berserker_sets
        glow = berserker_sets._tint_glow(ck)
    obj = ck._join(pistol_parts(ck, "p_%s_" % style, g, mats, cfg, glow), "wpn_off_pistol_%s" % style)
    ck._smooth(obj.data)
    ck.skin_rigid(obj, base["rig"], "hand.L")
    return obj


CORSAIR_PISTOLS = {
    "ass_c5": {"barrel": 0.26},
    "ass_c10": {"barrel": 0.3, "gem": True},
    "ass_c15": {"barrel": 0.24, "bell": True, "carved": True},
    "ass_c20": {"barrel": 0.3, "double": True, "gem": True},
    "ass_c25": {"barrel": 0.32, "dark": True, "skull": True, "glow": True, "ghost": True},
    "ass_c30": {"barrel": 0.34, "double": True, "carved": True, "gem": True, "glow": True},
}


def bone_mat(ck):
    return ck.mat("m_ass_beak", (0.9, 0.86, 0.74), 0.6)


# ---------------------------------------------------------------------------
# Ato II (níveis 35/40/45 + Ápice da build): UM visual novo por build, tema guerra contra a Horda em Monte Kharzun.
# A malha é a mesma nos três níveis; o jogo pinta a cor do item (tint), o destaque (tint2) e as peças acesas (material
# "tint_glow") por nível: GearCatalog.ACT2_VISUALS[...]["colors"/"accents"/"glows"].
#   ass_l35 Lâminas = Sombra da Horda: chapéu de guerra largo (cone, aro aceso) sobre meia-máscara de osso com presas,
#           corpo magro em couro enfaixado, turíbulo de veneno aceso no cinto, DUAS pontas longas de lenço (tint2) nas costas.
#   ass_d35 Duelista = Mestre de Armas: chapéu de cavaleiro com UMA pena enorme (tint2), braço esquerdo blindado (manica),
#           gola alta, casaca justa, duas lâminas de reserva cruzadas nas costas (pomos acesos).
#   ass_c35 Corsário = Costa de Ferro: bicorne grande com caveira (olhos acesos) e debrum de ferro, sobretudo comprido com
#           gola de pele, corrente de âncora na cintura com a âncora pendurada.
FUR_PALE = (0.8, 0.78, 0.74)


def _tilt(objs, pivot, ang):
    """Gira as peças em torno do eixo X que passa por pivot (ang < 0 = frente para cima)."""
    from mathutils import Matrix
    m = Matrix.Rotation(ang, 3, "X")
    for o in objs:
        for v in o.data.vertices:
            v.co = m @ (v.co - pivot) + pivot
    return objs


def build_horde_shadow(ck, base, mats, style):
    """ass_l35 — Sombra da Horda (Lâminas, couro)."""
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, dark, leather, metal = mats["tint"], mats["tint2"], mats["dark"], mats["leather"], mats["metal"]
    bone = bone_mat(ck)
    glow = bs._tint_glow(ck)
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    # ---------------- cabeça: capuz justo, meia-máscara de osso com presas, chapéu de guerra largo inclinado para trás ----------------
    head = [ck._shell(P + "head_hood", c, r * 1.13, 0.3, -1.0, -0.55, 0.035, dark),
            _mask(ck, P + "head_mask", c, r * 1.08, -0.34, bone),
            ck.box(P + "head_mask_slit", (r * 0.5, 0.03, 0.022), c + V((0, -r * 0.9, -r * 0.62)), dark, 0.004)]
    for sx in (-1, 1):
        head += [ck.tube(P + "head_tusk_%d" % sx, c + V((sx * r * 0.34, -r * 0.84, -r * 0.66)), c + V((sx * r * 0.42, -r * 1.04, -r * 0.2)), 0.034, 0.004, bone, 6),
                 ck.ball(P + "head_mask_mark_%d" % sx, r * 0.07, c + V((sx * r * 0.62, -r * 0.83, -r * 0.4)), glow, (0.6, 0.6, 1.6))]
    R0, R1, z0, z1 = r * 1.72, r * 0.12, r * 0.36, r * 1.52

    def on(k, lift=0.0):
        return R0 + (R1 - R0) * k, z0 + (z1 - z0) * k + lift
    hat = [ck.tube(P + "head_hat", c + V((0, 0, z0)), c + V((0, 0, z1)), R0, R1, t, 24),
           ck.tube(P + "head_hat_rim", c + V((0, 0, z0 - 0.014)), c + V((0, 0, z0 + 0.02)), R0 + 0.014, R0 + 0.004, metal, 24)]
    for nm, k0, k1, m_ in (("band", 0.26, 0.42, t2), ("lit", 0.72, 0.8, glow)):
        ra, za = on(k0, 0.007)
        rb, zb = on(k1, 0.007)
        hat.append(ck.tube(P + "head_hat_" + nm, c + V((0, 0, za)), c + V((0, 0, zb)), ra + 0.005, rb + 0.005, m_, 24))
    for k in range(8):                   # nervuras do chapéu
        a = math.tau * (k + 0.5) / 8
        ra, za = on(0.02, 0.01)
        rb, zb = on(0.94, 0.01)
        hat.append(ck.tube(P + "head_hat_rib_%d" % k, c + V((math.cos(a) * ra, math.sin(a) * ra, za)), c + V((math.cos(a) * rb, math.sin(a) * rb, zb)), 0.012, 0.008, dark, 4))
    hat.append(ck.tube(P + "head_hat_tip", c + V((0, 0, z1 - 0.03)), c + V((0, 0, z1 + r * 0.34)), 0.04, 0.004, metal, 6))
    for sx in (-1, 1):                   # talismãs de osso pendurados na aba
        p = c + V((sx * R0 * 0.93, 0, z0 - 0.01))
        hat += [ck.tube(P + "head_hat_cord_%d" % sx, p, p + V((0, 0, -r * 0.3)), 0.006, 0.006, dark, 4),
                ck.tube(P + "head_hat_fang_%d" % sx, p + V((0, 0, -r * 0.28)), p + V((0, 0, -r * 0.62)), 0.026, 0.003, bone, 6)]
    _tilt(hat, c, -0.13)
    ck._rigid(bs._outward(head + hat), rig, "head")
    # ---------------- corpo: couro enfaixado, lenço de duas pontas longas, bandoleira de kunais ----------------
    ck.armor_piece(body, rig, P + "body_vest", "torso", t, 0.012, 0.014, 0.02)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark, 0.008, 0.012)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    chest = [ck.tube(P + "body_scarf", V((0, 0, zn - 0.055)), V((0, 0, zn + 0.045)), b["chest"] * 0.62, b["chest"] * 0.52, t2, 14),
             ck.ball(P + "body_scarf_knot", 0.05, (0.0, back - 0.0, zn - 0.02), t2, (1.3, 0.8, 0.9)),
             ck.tube(P + "body_strap_f", (-0.15, front + 0.02, zc + 0.14), (0.13, -b["waist"] * d - 0.03, zw + 0.03), 0.024, 0.024, leather, 6),
             ck.tube(P + "body_strap_b", (-0.15, back - 0.02, zc + 0.14), (0.13, b["waist"] * d + 0.03, zw + 0.03), 0.024, 0.024, leather, 6)]
    for k in range(3):                   # kunais na bandoleira (argola + lâmina curta)
        p = V((-0.15, front + 0.0, zc + 0.14)).lerp(V((0.13, -b["waist"] * d - 0.045, zw + 0.03)), 0.22 + k * 0.24)
        chest += [ck.blade(P + "body_kunai_%d" % k, p + V((0, -0.012, 0.03)), p + V((0.02, -0.012, -0.075)), 0.036, 0.012, metal, (1, 0, 0), 0.3),
                  ck.ball(P + "body_kunai_ring_%d" % k, 0.016, p + V((-0.004, -0.014, 0.045)), dark)]
    for k in range(2):                   # faixas no tronco
        chest.append(ck.tube(P + "body_wrap_%d" % k, (0.16, front + 0.03, zc + 0.02 - k * 0.07), (-0.02, front + 0.012, zc - 0.05 - k * 0.07), 0.015, 0.015, dark, 6))
    for i, sx in enumerate((-1, 1)):     # pontas do lenço: descem pelas costas em dobras até o joelho
        x = sx * 0.055
        pts = [(x, back - 0.0, zn - 0.03), (x * 1.9, back + 0.09, zn - 0.17), (x * 2.5, back + 0.085, zc - 0.13), (x * 3.1, back + 0.15, zw - 0.08),
               (x * 3.6, back + 0.15, zw - 0.24 - i * 0.04), (x * 4.2, back + 0.23, zw - 0.36 - i * 0.07)]
        chest.append(bs._ribbon(ck, P + "body_tail_%d" % i, pts, (1, 0, 0), [0.085, 0.115, 0.115, 0.105, 0.09, 0.02], 0.014, t2))
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.04, zw + 0.035, 1.18, leather)
    wf = -b["waist"] * d * 1.18
    hips = [ck.box(P + "body_loin_f", (0.11, 0.014, 0.2), (0, wf - 0.012, zw - 0.13), t, 0.004),
            ck.box(P + "body_loin_b", (0.13, 0.014, 0.17), (0, -wf + 0.012, zw - 0.12), dark, 0.004),
            ck.box(P + "body_buckle", (0.05, 0.02, 0.05), (0, wf - 0.02, zw), metal, 0.006)]
    cp = V((b["waist"] * 1.34, -0.03, zw - 0.17))                    # turíbulo de veneno no quadril esquerdo
    hips += [ck.tube(P + "body_censer_chain", (b["waist"] * 1.2, -0.02, zw - 0.02), cp + V((0, 0, 0.06)), 0.007, 0.007, metal, 4),
             ck.ball(P + "body_censer_lit", 0.046, cp, glow, (1, 1, 1.1)),
             ck.tube(P + "body_censer_ring", cp + V((0, 0, -0.011)), cp + V((0, 0, 0.011)), 0.05, 0.05, metal, 10),
             ck.tube(P + "body_censer_cap", cp + V((0, 0, 0.036)), cp + V((0, 0, 0.075)), 0.034, 0.008, metal, 8),
             ck.tube(P + "body_censer_foot", cp + V((0, 0, -0.036)), cp + V((0, 0, -0.085)), 0.028, 0.003, metal, 8)]
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        o = V((math.cos(a) * 0.047, math.sin(a) * 0.047, 0))
        hips.append(ck.tube(P + "body_censer_bar_%d" % k, cp + o + V((0, 0, 0.04)), cp + o + V((0, 0, -0.04)), 0.007, 0.007, metal, 4))
    for k in range(2):                   # frascos no quadril direito
        p = V((-b["waist"] * 1.24, -0.05 + k * 0.075, zw - 0.075))
        hips += [ck.ball(P + "body_vial_%d" % k, 0.03, p, glow, (0.8, 0.8, 1.25)),
                 ck.ball(P + "body_vial_cap_%d" % k, 0.014, p + V((0, 0, 0.045)), dark)]
    ck._rigid(bs._outward(hips), rig, "hips")
    # ---------------- braços: faixas e lâmina de antebraço ----------------
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        el, wr = V(j["elbow" + s]), V(j["wrist" + s])
        g = [ck.tube(P + "gloves_wrap%s_%d" % (tag, k), el.lerp(wr, 0.12 + k * 0.22), el.lerp(wr, 0.26 + k * 0.22), 0.073, 0.075, t2 if k % 2 else dark, 10) for k in range(4)]
        g.append(ck.blade(P + "gloves_fin" + tag, el.lerp(wr, 0.75) + V((sx * 0.07, 0, 0)), el + V((sx * 0.12, 0.03, 0.09)), 0.06, 0.014, metal, (0, 1, 0), 0.35))
        ck._rigid(bs._outward(g), rig, "forearm" + s)
        ck._rigid([ck.ball(P + "gloves_fist" + tag, b["hand"] * 1.22, ck.hand_center(base, s), dark, (1, 1, 1.1))], rig, "hand" + s)
    # ---------------- botas enfaixadas ----------------
    ck.armor_piece(body, rig, P + "boots_shell", "boots", dark, 0.022, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        kn, an = V(j["knee" + s]), V(j["ankle" + s])
        k = [ck.tube(P + "boots_wrap%s_%d" % (tag, i), an + V((0, 0, 0.02 + i * 0.04)), an + V((0, 0, 0.044 + i * 0.04)), 0.079 + i * 0.002, 0.079 + i * 0.002, t2 if i % 2 else t, 12)
             for i in range(4)]
        k += [ck.tube(P + "boots_knee" + tag, kn + V((0, 0, -0.03)), kn + V((0, 0, 0.005)), 0.07, 0.07, leather, 10),
              ck.tube(P + "boots_spike" + tag, an + V((0, -0.07, 0.09)), an + V((0, -0.14, 0.13)), 0.018, 0.002, metal, 6)]
        ck._rigid(bs._outward(k), rig, "shin" + s)


def _cav_brim(ck, name, c, r_in, size, lift, material, segs=40, thick=0.03):
    """Aba de chapéu de cavaleiro: larga e chata, com o lado esquerdo (+X) preso para cima."""
    import bpy
    verts, faces = [], []
    for k in range(segs):
        a = math.tau * k / segs
        f = max(0.0, math.cos(a)) ** 2
        ro = r_in * (1.0 + (size - 1.0) * (1.0 - 0.42 * f))
        verts += [(c.x + math.cos(a) * r_in, c.y + math.sin(a) * r_in, c.z), (c.x + math.cos(a) * ro, c.y + math.sin(a) * ro, c.z + lift * f)]
    for k in range(segs):
        i0, i1 = 2 * k, 2 * ((k + 1) % segs)
        faces.append((i0, i1, i1 + 1, i0 + 1))
    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    obj = ck._link(bpy.data.objects.new(name, me))
    sol = obj.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 0.0
    ck._bake(obj)
    obj.data.materials.append(material)
    ck._smooth(obj.data)
    return obj


def build_arms_master(ck, base, mats, style):
    """ass_d35 — Mestre de Armas (Duelista, couro)."""
    import bpy
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, gold, dark, leather, metal = mats["tint"], mats["tint2"], mats["trim"], mats["dark"], mats["leather"], mats["metal"]
    plume = ck.mat("m_ass_plume", PLUME, 0.85)
    glow = bs._tint_glow(ck)
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    hair = bpy.data.materials.get("hair") or t
    # ---------------- cabeça: chapéu de cavaleiro de aba larga presa de um lado, UMA pena enorme caindo para trás ----------------
    hz = c + V((0, 0, r * 0.52))
    head = [ck._shell(P + "head_hair", c + V((0, r * 0.04, r * 0.02)), r * 1.06, 0.25, -0.75, -0.2, 0.04, hair),
            ck.strand(P + "head_tuft", c + V((0, r * 0.75, -r * 0.2)), r * 0.7, r * 0.3, r * 0.22, hair, taper=0.9, lean=(0.0, 0.9)),
            ck._shell(P + "head_crown", c + V((0, 0, r * 0.2)), r * 1.04, 0.5, 0.25, 0.3, 0.035, t),
            _cav_brim(ck, P + "head_brim", hz, r * 0.98, 1.85, r * 0.85, t),
            ck.tube(P + "head_band", c + V((0, 0, r * 0.56)), c + V((0, 0, r * 0.72)), r * 1.06, r * 1.02, t2, 24),
            ck.ball(P + "head_pin", r * 0.13, c + V((r * 1.08, -r * 0.2, r * 0.82)), glow, (0.6, 1, 1)),
            ck.ball(P + "head_pin_rim", r * 0.17, c + V((r * 1.05, -r * 0.2, r * 0.82)), gold, (0.4, 1, 1))]
    fp = [c + V((r * 0.98, -r * 0.3, r * 0.8)), c + V((r * 1.05, r * 0.45, r * 1.42)), c + V((r * 0.8, r * 1.3, r * 1.72)),
          c + V((r * 0.38, r * 2.1, r * 1.5)), c + V((-r * 0.05, r * 2.75, r * 0.95))]
    head += [bs._ribbon(ck, P + "head_feather", fp, (1, 0, 0.45), [r * 0.22, r * 0.62, r * 0.78, r * 0.62, r * 0.06], 0.03, t2),
             bs._ribbon(ck, P + "head_quill", [p + V((0, 0, 0.02)) for p in fp], (1, 0, 0.45), [r * 0.06, r * 0.08, r * 0.08, r * 0.06, r * 0.02], 0.034, plume)]
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo: casaca justa de gola alta, botões em duas fileiras, saia aberta, lâminas cruzadas nas costas ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t, 0.013, 0.015, 0.025)
    ck.armor_piece(body, rig, P + "body_legs", "legs", leather, 0.008, 0.012)
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    _open_skirt(ck, P + "body_coatskirt", b, body, rig, t, zw - 0.27, 1.45, gap=0.35)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    chest = [ck.tube(P + "body_collar", V((0, 0, zn - 0.04)), V((0, 0, zn + 0.085)), b["chest"] * 0.55, b["chest"] * 0.66, t, 16),
             ck.tube(P + "body_collar_rim", V((0, 0, zn + 0.075)), V((0, 0, zn + 0.1)), b["chest"] * 0.67, b["chest"] * 0.68, t2, 16),
             ck.box(P + "body_plastron", (0.12, 0.018, 0.25), (0, front - 0.0, zc - 0.01), t2, 0.006),
             ck.ball(P + "body_brooch", 0.028, (0, front - 0.02, zn - 0.075), glow)]
    for sx in (-1, 1):
        for k in range(3):
            chest.append(ck.ball(P + "body_button_%d_%d" % (sx, k), 0.015, (sx * 0.045, front - 0.012, zc + 0.07 - k * 0.07), gold))
    for i, sx in enumerate((-1, 1)):     # duas espadas de reserva em bainha, cruzadas: os punhos sobem por trás dos ombros
        p0 = V((-sx * 0.21, back + 0.045 + i * 0.035, zw - 0.12))
        p1 = V((sx * 0.27, back + 0.075 + i * 0.035, zn + 0.21))
        ax = (p1 - p0).normalized()
        perp = ax.cross(V((0, 1, 0))).normalized()
        m1 = p0.lerp(p1, 0.7)
        chest += [ck.tube(P + "body_scab_%d" % i, p0, m1, 0.02, 0.027, dark, 6),
                  ck.tube(P + "body_scab_tip_%d" % i, p0 - ax * 0.035, p0 + ax * 0.02, 0.006, 0.023, gold, 6),
                  ck.tube(P + "body_scab_mouth_%d" % i, m1 - ax * 0.025, m1 + ax * 0.01, 0.031, 0.031, gold, 6),
                  ck.tube(P + "body_spare_guard_%d" % i, m1 + ax * 0.025 - perp * 0.075, m1 + ax * 0.025 + perp * 0.075, 0.014, 0.014, gold, 6),
                  ck.tube(P + "body_spare_grip_%d" % i, m1 + ax * 0.03, p1, 0.018, 0.018, leather, 6),
                  ck.ball(P + "body_spare_pommel_%d" % i, 0.034, p1 + ax * 0.01, glow)]
    chest.append(ck.tube(P + "body_spare_strap", (-0.16, front + 0.02, zc + 0.15), (0.14, -b["waist"] * d - 0.03, zw + 0.04), 0.02, 0.02, leather, 6))
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_sash", zw - 0.04, zw + 0.04, 1.22, t2)
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_sash_knot", 0.042, (-0.13, wf * 0.72, zw), t2, (1, 0.8, 1)),
            ck.box(P + "body_buckle", (0.055, 0.02, 0.055), (0.02, wf - 0.012, zw), gold, 0.008),
            ck.ball(P + "body_buckle_gem", 0.018, (0.02, wf - 0.028, zw), glow)]
    for k in range(2):
        hips.append(ck.blade(P + "body_sash_tail_%d" % k, (-0.13, wf * 0.72, zw - 0.02), (-0.17 - k * 0.035, wf * 0.58, zw - 0.25 - k * 0.05), 0.065, 0.012, t2, (0, 1, 0), 0.3))
    ck._rigid(bs._outward(hips), rig, "hips")
    # ombro direito: dragona; esquerdo: manica (lâminas em escada + guarda de pescoço)
    sh = V(j["shoulder.R"])
    pa = [ck.ball(P + "body_epaulet", b["arm"] * 2.1, sh + V((-0.05, 0, 0.05)), t2, (1.15, 1.0, 0.4))]
    for k in range(5):
        pa.append(ck.tube(P + "body_fringe_%d" % k, sh + V((-0.1, (k - 2) * 0.025, 0.04)), sh + V((-0.13, (k - 2) * 0.027, -0.04)), 0.008, 0.006, gold, 4))
    ck._rigid(bs._outward(pa), rig, "upper_arm.R")
    sh = V(j["shoulder.L"])
    pa = []
    for k in range(3):
        pa.append(ck.ball(P + "body_manica_%d" % k, b["arm"] * (2.75 - k * 0.22), sh + V((0.05 + k * 0.028, 0, 0.075 - k * 0.062)), metal if k % 2 == 0 else t, (1.15, 1.12, 0.45)))
    pa += [ck.blade(P + "body_manica_guard", sh + V((-0.035, 0, 0.07)), sh + V((0.0, 0, 0.27)), 0.24, 0.022, metal, (0, 1, 0), 0.62),
           ck.ball(P + "body_manica_gem", 0.028, sh + V((0.15, -0.03, 0.06)), glow, (0.6, 1.0, 1.2))]
    ck._rigid(bs._outward(pa), rig, "upper_arm.L")
    # ---------------- braços: direita = punho de esgrima; esquerda = braçal de placas ----------------
    el, wr = V(j["elbow.R"]), V(j["wrist.R"])
    ck._rigid(bs._outward([ck.tube(P + "gloves_cuff_R", el.lerp(wr, 0.4), wr + V((0, 0, 0.01)), 0.078, 0.108, t, 14),
                           ck.tube(P + "gloves_cuff_rim_R", wr + V((0, 0, 0.0)), wr + V((0, 0, 0.018)), 0.11, 0.11, gold, 14)]), rig, "forearm.R")
    ck._rigid([ck.ball(P + "gloves_fist_R", b["hand"] * 1.22, ck.hand_center(base, ".R"), leather, (1, 1, 1.1))], rig, "hand.R")
    el, wr = V(j["elbow.L"]), V(j["wrist.L"])
    g = [ck.ball(P + "gloves_cop_L", 0.07, el + V((0.02, 0.02, 0)), metal, (1.0, 1.0, 0.9)),
         ck.tube(P + "gloves_cop_spike_L", el + V((0.04, 0.04, 0)), el + V((0.08, 0.13, 0.03)), 0.028, 0.003, metal, 6)]
    for k in range(3):
        g += [ck.tube(P + "gloves_lame_L_%d" % k, el.lerp(wr, 0.12 + k * 0.29), el.lerp(wr, 0.38 + k * 0.29), 0.088 - k * 0.003, 0.08 - k * 0.002, metal, 10),
              ck.tube(P + "gloves_lame_rim_L_%d" % k, el.lerp(wr, 0.36 + k * 0.29), el.lerp(wr, 0.41 + k * 0.29), 0.09 - k * 0.003, 0.09 - k * 0.003, t, 10)]
    ck._rigid(bs._outward(g), rig, "forearm.L")
    ck._rigid([ck.ball(P + "gloves_fist_L", b["hand"] * 1.36, ck.hand_center(base, ".L"), metal, (1, 1, 1.1))], rig, "hand.L")
    # ---------------- botas de cano dobrado, joelheira de ferro na esquerda ----------------
    ck.armor_piece(body, rig, P + "boots_shell", "boots", leather, 0.022, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        kn, an = V(j["knee" + s]), V(j["ankle" + s])
        top = an.lerp(kn, 0.8)
        k = [ck.tube(P + "boots_fold" + tag, top - V((0, 0, 0.02)), top + V((0, 0, 0.05)), 0.09, 0.118, t, 12),
             ck.tube(P + "boots_fold_rim" + tag, top + V((0, 0, 0.045)), top + V((0, 0, 0.06)), 0.12, 0.12, gold, 12),
             ck.tube(P + "boots_strap" + tag, an + V((0, 0, 0.04)), an + V((0, 0, 0.058)), 0.082, 0.082, t2, 12),
             ck.box(P + "boots_buckle" + tag, (0.026, 0.01, 0.022), an + V((sx * 0.07, -0.03, 0.05)), gold, 0.003),
             ck.tube(P + "boots_spur" + tag, an + V((0, 0.07, 0.02)), an + V((0, 0.13, 0.01)), 0.012, 0.004, gold, 6)]
        if s == ".L":
            k.append(ck.ball(P + "boots_knee" + tag, 0.062, kn + V((0, -0.065, 0.02)), metal, (1.0, 0.6, 1.1)))
        ck._rigid(bs._outward(k), rig, "shin" + s)


def build_iron_coast(ck, base, mats, style):
    """ass_c35 — Costa de Ferro (Corsário, couro)."""
    import bpy
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    t, t2, dark, leather, metal = mats["tint"], mats["tint2"], mats["dark"], mats["leather"], mats["metal"]
    bone = bone_mat(ck)
    fur = ck.mat("m_ass_fur_pale", FUR_PALE, 0.95)
    glow = bs._tint_glow(ck)
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    hair = bpy.data.materials.get("hair") or t
    # ---------------- cabeça: bicorne grande atravessado, debrum de ferro, caveira de olhos acesos, crista de penas (tint2) ----------------
    head = [ck._shell(P + "head_hair", c + V((0, r * 0.04, r * 0.02)), r * 1.06, 0.25, -0.75, -0.2, 0.04, hair),
            ck.strand(P + "head_tail", c + V((0, r * 0.95, -r * 0.1)), r * 0.7, r * 0.28, r * 0.22, hair, taper=0.9, lean=(0.0, 0.5)),
            ck._shell(P + "head_crown", c + V((0, 0, r * 0.12)), r * 1.07, 0.45, 0.2, 0.25, 0.035, t),
            ck.ball(P + "head_bicorne", r * 1.0, c + V((0, 0, r * 1.0)), t, (2.05, 0.5, 1.2)),
            ck.ball(P + "head_bicorne_trim", r * 1.02, c + V((0, 0, r * 0.97)), metal, (2.1, 0.4, 1.17)),
            ck.ball(P + "head_bicorne_crest", r * 1.0, c + V((0, r * 0.02, r * 1.02)), t2, (1.88, 0.17, 1.33)),      # fio de cima na cor de destaque
            ck.ball(P + "head_skull", r * 0.27, c + V((0, -r * 0.5, r * 1.3)), bone, (1.0, 0.6, 0.95)),
            ck.ball(P + "head_skull_jaw", r * 0.16, c + V((0, -r * 0.55, r * 1.07)), bone, (1.0, 0.6, 0.8))]
    for sx in (-1, 1):
        head += [ck.ball(P + "head_skull_eye_%d" % sx, r * 0.08, c + V((sx * r * 0.1, -r * 0.65, r * 1.34)), glow),
                 ck.tube(P + "head_crossbone_%d" % sx, c + V((-sx * r * 0.45, -r * 0.5, r * 0.98)), c + V((sx * r * 0.45, -r * 0.52, r * 1.6)), 0.024, 0.024, bone, 6)]
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo: sobretudo fechado, gola de pele, pelerine nos ombros, corrente de âncora ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t, 0.015, 0.016, 0.03)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark, 0.008, 0.012)
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    _open_skirt(ck, P + "body_coatskirt", b, body, rig, t, zw - 0.4, 1.75, gap=0.8)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    chest = bs._fur_ring(ck, P, "body_fur", (0, 0.01, zn - 0.045), b["chest"] * 0.76, 14, 0.085, fur)
    for sx in (-1, 1):                   # lapelas largas (tint2) e duas fileiras de botões de ferro
        chest += [ck.box(P + "body_lapel_%d" % sx, (0.075, 0.018, 0.2), (sx * 0.06, front - 0.004, zc + 0.01), t2, 0.006)]
        for k in range(3):
            chest.append(ck.ball(P + "body_button_%d_%d" % (sx, k), 0.017, (sx * 0.075, front - 0.016, zc + 0.07 - k * 0.07), metal))
    chest += [ck.ball(P + "body_clasp", 0.03, (0, front - 0.03, zn - 0.085), glow),
              ck.tube(P + "body_clasp_chain", (-0.07, front - 0.022, zn - 0.08), (0.07, front - 0.022, zn - 0.08), 0.008, 0.008, metal, 4),
              ck.box(P + "body_back_vent", (0.02, 0.014, 0.2), (0, back - 0.008, zc - 0.02), dark, 0.003)]
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.035, zw + 0.03, 1.24, dark)
    rw = b["waist"] * 1.3
    hips = []
    for k in range(16):                  # corrente de âncora: elos grossos alternados
        a = math.tau * k / 16
        p = V((math.cos(a) * rw, math.sin(a) * rw * d * 1.08, zw + (0.006 if k % 2 else -0.006)))
        tan = V((-math.sin(a), math.cos(a) * d * 1.08, 0)).normalized()
        hips.append(ck.tube(P + "body_link_%d" % k, p - tan * 0.026, p + tan * 0.026, 0.019 if k % 2 else 0.015, 0.019 if k % 2 else 0.015, metal, 6))
    wf = -rw * d * 1.08
    ap = V((0.1, wf * 0.86 - 0.012, zw - 0.05))                      # âncora pendurada na frente, do lado esquerdo
    hips += [ck.tube(P + "body_anchor_ring", ap + V((0, 0, 0.0)), ap + V((0, -0.012, 0.0)), 0.026, 0.026, metal, 8),
             ck.tube(P + "body_anchor_shank", ap + V((0, -0.006, -0.02)), ap + V((0, -0.006, -0.2)), 0.013, 0.016, metal, 6),
             ck.tube(P + "body_anchor_stock", ap + V((-0.055, -0.006, -0.05)), ap + V((0.055, -0.006, -0.05)), 0.011, 0.011, metal, 6),
             ck.ball(P + "body_anchor_gem", 0.02, ap + V((0, -0.022, -0.05)), glow)]
    for sx in (-1, 1):
        hips += bs._tusk(ck, P + "body_anchor_fluke_%d" % sx, ap + V((0, -0.006, -0.2)), ap + V((sx * 0.085, -0.006, -0.13)), (sx * 0.02, 0, -0.035), 0.017, metal, 3, 6)
        hips.append(ck.blade(P + "body_anchor_tip_%d" % sx, ap + V((sx * 0.07, -0.006, -0.16)), ap + V((sx * 0.1, -0.006, -0.1)), 0.045, 0.012, metal, (0, 1, 0), 0.4))
    hips.append(ck.box(P + "body_holster", (0.05, 0.03, 0.1), (0.17, wf * 0.3, zw - 0.09), leather, 0.01))
    hips.append(ck.ball(P + "body_sash_knot", 0.04, (-0.14, wf * 0.7, zw - 0.045), t2, (1, 0.8, 1)))
    for k in range(2):
        hips.append(ck.blade(P + "body_sash_tail_%d" % k, (-0.14, wf * 0.7, zw - 0.06), (-0.18 - k * 0.03, wf * 0.58, zw - 0.27 - k * 0.05), 0.065, 0.012, t2, (0, 1, 0), 0.3))
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):                 # pelerine curta em cada ombro com dragona de ferro
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pa = [ck.ball(P + "body_cape" + tag, b["arm"] * 2.7, sh + V((sx * 0.05, 0, 0.035)), t, (1.2, 1.18, 0.52)),
              ck.ball(P + "body_cape_rim" + tag, b["arm"] * 2.78, sh + V((sx * 0.055, 0, 0.0)), t2, (1.22, 1.2, 0.14)),
              ck.ball(P + "body_epaulet" + tag, b["arm"] * 1.5, sh + V((sx * 0.08, 0, 0.1)), metal, (1.2, 1.0, 0.4)),
              ck.ball(P + "body_epaulet_gem" + tag, 0.024, sh + V((sx * 0.1, 0, 0.125)), glow)]
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    # ---------------- braços: punho largo com aro de ferro e pele ----------------
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        el, wr = V(j["elbow" + s]), V(j["wrist" + s])
        g = [ck.tube(P + "gloves_cuff" + tag, el.lerp(wr, 0.3), wr + V((0, 0, 0.01)), 0.08, 0.118, t, 14),
             ck.tube(P + "gloves_cuff_rim" + tag, wr + V((0, 0, 0.0)), wr + V((0, 0, 0.02)), 0.121, 0.121, metal, 14)]
        g += bs._fur_ring(ck, P, "gloves_fur" + tag, el.lerp(wr, 0.32), 0.07, 6, 0.045, fur, 0.01)
        ck._rigid(bs._outward(g), rig, "forearm" + s)
        ck._rigid([ck.ball(P + "gloves_fist" + tag, b["hand"] * 1.24, ck.hand_center(base, s), dark, (1, 1, 1.1))], rig, "hand" + s)
    # ---------------- botas de balde com aro e biqueira de ferro ----------------
    ck.armor_piece(body, rig, P + "boots_shell", "boots", dark, 0.024, 0.016)
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        kn, an = V(j["knee" + s]), V(j["ankle" + s])
        top = an.lerp(kn, 0.9)
        k = [ck.tube(P + "boots_bucket" + tag, top - V((0, 0, 0.03)), top + V((0, 0, 0.05)), 0.094, 0.13, leather, 14),
             ck.tube(P + "boots_bucket_rim" + tag, top + V((0, 0, 0.044)), top + V((0, 0, 0.062)), 0.132, 0.132, metal, 14),
             ck.tube(P + "boots_strap" + tag, an + V((0, 0, 0.04)), an + V((0, 0, 0.06)), 0.084, 0.084, t2, 12),
             ck.box(P + "boots_buckle" + tag, (0.03, 0.012, 0.026), an + V((sx * 0.07, -0.03, 0.05)), metal, 0.003)]
        ck._rigid(bs._outward(k), rig, "shin" + s)
        ck._rigid([ck.ball(P + "boots_toe" + tag, 0.05, V(j["toe" + s]) if ("toe" + s) in j else an + V((0, -0.1, -0.04)), metal, (1.0, 1.2, 0.6))], rig,
                  "foot" + s if ("foot" + s) in rig.data.bones else "shin" + s)


ACT2_SETS = {"ass_l35": build_horde_shadow, "ass_d35": build_arms_master, "ass_c35": build_iron_coast}
# armas do Ato II: filete aceso na cor do nível ("glow": "tint" -> material tint_glow)
ASS_WEAPONS["ass_l35"] = {"type": "dagger", "shape": "kris", "guard": "hook", "dark": True, "core": True, "glow": "tint", "ring": True, "long": 1.22}
ASS_WEAPONS["ass_d35"] = {"type": "sword", "shape": "leaf", "guard": "swept", "cup": True, "core": True, "glow": "tint", "gem": True, "long": 1.08}
ASS_WEAPONS["ass_c35"] = {"type": "sword", "shape": "cutlass", "guard": "cup", "dark": True, "core": True, "glow": "tint", "skull": True, "long": 1.06}
CORSAIR_PISTOLS["ass_c35"] = {"barrel": 0.36, "double": True, "bell": True, "dark": True, "skull": True, "glow": "tint"}


def register(ck):
    import paladin_sets
    for style, fn in ACT2_SETS.items():                    # Ato II: um visual novo por build (35/40/45 + Ápice)
        ck.SET_STYLES[style] = (lambda st, f: (lambda base, mats: (f(ck, base, mats, st), paladin_sets.join_slots("arm_%s_" % st))))(style, fn)
    for style, cfg in CORSAIR_SETS.items():
        ck.SET_STYLES[style] = (lambda st, cf: (lambda base, mats: (build_corsair(ck, base, mats, st, cf), paladin_sets.join_slots("arm_%s_" % st))))(style, cfg)
    for style, cfg in ASS_SETS.items():
        ck.SET_STYLES[style] = (lambda st, cf: (lambda base, mats: (build(ck, base, mats, st, cf), paladin_sets.join_slots("arm_%s_" % st))))(style, cfg)
    for style, cfg in ASS_WEAPONS.items():
        for hand in ("main", "off"):
            if hand == "off" and style in CORSAIR_PISTOLS:          # Corsário: a mão esquerda é a pistola do conjunto
                ck.SET_WEAPONS["%s_off" % style] = (lambda st, cf: (lambda base, mats: build_pistol(ck, base, mats, st, cf)))(style, CORSAIR_PISTOLS[style])
                continue
            ck.SET_WEAPONS["%s_%s" % (style, hand)] = (lambda st, cf, h: (lambda base, mats: build_weapon(ck, base, mats, st, cf, h)))(style, cfg, hand)


# ---------------------------------------------------------------------------
# Ato III (nível 50, GDD ato3-lendarios-50): UM visual novo por build no tema de Lumeria. Malhas no kit extra
# kit_assassin_<sexo>_a3.glb (chibi_kit.A3_STYLES); motivos comuns em lumeria_kit.py.
#   ass_l50 Lâminas = Lágrima de Veneno: capuz justo de seda (tint2, verde-veneno escuro) com crista, máscara de porcelana
#           que chora duas lágrimas compridas (tint_glow, verde-ouro) até o queixo, cauda de duas fitas longas saindo da
#           nuca, frascos de vidro com veneno aceso no cinto e na bandoleira, lâminas de porcelana nos ombros.
def build_venom_tear(ck, base, mats, style):
    """ass_l50 — Lágrima de Veneno (Lâminas)."""
    import lumeria_kit as lk
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = lk.lum_mats(ck, mats)
    t, t2, gold, porc, glow, dark = M["t"], M["t2"], M["gold"], M["porc"], M["glow"], M["dark"]
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    # ---------------- cabeça: capuz justo com crista, máscara chorosa ----------------
    head = [ck._shell(P + "head_hood", c, r * 1.08, -0.85, -0.85, -0.8, 0.035, t2),
            ck.tube(P + "head_band", c + V((0, 0, r * 0.42)), c + V((0, 0, r * 0.53)), r * 1.125, r * 1.08, gold, 18)]
    for k in range(3):                   # crista de três lâminas curtas no alto, caindo para trás
        root = c + V((0, -r * 0.45 + k * r * 0.5, r * (1.0 - k * 0.08)))
        head.append(ck.blade(P + "head_crest%d" % k, root, root + V((0, r * 0.75, r * (0.72 - k * 0.1))), r * 0.62, r * 0.12, porc if k != 1 else gold, (0, 1, -0.5), 0.4))
    head += [ck.ball(P + "head_brow", 1.0, c + V((0, -r * 0.72, r * 0.82)), porc, (r * 0.2, r * 0.1, r * 0.2)),
             ck.ball(P + "head_brow_tear", r * 0.07, c + V((0, -r * 0.8, r * 0.86)), glow, (0.8, 0.6, 1.5))]
    head += lk.mask(ck, P + "head_mask", c + V((0, -r * 1.03, -r * 0.06)), r * 0.72, M, tears=(-1, 1), wide=1.16, tear_len=0.72)
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo: traje justo, lenço, bandoleira de frascos, cauda de fitas ----------------
    ck.armor_piece(body, rig, P + "body_suit", "torso", t, 0.012, 0.014, 0.02)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark, 0.008, 0.012)
    s0, s1 = V((-b["chest"] * 0.85, front + 0.02, zn - 0.08)), V((b["waist"] * 0.95, front - 0.005, zw + 0.07))
    chest = [ck.tube(P + "body_scarf", V((0, 0, zn - 0.07)), V((0, 0, zn + 0.035)), b["chest"] * 0.8, b["chest"] * 0.5, t2, 14),
             ck.tube(P + "body_strap", s0, s1, 0.024, 0.024, dark, 5)]
    for k in range(3):                   # frascos na bandoleira
        chest += lk.vial(ck, P + "body_vial%d" % k, s0.lerp(s1, 0.3 + k * 0.24) + V((0, -0.035, 0.02)), 0.026, M)
    for sx in (-1, 1):                   # cauda: duas fitas longas da nuca até a altura do joelho, abrindo
        p0 = V((sx * 0.04, back + 0.02, zn - 0.02))
        chest.append(lk.silk(ck, P + "body_tail%d" % sx, p0, p0 + V((sx * 0.22, 0.34, -0.62)), (1, 0, 0), 0.085, 0.13, t2, (sx * 0.05, 0.06, 0), 5))
    chest.append(ck.ball(P + "body_tail_knot", 0.05, (0, back + 0.03, zn - 0.03), t2, (1.5, 0.7, 0.8)))
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.04, zw + 0.03, 1.2, gold)
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_buckle", 0.038, (0, wf - 0.012, zw - 0.005), porc, (1.0, 0.5, 1.2)),
            ck.ball(P + "body_buckle_tear", 0.016, (0, wf - 0.032, zw - 0.012), glow, (0.8, 0.6, 1.7))]
    for k, fx in enumerate((-1.0, -0.6, 0.6, 1.0)):       # quatro frascos de veneno no cinto
        x = fx * b["waist"] * 1.05
        y = -math.sqrt(max(0.0, 1.0 - (x / (b["waist"] * 1.26)) ** 2)) * b["waist"] * d * 1.26
        hips += lk.vial(ck, P + "body_belt_vial%d" % k, (x, y - 0.025, zw - 0.035), 0.03, M)
    for sx in (-1, 1):                   # abas de seda no quadril
        hips.append(lk.silk(ck, P + "body_flap%d" % sx, (sx * b["waist"] * 1.18, 0.0, zw - 0.03), (sx * (b["waist"] * 1.18 + 0.07), 0.04, zw - 0.3), (0, 1, 0), 0.15, 0.11, t2, (sx * 0.02, 0, 0), 2))
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):                 # ombros: três lâminas de porcelana sobrepostas, a de cima com fio de ouro
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pa = [ck.ball(P + "body_pad" + tag, b["arm"] * 2.0, sh + V((sx * 0.045, 0, 0.02)), t2, (1.15, 1.1, 0.55))]
        for k in range(3):
            root = sh + V((sx * (0.0 + k * 0.03), 0, 0.085 - k * 0.04))
            pa.append(ck.blade(P + "body_blade%d%s" % (k, tag), root, root + V((sx * (0.27 - k * 0.04), 0.03, 0.07 - k * 0.07)), 0.2 - k * 0.02, 0.026,
                               gold if k == 1 else porc, (0, 1, 0), 0.4))
        pa.append(ck.ball(P + "body_blade_tear" + tag, 0.022, sh + V((sx * 0.1, -0.075, 0.09)), glow, (0.8, 0.6, 1.7)))
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    lk.limbs(ck, base, mats, P, M, "leather", ribbon=0.75, boots_m=dark, fist_m=dark)



#   ass_d50 Duelista = Florete do Espelho: chapéu de aba larga caída de lado (tint2, azul-real) com PLUMA grande de
#           porcelana e ouro, máscara de baile ESPELHADA (dominó de vidro com aro de ouro, cantos em asa, lágrima), casaca
#           com botões de vidro, meia-capa de cinco fitas no ombro esquerdo, espelho no ombro direito.
def build_mirror_foil(ck, base, mats, style):
    """ass_d50 — Florete do Espelho (Duelista)."""
    import lumeria_kit as lk
    import berserker_sets as bs
    import bpy
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = lk.lum_mats(ck, mats)
    t, t2, gold, porc, glow, glass = M["t"], M["t2"], M["gold"], M["porc"], M["glow"], M["glass"]
    leather, dark, ink = M["leather"], M["dark"], M["ink"]
    hair = bpy.data.materials.get("hair") or t
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    wf = -b["waist"] * d * 1.22
    # ---------------- cabeça: cabelo, chapéu de pluma, dominó espelhado ----------------
    up = V((0.26, 0.05, 1.0)).normalized()
    h0 = c + V((0, r * 0.02, r * 0.58))
    hc = c + V((0, r * 0.04, r * 0.02))
    head = [ck._shell(P + "head_hair", hc, r * 1.06, 0.3, -0.45, -0.25, 0.04, hair),
            ck.tube(P + "head_brim", h0, h0 + up * r * 0.08, r * 1.62, r * 1.7, t2, 20),
            ck.tube(P + "head_brim_rim", h0 + up * r * 0.015, h0 + up * r * 0.06, r * 1.73, r * 1.73, gold, 20),
            ck.tube(P + "head_crown", h0 + up * r * 0.07, h0 + up * r * 0.62, r * 0.86, r * 0.74, t2, 14),
            ck.tube(P + "head_hatband", h0 + up * r * 0.1, h0 + up * r * 0.26, r * 0.9, r * 0.88, gold, 14)]
    # cabelo de mosqueteiro: mechas abertas dos lados e na nuca, franja em pontas e um rabo baixo atado com laço de seda,
    # jogado para o ombro esquerdo (a casca lisa sozinha lia como cúpula de elmo debaixo do chapéu)
    head += lk.locks(ck, P + "head_lock", hc, r * 1.06, hair,
                     [(-100, -24, 0.34, 0.36, 0.4), (-68, -30, 0.4, 0.38, 0.42), (-36, -32, 0.3, 0.36, 0.3), (36, -32, 0.3, 0.36, 0.3), (68, -30, 0.4, 0.38, 0.42),
                      (100, -24, 0.34, 0.36, 0.4), (150, 24, 0.16, 0.3, 0.3), (180, 28, 0.18, 0.3, 0.3), (-150, 24, 0.16, 0.3, 0.3)])
    tie = c + V((r * 0.1, r * 1.0, -r * 0.42))
    head += lk.ringlet(ck, P + "head_tail", tie, tie + V((r * 0.95, r * 0.5, -r * 1.25)), r * 0.38, hair, 4)
    head.append(ck.ball(P + "head_tail_knot", r * 0.16, tie + V((0, r * 0.06, r * 0.02)), gold))
    for i, sx in enumerate((-1, 1)):
        head.append(ck.blade(P + "head_tail_bow%d" % i, tie + V((0, r * 0.08, 0)), tie + V((sx * r * 0.6, r * 0.34, r * 0.26)), r * 0.42, r * 0.08, t2, (0, 0.3, 1), 0.6))
    pr = h0 + up * r * 0.3 + V((-r * 0.75, -r * 0.3, 0))    # pluma: presa do lado direito, varre para trás e para cima
    head += [ck.blade(P + "head_plume", pr, pr + V((-r * 0.5, r * 2.0, r * 1.0)), r * 0.85, r * 0.16, porc, (0.4, 0, 1), 0.4),
             ck.blade(P + "head_plume_gold", pr + V((0, 0, -r * 0.1)), pr + V((-r * 0.75, r * 1.55, r * 0.5)), r * 0.55, r * 0.12, gold, (0.4, 0, 1), 0.4),
             ck.blade(P + "head_plume_glow", pr + V((0, 0, r * 0.1)), pr + V((-r * 0.2, r * 1.5, r * 1.25)), r * 0.3, r * 0.1, glow, (0.4, 0, 1), 0.4)]
    # plumas DEITADAS sobre a aba, em leque para trás: de cima a pluma em pé some de perfil e o chapéu lia como cúpula
    for i, (dx, dy, dz, w, m_) in enumerate(((-0.55, 2.3, 0.3, 0.95, porc), (0.5, 2.25, 0.42, 0.8, porc), (-0.1, 2.5, 0.55, 0.6, glow))):
        head.append(ck.blade(P + "head_plume_flat%d" % i, pr + V((r * 0.1, 0, r * 0.12)), pr + V((dx * r, dy * r, dz * r)), r * w, r * 0.14, m_, (1, 0, 0.15), 0.5))
    head += lk.mirror(ck, P + "head_hat_pin", pr + V((-r * 0.1, -r * 0.05, 0)), r * 0.2, M, facing=(-0.8, -0.6, 0.1))
    mz = r * 0.05
    head += [ck.ball(P + "head_domino", 1.0, c + V((0, -r * 0.985, mz)), glass, (r * 0.8, r * 0.17, r * 0.3)),
             ck.ball(P + "head_domino_frame", 1.0, c + V((0, -r * 0.94, mz)), gold, (r * 0.87, r * 0.15, r * 0.37)),
             ck.ball(P + "head_tear", r * 0.055, c + V((r * 0.4, -r * 0.95, mz - r * 0.44)), glow, (0.8, 0.6, 2.2)),
             ck.ball(P + "head_tear_drop", r * 0.08, c + V((r * 0.4, -r * 0.92, mz - r * 0.6)), glow, (1, 0.6, 1.2))]
    for sx in (-1, 1):
        head += [ck.ball(P + "head_slit%d" % sx, r * 0.13, c + V((sx * r * 0.36, -r * 1.12, mz)), ink, (1.4, 0.45, 0.5)),
                 ck.blade(P + "head_wing%d" % sx, c + V((sx * r * 0.7, -r * 0.85, mz)), c + V((sx * r * 1.3, -r * 0.35, mz + r * 0.42)), r * 0.3, r * 0.07, gold, (0, 0, 1), 0.4)]
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo: casaca, botões de vidro, meia-capa de fitas ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t, 0.014, 0.014, 0.03)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark, 0.008, 0.012)
    chest = [ck.tube(P + "body_collar", V((0, 0, zn - 0.05)), V((0, 0, zn + 0.06)), b["chest"] * 0.62, b["chest"] * 0.72, t2, 14),
             ck.ball(P + "body_jabot", 0.05, (0, front - 0.015, zn - 0.085), porc, (1.1, 0.5, 1.3)),
             ck.ball(P + "body_jabot_tear", 0.018, (0, front - 0.04, zn - 0.09), glow, (0.8, 0.6, 1.7))]
    for sx in (-1, 1):                   # duas fileiras de botões de vidro com engaste de ouro
        for k in range(3):
            p = V((sx * b["chest"] * 0.36, front - 0.008 + k * 0.004, zc + 0.06 - k * 0.075))
            chest += [ck.ball(P + "body_button%d_%d" % (sx, k), 0.021, p + V((0, -0.01, 0)), glass), ck.ball(P + "body_button_set%d_%d" % (sx, k), 0.026, p, gold, (1, 0.4, 1))]
    ls_ = V(j["shoulder.L"])
    for k in range(5):                   # meia-capa: cinco fitas do ombro esquerdo, cobrindo o lado e as costas
        a = math.radians(20 + k * 38)    # 20° (frente-esquerda) a 172° (costas)
        dv = V((math.sin(a), -math.cos(a), 0))
        p0 = V((ls_.x * 0.55 + dv.x * 0.07, dv.y * (back - 0.02), zn - 0.03))
        p1 = V((ls_.x * 0.75 + dv.x * 0.3, dv.y * (back + 0.2) + 0.03, zw - 0.02 - (k % 2) * 0.08))
        chest.append(lk.silk(ck, P + "body_cape%d" % k, p0, p1, (-dv.y, dv.x, 0), 0.12, 0.18, t2, dv * 0.03, 4))
    chest += [ck.tube(P + "body_cape_cord", ls_ + V((0.0, -0.1, 0.0)), V((-b["chest"] * 0.7, front + 0.02, zn - 0.07)), 0.012, 0.012, gold, 4)]
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.04, zw + 0.03, 1.2, t2)
    hips = lk.mirror(ck, P + "body_buckle", (0, wf - 0.018, zw - 0.005), 0.042, M)
    for sx in (-1, 1):                   # abas da casaca
        hips.append(lk.silk(ck, P + "body_tail%d" % sx, (sx * 0.07, -wf + 0.01, zw - 0.02), (sx * 0.13, -wf + 0.1, zw - 0.38), (1, 0, 0), 0.13, 0.16, t, (0, 0.03, 0), 3))
        hips.append(lk.silk(ck, P + "body_skirt%d" % sx, (sx * b["waist"] * 1.18, 0.0, zw - 0.03), (sx * (b["waist"] * 1.18 + 0.06), 0.02, zw - 0.26), (0, 1, 0), 0.16, 0.13, t, (sx * 0.02, 0, 0), 2))
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pa = [ck.ball(P + "body_pad" + tag, b["arm"] * 2.2, sh + V((sx * 0.05, 0, 0.02)), t2 if s == ".L" else porc, (1.15, 1.1, 0.6)),
              ck.tube(P + "body_pad_rim" + tag, sh + V((sx * 0.05, 0, -0.03)), sh + V((sx * 0.05, 0, -0.005)), b["arm"] * 2.5, b["arm"] * 2.4, gold, 12)]
        if s == ".R":                    # ombro direito (o do florete): espelho virado para cima
            pa += lk.mirror(ck, P + "body_shoulder_mirror", sh + V((sx * 0.1, 0, 0.1)), 0.1, M, facing=(sx * 0.5, -0.15, 0.85), rays=8)
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    lk.limbs(ck, base, mats, P, M, "leather", ribbon=0.4, mirror=True, boots_m=dark, fist_m=porc)


def _bicorne_flap(ck, name, c, wx, wy, wz, droop, material):
    """Aba em pé do bicorne: meia-lua larga (wx) e fina (wy), de altura wz, com as pontas caindo (droop)."""
    o = ck.ball(name, 1.0, (0, 0, 0), material, (wx, wy, wz))
    c = Vector(c)
    for v in o.data.vertices:
        z = v.co.z if v.co.z > 0 else v.co.z * 0.25
        v.co = Vector((v.co.x, v.co.y, z - (v.co.x / wx) ** 2 * droop)) + c
    return o


def _scallop(ck, name, c, sx, s, M, ribs=5):
    """Concha de vieira em porcelana (ombreira): leque de gomos abrindo para fora e para cima, nervuras de ouro."""
    V = Vector
    c = V(c)
    out = [ck.ball(name + "_hinge", s * 0.34, c, M["gold"], (1, 1, 0.7))]
    for k in range(ribs):
        a = math.radians(-64 + k * 128.0 / (ribs - 1))
        dv = V((sx * math.cos(a), math.sin(a), 0.42)).normalized()
        ln = s * (1.75 - 0.3 * abs(k - (ribs - 1) * 0.5))
        wd = V((-sx * math.sin(a), math.cos(a), 0))
        out.append(ck.blade(name + "_rib%d" % k, c, c + dv * ln, s * 1.35, s * 0.3, M["porc"], wd, 0.7))
        out.append(ck.tube(name + "_vein%d" % k, c + V((0, 0, s * 0.1)), c + dv * ln * 0.96 + V((0, 0, s * 0.1)), s * 0.05, s * 0.02, M["gold"], 4))
    return out


#   ass_c50 Corsário = Bandeira do Baile Afundado: BICORNE largo de seda (tint2, coral) com as duas abas em pé debruadas
#           de ouro e uma LANTERNA DE NAVIO acesa no alto, entre elas (assinatura, lida de cima); tapa-olho de porcelana com
#           a lágrima pintada; casaca marfim de saia aberta com ESPELHOS de bronze na bandoleira; faixa de seda larga com
#           laço e duas pontas compridas; ombreiras de concha de vieira.
def build_sunken_ball_flag(ck, base, mats, style):
    """ass_c50 — Bandeira do Baile Afundado (Corsário)."""
    import lumeria_kit as lk
    import berserker_sets as bs
    import bpy
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = lk.lum_mats(ck, mats)
    t, t2, gold, porc, glow, glass = M["t"], M["t2"], M["gold"], M["porc"], M["glow"], M["glass"]
    leather, dark, ink = M["leather"], M["dark"], M["ink"]
    hair = bpy.data.materials.get("hair") or t
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    wf = -b["waist"] * d * 1.22
    # ---------------- cabeça: cabelo com rabo, bicorne de duas abas, lanterna de navio, tapa-olho ----------------
    head = [ck._shell(P + "head_hair", c + V((0, r * 0.04, r * 0.02)), r * 1.06, 0.25, -0.75, -0.2, 0.04, hair),
            ck.strand(P + "head_tail", c + V((0, r * 0.95, -r * 0.1)), r * 0.7, r * 0.28, r * 0.22, hair, taper=0.9, lean=(0.0, 0.5)),
            ck._shell(P + "head_crown", c + V((0, 0, r * 0.12)), r * 1.07, 0.45, 0.2, 0.25, 0.035, t2),
            _bicorne_flap(ck, P + "head_brim", c + V((0, 0, r * 0.62)), r * 1.82, r * 0.9, r * 0.1, r * 0.28, t2)]
    # mechas abrindo na nuca, por baixo da aba de trás (a casca lisa lia como cúpula vista de costas)
    head += lk.locks(ck, P + "head_lock", c + V((0, r * 0.04, r * 0.02)), r * 1.06, hair,
                     [(-80, -28, 0.3, 0.38, 0.32), (-48, -34, 0.36, 0.4, 0.36), (48, -34, 0.36, 0.4, 0.36), (80, -28, 0.3, 0.38, 0.32)])
    hz = r * 0.7
    for i, sy in enumerate((-1, 1)):     # abas: a da frente e a de trás, inclinadas uma para a outra
        fc = c + V((0, sy * r * 0.62, hz))
        flap = [_bicorne_flap(ck, P + "head_flap%d" % i, fc, r * 1.74, r * 0.09, r * 0.78, r * 0.4, t2),
                _bicorne_flap(ck, P + "head_flap_trim%d" % i, fc - V((0, sy * r * 0.035, 0)), r * 1.83, r * 0.05, r * 0.87, r * 0.4, gold),
                # forro de seda na face de dentro: sem ele a aba de trás mostrava o debrum inteiro (ouro maciço) vista de frente
                _bicorne_flap(ck, P + "head_flap_lining%d" % i, fc - V((0, sy * r * 0.075, 0)), r * 1.72, r * 0.045, r * 0.77, r * 0.4, t2)]
        head += _tilt(flap, fc, sy * 0.36)
    ck_c = c + V((0, -r * 0.74, r * 1.02))                   # roseta na aba da frente: disco de porcelana com a lágrima
    head += [ck.ball(P + "head_cockade", 1.0, ck_c, porc, (r * 0.2, r * 0.07, r * 0.2)),
             ck.ball(P + "head_cockade_rim", 1.0, ck_c + V((0, r * 0.02, 0)), gold, (r * 0.25, r * 0.05, r * 0.25)),
             ck.ball(P + "head_cockade_tear", r * 0.07, ck_c + V((0, -r * 0.06, -r * 0.01)), glow, (0.8, 0.6, 1.6))]
    lc = c + V((0, 0, r * 1.78))
    ls_ = r * 0.36
    head += lk.lantern(ck, P + "head_lantern", lc, ls_, M, segs=6)
    head += [ck.tube(P + "head_lantern_stem", c + V((0, 0, r * 1.0)), lc + V((0, 0, -ls_ * 0.95)), r * 0.2, r * 0.13, gold, 6),
             ck.tube(P + "head_lantern_ring", lc + V((0, 0, ls_ * 1.4)), lc + V((0, 0, ls_ * 1.52)), ls_ * 0.3, ls_ * 0.3, gold, 6)]
    ez = r * 0.03                        # tapa-olho no olho esquerdo (+X), com a lágrima pintada escorrendo por baixo
    head += [ck.ball(P + "head_patch", 1.0, c + V((r * 0.42, -r * 0.97, ez)), porc, (r * 0.3, r * 0.1, r * 0.27)),
             ck.ball(P + "head_patch_rim", 1.0, c + V((r * 0.42, -r * 0.94, ez)), gold, (r * 0.35, r * 0.09, r * 0.32)),
             ck.ball(P + "head_patch_lid", r * 0.1, c + V((r * 0.42, -r * 1.06, ez)), gold, (1.5, 0.4, 0.22)),
             ck.tube(P + "head_patch_strap", c + V((0, r * 0.04, ez - r * 0.05)), c + V((0, r * 0.04, ez + r * 0.06)), r * 1.085, r * 1.085, leather, 18),
             ck.ball(P + "head_tear", r * 0.055, c + V((r * 0.42, -r * 0.92, ez - r * 0.42)), glow, (0.8, 0.6, 2.2)),
             ck.ball(P + "head_tear_drop", r * 0.08, c + V((r * 0.42, -r * 0.88, ez - r * 0.58)), glow, (1, 0.6, 1.2))]
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo: casaca de saia aberta, bandoleira de espelhos, faixa de seda ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t, 0.015, 0.016, 0.03)
    ck.armor_piece(body, rig, P + "body_legs", "legs", dark, 0.008, 0.012)
    _open_skirt(ck, P + "body_coatskirt", b, body, rig, t, zw - 0.36, 1.7, gap=0.72)
    s0, s1 = V((-b["chest"] * 0.84, front + 0.035, zn - 0.07)), V((b["waist"] * 0.95, front - 0.005, zw + 0.08))
    chest = [ck.tube(P + "body_collar", V((0, 0, zn - 0.05)), V((0, 0, zn + 0.07)), b["chest"] * 0.64, b["chest"] * 0.76, t2, 14),
             ck.tube(P + "body_collar_rim", V((0, 0, zn + 0.06)), V((0, 0, zn + 0.08)), b["chest"] * 0.78, b["chest"] * 0.78, gold, 14),
             ck.tube(P + "body_baldric", s0, s1, 0.034, 0.034, t2, 6),
             ck.tube(P + "body_baldric_back", V((-b["chest"] * 0.84, back - 0.035, zn - 0.07)), V((b["waist"] * 0.95, back - 0.02, zw + 0.08)), 0.034, 0.034, t2, 6),
             ck.ball(P + "body_jabot", 0.046, (0, front - 0.012, zn - 0.08), porc, (1.2, 0.5, 1.2)),
             ck.ball(P + "body_jabot_tear", 0.018, (0, front - 0.035, zn - 0.085), glow, (0.8, 0.6, 1.7))]
    for k in range(4):                   # espelhos de bronze na bandoleira
        mp = s0.lerp(s1, 0.2 + k * 0.2) + V((0, -0.036, 0))
        chest += lk.mirror(ck, P + "body_mirror%d" % k, mp, 0.036, M, facing=(0, -1, 0.15))
    chest += lk.mirror(ck, P + "body_back_mirror", (0, back + 0.02, zc + 0.03), 0.075, M, facing=(0, 1, 0.2), rays=8)
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_sash", zw - 0.06, zw + 0.045, 1.25, t2)
    kx = -b["waist"] * 1.1                                   # laço no quadril direito, duas pontas compridas
    ky = -math.sqrt(max(0.0, 1.0 - (kx / (b["waist"] * 1.3)) ** 2)) * b["waist"] * d * 1.3
    hips = [ck.ball(P + "body_sash_knot", 0.05, (kx, ky - 0.01, zw - 0.01), t2, (1, 0.8, 1)),
            ck.ball(P + "body_sash_pin", 0.022, (kx, ky - 0.05, zw - 0.01), glow)]
    for k in range(2):
        hips.append(lk.silk(ck, P + "body_sash_tail%d" % k, (kx, ky - 0.012, zw - 0.03), (kx - 0.05 - k * 0.07, ky + 0.0 + k * 0.05, zw - 0.36 - k * 0.07), (0.6, 1, 0), 0.1, 0.13, t2,
                            (-0.02, -0.02, 0), 3))
    hips += lk.mirror(ck, P + "body_buckle", (0, wf - 0.03, zw - 0.005), 0.044, M)
    ck._rigid(bs._outward(hips), rig, "hips")
    for sfx, sx in ((".R", -1), (".L", 1)):                 # ombreiras: concha de vieira de porcelana sobre calota de seda
        tag = sfx.replace(".", "_")
        sh = V(j["shoulder" + sfx])
        pa = [ck.ball(P + "body_pad" + tag, b["arm"] * 2.2, sh + V((sx * 0.05, 0, 0.02)), t2, (1.15, 1.1, 0.58))]
        pa += _scallop(ck, P + "body_shell" + tag, sh + V((sx * 0.02, 0, 0.075)), sx, 0.16, M)
        ck._rigid(bs._outward(pa), rig, "upper_arm" + sfx)
    lk.limbs(ck, base, mats, P, M, "leather", boots_m=dark, fist_m=porc)
    for sfx, sx in ((".R", -1), (".L", 1)):                 # canhão da bota de balde, com aro de ouro
        tag = sfx.replace(".", "_")
        kn, an = V(j["knee" + sfx]), V(j["ankle" + sfx])
        top = an.lerp(kn, 0.9)
        ck._rigid(bs._outward([ck.tube(P + "boots_bucket" + tag, top - V((0, 0, 0.03)), top + V((0, 0, 0.05)), 0.094, 0.126, t2, 14),
                               ck.tube(P + "boots_bucket_rim" + tag, top + V((0, 0, 0.044)), top + V((0, 0, 0.062)), 0.128, 0.128, gold, 14)]), rig, "shin" + sfx)


ACT3_SETS = {"ass_l50": build_venom_tear, "ass_d50": build_mirror_foil, "ass_c50": build_sunken_ball_flag}


# ---------------------------------------------------------------------------
# Ato III, onda 4 (GDD ato3-lendarios-50 §8.1): armas DESPERTAS do nível 50, no tema do conjunto 50 de cada build. Malhas SÓ
# no kit extra kit_assassin_<sexo>_a3.glb (chibi_kit.A3_WEAPONS lê ACT3_WEAPONS). Mesmos eixos, punho e comprimento das armas
# do Ato II (build_weapon / pistol_parts). tint = porcelana do item, tint2 = seda, tint_glow = lágrima.
#   ass_l50 Lágrima de Veneno: par de adagas de lâmina de porcelana em gota com a lágrima de veneno acesa correndo pelo meio,
#           guarda de gancho de ouro, frasco de veneno no pomo e uma fita de seda em cada adaga.
#   ass_d50 Florete do Espelho: par de floretes de lâmina de vidro-espelho com filete de ouro, guarda em prato de espelho
#           com aro de ouro, arco da mão, pomo de porcelana com a lágrima e fita curta.
#   ass_c50 Bandeira do Baile Afundado: sabre de porcelana com lágrima acesa, guarda de concha com espelho de bronze no arco
#           da mão, lanterna de navio no pomo e faixa de seda de duas pontas; pistola de porcelana e ouro com boca de
#           bacamarte, lanterna sob o cano, espelho no fecho e fita na coronha.
def build_weapon50(ck, base, mats, style, hand):
    """Adaga (ass_l50), florete (ass_d50) ou sabre (ass_c50) do nível 50 na mão (main = direita, off = esquerda), 1 malha."""
    import lumeria_kit as lk
    import paladin_sets
    import ranger_sets as rs
    V = Vector
    M = lk.lum_mats(ck, mats)
    t, t2, gold, porc, glow, glass = M["t"], M["t2"], M["gold"], M["porc"], M["glow"], M["glass"]
    tag = ".R" if hand == "main" else ".L"
    sx = -1 if hand == "main" else 1                 # lado de fora da mão
    g = V(ck.hand_center(base, tag))
    kind = style[4]                                  # l | d | c
    dag = kind == "l"
    fwd = (V((0, -1, 0.3)) if dag else V((0, -0.55, 0.83))).normalized()
    side = V((1, 0, 0))
    ridge = fwd.cross(side).normalized()
    L, G = (0.27 * 1.22, 0.055) if dag else (0.66 * (1.08 if kind == "d" else 1.06), 0.08)
    w = 0.038 if dag else 0.028
    n = "w_%s_%s_" % (style, hand)
    start = G + 0.025
    gc = g + fwd * (G + 0.012)
    pm = g - fwd * (G + 0.03)
    blade = paladin_sets._blade
    parts = [ck.tube(n + "grip", g - fwd * G, g + fwd * G, 0.021, 0.021, mats["leather"], 8),
             ck.tube(n + "guard", gc - side * 0.09, gc + side * 0.09, 0.017, 0.017, gold, 8)]
    for k in range(2 if dag else 3):
        z = -G + (k + 0.5) * 2 * G / (2 if dag else 3)
        parts.append(ck.tube(n + "wrap_%d" % k, g + fwd * (z - 0.007), g + fwd * (z + 0.007), 0.025, 0.025, t2, 8))

    def knuckle_bow():                               # arco da mão: da guarda até o pomo, por fora dos dedos
        pts = [gc]
        for i in range(7):
            a = math.pi * i / 6
            pts.append(g + fwd * (G * math.cos(a) * 1.05) + ridge * (math.sin(a) * 0.075))
        return [ck.tube(n + "bow_%d" % i, pts[i], pts[i + 1], 0.01, 0.01, gold, 6) for i in range(len(pts) - 1)]

    if kind == "l":
        parts.append(blade(ck, n + "blade", g, fwd, side, start, L, w * 0.85, w * 1.5, 0.085, 0.014, 0.0, t))
        for sg in (-1, 1):                           # a lágrima de veneno: gota larga na ponta, fio fino até a guarda
            parts.append(blade(ck, n + "tear_%d" % sg, g + ridge * sg * 0.012, fwd, side, start + 0.02, L * 0.8, w * 0.22, w * 0.62, 0.035, 0.004, 0.0, glow))
        parts += [ck.blade(n + "hook", gc + side * sx * 0.08, gc + side * sx * 0.13 + fwd * 0.09, 0.032, 0.013, gold, ridge),
                  ck.ball(n + "guard_tear", 0.022, gc - side * sx * 0.095, glow, (1.2, 1, 1)),
                  ck.tube(n + "pommel", pm + fwd * 0.012, pm - fwd * 0.012, 0.026, 0.02, gold, 8)]
        parts += lk.vial(ck, n + "vial", pm - fwd * 0.005, 0.021, M)
        parts.append(lk.silk(ck, n + "ribbon", pm, pm + V((sx * 0.07, 0.24, 0.03)), (1, 0, 0.2 * sx), 0.045, 0.065, t2, (0, 0, 0.03), 3, 0.01))
    elif kind == "d":
        parts.append(blade(ck, n + "blade", g, fwd, side, start, L, w * 0.95, w * 0.7, 0.1, 0.012, 0.0, glass))
        for sg in (-1, 1):
            parts.append(blade(ck, n + "core_%d" % sg, g + ridge * sg * 0.011, fwd, side, start + 0.02, L * 0.86, w * 0.22, w * 0.16, 0.03, 0.003, 0.0, gold))
            parts.append(ck.ball(n + "tear_%d" % sg, 0.016, g + fwd * (start + 0.1) + ridge * sg * 0.013, glow, (1, 1, 2.2)))
        # prato de espelho: disco de vidro virado para a ponta, aro de ouro por trás
        parts += [ck.tube(n + "dish", gc + fwd * 0.004, gc + fwd * 0.02, 0.088, 0.07, glass, 12),
                  ck.tube(n + "dish_rim", gc - fwd * 0.012, gc + fwd * 0.006, 0.07, 0.096, gold, 12),
                  ck.ball(n + "pommel", 0.038, pm, t), ck.ball(n + "pommel_tear", 0.02, pm - fwd * 0.036, glow, (1, 1, 1.4))]
        for k in (-1, 1):
            parts.append(ck.ball(n + "quillon%d" % k, 0.024, gc + side * k * 0.1, t))
        parts += knuckle_bow()
        parts.append(lk.silk(ck, n + "ribbon", pm, pm + V((sx * 0.08, 0.17, -0.1)), (1, 0, 0), 0.04, 0.06, t2, (0, 0.03, 0), 3, 0.01))
    else:
        parts.append(blade(ck, n + "blade", g, fwd, side, start, L, w * 1.05, w * 1.75, 0.1, 0.013, 0.0, t))
        for sg in (-1, 1):
            parts.append(blade(ck, n + "tear_%d" % sg, g + ridge * sg * 0.011, fwd, side, start + 0.02, L * 0.8, w * 0.3, w * 0.55, 0.03, 0.004, 0.0, glow))
        parts.append(ck.tube(n + "blade_cap", g + fwd * start, g + fwd * (start + 0.07), 0.034, 0.028, gold, 6))
        parts += [ck.ball(n + "cup", 0.08, gc - fwd * 0.015, porc, (1.0, 1.0, 0.45)),
                  ck.tube(n + "cup_rim", gc + fwd * 0.004, gc + fwd * 0.018, 0.074, 0.08, gold, 10)]
        parts += knuckle_bow()
        parts += lk.mirror(ck, n + "mirror", g + ridge * 0.086, 0.036, M, facing=ridge)      # espelho de bronze no arco da mão
        lc = pm - fwd * 0.045                        # lanterna de navio no pomo
        parts += rs.aim(lk.lantern(ck, n + "lamp", lc, 0.032, M), lc, fwd)
        for i, dx in enumerate((-0.07, 0.07)):       # faixa de seda: duas pontas
            parts.append(lk.silk(ck, n + "sash%d" % i, pm, pm + V((dx + sx * 0.03, 0.17 + i * 0.05, -0.13)), (1, 0, 0), 0.045, 0.07, t2, (0, 0.03, 0), 3, 0.01))
    name = ("wpn_main_%s_%s" if hand == "main" else "wpn_off_%s_%s") % ("dagger" if dag else "sword", style)
    obj = ck._join(rs.outward(parts), name)
    ck._smooth(obj.data)
    ck.skin_rigid(obj, base["rig"], "hand" + tag)
    return obj


def build_pistol50(ck, base, mats, style="ass_c50"):
    """ass_c50 — pistola do Baile Afundado (mão esquerda, eixo de pistol_parts)."""
    import lumeria_kit as lk
    import ranger_sets as rs
    V = Vector
    M = lk.lum_mats(ck, mats)
    t, t2, gold, glow = M["t"], M["t2"], M["gold"], M["glow"]
    g = V(ck.hand_center(base, ".L"))
    fwd = V((0, -0.55, 0.83)).normalized()
    side = V((1, 0, 0))
    bar = -fwd.cross(side).normalized()
    n = "p_%s_" % style
    Lb = 0.36
    m2 = dict(mats, wood=t, metal=gold, trim=gold, dark=gold)
    parts = pistol_parts(ck, n, g, m2, {"barrel": Lb, "bell": True, "gem": True, "glow": True}, glow)
    top = g + fwd * 0.07
    parts += [ck.tube(n + "bore", top + fwd * 0.006 + bar * (Lb + 0.002), top + fwd * 0.006 + bar * (Lb + 0.014), 0.03, 0.042, glow, 10),
              ck.ball(n + "butt_tear", 0.02, g - fwd * 0.115 - bar * 0.045, glow, (1, 1, 1.4))]
    lc = top + bar * 0.2 - fwd * 0.085               # lanterna de navio sob o cano (para baixo com o braço esticado)
    parts += rs.aim(lk.lantern(ck, n + "lamp", lc, 0.034, M), lc, fwd)
    parts.append(ck.tube(n + "lamp_hang", top + bar * 0.2 - fwd * 0.02, lc + fwd * 0.04, 0.007, 0.007, gold, 4))
    parts += lk.mirror(ck, n + "mirror", top + bar * 0.01 + side * 0.022, 0.03, M, facing=side)      # espelho de bronze no fecho
    bt = g - fwd * 0.09 - bar * 0.04
    for i, dx in enumerate((-0.05, 0.06)):
        parts.append(lk.silk(ck, n + "ribbon%d" % i, bt, bt + V((dx, 0.15 + i * 0.05, -0.12)), (1, 0, 0), 0.04, 0.06, t2, (0, 0.03, 0), 3, 0.01))
    obj = ck._join(rs.outward(parts), "wpn_off_pistol_%s" % style)
    ck._smooth(obj.data)
    ck.skin_rigid(obj, base["rig"], "hand.L")
    return obj


ACT3_WEAPONS = {"ass_c50_off": build_pistol50}
for _st in ("ass_l50", "ass_d50", "ass_c50"):
    for _hand in ("main", "off"):
        if (_st, _hand) != ("ass_c50", "off"):
            ACT3_WEAPONS["%s_%s" % (_st, _hand)] = (lambda st, h: (lambda ck, base, mats: build_weapon50(ck, base, mats, st, h)))(_st, _hand)



# ---------------------------------------------------------------------------
# Ato V (nível 60, GDD design/gdd/ato5-conjuntos-60.md): "a última armadura da aliança" (bronze escurecido, pano cinza de
# brasa, brasa baixa, um símbolo de um povo e as cinco fitas). Malhas no kit extra kit_assassin_<sexo>_a5.glb; motivos em
# concordia_kit.py.
#   ass_l60 Lâminas = Ferrão da Concórdia (povo: Semeadura, âmbar e quitina): capuz justo de pano cinza com meia-máscara de
#           bronze no queixo, crista de três placas sobrepostas (casca de besouro) no alto e uma gota de âmbar na testa,
#           ombreiras em ferrão de duas lâminas, bandoleira com três gotas de âmbar, as cinco fitas voando do nó do lenço na nuca.
def build_concord_sting(ck, base, mats, style):
    """ass_l60 — Ferrão da Concórdia (Lâminas)."""
    import concordia_kit as cc
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = cc.con_mats(ck, mats)
    t, t2, brass, iron, glow, dark = M["t"], M["t2"], M["brass"], M["iron"], M["glow"], M["dark"]
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    # ---------------- cabeça ----------------
    head = [ck._shell(P + "head_hood", c, r * 1.08, -0.02, -0.85, -0.8, 0.035, t2),
            ck.tube(P + "head_band", c + V((0, 0, r * 0.4)), c + V((0, 0, r * 0.5)), r * 1.13, r * 1.09, brass, 18),
            ck.ball(P + "head_mask", 1.0, c + V((0, -r * 0.74, -r * 0.46)), t, (r * 0.74, r * 0.5, r * 0.4)),
            ck.box(P + "head_mask_slit", (r * 0.5, 0.05, r * 0.06), c + V((0, -r * 1.2, -r * 0.42)), iron, 0.01),
            ck.box(P + "head_mask_slit2", (r * 0.36, 0.05, r * 0.05), c + V((0, -r * 1.17, -r * 0.58)), iron, 0.01),
            # onda 2 (GDD §8.1): calota de bronze no alto do capuz, sob a crista (de cima o conjunto lê "bronze"), e placa de nuca
            ck.ball(P + "head_nape", 1.0, c + V((0, r * 0.96, r * 0.02)), t, (r * 0.6, r * 0.36, r * 0.36))]
    head += cc.cap(ck, P + "head_cap", c, r, r * 1.08 + 0.035, M, wide=0.56)          # faixa de bronze da testa à nuca: o pano cinza aparece dos lados
    for sx in (-1, 1):                   # placas de têmpora de bronze
        head.append(ck.ball(P + "head_temple%d" % sx, 1.0, c + V((sx * r * 1.02, -r * 0.05, r * 0.2)), t, (r * 0.16, r * 0.44, r * 0.3)))
    for k in range(3):                   # crista baixa: três placas sobrepostas, da testa para a nuca
        root = c + V((0, -r * 0.7 + k * r * 0.42, r * (1.12 - k * 0.05)))
        head.append(ck.blade(P + "head_crest%d" % k, root, root + V((0, r * 0.6, r * 0.3)), r * 0.7, r * 0.13, t if k != 1 else M["chitin"], (1, 0, 0), 0.42))
    # passada de silhueta (§10): o FERRÃO. Cauda de escorpião em gomos (bronze e quitina) que sobe da nuca, arqueia por cima
    # da cabeça e acaba num bulbo de âmbar com o ferrão apontando para a frente
    tail = [(1.0, 0.3), (1.58, 0.8), (1.8, 1.6), (1.5, 2.42), (0.85, 2.98), (0.1, 3.1)]
    for k, (ty, tz) in enumerate(tail):
        p = c + V((0, r * ty, r * tz))
        rk = r * (0.34 - k * 0.028)
        head.append(ck.ball(P + "head_tail%d" % k, rk, p, t if k % 2 == 0 else M["chitin"], (1.1, 1.0, 1.0)))
        if k:
            q = c + V((0, r * tail[k - 1][0], r * tail[k - 1][1]))
            head.append(ck.tube(P + "head_tail_link%d" % k, q, p, rk * 0.62, rk * 0.56, brass, 6))
    tb = c + V((0, r * 0.1, r * 3.1))
    head += [ck.ball(P + "head_sting_bulb", r * 0.3, tb + V((0, -r * 0.2, 0)), M["amber"], (1.0, 1.15, 1.0)),
             ck.tube(P + "head_sting", tb + V((0, -r * 0.4, -r * 0.02)), tb + V((0, -r * 1.2, -r * 0.62)), r * 0.16, r * 0.01, M["chitin"], 6)]
    head += cc.amber(ck, P + "head_amber", c + V((0, -r * 1.1, r * 0.66)), r * 0.24, M, (0, -0.5, 1))
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo ----------------
    ck.armor_piece(body, rig, P + "body_suit", "torso", t2, 0.012, 0.014, 0.02)
    ck.armor_piece(body, rig, P + "body_legs", "legs", iron, 0.008, 0.012)
    s0, s1 = V((-b["chest"] * 0.85, front + 0.02, zn - 0.08)), V((b["waist"] * 0.95, front - 0.005, zw + 0.07))
    chest = [ck.tube(P + "body_scarf", V((0, 0, zn - 0.07)), V((0, 0, zn + 0.035)), b["chest"] * 0.8, b["chest"] * 0.5, t2, 14),
             ck.tube(P + "body_strap", s0, s1, 0.024, 0.024, M["leather"], 5)]
    for k in range(3):                   # gotas de âmbar na bandoleira
        chest += cc.amber(ck, P + "body_amber%d" % k, s0.lerp(s1, 0.3 + k * 0.24) + V((0, -0.045, -0.02)), 0.042, M)
    for k in range(3):                   # três lâminas de bronze no peito, em escama
        chest.append(ck.box(P + "body_scale%d" % k, (0.2 - k * 0.03, 0.03, 0.05), (0, front + 0.0, zc + 0.07 - k * 0.055), t, 0.012))
    # as cinco fitas: voam do nó do lenço na nuca, para trás e para os lados
    chest.append(ck.ball(P + "body_scarf_knot", 0.05, (0, back + 0.03, zn - 0.03), t2, (1.5, 0.7, 0.8)))
    chest += cc.five_arc(ck, P + "body_five", (0, back + 0.0, zn - 0.03), 0.04, 0.4, -50, 50, 0.34, 0.065, 0.095, M, 0.08, 4, 0.0, 0.05)
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.04, zw + 0.03, 1.2, brass)
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_buckle", 0.036, (0, wf - 0.012, zw - 0.005), M["chitin"], (1.0, 0.5, 1.2)),
            ck.ball(P + "body_buckle_ember", 0.016, (0, wf - 0.032, zw - 0.008), glow)]
    for sx in (-1, 1):                   # abas de pano no quadril com placa de bronze
        hips.append(cc.silk(ck, P + "body_flap%d" % sx, (sx * b["waist"] * 1.18, 0.0, zw - 0.03), (sx * (b["waist"] * 1.18 + 0.07), 0.04, zw - 0.3), (0, 1, 0), 0.15, 0.11, t2, (sx * 0.02, 0, 0), 2))
        hips.append(ck.blade(P + "body_hip_plate%d" % sx, (sx * (b["waist"] * 1.2 + 0.02), 0.0, zw - 0.02), (sx * (b["waist"] * 1.2 + 0.06), 0.02, zw - 0.2), 0.12, 0.02, t, (0, 1, 0), 0.35))
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):                 # ombros: ferrão de duas lâminas de bronze com filete de latão
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pa = [ck.ball(P + "body_pad" + tag, b["arm"] * 2.0, sh + V((sx * 0.045, 0, 0.02)), t2, (1.15, 1.1, 0.55))]
        for k in range(2):
            root = sh + V((sx * (0.0 + k * 0.03), 0, 0.085 - k * 0.045))
            pa.append(ck.blade(P + "body_blade%d%s" % (k, tag), root, root + V((sx * (0.3 - k * 0.06), 0.03, 0.1 - k * 0.09)), 0.21 - k * 0.02, 0.028, t, (0, 1, 0), 0.4))
        pa.append(ck.tube(P + "body_blade_rib" + tag, sh + V((0, 0, 0.105)), sh + V((sx * 0.27, 0.03, 0.2)), 0.012, 0.005, brass, 4))
        pa.append(ck.ball(P + "body_blade_ember" + tag, 0.022, sh + V((sx * 0.1, -0.08, 0.09)), glow, (0.8, 0.6, 1.5)))
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    cc.limbs(ck, base, mats, P, M, "leather", boots_m=iron, fist_m=iron)


#   ass_d60 Duelista = Laurel da Concórdia (povo: elfos, a folha; onda 2): touca justa cinza com calota de bronze e uma
#           COROA DE LOUROS em volta (folhas de bronze e folhas verdes alternadas, apontando para a testa), dominó de bronze
#           com olhos de brasa; MEIA-CAPA cinza no ombro esquerdo presa por um broche de folha, com as CINCO FITAS voando do
#           broche por cima dela; duas folhas de bronze no ombro direito; colete abotoado de latão, gorjal de bronze.
def build_concord_laurel(ck, base, mats, style):
    """ass_d60 — Laurel da Concórdia (Duelista)."""
    import concordia_kit as cc
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = cc.con_mats(ck, mats)
    t, t2, brass, iron, glow, dark = M["t"], M["t2"], M["brass"], M["iron"], M["glow"], M["dark"]
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    # ---------------- cabeça ----------------
    head = [ck._shell(P + "head_hood", c, r * 1.08, 0.2, -0.85, -0.75, 0.035, t2),
            ck.ball(P + "head_nape", 1.0, c + V((0, r * 0.96, r * 0.0)), t, (r * 0.6, r * 0.36, r * 0.36)),
            ck.ball(P + "head_domino", 1.0, c + V((0, -r * 0.84, r * 0.1)), t, (r * 0.8, r * 0.36, r * 0.26)),
            ck.ball(P + "head_domino_nose", 1.0, c + V((0, -r * 1.1, -r * 0.08)), t, (r * 0.16, r * 0.16, r * 0.24))]
    for sx in (-1, 1):
        head += [ck.ball(P + "head_eye%d" % sx, 1.0, c + V((sx * r * 0.36, -r * 1.13, r * 0.12)), glow, (r * 0.19, r * 0.08, r * 0.09)),
                 ck.blade(P + "head_domino_wing%d" % sx, c + V((sx * r * 0.62, -r * 0.92, r * 0.16)), c + V((sx * r * 1.2, -r * 0.5, r * 0.5)), r * 0.34, r * 0.08, t, (0, 0, 1), 0.35)]
        for k in range(5):               # coroa de louros: cinco folhas de cada lado, da nuca à testa, deitadas para fora e para cima
            a = math.radians(152 - k * 30)
            dv = V((sx * math.sin(a), -math.cos(a), 0))          # a = 180 nuca (+Y) ... 30 quase testa (-Y)
            tg = V((sx * math.cos(a), math.sin(a), 0)) * -1.0      # sentido nuca -> testa
            root = c + dv * r * 1.1 + V((0, 0, r * 0.5))
            # passada de silhueta (§10): as folhas da nuca são grandes e abrem para fora e para cima (duas "asas" de louro), as da testa pequenas
            L = (1.75, 1.3, 0.8, 0.55, 0.45)[k]
            tip = root + tg * r * 0.5 * L + dv * r * (0.2 + 0.36 * L) + V((0, 0, r * (0.1 + 0.42 * L)))
            head += cc.leaf(ck, P + "head_laurel%d_%d" % (sx, k), root, tip, r * (0.36 + 0.22 * L), M, dv + V((0, 0, 0.35)), material=t if k % 2 == 0 else None, thick=0.03)
    head += cc.cap(ck, P + "head_cap", c, r, r * 1.08 + 0.035, M, z0=0.8, seam=(-40, 60, 4))          # calota pequena só no alto: o pano aparece entre ela e os louros
    head.append(ck.ball(P + "head_laurel_gem", r * 0.11, c + V((0, -r * 1.13, r * 0.6)), glow, (1.0, 0.6, 1.3)))
    head.append(ck.ball(P + "head_laurel_knot", r * 0.14, c + V((0, r * 1.14, r * 0.46)), brass, (1.4, 0.7, 0.9)))
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo ----------------
    ck.armor_piece(body, rig, P + "body_suit", "torso", t2, 0.012, 0.014, 0.02)
    ck.armor_piece(body, rig, P + "body_legs", "legs", iron, 0.008, 0.012)
    chest = [ck.tube(P + "body_gorget", V((0, 0, zn - 0.07)), V((0, 0, zn + 0.03)), b["chest"] * 0.78, b["chest"] * 0.52, t, 14),
             ck.tube(P + "body_gorget_rim", V((0, 0, zn - 0.085)), V((0, 0, zn - 0.065)), b["chest"] * 0.82, b["chest"] * 0.8, brass, 14),
             ck.ball(P + "body_vest", 1.0, (0, front + 0.02, zc - 0.02), t, (b["chest"] * 0.5, 0.045, 0.15)),
             ck.ball(P + "body_back_plate", 1.0, (0, back - 0.005, zc - 0.0), t, (b["chest"] * 0.55, 0.045, 0.12))]
    for k in range(4):                   # botões de latão do colete
        chest.append(ck.ball(P + "body_button%d" % k, 0.016, (0, front - 0.03 + abs(k - 1.5) * 0.004, zc + 0.08 - k * 0.06), brass))
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_belt", zw - 0.04, zw + 0.03, 1.2, brass)
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_buckle", 0.034, (0, wf - 0.012, zw - 0.005), iron, (1.1, 0.5, 1.1))]
    hips += cc.leaf(ck, P + "body_buckle_leaf", (0, wf - 0.03, zw - 0.045), (0, wf - 0.035, zw + 0.05), 0.05, M, (1, 0, 0), thick=0.012)
    for sx in (-1, 1):                   # abas da casaca no quadril com filete de bronze
        hips.append(cc.silk(ck, P + "body_flap%d" % sx, (sx * b["waist"] * 1.18, 0.0, zw - 0.03), (sx * (b["waist"] * 1.18 + 0.07), 0.05, zw - 0.34), (0, 1, 0), 0.17, 0.13, t2, (sx * 0.02, 0, 0), 2))
        hips.append(ck.blade(P + "body_hip_plate%d" % sx, (sx * (b["waist"] * 1.2 + 0.02), 0.0, zw - 0.02), (sx * (b["waist"] * 1.2 + 0.06), 0.02, zw - 0.2), 0.12, 0.02, t, (0, 1, 0), 0.35))
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pa = [ck.ball(P + "body_pad" + tag, b["arm"] * 2.0, sh + V((sx * 0.045, 0, 0.02)), t2, (1.15, 1.1, 0.55))]
        if s == ".L":                    # meia-capa no ombro esquerdo, broche de folha e as cinco fitas por cima dela
            pc = sh + V((sx * 0.07, 0, 0.06))
            pa += [cc.silk(ck, P + "body_halfcape", sh + V((sx * 0.07, 0.02, 0.05)), sh + V((sx * 0.21, 0.1, -0.44)), (0.25, 1, 0), 0.3, 0.4, t2, (sx * 0.05, 0, 0), 4, 0.016),
                   ck.ball(P + "body_cape_yoke", 1.0, pc, t, (b["arm"] * 2.2, b["arm"] * 2.3, b["arm"] * 1.1)),
                   ck.tube(P + "body_cape_yoke_rim", pc + V((0, 0, -b["arm"] * 0.5)), pc + V((0, 0, -b["arm"] * 0.28)), b["arm"] * 2.3, b["arm"] * 2.28, brass, 12),
                   ck.ball(P + "body_brooch", 0.034, pc + V((sx * 0.02, 0, b["arm"] * 1.12)), brass, (1, 1, 0.7))]
            pa += cc.leaf(ck, P + "body_brooch_leaf", pc + V((sx * 0.0, -0.11, b["arm"] * 1.0)), pc + V((sx * 0.06, 0.12, b["arm"] * 1.2)), 0.11, M, (1, 0, 0), thick=0.02)
            pa += cc.five_arc(ck, P + "body_five", pc + V((0, 0, b["arm"] * 0.6)), b["arm"] * 1.6, b["arm"] * 1.6 + 0.27, 25, 155, 0.2, 0.065, 0.09, M, 0.06, 3, 0.0, 0.04)
        else:                            # ombro direito: duas folhas de bronze sobrepostas
            for k in range(2):
                root = sh + V((sx * (0.0 + k * 0.03), 0, 0.085 - k * 0.045))
                pa.append(ck.blade(P + "body_leaf%d%s" % (k, tag), root, root + V((sx * (0.28 - k * 0.06), 0.03, 0.1 - k * 0.09)), 0.21 - k * 0.02, 0.028, t, (0, 1, 0), 0.42))
            pa.append(ck.tube(P + "body_leaf_rib" + tag, sh + V((0, 0, 0.105)), sh + V((sx * 0.25, 0.03, 0.2)), 0.012, 0.005, brass, 4))
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    cc.limbs(ck, base, mats, P, M, "leather", boots_m=iron, fist_m=iron)


#   ass_c60 Corsário = Almirante do Último Baile (povo: Lumeria, a placa de porcelana com laço; onda 3, silhueta primeiro):
#           BICORNE de bronze enorme atravessado (de ombro a ombro, pontas caídas), filete de latão, a PLACA de porcelana com
#           laço como tope na frente; as CINCO FITAS caindo da ponta esquerda do chapéu; lenço cinza na nuca; casaca cinza
#           com dragonas de franja de latão e abas compridas.
def build_last_ball_admiral(ck, base, mats, style):
    """ass_c60 — Almirante do Último Baile (Corsário, couro)."""
    import concordia_kit as cc
    import berserker_sets as bs
    V = Vector
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = cc.con_mats(ck, mats)
    t, t2, brass, iron, glow, leather = M["t"], M["t2"], M["brass"], M["iron"], M["glow"], M["leather"]
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    # ---------------- cabeça ----------------
    hz = c + V((0, 0, r * 0.95))
    head = [ck._shell(P + "head_scarf", c, r * 1.08, 0.3, -0.7, -0.45, 0.035, t2),
            ck.ball(P + "head_hat", 1.0, hz, t, (r * 1.75, r * 0.72, r * 0.6)),
            ck.blade(P + "head_hat_front", hz + V((0, -r * 0.5, -r * 0.3)), hz + V((0, -r * 0.62, r * 0.7)), r * 3.3, r * 0.16, t, (1, 0, 0), 0.25),
            ck.blade(P + "head_hat_back", hz + V((0, r * 0.5, -r * 0.3)), hz + V((0, r * 0.62, r * 0.55)), r * 3.3, r * 0.16, t, (1, 0, 0), 0.25)]
    for sx in (-1, 1):                   # pontas caídas do bicorne e filete de latão na aba da frente
        e0 = hz + V((sx * r * 1.6, 0, r * 0.0))
        e1 = hz + V((sx * r * 2.45, 0, -r * 0.62))
        head += [ck.tube(P + "head_hat_end%d" % sx, e0, e1, r * 0.34, r * 0.08, t, 8), ck.ball(P + "head_hat_tip%d" % sx, r * 0.13, e1, brass),
                 ck.tube(P + "head_hat_trim%d" % sx, hz + V((0, -r * 0.72, r * 0.7)), hz + V((sx * r * 1.62, -r * 0.6, r * 0.02)), r * 0.07, r * 0.06, brass, 5)]
    head += cc.plaque(ck, P + "head_cockade", hz + V((0, -r * 0.82, r * 0.22)), r * 0.42, M, (0, -1, 0.2))
    # as cinco fitas: da ponta esquerda do chapéu, caindo ao lado do ombro
    head += cc.five_arc(ck, P + "head_five", hz + V((r * 2.4, 0, -r * 0.58)), r * 0.05, r * 0.7, 40, 140, r * 1.9, r * 0.26, r * 0.38, M, r * 0.25, 4, 0.0, r * 0.12)
    ck._rigid(bs._outward(head), rig, "head")
    # ---------------- corpo ----------------
    ck.armor_piece(body, rig, P + "body_coat", "torso", t2, 0.014, 0.014, 0.03)
    ck.armor_piece(body, rig, P + "body_legs", "legs", leather, 0.008, 0.012)
    chest = [ck.tube(P + "body_collar", V((0, 0, zn - 0.06)), V((0, 0, zn + 0.05)), b["chest"] * 0.82, b["chest"] * 0.6, t, 14),
             ck.tube(P + "body_collar_rim", V((0, 0, zn + 0.04)), V((0, 0, zn + 0.06)), b["chest"] * 0.63, b["chest"] * 0.62, brass, 14),
             ck.ball(P + "body_back_plate", 1.0, (0, back - 0.005, zc - 0.0), t, (b["chest"] * 0.55, 0.045, 0.11))]
    for k in range(3):                   # alamares: três travessas de latão no peito
        z = zc + 0.07 - k * 0.075
        chest.append(ck.box(P + "body_frog%d" % k, (b["chest"] * (1.2 - k * 0.14), 0.03, 0.028), (0, front - 0.0, z), brass, 0.008))
    chest += cc.plaque(ck, P + "body_plaque", (-0.08, front - 0.03, zc + 0.08), 0.045, M, (0, -1, 0), bow=False)
    ck._rigid(bs._outward(chest), rig, "chest")
    bs._belt(ck, base, P + "body_sash", zw - 0.05, zw + 0.04, 1.22, t)
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_buckle", 0.038, (0, wf - 0.014, zw - 0.005), brass, (1.1, 0.5, 1.1)),
            ck.ball(P + "body_buckle_ember", 0.016, (0, wf - 0.036, zw - 0.005), glow)]
    for sx in (-1, 1):                   # abas compridas da casaca, barra de bronze
        p0, p1 = V((sx * 0.08, -wf + 0.01, zw - 0.02)), V((sx * 0.14, -wf + 0.1, zw - 0.42))
        hips += [cc.silk(ck, P + "body_tail%d" % sx, p0, p1, (1, 0, 0), 0.14, 0.18, t2, (0, 0.02, 0), 3),
                 ck.box(P + "body_tail_hem%d" % sx, (0.19, 0.022, 0.035), p1 + V((0, 0, 0.01)), t, 0.006)]
    ck._rigid(bs._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):                 # dragonas: prato de bronze com franja de latão
        tag = s.replace(".", "_")
        sh = V(j["shoulder" + s])
        pc = sh + V((sx * 0.08, 0, 0.035))
        pa = [ck.ball(P + "body_epaulet" + tag, b["arm"] * 2.2, pc, t, (1.2, 1.1, 0.4)),
              ck.tube(P + "body_epaulet_rim" + tag, pc + V((0, 0, -0.012)), pc + V((0, 0, 0.004)), b["arm"] * 2.5, b["arm"] * 2.45, brass, 12)]
        for k in range(5):
            a = math.radians(-70 + k * 35)
            p = pc + V((sx * (0.05 + math.cos(a) * b["arm"] * 2.2), math.sin(a) * b["arm"] * 2.5, -0.01))
            pa.append(ck.tube(P + "body_fringe%d%s" % (k, tag), p, p + V((sx * 0.012, 0, -0.09)), 0.016, 0.012, brass, 5))
        ck._rigid(bs._outward(pa), rig, "upper_arm" + s)
    cc.limbs(ck, base, mats, P, M, "leather")


ACT5_SETS = {"ass_l60": build_concord_sting, "ass_d60": build_concord_laurel, "ass_c60": build_last_ball_admiral}


# Ato IV (nível 55): malha própria por build pelas receitas de swarm_sets.SETS (kit extra _a4; chibi_kit.A4_STYLES).
import swarm_sets as _swarm_sets
ACT4_SETS = _swarm_sets.sets_for("ass")
