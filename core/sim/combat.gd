class_name Combat
extends RefCounted

## Quadros de hit-stop de um golpe (C2): básico = os dele; golpe físico pesado (preparo >= CAST_HEAVY_STARTUP) e
## finalizador ganham o piso HIT_STOP_HEAVY_FRAMES; tudo com teto HIT_STOP_CAP_FRAMES. 0 continua 0 (sem parada).
static func hit_stop_frames(s: SkillDef, frames: int, finisher: bool, basic: bool) -> int:
	if frames <= 0:
		return 0
	if not basic and (finisher or (s.kind == SkillDef.Kind.PHYSICAL and s.startup >= Balance.CAST_HEAVY_STARTUP)):
		frames = maxi(frames, Balance.HIT_STOP_HEAVY_FRAMES)
	return mini(frames, Balance.HIT_STOP_CAP_FRAMES)
## Fórmulas de dano/cura/bloqueio e seleção de alvos. Funções puras sobre SimEntity.

## Ordem na faixa: quem está no eixo, depois quem está de lado, por último quem está atrás; dentro de cada grupo, o mais perto.
static func _lane_rank(e: SimEntity, start: Vector3, dir: Vector3) -> float:
	var rel: Vector3 = e.position - start
	rel.y = 0.0
	var along := rel.dot(dir)
	if along < 0.0:
		return 2000.0 - along
	return along if absf(rel.cross(dir).y) <= e.radius else 1000.0 + along

## O golpe vindo de `from` entra no arco de guarda de `target`? De cima do alvo conta como frente.
static func in_guard_arc(target: SimEntity, from: Vector3) -> bool:
	var d := Vector2(from.x - target.position.x, from.z - target.position.z)
	if d.length_squared() < 0.0025:
		return true
	var f := target.forward()
	return absf(Vector2(f.x, f.z).angle_to(d)) <= deg_to_rad(Balance.BLOCK_ARC_DEG * 0.5)

## Calcula o dano de `attacker` em `target`.
## kind: SkillDef.Kind.PHYSICAL ou MAGICAL. `from`: de onde o golpe vem (padrão: posição de quem bate).
## Soma de um campo das maldições ativas (taken_pct / weaken_pct).
static func curse_sum(e: SimEntity, key: String) -> float:
	var s := 0.0
	for d in e.debuffs:
		if d.get("kind") == "curse":
			s += float(d.get(key, 0.0))
	return s

## % de dano a mais que o alvo recebe pelas maldições: as MARCAS (curse com `mark`: Marca do Predador, Presa, arma
## lendária `mark`; de qualquer fonte) somam até Balance.MARK_TAKEN_CAP; as outras maldições somam por fora.
static func taken_pct(e: SimEntity) -> float:
	var marks := 0.0
	var rest := 0.0
	for d in e.debuffs:
		if d.get("kind") == "curse":
			if d.get("mark", false):
				marks += float(d.get("taken_pct", 0.0))
			else:
				rest += float(d.get("taken_pct", 0.0))
	return rest + minf(marks, Balance.MARK_TAKEN_CAP)

## Alvo marcado como Presa pelo falcão (FalconSystem.mark)?
static func has_prey(e: SimEntity) -> bool:
	for d in e.debuffs:
		if d.get("prey", false):
			return true
	return false

## Atacante está atrás do alvo (pelas costas)?
static func is_behind(attacker: SimEntity, target: SimEntity) -> bool:
	var to := attacker.position - target.position
	to.y = 0.0
	if to.length() < 0.01:
		return false
	return target.forward().dot(to.normalized()) < Balance.BACKSTAB_ARC

## Gelo estilhaça: skill de gelo (elemento "frost" ou tema "ice") em alvo retardado, preso ou atordoado bate mais forte.
static func frost_mult(skill: SkillDef, target: SimEntity) -> float:
	if skill == null or not (skill.elements.has("frost") or skill.vfx == "ice"):
		return 1.0
	return Balance.FROST_SHATTER_MULT if is_chilled(target) else 1.0

