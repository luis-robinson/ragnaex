extends Node
## Sonda do grupo de raide de 10 (M4, GDD fim-de-jogo-60-masmorras-raides §5.3): prova que funciona, NÃO calibra (o usuário
## equilibra no playtest). Um grupo de 5 bots (o 1º faz o papel do jogador) abre a Heroica de uma raide pela RaidLadderSystem.start;
## o 2º grupo sai do RaidGroupSystem (aqui sem elenco: 5 bots da faixa nascem) e os 10 lutam com o chefe na sim, sem tela.
##   godot --headless --path . tools/tests/raid10_probe.tscn -- [--raid=rift_heart] [--trials=1] [--minutes=10] [--seed=1] [--wing=N] [--boss=<id>]
## R1 em alas (M5): `--wing=N` (0..) salva os chefes das alas antes dela (a porta abre a ala N); alvo = `--boss` ou o 1º chefe vivo da ala.
## Linha TRIAL por corrida (chefe morto?, tempo, mortes, maior contagem do chefe, membros, ms/tick) e RAID10 no fim.

## O "jogador" da sonda: a rotina de bot de sempre e, parado fora de luta, anda até o chefe final (como o jogador faria).
class Lead extends BotBrain:
	var final := ""
	func _think(e: SimEntity, sim, m: Dictionary, dt: float) -> InputCommand:
		var boss: SimEntity = null
		var near := false
		for o: SimEntity in m["entities"]:
			if o.kind != SimEntity.Kind.MONSTER or not o.is_alive():
				continue
			if o.monster_def.id == final:
				boss = o
			elif o.position.distance_to(e.position) < 14.0:
				near = true
		if near or boss == null or not e.can_act() or BotDungeon.active(m):      # ala com bloco dungeon (R1 M5): segue a rota do BotDungeon
			return super._think(e, sim, m, dt)
		var cmd := InputCommand.new()
		cmd.aim = boss.position
		if e.position.distance_to(boss.position) > 4.0:
			cmd.move = _steer(e, boss.position, dt)
		else:
			cmd.attack = true
		return cmd

const DEFAULT_COMP := ["paladin:guardiao", "bishop:sacerdote", "berserker:", "elementalist:", "ranger:"]

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	HuntPotionSystem.bots_drink = false
	var raid := DevArgs.value("--raid", "rift_heart")
	var trials := int(DevArgs.value("--trials", "1"))
	var limit := float(DevArgs.value("--minutes", "10")) * 60.0
	var seed0 := int(DevArgs.value("--seed", "1"))
	var wins := 0
	for t in trials:
		wins += 1 if _trial(raid, t, seed0, limit) else 0
	print("RAID10 raid=%s trials=%d boss_down=%d" % [raid, trials, wins])
	get_tree().quit()

