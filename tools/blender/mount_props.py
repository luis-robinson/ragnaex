"""Peças do Combate Montado do Paladino (só apresentação, game/entities/mount_gear.gd). Tamanho real, 1 u = 1 m, frente do
cavaleiro = -Y. Cada uma sai como UMA malha (prop_kit.export_scene); `tint` recebe a cor do conjunto e `tint2` o destaque.

    pal_banner   Estandarte (Templário 45, nó tem_banner): mastro fincado atrás da sela (origem = pé do mastro), travessa no
                 topo e gonfalão de duas pontas com o sol do Templário. O pano passa por cima da cabeça do cavaleiro (lê de cima).
    pal_lance    Lança Pesada (Cruzado 40, nó cru_lance): lança de justa de 2,7 m ao longo de +Z, origem na empunhadura
                 (0,85 m da ponta de trás), guarda em cone à frente da mão, ponta de aço e flâmula. Em pé no estribo quando
                 guardada; na Carga Montada o jogo a deita na mão direita.
"""
import math

import bmesh
from mathutils import Vector

import chibi_kit as ck

BANNER_H = 2.4          # altura do mastro
BANNER_W = 0.62          # largura do pano
BANNER_DROP = 0.6       # quanto o pano desce da travessa
BANNER_BULGE = 0.33      # raio do arco do pano enfunado (m)
LANCE_BACK = 0.85        # da empunhadura à ponta de trás
LANCE_FRONT = 1.85       # da empunhadura à ponta de aço


def _mats():
    return {"tint": ck.mat("tint", (0.75, 0.2, 0.2), 0.85), "tint2": ck.mat("tint2", (0.95, 0.8, 0.35), 0.8),
            "wood": ck.mat("p_wood_d", (0.36, 0.24, 0.16), 0.85), "gold": ck.mat("mg_gold", (0.92, 0.72, 0.3), 0.4),
            "steel": ck.mat("mg_steel", (0.78, 0.8, 0.85), 0.35)}


