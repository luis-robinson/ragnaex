extends Node
## Sonda das Fendas do 60 (GDD design/gdd/fim-de-jogo-60.md §3 calibração, AC7): um grupo de 5 no nível 60 joga uma Fenda inteira
## na sim (sem tela): pega as missões com o eco, faz as de "use"/"ache"/"mate", derruba o 1º chefe, passa o selo e mata o Guardião.
##   godot --headless --path . tools/tests/rift_probe.tscn -- [--rift=<id>|all] [--level=1] [--trials=3]
##       [--comp=paladin:guardiao,bishop:sacerdote,berserker:,elementalist:,ranger:]   (o 1º é o líder)
##       [--gear=act5|ancestral[:N]]   (lendário do Ato V no 60; ancestral:N = N peças de armadura Ancestrais por cima, padrão 5)
##       [--paragon=N]                 (Maestria N, gasta por ParagonSystem.bot_spend em todos)
##       [--limit=2400] [--verbose] [--seed=1] [--hp_x=1.0] (exploração: vida × hp_x em tudo que nasce na abertura)
## O LÍDER é o próprio Sim.player (RiftSystem.admits só deixa o grupo do jogador) pilotado por um BotBrain da sonda
## (RiftLeadBrain): luta com o que está perto como um bot e anda pelo grafo das estradas até o objetivo (eco -> objetos de
## "use" (F, só ele, como o jogador no jogo) -> pontos de "ache" -> alvos de "mate" -> 1º chefe -> bando para as peças de "junte"
## -> Guardião). Os outros 4 são bots comuns (seguem o líder como numa masmorra). O comando vai por Sim.set_player_command.
## Por luta: TRIAL <fenda> L=<n> #<k> win min fases (lixo/missões até o 1º chefe, 1º chefe, até o Guardião, Guardião), mortes,
## wipes, poções. Fim: RIFT <id> L=<n> win=<k>/<N> min=<mediana> p25/p75 deaths=<média> wipes= pots=.

const DT := 1.0 / 20.0
const ENGAGE := 14.0            # m: o líder briga com o que estiver a isso (e com linha livre)
const DEFAULT_COMP := ["paladin:guardiao", "bishop:sacerdote", "berserker:", "elementalist:", "ranger:"]

var _verbose := false

