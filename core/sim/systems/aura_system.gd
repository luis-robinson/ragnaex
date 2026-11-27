class_name AuraSystem
extends RefCounted
## Auras de liga/desliga (efeito "aura" de skill, ex.: Aura do Bastião do Paladino Guardião).
## Ligar = o `buff` da skill (com "toggle", sem fim) fica em quem lançou; enquanto durar, o grupo e as invocações
## a `radius` m recebem o `ally` com o mesmo id, renovado a cada Balance.AURA_TICK (some Balance.AURA_KEEP s depois
## de sair do raio ou da aura desligar). Lançar de novo desliga. Morrer limpa os buffs (desliga também).

## A aura desta skill está ligada em `e`?
static func aura_on(e: SimEntity, s: SkillDef) -> bool:
	var id := aura_id(s)
	return id != "" and e.buffs.any(func(b): return b.get("id") == id and b.get("toggle", false))

static func aura_id(s: SkillDef) -> String:
	var b = s.effects.get("buff")
	return str(b.get("id", "")) if b is Dictionary else ""

static func switch_off(sim: WorldSim, e: SimEntity, s: SkillDef) -> void:
	e.drop_buff(aura_id(s))
	e.recompute_stats()
	Events.post(&"buff_applied", e.id, aura_id(s) + "_off", 0.0)
	if e == sim.player:
		Events.post(&"notification", "%s desligada" % s.name)

## Renova o buff de aliado de cada aura ligada no mapa.
static func tick(sim: WorldSim, m: Dictionary, dt: float) -> void:
	m["aura_t"] = float(m.get("aura_t", 0.0)) + dt
	if float(m["aura_t"]) < Balance.AURA_TICK:
		return
	m["aura_t"] = 0.0
	for e: SimEntity in m["entities"].duplicate():          # o pulso pode matar (a lista muda)
		if e.kind == SimEntity.Kind.MONSTER:
			if e.monster_def.aura != "" and e.is_alive():
				mob_aura(sim, e, m)
			continue
		if not e.is_alive() or e.buffs.is_empty() or not e.is_character():
			continue
		if not MountedCombat.ward_buff(e).is_empty():
			MountedCombat.ward_tick(sim, e, m)            # Asas Protetoras (Templário): redução de dano no grupo perto
		for b in e.buffs:
			if b.get("orbit") is Dictionary:
				orbit_tick(sim, e, m, b)
				continue
			if not b.get("toggle", false) or not (b.get("aura") is Dictionary):
				continue
			var au: Dictionary = b["aura"]
			if au.get("pulse") is Dictionary:
				b["pulse_t"] = float(b.get("pulse_t", 0.0)) + Balance.AURA_TICK
				if float(b["pulse_t"]) >= Balance.AURA_PULSE_EVERY and e.combat_timer > 0.0:     # só em combate: não puxa bicho na estrada
					b["pulse_t"] = 0.0
					pulse(sim, e, m, au["pulse"])
			var ally: Dictionary = au.get("ally", {}).duplicate()
			ally["id"] = b["id"]
			ally["aura_from"] = e.id
			for t in receivers(sim, e, m, float(au.get("radius", 12.0)) * MountedCombat.banner_mult(e)):     # Estandarte: montado, mais longe
				_keep(t, ally)

## Pulso da aura (Juízo do Bastião): dano sagrado nos inimigos a `radius` m, `power` × ATK por pulso.
## Sai do tanque, então gera ameaça (× threat_pct): segura um bando inteiro, não só o alvo.
static func pulse(sim: WorldSim, e: SimEntity, m: Dictionary, pu: Dictionary) -> void:
	var R := float(pu.get("radius", 3.5))
	for t: SimEntity in m["entities"].duplicate():
		if not t.is_alive() or not e.is_hostile_to(t) or t.position.distance_to(e.position) > R + t.radius:
			continue
		var r := Combat.calc_damage(e, t, float(pu.get("power", 0.4)), SkillDef.Kind.MAGICAL if e.stats.matk > e.stats.patk else SkillDef.Kind.PHYSICAL, sim.rng, e.position)
		sim._deal_damage(e, t, int(r["amount"]), bool(r["crit"]), false, "aura", e.position)

