"""Conjuntos do nível 55 (Ato IV, "o Enxame Vivo") das builds que não são do Berserker: uma malha própria por build no kit
extra kit_<classe>_<sexo>_a4.glb (chibi_kit.A4_STYLES), no lugar da malha do 50 recolorida (pedido do jogador 2026-12-14).
Troféus do enxame vestidos: quitina (tint = osso-esverdeado de Balance.ACT4_COLORS), âmbar fosco (tint2 e as gotas de
concordia_kit), musgo aceso (tint_glow). Nada de latão (cor do 60), roxo ou vermelho (avisos), caveira ou estrela.

Cada build = uma receita SETS[<estilo>] que escolhe um motivo de cabeça, um de costas, um de ombro, a roupa e as
luvas/botas; dentro da classe nenhuma receita repete cabeça nem costas, e a silhueta de cima (câmera de 52°) é o que separa
uma da outra. Os motivos são funções _h_* (osso head), _b_* (osso chest) e _s_* (osso upper_arm).
Prévia: blender -b --factory-startup --python tools/blender/concordia_preview.py -- --out=<pasta ABSOLUTA> --styles=pal_g55,...
"""
import math

from mathutils import Vector

V = Vector


def _mats(ck, mats):
    import berserker_sets as bs
    return bs._swarm_mats(ck, mats)


# ---------------------------------------------------------------- cabeça (osso head); c = centro, r = raio da cabeça

def _h_horn_helm(ck, P, c, r, M):
    """Elmo fechado de besouro-rinoceronte: máscara de casca com duas frestas de âmbar e um chifre grande curvo para cima."""
    out = [ck._shell(P + "head_helm", c, r * 1.13, -0.95, -0.6, -0.5, 0.04, M["t"]),
           ck.ball(P + "head_face", 1.0, c + V((0, -r * 0.82, -r * 0.05)), M["chitin"], (r * 0.86, r * 0.5, r * 0.72))]
    for sx in (-1, 1):
        out.append(ck.box(P + "head_slit%d" % sx, (r * 0.36, 0.05, r * 0.09), c + V((sx * r * 0.34, -r * 1.27, r * 0.12)), M["amber"], 0.02))
    out += M["bs"]._tusk(ck, P + "head_horn", c + V((0, -r * 0.95, r * 0.55)), c + V((0, -r * 0.7, r * 2.05)), V((0, -r * 0.55, 0)), r * 0.3, M["t"], 6)
    out.append(ck.ball(P + "head_horn_base", r * 0.34, c + V((0, -r * 0.95, r * 0.55)), M["chitin"]))
    return out


def _h_mandible_crown(ck, P, c, r, M):
    """Faixa de casca e duas mandíbulas enormes subindo dos lados e se curvando por cima da cabeça como coroa."""
    out = [ck._shell(P + "head_cap", c, r * 1.08, 0.3, -0.55, -0.4, 0.035, M["chitin"]),
           ck.tube(P + "head_band", c + V((0, 0, r * 0.2)), c + V((0, 0, r * 0.48)), r * 1.12, r * 1.1, M["t"], 10)]
    out += lk_amber(ck, P + "head_gem", c + V((0, -r * 1.14, r * 0.36)), r * 0.24, M, (0, -1, 0.3))
    for sx in (-1, 1):
        out += M["bs"]._tusk(ck, P + "head_mand%d" % sx, c + V((sx * r * 0.95, -r * 0.2, r * 0.4)), c + V((sx * r * 0.22, -r * 0.1, r * 1.85)),
                             V((sx * r * 0.85, 0, 0)), r * 0.22, M["chitin"], 6)
    return out


def _h_horn_ring(ck, P, c, r, M):
    """Elmo aberto com uma coroa de sete chifres de casca em leque, o do meio mais alto, e uma gota de âmbar na testa."""
    out = [ck._shell(P + "head_helm", c, r * 1.12, 0.2, -0.55, -0.4, 0.04, M["t"]),
           ck.tube(P + "head_rim", c + V((0, 0, r * 0.12)), c + V((0, 0, r * 0.3)), r * 1.17, r * 1.17, M["chitin"], 12)]
    for k in range(7):
        a = math.radians(-75 + k * 25)
        base = c + V((math.sin(a) * r * 1.1, -math.cos(a) * r * 1.1, r * 0.3))
        h = r * (1.25 - abs(k - 3) * 0.16)
        tip = base + V((math.sin(a) * r * 0.35, -math.cos(a) * r * 0.35, h))
        out.append(ck.tube(P + "head_spike%d" % k, base, tip, r * 0.16, r * 0.015, M["t"] if k % 2 else M["chitin"], 6))
    out += lk_amber(ck, P + "head_gem", c + V((0, -r * 1.2, r * 0.24)), r * 0.22, M, (0, -1, 0.2))
    return out


def _h_bead_veil(ck, P, c, r, M):
    """Capuz de musgo com aro de casca e fios de contas de quitina e âmbar caindo do aro, como um véu de casulo."""
    out = [ck._shell(P + "head_hood", c, r * 1.12, 0.12, -0.9, -0.75, 0.04, M["moss"]),
           ck.tube(P + "head_rim", c + V((0, 0, r * 0.06)), c + V((0, 0, r * 0.22)), r * 1.2, r * 1.18, M["t"], 14),
           ck.ball(P + "head_top", r * 0.3, c + V((0, 0, r * 1.18)), M["amber"], (1, 1, 1.3))]
    for k in range(9):
        a = math.radians(-100 + k * 25)
        top = c + V((math.sin(a) * r * 1.2, -math.cos(a) * r * 1.2, r * 0.08))
        n = 4 if abs(k - 4) > 1 else 2              # na frente o véu é curto (rosto à mostra)
        for i in range(n):
            out.append(ck.ball(P + "head_bead%d_%d" % (k, i), r * (0.11 if i < n - 1 else 0.14), top + V((0, 0, -r * 0.22 * (i + 1))),
                               M["amber"] if i == n - 1 else M["chitin"]))
    return out