## Raio: skill de raio (elemento "storm" ou tema "lightning") que causa dano e ainda não atordoa rola a chance de atordoar.
static func storm_can_stun(skill: SkillDef) -> bool:
	return skill != null and (skill.elements.has("storm") or skill.vfx == "lightning") and skill.power > 0.0 \
		and not skill.effects.has("stun") and skill.kind in [SkillDef.Kind.PHYSICAL, SkillDef.Kind.MAGICAL]

## Lentidão de gelo (debuff "slow" com "frost"): velocidade de ataque -Balance.FROST_ASPD_SLOW% = intervalo do básico × isto.
## Várias lentidões de gelo não somam (vale uma).
static func frost_attack_mult(e: SimEntity) -> float:
	if e.debuffs.is_empty():
		return 1.0
	for d in e.debuffs:
		if d.get("kind") == "slow" and d.get("frost", false):
			return 1.0 / (1.0 - Balance.FROST_ASPD_SLOW / 100.0)
	return 1.0

static func is_chilled(t: SimEntity) -> bool:
	if t.state == SimEntity.State.STUNNED:
		return true
	for d in t.debuffs:
		if d.get("kind") in ["slow", "root"]:
			return true
	return false

## Sequência de golpes (efeito "strikes": {"weights": [...], "at": [...], "crit_last": bool}): quantos golpes.
static func strike_count(st: Dictionary) -> int:
	return (st.get("weights", []) as Array).size()

## Parte do power da skill que o golpe `i` da sequência leva (weights normalizados: a soma é o power inteiro).
static func strike_share(st: Dictionary, i: int) -> float:
	var w: Array = st.get("weights", [])
	if w.is_empty():
		return 1.0
	var total := 0.0
	for x in w:
		total += float(x)
	return float(w[clampi(i, 0, w.size() - 1)]) / maxf(total, 0.001)

## O golpe `i` é o crítico garantido da sequência (o último, com crit_last)?
static func strike_crit(st: Dictionary, i: int) -> bool:
	return bool(st.get("crit_last", false)) and i == strike_count(st) - 1

static func calc_damage(attacker: SimEntity, target: SimEntity, power: float, kind: int, rng: RandomNumberGenerator, from: Variant = null, force_crit := false) -> Dictionary:
	var magical := kind == SkillDef.Kind.MAGICAL
	var atk := attacker.stats.matk if magical else attacker.stats.patk
	var def := target.stats.mdef if magical else target.stats.pdef
	var crit_chance := attacker.stats.crit_mag if magical else attacker.stats.crit_phys
	var behind := attacker.stats.backstab > 0.0 and is_behind(attacker, target)
	if attacker.stats.prey_crit > 0.0 and not target.debuffs.is_empty() and has_prey(target):
		crit_chance += attacker.stats.prey_crit      # Olhos do Céu: o grupo acerta a Presa no ponto fraco
	if behind:              # Assassino pelas costas: mais crítico e mais dano
		crit_chance += Balance.BACKSTAB_CRIT
		power *= 1.0 + attacker.stats.backstab / 100.0
	var raw := atk * power - def * Balance.DEF_FACTOR
	raw = maxf(raw, atk * power * 0.15)   # piso: 15% do dano bruto
	var variance := 1.0 + rng.randf_range(-Balance.DMG_VARIANCE, Balance.DMG_VARIANCE)
	var crit := rng.randf() * 100.0 < crit_chance or force_crit     # crítico garantido (último golpe de "strikes"); bloqueio ainda vence
	var amount := raw * variance * (attacker.stats.crit_mult() if crit else 1.0)
	amount *= 1.0 + attacker.stats.vit_dmg_pct / 100.0     # Paladino de espada: dano pela VIT (Stats.vit_sword_pct)

	# bloqueio: passivo (escudo) ou ativo (segurando RMB)
	var blocked := false
	var origin: Vector3 = attacker.position if from == null else from
	if (target.is_character() or target.kind == SimEntity.Kind.SUMMON) and in_guard_arc(target, origin):
		var reduction := 0.0
		if target.is_blocking and target.state != SimEntity.State.STUNNED:
			# bloqueio ativo: sempre bloqueia, redução = redução base + bônus de guarda
			blocked = true
			reduction = target.stats.block_reduction + Balance.GUARD_HOLD_REDUCTION_BONUS
			if target.stats.has_shield:
				reduction += 10.0
		elif target.stats.block_chance > 0.0 and rng.randf() * 100.0 < target.stats.block_chance:
			blocked = true
			reduction = target.stats.block_reduction
		if blocked:
			reduction = minf(reduction, 85.0)
			amount *= 1.0 - reduction / 100.0
			crit = false
	return {"amount": maxi(1, int(round(amount))), "crit": crit, "blocked": blocked}


