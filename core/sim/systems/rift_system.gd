class_name RiftSystem
extends RefCounted
## Fendas do 60 (GDD design/gdd/fim-de-jogo-60.md §2/§3/§8/§13, pacote E2). Instância só do grupo do jogador.
## Contrato:
## - Catálogo: MapsCatalog.RIFTS (id -> nome, masmorra de origem, Guardião). O MapDef da Fenda existe sempre em GameData.maps,
##   mas o MAPA na sim só existe com a Fenda aberta: `open` cria do zero (spawners cheios uma vez, Guardião vivo) e o fim apaga
##   (`close`: entidades e o próprio sim.maps[id]). WorldSim.load_map recusa um mapa de Fenda fora de `open`.
## - Estado: `sim.rift_run` (a Fenda aberta; fora do save) = {map, level, player, from_map, from_pos, defs (ecos por id), done,
##   quests_done (E4), t0}. Por personagem: SimEntity.rift_best (id -> maior nível aberto; save "rift" = {"best": {...}}).
## - Escala por entidade (o MonsterDef do catálogo não muda): cada monstro do mapa vira o eco do nível 60 (`echo_def`, cópia guardada
##   na corrida, F2 do papel no 60) e ganha rift_hp_mult/rift_atk_mult do nível L (`hp_mult`/`atk_mult`, Balance.RIFT_*).
## - Sem relógio (D5). Vencer = o Guardião cai: Marcas (`coins`) para o jogador e rift_best = máx(best, L+1) (L+2 com as
##   RIFT_QUESTS_FOR_BONUS missões de dentro, que são do E4: `quests_done` fica 0 até lá). Spawner da Fenda não repõe (`spent`).
## - Saída = o jogador deixa o mapa (portal rift_exit, G, troca de mapa): a Fenda acaba (sem Marcas se não venceu), os bots do grupo
##   saem junto, o mapa some. Morrer dentro renasce na entrada (`holds`/`entry_point`). Bot de fora nunca fica lá (`tick` manda embora).
## - Missões de dentro (E4, GDD §2): ao abrir, RIFT_QUESTS_DRAWN das 4 de MapsCatalog.RIFTS[id].quests são sorteadas pelo rng da sim
##   (`run.quests`: {id, type, text, count, have, done, target, shape, points, hit}); o eco de NPC na entrada as dá quando o jogador
##   chega a RIFT_ECHO_NEAR m (`run.given`; antes disso nada conta). kill = alvos nascem nos pontos (`target`, conta pela forma base);
##   collect = peça por abate (fora chefes) com chance RIFT_COLLECT_DROP; reach = o jogador a RIFT_REACH_NEAR m de cada ponto;
##   use = objeto no m["gather"] com a chave `rift` (= índice da missão), F só do jogador (`use_object`; bots nunca interagem, §5).
##   Não vão para o diário (só a corrida); `quests_done` paga RIFT_QUEST_COINS cada na vitória e as 3 abrem L+2.
## - Selo do Guardião: colisores `rift_seal` do MapDef (MapGeometry.stage_on) valem até o 1º chefe (RIFTS.boss) cair E
##   RIFT_SEAL_QUESTS missões estarem feitas (`run.seal_open`, evento rift_changed(id, "seal"); o RiftView apaga a barreira).
## Ex.: `RiftSystem.open_error(sim, p, "rift_velthar", 3)`; `RiftSystem.open(sim, p, "rift_velthar", 3)`; `RiftSystem.leave(sim, p)`.

## O mapa `map_id` é uma Fenda do catálogo.
static func is_rift(map_id: String) -> bool:
	return MapsCatalog.RIFTS.has(map_id)

## Maior nível aberto de `rid` para `e` (1 = sempre aberto).
static func best(e: SimEntity, rid: String) -> int:
	return maxi(1, int(e.rift_best.get(rid, 1))) if e != null else 1

## Vida × do nível L (L >= 1). Ex.: hp_mult(10) ≈ 5,34.
static func hp_mult(level: int) -> float:
	return Balance.RIFT_HP_BASE * pow(Balance.RIFT_HP_GROWTH, maxi(1, level) - 1)

## Ataque × do nível L. Ex.: atk_mult(10) ≈ 2,2.
static func atk_mult(level: int) -> float:
	return Balance.RIFT_ATK_BASE * pow(Balance.RIFT_ATK_GROWTH, maxi(1, level) - 1)

