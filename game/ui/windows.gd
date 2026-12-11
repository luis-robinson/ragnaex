extends Control
## Janelas estilo MMORPG: Bolsa (I), Personagem (C), Árvore de Skills (K), Quests (L), Grupo (P).
## Várias abertas ao mesmo tempo, cada uma arrastável pela barra de título e lembrando a posição.
## Conteúdo reconstruído ao abrir e a cada mudança relevante (simples e robusto).

var hud
var open_name := ""                     # última janela aberta (compatibilidade: smoke / NPC)
var wins: Dictionary = {}               # nome -> {"panel": PanelContainer, "scroll": ScrollContainer}
var tooltip: PanelContainer
var tip_rtl: RichTextLabel
var _pos: Dictionary = {}               # nome -> posição escolhida arrastando
var _drag := ""
var _preview_model: Node3D = null       # prévia 3D da janela de personagem
var _preview_yaw := 0.0
var _preview_drag := 0.0

const TITLES := {"inventory": "Bolsa", "character": "Personagem", "skills": "Teia de Skills", "quests": "Quests", "party": "Grupo", "book": "Skills", "bestiary": "Bestiário", "guild": "Guilda", "paragon": "Maestria", "journal": "Diário de Encontros"}
## Janela -> ação do InputMap que a abre (a tecla de agora sai de KeyBindings).
const KEYS := {"inventory": "ui_inventory", "character": "ui_character", "skills": "ui_skills", "quests": "ui_quests", "party": "ui_party", "book": "ui_book", "guild": "ui_guild", "paragon": "ui_paragon", "journal": "ui_journal"}
## tamanho do conteúdo (a moldura soma título e bordas); base 1600×900
const SIZES := {"inventory": Vector2(392, 470), "character": Vector2(558, 361), "skills": Vector2(1110, 720), "quests": Vector2(620, 600), "party": Vector2(430, 480), "book": Vector2(1010, 690), "bestiary": Vector2(520, 560), "guild": Vector2(580, 520), "paragon": Vector2(560, 450), "journal": Vector2(820, 640)}

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	tooltip = UiKit.panel(Color(0.06, 0.05, 0.09, 0.96))
	tooltip.visible = false
	tooltip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tooltip.z_index = 50
	tip_rtl = RichTextLabel.new()
	tip_rtl.bbcode_enabled = true
	tip_rtl.fit_content = true
	tip_rtl.custom_minimum_size = Vector2(260, 10)
	tip_rtl.add_theme_font_size_override("normal_font_size", 12)
	tip_rtl.add_theme_font_size_override("bold_font_size", 13)
	tip_rtl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tooltip.add_child(tip_rtl)
	add_child(tooltip)
	Events.item_gained.connect(func(id, _i, _c): _maybe_refresh(id, ["inventory"]))
	Events.item_removed.connect(func(id, _i, _c): _maybe_refresh(id, ["inventory"]))
	Events.equipment_changed.connect(func(id): _maybe_refresh(id, ["inventory", "character", "book"]))
	Events.mastery_changed.connect(func(id, _s, _l): _maybe_refresh(id, ["skills", "character", "book"]))
	Events.level_up.connect(func(id, _l): _maybe_refresh(id, ["skills", "character", "book", "paragon"]))
	Events.paragon_changed.connect(func(id): _maybe_refresh(id, ["paragon", "character"]))     # Maestria do 60
	Events.quest_accepted.connect(func(id, _q): _maybe_refresh(id, ["quests"]))
	Events.quest_completed.connect(func(id, _q): _maybe_refresh(id, ["quests"]))
	Events.quest_abandoned.connect(func(id, _q): _maybe_refresh(id, ["quests"]))
	Events.cards_changed.connect(func(id): _maybe_refresh(id, ["character", "inventory", "bestiary"]))     # Cartas de Monstro
	Events.gems_changed.connect(func(id): _maybe_refresh(id, ["character", "inventory"]))     # gemas nos engastes (GemTab)
	Events.mvp_changed.connect(func(id): _maybe_refresh(id, ["character"]))     # coleção/escolha da montaria (aba Montaria)
	Events.party_changed.connect(func(_p): _maybe_refresh(Sim.player.id if Sim.player else -1, ["party"]))

func _maybe_refresh(entity_id: int, names: Array) -> void:
	if Sim.player and entity_id == Sim.player.id:
		for n in names:
			if wins.has(n):
				_rebuild(n)

func _process(_delta: float) -> void:
	# prévia do personagem: gira devagar (pausa um pouco depois de arrastar)
	if _preview_model and is_instance_valid(_preview_model) and wins.has("character"):
		_preview_drag = maxf(0.0, _preview_drag - _delta)
		if _preview_drag <= 0.0:
			_preview_yaw += _delta * 0.5
			_preview_model.rotation.y = _preview_yaw
	if tooltip.visible:
		var mp := get_viewport().get_mouse_position()
		var sz := get_viewport().get_visible_rect().size
		tooltip.position = Vector2(minf(mp.x + 16, sz.x - tooltip.size.x - 8), minf(mp.y + 16, sz.y - tooltip.size.y - 8))

func is_open(name: String = "") -> bool:
	return wins.has(name) if name != "" else not wins.is_empty()

## Linha da Empunhadura/Garras de Titã na ficha C: quanto o golpe duplo soma e quanto o básico perde de velocidade.
## Ex.: "+45% no básico e nas skills de Titã; básico 22% mais lento".
static func titan_text(s: Stats) -> String:
	var who := "no básico e nas skills de Titã" if s.titan_pair else "no básico"
	return "+%.0f%% %s; básico %.0f%% mais lento" % [s.titan_hit * 100.0, who, (1.0 - s.titan_speed) * 100.0]

## Por que a janela `name` ainda está fechada na introdução e como abrir (aviso quando a tecla é apertada).
## Ex.: "Grupo: abre no nível 6 com a missão de Capitão Bran (ou sozinho no nível 8)."
static func locked_hint(p: SimEntity, name: String) -> String:
	var sys := str(UnlockSystem.WINDOW_SYSTEM.get(name, ""))
	var title: String = "Mapa" if name == "@map" else str(TITLES.get(name, name))
	if sys == "basics":
		return "%s: aceite uma missão de um NPC com \"!\" para abrir." % title
	var lv := UnlockSystem.level_of(sys)
	var qid: String = QuestsCatalog.INTRO.get(sys, "")
	var q: QuestDef = GameData.quests.get(qid)
	if q == null or p == null:
		return "%s: abre no nível %d." % [title, lv]
	if p.level < lv:
		return "%s: abre no nível %d com a missão de %s (ou sozinho no nível %d)." % [title, lv, QuestSystem.npc_name(q.giver_npc), lv + Balance.UNLOCK_GRACE_LEVELS]
	return "%s: fale com %s para abrir (ou espere o nível %d)." % [title, QuestSystem.npc_name(q.giver_npc), lv + Balance.UNLOCK_GRACE_LEVELS]

func toggle(name: String) -> void:
	if wins.has(name):
		close(name)
		Sfx.ui("ui_close")
	else:
		if Sim.player and not UnlockSystem.window_open(Sim.player, name):
			Events.notification.emit(locked_hint(Sim.player, name))     # introdução: a tecla não abre, mas diz por quê
			return
		if name == "guild" and not GuildUi.available(Sim.player):
			Events.notification.emit("Guilda: abre no nível %d (ou com um convite)." % GuildUi.guild_level())
			return
		open_name = name
		_picks_jump = true
		_rebuild(name)
		Sfx.ui("ui_open")

## Redesenha a janela se estiver aberta (abas da Guilda, eventos do lado social).
func refresh_window(name: String) -> void:
	if wins.has(name):
		_rebuild(name)

func close(name: String) -> void:
	if wins.has(name):
		wins[name]["panel"].queue_free()
		wins.erase(name)
	if name == "character":
		_preview_model = null
	tooltip.visible = false
	if open_name == name:
		open_name = wins.keys().back() if not wins.is_empty() else ""

func close_all() -> void:
	for n in wins.keys():
		close(n)
	open_name = ""

## Posição padrão de cada janela (como num MMO: personagem à esquerda, bolsa à direita, árvore no centro).
func _default_pos(name: String, size: Vector2) -> Vector2:
	var vp := get_viewport_rect().size
	var top := 150.0                     # logo abaixo do quadro do personagem (cresce com a barra de buffs)
	if hud and hud.player_frame:
		top = maxf(top, hud.player_frame.get_global_rect().end.y + 10.0)
	match name:
		"character": return Vector2(28, top)
		"quests": return Vector2(28, top)
		"party": return Vector2(340, top)
		"guild": return Vector2(340, top)
		"inventory": return Vector2(vp.x - size.x - 28, vp.y - size.y - 230)
	return ((vp - size) * 0.5).floor()

func _rebuild(name: String) -> void:
	# mantém a rolagem ao reconstruir (comprar um nó não volta pro topo)
	var keep_scroll := 0
	var pos := Vector2(-1, -1)
	if wins.has(name):
		var old: Dictionary = wins[name]
		if is_instance_valid(old["scroll"]):
			keep_scroll = old["scroll"].scroll_vertical
		pos = old["panel"].position
		old["panel"].queue_free()
		wins.erase(name)
	tooltip.visible = false
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.07, 0.06, 0.1, 0.96), UiKit.BORDER, 8, 2))
	add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	panel.add_child(v)
	# barra de título: arrasta a janela; ✕ fecha
	var bar := PanelContainer.new()
	bar.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.16, 0.12, 0.2, 1), Color(0, 0, 0, 0), 5, 0))
	bar.mouse_filter = Control.MOUSE_FILTER_STOP
	bar.mouse_default_cursor_shape = Control.CURSOR_MOVE
	bar.gui_input.connect(_on_title_input.bind(name))
	v.add_child(bar)
	var hb := HBoxContainer.new()
	bar.add_child(hb)
	var t := UiKit.label(("%s  [%s]" % [TITLES.get(name, name), KeyBindings.label(KEYS[name])]) if KEYS.has(name) else str(TITLES.get(name, name)), 15, UiKit.GOLD)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(t)
	var x := UiKit.button("✕", func(): close(name), 30)
	hb.add_child(x)
	var size: Vector2 = SIZES.get(name, Vector2(520, 440))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = size
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(scroll)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 6)
	scroll.add_child(body)
	wins[name] = {"panel": panel, "scroll": scroll}
	match name:
		"inventory": _inventory(body)
		"character": _character(body)
		"skills": _skills(body)
		"quests": _quests(body)
		"party": _party(body)
		"book": _book(body)
		"bestiary": CardUi.bestiary(self, body)
		"guild": GuildUi.build(self, body)
		"paragon": ParagonUi.build(self, body)
		"journal": EncounterJournal.build(self, body)
	panel.reset_size()
	if pos.x < 0:
		pos = _pos.get(name, _default_pos(name, panel.size))
	panel.position = _clamp_pos(pos, panel.size)
	if keep_scroll > 0:
		scroll.set_deferred("scroll_vertical", keep_scroll)
	if name == "skills" and wins.has("book"):
		_rebuild("book")          # gastou ponto na teia/talento: os números da janela J mudam

func _clamp_pos(p: Vector2, size: Vector2) -> Vector2:
	var vp := get_viewport_rect().size
	return Vector2(clampf(p.x, 0, maxf(0, vp.x - size.x)), clampf(p.y, 0, maxf(0, vp.y - 60)))

func _on_title_input(ev: InputEvent, name: String) -> void:
	if not wins.has(name):
		return
	var panel: PanelContainer = wins[name]["panel"]
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		_drag = name if ev.pressed else ""
		if ev.pressed:
			move_child(panel, get_child_count() - 1)        # janela clicada vem pra frente
			move_child(tooltip, get_child_count() - 1)
	elif ev is InputEventMouseMotion and _drag == name:
		panel.position = _clamp_pos(panel.position + ev.relative, panel.size)
		_pos[name] = panel.position

## Dica flutuante compartilhada (janelas, NPCs): segue o mouse por cima de tudo.
func show_tip(text: String) -> void:
	tip_rtl.text = text
	tooltip.visible = true
	tooltip.reset_size()

func hide_tip() -> void:
	tooltip.visible = false

# ---------------------------------------------------------------------------
## Bolsa: grade de slots com ícone, quantidade e borda da raridade; ouro embaixo.
## Clique: equipar/usar · Shift+clique: poção em F1-F3 ou arma de 1 mão na mão secundária.
const BAG_COLS := 6
const BAG_SLOT_PX := 46          # vagas de bolsa (topo da janela)
const SLOT_PX := 56

