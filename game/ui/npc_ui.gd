extends Control
## Diálogo de NPC: falas, aceitar/entregar quests, loja (mercador) e crafting (ferreiro/alquimista).

var hud
var win: PanelContainer = null
var npc_id := ""
var npc: Dictionary = {}
var mode := "dialog"   # dialog | shop | craft | enhance | storage | relic | trainer | hunt | auction | rift | vault | raid_door | lapidary
var craft_panel: CraftPanel       # forja/caldeirão (game/ui/craft_panel.gd)
var refine_panel: RefinePanel     # refino (game/ui/refine_panel.gd)
var hold_refresh := false         # lote da forja/refino: reconstrói uma vez só no fim
var force_compact := false        # só dev (--npc_compact): forja/refino em uma coluna

func _init() -> void:
	craft_panel = CraftPanel.new(self)
	refine_panel = RefinePanel.new(self)

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Events.item_gained.connect(func(id, _i, _c): _refresh_if_mine(id))      # só o que é do jogador (bots pegam itens o tempo todo)
	Events.item_removed.connect(func(id, _i, _c): _refresh_if_mine(id))
	Events.quest_completed.connect(func(id, _q): _refresh_if_mine(id))
	Events.mastery_changed.connect(func(id, _s, _l): _refresh_if_mine(id))   # rank subiu (Mestre de Skills)
	Events.auction_changed.connect(_on_auction_changed)                     # Leiloeiro: pulso/compra/venda mexeu no mercado
	Events.raid_changed.connect(_on_raid_changed)                           # porta da raide: abriu/caiu chefe/recomeçou
	Events.theme_dg_door.connect(_on_theme_dg_door)                         # Masmorra Temática: andou no portal

func _process(_delta: float) -> void:
	if win != null and npc_id != "":
		Sim.hold_npc(npc_id)          # conversando: o morador não sai andando
	if win != null and mode == "auction" and AuctionUi.pending and AuctionUi.typing_in(win) == null \
			and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_rebuild()                    # pulso do leilão que esperou o campo perder o foco (mouse solto: não engole o clique)

func is_open() -> bool:
	return win != null

func _refresh_if_mine(entity_id: int) -> void:
	if Sim.player and entity_id == Sim.player.id:
		_refresh_if_open()

func _on_raid_changed(_state: String) -> void:
	if mode == "raid_door":
		_refresh_if_open()

func _on_theme_dg_door(id: String) -> void:
	if not is_open():
		open_theme_dg_door(id)

## Porta da Masmorra Temática (ThemeDgDoorUi): sem NPC; portal ou tecla de interagir perto dele.
func open_theme_dg_door(id: String) -> void:
	npc_id = ""
	var info := ThemeDgDoorUi.info_of(Sim.player, id)
	npc = {"name": "Porta · %s" % str(info.get("name", id))}
	mode = "theme_dg_door"
	ThemeDgDoorUi.reset_for(id, info)
	hud.windows_script.close_all()
	_rebuild()
	hud._update_blocking()

func _on_auction_changed() -> void:
	if mode == "auction":
		_refresh_if_open()

func _refresh_if_open() -> void:
	if win and mode != "dialog" and not hold_refresh:
		if mode == "auction" and AuctionUi.defer_refresh(win):
			return                    # digitando preço/busca: só os rótulos mudam agora
		_rebuild()

func open(id: String) -> void:
	npc_id = id
	npc = {}
	for mid in GameData.maps:
		for n in GameData.maps[mid].npcs:
			if n["id"] == id:
				npc = n
	if npc.is_empty():
		return
	mode = "dialog"
	QuestSystem.on_talk(Sim.player, id)
	hud.windows_script.close_all()
	_rebuild()

## Porta da raide (RaidDoorUi): janela sem NPC, aberta pela tecla de interagir perto do portal de entrada (Hud).
func open_raid_door(raid: String) -> void:
	npc_id = ""
	var info := RaidDoorUi.info_of(Sim.player, raid)
	npc = {"name": "Porta da raide · %s" % str(info.get("name", raid))}
	mode = "raid_door"
	RaidDoorUi.raid = raid
	RaidDoorUi.msg = ""
	RaidDoorUi.confirm_reset = ""
	hud.windows_script.close_all()
	_rebuild()
	hud._update_blocking()

func close() -> void:
	if win:
		win.queue_free()
		win = null
	hud._update_blocking()

var _scroll: ScrollContainer = null
var _scroll_mode := ""
var _scroll_pending := 0             # rolagem a devolver na lista nova (enquanto ela não tem altura)

func _rebuild() -> void:
	var keep := 0                      # mesma tela (ex.: craftou algo): volta para onde estava a rolagem
	if _scroll and is_instance_valid(_scroll) and _scroll_mode == mode:
		# a troca refaz a janela e o aviso de bolsa refaz de novo no mesmo quadro: a 2ª vez lê a lista nova (ainda em 0)
		keep = maxi(_scroll.scroll_vertical, _scroll_pending)
	_scroll_pending = 0
	if win:
		win.queue_free()
	var compact := _is_compact()
	win = UiKit.panel(Color(UiKit.BG, 0.97))     # quase opaco: placas de nome do mundo não vazam pelo painel
	win.custom_minimum_size = Vector2(680, 0 if compact else 320)
	add_child(win)
	move_to_front()                            # acima dos avisos de item pego / dicas do HUD (irmãos no mesmo root)
	var v := VBoxContainer.new()
	win.add_child(v)
	var header := HBoxContainer.new()
	v.add_child(header)
	var t := UiKit.title(npc.get("name", "NPC"))
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(t)
	header.add_child(UiKit.button("✕ (Esc)", close))
	var scroll := ScrollContainer.new()
	_scroll = scroll
	_scroll_mode = mode
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size = Vector2(650, 0 if compact else 340)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(body)
	match mode:
		"dialog": _dialog(body)
		"shop": _shop(body)
		"craft": _craft(body)
		"enhance": _enhance(body)
		"storage": _storage(body)
		"relic": _relic(body)
		"trainer": _trainer(body)
		"hunt": MvpUi.hunt_panel(self, body)
		"auction": AuctionUi.build(self, body)
		"rift": RiftUi.build(self, body)
		"ancestral": AncestralUi.build(self, body)
		"vault": VaultUi.build(self, body)
		"lapidary": LapidaryUi.build(self, body)
		"pvp": ArenaPvpUi.build(self, body)
		"raid_door": RaidDoorUi.build(self, body)
		"theme_dg_door": ThemeDgDoorUi.build(self, body)
	win.reset_size()
	win.position = (get_viewport_rect().size - win.size) * 0.5
	if compact:
		win.modulate.a = 0.0                   # mede depois de um quadro (texto quebrado só tem altura com largura)
		_fit_compact.call_deferred(win, scroll, body)
	if keep > 0:
		_scroll_pending = keep
		_restore_scroll.call_deferred(_scroll, keep)      # forja/refino: _scroll é a lista da coluna da esquerda

