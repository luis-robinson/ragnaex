class_name ArenaPvpSystem
extends RefCounted
## Arenas PvP (design/gdd/arenas-pvp.md; decisões do usuário 2026-12-11: só no 60, sem escala, Insígnias + loja, formatos
## 1x1/2x2/3x3, equipamento próprio, multiplicadores PvP + retorno decrescente de controle, temporada de 20 h, lutas livres,
## metade das Insígnias depois da 10ª luta do dia de jogo).
## Estado em `sim.pvp`: "rating"/"peak" (formato -> número), "best" (maior faixa já alcançada), "season" {n, t}, "clock"
## (s de jogo do PvP), "day" {d, n}, "fights"/"wins"/"losses", "titles" (ganhos na Arena), "bots" (tabela: nome -> {cls,
## build, rating, guild}), "bot_t", "seed", "last" (resumo da última luta) e "match" (luta em andamento, fora do save).
## Lados: SimEntity.pvp_side "A"/"B" (o jogador é sempre "A"); hostilidade em SimEntity.is_hostile_to, dano/cura x
## Balance.PVP_DMG_MULT/PVP_HEAL_MULT em WorldSim._deal_damage/_heal, controle com CcDrSystem._apply_pvp.
## Fases da luta: "prep" (portões fechados, ARENA_PVP_PREP_S) -> "fight" (círculo fecha a partir de ARENA_PVP_SHRINK_S)
## -> "end" (placar ARENA_PVP_END_S) -> volta. Números SÓ em Balance.PVP_* / ARENA_PVP_*.

const SIDES := ["A", "B"]
static var probe_dmg := -1.0                  # só sondas (pvp_probe --dmg=): troca PVP_DMG_MULT para medir; < 0 = Balance
static var probe_heal := -1.0                 # idem para PVP_HEAL_MULT
static var probe_hp := -1.0                   # idem para PVP_HP_MULT

static func hp_mult() -> float:
	return probe_hp if probe_hp >= 0.0 else Balance.PVP_HP_MULT

## Dano PvP: PVP_DMG_MULT x o fator do formato da luta (PVP_FORMAT_MULT[fmt][0]; sem `sim`/luta = 1).
static func dmg_mult(sim: WorldSim = null) -> float:
	return (probe_dmg if probe_dmg >= 0.0 else Balance.PVP_DMG_MULT) * format_mult(sim, 0)

## Cura PvP: PVP_HEAL_MULT x o fator do formato (PVP_FORMAT_MULT[fmt][1]).
static func heal_mult(sim: WorldSim = null) -> float:
	return (probe_heal if probe_heal >= 0.0 else Balance.PVP_HEAL_MULT) * format_mult(sim, 1)

## Fator do formato da luta em andamento (i: 0 = dano, 1 = cura); 1 sem luta. Ex.: `format_mult(sim, 0)` no 3x3 = 4.
static func format_mult(sim: WorldSim, i: int) -> float:
	if sim == null:
		return 1.0
	var f: Variant = Balance.PVP_FORMAT_MULT.get(str(match_of(sim).get("format", "")))
	return float(f[i]) if f is Array else 1.0
const INSIGNIA := "pvp_insignia"

# ---------------------------------------------------------------------------
# SAVE (campo opcional `pvp`)

static func to_save(sim: WorldSim) -> Dictionary:
	_defaults(sim)
	var o := {"v": 1}
	for k in ["rating", "peak", "best", "season", "clock", "day", "fights", "wins", "losses", "titles", "bots", "bot_t", "seed"]:
		var v: Variant = sim.pvp[k]
		o[k] = (v as Dictionary).duplicate(true) if v is Dictionary else ((v as Array).duplicate(true) if v is Array else v)
	return o

static func from_save(sim: WorldSim, d: Dictionary) -> void:
	sim.pvp.clear()
	_defaults(sim)
	var o: Dictionary = d.get("pvp", {}) if d.get("pvp") is Dictionary else {}
	if o.is_empty():
		return
	for f in Balance.PVP_FORMATS:
		sim.pvp["rating"][f] = int((o.get("rating", {}) as Dictionary).get(f, Balance.PVP_RATING_START)) if o.get("rating") is Dictionary else Balance.PVP_RATING_START
		sim.pvp["peak"][f] = int((o.get("peak", {}) as Dictionary).get(f, sim.pvp["rating"][f])) if o.get("peak") is Dictionary else int(sim.pvp["rating"][f])
	sim.pvp["best"] = str(o.get("best", ""))
	if o.get("season") is Dictionary:
		sim.pvp["season"] = {"n": maxi(1, int(o["season"].get("n", 1))), "t": maxf(0.0, float(o["season"].get("t", 0.0)))}
	sim.pvp["clock"] = maxf(0.0, float(o.get("clock", 0.0)))
	if o.get("day") is Dictionary:
		sim.pvp["day"] = {"d": int(o["day"].get("d", 0)), "n": int(o["day"].get("n", 0))}
	for k in ["fights", "wins", "losses", "seed"]:
		sim.pvp[k] = int(o.get(k, sim.pvp[k]))
	sim.pvp["bot_t"] = float(o.get("bot_t", 0.0))
	if o.get("titles") is Array:
		sim.pvp["titles"] = (o["titles"] as Array).map(func(x): return str(x))
	if o.get("bots") is Dictionary:
		var bots := {}
		for nm in o["bots"]:
			var b: Variant = o["bots"][nm]
			if b is Dictionary and GameData.classes.has(str(b.get("cls", ""))):
				bots[str(nm)] = {"cls": str(b["cls"]), "build": str(b.get("build", "")), "rating": int(b.get("rating", Balance.PVP_RATING_START)),
					"guild": str(b.get("guild", ""))}
		sim.pvp["bots"] = bots

