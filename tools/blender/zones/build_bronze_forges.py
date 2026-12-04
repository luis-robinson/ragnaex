"""As Forjas de Bronze (field_forge, Ato V "O Tributo", Lv 57-59): o vale de basalto ao norte do Acampamento da
Concórdia, onde os Votivos são ungidos e as armas do deus são fundidas.
GDD design/gdd/ato5-tributo-55-60.md (§0 D8/D11/D15, §2.1-§2.3, §3, §7.2, §12 WP4).
Chegada a SUL (a Concórdia sai pelo portão norte, rumo 0; a chegada fica no rumo oposto: garganta de rumo 194).

  * CENTRO    Acampamento dos Clãs Livres (hub pequeno): frisas e carroças em roda, tendas de couro, a forja de campanha.
              O cristal chega em S2 (`if hx5_arena`): `crystal_hint` + lote `s2_cristal`.
  * RIO       o Rio de Escória corta o terço norte de borda a borda (oeste -> leste): só se cruza nas TRÊS PONTES (estrada
              norte, laço noroeste, laço nordeste). A escória é água para a sim (rio: colide) e `glow_lava` plano para o
              jogo (regra de zonas.md; `water_tints` pinta o minimapa). Precedente: build_kharzun.
  * NORTE     Forja-Mãe (além do rio): o galpão de telhado de latão com as três chaminés de bronze (o MARCO: 17-20 m,
              brasa no topo) atrás dele; a bica verte o veio que desce até o rio (passa por baixo da estrada).
  * OESTE     Pátio dos Ungidos: praça de laje com os pedestais de unção e o estandarte-mor.
  * SUDESTE   Canil dos Rubros: arena de 14 m da Matilheira (chefe de campo 2, altar-mãe). O GDD diz "S"; o sul puro é a
              garganta da chegada, então a arena fica a sudeste, a 74 m do centro e a 75 m da chegada.
  * NOROESTE  Fundição (além do rio): entrada de dg_foundry (a Fundição de Almas; passagem futura, nível 58 + hx5_arena).
  * NORDESTE  Portão do Trono (além do rio): a garganta para throne_citadel (passagem futura, nível 59 + hx5_foundry).
  Lugares (`_check_places`): Cabana do Fundidor Desertor e Casebre do Carvoeiro (cabanas), Vigia dos Olheiros
  (acampamento), Pedra do Juramento Quebrado (santuário), Fundição (masmorra). O Acampamento dos Clãs Livres é o hub
  (centro): o check pede lugar a mais de 40 m do centro e 2+ cabanas (mesma solução dos campos do Ato IV).

Leitura de cima: basalto escuro; o risco laranja do Rio de Escória com a crosta preta; telhados de latão (a Forja-Mãe, a
Fundição, os galpões); a laje do Pátio a oeste; o Acampamento claro no meio. Vermelho saturado: nenhum (a escória é
laranja, matiz 26 graus; AC5-24, `act5_dress.red_conflicts`). Pilha de planos: ver act5_fields.

Estágios (data["stage_tags"]; lote com tag nunca colide, o JSON não muda):
  s2_cristal (hx5_arena): o pedestal do cristal no Acampamento
  s0_fundicao (até hx5_arena) / s2_fundicao (hx5_arena): a grade descida / a boca acesa da Fundição
  s0_portao (até hx5_foundry) / s3_portao (hx5_foundry): as folhas do Portão do Trono fechadas / abertas
  s4_manha (hx5_champion): "A Última Manhã": brotos no basalto
Altares do Tributo: 4 (data["altar_hints"] + spawners), todos `unless hx5_champion`. Graus: `<família>_g1` (`unless
hx5_arena`) / `<família>_g2` (`if hx5_arena`). Ondas do Tributo: `tribute_min` 25 / 50 / 75. Ids provisórios: monster_hint.

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_bronze_forges <pasta_png> --export
    (FORGE_POI=<acampamento|forja|patio|canil|fundicao|portao|rio|desertor|carvoeiro|juramento|olheiros|chegada>;
     FORGE_STAGE=<s0|s2|s3|s4> esconde, só na foto, os lotes dos outros estágios; ZONE_PV_SPAWN=0 tira os discos)
"""
import json
import math
import os
import random

from mathutils import Vector

import act2_dress
import act3_fields
import act4_dress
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

