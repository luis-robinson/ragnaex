class_name ThemeDungeonSystem
extends RefCounted
## Masmorras Temáticas (GDD design/gdd/masmorras-tematicas.md §3-§5/§11; pacote P0 = molde e sim). Uma por ato, ramificada:
## 3 alas (oeste, leste, norte) em qualquer ordem, Selo do Salão com Balance.THEME_DG_SEAL_WINGS alas, Salão, Final e o Secreto.
## Contrato:
## - Mapas: MapsCatalog.THEME_DUNGEONS (id -> curto, nome, ato, faixa, entrada) e MapsCatalog._theme_dg (JSON §11 ou provisório).
##   Instância do grupo do jogador sobre a InstanceSystem (mesmo `sim.rift_run`, kind "theme", profile "theme"; fora do save).
## - Entrar: andar no portal `tdg_<curto>` do mapa de entrada (só o jogador) posta Events.theme_dg_door; a janela da porta
##   (game/ui/theme_dg_door_ui.gd) guarda a dificuldade escolhida (`ThemeDgDoorUi.pick`, só apresentação) e chama `open(..., dif)` (o grupo vai junto). Sem trava de nível (a janela avisa "Recomendado: nível X–Y"). Heroica: Normal vencida + nível 60.
## - Chefes por vaga (MapsCatalog.theme_slot_ids; conselho = vários ids): a vaga cai quando todos os ids dela com MonsterDef caíram
##   (vaga sem nenhum MonsterDef conta como limpa desde a abertura: o mapa anda sem o conteúdo). Ala caída abre o atalho dela
##   (porta "tdg_short:<ala>"); THEME_DG_SEAL_WINGS alas abrem o Selo ("tdg_seal"); as 3 alas acendem o objeto secreto (gather com
##   a chave `secret`, F só do jogador, fora do minimapa) e usá-lo abre a porta "tdg_secret" (e marca o secreto como achado no save).
## - Níveis (Normal): nível = faixa.x + floor(progresso × (faixa.y − faixa.x)); progresso pela âncora (entrada 0, vagas de
##   THEME_DG_PROGRESS) mais perto, interpolado entre as duas mais perto. Chefe: vida × THEME_DG_BOSS_HP[vaga]. Heroica: eco do 60 da
##   InstanceSystem × unit_mods do monstro × THEME_DG_HEROIC (heroic_mults; não o DG60_*) + ThemeDungeonsCatalog.BOSS_MODS, mesma vida × por vaga.
## - Prêmios: Final na 1ª vitória = 1 lendário da build no nível da faixa (Heroica: do 60 +THEME_DG_HEROIC_PLUS), depois
##   THEME_DG_LEGEND_REPEAT; Heroica final = chance de Ancestral (RIFT_ANCESTRAL_DROP_PCT) + 1 marca do Cofre. Secreto = título
##   (ThemeDungeonsCatalog.TITLES[id][dif], em SimEntity.raid["titles"]). Vitórias e "secreto achado" em SimEntity.dungeon60[id]
##   (save "dungeon60": {normal, heroic, secret}).
## API (Sim.*): theme_dg_open(e, id, dif) / theme_dg_open_error / theme_dg_info(e, id) / theme_dg_door_near(e) /
##   theme_dg_leave(e). Testes/sondas: `start` (sem conferir), `slot_down` (marca a vaga caída), `use_secret`.
## Ex.: `ThemeDungeonSystem.start(sim, p, "dg_frost_abbey", "normal")`; `ThemeDungeonSystem.tracker_text(sim)` = "Alas: 1/3 · Selo fechado · Secreto: ?".

const DIFF_NAMES := {"normal": "Normal", "heroic": "Heroica"}

static func is_theme(map_id: String) -> bool:
	return MapsCatalog.is_theme_dg(map_id)

static func is_run(sim: WorldSim) -> bool:
	return not sim.rift_run.is_empty() and str(sim.rift_run.get("kind", "")) == "theme"

