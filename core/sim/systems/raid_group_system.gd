class_name RaidGroupSystem
extends RefCounted
## Grupo de raide de 10 (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §5.3, AC7; pacote M4; decisão do usuário 2026-12-09:
## sistema próprio, o PartySystem não muda). Liga DOIS grupos de 5 (o do jogador + um 2º grupo de bots) num grupo de raide que só
## existe DENTRO da instância da raide Heroica (RaidLadderSystem); ao sair/fechar, os dois grupos de 5 voltam como estavam.
## Contrato (sim; a UI só lê):
## - Estado: `sim.raid_group` ({} = nenhum; fora do save) = {key, map, leader (id do jogador), a (party id do jogador ou -1),
##   b (party id do 2º grupo), members: [ids], loot_next}. `sim.raid_last_b` = o último 2º grupo (reusado se ainda estiver inteiro).
##   Por entidade: `SimEntity.raid_key` (= key; -1 fora) nos 10 e nas invocações deles; `group_key()` devolve a key: aliado
##   (is_friend), dono do abate (top_damager) e contagem do chefe (MobSystem.crowd_of) veem os 10.
## - 2º grupo (`pick_second`): 1 tanque, 1 cura, 3 dano (papel = BotLeaderSystem.group_role). Ordem: membros da guilda do jogador
##   (GuildSystem.is_mate), resto do elenco (RosterSystem), bots da faixa (nível a até Balance.RAID60_LEVEL_GAP do jogador, sem grupo
##   ou num grupo só de bots); faltando, nasce um bot da faixa com a build do papel (a raide sempre enche).
## - Regras que veem os 10 (ganchos mínimos): PartySystem.kill_sharers/LootSystem.next_looter (`mates`, `next_looter`),
##   MobSystem.crowd_of (teto `crowd_cap` = RAID_HEROIC_SIZE; BOSS_CROWD_MULT até o índice 10), InstanceSystem.admits/expel,
##   BotBrain: líder = o jogador para os 10 (`leader_of`), cura = o próprio grupo primeiro e depois o outro, tanque não provoca o
##   que o outro tanque segura (`is_other_tank`); sem troca de tanque (M5).
## - Eventos: Events.raid_changed(state) = "linked" | "unlinked" (+ "boss_down" | "won" | "reset" | "open" | "closed" da RaidLadderSystem).
##   Chat: canal "raid" (`say`; /r na UI).
## API (Sim.*): raid_members() -> Array[SimEntity] (os 10; vazio fora); raid_info() -> {active, map, leader, parties: [{id, leader,
##   main (true = grupo do jogador), members: [{id, name, class, build, role, level, hp, max_hp, mp, max_mp, alive, player}]}]};
##   raid_say(text). Porta/progresso: ver RaidLadderSystem (contrato também em production/session-state/m4-contract.md).
## Ex.: `RaidGroupSystem.link(sim, sim.player, "rift_heart")`; `RaidGroupSystem.same_group(sim, a, b)`; `RaidGroupSystem.unlink(sim)`.

## Base das keys (fora das ids de grupo, que começam em 1).
const KEY_BASE := 1 << 30

## Há grupo de raide ligado agora.
static func active(sim: WorldSim) -> bool:
	return not sim.raid_group.is_empty()

## Os membros do grupo de raide (vivos ou não), na ordem: grupo do jogador, depois o 2º. Vazio sem raide.
static func members(sim: WorldSim) -> Array:
	var out: Array = []
	for id in sim.raid_group.get("members", []):
		var o: SimEntity = sim.entities.get(int(id))
		if o != null:
			out.append(o)
	return out

## `a` e `b` lutam juntos: mesmo grupo, ou o mesmo grupo de raide.
static func same_group(sim: WorldSim, a: SimEntity, b: SimEntity) -> bool:
	if a == null or b == null:
		return false
	return PartySystem.same_party(sim, a, b) or (a.raid_key >= 0 and a.raid_key == b.raid_key)

