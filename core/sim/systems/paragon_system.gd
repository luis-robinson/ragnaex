class_name ParagonSystem
extends RefCounted
## Maestria do 60 (Paragon; GDD design/gdd/fim-de-jogo-60.md §7, pacote E1). Sem estado próprio: vive em
## SimEntity.paragon_xp / paragon_level / paragon_alloc (+ paragon_bonus, a soma em formato de buff que o
## recompute_stats lê). No 60 o XP vem para cá (ProgressionSystem.gain_xp); cada nível dá 1 ponto; o jogador põe cada
## ponto numa stat das 4 abas (teto Balance.PARAGON_CAP fora de Atributos) e reseta de graça.
## Bots no 60 (D9) não juntam XP próprio: acompanham o nível do jogador (bot_catchup) e gastam por papel (bot_spend).
## Ex.: `ParagonSystem.add(sim, p, "atk_pct", 10)`; `ParagonSystem.reset(sim, p)`; `ParagonSystem.info(p)`.

## Abas da janela: [id, stats na ordem da tela]. Os números de cada ponto ficam em Balance.PARAGON_STEP.
const TABS := [
	["attributes", ["attr_FOR", "attr_AGI", "attr_INT", "attr_VIT", "attr_WILL"]],
	["attack", ["atk_pct", "matk_pct", "crit", "crit_dmg_pct", "aspd_pct", "aoe_pct"]],
	["defense", ["def_pct", "hp_pct", "dr_pct", "cc_resist_pct", "block"]],
	["utility", ["speed_pct", "mp_regen_pct", "mp_cost_pct", "gold_find_pct", "cdr"]],
]

## XP para subir do nível de Maestria `n` para n+1. Ex.: xp_for(0) = xp_for_level(59) × 0,5 (sem o XP_LATE_MULT do 45-60).
static func xp_for(n: int) -> int:
	return int(round(Balance.xp_base_for_level(Balance.MAX_LEVEL - 1) * Balance.XP_LEVEL_MULT * Balance.PARAGON_XP_MULT * (1.0 + Balance.PARAGON_XP_GROWTH * maxi(0, n))))

## A Maestria está aberta para `e` (nível 60)?
static func unlocked(e: SimEntity) -> bool:
	return e != null and e.level >= Balance.MAX_LEVEL

## Teto de pontos da stat (-1 = sem teto: atributos).
static func cap_of(stat: String) -> int:
	return -1 if stat.begins_with("attr_") else Balance.PARAGON_CAP

static func step_of(stat: String) -> float:
	return float(Balance.PARAGON_STEP.get(stat, 0.0))

static func tab_of(stat: String) -> String:
	for t in TABS:
		if stat in t[1]:
			return t[0]
	return ""

static func spent(e: SimEntity) -> int:
	var n := 0
	for k in e.paragon_alloc:
		n += int(e.paragon_alloc[k])
	return n

static func points_free(e: SimEntity) -> int:
	return maxi(0, e.paragon_level - spent(e))

## Pontos que ainda cabem na stat (-1 = sem teto).
static func room(e: SimEntity, stat: String) -> int:
	var c := cap_of(stat)
	return -1 if c < 0 else maxi(0, c - int(e.paragon_alloc.get(stat, 0)))

## Motivo de recusar pôr pontos em `stat` ("" = pode).
static func add_error(e: SimEntity, stat: String) -> String:
	if not unlocked(e):
		return "A Maestria abre no nível %d." % Balance.MAX_LEVEL
	if not Balance.PARAGON_STEP.has(stat):
		return "Stat desconhecida."
	if points_free(e) <= 0:
		return "Sem pontos de Maestria."
	if room(e, stat) == 0:
		return "Essa stat já está no teto (%d)." % Balance.PARAGON_CAP
	return ""

## Põe até `n` pontos em `stat` (limitado pelos pontos livres e pelo teto). Devolve quantos entraram.
static func add(sim: WorldSim, e: SimEntity, stat: String, n: int = 1) -> int:
	if n <= 0 or add_error(e, stat) != "":
		return 0
	var k := mini(n, points_free(e))
	var r := room(e, stat)
	if r >= 0:
		k = mini(k, r)
	e.paragon_alloc[stat] = int(e.paragon_alloc.get(stat, 0)) + k
	_changed(sim, e)
	return k

## Devolve todos os pontos (grátis). Devolve quantos voltaram.
static func reset(sim: WorldSim, e: SimEntity) -> int:
	var n := spent(e)
	if n == 0:
		return 0
	e.paragon_alloc = {}
	_changed(sim, e)
	return n

## Refaz a soma em formato de buff (sem recalcular os stats).
static func refresh(e: SimEntity) -> void:
	e.paragon_bonus = {}
	for k in e.paragon_alloc:
		var pts := int(e.paragon_alloc[k])
		if pts <= 0:
			continue
		var v := step_of(str(k)) * pts
		e.paragon_bonus[k] = int(round(v)) if str(k).begins_with("attr_") else v

static func _changed(_sim: WorldSim, e: SimEntity) -> void:
	refresh(e)
	e.recompute_stats()
	Events.post(&"paragon_changed", e.id)