## --- Notáveis de papel da teia (Balance.ROLE_NOTABLES) ---
## Dano a mais do tanque no monstro que o tem como alvo (Julgamento / Fúria do Urso). Multiplicador.
static func role_damage_mult(attacker: SimEntity, target: SimEntity) -> float:
	if attacker.stats.taunt_dmg_pct > 0.0 and target.kind == SimEntity.Kind.MONSTER and target.aggro_target == attacker.id:
		return 1.0 + attacker.stats.taunt_dmg_pct / 100.0
	return 1.0

## Barreira de Mana: parte do dano recebido sai da mana (até acabar). Devolve o dano que sobra para a vida.
static func role_mana_guard(target: SimEntity, amount: int) -> int:
	if amount <= 0 or target.stats.mana_guard <= 0.0 or target.mp <= 0.0:
		return amount
	var eff := 1.0 + target.stats.mana_guard_eff          # Barreira de Vidro (Gelo 50): 1 MP absorve 1 + eff
	var take := minf(target.mp, amount * target.stats.mana_guard / 100.0 / eff)
	target.mp -= take
	return amount - int(take * eff)

## Depois do dano aplicado (golpe direto): roubo no crítico e na beira da morte, lentidão do golpe físico,
## espinhos do escudo e o crítico do Contra-Ataque. `amount` = dano que entrou na vida.
static func role_on_hit(sim: WorldSim, attacker: SimEntity, target: SimEntity, amount: int, crit: bool, blocked: bool, kind: String) -> void:
	if attacker == target or kind.begins_with("dot") or amount <= 0:
		return
	if attacker.is_character() and attacker.is_alive():
		var leech := 0.0
		if crit and attacker.stats.crit_leech > 0.0:
			leech += attacker.stats.crit_leech
		if attacker.stats.low_leech > 0.0 and attacker.hp < attacker.stats.max_hp * Balance.LOW_LEECH_HP:
			leech += attacker.stats.low_leech
		if leech > 0.0:
			core_leech(attacker, amount * leech / 100.0)
		if kind == "physical" and attacker.stats.hit_slow > 0.0 and target.is_alive() and target.kind == SimEntity.Kind.MONSTER:
			target.put_debuff({"kind": "slow", "id": "hit_slow_%d" % attacker.id, "remaining": Balance.HIT_SLOW_TIME * target.stats.cc_mult(), "pct": attacker.stats.hit_slow})
	if blocked and target.is_character() and target.is_alive():
		if target.stats.guard_crit > 0.0:
			target.put_buff({"id": Balance.GUARD_CRIT_BUFF, "remaining": Balance.GUARD_CRIT_TIME, "crit": target.stats.guard_crit})
			target.recompute_stats()
		if target.stats.block_reflect > 0.0 and attacker.is_alive() and kind in ["physical", "magical"]:
			sim._deal_damage(target, attacker, maxi(1, int(amount * target.stats.block_reflect / 100.0)), false, false, "reflect")


## --- Notáveis de base da teia (Balance.CORE_NOTABLES) ---
## Dano a mais de quem bate: Fúria da Beira (quanto menor a vida do personagem) e Fúria dos Mortos (invocação ferida).
static func core_damage_mult(sim: WorldSim, attacker: SimEntity) -> float:
	if attacker.kind == SimEntity.Kind.SUMMON:
		var owner: SimEntity = sim.entities.get(attacker.owner_id)
		if owner != null and owner.stats != null and owner.stats.summon_frenzy > 0.0 and attacker.hp < attacker.stats.max_hp * Balance.SUMMON_FRENZY_HP:
			return 1.0 + owner.stats.summon_frenzy / 100.0
		return 1.0
	if attacker.is_character() and attacker.stats.low_hp_atk > 0.0:
		return 1.0 + attacker.stats.low_hp_atk / 100.0 * low_hp_frac(attacker)
	return 1.0