class RiftLeadBrain extends BotBrain:
	var path: Array = []
	var path_goal := Vector3.INF
	var path_t := 0.0
	var nodes: Array = []          # pontos das estradas do mapa
	var adj: Array = []
	var goal_text := ""

	func build_graph(def: MapDef) -> void:
		nodes.clear()
		adj.clear()
		for r: Dictionary in def.roads:
			var pts: Array = r["pts"]
			var prev := -1
			for p in pts:
				nodes.append(Vector3(p.x, 0.0, p.y) if p is Vector2 else Vector3(p.x, 0.0, p.z))
				adj.append([])
				var i := nodes.size() - 1
				if prev >= 0:
					adj[i].append(prev)
					adj[prev].append(i)
				prev = i
		for i in nodes.size():             # junções: pontos de estradas diferentes perto um do outro
			for j in range(i + 1, nodes.size()):
				if (nodes[i] as Vector3).distance_to(nodes[j]) < 4.5 and not (adj[i] as Array).has(j):
					adj[i].append(j)
					adj[j].append(i)

	func _nearest_node(p: Vector3) -> int:
		var best := -1
		var bd := INF
		for i in nodes.size():
			var d: float = (nodes[i] as Vector3).distance_to(p)
			if d < bd:
				bd = d
				best = i
		return best

	func plan(from: Vector3, to: Vector3) -> void:
		path = []
		path_goal = to
		if nodes.is_empty():
			path = [to]
			return
		var a := _nearest_node(from)
		var b := _nearest_node(to)
		var dist := {a: 0.0}
		var prev := {}
		var open := [a]
		while not open.is_empty():          # Dijkstra simples (poucas centenas de nós)
			var bi := 0
			for k in open.size():
				if float(dist[open[k]]) < float(dist[open[bi]]):
					bi = k
			var u: int = open[bi]
			open.remove_at(bi)
			if u == b:
				break
			for v: int in adj[u]:
				var nd: float = float(dist[u]) + (nodes[u] as Vector3).distance_to(nodes[v])
				if nd < float(dist.get(v, INF)):
					dist[v] = nd
					prev[v] = u
					if not open.has(v):
						open.append(v)
		var chain: Array = []
		var c := b
		while c != a and prev.has(c):
			chain.push_front(nodes[c])
			c = prev[c]
		chain.push_front(nodes[a])
		path = chain
		path.append(to)

	func move_to(e: SimEntity, sim, m: Dictionary, to: Vector3, dt: float) -> Vector2:
		path_t -= dt
		if path_goal.distance_to(to) > 2.0 or path_t <= 0.0 or path.is_empty():
			plan(e.position, to)
			path_t = 3.0
		while path.size() > 1:
			var nx: Vector3 = path[0]
			if Vector2(nx.x - e.position.x, nx.z - e.position.z).length() < 2.5 or MapGeometry.line_walkable(sim, m, e.position, path[1], 0.5, 0.4):
				path.remove_at(0)
			else:
				break
		return _steer(e, path[0], dt)

	func _think(e: SimEntity, sim, m: Dictionary, dt: float) -> InputCommand:
		var cmd := InputCommand.new()
		portal_via = ""
		timer -= dt; block_timer -= dt; flee_timer -= dt; tank_t -= dt; place_cool -= dt; focus_t -= dt
		think_dt = dt
		cur_def = m["def"]
		cur_sim = sim
		cmd.aim = e.position + e.forward() * 2.0
		if e.hp < e.stats.max_hp * 0.4 and e.potion_cds[0] <= 0.0 and _has_potion(e, 0):
			cmd.potion_slot = 0
			return cmd
		if e.mp < e.stats.max_mp * 0.15 and e.potion_cds[1] <= 0.0 and _has_potion(e, 1):
			cmd.potion_slot = 1
			return cmd
		var members: Array = sim.party_members(e)
		if _soak_move(e, sim, m, cmd) or _sig_move(e, sim, m, cmd) or _evade_boss(e, sim, m, cmd) or _heal_party(e, sim, members, cmd, dt) or _taunt_party(e, sim, m, members, cmd):
			return cmd
		var mob := _target(e, sim, m, members)
		if mob != null:
			goal_text = "luta:" + mob.monster_def.id
			return _fight(e, sim, m, mob, cmd)
		var run: Dictionary = sim.rift_run
		var def: MapDef = m["def"]
		var goal := Vector3.INF
		if not bool(run["given"]):
			goal = def.rift_layout["echo"][0]
			goal_text = "eco"
		var quests: Array = run["quests"]
		if goal == Vector3.INF and e.gather_left > 0.0:
			goal_text = "usando"
			return cmd                                   # usando o objeto: parado
		if goal == Vector3.INF:                          # objetos de "use" das missões abertas
			var bd := INF
			for node: Dictionary in m.get("gather", []):
				if not node.has("rift") or float(node.get("ready_at", 0.0)) > sim.time or bool(quests[int(node["rift"])]["done"]):
					continue
				var d: float = e.position.distance_to(node["pos"])
				if d < bd:
					bd = d
					goal = node["pos"]
			if goal != Vector3.INF:
				goal_text = "use"
				if Vector2(goal.x - e.position.x, goal.z - e.position.z).length() < Balance.GATHER_RANGE * 0.8:
					cmd.interact = true
					return cmd
		if goal == Vector3.INF:                          # pontos de "ache"
			for q: Dictionary in quests:
				if str(q["type"]) != "reach" or bool(q["done"]):
					continue
				for k in (q["points"] as Array).size():
					if not bool(q["hit"][k]):
						goal = q["points"][k]
						goal_text = "ache"
						break
				if goal != Vector3.INF:
					break
		var r: Dictionary = MapsCatalog.RIFTS[str(run["map"])]
		if goal == Vector3.INF:                          # alvos de "mate"
			for q: Dictionary in quests:
				if str(q["type"]) == "kill" and not bool(q["done"]):
					var t := _alive_of(m, str(q["target"]), e.position)
					if t != null:
						goal = t.position
						goal_text = "mate"
						break
		if goal == Vector3.INF and not bool(run["boss_down"]):
			var b := _alive_of(m, str(r["boss"]), e.position)
			if b != null:
				goal = b.position
				goal_text = "chefe"
		if goal == Vector3.INF and not bool(run["seal_open"]):       # faltam peças de "junte": o bando mais perto
			var bd2 := INF
			for o: SimEntity in m["entities"]:
				if o.kind == SimEntity.Kind.MONSTER and o.is_alive() and o.monster_def != null and not o.monster_def.is_boss and o.is_hostile_to(e):
					var d2 := e.position.distance_to(o.position)
					if d2 < bd2:
						bd2 = d2
						goal = o.position
			goal_text = "junte"
		if goal == Vector3.INF:
			var g := _alive_of(m, str(r["guardian"]), e.position)
			if g != null:
				goal = g.position
				goal_text = "guardiao"
		if goal == Vector3.INF:
			return cmd
		cmd.move = move_to(e, sim, m, goal, dt)
		return cmd

	func _alive_of(m: Dictionary, mid: String, from: Vector3) -> SimEntity:
		var best: SimEntity = null
		var bd := INF
		for o: SimEntity in m["entities"]:
			if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or o.monster_def == null:
				continue
			var id := ShiftSystem.base_def(o).id if o.shift_base != null else o.monster_def.id
			if id == mid and from.distance_to(o.position) < bd:
				bd = from.distance_to(o.position)
				best = o
		return best

	## O que brigar: quem já está comigo, quem bate no grupo, ou o mais perto com linha livre a ENGAGE m.
	func _target(e: SimEntity, sim, m: Dictionary, members: Array) -> SimEntity:
		var keep := _sticky(e, m, ENGAGE)
		if keep != null:
			return keep
		var best: SimEntity = null
		var bd := INF
		var ids := {}
		for o: SimEntity in members:
			ids[o.id] = true
		for o: SimEntity in m["entities"]:
			if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or not o.is_hostile_to(e):
				continue
			var d := e.position.distance_to(o.position)
			var on_us := ids.has(o.aggro_target) and d < 30.0
			if (d < ENGAGE or on_us) and d < bd and MapGeometry.line_walkable(sim, m, e.position, o.position, 1.0, 0.3):
				bd = d
				best = o
		return best

