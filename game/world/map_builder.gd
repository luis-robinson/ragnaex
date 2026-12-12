class_name MapBuilder
extends RefCounted
## Constrói o visual de um MapDef: chão, obstáculos (blockout low-poly), decoração, portais, luz.
## Se existir assets/models/<map.model>.glb ele é carregado por cima do chão (os obstáculos
## continuam valendo para colisão, mas ficam invisíveis se o GLB existir).

static func build(def: MapDef) -> Node3D:
	_moss = def.ground_color.lerp(Color(0.42, 0.6, 0.32), 0.35)      # musgo das props puxa a grama da zona
	var root := Node3D.new()
	root.name = "Map_" + def.id
	Wind.apply(def)
	_fires = []

	# --- luz e ambiente ---
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.light_energy = def.sun_energy * (DUNGEON_SUN if is_dungeon(def) else 0.75)
	sun.light_color = def.ambient.lerp(Color(0.7, 0.75, 1.0), 0.4) if is_dungeon(def) else Color(1.0, 0.96, 0.88)
	sun.shadow_enabled = true
	sun.shadow_blur = 1.6                     # borda suave (fixa: igual nas duas cascatas)
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 1.5
	sun.directional_shadow_max_distance = 90.0
	sun.directional_shadow_fade_start = 0.9
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_blend_splits = true
	root.add_child(sun)
	root.add_child(_environment(def))

	# --- chão pintado (shader) + grama/flores (MultiMesh) ---
	var ground := _ground(def)
	root.add_child(ground)
	if def.interior:
		_interior_lights(def, root)
	else:
		root.add_child(_grass(def))

	var has_model := ResourceLoader.exists("res://assets/models/%s.glb" % def.model) if def.model != "" else false
	var zone := not def.roads.is_empty()        # zona do Blender: GLB (terreno/muralha/água) + props do JSON
	var tall: Array = []                        # peças altas do GLB (palmeira do dress.py): somem na frente do jogador
	if has_model:
		var scene: PackedScene = load("res://assets/models/%s.glb" % def.model)
		var model := scene.instantiate()
		_water = null
		if zone and not DevArgs.has("--old_water"):        # --old_water: água toon lisa de antes (comparar FPS)
			_water = WaterFx.create(model, def)
		if zone:
			_zone_materials(model, def)
		_collect_fires(model, Transform3D.IDENTITY)
		var spinners := _make_spinners(model) + _make_ships(model) + _make_beams(model) + _make_swings(model) + _make_cranes(model)
		root.add_child(model)
		if not spinners.is_empty():
			root.add_child(EnvMotion.create(spinners))
		if _water != null:
			root.add_child(_water)
			root.set_meta("water_fx", _water)
		set_vis_range(model)
		for mi in model.find_children("*det_alto*", "MeshInstance3D", true, false):
			mi.set_meta("occluder_h", (mi as MeshInstance3D).get_aabb().size.y)
			tall.append(mi)
		var tagged: Array = []                  # front sujo/limpo (MapDef.conquest_vis): pelo nome da peça
		if not def.conquest_vis.is_empty():
			for n in model.find_children("*", "Node3D", true, false):
				for cv in def.conquest_vis:
					if str(n.name).contains(str(cv["tag"])):
						tagged.append([n, cv])
		root.set_meta("conquest", tagged)
	if zone or not has_model:
		var obs_nodes: Array = []
		for ob in def.obstacles:
			if ob.get("hidden", false):
				continue
			var n := _obstacle(ob)
			if n:
				root.add_child(n)
				set_vis_range(n)
				if ob.has("if") or ob.has("unless") or ob.has("mark") or ob.has("no_mark"):      # marca de mundo: válvula do Ato IV
					var tl: Array = root.get_meta("conquest", [])
					tl.append([n, ob])
					root.set_meta("conquest", tl)
				var size: Vector3 = ob.get("size", Vector3.ONE)
				if size.y > 1.6:
					n.set_meta("occluder_h", size.y)
					obs_nodes.append(n)
		obs_nodes.append_array(tall)
		root.set_meta("occluders", obs_nodes)
	for d in def.decor:
		var n := _decor(d)
		if n:
			root.add_child(n)
			set_vis_range(n)
	var door_labels: Array = []
	for p in def.portals:
		var pn := _portal(p, def)
		root.add_child(pn)
		if p.get("door", false):
			door_labels.append(pn.get_child(pn.get_child_count() - 1))   # o Label3D é o último filho do capacho
	root.set_meta("door_labels", door_labels)
	for ob in def.obstacles:
		if ob.get("kind", "") == "fireplace" and not ob.get("hidden", false):
			var fp: Vector3 = ob["pos"]
			_fires.append({"pos": fp + Vector3(0, 0.3, 0), "top": fp.y + 0.9, "w": 0.8, "src": null, "energy": 2.2, "range": 6.0})
	if not _fires.is_empty():
		root.add_child(FireFx.create(_fires))
	apply_conquest(root)
	return root

