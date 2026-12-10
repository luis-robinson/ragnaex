class_name RaidLadderSystem
extends RefCounted
## Escada de raides do 60: porta, Heroica em instância e progresso salvo (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md
## §5.1/§5.2/§6, AC6/AC10; pacote M4). O grupo de 10 é da RaidGroupSystem; abrir/fechar/escalar é da InstanceSystem (perfil "raid").
## Contrato:
## - Catálogo: MapsCatalog.RAID_LADDER (raide -> name, short, act, normal_level, normal_quests, wings [{id, name, map, bosses, loot}]),
##   ordem MapsCatalog.RAID_ORDER (R1 rift_heart, R2 hive_heart, R3 throne_heart). Final = último chefe da última ala.
## - Normal = o mapa compartilhado de sempre (porta = o portal de entrada; nada muda). Heroica = instância do mesmo mapa
##   (sim.rift_run com kind "raid", profile "raid", final, raid; a cópia compartilhada sai enquanto ela vive e volta sozinha depois),
##   para o grupo de raide de Balance.RAID_HEROIC_SIZE, nível Balance.RAID_HEROIC_LEVEL. Escala: eco do 60 × Balance.RAID60_HEROIC.
## - Ordem (§5.2): R1 Heroica pede a R1 Normal vencida (final morto com o jogador no abate, ou a missão de história de
##   `normal_quests` feita); R2 Heroica pede o final da R1 Heroica; R3 Heroica o da R2.
## - Progresso salvo (D7 a, sem relógio): SimEntity.raid = {<raide>: {"heroic": [chefes mortos]}, "first": ["<chefe>|<dif>", ...]}
##   (save "raid", opcional; save antigo = vazio). Chefe morto fica morto naquela dificuldade quando a instância reabre (nem nasce)
##   até o final cair (zera) ou "Recomeçar raide" (`reset`). Sair no meio não perde nada.
## - 1ª vitória por chefe × dificuldade (`first`): 1 peça garantida da build (Balance.RAID60_FIRST_KILL: Normal = lendário da build
##   no `normal_level`; Heroica = Ancestral da build com +RAID60_LOOT_PLUS[raide]; `wings[].loot[chefe]` = slots, vazio = qualquer).
##   Ala Heroica limpa = VaultSystem.add_mark(+N da raide, Ancestral).
## - Portas de ala: tag de estágio "wing:<i>" (InstanceSystem.gate_closed) fechada até os chefes das alas < i caírem nesta corrida
##   ou no progresso salvo; mapa de ala encadeado (M5) usa MapsCatalog.PORTAL_GATES.bosses como hoje.
## - M5 (R1, alas = mapas, P1 a): a porta é o portal para o mapa da 1ª ala (`entry_map`); a Heroica abre a 1ª ala com chefe vivo no
##   salvo; o portal de fim de ala (`wing_portal`, chamado do PortalSystem.check_portals) com os chefes da ala mortos fecha esta
##   instância e abre a da próxima com o mesmo grupo de raide (`tick` -> `_advance`). Prêmios da Heroica (R-N3): `heroic_mount`
##   (MountSystem: tipo com chave `raid`, libera em `heroic_won`) e `heroic_title` (os chefes todos na Heroica numa mesma vida do
##   salvo: SimEntity.raid["titles"], lido por SimEntity.honor_title).
## - Eventos: Events.raid_changed(state): "open" | "boss_down" | "wing" | "won" | "reset" | "closed" (+ "linked"/"unlinked").
## API (Sim.*): raid_door_info(e, raid) -> {raid, name, short, act, error, near, running, wings: [{id, name, map, bosses: [{id, name,
##   dead}]}], difficulties: [{id, name, open, reason, size, shared, dead: [ids], total, cleared}]}; raid_open(e, raid, dif) -> ""
##   ou o motivo; raid_open_error(e, raid, dif); raid_reset(e, raid, dif) -> "" ou o motivo; raid_leave(e) -> bool.
## Ex.: `RaidLadderSystem.open(sim, p, "rift_heart", "heroic")`; `RaidLadderSystem.reset(sim, p, "rift_heart", "heroic")`.

