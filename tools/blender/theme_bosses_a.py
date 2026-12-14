"""Masmorras Temáticas (GDD design/gdd/masmorras-tematicas.md §3.2 / §11) — chefes finais e secretos, lote A: cinco
modelos novos de peças rígidas (uma malha por osso, lumeria_bosses._Parts; todo osso com chave de rot/loc/ESCALA em todo
clipe, swarm_bosses._sclip). Brilho só em materiais `glow_<id>_*`; os tons são mais escuros do que parecem (o toon clareia).

  mob_tdg_frost_final    Vasthra, o Wyrm de Geada (Mosteiro do Pico Gelado): dragão de gelo de quatro patas e duas asas
                         grandes (osso `wing_*` + ponta `wtip_*`, que dobra), pescoço comprido (`neck`), cabeça com chifres
                         de gelo, leque de cristas e barbicha de pingentes, mandíbula (`jaw`), fileira de cristais no lombo,
                         cauda em dois ossos com uma maça de cristais. `core` = papo aceso no peito (escala = carga do
                         sopro); `breath` = jato de geada guardado DENTRO do focinho, que só cresce em escala.
                         Próprios: `cast_ground` 10 = decola, paira e sopra a faixa de geada; `slam` 8 = cai do alto de
                         asas abertas (o pouso); `fly` = laço pairando (fase de voo). ~5,1 m do focinho à cauda,
                         envergadura ~5,0 m aberta (dobrada no chão ~2,5 m), chifres a ~2,2 m. Escala sugerida 1,5.
  mob_tdg_frost_secret   O Primeiro Abade: monge gigante congelado dentro de um hábito de gelo em forma de SINO (osso
                         `robe`, parado: aros, barra em pingentes, neve nos ombros), capuz com neve, barba de pingentes,
                         contas de gelo na mão -X e, na mão +X, o báculo-canga de onde pende o grande sino de bronze
                         (osso `bell`, filho do braço: balança; badalo aceso no osso `clapper`).
                         Próprios: `cast_channel` 14 = ergue o sino, bate e TUDO para (as chaves ficam imóveis até o fim:
                         tempo congelado); `summon` 11 = três badaladas. ~3,3 m (báculo), sino-hábito de 2,3 m de
                         diâmetro. Escala sugerida 1,3.
  mob_tdg_ship_final     Capitão Morwen Breu (A Viúva de Breu): capitão pirata espectral que FLUTUA (sem pernas: o casaco
                         rasgado acaba em farrapos e fiapos de névoa, osso `tail`), bicorne largo com pluma, barba em
                         tranças de corda, dragonas, faixa e corrente. Mão +X = gancho-âncora (uma âncora de navio no
                         lugar da mão); mão -X = lanterna erguida (osso `lantern`, filho do braço: balança; chama
                         `glow_*_ghost`). Próprios: `summon` 11 = ergue a lanterna e crava a âncora (chama a tripulação).
                         ~3,2 m até a pluma, barra a ~0,2 m do chão. Escala sugerida 1,2.
  mob_tdg_ship_secret    A Viúva: a carranca de proa de um navio afogado, viva. Mulher de madeira entalhada, inclinada
                         para a frente como figura de proa, saindo de um pedaço de casco (quilha, cavernas e tábuas
                         quebradas, osso `root`) em cima de uma onda (osso `wave`: anel de água e espuma que cresce em
                         escala). Cabelo de algas compridas (`hair`), véu de rede de pesca, cracas, restos de tinta e
                         dourado, pérola acesa no peito (`core`) e o timão partido girando atrás das costas (`wheel`).
                         Próprios: `cast_ground` 10 = Maré que Sobe (os braços sobem e a onda incha). ~2,75 m de
                         altura, onda de 3 m de diâmetro. Escala sugerida 1,3.
  mob_tdg_library_final  Arquimago Selen Vaux (Biblioteca Velada): arquimago alto de manto índigo até o chão, gola-leque
                         de páginas em pé, capuz com venda (a biblioteca é velada), mangas largas, a página grande que
                         paira atrás dos ombros (`page`), o pergaminho comprido no chão (`tail`), cinco livros abertos em
                         volta (`orbit`) e o cajado com a lanterna de páginas na mão +X (`glow_*_page`).
                         Próprios: `cast` 10 = Portal (o cajado risca um círculo e os livros fecham o anel à frente);
                         `cast_channel` 14 = A Página Final (a página sobe, vira de frente e cresce; os livros giram alto).
                         O `idle` tem 96 quadros (uma volta inteira dos livros). ~3,45 m até o alto da página, roda de
                         livros de 3,2 m. Escala sugerida 1,2.

Clipes (24 fps): `idle run hit die dash jump` + todos os de FAMILIES de swarm_bosses (= ck.MOB_BOSS_KEEP + attack cast
block + maul pounce slam roar brace), com o impacto no quadro de EntityView.IMPACT_FRAME; os próprios de cada modelo entram
pelo dicionário `own`. Chão: `_plant` (swarm_bosses) roda no fim e imprime `PLANT <modelo> <clipe>+<m>` quando precisou
subir a raiz (tem de sair só no `die`).

    import mob_kit; mob_kit.build_all(r"<abs>/assets/models", only=set(theme_bosses_a.BUILDERS))
Prévia (frente/costas/lado/câmera do jogo/de cima), poses, conta de chão e export sem janela:
    blender -b --factory-startup --python tools/blender/theme_bosses_preview.py -- --out=<pasta ABSOLUTA>
        [--only=mob_tdg_frost_final] [--poses=idle:1,attack:5,cast_ground:12,die:30] [--ground] [--export=<abs assets/models>]
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import chibi_kit as ck
import lowpoly_lib as lp
import mob_kit as mk
import boss_gestures as bg
import lumeria_kit as lk
import lumeria_mobs as lm
import lumeria_bosses as lb
import swarm_bosses as sb

V = Vector
Z0 = (0, 0, 0)
ONE = (1, 1, 1)
r, p, limb = bg.r, bg.p, bg.limb
K = sb.K
_flat = lb._flat
s, c = math.sin, math.cos


# ---------------------------------------------------------------------------
# helpers de malha
# ---------------------------------------------------------------------------
def _mats(cid):
    """m(nome, cor, aspereza, emissão): emissão > 0 vira `glow_<id>_<nome>` (o jogo só acende os glow_*)."""
    return lambda n, col, rough=0.8, em=0.0: ck.mat(("glow_%s_%s" if em > 0 else "m_%s_%s") % (cid, n), col, rough, em)


def _bones(spec):
    """{osso: (pivô, pai)} -> ossos de pé (x = X, y = para cima, z = para a frente = -Y do mundo)."""
    return {n: (tuple(h), (h[0], h[1], h[2] + 0.2), par) for n, (h, par) in spec.items()}


def _membrane(name, pts, material, thick=0.03):
    """Membrana/placa plana pelos pontos (leque do 1º), com espessura pela normal."""
    pts = [V(q) for q in pts]
    n = V((0, 0, 0))
    for i in range(1, len(pts) - 1):
        n += (pts[i] - pts[0]).cross(pts[i + 1] - pts[0])
    n = n.normalized() * thick * 0.5
    b = bmesh.new()
    top = [b.verts.new(q + n) for q in pts]
    bot = [b.verts.new(q - n) for q in pts]
    k = len(pts)
    for i in range(1, k - 1):
        b.faces.new((top[0], top[i], top[i + 1]))
        b.faces.new((bot[0], bot[i + 1], bot[i]))
    for i in range(k):
        j = (i + 1) % k
        b.faces.new((top[i], bot[i], bot[j], top[j]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    return _flat(ck.mesh_from(name, b, material))


def _puddle(name, cc, radii, z, material, a0=0.0, skirt=1.05):
    """Poça de contorno irregular (um raio por vértice da borda), tampo plano em z e saia até o chão. Sem aro: não pode ler como marca de chão."""
    b = bmesh.new()
    n = len(radii)
    mid = b.verts.new((cc[0], cc[1], z))
    top = [b.verts.new((cc[0] + c(a0 + math.tau * i / n) * q, cc[1] + s(a0 + math.tau * i / n) * q, z)) for i, q in enumerate(radii)]
    bot = [b.verts.new((cc[0] + c(a0 + math.tau * i / n) * q * skirt, cc[1] + s(a0 + math.tau * i / n) * q * skirt, 0.0)) for i, q in enumerate(radii)]
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((mid, top[i], top[j]))
        b.faces.new((top[i], bot[i], bot[j], top[j]))
    return _flat(ck.mesh_from(name, b, material))


def _crystal(name, base, tip, rad, material, segs=6):
    """Cristal facetado: prisma de `segs` lados que afina e fecha em ponta."""
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.62)
    return [_flat(ck.tube(name, base, mid, rad, rad * 0.86, material, segs)), _flat(ck.tube(name + "_t", mid, tip, rad * 0.86, rad * 0.04, material, segs))]


def _icicles(name, pts, length, rad, material, rnd, d=(0, 0, -1)):
    """Pingentes de gelo pendurados nos pontos."""
    d = V(d)
    out = []
    for i, q in enumerate(pts):
        q = V(q)
        k = rnd.uniform(0.6, 1.25)
        out.append(_flat(ck.tube("%s%d" % (name, i), q - d * 0.02, q + d * length * k, rad * rnd.uniform(0.8, 1.2), rad * 0.06, material, 5)))
    return out


def _circle(n, rad, z, a0=0.0, depth=1.0, y=0.0):
    return [V((c(a0 + math.tau * k / n) * rad, s(a0 + math.tau * k / n) * rad * depth + y, z)) for k in range(n)]


def _cut(o, keep):
    """Apaga as faces cujo centro `keep(centro)` recusa (meia-calota de capuz, por exemplo)."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[f for f in b.faces if not keep(f.calc_center_median())], context="FACES")
    b.to_mesh(o.data)
    b.free()
    return o


def _book(name, at, yaw, tilt, size, M, open_=True):
    """Livro (aberto em V ou fechado) centrado em `at`: capa, miolo de páginas e fita. yaw/tilt em radianos."""
    at = V(at)
    fx, fy = V((c(yaw), s(yaw), 0)), V((-s(yaw), c(yaw), 0))
    up = V((0, 0, 1))
    w, h, t = size, size * 1.35, size * 0.2
    out = []

    def slab(nm, a, b_, cc, dd, thick, mat):
        """placa pelos 4 cantos"""
        return _membrane(nm, [a, b_, cc, dd], mat, thick)

    if open_:
        for sd in (-1, 1):
            a = c(tilt) * sd
            side = fx * a * w + up * s(tilt) * w
            spine = at - fy * h * 0.5
            q = [spine, spine + side, spine + side + fy * h, spine + fy * h]
            out.append(slab("%s_cover%d" % (name, sd), *[x - up * t * 0.5 for x in q], thick=t * 0.4, mat=M["cover"]))
            qi = [spine + (x - spine) * 0.93 + fy * h * 0.035 for x in q]
            out.append(slab("%s_pages%d" % (name, sd), *[x + up * t * 0.12 for x in qi], thick=t * 0.7, mat=M["paper"]))
            for k in range(3):                         # linhas de tinta
                y0 = 0.22 + 0.22 * k
                l0 = spine + side * 0.2 + fy * h * y0
                l1 = spine + side * 0.82 + fy * h * y0
                out.append(slab("%s_ink%d_%d" % (name, sd, k), l0, l1, l1 + fy * h * 0.05, l0 + fy * h * 0.05, thick=t * 0.9, mat=M["ink"]))
        out.append(ck.tube(name + "_spine", at - fy * h * 0.52 - up * t * 0.5, at + fy * h * 0.52 - up * t * 0.5, t * 0.45, t * 0.45, M["gilt"], 5))
        out.append(slab(name + "_ribbon", at + fy * h * 0.5, at + fy * h * 0.5 + fx * w * 0.12, at + fy * h * 0.86 + fx * w * 0.16 - up * w * 0.3,
                        at + fy * h * 0.84 - up * w * 0.3, thick=0.012, mat=M["ribbon"]))
    else:
        raw = [_flat(ck.box(name + "_block", (w, h * 0.96, t * 1.6), (0, 0, 0), M["paper"])), _flat(ck.box(name + "_back", (t * 0.4, h * 1.02, t * 2.1), (-w * 0.53, 0, 0), M["gilt"]))]
        for sd in (-1, 1):
            raw.append(_flat(ck.box("%s_cover%d" % (name, sd), (w * 1.06, h * 1.02, t * 0.3), (0, 0, sd * t * 0.9), M["cover"])))
        for o in raw:
            for v in o.data.vertices:
                q = v.co.copy()
                z = q.z * c(tilt) + q.x * s(tilt)
                x = q.x * c(tilt) - q.z * s(tilt)
                v.co = at + fx * x + fy * q.y + up * z
        out += raw
    return out


def _lathe(name, prof, material, segs=14, at=(0, 0), flat=False):
    """Peça torneada: prof = [(z, raio)] de cima para baixo ou de baixo para cima."""
    out = []
    for i in range(len(prof) - 1):
        (z0, r0), (z1, r1) = prof[i], prof[i + 1]
        o = ck.tube("%s%d" % (name, i), (at[0], at[1], z0), (at[0], at[1], z1), r0, r1, material, segs)
        out.append(_flat(o) if flat else o)
    return out


def _varc(name, cc, rad, thick, material, a0=0.0, a1=math.tau, n=20, segs=5):
    """Arco em pé (plano XZ, de frente para -Y) em volta de cc: aro do timão, alças."""
    cc = V(cc)
    closed = abs(a1 - a0 - math.tau) < 1e-4
    k = n if closed else n + 1
    pts = [cc + V((c(a0 + (a1 - a0) * i / n) * rad, 0, s(a0 + (a1 - a0) * i / n) * rad)) for i in range(k)]
    return lb._sweep(name, pts, [thick] * k, material, segs, closed)


# ---------------------------------------------------------------------------
# helpers de clipe
# ---------------------------------------------------------------------------
def _loop(n, step, fn):
    """Laço de n quadros: fn(fase) -> (rot, loc[, escala])."""
    return sb._lp(n, step, fn)


def _fill(keys, end, rest, die=False):
    """Ossos com pose de descanso própria (asas dobradas): toda lista começa em 1 e acaba em `end` nessa pose."""
    out = dict(keys)
    for b, pose in rest.items():
        ks = list(out.get(b) or [])
        if not ks or ks[0][0] > 1:
            ks.insert(0, K(1, *pose))
        if ks[-1][0] < end:
            ks.append((end,) + tuple(ks[-1][1:]) if die else K(end, *pose))
        out[b] = ks
    return out


def _finish_clips(arm, cid, G, own, base, rest=None, extra=None):
    """G = gestos das famílias, own = próprios, base = {idle, run, hit, die, dash, jump: (chaves, fim)}, extra = laços a mais."""
    rest = rest or {}
    fix = lambda t: (_fill(t[0], t[2], rest), t[1], t[2])
    sb._families(arm, {g: fix(t) for g, t in G.items()}, {n: fix(t) for n, t in (own or {}).items()})
    for nm, loop in (("idle", True), ("run", True), ("hit", False), ("die", False), ("dash", False), ("jump", False)):
        keys, end = base[nm]
        sb._sclip(arm, nm, end, _fill(keys, end, rest, nm == "die"), loop)
    for nm, (keys, end) in (extra or {}).items():
        sb._sclip(arm, nm, end, _fill(keys, end, rest), True)
    sb._plant(arm, cid)


