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
## Aviso de golpe do chão vivo (GDD §4.3: as VEIAS acendem na cor de dano, não o chão inteiro): até WARN_MAX golpes
## pendentes (`creep_all` do Pulso do Coração, `half` + `on_creep` da Maré Viva) vão ao shader como uniforms
## (`warn_zone` = cx, cz, raio (0 = sem limite), metade 0 todo/1 N/2 S/3 E/4 W; `warn_t` = carga 0..1). Sem nó, sem textura.
const WARN_MAX := 4
const HALF_CODE := {"N": 1, "S": 2, "E": 3, "W": 4}
## Rollover do TIME dos shaders (rendering/limits/time/time_rollover_secs, padrão 3600): beat() segue o mesmo relógio.
const TIME_ROLLOVER_S := 3600.0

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
var warn_count := 0                         # golpes avisados no shader agora (testes/medida)
var warn_zones := PackedVector4Array()      # reusados: WARN_MAX entradas, só a contagem muda
var warn_ts := PackedFloat32Array()
var _warn_sent := 0                         # contagem que o shader tem (0 e 0 = nada a escrever)

## Mapa com plano de biomassa na tela (BossSigView: com ele o aviso do chão vivo é das veias; sem ele, os quadrados).
static var shown_map := ""

## Batida das veias no ponto `p` (0..1), a mesma conta do shader (fase anda pelo mundo): o Nó da Colmeia pulsa com o chão.
static func beat(p: Vector3, t: float = -1.0) -> float:
	if t < 0.0:
		t = fmod(Time.get_ticks_msec() * 0.001, TIME_ROLLOVER_S)
	var b := 0.5 + 0.5 * sin(t * TAU / PULSE_PERIOD_S - (p.x * 0.045 + p.z * 0.03))
	return b * b

## Golpes de chão vivo pendentes em `hazards` -> `zones`/`ts` (já com WARN_MAX entradas); devolve quantos. Puro (testes).
static func warn_zones_of(hazards: Array, now: float, zones: PackedVector4Array, ts: PackedFloat32Array) -> int:
	var n := 0
	for h in hazards:
		if n >= WARN_MAX:
			break
		if h.get("landed", false):
			continue
		var shape := str(h.get("shape", ""))
		var half := 0
		if h.get("invert", false):                 # Mel que Queima (R2): ilhas de visual "amber" = a arena inteira acende nas veias (1 por grupo)
			if int(h.get("group", -1)) != int(h.get("id", -2)) or str(BossSigView.ISLAND_LOOKS.get(str(h.get("skill", "")), "")) != "amber":
				continue
			var c: Vector3 = h.get("center", h["pos"])
			var at0 := float(h["at"])
			zones[n] = Vector4(c.x, c.z, float(h.get("range", 0.0)), 0.0)
			ts[n] = clampf(1.0 - (at0 - now) / maxf(0.2, at0 - float(h.get("t0", at0 - 1.5))), 0.01, 1.0)
			n += 1
			continue
		if shape == "half":
			if not h.get("on_creep", false):
				continue
			half = int(HALF_CODE.get(str(h.get("half", "")), 0))
		elif shape != "creep_all":
			continue
		var at := float(h["at"])
		var total := maxf(0.2, at - float(h.get("t0", at - 1.5)))
		var p: Vector3 = h["pos"]
		zones[n] = Vector4(p.x, p.z, float(h.get("radius", 0.0)), float(half))
		ts[n] = clampf(1.0 - (at - now) / total, 0.01, 1.0)
		n += 1
	for i in range(n, WARN_MAX):
		ts[i] = 0.0
	return n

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
	warn_zones.resize(WARN_MAX)
	warn_ts.resize(WARN_MAX)
	material.set_shader_parameter("warn_n", 0)
	material.set_shader_parameter("warn_zone", warn_zones)
	material.set_shader_parameter("warn_t", warn_ts)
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

func _enter_tree() -> void:
	shown_map = map_id

func _exit_tree() -> void:
	if shown_map == map_id:
		shown_map = ""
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
	var m: Dictionary = Sim.maps.get(map_id, {})
	update_warn(m.get("hazards", []) if not m.is_empty() else [], Sim.time)

## Relê os golpes de chão vivo pendentes e escreve no shader (nada escrito com 0 antes e 0 agora).
func update_warn(hazards: Array, now: float) -> void:
	warn_count = warn_zones_of(hazards, now, warn_zones, warn_ts) if not hazards.is_empty() else 0
	if warn_count == 0 and _warn_sent == 0:
		return
	_warn_sent = warn_count
	material.set_shader_parameter("warn_n", warn_count)
	if warn_count > 0:
		material.set_shader_parameter("warn_zone", warn_zones)
		material.set_shader_parameter("warn_t", warn_ts)

## Alto contraste / daltônico: tracejado frio na beira (padrão, não só cor).
func _apply_dash() -> void:
	_dash = AccessSettings.contrast
	material.set_shader_parameter("dash_on", 1.0 if _dash >= AccessSettings.Contrast.HIGH else 0.0)
	material.set_shader_parameter("dash_color", AccessSettings.tele_color(AccessSettings.Mech.SAFE, DASH_COLD))
	var dc := AccessSettings.tele_color(AccessSettings.Mech.DAMAGE, FxManager.DANGER)
	material.set_shader_parameter("warn_color", Color(dc.r, dc.g, dc.b, 1.0))
	material.set_shader_parameter("warn_hatch", 1.0 if AccessSettings.patterns_on() else 0.0)