const DIFF_NAMES := {"normal": "Normal", "heroic": "Heroica"}
const DIFFS := ["normal", "heroic"]

## Mapa da porta (1ª ala) de uma raide.
static func entry_map(raid: String) -> String:
	return str(MapsCatalog.RAID_LADDER[raid]["wings"][0]["map"]) if is_raid(raid) else ""

## Raide que tem `map_id` como ala ("" = nenhuma).
static func raid_of_map(map_id: String) -> String:
	for r in MapsCatalog.RAID_ORDER:
		for w in MapsCatalog.RAID_LADDER[r]["wings"]:
			if str(w["map"]) == map_id:
				return r
	return ""

## Índice da ala de `map_id` na raide (-1 = não é ala).
static func wing_index(raid: String, map_id: String) -> int:
	var ws: Array = MapsCatalog.RAID_LADDER[raid]["wings"]
	for i in ws.size():
		if str(ws[i]["map"]) == map_id:
			return i
	return -1

static func is_raid(raid: String) -> bool:
	return MapsCatalog.RAID_LADDER.has(raid)

## A instância aberta é uma raide Heroica.
static func is_raid_run(sim: WorldSim) -> bool:
	return not sim.rift_run.is_empty() and str(sim.rift_run.get("kind", "")) == "raid"

## Chefes da raide em ordem, com a ala: [{id, wing}].
static func bosses(raid: String) -> Array:
	var out: Array = []
	var wings: Array = MapsCatalog.RAID_LADDER[raid]["wings"]
	for i in wings.size():
		for b in wings[i]["bosses"]:
			out.append({"id": str(b), "wing": i})
	return out

static func final_boss(raid: String) -> String:
	var bs := bosses(raid)
	return str(bs.back()["id"]) if not bs.is_empty() else ""

## Raide de um chefe ("" = nenhuma).
static func raid_of_boss(mid: String) -> String:
	for r in MapsCatalog.RAID_ORDER:
		for b in bosses(r):
			if str(b["id"]) == mid:
				return r
	return ""

## Chefes mortos salvos de `e` na raide/dificuldade.
static func saved(e: SimEntity, raid: String, dif: String) -> Array:
	if e == null:
		return []
	return ((e.raid.get(raid, {}) as Dictionary).get(dif, []) as Array).duplicate()

static func first_done(e: SimEntity, mid: String, dif: String) -> bool:
	return e != null and ("%s|%s" % [mid, dif]) in (e.raid.get("first", []) as Array)

## Normal vencida: final com o jogador no abate (`first`) ou a missão de história que o derruba.
static func normal_won(e: SimEntity, raid: String) -> bool:
	if e == null or not is_raid(raid):
		return false
	for q in MapsCatalog.RAID_LADDER[raid].get("normal_quests", []):
		if str(q) in e.quests_completed:
			return true
	return first_done(e, final_boss(raid), "normal")

static func heroic_won(e: SimEntity, raid: String) -> bool:
	return e != null and is_raid(raid) and first_done(e, final_boss(raid), "heroic")

## Por que a dificuldade está trancada ("" = aberta). Normal é o mapa compartilhado (sempre "aberta" aqui: a porta é o portal).
static func difficulty_error(e: SimEntity, raid: String, dif: String) -> String:
	if not is_raid(raid):
		return "Raide desconhecida."
	if not (dif in DIFFS):
		return "Dificuldade desconhecida."
	if dif == "normal":
		return ""
	if e == null or e.level < Balance.RAID_HEROIC_LEVEL:
		return "A Heroica só abre para quem chegou ao nível %d." % Balance.RAID_HEROIC_LEVEL
	var i := MapsCatalog.RAID_ORDER.find(raid)
	if i == 0 and not normal_won(e, raid):
		return "Vença a %s na Normal antes de abrir a Heroica." % MapsCatalog.RAID_LADDER[raid]["name"]
	if i > 0 and not heroic_won(e, str(MapsCatalog.RAID_ORDER[i - 1])):
		var prev: String = MapsCatalog.RAID_ORDER[i - 1]
		return "Vença a %s na Heroica antes (%s)." % [MapsCatalog.RAID_LADDER[prev]["name"], MapsCatalog.RAID_LADDER[prev]["short"]]
	return ""

