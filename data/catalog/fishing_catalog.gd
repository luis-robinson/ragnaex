class_name FishingCatalog
extends RefCounted
## Pesca e Cozinha (design/gdd/profissoes.md §3.1): peixes por ato, lixo, baú afundado, peixe-lenda, varas e pratos.
## Números (preços, pesos, buffs, níveis) SÓ em Balance (bloco "Pesca/Profissões"); aqui ficam nomes, cores e quem sai onde.
## Ids: `fish_<ato>_<c1|c2|u|r|l>` (c1 = comum de água doce, c2 = comum de mar/brejo, u incomum, r raro, l lenda),
## `junk_<nome>`, `rod_t<1-4>`, `food_<ato>_<a|b|c>` (a = assado de c1, b = ensopado de c2, c = banquete de u + r).

const ACTS := [1, 2, 3, 4, 5]     # Ato V: pesca na lava (decisão do usuário 2026-12-11)
const TYPE_MAT := ItemDef.Type.MATERIAL
const TYPE_CON := ItemDef.Type.CONSUMABLE

## Nome e cor de cada peixe por ato.
const FISH := {
	1: {"c1": ["Lambari", Color(0.7, 0.75, 0.8)], "c2": ["Sardinha", Color(0.55, 0.65, 0.8)],
		"u": ["Truta Prateada", Color(0.8, 0.85, 0.9)], "r": ["Carpa Dourada", Color(1.0, 0.8, 0.25)],
		"l": ["Velho Rei do Lago", Color(0.35, 0.7, 0.55)]},
	2: {"c1": ["Robalo de Kharzun", Color(0.5, 0.6, 0.55)], "c2": ["Cavala do Porto", Color(0.35, 0.55, 0.75)],
		"u": ["Enguia de Escama Dura", Color(0.4, 0.45, 0.35)], "r": ["Garoupa de Presas", Color(0.75, 0.45, 0.3)],
		"l": ["Mordaz, a Garoupa da Horda", Color(0.6, 0.25, 0.2)]},
	3: {"c1": ["Peixe-Lanterna", Color(0.95, 0.75, 0.5)], "c2": ["Carpa de Perfume", Color(0.85, 0.6, 0.75)],
		"u": ["Peixe-Véu", Color(0.8, 0.8, 0.95)], "r": ["Koi de Porcelana", Color(0.95, 0.95, 0.9)],
		"l": ["A Dama do Lago Espelhado", Color(0.7, 0.85, 1.0)]},
	4: {"c1": ["Bagre de Quitina", Color(0.5, 0.55, 0.4)], "c2": ["Peixe-Esporo", Color(0.6, 0.65, 0.45)],
		"u": ["Enguia Âmbar", Color(0.9, 0.65, 0.25)], "r": ["Piranha-Ninhada", Color(0.65, 0.5, 0.35)],
		"l": ["A Boca do Fundo", Color(0.4, 0.5, 0.3)]},
	5: {"c1": ["Peixe-Brasa", Color(0.85, 0.42, 0.18)], "c2": ["Enguia de Escória", Color(0.45, 0.32, 0.28)],
		"u": ["Carpa de Cinza Viva", Color(0.95, 0.6, 0.25)], "r": ["Salamandra-Peixe de Bronze", Color(0.8, 0.62, 0.3)],
		"l": ["O Coração da Forja", Color(1.0, 0.5, 0.15)]},
}
## Água em que o peixe-lenda do ato pode vir (e o título, uma vez por personagem).
const LEGEND_WATER := {1: "lake", 2: "sea", 3: "lake", 4: "acid", 5: "lava"}
const LEGEND_TITLES := {1: "Rei do Lago", 2: "Domador de Garoupas", 3: "Pescador de Espelhos", 4: "Pescador do Fundo", 5: "Pescador de Brasas"}
## Qual comum sai em cada tipo de água ("mix" = metade de cada).
const WATER_COMMON := {"lake": "c1", "river": "c1", "sea": "c2", "swamp": "mix", "acid": "mix", "lava": "mix"}
const WATER_NAMES := {"lake": "Lago", "river": "Rio", "sea": "Mar", "swamp": "Brejo", "acid": "Poça Ácida", "lava": "Lava"}
const JUNK := {"junk_boot": ["Bota Velha", Color(0.45, 0.35, 0.25)], "junk_branch": ["Galho Encharcado", Color(0.4, 0.33, 0.22)]}
## Pratos: nome por ato e tipo.
const FOOD := {
	1: {"a": "Lambari na Brasa", "b": "Ensopado de Sardinha", "c": "Banquete do Vale"},
	2: {"a": "Robalo Defumado", "b": "Caldeirada do Porto", "c": "Banquete de Kharzun"},
	3: {"a": "Lanterna Grelhada", "b": "Carpa ao Perfume", "c": "Banquete de Lumeria"},
	4: {"a": "Bagre na Casca", "b": "Caldo de Esporo", "c": "Banquete da Semeadura"},
	5: {"a": "Brasa no Espeto", "b": "Caldo de Escória", "c": "Banquete da Concórdia"},
}
const FOOD_COLORS := {"a": Color(0.85, 0.55, 0.3), "b": Color(0.75, 0.6, 0.4), "c": Color(0.95, 0.8, 0.35)}

static func fish_id(act: int, kind: String) -> String:
	return "fish_%d_%s" % [act, kind]

