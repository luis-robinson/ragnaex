class_name GatherView
extends Node3D
## Pontos de colheita do mapa atual (lidos da sim): erva, minério, concha, cogumelo, relíquia, caixote, minério estelar.
## Cada ponto é um modelinho com um brilho no chão que pulsa; some quando colhido e volta quando a sim reabre o ponto.

var map_id := ""
var _nodes: Array = []          # Node3D por ponto (mesma ordem de Sim.maps[map_id]["gather"])
var _t := 0.0

static func create(id: String) -> GatherView:
	var v := GatherView.new()
	v.name = "Gather"
	v.map_id = id
	return v

func _ready() -> void:
	if not Sim.maps.has(map_id):
		return
	for g in Sim.maps[map_id].get("gather", []):
		var n := _make_vein(g) if MiningSystem.is_vein(g) else null       # veio da Mineração: modelo do Blender (cheio/vazio/rico)
		if n == null:
			n = _make(str(g["kind"]))
		n.position = g["pos"]
		n.rotation.y = float(absi(hash(g["pos"])) % 360) * PI / 180.0
		add_child(n)
		_nodes.append(n)
	Events.gathered.connect(_on_gathered)
	_refresh()

func _on_gathered(mid: String, idx: int, _eid: int) -> void:
	if mid == map_id and idx >= 0 and idx < _nodes.size():
		_show(_nodes[idx], false)

## Ponto pronto ou não: veio com modelo troca para a pedra esgotada (`Empty`); o resto some.
func _show(n: Node3D, ready: bool) -> void:
	var full: Node3D = n.get_node_or_null("Full")
	if full == null:
		n.visible = ready
		return
	full.visible = ready
	var empty: Node3D = n.get_node_or_null("Empty")
	if empty:
		empty.visible = not ready

## Veio com os modelos prop_vein_<tipo>[_rich].glb + prop_vein_empty.glb (tools/blender; null = sem arquivo, fica o desenho).
func _make_vein(g: Dictionary) -> Node3D:
	var key := str(MiningSystem.tier_def(g).get("key", ""))
	var rich: bool = g.get("rich", false)
	var path := "res://assets/models/prop_vein_%s%s.glb" % [key, "_rich" if rich else ""]
	if not ResourceLoader.exists(path):
		path = "res://assets/models/prop_vein_rich.glb" if rich else ""
	if path == "" or not ResourceLoader.exists(path):
		return null
	var n := Node3D.new()
	var full: Node3D = (load(path) as PackedScene).instantiate()
	full.name = "Full"
	n.add_child(full)
	var ep := "res://assets/models/prop_vein_empty.glb"
	if ResourceLoader.exists(ep):
		var empty: Node3D = (load(ep) as PackedScene).instantiate()
		empty.name = "Empty"
		empty.visible = false
		n.add_child(empty)
	if rich:                                  # veio rico: brilho dourado no chão que pulsa
		var gl := MeshInstance3D.new()
		gl.name = "Glow"
		var disc := CylinderMesh.new()
		disc.top_radius = 1.0
		disc.bottom_radius = 1.0
		disc.height = 0.02
		disc.radial_segments = 16
		gl.mesh = disc
		gl.position.y = 0.02
		gl.material_override = Materials.glow(Color(1.0, 0.82, 0.4, 0.35), 1.0)
		gl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		full.add_child(gl)
	return n

func _process(delta: float) -> void:
	_t += delta
	if fmod(_t, 0.5) < delta:
		_refresh()
	var pulse := 0.55 + 0.35 * sin(_t * 3.0)
	for n in _nodes:
		if n.visible:
			var glow: MeshInstance3D = n.get_node_or_null("Glow")
			if glow == null and n.has_node("Full/Glow"):
				glow = n.get_node("Full/Glow")
			if glow:
				glow.scale = Vector3.ONE * (0.9 + pulse * 0.25)

func _refresh() -> void:
	if not Sim.maps.has(map_id):
		return
	var list: Array = Sim.maps[map_id].get("gather", [])
	for i in range(mini(list.size(), _nodes.size())):
		_show(_nodes[i], Sim.gather_ready(list[i]))      # rebrotou e vale no estágio (brasa de Kharzun só depois do K1c)