## `e` perto da porta da raide: o portal de entrada no mapa de fora (a até RAID60_DOOR_NEAR m).
static func door_near(sim: WorldSim, e: SimEntity, raid: String) -> bool:
	if e == null or not sim.maps.has(e.map_id):
		return false
	var def: MapDef = sim.maps[e.map_id]["def"]
	for pt: Dictionary in def.portals:
		if str(pt["target_map"]) == entry_map(raid) and e.map_id != entry_map(raid) and raid_of_map(e.map_id) != raid \
				and (pt["pos"] as Vector3).distance_to(e.position) <= Balance.RAID60_DOOR_NEAR:
			return true
	return false

## Raide cuja porta (portal de entrada no mapa de fora) está a até `Balance.RAID60_DOOR_NEAR` m de `e`; "" = nenhuma.
## É o que o HUD usa para oferecer a janela da porta (Sim.raid_door_near).
static func door_near_any(sim: WorldSim, e: SimEntity) -> String:
	if e == null or not sim.maps.has(e.map_id):
		return ""
	var def: MapDef = sim.maps[e.map_id]["def"]
	for pt: Dictionary in def.portals:
		var to := raid_of_map(str(pt["target_map"]))
		if to != "" and entry_map(to) == str(pt["target_map"]) and raid_of_map(e.map_id) != to \
				and (pt["pos"] as Vector3).distance_to(e.position) <= Balance.RAID60_DOOR_NEAR:
			return to
	return ""

## Por que `e` não abre a Heroica de `raid` ("" = abre).
static func open_error(sim: WorldSim, e: SimEntity, raid: String, dif: String) -> String:
	if e == null or not e.is_alive():
		return "Não dá agora."
	var why := difficulty_error(e, raid, dif)
	if why != "":
		return why
	if dif == "normal":
		return "A Normal é a raide de sempre: entre pelo portal."
	if not sim.rift_run.is_empty():
		return "Já há uma instância aberta."
	if not door_near(sim, e, raid):
		return "Vá até a porta da raide."
	return ""

## Abre a Heroica (confere tudo). "" = abriu.
static func open(sim: WorldSim, e: SimEntity, raid: String, dif: String) -> String:
	var why := open_error(sim, e, raid, dif)
	if why != "":
		return why
	start(sim, e, raid, dif)
	return ""

## Abre sem conferir o acesso (sondas/testes e `open`): instância do mapa da 1ª ala, chefes salvos já mortos, grupo de raide ligado
## e o 2º grupo na entrada. Devolve a corrida ({} = mapa desconhecido).
static func start(sim: WorldSim, e: SimEntity, raid: String, dif: String = "heroic") -> Dictionary:
	var dead := saved(e, raid, dif)
	var wi := first_open_wing(raid, dead)
	var def: MapDef = GameData.maps.get(str(MapsCatalog.RAID_LADDER[raid]["wings"][wi]["map"]))
	if def == null:
		return {}
	_clear_shared(sim, def.id, e)
	var extra := {"kind": "raid", "profile": "raid", "raid": raid, "final": final_boss(raid), "quests_done": 0, "quests": [],
		"given": true, "wing_marks": []}
	var after := func(m: Dictionary) -> void:
		_apply_lockout(sim, m, raid, dead)
	InstanceSystem.open(sim, e, def, dif, 1, extra, after)
	var entry := InstanceSystem.entry_point(sim, def.id)
	var ms := RaidGroupSystem.link(sim, e, def.id)
	var i := 0
	for o: SimEntity in ms:
		if o.map_id == def.id:
			continue
		if o.mounted:
			sim.dismount(o)
		var a := TAU * float(i) / float(Balance.RAID_HEROIC_SIZE)
		PortalSystem.change_map(sim, o, def.id, MapGeometry.random_walkable(sim, def, entry + Vector3(cos(a), 0.0, sin(a)) * 3.0, 0.6))
		i += 1
	var left := (sim.rift_run["bosses"] as Array).filter(func(b): return not bool(b["dead"])).size()
	Events.post(&"notification", "%s, %s: %d de %d chefes de pé." % [MapsCatalog.RAID_LADDER[raid]["name"], DIFF_NAMES[dif], left, (sim.rift_run["bosses"] as Array).size()])
	Events.post(&"raid_changed", "open")
	return sim.rift_run

