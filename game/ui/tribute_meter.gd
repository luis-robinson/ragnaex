class_name TributeMeter
extends Control
## Medidor do Tributo de Sangue no HUD (ato5-tributo-55-60 §7.4; WP-T = versão mínima): faixa de bronze sob o minimapa,
## 0–100, marcas em 25/50/75/100, número ao lado. Só nos mapas com Sim.tribute_of não vazio; só lê a sim.
## Travado (Arauto em outra terra) = a marca do 100 acesa + dica. No limiar a marca pulsa (a linha do chat sai da sim).
## Arte (WP12, §10.5): à esquerda o símbolo do deus (coroa de lâminas quebradas em volta de uma gota), calha de bronze com
## rebites nas marcas, enchimento em dois tons e a ponta em brasa que acende com a faixa. Bronze, brasa e cinza: nunca vermelho
## (gramática de perigo, D15). Tudo desenhado aqui (sem textura).

const MARKS := [25.0, 50.0, 75.0, 100.0]
const BAR_H := 10.0
const BRONZE := Color(0.62, 0.45, 0.24)
const BRONZE_DARK := Color(0.2, 0.15, 0.1, 0.85)
const ASH := Color(0.42, 0.4, 0.38)
const POLL_S := 0.25
const SYMBOL_W := 24.0            # px do símbolo do deus antes da calha
const BRONZE_LIGHT := Color(0.86, 0.66, 0.38)
const EMBER := Color(1.0, 0.72, 0.36)                 # ponta acesa (brasa clara, não vermelha)
const EMBER_BAND := 2                                 # a ponta acende a partir desta faixa (50)
## Lâminas da coroa: [ângulo em graus a partir do alto, comprimento (1 = inteira; menor = quebrada)]
const CROWN := [[-64.0, 1.0], [-32.0, 0.55], [0.0, 1.0], [32.0, 1.0], [64.0, 0.5]]
## Leitura sobre chão claro (cinza do field_ash): placa escura atrás de tudo + texto com contorno e sombra.
const PLATE := Color(0.07, 0.055, 0.045, 0.78)        # placa de ferro queimado (não é aviso: sem vermelho)
const PLATE_EDGE := Color(0.62, 0.45, 0.24, 0.55)     # filete de bronze da placa
const PLATE_PAD := Vector2(5.0, 4.0)                  # px de folga da placa em volta da calha e do texto
const LABEL_COLOR := Color(1.0, 0.9, 0.7)
const LABEL_OUTLINE := Color(0.05, 0.035, 0.025, 1.0)

var map_id := ""
var _st: Dictionary = {}
var _shown := 0.0                 # nível desenhado (segue o da sim com lerp)
var _pulse := 0.0
var _poll := 0.0
var _label: Label
var _plate: StyleBoxFlat

## Fração cheia (0–1) do estado do Tributo ({} = 0).
static func fill_of(st: Dictionary) -> float:
	return clampf(float(st.get("level", 0.0)) / Balance.TRIBUTE_MAX, 0.0, 1.0)

func _ready() -> void:
	custom_minimum_size = Vector2(200, BAR_H + 18)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label = Label.new()
	_label.add_theme_font_size_override("font_size", 12)
	_label.add_theme_color_override("font_color", LABEL_COLOR)
	_label.add_theme_color_override("font_outline_color", LABEL_OUTLINE)
	_label.add_theme_constant_override("outline_size", 4)
	_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	_label.add_theme_constant_override("shadow_offset_x", 1)
	_label.add_theme_constant_override("shadow_offset_y", 1)
	_label.position = Vector2(SYMBOL_W, BAR_H + 1)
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
	var band := int(_st.get("band", 0))
	var locked := bool(_st.get("locked", false))
	_draw_plate()
	_draw_symbol(Vector2(SYMBOL_W * 0.5 - 1.0, BAR_H * 0.5 + 1.0), band, locked)
	var x0 := SYMBOL_W
	var w := size.x - x0
	var f := w * clampf(_shown / Balance.TRIBUTE_MAX, 0.0, 1.0)
	draw_rect(Rect2(x0 - 1.0, -1.0, w + 2.0, BAR_H + 2.0), Color(0.08, 0.06, 0.05, 0.9))     # sombra da calha
	draw_rect(Rect2(x0, 0, w, BAR_H), BRONZE_DARK)
	if f > 0.0:
		draw_rect(Rect2(x0, 0, f, BAR_H), BRONZE)
		draw_rect(Rect2(x0, 1.0, f, BAR_H * 0.35), BRONZE_LIGHT)                      # brilho de cima do metal
		if band >= EMBER_BAND:
			var glow := 0.55 + 0.45 * absf(sin(Time.get_ticks_msec() * 0.004))
			draw_rect(Rect2(x0 + f - 4.0, -1.0, 4.0, BAR_H + 2.0), Color(EMBER, glow))
	for i in MARKS.size():
		var x: float = x0 + w * float(MARKS[i]) / Balance.TRIBUTE_MAX - 1.0
		var lit := i < band or (i == MARKS.size() - 1 and locked)
		var c := Color(1.0, 0.86, 0.55) if lit else ASH
		if lit and i == band - 1 and _pulse > 0.0:
			c = c.lightened(_pulse * 0.5)
		draw_rect(Rect2(x, -2, 2, BAR_H + 4), c)
		draw_circle(Vector2(x + 1.0, BAR_H + 3.0), 1.6, c.darkened(0.25))              # rebite
	draw_rect(Rect2(x0, 0, w, BAR_H), Color(0.85, 0.7, 0.45, 0.8), false, 1.0)

## Placa escura atrás da calha e do texto (a largura do texto muda com o "travado").
func _draw_plate() -> void:
	var w := maxf(size.x, _label.position.x + _label.get_minimum_size().x)
	var h := _label.position.y + _label.get_minimum_size().y
	if _plate == null:
		_plate = StyleBoxFlat.new()
		_plate.bg_color = PLATE
		_plate.border_color = PLATE_EDGE
		_plate.set_border_width_all(1)
		_plate.set_corner_radius_all(4)
	draw_style_box(_plate, Rect2(-PLATE_PAD, Vector2(w, h) + PLATE_PAD * 2.0))

## Símbolo do Senhor do Tributo: gota de bronze com a coroa de lâminas (duas quebradas). Acende com a faixa; travado = cheio.
func _draw_symbol(c: Vector2, band: int, locked: bool) -> void:
	var heat := 1.0 if locked else clampf(float(band) / float(MARKS.size()), 0.0, 1.0)
	var metal := ASH.lerp(BRONZE_LIGHT, 0.35 + 0.65 * heat)
	var drop := BRONZE.lerp(EMBER, heat)
	draw_circle(c + Vector2(0, 2.0), 7.6, Color(0.08, 0.06, 0.05, 0.85))                # fundo
	for b in CROWN:
		var a := deg_to_rad(float(b[0]))
		var dir := Vector2(sin(a), -cos(a))
		var from := c + dir * 5.0
		draw_line(from, from + dir * 5.5 * float(b[1]), metal, 1.6)
		if float(b[1]) < 1.0:                       # quebrada: a ponta solta, torta, um pouco adiante
			var tip := from + dir * 7.4
			draw_line(tip, tip + dir.rotated(0.5) * 2.2, metal.darkened(0.2), 1.2)
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -4.0), c + Vector2(2.6, 0.6), c + Vector2(-2.6, 0.6)]), drop)
	draw_circle(c + Vector2(0, 1.4), 2.9, drop)
	draw_circle(c + Vector2(-0.9, 0.6), 0.8, drop.lightened(0.45))                    # reflexo
