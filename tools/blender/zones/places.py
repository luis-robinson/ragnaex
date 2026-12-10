"""Lugares pequenos que deixam a zona viva: cabana com NPC, acampamento de monstros, santuário e entrada de dungeon.
Cada zona só declara uma lista de dados (`PLACES` em build_<zona>.py) e chama `places.build(z, PLACES)`; a forma vem daqui.
Funciona com Zone e com o objeto equivalente de Aldara: precisa de data, ob, coll, P, road_polys, rivers e block(c, r).
Chame depois das estradas/rio e antes da vegetação (block reserva o chão; a trilha entra em road_polys).
"""
import math
from mathutils import Vector
from zone_lib import along, box, catmull, cyl, disc, mat, poly_dist, ribbon

TRAIL_W = 2.4
TRAIL_Y = 0.0108        # abaixo da estrada (0.012) e das pontas dela (0.011-0.0115), acima das manchas de chão
TRAIL_COL = (0.6, 0.5, 0.36)       # areia; a zona troca com `z.trail_color = (r, g, b)` antes de places.build
GATE_R = 5.5            # raio do morro da entrada de dungeon

# Vale de Aldara cresceu ~20%: tudo fora da muralha se afasta do centro (a vila não muda). Uma função só, usada
# pela zona, pelas entradas de dungeon dela e pelas chegadas das zonas vizinhas.
ALDARA_KEEP_R = 36.0         # muralha ANTIGA (30) + folga: dentro disto nada se mexe (a muralha hoje tem raio 42, build_city_aldara.TOWN_R; o vale de fora não mudou)
ALDARA_GROW = 1.2


def grow_aldara(p):
    v = Vector((float(p[0]), float(p[1])))
    r = v.length
    if r <= ALDARA_KEEP_R:
        return (round(v.x, 2), round(v.y, 2))
    k = (ALDARA_KEEP_R + (r - ALDARA_KEEP_R) * ALDARA_GROW) / r
    return (round(v.x * k, 2), round(v.y * k, 2))