def _h_comb_mitre(ck, P, c, r, M):
    """Mitra alta sextavada de favo: prisma de seis faces que afina para cima, células de âmbar na frente e atrás."""
    base = c + V((0, 0, r * 0.35))
    out = [ck.tube(P + "head_mitre", base, base + V((0, 0, r * 1.7)), r * 0.95, r * 0.55, M["t"], 6),
           ck.tube(P + "head_band", c + V((0, 0, r * 0.15)), c + V((0, 0, r * 0.45)), r * 1.1, r * 1.05, M["chitin"], 6),
           ck.ball(P + "head_tip", r * 0.26, base + V((0, 0, r * 1.78)), M["amber"])]
    for fy in (-1, 1):
        for k in range(3):
            p = base + V((0, fy * r * (0.84 - k * 0.12), r * (0.35 + k * 0.45)))
            out.append(ck.tube(P + "head_cell%d_%d" % (fy, k), p, p + V((0, fy * r * 0.1, 0)), r * (0.24 - k * 0.03), r * (0.22 - k * 0.03), M["amber"], 6))
    return out


def _h_stag_helm(ck, P, c, r, M):
    """Elmo de besouro-veado: domo de casca com crista e duas grandes pinças serrilhadas abertas para a frente e para cima."""
    out = [ck._shell(P + "head_helm", c, r * 1.13, 0.05, -0.6, -0.45, 0.045, M["t"]),
           ck.ball(P + "head_crest", 1.0, c + V((0, r * 0.1, r * 1.05)), M["chitin"], (r * 0.25, r * 0.95, r * 0.25)),
           ck.box(P + "head_visor", (r * 1.4, 0.05, r * 0.12), c + V((0, -r * 1.16, r * 0.18)), M["amber"], 0.02)]
    for sx in (-1, 1):
        p0 = c + V((sx * r * 0.6, -r * 0.8, r * 0.55))
        out += M["bs"]._tusk(ck, P + "head_pincer%d" % sx, p0, p0 + V((sx * r * 0.55, -r * 0.6, r * 1.15)), V((-sx * r * 0.4, -r * 0.2, 0)), r * 0.2, M["chitin"], 6)
        for k in range(2):
            p = p0 + V((sx * r * (0.2 + k * 0.2), -r * (0.25 + k * 0.2), r * (0.45 + k * 0.35)))
            out.append(ck.tube(P + "head_serr%d_%d" % (sx, k), p, p + V((-sx * r * 0.22, 0, 0)), r * 0.06, r * 0.01, M["t"], 4))
    return out


def _h_eye_hood(ck, P, c, r, M):
    """Capuz de musgo com dois olhos compostos de âmbar na testa e duas placas de casca em pé como orelhas de bicho."""
    out = [ck._shell(P + "head_hood", c, r * 1.1, -0.15, -0.85, -0.8, 0.04, M["moss"]),
           ck.ball(P + "head_brow", 1.0, c + V((0, -r * 0.7, r * 0.6)), M["t"], (r * 0.8, r * 0.55, r * 0.36))]
    for sx in (-1, 1):
        out.append(ck.ball(P + "head_eye%d" % sx, r * 0.27, c + V((sx * r * 0.4, -r * 1.02, r * 0.66)), M["amber"], (1.0, 0.75, 0.9)))
        p = c + V((sx * r * 0.62, r * 0.05, r * 0.95))
        out.append(ck.blade(P + "head_ear%d" % sx, p, p + V((sx * r * 0.45, r * 0.2, r * 0.85)), r * 0.55, r * 0.08, M["t"], (0, 1, 0), 0.4))
    return out


def _h_mushroom_cap(ck, P, c, r, M):
    """Chapéu de cogumelo largo e chato (de cima: um disco maior que os ombros) com aba de quitina e pintas de âmbar."""
    top = c + V((0, 0, r * 0.75))
    out = [ck.ball(P + "head_cap", 1.0, top, M["t"], (r * 1.6, r * 1.6, r * 0.62)),
           ck.tube(P + "head_gill", top + V((0, 0, -r * 0.3)), top + V((0, 0, -r * 0.05)), r * 1.57, r * 0.9, M["chitin"], 16),
           ck._shell(P + "head_hood", c, r * 1.08, 0.15, -0.6, -0.5, 0.035, M["moss"])]
    for k in range(7):
        a = math.tau * k / 7
        d = r * (1.0 if k % 2 else 0.55)
        p = top + V((math.cos(a) * d, math.sin(a) * d, r * (0.42 if k % 2 else 0.58)))
        out.append(ck.ball(P + "head_spot%d" % k, r * 0.2, p, M["amber"], (1, 1, 0.45)))
    return out


def _h_coral_antlers(ck, P, c, r, M):
    """Faixa de casca com dois chifres de coral ramificados (três galhos cada) e pontas de âmbar."""
    out = [ck.tube(P + "head_band", c + V((0, 0, r * 0.25)), c + V((0, 0, r * 0.5)), r * 1.13, r * 1.1, M["t"], 10),
           ck.ball(P + "head_gem", r * 0.2, c + V((0, -r * 1.14, r * 0.38)), M["amber"])]
    for sx in (-1, 1):
        a0 = c + V((sx * r * 0.55, -r * 0.1, r * 0.7))
        a1 = a0 + V((sx * r * 0.45, r * 0.25, r * 0.95))
        out += [ck.tube(P + "head_ant%d" % sx, a0, a1, r * 0.13, r * 0.09, M["chitin"], 6)]
        for k, d in enumerate(((sx * 0.55, 0.3, 0.55), (sx * 0.05, 0.45, 0.8), (sx * 0.5, -0.25, 0.3))):
            src = a0.lerp(a1, 0.55 + k * 0.2)
            tip = src + V(d) * r
            out += [ck.tube(P + "head_br%d_%d" % (sx, k), src, tip, r * 0.08, r * 0.045, M["t"], 5),
                    ck.ball(P + "head_bt%d_%d" % (sx, k), r * 0.1, tip, M["amber"])]
    return out


def _h_goggle_cap(ck, P, c, r, M):
    """Gorro justo de casca com dois óculos de olho composto (meias-esferas de âmbar em aro de quitina) na testa e uma
    antena curta e grossa para trás."""
    out = [ck._shell(P + "head_cap", c, r * 1.1, 0.35, -0.45, -0.3, 0.04, M["t"]),
           ck.tube(P + "head_strap", c + V((0, 0, r * 0.38)), c + V((0, 0, r * 0.52)), r * 1.15, r * 1.15, M["chitin"], 12)]
    for sx in (-1, 1):
        p = c + V((sx * r * 0.42, -r * 1.02, r * 0.58))
        out += [ck.tube(P + "head_gog%d" % sx, p + V((0, r * 0.12, 0)), p + V((0, -r * 0.08, 0)), r * 0.34, r * 0.34, M["chitin"], 10),
                ck.ball(P + "head_lens%d" % sx, 1.0, p + V((0, -r * 0.08, 0)), M["amber"], (r * 0.3, r * 0.18, r * 0.3))]
    out += [ck.tube(P + "head_ant", c + V((0, r * 0.6, r * 0.9)), c + V((0, r * 1.5, r * 1.3)), r * 0.13, r * 0.07, M["chitin"], 6),
            ck.ball(P + "head_ant_tip", r * 0.15, c + V((0, r * 1.5, r * 1.3)), M["amber"])]
    return out