## Martelos que giram em volta (efeito "orbit" de skill, Martelos Abençoados): buff com tempo em quem lançou; o poder de
## cada batida é o do lançamento (`power`, já com maestria, Juramento, conjunto...). Bate a cada `every` s (no relógio de tick).
static func start_orbit(e: SimEntity, s: SkillDef, ob: Dictionary, power: float) -> void:
	var id := str(ob.get("id", s.id))
	var dur := float(ob.get("duration", 6.0))
	var b := {"id": id, "remaining": dur, "duration": dur, "orbit": {"power": power, "radius": s.radius, "every": float(ob.get("every", Balance.AURA_TICK)),
		"kind": s.kind, "skill": s.id, "t": 0.0, "fx": ob.get("effects", {})}}
	if ob.get("oath_lock", false):
		b["oath_lock"] = true                      # Céu de Martelos: Juramento cheio enquanto os martelos giram
	e.put_buff(b)
	Events.post(&"buff_applied", e.id, id, dur)

## Uma passada do relógio (Balance.AURA_TICK) num buff com "orbit": conta o tempo e bate em volta quando dá.
static func orbit_tick(sim: WorldSim, e: SimEntity, m: Dictionary, b: Dictionary) -> void:
	var ob: Dictionary = b["orbit"]
	ob["t"] = float(ob.get("t", 0.0)) + Balance.AURA_TICK
	if float(ob["t"]) + 0.001 < float(ob["every"]):
		return
	ob["t"] = 0.0
	var R := float(ob["radius"])
	var hit := false
	for t: SimEntity in m["entities"].duplicate():          # como o pulso da aura: só o dano (sem reação de arma lendária a cada batida)
		if not t.is_alive() or not e.is_hostile_to(t) or t.position.distance_to(e.position) > R + t.radius:
			continue
		var r := Combat.calc_damage(e, t, float(ob["power"]), ob["kind"], sim.rng, e.position)
		var ut := WorldSim.is_ult_id(str(ob.get("skill", "")))
		sim.ult_tag += 1 if ut else 0             # Céu de Martelos: dano de Suprema (medição)
		sim._deal_damage(e, t, int(r["amount"]), bool(r["crit"]), bool(r["blocked"]), "physical", e.position)
		sim.ult_tag -= 1 if ut else 0
		if not (ob.get("fx", {}) as Dictionary).is_empty() and t.is_alive():
			sim._apply_effects(e, t, ob["fx"], float(ob["power"]))     # Céu de Martelos: Marca da Penitência a cada batida
		hit = true
	if hit:
		e.combat_timer = Balance.AGGRO_LOSE_TIME
		Events.post(&"skill_effect", str(ob.get("skill", "")), e.position, e.position, -2.0)     # raio -2 = batida dos martelos (FX pequeno)

## Quem recebe a aura: o grupo de `e` e as invocações dele a até R metros (sem ele: o dele é o buff da skill).
static func receivers(sim: WorldSim, e: SimEntity, m: Dictionary, R: float) -> Array:
	var out: Array = []
	for t: SimEntity in m["entities"]:
		if t == e or not t.is_alive() or t.position.distance_to(e.position) > R:
			continue
		if (t.is_character() and e.party_id >= 0 and t.party_id == e.party_id) or (t.kind == SimEntity.Kind.SUMMON and t.owner_id == e.id):
			out.append(t)
	return out

static func _keep(t: SimEntity, ally: Dictionary) -> void:
	for x in t.buffs:
		if x.get("id") == ally["id"]:
			if x.get("toggle", false):
				return                         # ele mesmo tem a aura ligada (dois tanques): vale a dele
			if x.has("aura_from"):
				x["remaining"] = Balance.AURA_KEEP
				return
	var nb := ally.duplicate()
	nb["remaining"] = Balance.AURA_KEEP
	t.put_buff(nb)
	t.recompute_stats()
	Events.post(&"buff_applied", t.id, nb["id"], Balance.AURA_KEEP)

# ---------------------------------------------------------------------------
# Aura de facção de monstro (Agitador da Horda, design/gdd/ato2-horda.md F4)
# ---------------------------------------------------------------------------

