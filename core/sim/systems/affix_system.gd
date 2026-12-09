class_name AffixSystem
extends RefCounted
## Afixos da Mítica (M2; GDD fim-de-jogo-60-masmorras-raides §4, D4 a). Chamado pelo RiftSystem (prepare, on_kill, tick, info);
## valem na dificuldade Mítica das 5 Fendas. Sem relógio de corrida.
## Contrato:
## - Sorteio FIXO por nível (`affixes_for`, função pura, sem rng): L ímpar = Fortificado, L par = Tirânico; a partir de cada
##   Balance.MYTHIC_AFFIX_LEVELS (4, 7, 10) entra mais um de Balance.MYTHIC_AFFIX_POOL, na ordem (L + 2i) % 5 (três sempre distintos).
##   O mesmo nível dá os mesmos afixos em qualquer mapa.
## - Estado: sim.rift_run["affix"] (fora do save; some com a corrida) = {ids, tribute (mortes do grupo), dead {id: true},
##   inspirers [ids], insp_done, insp_t, pools [{id, pos, radius, until, next}], volc_t, orbs [{id, at}], orb_t, stats {...}}.
##   Criado na 1ª consulta (`state`): Normal/Heroica = ids vazio (nada acontece).
## - Fortificado/Tirânico e Tributo: rift_hp_mult/rift_atk_mult por entidade no `prepare` (depois da escala da Fenda).
##   Tributo: cada personagem do mapa que morre = +MYTHIC_AFFIX_TRIBUTE.atk_pct % no ataque de todo monstro vivo e dos que nascerem
##   (teto MYTHIC_AFFIX_TRIBUTE.max_pct).
## - Vulcânico: círculo avisado (m["hazards"], BossSignatures.add_hazard + Events.hazard_placed: vermelho-laranja) nos pés de quem
##   está longe da briga; o dono é o monstro na briga mais perto (morreu = o círculo some).
## - Sanguinário: monstro (não chefe, não orbe) morto deixa poça (run.pools; desenho = Events.trap_placed kind "miasma": névoa verde
##   doente, não é aviso de dano) que cura monstros dentro; quem é curado ganha o buff `affix_sanguine`.
## - Inspirador: 1 por bando (spawners do bando em MapDef.dungeon.packs; Fenda pequena = cada spawner) com >= 2 vivos, escolhido uma
##   vez; buff `affix_inspiring` (auréola) e, a cada pulso, cc_immune_left + buff `affix_inspired` nos monstros vizinhos. Nunca chefe.
## - Explosivo: orbe `mythic_orb` (1 de vida, parado, buff `affix_orb`) perto de um monstro na briga; vivo depois de `fuse` s
##   estoura em % da vida de todo personagem a até `radius` m e some (despawn, sem saque/XP/poça).
## Ex.: `AffixSystem.affixes_for(10)` = ["tyrannical", "volcanic", "inspiring", "tribute"]; `AffixSystem.rows(7)`.

const NAMES := {"fortified": "Fortificado", "tyrannical": "Tirânico", "volcanic": "Vulcânico", "sanguine": "Sanguinário",
	"inspiring": "Inspirador", "explosive": "Explosivo", "tribute": "Tributo"}
const ORB_BUFF := "affix_orb"
const INSPIRING_BUFF := "affix_inspiring"
const INSPIRED_BUFF := "affix_inspired"
const SANGUINE_BUFF := "affix_sanguine"
const POOL_KIND := "miasma"                 # canal de desenho de nuvem no chão (FxManager._miasma_fx)
const FOREVER := 999999.0
static var enabled := true        # false = sem afixos (A/B: dungeon_probe --no_affixes)

## Afixos do nível `level` da Mítica (ids). Determinístico; [] abaixo de 1.
static func affixes_for(level: int) -> Array:
	if level < 1:
		return []
	var out: Array = ["fortified" if level % 2 == 1 else "tyrannical"]
	var pool: Array = Balance.MYTHIC_AFFIX_POOL
	var n := 0
	for lv in Balance.MYTHIC_AFFIX_LEVELS:
		if level >= int(lv):
			n += 1
	for i in mini(n, pool.size()):
		out.append(pool[(level + 2 * i) % pool.size()])
	return out

