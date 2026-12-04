"""Acampamento da Concórdia (city_concordia, hub sitiado do Ato V "O Tributo", Lv 55-60): a aliança de todos os atos
acampada num vale de cinza de Ferrúndia. GDD design/gdd/ato5-tributo-55-60.md (§0 D1-D3/D15, §2.1-§2.3, §10.3, §12 WP2).
Vale fechado de ~240 m, morros de cinza em volta. O hub nunca tem monstro hostil, altar nem Tributo (AC5-09): este
arquivo não grava nenhum spawner.

  * CENTRO   o Acampamento (paliçada de troncos + anel de carroças de lona, r = 30): praça com a Mesa da Concórdia, o
             cristal e os serviços; nos quadrantes, o chão das tendas dos cinco povos (S0: estoque do cerco; S1: as tendas)
             e o Mastro das Cinco Bandeiras (marco, 16 m, nordeste, fora das avenidas).
  * NORTE    a Linha de Estacas: arco de estacas a 56 m do centro, com o vão da estrada (o trecho do Cerco Vivo de S0);
             depois dela a garganta norte -> field_forge (Forjas de Bronze; nível 57 + hx5_line).
  * LESTE    Cemitério de Bandeiras (POI) e, a nordeste, a Tenda do Cronista (cabana).
  * SUL      Poço da Aliança (POI) e, a sudeste, a Pedra das Cinco Bandeiras (santuário).
  * OESTE    a garganta oeste -> field_ash (Campos de Cinza, nível 55); a sudoeste, a chegada de Semeadura (garganta de
             rumo 215: sai-se de Semeadura pelo rumo 16 e chega-se aqui pelo lado oposto, `_check_world_layout` +-30 graus;
             o GDD diz "chegada W": fica na metade oeste, mas o W puro é do portão dos Campos de Cinza) e o Acampamento
             dos Feridos (acampamento) entre as duas estradas.
  Lugares: Tenda do Cronista (cabin), Acampamento dos Feridos (camp), Pedra das Cinco Bandeiras (shrine); sem entrada de
  masmorra (regra de cidade, como o city_port e o city_semeadura: as masmorras ficam nos campos).

Leitura de cima: ilha de LONA CLARA e madeira (carroças, tendas, chão batido claro) num chão de cinza; as cinco cores dos
povos só em pano (o cata-vento do Mastro, estandartes, fitas); a Linha de Estacas é um arco claro ao norte; o Cemitério,
uma mancha escura salpicada de panos desbotados. Nada vermelho saturado no chão (D15, AC5-24; `act5_dress.red_conflicts`).

Pilha de planos do chão (mm): manchas do vale 0,8/1,6/2,4 · terra pisada em volta do acampamento 3,2 (+0,8 das manchas
dela = 4,0) · berma da Linha 3,6 · valeta 4,4 · manchas de POI 5,2 · chão do acampamento e dos lugares 6,0 ·
acostamento 9,8 · trilha 10,8 · estrada 12 · praça 14 (anéis do calçamento 15,2).

Estágios (WorldState; data["stage_tags"], o catálogo liga em conquest_vis; lote com tag nunca colide, o JSON não muda):
  pal_estacas_obra (até hx5_line) / pal_estacas_pronta (hx5_line): a Linha por fazer / completa, com as flâmulas dos povos
      (nomes do Cerco Vivo: `MapsCatalog.siege_conquest_vis` procura `pal_<trecho>_obra|pronta`)
  s0_cerco (até hx5_line): estoque do cerco no chão das tendas, frisas dentro do portão norte, esteiras de feridos
  s1_povos (hx5_line): as tendas dos cinco povos (Aurora, elfos, clãs livres de Kharzun, Lumeria, Semeadura)
  s4_manha (hx5_epilogue): "A Última Manhã": brotos na cinza assentada e fitas nos portões

Cerco Vivo de um trecho só (S0): SEGMENTS + data["raids"] (rota `cerco_estacas`, alvo no vão da Linha, fora do
acampamento; a investida de Votivos PARA na Linha, GDD §2.3).

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_concordia <pasta_png> --export
    (CONCORDIA_POI=<linha|cemiterio|poco|chegada|cronista|feridos|pedra|mastro|portao_o|portao_n|praca> escolhe o alvo da
     CAM_poi; CONCORDIA_STAGE=<s0|s1|s4> esconde, só na foto, os lotes dos outros estágios: sem ele a foto mostra todos)
"""
import math
import os
import random

import bpy
from mathutils import Vector

import act2_dress
import act5_dress
import act5_ready
import nature
import places
import town_dress
import zone_lib
from act4_dress import H, facing, loc, tang
from act5_dress import PEOPLES
from dress import Dress
from zone_lib import Zone, B, mat

