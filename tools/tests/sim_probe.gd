extends Node
## Sonda de custo da simulação (sem tela, sem bonecos): o mundo inteiro como no jogo (todos os mapas, bots, jogador na
## cidade parado), semente fixa, N ticks de 1/60 s. Imprime ms/tick (média, p95) e uma soma de conferência do estado:
## otimização da sim que não muda comportamento tem de dar a MESMA soma antes e depois.
##   godot --headless --path . tools/tests/sim_probe.tscn -- [--ticks=1200] [--warm=300] [--phases] [--at=x,z] [--map=<id>] [--suite] [--census] [--hops]
## --boot_tiers: o aquecimento com o começo do jogo (longe congelado no 1º tick; no fim, cada mapa descongela como numa visita);
##   com --spread mostra se o mundo descongelado fica como o aquecido (bots espalhados, monstros vivos).
## --hops: registra cada troca de mapa dos bots (HOP, com `how=portal|death|recall` e o ponto de saída) e conta idas e voltas
## A->B->A em menos de HOP_BOUNCE_S (`bounces`); `portal_bounces` = só as com as duas trocas por portal (vai-e-volta de portal;
## morreu/voltou com G e saiu de novo é rotina, não conta).
## --tribute_test: soma o mapa tribute_probe (2 altares + ondas, TributeFixtures) com o medidor em --tribute=60 (fase `tribute`).
## --census também imprime KILLS <mapa> (monstros mortos por minuto; ato5 §15 #10) e TRIBUTE <mapa> (média, máximo, min >= 50,
##   altares quebrados por hora) + TRIBUTE arautos (chamadas por hora). --no_tribute_ai = bots sem as regras do Ato V (A/B).
## --creep_test: soma o mapa creep_probe (2 nós de teste, CreepFixtures) para medir a fase `creep`.
## --rift=<fenda> [--rift_level=25]: jogador 60 + 4 bots do grupo dentro da Fenda cheia (AC8: <= 10 ms/tick); --at=x,z põe o
##   jogador num salão (o grupo segue e briga).
## --phases liga o Sim.profile (ms/tick por fase; o próprio perfil custa um pouco).