## Pás de moinho (`*_moinho_pas`, peça própria no GLB): ganham um pivô no cubo (centro da caixa: pás em X simétricas)
## girando no eixo mais fino da caixa (o eixo do moinho). Devolve os pivôs + eixo para o `EnvMotion`.
const SPINNER_NAMES := ["moinho_pas"]
static func _make_spinners(model: Node) -> Array:
	var out: Array = []
	for pat in SPINNER_NAMES:
		for n in model.find_children("*" + pat + "*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			var box := mi.get_aabb()
			var hub := box.get_center()
			var sz := box.size
			var axis := Vector3.RIGHT if sz.x <= sz.y and sz.x <= sz.z else (Vector3.UP if sz.y <= sz.z else Vector3.BACK)
			var parent := mi.get_parent()
			var pivot := Node3D.new()
			pivot.name = str(mi.name) + "_pivo"
			pivot.transform = mi.transform * Transform3D(Basis.IDENTITY, hub)
			parent.add_child(pivot)
			parent.remove_child(mi)
			pivot.add_child(mi)
			mi.transform = Transform3D(Basis.IDENTITY, -hub)
			out.append({"node": pivot, "axis": axis})
	return out

## Peça pendurada do acabamento (`Dress.swing`: objeto `*det_balanco_<nome>_N`, origem no ponto de pendurar, ex. o sino
## rachado de Juramentos): o `EnvMotion` a balança em volta da origem com o vento. O que boia (`boia`, `bote`: origem na
## linha d'água) sobe, desce e balança como o navio (modo `rock`), com o ganho de `FLOAT_AMP`.
const FLOAT_AMP := {"boia": 4.0, "bote": 2.5}
static func _make_swings(model: Node) -> Array:
	var out: Array = []
	for n in model.find_children("*det_balanco_*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var nm := str(mi.name)
		var entry := {"node": mi, "mode": "swing", "base": mi.transform, "phase": float(absi(nm.hash()) % 628) / 100.0}
		for k in FLOAT_AMP:
			if nm.contains("det_balanco_" + k):
				entry["mode"] = "rock"
				entry["amp"] = FLOAT_AMP[k]
		if nm.contains("det_balanco_guindaste"):       # lança do guindaste de cais: gira no topo do poste
			entry["mode"] = "slew"
		out.append(entry)
	return out

## Braço do guindaste do estaleiro (`<x>_guindaste_braco`, objeto do build_city_port): ganha um pivô no topo do poste
## (`<x>_guindaste`, irmão no GLB) e gira devagar de um lado para o outro (modo `slew` do `EnvMotion`).
static func _make_cranes(model: Node) -> Array:
	var out: Array = []
	for n in model.find_children("*_guindaste_braco", "MeshInstance3D", true, false):
		var arm := n as MeshInstance3D
		var parent := arm.get_parent()
		var mast := parent.get_node_or_null(NodePath(str(arm.name).trim_suffix("_braco"))) as MeshInstance3D
		if mast == null:
			continue
		var mb := mast.transform * mast.get_aabb()
		var pivot := Node3D.new()
		pivot.name = str(arm.name) + "_pivo"
		pivot.position = Vector3(mb.get_center().x, mb.end.y, mb.get_center().z)
		var t := arm.transform
		parent.add_child(pivot)
		parent.remove_child(arm)
		pivot.add_child(arm)
		arm.transform = pivot.transform.affine_inverse() * t
		out.append({"node": pivot, "mode": "slew", "base": pivot.transform, "phase": float(absi(str(arm.name).hash()) % 628) / 100.0})
	return out

## Navio ancorado (`sea.ship`: peças `<navio>_casco`, `_conves`, `_popa`, `_ponta_*`, `_mastro_*`, `_vela_*`): todas num pivô
## na linha d'água (y = 0) no meio do casco, que o `EnvMotion` balança (rolar, arfar, subir e descer). Naufrágio fica parado.
static func _make_ships(model: Node) -> Array:
	var out: Array = []
	for n in model.find_children("*_casco", "MeshInstance3D", true, false):
		var hull := n as MeshInstance3D
		var prefix := str(hull.name).trim_suffix("_casco")
		if prefix.contains("naufragio"):
			continue
		var parent := hull.get_parent()
		var c := (hull.transform * hull.get_aabb()).get_center()
		var pivot := Node3D.new()
		pivot.name = prefix + "_balanco"
		pivot.position = Vector3(c.x, 0.0, c.z)
		var parts: Array = []
		for sib in parent.get_children():
			if sib is Node3D and str(sib.name).begins_with(prefix + "_"):
				parts.append(sib)
		parent.add_child(pivot)
		for part in parts:
			var t: Transform3D = (part as Node3D).transform
			parent.remove_child(part)
			pivot.add_child(part)
			(part as Node3D).transform = pivot.transform.affine_inverse() * t
		out.append({"node": pivot, "mode": "rock", "base": pivot.transform, "phase": float(absi(prefix.hash()) % 628) / 100.0})
	return out

## Farol aceso (`*_luz_vidro` do `sea.lighthouse` e do farolete do Porto): dois fachos de luz opostos girando devagar.
## O pivô leva o nome da lanterna (+ "_feixe"): a conquista (farol apagado/aceso) liga e desliga junto.
const BEAM_LENGTH := 24.0       # m até onde o facho vai
const BEAM_SPIN := 0.7          # rad/s (independe do vento)
const BEAM_COLOR := Color(1.0, 0.9, 0.6, 0.16)
static func _make_beams(model: Node) -> Array:
	var out: Array = []
	for n in model.find_children("*_luz_vidro", "MeshInstance3D", true, false):
		var lamp := n as MeshInstance3D
		var pivot := Node3D.new()
		pivot.name = str(lamp.name) + "_feixe"
		pivot.position = (lamp.transform * lamp.get_aabb()).get_center()
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.albedo_color = BEAM_COLOR
		for side in [-1.0, 1.0]:
			var cone := CylinderMesh.new()            # cone deitado: ponta fina na lanterna, boca larga longe
			cone.top_radius = 2.6               # o topo do cilindro vai para fora (rotação abaixo): boca larga longe
			cone.bottom_radius = 0.35
			cone.height = BEAM_LENGTH
			cone.radial_segments = 10
			cone.cap_top = false
			cone.cap_bottom = false
			var mi := MeshInstance3D.new()
			mi.mesh = cone
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.rotation = Vector3(0.0, 0.0, -side * PI * 0.5)
			mi.position = Vector3(side * BEAM_LENGTH * 0.5, 0.0, 0.0)
			pivot.add_child(mi)
		lamp.get_parent().add_child(pivot)
		out.append({"node": pivot, "axis": Vector3.UP, "speed": BEAM_SPIN})
	return out

## Fogueiras do mapa em construção (pontos do `FireFx`: luz, faíscas, fumaça).
static var _fires: Array = []
const FIRE_JOIN := 0.9          # m: vértices de chama mais perto que isto são a mesma fogueira
const FIRE_MAX_SPAN := 3.5      # m: mancha maior que isto (vala de brasa, chão de lava) não é fogueira

## Acha as chamas no GLB da zona e agrupa por proximidade: um ponto por fogueira/braseiro/vela.
## `glow_brasa*`/`fire` = fogo comum (com fumaça); `glow_espirito*` (Bosque) e `soul` (Cidadela) = chama fria sem fumaça;
## `glow_vela` = vela (luz pequena, sem fumaça).
static func _collect_fires(node: Node, xf: Transform3D) -> void:
	var t := xf * (node as Node3D).transform if node is Node3D else xf
	if node is MeshInstance3D and (node as MeshInstance3D).mesh != null:
		var mi := node as MeshInstance3D
		for i in range(mi.mesh.get_surface_count()):
			var src := mi.mesh.surface_get_material(i)
			var mname := src.resource_name if src else ""
			var kind := fire_kind(mname)
			if kind != "":
				var col := (src as BaseMaterial3D).albedo_color.srgb_to_linear() if src is BaseMaterial3D else FireFx.LIGHT_COLOR
				_cluster_fires(mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX], t, mi, kind, col)
	for c in node.get_children():
		_collect_fires(c, t)

## Tipo de chama pelo nome do material do GLB: "fire" | "spirit" | "candle" | "" (não é chama).
static func fire_kind(mname: String) -> String:
	if mname.begins_with("glow_brasa") or mname == "fire" or (mname.begins_with("glow_") and mname.contains("fogo")):
		return "fire"
	if mname.begins_with("glow_espirito") or mname == "soul":
		return "spirit"
	if mname.begins_with("glow_vela"):
		return "candle"
	return ""

static func _cluster_fires(verts: PackedVector3Array, t: Transform3D, src: Node3D, kind: String = "fire", color: Color = FireFx.LIGHT_COLOR) -> void:
	var boxes: Array[AABB] = []
	for v in verts:
		var p := t * v
		var hit := -1
		for k in range(boxes.size()):
			if boxes[k].grow(FIRE_JOIN).has_point(p):
				hit = k
				break
		if hit < 0:
			boxes.append(AABB(p, Vector3.ZERO))
		else:
			boxes[hit] = boxes[hit].expand(p)
	var merged := true
	while merged:                      # caixas que cresceram e se encostaram viram uma
		merged = false
		for a in range(boxes.size()):
			for b in range(boxes.size() - 1, a, -1):
				if boxes[a].grow(FIRE_JOIN).intersects(boxes[b]):
					boxes[a] = boxes[a].merge(boxes[b])
					boxes.remove_at(b)
					merged = true
	for bx in boxes:
		if maxf(bx.size.x, bx.size.z) > FIRE_MAX_SPAN:
			continue
		var c := bx.get_center()
		_fires.append({"pos": Vector3(c.x, bx.position.y, c.z), "top": bx.end.y, "w": maxf(bx.size.x, bx.size.z), "src": src,
			"kind": kind, "color": color})

## Mostra/esconde o que muda com a conquista (front sujo, acampamento pútrido, front limpo) pelas quests do jogador.
static func apply_conquest(root: Node) -> void:
	for pair in root.get_meta("conquest", []):
		var n: Node3D = pair[0]
		if is_instance_valid(n):
			n.visible = WorldState.active(Sim, pair[1])

## Dungeon (mapa com parent_map): subterrâneo escuro, sem céu, névoa densa; o jogador leva a própria luz (main.gd).
const DUNGEON_SUN := 0.5
const DUNGEON_FOG := 0.007
const TORCH_COLOR := Color(1.0, 0.72, 0.42)

static func is_dungeon(def: MapDef) -> bool:
	return (def.parent_map != "" or RiftSystem.is_rift(def.id) or ThemeDungeonSystem.is_theme(def.id)) and not def.interior     # Fenda: cenário de masmorra (sem zona-mãe)

## Céu procedural (luz ambiente e reflexo vêm dele), AO + luz indireta em tela, brilho suave,
## névoa de profundidade e correção de cor. Cores derivam do `ambient` do mapa.
static func _environment(def: MapDef) -> WorldEnvironment:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = def.ambient.lerp(Color(0.32, 0.52, 0.86), 0.65)
	sky_mat.sky_horizon_color = def.ambient.lerp(Color(0.82, 0.87, 0.95), 0.5)
	sky_mat.ground_horizon_color = sky_mat.sky_horizon_color.darkened(0.1)
	sky_mat.ground_bottom_color = def.ground_color.darkened(0.35)
	sky_mat.sun_angle_max = 20.0
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.75
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_exposure = 1.0
	e.tonemap_white = 6.0
	e.ssao_enabled = true
	e.ssao_radius = 1.4
	e.ssao_intensity = 1.8
	e.ssao_power = 1.4
	e.ssao_light_affect = 0.15
	e.ssil_enabled = false
	e.ssil_radius = 3.0
	e.ssil_intensity = 0.6
	e.glow_enabled = true
	e.glow_intensity = 0.45
	e.glow_strength = 0.9
	e.glow_bloom = 0.04
	e.glow_hdr_threshold = 1.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	e.fog_enabled = true
	e.fog_light_color = sky_mat.sky_horizon_color
	e.fog_density = 0.0012
	e.fog_aerial_perspective = 0.15
	e.fog_sky_affect = 0.4
	e.adjustment_enabled = true
	e.adjustment_brightness = 1.06
	e.adjustment_contrast = 1.1
	e.adjustment_saturation = 1.2
	if is_dungeon(def):
		var dark := def.ambient.darkened(0.88)
		e.background_mode = Environment.BG_COLOR
		e.background_color = dark
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = def.ambient.darkened(0.15)
		e.ambient_light_energy = 0.9
		e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
		e.fog_light_color = dark
		e.fog_density = DUNGEON_FOG
		e.fog_aerial_perspective = 0.0
		e.fog_sky_affect = 1.0
		e.glow_intensity = 0.7
		e.adjustment_saturation = 1.1
	if def.interior:                       # dentro de casa: fundo escuro, luz quente, sem névoa nem céu
		e.background_mode = Environment.BG_COLOR
		e.background_color = Color(0.05, 0.035, 0.03)
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = def.ambient
		e.ambient_light_energy = 0.55
		e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
		e.fog_enabled = false
		e.glow_intensity = 0.6
	var env := WorldEnvironment.new()
	env.environment = e
	return env

## Luz de dentro de casa: lampiões no teto (cor do `ambient`) e a lareira acesa.
static func _interior_lights(def: MapDef, root: Node3D) -> void:
	var h := def.half()
	for x in [-h.x * 0.5, h.x * 0.5]:
		var l := OmniLight3D.new()
		l.light_color = def.ambient
		l.light_energy = 1.6
		l.omni_range = maxf(h.x, h.y) * 1.6
		l.position = Vector3(x, 3.2, 0.0)
		root.add_child(l)
	for ob in def.obstacles:
		if ob.get("kind", "") == "cauldron":          # lareira: luz que tremula no FireFx
			var f := OmniLight3D.new()
			f.light_color = Color(0.45, 1.0, 0.5)
			f.light_energy = 2.2
			f.omni_range = 6.0
			f.position = (ob["pos"] as Vector3) + Vector3(0, 0.9, 0.8)
			root.add_child(f)

## Porta de casa: capacho (tapete retangular, sem brilho) virado para a frente da casa e o nome por cima
## (sem o arco azul dos portais de zona). O disco luminoso antigo virava uma mancha amarela na praça (R2 #17).
const DOORMAT_SIZE := Vector2(1.5, 0.9)          # largura ao longo da parede x profundidade
const DOORMAT_COLOR := Color(0.56, 0.42, 0.32)   # tapete de lã crua, terroso (valor perto do calçamento, pouca saturação)
const DOORMAT_BORDER := Color(0.4, 0.3, 0.23)

static func _door_marker(p: Dictionary, def: MapDef = null) -> Node3D:
	var n := Node3D.new()
	n.name = "Door_" + p["id"]
	n.position = p["pos"]
	var front := door_front(p["pos"], def)
	n.rotation.y = atan2(front.x, front.z)
	var rim := _box(Vector3(DOORMAT_SIZE.x + 0.14, 0.03, DOORMAT_SIZE.y + 0.14), DOORMAT_BORDER)
	rim.name = "Doormat"
	rim.position.y = 0.015
	rim.material_override = Materials.toon(DOORMAT_BORDER, false)
	rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(rim)
	var mat := _box(Vector3(DOORMAT_SIZE.x, 0.035, DOORMAT_SIZE.y), DOORMAT_COLOR)
	mat.position.y = 0.0175
	mat.material_override = Materials.toon(DOORMAT_COLOR, false)
	mat.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(mat)
	var label := Label3D.new()
	label.text = p.get("label", "")
	label.position.y = 2.9
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 40
	label.pixel_size = 0.01
	label.outline_size = 10
	label.modulate = Color(1.0, 0.9, 0.65)
	n.add_child(label)
	return n

## Frente da porta: da casa mais perto (até 8 m) para a porta; sem casa (saída de interior) = +z.
static func door_front(pos: Vector3, def: MapDef) -> Vector3:
	var best := Vector3.ZERO
	var bd := 8.0
	if def:
		for ob in def.obstacles:
			if ob.get("kind", "") != "house":
				continue
			var d: float = (ob["pos"] as Vector3).distance_to(pos)
			if d < bd:
				bd = d
				best = ob["pos"]
	if bd >= 8.0:
		return Vector3(0, 0, 1)
	var f := pos - best
	f.y = 0.0
	return f.normalized() if f.length() > 0.01 else Vector3(0, 0, 1)

## stones: 0 = sem calçamento, 0..1 = manchas de lajes, 1 = calçado inteiro (ruas).
static func _ground_material(a: Color, b: Color, dirt: Color, dirt_amount: float, seed: float,
		stones: float = 0.0, stone_size: float = 1.2, stone_color: Color = Color(0.72, 0.7, 0.65)) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/ground.gdshader")
	m.set_shader_parameter("color_a", a)
	m.set_shader_parameter("color_b", b)
	m.set_shader_parameter("color_dirt", dirt)
	m.set_shader_parameter("dirt_amount", dirt_amount)
	m.set_shader_parameter("seed", seed)
	m.set_shader_parameter("stones", stones)
	m.set_shader_parameter("stone_size", stone_size)
	m.set_shader_parameter("stone_color", stone_color)
	return m

static func _dirt_color(def: MapDef) -> Color:
	var dry := def.ground_color.s < 0.25
	return def.ground_color.darkened(0.12).lerp(Color(0.6, 0.54, 0.46), 0.45) if dry else def.ground_color.lerp(Color(0.62, 0.5, 0.36), 0.7)

static func _ground(def: MapDef) -> Node3D:
	var n := Node3D.new()
	n.name = "Ground"
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = def.size + (Vector2(0.6, 0.6) if def.interior else Vector2(90, 90))     # passa da borda: o mapa "continua" (casa: só a sala)
	pm.subdivide_width = 8
	pm.subdivide_depth = 8
	mi.mesh = pm
	var dry := def.ground_color.s < 0.25
	mi.material_override = _ground_material(def.ground_color.lightened(0.1), def.ground_color_alt.darkened(0.14 if dry else 0.08),
		_dirt_color(def), 0.12 if def.is_town and def.town_radius <= 0.0 else (0.38 if dry else 0.2), float(def.id.hash() % 97),
		0.55 if dry else 0.0, 1.3, def.ground_color.lightened(0.18))   # ruínas: restos de calçamento
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # sem auto-sombra (acne)
	n.add_child(mi)
	return n

## Grama e flores espalhadas por ruído (manchas), longe de obstáculos, caminhos e portais.
## Zonas de rocha e cinza (Kharzun): quase sem grama (fração da densidade normal).
const BARREN_GRASS := {"field_kharzun": 0.12, "city_concordia": 0.35, "field_ash": 0.2, "field_forge": 0.1, "throne_citadel": 0.1}      # Ato V: cinza, basalto e a pedra da Cidadela

static func _grass(def: MapDef) -> Node3D:
	var n := Node3D.new()
	n.name = "Grass"
	var rng := RandomNumberGenerator.new()
	rng.seed = def.id.hash()
	var noise := FastNoiseLite.new()
	noise.seed = def.id.hash()
	noise.frequency = 0.045
	var h := def.half()
	var dry := def.ground_color.s < 0.25        # ruínas: grama seca e rala
	var density := 0.35 if def.is_town else (0.45 if dry else 0.9)
	var mask := _zone_mask(def) if not def.roads.is_empty() else {}
	if not mask.is_empty():
		density = 0.62
	density *= float(BARREN_GRASS.get(def.id, 1.0))
	var count := int(def.size.x * def.size.y * density)
	var blocked := func(p: Vector3) -> bool:
		if not mask.is_empty():
			return _mask_blocked(mask, p)
		for ob in def.obstacles:
			var op: Vector3 = ob["pos"]
			var sz: Vector3 = ob.get("size", Vector3.ONE)
			if absf(p.x - op.x) < sz.x * 0.5 + 0.4 and absf(p.z - op.z) < sz.z * 0.5 + 0.4:
				return true
		for d in def.decor:
			if d.get("kind", "") == "path":
				var dp: Vector3 = d["pos"]
				var ds: Vector3 = d.get("size", Vector3.ONE)
				if absf(p.x - dp.x) < ds.x * 0.5 + 0.2 and absf(p.z - dp.z) < ds.z * 0.5 + 0.2:
					return true
		for pt in def.portals:
			if p.distance_to(pt["pos"]) < float(pt.get("radius", 2.0)) + 1.0:
				return true
		return false
	var xforms: Array = []
	var colors: Array = []
	var flowers: Array = []
	var flower_cols: Array = []
	var palette := [Color(1, 0.85, 0.35), Color(1, 0.55, 0.65), Color(0.85, 0.75, 1), Color(1, 1, 1)]
	var tries := 0
	while xforms.size() < count and tries < count * 4:
		tries += 1
		var p := Vector3(rng.randf_range(-h.x, h.x), 0, rng.randf_range(-h.y, h.y))
		var nv := noise.get_noise_2d(p.x, p.z)       # -1..1: manchas densas e clareiras
		if rng.randf() > clampf(0.55 + nv * 0.9, 0.08, 1.0) or blocked.call(p):
			continue
		var s := rng.randf_range(0.7, 1.35) * (0.75 if dry else 1.0)
		var t := Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.8, 1.3), s)), p)
		xforms.append(t)
		colors.append(Color(1, 1, 1).lerp(Color(0.85, 0.95, 0.75), rng.randf()))
		if not dry and nv > 0.1 and rng.randf() < 0.05:
			flowers.append(Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * rng.randf_range(0.8, 1.2)), p + Vector3(rng.randf_range(-0.2, 0.2), 0, rng.randf_range(-0.2, 0.2))))
			flower_cols.append(palette[rng.randi() % palette.size()])
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/grass.gdshader")
	gm.set_shader_parameter("base_color", def.ground_color_alt.darkened(0.06))
	gm.set_shader_parameter("tip_color", def.ground_color.lightened(0.3) if not dry else Color(0.78, 0.74, 0.56))
	n.add_child(_multimesh(_tuft_mesh(), gm, xforms, colors))
	if flowers.size() > 0:
		var fm := Materials.toon(Color.WHITE, false, 0.15)
		n.add_child(_multimesh(_flower_mesh(), fm, flowers, flower_cols))
	return n