static func layout(map_id: String) -> Dictionary:
	var def: MapDef = GameData.maps.get(map_id)
	return def.rift_layout.get("theme_dg", {}) if def != null else {}

## "Recomendado: nível 22–25".
static func recommended(id: String) -> String:
	var lv: Vector2i = MapsCatalog.THEME_DUNGEONS[id]["levels"]
	return "Recomendado: nível %d–%d" % [lv.x, lv.y]

static func heroic_open(e: SimEntity, id: String) -> bool:
	return e != null and InstanceSystem.cleared(e, id, "normal") and e.level >= Balance.THEME_DG_HEROIC_LEVEL

static func secret_found(e: SimEntity, id: String) -> bool:
	return e != null and bool((e.dungeon60.get(id, {}) as Dictionary).get("secret", false))

static func difficulty_error(e: SimEntity, id: String, dif: String) -> String:
	if not is_theme(id):
		return "Masmorra desconhecida."
	if not (dif in Balance.THEME_DG_DIFFICULTIES):
		return "Dificuldade desconhecida."
	if dif == "heroic" and not heroic_open(e, id):
		return "Heroica: vença a Normal e chegue ao nível %d." % Balance.THEME_DG_HEROIC_LEVEL
	return ""

static func open_error(sim: WorldSim, e: SimEntity, id: String, dif: String) -> String:
	if e == null or not e.is_alive() or e != sim.player:
		return "Não dá agora."
	var why := difficulty_error(e, id, dif)
	if why != "":
		return why
	if not sim.rift_run.is_empty():
		return "Já há uma instância aberta."
	return ""

static func open(sim: WorldSim, e: SimEntity, id: String, dif: String) -> String:
	var why := open_error(sim, e, id, dif)
	if why != "":
		return why
	start(sim, e, id, dif)
	return ""

## Abre sem conferir (testes/sondas/`open`). Devolve a corrida ({} = mapa desconhecido).
static func start(sim: WorldSim, e: SimEntity, id: String, dif: String = "normal") -> Dictionary:
	var def: MapDef = GameData.maps.get(id)
	if def == null:
		return {}
	var slots := {}
	var by_id := {}
	for s in MapsCatalog.THEME_DG_SLOTS:
		var ids: Array = MapsCatalog.theme_slot_ids(id, s).filter(func(x): return GameData.monsters.has(str(x)))
		slots[s] = {"ids": ids, "dead": ids.is_empty()}        # vaga sem conteúdo = limpa (provisório anda)
		for x in ids:
			by_id[str(x)] = s
	var extra := {"kind": "theme", "profile": "theme", "tdg": id, "final": MapsCatalog.theme_slot_ids(id, "final")[0], "quests": [],
		"given": true, "quests_done": 0, "slots": slots, "slot_of": by_id, "secret_used": false, "dead_ids": {}}
	var after := func(m: Dictionary) -> void:
		_place_secret(sim, m, id)
	InstanceSystem.open(sim, e, def, dif, 1, extra, after)
	_refresh(sim)
	BotLeaderSystem.announce_wing(sim, e)
	Events.post(&"notification", "%s (%s). %s" % [def.name, DIFF_NAMES.get(dif, dif), recommended(id)])
	Events.post(&"rift_changed", id, "open")
	return sim.rift_run

## Objeto secreto (gather `secret`): apagado (ready_at INF) até as 3 alas caírem.
static func _place_secret(_sim: WorldSim, m: Dictionary, id: String) -> void:
	var lay := layout(id)
	var at: Variant = lay.get("secret_object")
	if not (at is Vector3):
		return
	var so: Dictionary = ThemeDungeonsCatalog.SECRET_OBJECT.get(id, {})
	var g: Array = m.get("gather", [])
	g.append({"item": "", "kind": str(so.get("shape", "relic")), "pos": at, "ready_at": INF, "min": 0, "max": 0, "secret": true,
		"label": str(so.get("name", "Objeto estranho"))})
	m["gather"] = g

