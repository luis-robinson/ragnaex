class_name DungeonEventSystem
extends RefCounted
## Evento do meio da masmorra grande do 60 (GDD fim-de-jogo-60-masmorras-raides §3.1/§3.2/§3.3). Um despacho por `kind`:
##   "tournament" (Arena Eterna, M1) · "candles" (Vel'Thar, Velas Negras) · "escort" (Kharzun, O Anão Ferreiro) ·
##   "mirrors" (Lumeria, A Dança dos Espelhos) · "nodes" (Colmeia, Queimar a Biomassa). Tipo desconhecido = sem evento.
## Chamado pelo RiftSystem/InstanceSystem (tick, on_kill, gate_closed, info, place, use); sem estado próprio.
## Contrato:
## - Dados: MapDef.dungeon.event = {hall (salão em dungeon.halls), kind, doors [[x, z, rot, largura]...], spots [[x, z]...],
##   braziers [[x, z]...] (Torneio: só visual; Velas: as velas), route [[x, z]...] (escolta), mirrors [[x, z]...], nodes [[x, z]...]}.
##   As portas são colisores `rift_gate` "event" (MapsCatalog.dungeon_gate_obstacles), as mesmas em todo tipo.
## - Estado: sim.rift_run["event"] = {kind, hall: [Vector3, r], spots: [Vector3], state, wave, waves, alive: [ids], next_at, after_boss,
##   fails, + do tipo: points (velas/espelhos/nós), lit/gnodes (velas), route/length/progress/smith (escolta), order/step/seq/seqs/
##   lit_i/until/pause/stepped/on (espelhos), node_ids (nós)}.
##   state: "none" (sem evento) | "idle" -> "running" -> "done"; "running" -> "idle" de novo se o grupo inteiro morre (tudo do
##   evento volta ao começo; o resto da masmorra fica como está).
## - Começa: o chefe de ordem `after_boss` (1) morto e um membro vivo do grupo do jogador dentro do salão. As portas fecham
##   (MapGeometry.sync_stage) enquanto corre e abrem no "done". Monstros do evento nascem na instância (RiftSystem.prepare: escala
##   da dificuldade), já brigando (com o membro vivo mais perto; na escolta, com o ferreiro); leva viva no teto DG60_EVENT_MAX_ALIVE.
## - Torneio: DG60_EVENT_WAVES ondas (DG60_EVENT_WAVE_SIZE[i] do DG60_EVENT_POOL, a última + DG60_EVENT_ELITE); a última limpa = done.
## - Velas: cada vela é um objeto no m["gather"] ("rift": -1, "event": i; `place` no abrir), pronta só com o evento correndo; F
##   (jogador ou bot: GatherSystem, canal de GATHER_TIME s que o golpe não corta) -> `use` acende. Levas de DG60_EVENT_CANDLE_WAVE
##   mortos a cada DG60_EVENT_CANDLE_EVERY s enquanto houver vela apagada. Todas acesas + leva morta = done.
## - Escolta: o Ferreiro Anão (NPC sentinela sem cérebro, eco do DG60_EVENT_ESCORT_FIGHTER, vida DG60_EVENT_ESCORT_HP × a média do
##   grupo) anda a `route` a DG60_EVENT_ESCORT_SPEED m/s só com alguém do grupo a até DG60_EVENT_ESCORT_NEAR m. Levas vão nele.
##   Morreu = recomeça: some a leva, ele renasce no início (progress 0, `fails` + 1), portas como estão. Chegou ao fim = done.
## - Espelhos: ordem dos 5 pelo rng da sim; um acende por vez (`lit_i`) e alguém do grupo pisa nele (a DG60_EVENT_MIRROR_R m) em
##   DG60_EVENT_MIRROR_WINDOW s. Entrar num espelho ainda não pisado da sequência que não é o aceso, ou o tempo acabar = leva de
##   castigo, `fails` + 1 e a sequência recomeça (ordem nova). DG60_EVENT_MIRROR_SEQS sequências + leva morta = done.
## - Nós: 3 DG60_EVENT_NODE_ID nos `nodes` (cospem Roedores; a biomassa do CreepSystem recua quando cada um cai) + levas do enxame
##   a cada DG60_EVENT_NODE_EVERY s. Os 3 mortos = done.
## - Eventos rift_changed(id, ...): "event_start", "event_wave", "event_progress", "event_fail", "event_done", "event_reset".
## Ex.: `DungeonEventSystem.setup(def)`; `DungeonEventSystem.info(sim)` = {state, wave, waves, name, kind, have, need, text}.

