class_name InstanceSystem
extends RefCounted
## Instância privada do grupo do jogador (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §9, M3). Parte GENÉRICA que a RiftSystem
## (Fenda/Mítica) usa hoje e as raides Heroicas (M4/M5) vão reusar; a regra da Mítica (nível L, missões, Marcas, selo com missões,
## afixos, Cofre) fica na RiftSystem.
## Contrato:
## - Estado: o mesmo `sim.rift_run` de sempre (fora do save; {} = nenhuma instância). Chaves genéricas: map, player, from_map, from_pos,
##   defs, done, t0, difficulty ("normal"|"heroic"|"mythic"), big, level, boss_down, seal_open, bosses, shortcuts, event, drops.
##   Chaves da Mítica entram por `extra` em `open` (quests, given, quests_done) e ficam com a RiftSystem. Nada muda no save.
## - Abrir (`open`): remove sobra do mapa, cria a corrida, monta chefes/atalhos/evento (`setup_dungeon`, masmorra grande), carrega o mapa,
##   enche os spawners uma vez (`fill`: `spent`, não repõem), roda o gancho `after_fill` de quem chamou, passa a liderança ao jogador e
##   leva o grupo (bots vivos) à entrada. O mapa só existe na sim com a instância aberta (WorldSim.load_map recusa fora disso).
## - Escala por entidade (`prepare`, no WorldSim.spawn_monster): vida/ATK por dificuldade (`diff_hp_mult`/`diff_atk_mult`: Normal =
##   Balance.DG60_NORMAL, Heroica = Normal × DG60_HEROIC, Mítica da masmorra grande sai da Heroica); `apply_boss_mods` = mecânicas
##   a mais do chefe (MapsCatalog.rift_boss_mods). Perfil por instância (M4, `run.profile`): "fenda" (padrão: eco do 60 com a fúria
##   × RIFT_BERSERK_TIME_MULT, vida/ATK pela dificuldade e a fórmula de nível da Fenda pequena, `fenda_hp_mult`/`fenda_atk_mult`) ou
##   "raid" (raide Heroica, RaidLadderSystem: eco do RAID_HEROIC_LEVEL × Balance.RAID60_HEROIC). Sem volta para a RiftSystem.
## - Portas (`gate_closed`/`seal_open`): colisores de estágio (MapGeometry.stage_on); atalho "shortcut:i" abre com o chefe `after_boss`
##   morto (`boss_down`); portas do evento fecham enquanto ele corre (DungeonEventSystem); "wing:i" = ala i da raide Heroica
##   (RaidLadderSystem.wing_open). Sem instância = fechado.
## - Chefes: `run.bosses` (ordem 1..N, `fork` = bifurcação). `boss_down` marca, abre atalhos, avisa se os da bifurcação caíram
##   (`fork_done`: quem chamou decide o selo; `final` = run.final ou o Guardião da Fenda) e `dungeon_drop` dá o saque +N da Normal/Heroica (+ Ancestral na Heroica final).
## - Admissão (`admits`): fora de instância sempre; dentro só o jogador e o grupo dele. Bot de fora no mapa é mandado para casa
##   (`expel_outsiders`). Fim (`close`): o jogador saiu (`owner_left`) -> quem sobrou sai (grupo para perto do jogador, os outros
##   para casa), o mapa é apagado. Morrer dentro renasce na entrada (`holds` + `entry_point`).
## - Vitórias da masmorra grande: `mark_cleared` grava SimEntity.dungeon60[<id>][<dif>] (save "dungeon60": `to_save`/`from_save`).
## Ex.: `InstanceSystem.open(sim, p, def, "normal", 1, {})`; `InstanceSystem.close(sim)`; `InstanceSystem.diff_hp_mult("heroic", "boss_hargo", true, 1)`.

## O mapa `map_id` é uma instância do catálogo (hoje as Fendas; raides Heroicas entram aqui).
static func is_instance(map_id: String) -> bool:
	return MapsCatalog.RIFTS.has(map_id) or MapsCatalog.is_theme_dg(map_id)     # + Masmorras Temáticas (ThemeDungeonSystem)

## A instância aberta ({} = nenhuma).
static func run_of(sim: WorldSim) -> Dictionary:
	return sim.rift_run