def _upright(C):
    """Gestos das famílias para chefe de pé (ossos root, body, head, arm_r = +X, arm_l = -X; braços pendurados, bg.limb).
    C: `lift` = quanto do pulo da raiz vale (hábito até o chão: pouco) ; `fx(gesto)` = chaves a mais/trocadas dos ossos
    próprios do modelo ; `post(chaves)` = ossos que seguem outros (sino, lanterna, casaco). Devolve (G, base)."""
    ku = C.get("lift", 0.4)
    fx = C.get("fx") or (lambda g: {})
    post = C.get("post") or (lambda keys: keys)
    L = lambda b, seq: [K(k[0], k[1]) for k in limb(b, seq)]
    both = lambda seq: {"arm_r": L("arm_r", seq), "arm_l": L("arm_l", seq)}
    up = lambda seq: [K(k[0], Z0, p(max(k[1], 0.0) * ku, *k[2:])) for k in seq]
    R = lambda seq: [K(k[0], k[1], k[2] if len(k) > 2 else Z0) for k in seq]

    def g(name, keys):
        keys.update(fx(name))
        return post(keys)

    # corte (5): arma a mão +X no alto e risca em diagonal
    strike = g("strike", {"root": up([(3, 0.1, -0.06), (5, 0.12, 0.16), (8, 0.1, 0.12), (12, 0.04, 0.03)]),
                          "body": R([(3, r(-5, -22)), (5, r(9, 26)), (8, r(8, 20)), (12, r(3, 5))]),
                          "head": R([(3, r(-8, 10)), (5, r(8, -12)), (10, r(3))]),
                          "arm_r": L("arm_r", [(3, -135, 30), (5, -48, -22), (8, -40, -26), (12, -14)]),
                          "arm_l": L("arm_l", [(3, 12, 26), (5, 26, 32), (12, 5)])})
    # bote (5): recolhe e dispara para a frente
    lunge = g("lunge", {"root": up([(3, 0.12, -0.16), (5, 0.24, 0.5), (8, 0.24, 0.46), (12, 0.14, 0.2), (16, 0.04, 0.05)]),
                        "body": R([(3, r(-8)), (5, r(15, 8)), (8, r(14, 8)), (12, r(6)), (16, r(1))]),
                        "head": R([(3, r(10)), (5, r(-12)), (12, r(-3))]),
                        "arm_r": L("arm_r", [(3, 30, 20), (5, -100, 0), (8, -96, 0), (12, -40), (16, -8)]),
                        "arm_l": L("arm_l", [(3, -20, 20), (5, 42, 26), (8, 38, 26), (14, 5)])})
    # magia no chão (10): as duas mãos sobem e descem de uma vez
    ground = {"root": up([(5, 0.22, 0), (8, 0.32, 0), (10, 0.08, 0.05), (14, 0.07, 0.05), (18, 0.04, 0.02)]),
              "body": R([(5, r(-8)), (8, r(-10)), (10, r(12)), (14, r(11)), (18, r(3))]),
              "head": R([(8, r(-15)), (10, r(14)), (16, r(4))])}
    ground.update(both([(5, -150, 30), (8, -165, 25), (10, -52, 14), (14, -48, 14), (18, -20)]))
    ground = g("ground", ground)
    # grito (7): os braços abrem de par em par, a cabeça sobe e treme
    shout = {"root": up([(4, 0.02, 0), (7, 0.26, 0), (13, 0.26, 0), (18, 0.08, 0)]),
             "body": R([(4, r(8)), (7, r(-10)), (10, r(-9, 0, 3)), (13, r(-10, 0, -3)), (18, r(-3))]),
             "head": R([(4, r(10), p(-0.02)), (7, r(-16, 12), p(0.04)), (10, r(-14, -12, 4), p(0.05)), (13, r(-16, 12, -4), p(0.04)), (18, r(-4), p(0.01))])}
    shout.update(both([(4, -30, -10), (7, -50, 110), (10, -54, 118), (13, -48, 110), (17, -20, 30)]))
    shout = g("shout", shout)
    # giro (8): uma volta inteira
    spin = g("spin", {"root": [K(1), K(4, r(0, -40), p(0.1 * ku)), K(8, r(0, 150), p(0.18 * ku)), K(12, r(0, 330), p(0.16 * ku)), K(15, r(0, 372), p(0.08 * ku)),
                               K(19, r(0, 360), p(0.02 * ku)), K(24, r(0, 360))],
                      "body": R([(4, r(4)), (8, r(6)), (12, r(5)), (19, r(1))]),
                      "head": R([(8, r(-6), p(0.03)), (14, r(-4), p(0.03)), (20, Z0)]),
                      "arm_r": L("arm_r", [(4, -20, 30), (8, -72, 84), (12, -70, 86), (15, -60, 60), (20, -12, 8)]),
                      "arm_l": L("arm_l", [(4, -20, 30), (8, -60, 80), (12, -58, 82), (15, -40, 50), (20, -8, 6)])})
    # guarda (6): os braços cruzam à frente
    brace = {"root": up([(6, 0.02, -0.04), (12, 0.02, -0.04)]), "body": R([(6, r(7)), (12, r(6))]), "head": R([(6, r(10)), (12, r(10))])}
    brace.update(both([(6, -78, -34), (12, -76, -34), (15, -30, -10)]))
    brace = g("brace", brace)
    hit = {"root": up([(2, 0.03, -0.1), (5, 0.03, -0.04)]), "body": R([(2, r(-9, 0, 5)), (5, r(4, 0, -3))]),
           "head": R([(2, r(-16, 0, 10), p(0.02)), (5, r(6, 0, -4))])}
    hit.update(both([(2, -28, 22), (5, 6)]))
    hit = g("hit", hit)
    dash = g("dash", {"root": up([(3, 0.2, 0.3), (9, 0.2, 0.3)]), "body": R([(3, r(15)), (9, r(15))]), "head": R([(3, r(-10)), (9, r(-10))]),
                      **both([(3, 40, 20), (9, 40, 20)])})
    jump = g("jump", {"root": up([(3, 0, 0), (7, 1.0, 0), (11, 0.1, 0)]), "body": R([(3, r(5)), (7, r(-6)), (11, r(3))]), **both([(3, -10, 5), (7, -60, 50), (11, -15, 10)])})
    G = {"strike": (strike, 5, 16), "lunge": (lunge, 5, 20), "ground": (ground, 10, 22), "shout": (shout, 7, 22), "spin": (spin, 8, 24), "brace": (brace, 6, 18)}
    return G, {"hit": (hit, 10), "dash": (dash, 12), "jump": (jump, 14)}


def _arm_bones(spec, x, z, drop=0.35):
    """Acrescenta os dois braços pendurados (pivô no ombro, osso para baixo: eixos do bg.limb)."""
    spec = dict(spec)
    spec["arm_r"] = ((x, 0, z), (x, 0, z - drop), "body")
    spec["arm_l"] = ((-x, 0, z), (-x, 0, z - drop), "body")
    return spec


# ---------------------------------------------------------------------------
# Vasthra, o Wyrm de Geada
# ---------------------------------------------------------------------------
SCALE_B = (0.2, 0.36, 0.56)          # escama azul-fundo
SCALE_D = (0.12, 0.2, 0.38)
BELLY = (0.58, 0.7, 0.8)
ICE = (0.6, 0.8, 0.9)
ICE_L = (0.78, 0.89, 0.94)
MEMBRANE = (0.34, 0.6, 0.7)
MEMBRANE_D = (0.19, 0.33, 0.5)
FROST_GLOW = (0.55, 0.9, 1.0)
WYRM_FOLD = (22.0, 40.0, 60.0)       # asas no chão: (sobe°, varre para trás°, dobra da ponta°)
WYRM_SPINE = [((0, 0.8, 0.82), 0.27), ((0, 0.25, 0.9), 0.38), ((0, -0.3, 0.98), 0.4), ((0, -0.62, 1.05), 0.27)]
WYRM_BONES = _bones({
    "root": ((0, 0, 0), None),
    "body": ((0, 0.2, 0.85), "root"),
    "core": ((0, -0.62, 0.84), "body"),
    "neck": ((0, -0.6, 1.05), "body"),
    "head": ((0, -1.18, 1.62), "neck"),
    "jaw": ((0, -1.4, 1.58), "head"),
    "breath": ((0, -1.6, 1.6), "head"),
    "wing_r": ((0.34, -0.3, 1.12), "body"), "wing_l": ((-0.34, -0.3, 1.12), "body"),
    "wtip_r": ((1.35, -0.55, 1.5), "wing_r"), "wtip_l": ((-1.35, -0.55, 1.5), "wing_l"),
    "leg_fr": ((0.38, -0.38, 0.85), "body"), "leg_fl": ((-0.38, -0.38, 0.85), "body"),
    "leg_br": ((0.42, 0.62, 0.82), "body"), "leg_bl": ((-0.42, 0.62, 0.82), "body"),
    "tail": ((0, 0.8, 0.82), "body"),
    "tail2": ((0, 1.7, 0.5), "tail"),
})


def _wyrm_top(y):
    """z do alto do lombo em y (pela espinha do tronco)."""
    sp = WYRM_SPINE
    for i in range(len(sp) - 1):
        (a, ra), (b_, rb) = sp[i], sp[i + 1]
        if b_[1] <= y <= a[1]:
            t = (a[1] - y) / (a[1] - b_[1])
            return a[2] + (b_[2] - a[2]) * t + (ra + (rb - ra) * t) * 0.92
    return sp[0][0][2] + sp[0][1]


def frost_wyrm(cid="mob_tdg_frost_final"):
    arm = lp.make_armature("rig_" + cid, WYRM_BONES)
    m = _mats(cid)
    sc_, dark, belly, ice, ice_l = m("scale", SCALE_B, 0.6), m("scale_d", SCALE_D, 0.6), m("belly", BELLY, 0.7), m("ice", ICE, 0.25), m("ice_l", ICE_L, 0.2)
    memb, memb_d, ink = m("membrane", MEMBRANE, 0.7), m("membrane_d", MEMBRANE_D, 0.7), m("ink", (0.06, 0.09, 0.16), 0.5)
    glow, eye = m("frost", FROST_GLOW, 0.3, 1.5), m("eye", (0.75, 0.96, 1.0), 0.3, 2.0)
    P = lb._Parts()
    rnd = random.Random(71)

    # ---------------- tronco ----------------
    body = mk.skin_body("body", WYRM_SPINE, [(i, i + 1) for i in range(len(WYRM_SPINE) - 1)], sc_)
    P.add("body", body, mk.blob("belly", 0.3, (0, 0.05, 0.68), belly, (0.9, 2.3, 0.6)), mk.blob("chest", 0.3, (0, -0.5, 0.8), belly, (0.95, 1.0, 0.8)))
    for sx in (-1, 1):                                     # ombros e ancas escuros (massa onde nascem asa e pata)
        P.add("body", mk.blob("shoulder%d" % sx, 0.24, (sx * 0.33, -0.34, 1.02), dark, (0.8, 1.1, 1.0), 2),
              mk.blob("haunch%d" % sx, 0.27, (sx * 0.36, 0.6, 0.86), dark, (0.75, 1.2, 1.0), 2))
        for k in range(3):                                 # cristais de ombro, para fora e para trás
            b0 = V((sx * (0.36 + 0.05 * k), -0.4 + 0.16 * k, 1.16))
            P.add("body", _crystal("shcr%d_%d" % (sx, k), b0, b0 + V((sx * (0.3 - 0.05 * k), 0.16 + 0.08 * k, 0.34 - 0.06 * k)), 0.085 - 0.01 * k, ice if k != 1 else ice_l))
    for i in range(6):                                     # fileira de cristais do lombo
        y = -0.52 + i * 0.26
        z = _wyrm_top(y) - 0.06
        h = (0.4, 0.56, 0.62, 0.52, 0.42, 0.32)[i]
        P.add("body", _crystal("spine%d" % i, (0, y, z), (0, y + 0.16, z + h), 0.11, glow if i in (1, 3) else (ice_l if i % 2 else ice)))
        for sx in (-1, 1):
            P.add("body", _crystal("spine%d_%d" % (i, sx), (sx * 0.14, y + 0.1, z - 0.05), (sx * 0.3, y + 0.22, z + h * 0.42), 0.07, ice))

    # ---------------- papo aceso (core) ----------------
    P.add("core", mk.blob("sac", 0.17, (0, -0.68, 0.86), glow, (1.0, 0.8, 1.05), 2))
    for sx in (-1, 1):
        P.add("core", mk.blob("sac%d" % sx, 0.09, (sx * 0.14, -0.66, 1.0), glow, (1, 0.8, 1), 2))

    # ---------------- pescoço ----------------
    npts = [((0, -0.56, 1.05), 0.25), ((0, -0.9, 1.38), 0.2), ((0, -1.2, 1.62), 0.17)]
    P.add("neck", mk.skin_body("neck", npts, [(0, 1), (1, 2)], sc_))
    for i, t in enumerate((0.2, 0.42, 0.64, 0.84)):
        q = V((0, -0.56 - 0.64 * t, 1.05 + 0.57 * t))
        nb = V((0, 0.66, 0.75)).normalized()               # costas do pescoço
        P.add("neck", _crystal("ncr%d" % i, q + nb * 0.14, q + nb * (0.4 - 0.04 * i) + V((0, 0.1, 0)), 0.075, ice_l if i % 2 else ice))
        nf = -nb
        P.add("neck", mk.blob("throat%d" % i, 0.11, q + nf * 0.13, belly, (1.1, 0.8, 0.8), 2))

    # ---------------- cabeça ----------------
    P.add("head", mk.blob("skull", 0.25, (0, -1.36, 1.68), sc_, (0.95, 1.25, 0.85)),
          lb._sweep("snout", [(0, -1.46, 1.67), (0, -1.72, 1.64), (0, -1.96, 1.6)], [0.19, 0.15, 0.1], sc_, 8),
          mk.blob("nose", 0.1, (0, -1.97, 1.62), dark, (1.0, 0.8, 0.8), 2),
          _crystal("nasal", (0, -1.86, 1.68), (0, -1.9, 1.9), 0.06, ice_l))
    for sx in (-1, 1):
        P.add("head", mk.blob("brow%d" % sx, 0.1, (sx * 0.16, -1.5, 1.8), dark, (1.0, 1.6, 0.6), 2),
              ck.ball("eye%d" % sx, 0.05, (sx * 0.19, -1.55, 1.74), eye, (0.7, 1.2, 0.8)),
              _crystal("horn%d" % sx, (sx * 0.14, -1.24, 1.82), (sx * 0.42, -0.62, 2.22), 0.1, ice_l),
              _crystal("horn_b%d" % sx, (sx * 0.2, -1.2, 1.72), (sx * 0.6, -0.86, 1.86), 0.075, ice),
              _crystal("cheek%d" % sx, (sx * 0.2, -1.36, 1.6), (sx * 0.5, -1.16, 1.5), 0.06, ice))
        # leque de crista entre os chifres (membrana clara): lido de cima
        P.add("head", _membrane("frill%d" % sx, [(sx * 0.05, -1.22, 1.84), (sx * 0.4, -0.66, 2.18), (sx * 0.14, -0.72, 2.02), (0, -0.84, 2.06)], memb, 0.025))
        for k in range(4):                                 # dentes de cima
            y = -1.58 - 0.1 * k
            P.add("head", mk.cone("tooth%d_%d" % (sx, k), (sx * (0.13 - 0.012 * k), y, 1.6 - 0.008 * k), (sx * (0.13 - 0.012 * k), y - 0.01, 1.5 - 0.006 * k), 0.026, ice_l, 5))
    P.add("head", _membrane("frill_mid", [(0, -1.24, 1.86), (0.012, -0.8, 2.1), (-0.012, -0.8, 2.1)], ice, 0.04))

    # ---------------- mandíbula + barbicha de pingentes ----------------
    P.add("jaw", lb._sweep("jaw", [(0, -1.36, 1.55), (0, -1.66, 1.52), (0, -1.92, 1.52)], [0.14, 0.11, 0.07], belly, 8))
    for sx in (-1, 1):
        for k in range(3):
            y = -1.62 - 0.1 * k
            P.add("jaw", mk.cone("ltooth%d_%d" % (sx, k), (sx * (0.09 - 0.01 * k), y, 1.55), (sx * (0.09 - 0.01 * k), y - 0.01, 1.64), 0.022, ice_l, 5))
    P.add("jaw", _icicles("beard", [(0, -1.5, 1.44), (0.07, -1.42, 1.44), (-0.07, -1.42, 1.44), (0, -1.66, 1.45)], 0.26, 0.045, ice_l, rnd))

    # ---------------- sopro (guardado dentro do focinho; só cresce em escala) ----------------
    P.add("breath", _flat(ck.tube("jet", (0, -1.62, 1.6), (0, -1.9, 1.6), 0.02, 0.07, glow, 7)))
    for k in range(3):
        a = math.tau * k / 3
        P.add("breath", _flat(ck.tube("jet_s%d" % k, (0, -1.7, 1.6), (c(a) * 0.05, -1.9, 1.6 + s(a) * 0.05), 0.018, 0.004, ice_l, 4)))

    # ---------------- asas: braço + membrana de dentro (wing) ; dedos + membrana de fora (wtip) ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        S, W = V((sx * 0.34, -0.3, 1.12)), V((sx * 1.35, -0.55, 1.5))
        T0, T1 = V((sx * 0.3, 0.6, 1.0)), V((sx * 1.2, 0.52, 1.24))
        F = [V((sx * 2.45, -0.72, 1.64)), V((sx * 2.4, 0.08, 1.48)), V((sx * 1.82, 0.72, 1.34))]
        P.add("wing_" + sfx, ck.tube("warm" + sfx, S, W, 0.085, 0.06, dark, 7), ck.ball("wrist" + sfx, 0.08, W, dark),
              _membrane("wmem" + sfx, [S, W, T1, T0], memb, 0.03),
              _membrane("wmem_in" + sfx, [S.lerp(W, 0.2) + V((0, 0.1, 0.012)), S.lerp(W, 0.86) + V((0, 0.12, 0.012)), T1.lerp(W, 0.2) + V((0, 0, 0.012)),
                                          T0.lerp(S, 0.25) + V((sx * 0.1, 0, 0.012))], memb_d, 0.03),
              _crystal("wclaw" + sfx, W, W + V((sx * 0.1, -0.3, 0.16)), 0.05, ice_l))
        P.add("wing_" + sfx, _icicles("wice" + sfx, [T0.lerp(T1, t) for t in (0.25, 0.5, 0.75)], 0.16, 0.035, ice_l, rnd))
        tip = "wtip_" + sfx
        P.add(tip, _membrane("tmem" + sfx, [W, F[0], F[1], F[2], T1], memb, 0.03))
        for k, f in enumerate(F):
            P.add(tip, lb._sweep("finger%s%d" % (sfx, k), [W, W.lerp(f, 0.5) + V((0, 0, 0.05)), f], [0.055, 0.04, 0.016], dark, 5))
            P.add(tip, _crystal("ftip%s%d" % (sfx, k), f, f + (f - W).normalized() * 0.2, 0.035, ice_l, 5))
        for k in range(2):                                 # nervura clara entre os dedos (lida de cima)
            a_, b_ = F[k].lerp(F[k + 1], 0.5), W.lerp(F[k].lerp(F[k + 1], 0.5), 0.3)
            P.add(tip, _membrane("tpanel%s%d" % (sfx, k), [b_ + V((0, 0, 0.014)), F[k].lerp(W, 0.14) + V((0, 0, 0.014)), a_ + V((0, 0, 0.014)), F[k + 1].lerp(W, 0.14) + V((0, 0, 0.014))],
                                 memb_d, 0.03))
        P.add(tip, _icicles("tice" + sfx, [F[1].lerp(F[2], 0.5), F[2].lerp(T1, 0.4), F[0].lerp(F[1], 0.55)], 0.18, 0.035, ice_l, rnd))

    # ---------------- patas ----------------
    for sx, sfx in ((1, "r"), (-1, "l")):
        hip, kn, ft = V((sx * 0.42, -0.36, 0.74)), V((sx * 0.46, -0.3, 0.42)), V((sx * 0.46, -0.44, 0.1))
        P.add("leg_f" + sfx, mk.blob("fthigh" + sfx, 0.2, hip, sc_, (0.8, 1.0, 1.3), 2), ck.tube("fshin" + sfx, kn + V((0, 0, 0.1)), ft, 0.11, 0.085, sc_, 7),
              mk.blob("ffoot" + sfx, 0.14, ft + V((0, -0.08, -0.03)), dark, (1.0, 1.4, 0.48), 2), _crystal("fknee" + sfx, kn, kn + V((sx * 0.12, 0.2, 0.2)), 0.055, ice))
        hip, kn, ft = V((sx * 0.47, 0.62, 0.7)), V((sx * 0.5, 0.78, 0.42)), V((sx * 0.5, 0.66, 0.1))
        P.add("leg_b" + sfx, mk.blob("bthigh" + sfx, 0.26, hip, sc_, (0.8, 1.2, 1.3), 2), ck.tube("bshin" + sfx, kn + V((0, -0.04, 0.1)), ft, 0.12, 0.09, sc_, 7),
              mk.blob("bfoot" + sfx, 0.15, ft + V((0, -0.1, -0.03)), dark, (1.0, 1.5, 0.48), 2), _crystal("bknee" + sfx, kn, kn + V((sx * 0.1, 0.26, 0.16)), 0.06, ice))
        for bone, fy in (("leg_f" + sfx, -0.52), ("leg_b" + sfx, 0.56)):
            for k in (-1, 0, 1):
                a_ = V((sx * 0.46 + (0.04 if bone[4] == "b" else 0) * sx + k * 0.07, fy - 0.14, 0.07))
                P.add(bone, mk.cone("claw%s%s%d" % (bone[4], sfx, k), a_, a_ + V((k * 0.03, -0.17, -0.045)), 0.034, ice_l, 5))

    # ---------------- cauda (dois ossos) e a maça de cristais ----------------
    P.add("tail", lb._sweep("tail", lb._cr([(0, 0.74, 0.84), (0, 1.2, 0.68), (0, 1.72, 0.5)], 3), (0.26, 0.15), sc_, 8))
    for i, t in enumerate((0.25, 0.55, 0.85)):
        q = V((0, 0.8 + 0.9 * t, 0.84 - 0.34 * t + 0.2 - 0.07 * t))
        P.add("tail", _crystal("tcr%d" % i, q, q + V((0, 0.14, 0.3 - 0.05 * i)), 0.07, ice if i % 2 else ice_l))
    P.add("tail2", lb._sweep("tail2", lb._cr([(0, 1.68, 0.51), (0, 2.2, 0.4), (0, 2.62, 0.36)], 3), (0.155, 0.07), sc_, 7))
    end = V((0, 2.66, 0.37))
    for k, d in enumerate(((0, 1, 0.1), (0.7, 0.6, 0.25), (-0.7, 0.6, 0.25), (0, 0.5, 0.8), (0.5, 0.2, -0.1), (-0.5, 0.2, -0.1))):
        d = V(d).normalized()
        P.add("tail2", _crystal("mace%d" % k, end - d * 0.04, end + d * (0.42 if k == 0 else 0.3), 0.085 if k == 0 else 0.07, glow if k == 3 else (ice_l if k % 2 else ice)))
    P.add("tail2", ck.ball("mace_core", 0.1, end, ice))

    P.finish(arm, cid)
    _wyrm_clips(arm, cid)
    return arm


