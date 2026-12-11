class_name MiningSystem
extends RefCounted
## Mineração (GDD profissoes.md §3.2): os pontos `ore` da colheita (GatherSystem) viram veios com tier pela faixa do mapa
## (Balance.MINE_TIERS), tempo próprio (MINE_TIME, picareta acelera), volta em MINE_RESPAWN e chance de pedra bruta
## (rough_<tipo>_<tier da gema do mapa>). Veio rico (fixo por mapa) dá × MINE_RICH_MULT. Abaixo do nível de Mineração do
## veio sai só o minério (sem pedra, sem o bônus do rico): as missões de coleta seguem abertas. Sem estado próprio.
## Nó de veio (m["gather"]): os campos de sempre + "tier" (índice em MINE_TIERS), "rich", "gem_tier" (1..4).

const PROF := "mining"

## Índice do tier do veio pela faixa do mapa (o maior `level` <= level_range.x).
static func tier_for_level(lv: int) -> int:
	var t := 0
	for i in Balance.MINE_TIERS.size():
		if lv >= int(Balance.MINE_TIERS[i]["level"]):
			t = i
	return t

## Tier da gema (1 Lascada .. 4 Perfeita) pelo nível do mapa.
static func gem_tier_for_level(lv: int) -> int:
	var t := 1
	for cut in Balance.GEM_TIER_LEVELS:
		if lv >= int(cut):
			t += 1
	return t

## Completa um nó `ore` recém-espalhado (GatherSystem.spread_gather). `i` = índice do nó no mapa (rico: sorteio fixo pelo hash,
## sem gastar o gerador da colheita: as posições dos outros pontos não mudam).
static func setup_node(def: MapDef, node: Dictionary, i: int) -> void:
	var lv := def.level_range.x
	node["tier"] = tier_for_level(lv)
	node["gem_tier"] = gem_tier_for_level(lv)
	node["rich"] = float(absi(hash("%s|%d|%s" % [def.id, i, node["item"]])) % 10000) < Balance.MINE_RICH_CHANCE * 10000.0

static func is_vein(node: Dictionary) -> bool:
	return str(node.get("kind", "")) == "ore" and node.has("tier")

static func tier_def(node: Dictionary) -> Dictionary:
	return Balance.MINE_TIERS[int(node.get("tier", 0))]

## Nível de Mineração que o veio pede para dar pedra bruta / bônus do rico.
static func prof_req(node: Dictionary) -> int:
	return int(tier_def(node)["prof"])

## Melhor picareta da bolsa que `e` pode usar (0 = nenhuma; 1..4).
static func best_pick(e: SimEntity) -> int:
	var lv := ProfessionSystem.level(e, PROF)
	for n in range(Balance.MINE_PICK_SPEED.size(), 0, -1):
		if e.has_item(GemsCatalog.pick_id(n)) and lv >= int(Balance.MINE_PICK_PROF[n - 1]):
			return n
	return 0

## Segundos para minerar agora (picareta tira MINE_PICK_SPEED).
static func mine_time(e: SimEntity) -> float:
	var p := best_pick(e)
	return Balance.MINE_TIME * (1.0 - (float(Balance.MINE_PICK_SPEED[p - 1]) if p > 0 else 0.0))

## Chance de pedra bruta neste veio para `e` (0 abaixo do nível do veio).
static func gem_chance(e: SimEntity, node: Dictionary) -> float:
	if ProfessionSystem.level(e, PROF) < prof_req(node):
		return 0.0
	return Balance.MINE_GEM_CHANCE * (Balance.MINE_RICH_MULT if node.get("rich", false) else 1.0)

## Fim da barra: minério (× rico), talvez pedra bruta, XP de Mineração. Devolve {"ore", "n", "rough"} para avisos/testes.
## `force_gem` (testes): -1 sorteia, 0 nunca, 1 sempre (se o nível deixa).
static func finish(sim: WorldSim, e: SimEntity, node: Dictionary, force_gem: int = -1) -> Dictionary:
	var ok := ProfessionSystem.level(e, PROF) >= prof_req(node)
	var n := sim.rng.randi_range(int(node["min"]), int(node["max"]))
	if ok and node.get("rich", false):
		n = roundi(n * Balance.MINE_RICH_MULT)
	e.add_item(node["item"], n)
	var rough := ""
	var ch := gem_chance(e, node)
	var hit: bool = (sim.rng.randf() < ch) if force_gem < 0 else (force_gem > 0 and ch > 0.0)
	if hit:
		var types: Array = GemsCatalog.TYPES.keys()
		rough = GemsCatalog.rough_id(types[sim.rng.randi() % types.size()], int(node.get("gem_tier", 1)))
		if not e.bag_full_for(rough):
			e.add_item(rough, 1)
		else:
			rough = ""
	var bonus := Balance.MINE_PROF_XP_BONUS * (3 if node.get("rich", false) else 1)
	ProfessionSystem.add_xp(sim, e, PROF, Balance.MINE_PROF_XP, prof_req(node) + bonus)
	if e == sim.player:
		var txt := "Minerou %d %s" % [n, GameData.items[node["item"]].name]
		if rough != "":
			txt += " + %s!" % GameData.items[rough].name
		Events.post(&"notification", txt)
	return {"ore": node["item"], "n": n, "rough": rough}

## Veios do mapa (dicionários do m["gather"]).
static func veins(m: Dictionary) -> Array:
	return (m.get("gather", []) as Array).filter(func(g): return is_vein(g))

## O que os bots da faixa [lo, hi) mineram e lapidam (Casa de Leilões: entra nos materiais da faixa, AuctionSystem.band_pool):
## minério do tier, pedras brutas e gemas do tier de gema da faixa.
static func band_materials(lo: int, hi: int) -> Array:
	var out: Array = []
	for t in Balance.MINE_TIERS:
		if int(t["level"]) >= lo and int(t["level"]) < hi or tier_for_level(lo) == Balance.MINE_TIERS.find(t):
			if not out.has(str(t["ore"])):
				out.append(str(t["ore"]))
	var gt := gem_tier_for_level(lo)
	for gtype in GemsCatalog.TYPES:
		out.append(GemsCatalog.rough_id(gtype, gt))
		out.append(GemsCatalog.gem_id(gtype, gt))
	return out