static func food_id(act: int, kind: String) -> String:
	return "food_%d_%s" % [act, kind]

## Ato do item de pesca/comida pelo id (0 = não é).
static func act_of(item_id: String) -> int:
	if item_id.begins_with("fish_") or item_id.begins_with("food_"):
		return item_id.get_slice("_", 1).to_int()
	return 0

## Buff do prato (`consume.buff`): id fixo "food" (uma comida por vez), morrer não tira, flag `food`.
static func food_buff(act: int, kind: String) -> Dictionary:
	var v: Array = Balance.FOOD_STATS[act - 1]
	var b := {"id": "food", "duration": Balance.FOOD_BUFF_S, "keep_death": true, "food": true}
	match kind:
		"a": b["xp_pct"] = float(v[0])
		"b": b["gold_find_pct"] = float(v[1])
		_:
			b["xp_pct"] = float(v[2])
			b["gold_find_pct"] = float(v[3])
			b["atk_pct"] = float(v[4])
			b["matk_pct"] = float(v[4])
	return b

static func _food_text(b: Dictionary) -> String:
	var parts: Array = []
	if b.has("xp_pct"):
		parts.append("+%d%% XP de monstro" % int(b["xp_pct"]))
	if b.has("gold_find_pct"):
		parts.append("+%d%% ouro achado" % int(b["gold_find_pct"]))
	if b.has("atk_pct"):
		parts.append("+%d%% ATK e MATK" % int(b["atk_pct"]))
	return ", ".join(parts)

## Itens (dicionários do ItemsCatalog._mk): peixes, lixo, varas e pratos.
static func items() -> Array:
	var out: Array = []
	var rar := {"c1": 0, "c2": 0, "u": 1, "r": 2, "l": 4}
	for act in ACTS:
		var pr: Array = Balance.FISH_PRICES[act - 1]
		for k in ["c1", "c2", "u", "r", "l"]:
			var f: Array = FISH[act][k]
			var price := int(pr[0]) if k.begins_with("c") else (int(pr[1]) if k == "u" else (int(pr[2]) if k == "r" else 0))
			var desc := "Peixe. Vira prato no Alquimista (Cozinhar) ou vende no mercador."
			if k == "l":
				desc = "Peixe-lenda (%s). Troféu: não vende. Pescá-lo pela 1ª vez dá o título \"%s\"." % [WATER_NAMES[LEGEND_WATER[act]], LEGEND_TITLES[act]]
			out.append({"id": fish_id(act, k), "name": str(f[0]), "type": TYPE_MAT, "price": price, "rarity": rar[k],
				"icon_color": f[1], "description": desc})
		for k in ["a", "b", "c"]:
			var b := food_buff(act, k)
			out.append({"id": food_id(act, k), "name": str(FOOD[act][k]), "type": TYPE_CON, "rarity": 1 if k != "c" else 2,
				"price": int(Balance.FOOD_PRICES[act - 1]) * (3 if k == "c" else 1), "icon_color": FOOD_COLORS[k],
				"consume_cooldown": Balance.FOOD_CD, "consume": {"buff": b},
				"description": "Comida: %s por %d min de jogo. Uma comida por vez (outra troca esta); não ocupa a vaga das Poções de Caça. Morrer não tira." % [
					_food_text(b), int(Balance.FOOD_BUFF_S / 60.0)]})
	for j in JUNK:
		out.append({"id": j, "name": str(JUNK[j][0]), "type": TYPE_MAT, "price": 1, "rarity": 0, "icon_color": JUNK[j][1],
			"description": "Lixo do fundo da água. Vende por 1."})
	for r in Balance.FISH_RODS:
		out.append({"id": str(r[0]), "name": str(r[1]), "type": TYPE_MAT, "price": int(r[3]), "rarity": mini(3, Balance.FISH_RODS.find(r)),
			"icon_color": Color(0.6, 0.45, 0.3).lightened(0.12 * Balance.FISH_RODS.find(r)),
			"description": "Vara de pesca (Pesca %d). Fica na bolsa: F perto da água lança a linha.%s" % [int(r[2]),
				"" if float(r[4]) <= 0.0 else " Fisga %d%% mais rápido, +%d%% de sorte." % [int(float(r[4]) * 100), int(float(r[5]) * 100)]]})
	return out

## Receitas da Cozinha (estação "cook", no Alquimista).
static func recipes() -> Array:
	var out: Array = []
	for act in ACTS:
		var lv := int(Balance.COOK_CHAR_LEVELS[act - 1])
		out.append({"id": "rec_" + food_id(act, "a"), "result_item": food_id(act, "a"), "result_count": 1, "station": "cook",
			"level_req": lv, "gold_cost": 0, "ingredients": {fish_id(act, "c1"): 3}})
		out.append({"id": "rec_" + food_id(act, "b"), "result_item": food_id(act, "b"), "result_count": 1, "station": "cook",
			"level_req": lv, "gold_cost": 0, "ingredients": {fish_id(act, "c2"): 3}})
		out.append({"id": "rec_" + food_id(act, "c"), "result_item": food_id(act, "c"), "result_count": 1, "station": "cook",
			"level_req": lv, "gold_cost": int(Balance.FOOD_PRICES[act - 1]), "ingredients": {fish_id(act, "u"): 2, fish_id(act, "r"): 1}})
	return out