func _mesh(m: Mesh, col: Color, pos: Vector3, scl: Vector3 = Vector3.ONE, glow := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = Materials.glow(col, 1.6) if glow else Materials.toon(col)
	mi.position = pos
	mi.scale = scl
	return mi

func _sphere(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 10
	s.rings = 6
	return s

func _cyl(r_top: float, r_bot: float, h: float) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r_top
	c.bottom_radius = r_bot
	c.height = h
	c.radial_segments = 8
	return c

func _box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

func _make(kind: String) -> Node3D:
	var n := Node3D.new()
	var glow_col := Color(1.0, 0.95, 0.6)
	match kind:
		"herb", "herb_blue":
			var leaf := Color(0.35, 0.72, 0.32) if kind == "herb" else Color(0.3, 0.55, 0.85)
			glow_col = Color(0.6, 1.0, 0.55) if kind == "herb" else Color(0.55, 0.8, 1.0)
			for i in range(5):
				var a := TAU * i / 5.0
				var l := _mesh(_cyl(0.0, 0.07, 0.5), leaf, Vector3(cos(a) * 0.12, 0.22, sin(a) * 0.12))
				l.rotation = Vector3(sin(a) * 0.5, 0, -cos(a) * 0.5)
				n.add_child(l)
			n.add_child(_mesh(_sphere(0.07), Color(1, 1, 0.9), Vector3(0, 0.5, 0)))
		"ore", "star":
			var rock := Color(0.5, 0.48, 0.46)
			n.add_child(_mesh(_sphere(0.42), rock, Vector3(0, 0.22, 0), Vector3(1.2, 0.7, 1.0)))
			var gem := Color(0.85, 0.5, 0.25) if kind == "ore" else Color(0.45, 0.65, 1.0)
			glow_col = Color(1.0, 0.75, 0.45) if kind == "ore" else Color(0.5, 0.7, 1.0)
			for i in range(3):
				var a := TAU * i / 3.0 + 0.4
				var c := _mesh(_cyl(0.0, 0.08, 0.32), gem, Vector3(cos(a) * 0.22, 0.42, sin(a) * 0.18), Vector3.ONE, kind == "star")
				c.rotation = Vector3(sin(a) * 0.4, 0, -cos(a) * 0.4)
				n.add_child(c)
		"shell":
			glow_col = Color(1.0, 0.75, 0.65)
			n.add_child(_mesh(_sphere(0.22), Color(0.95, 0.55, 0.45), Vector3(0, 0.06, 0), Vector3(1.2, 0.45, 1.0)))
			n.add_child(_mesh(_sphere(0.14), Color(0.98, 0.85, 0.75), Vector3(0.3, 0.04, 0.12), Vector3(1.1, 0.4, 1.0)))
		"mushroom":
			glow_col = Color(1.0, 0.6, 0.55)
			for q in [[0.0, 0.0, 1.0], [0.22, 0.1, 0.65], [-0.18, 0.14, 0.55]]:
				var s: float = q[2]
				n.add_child(_mesh(_cyl(0.05 * s, 0.07 * s, 0.3 * s), Color(0.95, 0.92, 0.85), Vector3(q[0], 0.15 * s, q[1])))
				n.add_child(_mesh(_sphere(0.18 * s), Color(0.85, 0.25, 0.22), Vector3(q[0], 0.3 * s, q[1]), Vector3(1, 0.6, 1)))
		"relic":
			glow_col = Color(1.0, 0.9, 0.55)
			var shard := _mesh(_box(Vector3(0.45, 0.1, 0.32)), Color(0.78, 0.68, 0.45), Vector3(0, 0.08, 0))
			shard.rotation = Vector3(0.35, 0.3, 0.2)
			n.add_child(shard)
			var s2 := _mesh(_box(Vector3(0.25, 0.08, 0.2)), Color(0.7, 0.58, 0.38), Vector3(0.28, 0.05, 0.15))
			s2.rotation = Vector3(-0.2, 0.8, 0.1)
			n.add_child(s2)
		"cage", "candle", "drum", "brazier", "mirror", "censer", "cocoon", "altar":
			glow_col = Color(0.25, 1.0, 0.6)          # objeto de missão da Fenda (RiftSystem): brilho jade da raridade Ancestral
			_rift_shape(n, kind)
		_:   # caixote
			glow_col = Color(1.0, 0.85, 0.5)
			n.add_child(_mesh(_box(Vector3(0.7, 0.55, 0.55)), Color(0.6, 0.44, 0.28), Vector3(0, 0.28, 0)))
			n.add_child(_mesh(_box(Vector3(0.74, 0.08, 0.59)), Color(0.38, 0.27, 0.18), Vector3(0, 0.5, 0)))
	var g := MeshInstance3D.new()
	g.name = "Glow"
	var disc := CylinderMesh.new()
	disc.top_radius = 0.6
	disc.bottom_radius = 0.6
	disc.height = 0.02
	disc.radial_segments = 16
	g.mesh = disc
	g.position.y = 0.02
	g.material_override = Materials.glow(Color(glow_col.r, glow_col.g, glow_col.b, 0.35), 1.0)
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(g)
	return n

## Objetos das missões da Fenda (RiftSystem, E4): formas simples e legíveis de cima, uma por tipo de missão.
func _rift_shape(n: Node3D, kind: String) -> void:
	var iron := Color(0.32, 0.3, 0.3)
	match kind:
		"cage":
			n.add_child(_mesh(_box(Vector3(1.1, 0.1, 1.1)), iron, Vector3(0, 0.05, 0)))
			n.add_child(_mesh(_box(Vector3(1.1, 0.1, 1.1)), iron, Vector3(0, 1.3, 0)))
			for i in 8:
				var a := TAU * i / 8.0
				n.add_child(_mesh(_cyl(0.04, 0.04, 1.3), iron, Vector3(cos(a) * 0.5, 0.65, sin(a) * 0.5)))
			n.add_child(_mesh(_sphere(0.22), Color(0.7, 0.62, 0.52), Vector3(0, 0.45, 0), Vector3(1, 1.6, 1)))
		"candle":
			for q in [[0.0, 0.0, 1.0], [0.2, 0.12, 0.7], [-0.16, 0.15, 0.8]]:
				var h: float = 0.55 * float(q[2])
				n.add_child(_mesh(_cyl(0.06, 0.07, h), Color(0.12, 0.1, 0.14), Vector3(q[0], h * 0.5, q[1])))
				n.add_child(_mesh(_sphere(0.05), Color(0.6, 0.5, 1.0), Vector3(q[0], h + 0.06, q[1]), Vector3(1, 1.6, 1), true))
		"drum":
			n.add_child(_mesh(_cyl(0.45, 0.45, 0.7), Color(0.5, 0.25, 0.16), Vector3(0, 0.35, 0)))
			n.add_child(_mesh(_cyl(0.47, 0.47, 0.06), Color(0.85, 0.78, 0.62), Vector3(0, 0.72, 0)))
		"brazier":
			n.add_child(_mesh(_cyl(0.45, 0.2, 0.5), Color(0.36, 0.28, 0.2), Vector3(0, 0.55, 0)))
			n.add_child(_mesh(_cyl(0.08, 0.12, 0.35), iron, Vector3(0, 0.17, 0)))
			n.add_child(_mesh(_sphere(0.3), Color(1.0, 0.55, 0.2), Vector3(0, 0.85, 0), Vector3(1, 0.7, 1), true))
		"mirror":
			n.add_child(_mesh(_box(Vector3(0.7, 1.4, 0.08)), Color(0.75, 0.62, 0.35), Vector3(0, 0.75, 0)))
			n.add_child(_mesh(_box(Vector3(0.56, 1.2, 0.1)), Color(0.8, 0.88, 0.95), Vector3(0, 0.77, 0)))
		"censer":
			n.add_child(_mesh(_cyl(0.05, 0.05, 1.1), Color(0.6, 0.5, 0.3), Vector3(0, 0.55, 0)))
			n.add_child(_mesh(_sphere(0.25), Color(0.65, 0.5, 0.75), Vector3(0, 1.15, 0), Vector3(1, 0.8, 1), true))
		"cocoon":
			n.add_child(_mesh(_sphere(0.45), Color(0.82, 0.8, 0.66), Vector3(0, 0.6, 0), Vector3(0.8, 1.4, 0.8)))
		"altar":
			n.add_child(_mesh(_box(Vector3(1.0, 0.7, 0.7)), Color(0.42, 0.34, 0.28), Vector3(0, 0.35, 0)))
			n.add_child(_mesh(_box(Vector3(0.6, 0.12, 0.4)), Color(0.62, 0.46, 0.22), Vector3(0, 0.76, 0)))
