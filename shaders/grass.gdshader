shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

// Tufos de grama (MultiMesh): base escura -> ponta clara, dobra com o vento do mundo (wind.gdshaderinc).
// A rajada passa como uma onda clara pelo campo; cada tufo tem fase própria (não balança tudo junto).
// Normal "para cima" para a grama iluminar igual ao chão (sem facetas).
uniform vec4 base_color : source_color = vec4(0.28, 0.48, 0.24, 1.0);
uniform vec4 tip_color : source_color = vec4(0.62, 0.82, 0.45, 1.0);
uniform float grass_bend = 0.16;       // metros que a ponta anda com vento 1
uniform float gust_sheen = 0.14;       // quanto a ponta clareia na rajada (o capim deitado mostra o lado claro)
// Biomassa do Ato IV (CreepView liga): o tufo murcha (encolhe) onde o chão virou biomassa, senão a grama tapa o plano dela.
// Mesmas texturas/blend do creep_ground.gdshader; creep_on = 0 nos mapas sem biomassa (nenhuma leitura de textura).
uniform float creep_on = 0.0;
uniform sampler2D creep_prev : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D creep_now : filter_linear, repeat_disable, hint_default_black;
uniform float creep_blend = 1.0;
uniform vec4 creep_rect = vec4(-120.0, -120.0, 240.0, 240.0);   // ox, oz, largura, profundidade da grade

varying float gust;

// casa com biomassa (texel > 0, `cover` cru do CreepView) com bilinear à mão; fora da grade = 0
float creep_occ_at(sampler2D t, ivec2 i, ivec2 ts) {
	float inside = float(i.x >= 0 && i.y >= 0 && i.x < ts.x && i.y < ts.y);
	return inside * step(0.5 / 255.0, texelFetch(t, clamp(i, ivec2(0), ts - 1), 0).r);
}
float creep_occ(sampler2D t, vec2 uv) {
	ivec2 ts = textureSize(t, 0);
	vec2 st = uv * vec2(ts) - 0.5;
	ivec2 i = ivec2(floor(st));
	vec2 f = fract(st);
	return mix(mix(creep_occ_at(t, i, ts), creep_occ_at(t, i + ivec2(1, 0), ts), f.x),
		mix(creep_occ_at(t, i + ivec2(0, 1), ts), creep_occ_at(t, i + ivec2(1, 1), ts), f.x), f.y);
}

#include "res://shaders/toon_light.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 root = MODEL_MATRIX[3].xyz;
	float h = UV.y * UV.y;
	float phase = fract(sin(dot(root.xz, vec2(12.9898, 78.233))) * 43758.5453) * 6.2831;
	if (creep_on > 0.5) {
		vec2 cuv = (root.xz - creep_rect.xy) / creep_rect.zw;
		float c = mix(creep_occ(creep_prev, cuv), creep_occ(creep_now, cuv), creep_blend);
		VERTEX *= 1.0 - 0.92 * smoothstep(0.3, 0.6, c);      // some um pouco antes da borda do plano (que é torcida em ±1,4 m)
	}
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
