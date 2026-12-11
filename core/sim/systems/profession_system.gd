class_name ProfessionSystem
extends RefCounted
## Profissões (design/gdd/profissoes.md §3.6): nível 1-`Balance.PROF_MAX_LEVEL` por profissão, XP por ação.
## Estado só em `SimEntity.professions` = {prof: {"level": int, "xp": int}} (+ chaves extras de cada profissão,
## ex. "legends" da pesca). Save: campo opcional `professions` (save antigo = tudo no 1). Sem estado próprio.
## API usada pela Pesca/Cozinha e pela Mineração/Lapidação (outro pacote): não mude as assinaturas.

const IDS := ["fishing", "mining", "lapidary", "cooking"]
const NAMES := {"fishing": "Pesca", "mining": "Mineração", "lapidary": "Lapidação", "cooking": "Culinária"}

## Nível da profissão (1 quando nunca usou).
static func level(e: SimEntity, prof: String) -> int:
	if e == null:
		return 1
	var d = e.professions.get(prof)
	if d is Dictionary:
		return clampi(int(d.get("level", 1)), 1, Balance.PROF_MAX_LEVEL)
	return 1

## XP guardado no nível atual.
static func xp(e: SimEntity, prof: String) -> int:
	var d = e.professions.get(prof)
	return int(d.get("xp", 0)) if d is Dictionary else 0

## XP para sair do nível `lv` (`PROF_XP_LEVEL_BASE` + `PROF_XP_LEVEL_STEP`·(lv−1), curva suave).
static func xp_for(lv: int) -> int:
	return int(Balance.PROF_XP_LEVEL_BASE + Balance.PROF_XP_LEVEL_STEP * pow(float(maxi(lv, 1) - 1), Balance.PROF_XP_LEVEL_POW))

## Escala do XP pelo alvo (GDD §4): clamp(1 + (alvo − nível)/10, 0.1, 2.0). alvo < 1 = 1.0.
static func scale_for(lv: int, target_level: int) -> float:
	if target_level < 1:
		return 1.0
	return clampf(1.0 + float(target_level - lv) / 10.0, Balance.PROF_XP_SCALE_MIN, Balance.PROF_XP_SCALE_MAX)

## Soma XP na profissão. `target_level` >= 1 escala pelo nível da água/veio/receita. Devolve níveis ganhos.
static func add_xp(sim: WorldSim, e: SimEntity, prof: String, amount: int, target_level := -1) -> int:
	if e == null or not (prof in IDS) or amount <= 0:
		return 0
	var lv := level(e, prof)
	if lv >= Balance.PROF_MAX_LEVEL:
		return 0
	var gain := maxi(1, int(round(float(amount) * scale_for(lv, target_level))))
	var d: Dictionary = _entry(e, prof)
	var x := int(d.get("xp", 0)) + gain
	var ups := 0
	while lv < Balance.PROF_MAX_LEVEL and x >= xp_for(lv):
		x -= xp_for(lv)
		lv += 1
		ups += 1
	if lv >= Balance.PROF_MAX_LEVEL:
		x = 0
	d["level"] = lv
	d["xp"] = x
	Events.post(&"profession_changed", e.id, prof, lv, ups)
	if ups > 0 and (sim == null or e == sim.player) and e.kind != SimEntity.Kind.BOT:
		Events.post(&"notification", "%s subiu para o nível %d" % [NAMES[prof], lv])
	return ups

## Entrada da profissão (cria no 1).
static func _entry(e: SimEntity, prof: String) -> Dictionary:
	if not (e.professions.get(prof) is Dictionary):
		e.professions[prof] = {"level": 1, "xp": 0}
	return e.professions[prof]

## Dado extra de uma profissão (ex. "legends" da pesca). Cria vazio.
static func extra(e: SimEntity, prof: String, key: String, default_value: Variant) -> Variant:
	var d := _entry(e, prof)
	if not d.has(key):
		d[key] = default_value
	return d[key]

## Resumo para a UI: [{id, name, level, xp, need, max}].
static func info(e: SimEntity) -> Array:
	var out: Array = []
	for p in IDS:
		var lv := level(e, p)
		out.append({"id": p, "name": NAMES[p], "level": lv, "xp": xp(e, p),
			"need": xp_for(lv) if lv < Balance.PROF_MAX_LEVEL else 0, "max": lv >= Balance.PROF_MAX_LEVEL})
	return out

## Save: cópia das profissões + a comida ativa (FishingSystem.food_to_save).
static func to_save(e: SimEntity) -> Dictionary:
	var out: Dictionary = {}
	for p in e.professions:
		if p in IDS and e.professions[p] is Dictionary:
			out[p] = (e.professions[p] as Dictionary).duplicate(true)
	var food := CookingSystem.food_to_save(e)
	if not food.is_empty():
		out["food"] = food
	return out

## Load: campo ausente/estranho = tudo no 1; nível fora da faixa é cortado.
static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.professions = {}
	var src = d.get("professions")
	if not (src is Dictionary):
		return
	for p in IDS:
		var v = src.get(p)
		if not (v is Dictionary):
			continue
		var nd: Dictionary = (v as Dictionary).duplicate(true)
		nd["level"] = clampi(int(nd.get("level", 1)), 1, Balance.PROF_MAX_LEVEL)
		nd["xp"] = maxi(0, int(nd.get("xp", 0)))
		e.professions[p] = nd
	if src.get("food") is Dictionary:
		CookingSystem.food_from_save(e, src["food"])