## O dono da instância (o jogador que abriu); null = nenhuma ou sumiu.
static func owner_of(sim: WorldSim) -> SimEntity:
	return sim.entities.get(int(sim.rift_run["player"])) if not sim.rift_run.is_empty() else null

## O dono saiu do mapa da instância (ou sumiu): a instância acaba.
static func owner_left(sim: WorldSim) -> bool:
	var run := sim.rift_run
	if run.is_empty():
		return false
	var p: SimEntity = sim.entities.get(int(run["player"]))
	return p == null or p.map_id != str(run["map"]) or not sim.maps.has(str(run["map"]))

## `e` está dentro da instância aberta (vivo ou morto): renasce na entrada, não na cidade.
static func holds(sim: WorldSim, e: SimEntity) -> bool:
	return e != null and not sim.rift_run.is_empty() and e.map_id == str(sim.rift_run["map"]) and sim.maps.has(e.map_id)

## Bot/personagem que pode estar no mapa `map_id` (catchup do grupo): fora de instância sempre; dentro só o jogador e o grupo dele.
static func admits(sim: WorldSim, map_id: String, e: SimEntity) -> bool:
	if not is_instance(map_id) and not running_on(sim, map_id):
		return true
	if sim.rift_run.is_empty() or str(sim.rift_run["map"]) != map_id or sim.player == null:
		return false
	return e == sim.player or sim.same_party(e, sim.player) or RaidGroupSystem.same_group(sim, e, sim.player)

## Há uma instância aberta agora no mapa `map_id` (Fenda ou a raide Heroica, que usa o mapa de uma raide compartilhada).
static func running_on(sim: WorldSim, map_id: String) -> bool:
	return not sim.rift_run.is_empty() and str(sim.rift_run["map"]) == map_id

## Perfil da instância aberta: "fenda" (padrão) ou "raid".
static func profile_of(sim: WorldSim) -> String:
	return str(sim.rift_run.get("profile", "fenda"))

## Entrada da instância (renascer, chegada).
static func entry_point(_sim: WorldSim, map_id: String) -> Vector3:
	var def: MapDef = GameData.maps.get(map_id)
	return def.spawn_point if def != null else Vector3.ZERO

## O mapa `map_id` é masmorra grande (bloco "dungeon": Normal/Heroica/Mítica).
static func is_big(map_id: String) -> bool:
	var def: MapDef = GameData.maps.get(map_id)
	return def != null and not def.dungeon.is_empty()

## Dificuldades que o mapa oferece. Ex.: difficulties("rift_velthar") = ["mythic"].
static func difficulties(map_id: String) -> Array:
	return Balance.DG60_DIFFICULTIES.duplicate() if is_big(map_id) else ["mythic"]

## `e` já venceu a masmorra grande `rid` na dificuldade `diff` ("normal"/"heroic").
static func cleared(e: SimEntity, rid: String, diff: String) -> bool:
	return e != null and bool((e.dungeon60.get(rid, {}) as Dictionary).get(diff, false))

## Grava a vitória `diff` de `rid` em `p`. Devolve se foi a 1ª vez.
static func mark_cleared(p: SimEntity, rid: String, diff: String) -> bool:
	var first := not cleared(p, rid, diff)
	var row: Dictionary = p.dungeon60.get(rid, {"normal": false, "heroic": false})
	row[diff] = true
	p.dungeon60[rid] = row
	return first

## Dificuldade que vale para `def`: a pedida na masmorra grande; qualquer outra coisa = "mythic".
static func resolve_difficulty(def: MapDef, difficulty: String) -> String:
	return difficulty if not def.dungeon.is_empty() and difficulty in Balance.DG60_DIFFICULTIES else "mythic"

