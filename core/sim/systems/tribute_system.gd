class_name TributeSystem
extends RefCounted
## Tributo de Sangue (GDD ato5-tributo-55-60 §7). Estado só em m["tribute"], criado no load_map quando MapDef.tribute não é
## vazio (nunca no hub; não é salvo, D6). Todo custo é por morte (WorldSim._kill -> on_death): por tick só o decaimento e o
## relógio da passada lenta (TRIBUTE_TICK_S), que atualiza a faixa (histerese), recolhe as ondas e renova o tribute_fervor.
##   level 0..TRIBUTE_MAX · band 0..4 (25/50/75/100) · altars {chave: {pos, alive, back_at, mother}} · alive_altars · mothers
##   feeders [ids de chefes que se alimentam] · spawners [spawners tribute_min] · t · locked (100 com Chefe de Mundo vivo/avisado)
## F-T1: Δ = W(vítima) × k_matador × k_região × k_mãe × k_estágio. F-T3: altar morto drena; sem altar vivo decai.
## Medidor de arena do chefe (MonsterDef.tribute_arena, §7.1.6): e.tribute_arena; lista de chefes em m["tribute_arenas"].

const EMPTY := {}                           # tribute_of de mapa sem Tributo (constante: sem alocar)

## Monta m["tribute"] (load_map, depois dos spawners).
const ARENA_FURY := "arena_fury"     # +ATK por queda que conta (Lanista, Trono F4)

static func build(_sim: WorldSim, m: Dictionary) -> void:
	var def: MapDef = m["def"]
	if def.tribute.is_empty():
		return
	var st := {"level": 0.0, "band": 0, "altars": {}, "alive_altars": 0, "mothers": 0, "feeders": [], "spawners": [],
		"t": 0.0, "locked": false, "shown": 0}
	var sps: Array = m["spawners"]
	for i in sps.size():
		var sp: Dictionary = sps[i]
		var sdef: Dictionary = sp["def"]
		if sdef.has("tribute_min"):
			(st["spawners"] as Array).append(sp)
		var md: MonsterDef = GameData.monsters.get(str(sdef.get("monster_id", "")))
		if md != null and not md.tribute_altar.is_empty():
			sp["tribute_key"] = i
			st["altars"][i] = {"pos": sdef["pos"], "alive": false, "back_at": 0.0, "mother": bool(md.tribute_altar.get("mother", false))}
	m["tribute"] = st

## Só leitura (bots, HUD, testes): o dicionário VIVO do mapa, ou EMPTY.
static func tribute_of(sim: WorldSim, map_id: String) -> Dictionary:
	var m: Dictionary = sim.maps.get(map_id, EMPTY)
	return m.get("tribute", EMPTY)

## Spawner pode nascer agora? Sem tribute_min = sempre; com = medidor >= tribute_min.
static func spawner_ok(_sim: WorldSim, m: Dictionary, sdef: Dictionary) -> bool:
	if not sdef.has("tribute_min"):
		return true
	var st: Dictionary = m.get("tribute", EMPTY)
	return not st.is_empty() and float(st["level"]) >= float(sdef["tribute_min"])

## Monstro do spawner: `monster_ids` (sorteio no rng da sim) ou `monster_id`.
static func pick_monster_id(sim: WorldSim, sdef: Dictionary) -> String:
	var ids: Array = sdef.get("monster_ids", EMPTY_IDS)
	if ids.is_empty():
		return str(sdef.get("monster_id", ""))
	return str(ids[sim.rng.randi() % ids.size()])

const EMPTY_IDS: Array = []

# ---------------------------------------------------------------------------
# Ganchos
# ---------------------------------------------------------------------------

