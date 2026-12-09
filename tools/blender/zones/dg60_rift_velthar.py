"""Cripta Profunda de Vel'Thar (`rift_velthar`, pacote M3; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3.2): a Fenda
do Ato I refeita em masmorra grande do 60. O build_dg60.py carrega este arquivo sozinho (RID, ENTRY, DRESS).

Desenho (x, z do jogo; z positivo = sul): CATEDRAL ENTERRADA. A chegada cai no sudoeste; a ala A dá a volta pelos ossários
do oeste e volta à Caserna do Capitão de Ossos (atalho 1 até a chegada); a Capela das Velas Negras (evento) no eixo; o
Cruzeiro (bifurcação) no centro: ala B pelo oeste (capela do luto, a Viúva Lamentosa) e ala C pelo leste (galeria dos
ataúdes, o Conde Vargo), as duas dão no salão do Selo; a ala D desce pelo nordeste até o Ossário-Mor do Senhor da Cripta
(atalho 2 volta ao Selo); a Galeria dos Reis (antessala) e a Sala do Trono do Lich-Rei na cabeceira noroeste.

Visual: o da Fenda de Vel'Thar (rift_dress.velthar): pedra cinza-violeta, lápides, sarcófagos, colunas, chama fria (violeta
em Vel'Thar, azul no trono do Lich) + a assinatura da Fenda (fendas jade, o rasgo, o selo). Chão: só tons do próprio chão.

Evento "Velas Negras" (`kind: "candles"`): `braziers` = as 5 velas negras (pentagrama a meio raio, SEM colisor: o grupo
chega nelas e acende com F); `spots` = as bocas de nicho na borda por onde entram as levas de mortos.
"""
import math

RID = "rift_velthar"
FLOOR = (0.44, 0.42, 0.47)           # = build_rifts.RIFTS["rift_velthar"]["floor"] (loading_art.ZONES espelha ground = x0,8)

ENTRY = {
    "name": "Cripta Profunda de Vel'Thar", "seed": 113, "dress": "cripta_profunda",
    "rock": (0.3, 0.28, 0.34), "floor": FLOOR, "top": (0.22, 0.2, 0.26), "glow": (0.75, 0.55, 0.95),
    "rift": {"boss": "count_vargo", "guardian": "lich_king", "act": 1, "music": "masmorra",
             "ambient": (0.7, 0.64, 0.86), "sun": 0.6, "mission_mobs": {"necromancer": "cultist"},
             "object_halls": ["atrio", "a1", "a2", "b1", "b2", "c1", "c2"]},
    "halls": {
        "entrada": (-20, 118, 11, "entry"),
        "atrio": (-64, 106, 12, "trash"),
        "a1": (-98, 78, 12, "trash"),
        "a2": (-88, 36, 12, "trash"),
        "boss1": (-46, 56, 18, "boss"),
        "evento": (2, 64, 19, "event"),
        "fork": (6, 20, 13, "fork"),
        "b1": (-36, 4, 12, "trash"),
        "b2": (-78, -10, 12, "trash"),
        "boss2": (-46, -38, 18, "boss"),
        "c1": (46, 50, 12, "trash"),
        "c2": (90, 40, 12, "trash"),
        "boss3": (58, 6, 18, "boss"),
        "selo": (6, -28, 12, "seal"),
        "d1": (44, -52, 12, "trash"),
        "d2": (54, -96, 12, "trash"),
        "boss4": (8, -92, 18, "boss"),
        "antecamara": (-36, -104, 14, "antechamber"),
        "final": (-78, -86, 20, "final"),
    },
    "themes": {"atrio": "colunata", "a1": "ossario", "a2": "nichos", "b1": "capela", "b2": "velas", "c1": "lapides", "c2": "ataudes",
               "d1": "ossario", "d2": "velas"},
    "edges": [("entrada", "atrio"), ("atrio", "a1"), ("a1", "a2"), ("a2", "boss1"), ("boss1", "evento"), ("evento", "fork"),
              ("fork", "b1"), ("b1", "b2"), ("b2", "boss2"), ("boss2", "selo"),
              ("fork", "c1"), ("c1", "c2"), ("c2", "boss3"), ("boss3", "selo"),
              ("fork", "selo"), ("selo", "d1"), ("d1", "d2"), ("d2", "boss4"), ("boss4", "antecamara"), ("antecamara", "final"),
              ("boss1", "entrada"), ("boss4", "selo")],
    "bends": {"entrada>atrio": 0.08, "boss1>entrada": 0.08},
    "seal": ("selo", "d1"),
    "shortcuts": [("boss1", "entrada", 1), ("boss4", "selo", 4)],
    "event": {"hall": "evento", "kind": "candles"},
    "route": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo", "fork",
              "c1", "c2", "boss3", "selo", "d1", "d2", "boss4", "antecamara", "final"],
    "one_wing": ["entrada", "atrio", "a1", "a2", "boss1", "evento", "fork", "b1", "b2", "boss2", "selo",
                 "d1", "d2", "boss4", "antecamara", "final"],
    "packs": [
        ("entrada>atrio", [("skeleton", 3)], None),                              # aquecimento (sem notável)
        ("atrio", [("skeleton", 2), ("skel_archer", 2)], None),
        ("atrio>a1", [("rot_ghoul", 4)], None),                                  # ala A (Capitão de Ossos): a guarda de ossos
        ("a1", [("skeleton", 4)], None),
        ("a1>a2", [("skel_guard", 3)], "cultist"),
        ("a2", [("skel_archer", 3)], "citadel_adept"),
        ("a2>boss1", [("skel_guard", 4)], "cultist"),
        ("fork", [("citadel_knight", 3)], "citadel_adept"),                      # guarda do Cruzeiro
        ("fork>b1", [("ghost", 4)], "cultist"),                                  # ala B (Viúva Lamentosa): espectros
        ("b1", [("wraith", 3)], "citadel_adept"),
        ("b1>b2", [("ghost", 4)], "cultist"),
        ("b2", [("wraith", 3)], "citadel_adept"),
        ("b2>boss2", [("ghost", 3)], "cultist"),
        ("fork>c1", [("rot_ghoul", 4)], "cultist"),                              # ala C (Conde Vargo): carniçais e horrores
        ("c1", [("citadel_horror", 3)], "citadel_adept"),
        ("c1>c2", [("ghoul", 4)], "cultist"),
        ("c2", [("rot_ghoul", 4)], "citadel_adept"),
        ("c2>boss3", [("citadel_horror", 3)], "cultist"),
        ("selo>d1", [("citadel_knight", 4)], "citadel_adept"),                   # ala D (Senhor da Cripta)
        ("d1", [("golem", 3)], "cultist"),
        ("d1>d2", [("citadel_horror", 3)], "citadel_adept"),
        ("d2", [("skel_guard", 4)], "cultist"),
        ("d2>boss4", [("golem", 3)], "citadel_adept"),
        ("boss4>antecamara", [("citadel_knight", 4)], "citadel_adept"),          # antessala: 3 bandos de elite
        ("antecamara", [("citadel_horror", 4)], "cultist"),
        ("antecamara>final", [("citadel_knight", 4)], "citadel_adept"),          # guarda de honra do Lich-Rei
    ],
    "bosses": [("boss1", "bone_captain"), ("boss2", "wailing_widow"), ("boss3", "count_vargo"),
               ("boss4", "crypt_lord"), ("final", "lich_king")],
    "shot_packs": ("p01", "p09", "p16", "p21", "p26"),
}


