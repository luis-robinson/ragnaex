extends RefCounted
## Revisão da biomassa no chão (CreepView, GDD ato4-enxame-50-55 §7.4):
## `-- --autostart=<c> --creep_shot=<pasta> [--creep_map=<id>,...] [--creep_dist=<m>] [--creep_speed=<x>]`.
## Para cada mapa (padrão field_living, hive_core, dg_brood): jogador imortal na beira da biomassa do nó mais perto da
## chegada, monstros parados, câmera do jogo. Grava <pasta>/<mapa>_a_spread.png (cheio), _b_contrast.png (alto contraste),
## mata os nós a até 45 m e acelera o tempo (--creep_speed, padrão 8): _c_receding.png (recuando), _d_receded.png (limpo) e,
## quando o nó renasce à vista, _e_regrow.png (crescendo de novo). Imprime CREEP_SHOT <foto> cells=<casas com biomassa>
## updates=<subidas de textura>. Só dev: mata pelo WorldSim._kill (a apresentação normal nunca muda a sim).

const KILL_R := 45.0

static func run(runner: Node, main: Node, dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var maps := DevArgs.value("--creep_map", "field_living,hive_core,dg_brood").split(",", false)
	var speed := float(DevArgs.value("--creep_speed", "8"))
	var p: SimEntity = Sim.player
	p.brain = null
	for mid in maps:
		if not GameData.maps.has(mid):
			push_error("CREEP_SHOT: mapa %s não existe" % mid)
			continue
		await _one(runner, main, dir, mid, speed, p)
	runner.set_time_scale(1.0)
	Engine.max_physics_steps_per_frame = 8
	runner.get_tree().quit()

static func _one(runner: Node, main: Node, dir: String, mid: String, speed: float, p: SimEntity) -> void:
	Sim.sync()
	var def: MapDef = GameData.maps[mid]
	Sim._change_map(p, mid, def.spawn_point)
	await _wait(runner, p, 2.0)
	var grid: Dictionary = Sim.creep_grid(mid)
	if grid.is_empty():
		push_error("CREEP_SHOT: %s sem biomassa" % mid)
		return
	var node := _pick_node(mid, def.spawn_point)
	var tries := 0
	while node == null and tries < 20:                   # mapa que acabou de descongelar: os spawners enchem no próximo tick
		await _wait(runner, p, 0.5)
		node = _pick_node(mid, def.spawn_point)
		tries += 1
	if node == null:
		var n_nodes := 0
		for e: SimEntity in Sim.maps[mid]["entities"]:
			if e.monster_def != null and not e.monster_def.creep_node.is_empty():
				n_nodes += 1
		push_error("CREEP_SHOT: %s sem nó vivo (nós=%d, registros=%d)" % [mid, n_nodes, (grid["nodes"] as Dictionary).size()])
		return
	var r: float = float(node.monster_def.creep_node.get("radius", 18.0))
	if not node.spawner_ref.is_empty():
		r = float((node.spawner_ref["def"] as Dictionary).get("creep_radius", r))
	var dir_out := (def.spawn_point - node.position)
	dir_out.y = 0.0
	dir_out = dir_out.normalized() if dir_out.length() > 0.5 else Vector3(0, 0, 1)
	var at: Vector3 = node.position + dir_out * maxf(4.0, r * 0.75)
	if DevArgs.flag("--creep_at"):
		var xz := DevArgs.value("--creep_at").split(",")
		at = Vector3(float(xz[0]), 0, float(xz[1]))
	p.position = at
	_freeze(mid)
	main.camera.distance = float(DevArgs.value("--creep_dist", "24"))
	await _wait(runner, p, 1.5)
	await _snap(runner, dir.path_join("%s_a_spread.png" % mid), mid)
	var old := AccessSettings.contrast
	AccessSettings.contrast = AccessSettings.Contrast.HIGH
	await _wait(runner, p, 0.3)
	await _snap(runner, dir.path_join("%s_b_contrast.png" % mid), mid)
	AccessSettings.contrast = old
	Sim.sync()
	var killed: Array[Vector3] = []
	for e: SimEntity in (Sim.maps[mid]["entities"] as Array).duplicate():
		if e.is_alive() and e.monster_def != null and not e.monster_def.creep_node.is_empty() and e.position.distance_to(at) <= KILL_R:
			killed.append(e.position)
			Sim._kill(e, null)
	print("CREEP_SHOT %s nós mortos=%d" % [mid, killed.size()])
	Engine.max_physics_steps_per_frame = 64             # o tempo acelerado precisa de mais passos por quadro
	runner.set_time_scale(speed)
	await _wait(runner, p, 12.0)
	await _snap(runner, dir.path_join("%s_c_receding.png" % mid), mid)
	await _wait(runner, p, 40.0)
	await _snap(runner, dir.path_join("%s_d_receded.png" % mid), mid)
	await _wait(runner, p, Balance.NODE_RESPAWN_S - 50.0 + 45.0)
	await _snap(runner, dir.path_join("%s_e_regrow.png" % mid), mid)
	runner.set_time_scale(1.0)

## Nó vivo mais perto de `from` que tem biomassa em volta.
static func _pick_node(mid: String, from: Vector3) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for e: SimEntity in Sim.maps[mid]["entities"]:
		if e.is_alive() and e.monster_def != null and not e.monster_def.creep_node.is_empty() and Sim.creep_at(mid, e.position):
			var d := e.position.distance_to(from)
			if d < bd:
				bd = d
				best = e
	return best

static func _freeze(mid: String) -> void:
	for e: SimEntity in Sim.maps[mid]["entities"]:
		if e.kind == SimEntity.Kind.MONSTER:
			e.brain = null

## Espera `secs` do jogo (o tempo acelerado conta) com o jogador imortal e os monstros parados.
static func _wait(runner: Node, p: SimEntity, secs: float) -> void:
	var end := Time.get_ticks_msec() + int(secs * 1000.0 / maxf(0.01, Engine.time_scale))
	while Time.get_ticks_msec() < end:
		Sim.sync()
		p.iframe_left = 1.0
		p.hp = p.stats.max_hp
		_freeze(p.map_id)
		await runner.get_tree().process_frame

static func _snap(runner: Node, path: String, mid: String) -> void:
	var main: Node = runner.get("main")
	if main != null and main.hud != null:
		main.hud.windows_script.close_all()
	await runner.get_tree().process_frame
	await RenderingServer.frame_post_draw
	runner.get_viewport().get_texture().get_image().save_png(path)
	Sim.sync()
	var grid: Dictionary = Sim.creep_grid(mid)
	var n := 0
	for i in int(grid["w"]) * int(grid["h"]):
		if CreepView.effective(grid, i):
			n += 1
	var v: CreepView = runner.get_tree().root.find_child("CreepView", true, false)
	print("CREEP_SHOT %s cells=%d updates=%d blend=%.2f" % [path, n, v.updates if v else -1, v.blend if v else -1.0])