static func _defaults(sim: WorldSim) -> void:
	if not sim.pvp.has("rating"):
		var r := {}
		for f in Balance.PVP_FORMATS:
			r[f] = Balance.PVP_RATING_START
		sim.pvp["rating"] = r
		sim.pvp["peak"] = r.duplicate()
	sim.pvp.get_or_add("best", "")
	sim.pvp.get_or_add("season", {"n": 1, "t": 0.0})
	sim.pvp.get_or_add("clock", 0.0)
	sim.pvp.get_or_add("day", {"d": 0, "n": 0})
	sim.pvp.get_or_add("fights", 0)
	sim.pvp.get_or_add("wins", 0)
	sim.pvp.get_or_add("losses", 0)
	sim.pvp.get_or_add("titles", [])
	sim.pvp.get_or_add("bots", {})
	sim.pvp.get_or_add("bot_t", 0.0)
	sim.pvp.get_or_add("seed", 7)
	sim.pvp.get_or_add("last", {})
	sim.pvp.get_or_add("match", {})

## Luta em andamento nunca vai no save: quem está na arena volta para a frente do Mestre (de onde entrou).
static func save_place(sim: WorldSim, p: SimEntity) -> Dictionary:
	var mt: Dictionary = sim.pvp.get("match", {})
	if not mt.is_empty() and p.map_id == str(mt["map"]):
		var r: Dictionary = (mt["restore"] as Dictionary).get(p.id, {})
		if not r.is_empty():
			return {"map": str(r["map"]), "pos": [(r["pos"] as Vector3).x, (r["pos"] as Vector3).z]}
	return {}

static func is_pvp_map(map_id: String) -> bool:
	return map_id in MapsCatalog.PVP_ARENAS

# ---------------------------------------------------------------------------
# FÓRMULAS (§4)

## Elo: chance de A vencer B.
static func expected(ra: float, rb: float) -> float:
	return 1.0 / (1.0 + pow(10.0, (rb - ra) / 400.0))

## Nova classificação (S = 1 vitória, 0 derrota).
static func elo(ra: float, rb: float, score: float) -> int:
	return roundi(ra + Balance.PVP_RATING_K * (score - expected(ra, rb)))

## Faixa pelo número (Bronze < 1600, Prata < 1800, Ouro < 2000, Mestre < 2200, Grão-Mestre).
static func tier_of(rating: int) -> String:
	for t in Balance.PVP_RATING_TIERS:
		if rating < int(t[0]):
			return str(t[1])
	return str(Balance.PVP_RATING_TIERS[-1][1])

static func tier_rank(tier: String) -> int:
	for i in Balance.PVP_RATING_TIERS.size():
		if str(Balance.PVP_RATING_TIERS[i][1]) == tier:
			return i
	return -1

## Raio do círculo `t` s depois do começo da luta.
static func zone_radius(t: float, r0: float) -> float:
	if t <= Balance.ARENA_PVP_SHRINK_S:
		return r0
	return maxf(0.0, r0 * (1.0 - (t - Balance.ARENA_PVP_SHRINK_S) / Balance.ARENA_PVP_SHRINK_DUR_S))

## Insígnias desta luta: cheia até a PVP_COIN_DAILY_FULLª luta do dia de jogo, depois metade.
static func coins_for(win: bool, fights_today: int) -> int:
	var c: int = Balance.PVP_COIN_WIN if win else Balance.PVP_COIN_LOSS
	return c if fights_today <= Balance.PVP_COIN_DAILY_FULL else int(ceil(c * 0.5))

# ---------------------------------------------------------------------------
# RELÓGIO: temporada, dia, tabela dos bots, luta

static func tick(sim: WorldSim, dt: float) -> void:
	_defaults(sim)
	if sim.player != null:
		sim.pvp["clock"] = float(sim.pvp["clock"]) + dt
		var s: Dictionary = sim.pvp["season"]
		s["t"] = float(s["t"]) + dt
		if float(s["t"]) >= Balance.PVP_SEASON_H * 3600.0:
			end_season(sim)
		sim.pvp["bot_t"] = float(sim.pvp["bot_t"]) + dt
		if float(sim.pvp["bot_t"]) >= Balance.PVP_BOT_PULSE_S:
			sim.pvp["bot_t"] = 0.0
			bot_season_tick(sim)
	var mt: Dictionary = sim.pvp["match"]
	if not mt.is_empty():
		_update(sim, mt, dt)

## Fim da temporada: título pelo pico (PVP_SEASON_TITLE_TIER ou acima), classificação volta PVP_SEASON_RESET para 1500.
static func end_season(sim: WorldSim) -> Dictionary:
	_defaults(sim)
	var s: Dictionary = sim.pvp["season"]
	var top := 0
	for f in Balance.PVP_FORMATS:
		top = maxi(top, int(sim.pvp["peak"][f]))
	var tier := tier_of(top)
	var title := ""
	if tier_rank(tier) >= tier_rank(Balance.PVP_SEASON_TITLE_TIER):
		title = "%s da %dª Temporada" % [tier, int(s["n"])]
		_grant_title(sim, sim.player, title)
	for f in Balance.PVP_FORMATS:
		var r := int(sim.pvp["rating"][f])
		r = roundi(float(r) - Balance.PVP_SEASON_RESET * float(r - Balance.PVP_RATING_START))
		sim.pvp["rating"][f] = r
		sim.pvp["peak"][f] = r
	for nm in sim.pvp["bots"]:
		var b: Dictionary = sim.pvp["bots"][nm]
		b["rating"] = roundi(float(b["rating"]) - Balance.PVP_SEASON_RESET * float(int(b["rating"]) - Balance.PVP_RATING_START))
	var out := {"season": int(s["n"]), "peak": top, "tier": tier, "title": title}
	s["n"] = int(s["n"]) + 1
	s["t"] = 0.0
	if sim.player != null:
		Events.post(&"notification", "Fim da %dª Temporada da Arena: pico %d (%s)%s." % [out["season"], top, tier, (", título " + title) if title != "" else ""])
	Events.post(&"pvp_changed", "season")
	return out

