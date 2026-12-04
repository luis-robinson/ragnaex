class_name ParagonUi
extends RefCounted
## Janela Maestria (tecla da ação ui_paragon, padrão N; GDD design/gdd/fim-de-jogo-60.md §7). Só lê a sim e age por
## Sim.paragon_add / paragon_reset; as regras ficam no ParagonSystem. Abaixo do 60 explica quando abre.

static var tab := "attributes"         # aba aberta (ParagonSystem.TABS)

const TAB_NAMES := {"attributes": "Atributos", "attack": "Ataque", "defense": "Defesa", "utility": "Utilidade"}
const NAMES := {
	"attr_FOR": "Força (FOR)", "attr_AGI": "Agilidade (AGI)", "attr_INT": "Inteligência (INT)", "attr_VIT": "Vitalidade (VIT)", "attr_WILL": "Vontade (WILL)",
	"atk_pct": "ATK físico", "matk_pct": "ATK mágico", "crit": "Chance de crítico", "crit_dmg_pct": "Dano crítico", "aspd_pct": "Velocidade de ataque", "aoe_pct": "Dano em área",
	"def_pct": "Defesa", "hp_pct": "Vida máxima", "dr_pct": "Redução de dano", "cc_resist_pct": "Resistência a controle", "block": "Bloqueio (com escudo)",
	"speed_pct": "Velocidade de movimento", "mp_regen_pct": "Regeneração de MP", "mp_cost_pct": "Custo de MP", "gold_find_pct": "Ouro de monstros", "cdr": "Recarga das skills",
}
const MINUS := ["mp_cost_pct", "cdr"]     # stats que aparecem como redução

## Texto do valor somado de `pts` pontos (vírgula decimal). Ex.: ("atk_pct", 12) -> "+6%"; ("crit", 12) -> "+1,2%"; ("attr_FOR", 4) -> "+20"; ("cdr", 10) -> "−1%".
static func value_text(stat: String, pts: int) -> String:
	var v := ParagonSystem.step_of(stat) * pts
	if stat.begins_with("attr_"):
		return "+%d" % int(round(v))
	var num := ("%d" % int(v)) if is_equal_approx(v, roundf(v)) else ("%.1f" % v).replace(".", ",")
	return ("−%s%%" if stat in MINUS else "+%s%%") % num

## Pontos por stat na tela: "12 / 50" (com teto) ou "12".
static func points_text(stat: String, pts: int) -> String:
	var c := ParagonSystem.cap_of(stat)
	return ("%d / %d" % [pts, c]) if c >= 0 else str(pts)

static func build(win, body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	if p == null:
		return
	var inf: Dictionary = Sim.paragon_info(p)
	if not inf.get("unlocked", false):
		body.add_child(UiKit.label("Maestria", 18, UiKit.GOLD))
		body.add_child(UiKit.para("A Maestria abre no nível %d. Depois dele, todo XP vira níveis de Maestria e cada nível dá um ponto para pôr em Atributos, Ataque, Defesa ou Utilidade. O reset é grátis." % Balance.MAX_LEVEL, 13))
		body.add_child(UiKit.para("Você está no nível %d." % p.level, 13, UiKit.MUTED))
		return
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	head.add_child(UiKit.label("Maestria %d" % int(inf["level"]), 20, UiKit.GOLD))
	var free := int(inf["free"])
	var fl := UiKit.label("Pontos livres: %d" % free, 15, UiKit.GOLD if free > 0 else UiKit.MUTED)
	fl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	head.add_child(fl)
	body.add_child(head)
	var bar := UiKit.bar(Color(0.55, 0.4, 0.95), 14)
	bar.max_value = maxi(1, int(inf["need"]))
	bar.value = int(inf["xp"])
	body.add_child(bar)
	body.add_child(UiKit.para("%d / %d XP para a Maestria %d" % [int(inf["xp"]), int(inf["need"]), int(inf["level"]) + 1], 12, UiKit.MUTED))
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	for t in ParagonSystem.TABS:
		var tid: String = t[0]
		var tb := UiKit.button(str(TAB_NAMES.get(tid, tid)), func(): ParagonUi.tab = tid; win.refresh_window("paragon"), 110)
		if tid == tab:
			tb.add_theme_color_override("font_color", UiKit.GOLD)
			tb.add_theme_stylebox_override("normal", UiKit.panel_style(Color(0.3, 0.24, 0.16, 1.0), UiKit.GOLD, 4, 2))
		tabs.add_child(tb)
	body.add_child(tabs)
	body.add_child(UiKit.hsep(4))
	var stats: Array = []
	for t in ParagonSystem.TABS:
		if t[0] == tab:
			stats = t[1]
	var alloc: Dictionary = inf["alloc"]
	for st: String in stats:
		var pts := int(alloc.get(st, 0))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var nl := UiKit.label(str(NAMES.get(st, st)), 14)
		nl.custom_minimum_size.x = 210
		row.add_child(nl)
		var vl := UiKit.label(value_text(st, pts), 14, UiKit.GOLD if pts > 0 else UiKit.MUTED)
		vl.custom_minimum_size.x = 80
		row.add_child(vl)
		var pl := UiKit.label(points_text(st, pts), 13, UiKit.MUTED)
		pl.custom_minimum_size.x = 70
		row.add_child(pl)
		var plus := UiKit.button("+", func(): ParagonUi.press(win, st), 40)
		plus.disabled = Sim.paragon_add_error(p, st) != ""
		plus.tooltip_text = "+%s por ponto (Shift: +%d pontos)" % [value_text(st, 1).substr(1), Balance.PARAGON_SHIFT_STEP]
		row.add_child(plus)
		body.add_child(row)
	body.add_child(UiKit.hsep(6))
	var foot := HBoxContainer.new()
	var hint := UiKit.para("Shift + clique põe %d de uma vez. Fora de Atributos o teto é %d pontos por stat." % [Balance.PARAGON_SHIFT_STEP, Balance.PARAGON_CAP], 12, UiKit.MUTED)
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(hint)
	var rb := UiKit.button("Resetar (grátis)", func(): Sim.paragon_reset(p); win.refresh_window("paragon"), 150)
	rb.disabled = int(inf["spent"]) == 0
	foot.add_child(rb)
	body.add_child(foot)

## "+" da linha: 1 ponto, ou Balance.PARAGON_SHIFT_STEP com Shift.
static func press(win, stat: String) -> void:
	var n := Balance.PARAGON_SHIFT_STEP if Input.is_key_pressed(KEY_SHIFT) else 1
	if Sim.paragon_add(Sim.player, stat, n) > 0:
		Sfx.ui("ui_open")
	win.refresh_window("paragon")
