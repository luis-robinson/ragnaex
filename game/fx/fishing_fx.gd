class_name FishingFx
extends Node3D
## Pesca na tela (design/gdd/profissoes.md §3.1; só apresentação): vara na mão (KitModel.set_gathering("fish") ->
## `make_rod`), linha da ponta da vara até a boia na água, boia que balança e afunda no "Fisgou!" com um "!" em cima,
## e os sons (fish_cast / fish_bite / fish_catch). Lê `SimEntity.fish_state` e ouve `Events.fishing_changed`.

const ROD_SCENE := "res://assets/models/prop_fishing_rod.glb"
const BOBBER_SCENE := "res://assets/models/prop_bobber.glb"
const ROD_TIP := Vector3(0.0, 1.42, 0.07)     # ponta no espaço do GLB (Blender (0, -0.07, 1.42), Y-up)
const CAST_DIST := 4.0                         # m da boia até o pescador (para dentro da água)
const CAST_ANGLES := [55.0, -55.0, 30.0, -30.0, 0.0]      # graus para o lado da frente, na ordem tentada
const LAVA_BOBBER := Color(0.22, 0.16, 0.14)   # boia na lava: escura (casca de escória), o brilho vem da lava
const BOBBER_SCALE := 2.2                     # a boia do GLB é do tamanho real: some na câmera de 52°
const EDGE_IN := 3.0                           # m: a boia fica pelo menos isto para dentro da borda da água
const SINK := 0.1                              # m que a boia afunda na fisgada
const WATER_Y := 0.05                          # superfície da água (WaterFx.WATER_Y)
const LINE_W := 0.022                          # m: largura da fita da linha (vira para a câmera)
## Direção da vara no espaço do modelo (mapeamento do axe_kit: +Z do Blender -> (0, -0,55, 0,83) no Blender = (0, 0,83, 0,55) no Godot).
const ROD_DIR := Vector3(0.0, 0.83, -0.55)   # o kit olha para -Z no espaço do modelo (conferido na foto)
const STATION_SCENE := "res://assets/models/prop_cooking_station.glb"
const STATION_OFFSET := Vector3(1.9, 0.0, -1.4)   # ao lado e atrás do Alquimista (no espaço do NPC: x = lado, z = frente)
const RANGE_M := 40.0                          # só desenha pescadores até aqui da câmera/jogador

var main: Node = null
var _rigs: Dictionary = {}                     # entity_id -> {bobber, line, mesh, mark, at}
var _station_map := ""
var _stations: Array = []

func _ready() -> void:
	Events.fishing_changed.connect(_on_fishing)

## Vara presa na mão direita (BoneAttachment3D), como a picareta da colheita.
static func make_rod(sk: Skeleton3D) -> BoneAttachment3D:
	var ba := BoneAttachment3D.new()
	ba.name = "FishingRod"
	ba.bone_name = "hand.R"
	sk.add_child(ba)
	var holder := Node3D.new()                 # gira a vara do espaço do osso para ROD_DIR no espaço do modelo
	holder.name = "RodAim"
	ba.add_child(holder)
	var bi := sk.find_bone("hand.R")
	if bi >= 0:
		var y := ROD_DIR.normalized()
		var x := Vector3.RIGHT
		var z := x.cross(y).normalized()
		x = y.cross(z).normalized()
		holder.basis = (sk.get_bone_global_rest(bi).basis.orthonormalized().inverse() * Basis(x, y, z)).orthonormalized()
	var ps: PackedScene = load(ROD_SCENE) if ResourceLoader.exists(ROD_SCENE) else null
	if ps:
		var rod := ps.instantiate()
		rod.name = "Rod"
		holder.add_child(rod)
		_toon(rod, Color(0.55, 0.4, 0.25))
	else:                                      # sem o GLB: vara de cilindro
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.008
		cm.bottom_radius = 0.022
		cm.height = 1.5
		mi.mesh = cm
		mi.material_override = Materials.toon(Color(0.55, 0.4, 0.25))
		mi.position = Vector3(0, 0.7, 0)
		mi.name = "Rod"
		holder.add_child(mi)
	return ba

