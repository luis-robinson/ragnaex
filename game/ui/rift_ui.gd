class_name RiftUi
extends RefCounted
## Janela da Pedra das Fendas (modo "rift" do npc_ui; GDD fim-de-jogo-60 §2, pacote E2). Só apresentação: lê
## `Sim.rift_info` / `Sim.rift_open_error` e pede `Sim.rift_open`. Uma linha por Fenda: nome, ato, Guardião, maior nível
## aberto, escolha do nível (1..aberto) e "Entrar"; sem acesso (nível 60 + epílogo do Ato V) mostra o motivo.

const JADE := Color(0.25, 1.0, 0.6)
static var pick := {}          # id da Fenda -> nível escolhido na janela (sobrevive à reconstrução)
static var msg := ""            # resposta da última tentativa de entrar

## Nível escolhido para `rid` (padrão = o maior aberto), preso em 1..best.
static func level_of(rid: String, best: int) -> int:
	return clampi(int(pick.get(rid, best)), 1, maxi(1, best))

static func build(ui, body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var info: Dictionary = Sim.rift_info(p)
	body.add_child(UiKit.para("Cada Fenda guarda um ato do mundo. Lá dentro os inimigos voltam como ecos do nível %d, mais fortes a cada nível. Vença o Guardião para abrir o próximo e ganhar Marcas da Fenda." % Balance.RIFT_LEVEL, 12, UiKit.MUTED))
	var err: String = info["error"]
	if err != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para("Fechada: " + err, 13, Color(1.0, 0.6, 0.5)))
	var run: Dictionary = info["run"]
	if not run.is_empty():
		body.add_child(UiKit.para("Há uma Fenda aberta (nível %d)." % int(run["level"]), 12, UiKit.GOLD))
	for r: Dictionary in info["rifts"]:
		body.add_child(UiKit.hsep())
		body.add_child(_row(ui, p, r, err == ""))
	if msg != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para(msg, 12, Color(1.0, 0.6, 0.5)))
	body.add_child(UiKit.hsep())
	var back := HBoxContainer.new()
	body.add_child(back)
	back.add_child(UiKit.button("Voltar", func(): msg = ""; ui.mode = "dialog"; ui._rebuild(), 110))
	back.add_child(UiKit.button("Fechar", ui.close, 100))

static func _row(ui, p: SimEntity, r: Dictionary, open_ok: bool) -> Control:
	var card := UiKit.panel(UiKit.BG_LIGHT, JADE.darkened(0.45) if open_ok else Color(0.3, 0.28, 0.35))
	var v := VBoxContainer.new()
	card.add_child(v)
	var rid: String = r["id"]
	var b: int = r["best"]
	v.add_child(UiKit.label("%s  ·  Ato %s" % [r["short"], _roman(int(r["act"]))], 15, JADE if open_ok else UiKit.MUTED))
	v.add_child(UiKit.para("Guardião: %s  ·  Maior nível aberto: %d" % [r["guardian"], b], 12))
	var lv := level_of(rid, b)
	var h := HBoxContainer.new()
	v.add_child(h)
	var minus := UiKit.button("−", func(): pick[rid] = level_of(rid, b) - 1; ui._rebuild(), 36)
	minus.disabled = not open_ok or lv <= 1
	h.add_child(minus)
	var shown := UiKit.label("Nível %d" % lv, 15, UiKit.GOLD)
	shown.custom_minimum_size = Vector2(96, 0)
	shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	h.add_child(shown)
	var plus := UiKit.button("+", func(): pick[rid] = level_of(rid, b) + 1; ui._rebuild(), 36)
	plus.disabled = not open_ok or lv >= b
	h.add_child(plus)
	h.add_child(UiKit.label("   vida ×%.1f · dano ×%.1f · Marcas %d · XP ×%.1f" % [RiftSystem.hp_mult(lv), RiftSystem.atk_mult(lv),
		RiftSystem.coins(lv), 1.0 + Balance.RIFT_XP_MULT_PER_LEVEL * lv], 12, UiKit.MUTED))
	var go := UiKit.button("Entrar", func(): _enter(ui, p, rid, level_of(rid, b)), 110)
	var why := Sim.rift_open_error(p, rid, lv)
	go.disabled = why != ""
	go.tooltip_text = why
	h.add_child(go)
	return card

static func _enter(ui, p: SimEntity, rid: String, lv: int) -> void:
	var why: String = Sim.rift_open(p, rid, lv)
	msg = why
	if why == "":
		ui.close()
	else:
		ui._rebuild()

static func _roman(n: int) -> String:
	return ["", "I", "II", "III", "IV", "V"][n] if n >= 1 and n <= 5 else str(n)

## Bloco da Fenda no rastreador (BBCode; "" sem Fenda ou antes do eco dar as missões). `run` = Sim.rift_info(p)["run"].
## Ex.: "Fenda (nível 3)\n ✔ Solte os prisioneiros 3/3\n   Apague as velas negras 1/4\n   Selo: ..."
static func tracker_text(run: Dictionary) -> String:
	if run.is_empty() or (run.get("quests", []) as Array).is_empty():
		return ""
	var t := "[b][color=#59ffa0]Fenda · nível %d[/color][/b]\n" % int(run["level"])
	for q: Dictionary in run["quests"]:
		var done := bool(q["done"])
		t += "[color=%s]%s%s[/color]  %d/%d\n" % ["#9f9" if done else "#eee", "✔ " if done else "", q["text"], int(q["have"]), int(q["count"])]
	if bool(run.get("done", false)):
		t += "   [color=#888]Fenda vencida: saia pelo portal.[/color]\n"
	elif bool(run.get("seal_open", false)):
		t += "   [color=#59ffa0]Selo aberto: derrube o Guardião.[/color]\n"
	elif str(run.get("seal_hint", "")) != "":
		t += "   [color=#888]%s[/color]\n" % run["seal_hint"]
	return t

## Diálogo do eco na entrada (npc_ui, papel Balance.RIFT_ECHO_ROLE): as missões sorteadas e o que o selo pede.
static func echo_panel(body: VBoxContainer) -> void:
	var run: Dictionary = Sim.rift_info(Sim.player)["run"]
	if run.is_empty():
		return
	var card := UiKit.panel(UiKit.BG_LIGHT, JADE.darkened(0.45))
	body.add_child(card)
	var v := VBoxContainer.new()
	card.add_child(v)
	v.add_child(UiKit.label("Missões da Fenda (+%d Marcas cada na vitória; as %d abrem dois níveis)" % [Balance.RIFT_QUEST_COINS, Balance.RIFT_QUESTS_FOR_BONUS], 13, JADE))
	for q: Dictionary in run.get("quests", []):
		v.add_child(UiKit.label("%s %s  %d/%d" % ["✔" if bool(q["done"]) else "•", q["text"], int(q["have"]), int(q["count"])], 12))
	if str(run.get("seal_hint", "")) != "":
		v.add_child(UiKit.para(str(run["seal_hint"]), 11, UiKit.MUTED))
