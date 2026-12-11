class_name CreepSystem
extends RefCounted
## Biomassa do enxame (GDD ato4-enxame-50-55 §7.1). Estado só em m["creep"], criado no load_map quando o mapa tem
## spawner de nó (MonsterDef.creep_node); mapa sem nó não paga nada. Casas de Balance.CREEP_CELL m:
##   mask  = 1 a casa pode ter biomassa (sólido, água, vila, cristal, chegada e NPC de serviço ficam 0)
##   cover = quantos nós cobrem a casa (teto 255)
##   force = sobreposição de arena (0 normal, 1 forçada, 2 limpa; set_region)
## Biomassa efetiva = force 1, ou force 0 e cover > 0. Cada nó guarda `cells` (casas do raio em ordem de distância)
## e o cursor `grown`: cells[0 .. grown) são dele. Cresce/recua a cada CREEP_TICK_S; o efeito em quem pisa sai a cada
## CREEP_EFFECT_S (sem alocar no caminho comum: só renova o `remaining` do buff que já existe).

const FORCE_ON := 1
const FORCE_OFF := 2

static var _drop: Array[int] = []           # nós que terminaram de recuar neste passo (reusado)

## O mapa tem algum spawner de nó?
static func map_has_nodes(def: MapDef) -> bool:
	for sp in def.spawners:
		var md: MonsterDef = GameData.monsters.get(str(sp.get("monster_id", "")))
		if md != null and not md.creep_node.is_empty():
			return true
	return false

