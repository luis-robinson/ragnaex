extends RefCounted
## Revisão do lado do jogo do R2 Coração da Colmeia (M6; design/gdd/m6-r2-r3-proposta.md §1):
## `-- --autostart=<c> --r2_shot=<pasta> [--r1_dist=<m>]`. Sem os mapas das alas ainda, tudo no hive_heart (o de hoje, com biomassa):
## a_comb_honey.png (Mel que Queima: as veias acendem, 5 placas de âmbar), b_comb_honey_cracked.png (Heroica: só 3 placas),
## c_chrys_hold.png (Crisálida a 59%: véu frio, fios até as 4 raízes, barra "Intocável"), d_moth.png (raízes mortas: anel da forma
## nova, A Mariposa). Imprime R2_SHOT <foto> ... Só dev: os golpes, o hold e as mortes passam pela sim.

const CS := preload("res://game/dev/creep_shot.gd")
const R1 := preload("res://game/dev/r1_shot.gd")

static func run(runner: Node, main: Node, dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	await _comb(runner, main, dir, p)
	await _chrysalis(runner, main, dir, p)
	runner.get_tree().quit()

static func _snap(runner: Node, main: Node, path: String, info: String) -> void:
	await R1._snap(runner, main, path, info)
	print("R2_SHOT %s %s" % [path, info])

## Guardiã dos Favos posta no meio da arena do Coração (chão vivo; as placas saem do R2_HINT_FALLBACK em volta da casa dela).
static func _comb(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	var mid := "hive_heart"
	var h := Vector3(0.0, 0.0, -17.5)
	await R1._go(runner, main, p, mid, h + Vector3(0, 0, 10))
	Sim.sync()
	var heart := R1._find(mid, "boss_choir_heart")      # o Coração sai de cena na foto (a Guardiã mora noutra ala)
	var heart_at := heart.position
	heart.brain = null
	heart.position = h + Vector3(0, 0, -80)
	var b: SimEntity = Sim.spawn_monster(GameData.monsters["boss_r2_comb_keeper"], mid, h)
	b.brain = null
	p.position = h + Vector3(2.0, 0, 6.0)
	b.face_towards(p.position)
	b.threat[p.id] = 100.0
	b.aggro_target = p.id
	main.camera.distance = 36.0
	for pair in [["mob_r2_comb_honey", "a_comb_honey"], ["mob_r2_comb_honey_cracked", "b_comb_honey_cracked"]]:
		Sim.sync()
		(Sim.maps[mid].get("hazards", []) as Array).clear()
		var sid: String = pair[0]
		R1._cast(b, sid, p.position)
		await CS._wait(runner, p, GameData.skills[sid].startup + Balance.R2_COMB_ISLAND_DELAY * 0.6)
		var cv: CreepView = main.map_node.find_child("CreepView", true, false)
		await _snap(runner, main, "%s/%s.png" % [dir, pair[1]], "hazards=%d veins=%d" % [(Sim.maps[mid].get("hazards", []) as Array).size(), cv.warn_count if cv else -1])
	Sim.sync()
	(Sim.maps[mid].get("hazards", []) as Array).clear()
	Sim.despawn(b)
	heart.position = heart_at

static func _chrysalis(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	var mid := "hive_heart"
	var h := R1._home(mid, "boss_r2_chrysalis")
	await R1._go(runner, main, p, mid, h + Vector3(0, 0, 9))
	Sim.sync()
	var c := R1._find(mid, "boss_r2_chrysalis")
	c.brain = null
	c.position = h
	p.position = h + Vector3(1.0, 0, 5.0)
	c.threat[p.id] = 100.0
	c.aggro_target = p.id
	c.hp = c.stats.max_hp * 0.59
	MobSystem.update_boss(Sim, c, 1.0 / 60.0)            # entra na transição (hold, raízes, marca do casulo)
	main.hud.boss_bar.lock_id = c.id
	main.camera.distance = 30.0
	await CS._wait(runner, p, 1.2)
	await _snap(runner, main, dir + "/c_chrys_hold.png", "hold=%s mark=%s" % [BossSigView.hold_info(Sim, c), WorldState.mark_on(Sim, Balance.R2_CHRYS_MARK)])
	Sim.sync()
	for n: SimEntity in (Sim.maps[mid]["entities"] as Array).filter(func(o): return o.is_alive() and o.monster_def != null and o.monster_def.id == "chrysalis_node"):
		Sim._kill(n, p)
	MobSystem.update_boss(Sim, c, 1.0 / 60.0)
	await CS._wait(runner, p, 0.5)
	await _snap(runner, main, dir + "/d_moth.png", "form=%s" % c.monster_def.id)