## WorldSim.spawn_monster (mapa com Tributo ou chefe com medidor de arena).
static func on_spawn(sim: WorldSim, e: SimEntity, spawner) -> void:
	var md := e.monster_def
	var m: Dictionary = sim.maps[e.map_id]
	if not md.tribute_arena.is_empty():
		e.tribute_arena = arena_start(md)
		if not m.has("tribute_arenas"):
			m["tribute_arenas"] = []
		(m["tribute_arenas"] as Array).append(e.id)
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty():
		return
	if not md.tribute_altar.is_empty():
		var key: Variant = _altar_key(e, spawner)
		var rec: Dictionary = st["altars"].get(key, {})
		if rec.is_empty():
			rec = {"pos": e.position, "alive": false, "back_at": 0.0, "mother": bool(md.tribute_altar.get("mother", false))}
			st["altars"][key] = rec
		if not bool(rec["alive"]):
			rec["alive"] = true
			rec["pos"] = e.position
			st["alive_altars"] = int(st["alive_altars"]) + 1
			if bool(rec["mother"]):
				st["mothers"] = int(st["mothers"]) + 1
	if Balance.TRIBUTE_FEED.has(md.id):
		(st["feeders"] as Array).append(e.id)

static func _altar_key(e: SimEntity, spawner) -> Variant:
	if spawner != null and (spawner as Dictionary).has("tribute_key"):
		return spawner["tribute_key"]
	if not e.spawner_ref.is_empty() and e.spawner_ref.has("tribute_key"):
		return e.spawner_ref["tribute_key"]
	return "e%d" % e.id

## Altar sai da conta. `broken` = morreu (região ×0,5 até renascer); recolhido não.
static func _altar_down(sim: WorldSim, st: Dictionary, e: SimEntity, broken: bool) -> bool:
	var rec: Dictionary = st["altars"].get(_altar_key(e, null), {})
	if rec.is_empty() or not bool(rec["alive"]):
		return false
	rec["alive"] = false
	st["alive_altars"] = maxi(0, int(st["alive_altars"]) - 1)
	if bool(rec["mother"]):
		st["mothers"] = maxi(0, int(st["mothers"]) - 1)
	if broken:
		rec["back_at"] = sim.time + Balance.TRIBUTE_ALTAR_RESPAWN_S
	return true

## WorldSim.despawn: recolhido não é morte (0 de Tributo, 0 de dreno); só tira das contas.
static func on_despawn(sim: WorldSim, e: SimEntity) -> void:
	if e.monster_def == null or not sim.maps.has(e.map_id):
		return
	var m: Dictionary = sim.maps[e.map_id]
	if m.has("tribute_arenas"):
		(m["tribute_arenas"] as Array).erase(e.id)
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty():
		return
	if not e.monster_def.tribute_altar.is_empty():
		_altar_down(sim, st, e, false)
	(st["feeders"] as Array).erase(e.id)

## WorldSim._kill (toda morte). Sai na hora fora de mapa com Tributo/arena.
static func on_death(sim: WorldSim, e: SimEntity, killer: SimEntity) -> void:
	var m: Dictionary = sim.maps.get(e.map_id, EMPTY)
	if m.is_empty():
		return
	if m.has("tribute_arenas"):
		_arena_on_death(sim, m, e)
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty():
		return
	var md := e.monster_def
	if e.kind == SimEntity.Kind.MONSTER and md != null:
		(st["feeders"] as Array).erase(e.id)
		if not md.tribute_altar.is_empty():                 # altar (mãe também): drena, a região fica ×0,5
			if _altar_down(sim, st, e, true):
				_set_level(sim, m, st, float(st["level"]) - Balance.TRIBUTE_ALTAR_DRAIN)
				if killer != null and killer.roster_id >= 0:
					RosterSystem.tribute_say(sim, e.map_id, "tribute_altar", killer)     # bot do grupo comenta (WP9)
			return
		if md.id == Balance.TRIBUTE_HERALD_ID:
			_herald_died(sim, m, st)
			return
	var role := role_of(e)
	var w: float = float(Balance.TRIBUTE_W.get(role, 0.0))
	if w <= 0.0:
		return
	var k_stage := 0.0 if _stage_off(sim, m) else 1.0
	var fd := _feeder_for(sim, st, e, role)
	if fd != null:
		var cfg: Dictionary = Balance.TRIBUTE_FEED[fd.monster_def.id]
		var reap := bool(cfg.get("reap", false))
		if role == "lacaio":
			w = Balance.TRIBUTE_FEED_GAIN
			BossSignatures.stat(sim, "tribute_fed")          # sondas: lacaio que alimentou o chefe (bots do WP9 tentam zerar)
		_feed(fd, cfg)
		if not reap and not fd.monster_def.tribute_arena.is_empty():
			_arena_add(fd, w)                                # alimentador com medidor de arena: vai para o dele
			return
		if reap:
			k_stage = 1.0                                    # Colheita do Arauto vale com o estágio seco
	var d := w * _k_killer(sim, e, killer) * _k_region(sim, st, e.position) * k_stage
	if int(st["mothers"]) > 0:
		d *= Balance.TRIBUTE_MOTHER_MULT
	if d > 0.0:
		add(sim, m, st, d)

