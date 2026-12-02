shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never;
// Alvo: Forward+ desktop; 1 draw call por mapa, ~3 samples de textura + 2 voronoi 3x3 por pixel coberto (discard fora).

// Biomassa do enxame (GDD ato4-enxame-50-55 §7.4; CreepView). Um plano por mapa lê a grade do CreepSystem numa textura R8
// (1 texel por casa de 4 m: > 0 = biomassa efetiva) com bilinear à mão (occ); a borda é torcida por ruído (orgânica, não quadrada).
// `creep_prev` = o que se via antes da última mudança, `creep_now` = a grade de agora; `blend` vai de 0 a 1 em ~1,6 s e cada
// ponto troca num instante próprio (ruído): a frente cresce/recua como coisa viva, sem piscar.
// Cor (D14 / §4.4): tons do PRÓPRIO chão puxados para oliva escuro, crosta clara de osso na beira, veias ocre-oliva foscas
// (alfa <= 0,6) com um pulso lento só de valor. Nunca vermelho/laranja/dourado/roxo saturado (gramática de perigo).
// Alto contraste: tracejado frio na beira (custa vida ficar em cima).

uniform sampler2D creep_prev : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D creep_now : filter_linear, repeat_disable, hint_default_black;
uniform float blend : hint_range(0.0, 1.0) = 1.0;
uniform vec2 grid_origin = vec2(-120.0, -120.0);    // canto (ox, oz) da grade no mundo
uniform vec2 grid_size = vec2(240.0, 240.0);        // w × cell, h × cell

uniform vec4 color_base : source_color = vec4(0.36, 0.37, 0.22, 1.0);   // membrana (chão puxado para oliva escuro)
uniform vec4 color_dark : source_color = vec4(0.27, 0.28, 0.17, 1.0);   // dobras/fundo das células
uniform vec4 color_bone : source_color = vec4(0.62, 0.62, 0.48, 1.0);   // crosta de osso na beira e pústulas
uniform vec4 color_vein : source_color = vec4(0.5, 0.45, 0.26, 1.0);    // veias ocre-oliva foscas
uniform float vein_alpha : hint_range(0.0, 0.6) = 0.55;
uniform float pulse_period = 1.6;                   // s por batida (CreepView.PULSE_PERIOD_S, o mesmo do som node_heartbeat)
uniform float pulse_amount : hint_range(0.0, 0.3) = 0.12;
uniform float edge_warp = 1.4;                      // m que a borda anda para dentro/fora pelo ruído
uniform float cover_alpha : hint_range(0.0, 1.0) = 0.93;
uniform float dash_on = 0.0;                        // alto contraste (AccessSettings.contrast >= 1)
uniform vec4 dash_color : source_color = vec4(0.72, 0.86, 1.0, 1.0);

#include "res://shaders/toon_light.gdshaderinc"