## Diálogo curto (tratador de montarias): sem cartões de quest a janela fica do tamanho do conteúdo, até a altura
## normal da lista (340); antes eram 680×470 fixos com 70% vazio.
## Forja/refino em tela estreita: uma coluna só (detalhe embaixo da lista).
func _is_compact() -> bool:
	if mode == "craft" or mode == "enhance":
		return force_compact or (is_inside_tree() and get_viewport_rect().size.x < TWO_COLUMN_MIN_W)
	return mode == "dialog" and npc_id in Balance.MOUNT_KEEPER_NPCS

const TWO_COLUMN_MIN_W := 1100.0

func _fit_compact(w: PanelContainer, scroll: ScrollContainer, body: VBoxContainer) -> void:
	await get_tree().process_frame
	if not is_instance_valid(w) or w != win:
		return
	var cap := 560.0 if mode == "craft" or mode == "enhance" else 340.0       # forja/refino: lista curta + detalhe
	scroll.custom_minimum_size.y = minf(body.get_combined_minimum_size().y, cap)
	w.reset_size()
	w.position = (get_viewport_rect().size - w.size) * 0.5
	w.modulate.a = 1.0

func _restore_scroll(scroll: ScrollContainer, v: int) -> void:
	# a lista nova só ganha altura depois de alguns quadros (a Relicária, com ícones, levava mais de um: a rolagem
	# ficava presa em 0 e a troca voltava para o começo); tenta até a barra deixar chegar lá
	for i in range(RESTORE_SCROLL_FRAMES):
		await get_tree().process_frame
		if not is_instance_valid(scroll):
			return
		scroll.scroll_vertical = v
		if scroll.scroll_vertical >= v:
			break
	if is_instance_valid(scroll) and scroll == _scroll:
		_scroll_pending = 0

const RESTORE_SCROLL_FRAMES := 8

var relic_tab := ""           # build da aba aberta na Relicária ("shields" = escudos avulsos; "" = escolher ao abrir)
const RELIC_CELL := 50
const RELIC_ARMOR_ORDER := [ItemDef.Slot.HEAD, ItemDef.Slot.BODY, ItemDef.Slot.LEGS, ItemDef.Slot.GLOVES, ItemDef.Slot.BOOTS]

## Relicária: uma aba por build (abre na sua) e uma linha por conjunto: nome, preço, bônus e as peças em ordem fixa
## (armadura | arma, maça, mão secundária); ✓ = já tem. "Trocar o que falta" leva as peças de armadura que faltam.
## Escudos nomeados ficam numa aba à parte.
func _relic(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	win.custom_minimum_size = Vector2(760, 420)
	var coins := int(p.inventory.get("legend_coin", 0))
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 14)
	body.add_child(top)
	top.add_child(UiKit.label("✦ Moedas lendárias: %d" % coins, 16, Color(1.0, 0.65, 0.2)))
	var bb := UiKit.button("Comprar 1 moeda (%d ouro)" % Balance.LEGEND_COIN_PRICE, _on_buy_coin, 230)
	bb.disabled = p.gold < Balance.LEGEND_COIN_PRICE
	top.add_child(bb)
	top.add_child(UiKit.label("Seu ouro: %d" % p.gold, 13, UiKit.GOLD))
	var shields: Array = Sim.relic_offer(p).filter(func(i): return GameData.items[i].weapon_type == "shield" and GameData.items[i].set_id == "")
	var valid: Array = p.class_def.builds.map(func(b): return str(b["id"]))
	if not shields.is_empty():
		valid.append("shields")
	if not (relic_tab in valid):
		relic_tab = Sim.relic_default_build(p)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	body.add_child(tabs)
	for b in p.class_def.builds:
		tabs.add_child(UiKit.button(("● " if relic_tab == b["id"] else "") + str(b["name"]), _set_relic_tab.bind(str(b["id"])), 130))
	if not shields.is_empty():
		tabs.add_child(UiKit.button(("● " if relic_tab == "shields" else "") + "Escudos", _set_relic_tab.bind("shields"), 110))
	if relic_tab == "shields":
		_relic_shields(body, shields)
		return
	for lv in ItemSystem.relic_levels():
		var sd: SetDef = GameData.sets.get(GameData.set_id_for(p.class_def.id, relic_tab, lv))
		if sd:
			_relic_set_row(body, sd)
		for hsd in GameData.hybrid_sets_for(p.class_def, relic_tab, lv):     # híbridos em que a build entra (R7.1)
			_relic_set_row(body, hsd)
		var apx: SetDef = GameData.apex_set_for(p.class_def, relic_tab, lv)     # Ápice: só na aba da própria build
		if apx:
			_relic_set_row(body, apx)
		var accs: Array = GameData.legendary_accessory_pool(p.class_def, lv, relic_tab)     # acessórios lendários: fora de conjunto
		if not accs.is_empty():
			_relic_acc_row(body, accs, lv)

## Linha dos acessórios lendários da build no nível (Manto, Medalhão, Anel, Sinete; cada um troca à parte).
func _relic_acc_row(body: VBoxContainer, accs: Array, lv: int) -> void:
	var cost: int = Sim.relic_cost(GameData.items[accs[0]])
	body.add_child(UiKit.label("Nível %d — Acessórios lendários · %d moeda%s por peça (não contam no conjunto)" % [lv, cost, "s" if cost > 1 else ""], 14,
		UiKit.GOLD if Sim.player.level >= lv else Color(1.0, 0.62, 0.5)))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	body.add_child(row)
	for iid in accs:
		row.add_child(_relic_cell(GameData.items[iid], cost))

func _set_relic_tab(tab: String) -> void:
	relic_tab = tab
	_rebuild()

## Uma linha da Relicária: cabeçalho (nível, nome, preço), bônus por nº de peças, peças e o botão do conjunto.
func _relic_set_row(body: VBoxContainer, sd: SetDef) -> void:
	var p: SimEntity = Sim.player
	var cost: int = Sim.relic_cost(GameData.items[sd.armor[0]])
	var reach := p.level >= sd.level
	var mix := ""
	if sd.is_hybrid():
		mix = " · híbrido %s + %s" % [p.class_def.build_by_id(sd.pair[0]).get("name", ""), p.class_def.build_by_id(sd.pair[1]).get("name", "")]
	elif sd.is_apex():
		mix = " · Ápice %s" % p.class_def.build_by_id(sd.apex).get("name", "")
	body.add_child(UiKit.label("Nível %d — %s%s · %d moeda%s por peça" % [sd.level, sd.name, mix, cost, "s" if cost > 1 else ""], 14, UiKit.GOLD if reach else Color(1.0, 0.62, 0.5)))
	var ks := sd.bonuses.keys()
	ks.sort()
	var lines: Array = []
	for k in ks:
		lines.append("%d peças: %s" % [int(k), UiKit.set_bonus_text(sd.bonuses[k])])
	body.add_child(UiKit.para("   ".join(lines), 11, UiKit.MUTED))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	body.add_child(row)
	var armor: Array = sd.armor.duplicate()
	armor.sort_custom(func(x, y): return RELIC_ARMOR_ORDER.find(GameData.items[x].slot) < RELIC_ARMOR_ORDER.find(GameData.items[y].slot))
	for iid in armor:
		row.add_child(_relic_cell(GameData.items[iid], cost))
	var sep := Control.new()
	sep.custom_minimum_size = Vector2(14, 0)
	row.add_child(sep)
	for iid in sd.pieces + sd.alt_pieces:
		if not (iid in sd.armor):
			row.add_child(_relic_cell(GameData.items[iid], cost))
	var sep2 := Control.new()
	sep2.custom_minimum_size = Vector2(14, 0)
	row.add_child(sep2)
	var missing: Array = Sim.relic_set_missing(p, sd.id)
	var why: String = Sim.relic_set_block_reason(p, sd.id)
	var txt := "Conjunto completo ✓" if missing.is_empty() else "Trocar o que falta: %d peça%s = %d moedas" % [missing.size(), "s" if missing.size() > 1 else "", cost * missing.size()]
	var btn := UiKit.button(txt, _on_relic_set.bind(sd.id), 250)
	btn.disabled = why != ""
	btn.tooltip_text = "Só as peças de armadura (cabeça, peito, calça, luvas, botas) que você ainda não tem. A arma troca à parte." if why == "" else why.capitalize()
	btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(btn)

