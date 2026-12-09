class_name AncestralUi
extends RefCounted
## Janela do Mestre das Fendas (modo "ancestral" do npc_ui; GDD fim-de-jogo-60 §4/§6, pacote E5). Só apresentação: lê
## `Sim.ancestral_offer/ancestral_price/ancestral_buy_error/ancestral_plus_*` e pede `Sim.ancestral_buy/ancestral_plus/rift_key_buy`.
## Abas: "shop" (peças por build + Chave da Fenda) e "plus" (aprimorar peça Ancestral vestida ou na bolsa, só com Marcas).

const JADE := Color(0.25, 1.0, 0.6)
static var tab := "shop"
static var msg := ""

static func build(ui, body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var mk := int(p.inventory.get(Balance.ANCESTRAL_MARK, 0))
	body.add_child(UiKit.label("Marcas da Fenda: %d" % mk, 15, JADE))
	var tabs := HBoxContainer.new()
	body.add_child(tabs)
	var b1 := UiKit.button("Sets Ancestrais", func(): tab = "shop"; msg = ""; ui._rebuild(), 150)
	b1.disabled = tab == "shop"
	tabs.add_child(b1)
	var b2 := UiKit.button("Aprimorar", func(): tab = "plus"; msg = ""; ui._rebuild(), 120)
	b2.disabled = tab == "plus"
	tabs.add_child(b2)
	tabs.add_child(UiKit.button("Cofre da Concórdia", func(): VaultUi.msg = ""; ui.mode = "vault"; ui._rebuild(), 180))     # M2: Cofre (VaultUi)
	body.add_child(UiKit.hsep())
	if tab == "plus":
		_plus(ui, p, body)
	else:
		_shop(ui, p, body)
	if msg != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para(msg, 12, Color(1.0, 0.6, 0.5)))
	body.add_child(UiKit.hsep())
	var back := HBoxContainer.new()
	body.add_child(back)
	back.add_child(UiKit.button("Voltar", func(): msg = ""; ui.mode = "dialog"; ui._rebuild(), 110))
	back.add_child(UiKit.button("Fechar", ui.close, 100))

static func _shop(ui, p: SimEntity, body: VBoxContainer) -> void:
	body.add_child(UiKit.para("Armadura %d Marcas · arma %d Marcas. 2 peças: +%% na stat da build · 4: a skill-assinatura muda · 5: dano e cura ×%s e um efeito próprio." % [
		Balance.ANCESTRAL_PRICE_ARMOR, Balance.ANCESTRAL_PRICE_WEAPON, str(Balance.ANCESTRAL_5PC_MULT).replace(".", ",")], 12, UiKit.MUTED))
	var shown := {}
	for iid in Sim.ancestral_offer(p):
		var it: ItemDef = GameData.items[iid]
		if not shown.has(it.set_id):
			shown[it.set_id] = true
			var sd: SetDef = GameData.sets[it.set_id]
			var bid := sd.build_of()
			body.add_child(UiKit.label(sd.name, 14, JADE))
			body.add_child(UiKit.para("4: %s.  5: %s." % [GearCatalog.ancestral_text(bid, "sig"), GearCatalog.ancestral_text(bid, "hook")], 11, UiKit.MUTED))
		var h := HBoxContainer.new()
		body.add_child(h)
		var nm := UiKit.label(it.name, 13, UiKit.rarity_color(it.rarity))
		nm.custom_minimum_size = Vector2(300, 0)
		nm.tooltip_text = it.description
		h.add_child(nm)
		h.add_child(UiKit.label("%d Marcas" % Sim.ancestral_price(it), 12, UiKit.GOLD))
		var why: String = Sim.ancestral_buy_error(p, iid)
		var bb := UiKit.button("Trocar", func(): _buy(ui, p, iid), 90)
		bb.disabled = why != ""
		bb.tooltip_text = why
		h.add_child(bb)
	body.add_child(UiKit.hsep())
	var kh := HBoxContainer.new()
	body.add_child(kh)
	kh.add_child(UiKit.label("Chave da Fenda (você tem %d)" % int(p.inventory.get("rift_key", 0)), 13, JADE))
	kh.add_child(UiKit.label("%d Marcas" % Balance.RIFT_KEY_PRICE, 12, UiKit.GOLD))
	var kwhy: String = Sim.rift_key_buy_error(p)
	var kb := UiKit.button("Comprar", func(): _key(ui, p), 90)
	kb.disabled = kwhy != ""
	kb.tooltip_text = kwhy
	kh.add_child(kb)

static func _buy(ui, p: SimEntity, iid: String) -> void:
	msg = Sim.ancestral_buy_error(p, iid)
	if Sim.ancestral_buy(p, iid):
		Sfx.ui("ancestral_buy")
	ui._rebuild()

static func _forge(ui, p: SimEntity, iid: String, sl: int) -> void:
	msg = Sim.ancestral_plus_error(p, iid, sl)
	if msg == "" and Sim.ancestral_plus(p, iid, sl) != null:
		Sfx.ui("ancestral_forge")
	ui._rebuild()

static func _key(ui, p: SimEntity) -> void:
	if Sim.rift_key_buy_error(p) == "" and Sim.rift_key_buy(p):
		Sfx.ui("coins")
	ui._rebuild()

## Peças Ancestrais do jogador: vestidas (slot) e na bolsa (-1).
static func owned(p: SimEntity) -> Array:
	var out: Array = []
	for sl in UiKit.EQUIP_SLOTS:
		var it: ItemDef = p.equipment.get(sl)
		if it and it.is_ancestral():
			out.append({"it": it, "slot": int(sl)})
	for iid in p.inventory:
		var bit: ItemDef = GameData.items.get(iid)
		if bit and bit.is_ancestral():
			out.append({"it": bit, "slot": -1})
	return out

static func _plus(ui, p: SimEntity, body: VBoxContainer) -> void:
	body.add_child(UiKit.para("Peça Ancestral sobe de +1 a +%d só com Marcas da Fenda. Nunca quebra." % Balance.PLUS_MAX, 12, UiKit.MUTED))
	var rows := owned(p)
	if rows.is_empty():
		body.add_child(UiKit.para("Você não tem peça Ancestral.", 12))
	for r: Dictionary in rows:
		var it: ItemDef = r["it"]
		var sl: int = r["slot"]
		var h := HBoxContainer.new()
		body.add_child(h)
		var nm := UiKit.label("%s%s" % [it.name, "  (vestida)" if sl >= 0 else ""], 13, UiKit.rarity_color(it.rarity))
		nm.custom_minimum_size = Vector2(320, 0)
		h.add_child(nm)
		var c: int = Sim.ancestral_plus_cost(it.plus)
		h.add_child(UiKit.label("+%d: %d Marcas" % [it.plus + 1, c] if c >= 0 else "máximo", 12, UiKit.GOLD))
		var why: String = Sim.ancestral_plus_error(p, it.id, sl)
		var iid := it.id
		var pb := UiKit.button("Aprimorar", func(): _forge(ui, p, iid, sl), 100)
		pb.disabled = why != ""
		pb.tooltip_text = why
		h.add_child(pb)
