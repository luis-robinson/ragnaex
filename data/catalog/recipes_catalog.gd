class_name RecipesCatalog
extends RefCounted

static func _mk(d: Dictionary) -> RecipeDef:
	var r := RecipeDef.new()
	CatalogUtil.fill(r, d)
	return r

static func _r(result: String, count: int, station: String, lv: int, gold: int, ing: Dictionary) -> Dictionary:
	return {"id": "rec_" + result, "result_item": result, "result_count": count, "station": station, "level_req": lv, "gold_cost": gold, "ingredients": ing}

static func build() -> Array:
	var L := [
		# ---- alquimia ----
		_r("potion_hp_s", 2, "alchemy", 1, 0, {"herb_green": 1, "slime_gel": 1}),
		_r("potion_mp_s", 2, "alchemy", 1, 0, {"herb_blue": 1, "slime_gel": 1}),
		_r("potion_hp_m", 1, "alchemy", 8, 10, {"herb_green": 3, "spider_silk": 1}),
		_r("potion_mp_m", 1, "alchemy", 8, 10, {"herb_blue": 3, "spider_silk": 1}),
		_r("elixir_might", 1, "alchemy", 10, 40, {"boar_tusk": 2, "herb_green": 2, "wolf_pelt": 1}),
		_r("elixir_stone", 1, "alchemy", 14, 40, {"ent_bark": 2, "iron_ore": 1, "herb_blue": 1}),
		# Ato IV (missões do WP10): Semente Limpa (Velho Tomé, hx4_tome_3) e Fumo de Fungo (Micólogo, hx4_myco_2)
		_r("clean_seed_herb", 1, "alchemy", 51, 200, {"herb_green": 4, "living_chitin": 2}),
		_r("fungus_smoke", 2, "alchemy", 52, 150, {"synapse_gland": 1, "herb_green": 2}),
		_r("clear_wine", 2, "alchemy", 46, 120, {"bitter_grapes": 3, "festim_ribbon": 1}),     # Vinho Claro (Destiladora, hx3_vd_wine)
		_r("ring_gel", 1, "alchemy", 3, 20, {"slime_gel": 8, "herb_blue": 2}),
		_r("amulet_silk", 1, "alchemy", 10, 60, {"spider_silk": 6, "herb_blue": 3}),
		_r("ring_spectral", 1, "alchemy", 18, 150, {"ghost_essence": 4, "spider_silk": 3}),
		# ---- ferraria ----
		_r("amulet_tusk", 1, "smith", 8, 60, {"boar_tusk": 5, "iron_ore": 1}),
		_r("amulet_golem", 1, "smith", 26, 500, {"golem_core": 2, "dragon_scale": 1}),
	]
	L.append_array(gear_recipes())
	L.append_array(kharzun_recipes())
	L.append_array(lumeria_recipes())
	L.append_array(semeadura_recipes())
	L.append_array(concordia_recipes())
	L.append_array(hunt_recipes())
	L.append_array(GemsCatalog.recipes())        # Lapidação (gems_catalog.gd)
	L.append_array(FishingCatalog.recipes())   # Cozinha (estação "cook", no Alquimista)
	var out: Array = []
	for d in L:
		out.append(_mk(d))
	return out

## Joias e capas de cada tier e tema (GearCatalog.THEME_PIECES x THEMES): anel e amuleto no ferreiro, capa na alquimista.
## Material principal e secundário do tier (das zonas daquele nível) + um do tema. Bolsas Ampliadas também saem daqui.
## Um tier por Balance.COMMON_TIER_LEVELS (1, 8, 16, 24 e, no Ato II, 32 Costa Partida e 40 Estepes de Cinza; Ato III 48); há check.
## Tier 48 (Ato III, GDD ato3 §3/§8): Fita do Festim / Porcelana Chorosa; tema = fita (Guerreiro), Uvas Amargas (Caçador), erva azul (Sábio).
## Tier 54 (Ato IV, GDD ato4 §8.2): Quitina Viva / Glândula de Sinapse; tema = Quitina (Guerreiro), Glândula (Caçador), erva azul (Sábio).
## Tier 58 (Ato V, GDD ato5 §8.2): Bronze Jurado / Brasa de Juramento; tema = Bronze (Guerreiro), Brasa (Caçador), erva azul (Sábio).
const JEWEL_MATS := [["iron_ore", "crab_shell"], ["spider_silk", "grave_dust"], ["bone_shard", "bandit_badge"], ["star_ore", "ancient_relic"],
	["orc_tusk", "goblin_fang"], ["orc_steel", "troll_tusk"], ["festim_ribbon", "weeping_porcelain"], ["living_chitin", "synapse_gland"], ["votive_bronze", "votive_ember"]]
