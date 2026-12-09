class_name VaultUi
extends RefCounted
## Janela do Cofre da Concórdia (modo "vault" do npc_ui, aberta pelo Mestre das Fendas; GDD fim-de-jogo-60-masmorras-raides §6, M2).
## Só apresentação: lê `Sim.vault_info` e pede `Sim.vault_claim/vault_claim_error`. Testes trocam a fonte por `src` (como o AuctionUi).
## Mostra as marcas em gomos N/8, o melhor +N e de onde veio; aberto, as 3 peças (ícone, nome, +N) com "Escolher" em cada uma.

const JADE := Color(0.25, 1.0, 0.6)
const PIP_OFF := Color(0.22, 0.26, 0.3)
const PIP_W := 26
const PIP_H := 14
const ICON := 48
static var src: Object = null          # fonte da sim (null = Sim); o teste põe uma sim falsa
static var msg := ""
static var msg_ok := false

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

static func _info() -> Dictionary:
	var v: Variant = api("vault_info", [_player()], {})
	return v if v is Dictionary else {}

## Texto do contador: "3/8".
static func count_text(info: Dictionary) -> String:
	return "%d/%d" % [mini(int(info.get("marks", 0)), int(info.get("every", Balance.VAULT_EVERY))), int(info.get("every", Balance.VAULT_EVERY))]

## Linha do melhor +N: "Melhor marca: +3 (Arena Eterna · Heroica)"; sem marca, o aviso de como ganhar.
static func best_text(info: Dictionary) -> String:
	if int(info.get("marks", 0)) <= 0:
		return "Nenhuma marca ainda."
	return "Melhor marca: +%d (%s)%s" % [int(info.get("best_plus", 0)), str(info.get("source", "")), " · peça Ancestral" if bool(info.get("ancestral", false)) else ""]

static func build(ui, body: VBoxContainer) -> void:
	var info := _info()
	var every := int(info.get("every", Balance.VAULT_EVERY))
	var marks := int(info.get("marks", 0))
	body.add_child(UiKit.label("Cofre da Concórdia", 16, JADE))
	if not bool(info.get("open", false)):        # aberto: as 3 peças ocupam o lugar da explicação (os botões cabem sem rolar)
		body.add_child(UiKit.para("Cada masmorra Heroica ou Mítica vencida (e ala de raide) vale 1 marca. Com %d marcas o Cofre abre: escolha 1 de %d peças da sua build no melhor +N das marcas, de preferência nas posições que você ainda não tem." % [every, Balance.VAULT_CHOICES], 12, UiKit.MUTED))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	body.add_child(row)
	for i in every:
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(PIP_W, PIP_H)
		pip.color = JADE if i < marks else PIP_OFF
		pip.set_meta("vault_pip", i < marks)      # testes contam os gomos acesos
		row.add_child(pip)
	row.add_child(UiKit.label("  " + count_text(info), 15, JADE))
	body.add_child(UiKit.label(best_text(info), 13, UiKit.GOLD))
	if int(info.get("carry", 0)) > 0:
		body.add_child(UiKit.para("Guardadas para o próximo Cofre: %d." % int(info.get("carry", 0)), 12, UiKit.MUTED))
	body.add_child(UiKit.hsep())
	if bool(info.get("open", false)):
		body.add_child(UiKit.label("O Cofre está aberto: escolha 1 peça.", 14, JADE))
		var rows: Array = info.get("choices", [])
		if rows.is_empty():
			body.add_child(UiKit.para("Nenhuma peça para a sua build.", 12))
		for i in rows.size():
			_choice_row(ui, body, rows[i], i)
	else:
		body.add_child(UiKit.para("Faltam %d marcas para abrir." % maxi(0, every - marks), 12))
	if msg != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para(msg, 12, Color(0.6, 1.0, 0.6) if msg_ok else Color(1.0, 0.6, 0.5)))
	body.add_child(UiKit.hsep())
	var back := HBoxContainer.new()
	body.add_child(back)
	back.add_child(UiKit.button("Voltar", func(): msg = ""; ui.mode = "dialog"; ui._rebuild(), 110))
	back.add_child(UiKit.button("Fechar", ui.close, 100))

static func _choice_row(ui, body: VBoxContainer, r: Dictionary, i: int) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	body.add_child(h)
	var it: ItemDef = GameData.items.get(str(r.get("id", "")))
	if it != null:
		var ic := UiKit.item_icon(it, ICON)
		ic.tooltip_text = UiKit.item_tooltip(it)
		h.add_child(ic)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	v.add_child(UiKit.label(str(r.get("name", "")), 14, UiKit.rarity_color(int(r.get("rarity", 4)))))
	v.add_child(UiKit.label("+%d · %s" % [int(r.get("plus", 0)), UiKit.slot_name(int(r.get("slot", 0)))], 12, UiKit.GOLD))
	var why: Variant = api("vault_claim_error", [_player(), i], "")
	var b := UiKit.button("Escolher", func(): _claim(ui, i), 100)
	b.disabled = str(why) != ""
	b.tooltip_text = str(why)
	h.add_child(b)

static func _claim(ui, i: int) -> void:
	var p := _player()
	msg = str(api("vault_claim_error", [p, i], ""))
	msg_ok = false
	if msg == "":
		var iid := str(api("vault_claim", [p, i], ""))
		if iid != "":
			var it: ItemDef = GameData.items.get(iid)
			msg = "Você pegou %s." % (it.name if it != null else iid)
			msg_ok = true
			if src == null:
				Sfx.ui("ancestral_buy")
	ui._rebuild()
