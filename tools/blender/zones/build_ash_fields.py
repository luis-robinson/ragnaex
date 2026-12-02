"""Os Campos de Cinza (field_ash, Ato V "O Tributo", Lv 55-57; lixo a partir do 56, decisão do usuário 2026-12-03): a
planície de cinza de Ferrúndia a oeste do Acampamento da Concórdia, onde a guerra dos Votivos nunca acabou.
GDD design/gdd/ato5-tributo-55-60.md (§0 D8/D11/D15, §2.1-§2.3, §3, §7.2, §12 WP4).
Chegada a LESTE (a Concórdia sai pelo portão oeste, rumo 270; a chegada fica no rumo oposto: garganta de rumo 102).

  * CENTRO    Posto dos Batedores (hub pequeno): acampamento cercado de frisas, pavilhões de lona, torre de vigia. O
              cristal chega em S1 (`if hx5_line`): `crystal_hint` + lote `s1_cristal`.
  * OESTE     Trincheiras Velhas: riscos escuros em ziguezague, parapeitos de sacos.
  * NORTE     Campo das Espadas Fincadas: o leque de espadas que abre para o sul, a partir da espada-mãe.
  * NORDESTE  Altar Partido: arena de 14 m de Hargo, o Insepulto (chefe de campo 1, altar-mãe). O GDD diz "E"; o leste
              puro é a garganta da chegada, então a arena fica a nordeste, a 70 m do centro e a 75 m da chegada.
  * SUL       Torre de Vigia caída (o fuste tombado para oeste).
  * NOROESTE  Coliseu enterrado: entrada de dg_arena (a Arena dos Mil Juramentos; passagem futura, nível 56).
  * MARCO     o colosso de bronze caído, meio enterrado num morro a sudoeste, fora das estradas (o braço desce a encosta).
  Lugares (`_check_places`): Cabana do Coveiro e Abrigo do Trincheiro (cabanas), Bivaque Perdido (acampamento), Santuário
  das Mil Tumbas (santuário), Coliseu enterrado (masmorra). O Posto dos Batedores é o hub (centro): o check pede lugar
  a mais de 40 m do centro e 2+ cabanas, por isso o acampamento "de lugar" é o Bivaque (mesma solução dos campos do
  Ato IV).

Leitura de cima: cinza clara com crateras escuras; o leque claro das espadas ao norte; os riscos das trincheiras a oeste;
a ilha de lona do Posto no meio; os anéis de pedra do Coliseu a noroeste; o bronze com pátina do colosso a sudoeste.
Nada vermelho no chão (D15, AC5-24; `act5_dress.red_conflicts`). Pilha de planos: ver act5_fields.

Estágios (data["stage_tags"]; lote com tag nunca colide, o JSON não muda):
  s1_cristal (hx5_line): o pedestal do cristal no Posto
  s4_manha (hx5_champion): "A Última Manhã": brotos na cinza assentada
Altares do Tributo: 5 (data["altar_hints"] + spawners); 2 com `unless hx5_foundry` (S3: ficam 3), todos `unless
hx5_champion` (S4: secam). Graus: cada ponto tem `<família>_g1` (`unless hx5_arena`) e `<família>_g2` (`if hx5_arena`).
Ondas do Tributo: spawners com `tribute_min` 25 / 50 / 75 (chaves do WP-T). Ids provisórios: data["monster_hint"].

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_ash_fields <pasta_png> --export
    (ASH_POI=<posto|trincheiras|espadas|altar|torre|coliseu|colosso|coveiro|trincheiro|tumbas|bivaque|chegada>;
     ASH_STAGE=<s0|s1|s4> esconde, só na foto, os lotes dos outros estágios; ZONE_PV_SPAWN=0 tira os discos dos spawners)
"""
import json
import math
import os
import random

from mathutils import Vector

import act2_dress
import act3_fields
import act5_dress as a5
import act5_fields as af
import act5_ready
import nature
import places
import zone_lib
from act4_dress import H, facing, loc, tang
from act5_fields import ARENA_Q, CHAMPION_Q, FOUNDRY_Q, LINE_Q
from dress import Dress
from zone_lib import Zone, along

