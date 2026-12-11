class_name GemSystem
extends RefCounted
## Gemas e engastes (GDD profissoes.md §3.3-§3.4; P3 = b, P4 = b). Sem estado próprio.
## `SimEntity.gems[slot] = [gem_id, ...]` (slot = int ItemDef.Slot; lista sem buracos, até Balance.GEM_SLOT_MAX). Valem as
## primeiras N gemas do slot, N = engastes da peça vestida nele (`ItemDef.sockets()`); as outras ficam guardadas (inativas)
## e voltam a valer com uma peça de mais engastes. Trocar de peça nunca perde gema. Tirar = no Lapidário, ouro × tier.
## Stats das gemas ativas entram no Stats.compute como bônus (SimEntity.recompute_stats -> stats_of).
## Lapidação: receitas station "lapidary" (GemsCatalog.recipes) + nível de Lapidação (Balance.LAPIDARY_TIER_PROF).

const PROF := "lapidary"
## Slots que recebem gema (os do boneco).
const SLOTS := [ItemDef.Slot.WEAPON, ItemDef.Slot.OFFHAND, ItemDef.Slot.HEAD, ItemDef.Slot.BODY, ItemDef.Slot.LEGS,
	ItemDef.Slot.GLOVES, ItemDef.Slot.BOOTS, ItemDef.Slot.CAPE, ItemDef.Slot.AMULET, ItemDef.Slot.RING, ItemDef.Slot.RING2]

## Engastes que valem no slot agora (peça vestida; mão secundária com arma de 2 mãos = 0).
static func sockets_of(e: SimEntity, slot: int) -> int:
	var it: ItemDef = e.equipment.get(slot)
	if it == null:
		return 0
	if slot == ItemDef.Slot.OFFHAND:
		var w: ItemDef = e.equipment.get(ItemDef.Slot.WEAPON)
		if w != null and w.is_two_handed():
			return 0
	return it.sockets()

static func gems_in(e: SimEntity, slot: int) -> Array:
	return e.gems.get(slot, [])

## Gemas que valem no slot (as primeiras `sockets_of`).
static func active_in(e: SimEntity, slot: int) -> Array:
	var g := gems_in(e, slot)
	return g.slice(0, mini(g.size(), sockets_of(e, slot)))

## Soma dos stats das gemas ativas (formato de buff; {} sem gema). Chamado no recompute_stats.
static func stats_of(e: SimEntity) -> Dictionary:
	var out := {}
	for slot in e.gems:
		for gid in active_in(e, int(slot)):
			var g := GemsCatalog.parse_gem(str(gid))
			if g.is_empty():
				continue
			var st: Dictionary = Balance.GEM_STATS[g[0]][int(g[1]) - 1]
			for k in st:
				out[k] = float(out.get(k, 0.0)) + float(st[k])
	return out

static func active_count(e: SimEntity) -> int:
	var n := 0
	for slot in e.gems:
		n += active_in(e, int(slot)).size()
	return n

# --- encaixar ---

static func socket_error(_sim: WorldSim, e: SimEntity, slot: int, gem_id: String) -> String:
	if GemsCatalog.parse_gem(gem_id).is_empty():
		return "Não é uma gema lapidada"
	if not (slot in SLOTS):
		return "Esse lugar não tem engaste"
	if not e.has_item(gem_id, 1):
		return "A gema não está na bolsa"
	var n := sockets_of(e, slot)
	if n <= 0:
		return "A peça deste lugar não tem engaste" if e.equipment.has(slot) else "Vista uma peça com engaste primeiro"
	if gems_in(e, slot).size() >= n:
		return "Sem engaste livre (tire uma gema no Lapidário)"
	return ""

## Põe a gema da bolsa no próximo engaste livre do slot. "" = feito; senão o motivo.
static func socket(sim: WorldSim, e: SimEntity, slot: int, gem_id: String) -> String:
	var err := socket_error(sim, e, slot, gem_id)
	if err != "":
		return err
	e.remove_item(gem_id, 1)
	var g: Array = (e.gems.get(slot, []) as Array).duplicate()
	g.append(gem_id)
	e.gems[slot] = g
	e.recompute_stats()
	Events.post(&"gems_changed", e.id)
	return ""

# --- tirar (Lapidário) ---

static func remove_cost(e: SimEntity, slot: int, index: int) -> int:
	var g := gems_in(e, slot)
	if index < 0 or index >= g.size():
		return 0
	var p := GemsCatalog.parse_gem(str(g[index]))
	return Balance.GEM_REMOVE_GOLD * (int(p[1]) if not p.is_empty() else 1)

## Há um Lapidário perto de `e` no mapa dele?
static func near_lapidary(sim: WorldSim, e: SimEntity) -> bool:
	if not sim.maps.has(e.map_id):
		return false
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.NPC and str(o.npc_data.get("role", "")) == Balance.LAPIDARY_NPC_ROLE \
				and o.position.distance_to(e.position) <= Balance.LAPIDARY_NEAR:
			return true
	return false

static func remove_error(sim: WorldSim, e: SimEntity, slot: int, index: int, ignore_npc: bool = false) -> String:
	var g := gems_in(e, slot)
	if index < 0 or index >= g.size():
		return "Engaste vazio"
	if not ignore_npc and not near_lapidary(sim, e):
		return "Só o Lapidário tira gemas"
	if e.gold < remove_cost(e, slot, index):
		return "Ouro insuficiente"
	if e.bag_full_for(str(g[index])):
		return "Bolsa cheia"
	return ""