def _h_mantis_crest(ck, P, c, r, M):
    """Elmo de louva-a-deus: cabeça triangular de casca com dois olhos de âmbar nos cantos de cima e duas antenas finas
    longas varrendo para trás."""
    out = [ck._shell(P + "head_helm", c, r * 1.1, 0.25, -0.5, -0.35, 0.04, M["t"]),
           ck.ball(P + "head_tri", 1.0, c + V((0, -r * 0.2, r * 0.95)), M["chitin"], (r * 1.05, r * 0.55, r * 0.3))]
    for sx in (-1, 1):
        e = c + V((sx * r * 0.95, -r * 0.55, r * 0.95))
        a0 = c + V((sx * r * 0.3, -r * 0.55, r * 1.2))
        out += [ck.ball(P + "head_eye%d" % sx, r * 0.3, e, M["amber"], (1.0, 0.8, 0.9)),
                ck.tube(P + "head_ant%d" % sx, a0, a0 + V((sx * r * 0.4, r * 1.9, r * 0.8)), r * 0.05, r * 0.02, M["chitin"], 5)]
    return out


def _h_stinger_mask(ck, P, c, r, M):
    """Capuz de pano justo com meia-máscara de casca no queixo terminando num ferrão para baixo e uma fresta de âmbar nos
    olhos; duas abas de casca atrás da cabeça."""
    out = [ck._shell(P + "head_hood", c, r * 1.09, 0.35, -0.9, -0.85, 0.035, M["moss"]),
           ck.ball(P + "head_mask", 1.0, c + V((0, -r * 0.78, -r * 0.32)), M["t"], (r * 0.82, r * 0.42, r * 0.42)),
           ck.tube(P + "head_sting", c + V((0, -r * 1.05, -r * 0.55)), c + V((0, -r * 1.1, -r * 1.1)), r * 0.16, r * 0.01, M["chitin"], 6),
           ck.box(P + "head_slit", (r * 1.1, 0.05, r * 0.07), c + V((0, -r * 1.16, r * 0.3)), M["amber"], 0.02)]
    for sx in (-1, 1):
        p = c + V((sx * r * 0.4, r * 0.95, r * 0.5))
        out.append(ck.blade(P + "head_flap%d" % sx, p, p + V((sx * r * 0.5, r * 0.6, -r * 0.6)), r * 0.5, r * 0.07, M["t"], (0, 0, 1), 0.35))
    return out


def _h_plume_hat(ck, P, c, r, M):
    """Chapéu de aba larga de casca (disco inclinado) com duas antenas plumosas (haste e franjas) caindo para trás."""
    top = c + V((0, 0, r * 0.78))
    out = [ck.ball(P + "head_brim", 1.0, top, M["t"], (r * 1.7, r * 1.55, r * 0.14)),
           ck.ball(P + "head_crown", 1.0, top + V((0, 0, r * 0.28)), M["chitin"], (r * 0.85, r * 0.85, r * 0.45)),
           ck.tube(P + "head_band", top + V((0, 0, r * 0.08)), top + V((0, 0, r * 0.22)), r * 0.9, r * 0.88, M["amber"], 12)]
    for sx in (-1, 1):
        a0 = top + V((sx * r * 0.35, -r * 0.2, r * 0.5))
        a1 = a0 + V((sx * r * 0.6, r * 1.3, r * 0.45))
        out.append(ck.tube(P + "head_plume%d" % sx, a0, a1, r * 0.05, r * 0.03, M["chitin"], 5))
        for k in range(5):
            p = a0.lerp(a1, 0.2 + k * 0.17)
            out.append(ck.blade(P + "head_fr%d_%d" % (sx, k), p, p + V((sx * r * 0.35, r * 0.05, -r * 0.12)), r * 0.16, r * 0.03, M["moss"], (0, 1, 0), 0.4))
    return out


def _h_crescent_hat(ck, P, c, r, M):
    """Chapéu de casca em crescente atravessado (bicorne de quitina) com ferrões nas duas pontas e um botão de âmbar."""
    top = c + V((0, 0, r * 0.85))
    out = [ck.ball(P + "head_hat", 1.0, top, M["t"], (r * 1.95, r * 0.72, r * 0.5)),
           ck.ball(P + "head_hat_ridge", 1.0, top + V((0, 0, r * 0.3)), M["chitin"], (r * 1.6, r * 0.2, r * 0.32)),
           ck._shell(P + "head_cap", c, r * 1.07, 0.3, -0.5, -0.4, 0.03, M["moss"]),
           ck.ball(P + "head_button", r * 0.22, top + V((0, -r * 0.7, r * 0.1)), M["amber"])]
    for sx in (-1, 1):
        p = top + V((sx * r * 1.8, 0, r * 0.05))
        out.append(ck.tube(P + "head_tip%d" % sx, p, p + V((sx * r * 0.55, r * 0.1, r * 0.35)), r * 0.2, r * 0.01, M["chitin"], 6))
    return out


def _h_pyre_crown(ck, P, c, r, M):
    """Coroa de espinhos de âmbar altos (os do meio maiores) em aro de casca, sobre um capuz justo."""
    out = [ck._shell(P + "head_hood", c, r * 1.08, 0.2, -0.8, -0.7, 0.035, M["moss"]),
           ck.tube(P + "head_ring", c + V((0, 0, r * 0.55)), c + V((0, 0, r * 0.78)), r * 1.02, r * 0.98, M["chitin"], 12)]
    for k in range(9):
        a = math.tau * k / 9
        b = c + V((math.sin(a) * r * 0.95, -math.cos(a) * r * 0.95, r * 0.7))
        h = r * (0.9 + 0.55 * max(0.0, math.cos(a)))       # mais altos na frente
        out.append(ck.tube(P + "head_flame%d" % k, b, b + V((math.sin(a) * r * 0.12, -math.cos(a) * r * 0.12, h)), r * 0.17, r * 0.02,
                           M["amber"] if k % 2 == 0 else M["glow"], 6))
    return out


