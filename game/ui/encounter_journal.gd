class_name EncounterJournal
extends RefCounted
## Diário de Encontros (janela "journal" do windows.gd, ação ui_journal, padrão U; GDD fim-de-jogo-60-masmorras-raides §8, M1).
## Esquerda: as masmorras grandes do 60 (as Fendas com bloco "dungeon"; as outras "em breve"). Direita: os chefes na ordem
## (a bifurcação = "2 e 3, em qualquer ordem"), o papel de cada um, skills e fases descritas DOS DADOS (SkillDef, MonsterDef.phases,
## MapsCatalog.rift_boss_mods: "Nova" = mecânica da masmorra, "Heroica" = só Heroica/Mítica) e a tabela de saque por dificuldade (§6).
## Só lê dados; nada muda a sim. Funções puras para os testes: boss_rows, loot_rows, dungeon_of.

const GOLD := Color(1.0, 0.85, 0.45)
const NEW_COL := Color(0.35, 1.0, 0.65)
const HEROIC_COL := Color(1.0, 0.6, 0.3)
const TAG_NAMES := {"new": "Nova", "heroic": "Heroica"}
const MECH_NAMES := {AccessSettings.Mech.DAMAGE: "dano", AccessSettings.Mech.SOAK: "dividir", AccessSettings.Mech.CONTROL: "controle",
	AccessSettings.Mech.SAFE: "lugar seguro"}
static var sel := ""             # masmorra aberta no Diário ("" = a primeira com dados)
static var loot_diff := "normal" # aba da tabela de saque
static var dev_dungeon := {}     # id -> bloco "dungeon" (testes/fotos enquanto o mapa do catálogo não tem o bloco)

## Constante do Balance pelo nome (`dflt` se ainda não existe): o Diário não quebra enquanto a sim cresce.
static func bal(name: String, dflt: Variant) -> Variant:
	var m: Dictionary = (Balance.get_script() as Script).get_script_constant_map()
	return m.get(name, dflt)

## As Fendas na ordem do catálogo (todas viram masmorra grande; só as com dados abrem no Diário).
static func dungeon_ids() -> Array:
	return MapsCatalog.RIFTS.keys() + MapsCatalog.THEME_DUNGEONS.keys()     # + Masmorras Temáticas (uma por ato)

static func is_theme(rid: String) -> bool:
	return MapsCatalog.is_theme_dg(rid)

## Quem lê o diário (o secreto fica "???" até ele achar). Testes trocam.
static var reader: SimEntity = null

static func _reader() -> SimEntity:
	return reader if reader != null else Sim.player

## Bloco "dungeon" da masmorra ({} = ainda não existe: "em breve").
static func dungeon_of(rid: String) -> Dictionary:
	if dev_dungeon.has(rid):
		return dev_dungeon[rid]
	var md: MapDef = GameData.maps.get(rid)
	return md.dungeon if md != null else {}

static func has_data(rid: String) -> bool:
	return not (dungeon_of(rid).get("bosses", []) as Array).is_empty()

## Mecânicas a mais dos chefes da masmorra (MapsCatalog.rift_boss_mods; {} sem entrada).
static func mods_of(rid: String) -> Dictionary:
	return ThemeDungeonsCatalog.BOSS_MODS.get(rid, {}) if is_theme(rid) else MapsCatalog.rift_boss_mods(rid)

static func name_of(rid: String) -> String:
	if is_theme(rid):
		return str(MapsCatalog.THEME_DUNGEONS[rid]["name"])
	return str((MapsCatalog.RIFTS.get(rid, {}) as Dictionary).get("short", rid))

## Chefes na ordem: [{id, name, order, fork, role, skills: [{id, name, tag, mech, text}], phases: [{text, tag}]}].
## `fork` = campo do JSON quando algum chefe o tem; senão 2 e 3 (o molde §3.1, a mesma regra do RiftSystem).
static func boss_rows(rid: String) -> Array:
	var dg := dungeon_of(rid)
	var list: Array = (dg.get("bosses", []) as Array).duplicate()
	list.sort_custom(func(a, b): return int(a.get("order", 0)) < int(b.get("order", 0)))
	var has_fork := list.any(func(b): return (b as Dictionary).has("fork"))
	var shortcuts: Array = dg.get("shortcuts", [])
	var mods := mods_of(rid)
	var out: Array = []
	for i in list.size():
		var b: Dictionary = list[i]
		var bid := str(b.get("id", ""))
		var md: MonsterDef = GameData.monsters.get(bid)
		var order := int(b.get("order", i + 1))
		var fork: bool = bool(b.get("fork", false)) if has_fork else order in [2, 3]
		var mod: Dictionary = mods.get(bid, {})
		if is_theme(rid):                      # Masmorra Temática: papel pela vaga; o secreto é "???" até ser achado
			var slot := str(b.get("slot", ""))
			var hidden := slot == "secret" and not ThemeDungeonSystem.secret_found(_reader(), rid)
			out.append({"id": bid, "name": "???" if hidden else (md.name if md else bid), "order": order, "fork": false, "slot": slot,
				"role": theme_role(slot), "skills": [] if hidden else _skill_rows(md, mod), "phases": [] if hidden else _phase_rows(md, mod)})
			continue
		out.append({"id": bid, "name": md.name if md else bid, "order": order, "fork": fork,
			"role": _role(order, fork, i == list.size() - 1, md, shortcuts), "skills": _skill_rows(md, mod), "phases": _phase_rows(md, mod)})
	return out

