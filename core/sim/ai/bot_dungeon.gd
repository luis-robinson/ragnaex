class_name BotDungeon
extends RefCounted
## Bots em masmorra grande do 60 (GDD fim-de-jogo-60-masmorras-raides §7; M0). Funções chamadas pelo BotBrain. O estado de
## cada bot fica nele (campos dg_*); o derivado do mapa (objetivos vivos neste tick, objetivo atual, monstros quietos de
## outros objetivos, ponto de espera) fica em m["dg_bots"], refeito uma vez por tick e fora do save.
## Vale só no mapa com MapDef.dungeon e num grupo SEM jogador (`runs`): com o jogador ele decide a rota (nada muda).
## Regras: o líder anda pela rota dos salões até o próximo objetivo (bando ou chefe, na ordem da rota); o grupo para a
## BOT_DG_PULL_DIST m dele, espera vida/mana; o tanque puxa e recua até o grupo; o dano espera o tanque segurar; nenhum bot
## pisa no aggro de um monstro quieto de outro objetivo (`guard`); atacado, luta sempre.

static var enabled := true          # false = bots como antes (dungeon_probe --no_bot_dungeon: A/B)

const EMPTY := {}

## Laço do Conselho na Heroica (R1 M5, GDD §5.4 "Bots"): os tanques do grupo de raide levam cada um o seu membro do conselho
## para o ponto dele (boss_hint.council do mapa, MobSystem.hint_points). Tanques = membros vivos do grupo de raide com papel "tank",
## o principal primeiro (o do grupo do jogador, depois por id); membros do conselho por id. Com menos tanques que membros, os que
## sobram vão para o tanque principal, no ponto mais longe dos pontos dos outros tanques. Só com o conselho em luta e o Laço ligado.
## Devolve {"mob": membro a segurar, "at": ponto} ou {} (o bot faz o de sempre).
## Ex.: 3 tanques, conselho [cerimônias, bailarino, maestro], pontos [A, B, C] -> tanque 2 = {"mob": bailarino, "at": B}.
static func council_hold(sim, e: SimEntity) -> Dictionary:
	if e.raid_key < 0 or BotLeaderSystem.group_role(sim.role_of(e)) != "tank" or not sim.maps.has(e.map_id):
		return EMPTY
	var council: Array = []
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.council_link and o.is_alive() and o.aggro_target >= 0 \
				and o.position.distance_to(e.position) <= Balance.BOT_COUNCIL_RANGE:
			council.append(o)
	if council.size() < 2:
		return EMPTY
	council.sort_custom(func(a, b): return a.id < b.id)
	var tanks: Array = RaidGroupSystem.members(sim).filter(func(o): return o.is_alive() and o.map_id == e.map_id and BotLeaderSystem.group_role(sim.role_of(o)) == "tank")
	var main_party: int = sim.player.party_id if sim.player != null else -1
	tanks.sort_custom(func(a, b): return (a.party_id == main_party and b.party_id != main_party) or ((a.party_id == main_party) == (b.party_id == main_party) and a.id < b.id))
	var ti := tanks.find(e)
	if ti < 0:
		return EMPTY
	var pts: Array = MobSystem.hint_points(sim, council[0], "council")
	if pts.size() < council.size():
		return EMPTY
	if ti >= 1:
		return {"mob": council[ti], "at": pts[ti]} if ti < council.size() else EMPTY
	if tanks.size() >= council.size():
		return {"mob": council[0], "at": pts[0]}
	var spot := _far_point(pts, tanks.size())         # tanque principal com os que sobram, no ponto mais longe dos outros tanques
	for j in range(tanks.size(), council.size()):
		if (council[j] as SimEntity).aggro_target != e.id:
			return {"mob": council[j], "at": spot}
	return {"mob": council[0], "at": spot}

## Pesagem (R3 M6, P4 a; GDD m6-r2-r3-proposta §2 (4)): duas marcas de dividir da mesma leva (`split` no hazard, BossSignatures.place_marks).
## Cada personagem que não é o alvo do chefe vai a UMA delas: a vítima fica na dela; os outros, em ordem (grupo do jogador primeiro, depois
## por grupo de raide e id), vão para a marca com menos gente contada (empate = a mais perto). Assim 10 viram 5 + 5 e 5 viram 3 + 2.
## Devolve 1 = esta marca é minha, 0 = é a outra, -1 = não é marca dividida (o bot faz o de sempre).
## Ex.: marcas A (vítima x) e B (vítima y), bots p, q, r -> p vai para A (1 contra 1, a mais perto), q para B, r para a mais perto.
static func split_soak(sim, e: SimEntity, h: Dictionary) -> int:
	if not h.has("split") or not sim.maps.has(e.map_id):
		return -1
	var m: Dictionary = sim.maps[e.map_id]
	var marks: Array = []
	for o in m.get("hazards", []):
		if o.get("mark", false) and not o.get("landed", false) and o.get("split", -1) == h["split"] and int(o["owner"]) == int(h["owner"]):
			marks.append(o)
	if marks.size() < 2:
		return -1
	var ow: SimEntity = sim.entities.get(int(h["owner"]))
	var tank := ow.aggro_target if ow != null else -1
	var counts: Array = []
	var victims: Array = []
	for mk in marks:
		counts.append(1)
		victims.append(int(mk.get("victim", -1)))
	var mine := victims.find(e.id)
	if mine >= 0:
		return 1 if marks[mine] == h else 0
	if e.id == tank:
		return -1
	var main_party: int = sim.player.party_id if sim.player != null else -1
	var pool: Array = []
	for o: SimEntity in m.get("chars", m["entities"]):
		if o.is_character() and o.is_alive() and o.id != tank and not victims.has(o.id) and (ow == null or ow.is_hostile_to(o)):
			pool.append(o)
	pool.sort_custom(func(a, b): return _split_key(a, main_party) < _split_key(b, main_party))
	for o: SimEntity in pool:
		var best := 0
		for i in range(1, marks.size()):
			var ci: int = counts[i]
			var cb: int = counts[best]
			if ci < cb or (ci == cb and o.position.distance_squared_to(marks[i]["pos"]) < o.position.distance_squared_to(marks[best]["pos"])):
				best = i
		counts[best] = int(counts[best]) + 1
		if o == e:
			return 1 if marks[best] == h else 0
	return -1

## Ordem do split_soak: grupo do jogador, grupo de raide, id (um número só).
static func _split_key(o: SimEntity, main_party: int) -> int:
	return (0 if o.party_id == main_party else 1) * 100000000 + (o.raid_key + 1) * 1000000 + o.id

## Ponto de `pts` mais longe dos pontos 1..n-1 (os dos outros tanques).
static func _far_point(pts: Array, n: int) -> Vector3:
	var best: Vector3 = pts[0]
	var bd := -1.0
	for i in pts.size():
		if i >= 1 and i < n:
			continue
		var d := 0.0
		for k in range(1, mini(n, pts.size())):
			d += (pts[i] as Vector3).distance_to(pts[k])
		if d > bd:
			bd = d
			best = pts[i]
	return best

## Mapa com bloco de masmorra grande e regra ligada.
static func active(m: Dictionary) -> bool:
	return enabled and not (m["def"] as MapDef).dungeon.is_empty()

## O bot segue as regras da masmorra: grupo sem o jogador (o jogador lidera = ele decide; trocar aqui liga para todos).
## Vale para o grupo de `e`: só bots (o "jogador" da sim também pode ser um bot de sonda, que abre a Fenda no lugar dele).
static func runs(sim, e: SimEntity) -> bool:
	return e.party_id >= 0 and (sim.player == null or sim.player.kind == SimEntity.Kind.BOT or not RaidGroupSystem.same_group(sim, e, sim.player))