func _inventory(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	if UnlockSystem.is_unlocked(p, "bags"):       # introdução: vagas de bolsa só depois da Alquimista (§3.1)
		body.add_child(_bag_bar(p))
	var grid := GridContainer.new()
	grid.columns = BAG_COLS
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	grid.mouse_filter = Control.MOUSE_FILTER_STOP
	grid.set_drag_forwarding(Callable(), _can_drop_on_bag, _drop_on_bag)
	body.add_child(grid)
	var ids := p.inventory.keys()
	# equipamento primeiro (raridade maior antes), depois consumíveis, depois materiais
	ids.sort_custom(func(a, b): return _bag_key(a) < _bag_key(b))
	var n := 0
	for item_id in ids:
		var it: ItemDef = GameData.items.get(item_id)
		if it == null:
			continue
		grid.add_child(_bag_slot(it, int(p.inventory[item_id])))
		n += 1
	for i in range(maxi(0, int(ceil(maxi(p.bag_capacity(), n) / float(BAG_COLS))) * BAG_COLS - n)):
		grid.add_child(_bag_slot(null, 0, n + i >= p.bag_capacity()))
	body.add_child(UiKit.hsep(4))
	var foot := HBoxContainer.new()
	body.add_child(foot)
	var g := UiKit.label("◉ %d ouro" % p.gold, 15, UiKit.GOLD)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(g)
	foot.add_child(UiKit.label("%d itens" % p.inventory_weight(), 12, UiKit.MUTED))
	body.add_child(UiKit.para(KeyBindings.fill("Arraste: equipamento para o boneco ({ui_character}), poção para {potion_1} {potion_2} {potion_3}") + "  ·  clique: equipar / usar  ·  Shift+clique: arma na mão secundária", 11, UiKit.MUTED))

func _bag_key(item_id: String) -> String:
	var it: ItemDef = GameData.items.get(item_id)
	if it == null:
		return "9"
	var group := 0 if it.is_equipment() else (1 if it.type == ItemDef.Type.CONSUMABLE else 2)
	return "%d%d%s" % [group, 9 - it.rarity, it.name]

## Vagas de bolsa (estilo WoW): Balance.BAG_SLOTS quadrados com a bolsa vestida e o "+N", e o total de espaços.
## Clique na vaga = tirar; arrastar uma Bolsa Ampliada da grade sobre a vaga = vestir/trocar.
var bag_bar_slots: Array = []    # revisão (--bag_shot): os quadrados das vagas
func _bag_bar(p: SimEntity) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var title := UiKit.label("Bolsas", 13, UiKit.MUTED)
	title.custom_minimum_size = Vector2(52, 0)
	row.add_child(title)
	bag_bar_slots.clear()
	for i in range(Balance.BAG_SLOTS):
		var bid := str(p.bags[i]) if i < p.bags.size() else ""
		var it: ItemDef = GameData.items.get(bid) if bid != "" else null
		var box := PanelContainer.new()
		var sb := UiKit.panel_style(Color(0.05, 0.045, 0.07, 0.95) if it else Color(0.03, 0.03, 0.045, 0.6), UiKit.GOLD if it else Color(0.3, 0.27, 0.36), 5, 2 if it else 1)
		sb.set_content_margin_all(3)
		box.add_theme_stylebox_override("panel", sb)
		box.custom_minimum_size = Vector2(BAG_SLOT_PX, BAG_SLOT_PX)
		box.mouse_filter = Control.MOUSE_FILTER_STOP
		var holder := Control.new()
		holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(holder)
		if it:
			var icon := UiKit.item_icon(it, BAG_SLOT_PX - 6)
			icon.set_anchors_preset(Control.PRESET_FULL_RECT)
			holder.add_child(icon)
			var plus := UiKit.label("+%d" % ItemSystem.bag_size(bid), 12, UiKit.TEXT)
			plus.anchor_left = 1.0; plus.anchor_right = 1.0; plus.anchor_top = 1.0; plus.anchor_bottom = 1.0
			plus.offset_left = -30; plus.offset_right = 0; plus.offset_top = -17; plus.offset_bottom = 0
			plus.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			holder.add_child(plus)
			var tip := "[b]%s[/b]\n+%d espaços\n[color=#9f9]Clique: tirar  ·  arraste outra bolsa aqui para trocar[/color]" % [it.name, ItemSystem.bag_size(bid)]
			box.mouse_entered.connect(func(): show_tip(tip))
		else:
			var dash := UiKit.label("+", 18, Color(0.4, 0.37, 0.46), false)
			dash.set_anchors_preset(Control.PRESET_FULL_RECT)
			dash.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			dash.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			holder.add_child(dash)
			box.mouse_entered.connect(func(): show_tip("[b]Vaga de bolsa vazia[/b]\n[color=#9f9]Clique numa Bolsa Ampliada da bolsa ou arraste-a aqui[/color]"))
		box.mouse_exited.connect(hide_tip)
		box.gui_input.connect(_on_bag_bar_input.bind(i))
		box.set_drag_forwarding(Callable(), _can_drop_on_bag_bar, _drop_on_bag_bar.bind(i))
		row.add_child(box)
		bag_bar_slots.append(box)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(spacer)
	var used := p.inventory.size()
	var cap := p.bag_capacity()
	row.add_child(UiKit.label("Espaços: %d / %d" % [used, cap], 14, UiKit.GOLD if used < cap else Color(1.0, 0.45, 0.4)))
	return row

func _on_bag_bar_input(ev: InputEvent, i: int) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not ev.pressed and not _dragging:
		if Sim.unequip_bag(Sim.player, i):
			hide_tip()
			_rebuild("inventory")

func _can_drop_on_bag_bar(_at: Vector2, data: Variant) -> bool:
	return data is Dictionary and data.get("rx_drag") == "bag" and ItemSystem.bag_size(str(data["item"])) > 0

func _drop_on_bag_bar(_at: Vector2, data: Variant, i: int) -> void:
	Sim.equip_bag(Sim.player, str(data["item"]), i)
	_rebuild("inventory")

## `locked` = casa além da capacidade (só completa a linha da grade): mais apagada.
func _bag_slot(it: ItemDef, count: int, locked := false) -> Control:
	var box := PanelContainer.new()
	var border: Color = UiKit.rarity_color(it.rarity) if it and it.is_equipment() else Color(0.28, 0.25, 0.33)
	var sb := UiKit.panel_style(Color(0.05, 0.045, 0.07, 0.95), border, 5, 2 if it and it.rarity > 0 else 1)
	if locked:
		sb = UiKit.panel_style(Color(0.02, 0.02, 0.03, 0.35), Color(0.16, 0.15, 0.19), 5, 1)
	sb.set_content_margin_all(4)
	box.add_theme_stylebox_override("panel", sb)
	box.custom_minimum_size = Vector2(SLOT_PX, SLOT_PX)
	if it == null:
		box.set_drag_forwarding(Callable(), _can_drop_on_bag, _drop_on_bag)     # quadrado vazio também recebe
		return box
	var holder := Control.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(holder)
	var icon := UiKit.item_icon(it, SLOT_PX - 8)
	icon.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.add_child(icon)
	if icon is ColorRect:            # sem ícone: sigla curta por cima da cor
		var tag := UiKit.label(_bag_glyph(it), 12, Color(0.08, 0.06, 0.1), false)
		tag.set_anchors_preset(Control.PRESET_FULL_RECT)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		holder.add_child(tag)
	if count > 1:
		var c := UiKit.label(str(count), 12, UiKit.TEXT)
		c.anchor_left = 1.0; c.anchor_right = 1.0; c.anchor_top = 1.0; c.anchor_bottom = 1.0
		c.offset_left = -30; c.offset_right = 0; c.offset_top = -18; c.offset_bottom = 0
		c.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		holder.add_child(c)
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	box.mouse_entered.connect(func(): show_tip(UiKit.item_tooltip(it) + "\n[color=#9f9]%s[/color]" % _bag_hint(it)))
	box.mouse_exited.connect(hide_tip)
	box.gui_input.connect(_on_bag_input.bind(it))
	box.set_drag_forwarding(_drag_from_bag.bind(it), _can_drop_on_bag, _drop_on_bag)
	drag_sources[it.id] = box              # revisão (--hotbar_drag_check): onde está cada item na tela
	return box

# --- arrastar e soltar: bolsa -> slot do boneco equipa; slot -> bolsa desequipa ----------------
var _dragging := false           # o clique (soltar o botão) não vale se virou arrasto
var drag_sources := {}           # id de item/skill -> quadrado que se arrasta (só para a revisão com mouse simulado)

## Clique = apertar e soltar sem arrastar (no aperto ainda pode virar arrasto).
func _on_bag_input(ev: InputEvent, it: ItemDef) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if ev.pressed:
			_dragging = false
		elif not _dragging:
			_on_item_click(it)

func _drag_preview(it: ItemDef) -> Control:
	var wrap := Control.new()
	var ic := UiKit.item_icon(it, 52)
	ic.position = Vector2(-26, -26)
	ic.modulate.a = 0.9
	wrap.add_child(ic)
	return wrap

func _drag_from_bag(_at: Vector2, it: ItemDef) -> Variant:
	if GemsCatalog.is_gem(it.id):               # gema: para um engaste (aba Gemas ou o quadrado da peça, janela C)
		_dragging = true
		hide_tip()
		set_drag_preview(_drag_preview(it))
		return {"rx_drag": "gem", "item": it.id}
	if it.type == ItemDef.Type.CARD:            # carta: para o encaixe dela na aba Cartas (janela C)
		_dragging = true
		hide_tip()
		set_drag_preview(_drag_preview(it))
		return {"rx_drag": "card", "item": it.id}
	if not it.is_equipment() and not it.type == ItemDef.Type.CONSUMABLE:
		return null             # equipamento vai para o boneco; consumível para F1-F3 da barra; bolsa para uma vaga de bolsa
	_dragging = true
	hide_tip()
	set_drag_preview(_drag_preview(it))
	return {"rx_drag": "bag", "item": it.id}

func _drag_from_slot(_at: Vector2, slot: int) -> Variant:
	var it: ItemDef = Sim.player.equipment.get(slot)
	if it == null:
		return null
	_dragging = true
	hide_tip()
	set_drag_preview(_drag_preview(it))
	return {"rx_drag": "slot", "slot": slot}

func _can_drop_on_bag(_at: Vector2, data: Variant) -> bool:
	return data is Dictionary and data.get("rx_drag") in ["slot", "card_slot"]

func _drop_on_bag(_at: Vector2, data: Variant) -> void:
	if data.get("rx_drag") == "card_slot":
		var err := Sim.card_unsocket(Sim.player, str(data["slot"]))     # carta volta para a bolsa (grátis)
		if err != "":
			Events.notification.emit(err)
		return
	Sim.unequip(Sim.player, int(data["slot"]))

## Gema da bolsa num engaste do slot (GemTab): a sim decide (Sim.gem_socket_error).
func _can_drop_gem(_at: Vector2, data: Variant, slot: int) -> bool:
	return data is Dictionary and data.get("rx_drag") == "gem" and Sim.gem_socket_error(Sim.player, slot, str(data["item"])) == ""

func _drop_gem(_at: Vector2, data: Variant, slot: int) -> void:
	var err := Sim.gem_socket(Sim.player, slot, str(data["item"]))
	if err != "":
		Events.notification.emit(err)

## O item cabe nesse slot do boneco? (mesmo slot; anel em qualquer dos dois; arma de 1 mão na secundária se a classe usa)
func _fits_slot(it: ItemDef, slot: int) -> bool:
	if it == null or not it.is_equipment():
		return false
	if it.slot == ItemDef.Slot.RING and slot in [ItemDef.Slot.RING, ItemDef.Slot.RING2]:
		return Sim.equip_error(Sim.player, it) == ""
	if slot == ItemDef.Slot.OFFHAND and it.slot == ItemDef.Slot.WEAPON:
		return Sim.equip_error(Sim.player, it, true) == ""
	return it.slot == slot and Sim.equip_error(Sim.player, it) == ""

func _can_drop_on_slot(_at: Vector2, data: Variant, slot: int) -> bool:
	if data is Dictionary and data.get("rx_drag") == "gem":
		return _can_drop_gem(_at, data, slot)
	if not (data is Dictionary) or data.get("rx_drag") != "bag":
		return false
	return _fits_slot(GameData.items.get(str(data["item"])), slot)

func _drop_on_slot(_at: Vector2, data: Variant, slot: int) -> void:
	if data.get("rx_drag") == "gem":
		_drop_gem(_at, data, slot)
		return
	var it: ItemDef = GameData.items.get(str(data["item"]))
	if it == null:
		return
	Sim.equip(Sim.player, it.id, slot == ItemDef.Slot.OFFHAND and it.slot == ItemDef.Slot.WEAPON, slot)

func _bag_glyph(it: ItemDef) -> String:
	if it.is_equipment():
		return _slot_glyph(it)
	if it.type == ItemDef.Type.CONSUMABLE:
		return "POÇ" if it.id.begins_with("potion") else "USO"
	if it.type == ItemDef.Type.CARD:
		return "CAR"
	return it.name.substr(0, 3).to_upper()

func _bag_hint(it: ItemDef) -> String:
	if it.is_equipment():
		return "Clique: equipar" + ("  ·  Shift: mão secundária" if it.weapon_type in ItemDef.ONE_HANDED_MELEE else "")
	if it.consume.has("mvp_chest"):
		return "Clique: abrir e escolher 1 de 3 pacotes"
	if it.consume.has("bag"):
		return "Clique: vestir numa vaga livre  ·  arraste sobre uma vaga para trocar"
	if it.type == ItemDef.Type.CONSUMABLE:
		return KeyBindings.fill("Clique: usar  ·  arraste para {potion_1} {potion_2} {potion_3} (ou Shift+clique)")
	if it.type == ItemDef.Type.CARD:
		return KeyBindings.fill("Clique ou arraste para a aba Cartas ({ui_character}): encaixar  ·  repetida: venda no mercador")
	if GemsCatalog.is_gem(it.id):
		return KeyBindings.fill("Arraste para um engaste ({ui_character}, aba Gemas ou o quadrado da peça)")
	return "Material (venda no mercador ou use na forja)"

func _on_item_click(it: ItemDef) -> void:
	var p: SimEntity = Sim.player
	if Input.is_key_pressed(KEY_SHIFT) and it.type == ItemDef.Type.CONSUMABLE:
		# coloca no primeiro slot vazio (ou substitui o F1)
		var slot := 0
		for i in range(3):
			if p.potion_slots[i] == "" or p.potion_slots[i] == it.id:
				slot = i
				break
		Sim.set_potion_slot(p, slot, it.id)
		Events.notification.emit("%s → F%d" % [it.name, slot + 1])
		_rebuild("inventory")
		return
	if it.type == ItemDef.Type.CARD:
		CardUi.click_card(it)
		return
	if it.consume.has("mvp_chest"):           # Baú do MVP: escolha 1 de 3 pacotes (MvpUi)
		if hud and hud.mvp_ui:
			hud.mvp_ui.open_chest(it.id)
		return
	if it.is_equipment():
		# Shift+clique numa arma de 1 mão: mão secundária (empunhar duas)
		Sim.equip(p, it.id, Input.is_key_pressed(KEY_SHIFT) and it.weapon_type in ItemDef.ONE_HANDED_MELEE)
	elif it.consume.has("bag"):
		Sim.equip_bag(p, it.id)
		_rebuild("inventory")
	elif it.consume.get("buff") is Dictionary and bool(it.consume["buff"].get("food", false)):
		Sim.eat_food(p, it.id)                 # comida: come direto, não ocupa F1-F3
		_rebuild("inventory")
	elif it.type == ItemDef.Type.CONSUMABLE:
		for i in range(3):
			if p.potion_slots[i] == it.id:
				Sim.use_potion(p, i)
				return
		Sim.set_potion_slot(p, 2, it.id)
		Sim.use_potion(p, 2)

# ---------------------------------------------------------------------------
## Janela C compacta (estilo WoW): boneco 3D no meio, armadura à esquerda, joias e luvas à direita, armas embaixo;
## ao lado, a ficha em abas (Status / Conjuntos). O detalhe (o que cada atributo faz, stats raros, bônus dos conjuntos) fica nas dicas.
const CHAR_SLOT_PX := 46
const CHAR_PREVIEW := Vector2(152, 256)
const CHAR_STATS_W := 292
const CHAR_LEFT := [ItemDef.Slot.HEAD, ItemDef.Slot.CAPE, ItemDef.Slot.BODY, ItemDef.Slot.LEGS, ItemDef.Slot.BOOTS]
const CHAR_RIGHT := [ItemDef.Slot.AMULET, ItemDef.Slot.GLOVES, ItemDef.Slot.RING, ItemDef.Slot.RING2]
const CHAR_BOTTOM := [ItemDef.Slot.WEAPON, ItemDef.Slot.OFFHAND]
## nome curto do slot vazio (cabe no quadrado)
const SLOT_SHORT := {ItemDef.Slot.WEAPON: "Arma", ItemDef.Slot.OFFHAND: "Mão sec.", ItemDef.Slot.HEAD: "Cabeça", ItemDef.Slot.BODY: "Peito",
	ItemDef.Slot.LEGS: "Calça", ItemDef.Slot.GLOVES: "Luvas", ItemDef.Slot.BOOTS: "Botas", ItemDef.Slot.CAPE: "Capa",
	ItemDef.Slot.AMULET: "Amuleto", ItemDef.Slot.RING: "Anel", ItemDef.Slot.RING2: "Anel"}
const ATTR_DESC := {"FOR": "+ATK físico · bloqueio", "AGI": "+arco/adaga · +crítico físico · +esquiva", "VIT": "+HP · +DEF física",
	"WILL": "+cura · +MP · +DEF mágica", "INT": "+dano mágico · +crítico mágico"}
var _char_tab := "status"           # "status" | "sets" | "cards" | "gems" | "mount"
var char_slots := {}                # slot -> quadrado do boneco (checks e revisão)
var card_sockets := {}              # encaixe de carta -> quadrado (aba Cartas; checks e revisão)
var gem_sockets := {}               # "<slot>:<i>" -> engaste de gema (aba Gemas; checks e revisão)

func _character(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	char_slots.clear()
	var head := HBoxContainer.new()
	body.add_child(head)
	var nm := UiKit.label("%s — %s Lv.%d" % [p.name, p.class_def.name, p.level], 15, UiKit.GOLD)
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nm.clip_text = true
	head.add_child(nm)
	var info := "%s  ·  pontos %d" % [p.class_def.role, p.mastery_points]
	if Sim.has_ascension(p):
		info += "  ·  ascensão %d" % Sim.asc_points(p)
	var il := UiKit.label(info + "  ·  quests %d" % p.quests_completed.size(), 12, UiKit.MUTED)
	head.add_child(il)
	_tip_on(il, "Função da classe · pontos de skill para gastar na teia (%s)%s · quests completadas" % [KeyBindings.label("ui_skills")," · pontos de ascensão" if Sim.has_ascension(p) else ""])
	var honor := p.honor_title()
	if honor != "":                  # título de honra (Prova 45): só fama, 0 poder
		var tl := UiKit.label("Título: %s" % honor, 13, Color(1.0, 0.85, 0.45))
		body.add_child(tl)
		_tip_on(tl, "Título de honra ganho numa prova. Não muda atributos.")
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	body.add_child(row)
	# boneco: colunas de slots dos lados da prévia, armas embaixo dela
	var doll := HBoxContainer.new()
	doll.add_theme_constant_override("separation", 6)
	row.add_child(doll)
	doll.add_child(_char_column(p, CHAR_LEFT))
	var mid := VBoxContainer.new()
	mid.add_theme_constant_override("separation", 6)
	doll.add_child(mid)
	mid.add_child(_preview(p))
	var arms := HBoxContainer.new()
	arms.alignment = BoxContainer.ALIGNMENT_CENTER
	arms.add_theme_constant_override("separation", 10)
	mid.add_child(arms)
	for slot in CHAR_BOTTOM:
		arms.add_child(_char_slot(p, slot))
	var right := _char_column(p, CHAR_RIGHT)
	right.alignment = BoxContainer.ALIGNMENT_CENTER
	doll.add_child(right)
	# ficha
	var side := VBoxContainer.new()
	side.custom_minimum_size.x = CHAR_STATS_W
	side.add_theme_constant_override("separation", 3)
	row.add_child(side)
	var tabs := GridContainer.new()                 # 6 abas em 2 linhas de 3 (cabe na largura do painel)
	tabs.columns = 3
	tabs.add_theme_constant_override("h_separation", 3)
	tabs.add_theme_constant_override("v_separation", 3)
	side.add_child(tabs)
	var n_sets := p.stats.active_sets.size()          # só conjuntos (a arma lendária não é conjunto nem peça)
	var n_cards := p.cards.size()
	for t in [["status", "Status"], ["sets", "Conjuntos" + (" (%d)" % n_sets if n_sets > 0 else "")], ["cards", "Cartas" + (" (%d)" % n_cards if n_cards > 0 else "")], ["gems", "Gemas"], ["mount", "Montaria"], ["prof", "Profissões"]]:
		var tb := UiKit.button(t[1], _set_char_tab.bind(t[0]), 0)
		tb.add_theme_font_size_override("font_size", 12)
		tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tb.toggle_mode = true
		tb.button_pressed = _char_tab == t[0]
		tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tabs.add_child(tb)
	if _char_tab == "sets":
		_char_sets(p, side)
	elif _char_tab == "cards":
		CardUi.sockets_tab(self, p, side)
	elif _char_tab == "gems":                   # aba Gemas (profissoes.md §3.4)
		GemTab.build(self, p, side)
	elif _char_tab == "mount":                  # aba Montaria (mvp-premios.md §3.5)
		MountTab.build(self, p, side)
	elif _char_tab == "prof":                   # Profissões (profissoes.md §3.6)
		ProfessionsUi.build(self, p, side)
	else:
		_char_status(p, side)

func _set_char_tab(t: String) -> void:
	_char_tab = t
	_rebuild("character")

func _char_column(p: SimEntity, slots: Array) -> VBoxContainer:
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	for slot in slots:
		col.add_child(_char_slot(p, slot))
	return col

## Quadrado do boneco: ícone com a borda da raridade (vazio: nome curto do slot); clique ou arrastar para a bolsa desequipa,
## soltar um item da bolsa equipa.
func _char_slot(p: SimEntity, slot: int) -> Control:
	var it: ItemDef = p.equipment.get(slot)
	var box := PanelContainer.new()
	var border: Color = UiKit.rarity_color(it.rarity) if it else Color(0.3, 0.28, 0.35)
	var sb := UiKit.panel_style(Color(0.06, 0.05, 0.08, 0.95), border, 5, 2 if it and it.is_legendary() else 1)
	sb.set_content_margin_all(3)
	box.add_theme_stylebox_override("panel", sb)
	box.custom_minimum_size = Vector2(CHAR_SLOT_PX, CHAR_SLOT_PX)
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	if it:
		var icon := UiKit.item_icon(it, CHAR_SLOT_PX - 6)
		box.add_child(icon)
		if icon is ColorRect:            # sem ícone: sigla por cima da cor
			var tag := UiKit.label(_slot_glyph(it), 12, Color(0.08, 0.06, 0.1), false)
			tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
			box.add_child(tag)
		box.mouse_entered.connect(func(): show_tip(UiKit.item_tooltip(it) + "\n[color=#9f9]Clique ou arraste para a bolsa: desequipar[/color]"))
		box.gui_input.connect(_on_slot_input.bind(slot))
		var gp := GemTab.pips(p, slot)           # engastes de gema da peça (cheio/vazio)
		if gp:
			box.add_child(gp)
	else:
		var tag := UiKit.label(SLOT_SHORT.get(slot, "-"), 9, Color(0.5, 0.48, 0.55), false)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		tag.clip_text = true
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(tag)
		box.mouse_entered.connect(func(): show_tip("[b]%s[/b]\n[color=#aaa]Vazio — arraste um item da bolsa para cá[/color]" % UiKit.slot_name(slot)))
	box.mouse_exited.connect(hide_tip)
	box.set_drag_forwarding(_drag_from_slot.bind(slot) if it else Callable(), _can_drop_on_slot.bind(slot), _drop_on_slot.bind(slot))
	char_slots[slot] = box
	return box

## Dica ao passar o mouse num controle da ficha.
func _tip_on(c: Control, text: String) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.mouse_entered.connect(show_tip.bind(text))
	c.mouse_exited.connect(hide_tip)

## Grupo da ficha: título (com "+N" quando há stats raros na dica) e pares nome/valor em 2 colunas.
func _char_group(parent: VBoxContainer, title: String, pairs: Array, extra: Array = [], tips: Dictionary = {}) -> void:
	var h := HBoxContainer.new()
	parent.add_child(h)
	var t := UiKit.label(title, 13, UiKit.GOLD)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(t)
	var tip := "[b]%s[/b]" % title
	for e in extra:
		tip += "\n%s: [color=#ffd966]%s[/color]" % [e[0], e[1]]
	if not extra.is_empty():
		var more := UiKit.label("+%d ⓘ" % extra.size(), 11, UiKit.MUTED)
		h.add_child(more)
		_tip_on(h, tip)
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 1)
	parent.add_child(g)
	for pr in pairs:
		var k := UiKit.label(pr[0], 13, UiKit.MUTED)
		k.custom_minimum_size.x = 66
		var v := UiKit.label(pr[1], 13)
		v.custom_minimum_size.x = 68
		g.add_child(k)
		g.add_child(v)
		if tips.has(pr[0]):
			_tip_on(k, tips[pr[0]])
			_tip_on(v, tips[pr[0]])

## Linhas extras do grupo "Ataque" da ficha C ([rótulo, valor]; só o que é > 0). Ex.: [["Ameaça", "+10%"]].
static func char_atk_extra(s: Stats) -> Array:
	var atk_extra: Array = []
	for e in [[s.attack_speed, "Veloc. de ataque", "+%.0f%%"], [s.lifesteal, "Roubo de vida", "%.1f%%"], [s.cdr, "Recarga", "-%.0f%%"],
			[s.backstab, "Pelas costas", "+%.0f%%"], [s.fire_pct, "Dano de fogo", "+%.0f%%"], [s.frost_pct, "Dano de gelo", "+%.0f%%"],
			[s.storm_pct, "Dano de raio", "+%.0f%%"], [s.echo_chance, "Eco do golpe", "%.0f%%"], [s.hit_poison, "Veneno na lâmina", "%.0f/s"],
			[s.threat_pct, "Ameaça", "+%.0f%%"], [s.vit_dmg_pct, "Dano pela VIT", "+%.0f%%"],
			[s.falcon_pct, "Mergulho do falcão", "+%.0f%%"]]:     # garras da teia de ascensão (mergulho sozinho e a skill Mergulho)
		if float(e[0]) > 0.0:
			atk_extra.append([e[1], e[2] % float(e[0])])
	if s.titan_pair or s.titan_claws:          # Empunhadura/Garras de Titã: a 2ª arma vai no golpe duplo, não no ATK (TitanSystem)
		atk_extra.append(["Golpe duplo" if s.titan_pair else "Garras de Titã", titan_text(s)])
	return atk_extra

func _char_status(p: SimEntity, side: VBoxContainer) -> void:
	var s := p.stats
	var attr_pairs: Array = []
	var attr_tips := {}
	for a in Balance.ATTRS:
		attr_pairs.append([a, str(s.attrs[a])])
		var extra := ""
		if a == "AGI":           # esquiva passiva: quanto desta AGI vira esquiva (a do Assassino soma por cima)
			extra = "\nEsquiva pela AGI: %.1f%% (chance de evitar um golpe direto inteiro; teto %.0f%%)" % [Stats.agi_evasion(float(s.attrs[a]) / Balance.ATTR_SCALE), Balance.EVASION_CAP]
		for src in s.attr_converted:         # Druida: a forma/arma converte atributos
			var cv: Dictionary = s.attr_converted[src]
			if src == a:
				extra += "\n[color=#9c6]%d convertidos em %s pela forma.[/color]" % [int(cv["n"]), str(cv["to"])]
			elif str(cv["to"]) == a:
				extra += "\n[color=#9c6]+%d vindos de %s pela forma.[/color]" % [int(cv["n"]), str(src)]
		attr_tips[a] = "[b]%s[/b]\n%s%s\n[color=#aaa]Vem do equipamento e dos nós de atributo da teia.[/color]" % [UiKit.attr_name(a), ATTR_DESC.get(a, ""), extra]
	_char_group(side, "Atributos", attr_pairs, [], attr_tips)
	var atk_extra: Array = char_atk_extra(s)
	_char_group(side, "Ataque", [["ATK", "%.0f" % s.patk], ["MATK", "%.0f" % s.matk],
		["Crít.", "%.1f%%" % s.crit_phys], ["Crít. mág.", "%.1f%%" % s.crit_mag]], atk_extra)
	var def_extra: Array = []
	if s.has_shield:                     # a redução do bloqueio vai para os extras: a esquiva (AGI + Assassino) fica sempre à vista
		def_extra.append(["Redução no bloqueio", "%.0f%%" % s.block_reduction])
	for e in [[s.dr_pct, "Dano recebido", "-%.0f%%"], [s.thorns_pct, "Espinhos", "%.0f%%"]]:
		if float(e[0]) > 0.0:
			def_extra.append([e[1], e[2] % float(e[0])])
	_char_group(side, "Defesa", [["DEF", "%.0f" % s.pdef], ["MDEF", "%.0f" % s.mdef],
		["Bloqueio", "%.0f%%" % s.block_chance if s.has_shield else "—"], ["Esquiva", "%.1f%%" % s.evasion]], def_extra)
	var res_extra: Array = []
	for e in [[s.buff_duration, "Duração das bênçãos", "+%.0f%%"], [s.radiance, "Radiância", "%.0f%%"], [s.pet_power, "Companheiro", "+%.0f%%"],
			[s.ward_pct, "Cura em barreira", "%.0f%%"]]:
		if float(e[0]) > 0.0:
			res_extra.append([e[1], e[2] % float(e[0])])
	_char_group(side, "Recursos", [["HP", "%d/%d" % [int(p.hp), int(s.max_hp)]], ["MP", "%d/%d" % [int(p.mp), int(s.max_mp)]],
		["Cura", "x%.2f" % s.heal_power], ["Veloc.", "%.1f" % s.move_speed]], res_extra)

## Aba Conjuntos: um cartão por conjunto vestido — nome, peças de armadura (as 5 que contam; a que falta fica apagada)
## e os bônus de 2 a 5 peças (ativos em dourado). Com 2+ conjuntos o cartão encolhe (bônus viram selos, texto na dica).
## A arma lendária vem num cartão próprio embaixo (tem efeito próprio, não conta nas peças).
const SET_ICON_PX := 36
const SET_ICON_SMALL := 28
func _char_sets(p: SimEntity, side: VBoxContainer) -> void:
	var s := p.stats
	if s.active_sets.is_empty() and s.legend.is_empty() and s.shield_passive.is_empty():
		side.add_child(UiKit.para("Nenhuma peça de conjunto. Lendários caem a cada 5 níveis (chefes dropam mais).", 12, UiKit.MUTED))
		return
	var compact := s.active_sets.size() > 1
	for set_id in s.active_sets:
		var sd: SetDef = GameData.sets.get(set_id)
		if sd != null:
			_char_set_card(p, sd, int(s.active_sets[set_id]), compact, side)
	if not s.legend.is_empty():
		_char_legend_card(p, side)
	if not s.shield_passive.is_empty():
		_char_legend_card(p, side, true)          # escudo lendário com papel (Determinação): cartão próprio

## Peças de armadura do conjunto (as que contam), na ordem do SetDef.
static func set_armor_items(sd: SetDef) -> Array:
	var out: Array = []
	for pid in sd.armor:
		var it: ItemDef = GameData.items.get(pid)
		if it:
			out.append(it)
	return out

## A peça está vestida? (cópia aprimorada `<id>+N` conta como a base)
static func set_piece_worn(p: SimEntity, it: ItemDef) -> bool:
	for slot in p.equipment:
		var eq: ItemDef = p.equipment[slot]
		if eq and (eq.id == it.id or eq.base_id == it.id):
			return true
	return false

func _char_set_card(p: SimEntity, sd: SetDef, n: int, compact: bool, side: VBoxContainer) -> void:
	var full := n >= sd.armor.size()
	var card := PanelContainer.new()
	var sb := UiKit.panel_style(Color(0.1, 0.08, 0.13, 0.9), UiKit.rarity_color(4) if full else UiKit.SLOT_EDGE, 4, 1)
	sb.set_content_margin_all(5)
	card.add_theme_stylebox_override("panel", sb)
	side.add_child(card)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 3)
	card.add_child(v)
	# cabeçalho: nome · peças n/5 (dica = bloco inteiro do conjunto)
	var head := HBoxContainer.new()
	v.add_child(head)
	var t := UiKit.label(sd.name, 13, UiKit.rarity_color(4))
	t.clip_text = true
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(t)
	var cnt := UiKit.label("%d/%d peças" % [n, sd.armor.size()], 12, UiKit.GOLD if full else UiKit.MUTED)
	head.add_child(cnt)
	_tip_on(head, UiKit.set_block(sd.id).strip_edges())
	# peças de armadura: vestida = ícone cheio com a borda da raridade; faltando = apagada
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	v.add_child(row)
	var px := SET_ICON_SMALL if compact else SET_ICON_PX
	for it in set_armor_items(sd):
		row.add_child(_set_piece_icon(p, it, px))
	if not compact:
		var lv := UiKit.label("Lv %d%s" % [sd.level, "\nFusão" if sd.is_hybrid() else "\nÁpice" if sd.is_apex() else ""], 11, UiKit.MUTED)
		lv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		lv.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		row.add_child(lv)
	# bônus 2..5 em ordem
	var ks := sd.bonuses.keys()
	ks.sort()
	if compact:
		var gap := Control.new()
		gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(gap)
		for k in ks:
			row.add_child(_set_bonus_badge(int(k), n >= int(k), UiKit.set_bonus_text(sd.bonuses[k])))
		return
	for k in ks:
		var on := n >= int(k)
		var br := HBoxContainer.new()
		br.add_theme_constant_override("separation", 5)
		v.add_child(br)
		br.add_child(_set_bonus_badge(int(k), on, ""))
		var txt := UiKit.para(UiKit.set_bonus_text(sd.bonuses[k]), 11, Color(1.0, 0.85, 0.4) if on else Color(0.5, 0.48, 0.52))
		txt.max_lines_visible = 2
		txt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		br.add_child(txt)
		_tip_on(br, "[b](%d peças)[/b] %s\n[color=%s]%s[/color]" % [int(k), UiKit.set_bonus_text(sd.bonuses[k]),
			"#9f9" if on else "#aaa", "Ativo" if on else "Falta%s %d peça%s" % ["m" if int(k) - n > 1 else "", int(k) - n, "s" if int(k) - n > 1 else ""]])

