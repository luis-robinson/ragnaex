extends Node
## Sonda do Banco da Guilda (design/gdd/banco-da-guilda.md; GuildBankSystem.stat): o mundo inteiro como no sim_probe,
## jogador na cidade com a guilda do elenco aceita, N minutos de jogo. Conta o que os bots põem e tiram por aba
## (equipamento, carta, material, consumível) e o ouro, e o que sai pelo teto (evict). Imprime uma linha GBANK por
## janela de --every minutos e o total no fim.
##   godot --headless --path . tools/tests/gbank_probe.tscn -- [--minutes=60] [--every=10] [--level=32] [--tiers] [--party=2]
##   [--map=<id>] (onde o jogador fica parado; padrão = povoado da faixa) [--rival] (tenta convidar o rival a cada minuto e conta os motivos de recusa: linha RIVAL)
## --party=N: N membros da guilda no grupo do jogador (seguem o jogador parado na cidade).

const DT := 1.0 / 60.0
const TABS := ["gear", "card", "material", "consumable"]

var _rival_why := {}

func _ready() -> void:
	await get_tree().process_frame
	Sim.running = false
	seed(4242)
	Sim.rng.seed = 1337
	for mid in GameData.maps:
		Sim.load_map(GameData.maps[mid])
	_populate_bots()
	var town := GameData.town_map_id()
	var lv := int(DevArgs.value("--level", "32"))
	var p: SimEntity = Sim.spawn_player(GameData.classes["paladin"], "Sonda", town)
	p.level = lv
	p.recompute_stats()
	p.position = GameData.maps[town].town_center
	var home := DevArgs.value("--map", BotBandSystem.home_map(lv, Sim))
	if home != town:
		Sim._change_map(p, home, GameData.maps[home].spawn_point)
		Sim._process_map_changes()
		p.position = GameData.maps[home].town_center if GameData.maps[home].is_town else GameData.maps[home].spawn_point
	p.hp = p.stats.max_hp * 1000.0
	Sim.roster_start()
	if str(Sim.social["player_guild"]) == "" and Sim.social["offer"]["state"] != "pending":
		Sim.social["offer"] = {"state": "none", "guild_id": "", "from": ""}
		GuildSystem.form(Sim)
	GuildSystem.respond(Sim, true)
	for r: Dictionary in GuildBankSystem.members(Sim):
		GuildSystem.keep_pace(Sim, int(r["rid"]))
	if DevArgs.has("--tiers"):
		Sim.tiers_on = true
		TierSystem.refresh(Sim, true)
	var want_party := int(DevArgs.value("--party", "0"))
	if want_party > 0:
		for r: Dictionary in GuildBankSystem.members(Sim).slice(0, want_party):
			GuildSystem.invite_member(Sim, int(r["rid"]))
	var minutes := float(DevArgs.value("--minutes", "60"))
	var every := float(DevArgs.value("--every", "10"))
	var total := int(minutes * 60.0 / DT)
	var win := int(every * 60.0 / DT)
	var minute := int(60.0 / DT)
	var t0 := Time.get_ticks_msec()
	print("GBANK_START level=%d members=%d map=%s tiers=%s" % [lv, GuildBankSystem.members(Sim).size(), p.map_id, str(Sim.tiers_on)])
	var last := {}
	for i in total:
		Sim.tick(DT)
		if p.hp < p.stats.max_hp:
			p.hp = p.stats.max_hp * 1000.0
		if DevArgs.has("--rival") and i % minute == minute - 1:
			_try_rival()
		if (i + 1) % win == 0:
			var st: Dictionary = Sim.gbank.get("stats", {}).duplicate()
			print("GBANK t=%dmin %s bank=%d gold=%d" % [int((i + 1) * DT / 60.0), _fmt(st, last), _bank_free(), int(Sim.gbank.get("gold", 0))])
			last = st
	print("GBANK_TOTAL %s bank=%d gold=%d wall_s=%.0f" % [_fmt(Sim.gbank.get("stats", {}), {}), _bank_free(), int(Sim.gbank.get("gold", 0)), (Time.get_ticks_msec() - t0) / 1000.0])
	print("GBANK_HELD %s" % _held())
	if DevArgs.has("--rival"):
		print("RIVAL %s" % str(_rival_why))
	get_tree().quit()

func _fmt(st: Dictionary, prev: Dictionary) -> String:
	var parts := PackedStringArray()
	for k in ["dep", "take", "evict"]:
		var sub := PackedStringArray()
		for t in TABS:
			sub.append("%s:%d" % [t.substr(0, 4), int(st.get(k + "_" + t, 0)) - int(prev.get(k + "_" + t, 0))])
		parts.append("%s[%s]" % [k, " ".join(sub)])
	parts.append("gold_in=%d gold_out=%d" % [int(st.get("gold_in", 0)) - int(prev.get("gold_in", 0)), int(st.get("gold_out", 0)) - int(prev.get("gold_out", 0))])
	return " ".join(parts)

func _bank_free() -> int:
	return (Sim.gbank.get("items", []) as Array).filter(func(x): return int(x["res"]) == 0).size()

## O que os membros carregam agora (o que poderiam contribuir): itens por aba e ouro.
func _held() -> String:
	var n := {}
	var gold := 0
	for r: Dictionary in GuildBankSystem.members(Sim):
		var e := RosterSystem.entity_of(Sim, r)
		if e == null:
			continue
		gold += e.gold
		for iid in e.inventory:
			var it: ItemDef = GameData.items.get(iid)
			if it:
				var t := GuildBankSystem.tab_of(it)
				n[t] = int(n.get(t, 0)) + int(e.inventory[iid])
	return "%s gold=%d" % [str(n), gold]

func _try_rival() -> void:
	var rr := RosterSystem.rival_entry(Sim)
	var e := RosterSystem.entity_of(Sim, rr) if not rr.is_empty() else null
	var why := "no_body" if e == null else PartySystem.party_invite_error(Sim, Sim.player, e)
	if why == "":
		why = "ok"
	_rival_why[why] = int(_rival_why.get(why, 0)) + 1

func _populate_bots() -> void:
	var names: Array = GameData.bot_names.duplicate()
	names.shuffle()
	var classes: Array = GameData.class_list()
	var k := 0
	for mid in GameData.maps:
		var md: MapDef = GameData.maps[mid]
		for i in range(md.bot_population):
			var cls: ClassDef = classes[randi() % classes.size()]
			var band := BotBandSystem.spawn_levels(md)
			var lv := randi_range(band.x, band.y)
			var pos := Sim.random_walkable(md, md.spawn_point, 10.0)
			if md.is_town:
				pos = Sim.random_walkable(md, BotBandSystem.spawn_spot(md, i), 2.0)
			Sim.spawn_bot(cls, names[k % names.size()], mid, pos, lv)
			k += 1