func _trial(raid: String, trial: int, seed0: int, limit: float) -> bool:
	Sim.reset_world()
	Sim.rng.seed = hash("%s|%d|%d" % [raid, trial, seed0])
	seed(hash("%s|%d|%d" % [raid, trial, seed0]))
	Sim.tiers_on = true
	var host := MapDef.new()
	host.id = "raid10_probe_host"
	host.size = Vector2(40, 40)
	host.spawn_point = Vector3.ZERO
	host.level_range = Vector2i(60, 60)
	Sim.load_map(host)
	var party: Array = []
	for i in DEFAULT_COMP.size():
		var spec: String = DEFAULT_COMP[i]
		var cid := spec.get_slice(":", 0)
		var e: SimEntity = Sim.spawn_bot(GameData.classes[cid], "R%d_%s" % [i, cid], host.id, Vector3(i - 2, 0, 1), Balance.RAID_HEROIC_LEVEL)
		if spec.get_slice(":", 1) != "" and e.build_id != spec.get_slice(":", 1):
			e.build_id = spec.get_slice(":", 1)
			Sim._gear_bot(e)
			Sim._skill_bot(e)
		e.heal_full()
		party.append(e)
	var lead: SimEntity = party[0]
	var wing := int(DevArgs.value("--wing", "0" if DevArgs.value("--boss", "") == "" else "-1"))
	var target := DevArgs.value("--boss", "")
	if wing >= 0:
		var pre: Array = RaidLadderSystem.bosses(raid).filter(func(b): return int(b["wing"]) < wing).map(func(b): return str(b["id"]))
		lead.raid = {raid: {"heroic": pre}}
		if target == "":
			target = str(MapsCatalog.RAID_LADDER[raid]["wings"][wing]["bosses"][0])
	elif target != "":                  # --boss sem --wing: os chefes antes dele no RAID_LADDER ficam salvos (a porta abre a ala dele)
		var ids: Array = RaidLadderSystem.bosses(raid).map(func(b): return str(b["id"]))
		lead.raid = {raid: {"heroic": ids.slice(0, maxi(0, ids.find(target)))}}
	if target == "":
		target = RaidLadderSystem.final_boss(raid)
	var lb := Lead.new()
	lb.final = target
	lead.brain = lb
	lb.setup(lead, Sim.rng)
	for i in range(1, party.size()):
		Sim.party_invite(lead, party[i])
		Sim.party_accept(party[i])
	Sim.player = lead
	var run := RaidLadderSystem.start(Sim, lead, raid, "heroic")
	if run.is_empty():
		print("TRIAL %d erro: raide %s não abriu" % [trial, raid])
		return false
	var ms: Array = RaidGroupSystem.members(Sim)
	var dt := 1.0 / 60.0
	var t := 0.0
	var deaths := 0
	var was_alive := {}
	for o: SimEntity in ms:
		was_alive[o.id] = true
	var crowd_max := 0
	var usec := 0
	var ticks := 0
	var final := target
	var rmap := str(run["map"])
	var down := false
	var lead_cmd: InputCommand = null
	while t < limit:
		if ticks % 3 == 0 and lead.is_alive() and Sim.maps.has(lead.map_id):
			# o "jogador" da sonda: a sim lê o comando do jogador, não o cérebro (repete o movimento entre pensamentos)
			lead_cmd = lb.think(lead, Sim, Sim.maps[lead.map_id], dt * 3.0)
		elif lead_cmd != null:
			var rep := InputCommand.new()
			rep.move = lead_cmd.move; rep.aim = lead_cmd.aim; rep.block = lead_cmd.block
			lead_cmd = rep
		if lead_cmd != null:
			Sim.set_player_command(lead_cmd)
		var t0 := Time.get_ticks_usec()
		Sim.tick(dt)
		usec += Time.get_ticks_usec() - t0
		ticks += 1
		t += dt
		for o: SimEntity in ms:
			var al := o.is_alive()
			if bool(was_alive.get(o.id, true)) and not al:
				deaths += 1
			was_alive[o.id] = al
		if DevArgs.has("--verbose") and ticks % 1800 == 0 and Sim.maps.has(rmap):
			var mobs: Array = (Sim.maps[rmap]["entities"] as Array).filter(func(o): return o.kind == SimEntity.Kind.MONSTER and o.is_alive())
			var bs: Array = mobs.filter(func(o): return o.monster_def.id == final)
			var bh := "-" if bs.is_empty() else "%.0f%% alvo=%d" % [100.0 * bs[0].hp / maxf(1.0, bs[0].stats.max_hp), bs[0].aggro_target]
			if not bs.is_empty():                  # lacaios do chefe (vida %, quem bate) e o escudo dele
				var adds: Array = mobs.filter(func(o): return o.boss_id == bs[0].id).map(func(o): return "%s:%.0f%%" % [o.monster_def.id, 100.0 * o.hp / maxf(1.0, o.stats.max_hp)])
				bh += " ward=%.2f lacaios=%s" % [bs[0].ward, adds]
			var dg := ""
			if lead.map_id == rmap and BotDungeon.active(Sim.maps[rmap]):    # fase do líder e objetivo da rota (onde travou)
				var st := BotDungeon.state(Sim, Sim.maps[rmap])
				var cur := int(st["cur"])
				var obj: Dictionary = {} if cur < 0 else st["info"]["objs"][cur]
				dg = " fase=%s obj=%d pos=%s vivos_obj=%d" % [lb.dg_phase, cur, obj.get("pos", "-"), 0 if cur < 0 else (st["live"][cur] as Array).size()]
			print("  t=%.0f monstros=%d chefe=%s lider=%s vivos=%d%s" % [t, mobs.size(), bh, lead.position, ms.filter(func(o): return o.is_alive()).size(), dg])
		if ticks % 60 == 0 and Sim.maps.has(rmap):
			for o: SimEntity in Sim.maps[rmap]["entities"]:
				if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.id == final:
					crowd_max = maxi(crowd_max, o.crowd)
		if (Sim.rift_run.get("bosses", []) as Array).any(func(b): return str(b["id"]) == final and bool(b["dead"])):
			down = true
			break
	print("TRIAL %d mapa=%s alvo=%s chefe=%s t=%.0fs mortes=%d crowd_max=%d membros=%d grupos=%d ms_tick=%.2f" % [trial, rmap, final, "morto" if down else "vivo", t, deaths, crowd_max,
		ms.size(), Sim.raid_info()["parties"].size(), float(usec) / maxf(1.0, float(ticks)) / 1000.0])
	return down