## Evento prestes a começar (chefe `after_boss` morto, ainda parado) e o líder na boca do salão (fora do raio que dispara):
## true = espera ali até o grupo vivo estar a até BOT_DG_EVENT_TOGETHER m dele (ou BOT_DG_GATHER_MAX_S), para ninguém ficar do
## lado de fora quando as portas fecham.
static func event_wait(b: BotBrain, e: SimEntity, sim, m: Dictionary, members: Array) -> bool:
	var run: Dictionary = sim.rift_run
	if run.is_empty() or str(run.get("map", "")) != (m["def"] as MapDef).id:
		return false
	var ev: Dictionary = run.get("event", {})
	if str(ev.get("state", "none")) != "idle":
		return false
	var armed := false
	for row: Dictionary in run.get("bosses", []):
		if int(row["order"]) == int(ev.get("after_boss", 1)):
			armed = bool(row["dead"])
	if not armed:
		return false
	var c: Vector3 = ev["hall"][0]
	var r: float = ev["hall"][1]
	var d := Vector2(c.x - e.position.x, c.z - e.position.z).length()
	if d < r + 0.3 or d > r + Balance.BOT_DG_EVENT_EDGE:
		b.dg_event_t = -1.0
		return false
	if b.dg_event_t < 0.0:
		b.dg_event_t = sim.time
	if sim.time - b.dg_event_t >= Balance.BOT_DG_GATHER_MAX_S:
		return false
	for o: SimEntity in members:
		if o != e and o.is_alive() and o.map_id == e.map_id and o.position.distance_to(e.position) > Balance.BOT_DG_EVENT_TOGETHER:
			return true
	return false

## Duelista vivo do evento mais perto de `e` (null = nenhum). Só com o evento correndo.
static func event_foe(sim, e: SimEntity) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for id in (sim.rift_run.get("event", EMPTY) as Dictionary).get("alive", []):
		var o: SimEntity = sim.entities.get(int(id))
		if o == null or not o.is_alive() or o.map_id != e.map_id:
			continue
		var d := o.position.distance_squared_to(e.position)
		if d < bd:
			bd = d
			best = o
	return best

## Evento da masmorra grande correndo (portas fechadas) neste mapa: centro do salão do evento; senão Vector3.INF.
static func event_hold(sim, m: Dictionary) -> Vector3:
	var run: Dictionary = sim.rift_run
	if run.is_empty() or str(run.get("map", "")) != (m["def"] as MapDef).id or not DungeonEventSystem.doors_closed(sim):
		return Vector3.INF
	return (run["event"]["hall"] as Array)[0]

# ---------------------------------------------------------------------------
# Leitura do bloco do JSON (uma vez por mapa) e estado derivado por tick
# ---------------------------------------------------------------------------

## Salões, rota e objetivos em ordem: [{kind pack|boss, id, pos, spawners, key, walk_to, notable}] (key = posição na rota:
## salão = índice; corredor A>B = menor índice + 0,5; chefe = índice + 0,25, depois dos bandos do salão dele).
static func parse(def: MapDef) -> Dictionary:
	var d: Dictionary = def.dungeon
	var halls := {}
	for name in d.get("halls", {}):
		var h: Array = d["halls"][name]
		halls[str(name)] = {"pos": Vector3(float(h[0]), 0.0, float(h[1])), "r": float(h[2]) if h.size() > 2 else 8.0, "role": str(h[3]) if h.size() > 3 else ""}
	var route: Array = []
	var pts: Array = []
	var first := {}
	for name in d.get("route", []):
		var n := str(name)
		if not halls.has(n):
			continue
		if not first.has(n):
			first[n] = route.size()
		route.append(n)
		pts.append(halls[n]["pos"])
	var objs: Array = []
	for p: Dictionary in d.get("packs", []):
		var pos := Vector3(float(p["pos"][0]), 0.0, float(p["pos"][1]))
		var at := str(p.get("at", ""))
		var key := 0.0
		var walk := 0
		if _off_route_secret(halls, first, at):
			continue                               # bando do corredor da sala secreta: atrás da porta do jogador
		if at.contains(">"):
			var ia := int(first.get(at.get_slice(">", 0), _nearest_i(pts, pos)))
			var ib := int(first.get(at.get_slice(">", 1), ia))
			key = minf(ia, ib) + 0.5
			walk = maxi(ia, ib)
			var na := at.get_slice(">", 0)
			var nb := at.get_slice(">", 1)
			for i in route.size() - 1:                 # o passo da rota em que A e B são vizinhos (selo>d1 só depois da bifurcação)
				if (route[i] == na and route[i + 1] == nb) or (route[i] == nb and route[i + 1] == na):
					key = i + 0.5
					walk = i + 1
					break
		else:
			walk = int(first.get(at, _nearest_i(pts, pos)))
			key = walk
		objs.append({"kind": "pack", "id": str(p.get("id", "")), "pos": pos, "spawners": p.get("spawners", []), "key": key, "walk_to": walk,
			"order": int(p.get("order", 0)), "notable": bool(p.get("notable", false))})
	var by_enc := {}                               # conselho: chefes do mesmo `encounter` = UM objetivo (senão os outros viram
	                                               # "quietos" e a guarda não deixa o tanque chegar ao ponto de espera)
	for b: Dictionary in d.get("bosses", []):
		var hall := str(b.get("hall", ""))
		var spi := int(b.get("spawner", -1))
		if spi < 0:                                # Masmorra Temática: a linha do chefe só tem id/ordem/vaga (MapsCatalog._tdg_from_json)
			for k in def.spawners.size():
				if str(def.spawners[k]["monster_id"]) == str(b.get("id", "")):
					spi = k
					break
			if spi >= 0 and not halls.has(hall):
				var bp: Vector3 = def.spawners[spi]["pos"]
				var bd := INF
				for hn in halls:
					var dd: float = (halls[hn]["pos"] as Vector3).distance_squared_to(bp)
					if dd < bd:
						bd = dd
						hall = hn
		if halls.has(hall) and str(halls[hall]["role"]) == "secret" and not first.has(hall):
			continue                               # sala secreta fora da rota: a porta só abre com o objeto (jogador)
		var walk := int(first.get(hall, 0))
		var hp: Vector3 = halls[hall]["pos"] if halls.has(hall) else Vector3.ZERO
		var enc := int(b.get("encounter", -1))
		if enc >= 0 and by_enc.has(enc):
			var same: Dictionary = by_enc[enc]
			(same["spawners"] as Array).append(spi)
			(same["orders"] as Array).append(int(b.get("order", 0)))
			continue
		var ob := {"kind": "boss", "id": str(b.get("id", "")), "pos": hp, "spawners": [spi], "key": walk + 0.25, "walk_to": walk,
			"order": int(b.get("order", 0)), "orders": [int(b.get("order", 0))], "notable": false}
		objs.append(ob)
		if enc >= 0:
			by_enc[enc] = ob
	objs.sort_custom(func(a, b): return float(a["key"]) < float(b["key"]) or (float(a["key"]) == float(b["key"]) and int(a["order"]) < int(b["order"])))
	# grafo de caminho: centro de cada salão + meio de cada corredor (corridors[].mid; sem ele, o meio da aresta), ligados por
	# `edges`; atalho (shortcut) só vale com o chefe `after_boss` morto (gate = ordem do chefe)
	var nodes: Array = []
	var hall_node := {}
	for name in halls:
		hall_node[name] = nodes.size()
		nodes.append(halls[name]["pos"])
	var adj: Array = []
	for k in nodes.size():
		adj.append([])
	var gates := {}
	for sc: Dictionary in d.get("shortcuts", []):
		gates["%s|%s" % [sc.get("from", ""), sc.get("to", "")]] = int(sc.get("after_boss", 0))
		gates["%s|%s" % [sc.get("to", ""), sc.get("from", "")]] = int(sc.get("after_boss", 0))
	var border := {}
	for b: Dictionary in d.get("bosses", []):
		border[str(b.get("id", ""))] = int(b.get("order", 0))
	for g: Dictionary in d.get("gates", []):       # Masmorra Temática: sem `shortcuts`; o atalho abre com o 1º chefe de after_ids
		var ga: Array = g.get("after_ids", [])
		var gk := "%s|%s" % [g.get("from", ""), g.get("to", "")]
		if str(g.get("kind", "")) == "shortcut" and not ga.is_empty() and not gates.has(gk) and border.has(str(ga[0])):
			gates[gk] = int(border[str(ga[0])])
			gates["%s|%s" % [g.get("to", ""), g.get("from", "")]] = int(border[str(ga[0])])
	var cors: Array = d.get("corridors", [])
	var edges: Array = []
	var seal: Array = (d.get("seal", {}) as Dictionary).get("edge", [])
	if seal.size() == 2:                           # selo: fechado até os chefes da bifurcação caírem (portão -1)
		gates["%s|%s" % [seal[0], seal[1]]] = -1
		gates["%s|%s" % [seal[1], seal[0]]] = -1
	for c: Dictionary in cors:
		edges.append([str(c.get("a", "")), str(c.get("b", "")), c.get("mid", null)])
	if cors.is_empty():
		for ed in d.get("edges", []):
			edges.append([str(ed[0]), str(ed[1]), null])
	for sc: Dictionary in d.get("shortcuts", []):
		var a := str(sc.get("from", ""))
		var bn := str(sc.get("to", ""))
		if not edges.any(func(x): return (x[0] == a and x[1] == bn) or (x[0] == bn and x[1] == a)):
			edges.append([a, bn, null])
	for ed in edges:
		if not hall_node.has(ed[0]) or not hall_node.has(ed[1]):
			continue
		var ia: int = hall_node[ed[0]]
		var ib: int = hall_node[ed[1]]
		var pa: Vector3 = nodes[ia]
		var pb: Vector3 = nodes[ib]
		var mid: Vector3 = (pa + pb) * 0.5 if not (ed[2] is Array) else Vector3(float(ed[2][0]), 0.0, float(ed[2][1]))
		var im := nodes.size()
		nodes.append(mid)
		adj.append([])
		var gate: int = int(gates.get("%s|%s" % [ed[0], ed[1]], 0))
		for pair in [[ia, im], [im, ib]]:
			var w: float = (nodes[pair[0]] as Vector3).distance_to(nodes[pair[1]])
			adj[pair[0]].append([pair[1], w, gate])
			adj[pair[1]].append([pair[0], w, gate])
	return {"halls": halls, "route": route, "pts": pts, "objs": objs, "nodes": nodes, "adj": adj, "stops": {}}

