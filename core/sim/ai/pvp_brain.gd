class_name PvpBrain
extends RefCounted
## Bots na Arena PvP (design/gdd/arenas-pvp.md §3.8), por cima do BotBrain (chamado no _think, como o GvgBrain).
## Preparo = parado. Luta, por papel (estado do time em mt["ai"][lado], nunca no save):
## - foco do time: um alvo para todos (menor vida ao alcance do time, curandeiro inimigo pesa x PVP_BOT_HEALER_FOCUS),
##   reavaliado a cada PVP_BOT_FOCUS_EVERY s e só troca se o novo for PVP_BOT_FOCUS_STICK x melhor (`team_focus`);
## - tanque: vai para cima do time inimigo (o foco: curandeiro deles quando ao alcance), separa quem aperta o aliado ferido
##   (< PVP_BOT_PEEL_HP com inimigo a PVP_BOT_PEEL_R m) com controle; nunca foge nem volta ao cercado;
## - curandeiro: atrás do tanque (PVP_BOT_HEALER_BACK m, longe do time inimigo), cura o mais ferido, bate no foco
##   sem sair da guia (PVP_BOT_HEALER_LEASH); pilar só quando é o alvo (`targeted`);
## - todos: dentro do círculo (margem PVP_BOT_ZONE_MARGIN), sem fuga por vida baixa, dash guardado para o controle.

static func active(sim, e: SimEntity) -> bool:
	return e.pvp_side != "" and ArenaPvpSystem.in_match(sim, e)

static func think(sim, e: SimEntity, brain: BotBrain, m: Dictionary, cmd: InputCommand, dt: float) -> InputCommand:
	var mt: Dictionary = ArenaPvpSystem.match_of(sim)
	brain.cur_def = m["def"]
	brain.cur_sim = sim
	cmd.aim = e.position + e.forward() * 2.0
	if str(mt.get("phase", "")) != "fight":
		cmd.move = Vector2.ZERO
		return cmd
	var foe_side := "B" if e.pvp_side == "A" else "A"
	var allies: Array = ArenaPvpSystem.fighters(sim, mt, e.pvp_side).filter(func(x: SimEntity): return x.is_alive())
	var foes: Array = ArenaPvpSystem.fighters(sim, mt, foe_side).filter(func(x: SimEntity): return x.is_alive())
	if foes.is_empty():
		cmd.move = Vector2.ZERO
		return cmd
	brain.flee_timer = -1.0                         # arena: ninguém foge por vida baixa (voltava ao cercado)
	if not Balance.PVP_BOT_BLOCK:
		brain.block_timer = 0.0                     # sem guarda reativa: todo inimigo "prepara golpe" e o tanque só bloqueava
	_track_hits(sim, mt, e)
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	var zr := zone_r(mt)
	# círculo: volta para dentro antes de tudo
	if _outside(e.position, c, zr - Balance.PVP_BOT_ZONE_MARGIN):
		cmd.move = brain._steer(e, c, dt)
		return cmd
	# preso: dash para sair
	if Balance.PVP_BOT_DASH_CC and ArenaPvpSystem._rooted(e) and e.can_act():
		cmd.dash = true
		cmd.move = brain._steer(e, e.position - (_nearest(foes, e.position).position - e.position), dt)
		return cmd
	var role := ProgressionSystem.role_of(sim, e)
	var focus := team_focus(sim, mt, e.pvp_side, allies, foes)
	if role == "healer":
		cmd = _healer(sim, e, brain, m, mt, cmd, dt, allies, foes, focus)
	elif role == "tank":
		cmd = _tank(sim, e, brain, m, cmd, allies, foes, focus)
	else:
		cmd = brain._fight(e, sim, m, focus, cmd)
	if Balance.PVP_BOT_DASH_CC and cmd.dash and not ArenaPvpSystem._rooted(e):
		cmd.dash = false                          # o dash fica para sair do controle
	# o passo não pode levar para fora do círculo (atirador recuando, curandeiro indo ao pilar)
	if cmd.move != Vector2.ZERO and _outside(e.position + Vector3(cmd.move.x, 0.0, cmd.move.y) * 1.2, c, zr - Balance.PVP_BOT_ZONE_MARGIN):
		cmd.move = brain._steer(e, c, dt)
	return cmd

## Raio atual do círculo da luta.
static func zone_r(mt: Dictionary) -> float:
	return float(mt.get("zone_r", mt["radius"]))

static func _outside(p: Vector3, c: Vector3, r: float) -> bool:
	return Vector2(p.x - c.x, p.z - c.z).length() > maxf(0.5, r)

