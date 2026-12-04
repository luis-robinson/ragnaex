class_name TierSystem
extends RefCounted
## Mapas congelados (design/gdd/desempenho-fps.md, Parte C): só roda o mapa do jogador e os que precisam rodar
## (`active_maps`: grupo do jogador, ...). Os outros param por inteiro (o laço do tick pula) depois de
## Balance.TIER_DEMOTE_S fora; ao voltar, `thaw` avança no máximo Balance.TIER_THAW_MAX_S numa passada só
## (spawners, loot, efeitos, recargas, vida dos monstros), sem XP nem viagem de bot.
## Liga com `sim.tiers_on` (o jogo liga; testes e servidor: desligado = tudo roda como antes).
## Estado no mapa (fora do save): m["frozen"], m["frozen_at"], m["active_at"], m["fresh"] (congelado no começo, nunca rodou).
## Uso: `TierSystem.refresh(sim)` (troca de mapa do jogador e a cada TIER_REFRESH_S; também traz bots, `pump_bots`);
## `TierSystem.frozen(m)` no tick. Começo do mundo: `TierSystem.boot(sim)` (o WorldSim chama no 1º tick com jogador) congela já
## o que não precisa rodar, marcado `m["fresh"]` (nunca rodou); o `thaw` desse mapa enche os spawners pelo tempo desde o começo
## (como se tivesse rodado) e espalha os bots pelos pontos de caça (`_spread_fresh`), o que o aquecimento fazia.

const THAW_STEP_S := 0.5          # passo do spawner no descongelar (o 1º enchimento põe um a cada 0,5 s)

## O mapa está parado (o tick pula).
static func frozen(m: Dictionary) -> bool:
	return bool(m.get("frozen", false))

## O mapa `map_id` está parado (falso se não existe ou se as camadas estão desligadas).
static func map_frozen(sim: WorldSim, map_id: String) -> bool:
	return sim.tiers_on and sim.maps.has(map_id) and frozen(sim.maps[map_id])

## Mapas que rodam agora: o do jogador e as exceções (grupo do jogador em outro mapa, ...).
static func active_maps(sim: WorldSim) -> Dictionary:
	var out := {}
	if sim.player == null:
		return out
	out[sim.player.map_id] = true
	if sim.player.party_id >= 0:
		for o: SimEntity in PartySystem.party_members(sim, sim.player):
			out[o.map_id] = true
	var wb_map := WorldBossSystem.event_map(sim)   # Chefe de Mundo avisado ou vivo: o mapa dele roda (bots vão lá, a vida conta)
	if wb_map != "":
		out[wb_map] = true
	return out

## Recalcula quem roda: mapa que precisa e está parado descongela; mapa fora há TIER_DEMOTE_S congela.
## `now` = congelar já o que está fora (troca de mapa do jogador não espera; usado só pelos testes).
static func refresh(sim: WorldSim, now := false) -> void:
	if not sim.tiers_on or sim.player == null:
		return
	var keep := active_maps(sim)
	pump_bots(sim)
	for map_id in sim.maps:
		var m: Dictionary = sim.maps[map_id]
		if keep.has(map_id):
			m["active_at"] = sim.time
			if frozen(m):
				thaw(sim, m)
		elif not frozen(m):
			if not m.has("active_at"):
				m["active_at"] = sim.time          # 1ª vez (boot): conta a folga a partir de agora
			if now or sim.time - float(m["active_at"]) >= Balance.TIER_DEMOTE_S:
				m["frozen"] = true
				m["frozen_at"] = sim.time

## Começo do mundo (novo ou carregado): congela agora todo mapa fora de `active_maps`, sem a folga de TIER_DEMOTE_S.
## Antes os ~66 mapas rodavam os primeiros 30 s (tick 15-21 ms, ~30 FPS); o que o aquecimento dava (spawners cheios,
## bots espalhados) sai no `thaw` do mapa `fresh`. Devolve quantos congelaram.
## Ex.: `sim.tiers_on = true; TierSystem.boot(sim)` (o tick faz isso sozinho com `sim.tier_boot_freeze`).
static func boot(sim: WorldSim) -> int:
	if not sim.tiers_on or sim.player == null:
		return 0
	var keep := active_maps(sim)
	var n := 0
	for map_id in sim.maps:
		var m: Dictionary = sim.maps[map_id]
		if keep.has(map_id):
			m["active_at"] = sim.time
		elif not frozen(m):
			m["frozen"] = true
			m["frozen_at"] = sim.time
			m["active_at"] = sim.time
			m["fresh"] = true
			n += 1
	return n