# ---------------------------------------------------------------------------
# Caminho pelo grafo de salões e corredores (sem linha reta através de parede)
# ---------------------------------------------------------------------------

static var _dist := PackedFloat32Array()     # rascunho do Dijkstra (reusado: sem alocar por chamada)
static var _prev := PackedInt32Array()
static var _done := PackedByteArray()

## Linha livre para o CORPO (raio do bot + folga), não uma linha fina.
static func body_clear(sim, m: Dictionary, e: SimEntity, a: Vector3, b: Vector3, stop: float = 0.5) -> bool:
	return MapGeometry.line_walkable(sim, m, a, b, stop, e.radius + Balance.BOT_DG_BODY_PAD)

## Nó do grafo mais perto de `p` com linha livre para o corpo (tenta os BOT_DG_NODE_TRIES mais perto; nenhum = o mais perto).
static func _entry_node(sim, m: Dictionary, e: SimEntity, nodes: Array, p: Vector3) -> int:
	var first := -1
	var last_d := -1.0
	for t in Balance.BOT_DG_NODE_TRIES:
		var best := -1
		var bd := INF
		for k in nodes.size():
			var d: float = (nodes[k] as Vector3).distance_squared_to(p)
			if d > last_d and d < bd:
				bd = d
				best = k
		if best < 0:
			break
		if first < 0:
			first = best
		last_d = bd
		if body_clear(sim, m, e, p, nodes[best], 0.3 + _stop_at(state(sim, m), nodes[best])):
			return best
	return first

## Chefe(s) de ordem `order` já caíram (atalho aberto)? Conselho (vários com a mesma ordem, ala norte temática) = todos.
static func _boss_down(st: Dictionary, order: int) -> bool:
	var objs: Array = st["info"]["objs"]
	for i in objs.size():
		if str(objs[i]["kind"]) == "boss" and order in (objs[i]["orders"] as Array) and not (st["live"][i] as Array).is_empty():
			return false
	return true

## Replaneja b.dg_path (pontos até `goal`, o último é o próprio goal) pelo grafo. Só aloca o que cresce o caminho do bot.
static func plan(b: BotBrain, e: SimEntity, sim, m: Dictionary, goal: Vector3) -> void:
	var st := state(sim, m)
	var nodes: Array = st["info"]["nodes"]
	var adj: Array = st["info"]["adj"]
	b.dg_path.clear()
	b.dg_path_goal = goal
	b.dg_path_t = sim.time + Balance.BOT_DG_REPLAN_S
	if nodes.is_empty() or body_clear(sim, m, e, e.position, goal, 0.5 + _stop_at(st, goal)):
		b.dg_path.append(goal)
		return
	var src := _entry_node(sim, m, e, nodes, e.position)
	var dst := _entry_node(sim, m, e, nodes, goal)
	var n := nodes.size()
	if _dist.size() != n:
		_dist.resize(n)
		_prev.resize(n)
		_done.resize(n)
	_dist.fill(INF)
	_prev.fill(-1)
	_done.fill(0)
	_dist[src] = 0.0
	for it in n:
		var u := -1
		var bu := INF
		for k in n:
			if _done[k] == 0 and _dist[k] < bu:
				bu = _dist[k]
				u = k
		if u < 0 or u == dst:
			break
		_done[u] = 1
		for ed in adj[u]:
			if int(ed[2]) > 0 and not _boss_down(st, int(ed[2])):
				continue                              # atalho fechado até o chefe dele cair
			if int(ed[2]) < 0 and not (_boss_down(st, 2) and _boss_down(st, 3)):
				continue                              # selo fechado até os dois chefes da bifurcação (2 e 3) caírem
			var v: int = ed[0]
			var nd: float = _dist[u] + float(ed[1])
			if nd < _dist[v]:
				_dist[v] = nd
				_prev[v] = u
	var c := dst
	var guard_n := 0
	while c >= 0 and guard_n <= n:
		b.dg_path.push_front(nodes[c])
		if c == src:
			break
		c = _prev[c]
		guard_n += 1
	b.dg_path.append(goal)

## Movimento até `goal` pelo grafo: replaneja quando o destino anda > BOT_DG_REPLAN_MOVE m ou a cada BOT_DG_REPLAN_S s;
## pula o ponto da vez quando chegou nele ou quando o seguinte já tem linha livre para o corpo.
static func path_move(b: BotBrain, e: SimEntity, sim, m: Dictionary, goal: Vector3, dt: float) -> Vector2:
	if b.dg_path.is_empty() or sim.time > b.dg_path_t or b.dg_path_goal.distance_to(goal) > Balance.BOT_DG_REPLAN_MOVE:
		plan(b, e, sim, m, goal)
	var st := state(sim, m)
	var nx: Vector3 = b.dg_path[0]
	while b.dg_path.size() > 1 and (Vector2(nx.x - e.position.x, nx.z - e.position.z).length() < Balance.BOT_DG_NODE_REACH + _stop_at(st, nx) \
			or body_clear(sim, m, e, e.position, b.dg_path[1], 0.5 + _stop_at(st, b.dg_path[1]))):
		b.dg_path.remove_at(0)
		nx = b.dg_path[0]
	if sim.time >= b.dg_detour_t and Vector2(nx.x - e.position.x, nx.z - e.position.z).length() > Balance.BOT_DG_NODE_REACH + _stop_at(st, nx) \
			and not body_clear(sim, m, e, e.position, nx, 0.3 + _stop_at(st, nx)):
		b.dg_detour_t = sim.time + Balance.BOT_DG_DETOUR_S      # quina entre corredor e salão: contorna pela grade fina
		var pts := detour(sim, m, e, nx)
		for k in range(pts.size() - 1, -1, -1):
			b.dg_path.push_front(pts[k])
		nx = b.dg_path[0]
	return b._steer(e, nx, dt)

static var _gprev := PackedInt32Array()      # rascunho da busca na grade (reusado)
static var _gwalk := PackedByteArray()       # 0 = não testada, 1 = andável, 2 = parede
static var _gq := PackedInt32Array()
const _GDX: Array[int] = [1, -1, 0, 0, 1, 1, -1, -1]
const _GDZ: Array[int] = [0, 0, 1, -1, 1, -1, 1, -1]

