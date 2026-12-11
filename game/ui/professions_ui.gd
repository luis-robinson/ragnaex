class_name ProfessionsUi
extends RefCounted
## Aba "Profissões" da janela C (design/gdd/profissoes.md §3.6): nível e XP de cada profissão (ProfessionSystem.info),
## vara em uso, comida ativa e peixes-lenda. Só lê a sim.

static func build(_win: Control, p: SimEntity, side: VBoxContainer) -> void:
	for row in ProfessionSystem.info(p):
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		var name := UiKit.label("%s  Nv %d" % [row["name"], int(row["level"])], 13)
		name.custom_minimum_size.x = 140
		line.add_child(name)
		var b := UiKit.bar(Color(0.45, 0.75, 0.55), 12)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.max_value = maxf(1.0, float(row["need"]))
		b.value = float(row["need"]) if bool(row["max"]) else float(row["xp"])
		b.tooltip_text = "Máximo" if bool(row["max"]) else "%d / %d XP" % [int(row["xp"]), int(row["need"])]
		line.add_child(b)
		side.add_child(line)
	var ti := FishingSystem.rod_tier(p)
	side.add_child(UiKit.para("Vara: %s" % (str(Balance.FISH_RODS[ti][1]) if ti >= 0 else "nenhuma (o mercador vende)"), 12, UiKit.MUTED))
	var food := CookingSystem.active_food(p)
	if not food.is_empty():
		side.add_child(UiKit.para("Comida ativa: %d min restantes" % ceili(float(food.get("remaining", 0.0)) / 60.0), 12))
	var f = p.professions.get("fishing")
	var legends: Array = f.get("legends", []) if f is Dictionary else []
	for act in FishingCatalog.ACTS:
		var got: bool = act in legends
		side.add_child(UiKit.para("%s %s (%s)" % ["✔" if got else "·", FishingCatalog.FISH[act]["l"][0],
			FishingCatalog.WATER_NAMES[FishingCatalog.LEGEND_WATER[act]]], 12, UiKit.TEXT if got else UiKit.MUTED))
	side.add_child(UiKit.para("Pesca: F perto da água com uma vara; aperte F de novo no \"Fisgou!\". Cozinhar: Alquimista.", 11, UiKit.MUTED))
