class_name CreepView
extends Node3D
## Biomassa do enxame no chão (GDD ato4-enxame-50-55 §7.4; só apresentação, só lê a grade do CreepSystem).
## Um plano por mapa com o shader creep_ground.gdshader: duas texturas R8 de w × h (1 texel por casa; > 0 = biomassa
## efetiva = force 1, ou force 0 e cover > 0; sem arena forçada é o `cover` cru), `creep_prev` (o que se via) e `creep_now` (a grade nova), e `blend` 0 -> 1 em
## BLEND_S: a frente cresce/recua suave. Atualiza só no Events.creep_changed do mapa (sai no sync, a sim está parada) e só
## se algum byte mudou. 1 draw call, sem sombra, sem nó por casa. A grama do mapa murcha em cima (grass.gdshader, creep_on).
## Cores do próprio chão puxadas para oliva escuro (look_colors); nunca as da gramática de perigo (FxManager.DANGER*).

const SHADER_PATH := "res://shaders/creep_ground.gdshader"
## m: altura mínima do plano. O MapsCatalog.creep_plane_y dá 6,6 mm nos campos (zonas.md), mas lá a estrada (12 mm) e os
## largos (14 mm) ficam por cima e "o enxame come a estrada" (GDD §7.1.2) não aparecia: o plano sobe para logo acima deles.
## Masmorras (26,6 mm) ficam como estão.
const OVER_ROAD_Y := 0.0155
## s por batida das veias (shader `pulse_period`). Período único do "coração" do enxame: o som `node_heartbeat` (Sfx) deve ler
## daqui na fusão do WP12 (mesmo relógio: TIME do shader = tempo do motor).
const PULSE_PERIOD_S := 1.6
const BLEND_S := 1.6                       # s da troca antes -> agora (menor que Balance.CREEP_TICK_S: nunca acumula)
const OLIVE := Color(0.29, 0.31, 0.17)     # para onde o chão é puxado (oliva escuro)
const BONE := Color(0.74, 0.74, 0.6)       # crosta da beira e pústulas (osso-esverdeado do enxame)
const OCHRE := Color(0.6, 0.5, 0.28)       # âmbar fosco e escuro das veias (puxado para oliva em look_colors)
const OLIVE_PULL := 0.6
const VEIN_PULL := 0.4
const DASH_COLD := Color(0.72, 0.86, 1.0)  # tracejado do alto contraste (frio = "cuidado com o chão", não golpe)

var map_id := ""
var cells := 0                             # w × h
var image: Image                           # grade de agora (CPU; os testes leem): byte > 0 = biomassa
var updates := 0                           # quantas vezes a textura subiu (testes/medida)
var blend := 1.0
var mesh_instance: MeshInstance3D
var material: ShaderMaterial
var _prev_img: Image
var _now_tex: ImageTexture
var _prev_tex: ImageTexture
var _now := PackedByteArray()
var _prev := PackedByteArray()
var _next := PackedByteArray()                # grade nova (reusada; só vira _now se mudou)
var _grass: ShaderMaterial = null
var _dash := -1

## Plano da biomassa do mapa `id` (grade = Sim.creep_grid(id); {} = mapa sem biomassa, devolve null). `map_root` = nó do
## MapBuilder (acha a grama para murchar). Tudo montado aqui, fora da árvore: os testes inspecionam sem tela.
static func create(id: String, grid: Dictionary, map_root: Node = null) -> CreepView:
	if grid.is_empty():
		return null
	var v := CreepView.new()
	v.name = "CreepView"
	v.map_id = id
	v._build(grid, GameData.maps.get(id))
	if map_root != null:
		v._hook_grass(map_root)
	return v

## (base, escura, osso, veia) a partir da cor do chão do mapa: tons do próprio chão puxados para oliva escuro (§4.4/§7.4).
static func look_colors(ground: Color) -> Array[Color]:
	var g := (ground.r + ground.g + ground.b) / 3.0
	var grey := Color(g, g, g)
	var floor_c := ground.lerp(grey, 0.2)                    # como act2_dress.floor_tone_colors: puxado para o cinza
	var base := floor_c.lerp(OLIVE, OLIVE_PULL).darkened(0.08)
	var dark := base.darkened(0.28)
	var bone := floor_c.lerp(BONE, 0.55)
	var vein := base.lerp(OCHRE, VEIN_PULL)
	return [base, dark, bone, vein]

static var _plane_y := {}                  # mapa -> altura (o JSON da zona é lido uma vez)

## Altura do plano no mapa (m). Mapa sem JSON de zona (laboratório dos testes): OVER_ROAD_Y.
static func plane_y(id: String) -> float:
	if not _plane_y.has(id):
		var y := OVER_ROAD_Y
		if FileAccess.file_exists(MapsCatalog.ZONE_PATH % id):
			y = maxf(MapsCatalog.creep_plane_y(id), OVER_ROAD_Y)
		_plane_y[id] = y
	return _plane_y[id]

## Casa `i` tem biomassa efetiva (a mesma regra de CreepSystem.creep_on).
static func effective(grid: Dictionary, i: int) -> bool:
	var f: int = (grid["force"] as PackedByteArray)[i]
	if f != 0:
		return f == CreepSystem.FORCE_ON
	return (grid["cover"] as PackedByteArray)[i] > 0

