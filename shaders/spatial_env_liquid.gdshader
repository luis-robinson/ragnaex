shader_type spatial;
render_mode cull_back, depth_draw_opaque;

// Líquido do acabamento (RagnaEx, 2026-11-30): vinho das fontes de Lumeria/Perfume e dos lagares (lote `det_vcol_vinho`
// do Dress, cor no vértice em sRGB). Superfície plana: brilho que roda devagar (o vinho mexendo); face em pé (os fios
// que caem da máscara/jarro): faixas que descem. Forward+, custo: 2 senos por pixel, sem textura. Sem variantes.
// Usado por MapBuilder._liquid_material.

group_uniforms motion;
uniform float swirl_speed = 0.6;   // rad/s do brilho que roda na superfície
uniform float fall_speed = 1.8;    // velocidade das faixas que descem no fio
uniform float sheen = 0.25;        // quanto o brilho clareia a cor (0..1)
group_uniforms;

#include "res://shaders/toon_light.gdshaderinc"

varying vec3 wpos;
varying float up_n;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up_n = abs(normalize(mat3(MODEL_MATRIX) * NORMAL).y);     // 1 = superfície, 0 = fio em pé
}

void fragment() {
	vec3 c = COLOR.rgb;
	c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));   // sRGB -> linear (como o toon vcol_srgb)
	float t = TIME;
	float flat_k = smoothstep(0.6, 0.9, up_n);
	// dois senos cruzados andando em sentidos opostos: manchas claras que giram devagar
	float a = sin(wpos.x * 3.1 + t * swirl_speed) * sin(wpos.z * 2.7 - t * swirl_speed * 0.8);
	float swirl = smoothstep(0.55, 0.95, a) * flat_k;
	// fio: faixas finas descendo
	float fall = smoothstep(0.7, 1.0, sin(wpos.y * 9.0 + t * fall_speed * 6.0)) * (1.0 - flat_k);
	ALBEDO = c * (1.0 + (swirl + fall) * sheen * 2.0);
	ROUGHNESS = 0.4;
	SPECULAR = 0.5;
}