DUNGEONS = {
    "dg_gruta": {"zone": "city_aldara", "gate": grow_aldara((86.0, -42.0)), "face": 100.0, "name": "Gruta Gotejante", "seed": 5, "flip": 1,
                 "rooms": [("slime_blue", 8), ("boar", 6), ("slime_blue", 7)], "boss": "slime_king",
                 "rock": (0.34, 0.37, 0.42), "floor": (0.42, 0.45, 0.46), "glow": (0.45, 0.8, 0.95)},
    "dg_ninho": {"zone": "field_forest", "gate": (-70.0, 76.0), "face": 40.0, "name": "Ninho Profundo", "seed": 7, "flip": -1,
                 "rooms": [("spider", 8), ("spider", 8), ("ent", 4)], "boss": "spider_queen",
                 "rock": (0.27, 0.3, 0.27), "floor": (0.36, 0.38, 0.32), "glow": (0.6, 0.95, 0.5)},
    "dg_cripta": {"zone": "field_ruins", "gate": (20.0, -92.0), "face": 90.0, "name": "Cripta de Vel'Thar", "seed": 9, "flip": 1,
                  "rooms": [("skeleton", 8), ("ghost", 7), ("golem", 3)], "boss": "crypt_lord",
                  "rock": (0.3, 0.28, 0.33), "floor": (0.42, 0.4, 0.42), "glow": (0.75, 0.55, 0.95)},
}
# Catacumbas: dungeon ramificada. `layout` = salões + ligações (build_dungeons.build_graph); o selo leva ao Trono, um mapa à parte.
DUNGEONS["dg_catacumbas"] = {
    "zone": "city_aldara", "gate": grow_aldara((84.0, 56.0)), "face": 200.0, "name": "Catacumbas do Conde", "seed": 11,
    "rock": (0.27, 0.26, 0.31), "floor": (0.4, 0.38, 0.42), "glow": (0.55, 0.45, 0.9),
    "layout": {
        "rooms": {
            "vestibulo": {"pos": (0, 20), "r": 12},
            "oeste_1": {"pos": (-30, 18), "r": 10, "mobs": [("zombie", 6)]},
            "oeste_2": {"pos": (-42, -8), "r": 10, "mobs": [("bone_recruit", 5), ("bone_archer", 3)]},
            "oeste_chefe": {"pos": (-24, -36), "r": 13, "boss": "bone_captain"},
            "leste_1": {"pos": (30, 18), "r": 10, "mobs": [("ghoul", 5)]},
            "alcova": {"pos": (30, 42), "r": 6},
            "leste_2": {"pos": (42, -8), "r": 10, "mobs": [("wraith", 4), ("zombie", 4)]},
            "leste_chefe": {"pos": (24, -36), "r": 13, "boss": "wailing_widow"},
            "selo": {"pos": (0, -8), "r": 7, "mobs": [("bone_recruit", 2)]},
        },
        "edges": [("chegada", "vestibulo"), ("vestibulo", "oeste_1"), ("oeste_1", "oeste_2"), ("oeste_2", "oeste_chefe"),
                  ("vestibulo", "leste_1"), ("leste_1", "alcova"), ("leste_1", "leste_2"), ("leste_2", "leste_chefe"), ("vestibulo", "selo")],
        "npcs": {"sister_odete": (-6.0, 24.0, 90.0), "gravedigger_bento": (30.0, 44.0, 180.0)},
        "door": {"target": "dg_catacumbas_trono", "pos": (0.0, -12.0), "label": "Selo do Conde"},
    },
}
DUNGEONS["dg_catacumbas_trono"] = {
    "zone": "dg_catacumbas", "return": (0.0, -6.0), "name": "Trono do Conde", "seed": 13,
    "rock": (0.24, 0.2, 0.28), "floor": (0.38, 0.32, 0.4), "glow": (0.7, 0.3, 0.85),
    "layout": {
        "rooms": {
            "galeria": {"pos": (0, 16), "r": 10, "mobs": [("bone_recruit", 3), ("bone_archer", 2)]},
            "trono": {"pos": (0, -20), "r": 17, "boss": "count_vargo"},
        },
        "edges": [("chegada", "galeria"), ("galeria", "trono")],
    },
}
# Coração da Árvore: a raiz norte da Árvore-Mãe Ancestral (Cidade Élfica) desce ao salão do Rei Élfico.
# Dentro da Árvore-Mãe: a porta é um arco entalhado no tronco, virada para a câmera do jogo (sudeste) (style "tree", sem morro); paredes de casca altas
# com musgo em cima, chão de raiz, seiva brilhando e lanternas élficas.
TREE_ROOT_DECOR = [("log", 4, (2.6, 0.8, 0.9), (0.4, 0.3, 0.2)), ("stump", 3, (1.2, 0.9, 1.2), (0.38, 0.28, 0.2)), ("bush", 3, (1.4, 0.8, 1.4), (0.3, 0.55, 0.35))]
TREE_SAP_DECOR = [("crystal", 4, (0.9, 1.6, 0.9), (0.75, 1.0, 0.5)), ("elf_lantern", 3, (0.6, 2.4, 0.6), None), ("flowers", 3, (1.4, 0.4, 1.4), (0.8, 0.95, 0.6))]
DUNGEONS["dg_coracao"] = {
    "zone": "elf_city", "gate": (6.2, 6.2), "face": 45.0, "style": "tree", "name": "Coração da Árvore", "seed": 17,
    "rock": (0.42, 0.3, 0.2), "floor": (0.5, 0.4, 0.28), "glow": (0.7, 1.0, 0.5), "walls": "bark", "top": (0.3, 0.5, 0.3),
    "layout": {
        "rooms": {
            "raizes": {"pos": (0, 18), "r": 12, "mobs": [("elf_archer", 3), ("elf_warrior", 3)], "floor": (0.46, 0.36, 0.24), "decor": TREE_ROOT_DECOR,
                       "inner": [("log", 3, (3.2, 0.9, 1.0), (0.42, 0.3, 0.2)), ("elf_lantern", 2, (0.6, 2.4, 0.6), None)]},
            "seiva": {"pos": (-26, -8), "r": 10, "mobs": [("trent", 2), ("elf_warden", 1)], "floor": (0.5, 0.56, 0.3), "decor": TREE_SAP_DECOR, "pool": (0.75, 1.0, 0.5)},
            "trono": {"pos": (6, -36), "r": 17, "boss": "elf_king", "floor": (0.56, 0.46, 0.3), "pool": (0.75, 1.0, 0.5),
                      "inner": [("log", 5, (3.6, 1.0, 1.1), (0.4, 0.28, 0.18)), ("crystal", 3, (0.8, 1.4, 0.8), (0.75, 1.0, 0.5))],
                      "decor": [("dead_tree", 6, (1.6, 3.6, 1.6), (0.4, 0.3, 0.2)), ("elf_lantern", 4, (0.6, 2.4, 0.6), None), ("crystal", 3, (0.9, 1.6, 0.9), (0.75, 1.0, 0.5))]},
        },
        "edges": [("chegada", "raizes"), ("raizes", "seiva"), ("seiva", "trono")],
    },
}
MOSS_FLOOR = (0.44, 0.5, 0.34)
MOSS_DECOR = [("rock", 6, (1.5, 0.9, 1.3), (0.42, 0.56, 0.34)), ("bush", 4, (1.6, 0.9, 1.6), (0.34, 0.5, 0.3))]
CRYSTAL_FLOOR = (0.5, 0.54, 0.62)
CRYSTAL_DECOR = [("pillar", 6, (0.55, 2.4, 0.55), (0.45, 0.75, 1.0)), ("rock", 3, (1.3, 0.8, 1.1), (0.55, 0.62, 0.75))]
# Pedreira dos Golens (Floresta, 11-15): acampamento de mineiros no vestíbulo, ala do musgo (oeste) e do cristal (leste),
# cada uma com um guardião; o Veio no fundo leva ao Coração da Pedreira (mapa à parte, abre com os dois guardiões mortos).
DUNGEONS["dg_pedreira"] = {
    "zone": "field_forest", "gate": (-88.0, -42.0), "face": 49.0, "name": "Pedreira dos Golens", "seed": 19,
    "rock": (0.52, 0.42, 0.3), "floor": (0.56, 0.49, 0.38), "glow": (0.45, 0.75, 1.0),
    "layout": {
        "rooms": {
            "vestibulo": {"pos": (0, 20), "r": 12, "floor": (0.6, 0.52, 0.4), "decor": [("tent", 2, (3.2, 2.3, 3.2), (0.62, 0.5, 0.34)), ("crate", 4, (1.0, 1.0, 1.0), None), ("barrel", 3, (0.8, 1.0, 0.8), None)]},
            "musgo_1": {"pos": (-30, 16), "r": 10, "mobs": [("golem_moss", 6)], "floor": MOSS_FLOOR, "decor": MOSS_DECOR},
            "musgo_2": {"pos": (-44, -10), "r": 10, "mobs": [("golem_moss", 3), ("golem_stone", 2)], "floor": MOSS_FLOOR, "decor": MOSS_DECOR},
            "musgo_chefe": {"pos": (-26, -36), "r": 13, "boss": "golem_ancient", "floor": (0.38, 0.5, 0.3), "decor": MOSS_DECOR},
            "cristal_1": {"pos": (30, 16), "r": 10, "mobs": [("golem_shard", 4), ("golem_stone", 1)], "floor": CRYSTAL_FLOOR, "decor": CRYSTAL_DECOR},
            "cristal_2": {"pos": (44, -10), "r": 10, "mobs": [("golem_stone", 3), ("golem_shard", 2)], "floor": CRYSTAL_FLOOR, "decor": CRYSTAL_DECOR},
            "cristal_chefe": {"pos": (26, -36), "r": 13, "boss": "crystal_warden", "floor": (0.44, 0.52, 0.66), "decor": CRYSTAL_DECOR},
            "veio": {"pos": (0, -8), "r": 7, "mobs": [("golem_stone", 2)], "floor": (0.66, 0.46, 0.3)},
        },
        "edges": [("chegada", "vestibulo"), ("vestibulo", "musgo_1"), ("musgo_1", "musgo_2"), ("musgo_2", "musgo_chefe"),
                  ("vestibulo", "cristal_1"), ("cristal_1", "cristal_2"), ("cristal_2", "cristal_chefe"), ("vestibulo", "veio")],
        "npcs": {"miner_tadeu": (-6.0, 24.0, 90.0), "miner_rosa": (6.0, 25.0, 270.0)},
        "door": {"target": "dg_pedreira_coracao", "pos": (0.0, -12.0), "label": "Veio da Montanha"},
    },
}
DUNGEONS["dg_pedreira_coracao"] = {
    "zone": "dg_pedreira", "return": (0.0, -6.0), "name": "Coração da Pedreira", "seed": 23,
    "rock": (0.46, 0.32, 0.24), "floor": (0.52, 0.4, 0.32), "glow": (1.0, 0.6, 0.3),
    "layout": {
        "rooms": {
            "galeria": {"pos": (0, 16), "r": 10, "mobs": [("golem_stone", 2), ("golem_shard", 2)], "floor": (0.56, 0.46, 0.36), "decor": MOSS_DECOR[:1] + CRYSTAL_DECOR[:1]},
            "coracao": {"pos": (0, -20), "r": 17, "boss": "quarry_heart", "floor": (0.66, 0.42, 0.28),
                        "decor": [("pillar", 6, (0.7, 2.6, 0.7), (1.0, 0.6, 0.3)), ("rock", 5, (1.6, 1.0, 1.4), (0.5, 0.36, 0.28))]},
        },
        "edges": [("chegada", "galeria"), ("galeria", "coracao")],
    },
}
# Grutas Goblin (Costa Partida, Ato II 30-35): boca ao norte da Aldeia de Palafitas. Três salões (lamaçal, forja, tambores)
# e o Selo do Agitador no fundo, onde o Agitador-Mor bate o tambor de guerra.
GOBLIN_DECOR = [("crate", 4, (1.0, 1.0, 1.0), None), ("barrel", 3, (0.8, 1.0, 0.8), None), ("rock", 3, (1.4, 0.9, 1.2), (0.42, 0.4, 0.3))]
DUNGEONS["dg_goblin"] = {
    "zone": "field_coast", "gate": (-78.0, -38.0), "face": 55.0, "name": "Grutas Goblin", "seed": 29,
    "rock": (0.36, 0.34, 0.26), "floor": (0.44, 0.4, 0.3), "glow": (0.95, 0.45, 0.25),
    "layout": {
        "rooms": {
            # cada salão tem a sua cor de chão e o seu miolo, para se saber onde se está só de olhar de cima:
            # lamaçal verde com poça turva, forja de basalto escuro com lava laranja, tambores roxo-vinho com a pele do tambor pintada no chão,
            # selo vermelho-sangue com a brasa do Agitador-Mor
            # `mob_off` (metros, depois da escala): o bando do lamaçal nasce 7 m para dentro, fora do alcance de quem acabou
            # de chegar (antes a borda do bando ficava a 7 m da chegada e os lanceiros de nível 30 atacavam em 2 s);
            # a entrada é dos Empaladores (33), o bicho da gruta: 3, cada um com 2 lanceiros de escolta (~9 bichos)
            "lamacal": {"pos": (0, 20), "r": 12, "mobs": [("goblin_impaler", 3)], "mob_off": (0.0, -7.0), "floor": (0.3, 0.46, 0.3), "pool": (0.36, 0.6, 0.52),
                        "decor": GOBLIN_DECOR + [("stump", 4, (1.0, 0.8, 1.0), (0.36, 0.3, 0.2))]},
            # forja: basalto fuliginoso (era laranja-ferrugem: a lava laranja sumia no chão; art review 2026-11-13, item 3).
            # r5: albedo cinza-AZULADO (era 0.34/0.3/0.29, que sob a tocha quente saía marrom como caixotes, goblins e rocha) e a
            # poça de lava do centro vira só a brasa do miolo (`pool_r` 0.1; era 0.22 = 2,75 m de laranja aceso bem onde o bando
            # luta: goblin creme/oliva em cima de laranja não se lia). A crosta escura em volta sai de act2_dress.goblin.
            "forja": {"pos": (-30, -4), "r": 10, "mobs": [("goblin_impaler", 3), ("goblin_lancer", 3)], "floor": (0.36, 0.37, 0.43),
                      "pool": (1.0, 0.5, 0.2), "pool_r": 0.1, "decor": [("anvil", 3, (1.0, 1.0, 0.6), (0.4, 0.4, 0.42)), ("cauldron", 2, (1.1, 1.0, 1.1), (0.3, 0.3, 0.32))] + GOBLIN_DECOR[:2]},
            "tambores": {"pos": (28, -16), "r": 10, "mobs": [("orc_recruit", 3), ("goblin_agitator", 1)], "floor": (0.48, 0.26, 0.4),
                         # pele do tambor no centro: tinta fosca num tom do chão (`pool_glow` False), menor; o disco creme que
                         # brilhava lia-se como aviso de golpe (cone/área brancos)
                         "pool": (0.6, 0.4, 0.47), "pool_r": 0.16, "pool_glow": False, "decor": [("barrel", 7, (1.5, 1.2, 1.5), (0.74, 0.24, 0.2))]},
            # chão de pedra cinza-quente (era vermelho-sangue: os avisos vermelhos do Agitador-Mor sumiam nele) e a brasa do
            # centro pequena (`pool_r`), só um acento (art review 2026-11-13, item 3)
            "selo": {"pos": (0, -40), "r": 15, "boss": "boss_agitator_lord", "floor": (0.42, 0.35, 0.32), "pool": (1.0, 0.55, 0.22), "pool_r": 0.09,
                     "decor": [("tent", 3, (3.0, 2.2, 3.0), (0.6, 0.2, 0.16)), ("barrel", 4, (1.5, 1.2, 1.5), (0.74, 0.24, 0.2))]},
        },
        "edges": [("chegada", "lamacal"), ("lamacal", "forja"), ("forja", "tambores"), ("tambores", "selo")],
    },
}
# Salão dos Matadores (Monte Kharzun, Ato II 42-44): boca num paredão a noroeste. Três salões em linha (vestíbulo,
# galeria de treino, salão do Mestre) + a cripta de venenos de lado (plano Kharzun 2.2). Aqui o grupo aprende a proteger
# quem cura: Assassinos em furtividade no vestíbulo, Matadores (cada um com 2 Assassinos) e Arcos de Fogo na galeria.
# Cada salão tem a sua cor: vestíbulo roxo-noite, galeria de palha e madeira, cripta verde-veneno, arena vinho do Mestre.
# O acabamento (bonecos de treino, alvos, caldeirões, panos dos Matadores) vem de act2_dress.slayers.
SLAYER_NIGHT = (0.3, 0.2, 0.4)
SLAYER_DECOR = [("crate", 3, (1.0, 1.0, 1.0), None), ("barrel", 3, (0.8, 1.0, 0.8), None), ("pillar", 4, (0.6, 2.6, 0.6), (0.3, 0.26, 0.34))]
DUNGEONS["dg_slayers"] = {
    "zone": "field_kharzun", "gate": (-76.0, -72.0), "face": 43.0, "name": "Salão dos Matadores", "seed": 31,
    "rock": (0.24, 0.22, 0.27), "floor": (0.34, 0.3, 0.36), "glow": (0.7, 0.35, 0.9),
    "layout": {
        "rooms": {
            # `mob_off`: os Assassinos do vestíbulo nascem 7 m para dentro (fora do alcance de quem acabou de chegar)
            "vestibulo": {"pos": (0, 22), "r": 11, "mobs": [("goblin_assassin", 4)], "mob_off": (0.0, -7.0), "floor": (0.3, 0.26, 0.38), "decor": SLAYER_DECOR},
            "galeria": {"pos": (-12, -8), "r": 12, "mobs": [("orc_fire_archer", 1), ("goblin_slayer", 2)], "floor": (0.5, 0.42, 0.3),
                        "decor": SLAYER_DECOR[:2]},
            "venenos": {"pos": (24, -12), "r": 9, "mobs": [("goblin_assassin", 3)], "floor": (0.26, 0.4, 0.3), "pool": (0.55, 0.95, 0.4),
                        "decor": [("cauldron", 3, (1.1, 1.0, 1.1), (0.3, 0.3, 0.32)), ("barrel", 3, (0.8, 1.0, 0.8), None)]},
            "mestre": {"pos": (4, -40), "r": 15, "boss": "boss_shazka", "floor": (0.38, 0.22, 0.36),
                       "decor": [("tent", 2, (3.0, 2.2, 3.0), SLAYER_NIGHT)]},
        },
        "edges": [("chegada", "vestibulo"), ("vestibulo", "galeria"), ("galeria", "venenos"), ("galeria", "mestre")],
        # bando do corredor por ligação (sem isto: o 1º bicho de um dos salões das pontas): a porta do Mestre é dos Assassinos
        "packs": {"galeria>mestre": ("goblin_assassin", 3)},
    },
}
# Covil do Dragonete (Bastião da Aurora, chefe opcional do 30): gruta vulcânica pequena, só a luta. Um túnel curto e o
# covil redondo com o ninho no centro (act2_dress.dragon_lair); NENHUM bicho comum. A boca fica encostada no rochedo a
# leste da cidade, virada para o largo do altar onde a estrada "dragao" acaba (build_field_ruins.DRAGON; quem sai aparece
# no centro do largo) e 20 graus para o lado da câmera do jogo (uma boca virada de frente para a estrada ficava de costas
# para a câmera). O Dragonete volta em 2 min (`respawn`) e o salão não tem a estátua dos outros chefes (`statue`): o
# marco é o ninho.
DUNGEONS["dg_covil_dragao"] = {
    "zone": "field_ruins", "gate": (81.9, 48.4), "face": 160.0, "name": "Covil do Dragonete", "seed": 37,
    "rock": (0.2, 0.18, 0.2), "floor": (0.44, 0.35, 0.3), "glow": (1.0, 0.5, 0.2),
    "layout": {
        "rooms": {
            "tunel": {"pos": (-8, 18), "r": 6, "floor": (0.4, 0.32, 0.29)},
            "covil": {"pos": (4, -10), "r": 14, "boss": "dragonling", "respawn": 120.0, "statue": False, "floor": (0.48, 0.38, 0.31)},
        },
        "edges": [("chegada", "tunel"), ("tunel", "covil")],
    },
}
# ---------------------------------------------------------------------------------------------------------------
# Ato III parte 1 (GDD ato3-excesso-45-50 §2.2, §4): as masmorras de Lumeria e o Coração do Jardim. As portas ficam em
# peças próprias das zonas (Lagar, Ópera, Conservatório, Porta do Coração): aqui só `return` (a frente da porta na zona).
# O acabamento vem de act3_dress (um por masmorra); os pontos das mecânicas dos chefes saem em data["boss_hint"].
# Ids de trabalho dos chefes (WP8): boss_varo, boss_countess, boss_ressoa, boss_sylvare_echo.
# ---------------------------------------------------------------------------------------------------------------
# Adegas do Banquete (Vinhas do Perfume, 46-47): tonéis -> lagar -> salão do banquete do Varo; a despensa fica de lado.
# Pedra escura e úmida, poças de vinho FOSCAS (`pool_glow` False). O salão do Varo (20 m de raio) fica livre no miolo:
# as mesas do banquete encostam na parede (act3_dress.cellars).
DUNGEONS["dg_cellars"] = {
    "zone": "field_perfume", "return": (10.0, -70.0), "name": "Adegas do Banquete", "seed": 41,
    "rock": (0.3, 0.27, 0.31), "floor": (0.44, 0.4, 0.42), "glow": (0.9, 0.74, 0.5),
    "layout": {
        "rooms": {
            "toneis": {"pos": (0, 20), "r": 12, "mobs": [("masked_reveler", 4), ("living_censer", 2)], "mob_off": (0.0, -7.0), "floor": (0.43, 0.38, 0.37)},
            "despensa": {"pos": (30, 8), "r": 8, "mobs": [("veil_dancer", 3)], "floor": (0.47, 0.43, 0.38)},
            "lagar": {"pos": (-26, -8), "r": 11, "mobs": [("veil_dancer", 3), ("living_censer", 1)], "mob_off": (5.0, 5.0), "floor": (0.41, 0.36, 0.41),
                      "pool": (0.36, 0.22, 0.31), "pool_r": 0.3, "pool_glow": False},
            "banquete": {"pos": (6, -36), "r": 16, "boss": "boss_varo", "statue": False, "floor": (0.5, 0.43, 0.41)},
        },
        "edges": [("chegada", "toneis"), ("toneis", "despensa"), ("toneis", "lagar"), ("lagar", "banquete")],
        "packs": {"toneis>despensa": ("veil_dancer", 2), "toneis>lagar": ("masked_reveler", 2), "lagar>banquete": ("ceremony_master", 1)},
        # `mob_off` do lagar: a prensa de fuso ocupa o centro do salão (act3_dress.cellars)
    },
}
# Galeria dos Espelhos (Palácio de Lumeria, 48-49): cruz. Foyer -> galeria longa (o eixo norte-sul) -> Salão Espelhado da
# Condessa; camarins a oeste e o ateliê das molduras a leste. Piso xadrez em tons do próprio chão. O Salão (20 m de raio)
# não tem pilar nem estátua: a única cobertura são os 3 Espelhos de Pé que a Condessa ergue (lacaios `standing_mirror`).
DUNGEONS["dg_mirrors"] = {
    "zone": "city_lumeria", "return": (62.4, -4.0), "name": "Galeria dos Espelhos", "seed": 43,
    "rock": (0.6, 0.53, 0.58), "floor": (0.6, 0.57, 0.59), "glow": (0.8, 0.86, 0.98),
    "layout": {
        "rooms": {
            "foyer": {"pos": (0, 22), "r": 11, "mobs": [("vain_reflection", 3)], "mob_off": (0.0, -6.0), "floor": (0.63, 0.59, 0.6)},
            "galeria": {"pos": (0, -6), "r": 10, "mobs": [("vain_reflection", 2), ("seductress", 2)], "floor": (0.6, 0.58, 0.62)},
            "camarins": {"pos": (-30, -6), "r": 9, "mobs": [("seductress", 3), ("flayer", 1)], "floor": (0.64, 0.57, 0.58)},
            "atelie": {"pos": (30, -6), "r": 9, "mobs": [("veil_singer", 2), ("first_dancer", 1)], "floor": (0.62, 0.6, 0.55)},
            "salao": {"pos": (0, -36), "r": 16, "boss": "boss_countess", "statue": False, "pillars": False, "floor": (0.58, 0.58, 0.63)},
        },
        "edges": [("chegada", "foyer"), ("foyer", "galeria"), ("galeria", "camarins"), ("galeria", "atelie"), ("galeria", "salao")],
        # o corredor da Condessa é curto: sem bando na porta dela (None)
        "packs": {"foyer>galeria": ("vain_reflection", 2), "galeria>camarins": ("seductress", 2), "galeria>atelie": ("veil_singer", 2), "galeria>salao": None},
    },
}
# Conservatório do Coro Ferido (Avenida do Cortejo, 48-49; opcional, onda 4): três salões em anel (átrio e duas alas) que
# se fecham na sala de concerto da Mestra Ressoa. Bancadas em semicírculo, tubos de órgão de ouro velho.
DUNGEONS["dg_conservatory"] = {
    "zone": "field_parade", "return": (70.5, -10.0), "name": "Conservatório do Coro Ferido", "seed": 47,
    "rock": (0.46, 0.42, 0.56), "floor": (0.56, 0.54, 0.6), "glow": (0.72, 0.9, 1.0),
    "layout": {
        "rooms": {
            "atrio": {"pos": (0, 20), "r": 11, "mobs": [("chorister", 4)], "mob_off": (0.0, -6.0), "floor": (0.58, 0.55, 0.6)},
            "ala_oeste": {"pos": (-30, -4), "r": 10, "mobs": [("chorister", 3), ("vain_reflection", 2)], "floor": (0.55, 0.52, 0.62)},
            "ala_leste": {"pos": (30, -4), "r": 10, "mobs": [("chorister", 3), ("first_dancer", 1)], "floor": (0.6, 0.56, 0.56)},
            "concerto": {"pos": (0, -36), "r": 16, "boss": "boss_ressoa", "statue": False, "pillars": False, "floor": (0.57, 0.56, 0.64)},
        },
        "edges": [("chegada", "atrio"), ("atrio", "ala_oeste"), ("atrio", "ala_leste"), ("ala_oeste", "concerto"), ("ala_leste", "concerto")],
        "packs": {"atrio>ala_oeste": ("chorister", 2), "atrio>ala_leste": ("chorister", 2), "ala_oeste>concerto": ("choir_maestro", 1), "ala_leste>concerto": None},
    },
}
# O Coração do Jardim (raide, 50; a Porta do Coração do rift_garden, L4): um limiar e a arena redonda de 40 m do Eco de
# Amarante. Piso de espelho fosco, borda de pétalas, 4 pedestais dos Sentidos (lacaios `sense_*`: pontos em boss_hint).
DUNGEONS["rift_heart"] = {
    "zone": "rift_garden", "return": (74.0, -47.0), "name": "O Coração do Jardim", "seed": 53,
    "rock": (0.76, 0.6, 0.68), "floor": (0.63, 0.66, 0.72), "glow": (0.96, 0.9, 0.98),
    "layout": {
        "rooms": {
            "limiar": {"pos": (0, 24), "r": 7, "floor": (0.66, 0.66, 0.7)},
            "coracao": {"pos": (0, -14), "r": 16, "boss": "boss_sylvare_echo", "statue": False, "pillars": False, "floor": (0.63, 0.66, 0.72)},
            # ala 3 da raide R1 (raid_r1.heart_w3; decisão do usuário 2026-12-10: o mapa de sempre + a Estufa). O limiar, o
            # gargalo e a arena do Eco NÃO mudam (mesmos pontos, mesmo acabamento, mesmo sorteio). A chegada passa a ser a
            # `entrada` (nordeste): 2 salões de bando -> Estufa da Vessaline (oeste) -> a `chegada` de sempre (0, 44) -> limiar
            # -> Eco. As ligações novas vão DEPOIS das duas de sempre (a curva de cada corredor sai do índice).
            "entrada": {"pos": (52.8, 33.6), "r": 7.2, "floor": (0.66, 0.66, 0.7)},
            "a1": {"pos": (25.6, 57.6), "r": 8.0, "floor": (0.66, 0.64, 0.68)},
            "a2": {"pos": (-9.6, 65.6), "r": 8.0, "floor": (0.64, 0.66, 0.7)},
            "estufa": {"pos": (-44.8, 37.6), "r": 16, "boss": "boss_vessaline", "respawn": 99999.0, "statue": False, "pillars": False,
                       "floor": (0.6, 0.67, 0.64)},
        },
        "edges": [("chegada", "limiar"), ("limiar", "coracao"), ("entrada", "a1"), ("a1", "a2"), ("a2", "estufa"), ("estufa", "chegada")],
    },
    # mapa maior (cabem a Estufa e os bandos; a borda fica longe, fora da câmera). `arrive`/`exit` = chegada e saída na
    # `entrada`; `more_exits` = a saída de sempre (0, 50) continua atrás da chegada antiga, para quem acabou o Eco.
    "size": 260.0, "rim_r": 112.0, "arrive": (66.75, 41.3), "exit": (70.5, 38.0), "more_exits": [("_eco", (0.0, 50.0))],
}
# Viveiro de Seiva (Brejo das Teias, GDD brejo-das-teias 3.8-3.9; mini-masmorra 17-19): berçário élfico de mudas da
# Árvore-Mãe sob a raiz. Raízes Encharcadas -> Estufa das Mudas (de lado) e -> Sala dos Tanques (3 Tanques de Seiva
# parados nos pousos: spawners e data["boss_hint"]["tanks"] saem de viveiro_dress) -> O Berço da Muda-Mãe (miolo livre,
# sem estátua nem pilar). `arch: "root"` = a boca na zona leva o arco de raízes élfico com o veio de seiva.
# Entrada RESERVADA de outro mapa (`reserved`: True): o places.dungeon() põe só a boca, fecha-a com um colisor e grava a
# passagem em data["future_portals"]; o build_dungeons pula a entrada.
DUNGEONS["dg_viveiro"] = {
    "zone": "field_marsh", "gate": (78.0, 2.0), "face": 190.0, "name": "Viveiro de Seiva", "seed": 31, "level": 17, "arch": "root",
    "rock": (0.4, 0.32, 0.22), "floor": (0.5, 0.44, 0.3), "glow": (0.95, 0.75, 0.3), "top": (0.27, 0.3, 0.2),      # alto das paredes: musgo escuro (o chão claro lê-se de cima)
    "layout": {
        "rooms": {
            "raizes": {"pos": (0, 20), "r": 11, "mobs": [("sap_sprout", 4), ("sap_spider", 1)], "mob_off": (0.0, -6.0), "floor": (0.36, 0.32, 0.25)},
            "estufa": {"pos": (-30, 6), "r": 10, "mobs": [("elf_tender", 2), ("sap_sprout", 2)], "floor": (0.38, 0.52, 0.3)},
            "tanques": {"pos": (26, -8), "r": 12, "floor": (0.44, 0.53, 0.53)},
            "berco": {"pos": (-6, -36), "r": 16, "boss": "boss_sap_mother", "statue": False, "pillars": False, "floor": (0.63, 0.5, 0.27)},
        },
        "edges": [("chegada", "raizes"), ("raizes", "estufa"), ("raizes", "tanques"), ("tanques", "berco")],
        "packs": {"raizes>estufa": ("sap_spider", 2), "raizes>tanques": ("sap_sprout", 2), "tanques>berco": ("elf_tender", 1)},
    },
}
# Arquivo de Vel'Thar (Campo dos Juramentos, GDD arquivo-de-velthar; mini-masmorra 27-29 do WP8): debaixo do zigurate do
# Campo (leste, boca para oeste). Degraus do Zigurate -> Salão dos Registros (de lado; colheita da página de Vorhag) e ->
# Sala de Leitura (3 atris com Livros de Nomes parados: spawners e data["boss_hint"]["ledgers"] saem de archive_dress) ->
# A Mesa do Escrivão (miolo livre, sem estátua nem pilar; anel dos livros r 7 e 4 pontos de estante em boss_hint).
# `arch: "ziggurat"` = o morro vira um zigurate de 3 degraus de pedra clara (<= 8 m) com a porta de pedra (`_ziggurat`).
DUNGEONS["dg_archive"] = {
    "zone": "field_oaths", "gate": (84.0, 6.0), "face": 180.0, "name": "Arquivo de Vel'Thar", "seed": 37, "level": 27,
    "arch": "ziggurat", "rock": (0.7, 0.66, 0.56), "floor": (0.56, 0.52, 0.44), "glow": (0.86, 0.7, 0.42),
    "top": (0.42, 0.38, 0.32),        # alto das paredes: pedra de reboco escura (o chão claro lê-se de cima)
    "open_late": True,                # a passagem abre só no z.finish: o acabamento do Campo foi sorteado com a porta fechada
    "layout": {
        "rooms": {
            "degraus": {"pos": (0, 20), "r": 11, "mobs": [("archive_warden", 2), ("archive_copyist", 2)], "mob_off": (0.0, -6.0), "floor": (0.55, 0.5, 0.42)},
            "registros": {"pos": (30, 6), "r": 10, "mobs": [("ink_wraith", 3), ("archive_copyist", 1)], "floor": (0.5, 0.46, 0.4)},
            "leitura": {"pos": (-26, -8), "r": 12, "mobs": [("archive_copyist", 2)], "floor": (0.58, 0.53, 0.44)},
            "mesa": {"pos": (4, -36), "r": 16, "boss": "boss_azhar_scribe", "statue": False, "pillars": False, "floor": (0.6, 0.55, 0.46)},
        },
        "edges": [("chegada", "degraus"), ("degraus", "registros"), ("degraus", "leitura"), ("leitura", "mesa")],
        "packs": {"degraus>registros": ("ink_wraith", 2), "degraus>leitura": ("archive_copyist", 2), "leitura>mesa": ("archive_warden", 1)},
    },
}
# ---------------------------------------------------------------------------------------------------------------
# Ato IV, "O Enxame Vivo" (GDD ato4-enxame-50-55 §2.2, §4.1, §7.1): as duas masmorras dos campos e a raide do Ninho. As
# bocas ficam em peças próprias das zonas (Celeiro Inchado, Recife de Quitina, Porta do Coração): aqui só `return` (a
# frente da boca na zona = o "arrive" do future_portal dela). Acabamento em hive_dress (um por masmorra); pontos das
# mecânicas em data["boss_hint"], salões com biomassa (`creep`: True) e nós em data["creep_hint"].
# Ids de trabalho dos chefes (WP8): boss_brood_queen, boss_grand_valve, boss_choir_heart. Poças: tinta FOSCA (`pool_glow`
# False) em tom do próprio chão; o ácido que colide é lago `agua_acida` (hive_dress.acid).
# ---------------------------------------------------------------------------------------------------------------
# Túneis da Ninhada (Campos Vivos, 51-52): 3 salões + 1 lateral. Túnel de raiz -> viveiro de ovos (biomassa) -> câmara
# da Rainha-Ninhada (20 m de raio, miolo livre; vira biomassa na F2); o porão do Celeiro Inchado fica de lado.
DUNGEONS["dg_brood"] = {
    "zone": "field_living", "return": (-6.0, -74.0), "name": "Túneis da Ninhada", "seed": 59, "level": 51,
    "rock": (0.33, 0.29, 0.23), "floor": (0.47, 0.42, 0.33), "glow": (0.94, 0.74, 0.36), "top": (0.27, 0.27, 0.19),
    "layout": {
        "rooms": {
            "tunel": {"pos": (0, 20), "r": 11, "mobs": [("gnawer_b1", 6)], "mob_off": (0.0, -6.0), "floor": (0.45, 0.4, 0.32)},
            "porao": {"pos": (30, 6), "r": 8, "mobs": [("taken_ox_b2", 2), ("carapace_b1", 1)], "floor": (0.5, 0.44, 0.33)},
            "viveiro": {"pos": (-26, -8), "r": 12, "mobs": [("leaper_b2", 3), ("gnawer_b2", 3)], "mob_off": (4.0, 3.0), "floor": (0.46, 0.45, 0.33),
                        "pool": (0.36, 0.37, 0.26), "pool_r": 0.2, "pool_glow": False, "creep": True},
            "camara": {"pos": (6, -36), "r": 16, "boss": "boss_brood_queen", "statue": False, "pillars": False, "floor": (0.5, 0.47, 0.36), "creep": True},
        },
        "edges": [("chegada", "tunel"), ("tunel", "porao"), ("tunel", "viveiro"), ("viveiro", "camara")],
        "packs": {"tunel>porao": ("carapace_b1", 1), "tunel>viveiro": ("gnawer_b2", 3), "viveiro>camara": ("synapse_b2", 1)},
    },
}
# Câmaras de Digestão (Mata de Esporos, 53-54): em CADEIA. Estômago (poças de ácido) -> válvula 1 -> válvula 2 (as duas
# com biomassa: o nó de cada uma segura a válvula da saída, data["valve_hint"]) -> a cisterna da Válvula-Mor (20 m de
# raio: o poço do centro é o chefe, 4 ilhas de válvula por maré). Chão em tons de oliva e osso. A cadeia faz um "C"
# (estômago ao sul, válvulas a oeste, cisterna ao norte): em cada câmara de válvula a entrada e a saída ficam a > 100 graus
# uma da outra. Com as duas do mesmo lado os corredores se fundiam antes do salão e a válvula não fechava nada.
DUNGEONS["dg_digest"] = {
    "zone": "field_spore", "return": (41.91, -68.83), "name": "Câmaras de Digestão", "seed": 61, "level": 53,
    "rock": (0.4, 0.41, 0.3), "floor": (0.57, 0.57, 0.45), "glow": (0.94, 0.74, 0.36), "top": (0.3, 0.32, 0.22),
    "layout": {
        "rooms": {
            "estomago": {"pos": (0, 20), "r": 12, "mobs": [("gnawer_b2", 5), ("sporecaster_b2", 2)], "mob_off": (0.0, -6.0), "floor": (0.58, 0.56, 0.45)},
            "valvula_1": {"pos": (-30, 8), "r": 9, "mobs": [("carapace_b2", 2), ("leaper_b2", 3)], "floor": (0.54, 0.56, 0.43), "creep": True},
            "valvula_2": {"pos": (-28, -24), "r": 9, "mobs": [("sporecaster_b2", 3), ("carapace_b2", 1)], "floor": (0.56, 0.54, 0.42), "creep": True},
            "cisterna": {"pos": (6, -36), "r": 16, "boss": "boss_grand_valve", "statue": False, "pillars": False, "floor": (0.6, 0.6, 0.48),
                         "pool": (0.36, 0.38, 0.25), "pool_r": 0.14, "pool_glow": False},
        },
        "edges": [("chegada", "estomago"), ("estomago", "valvula_1"), ("valvula_1", "valvula_2"), ("valvula_2", "cisterna")],
        "packs": {"estomago>valvula_1": ("gnawer_b2", 3), "valvula_1>valvula_2": ("synapse_link", 1), "valvula_2>cisterna": None},
    },
}
# O Coração do Coro (raide, 55; a Porta do Coração do hive_core, S4): um limiar e a arena redonda de 40 m. Piso de
# quitina fosca; 4 pedestais-sinapse (pontos em boss_hint); a biomassa liga/desliga por metade (Maré Viva, D10).
DUNGEONS["hive_heart"] = {
    "zone": "hive_core", "return": (70.0, -44.0), "name": "O Coração do Coro", "seed": 67, "level": 55,
    "rock": (0.42, 0.44, 0.34), "floor": (0.6, 0.62, 0.51), "glow": (0.94, 0.74, 0.36), "top": (0.3, 0.32, 0.23),
    "layout": {
        "rooms": {
            "limiar": {"pos": (0, 24), "r": 7, "floor": (0.58, 0.59, 0.49)},
            "coracao": {"pos": (0, -14), "r": 16, "boss": "boss_choir_heart", "statue": False, "pillars": False, "floor": (0.6, 0.62, 0.51), "creep": True},
            # M6 (R2, ala 3): entrada nova + 2 salões de bando + a Câmara da Crisálida; acabamento em raid_m6.hive_w3
            "entrada": {"pos": (52.8, 33.6), "r": 7.2, "floor": (0.58, 0.59, 0.49)},
            "a1": {"pos": (25.6, 57.6), "r": 8, "floor": (0.58, 0.59, 0.49)},
            "a2": {"pos": (-9.6, 65.6), "r": 8, "floor": (0.58, 0.59, 0.49)},
            "crisalida": {"pos": (-44.8, 37.6), "r": 16, "boss": "boss_r2_chrysalis", "respawn": 99999, "statue": False, "pillars": False, "floor": (0.6, 0.62, 0.51)},
        },
        "edges": [("chegada", "limiar"), ("limiar", "coracao"), ("entrada", "a1"), ("a1", "a2"), ("a2", "crisalida"), ("crisalida", "chegada")],
    },
    "size": 260.0, "rim_r": 112.0, "arrive": (66.75, 41.3), "exit": (70.5, 38.0), "more_exits": [("_coro", (0.0, 50.0))],
}
# ---------------------------------------------------------------------------------------------------------------
# Ato V, "O Tributo" (GDD ato5-tributo-55-60 §2.2, §3.3, §4.1, §7.2). Acabamento em throne_dress.DRESS; `altar: True` =
# salão marcado (o Altar do Tributo e a guarda nascem no acabamento; data["altar_hints"]). Ids de monstro do WP3
# (grau fixo: masmorra não troca por estágio); ids de chefe de trabalho (WP8).
# Arena dos Mil Juramentos (Campos de Cinza, 56-57): 3 salões + 1 lateral. Celas -> arquibancada (altar) -> a arena do
# Lanista (20 m de raio: cabe o anel de 6 m do Desafio em qualquer ponto); o arsenal dos gladiadores fica de lado.
DUNGEONS["dg_arena"] = {
    "zone": "field_ash", "return": (-38.1, -51.08), "name": "Arena dos Mil Juramentos", "seed": 71, "level": 56,
    "rock": (0.36, 0.33, 0.3), "floor": (0.5, 0.45, 0.38), "glow": (1.0, 0.56, 0.2), "top": (0.29, 0.27, 0.25),
    "layout": {
        "rooms": {
            "celas": {"pos": (0, 20), "r": 11, "mobs": [("votive_blade_g1", 6)], "mob_off": (0.0, -6.0), "floor": (0.48, 0.44, 0.38)},
            "arsenal": {"pos": (30, 6), "r": 8, "mobs": [("votive_headsman_g1", 1), ("votive_blade_g1", 2)], "floor": (0.47, 0.44, 0.4)},
            "arquibancada": {"pos": (-26, -8), "r": 12, "mobs": [("rubro_brute_g1", 1), ("votive_blade_g1", 4)], "mob_off": (4.0, 3.0),
                             "floor": (0.5, 0.46, 0.4), "altar": True},
            "arena": {"pos": (6, -36), "r": 16, "boss": "boss_lanista", "statue": False, "pillars": False, "floor": (0.53, 0.47, 0.39)},
        },
        "edges": [("chegada", "celas"), ("celas", "arsenal"), ("celas", "arquibancada"), ("arquibancada", "arena")],
        "packs": {"celas>arsenal": ("votive_blade_g1", 2), "celas>arquibancada": ("rubro_brute_g1", 1), "arquibancada>arena": ("votive_headsman_g1", 1)},
    },
}
# Fundição de Almas (Forjas de Bronze, 58-59): em CADEIA. Fornalhas (poço de escória fria, fosco) -> moldes (altar) -> o
# cadinho da Fundidora (20 m de raio: 4 bigornas seguras por maré, dois jogos; poças de escória na parede). Em "moldes" a
# entrada e a saída ficam a ~80 graus uma da outra, com 23 m de rocha entre as bocas (não se fundem).
DUNGEONS["dg_foundry"] = {
    "zone": "field_forge", "return": (-40.0, -65.6), "name": "Fundição de Almas", "seed": 73, "level": 58,
    "rock": (0.3, 0.29, 0.31), "floor": (0.43, 0.41, 0.42), "glow": (1.0, 0.62, 0.26), "top": (0.24, 0.23, 0.25),
    "layout": {
        "rooms": {
            "fornalhas": {"pos": (0, 20), "r": 13, "mobs": [("votive_molten_g2", 5), ("votive_blade_g2", 3)], "mob_off": (0.0, -6.0),
                          "floor": (0.42, 0.4, 0.41), "pool": (0.27, 0.24, 0.24), "pool_r": 0.16, "pool_glow": False},
            "moldes": {"pos": (-30, -6), "r": 12, "mobs": [("votive_headsman_g2", 1), ("votive_molten_g2", 3)], "mob_off": (3.0, 2.0),
                       "floor": (0.45, 0.43, 0.42), "altar": True},
            "cadinho": {"pos": (6, -36), "r": 16, "boss": "boss_founder", "statue": False, "pillars": False, "floor": (0.46, 0.44, 0.44)},
        },
        "edges": [("chegada", "fornalhas"), ("fornalhas", "moldes"), ("moldes", "cadinho")],
        "packs": {"fornalhas>moldes": ("rubro_brute_g2", 1), "moldes>cadinho": ("votive_molten_g2", 2)},
    },
}
# O Trono Rubro (raide, 60; a Porta do Trono da throne_citadel, S4 = hx5_champion): um limiar e a arena redonda de 40 m.
# Piso de bronze em tons próprios; o chefe é o Trono, no centro; a biomassa da F3 liga/desliga por metade (creep_hint).
DUNGEONS["throne_heart"] = {
    "zone": "throne_citadel", "return": (66.0, -47.0), "name": "O Trono Rubro", "seed": 79, "level": 60,
    "rock": (0.34, 0.31, 0.3), "floor": (0.5, 0.43, 0.33), "glow": (1.0, 0.56, 0.2), "top": (0.27, 0.25, 0.24),
    "layout": {
        "rooms": {
            "limiar": {"pos": (0, 24), "r": 7, "floor": (0.48, 0.42, 0.34)},
            "trono": {"pos": (0, -14), "r": 16, "boss": "boss_red_throne", "statue": False, "pillars": False, "floor": (0.5, 0.43, 0.33), "creep": True},
            # M6 (R3, ala 3): entrada nova + 2 salões de bando + o Salão das Oferendas (o espelho do R2); raid_m6.throne_w3
            "entrada": {"pos": (-52.8, 33.6), "r": 7.2, "floor": (0.48, 0.42, 0.34)},
            "a1": {"pos": (-25.6, 57.6), "r": 8, "floor": (0.48, 0.42, 0.34)},
            "a2": {"pos": (9.6, 65.6), "r": 8, "floor": (0.48, 0.42, 0.34)},
            "oferendas": {"pos": (44.8, 37.6), "r": 16, "boss": "boss_r3_herald", "respawn": 99999, "statue": False, "pillars": False, "floor": (0.5, 0.43, 0.33)},
        },
        "edges": [("chegada", "limiar"), ("limiar", "trono"), ("entrada", "a1"), ("a1", "a2"), ("a2", "oferendas"), ("oferendas", "chegada")],
    },
    "size": 260.0, "rim_r": 112.0, "arrive": (-66.75, 41.3), "exit": (-70.5, 38.0), "more_exits": [("_trono", (0.0, 50.0))],
}
DUNGEON_ARRIVE = (0.0, 44.0)   # chegada dentro de toda dungeon; a saída fica em DUNGEON_EXIT
DUNGEON_EXIT = (0.0, 50.0)


