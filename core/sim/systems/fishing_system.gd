class_name FishingSystem
extends RefCounted
## Pesca (design/gdd/profissoes.md §3.1). Pontos em `MapsCatalog.FISHING[<mapa>]` ({at, radius, water, act}): perto da
## água (`radius + Balance.FISH_NEAR` do centro) com uma vara na bolsa, F lança; depois de FISH_WAIT_MIN..MAX s
## (× 1 − bônus da vara) vem "Fisgou!" e F nos próximos FISH_HOOK_WINDOW s puxa. F antes = assusta (recomeça a espera),
## depois = escapou. Bolsa cheia: o peixe cai no chão como saque (GDD §5). Andar, atacar, skill, dash, pulo, bloqueio, levar dano ou entrar em combate cancela.
## Estado só em `SimEntity.fish_state` ({spot, phase "wait"|"bite", t, hp}; fora do save). Eventos `Events.fishing_changed`.
## Bots: BotBrain chama `start`; o `update` puxa sozinho na fisgada (`Balance.BOT_FISH_HOOK_CHANCE`).

## Pontos de pesca do mapa (Array de dicionários; vazio = sem pesca).
static func spots_of(map_id: String) -> Array:
	return MapsCatalog.FISHING.get(map_id, [])

## Ponto de pesca ao alcance de `e` (ou {}).
static func spot_at(e: SimEntity) -> Dictionary:
	if e == null:
		return {}
	var best: Dictionary = {}
	var bd := INF
	for sp in spots_of(e.map_id):
		var c: Vector2 = sp["at"]
		var d := Vector2(e.position.x, e.position.z).distance_to(c) - float(sp["radius"])
		if d <= Balance.FISH_NEAR and d < bd:
			bd = d
			best = sp
	return best

## `e` está olhando para a água do ponto (frente · direção do centro > 0)?
static func facing_water(e: SimEntity, sp: Dictionary) -> bool:
	var c: Vector2 = sp["at"]
	var to := c - Vector2(e.position.x, e.position.z)
	return to.length_squared() < 0.01 or Vector2(sin(e.facing), cos(e.facing)).dot(to.normalized()) > 0.0

## F do jogador: pescar vence o NPC? Dentro do alcance de um ponto, olhando a água, e sem NPC a menos de
## `Balance.FISH_NPC_NEAR` m (`npc_d` = distância do NPC mais perto, INF = nenhum). Linha na água sempre vence.
static func prefers_fishing(e: SimEntity, npc_d: float) -> bool:
	if not e.fish_state.is_empty():
		return true
	var sp := spot_at(e)
	return not sp.is_empty() and facing_water(e, sp) and npc_d >= Balance.FISH_NPC_NEAR

## Índice em Balance.FISH_RODS da melhor vara na bolsa que o nível de Pesca deixa usar (-1 = nenhuma).
static func rod_tier(e: SimEntity) -> int:
	var lv := ProfessionSystem.level(e, "fishing")
	var best := -1
	for i in range(Balance.FISH_RODS.size()):
		var r: Array = Balance.FISH_RODS[i]
		if e.has_item(str(r[0])) and lv >= int(r[2]):
			best = i
	return best

## Nível de Pesca mínimo da água do ponto.
static func spot_level(sp: Dictionary) -> int:
	return int(Balance.FISH_ACT_PROF_LEVEL[clampi(int(sp["act"]), 1, FishingCatalog.ACTS.size()) - 1])

## Motivo para não poder lançar agora ("" = pode).
static func start_error(e: SimEntity) -> String:
	if e == null or not e.is_character() or not e.is_alive():
		return "-"
	if spot_at(e).is_empty():
		return "Nenhum ponto de pesca aqui"
	if rod_tier(e) < 0:
		return "Você precisa de uma vara de pesca (mercador)"
	var sp := spot_at(e)
	if str(sp["water"]) == "lava" and rod_tier(e) < Balance.FISH_LAVA_ROD_TIER:
		var top: Array = Balance.FISH_RODS[Balance.FISH_LAVA_ROD_TIER]
		return "Só a %s aguenta a lava (Pesca %d)" % [str(top[1]), int(top[2])]
	if ProfessionSystem.level(e, "fishing") < spot_level(sp):
		return "Pesca %d necessária para esta água" % spot_level(sp)
	if e.combat_timer > 0.0:
		return "Não dá para pescar em combate"
	return ""

