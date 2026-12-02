class_name BotSwarm
extends RefCounted
## Bots no Ato IV (GDD ato4-enxame-50-55 §4.2 "Bots precisam" e §7.3; WP9). Funções puras chamadas pelo BotBrain:
## sair da biomassa antes de um golpe de chão vivo (`creep_all`, `on_creep` + `half` da Maré Viva), dividir-se nos lobos
## que canalizam o Uníssono, escudo de fase só com lacaio de `ward_of`, nó/sinapse/ferino na escolha de alvo e chão limpo
## para caçar. Sem estado próprio: quem guarda o ponto escolhido é o BotBrain.

static var enabled := true          # false = bots como antes do WP9 (boss_probe --no_swarm: A/B)

## Golpe de chão vivo pendente de inimigo que me pega onde estou ({} = nenhum): `creep_all` com a minha casa na
## biomassa (no raio dele) ou meia arena `on_creep` (Maré Viva: a metade liga no impacto, então vale mesmo limpa agora).
## O mais cedo vence. Círculo `on_creep` (Raiz Que Sobe) fica com o _danger_escape (sair do círculo já salva).
static func creep_threat(sim, m: Dictionary, e: SimEntity) -> Dictionary:
	var hz: Array = m.get("hazards", [])
	if hz.is_empty() or not enabled:
		return {}
	var best: Dictionary = {}
	var on := -1                                     # biomassa debaixo de mim (calculada só se precisar)
	for h in hz:
		if h.get("landed", false):
			continue
		var shape := str(h.get("shape", "circle"))
		if shape != "creep_all" and not (shape == "half" and h.get("on_creep", false)):
			continue
		var ow: SimEntity = sim.entities.get(h["owner"])
		if ow == null or not ow.is_hostile_to(e):
			continue
		if shape == "creep_all":
			var r := float(h["radius"])
			var c: Vector3 = h["pos"]
			if r > 0.0 and Vector2(e.position.x - c.x, e.position.z - c.z).length() > r + e.radius + Balance.BOT_CREEP_PAD:
				continue
			if on < 0:
				on = 1 if CreepSystem.creep_on(m, e.position) else 0
			if on == 0:
				continue
		elif not BossSignatures.inside(h, e.position, e.radius + Balance.BOT_CREEP_PAD):
			continue
		if best.is_empty() or float(h["at"]) < float(best["at"]):
			best = h
	return best

## O ponto `p` fica a salvo do golpe `h` no impacto? (`creep_all`: casa limpa ou fora do raio; `half`: fora da metade.)
static func safe_from(m: Dictionary, h: Dictionary, p: Vector3, pad: float) -> bool:
	if str(h.get("shape", "")) == "half":
		return not BossSignatures.inside(h, p, pad)
	var r := float(h["radius"])
	var c: Vector3 = h["pos"]
	if r > 0.0 and Vector2(p.x - c.x, p.z - c.z).length() > r + pad:
		return true
	return not CreepSystem.creep_on(m, p)

## Casa a salvo de `h` mais perto (centro da casa; INF = nenhuma a até BOT_CREEP_ESCAPE_R m). `anchor` (alvo da luta)
## puxa a escolha para perto dele (corpo a corpo não vai para o outro lado da sala). Casa sólida/água fica de fora pela
## máscara; com a grade sem casa a salvo (sala cheia), INF: luta onde está (o certo é quebrar os nós).
static func clean_spot(sim, m: Dictionary, e: SimEntity, h: Dictionary, anchor: Vector3, origin: Vector3 = Vector3.INF) -> Vector3:
	var o: Vector3 = e.position if origin == Vector3.INF else origin
	var c: Dictionary = m.get("creep", {})
	if c.is_empty():
		return Vector3.INF
	var cell: float = c["cell"]
	var w: int = c["w"]
	var hh: int = c["h"]
	var mask: PackedByteArray = c["mask"]
	var ox: float = c["ox"]
	var oz: float = c["oz"]
	var ix0 := floori((o.x - ox) / cell)
	var iz0 := floori((o.z - oz) / cell)
	var n := ceili(Balance.BOT_CREEP_ESCAPE_R / cell)
	var pad: float = e.radius + Balance.BOT_CREEP_PAD
	var best := Vector3.INF
	var best_s := INF
	var use_anchor := anchor != Vector3.INF
	for dz in range(-n, n + 1):
		var iz := iz0 + dz
		if iz < 0 or iz >= hh:
			continue
		for dx in range(-n, n + 1):
			var ix := ix0 + dx
			if ix < 0 or ix >= w or mask[iz * w + ix] == 0:
				continue
			var p := Vector3(ox + (float(ix) + 0.5) * cell, 0.0, oz + (float(iz) + 0.5) * cell)
			var d := Vector2(p.x - o.x, p.z - o.z).length()
			if d > Balance.BOT_CREEP_ESCAPE_R:
				continue
			var s := d + (Balance.BOT_CREEP_ANCHOR_W * Vector2(p.x - anchor.x, p.z - anchor.z).length() if use_anchor else 0.0)
			if s >= best_s or not safe_from(m, h, p, pad):
				continue
			best_s = s
			best = p
	return best