## Peça da Relicária: ✓ = já tem (vestida, bolsa ou depósito); escura = não dá para trocar agora (dica diz por quê).
func _relic_cell(it: ItemDef, cost: int) -> Control:
	var p: SimEntity = Sim.player
	var owned: bool = Sim.owns_item(p, it.id)
	var why: String = Sim.relic_block_reason(p, it.id)
	var cell := UiKit.icon_cell(it, RELIC_CELL, Color.WHITE if why == "" and not owned else UiKit.DIM)
	if owned:
		var ok := UiKit.label("✓", 22, Color(0.45, 1.0, 0.45))
		ok.position = Vector2(RELIC_CELL - 20, RELIC_CELL - 30)
		ok.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_child(ok)
	var hint: String = ("[color=#9f9]Você já tem esta peça · clique: trocar outra por %d moeda%s[/color]" if owned else "[color=#9f9]Clique: trocar por %d moeda%s[/color]") % [cost, "s" if cost > 1 else ""]
	if why != "":
		hint = "[color=#f99]%s[/color]" % why.capitalize()
	_tip(cell, func(): return UiKit.item_tooltip(it) + "
" + hint)
	cell.gui_input.connect(_on_relic_click.bind(it.id))
	return cell

## Aba de escudos nomeados: um grupo por nível.
func _relic_shields(body: VBoxContainer, shields: Array) -> void:
	var by_lv := {}
	for iid in shields:
		var it: ItemDef = GameData.items[iid]
		if not by_lv.has(it.level_req):
			by_lv[it.level_req] = []
		by_lv[it.level_req].append(it)
	var lvs := by_lv.keys()
	lvs.sort()
	for lv in lvs:
		var items: Array = by_lv[lv]
		items.sort_custom(func(a, b): return a.name < b.name)
		var cost: int = Sim.relic_cost(items[0])
		body.add_child(UiKit.label("Nível %d — %d moeda%s" % [lv, cost, "s" if cost > 1 else ""], 14, UiKit.GOLD if Sim.player.level >= lv else Color(1.0, 0.62, 0.5)))
		var grid := UiKit.grid(12, 4)
		body.add_child(grid)
		for it in items:
			grid.add_child(_relic_cell(it, cost))

func _on_relic_set(set_id: String) -> void:
	if Sim.relic_exchange_set(Sim.player, set_id) > 0:
		_rebuild()

func _on_buy_coin() -> void:
	if Sim.buy_legend_coin(Sim.player):
		_rebuild()

func _on_reset_pressed(b: Button) -> void:
	if b.text != "Confirmar reset?":
		b.text = "Confirmar reset?"
		return
	if Sim.reset_tree(Sim.player):
		_rebuild()

## Dica ao passar o mouse: texto pronto ou Callable que monta o texto na hora.
func _tip(c: Control, tip: Variant) -> void:
	c.mouse_entered.connect(_show_tip.bind(tip))
	c.mouse_exited.connect(_hide_tip)

func _show_tip(tip: Variant) -> void:
	if hud:              # sem HUD (painel montado no teste): sem dica
		hud.windows_script.show_tip(tip.call() if tip is Callable else str(tip))

func _hide_tip() -> void:
	if hud:
		hud.windows_script.hide_tip()

func _on_relic_click(ev: InputEvent, item_id: String) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		if Sim.relic_exchange(Sim.player, item_id):
			_rebuild()

## Depósito: bolsa à esquerda, depósito à direita. Clique leva a pilha inteira para o outro lado; Shift+clique leva 1.
func _storage(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	body.add_child(row)
	row.add_child(_store_side("Bolsa", p.inventory, true))
	row.add_child(_store_side("Depósito (%d/%d)" % [p.storage.size(), Sim.storage_capacity(p)], p.storage, false))
	body.add_child(UiKit.para("Clique: leva a pilha toda  ·  Shift+clique: leva 1  ·  equipado não entra (tire no boneco primeiro)", 11, UiKit.MUTED))
	body.add_child(storage_expand_row(p))

## Linha "Comprar +N vagas" do depósito (ou o aviso de tamanho máximo).
func storage_expand_row(p: SimEntity) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var cost := Sim.storage_expand_cost(p)
	if cost < 0:
		h.add_child(UiKit.label("Depósito no tamanho máximo (%d vagas)." % Sim.storage_capacity(p), 12, UiKit.MUTED))
		return h
	var b := UiKit.button("Comprar +%d vagas (%d ouro)" % [Balance.STORAGE_EXPANSION_SLOTS, cost], _on_storage_expand, 260)
	b.disabled = Sim.storage_expand_error(p) != ""
	h.add_child(b)
	h.add_child(UiKit.label("Ampliações: %d/%d" % [p.storage_extra, Balance.STORAGE_EXPANSION_PRICES.size()], 12, UiKit.MUTED))
	return h

func _on_storage_expand() -> void:
	if Sim.storage_expand(Sim.player):
		_rebuild()

func _store_side(title: String, items: Dictionary, from_bag: bool) -> Control:
	var v := VBoxContainer.new()
	v.add_child(UiKit.label(title, 14, UiKit.GOLD))
	var grid := UiKit.grid(7, 4)
	v.add_child(grid)
	var ids := items.keys()
	ids.sort_custom(func(a, b): return GameData.items[a].name < GameData.items[b].name)
	for iid in ids:
		var it: ItemDef = GameData.items.get(iid)
		if it == null:
			continue
		var cell := UiKit.icon_cell(it, 40)
		var n := int(items[iid])
		if n > 1:
			UiKit.corner_label(cell, str(n), 40, false)
		_tip(cell, func(): return UiKit.item_tooltip(it) + "\n[color=#9f9]x%d · clique: leva tudo · Shift: leva 1[/color]" % n)
		cell.gui_input.connect(_on_store_click.bind(str(iid), from_bag))
		grid.add_child(cell)
	for i in range(maxi(0, 21 - ids.size())):
		grid.add_child(UiKit.empty_slot(40))
	return v

func _on_store_click(ev: InputEvent, item_id: String, from_bag: bool) -> void:
	if not (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT):
		return
	var p: SimEntity = Sim.player
	var have: int = int((p.inventory if from_bag else p.storage).get(item_id, 0))
	var n: int = 1 if Input.is_key_pressed(KEY_SHIFT) else have
	var ok: bool = Sim.storage_deposit(p, item_id, n) if from_bag else Sim.storage_withdraw(p, item_id, n)
	if ok:
		_rebuild()

func _dialog(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var role: String = npc.get("role", "")
	if role == Balance.RIFT_ECHO_ROLE:            # eco da entrada da Fenda: as missões de dentro (RiftSystem)
		RiftUi.echo_panel(body)
	# quests para entregar
	var turnins := QuestSystem.turnins_at(p, npc_id)
	for q in turnins:
		var card := UiKit.panel(Color(0.12, 0.2, 0.12, 0.95), Color(0.5, 0.9, 0.5))
		body.add_child(card)
		var cv := VBoxContainer.new()
		card.add_child(cv)
		cv.add_child(UiKit.label("✔ %s" % q.coded_title(), 14, Color(0.6, 1, 0.6)))
		if q.repeatable:
			cv.add_child(UiKit.repeat_label(q, 11))
		cv.add_child(UiKit.para('"%s"' % q.dialog_complete, 12))
		var rew := "Recompensa: %d XP, %d ouro" % [q.reward_xp, q.reward_gold]
		for iid in q.reward_items:
			var it: ItemDef = GameData.items.get(iid)
			rew += ", %s x%d" % [it.name if it else iid, int(q.reward_items[iid])]
		if q.reward_gear_tier >= 0:
			rew += ", 1 peça de equipamento"
		cv.add_child(UiKit.label(rew, 11, UiKit.MUTED))
		cv.add_child(UiKit.button("Entregar", func(): QuestSystem.complete(p, q, Sim); _rebuild(), 120))
	# quests em andamento com este NPC
	for qid in p.quests_active:
		var q: QuestDef = GameData.quests[qid]
		if (q.giver_npc == npc_id or q.turnin() == npc_id) and not QuestSystem.is_complete(p, q):
			var card := UiKit.panel(UiKit.BG_LIGHT, Color(0.3, 0.28, 0.35))
			body.add_child(card)
			var cv := VBoxContainer.new()
			card.add_child(cv)
			cv.add_child(UiKit.label("… %s (%d/%d)" % [q.coded_title(), QuestSystem.progress(p, q), q.count], 13, UiKit.GOLD))
			if q.repeatable:
				cv.add_child(UiKit.repeat_label(q, 11))
			cv.add_child(UiKit.para('"%s"' % q.dialog_progress, 12))
	# quests disponíveis
	for q in QuestSystem.by_relevance(p, QuestSystem.available_from_npc(p, npc_id)):     # repetível de nível baixo vai para o fim
		var low := QuestSystem.is_low_level(p, q)
		var card := UiKit.panel(Color(0.13, 0.12, 0.12, 0.95) if low else Color(0.2, 0.18, 0.1, 0.95), UiKit.MUTED if low else UiKit.GOLD)
		body.add_child(card)
		var cv := VBoxContainer.new()
		card.add_child(cv)
		if q.repeatable:                      # repetível: azul, com o símbolo e o lembrete (cinza se de nível baixo)
			var t := UiKit.label("↻ %s  (Lv %d)  ·  %s" % [q.coded_title(), q.level_req, "Nível baixo" if low else "Repetível"], 14, UiKit.MUTED if low else UiKit.QUEST_REPEAT)
			t.add_theme_font_override("font", UiKit.mark_font())
			cv.add_child(t)
			cv.add_child(UiKit.para("Pode fazer de novo quantas vezes quiser; a recompensa vem toda vez.", 11, UiKit.MUTED if low else UiKit.QUEST_REPEAT))
		else:
			cv.add_child(UiKit.label("! %s  (Lv %d)" % [q.coded_title(), q.level_req], 14, UiKit.GOLD))
		cv.add_child(UiKit.para('"%s"' % q.dialog_offer, 12))
		cv.add_child(UiKit.para(q.description + "  —  " + q.map_hint, 11, UiKit.MUTED))
		cv.add_child(UiKit.button("Aceitar", func(): QuestSystem.accept(p, q); _rebuild(), 120))
	# quests trancadas por outra da corrente: mostra o que falta e com quem
	for q in QuestSystem.blocked_from_npc(p, npc_id):
		var card := UiKit.panel(Color(0.1, 0.09, 0.12, 0.95), Color(0.36, 0.32, 0.4))
		body.add_child(card)
		var cv := VBoxContainer.new()
		card.add_child(cv)
		cv.add_child(UiKit.label("%s  (Lv %d)  ·  trancada" % [q.coded_title(), q.level_req], 14, UiKit.MUTED))
		for rid in QuestSystem.missing_prereqs(p, q):
			var r: QuestDef = GameData.quests[rid]
			var who := QuestSystem.npc_name(r.giver_npc)
			var state := "em andamento" if p.quests_active.has(rid) else "ainda não feita"
			cv.add_child(UiKit.para("Antes: %s (%s, %s)" % [r.coded_title(), who, state], 12, Color(1.0, 0.75, 0.5)))
	# falas
	var lines: Array = npc.get("dialog", [])
	var after: Dictionary = npc.get("dialog_after", {})      # falas novas depois de uma missão (a última da lista que vale)
	for qid in after:
		if qid in p.quests_completed:
			lines = after[qid]
	if lines.size() > 0:
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para('"%s"' % lines[randi() % lines.size()], 13, Color(0.9, 0.9, 0.95)))
	# ações por papel
	body.add_child(UiKit.hsep())
	var actions := HBoxContainer.new()
	body.add_child(actions)
	if npc_id in Balance.MOUNT_KEEPER_NPCS:     # tratador: troca a montaria (H) entre as liberadas
		for o in mount_options(Sim, p):
			var mk: String = o["kind"]
			var mb := UiKit.button(o["text"], func(): pick_mount(Sim, p, mk); _rebuild(), 190)
			mb.disabled = o["disabled"]
			mb.tooltip_text = o["tip"]
			actions.add_child(mb)
			if o["locked"]:      # travado: o porquê fica à vista, não só na dica
				var lock_note := UiKit.para("%s: %s" % [Balance.MOUNT_KINDS[mk]["name"], o["tip"]], 12, UiKit.MUTED)
				body.add_child(lock_note)
				body.move_child(lock_note, actions.get_index())
	if npc_id in Balance.SKILL_RESET_NPCS:      # reset das skills: segundo clique confirma
		var note := UiKit.para("Posso apagar o que você aprendeu: a árvore volta ao início e todos os %d pontos voltam para você distribuir de novo (os talentos de escolha ficam)." % ProgressionSystem.points_for_level(p.level), 12, UiKit.MUTED)
		body.add_child(note)
		body.move_child(note, actions.get_index())
		var rb := UiKit.button("Resetar skills", func(): pass, 160)
		rb.pressed.connect(_on_reset_pressed.bind(rb))
		actions.add_child(rb)
	match role:
		"merchant":
			actions.add_child(UiKit.button("Abrir loja", func(): mode = "shop"; _rebuild(), 140))
		"smith":
			actions.add_child(UiKit.button("Usar a forja", func(): mode = "craft"; craft_panel.station_override = ""; _rebuild(), 140))
			actions.add_child(UiKit.button("Aprimorar (+1 a +9)", func(): mode = "enhance"; _rebuild(), 170))
			if not (npc.get("shop", []) as Array).is_empty():     # Balin (Lumeria): Aço Anão e Brasa com frete
				actions.add_child(UiKit.button("Comprar materiais", func(): mode = "shop"; shop_tab = "all"; _rebuild(), 170))
		"alchemy":
			actions.add_child(UiKit.button("Usar o caldeirão", func(): mode = "craft"; craft_panel.station_override = ""; _rebuild(), 140))
			actions.add_child(UiKit.button("Cozinhar", func(): mode = "craft"; craft_panel.station_override = "cook"; _rebuild(), 120))
		"trainer":
			actions.add_child(UiKit.button("Aprimorar skills", func(): mode = "trainer"; _rebuild(), 170))
		"storage":
			actions.add_child(UiKit.button("Abrir o depósito", func(): mode = "storage"; _rebuild(), 160))
		"auction":                                # Leiloeiro (casa-de-leiloes.md)
			actions.add_child(UiKit.button("Abrir o leilão", func(): mode = "auction"; AuctionUi.msg = ""; _rebuild(), 160))
		"lapidary":                               # Lapidário (profissoes.md §3.3)
			actions.add_child(UiKit.button("Bancada de lapidação", func(): mode = "lapidary"; LapidaryUi.msg = ""; _rebuild(), 190))
			actions.add_child(UiKit.button("Comprar picaretas", func(): mode = "shop"; shop_tab = "all"; _rebuild(), 170))
		"pvp":                                    # Mestre da Arena (arenas-pvp.md)
			actions.add_child(UiKit.button("Arena", func(): mode = "pvp"; ArenaPvpUi.msg = ""; ArenaPvpUi.tab = "queue"; _rebuild(), 120))
			actions.add_child(UiKit.button("Loja de Insígnias", func(): mode = "pvp"; ArenaPvpUi.msg = ""; ArenaPvpUi.tab = "shop"; _rebuild(), 170))
		"rift":                                   # Pedra das Fendas (fim-de-jogo-60 §2)
			actions.add_child(UiKit.button("Ver as Fendas", func(): mode = "rift"; RiftUi.msg = ""; _rebuild(), 150))
		"rift_vendor":                            # Mestre das Fendas (fim-de-jogo-60 §4/§6, E5)
			actions.add_child(UiKit.button("Sets Ancestrais", func(): mode = "ancestral"; AncestralUi.msg = ""; AncestralUi.tab = "shop"; _rebuild(), 170))
			actions.add_child(UiKit.button("Aprimorar (Marcas)", func(): mode = "ancestral"; AncestralUi.msg = ""; AncestralUi.tab = "plus"; _rebuild(), 170))
			actions.add_child(UiKit.button("Cofre da Concórdia", func(): mode = "vault"; VaultUi.msg = ""; _rebuild(), 180))
		"hunt":                                   # Intendente das Caçadas (mvp-premios.md §3.6)
			var nm := p.mvp_mail.size()
			actions.add_child(UiKit.button("Loja de insígnias (%d)" % p.mvp_coins, func(): mode = "hunt"; _rebuild(), 190))
			if nm > 0:
				actions.add_child(UiKit.button("Correio (%d)" % nm, func(): Sim.mvp_take_mail(p); _rebuild(), 130))
		"relic":
			actions.add_child(UiKit.button("Trocar moedas lendárias", func(): mode = "relic"; relic_tab = ""; _rebuild(), 200))
			var bc := UiKit.button("Comprar moeda (%d ouro)" % Balance.LEGEND_COIN_PRICE, _on_buy_coin, 200)
			bc.disabled = p.gold < Balance.LEGEND_COIN_PRICE
			actions.add_child(bc)
		"crystal":
			var bound: bool = p.bind_map == p.map_id
			if bound:
				body.add_child(UiKit.para("Este é o seu ponto de retorno: o G e o renascer trazem você aqui. Dentro do povoado dá para trocar skills.", 12, Color(0.6, 0.85, 1.0)))
			else:
				var here: String = GameData.maps[Sim.home_of(p)["map"]].name
				body.add_child(UiKit.para("Ponto de retorno atual: %s. Vincular aqui muda o destino do G e onde você renasce." % here, 12, UiKit.MUTED))
				actions.add_child(UiKit.button("Vincular aqui", func(): Sim.bind_crystal(p, npc_id); _rebuild(), 150))
			_crystal_travel(body, actions, p)
		"board" when npc_id == "board":           # só o quadro de Aldara fala das faixas do Ato I
			body.add_child(UiKit.para("Campina (Lv 1-10): fora dos portões · Floresta (Lv 10-20): desfiladeiro leste · Ruínas (Lv 20-30): passagem oeste", 11, UiKit.MUTED))
	actions.add_child(UiKit.button("Fechar", close, 100))

## Viagem pelos cristais: um botão por cristal conhecido (PortalSystem.crystal_destinations), na ordem dos atos.
func _crystal_travel(body: VBoxContainer, actions: Control, p: SimEntity) -> void:
	var dests: Array = Sim.crystal_destinations(p)
	var head := UiKit.para("Viajar (grátis): os cristais das cidades que você já visitou." if not dests.is_empty()
		else "Viajar: visite outras cidades com cristal e elas aparecem aqui.", 12, UiKit.MUTED)
	body.add_child(head)
	body.move_child(head, actions.get_index())
	if dests.is_empty():
		return
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 6)
	flow.add_theme_constant_override("v_separation", 6)
	body.add_child(flow)
	body.move_child(flow, actions.get_index())
	for m in dests:
		var mid: String = m
		var b := UiKit.button(GameData.maps[mid].name, _on_crystal_travel.bind(p, mid), 170)
		b.tooltip_text = "Viajar para o Cristal de Retorno de %s" % GameData.maps[mid].name
		flow.add_child(b)

func _on_crystal_travel(p: SimEntity, map_id: String) -> void:
	if Sim.crystal_travel(p, map_id):
		close()

var shop_tab := "all"          # all | potions | gear (filtro da loja)
const SHOP_COLS := 8
const SHOP_CELL := 52

## Loja estilo MMO: mercadoria à esquerda (preço embaixo), bolsa à direita (quanto paga). Clique compra/vende 1,
## Shift+clique compra 5 / vende a pilha. "Vender materiais" limpa o que nenhuma quest ativa pede.
func _shop(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	win.custom_minimum_size = Vector2(SHOP_COLS * (SHOP_CELL + 4) * 2 + 80, 420)
	_scroll.custom_minimum_size = Vector2(SHOP_COLS * (SHOP_CELL + 4) * 2 + 50, 430)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	body.add_child(top)
	top.add_child(UiKit.label("Ouro: %d" % p.gold, 16, UiKit.GOLD))
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(spacer)
	for tab in [["all", "Tudo"], ["potions", "Poções e elixires"], ["gear", "Equipamento"]]:
		top.add_child(UiKit.button(("● " if shop_tab == tab[0] else "") + tab[1], _set_shop_tab.bind(tab[0]), 120))
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 24)
	body.add_child(cols)
	# --- mercadoria ---
	var left := VBoxContainer.new()
	cols.add_child(left)
	left.add_child(UiKit.label("Mercadoria", 14, UiKit.GOLD))
	var g1 := _shop_grid(left)
	var stock: Array = []
	for iid in npc.get("shop", []):
		var it: ItemDef = GameData.items.get(iid)
		if it and _shop_tab_has(it):
			stock.append(it)
	for it in stock:
		var err := Sim.equip_error(p, it) if it.slot != ItemDef.Slot.NONE else ""
		var price := Sim.shop_price(p, it)        # Feira (cadeia da Campina): desconto no mapa
		var cell := _shop_cell(it, "", "%d" % price, p.gold < price or err != "")
		var tip := UiKit.item_tooltip(it) + "\n[color=#ffd966]Preço: %d ouro%s[/color]\n[color=#9f9]clique: compra 1 · Shift: compra 5[/color]" % [price, " (feira)" if price < it.price else ""]
		if err != "":
			tip += "\n[color=#f88]%s[/color]" % err
		_tip(cell, tip)
		cell.gui_input.connect(_on_shop_buy.bind(it.id))
		g1.add_child(cell)
	_pad_grid(g1, stock.size(), 24)
	# --- bolsa ---
	var right := VBoxContainer.new()
	cols.add_child(right)
	right.add_child(UiKit.label("Sua bolsa (vende por %d%%)" % roundi(Balance.MERCHANT_SELL_PCT * 100.0), 14, UiKit.GOLD))
	var g2 := _shop_grid(right)
	var ids: Array = p.inventory.keys().filter(func(i): return GameData.items.has(i) and _sellable(GameData.items[i]))
	ids.sort_custom(func(x, y): return [GameData.items[x].type, GameData.items[x].name] < [GameData.items[y].type, GameData.items[y].name])
	for iid in ids:
		var it: ItemDef = GameData.items[iid]
		var n := int(p.inventory[iid])
		var each := CraftSystem.sell_price(it)
		var cell := _shop_cell(it, str(n) if n > 1 else "", "+%d" % each, false)
		var tip := UiKit.item_tooltip(it) + "\n[color=#ffd966]Paga %d ouro (x%d = %d)[/color]\n[color=#9f9]clique: vende 1 · Shift: vende a pilha[/color]" % [each, n, each * n]
		_tip(cell, tip)
		cell.gui_input.connect(_on_shop_sell.bind(str(iid)))
		g2.add_child(cell)
	_pad_grid(g2, ids.size(), 24)
	# --- rodapé ---
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 12)
	body.add_child(foot)
	foot.add_child(UiKit.button("← Voltar", _back_to_dialog, 100))
	var junk := _junk(p)
	var total := 0
	for iid in junk:
		total += CraftSystem.sell_price(GameData.items[iid]) * int(p.inventory[iid])
	var jb := UiKit.button("Vender materiais (+%d ouro)" % total, _sell_junk, 220)
	jb.disabled = junk.is_empty()
	jb.tooltip_text = "Vende todos os materiais da bolsa que nenhuma quest ativa pede."
	foot.add_child(jb)
	foot.add_child(UiKit.para("Clique compra/vende 1 · Shift+clique compra 5 / vende a pilha", 11, UiKit.MUTED))