varying vec3 wpos;

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
vec2 hash2(vec2 p) { return vec2(hash(p), hash(p + 19.19)); }
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm3(vec2 p) {
	return vnoise(p) * 0.55 + vnoise(p * 2.07 + 3.1) * 0.3 + vnoise(p * 4.13 + 7.7) * 0.15;
}
// Biomassa "> 0" com interpolação bilinear feita à mão: o texel guarda o `cover` cru (quantos nós cobrem a casa) e o
// filtro de hardware misturaria 1/255 com 0. Fora da grade = 0.
float occ_at(sampler2D t, ivec2 i, ivec2 ts) {
	float inside = float(i.x >= 0 && i.y >= 0 && i.x < ts.x && i.y < ts.y);
	return inside * step(0.5 / 255.0, texelFetch(t, clamp(i, ivec2(0), ts - 1), 0).r);
}
float occ(sampler2D t, vec2 uv) {
	ivec2 ts = textureSize(t, 0);
	vec2 st = uv * vec2(ts) - 0.5;
	ivec2 i = ivec2(floor(st));
	vec2 f = fract(st);
	float a = occ_at(t, i, ts);
	float b = occ_at(t, i + ivec2(1, 0), ts);
	float c = occ_at(t, i + ivec2(0, 1), ts);
	float d = occ_at(t, i + ivec2(1, 1), ts);
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// (F1 = distância à semente mais perto, F2 - F1 = quão perto da borda entre duas células, id). Uma passada 3x3 só
// (a borda exata pede uma 2ª passada: dobrava o custo na GPU e de cima não se vê a diferença).
vec3 voronoi(vec2 x) {
	vec2 n = floor(x);
	vec2 f = fract(x);
	float d1 = 8.0;
	float d2 = 8.0;
	float id = 0.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 r = g + hash2(n + g) * 0.8 + 0.1 - f;
			float d = dot(r, r);
			if (d < d1) { d2 = d1; d1 = d; id = hash(n + g); }
			else if (d < d2) { d2 = d; }
		}
	}
	d1 = sqrt(d1);
	return vec3(d1, sqrt(d2) - d1, id);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = wpos.xz;
	vec2 uv = (p - grid_origin) / grid_size;
	vec2 wn = vec2(fbm3(p * 0.18), fbm3(p * 0.18 + 11.3)) - 0.5;     // um ruído só torce a borda e as bolhas
	vec2 warp = wn * (2.0 * edge_warp) / grid_size;
	float a0 = occ(creep_prev, uv + warp);
	float a1 = occ(creep_now, uv + warp);
	float n = vnoise(p * 0.33 + 5.0);
	// cada ponto troca rápido no SEU instante (ruído de ~3 m): a frente avança/recua em bolhas nítidas, sem faixa translúcida
	float k = smoothstep(n * 0.9, n * 0.9 + 0.1, blend);
	float field = mix(a0, a1, k) + (vnoise(p * 0.9) - 0.5) * 0.12;
	float cover = smoothstep(0.46, 0.53, field);
	if (cover < 0.003) {
		discard;
	}
	// membrana: células grandes (bolhas) com dobras escuras; veias finas nas bordas de células médias
	// coordenada torcida: bolhas moles, nunca polígono de ladrilho
	vec2 q = p + wn * 2.6;
	vec3 big = voronoi(q * 0.36);
	vec3 mid = voronoi(q * 1.05 + 3.7);
	float bulge = smoothstep(0.0, 0.55, big.x);                 // bolha: miolo mais claro, cai para a dobra
	vec3 col = mix(color_base.rgb * (1.06 + 0.06 * big.z), color_dark.rgb, 0.15 + 0.55 * bulge);
	col = mix(col, color_dark.rgb * 0.8, (1.0 - smoothstep(0.0, 0.3, big.y)) * 0.75);     // dobra funda entre bolhas
	// veias: pulso lento de valor (sem mudar o tom), a fase anda devagar pelo mundo (a batida "corre" pelo chão)
	float beat = 0.5 + 0.5 * sin(TIME * 6.2831 / pulse_period - dot(p, vec2(0.045, 0.03)));
	beat = beat * beat;
	float minor = (1.0 - smoothstep(0.016, 0.07, mid.y)) * (0.35 + 0.4 * vnoise(p * 0.7));     // capilares
	float major = 1.0 - smoothstep(0.03, 0.11, big.y);                                         // veia grossa no fundo da dobra
	float vein = max(minor, major);

	vec3 vcol = color_vein.rgb * (1.0 - pulse_amount + 2.0 * pulse_amount * beat);
	col = mix(col, vcol, vein * vein_alpha);
	// pústulas de osso (pontos raros no miolo das bolhas)
	float pust = (1.0 - smoothstep(0.05, 0.09, mid.x)) * step(0.94, mid.z);
	col = mix(col, color_bone.rgb * 0.85, pust * 0.5);
	// crosta de osso na beira (lê de cima como borda levantada) e tracejado frio no alto contraste
	float lip = smoothstep(0.46, 0.5, field) * (1.0 - smoothstep(0.53, 0.6, field));
	col = mix(col, mix(color_bone.rgb, color_base.rgb, 0.35), lip * 0.45);      // discreta: borda creme forte é a do aviso de golpe (DANGER_RIM)
	if (dash_on > 0.5) {
		float band = smoothstep(0.45, 0.48, field) * (1.0 - smoothstep(0.56, 0.6, field));
		float dash = step(0.5, fract(p.x * 0.42)) == step(0.5, fract(p.y * 0.42)) ? 1.0 : 0.0;
		col = mix(col, dash_color.rgb, band * dash);
	}
	ALBEDO = col;
	ALPHA = cover * cover_alpha;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
