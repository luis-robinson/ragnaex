"""Aparência escolhida na criação de personagem: estilos de cabelo, barba e olhos dentro de cada kit.

Cada variante vira UMA malha (mantém o orçamento de malhas do kit):
  base_hair_<estilo>   material "hair"  (cor do cabelo)
  base_beard_<estilo>  material "beard" (cor da barba)
  base_eyes_<estilo>   material "iris"  (cor dos olhos) + brilho branco
  base_brows_<estilo>  material "hair"  (sobrancelha na cor do cabelo)
  base_mouth_<estilo>  boca (escura + dentes)
  base_marks_<estilo>  marcas no rosto (cicatriz, sardas, pintura de guerra, rubor, tatuagem)
A pele (material "m_skin") é pintada pelo jogo com a cor escolhida.
O jogo liga uma de cada (KitModel.apply_look). Nomes iguais a data/catalog/looks_catalog.gd.
"""
import math
import bpy
import bmesh
from mathutils import Vector

import random

HAIR = ["short", "long", "spiky", "ponytail", "bob", "buzz", "twintails", "braid", "mohawk", "topknot", "messy", "curly",
        "side_shave", "high_ponytail", "long_braids", "mane", "updo", "wavy", "pixie", "afro", "locs", "side_part", "hime", "twin_buns"]
BROWS = ["thin", "thick", "angry", "worried"]
MOUTHS = ["smile", "neutral", "open", "fang"]
MARKS = ["scar", "freckles", "warpaint", "blush", "tattoo"]
BEARDS = ["stubble", "mustache", "goatee", "full", "braided", "wizard", "sideburns", "chinstrap", "handlebar", "boxed"]
EYES = ["round", "big", "narrow", "sharp"]
LEGACY_HAIR = HAIR[:12]          # os que moravam dentro de todo kit antes do arquivo de aparência (GDD aparencia-ampliada §3.7)
LEGACY_BEARDS = BEARDS[:4]
LOOK_PREFIXES = ("base_hair_", "base_beard_", "base_eyes_", "base_brows_", "base_mouth_", "base_marks_")
# Onde moram as malhas de aparência dos kits de classe e dos genéricos (chibi_kit.build_kit):
#   "legacy" = os 12 cabelos + 4 barbas + rosto antigos continuam DENTRO do kit (o KitModel de hoje funciona; os estilos
#              novos só existem no kit_looks_<sexo>.glb);
#   "none"   = o kit sai SEM nenhuma malha de aparência (decisão 5 = A: tudo vem do kit_looks_<sexo>.glb).
# Desde 2026-12-02 o KitModel lê o kit_looks (KitModel.LOOKS_PATH): padrão "none"; LOOKS_KIT=legacy refaz os kits antigos.
import os as _os
KIT_LOOKS = _os.environ.get("LOOKS_KIT", "none")


def _shell(ck, name, c, r, cut_front, cut_back, cut_side, material, thick=0.035, keep_below=False, back_limit=None, keep=None, cuts=4, zmax=None, zmin=None, xmin=None):
    """Casca da cabeça: mantém o que fica acima (ou abaixo, para barba) das linhas de corte.
    keep = função(d / r) -> bool: filtro a mais (com cut_front None, é o único filtro).
    zmax / zmin = função(x / r) -> altura / r: borda LISA (os vértices que passam da linha descem até ela, sem escada).
    xmin = x / r: corta a casca num plano de lado, também com borda lisa (os vértices de fora escorregam até o plano)."""
    o = ck.quad_sphere(name, r, c, cuts=cuts)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if xmin is not None:
        cv = Vector(c)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all((v.co - cv).x / r < xmin for v in f.verts)], context="FACES")
        for v in bm.verts:
            d = (v.co - cv) / r
            if d.x < xmin:
                h = math.sqrt(max(1e-6, 1.0 - xmin * xmin)) / max(1e-6, math.hypot(d.y, d.z))
                v.co = cv + Vector((xmin, d.y * h, d.z * h)) * r
    if zmax is not None or zmin is not None:
        cv = Vector(c)

        def out(v):
            d = (v.co - cv) / r
            return (zmax is not None and d.z > zmax(d.x)) or (zmin is not None and d.z < zmin(d.x))

        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(out(v) for v in f.verts)], context="FACES")
        for v in bm.verts:
            d = (v.co - cv) / r
            z = d.z
            if zmax is not None:
                z = min(z, zmax(d.x))
            if zmin is not None:
                z = max(z, zmin(d.x))
            if z != d.z:
                h = math.sqrt(max(1e-6, 1.0 - z * z)) / max(1e-6, math.hypot(d.x, d.y))
                v.co = cv + Vector((d.x * h, d.y * h, z)) * r
    kill = []
    for f in bm.faces:
        d = f.calc_center_median() - Vector(c)
        if keep is not None and not keep(d / r):
            kill.append(f)
            continue
        if cut_front is None:
            continue
        cut = cut_front if d.y < -r * 0.25 else (cut_back if d.y > r * 0.2 else cut_side)
        if keep_below:
            if d.z > cut * r or (back_limit is not None and d.y > back_limit * r):
                kill.append(f)
        elif d.z < cut * r:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 1.0
    ck._bake(o)
    o.data.materials.append(material)
    ck._smooth(o.data)
    return o


def _fringe(ck, name, c, r, m, n=3, length=0.45, spread=0.4):
    out = []
    for k in range(n):
        x = (k - (n - 1) / 2) * spread * 2 / max(1, n - 1) if n > 1 else 0.0
        y = -math.sqrt(max(0.0, 1.0 - x * x)) * r * 0.86
        out.append(ck.strand("%s_fringe%d" % (name, k), c + Vector((x * r, y, r * 0.62)), r * length * (0.85 if abs(x) < 0.1 else 1.0), r * 0.62, r * 0.2, m, taper=0.7, lean=(-x * 0.3, -0.25)))
    return out