func _back_to_dialog() -> void:
	mode = "dialog"
	_rebuild()

func _set_shop_tab(tab: String) -> void:
	shop_tab = tab
	_rebuild()

func _shop_tab_has(it: ItemDef) -> bool:
	match shop_tab:
		"potions": return it.slot == ItemDef.Slot.NONE
		"gear": return it.slot != ItemDef.Slot.NONE
	return true

## Botões do tratador de montarias (Balance.MOUNT_KEEPER_NPCS): um por tipo de missão (sem `mvp`), na ordem de Balance.MOUNT_KINDS.
## Cada um: {kind, text, disabled, locked, tip}; travado = missão não entregue, desligado também o que já está em uso.
static func mount_options(sim: WorldSim, p: SimEntity) -> Array:
	var out: Array = []
	for kind in Balance.MOUNT_KINDS:
		var mk: String = kind
		if str(Balance.MOUNT_KINDS[mk].get("mvp", "")) != "":      # tipos de MVP: só na aba Montaria (C), não no tratador
			continue
		var mname: String = Balance.MOUNT_KINDS[mk]["name"]
		var free: bool = sim.mount_unlocked(p, mk)
		var using: bool = p.mount_kind == mk
		var text := "Em uso: %s" % mname if using else "Trocar para: %s" % mname
		var tip := "A tecla %s chama esta montaria." % KeyBindings.label("mount")
		if not free:
			var qid: String = Balance.MOUNT_KINDS[mk]["quest"]
			var qd: QuestDef = GameData.quests.get(qid)
			text = "%s (travado)" % mname
			var src := MountTab.kind_source(mk)     # sem missão (prêmio de raide): diz de onde vem
			tip = "Libera com a missão \"%s\"." % qd.coded_title() if qd else ("Vem de: %s." % src if src != "" else "Ainda não liberada.")
		out.append({"kind": mk, "text": text, "disabled": using or not free, "locked": not free, "tip": tip})
	return out

