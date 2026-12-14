extends Node
## Sonda da masmorra grande do 60 (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §7 e §11 M0): um grupo de 5 bots no nível 60
## (sem jogador; o 1º do --comp é o líder) corre a masmorra de laboratório inteira na sim, sem tela.
##   godot --headless --path . tools/tests/dungeon_probe.tscn -- --dg=dg60_spike [--trials=3] [--level=60]
##       [--comp=paladin:guardiao,bishop:sacerdote,berserker:,elementalist:,ranger:] [--seed=1] [--minutes=60]
##       [--no_bot_dungeon] [--verbose] [--dt=0.0166667] [--diff=normal|base|heroic|mythic] [--mythic_level=L]
## Masmorra Temática (--dg=dg_frost_abbey ...): abre pela ThemeDungeonSystem.start (normal/heroic); passe --level da faixa (ex. 25).
## --diff=mythic (só com Fenda do catálogo): Mítica no nível --mythic_level (padrão 1) com os afixos (AffixSystem); linha AFFIX por corrida.
## --diff=normal (padrão): vida × Balance.DG60_NORMAL por entidade (bando pack_hp, chefe boss_hp; pelo rift_hp_mult, como a Fenda);
##   base = ×1 (como antes da decisão de 2026-12-08), para comparar.
## O mapa vem de data/zones/<dg>.json como mapa de laboratório (FORA do MapsCatalog, registrado só na sim): contagem dos spawners
## como no JSON (sem SPAWN_COUNT_MULT), enchidos uma vez e `spent` (não renascem, como a Fenda). Morto renasce na entrada
## (a sonda faz o que o M1 fará; sem isso o bot iria para a cidade).
## --no_bot_dungeon (A/B): BotDungeon desligado; o líder é o RouteLead da sonda = "jogador" que anda a rota até o próximo
## objetivo e briga com tudo a até ENGAGE m (o comportamento de hoje: segue, luta com o que der aggro).
## Linha TRIAL por corrida e no fim DGPROBE (média): tempo até o chefe final, trechos (bando/chefe: desde que vira o atual até
## morrer; `luta` = desde que acordou), wipes, mortes, FLAG_MULTI (2º objetivo acordou com outro em luta por DECISÃO de bot:
## o monstro apanhou de alguém do grupo, ou o alvo dele estava dentro do aggro dele perto de casa = o bot entrou), MULTI_ANY
## (todos os casos, inclusive monstro que veio sozinho), FLAG_STUCK (bot que devia andar e ficou < 1,5 m em 10 s, fora de luta),
## ms/tick média e p95 (só este mapa carregado: é o único que roda) e entidades.

const ENGAGE := 14.0
const DEFAULT_COMP := ["paladin:guardiao", "bishop:sacerdote", "berserker:", "elementalist:", "ranger:"]
const REVIVE_AT := 4.5           # s morto: renasce na entrada antes do respawn da sim (5 s, que mandaria para a cidade)
const STUCK_S := 10
const STUCK_M := 1.5

var _verbose := false
var _dt := 1.0 / 60.0
var _diff := "normal"
var _mlevel := 1                       # --mythic_level: nível L da Mítica (afixos)
var _real := false                     # --dg=<Fenda do catálogo com bloco dungeon>: RiftSystem.start (portas, evento, dificuldade)
var _verbose_multi := true
var _hits := {}                        # id do membro -> últimos golpes levados ("tipo:quanto:de")
var _dmg := {}                         # objetivo -> {tipo de dano: soma levada pelo grupo}
var _obj_name := "-"
var _every := 60                       # --every=<s>: linha de estado do --verbose a cada N s
var _trace_name := ""                  # --trace=<nome>:<t0>:<t1> = posição/fase/comando do bot a cada 0,25 s nessa janela
var _trace_t0 := 0.0
var _trace_t1 := 0.0