## Papel do chefe da Masmorra Temática pela vaga. Ex.: theme_role("west") = "Ala Oeste · abre o atalho · conta para o Selo".
static func theme_role(slot: String) -> String:
	var t := str(MapsCatalog.THEME_DG_SLOT_NAMES.get(slot, slot))
	if slot in MapsCatalog.THEME_DG_WINGS:
		return t + " · abre o atalho · conta para o Selo (%d de 3)" % Balance.THEME_DG_SEAL_WINGS
	if slot == "secret":
		return t + " · as 3 alas e o objeto escondido"
	return t

## Papel do chefe na corrida: "Chefe 1 · eco do nível 60 · abre o atalho 1".
static func _role(order: int, fork: bool, last: bool, _md: MonsterDef, shortcuts: Array) -> String:
	var t := "Chefe final" if last else ("Chefe %d (bifurcação)" % order if fork else "Chefe %d" % order)
	t += " · eco do nível %d" % Balance.RIFT_LEVEL
	for i in shortcuts.size():
		if int((shortcuts[i] as Dictionary).get("after_boss", 0)) == order:
			t += " · abre o atalho %d" % (i + 1)
	return t

static func _skill_rows(md: MonsterDef, mod: Dictionary) -> Array:
	var seen := {}
	var out: Array = []
	var add := func(sid: String, tag: String) -> void:
		var s: SkillDef = GameData.skills.get(sid)
		if s == null or seen.has(sid) or seen.has("@" + s.name):      # variante de fase com o mesmo nome: uma linha só
			return
		seen[sid] = true
		seen["@" + s.name] = true
		out.append({"id": sid, "name": s.name, "tag": tag, "mech": MECH_NAMES.get(BossBar.mech_of(s), "dano"), "text": skill_text(s)})
	if md != null:
		for sid in md.skill_ids:
			add.call(str(sid), "")
		for ph in md.phases:
			for sid in (ph as Dictionary).get("skills", []):
				add.call(str(sid), "heroic" if bool((ph as Dictionary).get("heroic", false)) else "")
	for sid in mod.get("add_skills", []):
		add.call(str(sid), "new")
	for sid in mod.get("heroic_skills", []):
		add.call(str(sid), "heroic")
	return out

## O que a skill faz, montado dos dados: descrição + forma (alvo/área/preparo, as contas da SkillSheet) + efeitos de chefe.
static func skill_text(s: SkillDef) -> String:
	var parts: Array = []
	if s.description != "":
		parts.append(s.description)
	var area := SkillSheet._area(s)
	if area != "":
		parts.append(area)
	if s.startup >= 0.25:
		parts.append("preparo de " + SkillSheet._secs(s.startup))
	var fx := s.effects
	if fx.get("barrage") is Dictionary:
		var br: Dictionary = fx["barrage"]
		parts.append("%d círculos avisados caem depois de %s" % [int(br.get("count", 1)), SkillSheet._secs(float(br.get("delay", 1.0)))])
	var mk: Variant = fx.get("mark")
	if mk is Dictionary:
		var mode := str((mk as Dictionary).get("mode", ""))
		parts.append("marca: juntem-se para dividir o golpe" if mode == "soak" else ("marca: afastem-se uns dos outros" if mode == "spread" else "marca"))
	if fx.has("islands"):
		parts.append("só as ilhas ficam seguras")
	if fx.has("hunt"):
		parts.append("caça quem fica longe do grupo")
	if fx.has("duel"):
		parts.append("anel de duelo: quem entra sangra")
	if fx.has("pull"):
		parts.append("puxa a vítima")
	if fx.has("boss_summon") or fx.has("summon"):
		parts.append("chama lacaios")
	if fx.has("channel"):
		parts.append("canaliza: interrompa!")
	if fx.has("stun"):
		parts.append("atordoa")
	if fx.has("root"):
		parts.append("prende")
	if fx.has("slow"):
		parts.append("deixa lento")
	if fx.has("dot"):
		parts.append("dano no tempo")
	if fx.has("zone"):
		parts.append("deixa chão que fere")
	if parts.is_empty():
		parts.append("golpe " + str(SkillSheet.TARGETS.get(s.target, "")))
	return ", ".join(parts)