## Clique no botão do tratador: pede a troca à sim (ela recusa o que não está liberado).
static func pick_mount(sim: WorldSim, p: SimEntity, kind: String) -> bool:
	return sim.set_mount_kind(p, kind)

static func _sellable(it: ItemDef) -> bool:
	return it.price > 0 and it.type != ItemDef.Type.QUEST

## Materiais que dá para vender sem atrapalhar quest ativa (COLLECT/CRAFT pedem pelo id).
static func junk_of(p: SimEntity) -> Array:
	var keep := {}
	for qid in p.quests_active:
		var q: QuestDef = GameData.quests.get(qid)
		if q:
			keep[q.target_id] = true
	var out: Array = []
	for iid in p.inventory:
		var it: ItemDef = GameData.items.get(iid)
		if it and it.type == ItemDef.Type.MATERIAL and _sellable(it) and not keep.has(iid):
			out.append(iid)
	return out

func _junk(p: SimEntity) -> Array:
	return junk_of(p)

func _sell_junk() -> void:
	var p: SimEntity = Sim.player
	var got := 0
	for iid in _junk(p):
		var n := int(p.inventory[iid])
		got += CraftSystem.sell_price(GameData.items[iid]) * n
		CraftSystem.sell(p, iid, n)
	Events.notification.emit("Materiais vendidos: +%d ouro" % got)
	_rebuild()

