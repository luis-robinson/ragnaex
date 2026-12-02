extends Node
## Sonda do ritmo do Tributo de Sangue (ato5-tributo-55-60 §7.1.2, AC5-08; WP-T). Mundo de verdade (WorldSim + TributeSystem +
## spawners, ondas tribute_min, altares, mãe, decaimento, Arauto) num campo de laboratório (TributeFixtures: 4 altares, altar-mãe
## vivo, 4 áreas de caça com mistura ~70/20/10 de comum/bruto/elite). O grupo (jogador + 3 bots do grupo, sem cérebro) abate no
## ritmo de --kpm abates/min (processo de Poisson; o ritmo medido vem do `sim_probe --census`, linha KILLS): o que se mede aqui é
## a regra, não a IA (a IA dos altares é do WP9).
##   godot --headless --path . tools/tests/tribute_probe.tscn -- [--runs=20] [--seeds=1,7] [--kpm=6] [--minutes=15] [--only=careful|careless] [--trace]
## Cenários: careful = quebra o altar vivo mais perto ao passar de 50 e caça 2 min na região dele; 0 mortes.
##           careless = nunca quebra altar; 2 mortes de bot do grupo (aos 7 e 9 min).
## Linha por cenário: RITMO <cenário> semente=<s> chegou_50=<n>/<runs> t50_med=<min> chegou_100=<n>/<runs> t100_med=<min> media=<nível médio>
## Alvo (AC5-08): careful chega a 50 em 6–8 min e a 100 em < 10% das corridas; careless chega a 100 em 10–12 min.

const DT := 0.1
const MAP := "tribute_lab"
const SPOTS := [Vector3(-40, 0, -30), Vector3(40, 0, -30), Vector3(-40, 0, 30), Vector3(40, 0, 30)]
const ALTARS := [Vector3(-62, 0, -55), Vector3(62, 0, -55), Vector3(-62, 0, 55), Vector3(62, 0, 55)]
const ROLES := ["test_votive_mob", "test_votive_brute", "test_votive_elite"]
const MOVE_EVERY_S := 180.0          # o grupo muda de área de caça a cada 3 min
const PARTY_AT := Vector3(0, 0, -95)
const HUNT_R := 30.0                 # m em volta da área em que o grupo acha alvo