def direction(deg):
    a = math.radians(deg)
    return Vector((math.cos(a), math.sin(a)))


def gate_return(d):
    """Onde o jogador aparece na zona ao sair da dungeon: na frente da boca."""
    if "return" in d:
        return d["return"]
    p = Vector(d["gate"]) + direction(d["face"]) * (7.0 if d.get("style") == "tree" else GATE_R + 5.0)
    return (round(p.x, 1), round(p.y, 1))


def _rot(d):
    return along(-d.y, d.x)        # eixo X do prop na tangente: a frente olha para `d`


def _facing(d):
    return round(math.degrees(math.atan2(d.x, d.y)), 1)


def _ground(s, name, c, r, color):
    disc(s.coll, s.P + "chao_" + name, c, r, 0.006, mat("patch_" + name, color), 28, 0.1, len(name))
    s.data["roads"].append({"kind": "street", "w": 0, "pts": [[c[0], c[1]]], "r": r})


def _nearest_road(s, p):
    return min((q for k, poly in s.road_polys.items() if not k.startswith("trilha_") for q in poly), key=lambda q: (q - p).length)


def _trail(s, name, c, end):
    """Trilha estreita da estrada mais próxima até `end`, curva; kind "trail" não vira ponte na sim.
    Desvia das áreas de `s.avoid` (lago, fazenda, castelo, morros): o meio da curva sai por fora da área; se ainda
    pegar alguma, tenta outros pontos de saída nas estradas (do mais perto ao mais longe)."""
    end = Vector(end)
    avoid = [(Vector(ac), ar) for ac, ar in getattr(s, "avoid", [])]
    starts = sorted((q for k, poly in s.road_polys.items() if not k.startswith("trilha_") for q in poly), key=lambda q: (q - end).length)

    def route(start):
        span = end - start
        mid = start + span * 0.5 + Vector((-span.y, span.x)).normalized() * span.length * 0.14 * (1 if len(name) % 2 else -1)
        for ac, ar in avoid:
            t = max(0.0, min(1.0, (ac - start).dot(span) / max(span.length_squared, 1e-6)))
            near = start + span * t
            if (near - ac).length < ar + TRAIL_W:
                away = near - ac
                if away.length < 0.01:
                    away = Vector((-span.y, span.x))
                mid = ac + away.normalized() * (ar + TRAIL_W + 3.0)
        return catmull([tuple(start), tuple(mid), tuple(end)], 1.6)

    def bad(poly):
        return any((p - ac).length < ar + TRAIL_W * 0.5 for ac, ar in avoid for p in poly)

    poly = route(starts[0])
    for q in starts[:400:6]:
        cand = route(q)
        if not bad(cand) and (q - end).length < (starts[0] - end).length * 2.5 + 12.0:
            poly = cand
            break
    # `s.trail_ok` = trilhas conferidas à mão que a zona dispensa do aviso (a rota não muda: `bad` continua igual)
    if bad(poly) and name not in getattr(s, "trail_ok", ()):
        print("PLACE_CONFLICT trilha de %s entra em área sólida" % name)
    for river in s.rivers:
        if any(poly_dist(p, river) < s.river_w * 0.5 for p in poly):
            print("PLACE_CONFLICT trilha de %s entra no rio" % name)
    s.road_polys["trilha_" + name] = poly
    # a fita fica abaixo da estrada (que cobre a junção: no mesmo plano a ponta reta brigava em cima dela) e cada ponta
    # ganha um borrão arredondado; `disc` tem Random próprio (o sorteio da zona não muda). Cor: `s.trail_color` da zona.
    m = mat("patch_trilha", getattr(s, "trail_color", TRAIL_COL))
    ribbon(s.coll, s.P + "estrada_trilha_" + name, poly, TRAIL_W, TRAIL_Y, m)
    for k, (tag, q) in enumerate((("ini", poly[0]), ("fim", poly[-1]))):
        disc(s.coll, s.P + "estrada_trilha_%s_%s" % (name, tag), (q.x, q.y), TRAIL_W * (0.62, 0.85)[k], TRAIL_Y - 0.0002, m, 16, 0.16, len(name) + k)
    s.data["roads"].append({"kind": "trail", "w": TRAIL_W, "pts": [[round(p.x, 2), round(p.y, 2)] for p in poly[::2] + [poly[-1]]]})


