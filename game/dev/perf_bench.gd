class_name PerfBench
extends Node
## Bancada de desempenho (`-- --bench[=cena,...] [--bench_tag=<texto>]`, spec design/gdd/desempenho-fps.md A1):
## roda as cenas de SCENES no mesmo processo (jogador nível 30, mundo inteiro carregado), espera assentar, mede
## MEASURE_S e imprime `BENCH <cena> ...`; cada troca de mapa vira `BENCH map_change <de>-><para> build_ms=`.
## No fim acrescenta tudo em CSV_PATH (data, commit, rodada) e fecha o jogo.
## Uso (pelo DevRunner): `var b := PerfBench.new(); b.main = main; b.dev = self; add_child(b); b.run(cenas, tag)`.

const SCENES := [
	{"id": "aldara", "map": "city_aldara"},                       # cidade cheia (a cena do --perf)
	{"id": "field_fight", "map": "field_ruins", "fight": true},   # briga no spawner mais cheio
	{"id": "siege", "map": "city_port", "raid": true},            # Cerco Vivo, a maior leva nos portões
	{"id": "lumeria", "map": "city_lumeria"},                     # cidade do Ato III
	{"id": "dungeon", "map": "dg_catacumbas", "boss": true},     # sala do chefe
]
## Cenas fora da spec: só rodam pedidas pelo nome (`--bench=living`).
const EXTRA_SCENES := [
	{"id": "living", "map": "field_living", "creep": true},      # Ato IV: na beira da biomassa de um nó (CreepView; A/B com --no_creep_view)
	{"id": "semeadura", "map": "city_semeadura"},                # Ato IV: hub sitiado (referência do GDD ato5 §11.4)
	{"id": "concordia", "map": "city_concordia", "level": 60},   # Ato V: hub cheio, nível 60 (§11.4: FPS >= o da semeadura -10%)
	# Ato V: luta de chefe de masmorra com grupo de 4 no nível do chefe (Maré de Escória a cada 30 s); `trace` = linha por segundo
	{"id": "foundry", "map": "dg_foundry", "boss_id": "boss_founder", "level": 59, "party": true, "measure": 40.0, "trace": true},
	{"id": "arena", "map": "dg_arena", "boss_id": "boss_lanista", "level": 57, "party": true, "measure": 40.0, "trace": true},
]
const MEASURE_S := 10.0
const SETTLE_MIN_S := 2.5
const SETTLE_MAX_S := 15.0
const LEVEL := 30
const CSV_PATH := "res://production/qa/perf/bench.csv"
const CSV_HEADER := "date,commit,tag,scene,resolution,gfx,fps,fps_p1,frame_p95_ms,sim_tick_ms,ticks_per_frame,sync_ms_per_frame,views_ms,gpu_ms,draws,mem_mb,maps,entities,build_ms,screen_ms"

var main: Node = null
var dev: Node = null              # DevRunner (perf_force_raid, _perf_primed)
var _rows: Array = []             # linhas do CSV (sem data/commit/tag)
var _fight := false
var _keep_alive := false

## Roda as cenas pedidas (vazio = todas) e fecha o jogo.
func run(only: PackedStringArray, tag: String) -> void:
	await get_tree().create_timer(1.0).timeout
	var p: SimEntity = Sim.player
	p.brain = null
	main.controller.set_physics_process(false)        # a bancada manda os comandos
	p.level = LEVEL
	Sim._gear_bot(p)
	Sim._skill_bot(p)
	p.recompute_stats()
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for sc: Dictionary in SCENES + EXTRA_SCENES:
		if (only.is_empty() and sc in SCENES) or str(sc["id"]) in only:
			await _scene(sc)
	_write_csv(tag)
	get_tree().quit()

func _process(_delta: float) -> void:
	var p: SimEntity = Sim.player
	if p == null:
		return
	p.hp = p.stats.max_hp                 # a bancada mede o mundo, não a sobrevivência do jogador
	p.mp = p.stats.max_mp
	if _keep_alive:
		p.iframe_left = 1.0                # luta de chefe com trace: o jogador fica na sala (sem morrer e voltar à cidade)
	Sim.set_player_command(fight_command(p, Sim.map_entities(p.map_id)) if _fight else InputCommand.new())