## Bots que saem do mapa do jogador para um congelado não voltariam (decisão do usuário 2026-11-30: trazer de volta).
## Se o mapa do jogador tem menos bots que o normal dele (`bot_population`, fora o grupo do jogador), um bot da faixa
## que está num mapa congelado com portal para cá entra por esse portal, onde quem atravessa chega.
## Um por recálculo no máximo (Balance.TIER_PUMP_PER_REFRESH). Devolve quantos entraram.
static func pump_bots(sim: WorldSim) -> int:
	var focus: String = sim.player.map_id
	var def: MapDef = sim.maps[focus]["def"]
	if def.bot_population <= 0:
		return 0
	var have := 0
	for e: SimEntity in sim.maps[focus]["entities"]:
		if e.kind == SimEntity.Kind.BOT and e.is_alive() and not sim.same_party(e, sim.player):
			have += 1
	var want := mini(def.bot_population - have, Balance.TIER_PUMP_PER_REFRESH)
	if want <= 0:
		return 0
	var band := BotBandSystem.spawn_levels(def)
	var picks: Array = []                         # [bot, chegada]
	for map_id in sim.maps:
		var m: Dictionary = sim.maps[map_id]
		if map_id == focus or not frozen(m):
			continue
		var arrive := Vector3.INF
		for po: Dictionary in (m["def"] as MapDef).portals:
			if str(po.get("target_map", "")) == focus:
				arrive = po["target_pos"]
				break
		if arrive == Vector3.INF:
			continue                              # sem portal para cá: não é vizinho
		for e: SimEntity in m["entities"]:
			if e.kind == SimEntity.Kind.BOT and e.is_alive() and e.party_id < 0 and e.level >= band.x and e.level <= band.y:
				picks.append([e, arrive])
	var moved := 0
	while moved < want and not picks.is_empty():
		var i := sim.rng.randi() % picks.size()
		var bot: SimEntity = picks[i][0]
		sim._pending_map_changes.append({"e": bot, "map": focus, "pos": MapGeometry.random_walkable(sim, def, picks[i][1], 2.0)})
		picks.remove_at(i)
		moved += 1
	return moved

## Volta a rodar com o avanço curto: t = min(tempo parado, TIER_THAW_MAX_S). Uma passada, sem ticks de recuperação.
static func thaw(sim: WorldSim, m: Dictionary) -> void:
	var t := minf(sim.time - float(m.get("frozen_at", sim.time)), Balance.TIER_THAW_MAX_S)
	m["frozen"] = false
	m.erase("frozen_at")
	if m.get("fresh", false):
		m.erase("fresh")
		_spread_fresh(sim, m)
	if t <= 0.0:
		return
	# chão: o que vence some, o resto desconta; avisos de chefe e projéteis em voo não ficam para disparar todos juntos
	var loot: Array = m["loot"]
	for l in loot.duplicate():
		l["timer"] = float(l["timer"]) - t
		if float(l["timer"]) <= 0.0:
			loot.erase(l)
	m["projectiles"] = []
	m["hazards"] = []
	# gente: efeitos e recargas descontam t; monstro solta o alvo e volta cheio; personagem regenera fora de combate
	for e: SimEntity in m["entities"]:
		if not e.is_alive():
			continue
		_age_effects(e.buffs, t)
		_age_effects(e.debuffs, t)
		for k in e.cooldowns.keys():
			e.cooldowns[k] = maxf(0.0, float(e.cooldowns[k]) - t)
		e.combat_timer = maxf(0.0, e.combat_timer - t)
		if e.kind == SimEntity.Kind.MONSTER:
			e.aggro_target = -1
			e.hp = e.stats.max_hp
			e.mp = e.stats.max_mp
		elif e.is_character():
			e.hp = minf(e.stats.max_hp, e.hp + e.stats.max_hp * Balance.REGEN_HP_PCT * t)
			e.mp = minf(e.stats.max_mp, e.mp + (e.stats.max_mp * Balance.REGEN_MP_PCT + Balance.REGEN_MP_FLAT) * t)
	# spawners: a mesma regra do tick, em passos curtos (escolta, conquista e biomassa valem igual)
	var steps := int(ceil(t / THAW_STEP_S))
	for i in steps:
		MobSystem.update_spawners(sim, m, THAW_STEP_S)

## Mapa congelado no começo (nunca rodou): os bots ainda estão onde nasceram (no campo, a até 10 m do spawn_point).
## Cada um vai para um ponto de caça sorteado (spawner do mapa, como o BotBrain escolhe ao procurar), o que os 30 s de
## aquecimento faziam (sim_probe --spread: 95% saíam do lugar). Povoado e mapa sem spawner: ficam (já nascem espalhados).
static func _spread_fresh(sim: WorldSim, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	if def.is_town or def.spawners.is_empty():
		return
	for e: SimEntity in m["entities"]:
		if e.kind != SimEntity.Kind.BOT or not e.is_alive() or e.party_id >= 0:
			continue
		var sp: Dictionary = def.spawners[sim.rng.randi() % def.spawners.size()]
		e.position = MapGeometry.random_walkable(sim, def, sp["pos"], float(sp.get("radius", 6.0)))

## Buffs/debuffs com "remaining": descontam t; o que acaba sai (sem gatilho de fim: o mapa estava parado).
static func _age_effects(list: Array, t: float) -> void:
	for i in range(list.size() - 1, -1, -1):
		var b: Dictionary = list[i]
		if b.has("remaining"):
			b["remaining"] = float(b["remaining"]) - t
			if float(b["remaining"]) <= 0.0:
				list.remove_at(i)