def _ring(c, r, n, start=0.0, arc=math.tau):
    """Pontos e direções para fora num arco em volta de `c`."""
    for i in range(n):
        a = start + arc * i / n
        d = Vector((math.cos(a), math.sin(a)))
        yield Vector(c) + d * r, d


def cabin(s, p):
    c, d = Vector(p["pos"]), direction(p["face"])
    side = Vector((-d.y, d.x))
    _ground(s, p["id"], p["pos"], 8.0, p.get("ground", (0.56, 0.5, 0.38)))
    s.ob("house", c.x - d.x, c.y - d.y, (6.0, 3.4, 5.0), _rot(d), color=p.get("wall", (0.62, 0.48, 0.34)), roof=p.get("roof", (0.5, 0.36, 0.26)))
    door = c + d * 3.6
    n = c + d * 4.4 + side * 1.4
    s.data["npcs"][p["npc"]] = [round(n.x, 2), round(n.y, 2), _facing(d)]
    for k in (-1, 1):
        q = c + d * 3.0 + side * 3.6 * k
        s.ob("lamp", q.x, q.y, (0.4, 2.6, 0.4))
    # cerca atrás e dos lados; a frente fica aberta
    base = math.atan2(d.y, d.x) + 1.1
    for q, o in _ring(c, 6.8, 7, base, math.tau - 2.2):
        s.ob("fence", q.x, q.y, (2.6, 1.0, 0.3), along(-o.y, o.x), color=(0.5, 0.38, 0.26))
    q = c + d * 1.6 - side * 4.6
    s.ob("crate", q.x, q.y, (1.0, 1.0, 1.0))
    q = c + d * 2.6 - side * 5.2
    s.ob("log", q.x, q.y, (2.4, 0.6, 0.65), _rot(side), color=(0.42, 0.3, 0.2))
    _trail(s, p["id"], c, door + d * 2.0)
    s.block(p["pos"], 9.5)