func _ready() -> void:
	await get_tree().process_frame
	HuntPotionSystem.bots_drink = false
	_verbose = DevArgs.has("--verbose")
	var rids: Array = []
	var rarg := DevArgs.value("--rift", "rift_velthar")
	rids = MapsCatalog.RIFTS.keys() if rarg == "all" else Array(rarg.split(","))
	var levels: Array = Array(DevArgs.value("--level", "1").split(",")).map(func(x): return int(x))
	var trials := int(DevArgs.value("--trials", "3"))
	var comp: Array = Array(DevArgs.value("--comp", ",".join(DEFAULT_COMP)).split(","))
	var gear := DevArgs.value("--gear", "act5")
	var paragon := int(DevArgs.value("--paragon", "0"))
	var limit := float(DevArgs.value("--limit", "2400"))
	var seed0 := int(DevArgs.value("--seed", "1"))
	print("RIFT_PROBE comp=%s gear=%s paragon=%d hp=%.2fx%.3f atk=%.2fx%.3f" % [",".join(comp), gear, paragon, Balance.RIFT_HP_BASE, Balance.RIFT_HP_GROWTH, Balance.RIFT_ATK_BASE, Balance.RIFT_ATK_GROWTH])
	for rid: String in rids:
		for lv: int in levels:
			var res: Array = []
			for t in trials:
				res.append(_trial(rid, lv, t, comp, gear, paragon, limit, seed0))
			_summary(rid, lv, res)
	get_tree().quit()

func _q(a: Array, f: float) -> float:
	if a.is_empty():
		return 0.0
	var s := a.duplicate()
	s.sort()
	return float(s[clampi(int(round(f * (s.size() - 1))), 0, s.size() - 1)])

func _summary(rid: String, lv: int, res: Array) -> void:
	var wins := res.filter(func(r): return bool(r["win"]))
	var mins: Array = wins.map(func(r): return float(r["t"]) / 60.0)
	var deaths := 0.0
	var wipes := 0.0
	var pots := 0.0
	for r in res:
		deaths += float(r["deaths"])
		wipes += float(r["wipes"])
		pots += float(r["pots"])
	var n := maxf(1.0, float(res.size()))
	print("RIFT %s L=%d win=%d/%d min=%.1f p25/p75=%.1f/%.1f deaths=%.1f wipes=%.1f pots=%.1f" % [rid, lv, wins.size(), res.size(), _q(mins, 0.5), _q(mins, 0.25), _q(mins, 0.75), deaths / n, wipes / n, pots / n])

