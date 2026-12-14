extends Node
## Sonda de seguidores nas masmorras (sem tela): o "jogador" (sem cérebro, imortal) anda pela masmorra de ponto em ponto
## (os spawners, do mais perto ao mais longe, por um caminho A* numa grade de 1 m) com 4 bots no grupo dele, sem monstros.
## Mede, por mapa: quanto cada seguidor fica para trás (FAR = mais de FAR_M m por mais de FAR_S s), pulos de volta
## (rede de segurança BotDungeon.rejoin / party_catchup: o corpo anda mais de JUMP_M m num passo) e a maior distância.
##   godot --headless --path . tools/tests/follow_probe.tscn -- [--maps=a,b] [--class=assassin] [--speed=<m/s>] [--verbose]
## Sem --maps: as masmorras do catálogo (parent_map) e as instâncias com JSON (Fendas, temáticas).
## Saída: FOLLOW <mapa> pontos= m= far_ep= far_s= jumps= max_gap= p95_gap= (por mapa) e FOLLOW_SUM.

const DT := 1.0 / 60.0
const FAR_M := 14.0
const FAR_S := 6.0
const JUMP_M := 4.0
const COMP := ["paladin:guardiao", "bishop:sacerdote", "elementalist:", "ranger:"]

var _verbose := false
var _speed := 0.0
var _class := "paladin"
var _trace_t := 0.0
var _trace_name := ""

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	_verbose = DevArgs.has("--verbose")
	_speed = float(DevArgs.value("--speed", "0"))       # 0 = o passo da classe do jogador
	_class = DevArgs.value("--class", "paladin")
	_trace_name = DevArgs.value("--trace", ":").get_slice(":", 0)       # --trace=F3:35 = posição de F3 a cada passo por 1 s
	_trace_t = float(DevArgs.value("--trace", ":0").get_slice(":", 1))
	seed(7)
	Sim.rng.seed = 7
	var ids: Array = Array(DevArgs.value("--maps", "").split(",", false))
	if ids.is_empty():
		ids = _dungeon_ids()
	var tot := {"far_ep": 0, "jumps": 0, "maps": 0, "bad": []}
	for id in ids:
		var r := _run(str(id))
		if r.is_empty():
			continue
		tot["maps"] += 1
		tot["far_ep"] += int(r["far_ep"])
		tot["jumps"] += int(r["jumps"])
		if int(r["far_ep"]) > 0 or int(r["jumps"]) > 0:
			tot["bad"].append(id)
	print("FOLLOW_SUM mapas=%d far_ep=%d jumps=%d com_problema=%s" % [tot["maps"], tot["far_ep"], tot["jumps"], ",".join(tot["bad"])])
	get_tree().quit()

static func _dungeon_ids() -> Array:
	var out: Array = []
	for mid in GameData.maps:
		var d: MapDef = GameData.maps[mid]
		if d.interior or d.is_town:
			continue
		if d.parent_map != "" or not d.dungeon.is_empty() or d.instance:
			out.append(mid)
	out.sort()
	return out

## MapDef que dá para carregar fora da instância: cópia com instance = false (a Fenda/temática só existe aberta).
static func _loadable(id: String) -> MapDef:
	var d: MapDef = GameData.maps.get(id)
	if d == null:
		return null
	if not d.instance:
		return d
	var c: MapDef = d.duplicate(true)
	c.instance = false
	return c