## Nome do evento para o jogador, pelo tipo ("" = sem evento).
const NAMES := {"tournament": "Torneio", "candles": "Velas Negras", "escort": "O Anão Ferreiro", "mirrors": "A Dança dos Espelhos",
	"nodes": "Queimar a Biomassa"}
## Pontos próprios que o tipo exige (chave do bloco "event"; sem eles = sem evento).
const NEEDS := {"candles": "braziers", "escort": "route", "mirrors": "mirrors", "nodes": "nodes"}
const SMITH_ID := "dg60_smith"

static func _pts(ev: Dictionary, key: String) -> Array:
	var out: Array = []
	for q in ev.get(key, []):
		out.append(Vector3(float(q[0]), 0.0, float(q[1])))
	return out

## Estado inicial do evento a partir do MapDef ({"state": "none"} sem evento).
static func setup(def: MapDef) -> Dictionary:
	var ev: Variant = def.dungeon.get("event", {})
	if not (ev is Dictionary) or (ev as Dictionary).is_empty() or not NAMES.has(str((ev as Dictionary).get("kind", "tournament"))):
		return {"state": "none", "wave": 0, "waves": 0}      # tipo que a sim não conhece: sem evento
	var kind := str(ev.get("kind", "tournament"))
	if NEEDS.has(kind) and _pts(ev, str(NEEDS[kind])).is_empty():
		return {"state": "none", "wave": 0, "waves": 0}
	var hall: Array = (def.dungeon.get("halls", {}) as Dictionary).get(str(ev.get("hall", "")), [])
	var center := Vector3(float(hall[0]), 0.0, float(hall[1])) if hall.size() >= 2 else def.spawn_point
	var spots: Array = _pts(ev, "spots")
	if spots.is_empty():
		spots = [center]
	var out := {"kind": kind, "hall": [center, float(hall[2]) if hall.size() >= 3 else 12.0], "spots": spots,
		"state": "idle", "wave": 0, "waves": Balance.DG60_EVENT_WAVES if kind == "tournament" else 0, "alive": [], "next_at": -1.0,
		"after_boss": int(ev.get("after_boss", 1)), "fails": 0, "spot_i": 0}
	match kind:
		"candles":
			out["points"] = _pts(ev, "braziers")
			out["lit"] = (out["points"] as Array).map(func(_p): return false)
			out["gnodes"] = []
		"escort":
			var route := _pts(ev, "route")
			var length := 0.0
			for i in range(1, route.size()):
				length += (route[i] as Vector3).distance_to(route[i - 1])
			out["route"] = route
			out["length"] = length
			out["progress"] = 0.0
			out["smith"] = -1
		"mirrors":
			out["points"] = _pts(ev, "mirrors")
			out["seqs"] = Balance.DG60_EVENT_MIRROR_SEQS
			_mirror_clear(out)
		"nodes":
			out["points"] = _pts(ev, "nodes")
			out["node_ids"] = []
	return out

static func _mirror_clear(ev: Dictionary) -> void:
	ev["order"] = []
	ev["step"] = 0
	ev["seq"] = 0
	ev["lit_i"] = -1
	ev["until"] = -1.0
	ev["pause"] = -1.0
	ev["stepped"] = (ev["points"] as Array).map(func(_p): return false)
	ev["on"] = {}

## Mapa da instância carregado e cheio (InstanceSystem.open): objetos do evento que moram no mapa (as velas, fora de uso até começar).
static func place(sim: WorldSim, m: Dictionary) -> void:
	var ev: Dictionary = sim.rift_run.get("event", {})
	if str(ev.get("kind", "")) != "candles" or str(ev.get("state", "none")) == "none":
		return
	var g: Array = m.get("gather", [])
	var nodes: Array = []
	var pts: Array = ev["points"]
	for i in pts.size():
		var node := {"item": "", "kind": "candle", "pos": pts[i], "ready_at": INF, "min": 0, "max": 0, "rift": -1, "event": i,
			"label": "Acender a vela negra"}
		g.append(node)
		nodes.append(node)
	m["gather"] = g
	ev["gnodes"] = nodes