## XP × de abate de um monstro da Fenda (1 fora dela).
static func xp_mult(mob: SimEntity) -> float:
	return 1.0 + Balance.RIFT_XP_MULT_PER_LEVEL * mob.rift_level if mob != null and mob.rift_level > 0 else 1.0

## Marcas por vitória no nível L com `quests` missões de dentro feitas (8 + 2L + 3 por missão).
static func coins(level: int, quests: int = 0) -> int:
	return Balance.RIFT_COINS_BASE + Balance.RIFT_COINS_PER_LEVEL * level + Balance.RIFT_QUEST_COINS * maxi(0, quests)

## Nível que a vitória abre: L+1, ou L+2 com todas as missões de dentro (E4).
static func next_level(level: int, quests: int = 0) -> int:
	return level + (2 if quests >= Balance.RIFT_QUESTS_FOR_BONUS else 1)

## A Fenda aberta ({} = nenhuma).
static func run_of(sim: WorldSim) -> Dictionary:
	return sim.rift_run

## `e` está dentro da Fenda aberta (vivo ou morto): renasce na entrada, não na cidade.
static func holds(sim: WorldSim, e: SimEntity) -> bool:
	return e != null and not sim.rift_run.is_empty() and e.map_id == str(sim.rift_run["map"]) and sim.maps.has(e.map_id)

## Bot/personagem que pode estar no mapa `map_id` (catchup do grupo): fora de Fenda sempre; na Fenda só o jogador e o grupo dele.
static func admits(sim: WorldSim, map_id: String, e: SimEntity) -> bool:
	if not is_rift(map_id):
		return true
	if sim.rift_run.is_empty() or str(sim.rift_run["map"]) != map_id or sim.player == null:
		return false
	return e == sim.player or sim.same_party(e, sim.player)

## Entrada da Fenda (renascer, chegada).
static func entry_point(sim: WorldSim, map_id: String) -> Vector3:
	var def: MapDef = GameData.maps.get(map_id)
	return def.spawn_point if def != null else Vector3.ZERO

## Por que `e` não pode abrir a Fenda `rid` no nível `level` ("" = pode). Ordem: acesso (60 + missão final), Pedra perto, nível.
static func open_error(sim: WorldSim, e: SimEntity, rid: String, level: int) -> String:
	var why := access_error(e)
	if why != "":
		return why
	if not is_rift(rid):
		return "Fenda desconhecida."
	if not sim.rift_run.is_empty():
		return "Já há uma Fenda aberta."
	if not e.is_alive():
		return "Não dá agora."
	if stone_near(sim, e) == null:
		return "Toque a Pedra das Fendas, na praça da Concórdia."
	if level < 1:
		return "Nível inválido."
	var b := best(e, rid)
	if level > b and not AncestralSystem.key_opens(e, rid, level):          # E5: a Chave da Fenda abre acima do aberto
		return "Abra o nível %d antes (o maior aberto é o %d)." % [level - 1, b]
	return ""

## Acesso às Fendas (AC1): nível 60 e o epílogo do Ato V feito. "" = liberado.
static func access_error(e: SimEntity) -> String:
	if e == null:
		return "Não dá agora."
	if e.level < Balance.RIFT_LEVEL:
		return "As Fendas só se abrem para quem chegou ao nível %d." % Balance.RIFT_LEVEL
	if not (MapsCatalog.ACT5_END_QUEST in e.quests_completed):
		var q: QuestDef = GameData.quests.get(MapsCatalog.ACT5_END_QUEST)
		return "Termine a história da Concórdia antes (%s)." % (q.coded_title() if q != null else MapsCatalog.ACT5_END_QUEST)
	return ""

## Pedra das Fendas (NPC de papel Balance.RIFT_NPC_ROLE) a até RIFT_STONE_NEAR m de `e`; null = longe.
static func stone_near(sim: WorldSim, e: SimEntity) -> SimEntity:
	if not sim.maps.has(e.map_id):
		return null
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.NPC and str(o.npc_data.get("role", "")) == Balance.RIFT_NPC_ROLE \
				and o.position.distance_to(e.position) <= Balance.RIFT_STONE_NEAR:
			return o
	return null

