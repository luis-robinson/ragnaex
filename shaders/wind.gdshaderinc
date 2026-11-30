// Vento do mundo (um só para grama, copas, arbustos, juncos e chamas). Os globais ficam no project.godot
// ([shader_globals]) e o jogo muda por mapa em `Wind.apply` (game/visual/wind.gd): wind_strength 0 = parado.
global uniform vec2 wind_dir;        // direção no chão (x, z), normalizada
global uniform float wind_strength;  // 0 = parado, 1 = brisa padrão
global uniform float wind_speed;     // ritmo geral (1 = padrão)

// Rajada de 0 a 1 que corre pelo mundo a favor do vento (faixas largas e lentas, cruzadas por outra mais lenta).
float wind_gust(vec2 wp) {
	float along = dot(wp, wind_dir);
	float across = dot(wp, vec2(-wind_dir.y, wind_dir.x));
	float t = TIME * wind_speed;
	float g = sin(along * 0.09 - t * 1.1) * 0.5 + 0.5;
	g *= sin(along * 0.035 + across * 0.045 - t * 0.43) * 0.35 + 0.65;
	return g * g;
}

// Deslocamento horizontal (mundo) de um ponto que dobra 100%: inclinação a favor do vento que cresce na rajada,
// balanço em duas frequências e um pouco de lado. `phase` separa plantas vizinhas, `freq` = rigidez (alto = rápido).
vec3 wind_offset(vec3 wp, float phase, float freq) {
	float g = wind_gust(wp.xz);
	float t = TIME * wind_speed * freq + phase;
	float osc = sin(t) * 0.65 + sin(t * 2.37 + 1.3) * 0.25;
	float push = wind_strength * (0.3 + 0.7 * g);
	vec2 side = vec2(-wind_dir.y, wind_dir.x);
	vec2 d = wind_dir * push * (0.55 + 0.45 * osc) + side * sin(t * 0.71 + 2.1) * push * 0.22;
	return vec3(d.x, 0.0, d.y);
}

// Mundo -> espaço do modelo (para somar no VERTEX).
vec3 wind_to_local(mat4 model, vec3 off) {
	return inverse(mat3(model)) * off;
}

// Planta de pé no chão (a sim é plana: chão em y = 0): dobra com o quadrado da altura no mundo até `height`
// (acima disso tudo anda junto, a copa não deforma) e as folhas tremem miúdo. `amount` = metros no topo com vento 1.
vec3 foliage_sway(vec3 wp, float amount, float height) {
	float h = clamp(wp.y / height, 0.0, 1.0);
	float phase = dot(wp.xz, vec2(0.23, 0.17));
	vec3 off = wind_offset(wp, phase, 1.0) * amount * h * h;
	off.xz += vec2(sin(TIME * 5.3 + wp.x * 2.1 + wp.y * 3.0), cos(TIME * 4.7 + wp.z * 2.3 + wp.y * 2.6)) * amount * 0.12 * h * wind_strength;
	return off;
}

// Pano (bandeira, estandarte, pele no varal): ondas que correm a favor do vento, mais fortes na rajada.
// Sem parte constante (o pano não descola do mastro): só oscila em volta de onde foi modelado. `amount` = metros.
vec3 cloth_ripple(vec3 wp, float amount) {
	float t = TIME * wind_speed;
	float a = dot(wp.xz, wind_dir);
	float w1 = sin(a * 2.2 - t * 3.4 + wp.y * 1.1);
	float w2 = sin(a * 3.7 - t * 5.1 + wp.y * 2.3 + 1.7) * 0.45;
	vec2 side = vec2(-wind_dir.y, wind_dir.x);
	float g = 0.5 + 0.5 * wind_gust(wp.xz);
	vec2 d = (side * (w1 + w2) + wind_dir * 0.35 * w1) * amount * wind_strength * g;
	return vec3(d.x, w2 * amount * 0.3 * wind_strength * g, d.y);
}
