class_name RaidFrames
extends RefCounted
## Quadros compactos do grupo de raide de 10 (M4; GDD fim-de-jogo-60-masmorras-raides §5.3/§8). Só apresentação: lê
## `Sim.raid_info()` (contrato em production/session-state/m4-contract.md) e, a cada quadro, a vida das entidades.
## Dois blocos lado a lado no lugar dos quadros do grupo (seu grupo | 2º grupo), uma linha por membro: papel (letra na
## cor do papel), nome (♛ = líder da raide, "(você)"), barra de vida fina; morto = ✝ e a linha apagada.
## Funções puras (`active`, `columns`, `role_*`, `name_text`, `say_error`) para os testes; `build` monta, `update` atualiza.

const ROLE_GLYPH := {"tank": "T", "healer": "C", "dps": "D"}
const ROLE_NAME := {"tank": "Tanque", "healer": "Cura", "dps": "Dano"}
const ROLE_COLOR := {"tank": Color(0.45, 0.68, 1.0), "healer": Color(0.5, 1.0, 0.55), "dps": Color(1.0, 0.76, 0.42)}
const DEAD_COLOR := Color(0.5, 0.5, 0.53)
const NAME_COLOR := Color(0.92, 0.92, 0.88)
const SELF_COLOR := Color(1.0, 0.91, 0.66)
const HP_COLOR := Color(0.85, 0.25, 0.3)
const COL_W := 146               # duas colunas cabem na largura da coluna lateral do HUD (Hud.SIDE_W 300)
const NAME_W := 112
const DEAD_ALPHA := 0.5
const TITLES := ["Seu grupo", "Grupo 2"]
const NO_RAID := "Você não está num grupo de raide."
const CHAT_COLOR := "#ffb070"     # canal "raid" no chat (laranja-claro; o do grupo é verde, o da guilda verde-água)
const CHAT_TAG := "[Raide] "
const SYSTEM_SENDER := "Raide"   # avisos da sim no canal (sem repetir a etiqueta: "Raide: ...")

## Há grupo de raide (o `raid_info` diz `active` e traz ao menos um grupo).
static func active(info: Dictionary) -> bool:
	return bool(info.get("active", false)) and not (info.get("parties", []) as Array).is_empty()

## Os dois blocos em ordem (o grupo do jogador primeiro): [{title, main, members}]. No máximo 2.
static func columns(info: Dictionary) -> Array:
	if not active(info):
		return []
	var ps: Array = (info["parties"] as Array).duplicate()
	ps.sort_custom(func(a, b): return bool(a.get("main", false)) and not bool(b.get("main", false)))
	var out: Array = []
	for i in mini(ps.size(), 2):
		out.append({"title": TITLES[0] if bool(ps[i].get("main", false)) else TITLES[1],
			"main": bool(ps[i].get("main", false)), "members": ps[i].get("members", [])})
	return out

## Contagem para o título do bloco: "Seu grupo 4/5" (vivos / total).
static func column_title(col: Dictionary) -> String:
	var ms: Array = col.get("members", [])
	var alive := ms.filter(func(m): return bool(m.get("alive", true))).size()
	return "%s %d/%d" % [str(col.get("title", "")), alive, ms.size()]

static func role_glyph(role: String) -> String:
	return str(ROLE_GLYPH.get(role, "D"))

static func role_color(role: String) -> Color:
	return ROLE_COLOR.get(role, ROLE_COLOR["dps"])

static func role_name(role: String) -> String:
	return str(ROLE_NAME.get(role, ROLE_NAME["dps"]))

## Nome da linha: "✝ " se morto, "♛ " se líder da raide; o jogador ganha "(você)" na dica, não no nome (coluna estreita).
static func name_text(m: Dictionary, leader_id: int) -> String:
	var pre := ""
	if not bool(m.get("alive", true)):
		pre = "✝ "
	elif int(m.get("id", -1)) == leader_id:
		pre = "♛ "
	return pre + str(m.get("name", ""))

static func hp_frac(m: Dictionary) -> float:
	var mx := float(m.get("max_hp", 0))
	return clampf(float(m.get("hp", 0)) / mx, 0.0, 1.0) if mx > 0.0 else 0.0

## Dica da linha: nome, papel, classe e nível.
static func tip_text(m: Dictionary) -> String:
	var cd: ClassDef = GameData.classes.get(str(m.get("class", ""))) if GameData else null
	return "%s%s\n%s · %s %d" % [str(m.get("name", "")), " (você)" if bool(m.get("player", false)) else "", role_name(str(m.get("role", ""))),
		cd.name if cd else str(m.get("class", "")), int(m.get("level", 0))]

## Por que o /r não sai ("" = sai): fora de uma raide, o aviso; texto vazio, nada a dizer.
static func say_error(info: Dictionary, text: String) -> String:
	if not active(info):
		return NO_RAID
	if text.strip_edges() == "":
		return "Escreva algo depois do /r."
	return ""