func _scene(sc: Dictionary) -> void:
	var p: SimEntity = Sim.player
	var mid: String = sc["map"]
	_fight = false
	if p.map_id != mid:
		var from := p.map_id
		Sim._change_map(p, mid, GameData.maps[mid].spawn_point)
		Sim._process_map_changes()
		await get_tree().process_frame
		while main.zone_busy:                    # tela de carregamento da troca (main._zone_transition)
			await get_tree().process_frame
		var screen: float = main.zone_screen_ms if main.zone_screen_on else 0.0
		print("BENCH map_change %s->%s build_ms=%.0f screen_ms=%.0f modelos_guardados=%d fases: %s" % [from, mid, main.map_build_ms, screen, ModelCache.held_count(), main.zone_phases])
		_rows.append(_row("change:%s->%s" % [from, mid], {"build_ms": main.map_build_ms, "screen_ms": screen}))
	if Sim.tiers_on:
		TierSystem.refresh(Sim, true)            # mapas congelados já no regime de jogo (sem esperar TIER_DEMOTE_S)
	if sc.has("level"):                          # cena com nível próprio (Concórdia no 60): reequipa como os bots
		p.level = int(sc["level"])
		Sim._gear_bot(p)
		Sim._skill_bot(p)
		p.recompute_stats()
	if sc.get("fight", false):
		p.position = busiest_spawner(Sim.maps[mid])
	if sc.get("boss", false):
		for e: SimEntity in Sim.map_entities(mid):
			if e.kind == SimEntity.Kind.MONSTER and e.monster_def.is_boss and e.is_alive():
				p.position = e.position + Vector3(4, 0, 4)
	if sc.has("boss_id"):
		for e: SimEntity in Sim.map_entities(mid):
			if e.kind == SimEntity.Kind.MONSTER and e.monster_def.id == str(sc["boss_id"]) and e.is_alive():
				p.position = e.position + Vector3(4, 0, 4)
	if sc.get("party", false):                   # grupo de bots do nível da cena ao lado do jogador
		var k := 0
		for cid in ["paladin", "bishop", "elementalist"]:
			var b := Sim.spawn_bot(GameData.classes[cid], "Bancada%d" % k, mid, p.position + Vector3(1.5 + k, 0, 1.5), p.level)
			Sim.party_invite(p, b)
			Sim.party_accept(b)
			k += 1
	if sc.get("raid", false):
		dev.perf_force_raid(0)
	if sc.get("creep", false):
		p.position = creep_spot(mid, GameData.maps[mid].spawn_point)
	_fight = sc.get("fight", false) or sc.get("boss", false) or sc.get("raid", false) or sc.has("boss_id")
	# assentar: spawners do mapa cheios e fila de bonecos de perto vazia por 1 s (como o --perf)
	var st0 := Time.get_ticks_usec()
	var calm := 0.0
	while true:
		await get_tree().process_frame
		var settle := (Time.get_ticks_usec() - st0) / 1_000_000.0
		var ok: bool = settle >= SETTLE_MIN_S and dev._perf_primed() and main.views_pending_near() == 0
		calm = calm + get_process_delta_time() if ok else 0.0
		if calm >= 1.0 or settle >= SETTLE_MAX_S:
			break
	var rid := get_viewport().get_viewport_rid()
	var frames: PackedFloat64Array = []
	var ticks0 := Sim.tick_count
	var wait0 := Sim.sync_wait_usec
	EntityView.prof_us = 0.0
	var tick_sum := 0.0
	var gpu := 0.0
	var draws := 0.0
	var t0 := Time.get_ticks_usec()
	var last := t0
	var trace: bool = sc.get("trace", false)
	_keep_alive = trace
	var sec := [0, 0.0, 0.0, 0.0, 0.0, 0.0]     # trace: quadros, gpu, draws, tick, cpu de render, pior quadro (ms) no segundo
	var sec_t0 := t0
	while Time.get_ticks_usec() - t0 < int(float(sc.get("measure", MEASURE_S)) * 1_000_000.0):
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) / 1000.0)
		last = now
		tick_sum += Sim.tick_usec
		var g := RenderingServer.viewport_get_measured_render_time_gpu(rid)
		var dc := Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		gpu += g
		draws += dc
		if trace:
			sec[0] += 1
			sec[1] += g
			sec[2] += dc
			sec[3] += Sim.tick_usec / 1000.0
			sec[4] += RenderingServer.viewport_get_measured_render_time_cpu(rid)
			sec[5] = maxf(sec[5], frames[frames.size() - 1])
			if now - sec_t0 >= 1_000_000:
				var hz := 0
				var m: Dictionary = Sim.maps.get(mid, {})
				for h: Dictionary in m.get("hazards", []):
					if h.get("invert", false):
						hz += 1
				var fn: int = maxi(1, sec[0])
				print("BENCHSEC %s t=%.0f fps=%.1f worst_ms=%.1f gpu_ms=%.2f rcpu_ms=%.2f draws=%.0f tick_ms=%.2f views=%d tide=%d fx=%d" % [sc["id"], (now - t0) / 1e6,
					fn / ((now - sec_t0) / 1e6), sec[5], sec[1] / fn, sec[4] / fn, sec[2] / fn, sec[3] / fn, main.views.size(), hz, main.fx.get_child_count() if main.fx else 0])
				sec = [0, 0.0, 0.0, 0.0, 0.0, 0.0]
				sec_t0 = now
	var n := maxi(1, frames.size())
	var secs := (Time.get_ticks_usec() - t0) / 1_000_000.0
	var m := {
		"fps": n / secs, "fps_p1": 1000.0 / maxf(0.001, percentile(frames, 0.99)), "frame_p95_ms": percentile(frames, 0.95),
		"sim_tick_ms": tick_sum / n / 1000.0, "ticks_per_frame": float(Sim.tick_count - ticks0) / n,
		"sync_ms_per_frame": (Sim.sync_wait_usec - wait0) / 1000.0 / n, "views_ms": EntityView.prof_us / n / 1000.0,
		"gpu_ms": gpu / n, "draws": draws / n, "mem_mb": Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		"maps": Sim.maps.size(), "entities": Sim.entities.size()}
	print("BENCH %s fps=%.1f p1=%.1f frame_p95_ms=%.1f sim_tick_ms=%.2f ticks_per_frame=%.2f sync_ms=%.2f views_ms=%.2f gpu_ms=%.2f draws=%.0f mem_mb=%.0f maps=%d entities=%d" % [
		sc["id"], m["fps"], m["fps_p1"], m["frame_p95_ms"], m["sim_tick_ms"], m["ticks_per_frame"], m["sync_ms_per_frame"],
		m["views_ms"], m["gpu_ms"], m["draws"], m["mem_mb"], m["maps"], m["entities"]])
	_rows.append(_row(str(sc["id"]), m))
	_fight = false
	_keep_alive = false

