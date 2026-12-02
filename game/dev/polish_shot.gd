extends RefCounted
## Revisão do acabamento do Ato IV (GDD ato4-enxame-50-55 §7.4/§4.3):
## `-- --autostart=<c> --polish_shot=<pasta> [--polish_map=<id>] [--polish_dist=<m>]`.
## Em field_living (padrão), jogador imortal, monstros parados, câmera do jogo:
## a_elo.png (fios do elo de uma sinapse viva), b_feral.png / b_feral_close.png (sinapse morta: bando ferino),
## c_pulse_early/late/contrast/colorblind.png (Pulso do Coração avisado nas veias, carga 0,2 / 0,85, modos de contraste),
## d_tide.png (Maré Viva, metade E), e_fallback.png (o mesmo Pulso sem o shader: quadrados de reserva do BossSigView).
## Imprime POLISH_SHOT <foto> ... Só dev: os golpes são postos e tirados à mão em m["hazards"] (nunca caem) e a sinapse
## morre pelo WorldSim._kill (a apresentação normal nunca muda a sim).

const CS := preload("res://game/dev/creep_shot.gd")

static func run(runner: Node, main: Node, dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var mid := DevArgs.value("--polish_map", "field_living")
	var p: SimEntity = Sim.player
	p.brain = null
	Sim.sync()
	Sim._change_map(p, mid, GameData.maps[mid].spawn_point)
	await CS._wait(runner, p, 2.0)
	main.camera.distance = float(DevArgs.value("--polish_dist", "24"))
	await _elo(runner, main, dir, mid, p)
	await _warn(runner, main, dir, mid, p)
	runner.get_tree().quit()

## Sinapse viva com mais monstros ligados (o mapa pode estar enchendo: tenta por até 10 s).
static func _synapse(mid: String) -> SimEntity:
	var count := {}
	for e: SimEntity in Sim.maps[mid]["entities"]:
		if e.kind != SimEntity.Kind.MONSTER or not e.is_alive():
			continue
		for b in e.buffs:
			if b.get("id") == "elo" and b.has("aura_from"):
				count[int(b["aura_from"])] = int(count.get(int(b["aura_from"]), 0)) + 1
	var best: SimEntity = null
	var bn := 1
	for id in count:
		var s: SimEntity = Sim.entities.get(id)
		if s != null and s.is_alive() and int(count[id]) > bn and s.monster_def.aura.begins_with("synapse"):
			bn = count[id]
			best = s
	return best

## Centro do maior bando da facção (mais vizinhos a 10 m); INF = nenhum.
static func _pack(mid: String, faction: String) -> Vector3:
	var best := Vector3.INF
	var bn := 0
	var ents: Array = Sim.maps[mid]["entities"]
	for a: SimEntity in ents:
		if a.kind != SimEntity.Kind.MONSTER or not a.is_alive() or a.monster_def.faction != faction or not a.monster_def.creep_node.is_empty():
			continue
		var n := 0
		for b: SimEntity in ents:
			if b != a and b.kind == SimEntity.Kind.MONSTER and b.is_alive() and b.monster_def.faction == faction and b.position.distance_to(a.position) < 10.0:
				n += 1
		if n > bn:
			bn = n
			best = a.position + Vector3(2.5, 0, 0)
	return best

static func _elo(runner: Node, main: Node, dir: String, mid: String, p: SimEntity) -> void:
	var s: SimEntity = null
	for i in 20:
		Sim.sync()
		s = _synapse(mid)
		if s != null:
			break
		# ninguém ligado ainda: leva o jogador às sinapses (o mapa longe dele pode estar dormindo); no estágio 1 do mapa
		# não há sinapse (ninhada II+): põe uma no maior bando do enxame (só dev)
		var found := false
		for e: SimEntity in Sim.maps[mid]["entities"]:
			if e.is_alive() and e.monster_def != null and e.monster_def.aura.begins_with("synapse"):
				p.position = e.position + Vector3(7, 0, 7)
				found = true
				break
		if not found and i == 2:
			var at := _pack(mid, GameData.monsters["synapse_b2"].faction)
			if at != Vector3.INF:
				var ns: SimEntity = Sim.spawn_monster(GameData.monsters["synapse_b2"], mid, at)
				print("POLISH_SHOT sinapse posta em %s (id %d)" % [str(at), ns.id])
				p.position = at + Vector3(7, 0, 7)
		await CS._wait(runner, p, 0.5)
	if s == null:
		var syn := 0
		var linked := 0
		for e: SimEntity in Sim.maps[mid]["entities"]:
			if e.monster_def != null and e.monster_def.aura.begins_with("synapse"):
				syn += 1
			if e.buffs.any(func(b): return b.get("id") == "elo"):
				linked += 1
		push_error("POLISH_SHOT: %s sem sinapse ligada (sinapses=%d, com elo=%d)" % [mid, syn, linked])
		return
	p.position = s.position + Vector3(1.5, 0, 2.5)
	CS._freeze(mid)
	await CS._wait(runner, p, 1.5)
	await _snap(runner, main, dir.path_join("a_elo.png"))
	Sim.sync()
	p.position = s.position + Vector3(2, 0, 3)          # o bando no meio da foto
	Sim._kill(s, null)
	await CS._wait(runner, p, 0.5)
	await _snap(runner, main, dir.path_join("b_feral.png"))
	var d0: float = main.camera.distance
	main.camera.distance = 14.0
	await CS._wait(runner, p, 0.4)
	await _snap(runner, main, dir.path_join("b_feral_close.png"))
	main.camera.distance = d0

static func _warn(runner: Node, main: Node, dir: String, mid: String, p: SimEntity) -> void:
	Sim.sync()
	var node := CS._pick_node(mid, p.position)
	if node == null:
		push_error("POLISH_SHOT: %s sem nó vivo" % mid)
		return
	p.position = node.position + Vector3(5, 0, 6)
	CS._freeze(mid)
	await CS._wait(runner, p, 1.0)
	var m: Dictionary = Sim.maps[mid]
	var shots := [["c_pulse_early.png", 0.2, AccessSettings.Contrast.OFF], ["c_pulse_late.png", 0.85, AccessSettings.Contrast.OFF],
		["c_pulse_contrast.png", 0.6, AccessSettings.Contrast.HIGH], ["c_pulse_colorblind.png", 0.6, AccessSettings.Contrast.COLORBLIND]]
	var old := AccessSettings.contrast
	for sh in shots:
		AccessSettings.contrast = int(sh[2])
		_put(m, node, {"shape": "creep_all", "radius": 20.0}, float(sh[1]))
		await CS._wait(runner, p, 0.3)
		await _snap(runner, main, dir.path_join(str(sh[0])))
		_clear(m)
	AccessSettings.contrast = old
	_put(m, node, {"shape": "half", "half": "E", "on_creep": true, "tide": true, "radius": 20.0}, 0.6)
	await CS._wait(runner, p, 0.3)
	await _snap(runner, main, dir.path_join("d_tide.png"))
	_clear(m)
	var cv: CreepView = runner.get_tree().root.find_child("CreepView", true, false)
	if cv != null:                                    # reserva: sem plano da biomassa, o BossSigView volta aos quadrados
		cv.visible = false
		CreepView.shown_map = ""
		_put(m, node, {"shape": "creep_all", "radius": 20.0}, 0.6)
		await CS._wait(runner, p, 0.3)
		await _snap(runner, main, dir.path_join("e_fallback.png"))
		_clear(m)
		cv.visible = true
		CreepView.shown_map = mid

## Golpe avisado que nunca cai (at bem longe), com a carga `t` agora.
static func _put(m: Dictionary, owner: SimEntity, h: Dictionary, t: float) -> void:
	Sim.sync()
	var at: float = Sim.time + 600.0
	h.merge({"owner": owner.id, "pos": Vector3(owner.position.x, 0, owner.position.z), "at": at, "power": 0.0, "kind": SkillDef.Kind.MAGICAL,
		"effects": {}, "skill": "mob_mother_pulse", "polish_shot": true})
	BossSignatures.add_hazard(m, h, Sim.time)
	h["t0"] = at - 600.0 / (1.0 - t)

static func _clear(m: Dictionary) -> void:
	Sim.sync()
	m["hazards"] = (m.get("hazards", []) as Array).filter(func(h): return not h.get("polish_shot", false))

static func _snap(runner: Node, main: Node, path: String) -> void:
	var gi: Control = runner.get_tree().root.find_child("GuildInvite", true, false)
	if gi != null:
		gi.visible = false                             # convite da guilda tapava o meio da foto (só esconde)
	if main != null and main.hud != null:
		main.hud.windows_script.close_all()
	await runner.get_tree().process_frame
	await RenderingServer.frame_post_draw
	runner.get_viewport().get_texture().get_image().save_png(path)
	var th: EloThreads = runner.get_tree().root.find_child("EloThreads", true, false)
	var cv: CreepView = runner.get_tree().root.find_child("CreepView", true, false)
	var feral := 0
	for id in main.views:
		var v: EntityView = main.views[id]
		feral += 1 if v.feral_shown else 0
	print("POLISH_SHOT %s threads=%d warn=%d feral_views=%d contrast=%d" % [path, th.threads if th else -1, cv.warn_count if cv else -1, feral, AccessSettings.contrast])
