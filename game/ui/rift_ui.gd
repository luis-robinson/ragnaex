class_name RiftUi
extends RefCounted
## Janela da Pedra das Fendas (modo "rift" do npc_ui; GDD fim-de-jogo-60 §2, pacote E2). Só apresentação: lê
## `Sim.rift_info` / `Sim.rift_open_error` e pede `Sim.rift_open`. Uma linha por Fenda: nome, ato, Guardião, maior nível
## aberto, escolha do nível (1..aberto) e "Entrar"; sem acesso (nível 60 + epílogo do Ato V) mostra o motivo.
## Masmorra grande (GDD fim-de-jogo-60-masmorras-raides §4/§8, M1; `big` no rift_info): escolha Normal / Heroica / Mítica
## (trava = cinza com o motivo, ✔ por dificuldade vencida), o nível só na Mítica (com a linha de afixos quando a sim der),
## "Entrar" manda a dificuldade e "Diário" abre o Diário de Encontros. Fenda sem `big` fica como antes.
## Testes trocam a fonte por `src` (como o AuctionUi); a sim sem o argumento da dificuldade recebe só (e, id, nível).

const JADE := Color(0.25, 1.0, 0.6)
const LOCKED := Color(0.55, 0.53, 0.58)
const DONE := Color(0.6, 1.0, 0.6)
const DIFFS := ["normal", "heroic", "mythic"]
const DIFF_NAMES := {"normal": "Normal", "heroic": "Heroica", "mythic": "Mítica"}
const LOCK_TEXT := {"heroic": "Vença a Normal antes", "mythic": "Vença a Heroica antes"}
static var src: Object = null   # fonte da sim (null = Sim); o teste põe uma sim falsa
static var pick := {}          # id da Fenda -> nível escolhido na janela (sobrevive à reconstrução)
static var diff_pick := {}     # id da Fenda -> dificuldade escolhida ("normal" | "heroic" | "mythic")
static var msg := ""            # resposta da última tentativa de entrar

static func _src() -> Object:
	return src if src != null else Sim

## Chama `method` da fonte com no máximo os argumentos que ela aceita (sim sem a dificuldade = como antes).
static func _call(method: String, args: Array) -> Variant:
	var o := _src()
	if not o.has_method(method):
		return null
	var n := o.get_method_argument_count(method)
	if n >= 0 and n < args.size():
		args = args.slice(0, n)
	return o.callv(method, args)

## `Sim.rift_info(p)` pela fonte; {} vira o formato vazio.
static func info_of(p: SimEntity) -> Dictionary:
	var v: Variant = _call("rift_info", [p])
	var d: Dictionary = v if v is Dictionary else {}
	if not d.has("rifts"):
		d["rifts"] = []
	return d

## Corrida aberta (o "run" do rift_info; {} sem Fenda): o rastreador lê isto.
static func run_of(p: SimEntity) -> Dictionary:
	if p == null:
		return {}
	var r: Variant = info_of(p).get("run", {})
	return r if r is Dictionary else {}

## Nível escolhido para `rid` (padrão = o maior aberto), preso em 1..best.
static func level_of(rid: String, best: int) -> int:
	return clampi(int(pick.get(rid, best)), 1, maxi(1, best))

## Masmorra grande do 60 (tem Normal/Heroica)?
static func is_big(r: Dictionary) -> bool:
	return bool(r.get("big", false))

## Motivo da trava da dificuldade `d` na linha `r` do rift_info ("" = aberta). Heroica pede a Normal vencida; Mítica pede
## a Heroica vencida ou progresso antigo (best > 1). Dificuldade fora de `difficulties` (quando a sim manda a lista) = fechada.
static func diff_lock(r: Dictionary, d: String) -> String:
	if not is_big(r):
		return "" if d == "mythic" else "Só nas masmorras grandes"
	var why := ""
	match d:
		"heroic":
			if not bool(r.get("normal_done", false)):
				why = LOCK_TEXT["heroic"]
		"mythic":
			if not bool(r.get("heroic_done", false)) and int(r.get("best", 1)) <= 1:
				why = LOCK_TEXT["mythic"]
	var allowed: Array = r.get("difficulties", [])
	if why == "" and not allowed.is_empty() and not allowed.has(d):
		why = "Fechada"
	return why

## Dificuldade vencida (✔): Normal/Heroica pelos campos da sim; Mítica = algum nível vencido (best > 1).
static func diff_done(r: Dictionary, d: String) -> bool:
	match d:
		"normal":
			return bool(r.get("normal_done", false))
		"heroic":
			return bool(r.get("heroic_done", false))
	return int(r.get("best", 1)) > 1