const DT := 1.0 / 60.0

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	seed(4242)
	Sim.rng.seed = 1337
	if DevArgs.has("--creep_test"):          # Ato IV: mapa de laboratório com 2 nós de teste + enxame (fase `creep` com --phases --map=creep_probe)
		CreepFixtures.install(GameData)
		GameData.maps["creep_probe"] = CreepFixtures.lab("creep_probe", [Vector3(-18, 0, 2), Vector3(14, 0, 2)],
			[{"monster_id": "test_swarm_mob", "pos": Vector3(0, 0, 2), "radius": 20.0, "count": 12, "respawn": 10.0}])
	if DevArgs.has("--tribute_test"):        # Ato V: mapa de laboratório com Tributo (fase `tribute` com --phases --map=tribute_probe)
		TributeFixtures.install(GameData)
		GameData.maps["tribute_probe"] = TributeFixtures.lab_field("tribute_probe")
	for mid in GameData.maps:
		Sim.load_map(GameData.maps[mid])
	if DevArgs.has("--tribute_test"):
		Sim.tribute_set("tribute_probe", float(DevArgs.value("--tribute", "60")))
	Events.entity_died.connect(_on_died)
	Events.tribute_herald.connect(func(_m): _herald_calls += 1 if _counting else 0)
	var suite := DevArgs.has("--suite")       # o mundo do teste longo do run_tests (bots no ponto de entrada, classes em rodízio)
	var town := GameData.town_map_id()
	var map_id := DevArgs.value("--map", town)
	var p: SimEntity
	if suite:
		p = Sim.spawn_player(GameData.classes["berserker"], "Tester", town)
		_populate_suite()
	else:
		_populate_bots()
		p = Sim.spawn_player(GameData.classes["paladin"], "Sonda", town)
	if map_id != town:
		Sim._change_map(p, map_id, GameData.maps[map_id].spawn_point)
		Sim._process_map_changes()
	if DevArgs.flag("--rift"):                # Fenda do 60 (GDD fim-de-jogo-60 AC8): jogador 60 + 4 bots do grupo numa Fenda cheia do nível --rift_level
		var rid := DevArgs.value("--rift")
		p.level = Balance.MAX_LEVEL
		p.recompute_stats()
		var mates: Array = []
		for c in ["paladin", "bishop", "elementalist", "ranger"]:
			mates.append(Sim.spawn_bot(GameData.classes[c], "Fendeiro_" + c, p.map_id, p.position + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), Balance.MAX_LEVEL))
		ArenaSystem._form_party(Sim, p, mates)
		RiftSystem.start(Sim, p, rid, maxi(1, int(DevArgs.value("--rift_level", "25"))))
		map_id = rid
		var mobs := (Sim.maps[rid]["entities"] as Array).filter(func(x: SimEntity): return x.kind == SimEntity.Kind.MONSTER).size()
		print("RIFT %s level=%d monstros=%d quests=%d" % [rid, int(Sim.rift_run["level"]), mobs, (Sim.rift_run["quests"] as Array).size()])
	if DevArgs.flag("--at"):
		var xz := DevArgs.value("--at").split(",")
		p.position = Vector3(float(xz[0]), 0, float(xz[1]))
	elif not suite:
		p.position = GameData.maps[map_id].town_center if GameData.maps[map_id].is_town else p.position
	p.hp = p.stats.max_hp * 1000.0          # o jogador parado não morre (estado estável para comparar)
	var warm := int(DevArgs.value("--warm", "300"))
	var n := int(DevArgs.value("--ticks", "1200"))
	# Ato V (GDD ato5 §11.4): `--map=<campo> --tribute=60` põe o medidor do mapa real nesse valor antes e depois do aquecimento
	var trib_map := map_id if not DevArgs.has("--tribute_test") and DevArgs.value("--tribute", "") != "" and not Sim.tribute_of(map_id).is_empty() else ""
	if trib_map != "":
		Sim.tribute_set(trib_map, float(DevArgs.value("--tribute")))
	if DevArgs.has("--spread"):
		_spread("antes")
	if DevArgs.has("--boot_tiers"):          # começo como no jogo: o 1º tick congela o longe (TierSystem.boot); no fim do aquecimento descongela tudo
		Sim.tiers_on = true
	for i in warm:
		Sim.tick(DT)
	if DevArgs.has("--boot_tiers"):
		for mid in Sim.maps:
			if TierSystem.frozen(Sim.maps[mid]):
				TierSystem.thaw(Sim, Sim.maps[mid])     # como se o jogador visitasse cada um (avanço = o aquecimento)
		Sim.tiers_on = false
	if DevArgs.has("--spread"):
		_spread("depois")
	if trib_map != "":
		Sim.tribute_set(trib_map, float(DevArgs.value("--tribute")))
		print("TRIBUTE_SET %s %.0f" % [trib_map, float(Sim.tribute_of(trib_map).get("level", 0.0))])
	BotSwarm.enabled = not DevArgs.has("--no_swarm")      # A/B do WP9 (bots do Ato IV)
	BotTribute.enabled = not DevArgs.has("--no_tribute_ai")     # A/B do WP9 do Ato V (bots do Tributo)
	if DevArgs.has("--tiers"):              # mapas longe congelados (TierSystem), já de cara: mede o tick como no jogo
		Sim.tiers_on = true
		TierSystem.refresh(Sim, true)
	Sim.profile = DevArgs.has("--phases")
	Sim.prof.clear()
	_kills.clear()
	_counting = true
	var hops := DevArgs.has("--hops")
	var census := DevArgs.has("--census")
	if hops:
		_watch_hops()
	var times: Array[float] = []
	var t_all := Time.get_ticks_usec()
	for i in n:
		var t0 := Time.get_ticks_usec()
		Sim.tick(DT)
		if hops:
			_watch_hops()
		if census and i % CENSUS_EVERY == 0:
			_band_sample()
		times.append(float(Time.get_ticks_usec() - t0))
	var total := float(Time.get_ticks_usec() - t_all)
	times.sort()
	print("SIM ticks=%d avg_ms=%.3f p50_ms=%.3f p95_ms=%.3f max_ms=%.3f" % [n, total / n / 1000.0, times[n / 2] / 1000.0,
		times[int(n * 0.95)] / 1000.0, times[n - 1] / 1000.0])
	if Sim.profile:
		var keys: Array = Sim.prof.keys()
		keys.sort_custom(func(a, b): return Sim.prof[a] > Sim.prof[b])
		for k in keys.slice(0, 60):
			print("SIM   %-24s %.3f ms/tick" % [k, Sim.prof[k] / n / 1000.0])
		if Sim.prof.has("tribute"):
			print("SIM tribute_phase %.4f ms/tick (Tributo, todos os mapas; alvo <= 0,1)" % [Sim.prof["tribute"] / n / 1000.0])
		if Sim.prof.has("creep"):
			print("SIM creep_phase %.4f ms/tick (biomassa, todos os mapas)" % [Sim.prof["creep"] / n / 1000.0])
	var frozen_n := 0
	for mid in Sim.maps:
		frozen_n += 1 if TierSystem.frozen(Sim.maps[mid]) else 0
	print("TIERS rodando=%d congelados=%d ms=%.3f" % [Sim.maps.size() - frozen_n, frozen_n, total / n / 1000.0])
	print("SIM checksum=%s alive=%d" % [_checksum(), Sim.entities.values().filter(func(e): return e.is_alive()).size()])
	if DevArgs.has("--census"):               # por mapa: entidades por tipo, monstros dormindo, loot no chão
		for mid in Sim.maps:
			var m: Dictionary = Sim.maps[mid]
			var c := [0, 0, 0, 0, 0]
			var asleep := 0
			for e in m["entities"]:
				c[e.kind] += 1
				if e.dormant:
					asleep += 1
			print("SIM   %-18s n=%d bots=%d mobs=%d (dormindo %d) npcs=%d summons=%d loot=%d proj=%d estado=%s" % [mid, m["entities"].size(), c[1], c[2], asleep, c[3], c[4],
				m["loot"].size(), m["projectiles"].size(), "congelado" if TierSystem.frozen(m) else "rodando"])
			_band_line(mid, m)
		_band_report()
		_creep_report(n)
		_kills_report(n)
	if hops:
		_hop_report()
	get_tree().quit()

