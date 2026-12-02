class_name TributeMeter
extends Control
## Medidor do Tributo de Sangue no HUD (ato5-tributo-55-60 §7.4; WP-T = versão mínima): faixa de bronze sob o minimapa,
## 0–100, marcas em 25/50/75/100, número ao lado. Só nos mapas com Sim.tribute_of não vazio; só lê a sim.
## Travado (Arauto em outra terra) = a marca do 100 acesa + dica. No limiar a marca pulsa (a linha do chat sai da sim).

const MARKS := [25.0, 50.0, 75.0, 100.0]
const BAR_H := 10.0
const BRONZE := Color(0.62, 0.45, 0.24)
const BRONZE_DARK := Color(0.2, 0.15, 0.1, 0.85)
const ASH := Color(0.42, 0.4, 0.38)
const POLL_S := 0.25

var map_id := ""
var _st: Dictionary = {}
var _shown := 0.0                 # nível desenhado (segue o da sim com lerp)
var _pulse := 0.0
var _poll := 0.0
var _label: Label

## Fração cheia (0–1) do estado do Tributo ({} = 0).
static func fill_of(st: Dictionary) -> float:
	return clampf(float(st.get("level", 0.0)) / Balance.TRIBUTE_MAX, 0.0, 1.0)

func _ready() -> void:
	custom_minimum_size = Vector2(200, BAR_H + 18)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 12)
	_label.add_theme_color_override("font_color", Color(0.9, 0.82, 0.66))
	_label.position = Vector2(0, BAR_H + 1)
	add_child(_label)
	Events.tribute_threshold.connect(_on_threshold)
	visible = false

func _on_threshold(mid: String, _limiar: int, up: bool) -> void:
	if mid == map_id and up:
		_pulse = 1.0

func _process(delta: float) -> void:
	_poll -= delta
	if _poll <= 0.0:
		_poll = POLL_S
		map_id = Sim.player.map_id if Sim.player != null else ""
		_st = Sim.tribute_of(map_id) if map_id != "" else {}
		visible = not _st.is_empty()
	if not visible:
		return
	_shown = lerpf(_shown, float(_st.get("level", 0.0)), minf(1.0, delta * 6.0))
	_pulse = maxf(0.0, _pulse - delta)
	var locked := bool(_st.get("locked", false))
	_label.text = "Tributo %d%s" % [roundi(_shown), "  ·  O Arauto já caminha por outra terra" if locked else ""]
	queue_redraw()

func _draw() -> void:
	if not visible:
		return
	var w := size.x
	draw_rect(Rect2(0, 0, w, BAR_H), BRONZE_DARK)
	draw_rect(Rect2(0, 0, w * clampf(_shown / Balance.TRIBUTE_MAX, 0.0, 1.0), BAR_H), BRONZE)
	var band := int(_st.get("band", 0))
	var locked := bool(_st.get("locked", false))
	for i in MARKS.size():
		var x: float = w * float(MARKS[i]) / Balance.TRIBUTE_MAX - 1.0
		var lit := i < band or (i == MARKS.size() - 1 and locked)
		var c := Color(1.0, 0.86, 0.55) if lit else ASH
		if lit and i == band - 1 and _pulse > 0.0:
			c = c.lightened(_pulse * 0.5)
		draw_rect(Rect2(x, -2, 2, BAR_H + 4), c)
	draw_rect(Rect2(0, 0, w, BAR_H), Color(0.85, 0.7, 0.45, 0.8), false, 1.0)