## Dificuldade escolhida para a linha `r`: a da janela se aberta; senão a mais alta aberta. Fenda comum = "mythic".
static func diff_of(r: Dictionary) -> String:
	if not is_big(r):
		return "mythic"
	var rid := str(r.get("id", ""))
	var want := str(diff_pick.get(rid, ""))
	if want in DIFFS and diff_lock(r, want) == "":
		return want
	var best_open := "normal"
	for d: String in DIFFS:
		if diff_lock(r, d) == "":
			best_open = d
	return best_open

## Linha dos afixos da Mítica no nível `lv` ("" = a sim ainda não tem afixos: a linha some). Lê `rift_affixes(lv)` da fonte
## (Array de nomes ou de {name, text}) ou `affixes` da linha da Fenda ({nível: [...]}).
static func affix_line(r: Dictionary, lv: int) -> String:
	var v: Variant = _call("rift_affixes", [lv])
	if not (v is Array):
		var per: Variant = r.get("affixes", {})
		v = (per as Dictionary).get(lv, (per as Dictionary).get(str(lv), [])) if per is Dictionary else []
	var names: Array = []
	for a in (v as Array):
		names.append(str((a as Dictionary).get("name", "")) if a is Dictionary else str(a))
	names = names.filter(func(s: String): return s != "")
	return "" if names.is_empty() else "Afixos: " + ", ".join(names)

## Resumo da dificuldade (vida/dano e saque), números do Balance quando existem.
static func diff_summary(d: String) -> String:
	match d:
		"normal":
			var n: Dictionary = EncounterJournal.bal("DG60_NORMAL", {})
			var hp := "bandos ×%s, chefes ×%s" % [_num(float(n.get("pack_hp", 1.0))), _num(float(n.get("boss_hp", 1.0)))] if not n.is_empty() else "eco do nível %d" % Balance.RIFT_LEVEL
			return "Vida: %s · mecânicas base · %s" % [hp, EncounterJournal.loot_short("normal")]
		"heroic":
			var h: Dictionary = EncounterJournal.bal("DG60_HEROIC", {})
			var mult := "vida ×%s, dano ×%s sobre a Normal" % [_num(float(h.get("hp", 1.0))), _num(float(h.get("atk", 1.0)))] if not h.is_empty() else "mais forte que a Normal"
			return "%s · +1 mecânica heroica por chefe · %s" % [mult, EncounterJournal.loot_short("heroic")]
	return ""

static func _num(x: float) -> String:
	return ("%d" % int(x)) if is_equal_approx(x, roundf(x)) else ("%.1f" % x).replace(".", ",")

static func build(ui, body: VBoxContainer) -> void:
	var p: SimEntity = Sim.player
	var info: Dictionary = info_of(p)
	body.add_child(UiKit.para("Cada Fenda guarda um ato do mundo. Lá dentro os inimigos voltam como ecos do nível %d, mais fortes a cada nível. Vença o Guardião para abrir o próximo e ganhar Marcas da Fenda." % Balance.RIFT_LEVEL, 12, UiKit.MUTED))
	var err: String = str(info.get("error", ""))
	if err != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para("Fechada: " + err, 13, Color(1.0, 0.6, 0.5)))
	var run: Dictionary = info.get("run", {})
	if not run.is_empty():
		var dn := str(run.get("difficulty", ""))
		var what := ("Há uma masmorra aberta (%s)." % _diff_label(dn, int(run.get("level", 1)))) if dn != "" and dn != "mythic" else "Há uma Fenda aberta (nível %d)." % int(run.get("level", 1))
		body.add_child(UiKit.para(what, 12, UiKit.GOLD))
	for r: Dictionary in info["rifts"]:
		body.add_child(UiKit.hsep())
		body.add_child(_big_row(ui, p, r, err == "") if is_big(r) else _row(ui, p, r, err == ""))
	if msg != "":
		body.add_child(UiKit.hsep())
		body.add_child(UiKit.para(msg, 12, Color(1.0, 0.6, 0.5)))
	body.add_child(UiKit.hsep())
	var back := HBoxContainer.new()
	body.add_child(back)
	back.add_child(UiKit.button("Voltar", func(): msg = ""; ui.mode = "dialog"; ui._rebuild(), 110))
	back.add_child(UiKit.button("Diário", func(): _journal(ui, ""), 100))
	back.add_child(UiKit.button("Fechar", ui.close, 100))

## "Heroica", "Mítica 3".
static func _diff_label(d: String, lv: int) -> String:
	return "Mítica %d" % lv if d == "mythic" else str(DIFF_NAMES.get(d, d))