## Texto curto de um afixo (números do Balance).
static func text_of(id: String) -> String:
	match id:
		"fortified":
			return "Bandos: vida ×%s, ataque ×%s." % [_n(Balance.MYTHIC_AFFIX_FORTIFIED["hp"]), _n(Balance.MYTHIC_AFFIX_FORTIFIED["atk"])]
		"tyrannical":
			return "Chefes: vida ×%s, ataque ×%s." % [_n(Balance.MYTHIC_AFFIX_TYRANNICAL["hp"]), _n(Balance.MYTHIC_AFFIX_TYRANNICAL["atk"])]
		"volcanic":
			return "Círculos de fogo caem sob quem fica longe da briga."
		"sanguine":
			return "Monstro morto deixa uma poça que cura monstros (%d s)." % int(Balance.MYTHIC_AFFIX_SANGUINE["duration"])
		"inspiring":
			return "Um monstro por bando deixa os vizinhos imunes a controle (nunca chefes)."
		"explosive":
			return "Orbes de 1 golpe estouram em %d s (%d%% da vida do grupo)." % [int(Balance.MYTHIC_AFFIX_EXPLOSIVE["fuse"]), int(Balance.MYTHIC_AFFIX_EXPLOSIVE["hp_pct"])]
		"tribute":
			return "Cada morte do grupo: monstros +%d%% de ataque até o fim (no máximo +%d%%)." % [int(Balance.MYTHIC_AFFIX_TRIBUTE["atk_pct"]), int(Balance.MYTHIC_AFFIX_TRIBUTE["max_pct"])]
	return ""

static func _n(x: Variant) -> String:
	return ("%.2f" % float(x)).rstrip("0").rstrip(".").replace(".", ",")

## Linhas da janela da Pedra: [{id, name, text}] do nível `level`.
static func rows(level: int) -> Array:
	return affixes_for(level).map(func(id): return {"id": id, "name": NAMES[id], "text": text_of(id)})

## Estado da corrida aberta ({} sem corrida). Criado na 1ª consulta.
static func state(sim: WorldSim) -> Dictionary:
	var run := sim.rift_run
	if run.is_empty():
		return {}
	if not run.has("affix"):
		var mythic := str(run.get("difficulty", "mythic")) == "mythic"
		run["affix"] = {"ids": affixes_for(int(run.get("level", 1))) if mythic and enabled else [], "tribute": 0, "dead": {}, "inspirers": [],
			"insp_done": false, "insp_t": 0.0, "pools": [], "volc_t": sim.time + float(Balance.MYTHIC_AFFIX_VOLCANIC["every"]),
			"orbs": [], "orb_t": sim.time + float(Balance.MYTHIC_AFFIX_EXPLOSIVE["every"]),
			"stats": {"volcanic": 0, "pools": 0, "healed": 0, "inspired": 0, "orbs": 0, "orbs_killed": 0, "orbs_burst": 0}}
	return run["affix"]

## Troca os afixos da corrida (testes/fotos). Não mexe em quem já nasceu.
static func force(sim: WorldSim, ids: Array) -> void:
	var st := state(sim)
	if not st.is_empty():
		st["ids"] = ids.duplicate()

## O afixo `id` vale na corrida aberta.
static func on(sim: WorldSim, id: String) -> bool:
	var st := state(sim)
	return not st.is_empty() and (st["ids"] as Array).has(id)

static func is_orb(e: SimEntity) -> bool:
	return e != null and e.monster_def != null and e.monster_def.id == str(Balance.MYTHIC_AFFIX_EXPLOSIVE["monster"])

## Ataque × do Tributo agora (1 sem mortes).
## Ex.: 3 mortes = 1,15; 25 mortes = 1,5 (teto max_pct).
static func tribute_mult(st: Dictionary) -> float:
	var pct := minf(float(Balance.MYTHIC_AFFIX_TRIBUTE["atk_pct"]) * int(st.get("tribute", 0)), float(Balance.MYTHIC_AFFIX_TRIBUTE["max_pct"]))
	return 1.0 + pct / 100.0