## --spread: bots fora de povoado ainda colados no ponto onde nasceram (a <= 12 m do spawn_point do mapa), antes e depois
## do aquecimento (--warm); mostra o quanto o começo espalha os bots (mapas congelados de cara não espalham).
func _spread(tag: String) -> void:
	var near := 0
	var total := 0
	var mobs := 0
	for mid in Sim.maps:
		var m: Dictionary = Sim.maps[mid]
		var def: MapDef = m["def"]
		for e: SimEntity in m["entities"]:
			if e.kind == SimEntity.Kind.MONSTER and e.is_alive():
				mobs += 1
			if def.is_town or e.kind != SimEntity.Kind.BOT or e == Sim.player:
				continue
			total += 1
			if e.position.distance_to(def.spawn_point) <= 12.0:
				near += 1
	print("SPREAD %s bots_fora_de_povoado=%d colados=%d (%.0f%%) monstros_vivos=%d" % [tag, total, near, 100.0 * near / maxi(1, total), mobs])

## Como o trecho "simulação longa" do run_tests: classes em rodízio, nível da faixa do mapa, todos no ponto de entrada.
func _populate_suite() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var names: Array = GameData.bot_names.duplicate()
	var classes: Array = GameData.class_list()
	var k := 0
	for mid in GameData.maps:
		var md: MapDef = GameData.maps[mid]
		for i in range(md.bot_population):
			var lv := rng.randi_range(md.level_range.x, md.level_range.y)
			Sim.spawn_bot(classes[k % classes.size()], names[k % names.size()], mid, Sim.random_walkable(md, md.spawn_point, 6.0), lv)
			k += 1