## Abre a Fenda `rid` no nível `level` para `e` (o jogador) e leva o grupo para a entrada. "" = abriu; senão o motivo.
static func open(sim: WorldSim, e: SimEntity, rid: String, level: int) -> String:
	var why := open_error(sim, e, rid, level)
	if why != "":
		return why
	AncestralSystem.spend_key(e, rid, level)          # E5: nível acima do aberto = gasta a Chave
	start(sim, e, rid, level)
	return ""

## Abre sem conferir o acesso (sondas/testes e `open`). Devolve o estado da corrida.
static func start(sim: WorldSim, e: SimEntity, rid: String, level: int) -> Dictionary:
	var def: MapDef = GameData.maps.get(rid)
	if def == null:
		return {}
	if sim.maps.has(rid):
		_remove_map(sim, rid)                   # sobra de outra corrida (ou do "carregar tudo" dos testes): do zero
	sim.rift_run = {"map": rid, "level": maxi(1, level), "player": e.id, "from_map": e.map_id, "from_pos": e.position,
		"defs": {}, "done": false, "quests_done": 0, "t0": sim.time, "quests": [], "given": false, "seal_open": false, "boss_down": false}
	var m: Dictionary = sim.load_map(def)
	m["rift"] = int(sim.rift_run["level"])
	_fill(sim, m)
	_draw_quests(sim, m, rid)
	_take_lead(sim, e)
	var entry := entry_point(sim, rid)
	var members: Array = [e]
	for o: SimEntity in PartySystem.party_members(sim, e):
		if o != e and o.kind == SimEntity.Kind.BOT and o.is_alive():
			members.append(o)                   # morto renasce em casa e o party_catchup traz (admits)
	var i := 0
	for o: SimEntity in members:
		if o.mounted:
			sim.dismount(o)
		o.recall_left = 0.0
		var a := TAU * float(i) / maxf(1.0, float(members.size()))
		var at := entry if i == 0 else entry + Vector3(cos(a), 0.0, sin(a)) * 1.8
		PortalSystem.change_map(sim, o, rid, MapGeometry.random_walkable(sim, def, at, 0.6) if i > 0 else at)
		i += 1
	var g: MonsterDef = GameData.monsters.get(str(MapsCatalog.RIFTS[rid]["guardian"]))
	Events.post(&"notification", "%s, nível %d: derrube o Guardião (%s)." % [def.name, int(sim.rift_run["level"]), g.name if g else "?"])
	Events.post(&"rift_changed", rid, "open")
	return sim.rift_run

## O jogador lidera o grupo dentro da Fenda (o bot líder levaria o grupo para caçar fora).
static func _take_lead(sim: WorldSim, e: SimEntity) -> void:
	var p := PartySystem.party_of(sim, e)
	if not p.is_empty() and int(p["leader"]) != e.id:
		p["leader"] = e.id
		Events.post(&"party_changed", p["id"])

## Quantos nascem de um spawner da Fenda: monstro comum × Balance.RIFT_SPAWN_MULT (densidade da calibração E6, GDD §3);
## chefe/elite fica no número do mapa. Ex.: spawn_count(cavaleiro, 2) = 4 com o multiplicador 2.
static func spawn_count(mdef: MonsterDef, n: int) -> int:
	if mdef == null or mdef.is_boss or n <= 0:
		return maxi(0, n)
	return maxi(1, roundi(float(n) * Balance.RIFT_SPAWN_MULT))