## (vida ×, ataque ×) de Fortificado/Tirânico para um monstro com os afixos `ids`. Ex.: scale_of(["fortified"], false) = (1,3; 1,15).
static func scale_of(ids: Array, is_boss: bool) -> Vector2:
	if is_boss and ids.has("tyrannical"):
		return Vector2(float(Balance.MYTHIC_AFFIX_TYRANNICAL["hp"]), float(Balance.MYTHIC_AFFIX_TYRANNICAL["atk"]))
	if not is_boss and ids.has("fortified"):
		return Vector2(float(Balance.MYTHIC_AFFIX_FORTIFIED["hp"]), float(Balance.MYTHIC_AFFIX_FORTIFIED["atk"]))
	return Vector2.ONE

## Monstro nascendo na Mítica (fim do RiftSystem.prepare): Fortificado/Tirânico/Tributo; o orbe volta a 1 de vida.
static func prepare(sim: WorldSim, e: SimEntity) -> void:
	var st := state(sim)
	if st.is_empty() or (st["ids"] as Array).is_empty():
		return
	if is_orb(e):
		e.monster_def = GameData.monsters[str(Balance.MYTHIC_AFFIX_EXPLOSIVE["monster"])]     # sem eco do 60: 1 de vida
		e.rift_hp_mult = 1.0
		e.rift_atk_mult = 1.0
		return
	var ids: Array = st["ids"]
	var k := scale_of(ids, e.monster_def.is_boss)
	e.rift_hp_mult *= k.x
	e.rift_atk_mult *= k.y
	if ids.has("tribute"):
		e.rift_atk_mult *= tribute_mult(st)

## Monstro morto no mapa da corrida (RiftSystem.on_kill): poça do Sanguinário.
static func on_kill(sim: WorldSim, mob: SimEntity) -> void:
	# lacaio de chefe (0 XP) não deixa poça: senão a arena do chefe vira cura sem fim (sonda L9: Mestra dos Cães 869 s)
	if not on(sim, "sanguine") or mob.monster_def == null or mob.monster_def.is_boss or mob.monster_def.xp <= 0 or is_orb(mob):
		return
	place_pool(sim, mob.map_id, mob.position)

## Poça do Sanguinário em `pos` (a mais velha sai acima do teto).
static func place_pool(sim: WorldSim, map_id: String, pos: Vector3) -> Dictionary:
	var st := state(sim)
	var S: Dictionary = Balance.MYTHIC_AFFIX_SANGUINE
	var pools: Array = st["pools"]
	while pools.size() >= int(S["max"]):
		Events.post(&"trap_removed", int(pools[0]["id"]), false)
		pools.remove_at(0)
	var p := {"id": sim._next_trap_id, "pos": Vector3(pos.x, 0.0, pos.z), "radius": float(S["radius"]), "until": sim.time + float(S["duration"]),
		"next": sim.time + float(S["pulse"]), "map": map_id}
	sim._next_trap_id += 1
	pools.append(p)
	st["stats"]["pools"] = int(st["stats"]["pools"]) + 1
	Events.post(&"trap_placed", int(p["id"]), POOL_KIND, p["pos"], float(p["radius"]), map_id)
	return p

## A cada tick com a corrida aberta (RiftSystem.tick).
static func tick(sim: WorldSim, _dt: float) -> void:
	var st := state(sim)
	if st.is_empty() or (st["ids"] as Array).is_empty():
		return
	var m: Dictionary = sim.maps.get(str(sim.rift_run["map"]), {})
	if m.is_empty():
		return
	var ids: Array = st["ids"]
	if ids.has("tribute"):
		_tribute_scan(sim, m, st)
	if ids.has("inspiring"):
		_inspire(sim, m, st)
	if not (st["pools"] as Array).is_empty():
		_pools(sim, m, st)
	if not (st["orbs"] as Array).is_empty():
		_orbs(sim, m, st)
	var volc: bool = ids.has("volcanic") and sim.time >= float(st["volc_t"])
	var expl: bool = ids.has("explosive") and sim.time >= float(st["orb_t"])
	if not volc and not expl:
		return
	var fight := _engaged(sim, m)
	if volc:
		st["volc_t"] = sim.time + float(Balance.MYTHIC_AFFIX_VOLCANIC["every"])
		_volcanic(sim, m, st, fight)
	if expl:
		st["orb_t"] = sim.time + float(Balance.MYTHIC_AFFIX_EXPLOSIVE["every"])
		if not fight.is_empty():
			spawn_orb(sim, m, fight[sim.rng.randi() % fight.size()])