ZONE = "city_concordia"
TOWN_C, TOWN_R = (0.0, 0.0), 30.0
PLAZA_R = 13.0
GATE_W, GATE_E, GATE_S, GATE_N = 180.0, 0.0, 90.0, -90.0        # graus do jogo (x = cos, z = sin; 90 = sul)
GATES = [(GATE_W, 3.4), (GATE_E, 3.4), (GATE_S, 3.4), (GATE_N, 3.4)]
ASH_DEG, FORGE_DEG, SEMEADURA_DEG = 180.0, -90.0, 125.0         # gargantas: oeste, norte e sudoeste (rumo 215)
SEMEADURA_ARRIVE = act5_ready.SEMEADURA_NORTH_ARRIVE            # chegada em city_semeadura (build_semeadura imprime "BACK concordia")
MAST = H(21.0, -45.0)                    # Mastro das Cinco Bandeiras (nordeste do acampamento)
TOWERS = (45.0, 135.0, -135.0)           # torres de vigia na paliçada (a do nordeste é o Mastro)
# chão das tendas dos povos: id -> (raio, grau). S0 = estoque do cerco; S1 = a tenda (um colisor só, do lote neutro)
TENTS = {"aurora": (20.5, -122.0), "elfos": (20.5, -152.0), "kharzun": (20.5, 152.0), "semeadura": (20.5, 122.0), "lumeria": (20.5, 58.0)}
LINE_R = 56.0
CEMETERY = (76.0, -6.0)
WELL = (4.0, 70.0)
CHRONICLER = (61.0, -36.0)
HOSPITAL = (-72.0, 30.0)
STONE5 = (57.0, 49.0)
# Cerco Vivo (GDD §2.3, act2-siege-life): UM trecho. id -> (arco em graus em volta do acampamento, quest que o fecha).
# = MapsCatalog.SIEGE["city_concordia"]["segments"] (ids e quests), a criar no WP5.
SEGMENTS = {"estacas": ((-138.0, -42.0), "hx5_line")}
LINE_Q, EPILOGUE_Q = "hx5_line", "hx5_epilogue"

GROUND = act5_dress.ASH


def polar(z, deg, inset):
    a = math.radians(deg)
    r = z.rim_r(a) - inset
    return (round(math.cos(a) * r, 1), round(math.sin(a) * r, 1))