ZONE = "field_ash"
ARRIVE_DEG = 12.0                        # graus do jogo (x = cos, z = sin): leste, um pouco ao sul (rumo 102)
HUB_R = 14.0
HUB_GATES = [0.0, 180.0, 90.0, -90.0]
TRENCH_C = (-78.0, 2.0)
SWORDS, SWORDS_R = (6.0, -72.0), 15.0
ALTAR_P, ALTAR_R = (54.0, -44.0), 14.0   # Altar Partido: arena de Hargo
TOWER = (10.0, 76.0)
COLISEUM = (-58.0, -56.0)
COLOSSUS, COLOSSUS_R = (-52.0, 64.0), 12.0
GRAVE = (36.0, 80.0)                     # Cabana do Coveiro
TRENCHER = (-80.0, 30.0)                 # Abrigo do Trincheiro
TOMBS = (68.0, 54.0)                     # Santuário das Mil Tumbas
BIVOUAC = (-30.0, -78.0)                 # Bivaque Perdido
BOSS_ID = "boss_hargo"                   # id de trabalho: Hargo, o Insepulto (chefe de campo 1, altar-mãe)
# altares: (x, z, quest que o tira antes do S4). Os dois de perto das estradas somem em S3 (GDD §2.3, §7.2)
ALTARS = [(-42.0, 22.0, None), (28.0, -78.0, None), (40.0, 34.0, FOUNDRY_Q), (-22.0, 84.0, FOUNDRY_Q), (-84.0, -28.0, None)]

GROUND = a5.ASH_L
PLACES = [
    {"type": "cabin", "id": "cabana_coveiro", "pos": GRAVE, "face": -80.0, "npc": "ash_gravedigger", "roof": (0.4, 0.37, 0.36), "wall": (0.66, 0.62, 0.56),
     "ground": (0.56, 0.54, 0.5)},
    {"type": "cabin", "id": "abrigo_trincheiro", "pos": TRENCHER, "face": 5.0, "npc": "ash_trench_veteran", "roof": (0.5, 0.44, 0.36), "wall": (0.6, 0.55, 0.48),
     "ground": (0.56, 0.54, 0.5)},
    {"type": "shrine", "id": "mil_tumbas", "pos": TOMBS, "npc": "thousand_tombs_stone", "ground": (0.56, 0.55, 0.54)},
]


def concordia_arrive(pid):
    """Chegada na Concórdia de quem volta deste campo: o `arrive` da passagem futura do JSON do hub (WP2)."""
    with open("%s/data/zones/city_concordia.json" % zone_lib.ROOT, encoding="utf-8") as f:
        d = json.load(f)
    p = next(q for q in d.get("future_portals", []) + d["portals"] if q["id"] == pid)
    if "arrive" in p:
        return tuple(p["arrive"])
    import act5_ready                     # já promovida (act5_ready.READY): o target_pos dela é a chegada NO CAMPO, não a da Concórdia
    return tuple(act5_ready.CONCORDIA_GATE_ARRIVE[pid])


