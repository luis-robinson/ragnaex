class_name HopSystem
extends RefCounted
## Golpes que saltam entre inimigos (efeito "hop_strikes"; Supremas Sete Ventos e Lua Rubra, GDD ultimates-lv40 §9).
## Estado no lançador: SimEntity.hop = {skill, power, left, next_at, every, radius, iframe, prefer, last, fx, fury_end}.
## A cada `every` s some e reaparece ao lado de um inimigo a `radius` m (outro que o anterior, se houver; nunca através
## de parede) e bate com o poder do lançamento. Sem inimigo no raio = acaba na hora. Dash corta o resto.
## d = {"count", "every", "radius", "iframe": "all"|s, "prefer": ""|"unbled", "effects": {...}, "fury_end": n,
##      "only": ""|"sunder", "consume": {per}, "execute": {below, mult, boss_mult}, "land": s, "leap": bool,
##      "power_mult": x, "after_hit": bool, "delay": s}
## "land" > 0: salta e o golpe sai `land` s depois, no pouso (o alvo é guardado em "pending"); "leap" = a view desenha
## o salto em arco e toca o clipe da skill de novo a cada pouso (EntityView.hop_leap).
## "only": "sunder": só salta em quem tem a rachadura, mais cargas primeiro (sem rachado no raio = acaba); "prefer": "sunder"
## (Veredito do Carrasco, 2026-12-09): rachados primeiro, mas qualquer inimigo serve. Cada golpe gasta as cargas do alvo
## (`consume`, como Executar) e vale mais abaixo do limiar (`execute`). "power_mult": golpe = lançamento × x. "delay": o 1º
## salto sai `delay` s depois de começar ("after_hit": quem começa é o WorldSim, depois do golpe da própria skill).

## Começa a sequência (o 1º salto sai neste tique).
static func start(sim: WorldSim, e: SimEntity, s: SkillDef, power: float, d: Dictionary) -> void:
	e.hop = {"skill": s.id, "power": power * float(d.get("power_mult", 1.0)), "left": int(d.get("count", 3)),
		"next_at": sim.time + maxf(0.0, float(d.get("delay", 0.0))),
		"every": maxf(0.05, float(d.get("every", 0.2))), "radius": float(d.get("radius", 8.0)), "iframe": d.get("iframe", 0.0),
		"prefer": str(d.get("prefer", "")), "last": -1, "fx": d.get("effects", {}), "fury_end": int(d.get("fury_end", 0)),
		"only": str(d.get("only", "")), "consume": d.get("consume", {}), "execute": d.get("execute", {}),
		"land": maxf(0.0, float(d.get("land", 0.0))), "leap": bool(d.get("leap", false)),
		"home": _home(sim, e, s, float(d.get("radius", 8.0)))}
	tick(sim, e, sim.maps[e.map_id])

## Há inimigo rachado a `radius` m de `e`, com caminho livre? (o R de uma skill "only": "sunder" recusa sem nenhum)
static func has_marked(sim: WorldSim, e: SimEntity, radius: float) -> bool:
	if not sim.maps.has(e.map_id):
		return false
	var m: Dictionary = sim.maps[e.map_id]
	for o: SimEntity in m["entities"]:
		if o.position.distance_to(e.position) > radius + o.radius or not o.is_alive() or not e.is_hostile_to(o):
			continue
		if SunderSystem.stacks(o) > 0 and MapGeometry.line_walkable(sim, m, e.position, o.position, o.radius + e.radius):
			return true
	return false

## Dash do lançador: o resto da sequência se perde.
static func cancel(e: SimEntity) -> void:
	e.hop = {}

