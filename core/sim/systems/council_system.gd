class_name CouncilSystem
extends RefCounted
## Conselho de chefes (R1 Coração da Fenda, M5, R-N1; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §5.4 "Conselho dos Anfitriões").
## Contrato (sem estado próprio além de m["council_hits"] e chaves em e.sig):
## - `MonsterDef.council = "<grupo>"`: os membros VIVOS do mesmo grupo no mesmo mapa dividem uma vida só. Todo dano/cura num deles vai
##   para o total (soma das vidas / soma dos máximos) e os três mostram o mesmo %; as fases de cada um disparam no mesmo limiar.
##   `sync` roda depois de cada golpe (WorldSim._deal_damage, antes da morte) e a cada tick de chefe (curas por fora do _heal).
## - Aggro em grupo: puxar um puxa os outros (`update`). Reset em grupo: um volta pelo leash/wipe = os outros resetam com vida cheia,
##   de volta em casa (`on_reset`, chamado do MobSystem.reset_boss).
## - Morrem juntos (`on_death`, do WorldSim._kill): o dano de todos é somado em cada um (crédito do abate) e os outros caem no mesmo
##   tick. XP/saque/1ª vitória contam uma vez: só o 1º da lista do RAID_LADDER tem XP/saque no catálogo e está nos chefes da ala;
##   os três entram em bosses_killed (portão da ala).
## - Heroica (`MonsterDef.council_link`, ligado por MapsCatalog.rift_boss_mods heroic_set): membro a até Balance.R1_COUNCIL_LINK_M
##   de outro ganha o buff `council_link` (corte Balance.R1_COUNCIL_LINK_WARD, `damage_in`); golpe em área que pega 2+ membros no
##   mesmo tick rende × Balance.R1_COUNCIL_AOE_SPLIT em cada (P3 b: o 1º golpe é devolvido em parte quando o 2º chega).
## - Eventos: Events.council_changed(group, "link" | "reset" | "down").
## Ex.: `CouncilSystem.members(sim, ceremony)` = [ceremony, dancer, maestro]; `CouncilSystem.pool_pct(sim, dancer)` = 0,66.

const LINK_BUFF := "council_link"

## Membros vivos do conselho de `e` no mapa dele (e incluso). Vazio = não é de conselho.
static func members(sim: WorldSim, e: SimEntity) -> Array:
	var out: Array = []
	if e == null or e.monster_def == null or e.monster_def.council.is_empty() or not sim.maps.has(e.map_id):
		return out
	var g := e.monster_def.council
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.council == g and o.is_alive() and not o.sig.has("council_dying"):
			out.append(o)
	return out

## % da vida do conselho (soma das vidas / soma dos máximos).
static func pool_pct(sim: WorldSim, e: SimEntity) -> float:
	var hp := 0.0
	var mx := 0.0
	for o: SimEntity in members(sim, e):
		hp += o.hp
		mx += o.stats.max_hp
	return hp / mx if mx > 0.0 else 0.0

## Iguala o % de todos pelo total (depois de um golpe ou cura em um). Devolve o % (<= 0 = o conselho caiu).
static func sync(sim: WorldSim, e: SimEntity) -> float:
	var ms := members(sim, e)
	if ms.size() <= 1:
		return e.hp / maxf(1.0, e.stats.max_hp)
	var hp := 0.0
	var mx := 0.0
	for o: SimEntity in ms:
		hp += o.hp
		mx += o.stats.max_hp
	var f := clampf(hp / maxf(1.0, mx), -1.0, 1.0)
	if f <= 0.0:
		return f
	for o: SimEntity in ms:
		o.hp = f * o.stats.max_hp
	return f

## Golpe num membro (WorldSim._deal_damage, depois de tirar a vida): divide pelo conselho; o total no zero mata todos (o alvo
## cai pelo caminho de sempre logo depois, os outros aqui).
static func after_hit(sim: WorldSim, target: SimEntity, attacker: SimEntity) -> void:
	var f := sync(sim, target)
	if f > 0.0:
		return
	_fall(sim, target, attacker)

## Corte do Laço e golpe em área dividido (Heroica). Devolve o dano que sobra.
static func damage_in(sim: WorldSim, attacker: SimEntity, target: SimEntity, amount: int, kind: String) -> int:
	if not target.monster_def.council_link or attacker == target:
		return amount
	if target.buff_stacks(LINK_BUFF) > 0:
		amount = maxi(1, int(round(amount * (1.0 - link_num(target.monster_def.council, 1)))))
	if kind.begins_with("dot"):
		return amount
	var m: Dictionary = sim.maps[target.map_id]
	var hits: Dictionary = m.get("council_hits", {})
	m["council_hits"] = hits
	var h: Dictionary = hits.get(attacker.id, {})
	if h.is_empty() or not is_equal_approx(float(h["t"]), sim.time):
		hits[attacker.id] = {"t": sim.time, "ids": [target.id], "first": target.id, "amount": amount}
		return amount
	var ids: Array = h["ids"]
	if ids.has(target.id):
		return amount
	ids.append(target.id)
	if ids.size() == 2:                             # o 1º do mesmo golpe em área volta em parte (a vida é uma só: vai para o total)
		var first: SimEntity = sim.entities.get(int(h["first"]))
		if first != null and first.is_alive():
			first.hp = minf(first.stats.max_hp, first.hp + float(h["amount"]) * (1.0 - link_num(target.monster_def.council, 2)))
	return maxi(1, int(round(amount * link_num(target.monster_def.council, 2))))