## Companheiros de `e` (ele incluso): fora da raide = PartySystem.party_members; dentro = o próprio grupo primeiro e depois o outro.
static func mates(sim: WorldSim, e: SimEntity) -> Array:
	var own := PartySystem.party_members(sim, e)
	if e == null or e.raid_key < 0 or not active(sim):
		return own
	var out: Array = own.duplicate()
	for o: SimEntity in members(sim):
		if not out.has(o):
			out.append(o)
	return out

## Líder que `e` segue: dentro da raide, o jogador (líder dos 10); fora, o líder do grupo.
static func leader_of(sim: WorldSim, e: SimEntity) -> SimEntity:
	if e != null and e.raid_key >= 0 and active(sim):
		var l: SimEntity = sim.entities.get(int(sim.raid_group["leader"]))
		if l != null:
			return l
	return PartySystem.party_leader(sim, e)

## Teto da contagem do chefe (MobSystem.crowd_of): RAID_HEROIC_SIZE no mapa do grupo de raide, PARTY_MAX no resto.
static func crowd_cap(sim: WorldSim, boss: SimEntity) -> int:
	if active(sim) and boss != null and str(sim.raid_group["map"]) == boss.map_id:
		return Balance.RAID_HEROIC_SIZE
	return Balance.PARTY_MAX

## `target_id` é OUTRO tanque do grupo de raide de `e` (tanque não toma o que o outro segura; sem troca de tanque no M4).
static func is_other_tank(sim: WorldSim, e: SimEntity, target_id: int) -> bool:
	if e == null or e.raid_key < 0 or target_id == e.id or target_id < 0:
		return false
	var o: SimEntity = sim.entities.get(target_id)
	return o != null and o.raid_key == e.raid_key and o.is_alive() and BotLeaderSystem.group_role(sim.role_of(o)) == "tank"

## Liga o grupo de raide no mapa `map_id` para `p` (o jogador): o grupo dele (ou só ele) + o 2º grupo (`pick_second`).
## Devolve os membros. Quem chama leva o 2º grupo à entrada.
static func link(sim: WorldSim, p: SimEntity, map_id: String) -> Array:
	if active(sim):
		unlink(sim)
	var own: Array = PartySystem.party_members(sim, p)
	var second := pick_second(sim, p)
	var b_id := _form_party(sim, second)
	var key := KEY_BASE + maxi(1, p.party_id if p.party_id >= 0 else p.id)
	var ids: Array = []
	for o: SimEntity in own + second:
		if not ids.has(o.id):
			ids.append(o.id)
	sim.raid_group = {"key": key, "map": map_id, "leader": p.id, "a": p.party_id, "b": b_id, "members": ids, "loot_next": 0}
	sim.raid_last_b = b_id
	for id in ids:
		_set_key(sim, sim.entities[id], key)
	Events.post(&"chat_message", "Raide", "Grupo de raide formado: %d aventureiros." % ids.size(), "raid")
	Events.post(&"raid_changed", "linked")
	return members(sim)

## Desfaz o grupo de raide: os dois grupos de 5 continuam como estão (cada um com o seu líder).
static func unlink(sim: WorldSim) -> void:
	if not active(sim):
		return
	var key := int(sim.raid_group["key"])
	for o: SimEntity in sim.entities.values():
		if o.raid_key == key:
			o.raid_key = -1
	sim.raid_group = {}
	Events.post(&"raid_changed", "unlinked")

## Invocação nova de um membro herda a key (WorldSim._spawn_summon / ShadowSystem).
static func _set_key(sim: WorldSim, e: SimEntity, key: int) -> void:
	e.raid_key = key
	for o: SimEntity in sim.entities.values():
		if o.kind == SimEntity.Kind.SUMMON and o.owner_id == e.id:
			o.raid_key = key

# ---------------------------------------------------------------------------
# 2º GRUPO (o bot líder monta: elenco/guilda primeiro, depois a faixa)

