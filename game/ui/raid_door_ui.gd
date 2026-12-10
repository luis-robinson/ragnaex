class_name RaidDoorUi
extends RefCounted
## Janela da porta da raide (modo "raid_door" do npc_ui; GDD fim-de-jogo-60-masmorras-raides §5.2/§8 "Porta da raide", M4).
## Abre com a tecla de interagir perto do portal de entrada da raide (Hud: `door_at`). Só apresentação: lê
## `Sim.raid_door_info` / `raid_open_error` e pede `Sim.raid_open` / `raid_reset` (contrato em production/session-state/m4-contract.md).
## Por dificuldade: aberta/trancada + motivo, tamanho do grupo, chefes salvos por ala (Heroica), "Entrar" e "Recomeçar raide"
## (o 2º clique confirma). A Normal é o mapa compartilhado: entra-se pelo portal. Testes trocam a fonte por `src` (como o VaultUi).

const OPEN_COLOR := Color(0.6, 1.0, 0.6)
const LOCKED := Color(0.55, 0.53, 0.58)
const DEAD_COLOR := Color(0.62, 0.6, 0.6)
const ALIVE_COLOR := Color(0.95, 0.9, 0.8)
const HEROIC_COLOR := Color(1.0, 0.62, 0.35)
const ERR_COLOR := Color(1.0, 0.6, 0.5)
static var src: Object = null          # fonte da sim (null = Sim); o teste põe uma sim falsa
static var raid := ""                  # raide da porta aberta
static var msg := ""
static var msg_ok := false
static var confirm_reset := ""         # dificuldade com "Recomeçar raide" esperando o 2º clique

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

static func info_of(p: SimEntity, r: String) -> Dictionary:
	var v: Variant = api("raid_door_info", [p, r], {})
	return v if v is Dictionary else {}

## Raide cuja porta (portal de entrada no mapa `def`) está a até `Balance.RAID60_DOOR_NEAR` m de `pos` ("" = nenhuma).
## Mesma conta de `RaidLadderSystem.door_near`; serve só para o aviso "[F] Porta da raide" (a sim decide de novo ao abrir).
static func door_at(def: MapDef, pos: Vector3) -> String:
	if def == null:
		return ""
	for pt: Dictionary in def.portals:
		var target := RaidLadderSystem.raid_of_map(str(pt.get("target_map", "")))     # R1 M5: a porta leva à 1ª ala
		if target != "" and RaidLadderSystem.entry_map(target) == str(pt["target_map"]) and RaidLadderSystem.raid_of_map(def.id) != target \
				and (pt["pos"] as Vector3).distance_to(pos) <= Balance.RAID60_DOOR_NEAR:
			return target
	return ""

## Texto do aviso no chão: "[F] Porta da raide: Coração da Fenda".
static func prompt_text(r: String, key: String) -> String:
	var rname := str((MapsCatalog.RAID_LADDER.get(r, {}) as Dictionary).get("name", r))
	return "[%s] Porta da raide: %s" % [key, rname]

## Título da janela: "R1 · Coração da Fenda".
static func title_text(info: Dictionary) -> String:
	return "%s · %s" % [str(info.get("short", "")), str(info.get("name", ""))]

## Estado da dificuldade: "Vencida ✔" / "Aberta" / "Trancada".
static func status_text(d: Dictionary) -> String:
	if not bool(d.get("open", false)):
		return "Trancada"
	return "Vencida ✔" if bool(d.get("cleared", false)) else "Aberta"

static func status_color(d: Dictionary) -> Color:
	return OPEN_COLOR if bool(d.get("open", false)) else LOCKED

## "Grupo de 10 · nível 60" / "Grupo de 5 · mapa compartilhado".
static func size_text(d: Dictionary) -> String:
	if bool(d.get("shared", false)):
		return "Grupo de %d · mapa compartilhado" % int(d.get("size", Balance.PARTY_MAX))
	return "Grupo de raide de %d · nível %d" % [int(d.get("size", Balance.RAID_HEROIC_SIZE)), Balance.RAID_HEROIC_LEVEL]

## Progresso salvo: "Chefes salvos: 1/2".
static func progress_text(d: Dictionary) -> String:
	return "Chefes salvos: %d/%d" % [(d.get("dead", []) as Array).size(), int(d.get("total", 0))]

## Linha de um chefe na ala: "✝ Nome (morto)" ou "◆ Nome".
static func boss_text(b: Dictionary) -> String:
	return ("✝ %s (morto)" if bool(b.get("dead", false)) else "◆ %s") % str(b.get("name", b.get("id", "")))

## Por que "Entrar" está apagado ("" = entra). Normal: entra-se pelo portal; trancada: o motivo; senão o que a sim disser.
static func enter_error(p: SimEntity, info: Dictionary, d: Dictionary) -> String:
	if bool(d.get("shared", false)):
		return "A Normal é a raide de sempre: entre pelo portal."
	if not bool(d.get("open", false)):
		return str(d.get("reason", "Trancada."))
	return str(api("raid_open_error", [p, str(info.get("raid", raid)), str(d.get("id", ""))], ""))