def _wings(seq):
    """seq = [(quadro, sobe°, varre para trás°, dobra a ponta°)] -> chaves das quatro peças de asa."""
    out = {"wing_r": [], "wing_l": [], "wtip_r": [], "wtip_l": []}
    for f, flap, sweep, fold in seq:
        for sx, sfx in ((1, "r"), (-1, "l")):
            out["wing_" + sfx].append(K(f, (0, sx * sweep, sx * flap)))
            out["wtip_" + sfx].append(K(f, (0, sx * fold, 0)))
    return out


def _wlegs(seq):
    """seq = [(quadro, frente: pé para trás°, trás: pé para trás°[, abre°])] -> chaves das quatro patas."""
    out = {"leg_fr": [], "leg_fl": [], "leg_br": [], "leg_bl": []}
    for k in seq:
        f, fr, bk = k[:3]
        sp = k[3] if len(k) > 3 else 0.0
        for sx, sfx in ((1, "r"), (-1, "l")):
            out["leg_f" + sfx].append(K(f, (fr, 0, sx * sp)))
            out["leg_b" + sfx].append(K(f, (bk, 0, sx * sp)))
    return out


def _wyrm_clips(arm, cid):
    FO = WYRM_FOLD
    rest = {}
    for sx, sfx in ((1, "r"), (-1, "l")):
        rest["wing_" + sfx] = ((0, sx * FO[1], sx * FO[0]),)
        rest["wtip_" + sfx] = ((0, sx * FO[2], 0),)
    R = lambda seq: [K(f, rot) for f, rot in seq]                 # só rotação
    U = lambda seq: [K(k[0], Z0, p(*k[1:])) for k in seq]         # raiz: (quadro, sobe, frente)
    S = lambda seq: [K(f, Z0, Z0, v) for f, v in seq]             # só escala

    # ---- laços ----
    idle = {"body": _loop(48, 4, lambda ph: (Z0, p(0.012 + 0.012 * s(ph)))),
            "neck": _loop(48, 4, lambda ph: (r(2 * s(ph + 0.5), 4 * s(ph)), Z0)),
            "head": _loop(48, 4, lambda ph: (r(-2 * s(ph + 0.5), 5 * s(ph + 0.6)), Z0)),
            "jaw": _loop(48, 4, lambda ph: (r(4 + 3 * s(ph)), Z0)),
            "tail": _loop(48, 4, lambda ph: (r(0, 7 * s(ph)), Z0)), "tail2": _loop(48, 4, lambda ph: (r(0, 11 * s(ph - 0.9)), Z0)),
            "core": _loop(48, 4, lambda ph: (Z0, Z0, 1 + 0.1 * s(ph * 2)))}
    idle.update(_wings([(f, FO[0] + 3 * s((f - 1) / 47 * math.tau), FO[1], FO[2] + 3 * s((f - 1) / 47 * math.tau + 1)) for f in list(range(1, 48, 4)) + [48]]))
    fr = list(range(1, 16, 2)) + [16]
    ph_ = lambda f: (f - 1) / 15 * math.tau
    run = {"root": _loop(16, 2, lambda ph: (Z0, p(0.11 + 0.05 * s(ph)))),
           "body": _loop(16, 2, lambda ph: (r(3 * c(ph)), Z0)),
           "neck": _loop(16, 2, lambda ph: (r(10 - 4 * c(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(-8 + 4 * c(ph)), Z0)),
           "tail": _loop(16, 2, lambda ph: (r(3 * s(ph), 8 * s(ph)), Z0)), "tail2": _loop(16, 2, lambda ph: (r(0, 12 * s(ph - 1)), Z0))}
    run.update(_wings([(f, 30 + 5 * s(ph_(f)), 48, 72) for f in fr]))
    for b, off in (("leg_fr", 0.0), ("leg_fl", 0.9), ("leg_br", math.pi), ("leg_bl", math.pi + 0.9)):
        run[b] = _loop(16, 2, lambda ph, off=off: (r(30 * s(ph + off)), p(0.07 * max(0.0, c(ph + off)))))
    fly = {"root": _loop(16, 2, lambda ph: (Z0, p(1.3 + 0.1 * s(ph - 1.2)))),
           "body": _loop(16, 2, lambda ph: (r(-10 + 2 * s(ph)), Z0)),
           "neck": _loop(16, 2, lambda ph: (r(14 + 2 * s(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(8, 0, 0), Z0)),
           "jaw": _loop(16, 2, lambda ph: (r(5), Z0)),
           "tail": _loop(16, 2, lambda ph: (r(-14 + 3 * s(ph)), Z0)), "tail2": _loop(16, 2, lambda ph: (r(-10 + 4 * s(ph - 0.8)), Z0))}
    fly.update(_wings([(f, 12 + 34 * s(ph_(f)), 5, 10 * c(ph_(f))) for f in fr]))
    fly.update(_wlegs([(f, 30, 42) for f in (1, 16)]))

    # ---- gestos das famílias ----
    strike = {"root": U([(3, 0.02, -0.08), (5, 0.06, 0.22), (8, 0.05, 0.18), (13, 0, 0.03)]),
              "body": R([(3, r(-4)), (5, r(4)), (10, r(1))]),
              "neck": R([(3, r(-20)), (5, r(26)), (8, r(22)), (13, r(4))]),
              "head": R([(3, r(-12)), (5, r(-14)), (8, r(-8)), (13, r(-2))]),
              "jaw": R([(3, r(34)), (4, r(38)), (5, r(0))]),
              "tail": R([(3, r(4, 10)), (5, r(0, -12)), (12, r(0, 2))])}
    strike.update(_wings([(3, 34, 30, 40), (5, 16, 46, 66), (10, *FO)]))
    lunge = {"root": U([(3, 0, -0.15), (5, 0.35, 0.55), (8, 0.3, 0.5), (12, 0.06, 0.2), (16, 0, 0.05)]),
             "body": R([(3, r(-3)), (5, r(-10)), (8, r(-6)), (12, r(3)), (16, r(0))]),
             "neck": R([(3, r(-15)), (5, r(20)), (8, r(16)), (14, r(2))]), "head": R([(5, r(-8)), (12, r(0))]),
             "jaw": R([(3, r(30)), (5, r(36)), (6, r(0))]),
             "tail": R([(5, r(8)), (10, r(2))])}
    lunge.update(_wlegs([(3, 8, -8), (5, -40, 40), (8, -30, 30), (12, 0, 0)]))
    lunge.update(_wings([(3, 40, 20, 30), (5, -5, 10, 5), (8, 10, 20, 20), (14, *FO)]))
    ground = {"root": U([(5, 0.2, 0), (8, 0.27, 0), (10, 0.06, 0.04), (14, 0.04, 0.03), (20, 0, 0)]),
              "body": R([(5, r(-20)), (8, r(-24)), (10, r(0)), (14, r(0)), (20, r(0))]),
              "neck": R([(5, r(-10)), (8, r(-14)), (10, r(30)), (14, r(26)), (20, r(4))]),
              "head": R([(8, r(-10)), (10, r(10)), (16, r(0))]), "jaw": R([(8, r(25)), (10, r(30)), (16, r(5))]),
              "core": S([(5, 1.3), (8, 1.7), (10, 0.8), (16, 1.0)]),
              "tail": R([(5, r(19)), (8, r(23)), (10, r(-3)), (16, r(0))])}
    ground.update(_wlegs([(5, -25, 20), (8, -35, 24), (10, 5, -6), (14, 0, -4), (20, 0, 0)]))
    ground.update(_wings([(5, 50, 10, 10), (8, 62, 5, 0), (10, -12, 8, 5), (14, -6, 14, 12), (20, 18, 36, 50)]))
    shout = {"root": U([(7, 0.13, 0), (13, 0.13, 0), (18, 0.02, 0)]),
             "body": R([(4, r(3)), (7, r(-14)), (13, r(-14)), (18, r(-3))]),
             "neck": R([(4, r(12)), (7, r(-26)), (10, r(-24, 0, 4)), (13, r(-26, 0, -4)), (18, r(-5))]),
             "head": R([(4, r(8)), (7, r(-22)), (13, r(-22)), (18, r(-4))]), "jaw": R([(7, r(40)), (13, r(40)), (17, r(4))]),
             "core": S([(4, 0.8), (7, 1.6), (13, 1.5), (18, 1.1)]),
             "breath": S([(6, 1.0), (7, (1.5, 1.5, 2.6)), (13, (1.4, 1.4, 2.2)), (15, 1.0)]),
             "tail": R([(7, r(9)), (13, r(9)), (18, r(2))])}
    shout.update(_wlegs([(7, -14, 14), (13, -14, 14), (18, -3, 3)]))
    shout.update(_wings([(4, 15, 45, 65), (7, 42, 4, 0), (10, 47, 0, 0), (13, 42, 4, 0), (18, 26, 30, 40)]))
    spin = {"root": [K(1), K(4, r(0, -40)), K(8, r(0, 150), p(0.05)), K(12, r(0, 330), p(0.04)), K(15, r(0, 372)), K(19, r(0, 360)), K(24, r(0, 360))],
            "neck": R([(4, r(6, 20)), (8, r(6, -20)), (14, r(2, -6)), (20, r(0))]),
            "tail": R([(4, r(0, 30)), (8, r(4, -40)), (12, r(4, -40)), (16, r(0, 10)), (20, r(0))]),
            "tail2": R([(4, r(0, 30)), (8, r(0, -30)), (12, r(0, -30)), (17, r(0, 10)), (21, r(0))])}
    spin.update(_wings([(4, 30, 48, 70), (8, 36, 50, 76), (15, 30, 46, 66)]))
    brace = {"neck": R([(6, r(22)), (12, r(22)), (16, r(4))]), "head": R([(6, r(26)), (12, r(26)), (16, r(4))]),
             "tail": R([(6, r(0, 25)), (12, r(0, 25))]), "tail2": R([(6, r(0, 40)), (12, r(0, 40))]),
             "core": S([(6, 0.7), (12, 0.7), (16, 1.0)])}
    brace.update(_wings([(6, 48, -35, 20), (12, 48, -35, 20), (16, 26, 30, 50)]))
    G = {"strike": (strike, 5, 16), "lunge": (lunge, 5, 20), "ground": (ground, 10, 24), "shout": (shout, 7, 22), "spin": (spin, 8, 24), "brace": (brace, 6, 18)}

    # ---- próprios ----
    # cast_ground (10): decola, paira e sopra a faixa de geada; pousa no fim
    cg = {"root": U([(4, 0.06, 0), (8, 1.3, -0.1), (10, 1.5, -0.2), (16, 1.4, -0.28), (22, 1.5, -0.3), (27, 0.8, -0.15), (31, 0.06, 0), (36, 0, 0)]),
          "body": R([(4, r(-4)), (8, r(-18)), (10, r(-8)), (22, r(-8)), (27, r(-14)), (31, r(2)), (36, r(0))]),
          "neck": R([(4, r(-12)), (8, r(-5)), (10, r(38)), (22, r(36)), (27, r(10)), (32, r(0))]),
          "head": R([(8, r(-10)), (10, r(22, -14)), (16, r(22, 0)), (22, r(22, 14)), (27, r(0))]),
          "jaw": R([(8, r(10)), (10, r(40)), (22, r(40)), (25, r(5))]),
          "breath": S([(9, 1.0), (10, (3.0, 3.0, 8.0)), (16, (3.4, 3.4, 9.0)), (22, (3.0, 3.0, 8.0)), (24, 0.6), (26, 1.0)]),
          "core": S([(4, 1.4), (8, 1.9), (10, 1.2), (22, 1.2), (26, 1.0)]),
          "tail": R([(4, r(6)), (8, r(-12)), (10, r(-18)), (22, r(-18)), (27, r(12)), (31, r(0))]),
          "tail2": R([(10, r(-12)), (22, r(-12)), (27, r(0))])}
    cg.update(_wlegs([(4, 0, 0), (8, 30, 40), (10, 35, 45), (22, 35, 45), (27, 10, 10), (31, 0, -3), (36, 0, 0)]))
    cg.update(_wings([(4, 55, 8, 5), (8, -25, 5, 0), (10, 40, 5, 0), (13, -20, 5, 0), (16, 40, 5, 0), (19, -20, 5, 0), (22, 40, 5, 0), (25, -15, 5, 0), (28, 45, 10, 5),
                      (31, 10, 20, 20), (36, *FO)]))
    # slam (8): o pouso — sobe num bater de asas e cai de asas abertas
    sl = {"root": U([(3, 0.06, -0.1), (5, 1.0, 0.2), (6, 1.1, 0.3), (8, 0, 0.45), (12, 0, 0.45), (18, 0, 0.2), (24, 0, 0)]),
          "body": [K(3, r(-6)), K(5, r(-16)), K(8, r(0), p(-0.07)), K(12, r(0), p(-0.06)), K(18, r(0))],
          "neck": R([(5, r(-20)), (8, r(34)), (12, r(30)), (18, r(6))]), "head": R([(5, r(-10)), (8, r(4)), (16, r(0))]),
          "jaw": R([(5, r(30)), (8, r(38)), (12, r(30)), (16, r(4))]),
          "core": S([(8, 1.5), (14, 1.0)]),
          "tail": R([(3, r(6)), (5, r(-14)), (8, r(16)), (12, r(10)), (18, r(2))]), "tail2": R([(8, r(14)), (14, r(4))])}
    sl.update(_wlegs([(3, 0, 0, 0), (5, -20, 30, 0), (8, 0, 0, 30), (12, 0, 0, 28), (18, 0, 0, 4)]))
    sl.update(_wings([(3, 30, 30, 40), (5, 65, 5, 0), (6, 70, 5, 0), (8, -10, 0, 0), (12, -6, 4, 0), (18, 14, 30, 40)]))
    own = {"cast_ground": (cg, 10, 36), "slam": (sl, 8, 24)}

    # ---- base ----
    hit = {"root": U([(2, 0.05, -0.1), (5, 0.02, -0.03)]), "body": R([(2, r(-5)), (5, r(0))]), "tail": R([(2, r(6)), (6, r(0))]), "neck": R([(2, r(-18, 8)), (5, r(6))]),
           "head": R([(2, r(-10)), (6, r(0))]), "jaw": R([(2, r(25)), (6, r(0))])}
    hit.update(_wings([(2, 38, 30, 45), (6, *FO)]))
    dash = {"root": U([(3, 0.25, 0.3), (9, 0.25, 0.3)]), "body": R([(3, r(3)), (9, r(3))]), "neck": R([(3, r(18)), (9, r(18))]),
            "head": R([(3, r(-16)), (9, r(-16))]), "tail": R([(3, r(6)), (9, r(6))])}
    dash.update(_wlegs([(3, 35, 40), (9, 35, 40)]))
    dash.update(_wings([(3, 10, 30, 20), (6, 2, 32, 22), (9, 10, 30, 20)]))
    jump = {"root": U([(3, 0.05, 0), (7, 0.9, 0), (11, 0.15, 0)]), "body": R([(7, r(-8)), (11, r(0))]), "tail": R([(7, r(8)), (11, r(0))])}
    jump.update(_wlegs([(7, 25, 35), (11, 0, 0)]))
    jump.update(_wings([(3, 55, 10, 5), (6, -15, 5, 0), (9, 40, 8, 5), (11, 20, 20, 30)]))
    # die: empina num último urro, o papo apaga, desaba de barriga com as patas abertas e as asas caídas
    die = {"root": U([(4, 0.1, 0), (10, 0.2, 0), (16, 0, 0)]),
           "body": [K(4, r(-10)), K(10, r(-16)), K(16, r(-4), p(-0.2)), K(21, r(3), p(-0.46)), K(24, r(2), p(-0.42)), K(28, r(2), p(-0.44))],
           "neck": R([(4, r(-20)), (10, r(-34)), (16, r(10)), (21, r(48)), (24, r(45)), (28, r(46))]),
           "head": R([(10, r(-10)), (16, r(-10)), (21, r(-48, 0, 14)), (28, r(-48, 0, 14))]),
           "jaw": R([(10, r(40)), (21, r(5)), (28, r(5))]),
           "core": S([(10, 1.5), (16, 0.6), (22, 0.001)]),
           "breath": S([(9, 1.0), (10, (1.6, 1.6, 3.0)), (14, 1.0)]),
           "tail": R([(10, r(10)), (21, r(7, 14)), (28, r(7, 14))]), "tail2": R([(21, r(0, 20)), (28, r(0, 20))])}
    die.update(_wlegs([(4, -8, 8, 0), (10, -20, 16, 4), (16, 0, 0, 40), (21, 0, 0, 78), (28, 0, 0, 78)]))
    die.update(_wings([(4, 40, 20, 20), (10, 60, 5, 0), (16, 20, 10, 5), (21, -22, 12, 10), (24, -19, 12, 10), (28, -21, 12, 10)]))
    _finish_clips(arm, cid, G, own, {"idle": (idle, 48), "run": (run, 16), "hit": (hit, 10), "die": (die, 32), "dash": (dash, 12), "jump": (jump, 14)},
                  rest, {"fly": (fly, 16)})


# ---------------------------------------------------------------------------
# O Primeiro Abade
# ---------------------------------------------------------------------------
ROBE_ICE = (0.46, 0.62, 0.76)        # hábito de gelo
ROBE_ICE_D = (0.26, 0.4, 0.6)
ROBE_ICE_L = (0.68, 0.82, 0.9)
SNOW = (0.84, 0.88, 0.92)
COWL = (0.2, 0.27, 0.44)             # pano do capuz e da murça (azul de noite)
FROZEN_SKIN = (0.56, 0.64, 0.74)
BRONZE = (0.5, 0.37, 0.2)
BRONZE_D = (0.33, 0.25, 0.16)
VERDIGRIS = (0.36, 0.56, 0.54)
ABBOT_ROBE = ((1.9, 0.44), (1.62, 0.56), (1.1, 0.7), (0.5, 0.86), (0.13, 1.02), (0.0, 1.16))      # (z, raio): sino
ABBOT_BELL_AT = (0.62, -1.0)
ABBOT_BONES = _arm_bones(_bones({
    "root": ((0, 0, 0), None),
    "robe": ((0, 0, 0), "root"),                 # o hábito-sino (parado; balança na corrida, incha na badalada)
    "body": ((0, 0, 1.8), "root"),
    "head": ((0, 0, 2.42), "body"),
}), 0.52, 2.25)
ABBOT_BONES.update(_bones({"bell": ((0.62, -1.0, 2.86), "arm_r"), "clapper": ((0.62, -1.0, 2.66), "bell")}))


def first_abbot(cid="mob_tdg_frost_secret"):
    arm = lp.make_armature("rig_" + cid, ABBOT_BONES)
    m = _mats(cid)
    ice, ice_d, ice_l, snow, cowl = m("ice", ROBE_ICE, 0.3), m("ice_d", ROBE_ICE_D, 0.35), m("ice_l", ROBE_ICE_L, 0.25), m("snow", SNOW, 0.9), m("cowl", COWL, 0.85)
    skin, bronze, bronze_d, verd, wood = m("skin", FROZEN_SKIN, 0.6), m("bronze", BRONZE, 0.4), m("bronze_d", BRONZE_D, 0.5), m("verdigris", VERDIGRIS, 0.6), m("wood", (0.3, 0.24, 0.22), 0.8)
    ink = m("ink", (0.07, 0.1, 0.18), 0.6)
    glow, eye = m("frost", FROST_GLOW, 0.3, 1.5), m("eye", (0.75, 0.96, 1.0), 0.3, 2.0)
    P = lb._Parts()
    rnd = random.Random(72)

    # ---------------- hábito-sino de gelo ----------------
    P.add("robe", _lathe("robe", ABBOT_ROBE, ice, 16, flat=True))
    for k, (z, rr, mt) in enumerate(((0.13, 1.03, ice_d), (0.62, 0.84, ice_d), (1.2, 0.69, ice_d), (0.04, 1.15, ice_l))):
        P.add("robe", lb._hoop("band%d" % k, (0, 0, z), rr, 0.04, mt, 24, 5))
    for i in range(8):                                     # nervuras de gelo: gomos do sino
        a = math.tau * (i + 0.5) / 8
        pts = [V((c(a) * (rr + 0.012), s(a) * (rr + 0.012), z)) for z, rr in ABBOT_ROBE[:5]]
        P.add("robe", lb._sweep("rib%d" % i, pts, [0.03, 0.035, 0.04, 0.045, 0.05], ice_l, 4))
    for i, (a, rr, h) in enumerate(((2.2, 1.1, 0.7), (2.6, 1.22, 0.46), (1.8, 1.2, 0.4), (4.3, 1.14, 0.5), (4.75, 1.2, 0.34), (0.5, 1.18, 0.36), (5.6, 1.16, 0.3))):
        b0 = V((c(a) * rr, s(a) * rr, 0.07))               # cristais que cresceram do chão em volta da barra (mais atrás)
        P.add("robe", _crystal("grow%d" % i, b0, b0 + V((c(a) * 0.16, s(a) * 0.16, h)), 0.1 + 0.05 * h, ice_l if i % 2 else glow if i == 0 else ice))
    P.add("robe", mk.blob("drift", 0.5, (0.25, 0.86, 0.16), snow, (1.3, 0.8, 0.3), 2))
    # ---------------- tronco: murça de pano com neve e franja de pingentes, contas de gelo ----------------
    P.add("body", _lathe("mantle", ((2.28, 0.3), (2.12, 0.5), (1.78, 0.62)), cowl, 14), lb._hoop("mantle_rim", (0, 0, 1.78), 0.62, 0.035, ice_l, 20, 5))
    P.add("body", _icicles("fringe", _circle(14, 0.61, 1.77, 0.2), 0.26, 0.05, ice_l, rnd))
    for sx in (-1, 1):
        P.add("body", mk.blob("snow%d" % sx, 0.24, (sx * 0.36, 0.06, 2.2), snow, (1.2, 1.1, 0.5), 2))
    P.add("body", mk.blob("snow_back", 0.26, (0, 0.34, 2.1), snow, (1.5, 0.8, 0.5), 2))
    for i in range(9):                                     # colar de contas grandes no peito
        a = math.pi * (1.12 + 0.76 * i / 8)
        P.add("body", ck.ball("bead%d" % i, 0.055 if i != 4 else 0.09, (c(a) * 0.42, s(a) * 0.52 - 0.06, 2.0 - 0.2 * s(math.pi * i / 8)), glow if i == 4 else ice_l))
    # ---------------- cabeça: rosto congelado, capuz com neve, barba de pingentes ----------------
    hc = V((0, -0.04, 2.56))
    P.add("head", ck.ball("face", 0.25, hc, skin, (0.92, 1.0, 1.08)))
    P.add("head", _cut(ck.ball("hood", 0.33, hc + V((0, 0.06, 0.03)), cowl, (1.0, 1.05, 1.08)), lambda q: q.y > hc.y - 0.12 or q.z > hc.z + 0.2))
    P.add("head", ck.tube("hood_tip", hc + V((0, 0.16, 0.26)), hc + V((0, 0.5, 0.42)), 0.17, 0.04, cowl, 8), mk.blob("hood_snow", 0.22, hc + V((0, 0.04, 0.33)), snow, (1.25, 1.3, 0.45), 2))
    P.add("head", _icicles("hood_ice", [hc + V((0, 0.5, 0.42)), hc + V((0.2, 0.2, 0.28)), hc + V((-0.2, 0.2, 0.28))], 0.2, 0.04, ice_l, rnd))
    for sx in (-1, 1):
        P.add("head", ck.ball("eye%d" % sx, 0.04, hc + V((sx * 0.095, -0.215, 0.05)), eye, (1.2, 0.6, 0.7)),
              mk.blob("brow%d" % sx, 0.07, hc + V((sx * 0.1, -0.21, 0.12)), snow, (1.4, 0.7, 0.45), 1))
    P.add("head", mk.blob("nose", 0.05, hc + V((0, -0.25, -0.01)), skin, (0.8, 1.0, 1.3), 1), mk.blob("moustache", 0.09, hc + V((0, -0.23, -0.1)), snow, (1.7, 0.7, 0.5), 1))
    for i, (x, ln) in enumerate(((0, 0.62), (0.08, 0.5), (-0.08, 0.5), (0.15, 0.36), (-0.15, 0.36), (0.04, 0.42), (-0.04, 0.44))):
        q = hc + V((x, -0.2 + abs(x) * 0.5 + (0.04 if i > 4 else 0), -0.15))
        P.add("head", _flat(ck.tube("beard%d" % i, q, q + V((x * 0.3, -0.07, -ln)), 0.06, 0.008, ice_l if i % 2 == 0 else snow, 5)))
    # ---------------- braços: mangas largas de gelo ; báculo-canga com o sino (+X) ; contas (-X) ----------------
    for bone, sx in (("arm_r", 1), ("arm_l", -1)):
        sh, el, wr = V((sx * 0.5, 0.0, 2.2)), V((sx * 0.66, -0.04, 1.82)), V((sx * 0.62, -0.36, 1.72))
        P.add(bone, ck.tube("upper%d" % sx, sh, el, 0.15, 0.17, cowl, 8), ck.ball("elbow%d" % sx, 0.17, el, cowl),
              _flat(ck.tube("sleeve%d" % sx, el, wr, 0.17, 0.22, ice, 8)), _flat(ck.tube("sleeve_in%d" % sx, wr - (wr - el) * 0.1, wr + (wr - el) * 0.02, 0.19, 0.19, ink, 8)),
              ck.ball("hand%d" % sx, 0.1, wr + V((0, -0.07, -0.01)), skin))
        P.add(bone, _icicles("sleeve_ice%d" % sx, [wr + V((0, 0.0, -0.2)), wr + V((sx * 0.08, 0.1, -0.18)), el.lerp(wr, 0.5) + V((0, 0, -0.19))], 0.2, 0.04, ice_l, rnd))
    hx, hy = ABBOT_BELL_AT[0], -0.44
    P.add("arm_r", ck.tube("staff", (hx, hy, 0.95), (hx, hy, 3.06), 0.05, 0.045, wood, 7),
          lb._sweep("crook", [(hx, hy, 3.04), (hx, hy - 0.16, 3.2), (hx, hy - 0.4, 3.2), (hx, -1.0, 2.98)], [0.05, 0.05, 0.048, 0.042], wood, 6),
          ck.tube("ferrule", (hx, hy, 0.95), (hx, hy, 1.1), 0.06, 0.055, bronze, 7), ck.ball("crook_knob", 0.07, (hx, hy, 3.07), bronze))
    P.add("arm_r", lm._band("staff_wrap", [(hx, hy - 0.055, 1.9), (hx, hy - 0.07, 1.6), (hx + 0.04, hy - 0.08, 1.36)], [0.1, 0.09, 0.02], 0.014, cowl))
    P.add("arm_r", _icicles("crook_ice", [(hx, hy - 0.2, 3.16), (hx, hy - 0.36, 3.16), (hx, hy, 2.6)], 0.2, 0.035, ice_l, rnd))
    hl = V((-0.62, -0.43, 1.7))
    for i in range(10):                                    # rosário de contas de gelo pendurado da mão -X
        t = i / 9
        a = math.pi * t
        P.add("arm_l", ck.ball("rosary%d" % i, 0.045, hl + V((-0.13 * s(a) * (1 if i % 2 else 0.9), 0.0, -0.5 * s(a * 0.5) if t < 0.5 else -0.5 * s(a * 0.5))) + V((0.1 * (t - 0.5) * 2, 0, 0)),
                                ice_l if i % 3 else glow))
    P.add("arm_l", _crystal("rosary_end", hl + V((0, 0, -0.5)), hl + V((0, 0, -0.78)), 0.05, ice_l))
    # ---------------- o grande sino (bell) e o badalo aceso (clapper) ----------------
    bx, by = ABBOT_BELL_AT
    P.add("bell", _varc("bell_loop", (bx, by, 2.88), 0.07, 0.022, bronze_d, 0, math.tau, 10, 4), ck.tube("bell_crown", (bx, by, 2.84), (bx, by, 2.74), 0.07, 0.11, bronze_d, 8))
    P.add("bell", _lathe("bell", ((2.76, 0.13), (2.68, 0.26), (2.4, 0.34), (2.14, 0.43), (2.04, 0.52), (2.0, 0.5)), bronze, 14, (bx, by)))
    P.add("bell", ck.tube("bell_in", (bx, by, 2.02), (bx, by, 2.0), 0.46, 0.46, ink, 14))
    for k, (z, rr, mt) in enumerate(((2.4, 0.345, verd), (2.2, 0.41, bronze_d), (2.03, 0.525, verd))):
        o = lb._hoop("bell_band%d" % k, (0, 0, z), rr, 0.022, mt, 18, 5)
        for v in o.data.vertices:
            v.co.x += bx
            v.co.y += by
        P.add("bell", o)
    P.add("bell", mk.blob("bell_snow", 0.2, (bx, by, 2.72), snow, (1.25, 1.25, 0.4), 2))
    P.add("bell", _icicles("bell_ice", [(bx + c(a) * 0.5, by + s(a) * 0.5, 2.02) for a in (0.6, 2.4, 3.6, 5.2)], 0.18, 0.04, ice_l, rnd))
    P.add("clapper", ck.tube("clapper_rod", (bx, by, 2.66), (bx, by, 2.0), 0.022, 0.022, bronze_d, 5), ck.ball("clapper_ball", 0.11, (bx, by, 1.93), glow, (1, 1, 1.15)))
    P.finish(arm, cid)
    _abbot_clips(arm, cid)
    return arm


def _abbot_clips(arm, cid):
    L = lambda b, seq: [K(k[0], k[1]) for k in limb(b, seq)]
    R = lambda seq: [K(f, rot) for f, rot in seq]
    S = lambda seq: [K(f, Z0, Z0, v) for f, v in seq]
    pulse = lambda seq: [K(f, Z0, Z0, (1 + v, 1 - v * 0.4, 1 + v)) for f, v in seq]         # o hábito-sino vibra

    def post(keys):
        """O sino pende do báculo: desfaz boa parte do giro do braço (e atrasa um quadro); o badalo vai atrás."""
        if "bell" not in keys and "arm_r" in keys:
            keys["bell"] = [K(k[0] + (1 if 1 < k[0] else 0), (-k[1][0] * 0.8, 0, -k[1][2] * 0.8)) for k in keys["arm_r"]]
        if "clapper" not in keys and "bell" in keys:
            keys["clapper"] = [K(k[0] + (1 if 1 < k[0] else 0), (k[1][0] * 0.35, 0, k[1][2] * 0.35)) for k in keys["bell"]]
        return keys

    def fx(g):
        if g == "ground":           # a batida no chão é uma badalada: o hábito vibra
            return {"robe": pulse([(9, 0.0), (10, 0.05), (12, -0.02), (14, 0.03), (17, 0.0)])}
        if g == "shout":
            return {"robe": pulse([(6, 0.0), (7, 0.05), (9, -0.02), (11, 0.04), (13, -0.01), (16, 0.0)])}
        return {}

    G, base = _upright({"lift": 0.3, "fx": fx, "post": post})
    idle = post({"body": _loop(48, 4, lambda ph: (r(1.5 * s(ph)), p(0.012 * s(ph)))),
                 "head": _loop(48, 4, lambda ph: (r(4 + 3 * s(ph + 0.6), 4 * s(ph * 1.0 + 2)), Z0)),
                 "arm_r": _loop(48, 4, lambda ph: (r(-2 - 2 * s(ph)), Z0)), "arm_l": _loop(48, 4, lambda ph: (r(-4 - 3 * s(ph + 1)), Z0)),
                 "bell": _loop(48, 4, lambda ph: (r(5 * s(ph + 0.4), 0, 2 * c(ph)), Z0)), "clapper": _loop(48, 4, lambda ph: (r(6 * s(ph - 0.5)), Z0))})
    # corrida: o hábito-sino balança de um lado para o outro (a beira que sobe compensa na altura)
    run = post({"robe": _loop(16, 2, lambda ph: (r(0, 0, 4 * s(ph)), p(1.16 * abs(s(math.radians(4 * s(ph)))) + 0.005))),
                "body": _loop(16, 2, lambda ph: (r(8, 0, -3 * s(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(-4, 0, -2 * s(ph)), Z0)),
                "arm_r": _loop(16, 2, lambda ph: (r(-6 + 3 * s(ph)), Z0)), "arm_l": _loop(16, 2, lambda ph: (r(8 * s(ph)), Z0)),
                "bell": _loop(16, 2, lambda ph: (r(12 * s(ph - 0.6), 0, 6 * c(ph)), Z0)), "clapper": _loop(16, 2, lambda ph: (r(14 * s(ph - 1.4)), Z0))})
    # cast_channel (14): ergue o sino com as duas mãos, bate, e TUDO para até o fim (tempo congelado)
    hold_a, hold_b = 15, 36
    fr = lambda a, b_, both_=True: [K(hold_a, a, b_), K(hold_b, a, b_)]
    tf = {"root": [K(6, Z0, p(0.03)), K(14, Z0, p(0.05, 0.06))] + fr(Z0, p(0.05, 0.06)) + [K(40)],
          "body": [K(6, r(-8)), K(10, r(-12, -10)), K(14, r(10, 12))] + fr(r(11, 13), Z0) + [K(40)],
          "head": [K(6, r(-12)), K(10, r(-18)), K(14, r(8, -8))] + fr(r(9, -8), Z0) + [K(40)],
          "arm_r": L("arm_r", [(6, -110, 10), (10, -150, 20), (14, -84, -6), (hold_a, -82, -6), (hold_b, -82, -6), (40, 0)]),
          "arm_l": L("arm_l", [(6, -60, 20), (10, -120, 30), (14, -70, 60), (hold_a, -68, 62), (hold_b, -68, 62), (40, 0)]),
          "bell": [K(6, r(88)), K(10, r(92)), K(14, r(96))] + fr(r(99), Z0) + [K(40)],
          "clapper": [K(10, r(-20)), K(13, r(30)), K(14, r(-34))] + fr(r(-36), Z0) + [K(40)],
          "robe": pulse([(13, 0.0), (14, 0.06), (hold_a, 0.07), (hold_b, 0.07), (40, 0.0)])}
    # summon (11): três badaladas (5, 8, 11)
    sm = post({"root": [K(11, Z0, p(0.03)), K(26)], "body": R([(4, r(-6)), (11, r(-8)), (20, r(-4)), (26, r(0))]), "head": R([(4, r(-10)), (11, r(-14)), (22, r(0))]),
               "arm_r": L("arm_r", [(4, -70, 14), (11, -78, 16), (20, -60, 12), (26, 0)]),
               "arm_l": L("arm_l", [(4, -30, 30), (11, -50, 50), (20, -30, 30), (26, 0)]),
               "bell": R([(3, r(46)), (5, r(84)), (6, r(42)), (8, r(86)), (9, r(42)), (11, r(88)), (14, r(46)), (17, r(64)), (20, r(48)), (26, r(0))]),
               "clapper": R([(4, r(20)), (5, r(-30)), (7, r(24)), (8, r(-32)), (10, r(26)), (11, r(-34)), (14, r(14)), (17, r(-8)), (22, r(0))]),
               "robe": pulse([(4, 0.0), (5, 0.04), (7, -0.01), (8, 0.045), (10, -0.01), (11, 0.05), (14, -0.02), (17, 0.02), (22, 0.0)])})
    # die: o braço cai, o sino tomba, ele se curva e congela de vez (o hábito racha e assenta)
    die = {"body": [K(5, r(-8)), K(12, r(6)), K(20, r(30), p(-0.08)), K(24, r(27), p(-0.07)), K(28, r(28), p(-0.08))],
           "head": R([(5, r(-14)), (12, r(10)), (20, r(34, 0, 8)), (28, r(32, 0, 8))]),
           "arm_r": L("arm_r", [(5, -40, 20), (12, -20, 40), (20, 10, 58), (24, 8, 55), (28, 9, 56)]),
           "arm_l": L("arm_l", [(5, -30, 20), (12, -10, 20), (20, 16, 10), (28, 16, 10)]),
           "robe": [K(1), K(12, Z0, Z0, (1.0, 1.0, 1.0)), K(20, Z0, Z0, (1.04, 0.92, 1.04)), K(28, Z0, Z0, (1.05, 0.9, 1.05))]}
    base.update({"idle": (idle, 48), "run": (run, 16), "die": (post(die), 32)})
    _finish_clips(arm, cid, G, {"cast_channel": (tf, 14, 40), "summon": (sm, 11, 26)}, base)


# ---------------------------------------------------------------------------
# Capitão Morwen Breu
# ---------------------------------------------------------------------------
COAT = (0.13, 0.2, 0.28)             # casaco azul-breu
COAT_D = (0.07, 0.1, 0.15)
COAT_LINING = (0.24, 0.42, 0.44)
SASH = (0.44, 0.2, 0.28)             # faixa vinho (nunca vermelho de aviso)
BRASS = (0.62, 0.5, 0.24)
BRASS_D = (0.4, 0.33, 0.18)
DROWNED = (0.5, 0.62, 0.6)           # pele de afogado
MIST = (0.36, 0.62, 0.6)
GHOST = (0.5, 1.0, 0.8)              # luz-fantasma verde-mar
IRON = (0.22, 0.24, 0.28)
RUST = (0.42, 0.28, 0.2)
MORWEN_HAND_L = (-0.8, -0.4, 2.0)
MORWEN_BONES = _arm_bones(_bones({
    "root": ((0, 0, 0), None),
    "body": ((0, 0, 1.35), "root"),
    "head": ((0, 0, 1.98), "body"),
    "tail": ((0, 0.04, 1.34), "body"),           # abas do casaco e névoa (ficam para trás quando ele inclina)
}), 0.44, 1.88)
MORWEN_BONES.update(_bones({"lantern": ((-0.8, -0.44, 1.94), "arm_l")}))


def _anchor(name, a, d, up, size, M):
    """Âncora de navio: haste de `a` na direção `d`, cepo atravessado perto de `a`, coroa e dois braços curvos com unhas."""
    a, d, up = V(a), V(d).normalized(), V(up).normalized()
    side = d.cross(up).normalized()
    up = side.cross(d).normalized()
    crown = a + d * size
    out = [ck.tube(name + "_shank", a, crown, size * 0.055, size * 0.065, M["iron"], 7),
           ck.tube(name + "_stock", a + d * size * 0.14 - side * size * 0.3, a + d * size * 0.14 + side * size * 0.3, size * 0.045, size * 0.045, M["wood"], 6),
           ck.ball(name + "_crown", size * 0.09, crown, M["iron"])]
    for sd in (-1, 1):
        pts = [crown + (up * sd * math.sin(t) * 0.46 - d * (1 - math.cos(t)) * 0.44) * size for t in (0.0, 0.5, 1.0, 1.45)]
        out.append(lb._sweep("%s_arm%d" % (name, sd), pts, [size * 0.06, size * 0.055, size * 0.05, size * 0.04], M["iron"], 6))
        tip = pts[-1]
        out.append(_membrane("%s_fluke%d" % (name, sd), [tip - d * size * 0.22, tip + up * sd * size * 0.02 + side * size * 0.12 - d * size * 0.02, tip + up * sd * size * 0.06 - d * size * 0.3,
                                                         tip + up * sd * size * 0.02 - side * size * 0.12 - d * size * 0.02], M["rust"], size * 0.035))
    out.append(ck.ball(name + "_barn0", size * 0.05, a + d * size * 0.6 + up * size * 0.05, M["barnacle"]))
    out.append(ck.ball(name + "_barn1", size * 0.04, a + d * size * 0.82 - side * size * 0.05, M["barnacle"]))
    return out


def captain_morwen(cid="mob_tdg_ship_final"):
    arm = lp.make_armature("rig_" + cid, MORWEN_BONES)
    m = _mats(cid)
    coat, coat_d, lining, sash, brass, brass_d = m("coat", COAT, 0.8), m("coat_d", COAT_D, 0.8), m("lining", COAT_LINING, 0.8), m("sash", SASH, 0.8), m("brass", BRASS, 0.4), m("brass_d", BRASS_D, 0.5)
    skin, mist, beard, shirt = m("skin", DROWNED, 0.6), m("mist", MIST, 0.9), m("beard", (0.1, 0.13, 0.15), 0.9), m("shirt", (0.62, 0.66, 0.6), 0.8)
    ghost, plume = m("ghost", GHOST, 0.3, 1.6), m("plume", (0.66, 0.82, 0.78), 0.8)
    M = {"iron": m("iron", IRON, 0.5), "rust": m("rust", RUST, 0.8), "wood": m("wood", (0.3, 0.22, 0.17), 0.85), "barnacle": m("barnacle", (0.7, 0.7, 0.6), 0.9), "gold": brass_d, "glow": ghost}
    P = lb._Parts()
    rnd = random.Random(73)

    # ---------------- tronco: casaco, camisa, faixa, cinto, corrente, dragonas, gola ----------------
    P.add("body", lm._ring("chest", 1.34, 1.92, 0.3, 0.42, coat, 0.78, 12), lm._ring("sash", 1.3, 1.46, 0.32, 0.325, sash, 0.8, 12),
          lm._ring("belt", 1.42, 1.5, 0.335, 0.34, coat_d, 0.8, 12), _flat(ck.box("buckle", (0.16, 0.05, 0.13), (0, -0.27, 1.46), brass)),
          _flat(ck.blade("shirt", (0, -0.335, 1.9), (0, -0.27, 1.5), 0.3, 0.03, shirt, (1, 0, 0), 0.25)),
          ck.ball("shoulders", 1.0, (0, 0, 1.9), coat, (0.5, 0.25, 0.12)), ck.tube("neck", (0, 0, 1.9), (0, 0, 2.02), 0.09, 0.08, skin, 8))
    P.add("body", lb._sweep("chain", [(0.4, -0.12, 1.92), (0.2, -0.33, 1.74), (-0.1, -0.31, 1.56), (-0.33, -0.1, 1.42), (-0.3, 0.2, 1.5), (0.0, 0.3, 1.72), (0.36, 0.14, 1.9)],
                            [0.035] * 7, M["iron"], 5))
    for i in range(3):
        P.add("body", ck.ball("button%d" % i, 0.03, (0.17, -0.3 - 0.008 * i, 1.84 - 0.12 * i), brass), ck.ball("button_l%d" % i, 0.03, (-0.17, -0.3 - 0.008 * i, 1.84 - 0.12 * i), brass))
    for sx in (-1, 1):
        e = V((sx * 0.5, 0, 1.97))
        P.add("body", ck.tube("epaulette%d" % sx, e - V((0, 0, 0.03)), e + V((0, 0, 0.03)), 0.19, 0.17, brass, 10))
        for k in range(7):
            a = math.tau * k / 7 if sx > 0 else math.pi - math.tau * k / 7
            if c(a) * sx < -0.3:
                continue
            q = e + V((c(a) * 0.17, s(a) * 0.17, -0.02))
            P.add("body", ck.tube("fringe%d_%d" % (sx, k), q, q + V((c(a) * 0.03, s(a) * 0.03, -0.13)), 0.022, 0.014, brass_d, 4))
    P.add("body", _membrane("collar", [(-0.3, 0.12, 1.9), (-0.34, 0.2, 2.2), (0, 0.27, 2.26), (0.34, 0.2, 2.2), (0.3, 0.12, 1.9), (0, 0.2, 1.88)], coat_d, 0.03))
    # ---------------- abas do casaco rasgado + névoa (tail) ----------------
    P.add("tail", lm._skirt("coat_tails", 1.36, 0.42, 0.33, 0.82, coat, 14, 0.3, 0.5, 0.82, 3), lm._skirt("coat_in", 1.34, 0.6, 0.3, 0.66, lining, 12, 0.22, 0.62, 0.8, 3))
    for i in range(6):                                     # farrapos pendurados na barra
        a = -math.pi / 2 + 0.7 + (math.tau - 1.4) * (i + 0.5) / 6
        q = V((c(a) * 0.76, s(a) * 0.62, 0.52 + 0.1 * (i % 2)))
        P.add("tail", lm._band("tatter%d" % i, [q, q + V((c(a) * 0.05, s(a) * 0.05, -0.16)), q + V((c(a) * 0.02 + 0.03, s(a) * 0.06, -0.34 + 0.06 * (i % 3)))], [0.2, 0.14, 0.02], 0.016,
                               coat_d if i % 2 else coat, (-s(a), c(a), 0)))
    P.add("tail", lb._sweep("mist", lb._cr([(0, 0, 1.36), (0.04, 0.05, 1.0), (-0.05, 0.12, 0.66), (0.03, 0.22, 0.36), (0, 0.34, 0.17)], 3), (0.28, 0.02), mist, 8))
    for k in range(4):                                     # fiapos de névoa acesos
        a = 0.6 + k * 1.5
        pts = [V((c(a) * 0.18, s(a) * 0.14 + 0.04, 0.95)), V((c(a + 0.5) * 0.3, s(a + 0.5) * 0.24 + 0.1, 0.62)), V((c(a + 1.1) * 0.24, s(a + 1.1) * 0.2 + 0.2, 0.34)),
               V((c(a + 1.6) * 0.3, s(a + 1.6) * 0.24 + 0.3, 0.18))]
        P.add("tail", lb._sweep("wisp%d" % k, pts, (0.06, 0.012), ghost if k % 2 == 0 else mist, 5))
    # ---------------- cabeça: afogado de olhos acesos, barba em tranças de corda, bicorne com pluma ----------------
    hc = V((0, -0.02, 2.16))
    P.add("head", ck.ball("face", 0.24, hc, skin, (0.95, 1.0, 1.05)), mk.blob("nose", 0.05, hc + V((0, -0.25, -0.02)), skin, (0.8, 1.0, 1.3), 1),
          mk.blob("beard", 0.22, hc + V((0, -0.1, -0.2)), beard, (1.1, 0.9, 0.9), 2), mk.blob("hair", 0.25, hc + V((0, 0.07, 0.0)), beard, (1.05, 1.0, 1.0), 2))
    for sx in (-1, 1):
        P.add("head", ck.ball("eye%d" % sx, 0.042, hc + V((sx * 0.095, -0.21, 0.05)), ghost, (1.2, 0.6, 0.8)),
              mk.blob("brow%d" % sx, 0.07, hc + V((sx * 0.1, -0.2, 0.12)), beard, (1.4, 0.7, 0.45), 1))
    for i, (x, ln) in enumerate(((0, 0.42), (0.13, 0.34), (-0.13, 0.34))):   # tranças de corda com argola
        q = hc + V((x, -0.2, -0.32))
        e = q + V((x * 0.4, -0.06, -ln))
        P.add("head", lb._sweep("braid%d" % i, [q, q.lerp(e, 0.5) + V((0, -0.03, 0)), e], [0.05, 0.045, 0.03], beard, 5), ck.tube("braid_ring%d" % i, e + V((0, 0, 0.07)), e + V((0, 0, 0.02)), 0.045, 0.045, brass, 6))
    hz = hc.z + 0.2
    P.add("head", mk.blob("hat_crown", 0.26, (0, 0.0, hz + 0.02), coat_d, (1.15, 0.95, 0.62), 2))
    for sy, lift in ((-1, 0.0), (1, 0.06)):                # as duas abas viradas para cima: bicorne largo de lado a lado
        pts = [(-0.7, sy * 0.06, hz - 0.02), (-0.36, sy * 0.3, hz + 0.3 + lift), (0, sy * 0.36, hz + 0.4 + lift), (0.36, sy * 0.3, hz + 0.3 + lift), (0.7, sy * 0.06, hz - 0.02), (0, sy * 0.22, hz - 0.06)]
        P.add("head", _membrane("hat_flap%d" % sy, pts, coat_d, 0.04))
        P.add("head", lb._sweep("hat_trim%d" % sy, [V(q) + V((0, sy * 0.012, 0.012)) for q in pts[:5]], [0.022] * 5, brass, 4))
    P.add("head", ck.tube("cockade", (0.2, -0.33, hz + 0.24), (0.2, -0.37, hz + 0.24), 0.07, 0.06, brass, 8), ck.ball("cockade_gem", 0.03, (0.2, -0.38, hz + 0.24), ghost))
    for k in range(4):                                     # pluma grande varrendo para trás
        b0 = V((0.2, -0.3, hz + 0.28))
        tip = b0 + V((0.16 + 0.12 * k, 0.5 + 0.12 * k, 0.5 - 0.13 * k))
        P.add("head", _flat(ck.blade("plume%d" % k, b0, tip, 0.2, 0.03, plume, (1, 0, 0.3), 0.55)))
    # ---------------- braço +X: gancho-âncora no lugar da mão ----------------
    sh, el, wr = V((0.46, 0.0, 1.88)), V((0.62, -0.04, 1.52)), V((0.6, -0.34, 1.4))
    fd = (wr - el).normalized()
    P.add("arm_r", ck.tube("upper_r", sh, el, 0.12, 0.11, coat, 8), ck.ball("elbow_r", 0.11, el, coat), ck.tube("fore_r", el, wr, 0.11, 0.12, coat, 8),
          ck.tube("cuff_r", wr - fd * 0.14, wr + fd * 0.02, 0.15, 0.17, coat_d, 8), ck.tube("cuff_trim_r", wr - fd * 0.01, wr + fd * 0.03, 0.172, 0.172, brass, 8),
          ck.tube("socket_r", wr, wr + fd * 0.12, 0.1, 0.07, M["iron"], 7))
    P.add("arm_r", _anchor("anchor", wr + fd * 0.08, fd, (0, 0, 1), 0.92, M))
    P.add("arm_r", lb._sweep("anchor_chain", [wr + fd * 0.14, wr + V((0.1, 0.0, -0.12)), el + V((0.12, 0.02, -0.04)), el + V((0.06, 0.12, 0.12)), sh + V((0.08, 0.06, -0.14))], [0.03] * 5, M["iron"], 5))
    # ---------------- braço -X: erguido, segura a lanterna ----------------
    sh, el, wr = V((-0.46, 0.0, 1.88)), V((-0.74, -0.08, 1.7)), V(MORWEN_HAND_L)
    fd = (wr - el).normalized()
    P.add("arm_l", ck.tube("upper_l", sh, el, 0.12, 0.11, coat, 8), ck.ball("elbow_l", 0.11, el, coat), ck.tube("fore_l", el, wr, 0.11, 0.12, coat, 8),
          ck.tube("cuff_l", wr - fd * 0.14, wr + fd * 0.02, 0.15, 0.17, coat_d, 8), ck.tube("cuff_trim_l", wr - fd * 0.01, wr + fd * 0.03, 0.172, 0.172, brass, 8),
          ck.ball("hand_l", 0.09, wr + fd * 0.07, skin))
    lc = V((-0.8, -0.44, 1.58))
    P.add("lantern", lk.lantern(ck, "lantern", lc, 0.2, M, hang=(-0.8, -0.44, 1.96), segs=6), ck.ball("lantern_halo", 0.085, lc + V((0, 0, 0.02)), ghost, (1.6, 1.6, 1.2)),
          _varc("lantern_ring", (-0.8, -0.44, 1.96), 0.05, 0.016, brass_d, 0, math.tau, 8, 4))
    P.finish(arm, cid)
    _morwen_clips(arm, cid)
    return arm


def _morwen_clips(arm, cid):
    L = lambda b, seq: [K(k[0], k[1]) for k in limb(b, seq)]
    R = lambda seq: [K(f, rot) for f, rot in seq]
    S = lambda seq: [K(f, Z0, Z0, v) for f, v in seq]

    def post(keys):
        """O casaco fica para trás (desfaz parte da inclinação do tronco); a lanterna pende da mão (desfaz o giro do braço)."""
        if "tail" not in keys and "body" in keys:
            keys["tail"] = [K(k[0], (-0.6 * k[1][0], 0, -0.6 * k[1][2])) for k in keys["body"]]
        if "lantern" not in keys and "arm_l" in keys:
            keys["lantern"] = [K(k[0] + (1 if 1 < k[0] else 0), (-k[1][0] * 0.85, 0, -k[1][2] * 0.85)) for k in keys["arm_l"]]
        return keys

    G, base = _upright({"lift": 1.0, "post": post})
    idle = {"root": _loop(48, 4, lambda ph: (Z0, p(0.06 + 0.05 * s(ph)))),
            "body": _loop(48, 4, lambda ph: (r(2 * s(ph + 0.5), 3 * s(ph), 1.5 * s(ph + 1.1)), Z0)),
            "head": _loop(48, 4, lambda ph: (r(-2 + 3 * s(ph + 0.7), 6 * s(ph)), Z0)),
            "arm_r": _loop(48, 4, lambda ph: (r(-6 - 4 * s(ph + 1.0), 0, -3), Z0)), "arm_l": _loop(48, 4, lambda ph: (r(-4 - 4 * s(ph + 2.2)), Z0)),
            "tail": _loop(48, 4, lambda ph: (r(-3 + 3 * s(ph - 0.9), 0, 3 * s(ph + 0.4)), Z0)),
            "lantern": _loop(48, 4, lambda ph: (r(6 * s(ph - 0.6), 0, 4 * c(ph)), Z0, 1 + 0.05 * s(ph * 2)))}
    run = {"root": _loop(16, 2, lambda ph: (Z0, p(0.1 + 0.04 * s(ph)))),
           "body": _loop(16, 2, lambda ph: (r(14 + 1.5 * s(ph), 0, 2 * c(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(-9, 0, -2 * c(ph)), Z0)),
           "arm_r": _loop(16, 2, lambda ph: (r(-30 + 5 * s(ph), 0, -6), Z0)), "arm_l": _loop(16, 2, lambda ph: (r(-12 + 5 * s(ph + 1.2)), Z0)),
           "tail": _loop(16, 2, lambda ph: (r(-20 + 3 * s(ph - 1.0), 0, 3 * s(ph)), Z0)),
           "lantern": _loop(16, 2, lambda ph: (r(22 + 8 * s(ph - 0.8), 0, 5 * c(ph)), Z0))}
    # summon (11): ergue a lanterna (a chama cresce), arma a âncora no alto e crava no convés: a tripulação responde
    sm = post({"root": [K(4, Z0, p(0.06)), K(8, Z0, p(0.2)), K(11, Z0, p(0.02, 0.1)), K(16, Z0, p(0.03, 0.1)), K(22, Z0, p(0.04)), K(28)],
               "body": R([(4, r(4, 8)), (8, r(-10, -12)), (11, r(20, 10)), (16, r(18, 10)), (22, r(4)), (28, r(0))]),
               "head": R([(4, r(-6)), (8, r(-14)), (11, r(-10)), (16, r(-12)), (22, r(-2))]),
               "arm_r": L("arm_r", [(4, -40, 20), (8, -150, 24), (11, -30, -6), (16, -28, -6), (22, -10), (28, 0)]),
               "arm_l": L("arm_l", [(4, -40, 10), (8, -64, 18), (11, -70, 22), (16, -70, 22), (22, -30, 8), (28, 0)]),
               "lantern": [K(4, r(34)), K(8, r(54), Z0, 1.3), K(11, r(60), Z0, 1.7), K(13, r(56), Z0, 1.45), K(16, r(60), Z0, 1.7), K(22, r(26), Z0, 1.15), K(28)]})
    # die: a luz apaga e a lanterna cai; o casaco esvazia e desce num monte, o bicorne por cima
    die = {"root": [K(4, Z0, p(0.12)), K(10, Z0, p(0.2)), K(16, Z0, p(0.0)), K(22, Z0, p(-0.12)), K(28, Z0, p(-0.12))],
           "body": [K(4, r(-10, 0, -4)), K(10, r(8, 0, 5)), K(16, r(14), p(-0.24)), K(22, r(22), p(-0.52)), K(25, r(20), p(-0.5)), K(28, r(21), p(-0.51))],
           "head": R([(4, r(-16, 10)), (10, r(10, -14)), (16, r(24, -10)), (22, r(30, -8)), (28, r(28, -8))]),
           "arm_r": L("arm_r", [(4, -60, 40), (10, -30, 20), (16, -40, 24), (22, -62, 30), (28, -62, 30)]),
           "arm_l": L("arm_l", [(4, -30, 20), (10, 0, 10), (16, 14, 10), (22, 22, 14), (28, 22, 14)]),
           "tail": [K(4), K(10, r(4), Z0, (1.0, 1.04, 1.0)), K(16, r(-10), Z0, (1.1, 0.7, 1.1)), K(22, r(-18), Z0, (1.25, 0.4, 1.25)), K(28, r(-18), Z0, (1.25, 0.4, 1.25))],
           "lantern": [K(4, r(20), Z0, 1.3), K(10, r(-8), Z0, 0.9), K(16, r(-30), Z0, 0.7), K(22, r(-50), Z0, 0.6), K(28, r(-50), Z0, 0.6)]}
    base.update({"idle": (idle, 48), "run": (run, 16), "die": (die, 32)})
    _finish_clips(arm, cid, G, {"summon": (sm, 11, 28)}, base)


# ---------------------------------------------------------------------------
# A Viúva (a carranca de proa)
# ---------------------------------------------------------------------------
WOOD_W = (0.27, 0.2, 0.16)           # destroço (casco, timão): madeira molhada, ESCURA para a figura clara destacar de cima
WOOD_WD = (0.15, 0.115, 0.105)
WOOD_WL = (0.36, 0.27, 0.2)
FIG = (0.74, 0.64, 0.5)              # a figura entalhada: madeira descorada de sol e sal (valor claro, sem matiz novo)
FIG_D = (0.5, 0.4, 0.31)
FIG_L = (0.86, 0.78, 0.63)
OLD_PAINT = (0.22, 0.42, 0.44)       # resto de tinta verde-mar
OLD_GILT = (0.6, 0.48, 0.22)
KELP = (0.11, 0.25, 0.19)
KELP_L = (0.2, 0.36, 0.22)
NET = (0.1, 0.15, 0.16)              # véu de rede de pesca
SEA = (0.1, 0.2, 0.25)               # água de breu: escura e FOSCA (ciano claro no chão lia como marca "segura" da gramática de aviso)
SEA_D = (0.06, 0.12, 0.16)
FOAM = (0.44, 0.52, 0.52)            # espuma suja, só em pontos soltos (nunca um aro claro)
PEARL = (0.8, 1.0, 0.92)
WIDOW_BONES = _bones({
    "root": ((0, 0, 0), None),                   # pedaço de casco (parado)
    "wave": ((0, 0, 0), "root"),                 # a onda em volta: só escala e giro
    "body": ((0, 0.12, 1.22), "root"),
    "core": ((0, -0.36, 1.78), "body"),          # pérola acesa no peito
    "head": ((0, -0.3, 2.0), "body"),
    "hair": ((0, -0.24, 2.3), "head"),           # algas compridas
    "wheel": ((0, 0.3, 1.95), "body"),           # timão partido atrás das costas (gira no eixo da frente)
})
WIDOW_BONES["arm_r"] = ((0.36, -0.24, 1.9), (0.36, -0.24, 1.55), "body")
WIDOW_BONES["arm_l"] = ((-0.36, -0.24, 1.9), (-0.36, -0.24, 1.55), "body")
WIDOW_WHEEL_AT = (0, 0.32, 1.95)
WIDOW_UP = 1.16                      # a figura (tudo menos casco, onda e timão) é ampliada em volta do pé da saia: lê maior de cima
WIDOW_FOOT = V((0, 0.14, 1.0))
WIDOW_UPPER = ("body", "core", "head", "hair", "arm_r", "arm_l")
for _b in WIDOW_UPPER:
    _h, _t, _par = WIDOW_BONES[_b]
    _h2 = WIDOW_FOOT + (V(_h) - WIDOW_FOOT) * WIDOW_UP
    WIDOW_BONES[_b] = (tuple(_h2), tuple(_h2 + V(_t) - V(_h)), _par)


def the_widow(cid="mob_tdg_ship_secret"):
    arm = lp.make_armature("rig_" + cid, WIDOW_BONES)
    m = _mats(cid)
    wood, wood_d, wood_l, paint, gilt = m("wood", WOOD_W, 0.8), m("wood_d", WOOD_WD, 0.85), m("wood_l", WOOD_WL, 0.8), m("paint", OLD_PAINT, 0.8), m("gilt", OLD_GILT, 0.45)
    kelp, kelp_l, net, sea, sea_d, foam = m("kelp", KELP, 0.7), m("kelp_l", KELP_L, 0.7), m("net", NET, 0.9), m("sea", SEA, 0.95), m("sea_d", SEA_D, 0.95), m("foam", FOAM, 0.95)
    fig, fig_d, fig_l = m("fig", FIG, 0.8), m("fig_d", FIG_D, 0.8), m("fig_l", FIG_L, 0.8)
    barn, iron = m("barnacle", (0.7, 0.7, 0.6), 0.9), m("iron", IRON, 0.5)
    pearl, eye = m("pearl", PEARL, 0.25, 1.5), m("eye", (0.8, 1.0, 0.9), 0.3, 2.0)
    P = lb._Parts()
    rnd = random.Random(74)

    # ---------------- a onda (wave): poça escura de contorno irregular, marolas soltas (sem aro), cristas desiguais ----------------
    P.add("wave", _puddle("water", (0, 0.1, 0), (1.18, 1.3, 1.02, 0.86, 1.08, 1.26, 0.98, 0.8, 0.94, 1.16, 0.9, 0.78, 1.0, 1.22, 1.06, 0.88), 0.07, sea_d, 0.2))
    for i, (a0, a1, rr, th) in enumerate(((20, 118, 1.0, 0.15), (150, 215, 0.86, 0.12), (262, 330, 0.95, 0.13))):     # marolas: três arcos de raio e tamanho diferentes
        pts = [V((c(math.radians(a0 + (a1 - a0) * k / 6)) * (rr + 0.06 * s(k * 1.9 + i)), 0.1 + s(math.radians(a0 + (a1 - a0) * k / 6)) * (rr + 0.06 * s(k * 1.9 + i)), 0.1)) for k in range(7)]
        P.add("wave", sb._floor(_flat(lb._sweep("swell%d" % i, pts, [th * q for q in (0.25, 0.7, 1.0, 1.0, 0.9, 0.6, 0.2)], sea, 6))))
    for i, (deg, rr, h) in enumerate(((38, 1.02, 0.62), (84, 1.12, 0.94), (128, 0.96, 0.7), (196, 0.9, 0.5), (318, 0.98, 0.56))):       # cristas: só atrás e dos lados, a frente fica aberta
        a = math.radians(deg)
        o, tg = V((c(a), s(a), 0)), V((-s(a), c(a), 0))
        b0 = o * rr + V((0, 0.1, 0.16))
        pts = [b0, b0 + o * 0.1 + tg * 0.14 + V((0, 0, h * 0.55)), b0 - o * 0.02 + tg * 0.34 + V((0, 0, h)), b0 - o * 0.16 + tg * 0.5 + V((0, 0, h * 0.84))]
        P.add("wave", sb._floor(lm._band("crest%d" % i, pts, [0.56, 0.44, 0.26, 0.05], 0.07, sea if i % 2 else sea_d, tg + o * 0.3)))
        P.add("wave", mk.blob("crest_foam%d" % i, 0.08, pts[2] + V((0, 0, 0.03)), foam, (1.3, 1.3, 0.7), 1))
    for i in range(5):
        a = rnd.uniform(0, math.tau)
        rr = rnd.uniform(0.5, 0.95)
        P.add("wave", mk.blob("froth%d" % i, rnd.uniform(0.05, 0.09), (c(a) * rr, 0.1 + s(a) * rr, 0.09), foam, (1.3, 1.3, 0.5), 1))
    for _ in range(12):                                    # (a espuma gastava 27 sorteios: o cabelo de algas continua o mesmo)
        rnd.random()
    # destroços boiando (root, não escalam com a onda): tábuas e uma verga que passam da borda da poça e quebram o contorno
    for i, (at, yaw, ln, wd) in enumerate((((-1.08, -0.5), 28, 0.9, 0.2), ((1.12, -0.28), -64, 0.74, 0.17), ((-0.94, 0.86), 118, 0.8, 0.19), ((0.5, -1.02), 8, 0.62, 0.15))):
        d, n_ = V((c(math.radians(yaw)), s(math.radians(yaw)), 0)), V((-s(math.radians(yaw)), c(math.radians(yaw)), 0))
        q = V((at[0], at[1], 0.085 + 0.012 * i))
        P.add("root", _membrane("flotsam%d" % i, [q - d * ln * 0.5 - n_ * wd * 0.5, q + d * ln * 0.5 - n_ * wd * 0.4, q + d * (ln * 0.5 + 0.1) + n_ * wd * 0.1, q + d * ln * 0.42 + n_ * wd * 0.5, q - d * ln * 0.5 + n_ * wd * 0.5],
                                wood_l if i % 2 else wood, 0.06))
    P.add("root", _flat(ck.tube("spar", (0.62, -0.86, 0.1), (1.42, -0.1, 0.16), 0.06, 0.045, wood_d, 6)), _flat(ck.tube("spar_b", (-1.32, 0.3, 0.1), (-0.74, 0.02, 0.2), 0.05, 0.04, wood_d, 6)))
    # ---------------- o pedaço de casco (root): roda de proa, tábuas quebradas, cavernas ----------------
    stem = lb._cr([(0, 1.0, 0.3), (0, 0.62, 0.56), (0, 0.3, 0.9), (0, 0.12, 1.28)], 3)
    P.add("root", lb._sweep("stem", stem, (0.24, 0.17), wood_d, 7))
    for sx in (-1, 1):
        for k in range(4):                                 # tábuas do costado abrindo para trás, pontas lascadas
            z0 = 0.12 + 0.2 * k
            a_ = V((sx * 0.1, 0.5 - 0.08 * k, z0 + 0.2))
            b_ = V((sx * (0.78 + 0.05 * k), 1.26 - 0.1 * k + 0.12 * (k % 2), z0 + 0.12))
            P.add("root", _membrane("plank%d_%d" % (sx, k), [a_ + V((0, 0, 0.1)), b_ + V((0, 0.14 * ((k + 1) % 2), 0.13)), b_ + V((0, 0, -0.05)), a_ + V((0, 0, -0.1))],
                                    wood if k % 2 else wood_d, 0.05))
        for k in range(2):                                 # cavernas (costelas do casco) à mostra
            y = 0.72 + 0.34 * k
            P.add("root", lb._sweep("rib%d_%d" % (sx, k), [(sx * 0.12, y, 0.1), (sx * 0.52, y + 0.06, 0.3), (sx * 0.74, y + 0.1, 0.66), (sx * 0.78, y + 0.12, 0.98 + 0.12 * k)],
                                    [0.07, 0.065, 0.055, 0.04], wood_l, 5))
        P.add("root", ck.ball("barn_h%d" % sx, 0.06, (sx * 0.5, 0.95, 0.5), barn), ck.ball("barn_hb%d" % sx, 0.045, (sx * 0.58, 1.02, 0.6), barn))
    P.add("root", lb._sweep("rope", [(0.2, 0.42, 0.72), (0.0, 0.28, 0.66), (-0.2, 0.42, 0.72), (-0.1, 0.62, 0.7), (0.14, 0.6, 0.74), (0.2, 0.42, 0.72)], [0.04] * 6, wood_l, 5))
    # ---------------- corpo entalhado: saia de escamas de madeira, corpete com resto de tinta, colar dourado ----------------
    P.add("body", _lathe("carved_skirt", ((1.4, 0.2), (1.2, 0.3), (0.96, 0.36)), fig, 8, (0, 0.14), True))
    torso = [(0, 0.1, 1.36), (0, -0.04, 1.58), (0, -0.2, 1.82), (0, -0.26, 1.96)]
    P.add("body", _flat(lb._sweep("torso", torso, [0.2, 0.22, 0.27, 0.16], fig, 8)), _flat(lb._sweep("bodice", [(0, 0.02, 1.48), (0, -0.1, 1.68), (0, -0.2, 1.82)], [0.225, 0.25, 0.28], paint, 8)),
          lb._sweep("neck", [(0, -0.24, 1.9), (0, -0.3, 2.04)], [0.09, 0.08], fig, 7))
    for sx in (-1, 1):
        P.add("body", _flat(ck.ball("shoulder%d" % sx, 0.13, (sx * 0.33, -0.22, 1.9), fig, (1, 1, 0.9))),
              _flat(ck.blade("scale_a%d" % sx, (sx * 0.2, 0.0, 1.38), (sx * 0.36, -0.1, 1.02), 0.26, 0.04, fig_l, (0, 1, 0), 0.4)),
              _flat(ck.blade("scale_b%d" % sx, (sx * 0.1, -0.08, 1.4), (sx * 0.16, -0.26, 1.0), 0.24, 0.04, fig_d, (1, 0, 0), 0.4)))
    P.add("body", lb._sweep("necklace", [(-0.2, -0.3, 1.93), (-0.14, -0.42, 1.84), (0, -0.47, 1.78), (0.14, -0.42, 1.84), (0.2, -0.3, 1.93)], [0.03] * 5, gilt, 5),
          ck.tube("pearl_seat", (0, -0.4, 1.78), (0, -0.47, 1.77), 0.1, 0.085, gilt, 8))
    for i, q in enumerate(((0.2, -0.12, 1.6), (0.24, -0.04, 1.5), (0.17, -0.2, 1.52), (-0.22, 0.1, 1.44))):
        P.add("body", ck.ball("barn%d" % i, 0.05 - 0.006 * i, q, barn))
    P.add("core", ck.ball("pearl", 0.075, (0, -0.48, 1.77), pearl))
    # ---------------- cabeça: rosto entalhado, tiara dourada gasta, véu de rede com boias ----------------
    hc = V((0, -0.36, 2.22))
    P.add("head", _flat(ck.ball("face", 0.24, hc, fig, (0.92, 1.0, 1.1))), mk.blob("nose", 0.05, hc + V((0, -0.25, -0.02)), fig_l, (0.7, 1.0, 1.5), 1),
          _flat(ck.blade("lips", hc + V((-0.07, -0.225, -0.12)), hc + V((0.07, -0.225, -0.12)), 0.04, 0.03, fig_d, (0, 0, 1), 0.5)))
    for sx in (-1, 1):
        P.add("head", ck.ball("eye%d" % sx, 0.04, hc + V((sx * 0.095, -0.21, 0.04)), eye, (1.3, 0.6, 0.6)),
              _flat(ck.blade("tear%d" % sx, hc + V((sx * 0.1, -0.225, 0.0)), hc + V((sx * 0.11, -0.2, -0.2)), 0.04, 0.02, paint, (1, 0, 0), 0.3)))
    P.add("head", lb._hoop("tiara", (0, hc.y + 0.02, hc.z + 0.15), 0.235, 0.03, gilt, 14, 5))
    for i in range(5):
        a = math.radians(-90 + (i - 2) * 30)
        q = V((c(a) * 0.235, hc.y + 0.02 + s(a) * 0.235, hc.z + 0.16))
        P.add("head", _flat(ck.blade("tiara_pt%d" % i, q, q + V((c(a) * 0.04, s(a) * 0.04, 0.2 - 0.05 * abs(i - 2))), 0.1, 0.03, gilt, (-s(a), c(a), 0), 0.4)))
    veil = _cut(ck.ball("veil_cap", 0.29, hc + V((0, 0.04, 0.03)), net, (1.0, 1.0, 1.05)), lambda q: q.y > hc.y - 0.02 or q.z > hc.z + 0.2)
    P.add("head", veil)
    for sx in (-1, 1):                                     # panos de rede caindo dos lados até o ombro
        P.add("head", lm._band("veil_side%d" % sx, [hc + V((sx * 0.25, 0.02, 0.12)), hc + V((sx * 0.36, 0.06, -0.2)), hc + V((sx * 0.46, 0.1, -0.52))], [0.3, 0.36, 0.1], 0.02, net, (0, 1, 0)))
        P.add("head", ck.ball("float%d" % sx, 0.05, hc + V((sx * 0.47, 0.1, -0.56)), wood_l), ck.ball("float_b%d" % sx, 0.04, hc + V((sx * 0.4, 0.22, -0.3)), wood_l))
    # ---------------- cabelo de algas (hair) ----------------
    for i in range(9):
        a = math.radians(90 + (i - 4) * 27)
        o = V((c(a), s(a), 0))
        ln = 1.25 - 0.1 * abs(i - 4) + rnd.uniform(-0.1, 0.1)
        b0 = hc + V((o.x * 0.22, 0.04 + o.y * 0.22, 0.12))
        pts = [b0, b0 + o * 0.2 + V((0, 0.04, -ln * 0.25)), b0 + o * 0.34 + V((rnd.uniform(-0.08, 0.08), 0.1, -ln * 0.6)), b0 + o * 0.3 + V((rnd.uniform(-0.1, 0.1), 0.2, -ln))]
        P.add("hair", lm._band("kelp%d" % i, pts, [0.2, 0.22, 0.17, 0.03], 0.03, kelp if i % 2 else kelp_l, V((-o.y, o.x, 0))))
        if i % 3 == 0:
            P.add("hair", ck.ball("bladder%d" % i, 0.05, pts[2] + o * 0.03, kelp_l))
    P.add("hair", mk.blob("kelp_crown", 0.26, hc + V((0, 0.08, 0.08)), kelp, (1.0, 1.0, 0.9), 2))
    # ---------------- braços de madeira, dedos compridos, pulseiras de alga ----------------
    for bone, sx in (("arm_r", 1), ("arm_l", -1)):
        sh, el, wr = V((sx * 0.36, -0.24, 1.88)), V((sx * 0.58, -0.26, 1.52)), V((sx * 0.54, -0.6, 1.42))
        fd = (wr - el).normalized()
        P.add(bone, _flat(ck.tube("upper%d" % sx, sh, el, 0.09, 0.075, fig, 7)), _flat(ck.ball("elbow%d" % sx, 0.085, el, fig_l)), _flat(ck.tube("fore%d" % sx, el, wr, 0.075, 0.06, fig, 7)),
              ck.tube("bracelet%d" % sx, wr - fd * 0.12, wr - fd * 0.04, 0.08, 0.08, kelp_l, 7), _flat(ck.ball("palm%d" % sx, 0.08, wr + fd * 0.05, fig_l, (1, 1, 0.8))))
        for k in (-1, 0, 1):
            P.add(bone, mk.cone("finger%d_%d" % (sx, k), wr + fd * 0.08 + V((k * 0.04, 0, 0)), wr + fd * 0.34 + V((k * 0.1, 0, -0.05)), 0.03, fig_d, 5))
        P.add(bone, lm._band("arm_kelp%d" % sx, [el + V((0, 0.05, 0)), el + V((sx * 0.04, 0.1, -0.3)), el + V((sx * 0.02, 0.12, -0.56))], [0.12, 0.1, 0.02], 0.02, kelp, (1, 0, 0)))
    # ---------------- o timão partido (wheel): aro com um vão, raios com punhos (dois quebrados), cubo dourado ----------------
    wc = V(WIDOW_WHEEL_AT)
    P.add("wheel", _varc("rim", wc, 0.56, 0.05, wood_l, math.radians(70), math.radians(70 + 305), 22, 5), ck.tube("hub", wc + V((0, -0.06, 0)), wc + V((0, 0.06, 0)), 0.12, 0.12, gilt, 8),
          ck.ball("hub_cap", 0.07, wc + V((0, -0.07, 0)), gilt))
    for i in range(8):
        a = math.tau * i / 8 + math.radians(22.5)
        o = V((c(a), 0, s(a)))
        broken = i in (0, 5)
        P.add("wheel", ck.tube("spoke%d" % i, wc + o * 0.1, wc + o * (0.34 if broken else 0.56), 0.035, 0.03, wood, 5))
        if not broken:
            P.add("wheel", ck.tube("handle%d" % i, wc + o * 0.58, wc + o * 0.78, 0.045, 0.03, wood_d, 6), ck.ball("handle_knob%d" % i, 0.045, wc + o * 0.8, wood_d))
    P.add("wheel", lm._band("wheel_kelp", [wc + V((-0.5, -0.03, -0.24)), wc + V((-0.56, 0.0, -0.6)), wc + V((-0.5, 0.04, -0.9))], [0.14, 0.12, 0.02], 0.02, kelp, (1, 0, 0)))
    for bone in WIDOW_UPPER:                               # amplia a figura em volta do pé da saia (ossos já ampliados em WIDOW_BONES)
        for o in P.by[bone]:
            for v in o.data.vertices:
                v.co = WIDOW_FOOT + (v.co - WIDOW_FOOT) * WIDOW_UP
    P.finish(arm, cid)
    _widow_clips(arm, cid)
    return arm


def _widow_clips(arm, cid):
    L = lambda b, seq: [K(k[0], k[1]) for k in limb(b, seq)]
    R = lambda seq: [K(f, rot) for f, rot in seq]
    S = lambda seq: [K(f, Z0, Z0, v) for f, v in seq]
    W = lambda seq: [K(f, r(0, yaw), Z0, (wd, hg, wd)) for f, wd, hg, yaw in seq]          # onda: (quadro, largura, altura, giro°)
    T = lambda seq: [K(f, r(0, 0, a)) for f, a in seq]                                       # timão: giro no eixo da frente

    def post(keys):
        """O cabelo de algas fica para trás (desfaz parte do giro da cabeça e do tronco)."""
        if "hair" not in keys:
            src = keys.get("head") or keys.get("body")
            if src:
                keys["hair"] = [K(k[0], (-0.5 * k[1][0], -0.4 * k[1][1], 0)) for k in src]
        return keys

    def fx(g):
        if g == "ground":
            return {"wave": W([(5, 0.95, 0.9, 0), (8, 0.9, 0.8, -10), (10, 1.2, 1.7, 14), (14, 1.16, 1.5, 20), (18, 1.05, 1.1, 8)]), "wheel": T([(5, -30), (10, 90), (16, 30), (20, 0)])}
        if g == "shout":
            return {"wave": W([(4, 0.96, 0.9, 0), (7, 1.14, 1.5, 0), (10, 1.18, 1.6, 6), (13, 1.14, 1.5, -6), (18, 1.04, 1.1, 0)]), "core": S([(4, 0.8), (7, 1.7), (13, 1.6), (18, 1.1)])}
        if g == "spin":
            return {"wave": W([(4, 1.0, 1.0, 0), (8, 1.15, 1.3, 0), (15, 1.1, 1.2, 0), (20, 1.0, 1.0, 0)]), "wheel": T([(4, -40), (8, 180), (12, 420), (16, 380), (20, 360), (24, 360)])}
        if g == "lunge":
            return {"wave": W([(3, 0.94, 0.85, 0), (5, 1.1, 1.4, 0), (8, 1.08, 1.3, 0), (14, 1.0, 1.0, 0)])}
        if g == "brace":
            return {"wave": W([(6, 0.86, 1.9, 0), (12, 0.86, 1.9, 0), (16, 1.0, 1.0, 0)])}
        return {}

    G, base = _upright({"lift": 0.25, "fx": fx, "post": post})
    idle = {"body": _loop(48, 4, lambda ph: (r(3 + 2 * s(ph + 0.5), 4 * s(ph), 2 * s(ph + 1.1)), Z0)),
            "head": _loop(48, 4, lambda ph: (r(4 * s(ph + 0.7), -6 * s(ph), 4 * c(ph)), Z0)),
            "hair": _loop(48, 4, lambda ph: (r(3 * s(ph - 0.8), 0, 5 * s(ph - 1.2)), Z0)),
            "arm_r": _loop(48, 4, lambda ph: (r(-12 - 6 * s(ph + 1.0), 0, -4), Z0)), "arm_l": _loop(48, 4, lambda ph: (r(-12 - 6 * s(ph + 2.2), 0, 4), Z0)),
            "core": _loop(48, 4, lambda ph: (Z0, Z0, 1 + 0.14 * s(ph * 2))),
            "wheel": _loop(48, 4, lambda ph: (r(0, 0, 8 * s(ph)), Z0)),
            "wave": _loop(48, 4, lambda ph: (r(0, 5 * s(ph)), Z0, (1 + 0.03 * s(ph * 2), 1 + 0.12 * s(ph * 2 + 1), 1 + 0.03 * s(ph * 2))))}
    run = {"body": _loop(16, 2, lambda ph: (r(13 + 2 * s(ph), 0, 3 * c(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(-8, 0, -2 * c(ph)), Z0)),
           "hair": _loop(16, 2, lambda ph: (r(-14 + 4 * s(ph - 1)), Z0)),
           "arm_r": _loop(16, 2, lambda ph: (r(-50 + 6 * s(ph), 0, -8), Z0)), "arm_l": _loop(16, 2, lambda ph: (r(-50 + 6 * s(ph + 1.2), 0, 8), Z0)),
           "wheel": _loop(16, 2, lambda ph: (r(0, 0, 12 * s(ph)), Z0)),
           "wave": _loop(16, 2, lambda ph: (r(0, 8 * s(ph)), Z0, (1.06 + 0.04 * s(ph), 1.3 + 0.2 * s(ph + 1), 1.06 + 0.04 * s(ph))))}
    # cast_ground (10): Maré que Sobe — recolhe os braços, a onda encolhe; ergue os dois e a maré incha até a cintura
    tide = post({"root": [K(10, Z0, p(0.04)), K(20, Z0, p(0.05)), K(30)],
                 "body": R([(5, r(16)), (8, r(10)), (10, r(-12)), (15, r(-14, 0, 3)), (20, r(-13, 0, -3)), (26, r(-2)), (30, r(0))]),
                 "head": R([(5, r(14)), (10, r(-18)), (20, r(-20)), (26, r(0))]),
                 "arm_r": L("arm_r", [(5, 20, 20), (8, -40, 40), (10, -150, 36), (15, -158, 44), (20, -152, 38), (26, -40, 10), (30, 0)]),
                 "arm_l": L("arm_l", [(5, 20, 20), (8, -40, 40), (10, -150, 36), (15, -158, 44), (20, -152, 38), (26, -40, 10), (30, 0)]),
                 "core": S([(5, 0.7), (10, 1.9), (20, 1.7), (26, 1.0)]),
                 "wheel": T([(5, -40), (10, 180), (20, 540), (26, 720), (30, 720)]),
                 "wave": W([(5, 0.86, 0.6, -10), (8, 0.84, 0.55, -14), (10, 1.28, 2.1, 20), (15, 1.34, 2.4, 40), (20, 1.3, 2.25, 60), (26, 1.08, 1.3, 24), (30, 1.0, 1.0, 0)])})
    # die: o timão cai, a pérola apaga, a onda escoa e ela tomba para a frente sobre a roda de proa
    die = {"body": [K(4, r(-10, 0, -4)), K(10, r(8, 0, 6)), K(18, r(34, 0, 8)), K(22, r(30, 0, 8)), K(28, r(32, 0, 8))],
           "head": R([(4, r(-14, 10)), (10, r(10, -12)), (18, r(30, -8, 10)), (28, r(28, -8, 10))]),
           "hair": R([(10, r(-6)), (18, r(-30)), (22, r(-24)), (28, r(-26))]),
           "arm_r": L("arm_r", [(4, -80, 40), (10, -40, 30), (18, -10, 14), (28, -8, 14)]), "arm_l": L("arm_l", [(4, -80, 40), (10, -40, 30), (18, -14, 10), (28, -12, 10)]),
           "core": S([(4, 1.6), (10, 1.0), (16, 0.4), (20, 0.001)]),
           "wheel": [K(4, r(0, 0, 40)), K(10, r(0, 0, 130), p(-0.1)), K(16, r(-20, 0, 200), p(-0.5, -0.2)), K(22, r(-40, 0, 240), p(-0.86, -0.36)), K(28, r(-40, 0, 240), p(-0.86, -0.36))],
           "wave": W([(4, 1.1, 1.4, 0), (10, 1.16, 1.0, 10), (18, 1.3, 0.4, 16), (24, 1.4, 0.16, 18), (28, 1.4, 0.16, 18)])}
    base.update({"idle": (idle, 48), "run": (run, 16), "die": (die, 32)})
    _finish_clips(arm, cid, G, {"cast_ground": (tide, 10, 30)}, base)


# ---------------------------------------------------------------------------
# Arquimago Selen Vaux
# ---------------------------------------------------------------------------
INDIGO = (0.21, 0.19, 0.42)          # manto
INDIGO_D = (0.12, 0.11, 0.26)
PARCHMENT = (0.78, 0.7, 0.54)
PARCHMENT_D = (0.6, 0.52, 0.38)
INK_B = (0.1, 0.1, 0.17)
GILT = (0.68, 0.55, 0.26)
PAGE_GLOW = (0.96, 0.9, 0.7)         # luz de página: creme claro (nunca laranja de aviso)
SELEN_SKIN = (0.72, 0.62, 0.56)
BOOK_COVERS = ((0.42, 0.18, 0.25), (0.18, 0.34, 0.3), (0.56, 0.42, 0.2), (0.2, 0.3, 0.5), (0.36, 0.22, 0.42))
SELEN_ORBIT_R, SELEN_ORBIT_Z = 1.3, 1.55
SELEN_PAGE_AT = (0, 0.5, 2.92)
SELEN_BONES = _arm_bones(_bones({
    "root": ((0, 0, 0), None),
    "robe": ((0, 0, 0), "root"),                 # saia do manto (parada; assenta no die)
    "tail": ((0, 0.5, 0), "root"),               # pergaminho comprido no chão
    "body": ((0, 0, 1.28), "root"),
    "head": ((0, 0, 1.96), "body"),
    "page": (SELEN_PAGE_AT, "body"),             # a página grande que paira atrás/acima da cabeça
    "orbit": ((0, 0, SELEN_ORBIT_Z), "root"),    # cinco livros em volta
}), 0.38, 1.82)


def archmage_selen(cid="mob_tdg_library_final"):
    arm = lp.make_armature("rig_" + cid, SELEN_BONES)
    m = _mats(cid)
    robe, robe_d, paper, paper_d, ink, gilt = m("robe", INDIGO, 0.85), m("robe_d", INDIGO_D, 0.85), m("paper", PARCHMENT, 0.9), m("paper_d", PARCHMENT_D, 0.9), m("ink", INK_B, 0.7), m("gilt", GILT, 0.4)
    skin, beard, wood, ribbon = m("skin", SELEN_SKIN, 0.6), m("beard", (0.72, 0.72, 0.76), 0.9), m("wood", (0.26, 0.2, 0.2), 0.8), m("ribbon", (0.5, 0.22, 0.3), 0.8)
    glow = m("page", PAGE_GLOW, 0.3, 1.6)
    P = lb._Parts()
    rnd = random.Random(75)

    def sheet(name, cc, wdir, udir, w, h, mat=None, lines=3, thick=0.016, sigil=False):
        """Página: retângulo w x h centrado em cc (largura em wdir, altura em udir) com linhas de tinta numa face."""
        cc, wd, ud = V(cc), V(wdir).normalized(), V(udir).normalized()
        n = wd.cross(ud).normalized()
        q = lambda a, b_, off=0.0: cc + wd * a * w * 0.5 + ud * b_ * h * 0.5 + n * off
        out = [_membrane(name, [q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], mat or paper, thick)]
        for sd in (-1, 1):
            for k in range(lines):
                y = 0.62 - 1.24 * (k + 0.5) / lines if not sigil else (0.74 if k == 0 else -0.74)
                if sigil and k > 1:
                    break
                out.append(_membrane("%s_l%d_%d" % (name, sd, k), [q(-0.7, y - 0.07, sd * thick * 0.6), q(0.7 - 0.3 * (k % 2), y - 0.07, sd * thick * 0.6),
                                                                   q(0.7 - 0.3 * (k % 2), y + 0.07, sd * thick * 0.6), q(-0.7, y + 0.07, sd * thick * 0.6)], ink, thick * 0.5))
        return out

    # ---------------- saia do manto (robe): túnica até o chão, sobretudo aberto na frente, estola de pergaminho ----------------
    P.add("robe", _lathe("gown", ((1.32, 0.25), (0.7, 0.44), (0.0, 0.62)), robe, 12, flat=True), lb._hoop("hem", (0, 0, 0.035), 0.62, 0.035, gilt, 20, 5),
          lm._skirt("overcoat", 1.36, 0.1, 0.3, 0.78, robe_d, 14, 0.12, 0.56, 0.92, 3))
    P.add("robe", lm._band("stole", [(0, -0.265, 1.3), (0, -0.46, 0.68), (0, -0.645, 0.06)], [0.2, 0.24, 0.28], 0.02, paper, (1, 0, 0)))
    for k in range(5):
        t = 0.14 + 0.17 * k
        y, z = -0.275 - 0.38 * t - 0.012, 1.3 - 1.24 * t
        P.add("robe", _flat(ck.box("stole_ink%d" % k, (0.13 - 0.03 * (k % 2), 0.012, 0.05), (0, y, z), ink)))
    P.add("robe", _flat(ck.box("stole_end", (0.3, 0.03, 0.05), (0, -0.65, 0.07), gilt)))
    # ---------------- pergaminho no chão (tail) ----------------
    P.add("tail", _flat(lm._floor_plate("scroll", [(-0.27, 0.5), (0.27, 0.5), (0.31, 1.4), (0.24, 2.25), (-0.3, 2.25), (-0.33, 1.4)], 0.012, 0.016, paper)),
          ck.tube("scroll_roll", (-0.38, 2.32, 0.09), (0.32, 2.32, 0.09), 0.09, 0.09, paper_d, 8), ck.tube("scroll_rod", (-0.46, 2.32, 0.09), (0.4, 2.32, 0.09), 0.03, 0.03, gilt, 6))
    for k in range(9):
        y = 0.66 + 0.17 * k
        P.add("tail", _flat(ck.box("scroll_ink%d" % k, (0.36 - 0.12 * (k % 3 == 1), 0.07, 0.008), (-0.03 + 0.03 * (k % 2), y, 0.031), ink)))
    P.add("tail", _flat(ck.box("scroll_seal", (0.12, 0.12, 0.012), (0.12, 2.06, 0.033), ribbon)))
    # ---------------- tronco: corpete, cinto com fecho de livro, murça, gola-leque de páginas ----------------
    P.add("body", lm._ring("torso", 1.28, 1.82, 0.25, 0.33, robe, 0.8, 12), lm._ring("belt", 1.3, 1.4, 0.262, 0.27, gilt, 0.8, 12),
          _flat(ck.box("clasp", (0.15, 0.06, 0.19), (0, -0.225, 1.36), paper_d)), _flat(ck.box("clasp_lock", (0.05, 0.07, 0.07), (0, -0.24, 1.36), gilt)),
          _lathe("mantle", ((1.94, 0.2), (1.84, 0.42), (1.62, 0.52)), robe_d, 12), lb._hoop("mantle_rim", (0, 0, 1.62), 0.52, 0.025, gilt, 18, 5),
          ck.tube("neck", (0, 0, 1.9), (0, 0, 2.02), 0.08, 0.075, skin, 8))
    for i in range(9):                                     # gola-leque: nove páginas em pé atrás da cabeça
        a = math.radians(90 + (i - 4) * 25)
        o = V((c(a), s(a), 0))
        base_ = o * 0.36 + V((0, 0, 1.86))
        top = o * 0.74 + V((0, 0, 2.52 - 0.05 * abs(i - 4)))
        ud = (top - base_).normalized()
        P.add("body", sheet("ruff%d" % i, base_.lerp(top, 0.5), V((-o.y, o.x, 0)), ud, 0.25, (top - base_).length, paper if i % 2 == 0 else paper_d, 3))
    # ---------------- cabeça: venda, barba em ponta, capuz e o livro aberto por chapéu ----------------
    hc = V((0, -0.02, 2.14))
    P.add("head", ck.ball("face", 0.23, hc, skin, (0.93, 1.0, 1.06)), mk.blob("nose", 0.045, hc + V((0, -0.24, -0.03)), skin, (0.8, 1.0, 1.4), 1),
          lm._ring("blindfold", hc.z + 0.01, hc.z + 0.1, 0.228, 0.232, robe_d, 1.0, 12, hc.y), ck.ball("third_eye", 0.04, hc + V((0, -0.232, 0.06)), glow, (1.3, 0.5, 1.0)),
          _flat(ck.tube("beard", hc + V((0, -0.17, -0.14)), hc + V((0, -0.24, -0.52)), 0.1, 0.012, beard, 6)), mk.blob("moustache", 0.07, hc + V((0, -0.22, -0.1)), beard, (1.7, 0.6, 0.45), 1))
    P.add("head", _cut(ck.ball("hood", 0.285, hc + V((0, 0.05, 0.02)), robe, (1.0, 1.0, 1.04)), lambda q: q.y > hc.y - 0.06 or q.z > hc.z + 0.2))
    hatM = {"cover": m("hat_cover", BOOK_COVERS[0], 0.7), "paper": paper, "ink": ink, "gilt": gilt, "ribbon": ribbon}
    P.add("head", _book("hat", hc + V((0, 0.0, 0.3)), 0.0, math.radians(-16), 0.36, hatM, True))
    # ---------------- braços: mangas em sino ; cajado com a lanterna de páginas (+X) ----------------
    for bone, sx in (("arm_r", 1), ("arm_l", -1)):
        sh, el, wr = V((sx * 0.38, 0.0, 1.82)), V((sx * 0.5, -0.04, 1.5)), V((sx * 0.5, -0.36, 1.38))
        fd = (wr - el).normalized()
        P.add(bone, ck.tube("upper%d" % sx, sh, el, 0.1, 0.1, robe, 8), ck.ball("elbow%d" % sx, 0.1, el, robe), _flat(ck.tube("sleeve%d" % sx, el, wr, 0.1, 0.2, robe, 8)),
              _flat(ck.tube("sleeve_in%d" % sx, wr - fd * 0.06, wr + fd * 0.012, 0.185, 0.185, paper, 8)), ck.tube("sleeve_trim%d" % sx, wr - fd * 0.02, wr + fd * 0.01, 0.205, 0.205, gilt, 8),
              ck.ball("hand%d" % sx, 0.075, wr + fd * 0.07, skin))
        P.add(bone, lm._band("sleeve_drop%d" % sx, [wr + V((0, 0.02, -0.16)), wr + V((0, 0.1, -0.4)), wr + V((0, 0.16, -0.62))], [0.26, 0.2, 0.03], 0.02, robe_d, (1, 0, 0)))
    sx_, sy_ = 0.5, -0.45
    top = V((sx_, sy_, 2.6))
    P.add("arm_r", ck.tube("staff", (sx_, sy_, 0.28), (sx_, sy_, 2.42), 0.04, 0.035, wood, 7), ck.tube("staff_foot", (sx_, sy_, 0.28), (sx_, sy_, 0.4), 0.05, 0.045, gilt, 7))
    for z in (1.0, 1.9, 2.36):
        P.add("arm_r", ck.tube("staff_ring%.1f" % z, (sx_, sy_, z), (sx_, sy_, z + 0.05), 0.052, 0.052, gilt, 7))
    P.add("arm_r", lk.lantern(ck, "plantern", top, 0.19, {"gold": gilt, "glow": glow}), ck.ball("plantern_halo", 0.1, top, glow, (1.3, 1.3, 1.5)))
    for k in range(4):                                     # quatro páginas em pé em volta da chama
        a = math.tau * k / 4
        o = V((c(a), s(a), 0))
        P.add("arm_r", sheet("lpage%d" % k, top + o * 0.2, V((-o.y, o.x, 0)), (0, 0, 1), 0.22, 0.34, paper if k % 2 else paper_d, 2, 0.012))
    for k, (dx, ln) in enumerate(((0.12, 0.5), (-0.1, 0.38))):   # tiras de papel penduradas
        q = top + V((dx, 0.1, -0.2))
        P.add("arm_r", lm._band("ltag%d" % k, [q, q + V((0.02, 0.05, -ln * 0.5)), q + V((-0.02, 0.1, -ln))], [0.08, 0.08, 0.07], 0.012, paper, (1, 0, 0)))
    # ---------------- a página grande (page) ----------------
    pc = V(SELEN_PAGE_AT)
    P.add("page", sheet("bigpage", pc, (1, 0, 0), (0, 0.3, 1), 0.72, 0.96, paper, 2, 0.02, True))
    n_ = V((1, 0, 0)).cross(V((0, 0.3, 1)).normalized()).normalized()
    for sd in (-1, 1):                                     # sinal aceso no meio da página (as duas faces)
        cc_ = pc + n_ * sd * 0.02
        P.add("page", _flat(ck.tube("sigil%d" % sd, cc_ - n_ * 0.008, cc_ + n_ * 0.008, 0.2, 0.2, glow, 6)), _flat(ck.tube("sigil_in%d" % sd, cc_ + n_ * sd * 0.002 - n_ * 0.01, cc_ + n_ * sd * 0.002 + n_ * 0.01, 0.11, 0.11, ink, 3)))
    P.add("page", _flat(ck.blade("page_curl", pc + V((0.36, 0.14, 0.46)), pc + V((0.2, 0.02, 0.34)), 0.2, 0.02, paper_d, (1, 0, 1), 0.5)))
    # ---------------- cinco livros em volta (orbit) ----------------
    for i in range(5):
        a = math.tau * (i + 0.25) / 5
        at = V((c(a) * SELEN_ORBIT_R, s(a) * SELEN_ORBIT_R, SELEN_ORBIT_Z + 0.12 * (i % 2)))
        bM = {"cover": m("cover%d" % i, BOOK_COVERS[i], 0.7), "paper": paper, "ink": ink, "gilt": gilt, "ribbon": ribbon}
        P.add("orbit", _book("book%d" % i, at, a + math.pi / 2, math.radians(24 if i % 2 == 0 else 14), 0.4 if i % 2 == 0 else 0.44, bM, i % 2 == 0))
        for k in range(2):                                 # páginas soltas atrás de cada livro
            a2 = a - 0.3 - 0.24 * k
            q = V((c(a2) * (SELEN_ORBIT_R - 0.04), s(a2) * (SELEN_ORBIT_R - 0.04), SELEN_ORBIT_Z + 0.16 - 0.14 * k))
            P.add("orbit", sheet("loose%d_%d" % (i, k), q, (-s(a2), c(a2), 0.3), (c(a2) * 0.4, s(a2) * 0.4, 1), 0.16, 0.22, paper if k else paper_d, 2, 0.01))
    P.finish(arm, cid)
    _selen_clips(arm, cid)
    return arm


def _selen_clips(arm, cid):
    L = lambda b, seq: [K(k[0], k[1]) for k in limb(b, seq)]
    R = lambda seq: [K(f, rot) for f, rot in seq]
    O = lambda seq: [K(f, r(0, yaw), p(up, fwd), sc) for f, yaw, up, fwd, sc in seq]        # livros: (quadro, giro°, sobe, frente, escala)

    def fx(g):
        if g == "ground":           # os livros descem e fecham em volta dos pés
            return {"orbit": O([(5, 20, 0.3, 0, 1.05), (8, 40, 0.4, 0, 1.1), (10, 90, -0.9, 0, 0.8), (14, 110, -0.85, 0, 0.8), (18, 60, -0.2, 0, 0.95), (22, 0, 0, 0, 1.0)]),
                    "page": [K(8, r(-10), p(0.1)), K(10, r(20), p(-0.1, 0.1)), K(16, r(4))]}
        if g == "shout":
            return {"orbit": O([(4, -10, 0, 0, 0.9), (7, 30, 0.3, 0, 1.25), (10, 50, 0.34, 0, 1.3), (13, 70, 0.3, 0, 1.25), (18, 30, 0.06, 0, 1.05), (22, 0, 0, 0, 1.0)]),
                    "page": [K(7, r(-14), p(0.14), 1.2), K(13, r(-14), p(0.14), 1.2), K(18, r(-2))]}
        if g == "spin":             # a volta do corpo arrasta os livros mais uma volta
            return {"orbit": O([(4, -30, 0, 0, 1.0), (8, 120, 0.1, 0, 1.15), (12, 300, 0.1, 0, 1.15), (16, 370, 0.04, 0, 1.05), (20, 360, 0, 0, 1.0), (24, 360, 0, 0, 1.0)])}
        if g == "brace":            # os livros fecham em escudo à frente
            return {"orbit": O([(6, 0, 0.1, 0.5, 0.6), (12, 0, 0.1, 0.5, 0.6), (16, 0, 0, 0.1, 0.9), (18, 0, 0, 0, 1.0)])}
        if g == "lunge":
            return {"orbit": O([(3, 0, 0, -0.2, 0.9), (5, 20, 0, 0.7, 0.8), (8, 24, 0, 0.6, 0.8), (14, 6, 0, 0.1, 0.95), (20, 0, 0, 0, 1.0)])}
        return {}

    G, base = _upright({"lift": 0.25, "fx": fx})
    fr8 = list(range(1, 96, 8)) + [96]
    idle = {"body": _loop(96, 8, lambda ph: (r(1.5 * s(ph * 2 + 0.5), 3 * s(ph * 2), 1.2 * s(ph * 2 + 1.1)), Z0)),
            "head": _loop(96, 8, lambda ph: (r(3 * s(ph * 2 + 0.7), 5 * s(ph * 2)), Z0)),
            "arm_r": _loop(96, 8, lambda ph: (r(-3 - 2 * s(ph * 2 + 1.0)), Z0)), "arm_l": _loop(96, 8, lambda ph: (r(-14 - 6 * s(ph * 2 + 2.2), 0, 6), Z0)),
            "page": _loop(96, 8, lambda ph: (r(4 * s(ph * 2), 6 * s(ph * 2 + 1)), p(0.05 * s(ph * 2 + 0.4)))),
            "orbit": [K(f, r(0, 360.0 * (f - 1) / 95.0), p(0.05 * s((f - 1) / 95 * math.tau * 2))) for f in fr8]}     # uma volta inteira em 4 s (os livros são diferentes)
    run = {"body": _loop(16, 2, lambda ph: (r(9 + 1.5 * s(ph), 0, 2 * c(ph)), Z0)), "head": _loop(16, 2, lambda ph: (r(-5, 0, -2 * c(ph)), Z0)),
           "arm_r": _loop(16, 2, lambda ph: (r(-8 + 3 * s(ph)), Z0)), "arm_l": _loop(16, 2, lambda ph: (r(-20 + 8 * s(ph + 1.2), 0, 8), Z0)),
           "page": _loop(16, 2, lambda ph: (r(-16 + 4 * s(ph)), p(0.03 * s(ph), -0.12))),
           "orbit": _loop(16, 2, lambda ph: (r(-5), p(0.04 * s(ph), -0.1))),
           "tail": _loop(16, 2, lambda ph: (r(0, 3 * s(ph)), Z0))}
    # cast (10): Portal — o cajado risca um círculo à frente e os livros fecham o anel diante dele
    portal = {"root": [K(10, Z0, p(0.02, 0.04)), K(22, Z0, p(0.02, 0.04)), K(28)],
              "body": R([(3, r(-4, -14)), (6, r(2, 6)), (10, r(8, 14)), (18, r(8, 12)), (24, r(2)), (28, r(0))]),
              "head": R([(3, r(-6, 8)), (10, r(6, -10)), (18, r(6, -8)), (24, r(0))]),
              "arm_r": L("arm_r", [(3, -50, 34), (5, -104, 16), (7, -96, -24), (9, -52, -8), (10, -78, 8), (18, -76, 8), (24, -20), (28, 0)]),
              "arm_l": L("arm_l", [(3, -30, 30), (6, -70, 50), (10, -92, 20), (18, -90, 22), (24, -24, 8), (28, 0)]),
              "orbit": O([(4, -20, 0, -0.1, 1.05), (7, 60, 0.1, 0.4, 0.8), (10, 144, 0.16, 1.05, 0.52), (14, 216, 0.16, 1.08, 0.52), (18, 288, 0.16, 1.05, 0.52), (24, 350, 0.04, 0.2, 0.9),
                          (28, 360, 0, 0, 1.0)]),
              "page": [K(6, r(-8), p(0.06)), K(10, r(10), p(0.0, 0.1)), K(18, r(10), p(0.0, 0.1)), K(24, r(0))]}
    # cast_channel (14): A Página Final — os braços sobem, a página vem para cima da cabeça, vira de frente e cresce; os livros giram alto
    final = {"root": [K(8, Z0, p(0.03)), K(14, Z0, p(0.06)), K(34, Z0, p(0.06)), K(40)],
             "body": R([(4, r(8)), (8, r(-4)), (14, r(-12)), (24, r(-13, 0, 2)), (34, r(-12, 0, -2)), (40, r(0))]),
             "head": R([(4, r(10)), (14, r(-22)), (34, r(-22)), (40, r(0))]),
             "arm_r": L("arm_r", [(4, -20, 10), (8, -80, 20), (14, -150, 26), (24, -154, 30), (34, -150, 26), (40, 0)]),
             "arm_l": L("arm_l", [(4, -20, 10), (8, -90, 30), (14, -158, 30), (24, -162, 34), (34, -158, 30), (40, 0)]),
             "page": [K(4, r(6), p(0.0)), K(8, r(-10), p(0.3, 0.2), 1.2), K(14, r(-34), p(0.7, 0.62), 1.85), K(24, r(-36, 6), p(0.78, 0.64), 2.0), K(34, r(-34, -6), p(0.7, 0.62), 1.85),
                      K(38, r(-6), p(0.1, 0.1), 1.1), K(40)],
             "orbit": O([(4, 0, 0, 0, 0.95), (8, 90, 0.5, 0, 0.9), (14, 270, 1.0, 0, 0.78), (24, 630, 1.1, 0, 0.74), (34, 990, 1.0, 0, 0.78), (38, 1070, 0.2, 0, 0.96), (40, 1080, 0, 0, 1.0)])}
    # die: os livros caem fechando a roda, a página desce e pousa, ele se curva sobre o cajado e o manto assenta
    die = {"body": [K(4, r(-8, 0, -4)), K(10, r(6, 0, 4)), K(18, r(26), p(-0.34)), K(23, r(36), p(-0.62)), K(26, r(34), p(-0.6)), K(29, r(35), p(-0.61))],
           "head": R([(4, r(-14, 8)), (10, r(10, -10)), (18, r(26)), (23, r(30, 0, 8)), (29, r(28, 0, 8))]),
           "arm_r": L("arm_r", [(4, -30, 10), (10, -16, 24), (18, -10, 52), (23, -6, 76), (29, -6, 75)]),
           "arm_l": L("arm_l", [(4, -60, 40), (10, -20, 20), (18, 10, 12), (23, 20, 10), (29, 20, 10)]),
           "robe": [K(10), K(18, Z0, Z0, (1.06, 0.74, 1.06)), K(23, Z0, Z0, (1.14, 0.54, 1.14)), K(29, Z0, Z0, (1.14, 0.54, 1.14))],
           "page": [K(4, r(10), p(0.1)), K(10, r(-20, 20), p(-0.1, -0.1)), K(18, r(-50, 50), p(-0.9, -0.3)), K(24, r(-72, 70), p(-2.0, -0.5)), K(29, r(-72, 70), p(-2.0, -0.5))],
           "orbit": O([(4, 20, 0.14, 0, 1.08), (10, 60, 0.0, 0, 1.0), (16, 90, -0.6, 0, 0.96), (22, 108, -1.22, 0, 0.94), (25, 110, -1.16, 0, 0.94), (29, 110, -1.2, 0, 0.94)])}
    base.update({"idle": (idle, 96), "run": (run, 16), "die": (die, 32)})
    _finish_clips(arm, cid, G, {"cast": (portal, 10, 28), "cast_channel": (final, 14, 40)}, base)


BUILDERS = {
    "mob_tdg_frost_final": frost_wyrm,
    "mob_tdg_frost_secret": first_abbot,
    "mob_tdg_ship_final": captain_morwen,
    "mob_tdg_ship_secret": the_widow,
    "mob_tdg_library_final": archmage_selen,
}
HUMANOIDS = set()                   # todos de peças rígidas (lp.export_glb)