## Classe da vítima para o W (F-T1): personagem, eco, lacaio, comum/bruto/elite; "" = 0.
static func role_of(e: SimEntity) -> String:
	if e.is_character() or (e.kind == SimEntity.Kind.NPC and e.guard):
		return "personagem"
	if e.kind != SimEntity.Kind.MONSTER or e.monster_def == null:
		return ""                                            # invocação, NPC sem fighter
	var md := e.monster_def
	if md.is_boss or md.dummy or e.world_boss or not md.tribute_altar.is_empty() or e.player_owned:
		return ""
	var from_tribute := not e.spawner_ref.is_empty() and (e.spawner_ref["def"] as Dictionary).has("tribute_min")
	if from_tribute and md.stat_role == "elite" and e.leader_id < 0:
		return "eco"
	if from_tribute or md.xp <= 0 or e.boss_id >= 0:
		return "lacaio"
	if md.stat_role == "bruto" or md.stat_role == "elite":
		return md.stat_role
	return "comum"

## k_matador: monstro morto por bot de fora do grupo do jogador (ou invocação dele) = WORLD_BOT_MULT.
static func _k_killer(sim: WorldSim, victim: SimEntity, killer: SimEntity) -> float:
	if killer == null or victim.kind != SimEntity.Kind.MONSTER:
		return 1.0
	var k := killer
	if k.kind == SimEntity.Kind.SUMMON:
		k = sim.entities.get(k.owner_id)
		if k == null:
			return 1.0
	if k.kind != SimEntity.Kind.BOT:
		return 1.0
	if sim.player != null and k.party_id >= 0 and k.party_id == sim.player.party_id:
		return 1.0
	return Balance.TRIBUTE_WORLD_BOT_MULT

## k_região: a ≤ REGION_R de um altar quebrado que ainda não renasceu (não acumula).
static func _k_region(sim: WorldSim, st: Dictionary, p: Vector3) -> float:
	var r2: float = Balance.TRIBUTE_ALTAR_REGION_R * Balance.TRIBUTE_ALTAR_REGION_R
	var altars: Dictionary = st["altars"]
	for key in altars:
		var rec: Dictionary = altars[key]
		if not bool(rec["alive"]) and float(rec["back_at"]) > sim.time:
			var q: Vector3 = rec["pos"]
			if Vector2(p.x - q.x, p.z - q.z).length_squared() <= r2:
				return Balance.TRIBUTE_ALTAR_REGION_MULT
	return 1.0

## k_estágio = 0 com a quest gain_unless feita.
static func _stage_off(sim: WorldSim, m: Dictionary) -> bool:
	var q := str((m["def"] as MapDef).tribute.get("gain_unless", ""))
	return q != "" and WorldState._has(WorldState.done(sim), q)

## Alimentador mais perto no raio dele (Colheita: toda vítima a ≤ HERALD_REAP_R; senão lacaio a ≤ FEED_RADIUS).
static func _feeder_for(sim: WorldSim, st: Dictionary, e: SimEntity, role: String) -> SimEntity:
	var feeders: Array = st["feeders"]
	if feeders.is_empty():
		return null
	var best: SimEntity = null
	var best_d := INF
	for id in feeders:
		var f: SimEntity = sim.entities.get(id)
		if f == null or not f.is_alive() or f == e:
			continue
		var reap := bool((Balance.TRIBUTE_FEED[f.monster_def.id] as Dictionary).get("reap", false))
		if not reap and role != "lacaio":
			continue
		var r: float = Balance.TRIBUTE_HERALD_REAP_R if reap else float(f.sig.get("feed_r", Balance.TRIBUTE_FEED_RADIUS))     # Hargo F3: mais larga
		var d2 := f.position.distance_squared_to(e.position)
		if d2 <= r * r and d2 < best_d:
			best_d = d2
			best = f
	return best