## Toon por superfície: `tint` = c, `tint2` = c escurecido, o resto mantém a cor do GLB.
static func _toon(n: Node, c: Color) -> void:
	for node in n.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi.mesh == null:
			continue
		for si in range(mi.mesh.get_surface_count()):
			var m := mi.mesh.surface_get_material(si)
			var nm := m.resource_name.to_lower() if m else ""
			var col := c
			if nm.begins_with("tint2"):
				col = c.darkened(0.35)
			elif not nm.begins_with("tint") and m is BaseMaterial3D:
				col = (m as BaseMaterial3D).albedo_color
			mi.set_surface_override_material(si, Materials.toon(col))

func _on_fishing(id: int, state: String) -> void:
	var p: SimEntity = Sim.player
	if p == null or not Sim.entities.has(id):
		return
	var e: SimEntity = Sim.entities[id]
	var near := e.map_id == p.map_id and e.position.distance_to(p.position) < RANGE_M
	if not near:
		return
	var mine := id == p.id
	match state:
		"cast":
			_sfx("fish_cast", e)
		"bite":
			_sfx("fish_bite", e)
		"caught":
			_sfx("fish_catch", e)
	if mine and state == "bite":
		Events.notification.emit(KeyBindings.fill("Fisgou! Aperte {interact}"))

func _sfx(sound: String, e: SimEntity) -> void:
	var s = main.get_node_or_null("Sfx") if main else null
	if s:
		s.play_at(sound, e.position, e == Sim.player)

func _process(_dt: float) -> void:
	var p: SimEntity = Sim.player
	if p == null:
		return
	if p.map_id != _station_map:
		_place_stations(p.map_id)
	var seen := {}
	for e: SimEntity in _fishers(p):
		if e.fish_state.is_empty() or e.position.distance_to(p.position) > RANGE_M:
			continue
		seen[e.id] = true
		_draw(e)
	for id in _rigs.keys():
		if not seen.has(id):
			_free(id)

func _fishers(p: SimEntity) -> Array:
	if not Sim.maps.has(p.map_id):
		return []
	return Sim.maps[p.map_id]["entities"]

func _rig(id: int) -> Dictionary:
	if _rigs.has(id):
		return _rigs[id]
	var bob := Node3D.new()
	bob.top_level = true
	bob.scale = Vector3.ONE * BOBBER_SCALE
	add_child(bob)
	var ps: PackedScene = load(BOBBER_SCENE) if ResourceLoader.exists(BOBBER_SCENE) else null
	var lava := Sim.entities.has(id) and str((Sim.entities[id] as SimEntity).fish_state.get("spot", {}).get("water", "")) == "lava"
	if ps:
		bob.add_child(ps.instantiate())
		_toon(bob, LAVA_BOBBER if lava else Color(0.9, 0.25, 0.2))
	else:
		var sm := MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = 0.07
		sp.height = 0.14
		sm.mesh = sp
		sm.material_override = Materials.toon(Color(0.9, 0.25, 0.2))
		bob.add_child(sm)
	var im := ImmediateMesh.new()
	var line := MeshInstance3D.new()
	line.mesh = im
	line.top_level = true
	line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lm := StandardMaterial3D.new()
	lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lm.albedo_color = Color(0.95, 0.95, 0.9)
	lm.cull_mode = BaseMaterial3D.CULL_DISABLED
	line.material_override = lm
	add_child(line)
	var mark := Label3D.new()
	mark.text = "!"
	mark.font_size = 96
	mark.outline_size = 18
	mark.modulate = Color(1.0, 0.85, 0.2)
	mark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	mark.no_depth_test = true
	mark.position = Vector3(0, 0.9 / BOBBER_SCALE, 0)
	mark.visible = false
	bob.add_child(mark)
	var r := {"bobber": bob, "line": line, "mesh": im, "mark": mark, "at": cast_point(Sim.entities[id]) if Sim.entities.has(id) else Vector3.ZERO}
	_rigs[id] = r
	return r

func _free(id: int) -> void:
	var r: Dictionary = _rigs[id]
	(r["bobber"] as Node).queue_free()
	(r["line"] as Node).queue_free()
	_rigs.erase(id)