## XP depois do 60 (ProgressionSystem.gain_xp). Só o jogador junta: bots acompanham pelo bot_catchup.
static func gain(sim: WorldSim, e: SimEntity, amount: int) -> void:
	if amount <= 0 or not unlocked(e):
		return
	if e.kind == SimEntity.Kind.BOT:
		bot_catchup_one(sim, e)
		return
	e.paragon_xp += amount
	var up := 0
	while e.paragon_xp >= xp_for(e.paragon_level):
		e.paragon_xp -= xp_for(e.paragon_level)
		e.paragon_level += 1
		up += 1
	if up > 0:
		Events.post(&"paragon_changed", e.id)
		if e == sim.player:
			Events.post(&"notification", "Maestria %d! +%d ponto(s) para distribuir (janela Maestria)" % [e.paragon_level, up])
			bot_catchup(sim)

## Nível de Maestria que os bots acompanham (o do jogador; sem jogador = 0).
static func pace_level(sim: WorldSim) -> int:
	return sim.player.paragon_level if sim.player != null else 0

## Todos os bots no 60 sobem até o nível de Maestria do jogador (D9). Devolve quantos subiram.
static func bot_catchup(sim: WorldSim) -> int:
	var n := 0
	var to := pace_level(sim)
	if to <= 0:
		return 0
	for id in sim.entities:
		var b: SimEntity = sim.entities[id]
		if b.kind == SimEntity.Kind.BOT and b.paragon_level < to and unlocked(b):
			bot_catchup_one(sim, b)
			n += 1
	return n

static func bot_catchup_one(sim: WorldSim, b: SimEntity) -> void:
	var to := pace_level(sim)
	if b.kind != SimEntity.Kind.BOT or not unlocked(b) or b.paragon_level >= to:
		return
	b.paragon_level = to
	bot_spend(sim, b)

## Ordem de gasto do bot (Balance.PARAGON_BOT_ORDER pelo papel), com "main" trocado pelo atributo da build.
static func bot_order(sim: WorldSim, b: SimEntity) -> Array:
	var role := ProgressionSystem.role_of(sim, b)
	var order: Array = Balance.PARAGON_BOT_ORDER.get(role, Balance.PARAGON_BOT_ORDER["dps"])
	var attr := "FOR"
	if b.class_def:
		attr = str(b.class_def.build_by_id(ProgressionSystem.main_build(sim, b)).get("attr", "FOR"))
	var out: Array = []
	for st in order:
		out.append("attr_" + attr if st == "main" else str(st))
	return out

## Bot gasta os pontos livres em rodízio pela ordem do papel (stat no teto sai da roda). Determinístico.
static func bot_spend(sim: WorldSim, b: SimEntity) -> void:
	var free := points_free(b)
	if free <= 0:
		return
	var order := bot_order(sim, b)
	var k := spent(b)
	while free > 0:
		var placed := false
		for j in range(order.size()):
			var st: String = order[(k + j) % order.size()]
			if room(b, st) != 0:
				b.paragon_alloc[st] = int(b.paragon_alloc.get(st, 0)) + 1
				k += j + 1
				placed = true
				break
		if not placed:
			break
		free -= 1
	refresh(b)
	b.recompute_stats()

## Resumo para a janela: nível, XP, XP do próximo, pontos livres/gastos, aberta.
static func info(e: SimEntity) -> Dictionary:
	if e == null:
		return {}
	return {"unlocked": unlocked(e), "level": e.paragon_level, "xp": e.paragon_xp, "need": xp_for(e.paragon_level),
		"free": points_free(e), "spent": spent(e), "alloc": e.paragon_alloc.duplicate()}

## Save: campo opcional "paragon" = {"xp", "level", "alloc"} (GDD §8).
static func to_save(e: SimEntity) -> Dictionary:
	return {"xp": e.paragon_xp, "level": e.paragon_level, "alloc": e.paragon_alloc.duplicate()}

## Save antigo (sem o campo) = 0. Stat que saiu do jogo ou acima do teto volta como ponto livre.
static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.paragon_xp = 0
	e.paragon_level = 0
	e.paragon_alloc = {}
	var pg = d.get("paragon")
	if pg is Dictionary:
		e.paragon_xp = maxi(0, int(pg.get("xp", 0)))
		e.paragon_level = maxi(0, int(pg.get("level", 0)))
		var al = pg.get("alloc")
		if al is Dictionary:
			var left := e.paragon_level
			for k in al:
				var st := str(k)
				if not Balance.PARAGON_STEP.has(st):
					continue
				var pts := mini(maxi(0, int(al[k])), left)
				if cap_of(st) >= 0:
					pts = mini(pts, cap_of(st))
				if pts > 0:
					e.paragon_alloc[st] = pts
					left -= pts
	refresh(e)

## Dev/revisão: dá `n` níveis de Maestria (sem XP).
static func dev_grant(sim: WorldSim, e: SimEntity, n: int) -> void:
	e.paragon_level += maxi(0, n)
	Events.post(&"paragon_changed", e.id)
	if e == sim.player:
		bot_catchup(sim)