## Monstros vivos brigando com alguém (alvo = personagem), sem orbes.
static func _engaged(sim: WorldSim, m: Dictionary) -> Array:
	var out: Array = []
	for o: SimEntity in m["entities"]:
		if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or o.aggro_target < 0 or is_orb(o):
			continue
		var t: SimEntity = sim.entities.get(o.aggro_target)
		if t != null and t.is_character() and t.map_id == o.map_id:
			out.append(o)
	return out

## Tributo: personagem do mapa que acabou de morrer = +1 (volta a valer quando ele renasce e morre de novo).
static func _tribute_scan(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var dead: Dictionary = st["dead"]
	for o: SimEntity in m["entities"]:
		if not o.is_character():
			continue
		if not o.is_alive():
			if not dead.has(o.id):
				dead[o.id] = true
				add_tribute(sim, m)
		elif dead.has(o.id):
			dead.erase(o.id)

## +1 morte no Tributo: todo monstro vivo do mapa sobe junto.
static func add_tribute(sim: WorldSim, m: Dictionary) -> void:
	var st := state(sim)
	var before := tribute_mult(st)
	st["tribute"] = int(st["tribute"]) + 1
	var ratio := tribute_mult(st) / before
	for o: SimEntity in m["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.is_alive() and o.rift_level > 0 and not is_orb(o):
			o.rift_atk_mult *= ratio
			o.recompute_stats()
	Events.post(&"notification", "Tributo: uma queda alimenta a Fenda (monstros +%d%% de ataque)." % roundi((tribute_mult(st) - 1.0) * 100.0))

## Inspirador: escolhe 1 por bando (uma vez) e renova a imunidade nos vizinhos a cada pulso.
static func _inspire(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var I: Dictionary = Balance.MYTHIC_AFFIX_INSPIRING
	if not bool(st["insp_done"]):
		st["insp_done"] = true
		pick_inspirers(sim, m)
	if sim.time < float(st["insp_t"]):
		return
	st["insp_t"] = sim.time + float(I["pulse"])
	var r2: float = float(I["radius"]) * float(I["radius"])
	var keep: float = float(I["keep"])
	var live: Array = []
	for id in st["inspirers"]:
		var src: SimEntity = sim.entities.get(int(id))
		if src == null or not src.is_alive() or src.map_id != m["def"].id:
			continue
		live.append(id)
		for t: SimEntity in m["entities"]:
			if t == src or t.kind != SimEntity.Kind.MONSTER or not t.is_alive() or t.monster_def.is_boss or is_orb(t):
				continue
			if t.position.distance_squared_to(src.position) > r2:
				continue
			t.cc_immune_left = maxf(t.cc_immune_left, keep)
			_keep_buff(t, INSPIRED_BUFF, keep)
	st["inspirers"] = live

## O inspirador de cada bando: o 1º vivo (não chefe) dos spawners do bando, se o bando tem >= 2 vivos.
static func pick_inspirers(sim: WorldSim, m: Dictionary) -> Array:
	var st := state(sim)
	var sps: Array = m["spawners"]
	var groups: Array = []
	for pk in (m["def"] as MapDef).dungeon.get("packs", []):
		groups.append((pk as Dictionary).get("spawners", []))
	if groups.is_empty():
		for i in sps.size():
			groups.append([i])
	var out: Array = []
	for g in groups:
		var alive: Array = []
		for i in g:
			if int(i) >= sps.size():
				continue
			for id in sps[int(i)]["alive"]:
				var o: SimEntity = sim.entities.get(int(id))
				if o != null and o.is_alive() and o.monster_def != null and not o.monster_def.is_boss and not is_orb(o):
					alive.append(o)
		if alive.size() < 2:
			continue
		var src: SimEntity = alive[0]
		out.append(src.id)
		src.put_buff({"id": "affix_inspiring", "remaining": FOREVER})
		Events.post(&"buff_applied", src.id, INSPIRING_BUFF, FOREVER)
	st["inspirers"] = out
	st["stats"]["inspired"] = out.size()
	return out

## Buff que só renova (sem somar): cria com aviso na 1ª vez.
static func _keep_buff(t: SimEntity, id: String, dur: float) -> void:
	for b in t.buffs:
		if b.get("id") == id:
			b["remaining"] = maxf(float(b.get("remaining", 0.0)), dur)
			return
	if id == INSPIRED_BUFF:
		t.put_buff({"id": "affix_inspired", "remaining": dur})
	else:
		t.put_buff({"id": "affix_sanguine", "remaining": dur})
	Events.post(&"buff_applied", t.id, id, dur)

## Poças: somem no fim; a cada pulso curam os monstros dentro.
static func _pools(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var S: Dictionary = Balance.MYTHIC_AFFIX_SANGUINE
	var pools: Array = st["pools"]
	for p in pools.duplicate():
		if sim.time >= float(p["until"]):
			pools.erase(p)
			Events.post(&"trap_removed", int(p["id"]), false)
			continue
		if sim.time < float(p["next"]):
			continue
		p["next"] = float(p["next"]) + float(S["pulse"])
		var c: Vector3 = p["pos"]
		var r: float = float(p["radius"])
		for o: SimEntity in m["entities"]:
			if o.kind != SimEntity.Kind.MONSTER or not o.is_alive() or is_orb(o):
				continue
			if Vector2(o.position.x - c.x, o.position.z - c.z).length() > r + o.radius:
				continue
			_keep_buff(o, SANGUINE_BUFF, float(S["pulse"]) + 0.4)
			if o.hp < o.stats.max_hp:
				sim._heal(o, o, maxi(1, roundi(o.stats.max_hp * float(S["heal_pct"]) / 100.0)), false)
				st["stats"]["healed"] = int(st["stats"]["healed"]) + 1

## Poça do Sanguinário em que `o` está ({} = nenhuma).
static func pool_at(sim: WorldSim, o: SimEntity) -> Dictionary:
	var st: Dictionary = sim.rift_run.get("affix", {}) if not sim.rift_run.is_empty() else {}
	for p in st.get("pools", []):
		var c: Vector3 = p["pos"]
		if Vector2(o.position.x - c.x, o.position.z - c.z).length() <= float(p["radius"]) + o.radius:
			return p
	return {}

## Vulcânico: quem está longe de todo monstro na briga (mas na briga) ganha um círculo nos pés.
static func _volcanic(sim: WorldSim, m: Dictionary, st: Dictionary, fight: Array) -> void:
	if fight.is_empty():
		return
	var V: Dictionary = Balance.MYTHIC_AFFIX_VOLCANIC
	for o: SimEntity in m["entities"]:
		if not o.is_character() or not o.is_alive():
			continue
		var near: SimEntity = null
		var nd := INF
		for f: SimEntity in fight:
			var d := Vector2(f.position.x - o.position.x, f.position.z - o.position.z).length()
			if d < nd:
				nd = d
				near = f
		if near == null or nd <= float(V["far"]) or nd > float(V["fight"]):
			continue
		place_volcanic(sim, m, near, o.position)

## Um círculo do Vulcânico em `pos` (dono = `owner`, o monstro na briga mais perto).
static func place_volcanic(sim: WorldSim, m: Dictionary, owner: SimEntity, pos: Vector3) -> Dictionary:
	var V: Dictionary = Balance.MYTHIC_AFFIX_VOLCANIC
	var p := Vector3(pos.x, 0.0, pos.z)
	var h := {"owner": owner.id, "pos": p, "radius": float(V["radius"]), "at": sim.time + float(V["delay"]), "power": float(V["power"]),
		"kind": SkillDef.Kind.MAGICAL, "effects": {}, "skill": str(V["fx"]), "affix": "volcanic"}
	BossSignatures.add_hazard(m, h, sim.time)
	Events.post(&"hazard_placed", (m["def"] as MapDef).id, p, float(V["radius"]), float(V["delay"]), str(V["fx"]))
	var st := state(sim)
	st["stats"]["volcanic"] = int(st["stats"]["volcanic"]) + 1
	return h

## Explosivo: um orbe perto de `near` (até `max` vivos).
static func spawn_orb(sim: WorldSim, m: Dictionary, near: SimEntity) -> SimEntity:
	var st := state(sim)
	var X: Dictionary = Balance.MYTHIC_AFFIX_EXPLOSIVE
	if (st["orbs"] as Array).size() >= int(X["max"]):
		return null
	var mdef: MonsterDef = GameData.monsters.get(str(X["monster"]))
	if mdef == null:
		return null
	var def: MapDef = m["def"]
	var o := sim.spawn_monster(mdef, def.id, MapGeometry.random_walkable(sim, def, near.position, float(X["spread"])))
	o.put_buff({"id": "affix_orb", "remaining": float(X["fuse"])})
	Events.post(&"buff_applied", o.id, ORB_BUFF, float(X["fuse"]))
	(st["orbs"] as Array).append({"id": o.id, "at": sim.time + float(X["fuse"])})
	st["stats"]["orbs"] = int(st["stats"]["orbs"]) + 1
	return o

## Orbes: morto = sai da lista; no tempo = estoura e some.
static func _orbs(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var X: Dictionary = Balance.MYTHIC_AFFIX_EXPLOSIVE
	var orbs: Array = st["orbs"]
	for rec in orbs.duplicate():
		var o: SimEntity = sim.entities.get(int(rec["id"]))
		if o == null or not o.is_alive():
			orbs.erase(rec)
			st["stats"]["orbs_killed"] = int(st["stats"]["orbs_killed"]) + 1
			continue
		if sim.time < float(rec["at"]):
			continue
		orbs.erase(rec)
		st["stats"]["orbs_burst"] = int(st["stats"]["orbs_burst"]) + 1
		var R: float = float(X["radius"])
		for t: SimEntity in m["entities"]:
			if t.is_character() and t.is_alive() and t.position.distance_to(o.position) <= R:
				var amount := roundi(t.stats.max_hp * float(X["hp_pct"]) / 100.0)
				sim._deal_damage(o, t, amount, false, false, "magical", o.position, false)
		Events.post(&"skill_effect", str(X["fx"]), o.position, o.position, 3.0)
		if sim.player != null and sim.player.map_id == o.map_id:
			Events.post(&"notification", "Um Orbe Explosivo estourou!")
		sim.despawn(o)

## Bot DPS (nem tanque nem cura): orbe vivo mais perto a até bot_range m (null = nenhum).
static func bot_orb(sim: WorldSim, e: SimEntity, role: String) -> SimEntity:
	if sim.rift_run.is_empty() or role == "tank" or role == "healer":
		return null
	var st: Dictionary = sim.rift_run.get("affix", {})
	var best: SimEntity = null
	var bd: float = float(Balance.MYTHIC_AFFIX_EXPLOSIVE["bot_range"])
	for rec in st.get("orbs", []):
		var o: SimEntity = sim.entities.get(int(rec["id"]))
		if o == null or not o.is_alive() or o.map_id != e.map_id:
			continue
		var d := o.position.distance_to(e.position)
		if d < bd:
			bd = d
			best = o
	return best

## Bot que segura `mob` (alvo dele = o bot) com o monstro dentro de uma poça do Sanguinário: ponto fora da poça para arrastá-lo.
## Vector3.INF = nada a fazer (sem poça, não é o alvo, ou já está no ponto).
static func pool_drag(sim: WorldSim, e: SimEntity, mob: SimEntity) -> Vector3:
	if sim.rift_run.is_empty() or mob == null or mob.aggro_target != e.id:
		return Vector3.INF
	var p := pool_at(sim, mob)
	if p.is_empty():
		return Vector3.INF
	var c: Vector3 = p["pos"]
	var dir := Vector3(e.position.x - c.x, 0.0, e.position.z - c.z)
	if dir.length() < 0.1:
		dir = Vector3(mob.position.x - c.x + 0.01, 0.0, mob.position.z - c.z)
	var to := c + dir.normalized() * (float(p["radius"]) + float(Balance.MYTHIC_AFFIX_SANGUINE["pad"]))
	if Vector2(to.x - e.position.x, to.z - e.position.z).length() < 1.0:
		return Vector3.INF
	return to

## Para a janela/rift_info: [{id, name, text}] + Tributo e números da corrida.
static func info(sim: WorldSim) -> Dictionary:
	var st := state(sim)
	if st.is_empty():
		return {}
	return {"affixes": (st["ids"] as Array).map(func(id): return {"id": id, "name": NAMES[id], "text": text_of(id)}),
		"tribute": int(st["tribute"]), "tribute_atk_pct": roundi((tribute_mult(st) - 1.0) * 100.0), "stats": (st["stats"] as Dictionary).duplicate()}
