"""Fendas do 60 (GDD design/gdd/fim-de-jogo-60.md §2, pacote E3): os 5 mapas-instância, um por ato. Mesma receita das
masmorras ramificadas (build_dungeons.build_graph: salões + ligações por dados, rocha sólida entre as alas, acabamento em
lote), com um vale maior (6 salões, dois deles arenas de 20 m de raio) e três coisas próprias da Fenda:

  * a chegada é um salão (entrada + eco do NPC que dá as missões de dentro) e o portal de saída chama `rift_exit`;
  * o Guardião fica no ÚLTIMO salão, atrás de um único gargalo: o corredor do selo, com dois batentes sólidos que deixam
    um vão de SEAL_W m (o pacote E4 fecha o vão até o 1º chefe cair e 2 das 3 missões saírem);
  * a assinatura comum: fendas de luz jade (`glow_fenda`, a cor Ancestral) no chão e nas paredes (rift_dress.py).

Sem janela (um Blender por Fenda; `--shots` grava as fotos de revisão: de cima + câmera do jogo em cada salão):

    blender -b --factory-startup --python tools/blender/zones/build_rifts.py -- [--only=rift_hive,...] [--export]
                                                                               [--shots=<pasta ABSOLUTA>]

Saída: `assets/models/map_<id>.glb` + `data/zones/<id>.json`. Além dos campos de sempre (obstáculos, spawners, portais,
estradas), o JSON leva o bloco `"rift"`, dados puros para o lado do código (E4):

    "rift": {
      "entry": [x, z],                  onde o grupo chega (5 m para dentro do portal de saída; = "spawn")
      "exit": [x, z],                   o portal `rift_exit` (também em "portals")
      "echo_npc": [x, z, facing],       o eco que dá as 3 missões (facing em graus, como em "npcs")
      "seal": [x, z, width, rot_deg],   o vão do selo: centro, largura livre (m) e a rotação Y de uma caixa cujo x local
                                        atravessa o corredor (um colisor [width, alto, ~1] com essa rotação fecha o vão)
      "boss_hall": [x, z, r],           salão do 1º chefe (o spawner dele está no centro)
      "guardian_hall": [x, z, r],       salão do Guardião (idem)
      "objects": [[x, z], ...],         >= 8 pousos livres nos salões do meio para os objetos de missão
      "object_halls": ["nome", ...],    o salão de cada pouso (mesma ordem de "objects")
      "halls": {"nome": [x, z, r, papel]},   papel = entry | mid | boss | guardian
      "boss": id, "guardian": id,       ids do monsters_catalog
      "mission_mobs": {...},            ids sugeridos para as missões "mate o X" (onde nascem: "spawners")
      "catalog_hint": {...}             nome, chão, luz e música sugeridos para o MapDef (espelhados em loading_art.ZONES)
    }

Coordenadas do jogo (x, z), metros de verdade (aqui NÃO há o SCALE do build_dungeons). Chão: tinta só em tons do
próprio chão; nada vermelho/laranja saturado no chão (cor de aviso de golpe); o jade é fino (fendas) e parado.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from mathutils import Vector

import build_dungeons as bd
import rift_dress
from zone_lib import Zone, along

MAP_SIZE = 236.0
RIM_R = 92.0              # borda do vale (as masmorras comuns usam 76): cabem 6 salões e duas arenas de 20 m
SEAL_W = 5.0              # vão livre do selo (m)
SEAL_ROAD_W = 5.6         # largura da fita do corredor do selo (os outros: WALKWAY + 1 = 6,75)
ENTRY_GAP = 5.0           # = MapsCatalog.RIFT_ENTRY_GAP: do portal de saída até a chegada, para dentro
EXIT_MAP, EXIT_POS = "city_concordia", (2.49, 10.36)      # = MapsCatalog.rift_exit_place() (frente da Pedra das Fendas)

# id -> dados. `layout.rooms`: pos (x, z), r, role (entry | mid | boss | guardian), mobs [(id, n)], mob_off, floor, boss.
# `edges` = ligações; `seal` = a ligação do selo (1º chefe -> Guardião); `packs` = bando no meio de um corredor;
# `bends` = curvatura de um corredor (fração do comprimento; sem entrada: +-0,12 alternado; o do selo é reto).
RIFTS = {
    # Ato I. CRUZ: nave ao sul, dois transeptos (ossário e capela), o cruzeiro do Conde no meio e o santuário do Lich na
    # cabeceira norte. Pedra cinza-violeta, colunatas, lápides, chama fria.
    "rift_velthar": {
        "name": "Fenda de Vel'Thar", "seed": 83, "act": 1, "music": "masmorra",
        "rock": (0.3, 0.28, 0.34), "floor": (0.44, 0.42, 0.47), "top": (0.22, 0.2, 0.26), "glow": (0.75, 0.55, 0.95),
        "ambient": (0.7, 0.64, 0.86), "sun": 0.6,
        "layout": {
            "rooms": {
                "entrada": {"pos": (0, 62), "r": 11, "role": "entry", "floor": (0.46, 0.44, 0.48)},
                "nave": {"pos": (0, 32), "r": 13, "role": "mid", "mobs": [("skeleton", 4), ("ghost", 3)], "floor": (0.45, 0.43, 0.49)},
                "ossario": {"pos": (-40, 26), "r": 12, "role": "mid", "mobs": [("skel_guard", 3), ("skel_archer", 3)], "floor": (0.47, 0.45, 0.45)},
                "capela": {"pos": (40, 26), "r": 12, "role": "mid", "mobs": [("cultist", 3), ("citadel_adept", 2)], "floor": (0.42, 0.4, 0.49)},
                "cruzeiro": {"pos": (0, -10), "r": 20, "role": "boss", "boss": "count_vargo", "floor": (0.43, 0.4, 0.47)},
                "santuario": {"pos": (0, -60), "r": 20, "role": "guardian", "boss": "lich_king", "floor": (0.42, 0.44, 0.52)},
            },
            "edges": [("entrada", "nave"), ("nave", "ossario"), ("nave", "capela"), ("nave", "cruzeiro"), ("cruzeiro", "santuario")],
            "seal": ("cruzeiro", "santuario"),
            "bends": {"entrada>nave": 0.0, "nave>cruzeiro": 0.0, "nave>ossario": 0.06, "nave>capela": -0.06},
            "packs": {"nave>cruzeiro": ("citadel_knight", 2), "nave>ossario": ("citadel_horror", 1), "nave>capela": ("frost_wraith", 2)},
        },
        "mission_mobs": {"necromancer": "cultist"},
    },
    # Ato II. ARCO: a chegada ao sul, o caminho dá a volta pelo oeste (tambores, fornalhas), o pátio de guerra de Ghar
    # ao norte e o trono de Durgash a leste; a sala dos moldes fica de lado, junto da chegada. Basalto, brasa, estandartes.
    "rift_kharzun": {
        "name": "Fenda de Kharzun", "seed": 89, "act": 2, "music": "masmorra",
        "rock": (0.31, 0.28, 0.29), "floor": (0.45, 0.4, 0.38), "top": (0.23, 0.21, 0.22), "glow": (1.0, 0.56, 0.2),
        "ambient": (1.0, 0.82, 0.68), "sun": 0.65,
        "layout": {
            "rooms": {
                "entrada": {"pos": (0, 62), "r": 11, "role": "entry", "floor": (0.46, 0.42, 0.4)},
                "tambores": {"pos": (-34, 40), "r": 13, "role": "mid", "mobs": [("orc_warrior", 4), ("orc_archer", 2)], "floor": (0.48, 0.42, 0.37)},
                "fornalhas": {"pos": (-56, -2), "r": 13, "role": "mid", "mobs": [("troll_brute", 2), ("orc_fire_archer", 3)], "floor": (0.42, 0.38, 0.38)},
                "moldes": {"pos": (40, 34), "r": 12, "role": "mid", "mobs": [("clan_guard", 3), ("lava_salamander", 2)], "floor": (0.44, 0.41, 0.41)},
                "patio": {"pos": (-26, -44), "r": 20, "role": "boss", "boss": "boss_ghar", "floor": (0.47, 0.41, 0.36)},
                "trono": {"pos": (30, -22), "r": 20, "role": "guardian", "boss": "boss_durgash", "floor": (0.43, 0.39, 0.4)},
            },
            "edges": [("entrada", "tambores"), ("entrada", "moldes"), ("tambores", "fornalhas"), ("fornalhas", "patio"), ("patio", "trono")],
            "seal": ("patio", "trono"),
            "bends": {"entrada>tambores": -0.1, "entrada>moldes": 0.1, "tambores>fornalhas": -0.14, "fornalhas>patio": -0.14},
            "packs": {"tambores>fornalhas": ("orc_warlord", 1), "fornalhas>patio": ("basalt_golem", 1), "entrada>moldes": ("goblin_slayer", 2)},
        },
        "mission_mobs": {"shaman": "stone_shaman"},
    },
    # Ato III. ESPIRAL: o baile roda em volta do Coração. Chegada ao sul, foyer e sala dos espelhos a leste, camarins ao
    # norte, o Salão da Condessa a oeste e, no CENTRO do mapa, a arena do Eco. O centro (0, -17,5) é o do rift_heart:
    # os Pedestais dos Sentidos do Eco nascem em pontos absolutos do mapa (monsters_catalog, `abs`) e caem no lugar.
    "rift_lumeria": {
        "name": "Fenda de Lumeria", "seed": 97, "act": 3, "music": "masmorra",
        "rock": (0.58, 0.52, 0.58), "floor": (0.62, 0.58, 0.61), "top": (0.4, 0.34, 0.43), "glow": (0.96, 0.9, 0.98),
        "ambient": (1.0, 0.9, 0.95), "sun": 0.75,
        "layout": {
            "rooms": {
                "entrada": {"pos": (0, 64), "r": 11, "role": "entry", "floor": (0.64, 0.6, 0.62)},
                "foyer": {"pos": (44, 44), "r": 13, "role": "mid", "mobs": [("masked_reveler", 4), ("living_censer", 2)], "floor": (0.64, 0.6, 0.6)},
                "espelhos": {"pos": (58, -6), "r": 13, "role": "mid", "mobs": [("vain_reflection", 3), ("seductress", 2)], "floor": (0.6, 0.59, 0.64)},
                "camarins": {"pos": (22, -62), "r": 13, "role": "mid", "mobs": [("veil_dancer", 3), ("first_dancer", 1), ("veil_singer", 1)], "floor": (0.65, 0.58, 0.6)},
                "salao": {"pos": (-42, -42), "r": 20, "role": "boss", "boss": "boss_countess", "floor": (0.59, 0.58, 0.64)},
                "coracao": {"pos": (0, -17.5), "r": 20, "role": "guardian", "boss": "boss_sylvare_echo", "floor": (0.64, 0.66, 0.71)},
            },
            "edges": [("entrada", "foyer"), ("foyer", "espelhos"), ("espelhos", "camarins"), ("camarins", "salao"), ("salao", "coracao")],
            "seal": ("salao", "coracao"),
            "bends": {"entrada>foyer": -0.1, "foyer>espelhos": -0.08, "espelhos>camarins": -0.12, "camarins>salao": -0.1},      # para FORA: o corredor não encosta no Coração
            "packs": {"foyer>espelhos": ("silk_hound", 2), "espelhos>camarins": ("flayer", 2), "camarins>salao": ("choir_maestro", 1)},
        },
        "mission_mobs": {"maestro": "choir_maestro", "censer": "living_censer", "guest": "masked_reveler"},
    },
    # Ato IV. ZIGUEZAGUE: túnel que serpenteia (viveiro, casulos, sinapse) até a câmara da Rainha-Ninhada e, a oeste,
    # o Ninho da Mãe. Paredes altas de casca, quitina, bolsas âmbar; os três salões do meio nascem com biomassa (nós).
    # A câmara da Rainha fica em (7,5, -45), a mesma do dg_brood: os Nós da Ninhada dela são pontos absolutos (`abs`).
    "rift_hive": {
        "name": "Fenda da Colmeia", "seed": 101, "act": 4, "music": "masmorra", "walls": "bark",
        "rock": (0.37, 0.37, 0.28), "floor": (0.52, 0.52, 0.41), "top": (0.28, 0.3, 0.2), "glow": (0.94, 0.74, 0.36),
        "ambient": (0.92, 0.94, 0.78), "sun": 0.7,
        "layout": {
            "rooms": {
                "entrada": {"pos": (0, 62), "r": 11, "role": "entry", "floor": (0.53, 0.52, 0.42)},
                "viveiro": {"pos": (30, 38), "r": 13, "role": "mid", "mobs": [("gnawer_b3", 5), ("leaper_b2", 2)], "floor": (0.5, 0.5, 0.38), "creep": True},
                "casulos": {"pos": (-14, 20), "r": 13, "role": "mid", "mobs": [("carapace_b2", 2), ("sporecaster_b2", 3)], "floor": (0.54, 0.52, 0.4), "creep": True},
                "sinapse": {"pos": (44, -4), "r": 13, "role": "mid", "mobs": [("synapse_link", 1), ("leaper_b3", 3), ("gnawer_b2", 3)], "floor": (0.51, 0.53, 0.43), "creep": True},
                "camara": {"pos": (7.5, -45), "r": 20, "role": "boss", "boss": "boss_brood_queen", "floor": (0.53, 0.5, 0.39), "creep": True},
                "ninho": {"pos": (-44, -30), "r": 20, "role": "guardian", "boss": "boss_nest_mother", "floor": (0.55, 0.56, 0.45), "creep": True},
            },
            "edges": [("entrada", "viveiro"), ("viveiro", "casulos"), ("casulos", "sinapse"), ("sinapse", "camara"), ("camara", "ninho")],
            "seal": ("camara", "ninho"),
            "bends": {"entrada>viveiro": 0.14, "viveiro>casulos": -0.12, "casulos>sinapse": -0.1, "sinapse>camara": 0.14},
            "packs": {"viveiro>casulos": ("gnawer_b3", 3), "casulos>sinapse": ("carapace_b3", 1), "sinapse>camara": ("grand_synapse_b3", 1)},
        },
        "mission_mobs": {"synapse": ["synapse_link", "grand_synapse_b3"], "node": "hive_node"},
    },
    # Ato V. BORBOLETA: celas no eixo, os altares a oeste e a sala dos braseiros a leste; as duas arenas gêmeas ao
    # norte (Lanista a oeste, Campeão Eterno a leste) ligadas pela Galeria dos Estandartes, onde fica o selo.
    "rift_votive": {
        "name": "Fenda Votiva", "seed": 103, "act": 5, "music": "votive_arena",
        "rock": (0.36, 0.34, 0.32), "floor": (0.5, 0.46, 0.4), "top": (0.27, 0.26, 0.25), "glow": (1.0, 0.56, 0.2),
        "ambient": (0.98, 0.87, 0.75), "sun": 0.7,
        "layout": {
            "rooms": {
                "entrada": {"pos": (0, 62), "r": 11, "role": "entry", "floor": (0.51, 0.47, 0.41)},
                "celas": {"pos": (0, 32), "r": 13, "role": "mid", "mobs": [("votive_blade_g2", 5), ("ember_hound_g2", 2)], "floor": (0.49, 0.46, 0.41)},
                "altares": {"pos": (-42, 16), "r": 12, "role": "mid", "mobs": [("votive_bearer_g2", 2), ("votive_blade_g2", 3)], "floor": (0.47, 0.44, 0.41)},
                "braseiros": {"pos": (42, 16), "r": 12, "role": "mid", "mobs": [("votive_molten_g2", 3), ("rubro_brute_g2", 1)], "floor": (0.52, 0.46, 0.38)},
                "arena": {"pos": (-36, -34), "r": 20, "role": "boss", "boss": "boss_lanista", "floor": (0.53, 0.48, 0.4)},
                "gloria": {"pos": (36, -34), "r": 20, "role": "guardian", "boss": "boss_eternal_champion", "floor": (0.52, 0.45, 0.36)},
            },
            "edges": [("entrada", "celas"), ("celas", "altares"), ("celas", "braseiros"), ("altares", "arena"), ("arena", "gloria")],
            "seal": ("arena", "gloria"),
            "bends": {"entrada>celas": 0.0, "celas>altares": 0.08, "celas>braseiros": -0.08, "altares>arena": -0.12},
            "packs": {"celas>altares": ("ember_hound_g2", 2), "celas>braseiros": ("rubro_brute_g2", 1), "altares>arena": ("votive_headsman_g2", 1)},
        },
        "mission_mobs": {"herald": "herald_echo", "altar": "tribute_altar"},
    },
}


# Fendas refeitas em masmorra grande do 60 (GDD fim-de-jogo-60-masmorras-raides.md, pacote M1): o mesmo id e os mesmos arquivos
# (map_<id>.glb + data/zones/<id>.json) saem do build_dg60.py. Este script NÃO as constrói mais (senão gravaria por cima a
# Fenda pequena de 6 salões); a entrada em RIFTS fica só como registro do desenho antigo.
# Fendas refeitas em masmorra grande (build_dg60.py): a Arena + toda que tem tools/blender/zones/dg60_<id>.py (pacote M3)
DG60_IDS = {"rift_votive"} | {os.path.basename(p)[5:-3] for p in __import__("glob").glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dg60_rift_*.py"))}


def _key(a, b):
    return "%s>%s" % (a, b)


def build_rift(rid, g, export=False):
    L = g["layout"]
    rooms = {k: dict(v) for k, v in L["rooms"].items()}
    edges = [tuple(e) for e in L["edges"]]
    seal_edge = tuple(L["seal"])
    ent_name = next(k for k, v in rooms.items() if v["role"] == "entry")
    boss_name, guard_name = seal_edge
    ent = rooms[ent_name]
    out = Vector(ent["pos"]).normalized()                       # para fora do mapa: a saída fica do lado da borda
    exit_pos = (round(ent["pos"][0] + out.x * (ent["r"] - 3.0), 2), round(ent["pos"][1] + out.y * (ent["r"] - 3.0), 2))
    entry = (round(exit_pos[0] - out.x * ENTRY_GAP, 2), round(exit_pos[1] - out.y * ENTRY_GAP, 2))
    z = Zone(rid, size=MAP_SIZE, rim=(RIM_R, 3.0, 2.0, 1.5), seed=g["seed"], spawn=entry, palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(c * 1.1 for c in g["rock"]),
        "hill_grass": tuple(g.get("top", tuple(c * 1.2 for c in g["rock"]))), "road": g["floor"], "street": g["floor"],
    })
    z.data["portals"].append({"id": "rift_exit", "pos": list(exit_pos), "radius": 2.0, "target_map": EXIT_MAP,
                              "target_pos": list(EXIT_POS), "label": "Sair da Fenda"})
    z.block(exit_pos, 7)
    bends, packs = L.get("bends", {}), L.get("packs", {})
    seal_pos, seal_t = None, None
    for i, (a, b) in enumerate(edges):
        (ax, ay), (bx, by) = rooms[a]["pos"], rooms[b]["pos"]
        is_seal = (a, b) == seal_edge
        bend = 0.0 if is_seal else bends.get(_key(a, b), 0.12 if i % 2 else -0.12)
        mid = ((ax + bx) / 2 + (by - ay) * bend, (ay + by) / 2 - (bx - ax) * bend)
        z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=SEAL_ROAD_W if is_seal else bd.WALKWAY + 1.0, end_clearing=False)
        if is_seal:                                             # o vão fica a meio caminho entre as bordas dos dois salões
            t = (Vector((bx, by)) - Vector((ax, ay)))
            gap = t.length - rooms[a]["r"] - rooms[b]["r"]
            t.normalize()
            p = Vector((ax, ay)) + t * (rooms[a]["r"] + gap * 0.5)
            seal_pos, seal_t = (round(p.x, 2), round(p.y, 2)), t
        pack = packs.get(_key(a, b))
        if pack:
            z.spawner(pack[0], round(mid[0], 2), round(mid[1], 2), bd.CORRIDOR_PACK_R, pack[1], 30.0)
    for name, room in rooms.items():
        x, y = room["pos"]
        z.plaza(name, (x, y), room["r"], "road")
        bd._room_dress(z, name, room, rooms, edges)
        z.block((x, y), room["r"] + 4.3)                        # raio do salão + raio da rocha: a parede encosta na borda
        for mob, n in room.get("mobs", []):
            ox, oy = room.get("mob_off", (0.0, 0.0))
            z.spawner(mob, x + ox, y + oy, room["r"] - 3.0, n, 30.0)
        if "boss" in room:
            z.spawner(room["boss"], x, y, 2, 1, 240.0)
    z.cliffs(snow=False)
    bd._rock_fill(z, rid, g.get("walls", ""), rim=RIM_R)
    z.data["hangouts"] = []
    perp = Vector((-out.y, out.x))
    echo = Vector(ent["pos"]) + perp * 4.6 - out * 1.2
    look = Vector(entry) - echo
    ctx = {"entry": entry, "exit": exit_pos, "out": (out.x, out.y), "echo": (round(echo.x, 2), round(echo.y, 2)),
           "seal_pos": seal_pos, "seal_t": (seal_t.x, seal_t.y), "seal_w": SEAL_W, "entry_hall": ent_name,
           "mid": [k for k, v in rooms.items() if v["role"] == "mid"], "boss": boss_name, "guardian": guard_name, "glow": g["glow"]}
    info = rift_dress.DRESS[rid](z, rooms, edges, ctx)
    hall = lambda n: [rooms[n]["pos"][0], rooms[n]["pos"][1], rooms[n]["r"]]
    floor = g["floor"]
    z.data["rift"] = {
        "entry": list(entry), "exit": list(exit_pos),
        "echo_npc": [ctx["echo"][0], ctx["echo"][1], round(math.degrees(math.atan2(look.x, look.y)), 1)],
        "seal": [seal_pos[0], seal_pos[1], SEAL_W, round(along(-seal_t.y, seal_t.x), 1)],
        "boss_hall": hall(boss_name), "guardian_hall": hall(guard_name),
        "objects": info["objects"], "object_halls": info["object_halls"],
        "halls": {n: hall(n) + [rooms[n]["role"]] for n in rooms},
        "boss": rooms[boss_name]["boss"], "guardian": rooms[guard_name]["boss"],
        "mission_mobs": g.get("mission_mobs", {}),
        "catalog_hint": {"name": g["name"], "act": g["act"], "ground": [round(c * 0.8, 2) for c in floor],
                         "ambient": list(g["ambient"]), "sun": g["sun"], "music": g["music"],
                         "note": "ground = loading_art.ZONES[<id>]['ground'] (o check _check_loading_art compara com MapDef.ground_color)"},
    }
    z.cam_game = tuple(ent["pos"])
    data = z.finish(export, poi=tuple(rooms[guard_name]["pos"]), ground=floor)
    return z, rooms, data


def shots(z, rooms, out_dir, rid):
    """Fotos de revisão: de cima (1000 px, só o vale) e a câmera do jogo (52 graus, 24 m) no centro de cada salão."""
    import render_views
    os.makedirs(out_dir, exist_ok=True)
    cams = []
    spots = dict(rooms, selo={"pos": tuple(z.data["rift"]["seal"][:2])})
    for name, room in spots.items():
        cd = bpy.data.cameras.new("CAM_h_" + name)
        cd.lens_unit = "FOV"
        cd.angle = math.radians(56)
        cd.clip_start = 2.0
        co = bpy.data.objects.new("CAM_h_" + name, cd)
        tgt = Vector((room["pos"][0], -room["pos"][1], 0.8))
        co.location = tgt + Vector((0, -math.cos(math.radians(52)) * 24, math.sin(math.radians(52)) * 24))
        co.rotation_euler = (math.radians(38), 0, 0)
        z.sc.collection.objects.link(co)
        cams.append(co.name)
    bpy.data.objects["CAM_top"].data.ortho_scale = 2.0 * (RIM_R + 8.0)
    render_views.render(out_dir, rid, cams=("CAM_top",), size=1000)
    render_views.render(out_dir, rid, cams=tuple(cams), size=900)


def build(export=False, only=None, shots_dir=None):
    for rid, g in RIFTS.items():
        if only and rid not in only:
            continue
        if rid in DG60_IDS:               # refeita em masmorra grande: quem gera o mapa agora e o build_dg60.py
            print("build_rifts: %s pulada (masmorra grande do 60: tools/blender/zones/build_dg60.py -- --only=%s)" % (rid, rid))
            continue
        z, rooms, _ = build_rift(rid, g, export)
        if shots_dir:
            shots(z, rooms, shots_dir, rid)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--only=")), None)
    sdir = next((a.split("=", 1)[1] for a in args if a.startswith("--shots=")), None)
    build(export="--export" in args, only=only, shots_dir=sdir)