## Mesmo sorteio do main._populate_bots, com semente fixa.
func _populate_bots() -> void:
	var names: Array = GameData.bot_names.duplicate()
	names.shuffle()
	var classes: Array = GameData.class_list()
	var k := 0
	for mid in GameData.maps:
		var md: MapDef = GameData.maps[mid]
		for i in range(md.bot_population):
			var cls: ClassDef = classes[randi() % classes.size()]
			var band := BotBandSystem.spawn_levels(md)        # cidade também nasce na faixa dela (antes: 1-30 em Aldara)
			var lv := randi_range(band.x, band.y)
			var pos := Sim.random_walkable(md, md.spawn_point, 10.0)
			if md.is_town:                                     # espalhados pelos pontos de encontro, não todos na praça
				pos = Sim.random_walkable(md, BotBandSystem.spawn_spot(md, i), 2.0)
			Sim.spawn_bot(cls, names[k % names.size()], mid, pos, lv)
			k += 1

func _checksum() -> String:
	var ids: Array = Sim.entities.keys()
	ids.sort()
	var parts := PackedStringArray()
	for id in ids:
		var e: SimEntity = Sim.entities[id]
		parts.append("%d:%s:%.3f,%.3f:%.2f:%d" % [id, e.map_id, e.position.x, e.position.z, e.hp, e.level])
	return "%08x n=%d" % ["|".join(parts).hash(), ids.size()]

const HOP_BOUNCE_S := 60.0
var _hop_last := {}      # id do bot -> [mapa, hora da chegada, mapa anterior]
var _hop_count := {}
var _hop_bounces := 0
var _hop_portal_bounces := 0     # ida e volta com as duas trocas por portal (sem morte/volta G no meio): o vai-e-volta de verdade
var _hop_prev := {}      # id -> [posição, morto, conjurando a volta] no passo anterior (como trocou de mapa)

func _watch_hops() -> void:
	for e: SimEntity in Sim.entities.values():
		if e.kind != SimEntity.Kind.BOT:
			continue
		var last: Array = _hop_last.get(e.id, [])
		if last.is_empty():
			_hop_last[e.id] = [e.map_id, Sim.time, "", ""]
			continue
		if last[0] == e.map_id:
			_hop_prev[e.id] = [e.position, e.state == SimEntity.State.DEAD, e.recall_left > 0.0]
			continue
		var pv: Array = _hop_prev.get(e.id, [Vector3.ZERO, false, false])
		var how := "death" if pv[1] else ("recall" if pv[2] else "portal")
		_hop_prev[e.id] = [e.position, e.state == SimEntity.State.DEAD, e.recall_left > 0.0]
		var b: BotBrain = e.brain
		var lead: SimEntity = Sim.party_leader(e) if e.party_id >= 0 else null
		var bounce: bool = e.map_id == last[2] and Sim.time - float(last[1]) < HOP_BOUNCE_S
		var pbounce: bool = bounce and how == "portal" and str(last[3]) == "portal"
		if bounce:
			_hop_bounces += 1
		if pbounce:
			_hop_portal_bounces += 1
		_hop_count[e.id] = int(_hop_count.get(e.id, 0)) + 1
		print("HOP t=%.1f id=%d lv=%d %s->%s stay=%.1f how=%s from=%.0f,%.0f state=%s dest=%s party=%s%s" % [Sim.time, e.id, e.level, last[0], e.map_id,
			Sim.time - float(last[1]), how, (pv[0] as Vector3).x, (pv[0] as Vector3).z,
			BotBrain.S.keys()[b.state] if b else "?", b.dest_map if b else "?",
			("lead" if lead == e else "follow:%d@%s" % [lead.id, lead.map_id]) if lead else "-", (" BOUNCE_PORTAL" if pbounce else " BOUNCE") if bounce else ""])
		_hop_last[e.id] = [e.map_id, Sim.time, last[0], how]