def _sheet(name, outline, y, th, material):
    """Placa fina no plano XZ (contorno em sentido anti-horário visto de -Y), com espessura `th` em Y."""
    bm = bmesh.new()
    front = [bm.verts.new((x, y - th * 0.5, z)) for x, z in outline]
    back = [bm.verts.new((x, y + th * 0.5, z)) for x, z in outline]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([front[j], front[i], back[i], back[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return ck.mesh_from(name, bm, material)


def pal_banner(_m=None):
    m = _mats()
    V = Vector
    top = BANNER_H
    z1 = top - 0.1                 # travessa
    z0 = z1 - BANNER_DROP          # barra do pano (as pontas descem mais)
    w = BANNER_W * 0.5
    parts = [ck.tube("pole", V((0, 0, 0)), V((0, 0, top)), 0.028, 0.022, m["wood"], 6),
             ck.tube("socket", V((0, 0, 0)), V((0, 0, 0.16)), 0.045, 0.04, m["gold"], 6),
             ck.tube("bar", V((-w - 0.06, 0, z1)), V((w + 0.06, 0, z1)), 0.02, 0.02, m["wood"], 6),
             ck.ball("finial", 0.05, V((0, 0, top + 0.03)), m["gold"], (1, 1, 1.5))]
    for sx in (-1, 1):
        parts.append(ck.ball("knob%d" % sx, 0.032, V((sx * (w + 0.07), 0, z1)), m["gold"]))
    # gonfalão de duas pontas (rabo de andorinha) enfunado: curvo em planta, para mostrar pano de qualquer lado
    cloth = []
    cols = 10
    bm = bmesh.new()
    rows = []
    for k in range(cols + 1):
        x = -w + 2.0 * w * k / cols
        u = abs(abs(x) / w - 0.5) * 2.0                 # 0 no meio de cada ponta, 1 no centro e nas bordas
        zb = z0 - 0.2 + 0.18 * (1.0 - u)
        rows.append((bm.verts.new((x, -0.035, z1)), bm.verts.new((x, -0.035, (z1 + zb) * 0.5)), bm.verts.new((x, -0.035, zb))))
    for k in range(cols):
        for r in range(2):
            bm.faces.new([rows[k][r], rows[k][r + 1], rows[k + 1][r + 1], rows[k + 1][r]])
    cloth_o = ck.mesh_from("cloth", bm, m["tint"])
    sol = cloth_o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.02
    sol.offset = 0.0
    ck._bake(cloth_o)
    flat = [cloth_o]
    # faixa de cima e meio-sol do Templário (disco + 5 raios) em destaque, dos dois lados do pano
    for y in (-0.052, -0.018):
        tag = "f" if y < -0.03 else "b"
        band = [(-w + 2.0 * w * k / cols, z1 - 0.11) for k in range(cols + 1)] + [(w - 2.0 * w * k / cols, z1 - 0.02) for k in range(cols + 1)]
        flat.append(_sheet("band_" + tag, band, y, 0.012, m["tint2"]))
        cz = z1 - 0.42
        disc = [(0.12 * math.cos(a), cz + 0.12 * math.sin(a)) for a in [k * math.tau / 10 for k in range(10)]]
        flat.append(_sheet("sun_" + tag, disc, y, 0.012, m["tint2"]))
        for k in range(5):
            a = math.radians(18 + 36 * k)
            d = V((math.cos(a), math.sin(a)))
            p = V((-d.y, d.x))
            a0, a1 = d * 0.15, d * 0.25
            ray = [(a0.x - p.x * 0.03, cz + a0.y - p.y * 0.03), (a0.x + p.x * 0.03, cz + a0.y + p.y * 0.03), (a1.x, cz + a1.y)]
            flat.append(_sheet("ray%d_%s" % (k, tag), ray, y, 0.012, m["tint2"]))
    for o in flat:                 # enfuna: o plano vira um arco de raio BANNER_BULGE (bordas para trás)
        for v in o.data.vertices:
            a = v.co.x / BANNER_BULGE
            v.co = V((BANNER_BULGE * math.sin(a), v.co.y + BANNER_BULGE * (1.0 - math.cos(a)), v.co.z))
    parts += flat
    return parts


def pal_lance(_m=None):
    m = _mats()
    V = Vector
    z0, z1 = -LANCE_BACK, LANCE_FRONT
    parts = [ck.tube("butt", V((0, 0, z0)), V((0, 0, -0.1)), 0.03, 0.045, m["wood"], 7),
             ck.tube("grip", V((0, 0, -0.1)), V((0, 0, 0.1)), 0.03, 0.03, m["tint2"], 7),
             ck.tube("guard", V((0, 0, 0.1)), V((0, 0, 0.32)), 0.15, 0.05, m["gold"], 10),       # guarda em cone (vamplate)
             ck.tube("guard_rim", V((0, 0, 0.08)), V((0, 0, 0.1)), 0.155, 0.155, m["tint2"], 10),
             ck.tube("shaft", V((0, 0, 0.32)), V((0, 0, z1 - 0.3)), 0.048, 0.026, m["wood"], 7),
             ck.tube("collar", V((0, 0, z1 - 0.32)), V((0, 0, z1 - 0.27)), 0.036, 0.036, m["gold"], 7),
             ck.tube("tip", V((0, 0, z1 - 0.28)), V((0, 0, z1)), 0.04, 0.004, m["steel"], 6),
             ck.ball("pommel", 0.04, V((0, 0, z0)), m["gold"])]
    # faixas pintadas na haste (cor do conjunto) e flâmula de duas pontas atrás da ponta
    for k in range(3):
        z = 0.55 + 0.33 * k
        parts.append(ck.tube("stripe%d" % k, V((0, 0, z)), V((0, 0, z + 0.12)), 0.047 - 0.006 * k, 0.045 - 0.006 * k, m["tint"], 7))
    zt = z1 - 0.36
    pennon = [(0.02, zt), (0.02, zt - 0.3), (0.42, zt - 0.36), (0.26, zt - 0.2), (0.44, zt - 0.06)]
    parts.append(_sheet("pennon", pennon, 0.0, 0.018, m["tint"]))
    parts.append(_sheet("pennon_band", [(0.02, zt - 0.02), (0.02, zt - 0.1), (0.3, zt - 0.14), (0.34, zt - 0.06)], 0.0, 0.03, m["tint2"]))
    return parts


BUILDERS = {"pal_banner": pal_banner, "pal_lance": pal_lance}