## Líder do A/B (--no_bot_dungeon): anda a rota até o próximo objetivo vivo e luta com o que estiver perto (como o jogador).
class RouteLead extends BotBrain:
	var goal_text := ""
	func _think(e: SimEntity, sim, m: Dictionary, dt: float) -> InputCommand:
		var cmd := InputCommand.new()
		portal_via = ""
		timer -= dt; block_timer -= dt; flee_timer -= dt; tank_t -= dt; place_cool -= dt; focus_t -= dt
		think_dt = dt
		cur_def = m["def"]
		cur_sim = sim
		cmd.aim = e.position + e.forward() * 2.0
		if e.hp < e.stats.max_hp * 0.4 and e.potion_cds[0] <= 0.0 and _has_potion(e, 0):
			cmd.potion_slot = 0
			return cmd
		var members: Array = sim.party_members(e)
		if _soak_move(e, sim, m, cmd) or _sig_move(e, sim, m, cmd) or _evade_boss(e, sim, m, cmd) or _heal_party(e, sim, members, cmd, dt) or _taunt_party(e, sim, m, members, cmd):
			return cmd
		var mob := _sticky(e, m, ENGAGE)
		if mob == null:
			var bd := INF
			for o: SimEntity in m["entities"]:
				if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or not o.is_hostile_to(e):
					continue
				var d := e.position.distance_to(o.position)
				if d < ENGAGE and d < bd and MapGeometry.line_walkable(sim, m, e.position, o.position, 1.0, 0.3):
					bd = d
					mob = o
		if mob != null:
			goal_text = "fight"
			return _fight(e, sim, m, mob, cmd)
		var cur := int(BotDungeon.state(sim, m)["cur"])
		if cur < 0:
			goal_text = "done"
			return cmd
		goal_text = "walk"
		return BotDungeon._walk(self, e, sim, m, cur, cmd, dt)

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	HuntPotionSystem.bots_drink = false
	_verbose = DevArgs.has("--verbose")
	_every = maxi(1, int(DevArgs.value("--every", "60")))
	_dt = float(DevArgs.value("--dt", str(1.0 / 60.0)))
	_diff = DevArgs.value("--diff", "normal")
	_mlevel = int(DevArgs.value("--mythic_level", "1"))
	var tr := DevArgs.value("--trace", "").split(":")
	if tr.size() == 3:
		_trace_name = tr[0]
		_trace_t0 = float(tr[1])
		_trace_t1 = float(tr[2])
	var dg := DevArgs.value("--dg", "dg60_spike")
	var trials := int(DevArgs.value("--trials", "3"))
	var level := int(DevArgs.value("--level", "60"))
	var comp: Array = Array(DevArgs.value("--comp", ",".join(DEFAULT_COMP)).split(","))
	var seed0 := int(DevArgs.value("--seed", "1"))
	var limit := float(DevArgs.value("--minutes", "60")) * 60.0
	BotDungeon.enabled = not DevArgs.has("--no_bot_dungeon")
	var cat: MapDef = GameData.maps.get(dg)
	_real = cat != null and not cat.dungeon.is_empty()      # mapa do catálogo (M1): abre pela RiftSystem.start, como no jogo
	var def := cat if _real else lab_map(dg)
	if def == null:
		get_tree().quit()
		return
	if DevArgs.flag("--ascii"):            # mapa de andável em volta de x,z,R (# = parede para o corpo do bot)
		_ascii(def, DevArgs.value("--ascii", "0,0,15"))
		get_tree().quit()
		return
	var mode := "bot_dungeon" if BotDungeon.enabled else "off"
	mode += "/" + _diff + ("/real" if _real else "/lab")
	print("DGPROBE_START dg=%s mode=%s comp=%s level=%d trials=%d dt=%.4f objs=%d spawners=%d obstacles=%d" % [dg, mode, ",".join(comp), level, trials, _dt,
		(BotDungeon.parse(def)["objs"] as Array).size(), def.spawners.size(), def.obstacles.size()])
	var res: Array = []
	for t in trials:
		res.append(_trial(def, t, comp, level, seed0, limit))
	_summary(dg, mode, res)
	get_tree().quit()

func _ascii(def: MapDef, spec: String) -> void:
	var v := spec.split(",")
	Sim.reset_world()
	Sim.load_map(def)
	var c := Vector3(float(v[0]), 0.0, float(v[1]))
	var r := int(v[2])
	for zz in range(-r, r + 1):
		var row := ""
		for xx in range(-r, r + 1):
			row += "." if MapGeometry.is_walkable(Sim, c + Vector3(xx, 0, zz), def, Balance.ENTITY_RADIUS) else "#"
		print("ASCII %4d %s" % [int(c.z) + zz, row])

## MapDef de laboratório a partir do JSON (mesma leitura do MapsCatalog), spawners com a contagem do JSON e o bloco "dungeon".
static func lab_map(id: String) -> MapDef:
	var path := MapsCatalog.ZONE_PATH % id
	if not FileAccess.file_exists(path):
		push_error("dungeon_probe: sem " + path)
		return null
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var z := MapsCatalog.load_zone(id)
	z.erase("npc_pos")
	var sps: Array = z["spawners"]
	var rs: Array = raw["spawners"]
	for i in mini(sps.size(), rs.size()):
		sps[i]["count"] = int(rs[i]["count"])           # bando como foi desenhado (3-5), sem SPAWN_COUNT_MULT
		sps[i]["radius"] = float(rs[i]["radius"])
		sps[i]["respawn"] = float(rs[i]["respawn"])
	z.merge({"id": id, "name": "Laboratório " + id, "is_town": false, "level_range": Vector2i(60, 60), "parent_map": GameData.town_map_id(),
		"bot_population": 0, "npcs": [], "model": "", "dungeon": raw.get("dungeon", {})})
	return MapsCatalog._mk(z)