def _h_frost_comb(ck, P, c, r, M):
    """Capuz de casca com um cacho de células sextavadas de alturas diferentes saindo do alto, como favo congelado."""
    out = [ck._shell(P + "head_hood", c, r * 1.1, 0.3, -0.85, -0.75, 0.04, M["t"])]
    spots = [(0, 0, 1.6), (0.42, 0.1, 1.15), (-0.42, 0.1, 1.2), (0.2, 0.48, 1.0), (-0.22, 0.5, 0.95), (0, -0.4, 0.9)]
    for k, (x, y, h) in enumerate(spots):
        b = c + V((x * r, y * r, r * 0.75))
        out += [ck.tube(P + "head_cell%d" % k, b, b + V((0, 0, h * r)), r * 0.24, r * 0.22, M["chitin"] if k % 2 else M["t"], 6),
                ck.tube(P + "head_cap%d" % k, b + V((0, 0, h * r)), b + V((0, 0, h * r + r * 0.06)), r * 0.2, r * 0.16, M["amber"], 6)]
    return out


def _h_storm_antennae(ck, P, c, r, M):
    """Faixa com duas antenas longas em ziguezague (três trechos) e uma esfera de âmbar presa entre elas na testa."""
    out = [ck.tube(P + "head_band", c + V((0, 0, r * 0.3)), c + V((0, 0, r * 0.5)), r * 1.14, r * 1.1, M["t"], 10),
           ck.ball(P + "head_orb", r * 0.3, c + V((0, -r * 1.05, r * 0.85)), M["amber"]),
           ck.tube(P + "head_orb_stem", c + V((0, -r * 0.95, r * 0.45)), c + V((0, -r * 1.05, r * 0.65)), r * 0.08, r * 0.08, M["chitin"], 6)]
    for sx in (-1, 1):
        pts = [c + V((sx * r * 0.5, -r * 0.4, r * 0.6))]
        for d in ((0.35, 0.1, 0.5), (-0.15, 0.25, 0.4), (0.38, 0.25, 0.5)):
            pts.append(pts[-1] + V((sx * d[0], d[1], d[2])) * r)
        for k in range(3):
            out.append(ck.tube(P + "head_zz%d_%d" % (sx, k), pts[k], pts[k + 1], r * 0.075, r * 0.06, M["chitin"], 5))
        out.append(ck.ball(P + "head_zt%d" % sx, r * 0.14, pts[-1], M["glow"]))
    return out


def _h_bell_cap(ck, P, c, r, M):
    """Chapéu de cogumelo em sino, alto e caído sobre os olhos, com fios de esporo pendendo da borda."""
    out = [ck.tube(P + "head_bell", c + V((0, 0, r * 0.05)), c + V((0, 0, r * 1.55)), r * 1.45, r * 0.35, M["t"], 14),
           ck.ball(P + "head_bell_top", r * 0.42, c + V((0, 0, r * 1.5)), M["t"], (1, 1, 0.8)),
           ck.tube(P + "head_bell_rim", c + V((0, 0, r * 0.0)), c + V((0, 0, r * 0.1)), r * 1.5, r * 1.48, M["chitin"], 14)]
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        if math.cos(a) > 0.75:
            continue                    # rosto livre
        p = c + V((math.sin(a) * r * 1.45, -math.cos(a) * r * 1.45, 0))
        ln = r * (0.4 + 0.25 * (k % 3))
        out += [ck.tube(P + "head_spore%d" % k, p, p + V((0, 0, -ln)), r * 0.04, r * 0.03, M["moss"], 4),
                ck.ball(P + "head_sporetip%d" % k, r * 0.1, p + V((0, 0, -ln)), M["amber"])]
    return out


def _h_mandible_hood(ck, P, c, r, M):
    """Capuz fundo de casca (rosto em sombra) com uma borda de dentes em volta da abertura e duas mandíbulas saindo de dentro."""
    out = [ck._shell(P + "head_hood", c, r * 1.16, -0.3, -0.95, -0.9, 0.05, M["t"]),
           ck.ball(P + "head_peak", 1.0, c + V((0, r * 0.35, r * 1.15)), M["t"], (r * 0.4, r * 0.75, r * 0.32))]
    for k in range(7):
        a = math.radians(-70 + k * 23)
        p = c + V((math.sin(a) * r * 1.1, -math.cos(a) * r * 1.05, r * 0.05 + math.cos(a) * r * 0.4))
        out.append(ck.tube(P + "head_tooth%d" % k, p, p + V((-math.sin(a) * r * 0.2, -r * 0.05, -r * 0.18)), r * 0.08, r * 0.01, M["chitin"], 4))
    for sx in (-1, 1):
        p0 = c + V((sx * r * 0.55, -r * 0.95, -r * 0.4))
        out += M["bs"]._tusk(ck, P + "head_mand%d" % sx, p0, p0 + V((-sx * r * 0.2, -r * 0.45, -r * 0.6)), V((sx * r * 0.3, 0, 0)), r * 0.14, M["chitin"], 5)
    out.append(ck.ball(P + "head_eyes", 1.0, c + V((0, -r * 0.95, r * 0.25)), M["glow"], (r * 0.55, r * 0.12, r * 0.08)))
    return out


def _h_cocoon_hood(ck, P, c, r, M):
    """Capuz de casulo alto e pontudo enrolado em faixas de seda (anéis inclinados), com um fio solto e uma gota de âmbar."""
    out = [ck._shell(P + "head_hood", c, r * 1.1, 0.0, -0.85, -0.75, 0.04, M["moss"]),
           ck.tube(P + "head_cone", c + V((0, r * 0.15, r * 0.6)), c + V((0, r * 0.55, r * 2.1)), r * 0.95, r * 0.08, M["moss"], 10)]
    for k in range(4):
        z = 0.75 + k * 0.33
        f = 1.0 - (z - 0.6) / 1.5
        cc_ = c + V((0, r * (0.15 + 0.4 * (z - 0.6) / 1.5), r * z))
        out.append(ck.tube(P + "head_wrap%d" % k, cc_ - V((0, 0, r * 0.05)), cc_ + V((0, 0, r * 0.07)), r * 0.98 * f + r * 0.05, r * 0.95 * f + r * 0.05,
                           M["t"] if k % 2 else M["chitin"], 10))
    out += lk_amber(ck, P + "head_drop", c + V((0, -r * 1.15, r * 0.4)), r * 0.22, M, (0, -1, 0.2))
    return out


