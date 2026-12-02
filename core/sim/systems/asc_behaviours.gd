class_name AscBehaviours
extends RefCounted
## Ato V — passivos de comportamento da ascensão 46-60 (Asc60Catalog; production/act5-ascension-60-behaviours.md).
## Sem estado próprio: ganchos dos nós comprados em e.ct (ClassTalentSystem.refresh -> collect), recargas e marcas em
## e.leg50_ready (chaves "a5_*", fora do save). Ganchos:
##   N1 ct (skill_mods dos nós) · N2 fx (gatilhos no motor do PieceEffects, chave "a5_<id>") · N3 cond/cond_mods/when
##   N4 auto_cast (tick de ClassTalentSystem) · N5 kill:<skill> e N6 ambush (PieceEffects) · N7 extend · N8 cast at target
##   N9 minion_save (before_hit) · flags: regras pequenas nos sistemas de classe (ProgressionSystem.asc_flag).

## Passivos do Ato V comprados (entradas do catálogo).
static func bought(e: SimEntity) -> Array:
	var out: Array = []
	if e.class_def == null or e.asc_tree.is_empty():
		return out
	var nodes: Dictionary = GameData.asc_trees.get(e.class_def.id, {}).get("nodes", {})
	for nid in e.asc_tree:
		var n: Dictionary = nodes.get(nid, {})
		if n.has("a5"):
			out.append(n["a5"])
	return out

## N1/N2: junta os ganchos dos nós comprados em `ct` (chamado no fim do ClassTalentSystem.refresh).
static var off := false            # sondas: --a5_off desliga os passivos do Ato V (A/B no boss_probe)
static var only_class := ""         # sondas: --a5_class=<classe> liga só os passivos dessa classe
static var skip: Dictionary = {}     # sondas: --a5_skip=<nome,...> desliga só esses (nome curto do catálogo)

static func collect(e: SimEntity, ct: Dictionary) -> void:
	if off:
		return
	for o: Dictionary in bought(e):
		if skip.has(str(o["id"]).get_slice("_a5_", 1)) or (only_class != "" and not str(o["id"]).begins_with(only_class + "_")):
			continue
		var hooks: Dictionary = o.get("ct", {})
		for sid in hooks.get("skill_mods", {}):
			var sm: Dictionary = ct.get("skill_mods", {})
			sm[sid] = sm.get(sid, []) + [hooks["skill_mods"][sid]]
			ct["skill_mods"] = sm
		for cm in o.get("cond", []):
			ct["cond_mods"] = ct.get("cond_mods", []) + [cm]
		if o.has("auto"):
			ct["auto"] = ct.get("auto", []) + [(o["auto"] as Dictionary).merged({"key": "a5_" + str(o["id"])})]
		for fx: Dictionary in o.get("fx", []):
			var f := fx.duplicate()
			f["kind"] = "on_trigger"
			f["build"] = "a5"
			f["piece"] = o["id"]
			f["do"] = (fx["do"] as Array).map(func(a): return (a as Dictionary).merged({"a5": true}))
			ct["a5_fx"] = ct.get("a5_fx", []) + [f]
		if o.has("minion_save"):
			ct["minion_save"] = o["minion_save"]
		if o.has("flag"):
			var fl: Dictionary = ct.get("a5_flags", {})
			fl[o["flag"]] = true
			ct["a5_flags"] = fl
		ct["a5"] = true