## Fases (do catálogo + add_phases da masmorra + heroic_phases): "Aos 50% da vida: chama 2× Bruto Moldado; protegido 60% enquanto um vive".
static func _phase_rows(md: MonsterDef, mod: Dictionary) -> Array:
	var out: Array = []
	if md != null:
		for ph in md.phases:
			out.append({"text": phase_text(ph), "tag": "heroic" if bool((ph as Dictionary).get("heroic", false)) else ""})
	for ph in mod.get("add_phases", []):
		out.append({"text": phase_text(ph), "tag": "new"})
	for ph in mod.get("heroic_phases", []):
		out.append({"text": phase_text(ph), "tag": "heroic"})
	if md != null and md.berserk_after > 0.0:
		out.append({"text": "Depois de %s de luta: enlouquece (dano muito maior)" % SkillSheet._secs(md.berserk_after), "tag": ""})
	return out

static func phase_text(ph: Dictionary) -> String:
	var parts: Array = []
	var sk: Array = []
	for sid in ph.get("skills", []):
		var s: SkillDef = GameData.skills.get(str(sid))
		if s:
			sk.append(s.name)
	if not sk.is_empty():
		parts.append("ganha " + ", ".join(sk))
	if ph.get("summon") is Dictionary:
		var sm: Dictionary = ph["summon"]
		var m: MonsterDef = GameData.monsters.get(str(sm.get("id", "")))
		parts.append("chama %d× %s" % [int(sm.get("count", 1)), m.name if m else "lacaio"])
	if float(ph.get("ward", 0.0)) > 0.0:
		parts.append("protegido (−%d%% de dano) enquanto um lacaio vive" % roundi(float(ph["ward"]) * 100.0))
	if ph.get("enrage", false):
		parts.append("enfurece")
	var drop: Array = ph.get("drop", []) if ph.get("drop") is Array else []
	if not drop.is_empty():
		parts.append("para de usar %d skill%s" % [drop.size(), "" if drop.size() == 1 else "s"])
	if parts.is_empty():
		parts.append("muda de fase")
	return "Aos %d%% da vida: %s" % [roundi(float(ph.get("hp", 0.0)) * 100.0), "; ".join(parts)]

## Texto da bifurcação: "2 e 3, em qualquer ordem" ("" sem bifurcação).
static func fork_text(rows: Array) -> String:
	var ords: Array = rows.filter(func(r): return bool(r["fork"])).map(func(r): return int(r["order"]))
	if ords.size() < 2:
		return ""
	return "%s e %d, em qualquer ordem" % [", ".join(ords.slice(0, ords.size() - 1).map(func(o): return str(o))), int(ords[-1])]

## Linhas [rótulo, texto] da tabela de saque da dificuldade (§6; números do Balance).
static func loot_rows(d: String) -> Array:
	var plus: Dictionary = bal("DG60_LOOT_PLUS", {"normal": [0, 1], "heroic": [3, 3]})
	var drop: Dictionary = bal("DG60_BOSS_DROP", {})
	match d:
		"normal", "heroic":
			var pr: Array = plus.get(d, [0, 0])
			var pt := "+%d" % int(pr[0]) if int(pr[0]) == int(pr[-1]) else "+%d/+%d" % [int(pr[0]), int(pr[-1])]
			var out: Array = [["Lendário 60 da sua build", pt]]
			if drop.has(d):
				out.append(["Chance por chefe", "%d%%; o chefe final sempre solta" % roundi(float(drop[d]) * 100.0)])
			if d == "heroic":
				out.append(["Ancestral da sua build", "%s%% no chefe final" % RiftUi._num(float(bal("DG60_HEROIC_ANCESTRAL_PCT", Balance.RIFT_ANCESTRAL_DROP_PCT)))])
			return out
		"mythic":
			return [["Marcas da Fenda", "%d + %d por nível (+%d por missão de dentro)" % [Balance.RIFT_COINS_BASE, Balance.RIFT_COINS_PER_LEVEL, Balance.RIFT_QUEST_COINS]],
				["Lendário 60 da sua build", "sempre, do nível 1 ao %d" % Balance.RIFT_ACT5_DROP_UNTIL],
				["Ancestral da sua build", "%s%% a partir do nível %d" % [RiftUi._num(Balance.RIFT_ANCESTRAL_DROP_PCT), Balance.RIFT_ANCESTRAL_DROP_FROM]]]
	return []

## Uma linha de saque para a Pedra: "Saque: lendário 60 +0/+1".
static func loot_short(d: String) -> String:
	var r := loot_rows(d)
	return "Saque: lendário 60 %s" % str(r[0][1]) if not r.is_empty() else ""