## As portas do evento estão fechadas (o evento corre).
static func doors_closed(sim: WorldSim) -> bool:
	return str((sim.rift_run.get("event", {}) as Dictionary).get("state", "none")) == "running"

## Progresso do evento para o rastreador/sonda: [feito, total] no tipo (Torneio = ondas; Ferreiro = % do caminho).
static func progress_of(ev: Dictionary) -> Array:
	match str(ev.get("kind", "")):
		"candles":
			return [(ev["lit"] as Array).count(true), (ev["lit"] as Array).size()]
		"escort":
			return [roundi(100.0 * float(ev["progress"]) / maxf(0.01, float(ev["length"]))), 100]
		"mirrors":
			return [int(ev["seq"]), int(ev["seqs"])]
		"nodes":
			return [(ev["points"] as Array).size() - _nodes_alive(null, ev), (ev["points"] as Array).size()]
	return [int(ev.get("wave", 0)), int(ev.get("waves", 0))]

## Linha curta do progresso ("Velas 3/5", "Ferreiro 60%", "Sequência 2/3", "Nós 1/3", "Onda 2/3").
static func progress_text(ev: Dictionary) -> String:
	var pr := progress_of(ev)
	match str(ev.get("kind", "")):
		"candles":
			return "Velas %d/%d" % pr
		"escort":
			return "Ferreiro %d%%" % int(pr[0])
		"mirrors":
			return "Sequência %d/%d" % pr
		"nodes":
			return "Nós %d/%d" % pr
	return "Onda %d/%d" % pr

## Para a janela/rastreador: {state, wave, waves, name, kind, have, need, text, lit (espelho aceso: índice, -1), points}.
static func info(sim: WorldSim) -> Dictionary:
	var ev: Dictionary = sim.rift_run.get("event", {})
	var st := str(ev.get("state", "none"))
	var out := {"state": st, "wave": int(ev.get("wave", 0)), "waves": int(ev.get("waves", 0)),
		"name": str(NAMES.get(str(ev.get("kind", "")), "")), "kind": str(ev.get("kind", "")), "have": 0, "need": 0, "text": ""}
	if st == "none":
		return out
	var pr := progress_of(ev)
	out["have"] = int(pr[0])
	out["need"] = int(pr[1])
	out["text"] = progress_text(ev)
	out["fails"] = int(ev.get("fails", 0))
	if str(ev.get("kind", "")) == "mirrors":
		out["lit"] = int(ev["lit_i"])
	return out

## Membros vivos do grupo do jogador no mapa da corrida (o jogador e os bots do grupo).
static func _party_alive(sim: WorldSim, rid: String, p: SimEntity) -> Array:
	var out: Array = []
	for o: SimEntity in sim.maps[rid]["entities"]:
		if o.is_character() and o.is_alive() and (o == p or sim.same_party(o, p)):
			out.append(o)
	return out

## A cada tick com a Fenda grande aberta (RiftSystem.tick).
static func tick(sim: WorldSim, dt: float) -> void:
	var run := sim.rift_run
	var ev: Dictionary = run.get("event", {})
	var state := str(ev.get("state", "none"))
	if state == "none" or state == "done":
		return
	var rid := str(run["map"])
	var p: SimEntity = sim.entities.get(int(run["player"]))
	if p == null or not sim.maps.has(rid):
		return
	if state == "idle":
		if not _boss_dead(run, int(ev["after_boss"])):
			return
		var hall: Array = ev["hall"]
		for o: SimEntity in _party_alive(sim, rid, p):
			if o.position.distance_to(hall[0]) <= float(hall[1]):
				_start(sim, rid, ev, p)
				return
		return
	# correndo
	var party := _party_alive(sim, rid, p)
	if party.is_empty():
		reset(sim)
		return
	var alive: Array = ev["alive"]
	for i in range(alive.size() - 1, -1, -1):
		var mob: SimEntity = sim.entities.get(int(alive[i]))
		if mob == null or not mob.is_alive() or mob.map_id != rid:
			alive.remove_at(i)
	match str(ev["kind"]):
		"candles":
			_tick_candles(sim, rid, ev, party)
		"escort":
			_tick_escort(sim, rid, ev, party, dt)
		"mirrors":
			_tick_mirrors(sim, rid, ev, party)
		"nodes":
			_tick_nodes(sim, rid, ev, party)
		_:
			_tick_tournament(sim, rid, ev, p)

