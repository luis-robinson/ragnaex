class_name PvpBrain
extends RefCounted
## Bots na Arena PvP (design/gdd/arenas-pvp.md §3.8), por cima do BotBrain (chamado no _think, como o GvgBrain):
## preparo = parado; luta = cura do time (curandeiro), foco no inimigo fraco (< PVP_BOT_FOCUS_LOW) ou no curandeiro,
## tanque separa quem bate no aliado mais fraco, curandeiro ferido se esconde atrás do pilar, dash guardado para
## sair do controle (PVP_BOT_DASH_CC), ninguém fica fora do círculo.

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
	# círculo: volta para dentro antes de tudo
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	var zr: float = float(mt.get("zone_r", mt["radius"]))
	if float(mt["fight_t"]) > Balance.ARENA_PVP_SHRINK_S and Vector2(e.position.x - c.x, e.position.z - c.z).length() > maxf(0.5, zr - 1.5):
		cmd.move = brain._steer(e, c, dt)
		return cmd
	# preso: dash para sair
	if Balance.PVP_BOT_DASH_CC and ArenaPvpSystem._rooted(e) and e.can_act():
		cmd.dash = true
		cmd.move = brain._steer(e, e.position - (_nearest(foes, e.position).position - e.position), dt)
		return cmd
	var role := ProgressionSystem.role_of(sim, e)
	if role == "healer":
		if e.hp < e.stats.max_hp * 0.5:
			var hide := _hide_spot(m, e, _nearest(foes, e.position))
			if hide != Vector3.INF and e.position.distance_to(hide) > 1.0:
				if brain._heal_party(e, sim, allies, cmd, dt):
					return cmd
				cmd.move = brain._steer(e, hide, dt)
				return cmd
		if brain._heal_party(e, sim, allies, cmd, dt):
			return cmd
	var target := _pick(sim, e, role, allies, foes)
	cmd = brain._fight(e, sim, m, target, cmd)
	if Balance.PVP_BOT_DASH_CC and cmd.dash and not ArenaPvpSystem._rooted(e):
		cmd.dash = false                          # o dash fica para sair do controle
	return cmd

static func _nearest(list: Array, at: Vector3) -> SimEntity:
	var best: SimEntity = null
	var bd := INF
	for x: SimEntity in list:
		var d := at.distance_squared_to(x.position)
		if d < bd:
			bd = d
			best = x
	return best

## Alvo: tanque separa (o inimigo mais perto do aliado mais fraco); o resto foca o fraco, senão o curandeiro, senão o perto.
static func _pick(sim, e: SimEntity, role: String, allies: Array, foes: Array) -> SimEntity:
	if role == "tank" and allies.size() > 1:
		var weak: SimEntity = null
		for a: SimEntity in allies:
			if a != e and (weak == null or a.hp / maxf(1.0, a.stats.max_hp) < weak.hp / maxf(1.0, weak.stats.max_hp)):
				weak = a
		if weak != null and weak.hp < weak.stats.max_hp * 0.7:
			return _nearest(foes, weak.position)
	var low: SimEntity = null
	for f: SimEntity in foes:
		if f.hp < f.stats.max_hp * Balance.PVP_BOT_FOCUS_LOW and (low == null or f.hp < low.hp):
			low = f
	if low != null:
		return low
	for f: SimEntity in foes:
		if ProgressionSystem.role_of(sim, f) == "healer":
			return f
	return _nearest(foes, e.position)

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