# --- N3: condições ------------------------------------------------------------------------------------------------
## A condição `w` vale para `e` (alvo `t` quando há)? Todas as chaves precisam valer.
static func cond(sim: WorldSim, e: SimEntity, t: SimEntity, w: Dictionary) -> bool:
	for k in w:
		var v: Variant = w[k]
		match str(k):
			"hp_below":
				if e.hp >= e.stats.max_hp * float(v):
					return false
			"mp_above":
				if e.mp < e.stats.max_mp * float(v):
					return false
			"buff":
				if not e.buffs.any(func(b): return b.get("id") == str(v)):
					return false
			"form":
				if e.form != str(v):
					return false
			"still_s":
				if sim.time - float(e.leg50_ready.get("a5_still", sim.time)) < float(v):
					return false
			"ally_below":
				if ally_low(sim, e, float(v["below"]), float(v["radius"]), bool(v.get("self", false))) == null:
					return false
			"allies_below":
				if hurt_count(sim, e, float(v["below"]), float(v["radius"])) < int(v["n"]):
					return false
			"foes_on_me":
				if foes_on(sim, e, float(v["radius"])) < int(v["n"]):
					return false
			"foe_off_me":
				if foe_off(sim, e, float(v)) == null:
					return false
			"cast_within":
				if sim.time - float(e.leg50_ready.get("a5_cast_" + str(v[0]), -INF)) > float(v[1]):
					return false
			"momentum":
				if e.buff_stacks(Balance.RIPOSTE_MOMENTUM_BUFF) < int(v):
					return false
			"t_rooted":
				if t == null or not t.debuffs.any(func(d): return d.get("kind") == "root"):
					return false
			"t_dots":
				if t == null or t.debuffs.filter(func(d): return d.get("kind") == "dot" and int(d.get("src", -1)) == e.id).size() < int(v):
					return false
			"t_sunder_full":
				if t == null or SunderSystem.stacks(t) < int(Balance.SUNDER["max"]):
					return false
			"t_behind":
				if t == null or not Combat.is_behind(e, t):
					return false
	return true

## Skill com os cond_mods que valem agora (ProgressionSystem.resolve_skill, depois dos talentos).
static func apply_cond(sim: WorldSim, e: SimEntity, s: SkillDef) -> SkillDef:
	var list: Array = []
	for cm: Dictionary in e.ct.get("cond_mods", []):
		if str(cm["skill"]) == s.id and cm.has("mod") and cond(sim, e, null, cm["when"]):
			list.append(cm["mod"])
	if list.is_empty():
		return s
	var out: SkillDef = s.duplicate()
	out.talent_effects = s.talent_effects.duplicate(true)
	for md: Dictionary in list:
		for k in md.get("set", {}):
			out.set(k, md["set"][k])
		for k in md.get("effects", {}):
			out.talent_effects[k] = md["effects"][k]
	return out

## Custo de MP × (cond_mods com mp_mult; ex. Graça Ligeira: 0).
static func mp_mult(sim: WorldSim, e: SimEntity, s: SkillDef) -> float:
	var m := 1.0
	for cm: Dictionary in e.ct.get("cond_mods", []):
		if str(cm["skill"]) == s.id and cm.has("mp_mult") and cond(sim, e, null, cm["when"]):
			m *= float(cm["mp_mult"])
	return m

# --- N4: lançamento automático e regras de tick --------------------------------------------------------------------
## Tick de meio segundo (ClassTalentSystem.tick): parado há quanto tempo, lançamentos automáticos e regras de flag.
static func tick(sim: WorldSim, e: SimEntity) -> void:
	var last: Variant = e.leg50_ready.get("a5_pos")
	if last == null or (last as Vector3).distance_to(e.position) > 0.05:
		e.leg50_ready["a5_still"] = sim.time
		e.leg50_ready["a5_pos"] = e.position
	e.leg50_ready["a5_still_for"] = sim.time - float(e.leg50_ready["a5_still"])     # para o bot (sem a sim na mão)
	for a: Dictionary in e.ct.get("auto", []):
		auto_cast(sim, e, a)
	if flag(e, "a5_steady_valor") and e.buffs.any(func(b): return b.get("id") == "valor"):
		e.cc_immune_left = maxf(e.cc_immune_left, float(Balance.ASC5_PAL_STEADY_VALOR["immune"]))
	if flag(e, "a5_shared_armor"):
		_share_armor(sim, e)
	if e.ct.has("a5_flags"):
		flag_tick(sim, e)

static func flag(e: SimEntity, f: String) -> bool:
	return e.ct.has("a5_flags") and e.ct["a5_flags"].has(f)