## Efeito no chefe alimentado: cura % e ATK % por acúmulo (até atk_max).
static func _feed(f: SimEntity, cfg: Dictionary) -> void:
	var heal: float = float(cfg.get("heal_pct", 0.0)) * float(f.sig.get("feed_mult", 1.0))     # Arauto F3: Colheita mais forte
	if heal > 0.0:
		f.hp = minf(f.stats.max_hp, f.hp + f.stats.max_hp * heal / 100.0)
	var mx := int(cfg.get("atk_max", 0))
	if mx > 0:
		var n := mini(mx, f.buff_stacks("tribute_feed") + 1)
		f.put_buff({"id": "tribute_feed", "stacks": n, "atk_pct": float(cfg.get("atk_pct", 0.0)) * n, "mob_stat": true, "remaining": 9999.0})
		f.recompute_stats()
	Events.post(&"tribute_fed", f.id, f.map_id)

# ---------------------------------------------------------------------------
# Medidor
# ---------------------------------------------------------------------------

## Soma Δ (F-T1). Travado fica em 100; ao bater 100 chama o Arauto (ou trava, ou fica em 100 sem `herald`).
static func add(sim: WorldSim, m: Dictionary, st: Dictionary, d: float) -> void:
	if bool(st["locked"]):
		return
	_set_level(sim, m, st, float(st["level"]) + d)

static func _set_level(sim: WorldSim, m: Dictionary, st: Dictionary, v: float) -> void:
	st["level"] = clampf(v, 0.0, Balance.TRIBUTE_MAX)
	if bool(st["locked"]) and float(st["level"]) < Balance.TRIBUTE_MAX:
		st["locked"] = false                                  # altar quebrado ainda drena: travar não congela
	if float(st["level"]) >= Balance.TRIBUTE_MAX:
		_at_max(sim, m, st)
	_update_band(sim, m, st)

