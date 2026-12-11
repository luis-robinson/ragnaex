extends Node
## Arena PvP (design/gdd/arenas-pvp.md §8 AC1/AC2/AC3/AC5): bots do 60 lutando entre si, só os mapas da arena carregados.
##   godot --headless --path . tools/tests/pvp_probe.tscn -- [--fmt=1x1|2x2|3x3] [--fights=8] [--matrix] [--part=i/n]
##     [--builds=cls:build,...] [--limit=400] [--seed=N] [--hp=x] [--dmg=x] [--heal=x] [--prep] [--dt=s] [--verbose] [--trace]
## 1x1 sem --matrix: cada build luta `fights` vezes contra builds sorteadas. --matrix: todo par de builds `fights` vezes
##   (lados e mapas em rodízio); --part=i/n divide os pares entre processos (a soma sai das linhas PVP_PAIR).
## 2x2/3x3: `fights` lutas de times sorteados pelos papéis (ArenaPvpSystem._fill_roles).
## Sem --prep a luta começa já (o preparo de 15 s não muda o resultado). --hp/--dmg/--heal trocam PVP_HP_MULT/DMG/HEAL só aqui.
## Saída: "PVP_PAIR a= b= lutas= vitorias_a= vitorias_b= tempo_medio=", "PVP_BUILD build= lutas= vitorias= taxa=" e
## "PVP_SUM fmt= lutas= tempo_medio= tempo_min= tempo_max= empates= sem_fim= cc_max= acima65= fora_60_150=".
##   metas: tempo médio 60-150 s (AC1), nenhuma build > 65% (AC2), cc_max <= 4 s (AC3), toda luta acaba até 4 min (AC5).

var verbose := false
var trace := false
var prep := false
var limit := 400.0
var dt := 1.0 / 60.0
var times: Array = []
var draws := 0
var timeouts := 0
var cc_max := 0.0
var dmg_tick := {}
var heal_tick := {}
var hp_gain := {}
var heal_sum := {}