## Tabela dos bots: cria na 1ª vez e, a cada pulso, dois bots lutam fora da tela (Elo pela chance). Rng próprio (semente
## no save) para não mexer no sorteio da sim.
static func bot_season_tick(sim: WorldSim) -> void:
	_defaults(sim)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([int(sim.pvp["seed"]), int(sim.pvp["season"]["n"]), int(float(sim.pvp["clock"]))])
	sim.pvp["seed"] = int(sim.pvp["seed"]) + 1
	_fill_bots(sim, rng)
	var names: Array = (sim.pvp["bots"] as Dictionary).keys()
	if names.size() < 2:
		return
	var a: String = names[rng.randi() % names.size()]
	var b: String = names[rng.randi() % names.size()]
	if a == b:
		return
	var ba: Dictionary = sim.pvp["bots"][a]
	var bb: Dictionary = sim.pvp["bots"][b]
	var win := rng.randf() < expected(float(ba["rating"]), float(bb["rating"]))
	var ra := int(ba["rating"])
	ba["rating"] = elo(ra, float(bb["rating"]), 1.0 if win else 0.0)
	bb["rating"] = elo(float(bb["rating"]), ra, 0.0 if win else 1.0)

static func _fill_bots(sim: WorldSim, rng: RandomNumberGenerator) -> void:
	var bots: Dictionary = sim.pvp["bots"]
	var classes: Array = GameData.class_list()
	var pool: Array = BotsCatalog.NAMES
	var guard := 0
	while bots.size() < Balance.PVP_BOT_TABLE and guard < 200:
		guard += 1
		var nm: String = pool[rng.randi() % pool.size()]
		if bots.has(nm) or (sim.player != null and nm == sim.player.name):
			continue
		var cls: ClassDef = classes[rng.randi() % classes.size()]
		var build := str(cls.builds[rng.randi() % cls.builds.size()]["id"]) if cls.builds.size() > 0 else ""
		var g: Dictionary = BotsCatalog.BOT_GUILDS[rng.randi() % BotsCatalog.BOT_GUILDS.size()]
		bots[nm] = {"cls": cls.id, "build": build, "rating": Balance.PVP_RATING_START + rng.randi_range(-200, 300), "guild": str(g["name"])}

## Tabela de classificação (bots + o jogador no formato `fmt`), maior primeiro: [{name, rating, tier, guild, cls, you}].
static func table(sim: WorldSim, fmt: String = "1x1") -> Array:
	_defaults(sim)
	if (sim.pvp["bots"] as Dictionary).is_empty():
		bot_season_tick(sim)
	var out: Array = []
	for nm in sim.pvp["bots"]:
		var b: Dictionary = sim.pvp["bots"][nm]
		out.append({"name": nm, "rating": int(b["rating"]), "tier": tier_of(int(b["rating"])), "guild": str(b["guild"]), "cls": str(b["cls"]), "you": false})
	if sim.player != null:
		var r := int(sim.pvp["rating"].get(fmt, Balance.PVP_RATING_START))
		out.append({"name": sim.player.name, "rating": r, "tier": tier_of(r), "guild": "", "cls": sim.player.class_def.id if sim.player.class_def else "", "you": true})
	out.sort_custom(func(x, y): return int(x["rating"]) > int(y["rating"]))
	return out

# ---------------------------------------------------------------------------
# ENTRAR

static func enter_error(sim: WorldSim, p: SimEntity, fmt: String) -> String:
	_defaults(sim)
	if p == null or not p.is_alive():
		return "Indisponível agora."
	if not Balance.PVP_FORMATS.has(fmt):
		return "Formato desconhecido."
	if p.level < Balance.PVP_MIN_LEVEL:
		return "Arena a partir do nível %d." % Balance.PVP_MIN_LEVEL
	if not (sim.pvp["match"] as Dictionary).is_empty():
		return "Já há uma luta em andamento."
	if not sim.gvg.is_empty():
		return "Termine a Guerra de Guildas antes."
	if not (sim.arena.get("run", {}) as Dictionary).is_empty():
		return "Saia do Campo de Caça antes."
	var def: MapDef = sim.map_def(p.map_id)
	if def != null and (def.instance or def.parent_map != ""):
		return "Saia da masmorra antes."
	return ""

## Jogador entra no formato `fmt`: o time completa com o grupo (bots) e recrutas pelo papel que falta; o adversário sai da
## tabela pela classificação (o rival a cada ARENA_PVP_RIVAL_EVERY lutas). "" = começou.
static func enter(sim: WorldSim, fmt: String) -> String:
	var p := sim.player
	var err := enter_error(sim, p, fmt)
	if err != "":
		return err
	var n: int = Balance.PVP_FORMATS[fmt]
	var mine: Array = [p]
	for b in _party_bots(sim, p):
		if mine.size() < n:
			mine.append(b)
	var rating := int(sim.pvp["rating"][fmt])
	var foes := _opponents(sim, n, rating, int(sim.pvp["fights"]) + 1)
	var mt := start_match(sim, mine, [], fmt, "", true, foes, _fill_roles(sim, mine, n))
	if mt.is_empty():
		return "Arena indisponível."
	_join_party(sim, mt, p)
	return ""