## Spawners cheios de uma vez e gastos (não repõem: a Fenda limpa fica limpa).
static func _fill(sim: WorldSim, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	for sp: Dictionary in m["spawners"]:
		var sdef: Dictionary = sp["def"]
		sp["spent"] = true
		sp["primed"] = true
		if not WorldState.active(sim, sdef):
			continue
		var mdef: MonsterDef = GameData.monsters.get(str(sdef.get("monster_id", "")))
		if mdef == null:
			continue
		for k in spawn_count(mdef, int(sdef.get("count", 1))):
			var pos := MapGeometry.random_walkable(sim, def, sdef["pos"], float(sdef.get("radius", 6.0)))
			var mob := sim.spawn_monster(mdef, def.id, pos, sp)
			if sdef.has("route"):
				mob.patrol_route = sdef["route"]

## Monstro nascendo no mapa da Fenda (WorldSim.spawn_monster, antes do recompute): vira o eco do 60 com a escala do nível.
## Vale para lacaios de chefe e elites também (tudo que nasce lá dentro).
static func prepare(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	var lv := int(m.get("rift", 0))
	if lv <= 0 or sim.rift_run.is_empty():
		return
	var src_id := e.monster_def.id
	var d := echo_def(sim, e.monster_def)
	e.monster_def = d
	e.level = d.level
	e.rift_level = lv
	e.rift_hp_mult = hp_mult_for(src_id, d.is_boss, lv)
	e.rift_atk_mult = atk_mult(lv)

## Multiplicador de vida de UM monstro da Fenda no nível L: hp_mult(L) × RIFT_BOSS_HP (chefe) × RIFT_ECHO_HP[id] (raide).
## Ex.: hp_mult_for("lich_king", true, 1) = hp_mult(1) × 0,5.
static func hp_mult_for(monster_id: String, is_boss: bool, level: int) -> float:
	return hp_mult(level) * echo_hp(monster_id) * (Balance.RIFT_BOSS_HP if is_boss else 1.0)

## Vida extra do eco de um monstro de raide (Balance.RIFT_ECHO_HP; 1 = como os outros). Ex.: echo_hp("boss_sylvare_echo") = 0,4.
static func echo_hp(monster_id: String) -> float:
	return float(Balance.RIFT_ECHO_HP.get(monster_id, 1.0))

## Eco do nível 60 de `base` (cópia guardada na corrida; o catálogo não muda): HP/ATK/DEF/MDEF pela F2 do papel no 60
## (stat_role; sem papel: chefe/elite/comum), MATK na mesma proporção do ATK de origem, XP na proporção do monstro comum.
static func echo_def(sim: WorldSim, base: MonsterDef) -> MonsterDef:
	var cache: Dictionary = sim.rift_run.get("defs", {})
	if cache.has(base.id):
		return cache[base.id]
	var d: MonsterDef = base.duplicate()
	var role := base.stat_role
	if role == "" or not Balance.HORDE_ANCHOR30.has(role):
		role = "chefe" if base.is_boss else ("elite" if base.elite_of != "" else "comum")
	var lv := Balance.RIFT_LEVEL
	d.level = lv
	d.hp = roundf(Balance.horde_stat(role, "hp", lv))
	d.atk = snappedf(Balance.horde_stat(role, "atk", lv), 0.1)
	d.matk = snappedf(d.atk * base.matk / base.atk, 0.1) if base.matk > 0.0 and base.atk > 0.0 else base.matk
	d.def = snappedf(Balance.horde_stat(role, "def", lv), 0.1)
	d.mdef = snappedf(Balance.horde_stat(role, "mdef", lv), 0.1)
	if base.xp > 0:
		d.xp = roundi(base.xp * Balance.mob_xp(lv) / Balance.mob_xp(maxi(1, base.level)))
	# Fúria por tempo (berserk_after) é relógio de raide: com a vida × RIFT_HP_* a luta passa do tempo e o chefe vira ×20/×5
	# para sempre (Eco de Amarante, Durgash). D5 = sem relógio: na Fenda o tempo × RIFT_BERSERK_TIME_MULT (0 = sem fúria).
	d.berserk_after = base.berserk_after * Balance.RIFT_BERSERK_TIME_MULT
	var def: MapDef = GameData.maps.get(str(sim.rift_run.get("map", "")))
	var shift: Variant = def.rift_layout.get("abs_shift", {}).get(base.id) if def != null else null
	if shift is Vector3:                    # pontos ABSOLUTOS do mapa de origem (lacaios da Mãe-Ninho): levados ao salão da Fenda
		d.phases = shift_phases(base.phases, shift)
	cache[base.id] = d
	sim.rift_run["defs"] = cache
	return d

## Cópia das fases com os pontos `at` das invocações `abs` somados a `shift` (o MonsterDef do catálogo não muda).
static func shift_phases(phases: Array, shift: Vector3) -> Array:
	var out: Array = phases.duplicate(true)
	for ph in out:
		var sm: Variant = (ph as Dictionary).get("summon")
		if sm is Dictionary and bool((sm as Dictionary).get("abs", false)):
			sm["at"] = ((sm as Dictionary).get("at", []) as Array).map(func(q): return [float(q[0]) + shift.x, float(q[1]) + shift.z])
	return out

## Abate no mapa da Fenda (WorldSim._kill): o Guardião caiu = vitória.
static func on_kill(sim: WorldSim, mob: SimEntity) -> void:
	var run := sim.rift_run
	if run.is_empty() or mob.map_id != str(run["map"]) or bool(run["done"]) or mob.monster_def == null:
		return
	var r: Dictionary = MapsCatalog.RIFTS[str(run["map"])]
	var mid := ShiftSystem.base_def(mob).id if mob.shift_base != null else mob.monster_def.id
	if mid == str(r["boss"]) and not bool(run["boss_down"]):
		run["boss_down"] = true
		Events.post(&"notification", "%s caiu. %s" % [mob.monster_def.name, _seal_hint(sim)])
		_check_seal(sim)
	if bool(run["given"]):
		var quests: Array = run["quests"]
		for i in quests.size():
			var q: Dictionary = quests[i]
			if bool(q["done"]):
				continue
			if str(q["type"]) == "kill" and str(q["target"]) == mid:
				progress(sim, i, 1)
			elif str(q["type"]) == "collect" and not mob.monster_def.is_boss and sim.rng.randf() < Balance.RIFT_COLLECT_DROP:
				progress(sim, i, 1)
	if mid != str(r["guardian"]):
		return
	win(sim)

## Sorteia as missões da corrida (rng da sim: determinístico) e põe no mapa o que elas pedem: alvos (kill), objetos (use), pontos (reach).
static func _draw_quests(sim: WorldSim, m: Dictionary, rid: String) -> void:
	var r: Dictionary = MapsCatalog.RIFTS[rid]
	var def: MapDef = m["def"]
	var all: Array = r.get("quests", [])
	var order: Array = range(all.size())
	_shuffle(sim, order)
	var objects: Array = def.rift_layout.get("objects", [])
	if objects.is_empty():
		objects = [def.spawn_point]
	var out: Array = []
	var taken := {}                            # pontos já usados por uma missão desta corrida
	for k in mini(Balance.RIFT_QUESTS_DRAWN, order.size()):
		var src: Dictionary = all[int(order[k])]
		var q := {"id": str(src["id"]), "type": str(src["type"]), "text": str(src["text"]), "count": int(src["count"]), "have": 0,
			"done": false, "target": str(src.get("target", "")), "shape": str(src.get("shape", "")), "points": [], "hit": []}
		var qi := out.size()
		out.append(q)
		if q["type"] == "collect":
			continue
		var pts := _pick_points(sim, def, objects, int(q["count"]), taken)
		q["points"] = pts
		match str(q["type"]):
			"kill":
				var mdef: MonsterDef = GameData.monsters.get(str(q["target"]))
				if mdef == null:
					continue
				for p: Vector3 in pts:
					sim.spawn_monster(mdef, rid, MapGeometry.random_walkable(sim, def, p, Balance.RIFT_KILL_SPAWN_R))
			"use":
				var g: Array = m.get("gather", [])
				for p: Vector3 in pts:
					g.append({"item": "", "kind": q["shape"], "pos": p, "ready_at": INF, "min": 0, "max": 0, "rift": qi, "label": q["text"]})
				m["gather"] = g
			"reach":
				q["hit"] = pts.map(func(_p): return false)
	sim.rift_run["quests"] = out

## Fisher-Yates com o rng da sim.
static func _shuffle(sim: WorldSim, a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := sim.rng.randi_range(0, i)
		var t: Variant = a[i]
		a[i] = a[j]
		a[j] = t

## `n` pontos andáveis a partir dos objetos do mapa. `taken` (índice do objeto -> true) vale para a corrida inteira: duas missões
## nunca usam o mesmo ponto enquanto houver ponto livre (dois objetos no mesmo lugar = o F pegava o da outra missão).
## Acabaram os livres: volta à lista, mais longe do centro (5 m).
static func _pick_points(sim: WorldSim, def: MapDef, objects: Array, n: int, taken: Dictionary) -> Array:
	var order: Array = range(objects.size())
	_shuffle(sim, order)
	var free: Array = order.filter(func(k): return not taken.has(k))
	var out: Array = []
	for i in n:
		var k: int = int(free[i]) if i < free.size() else int(order[(i - free.size()) % order.size()])
		var c: Vector3 = objects[k]
		out.append(MapGeometry.random_walkable(sim, def, c, 2.0 if i < free.size() else 5.0))
		taken[k] = true
	return out

## +n numa missão de dentro (só depois do eco dar as missões). Feita = aviso, `quests_done`, e o selo pode abrir.
static func progress(sim: WorldSim, qi: int, n: int) -> void:
	var run := sim.rift_run
	if run.is_empty() or not bool(run["given"]) or qi < 0 or qi >= (run["quests"] as Array).size():
		return
	var q: Dictionary = run["quests"][qi]
	if bool(q["done"]):
		return
	q["have"] = mini(int(q["count"]), int(q["have"]) + n)
	var rid := str(run["map"])
	if int(q["have"]) >= int(q["count"]):
		q["done"] = true
		run["quests_done"] = int(run["quests_done"]) + 1
		Events.post(&"notification", "Missão da Fenda cumprida: %s (+%d Marcas na vitória)." % [q["text"], Balance.RIFT_QUEST_COINS])
		_check_seal(sim)
	elif str(q["type"]) == "collect":
		Events.post(&"notification", "%s: %d/%d" % [q["text"], int(q["have"]), int(q["count"])])
	Events.post(&"rift_changed", rid, "quest")

## O eco da entrada dá as missões: objetos passam a valer.
static func _give(sim: WorldSim) -> void:
	var run := sim.rift_run
	run["given"] = true
	var rid := str(run["map"])
	for node in sim.maps[rid].get("gather", []):
		if node.has("rift"):
			node["ready_at"] = 0.0
	var r: Dictionary = MapsCatalog.RIFTS[rid]
	Events.post(&"notification", "%s: \"%s\" (%d missões no rastreador)" % [str(r["echo"]), " · ".join((run["quests"] as Array).map(func(q): return str(q["text"]))), (run["quests"] as Array).size()])
	Events.post(&"rift_changed", rid, "given")

## Objeto de missão usado (GatherSystem.update_gather, F do jogador). Bots nunca: só o jogador da corrida.
static func use_object(sim: WorldSim, e: SimEntity, node: Dictionary) -> bool:
	var run := sim.rift_run
	if run.is_empty() or e == null or e.id != int(run["player"]) or not bool(run["given"]) or float(node.get("ready_at", 0.0)) > sim.time:
		return false
	node["ready_at"] = INF
	var idx: int = (sim.maps[e.map_id]["gather"] as Array).find(node)
	Events.post(&"gathered", e.map_id, idx, e.id)
	progress(sim, int(node["rift"]), 1)
	return true

## O selo do Guardião está aberto (sem Fenda = fechado).
static func seal_open(sim: WorldSim) -> bool:
	return not sim.rift_run.is_empty() and bool(sim.rift_run.get("seal_open", false))

## O que falta para o selo (texto do aviso / rastreador).
static func _seal_hint(sim: WorldSim) -> String:
	var run := sim.rift_run
	if bool(run.get("seal_open", false)):
		return "O salão do Guardião está aberto."
	var need := maxi(0, Balance.RIFT_SEAL_QUESTS - int(run["quests_done"]))
	if not bool(run["boss_down"]):
		var b: MonsterDef = GameData.monsters.get(str(MapsCatalog.RIFTS[str(run["map"])]["boss"]))
		return "O selo do Guardião pede %s%s." % [b.name if b else "o 1º chefe", (" e mais %d missões" % need) if need > 0 else ""]
	return "O selo do Guardião pede mais %d missões." % need if need > 0 else ""

## 1º chefe caído e RIFT_SEAL_QUESTS missões feitas: o selo abre (colisão sai na hora).
static func _check_seal(sim: WorldSim) -> void:
	var run := sim.rift_run
	if run.is_empty() or bool(run["seal_open"]) or not bool(run["boss_down"]) or int(run["quests_done"]) < Balance.RIFT_SEAL_QUESTS:
		if not run.is_empty() and not bool(run["seal_open"]) and int(run["quests_done"]) >= Balance.RIFT_SEAL_QUESTS and not bool(run["boss_down"]):
			Events.post(&"notification", _seal_hint(sim))
		return
	run["seal_open"] = true
	var rid := str(run["map"])
	if sim.maps.has(rid):
		MapGeometry.sync_stage(sim, sim.maps[rid])
	Events.post(&"notification", "O selo se quebrou: o salão do Guardião está aberto!")
	Events.post(&"rift_changed", rid, "seal")

## Linhas do rastreador: [{text, have, count, done}] (vazio antes do eco dar as missões).
static func quest_rows(sim: WorldSim) -> Array:
	var run := sim.rift_run
	if run.is_empty() or not bool(run.get("given", false)):
		return []
	return (run["quests"] as Array).map(func(q): return {"text": q["text"], "have": int(q["have"]), "count": int(q["count"]), "done": bool(q["done"]), "type": q["type"]})

## Vitória: Marcas e o próximo nível aberto (D5: sem relógio). Devolve as Marcas dadas.
static func win(sim: WorldSim) -> int:
	var run := sim.rift_run
	if run.is_empty() or bool(run["done"]):
		return 0
	run["done"] = true
	var p: SimEntity = sim.entities.get(int(run["player"]))
	if p == null:
		return 0
	var rid := str(run["map"])
	var lv := int(run["level"])
	var q := int(run.get("quests_done", 0))
	var n := coins(lv, q)
	p.add_item("rift_mark", n)
	var nx := next_level(lv, q)
	var opened := nx > best(p, rid)
	if opened:
		p.rift_best[rid] = nx
	AncestralSystem.guardian_drop(sim, p, lv)          # E5: peça do Ato V (1-4) ou Ancestral (10+, chance)
	var it: ItemDef = GameData.items.get("rift_mark")
	Events.post(&"notification", "Fenda vencida! +%d %s.%s" % [n, it.name if it else "Marcas", (" Nível %d aberto." % nx) if opened else ""])
	Events.post(&"rift_changed", rid, "won")
	return n

## Sair da Fenda: o jogador volta para a frente da Pedra (o fim acontece no tick seguinte, `close`).
static func leave(sim: WorldSim, e: SimEntity) -> bool:
	if not holds(sim, e):
		return false
	var ex := MapsCatalog.rift_exit_place()
	sim._pending_map_changes.append({"e": e, "map": str(ex[0]), "pos": ex[1]})
	return true

## A cada tick (WorldSim.tick, só com Fenda aberta): o jogador saiu = fim; bot de fora no mapa = vai embora.
static func tick(sim: WorldSim, _dt: float) -> void:
	var run := sim.rift_run
	if run.is_empty():
		return
	var rid := str(run["map"])
	var p: SimEntity = sim.entities.get(int(run["player"]))
	if p == null or p.map_id != rid or not sim.maps.has(rid):
		close(sim, "left")
		return
	if p.is_alive():
		_track(sim, p, rid)
	for o: SimEntity in sim.maps[rid]["entities"]:          # poucos no mapa (só o grupo + monstros): todo tick, sem alocar
		if o.kind == SimEntity.Kind.BOT and not admits(sim, rid, o):
			var home := PortalSystem.home_of(o, sim)
			sim._pending_map_changes.append({"e": o, "map": home["map"], "pos": home["pos"]})

## Eco (dá as missões ao chegar perto) e pontos de "ache/limpe" (só o jogador).
static func _track(sim: WorldSim, p: SimEntity, rid: String) -> void:
	var run := sim.rift_run
	var def: MapDef = sim.maps[rid]["def"]
	if not bool(run["given"]):
		var echo: Array = def.rift_layout.get("echo", [])
		if echo.is_empty() or p.position.distance_to(echo[0]) <= Balance.RIFT_ECHO_NEAR:
			_give(sim)
		return
	var quests: Array = run["quests"]
	for i in quests.size():
		var q: Dictionary = quests[i]
		if str(q["type"]) != "reach" or bool(q["done"]):
			continue
		var pts: Array = q["points"]
		var hit: Array = q["hit"]
		for k in pts.size():
			if not bool(hit[k]) and p.position.distance_to(pts[k]) <= Balance.RIFT_REACH_NEAR:
				hit[k] = true
				progress(sim, i, 1)

## Fim da Fenda: quem sobrou lá dentro sai (bots do grupo para perto do jogador; outros para casa), o resto some e o mapa é
## apagado. `why` = "left" (o jogador saiu) | "reset".
static func close(sim: WorldSim, why: String = "left") -> void:
	var run := sim.rift_run
	if run.is_empty():
		return
	var rid := str(run["map"])
	var p: SimEntity = sim.entities.get(int(run["player"]))
	var won := bool(run["done"])
	sim.rift_run = {}
	if sim.maps.has(rid):
		for o: SimEntity in (sim.maps[rid]["entities"] as Array).duplicate():
			if not o.is_character() or o == p:
				continue
			if p != null and sim.same_party(o, p) and sim.maps.has(p.map_id):
				if not o.is_alive():
					o.hp = o.stats.max_hp * Balance.RESPAWN_SHARE
					o.set_state(SimEntity.State.IDLE)
				PortalSystem.change_map(sim, o, p.map_id, MapGeometry.random_walkable(sim, sim.maps[p.map_id]["def"], p.position, 2.0))
			else:
				var home := PortalSystem.home_of(o, sim)
				if not o.is_alive():
					o.hp = o.stats.max_hp * Balance.RESPAWN_SHARE
					o.set_state(SimEntity.State.IDLE)
				PortalSystem.change_map(sim, o, home["map"], home["pos"])
		_remove_map(sim, rid)
	if why == "left" and not won and p != null and p == sim.player:
		Events.post(&"notification", "Você saiu da Fenda: ela se fechou sem Marcas.")
	Events.post(&"rift_changed", rid, "closed")

## Apaga o mapa da sim: despawn de tudo que está nele e sim.maps.erase.
static func _remove_map(sim: WorldSim, rid: String) -> void:
	if not sim.maps.has(rid):
		return
	for o: SimEntity in (sim.maps[rid]["entities"] as Array).duplicate():
		sim.despawn(o)
	sim._pending_map_changes = sim._pending_map_changes.filter(func(ch: Dictionary): return str(ch["map"]) != rid)
	sim.maps.erase(rid)

## Lugar gravado no save (a Fenda em andamento não vai no save, §8): dentro dela = a frente da Pedra.
static func save_place(p: SimEntity) -> Dictionary:
	var ex := MapsCatalog.rift_exit_place()
	var at: Vector3 = ex[1]
	return {"map": str(ex[0]), "pos": [at.x, at.z]}

## Save que aponta para uma Fenda (não deveria: save_place) volta para a Concórdia. [mapa, Vector3].
static func loaded_place(map_id: String, pos: Vector3) -> Array:
	if not is_rift(map_id):
		return [map_id, pos]
	var ex := MapsCatalog.rift_exit_place()
	return [str(ex[0]), ex[1]]

## Campo opcional `rift` do save.
static func to_save(e: SimEntity) -> Dictionary:
	return {"best": e.rift_best.duplicate()}

static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.rift_best = {}
	var r: Variant = d.get("rift", {})
	if not (r is Dictionary):
		return
	var b: Variant = (r as Dictionary).get("best", {})
	if not (b is Dictionary):
		return
	for k in b:
		if is_rift(str(k)) and int(b[k]) > 1:
			e.rift_best[str(k)] = int(b[k])

## Janela da Pedra: {"error": acesso, "rifts": [{id, name, short, act, best, guardian}], "run": {map, level, done} ou {}}.
static func info(sim: WorldSim, e: SimEntity) -> Dictionary:
	var rows: Array = []
	for rid in MapsCatalog.RIFTS:
		var r: Dictionary = MapsCatalog.RIFTS[rid]
		var g: MonsterDef = GameData.monsters.get(str(r["guardian"]))
		rows.append({"id": rid, "name": str(r["name"]), "short": str(r["short"]), "act": int(r["act"]), "best": best(e, rid),
			"guardian": g.name if g else ""})
	var run := {}
	if not sim.rift_run.is_empty():
		run = {"map": str(sim.rift_run["map"]), "level": int(sim.rift_run["level"]), "done": bool(sim.rift_run["done"]),
			"quests": quest_rows(sim), "quests_done": int(sim.rift_run["quests_done"]), "seal_open": bool(sim.rift_run["seal_open"]),
			"boss_down": bool(sim.rift_run["boss_down"]), "seal_hint": _seal_hint(sim)}
	return {"error": access_error(e), "rifts": rows, "run": run}