## Tira a gema `index` do slot (volta para a bolsa) pagando o Lapidário. "" = feito.
static func remove(sim: WorldSim, e: SimEntity, slot: int, index: int, ignore_npc: bool = false) -> String:
	var err := remove_error(sim, e, slot, index, ignore_npc)
	if err != "":
		return err
	var g: Array = (e.gems[slot] as Array).duplicate()
	var gid := str(g[index])
	e.gold -= remove_cost(e, slot, index)
	g.remove_at(index)
	if g.is_empty():
		e.gems.erase(slot)
	else:
		e.gems[slot] = g
	e.add_item(gid, 1)
	e.recompute_stats()
	Events.post(&"gems_changed", e.id)
	return ""

# --- lapidar ---

## Tier do resultado da receita de lapidação (0 = não é).
static func recipe_tier(r: RecipeDef) -> int:
	var p := GemsCatalog.parse_gem(r.result_item)
	return int(p[1]) if r.station == "lapidary" and not p.is_empty() else 0

static func recipe_prof(r: RecipeDef) -> int:
	var t := recipe_tier(r)
	return int(Balance.LAPIDARY_TIER_PROF[t - 1]) if t > 0 else 1

static func cut_error(sim: WorldSim, e: SimEntity, recipe_id: String, ignore_npc: bool = false) -> String:
	var r: RecipeDef = GameData.recipes.get(recipe_id)
	if r == null or recipe_tier(r) <= 0:
		return "Receita desconhecida"
	if not ignore_npc and not near_lapidary(sim, e):
		return "Só na bancada do Lapidário"
	if ProfessionSystem.level(e, PROF) < recipe_prof(r):
		return "Precisa de Lapidação %d" % recipe_prof(r)
	if e.level < r.level_req:
		return "Precisa do nível %d" % r.level_req
	if e.gold < r.gold_cost:
		return "Ouro insuficiente"
	for iid in r.ingredients:
		if not e.has_item(iid, int(r.ingredients[iid])):
			return "Faltam %s" % GameData.items[iid].name
	if e.bag_full_for(r.result_item):
		var frees := false
		for iid in r.ingredients:
			frees = frees or int(e.inventory.get(iid, 0)) == int(r.ingredients[iid])
		if not frees:
			return "Bolsa cheia"
	return ""

## Lapida (bruta -> gema) ou junta (3 iguais -> tier seguinte). "" = feito. Dá XP de Lapidação.
static func cut(sim: WorldSim, e: SimEntity, recipe_id: String, ignore_npc: bool = false) -> String:
	var err := cut_error(sim, e, recipe_id, ignore_npc)
	if err != "":
		return err
	var r: RecipeDef = GameData.recipes[recipe_id]
	if not CraftSystem.craft(e, r, e == sim.player):
		return "Não deu para lapidar"
	ProfessionSystem.add_xp(sim, e, PROF, Balance.LAPIDARY_PROF_XP, recipe_prof(r) + Balance.MINE_PROF_XP_BONUS)
	return ""

static func lapidary_recipes() -> Array:
	return CraftSystem.recipes_for_station("lapidary")

# --- bots ---

## Tipo de gema que o bot quer (atributo principal da build).
static func bot_gem_type(sim: WorldSim, b: SimEntity) -> String:
	var attr := "FOR"
	if b.class_def:
		attr = str(b.class_def.build_by_id(ProgressionSystem.main_build(sim, b)).get("attr", "FOR"))
	return str(Balance.BOT_GEM_BY_ATTR.get(attr, "ruby"))

## Bot na cidade: lapida as pedras do tipo dele (sem NPC nem nível: regra simples), junta 3 iguais e encaixa nos engastes
## livres (maior tier primeiro). O resto vai para a venda como material (BotBrain._sell_materials).
static func bot_socket(sim: WorldSim, b: SimEntity) -> void:
	var want := bot_gem_type(sim, b)
	for tier in range(1, GemsCatalog.TIERS + 1):
		var rid := "rec_" + GemsCatalog.gem_id(want, tier)
		while b.has_item(GemsCatalog.rough_id(want, tier)) and CraftSystem.can_craft(b, GameData.recipes[rid]):
			CraftSystem.craft(b, GameData.recipes[rid], false)
	for slot in SLOTS:
		while gems_in(b, slot).size() < sockets_of(b, slot):
			var best := ""
			for tier in range(GemsCatalog.TIERS, 0, -1):
				if b.has_item(GemsCatalog.gem_id(want, tier)):
					best = GemsCatalog.gem_id(want, tier)
					break
			if best == "" or socket(sim, b, slot, best) != "":
				break

# --- save ---

## {slot int: [ids]} -> {"<slot>": [ids]} (JSON).
static func to_save(e: SimEntity) -> Dictionary:
	var out := {}
	for slot in e.gems:
		out[str(slot)] = (e.gems[slot] as Array).duplicate()
	return out

## Lê o campo `gems` do save (opcional; id que saiu do jogo some, até GEM_SLOT_MAX por slot).
static func from_save(e: SimEntity, d) -> void:
	e.gems.clear()
	if not (d is Dictionary):
		return
	for k in d:
		var slot := int(k)
		if not (slot in SLOTS) or not (d[k] is Array):
			continue
		var g: Array = []
		for gid in d[k]:
			if GemsCatalog.is_gem(str(gid)) and g.size() < Balance.GEM_SLOT_MAX:
				g.append(str(gid))
		if not g.is_empty():
			e.gems[slot] = g