def camp(s, p):
    c = Vector(p["pos"])
    w = p.get("when")                     # acampamento que some com a conquista (tendas sem colisão, spawner calado)
    _ground(s, p["id"], p["pos"], 11.0, p.get("ground", (0.46, 0.38, 0.3)))
    d = direction(p["face"])
    base = math.atan2(d.y, d.x)
    for q, o in _ring(c, 7.5, p.get("tents", 3), base + 0.9, math.tau - 1.8):
        s.ob("tent", q.x, q.y, (3.0, 2.2, 3.0), _rot(-o), color=p.get("cloth", (0.5, 0.3, 0.26)), when=w)
    for q, o in _ring(c, 9.8, 6, base + 1.2, math.tau - 2.4):
        s.ob("crate", q.x, q.y, (0.9, 0.9, 0.9), when=w)
    s.ob("lamp", c.x, c.y, (0.5, 2.0, 0.5), when=w)
    sp = {"monster_id": p["mob"], "pos": [c.x, c.y], "radius": 7.0, "count": p["count"], "respawn": p.get("respawn", 18.0)}
    if w:
        sp.update(w)
    s.data["spawners"].append(sp)
    _trail(s, p["id"], c, c + d * 8.5)
    s.block(p["pos"], 12.5)


def shrine(s, p):
    c = Vector(p["pos"])
    _ground(s, p["id"], p["pos"], 8.5, p.get("ground", (0.62, 0.62, 0.6)))
    d = (_nearest_road(s, c) - c).normalized()
    _trail(s, p["id"], c, c + d * 4.5)
    # o vão do círculo olha para onde a trilha chega de verdade (ela pode sair de outro ponto da estrada)
    poly = s.road_polys["trilha_" + p["id"]]
    entry = min(poly, key=lambda q: abs((q - c).length - 7.5))
    d = (entry - c).normalized()
    for i, (q, o) in enumerate(_ring(c, 6.4, 8, math.atan2(d.y, d.x) + math.pi / 8)):
        s.ob("pillar", q.x, q.y, (0.9, 2.4 + (i % 3) * 0.7, 0.9), color=(0.72, 0.7, 0.66))
    s.data["npcs"][p["npc"]] = [c.x, c.y, _facing(d)]        # a pedra do centro é o próprio NPC (modelo no maps_catalog)
    s.block(p["pos"], 10.0)