var rng := RandomNumberGenerator.new()
var party: Array = []
var spot := 0
var spot_left := MOVE_EVERY_S

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	TributeFixtures.install(GameData)
	var runs := int(DevArgs.value("--runs", "20"))
	var mins := float(DevArgs.value("--minutes", "15"))
	var kpm := float(DevArgs.value("--kpm", "6"))
	var seeds: Array = Array(DevArgs.value("--seeds", "1,7").split(","))
	var only := DevArgs.value("--only", "")
	var t0 := Time.get_ticks_msec()
	for sc in ["careful", "careless"]:
		if only != "" and only != sc:
			continue
		for sd in seeds:
			var t50: Array = []
			var t100: Array = []
			var avg := 0.0
			for r in runs:
				var res: Dictionary = _run(sc, int(sd) * 1000 + r, mins, kpm)
				if float(res["t50"]) >= 0.0:
					t50.append(float(res["t50"]))
				if float(res["t100"]) >= 0.0:
					t100.append(float(res["t100"]))
				avg += float(res["avg"]) / runs
			print("RITMO %-8s semente=%s kpm=%.1f chegou_50=%d/%d t50_med=%s t50_faixa=%s chegou_100=%d/%d t100_med=%s t100_faixa=%s media=%.1f" % [sc, sd, kpm,
				t50.size(), runs, _med(t50), _span(t50), t100.size(), runs, _med(t100), _span(t100), avg])
	print("RITMO fim em %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0))
	TributeFixtures.uninstall(GameData)
	get_tree().quit()

static func _med(a: Array) -> String:
	if a.is_empty():
		return "-"
	var b := a.duplicate()
	b.sort()
	return "%.1f" % float(b[b.size() / 2])

static func _span(a: Array) -> String:
	if a.is_empty():
		return "-"
	var b := a.duplicate()
	b.sort()
	return "%.1f-%.1f" % [float(b[0]), float(b[b.size() - 1])]

## O campo de laboratório: 4 altares, a mãe no meio, 3 spawners por área (comum ×6, bruto ×2, elite ×1) e as ondas.
func _lab() -> MapDef:
	var extra: Array = [{"monster_id": "test_votive_mother", "pos": Vector3(0, 0, 0), "radius": 0.0, "count": 1, "respawn": 600.0}]
	for s in SPOTS:
		extra.append({"monster_id": "test_votive_mob", "pos": s, "radius": 12.0, "count": 6, "respawn": 20.0})
		extra.append({"monster_id": "test_votive_brute", "pos": s, "radius": 12.0, "count": 2, "respawn": 20.0})
		extra.append({"monster_id": "test_votive_elite", "pos": s, "radius": 12.0, "count": 1, "respawn": 20.0})
	extra.append({"monster_id": "test_votive_echo", "monster_ids": ["test_votive_echo"], "tribute_min": 25, "pos": Vector3(0, 0, 40), "radius": 4.0,
		"count": 1, "respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S})
	for z in [-20.0, 20.0]:
		extra.append({"monster_id": "test_votive_hound", "tribute_min": 50, "pos": Vector3(0, 0, z), "radius": 4.0, "count": 3,
			"respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S})
	extra.append({"monster_id": "test_votive_echo", "tribute_min": 75, "pos": Vector3(0, 0, -40), "radius": 4.0, "count": 1, "respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S})
	return TributeFixtures.lab(MAP, ALTARS, extra, {"herald": true, "herald_at": [0.0, 70.0]})

func _run(sc: String, sd: int, mins: float, kpm: float) -> Dictionary:
	Sim.reset_world()
	Sim.running = false
	Sim.rng.seed = sd
	rng.seed = sd
	Sim.load_map(_lab())
	var cls: ClassDef = GameData.classes["berserker"]
	var p := Sim.spawn_player(cls, "Sonda", MAP)
	party = [p]
	for i in 3:
		var b := Sim.spawn_bot(cls, "Grupo%d" % i, MAP, PARTY_AT, 56)
		b.brain = null
		PartySystem.party_invite(Sim, p, b)
		PartySystem.party_accept(Sim, b)
		party.append(b)
	for e: SimEntity in party:
		e.hp = e.stats.max_hp * 1000.0
	spot = rng.randi() % SPOTS.size()
	spot_left = MOVE_EVERY_S
	var t := 0.0
	var next_kill := _gap(kpm)
	var t50 := -1.0
	var t100 := -1.0
	var sum := 0.0
	var n := 0
	var deaths := [7.0 * 60.0, 9.0 * 60.0] if sc == "careless" else []
	var broke_at := -1.0
	var trace := DevArgs.has("--trace")
	var last_print := 0.0
	Events.tribute_herald.connect(_on_herald)
	_herald_t = -1.0
	while t < mins * 60.0:
		Sim.tick(DT)
		t += DT
		for e: SimEntity in party:
			e.position = PARTY_AT                      # longe de tudo: o grupo não apanha (as mortes são as do cenário); a F-T1 usa
			e.hp = e.stats.max_hp                       # a posição da VÍTIMA, que sai da área de caça
		var st: Dictionary = Sim.tribute_of(MAP)
		var lv: float = st["level"]
		if t50 < 0.0 and lv >= 50.0:
			t50 = t / 60.0
		if t100 < 0.0 and _herald_t >= 0.0:
			t100 = _herald_t / 60.0
		sum += lv
		n += 1
		if trace and t - last_print >= 30.0:
			last_print = t
			print("  t=%.1f lv=%.1f band=%d altares=%d mae=%d" % [t / 60.0, lv, int(st["band"]), int(st["alive_altars"]), int(st["mothers"])])
		if not deaths.is_empty() and t >= float(deaths[0]):
			deaths.pop_front()
			var d := Sim.spawn_bot(cls, "Caido", MAP, PARTY_AT, 56)
			d.brain = null
			PartySystem.party_invite(Sim, p, d)
			PartySystem.party_accept(Sim, d)
			Sim._kill(d, null)
			Sim.despawn(d)
		if sc == "careful" and lv > 50.0 and (broke_at < 0.0 or t - broke_at > 5.0):
			var alt := _nearest_altar()
			if alt != null:
				Sim._kill(alt, party[1])
				broke_at = t
				spot = _spot_near(alt.position)
				spot_left = 120.0                       # caça 2 min na região do altar quebrado
		spot_left -= DT
		if spot_left <= 0.0:
			spot = (spot + 1 + rng.randi() % (SPOTS.size() - 1)) % SPOTS.size()
			spot_left = MOVE_EVERY_S
		next_kill -= DT
		if next_kill <= 0.0:
			next_kill = _gap(kpm)
			var v := _pick_victim()
			if v != null:
				Sim._kill(v, party[rng.randi() % party.size()])
		if t100 >= 0.0:
			break
	Events.tribute_herald.disconnect(_on_herald)
	return {"t50": t50, "t100": t100, "avg": sum / maxi(1, n)}

var _herald_t := -1.0

func _on_herald(map_id: String) -> void:
	if map_id == MAP and _herald_t < 0.0:
		_herald_t = Sim.time

## Intervalo até o próximo abate (Poisson de kpm por minuto).
func _gap(kpm: float) -> float:
	return -log(maxf(1e-6, 1.0 - rng.randf())) * 60.0 / maxf(0.01, kpm)

## Alvo do grupo: onda do Tributo viva primeiro (vem até o grupo), senão um da área pela mistura 70/20/10, o mais perto.
func _pick_victim() -> SimEntity:
	var ents: Array = Sim.maps[MAP]["entities"]
	for e: SimEntity in ents:
		if e.is_alive() and e.kind == SimEntity.Kind.MONSTER and not e.spawner_ref.is_empty() and (e.spawner_ref["def"] as Dictionary).has("tribute_min"):
			return e
	var x := rng.randf()
	var want: String = ROLES[0] if x < 0.7 else (ROLES[1] if x < 0.9 else ROLES[2])
	var best: SimEntity = null
	var best_any: SimEntity = null
	var bd := INF
	var bda := INF
	var c: Vector3 = SPOTS[spot]
	for e: SimEntity in ents:
		if not e.is_alive() or e.kind != SimEntity.Kind.MONSTER or not (e.monster_def.id in ROLES):
			continue
		var d := e.position.distance_to(c)
		if d > HUNT_R:
			continue
		if d < bda:
			bda = d
			best_any = e
		if e.monster_def.id == want and d < bd:
			bd = d
			best = e
	return best if best != null else best_any

func _nearest_altar() -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	var c: Vector3 = SPOTS[spot]
	for e: SimEntity in Sim.maps[MAP]["entities"]:
		if e.is_alive() and e.kind == SimEntity.Kind.MONSTER and e.monster_def.id == "test_votive_altar":
			var d := e.position.distance_to(c)
			if d < bd:
				bd = d
				best = e
	return best

func _spot_near(p: Vector3) -> int:
	var bi := 0
	for i in SPOTS.size():
		if (SPOTS[i] as Vector3).distance_to(p) < (SPOTS[bi] as Vector3).distance_to(p):
			bi = i
	return bi