## Recrutas do lado do jogador entram no grupo dele durante a luta (decisão do usuário 2026-12-11) e saem no fim.
static func _join_party(sim: WorldSim, mt: Dictionary, p: SimEntity) -> void:
	var recruits: Array = []
	for id in mt["sides"]["A"]:
		if (mt["spawned"] as Array).has(id):
			recruits.append(sim.entities[id])
	if recruits.is_empty():
		return
	var party := PartySystem.party_of(sim, p)
	if party.is_empty():
		party = {"id": sim._next_party_id, "leader": p.id, "members": [p.id]}
		sim._next_party_id += 1
		sim.parties[party["id"]] = party
		PartySystem.set_party(sim, p, party["id"])
		mt["party_made"] = true
	mt["party_added"] = []
	for b: SimEntity in recruits:
		if not (party["members"] as Array).has(b.id):
			party["members"].append(b.id)
			PartySystem.set_party(sim, b, party["id"])
			mt["party_added"].append(b.id)
	Events.post(&"party_changed", party["id"])

static func _leave_party(sim: WorldSim, mt: Dictionary) -> void:
	for id in mt.get("party_added", []):
		var b: SimEntity = sim.entities.get(int(id))
		if b != null and b.party_id >= 0:
			PartySystem.party_leave(sim, b)
	if bool(mt.get("party_made", false)) and sim.player != null and sim.player.party_id >= 0 and PartySystem.party_members(sim, sim.player).size() <= 1:
		PartySystem.party_leave(sim, sim.player)

static func _party_bots(sim: WorldSim, p: SimEntity) -> Array:
	var out: Array = []
	for e in PartySystem.party_members(sim, p):
		var b: SimEntity = e
		if b != p and b.kind == SimEntity.Kind.BOT and b.is_alive():
			out.append(b)
	return out

## Papéis que faltam no time (tanque + cura no 3x3, cura no 2x2): [[classe, build], ...] para recrutas.
static func _fill_roles(sim: WorldSim, team: Array, n: int) -> Array:
	var want: Array = ["dps"]
	if n == 2:
		want = ["healer", "dps"]
	elif n == 3:
		want = ["tank", "healer", "dps"]
	for e: SimEntity in team:
		want.erase(ProgressionSystem.role_of(sim, e))
	var out: Array = []
	var need := n - team.size()
	while out.size() < need:
		var role: String = want[out.size()] if out.size() < want.size() else "dps"
		out.append(_pick_build(sim, role))
	return out

## [classe, build] de uma build do papel (sorteio da sim).
static func _pick_build(sim: WorldSim, role: String) -> Array:
	var opts: Array = []
	for cls: ClassDef in GameData.class_list():
		for b in cls.builds:
			if str(b.get("role", "dps")) == role:
				opts.append([cls.id, str(b["id"])])
	if opts.is_empty():
		var c: ClassDef = GameData.class_list()[0]
		return [c.id, str(c.builds[0]["id"])]
	return opts[sim.rng.randi() % opts.size()]

## Adversário: n entradas da tabela perto da classificação (spread), composição pelo papel; o rival entra a cada N lutas.
## [{name, cls, build, rating, guild, rival?}].
static func _opponents(sim: WorldSim, n: int, rating: int, fight_no: int) -> Array:
	if (sim.pvp["bots"] as Dictionary).is_empty():
		bot_season_tick(sim)
	var near: Array = []
	for nm in sim.pvp["bots"]:
		var b: Dictionary = sim.pvp["bots"][nm]
		if absi(int(b["rating"]) - rating) <= Balance.ARENA_PVP_MATCH_SPREAD:
			near.append(nm)
	if near.size() < n:
		near = (sim.pvp["bots"] as Dictionary).keys()
		near.sort_custom(func(x, y): return absi(int(sim.pvp["bots"][x]["rating"]) - rating) < absi(int(sim.pvp["bots"][y]["rating"]) - rating))
	var out: Array = []
	var roles: Array = _fill_roles(sim, [], n)
	var rival := RosterSystem.rival_entry(sim) if fight_no % Balance.ARENA_PVP_RIVAL_EVERY == 0 else {}
	if not rival.is_empty():
		out.append({"name": str(rival["name"]), "cls": str(rival["class_id"]), "build": str(rival.get("build", "")), "rating": rating, "guild": "", "rival": true})
	var i := 0
	while out.size() < n and i < near.size():
		var nm: String = near[(i + sim.rng.randi() % maxi(1, near.size())) % near.size()] if i == 0 else near[i]
		i += 1
		if out.any(func(o): return o["name"] == nm):
			continue
		var b: Dictionary = sim.pvp["bots"][nm]
		var role_b: Array = roles[out.size()] if out.size() < roles.size() else [b["cls"], b["build"]]
		out.append({"name": nm, "cls": str(role_b[0]) if n > 1 else str(b["cls"]), "build": str(role_b[1]) if n > 1 else str(b["build"]),
			"rating": int(b["rating"]), "guild": str(b["guild"])})
	return out