def dungeon(s, p):
    g = DUNGEONS[p["dungeon"]]
    if g.get("style") == "tree":
        return _tree_door(s, p, g)
    c, d = Vector(g["gate"]), direction(g["face"])
    side = Vector((-d.y, d.x))
    name = s.P + "dungeon_" + p["id"]
    rock = mat("rock_" + p["dungeon"], g["rock"])
    _ground(s, p["id"], tuple(c + d * (GATE_R + 3.0)), 5.5, (0.42, 0.38, 0.34))
    reserved = bool(g.get("reserved"))
    late = bool(g.get("open_late")) and not reserved
    arch = g.get("arch", "root" if reserved else "")
    if arch == "ziggurat":
        _ziggurat(s, name, g, c, d, rock)
    else:
        cyl(s.coll, name + "_morro", tuple(c), GATE_R + 1.4, GATE_R * 0.8, 2.6, rock, segs=12, jitter=0.25, seed=3)
        cyl(s.coll, name + "_topo", tuple(c - d), GATE_R * 0.85, GATE_R * 0.35, 3.6, rock, y0=2.6, segs=10, jitter=0.3, seed=5)
    mouth = c + d * (GATE_R + 0.4)
    box(s.coll, name + "_boca", tuple(mouth), (4.0, 1.4, 3.0), _rot(d), mat("dungeon_boca", (0.03, 0.03, 0.05)))
    box(s.coll, name + "_verga", tuple(mouth + d * 0.3), (5.6, 1.2, 0.9), _rot(d), rock, y0=3.0)
    if arch == "ziggurat":
        _sealed_door(s, name, p["dungeon"], g, mouth, d, side, rock, reserved)
    elif arch == "root":
        _root_arch(s, name, p["dungeon"], g, mouth, d, side)
        if not reserved:              # boca aberta: o brilho da passagem por dentro do arco
            box(s.coll, name + "_brilho", tuple(mouth + d * 0.3), (3.2, 0.1, 2.6), _rot(d), mat("glow_" + p["dungeon"], g["glow"]), y0=0.05)
    else:
        box(s.coll, name + "_brilho", tuple(mouth + d * 0.75), (3.2, 0.1, 2.4), _rot(d), mat("glow_" + p["dungeon"], g["glow"]), y0=0.05)
    for k in (-1, 1):
        q = mouth + d * 0.8 + side * 2.6 * k
        s.ob("pillar", q.x, q.y, (0.9, 3.2, 0.9), color=(0.6, 0.58, 0.56))
        q = mouth + d * 3.2 + side * 3.6 * k
        s.ob("lamp", q.x, q.y, (0.4, 2.8, 0.4))
    s.ob("hill", c.x, c.y, ((GATE_R + 0.6) * 2, 5.0, (GATE_R + 0.6) * 2), visible=False)
    portal = c + d * (GATE_R + 1.6)
    if late:                          # entrada que era reservada: até o z.finish a zona vê a boca fechada (o colisor da porta,
        q = mouth + d * 1.0           # sem o raio de 5 m do portal), então o acabamento sorteia igual ao do mapa reservado; no
        door = s.ob("wall", q.x, q.y, (4.5, 3.0, 2.0), _rot(d), visible=False)      # fim sai o colisor e entra o portal
        pd = {"id": "to_" + p["dungeon"], "pos": [round(portal.x, 2), round(portal.y, 2)], "radius": 2.0,
              "target_map": p["dungeon"], "target_pos": list(DUNGEON_ARRIVE), "label": g["name"]}
        s.late = getattr(s, "late", [])
        s.late.append(lambda: (s.data["obstacles"].remove(door), s.data["portals"].append(pd)))
    elif reserved:                    # mapa que ainda não existe: a passagem fica marcada e a boca, fechada
        fp = {"id": "to_" + p["dungeon"], "pos": [round(portal.x, 2), round(portal.y, 2)], "target_map": p["dungeon"],
              "arrive": list(DUNGEON_ARRIVE), "label": g["name"]}
        if "level" in g:
            fp["level"] = g["level"]
        s.data.setdefault("future_portals", []).append(fp)
        q = mouth + d * 1.0
        s.ob("wall", q.x, q.y, (4.5, 3.0, 2.0), _rot(d), visible=False)
    else:
        s.data["portals"].append({"id": "to_" + p["dungeon"], "pos": [round(portal.x, 2), round(portal.y, 2)], "radius": 2.0,
                                  "target_map": p["dungeon"], "target_pos": list(DUNGEON_ARRIVE), "label": g["name"]})
    _trail(s, p["id"], c, c + d * (GATE_R + 5.0))
    s.block(tuple(c), GATE_R + 5.0)
    s.block(tuple(c + d * (GATE_R + 3.0)), 6.0)