## Grade de 1 m marcando onde NÃO nasce grama: estradas, água, vila murada, obstáculos e fora do vale.
static func _zone_mask(def: MapDef) -> Dictionary:
	var h := def.half()
	var w := int(def.size.x)
	var d := int(def.size.y)
	var cells := PackedByteArray()
	cells.resize(w * d)
	var mark := func(cx: float, cz: float, r: float) -> void:
		for ix in range(int(floor(cx - r + h.x)), int(ceil(cx + r + h.x)) + 1):
			for iz in range(int(floor(cz - r + h.y)), int(ceil(cz + r + h.y)) + 1):
				if ix >= 0 and iz >= 0 and ix < w and iz < d and Vector2(ix - h.x + 0.5 - cx, iz - h.y + 0.5 - cz).length() <= r:
					cells[iz * w + ix] = 1
	var lines: Array = def.roads + def.water
	for l in lines:
		if l.has("pts"):
			var pts: PackedVector2Array = l["pts"]
			var half_w: float = float(l.get("w", 4.0)) * 0.5 + (1.6 if l.get("kind", "") == "river" else 0.4)
			if pts.size() == 1:
				mark.call(pts[0].x, pts[0].y, float(l.get("r", half_w)))
			for i in range(pts.size() - 1):
				var seg := pts[i + 1] - pts[i]
				var steps := maxi(1, int(seg.length() / 0.8))
				for k in range(steps + 1):
					var q := pts[i] + seg * (float(k) / steps)
					mark.call(q.x, q.y, half_w)
			if l.get("kind", "") == "road" and pts.size() > 1 and _ends_at_portal(def, pts[-1]):
				_mask_portal_end(mark, pts, float(l.get("w", 4.0)))
		elif l.get("kind", "") == "lake":
			var lp: Vector2 = l["pos"]
			mark.call(lp.x, lp.y, float(l["r"]) + float(l.get("shore", 2.2)))     # mar: a praia toda sem grama
	for ob in def.obstacles:
		var op: Vector3 = ob["pos"]
		var sz: Vector3 = ob.get("size", Vector3.ONE)
		if ob.get("kind", "") in ["cliff", "wall"]:
			continue          # colisão fina/fora do vale: tratada abaixo
		mark.call(op.x, op.z, minf(maxf(sz.x, sz.z) * 0.5 + 0.3, 14.0))
	return {"cells": cells, "w": w, "d": d, "h": h, "town_c": def.town_center, "town_r": def.town_radius + 1.5,
		"rim": _rim_radius(def)}