static func _tick_tournament(sim: WorldSim, rid: String, ev: Dictionary, p: SimEntity) -> void:
	if not (ev["alive"] as Array).is_empty():
		return
	if int(ev["wave"]) >= int(ev["waves"]):
		_done(sim, rid, ev, "O Torneio acabou: a arquibancada se cala e as portas se abrem.")
		return
	if float(ev["next_at"]) < 0.0:
		ev["next_at"] = sim.time + Balance.DG60_EVENT_WAVE_GAP
	elif sim.time >= float(ev["next_at"]):
		_wave(sim, rid, ev, p)

## Leva periódica dos tipos novos: `pool` × n a cada `every` s (teto de vivos). `on` = quem eles atacam (null = o membro mais perto).
static func _timed_wave(sim: WorldSim, rid: String, ev: Dictionary, party: Array, pool: Array, n: int, every: float, on: SimEntity = null) -> void:
	if sim.time < float(ev["next_at"]):
		return
	ev["next_at"] = sim.time + every
	_spawn(sim, rid, ev, party, pool, n, on)

static func _tick_candles(sim: WorldSim, rid: String, ev: Dictionary, party: Array) -> void:
	if not (ev["lit"] as Array).has(false):
		if (ev["alive"] as Array).is_empty():
			_done(sim, rid, ev, "As cinco velas negras ardem: os mortos se calam e as portas se abrem.")
		return
	_timed_wave(sim, rid, ev, party, Balance.DG60_EVENT_CANDLE_POOL, Balance.DG60_EVENT_CANDLE_WAVE, Balance.DG60_EVENT_CANDLE_EVERY)

## F numa vela (RiftSystem.use_object -> aqui; jogador ou bot do grupo). true = acendeu.
static func use(sim: WorldSim, e: SimEntity, node: Dictionary) -> bool:
	var ev: Dictionary = sim.rift_run.get("event", {})
	if str(ev.get("state", "")) != "running" or str(ev.get("kind", "")) != "candles" or e == null or not e.is_alive():
		return false
	var p: SimEntity = sim.entities.get(int(sim.rift_run["player"]))
	if e != p and not sim.same_party(e, p):
		return false
	var i := int(node.get("event", -1))
	var lit: Array = ev["lit"]
	if i < 0 or i >= lit.size() or bool(lit[i]):
		return false
	lit[i] = true
	node["ready_at"] = INF
	var rid := str(sim.rift_run["map"])
	Events.post(&"gathered", e.map_id, (sim.maps[rid].get("gather", []) as Array).find(node), e.id)
	Events.post(&"notification", "%s acendeu uma vela negra (%s)." % [e.name, progress_text(ev)])
	Events.post(&"rift_changed", rid, "event_progress")
	return true

static func _tick_escort(sim: WorldSim, rid: String, ev: Dictionary, party: Array, dt: float) -> void:
	var smith: SimEntity = sim.entities.get(int(ev["smith"]))
	if smith == null or not smith.is_alive() or smith.map_id != rid:
		_escort_fail(sim, rid, ev, party, smith)
		return
	var near := false
	for o: SimEntity in party:
		if o.position.distance_to(smith.position) <= Balance.DG60_EVENT_ESCORT_NEAR:
			near = true
			break
	if near:
		var before := progress_of(ev)[0] as int
		ev["progress"] = minf(float(ev["length"]), float(ev["progress"]) + Balance.DG60_EVENT_ESCORT_SPEED * dt)
		var at := _route_at(ev["route"], float(ev["progress"]))
		var step := at - smith.position
		smith.velocity = step / maxf(dt, 0.001)
		if step.length() > 0.01:
			smith.facing = atan2(step.x, step.z)
		smith.position = at
		if int(progress_of(ev)[0]) / 25 != before / 25:
			Events.post(&"rift_changed", rid, "event_progress")
	else:
		smith.velocity = Vector3.ZERO
	if float(ev["progress"]) >= float(ev["length"]) - 0.01:
		_clear_alive(sim, ev)
		sim.despawn(smith)
		ev["smith"] = -1
		_done(sim, rid, ev, "O Ferreiro Anão chegou à forja e destrava a porta: o caminho está livre.")
		return
	_timed_wave(sim, rid, ev, party, Balance.DG60_EVENT_ESCORT_POOL, Balance.DG60_EVENT_ESCORT_WAVE, Balance.DG60_EVENT_ESCORT_EVERY, smith)