func _gear(b: SimEntity) -> void:
	Sim._gear_bot(b)
	var sd: SetDef = GameData.sets.get(GameData.set_id_for(b.class_def.id, b.build_id, Balance.ACT5_SET_LEVEL))
	if sd != null:
		for iid in sd.armor:
			var it: ItemDef = GameData.items[iid]
			b.equipment[it.slot] = it
		for iid in Sim.bot_set_weapons(b, sd):
			var w: ItemDef = GameData.items[iid]
			b.equipment[ItemDef.Slot.OFFHAND if w.slot == ItemDef.Slot.OFFHAND or iid.ends_with("_offhand") else ItemDef.Slot.WEAPON] = w
	b.recompute_stats()

func _member(i: int, spec: String, map_id: String, pos: Vector3, level: int) -> SimEntity:
	var cid := spec.get_slice(":", 0)
	var want := spec.get_slice(":", 1)
	var e: SimEntity = Sim.spawn_bot(GameData.classes[cid], "D%d_%s" % [i, cid], map_id, pos + Vector3(i - 2, 0, 1), level)
	if i == 0 and not BotDungeon.enabled:
		e.brain = RouteLead.new()
		e.brain.setup(e, Sim.rng)
	e.brain.personality = 1.0
	if want != "":
		e.build_id = want
	_gear(e)
	Sim._skill_bot(e)
	e.recompute_stats()
	Sim._slot_bot(e)
	for pair in [["potion_hp_m", 5], ["potion_mp_m", 3]]:
		e.inventory.erase(pair[0])
		e.add_item(pair[0], pair[1])
	e.potion_slots[0] = "potion_hp_m"
	e.potion_slots[1] = "potion_mp_m"
	e.heal_full()
	return e

## Enche cada spawner uma vez e marca `spent` (não renasce), como RiftSystem._fill.
func _fill(m: Dictionary) -> void:
	var def: MapDef = m["def"]
	for sp: Dictionary in m["spawners"]:
		sp["spent"] = true
		sp["primed"] = true
		var mdef: MonsterDef = GameData.monsters.get(str(sp["def"].get("monster_id", "")))
		if mdef == null:
			push_error("dungeon_probe: monstro desconhecido " + str(sp["def"].get("monster_id", "")))
			continue
		for k in int(sp["def"].get("count", 1)):
			var pos := MapGeometry.random_walkable(Sim, def, sp["def"]["pos"], float(sp["def"].get("radius", 3.0)))
			var mob := Sim.spawn_monster(mdef, def.id, pos, sp)
			if _diff == "normal":       # Normal do 60: vida × DG60_NORMAL pela escala por entidade da Fenda (rift_level 1 liga o rift_hp_mult)
				mob.rift_level = maxi(1, mob.rift_level)
				mob.rift_hp_mult *= float(Balance.DG60_NORMAL["boss_hp" if mdef.is_boss else "pack_hp"])
				mob.recompute_stats()
				mob.hp = mob.stats.max_hp

func _phase(b) -> String:
	if b is RouteLead:
		return (b as RouteLead).goal_text
	return (b as BotBrain).dg_phase if b is BotBrain else ""