## Estrada que acaba num portal (até 6 m dele: a mesma regra do build_<zona>.py).
static func _ends_at_portal(def: MapDef, end: Vector2) -> bool:
	for pt in def.portals:
		var pp: Vector3 = pt["pos"]
		if Vector2(pp.x - end.x, pp.z - end.y).length() <= 6.0:
			return true
	return false

## Fim de estrada no portal: no Blender só a MALHA ondula (largura +16%, desvio 0,5 m nos últimos ~43 m) e ganha um
## terreiro de terra (raio ~0,95 w com borda irregular + borrão de lado); a polilinha da sim não muda. Sem isto a grama
## nascia na parte larga e no terreiro, e a ponta da estrada parecia rala, com capim por cima.
const PORTAL_ROAD_TAIL := 43.0
static func _mask_portal_end(mark: Callable, pts: PackedVector2Array, w: float) -> void:
	var half_w := w * 0.5 * 1.16 + 0.5 + 0.4
	var left := PORTAL_ROAD_TAIL
	var i := pts.size() - 1
	while i > 0 and left > 0.0:
		var seg := pts[i - 1] - pts[i]
		var steps := maxi(1, int(seg.length() / 0.8))
		for k in range(steps + 1):
			var q := pts[i] + seg * (float(k) / steps)
			mark.call(q.x, q.y, half_w)
		left -= seg.length()
		i -= 1
	mark.call(pts[-1].x, pts[-1].y, w * 1.25)