## Ícone de uma peça do conjunto: cheio se vestida, apagado (e borda cinza) se faltando; dica com o item.
func _set_piece_icon(p: SimEntity, it: ItemDef, px: int) -> Control:
	var worn := set_piece_worn(p, it)
	var box := PanelContainer.new()
	var sb := UiKit.panel_style(Color(0.06, 0.05, 0.08, 0.95), UiKit.rarity_color(it.rarity) if worn else Color(0.3, 0.28, 0.35), 4, 1)
	sb.set_content_margin_all(1)
	box.add_theme_stylebox_override("panel", sb)
	box.custom_minimum_size = Vector2(px, px)
	var icon := UiKit.item_icon(it, px - 2)
	if not worn:
		icon.modulate = Color(0.55, 0.55, 0.6, 0.35)
	box.add_child(icon)
	box.set_meta("worn", worn)
	_tip_on(box, UiKit.item_tooltip(it) + ("\n[color=#9f9]Vestida[/color]" if worn else "\n[color=#f99]Falta esta peça[/color]"))
	return box

## Selo "(N)" do bônus de N peças: dourado cheio quando ativo, contorno cinza quando não.
func _set_bonus_badge(k: int, on: bool, tip: String) -> Control:
	var box := PanelContainer.new()
	var sb := UiKit.panel_style(Color(0.55, 0.38, 0.08, 0.95) if on else Color(0.1, 0.09, 0.12, 0.9),
		Color(1.0, 0.85, 0.4) if on else Color(0.35, 0.33, 0.4), 3, 1)
	sb.content_margin_left = 4; sb.content_margin_right = 4; sb.content_margin_top = 0; sb.content_margin_bottom = 0
	box.add_theme_stylebox_override("panel", sb)
	box.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	box.set_meta("active", on)
	var l := UiKit.label(str(k), 11, Color(1, 0.95, 0.8) if on else Color(0.55, 0.53, 0.58))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.custom_minimum_size.x = 10
	box.add_child(l)
	if tip != "":
		_tip_on(box, "[b](%d peças)[/b] %s\n[color=%s]%s[/color]" % [k, tip, "#9f9" if on else "#aaa", "Ativo" if on else "Inativo"])
	else:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box

