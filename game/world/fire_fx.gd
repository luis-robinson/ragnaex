class_name FireFx
extends Node3D
## Vida das fogueiras do mapa (só apresentação): luz que tremula, faíscas que sobem e fumaça levada pelo vento.
## Os pontos vêm do `MapBuilder` (chamas do GLB da zona agrupadas por proximidade + lareiras).
## Ponto = {"pos": base (mundo), "top": y do topo da chama, "w": largura, "src": malha que some na conquista ou null,
## "kind": "fire" (fumaça) | "spirit" (espírito/alma: faíscas na cor, sem fumaça) | "candle" (só luz pequena),
## "color" (cor da chama; luz e faíscas puxam dela), "energy"/"range" opcionais}. Luz e partículas somem de longe; a chama em si é o shader `Materials.fire`.

const LIGHT_COLOR := Color(1.0, 0.56, 0.24)
const LIGHT_ENERGY := 1.3            # fogueira média (lareira de casa passa "energy")
const LIGHT_RANGE_BASE := 4.0        # + largura × LIGHT_RANGE_PER_W
const LIGHT_RANGE_PER_W := 2.0
const LIGHT_SIZE_MAX := 1.2          # teto do ganho por altura da chama (a fogueira grande de Kharzun estourava a base de pedra)
const LIGHT_LIFT := 0.25             # m acima do topo da chama
const LIGHT_LIFT_PER_W := 0.35       # + por metro de largura
const LIGHT_FADE_BEGIN := 34.0       # m da câmera em que a luz começa a sumir
const LIGHT_FADE_LEN := 10.0
const FLICKER := 0.22                # ± na energia da luz
const PARTICLE_RANGE := 46.0         # m: faíscas/fumaça param de desenhar além disto
const SMOKE_MIN_H := 0.3             # chama mais baixa que isto (brasa no chão) não solta fumaça
const MAX_FIRES := 48                # teto por mapa (luzes + emissores)
const VIS_CHECK_S := 0.4             # a cada quanto confere se a malha da chama sumiu (conquista)
const SMOKE_DRIFT := 0.35            # quanto o vento empurra a fumaça (m/s² com vento 1)
const CANDLE_ENERGY := 0.6           # vela: luz pequena e curta
const CANDLE_RANGE := 2.6
const SPIRIT_LIGHT_MIX := 0.75       # luz da chama colorida: quanto da cor dela (o resto é branco, para não sujar o chão)

var _fires: Array = []               # {light, nodes, src, phase, energy}
var _vis_t := 0.0
var _t := 0.0

static func create(points: Array) -> FireFx:
	var fx := FireFx.new()
	fx.name = "FireFx"
	var spark_mat := _spark_material()
	var smoke_mat := _smoke_material()
	var order := points.duplicate()
	order.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _weight(a) > _weight(b))     # teto: as maiores primeiro
	for p in order.slice(0, MAX_FIRES):
		fx._add_fire(p, spark_mat, smoke_mat)
	return fx

## Peso no teto de fogueiras por mapa: tamanho da chama; vela pesa pouco (cidade cheia de velas não apaga as fogueiras).
static func _weight(p: Dictionary) -> float:
	var h: float = float(p["top"]) - (p["pos"] as Vector3).y
	return float(p["w"]) * maxf(h, 0.05) * (0.1 if p.get("kind", "fire") == "candle" else 1.0)

func _add_fire(p: Dictionary, spark_mat: Material, smoke_mat: Material) -> void:
	var pos: Vector3 = p["pos"]
	var top: float = p["top"]
	var w: float = p["w"]
	var h := maxf(0.05, top - pos.y)
	var kind: String = p.get("kind", "fire")
	var col: Color = p.get("color", LIGHT_COLOR)
	var light := OmniLight3D.new()
	light.light_color = LIGHT_COLOR if kind == "fire" else Color.WHITE.lerp(col, SPIRIT_LIGHT_MIX)
	var energy: float = p.get("energy", CANDLE_ENERGY if kind == "candle" else LIGHT_ENERGY * clampf(0.6 + h, 0.6, LIGHT_SIZE_MAX))
	light.light_energy = energy
	light.omni_range = p.get("range", CANDLE_RANGE if kind == "candle" else LIGHT_RANGE_BASE + w * LIGHT_RANGE_PER_W)
	light.shadow_enabled = false
	light.distance_fade_enabled = true
	light.distance_fade_begin = LIGHT_FADE_BEGIN
	light.distance_fade_length = LIGHT_FADE_LEN
	light.position = Vector3(pos.x, top + LIGHT_LIFT + w * LIGHT_LIFT_PER_W, pos.z)     # fogueira grande: luz mais alta (não estoura a pedra da base)
	add_child(light)
	var nodes: Array = [light]
	if kind != "candle":
		var hot := LIGHT_COLOR if kind == "fire" else col
		var sparks := _emitter(spark_mat, _spark_process(w, hot), 10 if h > 0.2 else 5, 1.3, Vector3(pos.x, pos.y + h * 0.6, pos.z))
		add_child(sparks)
		nodes.append(sparks)
	if kind == "fire" and h >= SMOKE_MIN_H:
		var smoke := _emitter(smoke_mat, _smoke_process(w), 6, 3.2, Vector3(pos.x, top + 0.2, pos.z))
		add_child(smoke)
		nodes.append(smoke)
	var seed := absi(hash(Vector2i(int(pos.x * 10.0), int(pos.z * 10.0))))
	_fires.append({"light": light, "nodes": nodes, "src": p.get("src"), "phase": float(seed % 997) * 0.37, "energy": energy})