## Raio aproximado do andável (o anel de penhascos vem como obstáculos "cliff").
static func _rim_radius(def: MapDef) -> float:
	var r := 0.0
	var n := 0
	for ob in def.obstacles:
		if ob.get("kind", "") == "cliff":
			var op: Vector3 = ob["pos"]
			r += Vector2(op.x, op.z).length()
			n += 1
	return r / n if n > 0 else INF

static func _mask_blocked(mask: Dictionary, p: Vector3) -> bool:
	var h: Vector2 = mask["h"]
	var ix := int(p.x + h.x)
	var iz := int(p.z + h.y)
	if ix < 0 or iz < 0 or ix >= mask["w"] or iz >= mask["d"]:
		return true
	if Vector2(p.x, p.z).length() > float(mask["rim"]) - 2.0:
		return true
	var tc: Vector3 = mask["town_c"]
	if Vector2(p.x - tc.x, p.z - tc.z).length() < float(mask["town_r"]):
		return true
	return mask["cells"][iz * int(mask["w"]) + ix] == 1

static var _vcol_mats := {}

## Toon branco que lê a cor do vértice (sRGB): o material único dos lotes de detalhe da zona (tools/blender/zones/dress.py).
## `wave` = lote de teia (`det_vcol_teia` do Dress): véus e fios ondulam com o vento (`WEB_WAVE`, toon e contorno).
static func _vcol_material(outline: bool, sway: bool = false, wave: bool = false) -> ShaderMaterial:
	var key := Vector3i(int(outline), int(sway), int(wave))
	if not _vcol_mats.has(key):
		var m: ShaderMaterial = (Materials.foliage(Color.WHITE, outline, 0.0, MINI_SWAY.x, MINI_SWAY.y) if sway else Materials.toon(Color.WHITE, outline)).duplicate()
		m.set_shader_parameter("vcol_srgb", true)
		if wave:
			m.set_shader_parameter("cloth_wave", WEB_WAVE)
			if m.next_pass:
				var o: ShaderMaterial = m.next_pass.duplicate()
				o.set_shader_parameter("cloth_wave", WEB_WAVE)
				m.next_pass = o
		_vcol_mats[key] = m
	return _vcol_mats[key]

## Vinho do acabamento (`det_vcol_vinho`): shader de líquido com a cor do vértice (`shaders/spatial_env_liquid.gdshader`).
static var _liquid: ShaderMaterial = null
static func _liquid_material() -> ShaderMaterial:
	if _liquid == null:
		_liquid = ShaderMaterial.new()
		_liquid.shader = load("res://shaders/spatial_env_liquid.gdshader")
	return _liquid

const WEB_WAVE := 0.06                 # teia ao vento: metros da onda com vento 1
## Miudeza do acabamento (capim, junco, flor; seixos quase não sobem, então quase não andam): vento baixo.
const MINI_SWAY := Vector2(0.05, 0.6)
## Árvore modelada na zona (`Z_<zona>_arvore_*`, palmeira): copa grande balança devagar.
const ZONE_TREE_SWAY := Vector2(0.2, 9.0)

static var _water: WaterFx = null        # água do mapa em construção (materiais + margem)

static var _cloth_mats := {}
const CLOTH_BAND_SOFT := 0.3            # pano (bandeira/estandarte): terminador bem largo, as dobras do Blender viram degradê
const CLOTH_WAVE := 0.07               # pano ao vento: metros da onda com vento 1
const CLOTH_SHADOW := 0.55              # pano: sombra um pouco mais funda que o toon comum (dobra lê de cima)

## Toon do pano das bandeiras (`pano_*`, `bandeira_*` do horde.cloth): com o terminador estreito do toon as dobras
## (±35°) caíam todas no mesmo tom e a bandeira lia como placa chapada; aqui a transição é larga.
## `wave` = ondula com o vento (`CLOTH_WAVE`, também no contorno, senão a borda preta descola do pano).
static func _cloth_material(c: Color, wave: bool = true) -> ShaderMaterial:
	var key := c.to_html() + ("" if wave else "_still")
	if not _cloth_mats.has(key):
		var m: ShaderMaterial = Materials.toon(c).duplicate()
		if wave:
			m.set_shader_parameter("cloth_wave", CLOTH_WAVE)
			var o: ShaderMaterial = m.next_pass.duplicate()
			o.set_shader_parameter("cloth_wave", CLOTH_WAVE)
			m.next_pass = o
		m.set_shader_parameter("band_softness", CLOTH_BAND_SOFT)
		m.set_shader_parameter("shadow_strength", CLOTH_SHADOW)
		_cloth_mats[key] = m
	return _cloth_mats[key]