## Lança `a.skill` sozinho se a condição vale: `every` s (de graça) ou `uses_cd` (a skill pronta; gasta a recarga real).
## Não lança atordoado, morto, montado (fora as skills montáveis), em canal, sem a skill ou sem alvo.
static func auto_cast(sim: WorldSim, e: SimEntity, a: Dictionary) -> bool:
	var sid: String = a["skill"]
	var key: String = a["key"]
	if not e.is_alive() or e.state == SimEntity.State.STUNNED or not PieceEffects.knows(e, sid) or not GameData.skills.has(sid):
		return false
	if sim.time < float(e.leg50_ready.get(key, -INF)):
		return false
	if e.mounted and not (sid in SkillsCatalog.MOUNTABLE):
		return false
	if e.current_skill != null and e.current_skill.effects.has("channel"):
		return false
	if bool(a.get("uses_cd", false)) and float(e.cooldowns.get(sid, 0.0)) > 0.0:
		return false
	if not cond(sim, e, null, a.get("when", {})):
		return false
	var s: SkillDef = GameData.skills[sid]
	var at := e.position
	var who: SimEntity = null
	match str(a.get("at", "self")):
		"foe":
			who = PieceEffects.nearest_foe(sim, e, e, Balance.ASC5_AUTO_RANGE)
			if who == null:
				return false
			at = who.position
		"ally_low":
			var w: Dictionary = a.get("when", {}).get("ally_below", {"below": 1.0, "radius": Balance.ASC5_ALLY_RANGE, "self": true})
			who = ally_low(sim, e, float(w["below"]), float(w["radius"]), bool(w.get("self", true)))
			if who == null:
				return false
	if bool(a.get("uses_cd", false)):
		var rs := ProgressionSystem.resolve_skill(sim, e, s)
		e.cooldowns[sid] = ChargeSystem.on_cast(e, rs, rs.cooldown_at(e.mastery_of(sid)) * e.stats.skill_cooldown_mult(sid))
		e.leg50_ready[key] = sim.time + 0.5
	else:
		e.leg50_ready[key] = sim.time + float(a["every"])
	var keep_sig := sim.signature_casting
	var keep := sim.power_scale
	sim.signature_casting = true
	sim.power_scale = float(a.get("power", 100.0)) / 100.0
	if who != null and who != e and s.kind == SkillDef.Kind.HEAL:
		var lv := e.mastery_of(sid) if sid in e.mastery else 0
		sim._heal(e, who, Combat.calc_heal(e, s.power_at(lv) * e.stats.skill_power_mult(sid) * sim.power_scale, sim.rng))
		Events.post(&"skill_effect", sid, e.position, who.position, 0.0)
	else:
		_cast_resolved(sim, e, sid, at)
	sim.power_scale = keep
	sim.signature_casting = keep_sig
	if a.has("stealth"):
		sim._apply_effects(e, e, {"stealth": float(a["stealth"])}, 0.0)
	Events.post(&"asc_auto_cast", e.id, sid)
	return true

## Armadura Partilhada: com a Armadura de Gelo, o grupo perto ganha a mesma redução × força (buff curto, renovado).
static func _share_armor(sim: WorldSim, e: SimEntity) -> void:
	var src: Dictionary = {}
	for b in e.buffs:
		if b.get("id") == "frost_armor" and not b.get("a5", false):
			src = b
	if src.is_empty():
		return
	var nb := {"id": "a5_frost_share", "a5": true, "remaining": ClassTalentSystem.KEEP}
	for k in src:
		if k in ["dr_pct", "def_pct", "mdef_pct"] and float(src[k]) > 0.0:
			nb[k] = float(src[k]) * float(Balance.ASC5_ELE_SHARED_ARMOR["strength"])
	for o: SimEntity in PieceEffects.allies(sim, e, float(Balance.ASC5_ELE_SHARED_ARMOR["radius"])):
		if o != e:
			o.put_buff(nb.duplicate())
			o.recompute_stats()