## Os 5 do 2º grupo (1 tanque, 1 cura, 3 dano) para `p`. Reusa o último 2º grupo se ainda tem os 5 vivos fora do grupo do jogador.
static func pick_second(sim: WorldSim, p: SimEntity) -> Array:
	var last: Dictionary = sim.parties.get(sim.raid_last_b, {})
	if not last.is_empty() and (last["members"] as Array).size() == Balance.PARTY_MAX:
		var ok := true
		var out: Array = []
		for id in last["members"]:
			var o: SimEntity = sim.entities.get(int(id))
			ok = ok and o != null and o.kind == SimEntity.Kind.BOT and o.gvg_side == "" and not PartySystem.same_party(sim, o, p) \
				and not sim.party_members(p).any(func(q): return q.name == o.name)
			out.append(o)
		if ok:
			for o: SimEntity in out:
				_revive(o)
			return out
	var need := {"tank": 1, "healer": 1, "dps": Balance.PARTY_MAX - 2}
	var picked: Array = []
	var names := {}                       # nomes já na raide: o 2º grupo nunca repete (há bots com o mesmo nome no mundo)
	for o: SimEntity in sim.party_members(p):
		names[o.name] = true
	names[p.name] = true
	for o: SimEntity in candidates(sim, p):
		var r := BotLeaderSystem.group_role(sim.role_of(o))
		if int(need[r]) > 0 and not names.has(o.name):
			names[o.name] = true
			need[r] = int(need[r]) - 1
			picked.append(o)
	for r in ["tank", "healer", "dps"]:
		for k in int(need[r]):
			var b := _spawn_band_bot(sim, p, r, picked)
			if b != null:
				picked.append(b)
	for o: SimEntity in picked:
		if o.party_id >= 0:
			PartySystem.party_leave(sim, o)         # grupo só de bots: larga para entrar na raide
		_revive(o)
	return picked

## Bots que podem entrar no 2º grupo, na ordem de preferência: guilda do jogador, elenco, faixa (nível mais perto primeiro).
## Fora: o grupo do jogador, Guerra de Guildas, bot com convite pendente, grupo em que está o jogador.
static func candidates(sim: WorldSim, p: SimEntity) -> Array:
	var rows: Array = []
	for o: SimEntity in sim.entities.values():
		if o.kind != SimEntity.Kind.BOT or o.gvg_side != "" or PartySystem.same_party(sim, o, p) or sim.invites.has(o.id):
			continue
		if absi(o.level - p.level) > Balance.RAID60_LEVEL_GAP or o.class_def == null:
			continue
		var tier := 2
		if GuildSystem.is_mate(sim, o):
			tier = 0
		elif sim.roster_on and o.roster_id >= 0 and not RosterSystem.is_rival(sim, o):
			tier = 1
		rows.append([tier * 1000 + absi(o.level - p.level) * 10, o.id, o])
	rows.sort_custom(func(a, b): return int(a[0]) < int(b[0]) or (int(a[0]) == int(b[0]) and int(a[1]) < int(b[1])))
	return rows.map(func(r): return r[2])

## Bot novo da faixa com uma build do papel `role` (sorteio do rng da sim), no nível do jogador, ao lado dele.
static func _spawn_band_bot(sim: WorldSim, p: SimEntity, role: String, taken: Array) -> SimEntity:
	var opts: Array = []
	for cls: ClassDef in GameData.class_list():
		for bd in cls.builds:
			if BotLeaderSystem.group_role(str(bd.get("role", "dps"))) == role:
				opts.append([cls, str(bd["id"])])
	if opts.is_empty():
		return null
	var pick: Array = opts[sim.rng.randi() % opts.size()]
	var cls: ClassDef = pick[0]
	var nm := _free_name(sim, taken)
	var b := sim.spawn_bot(cls, nm, p.map_id, sim.random_walkable(sim.map_def(p.map_id), p.position, 3.0), p.level)
	if b.build_id != str(pick[1]):
		b.build_id = str(pick[1])
		sim._gear_bot(b)
		sim._skill_bot(b)
	b.heal_full()
	return b