## Ponto a `d` m do começo da rota.
static func _route_at(route: Array, d: float) -> Vector3:
	var left := d
	for i in range(1, route.size()):
		var a: Vector3 = route[i - 1]
		var b: Vector3 = route[i]
		var seg := a.distance_to(b)
		if left <= seg:
			return a.lerp(b, left / maxf(seg, 0.001))
		left -= seg
	return route[route.size() - 1]

## O ferreiro caiu: some a leva, ele volta ao começo da rota (portas como estão).
static func _escort_fail(sim: WorldSim, rid: String, ev: Dictionary, party: Array, smith: SimEntity) -> void:
	_clear_alive(sim, ev)
	if smith != null:
		sim.despawn(smith)
	ev["fails"] = int(ev["fails"]) + 1
	ev["progress"] = 0.0
	_spawn_smith(sim, rid, ev, party)
	ev["next_at"] = sim.time + Balance.DG60_EVENT_ESCORT_EVERY * 0.5
	Events.post(&"notification", "O Ferreiro Anão caiu! Ele se levanta na entrada: protejam-no de novo.")
	Events.post(&"rift_changed", rid, "event_fail")

## Ferreiro: NPC sentinela (os monstros o miram) sem cérebro (a sim o anda pela rota), eco do 60 com a vida pela média do grupo.
static func _spawn_smith(sim: WorldSim, rid: String, ev: Dictionary, party: Array) -> SimEntity:
	var route: Array = ev["route"]
	var face := atan2((route[1] as Vector3).x - (route[0] as Vector3).x, (route[1] as Vector3).z - (route[0] as Vector3).z) if route.size() > 1 else 0.0
	var npc := sim._spawn_npc({"id": SMITH_ID, "name": "Ferreiro Anão", "role": "escort", "pos": route[0], "look_seed": 6060,
		"facing": rad_to_deg(face), "fighter": Balance.DG60_EVENT_ESCORT_FIGHTER, "reach": -100.0}, rid)     # reach < 0: F não abre conversa
	npc.brain = null                                  # quem anda é a regra (sem GuardBrain: não sai da rota para brigar)
	if npc.monster_def != null:
		npc.monster_def = RiftSystem.echo_def(sim, npc.monster_def)
		var hp := 0.0
		for o: SimEntity in party:
			hp += o.stats.max_hp
		hp = hp / maxf(1.0, float(party.size())) * Balance.DG60_EVENT_ESCORT_HP
		npc.rift_level = 1
		npc.rift_atk_mult = 1.0
		npc.rift_hp_mult = 1.0
		npc.recompute_stats()
		npc.rift_hp_mult = hp / maxf(1.0, npc.stats.max_hp)
		npc.recompute_stats()
		npc.heal_full()
	ev["smith"] = npc.id
	return npc