func _hop_report() -> void:
	var tot := 0
	var worst := 0
	for id in _hop_count:
		tot += int(_hop_count[id])
		worst = maxi(worst, int(_hop_count[id]))
	print("HOPS total=%d bots_moved=%d worst_bot=%d bounces=%d portal_bounces=%d (A->B->A < %.0f s; portal = as duas trocas por portal)" % [tot, _hop_count.size(), worst, _hop_bounces, _hop_portal_bounces, HOP_BOUNCE_S])

## (--census também imprime CREEP <mapa>: % de amostras de bot na biomassa e nós mortos por hora; _creep_report.)
## Censo por faixa: bots do mapa por faixa de nível (1-10, 11-20, 21-30, 31-40, 41+), quantos acima da faixa do mapa
## (> level_range.y + BOT_BAND_SLACK) e quantos parados a menos de BOT_SQUARE_RADIUS do centro (a praça).
func _band_line(mid: String, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	var b := [0, 0, 0, 0, 0]
	var above := 0
	var square := 0
	var n := 0
	for e: SimEntity in m["entities"]:
		if e.kind != SimEntity.Kind.BOT:
			continue
		n += 1
		b[clampi((e.level - 1) / 10, 0, 4)] += 1
		if e.level > def.level_range.y + Balance.BOT_BAND_SLACK:
			above += 1
		if (def.is_town or def.hub) and e.position.distance_to(def.town_center) < Balance.BOT_SQUARE_RADIUS:
			square += 1
	if n > 0:
		print("BAND  %-18s faixa=%d-%d bots=%d  1-10=%d 11-20=%d 21-30=%d 31-40=%d 41+=%d  acima=%d praca=%d" % [mid, def.level_range.x, def.level_range.y,
			n, b[0], b[1], b[2], b[3], b[4], above, square])

const CENSUS_EVERY := 600       # ticks entre amostras do censo por faixa (10 s)
var _samples := 0
var _acc := {}                  # mapa -> [bots, acima da faixa, na praça, máx. na praça]

func _band_sample() -> void:
	_samples += 1
	for mid in Sim.maps:
		var m: Dictionary = Sim.maps[mid]
		var def: MapDef = m["def"]
		var a: Array = _acc.get(mid, [0, 0, 0, 0])
		var sq := 0
		for e: SimEntity in m["entities"]:
			if e.kind != SimEntity.Kind.BOT:
				continue
			a[0] += 1
			if e.level > def.level_range.y + Balance.BOT_BAND_SLACK:
				a[1] += 1
			if (def.is_town or def.hub) and e.position.distance_to(def.town_center) < Balance.BOT_SQUARE_RADIUS:
				sq += 1
		a[2] += sq
		a[3] = maxi(a[3], sq)
		_acc[mid] = a
		if m.has("creep"):
			_creep_sample(mid, m)
		if m.has("tribute"):
			var ta: Array = _trib_acc.get(mid, [0, 0.0, 0.0, 0])
			var lv: float = m["tribute"]["level"]
			ta[0] += 1
			ta[1] += lv
			ta[2] = maxf(ta[2], lv)
			ta[3] += 1 if lv >= 50.0 else 0
			_trib_acc[mid] = ta

## Biomassa (Ato IV §7.3, WP9): bots em cima dela (todas as amostras e só fora de luta) e nós mortos (o registro do nó
## morto fica enquanto a biomassa recua, CREEP_RECEDE_CELLS, bem mais que CENSUS_EVERY: a amostra não perde nenhum).
var _creep_acc := {}            # mapa -> [amostras de bot, na biomassa, fora de luta, fora de luta na biomassa]
var _creep_dead := {}           # mapa -> {id do nó morto: true}

func _creep_sample(mid: String, m: Dictionary) -> void:
	var a: Array = _creep_acc.get(mid, [0, 0, 0, 0])
	for e: SimEntity in m["entities"]:
		if e.kind != SimEntity.Kind.BOT or not e.is_alive():
			continue
		var on := CreepSystem.creep_on(m, e.position)
		a[0] += 1
		a[1] += 1 if on else 0
		if e.combat_timer <= 0.0:
			a[2] += 1
			a[3] += 1 if on else 0
	_creep_acc[mid] = a
	var dead: Dictionary = _creep_dead.get(mid, {})
	var nodes: Dictionary = m["creep"]["nodes"]
	for id in nodes:
		if not bool(nodes[id]["alive"]):
			dead[id] = true
	_creep_dead[mid] = dead

func _creep_report(ticks: int) -> void:
	var hours: float = maxf(ticks * DT / 3600.0, 0.0001)
	for mid in Sim.maps:
		if not Sim.maps[mid].has("creep"):
			continue
		var a: Array = _creep_acc.get(mid, [0, 0, 0, 0])
		print("CREEP %-18s amostras_bot=%d na_biomassa=%.0f%% fora_de_luta=%.0f%% (alvo < 25%%) nos_mortos=%d nos_por_hora=%.1f jogador=%s" % [mid, a[0],
			100.0 * a[1] / maxi(1, a[0]), 100.0 * a[3] / maxi(1, a[2]), (_creep_dead.get(mid, {}) as Dictionary).size(),
			(_creep_dead.get(mid, {}) as Dictionary).size() / hours, "sim" if Sim.player != null and Sim.player.map_id == mid else "não"])

## Médias das amostras: bots no mapa, % acima da faixa, bots na praça (média e pico).
func _band_report() -> void:
	for mid in _acc:
		var a: Array = _acc[mid]
		if a[0] == 0:
			continue
		print("BANDAVG %-18s amostras=%d bots=%.1f acima=%.0f%% praca=%.1f praca_max=%d" % [mid, _samples, float(a[0]) / _samples,
			100.0 * a[1] / a[0], float(a[2]) / _samples, a[3]])

## Abates por mapa (ato5 §15 #10): monstros mortos por minuto durante a medida, e o Tributo amostrado no censo.
var _kills := {}
var _counting := false
var _trib_acc := {}             # mapa -> [amostras, soma do nível, máximo, amostras >= 50]
var _herald_calls := 0
var _altars := {}               # mapa -> altares quebrados durante a medida

func _on_died(id: int, _killer: int) -> void:
	if not _counting:
		return
	var e: SimEntity = Sim.entities.get(id)
	if e != null and e.kind == SimEntity.Kind.MONSTER and not e.is_dummy():
		_kills[e.map_id] = int(_kills.get(e.map_id, 0)) + 1
		if BotTribute.is_altar(e):
			_altars[e.map_id] = int(_altars.get(e.map_id, 0)) + 1

func _kills_report(ticks: int) -> void:
	var mins: float = maxf(ticks * DT / 60.0, 0.0001)
	var ids: Array = _kills.keys()
	ids.sort()
	for mid in ids:
		print("KILLS %-18s abates=%d por_min=%.2f jogador=%s" % [mid, int(_kills[mid]), int(_kills[mid]) / mins,
			"sim" if Sim.player != null and Sim.player.map_id == mid else "não"])
	for mid in _trib_acc:
		var a: Array = _trib_acc[mid]
		print("TRIBUTE %-18s media=%.1f max=%.1f min_50=%.1f altares=%d por_hora=%.1f amostras=%d (alvo sem jogador: media < 35)" % [mid, a[1] / maxi(1, a[0]), a[2],
			a[3] * CENSUS_EVERY * DT / 60.0, int(_altars.get(mid, 0)), int(_altars.get(mid, 0)) / maxf(ticks * DT / 3600.0, 0.0001), a[0]])
	if not _trib_acc.is_empty():
		print("TRIBUTE arautos=%d por_hora=%.1f (alvo sem jogador: 0)" % [_herald_calls, _herald_calls / maxf(ticks * DT / 3600.0, 0.0001)])
