class_name ArenaPvpUi
extends RefCounted
## Janela do Mestre da Arena (modo "pvp" do npc_ui; design/gdd/arenas-pvp.md §3.1/§3.6/§3.7). Só apresentação: lê
## `Sim.pvp_status/pvp_table` e pede `Sim.pvp_enter/pvp_shop_buy`. Abas: "queue" (formatos, classificação, temporada),
## "table" (classificação) e "shop" (Insígnias). Testes trocam a fonte por `src`.

const COL := Color(0.85, 0.62, 0.3)
static var src: Object = null
static var msg := ""
static var msg_ok := false
static var tab := "queue"
static var fmt := "1x1"

static func _api() -> Object:
	return src if src != null else Sim

static func api(m: String, args: Array = [], fallback: Variant = null) -> Variant:
	var o := _api()
	if o == null or not o.has_method(m):
		return fallback
	return o.callv(m, args)

## "1h 05min" a partir de s.
static func hours_text(s: float) -> String:
	var m := int(s / 60.0)
	return "%dh %02dmin" % [m / 60, m % 60]

static func build(ui, body: VBoxContainer) -> void:
	var st: Variant = api("pvp_status", [], {})
	var info: Dictionary = st if st is Dictionary else {}
	body.add_child(UiKit.label("Arena", 16, COL))
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	body.add_child(tabs)
	for t in [["queue", "Lutar"], ["table", "Classificação"], ["shop", "Loja"]]:
		var b := UiKit.button(str(t[1]), func(): ArenaPvpUi.tab = str(t[0]); ArenaPvpUi.msg = ""; ui._rebuild(), 120)
		b.disabled = tab == str(t[0])
		tabs.add_child(b)
	body.add_child(UiKit.label("Insígnias: %d   ·   %dª Temporada (fecha em %s)" % [int(info.get("insignias", 0)), int(info.get("season", 1)),
		hours_text(float(info.get("season_left", 0.0)))], 13, UiKit.TEXT))
	match tab:
		"table": _table(ui, body)
		"shop": _shop(ui, body, info)
		_: _queue(ui, body, info)
	if msg != "":
		body.add_child(UiKit.label(msg, 13, Color(0.5, 1.0, 0.6) if msg_ok else Color(1.0, 0.5, 0.45)))

static func _queue(ui, body: VBoxContainer, info: Dictionary) -> void:
	body.add_child(UiKit.para("Lutas contra times de bots do nível %d, cada um com o que tem. Dano e cura x%.1f, controle rende menos a cada repetição, %d poções por luta, o círculo fecha depois de %d s. Vitória %d Insígnias, derrota %d (metade depois da %dª luta do dia)." % [
		Balance.PVP_MIN_LEVEL, Balance.PVP_DMG_MULT, Balance.ARENA_PVP_POTIONS, int(Balance.ARENA_PVP_SHRINK_S), Balance.PVP_COIN_WIN,
		Balance.PVP_COIN_LOSS, Balance.PVP_COIN_DAILY_FULL], 12, UiKit.MUTED))
	var rating: Dictionary = info.get("rating", {})
	var peak: Dictionary = info.get("peak", {})
	for f in Balance.PVP_FORMATS:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		body.add_child(row)
		var r := int(rating.get(f, Balance.PVP_RATING_START))
		row.add_child(UiKit.label("%s   %d (%s)   pico %d" % [f, r, ArenaPvpSystem.tier_of(r), int(peak.get(f, r))], 14, UiKit.TEXT))
		var err := str(api("pvp_enter_error", [f], ""))
		var b := UiKit.button("Entrar", _enter.bind(ui, f), 100)
		b.disabled = err != ""
		b.tooltip_text = err
		row.add_child(b)
	body.add_child(UiKit.label("Lutas %d · vitórias %d · derrotas %d · hoje %d" % [int(info.get("fights", 0)), int(info.get("wins", 0)),
		int(info.get("losses", 0)), int(info.get("today", 0))], 12, UiKit.MUTED))
	var last: Dictionary = info.get("last", {})
	if not last.is_empty():
		body.add_child(UiKit.label("Última: %s %s em %d s, %+d (%d), +%d Insígnias" % [str(last.get("format", "")), result_text(str(last.get("result", ""))),
			int(float(last.get("time", 0.0))), int(last.get("delta", 0)), int(last.get("rating", 0)), int(last.get("coins", 0))], 12, UiKit.TEXT))

static func result_text(r: String) -> String:
	match r:
		"A": return "vitória"
		"draw": return "empate (derrota)"
		"left": return "abandono"
	return "derrota"

static func _enter(ui, f: String) -> void:
	var err := str(api("pvp_enter", [f], "Indisponível."))
	msg = err
	msg_ok = err == ""
	if err == "":
		ui.close()
	else:
		ui._rebuild()

static func _table(ui, body: VBoxContainer) -> void:
	var tf := HBoxContainer.new()
	body.add_child(tf)
	for f in Balance.PVP_FORMATS:
		var b := UiKit.button(f, func(): ArenaPvpUi.fmt = f; ui._rebuild(), 70)
		b.disabled = fmt == f
		tf.add_child(b)
	var rows: Variant = api("pvp_table", [fmt], [])
	var i := 0
	for r in (rows as Array if rows is Array else []):
		i += 1
		var c: Color = COL if bool(r.get("you", false)) else UiKit.TEXT
		body.add_child(UiKit.label("%2d. %s  %d  %s  %s" % [i, str(r["name"]), int(r["rating"]), str(r["tier"]), str(r.get("guild", ""))], 13, c))

static func _shop(ui, body: VBoxContainer, info: Dictionary) -> void:
	body.add_child(UiKit.label("Melhor faixa: %s" % (str(info.get("best", "")) if str(info.get("best", "")) != "" else "nenhuma"), 12, UiKit.MUTED))
	for id in Balance.PVP_SHOP:
		var it: Dictionary = Balance.PVP_SHOP[id]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		body.add_child(row)
		row.add_child(UiKit.label("%s — %d Insígnias%s" % [shop_name(it), int(it["cost"]), (" (faixa %s)" % it["tier"]) if str(it.get("tier", "")) != "" else ""], 13, UiKit.TEXT))
		var err := str(api("pvp_shop_error", [id], ""))
		var b := UiKit.button("Comprar", _buy.bind(ui, str(id)), 100)
		b.disabled = err != ""
		b.tooltip_text = err
		row.add_child(b)

static func shop_name(it: Dictionary) -> String:
	match str(it["kind"]):
		"title": return "Título \"%s\"" % str(it["title"])
		"mount": return "Montaria: %s" % str(Balance.MOUNT_KINDS.get(str(it["mount"]), {}).get("name", it["mount"]))
	var d: ItemDef = GameData.items.get(str(it["item"]))
	return "%s x%d" % [d.name if d else str(it["item"]), int(it.get("count", 1))]

static func _buy(ui, id: String) -> void:
	var err := str(api("pvp_shop_buy", [id], "Indisponível."))
	msg = "Comprado." if err == "" else err
	msg_ok = err == ""
	ui._rebuild()
