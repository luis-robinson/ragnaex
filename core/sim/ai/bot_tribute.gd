class_name BotTribute
extends RefCounted
## Bots no Ato V (GDD ato5-tributo-55-60 §7.3 e §4.1; WP9). Funções puras chamadas pelo BotBrain, sem estado próprio:
## altar na escolha de alvo (e o bot à toa vai até ele com o medidor alto), não puxar um 2º bando com o medidor alto,
## vida para recuar maior no 75, Bandeira Faminta (lacaio perto do alimentador: quem ele persegue o leva para longe, os
## outros não o terminam ali), Caçada (ninguém a mais de ACT5_HUNT_GAP m do aliado mais perto), Desafio (o desafiado
## duela; os outros não entram no anel) e Glória Sem Fim (o alvo do Campeão o leva para longe dos Braseiros; os ecos só
## morrem com ele longe). Leitura do Tributo por m["tribute"] (o mesmo dicionário de Sim.tribute_of, sem alocar).

static var enabled := true          # false = bots como antes do WP9 do Ato V (boss_probe/sim_probe --no_tribute_ai: A/B)

const EMPTY := {}
static var _hunt_cache: Dictionary = {}    # MonsterDef.id -> tem a Caçada (skill com `hunt`)?

## Faixa do medidor do mapa (-1 = mapa sem Tributo ou regras desligadas).
static func band(m: Dictionary) -> int:
	if not enabled:
		return -1
	var st: Dictionary = m.get("tribute", EMPTY)
	return -1 if st.is_empty() else int(st["band"])

## Altar do Tributo que o bot quebra (o altar-mãe é o chefe de campo: fica fora, nunca troca chefe por altar).
static func is_altar(o: SimEntity) -> bool:
	return o.monster_def != null and not o.monster_def.tribute_altar.is_empty() and not o.monster_def.is_boss

## Raio em que o altar entra na escolha (BOT_TRIBUTE_ALTAR_R; com o medidor >= 50, BOT_TRIBUTE_ALTAR_R_HIGH).
static func altar_r(b: int) -> float:
	return Balance.BOT_TRIBUTE_ALTAR_R_HIGH if b >= 2 else Balance.BOT_TRIBUTE_ALTAR_R

## Nota de escolha (_pick_monster; menor = melhor) do altar a `d` m: ÷ BOT_TRIBUTE_ALTAR_WEIGHT. -1 = não é altar no raio.
static func altar_score(b: int, o: SimEntity, d: float, score: float) -> float:
	if b < 0 or d > altar_r(b) or not is_altar(o):
		return -1.0
	return score / Balance.BOT_TRIBUTE_ALTAR_WEIGHT

## Medidor >= 50 e eu em luta: não escolhe monstro calmo (não puxa um 2º bando). Altar não briga: vale.
static func skip_calm(b: int, e: SimEntity, o: SimEntity) -> bool:
	return b >= 2 and e.combat_timer > 0.0 and o.aggro_target < 0 and not is_altar(o)

## Altar vivo mais perto de `p` a até `r` m (INF = nenhum). Lê a lista do medidor (≤ 6 altares).
static func nearest_altar(m: Dictionary, p: Vector3, r: float) -> Vector3:
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty() or int(st["alive_altars"]) <= 0:
		return Vector3.INF
	var best := Vector3.INF
	var bd := r * r
	var altars: Dictionary = st["altars"]
	for key in altars:
		var rec: Dictionary = altars[key]
		if not bool(rec["alive"]) or bool(rec["mother"]):
			continue
		var q: Vector3 = rec["pos"]
		var d2 := Vector2(q.x - p.x, q.z - p.z).length_squared()
		if d2 <= bd:
			bd = d2
			best = q
	return best

## Ponto de caça escolhido (`p`): com o medidor >= 50, altar vivo a até BOT_TRIBUTE_AREA_R m dele vem antes (quebra e depois caça).
static func hunt_spot(m: Dictionary, p: Vector3) -> Vector3:
	if band(m) < 2:
		return p
	var a := nearest_altar(m, p, Balance.BOT_TRIBUTE_AREA_R)
	return p if a == Vector3.INF else a

## Fração de vida a mais para beber poção/recuar: medidor >= 75 (morrer custa +5 a +10) ou Colheita do Arauto viva no mapa
## (toda morte a 30 m dele o cura).
static func safe_bonus(sim, m: Dictionary) -> float:
	var b := band(m)
	if b < 0:
		return 0.0
	if b >= 3:
		return Balance.BOT_TRIBUTE_SAFE_PCT / 100.0
	for id in m["tribute"]["feeders"]:
		var f: SimEntity = sim.entities.get(id)
		if f != null and f.is_alive() and bool((Balance.TRIBUTE_FEED[f.monster_def.id] as Dictionary).get("reap", false)):
			return Balance.BOT_TRIBUTE_SAFE_PCT / 100.0
	return 0.0