func _gear(b: SimEntity, gear: String) -> void:
	Sim._gear_bot(b)
	var sd: SetDef = GameData.sets.get(GameData.set_id_for(b.class_def.id, b.build_id, Balance.ACT5_SET_LEVEL))
	if sd != null:
		for iid in sd.armor:
			var it: ItemDef = GameData.items[iid]
			b.equipment[it.slot] = it
		for iid in Sim.bot_set_weapons(b, sd):
			var w: ItemDef = GameData.items[iid]
			b.equipment[ItemDef.Slot.OFFHAND if w.slot == ItemDef.Slot.OFFHAND or iid.ends_with("_offhand") else ItemDef.Slot.WEAPON] = w
	else:
		push_error("rift_probe: sem conjunto do 60 para %s/%s" % [b.class_def.id, b.build_id])
	if gear.begins_with("ancestral"):
		var n := int(gear.get_slice(":", 1)) if gear.contains(":") else 5
		var asd: SetDef = AncestralSystem.set_of(b.class_def.id, b.build_id)
		if asd != null:
			for i in mini(n, asd.armor.size()):
				var it: ItemDef = GameData.items[asd.armor[i]]
				b.equipment[it.slot] = it
	b.recompute_stats()

func _member(i: int, spec: String, town: String, pos: Vector3, gear: String, paragon: int) -> SimEntity:
	var cid := spec.get_slice(":", 0)
	var want := spec.get_slice(":", 1)
	var e: SimEntity
	if i == 0:
		e = Sim.spawn_player(GameData.classes[cid], "Lider", town)
		e.level = Balance.MAX_LEVEL
		e.brain = RiftLeadBrain.new()
		e.brain.setup(e, Sim.rng)
		e.brain.personality = 1.0
		if want == "":
			want = str(e.class_def.builds[0]["id"])
	else:
		e = Sim.spawn_bot(GameData.classes[cid], "F%d_%s" % [i, cid], town, pos + Vector3(i, 0, 1), Balance.MAX_LEVEL)
		e.brain.personality = 1.0
	if want != "":
		e.build_id = want
	e.quests_completed.append(MapsCatalog.ACT5_END_QUEST)
	_gear(e, gear)
	Sim._skill_bot(e)
	if paragon > 0:
		e.paragon_level = paragon
		ParagonSystem.bot_spend(Sim, e)
	e.recompute_stats()
	Sim._slot_bot(e)
	for pair in [["potion_hp_m", 5], ["potion_mp_m", 3]]:
		e.inventory.erase(pair[0])
		e.add_item(pair[0], pair[1])
	e.potion_slots[0] = "potion_hp_m"
	e.potion_slots[1] = "potion_mp_m"
	e.heal_full()
	return e