## Por tique enquanto há sequência (WorldSim._update_entity).
static func tick(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	var h := e.hop
	if not e.is_alive() or e.state == SimEntity.State.STUNNED:
		e.hop = {}
		return
	if str(h["iframe"]) == "all":
		e.iframe_left = maxf(e.iframe_left, 0.1)         # intocável a sequência inteira
	var s: SkillDef = GameData.skills.get(str(h["skill"]))
	if h.has("pending"):                               # salto com pouso: o golpe sai quando cai
		if sim.time < float(h["pending_at"]):
			return
		var pt: SimEntity = sim.entities.get(int(h["pending"]))
		h.erase("pending")
		if pt != null and pt.is_alive() and s != null:
			_hit(sim, e, pt, s, h)
		else:
			h["left"] = int(h["left"]) - 1              # o alvo caiu no ar: o salto conta
	while int(h["left"]) > 0 and sim.time >= float(h["next_at"]):
		var t := _pick(sim, e, m, h)
		if t == null or s == null:
			_finish(sim, e)
			return
		if not _jump(sim, e, t, m, s):
			h["last"] = t.id                          # sem chão andável ao lado dele: pula este alvo (nunca bate de longe)
			if str(h["only"]) != "":
				h["skipped"] = (h.get("skipped", []) as Array) + [t.id]     # rachado sem chão ao lado: não volta a ele
			h["skip"] = int(h.get("skip", 0)) + 1
			if int(h["skip"]) > 3:
				_finish(sim, e)
				return
			continue
		if not (h["iframe"] is String) and float(h["iframe"]) > 0.0:
			e.iframe_left = maxf(e.iframe_left, float(h["iframe"]))
		h["skip"] = 0                              # pulos sem chão contam por salto (até 3 seguidos), não pela sequência inteira
		h["next_at"] = float(h["next_at"]) + float(h["every"])
		if float(h["land"]) > 0.0:
			h["pending"] = t.id
			h["pending_at"] = float(h["next_at"]) - float(h["every"]) + float(h["land"])
			h["last"] = t.id
			return
		_hit(sim, e, t, s, h)
	if int(h["left"]) <= 0:
		_finish(sim, e)

## Um golpe da sequência em `t` (rachadura gasta e execução, se a skill pede).
static func _hit(sim: WorldSim, e: SimEntity, t: SimEntity, s: SkillDef, h: Dictionary) -> void:
	var p := float(h["power"])
	if not (h["consume"] as Dictionary).is_empty():
		p *= SunderSystem.consume(t, h["consume"])        # gasta a rachadura deste alvo
	if not (h["execute"] as Dictionary).is_empty():
		p *= UltEffects.execute_mult(t, h["execute"])
	sim._strike(e, t, s, p, s.kind, e.position)
	if not (h["fx"] as Dictionary).is_empty():
		sim._apply_effects(e, t, h["fx"], float(h["power"]))
	h["last"] = t.id
	h["left"] = int(h["left"]) - 1

static func _finish(sim: WorldSim, e: SimEntity) -> void:
	var n := int(e.hop.get("fury_end", 0))
	e.hop = {}
	if n > 0:
		FistSystem.gain_fury(sim, e, n)

## Alvo mirado (skill TARGET): o inimigo mais perto do ponto mirado. O último salto volta nele (Sete Ventos termina ao lado
## do chefe que você mirou, não num lacaio qualquer). -1 = sem (SELF: Lua Rubra).
static func _home(sim: WorldSim, e: SimEntity, s: SkillDef, r: float) -> int:
	if s.target != SkillDef.Target.TARGET or not sim.maps.has(e.map_id):
		return -1
	var best := -1
	var best_d := INF
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.is_alive() and e.is_hostile_to(o) and o.position.distance_to(e.position) <= r + o.radius:
			var d := o.position.distance_squared_to(e.skill_aim)
			if d < best_d:
				best_d = d
				best = o.id
	return best

## Próximo alvo: inimigo vivo a `radius` m com caminho livre; prefere outro que o anterior (e, com "unbled", quem não
## sangra por você); entre iguais o mais perto.
static func _pick(sim: WorldSim, e: SimEntity, m: Dictionary, h: Dictionary) -> SimEntity:
	var r := float(h["radius"])
	if int(h["left"]) == 1 and int(h.get("home", -1)) >= 0:      # o último salto volta no alvo mirado
		var home: SimEntity = sim.entities.get(int(h["home"]))
		if home != null and home.is_alive() and home.position.distance_to(e.position) <= r + home.radius and MapGeometry.line_walkable(sim, m, e.position, home.position, home.radius + e.radius):
			return home
	var best: SimEntity = null
	var best_s := -INF
	for o: SimEntity in m["entities"]:
		var d := o.position.distance_to(e.position)
		if d > r + o.radius or not o.is_alive() or not e.is_hostile_to(o) or o.stealth_left > 0.0:
			continue
		var marks := SunderSystem.stacks(o) if str(h.get("only", "")) == "sunder" or str(h["prefer"]) == "sunder" else 0
		if str(h.get("only", "")) == "sunder" and (marks <= 0 or (h.get("skipped", []) as Array).has(o.id)):
			continue
		if not MapGeometry.line_walkable(sim, m, e.position, o.position, o.radius + e.radius):
			continue
		var sc := -d + marks * 1000.0                 # rachados: mais cargas primeiro, entre iguais o mais perto
		if o.id != int(h["last"]):
			sc += 100.0
		if str(h["prefer"]) == "unbled" and not _bleeding(e, o):
			sc += 50.0
		if sc > best_s:
			best_s = sc
			best = o
	return best

static func _bleeding(e: SimEntity, o: SimEntity) -> bool:
	for d in o.debuffs:
		if d.get("kind") == "dot" and int(d.get("src", -1)) == e.id:
			return true
	return false

## Some e reaparece ao lado do alvo (do lado de onde veio), encarando-o. false = sem chão andável ao lado (não salta).
static func _jump(sim: WorldSim, e: SimEntity, t: SimEntity, m: Dictionary, s: SkillDef) -> bool:
	var from := e.position
	var dir := t.position - e.position
	dir.y = 0.0
	if dir.length() < 0.01:
		dir = -t.forward()
	dir = dir.normalized()
	var to := t.position - dir * (t.radius + e.radius + Balance.HOP_GAP)
	if not sim.is_walkable(to, m["def"], e.radius):
		return false
	e.position = to
	e.face_towards(t.position)
	Events.post(&"skill_effect", s.id, from, e.position, 0.6)
	return true
