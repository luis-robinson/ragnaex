class_name PortalSystem
extends RefCounted
## Portais, portões de progressão, troca de mapa (com invocações e grupo) e recall.

static func check_portals(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	var ex := e.position.x
	var ez := e.position.z
	for pt: Dictionary in def.portals:
		var pos: Vector3 = pt["pos"]
		var reach: float = float(pt.get("radius", 2.0))
		if (ex - pos.x) * (ex - pos.x) + (ez - pos.z) * (ez - pos.z) > reach * reach * 1.001 + 0.0001:
			continue                      # longe (o caso comum; folga de 0,1%: o teste exato vem abaixo)
		if pt.get("player_only", false) and e != sim.player:
			continue                      # porta de casa: só o jogador entra
		if e.kind == SimEntity.Kind.BOT and e.brain is BotBrain and not (e.brain as BotBrain).takes_portal(pt):
			continue                      # bot viajando: portal fora da rota não leva (BotBrain.takes_portal)
		if Vector2(e.position.x, e.position.z).distance_to(Vector2(pos.x, pos.z)) <= float(pt.get("radius", 2.0)):
			if RaidLadderSystem.wing_portal(sim, e, pt):
				return                    # R1 M5: portal de ala dentro da Heroica (a troca é do RaidLadderSystem)
			if ThemeDungeonSystem.portal(sim, e, pt):
				return                    # Masmorra Temática: o jogador abre a instância (o grupo vai junto)
			var blocked := portal_block_reason(sim, e, pt)
			if blocked == "":
				sim._pending_map_changes.append({"e": e, "map": pt["target_map"], "pos": pt["target_pos"]})
			elif e == sim.player and sim.time >= e.portal_notice_at:
				e.portal_notice_at = sim.time + Balance.PORTAL_NOTICE_CD
				Events.post(&"notification", blocked)
			return

## Por que `e` não passa neste portal; "" = passa. Vale só para o jogador: bots não ficam presos em quest.
static func portal_block_reason(sim: WorldSim, e: SimEntity, pt: Dictionary) -> String:
	var g: Dictionary = pt.get("gate", {})
	if g.is_empty() or e.kind != SimEntity.Kind.PLAYER or e.gates_open.has(pt["id"]):
		return ""
	if e.level < int(g.get("level", 1)):
		return "%s: precisa de nível %d." % [pt["label"], int(g.get("level", 1))]
	var q: String = g.get("quest", "")
	if q != "" and not (q in e.quests_completed):
		return g.get("text", "%s: ainda fechado." % pt["label"])
	var missing := 0                      # `quests`: todas exigidas (em qualquer ordem)
	for qq in g.get("quests", []):
		if not (str(qq) in e.quests_completed):
			missing += 1
	if missing > 0:
		var all: int = (g["quests"] as Array).size()
		return "%s (%d de %d)" % [g.get("text", "%s: ainda fechado." % pt["label"]), all - missing, all]
	var need := int(g.get("bosses_min", (g.get("bosses", []) as Array).size()))     # bosses_min: basta N da lista (Selo 2 de 3)
	var have := 0
	for boss in g.get("bosses", []):
		if e.bosses_killed.has(boss):
			have += 1
	if have < need:
		return g.get("text", "%s: ainda fechado." % pt["label"])
	e.gates_open[pt["id"]] = true
	return ""

## Save antigo não pode prender ninguém: abre os portões de história que o nível alcança e o mapa onde o
## personagem já está. Selos de chefe continuam valendo.
static func grandfather_gates(sim: WorldSim, e: SimEntity, map_id: String) -> void:
	for mid in GameData.maps:
		for pt in GameData.maps[mid].portals:
			var g: Dictionary = pt.get("gate", {})
			if g.is_empty() or g.has("bosses") or not g.has("level"):
				continue                  # portão só de missão (ex. raide do 50) pede a missão mesmo no save antigo
			if e.level >= int(g.get("level", 1)) or map_within(sim, map_id, pt["target_map"]):
				e.gates_open[pt["id"]] = true

## Primeiro portal do caminho mais curto (em mapas) até `target_map`; sem caminho, o que leva à vila
## (de lá há portal pra todo lado). Usado pelos bots (seguir o líder) e pela seta da quest no minimapa.
## `bots` = quem pergunta é bot: porta só do jogador (casa) não serve de caminho.
static func portal_towards(def: MapDef, target_map: String, bots: bool = false) -> Dictionary:
	for p in def.portals:
		if p["target_map"] == target_map and not (bots and p.get("player_only", false)):
			return p
	# busca em largura pelo grafo de portais; guarda o portal de saída de cada ramo
	var seen := {def.id: true}
	var open: Array = []
	for p in def.portals:
		if bots and p.get("player_only", false):
			continue
		if not seen.has(p["target_map"]):
			seen[p["target_map"]] = true
			open.append([p["target_map"], p])
	while not open.is_empty():
		var cur: Array = open.pop_front()
		var md: MapDef = GameData.maps.get(cur[0])
		if md == null:
			continue
		for p in md.portals:
			if bots and p.get("player_only", false):
				continue
			var nxt: String = p["target_map"]
			if nxt == target_map:
				return cur[1]
			if not seen.has(nxt):
				seen[nxt] = true
				open.append([nxt, cur[1]])
	if GameData.maps.has(target_map) and GameData.maps[target_map].parent_map != "":
		return portal_towards(def, GameData.maps[target_map].parent_map, bots)     # dungeon/casa: vai pela zona da entrada
	for p in def.portals:
		if p["target_map"] == GameData.town_map_id():
			return p
	return def.portals[0] if def.portals.size() > 0 else {}

## Ponto de retorno (G e renascer): o cristal vinculado, ou a entrada da cidade inicial.
## Bot sem cristal: o povoado da faixa dele (BotBandSystem); no grupo do jogador, a casa do jogador.
static func home_of(e: SimEntity, sim: WorldSim = null) -> Dictionary:
	if e.bind_map != "" and GameData.maps.has(e.bind_map):
		return {"map": e.bind_map, "pos": e.bind_pos}
	if e.kind == SimEntity.Kind.BOT:
		if sim != null and sim.player != null and sim.player != e and sim.same_party(e, sim.player):
			return home_of(sim.player)
		return BotBandSystem.home_of_bot(e, sim)
	var town := GameData.town_map_id()
	return {"map": town, "pos": GameData.maps[town].spawn_point}

## Vincula o cristal `npc` (NPC de role "crystal" do mapa atual): o retorno passa a ser na frente dele.
static func bind_crystal(sim: WorldSim, e: SimEntity, npc_id: String) -> bool:
	var npc: SimEntity = null
	for o: SimEntity in sim.maps[e.map_id]["entities"] if sim.maps.has(e.map_id) else []:
		if o.kind == SimEntity.Kind.NPC and o.npc_data.get("id", "") == npc_id:
			npc = o
	if npc == null or npc.npc_data.get("role", "") != "crystal":
		return false
	_bind_at(sim, e, e.map_id, npc.position)
	if e == sim.player:
		Events.post(&"notification", "Ponto de retorno: %s. O G e o renascer trazem você aqui." % npc.name)
	return true

## Vincula o cristal de `map_id` pela posição do catálogo (sem o NPC carregado): retorno automático de quest e save antigo.
static func bind_map_crystal(sim: WorldSim, e: SimEntity, map_id: String) -> bool:
	if not MapsCatalog.CRYSTALS.has(map_id) or not GameData.maps.has(map_id):
		return false
	var c: Array = MapsCatalog.CRYSTALS[map_id]
	_bind_at(sim, e, map_id, Vector3(float(c[0]), 0.0, float(c[1])))
	return true

## Quest que muda o ponto de retorno (MapsCatalog.QUEST_BIND; só o jogador chama): ao concluir, ou no load de save que já passou dela sem cristal.
static func quest_bind(sim: WorldSim, e: SimEntity, quest_id: String, announce: bool) -> bool:
	if not MapsCatalog.QUEST_BIND.has(quest_id):
		return false
	var map_id: String = MapsCatalog.QUEST_BIND[quest_id]
	if not bind_map_crystal(sim, e, map_id):
		return false
	if announce:
		Events.post(&"notification", "Ponto de retorno: Cristal de Retorno de %s. O G e o renascer trazem você aqui." % GameData.maps[map_id].name)
	return true

## Frente do cristal (lado da praça) em chão livre; grava o retorno.
static func _bind_at(sim: WorldSim, e: SimEntity, map_id: String, crystal: Vector3) -> void:
	e.bind_map = map_id
	e.bind_pos = crystal_front(sim, map_id, crystal)

## Ponto livre na frente do cristal, virado para a praça (retorno e chegada da viagem).
static func crystal_front(sim: WorldSim, map_id: String, crystal: Vector3) -> Vector3:
	var def: MapDef = GameData.maps[map_id]
	var to_center := def.town_center - crystal
	to_center.y = 0.0
	var dir := to_center.normalized() if to_center.length() > 0.5 else Vector3(0, 0, 1)
	var pos := crystal + dir * Balance.CRYSTAL_ARRIVE
	for i in range(8):                     # frente do cristal livre (banco, barraca): gira até achar chão
		if sim.is_walkable(pos, def, 0.5):
			break
		pos = crystal + dir.rotated(Vector3.UP, PI * 0.25 * (i + 1)) * Balance.CRYSTAL_ARRIVE
	return pos

# --- Viagem pelos cristais (pedido do jogador 2026-12-04) ------------------------------------------------------------------
## Todo mapa com Cristal de Retorno (MapsCatalog.CRYSTALS) que o personagem visita fica conhecido; em qualquer cristal dá
## para viajar, de graça, para outro conhecido cujo cristal já existe (CRYSTAL_IF = estágio). O grupo por perto vai junto
## (mesma regra do portal, process_map_changes). Estado: SimEntity.known_crystals (save "crystals").

## Marca o mapa como conhecido (só mapas com cristal). true = novo.
static func learn_crystal(e: SimEntity, map_id: String) -> bool:
	if not MapsCatalog.CRYSTALS.has(map_id) or e.known_crystals.has(map_id):
		return false
	e.known_crystals.append(map_id)
	return true

## O cristal de `map_id` existe agora (catálogo + estágio do mundo)?
static func crystal_active(sim: WorldSim, map_id: String) -> bool:
	if not MapsCatalog.CRYSTALS.has(map_id) or not GameData.maps.has(map_id):
		return false
	return not MapsCatalog.CRYSTAL_IF.has(map_id) or WorldState.active(sim, {"if": MapsCatalog.CRYSTAL_IF[map_id]})

## Cristal (NPC) a até CRYSTAL_TRAVEL_NEAR m de `e` no mapa dele; null = nenhum.
static func crystal_near(sim: WorldSim, e: SimEntity) -> SimEntity:
	if not sim.maps.has(e.map_id):
		return null
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.NPC and o.npc_data.get("role", "") == "crystal" \
				and o.position.distance_to(e.position) <= Balance.CRYSTAL_TRAVEL_NEAR:
			return o
	return null

## Destinos da viagem, na ordem do catálogo (do Ato I ao V): conhecidos, com cristal ativo, fora o mapa atual.
static func crystal_destinations(sim: WorldSim, e: SimEntity) -> Array:
	var out: Array = []
	for m in MapsCatalog.CRYSTALS:
		if m != e.map_id and e.known_crystals.has(m) and crystal_active(sim, m):
			out.append(m)
	return out

## Por que não dá para viajar para `map_id` agora ("" = dá).
static func crystal_travel_error(sim: WorldSim, e: SimEntity, map_id: String) -> String:
	if not e.is_alive():
		return "Não dá agora"
	if crystal_near(sim, e) == null:
		return "Chegue perto de um Cristal de Retorno"
	if map_id == e.map_id:
		return "Você já está aqui"
	if not e.known_crystals.has(map_id):
		return "Você ainda não conhece esse cristal"
	if not crystal_active(sim, map_id):
		return "Esse cristal ainda não despertou"
	return ""

## Viaja para o cristal de `map_id` (chega na frente dele). true = a troca de mapa foi agendada.
static func crystal_travel(sim: WorldSim, e: SimEntity, map_id: String) -> bool:
	var why := crystal_travel_error(sim, e, map_id)
	if why != "":
		if e == sim.player:
			Events.post(&"notification", why)
		return false
	if e.recall_left > 0.0:
		stop_recall(sim, e, "cancel")
	var c: Array = MapsCatalog.CRYSTALS[map_id]
	var pos := crystal_front(sim, map_id, Vector3(float(c[0]), 0.0, float(c[1])))
	sim._pending_map_changes.append({"e": e, "map": map_id, "pos": pos})
	if e == sim.player:
		Events.post(&"notification", "O cristal leva você para %s." % GameData.maps[map_id].name)
	return true

## Save antigo (sem "crystals"): conhece a cidade inicial, o cristal vinculado, o mapa atual e todo mapa com cristal onde já
## entregou ou pegou missão de alguém de lá.
static func crystal_backfill(e: SimEntity) -> void:
	learn_crystal(e, GameData.town_map_id())
	learn_crystal(e, e.bind_map)
	learn_crystal(e, e.map_id)
	var npc_map := {}
	for m in MapsCatalog.CRYSTALS:
		var def: MapDef = GameData.maps.get(m)
		if def != null:
			for n in def.npcs:
				npc_map[str(n.get("id", ""))] = m
	for qid in e.quests_completed + e.quests_active.keys():
		var q: QuestDef = GameData.quests.get(qid)
		if q != null:
			for nid in [q.giver_npc, q.turnin_npc]:
				if npc_map.has(nid):
					learn_crystal(e, npc_map[nid])

## `map_id` é `area` ou fica dentro dela (dungeon da zona).
static func map_within(sim: WorldSim, map_id: String, area: String) -> bool:
	var cur := map_id
	while cur != "":
		if cur == area:
			return true
		var def: MapDef = GameData.maps.get(cur)
		cur = def.parent_map if def else ""
	return false

static func process_map_changes(sim: WorldSim) -> void:
	var moving := {}
	for ch in sim._pending_map_changes:
		moving[ch["e"].id] = true
	var extra: Array = []
	for ch in sim._pending_map_changes:            # o líder passou pelo portal: os bots do grupo por perto vão junto
		var e: SimEntity = ch["e"]
		if e.party_id < 0 or PartySystem.party_leader(sim, e) != e:
			continue
		var into: MapDef = GameData.maps.get(ch["map"])
		if into != null and into.interior:
			continue                       # casa (porta só do jogador): o grupo espera na porta (BotBrain._wait_at_door)
		var k := 0
		for o in PartySystem.party_members(sim, e):
			if o == e or moving.has(o.id) or o.kind != SimEntity.Kind.BOT or not o.is_alive() or o.map_id != e.map_id:
				continue
			if o.position.distance_to(e.position) > Balance.PARTY_PORTAL_FOLLOW:
				continue
			k += 1
			moving[o.id] = true
			var pos: Vector3 = ch["pos"]
			extra.append({"e": o, "map": ch["map"], "pos": pos + Vector3(cos(k * 2.1), 0, sin(k * 2.1)) * 1.6})
	for ch in sim._pending_map_changes + extra:
		change_map(sim, ch["e"], ch["map"], ch["pos"])
	sim._pending_map_changes.clear()

## Voltar à cidade (G): conjuração de RECALL_TIME s (vale em combate). Andar, agir (golpe, skill, dash, pulo, guarda)
## ou apertar G de novo cancela; levar dano (WorldSim._deal_damage) ou ser atordoado interrompe.
## Chega no ponto de retorno; os bots do grupo por perto vêm junto (mesma regra do portal).
static func update_recall(sim: WorldSim, e: SimEntity, cmd: InputCommand, action_cmd: InputCommand, dt: float) -> void:
	if not e.is_character():
		return
	var home := home_of(e, sim)
	var town: String = home["map"]
	if cmd.recall:
		if e.recall_left > 0.0:
			stop_recall(sim, e, "cancel")
			return
		var why := recall_blocked(sim, e)
		if why == "" and cmd.move.length_squared() > 0.04:
			why = "Pare para voltar à cidade"
		if why != "":
			if e == sim.player:
				Events.post(&"notification", why)
			return
		if e.mounted:
			sim.dismount(e)                    # conjura a pé
		e.is_blocking = false
		e.recall_left = Balance.RECALL_TIME
		Events.post(&"recall_cast", e.id, "start")
		if e == sim.player:
			Events.post(&"notification", "Voltando para %s... (andar ou levar dano interrompe)" % GameData.maps[town].name)
		return
	if e.recall_left <= 0.0:
		return
	if not e.is_alive() or cmd.move.length_squared() > 0.04 or action_cmd.attack or action_cmd.skill_slot >= 0 \
			or action_cmd.dash or action_cmd.jump or cmd.block or cmd.mount:
		stop_recall(sim, e, "cancel")
		return
	e.recall_left -= dt
	if e.recall_left <= 0.0:
		e.recall_left = 0.0
		e.mounted = false
		Events.post(&"recall_cast", e.id, "done")
		sim._pending_map_changes.append({"e": e, "map": town, "pos": home["pos"]})

## Por que G não começa agora ("" = pode). Combate não impede: o dano é que interrompe.
static func recall_blocked(sim: WorldSim, e: SimEntity) -> String:
	if not e.is_alive():
		return "Não dá agora"
	var home := home_of(e, sim)
	var town: String = home["map"]
	if e.map_id == town and (e.position.distance_to(home["pos"]) < Balance.RECALL_NEAR or (e.bind_map == "" and sim.maps[town]["def"].in_town(e.position))):
		return "Você já está no seu ponto de retorno"
	return ""

## Fração já conjurada da volta (0..1; 0 = não está voltando). Barra de conjuração do HUD e da cabeça.
static func recall_progress(e: SimEntity) -> float:
	if e.recall_left <= 0.0:
		return 0.0
	return clampf(1.0 - e.recall_left / Balance.RECALL_TIME, 0.0, 1.0)

## Levou dano / atordoado no meio da volta.
static func interrupt_recall(sim: WorldSim, e: SimEntity) -> void:
	stop_recall(sim, e, "interrupted")

## Para a conjuração: "cancel" (andou, agiu, G de novo) ou "interrupted" (dano, atordoamento).
static func stop_recall(sim: WorldSim, e: SimEntity, why: String) -> void:
	if e.recall_left <= 0.0:
		return
	e.recall_left = 0.0
	Events.post(&"recall_cast", e.id, why)
	if e == sim.player:
		Events.post(&"notification", "Retorno à cidade interrompido!" if why == "interrupted" else "Retorno à cidade cancelado")

## Fim da tela de carregamento (a apresentação avisa): o jogador volta a agir e a ser alvo.
static func arrival_done(sim: WorldSim) -> void:
	if sim.player != null:
		sim.player.arrive_left = 0.0

static func change_map(sim: WorldSim, e: SimEntity, map_id: String, pos: Vector3) -> void:
	var dest: MapDef = sim.maps[map_id]["def"] if sim.maps.has(map_id) else GameData.maps.get(map_id)
	if dest != null and dest.no_mount():
		if e.mounted:
			sim.dismount(e)                # dungeon: entra a pé
		if e.mount_left > 0.0:
			sim.stop_mount(e, "")          # conjuração do cavalo não termina lá dentro (bot montava na entrada da instância)
	if not sim.maps.has(map_id):
		var def: MapDef = GameData.maps.get(map_id)
		if def == null:
			return
		sim.load_map(def)
		if not sim.maps.has(map_id):
			return                         # Fenda fechada (RiftSystem): o mapa não existe mais
	if sim.maps.has(e.map_id):
		sim.maps[e.map_id]["entities"].erase(e)
		if sim.maps[e.map_id].has("chars"):
			sim.maps[e.map_id]["chars"].erase(e)
	UltimateSystem.on_map_change(sim, e)        # trocar de mapa zera a Carga Suprema
	# invocações seguem o dono
	e.map_id = map_id
	e.position = pos
	e.velocity = Vector3.ZERO
	if e == sim.player and learn_crystal(e, map_id) and crystal_active(sim, map_id):
		Events.post(&"notification", "Cristal de Retorno de %s conhecido: dá para viajar para cá de qualquer cristal." % GameData.maps[map_id].name)
	e.aggro_target = -1
	if e == sim.player and sim.arrival_guard:          # tela de carregamento na frente: ninguém mira, nada pega, não age
		e.arrive_left = Balance.ARRIVAL_MAX_S
	sim.maps[map_id]["entities"].append(e)
	if e == sim.player and sim.tiers_on and TierSystem.frozen(sim.maps[map_id]):
		TierSystem.refresh(sim)                   # mapa congelado: descongela já (atrás da tela de carregamento)
	Events.post(&"entity_changed_map", e.id, map_id)
	if e == sim.player and e.party_id >= 0:              # o grupo comenta a chegada (dungeon ou mapa novo)
		var nd: MapDef = sim.maps[map_id]["def"]
		if not nd.interior and not nd.is_town:             # voltar para casa (morte, retorno) não é novidade
			BotChat.party_event(sim, e, "enter_dungeon" if nd.parent_map != "" else "enter_map", {"map": nd.name}, null, 1.0 if nd.parent_map != "" else 0.6)
	for o in sim.entities.values():
		if o.kind == SimEntity.Kind.SUMMON and o.owner_id == e.id and o.map_id != map_id:
			if RangerAscension.is_turret(o):          # torreta fica onde foi montada: o dono saiu do mapa, ela some
				sim.despawn(o)
				continue
			if sim.maps.has(o.map_id):                # mapa do bicho pode não estar carregado (descarregado/teste)
				sim.maps[o.map_id]["entities"].erase(o)
			o.map_id = map_id
			o.position = pos + Vector3(1, 0, 1)
			sim.maps[map_id]["entities"].append(o)
			Events.post(&"entity_changed_map", o.id, map_id)