def lk_amber(ck, name, c, s, M, up):
    import concordia_kit as cc
    return cc.amber(ck, name, c, s, M, up)


HEADS = {"horn_helm": _h_horn_helm, "mandible_crown": _h_mandible_crown, "horn_ring": _h_horn_ring, "bead_veil": _h_bead_veil,
         "comb_mitre": _h_comb_mitre, "stag_helm": _h_stag_helm, "eye_hood": _h_eye_hood, "mushroom_cap": _h_mushroom_cap,
         "coral_antlers": _h_coral_antlers, "goggle_cap": _h_goggle_cap, "mantis_crest": _h_mantis_crest,
         "stinger_mask": _h_stinger_mask, "plume_hat": _h_plume_hat, "crescent_hat": _h_crescent_hat, "pyre_crown": _h_pyre_crown,
         "frost_comb": _h_frost_comb, "storm_antennae": _h_storm_antennae, "bell_cap": _h_bell_cap, "mandible_hood": _h_mandible_hood,
         "cocoon_hood": _h_cocoon_hood}


# ---------------------------------------------------------------- costas (osso chest); B = (back y, chest z, neck z, chest w)

def _b_dome(ck, P, B, M):
    """Carapaça em domo nas costas (meia-casca de besouro) com uma costura no meio e quatro faixas."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_dome", 1.0, (0, back + 0.1, zc + 0.02), M["t"], (w * 1.35, 0.16, 0.24)),
           ck.ball(P + "body_seam", 1.0, (0, back + 0.24, zc + 0.04), M["chitin"], (0.025, 0.05, 0.22))]
    for k in range(4):
        z = zc + 0.16 - k * 0.1
        out.append(ck.ball(P + "body_dband%d" % k, 1.0, (0, back + 0.16, z), M["chitin"], (w * (1.3 - abs(k - 1.5) * 0.12), 0.12, 0.018)))
    return out


def _b_comb_banner(ck, P, B, M):
    """Mastro nas costas com uma bandeira de favo sextavada (células de âmbar) e ponta de ferrão."""
    back, zc, zn, w = B
    pole0, pole1 = V((w * 0.7, back + 0.06, zc - 0.14)), V((w * 1.25, back + 0.16, zc + 1.0))
    out = [ck.tube(P + "body_pole", pole0, pole1, 0.022, 0.018, M["chitin"], 6),
           ck.tube(P + "body_pole_tip", pole1, pole1 + V((0, 0, 0.14)), 0.03, 0.002, M["t"], 6)]
    fc = pole1 + V((0.2, 0.02, -0.18))
    out.append(ck.tube(P + "body_flag", fc - V((0, 0.018, 0)), fc + V((0, 0.018, 0)), 0.2, 0.2, M["t"], 6))
    for k in range(7):
        a = math.radians(30 + 60 * k)
        o = V((math.cos(a) * 0.105, 0, math.sin(a) * 0.105)) if k < 6 else V((0, 0, 0))
        for fy in (-1, 1):
            p = fc + o + V((0, fy * 0.02, 0))
            out.append(ck.tube(P + "body_fcell%d_%d" % (k, fy), p, p + V((0, fy * 0.012, 0)), 0.045, 0.04, M["amber"] if (k + (fy > 0)) % 2 == 0 else M["chitin"], 6))
    return out


def _b_spine_fan(ck, P, B, M):
    """Leque de cinco espinhos altos de casca saindo das omoplatas, abertos como raios, com gotas de âmbar na raiz."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_plate", 1.0, (0, back + 0.03, zc + 0.03), M["t"], (w * 0.85, 0.07, 0.15))]
    for k in range(5):
        a = math.radians(-50 + k * 25)
        root = V((math.sin(a) * w * 0.4, back + 0.08, zc + 0.1))
        tip = root + V((math.sin(a) * 0.42, 0.18, math.cos(a) * 0.5 + 0.08))
        out += [ck.tube(P + "body_spine%d" % k, root, tip, 0.045, 0.004, M["t"] if k % 2 else M["chitin"], 6),
                ck.ball(P + "body_sroot%d" % k, 0.038, root, M["amber"])]
    return out


def _b_moth_wings(ck, P, B, M, big=1.0):
    """Dois pares de asas de mariposa (placas finas arredondadas) com olho de âmbar desenhado, abertas para os lados."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_wroot", 1.0, (0, back + 0.05, zc + 0.06), M["chitin"], (0.08, 0.06, 0.1))]
    for sx in (-1, 1):
        for k, (dx, dz, sz) in enumerate(((0.36, 0.2, 0.3), (0.28, -0.12, 0.22))):
            cpos = V((sx * dx * big, back + 0.12, zc + 0.06 + dz * big))
            out += [ck.ball(P + "body_wing%d_%d" % (sx, k), 1.0, cpos, M["t2"], (sz * big, 0.012, sz * 0.72 * big)),
                    ck.ball(P + "body_wrim%d_%d" % (sx, k), 1.0, cpos + V((0, 0.006, 0)), M["chitin"], (sz * big * 1.04, 0.008, sz * 0.75 * big)),
                    ck.ball(P + "body_weye%d_%d" % (sx, k), 1.0, cpos + V((sx * sz * 0.25 * big, 0.016, 0)), M["amber"], (sz * 0.3 * big, 0.008, sz * 0.3 * big))]
    return out


def _b_dragonfly(ck, P, B, M):
    """Quatro asas longas e estreitas de libélula (lâminas finas) com nervura central, deitadas para trás e para os lados."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_wroot", 1.0, (0, back + 0.05, zc + 0.08), M["t"], (0.09, 0.07, 0.11))]
    for sx in (-1, 1):
        for k, (a, ln) in enumerate(((20, 0.62), (-12, 0.52))):
            root = V((sx * 0.05, back + 0.1, zc + 0.1 - k * 0.07))
            ar = math.radians(a)
            tip = root + V((sx * math.cos(ar) * ln, 0.22, math.sin(ar) * ln))
            out += [ck.blade(P + "body_dwing%d_%d" % (sx, k), root, tip, 0.15, 0.01, M["t2"], (0, 0, 1), 0.55),
                    ck.tube(P + "body_dvein%d_%d" % (sx, k), root, root.lerp(tip, 0.95), 0.008, 0.004, M["chitin"], 4)]
    return out


