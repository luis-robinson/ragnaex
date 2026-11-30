class_name Wind
## Vento do mundo (só apresentação): escreve os globais de shader `wind_dir`/`wind_strength`/`wind_speed`
## (project.godot [shader_globals], lidos por `shaders/wind.gdshaderinc`: grama, copas, arbustos, juncos, capim do
## acabamento, chamas) e guarda o mesmo valor para quem anima na CPU (fumaça do `FireFx`).
## `apply(def)` no `MapBuilder.build`: casa e masmorra sem vento, mapa de `STRONG` com mais.

const DIR := Vector2(0.8, 0.6)           # de onde para onde sopra (x, z): o mesmo em todo o jogo
const STRENGTH := 1.0                    # brisa padrão
const SPEED := 1.0
const STRONG := {"field_coast": 1.35, "field_crab_beach": 1.35, "city_port": 1.3, "field_steppe": 1.3, "field_kharzun": 1.25}

static var dir := DIR
static var strength := STRENGTH

## Vento do mapa: 0 dentro de casa e na masmorra; `STRONG` no litoral e na estepe.
static func strength_for(def: MapDef) -> float:
	if def.interior or MapBuilder.is_dungeon(def):
		return 0.0
	return float(STRONG.get(def.id, STRENGTH))

static func apply(def: MapDef) -> void:
	set_wind(DIR, strength_for(def))

static func set_wind(d: Vector2, s: float) -> void:
	dir = d.normalized()
	strength = s
	RenderingServer.global_shader_parameter_set("wind_dir", dir)
	RenderingServer.global_shader_parameter_set("wind_strength", strength)
	RenderingServer.global_shader_parameter_set("wind_speed", SPEED)
