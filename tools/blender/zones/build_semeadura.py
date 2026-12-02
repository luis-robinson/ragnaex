"""Forte Semeadura (city_semeadura, hub sitiado do Ato IV "O Enxame Vivo", Lv 50-55): o último povoado murado de Verdália.
GDD design/gdd/ato4-enxame-50-55.md (§2.2, §2.3, §7.1.2, §7.4, §10.3). Vale fechado de ~240 m, morros queimados em volta e
o rio raso a oeste (só borda: nenhuma estrada cruza).

  * CENTRO  o Forte (muralha circular de pedra cinza com estacas, r = 30): praça com o cristal e os serviços, o Celeiro
            (noroeste), casernas, e a Torre do Farol de Fogo (marco, 16 m, nordeste, fora das avenidas).
  * NORTE   Silos Queimados (terreiro de cinza, quatro silos).
  * LESTE   Moinho Partido (cabana) e a garganta leste -> field_living (Campos Vivos).
  * SUL     a Trincheira de Fogo: arco de vala a 57 m do centro, com o vão da estrada; depois dela a terra é do enxame
            (nós da colmeia só em S0) e a garganta sul -> field_spore (Mata de Esporos).
  * OESTE   Acampamento dos Refugiados (acampamento) na estrada que desce da garganta nor-noroeste (chegada de Lumeria:
            sai-se de Lumeria pelo sul, chega-se aqui pelo norte; `_check_world_layout` pede lados opostos, ±30 graus).
  * SUDOESTE Altar da Primeira Semente (santuário).
  Lugares: Moinho Partido (cabin), Acampamento dos Refugiados (camp), Altar da Primeira Semente (shrine); sem entrada de
  masmorra (regra de cidade, como o city_port: as masmorras ficam nos campos).

Leitura de cima: ilha cinza-pedra (o forte) num anel de terra queimada e escura; talhões de lavoura em volta (restolho
preto até o epílogo, trigo verde depois); a Trincheira é uma linha em arco ao sul (fria em S0, brasa em S1).

Pilha de planos do chão (mm): manchas do vale 0,8/1,6/2,4 · anel queimado 3,2 · cinza da Trincheira 3,6 · talhões 4,0
(terra do trigo 4,6) · vala 4,4 · manchas de POI 5,2 · chão do forte e dos lugares 6,0 · **BIOMASSA 6,6 (creep_view, GDD
§7.4): a faixa 6,2-7,0 fica livre fora da máscara** · acostamento 9,8 · trilha 10,8 · estrada 12 · praça 14.
(A estrada fica ACIMA do plano da biomassa: "o enxame come a estrada" depende do creep_view, não deste arquivo.)

Estágios (WorldState; data["stage_tags"], o catálogo liga em conquest_vis; lote com tag nunca colide, o JSON não muda):
  pal_trincheira_obra (até hx4_wall) / pal_trincheira_pronta (hx4_wall): Trincheira fria / acesa (nomes do Cerco Vivo:
      `MapsCatalog.siege_conquest_vis` procura `pal_<trecho>_obra|pronta`)
  s1_lucidos (hx4_wall): o pavilhão dos Lúcidos de Lumeria dentro do forte
  s0_restolho (até hx4_epilogue) / s4_trigo (hx4_epilogue): lavoura queimada / trigo verde ("A Colheita Volta")

Cerco Vivo de um trecho só (S0): SEGMENTS + data["raids"] (rota `cerco_trincheira`, alvo no vão da Trincheira, fora do
forte). Nós da colmeia: data["spawners"] só ao SUL, depois da Trincheira, a >= 40 m da muralha, `unless hx4_wall`.

Ato V (GDD ato5-tributo-55-60 §2.1): a PORTA NORTE, garganta nor-nordeste (rumo 16) -> city_concordia, aberta só no
epílogo do Ato IV (nível 55 + hx4_epilogue). Garganta TARDIA (padrão build_field_ruins): o anel usa `late_gorges` e a
passagem, a trilha e o largo entram no FIM do build, sem sortear; o JSON só ganha o future_portal `to_city_concordia`
(vira portal pelo act5_ready quando o mapa entrar no catálogo), `arrive_from_city_concordia`, a trilha e o largo em
`roads` e a entrada em `poi`, e perde a decoração da encosta dentro da garganta (log "porta norte").

    set RAGNAEX_ROOT=<projeto ou worktree>
    blender -b --factory-startup --python tools/blender/zones/run_zone.py -- build_semeadura <pasta_png> --export
    (SEMEADURA_POI=<trincheira|silos|moinho|acampamento|altar|chegada|portao_s|praca|porta_n> escolhe o alvo da CAM_poi;
     SEMEADURA_STAGE=<s0|s1|s4> esconde, só na foto, os lotes dos outros estágios: sem ele a foto mostra todos juntos)
"""
import math
import os
import random

from mathutils import Vector

import act2_dress
import act4_dress
import act4_ready
import act5_ready
import nature
import places
import zone_lib
from act4_dress import H, facing, loc, tang
from dress import Dress
from zone_lib import Zone, along, mat