## Lobo do Uníssono (ou outro lacaio do mesmo `pool`) que cabe a `e`: o grupo se divide pela ordem dos personagens a
## até BOT_WARD_RANGE m do chefe (id crescente), um lobo por vez em rodízio. `pool` já em ordem de id. null = vazio.
static func split_pick(sim, m: Dictionary, e: SimEntity, boss: SimEntity, pool: Array) -> SimEntity:
	if pool.is_empty() or not enabled:
		return null
	if pool.size() == 1:
		return pool[0]
	var rank := 0
	var r2 := Balance.BOT_WARD_RANGE * Balance.BOT_WARD_RANGE
	for o: SimEntity in m.get("chars", m["entities"]):
		if o == e or not o.is_alive() or not o.is_character() or o.id > e.id or not boss.is_hostile_to(o):
			continue
		if o.position.distance_squared_to(boss.position) <= r2:
			rank += 1
	return pool[rank % pool.size()]

## Lobos canalizando do chefe `boss`, em ordem de id ([] = nenhum).
static func channel_lobes(sim, boss: SimEntity) -> Array:
	if boss == null or not enabled or not boss.sig.has("lobes"):
		return []
	var out: Array = BossSignatures.lobe_channels(sim, boss)
	out.sort_custom(func(a, b): return a.id < b.id)
	return out

## O lacaio `o` segura o escudo da fase do chefe? (ovo nunca; `ward_of` = só ids com esse prefixo.)
static func holds_ward(boss: SimEntity, o: SimEntity) -> bool:
	if not enabled:
		return true
	if o.monster_def == null or o.monster_def.egg:
		return false
	var pre := str(boss.sig.get("ward_of", ""))
	return pre == "" or o.monster_def.id.begins_with(pre)

## Peso de foco extra do Ato IV (0 = nenhum): nó da colmeia a até BOT_CREEP_NODE_R m (ou eu na biomassa) e sinapse.
static func focus_bonus(m: Dictionary, e: SimEntity, o: SimEntity) -> float:
	var d: MonsterDef = o.monster_def
	if not enabled:
		return 0.0
	if not d.creep_node.is_empty():
		if o.position.distance_squared_to(e.position) <= Balance.BOT_CREEP_NODE_R * Balance.BOT_CREEP_NODE_R or CreepSystem.creep_on(m, e.position):
			return Balance.BOT_FOCUS_AURA * Balance.BOT_CREEP_NODE_WEIGHT
		return 0.0
	if d.aura.begins_with("synapse"):
		return Balance.BOT_FOCUS_AURA * Balance.BOT_SYNAPSE_WEIGHT
	return 0.0

## Sinapse do bando (aura `synapse*`): o DPS de longe mira nela primeiro (§7.3).
static func is_synapse(o: SimEntity) -> bool:
	return o.monster_def != null and o.monster_def.aura.begins_with("synapse")

## Nó da colmeia que o chefe pôs na fase (Debulhadora 70%, Rainha 65%, Mãe-Ninho 40%): o mais perto a até BOT_CREEP_NODE_R m
## de `e` (null = nenhum). "Na fase certa": o nó só existe vivo como lacaio do chefe naquela fase (§4.1, §7.3).
static func boss_node(m: Dictionary, e: SimEntity, boss: SimEntity) -> SimEntity:
	if not enabled or boss == null or not m.has("creep"):
		return null
	var best: SimEntity = null
	var bd := Balance.BOT_CREEP_NODE_R * Balance.BOT_CREEP_NODE_R
	for o: SimEntity in m["entities"]:
		if o.boss_id != boss.id or o.kind != SimEntity.Kind.MONSTER:
			continue
		var d2: float = o.position.distance_squared_to(e.position)
		if d2 > bd or not o.is_alive() or o.monster_def.creep_node.is_empty():
			continue
		bd = d2
		best = o
	return best

## Monstro ferino (sinapse morta) longe demais para perseguir (> BOT_FERAL_CHASE_M m)?
static func feral_far(e: SimEntity, o: SimEntity) -> bool:
	if not enabled or o.debuffs.is_empty() or not _has(o.debuffs, "ferino"):
		return false
	return o.position.distance_squared_to(e.position) > Balance.BOT_FERAL_CHASE_M * Balance.BOT_FERAL_CHASE_M

static func _has(list: Array, id: String) -> bool:
	for b in list:
		if str(b.get("id", "")) == id:
			return true
	return false