const CAPE_MATS := [["wolf_pelt", "slime_gel"], ["spider_silk", "wolf_pelt"], ["ent_bark", "forest_mushroom"], ["ghost_essence", "ancient_relic"],
	["rider_pelt", "horde_badge"], ["troll_hide", "horde_badge"], ["festim_ribbon", "weeping_porcelain"], ["living_chitin", "synapse_gland"], ["votive_bronze", "votive_ember"]]
const THEME_MAT := {"guerreiro": ["boar_tusk", "boar_tusk", "bandit_badge", "golem_core", "horde_badge", "orc_tusk", "festim_ribbon", "living_chitin", "votive_bronze"],
	"cacador": ["wolf_pelt", "spider_silk", "ent_bark", "bone_shard", "rider_pelt", "ember_feather", "bitter_grapes", "synapse_gland", "votive_ember"],
	"sabio": ["herb_blue", "herb_blue", "forest_mushroom", "ghost_essence", "naga_scale", "naga_scale", "herb_blue", "herb_blue", "herb_blue"]}
const BAG_RECIPES := [[3, 40, {"wolf_pelt": 4, "slime_gel": 4}], [10, 150, {"spider_silk": 6, "wolf_pelt": 4}],
	[16, 300, {"ent_bark": 6, "bandit_badge": 4}], [24, 600, {"ghost_essence": 5, "ancient_relic": 3}]]

## Poções de Caça (design/gdd/pocoes-de-caca.md §3.1): materiais de monstros comuns da faixa de cada grau
## (Menor 1-10, Comum 20-30, Maior 30-45); nível e ouro em Balance.HUNT_POTION_GRADES. Há check de que tudo cai de monstro.
const HUNT_MATS := {
	"xp": [{"slime_gel": 2, "wolf_pelt": 1, "herb_blue": 2}, {"bone_shard": 3, "ghost_essence": 2, "herb_blue": 2},
		{"horde_badge": 3, "naga_scale": 2, "herb_blue": 3}],
	"drop": [{"crab_shell": 2, "wasp_stinger": 2, "herb_green": 1}, {"rot_gel": 3, "star_ore": 2, "herb_green": 2},
		{"goblin_fang": 3, "troll_hide": 2, "herb_green": 3}]}

static func hunt_recipes() -> Array:
	var out: Array = []
	for kind in HuntPotionSystem.KINDS:
		for gi in range(Balance.HUNT_POTION_GRADES.size()):
			var g: Array = Balance.HUNT_POTION_GRADES[gi]
			out.append(_r(HuntPotionSystem.item_id(kind, gi), 1, "alchemy", int(g[0]), int(g[1]), HUNT_MATS[kind][gi]))
	return out

## Joias e capas 45 (Monte Kharzun, GearCatalog.kharzun_jewels): materiais da montanha + um troféu de chefe por tema
## (capas pedem também o Estandarte de Durgash). Troféu -> chefe que o solta (loot do chefe: WP7).
const KHARZUN_TROPHIES := {"broken_hammer": "boss_kragmar", "ulgra_fang": "boss_ulgra", "basalt_heart": "boss_gorbash", "durgash_banner": "boss_durgash"}
const KHARZUN_THEME_TROPHY := {"guerreiro": "broken_hammer", "cacador": "ulgra_fang", "sabio": "basalt_heart"}
const KHARZUN_JEWEL_MATS := {"dwarf_steel": 8, "basalt_ore": 6, "kharzun_ember_core": 1}
const KHARZUN_CAPE_MATS := {"dire_pelt": 8, "salamander_scale": 6, "durgash_banner": 1}