## Contorno local: busca em largura numa grade de BOT_DG_GRID_CELL m (janela = caixa entre o bot e `to` + BOT_DG_DETOUR_PAD,
## até BOT_DG_DETOUR_CELLS casas) com o raio do corpo; devolve só as quinas do caminho até perto de `to` ([] = sem caminho).
## Só roda quando o próximo ponto do grafo não tem linha livre (raro, no máx. 1 vez a cada BOT_DG_DETOUR_S por bot).
static func detour(sim, m: Dictionary, e: SimEntity, to: Vector3) -> Array:
	var cs: float = Balance.BOT_DG_GRID_CELL
	var pad: float = Balance.BOT_DG_DETOUR_PAD
	var x0 := minf(e.position.x, to.x) - pad
	var z0 := minf(e.position.z, to.z) - pad
	var w := int(ceil((absf(e.position.x - to.x) + 2.0 * pad) / cs)) + 1
	var h := int(ceil((absf(e.position.z - to.z) + 2.0 * pad) / cs)) + 1
	var n := w * h
	if n > Balance.BOT_DG_DETOUR_CELLS:
		return []
	if _gprev.size() < n:
		_gprev.resize(n)
		_gwalk.resize(n)
		_gq.resize(n)
	for k in n:
		_gprev[k] = -2
		_gwalk[k] = 0
	var def: MapDef = m["def"]
	var sx := clampi(int((e.position.x - x0) / cs), 0, w - 1)
	var sz := clampi(int((e.position.z - z0) / cs), 0, h - 1)
	var tx := clampi(int((to.x - x0) / cs), 0, w - 1)
	var tz := clampi(int((to.z - z0) / cs), 0, h - 1)
	var s := sz * w + sx
	_gprev[s] = -1
	_gwalk[s] = 1                                  # o bot está aqui (mesmo encostado na parede)
	_gq[0] = s
	var head := 0
	var tail := 1
	var found := -1
	while head < tail:
		var c := _gq[head]
		head += 1
		var cx := c % w
		var cz := c / w
		if absi(cx - tx) <= 1 and absi(cz - tz) <= 1:
			found = c
			break
		for k in 8:
			var nx := cx + _GDX[k]
			var nz := cz + _GDZ[k]
			if nx < 0 or nz < 0 or nx >= w or nz >= h:
				continue
			var idx := nz * w + nx
			if _gprev[idx] != -2 or not _cell_ok(sim, def, e.radius, x0, z0, cs, w, idx):
				continue
			if k >= 4 and (not _cell_ok(sim, def, e.radius, x0, z0, cs, w, cz * w + nx) or not _cell_ok(sim, def, e.radius, x0, z0, cs, w, nz * w + cx)):
				continue                           # diagonal só sem cortar quina
			_gprev[idx] = c
			_gq[tail] = idx
			tail += 1
	if found < 0:
		return []
	var out: Array = []
	var c2 := found
	var last_dir := Vector2i(99, 99)
	while _gprev[c2] >= 0:
		var p := _gprev[c2]
		var dir := Vector2i(c2 % w - p % w, c2 / w - p / w)
		if dir != last_dir:
			out.push_front(Vector3(x0 + (float(c2 % w) + 0.5) * cs, 0.0, z0 + (float(c2 / w) + 0.5) * cs))
			last_dir = dir
		c2 = p
	return out

static func _cell_ok(sim, def: MapDef, r: float, x0: float, z0: float, cs: float, w: int, idx: int) -> bool:
	if _gwalk[idx] == 0:
		var p := Vector3(x0 + (float(idx % w) + 0.5) * cs, 0.0, z0 + (float(idx / w) + 0.5) * cs)
		_gwalk[idx] = 1 if MapGeometry.is_walkable(sim, p, def, r) else 2
	return _gwalk[idx] == 1

## Vai até `p`: com linha livre para o corpo, reto (_steer); senão pelo grafo (path_move).
static func go(b: BotBrain, e: SimEntity, sim, m: Dictionary, p: Vector3, dt: float) -> Vector2:
	if body_clear(sim, m, e, e.position, p, 0.3):
		b.dg_path.clear()
		return b._steer(e, p, dt)
	return path_move(b, e, sim, m, p, dt)

## Tanque puxando: com linha livre para o corpo até o monstro, a luta de sempre (_fight); senão anda pelo grafo até ele.
static func approach(b: BotBrain, e: SimEntity, sim, m: Dictionary, mob: SimEntity, cmd: InputCommand, dt: float) -> InputCommand:
	if body_clear(sim, m, e, e.position, mob.position, mob.radius + 0.6):
		return b._fight(e, sim, m, mob, cmd)
	cmd.move = path_move(b, e, sim, m, mob.position, dt)
	cmd.aim = mob.position
	return cmd

## Bando em/para uma sala secreta que não está na rota (`at` = "salão" ou "a>b"): a porta só abre com o objeto (jogador).
static func _off_route_secret(halls: Dictionary, first: Dictionary, at: String) -> bool:
	for n in at.split(">"):
		if halls.has(n) and str(halls[n]["role"]) == "secret" and not first.has(n):
			return true
	return false

static func _nearest_i(pts: Array, p: Vector3) -> int:
	var best := 0
	var bd := INF
	for i in pts.size():
		var d: float = (pts[i] as Vector3).distance_squared_to(p)
		if d < bd:
			bd = d
			best = i
	return best

## Estado do mapa neste tick (refeito uma vez por tick; vale com a regra desligada: a sonda lê daqui).
## live[i] = monstros vivos do objetivo i; cur = 1º objetivo com alguém vivo (-1 = masmorra limpa); quiet = monstros
## vivos, sem alvo, de outro objetivo (ninguém pisa no aggro deles); stage[i] = ponto de espera; since[i] = início da luta.
static func state(sim, m: Dictionary) -> Dictionary:
	var st: Dictionary = m.get("dg_bots", EMPTY)
	if st.is_empty():
		var info := parse(m["def"])
		_free_halls(sim, m, info)
		var live: Array = []
		var eng: Array = []
		for i in (info["objs"] as Array).size():
			live.append([])
			eng.append(false)
		st = {"info": info, "tick": -1, "cur": -1, "live": live, "engaged": eng, "quiet": [], "quiet_ids": {}, "stage": {}, "since": {}, "rest_since": {}}
		m["dg_bots"] = st
	if int(st["tick"]) == sim.tick_count:
		return st
	st["tick"] = sim.tick_count
	var objs: Array = st["info"]["objs"]
	var sps: Array = m["spawners"]
	var live: Array = st["live"]
	var eng: Array = st["engaged"]
	var since: Dictionary = st["since"]
	var cur := -1
	for i in objs.size():
		var lv: Array = live[i]
		lv.clear()
		var any := false
		for si in objs[i]["spawners"]:
			var k := int(si)
			if k < 0 or k >= sps.size():
				continue
			for id in sps[k]["alive"]:
				var o: SimEntity = sim.entities.get(id)
				if o == null or not o.is_alive():
					continue
				lv.append(o)
				if o.aggro_target >= 0:
					any = true
		eng[i] = any
		if any and not since.has(i):
			since[i] = sim.time
		elif not any:
			since.erase(i)
		if cur < 0 and not lv.is_empty():
			cur = i
	st["cur"] = cur
	var quiet: Array = st["quiet"]
	var qids: Dictionary = st["quiet_ids"]
	quiet.clear()
	qids.clear()
	for i in objs.size():
		if i == cur:
			continue
		for o: SimEntity in live[i]:
			if o.aggro_target < 0:
				quiet.append(o)
				qids[o.id] = true
	return st