def _tube(coll, name, pts, r0, r1, material, sides=6):
    """Tubo que afina ao longo de pontos (x, y_up, z) do jogo: raiz, veio."""
    import bmesh
    import bpy
    P = [Vector((q[0], -q[2], q[1])) for q in pts]
    bm = bmesh.new()
    rings = []
    n = len(P)
    for i, q in enumerate(P):
        t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(up).normalized()
        v = t.cross(u).normalized()
        r = r0 + (r1 - r0) * i / (n - 1)
        rings.append([bm.verts.new(q + (u * math.cos(math.tau * k / sides) + v * math.sin(math.tau * k / sides)) * r) for k in range(sides)])
    for i in range(n - 1):
        for k in range(sides):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
    bm.faces.new(rings[-1])
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    me.materials.append(material)
    return o


def _root_arch(s, name, did, g, mouth, d, side):
    """Arco de raízes élfico sobre a boca de uma entrada reservada: duas raízes grossas que sobem dos lados e se cruzam
    no alto, duas mais finas trançadas por fora e o veio de seiva aceso (`glow_<dungeon>`) pela frente de cada uma. O
    brilho fica nas raízes, nunca num disco no chão (a gramática de perigo é dona dos anéis acesos)."""
    bark = mat("bark_" + did, (0.36, 0.26, 0.17))
    bark_l = mat("bark_l_" + did, (0.48, 0.36, 0.24))
    glow = mat("glow_" + did, g["glow"])

    def P(lat, up, fwd):
        q = mouth + side * lat + d * fwd
        return (q.x, up, q.y)

    box(s.coll, name + "_fundo", tuple(mouth - d * 0.35), (4.6, 4.0, 1.2), _rot(d), mat("dungeon_boca", (0.03, 0.03, 0.05)))      # o escuro da boca até o arco

    for k in (-1, 1):
        main = [(3.5 * k, 0.0, 1.5), (3.15 * k, 1.3, 0.9), (2.75 * k, 2.6, 0.6), (1.9 * k, 3.8, 0.5), (0.7 * k, 4.5, 0.5), (-0.9 * k, 4.75, 0.55), (-2.2 * k, 4.3, 0.7)]
        _tube(s.coll, name + "_raiz_%d" % k, [P(*q) for q in main], 0.62, 0.2, bark, 7)
        thin = [(4.4 * k, 0.0, 0.4), (3.7 * k, 1.5, 0.35), (3.3 * k, 3.0, 0.2), (2.4 * k, 4.3, 0.15), (1.0 * k, 5.1, 0.2), (-0.4 * k, 5.3, 0.3)]
        _tube(s.coll, name + "_raiz_fina_%d" % k, [P(*q) for q in thin], 0.34, 0.1, bark_l, 6)
        foot = [(4.6 * k, 0.0, 2.6), (3.9 * k, 0.35, 2.0), (3.4 * k, 0.5, 1.3)]
        _tube(s.coll, name + "_raiz_pe_%d" % k, [P(*q) for q in foot], 0.2, 0.42, bark, 6)
        vein = [(lat, up + 0.02, fwd + 0.5 - 0.02 * i) for i, (lat, up, fwd) in enumerate(main[:6])]
        vein[0] = (vein[0][0], 0.25, vein[0][2])
        _tube(s.coll, name + "_veio_%d" % k, [P(*q) for q in vein], 0.1, 0.05, glow, 4)
    for i, lat in enumerate((-1.1, 0.0, 1.2)):               # gotas de seiva penduradas do alto do arco
        _tube(s.coll, name + "_gota_%d" % i, [P(lat, 4.35, 0.75), P(lat, 3.9 - 0.2 * (i % 2), 0.78), P(lat, 3.55 - 0.2 * (i % 2), 0.8)], 0.05, 0.11, glow, 5)


ZIG_TIERS = [(12.0, 3.2, 0.0), (9.0, 2.4, 0.8), (6.0, 1.8, 1.4)]     # (lado, altura, recuo para trás da boca): 7,4 m + altar 0,6