## Começa uma luta. `team_a`/`team_b` = entidades que já existem (vão e voltam); `foes` = entradas de recruta do lado B,
## `fill_a` = [[classe, build]] de recrutas do lado A. `rated` = conta Elo/Insígnias (só com o jogador no lado A).
## Usado pelo jogador (`enter`), pelos testes e pela sonda. {} = sem mapa.
static func start_match(sim: WorldSim, team_a: Array, team_b: Array, fmt: String, map_id: String = "", rated: bool = false,
		foes: Array = [], fill_a: Array = []) -> Dictionary:
	_defaults(sim)
	if map_id == "":
		map_id = MapsCatalog.PVP_ARENAS[int(sim.pvp["fights"]) % MapsCatalog.PVP_ARENAS.size()]
	var def: MapDef = GameData.maps.get(map_id)
	if def == null:
		return {}
	if not sim.maps.has(def.id):
		sim.load_map(def)
	var mt := {"format": fmt, "map": def.id, "phase": "prep", "t": 0.0, "fight_t": 0.0, "rated": rated, "restore": {}, "spawned": [],
		"sides": {"A": [], "B": []}, "potions": {}, "zone_acc": {}, "radius": MapsCatalog.pvp_radius(def.id), "result": "", "foes": [],
		"rival": "", "kills": {"A": 0, "B": 0}, "cc": {}, "cc_max": 0.0, "t0": sim.time}
	sim.pvp["match"] = mt
	var a: Array = team_a.duplicate()
	var b: Array = team_b.duplicate()
	for pair in fill_a:
		a.append(_recruit(sim, mt, def.id, str(pair[0]), str(pair[1]), ""))
	for f: Dictionary in foes:
		var ent: SimEntity = null
		if bool(f.get("rival", false)):
			ent = _rival_entity(sim)
			if ent != null:
				_enlist(sim, mt, ent)
				mt["rival"] = ent.name
		if ent == null:
			ent = _recruit(sim, mt, def.id, str(f["cls"]), str(f["build"]), str(f["name"]))
		b.append(ent)
		mt["foes"].append({"name": ent.name, "rating": int(f.get("rating", Balance.PVP_RATING_START))})
	for e: SimEntity in a + b:
		if not (mt["restore"] as Dictionary).has(e.id) and not (mt["spawned"] as Array).has(e.id):
			mt["restore"][e.id] = {"map": e.map_id, "pos": e.position}
	_seat(sim, mt, "A", a)
	_seat(sim, mt, "B", b)
	if sim.player != null and sim.player.pvp_side != "":
		Events.post(&"notification", "Arena: os portões abrem em %d s." % int(Balance.ARENA_PVP_PREP_S))
	Events.post(&"pvp_changed", "start")
	return mt

static func _rival_entity(sim: WorldSim) -> SimEntity:
	var r := RosterSystem.rival_entry(sim)
	if r.is_empty():
		return null
	var e := RosterSystem.entity_of(sim, r)
	return e if e != null and e.party_id < 0 else null

## Bot do mundo (rival) entra: guarda nível/build para devolver no fim.
static func _enlist(sim: WorldSim, mt: Dictionary, b: SimEntity) -> void:
	mt["restore"][b.id] = {"map": b.map_id, "pos": b.position, "level": b.level, "xp": b.xp, "build": b.build_id}
	if b.level != Balance.PVP_MIN_LEVEL:
		RosterSystem.set_level(sim, b, Balance.PVP_MIN_LEVEL, b.build_id)

## Recruta do 60 (some no fim).
static func _recruit(sim: WorldSim, mt: Dictionary, map_id: String, cls_id: String, build: String, nm: String) -> SimEntity:
	var cls: ClassDef = GameData.classes.get(cls_id)
	if cls == null:
		cls = GameData.class_list()[0]
	if nm == "":
		nm = _free_name(sim)
	var b := sim.spawn_bot(cls, nm, map_id, Vector3.ZERO, Balance.PVP_MIN_LEVEL)
	if build != "" and not cls.build_by_id(build).is_empty() and build != b.build_id:
		RosterSystem.set_level(sim, b, Balance.PVP_MIN_LEVEL, build)
	mt["spawned"].append(b.id)
	return b

static func _free_name(sim: WorldSim) -> String:
	var pool: Array = BotsCatalog.NAMES
	var taken := {}
	for e: SimEntity in sim.entities.values():
		if e.is_character():
			taken[e.name] = true
	var start := sim.rng.randi() % pool.size()
	for i in pool.size():
		var nm: String = pool[(start + i) % pool.size()]
		if not taken.has(nm):
			return nm
	return "%s %d" % [pool[start], sim.rng.randi() % 100]

## Põe o time no lado: pvp_side, a pé, vivo e cheio, nos pontos de largada; zera recargas de controle/Suprema.
static func _seat(sim: WorldSim, mt: Dictionary, side: String, ents: Array) -> void:
	var spots: Array = MapsCatalog.pvp_spawns(str(mt["map"]), side)
	var i := 0
	for e: SimEntity in ents:
		mt["sides"][side].append(e.id)
		if e.mounted:
			sim.dismount(e)
		e.recall_left = 0.0
		var at: Vector3 = spots[i % spots.size()]
		if e.map_id != str(mt["map"]):
			PortalSystem.change_map(sim, e, str(mt["map"]), at)
		else:
			e.position = at
		if not e.is_alive():
			e.set_state(SimEntity.State.IDLE)
			e.dead_time = 0.0
		e.pvp_side = side
		e.recompute_stats()                     # vida x PVP_HP_MULT
		e.cc_dr.clear()
		e.threat.clear()
		e.heal_full()
		e.ult_charge = 0.0
		mt["potions"][e.id] = Balance.ARENA_PVP_POTIONS
		i += 1

# ---------------------------------------------------------------------------
# LUTA

static func match_of(sim: WorldSim) -> Dictionary:
	return sim.pvp.get("match", {})

## `e` está na luta (dentro da arena, com lado).
static func in_match(sim: WorldSim, e: SimEntity) -> bool:
	var mt: Dictionary = sim.pvp.get("match", {})
	return not mt.is_empty() and e != null and e.pvp_side != "" and e.map_id == str(mt["map"])