## 1ª ala com chefe vivo no salvo (todas mortas = a última).
static func first_open_wing(raid: String, dead: Array) -> int:
	var ws: Array = MapsCatalog.RAID_LADDER[raid]["wings"]
	for i in ws.size():
		if (ws[i]["bosses"] as Array).any(func(b): return not (str(b) in dead)) and GameData.maps.has(str(ws[i]["map"])):
			return i
	return ws.size() - 1

## Portal de ala dentro da Heroica (PortalSystem.check_portals): true = o portal é da raide e a sim não troca de mapa por ele.
## Para a ala seguinte com os chefes desta mortos, o JOGADOR pede a troca (`advance_to`, feita no tick); bots esperam.
static func wing_portal(sim: WorldSim, e: SimEntity, pt: Dictionary) -> bool:
	if not is_raid_run(sim) or e.map_id != str(sim.rift_run["map"]):
		return false
	var raid := str(sim.rift_run["raid"])
	var to := wing_index(raid, str(pt["target_map"]))
	if to < 0:
		return false
	if e != sim.player:
		return true
	var here := wing_index(raid, e.map_id)
	if to != here + 1:
		return true                                       # voltar de ala na Heroica: não (a porta da raide reabre do salvo)
	if not wing_open(sim, to):
		if sim.time >= e.portal_notice_at:
			e.portal_notice_at = sim.time + Balance.PORTAL_NOTICE_CD
			Events.post(&"notification", "Os chefes desta ala ainda estão de pé.")
		return true
	sim.rift_run["advance_to"] = to
	return true

## Troca de ala (P1 a): abre a instância da próxima, leva o grupo de raide inteiro (mortos renascem) e apaga a anterior.
static func _advance(sim: WorldSim, to: int) -> void:
	var run := sim.rift_run
	var raid := str(run["raid"])
	var p: SimEntity = InstanceSystem.owner_of(sim)
	var def: MapDef = GameData.maps.get(str(MapsCatalog.RAID_LADDER[raid]["wings"][to]["map"]))
	if p == null or def == null:
		return
	var old := str(run["map"])
	var keep := {"from_map": run["from_map"], "from_pos": run["from_pos"], "t0": run["t0"], "wing_marks": run.get("wing_marks", [])}
	var dead: Array = (run["bosses"] as Array).filter(func(b): return bool(b["dead"])).map(func(b): return str(b["id"]))
	dead.append_array(saved(p, raid, str(run["difficulty"])))
	_clear_shared(sim, def.id, p)
	var extra := {"kind": "raid", "profile": "raid", "raid": raid, "final": final_boss(raid), "quests_done": 0, "quests": [],
		"given": true, "wing_marks": keep["wing_marks"]}
	var after := func(m: Dictionary) -> void:
		_apply_lockout(sim, m, raid, dead)
	for o: SimEntity in RaidGroupSystem.members(sim):
		if not o.is_alive():
			o.hp = o.stats.max_hp * Balance.RESPAWN_SHARE
			o.set_state(SimEntity.State.IDLE)
	InstanceSystem.open(sim, p, def, str(run["difficulty"]), 1, extra, after)
	sim.rift_run.merge(keep, true)
	if not sim.raid_group.is_empty():
		sim.raid_group["map"] = def.id
	var entry := InstanceSystem.entry_point(sim, def.id)
	var i := 0
	for o: SimEntity in RaidGroupSystem.members(sim):
		if o.map_id == def.id:
			continue
		if o.mounted:
			sim.dismount(o)
		var a := TAU * float(i) / float(Balance.RAID_HEROIC_SIZE)
		PortalSystem.change_map(sim, o, def.id, MapGeometry.random_walkable(sim, def, entry + Vector3(cos(a), 0.0, sin(a)) * 3.0, 0.6))
		i += 1
	InstanceSystem.remove_map(sim, old)
	Events.post(&"notification", "%s: %s." % [MapsCatalog.RAID_LADDER[raid]["name"], MapsCatalog.RAID_LADDER[raid]["wings"][to]["name"]])
	Events.post(&"raid_changed", "wing")