static func _row(ui, p: SimEntity, r: Dictionary, open_ok: bool) -> Control:
	var card := UiKit.panel(UiKit.BG_LIGHT, JADE.darkened(0.45) if open_ok else Color(0.3, 0.28, 0.35))
	var v := VBoxContainer.new()
	card.add_child(v)
	var rid: String = r["id"]
	var b: int = r["best"]
	v.add_child(UiKit.label("%s  ·  Ato %s" % [r["short"], _roman(int(r["act"]))], 15, JADE if open_ok else UiKit.MUTED))
	v.add_child(UiKit.para("Guardião: %s  ·  Maior nível aberto: %d" % [r["guardian"], b], 12))
	v.add_child(_level_box(ui, p, r, open_ok, "mythic"))
	var af := affix_line(r, level_of(rid, b))          # afixos da Mítica (M2): valem nas 5 Fendas
	if af != "":
		v.add_child(UiKit.para(af, 12, Color(1.0, 0.75, 0.45)))
	return card

## Escolha do nível (−/+), números do nível e "Entrar" (a Mítica de hoje).
static func _level_box(ui, p: SimEntity, r: Dictionary, open_ok: bool, d: String) -> Control:
	var rid: String = r["id"]
	var b: int = r["best"]
	var lv := level_of(rid, b)
	var h := HBoxContainer.new()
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
	h.add_child(_enter_button(ui, p, rid, lv, d))
	return h

static func _enter_button(ui, p: SimEntity, rid: String, lv: int, d: String) -> Button:
	var go := UiKit.button("Entrar", func(): _enter(ui, p, rid, lv, d), 110)
	var why: Variant = _call("rift_open_error", [p, rid, lv, d])
	go.disabled = str(why) != "" and why != null
	go.tooltip_text = str(why) if why != null else ""
	return go

## Linha da masmorra grande: título, Guardião, as 3 dificuldades (trava com motivo, ✔ vencida), o resumo da escolhida,
## o nível (só Mítica, com afixos), "Entrar" e "Diário".
static func _big_row(ui, p: SimEntity, r: Dictionary, open_ok: bool) -> Control:
	var card := UiKit.panel(UiKit.BG_LIGHT, JADE.darkened(0.45) if open_ok else Color(0.3, 0.28, 0.35))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	card.add_child(v)
	var rid: String = r["id"]
	var cur := diff_of(r)
	v.add_child(UiKit.label("%s  ·  Ato %s  ·  Masmorra grande" % [r["short"], _roman(int(r["act"]))], 15, JADE if open_ok else UiKit.MUTED))
	var nb := int(r.get("bosses_total", EncounterJournal.boss_rows(rid).size()))
	v.add_child(UiKit.para(("%d chefes  ·  " % nb if nb > 0 else "") + "Chefe final: %s  ·  Maior nível da Mítica: %d" % [r["guardian"], int(r["best"])], 12))
	var sel := HBoxContainer.new()
	sel.add_theme_constant_override("separation", 8)
	v.add_child(sel)
	for d: String in DIFFS:
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 1)
		sel.add_child(col)
		var why := diff_lock(r, d)
		var done := diff_done(r, d)
		var bt := UiKit.button(("✔ " if done else "") + str(DIFF_NAMES[d]), func(): diff_pick[rid] = d; ui._rebuild(), 120)
		bt.toggle_mode = true
		bt.button_pressed = d == cur
		bt.disabled = why != "" or not open_ok
		bt.tooltip_text = why
		if why != "":
			bt.modulate = Color(0.75, 0.75, 0.78, 0.8)
		col.add_child(bt)
		var sub := why if why != "" else ("vencida" if done else "aberta")
		var sl := UiKit.label(sub, 11, LOCKED if why != "" else (DONE if done else UiKit.MUTED))
		sl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		col.add_child(sl)
	if cur == "mythic":
		v.add_child(_level_box(ui, p, r, open_ok, "mythic"))
		var af := affix_line(r, level_of(rid, int(r["best"])))
		if af != "":
			v.add_child(UiKit.para(af, 12, Color(1.0, 0.75, 0.45)))
	else:
		v.add_child(UiKit.para(diff_summary(cur), 12, UiKit.MUTED))
		var h := HBoxContainer.new()
		v.add_child(h)
		h.add_child(_enter_button(ui, p, rid, 1, cur))
	var jb := UiKit.button("Diário de Encontros", func(): _journal(ui, rid), 170)
	v.add_child(jb)
	return card

static func _journal(ui, rid: String) -> void:
	if rid != "":
		EncounterJournal.sel = rid
	msg = ""
	ui.close()
	if ui.get("hud") != null:
		ui.hud.windows_script.toggle("journal")

static func _enter(ui, p: SimEntity, rid: String, lv: int, d: String = "mythic") -> void:
	var res: Variant = _call("rift_open", [p, rid, lv, d])
	var why: String = "" if res == null else str(res)
	msg = why
	if why == "":
		ui.close()
	else:
		ui._rebuild()

