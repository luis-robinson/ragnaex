extends RefCounted
## Revisão do lado do jogo do R1 Coração da Fenda (M5; GDD fim-de-jogo-60-masmorras-raides §5.4):
## `-- --autostart=<c> --r1_shot=<pasta> [--r1_dist=<m>]`. Jogador imortal, monstros parados, câmera do jogo:
## a_council_link.png (Heroica: dois do Conselho a < 8 m com o fio dourado; o terceiro longe, sem fio),
## b_council_all.png (os três juntos: três fios), c_bride_vows.png (Votos Partidos: 5 ilhas de espelho),
## d_bride_vows_cracked.png (Heroica: só 3 ilhas valem), e_vess_retreat.png (Vessaline a 50%: véu frio, trilha até o recuo,
## fios até os botões), f_vess_hold.png (no recuo, Estufa partida, barra "Intocável"), g_vess_risen.png (botões mortos: anel da
## forma nova, Vessaline Erguida). Imprime R1_SHOT <foto> ... Só dev: o Laço, o hold e as mortes passam pela sim
## (CouncilSystem.update, MobSystem.update_boss, WorldSim._kill); o resto do mapa fica parado.

const CS := preload("res://game/dev/creep_shot.gd")

static func run(runner: Node, main: Node, dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	await _council(runner, main, dir, p)
	await _bride(runner, main, dir, p)
	await _vessaline(runner, main, dir, p)
	runner.get_tree().quit()

## Leva o jogador a `at` no mapa `mid` e espera o mapa assentar.
static func _go(runner: Node, main: Node, p: SimEntity, mid: String, at: Vector3) -> void:
	Sim.sync()
	Sim._change_map(p, mid, at)
	await CS._wait(runner, p, 2.5)
	main.camera.distance = float(DevArgs.value("--r1_dist", "24"))

static func _home(mid: String, bid: String) -> Vector3:
	for sp in GameData.maps[mid].spawners:
		if sp["monster_id"] == bid:
			return sp["pos"]
	return GameData.maps[mid].spawn_point

static func _find(mid: String, bid: String) -> SimEntity:
	for e: SimEntity in Sim.maps[mid]["entities"]:
		if e.monster_def != null and e.monster_def.id == bid and e.is_alive():
			return e
	var o: SimEntity = Sim.spawn_monster(GameData.monsters[bid], mid, _home(mid, bid))
	o.brain = null
	return o

static func _snap(runner: Node, main: Node, path: String, info: String) -> void:
	if main.hud != null:
		main.hud.windows_script.close_all()
	await runner.get_tree().process_frame
	await RenderingServer.frame_post_draw
	runner.get_viewport().get_texture().get_image().save_png(path)
	print("R1_SHOT %s %s" % [path, info])

## Espera mantendo o Laço vivo e o conselho parado nos pontos `at` (fora de luta: sem alvo, sem golpes no chão).
static func _hold_link(runner: Node, p: SimEntity, ms: Array, at: Array, secs: float) -> void:
	var end := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < end:
		Sim.sync()
		p.iframe_left = 1.0
		p.hp = p.stats.max_hp
		CS._freeze(p.map_id)
		for i in ms.size():
			var o: SimEntity = ms[i]
			o.position = at[i]
			o.aggro_target = -1
			o.threat.clear()
			o.face_towards(p.position)
			o.sig.erase("council_t")
			o.sig.erase("channel")                           # foto: nada do Brinde por cima do fio
			CouncilSystem.update(Sim, o, 0.0)
		(Sim.maps[p.map_id].get("hazards", []) as Array).clear()
		await runner.get_tree().process_frame

static func _council(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	var mid := "rift_heart_w1"
	var c := _home(mid, "boss_host_ceremony")
	await _go(runner, main, p, mid, c + Vector3(0, 0, 12))
	Sim.sync()
	var mods: Dictionary = MapsCatalog.rift_boss_mods(mid)
	var ms: Array = []
	for bid in ["boss_host_ceremony", "boss_host_dancer", "boss_host_maestro"]:
		var e := _find(mid, bid)
		var d: MonsterDef = GameData.monsters[bid].duplicate(true)
		InstanceSystem.apply_boss_mods(d, mods.get(bid, {}), true)     # Heroica: Laço ligado
		e.monster_def = d
		e.brain = null
		ms.append(e)
	p.position = c + Vector3(-3.0, 0, 7.0)                 # perto, de lado: o _hold_link tira o alvo deles a cada quadro
	main.camera.distance = 26.0
	await _hold_link(runner, p, ms, [c, c + Vector3(6.0, 0, -1.0), c + Vector3(-13.0, 0, 3.0)], 1.0)
	var t: CouncilThreads = main.map_node.find_child("CouncilThreads", true, false)
	await _snap(runner, main, dir + "/a_council_link.png", "threads=%d" % (t.threads if t else -1))
	Sim.sync()
	await _hold_link(runner, p, ms, [c, c + Vector3(6.0, 0, -1.0), c + Vector3(3.0, 0, 5.0)], 0.8)
	await _snap(runner, main, dir + "/b_council_all.png", "threads=%d" % (t.threads if t else -1))

static func _cast(boss: SimEntity, sid: String, at: Vector3) -> void:
	var s: SkillDef = GameData.skills[sid]
	if not s.id in boss.skills.map(func(x): return x.id if x else ""):
		Sim._add_skills(boss, [s.id])
	boss.cooldowns.erase(s.id)
	Sim._start_skill(boss, s, boss.skills.find(s), at)

static func _bride(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	var mid := "rift_heart_w2"
	var h := _home(mid, "boss_mirror_bride")
	await _go(runner, main, p, mid, h + Vector3(0, 0, 8))
	Sim.sync()
	var b := _find(mid, "boss_mirror_bride")
	b.brain = null
	b.position = h
	p.position = h + Vector3(2.0, 0, 7.0)
	b.face_towards(p.position)
	b.threat[p.id] = 100.0
	b.aggro_target = p.id
	main.camera.distance = 34.0
	_cast(b, "mob_r1_bride_vows", p.position)
	await CS._wait(runner, p, GameData.skills["mob_r1_bride_vows"].startup + 1.6)
	await _snap(runner, main, dir + "/c_bride_vows.png", "hazards=%d" % (Sim.maps[mid].get("hazards", []) as Array).size())
	await CS._wait(runner, p, Balance.R1_BRIDE_ISLAND_DELAY + 0.5)
	Sim.sync()
	_cast(b, "mob_r1_bride_vows_cracked", p.position)
	await CS._wait(runner, p, GameData.skills["mob_r1_bride_vows_cracked"].startup + 1.6)
	await _snap(runner, main, dir + "/d_bride_vows_cracked.png", "hazards=%d" % (Sim.maps[mid].get("hazards", []) as Array).size())

static func _vessaline(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	var mid := "rift_heart"
	var h := _home(mid, "boss_vessaline")
	await _go(runner, main, p, mid, h + Vector3(0, 0, 8))
	Sim.sync()
	var v := _find(mid, "boss_vessaline")
	v.brain = null
	v.position = h
	p.position = h + Vector3(1.0, 0, 7.0)
	v.face_towards(p.position)
	v.threat[p.id] = 100.0
	v.aggro_target = p.id
	v.phase = 1                                          # a fase de 75% já passou (sem os acompanhantes)
	v.hp = v.stats.max_hp * 0.49
	MobSystem.update_boss(Sim, v, 1.0 / 60.0)            # entra na transição (retreat/hold/world_mark/botões)
	main.hud.boss_bar.lock_id = v.id                     # a barra do chefe mostra a transição (o hold limpa a ameaça)
	main.camera.distance = 30.0
	await CS._wait(runner, p, 1.0)
	await _snap(runner, main, dir + "/e_vess_retreat.png", "hold=%s" % BossSigView.hold_info(Sim, v))
	Sim.sync()
	var to: Variant = v.sig.get("retreat")
	if to is Vector3:
		v.position = to
		p.position = (to as Vector3) + Vector3(1.0, 0, 9.0)
		v.face_towards(p.position)
	await CS._wait(runner, p, 1.2)
	await _snap(runner, main, dir + "/f_vess_hold.png", "hold=%s mark=%s" % [BossSigView.hold_info(Sim, v), WorldState.mark_on(Sim, Balance.R1_VESS_MARK)])
	Sim.sync()
	for o: SimEntity in (Sim.maps[mid]["entities"] as Array).duplicate():
		if o.is_alive() and o.monster_def != null and o.monster_def.id == "veil_bud":
			Sim._kill(o, p)
	MobSystem.update_boss(Sim, v, 1.0 / 60.0)            # sem botões: volta como a Erguida
	await CS._wait(runner, p, 0.35)
	await _snap(runner, main, dir + "/g_vess_risen.png", "form=%s" % v.monster_def.id)