ZONE = "city_semeadura"
TOWN_C, TOWN_R = (0.0, 0.0), 30.0
PLAZA_R = 13.0
GATE_W, GATE_E, GATE_S, GATE_N = 180.0, 0.0, 90.0, -90.0        # graus do jogo (x = cos, z = sin; 90 = sul)
GATES = [(GATE_W, 3.4), (GATE_E, 3.4), (GATE_S, 3.4), (GATE_N, 3.4)]
LUMERIA_DEG, LIVING_DEG, SPORE_DEG = -123.0, 0.0, 90.0          # gargantas: nor-noroeste (rumo 327), leste, sul
LUMERIA_ARRIVE = (17.98, 84.36)          # chegada em city_lumeria (= build_lumeria.SOUTH_ARRIVE: diante do postigo sul)
BEACON = H(20.0, -45.0)                  # Torre do Farol de Fogo (nordeste do forte)
GRANARY = H(20.5, -135.0)                # o Celeiro (noroeste)
LUCID_TENT = H(22.0, 123.75)             # S0: estoque de estacas; S1: pavilhão dos Lúcidos
SILOS = (3.0, -74.0)
MILL = (66.0, -17.0)
CAMP = (-72.0, -12.0)
ALTAR = (-66.0, 31.0)
TRENCH_R = 57.0
# Cerco Vivo (GDD §2.3, act2-siege-life): UM trecho. id -> (arco em graus em volta do forte, quest que o fecha).
# = MapsCatalog.SIEGE["city_semeadura"]["segments"] (ids e quests; o check do Porto confere por texto).
SEGMENTS = {"trincheira": ((38.0, 142.0), "hx4_wall")}
WALL_Q, EPILOGUE_Q, HARVEST_Q = "hx4_wall", "hx4_epilogue", "hx4_harvest"
# nós da colmeia (S0): ao sul, depois da Trincheira; raio de biomassa sugerido 18 m (~15% do vale, GDD §2.2)
NODE_ID, NODE_R = "hive_node", 18.0      # id provisório: o WP3 dá o MonsterDef (creep_node.radius)
NODES = [(-52.0, 66.0), (-28.0, 80.0), (18.0, 82.0), (42.0, 70.0), (54.0, 60.0)]
# Ato V: a porta norte (bloco fechado em si, no fim do build). O rumo cai no vão entre duas árvores do cinturão; a trilha
# de 3 m sai do anel nordeste e passa a leste dos silos. Sai-se pelo rumo 16 e chega-se na Concórdia pelo sudoeste
# (rumo 215: `_check_world_layout` pede lados opostos, +-30 graus).
CONCORDIA_DEG = -74.4
CONCORDIA_ARRIVE = act5_ready.ARRIVE["city_concordia"]      # chegada em city_concordia (build_concordia imprime "BACK semeadura")
NORTH_TRAIL = [(21.5, -74.5), (27.0, -83.0)]
NORTH_W = 3.0
NORTH_LARGO = 4.5

GROUND = act4_dress.ASH


def polar(z, deg, inset):
    a = math.radians(deg)
    r = z.rim_r(a) - inset
    return (round(math.cos(a) * r, 1), round(math.sin(a) * r, 1))


def fc(a):
    """Quem está no ângulo `a` em volta do centro e olha para o centro."""
    return facing(-math.cos(math.radians(a)), -math.sin(math.radians(a)))