func _on_shop_buy(ev: InputEvent, item_id: String) -> void:
	if not (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT):
		return
	var it: ItemDef = GameData.items[item_id]
	var n := mini(5 if Input.is_key_pressed(KEY_SHIFT) else 1, Sim.player.gold / maxi(1, Sim.shop_price(Sim.player, it)))
	if n <= 0:
		Events.notification.emit("Ouro insuficiente")
	elif Sim.shop_buy(Sim.player, item_id, n):
		_rebuild()

func _on_shop_sell(ev: InputEvent, item_id: String) -> void:
	if not (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT):
		return
	var have := int(Sim.player.inventory.get(item_id, 0))
	if CraftSystem.sell(Sim.player, item_id, have if Input.is_key_pressed(KEY_SHIFT) else 1):
		hud.windows_script.hide_tip()
		_rebuild()

func _shop_grid(parent: Control) -> GridContainer:
	var g := UiKit.grid(SHOP_COLS, 4)
	parent.add_child(g)
	return g

func _pad_grid(g: GridContainer, used: int, minimum: int) -> void:
	var want := maxi(minimum, ceili(used / float(SHOP_COLS)) * SHOP_COLS)
	for i in range(want - used):
		g.add_child(UiKit.empty_slot(SHOP_CELL))

## Célula: ícone com a moldura da raridade, quantidade em cima, preço embaixo (dourado; vermelho se não dá).
func _shop_cell(it: ItemDef, count_text: String, price_text: String, dim: bool) -> Control:
	var cell := UiKit.icon_cell(it, SHOP_CELL, Color(0.55, 0.5, 0.5, 0.85) if dim else Color.WHITE)
	if count_text != "":
		UiKit.corner_label(cell, count_text, SHOP_CELL, true)
	UiKit.corner_label(cell, price_text, SHOP_CELL, false, Color(1.0, 0.45, 0.4) if dim else UiKit.GOLD)
	return cell