func _run(id: String) -> Dictionary:
	var def := _loadable(id)
	if def == null:
		return {}
	Sim.reset_world()
	if ThemeDungeonSystem.is_theme(def.id):
		Sim.rift_run = {"map": def.id}        # temática só carrega "aberta"; a corrida não importa aqui (sem monstros)
	Sim.load_map(def)
	Sim.rift_run = {}
	var m: Dictionary = Sim.maps.get(def.id, {})
	if m.is_empty():
		print("FOLLOW %s SKIP (não carregou)" % id)
		return {}
	for sp: Dictionary in m["spawners"]:
		sp["spent"] = true
		sp["primed"] = true
	for o: SimEntity in (m["entities"] as Array).duplicate():
		if o.kind == SimEntity.Kind.MONSTER:
			Sim.despawn(o)
	var start := def.spawn_point
	if not Sim.is_walkable(start, def, 0.45):
		start = MapGeometry.random_walkable(Sim, def, start, 6.0)
	var grid := _grid(def)
	var pts := _tour(def, grid, start)
	if pts.size() < 2:
		print("FOLLOW %s SKIP (sem caminho)" % id)
		return {}
	var p: SimEntity = Sim.spawn_player(GameData.classes[_class], "Sonda", def.id)
	p.brain = null
	p.position = start
	p.level = 60                                # convite exige nível perto (PARTY_LEVEL_GAP)
	p.recompute_stats()
	var spd := _speed if _speed > 0.0 else p.stats.move_speed
	var bots: Array = []
	for i in COMP.size():
		var spec: String = COMP[i]
		var b: SimEntity = Sim.spawn_bot(GameData.classes[spec.get_slice(":", 0)], "F%d" % i, def.id, start + Vector3(i - 1.5, 0, -1.5), 60)
		if spec.get_slice(":", 1) != "":
			b.build_id = spec.get_slice(":", 1)
		Sim._skill_bot(b)
		b.recompute_stats()
		b.heal_full()
		Sim.party_invite(p, b)
		Sim.party_accept(b)
		bots.append(b)
	Sim.player = p
	var far_t := {}
	var last := {}
	var gaps: Array = []
	var far_ep := 0
	var far_s := 0.0
	var jumps := 0
	var max_gap := 0.0
	var i := 0
	var walked := 0.0
	var t := 0.0
	var wait := 0.0
	while i < pts.size() - 1 or wait < 4.0:
		if p.is_alive():
			p.hp = p.stats.max_hp
		var moved := false
		if i < pts.size() - 1:
			var a: Vector3 = p.position
			var to: Vector3 = pts[i + 1]
			var step := spd * DT
			var d := a.distance_to(to)
			if d <= step:
				p.position = to
				i += 1
			else:
				p.position = a + (to - a) / d * step
			var dir := to - a
			if dir.length() > 0.01:
				p.facing = atan2(dir.x, dir.z)
				p.velocity = dir.normalized() * spd
			walked += step
			moved = true
		else:
			wait += DT
			p.velocity = Vector3.ZERO
		var keep := p.position
		var kf := p.facing
		Sim.tick(DT)
		p.position = keep                       # o jogador é o roteiro (a sim não o empurra)
		p.facing = kf
		if moved:
			p.velocity = Vector3(sin(kf), 0.0, cos(kf)) * spd
		t += DT
		for b: SimEntity in bots:
			if b.map_id != def.id:
				continue
			if last.has(b.id) and b.position.distance_to(last[b.id]) > JUMP_M:
				jumps += 1
				if _verbose:
					print("  JUMP t=%.0f %s de (%.0f,%.0f) para (%.0f,%.0f) líder=(%.0f,%.0f)" % [t, b.name, last[b.id].x, last[b.id].z, b.position.x, b.position.z, p.position.x, p.position.z])
			if _trace_t > 0.0 and t >= _trace_t and t < _trace_t + 1.0 and b.name == _trace_name:
				var tb: BotBrain = b.brain
				print("    TR t=%.2f %s (%.2f,%.2f) vel=(%.1f,%.1f) alvo=%s" % [t, b.name, b.position.x, b.position.z, b.velocity.x, b.velocity.z, str(tb.trail_goal)])
			last[b.id] = b.position
			var g := b.position.distance_to(p.position)
			max_gap = maxf(max_gap, g)
			if int(t / DT) % 30 == 0:
				gaps.append(g)
			if g > FAR_M:
				far_t[b.id] = float(far_t.get(b.id, 0.0)) + DT
				if float(far_t[b.id]) >= FAR_S and float(far_t[b.id]) - DT < FAR_S:
					far_ep += 1
					if _verbose:
						var bb: BotBrain = b.brain
						print("  FAR t=%.0f %s gap=%.0f em (%.0f,%.0f) líder=(%.0f,%.0f) fase=%s caminho=%d" % [t, b.name, g, b.position.x, b.position.z, p.position.x, p.position.z, bb.dg_phase, bb.dg_path.size()])
				if float(far_t[b.id]) >= FAR_S:
					far_s += DT
					if _verbose and int(t / DT) % 120 == 0:
						var bb2: BotBrain = b.brain
						print("    LAG t=%.0f %s gap=%.0f (%.1f,%.1f) vel=%.1f estado=%d trilha=%d alvo=%s linha=%s" % [t, b.name, g, b.position.x, b.position.z, b.velocity.length(), b.state, bb2.trail.size(), str(bb2.trail_goal), str(MapGeometry.line_walkable(Sim, m, b.position, p.position, 0.0, 0.4))])
			else:
				far_t[b.id] = 0.0
		if t > 1800.0:
			break
	if _verbose:
		for b: SimEntity in bots:
			print("  FIM %s mapa=%s grupo=%d líder_grupo=%d pos=(%.0f,%.0f) t=%.0f" % [b.name, b.map_id, b.party_id, p.party_id, b.position.x, b.position.z, t])
	gaps.sort()
	var p95: float = gaps[int(gaps.size() * 0.95)] if not gaps.is_empty() else 0.0
	print("FOLLOW %s pontos=%d m=%.0f far_ep=%d far_s=%.0f jumps=%d max_gap=%.0f p95_gap=%.1f dungeon=%s" % [id, pts.size(), walked, far_ep, far_s, jumps, max_gap, p95, str(not def.dungeon.is_empty())])
	return {"far_ep": far_ep, "jumps": jumps}