## Abre a instância de `def` na dificuldade `diff` (já resolvida) para `e` e leva o grupo à entrada. `extra` = chaves da corrida de
## quem chama (Mítica: quests, given, quests_done); `after_fill` (Callable(m) ou vazio) roda depois de encher os spawners (sorteio de
## missões, mesma ordem de rng de sempre). Quem chama avisa o jogador e posta o evento. Devolve a corrida.
static func open(sim: WorldSim, e: SimEntity, def: MapDef, diff: String, level: int, extra: Dictionary, after_fill: Callable = Callable()) -> Dictionary:
	var rid := def.id
	if sim.maps.has(rid):
		remove_map(sim, rid)                    # sobra de outra corrida (ou do "carregar tudo" dos testes): do zero
	var big := not def.dungeon.is_empty() and str(extra.get("kind", "")) != "raid"     # ala de raide (R1 M5): rota para os bots, regras da raide
	sim.rift_run = {"map": rid, "level": level, "player": e.id, "from_map": e.map_id, "from_pos": e.position,
		"defs": {}, "done": false, "t0": sim.time, "seal_open": false, "boss_down": false,
		"difficulty": diff, "big": big, "bosses": [], "shortcuts": [], "event": {}, "drops": []}
	sim.rift_run.merge(extra)
	if big:
		setup_dungeon(sim, def)
	var m: Dictionary = sim.load_map(def)
	m["rift"] = int(sim.rift_run["level"])
	fill(sim, m)
	if big:
		DungeonEventSystem.place(sim, m)       # objetos do evento que moram no mapa (velas: M3)
	if after_fill.is_valid():
		after_fill.call(m)
	take_lead(sim, e)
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
	return sim.rift_run

## Estado da masmorra grande na corrida: chefes (ordem, bifurcação), atalhos e o evento (DungeonEventSystem).
static func setup_dungeon(sim: WorldSim, def: MapDef) -> void:
	var run := sim.rift_run
	var dg: Dictionary = def.dungeon
	var rows: Array = []
	var has_fork := false
	for b in dg.get("bosses", []):
		has_fork = has_fork or (b as Dictionary).has("fork")
	for b in dg.get("bosses", []):
		var mdef: MonsterDef = GameData.monsters.get(str(b["id"]))
		var order := int(b.get("order", rows.size() + 1))
		var fork: bool = bool(b.get("fork", false)) if has_fork else order in [2, 3]      # M0 (sem `fork`): 2 e 3
		rows.append({"id": str(b["id"]), "name": mdef.name if mdef else str(b["id"]), "order": order, "dead": false, "fork": fork})
	rows.sort_custom(func(a, b): return int(a["order"]) < int(b["order"]))
	run["bosses"] = rows
	run["shortcuts"] = (dg.get("shortcuts", []) as Array).map(func(s): return {"after_boss": int(s.get("after_boss", 0)), "open": false})
	run["event"] = DungeonEventSystem.setup(def)

## O jogador lidera o grupo dentro da instância (o bot líder levaria o grupo para caçar fora).
static func take_lead(sim: WorldSim, e: SimEntity) -> void:
	var p := PartySystem.party_of(sim, e)
	if not p.is_empty() and int(p["leader"]) != e.id:
		p["leader"] = e.id
		Events.post(&"party_changed", p["id"])

## Quantos nascem de um spawner da instância: monstro comum × Balance.RIFT_SPAWN_MULT (densidade da calibração E6, GDD §3);
## chefe/elite fica no número do mapa. Ex.: spawn_count(cavaleiro, 2) = 4 com o multiplicador 2.
## Masmorra grande (`big`): a contagem crua do JSON (o bando como foi desenhado).
static func spawn_count(mdef: MonsterDef, n: int, big: bool = false) -> int:
	if mdef == null or mdef.is_boss or n <= 0 or big:
		return maxi(0, n)
	return maxi(1, roundi(float(n) * Balance.RIFT_SPAWN_MULT))

## Spawners cheios de uma vez e gastos (não repõem: a instância limpa fica limpa).
static func fill(sim: WorldSim, m: Dictionary) -> void:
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
		for k in spawn_count(mdef, int(sdef.get("count", 1)), bool(sim.rift_run.get("big", false)) or profile_of(sim) == "raid"):     # raide: a conta do MapDef
			var pos := MapGeometry.random_walkable(sim, def, sdef["pos"], float(sdef.get("radius", 6.0)))
			var mob := sim.spawn_monster(mdef, def.id, pos, sp)
			if sdef.has("route"):
				mob.patrol_route = sdef["route"]