static func wings_dead(run: Dictionary) -> int:
	var n := 0
	for w in MapsCatalog.THEME_DG_WINGS:
		if bool(run["slots"][w]["dead"]):
			n += 1
	return n

static func seal_open(sim: WorldSim) -> bool:
	return is_run(sim) and wings_dead(sim.rift_run) >= Balance.THEME_DG_SEAL_WINGS

## Porta de estágio da masmorra temática fechada? "tdg_seal" | "tdg_short:<ala>" | "tdg_secret". Sem corrida = fechada.
static func gate_closed(sim: WorldSim, tag: String) -> bool:
	if not is_run(sim):
		return true
	var run := sim.rift_run
	if tag == "tdg_seal":
		return not seal_open(sim)
	if tag == "tdg_secret":
		return not bool(run["secret_used"])
	if tag.begins_with("tdg_short:"):
		var s := tag.substr(10)
		return not (run["slots"].has(s) and bool(run["slots"][s]["dead"]))
	return false

## Liga/apaga o objeto secreto e refaz as portas (depois de qualquer mudança de vaga).
static func _refresh(sim: WorldSim) -> void:
	var run := sim.rift_run
	var rid := str(run["map"])
	if not sim.maps.has(rid):
		return
	var m: Dictionary = sim.maps[rid]
	var lit := wings_dead(run) >= MapsCatalog.THEME_DG_WINGS.size() and not bool(run["secret_used"])
	for node in m.get("gather", []):
		if node.has("secret"):
			node["ready_at"] = 0.0 if lit else INF
	MapGeometry.sync_stage(sim, m)

## Abate na instância (WorldSim._kill).
static func on_kill(sim: WorldSim, mob: SimEntity) -> void:
	var run := sim.rift_run
	if not is_run(sim) or mob.map_id != str(run["map"]) or mob.monster_def == null:
		return
	if bool(run.get("big", false)):
		DungeonEventSystem.on_kill(sim, mob)
	var mid := ShiftSystem.base_def(mob).id if mob.shift_base != null else mob.monster_def.id
	if not run["slot_of"].has(mid):
		return
	InstanceSystem.boss_down(sim, mid, mob.monster_def.name)
	run["dead_ids"][mid] = true
	var s := str(run["slot_of"][mid])
	if (run["slots"][s]["ids"] as Array).all(func(x): return run["dead_ids"].has(str(x))):
		slot_down(sim, s)

## A vaga `s` caiu (uma vez): atalho, selo, objeto secreto, prêmios.
static func slot_down(sim: WorldSim, s: String) -> void:
	var run := sim.rift_run
	if not is_run(sim) or not run["slots"].has(s) or bool(run["slots"][s]["dead"]):
		return
	run["slots"][s]["dead"] = true
	var id := str(run["tdg"])
	var was_sealed := wings_dead(run) - 1 < Balance.THEME_DG_SEAL_WINGS
	_refresh(sim)
	var p := InstanceSystem.owner_of(sim)
	if p != null and s != "final":
		BotLeaderSystem.announce_wing(sim, p)
	if s in MapsCatalog.THEME_DG_WINGS:
		var n := wings_dead(run)
		var t := "%s limpa (%d/%d): o atalho de volta se abriu." % [MapsCatalog.THEME_DG_SLOT_NAMES[s], n, MapsCatalog.THEME_DG_WINGS.size()]
		if was_sealed and seal_open(sim):
			t += " O Selo do Salão cedeu!"
		if n == MapsCatalog.THEME_DG_WINGS.size():
			t += " Algo escondido despertou na masmorra..."
		Events.post(&"notification", t)
		Events.post(&"rift_changed", id, "shortcut")
	elif s == "final":
		run["done"] = true
		if p != null:
			final_prize(sim, p, id, str(run["difficulty"]))
		Events.post(&"rift_changed", id, "won")
	elif s == "secret" and p != null:
		secret_prize(sim, p, id, str(run["difficulty"]))