## Ponto a 8 m do nó da colmeia vivo mais perto de `from` (dentro da biomassa dele, olhando a beira).
static func creep_spot(mid: String, from: Vector3) -> Vector3:
	var best := from
	var bd := INF
	for e: SimEntity in Sim.map_entities(mid):
		if e.is_alive() and e.monster_def != null and not e.monster_def.creep_node.is_empty():
			var d := e.position.distance_to(from)
			if d < bd:
				bd = d
				best = e.position + (from - e.position).normalized() * 8.0
	return best

## Uma linha do CSV (sem data/commit/tag) com as colunas de CSV_HEADER; o que faltar sai vazio.
func _row(scene: String, m: Dictionary) -> String:
	var size := get_viewport().get_visible_rect().size
	return csv_fields(scene, "%dx%d" % [size.x, size.y], str(GraphicsSettings.preset), m)

func _write_csv(tag: String) -> void:
	var path := ProjectSettings.globalize_path(CSV_PATH)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var is_new := not FileAccess.file_exists(path)
	var f := FileAccess.open(path, FileAccess.READ_WRITE if not is_new else FileAccess.WRITE)
	if f == null:
		push_error("BENCH não abriu %s" % path)
		return
	f.seek_end()
	if is_new:
		f.store_line(CSV_HEADER)
	var out := []
	OS.execute("git", ["rev-parse", "--short", "HEAD"], out)
	var commit := str(out[0]).strip_edges() if out.size() > 0 else ""
	var date := Time.get_datetime_string_from_system()
	for r in _rows:
		f.store_line("%s,%s,%s,%s" % [date, commit, tag.replace(",", " "), r])
	f.close()
	print("BENCH csv %s linhas=%d" % [path, _rows.size()])

## Campos do CSV a partir de cena, resolução, preset e números (puro: há check). Ordem de CSV_HEADER a partir de `scene`.
static func csv_fields(scene: String, resolution: String, gfx: String, m: Dictionary) -> String:
	var cols := ["fps", "fps_p1", "frame_p95_ms", "sim_tick_ms", "ticks_per_frame", "sync_ms_per_frame", "views_ms", "gpu_ms",
		"draws", "mem_mb", "maps", "entities", "build_ms", "screen_ms"]
	var parts := [scene, resolution, gfx]
	for c in cols:
		parts.append("%.2f" % float(m[c]) if m.has(c) else "")
	return ",".join(parts)

## Valor no quantil q (0..1) de uma lista de amostras (puro: há check). Lista vazia = 0.
static func percentile(values: PackedFloat64Array, q: float) -> float:
	if values.is_empty():
		return 0.0
	var s := values.duplicate()
	s.sort()
	return s[clampi(int(ceil(q * s.size())) - 1, 0, s.size() - 1)]

## Centro do spawner com mais monstros vivos do mapa (onde a briga do campo é maior).
static func busiest_spawner(m: Dictionary) -> Vector3:
	var best := Vector3.ZERO
	var most := -1
	for sp: Dictionary in m["spawners"]:
		var n: int = (sp["alive"] as Array).size()
		if n > most:
			most = n
			best = sp["def"]["pos"]
	return best

## Comando de briga: anda até o monstro vivo mais perto e bate (com uma skill de vez em quando), como o --soak.
static func fight_command(p: SimEntity, ents: Array) -> InputCommand:
	var best: SimEntity = null
	var bd := 1e9
	for e: SimEntity in ents:
		if e.kind == SimEntity.Kind.MONSTER and e.is_alive():
			var d: float = e.position.distance_squared_to(p.position)
			if d < bd:
				bd = d
				best = e
	var cmd := InputCommand.new()
	if best:
		var to := best.position - p.position
		cmd.aim = best.position
		if to.length() > 2.0:
			cmd.move = Vector2(to.x, to.z).normalized()
		else:
			cmd.attack = true
			cmd.skill_slot = (Engine.get_process_frames() / 10) % 6 if Engine.get_process_frames() % 10 == 0 else -1
	return cmd