## Monstro nascendo no mapa da instância (WorldSim.spawn_monster, antes do recompute): vira o eco do 60 com a escala da dificuldade.
## Vale para lacaios de chefe e elites também (tudo que nasce lá dentro).
static func prepare(sim: WorldSim, e: SimEntity, m: Dictionary) -> void:
	var lv := int(m.get("rift", 0))
	if lv <= 0 or sim.rift_run.is_empty():
		return
	if profile_of(sim) == "theme":             # Masmorra Temática: gradiente de nível (Normal) ou eco do 60 (Heroica)
		ThemeDungeonSystem.prepare(sim, e, m)
		return
	var src_id := e.monster_def.id
	var d := echo_def(sim, e.monster_def)
	e.monster_def = d
	e.level = d.level
	e.rift_level = lv
	if profile_of(sim) == "raid":              # raide Heroica (M4): números próprios, provisórios
		e.rift_hp_mult = float(Balance.RAID60_HEROIC["boss_hp" if d.is_boss else "pack_hp"])
		e.rift_atk_mult = float(Balance.RAID60_HEROIC["atk"])
	else:
		var diff := str(sim.rift_run.get("difficulty", "mythic"))
		var big := bool(sim.rift_run.get("big", false))
		e.rift_hp_mult = diff_hp_mult(diff, src_id, d.is_boss, lv, big)
		e.rift_atk_mult = diff_atk_mult(diff, lv, big)
	sim._add_skills(e, d.skill_ids)            # mecânicas a mais do chefe na masmorra grande (rift_boss_mods); repetidas não entram
	if profile_of(sim) == "raid":              # R1 M5: heroic_swap tira a skill trocada (a do catálogo ficou na lista do spawn)
		for i in range(e.skills.size() - 1, -1, -1):
			if e.skills[i] != null and not (e.skills[i].id in d.skill_ids):
				e.skills.remove_at(i)
	AffixSystem.prepare(sim, e)                # Mítica (M2): Fortificado/Tirânico/Tributo; orbe do Explosivo

## Vida × por entidade na dificuldade: Normal = DG60_NORMAL (bando/chefe), Heroica = Normal × DG60_HEROIC.hp, Mítica = hp_mult_for.
## Mítica da masmorra grande (`big`) sai da Heroica: × RIFT_HP_GROWTH^L (L1 já acima da Heroica); Fenda pequena = fórmula de sempre.
## Ex.: diff_hp_mult("normal", "votive_blade_g2", false, 1) = 15; diff_hp_mult("heroic", "boss_hargo", true, 1) = 28;
## diff_hp_mult("mythic", "boss_hargo", true, 1, true) = 28 × 1,035 = 29,0.
static func diff_hp_mult(diff: String, monster_id: String, is_boss: bool, level: int, big := false) -> float:
	if diff == "mythic" and not big:
		return fenda_hp_mult_for(monster_id, is_boss, level)
	# chefe de RAIDE e os lacaios do escudo dele (RIFT_ECHO_HP: Eco de Amarante + 4 Sentidos, Durgash + Estandartes) também na masmorra
	# grande: com a vida cheia o Eco virava luta sem fim (Lumeria 0/3 na Normal e na Heroica, 30/31 objetivos, 2026-12-14)
	var n := float(Balance.DG60_NORMAL["boss_hp" if is_boss else "pack_hp"]) * echo_hp(monster_id)
	if diff == "mythic":
		return n * float(Balance.DG60_HEROIC["hp"]) * pow(Balance.RIFT_HP_GROWTH, maxi(1, level))
	return n * float(Balance.DG60_HEROIC["hp"]) if diff == "heroic" else n

## Ataque × por entidade na dificuldade (Mítica da masmorra grande = Heroica × RIFT_ATK_GROWTH^L).
## Ex.: diff_atk_mult("normal", 1) = 1,25; diff_atk_mult("heroic", 1) = 1,25; diff_atk_mult("mythic", 1, true) = 1,28.
static func diff_atk_mult(diff: String, level: int, big := false) -> float:
	if diff == "mythic" and not big:
		return fenda_atk_mult(level)
	var a := float(Balance.DG60_NORMAL.get("atk", 1.0)) * (float(Balance.DG60_HEROIC["atk"]) if diff != "normal" else 1.0)
	return a * pow(Balance.RIFT_ATK_GROWTH, maxi(1, level)) if diff == "mythic" else a

## Vida × do nível L da Fenda pequena (L >= 1). Ex.: fenda_hp_mult(10) ≈ 19,1.
static func fenda_hp_mult(level: int) -> float:
	return Balance.RIFT_HP_BASE * pow(Balance.RIFT_HP_GROWTH, maxi(1, level) - 1)