## A cópia compartilhada (Normal) do mapa sai para a instância: personagens dentro vão embora antes (o grupo do jogador para perto dele).
static func _clear_shared(sim: WorldSim, map_id: String, p: SimEntity) -> void:
	if not sim.maps.has(map_id):
		return
	for o: SimEntity in (sim.maps[map_id]["entities"] as Array).duplicate():
		if not o.is_character() or o == p:
			continue
		if PartySystem.same_party(sim, o, p) and sim.maps.has(p.map_id) and p.map_id != map_id:
			PortalSystem.change_map(sim, o, p.map_id, MapGeometry.random_walkable(sim, sim.maps[p.map_id]["def"], p.position, 2.0))
		else:
			var home := PortalSystem.home_of(o, sim)
			PortalSystem.change_map(sim, o, home["map"], home["pos"])

## Chefes da corrida (linhas do InstanceSystem: id, name, order, dead, fork, wing) e os salvos já mortos (nem ficam no mapa).
static func _apply_lockout(sim: WorldSim, m: Dictionary, raid: String, dead: Array) -> void:
	var rows: Array = []
	var order := 1
	for b in bosses(raid):
		var mdef: MonsterDef = GameData.monsters.get(str(b["id"]))
		rows.append({"id": str(b["id"]), "name": mdef.name if mdef else str(b["id"]), "order": order, "dead": str(b["id"]) in dead,
			"fork": false, "wing": int(b["wing"])})
		order += 1
	sim.rift_run["bosses"] = rows
	var councils: Array = []                       # R1 M5: Conselho salvo morto = os três somem
	for o: SimEntity in m["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.id in dead and o.monster_def.council != "":
			councils.append(o.monster_def.council)
	for o: SimEntity in (m["entities"] as Array).duplicate():
		if o.kind == SimEntity.Kind.MONSTER and o.monster_def != null and o.monster_def.is_boss \
				and (o.monster_def.id in dead or (o.monster_def.council != "" and o.monster_def.council in councils)):
			sim.despawn(o)
	MapGeometry.sync_stage(sim, m)                 # portas da ala (MapsCatalog._wing_dungeon) com os chefes da corrida

## Ala `i` aberta: os chefes das alas antes dela mortos (corrida ou salvo). Sem raide = fechada.
static func wing_open(sim: WorldSim, i: int) -> bool:
	if not is_raid_run(sim):
		return false
	for b: Dictionary in sim.rift_run["bosses"]:
		if int(b.get("wing", 0)) < i and not bool(b["dead"]):
			return false
	return true

## A cada tick com a raide Heroica aberta: o jogador saiu = fim; bot de fora vai embora.
static func tick(sim: WorldSim, _dt: float) -> void:
	if not is_raid_run(sim):
		return
	if sim.rift_run.has("advance_to"):
		var to := int(sim.rift_run["advance_to"])
		sim.rift_run.erase("advance_to")
		_advance(sim, to)
		return
	if InstanceSystem.owner_left(sim):
		close(sim, "left")
		return
	InstanceSystem.expel_outsiders(sim, str(sim.rift_run["map"]))

## Fim: a instância some (InstanceSystem.close), o grupo de raide se desfaz e os dois grupos de 5 voltam. Fica só o progresso salvo.
static func close(sim: WorldSim, why: String = "left") -> void:
	var raid := str(sim.rift_run.get("raid", ""))
	var res := InstanceSystem.close(sim)
	RaidGroupSystem.unlink(sim)
	if res.is_empty():
		return
	var p: SimEntity = res["player"]
	if why == "left" and not bool(res["won"]) and p != null and p == sim.player and is_raid(raid):
		var n := saved(p, raid, "heroic").size()
		Events.post(&"notification", "Você saiu da %s: %d chefes mortos ficam salvos." % [MapsCatalog.RAID_LADDER[raid]["name"], n])
	Events.post(&"raid_changed", "closed")

## Sair: o jogador volta para onde abriu (a porta). O fim é no tick seguinte.
static func leave(sim: WorldSim, e: SimEntity) -> bool:
	if not is_raid_run(sim):
		return false
	return InstanceSystem.leave(sim, e, [str(sim.rift_run["from_map"]), sim.rift_run["from_pos"]])

## Abate na instância da raide Heroica (WorldSim._kill): chefe = progresso salvo, 1ª vitória, ala limpa (Cofre), final (zera).
static func on_kill(sim: WorldSim, mob: SimEntity) -> void:
	var run := sim.rift_run
	if not is_raid_run(sim) or mob.map_id != str(run["map"]) or mob.monster_def == null or not mob.monster_def.is_boss:
		return
	var mid := ShiftSystem.base_def(mob).id if mob.shift_base != null else mob.monster_def.id
	var res := InstanceSystem.boss_down(sim, mid, mob.monster_def.name)
	if res.is_empty():
		return
	if sim.maps.has(str(run["map"])):
		MapGeometry.sync_stage(sim, sim.maps[str(run["map"])])     # a porta da ala depois deste chefe abre
	var raid := str(run["raid"])
	var dif := str(run["difficulty"])
	var p: SimEntity = InstanceSystem.owner_of(sim)
	if p == null:
		return
	var row: Dictionary = p.raid.get(raid, {})
	var dead: Array = row.get(dif, [])
	if not (mid in dead):
		dead.append(mid)
	row[dif] = dead
	p.raid[raid] = row
	first_kill(sim, p, raid, mid, dif)
	Events.post(&"raid_changed", "boss_down")
	var wing := -1
	for b: Dictionary in run["bosses"]:
		if str(b["id"]) == mid:
			wing = int(b.get("wing", 0))
	var marks: Array = run.get("wing_marks", [])
	if wing >= 0 and not (wing in marks) and (run["bosses"] as Array).all(func(b): return int(b.get("wing", 0)) != wing or bool(b["dead"])):
		marks.append(wing)
		run["wing_marks"] = marks
		VaultSystem.add_mark(sim, p, int(Balance.RAID60_LOOT_PLUS.get(raid, 3)), "raid:%s" % raid, true)
		Events.post(&"raid_changed", "wing")
	if bool(res["final"]):
		run["done"] = true
		_heroic_prizes(sim, p, raid, dif, dead)
		row[dif] = []                              # o final caiu: o progresso daquela dificuldade zera
		Events.post(&"notification", "%s vencida (%s)!" % [MapsCatalog.RAID_LADDER[raid]["name"], DIFF_NAMES.get(dif, dif)])
		Events.post(&"raid_changed", "won")

## R-N3 (M5): final da Heroica = montaria (`heroic_mount`, liberada por heroic_won; vira a escolhida) e, com todos os chefes mortos
## na mesma vida do salvo, o título (`heroic_title`, SimEntity.raid["titles"]).
static func _heroic_prizes(sim: WorldSim, p: SimEntity, raid: String, dif: String, dead: Array) -> void:
	if dif != "heroic":
		return
	var r: Dictionary = MapsCatalog.RAID_LADDER[raid]
	var mk := str(r.get("heroic_mount", ""))
	if mk != "" and Balance.MOUNT_KINDS.has(mk) and MountSystem.set_kind(sim, p, mk, false):
		if p == sim.player:
			Events.post(&"notification", "Nova montaria: %s." % str(Balance.MOUNT_KINDS[mk]["name"]))
	var t := str(r.get("heroic_title", ""))
	if t != "" and bosses(raid).all(func(b): return str(b["id"]) in dead):
		var ts: Array = p.raid.get("titles", [])
		if not (t in ts):
			ts.append(t)
			p.raid["titles"] = ts
			if p == sim.player:
				Events.post(&"notification", "Título: %s." % t)
	_ladder_feat(sim, p)

## Escada Completa (M6, P7 a; m6-r2-r3-proposta §6): todas as raides de RAID_ORDER vencidas na Heroica.
static func ladder_done(e: SimEntity) -> bool:
	return e != null and MapsCatalog.RAID_ORDER.all(func(r): return heroic_won(e, str(r)))

## Feito da Escada Completa: título Balance.LADDER_FEAT_TITLE (SimEntity.raid["titles"]) e a montaria com `ladder` (vira a escolhida).
static func _ladder_feat(sim: WorldSim, p: SimEntity) -> void:
	if not ladder_done(p):
		return
	var ts: Array = p.raid.get("titles", [])
	if Balance.LADDER_FEAT_TITLE in ts:
		return
	ts.append(Balance.LADDER_FEAT_TITLE)
	p.raid["titles"] = ts
	for mk in Balance.MOUNT_KINDS:
		if bool(Balance.MOUNT_KINDS[mk].get("ladder", false)):
			MountSystem.set_kind(sim, p, str(mk), false)
			if p == sim.player:
				Events.post(&"notification", "Nova montaria: %s." % str(Balance.MOUNT_KINDS[mk]["name"]))
	if p == sim.player:
		Events.post(&"notification", "Feito: a Escada Completa! Título: %s." % Balance.LADDER_FEAT_TITLE)

## Abate de chefe da raide no mapa compartilhado (Normal): o jogador no abate (dano dele ou do grupo) ganha a 1ª vitória.
static func on_normal_kill(sim: WorldSim, mob: SimEntity) -> void:
	var p := sim.player
	if p == null or mob.monster_def == null or not mob.monster_def.is_boss or p.map_id != mob.map_id or is_raid_run(sim) and str(sim.rift_run["map"]) == mob.map_id:
		return
	var raid := raid_of_boss(mob.monster_def.id)
	if raid == "":
		return
	var credit := mob.damage_by.has(p.id)
	if not credit:
		for o: SimEntity in PartySystem.party_members(sim, p):
			credit = credit or mob.damage_by.has(o.id)
	if credit:
		first_kill(sim, p, raid, mob.monster_def.id, "normal")

## 1ª vitória de `mid` em `dif` para `p`: registra e dá 1 peça garantida da build. Devolve o id da peça ("" = já tinha / sem peça).
static func first_kill(sim: WorldSim, p: SimEntity, raid: String, mid: String, dif: String) -> String:
	if first_done(p, mid, dif):
		return ""
	var fl: Array = p.raid.get("first", [])
	fl.append("%s|%s" % [mid, dif])
	p.raid["first"] = fl
	var iid := guaranteed_piece(sim, p, raid, mid, dif)
	if iid == "":
		return ""
	p.add_item(iid, 1)
	if p == sim.player:
		var it: ItemDef = GameData.items[iid]
		Events.post(&"item_gained", p.id, iid, 1)
		Events.post(&"notification", "1ª vitória: %s %s!" % ["✦ ANCESTRAL:" if it.is_ancestral() else "★ LENDÁRIO:", it.name])
	return iid

## A peça garantida (sorteio do rng da sim entre as posições do chefe). "" = sem build/conjunto.
static func guaranteed_piece(sim: WorldSim, p: SimEntity, raid: String, mid: String, dif: String) -> String:
	if p.class_def == null or p.build_id == "":
		return ""
	var sd: SetDef = null
	var plus := 0
	if str(Balance.RAID60_FIRST_KILL.get(dif, "")) == "ancestral":
		sd = AncestralSystem.set_of(p.class_def.id, p.build_id)
		plus = int(Balance.RAID60_LOOT_PLUS.get(raid, 0))
	else:
		sd = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, int(MapsCatalog.RAID_LADDER[raid]["normal_level"])))
		if sd == null:
			sd = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, Balance.ACT5_SET_LEVEL))
	if sd == null:
		return ""
	var pool: Array = sd.pieces + sd.alt_pieces
	var slots: Array = []
	for w in MapsCatalog.RAID_LADDER[raid]["wings"]:
		slots.append_array((w.get("loot", {}) as Dictionary).get(mid, []))
	if "offhand" in slots and not pool.any(func(iid): return GameData.items.has(iid) and (GameData.items[iid] as ItemDef).slot == ItemDef.Slot.OFFHAND):
		slots.append_array(["head", "body", "legs", "gloves", "boots"])     # R1 M5: build sem 2ª mão = qualquer armadura no lugar dela
	if not slots.is_empty():
		var only := pool.filter(func(iid): return GameData.items.has(iid) and str(ItemDef.Slot.keys()[(GameData.items[iid] as ItemDef).slot]).to_lower() in slots)
		if not only.is_empty():
			pool = only
	if pool.is_empty():
		return ""
	var base: ItemDef = GameData.items.get(str(pool[sim.rng.randi() % pool.size()]))
	if base == null:
		return ""
	return GameData.plus_item(base, plus).id if plus > 0 else base.id