## Linha do chat do canal "raid" (BBCode; o texto já escapado por quem chama).
static func chat_line(sender: String, text: String) -> String:
	return "[color=%s][b]%s%s:[/b][/color] %s\n" % [CHAT_COLOR, "" if sender == SYSTEM_SENDER else CHAT_TAG, sender, text]

## Monta os dois blocos em `box` (limpo por quem chama). Devolve as linhas [{id, row, name, hp, glyph, leader}] para o `update`.
static func build(box: Container, info: Dictionary) -> Array:
	var frames: Array = []
	var cols := columns(info)
	if cols.is_empty():
		return frames
	var leader := int(info.get("leader", -1))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.set_meta("raid_frames", true)
	box.add_child(h)
	for col: Dictionary in cols:
		var fr := UiKit.panel(Color(0.05, 0.05, 0.08, 0.72), UiKit.BORDER if bool(col["main"]) else UiKit.BORDER.darkened(0.35))
		fr.custom_minimum_size = Vector2(COL_W, 0)
		fr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fr.set_meta("raid_column", bool(col["main"]))
		h.add_child(fr)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 1)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fr.add_child(v)
		var t := UiKit.label(column_title(col), 11, UiKit.GOLD)
		t.set_meta("raid_title", true)
		v.add_child(t)
		for m: Dictionary in col["members"]:
			var row := VBoxContainer.new()
			row.add_theme_constant_override("separation", 0)
			row.mouse_filter = Control.MOUSE_FILTER_PASS
			row.tooltip_text = tip_text(m)
			row.set_meta("raid_member", int(m.get("id", -1)))
			v.add_child(row)
			var top := HBoxContainer.new()
			top.add_theme_constant_override("separation", 4)
			top.mouse_filter = Control.MOUSE_FILTER_IGNORE
			row.add_child(top)
			var role := str(m.get("role", "dps"))
			var g := UiKit.label(role_glyph(role), 11, role_color(role))
			g.custom_minimum_size = Vector2(10, 0)
			top.add_child(g)
			var nm := UiKit.label(name_text(m, leader), 11, SELF_COLOR if bool(m.get("player", false)) else NAME_COLOR)
			nm.clip_text = true
			nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			nm.custom_minimum_size = Vector2(NAME_W, 0)
			nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			top.add_child(nm)
			var hp := UiKit.bar(HP_COLOR, 5)
			hp.mouse_filter = Control.MOUSE_FILTER_IGNORE
			hp.max_value = 1.0
			hp.step = 0.0
			hp.value = hp_frac(m)
			row.add_child(hp)
			var f := {"id": int(m.get("id", -1)), "row": row, "name": nm, "hp": hp, "glyph": g, "leader": leader, "role": role,
				"dead": not bool(m.get("alive", true)), "title": t, "col": col}
			_paint(f, m)
			frames.append(f)
	return frames

## Vida, morte e ✝ de cada linha (lido da entidade; entidade sumida = fica como está).
static func update(frames: Array) -> void:
	var changed := false
	for f: Dictionary in frames:
		var e: SimEntity = Sim.get_entity(int(f["id"]))
		if e == null:
			continue
		var m := {"id": e.id, "name": e.name, "hp": e.hp, "max_hp": e.stats.max_hp, "alive": e.is_alive(), "player": e == Sim.player}
		var was := bool(f.get("dead", false))
		_paint(f, m)
		changed = changed or was != bool(f["dead"])
	if changed:
		retitle(frames)

## Título de cada bloco ("Grupo 2 4/5") pelo estado das linhas.
static func retitle(frames: Array) -> void:
	var cols := {}
	for f: Dictionary in frames:
		var t := f["title"] as Label
		if not is_instance_valid(t):
			continue
		var c: Dictionary = cols.get(t.get_instance_id(), {"label": t, "name": str((f["col"] as Dictionary).get("title", "")), "alive": 0, "n": 0})
		c["n"] = int(c["n"]) + 1
		c["alive"] = int(c["alive"]) + (0 if bool(f["dead"]) else 1)
		cols[t.get_instance_id()] = c
	for c: Dictionary in cols.values():
		(c["label"] as Label).text = "%s %d/%d" % [c["name"], int(c["alive"]), int(c["n"])]

static func _paint(f: Dictionary, m: Dictionary) -> void:
	var alive := bool(m.get("alive", true))
	var hp := f["hp"] as ProgressBar
	if is_instance_valid(hp):
		hp.value = hp_frac(m) if alive else 0.0
	if bool(f.get("dead", false)) == (not alive) and f.has("_painted"):
		return
	f["dead"] = not alive
	f["_painted"] = true
	var nm := f["name"] as Label
	if is_instance_valid(nm):
		nm.text = name_text(m, int(f["leader"]))
		nm.add_theme_color_override("font_color", DEAD_COLOR if not alive else (SELF_COLOR if bool(m.get("player", false)) else NAME_COLOR))
	var g := f["glyph"] as Label
	if is_instance_valid(g):
		g.add_theme_color_override("font_color", DEAD_COLOR if not alive else role_color(str(f["role"])))
	var row := f["row"] as Control
	if is_instance_valid(row):
		row.modulate.a = DEAD_ALPHA if not alive else 1.0