## Ataque × do nível L da Fenda pequena. Ex.: fenda_atk_mult(10) ≈ 1,37.
static func fenda_atk_mult(level: int) -> float:
	return Balance.RIFT_ATK_BASE * pow(Balance.RIFT_ATK_GROWTH, maxi(1, level) - 1)

## Vida × de UM monstro da Fenda pequena no nível L: fenda_hp_mult(L) × RIFT_BOSS_HP (chefe) × RIFT_ECHO_HP[id] (raide).
static func fenda_hp_mult_for(monster_id: String, is_boss: bool, level: int) -> float:
	return fenda_hp_mult(level) * echo_hp(monster_id) * (Balance.RIFT_BOSS_HP if is_boss else 1.0)

## Vida extra do eco de um monstro de raide (Balance.RIFT_ECHO_HP; 1 = como os outros). Ex.: echo_hp("boss_sylvare_echo") = 0,4.
static func echo_hp(monster_id: String) -> float:
	return float(Balance.RIFT_ECHO_HP.get(monster_id, 1.0))

## Eco do nível 60 de `base` (cópia guardada na corrida; o catálogo não muda): HP/ATK/DEF/MDEF pela F2 do papel no 60
## (stat_role; sem papel: chefe/elite/comum), MATK na mesma proporção do ATK de origem, XP na proporção do monstro comum.
## MATK/ATK acima disto = o ATK do catálogo é de enfeite (pedestal com atk 1): a MATK sobe pela curva do papel, não pela razão
## (pela razão o Pedestal da Audição saía com 420× o ATK do eco: 2600-9100% da vida de um jogador por nota).
## Perfil "fenda": fúria por tempo × RIFT_BERSERK_TIME_MULT (D5, sem relógio); "raid": × RAID60_HEROIC.berserk, nível RAID_HEROIC_LEVEL.
const ECHO_PLACEHOLDER_ATK := 5.0

static func echo_def(sim: WorldSim, base: MonsterDef) -> MonsterDef:
	var cache: Dictionary = sim.rift_run.get("defs", {})
	if cache.has(base.id):
		return cache[base.id]
	var raid := profile_of(sim) == "raid"
	var d: MonsterDef = base.duplicate()
	var role := base.stat_role
	if role == "" or not Balance.HORDE_ANCHOR30.has(role):
		role = "chefe" if base.is_boss else ("elite" if base.elite_of != "" else "comum")
	var lv := Balance.RAID_HEROIC_LEVEL if raid else Balance.RIFT_LEVEL
	d.level = lv
	d.hp = roundf(Balance.horde_stat(role, "hp", lv))
	d.atk = snappedf(Balance.horde_stat(role, "atk", lv), 0.1)
	d.matk = snappedf(d.atk * base.matk / base.atk, 0.1) if base.matk > 0.0 and base.atk > 0.0 else base.matk
	if base.atk > 0.0 and base.matk > base.atk * ECHO_PLACEHOLDER_ATK:    # ATK de enfeite (1) num lançador (pedestal, estandarte, tubo):
		d.matk = snappedf(base.matk * Balance.horde_stat(role, "atk", lv) / Balance.horde_stat(role, "atk", maxi(1, base.level)), 0.1)
	d.def = snappedf(Balance.horde_stat(role, "def", lv), 0.1)
	d.mdef = snappedf(Balance.horde_stat(role, "mdef", lv), 0.1)
	if base.xp > 0:
		d.xp = roundi(base.xp * Balance.mob_xp(lv) / Balance.mob_xp(maxi(1, base.level)))
	# Fúria por tempo (berserk_after) é relógio de raide: com a vida × RIFT_HP_* a luta passa do tempo e o chefe vira ×20/×5
	# para sempre (Eco de Amarante, Durgash). D5 = sem relógio: na Fenda o tempo × RIFT_BERSERK_TIME_MULT (0 = sem fúria).
	d.berserk_after = base.berserk_after * (float(Balance.RAID60_HEROIC["berserk"]) if raid else Balance.RIFT_BERSERK_TIME_MULT)
	var def: MapDef = GameData.maps.get(str(sim.rift_run.get("map", "")))
	var shift: Variant = def.rift_layout.get("abs_shift", {}).get(base.id) if def != null else null
	if shift is Vector3:                    # pontos ABSOLUTOS do mapa de origem (lacaios da Mãe-Ninho): levados ao salão da Fenda
		d.phases = shift_phases(base.phases, shift)
	if bool(sim.rift_run.get("big", false)) or raid:      # R1 M5: a raide também (mapas de ala sem bloco "dungeon")
		var mods: Dictionary = ThemeDungeonsCatalog.BOSS_MODS.get(str(sim.rift_run["map"]), {}) if profile_of(sim) == "theme" else MapsCatalog.rift_boss_mods(str(sim.rift_run["map"]))
		apply_boss_mods(d, mods.get(base.id, {}), str(sim.rift_run.get("difficulty", "mythic")) != "normal")
	cache[base.id] = d
	sim.rift_run["defs"] = cache
	return d