def _dir(az, el):
    """Direção a partir do centro da cabeça: az 0 = nuca (+Y), 90 = esquerda (+X), 180 = testa (-Y); el = elevação. Graus."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def _lock(ck, name, root, tip, w, d, m, taper=0.8, flat=None, cuts=2):
    """Mecha em gota de root até tip, em qualquer direção (ck.strand só cai para baixo). w = largura, d = espessura no
    sentido de flat (vetor; sem ele, qualquer um)."""
    root, tip = Vector(root), Vector(tip)
    ax = tip - root
    ln = ax.length
    a = ax / ln
    nrm = Vector(flat) if flat is not None else Vector((0, -1, 0))
    nrm = nrm - a * nrm.dot(a)
    if nrm.length < 1e-4:
        nrm = a.orthogonal()
    nrm.normalize()
    u = a.cross(nrm)
    o = ck.quad_sphere(name, 1.0, (0, 0, 0), cuts=cuts)
    for v in o.data.vertices:
        t = (1.0 - v.co.z) * 0.5
        k = 1.0 - taper * (t ** 1.4)
        v.co = root + u * (v.co.x * w * 0.5 * k) + nrm * (v.co.y * d * 0.5 * k) + a * (t * ln)
    o.data.materials.append(m)
    return o


def _slab(ck, name, top, w, d, ln, yaw, m, square=0.7):
    """Mecha de corte reto (caixa arredondada) pendurada de top: largura w no sentido da tangente (yaw em graus, 0 = X)."""
    o = ck.quad_sphere(name, 1.0, (0, 0, 0), cuts=2)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for v in o.data.vertices:
        q = v.co / max(abs(v.co.x), abs(v.co.y), abs(v.co.z))
        q = v.co.lerp(q, square)
        x, y, z = q.x * w * 0.5, q.y * d * 0.5, (q.z - 1.0) * ln * 0.5
        v.co = Vector(top) + Vector((x * ca - y * sa, x * sa + y * ca, z))
    o.data.materials.append(m)
    return o


def _chain(ck, name, pts, r0, r1, m, wob=0.0, scale=(1, 1, 1.15)):
    """Trança: gomos (bolas) ao longo dos pontos, do raio r0 ao r1, alternando wob para os lados."""
    out = []
    for k, q in enumerate(pts):
        t = k / max(1, len(pts) - 1)
        out.append(ck.ball("%s_%d" % (name, k), r0 + (r1 - r0) * t, Vector(q) + Vector((((k % 2) - 0.5) * 2 * wob, 0, 0)), m, scale))
    return out


def _rope(ck, name, pts, r0, r1, m, segs=6):
    """Mecha cilíndrica (dread, ponta de bigode) passando pelos pontos, com um gomo em cada junta."""
    out = []
    n = len(pts) - 1
    for k in range(n):
        ra, rb = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n
        out.append(ck.tube("%s_%d" % (name, k), pts[k], pts[k + 1], ra, rb, m, segs))
        out.append(ck.ball("%s_j%d" % (name, k), rb * 1.02, pts[k + 1], m))
    return out


def _ribbon(ck, name, pts, w, d, m, ref, segs=8, ends=(0.6, 0.4)):
    """Mecha larga e contínua (uma fita de seção oval) passando pelos pontos: largura w de lado, espessura d para fora de ref
    (centro da cabeça). Sem gomos nas juntas: lê como onda / cabelo penteado, não como cacho. ends = fração da seção nas pontas."""
    pts = [Vector(q) for q in pts]
    ref = Vector(ref)
    n = len(pts)
    bm = bmesh.new()
    rings = []
    for k, q in enumerate(pts):
        t = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
        nrm = q - ref
        nrm = nrm - t * nrm.dot(t)
        if nrm.length < 1e-4:
            nrm = t.orthogonal()
        nrm.normalize()
        u = t.cross(nrm)
        f = ends[0] if k == 0 else (ends[1] if k == n - 1 else 1.0)
        rings.append([bm.verts.new(q + u * (math.cos(a) * w * 0.5 * f) + nrm * (math.sin(a) * d * 0.5 * f))
                      for a in (2 * math.pi * j / segs for j in range(segs))])
    for a, b2 in zip(rings, rings[1:]):
        for j in range(segs):
            bm.faces.new((a[j], a[(j + 1) % segs], b2[(j + 1) % segs], b2[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = ck.mesh_from(name, bm, m)
    ck._smooth(o.data)
    return o


def _curtain(ck, name, c, r, m, az=112, top=0.5, drop=1.72, waves=2.3, amp=0.1, flare=0.2, cols=28, rows=18, thick=0.05):
    """Cortina contínua de cabelo ondulado em volta da nuca (de -az a +az): UMA superfície, com ondas largas em diagonal
    (raio que entra e sai) e barra em gomos. Contínua de propósito: mechas soltas liam como cachos."""
    c = Vector(c)
    bm = bmesh.new()
    grid = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(cols + 1):
            a = -az + 2 * az * i / cols
            ph = 2 * math.pi * (waves * t + 0.4 * math.sin(math.radians(a) * 2.6))
            rad = 0.95 - 0.2 * max(0.0, 1.0 - t * 6) + flare * t + amp * math.sin(ph) * min(1.0, t * 3)      # nasce por dentro da casca: sem aba
            z = top - drop * t - (0.2 * abs(math.sin(math.radians(a) * 3.5)) * t * t)
            row.append(bm.verts.new(c + _dir(a, 0) * r * rad + Vector((0, 0, r * z))))
        grid.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = ck.mesh_from(name, bm, m)
    q = o.data.polygons[len(o.data.polygons) // 2]
    if (Vector(q.center) - c).dot(q.normal) < 0:      # normais para fora da cabeça
        o.data.flip_normals()
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 1.0
    ck._bake(o)
    ck._smooth(o.data)
    return o


def _volume(ck, name, c, hr, center, rad, m, scale=(1, 1, 1), face=(-0.25, 0.38), cuts=3, bump=0.0, seed=1):
    """Volume cheio de cabelo (black power, juba): esfera em center com a região do rosto aberta. As faces do rosto somem e a
    borda que sobra desce até a linha do cabelo na cabeça (raio hr), então não há vão entre o volume e a testa.
    face = (dy, dz): rosto = direção com y < dy e altura < dz * hr a partir do centro da cabeça c."""
    c, center = Vector(c), Vector(center)
    rnd = random.Random(seed)
    o = ck.quad_sphere(name, 1.0, (0, 0, 0), cuts=cuts)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for v in bm.verts:
        k = rad * (1.0 + bump * (rnd.random() * 2 - 1))
        v.co = center + Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) * k

    def in_face(q):
        d = q - c
        return d.normalized().y < face[0] and d.z < face[1] * hr

    bmesh.ops.delete(bm, geom=[f for f in bm.faces if in_face(f.calc_center_median())], context="FACES")
    for v in bm.verts:
        d = v.co - c
        if in_face(v.co) or (d.normalized().y < face[0] + 0.12 and d.z < (face[1] - 0.25) * hr):
            v.co = c + d.normalized() * hr * 1.02
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(m)
    ck._smooth(o.data)
    return o


def hair2(ck, b, c, style, m):
    """Os 12 cabelos de 2026-11 (GDD aparencia-ampliada §3.1). De cima é o que mais aparece: cada um tem um contorno próprio."""
    r = b["head"] * 1.07
    c = Vector(c)
    n = "base_hair_" + style
    p = []
    if style == "side_shave":                  # lado direito rente; topo e lado esquerdo cheios, mechas longas caindo
        p.append(_shell(ck, n + "_buzz", c, b["head"] * 1.02, 0.45, -0.55, -0.25, m, thick=0.012))
        p.append(_shell(ck, n + "_top", c, r * 1.03, 0.36, -0.75, -0.55, m, thick=0.055, xmin=-0.3, cuts=7))
        for k, y in enumerate((-0.42, -0.05, 0.35, 0.7)):
            x = math.sqrt(max(0.05, 1.0 - y * y)) * 0.98
            p.append(ck.strand("%s_long%d" % (n, k), c + Vector((x * r, y * r, r * 0.3)), r * (1.3 + 0.12 * (k % 2)), r * 0.46, r * 0.34, m, taper=0.55, lean=(0.3, y * 0.08)))
        p.append(_lock(ck, n + "_sweep", c + Vector((-r * 0.3, -r * 0.84, r * 0.86)), c + Vector((r * 0.9, -r * 0.84, r * 0.0)), r * 0.62, r * 0.28, m, taper=0.6))
    elif style == "high_ponytail":             # rabo saindo do topo, em arco para trás
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.55, -0.35, m))
        tie = c + Vector((0, r * 0.42, r * 1.08))
        p.append(ck.ball(n + "_tie", r * 0.2, tie, m, (1.2, 1.2, 0.8)))
        top = c + Vector((0, r * 1.02, r * 1.42))
        p.append(_lock(ck, n + "_rise", tie - Vector((0, r * 0.1, r * 0.1)), top + Vector((0, r * 0.12, r * 0.05)), r * 0.6, r * 0.5, m, taper=0.15))
        p.append(ck.ball(n + "_arc", r * 0.32, top, m))
        p.append(ck.strand(n + "_tail", top + Vector((0, r * 0.06, r * 0.08)), r * 1.8, r * 0.7, r * 0.56, m, taper=0.7, lean=(0.0, 0.42)))
        p += _fringe(ck, n, c, r, m, n=3, length=0.42, spread=0.5)
        for sx in (-1, 1):
            p.append(ck.strand("%s_wisp%d" % (n, sx), c + Vector((sx * r * 0.9, -r * 0.3, r * 0.3)), r * 0.75, r * 0.16, r * 0.16, m, taper=0.8))
    elif style == "long_braids":               # risca no meio e duas tranças na frente dos ombros
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.7, -0.45, m))
        for sx in (-1, 1):
            p.append(_lock(ck, "%s_part%d" % (n, sx), c + Vector((sx * r * 0.02, -r * 0.8, r * 0.86)), c + Vector((sx * r * 0.9, -r * 0.62, r * 0.05)), r * 0.52, r * 0.22, m, taper=0.45))
            top = c + Vector((sx * r * 0.95, -r * 0.3, -r * 0.12))
            end = c + Vector((sx * r * 0.84, -r * 0.62, -r * 1.62))
            pts = [top.lerp(end, k / 7) for k in range(8)]
            p += _chain(ck, "%s_braid%d" % (n, sx), pts, r * 0.2, r * 0.13, m, wob=r * 0.03)
            p.append(ck.ball("%s_bead%d" % (n, sx), r * 0.1, end + Vector((0, 0, -r * 0.14)), m, (1.2, 1.2, 0.7)))
            p.append(ck.strand("%s_tuft%d" % (n, sx), end + Vector((0, 0, -r * 0.16)), r * 0.3, r * 0.2, r * 0.2, m, taper=0.9))
    elif style == "mane":                      # juba: volume grande com pontas para todos os lados
        p.append(_volume(ck, n + "_mass", c, r, c + Vector((0, r * 0.12, r * 0.08)), r * 1.2, m, scale=(1.05, 1.05, 1.0), bump=0.04, seed=4))
        k = 0
        for el, azs, ln, w, droop in ((62, range(0, 360, 60), 0.5, 0.36, 0.0), (28, range(20, 360, 40), 0.62, 0.38, 0.1),
                                      (-8, range(-120, 121, 30), 0.6, 0.36, 0.3), (-40, range(-75, 76, 30), 0.55, 0.34, 0.5)):
            for az in azs:
                if el < 40 and abs(((az + 180) % 360) - 180) > 128:      # nada espetando sobre o rosto
                    continue
                d = _dir(az + (7 if k % 2 else -7), el)
                root = c + Vector((0, r * 0.12, r * 0.08)) + d * r * 0.95
                tip = c + Vector((0, r * 0.12, r * 0.08)) + d * r * (1.2 + ln * (0.85 + 0.3 * ((k * 5) % 3) / 2)) + Vector((0, r * (0.45 if el > 40 else 0.2), -droop * r))
                p.append(ck.tube("%s_spike%d" % (n, k), root, tip, r * w, r * 0.02, m, 6))
                k += 1
        p += _fringe(ck, n, c, r, m, n=4, length=0.6, spread=0.6)
    elif style == "updo":                      # coque baixo na nuca + franja lateral
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.6, -0.35, m))
        p.append(ck.ball(n + "_bun", r * 0.4, c + Vector((0, r * 1.04, -r * 0.22)), m, (1.2, 0.95, 0.95)))
        p.append(ck.ball(n + "_roll", r * 0.24, c + Vector((0, r * 1.12, r * 0.2)), m, (1.3, 0.9, 0.8)))
        p.append(_lock(ck, n + "_sweep", c + Vector((-r * 0.5, -r * 0.8, r * 0.84)), c + Vector((r * 0.9, -r * 0.7, r * 0.0)), r * 0.6, r * 0.24, m, taper=0.55))
        p.append(_lock(ck, n + "_temple", c + Vector((-r * 0.5, -r * 0.8, r * 0.76)), c + Vector((-r * 0.98, -r * 0.4, -r * 0.1)), r * 0.34, r * 0.2, m, taper=0.7))
    elif style == "wavy":                      # comprido com ondas largas até os ombros
        p.append(_shell(ck, n + "_cap", c, r * 1.02, 0.35, -0.9, -0.6, m))
        p.append(_curtain(ck, n + "_fall", c, r, m))
        for sx in (-1, 1):                     # mecha ondulada de cada lado do rosto (dá o volume da frente)
            pts = []
            for k in range(11):
                ph = k * math.pi * 0.5
                pts.append(c + _dir(sx * (118 + 7 * math.cos(ph) * min(1.0, k / 2)), 0) * r * (1.03 + 0.1 * k / 10) + Vector((0, 0, r * (0.3 - 1.45 * k / 10))))
            p.append(_ribbon(ck, "%s_wave%d" % (n, sx), pts, r * 0.5, r * 0.26, m, c + Vector((0, 0, -r * 0.5)), ends=(0.8, 0.45)))
        for sx in (-1, 1):
            p.append(_lock(ck, "%s_part%d" % (n, sx), c + Vector((sx * r * 0.04, -r * 0.78, r * 0.88)), c + Vector((sx * r * 0.95, -r * 0.55, r * 0.0)), r * 0.56, r * 0.24, m, taper=0.4))
    elif style == "pixie":                     # joãozinho: camadas curtas em escama a partir do redemoinho, franja picotada
        p.append(_shell(ck, n + "_cap", c, r, 0.4, -0.38, -0.18, m))
        k = 0
        for e0, e1, azs, w in ((80, 46, range(0, 360, 45), 0.5), (48, 14, range(18, 360, 36), 0.46), (12, -20, range(-90, 91, 36), 0.4)):
            for az in azs:
                front = abs(((az + 180) % 360) - 180) > 120
                jag = 0.1 * ((k * 7) % 4) / 3
                d0, d1 = _dir(az, e0), _dir(az + 10, e1 + (10 if front and e1 < 20 else 0))
                p.append(_lock(ck, "%s_layer%d" % (n, k), c + d0 * r * 1.1, c + d1 * r * (1.2 + jag + (0.06 if front else 0.0)), r * w, r * 0.16, m, taper=0.85, flat=d0 + d1))
                k += 1
    elif style == "afro":                      # black power: esfera redonda de volume
        p.append(_volume(ck, n + "_ball", c, r, c + Vector((0, r * 0.06, r * 0.36)), r * 1.36, m, face=(-0.3, 0.42), cuts=5, bump=0.075, seed=7))
    elif style == "locs":                      # dreads: mechas cilíndricas saindo do alto, até os ombros
        p.append(_shell(ck, n + "_cap", c, r, 0.38, -0.6, -0.35, m))
        p.append(ck.ball(n + "_hub", r * 0.3, c + Vector((0, r * 0.05, r * 1.06)), m, (1, 1, 0.5)))
        for i in range(16):
            az = i * 22.5 + 11.25
            front = abs(((az + 180) % 360) - 180) > 128
            side = abs(((az + 180) % 360) - 180) > 100
            pts = [c + _dir(az, 76) * r * 1.1, c + _dir(az, 42) * r * 1.19, c + _dir(az, 14 if front else 6) * r * 1.21]
            if not front:
                drop = (0.7 if side else 1.05) + 0.14 * ((i * 3) % 3) / 2
                pts.append(pts[-1] + Vector((0, 0, -r * drop * 0.5)) + _dir(az, 0) * r * 0.03)
                pts.append(pts[-1] + Vector((0, 0, -r * drop * 0.5)) + _dir(az, 0) * r * 0.05)
            p += _rope(ck, "%s_loc%d" % (n, i), pts, r * 0.12, r * 0.1, m)
    elif style == "side_part":                 # curto clássico com risca de lado: massa penteada para a esquerda
        p.append(_shell(ck, n + "_cap", c, r, 0.38, -0.55, -0.3, m))
        for k, y in enumerate((-0.5, -0.16, 0.18, 0.5, 0.78)):      # fitas penteadas da risca (x < 0) para o outro lado
            rho = math.sqrt(1.1 * 1.1 - y * y)
            lift = (0.0, 0.1, 0.09, 0.04, 0.0)
            pts = [c + Vector((math.sin(math.radians(a2)) * rho * r * (1.0 + lf), y * r, math.cos(math.radians(a2)) * rho * r * (1.0 + lf)))
                   for a2, lf in zip((-17, 8, 36, 62, 84 + 5 * (k % 2)), lift)]
            p.append(_ribbon(ck, "%s_comb%d" % (n, k), pts, r * 0.52, r * 0.15, m, c + Vector((0, y * r, 0)), ends=(0.8, 0.6)))
            pts = [c + Vector((math.sin(math.radians(a2)) * rho * r * 1.02, y * r, math.cos(math.radians(a2)) * rho * r * 1.02)) for a2 in (-27, -48, -68, -86)]
            p.append(_ribbon(ck, "%s_flat%d" % (n, k), pts, r * 0.5, r * 0.1, m, c + Vector((0, y * r, 0)), ends=(0.8, 0.6)))
        p.append(_lock(ck, n + "_sweep", c + Vector((-r * 0.42, -r * 0.84, r * 0.84)), c + Vector((r * 0.95, -r * 0.6, r * 0.28)), r * 0.44, r * 0.26, m, taper=0.5))
        for sx in (-1, 1):
            p.append(ck.strand("%s_side%d" % (n, sx), c + Vector((sx * r * 0.9, -r * 0.1, r * 0.2)), r * 0.5, r * 0.2, r * 0.22, m))
    elif style == "hime":                      # franja reta, mechas laterais retas, comprido liso atrás
        p.append(_shell(ck, n + "_cap", c, r * 1.02, 0.35, -0.95, -0.6, m))
        for az in (-52, 0, 52):
            p.append(_slab(ck, "%s_back%d" % (n, az), c + _dir(az, 0) * r * 0.98 + Vector((0, 0, r * 0.25)), r * 1.0, r * 0.36, r * (2.0 if az == 0 else 1.9), -az, m))
        for sx in (-1, 1):
            p.append(_slab(ck, "%s_lock%d" % (n, sx), c + Vector((sx * r * 0.8, -r * 0.46, r * 0.5)), r * 0.4, r * 0.3, r * 1.3, 90 + sx * 20, m))
        for k in range(5):
            x = (k - 2) * 0.3
            y = -math.sqrt(1.0 - x * x) * 0.86
            p.append(_slab(ck, "%s_bang%d" % (n, k), c + Vector((x * r, y * r, r * 0.62)), r * 0.38, r * 0.2, r * 0.5, math.degrees(math.atan2(x, -y)), m))
    elif style == "twin_buns":                 # dois coques no alto, dos lados
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.6, -0.35, m))
        for sx in (-1, 1):
            q = c + Vector((sx * r * 0.68, r * 0.12, r * 1.02))
            p.append(ck.ball("%s_bun%d" % (n, sx), r * 0.38, q, m))
            p.append(ck.ball("%s_band%d" % (n, sx), r * 0.26, q - Vector((sx * r * 0.2, 0, r * 0.28)), m, (1, 1, 0.5)))
            p.append(ck.strand("%s_wisp%d" % (n, sx), c + Vector((sx * r * 0.88, -r * 0.3, r * 0.3)), r * 0.85, r * 0.18, r * 0.18, m, taper=0.8))
        p += _fringe(ck, n, c, r, m, n=3, length=0.48, spread=0.45)
    return p


def _jaw(x, lo=-0.66, hi=-0.2):
    """Linha da barba na casca: lo no queixo, subindo até hi perto da orelha (x em frações do raio)."""
    return lo + (hi - lo) * min(1.0, max(0.0, (abs(x) - 0.25) / 0.65))


# Barbas longas: até onde descem (m abaixo do centro da cabeça) e quanto a ponta avança (m). Medidas por
# tools/blender/beard_check.py (2026-12-02, todos os kits masculinos com todas as armaduras, também as dos kits extras):
# BEARD_LONG_TOTAL 0 (a parte comprida não cruza peitoral nenhum em clipe de pé), menos no arm_nec_c50_body_all, que sobe até
# o bigode e cruza toda barba. O que limita: wizard 0,44 já toca a pelerine em disco do bis_b35 (attack, fall, casts), 0,42 a
# gola do ele_g35 e do ran_l35; braided 0,445 toca o bis_b35. A `full` de sempre desce 0,353.
BEARD_LONG = {"wizard": (0.395, 0.14), "braided": (0.42, 0.14)}
JAW_FLOOR = -0.88        # as cascas de mandíbula não descem além disto (frações do raio): embaixo fica a gola do peitoral


def beard2(ck, b, c, style, m):
    """As 6 barbas de 2026-11 (GDD aparencia-ampliada §3.2)."""
    r = b["head"]
    c = Vector(c)
    n = "base_beard_" + style
    p = []

    def stache(droop=0.0, ln=0.28, w=0.09):
        for sx in (-1, 1):
            p.append(ck.strand("%s_stache%d" % (n, sx), c + Vector((sx * r * 0.1, -r * 0.97, -r * 0.5)), r * ln, r * 0.22, r * w, m, taper=0.4, lean=(sx * (1.1 - droop), 0.0)))

    if style == "boxed":                       # cheia, curta e reta: placa na mandíbula de orelha a orelha
        p.append(_shell(ck, n + "_jaw", c, r * 1.0, None, None, None, m, thick=0.034, keep=lambda d: d.y < 0.0, zmax=lambda x: _jaw(x, -0.66, -0.34), zmin=lambda x: JAW_FLOOR, cuts=9))
        stache()
    elif style == "chinstrap":                 # faixa fina na linha da mandíbula
        p.append(_shell(ck, n + "_strap", c, r * 1.0, None, None, None, m, thick=0.022,
                        keep=lambda d: d.y < 0.2, zmax=lambda x: _jaw(x, -0.74, -0.02), zmin=lambda x: _jaw(x, -0.74, -0.02) - 0.15, cuts=9))
    elif style == "sideburns":                 # costeletas largas, sem queixo
        p.append(_shell(ck, n + "_chops", c, r * 1.0, None, None, None, m, thick=0.026,
                        keep=lambda d: abs(d.x) > 0.62 and -0.6 < d.y < 0.1 and -0.6 < d.z < 0.12, cuts=9))
        for sx in (-1, 1):
            p.append(ck.strand("%s_flare%d" % (n, sx), c + Vector((sx * r * 0.82, -r * 0.5, -r * 0.3)), r * 0.36, r * 0.2, r * 0.26, m, taper=0.7, lean=(-sx * 0.2, -0.3)))
    elif style == "handlebar":                 # bigode guidão: pontas viradas para cima
        for sx in (-1, 1):
            pts = []
            for x, z, out in ((0.01, -0.148, 0.02), (0.1, -0.158, 0.022), (0.175, -0.15, 0.022), (0.228, -0.118, 0.02), (0.25, -0.07, 0.018), (0.238, -0.025, 0.016)):
                pts.append(c + Vector((sx * x, _face_y(b, x, z, out), z)))
            p += _rope(ck, "%s_bar%d" % (n, sx), pts, 0.03, 0.008, m)
    elif style == "wizard":                    # longa e pontuda até o peito
        drop, fwd = BEARD_LONG["wizard"]
        p.append(_shell(ck, n + "_jaw", c, r * 1.0, None, None, None, m, thick=0.03, keep=lambda d: d.y < 0.0, zmax=lambda x: _jaw(x, -0.66, -0.36), zmin=lambda x: JAW_FLOOR, cuts=9))
        root = c + Vector((0, -r * 0.72, -r * 0.68))
        tip = c + Vector((0, -r * 0.72 - fwd, -drop))
        p.append(_lock(ck, n + "_long", root, tip, r * 0.86, r * 0.5, m, taper=0.93, flat=(0, -1, 0)))
        for sx in (-1, 1):
            p.append(_lock(ck, "%s_side%d" % (n, sx), c + Vector((sx * r * 0.42, -r * 0.7, -r * 0.62)), root.lerp(tip, 0.6) + Vector((sx * r * 0.1, 0, 0)), r * 0.36, r * 0.26, m, taper=0.85))
            p.append(ck.strand("%s_stache%d" % (n, sx), c + Vector((sx * r * 0.06, -r * 0.97, -r * 0.48)), r * 0.62, r * 0.2, r * 0.1, m, taper=0.75, lean=(sx * 0.42, 0.04)))
    elif style == "braided":                   # cheia com duas tranças no queixo (anã)
        drop, fwd = BEARD_LONG["braided"]
        for k in range(9):
            a = math.radians(-80 + 160 * k / 8)
            root = c + Vector((math.sin(a) * r * 0.88, -math.cos(a) * r * 0.82, -r * 0.42))
            ln = r * (0.3 + 0.3 * math.cos(a))
            p.append(ck.strand("%s_lock%d" % (n, k), root, ln, r * 0.36, r * 0.24, m, taper=0.5, lean=(math.sin(a) * 0.15, -math.cos(a) * 0.25)))
        stache(ln=0.34, w=0.11)
        for sx in (-1, 1):
            top = c + Vector((sx * r * 0.2, -r * 0.74, -r * 0.8))
            end = c + Vector((sx * r * 0.26, -r * 0.74 - fwd, -drop + 0.07))
            p += _chain(ck, "%s_braid%d" % (n, sx), [top.lerp(end, k / 4) for k in range(5)], 0.052, 0.036, m, wob=0.008)
            p.append(ck.ball("%s_bead%d" % (n, sx), 0.034, end + Vector((0, 0, -0.035)), m, (1.2, 1.2, 0.7)))
            p.append(ck.strand("%s_tuft%d" % (n, sx), end + Vector((0, 0, -0.04)), 0.07, 0.06, 0.06, m, taper=0.9))
    return p


def hair(ck, b, c, style, m):
    r = b["head"] * 1.07
    c = Vector(c)
    n = "base_hair_" + style
    p = []
    if style == "short":
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.62, -0.3, m))
        for sx in (-1, 1):
            p.append(ck.strand(n + "_side%d" % sx, c + Vector((sx * r * 0.9, -r * 0.1, r * 0.2)), r * 0.55, r * 0.2, r * 0.22, m))
        p += _fringe(ck, n, c, r, m)
    elif style == "long":
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.95, -0.55, m))
        p.append(ck.strand(n + "_back", c + Vector((0, r * 0.72, -r * 0.1)), r * 1.15, r * 1.3, r * 0.42, m, taper=0.4, lean=(0.0, 0.12)))
        for sx in (-1, 1):
            p.append(ck.strand(n + "_lock%d" % sx, c + Vector((sx * r * 0.86, -r * 0.2, r * 0.25)), r * 1.15, r * 0.24, r * 0.24, m, lean=(sx * 0.06, 0.0)))
        p += _fringe(ck, n, c, r, m)
    elif style == "spiky":                     # pontas para cima e para trás
        p.append(_shell(ck, n + "_cap", c, r, 0.4, -0.55, -0.25, m))
        for k in range(9):
            a = math.pi * (0.15 + 0.7 * (k % 5) / 4) + (0 if k < 5 else math.pi * 0.08)
            row = 0 if k < 5 else 1
            root = c + Vector((math.cos(a) * r * 0.55, r * (0.1 + 0.35 * row), r * (0.8 - 0.15 * row)))
            p.append(ck.tube("%s_spike%d" % (n, k), root, root + Vector((math.cos(a) * r * 0.35, r * (0.35 + 0.2 * row), r * 0.55)), r * 0.24, r * 0.02, m, 6))
        p += _fringe(ck, n, c, r, m, n=4, length=0.5, spread=0.5)
    elif style == "ponytail":                  # preso atrás, rabo caindo
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.5, -0.35, m))
        tie = c + Vector((0, r * 0.95, r * 0.3))
        p.append(ck.ball(n + "_tie", r * 0.16, tie, m))
        p.append(ck.strand(n + "_tail", tie + Vector((0, r * 0.08, 0)), r * 1.3, r * 0.42, r * 0.36, m, taper=0.3, lean=(0.0, 0.35)))
        p += _fringe(ck, n, c, r, m, n=2, length=0.45, spread=0.45)
    elif style == "bob":                       # corte reto na altura do queixo
        p.append(_shell(ck, n + "_cap", c, r * 1.02, 0.3, -0.8, -0.75, m))
        p += _fringe(ck, n, c, r, m, n=5, length=0.42, spread=0.55)
    elif style == "buzz":                      # raspado: casca rente, sem franja
        p.append(_shell(ck, n + "_cap", c, b["head"] * 1.02, 0.45, -0.55, -0.25, m, thick=0.015))
    elif style == "twintails":                 # duas mechas presas no alto, caindo dos lados
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.6, -0.35, m))
        for sx in (-1, 1):
            tie = c + Vector((sx * r * 0.85, r * 0.25, r * 0.55))
            p.append(ck.ball("%s_tie%d" % (n, sx), r * 0.13, tie, m))
            p.append(ck.strand("%s_tail%d" % (n, sx), tie + Vector((sx * r * 0.08, 0, 0)), r * 1.25, r * 0.36, r * 0.3, m, taper=0.3, lean=(sx * 0.35, 0.1)))
        p += _fringe(ck, n, c, r, m, n=3, length=0.48, spread=0.45)
    elif style == "braid":                     # trança única descendo pelas costas
        p.append(_shell(ck, n + "_cap", c, r, 0.35, -0.7, -0.4, m))
        q = c + Vector((0, r * 0.95, -r * 0.2))
        for k in range(6):
            p.append(ck.ball("%s_knot%d" % (n, k), r * (0.2 - k * 0.018), q + Vector((((k % 2) - 0.5) * r * 0.06, r * 0.08 * k, -r * 0.22 * k)), m, (1, 0.9, 1.15)))
        p += _fringe(ck, n, c, r, m)
    elif style == "mohawk":                    # laterais raspadas, crista no meio
        p.append(_shell(ck, n + "_cap", c, b["head"] * 1.02, 0.45, -0.55, -0.25, m, thick=0.012))
        for k in range(7):
            a = math.pi * (0.2 + 0.6 * k / 6)
            root = c + Vector((0, -math.cos(a) * r * 0.85, math.sin(a) * r * 0.9))
            tip = root + Vector((0, -math.cos(a) * r * 0.25, math.sin(a) * r * 0.45))
            p.append(ck.blade("%s_crest%d" % (n, k), root, tip, r * 0.42, 0.04, m, (0, math.sin(a), math.cos(a)), 0.4))
    elif style == "topknot":                   # coque no alto da cabeça
        p.append(_shell(ck, n + "_cap", c, r, 0.4, -0.5, -0.3, m))
        p.append(ck.ball(n + "_bun", r * 0.32, c + Vector((0, r * 0.15, r * 1.1)), m))
        p.append(ck.tube(n + "_band", c + Vector((0, r * 0.12, r * 0.88)), c + Vector((0, r * 0.14, r * 0.95)), r * 0.2, r * 0.2, m, 12))
        p += _fringe(ck, n, c, r, m, n=2, length=0.4, spread=0.35)
    elif style == "messy":                     # tufos em todas as direções
        p.append(_shell(ck, n + "_cap", c, r, 0.32, -0.62, -0.3, m))
        for k in range(10):
            a = math.tau * k / 10
            el = 0.45 + 0.25 * ((k * 7) % 3) / 2
            d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            if d.y < -0.6:
                continue
            root = c + d * r * 0.95
            p.append(ck.tube("%s_tuft%d" % (n, k), root, root + d * r * 0.35 + Vector((0, 0, r * 0.08)), r * 0.16, r * 0.02, m, 6))
        p += _fringe(ck, n, c, r, m, n=4, length=0.55, spread=0.5)
    elif style == "curly":                     # cachos: volume redondo de bolinhas
        p.append(_shell(ck, n + "_cap", c, r * 1.05, 0.3, -0.75, -0.45, m))
        for k in range(16):
            a = math.tau * k / 16
            for row, (el, rad) in enumerate(((0.15, 1.1), (0.6, 1.0))):
                d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
                if d.y < -0.45 and row == 0:
                    continue
                p.append(ck.ball("%s_curl%d_%d" % (n, k, row), r * 0.22, c + d * r * rad, m))
        p.append(ck.ball(n + "_top", r * 0.3, c + Vector((0, 0, r * 1.05)), m))
    else:
        p += hair2(ck, b, c, style, m)
    return p


def beard(ck, b, c, style, m):
    """Barba abaixo da boca (os olhos ficam um pouco abaixo do centro da cabeça; a boca perto de -0.5r)."""
    r = b["head"]
    c = Vector(c)
    n = "base_beard_" + style
    p = []
    if style == "stubble":                     # sombra fina só na frente do queixo
        p.append(_shell(ck, n + "_jaw", c, r * 1.01, -0.64, -0.64, -0.6, m, thick=0.006, keep_below=True, back_limit=-0.3))
    if style == "full":                        # mechas ao longo da mandíbula, mais longas no queixo
        for k in range(9):
            a = math.radians(-80 + 160 * k / 8)
            root = c + Vector((math.sin(a) * r * 0.88, -math.cos(a) * r * 0.82, -r * 0.42))
            ln = r * (0.3 + 0.35 * math.cos(a))
            p.append(ck.strand("%s_lock%d" % (n, k), root, ln, r * 0.32, r * 0.22, m, taper=0.55, lean=(math.sin(a) * 0.15, -math.cos(a) * 0.25)))
    if style in ("mustache", "full", "goatee"):
        for sx in (-1, 1):
            p.append(ck.strand("%s_stache%d" % (n, sx), c + Vector((sx * r * 0.1, -r * 0.97, -r * 0.5)), r * 0.28, r * 0.22, r * 0.09, m, taper=0.4, lean=(sx * 1.1, 0.0)))
    if style == "goatee":
        p.append(ck.strand(n + "_chin", c + Vector((0, -r * 0.86, -r * 0.7)), r * 0.38, r * 0.22, r * 0.18, m, taper=0.4, lean=(0.0, -0.15)))
    if style not in LEGACY_BEARDS:
        p += beard2(ck, b, c, style, m)
    return p


def eyes(ck, b, c, style, m_iris, m_white):
    c = Vector(c)
    n = "base_eyes_" + style
    p = []
    size = {"round": 0.06, "big": 0.072, "narrow": 0.06, "sharp": 0.058}[style]
    sz = {"round": 1.35, "big": 1.45, "narrow": 0.75, "sharp": 1.0}[style]
    for sx in (-1, 1):
        e = ck.quad_sphere("%s_e%d" % (n, sx), size, (0, 0, 0), cuts=2)
        tilt = math.radians(14 * sx) if style == "sharp" else 0.0
        for v in e.data.vertices:
            x, y, z = v.co.x * 0.85, v.co.y * 0.35, v.co.z * sz
            x, z = x * math.cos(tilt) - z * math.sin(tilt), x * math.sin(tilt) + z * math.cos(tilt)
            v.co = Vector((x, y, z)) + c + Vector((sx * 0.13, -b["head"] * 0.9, -0.04 - (0.01 if style == "narrow" else 0.0)))
        e.data.materials.append(m_iris)
        p.append(e)
        hl = ck.quad_sphere("%s_hl%d" % (n, sx), 0.018 if style != "big" else 0.024, c + Vector((sx * 0.13 + 0.02, -b["head"] * 0.93, 0.0 if style != "narrow" else -0.03)), cuts=1)
        hl.data.materials.append(m_white)
        p.append(hl)
        if style == "sharp":                   # cílio de cima inclinado
            p.append(ck.blade("%s_lash%d" % (n, sx), c + Vector((sx * 0.07, -b["head"] * 0.93, 0.03 - sx * 0.0)),
                              c + Vector((sx * 0.2, -b["head"] * 0.86, 0.06)), 0.025, 0.01, m_iris, (0, 0, 1), 0.5))
    return p


def _face_y(b, x, z, out=0.01):
    """Superfície da frente do rosto (elipsoide da cabeça: 1.04 × 0.96 × 0.92 do raio)."""
    r = b["head"]
    k = 1.0 - (x / (1.04 * r)) ** 2 - (z / (0.92 * r)) ** 2
    return -0.96 * r * math.sqrt(max(0.05, k)) - out


def brows(ck, b, c, style, m):
    c = Vector(c)
    n = "base_brows_" + style
    p = []
    for sx in (-1, 1):
        x0, x1 = sx * 0.07, sx * 0.19
        z0, z1 = {"thin": (0.075, 0.075), "thick": (0.075, 0.08), "angry": (0.06, 0.1), "worried": (0.1, 0.065)}[style]
        w = 0.025 if style == "thin" else 0.045
        a = c + Vector((x0, _face_y(b, x0, z0, 0.012), z0))
        e = c + Vector((x1, _face_y(b, x1, z1, 0.012), z1))
        p.append(ck.blade("%s_%d" % (n, sx), a, e, w, 0.012, m, (0, 0, 1), 0.5))
    return p


def mouth(ck, b, c, style, m_mouth, m_teeth):
    c = Vector(c)
    n = "base_mouth_" + style
    z = -0.19
    p = []
    if style == "smile":                       # curva para cima
        for k in range(5):
            x = (k - 2) * 0.022
            zz = z + 0.004 * abs(k - 2) ** 1.6
            p.append(ck.ball("%s_%d" % (n, k), 0.011, c + Vector((x, _face_y(b, x, zz, 0.006), zz)), m_mouth, (1.3, 0.6, 0.8)))
    elif style == "neutral":
        p.append(ck.tube(n + "_line", c + Vector((-0.035, _face_y(b, -0.035, z, 0.006), z)), c + Vector((0.035, _face_y(b, 0.035, z, 0.006), z)), 0.008, 0.008, m_mouth, 6))
    elif style == "open":                      # boca aberta ("O" de surpresa / grito de guerra)
        p.append(ck.ball(n + "_o", 0.028, c + Vector((0, _face_y(b, 0, z, 0.0), z)), m_mouth, (1.0, 0.4, 1.2)))
    elif style == "fang":                      # sorriso com caninos
        for k in range(5):
            x = (k - 2) * 0.022
            zz = z + 0.004 * abs(k - 2) ** 1.6
            p.append(ck.ball("%s_%d" % (n, k), 0.011, c + Vector((x, _face_y(b, x, zz, 0.006), zz)), m_mouth, (1.3, 0.6, 0.8)))
        for sx in (-1, 1):
            x = sx * 0.025
            top = c + Vector((x, _face_y(b, x, z, 0.008), z + 0.002))
            p.append(ck.tube("%s_fang%d" % (n, sx), top, top + Vector((0, -0.002, -0.028)), 0.008, 0.001, m_teeth, 5))
    return p


def marks(ck, b, c, style, mats):
    c = Vector(c)
    n = "base_marks_" + style
    p = []
    if style == "scar":                        # risco na diagonal sobre o olho esquerdo
        for k in range(4):
            t0, t1 = k / 4, (k + 1) / 4
            x0, z0 = 0.06 + 0.12 * t0, 0.09 - 0.2 * t0
            x1, z1 = 0.06 + 0.12 * t1, 0.09 - 0.2 * t1
            p.append(ck.tube("%s_%d" % (n, k), c + Vector((x0, _face_y(b, x0, z0, 0.004), z0)), c + Vector((x1, _face_y(b, x1, z1, 0.004), z1)), 0.008, 0.008, mats["scar"], 5))
    elif style == "freckles":
        for sx in (-1, 1):
            for k, (dx, dz) in enumerate(((0.0, 0.0), (0.03, 0.012), (0.018, -0.022), (0.05, -0.008), (-0.02, -0.015))):
                x, z = sx * (0.14 + dx), -0.12 + dz
                p.append(ck.ball("%s_%d_%d" % (n, sx, k), 0.007, c + Vector((x, _face_y(b, x, z, 0.002), z)), mats["freckle"], (1, 0.4, 1)))
    elif style == "warpaint":                  # duas faixas sob cada olho
        for sx in (-1, 1):
            for k in range(2):
                z = -0.12 - k * 0.03
                a = c + Vector((sx * 0.08, _face_y(b, sx * 0.08, z, 0.004), z))
                e = c + Vector((sx * 0.2, _face_y(b, sx * 0.2, z - 0.01, 0.004), z - 0.01))
                p.append(ck.blade("%s_%d_%d" % (n, sx, k), a, e, 0.018, 0.006, mats["paint"], (0, 0, 1), 0.5))
    elif style == "blush":
        for sx in (-1, 1):
            x, z = sx * 0.16, -0.12
            p.append(ck.ball("%s_%d" % (n, sx), 0.035, c + Vector((x, _face_y(b, x, z, -0.006), z)), mats["blush"], (1.2, 0.3, 0.7)))
    elif style == "tattoo":                    # marca tribal na testa
        z0 = 0.16
        p.append(ck.ball(n + "_dot", 0.016, c + Vector((0, _face_y(b, 0, z0, 0.003), z0)), mats["paint"], (1, 0.4, 1)))
        for sx in (-1, 1):
            a = c + Vector((sx * 0.02, _face_y(b, sx * 0.02, z0, 0.003), z0))
            e = c + Vector((sx * 0.09, _face_y(b, sx * 0.09, z0 + 0.04, 0.003), z0 + 0.04))
            p.append(ck.blade("%s_wing%d" % (n, sx), a, e, 0.02, 0.006, mats["paint"], (0, 0, 1), 0.35))
    return p


def build_looks(ck, base, mode="all"):
    """Troca o cabelo/olhos únicos do corpo pelas variantes (uma malha cada, presas na cabeça).
    mode: "all" = todas (kit_looks_<sexo>.glb); "legacy" = só as que os kits já tinham (LEGACY_*); "none" = nenhuma."""
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and (o.name.startswith("base_hair") or o.name.startswith("base_head_eye") or o.name.startswith("base_head_hl")):
            bpy.data.objects.remove(o, do_unlink=True)
    if mode == "none":
        return []
    m_hair = ck.mat("hair", ck.KIT_HAIR, 0.7)
    m_beard = ck.mat("beard", ck.KIT_HAIR, 0.8)
    m_iris = ck.mat("iris", (0.12, 0.09, 0.16), 0.3)
    m_white = ck.mat("m_white", (1, 1, 1), 0.3, 0.5)
    b, c, rig = base["b"], base["head_c"], base["rig"]
    groups = [("base_hair_" + s, hair(ck, b, c, s, m_hair)) for s in (LEGACY_HAIR if mode == "legacy" else HAIR)]
    groups += [("base_beard_" + s, beard(ck, b, c, s, m_beard)) for s in (LEGACY_BEARDS if mode == "legacy" else BEARDS)]
    groups += [("base_eyes_" + s, eyes(ck, b, c, s, m_iris, m_white)) for s in EYES]
    groups += [("base_brows_" + s, brows(ck, b, c, s, m_hair)) for s in BROWS]
    m_mouth = ck.mat("m_mouth", (0.42, 0.14, 0.16), 0.6)
    groups += [("base_mouth_" + s, mouth(ck, b, c, s, m_mouth, m_white)) for s in MOUTHS]
    mk = {"scar": ck.mat("m_mark_scar", (0.78, 0.48, 0.44), 0.7), "freckle": ck.mat("m_mark_freckle", (0.62, 0.36, 0.24), 0.8),
          "paint": ck.mat("mark", (0.25, 0.4, 0.85), 0.6), "blush": ck.mat("m_mark_blush", (1.0, 0.55, 0.6), 0.9)}
    groups += [("base_marks_" + s, marks(ck, b, c, s, mk)) for s in MARKS]
    out = []
    for name, parts in groups:
        obj = ck._join(parts, name)
        ck._smooth(obj.data)
        ck.skin_rigid(obj, rig, "head")
        out.append(obj)
    return out


def build_looks_kit(ck, sex, out_dir=None):
    """Arquivo de aparência (kit_looks_<sexo>.glb): SÓ as malhas base_hair_/beard_/eyes_/brows_/mouth_/marks_ de TODOS os
    estilos, presas (peso 1 no osso head) ao esqueleto do kit genérico (18 juntas na skin do GLB, root ... foot.R). Sem corpo,
    sem clipes. Nos kits de quem usa escudo (SHIELD_CLASSES) a skin tem 19 juntas e shield_tip.L fica NO MEIO (índice 9, logo
    depois de hand.L): a lista deste arquivo NÃO é prefixo da deles. `head` é a junta 5 em todos os kits."""
    ck.clear()
    base = ck.build_base("base", sex, 0.0, ck.KIT_HAIR, "hair")
    keep = build_looks(ck, base, "all")
    rig = base["rig"]
    if out_dir:
        _os.makedirs(out_dir, exist_ok=True)
        path = _os.path.join(out_dir, "kit_looks_%s.glb" % sex)
        ck.deselect_everything()
        rig.hide_set(False)
        rig.select_set(True)
        for o in keep:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, use_active_scene=True, export_apply=False,
                                  export_animations=False, export_yup=True, export_materials="EXPORT", export_skins=True)
        print("exported", path, len(keep), "malhas")
    base["looks"] = keep
    return base
