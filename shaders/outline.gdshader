shader_type spatial;
render_mode cull_front, unshaded, depth_draw_opaque;

// Outline por "inverted hull": usado como next_pass do material toon.
uniform vec4 outline_color : source_color = vec4(0.12, 0.10, 0.16, 1.0);
uniform float width : hint_range(0.0, 0.1) = 0.022;
uniform float sway = 0.0;          // o mesmo vento do toon (Materials.foliage): o contorno acompanha a copa
uniform float sway_height = 4.0;
uniform float cloth_wave = 0.0;   // pano ao vento (Materials.cloth_wave): metros da onda; 0 = parado

#include "res://shaders/wind.gdshaderinc"

void vertex() {
	if (sway > 0.0) {
		vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX += wind_to_local(MODEL_MATRIX, foliage_sway(wp, sway, sway_height));
	}
	if (cloth_wave > 0.0) {
		vec3 cp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX += wind_to_local(MODEL_MATRIX, cloth_ripple(cp, cloth_wave));
	}
	VERTEX += NORMAL * width;
}

void fragment() {
	ALBEDO = outline_color.rgb;
}