## Mecânicas a mais de um chefe na masmorra grande (cópia `d`, nunca o catálogo): add_skills/add_phases sempre, heroic_* com `heroic`
## (Heroica e Mítica). Fases novas entram na ordem da vida (da maior para a menor).
static func apply_boss_mods(d: MonsterDef, mods: Dictionary, heroic: bool) -> void:
	if mods.is_empty():
		return
	var ids: Array[String] = d.skill_ids.duplicate()
	var phases: Array = d.phases.duplicate(true)
	for pre in (["add", "heroic"] if heroic else ["add"]):
		for sid in mods.get(pre + "_skills", []):
			if not (str(sid) in ids):
				ids.append(str(sid))
		for ph in mods.get(pre + "_phases", []):
			phases.append((ph as Dictionary).duplicate(true))
	phases.sort_custom(func(a, b): return float(a["hp"]) > float(b["hp"]))
	if heroic:                                            # R1 M5: chaves genéricas da Heroica
		var sw: Dictionary = mods.get("heroic_swap", {})
		for k in sw:
			ids = _swap_ids(ids, str(k), str(sw[k]))
			for ph: Dictionary in phases:
				for key in ["skills", "drop"]:
					if ph.has(key):
						ph[key] = (ph[key] as Array).map(func(x): return str(sw[k]) if str(x) == str(k) else x)
		for pt: Dictionary in mods.get("heroic_patch", []):
			for ph: Dictionary in phases:
				if is_equal_approx(float(ph["hp"]), float(pt["at"])):
					_merge_deep(ph, pt["set"])
		var st: Dictionary = mods.get("heroic_set", {})
		for k in st:
			d.set(str(k), st[k])
		# ajuste fino da Heroica (não é mecânica): heroic_hp = × vida do eco (Conselho de 3 = uma vida só);
		# heroic_berserk_s = fúria por tempo própria (s) no lugar da do catálogo
		if mods.has("heroic_hp"):
			d.hp = roundf(d.hp * float(mods["heroic_hp"]))
		if mods.has("heroic_berserk_s"):
			d.berserk_after = float(mods["heroic_berserk_s"])
	d.skill_ids = ids
	d.phases = phases

static func _swap_ids(ids: Array[String], old: String, new_id: String) -> Array[String]:
	var out: Array[String] = []
	for x in ids:
		out.append(new_id if x == old else x)
	return out

static func _merge_deep(into: Dictionary, add: Dictionary) -> void:
	for k in add:
		if into.get(k) is Dictionary and add[k] is Dictionary:
			into[k] = (into[k] as Dictionary).duplicate(true)
			_merge_deep(into[k], add[k])
		else:
			into[k] = add[k]

## Cópia das fases com os pontos `at` das invocações `abs` somados a `shift` (o MonsterDef do catálogo não muda).
static func shift_phases(phases: Array, shift: Vector3) -> Array:
	var out: Array = phases.duplicate(true)
	for ph in out:
		var sm: Variant = (ph as Dictionary).get("summon")
		if sm is Dictionary and bool((sm as Dictionary).get("abs", false)):
			sm["at"] = ((sm as Dictionary).get("at", []) as Array).map(func(q): return [float(q[0]) + shift.x, float(q[1]) + shift.z])
	return out