static func _free_name(sim: WorldSim, taken: Array) -> String:
	var used := {}
	for o: SimEntity in sim.entities.values():
		if o.is_character():
			used[o.name] = true
	for o: SimEntity in taken:
		used[o.name] = true
	var pool: Array = BotsCatalog.NAMES
	var start := sim.rng.randi() % pool.size()
	for i in pool.size():
		var nm: String = pool[(start + i) % pool.size()]
		if not used.has(nm):
			return nm
	var k := 2
	while used.has("%s%d" % [pool[start], k]):
		k += 1
	return "%s%d" % [pool[start], k]

static func _revive(o: SimEntity) -> void:
	if not o.is_alive():
		o.heal_full()
		o.set_state(SimEntity.State.IDLE)

## Grupo novo com os escolhidos (sem convite: a raide abre na hora). Líder = o tanque. Devolve o id (-1 = vazio).
static func _form_party(sim: WorldSim, picked: Array) -> int:
	if picked.is_empty():
		return -1
	var first: SimEntity = picked[0]
	if first.party_id >= 0 and PartySystem.party_members(sim, first).size() == picked.size() \
			and picked.all(func(o): return o.party_id == first.party_id):
		return first.party_id                       # o último 2º grupo, inteiro
	var lead: SimEntity = first
	for o: SimEntity in picked:
		if BotLeaderSystem.group_role(sim.role_of(o)) == "tank":
			lead = o
			break
	var pd := {"id": sim._next_party_id, "leader": lead.id, "members": []}
	sim._next_party_id += 1
	sim.parties[pd["id"]] = pd
	for o: SimEntity in picked:
		if o.party_id >= 0:
			PartySystem.party_leave(sim, o)
		(pd["members"] as Array).append(o.id)
		PartySystem.set_party(sim, o, int(pd["id"]))
	Events.post(&"party_changed", pd["id"])
	return int(pd["id"])

# ---------------------------------------------------------------------------
# SAQUE, CHAT, JANELA

## Saque gira entre os 10 que dividiram o abate (LootSystem.next_looter dentro da raide).
static func next_looter(sim: WorldSim, credit: SimEntity, sharers: Array) -> SimEntity:
	if sharers.size() < 2:
		return credit
	var i := int(sim.raid_group.get("loot_next", 0))
	sim.raid_group["loot_next"] = i + 1
	var order: Array = members(sim).filter(func(o): return o in sharers)
	if order.is_empty():
		return credit
	return order[i % order.size()]

## O jogador fala no canal da raide (/r).
static func say(sim: WorldSim, text: String) -> bool:
	if not active(sim) or sim.player == null or sim.player.raid_key < 0 or text.strip_edges() == "":
		return false
	Events.post(&"chat_message", sim.player.name, text.strip_edges(), "raid")
	return true

## Quadros da raide (UI): os dois grupos com os membros (contrato no topo).
static func info(sim: WorldSim) -> Dictionary:
	if not active(sim):
		return {"active": false, "map": "", "leader": -1, "parties": []}
	var rows: Array = []
	var a := int(sim.raid_group["a"])
	var b := int(sim.raid_group["b"])
	var groups: Array = [[a, true], [b, false]]
	for g in groups:
		var pid := int(g[0])
		var ms: Array = []
		var lead := -1
		if pid >= 0 and sim.parties.has(pid):
			lead = int(sim.parties[pid]["leader"])
			ms = PartySystem.party_members(sim, sim.entities[lead]) if sim.entities.has(lead) else []
		elif bool(g[1]) and sim.player != null:
			ms = [sim.player]
			lead = sim.player.id
		rows.append({"id": pid, "leader": lead, "main": bool(g[1]), "members": ms.filter(func(o): return o.raid_key >= 0).map(func(o): return _row(sim, o))})
	return {"active": true, "map": str(sim.raid_group["map"]), "leader": int(sim.raid_group["leader"]), "parties": rows}

static func _row(sim: WorldSim, o: SimEntity) -> Dictionary:
	return {"id": o.id, "name": o.name, "class": o.class_def.id if o.class_def else "", "build": o.build_id,
		"role": BotLeaderSystem.group_role(sim.role_of(o)), "level": o.level, "hp": o.hp, "max_hp": o.stats.max_hp,
		"mp": o.mp, "max_mp": o.stats.max_mp, "alive": o.is_alive(), "player": o == sim.player}