## "Recomeçar raide": zera os chefes salvos de `dif` ("" = feito). Não com a instância dela aberta.
static func reset(sim: WorldSim, e: SimEntity, raid: String, dif: String) -> String:
	if e == null or not is_raid(raid) or not (dif in DIFFS):
		return "Raide desconhecida."
	if is_raid_run(sim) and str(sim.rift_run["raid"]) == raid:
		return "Saia da raide antes de recomeçar."
	if saved(e, raid, dif).is_empty():
		return "Nada para recomeçar."
	var row: Dictionary = e.raid.get(raid, {})
	row[dif] = []
	e.raid[raid] = row
	if e == sim.player:
		Events.post(&"notification", "%s (%s) recomeçada: todos os chefes de pé." % [MapsCatalog.RAID_LADDER[raid]["name"], DIFF_NAMES[dif]])
	Events.post(&"raid_changed", "reset")
	return ""

## Janela da porta (contrato no topo).
static func door_info(sim: WorldSim, e: SimEntity, raid: String) -> Dictionary:
	if not is_raid(raid):
		return {"raid": raid, "error": "Raide desconhecida."}
	var r: Dictionary = MapsCatalog.RAID_LADDER[raid]
	var running := is_raid_run(sim) and str(sim.rift_run["raid"]) == raid
	var dead_h := saved(e, raid, "heroic")
	var wings: Array = []
	for w in r["wings"]:
		var bs: Array = []
		for b in w["bosses"]:
			var mdef: MonsterDef = GameData.monsters.get(str(b))
			bs.append({"id": str(b), "name": mdef.name if mdef else str(b), "dead": str(b) in dead_h})
		wings.append({"id": str(w["id"]), "name": str(w["name"]), "map": str(w["map"]), "bosses": bs})
	var total := bosses(raid).size()
	var difs: Array = []
	for d in DIFFS:
		var why := difficulty_error(e, raid, d)
		var dd := saved(e, raid, d)
		difs.append({"id": d, "name": DIFF_NAMES[d], "open": why == "", "reason": why, "shared": d == "normal",
			"size": Balance.PARTY_MAX if d == "normal" else Balance.RAID_HEROIC_SIZE, "dead": dd, "total": total,
			"cleared": normal_won(e, raid) if d == "normal" else heroic_won(e, raid)})
	return {"raid": raid, "name": str(r["name"]), "short": str(r["short"]), "act": int(r["act"]), "error": "",
		"near": door_near(sim, e, raid), "running": running, "wings": wings, "difficulties": difs}

## Campo opcional `raid` do save.
static func to_save(e: SimEntity) -> Dictionary:
	return e.raid.duplicate(true)

static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.raid = {}
	var r: Variant = d.get("raid", {})
	if not (r is Dictionary):
		return
	for k in r:
		var v: Variant = (r as Dictionary)[k]
		if str(k) == "titles":
			if v is Array:
				e.raid["titles"] = (v as Array).map(func(x): return str(x))
			continue
		if str(k) == "first":
			if v is Array:
				var fl: Array = []
				for s in v:
					var mid := str(s).get_slice("|", 0)
					if str(s).get_slice_count("|") == 2 and str(s).get_slice("|", 1) in DIFFS and raid_of_boss(mid) != "" and not (str(s) in fl):
						fl.append(str(s))
				e.raid["first"] = fl
			continue
		if not is_raid(str(k)) or not (v is Dictionary):
			continue
		var known: Array = bosses(str(k)).map(func(b): return str(b["id"]))
		var row := {}
		for dif in v:
			if str(dif) in DIFFS and (v as Dictionary)[dif] is Array:
				row[str(dif)] = ((v as Dictionary)[dif] as Array).map(func(x): return str(x)).filter(func(x): return x in known)
		e.raid[str(k)] = row