## Chefe `mid` caiu (uma vez por chefe): marca, abre atalhos e vê a bifurcação. Devolve {} (já morto/desconhecido) ou
## {final, fork_done}: `final` = o Guardião; `fork_done` = os dois da bifurcação caíram agora (boss_down ligado; quem chama avisa e
## decide o selo e depois chama `dungeon_drop`).
static func boss_down(sim: WorldSim, mid: String, name: String) -> Dictionary:
	var run := sim.rift_run
	var row: Dictionary = {}
	for b: Dictionary in run["bosses"]:
		if str(b["id"]) == mid and not bool(b["dead"]):
			row = b
			break
	if row.is_empty():
		return {}
	row["dead"] = true
	var rid := str(run["map"])
	var final := mid == (str(run["final"]) if run.has("final") else str(MapsCatalog.RIFTS[rid]["guardian"]))
	Events.post(&"rift_changed", rid, "boss_down")
	var opened := false
	for sc: Dictionary in run["shortcuts"]:
		if not bool(sc["open"]) and int(sc["after_boss"]) == int(row["order"]):
			sc["open"] = true
			opened = true
	if opened and sim.maps.has(rid):
		MapGeometry.sync_stage(sim, sim.maps[rid])
		Events.post(&"notification", "%s caiu: um atalho de volta se abriu." % name)
		Events.post(&"rift_changed", rid, "shortcut")
	var fork_done := false
	if bool(row["fork"]) and not bool(run["boss_down"]) and (run["bosses"] as Array).all(func(b): return not bool(b["fork"]) or bool(b["dead"])):
		run["boss_down"] = true             # os dois da bifurcação: o selo pode abrir
		fork_done = true
	return {"final": final, "fork_done": fork_done}

## Saque de chefe na Normal/Heroica (§6): DG60_BOSS_DROP de 1 peça do lendário 60 da build com +N de DG60_LOOT_PLUS (o final sempre);
## Heroica final + RIFT_ANCESTRAL_DROP_PCT % de Ancestral. Mítica: nada aqui (regra da Fenda no `win`). Devolve os ids dados.
static func dungeon_drop(sim: WorldSim, p: SimEntity, diff: String, final: bool) -> Array:
	var out: Array = []
	if diff == "mythic" or p.class_def == null or p.build_id == "":
		return out
	if final or sim.rng.randf() < float(Balance.DG60_BOSS_DROP[diff]):
		var sd: SetDef = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, Balance.ACT5_SET_LEVEL))
		if sd != null:
			var pool: Array = sd.pieces + sd.alt_pieces
			if not pool.is_empty():
				var base: ItemDef = GameData.items.get(str(pool[sim.rng.randi() % pool.size()]))
				var pr: Array = Balance.DG60_LOOT_PLUS[diff]
				if base != null:
					out.append(GameData.plus_item(base, sim.rng.randi_range(int(pr[0]), int(pr[1]))).id)
	if final and diff == "heroic" and sim.rng.randf() * 100.0 < Balance.RIFT_ANCESTRAL_DROP_PCT:
		var an := AncestralSystem.set_of(p.class_def.id, p.build_id)
		if an != null and not (an.pieces + an.alt_pieces).is_empty():
			var apool: Array = an.pieces + an.alt_pieces
			out.append(str(apool[sim.rng.randi() % apool.size()]))
	for iid in out:
		p.add_item(str(iid), 1)
		(sim.rift_run.get("drops", []) as Array).append(iid)
		if p == sim.player:
			var it: ItemDef = GameData.items[iid]
			Events.post(&"item_gained", p.id, iid, 1)
			Events.post(&"notification", "%s %s!" % ["✦ ANCESTRAL:" if it.is_ancestral() else "★ LENDÁRIO:", it.name])
	return out