# cores (as da Fenda de Vel'Thar: rift_dress.V_*)
BREU = (0.13, 0.12, 0.17)            # fundo de nicho / cera negra
WIDOW = (0.7, 0.84, 1.0)             # chama pálida da Viúva
VEIL = (0.6, 0.62, 0.74)             # pano de luto
WOOD = (0.36, 0.29, 0.3)
BONE = (0.9, 0.87, 0.78)
SEAMS = {"entry": 3, "trash": 3, "event": 5, "fork": 3, "boss": 5, "seal": 4, "antechamber": 4, "final": 7}
CANDLES_N, CANDLES_FRAC = 5, 0.5     # as Velas Negras: pentagrama a meio raio do salão do evento


def cripta_profunda(z, halls, edges, ctx):
    import act3_dress as a3
    import act5_dress as a5
    import rift_dress as rd
    import throne_dress as th
    from act3_dress import P, opposite, stains
    from act4_dress import loc
    from mathutils import Vector
    from zone_lib import along

    wtang = a3.tang
    ST, STD, STL = rd.V_STONE, rd.V_STONE_D, rd.V_STONE_L
    d, h, T = rd.begin(z, halls, edges, 1709)
    rnd = d.rnd
    rock = tuple(z.M["cliff_rock"].diffuse_color[:3])
    m_st, m_std, m_stl = d.m("cripta_pedra", ST), d.m("cripta_pedra_e", STD), d.m("cripta_pedra_c", STL)
    m_iron, m_breu, m_bone = d.m("cripta_ferro", rd.V_IRON), d.m("cripta_breu", BREU), d.m("osso", BONE)

    # ---------------------------------------------------------------- peças
    def candle(p, hh=1.8, s=1.0, col=rd.V_SOUL, key="velthar", solid=0.5):
        rd.soul_candle(d, p, hh, col, key, s)
        if solid:
            d.solid(p[0], p[1], solid, solid, 2.0)

    def niche(p, a, k=0, open_=False):
        """Nicho de sepultura na parede: moldura de pedra, fundo escuro, a ponta do caixão ou uma caveira."""
        rot = wtang(a)
        d.box("nicho", m_std, p, (2.5, 2.7, 1.3), rot, 0.0)
        d.box("nicho", m_stl, loc(p, rot, 0.0, 0.2), (2.9, 0.26, 1.5), rot, 2.7)
        d.box("nicho", m_stl, loc(p, rot, 0.0, 0.3), (2.9, 0.3, 1.4), rot, 0.0)
        d.box("nicho", m_breu, loc(p, rot, 0.0, 0.62), (1.7, 1.9, 0.12), rot, 0.4)
        if open_:
            return
        if k % 3 == 0:
            d.rock("nicho", m_bone, loc(p, rot, 0.0, 0.7), 0.26, 0.55, 0.85)
            d.box("nicho", m_bone, loc(p, rot, 0.0, 0.72), (0.9, 0.08, 0.1), rot, 0.48)
        else:
            d.box("nicho", d.m("cripta_banco", WOOD), loc(p, rot, 0.0, 0.7), (1.0, 0.7, 0.14), rot, 0.45, (0, 0))
            d.box("nicho", m_iron, loc(p, rot, 0.0, 0.78), (0.12, 0.5, 0.04), rot, 0.55)
            d.box("nicho", m_iron, loc(p, rot, 0.0, 0.78), (0.4, 0.1, 0.04), rot, 0.85)

    def coffin(p, a, solid=True):
        """Ataúde de pé encostado na parede."""
        rot = wtang(a)
        d.box("ataude", m_std, p, (1.4, 3.0, 0.8), rot, 0.0, (-6, 0))
        d.box("ataude", m_stl, loc(p, rot, 0.0, 0.45), (1.0, 2.5, 0.12), rot, 0.2, (-6, 0))
        if solid:
            d.solid(p[0], p[1], 1.5, 1.5, 3.0)

    def urn(p, s=1.0):
        d.cyl("urna", m_std, p, 0.2 * s, 0.34 * s, 0.4 * s, 0.0, 6)
        d.cyl("urna", m_st, p, 0.34 * s, 0.16 * s, 0.4 * s, 0.4 * s, 6)

    def pilaster(p, a, hh=3.0):
        rot = wtang(a)
        d.box("pilastra", m_std, p, (1.2, hh, 1.0), rot, 0.0)
        d.box("pilastra", m_stl, p, (1.5, 0.3, 1.2), rot, 0.0)
        d.box("pilastra", m_stl, p, (1.5, 0.26, 1.2), rot, hh)

    def gate(pos, t, width, floor_dark, hh=3.0, L=8.0):
        """Porta que a sim fecha (como o dg60_dress.door_gate, na pedra da cripta): dois batentes, capitel claro, uma chama de
        alma em cada um; o colisor oculto segue `L` m para dentro da rocha."""
        t = Vector(t)
        n = Vector((-t.y, t.x))
        rot = along(n.x, n.y)
        for s_ in (-1, 1):
            inner = Vector(pos) + n * s_ * (width * 0.5 + 0.6)
            d.box("porta", m_std, (inner.x, inner.y), (1.2, hh, 1.6), rot, 0.0)
            d.box("porta", m_stl, (inner.x, inner.y), (1.5, 0.26, 1.9), rot, hh)
            d.cyl("porta", d.m("glow_espirito_velthar", rd.V_SOUL), (inner.x, inner.y), 0.22, 0.0, 0.6, hh + 0.26, 5)
            far = Vector(pos) + n * s_ * (width * 0.5 + L * 0.5)
            d.box("porta", m_std, (far.x, far.y), (L, hh * 0.8, 1.2), rot, 0.0)
            z.ob("wall", round(far.x, 2), round(far.y, 2), (L, hh, 1.8), rot, visible=False)
            d.reserve(inner.x, inner.y, 2.0)
        a_, b_ = Vector(pos) - n * (width * 0.5), Vector(pos) + n * (width * 0.5)
        d.strip("porta_soleira", floor_dark, [a_, Vector(pos), b_], 0.8, rd.Y_CRACK, 0.15)
        d.reserve(pos[0], pos[1], width * 0.5 + 0.5)

    def flags(name, n, hh=4.6, col=rd.V_CLOTH):
        for (p, a) in h.rim(name, n, 1.02, 1.04, 0.5):
            d.flag(p, col, hh, wtang(a), pole=rd.V_IRON, tatter=True, w=1.1, drop=hh * 0.45)

    def lights(name, n, k0=0.86, k1=0.9, hh=1.9, s=1.2, col=rd.V_SOUL, key="velthar"):
        for (p, a) in h.rim(name, n, k0, k1, 0.5):
            if h.put(p, 0.6):
                candle(p, hh, s, col, key)

    # ---------------------------------------------------------------- reservas e a assinatura da Fenda
    for q in ctx["packs"]:                                      # onde nasce bando nada colide
        d.reserve(q[0], q[1], 5.5)
    ev = ctx["event"]
    eroom = halls[ev["hall"]]
    ex, ey = eroom["pos"]
    ems = h.mouths(ev["hall"])
    off = math.degrees(ems[0]) + 180.0 / CANDLES_N              # as velas ficam fora do eixo das duas portas
    ev["braziers"] = [[round(q[0], 2), round(q[1], 2)] for q in (P((ex, ey), eroom["r"] * CANDLES_FRAC, off + 360.0 * k / CANDLES_N) for k in range(CANDLES_N))]
    for q in ev["spots"]:
        d.reserve(q[0], q[1], 2.0)
    for q in ev["braziers"]:
        d.reserve(q[0], q[1], 2.2)
    objs, onames = [], []
    for name in ctx["object_halls"]:                            # pousos dos objetos de missão (só antes do selo)
        room = halls[name]
        for deg in th._far_angles(h, name, 2, 15.0, 80.0):
            q = P(room["pos"], room["r"] * 0.56, deg)
            q = (round(q[0], 1), round(q[1], 1))
            rd.object_pad(d, q, T[name])
            objs.append([q[0], q[1]])
            onames.append(name)
    info = {"objects": objs, "object_halls": onames}
    ent = ctx["entry_hall"]
    e = ctx["echo"]
    d.blob("eco", T[ent][0], e, 1.9, rd.Y_PAD, 0.06, 20)
    d.arc("eco", T[ent][1], e, 1.9, 0.0, math.tau, 0.24, rd.Y_PAD + 0.0003, 0.1, 1.0)
    d.reserve(e[0], e[1], 2.2)
    lan = ctx["lantern"]
    rd.jade_lantern(d, lan, STD)
    d.solid(lan[0], lan[1], 0.7, 0.7, 2.0)
    out = Vector(ctx["out"])
    back = Vector(ctx["exit"]) + out * 2.4
    rd.tear(d, (back.x, back.y), along(-out.y, out.x), rock)
    rd.seal_gate(z, d, ctx["seal_pos"], ctx["seal_t"], ctx["seal_w"], STD, STL, T[ctx["seal_hall"]][1])
    for name, room in halls.items():
        for (p, a) in h.rim(name, SEAMS[room["role"]], 0.95, 0.98, 0.5):
            rd.seam(d, p, a + math.pi + rnd.uniform(-0.45, 0.45), room["r"] * rnd.uniform(0.3, 0.55), T[name][1])
            rd.shard(d, P(room["pos"], room["r"] * 1.03, math.degrees(a)), rnd.uniform(0.9, 1.5), 3, rock)
    keep = [Vector(ctx["seal_pos"])] + [Vector(q[0]) for q in ctx["doors"]]
    for name, poly in z.road_polys.items():
        for i in range(5, len(poly) - 5, 11):
            t = (poly[i + 1] - poly[i - 1]).normalized()
            nrm = Vector((-t.y, t.x)) * rnd.choice((-1, 1))
            if any((poly[i] - Vector(r["pos"])).length < r["r"] + 1.5 for r in halls.values()):
                continue
            if any((poly[i] - q).length < 5.0 for q in keep):
                continue
            st = poly[i] + nrm * 3.3
            rd.seam(d, (st.x, st.y), math.atan2(-nrm.y, -nrm.x) + rnd.uniform(-0.5, 0.5), rnd.uniform(3.0, 5.5), T[ent][1], 0.17, False)
            if rnd.random() < 0.5:
                rd.shard(d, (st.x + nrm.x * 0.5, st.y + nrm.y * 0.5), rnd.uniform(0.7, 1.1), 2, rock)
    for (pos, t, width) in ctx["doors"]:
        near = min(halls, key=lambda n: (Vector(halls[n]["pos"]) - Vector(pos)).length - halls[n]["r"])
        gate(pos, t, width, T[near][1])
    # ---------------------------------------------------------------- o que todo salão tem
    big = ("boss", "final", "event")
    for name, room in halls.items():
        stains(d, h, name, room, int(room["r"] * (0.4 if room["role"] in big else 0.8)), "laje", 0.06, 1.0, 2.4)
        if room["role"] in big or room["role"] == "antechamber":
            for (p, a) in th.wall_pts(h, name, int(room["r"] * 0.9)):
                pilaster(p, a, rnd.uniform(2.8, 3.4))
        else:
            for (p, a) in th.wall_pts(h, name, int(room["r"] * 1.4), 1.3, 0.42):
                rd.tombstone(d, p, wtang(a), rnd.uniform(1.3, 2.3), rnd.uniform(0.9, 1.2))

    def side(q, ang):
        k = rnd.random()
        if k < 0.34:
            rd.soul_candle(d, q, rnd.uniform(1.5, 1.9))
        elif k < 0.58:
            rd.tombstone(d, q, math.degrees(-ang) + rnd.uniform(-12, 12), rnd.uniform(1.0, 1.5), 0.8)
        elif k < 0.8:
            d.bones(q, rnd.randint(3, 5), 0.8)
        else:
            urn(q, rnd.uniform(0.9, 1.3))
    h.corridor(side, every=3.2)
    # ---------------------------------------------------------------- chegada, cruzeiro, selo, antessala
    for name, room in halls.items():
        role = room["role"]
        x, y = room["pos"]
        r = room["r"]
        if role == "entry":
            lights(name, 4, 0.8, 0.86, 2.1, 1.3)
            flags(name, 6)
        elif role == "fork":                                    # o Cruzeiro: anel, 4 colunas e chamas
            h.rings(name, T[name], (0.55,), y=a3.RING_Y, w=0.26)
            for k in range(6):
                p = P((x, y), r * 0.8, 60.0 * k + 30.0)
                if h.put(p, 0.9):
                    rd.column(d, p, 3.4, 1.0, broken=k == 2)
            lights(name, 4, 0.9, 0.93)
            flags(name, 8)
        elif role == "seal":                                    # salão do Selo: anel e menires de runa
            h.rings(name, T[name], (0.6,), y=a3.RING_Y, w=0.26)
            for (p, a) in h.rim(name, 6, 0.88, 0.92, 0.55):
                if h.put(p, 0.8):
                    d.standing_stone(p, rnd.uniform(2.6, 3.2), STD, rune=rd.V_SOUL, g="obelisco", lean=3.0)
                    d.solid(p[0], p[1], 1.2, 1.2, 3.0)
        elif role == "antechamber":                             # Galeria dos Reis: sarcófagos reais de pé, chama azul
            h.rings(name, T[name], (0.62,), y=a3.RING_Y, w=0.26)
            for j, (p, a) in enumerate(h.rim(name, 12, 0.9, 0.93, 0.5)):
                if not h.put(p, 1.0):
                    continue
                if j % 2:
                    coffin(p, a)
                else:
                    candle(p, 2.2, 1.3, rd.V_LICH, "lich")
            flags(name, 8, 5.0)
    # ---------------------------------------------------------------- salões de bando: um tema por salão
    for name, theme in ctx["themes"].items():
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        if theme == "colunata":                                 # colunas em roda e lápides
            for k in range(8):
                p = P((x, y), r * 0.74, 45.0 * k + 22.5)
                if h.put(p, 0.9):
                    rd.column(d, p, 3.4, 1.0, broken=k % 4 == 1)
            lights(name, 4, 0.9, 0.93)
        elif theme == "ossario":                                # poço de ossos fosco no miolo, sarcófagos em volta
            d.blob("ossario", T[name][1], (x, y), 3.4, 0.0228, 0.16, 22)
            d.arc("ossario", T[name][0], (x, y), 3.7, 0.0, math.tau, 0.5, 0.0231, 0.3, 1.2)
            for k in range(7):
                d.bones(P((x, y), rnd.uniform(0.4, 2.6), rnd.uniform(0, 360)), rnd.randint(3, 6), 0.9, skull=k % 2 == 0)
            for j, (p, a) in enumerate(h.rim(name, 10, 0.8, 0.85, 0.5)):
                if h.put(p, 1.5):
                    rd.sarcophagus(d, p, wtang(a), 1.0, ajar=j % 3 == 0)
                    d.solid(p[0], p[1], 2.4, 2.4, 1.0)
                    if j % 2:
                        d.bones(loc(p, wtang(a), 0.0, 1.5), 3, 0.6)
            lights(name, 3, 0.62, 0.68, 1.8, 1.0)
        elif theme == "nichos":                                 # parede de nichos de sepultura, urnas
            for j, (p, a) in enumerate(h.rim(name, 14, 1.03, 1.05, 0.46)):
                niche(p, a, j)
                if j % 2:
                    urn(P((x, y), r * 0.9, math.degrees(a) + 7.0), 1.2)
            lights(name, 5, 0.84, 0.88)
        elif theme == "capela":                                 # altar no fundo, bancos virados para ele, flâmulas
            back = opposite(h, name)
            bdeg = math.degrees(back)
            rot = wtang(back)
            q = P((x, y), r * 0.78, bdeg)
            d.box("capela", m_std, q, (4.4, 0.3, 2.6), rot, 0.0)
            d.box("capela", m_stl, q, (3.2, 1.1, 1.3), rot, 0.3)
            d.box("capela", d.m("cripta_veu", VEIL), q, (1.2, 0.05, 1.5), rot, 1.4)
            a5.solid_box(z, d, q[0], q[1], 4.4, 2.6, 1.4, rot)
            for s_ in (-1, 1):
                rd.soul_candle(d, loc(q, rot, s_ * 2.0, 0.0), 2.2, WIDOW, "viuva", 1.3)
                d.flag(P((x, y), r * 0.95, bdeg + s_ * 24.0), VEIL, 4.8, rot, pole=rd.V_IRON, tatter=True, w=1.1, drop=2.2)
            wood = d.m("cripta_banco", WOOD)
            for row in range(2):
                for s_ in (-1, 1):
                    p = loc(q, rot, s_ * 3.4, 3.4 + row * 2.2)
                    if h.put(p, 1.2):
                        d.box("capela", wood, p, (2.4, 0.5, 0.6), rot, 0.0)
                        d.box("capela", wood, loc(p, rot, 0.0, 0.3), (2.4, 1.0, 0.12), rot, 0.0)
                        a5.solid_box(z, d, p[0], p[1], 2.4, 0.7, 1.0, rot)
            lights(name, 5, 0.88, 0.92, 1.9, 1.2, WIDOW, "viuva")
        elif theme == "velas":                                  # abóbada de velas: feixes de chamas e cera no chão
            for j, (p, a) in enumerate(h.rim(name, 12, 0.84, 0.92, 0.5)):
                if not h.put(p, 0.9):
                    continue
                d.blob("cera", T[name][0], p, rnd.uniform(1.0, 1.5), rd.Y_PAD, 0.3, 12)
                for k in range(3):
                    q = P(p, 0.5, 120.0 * k + rnd.uniform(0, 60))
                    rd.soul_candle(d, q, rnd.uniform(0.9, 2.2), s=rnd.uniform(0.8, 1.2))
                d.solid(p[0], p[1], 1.3, 1.3, 2.0)
            flags(name, 6)
        elif theme == "lapides":                                # campo-santo: fileiras de lápides e covas abertas
            for j, (p, a) in enumerate(h.rim(name, 9, 0.62, 0.7, 0.55)):
                if h.put(p, 0.9):
                    rd.tombstone(d, p, wtang(a) + rnd.uniform(-10, 10), rnd.uniform(1.2, 1.8), 1.0)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.6)
                    d.box("cova", T[name][1], P((x, y), r * 0.5, math.degrees(a)), (1.1, 0.0004, 2.2), wtang(a), rd.Y_PAD)
            for j, (p, a) in enumerate(h.rim(name, 12, 0.86, 0.9, 0.5)):
                if h.put(p, 0.9):
                    rd.tombstone(d, p, wtang(a) + rnd.uniform(-10, 10), rnd.uniform(1.4, 2.2), 1.1)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.8)
                    if j % 3 == 0:
                        d.bones(P((x, y), r * 0.78, math.degrees(a)), 3, 0.7)
            lights(name, 3, 0.76, 0.8, 1.8, 1.0)
        elif theme == "ataudes":                                # galeria dos ataúdes de pé
            for j, (p, a) in enumerate(h.rim(name, 13, 0.9, 0.93, 0.48)):
                if not h.put(p, 1.0):
                    continue
                if j % 3 == 2:
                    candle(p, 2.0, 1.2)
                else:
                    coffin(p, a)
            flags(name, 6)
    # ---------------------------------------------------------------- Capela das Velas Negras (evento)
    name = ev["hall"]
    h.rings(name, T[name], (0.5, 0.86), y=a3.RING_Y, w=0.28)
    cps = [Vector(q) for q in ev["braziers"]]
    for k in range(CANDLES_N):                                  # o pentagrama: riscos em tom escuro do chão entre as velas
        a_, b_ = cps[k], cps[(k + 2) % CANDLES_N]
        d.strip("pentagrama", T[name][1], [a_, (a_ + b_) * 0.5, b_], 0.24, rd.Y_PAD - 0.0001, 0.1)
    wax = d.m("vela_negra", BREU)
    for q in ev["braziers"]:                                    # vela negra: castiçal baixo, SEM colisor (acende-se com F)
        rd.pads(d, T[name], [tuple(q)], 1.6, g="pouso_vela")
        d.cyl("vela_negra", m_iron, tuple(q), 0.42, 0.3, 0.16, 0.0, 8)
        d.cyl("vela_negra", m_iron, tuple(q), 0.1, 0.1, 0.5, 0.16, 6)
        d.cyl("vela_negra", m_iron, tuple(q), 0.16, 0.34, 0.12, 0.66, 8)
        d.cyl("vela_negra", wax, tuple(q), 0.2, 0.17, 0.7, 0.78, 7)
        for k in range(3):
            d.cyl("vela_negra", wax, P(q, 0.52, 120.0 * k + 40.0), 0.11, 0.09, 0.3 + 0.12 * k, 0.0, 5)
    rd.pads(d, T[name], [tuple(q) for q in ev["spots"]], 1.5, g="pouso_leva")
    for j, q in enumerate(ev["spots"]):                         # as levas saem de nichos abertos na parede
        ang = math.atan2(q[1] - ey, q[0] - ex)
        niche(P((ex, ey), eroom["r"] * 1.03, math.degrees(ang)), ang, j, open_=True)
        d.bones(P((ex, ey), eroom["r"] * 0.9, math.degrees(ang) + 5.0), 3, 0.7)
    for (p, a) in h.rim(name, 10, 0.93, 0.95, 0.5):
        if h.put(p, 0.7):
            candle(p, 2.2, 1.3)
    flags(name, 10, 5.2)
    # ---------------------------------------------------------------- chefes
    hints = []
    for (name, bid) in ctx["bosses"]:
        room = halls[name]
        x, y = room["pos"]
        r = room["r"]
        back = opposite(h, name)
        bdeg = math.degrees(back)
        brot = wtang(back)
        ring4 = [P((x, y), r * 0.6, bdeg + 45.0 + 90.0 * k) for k in range(4)]
        if bid == "bone_captain":                               # a Caserna: cavaletes de armas, ataúdes da guarda, bandeiras
            h.rings(name, T[name], (0.5, 0.8), y=a3.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 14, 0.95, 0.97, 0.45)):
                if not h.put(p, 1.0):
                    continue
                if j % 3 == 0:
                    d.weapon_rack(p, wtang(a), g="arsenal")
                    a5.solid_box(z, d, p[0], p[1], 2.0, 0.8, 1.6, wtang(a))
                elif j % 3 == 1:
                    coffin(p, a)
                else:
                    candle(p, 2.3, 1.4, solid=0.6)
            flags(name, 12, 5.6)
            rd.pads(d, T[name], ring4, 1.6)
            hints.append(rd.boss_hint(room, grave_spots=ring4, note="Capitao de Ossos: sem ponto fixo; `grave_spots` = 4 pousos pintados (sugestao para os Servos de Ossos)"))
        elif bid == "wailing_widow":                            # Capela do Luto: altar e retrato no fundo, véus, chama pálida
            h.rings(name, T[name], (0.55, 0.82), y=a3.RING_Y, w=0.3)
            q = P((x, y), r * 1.04, bdeg)
            d.box("luto", m_std, q, (5.0, 0.4, 2.4), brot, 0.0)
            d.box("luto", m_stl, q, (3.4, 1.2, 1.2), brot, 0.4)
            d.box("luto", m_iron, loc(q, brot, 0.0, -0.3), (2.2, 3.0, 0.2), brot, 1.6)
            d.box("luto", d.m("cripta_veu", VEIL), loc(q, brot, 0.0, -0.18), (1.7, 2.5, 0.08), brot, 1.85)
            for s_ in (-1, 1):
                rd.soul_candle(d, loc(q, brot, s_ * 2.1, 0.5), 2.4, WIDOW, "viuva", 1.4)
            for j, (p, a) in enumerate(h.rim(name, 14, 0.95, 0.97, 0.45)):
                if not h.put(p, 1.0):
                    continue
                if j % 2:
                    candle(p, 2.2, 1.3, WIDOW, "viuva", solid=0.6)
                else:
                    d.box("luto", d.m("cripta_banco", WOOD), p, (2.2, 0.5, 0.6), wtang(a) + rnd.uniform(-25, 25), 0.0, (0, rnd.choice((0, 18))))
                    a5.solid_box(z, d, p[0], p[1], 1.6, 0.7, 1.0, wtang(a))
            flags(name, 12, 5.4, VEIL)
            souls = ring4[:3]
            rd.pads(d, T[name], souls, 1.5)
            hints.append(rd.boss_hint(room, soul_spots=souls, note="Viuva Lamentosa: sem ponto fixo; `soul_spots` = 3 pousos pintados (sugestao para as Almas Perdidas)"))
        elif bid == "count_vargo":                              # o Cruzeiro do Conde: ataúdes de pé, chamas e o trono vazio no fundo
            h.rings(name, T[name], (0.45, 0.78), y=a3.RING_Y, w=0.3)
            for j, (p, a) in enumerate(h.rim(name, 14, 0.95, 0.97, 0.45)):
                if not h.put(p, 1.0):
                    continue
                if j % 2:
                    coffin(p, a)
                else:
                    candle(p, 2.3, 1.4, solid=0.6)
            q = P((x, y), r * 1.05, bdeg)
            d.box("trono_conde", m_std, q, (4.6, 0.4, 3.0), brot, 0.0)
            d.box("trono_conde", m_stl, loc(q, brot, 0.0, 0.2), (1.8, 0.9, 1.5), brot, 0.4)
            d.box("trono_conde", m_st, loc(q, brot, 0.0, -0.5), (2.0, 3.8, 0.4), brot, 0.4)
            d.box("trono_conde", d.m("cripta_pano", rd.V_CLOTH), loc(q, brot, 0.0, 0.3), (1.2, 0.06, 1.3), brot, 1.3)
            flags(name, 10, 5.4)
            hints.append(rd.boss_hint(room, throne=[q], note="Conde Vargo: sem ponto fixo; miolo livre; trono vazio na parede do fundo"))
        elif bid == "crypt_lord":                               # o Ossário-Mor: 6 sarcófagos grandes na parede, o monte de ossos no fundo
            h.rings(name, T[name], (0.42, 0.8), y=a3.RING_Y, w=0.3)
            tombs = []
            for k in range(6):
                deg = bdeg + 30.0 + 60.0 * k
                if any(abs(math.atan2(math.sin(math.radians(deg) - m_), math.cos(math.radians(deg) - m_))) < 0.42 for m_ in h.mouths(name)):
                    continue
                p = P((x, y), r * 0.955, deg)
                rd.sarcophagus(d, p, wtang(math.radians(deg)) + 90.0, 1.0, ajar=k % 2 == 0)
                d.solid(p[0], p[1], 2.2, 2.2, 1.0)
                tombs.append(P((x, y), r * 0.74, deg))
                d.bones(P((x, y), r * 0.86, deg + 9.0), 4, 0.8)
            rd.pads(d, T[name], tombs, 1.5)
            q = P((x, y), r * 1.06, bdeg)
            for k in range(9):
                d.rock("monte_ossos", m_bone, P(q, rnd.uniform(0.0, 2.6), rnd.uniform(0, 360)), rnd.uniform(0.5, 1.1), rnd.uniform(0.0, 1.4), 0.8)
            d.bones(P((x, y), r * 0.95, bdeg), 6, 2.2)
            for (p, a) in h.rim(name, 8, 0.95, 0.97, 0.5):
                if h.put(p, 0.8):
                    candle(p, 2.3, 1.4, solid=0.6)
            flags(name, 8, 5.4)
            hints.append(rd.boss_hint(room, thrall_tombs=tombs, note="Senhor da Cripta: sem ponto fixo; `thrall_tombs` = pousos na frente dos sarcofagos (sugestao para os Servos da Cripta)"))
        else:                                                   # Sala do Trono do Lich-Rei: obeliscos de runa azul, braseiros de alma, o trono e o filactério
            h.rings(name, T[name], (0.3, 0.55, 0.8), y=a3.RING_Y, w=0.3)
            front = P((x, y), r * 0.8, bdeg + 180.0)
            d.strip("passadeira", T[name][0], [Vector(front), Vector((x, y)), Vector(P((x, y), r * 0.8, bdeg))], 3.6, 0.0224)
            for j, (p, a) in enumerate(h.rim(name, 16, 0.94, 0.965, 0.42)):
                if not h.put(p, 1.0):
                    continue
                if j % 2:
                    d.standing_stone(p, rnd.uniform(3.4, 4.4), STD, rune=rd.V_LICH, g="obelisco", lean=3.0)
                    d.solid(p[0], p[1], 1.3, 1.3, 3.4)
                else:
                    d.brazier(p, 1.25, g="luz", fire="glow_espirito_lich", color=rd.V_LICH)
                    d.solid(p[0], p[1], 1.2, 1.2, 1.4)
            q = P((x, y), r * 1.02, bdeg)
            for k, (rr, hh) in enumerate(((3.4, 0.3), (2.6, 0.6), (1.8, 0.9))):
                d.cyl("trono_lich", m_stl if k % 2 else m_std, q, rr, rr * 0.94, 0.3, hh - 0.3, 8)
            tq = loc(q, brot, 0.0, -0.9)
            d.box("trono_lich", m_std, tq, (2.4, 5.2, 0.6), brot, 0.9)
            d.box("trono_lich", m_st, loc(q, brot, 0.0, -0.1), (2.0, 0.8, 1.4), brot, 0.9)
            for s_ in (-1, 1):
                d.box("trono_lich", m_std, loc(tq, brot, s_ * 1.5, 0.0), (0.5, 6.2, 0.5), brot, 0.9)
                d.cyl("trono_lich", d.m("glow_espirito_lich", rd.V_LICH), loc(tq, brot, s_ * 1.5, 0.0), 0.3, 0.0, 0.9, 7.1, 5)
                rd.column(d, P((x, y), r * 1.05, bdeg + s_ * 24.0), 4.6, 1.3)
            ph = loc(q, brot, 0.0, 1.9)
            d.crystal(ph, 1.3, rd.V_LICH, g="filacterio", n=4)
            d.solid(q[0], q[1], 4.0, 4.0, 2.0)
            flags(name, 12, 5.8)
            raise_pts = [P((x, y), r * 0.62, bdeg + 60.0 + 80.0 * k) for k in range(4)]
            rd.pads(d, T[name], raise_pts, 1.6)
            hints.append(rd.boss_hint(room, phylactery=[ph], throne=[q], raise_spots=raise_pts,
                                      note="Lich-Rei: sem ponto fixo; trono e filacterio na parede do fundo; `raise_spots` = 4 pousos pintados (sugestao para os Soldados Erguidos)"))
    z.data["boss_hint"] = hints
    bad = a5.red_conflicts((d,), z.M)                           # nada vermelho saturado no chão/brilho (zonas.md "Cor do chão")
    print("RED_CHECK %s: conflitos %d %s" % (z.zone, len(bad), bad))
    d.flush()
    return info


DRESS = {"cripta_profunda": cripta_profunda}
