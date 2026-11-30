class_name Materials
extends RefCounted
## Fábrica de materiais toon (com outline) — cache por cor.

static var _toon_shader: Shader = null
static var _outline_shader: Shader = null
static var _cache: Dictionary = {}

static func toon(color: Color, outline: bool = true, emission: float = 0.0) -> ShaderMaterial:
	var key := "%s_%s_%.2f" % [color.to_html(), outline, emission]
	if _cache.has(key):
		return _cache[key]
	if _toon_shader == null:
		_toon_shader = load("res://shaders/toon.gdshader")
		_outline_shader = load("res://shaders/outline.gdshader")
	var m := ShaderMaterial.new()
	m.shader = _toon_shader
	m.set_shader_parameter("albedo", color)
	m.set_shader_parameter("emission_amount", emission)
	if outline:
		var o := ShaderMaterial.new()
		o.shader = _outline_shader
		o.set_shader_parameter("width", 0.03)
		m.next_pass = o
	_cache[key] = m
	return m

## Toon de planta que balança com o vento do mundo (`shaders/wind.gdshaderinc`): `sway` = metros que o topo anda
## com vento 1, `height` = altura (m, mundo; chão em y = 0) em que dobra inteira. O contorno recebe o mesmo vento.
## Ex.: `Materials.foliage(Color(0.3, 0.6, 0.3), true, 0.0, 0.14, 4.0)` (copa de árvore).
static func foliage(color: Color, outline: bool, emission: float, sway: float, height: float) -> ShaderMaterial:
	var key := "fol_%s_%s_%.2f_%.3f_%.2f" % [color.to_html(), outline, emission, sway, height]
	if _cache.has(key):
		return _cache[key]
	var m: ShaderMaterial = toon(color, outline, emission).duplicate()
	m.set_shader_parameter("sway", sway)
	m.set_shader_parameter("sway_height", height)
	if outline:
		var o: ShaderMaterial = m.next_pass.duplicate()
		o.set_shader_parameter("sway", sway)
		o.set_shader_parameter("sway_height", height)
		m.next_pass = o
	_cache[key] = m
	return m

static func toon_shader() -> Shader:
	if _toon_shader == null:
		toon(Color.WHITE)
	return _toon_shader

## Material próprio (não cacheado) para entidades que precisam de hit-flash individual.
static func toon_unique(color: Color, outline_width: float = 0.025) -> ShaderMaterial:
	var base := toon(color, true)
	var m: ShaderMaterial = base.duplicate()
	var o: ShaderMaterial = base.next_pass.duplicate()
	o.set_shader_parameter("width", outline_width)
	m.next_pass = o
	return m