## Porta de estágio fechada? `tag` = "shortcut:<i>" | "event". Sem corrida = fechada.
static func gate_closed(sim: WorldSim, tag: String) -> bool:
	var run := sim.rift_run
	if tag.begins_with("after:"):           # porta de ala da raide (R1 M5): só na Heroica, até os chefes da lista caírem; Normal = aberta
		if str(run.get("kind", "")) != "raid":
			return false
		var ids := tag.substr(6).split(",")
		return (run["bosses"] as Array).any(func(b): return str(b["id"]) in ids and not bool(b["dead"]))
	if run.is_empty():
		return true
	if tag.begins_with("tdg_"):              # Masmorra Temática: selo 2/3, atalhos de ala, porta secreta
		return ThemeDungeonSystem.gate_closed(sim, tag)
	if tag == "event":
		return DungeonEventSystem.doors_closed(sim)
	if tag.begins_with("wing:"):
		return not RaidLadderSystem.wing_open(sim, tag.get_slice(":", 1).to_int())
	if tag.begins_with("shortcut:"):
		var i := tag.get_slice(":", 1).to_int()
		var scs: Array = run.get("shortcuts", [])
		return i < 0 or i >= scs.size() or not bool(scs[i]["open"])
	return false

## O selo do salão final está aberto (sem instância = fechado). Quem abre é a regra da Mítica (RiftSystem._check_seal).
static func seal_open(sim: WorldSim) -> bool:
	return not sim.rift_run.is_empty() and bool(sim.rift_run.get("seal_open", false))

## Bot de fora no mapa da instância vai para casa (poucos no mapa: todo tick, sem alocar).
static func expel_outsiders(sim: WorldSim, rid: String) -> void:
	for o: SimEntity in sim.maps[rid]["entities"]:
		if o.kind == SimEntity.Kind.BOT and not admits(sim, rid, o):
			var home := PortalSystem.home_of(o, sim)
			sim._pending_map_changes.append({"e": o, "map": home["map"], "pos": home["pos"]})

## Sair: leva `e` ao lugar `ex` = [mapa, Vector3] (o fim acontece no tick seguinte, `close`). false = não está dentro.
static func leave(sim: WorldSim, e: SimEntity, ex: Array) -> bool:
	if not holds(sim, e):
		return false
	sim._pending_map_changes.append({"e": e, "map": str(ex[0]), "pos": ex[1]})
	return true

## Fim da instância: quem sobrou lá dentro sai (bots do grupo para perto do jogador; outros para casa), o resto some e o mapa é
## apagado. Devolve {map, player, won} (quem chama avisa e posta o evento) ou {} sem instância.
static func close(sim: WorldSim) -> Dictionary:
	var run := sim.rift_run
	if run.is_empty():
		return {}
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
		remove_map(sim, rid)
	return {"map": rid, "player": p, "won": won}

## Apaga o mapa da sim: despawn de tudo que está nele e sim.maps.erase.
static func remove_map(sim: WorldSim, rid: String) -> void:
	if not sim.maps.has(rid):
		return
	for o: SimEntity in (sim.maps[rid]["entities"] as Array).duplicate():
		sim.despawn(o)
	sim._pending_map_changes = sim._pending_map_changes.filter(func(ch: Dictionary): return str(ch["map"]) != rid)
	sim.maps.erase(rid)

## Bandos da masmorra grande já limpos: todo spawner do bando (dungeon.packs[].spawners = índices do JSON) sem ninguém vivo.
static func packs_dead(sim: WorldSim) -> int:
	var run := sim.rift_run
	if run.is_empty() or not bool(run.get("big", false)) or not sim.maps.has(str(run["map"])):
		return 0
	var m: Dictionary = sim.maps[str(run["map"])]
	var sps: Array = m["spawners"]
	var n := 0
	for pk in (m["def"] as MapDef).dungeon.get("packs", []):
		var clear := true
		for i in pk.get("spawners", []):
			if int(i) < sps.size() and not (sps[int(i)]["alive"] as Array).is_empty():
				clear = false
				break
		if clear:
			n += 1
	return n

## Campo opcional `dungeon60` do save (masmorra grande): {rid: {"normal": bool, "heroic": bool}}.
static func to_save(e: SimEntity) -> Dictionary:
	return e.dungeon60.duplicate(true)

static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.dungeon60 = {}
	var r: Variant = d.get("dungeon60", {})
	if not (r is Dictionary):
		return
	for k in r:
		var row: Variant = (r as Dictionary)[k]
		if is_instance(str(k)) and row is Dictionary:
			e.dungeon60[str(k)] = {"normal": bool((row as Dictionary).get("normal", false)), "heroic": bool((row as Dictionary).get("heroic", false))}
			if bool((row as Dictionary).get("secret", false)):
				e.dungeon60[str(k)]["secret"] = true     # Masmorra Temática: secreto achado (diário sem "???")