def _b_hex_shield(ck, P, B, M):
    """Placa sextavada grande de favo nas costas, em pé, com sete células de âmbar e borda de quitina."""
    back, zc, zn, w = B
    cpos = V((0, back + 0.08, zc + 0.12))
    out = [ck.tube(P + "body_hex", cpos - V((0, 0.03, 0)), cpos + V((0, 0.03, 0)), w * 1.15, w * 1.15, M["t"], 6),
           ck.tube(P + "body_hex_rim", cpos + V((0, 0.028, 0)), cpos + V((0, 0.04, 0)), w * 1.2, w * 1.16, M["chitin"], 6)]
    for k in range(7):
        a = math.radians(30 + 60 * k)
        o = V((math.cos(a) * w * 0.62, 0, math.sin(a) * w * 0.62)) if k < 6 else V((0, 0, 0))
        p = cpos + o + V((0, 0.04, 0))
        out.append(ck.tube(P + "body_hcell%d" % k, p, p + V((0, 0.015, 0)), w * 0.27, w * 0.24, M["amber"] if k % 2 == 0 else M["moss"], 6))
    return out


def _b_egg_sacs(ck, P, B, M, n=5):
    """Cacho de bolsas de ovos de âmbar nas costas, presas por garras de quitina a uma placa."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_plate", 1.0, (0, back + 0.03, zc), M["chitin"], (w * 0.8, 0.07, 0.17))]
    spots = [(0, 0.12, 0.14, 0.11), (-0.16, 0.08, 0.02, 0.09), (0.16, 0.09, 0.04, 0.09), (-0.08, 0.1, -0.12, 0.08), (0.1, 0.1, -0.13, 0.075), (0, 0.14, 0.32, 0.07)]
    for k, (x, y, z, s) in enumerate(spots[:n]):
        p = V((x, back + y, zc + z))
        out += [ck.ball(P + "body_sac%d" % k, s, p, M["amber"], (1, 0.9, 1.25)),
                ck.tube(P + "body_sclaw%d" % k, p + V((0, -s * 0.6, s * 0.9)), p + V((0, -s * 0.2, s * 1.3)), s * 0.25, s * 0.06, M["chitin"], 4)]
    return out


def _b_cocoon(ck, P, B, M):
    """Casulo grande preso de través nas costas, enrolado em faixas, com fios de seda soltos e uma janela de âmbar."""
    back, zc, zn, w = B
    a, b_ = V((-w * 0.75, back + 0.16, zc + 0.3)), V((w * 0.7, back + 0.16, zc - 0.2))
    out = [ck.tube(P + "body_cocoon", a, b_, 0.13, 0.11, M["moss"], 10),
           ck.ball(P + "body_coc_a", 0.13, a, M["moss"]), ck.ball(P + "body_coc_b", 0.11, b_, M["moss"]),
           ck.ball(P + "body_coc_win", 1.0, a.lerp(b_, 0.5) + V((0, 0.1, 0)), M["amber"], (0.07, 0.04, 0.05))]
    for k in range(4):
        p = a.lerp(b_, 0.15 + k * 0.23)
        d = (b_ - a).normalized()
        out.append(ck.tube(P + "body_cwrap%d" % k, p - d * 0.02, p + d * 0.02, 0.135 - k * 0.006, 0.135 - k * 0.006, M["t"], 10))
    for k in range(3):
        p = a.lerp(b_, 0.3 + k * 0.25) + V((0, 0.02, -0.1))
        out.append(ck.tube(P + "body_strand%d" % k, p, p + V((0.02, 0.04, -0.22 - k * 0.05)), 0.008, 0.004, M["t2"], 4))
    return out


def _b_legs(ck, P, B, M, n=2):
    """n patas articuladas de cada lado saindo das omoplatas: coxa sobe para fora, canela cai para trás."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_plate", 1.0, (0, back + 0.005, zc + 0.02), M["t"], (w * 0.7, 0.06, 0.13))]
    for sx in (-1, 1):
        for k in range(n):
            ang = 0.5 + 0.5 * k / max(1, n - 1) * (1 if n > 1 else 0)
            root = V((sx * w * 0.42, back + 0.02, zc + 0.08 - k * 0.07))
            knee = root + V((sx * 0.3 * ang, 0.12 + 0.08 * k, 0.3 - 0.08 * k))
            foot = knee + V((sx * 0.2 * ang, 0.24, -0.34))
            out += [ck.tube(P + "body_leg%d_%d_a" % (sx, k), root, knee, 0.045, 0.035, M["t"], 6),
                    ck.ball(P + "body_leg%d_%d_k" % (sx, k), 0.042, knee, M["amber"]),
                    ck.tube(P + "body_leg%d_%d_b" % (sx, k), knee, foot, 0.035, 0.006, M["chitin"], 6)]
    return out


def _b_tail(ck, P, B, M):
    """Cauda de escorpião segmentada que sai da cintura das costas, sobe em arco por cima do ombro e termina num ferrão de âmbar."""
    back, zc, zn, w = B
    pts = []
    for k in range(7):
        a = math.radians(-60 + k * 30)
        pts.append(V((w * (0.15 + 0.12 * k), back + 0.12 + 0.3 * math.cos(a), zc - 0.05 + 0.42 + 0.42 * math.sin(a))))
    out = []
    for k in range(6):
        s = 0.085 - k * 0.006
        out += [ck.ball(P + "body_tseg%d" % k, s, pts[k], M["t"] if k % 2 else M["chitin"], (1, 1, 1.1)),
                ck.tube(P + "body_tlink%d" % k, pts[k], pts[k + 1], s * 0.6, s * 0.55, M["chitin"], 6)]
    tip = pts[-1]
    out += [ck.ball(P + "body_tbulb", 0.06, tip, M["amber"], (1, 1.2, 1)),
            ck.tube(P + "body_tsting", tip, tip + V((0, -0.2, -0.06)), 0.035, 0.002, M["chitin"], 6)]
    return out


def _b_dorsal(ck, P, B, M):
    """Crista dorsal baixa: fileira de oito espinhos curtos do pescoço à cintura, mais altos no meio."""
    back, zc, zn, w = B
    out = [ck.ball(P + "body_plate", 1.0, (0, back + 0.02, zc - 0.02), M["t"], (w * 0.65, 0.06, 0.22))]
    for k in range(8):
        z = zn + 0.02 - k * 0.055
        h = 0.12 + 0.16 * math.sin(math.pi * (k + 0.5) / 8)
        out.append(ck.tube(P + "body_dspine%d" % k, (0, back + 0.05, z), (0, back + 0.05 + h, z + 0.08), 0.042, 0.003,
                           M["amber"] if k % 3 == 1 else M["chitin"], 5))
    return out