## Lança a linha (desce do cavalo). Devolve true se começou.
static func start(sim: WorldSim, e: SimEntity) -> bool:
	var err := start_error(e)
	if err != "":
		if e == sim.player and err != "-":
			Events.post(&"notification", err)
		return false
	sim.dismount(e)
	var sp := spot_at(e)
	var c: Vector2 = sp["at"]
	e.face_towards(Vector3(c.x, 0.0, c.y))
	e.fish_state = {"spot": sp, "phase": "wait", "t": wait_time(sim, e), "hp": e.hp}
	Events.post(&"fishing_changed", e.id, "cast")
	return true

## Espera até a fisgada (GDD §4): rng(MIN, MAX) × (1 − bônus da vara).
static func wait_time(sim: WorldSim, e: SimEntity) -> float:
	var ti := rod_tier(e)
	var bonus := float(Balance.FISH_RODS[ti][4]) if ti >= 0 else 0.0
	return sim.rng.randf_range(Balance.FISH_WAIT_MIN, Balance.FISH_WAIT_MAX) * (1.0 - bonus)

## F com a linha na água: na fisgada puxa; antes assusta (recomeça).
static func press(sim: WorldSim, e: SimEntity) -> void:
	var st := e.fish_state
	if st.is_empty():
		start(sim, e)
		return
	if st["phase"] == "bite":
		catch(sim, e)
		return
	st["t"] = wait_time(sim, e)            # cedo demais: o peixe se assusta
	Events.post(&"fishing_changed", e.id, "early")
	if e == sim.player:
		Events.post(&"notification", "Cedo demais: o peixe se assustou")

static func stop(e: SimEntity, why: String) -> void:
	if e.fish_state.is_empty():
		return
	e.fish_state = {}
	Events.post(&"fishing_changed", e.id, why)

## Tick: cancelamentos, espera, janela da fisgada.
static func update(sim: WorldSim, e: SimEntity, cmd: InputCommand, action_cmd: InputCommand, dt: float) -> void:
	var st := e.fish_state
	if st.is_empty():
		return
	if not e.is_alive() or cmd.move.length_squared() > 0.04 or action_cmd.attack or action_cmd.skill_slot >= 0 or action_cmd.dash \
			or action_cmd.jump or cmd.block or e.mounted or e.hp < float(st["hp"]) - 0.5 or e.combat_timer > 0.0 or spot_at(e).is_empty():
		stop(e, "cancel")
		return
	st["t"] = float(st["t"]) - dt
	if float(st["t"]) > 0.0:
		return
	if st["phase"] == "wait":
		st["phase"] = "bite"
		st["t"] = Balance.FISH_HOOK_WINDOW
		Events.post(&"fishing_changed", e.id, "bite")
		if e.kind == SimEntity.Kind.BOT:
			if sim.rng.randf() < Balance.BOT_FISH_HOOK_CHANCE:
				catch(sim, e)
		return
	stop(e, "escaped")
	if e == sim.player:
		Events.post(&"notification", "O peixe escapou")

## Puxa: sorteia, entrega (bolsa cheia = cai no chão), XP de Pesca, título do peixe-lenda.
static func catch(sim: WorldSim, e: SimEntity) -> Dictionary:
	var sp: Dictionary = e.fish_state.get("spot", {})
	e.fish_state = {}
	if sp.is_empty():
		return {}
	var got := roll(sim.rng, e, sp)
	var item: String = got["item"]
	var n: int = int(got.get("count", 1))
	if item == "gold":
		e.gold += n
	elif item != "":
		_give(sim, e, item, n)
	if got.has("extra"):
		_give(sim, e, str(got["extra"]), 1)
	if got["cat"] == "legend":
		var legends: Array = ProfessionSystem.extra(e, "fishing", "legends", [])
		legends.append(int(sp["act"]))
		if e == sim.player:
			Events.post(&"notification", "Peixe-lenda! Título: %s" % FishingCatalog.LEGEND_TITLES[int(sp["act"])])
	ProfessionSystem.add_xp(sim, e, "fishing", int(Balance.PROF_XP_FISH[got["cat"]]), spot_level(sp))
	Events.post(&"fishing_changed", e.id, "caught")
	if e == sim.player and item == "gold":
		Events.post(&"notification", "Baú afundado: %d de ouro" % n)
	return got