ZONE = "field_forge"
ARRIVE_DEG = 104.0                       # graus do jogo (x = cos, z = sin): sul, um pouco a oeste (rumo 194)
THRONE_DEG = -45.0                       # garganta nordeste (rumo 45): o Portão do Trono
HUB_R = 14.0
HUB_GATES = [0.0, 180.0, 90.0, -90.0]
RIVER = [(-118.0, -30.0), (-98.0, -37.0), (-78.0, -42.0), (-58.0, -40.0), (-40.0, -35.0), (-20.0, -39.0), (0.0, -38.0), (22.0, -33.0),
         (42.0, -30.0), (60.0, -28.0), (80.0, -24.0), (98.0, -29.0), (118.0, -22.0)]
RIVER_W = 7.0
MOTHER = (4.0, -78.0)                    # Forja-Mãe (a boca olha para o sul)
YARD, YARD_R = (-77.0, 5.0), 15.0        # Pátio dos Ungidos
KENNEL, KENNEL_R = (46.0, 58.0), 14.0    # Canil dos Rubros: arena da Matilheira
FOUNDRY = (-40.0, -78.0)                 # Fundição (a boca olha para o sul)
DESERTER = (-70.0, 50.0)                 # Cabana do Fundidor Desertor
CHARCOAL = (80.0, -2.0)                  # Casebre do Carvoeiro
OATH = (78.0, 34.0)                      # Pedra do Juramento Quebrado
LOOKOUT = (31.0, -79.0)                  # Vigia dos Olheiros
BOSS_ID = "boss_matilheira"              # id de trabalho: a Matilheira (chefe de campo 2, altar-mãe)
ALTARS = [(-80.0, -20.0, None), (16.0, -48.0, None), (38.0, 14.0, None), (-32.0, 40.0, None)]

GROUND = a5.BASALT
PLACES = [
    {"type": "cabin", "id": "fundidor_desertor", "pos": DESERTER, "face": -35.0, "npc": "deserter_smelter", "roof": a5.BRASS, "wall": (0.46, 0.44, 0.44),
     "ground": (0.5, 0.48, 0.47)},
    {"type": "cabin", "id": "casebre_carvoeiro", "pos": CHARCOAL, "face": 176.0, "npc": "forge_charcoaler", "roof": (0.3, 0.28, 0.28), "wall": (0.5, 0.46, 0.42),
     "ground": (0.5, 0.48, 0.47)},
    {"type": "shrine", "id": "juramento_quebrado", "pos": OATH, "npc": "broken_vow_stone", "ground": (0.5, 0.49, 0.5)},
]


def vow_penitent(z):
    """Votivo Arrependido (GDD §5.2, eco que não luta): ajoelhado dentro da roda da Pedra do Juramento Quebrado, entre a
    trilha e o monólito rachado (act5_dress.broken_oath, a 3,8 m do centro do lado oposto à trilha), virado para a pedra.
    Só o marcador SPAWN_npc_vow_penitent: não sorteia nada (o JSON ganha só a linha dele, o GLB não muda)."""
    c = Vector(OATH)
    poly = z.road_polys["trilha_juramento_quebrado"]
    entry = min(poly, key=lambda q: abs((q - c).length - 7.5))      # a mesma entrada que places.shrine usa
    d = (entry - c).normalized()
    side = Vector((-d.y, d.x))
    q = c + d * 2.6 + side * 1.8
    z.npc("vow_penitent", round(q.x, 2), round(q.y, 2), facing(-d.x, -d.y))