## Centro de salão dentro de colisor (pilar/marco no meio do hub das Masmorras Temáticas): sem folga, `plan` nunca tem linha
## até ele, entra pelo meio de um corredor de trás e o líder vai e volta sem chegar ao salão. O nó fica no lugar e ganha uma
## folga (`info["stops"][ponto]` = distância até o chão andável mais perto + BOT_DG_NODE_FREE_PAD): a linha até ele vale até
## essa distância antes e ele conta como alcançado nela. Uma vez por mapa (estado novo).
static func _free_halls(sim, m: Dictionary, info: Dictionary) -> void:
	var def: MapDef = m["def"]
	var nodes: Array = info["nodes"]
	var stops: Dictionary = info["stops"]
	var r: float = Balance.BOT_DG_NODE_FREE_BODY
	for k in (info["halls"] as Dictionary).size():     # os nós dos salões são os primeiros (parse)
		var c: Vector3 = nodes[k]
		if MapGeometry.is_walkable(sim, c, def, r):
			continue
		var d := 0.5
		var found := false
		while not found and d <= Balance.BOT_DG_NODE_FREE_R:
			for a in 16:
				if MapGeometry.is_walkable(sim, c + Vector3(cos(TAU * a / 16.0) * d, 0.0, sin(TAU * a / 16.0) * d), def, r):
					found = true
					break
			if not found:
				d += 0.5
		stops[c] = d + Balance.BOT_DG_NODE_FREE_PAD

## Folga do ponto `p` do caminho (0 = ponto andável; > 0 = centro de salão dentro de colisor, `_free_halls`).
static func _stop_at(st: Dictionary, p: Vector3) -> float:
	return float((st["info"]["stops"] as Dictionary).get(p, 0.0))

## Monstro quieto de outro objetivo (fora da escolha de alvo de qualquer bot).
static func is_quiet(sim, m: Dictionary, o: SimEntity) -> bool:
	return (state(sim, m)["quiet_ids"] as Dictionary).has(o.id)

# ---------------------------------------------------------------------------
# Guarda: passada final do comando
# ---------------------------------------------------------------------------

## Nenhum passo (nem dash) entra no aggro (+ BOT_DG_AGGRO_PAD) de monstro quieto de outro objetivo: o passo que entraria
## vira tangente (contorna) ou para; já dentro da folga, sai para fora. true = mexeu no comando.
static func guard(sim, m: Dictionary, e: SimEntity, cmd: InputCommand) -> bool:
	var leap := _leap_reach(e, cmd)
	if cmd.move == Vector2.ZERO and not cmd.dash and leap <= 0.0:
		return false
	var quiet: Array = state(sim, m)["quiet"]
	if quiet.is_empty():
		return false
	var pos := Vector2(e.position.x, e.position.z)
	var touched := false
	if leap > 0.0:                                 # skill que leva o corpo (salto, investida): não pousa nem passa no aggro de bando quieto
		var dir := Vector2(cmd.aim.x - e.position.x, cmd.aim.z - e.position.z)
		dir = dir.normalized() if dir.length() > 0.05 else Vector2(e.forward().x, e.forward().z)
		var land := pos + dir * leap
		var half := pos + dir * leap * 0.5
		for o: SimEntity in quiet:
			var keep: float = o.monster_def.aggro_range + e.radius + Balance.BOT_DG_AGGRO_PAD
			var q := Vector2(o.position.x, o.position.z)
			if q.distance_to(land) < keep or q.distance_to(half) < keep:
				cmd.skill_slot = -1
				touched = true
				break
	for o: SimEntity in quiet:
		var keep: float = o.monster_def.aggro_range + e.radius + Balance.BOT_DG_AGGRO_PAD
		var off := pos - Vector2(o.position.x, o.position.z)
		var near := keep + Balance.BOT_DG_GUARD_LOOK + Balance.DASH_DISTANCE
		if off.length_squared() > near * near:
			continue
		if cmd.dash:
			cmd.dash = false                       # dash perto de bando quieto: não (passaria do aggro)
			touched = true
		if cmd.move == Vector2.ZERO:
			continue
		if off.length() < keep:
			cmd.move = off.normalized() if off.length() > 0.05 else Vector2.RIGHT
			return true
		var nxt := off + cmd.move.normalized() * Balance.BOT_DG_GUARD_LOOK
		if nxt.length() >= keep:
			continue
		var tan := Vector2(-off.y, off.x).normalized()
		if tan.dot(cmd.move) < 0.0:
			tan = -tan
		cmd.move = tan if tan.dot(cmd.move) > 0.2 else Vector2.ZERO
		touched = true
	return touched

## Quantos m a skill do comando leva o corpo (dash/salto/investida); 0 = não move.
static func _leap_reach(e: SimEntity, cmd: InputCommand) -> float:
	if cmd.skill_slot < 0 or cmd.skill_slot >= e.skills.size():
		return 0.0
	var s: SkillDef = e.skills[cmd.skill_slot]
	if s == null:
		return 0.0
	if s.effects.has("dash"):
		return maxf(float(s.effects["dash"]), 0.0)
	if s.effects.has("dragon_jump") or s.effects.has("hop_strikes") or s.kind == SkillDef.Kind.MOVEMENT:
		return maxf(s.range, 1.0)
	return 0.0

# ---------------------------------------------------------------------------
# Líder (bot): rota, ponto de espera, luta
# ---------------------------------------------------------------------------

## Líder bot do grupo sem jogador: luta com o que já briga com o grupo; senão anda a rota até o ponto de espera do objetivo
## atual e espera (o tanque, se for ele, puxa). Sempre devolve o comando (null só fora da regra).
static func lead(b: BotBrain, e: SimEntity, sim, m: Dictionary, cmd: InputCommand, dt: float) -> InputCommand:
	var st := state(sim, m)
	var members: Array = sim.party_members(e)
	var back := tank_back(b, e, sim, m)
	if back != Vector3.INF:
		b.dg_phase = "back"
		cmd.move = go(b, e, sim, m, back, dt)
		cmd.aim = back
		return cmd
	var et := event_task(b, e, sim, m, members, cmd, dt)
	if et != null:                                 # evento novo correndo (velas, escolta, espelhos, nós)
		b.dg_phase = "event"
		return et
	var foe := fight_target(b, e, sim, m, members)
	if foe != null:
		b.dg_phase = "fight"
		if e.position.distance_to(foe.position) > Balance.BOT_DG_CATCHUP_R:
			return approach(b, e, sim, m, foe, cmd, dt)      # luta longe (ficou para trás): pelo corredor
		if b._taunt_party(e, sim, m, members, cmd):
			return cmd
		return b._fight(e, sim, m, foe, cmd)
	if event_wait(b, e, sim, m, members):          # boca do salão do evento: o grupo entra junto
		b.dg_phase = "event_wait"
		var hc: Vector3 = (sim.rift_run["event"]["hall"] as Array)[0]
		var hr: float = (sim.rift_run["event"]["hall"] as Array)[1]
		var out := Vector3(e.position.x - hc.x, 0.0, e.position.z - hc.z).normalized()
		var spot := hc + out * (hr + Balance.BOT_DG_EVENT_SLACK)
		if Vector2(spot.x - e.position.x, spot.z - e.position.z).length() > 0.6:
			cmd.move = go(b, e, sim, m, spot, dt)     # rente ao raio que dispara (os de trás ficam dentro das portas)
		cmd.aim = hc
		return cmd
	var ev := event_hold(sim, m)
	var duel := event_foe(sim, e) if ev != Vector3.INF else null
	if duel != null:                               # evento correndo: o líder vai em cada duelista da onda (mesmo os que não o viram)
		b.dg_phase = "event"
		return approach(b, e, sim, m, duel, cmd, dt)
	if ev != Vector3.INF:                          # evento correndo (portas fechadas): espera a próxima onda no salão
		b.dg_phase = "event"
		if Vector2(ev.x - e.position.x, ev.z - e.position.z).length() > Balance.BOT_DG_HALL_REACH:
			cmd.move = go(b, e, sim, m, ev, dt)
		cmd.aim = ev
		return cmd
	var cur := int(st["cur"])
	if cur < 0:
		b.dg_phase = "done"
		return cmd
	var pull := pull_target(b, e, sim, m, members, e)
	if pull != null:
		b.dg_phase = "pull"
		return approach(b, e, sim, m, pull, cmd, dt)
	var stage := stage_point(b, e, sim, m, cur)
	if stage == Vector3.INF:
		b.dg_phase = "walk"
		return _walk(b, e, sim, m, cur, cmd, dt)
	var obj: Dictionary = st["info"]["objs"][cur]
	if Vector2(stage.x - e.position.x, stage.z - e.position.z).length() > Balance.BOT_DG_STAGE_HOLD:
		b.dg_phase = "walk"
		cmd.move = path_move(b, e, sim, m, stage, dt)
		cmd.aim = stage
		return cmd
	b.dg_phase = "rest"
	cmd.aim = obj["pos"]
	return cmd