## Cartão da arma lendária: ícone, nome e o efeito (1 linha; inteiro na dica). `shield` = o do escudo (Determinação).
func _char_legend_card(p: SimEntity, side: VBoxContainer, shield := false) -> void:
	var le: Dictionary = p.stats.shield_passive if shield else p.stats.legend
	var wpn: ItemDef = null
	for slot in ([ItemDef.Slot.OFFHAND] if shield else [ItemDef.Slot.WEAPON, ItemDef.Slot.OFFHAND]):
		var it: ItemDef = p.equipment.get(slot)
		if it and not it.legend_effect.is_empty() and wpn == null and (shield or str(it.legend_effect.get("kind", "")) != "determination"):
			wpn = it
	var card := PanelContainer.new()
	var sb := UiKit.panel_style(Color(0.1, 0.08, 0.13, 0.9), UiKit.SLOT_EDGE, 4, 1)
	sb.set_content_margin_all(5)
	card.add_theme_stylebox_override("panel", sb)
	side.add_child(card)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	card.add_child(h)
	if wpn:
		var ic := UiKit.item_icon(wpn, SET_ICON_PX)
		ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		h.add_child(ic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	var head := "Escudo lendário" if shield else "Arma lendária"
	var t := UiKit.label("%s: %s" % [head, str(le.get("name", "?"))], 12, UiKit.rarity_color(4))
	t.clip_text = true
	v.add_child(t)
	var full := UiKit.legend_effect_text(le)
	var d := UiKit.para(full, 11, UiKit.MUTED)
	d.max_lines_visible = 1            # 1 linha: cabe junto do híbrido (bônus de Fusão em 2 linhas); inteiro na dica
	d.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(d)
	_tip_on(card, "[b]%s[/b]\n" % head + full + "\n[color=#aaa]Efeito próprio: não conta nas peças do conjunto.[/color]")

func _on_slot_input(ev: InputEvent, slot: int) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if ev.pressed:
			_dragging = false
		elif not _dragging:
			Sim.unequip(Sim.player, slot)

## Sigla curta do item no quadrado do slot (tipo de arma ou estilo da armadura).
func _slot_glyph(it: ItemDef) -> String:
	if it.weapon_type != "":
		return GearCatalog.WEAPON_NAMES.get(it.weapon_type, it.weapon_type).substr(0, 3).to_upper()
	return {"plate": "PLA", "leather": "CRO", "cloth": "TEC", "cape": "CAP"}.get(it.armor_style, "PLA" if it.armor_style != "" else "JOI")

## Prévia 3D do personagem com o equipamento atual (SubViewport com mundo próprio).
## Gira devagar sozinho; arrastar com o mouse gira na mão.
func _preview(p: SimEntity) -> Control:
	var cont := UiKit.preview_stage(CHAR_PREVIEW, Vector3(0, 1.25, 4.9), Vector3(0, 0.86, 0), true)
	var vp: SubViewport = cont.get_child(0)
	# chão: disco escuro suave sob os pés
	var disc := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.65
	cm.bottom_radius = 0.65
	cm.height = 0.02
	disc.mesh = cm
	disc.material_override = Materials.flat(Color(0.0, 0.0, 0.0, 0.35), true)
	vp.add_child(disc)
	var k := KitModel.create(str(p.look.get("sex", p.class_def.body_type)), p.class_def.hair_color, 0.012, p.class_def.id)
	if k:
		vp.add_child(k)
		k.apply_look(p.look)
		k.apply_equipment(p.equipment)
		k.rotation.y = _preview_yaw
		var idle := k.resolve("idle")
		if idle != "":
			k.anim.play(idle)
	_preview_model = k
	cont.gui_input.connect(_on_preview_input)
	cont.mouse_filter = Control.MOUSE_FILTER_STOP
	return cont

func _on_preview_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion and (ev.button_mask & MOUSE_BUTTON_MASK_LEFT) and _preview_model:
		_preview_drag = 2.0
		_preview_yaw += ev.relative.x * 0.012
		_preview_model.rotation.y = _preview_yaw

# ---------------------------------------------------------------------------
## Janela K: teia de skills (estilo Path of Exile) — braços por ramo (Geral + builds) saindo do início, skills
## quadradas no braço, maestria (círculo) e evoluções (losango) ao lado, atributos (bolinhas) e notáveis (círculos com
## pedra) entre elas, anéis ligando os braços. Dourado = comprado, verde = dá pra comprar agora, cinza = bloqueado.
const TREE_PX := Vector2(840, 620)
const NODE_PX := {"start": 48, "skill": 40, "skill_up": 40, "talent": 26, "mastery": 24, "skill_quick": 24, "skill_charge": 24, "notable": 30, "stat": 16}
const TREE_ROW_PX := 72.0       # px por unidade da árvore na vertical: ramo comprido rola em vez de apertar as linhas
const TREE_TOP := 126.0         # espaço do nó inicial (e dos rótulos das evoluções do dash) e dos títulos dos painéis
const C_OWNED := Color(1.0, 0.8, 0.35)
const C_CAN := Color(0.45, 1.0, 0.5)
const C_LOCK := Color(0.32, 0.3, 0.36)
const C_TALENT_TAG := Color(0.86, 0.72, 1.0)
const STAT_COLORS := {"def": Color(0.55, 0.75, 1.0), "atk": Color(1.0, 0.62, 0.38), "mag": Color(0.78, 0.6, 1.0),
	"heal": Color(0.5, 0.95, 0.6), "move": Color(0.45, 0.9, 0.9)}

var _skills_tab := "tree"          # "tree" (árvore por ramo) | "picks" (talentos de escolha) | "asc" (teia de ascensão)
var _web_asc := false              # a teia desenhada agora é a de ascensão (GameData.asc_trees; nós em p.asc_tree)

func _skills(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 6)
	body.add_child(top)
	var has_asc: bool = GameData.asc_trees.has(p.class_def.id)
	if _skills_tab == "asc" and not has_asc:
		_skills_tab = "tree"
	var pts := UiKit.label("Pontos de ascensão: %d" % Sim.asc_points(p) if _skills_tab == "asc" else "Pontos de skill: %d" % p.mastery_points, 16, UiKit.GOLD)
	top.add_child(pts)
	var gap := Control.new()
	gap.custom_minimum_size.x = 18
	top.add_child(gap)
	var open_picks := _picks_open(p)
	var talents_on := UnlockSystem.is_unlocked(p, "talents")     # introdução: a aba Talentos aparece no 5 (§3.2)
	if _skills_tab == "picks" and not talents_on:
		_skills_tab = "tree"
	var tabs: Array = [["tree", "Teia"]]
	if talents_on:
		tabs.append(["picks", "Talentos" + (" (%d)" % open_picks if open_picks > 0 else "")])
	if has_asc:                       # classe com conteúdo de ascensão: aba própria (pontos e nós separados da teia comum)
		var asc_left: int = Sim.asc_points(p)
		tabs.append(["asc", "Ascensão" + (" (%d)" % asc_left if asc_left > 0 else "")])
	for t in tabs:
		var tb := UiKit.button(t[1], _set_skills_tab.bind(t[0]), 110)
		tb.toggle_mode = true
		tb.button_pressed = _skills_tab == t[0]
		if t[0] == "picks" and open_picks > 0 and _skills_tab != "picks":
			tb.add_theme_color_override("font_color", C_CAN)
		elif t[0] == "asc" and Sim.asc_points(p) > 0 and _skills_tab != "asc":
			tb.add_theme_color_override("font_color", C_CAN)
		top.add_child(tb)
	if _skills_tab in ["tree", "picks"]:
		_rec_bar(p, top)
	var fill := Control.new()
	fill.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(fill)
	if not rec_plan.is_empty():
		top.add_child(UiKit.label("Recomendado (%s): %d compra(s) em azul. Confirme ou cancele." % [_rec_build_name(p), rec_plan.size()], 12, C_REC))
	elif _skills_tab == "tree":
		top.add_child(UiKit.label("■ skill aprimorada  ◆ evolução  • ágil  ◉ notável  · atributo    dourado = comprado  verde = disponível", 12, UiKit.MUTED))
	elif _skills_tab == "asc":
		var why := "" if Sim.has_ascension(p) else "  · liberada no nível %d com a missão de ascensão" % Balance.ASC_LEVEL
		top.add_child(UiKit.label("%d pontos por nível (%d-%d), %d (%d-%d) + %d da missão · skills vão nas teclas %s%s" % [Balance.ASC_POINTS_PER_LEVEL,
			Balance.ASC_LEVEL, Balance.ASC_ACT2_MAX_LEVEL, Balance.ASC_POINTS_PER_LEVEL_LATE, Balance.ASC_ACT2_MAX_LEVEL + 1, Balance.ASC_MAX_LEVEL,
			Balance.ASC_QUEST_POINTS, KeyBindings.fill("{skill_7} {skill_8} {skill_9} {skill_10}"), why], 12, UiKit.MUTED))
	else:
		top.add_child(UiKit.label("Talentos de classe: um por linha (a cada 5 níveis) · grátis · trocar: na cidade", 12, UiKit.MUTED))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	body.add_child(row)
	row.add_child(_tree_view(p, _skills_tab == "asc") if _skills_tab != "picks" else _picks_view(p))
	row.add_child(_bar_column(p))

func _set_skills_tab(t: String) -> void:
	_skills_tab = t
	rec_plan = []
	_picks_jump = true
	_rebuild("skills")

## "Recomendado" (GDD introducao-de-sistemas §3.4/§9.3): a prévia acende em azul o que o bot da build compraria
## (Sim.recommend_web / recommend_picks); Confirmar compra pela sim, Cancelar apaga. Só gasta pontos livres.
const C_REC := Color(0.45, 0.75, 1.0)
var rec_plan: Array = []          # nós propostos (prévia aberta); [] = sem prévia
var rec_tab := ""                 # aba em que a prévia foi feita

func _rec_bar(p: SimEntity, top: HBoxContainer) -> void:
	if rec_plan.is_empty() or rec_tab != _skills_tab:
		rec_plan = []
		var b := UiKit.button("Recomendado", _rec_preview, 120)
		b.tooltip_text = "Mostra (em azul) o que um aventureiro da sua build escolheria.\nNada é comprado até você confirmar."
		top.add_child(b)
		return
	var ok := UiKit.button("Confirmar (%d)" % rec_plan.size(), _rec_confirm, 120)
	ok.add_theme_color_override("font_color", C_REC)
	top.add_child(ok)
	top.add_child(UiKit.button("Cancelar", _rec_cancel, 90))

## Abre a prévia na aba atual (revisão e testes também chamam).
func _rec_preview() -> void:
	var p: SimEntity = Sim.player
	if p == null:
		return
	rec_tab = _skills_tab
	rec_plan = Sim.recommend_picks(p) if _skills_tab == "picks" else (Sim.recommend_asc(p) if _skills_tab == "asc" else Sim.recommend_web(p))
	if rec_plan.is_empty():
		Events.notification.emit("Nada a recomendar agora: sem pontos livres ou sem escolha aberta.")
	_rebuild("skills")

func _rec_confirm() -> void:
	var p: SimEntity = Sim.player
	if p and not rec_plan.is_empty():
		Sim.apply_plan(p, rec_plan)
	rec_plan = []
	_rebuild("skills")

func _rec_cancel() -> void:
	rec_plan = []
	_rebuild("skills")

func _rec_build_name(p: SimEntity) -> String:
	var bid := Sim.main_build(p)
	return str(p.class_def.build_by_id(bid).get("name", bid)) if p.class_def else bid

## Linhas de talento liberadas pelo nível e ainda sem escolha (o número na aba).
func _picks_open(p: SimEntity) -> int:
	var tr: Dictionary = GameData.trees.get(p.class_def.id, {})
	if tr.is_empty():
		return 0
	var rows := {}
	var done := {}
	for nid in tr["nodes"]:
		var n: Dictionary = tr["nodes"][nid]
		if n["kind"] != "pick" or p.level < int(n["level"]):
			continue
		rows[n["group"]] = true
		if p.tree.has(nid):
			done[n["group"]] = true
	return rows.size() - done.size()

## Aba Talentos: talentos de classe (ClassTalentsCatalog), uma linha a cada 5 níveis com 3 cartões; o escolhido fica
## dourado. Grátis, um por linha, trocar na cidade.
const KIND_COLORS := {"permanente": Color(1.0, 0.8, 0.4), "aura": Color(0.45, 0.85, 1.0), "invocação": Color(0.7, 0.95, 0.55),
	"sobrevivência": Color(0.55, 0.95, 0.75), "dano": Color(1.0, 0.55, 0.45), "utilidade": Color(0.82, 0.72, 1.0)}

var _picks_jump := true          # aba Talentos recém-aberta: rola a janela até a linha liberada mais nova

func _picks_view(p: SimEntity) -> Control:
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.03, 0.03, 0.05, 0.95), Color(0.3, 0.26, 0.36), 6, 1))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = TREE_PX
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	frame.add_child(scroll)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(v)
	var tr: Dictionary = GameData.trees.get(p.class_def.id, {})
	var rows := {}
	for nid in tr.get("nodes", {}):
		var n: Dictionary = tr["nodes"][nid]
		if n["kind"] == "pick":
			if not rows.has(n["group"]):
				rows[n["group"]] = []
			rows[n["group"]].append(n)
	var keys := rows.keys()
	keys.sort_custom(func(a, b): return int(str(a).get_slice("_", 1)) < int(str(b).get_slice("_", 1)))
	var newest: Control = null          # 9 linhas (5..45) não cabem na janela: abre na liberada mais nova
	for g in keys:
		var opts: Array = rows[g]
		opts.sort_custom(func(a, b): return a["pos"].x < b["pos"].x)
		var lv: int = int(opts[0]["level"])
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		v.add_child(line)
		if p.level >= lv:
			newest = line
		var lvl := UiKit.label("Nv %d" % lv, 14, UiKit.GOLD if p.level >= lv else Color(1.0, 0.62, 0.5))
		lvl.custom_minimum_size.x = 50
		lvl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		line.add_child(lvl)
		for n in opts:
			line.add_child(_pick_card(p, n))
	if _picks_jump and newest:
		_picks_jump = false
		_show_pick_row.call_deferred(newest)
	return frame