## Estado de IA do lado (foco, marcas de "levou dano"); criado na 1ª vez.
static func _side_ai(mt: Dictionary, side: String) -> Dictionary:
	if not mt.has("ai"):
		mt["ai"] = {}
	var ai: Dictionary = mt["ai"]
	if not ai.has(side):
		ai[side] = {"focus": -1, "focus_t": -INF, "hits": {}}
	return ai[side]

## Foco do time `side`: o mesmo inimigo para todos. Pontua vida (curandeiro x PVP_BOT_HEALER_FOCUS); só conta quem
## está a até PVP_BOT_FOCUS_REACH m do centro do time e dentro do círculo; troca só a cada PVP_BOT_FOCUS_EVERY s e se o
## novo valer PVP_BOT_FOCUS_STICK x o atual (ou o atual caiu/saiu do alcance).
static func team_focus(sim, mt: Dictionary, side: String, allies: Array, foes: Array) -> SimEntity:
	var ai := _side_ai(mt, side)
	var cur: SimEntity = sim.entities.get(int(ai["focus"]))
	var cur_ok: bool = cur != null and cur.is_alive() and foes.has(cur)
	var now: float = sim.time
	if cur_ok and now - float(ai["focus_t"]) < Balance.PVP_BOT_FOCUS_EVERY:
		return cur
	var mid := _centroid(allies)
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	var zr := zone_r(mt)
	var best: SimEntity = null
	var best_v := INF
	var cur_v := INF
	for f: SimEntity in foes:
		var reach: bool = mid.distance_to(f.position) <= Balance.PVP_BOT_FOCUS_REACH and not _outside(f.position, c, zr + 1.0)
		var v := focus_value(sim, f)
		if not reach:
			v += 1.0e6 + mid.distance_to(f.position)     # ninguém ao alcance: o mais perto do time
		if f == cur:
			cur_v = v
		if v < best_v:
			best_v = v
			best = f
	ai["focus_t"] = now
	if cur_ok and cur_v < 1.0e6 and best_v > cur_v * Balance.PVP_BOT_FOCUS_STICK:
		return cur
	ai["focus"] = best.id if best != null else -1
	return best

## Valor de foco (menor = melhor): vida efetiva; curandeiro pesa x PVP_BOT_HEALER_FOCUS.
static func focus_value(sim, f: SimEntity) -> float:
	var v := f.hp
	if ProgressionSystem.role_of(sim, f) == "healer":
		v *= Balance.PVP_BOT_HEALER_FOCUS
	return v

static func _centroid(list: Array) -> Vector3:
	var s := Vector3.ZERO
	for x: SimEntity in list:
		s += x.position
	return s / maxf(1.0, float(list.size()))

static func _nearest(list: Array, at: Vector3) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for x: SimEntity in list:
		var d := at.distance_squared_to(x.position)
		if d < bd:
			bd = d
			best = x
	return best

## Tanque: separa o aliado apertado (controle no agressor); senão vai no foco do time (curandeiro deles quando ao alcance).
static func _tank(sim, e: SimEntity, brain: BotBrain, m: Dictionary, cmd: InputCommand, allies: Array, foes: Array, focus: SimEntity) -> InputCommand:
	var target := peel_target(e, allies, foes)
	var peel := target != null
	if target == null:
		target = focus                             # o foco do time já pesa o curandeiro inimigo
	if peel and e.can_act():
		var dist := e.position.distance_to(target.position) - target.radius - e.radius
		var stun := brain._stun_skill(e, target, dist)
		if stun >= 0:
			cmd.skill_slot = stun                  # controle no agressor do aliado
			cmd.aim = target.position
			return cmd
	return brain._fight(e, sim, m, target, cmd)

## Agressor a separar: o inimigo mais perto do aliado mais ferido abaixo de PVP_BOT_PEEL_HP com inimigo a até
## PVP_BOT_PEEL_R m dele (null = ninguém apertado).
static func peel_target(e: SimEntity, allies: Array, foes: Array) -> SimEntity:
	var weak: SimEntity = null
	for a: SimEntity in allies:
		if a == e or a.hp >= a.stats.max_hp * Balance.PVP_BOT_PEEL_HP:
			continue
		if weak == null or a.hp / maxf(1.0, a.stats.max_hp) < weak.hp / maxf(1.0, weak.stats.max_hp):
			weak = a
	if weak == null:
		return null
	var f := _nearest(foes, weak.position)
	if f == null or f.position.distance_to(weak.position) > Balance.PVP_BOT_PEEL_R:
		return null
	return f