## Peso de foco do altar (_focus) para quem está em grupo com um tanque segurando o bando. 0 = não é altar no raio.
static func altar_focus(m: Dictionary, e: SimEntity, o: SimEntity) -> float:
	var b := band(m)
	if b < 0 or not is_altar(o) or o.position.distance_squared_to(e.position) > altar_r(b) * altar_r(b):
		return 0.0
	return Balance.BOT_FOCUS_RALLY * Balance.BOT_TRIBUTE_ALTAR_WEIGHT

## Bandeira Faminta: chefe alimentador (não a Colheita do Arauto, que pega tudo a 30 m) em cujo círculo (+ BOT_TRIBUTE_FEED_PAD)
## o lacaio `o` morreria agora. null = nenhum.
static func feeder_of(sim, m: Dictionary, o: SimEntity) -> SimEntity:
	if not enabled or o.monster_def == null or o.kind != SimEntity.Kind.MONSTER:
		return null
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty() or (st["feeders"] as Array).is_empty() or TributeSystem.role_of(o) != "lacaio":
		return null
	for id in st["feeders"]:
		var f: SimEntity = sim.entities.get(id)
		if f == null or not f.is_alive() or f == o or bool((Balance.TRIBUTE_FEED[f.monster_def.id] as Dictionary).get("reap", false)):
			continue
		var r: float = float(f.sig.get("feed_r", Balance.TRIBUTE_FEED_RADIUS)) + Balance.BOT_TRIBUTE_FEED_PAD
		if f.position.distance_squared_to(o.position) <= r * r:
			return f
	return null

## Peso do lacaio na escolha de foco: × BOT_TRIBUTE_FEED_WEIGHT dentro da Bandeira (bate nos de longe primeiro).
static func feed_mult(sim, m: Dictionary, o: SimEntity) -> float:
	return Balance.BOT_TRIBUTE_FEED_WEIGHT if feeder_of(sim, m, o) != null else 1.0

## Lacaio que me persegue dentro da Bandeira de um alimentador que NÃO me tem por alvo: ponto para levá-lo para fora
## (na direção alimentador -> eu, a BOT_TRIBUTE_FEED_KITE m além do círculo). INF = nada a fazer.
static func feed_kite(sim, m: Dictionary, e: SimEntity) -> Vector3:
	if not enabled:
		return Vector3.INF
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty() or (st["feeders"] as Array).is_empty():
		return Vector3.INF
	for id in st["feeders"]:
		var f: SimEntity = sim.entities.get(id)
		if f == null or not f.is_alive() or f.aggro_target == e.id or f.map_id != e.map_id or bool((Balance.TRIBUTE_FEED[f.monster_def.id] as Dictionary).get("reap", false)):
			continue
		var r: float = float(f.sig.get("feed_r", Balance.TRIBUTE_FEED_RADIUS)) + Balance.BOT_TRIBUTE_FEED_PAD
		var near := Balance.BOT_WARD_RANGE * Balance.BOT_WARD_RANGE
		if f.position.distance_squared_to(e.position) > near:
			continue
		for o: SimEntity in m["entities"]:
			if o.aggro_target != e.id or o.boss_id != f.id or o.kind != SimEntity.Kind.MONSTER or not o.is_alive():
				continue
			if f.position.distance_squared_to(o.position) > r * r:
				continue
			var away := Vector3(e.position.x - f.position.x, 0.0, e.position.z - f.position.z)
			var dir := away.normalized() if away.length() > 0.05 else Vector3.RIGHT
			return f.position + dir * (r + Balance.BOT_TRIBUTE_FEED_KITE)
	return Vector3.INF

## O chefe tem a Caçada (skill com `hunt`)? Cache por MonsterDef.
static func has_hunt(boss: SimEntity) -> bool:
	if boss == null or boss.monster_def == null:
		return false
	var d := boss.monster_def
	if not _hunt_cache.has(d.id):
		var yes := false
		var ids: Array = d.skill_ids.duplicate()
		for ph in d.phases:
			ids.append_array(ph.get("skills", []))
		for sid in ids:
			var s: SkillDef = GameData.skills.get(sid)
			if s and s.effects.has("hunt"):
				yes = true
		_hunt_cache[d.id] = yes
	return bool(_hunt_cache[d.id])

