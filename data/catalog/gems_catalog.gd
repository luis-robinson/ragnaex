class_name GemsCatalog
extends RefCounted
## Mineração e Lapidação (GDD profissoes.md §3.2-§3.4): minérios novos, pedras brutas, gemas por tier e picaretas.
## Números (preços, ouro, stats) em Balance (bloco Mineração/Gemas); aqui só nomes, cores e ids.
## Ids: pedra bruta `rough_<tipo>_<t>`, gema `gem_<tipo>_<t>` (t = 1 Lascada .. 4 Perfeita), picareta `pickaxe_<n>`.

## tipo -> [nome, feminino?, cor]
const TYPES := {
	"ruby": ["Rubi", false, Color(0.86, 0.16, 0.24)],
	"sapphire": ["Safira", true, Color(0.2, 0.36, 0.9)],
	"emerald": ["Esmeralda", true, Color(0.16, 0.74, 0.4)],
	"topaz": ["Topázio", false, Color(0.95, 0.68, 0.18)],
	"amethyst": ["Ametista", true, Color(0.62, 0.32, 0.86)],
	"diamond": ["Diamante", false, Color(0.86, 0.94, 1.0)],
}
const TIERS := 4
## tier -> [masculino, feminino]
const TIER_NAMES := [["Lascado", "Lascada"], ["Polido", "Polida"], ["Brilhante", "Brilhante"], ["Perfeito", "Perfeita"]]
const TYPE_TEXT := {"ruby": "ATK e MATK", "sapphire": "MP e regeneração de MP", "emerald": "crítico", "topaz": "velocidade de ataque",
	"amethyst": "DEF e MDEF", "diamond": "HP"}
## minérios novos dos veios (Balance.MINE_TIERS.ore): id -> [nome, preço, texto, cor]
const ORES := {
	"copper_ore": ["Minério de Cobre", 5, "Veio avermelhado das colinas baixas. Bom para começar a picareta.", Color(0.78, 0.46, 0.3)],
	"silver_ore": ["Minério de Prata", 20, "Prata crua das encostas. A Aurora paga bem por ela.", Color(0.82, 0.84, 0.9)],
	"mithril_ore": ["Minério de Mitril", 45, "Leve como pena, azul como gelo. Os anões cantam quando acham.", Color(0.55, 0.78, 0.92)],
	"adamantite_ore": ["Minério de Adamantina", 70, "Pedra escura que risca aço. Só sai com picareta boa.", Color(0.38, 0.3, 0.48)],
	"aurora_ore": ["Aurorita", 85, "Cristal âmbar que guarda a luz do amanhecer. Cresce onde o enxame não pisou.", Color(0.96, 0.72, 0.42)],
}
const PICKAXES := ["Picareta de Ferro", "Picareta de Aço", "Picareta de Mitril", "Picareta de Aurora"]
const PICK_COLORS := [Color(0.55, 0.55, 0.58), Color(0.72, 0.74, 0.8), Color(0.55, 0.78, 0.92), Color(0.96, 0.72, 0.42)]

static func rough_id(gem_type: String, tier: int) -> String:
	return "rough_%s_%d" % [gem_type, tier]

static func gem_id(gem_type: String, tier: int) -> String:
	return "gem_%s_%d" % [gem_type, tier]

static func pick_id(n: int) -> String:
	return "pickaxe_%d" % n

## "gem_ruby_3" -> ["ruby", 3]; [] se não é gema lapidada.
static func parse_gem(item_id: String) -> Array:
	return _parse(item_id, "gem_")

static func parse_rough(item_id: String) -> Array:
	return _parse(item_id, "rough_")

static func _parse(item_id: String, prefix: String) -> Array:
	if not item_id.begins_with(prefix):
		return []
	var rest := item_id.substr(prefix.length())
	var cut := rest.rfind("_")
	if cut < 0:
		return []
	var t := rest.substr(0, cut)
	var tier := int(rest.substr(cut + 1))
	if not TYPES.has(t) or tier < 1 or tier > TIERS:
		return []
	return [t, tier]