def zigzag(x, z0, z1, amp=1.9, step=5.0, phase=0):
    n = int(abs(z1 - z0) / step)
    return [(x + amp * (1 if (i + phase) % 2 else -1) + 2.0 * math.sin(i * 0.5 + phase), z0 + (z1 - z0) * i / n) for i in range(n + 1)]


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=73, palette={
        "road": (0.74, 0.69, 0.6), "street": (0.76, 0.72, 0.64), "cliff_rock": (0.52, 0.5, 0.48), "cliff_rock_d": (0.4, 0.39, 0.38),
        "cliff_grass": (0.64, 0.62, 0.58), "hill_grass": (0.68, 0.66, 0.62),
    })
    z.trail_color = (0.68, 0.63, 0.55)
    dn = Dress(z, seed=511)
    d_s1 = a5.OneLot(z, seed=512, tag="s1_cristal")
    d_s4 = Dress(z, seed=513, tag="s4_manha")

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (leste) e a volta para a Concórdia ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 17)
    z.data["spawn"] = list(arrive)
    z.portal("to_city_concordia", portal, "city_concordia", concordia_arrive("to_field_ash"), "Acampamento da Concórdia (Lv 55-60)")
    z.block(arrive, 8.0)
    print("BACK field_ash (target_pos do portão oeste da Concórdia; act5_ready.ARRIVE)", arrive)
    crystal, hub_npcs = a5.field_hub(z, dn, d_s1, (0.0, 0.0), HUB_R, HUB_GATES, "scouts")
    z.cam_game = (0.0, 0.0)
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for nid, p, a in (("scout_captain", hub_npcs[0], -128.0), ("scout_quartermaster", hub_npcs[1], -36.0), ("scout_healer", hub_npcs[2], 128.0)):
        z.npc(nid, p[0], p[1], fc(a) + 180.0)

    # ---------- estradas: quatro raios e quatro laços (sem beco) ----------
    gate = lambda g: H(HUB_R - 1.0, g)
    j_e, j_n, j_w, j_s = (64.0, 12.0), (3.0, -56.0), (-60.0, -4.0), (4.0, 60.0)
    road("leste", [portal, arrive, j_e, (46.0, 5.0), (30.0, -3.0), gate(0.0)])
    road("norte", [gate(-90.0), (-4.0, -30.0), (3.0, -44.0), j_n])
    road("oeste", [gate(180.0), (-30.0, 3.0), (-46.0, -5.0), j_w])
    road("sul", [gate(90.0), (4.0, 30.0), (-3.0, 46.0), j_s])
    road("laco_ne", [j_n, (18.0, -55.0), (30.0, -49.0), (36.0, -36.0), (47.0, -22.0), (60.0, -6.0), j_e], w=3.6)
    road("laco_no", [j_n, (-13.0, -59.0), (-27.0, -55.0), (-37.0, -42.0), (-50.0, -33.0), (-61.0, -21.0), j_w], w=3.6)
    road("laco_so", [j_w, (-68.0, 12.0), (-66.0, 29.0), (-48.0, 38.0), (-28.0, 46.0), (-12.0, 56.0), j_s], w=3.6)
    road("laco_se", [j_s, (18.0, 62.0), (36.0, 58.0), (50.0, 44.0), (60.0, 28.0), j_e], w=3.6)
    z.arrival(arrive, toward=portal, r=6.0)
    z.plaza("largo_espadas", j_n, 5.0, "road")
    z.plaza("largo_trincheiras", j_w, 5.0, "road")
    z.plaza("largo_torre", j_s, 5.0, "road")
    z.plaza("largo_leste", j_e, 5.0, "road")

    # ---------- chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.07)
    dn.mottle([("vale_claro", tones[0]), ("vale_esc", tones[1]), ("vale_po", (0.68, 0.67, 0.65))], [((0, 0), 104, 130)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.0)

    # ---------- POIs ----------
    z.patch("trincheiras", TRENCH_C, 24.0, (0.55, 0.535, 0.52), y=af.Y_CRATER - 0.0004)      # lama seca das Trincheiras (2,8 mm)
    z.patch("trincheiras_b", (-60.0, 4.0), 20.0, (0.55, 0.535, 0.52), y=af.Y_CRATER - 0.0004)
    a5.broken_altar(z, dn, ALTAR_P, ALTAR_R, back=-52.0)
    swords_apex = a5.sword_field(z, dn, SWORDS, SWORDS_R, open_deg=90.0)
    a5.fallen_tower(z, dn, TOWER, along(-1.0, 0.12))
    col_portal, col_front = a5.buried_coliseum(z, dn, COLISEUM, (0.97, 0.24))
    places._trail(z, "coliseu_enterrado", Vector(COLISEUM), col_front)
    arm = Vector((0.16, -0.99))                               # o braço do colosso desce para o norte (para a estrada); a cara olha para o sul
    top = a5.colossus(z, dn, COLOSSUS, COLOSSUS_R, facing(-arm.x, -arm.y))
    biv_face = Vector((-13.0 - BIVOUAC[0], -59.0 - BIVOUAC[1])).normalized()
    biv_npc, biv_npc2, biv_front = a5.field_camp(z, dn, "bivaque_perdido", BIVOUAC, (biv_face.x, biv_face.y), a5.SCOUT)
    z.npc("lost_bivouac_scout", biv_npc[0], biv_npc[1], facing(biv_face.x, biv_face.y))
    z.npc("lost_bivouac_wounded", biv_npc2[0], biv_npc2[1], facing(biv_face.x, biv_face.y))
    places._trail(z, "bivaque_perdido", Vector(BIVOUAC), biv_front)
    places.build(z, PLACES)
    z.data["places"] += [{"id": "bivaque_perdido", "type": "camp", "pos": list(BIVOUAC), "npc": "lost_bivouac_scout"},
                         {"id": "coliseu_enterrado", "type": "dungeon", "pos": list(COLISEUM)}]
    for p in z.data["places"]:
        p.setdefault("npc", next((q["npc"] for q in PLACES if q["id"] == p["id"]), None))
        if p["npc"] is None:
            del p["npc"]

    # ---------- relevo: morros de borda e de cinza ----------
    for i, (c, r, lv) in enumerate([((88.0, -52.0), 7.5, 2), ((-92.0, -62.0), 7.0, 2), ((96.0, 62.0), 6.5, 2), ((2.0, 104.0), 6.0, 1),
                                     ((-100.0, 0.0), 6.0, 1), ((44.0, -98.0), 6.5, 2)]):
        z.hill("morro_%d" % i, c, r, lv, rock="cliff_rock", top="hill_grass", step=1.7)

    for i, (c, r) in enumerate([((-22.0, -22.0), 3.4), ((14.0, 18.0), 3.0), ((58.0, 62.0), 3.6), ((-44.0, -8.0), 3.0), ((40.0, -72.0), 3.8)]):
        if z.free(c[0], c[1], 6.0, HUB_R + 8.0):
            z.terrace("patamar_%d" % i, c, r, 1 + i % 2, top="hill_grass")

    # ---------- altares e monstros ----------
    hints = af.altars(z, ALTARS)
    for x, zz in ((-74.0, -14.0), (-80.0, 14.0), (24.0, -62.0), (-12.0, -76.0), (46.0, 64.0), (-26.0, 70.0), (74.0, -22.0), (24.0, 42.0)):      # Lâminas
        af.graded(z, "blade", x, zz, 7.0, 3, 26.0)
    for x, zz in ((-70.0, 2.0), (12.0, -68.0), (-22.0, 30.0), (62.0, 40.0)):                     # Porta-Estandarte + 3 Lâminas
        af.graded(z, "bearer", x, zz, 5.0, 1, 60.0)
        af.graded(z, "blade", x, zz, 6.0, 3, 30.0)
    for x, zz in ((-40.0, -20.0), (30.0, 22.0), (-18.0, 42.0), (78.0, -30.0), (-8.0, -38.0)):     # Cães de Brasa: matilhas de 3
        af.graded(z, "hound", x, zz, 7.0, 3, 30.0)
    for x, zz in ((-40.0, -64.0), (22.0, -32.0)):                                                # Rubro Bruto + 2 Lâminas
        af.graded(z, "brute", x, zz, 5.0, 1, 50.0)
        af.graded(z, "blade", x, zz, 6.0, 2, 30.0)
    # ondas do Tributo (WP-T: nascem com o medidor >= tribute_min; somem abaixo da histerese)
    af.wave(z, 25, 36.0, -30.0, ids=af.ECHOES, route=[(36.0, -36.0), (47.0, -22.0), (60.0, -6.0), (64.0, 12.0), (60.0, 28.0), (50.0, 44.0)])
    af.wave(z, 25, -56.0, -26.0, ids=af.ECHOES, route=[(-61.0, -21.0), (-60.0, -4.0), (-68.0, 12.0), (-66.0, 29.0), (-48.0, 38.0)])
    for x, zz in ((24.0, -24.0), (-32.0, -10.0), (-10.0, 36.0)):
        af.wave(z, 50, x, zz, r=5.0, n=3, family="hound")
    af.wave(z, 75, 44.0, -6.0, ids=[e + "_elite" for e in af.ECHOES])
    z.data["boss_hint"] = [{"id": BOSS_ID, "name": "Hargo, o Insepulto", "level": 56, "pos": list(ALTAR_P), "arena_r": ALTAR_R, "mother_altar": True,
                            "note": "chefe de campo 1 (trio); altar-mãe (D11: vivo, o ganho de Tributo do mapa x2); F2 invoca 4 Lâminas; "
                                    "Bandeira Faminta (tribute_feed 8 m)"}]
    for name, quests in (("S0", ()), ("S2", (LINE_Q, ARENA_Q)), ("S3", (LINE_Q, ARENA_Q, FOUNDRY_Q)), ("S4", (LINE_Q, ARENA_Q, FOUNDRY_Q, CHAMPION_Q))):
        print("vivos %s: %d (x%.2f) | com o Tributo em 100: %d" % (name, af.live_count(z, quests), af.VOTIVE_MULT, af.live_count(z, quests, tribute=100)))

    # ---------- borda e vegetação morta ----------
    z.cliffs(snow=False)
    dead = [(0.5, 0.47, 0.44), (0.42, 0.4, 0.38), (0.58, 0.55, 0.5)]
    z.scatter("dead_tree", [((-30.0, -98.0), 14, 4), ((84.0, -78.0), 16, 6), ((98.0, 36.0), 12, 4), ((62.0, 86.0), 14, 5), ((-86.0, 62.0), 12, 4),
                            ((-98.0, -34.0), 12, 4), ((-14.0, 100.0), 12, 4), ((16.0, -100.0), 10, 3)], 0, (1.8, 4.6, 1.8), dead, margin=5.0, spacing=5.0, hub_r=44.0)
    z.rim_belt(60, (1.8, 4.6, 1.8), dead, kind="dead_tree")
    obs = z.data["obstacles"]
    nrnd = random.Random(713)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5, HUB_R + 6.0)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 102, 26)], (1.4, 0.9, 1.2), [(0.56, 0.54, 0.52), (0.46, 0.45, 0.44)], margin=3.8, spacing=4.0,
                   scale=(0.7, 1.5), avoid=obs)
    nature.scatter(z.ob, free, nrnd, "stump", [((0, 0), 102, 20)], (1.1, 0.8, 1.1), [(0.36, 0.33, 0.31), (0.44, 0.4, 0.36)], margin=3.2, spacing=3.6, avoid=obs)
    nature.scatter(z.ob, free, nrnd, "bush", [((0, 0), 100, 22)], (1.5, 0.8, 1.5), [(0.58, 0.54, 0.44), (0.52, 0.5, 0.42)], solid=False, margin=2.6,
                   spacing=3.2, avoid=obs)

    # ---------- acabamento (sorteio próprio: a sim só ganha colisores no fim) ----------
    dn._solid = None
    dn.road_edges((0.58, 0.56, 0.52), extra=1.6, wvar=0.4)
    stone_m = dn.m("seixo_cinza", (0.52, 0.5, 0.48))
    dn.roadside(stone_m, dn.m("capim_cinza", (0.68, 0.64, 0.52)), every=8.0, tuft_h=0.5)
    lines = [zigzag(-95.0, -38.0, 40.0, phase=0), zigzag(-86.0, -44.0, 24.0, phase=1), zigzag(-76.0, -40.0, 44.0, phase=0),
             zigzag(-50.0, -26.0, -8.0, phase=1), zigzag(-52.0, 6.0, 32.0, phase=0), zigzag(-40.0, -6.0, 14.0, phase=1)]
    for k in range(4):                                        # valas de ligação (leste-oeste) entre as linhas
        zz = -30.0 + 20.0 * k
        lines.append([(-95.0 + 3.2 * i, zz + 1.6 * (1 if i % 2 else -1)) for i in range(7)])
    a5.old_trenches(z, dn, lines, GROUND)
    a5.altar_ground(dn, hints, GROUND)
    a5.thousand_tombs(dn, TOMBS)
    a5.gravedigger_yard(dn, GRAVE, (math.cos(math.radians(-80.0)), math.sin(math.radians(-80.0))))
    dn._solid = None
    a5.craters(dn, dn.spots([((0, 0), 100, 38)], r=3.4, spacing=13.0, blocked=True, road=1.5))
    a5.ash_dunes(z, dn, [p for p in dn.spots([((0, 0), 98, 14)], r=5.5, spacing=22.0, blocked=True, road=4.0, rim=8.0) if math.hypot(*p) > 40.0])
    drift = dn.m("patch_cinza_solta", (0.7, 0.69, 0.67))      # línguas de cinza solta ao vento (tom do próprio chão)
    for x, zz in dn.spots([((0, 0), 100, 44)], r=1.6, spacing=10.0, blocked=True, road=2.5):
        pts = [Vector((x + t * 1.0, zz - t * 0.34 + 0.5 * math.sin(t * 0.9 + x))) for t in range(-4, 5)]
        dn.strip("campo", drift, pts, 1.5, 0.0029, 0.5, taper="point")
    iron = dn.m("ferro_velho", (0.46, 0.45, 0.46))
    for i, (x, zz) in enumerate(dn.spots([((0, 0), 100, 60)], r=1.0, spacing=8.0, blocked=True, road=2.0)):      # restos da guerra pelo vale
        if i % 3 == 0:
            a5.sword(dn, "campo", (x, zz), 1.1 + 0.2 * (i % 3), 14.0, 40.0 * i, 70.0 * i, blade=a5.IRON, guard=a5.BRONZE_D)
        elif i % 3 == 1:                                      # lança partida fincada + escudo caído
            dn.cyl("campo", dn.m("cova_haste", (0.44, 0.36, 0.28)), (x, zz), 0.04, 0.035, 1.3, 0.0, 4, 37.0 * i, tilt=(22, 8))
            dn.cyl("campo", iron, (x + 0.7, zz + 0.3), 0.4, 0.36, 0.07, 0.02, 7, 0.0, tilt=(6, 4))
        else:                                                 # estandarte votivo esquecido, rasgado
            dn.flag((x, zz), a5.VOTIVE_RUST if i % 2 else a5.VOTIVE_CLOTH, h=3.4, rot=40.0 * i, tatter=True, w=0.9, drop=1.4)
        dn.pebbles("campo", stone_m, (x + 0.8, zz + 0.3), 3, 0.8)
    for k, (name, frac) in enumerate((("leste", 0.3), ("norte", 0.6), ("oeste", 0.6), ("sul", 0.6), ("laco_se", 0.5), ("laco_no", 0.45))):
        poly = z.road_polys[name]
        i = int(len(poly) * frac)
        t = (poly[i + 1] - poly[i - 1]).normalized()
        q = poly[i] + Vector((-t.y, t.x)) * 3.6
        if dn.ok(q.x, q.y, 0.5, road=0.4):
            dn.signpost((q.x, q.y), along(t.x, t.y))
    # S4 "A Última Manhã": brotos na cinza assentada (em volta do Posto, dos lugares e à beira das estradas)
    for i, (x, zz) in enumerate(d_s4.spots([((0, 0), 96, 170)], r=0.7, spacing=4.6, blocked=False, road=0.6)):
        if math.hypot(x, zz) < HUB_R + 2.5:
            continue
        d_s4.tuft("campo", d_s4.m("broto", a5.SPROUT) if i % 3 else d_s4.m("broto_claro", a5.SPROUT_L), (x, zz), 0.5, 0.55, 6)
        if i % 4 == 0:
            d_s4.tuft("campo", d_s4.m("broto_claro", a5.SPROUT_L), (x + 0.9, zz - 0.5), 0.35, 0.4, 4)

    # ---------- dados para a integração (WP5) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data["future_portals"] = [{"id": "to_dg_arena", "pos": r2(col_portal), "arrive": r2(col_front), "target_map": "dg_arena",
                                 "label": "Arena dos Mil Juramentos (Lv 56-57)", "level": 56}]
    z.data["portal_gate_hint"] = {"to_city_concordia": {"note": "a volta é livre; a ida (city_concordia/to_field_ash) pede nível 55"}}
    z.data["arrive_from_city_concordia"] = list(arrive)
    z.data["stage_tags"] = [{"tag": "s1_cristal", "if": LINE_Q}, {"tag": "s4_manha", "if": CHAMPION_Q}]
    z.data["crystal_hint"] = {"pos": r2(crystal), "if": LINE_Q}
    z.data["altar_hints"] = hints
    z.data["tribute"] = True
    z.data["tribute_hint"] = {"altars": len(hints), "altars_s3": sum(1 for a in ALTARS if a[2] is None), "safe_r": af.ALTAR_SAFE_R,
                              "waves": "spawners com tribute_min: 25 = patrulha de eco (monster_ids, rota), 50 = matilhas de Cães, 75 = eco elite",
                              "mother": BOSS_ID, "note": "S4 (hx5_champion): todos os altares secam (`unless`); o medidor só sobe com o Arauto"}
    z.data["monster_hint"] = dict(af.FAMILIES, altar=af.ALTAR_ID, boss=BOSS_ID, echoes=af.ECHOES, echoes_elite=[e + "_elite" for e in af.ECHOES],
                                  grades="<família>_g1 (unless hx5_arena) / <família>_g2 (if hx5_arena); ids PROVISÓRIOS (WP3 define, WP5 troca)",
                                  level_floor=56)
    z.data["poi"] = {"posto": [0.0, 4.0], "trincheiras": [-66.0, 0.0], "espadas": [SWORDS[0], SWORDS[1] + 12.0], "altar": [ALTAR_P[0] - 2.0, ALTAR_P[1] + 3.0],
                     "torre": [TOWER[0] - 2.0, TOWER[1] - 9.0], "coliseu": r2(col_front), "colosso": [COLOSSUS[0] + 8.0, COLOSSUS[1] - 22.0],
                     "coveiro": [GRAVE[0] + 1.0, GRAVE[1] - 7.0], "trincheiro": [TRENCHER[0] + 7.0, TRENCHER[1] + 1.0], "tumbas": [TOMBS[0] - 7.0, TOMBS[1] - 3.0],
                     "bivaque": r2(biv_front), "chegada": list(arrive)}
    z.data["landmark"] = {"id": "colosso_caido", "pos": list(COLOSSUS), "height": round(top, 1), "reach": [COLOSSUS[0] + 8.0, COLOSSUS[1] - 22.0]}
    z.data["living_hint"] = [
        {"id": "scout_runner", "flow": True, "route": [list(gate(0.0)), [30.0, -3.0], [46.0, 5.0], list(j_e), [46.0, 5.0], [30.0, -3.0]], "if": LINE_Q},
        {"id": "scout_lookout", "route": [list(H(8.0, -85.0)) + [6.0], list(H(10.6, -92.0)), list(H(10.8, 2.0)) + [6.0], list(H(10.2, 92.0))]},
    ]
    z.data["gather_hint"] = [
        {"item": "Bronze Jurado", "shape": "ore", "pos": [COLOSSUS[0] + 16.0, COLOSSUS[1] - 16.0], "radius": 6.0, "count": 3},
        {"item": "Bronze Jurado", "shape": "ore", "pos": [SWORDS[0] + 16.0, SWORDS[1] + 16.0], "radius": 6.0, "count": 3},
        {"item": "lâminas dos mortos (lateral do Coveiro)", "shape": "relic", "pos": [TOMBS[0] - 14.0, TOMBS[1] - 12.0], "radius": 6.0, "count": 4},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "cinza clara; crateras escuras (patch_cratera); trincheiras em riscos escuros; cristal do "
                                                                  "Posto só em S1; sem água"}
    z.data["hangouts"] += [[j_n[0] + 3.0, j_n[1] + 4.0], [j_e[0] - 4.0, j_e[1] + 3.0], [j_s[0] - 3.0, j_s[1] - 4.0], [j_w[0] + 4.0, j_w[1] + 4.0]]
    safe = [("chegada", arrive), ("cristal", crystal), ("frente do Coliseu", col_front)] + [("npc " + k, v) for k, v in z.data["npcs"].items()]
    for b in af.altar_conflicts(z, hints, safe):
        print("ALTAR_CONFLICT %s: %s (mínimo %.0f m)" % (ZONE, b, af.ALTAR_SAFE_R))

    act5_ready.promote(z.data)
    lots = (dn, d_s1, d_s4)
    for name, col in a5.red_conflicts(lots, z.M):
        print("RED_CONFLICT %s: %s %s (AC5-24: vermelho saturado no chão/brilho)" % (ZONE, name, col))
    for d in lots:
        d.flush()
    cams = dict(z.data["poi"], colosso=[COLOSSUS[0], COLOSSUS[1] - 6.0], espadas=[SWORDS[0], SWORDS[1] + 4.0], altar=[ALTAR_P[0], ALTAR_P[1] - 3.0],
                trincheiras=[-80.0, 2.0], torre=[TOWER[0] - 6.0, TOWER[1]], coliseu=[COLISEUM[0] + 4.0, COLISEUM[1] + 2.0], tumbas=list(TOMBS))
    poi = cams.get(os.environ.get("ASH_POI", "colosso"), cams["colosso"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(ALTAR_P), "marco": z.data["landmark"]["reach"], "coliseu": r2(col_portal)})
    af.markers(z)
    af.poi_camera()
    af.stage_hide(z, "ASH_STAGE", {"s0": ("s1_cristal", "s4_manha"), "s1": ("s4_manha",), "s4": ()})
    return data