## Ferreiro: refino (+1..+9, nunca quebra) em duas colunas; regras em ItemSystem (Sim.enhance*). Ver RefinePanel.
func _enhance(body: VBoxContainer) -> void:
	_two_columns(body)
	refine_panel.build(body, _is_compact())

## Janela larga para lista + detalhe (fora do modo compacto).
func _two_columns(_body: VBoxContainer) -> void:
	if _is_compact():
		return
	win.custom_minimum_size = Vector2(1000, 0)
	_scroll.custom_minimum_size = Vector2(970, 0)

var craft_cards := {}        # id da receita -> cartão na forja aberta (revisão: --craft_tip)

## Tooltip do que a receita faz: o mesmo do item na bolsa/boneco (UiKit.item_tooltip do resultado).
static func craft_tip(r: RecipeDef) -> String:
	var it: ItemDef = GameData.items.get(r.result_item)
	return UiKit.item_tooltip(it) if it else r.result_item

## Linha curta sob o nome: a descrição do item ou, sem ela (joias/capas geradas), o resumo do equipamento.
static func craft_line(it: ItemDef) -> String:
	var d := it.description.strip_edges()
	return d if d != "" else UiKit.item_summary(it)

## Forja/caldeirão: abas por tipo, filtros, detalhe com comparação e "Criar xN". Ver CraftPanel.
func _craft(body: VBoxContainer) -> void:
	_two_columns(body)
	craft_panel.build(body, _is_compact())

# ---------------------------------------------------------------------------
## Mestre de Skills: sobe o rank (1-5, a maestria de sempre) das skills aprendidas com ouro + materiais da faixa da
## skill. Uma linha por skill: ícone, nome, rank com gomos, o que o próximo rank dá, custo (tem/precisa, vermelho se
## falta), nível exigido e "Aprimorar" (cinza com o motivo na dica). Quem decide é a sim (Sim.skill_rank_*).

var trainer_free := false     # só dev (--trainer): sem exigir o Mestre por perto (ProgressionSystem.rank_error ignore_npc)
var trainer_rows := {}        # id da skill -> botão "Aprimorar" do painel aberto (testes e revisão)
const TRAINER_MAT_PX := 30

## Skills que o Mestre treina, na ordem do painel: as da barra (na ordem das teclas), depois as da build principal,
## as gerais da classe e as das outras builds, cada grupo por nível. Ascensão fica de fora (rank na teia própria).
static func trainer_skills(sim: WorldSim, p: SimEntity) -> Array:
	var out: Array = []
	if p == null or p.class_def == null:
		return out
	for sk in p.skills:
		if sk and not sk.ascension and p.knows(sk.id) and sk.id in p.class_def.skill_ids and not out.has(sk.id):
			out.append(sk.id)
	var main := ProgressionSystem.main_build(sim, p)
	var rest: Array = []
	for sid in p.class_def.skill_ids:
		var s: SkillDef = GameData.skills.get(sid)
		if s and not s.ascension and p.knows(sid) and not out.has(sid):
			rest.append(s)
	rest.sort_custom(_trainer_order.bind(main))
	for s in rest:
		out.append(s.id)
	return out

static func _trainer_order(a: SkillDef, b: SkillDef, main: String) -> bool:
	var ga := 0 if a.build == main else (1 if a.build == "" else 2)
	var gb := 0 if b.build == main else (1 if b.build == "" else 2)
	if ga != gb:
		return ga < gb
	if a.build != b.build:
		return a.build < b.build
	if a.unlock_level != b.unlock_level:
		return a.unlock_level < b.unlock_level
	return a.id < b.id

## O que o próximo rank dá, em uma linha: totais de agora → do próximo (poder, recarga, MP, bônus de buff/forma)
## e o que o rank novo acrescenta (atordoar, escudo...). Ex.: "Rank 3: poder +24% → +36% · recarga -10% → -15%".
static func rank_step_text(s: SkillDef, cur: int) -> String:
	var nxt := cur + 1
	var e0 := s.mastery_entry(cur)
	var e1 := s.mastery_entry(nxt)
	var parts: Array = []
	if s.effects.has("form") or s.effects.get("buff") is Dictionary:
		var bon := Balance.MASTERY_BONUS_PCT * 100.0
		parts.append("bônus %s +%d%% → +%d%%" % ["da forma" if s.effects.has("form") else "do efeito", roundi(bon * cur), roundi(bon * nxt)])
	var pw0 := roundi((float(e0.get("power_mult", 1.0)) - 1.0) * 100.0)
	var pw1 := roundi((float(e1.get("power_mult", 1.0)) - 1.0) * 100.0)
	if s.power > 0.0 and pw1 != pw0:
		parts.append("%s +%d%% → +%d%%" % ["cura" if s.kind == SkillDef.Kind.HEAL else "poder", pw0, pw1])
	for k in [["cd_mult", "recarga"], ["mp_mult", "MP"]]:
		var a := roundi((1.0 - float(e0.get(k[0], 1.0))) * 100.0)
		var b := roundi((1.0 - float(e1.get(k[0], 1.0))) * 100.0)
		if a != b:
			parts.append("%s -%d%% → -%d%%" % [k[1], a, b])
	var ex0: Dictionary = e0.get("extra", {})
	var ex1: Dictionary = e1.get("extra", {})
	for k in ex1:
		if not ex0.has(k) or str(ex0[k]) != str(ex1[k]):
			parts.append(TreeCatalog._extra_text(k, ex1[k]))
	return "Rank %d: %s" % [nxt, " · ".join(parts) if not parts.is_empty() else "melhora a skill"]