## Poção na arena: ARENA_PVP_POTIONS por luta. true = pode (e conta).
static func take_potion(sim: WorldSim, e: SimEntity) -> bool:
	var mt: Dictionary = sim.pvp.get("match", {})
	if mt.is_empty():
		return true
	var left := int((mt["potions"] as Dictionary).get(e.id, Balance.ARENA_PVP_POTIONS))
	if left <= 0:
		if e == sim.player:
			Events.post(&"notification", "Sem poções nesta luta.")
		return false
	mt["potions"][e.id] = left - 1
	return true

## Poções que ainda cabem nesta luta (fora da arena: sem limite, 99).
static func potions_left(sim: WorldSim, e: SimEntity) -> int:
	if e.pvp_side == "":
		return 99
	var mt: Dictionary = sim.pvp.get("match", {})
	return 99 if mt.is_empty() else int((mt["potions"] as Dictionary).get(e.id, Balance.ARENA_PVP_POTIONS))

## Lutadores (personagens) de um lado no mapa da luta.
static func fighters(sim: WorldSim, mt: Dictionary, side: String) -> Array:
	var out: Array = []
	for id in mt["sides"][side]:
		var e: SimEntity = sim.entities.get(int(id))
		if e != null and e.map_id == str(mt["map"]):
			out.append(e)
	return out

static func alive_count(sim: WorldSim, mt: Dictionary, side: String) -> int:
	return fighters(sim, mt, side).filter(func(e: SimEntity): return e.is_alive()).size()

static func _update(sim: WorldSim, mt: Dictionary, dt: float) -> void:
	mt["t"] = float(mt["t"]) + dt
	var p := sim.player
	if p != null and p.pvp_side == "A" and p.map_id != str(mt["map"]):
		finish(sim, "left")                    # o jogador saiu no meio (G/portal): derrota, sem Insígnia
		return
	match str(mt["phase"]):
		"prep":
			_hold(sim, mt)
			if float(mt["t"]) >= Balance.ARENA_PVP_PREP_S:
				mt["phase"] = "fight"
				mt["t"] = 0.0
				Events.post(&"pvp_changed", "fight")
				if p != null and p.pvp_side != "":
					Events.post(&"notification", "Lutem!")
		"fight":
			mt["fight_t"] = float(mt["fight_t"]) + dt
			_zone(sim, mt, dt)
			_track_cc(sim, mt, dt)
			_summons_follow(sim, mt)
			if float(mt["fight_t"]) >= Balance.ARENA_PVP_STEALTH_REVEAL_S:
				for s in SIDES:
					for e: SimEntity in fighters(sim, mt, s):
						if e.stealth_left > 0.0:
							e.stealth_left = 0.0     # §5: furtividade cai aos 150 s
			var a := alive_count(sim, mt, "A")
			var b := alive_count(sim, mt, "B")
			if a == 0 or b == 0:
				_end(sim, mt, "draw" if a == 0 and b == 0 else ("A" if b == 0 else "B"))
		"end":
			if float(mt["t"]) >= Balance.ARENA_PVP_END_S:
				_close(sim, mt)

## Preparo: ninguém sai da largada (a até 4 m do ponto).
static func _hold(sim: WorldSim, mt: Dictionary) -> void:
	for s in SIDES:
		var spots: Array = MapsCatalog.pvp_spawns(str(mt["map"]), s)
		var c: Vector3 = spots[0]
		for e: SimEntity in fighters(sim, mt, s):
			var d := Vector3(e.position.x - c.x, 0.0, e.position.z - c.z)
			if d.length() > 4.0:
				e.position = c + d.normalized() * 4.0

## Círculo: fora dele, PVP_ZONE_PCT % da vida máxima por s (sem esquiva, sem multiplicador PvP).
static func _zone(sim: WorldSim, mt: Dictionary, dt: float) -> void:
	var r := zone_radius(float(mt["fight_t"]), float(mt["radius"]))
	mt["zone_r"] = r
	if float(mt["fight_t"]) <= Balance.ARENA_PVP_SHRINK_S:
		return
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	for s in SIDES:
		for e: SimEntity in fighters(sim, mt, s):
			if not e.is_alive():
				continue
			if Vector2(e.position.x - c.x, e.position.z - c.z).length() <= r:
				continue
			var acc: float = float(mt["zone_acc"].get(e.id, 0.0)) + e.stats.max_hp * Balance.PVP_ZONE_PCT * 0.01 * dt
			var hit := int(acc)
			mt["zone_acc"][e.id] = acc - float(hit)
			if hit > 0:
				var side := e.pvp_side
				e.pvp_side = ""                     # sem o multiplicador PvP
				sim._deal_damage(e, e, hit, false, false, "dot_zone", null, false)
				e.pvp_side = side
				if e.hp <= 0.0 and e.is_alive():
					sim._kill(e, e)

## Controle seguido (AC3): maior tempo contínuo sem poder agir (atordoado) de alguém na luta; preso ainda golpeia.
static func _track_cc(sim: WorldSim, mt: Dictionary, dt: float) -> void:
	for s in SIDES:
		for e: SimEntity in fighters(sim, mt, s):
			if not e.is_alive():
				mt["cc"].erase(e.id)
				continue
			if e.state == SimEntity.State.STUNNED:
				var t: float = float(mt["cc"].get(e.id, 0.0)) + dt
				mt["cc"][e.id] = t
				mt["cc_max"] = maxf(float(mt["cc_max"]), t)
			else:
				mt["cc"].erase(e.id)