## Troca os materiais do GLB da zona pelos do jogo (toon, chão de terra/paralelepípedo, água).
static func _zone_materials(node: Node, def: MapDef) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		for i in range(mi.mesh.get_surface_count()):
			var src := mi.mesh.surface_get_material(i)
			var mname := src.resource_name if src else ""
			var base := (src as BaseMaterial3D).albedo_color if src is BaseMaterial3D else Color.GRAY
			var mat: Material
			if mname.begins_with("pave_") or mname.begins_with("patch_"):
				# manchas de região (Blender: zone_lib.patch): calçamento ou chão pintado na cor do material
				var paved := mname.begins_with("pave_")
				var c := base.srgb_to_linear()      # o import do glTF clareia a cor; volta ao tom escolhido no Blender
				mi.set_surface_override_material(i, _ground_material(c.lightened(0.05), c.darkened(0.05), c.darkened(0.14),
					0.0 if paved else 0.25, float(mname.hash() % 97), 1.0 if paved else 0.0, 1.0, c))
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname == "det_vcol_vinho":          # vinho das fontes e lagares (Dress): mexe na superfície e escorre no fio
				mi.set_surface_override_material(i, _liquid_material())
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname.begins_with("det_vcol"):      # lotes do dress.py: a cor vem no vértice, um material por zona
				var flat := mname == "det_vcol_chao"                 # manchas de chão: sem contorno e sem sombra
				mi.set_surface_override_material(i, _vcol_material(not flat, mname == "det_vcol_mini", mname == "det_vcol_teia"))
				if flat or mname == "det_vcol_mini":                 # miudeza (capim, seixo, flor): contorno sim, sombra não
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname.begins_with("glow_brasa") or mname.begins_with("glow_lava") or fire_kind(mname) == "fire":     # fogueira/braseiro/fogo do farol: chama com miolo claro e tremor
				mi.set_surface_override_material(i, Materials.fire(base.srgb_to_linear()))
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname.begins_with("glow_espirito") or mname.begins_with("glow_vela"):  # chama de espírito (Bosque) e vela: lambe como o fogo
				var fc := base.srgb_to_linear()
				var core := fc.lightened(0.6) if mname.begins_with("glow_espirito") else Materials.FIRE_CORE
				mi.set_surface_override_material(i, Materials.fire(fc, 1.5, core))
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname.begins_with("glow_"):        # runa, cristal, seiva respiram; lanterna tremula, Véu ondula, Coração bate (Materials.glow_style_of)
				mi.set_surface_override_material(i, Materials.glow_pulse(base.srgb_to_linear(), 1.5, Materials.glow_style_of(mname)))
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				continue
			if mname.begins_with("pano_") or mname.begins_with("bandeira_") or mname.begins_with("vela_"):     # pano dobrado (horde.cloth) e vela de navio: degradê nas dobras, ondula ao vento
				mi.set_surface_override_material(i, _cloth_material(base, not mname.contains("toldo")))     # toldo = lona esticada, parada
				continue
			if _water != null and WaterFx.is_water(mname):      # água: shader próprio (ondas, margem, espuma)
				var wbase := base if (mname == "water" or mname == "water_dark" or mname.begins_with("agua_")) else base.srgb_to_linear()
				mi.set_surface_override_material(i, _water.material_for(mname, wbase))
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				if mname.begins_with("agua_funda"):
					mi.sorting_offset = 0.5      # desenha depois da água rasa
				continue
			match mname:
				"road":
					if _blender_road(def):      # zona aberta: a cor da estrada do Blender (como os patch_), terra firme
						var rc := base.srgb_to_linear()
						mat = _ground_material(rc.lightened(0.05), rc.darkened(0.05), rc.darkened(0.12), 0.0, 3.0)
					else:
						mat = _ground_material(_dirt_color(def).lightened(0.08), _dirt_color(def), _dirt_color(def).darkened(0.1), 0.0, 3.0)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"street":
					mat = _ground_material(Color(0.74, 0.7, 0.62), Color(0.68, 0.64, 0.56), Color(0.6, 0.55, 0.47), 0.0, 5.0, 1.0, 0.9, Color(0.8, 0.77, 0.7))
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"chasm":                   # fenda funda (Fortaleza dos Ossos): quase preta, brilho roxo fraco
					mat = Materials.toon(base.srgb_to_linear(), false, 0.18)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"icewater":                # água escura nos buracos do gelo (Torre do Mago Gélido)
					mat = Materials.toon(base.srgb_to_linear(), false, 0.1)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"soul":                    # chama de almas (Cidadela do Lich): verde, lambe como o fogo (FireFx dá a luz)
					mat = Materials.fire(base.srgb_to_linear(), 1.6, base.srgb_to_linear().lightened(0.6))
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"soulwater":               # poço de almas (Cidadela do Lich): verde-escuro com brilho fraco
					mat = Materials.toon(base.srgb_to_linear(), false, 0.35)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"bile":                    # rio/lagoa de bile (Covil do Carniçal): cor do Blender, sem puxar para o azul
					mat = Materials.toon(base.srgb_to_linear(), false, 0.12)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"water", "water_dark":
					if def.water_tints.has(mname):      # cor própria da zona (mangue): a do Blender, sem puxar para o azul
						mat = Materials.toon(def.water_tints[mname], false, 0.25)
					else:
						mat = Materials.toon(base.lerp(Color(0.4, 0.66, 0.86), 0.25), false, 0.25)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"fire":
					mat = Materials.fire(Color(1.0, 0.6, 0.2), 1.6)
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				"cliff_grass", "hill_grass":
					mat = Materials.toon(def.ground_color.lerp(base, 0.4), false)
				"cliff_rock", "cliff_rock_d", "stone_ruin", "wheat", "hay", "snow":
					mat = Materials.toon(base, false)
				"roof":
					mat = Materials.toon(base, false)
				_:
					var nm := str(mi.name)
					if nm.contains("_arvore_") or nm.contains("palm"):      # árvore da zona: vento na copa
						mat = Materials.foliage(base, true, 0.0, ZONE_TREE_SWAY.x, ZONE_TREE_SWAY.y)
					else:
						mat = Materials.toon(base)
			mi.set_surface_override_material(i, mat)
	for c in node.get_children():
		_zone_materials(c, def)

## Estrada na cor do Blender: zonas abertas (vales, cidades). Dungeons, fortalezas e cidadelas seguem com a terra
## derivada do chão (`_dirt_color`): lá o material `road` é piso de pátio/corredor.
static func _blender_road(def: MapDef) -> bool:
	return not is_dungeon(def) and not def.id.begins_with("fort_") and not def.id.ends_with("_citadel")