## Grade andável de 1 m (raio de corpo do jogador) sobre o tamanho do mapa.
static func _grid(def: MapDef) -> Dictionary:
	var w := int(def.size.x) + 1
	var h := int(def.size.y) + 1
	var ok := PackedByteArray()
	ok.resize(w * h)
	for z in h:
		for x in w:
			var q := Vector3(x - def.size.x * 0.5, 0.0, z - def.size.y * 0.5)
			ok[z * w + x] = 1 if Sim.is_walkable(q, def, 0.5) else 0
	return {"w": w, "h": h, "ok": ok, "ox": -def.size.x * 0.5, "oz": -def.size.y * 0.5}

static func _cell(g: Dictionary, p: Vector3) -> int:
	var x := clampi(int(round(p.x - float(g["ox"]))), 0, int(g["w"]) - 1)
	var z := clampi(int(round(p.z - float(g["oz"]))), 0, int(g["h"]) - 1)
	return z * int(g["w"]) + x

static func _pos(g: Dictionary, c: int) -> Vector3:
	return Vector3(float(c % int(g["w"])) + float(g["ox"]), 0.0, float(c / int(g["w"])) + float(g["oz"]))

## BFS (8 vizinhos) de `from`: devolve o array de pais (-1 = não alcançado, -2 = origem).
static func _bfs(g: Dictionary, from: int) -> PackedInt32Array:
	var w := int(g["w"])
	var n := w * int(g["h"])
	var ok: PackedByteArray = g["ok"]
	var par := PackedInt32Array()
	par.resize(n)
	par.fill(-1)
	par[from] = -2
	var q := PackedInt32Array([from])
	var head := 0
	while head < q.size():
		var c := q[head]
		head += 1
		var cx := c % w
		for dz in [-1, 0, 1]:
			for dx in [-1, 0, 1]:
				if dx == 0 and dz == 0:
					continue
				var nx: int = cx + dx
				var nc: int = c + dz * w + dx
				if nx < 0 or nx >= w or nc < 0 or nc >= n or par[nc] != -1 or ok[nc] == 0:
					continue
				if dx != 0 and dz != 0 and (ok[c + dx] == 0 or ok[c + dz * w] == 0):
					continue                    # sem cortar quina
				par[nc] = c
				q.append(nc)
	return par

## Roteiro: da chegada a cada spawner alcançável (o mais perto pelo caminho), caminho simplificado em pontos.
static func _tour(def: MapDef, g: Dictionary, start: Vector3) -> Array:
	var goals: Array = []
	for sp: Dictionary in def.spawners:
		goals.append(sp["pos"] as Vector3)
	var out: Array = [start]
	var cur := _cell(g, start)
	var ok: PackedByteArray = g["ok"]
	if ok[cur] == 0:
		return out
	while not goals.is_empty():
		var par := _bfs(g, cur)
		var best := -1
		var bd := INF
		var bc := -1
		for k in goals.size():
			var gc := _near_ok(g, goals[k] as Vector3, par)
			if gc < 0:
				continue
			var d: float = (goals[k] as Vector3).distance_to(_pos(g, cur))
			if d < bd:
				bd = d
				best = k
				bc = gc
		if best < 0:
			break
		goals.remove_at(best)
		var chain: Array = []
		var c := bc
		while c >= 0:
			chain.push_front(_pos(g, c))
			c = par[c]
		for k in range(1, chain.size(), 3):
			out.append(chain[k])
		out.append(chain[chain.size() - 1])
		cur = bc
	return out

## Célula alcançada mais perto do ponto (até 6 m), -1 = nenhuma.
static func _near_ok(g: Dictionary, p: Vector3, par: PackedInt32Array) -> int:
	var c0 := _cell(g, p)
	if par[c0] != -1:
		return c0
	var w := int(g["w"])
	for r in range(1, 7):
		for dz in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var c := c0 + dz * w + dx
				if c >= 0 and c < par.size() and par[c] != -1:
					return c
	return -1
