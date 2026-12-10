extends RefCounted
## Revisão do lado do jogo do R3 O Trono Rubro (M6; design/gdd/m6-r2-r3-proposta.md §2):
## `-- --autostart=<c> --r3_shot=<pasta> [--r1_dist=<m>]`. Sem os mapas das alas 1-2 ainda: os chefes delas são postos no meio da
## arena do Trono (o Trono sai de cena na foto). a_scales_pans.png (Prato Único: só um prato de latão aguenta, a cinza em brasa
## fecha), b_scales_beam.png (Fiel da Balança: faixa com entalhes até o prato cheio), c_furnace_spouts.png (Bicas Abertas: bronze
## que escorre de duas bicas), d_herald_trench.png (Brasa nas Valas: 4 faixas até o Arauto), e_herald_hold.png (Arauto a 54%:
## véu, fios até os 4 altares, barra "Intocável"), f_exec_duel.png (Desafio do Executor: anel roxo). Imprime R3_SHOT <foto> ...

const CS := preload("res://game/dev/creep_shot.gd")
const R1 := preload("res://game/dev/r1_shot.gd")
const MID := "throne_heart"
const CENTER := Vector3(0.0, 0.0, -17.5)

static func run(runner: Node, main: Node, dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	await R1._go(runner, main, p, MID, CENTER + Vector3(0, 0, 10))
	Sim.sync()
	var throne := R1._find(MID, "boss_red_throne")       # o Trono sai de cena (os chefes das outras alas usam a arena dele)
	var throne_at := throne.position
	throne.brain = null
	throne.position = CENTER + Vector3(0, 0, -90)
	await _scales(runner, main, dir, p)
	await _furnace(runner, main, dir, p)
	await _exec(runner, main, dir, p)
	await _herald(runner, main, dir, p)
	Sim.sync()
	throne.position = throne_at
	runner.get_tree().quit()

static func _snap(runner: Node, main: Node, path: String, info: String) -> void:
	await R1._snap(runner, main, path, info)
	print("R3_SHOT %s %s" % [path, info])

static func _clear() -> void:
	Sim.sync()
	(Sim.maps[MID].get("hazards", []) as Array).clear()

## Chefe novo parado no meio da arena, de olho no jogador.
static func _boss(p: SimEntity, bid: String, at: Vector3) -> SimEntity:
	var b: SimEntity = Sim.spawn_monster(GameData.monsters[bid], MID, at)
	b.brain = null
	b.face_towards(p.position)
	b.threat[p.id] = 100.0
	b.aggro_target = p.id
	return b

static func _cast_wait(runner: Node, p: SimEntity, b: SimEntity, sid: String, frac: float) -> void:
	R1._cast(b, sid, p.position)
	var s: SkillDef = GameData.skills[sid]
	var bd: Dictionary = s.effects.get("barrage", s.effects.get("islands", {}))
	await CS._wait(runner, p, s.startup + float(bd.get("delay", 1.5)) * frac)

static func _scales(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	_clear()
	p.position = CENTER + Vector3(-6.0, 0, 1.0)               # em cima do 1º prato (R3_HINT_FALLBACK pans)
	var b := _boss(p, "boss_r3_scales", CENTER)
	main.camera.distance = 34.0
	await _cast_wait(runner, p, b, "mob_r3_scales_pans", 0.6)
	await _snap(runner, main, dir + "/a_scales_pans.png", "hazards=%d" % (Sim.maps[MID].get("hazards", []) as Array).size())
	_clear()
	await _cast_wait(runner, p, b, "mob_r3_scales_beam", 0.6)
	await _snap(runner, main, dir + "/b_scales_beam.png", "hazards=%d" % (Sim.maps[MID].get("hazards", []) as Array).size())
	_clear()
	Sim.despawn(b)

static func _furnace(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	p.position = CENTER + Vector3(2.0, 0, 2.0)               # perto do meio: as bicas (a 12 m) cabem na foto
	var b := _boss(p, "boss_r3_living_furnace", CENTER)
	main.camera.distance = 46.0
	R1._cast(b, "mob_r3_furnace_spouts", p.position)
	await CS._wait(runner, p, 0.7)
	Sim.sync()
	await _cast_wait(runner, p, b, "mob_r3_furnace_spouts", 0.6)
	await _snap(runner, main, dir + "/c_furnace_spouts.png", "hazards=%d" % (Sim.maps[MID].get("hazards", []) as Array).size())
	_clear()
	Sim.despawn(b)

static func _exec(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	p.position = CENTER + Vector3(2.0, 0, 5.0)
	var b := _boss(p, "boss_r3_executioner", CENTER)
	main.camera.distance = 30.0
	R1._cast(b, "mob_r3_exec_duel", p.position)
	await CS._wait(runner, p, GameData.skills["mob_r3_exec_duel"].startup + 0.8)
	await _snap(runner, main, dir + "/f_exec_duel.png", "hazards=%d" % (Sim.maps[MID].get("hazards", []) as Array).size())
	_clear()
	Sim.despawn(b)

static func _herald(runner: Node, main: Node, dir: String, p: SimEntity) -> void:
	p.position = CENTER + Vector3(1.0, 0, 7.0)
	var w := _boss(p, "boss_r3_herald_risen", CENTER)
	main.camera.distance = 32.0
	await _cast_wait(runner, p, w, "mob_r3_herald_trench", 0.6)
	await _snap(runner, main, dir + "/d_herald_trench.png", "hazards=%d" % (Sim.maps[MID].get("hazards", []) as Array).size())
	_clear()
	Sim.despawn(w)
	var h := R1._home(MID, "boss_r3_herald")
	await R1._go(runner, main, p, MID, h + Vector3(0, 0, 8))
	Sim.sync()
	var a := R1._find(MID, "boss_r3_herald")
	a.brain = null
	a.position = h
	p.position = h + Vector3(1.0, 0, 6.0)
	a.threat[p.id] = 100.0
	a.aggro_target = p.id
	a.hp = a.stats.max_hp * 0.54
	MobSystem.update_boss(Sim, a, 1.0 / 60.0)            # entra na transição (recuo, hold, altares, marca)
	main.hud.boss_bar.lock_id = a.id
	main.camera.distance = 30.0
	await CS._wait(runner, p, 1.2)
	await _snap(runner, main, dir + "/e_herald_hold.png", "hold=%s mark=%s" % [BossSigView.hold_info(Sim, a), WorldState.mark_on(Sim, Balance.R3_HERALD_MARK)])
