class_name CreepFixtures
extends RefCounted
## SÓ PARA TESTE (run_tests _check_creep*/_check_synapse e sim_probe --creep_test): monstros do enxame de mentira e um mapa
## de laboratório. Nunca entram em GameData fora do teste (install/uninstall) nem em mapa de verdade.

const IDS := ["test_hive_node", "test_swarm_mob", "test_synapse", "test_root_mouth"]

static func _mk(id: String, hp: float, atk: float) -> MonsterDef:
	var d := MonsterDef.new()
	d.id = id
	d.name = id
	d.level = 50
	d.hp = hp
	d.atk = atk
	d.xp = 0
	d.faction = "swarm"
	d.aggro_range = 0.1          # não acha alvo sozinho: o teste decide quem mira quem
	d.leash_range = 60.0
	return d

## Põe os monstros de teste em gd.monsters (o spawner procura por id).
static func install(gd) -> void:
	var node := _mk("test_hive_node", 5000.0, 0.0)
	node.move_speed = 0.0
	node.creep_node = {"radius": 20.0, "mother": false}
	gd.monsters[node.id] = node
	gd.monsters["test_swarm_mob"] = _mk("test_swarm_mob", 2000.0, 400.0)
	var syn := _mk("test_synapse", 3000.0, 100.0)
	syn.aura = "synapse"
	gd.monsters[syn.id] = syn
	var mouth := _mk("test_root_mouth", 1500.0, 100.0)
	mouth.family = "test_root"
	gd.monsters[mouth.id] = mouth

static func uninstall(gd) -> void:
	for id in IDS:
		gd.monsters.erase(id)

## Mapa de laboratório 120 × 120 (grade de 30 × 30 casas de 4 m); `nodes` = posições de spawner de nó.
static func lab(id: String, nodes: Array, extra: Array = []) -> MapDef:
	var d := MapDef.new()
	d.id = id
	d.size = Vector2(120, 120)
	d.spawn_point = Vector3(50, 0, 50)
	for p in nodes:
		d.spawners.append({"monster_id": "test_hive_node", "pos": p, "radius": 0.0, "count": 1, "respawn": 90.0})
	for sp in extra:
		d.spawners.append(sp)
	return d