## Anda pela rota: salão a salão até o salão do objetivo (o índice da rota se refaz quando o objetivo muda ou o líder renasce).
static func _walk(b: BotBrain, e: SimEntity, sim, m: Dictionary, cur: int, cmd: InputCommand, dt: float) -> InputCommand:
	var info: Dictionary = state(sim, m)["info"]
	var obj: Dictionary = info["objs"][cur]
	var pts: Array = info["pts"]
	var tgt := int(obj["walk_to"])
	if b.dg_obj != cur or b.dg_last == Vector3.INF or e.position.distance_to(b.dg_last) > 12.0:
		b.dg_obj = cur
		b.dg_route_i = _resync(pts, e.position, tgt)
	b.dg_last = e.position
	var goal: Vector3 = obj["pos"]
	if b.dg_route_i < tgt and b.dg_route_i + 1 < pts.size():
		goal = pts[b.dg_route_i + 1]
		var hall: Dictionary = info["halls"][info["route"][b.dg_route_i + 1]]
		var reach := maxf(maxf(Balance.BOT_DG_HALL_REACH, float(hall["r"]) * 0.4), Balance.BOT_DG_NODE_REACH + _stop_at(state(sim, m), goal))
		if Vector2(goal.x - e.position.x, goal.z - e.position.z).length() < reach:
			b.dg_route_i += 1
	cmd.move = path_move(b, e, sim, m, goal, dt)
	cmd.aim = goal
	return cmd

## Último salão da rota (até `tgt`) mais perto de `p`.
static func _resync(pts: Array, p: Vector3, tgt: int) -> int:
	var best := 0
	var bd := INF
	for i in mini(tgt + 1, pts.size()):
		var d: float = (pts[i] as Vector3).distance_squared_to(p)
		if d <= bd:
			bd = d
			best = i
	return best

## Ponto de espera do objetivo `i` (INF = ainda longe/sem linha: segue a rota). Escolhido uma vez, do lado de onde o líder
## vem, a BOT_DG_PULL_DIST m (ou mais, se o aggro dos monstros dele pede) e fora do aggro dos quietos de outros objetivos.
static func stage_point(b: BotBrain, e: SimEntity, sim, m: Dictionary, i: int) -> Vector3:
	var st := state(sim, m)
	var stages: Dictionary = st["stage"]
	if stages.has(i):
		return stages[i]
	var obj: Dictionary = st["info"]["objs"][i]
	var live: Array = st["live"][i]
	if live.is_empty():
		return Vector3.INF
	var c := Vector3.ZERO
	for o: SimEntity in live:
		c += o.position
	c /= float(live.size())
	var dist := Balance.BOT_DG_PULL_DIST
	for o: SimEntity in live:
		dist = maxf(dist, o.position.distance_to(c) + o.monster_def.aggro_range + e.radius + Balance.BOT_DG_AGGRO_PAD)
	var dc := e.position.distance_to(c)
	var at_hall := b.dg_obj == i and b.dg_route_i >= int(obj["walk_to"])
	if dc > Balance.BOT_DG_LOOK + dist - Balance.BOT_DG_PULL_DIST and not at_hall:
		return Vector3.INF
	if not at_hall and not body_clear(sim, m, e, e.position, c, 1.0):
		return Vector3.INF
	var dir := Vector3(e.position.x - c.x, 0.0, e.position.z - c.z)
	dir = dir.normalized() if dir.length() > 0.1 else Vector3.BACK
	var def: MapDef = m["def"]
	var pick := c + dir * dist
	for k in [0, 1, -1, 2, -2, 3, -3]:
		var p: Vector3 = c + dir.rotated(Vector3.UP, deg_to_rad(20.0 * k)) * dist
		if MapGeometry.is_walkable(sim, p, def, 0.8) and body_clear(sim, m, e, p, c, 1.0) and not _in_quiet(st, p, e.radius):
			pick = p
			break
	stages[i] = pick
	return pick

static func _in_quiet(st: Dictionary, p: Vector3, r: float) -> bool:
	for o: SimEntity in st["quiet"]:
		var keep: float = o.monster_def.aggro_range + r + Balance.BOT_DG_AGGRO_PAD + Balance.PARTY_FOLLOW_DIST
		if Vector2(p.x - o.position.x, p.z - o.position.z).length_squared() < keep * keep:
			return true
	return false

## Monstro com que o grupo já briga (alvo num membro ou numa invocação dele, ou já apanhou de alguém do grupo) a até
## BOT_DG_ASSIST_R m de `e`; o atual (sticky) fica enquanto briga. null = nenhum.
static func fight_target(b: BotBrain, e: SimEntity, sim, m: Dictionary, members: Array) -> SimEntity:
	var keep := b._sticky(e, m, Balance.BOT_STICKY_RANGE)
	if keep != null and keep.aggro_target >= 0:
		return keep
	var ids := {}
	for o: SimEntity in members:
		ids[o.id] = true
	var best: SimEntity = null
	var bd := Balance.BOT_DG_ASSIST_R * Balance.BOT_DG_ASSIST_R
	for o: SimEntity in m["entities"]:
		if o.kind != SimEntity.Kind.MONSTER:
			continue
		var d2 := o.position.distance_squared_to(e.position)
		if d2 >= bd or not o.is_alive() or o.aggro_target < 0 or o.monster_def == null or o.monster_def.dummy:
			continue
		var t: SimEntity = sim.entities.get(o.aggro_target)
		var ours: bool = ids.has(o.aggro_target) or (t != null and ids.has(t.owner_id)) or ids.has(o.last_damage_from)
		if ours and not b._ignored(o):
			bd = d2
			best = o
	return best

# ---------------------------------------------------------------------------
# Tanque: puxar e recuar
# ---------------------------------------------------------------------------

## Tanque `e` (líder ou seguidor): monstro do objetivo atual para puxar, ou null. Começa só com o líder parado no ponto de
## espera (fase rest; o tanque líder: ele mesmo no ponto), ninguém em luta e o grupo pronto (`ready`); depois de começar
## segue até o bando acordar (tank_back) ou BOT_DG_PULL_GIVEUP_S.
static func pull_target(b: BotBrain, e: SimEntity, sim, m: Dictionary, members: Array, leader: SimEntity) -> SimEntity:
	if b._role(e, sim) != "tank" or not e.is_alive():
		return null
	var st := state(sim, m)
	var cur := int(st["cur"])
	if cur < 0:
		b.dg_pull = -1
		return null
	var live: Array = st["live"][cur]
	if b.dg_pull == cur and sim.time - b.dg_pull_t < Balance.BOT_DG_PULL_GIVEUP_S:
		return _nearest(live, e.position)
	b.dg_pull = -1
	var stage: Vector3 = (st["stage"] as Dictionary).get(cur, Vector3.INF)
	if stage == Vector3.INF:
		return null
	if leader != e:
		if not (leader.brain is BotBrain) or (leader.brain as BotBrain).dg_phase != "rest":
			return null
	elif Vector2(stage.x - e.position.x, stage.z - e.position.z).length() > Balance.BOT_DG_STAGE_HOLD:
		return null
	if not ready(sim, m, e, members, stage, cur):
		return null
	b.dg_pull = cur
	b.dg_pull_t = sim.time
	b.dg_back_until = -1.0
	return _nearest(live, e.position)