def build(export=False):
    z = Zone(ZONE, size=240.0, rim=(108.0, 4.0, 3.0, 2.0), seed=53, palette={
        "road": (0.68, 0.59, 0.46), "street": (0.68, 0.67, 0.66), "cliff_rock": (0.46, 0.4, 0.36), "cliff_rock_d": (0.35, 0.31, 0.29),
        "cliff_grass": (0.56, 0.5, 0.36), "hill_grass": (0.58, 0.52, 0.38), "agua_rasa": (0.46, 0.6, 0.62),
    })
    dn = Dress(z, seed=201)
    d_obra = Dress(z, seed=202, tag="pal_trincheira_obra")
    d_pronta = Dress(z, seed=203, tag="pal_trincheira_pronta")
    d_burnt = Dress(z, seed=204, tag="s0_restolho")
    d_green = Dress(z, seed=205, tag="s4_trigo")
    d_lucid = Dress(z, seed=206, tag="s1_lucidos")
    z.trail_color = (0.56, 0.49, 0.4)

    # ---------- gargantas e passagens ----------
    nw_out, nw_in = polar(z, LUMERIA_DEG, 7), polar(z, LUMERIA_DEG, 17)
    e_out, e_in = polar(z, LIVING_DEG, 7), polar(z, LIVING_DEG, 17)
    s_out, s_in = polar(z, SPORE_DEG, 7), polar(z, SPORE_DEG, 17)
    print("BACK lumeria (target_pos do postigo sul de Lumeria; act4_ready.ARRIVE)", nw_in)
    print("BACK field_living", e_in, "| BACK field_spore", s_in)
    z.portal("to_city_lumeria", nw_out, "city_lumeria", LUMERIA_ARRIVE, "Lumeria (Lv 45-50)")
    for p, deg in ((e_out, LIVING_DEG), (s_out, SPORE_DEG)):             # mapas do WP4: garganta aberta, portal em future_portals
        z.portal_angles.append(math.radians(deg))
        z.block(p, 7)
    z.data["spawn"] = list(nw_in)
    z.cam_game = TOWN_C

    # ---------- chão ----------
    tones = act2_dress.floor_tone_colors(GROUND, 0.07)
    dn.mottle([("vale_claro", tones[0]), ("vale_esc", tones[1]), ("vale_palha", (0.5, 0.45, 0.34))], [((0, 0), 104, 120)], y=act4_dress.Y_MOTTLE, rmin=3.0, rmax=7.0)
    ring = [Vector(H(39.5, 360.0 * i / 72)) for i in range(73)]
    dn.strip("queimado", dn.m("patch_queimado", act4_dress.CHAR), ring, 21.0, act4_dress.Y_BURNT, 0.22)
    z.patch("forte", TOWN_C, TOWN_R + 1.4, act4_dress.FORT_FLOOR, y=act4_dress.Y_FORT)
    z.M["pave_praca_semeadura"] = mat("pave_praca_semeadura", (0.78, 0.74, 0.68))
    z.plaza("praca", TOWN_C, PLAZA_R, "pave_praca_semeadura")
    z.patch("silos", SILOS, 15.0, (0.33, 0.31, 0.3), y=act4_dress.Y_PATCH)
    z.patch("moinho", MILL, 12.5, (0.54, 0.49, 0.38), y=act4_dress.Y_FORT)
    z.patch("acampamento", CAMP, 13.0, (0.5, 0.44, 0.35), y=act4_dress.Y_FORT)
    z.patch("altar", ALTAR, 9.5, (0.52, 0.5, 0.42), y=act4_dress.Y_FORT)

    # ---------- o rio raso a oeste (borda: sai e entra debaixo da encosta, nenhuma estrada cruza) ----------
    z.water_tint("agua_rasa")
    z.river([(-80.0, -86.0), (-93.0, -60.0), (-98.0, -32.0), (-97.0, -4.0), (-99.0, 24.0), (-92.0, 50.0), (-80.0, 74.0), (-70.0, 92.0)], w=7.0, material="agua_rasa")

    # ---------- estradas (curvas; os anéis fecham a volta: norte <-> leste <-> ronda sul <-> oeste <-> norte) ----------
    gate = lambda g: H(TOWN_R + 1.0, g)
    j_w, j_e, j_s = (-44.0, -10.0), (43.5, 2.6), (-1.0, 49.0)
    z.road("lumeria", [nw_out, nw_in, (-53.0, -62.0), (-58.0, -44.0), (-54.0, -26.0), j_w, (-37.0, -2.5), gate(GATE_W)])
    z.road("leste", [gate(GATE_E), j_e, (57.0, -3.0), (72.0, 3.0), (86.0, -1.0), e_in, e_out])
    z.road("sul", [gate(GATE_S), (1.5, 40.0), j_s, (0.0, 57.0), (2.0, 70.0), (-2.0, 82.0), s_in, s_out])
    z.road("norte", [gate(GATE_N), (3.0, -42.0), (-2.0, -53.0), (2.0, -63.0)], end_clearing=False)
    z.road("anel_ne", [(11.0, -68.0), (28.0, -63.0), (46.0, -50.0), (54.0, -34.0), (50.0, -15.0), j_e], w=3.6, end_clearing=False)
    z.road("anel_no", [(-6.0, -68.0), (-21.0, -71.0), (-37.0, -64.0), (-53.0, -62.0)], w=3.6, end_clearing=False)
    z.road("ronda_so", [j_w, (-50.0, 8.0), (-44.0, 26.0), (-30.0, 40.0), (-14.0, 47.5), j_s], w=3.6, end_clearing=False)
    z.road("ronda_se", [j_s, (14.0, 47.0), (30.0, 40.0), (44.0, 26.0), (50.0, 11.0), j_e], w=3.6, end_clearing=False)
    for g, _hw in GATES:
        z.road("av_%d" % int(g), [H(PLAZA_R - 1.0, g), H(TOWN_R - 2.0, g), gate(g)], w=4.6, material="street", end_clearing=False)
    z.arrival(nw_in, nw_out, r=6.0, name="chegada_lumeria")
    z.arrival(e_in, e_out, r=5.5, name="chegada_leste")
    z.arrival(s_in, s_out, r=5.5, name="chegada_sul")
    for p in (nw_in, e_in, s_in):
        z.block(p, 8.0)
    dn.road_edges((0.5, 0.44, 0.36), extra=1.6, wvar=0.4, skip=tuple("av_%d" % int(g) for g, _hw in GATES))

    # ---------- o Forte ----------
    act4_dress.fort_wall(z, dn, TOWN_C, TOWN_R, GATES)
    z.block(TOWN_C, TOWN_R + 3.0)
    z.data["town"] = {"center": list(TOWN_C), "radius": TOWN_R, "gates": [list(H(TOWN_R, g)) for g, _hw in GATES]}
    act4_dress.beacon_tower(z, dn, BEACON)
    act4_dress.granary(z, dn, GRANARY, fc(-135.0))
    roofs = [(0.46, 0.4, 0.38), (0.52, 0.42, 0.36), (0.42, 0.42, 0.44)]
    k = 0
    for a in (33.75, 56.25, 146.25, 168.0, -168.0, -12.0, 12.0):          # casernas e casas encostadas na muralha (sul, leste, oeste)
        if abs(a) in (168.0, 12.0):
            continue                                          # perto demais dos portões leste/oeste: ficam as avenidas livres
        act4_dress.house(z, dn, H(24.2, a), fc(a), roof=roofs[k % 3])
        k += 1
    # centro da praça: o Marco da Semeadura (a última saca de semente sobre um plinto, com o arado: baixo, 2,2 m) e o
    # desenho do calçamento em tons do próprio piso (dois anéis finos; sem raios: anel + cruz lê como mira)
    plinth = dn.m("marco_pedra", act4_dress.STONE_D)
    dn.cyl("marco", plinth, TOWN_C, 2.1, 1.9, 0.45, 0.0, 8, 22.5)
    dn.cyl("marco", dn.m("marco_pedra_clara", act4_dress.STONE), TOWN_C, 1.4, 1.25, 0.5, 0.45, 8, 22.5)
    dn.rock("marco", dn.m("marco_saca", (0.84, 0.74, 0.5)), TOWN_C, 0.95, 0.95, 0.9)
    dn.cyl("marco", dn.m("marco_broto", act4_dress.WHEAT), TOWN_C, 0.16, 0.0, 0.7, 1.9, 4)
    dn.box("marco", dn.m("marco_arado", (0.44, 0.34, 0.26)), H(1.75, 200.0), (2.2, 0.16, 0.2), 20.0, 0.45, tilt=(0, -24))
    for i in range(4):
        dn.sack(H(2.5, 90.0 * i + 40.0), 0.8, "marco", color=(0.8, 0.72, 0.5))
    z.ob("pillar", TOWN_C[0], TOWN_C[1], (4.0, 2.2, 4.0), visible=False)
    p_lt, p_dk = act2_dress.floor_tones(dn, "praca", (0.78, 0.74, 0.68), 0.1)
    ring_p = [Vector(H(PLAZA_R - 1.6, 360.0 * i / 48)) for i in range(49)]
    dn.strip("praca", p_dk, ring_p, 0.7, 0.0152)
    dn.strip("praca", p_lt, [Vector(H(4.2, 360.0 * i / 32)) for i in range(33)], 0.6, 0.0152)
    # toldos dos ofícios (cor quente, leem de cima): ferreiro, alquimista
    dn.awning(H(13.4, -38.0), 3.4, 2.6, fc(-38.0), (0.74, 0.4, 0.3), stripes=(0.9, 0.84, 0.7))
    dn.awning(H(13.4, 24.0), 3.2, 2.6, fc(24.0), (0.44, 0.6, 0.5), stripes=(0.9, 0.86, 0.72))
    dn.cargo(H(14.6, -150.0), 4, 1.2)
    # serviços em roda (ids provisórios do GDD §2.2; nomes, papéis e falas são do catálogo, WP5). O sul da praça fica aberto.
    services = (("semeadura_commander", 8.6, -105.0), ("semeadura_board", 9.6, -72.0), ("semeadura_smith", 9.8, -38.0),
                ("semeadura_trainer", 9.8, -10.0), ("semeadura_alchemist", 9.8, 24.0), ("semeadura_merchant", 9.8, 56.0),
                ("semeadura_auctioneer", 9.8, 124.0), ("semeadura_storage", 9.8, 156.0), ("semeadura_hunt_intendant", 9.8, -164.0),
                ("semeadura_relic", 9.8, -134.0))
    for nid, r, a in services:
        x, zz = H(r, a)
        z.npc(nid, x, zz, fc(a))
    q = H(12.2, -38.0)
    z.ob("anvil", q[0], q[1], (1.0, 0.9, 0.6), 30.0)
    q = H(12.2, 24.0)
    z.ob("cauldron", q[0], q[1], (1.1, 1.0, 1.1))
    q = H(12.6, 56.0)
    z.ob("stall", q[0], q[1], (2.8, 2.2, 1.8), fc(56.0), color=(0.76, 0.62, 0.36))
    q = H(12.6, 124.0)
    z.ob("stall", q[0], q[1], (2.8, 2.2, 1.8), fc(124.0), color=(0.5, 0.56, 0.44))
    for i, a in enumerate((150.0, 157.0, 164.0)):
        q = H(12.4, a)
        z.ob("crate" if i % 2 == 0 else "barrel", q[0], q[1], (1.0, 1.0, 1.0) if i % 2 == 0 else (0.8, 1.0, 0.8), i * 25.0)
    crystal = H(6.4, 70.0)
    for a in (45.0, 135.0, -45.0, -135.0):
        z.ob("lamp", *H(PLAZA_R + 1.0, a), (0.4, 3.0, 0.4))
    z.ob("well", *H(17.5, 100.0), (1.6, 1.4, 1.6))
    for a in (112.0, 68.0):
        z.ob("bench", *H(PLAZA_R + 2.0, a), (1.8, 0.8, 0.6), -a, solid=False)
    # pátio de armas (sudeste) e a lenha do farol (nordeste): só visual
    for i, a in enumerate((22.0, 30.0)):
        dn.drill_post(H(18.5, a), fc(a), shield=act4_dress.AURORA)
    dn.weapon_rack(H(20.6, 40.0), fc(40.0))
    dn.woodpile(H(5.6, 200.0, BEACON), 30.0, 3, 2.4)
    dn.woodpile(H(5.4, 160.0, BEACON), -20.0, 2, 2.2)
    # S0: o estoque de estacas da Trincheira; S1: no mesmo chão, o pavilhão dos Lúcidos (um colisor só, do lote neutro)
    d_obra.woodpile(LUCID_TENT, tang(123.75), 4, 3.0, color=act4_dress.STAKE)
    d_obra.woodpile(H(2.6, 30.0, LUCID_TENT), tang(123.75) + 12.0, 3, 2.8, color=act4_dress.STAKE)
    d_lucid.tent_aurora(LUCID_TENT, fc(123.75), 1.15, color=(0.86, 0.88, 0.92), trim=act4_dress.LUCID, gold=(0.9, 0.92, 0.96))
    d_lucid.flag(H(3.0, 10.0, LUCID_TENT), act4_dress.LUCID, h=4.6, rot=0.0, tatter=False, w=1.0, drop=1.7, pole=(0.7, 0.72, 0.78))
    z.ob("pillar", LUCID_TENT[0], LUCID_TENT[1], (3.6, 2.4, 3.6), visible=False)
    for i, a in enumerate((104.0, 116.0)):                    # os Lúcidos (NPCs `if hx4_wall`, data["stage_npcs"])
        x, zz = H(18.2, a)
        z.npc("semeadura_lucid_%d" % i, x, zz, fc(a))
    # sentinelas: dois por portão (fighter no catálogo) e a vigia da ronda da muralha (rota em living_hint)
    gi = 0
    for g, hw in GATES:
        for s in (-1, 1):
            x, zz = H(TOWN_R - 2.8, g + s * math.degrees((hw + 1.6) / TOWN_R))
            z.npc("semeadura_g_%s_%d" % ("spearman" if gi % 2 == 0 else "crossbow", gi), x, zz, fc(g) + 180.0)
            gi += 1
    z.data["hangouts"] = [list(H(16.6, a)) for a in (20.0, 45.0, 70.0, 110.0, 135.0, 160.0, -160.0, -112.0, -68.0, -20.0)] + \
                         [list(H(5.4, 200.0)), list(H(5.4, -20.0)), list(H(6.4, 110.0)), list(H(20.5, 78.0)), list(H(20.5, -100.0))]

    # ---------- lugares e POIs ----------
    act4_dress.silos(z, dn, SILOS)
    z.block(SILOS, 19.0)
    mrot = facing(-0.86, 0.5)                                # a frente do moinho olha para oeste-sudoeste (a estrada e a câmera)
    mill_npc, mill_front = act4_dress.broken_mill(z, dn, MILL, mrot)
    z.npc("old_miller", round(mill_npc[0], 2), round(mill_npc[1], 2), mrot)
    places._trail(z, "moinho", Vector(MILL), mill_front)
    z.block(MILL, 12.0)
    camp_face = (0.9, -0.44)                                 # a boca da roda olha para a estrada de Lumeria
    elder, tents = act4_dress.refugee_camp(z, dn, CAMP, camp_face)
    z.npc("refugee_elder", elder[0], elder[1], facing(*camp_face))
    for i, a in enumerate((150.0, 215.0, 290.0, 20.0)):       # refugiados de Verdália (Q4-28/29; NPCs `if` no catálogo)
        x, zz = H(4.8, a, CAMP)
        z.npc("semeadura_refugee_%s" % "abcd"[i], x, zz, fc(a))
    places._trail(z, "acampamento", Vector(CAMP), (CAMP[0] + camp_face[0] * 11.0, CAMP[1] + camp_face[1] * 11.0))
    z.block(CAMP, 14.0)
    altar_face = Vector((z.road_polys["ronda_so"][8].x - ALTAR[0], z.road_polys["ronda_so"][8].y - ALTAR[1])).normalized()
    act4_dress.seed_altar(z, dn, ALTAR, (altar_face.x, altar_face.y))
    z.npc("seed_altar", ALTAR[0], ALTAR[1], facing(altar_face.x, altar_face.y))      # a pedra do centro é o próprio NPC (modelo no catálogo)
    places._trail(z, "altar", Vector(ALTAR), (ALTAR[0] + altar_face.x * 4.5, ALTAR[1] + altar_face.y * 4.5))
    z.block(ALTAR, 10.5)
    z.data["places"] = [
        {"id": "moinho_partido", "type": "cabin", "pos": list(MILL), "npc": "old_miller"},
        {"id": "refugiados", "type": "camp", "pos": list(CAMP), "npc": "refugee_elder"},
        {"id": "primeira_semente", "type": "shrine", "pos": list(ALTAR), "npc": "seed_altar"},
    ]

    # ---------- a Trincheira de Fogo e o cerco ----------
    (t0, t1), _q = SEGMENTS["trincheira"]
    posts = act4_dress.trench(z, dn, d_obra, d_pronta, TOWN_C, TRENCH_R, t0, t1, gap=GATE_S)
    for i, p in enumerate(posts):
        z.npc("semeadura_t_%s_%d" % ("spearman" if i % 2 == 0 else "crossbow", i), p[0], p[1], facing(p[0], p[1]))
    sergeant = (4.6, 51.6)
    z.npc("trench_sergeant", sergeant[0], sergeant[1], facing(0.0, 1.0))
    trench_in, trench_gap = H(TRENCH_R - 3.0, GATE_S), H(TRENCH_R, GATE_S)
    z.data["raids"] = [{"side": "cerco_trincheira", "from": list(s_in), "route": [[-2.0, 82.0], [2.0, 70.0], list(H(TRENCH_R + 5.0, GATE_S)), list(trench_gap)],
                        "target": list(trench_in), "radius": 9.0, "unless": WALL_Q}]
    for x, zz in NODES:
        z.spawner(NODE_ID, x, zz, 1.0, 1, 90.0, when={"unless": WALL_Q})
        z.block((x, zz), 5.0)
    # marcadores de efeito (game/world/siege_fx.gd; no máximo 6 por mapa): fumaça dos silos até a colheita voltar, fumaça da
    # brasa da Trincheira acesa e as Chamas (leva que chegou sem ser repelida) nas pilhas de lenha da linha
    z.data["fx"] = [{"kind": "smoke_low", "pos": [SILOS[0] - 3.6, SILOS[1] - 12.6], "unless": HARVEST_Q},
                    {"kind": "smoke_low", "pos": list(H(TRENCH_R, 62.0)), "if": WALL_Q}, {"kind": "smoke_low", "pos": list(H(TRENCH_R, 118.0)), "if": WALL_Q},
                    {"kind": "fire", "pos": list(H(TRENCH_R - 3.4, 78.0))}, {"kind": "fire", "pos": list(H(TRENCH_R - 3.4, 104.0))}]

    # ---------- morros queimados (relevo visual, sólidos) e a lavoura em volta (reserva o chão antes da vegetação) ----------
    z.hill("queimado_ne", (74.0, -50.0), 8.0, 2, rock="cliff_rock", top="hill_grass", step=1.6)
    z.hill("queimado_se", (81.0, 32.0), 7.5, 2, rock="cliff_rock", top="hill_grass", step=1.6)
    lots = act4_dress.plots(z, TOWN_C)
    act4_dress.fields(dn, d_burnt, d_green, lots)
    print("talhoes: %d" % len(lots))
    for i, a in enumerate((200.0, 250.0, 320.0)):             # S4: guirlandas de trigo e mesas da festa da colheita no Celeiro
        q = H(7.4, a, GRANARY)
        d_green.hay(q, 0.7, "festa")
        d_green.flag(H(8.6, a + 14.0, GRANARY), act4_dress.WHEAT_L, h=4.2, rot=-a, tatter=False, w=0.9, drop=1.5)

    # ---------- relevo e vegetação queimada ----------
    north_portal, north_arrive = polar(z, CONCORDIA_DEG, 7), polar(z, CONCORDIA_DEG, 18)
    z.late_gorges.append(math.radians(CONCORDIA_DEG))        # garganta tardia (Ato V): a encosta baixa ali, o resto do anel sai igual
    z.cliffs(snow=False)
    dead = [(0.3, 0.26, 0.24), (0.36, 0.3, 0.26), (0.26, 0.24, 0.24)]
    z.scatter("dead_tree", [((-26.0, -88.0), 16, 7), ((46.0, -76.0), 18, 8), ((88.0, -24.0), 14, 5), ((84.0, 50.0), 16, 6), ((-80.0, 46.0), 14, 6),
                            ((-78.0, -44.0), 12, 4), ((30.0, 92.0), 14, 4), ((-40.0, 92.0), 14, 4)], 0, (1.8, 4.6, 1.8), dead, margin=4.6, spacing=4.4, hub_r=62.0)
    z.rim_belt(70, (1.8, 4.6, 1.8), dead, kind="dead_tree")
    z.scatter("rock", [((0, 0), 100, 30)], 0, (1.4, 0.9, 1.2), [(0.46, 0.42, 0.4), (0.38, 0.35, 0.34)], margin=3.5, spacing=3.0, hub_r=62.0, scale=(0.7, 1.5))
    obs = z.data["obstacles"]
    nrnd = random.Random(97)
    fr = lambda x, zz, m: z.free(x, zz, m, 60.0)
    nature.scatter(z.ob, fr, nrnd, "stump", [((0, 0), 100, 26)], (1.1, 0.8, 1.1), [(0.26, 0.23, 0.21), (0.32, 0.27, 0.23)], margin=3.2, spacing=3.4, avoid=obs)
    nature.scatter(z.ob, fr, nrnd, "bush", [((0, -30), 96, 22)], (1.5, 0.8, 1.5), [(0.46, 0.42, 0.3), (0.4, 0.38, 0.28)], solid=False, margin=2.6, spacing=3.0, avoid=obs)
    nature.clear_banks(obs, z.rivers, [], z.river_w)

    # ---------- acabamento (sorteio próprio: a sim não muda) ----------
    stone_m = dn.m("seixo_cinza", (0.5, 0.47, 0.45))
    dn.roadside(stone_m, dn.m("capim_seco", (0.6, 0.52, 0.36)), every=8.0, skip=tuple("av_%d" % int(g) for g, _hw in GATES), tuft_h=0.55)
    ash_l, ash_d = act2_dress.floor_tone_colors(act4_dress.CHAR, 0.12)
    dn.mottle([("queimado_claro", ash_l), ("queimado_esc", ash_d)], [((0, 0), 48, 46)], y=act4_dress.Y_BURNT + 0.0008, rmin=1.6, rmax=3.6, group="queimado")
    for x, zz in dn.spots([((0, 0), 100, 34)], r=1.0, spacing=9.0, blocked=True, road=2.0):      # tocos carbonizados e cinza solta pelo vale
        if math.hypot(x, zz) < TOWN_R + 6.0:
            continue
        dn.cyl("campo", dn.m("toco_queimado", act4_dress.CHAR_WOOD), (x, zz), 0.22, 0.14, 0.5, 0.0, 5, jitter=0.2)
        dn.pebbles("campo", stone_m, (x + 0.8, zz + 0.3), 3, 0.8)
    for i, (x, zz) in enumerate(NODES):                       # depois da Trincheira: terra revolvida em tons do chão (nada vivo, nada saturado)
        lt, dk = act2_dress.floor_tone_colors((0.4, 0.39, 0.3), 0.1)
        dn.blob("revolvida", dn.m("patch_revolvida_%d" % (i % 2), dk if i % 2 else lt), (x, zz), 6.5, act4_dress.Y_PATCH, 0.3)
    dn.signpost(H(TOWN_R + 6.0, GATE_S + 9.0), 30.0)
    dn.signpost((nw_in[0] + 5.5, nw_in[1] + 4.0), 80.0)
    dn.signpost((j_e[0] + 3.0, j_e[1] + 4.0), 0.0)

    # ---------- dados para a integração (WP5) ----------
    z.data["future_portals"] = [
        {"id": "to_field_living", "pos": list(e_out), "arrive": list(e_in), "target_map": "field_living", "label": "Campos Vivos (Lv 50-52)", "level": 50},
        {"id": "to_field_spore", "pos": list(s_out), "arrive": list(s_in), "target_map": "field_spore", "label": "Mata de Esporos (Lv 52-54)",
         "level": 52, "if": WALL_Q},
    ]
    z.data["portal_gate_hint"] = {"to_city_lumeria": {"note": "a volta é livre; a ida (city_lumeria/to_city_semeadura) pede nível 50 + hx3_epilogue"}}
    z.data["stage_tags"] = [
        {"tag": "pal_trincheira_obra", "unless": WALL_Q}, {"tag": "pal_trincheira_pronta", "if": WALL_Q}, {"tag": "s1_lucidos", "if": WALL_Q},
        {"tag": "s0_restolho", "unless": EPILOGUE_Q}, {"tag": "s4_trigo", "if": EPILOGUE_Q},
    ]
    z.data["stage_npcs"] = {"semeadura_lucid_0": {"if": WALL_Q}, "semeadura_lucid_1": {"if": WALL_Q}}
    z.data["stage_npcs_hint"] = {"semeadura_refugee_a..d": "aparecem por `if` nas missoes dos refugiados (GDD Q4-28/Q4-29; o id da quest e do WP10)"}
    z.data["siege_hint"] = {"segments": [{"id": "trincheira", "quest": WALL_Q, "route": "cerco_trincheira"}], "close_all": WALL_Q,
                            "safe_points": [list(TOWN_C), list(H(TOWN_R - 6.0, GATE_N))], "note": "só em S0; a leva para no vão da Trincheira (fora do forte)"}
    z.data["crystal_hint"] = list(crystal)
    z.data["trainer_hint"] = list(H(9.8, -10.0))
    z.data["town"]["centerpiece"] = {"kind": "marco_semeadura", "max_height": 2.0, "plaza_r": PLAZA_R, "crystal": list(crystal), "beacon": list(BEACON)}
    z.data["poi"] = {"praca": list(TOWN_C), "farol": list(BEACON), "celeiro": list(GRANARY), "silos": list(SILOS), "moinho": [round(mill_front[0], 2), round(mill_front[1], 2)],
                     "acampamento": list(CAMP), "altar": list(ALTAR), "trincheira": list(trench_in), "chegada": list(nw_in), "portao_leste": list(e_in),
                     "portao_sul": list(s_in)}
    z.data["monster_ids"] = {"node": NODE_ID}
    z.data["creep_hint"] = {"plane_y_mm": 6.6, "node_radius": NODE_R, "nodes": [list(p) for p in NODES], "unless": WALL_Q,
                            "note": "mascara: town_radius + 8 m, 10 m de cristal/chegada/NPC de servico e lugar com NPC (GDD 7.1.2)"}
    # Vida (GDD §10.3; formato de rota para MapsCatalog.LIVING_NPCS: pontos [x, z] ou [x, z, s de parada]); `alarm` = abrigo na leva
    alarm = list(H(6.0, -60.0))
    wall_walk = [list(H(TOWN_R - 3.6, a)) for a in (20.0, 45.0, 70.0, 110.0, 135.0, 160.0, 200.0, 250.0, 290.0, 340.0)]
    z.data["living_hint"] = [
        {"id": "stake_carrier_a", "carry": "carry_log", "route": [list(H(18.5, 118.0)) + [4.0], list(H(TOWN_R - 2.0, GATE_S)), [1.5, 40.0], [-1.0, 49.0], list(H(TRENCH_R - 4.0, 100.0)) + [5.0], [-1.0, 49.0], [1.5, 40.0], list(H(TOWN_R - 2.0, GATE_S))],
         "unless": WALL_Q, "alarm": alarm},
        {"id": "stake_carrier_b", "carry": "carry_log", "route": [list(H(18.5, 128.0)) + [4.0], list(H(TOWN_R - 2.0, GATE_S)), [1.5, 40.0], [-1.0, 49.0], list(H(TRENCH_R - 4.0, 80.0)) + [5.0], [-1.0, 49.0], [1.5, 40.0], list(H(TOWN_R - 2.0, GATE_S))],
         "unless": WALL_Q, "alarm": alarm},
        {"id": "sack_farmer_a", "carry": "carry_sack", "route": [[2.0, -63.0, 5.0], [-2.0, -53.0], [3.0, -42.0], list(H(TOWN_R - 2.0, GATE_N)), list(H(11.0, -128.0, GRANARY)) + [5.0], list(H(TOWN_R - 2.0, GATE_N)), [3.0, -42.0], [-2.0, -53.0]], "alarm": alarm},
        {"id": "sack_farmer_b", "carry": "carry_sack", "route": [list(mill_front) + [5.0], [57.0, -3.0], list(H(TOWN_R - 2.0, GATE_E)), list(H(9.5, 20.0, GRANARY)) + [5.0], list(H(TOWN_R - 2.0, GATE_E)), [57.0, -3.0]], "alarm": alarm},
        {"id": "supply_cart", "carry": "cart_draft", "flow": True, "route": [list(nw_in), [-53.0, -62.0], [-58.0, -44.0], [-54.0, -26.0], list(j_w), [-37.0, -2.5], list(H(TOWN_R - 4.0, GATE_W)) + [8.0], [-37.0, -2.5], list(j_w), [-54.0, -26.0], [-58.0, -44.0], [-53.0, -62.0]], "alarm": alarm},
        {"id": "wall_watch", "route": wall_walk, "flow": True, "alarm": alarm},
        {"id": "field_farmer_a", "route": [list(H(TOWN_R + 9.0, -40.0)) + [8.0], list(H(TOWN_R + 12.0, -62.0)) + [8.0]], "if": HARVEST_Q, "alarm": alarm},
        {"id": "field_farmer_b", "route": [list(H(TOWN_R + 9.0, 160.0)) + [8.0], list(H(TOWN_R + 12.0, 204.0)) + [8.0]], "if": HARVEST_Q, "alarm": alarm},
        {"id": "plaza_child_a", "route": [list(H(4.0, 150.0)), list(H(6.0, 60.0)), list(H(4.5, -20.0)), list(H(6.0, -150.0))], "flow": True, "if": HARVEST_Q, "alarm": alarm},
        {"id": "harvest_dancer", "route": [list(H(8.0, a, GRANARY)) for a in (150.0, 200.0, 250.0, 300.0, 350.0, 40.0)], "flow": True, "if": EPILOGUE_Q},
    ]
    z.data["gather_hint"] = [
        {"item": "estacas da Trincheira (Q4 S0)", "shape": "crate", "pos": list(H(TOWN_R + 10.0, 62.0)), "radius": 6.0, "count": 4},
        {"item": "grão chamuscado", "shape": "crate", "pos": [SILOS[0] + 6.0, SILOS[1] + 3.0], "radius": 6.0, "count": 3},
    ]
    z.data["ground_hint"] = {"ground_color": list(GROUND), "note": "vale queimado cor de cinza-palha; anel escuro em volta do forte; forte cinza-pedra"}

    act4_ready.promote(z.data)       # future_portals de mapa já registrado viram portal (act4_ready.READY)
    north_door(z, north_portal, north_arrive)
    act5_ready.promote(z.data)       # idem para o Ato V (act5_ready.READY)
    for d in (dn, d_obra, d_pronta, d_burnt, d_green, d_lucid):
        d.flush()
    poi = {"trincheira": (0.0, 57.0), "silos": (SILOS[0], SILOS[1] - 2.0), "moinho": MILL, "acampamento": CAMP, "altar": ALTAR, "chegada": nw_in,
           "portao_s": s_in, "praca": TOWN_C, "porta_n": north_arrive}[os.environ.get("SEMEADURA_POI", "trincheira")]
    data = z.finish(export, poi=poi, ground=GROUND)
    # só para a foto do loop de layout (depois do export, que leva TODOS os lotes): esconde os lotes dos outros estágios
    stage = os.environ.get("SEMEADURA_STAGE", "")
    hide = {"s0": ("pal_trincheira_pronta", "s1_lucidos", "s4_trigo"), "s1": ("pal_trincheira_obra", "s4_trigo"),
            "s4": ("pal_trincheira_obra", "s0_restolho")}.get(stage, ())
    for o in z.coll.objects:
        if any(("det_%s_" % t) in o.name for t in hide):
            o.hide_render = True
    return data