def _ziggurat(s, name, g, c, d, rock):
    """Zigurate baixo de 3 degraus de pedra clara (<= 8 m) no lugar do morro: cada degrau tem um lábio mais escuro (lê
    de cima como anéis quadrados), escada na frente dos dois degraus de cima e um altar no topo. Sólido pelo degrau de
    baixo (caixa oculta, além da colina redonda do dungeon())."""
    rot = _rot(d)
    lip = mat("rock_zig_labio", tuple(k * 0.8 for k in g["rock"]))
    top = mat("rock_zig_topo", g.get("top", tuple(min(1.0, k * 1.1) for k in g["rock"])))
    y0 = 0.0
    for i, (L, h, back) in enumerate(ZIG_TIERS):
        q = c - d * back
        box(s.coll, name + "_degrau_%d" % i, tuple(q), (L, h - 0.22, L), rot, rock, y0=y0)
        box(s.coll, name + "_labio_%d" % i, tuple(q), (L + 0.35, 0.22, L + 0.35), rot, lip, y0=y0 + h - 0.22)
        box(s.coll, name + "_tampo_%d" % i, tuple(q), (L - 0.3, 0.02, L - 0.3), rot, top, y0=y0 + h)
        y0 += h
    for i in (1, 2):                                          # escada na frente dos degraus de cima
        L, h, back = ZIG_TIERS[i]
        y_base = sum(t[1] for t in ZIG_TIERS[:i])
        for k in range(3):                                    # k = 0 o degrau de fora (baixo), 2 o colado na face
            q = c - d * back + d * (L * 0.5 + 0.25 + 0.5 * (2 - k))
            box(s.coll, name + "_escada_%d_%d" % (i, k), tuple(q), (2.2, h * (k + 1) / 3.0, 0.5), rot, lip, y0=y_base)
    q = c - d * ZIG_TIERS[-1][2]
    box(s.coll, name + "_altar", tuple(q), (2.4, 0.6, 2.4), rot, lip, y0=y0)
    box(s.coll, name + "_altar_tampo", tuple(q), (2.8, 0.14, 2.8), rot, top, y0=y0 + 0.6)
    s.ob("wall", c.x, c.y, (ZIG_TIERS[0][0], 5.0, ZIG_TIERS[0][0]), rot, visible=False)


def _sealed_door(s, name, did, g, mouth, d, side, rock, reserved):
    """Porta do zigurate: batentes de pedra, laje com o selo (cruz e moldura de runas no tom `glow` da dungeon) quando a
    passagem está reservada; aberta, só o brilho por dentro."""
    rot = _rot(d)
    dark = mat("rock_%s_porta" % did, tuple(k * 0.62 for k in g["rock"]))
    for k in (-1, 1):
        box(s.coll, name + "_batente_%d" % k, tuple(mouth + d * 0.55 + side * 2.05 * k), (0.7, 3.0, 0.8), rot, rock)
    if not reserved:
        box(s.coll, name + "_brilho", tuple(mouth + d * 0.75), (3.2, 0.1, 2.4), rot, mat("glow_" + did, g["glow"]), y0=0.05)
        return
    glow = mat("glow_" + did, g["glow"])
    door = mouth + d * 0.72
    box(s.coll, name + "_laje", tuple(door), (3.5, 2.9, 0.3), rot, dark)
    f = door + d * 0.17
    box(s.coll, name + "_selo_v", tuple(f), (0.16, 1.5, 0.06), rot, glow, y0=0.75)
    box(s.coll, name + "_selo_h", tuple(f), (1.5, 0.16, 0.06), rot, glow, y0=1.42)
    for k in (-1, 1):                                         # moldura do selo e runas da verga
        box(s.coll, name + "_selo_lado_%d" % k, tuple(f + side * 0.85 * k), (0.1, 1.7, 0.06), rot, glow, y0=0.65)
        box(s.coll, name + "_selo_aro_%d" % k, tuple(f), (1.8, 0.1, 0.06), rot, glow, y0=1.42 + 0.9 * k)
    for i in range(5):
        box(s.coll, name + "_runa_%d" % i, tuple(mouth + d * 0.95 + side * (i - 2) * 0.95), (0.34, 0.3, 0.06), rot, glow, y0=3.3)


def _tree_door(s, p, g):
    """Porta entalhada no tronco de uma árvore gigante: o tronco já é sólido e o chão em volta já é praça,
    então sem morro, sem trilha e sem colina oculta. Arco escuro com moldura de casca, raízes dos lados,
    arco élfico e lanternas na frente, poça de seiva no chão."""
    c, d = Vector(g["gate"]), direction(g["face"])
    side = Vector((-d.y, d.x))
    name = s.P + "dungeon_" + p["id"]
    bark = mat("bark_" + p["dungeon"], (0.34, 0.24, 0.16))
    bark_l = mat("bark_l_" + p["dungeon"], (0.5, 0.38, 0.26))
    glow = mat("glow_" + p["dungeon"], g["glow"])
    box(s.coll, name + "_boca", tuple(c + d * 0.15), (3.4, 1.2, 4.2), _rot(d), mat("dungeon_boca", (0.03, 0.03, 0.05)))
    for k in (-1, 1):                                        # moldura: duas colunas de casca e raízes que abraçam a porta
        q = c + d * 0.45 + side * 2.15 * k
        cyl(s.coll, name + "_coluna_%d" % k, tuple(q), 0.55, 0.45, 5.2, bark_l, segs=8, jitter=0.12, seed=7 + k)
        for j in range(3):
            r0 = c + side * (2.6 + j * 0.9) * k
            box(s.coll, name + "_raiz_%d_%d" % (k, j), tuple(r0 + d * (1.2 + j * 0.8)), (0.9, 2.6 + j * 0.6, 1.0 - j * 0.15),
                _rot(d) + 0.25 * k, bark, y0=0.0)
    box(s.coll, name + "_verga", tuple(c + d * 0.5), (5.2, 1.0, 0.9), _rot(d), bark_l, y0=4.6)
    for i in range(5):                                       # runas de seiva no arco
        q = c + d * 1.0 + side * (i - 2) * 0.85
        box(s.coll, name + "_runa_%d" % i, tuple(q), (0.32, 0.08, 0.32), _rot(d), glow, y0=4.85)
    disc(s.coll, name + "_seiva", tuple(c + d * 2.4), 2.2, 0.02, glow, 20, 0.15, 3)
    s.ob("elf_arch", (c + d * 2.0).x, (c + d * 2.0).y, (5.6, 4.6, 1.0), math.degrees(_rot(d)), solid=False)
    for k in (-1, 1):
        q = c + d * 3.4 + side * 3.4 * k
        s.ob("elf_lantern", q.x, q.y, (0.6, 2.6, 0.6))
    portal = c + d * 1.8
    s.data["portals"].append({"id": "to_" + p["dungeon"], "pos": [round(portal.x, 2), round(portal.y, 2)], "radius": 2.0,
                              "target_map": p["dungeon"], "target_pos": list(DUNGEON_ARRIVE), "label": g["name"]})


def fort(s, p):
    """Forte élfico (Cidade Élfica): paliçada de casca com torres e um portão virado para a estrada (`face`),
    cabanas encostadas no fundo, lanternas no portão. Spawners: o capitão no centro (chefe com escolta,
    MonsterDef.escort) e os soldados (`guards` = [(monstro, n)]) em volta."""
    c = Vector(p["pos"])
    d = direction(p["face"])
    R = float(p.get("r", 13.0))
    gate = math.atan2(d.y, d.x)
    _ground(s, p["id"], p["pos"], R - 0.6, p.get("ground", (0.5, 0.46, 0.34)))
    s.ring_wall("forte_" + p["id"], tuple(c), R, [gate], gate_half=3.2, height=3.6, thick=1.2, material="bark", stakes=True, towers=4)
    for q, o in _ring(c, R - 4.6, 3, gate + math.pi - 0.9, 1.8):
        s.ob("elf_hut", q.x, q.y, (3.6, 4.4, 3.6), _rot(-o), color=(0.86, 0.86, 0.78), roof=p.get("roof", (0.3, 0.56, 0.5)))
    for k in (-1, 1):
        side = Vector((-d.y, d.x))
        q = c + d * (R - 1.6) + side * 4.2 * k
        s.ob("elf_lantern", q.x, q.y, (0.6, 2.8, 0.6))
    s.data["spawners"].append({"monster_id": p["captain"], "pos": [c.x, c.y], "radius": 2.0, "count": 1, "respawn": p.get("captain_respawn", 180.0)})
    for mob, n in p.get("guards", []):
        s.data["spawners"].append({"monster_id": mob, "pos": [c.x, c.y], "radius": R - 4.0, "count": n, "respawn": 25.0})
    _trail(s, p["id"], c, c + d * (R + 4.0))
    s.block(p["pos"], R + 3.0)


KINDS = {"fort": fort, "cabin": cabin, "camp": camp, "shrine": shrine, "dungeon": dungeon}


def build(s, places):
    s.data.setdefault("places", [])
    for p in places:
        pos = p.get("pos") or DUNGEONS[p["dungeon"]]["gate"]
        for name, poly in s.road_polys.items():
            if not name.startswith("trilha_") and poly_dist(Vector(pos), poly) < 7.0:
                print("PLACE_CONFLICT %s colado na estrada %s" % (p["id"], name))
        for river in s.rivers:
            if poly_dist(Vector(pos), river) < s.river_w * 0.5 + 8.0:
                print("PLACE_CONFLICT %s colado no rio" % p["id"])
        KINDS[p["type"]](s, p)
        rec = {"id": p["id"], "type": p["type"], "pos": [pos[0], pos[1]]}
        if p.get("dungeon") and DUNGEONS[p["dungeon"]].get("style"):
            rec["style"] = DUNGEONS[p["dungeon"]]["style"]      # porta na árvore: fica no centro (teste de distância não vale)
        s.data["places"].append(rec)