func _show_pick_row(line: Control) -> void:
	await get_tree().process_frame
	if is_instance_valid(line) and wins.has("skills") and is_instance_valid(wins["skills"]["scroll"]):
		(wins["skills"]["scroll"] as ScrollContainer).ensure_control_visible(line)

func _pick_card(p: SimEntity, n: Dictionary) -> Control:
	var owned := p.tree.has(n["id"])
	var why := Sim.tree_block_reason(p, n["id"])
	var can := why == "" and not owned
	var o: Dictionary = GameData.class_talents.get(n["ref"], {})
	var kind: String = o.get("kind", "utilidade")
	var col: Color = KIND_COLORS.get(kind, UiKit.TEXT)
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(250, 104)
	var border := C_OWNED if owned else (C_CAN if can else C_LOCK)
	var bg := Color(0.16, 0.13, 0.07) if owned else (Color(0.07, 0.12, 0.08) if can else Color(0.07, 0.065, 0.09))
	if rec_plan.has(n["id"]):                # prévia do Recomendado
		border = C_REC
		bg = Color(0.06, 0.1, 0.16)
	for state in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, UiKit.panel_style(bg.lightened(0.08) if state == "hover" else bg, border.lightened(0.2) if state == "hover" else border, 8, 2 if owned or can else 1))
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 1)
	tv.set_anchors_preset(Control.PRESET_FULL_RECT)
	tv.offset_left = 9; tv.offset_right = -7; tv.offset_top = 5; tv.offset_bottom = -4
	tv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(tv)
	var head := HBoxContainer.new()
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tv.add_child(head)
	var nm := UiKit.label(str(n["name"]), 14, C_OWNED if owned else (UiKit.TEXT if p.level >= int(n["level"]) else UiKit.MUTED))
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nm.clip_text = true
	nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_child(nm)
	var tag := UiKit.label(kind, 10, col)
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_child(tag)
	var txt := UiKit.para(str(n["desc"]), 11, UiKit.TEXT if owned or can else UiKit.MUTED)
	txt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	txt.size_flags_vertical = Control.SIZE_EXPAND_FILL
	txt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tv.add_child(txt)
	var small := UiKit.label("recomendado" if rec_plan.has(n["id"]) else ("escolhido" if owned else ("trocar para este" if why == "" and Sim.pick_sibling(p, n["id"]) != "" else ("disponível" if can else why))), 10,
		C_OWNED if owned else (C_CAN if why == "" else UiKit.MUTED), false)
	small.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tv.add_child(small)
	b.mouse_entered.connect(func(): show_tip("[b]%s[/b]  [color=#%s](%s)[/color]\n%s\n[color=#aaa]Nível %d · grátis · um por linha (trocar: na cidade)[/color]" % [n["name"], col.to_html(false), kind, n["desc"], int(n["level"])]))
	b.mouse_exited.connect(hide_tip)
	b.pressed.connect(func(): if not owned and Sim.tree_allocate(p, n["id"]): _rebuild("skills"))
	return b

## Teia (estilo Path of Exile): arrastar move, a roda dá zoom, a busca acende os nós que batem. Lembra posição e zoom
## entre as recompras (a janela é refeita a cada compra).
const WEB_UNIT := 58.0           # px por unidade da teia no zoom 1
const WEB_ZOOM := Vector2(0.35, 1.6)     # 0,35: a teia inteira com a Fronteira do Ato II (raio ~32) cabe na tela
const WEB_RIM := {"keystone": Color(0.85, 0.35, 0.4, 0.9), "apex": Color(1.0, 0.82, 0.35, 0.95)}
var _web_pan := Vector2.ZERO     # deslocamento do centro da teia em relação ao meio da tela
var _web_zoom := 0.8
var _web_query := ""
var _web_marks: Array = []       # [[anel de busca, texto do nó]]
var _web_dragging := false
var _web_moved := 0.0           # quanto o mouse andou desde o clique: arrasto não compra nó
var _web_view: Control = null   # área e teia da janela aberta (revisão automática: --web_click_check)
var _web_node: Control = null
var _web_fog: WebFog = null     # névoa + cadeados da teia aberta (teste: quantos cadeados)

func _tree_view(p: SimEntity, asc: bool = false) -> Control:
	_web_asc = asc
	var tr: Dictionary = (GameData.asc_trees if asc else GameData.trees).get(p.class_def.id, {})
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.03, 0.03, 0.05, 0.95), Color(0.3, 0.26, 0.36), 6, 1))
	frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN      # não estica com a lista de skills ao lado: a teia pulava ~400 px a cada compra
	var view := Control.new()
	view.custom_minimum_size = TREE_PX
	view.clip_contents = true
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	frame.add_child(view)
	var web := Control.new()
	web.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_web_view = view
	_web_node = web
	web.position = TREE_PX * 0.5 + _web_pan
	web.scale = Vector2.ONE * _web_zoom
	view.add_child(web)
	view.gui_input.connect(_web_input.bind(view, web))
	_web_marks.clear()
	if tr.is_empty():
		return frame
	var nodes: Dictionary = {}
	for nid in tr["nodes"]:                  # talentos de classe ficam na aba própria
		if tr["nodes"][nid]["kind"] != "pick":
			nodes[nid] = tr["nodes"][nid]
	# anéis de guia (fundo) e ligações; o caminho comprado em dourado. Num Node2D: um Control de tamanho zero só é
	# desenhado com a origem (o ponto dele) dentro da área visível, e as linhas sumiam com a teia arrastada para longe.
	var lines := Node2D.new()
	web.add_child(lines)
	lines.draw.connect(func():
		for cl in tr.get("clusters", []):          # círculos (skill, notável, dash) como os do PoE
			var cc: Vector2 = (cl["center"] as Vector2) * WEB_UNIT
			var rr: float = float(cl["r"]) * WEB_UNIT
			lines.draw_circle(cc, rr + 26.0, Color(0.09, 0.075, 0.11, 0.85))
			var rim: Color = WEB_RIM.get(cl["kind"], Color(0.42, 0.34, 0.22, 0.75))     # Fronteira: pedra-angular e Ápice com aro próprio
			lines.draw_arc(cc, rr + 26.0, 0.0, TAU, 64, rim, 3.0 if WEB_RIM.has(cl["kind"]) else 2.0, true)
			lines.draw_arc(cc, rr, 0.0, TAU, 64, Color(0.3, 0.26, 0.34, 0.55), 1.5, true)
		for nid in nodes:
			for l in nodes[nid]["links"]:
				if nid < l and nodes.has(l):
					var a: bool = _web_owned(p, nid)
					var b: bool = _web_owned(p, l)
					var col := C_OWNED if a and b else (Color(C_CAN, 0.6) if a or b else Color(C_LOCK, 0.85))
					lines.draw_line((nodes[nid]["pos"] as Vector2) * WEB_UNIT, (nodes[l]["pos"] as Vector2) * WEB_UNIT, col, 4.0 if a and b else 2.0, true))
	# nome de cada braço na ponta, com os pontos gastos nele
	var origin: Vector2 = tr.get("offset", Vector2.ZERO)          # início da teia (a de ascensão vem centralizada)
	for pane in tr.get("panes", []):
		var spent := 0
		var reach := 0.0
		for nid in nodes:
			if nodes[nid]["branch"] == pane["id"]:
				reach = maxf(reach, ((nodes[nid]["pos"] as Vector2) - origin).length())
				if _web_owned(p, nid):
					spent += _node_spent(p, nodes[nid])
		var ang: float = pane["angle"]
		var at := (origin + Vector2(cos(ang), sin(ang)) * (reach + 1.1)) * WEB_UNIT
		var role: String = {"tank": "tanque", "dps": "dano", "ranged": "distância", "caster": "magia", "healer": "cura"}.get(pane["role"], "classe")
		var lb := UiKit.label("%s\n%s · %d pts" % [pane["name"], role, spent], 18, UiKit.GOLD if spent > 0 else UiKit.TEXT)
		lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lb.add_theme_constant_override("outline_size", 4)
		lb.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		lb.size = Vector2(220, 50)
		lb.position = at - lb.size * 0.5
		lb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		web.add_child(lb)
	for top in [false, true]:                 # skills e notáveis por cima dos pequenos
		for nid in nodes:
			if (nodes[nid]["kind"] in ["skill", "skill_up", "start", "notable"]) == top:
				web.add_child(_tree_node(p, nodes[nid], (nodes[nid]["pos"] as Vector2) * WEB_UNIT))
	# névoa por faixa de nível por cima (o que pede nível acima do seu escurece; rótulo "Nv N+" na borda)
	var fog := WebFog.new()
	web.add_child(fog)
	fog.setup("%s|%s|%d" % [p.class_def.id, asc, p.level], nodes, p.level, origin, WEB_UNIT)
	# cadeado em todo nó acima do nível (por cima da névoa; a névoa sozinha passava despercebida)
	var lock_rects: Array = []
	for nid in WebFog.locked(nodes, p.level, p.asc_tree if asc else p.tree):
		var kind: String = nodes[nid]["kind"]
		if nodes[nid]["branch"] == "ring" and kind == "stat":
			continue                         # estradas/junções: só a névoa (cadeado em cada uma virava chuvisco)
		var r := WebFog.lock_rect(kind, float(NODE_PX.get(kind, 16)))
		lock_rects.append([Rect2(r.position + (nodes[nid]["pos"] as Vector2) * WEB_UNIT, r.size), kind in WebFog.LOCK_BIG])
	fog.set_locks(lock_rects)
	_web_fog = fog
	# barra de cima (fundo escuro): busca, centralizar e para onde vai cada braço
	var bar_bg := PanelContainer.new()
	bar_bg.position = Vector2(6, 6)
	bar_bg.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.04, 0.035, 0.06, 0.92), Color(0.3, 0.26, 0.36), 6, 1))
	view.add_child(bar_bg)
	var bar_v := VBoxContainer.new()
	bar_v.add_theme_constant_override("separation", 3)
	bar_bg.add_child(bar_v)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 6)
	bar_v.add_child(bar)
	var arms: Array = []
	for pane in tr.get("panes", []):
		var a: float = pane["angle"]
		var arrow: String = ["→", "↘", "↓", "↙", "←", "↖", "↑", "↗"][posmod(roundi(a / (PI * 0.25)), 8)]
		var spent := 0
		for nid in nodes:
			if nodes[nid]["branch"] == pane["id"] and _web_owned(p, nid):
				spent += _node_spent(p, nodes[nid])
		arms.append("%s %s (%d)" % [arrow, pane["name"], spent])
	bar_v.add_child(UiKit.label("Braços:  " + "   ".join(arms) + "   · arraste para mover, roda = zoom", 11, UiKit.MUTED))
	var q := LineEdit.new()
	q.placeholder_text = "procurar (crít, FOR, nome...)"
	q.custom_minimum_size.x = 220
	q.text = _web_query
	q.text_changed.connect(_web_search)
	bar.add_child(q)
	bar.add_child(UiKit.button("Centralizar", _web_center.bind(web), 100))
	_web_search(_web_query)
	return frame

func _web_input(ev: InputEvent, view: Control, web: Control) -> void:
	if ev is InputEventMouseButton:
		var mb := ev as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			_web_dragging = mb.pressed
			if mb.pressed:
				_web_moved = 0.0
		elif mb.pressed and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var z0 := _web_zoom
			_web_zoom = clampf(_web_zoom * (1.12 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.12), WEB_ZOOM.x, WEB_ZOOM.y)
			var m := mb.position                      # o ponto embaixo do mouse fica parado
			web.position = m - (m - web.position) * (_web_zoom / z0)
			web.scale = Vector2.ONE * _web_zoom
			_web_pan = web.position - view.size * 0.5
			if is_instance_valid(_web_fog):
				_web_fog.queue_redraw()          # selos têm tamanho mínimo na tela
			view.accept_event()
	elif ev is InputEventMouseMotion and _web_dragging and (ev as InputEventMouseMotion).button_mask & MOUSE_BUTTON_MASK_LEFT:
		web.position += (ev as InputEventMouseMotion).relative
		_web_moved += (ev as InputEventMouseMotion).relative.length()
		_web_pan = web.position - view.size * 0.5
		hide_tip()