## Fora do círculo que já está fechando (a cura cai para PVP_ZONE_HEAL_MULT).
static func outside_zone(sim: WorldSim, e: SimEntity) -> bool:
	var mt: Dictionary = sim.pvp.get("match", {})
	if str(mt.get("phase", "")) != "fight" or float(mt.get("fight_t", 0.0)) <= Balance.ARENA_PVP_SHRINK_S:
		return false
	var c := MapsCatalog.pvp_center(str(mt["map"]))
	return Vector2(e.position.x - c.x, e.position.z - c.z).length() > float(mt.get("zone_r", mt["radius"]))

static func _rooted(e: SimEntity) -> bool:
	for d in e.debuffs:
		if str(d.get("kind", "")) == "root":
			return true
	return false

## Invocação de quem morreu na arena some junto (não segura a vitória).
static func _summons_follow(sim: WorldSim, mt: Dictionary) -> void:
	var m: Dictionary = sim.maps.get(str(mt["map"]), {})
	if m.is_empty():
		return
	for e: SimEntity in (m["entities"] as Array).duplicate():
		if e.kind != SimEntity.Kind.SUMMON:
			continue
		var o: SimEntity = sim.entities.get(e.owner_id)
		if o == null or not o.is_alive() or o.map_id != e.map_id:
			sim.despawn(e)

## Resultado: "A"/"B" (vencedor), "draw" (os dois caem no mesmo tick: derrota para os dois, sem perder classificação),
## "left" (o jogador saiu). Paga, grava e mostra o placar por ARENA_PVP_END_S.
static func _end(sim: WorldSim, mt: Dictionary, result: String) -> void:
	mt["phase"] = "end"
	mt["t"] = 0.0
	mt["result"] = result
	var summary := _pay(sim, mt, result)
	sim.pvp["last"] = summary
	Events.post(&"pvp_changed", "end")
	if sim.player != null and sim.player.pvp_side == "A":
		var won := result == "A"
		Events.post(&"notification", ("Vitória na Arena! +%d Insígnias." if won else "Derrota na Arena. +%d Insígnias.") % int(summary["coins"]))

static func _pay(sim: WorldSim, mt: Dictionary, result: String) -> Dictionary:
	var fmt := str(mt["format"])
	var summary := {"format": fmt, "result": result, "time": float(mt["fight_t"]), "map": str(mt["map"]), "coins": 0, "rating": 0, "delta": 0,
		"cc_max": float(mt["cc_max"]), "foes": (mt["foes"] as Array).duplicate(true), "rival": str(mt["rival"])}
	var p := sim.player
	if not bool(mt["rated"]) or p == null or not (mt["sides"]["A"] as Array).has(p.id):
		return summary
	var day := int(float(sim.pvp["clock"]) / Balance.PVP_DAY_S)
	var dd: Dictionary = sim.pvp["day"]
	if int(dd["d"]) != day:
		dd["d"] = day
		dd["n"] = 0
	sim.pvp["fights"] = int(sim.pvp["fights"]) + 1
	var won := result == "A"
	var ra := int(sim.pvp["rating"][fmt])
	var rb := 0.0
	for f in mt["foes"]:
		rb += float(f["rating"])
	rb = rb / maxf(1.0, float((mt["foes"] as Array).size())) if not (mt["foes"] as Array).is_empty() else float(ra)
	var nr := ra
	if result == "left":
		nr = elo(ra, rb, 0.0)
	elif result != "draw":
		nr = elo(ra, rb, 1.0 if won else 0.0)
	sim.pvp["rating"][fmt] = nr
	sim.pvp["peak"][fmt] = maxi(int(sim.pvp["peak"][fmt]), nr)
	if tier_rank(tier_of(nr)) > tier_rank(str(sim.pvp["best"])):
		sim.pvp["best"] = tier_of(nr)
	for f in mt["foes"]:                       # os bots da tabela mexem também
		var b: Dictionary = sim.pvp["bots"].get(str(f["name"]), {})
		if not b.is_empty() and result != "draw":
			b["rating"] = elo(float(b["rating"]), float(ra), 0.0 if won else 1.0)
	if won:
		sim.pvp["wins"] = int(sim.pvp["wins"]) + 1
	else:
		sim.pvp["losses"] = int(sim.pvp["losses"]) + 1
	var coins := 0
	if result != "left":
		dd["n"] = int(dd["n"]) + 1
		coins = coins_for(won, int(dd["n"]))
		p.add_item(INSIGNIA, coins)
	summary["coins"] = coins
	summary["rating"] = nr
	summary["delta"] = nr - ra
	return summary

## Sair já (placar/fechar): o jogador saiu no meio = derrota.
static func finish(sim: WorldSim, reason: String) -> Dictionary:
	var mt: Dictionary = sim.pvp.get("match", {})
	if mt.is_empty():
		return {}
	if str(mt["phase"]) != "end":
		_end(sim, mt, "left" if reason == "left" else ("B" if reason == "leave" else reason))
	_close(sim, mt)
	return sim.pvp["last"]

static func leave(sim: WorldSim) -> void:
	finish(sim, "leave")