## Final vencido: 1ª vitória = lendário garantido, depois THEME_DG_LEGEND_REPEAT; Heroica = Ancestral (chance) + marca do Cofre.
## Devolve os ids dados.
static func final_prize(sim: WorldSim, p: SimEntity, id: String, dif: String) -> Array:
	var first := InstanceSystem.mark_cleared(p, id, dif)
	var out: Array = []
	if first or sim.rng.randf() < Balance.THEME_DG_LEGEND_REPEAT:
		var iid := legend_piece(sim, p, id, dif)
		if iid != "":
			out.append(iid)
	if dif == "heroic":
		if sim.rng.randf() * 100.0 < Balance.RIFT_ANCESTRAL_DROP_PCT:
			var an := AncestralSystem.set_of(p.class_def.id, p.build_id) if p.class_def != null else null
			if an != null and not (an.pieces + an.alt_pieces).is_empty():
				var apool: Array = an.pieces + an.alt_pieces
				out.append(str(apool[sim.rng.randi() % apool.size()]))
		VaultSystem.add_mark(sim, p, Balance.THEME_DG_HEROIC_PLUS, "%s · Heroica" % str(MapsCatalog.THEME_DUNGEONS[id]["name"]), false)
	for iid in out:
		p.add_item(str(iid), 1)
		if p == sim.player:
			var it: ItemDef = GameData.items[iid]
			Events.post(&"item_gained", p.id, iid, 1)
			Events.post(&"notification", "%s %s!" % ["✦ ANCESTRAL:" if it.is_ancestral() else "★ LENDÁRIO:", it.name])
	return out

## Lendário da build: Normal = o conjunto de nível mais alto até o topo da faixa; Heroica = do 60 com +THEME_DG_HEROIC_PLUS. "" = nenhum.
static func legend_piece(sim: WorldSim, p: SimEntity, id: String, dif: String) -> String:
	if p.class_def == null or p.build_id == "":
		return ""
	var sd: SetDef = null
	if dif == "heroic":
		sd = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, Balance.ACT5_SET_LEVEL))
	else:
		var top: int = (MapsCatalog.THEME_DUNGEONS[id]["levels"] as Vector2i).y
		for lv in range(top, 0, -1):
			sd = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, lv))
			if sd != null:
				break
	if sd == null:
		return ""
	var pool: Array = (sd.pieces + sd.alt_pieces).filter(func(x): return GameData.items.has(str(x)))
	if pool.is_empty():
		return ""
	var base: ItemDef = GameData.items[str(pool[sim.rng.randi() % pool.size()])]
	return GameData.plus_item(base, Balance.THEME_DG_HEROIC_PLUS).id if dif == "heroic" else base.id

## Secreto vencido: título da dificuldade (uma vez). Devolve o título dado ("" = nenhum/já tinha).
static func secret_prize(sim: WorldSim, p: SimEntity, id: String, dif: String) -> String:
	var row: Dictionary = p.dungeon60.get(id, {"normal": false, "heroic": false})
	row["secret"] = true
	p.dungeon60[id] = row
	if (ThemeDungeonsCatalog.SECRET_REWARD.get(id, {}) as Dictionary).has("dye"):      # tingimento (1ª vitória, qualquer dificuldade)
		var key := "dye:%s:%d" % [Balance.THEME_DG_DYE_KIND, Balance.THEME_DG_DYE_INDEX]
		if not p.mount_cosmetics.has(key):
			p.mount_cosmetics[key] = true
			if p == sim.player:
				Events.post(&"notification", "Tingimento de montaria: %s (aba Montaria, C)." % ThemeDungeonsCatalog.SECRET_REWARD[id]["dye"])
	var title := str((ThemeDungeonsCatalog.TITLES.get(id, {}) as Dictionary).get(dif, ""))
	var ts: Array = p.raid.get("titles", [])
	if title == "" or title in ts:
		return ""
	ts.append(title)
	p.raid["titles"] = ts
	if p == sim.player:
		Events.post(&"notification", "Título: %s." % title)
	return title