def _b_membrane_cape(ck, P, B, M):
    """Capa de membrana rasgada: cinco tiras finas de pele de asa caindo dos ombros, nervuras de quitina por cima."""
    back, zc, zn, w = B
    out = [ck.tube(P + "body_collar", (0, back - 0.02, zn - 0.04), (0, back - 0.02, zn - 0.0), w * 1.1, w * 1.05, M["chitin"], 10)]
    for k in range(5):
        x = (k - 2) * w * 0.38
        top = V((x, back + 0.05, zn - 0.03))
        ln = 0.5 + 0.12 * (k % 2)
        bot = top + V((x * 0.25, 0.12, -ln))
        out += [ck.blade(P + "body_cape%d" % k, top, bot, w * 0.48, 0.012, M["t2"], (1, 0, 0), 0.3),
                ck.tube(P + "body_cvein%d" % k, top + V((0, 0.012, 0)), top.lerp(bot, 0.9) + V((0, 0.012, 0)), 0.007, 0.003, M["chitin"], 4)]
    return out


BACKS = {"dome": _b_dome, "comb_banner": _b_comb_banner, "spine_fan": _b_spine_fan, "moth_wings": _b_moth_wings,
         "dragonfly": _b_dragonfly, "hex_shield": _b_hex_shield, "egg_sacs": _b_egg_sacs, "cocoon": _b_cocoon,
         "legs": _b_legs, "tail": _b_tail, "dorsal": _b_dorsal, "membrane_cape": _b_membrane_cape}


# ---------------------------------------------------------------- ombros (osso upper_arm); sh = ombro, sx = lado, a = raio do braço

def _s_lames(ck, P, tag, sh, sx, a, M):
    import concordia_kit as cc
    pc = sh + V((sx * 0.1, 0, 0.06))
    return cc.lames(ck, P + "body_pauldron" + tag, pc, a * 2.2, 3, M, (sx, 0, 0), 0.055, 0.16, 0.55, mats=[M["t"], M["chitin"], M["t"]])


def _s_spiked(ck, P, tag, sh, sx, a, M):
    pc = sh + V((sx * 0.09, 0, 0.05))
    return [ck.ball(P + "body_pad" + tag, a * 2.0, pc, M["t"], (1.1, 1.1, 0.62)),
            ck.tube(P + "body_pspike" + tag, pc + V((sx * 0.08, 0, 0.05)), pc + V((sx * 0.3, 0.06, 0.24)), 0.05, 0.004, M["chitin"], 6),
            ck.tube(P + "body_pspike2" + tag, pc + V((sx * 0.06, 0.06, 0.03)), pc + V((sx * 0.22, 0.2, 0.12)), 0.035, 0.003, M["chitin"], 6)]


def _s_caps(ck, P, tag, sh, sx, a, M):
    pc = sh + V((sx * 0.08, 0, 0.04))
    return [ck.ball(P + "body_cap" + tag, a * 1.9, pc, M["t"], (1.1, 1.1, 0.6)),
            ck.ball(P + "body_cap2" + tag, a * 1.5, pc + V((sx * 0.04, 0, -0.05)), M["chitin"], (1.1, 1.1, 0.55)),
            ck.ball(P + "body_cdot" + tag, a * 0.45, pc + V((0, 0, a * 1.0)), M["amber"], (1, 1, 0.6))]


def _s_hex(ck, P, tag, sh, sx, a, M):
    pc = sh + V((sx * 0.09, 0, 0.05))
    return [ck.tube(P + "body_hexpad" + tag, pc - V((0, 0, 0.02)), pc + V((0, 0, 0.03)), a * 2.0, a * 1.8, M["t"], 6),
            ck.tube(P + "body_hexcell" + tag, pc + V((0, 0, 0.03)), pc + V((0, 0, 0.045)), a * 0.8, a * 0.7, M["amber"], 6)]


def _s_mandible(ck, P, tag, sh, sx, a, M):
    """Ombreira de casca com uma mandíbula curva abraçando o ombro por cima."""
    pc = sh + V((sx * 0.08, 0, 0.05))
    return [ck.ball(P + "body_mpad" + tag, a * 1.8, pc, M["chitin"], (1.1, 1.15, 0.55))] + \
        M["bs"]._tusk(ck, P + "body_mand" + tag, pc + V((sx * 0.02, -0.08, 0.04)), pc + V((sx * 0.06, 0.12, 0.16)), V((sx * 0.12, 0, 0.04)), 0.032, M["t"], 5)


def _s_cloth(ck, P, tag, sh, sx, a, M):
    """Ombro de manto: só uma gota de âmbar presa no pano (para robes)."""
    import concordia_kit as cc
    return cc.amber(ck, P + "body_brooch" + tag, sh + V((sx * 0.06, -0.06, 0.04)), 0.04, M, (sx * 0.4, -0.5, 1.0))


SHOULDERS = {"lames": _s_lames, "spiked": _s_spiked, "caps": _s_caps, "hex": _s_hex, "mandible": _s_mandible, "cloth": _s_cloth}


