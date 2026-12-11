class_name BotFishing
extends RefCounted
## Bots que pescam (design/gdd/profissoes.md §3.7): bot à toa num povoado com ponto de pesca a até
## `Balance.BOT_FISH_RANGE` m às vezes (`BOT_FISH_CHANCE`) compra a vara mais simples, vai à margem e lança
## `BOT_FISH_CASTS` vezes (o FishingSystem.update puxa sozinho na fisgada); no fim põe o excedente (acima de
## `BOT_FISH_SELL_KEEP` por tipo) na Casa de Leilões, barato. Estado no BotBrain (`fish_left`, `fish_at`).

## Decide começar uma pausa de pesca (TOWN_IDLE). true = começou (o brain fica nela).
static func maybe_start(brain: BotBrain, e: SimEntity, sim: WorldSim, def: MapDef) -> bool:
	if e.party_id >= 0 or brain.rng.randf() >= Balance.BOT_FISH_CHANCE:
		return false
	var at := shore_point(sim, e, def)
	if at == Vector3.INF:
		return false
	if FishingSystem.rod_tier(e) < 0:
		var rod: Array = Balance.FISH_RODS[0]
		if e.gold < int(rod[3]):
			return false
		e.gold -= int(rod[3])
		e.add_item(str(rod[0]), 1)
	brain.fish_left = Balance.BOT_FISH_CASTS
	brain.fish_at = at
	return true

## Ponto andável na margem do ponto de pesca mais perto (INF = nenhum ao alcance).
static func shore_point(sim: WorldSim, e: SimEntity, def: MapDef) -> Vector3:
	for sp in FishingSystem.spots_of(e.map_id):
		var c: Vector2 = sp["at"]
		var me := Vector2(e.position.x, e.position.z)
		if me.distance_to(c) - float(sp["radius"]) > Balance.BOT_FISH_RANGE:
			continue
		var base := (me - c).angle()
		for i in range(12):
			var a := base + (float(i + 1) / 2.0) * 0.5 * (1.0 if i % 2 == 0 else -1.0)
			var p2 := c + Vector2(cos(a), sin(a)) * (float(sp["radius"]) + Balance.FISH_NEAR * 0.5)
			var p := Vector3(p2.x, 0.0, p2.y)
			if MapGeometry.is_walkable(sim, p, def, 0.6):
				return p
	return Vector3.INF

## Um pensamento na pausa de pesca. true = tratou (o brain devolve o cmd).
static func step(brain: BotBrain, e: SimEntity, sim: WorldSim, cmd: InputCommand, dt: float) -> bool:
	if not e.fish_state.is_empty():
		return true                          # linha na água: parado (o FishingSystem cuida da fisgada)
	if brain.fish_left <= 0 or e.combat_timer > 0.0:
		finish(brain, e, sim)
		return false
	if Vector2(e.position.x - brain.fish_at.x, e.position.z - brain.fish_at.z).length() > 1.0:
		cmd.move = brain._steer(e, brain.fish_at, dt) * 0.8
		cmd.aim = brain.fish_at
		return true
	brain.fish_left -= 1
	if not FishingSystem.start(sim, e):
		brain.fish_left = 0
	return true

## Fim da pausa: excedente para o leilão.
static func finish(brain: BotBrain, e: SimEntity, sim: WorldSim) -> void:
	brain.fish_left = 0
	for iid in e.inventory.keys():
		var id := str(iid)
		if not (id.begins_with("fish_") or id.begins_with("junk_")) or id.ends_with("_l"):
			continue
		var extra := int(e.inventory[iid]) - Balance.BOT_FISH_SELL_KEEP
		if extra > 0:
			AuctionSystem.bot_sell(sim, e, id, extra)
