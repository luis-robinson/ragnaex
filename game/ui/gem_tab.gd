class_name GemTab
extends RefCounted
## Engastes de gema na janela C (GDD profissoes.md §3.4): pontinhos sob cada quadrado do boneco e a aba "Gemas"
## (um engaste por quadrado: cheio, vazio = solte a gema aqui, inativo = guardado porque a peça tem menos engastes).
## Só apresentação: encaixar = Sim.gem_socket; tirar é no Lapidário (LapidaryUi).

const PIP := 7
const SOCKET_PX := 30
const EMPTY := Color(0.16, 0.15, 0.2)
const EDGE := Color(0.62, 0.78, 0.95)

## Cor do pontinho de uma gema (cor do tipo).
static func gem_color(gem_id: String) -> Color:
	var g := GemsCatalog.parse_gem(gem_id)
	return GemsCatalog.TYPES[g[0]][2] if not g.is_empty() else Color.WHITE

## Pontinhos no pé do quadrado do slot (engastes que valem: cheio na cor da gema, vazio escuro). Nada sem engaste.
static func pips(p: SimEntity, slot: int) -> Control:
	var n := Sim.gem_sockets(p, slot)
	if n <= 0:
		return null
	var g: Array = Sim.gem_list(p, slot)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 2)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.size_flags_vertical = Control.SIZE_SHRINK_END
	for i in n:
		var r := ColorRect.new()
		r.custom_minimum_size = Vector2(PIP, PIP)
		r.color = gem_color(str(g[i])) if i < g.size() else EMPTY
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_child(r)
	return h

## Aba "Gemas" da ficha: uma linha por slot com peça de engaste ou gema guardada.
static func build(w: Control, p: SimEntity, side: VBoxContainer) -> void:
	w.gem_sockets.clear()
	var stats := GemSystem.stats_of(p)
	var any := false
	for slot in GemSystem.SLOTS:
		var n := Sim.gem_sockets(p, slot)
		var g: Array = Sim.gem_list(p, slot)
		if n <= 0 and g.is_empty():
			continue
		any = true
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		side.add_child(row)
		var lb := UiKit.label(UiKit.slot_name(slot), 11, UiKit.MUTED, false)
		lb.custom_minimum_size.x = 92
		lb.clip_text = true
		row.add_child(lb)
		for i in range(maxi(n, g.size())):
			var box := _socket(w, p, slot, i, n, g)
			row.add_child(box)
			w.gem_sockets["%d:%d" % [slot, i]] = box
	if not any:
		side.add_child(UiKit.para("Nenhuma peça vestida tem engaste. Incomum e rara: 1 · épica e lendária: 2 · ancestral: 3.", 11, UiKit.MUTED))
	var parts: Array = []
	for k in stats:
		parts.append("%s +%s%%" % [k, str(snappedf(float(stats[k]), 0.01)).replace(".", ",")])
	side.add_child(UiKit.para("Gemas ativas: %d%s" % [GemSystem.active_count(p), ("  ·  " + ", ".join(parts)) if not parts.is_empty() else ""], 11,
		Color(0.62, 0.85, 1.0)))
	side.add_child(UiKit.para("Arraste uma gema da bolsa para um engaste vazio (ou para o quadrado da peça). Trocar de peça não perde gema: a mais fica inativa. Tirar: no Lapidário, por ouro.", 11, UiKit.MUTED))

static func _socket(w: Control, p: SimEntity, slot: int, i: int, n: int, g: Array) -> Control:
	var box := PanelContainer.new()
	var on := i < n
	var gid := str(g[i]) if i < g.size() else ""
	var sb := UiKit.panel_style(Color(0.06, 0.05, 0.08, 0.95), EDGE if on else Color(0.3, 0.28, 0.35), 4, 1)
	sb.set_content_margin_all(2)
	box.add_theme_stylebox_override("panel", sb)
	box.custom_minimum_size = Vector2(SOCKET_PX, SOCKET_PX)
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	var tip := ""
	if gid != "":
		var it: ItemDef = GameData.items.get(gid)
		if it:
			var ic := UiKit.item_icon(it, SOCKET_PX - 4)
			ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
			box.add_child(ic)
			tip = UiKit.item_tooltip(it)
		if not on:
			box.modulate = Color(1, 1, 1, 0.4)
			tip += "\n[color=#f99]Inativa: a peça vestida tem %d engaste(s). Volta a valer com uma peça de mais engastes.[/color]" % n
		else:
			tip += "\n[color=#aaa]Tirar: no Lapidário (%d ouro).[/color]" % Sim.gem_remove_cost(p, slot, i)
	else:
		tip = "[b]Engaste vazio[/b]\n[color=#aaa]Arraste uma gema da bolsa para cá.[/color]"
	box.mouse_entered.connect(w.show_tip.bind(tip))
	box.mouse_exited.connect(w.hide_tip)
	box.set_drag_forwarding(Callable(), w._can_drop_gem.bind(slot), w._drop_gem.bind(slot))
	return box