## 100: mapa com `herald` chama o Arauto em `herald_at` e zera; Chefe de Mundo vivo/avisado = trava. Sem `herald`: fica em 100.
static func _at_max(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var def: MapDef = m["def"]
	if not bool(def.tribute.get("herald", false)):
		return
	var at: Array = def.tribute.get("herald_at", [def.spawn_point.x, def.spawn_point.z])
	if world_boss_busy(sim) or not WorldBossSystem.summon_to(sim, Balance.TRIBUTE_HERALD_ID, def.id,
			Vector3(float(at[0]), 0.0, float(at[1])), Balance.TRIBUTE_HERALD_WARN_S):
		st["locked"] = true
		return
	st["locked"] = false
	st["level"] = 0.0
	Events.post(&"tribute_herald", def.id)
	RosterSystem.tribute_say(sim, def.id, "tribute_herald")

static func world_boss_busy(sim: WorldSim) -> bool:
	var wb: Dictionary = sim.world_boss
	return not (wb.get("active", EMPTY) as Dictionary).is_empty() or not (wb.get("warn", EMPTY) as Dictionary).is_empty()

## Arauto morreu: zera e derruba os altares vivos do mapa (sem drenar; as regiões ficam ×0,5).
static func _herald_died(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	st["level"] = 0.0
	st["locked"] = false
	var drop: Array = []
	for o: SimEntity in m["entities"]:
		if o.kind == SimEntity.Kind.MONSTER and o.is_alive() and o.monster_def != null and not o.monster_def.tribute_altar.is_empty():
			drop.append(o)
	for o: SimEntity in drop:
		_altar_down(sim, st, o, true)
		sim.despawn(o)
	_update_band(sim, m, st)
	_post_changed(m, st)

## Faixa com histerese; posta o limiar na hora (e uma linha no chat quando sobe com o jogador no mapa).
static func _update_band(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	var th: Array = Balance.TRIBUTE_THRESHOLDS
	var lv: float = st["level"]
	var b: int = st["band"]
	var old := b
	while b < th.size() and lv >= float(th[b]):
		b += 1
	while b > 0 and lv < float(th[b - 1]) - Balance.TRIBUTE_HYSTERESIS:
		b -= 1
	if b == old:
		return
	st["band"] = b
	var mid := (m["def"] as MapDef).id
	var up := b > old
	var limiar := int(th[b - 1]) if up else int(th[b])        # subiu: o limiar cruzado; desceu: o que ficou para trás
	Events.post(&"tribute_threshold", mid, limiar, up)
	if up and sim.player != null and sim.player.map_id == mid:
		var line := str(MomentsCatalog.TRIBUTE_LINES.get(limiar, ""))
		if line != "":
			Events.post(&"chat_message", "Sistema", line, "system")
		if limiar == int(th[2]):
			RosterSystem.tribute_say(sim, mid, "tribute_75")     # bot do grupo avisa no 75 (WP9)
	_post_changed(m, st)

static func _post_changed(m: Dictionary, st: Dictionary) -> void:
	st["shown"] = floori(float(st["level"]))
	Events.post(&"tribute_changed", (m["def"] as MapDef).id, float(st["level"]), int(st["band"]), bool(st["locked"]))

## Por tick (WorldSim.tick, `if m.has("tribute")`): O(1) fora da passada lenta.
static func tick(sim: WorldSim, m: Dictionary, dt: float) -> void:
	var st: Dictionary = m["tribute"]
	if int(st["alive_altars"]) == 0 and float(st["level"]) > 0.0:
		st["level"] = maxf(0.0, float(st["level"]) - Balance.TRIBUTE_DECAY_PER_S * dt)
		if bool(st["locked"]):
			st["locked"] = false
	st["t"] = float(st["t"]) + dt
	if float(st["t"]) < Balance.TRIBUTE_TICK_S:
		return
	st["t"] = 0.0
	_slow(sim, m, st)

## Passada lenta: faixa, trava, recolher, tribute_fervor, aviso de mudança (≤ 1/s).
static func _slow(sim: WorldSim, m: Dictionary, st: Dictionary) -> void:
	_update_band(sim, m, st)
	var lv: float = st["level"]
	if lv >= Balance.TRIBUTE_MAX and not world_boss_busy(sim):
		_at_max(sim, m, st)                                    # o chefe sumiu: o 1º mapa em 100 (ordem do sim.maps) chama
		_update_band(sim, m, st)
		lv = st["level"]
	for sp: Dictionary in st["spawners"]:
		if lv >= float(sp["def"]["tribute_min"]) - Balance.TRIBUTE_HYSTERESIS:
			continue
		_recall(sim, sp["alive"])
		if sp.has("escort"):
			_recall(sim, sp["escort"])
	if int(st["band"]) >= Balance.TRIBUTE_FERVOR_BAND:
		for e: SimEntity in m["entities"]:
			if e.kind == SimEntity.Kind.MONSTER and not e.dormant and e.monster_def.faction == Balance.TRIBUTE_FACTION and e.is_alive():
				_keep_fervor(e)
	if floori(lv) != int(st["shown"]):
		_post_changed(m, st)

## Recolhe quem está sem alvo (sim.despawn: sem XP, saque, crédito nem Tributo); em luta fica.
static func _recall(sim: WorldSim, ids: Array) -> void:
	for id in ids:
		var e: SimEntity = sim.entities.get(id)
		if e != null and e.is_alive() and e.aggro_target < 0:
			sim.despawn(e)

## tribute_fervor: renova o remaining (sem alocar); o 1º põe o buff. Mesmo id do Porta-Estandarte: não soma.
static func _keep_fervor(e: SimEntity) -> void:
	var fid: String = Balance.TRIBUTE_FERVOR["id"]
	for b in e.buffs:
		if b.get("id") == fid:
			b["remaining"] = maxf(float(b.get("remaining", 0.0)), Balance.TRIBUTE_FERVOR_KEEP)
			return
	var nb: Dictionary = Balance.TRIBUTE_FERVOR.duplicate()
	nb["mob_stat"] = true
	nb["remaining"] = Balance.TRIBUTE_FERVOR_KEEP
	e.put_buff(nb)
	e.recompute_stats()
	Events.post(&"buff_applied", e.id, fid, Balance.TRIBUTE_FERVOR_KEEP)

## Testes/sondas/fotos: põe o medidor (100 com `herald` chama como no jogo).
static func set_level(sim: WorldSim, map_id: String, level: float) -> void:
	var m: Dictionary = sim.maps.get(map_id, EMPTY)
	var st: Dictionary = m.get("tribute", EMPTY)
	if st.is_empty():
		return
	st["locked"] = false
	_set_level(sim, m, st, level)
	_post_changed(m, st)

# ---------------------------------------------------------------------------
# Medidor de arena do chefe (§7.1.6)
# ---------------------------------------------------------------------------

static func arena_start(md: MonsterDef) -> float:
	return float(md.tribute_arena.get("start", Balance.TRIBUTE_ARENA_START))

## reset_boss: volta ao começo (o medidor do mapa não muda).
static func arena_reset(e: SimEntity) -> void:
	if e.monster_def != null and not e.monster_def.tribute_arena.is_empty():
		e.tribute_arena = arena_start(e.monster_def)

static func _arena_add(b: SimEntity, d: float) -> void:
	b.tribute_arena = clampf(b.tribute_arena + d, 0.0, Balance.TRIBUTE_ARENA_MAX)

## Piso de vida (`hp_floor`) enquanto o medidor de arena > 0 (_deal_damage e _kill). true = o piso vale (e já segurou a vida).
static func arena_floor(e: SimEntity) -> bool:
	if e.tribute_arena <= 0.0 or e.monster_def == null:
		return false
	var f: float = float(e.monster_def.tribute_arena.get("hp_floor", 0.0))
	if f <= 0.0:
		return false
	e.hp = maxf(e.hp, e.stats.max_hp * f)
	return true

## Morte perto de um chefe com medidor de arena: lacaio dele perto (+feed) ou num Braseiro com ele longe (brazier);
## personagem na arena com o chefe em luta (+death). Perto do chefe vence o Braseiro.
static func _arena_on_death(sim: WorldSim, m: Dictionary, e: SimEntity) -> void:
	var feed_r2: float = Balance.TRIBUTE_FEED_RADIUS * Balance.TRIBUTE_FEED_RADIUS
	for id in m["tribute_arenas"]:
		var b: SimEntity = sim.entities.get(id)
		if b == null or not b.is_alive() or b == e:
			continue
		var cfg: Dictionary = b.monster_def.tribute_arena
		var hg: Dictionary = cfg.get("hunger", EMPTY)
		if not hg.is_empty():
			_hunger(sim, b, hg, e)
		if e.is_character():
			if b.aggro_target >= 0 and b.position.distance_to(e.position) <= Balance.TRIBUTE_ARENA_RANGE and _death_counts(b, cfg, e):
				_arena_add(b, float(cfg.get("death", Balance.TRIBUTE_ARENA_DEATH)))
				_death_atk(b, cfg)
				BossSignatures.stat(sim, "arena_death")
			continue
		if e.boss_id != b.id:
			continue
		if b.position.distance_squared_to(e.position) <= feed_r2:
			_arena_add(b, float(cfg.get("feed", Balance.TRIBUTE_ARENA_FEED)))
			BossSignatures.stat(sim, "arena_feed")
		elif in_brazier(cfg, e.position, b.home_position if bool(cfg.get("rel", false)) else Vector3.ZERO):
			_arena_add(b, float(cfg.get("brazier", Balance.TRIBUTE_ARENA_BRAZIER)))
			BossSignatures.stat(sim, "arena_brazier")

## Fome de arena (M6 R3; raide sem Tributo de mapa): tribute_arena.hunger = {radius, heal_pct, atk_pct, atk_max, of | all}.
## `of` = só lacaio DELE com id que começa assim (Bandeira Faminta da Porta-Estandarte); `all` = qualquer morte que não seja lacaio
## dele (Colheita do Arauto Desperto). Só em luta e nunca no hold da transição (MobSystem.holding): a Colheita não cura a parede.
## Ex.: Lâmina da Porta-Estandarte morre a 5 m dela -> cura 3% e +5% ATK (Balance.R3_BEARER_HUNGER).
static func _hunger(sim: WorldSim, b: SimEntity, hg: Dictionary, e: SimEntity) -> void:
	if b.aggro_target < 0 or MobSystem.holding(b):
		return
	var r := float(hg.get("radius", Balance.TRIBUTE_FEED_RADIUS))
	if b.position.distance_squared_to(e.position) > r * r:
		return
	var of := str(hg.get("of", ""))
	if of != "":
		if e.boss_id != b.id or e.monster_def == null or not e.monster_def.id.begins_with(of):
			return
	elif not bool(hg.get("all", false)) or e.boss_id == b.id:
		return
	_feed(b, hg)
	BossSignatures.stat(sim, "arena_hunger")

## 1º tick de luta de um chefe com `tribute_arena.fresh` (MobSystem.update_boss; M6 R3): medidor, fúria e fome da arena do começo.
## Nada de uma luta anterior na mesma ala passa para esta (risco listado no m6-r2-r3-proposta §8).
static func arena_fresh(e: SimEntity) -> void:
	arena_reset(e)
	if e.buff_stacks(ARENA_FURY) > 0 or e.buff_stacks("tribute_feed") > 0:
		e.drop_buff(ARENA_FURY)
		e.drop_buff("tribute_feed")
		e.recompute_stats()

## Ponto dentro de um Braseiro (`braziers` [[x, z], ...] do tribute_arena; posições do boss_hint no WP6/WP8).
static func in_brazier(cfg: Dictionary, p: Vector3, origin: Vector3 = Vector3.ZERO) -> bool:
	var r2: float = Balance.TRIBUTE_BRAZIER_R * Balance.TRIBUTE_BRAZIER_R
	for q in cfg.get("braziers", EMPTY_IDS):
		var a: Array = q
		if Vector2(p.x - origin.x - float(a[0]), p.z - origin.z - float(a[1])).length_squared() <= r2:
			return true
	return false

## Pontos dos Braseiros no mapa (`rel` = offsets da casa do chefe, como o boss_hint menos a pos dele). Apresentação/bots leem.
static func brazier_points(b: SimEntity) -> Array:
	var out: Array = []
	if b.monster_def == null:
		return out
	var cfg: Dictionary = b.monster_def.tribute_arena
	var o: Vector3 = b.home_position if bool(cfg.get("rel", false)) else Vector3.ZERO
	for q in cfg.get("braziers", EMPTY_IDS):
		out.append(Vector3(o.x + float(q[0]), 0.0, o.z + float(q[1])))
	return out

## A queda conta no medidor? `death_need: "duel"` = só o desafiado do Lanista; `death_below` = só com o chefe abaixo dessa vida (Trono F4).
static func _death_counts(b: SimEntity, cfg: Dictionary, e: SimEntity) -> bool:
	if str(cfg.get("death_need", "")) == "duel" and int((b.sig.get("duel", EMPTY) as Dictionary).get("victim", -1)) != e.id:
		return false
	var below := float(cfg.get("death_below", 0.0))
	return below <= 0.0 or b.hp <= b.stats.max_hp * below + 0.5

## `death_atk`: cada queda que conta = +N% de ATK do chefe (acumula até o reset).
static func _death_atk(b: SimEntity, cfg: Dictionary) -> void:
	var pct := float(cfg.get("death_atk", 0.0))
	if pct <= 0.0:
		return
	var n := b.buff_stacks(ARENA_FURY) + 1
	b.put_buff({"id": ARENA_FURY, "stacks": n, "atk_pct": pct * n, "mob_stat": true, "remaining": 1.0e9})
	b.recompute_stats()
	Events.post(&"buff_applied", b.id, ARENA_FURY, 0.0)

## Recarga do Desafio do Lanista: rápida com o medidor de arena >= `fast_at`.
static func fast_gap(b: SimEntity, normal: float) -> float:
	var cfg: Dictionary = b.monster_def.tribute_arena if b.monster_def != null else EMPTY
	if cfg.has("fast_at") and b.tribute_arena >= float(cfg["fast_at"]):
		return float(cfg.get("fast_gap", normal))
	return normal