## Motivo para não subir ("" = dá). No caminho de revisão (--trainer) o Mestre não precisa estar perto.
func rank_error(p: SimEntity, sid: String) -> String:
	if trainer_free:
		return ProgressionSystem.rank_error(Sim, p, sid, true)
	return Sim.skill_rank_error(p, sid)

func _trainer(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	trainer_rows.clear()
	win.custom_minimum_size = Vector2(860, 480)
	_scroll.custom_minimum_size = Vector2(830, 430)
	body.add_child(UiKit.label("Ouro: %d   ·   Nível: %d" % [p.gold, p.level], 13, UiKit.GOLD))
	body.add_child(UiKit.para("Cada rank (até %d) deixa a skill mais forte. O rank pede o nível da skill + %d por rank já feito e se paga em ouro e materiais da faixa da skill (o raro só do rank %d em diante). Aprimorada e Ágil continuam na teia (%s)." % [
		Balance.MASTERY_MAX, Balance.SKILL_RANK_LEVEL_STEP, Balance.SKILL_RANK_RARE_FROM, KeyBindings.label("ui_skills")], 11, UiKit.MUTED))
	var ids := trainer_skills(Sim, p)
	if ids.is_empty():
		body.add_child(UiKit.para("Você ainda não conhece nenhuma skill para treinar.", 12, UiKit.MUTED))
	var bar_n := 0
	for sk in p.skills:
		if sk and sk.id in ids:
			bar_n += 1
	for i in range(ids.size()):
		if i == 0 and bar_n > 0:
			body.add_child(UiKit.label("Na barra", 13, UiKit.GOLD))
		elif i == bar_n:
			body.add_child(UiKit.label("Outras skills aprendidas", 13, UiKit.GOLD))
		body.add_child(_trainer_row(p, GameData.skills[ids[i]], i < bar_n))
	body.add_child(UiKit.hsep())
	body.add_child(UiKit.button("← Voltar", func(): mode = "dialog"; _rebuild(), 100))

func _trainer_row(p: SimEntity, s: SkillDef, on_bar: bool) -> Control:
	var cur := p.mastery_of(s.id)
	var maxed := cur >= Balance.MASTERY_MAX
	var err := "" if maxed else rank_error(p, s.id)
	var edge := UiKit.GOLD.darkened(0.3) if maxed else (Color(0.5, 0.9, 0.5) if err == "" else Color(0.3, 0.28, 0.35))
	var card := UiKit.panel(UiKit.BG_LIGHT, edge)
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	_tip(card, UiKit.skill_tooltip(p, s))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	card.add_child(h)
	var ic := UiKit.skill_icon(s, 40)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(ic)
	# nome, rank com gomos e o que o próximo dá
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 8)
	v.add_child(top)
	var key := p.slot_of(s.id)
	top.add_child(UiKit.label(("[%s] " % ActionBar.key_of(key) if on_bar and key >= 0 else "") + s.name, 14, UiKit.GOLD if maxed else UiKit.TEXT))
	top.add_child(_rank_pips(cur))
	top.add_child(UiKit.label("M%d/%d" % [cur, Balance.MASTERY_MAX], 12, UiKit.GOLD if cur > 0 else UiKit.MUTED))
	var bname := "Geral"
	for bd in p.class_def.builds:
		if bd["id"] == s.build:
			bname = str(bd.get("name", s.build))
	top.add_child(UiKit.label(bname, 11, UiKit.MUTED))
	if maxed:
		v.add_child(UiKit.para("Rank máximo: a skill já está no auge do treino.", 11, UiKit.GOLD))
	else:
		v.add_child(UiKit.para(rank_step_text(s, cur), 11, Color(0.7, 0.9, 1.0)))
	# custo: ouro, materiais (tem/precisa) e o nível exigido
	if not maxed:
		var c := Sim.skill_rank_cost(p, s.id)
		var cost := HBoxContainer.new()
		cost.add_theme_constant_override("separation", 6)
		cost.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(cost)
		var gold := int(c.get("gold", 0))
		var gl := UiKit.label("%d ouro" % gold, 13, UiKit.GOLD if p.gold >= gold else Color(1.0, 0.45, 0.4))
		gl.custom_minimum_size.x = 72
		gl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		cost.add_child(gl)
		var items: Dictionary = c.get("items", {})
		var shown := 0
		for iid in items:
			var it: ItemDef = GameData.items.get(iid)
			if it == null:
				continue
			var have := p.mat_count(iid)          # bolsa + depósito
			var need := int(items[iid])
			var cell := UiKit.icon_cell(it, TRAINER_MAT_PX, Color.WHITE if have >= need else Color(0.6, 0.5, 0.5, 0.9))
			UiKit.corner_label(cell, "%d/%d" % [have, need], TRAINER_MAT_PX, false, Color(0.6, 1.0, 0.6) if have >= need else Color(1.0, 0.45, 0.4))
			_tip(cell, "%s\nTem %d · precisa %d" % [it.name, have, need])
			cost.add_child(cell)
			shown += 1
		for i in range(2 - shown):            # coluna fixa: o nível e o botão ficam alinhados de linha a linha
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(TRAINER_MAT_PX, TRAINER_MAT_PX)
			cost.add_child(gap)
		var lv := int(c.get("level", 1))
		var lvl := UiKit.label("Nv %d" % lv, 12, UiKit.TEXT if p.level >= lv else Color(1.0, 0.45, 0.4))
		lvl.custom_minimum_size.x = 42
		cost.add_child(lvl)
	var b := UiKit.button("Máximo" if maxed else "Aprimorar", _do_rank.bind(s.id), 104)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.disabled = maxed or err != ""
	b.tooltip_text = ("Rank %d/%d" % [cur, Balance.MASTERY_MAX]) if maxed else (err if err != "" else "Subir para o rank %d" % (cur + 1))
	h.add_child(b)
	trainer_rows[s.id] = b
	return card

## Gomos do rank (um por nível até MASTERY_MAX; dourado até o atual).
func _rank_pips(cur: int) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 3)
	row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for i in range(Balance.MASTERY_MAX):
		var pip := Panel.new()
		pip.custom_minimum_size = Vector2(10, 10)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var on := i < cur
		pip.add_theme_stylebox_override("panel", UiKit.panel_style(UiKit.GOLD if on else Color(0.14, 0.12, 0.17), UiKit.GOLD.darkened(0.2) if on else Color(0.4, 0.37, 0.45), 5, 1))
		row.add_child(pip)
	return row

func _do_rank(sid: String) -> void:
	var ok := ProgressionSystem.rank_up(Sim, Sim.player, sid, true) if trainer_free else Sim.skill_rank_up(Sim.player, sid)
	if ok:
		hud.windows_script.hide_tip()
		_rebuild()
