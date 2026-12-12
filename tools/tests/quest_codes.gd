extends Node
## Dá código às missões que ainda não têm (QuestCodes.CODES) e reescreve data/catalog/quest_codes.gd.
## Só acrescenta: código existente nunca muda. Ato = seção do catálogo (Ato II/III/V, resto = Ato I); introdução e caçadas geradas pela faixa de nível.
## Ordem = ordem do catálogo (GameData.quests). Uso: --headless --path . tools/tests/quest_codes.tscn [-- --dry]
const PATH := "res://data/catalog/quest_codes.gd"

func _ready() -> void:
	var act_of := {}
	for q in QuestsCatalog.act2() + QuestsCatalog.act2_steppe() + QuestsCatalog.act2_kharzun() + QuestsCatalog.ascensions() + QuestsCatalog.trials45():
		act_of[q.id] = 2
	for q in QuestsCatalog.act3_lumeria():
		act_of[q.id] = 3
	for q in QuestsCatalog.act5_tribute():      # Ato V (GDD ato5 §5): Q5-01.. na ordem do catálogo, principais primeiro
		act_of[q.id] = 5
	var codes: Dictionary = QuestCodes.CODES.duplicate()
	var next := {}                       # "1" / "1R" -> maior número já usado
	for qid in codes:
		var c: String = codes[qid]
		var key := c.substr(1, c.find("-") - 1) + ("R" if c.contains("-R") else "")
		next[key] = maxi(int(next.get(key, 0)), int(c.get_slice("-", 1).trim_prefix("R")))
	var added := 0
	for qid in GameData.quests:
		if codes.has(qid):
			continue
		var q: QuestDef = GameData.quests[qid]
		var act: int = act_of.get(qid, 0)
		if act == 0:                     # resto do catálogo = Ato I; introdução, caçadas geradas e nível 50+ vão pela faixa de nível
			var by_level: bool = QuestsCatalog.is_intro(qid) or qid.begins_with("h_") or qid.begins_with("tdg_") or q.level_req >= 50   # Masmorras Temáticas: ato pela faixa
			act = QuestCodes.act_of_level(q.level_req) if by_level else 1
		var key := str(act) + ("R" if q.repeatable else "")
		var n: int = int(next.get(key, 0)) + 1
		next[key] = n
		codes[qid] = "Q%d-%s%02d" % [act, "R" if q.repeatable else "", n]
		added += 1
	print("QUEST_CODES novos=%d total=%d %s" % [added, codes.size(), str(next)])
	if added > 0 and not DevArgs.has("--dry"):
		_write(codes)
	get_tree().quit()

func _write(codes: Dictionary) -> void:
	var src := FileAccess.get_file_as_string(PATH)
	var head := src.substr(0, src.find("const CODES := {"))
	var lines: Array[String] = []
	for qid in codes:
		lines.append('\t"%s": "%s",' % [qid, codes[qid]])
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	f.store_string(head + "const CODES := {\n" + "\n".join(lines) + "\n}\n")
	f.close()
	print("QUEST_CODES gravado ", PATH)