# --- N9 e esquivas certas --------------------------------------------------------------------------------------------
## Servo Escudo: golpe fatal em `target` mata a invocação dele mais perto (raio) e ele fica com hp% da vida. Devolve o dano.
static func minion_save(sim: WorldSim, target: SimEntity, amount: int) -> int:
	var ms: Dictionary = target.ct.get("minion_save", {})
	if ms.is_empty() or target.hp - amount > 0.0 or sim.time < float(target.leg50_ready.get("a5_minion_save", -INF)):
		return amount
	var best: SimEntity = null
	var bd := float(ms["radius"])
	for o: SimEntity in sim.maps[target.map_id]["entities"]:
		if o.kind == SimEntity.Kind.SUMMON and o.owner_id == target.id and o.is_alive() and not o.shade:
			var d := o.position.distance_to(target.position)
			if d <= bd:
				bd = d
				best = o
	if best == null:
		return amount
	target.leg50_ready["a5_minion_save"] = sim.time + float(ms["cd"])
	sim._kill(best, null)
	target.hp = maxf(target.hp, target.stats.max_hp * float(ms["hp"]))
	Events.post(&"buff_applied", target.id, "immortal", 0.5)
	if target == sim.player:
		Events.post(&"notification", "Um servo cai no seu lugar!")
	return 0

## Golpe direto que não pega de jeito nenhum: Bote Esquivo (buff a5_tiger_slip; conta como esquiva) ou Sombra Vigia.
## Devolve "dodge" (dispara as reações de esquiva), "shadow" (o clone leva) ou "".
static func sure_dodge(sim: WorldSim, target: SimEntity, attacker: SimEntity = null) -> String:
	if not target.is_character():
		return ""
	if attacker != null and flag(target, "a5_whirl_parry") and target.current_skill != null and target.current_skill.id == "ass_steel_whirl" \
			and attacker.position.distance_to(target.position) > Balance.ASC5_WHIRL_RANGED and Combat.in_guard_arc(target, attacker.position):
		return "dodge"                                   # Turbilhão que Apara: o projétil de frente é aparado
	if target.buffs.is_empty():
		return ""
	if target.buffs.any(func(b): return b.get("id") == "a5_tiger_slip"):
		target.drop_buff("a5_tiger_slip")
		return "dodge"
	if flag(target, "a5_shadow_parry") and ShadowSystem.has_shadow(target):
		var c := ShadowSystem.clone_of(sim, target)
		if c != null and int(target.leg50_ready.get("a5_parried_clone", -1)) != c.id:
			target.leg50_ready["a5_parried_clone"] = c.id
			Events.post(&"skill_effect", Balance.SHADOW_SKILL + "_parry", c.position, target.position, 0.0)
			return "shadow"
	return ""

## Grava a hora do lançamento (cond cast_within).
static func on_cast(sim: WorldSim, e: SimEntity, s: SkillDef) -> void:
	if e.ct.has("auto"):
		e.leg50_ready["a5_cast_" + s.id] = sim.time

# --- ajudantes ----------------------------------------------------------------------------------------------------
## Aliado (personagem do grupo ou você) mais ferido abaixo de `below` da vida a até `r` m (null se nenhum).
static func ally_low(sim: WorldSim, e: SimEntity, below: float, r: float, with_self: bool) -> SimEntity:
	var best: SimEntity = null
	var bf := below
	for o: SimEntity in PieceEffects.allies(sim, e, r):
		if o == e and not with_self:
			continue
		var f: float = o.hp / maxf(1.0, o.stats.max_hp)
		if f < bf:
			bf = f
			best = o
	return best

static func hurt_count(sim: WorldSim, e: SimEntity, below: float, r: float) -> int:
	return PieceEffects.allies(sim, e, r).filter(func(o): return o.hp < o.stats.max_hp * below).size()

## Inimigos vivos a até `r` m mirando `e`.
static func foes_on(sim: WorldSim, e: SimEntity, r: float) -> int:
	var n := 0
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.is_alive() and o.aggro_target == e.id and o.position.distance_to(e.position) <= r:
			n += 1
	return n