static func kharzun_recipes() -> Array:
	var out: Array = []
	for piece in GearCatalog.THEME_PIECES:
		for theme in GearCatalog.THEMES:
			var ing: Dictionary = (KHARZUN_CAPE_MATS if piece == "cape" else KHARZUN_JEWEL_MATS).duplicate()
			ing[KHARZUN_THEME_TROPHY[GearCatalog.theme_base(theme)]] = 1
			out.append(_r("%s_%s_k45" % [piece, theme], 1, "alchemy" if piece == "cape" else "smith", Balance.KHARZUN_JEWEL_LEVEL,
				Balance.KHARZUN_JEWEL_GOLD, ing))
	return out

## Joias e capas 50 (Lumeria, GearCatalog.lumeria_jewels; GDD ato3 §8): Fitas + Porcelanas + o troféu do tema; a capa pede
## também o Leque da Anfitriã e o amuleto a Coroa Vazia (raide). Troféu -> chefe que o solta.
const LUMERIA_TROPHIES := {"varo_goblet": "boss_varo", "countess_frame": "boss_countess", "broken_baton": "boss_ressoa",
	"hostess_fan": "vessaline", "empty_crown": "boss_sylvare_echo"}
const LUMERIA_THEME_TROPHY := {"guerreiro": "varo_goblet", "cacador": "countess_frame", "sabio": "broken_baton"}
const LUMERIA_PIECE_TROPHY := {"cape": "hostess_fan", "amulet": "empty_crown"}

static func lumeria_recipes() -> Array:
	var out: Array = []
	for piece in GearCatalog.THEME_PIECES:
		for theme in GearCatalog.THEMES:
			var ing := {"festim_ribbon": Balance.LUMERIA_JEWEL_RIBBON, "weeping_porcelain": Balance.LUMERIA_JEWEL_PORCELAIN}
			ing[LUMERIA_THEME_TROPHY[GearCatalog.theme_base(theme)]] = 1
			if LUMERIA_PIECE_TROPHY.has(piece):
				ing[LUMERIA_PIECE_TROPHY[piece]] = 1
			out.append(_r("%s_%s_l50" % [piece, theme], 1, "alchemy" if piece == "cape" else "smith", Balance.LUMERIA_JEWEL_LEVEL,
				Balance.LUMERIA_JEWEL_GOLD, ing))
	return out

## Joias e capas 55 "da Semeadura" (GearCatalog.semeadura_jewels; GDD ato4 §8.2/§8.4): Quitinas + Glândulas + o troféu do tema
## (chefes de masmorra e o chefe 55, 100%); a capa pede também a Foice da Debulhadora e o anel a Seda da Avó (chefes de campo, por
## chance); o amuleto de sábio pede ainda o Lobo do Coro (Chefe de Mundo, por chance). Troféu -> chefe que o solta.
const SWARM_TROPHIES := {"brood_crown": "boss_brood_queen", "digest_valve": "boss_grand_valve", "nest_heart": "boss_nest_mother",
	"thresher_sickle": "boss_thresher", "grandmother_silk": "boss_cocoon_grandmother", "hungry_lobe": "boss_choir"}
const SWARM_THEME_TROPHY := {"guerreiro": "brood_crown", "cacador": "digest_valve", "sabio": "nest_heart"}
const SWARM_PIECE_TROPHY := {"cape": "thresher_sickle", "ring": "grandmother_silk"}
const SWARM_PAIR_TROPHY := {"amulet_sabio": "hungry_lobe"}

## Troféus que a receita `<peça>_<tema>_s55` pede (tema + peça + par).
static func semeadura_trophies(piece: String, theme: String) -> Array:
	var out: Array = [SWARM_THEME_TROPHY[GearCatalog.theme_base(theme)]]
	if SWARM_PIECE_TROPHY.has(piece):
		out.append(SWARM_PIECE_TROPHY[piece])
	if SWARM_PAIR_TROPHY.has("%s_%s" % [piece, GearCatalog.theme_base(theme)]):
		out.append(SWARM_PAIR_TROPHY["%s_%s" % [piece, GearCatalog.theme_base(theme)]])
	return out