func _ready() -> void:
	await get_tree().process_frame
	HuntPotionSystem.bots_drink = false
	var fmt := "1x1"
	var fights := 8
	var matrix := false
	var part := [0, 1]
	var builds: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fmt="): fmt = a.get_slice("=", 1)
		if a.begins_with("--fights="): fights = int(a.get_slice("=", 1))
		if a.begins_with("--limit="): limit = float(a.get_slice("=", 1))
		if a.begins_with("--seed="): Sim.rng.seed = int(a.get_slice("=", 1))
		if a.begins_with("--part="): part = [int(a.get_slice("=", 1).get_slice("/", 0)), int(a.get_slice("=", 1).get_slice("/", 1))]
		if a == "--matrix": matrix = true
		if a == "--prep": prep = true
		if a.begins_with("--dt="): dt = float(a.get_slice("=", 1))
		if a == "--phases": Sim.profile = true
		if a == "--verbose": verbose = true
		if a == "--trace": trace = true
		if a.begins_with("--hp="): ArenaPvpSystem.probe_hp = float(a.get_slice("=", 1))
		if a.begins_with("--dmg="): ArenaPvpSystem.probe_dmg = float(a.get_slice("=", 1))
		if a.begins_with("--heal="): ArenaPvpSystem.probe_heal = float(a.get_slice("=", 1))
		if a.begins_with("--builds="): builds = Array(a.get_slice("=", 1).split(","))
	if builds.is_empty():
		for cls: ClassDef in GameData.class_list():
			for b in cls.builds:
				builds.append("%s:%s" % [cls.id, str(b["id"])])
	for aid in MapsCatalog.PVP_ARENAS:
		Sim.load_map(GameData.maps[aid])
	if trace:
		Events.damage_dealt.connect(_on_dmg)
		Events.healed.connect(_on_heal)
	var n: int = Balance.PVP_FORMATS.get(fmt, 1)
	var stats := {}
	for b in builds:
		stats[b] = [0, 0]
	var k := 0
	if n == 1 and matrix:
		var pi := 0
		for i in builds.size():
			for j in range(i + 1, builds.size()):
				pi += 1
				if (pi - 1) % part[1] != part[0]:
					continue
				var wa := 0
				var wb := 0
				var tsum := 0.0
				for f in fights:
					var r := _fight([builds[i]], [builds[j]], fmt, k)
					k += 1
					wa += 1 if r[0] == 1 else 0
					wb += 1 if r[0] == -1 else 0
					tsum += float(r[1])
				stats[builds[i]][0] += fights
				stats[builds[i]][1] += wa
				stats[builds[j]][0] += fights
				stats[builds[j]][1] += wb
				print("PVP_PAIR a=%s b=%s lutas=%d vitorias_a=%d vitorias_b=%d tempo_medio=%.0f" % [builds[i], builds[j], fights, wa, wb, tsum / fights])
	else:
		var total := fights * (builds.size() if n == 1 else 1)
		for i in total:
			var ka: Array = []
			var kb: Array = []
			if n == 1:
				ka = [builds[i / fights]]
				var other: String = builds[Sim.rng.randi() % builds.size()]
				while other == ka[0] and builds.size() > 1:
					other = builds[Sim.rng.randi() % builds.size()]
				kb = [other]
			else:
				for pair in ArenaPvpSystem._fill_roles(Sim, [], n):
					ka.append("%s:%s" % pair)
				for pair in ArenaPvpSystem._fill_roles(Sim, [], n):
					kb.append("%s:%s" % pair)
			var r := _fight(ka, kb, fmt, i)
			for key in ka:
				if stats.has(key):
					stats[key][0] += 1
					stats[key][1] += 1 if r[0] == 1 else 0
			for key in kb:
				if stats.has(key):
					stats[key][0] += 1
					stats[key][1] += 1 if r[0] == -1 else 0
	var over := 0
	for key in builds:
		var s: Array = stats[key]
		var rate := float(s[1]) / maxf(1.0, float(s[0]))
		if rate > 0.65 and s[0] > 0:
			over += 1
		print("PVP_BUILD build=%s lutas=%d vitorias=%d taxa=%.0f%%" % [key, s[0], s[1], rate * 100.0])
	var avg := 0.0
	var out := 0
	for x in times:
		avg += float(x)
		if float(x) < 60.0 or float(x) > 150.0:
			out += 1
	avg /= maxf(1.0, float(times.size()))
	if Sim.profile:
		var keys: Array = Sim.prof.keys()
		keys.sort_custom(func(x, y): return float(Sim.prof[x]) > float(Sim.prof[y]))
		print("PVP_PHASES " + " ".join(keys.slice(0, 12).map(func(k2): return "%s=%.0fms" % [k2, float(Sim.prof[k2]) / 1000.0])))
	print("PVP_SUM fmt=%s lutas=%d tempo_medio=%.0f tempo_min=%.0f tempo_max=%.0f empates=%d sem_fim=%d cc_max=%.1f acima65=%d fora_60_150=%d hp=%.2f dmg=%.2f heal=%.2f" % [fmt,
		times.size(), avg, times.min() if not times.is_empty() else 0.0, times.max() if not times.is_empty() else 0.0, draws, timeouts, cc_max, over, out,
		ArenaPvpSystem.hp_mult(), ArenaPvpSystem.dmg_mult() * float(Balance.PVP_FORMAT_MULT.get(fmt, [1.0, 1.0])[0]), ArenaPvpSystem.heal_mult() * float(Balance.PVP_FORMAT_MULT.get(fmt, [1.0, 1.0])[1])])
	get_tree().quit()