## Aura do monstro `e` (MonsterDef.aura -> Balance.MOB_AURAS): monstros vivos da mesma facção a `radius` m recebem o
## buff (renova pelo id; duas auras não somam). Ele mesmo não recebe.
static func mob_aura(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	var au: Dictionary = Balance.MOB_AURAS.get(e.monster_def.aura, {})
	if au.is_empty() or e.monster_def.faction == "":
		return
	var R: float = float(au["radius"])
	var r2 := R * R
	var link: SimEntity = null                 # sinapse (Ato IV §7.2): alvo dela para quem está sem alvo
	if au.get("elo", false) and e.aggro_target >= 0:
		link = sim.entities.get(e.aggro_target)
		if link != null and (not link.is_alive() or link.map_id != e.map_id):
			link = null
	for t: SimEntity in m["entities"]:
		if t == e or t.kind != SimEntity.Kind.MONSTER or t.position.distance_squared_to(e.position) > r2:
			continue
		if not t.is_alive() or t.monster_def.faction != e.monster_def.faction:
			continue
		var ally: Dictionary = (au["ally"] as Dictionary).duplicate()
		ally["id"] = au["id"]
		ally["aura_from"] = e.id
		ally["mob_stat"] = true
		_keep(t, ally)
		if link != null and t.aggro_target != link.id and not is_feral(t):
			_link_target(sim, t, link)

## Elo: sem alvo, ou alvo atual mais que SYNAPSE_RETARGET_M m mais longe que o da sinapse e sem ameaça que segure
## (não arranca o bando do tanque).
static func _link_target(sim: WorldSim, t: SimEntity, link: SimEntity) -> void:
	if t.aggro_target >= 0:
		if not t.threat.is_empty():
			return
		var cur: SimEntity = sim.entities.get(t.aggro_target)
		if cur != null and cur.is_alive() and cur.map_id == t.map_id and t.position.distance_to(cur.position) <= t.position.distance_to(link.position) + Balance.SYNAPSE_RETARGET_M:
			return
	t.aggro_target = link.id
	t.aggro_timer = Balance.AGGRO_LOSE_TIME

## Monstro ferino (sinapse morta perto): o buff com `feral` ({} = não).
static func feral_buff(e: SimEntity) -> Dictionary:
	for b in e.buffs:
		if b.get("feral", false):
			return b
	return {}

static func is_feral(e: SimEntity) -> bool:
	return not e.buffs.is_empty() and not feral_buff(e).is_empty()

## Dono de aura de facção morreu: quem da facção está a `demoralize.radius` m fica desanimado (renova, não soma).
static func on_mob_death(sim: WorldSim, e: SimEntity) -> void:
	if e.monster_def == null or e.monster_def.aura == "" or not sim.maps.has(e.map_id):
		return
	var au: Dictionary = Balance.MOB_AURAS.get(e.monster_def.aura, {})
	var dm: Dictionary = au.get("demoralize", {})
	if dm.is_empty():
		return
	var r2: float = float(dm["radius"]) * float(dm["radius"])
	for t: SimEntity in sim.maps[e.map_id]["entities"]:
		if t == e or t.kind != SimEntity.Kind.MONSTER or not t.is_alive() or t.monster_def.faction != e.monster_def.faction:
			continue
		if t.position.distance_squared_to(e.position) > r2:
			continue
		t.put_buff({"id": dm["id"], "remaining": float(dm["duration"]), "duration": float(dm["duration"]), "atk_pct": float(dm["atk_pct"]),
			"speed_pct": float(dm["speed_pct"]), "dr_pct": float(dm.get("dr_pct", 0.0)), "feral": bool(dm.get("feral", false)), "mob_stat": true})
		t.recompute_stats()
		if dm.get("feral", false):                 # ferino: larga alvo e ameaça e para o golpe que preparava (MonsterBrain foge)
			t.aggro_target = -1
			t.threat.clear()
			t.taunt_left = 0.0
			if t.state == SimEntity.State.CASTING:
				sim._cancel_cast(t)
		Events.post(&"buff_applied", t.id, str(dm["id"]), float(dm["duration"]))