def concordia_arrive(pid):
    """Chegada na Concórdia de quem volta deste campo: o `arrive` da passagem futura do JSON do hub (WP2)."""
    with open("%s/data/zones/city_concordia.json" % zone_lib.ROOT, encoding="utf-8") as f:
        d = json.load(f)
    p = next(q for q in d.get("future_portals", []) + d["portals"] if q["id"] == pid)
    if "arrive" in p:
        return tuple(p["arrive"])
    import act5_ready                     # já promovida (act5_ready.READY): o target_pos dela é a chegada NO CAMPO, não a da Concórdia
    return tuple(act5_ready.CONCORDIA_GATE_ARRIVE[pid])


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=47, palette={
        "road": (0.63, 0.59, 0.54), "street": (0.66, 0.62, 0.57), "water": a5.SLAG, "glow_lava": a5.SLAG, "patch_escoria_crosta": a5.SLAG_CRUST,
        "cliff_rock": (0.34, 0.33, 0.35), "cliff_rock_d": (0.26, 0.25, 0.27), "cliff_grass": (0.42, 0.41, 0.42), "hill_grass": (0.46, 0.45, 0.46),
        "wood": (0.36, 0.33, 0.33),                           # "wood" = tabuleiro das pontes: laje de basalto
    })
    z.water_tint("glow_lava")
    z.trail_color = (0.56, 0.53, 0.49)
    dn = Dress(z, seed=521)
    d_s2 = a5.OneLot(z, seed=522, tag="s2_cristal")
    d_f0 = a5.OneLot(z, seed=523, tag="s0_fundicao")
    d_f2 = a5.OneLot(z, seed=524, tag="s2_fundicao")
    d_t0 = a5.OneLot(z, seed=525, tag="s0_portao")
    d_t3 = a5.OneLot(z, seed=526, tag="s3_portao")
    d_s4 = Dress(z, seed=527, tag="s4_manha")

    def road(name, pts, w=zone_lib.ROAD_W):
        return z.road(name, pts, w=w, end_clearing=False)

    # ---------- chegada (sul), a volta para a Concórdia e a garganta do Trono (nordeste) ----------
    portal, arrive = af.polar(z, ARRIVE_DEG, 7), af.polar(z, ARRIVE_DEG, 17)
    z.data["spawn"] = list(arrive)
    z.portal("to_city_concordia", portal, "city_concordia", concordia_arrive("to_field_forge"), "Acampamento da Concórdia (Lv 55-60)")
    z.block(arrive, 8.0)
    print("BACK field_forge (target_pos do portão norte da Concórdia; act5_ready.ARRIVE)", arrive)
    t_out, t_in = af.polar(z, THRONE_DEG, 7), af.polar(z, THRONE_DEG, 17)
    z.portal_angles.append(math.radians(THRONE_DEG))          # mapa do WP6: garganta aberta, portal em future_portals
    z.block(t_out, 7.0)
    z.block(t_in, 8.0)
    print("BACK throne_citadel (chegada de quem volta da Cidadela)", t_in)
    crystal, hub_npcs = a5.field_hub(z, dn, d_s2, (0.0, 0.0), HUB_R, HUB_GATES, "clans")
    z.cam_game = (0.0, 0.0)
    fc = lambda a: facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for nid, p, a in (("clan_chief", hub_npcs[0], -128.0), ("clan_provisioner", hub_npcs[1], -36.0), ("clan_smith", hub_npcs[2], 128.0)):
        z.npc(nid, p[0], p[1], fc(a) + 180.0)

    # ---------- estradas (quatro raios, quatro laços) e o Rio de Escória ----------
    gate = lambda g: H(HUB_R - 1.0, g)
    j_n, j_e, j_w, j_s = (2.0, -58.0), (62.0, 12.0), (-58.0, 6.0), (-10.0, 62.0)
    road("sul", [portal, arrive, j_s, (-2.0, 44.0), (4.0, 30.0), gate(90.0)])
    road("norte", [gate(-90.0), (-3.0, -26.0), (0.0, -38.0), (1.0, -48.0), j_n, (3.0, -64.0)])
    road("leste", [gate(0.0), (30.0, 4.0), (46.0, -3.0), j_e])
    road("oeste", [gate(180.0), (-30.0, -3.0), (-44.0, 5.0), j_w])
    road("laco_no", [j_w, (-60.0, -10.0), (-60.0, -26.0), (-58.0, -40.0), (-55.0, -52.0), (-42.0, -61.0), (-20.0, -62.0), j_n], w=3.6)
    road("laco_ne", [j_n, (20.0, -63.0), (38.0, -60.0), (50.0, -52.0), (61.8, -40.0), (60.0, -28.0), (58.8, -18.0), j_e], w=3.6)      # cruza o Rio de Escória de frente (a 73° um canto do tabuleiro ficava na escória)
    road("laco_se", [j_e, (64.0, 28.0), (52.0, 37.0), (30.0, 43.0), (10.0, 55.0), j_s], w=3.6)
    road("laco_so", [j_s, (-30.0, 60.0), (-48.0, 48.0), (-60.0, 30.0), j_w], w=3.6)
    road("trono", [t_out, t_in, (56.0, -58.0), (50.0, -52.0)])
    z.arrival(arrive, toward=portal, r=6.0)
    z.arrival(t_in, toward=t_out, r=5.5, name="chegada_trono")
    z.plaza("largo_forja", j_n, 5.0, "road")
    z.plaza("largo_patio", j_w, 5.0, "road")
    z.plaza("largo_leste", j_e, 5.0, "road")
    z.plaza("largo_sul", j_s, 5.0, "road")
    a5.slag_river(z, RIVER, RIVER_W)
    z.bridges()

    # ---------- chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.08)
    dn.mottle([("vale_claro", tones[0]), ("vale_esc", tones[1]), ("vale_cinza", (0.46, 0.45, 0.46))], [((0, 0), 104, 130)], y=af.Y_MOTTLE, rmin=3.5, rmax=8.0)

    # ---------- POIs ----------
    forge_front, spout = a5.mother_forge(z, dn, MOTHER, (0.0, 1.0))
    a5.anointed_yard(z, dn, YARD, YARD_R)
    a5.rubro_kennel(z, dn, KENNEL, KENNEL_R, back=45.0)
    f_portal, f_front = a5.foundry_gate(z, dn, d_f0, d_f2, FOUNDRY, (0.0, 1.0))
    places._trail(z, "fundicao", Vector(FOUNDRY), f_front)
    a5.throne_gate(z, dn, d_t0, d_t3, t_in, THRONE_DEG)
    look_face = Vector((20.0 - LOOKOUT[0], -63.0 - LOOKOUT[1])).normalized()
    look_npc, look_npc2, look_front = a5.field_camp(z, dn, "vigia_olheiros", LOOKOUT, (look_face.x, look_face.y), a5.CLAN, hide=True)
    z.npc("forge_lookout", look_npc[0], look_npc[1], facing(look_face.x, look_face.y))
    z.npc("forge_lookout_b", look_npc2[0], look_npc2[1], facing(look_face.x, look_face.y))
    places._trail(z, "vigia_olheiros", Vector(LOOKOUT), look_front)
    places.build(z, PLACES)
    vow_penitent(z)
    z.data["places"] += [{"id": "vigia_olheiros", "type": "camp", "pos": list(LOOKOUT), "npc": "forge_lookout"},
                         {"id": "fundicao", "type": "dungeon", "pos": list(FOUNDRY)}]
    for p in z.data["places"]:
        npc = p.get("npc") or next((q["npc"] for q in PLACES if q["id"] == p["id"]), None)
        if npc:
            p["npc"] = npc
    a5.broken_oath(z, dn, OATH)
    # o veio-mestre: da bica da Forja-Mãe até o rio (plano, a 11,2 mm: a estrada, a 12, passa por cima)
    vein_pts = [Vector(spout), Vector((spout[0] - 3.6, spout[1] + 9.0)), Vector((spout[0] - 4.6, spout[1] + 20.0)), Vector((spout[0] - 2.6, spout[1] + 31.0)),
                Vector((spout[0] - 3.0, -35.0))]
    vein_pts = zone_lib.catmull([tuple(p) for p in vein_pts], 2.0)
    dn.strip("escoria", dn.m("patch_escoria_calor", a5.SLAG_CRUST), vein_pts, 2.6, af.Y_HEAT, 0.7)
    dn.strip("escoria", dn.m("glow_lava", a5.SLAG), vein_pts, 0.75, af.Y_VEIN, 0.6)

    # ---------- chaminés soltas (o marco lê de qualquer ponto), galpões de telhado de latão ----------
    lone = [((-84.0, 36.0), 18.0), ((80.0, -50.0), 17.0), ((30.0, 88.0), 16.0), ((-88.0, -62.0), 15.0)]
    for k, (c, h) in enumerate(lone):
        if math.hypot(*c) < z.rim_r(math.atan2(c[1], c[0])) - 6.0:
            a5.chimney(z, dn, c, h, 1.0, k)
            z.block(c, 7.0)
    sheds = []
    for k, (c, rot) in enumerate((((-24.0, 24.0), 20.0), ((27.0, 22.0), -30.0), ((-34.0, -20.0), 70.0), ((22.0, -18.0), 10.0), ((-44.0, 68.0), 40.0),
                                  ((16.0, 76.0), -15.0), ((-24.0, -78.0), 0.0), ((84.0, -40.0), 60.0), ((-84.0, -58.0), 30.0))):
        if z.free(c[0], c[1], 6.5, HUB_R + 6.0):
            act4_dress.house(z, dn, c, rot, 6.0, 4.4, 2.5, wall=(0.44, 0.42, 0.43) if k % 2 else (0.5, 0.47, 0.46), roof=a5.BRASS if k % 3 else a5.BRONZE,
                             name="galpao")
            z.block(c, 6.0)
            sheds.append(c)
    print("galpoes: %d" % len(sheds))

    # ---------- relevo: morros de basalto ----------
    for i, (c, r, lv) in enumerate([((92.0, 64.0), 7.0, 2), ((-96.0, 70.0), 7.0, 2), ((100.0, 8.0), 6.0, 1), ((-102.0, -8.0), 6.0, 2),
                                     ((60.0, -96.0), 6.5, 2), ((-64.0, 92.0), 6.0, 1)]):
        z.hill("morro_%d" % i, c, r, lv, rock="cliff_rock", top="hill_grass", step=1.8)

    for i, (c, r) in enumerate([((50.0, 22.0), 3.6), ((-50.0, 24.0), 3.4), ((-14.0, 24.0), 3.0), ((70.0, 62.0), 4.0), ((-30.0, -24.0), 3.2)]):
        if z.free(c[0], c[1], 6.0, HUB_R + 8.0):
            z.terrace("laje_%d" % i, c, r, 1 + i % 2, top="hill_grass")

    # ---------- altares e monstros ----------
    hints = af.altars(z, ALTARS)
    for x, zz in ((-30.0, -50.0), (40.0, -46.0), (-72.0, -58.0), (22.0, 24.0), (-42.0, -14.0), (38.0, 30.0), (-20.0, 76.0)):         # Fundidos
        af.graded(z, "molten", x, zz, 6.0, 2, 30.0)
    for x, zz in ((-44.0, -24.0), (26.0, -20.0), (72.0, -44.0), (-18.0, -72.0)):                 # Rubro Bruto + 2 Lâminas
        af.graded(z, "brute", x, zz, 5.0, 1, 50.0)
        af.graded(z, "blade", x, zz, 6.0, 2, 30.0)
    for x, zz in ((-38.0, 22.0), (16.0, 38.0), (44.0, -14.0), (-80.0, -56.0), (84.0, 16.0)):      # Cães de Brasa: matilhas de 3
        af.graded(z, "hound", x, zz, 7.0, 3, 30.0)
    for x, zz in ((-66.0, -66.0), (48.0, -44.0)):                                                # Carrasco + 2 Fundidos
        af.graded(z, "headsman", x, zz, 5.0, 1, 90.0)
        af.graded(z, "molten", x, zz, 6.0, 2, 30.0)
    af.graded(z, "bearer", YARD[0] + 8.0, YARD[1], 4.0, 1, 60.0)                                 # o Pátio: Porta-Estandarte + 3 Lâminas
    af.graded(z, "blade", YARD[0] + 8.0, YARD[1], 5.0, 3, 30.0)
    af.wave(z, 25, -30.0, -60.0, ids=af.ECHOES, route=[(-42.0, -61.0), (-20.0, -62.0), (2.0, -58.0), (20.0, -63.0), (38.0, -60.0)])
    af.wave(z, 25, -52.0, 40.0, ids=af.ECHOES, route=[(-60.0, 30.0), (-48.0, 48.0), (-30.0, 60.0), (-10.0, 62.0)])
    for x, zz in ((26.0, -14.0), (-26.0, -16.0), (8.0, 42.0)):
        af.wave(z, 50, x, zz, r=5.0, n=3, family="hound")
    af.wave(z, 75, -36.0, 12.0, ids=[e + "_elite" for e in af.ECHOES])
    z.data["boss_hint"] = [{"id": BOSS_ID, "name": "A Matilheira", "level": 58, "pos": list(KENNEL), "arena_r": KENNEL_R, "mother_altar": True,
                            "note": "chefe de campo 2 (trio); altar-mãe (D11); F2 invoca 3 Cães de Brasa; Caçada (quem fica a > 12 m do aliado)"}]
    for name, quests in (("S1", (LINE_Q,)), ("S2", (LINE_Q, ARENA_Q)), ("S4", (LINE_Q, ARENA_Q, FOUNDRY_Q, CHAMPION_Q))):
        print("vivos %s: %d (x%.2f) | com o Tributo em 100: %d" % (name, af.live_count(z, quests), af.VOTIVE_MULT, af.live_count(z, quests, tribute=100)))

    # ---------- borda e o pouco que cresce ----------
    z.cliffs(snow=False)
    dead = [(0.34, 0.32, 0.32), (0.4, 0.37, 0.35), (0.28, 0.27, 0.28)]
    z.scatter("dead_tree", [((-96.0, 30.0), 12, 4), ((92.0, 40.0), 12, 4), ((-30.0, 98.0), 12, 4), ((70.0, 80.0), 14, 5), ((-70.0, 78.0), 12, 4)],
              0, (1.8, 4.6, 1.8), dead, margin=5.0, spacing=5.0, hub_r=44.0)
    z.rim_belt(48, (1.8, 4.6, 1.8), dead, kind="dead_tree")
    obs = z.data["obstacles"]
    nrnd = random.Random(717)
    free = lambda x, zz, m: z.free(x, zz, m + 1.5, HUB_R + 6.0)
    nature.scatter(z.ob, free, nrnd, "rock", [((0, 0), 102, 44)], (1.5, 1.0, 1.3), [(0.36, 0.35, 0.37), (0.3, 0.29, 0.31), (0.44, 0.43, 0.44)], margin=3.8,
                   spacing=4.0, scale=(0.7, 1.6), avoid=obs)
    nature.clear_banks(obs, z.rivers, [], RIVER_W)

    # ---------- acabamento (sorteio próprio: a sim só ganha colisores no fim) ----------
    dn._solid = None
    dn.road_edges((0.5, 0.48, 0.46), extra=1.6, wvar=0.4)
    stone_m = dn.m("seixo_basalto", (0.32, 0.31, 0.33))
    dn.roadside(stone_m, dn.m("capim_seco", (0.56, 0.5, 0.38)), every=9.0, tuft_h=0.45)
    a5.altar_ground(dn, hints, GROUND)
    rnd = random.Random(719)
    starts = []
    poly = z.rivers[0]
    for i in range(6, len(poly) - 6, 5):                      # veios que saem das margens do rio, para os dois lados
        t = (poly[i + 1] - poly[i - 1]).normalized()
        nr = Vector((-t.y, t.x))
        for s in (-1, 1):
            if rnd.random() < 0.7:
                q = poly[i] + nr * s * (RIVER_W * 0.5 + 0.6)
                starts.append(((q.x, q.y), math.degrees(math.atan2(nr.y * s, nr.x * s))))
    a5.slag_veins(dn, starts, rnd)
    a5.slag_veins(dn, [((MOTHER[0] - 12.0, MOTHER[1] + 4.0), 150.0), ((MOTHER[0] + 14.0, MOTHER[1] + 6.0), 40.0), ((FOUNDRY[0] - 12.0, FOUNDRY[1] + 8.0), 120.0),
                       ((FOUNDRY[0] + 13.0, FOUNDRY[1] + 9.0), 60.0)], rnd, L=(6.0, 12.0))
    dn._solid = None
    a5.basalt_columns(z, dn, dn.spots([((0, 0), 100, 30)], r=2.4, spacing=15.0, blocked=True, road=2.5, water=2.5, rim=5.0))
    crust, crust_t = dn.m("escoria_crosta", a5.SLAG_CRUST), dn.m("escoria_crosta_topo", (0.34, 0.3, 0.3))
    for x, zz in dn.spots([((0, -36), 96, 60)], r=2.0, spacing=8.0, blocked=True, road=2.0, water=0.6):      # placas de crosta fria perto do rio
        if abs(zz - min(poly, key=lambda p: (p - Vector((x, zz))).length).y) < 16.0:
            dn.slab("crosta", crust, crust_t, (x, zz), rnd.uniform(1.2, 2.4), 0.14, sx=rnd.uniform(1.0, 1.6), rot=rnd.uniform(0, 180))
    soot = dn.m("patch_fuligem_chao", tuple(k * 0.82 for k in act2_dress.floor_tone_colors(GROUND, 0.13)[1]))
    for x, zz in dn.spots([((0, 0), 100, 40)], r=1.6, spacing=11.0, blocked=True, road=2.5, water=2.0):      # línguas de fuligem ao vento
        pts = [Vector((x + t * 1.0, zz - t * 0.3 + 0.5 * math.sin(t * 0.9 + x))) for t in range(-4, 5)]
        dn.strip("campo", soot, pts, 1.6, 0.0029, 0.5, taper="point")
    scrap, scrap_d = dn.m("sucata_bronze_0", a5.BRONZE), dn.m("sucata_bronze_1", a5.BRONZE_D)
    for i, (x, zz) in enumerate(dn.spots([((0, 0), 100, 54)], r=1.0, spacing=8.5, blocked=True, road=2.0, water=1.5)):      # sucata, moldes e lingotes
        if i % 3 == 0:
            for j in range(3):
                dn.box("campo", scrap if j % 2 else scrap_d, (x + 0.5 * j, zz + 0.2 * j), (0.9, 0.22, 0.34), 30.0 * i + 12.0 * j, 0.22 * j)
        elif i % 3 == 1:                                      # molde de areia partido (duas metades) com a peça dentro
            dn.box("campo", dn.m("molde_areia", (0.5, 0.46, 0.4)), (x, zz), (1.5, 0.3, 0.9), 25.0 * i, 0.0)
            a5.sword(dn, "campo", (x + 0.9, zz + 0.5), 1.0, 70.0, 25.0 * i, 0.0, blade=a5.BRONZE, guard=a5.BRONZE_D)
        else:
            dn.cyl("campo", scrap_d, (x, zz), 0.5, 0.42, 0.1, 0.02, 7, 0.0, tilt=(8, 5))
            dn.cyl("campo", dn.m("ferro_velho", (0.4, 0.39, 0.41)), (x + 0.8, zz - 0.3), 0.07, 0.05, 1.3, 0.0, 4, 30.0 * i, tilt=(26, 10))
        dn.pebbles("campo", stone_m, (x + 0.8, zz + 0.3), 3, 0.8)
    for br in z.data.get("bridges", []):                      # braseiros nas cabeceiras das pontes
        a = math.radians(br["rot"])
        t, nr = Vector((math.cos(a), -math.sin(a))), Vector((math.sin(a), math.cos(a)))
        for s in (-1, 1):
            for e in (-1, 1):
                q = Vector(br["pos"]) + t * e * (br["len"] * 0.5 + 1.6) + nr * s * (br["w"] * 0.5 + 1.1)
                if dn.ok(q.x, q.y, 0.5, road=0.3, water=0.3):
                    dn.brazier((q.x, q.y), 1.1, g="ponte")
                    dn.solid(q.x, q.y, 0.9, 0.9, 1.4)
    for k, (name, frac) in enumerate((("sul", 0.4), ("norte", 0.3), ("leste", 0.6), ("oeste", 0.6), ("laco_se", 0.5), ("laco_ne", 0.3), ("laco_no", 0.75))):
        rp = z.road_polys[name]
        i = int(len(rp) * frac)
        t = (rp[i + 1] - rp[i - 1]).normalized()
        q = rp[i] + Vector((-t.y, t.x)) * 3.6
        if dn.ok(q.x, q.y, 0.5, road=0.4, water=2.0):
            dn.signpost((q.x, q.y), along(t.x, t.y))
    # S4 "A Última Manhã": brotos no basalto (ao sul do rio)
    for i, (x, zz) in enumerate(d_s4.spots([((0, 20), 84, 150)], r=0.7, spacing=4.6, blocked=False, road=0.6, water=3.0)):
        if math.hypot(x, zz) < HUB_R + 2.5:
            continue
        d_s4.tuft("campo", d_s4.m("broto", a5.SPROUT) if i % 3 else d_s4.m("broto_claro", a5.SPROUT_L), (x, zz), 0.5, 0.55, 6)

    # ---------- dados para a integração (WP5) ----------
    r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    z.data["future_portals"] = [
        {"id": "to_dg_foundry", "pos": r2(f_portal), "arrive": r2(f_front), "target_map": "dg_foundry", "label": "Fundição de Almas (Lv 58-59)",
         "level": 58, "if": ARENA_Q},
        {"id": "to_throne_citadel", "pos": list(t_out), "arrive": list(t_in), "target_map": "throne_citadel", "label": "Cidadela do Trono (Lv 59-60)",
         "level": 59, "if": FOUNDRY_Q},
    ]
    z.data["portal_gate_hint"] = {"to_city_concordia": {"note": "a volta é livre; a ida (city_concordia/to_field_forge) pede nível 57 + hx5_line"}}
    z.data["arrive_from_city_concordia"] = list(arrive)
    z.data["arrive_from_throne_citadel"] = list(t_in)
    z.data["stage_tags"] = [{"tag": "s2_cristal", "if": ARENA_Q}, {"tag": "s0_fundicao", "unless": ARENA_Q}, {"tag": "s2_fundicao", "if": ARENA_Q},
                            {"tag": "s0_portao", "unless": FOUNDRY_Q}, {"tag": "s3_portao", "if": FOUNDRY_Q}, {"tag": "s4_manha", "if": CHAMPION_Q}]
    z.data["crystal_hint"] = {"pos": r2(crystal), "if": ARENA_Q}
    z.data["altar_hints"] = hints
    z.data["tribute"] = True
    z.data["tribute_hint"] = {"altars": len(hints), "safe_r": af.ALTAR_SAFE_R,
                              "waves": "spawners com tribute_min: 25 = patrulha de eco (monster_ids, rota), 50 = matilhas de Cães, 75 = eco elite",
                              "mother": BOSS_ID, "note": "S4 (hx5_champion): todos os altares secam (`unless`); o medidor só sobe com o Arauto"}
    z.data["monster_hint"] = dict(af.FAMILIES, altar=af.ALTAR_ID, boss=BOSS_ID, echoes=af.ECHOES, echoes_elite=[e + "_elite" for e in af.ECHOES],
                                  grades="<família>_g1 (unless hx5_arena) / <família>_g2 (if hx5_arena); ids PROVISÓRIOS (WP3 define, WP5 troca)")
    z.data["poi"] = {"acampamento": [0.0, 4.0], "forja": r2(forge_front), "patio": [YARD[0] + YARD_R + 2.0, YARD[1]], "canil": [KENNEL[0] - 3.0, KENNEL[1] - 3.0],
                     "fundicao": r2(f_front), "portao": list(t_in), "rio": [0.5, -30.0], "desertor": [DESERTER[0] + 6.0, DESERTER[1] - 4.0],
                     "carvoeiro": [CHARCOAL[0] - 7.0, CHARCOAL[1] + 0.5], "juramento": [OATH[0] - 7.0, OATH[1] - 3.0], "olheiros": r2(look_front),
                     "chegada": list(arrive)}
    z.data["landmark"] = {"id": "chamines_de_bronze", "pos": [MOTHER[0], MOTHER[1] - 9.0], "height": 20.0, "reach": r2(forge_front),
                          "others": [list(c) for c, _h in lone]}
    z.data["living_hint"] = [
        {"id": "clan_hauler", "carry": "carry_crate", "route": [list(H(8.0, -85.0)) + [6.0], list(gate(-90.0)), [-3.0, -26.0, 5.0], list(gate(-90.0))], "if": ARENA_Q},
        {"id": "clan_sentry", "flow": True, "route": [list(H(10.6, -92.0)), list(H(10.8, 2.0)), list(H(10.2, 92.0)), list(H(10.5, 178.0))]},
    ]
    z.data["gather_hint"] = [
        {"item": "Bronze Jurado", "shape": "ore", "pos": [YARD[0] + 22.0, YARD[1] + 14.0], "radius": 6.0, "count": 3},
        {"item": "Bronze Jurado", "shape": "ore", "pos": [-14.0, -50.0], "radius": 6.0, "count": 3},
        {"item": "Brasa de Juramento", "shape": "star", "pos": [MOTHER[0] + 16.0, MOTHER[1] + 14.0], "radius": 5.0, "count": 2},
        {"item": "carvão (lateral do Carvoeiro)", "shape": "crate", "pos": [CHARCOAL[0] - 10.0, CHARCOAL[1] + 10.0], "radius": 5.0, "count": 4},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "basalto escuro; glow_lava = Rio de Escória (water_tints; plano, matiz laranja); "
                                                                  "cristal do Acampamento só em S2; pontes = únicos cruzamentos"}
    z.data["hangouts"] += [[j_n[0] + 4.0, j_n[1] + 5.0], [j_e[0] - 4.0, j_e[1] + 3.0], [j_s[0] + 4.0, j_s[1] - 4.0], [j_w[0] + 4.0, j_w[1] + 4.0]]
    safe = [("chegada", arrive), ("chegada do Trono", t_in), ("cristal", crystal), ("frente da Fundição", f_front)] + \
           [("npc " + k, v) for k, v in z.data["npcs"].items()]
    for b in af.altar_conflicts(z, hints, safe):
        print("ALTAR_CONFLICT %s: %s (mínimo %.0f m)" % (ZONE, b, af.ALTAR_SAFE_R))

    act5_ready.promote(z.data)
    lots = (dn, d_s2, d_f0, d_f2, d_t0, d_t3, d_s4)
    for name, col in a5.red_conflicts(lots, z.M):
        print("RED_CONFLICT %s: %s %s (AC5-24: vermelho saturado no chão/brilho)" % (ZONE, name, col))
    for d in lots:
        d.flush()
    cams = dict(z.data["poi"], forja=[MOTHER[0], MOTHER[1] + 6.0], patio=list(YARD), canil=[KENNEL[0] + 2.0, KENNEL[1] + 2.0],
                fundicao=[FOUNDRY[0], FOUNDRY[1] + 6.0], portao=[t_in[0] + 2.0, t_in[1] - 2.0], juramento=list(OATH))
    poi = cams.get(os.environ.get("FORGE_POI", "forja"), cams["forja"])
    data = z.finish(export, poi=tuple(poi), ground=GROUND)
    act3_fields.walk_check(data, extra={"boss": list(KENNEL), "marco": z.data["landmark"]["reach"], "fundicao": r2(f_portal), "trono": list(t_out)})
    af.markers(z)
    af.poi_camera()
    af.stage_hide(z, "FORGE_STAGE", {"s0": ("s2_cristal", "s2_fundicao", "s3_portao", "s4_manha"), "s2": ("s0_fundicao", "s3_portao", "s4_manha"),
                                     "s3": ("s0_fundicao", "s0_portao", "s4_manha"), "s4": ("s0_fundicao", "s0_portao")})
    return data