static func _tick_mirrors(sim: WorldSim, rid: String, ev: Dictionary, party: Array) -> void:
	if int(ev["seq"]) >= int(ev["seqs"]):
		if (ev["alive"] as Array).is_empty():
			_done(sim, rid, ev, "Os espelhos se aquietam: a Dança acabou e as portas se abrem.")
		return
	var pts: Array = ev["points"]
	var stepped: Array = ev["stepped"]
	var on: Dictionary = ev["on"]
	var lit := int(ev["lit_i"])
	var hit := false
	for o: SimEntity in party:
		var k := _mirror_under(pts, o.position)
		var was := int(on.get(o.id, -1))
		on[o.id] = k
		if k < 0:
			continue
		if k == lit:
			hit = true
		elif k != was and not bool(stepped[k]) and lit >= 0:
			_mirror_fail(sim, rid, ev, party, "%s pisou no espelho errado!" % o.name)
			return
	if lit >= 0 and hit:
		stepped[lit] = true
		ev["step"] = int(ev["step"]) + 1
		ev["lit_i"] = -1
		ev["pause"] = sim.time + Balance.DG60_EVENT_MIRROR_GAP
		if int(ev["step"]) >= pts.size():
			ev["seq"] = int(ev["seq"]) + 1
			ev["order"] = []
			Events.post(&"notification", "Sequência completa (%s)." % progress_text(ev))
		Events.post(&"rift_changed", rid, "event_progress")
		return
	if lit >= 0 and sim.time > float(ev["until"]):
		_mirror_fail(sim, rid, ev, party, "O espelho se apagou antes de alguém pisar nele!")
		return
	if lit < 0 and sim.time >= float(ev["pause"]) and int(ev["seq"]) < int(ev["seqs"]):
		if (ev["order"] as Array).is_empty():        # sequência nova: ordem do rng da sim e os convidados dela
			var order: Array = range(pts.size())
			_shuffle(sim, order)
			ev["order"] = order
			ev["step"] = 0
			for k in stepped.size():
				stepped[k] = false
			_spawn(sim, rid, ev, party, Balance.DG60_EVENT_MIRROR_POOL, Balance.DG60_EVENT_MIRROR_WAVE, null)
		ev["lit_i"] = int(ev["order"][int(ev["step"])])
		ev["until"] = sim.time + Balance.DG60_EVENT_MIRROR_WINDOW
		Events.post(&"rift_changed", rid, "event_progress")

## Espelho sob `p` (a até DG60_EVENT_MIRROR_R m; -1 = nenhum).
static func _mirror_under(pts: Array, p: Vector3) -> int:
	for k in pts.size():
		var q: Vector3 = pts[k]
		if Vector2(q.x - p.x, q.z - p.z).length() <= Balance.DG60_EVENT_MIRROR_R:
			return k
	return -1

## Erro/tempo: leva de castigo e a sequência atual recomeça (ordem nova depois de DG60_EVENT_MIRROR_RESTART s).
static func _mirror_fail(sim: WorldSim, rid: String, ev: Dictionary, party: Array, why: String) -> void:
	ev["fails"] = int(ev["fails"]) + 1
	ev["lit_i"] = -1
	ev["order"] = []
	ev["step"] = 0
	for k in (ev["stepped"] as Array).size():
		ev["stepped"][k] = false
	ev["pause"] = sim.time + Balance.DG60_EVENT_MIRROR_RESTART
	_spawn(sim, rid, ev, party, Balance.DG60_EVENT_MIRROR_POOL, Balance.DG60_EVENT_MIRROR_PUNISH, null)
	Events.post(&"notification", "%s A sequência recomeça." % why)
	Events.post(&"rift_changed", rid, "event_fail")

