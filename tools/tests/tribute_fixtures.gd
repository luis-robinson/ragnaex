class_name TributeFixtures
extends RefCounted
## SÓ PARA TESTE (run_tests _check_tribute*, tribute_probe e sim_probe --tribute_test): Votivos de mentira (stand-ins do
## WP-T; os de verdade são do WP3/WP8) e um mapa de laboratório com altares. Nunca entram em GameData fora do teste
## (install/uninstall). O "herald" de mentira guarda e devolve o de verdade, se o catálogo já tiver um.

const IDS := ["test_votive_mob", "test_votive_brute", "test_votive_elite", "test_votive_altar", "test_votive_mother",
	"test_votive_echo", "test_votive_hound", "test_votive_champion", "test_votive_champion_echo"]

static var _saved_herald: MonsterDef = null

static func _mk(id: String, role: String, hp: float, atk: float, xp: int) -> MonsterDef:
	var d := MonsterDef.new()
	d.id = id
	d.name = id
	d.level = 56
	d.hp = hp
	d.atk = atk
	d.xp = xp
	d.faction = Balance.TRIBUTE_FACTION
	d.stat_role = role
	d.aggro_range = 0.1          # não acha alvo sozinho: o teste decide quem mira quem
	d.leash_range = 60.0
	return d

## Põe os monstros de teste em gd.monsters (o spawner procura por id).
static func install(gd) -> void:
	gd.monsters["test_votive_mob"] = _mk("test_votive_mob", "comum", 2000.0, 300.0, 40)
	gd.monsters["test_votive_brute"] = _mk("test_votive_brute", "bruto", 3000.0, 350.0, 60)
	gd.monsters["test_votive_elite"] = _mk("test_votive_elite", "elite", 5000.0, 400.0, 90)
	var altar := _mk("test_votive_altar", "bruto", 6000.0, 0.0, 40)
	altar.move_speed = 0.0
	altar.tribute_altar = {"mother": false}
	gd.monsters[altar.id] = altar
	var mother := _mk("test_votive_mother", "chefe", 40000.0, 500.0, 900)
	mother.is_boss = true
	mother.move_speed = 0.0
	mother.tribute_altar = {"mother": true}
	gd.monsters[mother.id] = mother
	gd.monsters["test_votive_echo"] = _mk("test_votive_echo", "elite", 6000.0, 450.0, 120)
	gd.monsters["test_votive_hound"] = _mk("test_votive_hound", "comum", 1500.0, 250.0, 0)
	var champ := _mk("test_votive_champion", "chefe", 100000.0, 600.0, 2000)
	champ.is_boss = true
	champ.tribute_arena = {"start": Balance.TRIBUTE_ARENA_START, "feed": Balance.TRIBUTE_ARENA_FEED, "brazier": Balance.TRIBUTE_ARENA_BRAZIER,
		"death": Balance.TRIBUTE_ARENA_DEATH, "hp_floor": Balance.TRIBUTE_ARENA_HP_FLOOR, "braziers": [[30.0, 0.0], [-30.0, 0.0]]}
	gd.monsters[champ.id] = champ
	gd.monsters["test_votive_champion_echo"] = _mk("test_votive_champion_echo", "elite", 3000.0, 150.0, 0)
	_saved_herald = gd.monsters.get(Balance.TRIBUTE_HERALD_ID)
	var herald := _mk(Balance.TRIBUTE_HERALD_ID, "chefe", 200000.0, 800.0, 5000)
	herald.is_boss = true
	herald.name = "Arauto (teste)"
	gd.monsters[herald.id] = herald

static func uninstall(gd) -> void:
	for id in IDS:
		gd.monsters.erase(id)
	if _saved_herald != null:
		gd.monsters[Balance.TRIBUTE_HERALD_ID] = _saved_herald
	else:
		gd.monsters.erase(Balance.TRIBUTE_HERALD_ID)
	_saved_herald = null

## Mapa de laboratório 200 × 200 com Tributo; `altars` = posições de spawner de altar; `extra` = spawners a mais.
static func lab(id: String, altars: Array, extra: Array = [], tribute: Dictionary = {"herald": true, "herald_at": [0.0, 60.0]}) -> MapDef:
	var d := MapDef.new()
	d.id = id
	d.name = id
	d.size = Vector2(200, 200)
	d.level_range = Vector2i(55, 57)
	d.spawn_point = Vector3(0, 0, -80)
	d.tribute = tribute
	for p in altars:
		d.spawners.append({"monster_id": "test_votive_altar", "pos": p, "radius": 0.0, "count": 1, "respawn": Balance.TRIBUTE_ALTAR_RESPAWN_S})
	for sp in extra:
		d.spawners.append(sp)
	return d

## O mapa de teste do WP-T: 2 altares + caça comum + as três ondas (25 eco com monster_ids, 50 cães, 75 eco forte).
static func lab_field(id: String, tribute: Dictionary = {"herald": true, "herald_at": [0.0, 60.0]}) -> MapDef:
	return lab(id, [Vector3(-50, 0, 0), Vector3(50, 0, 0)], [
		{"monster_id": "test_votive_mob", "pos": Vector3(0, 0, 0), "radius": 20.0, "count": 6, "respawn": 30.0},
		{"monster_id": "test_votive_echo", "monster_ids": ["test_votive_echo", "test_votive_elite"], "tribute_min": 25, "pos": Vector3(0, 0, 40),
			"radius": 4.0, "count": 1, "respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S},
		{"monster_id": "test_votive_hound", "tribute_min": 50, "pos": Vector3(0, 0, -40), "radius": 4.0, "count": 3, "respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S},
		{"monster_id": "test_votive_echo", "tribute_min": 75, "pos": Vector3(40, 0, 40), "radius": 4.0, "count": 1, "respawn": Balance.TRIBUTE_SPAWN_RESPAWN_S},
	], tribute)