static func _roman(n: int) -> String:
	return ["", "I", "II", "III", "IV", "V"][n] if n >= 1 and n <= 5 else str(n)

## Bloco da Fenda no rastreador (BBCode; "" sem Fenda). `run` = Sim.rift_info(p)["run"].
## Fenda comum (sem as missões do eco ainda = ""): "Fenda · nível 3\n ✔ Solte os prisioneiros 3/3\n ...\n   Selo: ...".
## Masmorra grande: "Arena Eterna (Heroica) · Chefes 2/5 · Bandos 11/24", "Torneio: onda 2/3" com o evento correndo,
## "Atalho aberto ..." e, na Mítica, as missões de dentro como antes.
static func tracker_text(run: Dictionary) -> String:
	return _tracker(run)

## Progresso do evento correndo (DungeonEventSystem.info): "Velas 3/5", "Ferreiro 60%", "Sequência 2/3", "Nós 1/3"; Torneio
## (e info sem `text`) = "onda 2/3".
static func event_line(ev: Dictionary) -> String:
	if str(ev.get("text", "")) != "" and str(ev.get("kind", "tournament")) != "tournament":
		return str(ev["text"])
	return "onda %d/%d" % [int(ev.get("wave", 1)), int(ev.get("waves", 1))]

static func _tracker(run: Dictionary) -> String:
	if run.is_empty():
		return ""
	if bool(run.get("theme", false)):           # Masmorra Temática: "Alas: n/3 · Selo ... · Secreto: ?"
		return "[b][color=#59ffa0]%s[/color][/b]\n   %s\n" % [str(run.get("name", "")), str(run.get("tracker", ""))]
	var big := run.has("bosses") and not (run["bosses"] as Array).is_empty()
	if not big and (run.get("quests", []) as Array).is_empty():
		return ""
	var t := ""
	if big:
		t = big_header(run) + "\n"
		var ev: Dictionary = run.get("event", {}) if run.get("event") is Dictionary else {}
		if str(ev.get("state", "idle")) == "running":
			t += "   [color=#ffd966]%s: %s[/color]\n" % [str(ev.get("name", "Evento")), event_line(ev)]
		var sc := 0
		for s in run.get("shortcuts", []):
			if s is Dictionary and bool((s as Dictionary).get("open", false)):
				sc += 1
		if sc > 0:
			t += "   [color=#59ffa0]Atalho aberto%s: volta curta da entrada[/color]\n" % ("" if sc == 1 else " (%d)" % sc)
	else:
		t = "[b][color=#59ffa0]Fenda · nível %d[/color][/b]\n" % int(run.get("level", 1))
	for q: Dictionary in run.get("quests", []):
		var done := bool(q["done"])
		t += "[color=%s]%s%s[/color]  %d/%d\n" % ["#9f9" if done else "#eee", "✔ " if done else "", q["text"], int(q["have"]), int(q["count"])]
	if bool(run.get("done", false)):
		t += "   [color=#888]%s vencida: saia pelo portal.[/color]\n" % ("Masmorra" if big else "Fenda")
	elif bool(run.get("seal_open", false)):
		t += "   [color=#59ffa0]Selo aberto: derrube o %s.[/color]\n" % ("chefe final" if big else "Guardião")
	elif str(run.get("seal_hint", "")) != "":
		t += "   [color=#888]%s[/color]\n" % run["seal_hint"]
	return t

## Cabeçalho da masmorra grande (duas linhas, o rastreador é estreito): "[b]Arena Eterna (Heroica)[/b]" e, abaixo, "Chefes 2/5 · Bandos 11/24".
static func big_header(run: Dictionary) -> String:
	var mid := str(run.get("map", ""))
	var name := str(run.get("name", ""))
	if name == "":
		name = str((MapsCatalog.RIFTS.get(mid, {}) as Dictionary).get("short", "Masmorra"))
	var bosses: Array = run.get("bosses", [])
	var dead := bosses.filter(func(b): return b is Dictionary and bool((b as Dictionary).get("dead", false))).size()
	var t := "[b][color=#59ffa0]%s (%s)[/color][/b]\n   Chefes %d/%d" % [name, _diff_label(str(run.get("difficulty", "normal")), int(run.get("level", 1))), dead, bosses.size()]
	if int(run.get("packs_total", 0)) > 0:
		t += " · Bandos %d/%d" % [int(run.get("packs_dead", 0)), int(run["packs_total"])]
	return t

## Diálogo do eco na entrada (npc_ui, papel Balance.RIFT_ECHO_ROLE): as missões sorteadas e o que o selo pede.
static func echo_panel(body: VBoxContainer) -> void:
	var run: Dictionary = run_of(Sim.player)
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