## Monta m["creep"] (grade + máscara). Chamada no load_map logo depois de MapGeometry.build_collider_grid.
static func build(sim: WorldSim, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	if not map_has_nodes(def):
		return
	var cell: float = Balance.CREEP_CELL
	var half := def.half()
	var w := maxi(1, ceili(half.x * 2.0 / cell))
	var h := maxi(1, ceili(half.y * 2.0 / cell))
	var mask := PackedByteArray()
	mask.resize(w * h)
	var cover := PackedByteArray()
	cover.resize(w * h)
	var force := PackedByteArray()
	force.resize(w * h)
	var safe: Array = SiegeSystem.safe_points(def)
	var safe_r2: float = Balance.CREEP_SAFE_R * Balance.CREEP_SAFE_R
	var town_all := def.is_town and def.town_radius <= 0.0
	var town_r: float = def.town_radius + Balance.CREEP_TOWN_MARGIN
	for iz in h:
		for ix in w:
			var p := Vector3(-half.x + (float(ix) + 0.5) * cell, 0.0, -half.y + (float(iz) + 0.5) * cell)
			var ok := not town_all and MapGeometry.is_walkable(sim, p, def, 0.1)
			if ok and def.town_radius > 0.0 and Vector2(p.x - def.town_center.x, p.z - def.town_center.z).length() <= town_r:
				ok = false
			if ok:
				for q in safe:
					var sq: Vector3 = q
					if Vector2(p.x - sq.x, p.z - sq.z).length_squared() <= safe_r2:
						ok = false
						break
			mask[iz * w + ix] = 1 if ok else 0
	m["creep"] = {"cell": cell, "ox": -half.x, "oz": -half.y, "w": w, "h": h, "mask": mask, "cover": cover, "force": force,
		"nodes": {}, "dirty": false, "t": 0.0, "fx_t": 0.0, "force_by": {}}

## Índice da casa de `p` (-1 = fora da grade).
static func cell_of(c: Dictionary, p: Vector3) -> int:
	var cell: float = c["cell"]
	var ix := floori((p.x - float(c["ox"])) / cell)
	var iz := floori((p.z - float(c["oz"])) / cell)
	var w: int = c["w"]
	if ix < 0 or iz < 0 or ix >= w or iz >= int(c["h"]):
		return -1
	return iz * w + ix

## Biomassa efetiva no ponto (mapa já em mãos).
static func creep_on(m: Dictionary, p: Vector3) -> bool:
	var c: Dictionary = m.get("creep", {})
	if c.is_empty():
		return false
	var i := cell_of(c, p)
	if i < 0:
		return false
	var f: int = (c["force"] as PackedByteArray)[i]
	if f != 0:
		return f == FORCE_ON
	return (c["cover"] as PackedByteArray)[i] > 0

static func creep_at(sim: WorldSim, map_id: String, p: Vector3) -> bool:
	return sim.maps.has(map_id) and creep_on(sim.maps[map_id], p)

## Estado só de leitura (apresentação e testes); {} = mapa sem biomassa.
static func creep_grid(sim: WorldSim, map_id: String) -> Dictionary:
	if not sim.maps.has(map_id):
		return {}
	return sim.maps[map_id].get("creep", {})

# ---------------------------------------------------------------------------
# Nós
# ---------------------------------------------------------------------------

## Nó nasceu (WorldSim.spawn_monster). Começo cheio: enchimento do spawner no carregamento, ou jogador fora do mapa /
## a mais de CREEP_FULL_SPAWN_DIST m. À vista cresce do zero (ou do que o nó velho do lugar ainda cobre).
static func on_node_spawn(sim: WorldSim, e: SimEntity, spawner) -> void:
	if not sim.maps.has(e.map_id) or not sim.maps[e.map_id].has("creep"):
		return
	var full := true
	if spawner != null and (spawner as Dictionary).get("primed", false) or spawner == null:
		var p := sim.player
		full = p == null or p.map_id != e.map_id or p.position.distance_to(e.position) > Balance.CREEP_FULL_SPAWN_DIST
	add_node(sim, e, full)

## Registra o nó `e` (cells em ordem de distância; empate pelo índice). `full` = cursor já no fim.
static func add_node(sim: WorldSim, e: SimEntity, full: bool) -> void:
	var m: Dictionary = sim.maps[e.map_id]
	var c: Dictionary = m["creep"]
	var radius: float = float(e.monster_def.creep_node.get("radius", 0.0))
	if not e.spawner_ref.is_empty():                       # raio do lugar (Blender: creep_hint.nodes -> spawner `creep_radius`)
		radius = float((e.spawner_ref["def"] as Dictionary).get("creep_radius", radius))
	var cell: float = c["cell"]
	var w: int = c["w"]
	var h: int = c["h"]
	var mask: PackedByteArray = c["mask"]
	var ox: float = c["ox"]
	var oz: float = c["oz"]
	var keys: Array[Vector2i] = []
	var r2 := radius * radius
	var x0 := maxi(0, floori((e.position.x - radius - ox) / cell))
	var x1 := mini(w - 1, floori((e.position.x + radius - ox) / cell))
	var z0 := maxi(0, floori((e.position.z - radius - oz) / cell))
	var z1 := mini(h - 1, floori((e.position.z + radius - oz) / cell))
	for iz in range(z0, z1 + 1):
		for ix in range(x0, x1 + 1):
			var i := iz * w + ix
			if mask[i] == 0:
				continue
			var dx := ox + (float(ix) + 0.5) * cell - e.position.x
			var dz := oz + (float(iz) + 0.5) * cell - e.position.z
			var d2 := dx * dx + dz * dz
			if d2 <= r2:
				keys.append(Vector2i(int(d2 * 1000.0), i))
	keys.sort()
	var cells := PackedInt32Array()
	cells.resize(keys.size())
	for k in keys.size():
		cells[k] = keys[k].y
	var cover: PackedByteArray = c["cover"]
	var grown := cells.size() if full else 0
	# renasceu antes de o velho recuar tudo: herda o que o velho ainda cobre (sem piscar) e o velho sai
	var nodes: Dictionary = c["nodes"]
	var old_id := -1
	for nid in nodes:
		var o: Dictionary = nodes[nid]
		if not o["alive"] and Vector2(o["x"] - e.position.x, o["z"] - e.position.z).length() <= radius * 0.5:
			old_id = nid
			break
	if old_id >= 0:
		var o: Dictionary = nodes[old_id]
		var ocells: PackedInt32Array = o["cells"]
		var had := {}
		for k in int(o["grown"]):
			had[ocells[k]] = true
		if not full:
			while grown < cells.size() and had.has(cells[grown]):
				grown += 1
		for k in grown:
			cover[cells[k]] = mini(255, cover[cells[k]] + 1)
		for k in int(o["grown"]):
			cover[ocells[k]] = maxi(0, cover[ocells[k]] - 1)
		nodes.erase(old_id)
	else:
		for k in grown:
			cover[cells[k]] = mini(255, cover[cells[k]] + 1)
	nodes[e.id] = {"cells": cells, "grown": grown, "alive": true, "mother": bool(e.monster_def.creep_node.get("mother", false)),
		"x": e.position.x, "z": e.position.z}
	if grown > 0 or old_id >= 0:
		c["dirty"] = true

## Nó morreu (_kill): passa a recuar.
static func on_node_death(sim: WorldSim, e: SimEntity) -> void:
	if not e.spawner_ref.is_empty() and (e.spawner_ref["def"] as Dictionary).has("opens"):     # válvula (dg_digest): abre enquanto o nó não volta
		WorldState.set_mark(sim, str(e.spawner_ref["def"]["opens"]), Balance.VALVE_OPEN_S, e.map_id)
	var c: Dictionary = creep_grid(sim, e.map_id)
	if c.is_empty() or not (c["nodes"] as Dictionary).has(e.id):
		return
	c["nodes"][e.id]["alive"] = false

# ---------------------------------------------------------------------------
# Tick do mapa (tempo somado: mapa longe roda a cada AWAY_MAP_EVERY com o passo somado)
# ---------------------------------------------------------------------------

static func tick(sim: WorldSim, m: Dictionary, dt: float) -> void:
	var c: Dictionary = m["creep"]
	c["t"] = float(c["t"]) + dt
	while float(c["t"]) >= Balance.CREEP_TICK_S:
		c["t"] = float(c["t"]) - Balance.CREEP_TICK_S
		_step(sim, c)
	if c["dirty"]:
		c["dirty"] = false
		Events.post(&"creep_changed", str(m["def"].id))
	c["fx_t"] = float(c["fx_t"]) + dt
	if float(c["fx_t"]) >= Balance.CREEP_EFFECT_S:
		c["fx_t"] = float(c["fx_t"]) - Balance.CREEP_EFFECT_S
		_effects(sim, m, c)

## Um passo de crescimento/recuo (cada casa só mexe no seu byte de `cover`).
static func _step(sim: WorldSim, c: Dictionary) -> void:
	var nodes: Dictionary = c["nodes"]
	if nodes.is_empty():
		return
	var cover: PackedByteArray = c["cover"]
	var mother_alive := false
	for nid in nodes:
		var n: Dictionary = nodes[nid]
		if n["alive"]:
			var ent: SimEntity = sim.entities.get(nid)
			if ent == null or not ent.is_alive():
				n["alive"] = false                  # sumiu sem _kill (despawn): recua igual
			elif n["mother"]:
				mother_alive = true
	_drop.clear()
	for nid in nodes:
		var n: Dictionary = nodes[nid]
		var cells: PackedInt32Array = n["cells"]
		var g: int = n["grown"]
		if n["alive"]:
			var mult: float = Balance.CREEP_MOTHER_MULT if (n["mother"] or mother_alive) else 1.0
			var to := mini(cells.size(), g + int(Balance.CREEP_GROW_CELLS * mult))
			if to > g:
				for k in range(g, to):
					cover[cells[k]] = mini(255, cover[cells[k]] + 1)
				n["grown"] = to
				c["dirty"] = true
		else:
			var to := maxi(0, g - Balance.CREEP_RECEDE_CELLS)
			if to < g:
				for k in range(g - 1, to - 1, -1):          # as mais longe saem primeiro
					cover[cells[k]] = maxi(0, cover[cells[k]] - 1)
				n["grown"] = to
				c["dirty"] = true
			if to == 0:
				_drop.append(nid)
	for nid in _drop:
		nodes.erase(nid)
	_drop.clear()

## Chefe de Mundo (MonstersCatalog.WORLD_BOSSES) ou lacaio dele: nunca regenera na biomassa (pedido 2026-12-11, CREEP_WORLD_BOSS_REGEN).
static func _world_boss_side(sim: WorldSim, e: SimEntity) -> bool:
	if Balance.CREEP_WORLD_BOSS_REGEN:
		return false
	if MonstersCatalog.WORLD_BOSSES.has(e.monster_def.id):
		return true
	var b: SimEntity = sim.entities.get(e.boss_id) if e.boss_id >= 0 else null
	return b != null and b.monster_def != null and MonstersCatalog.WORLD_BOSSES.has(b.monster_def.id)

## Efeito em quem está em cima (só entidades acordadas vivas). Renova pelo id; nada acontece fora da biomassa
## (o buff/debuff cai sozinho CREEP_STATUS_KEEP s depois).
static func _effects(sim: WorldSim, m: Dictionary, c: Dictionary) -> void:
	var step: float = Balance.CREEP_EFFECT_S
	var raid_boss_regen: bool = Balance.CREEP_RAID_BOSS_REGEN or RaidLadderSystem.raid_of_map((m["def"] as MapDef).id) == ""
	for e: SimEntity in m["entities"]:
		if e.dormant or not e.is_alive():
			continue
		var on := creep_on(m, e.position)
		if e.kind == SimEntity.Kind.MONSTER:
			var md := e.monster_def
			if md.faction != Balance.CREEP_SWARM_FACTION:
				continue
			if not e.spawner_ref.is_empty() and (e.spawner_ref["def"] as Dictionary).get("creep_only", false):
				if on:
					e.creep_off = 0.0
				else:
					e.creep_off += step
					if e.creep_off >= Balance.CREEP_WITHER_S:
						wither(sim, e)
						continue
			if not on:
				continue
			if not _renew(e.buffs, Balance.CREEP_SWARM_BUFF):
				e.put_buff({"id": Balance.CREEP_SWARM_BUFF, "remaining": Balance.CREEP_STATUS_KEEP, "speed_pct": Balance.CREEP_SWARM_SPEED_PCT, "mob_stat": true})
				e.recompute_stats()
			if e.hp < e.stats.max_hp and (raid_boss_regen or not (md.is_boss or e.boss_id >= 0)) and not _world_boss_side(sim, e):    # chefe de raide/de mundo e lacaios: sem regen
				e.hp = minf(e.stats.max_hp, e.hp + e.stats.max_hp * Balance.CREEP_SWARM_REGEN_PCT / 100.0 * step)
			continue
		if not on or not (e.is_character() or e.kind == SimEntity.Kind.SUMMON or (e.kind == SimEntity.Kind.NPC and e.guard)):
			continue
		if not e.buffs.is_empty() and _has(e.buffs, Balance.CREEP_SMOKE_BUFF):
			continue                                # Fumo de Fungo: o chão não pega
		if not _renew(e.debuffs, Balance.CREEP_DEBUFF):
			e.put_debuff({"id": Balance.CREEP_DEBUFF, "kind": Balance.CREEP_DEBUFF, "remaining": Balance.CREEP_STATUS_KEEP, "pct": -Balance.CREEP_SLOW_PCT})
		var floor_hp: float = e.stats.max_hp * Balance.CREEP_DRAIN_FLOOR
		if e.hp > floor_hp:
			var loss := minf(e.stats.max_hp * Balance.CREEP_DRAIN_PCT / 100.0 * step, e.hp - floor_hp)
			e.hp -= loss
			if e == sim.player and loss >= 1.0:
				Events.post(&"damage_dealt", e.id, e.id, int(loss), false, false, "dot")

## Renova o `remaining` do estado `id` se ele já existe (sem alocar).
static func _renew(list: Array, id: String) -> bool:
	for b in list:
		if b.get("id") == id:
			b["remaining"] = Balance.CREEP_STATUS_KEEP
			return true
	return false

static func _has(list: Array, id: String) -> bool:
	for b in list:
		if b.get("id") == id:
			return true
	return false

## Monstro de creep_only fora da biomassa por CREEP_WITHER_S: murcha sem XP, saque nem crédito (o recuo não paga).
static func wither(sim: WorldSim, e: SimEntity) -> void:
	e.hp = 0.0
	e.buffs.clear()
	e.debuffs.clear()
	e.aggro_target = -1
	e.threat.clear()
	e.set_state(SimEntity.State.DEAD)
	e.dead_time = 0.0
	Events.post(&"entity_died", e.id, -1)

## Ponto de nascer de spawner `creep_only`: até CREEP_SPAWN_TRIES sorteios em casa com biomassa (INF = espere).
static func creep_spawn_point(sim: WorldSim, m: Dictionary, center: Vector3, radius: float) -> Vector3:
	for _t in Balance.CREEP_SPAWN_TRIES:
		var p := MapGeometry.random_walkable(sim, m["def"], center, radius)
		if creep_on(m, p):
			return p
	return Vector3.INF

# ---------------------------------------------------------------------------
# Sobreposição de arena (chefes)
# ---------------------------------------------------------------------------

## Liga (mode 1), limpa (2) ou devolve ao normal (0) as casas do disco (ou meio disco N/S/E/W; norte = -z). Instantâneo:
## posta creep_changed na hora. A máscara continua valendo. `owner` = chefe que pediu (release desfaz).
static func set_region(sim: WorldSim, map_id: String, center: Vector3, radius: float, half: String, mode: int, owner: int = -1) -> void:
	var c: Dictionary = creep_grid(sim, map_id)
	if c.is_empty():
		return
	var cell: float = c["cell"]
	var w: int = c["w"]
	var h: int = c["h"]
	var ox: float = c["ox"]
	var oz: float = c["oz"]
	var mask: PackedByteArray = c["mask"]
	var force: PackedByteArray = c["force"]
	var r2 := radius * radius
	for iz in range(maxi(0, floori((center.z - radius - oz) / cell)), mini(h - 1, floori((center.z + radius - oz) / cell)) + 1):
		for ix in range(maxi(0, floori((center.x - radius - ox) / cell)), mini(w - 1, floori((center.x + radius - ox) / cell)) + 1):
			var i := iz * w + ix
			if mask[i] == 0:
				continue
			var dx := ox + (float(ix) + 0.5) * cell - center.x
			var dz := oz + (float(iz) + 0.5) * cell - center.z
			if dx * dx + dz * dz > r2:
				continue
			var out := (half == "N" and dz > 0.0) or (half == "S" and dz < 0.0) or (half == "E" and dx < 0.0) or (half == "W" and dx > 0.0)
			if not out:
				force[i] = mode
	if owner >= 0 and mode != 0:
		c["force_by"][owner] = true
	c["dirty"] = false
	Events.post(&"creep_changed", map_id)

## Chefe resetou/morreu: a arena que ele forçou volta ao normal.
static func release(sim: WorldSim, e: SimEntity) -> void:
	var c: Dictionary = creep_grid(sim, e.map_id)
	if c.is_empty() or not (c["force_by"] as Dictionary).has(e.id):
		return
	c["force_by"].erase(e.id)
	var force: PackedByteArray = c["force"]
	force.fill(0)
	Events.post(&"creep_changed", e.map_id)