func _build(grid: Dictionary, def: MapDef) -> void:
	var w: int = grid["w"]
	var h: int = grid["h"]
	var cell: float = grid["cell"]
	cells = w * h
	_now.resize(cells)
	_prev.resize(cells)
	_next.resize(cells)
	_fill(grid, _now)
	_prev = _now.duplicate()
	image = Image.create_from_data(w, h, false, Image.FORMAT_R8, _now)
	_prev_img = Image.create_from_data(w, h, false, Image.FORMAT_R8, _prev)
	_now_tex = ImageTexture.create_from_image(image)
	_prev_tex = ImageTexture.create_from_image(_prev_img)
	var size := Vector2(w * cell, h * cell)
	var origin := Vector2(float(grid["ox"]), float(grid["oz"]))
	material = ShaderMaterial.new()
	material.shader = load(SHADER_PATH)
	material.set_shader_parameter("creep_prev", _prev_tex)
	material.set_shader_parameter("creep_now", _now_tex)
	material.set_shader_parameter("blend", 1.0)
	material.set_shader_parameter("grid_origin", origin)
	material.set_shader_parameter("grid_size", size)
	var cols := look_colors(def.ground_color if def != null else Color(0.55, 0.55, 0.4))
	material.set_shader_parameter("color_base", cols[0])
	material.set_shader_parameter("color_dark", cols[1])
	material.set_shader_parameter("color_bone", cols[2])
	material.set_shader_parameter("color_vein", cols[3])
	material.set_shader_parameter("pulse_period", PULSE_PERIOD_S)
	mesh_instance = MeshInstance3D.new()
	mesh_instance.name = "CreepPlane"
	var pm := PlaneMesh.new()
	pm.size = size
	mesh_instance.mesh = pm
	mesh_instance.material_override = material
	mesh_instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh_instance.position = Vector3(origin.x + size.x * 0.5, plane_y(map_id), origin.y + size.y * 0.5)
	add_child(mesh_instance)

## Liga a grama do mapa (MapBuilder._grass: nó "Grass", MultiMesh com o grass.gdshader) às mesmas texturas.
func _hook_grass(map_root: Node) -> void:
	var g := map_root.get_node_or_null("Grass")
	if g == null:
		return
	for c in g.get_children():
		var mmi := c as MultiMeshInstance3D
		if mmi == null or not (mmi.material_override is ShaderMaterial):
			continue
		var sm := mmi.material_override as ShaderMaterial
		if sm.shader == null or not sm.shader.resource_path.ends_with("grass.gdshader"):
			continue
		_grass = sm
		var org: Vector2 = material.get_shader_parameter("grid_origin")
		var sz: Vector2 = material.get_shader_parameter("grid_size")
		sm.set_shader_parameter("creep_on", 1.0)
		sm.set_shader_parameter("creep_prev", _prev_tex)
		sm.set_shader_parameter("creep_now", _now_tex)
		sm.set_shader_parameter("creep_blend", 1.0)
		sm.set_shader_parameter("creep_rect", Vector4(org.x, org.y, sz.x, sz.y))
		return

func _ready() -> void:
	Events.creep_changed.connect(_on_creep_changed)
	_apply_dash()

func _exit_tree() -> void:
	if _grass != null:
		_grass.set_shader_parameter("creep_on", 0.0)

func _on_creep_changed(id: String) -> void:
	if id == map_id:
		refresh(Sim.creep_grid(map_id))

## Relê a grade. Nada mudou = nada sobe. Sem arena forçada (o normal) a textura é o próprio `cover` (cópia nativa; o
## shader conta "> 0" antes de interpolar), sem laço em GDScript; com `force` em alguma casa (arena de chefe) uma passada
## monta 0/255. Mudou no meio de uma troca: o "antes" é o lado que mais aparece (blend >= 0,5 = o de agora).
func refresh(grid: Dictionary) -> bool:
	if grid.is_empty() or int(grid["w"]) * int(grid["h"]) != cells:
		return false
	_fill(grid, _next)
	if _next == _now:
		return false
	if blend >= 0.5:
		_prev = _now
	_now = _next.duplicate()
	_prev_img.set_data(image.get_width(), image.get_height(), false, Image.FORMAT_R8, _prev)
	image.set_data(image.get_width(), image.get_height(), false, Image.FORMAT_R8, _now)
	_prev_tex.update(_prev_img)
	_now_tex.update(image)
	updates += 1
	_set_blend(0.0)
	return true

## Grade -> bytes da textura (> 0 = biomassa efetiva).
func _fill(grid: Dictionary, out: PackedByteArray) -> void:
	var cover: PackedByteArray = grid["cover"]
	var force: PackedByteArray = grid["force"]
	if force.count(0) == cells:
		out.clear()
		out.append_array(cover)
		return
	for i in cells:
		var f := force[i]
		out[i] = 255 if f == CreepSystem.FORCE_ON or (f == 0 and cover[i] > 0) else 0

func _set_blend(b: float) -> void:
	blend = b
	material.set_shader_parameter("blend", b)
	if _grass != null:
		_grass.set_shader_parameter("creep_blend", b)

func _process(delta: float) -> void:
	if AccessSettings.contrast != _dash:
		_apply_dash()
	if blend < 1.0:
		_set_blend(minf(1.0, blend + delta / BLEND_S))

## Alto contraste / daltônico: tracejado frio na beira (padrão, não só cor).
func _apply_dash() -> void:
	_dash = AccessSettings.contrast
	material.set_shader_parameter("dash_on", 1.0 if _dash >= AccessSettings.Contrast.HIGH else 0.0)
	material.set_shader_parameter("dash_color", AccessSettings.tele_color(AccessSettings.Mech.SAFE, DASH_COLD))