## Todos voltam: recrutas somem, o rival volta ao nível dele, o resto para onde estava (vivo, sem lado).
static func _close(sim: WorldSim, mt: Dictionary) -> void:
	sim.pvp["match"] = {}
	_leave_party(sim, mt)
	var map_id := str(mt["map"])
	for id in mt["spawned"]:
		var e: SimEntity = sim.entities.get(int(id))
		if e != null:
			sim.despawn(e)
	if sim.maps.has(map_id):
		for e: SimEntity in (sim.maps[map_id]["entities"] as Array).duplicate():
			if e.kind == SimEntity.Kind.SUMMON:
				sim.despawn(e)
	var i := 0
	for id in mt["restore"]:
		var e: SimEntity = sim.entities.get(int(id))
		if e == null:
			continue
		var r: Dictionary = mt["restore"][id]
		e.pvp_side = ""
		e.recompute_stats()                     # vida volta ao normal
		e.cc_dr.clear()
		if not e.is_alive():
			e.set_state(SimEntity.State.IDLE)
			e.dead_time = 0.0
			Events.post(&"entity_respawned", e.id)
		if r.has("level") and int(r["level"]) != e.level:
			RosterSystem.set_level(sim, e, int(r["level"]), str(r["build"]))
			e.xp = int(r["xp"])
		e.heal_full()
		var to: Vector3 = (r["pos"] as Vector3) + Vector3(0.8 * float(i % 3), 0.0, 0.8 * float(i / 3)) * (0.0 if e == sim.player else 1.0)
		if e.map_id == map_id:
			PortalSystem.change_map(sim, e, str(r["map"]), to)
		i += 1
	for e: SimEntity in sim.entities.values():
		if e.pvp_side != "" and e.map_id != map_id:
			e.pvp_side = ""
			e.recompute_stats()
	Events.post(&"pvp_changed", "closed")

# ---------------------------------------------------------------------------
# LOJA

## Faixa exigida por um item da loja ("" = nenhuma) contra a melhor faixa já alcançada.
static func shop_error(sim: WorldSim, p: SimEntity, item_id: String) -> String:
	_defaults(sim)
	if p == null:
		return "Indisponível agora."
	var it: Dictionary = Balance.PVP_SHOP.get(item_id, {})
	if it.is_empty():
		return "Item desconhecido."
	var tier := str(it.get("tier", ""))
	if tier != "" and tier_rank(str(sim.pvp["best"])) < tier_rank(tier):
		return "Pede a faixa %s." % tier
	if str(it["kind"]) == "title" and str(it["title"]) in titles_of(sim, p):
		return "Você já tem esse título."
	if str(it["kind"]) == "mount" and MountSystem.unlocked(p, str(it["mount"])):
		return "Você já tem essa montaria."
	if int(p.inventory.get(INSIGNIA, 0)) < int(it["cost"]):
		return "Insígnias insuficientes (%d)." % int(it["cost"])
	return ""

static func shop_buy(sim: WorldSim, p: SimEntity, item_id: String) -> String:
	var err := shop_error(sim, p, item_id)
	if err != "":
		return err
	var it: Dictionary = Balance.PVP_SHOP[item_id]
	p.remove_item(INSIGNIA, int(it["cost"]))
	match str(it["kind"]):
		"item":
			p.add_item(str(it["item"]), int(it.get("count", 1)))
		"title":
			_grant_title(sim, p, str(it["title"]))
		"mount":
			p.mount_cosmetics["kind:" + str(it["mount"])] = true
			MountSystem.set_kind(sim, p, str(it["mount"]), false)
	Events.post(&"pvp_changed", "shop")
	return ""

static func titles_of(sim: WorldSim, p: SimEntity) -> Array:
	return p.raid.get("titles", []) if p != null else []

## Título vai para a lista do personagem (a mesma das raides, SimEntity.raid["titles"]).
static func _grant_title(sim: WorldSim, p: SimEntity, title: String) -> void:
	if p == null or title == "":
		return
	var ts: Array = p.raid.get("titles", [])
	if not (title in ts):
		ts.append(title)
		p.raid["titles"] = ts
	if not (title in sim.pvp["titles"]):
		sim.pvp["titles"].append(title)
	if p == sim.player:
		Events.post(&"notification", "Novo título: %s." % title)

# ---------------------------------------------------------------------------
# ESTADO PARA A UI

## Janela do Mestre da Arena e placar do HUD.
static func status(sim: WorldSim) -> Dictionary:
	_defaults(sim)
	var mt: Dictionary = sim.pvp["match"]
	var o := {"rating": (sim.pvp["rating"] as Dictionary).duplicate(), "peak": (sim.pvp["peak"] as Dictionary).duplicate(), "best": str(sim.pvp["best"]),
		"season": int(sim.pvp["season"]["n"]), "season_left": maxf(0.0, Balance.PVP_SEASON_H * 3600.0 - float(sim.pvp["season"]["t"])),
		"fights": int(sim.pvp["fights"]), "wins": int(sim.pvp["wins"]), "losses": int(sim.pvp["losses"]),
		"insignias": int(sim.player.inventory.get(INSIGNIA, 0)) if sim.player else 0, "today": int(sim.pvp["day"]["n"]) if int(sim.pvp["day"]["d"]) == int(float(sim.pvp["clock"]) / Balance.PVP_DAY_S) else 0,
		"last": (sim.pvp["last"] as Dictionary).duplicate(true), "match": {}}
	if not mt.is_empty():
		var sides := {}
		for s in SIDES:
			sides[s] = fighters(sim, mt, s).map(func(e: SimEntity): return {"id": e.id, "name": e.name, "hp": e.hp / maxf(1.0, e.stats.max_hp), "alive": e.is_alive(),
				"cls": e.class_def.id if e.class_def else ""})
		var left := Balance.ARENA_PVP_PREP_S - float(mt["t"]) if str(mt["phase"]) == "prep" else (Balance.ARENA_PVP_SHRINK_S - float(mt["fight_t"]))
		o["match"] = {"format": str(mt["format"]), "phase": str(mt["phase"]), "time": float(mt["fight_t"]), "left": left, "sides": sides,
			"zone_r": float(mt.get("zone_r", mt["radius"])), "result": str(mt["result"]), "map": str(mt["map"])}
	return o