## Grupo pronto para o próximo objetivo: ninguém em luta, vivos a até BOT_DG_GATHER_R do ponto (até BOT_DG_GATHER_MAX_S de
## espera), vida >= BOT_DG_REST_HP e mana de quem cura >= BOT_DG_REST_MP (até BOT_DG_REST_MAX_S).
static func ready(sim, m: Dictionary, e: SimEntity, members: Array, stage: Vector3, cur: int) -> bool:
	var rs: Dictionary = state(sim, m)["rest_since"]
	if not rs.has(cur):
		rs[cur] = sim.time
	var waited: float = sim.time - float(rs[cur])
	for o: SimEntity in members:
		if o.map_id != e.map_id or not o.is_alive():
			continue
		if o.combat_timer > 0.0:
			return false
		if waited < Balance.BOT_DG_GATHER_MAX_S and Vector2(o.position.x - stage.x, o.position.z - stage.z).length() > Balance.BOT_DG_GATHER_R and o != e:
			return false
		if waited >= Balance.BOT_DG_REST_MAX_S:
			continue
		if o.hp < o.stats.max_hp * Balance.BOT_DG_REST_HP:
			return false
		if o.stats.max_mp > 0.0 and o.mp < o.stats.max_mp * Balance.BOT_DG_REST_MP and sim.role_of(o) == "healer":
			return false
	return true

## Tanque que puxou um bando: assim que um monstro do bando o tem por alvo, recua até o ponto de espera (o bando vem atrás,
## longe dos outros) por até BOT_DG_FALLBACK_S s. Chefe não: segura onde está. INF = nada a fazer.
static func tank_back(b: BotBrain, e: SimEntity, sim, m: Dictionary) -> Vector3:
	if b.dg_pull < 0:
		return Vector3.INF
	var st := state(sim, m)
	var i := b.dg_pull
	var objs: Array = st["info"]["objs"]
	var live: Array = st["live"][i] if i < objs.size() else []
	var stage: Vector3 = (st["stage"] as Dictionary).get(i, Vector3.INF)
	if live.is_empty() or stage == Vector3.INF or str(objs[i]["kind"]) == "boss":
		if b.dg_back_until < 0.0 and not live.is_empty() and str(objs[i]["kind"]) == "boss" and _held_by(live, e):
			b.dg_pull = -1               # chefe acordou: luta de chefe de sempre
		elif live.is_empty():
			b.dg_pull = -1
		return Vector3.INF
	if b.dg_back_until < 0.0:
		if not _held_by(live, e):
			return Vector3.INF
		b.dg_back_until = sim.time + Balance.BOT_DG_FALLBACK_S
	if sim.time > b.dg_back_until or Vector2(stage.x - e.position.x, stage.z - e.position.z).length() <= Balance.BOT_DG_STAGE_HOLD:
		b.dg_pull = -1
		b.dg_back_until = -1.0
		return Vector3.INF
	return stage

static func _held_by(live: Array, e: SimEntity) -> bool:
	for o: SimEntity in live:
		if o.aggro_target == e.id:
			return true
	return false

static func _nearest(live: Array, p: Vector3) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for o: SimEntity in live:
		var d := o.position.distance_squared_to(p)
		if d < bd:
			bd = d
			best = o
	return best

# ---------------------------------------------------------------------------
# Seguidores
# ---------------------------------------------------------------------------

## Dano segura o golpe: `foe` é do objetivo atual, está no tanque e a luta começou há menos de BOT_DG_OPEN_S s (ou o tanque
## ainda recua com ele). Tanque e cura nunca seguram.
static func holds_fire(b: BotBrain, e: SimEntity, sim, m: Dictionary, foe: SimEntity) -> bool:
	if b._role(e, sim) in ["tank", "healer"]:
		return false
	var tank := b._tank_of(e, sim)
	if tank == null or foe.aggro_target != tank.id:
		return false
	var st := state(sim, m)
	var cur := int(st["cur"])
	if cur < 0 or not (st["live"][cur] as Array).has(foe):
		return false
	if tank.brain is BotBrain and (tank.brain as BotBrain).dg_back_until > sim.time:
		return true
	return sim.time - float((st["since"] as Dictionary).get(cur, sim.time)) < Balance.BOT_DG_OPEN_S

## Seguidor a mais de BOT_DG_CATCHUP_R m do líder e sem linha livre para o corpo até ele (renasceu na entrada, ficou atrás de
## uma curva): anda pelo grafo de salões e corredores até o líder. false = segue como sempre.
static func catch_up(b: BotBrain, e: SimEntity, sim, m: Dictionary, leader: SimEntity, cmd: InputCommand, dt: float) -> bool:
	var gap := e.position.distance_to(leader.position)
	if leader.map_id != e.map_id or gap <= Balance.BOT_DG_CATCHUP_R:
		b.dg_path.clear()
		_stuck_mark(b, e, sim, leader, gap)
		return false
	# preso = em BOT_DG_STUCK_S s não chegou BOT_DG_STUCK_MOVE m mais perto do líder, com o líder quase parado (luta). Andar
	# em volta dentro de um bolsão (elementalista atrás da parede do salão do Lich) não conta como progresso.
	if gap < b.dg_stuck_best - Balance.BOT_DG_STUCK_MOVE or b.dg_stuck_lead == Vector3.INF 			or leader.position.distance_to(b.dg_stuck_lead) > Balance.BOT_DG_STUCK_LEAD_MOVE:
		_stuck_mark(b, e, sim, leader, gap)
	elif sim.time - b.dg_stuck_t >= Balance.BOT_DG_STUCK_S:
		rejoin(sim, m, e, leader)                  # §13: preso longe do líder: vai para perto dele
		b.dg_path.clear()
		_stuck_mark(b, e, sim, leader, e.position.distance_to(leader.position))
		return true
	if b.dg_path.is_empty() and body_clear(sim, m, e, e.position, leader.position, 1.0):
		return false
	cmd.move = path_move(b, e, sim, m, leader.position, dt)
	cmd.aim = leader.position
	return true

## Põe o seguidor `e` (e as invocações dele) num ponto andável a até 3 m do líder, no mesmo mapa (rede de segurança do §13).
static func _stuck_mark(b: BotBrain, e: SimEntity, sim, leader: SimEntity, gap: float) -> void:
	b.dg_stuck_at = e.position
	b.dg_stuck_t = sim.time
	b.dg_stuck_best = gap
	b.dg_stuck_lead = leader.position


static func rejoin(sim, m: Dictionary, e: SimEntity, leader: SimEntity) -> void:
	var def: MapDef = m["def"]
	var to := MapGeometry.random_walkable(sim, def, leader.position, 3.0)
	for o: SimEntity in m["entities"]:
		if o.owner_id == e.id and o.kind == SimEntity.Kind.SUMMON and o.is_alive():
			o.position = to + (o.position - e.position).limit_length(2.0)
			o.velocity = Vector3.ZERO
	e.position = to
	e.velocity = Vector3.ZERO

## Salão da rota mais perto de `p`; empate (o mesmo salão duas vezes na rota) fica com o índice mais perto de `j` (-1 = o 1º).
static func _near_to(pts: Array, p: Vector3, j: int) -> int:
	var best := 0
	var bd := INF
	for k in pts.size():
		var d: float = (pts[k] as Vector3).distance_to(p)
		if d < bd - 0.5 or (d <= bd + 0.5 and j >= 0 and absi(k - j) < absi(best - j)):
			bd = minf(bd, d)
			best = k
	return best

## Onde o seguidor fica enquanto o líder espera/puxa/recua: em leque atrás do ponto de espera (longe do bando). INF = formação
## de sempre atrás do líder.
static func hold_spot(sim, m: Dictionary, e: SimEntity, leader: SimEntity, idx: int) -> Vector3:
	if leader.brain is BotBrain and (leader.brain as BotBrain).dg_phase == "event_wait":
		return leader.position                     # boca do salão do evento: colado no líder (entram juntos)
	if not (leader.brain is BotBrain) or not ((leader.brain as BotBrain).dg_phase in ["rest", "pull", "back"]):
		return Vector3.INF
	var st := state(sim, m)
	var cur := int(st["cur"])
	var stage: Vector3 = (st["stage"] as Dictionary).get(cur, Vector3.INF)
	if cur < 0 or stage == Vector3.INF:
		return Vector3.INF
	var c: Vector3 = st["info"]["objs"][cur]["pos"]
	var away := Vector3(stage.x - c.x, 0.0, stage.z - c.z)
	away = away.normalized() if away.length() > 0.1 else Vector3.BACK
	var p: Vector3 = stage + away.rotated(Vector3.UP, (idx - 1.5) * 0.6) * Balance.PARTY_FOLLOW_DIST
	return p if MapGeometry.is_walkable(sim, p, m["def"], e.radius) and body_clear(sim, m, e, stage, p, 0.3) else stage

