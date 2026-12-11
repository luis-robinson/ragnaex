class_name LapidaryUi
extends RefCounted
## Bancada do Lapidário (modo `lapidary` do npc_ui; GDD profissoes.md §3.3-§3.4): lapidar pedra bruta, juntar 3 gemas iguais
## e tirar gemas dos engastes (ouro × tier). Só apresentação: quem decide é a sim (Sim.gem_cut / Sim.gem_remove).

static var msg := ""          # resultado da última ação (linha de cima)
static var rows := {}         # id da receita -> botão "Lapidar" (testes e revisão)
const ICON := 40

static func build(ui, body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	rows.clear()
	ui.win.custom_minimum_size = Vector2(760, 480)
	ui._scroll.custom_minimum_size = Vector2(730, 430)
	body.add_child(UiKit.label("Ouro: %d   ·   Lapidação %d   ·   Mineração %d" % [p.gold, ProfessionSystem.level(p, GemSystem.PROF),
		ProfessionSystem.level(p, MiningSystem.PROF)], 14, UiKit.GOLD))
	body.add_child(UiKit.para("Pedra bruta + ouro vira gema. %d gemas iguais viram uma do tier seguinte. Encaixe na sua ficha (%s), arrastando a gema para o engaste." % [
		Balance.GEM_UPGRADE_COUNT, KeyBindings.label("ui_character")], 11, UiKit.MUTED))
	if msg != "":
		body.add_child(UiKit.para(msg, 12, Color(1.0, 0.85, 0.5)))
	body.add_child(UiKit.hsep())
	body.add_child(UiKit.label("Lapidar", 14, UiKit.GOLD))
	var shown := 0
	for r: RecipeDef in GemSystem.lapidary_recipes():
		var have := false
		for iid in r.ingredients:
			have = have or p.has_item(iid)
		if not have:
			continue
		body.add_child(_recipe_row(ui, p, r))
		shown += 1
	if shown == 0:
		body.add_child(UiKit.para("Nenhuma pedra bruta ou gema na bolsa. Mineração: F perto de um veio (pedra bruta sai às vezes, mais nos veios ricos que brilham).", 12, UiKit.MUTED))
	body.add_child(UiKit.hsep())
	body.add_child(UiKit.label("Tirar gemas dos engastes", 14, UiKit.GOLD))
	var any := false
	for slot in GemSystem.SLOTS:
		var g: Array = Sim.gem_list(p, slot)
		if g.is_empty():
			continue
		any = true
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		body.add_child(line)
		var sl := UiKit.label("%s (%d/%d)" % [UiKit.slot_name(slot), mini(g.size(), Sim.gem_sockets(p, slot)), Sim.gem_sockets(p, slot)], 12)
		sl.custom_minimum_size.x = 150
		line.add_child(sl)
		for i in g.size():
			var it: ItemDef = GameData.items.get(str(g[i]))
			if it == null:
				continue
			var on: bool = i < Sim.gem_sockets(p, slot)
			var ic := UiKit.item_icon(it, 28)
			ic.modulate = Color.WHITE if on else Color(1, 1, 1, 0.4)
			line.add_child(ic)
			var cost := Sim.gem_remove_cost(p, slot, i)
			var b := UiKit.button("Tirar (%d)" % cost, _on_remove.bind(ui, slot, i), 96)
			var err := _remove_error(p, slot, i)
			b.disabled = err != ""
			b.tooltip_text = "%s%s\n%s" % [it.name, "" if on else " (inativa: a peça vestida tem menos engastes)", err if err != "" else "Volta para a bolsa por %d ouro" % cost]
			line.add_child(b)
	if not any:
		body.add_child(UiKit.para("Nenhuma gema engastada.", 12, UiKit.MUTED))

static func _recipe_row(ui, p: SimEntity, r: RecipeDef) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var it: ItemDef = GameData.items[r.result_item]
	row.add_child(UiKit.item_icon(it, ICON))
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(v)
	v.add_child(UiKit.label(it.name, 13, UiKit.rarity_color(it.rarity)))
	var parts: Array = []
	for iid in r.ingredients:
		parts.append("%s %d/%d" % [GameData.items[iid].name, int(p.inventory.get(iid, 0)), int(r.ingredients[iid])])
	v.add_child(UiKit.para("%s  ·  %d ouro  ·  Lapidação %d" % [", ".join(parts), r.gold_cost, GemSystem.recipe_prof(r)], 11, UiKit.MUTED))
	var b := UiKit.button("Lapidar" if r.id.begins_with("rec_gem_") else "Juntar", _on_cut.bind(ui, r.id), 100)
	var err := _cut_error(p, r.id)
	b.disabled = err != ""
	b.tooltip_text = err if err != "" else UiKit.item_tooltip(it)
	row.add_child(b)
	rows[r.id] = b
	return row

static var free := false      # só dev (--gems_shot): sem exigir o Lapidário por perto

static func _cut_error(p: SimEntity, rid: String) -> String:
	return GemSystem.cut_error(Sim, p, rid, true) if free else Sim.gem_cut_error(p, rid)

static func _remove_error(p: SimEntity, slot: int, i: int) -> String:
	return GemSystem.remove_error(Sim, p, slot, i, true) if free else Sim.gem_remove_error(p, slot, i)

static func _on_cut(ui, rid: String) -> void:
	var err := GemSystem.cut(Sim, Sim.player, rid, true) if free else Sim.gem_cut(Sim.player, rid)
	msg = err if err != "" else "Pronto: %s" % GameData.items[GameData.recipes[rid].result_item].name
	ui._rebuild()

static func _on_remove(ui, slot: int, i: int) -> void:
	var err := GemSystem.remove(Sim, Sim.player, slot, i, true) if free else Sim.gem_remove(Sim.player, slot, i)
	msg = err if err != "" else "Gema de volta na bolsa"
	ui._rebuild()