func _web_center(web: Control) -> void:
	_web_pan = Vector2.ZERO
	_web_zoom = 0.8
	web.position = (web.get_parent() as Control).size * 0.5
	web.scale = Vector2.ONE * _web_zoom
	if is_instance_valid(_web_fog):
		_web_fog.queue_redraw()

func _web_search(t: String) -> void:
	_web_query = t
	var q := t.strip_edges().to_lower()
	for m in _web_marks:
		(m[0] as Control).visible = q.length() >= 2 and str(m[1]).contains(q)

## Nó da teia (no espaço da teia, sem zoom). Os botões deixam o mouse passar para a tela (arrastar e zoom em cima dos nós).
## Nó comprado na teia que está aberta (comum: p.tree; ascensão: p.asc_tree, o início conta como comprado).
## Pontos gastos num nó comprado: custo fixo; só a folha de maestria da teia de ascensão conta por nível.
func _node_spent(p: SimEntity, n: Dictionary) -> int:
	return int(n["cost"]) * (p.mastery_of(n["ref"]) if _web_asc and n["kind"] == "mastery" else 1)

func _web_owned(p: SimEntity, nid: String) -> bool:
	if _web_asc:
		return p.asc_tree.has(nid) or nid.ends_with("_a_start")
	return p.tree.has(nid)

func _tree_node(p: SimEntity, n: Dictionary, at: Vector2) -> Control:
	var kind: String = n["kind"]
	var px: int = NODE_PX.get(kind, 16)
	var owned := _web_owned(p, n["id"])
	var why: String = "" if owned and kind == "start" else Sim.tree_block_reason(p, n["id"])
	var can := why == ""
	var col := Color(0.55, 0.55, 0.6)
	var st: Dictionary = n.get("stats", {})
	var fam: String = TreeCatalog.STAT_FAMILY.get(st.keys()[0] if not st.is_empty() else "", "atk")
	match kind:
		"skill", "skill_up": col = GameData.skills[n["ref"]].icon_color
		"talent": col = Color(0.78, 0.55, 1.0)
		"stat", "notable": col = STAT_COLORS[fam]
		"mastery", "skill_quick": col = Color(0.55, 0.95, 0.6)
		"skill_charge": col = Color(1.0, 0.78, 0.35)
		"start": col = p.class_def.color
	var fill := col.darkened(0.25) if owned else (col.darkened(0.55) if can else Color(0.12, 0.11, 0.15))
	var border := C_OWNED if owned else (C_CAN if can else C_LOCK)
	var holder := Control.new()
	holder.position = at - Vector2(px, px) * 0.5
	holder.size = Vector2(px, px)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mark := Panel.new()                  # anel ciano da busca
	mark.position = Vector2(-7, -7)
	mark.size = Vector2(px + 14, px + 14)
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mark.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0.3, 0.9, 1.0, 0.15), Color(0.4, 0.95, 1.0), px, 3))
	mark.visible = false
	holder.add_child(mark)
	if rec_plan.has(n["id"]):                # prévia do Recomendado: anel azul
		var rec := Panel.new()
		rec.position = Vector2(-6, -6)
		rec.size = Vector2(px + 12, px + 12)
		rec.mouse_filter = Control.MOUSE_FILTER_IGNORE
		rec.add_theme_stylebox_override("panel", UiKit.panel_style(Color(C_REC, 0.35), C_REC, px, 3))
		rec.name = "Rec"
		holder.add_child(rec)
	_web_marks.append([mark, ("%s %s %s" % [n["name"], n["desc"], TreeCatalog.stat_short(st)]).to_lower()])
	if can and not owned and kind != "stat":
		var glow := Panel.new()          # brilho verde atrás de quem dá pra comprar agora
		glow.position = Vector2(-4, -4)
		glow.size = Vector2(px + 8, px + 8)
		glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		glow.add_theme_stylebox_override("panel", UiKit.panel_style(Color(C_CAN, 0.18), Color(C_CAN, 0.0), px if kind in ["mastery", "skill_quick", "skill_charge", "start", "notable"] else 8, 0))
		if kind == "talent":
			glow.rotation = PI / 4
			glow.pivot_offset = Vector2(px + 8, px + 8) * 0.5
		holder.add_child(glow)
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.size = Vector2(px, px)
	b.custom_minimum_size = Vector2(px, px)
	var radius := px / 2 if kind in ["stat", "mastery", "skill_quick", "skill_charge", "start", "notable"] else (3 if kind == "talent" else 6)
	var bw := (4 if kind == "notable" else 3) if owned or can else 2
	var stb := UiKit.panel_style(fill, border, radius, bw)
	for state in ["normal", "hover", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, stb if state != "hover" else UiKit.panel_style(fill.lightened(0.15), border.lightened(0.25), radius, bw + 1))
	if kind == "talent":
		b.rotation = PI / 4
		b.pivot_offset = Vector2(px, px) * 0.5
	holder.add_child(b)
	if kind in ["skill", "skill_up", "start"]:
		var icon: Control = UiKit.skill_icon(GameData.skills[n["ref"]], px - 6) if kind != "start" else UiKit.class_icon(p.class_def, px - 6)
		icon.position = Vector2(3, 3)
		icon.size = Vector2(px - 6, px - 6)
		icon.modulate = Color.WHITE if owned else (Color(0.85, 0.85, 0.85) if can else Color(0.4, 0.4, 0.44))
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(icon)
		if kind == "skill_up":
			_up_badge(holder, px, owned, can)
	elif kind == "skill_quick":
		_quick_badge(holder, px, owned, can)
	elif kind == "skill_charge":
		_charge_badge(holder, px, owned, can)
	elif kind in ["stat", "notable"] and n["branch"] != "ring":
		# pequeno: o bônus curto embaixo; notável: o nome (o bônus fica na dica); junção/passagem: só na dica
		var txt: String = TreeCatalog.stat_short(st) if kind == "stat" else str(n["name"])
		var tag := UiKit.label(txt, 11 if kind == "stat" else 12, STAT_COLORS[fam] if kind == "stat" else Color(1.0, 0.9, 0.62))
		tag.add_theme_constant_override("outline_size", 3)
		tag.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		var tw := tag.get_minimum_size().x
		tag.position = Vector2(px * 0.5 - tw * 0.5, px + 1)
		tag.size = Vector2(tw, 16)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		tag.modulate.a = 1.0 if owned or can else 0.55
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(tag)
		if kind == "notable" and (n.has("keystone") or n.get("apex", false)):
			var halo := Panel.new()           # pedra-angular (vermelho) e Ápice (ouro): aro a mais em volta
			halo.position = Vector2(-5, -5)
			halo.size = Vector2(px + 10, px + 10)
			halo.mouse_filter = Control.MOUSE_FILTER_IGNORE
			halo.add_theme_stylebox_override("panel", UiKit.panel_style(Color(0, 0, 0, 0), WEB_RIM["apex" if n.get("apex", false) else "keystone"], px, 2))
			holder.add_child(halo)
			holder.move_child(halo, 0)
		if kind == "notable":
			var gem := Panel.new()            # pedra no meio do notável
			gem.position = Vector2(px * 0.3, px * 0.3)
			gem.size = Vector2(px * 0.4, px * 0.4)
			gem.mouse_filter = Control.MOUSE_FILTER_IGNORE
			gem.add_theme_stylebox_override("panel", UiKit.panel_style(col.lightened(0.2) if owned else col.darkened(0.3), Color(0, 0, 0, 0), int(px * 0.2), 0))
			holder.add_child(gem)
	elif kind == "talent" and GameData.talents.has(n["ref"]):
		var parts: Array = TreeCatalog.talent_tags(GameData.talents[n["ref"]])
		var ev := UiKit.label("\n".join(parts), 10, C_TALENT_TAG)
		var w := ev.get_minimum_size().x + 4.0
		ev.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		ev.add_theme_constant_override("line_spacing", -3)
		ev.add_theme_constant_override("outline_size", 3)
		ev.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		ev.position = Vector2(px * 0.5 - w * 0.5, px + 6.0)
		ev.size = Vector2(w, 24)
		ev.modulate.a = 1.0 if owned or can else 0.55
		ev.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(ev)
	elif kind == "mastery":
		var plus := UiKit.label("+1", 10, Color(0.05, 0.1, 0.05) if owned else (C_CAN if can else Color(0.55, 0.55, 0.6)))
		plus.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		plus.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		plus.size = Vector2(px, px)
		plus.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(plus)
		var lv_m := p.mastery_of(n["ref"])
		var ring := Control.new()
		ring.size = Vector2(px, px)
		ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ring.draw.connect(_mastery_ring.bind(ring, lv_m, px))
		holder.add_child(ring)
		if lv_m > 0:
			var ml := UiKit.label("M%d" % lv_m, 10, C_OWNED)
			ml.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			ml.position = Vector2(px * 0.5 - 16, px + 4)
			ml.size = Vector2(32, 12)
			ml.mouse_filter = Control.MOUSE_FILTER_IGNORE
			holder.add_child(ml)
	# nível que falta: em cima da skill bloqueada por nível
	if not owned and p.level < int(n["level"]) and kind in ["skill", "skill_up", "talent"]:
		var lv := UiKit.label("Nv %d" % int(n["level"]), 11, Color(1.0, 0.6, 0.5))
		lv.add_theme_constant_override("outline_size", 3)
		lv.add_theme_color_override("font_outline_color", Color(0, 0, 0))
		lv.position = Vector2(px * 0.5 - 20, -16)
		lv.size = Vector2(40, 14)
		lv.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lv.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(lv)
	b.mouse_entered.connect(func(): if not _web_dragging: show_tip(_tree_tip(p, n, owned, why)))
	b.mouse_exited.connect(hide_tip)
	b.pressed.connect(_web_buy.bind(p, n["id"]))
	return holder

## "<Skill> Aprimorada": selo dourado "+" no canto de cima e "Aprimorada" embaixo (o nó era a skill; a skill vem pelo nível).
func _up_badge(holder: Control, px: int, owned: bool, can: bool) -> void:
	var d := 16
	var badge := Panel.new()
	badge.position = Vector2(px - d + 5, -5)
	badge.size = Vector2(d, d)
	badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	badge.add_theme_stylebox_override("panel", UiKit.panel_style(C_OWNED if owned else (Color(0.25, 0.2, 0.08) if can else Color(0.14, 0.13, 0.16)), Color(0.08, 0.06, 0.02), d / 2, 2))
	holder.add_child(badge)
	var plus := UiKit.label("+", 14, Color(0.15, 0.1, 0.0) if owned else (C_OWNED if can else Color(0.5, 0.48, 0.52)), false)
	plus.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	plus.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	plus.position = badge.position + Vector2(0, -2)
	plus.size = badge.size
	plus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(plus)
	_node_tag(holder, px, "Aprimorada", C_OWNED, owned or can)

## "<Skill> Ágil": raio no meio do círculo pequeno e "Ágil" embaixo (sem "+1" nem anel de maestria).
func _quick_badge(holder: Control, px: int, owned: bool, can: bool) -> void:
	var bolt := Control.new()
	bolt.size = Vector2(px, px)
	bolt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var col := Color(0.1, 0.16, 0.08) if owned else (Color(0.75, 1.0, 0.65) if can else Color(0.48, 0.48, 0.52))
	bolt.draw.connect(func():
		var k := px / 24.0
		var pts := PackedVector2Array([Vector2(13.5, 3), Vector2(6.5, 13.5), Vector2(11.5, 13.5), Vector2(9.5, 21), Vector2(17.5, 10), Vector2(12.5, 10), Vector2(14.5, 3)])
		for i in range(pts.size()):
			pts[i] = pts[i] * k
		bolt.draw_colored_polygon(pts, col))
	holder.add_child(bolt)
	_node_tag(holder, px, "Ágil", Color(0.6, 1.0, 0.65), owned or can)

## "<Skill> em Cargas": três gomos empilhados no círculo pequeno e "Cargas" embaixo.
func _charge_badge(holder: Control, px: int, owned: bool, can: bool) -> void:
	var pips := Control.new()
	pips.size = Vector2(px, px)
	pips.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var col := Color(0.2, 0.12, 0.02) if owned else (Color(1.0, 0.85, 0.5) if can else Color(0.48, 0.48, 0.52))
	pips.draw.connect(func():
		var k := px / 24.0
		for i in range(3):
			pips.draw_rect(Rect2(Vector2(7.0, 5.0 + i * 5.0) * k, Vector2(10.0, 3.5) * k), col))
	holder.add_child(pips)
	_node_tag(holder, px, "Cargas", Color(1.0, 0.82, 0.45), owned or can)

func _node_tag(holder: Control, px: int, txt: String, col: Color, lit: bool) -> void:
	var tag := UiKit.label(txt, 10, col)
	tag.add_theme_constant_override("outline_size", 3)
	tag.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	var tw := tag.get_minimum_size().x
	tag.position = Vector2(px * 0.5 - tw * 0.5, px + 1)
	tag.size = Vector2(tw, 14)
	tag.modulate.a = 1.0 if lit else 0.55
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(tag)

func _web_buy(p: SimEntity, nid: String) -> void:
	if _web_moved < 8.0 and Sim.tree_allocate(p, nid):
		_rebuild("skills")

## Anel da maestria: um segmento por nível (até MASTERY_MAX), dourado até o nível atual.
func _mastery_ring(ring: Control, lv: int, px: int) -> void:
	var c := Vector2(px, px) * 0.5
	var r := px * 0.5 + 4.0
	var n: int = Balance.MASTERY_MAX
	var gap := 0.22
	for i in range(n):
		var a0 := -PI * 0.5 + TAU * i / n + gap * 0.5
		var a1 := -PI * 0.5 + TAU * (i + 1) / n - gap * 0.5
		ring.draw_arc(c, r, a0, a1, 8, Color(0.04, 0.03, 0.06), 5.0, true)
		ring.draw_arc(c, r, a0, a1, 8, C_OWNED if i < lv else Color(0.3, 0.28, 0.34), 3.0, true)

## Linha da dica de um nó com cadeado.
static func lock_line(level: int) -> String:
	return "Abre no nível %d" % level