static func _multimesh(mesh: Mesh, material: Material, xforms: Array, colors: Array) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in range(xforms.size()):
		mm.set_instance_transform(i, xforms[i])
		mm.set_instance_color(i, colors[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.material_override = material
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi

## Tufo: 7 lâminas finas em leque (UV.y = 0 na base, 1 na ponta).
static func _tuft_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in range(7):
		var a := TAU * i / 7.0 + rng.randf_range(-0.3, 0.3)
		var dir := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-dir.z, 0, dir.x) * rng.randf_range(0.035, 0.05)
		var base := dir * rng.randf_range(0.0, 0.12)
		var height := rng.randf_range(0.28, 0.5)
		var tip := base + dir * rng.randf_range(0.08, 0.18) + Vector3.UP * height
		st.set_color(Color.WHITE)
		st.set_normal(Vector3.UP)
		st.set_uv(Vector2(0, 0)); st.add_vertex(base - side)
		st.set_uv(Vector2(1, 0)); st.add_vertex(base + side)
		st.set_uv(Vector2(0.5, 1)); st.add_vertex(tip)
	return st.commit()

## Flor: haste curta + miolo amarelo + 5 pétalas (cor da instância).
static func _flower_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var top := Vector3(0, 0.32, 0)
	for i in range(5):
		var a0 := TAU * i / 5.0
		var a1 := a0 + TAU / 10.0
		var a2 := a0 - TAU / 10.0
		st.set_color(Color.WHITE)
		st.add_vertex(top)
		st.add_vertex(top + Vector3(cos(a1), 0.02, sin(a1)) * 0.09)
		st.add_vertex(top + Vector3(cos(a0), 0.05, sin(a0)) * 0.13)
		st.add_vertex(top)
		st.add_vertex(top + Vector3(cos(a0), 0.05, sin(a0)) * 0.13)
		st.add_vertex(top + Vector3(cos(a2), 0.02, sin(a2)) * 0.09)
	# miolo
	for i in range(6):
		var a0 := TAU * i / 6.0
		var a1 := TAU * (i + 1) / 6.0
		st.set_color(Color(1.4, 1.1, 0.2))
		st.add_vertex(top + Vector3(0, 0.03, 0))
		st.add_vertex(top + Vector3(cos(a1) * 0.035, 0.025, sin(a1) * 0.035))
		st.add_vertex(top + Vector3(cos(a0) * 0.035, 0.025, sin(a0) * 0.035))
	return st.commit()

static func _box(size: Vector3, color: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = Materials.toon(color)
	return mi

static func _cyl(top: float, bottom: float, height: float, color: Color, sides: int = 8) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = top
	cm.bottom_radius = bottom
	cm.height = height
	cm.radial_segments = sides
	mi.mesh = cm
	mi.material_override = Materials.toon(color)
	return mi

static func _sphere(radius: float, color: Color, segments: int = 8) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = radius
	sm.height = radius * 2.0
	sm.radial_segments = segments
	sm.rings = max(4, segments / 2)
	mi.mesh = sm
	mi.material_override = Materials.toon(color)
	return mi

static var _prop_cache: Dictionary = {}
## Vento nos props de planta: tipo -> (metros que o topo anda com vento 1, altura em que dobra inteira).
const FOLIAGE_SWAY := {
	"tree": Vector2(0.22, 4.5), "pine": Vector2(0.15, 6.0), "dead_tree": Vector2(0.06, 4.5),
	"bush": Vector2(0.07, 1.3), "reeds": Vector2(0.16, 1.5), "flowers": Vector2(0.06, 0.5),
}
## Props somem além disto (medido da câmera, que fica ~19 m acima do chão); grandes vão mais longe.
const PROP_VIS_RANGE := 78.0
const BIG_VIS_RANGE := 150.0

## Distância de desenho em toda malha de um nó (props e peças do GLB da zona). Terreno, água e penhascos
## (malhas enormes) ficam sempre visíveis.
static func set_vis_range(n: Node, big_at: float = 8.0) -> void:
	for gi in n.find_children("*", "GeometryInstance3D", true, false):
		var g := gi as GeometryInstance3D
		if g is MultiMeshInstance3D:
			continue
		var sz: Vector3 = g.get_aabb().size * (g as Node3D).global_transform.basis.get_scale() if g.is_inside_tree() else g.get_aabb().size
		var span := maxf(sz.x, sz.z)
		if span > 40.0:
			continue
		g.visibility_range_end = BIG_VIS_RANGE if span > big_at or sz.y > 6.0 else PROP_VIS_RANGE
		g.visibility_range_end_margin = 6.0
		g.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
static var _moss := Color(0.45, 0.62, 0.34)

## Lona da barraca: a cor do obstáculo clareada (lados) e um tom mais escuro no fundo.
static func tent_cloth(c: Color, back: bool) -> Color:
	return c.darkened(0.18) if back else c.lightened(0.25)

## Público: instancia prop_<kind>.glb no tamanho `size` (toon + contorno), ou null sem o modelo (BossSigView usa).
static func prop_model(kind: String, size: Vector3, ob: Dictionary = {}) -> Node3D:
	return _prop_model(kind, size, ob)

## Instancia assets/models/prop_<kind>.glb ajustado ao tamanho do obstáculo.
## Materiais com nome especial recebem as cores do MapDef: "tint" = cor do obstáculo, "roof" = cor do telhado.
static func _prop_model(kind: String, size: Vector3, ob: Dictionary = {}) -> Node3D:
	var path := "res://assets/models/prop_%s.glb" % kind
	if not _prop_cache.has(kind):
		_prop_cache[kind] = load(path) if ResourceLoader.exists(path) else null
	var scene: PackedScene = _prop_cache[kind]
	if scene == null:
		return null
	var inst: Node3D = scene.instantiate()
	# AABB total para escalar ao tamanho do MapDef
	var aabb := AABB()
	var first := true
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = (mi as MeshInstance3D).get_aabb()
		b = (mi as Node3D).transform * b
		aabb = b if first else aabb.merge(b)
		first = false
		var m := mi as MeshInstance3D
		for i in range(m.get_surface_override_material_count()):
			var base := m.get_active_material(i)
			var col: Color = base.albedo_color if base is BaseMaterial3D else Color(0.8, 0.8, 0.8)
			var mname := base.resource_name if base else ""
			if mname == "tint" and ob.has("color"):
				col = ob["color"]
			elif mname == "p_moss":
				col = _moss
			elif mname == "tint_l" and ob.has("color"):
				col = (ob["color"] as Color).lightened(0.22)
			elif mname == "roof" and ob.has("roof"):
				col = ob["roof"]
			elif kind == "tent" and ob.has("color") and mname in ["p_cloth_w", "p_cloth_r"]:
				col = tent_cloth(ob["color"], mname == "p_cloth_r")     # cada acampamento com a sua lona
			var emission: float = base.emission_energy_multiplier if (base is BaseMaterial3D and base.emission_enabled) else 0.0
			# telhas não levam contorno: o casco invertido desenharia uma borda preta em cada telha
			var outline := kind != "path" and mname != "roof"
			if kind == "fireplace" and mname == "glow":          # chama da lareira: tremula e lambe como a fogueira
				m.set_surface_override_material(i, Materials.fire(Color(1.0, 0.56, 0.2)))
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif FOLIAGE_SWAY.has(kind):                         # planta: balança com o vento do mundo
				var fs: Vector2 = FOLIAGE_SWAY[kind]
				m.set_surface_override_material(i, Materials.foliage(col, outline, minf(emission, 2.0), fs.x, fs.y))
			else:
				m.set_surface_override_material(i, Materials.toon(col, outline, minf(emission, 2.0)))
	if first or aabb.size.x < 0.001 or aabb.size.y < 0.001 or aabb.size.z < 0.001:
		return inst
	var holder := Node3D.new()
	holder.add_child(inst)
	var sz := size
	# props compridos são modelados ao longo de X: obstáculo "fundo" (z > x) gira 90°
	if kind in ["wall", "fence", "ruin", "bench", "stall", "tent", "log", "iwall", "bed", "counter", "shelf", "table", "rug", "fireplace", "door"] and size.z > size.x * 1.2:
		inst.rotation.y = PI * 0.5
		sz = Vector3(size.z, size.y, size.x)
	if kind in ["tree", "pine", "dead_tree", "lamp", "statue"]:
		# escala só pela altura: a copa pode passar da área de colisão (o tronco é o obstáculo)
		inst.scale = Vector3.ONE * (sz.y / aabb.size.y)
		# variação por posição: árvores não ficam todas iguais
		var h := absi(hash(ob.get("pos", Vector3.ZERO)))
		inst.rotation.y = float(h % 360) * PI / 180.0
		inst.scale *= 0.9 + float(h % 21) / 100.0
	elif kind.begins_with("elf_"):
		# arquitetura élfica: proporção do modelo, escala pela altura (copa e raízes passam da colisão, que é o tronco/casa)
		inst.scale = Vector3.ONE * (sz.y / aabb.size.y)
	elif kind in ["rock", "pillar", "well", "fountain", "bush", "stump", "flowers", "reeds"]:
		var u := maxf(sz.x, sz.z) / maxf(aabb.size.x, aabb.size.z)
		inst.scale = Vector3(u, sz.y / aabb.size.y, u)
		if kind in ["rock", "bush", "stump", "flowers", "reeds"]:
			inst.rotation.y = float(absi(hash(ob.get("pos", Vector3.ZERO))) % 360) * PI / 180.0
	else:
		inst.scale = Vector3(sz.x / aabb.size.x, sz.y / aabb.size.y, sz.z / aabb.size.z)
	return holder

static func _obstacle(ob: Dictionary) -> Node3D:
	var kind: String = ob.get("kind", "house")
	var pos: Vector3 = ob["pos"]
	var size: Vector3 = ob.get("size", Vector3.ONE)
	var color: Color = ob.get("color", Color.GRAY)
	var n := Node3D.new()
	n.position = pos
	n.rotation.y = deg_to_rad(float(ob.get("rot", 0.0)))
	var prop := _prop_model(kind, size, ob)
	if prop:
		n.add_child(prop)
		return n
	match kind:
		"house":
			var body := _box(Vector3(size.x, size.y * 0.72, size.z), color)
			body.position.y = size.y * 0.36
			n.add_child(body)
			var roof := _cyl(0.0, maxf(size.x, size.z) * 0.72, size.y * 0.5, ob.get("roof", Color(0.8, 0.42, 0.34)), 4)
			roof.rotation.y = PI * 0.25
			roof.position.y = size.y * 0.72 + size.y * 0.25
			roof.scale = Vector3(size.x / maxf(size.x, size.z), 1.0, size.z / maxf(size.x, size.z)) * 1.02
			n.add_child(roof)
			var door := _box(Vector3(0.9, 1.5, 0.15), Color(0.4, 0.28, 0.18))
			door.position = Vector3(0, 0.75, size.z * 0.5 + 0.05)
			n.add_child(door)
			var win := _box(Vector3(0.7, 0.6, 0.12), Color(0.55, 0.75, 0.9))
			win.position = Vector3(size.x * 0.3, 1.6, size.z * 0.5 + 0.05)
			n.add_child(win)
		"tent":
			var t := _cyl(0.0, size.x * 0.7, size.y, color, 4)
			t.rotation.y = PI * 0.25
			t.position.y = size.y * 0.5
			n.add_child(t)
		"tree":
			var r := size.x * 0.5
			var trunk := _cyl(r * 0.22, r * 0.3, size.y * 0.45, Color(0.45, 0.32, 0.2), 6)
			trunk.position.y = size.y * 0.22
			n.add_child(trunk)
			var crown := _sphere(r * 1.15, color, 7)
			crown.position.y = size.y * 0.72
			crown.scale = Vector3(1.0, 1.15, 1.0)
			n.add_child(crown)
			var crown2 := _sphere(r * 0.8, color.lightened(0.12), 6)
			crown2.position = Vector3(r * 0.4, size.y * 0.9, r * 0.2)
			n.add_child(crown2)
		"rock":
			var rk := _sphere(size.x * 0.55, color, 5)
			rk.position.y = size.y * 0.35
			rk.scale = Vector3(1.0, size.y / size.x, size.z / size.x)
			n.add_child(rk)
		"pillar":
			var p := _cyl(size.x * 0.4, size.x * 0.5, size.y, color, 8)
			p.position.y = size.y * 0.5
			n.add_child(p)
			var cap := _box(Vector3(size.x * 1.1, 0.3, size.x * 1.1), color.lightened(0.1))
			cap.position.y = size.y + 0.15
			n.add_child(cap)
		"wall", "ruin", "fence":
			var w := _box(size, color)
			w.position.y = size.y * 0.5
			n.add_child(w)
			if kind == "wall":
				for i in range(int(size.x / 1.0)):
					var m := _box(Vector3(0.5, 0.5, size.z), color.lightened(0.08))
					m.position = Vector3(-size.x * 0.5 + 0.5 + i * 1.0, size.y + 0.25, 0)
					n.add_child(m)
		"well":
			var base := _cyl(size.x * 0.5, size.x * 0.55, size.y * 0.6, color, 8)
			base.position.y = size.y * 0.3
			n.add_child(base)
			var roof := _cyl(0.0, size.x * 0.7, 0.8, Color(0.6, 0.35, 0.3), 4)
			roof.position.y = size.y * 0.6 + 1.6
			n.add_child(roof)
		"fountain":
			var base := _cyl(size.x * 0.5, size.x * 0.55, 0.6, color, 10)
			base.position.y = 0.3
			n.add_child(base)
			var water := _cyl(size.x * 0.42, size.x * 0.42, 0.1, Color(0.5, 0.75, 0.95), 10)
			water.position.y = 0.62
			water.material_override = Materials.glow(Color(0.5, 0.75, 0.95, 0.9), 0.6)
			n.add_child(water)
			var col := _cyl(0.25, 0.35, 1.6, color, 8)
			col.position.y = 1.2
			n.add_child(col)
			var top := _sphere(0.45, Color(0.5, 0.75, 0.95), 8)
			top.position.y = 2.1
			n.add_child(top)
		"statue":
			var ped := _box(Vector3(size.x, size.y * 0.35, size.z), color)
			ped.position.y = size.y * 0.17
			n.add_child(ped)
			var fig := _sphere(size.x * 0.35, color.lightened(0.15), 6)
			fig.position.y = size.y * 0.7
			fig.scale = Vector3(0.8, 1.6, 0.8)
			n.add_child(fig)
		"lamp":
			var post := _cyl(0.06, 0.09, size.y, color, 6)
			post.position.y = size.y * 0.5
			n.add_child(post)
			var light := _sphere(0.22, Color(1, 0.85, 0.5), 6)
			light.position.y = size.y
			light.material_override = Materials.glow(Color(1, 0.85, 0.5), 2.0)
			n.add_child(light)
			var ol := OmniLight3D.new()
			ol.position.y = size.y
			ol.light_color = Color(1, 0.85, 0.5)
			ol.light_energy = 1.2
			ol.omni_range = 6.0
			n.add_child(ol)
		"stall", "crate", "bench":
			var b := _box(size, color)
			b.position.y = size.y * 0.5
			n.add_child(b)
			if kind == "stall":
				var canopy := _box(Vector3(size.x * 1.3, 0.12, size.z * 1.4), Color(0.85, 0.3, 0.3))
				canopy.position.y = size.y + 1.1
				n.add_child(canopy)
				for sx in [-1.0, 1.0]:
					var pole := _cyl(0.05, 0.05, size.y + 1.1, Color(0.4, 0.3, 0.2), 4)
					pole.position = Vector3(sx * size.x * 0.6, (size.y + 1.1) * 0.5, size.z * 0.6)
					n.add_child(pole)
		_:
			var b := _box(size, color)
			b.position.y = size.y * 0.5
			n.add_child(b)
	return n

static func _decor(d: Dictionary) -> Node3D:
	var kind: String = d.get("kind", "grass")
	var pos: Vector3 = d["pos"]
	var size: Vector3 = d.get("size", Vector3.ONE)
	var color: Color = d.get("color", Color.GREEN)
	var n := Node3D.new()
	n.position = pos
	match kind:
		"path":
			# caminho de terra batida com o mesmo shader pintado do chão (sem bordas de caixa)
			var mi := MeshInstance3D.new()
			var pm := PlaneMesh.new()
			pm.size = Vector2(size.x + 0.6, size.z + 0.6)
			mi.mesh = pm
			mi.position.y = 0.012
			mi.material_override = _ground_material(color.lightened(0.04), color.darkened(0.12), color.darkened(0.25), 0.25, 3.0,
				1.0, 0.42, color.lightened(0.1))   # rua de paralelepípedos
			n.add_child(mi)
		"grass", "flower":
			return null   # grama/flores agora vêm do MultiMesh (_grass)
		_:
			return null
	return n

static func _portal(p: Dictionary, def: MapDef = null) -> Node3D:
	if p.get("door", false):
		return _door_marker(p, def)
	var n := Node3D.new()
	n.name = "Portal_" + p["id"]
	n.position = p["pos"]
	var r: float = p.get("radius", 1.8)
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = r - 0.25
	tm.outer_radius = r
	tm.rings = 24
	tm.ring_segments = 6
	ring.mesh = tm
	ring.position.y = 0.08
	ring.material_override = Materials.glow(Color(0.5, 0.8, 1.0), 2.0)
	n.add_child(ring)
	var disc := _cyl(r - 0.3, r - 0.3, 0.05, Color(0.5, 0.8, 1.0), 16)
	disc.position.y = 0.04
	disc.material_override = Materials.glow(Color(0.5, 0.8, 1.0, 0.35), 0.8)
	n.add_child(disc)
	var arch := MeshInstance3D.new()
	var am := TorusMesh.new()
	am.inner_radius = r * 0.8
	am.outer_radius = r * 0.95
	arch.mesh = am
	arch.rotation.x = PI * 0.5
	arch.position.y = r * 0.9
	arch.material_override = Materials.toon(Color(0.85, 0.8, 0.68))
	n.add_child(arch)
	var label := Label3D.new()
	label.text = p.get("label", "")
	label.position.y = r * 1.9 + 0.3
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 48
	label.pixel_size = 0.012
	label.outline_size = 12
	label.modulate = Color(0.8, 0.95, 1.0)
	n.add_child(label)
	var light := OmniLight3D.new()
	light.light_color = Color(0.5, 0.8, 1.0)
	light.light_energy = 2.0
	light.omni_range = 7.0
	light.position.y = 1.0
	n.add_child(light)
	return n