## F no objeto secreto (GatherSystem): só o jogador dono, com as 3 alas limpas. true = abriu a porta.
static func use_secret(sim: WorldSim, e: SimEntity, node: Dictionary) -> bool:
	var run := sim.rift_run
	if not is_run(sim) or e == null or e.id != int(run["player"]) or bool(run["secret_used"]) \
			or wings_dead(run) < MapsCatalog.THEME_DG_WINGS.size():
		return false
	run["secret_used"] = true
	node["ready_at"] = INF
	var id := str(run["tdg"])
	var row: Dictionary = e.dungeon60.get(id, {"normal": false, "heroic": false})
	row["secret"] = true
	e.dungeon60[id] = row
	_refresh(sim)
	var idx: int = (sim.maps[e.map_id]["gather"] as Array).find(node)
	Events.post(&"gathered", e.map_id, idx, e.id)
	Events.post(&"notification", "%s: uma passagem escondida se abriu!" % str(node.get("label", "O objeto")))
	Events.post(&"rift_changed", id, "secret")
	return true

## Portal tocado (PortalSystem.check_portals). true = o portal é de masmorra temática (a troca é daqui).
static func portal(sim: WorldSim, e: SimEntity, pt: Dictionary) -> bool:
	var id := str(pt.get("theme_dg", ""))
	if id == "":
		return false
	if e != sim.player:
		return true                          # bot não entra sozinho: o grupo vai junto quando o jogador abre
	if sim.time < e.portal_notice_at:
		return true
	e.portal_notice_at = sim.time + Balance.PORTAL_NOTICE_CD
	Events.post(&"theme_dg_door", id)         # a janela da porta escolhe a dificuldade e chama theme_dg_open
	return true

## Masmorra temática cuja porta está a até THEME_DG_DOOR_NEAR m de `e` ("" = nenhuma).
static func door_near(sim: WorldSim, e: SimEntity) -> String:
	if e == null or not sim.maps.has(e.map_id):
		return ""
	for pt: Dictionary in (sim.maps[e.map_id]["def"] as MapDef).portals:
		if pt.has("theme_dg") and (pt["pos"] as Vector3).distance_to(e.position) <= Balance.THEME_DG_DOOR_NEAR:
			return str(pt["theme_dg"])
	return ""

## Janela da porta: {id, name, act, recommended, difficulties: [{id, name, open, reason, cleared}], secret_found}.
static func door_info(_sim: WorldSim, e: SimEntity, id: String) -> Dictionary:
	if not is_theme(id):
		return {"id": id, "error": "Masmorra desconhecida."}
	var t: Dictionary = MapsCatalog.THEME_DUNGEONS[id]
	var difs: Array = []
	for d in Balance.THEME_DG_DIFFICULTIES:
		var why := difficulty_error(e, id, d)
		difs.append({"id": d, "name": DIFF_NAMES[d], "open": why == "", "reason": why, "cleared": InstanceSystem.cleared(e, id, d)})
	return {"id": id, "name": str(t["name"]), "act": int(t["act"]), "recommended": recommended(id),
		"difficulties": difs, "secret_found": secret_found(e, id), "error": ""}

## Linha do rastreador: "Alas: 2/3 · Selo aberto · Secreto: ?" ("" sem corrida temática).
static func tracker_text(sim: WorldSim) -> String:
	if not is_run(sim):
		return ""
	var run := sim.rift_run
	var sec := "✔" if bool(run["slots"]["secret"]["dead"]) and bool(run["secret_used"]) else ("aberto" if bool(run["secret_used"]) else "?")
	return "Alas: %d/%d · Selo %s · Secreto: %s" % [wings_dead(run), MapsCatalog.THEME_DG_WINGS.size(), "aberto" if seal_open(sim) else "fechado", sec]