## Por que "Recomeçar raide" está apagado ("" = pode).
static func reset_error(info: Dictionary, d: Dictionary) -> String:
	if bool(d.get("shared", false)):
		return "A Normal não guarda progresso."
	if bool(info.get("running", false)):
		return "A raide está aberta agora: saia dela antes."
	if (d.get("dead", []) as Array).is_empty():
		return "Nenhum chefe salvo para recomeçar."
	return ""

static func build(ui, body: VBoxContainer) -> void:
	var p := _player()
	var info := info_of(p, raid)
	if info.is_empty() or (info.has("error") and not info.has("difficulties")):
		body.add_child(UiKit.para(str(info.get("error", "Raide desconhecida.")), 13, ERR_COLOR))
		_footer(ui, body)
		return
	var head := HBoxContainer.new()
	body.add_child(head)
	var t := UiKit.label(title_text(info), 16, UiKit.GOLD)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(t)
	head.add_child(UiKit.label("Ato %s" % _roman(int(info.get("act", 0))), 13, UiKit.MUTED))
	if str(info.get("error", "")) != "":
		body.add_child(UiKit.para(str(info["error"]), 12, ERR_COLOR))
	if bool(info.get("running", false)):
		body.add_child(UiKit.para("A Heroica desta raide está aberta agora.", 12, HEROIC_COLOR))
	for d: Dictionary in info.get("difficulties", []):
		body.add_child(UiKit.hsep())
		_diff_block(ui, body, p, info, d)
	if msg != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para(msg, 12, OPEN_COLOR if msg_ok else ERR_COLOR))
	_footer(ui, body)

static func _diff_block(ui, body: VBoxContainer, p: SimEntity, info: Dictionary, d: Dictionary) -> void:
	var did := str(d.get("id", ""))
	var heroic := not bool(d.get("shared", false))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.set_meta("raid_diff", did)
	body.add_child(row)
	var nm := UiKit.label(str(d.get("name", did)), 15, (HEROIC_COLOR if heroic else ALIVE_COLOR) if bool(d.get("open", false)) else LOCKED)
	nm.custom_minimum_size = Vector2(90, 0)
	row.add_child(nm)
	var sz := UiKit.label(size_text(d), 12, UiKit.MUTED)
	sz.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(sz)
	var st := UiKit.label(status_text(d), 13, status_color(d))
	st.set_meta("raid_status", did)
	row.add_child(st)
	if not bool(d.get("open", false)):
		var why := UiKit.para(str(d.get("reason", "")), 12, LOCKED)
		why.set_meta("raid_reason", did)
		body.add_child(why)
	if not heroic:
		body.add_child(UiKit.para("Entre pelo portal com o seu grupo de 5 (o mapa é o de sempre).", 12, UiKit.MUTED))
		return
	body.add_child(UiKit.label(progress_text(d), 13, UiKit.GOLD))
	for w: Dictionary in info.get("wings", []):
		var wv := VBoxContainer.new()
		wv.add_theme_constant_override("separation", 0)
		body.add_child(wv)
		wv.add_child(UiKit.label("Ala: %s" % str(w.get("name", "")), 12, UiKit.MUTED))
		for b: Dictionary in w.get("bosses", []):
			var bl := UiKit.label("   " + boss_text(b), 12, DEAD_COLOR if bool(b.get("dead", false)) else ALIVE_COLOR)
			bl.set_meta("raid_boss", str(b.get("id", "")))
			wv.add_child(bl)
	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 8)
	body.add_child(btns)
	var why_in := enter_error(p, info, d)
	var be := UiKit.button("Entrar", func(): _enter(ui, did), 120)
	be.disabled = why_in != ""
	be.tooltip_text = why_in
	be.set_meta("raid_enter", did)
	btns.add_child(be)
	var why_rs := reset_error(info, d)
	var confirming := confirm_reset == did and why_rs == ""
	var br := UiKit.button("Confirmar: zerar os chefes?" if confirming else "Recomeçar raide", func(): _reset(ui, did), 200)
	br.disabled = why_rs != ""
	br.tooltip_text = why_rs if why_rs != "" else "Os chefes salvos desta dificuldade voltam a nascer."
	br.set_meta("raid_reset", did)
	btns.add_child(br)
	if why_in != "" and bool(d.get("open", false)):
		btns.add_child(UiKit.label(why_in, 12, ERR_COLOR))

static func _footer(ui, body: VBoxContainer) -> void:
	body.add_child(UiKit.hsep())
	var back := HBoxContainer.new()
	body.add_child(back)
	back.add_child(UiKit.button("Fechar", ui.close, 100))

static func _roman(n: int) -> String:
	return ["", "I", "II", "III", "IV", "V", "VI"][n] if n >= 0 and n <= 6 else str(n)

static func _enter(ui, did: String) -> void:
	confirm_reset = ""
	msg = str(api("raid_open", [_player(), raid, did], "Não deu para abrir."))
	msg_ok = msg == ""
	if msg_ok:
		ui.close()
		return
	ui._rebuild()

static func _reset(ui, did: String) -> void:
	if confirm_reset != did:
		confirm_reset = did
		msg = ""
		ui._rebuild()
		return
	confirm_reset = ""
	msg = str(api("raid_reset", [_player(), raid, did], "Não deu para recomeçar."))
	msg_ok = msg == ""
	if msg_ok:
		msg = "Raide recomeçada: os chefes voltam a nascer."
	ui._rebuild()