def north_door(z, portal, arrive):
    """Porta norte (Ato V): passagem para o Acampamento da Concórdia. Entra por último e não sorteia do `z` nem dos lotes
    da zona (lote próprio, sem colisor): nada acima muda. A trilha sai do anel nordeste; o que sobrar de sólido no caminho
    é aviso `GORGE_CONFLICT` (tem de dar vazio), e nenhuma decoração é tirada do chão (só a da encosta, pelo anel)."""
    V = zone_lib.Vector
    ring_road = z.road_polys["anel_ne"]
    start = min(ring_road, key=lambda q: (q - V((20.0, -66.0))).length)
    poly = z.road("porta_norte", [(round(start.x, 2), round(start.y, 2))] + NORTH_TRAIL + [arrive, portal], w=NORTH_W, end_clearing=False)
    z.arrival(arrive, toward=portal, r=NORTH_LARGO, name="chegada_norte")
    z.data["future_portals"].append({"id": "to_city_concordia", "pos": list(portal), "arrive": list(arrive), "target_map": "city_concordia",
                                     "label": "Acampamento da Concórdia (Lv 55-60)", "level": 55, "if": EPILOGUE_Q})
    z.data["arrive_from_city_concordia"] = list(arrive)
    z.data["poi"]["porta_norte"] = list(arrive)
    print("BACK concordia (target_pos do portal de volta em city_concordia)", arrive, "| porta norte: portal", portal)
    for o in z.data["obstacles"]:
        if o["kind"] == "cliff" or o.get("y"):
            continue
        p = V(o["pos"])
        half = max(o["size"][0], o["size"][2]) * 0.5
        solid = o.get("solid", True)
        if zone_lib.poly_dist(p, poly) < NORTH_W * 0.5 + (1.2 if solid else 0.3) + half or (solid and (p - V(arrive)).length < NORTH_LARGO + half):
            print("GORGE_CONFLICT porta norte: %s em %s (%s)" % (o["kind"], o["pos"], o["size"]))
    for sp in z.data["spawners"]:
        if (V(sp["pos"]) - V(arrive)).length < 30.0:
            print("GORGE_CONFLICT porta norte: spawner %s %s perto da chegada" % (sp["monster_id"], sp["pos"]))
    # o marco da porta (só visual, lote próprio): dois esteios de pedra do forte com tocha, a flâmula clara da aliança e a placa
    d = Dress(z, seed=207)
    a = math.radians(CONCORDIA_DEG)
    out = (math.cos(a), math.sin(a))
    side = (-out[1], out[0])
    mid = ((portal[0] + arrive[0]) * 0.5, (portal[1] + arrive[1]) * 0.5)
    st, std = d.m("forte_pedra", act4_dress.STONE), d.m("forte_pedra_esc", act4_dress.STONE_D)
    wood = d.m("forte_estaca", act4_dress.STAKE)
    for s in (-1, 1):
        q = (mid[0] + side[0] * s * 3.4, mid[1] + side[1] * s * 3.4)
        d.cyl("porta_norte", std, q, 0.75, 0.7, 0.4, 0.0, 6)
        d.cyl("porta_norte", st, q, 0.6, 0.5, 2.6, 0.4, 6)
        d.cyl("porta_norte", std, q, 0.66, 0.66, 0.22, 3.0, 6)
        d.cyl("porta_norte", wood, q, 0.16, 0.0, 0.7, 3.22, 5)
        d.torch((q[0] - out[0] * 1.1, q[1] - out[1] * 1.1), 2.2, g="porta_norte")
    d.flag((mid[0] + side[0] * 4.6, mid[1] + side[1] * 4.6), (0.9, 0.86, 0.74), h=4.8, rot=-CONCORDIA_DEG, tatter=False, w=1.1, drop=1.8)
    d.signpost((arrive[0] - side[0] * 4.2 - out[0] * 2.0, arrive[1] - side[1] * 4.2 - out[1] * 2.0), 20.0)
    d.flush()