## Curandeiro: cura o mais ferido; alvo de alguém = pilar; senão fica atrás do tanque e bate no foco sem sair da guia.
static func _healer(sim, e: SimEntity, brain: BotBrain, m: Dictionary, mt: Dictionary, cmd: InputCommand, dt: float, allies: Array, foes: Array, focus: SimEntity) -> InputCommand:
	if brain._heal_party(e, sim, allies, cmd, dt):
		return cmd
	if targeted(sim, mt, e) and e.hp < e.stats.max_hp * Balance.PVP_BOT_HEALER_HIDE_HP:
		var hide := _hide_spot(m, e, _nearest(foes, e.position))
		if hide != Vector3.INF and e.position.distance_to(hide) > 1.0:
			cmd.move = brain._steer(e, hide, dt)
			return cmd
	var spot := healer_spot(sim, mt, e, allies, foes)
	if spot != Vector3.INF and e.position.distance_to(spot) > Balance.PVP_BOT_HEALER_LEASH:
		cmd.move = brain._steer(e, spot, dt)
		return cmd
	cmd = brain._fight(e, sim, m, focus, cmd)
	if spot != Vector3.INF and cmd.move != Vector2.ZERO:
		var nxt := e.position + Vector3(cmd.move.x, 0.0, cmd.move.y) * 1.2
		if nxt.distance_to(spot) > Balance.PVP_BOT_HEALER_LEASH:
			cmd.move = Vector2.ZERO                # não persegue para longe do tanque
	return cmd

## Lugar do curandeiro: PVP_BOT_HEALER_BACK m atrás do tanque (do lado oposto ao time inimigo), puxado para dentro do
## círculo. Sem tanque vivo: atrás do centro do time. INF = sozinho.
static func healer_spot(sim, mt: Dictionary, e: SimEntity, allies: Array, foes: Array) -> Vector3:
	var anchor: SimEntity = null
	for a: SimEntity in allies:
		if a != e and ProgressionSystem.role_of(sim, a) == "tank":
			anchor = a
			break
	var others: Array = allies.filter(func(x: SimEntity): return x != e)
	if others.is_empty():
		return Vector3.INF
	var base := anchor.position if anchor != null else _centroid(others)
	var away := base - _centroid(foes)
	away.y = 0.0
	var spot := base + (away.normalized() if away.length() > 0.1 else Vector3.ZERO) * Balance.PVP_BOT_HEALER_BACK
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	var lim := maxf(0.5, zone_r(mt) - Balance.PVP_BOT_ZONE_MARGIN - 1.0)
	var off := Vector3(spot.x - c.x, 0.0, spot.z - c.z)
	if off.length() > lim:
		spot = c + off.normalized() * lim
	return spot

## Marca "levou dano" por janela de PVP_BOT_HIT_WINDOW s (perdeu > PVP_BOT_HIT_PCT da vida nela).
static func _track_hits(sim, mt: Dictionary, e: SimEntity) -> void:
	var hits: Dictionary = _side_ai(mt, e.pvp_side)["hits"]
	var now: float = sim.time
	var r: Array = hits.get(e.id, [])
	if r.is_empty():
		hits[e.id] = [e.hp, now, -INF]
		return
	if now - float(r[1]) >= Balance.PVP_BOT_HIT_WINDOW:
		if float(r[0]) - e.hp > e.stats.max_hp * Balance.PVP_BOT_HIT_PCT:
			r[2] = now
		r[0] = e.hp
		r[1] = now

## `e` é o alvo de alguém agora (perdeu vida na última janela)?
static func targeted(sim, mt: Dictionary, e: SimEntity) -> bool:
	var r: Array = _side_ai(mt, e.pvp_side)["hits"].get(e.id, [])
	return not r.is_empty() and float(sim.time) - float(r[2]) <= Balance.PVP_BOT_HIT_WINDOW * 2.0

## Atrás do pilar mais perto (lado oposto ao inimigo); INF = sem pilar perto.
static func _hide_spot(m: Dictionary, e: SimEntity, foe: SimEntity) -> Vector3:
	var def: MapDef = m["def"]
	var best := Vector3.INF
	var bd := INF
	for o in def.obstacles:
		if str(o.get("kind", "")) != "pillar":
			continue
		var p := Vector3(float(o["pos"].x), 0.0, float(o["pos"].z)) if o.get("pos") is Vector3 else Vector3(float(o.get("x", 0.0)), 0.0, float(o.get("z", 0.0)))
		var d := e.position.distance_to(p)
		if d < bd and d < Balance.PVP_BOT_HEALER_HIDE * 3.0:
			bd = d
			var away := (p - foe.position) if foe != null else Vector3.RIGHT
			away.y = 0.0
			best = p + away.normalized() * 2.2
	return best