static func build(_win, body: VBoxContainer) -> void:
	var ids := dungeon_ids()
	if sel == "" or not ids.has(sel):
		sel = ""
		for rid in ids:
			if has_data(str(rid)):
				sel = str(rid)
				break
		if sel == "" and not ids.is_empty():
			sel = str(ids[0])
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	body.add_child(h)
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(190, 0)
	h.add_child(left)
	left.add_child(UiKit.label("Masmorras do 60", 14, GOLD))
	for rid in ids:
		var r := str(rid)
		var ok := has_data(r)
		var bt := UiKit.button(name_of(r) + ("" if ok else "  (em breve)"), func(): sel = r; _win._rebuild("journal"), 186)
		bt.toggle_mode = true
		bt.button_pressed = r == sel
		if not ok:
			bt.modulate = Color(0.7, 0.7, 0.72, 0.85)
		bt.alignment = HORIZONTAL_ALIGNMENT_LEFT
		left.add_child(bt)
	h.add_child(VSeparator.new())
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 6)
	h.add_child(right)
	_detail(_win, right, sel)

static func _detail(win, v: VBoxContainer, rid: String) -> void:
	var r: Dictionary = MapsCatalog.RIFTS.get(rid, {})
	v.add_child(UiKit.label(name_of(rid), 17, GOLD))
	if not has_data(rid):
		v.add_child(UiKit.para("Em breve: esta masmorra ainda não foi aberta.", 13, UiKit.MUTED))
		return
	var dg := dungeon_of(rid)
	var rows := boss_rows(rid)
	if is_theme(rid):
		v.add_child(UiKit.para("Ato %s · %s · %d chefes · Normal e Heroica do 60" % [RiftUi._roman(int(MapsCatalog.THEME_DUNGEONS[rid]["act"])),
			ThemeDungeonSystem.recommended(rid), rows.size()], 12, UiKit.MUTED))
		for b: Dictionary in rows:
			v.add_child(_boss_card(b))
		return
	v.add_child(UiKit.para("Ato %s · eco do nível %d · %d chefes · %d bandos" % [RiftUi._roman(int(r.get("act", 0))), Balance.RIFT_LEVEL,
		rows.size(), (dg.get("packs", []) as Array).size()], 12, UiKit.MUTED))
	var fork_said := false
	for b: Dictionary in rows:
		if bool(b["fork"]) and not fork_said:
			fork_said = true
			v.add_child(UiKit.label("Chefes " + fork_text(rows), 12, UiKit.GOLD))
		v.add_child(_boss_card(b))
	v.add_child(UiKit.hsep())
	v.add_child(UiKit.label("Saque", 15, GOLD))
	var tabs := HBoxContainer.new()
	v.add_child(tabs)
	for d: String in RiftUi.DIFFS:
		var bt := UiKit.button(str(RiftUi.DIFF_NAMES[d]), func(): loot_diff = d; win._rebuild("journal"), 110)
		bt.toggle_mode = true
		bt.button_pressed = d == loot_diff
		tabs.add_child(bt)
	for row: Array in loot_rows(loot_diff):
		var l := HBoxContainer.new()
		v.add_child(l)
		var k := UiKit.label(str(row[0]), 12, UiKit.MUTED)
		k.custom_minimum_size = Vector2(190, 0)
		l.add_child(k)
		l.add_child(UiKit.label(str(row[1]), 12))

static func _boss_card(b: Dictionary) -> Control:
	var card := UiKit.panel(UiKit.BG_LIGHT, Color(0.55, 0.42, 0.25))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	card.add_child(v)
	v.add_child(UiKit.label("%d. %s" % [int(b["order"]), b["name"]], 15, GOLD))
	v.add_child(UiKit.para(str(b["role"]), 11, UiKit.MUTED))
	for s: Dictionary in b["skills"]:
		v.add_child(_tagged("• %s (%s)%s" % [s["name"], s["mech"], (": " + str(s["text"])) if str(s["text"]) != "" else ""], str(s["tag"])))
	for ph: Dictionary in b["phases"]:
		v.add_child(_tagged("◆ " + str(ph["text"]), str(ph["tag"])))
	return card

## Linha com a etiqueta "Nova"/"Heroica" na frente (cor própria).
static func _tagged(text: String, tag: String) -> Control:
	var h := HBoxContainer.new()
	var t := UiKit.label("[%s]" % TAG_NAMES.get(tag, tag) if tag != "" else "", 11, NEW_COL if tag == "new" else HEROIC_COL)
	t.custom_minimum_size = Vector2(62, 0)            # coluna da etiqueta em toda linha: os marcadores ficam alinhados
	t.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(t)
	var p := UiKit.para(text, 12)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(p)
	return h