## Caçada: aliado (personagem na luta do chefe) mais perto está a mais de ACT5_HUNT_GAP − BOT_TRIBUTE_HUNT_MARGIN m ->
## ponto para chegar junto dele (só até dentro da folga). INF = já junto, sozinho (sempre leva: nada a fazer) ou sem Caçada.
static func hunt_regroup(sim, m: Dictionary, e: SimEntity, boss: SimEntity) -> Vector3:
	if not enabled or not has_hunt(boss):
		return Vector3.INF
	var keep := Balance.ACT5_HUNT_GAP - Balance.BOT_TRIBUTE_HUNT_MARGIN
	var fight2 := Balance.BOT_WARD_RANGE * Balance.BOT_WARD_RANGE
	var best: SimEntity = null
	var bd := INF
	for o: SimEntity in m.get("chars", m["entities"]):
		if o == e or not o.is_character() or not o.is_alive() or not boss.is_hostile_to(o):
			continue
		if o.position.distance_squared_to(boss.position) > fight2:
			continue
		var d2 := o.position.distance_squared_to(e.position)
		if d2 < bd:
			bd = d2
			best = o
	if best == null or bd <= keep * keep:
		return Vector3.INF
	var to := Vector3(e.position.x - best.position.x, 0.0, e.position.z - best.position.z)
	return best.position + to.normalized() * (keep - Balance.BOT_TRIBUTE_HUNT_MARGIN)

## Desafio do Lanista ativo no mapa em que `e` NÃO é o desafiado ({} = nenhum): o anel (hazard `duel`).
static func duel_ring(m: Dictionary, e: SimEntity) -> Dictionary:
	if not enabled:
		return EMPTY
	for h in m.get("hazards", EMPTY_A):
		if h.get("duel", false) and int(h.get("exempt", -1)) != e.id:
			return h
	return EMPTY

const EMPTY_A: Array = []

## Não entrar no anel do Desafio (passada final do comando): dentro sai pelo lado mais perto; fora, o passo que entraria
## vira tangente (contorna) ou para. true = mexeu no comando.
static func ring_guard(m: Dictionary, e: SimEntity, cmd: InputCommand) -> bool:
	var h := duel_ring(m, e)
	if h.is_empty():
		return false
	var c: Vector3 = h["pos"]
	var keep: float = float(h["radius"]) + e.radius + Balance.BOT_TRIBUTE_RING_PAD
	var off := Vector2(e.position.x - c.x, e.position.z - c.z)
	if off.length() < keep - Balance.BOT_TRIBUTE_RING_PAD:
		cmd.move = off.normalized() if off.length() > 0.05 else Vector2.RIGHT
		cmd.dash = false
		return true
	if cmd.move == Vector2.ZERO:
		return false
	var nxt := off + cmd.move.normalized() * Balance.BOT_TRIBUTE_RING_STEP
	if nxt.length() >= keep:
		return false
	var tan := Vector2(-off.y, off.x).normalized()
	if tan.dot(cmd.move) < 0.0:
		tan = -tan
	cmd.move = tan if tan.dot(cmd.move) > 0.2 else Vector2.ZERO
	cmd.dash = false
	return true

## Glória Sem Fim (Campeão com medidor de arena e Braseiros): o eco `o` está perto demais do Campeão para morrer agora
## (alimentaria: +15)? Usa o raio do medidor + BOT_TRIBUTE_FEED_PAD.
static func echo_feeds(boss: SimEntity, o: SimEntity) -> bool:
	if not enabled:
		return false
	var r := Balance.TRIBUTE_FEED_RADIUS + Balance.BOT_TRIBUTE_FEED_PAD
	return boss.position.distance_squared_to(o.position) <= r * r

## Sou o alvo do Campeão (medidor > 0) e há eco vivo dele a menos de TRIBUTE_FEED_RADIUS + BOT_TRIBUTE_BRAZIER_CLEAR m:
## ponto para levá-lo para longe dos ecos (o eco no Braseiro só tira Tributo com ele a mais de 8 m). INF = nada a fazer.
static func glory_drag(sim, e: SimEntity, boss: SimEntity) -> Vector3:
	if not enabled or boss == null or boss.aggro_target != e.id or boss.tribute_arena <= 0.0 or not boss.monster_def.tribute_arena.has("braziers"):
		return Vector3.INF
	var m: Dictionary = sim.maps[e.map_id]
	var r := Balance.TRIBUTE_FEED_RADIUS + Balance.BOT_TRIBUTE_BRAZIER_CLEAR
	var push := Vector3.ZERO
	for o: SimEntity in m["entities"]:
		if o.boss_id != boss.id or o.kind != SimEntity.Kind.MONSTER:
			continue
		var v := Vector3(boss.position.x - o.position.x, 0.0, boss.position.z - o.position.z)
		if v.length() >= r or not o.is_alive():
			continue
		push += (v.normalized() if v.length() > 0.05 else Vector3.RIGHT) * (r - v.length())
	if push == Vector3.ZERO:
		return Vector3.INF
	var to := e.position + push.normalized() * Balance.BOT_TRIBUTE_DRAG_STEP
	return to if MapGeometry.is_walkable(sim, to, m["def"], e.radius) else Vector3.INF

