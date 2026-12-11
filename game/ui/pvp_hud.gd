class_name PvpHud
extends PanelContainer
## Placar da Arena PvP no topo central do HUD (arenas-pvp.md §3.3): formato, fase/tempo, vivos e vida de cada lado,
## e o resultado no fim. Só lê `Sim.pvp_status()`; o botão "Sair" chama `Sim.pvp_leave`.

const WIDTH := 460.0
const COL := Color(0.85, 0.62, 0.3)
const ALLY := Color(0.45, 0.8, 1.0)
const FOE := Color(1.0, 0.45, 0.4)

var _title: Label
var _a: Label
var _b: Label
var _leave: Button
var _t := 0.0

func _init() -> void:
	var st := UiKit.panel_style(Color(0.08, 0.06, 0.04, 0.9), COL.darkened(0.3), 6, 2)
	st.set_content_margin_all(6)
	add_theme_stylebox_override("panel", st)
	anchor_left = 0.5
	anchor_right = 0.5
	offset_left = -WIDTH * 0.5
	offset_right = WIDTH * 0.5
	offset_top = 6
	visible = false
	name = "PvpHud"
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 2)
	add_child(col)
	_title = UiKit.label("", 16, COL)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_title)
	_a = UiKit.label("", 12, ALLY)
	_a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_a)
	_b = UiKit.label("", 12, FOE)
	_b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	col.add_child(_b)
	_leave = UiKit.button("Sair", func(): Sim.pvp_leave(), 90)
	_leave.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	col.add_child(_leave)

## Texto do título pela fase (puro, testável).
static func title_text(mt: Dictionary) -> String:
	var f := str(mt.get("format", ""))
	match str(mt.get("phase", "")):
		"prep":
			return "Arena %s · portões abrem em %d s" % [f, ceili(maxf(0.0, float(mt.get("left", 0.0))))]
		"end":
			return "Arena %s · %s" % [f, "VITÓRIA" if str(mt.get("result", "")) == "A" else ("EMPATE" if str(mt.get("result", "")) == "draw" else "DERROTA")]
	var t := float(mt.get("time", 0.0))
	var left := float(mt.get("left", 0.0))
	return "Arena %s · %d:%02d%s" % [f, int(t) / 60, int(t) % 60, ("  · círculo em %d s" % ceili(left)) if left > 0.0 else "  · o círculo fecha!"]

static func side_text(list: Array) -> String:
	var parts: Array = []
	for r in list:
		parts.append("%s %d%%" % [str(r["name"]), roundi(float(r["hp"]) * 100.0)] if bool(r["alive"]) else "%s (caído)" % str(r["name"]))
	return " · ".join(parts)

func update(delta: float) -> void:
	_t -= delta
	if _t > 0.0:
		return
	_t = 0.2
	var st: Dictionary = Sim.pvp_status() if Sim.player != null else {}
	var mt: Dictionary = st.get("match", {})
	visible = not mt.is_empty() and Sim.player.pvp_side != ""
	if not visible:
		return
	_title.text = title_text(mt)
	_a.text = side_text(mt["sides"]["A"])
	_b.text = side_text(mt["sides"]["B"])
	_leave.text = "Fechar" if str(mt["phase"]) == "end" else "Sair (derrota)"