## Estado para a UI (RiftSystem.info põe isto em "run").
static func run_info(sim: WorldSim) -> Dictionary:
	var run := sim.rift_run
	return {"theme": true, "map": str(run["map"]), "difficulty": str(run["difficulty"]), "done": bool(run["done"]),
		"tracker": tracker_text(sim), "name": str(MapsCatalog.THEME_DUNGEONS[str(run["tdg"])]["name"])}

## Nível do gradiente §4 no ponto `pos` do mapa `id`.
static func level_at(id: String, pos: Vector3) -> int:
	var lv: Vector2i = MapsCatalog.THEME_DUNGEONS[id]["levels"]
	return lv.x + floori(progress_at(id, pos) * float(lv.y - lv.x) + 0.0001)

## Progresso 0..1: as duas âncoras mais perto, interpoladas pela distância.
static func progress_at(id: String, pos: Vector3) -> float:
	var an: Array = layout(id).get("anchors", [])
	if an.is_empty():
		return 0.0
	var d1 := INF
	var d2 := INF
	var p1 := 0.0
	var p2 := 0.0
	for a in an:
		var d: float = (a[0] as Vector3).distance_to(Vector3(pos.x, 0, pos.z))
		if d < d1:
			d2 = d1
			p2 = p1
			d1 = d
			p1 = float(a[1])
		elif d < d2:
			d2 = d
			p2 = float(a[1])
	if d2 == INF or d1 + d2 <= 0.001:
		return p1
	return clampf((p1 * d2 + p2 * d1) / (d1 + d2), 0.0, 1.0)

## Monstro nascendo na instância temática (InstanceSystem.prepare). Normal: cópia no nível do gradiente (vida/ataque/defesa ×
## (1 + THEME_DG_LEVEL_STEP)^(nível novo − nível do catálogo); XP pela curva); chefe da vaga nasce no nível da vaga. Heroica: eco do 60.
static func prepare(sim: WorldSim, e: SimEntity, _m: Dictionary) -> void:
	var run := sim.rift_run
	var id := str(run["tdg"])
	var base := e.monster_def
	var slot := str(run["slot_of"].get(base.id, ""))
	var hp_k := float(Balance.THEME_DG_BOSS_HP.get(slot, 1.0)) if slot != "" else 1.0
	if str(run["difficulty"]) == "heroic":
		var d := InstanceSystem.echo_def(sim, base)
		e.monster_def = d
		e.level = d.level
		e.rift_level = 1
		var k := heroic_mults(base, d.is_boss, hp_k)
		e.rift_hp_mult = k.x
		e.rift_atk_mult = k.y
		sim._add_skills(e, d.skill_ids)
		return
	var lv := level_at(id, (layout(id)["slots"][slot] as Vector3) if slot != "" and layout(id)["slots"].has(slot) else e.position)
	var d := level_def(sim, base, lv, hp_k)
	e.monster_def = d
	e.level = d.level
	sim._add_skills(e, d.skill_ids)

## Heroica: (vida ×, ataque ×) sobre o eco do 60 = unit_mods da própria masmorra (THEME_DG_PARTY_HP/ATK, conselho, bando) ×
## THEME_DG_HEROIC (× THEME_DG_BOSS_HP da vaga = `hp_k`, × THEME_DG_HEROIC_BOSS_HP do chefe); não o DG60 da masmorra grande. A boss_probe usa a mesma conta.
static func heroic_mults(base: MonsterDef, is_boss: bool, hp_k: float) -> Vector2:
	var hk: Dictionary = Balance.THEME_DG_HEROIC
	return Vector2(float(base.unit_mods.get("hp", 1.0)) * float(hk["boss_hp" if is_boss else "pack_hp"]) * hp_k * float(Balance.THEME_DG_HEROIC_BOSS_HP.get(base.id, 1.0)),
		float(base.unit_mods.get("atk", 1.0)) * float(hk["atk"]))