## Fração do bônus da Fúria da Beira: 0 com a vida cheia, 1 com a vida em LOW_HP_ATK_FLOOR ou menos (linear).
static func low_hp_frac(e: SimEntity) -> float:
	var hp_frac := e.hp / maxf(1.0, e.stats.max_hp)
	return clampf((1.0 - hp_frac) / (1.0 - Balance.LOW_HP_ATK_FLOOR), 0.0, 1.0)

## Firme na Queda: abaixo de LOW_DR_HP da vida, -low_dr% do dano recebido. Devolve o dano que fica.
static func core_low_dr(target: SimEntity, amount: int) -> int:
	if target.stats.low_dr > 0.0 and target.hp < target.stats.max_hp * Balance.LOW_DR_HP:
		return maxi(1, int(round(amount * (1.0 - target.stats.low_dr / 100.0))))
	return amount

## Escudo de Carne (a sua invocação mais perto leva parte do seu dano) e Escudo dos Irmãos (o aliado do grupo com o nó
## leva parte do dano de quem está perto dele). A parte desviada é aplicada como "intercept" (não desvia de novo).
## Devolve o dano que fica com `target`.
static func core_redirect(sim: WorldSim, attacker: SimEntity, target: SimEntity, amount: int) -> int:
	if amount <= 1:
		return amount
	var m: Dictionary = sim.maps.get(target.map_id, {})
	if target.stats.summon_guard > 0.0:
		var best: SimEntity = null
		var bd := Balance.SUMMON_GUARD_RANGE
		for o in m.get("entities", []):
			if o.kind == SimEntity.Kind.SUMMON and o.owner_id == target.id and o.is_alive() and o.hp > o.stats.max_hp * Balance.SUMMON_GUARD_STOP:
				var d: float = o.position.distance_to(target.position)
				if d <= bd:
					bd = d
					best = o
		if best != null:
			var part := int(round(amount * target.stats.summon_guard / 100.0))
			part = mini(part, maxi(0, int(floor(best.hp - best.stats.max_hp * Balance.SUMMON_GUARD_STOP))))     # nunca cai por proteger (o Servo Escudo ainda o acha)
			if part > 0:
				sim._deal_damage(attacker, best, part, false, false, "intercept")
				amount -= part
	if target.party_id >= 0 and amount > 1:
		var p: Dictionary = sim.parties.get(target.party_id, {})
		for id in p.get("members", []):
			var g: SimEntity = sim.entities.get(id)
			if g == null or g == target or not g.is_alive() or g.map_id != target.map_id or g.stats.ally_guard <= 0.0:
				continue
			if g.hp <= g.stats.max_hp * Balance.ALLY_GUARD_STOP or g.position.distance_to(target.position) > Balance.ALLY_GUARD_RANGE:
				continue
			var gp := int(round(amount * g.stats.ally_guard / 100.0))
			gp = mini(gp, maxi(0, int(floor(g.hp - g.stats.max_hp * Balance.ALLY_GUARD_STOP))))      # nunca cai por proteger
			if gp > 0:
				sim._deal_damage(attacker, g, gp, false, false, "intercept")
				amount -= gp
			break                                  # um protetor por golpe
	return amount