func _trial(def: MapDef, trial: int, comp: Array, level: int, seed0: int, limit: float) -> Dictionary:
	Sim.reset_world()
	Sim.rng.seed = hash("%s|%d|%d" % [def.id, trial, seed0])
	seed(hash("%s|%d|%d" % [def.id, trial, seed0]))
	Sim.tiers_on = true                       # sem jogador: só o que está carregado roda (só este mapa)
	var m: Dictionary
	var entry := def.spawn_point
	var party: Array = []
	var lead: SimEntity = null
	if _real:
		# caminho do jogo: grupo de 5 bots num mapa de espera, o líder faz o papel do jogador (Sim.player) e abre a Fenda
		var host := MapDef.new()
		host.id = "dg_probe_host"
		host.size = Vector2(40, 40)
		host.spawn_point = Vector3.ZERO
		host.level_range = Vector2i(60, 60)
		Sim.load_map(host)
		for i in comp.size():
			party.append(_member(i, str(comp[i]), host.id, Vector3.ZERO, level))
		lead = party[0]
		for i in range(1, party.size()):
			Sim.party_invite(lead, party[i])
			Sim.party_accept(party[i])
		Sim.player = lead
		if def.id in ThemeDungeonsCatalog.DUNGEONS:      # Masmorra Temática (2026-12-11): ThemeDungeonSystem, use --level da faixa
			ThemeDungeonSystem.start(Sim, lead, def.id, "heroic" if _diff == "heroic" else "normal")
			m = Sim.maps[def.id]
			_scale_probe(m)
			entry = def.spawn_point
		else:
			RiftSystem.start(Sim, lead, def.id, _mlevel if _diff == "mythic" else 1, _diff)
			m = Sim.maps[def.id]
			_scale_probe(m)
			entry = RiftSystem.entry_point(Sim, def.id)
	else:
		m = Sim.load_map(def)
		_fill(m)
		for i in comp.size():
			party.append(_member(i, str(comp[i]), def.id, entry, level))
		lead = party[0]
		for i in range(1, party.size()):
			Sim.party_invite(lead, party[i])
			Sim.party_accept(party[i])
	var ids := {}
	for e: SimEntity in party:
		ids[e.id] = e
	var st := BotDungeon.state(Sim, m)
	var objs: Array = st["info"]["objs"]
	var fin := -1
	var fin_order := -1
	for i in objs.size():
		if str(objs[i]["kind"]) == "boss" and int(objs[i]["order"]) > fin_order:
			fin_order = int(objs[i]["order"])
			fin = i
	var ents0 := (m["entities"] as Array).size()
	var mobs0 := (m["entities"] as Array).filter(func(x: SimEntity): return x.kind == SimEntity.Kind.MONSTER).size()
	var t_cur := {}           # objetivo -> quando virou o atual
	var t_eng := {}           # objetivo -> quando acordou pela 1ª vez
	var t_dead := {}          # objetivo -> quando caiu o último
	var prev_eng: Array = []
	for i in objs.size():
		prev_eng.append(false)
	var deaths := 0
	var wipes := 0
	var wiped := false
	var was_alive := {}
	for e in party:
		was_alive[e.id] = true
	_hits.clear()
	_dmg.clear()
	_obj_name = "-"
	var on_dmg := _on_damage.bind(party.map(func(x: SimEntity): return x.id))
	Events.damage_dealt.connect(on_dmg)
	var flag_multi := 0
	var multi_any := 0
	var multi_pairs := {}
	var flag_stuck := 0
	var hist := {}            # id -> posições por segundo
	var stuck_on := {}
	var times := PackedFloat64Array()
	var t := 0.0
	var next_sec := 1.0
	var should_n := {}
	var done := false
	var ev_start := -1.0
	var obj_deaths := {}          # objetivo atual quando alguém caiu -> mortes
	var cur_prev := -1
	var ev_done := -1.0
	var ev_resets := 0
	var ev_prev := "idle"
	while t < limit and not done:
		if _real and Sim.player == lead:
			var pc: InputCommand = lead.brain.think(lead, Sim, Sim.maps.get(lead.map_id, m), _dt) if lead.is_alive() else InputCommand.new()
			lead.brain_cmd = pc
			Sim.set_player_command(pc)
		var t0 := Time.get_ticks_usec()
		Sim.tick(_dt)
		if _real:
			if Sim.rift_run.is_empty():
				print("  FENDA fechou em t=%.0f" % t)
				break
			var evs := str((Sim.rift_run.get("event", {}) as Dictionary).get("state", "none"))
			if evs == "running" and ev_prev != "running" and ev_start < 0.0:
				ev_start = t
			if evs == "idle" and ev_prev == "running":
				ev_resets += 1
			if evs == "done" and ev_prev != "done":
				ev_done = t
			ev_prev = evs
		times.append(float(Time.get_ticks_usec() - t0))
		t += _dt
		if _trace_name != "" and t >= _trace_t0 and t <= _trace_t1 and fmod(t, 0.25) < _dt:
			for e: SimEntity in party:
				if e.name.contains(_trace_name):
					var tb: BotBrain = e.brain as BotBrain
					var ht: SimEntity = Sim.entities.get(tb.hunt_target_id)
					print("    TRACE t=%.2f %s pos=(%.2f,%.2f) fase=%s move=%s st=%d pull=%d back=%.1f alvo=%s caminho=%s" % [t, e.name, e.position.x, e.position.z, tb.dg_phase,
						str(e.brain_cmd.move) if e.brain_cmd else "-", e.state, tb.dg_pull, tb.dg_back_until, "%s@%.1f ag=%d" % [ht.monster_def.id, ht.position.distance_to(e.position), ht.aggro_target] if ht and ht.monster_def else "-",
						str(tb.dg_path.slice(0, 3))])
			if _real and fmod(t, 1.0) < _dt:
				var evd: Dictionary = Sim.rift_run.get("event", {})
				var txt := PackedStringArray()
				for id in evd.get("alive", []):
					var mo: SimEntity = Sim.entities.get(int(id))
					if mo != null:
						txt.append("%s(%.0f,%.0f) hp=%.0f%% ag=%d" % [mo.monster_def.id, mo.position.x, mo.position.z, 100.0 * mo.hp / maxf(1.0, mo.stats.max_hp), mo.aggro_target])
				print("    EVTRACE t=%.0f estado=%s onda=%s/%s next=%.1f vivos=%s" % [t, evd.get("state", "-"), str(evd.get("wave", "-")), str(evd.get("waves", "-")),
					float(evd.get("next_at", -1.0)), " ".join(txt)])
		# mortes, wipes e renascer na entrada
		var n_alive := 0
		for e: SimEntity in party:
			var a := e.is_alive()
			if bool(was_alive[e.id]) and not a:
				deaths += 1
				obj_deaths[cur_prev] = int(obj_deaths.get(cur_prev, 0)) + 1
				if _verbose or _real:
					print("  MORTE t=%.0f %s objetivo=%s pos=(%.1f,%.1f) %s" % [t, e.name, objs[cur_prev]["id"] if cur_prev >= 0 and cur_prev < objs.size() else "-",
						e.position.x, e.position.z, _death_where(m, e)])
					print("    ultimos_golpes=%s" % str(_hits.get(e.id, [])))
			was_alive[e.id] = a
			n_alive += 1 if a else 0
			if not a and e.dead_time >= REVIVE_AT:
				e.hp = e.stats.max_hp * Balance.RESPAWN_SHARE
				e.mp = e.stats.max_mp * Balance.RESPAWN_SHARE
				e.set_state(SimEntity.State.IDLE)
				e.threat.clear()
				e.dead_time = 0.0
				e.position = entry + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
		if n_alive == 0 and not wiped:
			wipes += 1
		wiped = n_alive == 0
		# objetivos
		st = BotDungeon.state(Sim, m)
		var cur := int(st["cur"])
		cur_prev = cur
		_obj_name = str(objs[cur]["id"]) if cur >= 0 and cur < objs.size() else "-"
		if cur >= 0 and not t_cur.has(cur):
			t_cur[cur] = t
		var live: Array = st["live"]
		var eng: Array = st["engaged"]
		for i in objs.size():
			if bool(eng[i]) and not bool(prev_eng[i]):
				if not t_eng.has(i):
					t_eng[i] = t
				var other := -1
				for k in objs.size():
					if k != i and bool(eng[k]):
						other = k
				var pair := "%d|%d" % [mini(i, other), maxi(i, other)]
				if other >= 0 and not multi_pairs.has(pair):        # uma vez por par de bandos (reacordar o mesmo par não conta de novo)
					multi_pairs[pair] = true
					multi_any += 1
					var why := _bot_caused(live[i], ids)
					if why != "":
						flag_multi += 1
					_multi_detail(live[i])
					if _verbose or why != "":
						print("  MULTI t=%.0f novo=%s(%d) com=%s(%d) atual=%d causa=%s" % [t, objs[i]["id"], i, objs[other]["id"], other, cur, why if why != "" else "monstro"])
			prev_eng[i] = eng[i]
			if (live[i] as Array).is_empty() and t_cur.has(i) and not t_dead.has(i):
				t_dead[i] = t
		if fin >= 0 and t_cur.has(fin) and (live[fin] as Array).is_empty():
			done = true
		# presos: 1 amostra por segundo
		if t >= next_sec:
			next_sec += 1.0
			for e: SimEntity in party:
				var h: Array = hist.get(e.id, [])
				h.append(e.position)
				if h.size() > STUCK_S + 1:
					h.remove_at(0)
				hist[e.id] = h
				var should := false
				if e.is_alive() and e.combat_timer <= 0.0:
					if e == lead:
						should = _phase(e.brain) in ["walk", "pull", "back"]
					elif lead.is_alive():
						should = e.position.distance_to(lead.position) > Balance.BOT_DG_GATHER_R + 2.0 							and not (e.state in [SimEntity.State.CASTING, SimEntity.State.ATTACKING])     # lançando no alvo (sem acertar) não é preso
				var moved: float = (h[0] as Vector3).distance_to(e.position) if h.size() > STUCK_S else INF
				should_n[e.id] = int(should_n.get(e.id, 0)) + 1 if should else 0      # a janela inteira devia andar (esperar no ponto não conta)
				if int(should_n[e.id]) >= STUCK_S and moved < STUCK_M:
					if not stuck_on.get(e.id, false):
						stuck_on[e.id] = true
						flag_stuck += 1
						var ht: SimEntity = Sim.entities.get((e.brain as BotBrain).hunt_target_id) if e.brain is BotBrain else null
						print("  STUCK t=%.0f %s pos=(%.1f,%.1f) fase=%s lider=(%.1f,%.1f) atual=%d alvo=%s move=%s" % [t, e.name, e.position.x, e.position.z, _phase(e.brain), lead.position.x, lead.position.z, cur,
							"%s@%.1fm aggro=%d" % [ht.monster_def.id, ht.position.distance_to(e.position), ht.aggro_target] if ht != null and ht.monster_def != null else "-", str(e.brain_cmd.move) if e.brain_cmd != null else "-"])
						_why_stuck(e, m)
				elif moved >= STUCK_M:
					stuck_on[e.id] = false
			if _verbose and int(t) % _every == 0:
				var alive_mobs := (m["entities"] as Array).filter(func(x: SimEntity): return x.kind == SimEntity.Kind.MONSTER and x.is_alive()).size()
				var hp_txt := ""          # vida dos monstros vivos perto do líder (chefe e lacaios): mostra fase/cura/proteção
				for x: SimEntity in m["entities"]:
					if x.kind == SimEntity.Kind.MONSTER and x.is_alive() and x.position.distance_to(lead.position) < 40.0 and x.monster_def != null:
						hp_txt += " %s=%d%%%s" % [x.monster_def.id, roundi(100.0 * x.hp / maxf(1.0, x.stats.max_hp)), "(%.0f casa=%.0fm alvo=%d)" % [x.stats.max_hp, x.position.distance_to(x.home_position), x.aggro_target] if x.monster_def.is_boss else ""]
				print("    t=%.0f atual=%d/%d %s fase=%s lider=(%.0f,%.0f) vivos=%d monstros=%d%s" % [t, cur, objs.size(), objs[cur]["id"] if cur >= 0 else "-",
					_phase(lead.brain), lead.position.x, lead.position.z, n_alive, alive_mobs, hp_txt])
	# trechos
	var packs: Array = []
	var packs_fight: Array = []
	var bosses: Array = []
	for i in objs.size():
		if not t_dead.has(i):
			continue
		var seg: float = float(t_dead[i]) - float(t_cur[i])
		var fight: float = float(t_dead[i]) - float(t_eng.get(i, t_dead[i]))
		if str(objs[i]["kind"]) == "boss":
			bosses.append("%s=%.0f/%.0f" % [objs[i]["id"], seg, fight])
		else:
			packs.append(seg)
			packs_fight.append(fight)
	var sorted := times.duplicate()
	sorted.sort()
	var n := maxi(1, sorted.size())
	var avg_ms := 0.0
	for x in times:
		avg_ms += x
	avg_ms = avg_ms / n / 1000.0
	var p95_ms := float(sorted[int(n * 0.95)] if sorted.size() > 0 else 0.0) / 1000.0
	var cleared := t_dead.size()
	var seg_txt := PackedStringArray()
	for i in objs.size():
		if t_dead.has(i):
			seg_txt.append("%s=%.0f/%.0f/%d" % [objs[i]["id"], float(t_dead[i]) - float(t_cur[i]), float(t_dead[i]) - float(t_eng.get(i, t_dead[i])),
				int(obj_deaths.get(i, 0))])
	print("SEGMENTS %s #%d (trecho/luta s/mortes) %s" % [def.id, trial, " ".join(seg_txt)])
	if _real and _diff == "mythic" and not Sim.rift_run.is_empty():
		var af := AffixSystem.info(Sim)
		print("AFFIX %s #%d L=%d afixos=%s tributo=%d stats=%s" % [def.id, trial, _mlevel, ",".join((af.get("affixes", []) as Array).map(func(a): return str(a["id"]))),
			int(af.get("tribute", 0)), str(af.get("stats", {}))])
	if _real:
		var evi := DungeonEventSystem.info(Sim) if not Sim.rift_run.is_empty() else {}
		print("EVENT %s #%d tipo=%s inicio=%.0f fim=%.0f duracao_s=%.0f resets=%d falhas=%d progresso=%s estado=%s" % [def.id, trial,
			str(evi.get("kind", "-")), ev_start, ev_done, ev_done - ev_start if ev_done > 0.0 and ev_start > 0.0 else -1.0, ev_resets,
			int(evi.get("fails", 0)), str(evi.get("text", "-")).replace(" ", "_"), ev_prev])
	print("TRIAL %s #%d %s min=%.1f objetivos=%d/%d bandos=%d trecho_bando_s=%.0f(max %.0f) luta_bando_s=%.0f chefes=[%s] wipes=%d mortes=%d FLAG_MULTI=%d MULTI_ANY=%d FLAG_STUCK=%d ms_avg=%.3f ms_p95=%.3f ents=%d monstros=%d" % [
		def.id, trial, "WIN" if done else "TIMEOUT", t / 60.0, cleared, objs.size(), packs.size(), _avg(packs), _max(packs), _avg(packs_fight), " ".join(bosses),
		wipes, deaths, flag_multi, multi_any, flag_stuck, avg_ms, p95_ms, ents0, mobs0])
	Events.damage_dealt.disconnect(on_dmg)
	if _real:
		for k in _dmg.keys():
			if str(k).begins_with("boss_"):
				var tot := 0.0
				for kk in _dmg[k].keys():
					tot += float(_dmg[k][kk])
				print("  DANO #%d %s total=%.0f %s" % [trial, k, tot, str(_dmg[k])])
	return {"win": done, "t": t, "packs": _avg(packs), "packs_max": _max(packs), "fight": _avg(packs_fight), "bosses": bosses, "wipes": wipes, "deaths": deaths,
		"multi": flag_multi, "multi_any": multi_any, "stuck": flag_stuck, "ms": avg_ms, "p95": p95_ms, "ents": ents0, "cleared": cleared}