static func _shuffle(sim: WorldSim, a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := sim.rng.randi_range(0, i)
		var t: Variant = a[i]
		a[i] = a[j]
		a[j] = t

static func _tick_nodes(sim: WorldSim, rid: String, ev: Dictionary, party: Array) -> void:
	var n := _nodes_alive(sim, ev)
	if n == 0:
		_done(sim, rid, ev, "Os três Nós caíram: a biomassa murcha e as portas se abrem.")
		return
	if n != int(ev.get("last_n", n)):
		Events.post(&"notification", "Um Nó da Colmeia caiu (%s)." % progress_text(ev))
		Events.post(&"rift_changed", rid, "event_progress")
	ev["last_n"] = n
	_timed_wave(sim, rid, ev, party, Balance.DG60_EVENT_NODE_POOL, Balance.DG60_EVENT_NODE_WAVE, Balance.DG60_EVENT_NODE_EVERY)

## Nós vivos (sim null = a contagem guardada no último tick, para o progresso sem a sim).
static func _nodes_alive(sim: WorldSim, ev: Dictionary) -> int:
	if sim == null:
		return int(ev.get("last_n", (ev.get("points", []) as Array).size())) if str(ev.get("state", "")) != "done" else 0
	var n := 0
	for id in ev.get("node_ids", []):
		var o: SimEntity = sim.entities.get(int(id))
		if o != null and o.is_alive():
			n += 1
	return n

## Abate de monstro do evento (RiftSystem.on_kill): a contagem fica com o tick (sem alocar aqui).
static func on_kill(_sim: WorldSim, _mob: SimEntity) -> void:
	pass

static func _boss_dead(run: Dictionary, order: int) -> bool:
	for b: Dictionary in run.get("bosses", []):
		if int(b["order"]) == order:
			return bool(b["dead"])
	return true

const START_TEXT := {
	"tournament": "As portas da arena se fecham: O Torneio! Vençam %d ondas de duelistas.",
	"candles": "As portas se fecham: Velas Negras! Acendam as %d velas (F) enquanto os mortos se levantam.",
	"escort": "As portas se fecham: O Anão Ferreiro! Fiquem perto dele até a outra porta (%d%% do caminho).",
	"mirrors": "As portas se fecham: A Dança dos Espelhos! Pisem no espelho aceso, na ordem, %d vezes a sequência inteira.",
	"nodes": "As portas se fecham: Queimar a Biomassa! Derrubem os %d Nós da Colmeia."}

static func _start(sim: WorldSim, rid: String, ev: Dictionary, p: SimEntity) -> void:
	ev["state"] = "running"
	ev["wave"] = 0
	ev["next_at"] = -1.0
	var kind := str(ev["kind"])
	var party := _party_alive(sim, rid, p)
	MapGeometry.sync_stage(sim, sim.maps[rid])
	var n := int(ev["waves"])
	match kind:
		"candles":
			for node: Dictionary in ev["gnodes"]:
				node["ready_at"] = 0.0
			n = (ev["points"] as Array).size()
			ev["next_at"] = sim.time + Balance.DG60_EVENT_CANDLE_EVERY
			_spawn(sim, rid, ev, party, Balance.DG60_EVENT_CANDLE_POOL, Balance.DG60_EVENT_CANDLE_WAVE, null)     # 1ª leva já na entrada
		"escort":
			ev["progress"] = 0.0
			_spawn_smith(sim, rid, ev, party)
			n = 100
			ev["next_at"] = sim.time + Balance.DG60_EVENT_ESCORT_EVERY * 0.3
		"mirrors":
			_mirror_clear(ev)
			ev["pause"] = sim.time + Balance.DG60_EVENT_MIRROR_GAP
			n = int(ev["seqs"])
		"nodes":
			var def: MapDef = sim.maps[rid]["def"]
			var md: MonsterDef = GameData.monsters.get(Balance.DG60_EVENT_NODE_ID)
			var ids: Array = []
			if md != null:
				for q: Vector3 in ev["points"]:
					ids.append(sim.spawn_monster(md, rid, MapGeometry.random_walkable(sim, def, q, 0.5)).id)
			ev["node_ids"] = ids
			ev["last_n"] = ids.size()
			n = ids.size()
			ev["next_at"] = sim.time + Balance.DG60_EVENT_NODE_EVERY * 0.5
	Events.post(&"notification", str(START_TEXT.get(kind, START_TEXT["tournament"])) % n)
	Events.post(&"rift_changed", rid, "event_start")
	if kind == "tournament":
		_wave(sim, rid, ev, p)

static func _done(sim: WorldSim, rid: String, ev: Dictionary, text: String) -> void:
	ev["state"] = "done"
	if str(ev["kind"]) == "mirrors":
		ev["lit_i"] = -1
	MapGeometry.sync_stage(sim, sim.maps[rid])
	Events.post(&"notification", text)
	Events.post(&"rift_changed", rid, "event_done")

## Leva de `n` do `pool` (rng da sim) nos `spots` em rodízio, até o teto de vivos; cada um briga com `on` ou o membro mais perto.
static func _spawn(sim: WorldSim, rid: String, ev: Dictionary, party: Array, pool: Array, n: int, on: SimEntity) -> void:
	var alive: Array = ev["alive"]
	var k := mini(n, Balance.DG60_EVENT_MAX_ALIVE - alive.size())
	if k <= 0 or pool.is_empty():
		return
	var def: MapDef = sim.maps[rid]["def"]
	var spots: Array = ev["spots"]
	for i in k:
		var mdef: MonsterDef = GameData.monsters.get(str(pool[sim.rng.randi() % pool.size()]))
		if mdef == null:
			continue
		var at: Vector3 = spots[int(ev["spot_i"]) % spots.size()]
		ev["spot_i"] = int(ev["spot_i"]) + 1
		var mob := sim.spawn_monster(mdef, rid, MapGeometry.random_walkable(sim, def, at, Balance.DG60_EVENT_SPOT_R))
		alive.append(mob.id)
		_engage(mob, on if on != null else _nearest(party, mob.position))
	ev["wave"] = int(ev["wave"]) + 1
	Events.post(&"rift_changed", rid, "event_wave")

static func _engage(mob: SimEntity, t: SimEntity) -> void:
	if t == null:
		return
	mob.threat[t.id] = 1.0
	mob.aggro_target = t.id
	mob.aggro_timer = Balance.AGGRO_LOSE_TIME      # sem isso o monstro larga o alvo no tick seguinte e a leva nunca acaba

## Próxima onda do Torneio nos `spots` (a última ganha o eco de elite); cada duelista já entra brigando com o membro vivo mais perto.
static func _wave(sim: WorldSim, rid: String, ev: Dictionary, p: SimEntity) -> void:
	var def: MapDef = sim.maps[rid]["def"]
	var w := int(ev["wave"])
	var sizes: Array = Balance.DG60_EVENT_WAVE_SIZE
	var n := int(sizes[mini(w, sizes.size() - 1)])
	var ids: Array = []
	for k in n:
		ids.append(str(Balance.DG60_EVENT_POOL[sim.rng.randi() % Balance.DG60_EVENT_POOL.size()]))
	if w + 1 >= int(ev["waves"]):
		ids.append(Balance.DG60_EVENT_ELITE)
	var spots: Array = ev["spots"]
	var party := _party_alive(sim, rid, p) if p != null else []
	var alive: Array = ev["alive"]
	for k in ids.size():
		var mdef: MonsterDef = GameData.monsters.get(str(ids[k]))
		if mdef == null:
			continue
		var at: Vector3 = spots[k % spots.size()]
		var mob := sim.spawn_monster(mdef, rid, MapGeometry.random_walkable(sim, def, at, Balance.DG60_EVENT_SPOT_R))
		alive.append(mob.id)
		_engage(mob, _nearest(party, mob.position))
	ev["wave"] = w + 1
	ev["next_at"] = -1.0
	Events.post(&"notification", "Onda %d de %d!" % [w + 1, int(ev["waves"])])
	Events.post(&"rift_changed", rid, "event_wave")

static func _nearest(list: Array, at: Vector3) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for o: SimEntity in list:
		var d := o.position.distance_to(at)
		if d < bd:
			bd = d
			best = o
	return best

static func _clear_alive(sim: WorldSim, ev: Dictionary) -> void:
	for id in ev["alive"]:
		var mob: SimEntity = sim.entities.get(int(id))
		if mob != null:
			sim.despawn(mob)
	(ev["alive"] as Array).clear()

## Grupo inteiro caiu no evento: os monstros do evento somem, tudo do evento volta ao começo e as portas abrem.
static func reset(sim: WorldSim) -> void:
	var run := sim.rift_run
	var ev: Dictionary = run.get("event", {})
	if str(ev.get("state", "none")) != "running":
		return
	_clear_alive(sim, ev)
	match str(ev["kind"]):
		"candles":
			for i in (ev["lit"] as Array).size():
				ev["lit"][i] = false
			for node: Dictionary in ev["gnodes"]:
				node["ready_at"] = INF
		"escort":
			var smith: SimEntity = sim.entities.get(int(ev["smith"]))
			if smith != null:
				sim.despawn(smith)
			ev["smith"] = -1
			ev["progress"] = 0.0
		"mirrors":
			_mirror_clear(ev)
		"nodes":
			for id in ev["node_ids"]:
				var o: SimEntity = sim.entities.get(int(id))
				if o != null:
					sim.despawn(o)
			ev["node_ids"] = []
			ev.erase("last_n")
	ev["state"] = "idle"
	ev["wave"] = 0
	ev["next_at"] = -1.0
	var rid := str(run["map"])
	if sim.maps.has(rid):
		MapGeometry.sync_stage(sim, sim.maps[rid])
	Events.post(&"notification", "O grupo caiu no evento: %s espera de novo." % str(NAMES.get(str(ev["kind"]), "o salão")))
	Events.post(&"rift_changed", rid, "event_reset")