# ---------------------------------------------------------------- receitas por estilo
# head/back/shoulder = motivos; body = plate | leather | robe; limbs = plate | leather | cloth (concordia_kit.limbs)
SETS = {
    # Paladino: Guardião = muralha de casca; Cruzado = estandarte de favo; Templário = coroa de chifres e leque de espinhos
    "pal_g55": {"head": "horn_helm", "back": "dome", "shoulder": "lames", "body": "plate", "limbs": "plate"},
    "pal_c55": {"head": "mandible_crown", "back": "comb_banner", "shoulder": "spiked", "body": "plate", "limbs": "plate"},
    "pal_t55": {"head": "horn_ring", "back": "spine_fan", "shoulder": "hex", "body": "plate", "limbs": "plate"},
    # Bispo: Sacerdote = véu de contas e asas de mariposa; Inquisidor = mitra de favo; Batalha = besouro-veado e bolsas
    "bis_s55": {"head": "bead_veil", "back": "moth_wings", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
    "bis_i55": {"head": "comb_mitre", "back": "hex_shield", "shoulder": "caps", "body": "robe", "limbs": "cloth"},
    "bis_b55": {"head": "stag_helm", "back": "egg_sacs", "shoulder": "lames", "body": "plate", "limbs": "plate"},
    # Druida: Fera = capuz de olhos e patas; Guardião Verde = cogumelo e casulo; Xamã = chifres de coral e libélula
    "dru_w55": {"head": "eye_hood", "back": "dorsal", "shoulder": "mandible", "body": "leather", "limbs": "leather"},
    "dru_b55": {"head": "mushroom_cap", "back": "cocoon", "shoulder": "caps", "body": "leather", "limbs": "leather"},
    "dru_x55": {"head": "coral_antlers", "back": "dragonfly", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
    # Ranger: Caçador = louva-a-deus e asas; Atirador = óculos compostos e bolsas; Lanceiro = cauda de escorpião
    "ran_c55": {"head": "mantis_crest", "back": "moth_wings", "shoulder": "caps", "body": "leather", "limbs": "leather"},
    "ran_a55": {"head": "stag_helm", "back": "spine_fan", "shoulder": "hex", "body": "leather", "limbs": "leather"},
    "ran_l55": {"head": "goggle_cap", "back": "tail", "shoulder": "mandible", "body": "leather", "limbs": "leather"},
    # Assassino: Lâminas = máscara de ferrão e crista; Duelista = chapéu de plumas e asas; Corsário = crescente e capa de membrana
    "ass_l55": {"head": "stinger_mask", "back": "dorsal", "shoulder": "spiked", "body": "leather", "limbs": "leather"},
    "ass_d55": {"head": "plume_hat", "back": "moth_wings", "shoulder": "caps", "body": "leather", "limbs": "leather"},
    "ass_c55": {"head": "crescent_hat", "back": "membrane_cape", "shoulder": "mandible", "body": "leather", "limbs": "leather"},
    # Elementalista: Fogo = coroa de âmbar e bolsas; Gelo = favo congelado e casulo; Raio = antenas em ziguezague e libélula
    "ele_f55": {"head": "pyre_crown", "back": "egg_sacs", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
    "ele_g55": {"head": "frost_comb", "back": "hex_shield", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
    "ele_r55": {"head": "storm_antennae", "back": "dragonfly", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
    # Necromante: Invocador = cogumelo em sino e casulo; Ceifador = capuz de mandíbulas e patas; Pestilento = casulo e capa
    "nec_i55": {"head": "bell_cap", "back": "cocoon", "shoulder": "caps", "body": "robe", "limbs": "cloth"},
    "nec_c55": {"head": "mandible_hood", "back": "legs", "shoulder": "spiked", "body": "robe", "limbs": "cloth"},
    "nec_s55": {"head": "cocoon_hood", "back": "membrane_cape", "shoulder": "cloth", "body": "robe", "limbs": "cloth"},
}


def build(ck, base, mats, style):
    """Monta o conjunto do 55 do estilo pelas receitas de SETS (cabeça, roupa, costas, cinto, ombros, luvas e botas)."""
    import concordia_kit as cc
    import paladin_sets as ps
    import berserker_sets as bsets
    spec = SETS[style]
    rig, body, b, j = base["rig"], base["body"], base["b"], base["j"]
    M = _mats(ck, mats)
    P = "arm_%s_" % style
    c, r = V(base["head_c"]), b["head"]
    ck._rigid(bsets._outward(HEADS[spec["head"]](ck, P, c, r, M)), rig, "head")
    kind = spec["body"]
    if kind == "robe":
        ck.armor_piece(body, rig, P + "body_robe", "torso", M["t2"], 0.014, 0.014, 0.03)
        ck.armor_piece(body, rig, P + "body_legs", "legs", M["moss"], 0.012, 0.012, 0.05)
    elif kind == "plate":
        ck.armor_piece(body, rig, P + "body_cuirass", "torso", M["t"], 0.02, 0.016, 0.02)
        ck.armor_piece(body, rig, P + "body_legs", "legs", M["chitin"], 0.01, 0.012)
    else:
        ck.armor_piece(body, rig, P + "body_vest", "torso", M["t2"], 0.014, 0.014, 0.02)
        ck.armor_piece(body, rig, P + "body_legs", "legs", M["leather"], 0.008, 0.012)
    d = b["depth"]
    front = -b["chest"] * d - 0.03
    back = b["chest"] * d + 0.03
    zc, zn, zw = ck.Z["chest"], ck.Z["neck"], ck.Z["waist"]
    chest = BACKS[spec["back"]](ck, P, (back, zc, zn, b["chest"]), M)
    if kind == "plate":
        chest.append(ck.ball(P + "body_breast", 1.0, (0, front + 0.016, zc + 0.02), M["chitin"], (b["chest"] * 0.7, 0.05, 0.11)))
        chest += cc.amber(ck, P + "body_amber", (0, front - 0.045, zc + 0.03), 0.045, M, (0, 0, 1))
    else:
        chest += cc.amber(ck, P + "body_amber", (0, front - 0.02, zc + 0.04), 0.035, M, (0, 0, 1))
    ck._rigid(bsets._outward(chest), rig, "chest")
    bsets._belt(ck, base, P + "body_belt", zw - 0.05, zw + 0.04, 1.2, M["chitin"])
    wf = -b["waist"] * d * 1.22
    hips = [ck.ball(P + "body_buckle_glow", 0.022, (0, wf - 0.03, zw - 0.005), M["glow"])]
    apron = 0.42 if kind == "robe" else 0.3
    for side, y in (("f", wf - 0.02), ("b", -wf + 0.02)):
        hips.append(ps._banner(ck, P + "body_apron_" + side, y, zw - 0.04, 0.1 if kind != "robe" else 0.14, apron, 0.016, M["moss"] if kind != "robe" else M["t"]))
    ck._rigid(bsets._outward(hips), rig, "hips")
    for s, sx in ((".R", -1), (".L", 1)):
        tag = s.replace(".", "_")
        ck._rigid(bsets._outward(SHOULDERS[spec["shoulder"]](ck, P, tag, V(j["shoulder" + s]), sx, b["arm"], M)), rig, "upper_arm" + s)
    cc.limbs(ck, base, mats, P, M, spec["limbs"])


def sets_for(prefix):
    """ACT4_SETS de uma classe (prefixo pal/bis/dru/...): estilo -> fn(ck, base, mats, style)."""
    return {st: build for st in SETS if st.startswith(prefix + "_")}