## Ponto da boia: à frente do pescador, o 1º ponto em água (não andável e dentro do ponto) entre CAST_DIST e 2×;
## sem achar, o ponto para o centro (bobber_point).
static func cast_point(e: SimEntity) -> Vector3:
	var sp: Dictionary = e.fish_state.get("spot", {})
	var def: MapDef = GameData.maps.get(e.map_id)
	if sp.is_empty() or def == null:
		return bobber_point(e)
	var c: Vector2 = sp["at"]
	for ang in CAST_ANGLES:     # a margem da sim passa da água desenhada: a boia fica EDGE_IN m para dentro                    # de lado primeiro: o cais (só visual, a sim é água) sai reto da margem
		var yaw := e.facing + deg_to_rad(float(ang))
		var fwd := Vector3(sin(yaw), 0.0, cos(yaw))
		for i in range(9):
			var p := e.position + fwd * (CAST_DIST * (1.0 + i / 8.0))
			p.y = 0.0
			if Vector2(p.x, p.z).distance_to(c) <= float(sp["radius"]) - EDGE_IN and not MapGeometry.is_walkable(Sim, p, def, 0.8):
				return p
	return bobber_point(e)

## Ponto da boia para o centro da água (reserva do cast_point).
static func bobber_point(e: SimEntity) -> Vector3:
	var sp: Dictionary = e.fish_state.get("spot", {})
	if sp.is_empty():
		return e.position
	var c: Vector2 = sp["at"]
	var me := Vector2(e.position.x, e.position.z)
	var dc := clampf(me.distance_to(c) - CAST_DIST, 0.0, maxf(0.0, float(sp["radius"]) - EDGE_IN))   # sempre dentro da água
	var to := c + (me - c).normalized() * dc
	return Vector3(to.x, 0.0, to.y)

func _draw(e: SimEntity) -> void:
	var r := _rig(e.id)
	var bob: Node3D = r["bobber"]
	var t := Time.get_ticks_msec() / 1000.0
	var bite: bool = e.fish_state.get("phase") == "bite"
	var at: Vector3 = r["at"]
	at.y = WATER_Y + ((-SINK + sin(t * 30.0) * 0.03) if bite else sin(t * 2.2 + float(e.id)) * 0.025)
	bob.global_position = at
	(r["mark"] as Label3D).visible = bite
	var tip := e.position + Vector3(0, 2.0, 0)
	var v = main.views.get(e.id) if main and main.get("views") != null else null
	if v and v.get("kit") and v.kit.get("_rod") and is_instance_valid(v.kit._rod):
		var rod := (v.kit._rod as Node3D).get_node_or_null("RodAim/Rod") as Node3D
		if rod:
			tip = rod.global_transform * ROD_TIP
	var cam := get_viewport().get_camera_3d()
	var eye := cam.global_position if cam else tip + Vector3(0, 10, 10)
	var pts: Array = []
	for i in range(13):                         # linha com barriga
		var k := float(i) / 12.0
		var p := tip.lerp(at + Vector3(0, 0.08, 0), k)
		p.y -= sin(k * PI) * (0.04 if bite else 0.3)
		pts.append(p)
	var im: ImmediateMesh = r["mesh"]
	im.clear_surfaces()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in range(pts.size()):                 # fita virada para a câmera
		var p: Vector3 = pts[i]
		var dir: Vector3 = (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var side := dir.cross((eye - p).normalized()).normalized() * LINE_W * 0.5
		im.surface_add_vertex(p - side)
		im.surface_add_vertex(p + side)
	im.surface_end()

## Bancada de cozinha ao lado de cada Alquimista das cidades (só enfeite: fica atrás/ao lado do NPC, fora do caminho).
func _place_stations(map_id: String) -> void:
	_station_map = map_id
	for n in _stations:
		(n as Node).queue_free()
	_stations.clear()
	if not (map_id.begins_with("city_") or map_id == "elf_city") or not Sim.maps.has(map_id) or not ResourceLoader.exists(STATION_SCENE):
		return
	var ps: PackedScene = load(STATION_SCENE)
	for o: SimEntity in Sim.maps[map_id]["entities"]:
		if o.kind != SimEntity.Kind.NPC or str(o.npc_data.get("role", "")) != "alchemy":
			continue
		var n: Node3D = ps.instantiate()
		n.name = "CookingStation"
		var b := Basis(Vector3.UP, o.facing)
		n.position = o.position + b * STATION_OFFSET
		n.position.y = 0.0
		n.basis = b
		_toon(n, Color(0.55, 0.42, 0.3))
		add_child(n)
		_stations.append(n)

## Bancadas postas no mapa (testes/fotos).
func station_count() -> int:
	return _stations.size()
