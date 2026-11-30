class_name PerfHud
extends CanvasLayer
## Painel de desempenho (`-- --perf_hud`, spec design/gdd/desempenho-fps.md A2): FPS, quadro, tick da sim, ticks por
## quadro, espera do sync, draws, GPU e mapas da sim. Texto refeito a cada REFRESH_S (nada montado por quadro).
## Uso: `main.add_child(PerfHud.new())`.

const REFRESH_S := 0.5
const LAYER := 99                  # abaixo da tela de carregamento (100)

var _label: Label
var _t := 0.0
var _frames := 0
var _worst := 0.0
var _ticks0 := 0
var _wait0 := 0.0

func _ready() -> void:
	layer = LAYER
	var bg := PanelContainer.new()
	bg.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 8)
	bg.grow_horizontal = Control.GROW_DIRECTION_BEGIN     # meio da borda direita: livre entre as quests e a ajuda
	bg.grow_vertical = Control.GROW_DIRECTION_BOTH
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0.55)
	sb.set_content_margin_all(6)
	bg.add_theme_stylebox_override("panel", sb)
	add_child(bg)
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 13)
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.add_child(_label)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_reset()

func _process(delta: float) -> void:
	_t += delta
	_frames += 1
	_worst = maxf(_worst, delta)
	if _t < REFRESH_S:
		return
	_label.text = text_for({
		"fps": _frames / _t, "frame_ms": _t * 1000.0 / _frames, "worst_ms": _worst * 1000.0,
		"tick_ms": Sim.tick_usec / 1000.0, "ticks_per_frame": float(Sim.tick_count - _ticks0) / _frames,
		"sync_ms": (Sim.sync_wait_usec - _wait0) / 1000.0 / _frames,
		"draws": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"gpu_ms": RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()),
		"maps": Sim.maps.size(), "entities": Sim.entities.size()})
	_reset()

func _reset() -> void:
	_t = 0.0
	_frames = 0
	_worst = 0.0
	_ticks0 = Sim.tick_count
	_wait0 = Sim.sync_wait_usec

## Texto do painel a partir dos números (puro: há check).
static func text_for(n: Dictionary) -> String:
	return "FPS %.0f   quadro %.1f ms (pior %.0f)\nsim %.2f ms/tick   %.2f ticks/quadro   espera %.1f ms/quadro\ndraws %d   GPU %.1f ms\nmapas %d   entidades %d" % [
		float(n["fps"]), float(n["frame_ms"]), float(n["worst_ms"]), float(n["tick_ms"]), float(n["ticks_per_frame"]),
		float(n["sync_ms"]), int(n["draws"]), float(n["gpu_ms"]), int(n["maps"]), int(n["entities"])]