## Inimigo a até `r` m mirando outro aliado (não `e`).
static func foe_off(sim: WorldSim, e: SimEntity, r: float) -> SimEntity:
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or o.aggro_target < 0 or o.aggro_target == e.id or not e.is_hostile_to(o):
			continue
		if o.position.distance_to(e.position) <= r:
			var v: SimEntity = sim.entities.get(o.aggro_target)
			if v != null and v != e and e.is_friend(v):
				return o
	return null

# --- regras de flag (Ato V) -----------------------------------------------------------------------------------------
## Tick das regras de flag que olham o mundo (anjo, torreta, elemental, invocações do Invocador).
static func flag_tick(sim: WorldSim, e: SimEntity) -> void:
	var fl: Dictionary = e.ct.get("a5_flags", {})
	if fl.has("a5_angel_cover"):
		_angel_cover(sim, e)
	if fl.has("a5_spotter_turret") and not RangerAscension.turrets_of(sim, e).is_empty():
		for tu: SimEntity in RangerAscension.turrets_of(sim, e):
			if PieceEffects.nearest_foe(sim, e, tu, Balance.ASC5_AUTO_RANGE) != null:
				var mk: SkillDef = GameData.skills.get("ran_mark")
				if mk != null and _every(sim, e, "a5_spot", float(Balance.ASC5_RAN_SPOTTER_TURRET["every"])):
					sim._apply_effects(e, e, {"buff": mk.effects["buff"]}, 0.0)     # Torreta Observadora: a torreta acha o alvo, você ganha o Foco
					Events.post(&"asc_auto_cast", e.id, "ran_mark")
				break
	if fl.has("a5_guarding_elemental"):
		_guard_elemental(sim, e)
	if fl.has("a5_fire_elemental"):
		var el := ElementalSystem.elemental_of(sim, e)
		if el != null and el.elem_form == "fire":
			var o := PieceEffects.nearest_foe(sim, e, el, Balance.ASC5_AUTO_RANGE)
			if o != null and _every(sim, e, "a5_fire_el", float(Balance.ASC5_ELE_FIRE_ELEMENTAL["every"])):
				_free_cast(sim, e, "ele_flame_wave", o.position, float(Balance.ASC5_ELE_FIRE_ELEMENTAL["power"]))
	if fl.has("a5_king_command") or fl.has("a5_lich_curses"):
		for mn: SimEntity in sim.maps[e.map_id]["entities"]:
			if mn.kind != SimEntity.Kind.SUMMON or mn.owner_id != e.id or not mn.is_alive() or mn.monster_def == null:
				continue
			if mn.monster_def.id == "skeleton_king" and fl.has("a5_king_command") and _every(sim, e, "a5_king", float(Balance.ASC5_NEC_KING_COMMAND["every"])):
				for o: SimEntity in sim.maps[e.map_id]["entities"]:
					if o.kind == SimEntity.Kind.MONSTER and o.is_alive() and e.is_hostile_to(o) and o.position.distance_to(mn.position) <= float(Balance.ASC5_NEC_KING_COMMAND["radius"]):
						MobSystem.taunt(sim, o, mn, Balance.TAUNT_DURATION)
				Events.post(&"skill_effect", "nec_skeleton_king", mn.position, mn.position, float(Balance.ASC5_NEC_KING_COMMAND["radius"]))
			elif mn.monster_def.id == "lich_servant" and fl.has("a5_lich_curses"):
				var o := PieceEffects.nearest_foe(sim, e, mn, Balance.ASC5_AUTO_RANGE)
				var cw: SkillDef = GameData.skills.get("nec_curse_weakness")
				if o != null and cw != null and _every(sim, e, "a5_lich", float(Balance.ASC5_NEC_LICH_CURSES["every"])):
					sim._apply_effects(e, o, {"curse": cw.effects["curse"]}, 0.0)
					Events.post(&"skill_effect", "nec_curse_weakness", mn.position, o.position, 0.0)

## Como LegendEffects.legend_cast, mas com a skill resolvida (talentos, teia, passivos do Ato V valem no automático).
static func _cast_resolved(sim: WorldSim, e: SimEntity, sid: String, at: Vector3) -> void:
	if not sim.maps.has(e.map_id):
		return
	var keep := e.skill_aim
	e.skill_aim = at
	sim._apply_skill(e, ProgressionSystem.resolve_skill(sim, e, GameData.skills[sid]), sim.maps[e.map_id])
	e.skill_aim = keep