## O objetivo acordou por decisão de bot? "hit" = apanhou de alguém do grupo; "walked" = o alvo (bot ou invocação dele) estava
## dentro do aggro do monstro perto da casa dele (o bot entrou no bando). "" = o monstro veio sozinho.
## Golpe levado por um membro do grupo: guarda os 4 últimos e soma por tipo no objetivo atual ("dot_pool" = poça/anel que fica).
func _on_damage(attacker_id: int, target_id: int, amount: int, _crit: bool, _blocked: bool, kind: String, ids: Array) -> void:
	if not ids.has(target_id) or amount <= 0:
		return
	var a: SimEntity = Sim.entities.get(attacker_id)
	var who: String = a.monster_def.id if a != null and a.monster_def != null else str(attacker_id)
	var tg: SimEntity = Sim.entities.get(target_id)
	var pct := 100.0 * amount / maxf(1.0, tg.stats.max_hp) if tg != null else 0.0
	var arr: Array = _hits.get_or_add(target_id, [])
	arr.append("%s:%.0f%%:%s" % [kind, pct, who])
	if arr.size() > 4:
		arr.pop_front()
	var d: Dictionary = _dmg.get_or_add(_obj_name, {})
	d[kind] = int(d.get(kind, 0)) + amount

## Onde um membro morreu: dentro de poça que fica (linger), de anel de duelo (sem ser o desafiado), de outro perigo no chão, e quem batia.
func _death_where(m: Dictionary, e: SimEntity) -> String:
	var pool := 0
	var ring := 0
	var other := 0
	var duelist := false
	for h: Dictionary in m.get("hazards", []):
		if not BossSignatures.inside(h, e.position, e.radius):
			continue
		if h.get("duel", false):
			ring += 0 if int(h.get("exempt", -1)) == e.id else 1
			duelist = duelist or int(h.get("exempt", -1)) == e.id
		elif float(h.get("linger", 0.0)) > 0.0:
			pool += 1
		else:
			other += 1
	var hitters := PackedStringArray()
	for id in e.threat.keys():
		var mo: SimEntity = Sim.entities.get(int(id))
		if mo != null and mo.monster_def != null and mo.is_alive():
			hitters.append(mo.monster_def.id)
	return "poca=%d anel=%d desafiado=%s perigo=%d hazards_mapa=%d batendo=%s" % [pool, ring, duelist, other, (m.get("hazards", []) as Array).size(), ",".join(hitters.slice(0, 3))]

