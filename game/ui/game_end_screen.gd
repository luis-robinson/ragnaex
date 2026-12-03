class_name GameEndScreen
extends Control
## Tela "Fim do Jogo" (Ato V, GDD ato5-tributo-55-60 §8.5, D14): o epílogo "A Última Manhã" sobre as cinco bandeiras da aliança e
## depois os créditos rolando (lidos dos CREDITS.md do projeto). "Continuar" volta ao jogo no hub. Só apresentação: quem marca
## `game_end_seen` é o HUD, pelo `Sim.mark_game_end_seen`, e só quando o sinal `finished` sai (créditos no fim ou "Continuar").
## Fechar a janela antes = nada marcado: a tela volta no próximo carregamento (§8.6). Mesmo vocabulário das telas do início
## (UiKit, dourado/MUTED, entrada com fade curto). TEXTO PROVISÓRIO (§15 #7: passe do narrative-director).

## Créditos terminaram ou o jogador apertou "Continuar" (`completed` = chegou ao fim do texto dos créditos).
signal finished(completed: bool)

## Arquivos de créditos (ordem da rolagem). Vão no pacote do jogo pelo include_filter do export_presets.cfg.
const CREDITS_FILES := ["res://assets/audio/music/CREDITS.md", "res://assets/audio/CREDITS.md"]
## Cores das cinco bandeiras (Aurora, elfos, Clãs Livres, Lumeria, Semeadura): as mesmas dos emissários (MapsCatalog.CONCORDIA_NPCS).
const BANNERS := [Color(0.3, 0.42, 0.72), Color(0.36, 0.62, 0.42), Color(0.82, 0.48, 0.2), Color(0.62, 0.5, 0.8), Color(0.88, 0.76, 0.36)]
const BACKDROP := Color(0.07, 0.06, 0.09, 1.0)       # tinta do entardecer da tela de carregamento, opaca (o fim não divide a tela com o HUD)
const FADE_IN := 0.6                                  # = TitleScreen.FADE_IN
const STORY_S := 9.0                                  # s do epílogo antes de os créditos começarem a subir
const SCROLL_PX_S := 42.0                             # velocidade dos créditos (px/s na base 1600x900)
const COLUMN_W := 760.0
const BANNER_TOP := 44.0                              # px da borda de cima até a vara das bandeiras (antes colava na borda e cortava)
## Texto da tela: [título, subtítulo, epílogo (%s = nome), agradecimento, depois]. Placeholder até o passe do narrative-director.
const TEXT := ["FIM DO JOGO", "A Última Manhã",
	"Da praça de Aldara, com uma arma de treino, até a Arena do Campeão Eterno: a Noite de Azhar acabou, a Horda largou as armas, Lumeria acordou da festa, a Colheita voltou e, por fim, o Senhor do Tributo ficou sem quem marchasse por ele. Os mortos de todas as guerras pararam de jurar. Na Concórdia, cinco povos que passaram a vida se matando dividiram o pão e acordaram juntos. Não foi uma vitória: foi a primeira guerra do mundo que terminou de verdade. As cinco bandeiras repetem o nome de %s.",
	"Você terminou o RagnaEx. Obrigado por jogar!",
	"O mundo continua: o Trono Rubro, o Arauto do Tributo, os chefes de campo, os lendários de 60 e as caçadas esperam por você."]
## Abertura dos créditos (antes dos arquivos). Placeholder: os nomes do time ficam para o usuário (§15 #7).
const CREDITS_HEAD := [["#", "RagnaEx"], ["", "Um MMO de um jogador só, com bots que lembram de você."], ["", "(créditos provisórios)"],
	["##", "Feito com"], ["", "Godot Engine 4.7"], ["", "Blender (modelos, mapas e cenários gerados por script)"],
	["##", "Obrigado"], ["", "A todo mundo que jogou até a Última Manhã."]]

var player_name := ""
var _fade: Tween = null
var _roll: Control                 # coluna dos créditos (sobe com o tempo)
var _clip: Control
var _story: Control
var _t := 0.0
var _done := false

## Monta a tela para o personagem `who` (nome no epílogo; pode ser "").
static func create(who: String) -> GameEndScreen:
	var s := GameEndScreen.new()
	s.player_name = who
	return s

## A tela abre sozinha? Só para o jogador que entregou o epílogo e ainda não viu o fim; nunca em autostart/testes (§8.6).
static func should_open(completed: Array, seen: bool, autostart: bool) -> bool:
	return not autostart and not seen and MapsCatalog.ACT5_END_QUEST in completed

## Linhas dos créditos: [tipo, texto] com tipo "#" título, "##" seção, "" linha. Tabela vira "Faixa — Autor"; lista perde os links.
static func credit_lines() -> Array:
	var out: Array = CREDITS_HEAD.duplicate(true)
	for path in CREDITS_FILES:
		var src := FileAccess.get_file_as_string(path)
		if src == "":
			continue
		for raw in src.split("\n"):
			var line := raw.strip_edges()
			if line == "" or line.begins_with("|---") or line.begins_with("Gerado por"):
				continue
			if line.begins_with("#"):
				out.append(["##", line.lstrip("# ").get_slice("(", 0).strip_edges()])
			elif line.begins_with("|"):
				var cols := Array(line.trim_prefix("|").trim_suffix("|").split("|")).map(func(c): return str(c).strip_edges())
				if cols.size() >= 3 and cols[0] != "Tema":
					out.append(["", "%s — %s" % [cols[1], cols[2]]])
			elif line.begins_with("- "):
				out.append(["", line.trim_prefix("- ").get_slice(" — ", 0).strip_edges()])
			else:
				out.append(["", line])
	return out

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var bg := ColorRect.new()
	bg.color = BACKDROP
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_build_banners()
	_build_story()
	_build_credits()
	_build_button()
	if DisplayServer.get_name() != "headless":
		modulate.a = 0.0
		_fade = create_tween()
		_fade.tween_property(self, "modulate:a", 1.0, FADE_IN)