## Relógio de `every` s guardado em e.leg50_ready[key]: true quando pode agir (e já marca o próximo).
static func _every(sim: WorldSim, e: SimEntity, key: String, every: float) -> bool:
	if sim.time < float(e.leg50_ready.get(key, -INF)):
		return false
	e.leg50_ready[key] = sim.time + every
	return true

## Skill lançada de graça (poder %) como as das peças, com o aviso "auto" para a tela.
static func _free_cast(sim: WorldSim, e: SimEntity, sid: String, at: Vector3, power: float) -> void:
	if not GameData.skills.has(sid) or sim.signature_casting:
		return
	var keep := sim.power_scale
	sim.signature_casting = true
	sim.power_scale = power / 100.0
	_cast_resolved(sim, e, sid, at)
	sim.power_scale = keep
	sim.signature_casting = false
	Events.post(&"asc_auto_cast", e.id, sid)

## Anjo que Cobre: cada Anjo Guardião vivo escuda o aliado que cair abaixo do limiar (1 por anjo a cada icd).
static func _angel_cover(sim: WorldSim, e: SimEntity) -> void:
	var angels := ChoirSystem.angels_of(sim, e)
	if angels.is_empty():
		return
	var f := ally_low(sim, e, float(Balance.ASC5_BIS_ANGEL_COVER["below"]), Balance.ASC5_ALLY_RANGE, true)
	if f == null:
		return
	for a: SimEntity in angels:
		var key := "a5_angel_%d" % a.id
		if sim.time >= float(e.leg50_ready.get(key, -INF)):
			e.leg50_ready[key] = sim.time + float(Balance.ASC5_BIS_ANGEL_COVER["icd"])
			sim._apply_effects(e, f, {"shield": {"amount_pct_hp": float(Balance.ASC5_BIS_ANGEL_COVER["shield"]), "duration": Balance.SHIELD_BARRIER_TIME}}, 0.0)
			Events.post(&"skill_effect", "bis_ward", a.position, f.position, 0.0)
			Events.post(&"asc_auto_cast", e.id, "bis_ward")
			return

## Elemental Guardião: abaixo da vida, o elemental vai para "protect" por um tempo e volta ao modo de antes.
static func _guard_elemental(sim: WorldSim, e: SimEntity) -> void:
	var until := float(e.leg50_ready.get("a5_guard_until", -INF))
	if until > 0.0 and sim.time >= until:
		e.leg50_ready["a5_guard_until"] = -INF
		ElementalSystem.set_mode(sim, e, str(e.leg50_ready.get("a5_guard_prev", "attack")))
		return
	if until > 0.0 or e.hp >= e.stats.max_hp * float(Balance.ASC5_ELE_GUARDING["below"]) or e.elem_mode == "protect":
		return
	if ElementalSystem.elemental_of(sim, e) == null or not _every(sim, e, "a5_guard_icd", float(Balance.ASC5_ELE_GUARDING["icd"])):
		return
	e.leg50_ready["a5_guard_prev"] = e.elem_mode
	if ElementalSystem.set_mode(sim, e, "protect"):
		e.leg50_ready["a5_guard_until"] = sim.time + float(Balance.ASC5_ELE_GUARDING["time"])

## Caça em Par: o mergulho do falcão manda o lince no mesmo alvo (Ataque da Fera de graça).
static func on_dive(sim: WorldSim, e: SimEntity, t: SimEntity) -> void:
	if not flag(e, "a5_paired_hunt") or sim.pet_of(e) == null or not _every(sim, e, "a5_paired", float(Balance.ASC5_RAN_PAIRED_HUNT["icd"])):
		return
	_free_cast(sim, e, "ran_sic", t.position, float(Balance.ASC5_RAN_PAIRED_HUNT["power"]))