def fc(a):
    """Quem está no ângulo `a` em volta do centro e olha para o centro."""
    return facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=61, palette={
        "road": (0.7, 0.64, 0.54), "street": (0.76, 0.72, 0.64), "cliff_rock": (0.5, 0.48, 0.46), "cliff_rock_d": (0.38, 0.37, 0.36),
        "cliff_grass": (0.62, 0.6, 0.56), "hill_grass": (0.66, 0.64, 0.6),
    })
    dn = Dress(z, seed=301)
    d_obra = Dress(z, seed=302, tag="pal_estacas_obra")
    d_pronta = Dress(z, seed=303, tag="pal_estacas_pronta")
    d_s0 = act5_dress.OneLot(z, seed=304, tag="s0_cerco")
    d_s1 = act5_dress.OneLot(z, seed=305, tag="s1_povos")
    d_s4 = Dress(z, seed=306, tag="s4_manha")
    z.trail_color = (0.62, 0.57, 0.49)

    # ---------- gargantas e passagens ----------
    sw_out, sw_in = polar(z, SEMEADURA_DEG, 7), polar(z, SEMEADURA_DEG, 17)
    w_out, w_in = polar(z, ASH_DEG, 7), polar(z, ASH_DEG, 17)
    n_out, n_in = polar(z, FORGE_DEG, 7), polar(z, FORGE_DEG, 17)
    print("BACK semeadura (target_pos da porta norte de Semeadura; act5_ready.ARRIVE)", sw_in)
    print("BACK field_ash", w_in, "| BACK field_forge", n_in)
    z.portal("to_city_semeadura", sw_out, "city_semeadura", SEMEADURA_ARRIVE, "Forte Semeadura (Lv 50-55)")
    for p, deg in ((w_out, ASH_DEG), (n_out, FORGE_DEG)):                # mapas do WP4: garganta aberta, portal em future_portals
        z.portal_angles.append(math.radians(deg))
        z.block(p, 7)
    z.data["spawn"] = list(sw_in)
    z.cam_game = TOWN_C

    # ---------- chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.07)
    dn.mottle([("vale_claro", tones[0]), ("vale_esc", tones[1]), ("vale_po", (0.63, 0.61, 0.58))], [((0, 0), 104, 120)], y=act5_dress.Y_MOTTLE, rmin=3.0, rmax=7.0)
    ring = [Vector(H(39.0, 360.0 * i / 72)) for i in range(73)]
    dn.strip("pisado", dn.m("patch_pisado", act5_dress.ASH_D), ring, 19.0, act5_dress.Y_WORN, 0.22)
    z.patch("acampamento", TOWN_C, TOWN_R + 1.4, act5_dress.CAMP_FLOOR, y=act5_dress.Y_CAMP)
    z.M["pave_praca_concordia"] = mat("pave_praca_concordia", act5_dress.PLAZA)
    z.plaza("praca", TOWN_C, PLAZA_R, "pave_praca_concordia")
    z.patch("cemiterio", CEMETERY, 15.5, (0.45, 0.44, 0.43), y=act5_dress.Y_PATCH)
    z.patch("poco", WELL, 8.0, (0.7, 0.68, 0.63), y=act5_dress.Y_CAMP)
    z.patch("cronista", CHRONICLER, 10.0, (0.66, 0.62, 0.55), y=act5_dress.Y_CAMP)
    z.patch("feridos", HOSPITAL, 14.0, (0.68, 0.65, 0.58), y=act5_dress.Y_CAMP)
    z.patch("pedra", STONE5, 8.5, (0.66, 0.64, 0.6), y=act5_dress.Y_CAMP)

    # ---------- estradas (curvas; os anéis fecham a volta: norte <-> leste <-> ronda sul <-> oeste <-> norte) ----------
    gate = lambda g: H(TOWN_R + 1.0, g)
    j_w, j_e, j_s, j_n, j_sw = (-44.0, 4.0), (45.0, 3.0), (-1.0, 49.0), (1.0, -45.5), (-39.0, 35.0)
    line_gap = H(LINE_R, GATE_N)
    z.road("cinza", [w_out, w_in, (-80.0, 5.0), (-66.0, -3.0), (-54.0, 1.0), j_w, (-38.0, 1.5), gate(GATE_W)])
    z.road("forja", [gate(GATE_N), (2.0, -39.0), j_n, (-1.0, -52.0), line_gap, (2.0, -68.0), (-3.0, -80.0), n_in, n_out])
    z.road("leste", [gate(GATE_E), (38.0, 1.0), j_e, (54.0, -2.5), (61.5, -5.0)])
    z.road("sul", [gate(GATE_S), (1.5, 40.0), j_s, (0.5, 56.0), (3.0, 62.5)])
    z.road("semeadura", [sw_out, sw_in, (-47.0, 57.0), (-43.5, 45.0), j_sw], end_clearing=False)
    z.road("anel_ne", [j_n, (18.0, -43.0), (33.0, -33.5), (43.0, -18.0), j_e], w=3.6, end_clearing=False)
    z.road("anel_no", [j_n, (-16.0, -43.0), (-32.0, -33.0), (-42.5, -16.0), j_w], w=3.6, end_clearing=False)
    z.road("ronda_so", [j_w, (-48.5, 20.0), j_sw, (-22.0, 46.0), j_s], w=3.6, end_clearing=False)
    z.road("ronda_se", [j_s, (16.0, 47.0), (31.0, 39.0), (42.5, 23.0), j_e], w=3.6, end_clearing=False)
    for g, _hw in GATES:
        z.road("av_%d" % int(g), [H(PLAZA_R - 1.0, g), H(TOWN_R - 2.0, g), gate(g)], w=4.6, material="street", end_clearing=False)
    z.arrival(sw_in, sw_out, r=6.0, name="chegada_semeadura")
    z.arrival(w_in, w_out, r=5.5, name="chegada_oeste")
    z.arrival(n_in, n_out, r=5.5, name="chegada_norte")
    for p in (sw_in, w_in, n_in):
        z.block(p, 8.0)
    avs = tuple("av_%d" % int(g) for g, _hw in GATES)
    dn.road_edges((0.52, 0.5, 0.46), extra=1.6, wvar=0.4, skip=avs)

    # ---------- o Acampamento ----------
    act5_dress.palisade(z, dn, TOWN_C, TOWN_R, GATES, towers=TOWERS)
    z.block(TOWN_C, TOWN_R + 3.0)
    z.data["town"] = {"center": list(TOWN_C), "radius": TOWN_R, "gates": [list(H(TOWN_R, g)) for g, _hw in GATES]}
    act5_dress.mast(z, dn, MAST)
    act5_dress.council_table(z, dn, TOWN_C)
    p_lt, p_dk = act2_dress.floor_tones(dn, "praca", act5_dress.PLAZA, 0.1)
    dn.strip("praca", p_dk, [Vector(H(PLAZA_R - 1.6, 360.0 * i / 48)) for i in range(49)], 0.7, 0.0152)
    dn.strip("praca", p_lt, [Vector(H(5.2, 360.0 * i / 32)) for i in range(33)], 0.6, 0.0152)
    # toldos dos ofícios (lona clara com listra: leem de cima), carga e lampiões
    dn.awning(H(13.4, -38.0), 3.4, 2.6, fc(-38.0), act5_dress.CANVAS, stripes=act5_dress.BRONZE)
    dn.awning(H(13.4, 24.0), 3.2, 2.6, fc(24.0), act5_dress.CANVAS_D, stripes=(0.5, 0.62, 0.52))
    dn.cargo(H(14.8, -164.0), 4, 1.2)
    act5_dress.service_props(dn, TOWN_C, H)
    # serviços em roda (ids provisórios do GDD §2.2; nomes, papéis e falas são do catálogo, WP5). O sul da praça fica aberto.
    services = (("concordia_leader", 8.6, -105.0), ("concordia_board", 9.6, -72.0), ("concordia_smith", 9.8, -38.0),
                ("concordia_trainer", 9.8, -10.0), ("concordia_alchemist", 9.8, 24.0), ("concordia_merchant", 9.8, 56.0),
                ("concordia_auctioneer", 9.8, 124.0), ("concordia_storage", 9.8, 156.0), ("concordia_hunt_intendant", 9.8, -164.0),
                ("concordia_relic", 9.8, -134.0))
    for nid, r, a in services:
        x, zz = H(r, a)
        z.npc(nid, x, zz, fc(a))
    # tratador de montarias (Corcel de Bronze, H): por dentro do portão sul, ao lado da rua (5 m livres), virado para a praça.
    # Só o marcador: não sorteia nem põe obstáculo (o JSON ganha só esta linha, o GLB não muda).
    x, zz = H(18.5, 76.0)
    z.npc("concordia_mount_keeper", round(x, 2), round(zz, 2), fc(76.0))
    q = H(12.2, -38.0)
    z.ob("anvil", q[0], q[1], (1.0, 0.9, 0.6), 30.0)
    q = H(12.2, 24.0)
    z.ob("cauldron", q[0], q[1], (1.1, 1.0, 1.1))
    q = H(12.6, 56.0)
    z.ob("stall", q[0], q[1], (2.8, 2.2, 1.8), fc(56.0), color=(0.86, 0.8, 0.64))
    q = H(12.6, 124.0)
    z.ob("stall", q[0], q[1], (2.8, 2.2, 1.8), fc(124.0), color=(0.74, 0.62, 0.36))
    for i, a in enumerate((150.0, 157.0, 164.0)):
        q = H(12.4, a)
        z.ob("crate" if i % 2 == 0 else "barrel", q[0], q[1], (1.0, 1.0, 1.0) if i % 2 == 0 else (0.8, 1.0, 0.8), i * 25.0)
    crystal = H(6.6, 78.0)
    for a in (45.0, 135.0, -45.0, -135.0):
        z.ob("lamp", *H(PLAZA_R + 1.0, a), (0.4, 3.0, 0.4))
    for a in (104.0, 76.0):
        z.ob("bench", *H(PLAZA_R + 2.0, a), (1.8, 0.8, 0.6), -a, solid=False)
    # pátio de armas (sudeste): bonecos de treino com o escudo de cada povo, cavalete e alvo
    for i, a in enumerate((20.0, 29.0, 38.0)):
        dn.drill_post(H(19.0, a), fc(a), shield=PEOPLES[i][1])
    dn.weapon_rack(H(22.0, 24.0), fc(24.0))
    dn.target(H(22.6, 36.0), fc(36.0))
    # fogo de cozinha comum (sudoeste da praça) e a lenha
    dn.cookfire(H(16.8, 98.0), 1.15, 20.0)
    z.ob("pillar", *H(16.8, 98.0), (1.7, 1.0, 1.7), visible=False)
    dn.woodpile(H(19.6, 104.0), 30.0, 3, 2.2)
    # o chão das tendas dos povos: S0 estoque do cerco / S1 a tenda de cada povo + o enviado (NPC `if hx5_line`)
    for k, (pid, _col) in enumerate(PEOPLES):
        r, a = TENTS[pid]
        c = H(r, a)
        act5_dress.tent_site(z, c)
        act5_dress.stockpile(d_s0, c, tang(a), k)
        act5_dress.people_tent(d_s1, pid, c, fc(a))
        x, zz = H(r - 4.4, a + 5.0)
        z.npc("concordia_envoy_%s" % pid, x, zz, fc(a + 5.0))
    # S0: frisas atravessadas dentro do portão norte (o lado do cerco) e esteiras dos feridos que não couberam lá fora
    for s in (-1, 1):
        d_s0.spikes(H(TOWN_R - 4.4, GATE_N + s * 13.0), tang(GATE_N) + s * 24.0, 2.8, color=act5_dress.WOOD_D)
    for k, a in enumerate((-68.0, -60.0, -112.0)):
        town_dress.bedroll(d_s0, H(22.4, a), -a + 90.0, k, bundle=k == 0)
    # sentinelas: dois por portão (fighter no catálogo) e a vigia da ronda por dentro das carroças (rota em living_hint)
    gi = 0
    for g, hw in GATES:
        for s in (-1, 1):
            x, zz = H(TOWN_R - 3.2, g + s * math.degrees((hw + 1.8) / TOWN_R))
            z.npc("concordia_g_%s_%d" % ("spearman" if gi % 2 == 0 else "crossbow", gi), x, zz, fc(g) + 180.0)
            gi += 1
    z.data["hangouts"] = [list(H(15.8, a)) for a in (8.0, 45.0, 70.0, 112.0, 138.0, 166.0, -170.0, -112.0, -68.0, -22.0)] + \
                         [list(H(5.6, 200.0)), list(H(5.6, -20.0)), list(H(6.6, 120.0)), list(H(20.5, 82.0)), list(H(20.5, -100.0))]

    # ---------- POIs e lugares ----------
    act5_dress.banner_graveyard(z, dn, CEMETERY, 13.0, entry=180.0)
    z.block(CEMETERY, 17.0)
    well_face = Vector((3.0 - WELL[0], 62.5 - WELL[1])).normalized()
    act5_dress.alliance_well(z, dn, WELL, (well_face.x, well_face.y))
    z.block(WELL, 9.0)
    crot = facing(-0.8, 0.6)                                  # a frente da tenda olha para sudoeste (o anel nordeste e a câmera)
    chron_npc, chron_front = act5_dress.chronicler_tent(z, dn, CHRONICLER, crot)
    z.npc("concordia_chronicler", round(chron_npc[0], 2), round(chron_npc[1], 2), crot)
    places._trail(z, "cronista", Vector(CHRONICLER), chron_front)
    z.block(CHRONICLER, 11.0)
    hosp_face = (0.94, -0.34)                                 # a frente olha para a ronda sudoeste
    healer, wounded, hosp_front = act5_dress.field_hospital(z, dn, HOSPITAL, hosp_face)
    z.npc("concordia_healer", round(healer[0], 2), round(healer[1], 2), facing(*hosp_face))
    for i, p in enumerate(wounded):                           # feridos (S0; NPCs `unless`/`if` no catálogo)
        z.npc("concordia_wounded_%s" % "abcd"[i], round(p[0], 2), round(p[1], 2), facing(*hosp_face))
    places._trail(z, "feridos", Vector(HOSPITAL), hosp_front)
    z.block(HOSPITAL, 15.0)
    stone_face = Vector((31.0 - STONE5[0], 39.0 - STONE5[1])).normalized()
    act5_dress.five_banner_stone(z, dn, STONE5, (stone_face.x, stone_face.y))
    # o NPC do santuário fica na beira do rochedo, do lado da trilha (o rochedo tem colisor: no centro ninguém chegava perto)
    z.npc("five_banners_stone", round(STONE5[0] + stone_face.x * 2.9, 2), round(STONE5[1] + stone_face.y * 2.9, 2), facing(stone_face.x, stone_face.y))
    places._trail(z, "pedra", Vector(STONE5), (STONE5[0] + stone_face.x * 5.4, STONE5[1] + stone_face.y * 5.4))
    z.block(STONE5, 9.5)
    z.data["places"] = [
        {"id": "tenda_cronista", "type": "cabin", "pos": list(CHRONICLER), "npc": "concordia_chronicler"},
        {"id": "feridos", "type": "camp", "pos": list(HOSPITAL), "npc": "concordia_healer"},
        {"id": "cinco_bandeiras", "type": "shrine", "pos": list(STONE5), "npc": "five_banners_stone"},
    ]

    # ---------- a Linha de Estacas e o cerco ----------
    (t0, t1), _q = SEGMENTS["estacas"]
    posts = act5_dress.stake_line(z, dn, d_obra, d_pronta, TOWN_C, LINE_R, t0, t1, gap=GATE_N)
    for i, p in enumerate(posts):                             # sentinelas élficas (GDD §10.3)
        z.npc("concordia_l_%s_%d" % ("archer" if i % 2 == 0 else "spearman", i), p[0], p[1], facing(p[0], p[1]))
    sergeant = (4.8, -50.4)
    z.npc("line_sergeant", sergeant[0], sergeant[1], facing(0.0, -1.0))
    line_in = H(LINE_R - 3.0, GATE_N)
    z.data["raids"] = [{"side": "cerco_estacas", "from": list(n_in), "route": [[-3.0, -80.0], [2.0, -68.0], list(H(LINE_R + 5.0, GATE_N)), list(line_gap)],
                        "target": list(line_in), "radius": 9.0, "unless": LINE_Q}]
    # marcadores de efeito (game/world/siege_fx.gd; no máximo 6 por mapa): as Chamas (leva que chegou sem ser repelida) nas
    # pilhas de estacas da Linha e a fumaça do fogo dos Feridos
    z.data["fx"] = [{"kind": "fire", "pos": list(H(LINE_R - 3.4, -106.0))}, {"kind": "fire", "pos": list(H(LINE_R - 3.4, -76.0))},
                    {"kind": "smoke_low", "pos": [round(HOSPITAL[0], 1), round(HOSPITAL[1] + 3.0, 1)], "unless": EPILOGUE_Q}]

    # ---------- postos das gargantas (visual): as cinco fitas atravessadas em cada entrada ----------
    sw_face = facing(math.cos(math.radians(SEMEADURA_DEG)), math.sin(math.radians(SEMEADURA_DEG)))
    for i, g in enumerate(act5_dress.gorge_post(z, dn, sw_in, SEMEADURA_DEG)):
        z.npc("concordia_arrival_guard_%s" % "ab"[i], round(g[0], 2), round(g[1], 2), sw_face)
    act5_dress.gorge_post(z, dn, w_in, ASH_DEG, kind="frisa")
    act5_dress.gorge_post(z, d_pronta, n_in, FORGE_DEG, kind="frisa", solid=False)      # só com a Linha pronta (em S0 o norte é do inimigo)
    # S0: a garganta norte fechada (frisas atravessadas na estrada, só visual: o portal fica em future_portals com `if hx5_line`)
    for k, t in enumerate((-2.6, 0.0, 2.6)):
        d_obra.spikes((n_in[0] + t, n_in[1] - 6.4 - 0.5 * (k % 2)), 8.0 * (k - 1), 2.6, color=act5_dress.WOOD_D)

    # ---------- morros de cinza (relevo visual, sólidos) ----------
    for name, c, r, lv in (("cinza_ne", (41.0, -79.0), 8.0, 2), ("cinza_se", (85.0, 33.0), 7.5, 2), ("cinza_so", (-20.0, 87.0), 8.0, 2),
                           ("cinza_no", (-75.0, -51.0), 8.5, 3), ("cinza_o", (-88.0, 58.0), 6.5, 1)):
        z.hill(name, c, r, lv, rock="cliff_rock", top="hill_grass", step=1.6)

    # ---------- relevo e vegetação morta ----------
    z.cliffs(snow=False)
    dead = [(0.5, 0.47, 0.44), (0.42, 0.4, 0.38), (0.58, 0.55, 0.5)]
    z.scatter("dead_tree", [((-30.0, -86.0), 16, 6), ((70.0, -70.0), 18, 7), ((92.0, 6.0), 12, 4), ((60.0, 78.0), 18, 6), ((-84.0, 60.0), 14, 5),
                            ((-86.0, -22.0), 14, 5), ((28.0, 94.0), 14, 4), ((-52.0, -72.0), 14, 4)], 0, (1.8, 4.6, 1.8), dead, margin=4.6, spacing=4.4, hub_r=64.0)
    z.rim_belt(64, (1.8, 4.6, 1.8), dead, kind="dead_tree")
    z.scatter("rock", [((0, 0), 100, 34)], 0, (1.4, 0.9, 1.2), [(0.52, 0.5, 0.48), (0.42, 0.41, 0.4)], margin=3.5, spacing=3.0, hub_r=64.0, scale=(0.7, 1.5))
    obs = z.data["obstacles"]
    nrnd = random.Random(113)
    fr = lambda x, zz, m: z.free(x, zz, m, 62.0)
    nature.scatter(z.ob, fr, nrnd, "stump", [((0, 0), 100, 22)], (1.1, 0.8, 1.1), [(0.36, 0.33, 0.31), (0.44, 0.4, 0.36)], margin=3.2, spacing=3.4, avoid=obs)
    nature.scatter(z.ob, fr, nrnd, "bush", [((0, 20), 96, 18)], (1.5, 0.8, 1.5), [(0.56, 0.52, 0.42), (0.5, 0.48, 0.4)], solid=False, margin=2.6, spacing=3.0, avoid=obs)

    # ---------- acabamento (sorteio próprio: a sim não muda) ----------
    act5_dress.ash_dunes(z, dn, [p for p in dn.spots([((0, 0), 98, 16)], r=5.5, spacing=20.0, blocked=True, road=4.0, rim=8.0) if math.hypot(*p) > 66.0])
    stone_m = dn.m("seixo_cinza", (0.5, 0.48, 0.46))
    dn.roadside(stone_m, dn.m("capim_cinza", (0.66, 0.62, 0.5)), every=8.0, skip=avs, tuft_h=0.5)
    w_l, w_d = act2_dress.floor_tone_colors(act5_dress.ASH_D, 0.1)
    dn.mottle([("pisado_claro", w_l), ("pisado_esc", w_d)], [((0, 0), 47, 40)], y=act5_dress.Y_WORN + 0.0008, rmin=1.6, rmax=3.4, group="pisado")
    drift = dn.m("patch_cinza_solta", (0.66, 0.65, 0.63))     # línguas de cinza solta ao vento (claro sobre o chão; tom do próprio chão)
    for x, zz in dn.spots([((0, 0), 100, 46)], r=1.6, spacing=10.0, blocked=True, road=2.5):
        if math.hypot(x, zz) < TOWN_R + 20.0:
            continue
        pts = [Vector((x + t * 1.0, zz - t * 0.34 + 0.5 * math.sin(t * 0.9 + x))) for t in range(-4, 5)]
        dn.strip("campo", drift, pts, 1.5, 0.0029, 0.5, taper="point")
    charred = dn.m("toco_cinza", (0.3, 0.28, 0.27))
    iron = dn.m("ferro_velho", (0.46, 0.45, 0.46))
    for i, (x, zz) in enumerate(dn.spots([((0, 0), 100, 40)], r=1.0, spacing=9.0, blocked=True, road=2.0)):      # restos da guerra pelo vale
        if math.hypot(x, zz) < TOWN_R + 8.0:
            continue
        if i % 3 == 0:
            dn.cyl("campo", charred, (x, zz), 0.22, 0.14, 0.5, 0.0, 5, jitter=0.2)
        elif i % 3 == 1:                                      # lança partida fincada + escudo caído
            dn.cyl("campo", dn.m("cova_haste", (0.44, 0.36, 0.28)), (x, zz), 0.04, 0.035, 1.3, 0.0, 4, 37.0 * i, tilt=(22, 8))
            dn.cyl("campo", iron, (x + 0.7, zz + 0.3), 0.4, 0.36, 0.07, 0.02, 7, 0.0, tilt=(6, 4))
        dn.pebbles("campo", stone_m, (x + 0.8, zz + 0.3), 3, 0.8)
    dn.signpost(H(TOWN_R + 6.0, GATE_W + 9.0), 30.0)
    dn.signpost((sw_in[0] + 5.0, sw_in[1] - 4.5), 80.0)
    dn.signpost((j_n[0] + 3.4, j_n[1] - 3.0), 0.0)
    dn.signpost((j_e[0] + 3.0, j_e[1] + 4.0), 0.0)
    # S4 "A Última Manhã": brotos na cinza assentada (em volta do acampamento e dos lugares) e fitas das cinco cores nos portões
    for i, (x, zz) in enumerate(d_s4.spots([((0, 0), 74, 150)], r=0.7, spacing=4.2, blocked=False, road=0.6)):
        if math.hypot(x, zz) < TOWN_R + 2.5:
            continue
        d_s4.tuft("campo", d_s4.m("broto", act5_dress.SPROUT) if i % 3 else d_s4.m("broto_claro", act5_dress.SPROUT_L), (x, zz), 0.5, 0.55, 6)
        if i % 4 == 0:
            d_s4.tuft("campo", d_s4.m("broto_claro", act5_dress.SPROUT_L), (x + 0.9, zz - 0.5), 0.35, 0.4, 4)
    for g, hw in GATES:
        for i, (pid, col) in enumerate(PEOPLES):
            q = H(TOWN_R, g + (i - 2) * math.degrees(1.25 / TOWN_R))
            d_s4.cloth("portao", d_s4.m("pano_povo_" + pid, col), q, 0.5, 1.1, -g + 90.0, 3.1, 0.0, "swallow", None)

    # ---------- dados para a integração (WP5) ----------
    z.data["future_portals"] = [
        {"id": "to_field_ash", "pos": list(w_out), "arrive": list(w_in), "target_map": "field_ash", "label": "Campos de Cinza (Lv 55-57)", "level": 55},
        {"id": "to_field_forge", "pos": list(n_out), "arrive": list(n_in), "target_map": "field_forge", "label": "Forjas de Bronze (Lv 57-59)",
         "level": 57, "if": LINE_Q},
    ]
    z.data["portal_gate_hint"] = {"to_city_semeadura": {"note": "a volta é livre; a ida (city_semeadura/to_city_concordia) pede nível 55 + hx4_epilogue"}}
    z.data["arrive_from_city_semeadura"] = list(sw_in)
    z.data["stage_tags"] = [
        {"tag": "pal_estacas_obra", "unless": LINE_Q}, {"tag": "pal_estacas_pronta", "if": LINE_Q},
        {"tag": "s0_cerco", "unless": LINE_Q}, {"tag": "s1_povos", "if": LINE_Q}, {"tag": "s4_manha", "if": EPILOGUE_Q},
    ]
    z.data["stage_npcs"] = {"concordia_envoy_%s" % pid: {"if": LINE_Q} for pid, _c in PEOPLES}
    z.data["stage_npcs_hint"] = {"concordia_wounded_a..d": "S0: feridos nas esteiras (GDD 10.3: 'em S0 só sentinelas e feridos'); sugestão `unless hx5_epilogue`",
                                 "concordia_l_*": "sentinelas élficas da Linha de Estacas (fighter); line_sergeant = sargento da Linha (missão hx5_line)"}
    z.data["people_tents"] = {pid: {"pos": list(H(*TENTS[pid])), "npc": "concordia_envoy_%s" % pid, "color": list(col)} for pid, col in PEOPLES}
    z.data["siege_hint"] = {"segments": [{"id": "estacas", "quest": LINE_Q, "route": "cerco_estacas"}], "close_all": LINE_Q,
                            "safe_points": [list(TOWN_C), list(H(TOWN_R - 6.0, GATE_S))], "note": "só em S0; a leva para no vão da Linha de Estacas (fora do acampamento)"}
    z.data["crystal_hint"] = list(crystal)
    z.data["trainer_hint"] = list(H(9.8, -10.0))
    z.data["intendant_hint"] = list(H(9.8, -164.0))
    z.data["auction_hint"] = list(H(9.8, 124.0))
    z.data["town"]["centerpiece"] = {"kind": "mesa_da_concordia", "max_height": 1.3, "plaza_r": PLAZA_R, "crystal": list(crystal), "mast": list(MAST)}
    z.data["poi"] = {"praca": list(TOWN_C), "mastro": list(MAST), "linha": list(line_in), "cemiterio": [CEMETERY[0] - 15.0, CEMETERY[1] + 1.0],
                     "poco": [3.0, 62.5], "cronista": [round(chron_front[0], 2), round(chron_front[1], 2)],
                     "feridos": [round(hosp_front[0], 2), round(hosp_front[1], 2)], "pedra": list(STONE5), "chegada": list(sw_in),
                     "portao_oeste": list(w_in), "portao_norte": list(n_in)}
    # Vida (GDD §10.3; formato de rota para MapsCatalog.LIVING_NPCS: pontos [x, z] ou [x, z, s de parada]); `alarm` = abrigo na leva
    alarm = list(H(6.0, 60.0))
    inner_walk = [list(H(TOWN_R - 7.0, a)) for a in (20.0, 70.0, 110.0, 160.0, 200.0, 250.0, 290.0, 340.0)]
    tent = lambda pid, dr=-5.0, da=-6.0: list(H(TENTS[pid][0] + dr, TENTS[pid][1] + da))
    z.data["living_hint"] = [
        {"id": "stake_carrier_a", "carry": "carry_log", "route": [tent("aurora") + [4.0], list(H(TOWN_R - 2.0, GATE_N)), [2.0, -39.0], list(j_n), list(H(LINE_R - 4.0, -104.0)) + [5.0], list(j_n), [2.0, -39.0], list(H(TOWN_R - 2.0, GATE_N))],
         "unless": LINE_Q, "alarm": alarm},
        {"id": "stake_carrier_b", "carry": "carry_log", "route": [tent("elfos") + [4.0], list(H(TOWN_R - 2.0, GATE_N)), [2.0, -39.0], list(j_n), list(H(LINE_R - 4.0, -74.0)) + [5.0], list(j_n), [2.0, -39.0], list(H(TOWN_R - 2.0, GATE_N))],
         "unless": LINE_Q, "alarm": alarm},
        {"id": "kharzun_smith", "carry": "carry_crate", "route": [tent("kharzun") + [6.0], list(H(11.0, 170.0)), list(H(11.6, -52.0)) + [8.0], list(H(11.0, 170.0))], "if": LINE_Q, "alarm": alarm},
        {"id": "semeadura_cook", "carry": "carry_sack", "route": [tent("semeadura") + [5.0], list(H(15.2, 104.0)) + [8.0]], "if": LINE_Q, "alarm": alarm},
        {"id": "elf_sentinel_walk", "route": [list(H(LINE_R - 5.0, a)) for a in (-132.0, -112.0, -100.0, -112.0)], "flow": True},
        {"id": "elf_sentinel_walk_b", "route": [list(H(LINE_R - 5.0, a)) for a in (-48.0, -68.0, -80.0, -68.0)], "flow": True},
        {"id": "lumeria_scribe", "route": [[round(chron_front[0], 2), round(chron_front[1], 2), 8.0], [43.0, -18.0], list(j_e), list(H(TOWN_R - 2.0, GATE_E)), tent("lumeria") + [8.0], list(H(TOWN_R - 2.0, GATE_E)), list(j_e), [43.0, -18.0]],
         "if": LINE_Q, "alarm": alarm},
        {"id": "aurora_healer_walk", "carry": "carry_crate", "route": [[round(hosp_front[0], 2), round(hosp_front[1], 2), 6.0], [-48.5, 20.0], list(j_w), list(H(TOWN_R - 2.0, GATE_W)), tent("aurora") + [6.0], list(H(TOWN_R - 2.0, GATE_W)), list(j_w), [-48.5, 20.0]],
         "if": LINE_Q, "alarm": alarm},
        {"id": "water_carrier", "carry": "carry_sack", "route": [[3.0, 62.5, 5.0], [0.5, 56.0], list(j_s), [1.5, 40.0], list(H(TOWN_R - 2.0, GATE_S)), list(H(17.5, 88.0)) + [5.0], list(H(TOWN_R - 2.0, GATE_S)), [1.5, 40.0], list(j_s), [0.5, 56.0]], "alarm": alarm},
        {"id": "supply_cart", "carry": "cart_draft", "flow": True, "route": [list(sw_in), [-47.0, 57.0], [-43.5, 45.0], list(j_sw), [-48.5, 20.0], list(j_w), [-38.0, 1.5], list(H(TOWN_R - 4.0, GATE_W)) + [8.0], [-38.0, 1.5], list(j_w), [-48.5, 20.0], list(j_sw), [-43.5, 45.0], [-47.0, 57.0]], "alarm": alarm},
        {"id": "camp_watch", "route": inner_walk, "flow": True, "alarm": alarm},
        {"id": "plaza_child_a", "route": [list(H(4.6, 150.0)), list(H(6.2, 60.0)), list(H(4.8, -20.0)), list(H(6.2, -150.0))], "flow": True, "if": EPILOGUE_Q},
    ]
    z.data["gather_hint"] = [
        {"item": "estacas da Linha (Q5 S0)", "shape": "crate", "pos": list(H(TOWN_R + 12.0, -64.0)), "radius": 6.0, "count": 4},
        {"item": "ataduras (lateral dos Feridos)", "shape": "crate", "pos": [HOSPITAL[0] + 6.0, HOSPITAL[1] + 9.0], "radius": 5.0, "count": 3},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "vale de cinza clara e neutra; anel de terra pisada em volta do acampamento; acampamento em lona clara"}
    z.data["tribute"] = False            # GDD D6/AC5-09: o hub nunca tem Tributo, monstro hostil nem altar
    assert not z.data["spawners"], "city_concordia: o hub não tem spawner (AC5-09)"

    act5_ready.promote(z.data)       # future_portals de mapa já registrado viram portal (act5_ready.READY)
    lots = (dn, d_obra, d_pronta, d_s0, d_s1, d_s4)
    for name, col in act5_dress.red_conflicts(lots, z.M):
        print("RED_CONFLICT %s: %s %s (AC5-24: vermelho saturado no chão/brilho)" % (ZONE, name, col))
    for d in lots:
        d.flush()
    poi = {"linha": (0.0, -52.0), "cemiterio": (CEMETERY[0] - 4.0, CEMETERY[1]), "poco": (WELL[0], WELL[1] - 2.0), "chegada": sw_in,
           "cronista": chron_front, "feridos": (HOSPITAL[0] + 3.0, HOSPITAL[1]), "pedra": STONE5, "mastro": MAST, "portao_o": w_in,
           "portao_n": n_in, "praca": TOWN_C}[os.environ.get("CONCORDIA_POI", "linha")]
    data = z.finish(export, poi=poi, ground=GROUND)
    markers(z)
    # só para a foto do loop de layout (depois do export, que leva TODOS os lotes): esconde os lotes dos outros estágios
    stage = os.environ.get("CONCORDIA_STAGE", "")
    hide = {"s0": ("pal_estacas_pronta", "s1_povos", "s4_manha"), "s1": ("pal_estacas_obra", "s0_cerco", "s4_manha"),
            "s4": ("pal_estacas_obra", "s0_cerco")}.get(stage, ())
    for o in z.coll.objects:
        if any(("det_%s_" % t) in o.name for t in hide):
            o.hide_render = True
    return data


def markers(z):
    """Marcadores de leitura no Blender (vazios fora da Collection: não vão para o GLB; a verdade é o JSON): SPAWN_player_01,
    SPAWN_npc_<id>, SPAWN_hangout_NN, SPAWN_chegada_<zona de origem> e TRIG_portal_<zona> das passagens futuras."""
    sc = z.sc

    def empty(name, p, kind="PLAIN_AXES", size=1.0):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = B(p[0], p[1], 0.2)
        sc.collection.objects.link(e)

    d = z.data
    empty("SPAWN_player_01", d["spawn"], "ARROWS", 1.5)
    for nid, v in d["npcs"].items():
        empty("SPAWN_npc_" + nid, v[:2])
    for i, h in enumerate(d["hangouts"]):
        empty("SPAWN_hangout_%02d" % (i + 1), h, "CIRCLE", 1.0)
    empty("SPAWN_chegada_city_semeadura", d["arrive_from_city_semeadura"], "ARROWS", 1.5)
    for p in d.get("future_portals", []):
        empty("TRIG_portal_" + p["target_map"], p["pos"], "SPHERE", 2.0)
        empty("SPAWN_chegada_" + p["target_map"], p["arrive"], "ARROWS", 1.5)