## Detalhe de um preso: caminho do grafo, passo à frente andável, vizinho mais perto e quieto mais perto.
func _why_stuck(e: SimEntity, m: Dictionary) -> void:
	var path: Array = (e.brain as BotBrain).dg_path if e.brain is BotBrain else []
	var mv: Vector2 = e.brain_cmd.move if e.brain_cmd != null else Vector2.ZERO
	var step := e.position + Vector3(mv.x, 0, mv.y).normalized() * 0.6
	var near_d := INF
	var near_n := "-"
	for o: SimEntity in m["entities"]:
		if o != e and o.is_alive() and o.position.distance_to(e.position) < near_d:
			near_d = o.position.distance_to(e.position)
			near_n = o.name
	var st := BotDungeon.state(Sim, m)
	var qd := INF
	for o: SimEntity in st["quiet"]:
		qd = minf(qd, o.position.distance_to(e.position))
	var c := e.brain_cmd
	print("    POR_QUE caminho=%s passo_andavel=%s vizinho=%s@%.1f quieto_mais_perto=%.1f estado=%d skill=%s vel=%.2f slot=%d atk=%s dash=%s" % [str(path.slice(0, 4)),
		MapGeometry.is_walkable(Sim, step, m["def"], e.radius), near_n, near_d, qd, e.state, e.current_skill.id if e.current_skill != null else "-", e.velocity.length(),
		c.skill_slot if c != null else -9, str(c.attack) if c != null else "-", str(c.dash) if c != null else "-"])