## Uma luta; devolve [1 = time de ka venceu, -1 = kb venceu, 0 = empate/sem fim, tempo da luta em s].
func _fight(ka: Array, kb: Array, fmt: String, i: int) -> Array:
	var map_id: String = MapsCatalog.PVP_ARENAS[i % MapsCatalog.PVP_ARENAS.size()]
	var team_a: Array = ka.map(func(key): return _bot(key, map_id))
	var team_b: Array = kb.map(func(key): return _bot(key, map_id))
	var swap := i % 2 == 1
	var mt := ArenaPvpSystem.start_match(Sim, team_b if swap else team_a, team_a if swap else team_b, fmt, map_id)
	if not prep:
		mt["phase"] = "fight"
		mt["t"] = 0.0
	var t := 0.0
	var us0 := Time.get_ticks_usec()
	var nt := 0
	while str(mt["phase"]) != "end" and t < limit:
		var hp0: Array = (team_a + team_b).map(func(e: SimEntity): return e.hp)
		Sim.tick(dt)
		if trace:
			var all: Array = team_a + team_b
			for j in all.size():
				var en: SimEntity = all[j]
				var gain := en.hp - float(hp0[j]) + float(dmg_tick.get(en.id, 0)) - float(heal_tick.get(en.id, 0))
				if gain > 0.5:
					hp_gain[en.id] = float(hp_gain.get(en.id, 0.0)) + gain
			dmg_tick.clear()
			heal_tick.clear()
		t += dt
		nt += 1
		if trace and fmod(t, 1.0) < 1.0 / 60.0:
			print("PVP_TRACE t=%.0f fase=%s %s" % [t, str(mt["phase"]), " | ".join((team_a + team_b).map(func(e: SimEntity): return "%s %s hp=%.0f/%.0f sh=%.0f st=%d x=%.1f" % [e.name, e.build_id, e.hp, e.stats.max_hp, e.shield_hp, e.state, e.position.x]))])
	if trace:
		print("PVP_GAIN sem_fonte=%s curas=%s" % [str(hp_gain), str(heal_sum)])
	var res := str(mt["result"])
	if res == "":
		timeouts += 1
	elif res == "draw":
		draws += 1
	var a_won := (res == "A" and not swap) or (res == "B" and swap)
	var b_won := (res == "B" and not swap) or (res == "A" and swap)
	var ft := float(mt["fight_t"])
	times.append(ft)
	cc_max = maxf(cc_max, float(mt["cc_max"]))
	if verbose:
		print("PVP_FIGHT i=%d mapa=%s A=%s B=%s vence=%s tempo=%.0f cc_max=%.1f ms_tick=%.2f" % [i, map_id, ",".join(ka), ",".join(kb), "A" if a_won else ("B" if b_won else res), ft,
			float(mt["cc_max"]), float(Time.get_ticks_usec() - us0) / 1000.0 / maxf(1.0, float(nt))])
	ArenaPvpSystem.finish(Sim, "probe")
	for e: SimEntity in team_a + team_b:
		if Sim.entities.has(e.id):
			Sim.despawn(e)
	return [1 if a_won else (-1 if b_won else 0), ft]

func _bot(key: String, map_id: String) -> SimEntity:
	var parts: PackedStringArray = key.split(":")
	var cls: ClassDef = GameData.classes[parts[0]]
	var b := Sim.spawn_bot(cls, "Sonda%d" % Sim.rng.randi_range(0, 99999), map_id, Vector3.ZERO, Balance.PVP_MIN_LEVEL)
	if parts.size() > 1 and parts[1] != "" and parts[1] != b.build_id and not cls.build_by_id(parts[1]).is_empty():
		RosterSystem.set_level(Sim, b, Balance.PVP_MIN_LEVEL, parts[1])
	return b

func _on_heal(src: int, t: int, amount: int) -> void:
	heal_tick[t] = int(heal_tick.get(t, 0)) + amount
	var es: SimEntity = Sim.entities.get(src)
	var key := "%s->%d" % [es.build_id if es else str(src), t]
	heal_sum[key] = int(heal_sum.get(key, 0)) + amount

func _on_dmg(a: int, t: int, amount: int, crit: bool, _blocked: bool, kind: String) -> void:
	dmg_tick[t] = int(dmg_tick.get(t, 0)) + amount
	var ea: SimEntity = Sim.entities.get(a)
	var sk := ea.current_skill.id if ea != null and ea.current_skill != null else "-"
	print("PVP_DMG %s -> %d: %d %s%s skill=%s" % [ea.build_id if ea else str(a), t, amount, kind, " crit" if crit else "", sk])