## Pouso Bradado: ao pousar do Salto Dracônico, o Brado ativo renova e o pulso dele sai de novo.
static func on_land(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	if not flag(e, "a5_landing_shout"):
		return
	var el := RangerAscension.shout_element(e)
	if el == "":
		return
	for b in e.buffs:
		if b.get("id") == RangerAscension.SHOUT_BUFFS[el]:
			b["remaining"] = maxf(float(b.get("remaining", 0.0)), Balance.SHOUT_TIME)
	RangerAscension.shout(sim, e, {"shout": {"element": el}}, m)
	Events.post(&"asc_auto_cast", e.id, "ran_dragon_jump")

## Eviscerar que Espalha: Eviscerar vai consumir `n` venenos de `t`: venenos novos nos inimigos perto dele.
static func on_evis(sim: WorldSim, e: SimEntity, t: SimEntity, n: int) -> void:
	var d: Dictionary = Balance.ASC5_ASS_EVIS_SPREAD
	var ps: SkillDef = GameData.skills.get("ass_poison")
	if n < int(d["min"]) or ps == null:
		return
	var dot: Dictionary = (ps.effects["dot"] as Dictionary).merged({"skill": "ass_poison"})
	for o: SimEntity in sim.maps[e.map_id]["entities"].duplicate():
		if o != t and o.is_alive() and e.is_hostile_to(o) and o.position.distance_to(t.position) <= float(d["radius"]):
			for i in range(int(d["n"])):
				sim._apply_effects(e, o, {"dot": dot}, 0.0)

# --- bots (§4 do doc) ---------------------------------------------------------------------------------------------
## Peso da skill na escolha do bot (FusionEffects.bot_skill_mult; 0 = segura). Skill de lançamento automático que gasta a
## recarga fica para o automático (fora de emergência); skill que volta no abate prefere alvo quase morto; Bote do Tigre e
## Corte Cruzado com o passivo, quando o alvo está batendo nele.
static func bot_skill_mult(e: SimEntity, t: SimEntity, s: SkillDef) -> float:
	for a: Dictionary in e.ct.get("auto", []):
		if str(a["skill"]) == s.id and bool(a.get("uses_cd", false)) and e.hp >= e.stats.max_hp * Balance.ASC5_BOT_HOLD_BELOW:
			return 0.0
	var m := 1.0
	if t != null and t.aggro_target != e.id:
		for cm: Dictionary in e.ct.get("cond_mods", []):
			if str(cm["skill"]) == s.id and cm["when"].has("still_s") and float(e.leg50_ready.get("a5_still_for", 0.0)) < float(cm["when"]["still_s"]):
				return 0.0                       # Tiro Plantado: com o chefe mirando outro, espera ficar parado (o bot para enquanto lança o resto)
	for fx: Dictionary in e.ct.get("a5_fx", []):
		if str(fx["on"]) == "kill:" + s.id and t != null and t.stats != null:
			m *= Balance.ASC5_BOT_EXEC_BIAS if t.hp < t.stats.max_hp * Balance.ASC5_BOT_EXEC_BELOW else 1.0
	if t != null and t.aggro_target == e.id and ((s.id == "ber_tiger_pounce" and flag_bought(e, "ber_tiger_pounce")) or (s.id == "ass_cross_slash" and flag_bought(e, "ass_cross_slash"))):
		m *= Balance.ASC5_BOT_EXEC_BIAS
	return m

## Algum passivo do Ato V mexe na skill `sid` por skill_mods (ct)?
static func flag_bought(e: SimEntity, sid: String) -> bool:
	return e.ct.has("skill_mods") and e.ct["skill_mods"].has(sid) and e.ct.has("a5")

## Lançamento automático da skill `sid` pronto agora (condição e relógio): o bot não gasta a dele (Chamado do Bastião).
static func auto_ready(sim: WorldSim, e: SimEntity, sid: String) -> bool:
	for a: Dictionary in e.ct.get("auto", []):
		if str(a["skill"]) == sid and sim.time >= float(e.leg50_ready.get(a["key"], -INF)) and cond(sim, e, null, a.get("when", {})):
			return true
	return false