## Cada monstro do bando que acordou: onde está, casa, alvo (e a distância dele), quem bateu.
func _multi_detail(live: Array) -> void:
	for o: SimEntity in live:
		if o.aggro_target < 0:
			continue
		var tgt: SimEntity = Sim.entities.get(o.aggro_target)
		print("    ACORDOU %s pos=(%.1f,%.1f) casa=(%.1f,%.1f) alvo=%s@%.1f(casa %.1f) bateu=%s aggro_r=%.1f" % [o.monster_def.id, o.position.x, o.position.z,
			o.home_position.x, o.home_position.z, tgt.name if tgt else "-", tgt.position.distance_to(o.position) if tgt else -1.0,
			tgt.position.distance_to(o.home_position) if tgt else -1.0, str(o.damage_by.keys()) if o.damage_by is Dictionary else str(o.damage_by), o.monster_def.aggro_range])

func _bot_caused(live: Array, ids: Dictionary) -> String:
	for o: SimEntity in live:
		if o.aggro_target < 0:
			continue
		for id in o.damage_by:
			if ids.has(id) or (Sim.entities.has(id) and ids.has((Sim.entities[id] as SimEntity).owner_id)):
				return "hit"
		var tgt: SimEntity = Sim.entities.get(o.aggro_target)
		if tgt == null:
			continue
		if not ids.has(tgt.id) and not ids.has(tgt.owner_id):
			continue
		var reach: float = o.monster_def.aggro_range + tgt.radius + 1.0
		if tgt.position.distance_to(o.home_position) <= reach + 3.0:
			var tb: BotBrain = tgt.brain as BotBrain if tgt.brain is BotBrain else null
			return "walked" if not _verbose_multi else "walked:%s@(%.1f,%.1f) fase=%s caminho=%s mob=%s@(%.1f,%.1f)" % [tgt.name, tgt.position.x, tgt.position.z,
				tb.dg_phase if tb else "-", str(tb.dg_path.slice(0, 3)) if tb else "-", o.monster_def.id, o.home_position.x, o.home_position.z]
	return ""

