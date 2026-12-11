class_name CookingSystem
extends RefCounted
## Cozinha (design/gdd/profissoes.md §3.1): receitas da estação "cook" (botão "Cozinhar" do Alquimista), pratos de
## FishingCatalog. Comida = buff id "food" (uma por vez: outra troca esta), `keep_death`, flag `food` (fica fora das
## Poções de Caça: HuntPotionSystem ignora). Vai no save dentro de `professions.food`. Sem estado próprio.

## Nível de Culinária para a receita (pelo ato do prato; 1 fora da cozinha).
static func prof_req(r: RecipeDef) -> int:
	if r.station != "cook":
		return 1
	var act := FishingCatalog.act_of(r.result_item)
	return int(Balance.COOK_PROF_LEVELS[clampi(act, 1, FishingCatalog.ACTS.size()) - 1]) if act > 0 else 1

## Depois de cozinhar: XP de Culinária (escala pelo nível da receita).
static func on_cooked(e: SimEntity, r: RecipeDef, count: int) -> void:
	if r.station == "cook":
		ProfessionSystem.add_xp(null, e, "cooking", Balance.PROF_XP_COOK * count, prof_req(r) + 5)

## Comida ativa (buff "food") ou {}.
static func active_food(e: SimEntity) -> Dictionary:
	for b in e.buffs:
		if b.get("id") == "food":
			return b
	return {}

static func food_to_save(e: SimEntity) -> Dictionary:
	var b := active_food(e)
	if b.is_empty() or float(b.get("remaining", 0.0)) <= 0.0:
		return {}
	return (b as Dictionary).duplicate()

## Volta a comida do save: só chaves de stat conhecidas, tempo até FOOD_BUFF_S.
static func food_from_save(e: SimEntity, b: Dictionary) -> void:
	var nb := {"id": "food", "duration": Balance.FOOD_BUFF_S, "keep_death": true, "food": true,
		"remaining": clampf(float(b.get("remaining", 0.0)), 0.0, Balance.FOOD_BUFF_S)}
	for k in ["xp_pct", "gold_find_pct", "atk_pct", "matk_pct"]:
		if b.has(k):
			nb[k] = float(b[k])
	if float(nb["remaining"]) > 0.0:
		e.put_buff(nb)
		e.recompute_stats()

## Come o prato da bolsa (sem atalho F): troca a comida ativa. false = não tem ou não é comida.
static func eat(sim: WorldSim, e: SimEntity, item_id: String) -> bool:
	var it: ItemDef = GameData.items.get(item_id)
	if it == null or not e.has_item(item_id) or not (it.consume.get("buff") is Dictionary) or not bool(it.consume["buff"].get("food", false)):
		return false
	e.remove_item(item_id, 1)
	sim._apply_effects(e, e, {"buff": it.consume["buff"]}, 1.0)
	if e == sim.player:
		Events.post(&"notification", "Comeu %s" % it.name)
	return true