static func _give(sim: WorldSim, e: SimEntity, item: String, n: int) -> void:
	if e.bag_full_for(item) and sim.maps.has(e.map_id):
		LootSystem.drop(sim.maps[e.map_id], e, 0, 0.8, item, n, 60.0, e.id, sim.time + Balance.LOOT_LOCK_TIME)
	else:
		e.add_item(item, n)

## Sorte da vara + nível acima da água (GDD §4, só para cima, teto FISH_LUCK_MAX).
static func luck(e: SimEntity, sp: Dictionary) -> float:
	var ti := rod_tier(e)
	var over := maxi(0, ProfessionSystem.level(e, "fishing") - spot_level(sp))
	return minf(Balance.FISH_LUCK_MAX, Balance.FISH_LUCK_PER_LEVEL * over + (float(Balance.FISH_RODS[ti][5]) if ti >= 0 else 0.0))

## Sorteio de uma fisgada (puro com o rng dado): {cat, item, count[, extra]}.
static func roll(rng: RandomNumberGenerator, e: SimEntity, sp: Dictionary) -> Dictionary:
	var act := clampi(int(sp["act"]), 1, FishingCatalog.ACTS.size())
	var water: String = sp["water"]
	var legends: Array = e.professions.get("fishing", {}).get("legends", []) if e.professions.get("fishing") is Dictionary else []
	if FishingCatalog.LEGEND_WATER.get(act) == water and not (act in legends) and rng.randf() < Balance.FISH_LEGEND_CHANCE:
		return {"cat": "legend", "item": FishingCatalog.fish_id(act, "l"), "count": 1}
	var k := 1.0 + luck(e, sp)
	var w: Dictionary = Balance.FISH_WEIGHTS
	var table := [["common", float(w["common"])], ["uncommon", float(w["uncommon"]) * k], ["rare", float(w["rare"]) * k],
		["junk", float(w["junk"])], ["chest", float(w["chest"]) * k]]
	var total := 0.0
	for t in table:
		total += float(t[1])
	var x := rng.randf() * total
	var cat := "common"
	for t in table:
		x -= float(t[1])
		if x <= 0.0:
			cat = t[0]
			break
	match cat:
		"uncommon":
			return {"cat": cat, "item": FishingCatalog.fish_id(act, "u"), "count": 1}
		"rare":
			return {"cat": cat, "item": FishingCatalog.fish_id(act, "r"), "count": 1}
		"junk":
			var js: Array = FishingCatalog.JUNK.keys()
			return {"cat": cat, "item": js[rng.randi() % js.size()], "count": 1}
		"chest":
			var g: Array = Balance.FISH_CHEST_GOLD[act - 1]
			var out := {"cat": cat, "item": "gold", "count": rng.randi_range(int(g[0]), int(g[1]))}
			if rng.randf() < Balance.FISH_CHEST_ITEM_CHANCE:
				var ps: Array = Balance.FISH_CHEST_POTIONS
				out["extra"] = ps[rng.randi() % ps.size()]
			return out
	var ck: String = FishingCatalog.WATER_COMMON.get(water, "c1")
	if ck == "mix":
		ck = "c1" if rng.randf() < 0.5 else "c2"
	return {"cat": "common", "item": FishingCatalog.fish_id(act, ck), "count": 1}

## Títulos de peixe-lenda já pescados (o último vale; prioridade mais baixa em `honor_title`).
static func legend_title(e: SimEntity) -> String:
	var f = e.professions.get("fishing")
	if not (f is Dictionary):
		return ""
	var legends: Array = f.get("legends", [])
	return str(FishingCatalog.LEGEND_TITLES.get(int(legends.back()), "")) if not legends.is_empty() else ""
