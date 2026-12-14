class_name ThemeDgDoorUi
extends RefCounted
## Janela da porta da Masmorra Temática (modo "theme_dg_door" do npc_ui; GDD design/gdd/masmorras-tematicas.md §3.7/§5).
## Abre ao andar no portal `tdg_<curto>` (Events.theme_dg_door) ou com a tecla de interagir perto dele (Hud `tdg_door`).
## Só apresentação: lê `Sim.theme_dg_info` / `theme_dg_open_error` e pede `Sim.theme_dg_open(p, id, dif)`; a dificuldade escolhida fica em `pick`.
## Mostra o nome, o ato, "Recomendado: nível X–Y", Normal/Heroica (trancada = motivo) e "Entrar". Testes trocam a fonte por `src`.

const OPEN_COLOR := Color(0.6, 1.0, 0.6)
const LOCKED := Color(0.55, 0.53, 0.58)
const HEROIC_COLOR := Color(1.0, 0.62, 0.35)
const ERR_COLOR := Color(1.0, 0.6, 0.5)
static var src: Object = null          # fonte da sim (null = Sim)
static var id := ""                    # masmorra da porta aberta
static var sel := "normal"             # dificuldade marcada
static var pick := {}                  # id da masmorra -> última dificuldade com que entrou (fora do save; como RiftUi.pick)
static var msg := ""

static func _api() -> Object:
	return src if src != null else Sim

static func api(m: String, args: Array = [], fallback: Variant = null) -> Variant:
	var o := _api()
	if o == null or not o.has_method(m):
		return fallback
	return o.callv(m, args)

static func _player() -> SimEntity:
	var o := _api()
	var p: Variant = o.get("player") if o != null else null
	return p as SimEntity if p is SimEntity else null

static func info_of(p: SimEntity, i: String) -> Dictionary:
	var v: Variant = api("theme_dg_info", [p, i], {})
	return v if v is Dictionary else {}

## Aviso no chão: "[F] Porta: Mosteiro do Pico Gelado".
static func prompt_text(i: String, key: String) -> String:
	return "[%s] Porta: %s" % [key, str((MapsCatalog.THEME_DUNGEONS.get(i, {}) as Dictionary).get("name", i))]

static func diff_row(info: Dictionary, did: String) -> Dictionary:
	for d: Dictionary in info.get("difficulties", []):
		if str(d.get("id", "")) == did:
			return d
	return {}

## Por que "Entrar" está apagado ("" = entra).
static func enter_error(p: SimEntity, info: Dictionary) -> String:
	var d := diff_row(info, sel)
	if d.is_empty():
		return "Escolha a dificuldade."
	if not bool(d.get("open", false)):
		return str(d.get("reason", "Trancada."))
	return str(api("theme_dg_open_error", [p, str(info.get("id", id)), sel], ""))

## Motivo da trava: "Heroica: <motivo>", sem repetir o nome quando a sim já o põe na frente.
static func reason_text(d: Dictionary) -> String:
	var nm := str(d.get("name", ""))
	var r := str(d.get("reason", ""))
	return r if r.begins_with(nm) else "%s: %s" % [nm, r]

## Abre a janela de `i` (marca a última dificuldade escolhida nela).
static func reset_for(i: String, info: Dictionary) -> void:
	id = i
	msg = ""
	sel = str(pick.get(i, "normal"))
	if not bool(diff_row(info, sel).get("open", false)):
		sel = "normal"

static func build(ui, body: VBoxContainer) -> void:
	var p := _player()
	var info := info_of(p, id)
	if info.is_empty() or str(info.get("error", "")) != "":
		body.add_child(UiKit.para(str(info.get("error", "Masmorra desconhecida.")), 13, ERR_COLOR))
		_footer(ui, body)
		return
	var head := HBoxContainer.new()
	body.add_child(head)
	var t := UiKit.label(str(info.get("name", id)), 17, UiKit.GOLD)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(t)
	head.add_child(UiKit.label("Ato %s" % RaidDoorUi._roman(int(info.get("act", 0))), 13, UiKit.MUTED))
	body.add_child(UiKit.label(str(info.get("recommended", "")), 14, OPEN_COLOR))
	body.add_child(UiKit.para("Três alas em qualquer ordem; %d delas abrem o Selo do Salão. Instância só do seu grupo." % Balance.THEME_DG_SEAL_WINGS, 12, UiKit.MUTED))
	if bool(info.get("secret_found", false)):
		body.add_child(UiKit.label("Passagem secreta já encontrada ✔", 12, UiKit.GOLD))
	body.add_child(UiKit.hsep())
	body.add_child(UiKit.label("Dificuldade", 14, UiKit.GOLD))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	body.add_child(row)
	for d: Dictionary in info.get("difficulties", []):
		var did := str(d.get("id", ""))
		var txt := str(d.get("name", did)) + (" ✔" if bool(d.get("cleared", false)) else "")
		var bt := UiKit.button(txt, func(): sel = did; msg = ""; ui._rebuild(), 130)
		bt.toggle_mode = true
		bt.button_pressed = did == sel
		bt.disabled = not bool(d.get("open", false))
		bt.tooltip_text = str(d.get("reason", ""))
		bt.set_meta("tdg_diff", did)
		row.add_child(bt)
	for d: Dictionary in info.get("difficulties", []):
		if not bool(d.get("open", false)):
			var why := UiKit.para(reason_text(d), 12, LOCKED)
			why.set_meta("tdg_reason", str(d.get("id", "")))
			body.add_child(why)
	if sel == "heroic":
		body.add_child(UiKit.para("Heroica: todo monstro vira o eco do nível %d; o final dá lendário do 60 +%d." % [Balance.THEME_DG_HEROIC_LEVEL,
			Balance.THEME_DG_HEROIC_PLUS], 12, HEROIC_COLOR))
	body.add_child(UiKit.hsep())
	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 8)
	body.add_child(btns)
	var why_in := enter_error(p, info)
	var be := UiKit.button("Entrar", func(): _enter(ui), 130)
	be.disabled = why_in != ""
	be.tooltip_text = why_in
	be.set_meta("tdg_enter", sel)
	btns.add_child(be)
	btns.add_child(UiKit.button("Fechar", ui.close, 100))
	if why_in != "" and bool(diff_row(info, sel).get("open", false)):
		btns.add_child(UiKit.label(why_in, 12, ERR_COLOR))
	if msg != "":
		body.add_child(UiKit.para(msg, 12, ERR_COLOR))

static func _footer(ui, body: VBoxContainer) -> void:
	body.add_child(UiKit.hsep())
	body.add_child(UiKit.button("Fechar", ui.close, 100))

static func _enter(ui) -> void:
	if MapsCatalog.is_theme_dg(id) and sel in Balance.THEME_DG_DIFFICULTIES:
		pick[id] = sel
	msg = str(api("theme_dg_open", [_player(), id, sel], "Não deu para abrir."))
	if msg == "":
		ui.close()
		return
	ui._rebuild()