## Cura de roubo de vida em `e`; com Sangue em Ossos / Sangue que Sobra o que passa do máximo vira barreira
## (até leech_shield% da vida máxima, dura LEECH_SHIELD_TIME s).
static func core_leech(e: SimEntity, heal: float) -> void:
	if heal <= 0.0:
		return
	var over := e.hp + heal - e.stats.max_hp
	e.hp = minf(e.stats.max_hp, e.hp + heal)
	if over > 0.0 and e.stats.leech_shield > 0.0:
		var cap := e.stats.max_hp * e.stats.leech_shield / 100.0
		if e.shield_hp < cap:
			e.shield_hp = minf(cap, e.shield_hp + over)
			var left := Balance.LEECH_SHIELD_TIME
			for x in e.buffs:
				if x.get("id") == "shield":
					left = maxf(left, float(x.get("remaining", 0.0)))
			e.put_buff({"id": "shield", "remaining": left})

static func calc_heal(healer: SimEntity, power: float, rng: RandomNumberGenerator) -> int:
	var base := healer.stats.matk * power * healer.stats.heal_power
	var crit := rng.randf() * 100.0 < healer.stats.crit_mag
	return int(round(base * (1.0 + rng.randf_range(-0.08, 0.08)) * (healer.stats.crit_mult() if crit else 1.0)))


## Seleciona alvos de uma skill no mapa do caster. `entities` = todas as entidades do mapa.
## `from`/`reach`: faixa DIRECTION que parte de outro ponto com outro comprimento (o caminho de uma investida).
## Skill de área para o dano em área (Stats.aoe_pct, Maestria): dano (físico/mágico), não é o básico, e pega em volta
## de um ponto (SELF/GROUND com raio > 0) ou num leque (CONE). Alvo único (TARGET), tiro/faixa (DIRECTION) não contam.
static func is_area_skill(e: SimEntity, s: SkillDef) -> bool:
	if s == null or s.radius <= 0.0 or s == e.basic_skill or s.id.begins_with("basic_"):
		return false
	if s.kind != SkillDef.Kind.PHYSICAL and s.kind != SkillDef.Kind.MAGICAL:
		return false
	return s.target == SkillDef.Target.SELF or s.target == SkillDef.Target.GROUND or s.target == SkillDef.Target.CONE