static func is_gem(item_id: String) -> bool:
	return not parse_gem(item_id).is_empty()

static func tier_name(gem_type: String, tier: int) -> String:
	return TIER_NAMES[tier - 1][1 if TYPES[gem_type][1] else 0]

static func gem_name(gem_type: String, tier: int) -> String:
	return "%s %s" % [TYPES[gem_type][0], tier_name(gem_type, tier)]

## Texto do stat da gema ("+1,4% ATK e MATK").
static func stat_text(gem_type: String, tier: int) -> String:
	var st: Dictionary = Balance.GEM_STATS[gem_type][tier - 1]
	var v: float = float(st.values()[0])
	return "+%s%% %s" % [str(snappedf(v, 0.01)).replace(".", ","), TYPE_TEXT[gem_type]]

static func items() -> Array:
	var out: Array = []
	for oid in ORES:
		var o: Array = ORES[oid]
		out.append({"id": oid, "name": o[0], "type": ItemDef.Type.MATERIAL, "price": o[1], "description": o[2], "icon_color": o[3]})
	for t in TYPES:
		var col: Color = TYPES[t][2]
		for tier in range(1, TIERS + 1):
			var fem: bool = TYPES[t][1]
			out.append({"id": rough_id(t, tier), "name": "%s Brut%s (%s)" % [TYPES[t][0], "a" if fem else "o", tier_name(t, tier)],
				"type": ItemDef.Type.MATERIAL, "price": int(Balance.GEM_ROUGH_PRICE[tier - 1]), "rarity": tier - 1, "icon_color": col.darkened(0.25),
				"description": "Pedra preciosa bruta. O Lapidário a transforma em %s." % gem_name(t, tier)})
			out.append({"id": gem_id(t, tier), "name": gem_name(t, tier), "type": ItemDef.Type.MATERIAL,
				"price": int(Balance.GEM_PRICE[tier - 1]), "rarity": tier, "icon_color": col,
				"description": "Gema: %s. Arraste para um engaste na janela do personagem." % stat_text(t, tier)})
	for n in range(1, Balance.MINE_PICK_PRICE.size() + 1):
		out.append({"id": pick_id(n), "name": PICKAXES[n - 1], "type": ItemDef.Type.MATERIAL, "stack_max": 1,
			"price": int(Balance.MINE_PICK_PRICE[n - 1]), "icon_color": PICK_COLORS[n - 1], "rarity": n - 1,
			"description": "Ferramenta: minera %d%% mais rápido (Mineração %d). Basta ter na bolsa." % [roundi(float(Balance.MINE_PICK_SPEED[n - 1]) * 100.0), int(Balance.MINE_PICK_PROF[n - 1])]})
	return out

## Lapidação (station "lapidary"): bruta + ouro -> gema; 3 iguais + ouro -> tier seguinte.
static func recipes() -> Array:
	var out: Array = []
	for t in TYPES:
		for tier in range(1, TIERS + 1):
			out.append({"id": "rec_" + gem_id(t, tier), "result_item": gem_id(t, tier), "result_count": 1, "station": "lapidary",
				"level_req": int(Balance.GEM_TIER_CHAR_LEVEL[tier - 1]), "gold_cost": int(Balance.GEM_CUT_GOLD[tier - 1]),
				"ingredients": {rough_id(t, tier): Balance.GEM_CUT_ROUGH}})
			if tier < TIERS:
				out.append({"id": "rec_up_" + gem_id(t, tier + 1), "result_item": gem_id(t, tier + 1), "result_count": 1, "station": "lapidary",
					"level_req": int(Balance.GEM_TIER_CHAR_LEVEL[tier]), "gold_cost": int(Balance.GEM_UPGRADE_GOLD[tier - 1]),
					"ingredients": {gem_id(t, tier): Balance.GEM_UPGRADE_COUNT}})
	return out