func _tree_tip(p: SimEntity, n: Dictionary, owned: bool, why: String) -> String:
	var kinds := {"skill": "Skill", "skill_up": "Aprimoramento", "skill_quick": "Aprimoramento", "skill_charge": "Aprimoramento", "talent": "Evolução", "stat": "Passivo", "notable": "Notável", "mastery": "Maestria", "start": "Início"}
	var t := "[b][color=#ffd966]%s[/color][/b]  [color=#aaa](%s)[/color]\n" % [n["name"], kinds.get(n["kind"], "")]
	if n["kind"] == "skill":
		t += UiKit.skill_tooltip(p, GameData.skills[n["ref"]], not _web_asc) + "\n"
	elif n["kind"] == "mastery":
		t += "%s\n[color=#ffd966]Maestria atual: %d/%d[/color]\n" % [n["desc"], p.mastery_of(n["ref"]), Balance.MASTERY_MAX]
	elif n["kind"] in ["skill_up", "skill_quick", "skill_charge"]:
		var sk: SkillDef = GameData.skills[n["ref"]]
		t += "%s\n" % (TreeCatalog.up_desc(sk) if n["kind"] == "skill_up" else (TreeCatalog.charge_desc(sk) if n["kind"] == "skill_charge" else TreeCatalog.quick_desc(sk)))
		if p.knows(sk.id):
			t += "[color=#ffd966]Rank da skill: M%d/%d[/color] [color=#aaa](sobe no Mestre de Skills)[/color]\n" % [p.mastery_of(sk.id), Balance.MASTERY_MAX]
		else:
			t += "[color=#aaa]A skill chega sozinha no nível %d.[/color]\n" % sk.unlock_level
	else:
		t += "%s\n" % n["desc"]
	if _web_asc and n["kind"] != "start":
		t += _asc_fit(p, n)
	t += "[color=#aaa]Nível %d · custo %d ponto(s)[/color]\n" % [int(n["level"]), int(n["cost"])]
	if not owned and n["kind"] != "start" and p.level < int(n["level"]):
		# cadeado: o nível vem primeiro (a sim pode dizer antes "precisa de vizinho"); o outro motivo vai embaixo
		t += "[color=#ddd]%s[/color]" % lock_line(int(n["level"]))
		if why != "" and not why.begins_with("requer nível"):
			t += "\n[color=#f99]%s[/color]" % why.capitalize()
	elif owned and not (n["kind"] == "mastery" and why == ""):
		t += "[color=#9f9]✔ Comprado[/color]"
	elif why == "":
		t += "[color=#9f9]Clique para comprar[/color]"
	else:
		t += "[color=#f99]%s[/color]" % why.capitalize()
	return t

## Teia de ascensão (pedido do jogador 2026-12-07: "não sei o que comprar"): para qual build o nó é e com que arma vale,
## verde = serve no que você usa agora, vermelho = não serve (com a dica de como passar a servir).
func _asc_fit(p: SimEntity, n: Dictionary) -> String:
	var t := ""
	var br := str(n.get("branch", ""))
	var my_build: String = Sim.main_build(p)
	if br == "" or br == "ring":
		t += "[color=#9cf]Para: todas as builds[/color]\n"
	else:
		for b in p.class_def.builds:
			if str(b["id"]) == br:
				var weap: String = Sim.requires_text(b["main"]) if not (b["main"] as Array).is_empty() else "qualquer arma"
				var mine := br == my_build
				t += "[color=%s]Para: build %s (%s)%s[/color]\n" % ["#9cf" if mine else "#bbb", b["name"], weap, " · a sua" if mine else " · não é a sua build"]
	var req: Array = []
	var ref := str(n.get("for_skill", n.get("ref", "")))
	if n.has("for_skill") and GameData.skills.has(ref):
		t += "[color=#bbb]Caminho para: %s[/color]\n" % GameData.skills[ref].name
	if n["kind"] in ["skill", "mastery", "stat"] and GameData.skills.has(ref):
		req = GameData.skills[ref].requires
	elif n.has("requires"):
		req = n["requires"]
	var state: Array = req.filter(func(r): return r in ProgressionSystem.STATE_REQS)
	var weap: Array = req.filter(func(r): return not (r in ProgressionSystem.STATE_REQS))
	if weap.is_empty():
		t += "[color=#9f9]Arma: qualquer uma[/color]\n"
	if not state.is_empty():
		var now: bool = state.all(func(r): return ProgressionSystem.state_met(p, r))
		t += "[color=#ffd27f]Só com: %s%s[/color]\n" % [Sim.requires_text(state), " ✔ (agora)" if now else ""]
	if weap.is_empty():
		return t
	var ok := p.stats.meets(weap)
	t += "[color=%s]Arma: %s %s[/color]\n" % ["#9f9" if ok else "#f88", Sim.requires_text(weap), "✔" if ok else "✖ (não vale com a arma de agora)"]
	if not ok and weap.has("titan"):
		t += "[color=#ffd27f]Empunhadura de Titã: com a ascensão, ponha um 2º machado de duas mãos na mão secundária.[/color]\n"
	return t

## Coluna direita: barra 1-6 e skills conhecidas (clique num número = põe a skill nesse slot; só na cidade).
## Barra 1-6 (e 7 8 9 0 da ascensão): clique tira, solta uma skill arrastada (janelas K e J).
func _bar_grid(p: SimEntity, cols: int, w: int) -> GridContainer:
	var bar := GridContainer.new()
	bar.columns = cols
	for i in range(maxi(Balance.SKILL_SLOTS, p.skills.size())):
		var sk: SkillDef = p.skills[i] if i < p.skills.size() else null
		var b := UiKit.button("%s  %s" % [ActionBar.key_of(i), sk.name if sk else "—"], func(): Sim.set_skill_slot(p, i, ""), w)
		if i >= Balance.SKILL_SLOTS:
			b.add_theme_color_override("font_color", Color(1.0, 0.85, 0.45))
		b.add_theme_font_size_override("font_size", 11)
		b.clip_text = true
		b.disabled = sk == null
		b.tooltip_text = "Clique para tirar da barra · solte uma skill aqui"
		b.set_drag_forwarding(Callable(), _can_drop_skill, _drop_skill.bind(i))
		drag_sources["bar_%d" % i] = b
		bar.add_child(b)
	return bar

## Coluna da janela K: a barra e o atalho para a janela de Skills (J), onde ficam as skills com os números de agora.
func _bar_column(p: SimEntity) -> Control:
	var col := VBoxContainer.new()
	col.custom_minimum_size.x = 300
	col.add_theme_constant_override("separation", 6)
	col.add_child(UiKit.label(KeyBindings.fill("Barra ({skill_1}-{skill_6})" if p.skills.size() <= Balance.SKILL_SLOTS else "Barra ({skill_1}-{skill_6} · ascensão {skill_7} {skill_8} {skill_9} {skill_10})"), 14, UiKit.GOLD))
	col.add_child(_bar_grid(p, 3, 96))
	col.add_child(UiKit.hsep(4))
	col.add_child(UiKit.button("Abrir Skills  [%s]" % KeyBindings.label("ui_book"), func(): toggle("book"), 200))
	col.add_child(UiKit.para(KeyBindings.fill("Na janela de Skills ({ui_book}): as skills por build, com dano, custo, recarga, área e efeitos de agora (mudam com a teia, os talentos, o rank e o equipamento). Arraste para a barra ou use os botões {skill_1}-{skill_6}."), 11, UiKit.MUTED))
	return col

# --- Janela de Skills (J) ------------------------------------------------------------------------
var _book_tab := ""             # id da build | "geral" | "asc"; "" = a build principal do personagem

## Abas: as builds da classe, "Gerais" (skills sem build) e "Ascensão" (a partir do nível de ascensão).
func _book_tabs(p: SimEntity) -> Array:
	var tabs: Array = []
	for b in p.class_def.builds:
		tabs.append([str(b["id"]), str(b["name"])])
	tabs.append(["geral", "Gerais"])
	if p.level >= Balance.ASC_LEVEL and p.class_def.skill_ids.any(func(sid): return GameData.skills[sid].ascension):
		tabs.append(["asc", "Ascensão"])
	return tabs

## Skills da aba, por nível (conhecidas e bloqueadas).
func _book_skills(p: SimEntity, tab: String) -> Array:
	var out: Array = []
	for sid in p.class_def.skill_ids:
		var sk: SkillDef = GameData.skills[sid]
		if sk.mount_only:
			continue
		if (tab == "asc" and sk.ascension) or (tab == "geral" and not sk.ascension and sk.build == "") or (tab == sk.build and not sk.ascension):
			out.append(sk)
	var ult_id: String = GameData.ultimates.get(p.class_def.id, {}).get(tab, "")
	if ult_id != "":
		out.append(GameData.skills[ult_id])          # Suprema da build (tecla R): fica no fim da aba
	return out

func _set_book_tab(t: String) -> void:
	_book_tab = t
	_rebuild("book")

func _book(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var tabs := _book_tabs(p)
	var ids: Array = tabs.map(func(t): return t[0])
	if not ids.has(_book_tab):
		var main := LegendEffects.signature_build(p)
		_book_tab = main if ids.has(main) else str(ids[0])
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 6)
	body.add_child(top)
	for t in tabs:
		var n := _book_skills(p, t[0]).filter(func(sk): return p.knows(sk.id)).size()
		var tb := UiKit.button("%s (%d)" % [t[1], n], _set_book_tab.bind(t[0]), 150)
		tb.toggle_mode = true
		tb.button_pressed = _book_tab == t[0]
		top.add_child(tb)
	var fill := Control.new()
	fill.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(fill)
	top.add_child(UiKit.label("Números de agora, contra alvo sem defesa", 11, UiKit.MUTED))
	body.add_child(_bar_grid(p, 6, 158))
	body.add_child(UiKit.para("Arraste uma skill para a barra (aqui ou no HUD) ou use os botões 1-6 do cartão; clique na barra para tirar. Trocar a barra: só na cidade.", 11, UiKit.MUTED))
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	body.add_child(grid)
	for sk in _book_skills(p, _book_tab):
		grid.add_child(_book_card(p, sk))
	if _book_tab == "asc":
		_book_late(p, body)

## Aba Ascensão da janela J: passivos de comportamento do Ato V (46-60) da classe, por ramo; comprados em dourado.
func _book_late(p: SimEntity, body: VBoxContainer) -> void:
	var list: Array = Asc60Catalog.of(p.class_def.id)
	if list.is_empty():
		return
	body.add_child(UiKit.label("Passivos de comportamento (níveis %d-%d, compre na teia de ascensão)" % [Balance.ASC5_GENERAL_LEVEL, Balance.ASC_MAX_LEVEL], 14, UiKit.GOLD))
	for n: Dictionary in list:
		var owned: bool = p.asc_tree.has("%s_a_x_%s" % [p.class_def.id, n["id"]])
		var branch: String = "Geral" if str(n["branch"]) == "" else str(p.class_def.build_by_id(n["branch"]).get("name", n["branch"]))
		body.add_child(UiKit.para("%s %s (%s, nível %d, %d pts): %s" % ["◆" if owned else "◇", n["name"], branch, int(n["level"]), int(n["cost"]), n["desc"]],
			12, UiKit.GOLD if owned else UiKit.MUTED))

const BOOK_KIND := {SkillDef.Kind.PHYSICAL: "física", SkillDef.Kind.MAGICAL: "mágica", SkillDef.Kind.HEAL: "cura", SkillDef.Kind.BUFF: "buff", SkillDef.Kind.SUMMON: "invocação", SkillDef.Kind.MOVEMENT: "movimento"}

func _book_card(p: SimEntity, sk: SkillDef) -> Control:
	var known := p.knows(sk.id) if not sk.ultimate else Sim.has_ultimate(p)     # Suprema: liberada no 40 com a ascensão
	var fits := p.stats.meets(sk.requires)
	var slot := p.slot_of(sk.id) if known else -1
	var card := PanelContainer.new()
	card.custom_minimum_size.x = 496
	var edge := UiKit.GOLD if slot >= 0 or (sk.ultimate and known) else Color(0.3, 0.28, 0.35)
	card.add_theme_stylebox_override("panel", UiKit.panel_style(UiKit.BG_LIGHT if known else Color(0.1, 0.09, 0.12, 0.95), edge, 5, 1))
	if known and not sk.ultimate:
		card.set_drag_forwarding(_drag_skill.bind(sk), Callable(), Callable())     # arrastar para a barra
		drag_sources[sk.id] = card
	card.mouse_entered.connect(show_tip.bind(UiKit.skill_tooltip(p, sk)))
	card.mouse_exited.connect(hide_tip)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 3)
	card.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	h.add_child(UiKit.skill_icon(sk, 40))
	var names := VBoxContainer.new()
	names.add_theme_constant_override("separation", 0)
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(names)
	var r := SkillSheet.resolved(p, sk)
	var title := r.name if r.name != "" else sk.name
	names.add_child(UiKit.label("%s   M%d/%d" % [title, p.mastery_of(sk.id), Balance.MASTERY_MAX] if known and not sk.ultimate else title, 14, UiKit.TEXT if known else UiKit.MUTED))
	var sub := "Nv %d · %s · %s" % [sk.unlock_level, BOOK_KIND.get(sk.kind, ""), SkillSheet.TARGETS.get(r.target, "")]
	if slot >= 0:
		sub += " · na barra: %s" % ActionBar.key_of(slot)
	if sk.ultimate:
		sub = "Suprema · Nv %d + Ascensão · tecla %s · %s" % [sk.unlock_level, KeyBindings.label("ultimate"), SkillSheet.TARGETS.get(r.target, "")]
	names.add_child(UiKit.label(sub, 11, UiKit.GOLD if slot >= 0 else UiKit.MUTED))
	if not known and sk.ultimate:
		v.add_child(UiKit.label("Libera no nível %d com a missão de ascensão" % sk.unlock_level, 12, Color(1.0, 0.62, 0.5)))
	elif not known:
		v.add_child(UiKit.label("Chega no nível %d" % sk.unlock_level, 12, Color(1.0, 0.62, 0.5)))
	elif not fits:
		v.add_child(UiKit.label("✖ Exige: %s" % Sim.requires_text(sk.requires), 12, Color(1.0, 0.5, 0.45)))
	var rows := GridContainer.new()
	rows.columns = 2
	rows.add_theme_constant_override("h_separation", 10)
	rows.add_theme_constant_override("v_separation", 0)
	v.add_child(rows)
	for row in SkillSheet.rows(p, sk):
		var k := UiKit.label(str(row[0]), 12, UiKit.GOLD if known else UiKit.MUTED, false)
		k.custom_minimum_size.x = 70
		rows.add_child(k)
		var val := UiKit.label(str(row[1]), 12, UiKit.TEXT if known else UiKit.MUTED, false)
		val.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		val.custom_minimum_size.x = 390
		rows.add_child(val)
	if known and sk.ultimate:
		v.add_child(UiKit.label("Sai com a Carga Suprema cheia (moldura redonda à esquerda da barra).", 11, UiKit.GOLD))
	elif known:
		var slots := HBoxContainer.new()
		slots.add_theme_constant_override("separation", 4)
		v.add_child(slots)
		for i in (range(Balance.SKILL_SLOTS, p.skills.size()) if sk.ascension else range(Balance.SKILL_SLOTS)):     # ascensão: só 7 8 9 0
			var sb := UiKit.button(ActionBar.key_of(i), func(): Sim.set_skill_slot(p, i, sk.id), 30)
			sb.add_theme_font_size_override("font_size", 11)
			if i == slot:
				sb.add_theme_color_override("font_color", UiKit.GOLD)
				sb.add_theme_stylebox_override("normal", UiKit.panel_style(Color(0.35, 0.28, 0.12), UiKit.GOLD, 4, 1))
			slots.add_child(sb)
	else:
		card.modulate = Color(1, 1, 1, 0.75)
	return card