## Cinco faixas de pano pendendo de uma vara (as bandeiras da aliança), finas para não brigar com o texto; a vara fica
## BANNER_TOP abaixo da borda, com as pontas aparecendo dos dois lados (nada encosta na borda da tela).
func _build_banners() -> void:
	var rod := ColorRect.new()
	rod.color = Color(0.42, 0.33, 0.22)
	rod.set_anchors_preset(Control.PRESET_CENTER_TOP)
	rod.offset_left = -300
	rod.offset_right = 300
	rod.offset_top = BANNER_TOP - 4.0
	rod.offset_bottom = BANNER_TOP
	rod.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(rod)
	for side in [-1.0, 1.0]:                # pontas da vara (castão)
		var knob := ColorRect.new()
		knob.color = Color(0.7, 0.56, 0.32)
		knob.set_anchors_preset(Control.PRESET_CENTER_TOP)
		knob.offset_left = 300.0 * side - 6.0
		knob.offset_right = 300.0 * side + 6.0
		knob.offset_top = BANNER_TOP - 7.0
		knob.offset_bottom = BANNER_TOP + 3.0
		knob.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(knob)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_CENTER_TOP)
	row.add_theme_constant_override("separation", 28)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.offset_left = -260
	row.offset_right = 260
	row.offset_top = BANNER_TOP
	row.offset_bottom = BANNER_TOP
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in BANNERS:
		var flag := VBoxContainer.new()
		flag.add_theme_constant_override("separation", 0)
		var pole := ColorRect.new()
		pole.color = Color(0.5, 0.4, 0.28)
		pole.custom_minimum_size = Vector2(70, 6)
		flag.add_child(pole)
		var cloth := ColorRect.new()
		cloth.color = (c as Color).darkened(0.15)
		cloth.custom_minimum_size = Vector2(56, 92)
		cloth.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		flag.add_child(cloth)
		var tip := ColorRect.new()          # ponta em cauda de andorinha: um quadrado mais escuro no meio
		tip.color = (c as Color).darkened(0.45)
		tip.custom_minimum_size = Vector2(18, 14)
		tip.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		flag.add_child(tip)
		row.add_child(flag)
	add_child(row)

func _build_story() -> void:
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	_story = center
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	v.custom_minimum_size.x = COLUMN_W
	center.add_child(v)
	for row in [[TEXT[0], 46, UiKit.GOLD], [TEXT[1], 22, UiKit.TEXT]]:
		var l := UiKit.label(row[0], row[1], row[2])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	v.add_child(UiKit.hsep(8))
	var story := UiKit.label(str(TEXT[2]) % (player_name if player_name != "" else "quem lutou"), 16, UiKit.TEXT)
	story.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	story.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(story)
	var thanks := UiKit.label(str(TEXT[3]), 18, UiKit.GOLD)
	thanks.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(thanks)
	var after := UiKit.label(str(TEXT[4]), 13, UiKit.MUTED)
	after.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	after.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(after)

func _build_credits() -> void:
	_clip = Control.new()
	_clip.set_anchors_preset(Control.PRESET_FULL_RECT)
	_clip.offset_top = 120
	_clip.offset_bottom = -90
	_clip.clip_contents = true
	_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.visible = false
	add_child(_clip)
	_roll = VBoxContainer.new()
	_roll.add_theme_constant_override("separation", 6)
	_roll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_clip.add_child(_roll)
	for ln in credit_lines():
		var kind: String = ln[0]
		var l := UiKit.label(str(ln[1]), 30 if kind == "#" else (18 if kind == "##" else 13), UiKit.GOLD if kind != "" else UiKit.TEXT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = COLUMN_W
		if kind == "##":
			_roll.add_child(UiKit.hsep(14))
		_roll.add_child(l)

func _build_button() -> void:
	var btn := UiKit.button("Continuar", _on_continue, 240)
	btn.add_theme_font_size_override("font_size", 16)
	btn.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	btn.offset_left = -120
	btn.offset_right = 120
	btn.offset_top = -70
	btn.offset_bottom = -24
	add_child(btn)
	btn.grab_focus.call_deferred()

## Posição dos créditos no instante `t` (s desde a abertura): começam depois do epílogo, de baixo para cima.
func roll_offset(t: float) -> float:
	return maxf(0.0, t - STORY_S) * SCROLL_PX_S

## Pula para o instante `t` (fotos e testes: sem esperar o relógio).
func seek(t: float) -> void:
	_t = t
	if _fade and _fade.is_valid():
		_fade.kill()
	modulate.a = 1.0
	_place()

func _process(delta: float) -> void:
	if _done:
		return
	_t += delta
	_place()

func _place() -> void:
	var rolling := _t >= STORY_S
	_story.visible = not rolling
	_clip.visible = rolling
	if not rolling:
		return
	_roll.position = Vector2((_clip.size.x - COLUMN_W) * 0.5, _clip.size.y - roll_offset(_t))
	if _roll.position.y + _roll.size.y < 0.0 and not _done:
		_finish(true)

func _on_continue() -> void:
	_finish(_t >= STORY_S and _roll.position.y + _roll.size.y < 0.0)

func _finish(completed: bool) -> void:
	if _done:
		return
	_done = true
	finished.emit(completed)