## Números do Laço do grupo `g` (M6 R3: Balance.COUNCIL_LINK_BY_GROUP; sem linha = os do R1): 0 = m, 1 = corte, 2 = golpe em área.
## Ex.: link_num("sworn", 1) = Balance.R3_SWORN_LINK_WARD.
static func link_num(g: String, i: int) -> float:
	var row: Array = Balance.COUNCIL_LINK_BY_GROUP.get(g, [])
	if row.size() > i:
		return float(row[i])
	if i == 0:
		return Balance.R1_COUNCIL_LINK_M
	return Balance.R1_COUNCIL_LINK_WARD if i == 1 else Balance.R1_COUNCIL_AOE_SPLIT

## Tick do membro (MobSystem.update_boss): aggro em grupo, sincroniza curas e (Heroica) o Laço.
static func update(sim: WorldSim, e: SimEntity, dt: float) -> void:
	if not e.is_alive() or not sim.maps.has(e.map_id):
		return
	var g := e.monster_def.council
	if e.aggro_target >= 0:
		for o: SimEntity in sim.maps[e.map_id]["entities"]:
			if o != e and o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.council == g and o.is_alive() and o.aggro_target < 0:
				o.aggro_target = e.aggro_target
				o.aggro_timer = Balance.AGGRO_LOSE_TIME
				o.combat_timer = Balance.AGGRO_LOSE_TIME
	sync(sim, e)
	if not e.monster_def.council_link:
		return
	var t := float(e.sig.get("council_t", 0.0)) - dt
	if t > 0.0:
		e.sig["council_t"] = t
		return
	e.sig["council_t"] = Balance.R1_COUNCIL_CHECK_S
	var r2 := link_num(g, 0) * link_num(g, 0)
	var near := -1
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o != e and o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.council == g and o.is_alive() \
				and o.position.distance_squared_to(e.position) <= r2:
			near = o.id
			break
	var had := e.buff_stacks(LINK_BUFF) > 0
	if near >= 0:
		e.put_buff({"id": LINK_BUFF, "stacks": 1, "remaining": Balance.R1_COUNCIL_CHECK_S + 0.3, "link": near})
		if not had:
			Events.post(&"council_changed", g, "link")
	elif had:
		e.drop_buff(LINK_BUFF)
		Events.post(&"council_changed", g, "link")

## Um membro resetou (MobSystem.reset_boss): os outros voltam para casa com vida cheia e fases zeradas.
static func on_reset(sim: WorldSim, e: SimEntity) -> void:
	e.aggro_target = -1
	e.drop_buff(LINK_BUFF)
	var any := false
	for o: SimEntity in members(sim, e):
		if o == e:
			continue
		if o.phase > 0 or o.hp < o.stats.max_hp - 0.5 or o.aggro_target >= 0 or o.fight_time > 0.0:
			o.aggro_target = -1
			o.position = o.home_position
			MobSystem.reset_boss(sim, o)
			any = true
	if any:
		Events.post(&"council_changed", e.monster_def.council, "reset")

## Um membro morreu por outro caminho (execução, _kill direto): os outros caem junto.
static func on_death(sim: WorldSim, e: SimEntity, killer: SimEntity) -> void:
	if e.sig.has("council_dying"):
		return
	_fall(sim, e, killer)

## O conselho cai: crédito somado em todos, os outros morrem antes do `e` (que cai pelo caminho de quem chamou).
static func _fall(sim: WorldSim, e: SimEntity, killer: SimEntity) -> void:
	e.sig["council_dying"] = true
	var ms := members(sim, e)
	var dmg := e.damage_by.duplicate()
	var thr := e.threat.duplicate()
	for o: SimEntity in ms:
		for k in o.damage_by:
			dmg[k] = float(dmg.get(k, 0.0)) + float(o.damage_by[k])
		for k in o.threat:
			thr[k] = float(thr.get(k, 0.0)) + float(o.threat[k])
	e.damage_by = dmg.duplicate()
	e.threat = thr.duplicate()
	e.hp = minf(e.hp, 0.0)
	for o: SimEntity in ms:
		o.sig["council_dying"] = true
		o.damage_by = dmg.duplicate()
		o.threat = thr.duplicate()
		o.hp = 0.0
		sim._kill(o, killer if killer != null else o)
	Events.post(&"council_changed", e.monster_def.council, "down")