func _avg(a: Array) -> float:
	if a.is_empty():
		return 0.0
	var s := 0.0
	for x in a:
		s += float(x)
	return s / a.size()

func _max(a: Array) -> float:
	var s := 0.0
	for x in a:
		s = maxf(s, float(x))
	return s

func _summary(dg: String, mode: String, res: Array) -> void:
	var k := func(key: String) -> float:
		var s := 0.0
		for r in res:
			s += float(r[key])
		return s / maxf(1.0, res.size())
	var wins := res.filter(func(r): return bool(r["win"])).size()
	print("DGPROBE dg=%s mode=%s trials=%d win=%d/%d min=%.1f trecho_bando_s=%.0f trecho_bando_max_s=%.0f luta_bando_s=%.0f objetivos=%.1f wipes=%.1f mortes=%.1f FLAG_MULTI=%.1f MULTI_ANY=%.1f FLAG_STUCK=%.1f ms_avg=%.3f ms_p95=%.3f ents=%d" % [
		dg, mode, res.size(), wins, res.size(), k.call("t") / 60.0, k.call("packs"), k.call("packs_max"), k.call("fight"), k.call("cleared"), k.call("wipes"), k.call("deaths"),
		k.call("multi"), k.call("multi_any"), k.call("stuck"), k.call("ms"), k.call("p95"), int(k.call("ents"))])

## Experimento de calibração (só a sonda): --hp_x=<bando>,<chefe> e --atk_x=<n> multiplicam a escala dos monstros já nascidos
## (por cima da dificuldade). Lacaios que nascem depois ficam sem. Ex.: --hp_x=4,4 = bandos e chefes com 4× a vida da dificuldade.
func _scale_probe(m: Dictionary) -> void:
	var hx: Array = Array(DevArgs.value("--hp_x", "1,1").split(","))
	var ax := float(DevArgs.value("--atk_x", "1"))
	if hx.size() < 2 or (float(hx[0]) == 1.0 and float(hx[1]) == 1.0 and ax == 1.0):
		return
	for e: SimEntity in m["entities"]:
		if e.kind != SimEntity.Kind.MONSTER:
			continue
		e.rift_hp_mult *= float(hx[1] if e.monster_def.is_boss else hx[0])
		e.rift_atk_mult *= ax
		e.recompute_stats()
		e.hp = e.stats.max_hp
	print("PROBE_SCALE hp_x=%s atk_x=%.2f" % [",".join(hx), ax])