func _drag_skill(_at: Vector2, sk: SkillDef) -> Variant:
	hide_tip()
	var wrap := Control.new()
	var ic := UiKit.skill_icon(sk, 48)
	ic.position = Vector2(-24, -24)
	ic.modulate.a = 0.9
	wrap.add_child(ic)
	set_drag_preview(wrap)
	return {"rx_drag": "skill", "skill": sk.id}

func _can_drop_skill(_at: Vector2, data: Variant) -> bool:
	return data is Dictionary and data.get("rx_drag") == "skill"

func _drop_skill(_at: Vector2, data: Variant, i: int) -> void:
	Sim.set_skill_slot(Sim.player, i, str(data["skill"]))

# ---------------------------------------------------------------------------
var _quests_tab := "quests"         # "quests" (ativas/concluídas) | "roteiro" (guia de cada andar, docs/roteiro_*.md)
var _roteiro_band := ""             # "1_10" | "10_20" | "20_30" | "30_35" | "35_40" | "40_45" (vazio: o do nível do personagem)
## [faixa, rótulo, nível em que a faixa começa]
const ROTEIROS := [["1_10", "1-10 Aldara", 1], ["10_20", "10-20 Floresta", 10], ["20_30", "20-30 Bastião", 20],
	["30_35", "30-35 Costa", 30], ["35_40", "35-40 Estepes", 35], ["40_45", "40-45 Kharzun", 40], ["45_50", "45-50 Lumeria", 45],
	["50_55", "50-55 Semeadura", 50], ["55_60", "55-60 Concórdia", 55]]

func _set_quests_tab(t: String) -> void:
	_quests_tab = t
	_rebuild("quests")

func _set_roteiro_band(b: String) -> void:
	_roteiro_band = b
	_rebuild("quests")

## Roteiro (debug/guia): o markdown de docs/roteiro_<faixa>.md em texto rico; abre na faixa do nível do personagem.
func _roteiro(body: VBoxContainer, p: SimEntity) -> void:
	var band := _roteiro_band
	if band == "":
		band = roteiro_band_for(p.level)
	var row := HFlowContainer.new()        # 7 faixas não cabem numa linha: quebra
	body.add_child(row)
	for b in ROTEIROS:
		var bb := UiKit.button(b[1], _set_roteiro_band.bind(b[0]), 112)
		bb.toggle_mode = true
		bb.button_pressed = band == b[0]
		row.add_child(bb)
	var path := "res://docs/roteiro_%s.md" % band
	var md := FileAccess.get_file_as_string(path) if FileAccess.file_exists(path) else ""
	if md == "":
		body.add_child(UiKit.para("Roteiro não encontrado (%s)." % path, 12, UiKit.MUTED))
		return
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.fit_content = true
	rt.scroll_active = false
	rt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rt.custom_minimum_size.x = 560
	rt.add_theme_font_size_override("normal_font_size", 13)
	rt.add_theme_font_size_override("bold_font_size", 13)
	rt.text = roteiro_bbcode(md)
	body.add_child(rt)

## Faixa do roteiro de um nível: a última que já começou.
static func roteiro_band_for(level: int) -> String:
	var band: String = ROTEIROS[0][0]
	for b in ROTEIROS:
		if level >= int(b[2]):
			band = b[0]
	return band

## Markdown simples -> BBCode: títulos, tabelas (uma linha por item, 1ª coluna em destaque), listas, **negrito** e `código`.
static func roteiro_bbcode(md: String) -> String:
	var out := PackedStringArray()
	var gold := UiKit.GOLD.to_html(false)
	var muted := UiKit.MUTED.to_html(false)
	var header_seen := false
	for line in roteiro_lines(md):
		if line.begins_with("|---") or line.begins_with("| ---") or line.begins_with("|:"):
			continue
		line = _inline_md(line)
		if line.begins_with("# "):
			out.append("[font_size=18][color=#%s][b]%s[/b][/color][/font_size]" % [gold, line.substr(2)])
		elif line.begins_with("## "):
			out.append("\n[font_size=15][color=#%s][b]%s[/b][/color][/font_size]" % [gold, line.substr(3)])
			header_seen = false
		elif line.begins_with("|"):
			var cells := Array(line.trim_prefix("|").trim_suffix("|").split("|")).map(func(c): return str(c).strip_edges())
			if not header_seen:
				header_seen = true                # cabeçalho da tabela: os nomes das colunas não precisam aparecer
				continue
			var rest := " — ".join(PackedStringArray(cells.slice(1)))
			out.append("• [b]%s[/b]%s" % [cells[0], (" — " + rest) if rest != "" else ""])
		elif line.begins_with("- "):
			out.append("• " + line.substr(2))
		elif line == "":
			header_seen = false
			out.append("")
		else:
			out.append("[color=#%s]%s[/color]" % [muted, line] if line.begins_with("Tema") or line.begins_with("Os níveis") else line)
	return "\n".join(out)

## Linhas lógicas do markdown: a quebra no meio de um parágrafo (o .md quebra a ~120 colunas; a janela tem a
## própria largura) vira espaço. Título, linha de tabela, item de lista e linha em branco começam bloco novo;
## linha comum ou recuada continua o parágrafo/item anterior. Sem espaços nas pontas.
static func roteiro_lines(md: String) -> PackedStringArray:
	var out := PackedStringArray()
	var joinable := false               # a última linha aceita continuação (parágrafo ou item de lista)
	for raw in md.split("\n"):
		var line := raw.strip_edges()
		var block := line == "" or line.begins_with("#") or line.begins_with("|") or line.begins_with("- ") \
			or line.begins_with("* ") or line.get_slice(". ", 0).is_valid_int()
		if not block and joinable:
			out[out.size() - 1] += " " + line
			continue
		out.append(line)
		joinable = line != "" and not line.begins_with("#") and not line.begins_with("|")
	return out

static func _inline_md(s: String) -> String:
	var r := s
	while r.count("**") >= 2:
		r = _swap_once(r, "**", "[b]", "[/b]")
	while r.count("`") >= 2:
		r = _swap_once(r, "`", "[i]", "[/i]")
	return r

static func _swap_once(s: String, mark: String, a: String, b: String) -> String:
	var i := s.find(mark)
	var j := s.find(mark, i + mark.length())
	if i < 0 or j < 0:
		return s
	return s.substr(0, i) + a + s.substr(i + mark.length(), j - i - mark.length()) + b + s.substr(j + mark.length())

func _quests(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var top := HBoxContainer.new()
	body.add_child(top)
	for t in [["quests", "Quests"], ["roteiro", "Roteiro"]]:
		var tb := UiKit.button(t[1], _set_quests_tab.bind(t[0]), 110)
		tb.toggle_mode = true
		tb.button_pressed = _quests_tab == t[0]
		top.add_child(tb)
	if _quests_tab == "roteiro":
		_roteiro(body, p)
		return
	body.add_child(UiKit.label("Ativas:", 13, UiKit.GOLD))
	if p.quests_active.is_empty():
		body.add_child(UiKit.label("Nenhuma quest ativa. Procure NPCs marcados com [Quest].", 12, UiKit.MUTED))
	for qid in QuestSystem.by_relevance(p, p.quests_active.keys()):     # repetível de nível baixo no fim
		var q: QuestDef = GameData.quests[qid]
		var prog := QuestSystem.progress(p, q)
		var card := UiKit.panel(UiKit.BG_LIGHT, Color(0.3, 0.28, 0.35))
		body.add_child(card)
		var v := VBoxContainer.new()
		card.add_child(v)
		v.add_child(UiKit.label("%s   %d/%d%s" % [q.coded_title(), prog, q.count, "  ✔" if prog >= q.count else ""], 14, Color(0.6, 1, 0.6) if prog >= q.count else UiKit.TEXT))
		if q.repeatable:
			v.add_child(UiKit.repeat_label(q, 11))
		v.add_child(UiKit.para(q.description, 11))
		v.add_child(UiKit.para("Onde: %s · Entregar para: %s · Recompensa: %s" % [q.map_hint, _npc_name(q.turnin()), _reward_text(q)], 11, UiKit.MUTED))
		v.add_child(UiKit.button("Desistir", func(): QuestSystem.abandon(p, q), 90))
	body.add_child(UiKit.hsep())
	var once: Array = p.quests_completed.filter(func(id): return GameData.quests.has(id) and not GameData.quests[id].repeatable)
	var again: Array = []          # sem repetir: o repetível com título por contagem fica várias vezes na lista (QuestSystem.repeat_count)
	for id in p.quests_completed:
		if GameData.quests.has(id) and GameData.quests[id].repeatable and not again.has(id):
			again.append(id)
	body.add_child(UiKit.label("Concluídas: %d" % once.size(), 13, UiKit.MUTED))
	for qid in once:
		body.add_child(UiKit.label("✔ " + GameData.quests[qid].coded_title(), 11, UiKit.MUTED))
	if not again.is_empty():
		body.add_child(UiKit.label("Repetíveis já feitas (pegue de novo):", 13, UiKit.QUEST_REPEAT))
		for qid in again:
			var rq: QuestDef = GameData.quests[qid]
			var txt := "↻ %s  —  %s" % [rq.coded_title(), QuestSystem.npc_name(rq.giver_npc)]
			var ct: Dictionary = Balance.QUEST_COUNT_TITLES.get(qid, {})
			if not ct.is_empty():
				txt += "  ·  %d/%d para o título %s" % [mini(QuestSystem.repeat_count(p, qid), int(ct["count"])), int(ct["count"]), ct["title"]]
			var l := UiKit.label(txt, 11, UiKit.QUEST_REPEAT)
			l.add_theme_font_override("font", UiKit.mark_font())
			body.add_child(l)

func _reward_text(q: QuestDef) -> String:
	var parts: Array = ["%d XP" % q.reward_xp, "%d ouro" % q.reward_gold]
	for item_id in q.reward_items:
		parts.append("%dx %s" % [int(q.reward_items[item_id]), GameData.items[item_id].name])
	if q.reward_gear_tier >= 0:
		parts.append("1 peça de equipamento")
	return ", ".join(parts)

func _npc_name(npc_id: String) -> String:
	for mid in GameData.maps:
		for n in GameData.maps[mid].npcs:
			if n["id"] == npc_id:
				return n["name"]
	return npc_id

# ---------------------------------------------------------------------------

## Grupo: membros (líder pode promover/expulsar), sair, e quem está por perto para convidar.
func _party(body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var members: Array = Sim.party_members(p)
	var leader: SimEntity = Sim.party_leader(p)
	var i_lead := leader == null or leader == p
	body.add_child(UiKit.label("Membros  %d/%d" % [members.size(), Balance.PARTY_MAX], 14, UiKit.GOLD))
	if p.party_id < 0:
		body.add_child(UiKit.para("Você está sozinho. Convide alguém abaixo ou digite /convidar nome no chat.", 12, UiKit.MUTED))
	else:
		for m in members:
			body.add_child(_party_row(p, m, m == leader, i_lead))
		var plan: String = Sim.party_plan(p)
		if leader and leader.kind == SimEntity.Kind.BOT:
			body.add_child(UiKit.para("%s lidera e completa o grupo sozinho. Plano: %s" % [leader.name, plan if plan != "" else "decidindo..."], 12, UiKit.TEXT))
			body.add_child(UiKit.button("Retomar a liderança", func(): Sim.party_take_lead(p); _rebuild("party"), 190))
		body.add_child(UiKit.button("Sair do grupo", func(): Sim.party_leave(p), 150))
	body.add_child(UiKit.para("XP de abates dividida com quem estiver a até %dm (+%d%% por membro, nível até %d de diferença). Curas e buffs em área só valem para o grupo." % [int(Balance.PARTY_SHARE_RANGE), int(Balance.PARTY_XP_BONUS * 100), Balance.PARTY_LEVEL_GAP], 11, UiKit.MUTED))
	body.add_child(UiKit.hsep())
	var h := HBoxContainer.new()
	body.add_child(h)
	var t := UiKit.label("Por perto", 14, UiKit.GOLD)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(t)
	h.add_child(UiKit.button("Atualizar", func(): _rebuild("party")))
	# só quem dá para convidar agora (sem grupo, sem convite pendente, nível compatível)
	var blocked: String = Sim.party_invite_blocked(p)
	var near: Array = Sim.party_invitable_near(p)
	if blocked != "":
		body.add_child(UiKit.label(blocked, 12, UiKit.MUTED))
	elif near.is_empty():
		body.add_child(UiKit.label("Ninguém por perto para formar grupo (até %dm, nível até %d de diferença)." % [int(Balance.PARTY_NEARBY_RANGE), Balance.PARTY_LEVEL_GAP], 12, UiKit.MUTED))
	_rival_invite_row(body)
	for e in near.slice(0, 10):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		body.add_child(row)
		row.add_child(UiKit.class_icon(e.class_def, 22))
		var l := UiKit.label("%s  ·  %s %d" % [e.name, e.class_def.name, e.level], 12, UiKit.TEXT)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		row.add_child(UiKit.button("Convidar", _invite.bind(e.id), 96))

## Rival na janela P (pedido do jogador 2026-12-04): o mesmo Convidar da aba Rival da janela O, de qualquer mapa e sem limite
## de nível. Some se não há rival ou se ele já está no grupo.
func _rival_invite_row(body: VBoxContainer) -> void:
	var r: Dictionary = RosterSystem.rival_entry(Sim) if Sim.roster_on else {}
	if r.is_empty():
		return
	var e: SimEntity = RosterSystem.entity_of(Sim, r)
	if e != null and Sim.same_party(e, Sim.player):
		return
	var err: String = Sim.rival_invite_error()
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	body.add_child(row)
	var l := UiKit.label("⚔ %s (rival)  ·  Lv %d" % [r.get("name", "?"), int(r.get("level", 1))], 12, Color(1.0, 0.55, 0.45))
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(l)
	var b := UiKit.button("Convidar", _on_rival_invite, 96)
	b.disabled = err != ""
	b.tooltip_text = err if err != "" else "Chamar o rival para o grupo: vem de onde estiver."
	row.add_child(b)

func _on_rival_invite() -> void:
	Sim.rival_invite()
	_rebuild("party")

func _party_row(p: SimEntity, m: SimEntity, is_leader: bool, i_lead: bool) -> Control:
	var card := UiKit.panel(UiKit.BG_LIGHT, m.class_def.color.darkened(0.3))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	card.add_child(row)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(v)
	var where := "" if m.map_id == p.map_id else "  · " + Sim.map_def(m.map_id).name
	v.add_child(UiKit.label("%s%s%s" % ["♛ " if is_leader else "", m.name, "  (você)" if m == p else ""], 13, Color(0.6, 1.0, 0.65) if m != p else UiKit.GOLD))
	v.add_child(UiKit.label("%s Lv.%d  ·  HP %d%%%s%s" % [m.class_def.name, m.level, int(100.0 * m.hp / maxf(1.0, m.stats.max_hp)), where, "  ✝" if not m.is_alive() else ""], 11, UiKit.MUTED))
	if i_lead and m != p:
		row.add_child(UiKit.button("Líder", func(): Sim.party_promote(p, m)))
		row.add_child(UiKit.button("Expulsar", func(): Sim.party_kick(p, m)))
	return card

func _invite(target_id: int) -> void:
	var t: SimEntity = Sim.get_entity(target_id)
	if t:
		Sim.party_invite(Sim.player, t)
	_rebuild("party")

