shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

// Tufos de grama (MultiMesh): base escura -> ponta clara, dobra com o vento do mundo (wind.gdshaderinc).
// A rajada passa como uma onda clara pelo campo; cada tufo tem fase própria (não balança tudo junto).
// Normal "para cima" para a grama iluminar igual ao chão (sem facetas).
uniform vec4 base_color : source_color = vec4(0.28, 0.48, 0.24, 1.0);
uniform vec4 tip_color : source_color = vec4(0.62, 0.82, 0.45, 1.0);
uniform float grass_bend = 0.16;       // metros que a ponta anda com vento 1
uniform float gust_sheen = 0.14;       // quanto a ponta clareia na rajada (o capim deitado mostra o lado claro)

varying float gust;

#include "res://shaders/toon_light.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 root = MODEL_MATRIX[3].xyz;
	float h = UV.y * UV.y;
	float phase = fract(sin(dot(root.xz, vec2(12.9898, 78.233))) * 43758.5453) * 6.2831;
	vec3 off = wind_offset(root, phase, 1.35) * grass_bend * h;
	off.xz += vec2(sin(TIME * 4.1 + phase * 3.0), cos(TIME * 3.7 + phase * 2.0)) * grass_bend * 0.1 * h * wind_strength;
	off.y = -length(off.xz) * 0.35 * h;      // ponta deitada fica mais baixa (não estica)
	VERTEX += wind_to_local(MODEL_MATRIX, off);
	gust = wind_gust(root.xz) * wind_strength * UV.y;
	NORMAL = (inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

void fragment() {
	ALBEDO = mix(base_color.rgb, tip_color.rgb, UV.y) * COLOR.rgb * (1.0 + gust * gust_sheen);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
