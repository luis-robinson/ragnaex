class_name EchoLook
extends Node3D
## Eco da Fenda (fim-de-jogo-60 §3, pacote E6): o NPC que dá as missões lê como fantasma de jade, sem modelo novo.
## Só desenho: véu aditivo de jade por cima das malhas do kit (borda acesa + faixas que sobem), sem sombra, pairando
## acima do chão e tremeluzindo. O EntityView liga no NPC de id `rift_echo_*` (`attach_if`); a sim não sabe disso.

const PREFIX := "rift_echo_"
const COLOR := Color(0.3, 1.0, 0.65)       # jade da raridade Ancestral (MapsCatalog.RIFT_STONE_COLOR)
const FLOAT_Y := 0.22                      # m acima do chão
const BOB := 0.07                          # m de sobe-desce
const BOB_HZ := 0.45
const FLICKER_MIN := 0.45                  # brilho no "soluço" do eco
const REFRESH_S := 0.5                     # o kit refaz a fusão ao vestir: reaplica o véu nas malhas novas

const SHADER := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;
uniform vec4 color : source_color = vec4(0.3, 1.0, 0.65, 1.0);
uniform float strength = 1.0;
varying vec3 wpos;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	float band = 0.5 + 0.5 * sin(wpos.y * 14.0 - TIME * 3.0);
	float a = (0.22 + rim * 0.9 + band * 0.1) * strength;
	ALBEDO = color.rgb * a;
}
"""

static var _shader: Shader = null

var _root: Node3D = null
var _mat: ShaderMaterial = null
var _base_y := 0.0
var _t := 0.0
var _since := REFRESH_S

## NPC eco da Fenda?
static func is_echo(e: SimEntity) -> bool:
	return e != null and e.kind == SimEntity.Kind.NPC and str(e.npc_data.get("id", "")).begins_with(PREFIX)

## Liga o véu no boneco do `view` (EntityView) se ele for um eco; senão não faz nada.
static func attach_if(view) -> EchoLook:
	if view.model_root == null or not is_echo(view.entity):
		return null
	var l := EchoLook.new()
	l.name = "EchoLook"
	l._root = view.model_root
	view.add_child(l)
	return l

## Brilho do véu no instante `t` (puro): ondula entre ~0,7 e 1 e "soluça" em FLICKER_MIN a cada ~3,7 s.
static func flicker(t: float) -> float:
	if fmod(t, 3.7) < 0.09:
		return FLICKER_MIN
	return clampf(0.84 + 0.1 * sin(t * 7.3) + 0.06 * sin(t * 17.9 + 1.3), FLICKER_MIN, 1.0)

func _ready() -> void:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
	_mat = ShaderMaterial.new()
	_mat.shader = _shader
	_mat.set_shader_parameter("color", COLOR)
	_base_y = _root.position.y if _root else 0.0

func _process(delta: float) -> void:
	if not is_instance_valid(_root):
		return
	_t += delta
	_root.position.y = _base_y + FLOAT_Y + sin(_t * TAU * BOB_HZ) * BOB
	_mat.set_shader_parameter("strength", flicker(_t))
	_since += delta
	if _since >= REFRESH_S:
		_since = 0.0
		_dress(_root)

func _dress(n: Node) -> void:
	for c in n.get_children():
		if c is MeshInstance3D:
			var mi := c as MeshInstance3D
			if mi.material_overlay != _mat:
				mi.material_overlay = _mat
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_dress(c)