static func semeadura_recipes() -> Array:
	var out: Array = []
	for piece in GearCatalog.THEME_PIECES:
		for theme in GearCatalog.THEMES:
			var ing := {"living_chitin": Balance.SEMEADURA_JEWEL_CHITIN, "synapse_gland": Balance.SEMEADURA_JEWEL_GLAND}
			for t in semeadura_trophies(piece, theme):
				ing[t] = 1
			out.append(_r("%s_%s_s55" % [piece, theme], 1, "alchemy" if piece == "cape" else "smith", Balance.SEMEADURA_JEWEL_LEVEL,
				Balance.SEMEADURA_JEWEL_GOLD, ing))
	return out

## Joias e capas 60 "da Concórdia" (GearCatalog.concordia_jewels; GDD ato5 §8.2/§8.4): Bronzes Jurados + Brasas de Juramento + o
## troféu do tema (masmorras e o Campeão Eterno, 100%); a capa pede também a Bandeira de Hargo e o anel a Corrente Partida (chefes de
## campo, por chance), o amuleto a Coroa Partida (raide) e o amuleto de sábio ainda a Corneta do Arauto (Chefe de Mundo, por chance).
const VOTIVE_TROPHIES := {"lanista_mask": "boss_lanista", "founder_mold": "boss_founder", "champion_sword": "boss_eternal_champion",
	"hargo_flag": "boss_hargo", "houndmistress_chain": "boss_houndmistress", "herald_horn": "herald", "broken_throne_crown": "boss_red_throne"}
const VOTIVE_THEME_TROPHY := {"guerreiro": "lanista_mask", "cacador": "founder_mold", "sabio": "champion_sword"}
const VOTIVE_PIECE_TROPHY := {"cape": "hargo_flag", "ring": "houndmistress_chain", "amulet": "broken_throne_crown"}
const VOTIVE_PAIR_TROPHY := {"amulet_sabio": "herald_horn"}

## Troféus que a receita `<peça>_<tema>_c60` pede (tema + peça + par).
static func concordia_trophies(piece: String, theme: String) -> Array:
	var out: Array = [VOTIVE_THEME_TROPHY[GearCatalog.theme_base(theme)]]
	if VOTIVE_PIECE_TROPHY.has(piece):
		out.append(VOTIVE_PIECE_TROPHY[piece])
	if VOTIVE_PAIR_TROPHY.has("%s_%s" % [piece, GearCatalog.theme_base(theme)]):
		out.append(VOTIVE_PAIR_TROPHY["%s_%s" % [piece, GearCatalog.theme_base(theme)]])
	return out

static func concordia_recipes() -> Array:
	var out: Array = []
	for piece in GearCatalog.THEME_PIECES:
		for theme in GearCatalog.THEMES:
			var ing := {"votive_bronze": Balance.CONCORDIA_JEWEL_BRONZE, "votive_ember": Balance.CONCORDIA_JEWEL_EMBER}
			for t in concordia_trophies(piece, theme):
				ing[t] = 1
			out.append(_r("%s_%s_c60" % [piece, theme], 1, "alchemy" if piece == "cape" else "smith", Balance.CONCORDIA_JEWEL_LEVEL,
				Balance.CONCORDIA_JEWEL_GOLD, ing))
	return out

static func gear_recipes() -> Array:
	var out: Array = []
	for tier in range(Balance.COMMON_TIER_LEVELS.size()):
		for piece in GearCatalog.THEME_PIECES:
			var mats: Array = CAPE_MATS[tier] if piece == "cape" else JEWEL_MATS[tier]
			for theme in GearCatalog.THEMES:
				var ing := {mats[0]: 3 + tier, mats[1]: 2 + tier}
				var tm: String = THEME_MAT[GearCatalog.theme_base(theme)][tier]
				ing[tm] = int(ing.get(tm, 0)) + 2
				out.append(_r("%s_%s_t%d" % [piece, theme, tier], 1, "alchemy" if piece == "cape" else "smith", int(Balance.COMMON_TIER_LEVELS[tier]),
					20 * (tier + 1) * (tier + 1), ing))
	for i in range(BAG_RECIPES.size()):
		var b: Array = BAG_RECIPES[i]
		out.append(_r("bag_t%d" % i, 1, "alchemy", int(b[0]), int(b[1]), b[2]))
	return out