static func flat(color: Color, transparent: bool = false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if transparent:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m

## Chama (fogueira, braseiro, lava do mapa): miolo amarelo virado para a câmera, borda na cor dada, tremula e passa do limiar do brilho.
## Ex.: `mi.set_surface_override_material(i, Materials.fire(Color(1.0, 0.56, 0.2)))`.
## `core` = cor do miolo (padrão amarelo-palha da brasa; chama de espírito/alma usa a própria cor clareada).
static func fire(color: Color, energy: float = 1.3, core: Color = FIRE_CORE) -> ShaderMaterial:
	var key := "fire_%s_%.2f_%s" % [color.to_html(), energy, core.to_html()]
	if _cache.has(key):
		return _cache[key]
	if _fire_shader == null:
		_fire_shader = Shader.new()
		_fire_shader.code = FIRE_SHADER
	var m := ShaderMaterial.new()
	m.shader = _fire_shader
	m.set_shader_parameter("base_color", color)
	m.set_shader_parameter("energy", energy)
	m.set_shader_parameter("core_color", core)
	_cache[key] = m
	return m

const FIRE_CORE := Color(1.0, 0.9, 0.5)
static var _fire_shader: Shader = null
const FIRE_SHADER := """shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec4 base_color : source_color = vec4(1.0, 0.56, 0.2, 1.0);
uniform float energy = 1.3;
uniform vec4 core_color : source_color = vec4(1.0, 0.9, 0.5, 1.0);
varying float seed;
varying float up;
varying vec2 wxz;
#include "res://shaders/wind.gdshaderinc"
void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	seed = dot(floor(wp.xz * 0.6), vec2(12.9898, 78.233));
	wxz = wp.xz;
	// quanto a face aponta para cima no mundo (chao de lava = 1)
	up = abs(normalize(mat3(MODEL_MATRIX) * NORMAL).y);
	// lingua de fogo: a base fica, a ponta lambe dos lados, respira para cima e deita com o vento.
	// h = altura acima da origem da peca (fogueira nasce no chao); fase continua no mundo (sem rasgar a malha)
	float lick_on = 1.0 - smoothstep(0.75, 0.95, up);
	float h = clamp(wp.y - MODEL_MATRIX[3].y, 0.0, 1.5);
	float ph = dot(wp.xz, vec2(0.7, 0.5));
	vec3 off = vec3(sin(TIME * 6.3 + wp.y * 4.0 + ph), 0.0, cos(TIME * 5.1 + wp.y * 3.3 + ph * 1.3)) * 0.07 * h;
	off.y = h * h * 0.16 * (sin(TIME * 7.7 + ph) * 0.5 + 0.5 + 0.4 * sin(TIME * 13.3 + ph * 2.1));
	off.xz += wind_dir * wind_strength * 0.1 * h * h;
	VERTEX += inverse(mat3(MODEL_MATRIX)) * (off * lick_on);
}
void fragment() {
	float core = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.5);
	// superficie plana: sem o miolo amarelo palido (some de cor de areia), fica laranja saturado
	float k = 1.0 - smoothstep(0.75, 0.95, up);
	core *= k;
	float flick = 0.82 + 0.1 * sin(TIME * 7.3 + seed) + 0.08 * sin(TIME * 13.1 + seed * 1.7);
	// correnteza lenta de brilho no chao de lava
	float flow = 1.0 + (1.0 - k) * 0.22 * sin(wxz.x * 0.7 + TIME * 1.1) * sin(wxz.y * 0.7 - TIME * 0.8);
	vec3 col = mix(base_color.rgb, core_color.rgb, core * 0.85);
	ALBEDO = col * flow;
	EMISSION = col * energy * flick * mix(0.3, 1.0, k);
}
"""

## Brilho vivo das peças `glow_*` do GLB da zona. `style`:
## "breathe" (padrão: cristal, runa, seiva sobem e descem devagar), "flicker" (lanterna de papel: vela tremendo lá dentro e o
## corpo balançando no cordão com o vento), "veil" (o Véu: ondula como pano e cintila), "heart" (o Coração: bate "tum-tum",
## todo junto), "sac" (bolsa âmbar da Colmeia: incha e murcha devagar, cada uma no seu ritmo), "maw" (boca do ninho/coração:
## pulsa fundo e devagar). Ex.: `Materials.glow_pulse(Color(1.0, 0.84, 0.55), 1.5, "flicker")`.
const GLOW_STYLES := {"breathe": 0, "flicker": 1, "veil": 2, "heart": 3, "sac": 4, "maw": 5}
static func glow_pulse(color: Color, energy: float = 1.5, style: String = "breathe") -> ShaderMaterial:
	var key := "pulse_%s_%.2f_%s" % [color.to_html(), energy, style]
	if _cache.has(key):
		return _cache[key]
	if _pulse_shader == null:
		_pulse_shader = Shader.new()
		_pulse_shader.code = PULSE_SHADER
	var m := ShaderMaterial.new()
	m.shader = _pulse_shader
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("energy", energy)
	m.set_shader_parameter("style", int(GLOW_STYLES.get(style, 0)))
	_cache[key] = m
	return m

## Estilo de brilho pelo nome do material do GLB (`glow_lanterna_*` = lanterna, `glow_veu*` = Véu, `glow_coracao` = Coração).
static func glow_style_of(mname: String) -> String:
	if mname.begins_with("glow_lanterna"):
		return "flicker"
	if mname.begins_with("glow_veu"):
		return "veil"
	if mname.begins_with("glow_coracao"):
		return "heart"
	if mname.begins_with("glow_bolsa"):
		return "sac"
	if mname.begins_with("glow_boca"):
		return "maw"
	return "breathe"

static var _pulse_shader: Shader = null
const PULSE_SHADER := """shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;
uniform vec4 color : source_color = vec4(0.5, 0.8, 1.0, 1.0);
uniform float energy = 1.5;
uniform int style = 0;          // 0 respira, 1 lanterna, 2 Véu, 3 Coração (Materials.GLOW_STYLES)
uniform float lantern_sway = 0.05;   // m que a lanterna anda no cordão com vento 1
uniform float veil_wave = 0.12;      // m da onda do Véu
uniform float sac_swell = 0.05;      // m que a bolsa âmbar incha (pela normal)
uniform float maw_swell = 0.09;      // m que a boca do ninho pulsa
#include "res://shaders/wind.gdshaderinc"
varying float phase;
varying float sphase;           // fase do inchaço (a mesma no vértice e no brilho)
// inchar/murchar: 0..1 no tempo (bolsa: ~4 s, cada uma na sua fase; boca: ~6 s, respiração funda)
float swell(float t, float ph, int st) {
	return st == 4 ? 0.5 + 0.5 * sin(t * 1.6 + ph * 2.5) : pow(0.5 + 0.5 * sin(t * 1.05 + ph), 2.0);
}
void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// fase contínua no mundo (peça grande não se parte em metades fora de passo; vizinhas ficam diferentes)
	phase = dot(wp.xz, vec2(0.17, 0.23)) + wp.y * 0.6;
	sphase = dot(wp.xz, vec2(0.17, 0.23));
	vec3 off = vec3(0.0);
	if (style == 1) {
		off = wind_offset(wp, dot(wp.xz, vec2(0.9, 0.7)), 1.6) * lantern_sway;
	} else if (style == 2) {
		off = cloth_ripple(wp, veil_wave);
	} else if (style == 4 || style == 5) {
		float k = swell(TIME, sphase, style) * (style == 4 ? sac_swell : maw_swell);
		VERTEX += NORMAL * k;
	}
	VERTEX += wind_to_local(MODEL_MATRIX, off);
}
void fragment() {
	float t = TIME;
	float b;
	if (style == 1) {
		// vela dentro do papel: três senos quebrados (sem padrão) e fase que corre pela lanterna (a chama mexe lá dentro)
		float n = sin(t * 7.3 + phase * 4.0) * 0.5 + sin(t * 13.1 + phase * 6.8) * 0.3 + sin(t * 21.7 + phase * 1.2) * 0.2;
		b = 0.88 + 0.12 * n;
	} else if (style == 2) {
		b = 0.85 + 0.15 * sin(t * 1.7 + phase * 3.0) + 0.1 * sin(t * 4.3 - phase * 5.0);
	} else if (style == 3) {
		// "tum-tum" a cada ~1,1 s, o coração inteiro junto (sem fase)
		float x = fract(t * 0.9);
		b = 0.8 + 0.45 * exp(-pow((x - 0.06) * 16.0, 2.0)) + 0.3 * exp(-pow((x - 0.24) * 16.0, 2.0));
	} else if (style == 4 || style == 5) {
		b = 0.75 + 0.45 * swell(t, sphase, style);    // mais cheia = mais acesa
	} else {
		b = 0.9 + 0.1 * sin(t * 1.3 + phase);
	}
	ALBEDO = color.rgb;
	EMISSION = color.rgb * energy * b;
}
"""

static func glow(color: Color, energy: float = 1.5) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = color
	m.emission_energy_multiplier = energy
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m