## Cópia de `base` no nível `lv` (guardada na corrida; o catálogo não muda).
static func level_def(sim: WorldSim, base: MonsterDef, lv: int, hp_k: float = 1.0) -> MonsterDef:
	var cache: Dictionary = sim.rift_run.get("defs", {})
	var key := "%s|%d" % [base.id, lv]
	if cache.has(key):
		return cache[key]
	var d: MonsterDef = base.duplicate()
	var from := maxi(1, base.level)
	if lv != from:                         # passo por nível (o conteúdo vem no nível dele; o gradiente mexe ±3 níveis)
		var dl := float(lv - from)
		d.level = lv
		d.hp = roundf(base.hp * pow(1.0 + Balance.THEME_DG_LEVEL_STEP["hp"], dl))
		var ka := pow(1.0 + Balance.THEME_DG_LEVEL_STEP["atk"], dl)
		d.atk = snappedf(base.atk * ka, 0.1)
		d.matk = snappedf(base.matk * ka, 0.1)
		var kd := pow(1.0 + Balance.THEME_DG_LEVEL_STEP["def"], dl)
		d.def = snappedf(base.def * kd, 0.1)
		d.mdef = snappedf(base.mdef * kd, 0.1)
		if base.xp > 0:
			d.xp = roundi(base.xp * Balance.mob_xp(lv) / maxf(1.0, Balance.mob_xp(from)))
	d.hp = roundf(d.hp * hp_k)
	InstanceSystem.apply_boss_mods(d, (ThemeDungeonsCatalog.BOSS_MODS.get(str(sim.rift_run["tdg"]), {}) as Dictionary).get(base.id, {}), false)
	cache[key] = d
	sim.rift_run["defs"] = cache
	return d

## A cada tick com a corrida temática: o jogador saiu = fim; evento; bot de fora vai embora.
static func tick(sim: WorldSim, dt: float) -> void:
	if not is_run(sim):
		return
	if InstanceSystem.owner_left(sim):
		close(sim)
		return
	if bool(sim.rift_run.get("big", false)):
		DungeonEventSystem.tick(sim, dt)
	InstanceSystem.expel_outsiders(sim, str(sim.rift_run["map"]))

static func close(sim: WorldSim) -> void:
	var res := InstanceSystem.close(sim)
	if res.is_empty():
		return
	Events.post(&"rift_changed", str(res["map"]), "closed")

## Sair: o jogador volta para a frente do portal de entrada (fim no tick seguinte).
static func leave(sim: WorldSim, e: SimEntity) -> bool:
	if not is_run(sim):
		return false
	var back: Array = layout(str(sim.rift_run["tdg"])).get("back", [str(sim.rift_run["from_map"]), sim.rift_run["from_pos"]])
	return InstanceSystem.leave(sim, e, back)

## Lugar gravado no save (a instância não vai no save, §5): a frente do portal de entrada.
static func save_place(p: SimEntity) -> Dictionary:
	var back: Array = layout(p.map_id).get("back", [])
	if back.is_empty():
		return {"map": "city_aldara", "pos": [0.0, 0.0]}
	var at: Vector3 = back[1]
	return {"map": str(back[0]), "pos": [at.x, at.z]}

## Save que aponta para a masmorra (não deveria) volta para a frente do portal. [mapa, Vector3].
static func loaded_place(map_id: String, pos: Vector3) -> Array:
	if not is_theme(map_id):
		return [map_id, pos]
	var back: Array = layout(map_id).get("back", [])
	return back.duplicate() if not back.is_empty() else ["city_aldara", Vector3.ZERO]
