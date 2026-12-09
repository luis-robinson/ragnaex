class_name RiftView
extends Node3D
## Fenda do 60 (RiftSystem, E4), só apresentação: a barreira jade do selo do Guardião (uma placa por colisor `rift_seal` do MapDef,
## que some aos poucos quando a sim abre o selo, evento rift_changed "seal") e os fachos dos pontos de "ache/limpe" que faltam.
## Masmorra grande (MapDef.dungeon): as portas que fecham e os braseiros do Torneio ficam no filho RiftGates.

const JADE := Color(0.25, 1.0, 0.6)
const FADE_S := 1.2                     # s da barreira sumindo
const WALL_ALPHA := 0.45
const BEAM_H := 6.0                     # m do facho dos pontos de "ache/limpe"

var map_id := ""
var _walls: Array = []                  # MeshInstance3D por placa do selo
var _mat: StandardMaterial3D
var _fade := -1.0                       # < 0 = fechado parado; 0..1 = sumindo
var _beams: Dictionary = {}             # "missão:ponto" -> MeshInstance3D
var _t := 0.0

static func create(id: String) -> RiftView:
	var v := RiftView.new()
	v.name = "Rift"
	v.map_id = id
	return v

func _ready() -> void:
	var def: MapDef = GameData.maps.get(map_id)
	if def == null:
		return
	_mat = Materials.glow(Color(JADE.r, JADE.g, JADE.b, WALL_ALPHA), 1.4)
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	for ob in def.obstacles:
		if not ob.has("rift_seal"):
			continue
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		var sz: Vector3 = ob["size"]
		bm.size = Vector3(sz.x, sz.y, 0.12)
		mi.mesh = bm
		mi.material_override = _mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = (ob["pos"] as Vector3) + Vector3(0, sz.y * 0.5, 0)
		mi.rotation.y = deg_to_rad(float(ob.get("rot", 0.0)))
		add_child(mi)
		_walls.append(mi)
	_set_open(RiftSystem.seal_open(Sim), true)
	if not def.dungeon.is_empty():
		add_child(RiftGates.create(map_id))      # masmorra grande (M1): grades dos atalhos/Torneio e braseiros do evento
		add_child(DungeonEventView.create(map_id))     # M3: velas acesas e espelhos da Dança
	Events.rift_changed.connect(_on_rift)
	_sync_beams()

func _on_rift(mid: String, state: String) -> void:
	if mid != map_id:
		return
	if state == "seal":
		_set_open(true, false)
	_sync_beams()

func _set_open(open: bool, instant: bool) -> void:
	if not open:
		_fade = -1.0
		return
	if instant:
		for w in _walls:
			w.visible = false
		_fade = 2.0
	elif _fade < 0.0:
		_fade = 0.0

func _process(delta: float) -> void:
	_t += delta
	if _fade >= 0.0 and _fade <= 1.0:
		_fade = minf(1.01, _fade + delta / FADE_S)
		_mat.albedo_color.a = WALL_ALPHA * (1.0 - _fade)
		for w in _walls:
			w.scale.y = 1.0 - _fade * 0.6
			w.visible = _fade < 1.0
	elif _fade < 0.0:
		_mat.albedo_color.a = WALL_ALPHA * (0.8 + 0.2 * sin(_t * 2.4))     # fechado: respira devagar
	var k := 0.85 + 0.15 * sin(_t * 3.0)
	for b in _beams.values():
		b.scale = Vector3(k, 1.0, k)

## Fachos jade nos pontos de "ache/limpe" que ainda faltam (depois que o eco deu as missões).
func _sync_beams() -> void:
	var run: Dictionary = Sim.rift_run
	var want := {}
	if not run.is_empty() and str(run["map"]) == map_id and bool(run.get("given", false)):
		var quests: Array = run["quests"]
		for i in quests.size():
			var q: Dictionary = quests[i]
			if str(q["type"]) != "reach":
				continue
			for k in (q["points"] as Array).size():
				if not bool(q["hit"][k]):
					want["%d:%d" % [i, k]] = q["points"][k]
	for key in _beams.keys():
		if not want.has(key):
			_beams[key].queue_free()
			_beams.erase(key)
	for key in want:
		if _beams.has(key):
			continue
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.15
		cm.bottom_radius = 0.6
		cm.height = BEAM_H
		cm.radial_segments = 12
		mi.mesh = cm
		mi.material_override = Materials.glow(Color(JADE.r, JADE.g, JADE.b, 0.3), 1.2)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.position = (want[key] as Vector3) + Vector3(0, BEAM_H * 0.5, 0)
		add_child(mi)
		_beams[key] = mi