static func select_targets(caster: SimEntity, skill: SkillDef, aim: Vector3, entities: Array, from: Variant = null, reach: float = -1.0) -> Array:
	var out: Array = []
	var friendly := skill.kind == SkillDef.Kind.HEAL or skill.kind == SkillDef.Kind.BUFF
	match skill.target:
		SkillDef.Target.SELF:
			if friendly:
				out.append(caster)
			# cura/buff em área ao redor do caster atinge o grupo por perto; dano, os inimigos em volta
			if skill.radius > 0.0:
				for e: SimEntity in entities:
					if e == caster or not _valid(caster, e, friendly):
						continue
					if e.position.distance_to(caster.position) <= skill.radius + (0.0 if friendly else e.radius):
						out.append(e)
		SkillDef.Target.DIRECTION:
			var dir := caster.forward()
			var start: Vector3 = caster.position if from == null else from
			var length: float = skill.range if reach < 0.0 else reach
			for e: SimEntity in entities:
				if not _valid(caster, e, friendly):
					continue
				var rel: Vector3 = e.position - start
				rel.y = 0.0
				var along: float = rel.dot(dir)
				if along < -e.radius or along > length + e.radius:
					continue
				var side := absf(rel.cross(dir).y)
				if side <= skill.radius + e.radius:
					out.append(e)
			out.sort_custom(func(a, b): return _lane_rank(a, start, dir) < _lane_rank(b, start, dir))
		SkillDef.Target.GROUND:
			var center := clamp_aim(caster, aim, skill.range)
			for e: SimEntity in entities:
				if not _valid(caster, e, friendly):
					continue
				if Vector2(e.position.x, e.position.z).distance_to(Vector2(center.x, center.z)) <= skill.radius + e.radius:
					out.append(e)
		SkillDef.Target.CONE:
			var dir := caster.forward()
			if skill.line_width > 0.0:          # estocada de lança: faixa reta que atravessa a fila, o mais perto primeiro
				var half := skill.line_width * 0.5
				for e: SimEntity in entities:
					if not _valid(caster, e, friendly):
						continue
					var rel: Vector3 = e.position - caster.position
					rel.y = 0.0
					var along: float = rel.dot(dir)
					if along < -e.radius or along > skill.radius + e.radius:
						continue
					if absf(rel.cross(dir).y) <= half + e.radius:
						out.append(e)
				out.sort_custom(func(a, b): return (a.position - caster.position).dot(dir) < (b.position - caster.position).dot(dir))
				if out.size() > skill.max_targets:
					out.resize(skill.max_targets)
				return out
			var half_angle := deg_to_rad(skill.cone_angle_deg * 0.5)
			for e: SimEntity in entities:
				if not _valid(caster, e, friendly):
					continue
				var rel: Vector3 = e.position - caster.position
				rel.y = 0.0
				var dist: float = rel.length()
				if dist > skill.radius + e.radius:
					continue
				if dist < 0.01 or absf(dir.angle_to(rel.normalized())) <= half_angle + (e.radius / maxf(dist, 0.5)):
					out.append(e)
		SkillDef.Target.TARGET:
			var best: SimEntity = null
			var best_d := 1.6
			for e: SimEntity in entities:
				if not _valid(caster, e, friendly):
					continue
				if e.position.distance_to(caster.position) > skill.range + e.radius:
					continue
				var d: float = Vector2(e.position.x, e.position.z).distance_to(Vector2(aim.x, aim.z)) - e.radius
				if d < best_d:
					best_d = d
					best = e
			if best == null and friendly:
				best = caster         # cura/buff sem aliado sob o cursor: em si mesmo
			if best:
				out.append(best)
				if skill.projectile_pierce and not friendly:      # tiro que atravessa (Tiro Fantasma): a fila atrás do alvo, até o alcance
					var dir2 := best.position - caster.position
					dir2.y = 0.0
					dir2 = dir2.normalized() if dir2.length() > 0.05 else caster.forward()
					var lane: Array = []
					for e: SimEntity in entities:
						if e == best or not _valid(caster, e, friendly):
							continue
						var rel: Vector3 = e.position - caster.position
						rel.y = 0.0
						var along: float = rel.dot(dir2)
						if along > 0.0 and along <= skill.range + e.radius and absf(rel.cross(dir2).y) <= Balance.PIERCE_SHOT_HALF + e.radius:
							lane.append(e)
					lane.sort_custom(func(a, b): return (a.position - caster.position).dot(dir2) < (b.position - caster.position).dot(dir2))
					out.append_array(lane)
				if skill.radius > 0.0:
					for e: SimEntity in entities:
						if e != best and _valid(caster, e, friendly) and e.position.distance_to(best.position) <= skill.radius + e.radius:
							out.append(e)
	if out.size() > skill.max_targets:
		out.resize(skill.max_targets)
	return out


static func _valid(caster: SimEntity, e: SimEntity, friendly: bool) -> bool:
	if e == null or not e.is_alive() or (e.kind == SimEntity.Kind.NPC and not e.guard):
		return false
	if friendly:
		return caster.is_friend(e)
	return caster.is_hostile_to(e)


static func clamp_aim(caster: SimEntity, aim: Vector3, range: float) -> Vector3:
	var rel := aim - caster.position
	rel.y = 0.0
	if rel.length() > range:
		rel = rel.normalized() * range
	return caster.position + rel


## Entidades hostis no raio (para ataque básico / IA)
static func nearest_hostile(from: SimEntity, entities: Array, max_dist: float) -> SimEntity:
	var best: SimEntity = null
	var best_d := max_dist
	var at := from.position
	for e: SimEntity in entities:
		# longe primeiro (o barato): a maioria do mapa cai aqui sem chamar is_hostile_to; folga de 0,1% mantém o resultado exato
		var reach: float = best_d + e.radius
		if e.position.distance_squared_to(at) > reach * reach * 1.001 + 0.0001:
			continue
		if e == from or not e.is_alive() or not from.is_hostile_to(e) or e.stealth_left > 0.0 or e.sky_left > 0.0 or e.arrive_left > 0.0:     # furtivo / no ar (Salto Dracônico) / chegando: ninguém acha
			continue
		var d: float = e.position.distance_to(at) - e.radius
		if d < best_d:
			best_d = d
			best = e
	return best