func _trial(rid: String, lv: int, trial: int, comp: Array, gear: String, paragon: int, limit: float, seed0: int) -> Dictionary:
	Sim.reset_world()
	Sim.rng.seed = hash("%s|%d|%d|%d" % [rid, lv, trial, seed0])
	var town := GameData.town_map_id()
	Sim.load_map(GameData.maps[town])
	var at: Vector3 = GameData.maps[town].spawn_point
	var party: Array = []
	for i in comp.size():
		party.append(_member(i, str(comp[i]), town, at, gear, paragon))
	var p: SimEntity = party[0]
	for i in range(1, party.size()):
		Sim.party_invite(p, party[i])
		Sim.party_accept(party[i])
	RiftSystem.start(Sim, p, rid, lv)
	Sim._process_map_changes()
	var m: Dictionary = Sim.maps[rid]
	var brain: RiftLeadBrain = p.brain
	brain.build_graph(m["def"])
	var r: Dictionary = MapsCatalog.RIFTS[rid]
	var acc := {"pots": 0}
	var on_pot := func(id: int, slot: int):
		if slot == 0 and party.any(func(x): return x.id == id):
			acc["pots"] += 1
	Events.potion_used.connect(on_pot)
	var alive := {}
	for e in party:
		alive[e.id] = true
	var deaths := 0
	var wipes := 0
	var wiped := false
	var t := 0.0
	var marks := {}
	var dead_t := 0.0
	var last_pos := p.position
	var still := 0.0
	var hp_x := float(DevArgs.value("--hp_x", "1"))      # exploração: vida × isto em tudo que nasceu na abertura (mesma conta que mexer em RIFT_HP_BASE)
	var mobs0 := 0
	for o: SimEntity in m["entities"]:
		if o.kind == SimEntity.Kind.MONSTER:
			mobs0 += 1
			if hp_x != 1.0:
				o.rift_hp_mult *= hp_x
				o.recompute_stats()
				o.hp = o.stats.max_hp
	while t < limit and not bool(Sim.rift_run.get("done", false)):
		if Sim.rift_run.is_empty():
			break
		if p.is_alive() and p.map_id == rid:
			Sim.set_player_command(brain.think(p, Sim, m, DT))
		else:
			Sim.set_player_command(InputCommand.new())
			dead_t += DT
			if not p.is_alive() and dead_t > 8.0:
				ProgressionSystem.respawn_character(Sim, p)
				dead_t = 0.0
		Sim.tick(DT)
		Sim._process_map_changes()
		t += DT
		var n_alive := 0
		for e: SimEntity in party:
			var a := e.is_alive()
			if bool(alive[e.id]) and not a:
				deaths += 1
			alive[e.id] = a
			n_alive += 1 if a else 0
		if n_alive == 0 and not wiped:
			wipes += 1
		wiped = n_alive == 0
		var run: Dictionary = Sim.rift_run
		if not marks.has("given") and bool(run.get("given", false)): marks["given"] = t
		if not marks.has("seal") and bool(run.get("seal_open", false)): marks["seal"] = t
		if not marks.has("boss_down") and bool(run.get("boss_down", false)): marks["boss_down"] = t
		if not marks.has("boss_hit") or not marks.has("guard_hit"):
			for o: SimEntity in m["entities"]:
				if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.hp < o.stats.max_hp:
					if not marks.has("boss_hit") and o.monster_def.id == str(r["boss"]): marks["boss_hit"] = t
					if not marks.has("guard_hit") and o.monster_def.id == str(r["guardian"]): marks["guard_hit"] = t
		if p.position.distance_to(last_pos) > 3.0:
			last_pos = p.position
			still = 0.0
		else:
			still += DT
			if still > 90.0 and p.is_alive() and not brain.goal_text.begins_with("luta") and brain.goal_text != "usando":
				print("  STUCK %s #%d t=%.0f pos=%s goal=%s" % [rid, trial, t, str(p.position), brain.goal_text])
				still = -INF
		if _verbose and int(t / DT) % int(60.0 / DT) == 0:
			print("    t=%.0f goal=%s pos=(%.0f,%.0f) q=%d/%d boss=%s seal=%s mobs=%d" % [t, brain.goal_text, p.position.x, p.position.z, int(run.get("quests_done", 0)), (run.get("quests", []) as Array).size(), run.get("boss_down"), run.get("seal_open"), (m["entities"] as Array).filter(func(x): return x.kind == SimEntity.Kind.MONSTER and x.is_alive()).size()])
	Events.potion_used.disconnect(on_pot)
	var win := not Sim.rift_run.is_empty() and bool(Sim.rift_run.get("done", false))
	var qd := int(Sim.rift_run.get("quests_done", 0)) if not Sim.rift_run.is_empty() else 0
	var bh: float = marks.get("boss_hit", t)
	var bdn: float = marks.get("boss_down", t)
	var gh: float = marks.get("guard_hit", t)
	print("TRIAL %s L=%d #%d %s min=%.1f lixo+missoes=%.1f chefe1=%.1f ate_guardiao=%.1f guardiao=%.1f selo=%.1f mortes=%d wipes=%d pocoes=%d missoes=%d mobs=%d goal=%s" % [rid, lv, trial,
		"WIN" if win else "LOSE", t / 60.0, bh / 60.0, (bdn - bh) / 60.0, (gh - bdn) / 60.0, (t - gh) / 60.0, float(marks.get("seal", -60.0)) / 60.0, deaths, wipes, acc["pots"], qd, mobs0, brain.goal_text])
	if not Sim.rift_run.is_empty():
		RiftSystem.close(Sim, "reset")
	return {"win": win, "t": t, "deaths": deaths, "wipes": wipes, "pots": acc["pots"]}