# ---------------------------------------------------------------------------
# Eventos novos da masmorra grande (M3, GDD §3.3): velas, escolta, espelhos, nós. Valem para qualquer bot do grupo do
# jogador da corrida (líder sem jogador ou seguidor, com o jogador ou não). O Torneio fica com event_hold/event_foe.
# ---------------------------------------------------------------------------

## Evento de tipo novo correndo neste mapa ({} = nenhum).
static func live_event(sim, m: Dictionary) -> Dictionary:
	var run: Dictionary = sim.rift_run
	if run.is_empty() or str(run.get("map", "")) != (m["def"] as MapDef).id:
		return EMPTY
	var ev: Dictionary = run.get("event", EMPTY)
	if str(ev.get("state", "")) != "running" or str(ev.get("kind", "tournament")) == "tournament":
		return EMPTY
	return ev

## O que o bot `e` faz no evento: acender a vela dele, ficar com o ferreiro e bater em quem vem, ir ao espelho aceso, bater nos
## nós. null = a lógica de sempre (cura, tanque segurando a leva, luta).
static func event_task(b: BotBrain, e: SimEntity, sim, m: Dictionary, members: Array, cmd: InputCommand, dt: float) -> InputCommand:
	var ev := live_event(sim, m)
	if ev.is_empty() or e.party_id < 0 or not e.is_alive():
		return null
	if e.gather_left > 0.0:                        # acendendo: parado até o fim do canal
		cmd.move = Vector2.ZERO
		cmd.aim = e.gather_node.get("pos", e.position)
		return cmd
	var role: String = b._role(e, sim)
	match str(ev["kind"]):
		"candles":
			return _task_candle(b, e, sim, m, ev, members, cmd, dt)
		"escort":
			return _task_escort(b, e, sim, m, ev, role, cmd, dt)
		"mirrors":
			return _task_mirror(b, e, sim, m, ev, members, cmd, dt)
		"nodes":
			return _task_nodes(b, e, sim, m, ev, role, cmd)
	return null

## Bots vivos do grupo neste mapa fora dos papéis `skip` (nenhum = todos), por id (a mesma divisão em todo bot).
static func _helpers(sim, e: SimEntity, members: Array, skip: Array) -> Array:
	var out: Array = []
	var any: Array = []
	for o: SimEntity in members:
		if o.kind != SimEntity.Kind.BOT or not o.is_alive() or o.map_id != e.map_id:
			continue
		any.append(o)
		if not (sim.role_of(o) in skip):
			out.append(o)
	if out.is_empty():
		out = any
	out.sort_custom(func(a, c): return a.id < c.id)
	return out

## Velas: quem não é tanque nem cura vai à vela apagada mais perto (divisão gulosa por id) e aperta F nela.
static func _task_candle(b: BotBrain, e: SimEntity, sim, m: Dictionary, ev: Dictionary, members: Array, cmd: InputCommand, dt: float) -> InputCommand:
	var lit: Array = ev["lit"]
	var pts: Array = ev["points"]
	var free: Array = []
	for i in lit.size():
		if not bool(lit[i]):
			free.append(i)
	if free.is_empty():
		return null
	var mine := -1
	for o: SimEntity in _helpers(sim, e, members, ["tank", "healer"]):
		var best := -1
		var bd := INF
		for i in free:
			var d: float = (pts[i] as Vector3).distance_squared_to(o.position)
			if d < bd:
				bd = d
				best = i
		if best < 0:
			break
		free.erase(best)
		if o == e:
			mine = best
			break
	if mine < 0:
		return null
	var c: Vector3 = pts[mine]
	cmd.aim = c
	if Vector2(c.x - e.position.x, c.z - e.position.z).length() > Balance.GATHER_RANGE * 0.6:
		cmd.move = go(b, e, sim, m, c, dt)
		return cmd
	cmd.interact = true                            # GatherSystem.start_gather (WorldSim: bot só acha objeto de evento/missão)
	return cmd

## Escolta: quem cura fica colado no ferreiro (ele só anda com alguém perto); o resto bate no atacante mais perto e, sem
## atacante, volta para o lado dele.
static func _task_escort(b: BotBrain, e: SimEntity, sim, m: Dictionary, ev: Dictionary, role: String, cmd: InputCommand, dt: float) -> InputCommand:
	var smith: SimEntity = sim.entities.get(int(ev["smith"]))
	if smith == null or not smith.is_alive():
		return null
	var foe := event_foe(sim, e) if role != "healer" else null
	if foe != null:
		return b._fight(e, sim, m, foe, cmd)
	var d := e.position.distance_to(smith.position)
	cmd.aim = smith.position
	if d > Balance.BOT_DG_ESCORT_KEEP:
		cmd.move = go(b, e, sim, m, smith.position, dt)
	return cmd

## Espelhos: o bot (não tanque) mais perto do espelho aceso vai pisar nele; os outros lutam (event_guard tira todos do espelho errado).
static func _task_mirror(b: BotBrain, e: SimEntity, sim, m: Dictionary, ev: Dictionary, members: Array, cmd: InputCommand, dt: float) -> InputCommand:
	var lit := int(ev["lit_i"])
	if lit < 0:
		return null
	var p: Vector3 = ev["points"][lit]
	var who: SimEntity = null
	var bd := INF
	for o: SimEntity in _helpers(sim, e, members, ["tank"]):
		var d := o.position.distance_squared_to(p)
		if d < bd:
			bd = d
			who = o
	if who != e:
		return null
	cmd.aim = p
	if Vector2(p.x - e.position.x, p.z - e.position.z).length() > Balance.DG60_EVENT_MIRROR_R * 0.5:
		cmd.move = go(b, e, sim, m, p, dt)
	return cmd

## Nós: dano bate no nó vivo mais perto (tanque segura a leva, cura cura).
static func _task_nodes(b: BotBrain, e: SimEntity, sim, m: Dictionary, ev: Dictionary, role: String, cmd: InputCommand) -> InputCommand:
	if role == "tank" or role == "healer":
		return null
	var best: SimEntity = null
	var bd := INF
	for id in ev.get("node_ids", []):
		var o: SimEntity = sim.entities.get(int(id))
		if o == null or not o.is_alive():
			continue
		var d := o.position.distance_squared_to(e.position)
		if d < bd:
			bd = d
			best = o
	return b._fight(e, sim, m, best, cmd) if best != null else null

## Passada final do comando na Dança dos Espelhos: com um espelho aceso, nenhum passo entra noutro espelho ainda não pisado da
## sequência (contorna pela tangente ou para). Quem já está em cima de um (entrou antes de acender) sai livre.
static func event_guard(sim, m: Dictionary, e: SimEntity, cmd: InputCommand) -> void:
	if cmd.move == Vector2.ZERO or e.party_id < 0:
		return
	var ev := live_event(sim, m)
	if ev.is_empty() or str(ev["kind"]) != "mirrors" or int(ev["lit_i"]) < 0:
		return
	var lit := int(ev["lit_i"])
	var pts: Array = ev["points"]
	var stepped: Array = ev["stepped"]
	var pos := Vector2(e.position.x, e.position.z)
	var keep := Balance.DG60_EVENT_MIRROR_R + Balance.BOT_DG_MIRROR_PAD
	for k in pts.size():
		if k == lit or bool(stepped[k]):
			continue
		var q: Vector3 = pts[k]
		var off := pos - Vector2(q.x, q.z)
		if off.length() <= Balance.DG60_EVENT_MIRROR_R:
			continue
		var nxt := off + cmd.move.normalized() * Balance.BOT_DG_GUARD_LOOK
		if nxt.length() >= keep:
			continue
		var tan := Vector2(-off.y, off.x).normalized()
		if tan.dot(cmd.move) < 0.0:
			tan = -tan
		cmd.move = tan if tan.dot(cmd.move) > 0.1 else off.normalized()