func _process(delta: float) -> void:
	_t += delta
	for f in _fires:
		var l: OmniLight3D = f["light"]
		if not l.visible:
			continue
		var ph: float = f["phase"]
		# senos de frequências quebradas + um "estalo" raro: tremor sem padrão visível
		var n := 0.5 * sin(_t * 9.1 + ph) + 0.3 * sin(_t * 15.7 + ph * 1.9) + 0.2 * sin(_t * 23.3 + ph * 0.7)
		var pop := pow(maxf(0.0, sin(_t * 1.3 + ph * 2.3)), 12.0) * 0.6
		l.light_energy = float(f["energy"]) * (1.0 + FLICKER * n + pop * FLICKER)
	_vis_t -= delta
	if _vis_t <= 0.0:
		_vis_t = VIS_CHECK_S
		for f in _fires:
			var src: Variant = f["src"]
			if src == null or not is_instance_valid(src):
				continue
			var on := (src as Node3D).is_visible_in_tree()
			for n in f["nodes"]:
				(n as Node3D).visible = on

static func _emitter(mat: Material, process: ParticleProcessMaterial, amount: int, life: float, at: Vector3) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = amount
	p.lifetime = life
	p.preprocess = life
	p.randomness = 0.5
	p.process_material = process
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.material = mat
	p.draw_pass_1 = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_range_end = PARTICLE_RANGE
	p.visibility_aabb = AABB(Vector3(-2, -0.5, -2), Vector3(4, 5, 4))
	p.position = at
	return p

static func _wind_push() -> Vector3:
	return Vector3(Wind.dir.x, 0.0, Wind.dir.y) * Wind.strength * SMOKE_DRIFT

static func _spark_process(w: float, hot: Color = LIGHT_COLOR) -> ParticleProcessMaterial:
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = clampf(w * 0.25, 0.1, 0.5)
	m.direction = Vector3.UP
	m.spread = 18.0
	m.initial_velocity_min = 1.0
	m.initial_velocity_max = 2.2
	m.gravity = Vector3(0, 0.4, 0) + _wind_push() * 2.0
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.6
	m.turbulence_noise_scale = 1.5
	m.scale_min = 0.035
	m.scale_max = 0.07
	var fade := Curve.new()
	fade.add_point(Vector2(0.0, 1.0))
	fade.add_point(Vector2(1.0, 0.0))
	var ct := CurveTexture.new()
	ct.curve = fade
	m.scale_curve = ct
	var g := Gradient.new()
	var spark_hi := hot.lightened(0.5)
	var spark_lo := hot.darkened(0.3)
	g.set_color(0, Color(spark_hi.r, spark_hi.g, spark_hi.b, 1.0))
	g.set_color(1, Color(spark_lo.r, spark_lo.g, spark_lo.b, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	m.color_ramp = gt
	return m

static func _smoke_process(w: float) -> ParticleProcessMaterial:
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = clampf(w * 0.2, 0.1, 0.4)
	m.direction = Vector3.UP
	m.spread = 10.0
	m.initial_velocity_min = 0.5
	m.initial_velocity_max = 0.8
	m.gravity = Vector3(0, 0.1, 0) + _wind_push()
	m.damping_min = 0.1
	m.damping_max = 0.2
	m.angle_min = -180.0
	m.angle_max = 180.0
	m.scale_min = 0.35
	m.scale_max = 0.55
	var grow := Curve.new()
	grow.add_point(Vector2(0.0, 0.5))
	grow.add_point(Vector2(1.0, 1.6))
	var ct := CurveTexture.new()
	ct.curve = grow
	m.scale_curve = ct
	var g := Gradient.new()
	g.set_color(0, Color(0.42, 0.4, 0.38, 0.0))
	g.add_point(0.15, Color(0.36, 0.34, 0.33, 0.45))
	g.set_color(g.get_point_count() - 1, Color(0.55, 0.53, 0.52, 0.0))
	var gt := GradientTexture1D.new()
	gt.gradient = g
	m.color_ramp = gt
	return m

## Faísca: ponto chapado que brilha (soma de luz), virado para a câmera.
static func _spark_material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.albedo_texture = _disc_texture()
	m.billboard_keep_scale = true
	m.albedo_color = Color(2.0, 1.6, 1.0)
	return m

## Fumaça: disco macio cinza, alfa baixo.
static func _smoke_material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.albedo_texture = _disc_texture()
	m.disable_receive_shadows = true
	return m

static var _disc: GradientTexture2D = null
static func _disc_texture() -> GradientTexture2D:
	if _disc == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		_disc = GradientTexture2D.new()
		_disc.gradient = g
		_disc.fill = GradientTexture2D.FILL_RADIAL
		_disc.fill_from = Vector2(0.5, 0.5)
		_disc.fill_to = Vector2(0.5, 0.0)
		_disc.width = 32
		_disc.height = 32
	return _disc
