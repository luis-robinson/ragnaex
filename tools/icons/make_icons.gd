extends Node2D
## Gera os ícones de skill e de classe (assets/icons/skill_<id>.png, class_<id>.png), 128 px.
## A arte dos itens vem de tools/icons/item_icons.tscn (art_<id>.png).
##   godot --path . tools/icons/make_icons.tscn [-- --sheet=<png> --only=<classe>]
## Símbolo = SKILL_GLYPH (o que a skill é; um por skill, sem repetir dentro da classe); fundo = tema (SkillDef.vfx); marca = o que os dados dizem:
## buff (seta), avanço (riscos), área (anel no chão), cone (arcos), em volta de si (anel), dano no tempo (gotas).
## Skill nova sem entrada em SKILL_GLYPH: o script avisa e usa o símbolo do tipo de skill.

const SIZE := 512               # desenha grande e reduz: bordas limpas em 128 px
const OUT := 128
const INK := Color(0.08, 0.06, 0.1)

## tema: [fundo em cima, fundo embaixo, símbolo, sombra do símbolo, detalhe]
const THEMES := {
	"fire": [Color(0.86, 0.3, 0.1), Color(0.35, 0.05, 0.05), Color(1.0, 0.8, 0.3), Color(0.95, 0.42, 0.12), Color(1.0, 0.92, 0.6)],
	"ice": [Color(0.3, 0.62, 0.9), Color(0.08, 0.16, 0.42), Color(0.86, 0.96, 1.0), Color(0.5, 0.76, 0.96), Color(1, 1, 1)],
	"lightning": [Color(0.42, 0.28, 0.86), Color(0.1, 0.07, 0.34), Color(1.0, 0.95, 0.5), Color(0.96, 0.72, 0.2), Color(0.8, 0.85, 1.0)],
	"wind": [Color(0.36, 0.72, 0.68), Color(0.07, 0.26, 0.3), Color(0.9, 1.0, 0.95), Color(0.56, 0.84, 0.78), Color(1, 1, 1)],
	"bone": [Color(0.5, 0.46, 0.4), Color(0.14, 0.12, 0.13), Color(0.95, 0.92, 0.8), Color(0.72, 0.68, 0.56), Color(0.4, 0.95, 0.7)],
	"poison": [Color(0.4, 0.62, 0.16), Color(0.1, 0.2, 0.08), Color(0.8, 1.0, 0.34), Color(0.46, 0.76, 0.2), Color(0.86, 0.5, 1.0)],
	"shadow": [Color(0.34, 0.2, 0.56), Color(0.06, 0.04, 0.14), Color(0.8, 0.66, 1.0), Color(0.52, 0.36, 0.84), Color(0.4, 0.95, 0.8)],
	"blood": [Color(0.74, 0.1, 0.13), Color(0.2, 0.02, 0.05), Color(0.98, 0.84, 0.76), Color(0.9, 0.3, 0.26), Color(1.0, 0.4, 0.34)],
	"earth": [Color(0.6, 0.42, 0.22), Color(0.2, 0.12, 0.07), Color(0.96, 0.82, 0.56), Color(0.74, 0.54, 0.3), Color(1.0, 0.9, 0.7)],
	"lunar": [Color(0.24, 0.3, 0.68), Color(0.05, 0.06, 0.22), Color(0.94, 0.94, 1.0), Color(0.66, 0.7, 0.96), Color(1.0, 0.9, 0.6)],
	"holy": [Color(0.96, 0.74, 0.28), Color(0.5, 0.26, 0.08), Color(1.0, 0.98, 0.84), Color(1.0, 0.82, 0.4), Color(1, 1, 1)],
	"nature": [Color(0.3, 0.64, 0.3), Color(0.06, 0.22, 0.12), Color(0.8, 1.0, 0.6), Color(0.42, 0.78, 0.36), Color(1.0, 0.95, 0.6)],
	"heal": [Color(0.36, 0.84, 0.56), Color(0.06, 0.3, 0.24), Color(1.0, 1.0, 0.92), Color(0.62, 0.95, 0.72), Color(1, 1, 1)],
	"summon": [Color(0.2, 0.44, 0.4), Color(0.04, 0.1, 0.12), Color(0.76, 1.0, 0.86), Color(0.42, 0.8, 0.66), Color(0.8, 0.5, 1.0)],
	"physical": [Color(0.5, 0.54, 0.62), Color(0.14, 0.15, 0.2), Color(0.95, 0.96, 1.0), Color(0.66, 0.7, 0.8), Color(1.0, 0.85, 0.45)],
}
## skill -> símbolo principal (um por skill; dentro da classe nenhum símbolo se repete: _check_icon_glyphs_unique)
const SKILL_GLYPH := {
	# Paladino
	"pal_twin_slash": "arc_slash", "pal_blessed_armor": "armor", "pal_ult_dawn_bastion": "banner", "pal_blade_dance": "blade_ring",
	"pal_crusader_strike": "crescents", "pal_consecrate": "cross", "pal_valor": "crown", "pal_purge": "drop", "pal_avenging_wrath": "fist",
	"pal_zeal": "flame", "pal_flurry": "gavel", "pal_wrath_hammer": "hammer", "pal_blessed_hammers": "hammer_orbit",
	"pal_righteous_hammer": "hammer_quake", "pal_ult_hammer_sky": "hammer_sky", "pal_justice_hammer": "hammer_throw", "pal_lay_hands": "hand",
	"pal_trample": "horse", "pal_holy_wave": "light_wave", "pal_dawn_pillar": "pillar", "pal_divine_shield": "shield", "pal_shield_bash": "shield_bash",
	"pal_shield_throw": "shield_bounce", "pal_aegis_slam": "shield_quake", "pal_taunt": "shout", "pal_hallowed_ground": "sigil",
	"pal_judgement_blade": "sky_sword", "pal_mounted_charge": "spear", "pal_retribution": "sun", "pal_sun_strike": "sunrise",
	"pal_ult_dawn_judgement": "sunrise_sword", "pal_holy_strike": "sword", "pal_lunge": "sword_thrust", "pal_brand": "target",
	"pal_bastion_aura": "tower", "pal_shield_wall": "tower_shield", "pal_arcane_mode": "wing",
	# Berserker
	"ber_sunder": "armor", "ber_cleave": "axe", "ber_execute": "axe_impact", "ber_leap": "axe_leap", "ber_axe_storm": "axe_ring",
	"ber_throw_axe": "axe_throw", "ber_bladestorm": "blade_ring", "ber_steel_whirl": "blood_whirl", "ber_glad_storm": "bolt", "ber_glad_rush": "boot",
	"ber_rend": "claw", "ber_tiger_pounce": "claw_paw", "ber_butcher": "cleaver", "ber_crimson_flurry": "crescents", "ber_fury": "drop",
	"ber_twin_fang": "fangs", "ber_glad_finale": "finale", "ber_earthsplitter": "fissure", "ber_final_fist": "fist", "ber_earth_slash": "fist_quake",
	"ber_hundred_fists": "fist_ring", "ber_fist_flurry": "fist_rush", "ber_glad_fire": "flame", "ber_ult_blood_feast": "goblet",
	"ber_overhead": "hammer", "ber_chakra": "hand", "ber_decapitate": "headsman_block", "ber_bloodlust": "heart", "ber_headsman_roar": "hood_roar",
	"ber_arena_shout": "horn", "ber_ult_seven_winds": "seven_winds", "ber_gladiator": "shield", "ber_warcry": "shout", "ber_hack": "slash_marks",
	"ber_glad_frost": "snowflake", "ber_whirlwind": "spin_axe", "ber_shockwave": "sun", "ber_blade_rush": "sword", "ber_titan_grip": "titan_grip",
	"ber_titan_cyclone": "tornado", "ber_ult_headsman_verdict": "verdict", "ber_counter_stance": "wing",
	# Bispo
	"bis_choir_return": "ankh", "bis_ward": "armor", "bis_faith_banner": "banner", "bis_choir_angel": "bird", "bis_wrath": "bolt",
	"bis_choir_wings": "boot", "bis_prayer": "candle", "bis_chain_of_faith": "chain", "bis_blessing": "cross", "bis_choir_barrier": "crystal",
	"bis_ult_grace_dome": "dome", "bis_purify": "drop", "bis_zealot": "flame", "bis_sanctuary": "fountain", "bis_exorcism": "ghost",
	"bis_divine_hammer": "hammer", "bis_ult_faith_avatar": "hammer_quake", "bis_hammer": "hammer_sky", "bis_mend": "hand", "bis_heal": "heart",
	"bis_renew": "leaf", "bis_smite": "light_wave", "bis_holy_blow": "mace", "bis_faith_leap": "mace_leap", "bis_holy_quake": "mace_quake",
	"bis_battle_hymn": "note", "bis_light": "orb", "bis_judgement": "pillar", "bis_martyr": "shield", "bis_shield_smite": "shield_bash",
	"bis_guardian_light": "shield_heart", "bis_condemn": "sigil", "bis_miracle": "star", "bis_holy_nova": "sun", "bis_ult_judgement_sun": "sunrise",
	"bis_crusade": "sword", "bis_choir_aegis": "tower_shield", "bis_angel": "wing",
	# Druida
	"dru_oak_skin": "acorn", "dru_alpha_form": "alpha", "dru_bark": "armor", "dru_bear_form": "bear", "dru_ult_primal_colossus": "bear_roar",
	"dru_bird_form": "bird", "dru_stampede": "boar", "dru_bird_bolt": "bolt", "dru_maim": "bone", "dru_swarm": "bug", "dru_savage": "claw",
	"dru_pounce": "claw_paw", "dru_storm": "cloud", "dru_rampage": "crescents", "dru_lacerate": "drop", "dru_ent_form": "ent", "dru_prowl": "eye",
	"dru_frenzy": "fangs", "dru_earth_slam": "fissure", "dru_ult_elder_heart": "heart_tree", "dru_bellow": "horn", "dru_regrowth": "leaf",
	"dru_moonfire": "moon", "dru_ult_blood_moon": "moon_claws", "dru_mountain": "mountain", "dru_maul": "paw", "dru_spirit_wolves": "paw_trail",
	"dru_entangle": "roots", "dru_ent_grove": "shield", "dru_alpha_howl": "shout", "dru_claw": "slash_marks", "dru_wild_growth": "sprout",
	"dru_starfall": "star", "dru_grove": "sun", "dru_thorns": "thorn", "dru_cyclone": "tornado", "dru_treant": "tree", "dru_ent_roots": "vine",
	"dru_bird_flock": "wing", "dru_wolf_form": "wolf", "dru_alpha_pack": "wolf_pair",
	# Ranger
	"ran_power_shot": "arrow", "ran_multishot": "arrow_fan", "ran_piercing": "arrow_pierce", "ran_rain": "arrow_rain", "ran_volley": "arrow_volley",
	"ran_falcon": "bird", "ran_mine": "bomb", "ran_explosive": "bomb_arrow", "ran_dragon_jump": "boot", "ran_snipe": "bullet", "ran_anchor": "chain",
	"ran_sic": "claw", "ran_ult_end_shot": "crosshair", "ran_dive": "dive_bird", "ran_predator": "drop", "ran_deadeye": "eye",
	"ran_sky_eyes": "eye_wing", "ran_blood_instinct": "fangs", "ran_frost_arrow": "frost_arrow", "ran_field_dressing": "heart",
	"ran_javelin": "javelin", "ran_barrage": "meteor", "ran_net": "net", "ran_companion": "paw", "ran_ult_wild_bond": "paw_heart",
	"ran_pack": "paw_trail", "ran_scatter": "pistol", "ran_shout_flame": "shout_flame", "ran_shout_frost": "shout_frost",
	"ran_shout_thunder": "shout_thunder", "ran_headshot": "skull", "ran_frost_trap": "snowflake", "ran_impale": "spear",
	"ran_ult_endless_lance": "spear_flurry", "ran_spear_leap": "spear_leap", "ran_double_thrust": "spear_pair", "ran_mark": "target",
	"ran_spear_sweep": "tornado", "ran_trap": "trap", "ran_snare_toss": "trap_throw", "ran_turret": "turret", "ran_disengage": "wing",
	# Assassino
	"ass_guard": "armor", "ass_venom_dart": "arrow", "ass_dance": "blade_ring", "ass_crimson": "blood_blade", "ass_paralyze": "bolt",
	"ass_expose": "broken_shield", "ass_eviscerate": "claw", "ass_smoke": "cloud", "ass_thousand": "crescents", "ass_master": "crossed_swords",
	"ass_between_eyes": "crosshair", "ass_backstab": "dagger", "ass_fan": "dagger_burst", "ass_twin_strike": "dagger_pair",
	"ass_quick_stab": "dagger_thrust", "ass_dice": "dice", "ass_virulence": "drop", "ass_vanish": "eye", "ass_black_flag": "flag",
	"ass_twin_shadow": "ghost", "ass_grapple": "hook", "ass_hand_cannon": "meteor", "ass_ult_grand_duel": "parry", "ass_pistol_shot": "pistol",
	"ass_broadside": "pistol_pair", "ass_plague_blade": "poison_dagger", "ass_shadowstep": "portal", "ass_thrust": "rapier_thrust",
	"ass_ricochet_shot": "ricochet", "ass_slash_shot": "sabre_pistol", "ass_execute": "shadow_dagger", "ass_ult_fleet_call": "ship",
	"ass_execution": "skull", "ass_toxic_cloud": "skull_cloud", "ass_blade_flurry": "slash_marks", "ass_poison": "snake", "ass_cross_slash": "sword",
	"ass_lunge": "sword_thrust", "ass_focus": "target", "ass_caltrops": "thorn", "ass_steel_whirl": "tornado", "ass_ult_royal_toxin": "toxin_crown",
	"ass_reflexes": "wing",
	# Elementalista
	"ele_ember_seed": "acorn", "ele_frost_armor": "armor", "ele_phoenix": "bird", "ele_lightning": "bolt", "ele_combustion": "bomb",
	"ele_bolt_step": "boot", "ele_chain": "chain", "ele_thunder": "cloud", "ele_storm_lord": "cloud_bolt", "ele_glacier": "crystal",
	"ele_ult_eternal_winter": "crystal_ring", "ele_frost_flare": "fire_ice", "ele_summon_fire": "fire_spirit", "ele_fire_wall": "fire_wall",
	"ele_fireball": "fireball", "ele_inferno": "flame", "ele_hailstorm": "hail", "ele_asc_command": "hand", "ele_absolute_zero": "ice_cube",
	"ele_summon_ice": "ice_spirit", "ele_flame_wave": "light_wave", "ele_meteor": "meteor", "ele_ult_meteor_rain": "meteor_shower",
	"ele_blink": "portal", "ele_prism": "prism", "ele_shatter": "shatter", "ele_blizzard": "snow_cloud", "ele_frost_nova": "snowflake",
	"ele_ice_lance": "spear", "ele_spark": "star", "ele_static": "static", "ele_overload": "storm_core", "ele_ult_storm_eye": "storm_eye",
	"ele_summon_storm": "storm_spirit", "ele_asc_fusion": "sun", "ele_firestorm": "tornado",
	# Necromante
	"nec_bone_armor": "armor", "nec_void_beam": "bolt", "nec_bone_wall": "bone", "nec_corpse_explosion": "bone_burst", "nec_grave_grasp": "bone_hand",
	"nec_dark_pact": "book", "nec_curse_weakness": "broken_sword", "nec_rot": "bubbles", "nec_swarm": "bug", "nec_asc_pact": "candle",
	"nec_curse": "chain", "nec_asc_miasma": "cloud", "nec_asc_grave_mark": "cross", "nec_demon_form": "demon", "nec_plague": "drop",
	"nec_mind_flay": "eye", "nec_phantom": "ghost", "nec_soul_rend": "ghost_rend", "nec_dark_offering": "goblet", "nec_grim": "grim",
	"nec_drain_soul": "hand", "nec_drain": "heart", "nec_asc_lich_form": "lich", "nec_decay": "light_wave", "nec_ult_void_eclipse": "moon",
	"nec_bone_hound": "paw", "nec_reap": "scythe", "nec_ult_soul_reaping": "scythe_spin", "nec_raise": "skull", "nec_pandemic": "skull_cloud",
	"nec_ult_tide_of_dead": "skull_wave", "nec_lich": "snowflake", "nec_harvest": "soul_burst", "nec_bone_spear": "spear", "nec_skeleton_king": "sword",
	"nec_curse_doom": "target", "nec_curse_agony": "thorn", "nec_army": "tombstone", "nec_death_spin": "tornado",
}
const TWIN := ["ass_twin_shadow", "ran_twin_cut"]
## três golpes em sequência (efeito "strikes"): três lâminas em escada
## duas estocadas paralelas no mesmo alvo (Golpe Gêmeo): lâminas lado a lado apontando juntas, rastro de bote atrás
const PAIR := []
## um X grande de duas lâminas, mais aberto e maior que o TWIN, com o risco do corte cruzando (Corte Cruzado)
const BIG_X := ["ass_cross_slash"]
const TRIO := []
const ORBIT := []          # 3 símbolos girando em volta do centro (Martelos Abençoados)
const RAIN := ["dru_starfall"]
const FAN := []
const WALL := ["nec_bone_wall", "pal_shield_wall", "nec_army"]
const FALLBACK := ["sword", "star", "heart", "sun", "skull", "boot"]    # por SkillDef.Kind

## estados na barra de buffs/debuffs do HUD (status_<chave>.png): [tema, símbolo]
const STATUS_ICONS := {"burn": ["fire", "flame"], "poison": ["poison", "drop"], "slow": ["ice", "snowflake"], "root": ["nature", "thorn"],
	"stun": ["lightning", "star"], "curse": ["shadow", "skull"], "wither": ["bone", "bone"], "shield": ["holy", "shield"],
	"juramento": ["holy", "cross"], "buff": ["heal", "sun"],
	"muralha_de_pe": ["holy", "armor"], "posto_de_pe": ["nature", "bow"],
	"devorar": ["poison", "bug"],
	# Ato V (O Tributo, WP12, §10.5): Fervor do Tributo (a gota do deus em brasa), Enfurecido, marca da Caçada, Correntes do Arauto
	"tribute_fervor": ["fire", "drop"], "votive_frenzy": ["shadow", "shout"], "hunt_mark": ["blood", "paw"], "herald_chain": ["shadow", "chain"]}      # Ato IV: a biomassa come você (CreepSystem, debuff kind "devorar")      # moral do cerco por lugar (SiegeSystem.morale_buff)
## ações fixas da barra (action_<chave>.png): montaria (H) e volta à cidade (G). [tema, símbolo]
## montaria que não é o cavalo: action_mount_<Balance.MOUNT_KINDS> (ActionBar.mount_icon)
## Serviço de NPC (ícone sobre a cabeça e no minimapa, NpcServices): papel -> [tema, símbolo]; arquivo service_<papel>.png
const SERVICE_ICONS := {"merchant": ["holy", "coin"], "smith": ["fire", "anvil"], "alchemy": ["poison", "flask"], "storage": ["earth", "chest"],
	"trainer": ["lunar", "book"], "relic": ["shadow", "gem"], "crystal": ["ice", "crystal"], "board": ["physical", "scroll"], "mount": ["earth", "horse"],
	"hunt": ["blood", "flag"],     # Intendente das Caçadas (mvp-premios.md §3.6)
	"auction": ["holy", "gavel"],  # Leiloeiro (casa-de-leiloes.md §3.1)
	"rift": ["nature", "portal"],  # Pedra das Fendas (fim-de-jogo-60 §2, D8)
	"rift_vendor": ["nature", "gem"],
	"lapidary": ["ice", "chisel_gem"],
	"pvp": ["blood", "crossed_swords"]}  # Lapidário (profissoes.md §3.3)  # Mestre das Fendas (fim-de-jogo-60 §4, E5)  # Pedra das Fendas (fim-de-jogo-60 §2, D8)
const ACTION_ICONS := {"mount": ["earth", "horse"], "mount_dire_wolf": ["earth", "wolf"], "recall": ["lunar", "portal"], "dash": ["wind", "dash"],
	# montarias dos Chefes de Mundo (mvp-premios.md §3.4; ActionBar.mount_icon)
	"mount_war_boar": ["earth", "boar"], "mount_forest_elk": ["nature", "elk"], "mount_ruins_lizard": ["earth", "lizard"], "mount_frost_wyrmling": ["ice", "lizard"],
	"mount_armored_rhino": ["earth", "rhino"], "mount_iron_wolf": ["earth", "iron_wolf"], "mount_porcelain_stag": ["lunar", "stag"],
	"mount_bronze_steed": ["fire", "steed"],     # Ato V: Corcel de Bronze (raide do Trono Rubro)
	"mount_mirror_stag": ["shadow", "stag"],     # Ato III: Cervo de Espelhos (raide do Coração do Jardim)
	"mount_black_mirror_stag": ["physical", "stag"],     # R1 Heroica: Cervo de Vidro Negro (1ª vitória Heroica do Coração da Fenda)
	"mount_amber_scarab": ["poison", "scarab"],     # Ato IV: Escaravelho de Âmbar (raide do Coração do Coro)
	"mount_coral_scarab": ["earth", "scarab"],
	"mount_veiled_ash_lion": ["bone", "lion"],     # R3 Heroica: Leão de Cinza Velada (1ª vitória Heroica do Trono Rubro)
	"mount_arena_steed": ["blood", "steed"],     # Arena PvP: Corcel da Arena (loja de Insígnias)
	"mount_concord_steed": ["nature", "steed"],     # Escada Completa: Corcel da Concórdia (as 3 raides na Heroica)     # R2 Heroica: Escaravelho de Coral (1ª vitória Heroica do Coração da Colmeia)
	"mount_ember_lion": ["fire", "lion"]}     # Ato V: Leão de Brasa (raide do Trono Rubro, missões do Desertor)
## classe: [tema, símbolo, símbolo de trás (ou "")]
const CLASS_ICONS := {
	"paladin": ["holy", "shield", "sword"], "berserker": ["blood", "axe", "axe"], "bishop": ["heal", "cross", ""], "druid": ["nature", "leaf", "paw"],
	"ranger": ["wind", "bow", "arrow"], "assassin": ["shadow", "dagger", "dagger"], "elementalist": ["fire", "flame", "snowflake"], "necromancer": ["bone", "skull", "scythe"],
}

var _queue: Array = []
var _cur: Dictionary = {}
var _vp: SubViewport
var _canvas: Node2D
var _t: Array = []
var _sheet: Array = []

func _ready() -> void:
	var sheet_path := ""
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sheet="): sheet_path = a.get_slice("=", 1)
		if a.begins_with("--only="): only = a.get_slice("=", 1)
	var glyph_of: Dictionary = SKILL_GLYPH
	var seen := {}
	for cid in CLASS_ICONS:
		if not (only in ["action", "status", "service"]) and not only.begins_with("status_") and not GameData.skills.has(only):      # --only=action/status/<skill_id>: só esses arquivos
			_queue.append({"file": "class_" + cid, "cls": cid})
	if only == "" or only == "status" or only.begins_with("status_"):     # --only=status_<chave>: só esse
		for k in STATUS_ICONS:
			if only.begins_with("status_") and only != "status_" + k:
				continue
			_queue.append({"file": "status_" + k, "status": k})
	if only == "" or only == "service":
		for k in SERVICE_ICONS:
			_queue.append({"file": "service_" + k, "service": k})
	if only == "" or only == "action":
		for k in ACTION_ICONS:
			_queue.append({"file": "action_" + k, "action": k})
	for sid in GameData.skills:
		var s: SkillDef = GameData.skills[sid]
		if s.class_id == "" or (only != "" and s.class_id != only and sid != only):
			continue
		if not glyph_of.has(sid):
			push_warning("sem símbolo: " + sid)
		var sign_of := "%s/%s/%s" % [s.class_id, glyph_of.get(sid, FALLBACK[s.kind]), _signature(s)]
		if seen.has(sign_of):
			print("DUP ", sid, " = ", seen[sign_of], " (", s.name, ")")
		seen[sign_of] = sid
		_queue.append({"file": "skill_" + sid, "skill": s, "glyph": glyph_of.get(sid, FALLBACK[s.kind])})
	_vp = SubViewport.new()
	_vp.size = Vector2i(SIZE, SIZE)
	_vp.transparent_bg = true
	_vp.msaa_2d = Viewport.MSAA_8X
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vp)
	_canvas = Node2D.new()
	_canvas.draw.connect(_paint)
	_vp.add_child(_canvas)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://assets/icons"))
	for job in _queue:
		_cur = job
		_canvas.queue_redraw()
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var img := _vp.get_texture().get_image()
		img.resize(OUT, OUT, Image.INTERPOLATE_LANCZOS)
		img.save_png("res://assets/icons/%s.png" % job["file"])
		_sheet.append(img)
	if sheet_path != "":
		_save_sheet(sheet_path)
	print("ICONS_OK ", _queue.size())
	get_tree().quit()

## O que muda a aparência além do símbolo: dois ícones iguais na mesma classe confundem na barra.
func _signature(s: SkillDef) -> String:
	var shape := "buff" if s.kind == SkillDef.Kind.BUFF else str(s.target if s.target != SkillDef.Target.SELF or s.power > 0.0 else 9)
	return "%s/%s/%s/%s/%s/%s/%s" % [s.vfx, shape, s.effects.has("dash"), _dot_kind(s), s.effects.has("heal_pct_of_dmg") or s.effects.has("mend_pct_of_dmg"),
		"3" if s.id in TRIO else "p" if s.id in PAIR else "x" if s.id in BIG_X else "t" if s.id in TWIN else ("r" if s.id in RAIN else ("f" if s.id in FAN else ("w" if s.id in WALL else ""))), s.kind == SkillDef.Kind.BUFF]

func _save_sheet(path: String) -> void:
	var cols := 16
	var cell := OUT + 8
	var rows := ceili(_sheet.size() / float(cols))
	var out := Image.create(cols * cell, rows * cell, false, Image.FORMAT_RGBA8)
	out.fill(Color(0.1, 0.1, 0.12))
	for i in range(_sheet.size()):
		var im: Image = _sheet[i]
		im.convert(Image.FORMAT_RGBA8)
		out.blend_rect(im, Rect2i(0, 0, OUT, OUT), Vector2i(i % cols * cell + 4, i / cols * cell + 4))
	out.save_png(path)

# ---------------------------------------------------------------------------
func _paint() -> void:
	if _cur.is_empty():
		return
	if _cur.has("cls"):
		_paint_class(_cur["cls"])
		return
	if _cur.has("status") or _cur.has("action") or _cur.has("service"):
		var st: Array = STATUS_ICONS[_cur["status"]] if _cur.has("status") else (SERVICE_ICONS[_cur["service"]] if _cur.has("service") else ACTION_ICONS[_cur["action"]])
		_t = THEMES[st[0]]
		_frame()
		_glyph(st[1], Vector2(256, 256), _base_angle(st[1]), GLYPH_SIZE * 1.05 * float(GLYPH_WEIGHT.get(st[1], 1.0)))
		_flush()
		return
	var s: SkillDef = _cur["skill"]
	_t = THEMES.get(s.vfx, THEMES["physical"])
	_frame()
	var g: String = _cur["glyph"]
	var id := s.id
	# marcas que dizem a forma ficam ATRÁS do símbolo, finas e translúcidas; selos (buff, dano no tempo, dreno) vão nos cantos
	var badges: Array = []
	if s.kind == SkillDef.Kind.BUFF:
		badges.append("up")
	var dk := _dot_kind(s)
	if dk != "":
		badges.append(dk)
	if s.effects.has("heal_pct_of_dmg") or s.effects.has("mend_pct_of_dmg"):
		badges.append("leech")
	var at := Vector2(256, 256)
	var sc: float = GLYPH_SIZE * float(GLYPH_WEIGHT.get(g, 1.0))
	if s.kind == SkillDef.Kind.BUFF:
		pass
	elif s.target == SkillDef.Target.GROUND:
		_ground()
		at.y -= 30.0
		sc *= 0.88
	elif s.target == SkillDef.Target.CONE:
		_cone()
		at.y += 14.0
	elif s.target == SkillDef.Target.SELF and s.power > 0.0 and s.kind in [SkillDef.Kind.PHYSICAL, SkillDef.Kind.MAGICAL]:
		_ring()
		sc *= 0.86
	if s.effects.has("dash"):
		_speed()
		at.x += 26.0
		sc *= 0.92
	if not badges.is_empty():
		at += Vector2(-10, -14)
		sc *= 0.92
	var base := _base_angle(g)
	if id in WALL:
		for x in [-1, 0, 1]:
			_glyph(g, at + Vector2(x * 112, 30 - absi(x) * 18), base, sc * 0.6)
	elif id in RAIN:
		for q in [[-90, -46], [8, 10], [96, -64]]:
			_glyph(g, at + Vector2(q[0], q[1]), PI * 0.75 if g == "arrow" else 0.0, sc * 0.6)
	elif id in FAN:
		for a in [-0.55, 0.55, 0.0]:
			_glyph(g, at + Vector2(0, 28), a, sc * 0.9)
	elif id in ORBIT:
		for k in range(3):
			var oa := TAU * k / 3.0 - PI * 0.5
			_glyph(g, at + Vector2(cos(oa), sin(oa)) * 74.0, oa + PI * 0.5 + 0.6, sc * 0.52)
	elif id in TRIO:
		for k in [-1, 0, 1]:
			_glyph(g, at + Vector2(k * 84, k * 34), base + k * 0.18, sc * 0.62)
	elif id in PAIR:
		var dir := Vector2.from_angle(0.42 - PI * 0.5)
		var side := Vector2(-dir.y, dir.x)
		for k in [-1, 1]:
			var p0: Vector2 = at + side * (58.0 * k) + dir * (24.0 if k > 0 else -24.0)
			for q in [-14.0, 14.0]:         # rastro do bote atrás do cabo
				_canvas.draw_line(p0 - dir * 150.0 + side * q, p0 - dir * 225.0 + side * q, Color(_t[4], 0.5), 7.0, true)
			_glyph(g, p0, 0.42, sc * 0.78)
	elif id in BIG_X:
		_canvas.draw_line(at + Vector2(-190, -150), at + Vector2(190, 150), Color(_t[4], 0.35), 16.0, true)
		_canvas.draw_line(at + Vector2(190, -150), at + Vector2(-190, 150), Color(_t[4], 0.35), 16.0, true)
		_glyph(g, at, -0.78, sc * 1.02, true)
		_glyph(g, at, 0.78, sc * 1.02)
	elif id in TWIN:
		_glyph(g, at, -0.55, sc * 0.9, true)
		_glyph(g, at, 0.55, sc * 0.9)
	else:
		_glyph(g, at, base, sc)
	_flush()
	var corners := [Vector2(398, 398), Vector2(114, 398)]
	for k in range(mini(badges.size(), corners.size())):
		_badge(badges[k], corners[k])
	if s.ultimate:                                   # Suprema (tecla R): filete dourado duplo por dentro da moldura
		_canvas.draw_rect(Rect2(22, 22, 468, 468), Color(1.0, 0.82, 0.35), false, 14.0)
		_canvas.draw_rect(Rect2(42, 42, 428, 428), Color(1.0, 0.92, 0.6, 0.55), false, 4.0)

func _paint_class(cid: String) -> void:
	var c: Array = CLASS_ICONS[cid]
	_t = THEMES[c[0]]
	var center := Vector2(256, 256)
	_circle(center, 248.0, _t[1])
	_disc_gradient(center, 232.0, _t[0], _t[1])
	_ring_line(center, 232.0, Color(0.95, 0.8, 0.45), 14.0)
	if c[2] != "":
		_glyph(c[2], center + Vector2(-34, -10), -0.6, 138.0, true)
	if c[2] == "dagger" or c[2] == "axe":
		_glyph(c[1], center + Vector2(34, -10), 0.6, 138.0)
	else:
		_glyph(c[1], center + Vector2(14, 16), 0.0, 150.0)
	_flush()

# --- moldura e marcas ---
func _frame() -> void:
	var r := 44.0
	var pts := _rounded(Rect2(6, 6, 500, 500), r)
	_canvas.draw_colored_polygon(pts, INK)
	# aro em bisel: claro em cima/esquerda, escuro embaixo/direita
	var bevel := _rounded(Rect2(14, 14, 484, 484), r - 6.0)
	var bc := PackedColorArray()
	for p in bevel:
		var k := clampf((p.x + p.y) / 1000.0, 0.0, 1.0)
		bc.append((_t[0] as Color).lightened(0.45).lerp((_t[1] as Color).darkened(0.35), k))
	_canvas.draw_polygon(bevel, bc)
	var inner := _rounded(Rect2(26, 26, 460, 460), r - 16.0)
	var cols := PackedColorArray()
	for p in inner:
		cols.append((_t[0] as Color).lerp(_t[1], clampf((p.y + p.x * 0.3 - 40.0) / 560.0, 0.0, 1.0)))
	_canvas.draw_polygon(inner, cols)
	# raios suaves saindo do centro
	for i in range(12):
		var a := TAU * i / 12.0 + 0.13
		var c := Vector2(256, 240)
		_canvas.draw_colored_polygon(PackedVector2Array([c, c + Vector2.from_angle(a - 0.09) * 330.0, c + Vector2.from_angle(a + 0.09) * 330.0]), Color(_t[4], 0.045))
	# clarão atrás do símbolo
	for i in range(6):
		_canvas.draw_circle(Vector2(256, 238), 190.0 - i * 28.0, Color(_t[4], 0.04))
	# vinheta: bordas de dentro escurecem
	for i in range(7):
		var ring := _rounded(Rect2(26 + i * 7, 26 + i * 7, 460 - i * 14, 460 - i * 14), maxf(4.0, r - 16.0 - i * 5.0))
		ring.append(ring[0])
		_canvas.draw_polyline(ring, Color(INK, 0.1 - i * 0.012), 8.0, true)
	# brilho de vidro em cima
	var gloss := PackedVector2Array()
	for k in range(25):
		var t := k / 24.0
		gloss.append(Vector2(lerpf(48, 464, t), 44.0 + sin(t * PI) * -6.0))
	for k in range(25):
		var t := 1.0 - k / 24.0
		gloss.append(Vector2(lerpf(48, 464, t), 44.0 + sin(t * PI) * 92.0))
	_canvas.draw_colored_polygon(gloss, Color(1, 1, 1, 0.07))
	var rim := inner.duplicate()
	rim.append(inner[0])
	_canvas.draw_polyline(rim, Color(INK, 0.55), 5.0, true)

func _rounded(rc: Rect2, r: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	var corners := [rc.position + Vector2(rc.size.x - r, r), rc.end - Vector2(r, r), rc.position + Vector2(r, rc.size.y - r), rc.position + Vector2(r, r)]
	for i in range(4):
		for k in range(9):
			out.append(corners[i] + Vector2.from_angle(-PI * 0.5 + i * PI * 0.5 + k * PI / 16.0) * r)
	return out

func _circle(c: Vector2, r: float, col: Color) -> void:
	_canvas.draw_circle(c, r, col, true, -1.0, true)

func _ring_line(c: Vector2, r: float, col: Color, w: float) -> void:
	_canvas.draw_arc(c, r, 0.0, TAU, 96, col, w, true)

func _disc_gradient(c: Vector2, r: float, a: Color, b: Color) -> void:
	var pts := PackedVector2Array()
	var cols := PackedColorArray()
	for i in range(96):
		var p := c + Vector2.from_angle(TAU * i / 96.0) * r
		pts.append(p)
		cols.append(a.lerp(b, clampf((p.y - c.y + r) / (r * 2.0), 0.0, 1.0)))
	_canvas.draw_polygon(pts, cols)

const GLYPH_SIZE := 160.0
## peso visual: símbolos finos/diagonais crescem, os cheios (sol, chama) encolhem, para todos parecerem do mesmo tamanho
const GLYPH_WEIGHT := {"sword": 1.16, "dagger": 1.22, "arrow": 1.14, "spear": 1.12, "bone": 1.1, "crystal": 1.12, "chain": 1.2,
	"scythe": 1.2, "horse": 1.08, "wolf": 1.08, "portal": 0.98, "axe": 1.06, "hammer": 1.04, "sun": 0.9, "flame": 0.94, "star": 0.94, "snowflake": 0.94, "cloud": 0.94, "heart": 0.96,
	"axe_leap": 1.1, "axe_ring": 1.12, "axe_throw": 1.08, "blade_ring": 1.12, "fist_ring": 1.1, "fist_rush": 1.08, "slash_marks": 1.06, "cleaver": 1.06, "seven_winds": 1.06,
	"sword_thrust": 1.06, "mace": 1.14, "mace_leap": 1.1, "mace_quake": 1.1, "hammer_orbit": 1.12,
	"dagger_burst": 1.08, "vine": 1.08, "thorn": 1.06}

## Área no chão: duas elipses claras embaixo do símbolo.
func _ground() -> void:
	_canvas.draw_set_transform(Vector2(256, 384), 0.0, Vector2(1.0, 0.34))
	_garc(Vector2.ZERO, 176.0, 72, Color(INK, 0.55), 16.0)
	_garc(Vector2.ZERO, 176.0, 72, Color(_t[4], 0.8), 8.0)
	_garc(Vector2.ZERO, 104.0, 72, Color(_t[4], 0.45), 6.0)
	_canvas.draw_set_transform(Vector2.ZERO)

## Cone: leque translúcido que abre de baixo para cima, atrás do símbolo.
func _cone() -> void:
	var o := Vector2(256, 476)
	var pts := PackedVector2Array([o])
	for k in range(25):
		pts.append(o + Vector2.from_angle(-PI * 0.5 + lerpf(-0.6, 0.6, k / 24.0)) * 420.0)
	_canvas.draw_colored_polygon(pts, Color(_t[4], 0.2))
	for a in [-0.6, 0.6]:
		_canvas.draw_line(o, o + Vector2.from_angle(-PI * 0.5 + a) * 420.0, Color(_t[4], 0.55), 7.0, true)
	_canvas.draw_arc(o, 330.0, -PI * 0.5 - 0.6, -PI * 0.5 + 0.6, 24, Color(_t[4], 0.45), 6.0, true)

## Em volta de si: anel inteiro, fino, atrás do símbolo.
func _ring() -> void:
	_garc(Vector2(256, 256), 200.0, 72, Color(INK, 0.5), 18.0)
	_garc(Vector2(256, 256), 200.0, 72, Color(_t[4], 0.75), 9.0)

## Avanço: três riscos curtos à esquerda, atrás do símbolo.
func _speed() -> void:
	for k in range(3):
		var y := 196.0 + k * 62.0
		var x0 := 60.0 + absf(k - 1.0) * 24.0
		_canvas.draw_line(Vector2(x0, y), Vector2(x0 + 92.0, y), Color(INK, 0.5), 18.0, true)
		_canvas.draw_line(Vector2(x0, y), Vector2(x0 + 92.0, y), Color(_t[4], 0.85), 9.0, true)

## Selo no canto: disco escuro com borda, o símbolo do selo por cima.
func _badge(kind: String, c: Vector2) -> void:
	_circle(c, 70.0, INK)
	var bg: Color = Color(0.2, 0.62, 0.32) if kind == "up" else (Color(0.62, 0.1, 0.16) if kind == "leech" else (_t[1] as Color).lerp(INK, 0.2))
	_circle(c, 58.0, bg.darkened(0.35))
	_circle(c + Vector2(-3, -4), 52.0, bg)
	_canvas.draw_arc(c, 54.0, PI * 1.05, PI * 1.6, 16, Color(1, 1, 1, 0.35), 6.0, true)
	match kind:
		"up":
			for dy in [14.0, -16.0]:
				var pl := PackedVector2Array([c + Vector2(-28, 12 + dy), c + Vector2(0, -14 + dy), c + Vector2(28, 12 + dy)])
				_canvas.draw_polyline(pl, Color(1, 1, 0.9), 12.0, true)
		"drops", "poison", "bleed":
			var dc: Color = Color(0.55, 0.95, 0.25) if kind == "poison" else (Color(0.95, 0.16, 0.2) if kind == "bleed" else _t[4])
			_drop_at(c + Vector2(-16, 10), 20.0, dc)
			_drop_at(c + Vector2(18, -6), 16.0, dc)
		"leech":
			_drop_at(c + Vector2(0, 8), 28.0, Color(1.0, 0.45, 0.5))

## Selo do dano no tempo, dos dados: `dot` da skill ou do último golpe da sequência (strikes.last_effects).
## % do ATK = sangramento (gotas vermelhas); sem fogo num golpe do tema físico = veneno (gotas verdes, a ferida que o
## Eviscerar consome); o resto = gotas na cor do tema. "" = sem dano no tempo.
func _dot_kind(s: SkillDef) -> String:
	var d = s.effects.get("dot")
	if not (d is Dictionary) and s.effects.get("strikes") is Dictionary:
		d = (s.effects["strikes"].get("last_effects", {}) as Dictionary).get("dot")
	if not (d is Dictionary):
		return ""
	if (d as Dictionary).has("atk_pct"):
		return "bleed"
	if not d.get("fire", false) and s.vfx == "physical":
		return "poison"
	return "drops"

func _drop_at(p: Vector2, r: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in range(17):
		var a := PI * 0.5 + (i - 8) * PI * 0.09
		pts.append(p + Vector2.from_angle(a) * r)
	pts.append(p + Vector2(0, -r * 1.7))
	var o := PackedVector2Array()
	for q in pts:
		o.append(p + (q - p) * 1.32)
	_canvas.draw_colored_polygon(o, INK)
	_canvas.draw_colored_polygon(pts, col)

# --- símbolos: desenhados em unidade (-1..1), virados para cima ---
func _base_angle(g: String) -> float:
	return {"pistol": -0.18, "sword": 0.72, "dagger": 0.72, "arrow": 0.78, "axe": 0.25, "hammer": 0.3, "scythe": 0.12, "bone": 0.72, "crystal": 0.4, "spear": 0.78}.get(g, 0.0)

var _ox := 1.0        # espelho

var _rot := 0.0
var _shadow := false      # passada da sombra: o símbolo inteiro numa cor só, deslocado
var _pending: Array = []
const LIGHT := Vector2(-0.55, -0.83)

## Guarda o símbolo; _flush desenha todas as sombras primeiro e depois os símbolos (dois símbolos cruzados não sombreiam um ao outro).
func _glyph(g: String, at: Vector2, rot: float, sc: float, mirror: bool = false) -> void:
	_pending.append([g, at, rot, sc, mirror])

func _flush() -> void:
	var shade := (_t[1] as Color).darkened(0.55)
	for pass_shadow in [true, false]:
		_shadow = pass_shadow
		for q in _pending:
			_ox = -1.0 if q[4] else 1.0
			_rot = q[2]
			var off: Vector2 = Vector2(12, 17) if pass_shadow else Vector2.ZERO
			_canvas.draw_set_transform(q[1] + off, _rot, Vector2(q[3], q[3]))
			if pass_shadow:
				_shadow_col = Color(shade, 0.78)
			call("_g_" + str(q[0]))
	_canvas.draw_set_transform(Vector2.ZERO)
	_shadow = false
	_ox = 1.0
	_rot = 0.0
	_pending.clear()

var _shadow_col := Color(0, 0, 0, 0.5)

func _fill(pts: PackedVector2Array, col: Color) -> void:
	if pts.size() >= 3 and not Geometry2D.triangulate_polygon(pts).is_empty():
		_canvas.draw_colored_polygon(pts, col)

func _shift(pts: PackedVector2Array, d: Vector2) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in pts:
		out.append(p + d)
	return out

## Tom toon por cima do preenchimento: faixa escura do lado oposto à luz e filete claro do lado dela.
func _toon(pts: PackedVector2Array, c: Color, depth: float) -> void:
	var l := LIGHT.normalized().rotated(-_rot)
	for q in Geometry2D.clip_polygons(pts, _shift(pts, l * depth)):
		_fill(q, c.darkened(0.36))
	for q in Geometry2D.clip_polygons(pts, _shift(pts, -l * depth * 0.4)):
		_fill(q, c.lightened(0.55))

func _v(a: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	var i := 0
	while i < a.size():
		var q := _sub * Vector2(float(a[i]), float(a[i + 1]))
		out.append(Vector2(q.x * _ox, q.y))
		i += 2
	return out

var _sub := Transform2D.IDENTITY     # símbolo dentro de símbolo (_sub_glyph): posição/escala/giro da peça
var _sub_s := 1.0

## Desenha o símbolo `g` como peça de outro: em `at`, escala `s`, giro `rot` (tudo em unidades do símbolo de fora).
func _sub_glyph(g: String, at: Vector2, s: float, rot: float = 0.0) -> void:
	var old := _sub
	var old_s := _sub_s
	_sub = old * Transform2D(rot, Vector2(s, s), 0.0, at)
	_sub_s = old_s * s
	call("_g_" + g)
	_sub = old
	_sub_s = old_s

## Polígono com contorno; `col`: 2 = símbolo, 3 = sombra, 4 = detalhe, ou uma Color.
func _p(a: Array, col: Variant = 2, w: float = 0.075) -> void:
	var pts := _v(a)
	var c: Color = _t[col] if col is int else col
	var loop := pts.duplicate()
	loop.append(pts[0])
	loop.append(pts[1])
	if _shadow:
		if w > 0.0:
			_canvas.draw_polyline(loop, _shadow_col, w * 2.0, true)
			_fill(pts, _shadow_col)
		return
	_canvas.draw_polyline(loop, INK, w * 2.0, true)
	_fill(pts, c)
	if w > 0.0 and c != INK:
		_toon(pts, c, 0.16)

func _c(x: float, y: float, r: float, col: Variant = 2, w: float = 0.075) -> void:
	var c: Color = _t[col] if col is int else col
	var q := _sub * Vector2(x, y)
	x = q.x
	y = q.y
	r *= _sub_s
	if _shadow:
		if w > 0.0:
			_canvas.draw_circle(Vector2(x * _ox, y), r + w, _shadow_col)
		return
	_canvas.draw_circle(Vector2(x * _ox, y), r + w, INK)
	_canvas.draw_circle(Vector2(x * _ox, y), r, c)
	if w > 0.0 and c != INK and r > 0.12:
		var pts := PackedVector2Array()
		for i in range(28):
			pts.append(Vector2(x * _ox, y) + Vector2.from_angle(TAU * i / 28.0) * r)
		_toon(pts, c, r * 0.32)

## Anel dentro de um símbolo (corrente, alvo, armadilha): respeita a passada da sombra.
func _garc(c: Vector2, r: float, n: int, col: Color, w: float) -> void:
	c = _sub * c
	r *= _sub_s
	if _shadow:
		if col == INK:
			_canvas.draw_arc(c, r, 0.0, TAU, n, _shadow_col, w, true)
		return
	_canvas.draw_arc(c, r, 0.0, TAU, n, col, w, true)

func _l(a: Array, col: Variant = 2, w: float = 0.09) -> void:
	var pts := _v(a)
	var c: Color = _t[col] if col is int else col
	if _shadow:
		_canvas.draw_polyline(pts, _shadow_col, w + 0.13, true)
		return
	_canvas.draw_polyline(pts, INK, w + 0.13, true)
	_canvas.draw_polyline(pts, c, w, true)
	if w >= 0.07:
		_canvas.draw_polyline(_shift(pts, LIGHT.normalized().rotated(-_rot) * w * 0.22), Color(c.lightened(0.5), 0.8), w * 0.32, true)

func _arc_pts(cx: float, cy: float, r: float, a0: float, a1: float, n: int = 14) -> Array:
	var out: Array = []
	for i in range(n + 1):
		var a: float = lerpf(a0, a1, float(i) / n)
		out.append(cx + cos(a) * r)
		out.append(cy + sin(a) * r)
	return out

func _g_sword() -> void:
	_sword_at(1.0, 0.0, Vector2.ZERO)

func _sword_at(s: float, ang: float, at: Vector2) -> void:
	_p(_xf([0, -1.05, 0.15, -0.8, 0.15, 0.42, -0.15, 0.42, -0.15, -0.8], s, ang, at))
	_p(_xf([0, -1.05, 0.15, -0.8, 0.15, 0.42, 0, 0.42], s, ang, at), 3, 0.0)
	_p(_xf([-0.42, 0.42, 0.42, 0.42, 0.42, 0.58, -0.42, 0.58], s, ang, at), 4)
	_p(_xf([-0.09, 0.58, 0.09, 0.58, 0.09, 0.92, -0.09, 0.92], s, ang, at), Color(0.46, 0.28, 0.17))
	var pm: Array = _xf([0, 0.98], s, ang, at)
	_c(pm[0], pm[1], 0.1 * s, 4, 0.06)

func _g_dagger() -> void:
	_p([0, -0.95, 0.2, -0.45, 0.13, 0.25, -0.13, 0.25, -0.2, -0.45])
	_p([0, -0.95, 0.2, -0.45, 0.13, 0.25, 0, 0.25], 3, 0.0)
	_p([-0.3, 0.25, 0.3, 0.25, 0.3, 0.38, -0.3, 0.38], 4)
	_p([-0.08, 0.38, 0.08, 0.38, 0.08, 0.76, -0.08, 0.76], Color(0.3, 0.2, 0.26))
	_c(0, 0.82, 0.1, 4, 0.06)

func _g_axe() -> void:
	_axe_at(1.0, 0.0, Vector2.ZERO)

## Machado com escala/giro/posição (peça de símbolo composto); 1, 0, (0, 0) = o machado de sempre.
func _axe_at(s: float, ang: float, at: Vector2, mir: bool = false) -> void:
	# a mesma receita do modelo (tools/blender/axe_kit.py): olho estreito, pescoço côncavo que abre em leque, bisel claro no fio
	var hy := -0.4
	var eye := 0.14
	var reach := 0.86
	var up := 0.52
	var dn := 0.6
	var sag := 0.15
	var flare := 2.0
	var sb := 0.72                              # o bisel ocupa os 28% de fora
	var face: Array = []
	var edge_in: Array = []
	var edge_out: Array = []
	for i in range(11):                         # do bico (em cima) ao calcanhar, pelo fio
		var t := 1.0 - i / 10.0
		var k := 2.0 * t - 1.0
		var ve := reach - sag * k * k
		var ue := lerpf(-dn, up, t)
		var u0 := lerpf(-eye, eye, t)
		edge_out.append_array([ve, hy - ue])
		edge_in.append_array([ve * sb, hy - (u0 + (ue - u0) * pow(sb, flare))])
	for j in range(7):
		var sj := j / 6.0 * sb
		face.append_array([(reach - sag) * sj, hy - (eye + (up - eye) * pow(sj, flare))])
	face.append_array(edge_in)
	for j in range(7):
		var sj := (1.0 - j / 6.0) * sb
		face.append_array([(reach - sag) * sj, hy + (eye + (dn - eye) * pow(sj, flare))])
	var strip: Array = edge_out.duplicate()
	for j in range(11):
		strip.append_array([edge_in[(10 - j) * 2], edge_in[(10 - j) * 2 + 1]])
	_p(_xf([-0.07, -0.88, 0.07, -0.88, 0.07, 1.0, -0.07, 1.0], s, ang, at, mir), Color(0.5, 0.33, 0.2))
	_p(_xf([-0.06, hy - 0.13, -0.46, hy, -0.06, hy + 0.13], s, ang, at, mir), 3)       # cravo atrás
	_p(_xf(face, s, ang, at, mir), 3)
	_p(_xf(strip, s, ang, at, mir), 2)
	_p(_xf([-0.11, hy - 0.2, 0.13, hy - 0.2, 0.13, hy + 0.2, -0.11, hy + 0.2], s, ang, at, mir), 4, 0.06)

## Pontos [x, y, ...] escalados, girados e levados para `at` (espelho em x antes, se `mir`).
func _xf(a: Array, s: float, ang: float, at: Vector2, mir: bool = false) -> Array:
	var out: Array = []
	for i in range(0, a.size(), 2):
		var v := (Vector2(float(a[i]) * (-1.0 if mir else 1.0), float(a[i + 1])) * s).rotated(ang) + at
		out.append_array([v.x, v.y])
	return out

func _g_hammer() -> void:
	_p([-0.08, -0.5, 0.08, -0.5, 0.08, 1.0, -0.08, 1.0], Color(0.5, 0.33, 0.2))
	_p([-0.72, -0.86, 0.72, -0.86, 0.72, -0.2, -0.72, -0.2])
	_p([0.1, -0.86, 0.72, -0.86, 0.72, -0.2, 0.1, -0.2], 3, 0.0)
	_p([-0.14, -0.72, 0.14, -0.72, 0.14, -0.36, -0.14, -0.36], 4, 0.04)

func _g_scythe() -> void:
	# cabo de pé, um pouco inclinado; lâmina em arco para a direita, tudo centrado
	_p([-0.42, -0.9, -0.28, -0.9, 0.0, 1.02, -0.14, 1.02], Color(0.36, 0.26, 0.3))
	var outer: Array = []
	var inner: Array = []
	for k in range(13):
		var t := k / 12.0
		outer.append(lerpf(-0.36, 0.86, t)); outer.append(-0.9 - sin(t * PI) * 0.2 + t * 0.62)
	for k in range(13):
		var t := 1.0 - k / 12.0
		inner.append(lerpf(-0.3, 0.86, t)); inner.append(-0.5 - sin(t * PI) * 0.1 + t * 0.22)
	_p(outer + inner)
	_p(outer.slice(12) + inner.slice(0, 14), 3, 0.0)
func _g_arrow() -> void:
	_p([-0.055, -0.6, 0.055, -0.6, 0.055, 0.82, -0.055, 0.82], Color(0.62, 0.44, 0.26))
	_p([0, -1.05, 0.28, -0.52, 0, -0.62, -0.28, -0.52])
	for s in [-1.0, 1.0]:
		_p([0, 0.5, 0.28 * s, 0.78, 0.28 * s, 1.0, 0, 0.8], 4, 0.05)

func _g_spear() -> void:
	_p([-0.05, -0.6, 0.05, -0.6, 0.05, 1.0, -0.05, 1.0], Color(0.62, 0.44, 0.26))
	_p([0, -1.08, 0.22, -0.56, 0, -0.42, -0.22, -0.56])
	_p([0, -1.08, 0.22, -0.56, 0, -0.42], 3, 0.0)
	for y in [0.0, 0.26, 0.52]:
		_l([-0.26, y, 0.26, y], 4, 0.04)

func _g_bow() -> void:
	_l(_arc_pts(-0.5, 0.0, 1.0, -1.05, 1.05), 2, 0.13)
	_l([0.0, -0.87, -0.3, 0.0, 0.0, 0.87], 4, 0.035)

func _g_shield() -> void:
	_p([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0, -0.42, 0.65, -0.78, 0.05, -0.78, -0.72])
	_p([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0], 3, 0.0)
	_p([-0.11, -0.6, 0.11, -0.6, 0.11, -0.2, 0.42, -0.2, 0.42, 0.02, 0.11, 0.02, 0.11, 0.56, -0.11, 0.56, -0.11, 0.02, -0.42, 0.02, -0.42, -0.2, -0.11, -0.2], 4, 0.04)

func _g_armor() -> void:
	_p([-0.5, -0.86, -0.18, -0.74, 0, -0.5, 0.18, -0.74, 0.5, -0.86, 0.92, -0.5, 0.64, -0.14, 0.5, -0.24, 0.5, 0.86, -0.5, 0.86, -0.5, -0.24, -0.64, -0.14, -0.92, -0.5])
	_p([0, -0.5, 0.18, -0.74, 0.5, -0.86, 0.5, 0.86, 0, 0.86], 3, 0.0)
	_l([-0.46, 0.2, 0.46, 0.2], 4, 0.05)
	_l([0, -0.42, 0, 0.82], 4, 0.05)

func _g_cross() -> void:
	_p([-0.17, -1.0, 0.17, -1.0, 0.17, -0.42, 0.68, -0.42, 0.68, -0.1, 0.17, -0.1, 0.17, 1.0, -0.17, 1.0, -0.17, -0.1, -0.68, -0.1, -0.68, -0.42, -0.17, -0.42])
	_p([0, -1.0, 0.17, -1.0, 0.17, -0.42, 0.68, -0.42, 0.68, -0.1, 0.17, -0.1, 0.17, 1.0, 0, 1.0], 3, 0.0)

func _g_sun() -> void:
	var a: Array = []
	for i in range(24):
		var r := 1.05 if i % 2 == 0 else 0.56
		a.append(cos(i * TAU / 24.0) * r)
		a.append(sin(i * TAU / 24.0) * r)
	_p(a, 3)
	_c(0, 0, 0.42, 2, 0.05)

func _g_star() -> void:
	var a: Array = []
	for i in range(10):
		var r := 1.05 if i % 2 == 0 else 0.42
		a.append(cos(i * TAU / 10.0 - PI * 0.5) * r)
		a.append(sin(i * TAU / 10.0 - PI * 0.5) * r)
	_p(a)

func _g_hand() -> void:
	_p([-0.56, 0.1, -0.56, -0.5, -0.36, -0.5, -0.3, -0.04, -0.27, -0.84, -0.06, -0.84, -0.02, -0.1, 0.04, -0.92, 0.26, -0.9, 0.2, -0.04, 0.34, -0.72, 0.54, -0.68, 0.44, 0.06, 0.66, -0.24, 0.84, -0.12, 0.5, 0.56, 0.22, 0.96, -0.36, 0.96])
	_p([-0.05, 0.0, 0.42, 0.4, -0.05, 0.8, -0.5, 0.4], 3, 0.0)

func _g_heart() -> void:
	_p([0, 0.98, -0.82, 0.08, -0.94, -0.3, -0.8, -0.66, -0.46, -0.8, -0.14, -0.68, 0, -0.42, 0.14, -0.68, 0.46, -0.8, 0.8, -0.66, 0.94, -0.3, 0.82, 0.08], Color(0.95, 0.3, 0.36))
	_p([-0.6, -0.48, -0.34, -0.58, -0.46, -0.3, -0.66, -0.2], Color(1, 0.75, 0.75), 0.0)

func _g_wing() -> void:
	_p([-0.9, 0.5, -0.6, -0.5, 0.0, -0.95, 0.86, -0.95, 0.72, -0.56, 0.88, -0.48, 0.62, -0.1, 0.74, -0.02, 0.4, 0.3, 0.46, 0.4, -0.1, 0.56, -0.5, 0.42])
	_l([-0.6, 0.26, -0.1, -0.5, 0.56, -0.68], 3, 0.05)
	_l([-0.5, 0.36, 0.1, -0.1, 0.44, -0.2], 3, 0.05)

func _g_shout() -> void:
	_p([-0.86, -0.28, -0.42, -0.28, 0.1, -0.74, 0.1, 0.74, -0.42, 0.28, -0.86, 0.28])
	_p([-0.42, 0.28, 0.1, 0.74, 0.1, 0.0, -0.86, 0.0, -0.86, 0.28], 3, 0.0)
	for r in [0.46, 0.76]:
		_l(_arc_pts(0.14, 0, r, -0.72, 0.72), 4, 0.075)

func _g_fist() -> void:
	_fist_at(1.0, 0.0, Vector2.ZERO)

## Punho com escala/giro/posição (nós dos dedos para cima quando ang = 0).
func _fist_at(s: float, ang: float, at: Vector2, col: Variant = 2) -> void:
	_p(_xf([-0.7, -0.5, -0.46, -0.84, 0.46, -0.84, 0.72, -0.56, 0.72, 0.12, 0.44, 0.46, 0.44, 0.98, -0.44, 0.98, -0.44, 0.46, -0.7, 0.14], s, ang, at), col)
	for x in [-0.26, 0.2]:
		_l(_xf([x, -0.82, x, -0.34], s, ang, at), 3, 0.06)
	_p(_xf([-0.74, -0.2, 0.28, -0.2, 0.36, 0.1, -0.5, 0.2], s, ang, at), 3, 0.06)

func _g_drop() -> void:
	var a: Array = [0.0, -1.05]
	for i in range(19):
		var t := PI * 0.5 + (i - 9) * PI * 0.08
		a.append(cos(t) * 0.68)
		a.append(0.3 + sin(t) * 0.68)
	_p(a)
	_c(-0.24, 0.4, 0.13, 4, 0.0)

func _g_claw() -> void:
	for x in [-0.56, 0.0, 0.56]:
		_p([x + 0.36, -1.0, x + 0.2, 0.0, x - 0.32, 0.96, x - 0.08, 0.0])

func _g_paw() -> void:
	_c(0, 0.36, 0.56, 2)
	for p in [[-0.72, -0.08], [-0.28, -0.56], [0.28, -0.56], [0.72, -0.08]]:
		_c(p[0], p[1], 0.24, 3)

func _g_leaf() -> void:
	_p([0, -1.0, 0.56, -0.56, 0.68, 0.0, 0.36, 0.56, 0, 0.74, -0.36, 0.56, -0.68, 0.0, -0.56, -0.56])
	_p([0, -1.0, 0.56, -0.56, 0.68, 0.0, 0.36, 0.56, 0, 0.74], 3, 0.0)
	_l([0, -0.56, 0, 1.0], 1, 0.07)
	for y in [-0.2, 0.2]:
		_l([0, y + 0.2, 0.36, y - 0.14], 1, 0.04)
		_l([0, y + 0.2, -0.36, y - 0.14], 1, 0.04)

## Espinhos: ramo grosso em zigue-zague com três espinhos grandes (antes fino demais na barra).
func _g_thorn() -> void:
	_l([-0.3, 1.0, 0.26, 0.36, -0.26, -0.26, 0.2, -0.98], 3, 0.3)
	for p in [[0.22, 0.36, 0.86, 0.16], [-0.22, -0.26, -0.86, -0.46], [0.0, 0.66, -0.66, 0.6]]:
		var dx: float = p[2] - p[0]
		var dy: float = p[3] - p[1]
		var n := Vector2(-dy, dx).normalized() * 0.2
		_p([p[0] - n.x, p[1] - n.y, p[2], p[3], p[0] + n.x, p[1] + n.y], 2, 0.06)

func _g_tree() -> void:
	_p([-0.16, 0.2, 0.16, 0.2, 0.26, 1.0, -0.26, 1.0], Color(0.5, 0.33, 0.2))
	_c(-0.44, -0.1, 0.42, 3)
	_c(0.44, -0.1, 0.42, 3)
	_c(0, -0.52, 0.5, 2)

func _g_bug() -> void:
	for y in [-0.2, 0.2, 0.56]:
		_l([-0.72, y - 0.14, 0.72, y - 0.14], 1, 0.04)
	_p([0, -0.32, 0.86, -0.72, 0.9, -0.34, 0.3, 0.14], 4, 0.05)
	_p([0, -0.32, -0.86, -0.72, -0.9, -0.34, -0.3, 0.14], 4, 0.05)
	_c(0, 0.28, 0.42, 3)
	_c(0, -0.42, 0.3, 2)

func _g_mountain() -> void:
	_p([-1.0, 0.86, -0.3, -0.62, 0.0, -0.1, 0.34, -0.92, 1.0, 0.86], 3)
	_p([-0.3, -0.62, -0.5, -0.18, -0.26, -0.28, -0.1, -0.16], 2, 0.0)
	_p([0.34, -0.92, 0.1, -0.34, 0.32, -0.48, 0.56, -0.3], 2, 0.0)

func _g_moon() -> void:
	# crescente abrindo para a direita
	var a: Array = _arc_pts(0, 0, 0.95, PI * 0.42, PI * 1.58, 24)
	var tip := Vector2(cos(PI * 1.58) * 0.95, sin(PI * 1.58) * 0.95)
	var bot := Vector2(cos(PI * 0.42) * 0.95, sin(PI * 0.42) * 0.95)
	var b: Array = []
	for k in range(1, 16):
		var t := k / 16.0
		b.append(lerpf(tip.x, bot.x, t) - 0.58 * (1.0 - pow(2.0 * t - 1.0, 2.0))); b.append(lerpf(tip.y, bot.y, t))
	_p(a + b)
	_c(-0.52, -0.3, 0.1, 4, 0.0)
	_c(-0.6, 0.2, 0.07, 4, 0.0)
func _g_tornado() -> void:
	# funil: anéis achatados que estreitam para baixo e ondulam de lado
	for i in range(5):
		var t := i / 4.0
		var rx: float = lerpf(0.92, 0.22, t)
		var cx := sin(i * 1.3) * 0.14
		var y := -0.72 + i * 0.4
		var pts: Array = []
		for k in range(15):
			var a := PI * k / 14.0
			pts.append(cx + cos(a) * rx); pts.append(y + sin(a) * rx * 0.28)
		_l(pts, 2 if i % 2 == 0 else 3, 0.11)
	_l([sin(5.2) * 0.14, 0.9, 0.1, 1.04], 3, 0.08)
func _g_bolt() -> void:
	_p([0.28, -1.0, -0.56, 0.12, -0.08, 0.12, -0.36, 1.0, 0.6, -0.26, 0.08, -0.26, 0.5, -1.0])
	_p([0.28, -1.0, 0.5, -1.0, 0.08, -0.26, -0.1, -0.2], 3, 0.0)

func _g_chain() -> void:
	for i in range(3):
		var c := Vector2(-0.56 + i * 0.56, 0.56 - i * 0.56)
		_garc(c, 0.34, 28, INK, 0.3)
		_garc(c, 0.34, 28, _t[2], 0.14)

func _g_target() -> void:
	_garc(Vector2.ZERO, 0.66, 36, INK, 0.28)
	_garc(Vector2.ZERO, 0.66, 36, Color(0.95, 0.25, 0.22), 0.14)
	for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		_l([d.x * 0.42, d.y * 0.42, d.x * 1.0, d.y * 1.0], 2, 0.1)
	_c(0, 0, 0.14, 4, 0.05)

func _g_eye() -> void:
	var up: Array = _arc_pts(0, 0.82, 1.3, -PI + 0.72, -0.72, 14)
	var dn: Array = _arc_pts(0, -0.82, 1.3, 0.72, PI - 0.72, 14)
	_p(up + dn)
	_c(0, 0, 0.36, 3, 0.05)
	_c(0, 0, 0.17, INK, 0.0)

func _g_trap() -> void:
	_garc(Vector2(0, 0.12), 0.8, 36, INK, 0.3)
	_garc(Vector2(0, 0.12), 0.8, 36, _t[3], 0.15)
	for i in range(8):
		var a := i * TAU / 8.0
		var o := Vector2.from_angle(a) * 0.74 + Vector2(0, 0.12)
		var t := Vector2.from_angle(a) * 0.2 + Vector2(0, 0.12)
		var n := Vector2.from_angle(a + PI * 0.5) * 0.2
		_p([o.x - n.x, o.y - n.y, t.x, t.y, o.x + n.x, o.y + n.y], 2, 0.04)

func _g_net() -> void:
	for i in range(5):
		var k := -0.8 + i * 0.4
		_l([k, -0.9, k + 0.0, 0.9], 2, 0.06)
		_l([-0.9, k, 0.9, k], 2, 0.06)

func _g_boot() -> void:
	_p([-0.44, -0.9, 0.3, -0.9, 0.34, 0.14, 0.92, 0.42, 0.98, 0.9, -0.5, 0.9])
	_p([-0.5, 0.62, 0.98, 0.62, 0.98, 0.9, -0.5, 0.9], 3, 0.04)
	_l([-0.44, -0.66, 0.3, -0.66], 4, 0.06)

func _g_cloud() -> void:
	_c(-0.48, 0.2, 0.42, 3)
	_c(0.48, 0.2, 0.42, 3)
	_c(0, -0.14, 0.56, 2)
	_c(-0.04, 0.34, 0.36, 2, 0.0)
	_c(-0.3, 0.3, 0.26, 2, 0.0)
	_c(0.3, 0.3, 0.26, 2, 0.0)

func _g_flame() -> void:
	_p([0.0, -1.05, 0.34, -0.56, 0.3, -0.26, 0.56, -0.5, 0.78, 0.14, 0.62, 0.72, 0, 1.0, -0.62, 0.72, -0.78, 0.14, -0.52, -0.3, -0.34, -0.06, -0.24, -0.56], 3)
	_p([0.04, -0.3, 0.4, 0.22, 0.34, 0.66, 0, 0.84, -0.34, 0.66, -0.4, 0.24, -0.2, 0.08, -0.12, 0.22], 2, 0.0)

func _g_meteor() -> void:
	for p in [[-0.26, -0.24, 0.72, -0.98], [0.08, 0.08, 0.98, -0.72], [-0.42, -0.0, 0.4, -0.66]]:
		_p([p[0] - 0.17, p[1] - 0.17, p[2], p[3], p[0] + 0.17, p[1] + 0.17], 3, 0.05)
	_c(-0.3, 0.32, 0.56, Color(0.46, 0.24, 0.18))
	_c(-0.44, 0.2, 0.15, 2, 0.0)
	_c(-0.12, 0.5, 0.11, 2, 0.0)

func _g_bird() -> void:
	_p([0, -0.62, 0.3, -0.34, 0.92, -0.92, 0.84, -0.3, 0.98, -0.16, 0.56, 0.2, 0.2, 0.3, 0.26, 1.0, 0, 0.74, -0.26, 1.0, -0.2, 0.3, -0.56, 0.2, -0.98, -0.16, -0.84, -0.3, -0.92, -0.92, -0.3, -0.34])
	_p([0, -0.62, 0.3, -0.34, 0.2, 0.3, 0.26, 1.0, 0, 0.74], 3, 0.0)
	_c(0, -0.72, 0.17, 2, 0.05)

func _g_crystal() -> void:
	_p([0, -1.05, 0.44, -0.42, 0.3, 0.72, 0, 1.0, -0.3, 0.72, -0.44, -0.42])
	_p([0, -1.05, 0.44, -0.42, 0.3, 0.72, 0, 1.0, 0.08, -0.34], 3, 0.0)

func _g_snowflake() -> void:
	for i in range(3):
		var d := Vector2.from_angle(i * PI / 3.0 + PI * 0.5)
		_l([-d.x, -d.y, d.x, d.y], 2, 0.13)
	for i in range(6):
		var d := Vector2.from_angle(i * PI / 3.0)
		var m := d * 0.62
		for s in [-0.75, 0.75]:
			var t := m + d.rotated(s) * 0.34
			_l([m.x, m.y, t.x, t.y], 3, 0.09)

func _g_skull() -> void:
	_p([-0.34, 0.42, -0.74, 0.14, -0.84, -0.3, -0.56, -0.78, 0, -0.96, 0.56, -0.78, 0.84, -0.3, 0.74, 0.14, 0.34, 0.42, 0.3, 0.84, -0.3, 0.84])
	_p([0, -0.96, 0.56, -0.78, 0.84, -0.3, 0.74, 0.14, 0.34, 0.42, 0.3, 0.84, 0, 0.84], 3, 0.0)
	_c(-0.34, -0.14, 0.22, INK, 0.0)
	_c(0.34, -0.14, 0.22, INK, 0.0)
	_p([0, 0.1, 0.11, 0.32, -0.11, 0.32], INK, 0.0)
	for x in [-0.14, 0.14]:
		_l([x, 0.58, x, 0.84], INK, 0.03)
	_c(-0.34, -0.14, 0.07, 4, 0.0)
	_c(0.34, -0.14, 0.07, 4, 0.0)

func _g_ghost() -> void:
	_p([-0.62, 0.92, -0.62, -0.3, -0.42, -0.8, 0, -0.98, 0.42, -0.8, 0.62, -0.3, 0.62, 0.92, 0.36, 0.64, 0.14, 0.92, -0.1, 0.64, -0.34, 0.92])
	_c(-0.22, -0.3, 0.13, INK, 0.0)
	_c(0.22, -0.3, 0.13, INK, 0.0)
	_c(0, 0.08, 0.14, INK, 0.0)

func _g_bone() -> void:
	_p([-0.14, -0.72, 0.14, -0.72, 0.14, 0.72, -0.14, 0.72])
	for p in [[-0.2, -0.86], [0.2, -0.86], [-0.2, 0.86], [0.2, 0.86]]:
		_c(p[0], p[1], 0.24)
	_p([-0.12, -0.74, 0.12, -0.74, 0.12, 0.74, -0.12, 0.74], 2, 0.0)

## Pistola de pederneira de perfil: cano para a direita, coronha curva para baixo e para a esquerda, cão e gatilho.
func _g_pistol() -> void:
	var wood := Color(0.56, 0.34, 0.2)
	_p([-0.86, 0.86, -0.56, 0.98, -0.22, 0.3, -0.02, 0.1, -0.02, -0.18, -0.36, -0.2, -0.62, 0.12], wood)       # coronha
	_c(-0.72, 0.9, 0.14, 4, 0.05)                                                                             # pomo
	_p([-0.42, -0.36, 0.98, -0.36, 0.98, -0.08, -0.42, -0.08])                                               # cano
	_p([-0.42, -0.22, 0.98, -0.22, 0.98, -0.08, -0.42, -0.08], 3, 0.0)
	_p([0.86, -0.44, 1.02, -0.44, 1.02, 0.0, 0.86, 0.0], 4, 0.05)                                            # boca
	_p([-0.3, -0.06, 0.56, -0.06, 0.5, 0.1, -0.24, 0.12], wood, 0.05)                                        # coronha sob o cano
	_p([-0.42, -0.36, -0.46, -0.66, -0.3, -0.7, -0.24, -0.38], 3, 0.05)                                      # cão
	_l(_arc_pts(-0.08, 0.14, 0.2, 0.2, PI - 0.2, 8), 4, 0.05)                                                # guarda do gatilho
	_l([-0.06, 0.1, -0.12, 0.3], 4, 0.05)

## Sabre e pistola cruzados (Corte e Tiro).
func _g_sabre_pistol() -> void:
	_p([0.86, -1.0, 0.98, -0.86, -0.3, 0.46, -0.44, 0.34], Color(0.92, 0.93, 1.0))                            # lâmina do sabre (diagonal)
	_p([0.86, -1.0, 0.98, -0.86, 0.2, 0.0, 0.1, -0.1], 3, 0.0)
	_l(_arc_pts(-0.5, 0.48, 0.24, -1.8, 1.4, 10), 4, 0.07)                                                   # concha da guarda
	_p([-0.52, 0.48, -0.42, 0.6, -0.82, 0.98, -0.94, 0.86], Color(0.46, 0.28, 0.17))                          # cabo
	_p([0.62, 0.66, -0.66, -0.26, -0.48, -0.44, 0.78, 0.46], 2, 0.06)                                        # cano da pistola (outra diagonal)
	_p([-0.66, -0.26, -0.92, -0.5, -0.98, -0.82, -0.72, -0.86, -0.48, -0.44], Color(0.56, 0.34, 0.2), 0.06)   # coronha
	_c(0.72, 0.58, 0.1, 4, 0.05)

## Bala que ricocheteia: três estalos ligados por um risco em zigue-zague e a bala na frente.
func _g_ricochet() -> void:
	var pts := [-0.92, 0.7, -0.36, -0.5, 0.18, 0.56, 0.7, -0.62]
	_l(pts, 4, 0.08)
	for i in range(3):
		var x: float = pts[i * 2]
		var y: float = pts[i * 2 + 1]
		var star: Array = []
		for k in range(8):
			var r := 0.24 if k % 2 == 0 else 0.1
			star.append(x + cos(k * TAU / 8.0) * r)
			star.append(y + sin(k * TAU / 8.0) * r)
		_p(star, 3, 0.04)
	_p([0.56, -0.48, 0.74, -0.86, 0.98, -0.94, 0.86, -0.62], 2, 0.06)                                       # bala

## Mira na caveira (Tiro Entre os Olhos).
func _g_crosshair() -> void:
	_g_skull()
	_garc(Vector2(0, -0.14), 0.62, 36, INK, 0.2)
	_garc(Vector2(0, -0.14), 0.62, 36, Color(0.95, 0.25, 0.22), 0.09)
	for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		_l([d.x * 0.42, -0.14 + d.y * 0.42, d.x * 0.98, -0.14 + d.y * 0.98], Color(0.95, 0.25, 0.22), 0.07)
	_c(0, -0.14, 0.09, Color(0.95, 0.25, 0.22), 0.04)

## Dois dados (um de frente, outro inclinado atrás) com as pintas.
func _g_dice() -> void:
	var ivory := Color(0.98, 0.95, 0.86)
	_p([0.02, -0.92, 0.88, -0.66, 0.66, 0.14, -0.2, -0.12], Color(0.92, 0.88, 0.78))
	for q in [[0.3, -0.62], [0.62, -0.5], [0.46, -0.26], [0.26, -0.18]]:
		_c(q[0], q[1], 0.06, INK, 0.0)
	_p([-0.86, -0.18, 0.1, -0.18, 0.1, 0.8, -0.86, 0.8], ivory)
	_p([-0.86, 0.5, 0.1, 0.5, 0.1, 0.8, -0.86, 0.8], 3, 0.0)
	for q in [[-0.6, 0.06], [-0.38, 0.31], [-0.16, 0.56], [-0.6, 0.56], [-0.16, 0.06]]:
		_c(q[0], q[1], 0.08, Color(0.75, 0.12, 0.14), 0.0)

## Gancho de abordagem: haste, três pontas curvas e a corda subindo em curva.
func _g_hook() -> void:
	_l([0.0, 0.2, -0.3, -0.3, -0.2, -0.62, 0.2, -0.86, 0.66, -0.96], Color(0.62, 0.44, 0.26), 0.07)            # corda
	_c(0.0, 0.18, 0.12, 4, 0.05)                                                                              # argola
	_p([-0.08, 0.2, 0.08, 0.2, 0.08, 0.9, -0.08, 0.9])                                                       # haste
	for s in [-1.0, 1.0]:
		_l([0.0, 0.86, s * 0.34, 0.86, s * 0.62, 0.62, s * 0.66, 0.32], 2, 0.12)
		_p([s * 0.66, 0.2, s * 0.8, 0.4, s * 0.56, 0.4], 3, 0.04)
	_l([0.0, 0.9, 0.0, 0.98], 2, 0.12)

## Bandeira negra num mastro, ondulando, com uma caveira branca.
func _g_flag() -> void:
	_p([-0.7, -1.0, -0.56, -1.0, -0.56, 1.0, -0.7, 1.0], Color(0.56, 0.36, 0.22))
	_c(-0.63, -1.02, 0.1, 4, 0.05)
	var cloth: Array = [-0.56, -0.86]
	for i in range(9):
		var x := lerpf(-0.56, 0.96, i / 8.0)
		cloth.append(x)
		cloth.append(-0.86 + sin(i / 8.0 * TAU) * 0.1)
	for i in range(9):
		var x := lerpf(0.96, -0.56, i / 8.0)
		cloth.append(x)
		cloth.append(0.14 + sin((1.0 - i / 8.0) * TAU) * 0.1)
	_p(cloth, Color(0.14, 0.12, 0.16))
	_c(0.2, -0.42, 0.2, Color(0.96, 0.94, 0.88), 0.04)
	_c(0.13, -0.44, 0.05, INK, 0.0)
	_c(0.27, -0.44, 0.05, INK, 0.0)
	_l([-0.04, -0.12, 0.44, -0.2], Color(0.96, 0.94, 0.88), 0.07)
	_l([-0.04, -0.2, 0.44, -0.12], Color(0.96, 0.94, 0.88), 0.07)

## Cabeça de cavalo de perfil (virada para a direita, silhueta de peça de xadrez), crina atrás, olho e cabresto.
func _g_horse() -> void:
	var brown := Color(0.66, 0.42, 0.24)
	var mane := Color(0.26, 0.15, 0.1)
	# crina: tufos atrás da nuca e do pescoço (desenhada antes: fica por trás)
	_p([-0.3, -0.66, -0.52, -0.5, -0.62, -0.22, -0.82, -0.02, -0.7, 0.2, -0.88, 0.42, -0.74, 0.62, -0.86, 0.9, -0.5, 0.9, -0.4, -0.2], mane)
	_p([-0.56, 0.96, -0.6, 0.5, -0.55, 0.05, -0.42, -0.36, -0.26, -0.6, -0.2, -0.98, -0.04, -0.62, 0.2, -0.5, 0.46, -0.24, 0.72, 0.02,
		0.84, 0.2, 0.8, 0.36, 0.62, 0.44, 0.4, 0.38, 0.2, 0.3, 0.06, 0.24, 0.02, 0.5, 0.16, 0.96], brown)
	_p([0.5, -0.2, 0.72, 0.02, 0.84, 0.2, 0.8, 0.36, 0.62, 0.44, 0.48, 0.4], Color(0.88, 0.74, 0.6), 0.0)     # focinho claro
	_c(0.68, 0.2, 0.05, INK, 0.0)                                              # narina
	_c(0.06, -0.3, 0.1, INK, 0.03)                                             # olho
	_c(0.09, -0.33, 0.035, Color(1, 1, 1), 0.0)
	_l([0.44, -0.24, 0.42, 0.36], 4, 0.07)                                     # cabresto
	_l([-0.3, -0.5, 0.42, -0.16], 4, 0.06)

## Cabeça de lobo atroz de perfil (virada para a direita, como o cavalo): orelhas em pé, focinho comprido, juba atrás, olho âmbar.
func _g_wolf() -> void:
	var grey := Color(0.56, 0.57, 0.62)
	var ruff := Color(0.3, 0.31, 0.36)
	var pale := Color(0.86, 0.86, 0.88)
	# juba: tufos atrás da nuca (desenhada antes: fica por trás)
	_p([-0.28, -0.5, -0.6, -0.36, -0.68, -0.08, -0.9, 0.08, -0.74, 0.3, -0.92, 0.5, -0.72, 0.66, -0.84, 0.94, -0.4, 0.94, -0.36, -0.1], ruff)
	_p([-0.56, 0.96, -0.62, 0.4, -0.56, -0.06, -0.44, -0.44, -0.36, -0.98, -0.08, -0.56, 0.1, -0.92, 0.22, -0.4, 0.4, -0.26,
		0.9, -0.04, 0.98, 0.1, 0.88, 0.22, 0.5, 0.3, 0.32, 0.46, 0.12, 0.56, 0.16, 0.96], grey)
	_p([0.38, -0.08, 0.9, -0.04, 0.98, 0.1, 0.88, 0.22, 0.5, 0.3, 0.26, 0.36, 0.28, 0.1], pale, 0.0)      # focinho claro
	_p([-0.32, -0.8, -0.14, -0.56, -0.36, -0.5], ruff, 0.0)                    # dentro das orelhas
	_p([0.08, -0.74, 0.16, -0.46, 0.0, -0.5], ruff, 0.0)
	_c(0.93, 0.05, 0.07, INK, 0.0)                                             # nariz
	_l([0.6, 0.22, 0.86, 0.2], INK, 0.04)                                      # boca
	_p([0.04, -0.24, 0.26, -0.22, 0.12, -0.12], Color(1.0, 0.72, 0.2), 0.03)   # olho âmbar, puxado
	_c(0.13, -0.2, 0.03, INK, 0.0)
	_l([0.4, -0.22, 0.4, 0.34], 4, 0.07)                                       # cabresto
	_l([-0.3, -0.42, 0.4, -0.12], 4, 0.06)

## Javali de Guerra (MVP da Campina): cabeça de perfil para a direita, crina eriçada, focinho em disco, presa branca.
func _g_boar() -> void:
	var brown := Color(0.5, 0.34, 0.22)
	var dark := Color(0.26, 0.17, 0.12)
	_p([-0.9, 0.4, -0.82, -0.2, -0.66, -0.56, -0.44, -0.78, -0.3, -0.62, -0.12, -0.84, 0.0, -0.6, 0.2, -0.7, 0.2, -0.4], dark)     # crina
	_p([-0.86, 0.86, -0.84, 0.0, -0.5, -0.44, -0.04, -0.52, 0.4, -0.3, 0.74, -0.06, 0.9, 0.2, 0.86, 0.5, 0.5, 0.62, 0.0, 0.7, -0.3, 0.9], brown)
	_p([-0.4, -0.5, -0.24, -0.86, -0.1, -0.46], brown)                             # orelha
	_c(0.84, 0.32, 0.16, Color(0.82, 0.56, 0.5))                                    # focinho
	_c(0.84, 0.28, 0.04, INK, 0.0)
	_c(0.9, 0.38, 0.04, INK, 0.0)
	_p([0.5, 0.5, 0.66, 0.06, 0.62, 0.52], Color(1.0, 0.96, 0.86), 0.04)           # presa
	_c(0.18, -0.18, 0.08, INK, 0.03)
	_c(0.2, -0.2, 0.03, Color(1, 1, 1), 0.0)

## Alce do Bosque (MVP da Floresta): cabeça longa de perfil com a galhada larga em pá.
func _g_elk() -> void:
	var brown := Color(0.56, 0.4, 0.26)
	var horn := Color(0.9, 0.82, 0.64)
	_p([-0.62, -0.5, -0.9, -0.82, -0.66, -0.96, -0.5, -0.72, -0.34, -0.98, -0.16, -0.78, -0.24, -0.5], horn, 0.05)     # galhada atrás
	_p([-0.1, -0.5, -0.04, -0.86, 0.14, -0.98, 0.22, -0.74, 0.4, -0.94, 0.52, -0.7, 0.2, -0.42], horn, 0.05)           # galhada da frente
	_p([-0.6, 0.96, -0.66, 0.2, -0.46, -0.38, -0.08, -0.46, 0.3, -0.2, 0.86, 0.1, 0.96, 0.34, 0.84, 0.52, 0.36, 0.5, 0.06, 0.66, 0.0, 0.96], brown)
	_p([0.62, 0.06, 0.96, 0.34, 0.84, 0.52, 0.56, 0.46], Color(0.4, 0.28, 0.2), 0.0)     # focinho escuro
	_c(0.9, 0.3, 0.045, INK, 0.0)
	_c(0.04, -0.2, 0.08, INK, 0.03)
	_c(0.06, -0.22, 0.03, Color(1, 1, 1), 0.0)
	_p([0.1, 0.62, 0.2, 0.96, 0.32, 0.6], brown, 0.04)                            # barbela

## Lagarto das Ruínas (MVP das Ruínas): cabeça chata e comprida, crista de espinhos, olho amarelo de fenda.
func _g_lizard() -> void:
	var green := Color(0.44, 0.56, 0.32)
	var belly := Color(0.8, 0.76, 0.52)
	for k in range(4):
		var x := -0.8 + k * 0.32
		_p([x, -0.16, x + 0.12, -0.6 + k * 0.08, x + 0.24, -0.16], Color(0.6, 0.36, 0.26), 0.04)     # crista
	_p([-0.94, 0.7, -0.9, -0.16, -0.2, -0.3, 0.5, -0.14, 0.96, 0.08, 0.96, 0.3, 0.5, 0.42, -0.2, 0.5, -0.5, 0.86], green)
	_p([-0.1, 0.36, 0.5, 0.3, 0.92, 0.26, 0.5, 0.44, -0.2, 0.5], belly, 0.0)
	_l([0.0, 0.24, 0.9, 0.2], INK, 0.03)                                          # boca
	_c(0.2, -0.06, 0.11, Color(1.0, 0.82, 0.2), 0.03)
	_l([0.2, -0.14, 0.2, 0.02], INK, 0.04)
	_c(0.86, 0.04, 0.03, INK, 0.0)

## Rinoceronte Couraçado (MVP das Estepes): cabeçorra cinza, chifre grande no focinho, placa de couro na testa.
func _g_rhino() -> void:
	var grey := Color(0.56, 0.54, 0.52)
	var plate := Color(0.4, 0.38, 0.36)
	_p([-0.92, 0.9, -0.94, -0.1, -0.6, -0.5, -0.1, -0.56, 0.4, -0.3, 0.78, 0.0, 0.96, 0.4, 0.8, 0.7, 0.2, 0.8, -0.3, 0.96], grey)
	_p([0.5, -0.12, 0.62, -0.92, 0.84, -0.04], Color(0.9, 0.86, 0.76), 0.05)        # chifre
	_p([0.2, -0.36, 0.3, -0.64, 0.44, -0.3], Color(0.86, 0.82, 0.72), 0.04)         # chifre menor
	_p([-0.62, -0.44, -0.16, -0.54, 0.18, -0.34, -0.2, -0.12, -0.7, -0.08], plate, 0.04)     # placa
	_p([-0.66, -0.48, -0.56, -0.86, -0.4, -0.5], grey)                               # orelha
	_c(-0.08, -0.02, 0.07, INK, 0.03)
	_c(0.9, 0.5, 0.04, INK, 0.0)

## Lobo de Ferro Couraçado (MVP do Kharzun): o lobo atroz com elmo de ferro na testa e rebites.
func _g_iron_wolf() -> void:
	_g_wolf()
	var steel := Color(0.7, 0.72, 0.78)
	_p([-0.42, -0.42, -0.06, -0.6, 0.38, -0.3, 0.6, -0.06, 0.2, -0.04, -0.3, -0.14], steel, 0.05)
	for q in [[-0.24, -0.34], [0.08, -0.4], [0.36, -0.2]]:
		_c(q[0], q[1], 0.04, Color(0.4, 0.42, 0.48), 0.0)
	_l([-0.3, -0.14, 0.2, -0.04], Color(1.0, 0.8, 0.3), 0.04)                        # filete dourado

## Gamo de Porcelana (MVP de Lumeria): cabeça branca de perfil, galhada fina dourada, lágrima azul sob o olho.
func _g_stag() -> void:
	var white := Color(0.95, 0.93, 0.9)
	var gold := Color(1.0, 0.8, 0.36)
	_l([-0.3, -0.46, -0.44, -0.96], gold, 0.05)
	_l([-0.4, -0.76, -0.7, -0.9], gold, 0.04)
	_l([-0.36, -0.62, -0.12, -0.92], gold, 0.04)
	_l([0.0, -0.46, 0.06, -0.96], gold, 0.05)
	_l([0.04, -0.74, 0.34, -0.88], gold, 0.04)
	_p([-0.56, 0.96, -0.6, 0.3, -0.42, -0.36, -0.06, -0.44, 0.3, -0.22, 0.86, 0.1, 0.94, 0.3, 0.8, 0.44, 0.3, 0.4, 0.06, 0.6, 0.04, 0.96], white)
	_c(0.9, 0.24, 0.045, INK, 0.0)
	_p([0.0, -0.2, 0.2, -0.24, 0.1, -0.1], INK, 0.03)
	_p([0.08, -0.06, 0.14, 0.12, 0.02, 0.12], Color(0.4, 0.7, 1.0), 0.0)            # lágrima

## Escaravelho de Âmbar (raide do Ato IV): besouro de cima, élitros com costura, chifre curvo e bolsa de âmbar.
func _g_scarab() -> void:
	var shell := Color(0.42, 0.5, 0.34)
	var amber := Color(1.0, 0.74, 0.3)
	for side in [-1.0, 1.0]:
		for y in [-0.06, 0.26, 0.56]:
			_l([side * 0.5, y, side * 0.96, y + 0.18, side * 0.98, y + 0.32], INK, 0.07)
	_p([0.0, -0.26, 0.6, -0.14, 0.72, 0.36, 0.48, 0.9, 0.0, 0.98, -0.48, 0.9, -0.72, 0.36, -0.6, -0.14], shell)
	_l([0.0, -0.22, 0.0, 0.96], INK, 0.05)
	_c(0.0, -0.42, 0.26, shell)
	_p([-0.12, -0.58, 0.12, -0.58, 0.3, -0.86, 0.22, -1.0, 0.08, -0.82], amber, 0.04)
	_l([-0.16, -0.6, -0.4, -0.92], INK, 0.04)
	_c(-0.3, 0.42, 0.12, amber, 0.0)
	_c(0.3, 0.42, 0.12, amber, 0.0)

## Leão de Brasa (raide do Ato V): cabeça de frente, juba em mechas com pontas de brasa e placa de bronze na testa.
func _g_lion() -> void:
	var mane := Color(0.56, 0.34, 0.2)
	var ember := Color(1.0, 0.74, 0.3)
	var face := Color(0.86, 0.66, 0.42)
	var bronze := Color(0.7, 0.52, 0.3)
	for k in range(12):
		var t := TAU * k / 12.0
		var tip := Vector2(cos(t), sin(t)) * 0.98
		var l := Vector2(cos(t - 0.5), sin(t - 0.5)) * 0.62
		var r := Vector2(cos(t + 0.5), sin(t + 0.5)) * 0.62
		_p([l.x, l.y, tip.x, tip.y, r.x, r.y], mane, 0.04)
		_c(tip.x * 0.84, tip.y * 0.84, 0.08, ember, 0.0)
	_c(0.0, 0.04, 0.56, face)
	_c(-0.4, -0.42, 0.14, face)
	_c(0.4, -0.42, 0.14, face)
	_p([-0.22, -0.4, 0.22, -0.4, 0.12, -0.14, -0.12, -0.14], bronze, 0.03)
	_c(-0.2, 0.0, 0.06, INK, 0.0)
	_c(0.2, 0.0, 0.06, INK, 0.0)
	_p([-0.12, 0.2, 0.12, 0.2, 0.0, 0.32], INK, 0.0)
	_c(0.0, 0.4, 0.16, face)

## Corcel de Bronze (raide do Ato V): a cabeça do cavalo em chapa de bronze, crina de lâminas quebradas, olho e narina de brasa.
func _g_steed() -> void:
	var bronze := Color(0.7, 0.52, 0.3)
	var dark := Color(0.36, 0.28, 0.22)
	var iron := Color(0.72, 0.72, 0.74)
	var ember := Color(1.0, 0.62, 0.26)
	for k in range(5):                                                         # crina: lâminas curtas atrás da nuca (por trás)
		var y := -0.62 + k * 0.34
		_p([-0.42 - k * 0.04, y - 0.1, -0.9 - k * 0.02, y + 0.02, -0.46 - k * 0.04, y + 0.18], iron if k % 2 else Color(0.86, 0.7, 0.4), 0.04)
	_p([-0.56, 0.96, -0.6, 0.5, -0.55, 0.05, -0.42, -0.36, -0.26, -0.6, -0.2, -0.98, -0.04, -0.62, 0.2, -0.5, 0.46, -0.24, 0.72, 0.02,
		0.84, 0.2, 0.8, 0.36, 0.62, 0.44, 0.4, 0.38, 0.2, 0.3, 0.06, 0.24, 0.02, 0.5, 0.16, 0.96], bronze)
	_p([0.46, -0.22, 0.72, 0.02, 0.84, 0.2, 0.8, 0.36, 0.62, 0.44, 0.44, 0.4], dark, 0.0)        # focinho de chapa escura
	_p([-0.14, -0.5, 0.36, -0.28, 0.3, -0.12, -0.18, -0.3], Color(0.86, 0.68, 0.4), 0.03)     # testeira
	_l([-0.5, 0.2, 0.1, 0.36], dark, 0.05)                                     # junta das chapas do pescoço
	_l([-0.52, 0.56, 0.12, 0.7], dark, 0.05)
	_c(0.68, 0.2, 0.055, ember, 0.0)                                           # narina acesa
	_p([-0.02, -0.34, 0.2, -0.3, 0.02, -0.24], ember, 0.03)                    # olho em fenda de brasa

## Esquiva (Shift): bota inclinada para a frente com asinha no calcanhar e três rastros de vento atrás (desenho próprio).
func _g_dash() -> void:
	_l([-0.98, -0.34, -0.5, -0.34], 4, 0.08)                                    # rastros (atrás, à esquerda)
	_l([-0.98, 0.06, -0.36, 0.06], 4, 0.08)
	_l([-0.9, 0.46, -0.48, 0.46], 4, 0.08)
	_p([-0.22, -0.84, 0.4, -0.84, 0.44, 0.1, 0.92, 0.36, 0.98, 0.84, -0.26, 0.84])
	_p([-0.26, 0.6, 0.98, 0.6, 0.98, 0.84, -0.26, 0.84], 3, 0.04)              # sola
	_l([-0.22, -0.62, 0.4, -0.62], 4, 0.06)                                     # punho da bota
	_p([-0.2, -0.42, -0.66, -0.78, -0.52, -0.46, -0.74, -0.38, -0.5, -0.2, -0.2, -0.16], Color(0.94, 0.97, 1.0), 0.05)     # asinha

## Volta à cidade: portal em arco de pedra com redemoinho de luz dentro e degrau embaixo (desenho próprio).
func _g_portal() -> void:
	var arch: Array = [-0.7, 0.86]
	arch.append_array(_arc_pts(0.0, -0.12, 0.7, PI, TAU, 18))
	arch.append_array([0.7, 0.86, 0.44, 0.86])
	var inner := _arc_pts(0.0, -0.12, 0.44, TAU, PI, 14)
	arch.append_array(inner)
	arch.append_array([-0.44, 0.86])
	_p(arch, 2)
	var hole: Array = [-0.44, 0.86]
	hole.append_array(_arc_pts(0.0, -0.12, 0.44, PI, TAU, 14))
	hole.append_array([0.44, 0.86])
	_p(hole, Color(0.12, 0.16, 0.42), 0.0)
	if not _shadow:
		for k in range(3):                                                     # redemoinho: três braços em espiral
			var pts := PackedVector2Array()
			for i in range(22):
				var t := i / 21.0
				var a := TAU * k / 3.0 + t * 4.2
				var rr := lerpf(0.36, 0.03, t)
				pts.append(Vector2(cos(a) * rr * _ox, 0.28 + sin(a) * rr * 1.25))
			_canvas.draw_polyline(pts, Color(_t[4], 0.95), 0.07, true)
		_canvas.draw_circle(Vector2(0, 0.28), 0.09, Color(1, 1, 0.9))
	_c(0.0, -0.7, 0.1, 4, 0.05)                                                # pedra-chave
	_p([-0.92, 0.86, 0.92, 0.86, 0.84, 1.02, -0.84, 1.02], 3)                  # degrau

# --- serviços de NPC (SERVICE_ICONS) ---
func _g_coin() -> void:
	_c(-0.36, -0.3, 0.5, 3)
	_c(0.16, 0.16, 0.7)
	_garc(_v([0.16, 0.16])[0], 0.48, 40, INK, 0.06)
	_p([0.08, -0.2, 0.24, -0.2, 0.24, 0.52, 0.08, 0.52], 3, 0.0)

## Martelo de leilão: cabeça deitada em diagonal, cabo para baixo à direita, bloco de som embaixo.
func _g_gavel() -> void:
	_p([-0.95, 0.66, 0.35, 0.66, 0.35, 0.94, -0.95, 0.94], Color(0.5, 0.33, 0.2))          # bloco
	_p([-0.95, 0.66, 0.35, 0.66, 0.35, 0.74, -0.95, 0.74], 3, 0.0)
	_p(_turn([-0.06, -0.05, 0.06, -0.05, 0.06, 1.15, -0.06, 1.15], -0.75, Vector2(-0.12, -0.42)), Color(0.55, 0.36, 0.22))   # cabo
	_p(_turn([-0.55, -0.24, 0.55, -0.24, 0.55, 0.24, -0.55, 0.24], -0.75, Vector2(-0.12, -0.42)))                         # cabeça
	for s: float in [-1.0, 1.0]:                                                                                          # aros das pontas
		var x0 := 0.38 * s
		var x1 := 0.55 * s
		_p(_turn([x0, -0.27, x1, -0.27, x1, 0.27, x0, 0.27], -0.75, Vector2(-0.12, -0.42)), 3, 0.05)
	_p(_turn([-0.38, -0.24, 0.38, -0.24, 0.38, -0.1, -0.38, -0.1], -0.75, Vector2(-0.12, -0.42)), 4, 0.0)               # brilho

## Gira os pontos [x, y, ...] por `ang` e leva para `at` (desenho de peça inclinada).
func _turn(a: Array, ang: float, at: Vector2) -> Array:
	var out: Array = []
	for i in range(0, a.size(), 2):
		var v := Vector2(float(a[i]), float(a[i + 1])).rotated(ang) + at
		out.append_array([v.x, v.y])
	return out

func _g_anvil() -> void:
	_p([-1.0, -0.42, -0.45, -0.58, 0.82, -0.58, 0.82, -0.18, 0.36, -0.06, 0.28, 0.34, 0.66, 0.58, 0.66, 0.8, -0.56, 0.8, -0.56, 0.58, -0.18, 0.34, -0.26, -0.06, -0.56, -0.2])
	_p([-0.45, -0.58, 0.82, -0.58, 0.82, -0.44, -0.5, -0.44], 4, 0.0)

func _g_flask() -> void:
	_p([-0.17, -0.82, 0.17, -0.82, 0.17, -0.22, -0.17, -0.22], 2)
	_c(0.0, 0.34, 0.64)
	_c(0.0, 0.44, 0.48, 3, 0.0)
	_p([-0.25, -1.02, 0.25, -1.02, 0.25, -0.8, -0.25, -0.8], Color(0.55, 0.36, 0.2))

func _g_chest() -> void:
	var lid: Array = [-0.88, -0.1]
	for k in range(9):
		var a := PI + PI * k / 8.0
		lid.append(cos(a) * 0.88); lid.append(-0.1 + sin(a) * 0.5)
	_p(lid, Color(0.62, 0.4, 0.2))
	_p([-0.88, -0.1, 0.88, -0.1, 0.88, 0.78, -0.88, 0.78], Color(0.55, 0.34, 0.16))
	_p([-0.88, -0.1, 0.88, -0.1, 0.88, 0.06, -0.88, 0.06], 2, 0.0)
	_p([-0.18, -0.12, 0.18, -0.12, 0.18, 0.32, -0.18, 0.32], 2)

func _g_book() -> void:
	_p([-0.98, -0.62, -0.04, -0.46, -0.04, 0.78, -0.98, 0.6])
	_p([0.98, -0.62, 0.04, -0.46, 0.04, 0.78, 0.98, 0.6])
	for y in [-0.2, 0.1, 0.4]:
		_l([-0.8, y - 0.1, -0.22, y], 3, 0.05)
		_l([0.8, y - 0.1, 0.22, y], 3, 0.05)

func _g_scroll() -> void:
	_p([-0.56, -0.7, 0.56, -0.7, 0.56, 0.7, -0.56, 0.7])
	_p([-0.74, -0.92, 0.74, -0.92, 0.74, -0.66, -0.74, -0.66], Color(0.55, 0.36, 0.2))
	_p([-0.74, 0.66, 0.74, 0.66, 0.74, 0.92, -0.74, 0.92], Color(0.55, 0.36, 0.2))
	for y in [-0.36, -0.06, 0.24]:
		_l([-0.36, y, 0.36, y], 3, 0.06)

func _g_gem() -> void:
	_p([-0.86, -0.28, -0.46, -0.74, 0.46, -0.74, 0.86, -0.28, 0.0, 0.92])
	_p([-0.46, -0.74, 0.0, -0.74, -0.3, -0.28, -0.86, -0.28], 4, 0.0)
	_l([-0.86, -0.28, 0.86, -0.28], 3, 0.05)
	_l([-0.3, -0.28, 0.0, 0.92], 3, 0.04)
	_l([0.3, -0.28, 0.0, 0.92], 3, 0.04)

## Lapidário: gema menor embaixo e um cinzel inclinado batendo nela.
func _g_chisel_gem() -> void:
	_p([-0.72, 0.1, -0.4, -0.16, 0.4, -0.16, 0.72, 0.1, 0.0, 0.94])
	_p([-0.4, -0.16, 0.0, -0.16, -0.24, 0.1, -0.72, 0.1], 4, 0.0)
	_l([-0.72, 0.1, 0.72, 0.1], 3, 0.05)
	_l([-0.24, 0.1, 0.0, 0.94], 3, 0.04)
	_l([0.24, 0.1, 0.0, 0.94], 3, 0.04)
	_p(_turn([-0.07, -0.55, 0.07, -0.55, 0.07, 0.3, -0.07, 0.3], 0.7, Vector2(0.45, -0.62)), Color(0.55, 0.36, 0.22))     # cabo
	_p(_turn([-0.05, 0.3, 0.05, 0.3, 0.0, 0.5, ], 0.7, Vector2(0.45, -0.62)), Color(0.8, 0.82, 0.86))                     # ponta

# --- Berserker: um símbolo próprio por skill (pedido 2026-12-05: nada de duas skills da classe com o mesmo símbolo) ---
## Peças reaproveitáveis: _axe_at/_fist_at/_sword_at (a peça de sempre, escalada e girada), _slash (corte em crescente),
## _star_at (estrela/estouro), _drop_shape (gota), _bez (curva). Mesma espessura e contorno dos outros símbolos.

func _star_at(c: Vector2, r0: float, r1: float, n: int, col: Variant = 2, w: float = 0.05, rot: float = 0.0) -> void:
	var a: Array = []
	for i in range(n * 2):
		var r := r0 if i % 2 == 0 else r1
		var t := rot - PI * 0.5 + i * PI / n
		a.append_array([c.x + cos(t) * r, c.y + sin(t) * r])
	_p(a, col, w)

## Gota com a ponta para cima; `s` = raio da barriga, `c` = centro dela.
func _drop_shape(c: Vector2, s: float, col: Variant, w: float = 0.05) -> void:
	var a: Array = [c.x, c.y - 2.0 * s]
	for i in range(19):
		var t := PI * 0.5 + (i - 9) * PI * 0.08
		a.append_array([c.x + cos(t) * s, c.y + sin(t) * s])
	_p(a, col, w)

## Corte em crescente de `a` a `b`: barriga `bulge` para a esquerda da direção, espessura `w` no meio.
func _slash(a: Vector2, b: Vector2, bulge: float, w: float, col: Variant = 2) -> void:
	var d := b - a
	var n := Vector2(-d.y, d.x).normalized()
	var pts: Array = []
	for i in range(13):
		var t := i / 12.0
		var p := a + d * t + n * sin(t * PI) * bulge
		pts.append_array([p.x, p.y])
	for i in range(1, 12):
		var t := 1.0 - i / 12.0
		var p := a + d * t + n * sin(t * PI) * (bulge - w)
		pts.append_array([p.x, p.y])
	_p(pts, col, 0.05)

func _bez(p0: Vector2, c: Vector2, p1: Vector2, t: float) -> Vector2:
	return p0.lerp(c, t).lerp(c.lerp(p1, t), t)

func _ellipse(c: Vector2, rx: float, ry: float, n: int = 24) -> Array:
	var a: Array = []
	for i in range(n):
		var t := TAU * i / n
		a.append_array([c.x + cos(t) * rx, c.y + sin(t) * ry])
	return a

## Ponta de seta no fim de um arco (centro c, raio r, ângulo a, sentido +1/-1).
func _arc_head(c: Vector2, r: float, a: float, sgn: float, col: Variant = 2, size: float = 0.24) -> void:
	var tip := c + Vector2.from_angle(a + sgn * 0.32) * r
	var b0 := c + Vector2.from_angle(a) * (r - size)
	var b1 := c + Vector2.from_angle(a) * (r + size)
	_p([tip.x, tip.y, b0.x, b0.y, b1.x, b1.y], col, 0.05)

## Socos Repetidos: dois punhos em fila, o de trás menor, riscos de velocidade.
func _g_fist_rush() -> void:
	var d := Vector2(0.72, -0.7).normalized()
	var nrm := Vector2(-d.y, d.x)
	for k: float in [-1.0, 1.0]:
		var p0 := Vector2(-0.3, 0.3) - d * 0.32 + nrm * (k * 0.42)
		var p1 := p0 - d * 0.42
		_l([p0.x, p0.y, p1.x, p1.y], 4, 0.08)
	_fist_at(0.52, 0.8, Vector2(-0.34, 0.36))
	_fist_at(0.7, 0.8, Vector2(0.28, -0.24))

## Cem Punhos: três punhos grandes para fora em roda (antes cinco pequenos com estouro: miúdo na barra).
func _g_fist_ring() -> void:
	for k in range(3):
		var a := TAU * k / 3.0 - PI * 0.5
		_fist_at(0.56, a + PI * 0.5, Vector2.from_angle(a) * 0.5)

## Pegada de Titã: mão fechada em volta de um cabo grosso, riscos de força.
func _g_titan_grip() -> void:
	for q in [[-0.5, -0.62, -0.82, -0.9], [-0.56, -0.3, -0.94, -0.36], [0.5, 0.62, 0.82, 0.9]]:
		_l(q, 4, 0.07)
	_p([-0.12, -1.0, 0.12, -1.0, 0.12, 1.0, -0.12, 1.0], Color(0.5, 0.33, 0.2))
	_p([-0.18, -1.04, 0.18, -1.04, 0.18, -0.8, -0.18, -0.8], 4, 0.05)
	_p([-0.18, 0.8, 0.18, 0.8, 0.18, 1.04, -0.18, 1.04], 4, 0.05)
	_fist_at(0.7, -PI * 0.5, Vector2(0.12, 0.0))

## Sete Ventos: espiral de vento com sete clarões de golpe e um punho no olho.
func _g_seven_winds() -> void:
	var pts: Array = []
	for i in range(49):
		var t := i / 48.0
		var a := -PI * 0.5 + t * TAU * 1.3
		var r := lerpf(0.18, 0.94, t)
		pts.append_array([cos(a) * r, sin(a) * r])
	_l(pts, 3, 0.1)
	for k in range(7):
		var t := 0.22 + k * 0.78 / 6.0
		var a := -PI * 0.5 + t * TAU * 1.3
		var r := lerpf(0.18, 0.94, t)
		_star_at(Vector2(cos(a), sin(a)) * r, lerpf(0.13, 0.22, k / 6.0), 0.05, 4, 2, 0.04)
	_fist_at(0.4, 0.0, Vector2.ZERO)

## Decapitar: machado do carrasco cravado no cepo.
func _g_headsman_block() -> void:
	_p([-0.9, 0.56, 0.9, 0.56, 0.8, 1.02, -0.8, 1.02], Color(0.5, 0.33, 0.2))
	_p(_ellipse(Vector2(0, 0.56), 0.9, 0.17), Color(0.74, 0.54, 0.34), 0.06)
	_l(_arc_pts(0, 0.56, 0.42, 0.2, PI - 0.2, 10), Color(0.5, 0.33, 0.2), 0.03)
	_axe_at(0.98, PI - 0.5, Vector2(0.26, -0.22))
	_l([-0.7, 0.62, -0.2, 0.68], INK, 0.05)                     # fenda onde o fio entrou

## Brado do Carrasco: capuz do carrasco de boca aberta, ondas do grito dos dois lados.
func _g_hood_roar() -> void:
	for sgn in [-1.0, 1.0]:
		for r in [0.46, 0.72]:
			var a0 := 0.0 if sgn > 0 else PI
			_l(_arc_pts(sgn * 0.3, 0.0, r, a0 - 0.62, a0 + 0.62, 10), 4, 0.075)
	_p([0, -1.0, 0.28, -0.72, 0.46, -0.2, 0.48, 0.5, 0.3, 0.88, -0.3, 0.88, -0.48, 0.5, -0.46, -0.2, -0.28, -0.72], Color(0.34, 0.26, 0.32))
	for sgn in [-1.0, 1.0]:
		_p([sgn * 0.32, -0.2, sgn * 0.06, -0.08, sgn * 0.08, 0.02, sgn * 0.32, -0.06], Color(1.0, 0.42, 0.28), 0.03)
	_p(_ellipse(Vector2(0, 0.44), 0.17, 0.24, 16), INK, 0.0)

## Veredito do Carrasco: o machado grande com a coroa do juiz por cima.
func _g_verdict() -> void:
	_axe_at(0.9, 0.25, Vector2(0.16, 0.12))
	var crown := [-0.46, 0.2, -0.52, -0.3, -0.24, -0.04, 0.0, -0.4, 0.24, -0.04, 0.52, -0.3, 0.46, 0.2]
	_p(_xf(crown, 0.86, -0.28, Vector2(-0.46, -0.6)), Color(1.0, 0.8, 0.3))
	var gem: Array = _xf([0.0, 0.06], 0.86, -0.28, Vector2(-0.46, -0.6))
	_c(gem[0], gem[1], 0.08, Color(0.9, 0.15, 0.2), 0.04)

## Presas Gêmeas: duas presas curvas descendo de uma gengiva.
func _g_fangs() -> void:
	for sgn in [-1.0, 1.0]:
		var f: Array = []
		for i in range(11):
			var t := i / 10.0
			f.append_array([sgn * (0.3 + 0.4 * pow(1.0 - t, 0.7)), lerpf(-0.66, 0.98, t)])
		for i in range(1, 10):
			var t := 1.0 - i / 10.0
			f.append_array([sgn * (0.3 - 0.2 * pow(1.0 - t, 1.4)), lerpf(-0.66, 0.98, t)])
		_p(f)
	_p([-0.9, -0.96, 0.9, -0.96, 0.84, -0.56, -0.84, -0.56], Color(0.74, 0.22, 0.28))

## Bote do Tigre: pata de tigre com as garras de fora, inclinada para a frente.
func _g_claw_paw() -> void:
	var ang := 0.35
	var at := Vector2(0.0, 0.16)
	var pad: Array = _xf([0.0, 0.44], 1.0, ang, at)
	var toes := [[-0.62, -0.04], [-0.24, -0.4], [0.24, -0.4], [0.62, -0.04]]
	for q in toes:
		var p := Vector2(q[0], q[1])
		var dir := (p - Vector2(0, 0.44)).normalized()
		var side := Vector2(-dir.y, dir.x)
		var claw := [p.x + side.x * 0.14, p.y + side.y * 0.14, p.x + dir.x * 0.78 + side.x * 0.16, p.y + dir.y * 0.78 + side.y * 0.16,
			p.x - side.x * 0.14, p.y - side.y * 0.14]
		_p(_xf(claw, 1.0, ang, at), 4, 0.05)
	_c(pad[0], pad[1], 0.48)
	for q in toes:
		var t: Array = _xf([q[0], q[1]], 1.0, ang, at)
		_c(t[0], t[1], 0.21, 3)

## Tempestade de Lâminas: quatro espadas girando como cata-vento em volta de um cubo.
func _g_blade_ring() -> void:
	for k in range(4):
		var a := TAU * k / 4.0 - PI * 0.5 + 0.35
		_sword_at(0.62, a + PI * 0.5 + 0.45, Vector2.from_angle(a) * 0.42)
	_c(0, 0, 0.2, 4)

## Racha-Terra: laje de chão partida ao meio, pedras voando.
func _g_fissure() -> void:
	var rock := Color(0.62, 0.46, 0.3)
	_p([-1.0, 0.94, -0.64, 0.06, 0.64, 0.06, 1.0, 0.94], rock)
	_p([-0.16, 0.94, -0.02, 0.7, -0.16, 0.5, 0.0, 0.28, -0.08, 0.06, 0.08, 0.06, 0.1, 0.28, -0.02, 0.5, 0.12, 0.7, 0.18, 0.94], INK, 0.03)
	for q in [[-0.46, -0.36, 0.2], [0.1, -0.74, 0.16], [0.52, -0.3, 0.22]]:
		var c := Vector2(q[0], q[1])
		var r: float = q[2]
		_p([c.x - r, c.y, c.x - r * 0.3, c.y - r, c.x + r, c.y - r * 0.4, c.x + r * 0.6, c.y + r * 0.8, c.x - r * 0.5, c.y + r * 0.7], 3, 0.05)

## Fenda na Terra: punho descendo no chão, rachaduras em leque e poeira.
func _g_fist_quake() -> void:
	var rock := Color(0.62, 0.46, 0.3)
	_p([-1.0, 0.98, -0.74, 0.52, 0.74, 0.52, 1.0, 0.98], rock)
	for q in [[-0.7, 0.96], [0.0, 0.98], [0.7, 0.96]]:
		_l([0.0, 0.56, q[0], q[1]], INK, 0.05)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.66, 0.4, 0.17, 4, 0.05)
		_c(sgn * 0.86, 0.26, 0.11, 4, 0.05)
	_fist_at(0.62, PI, Vector2(0.0, -0.04))

## Sangria: duas setas girando em volta de uma gota de sangue.
func _g_blood_whirl() -> void:
	for k in range(2):
		var a0 := PI * k - 0.2
		var a1 := a0 + PI * 0.74
		_l(_arc_pts(0, 0, 0.8, a0, a1, 16), 2, 0.13)
		_arc_head(Vector2.ZERO, 0.8, a1, 1.0)
	_drop_shape(Vector2(0, 0.16), 0.36, Color(0.92, 0.14, 0.18))

## Salto Selvagem: rastro pontilhado em arco e o machado caindo na cratera.
func _g_axe_leap() -> void:
	var p0 := Vector2(-0.94, 0.8)
	var cc := Vector2(-0.6, -1.1)
	var p1 := Vector2(0.2, -0.5)
	for i in range(0, 10, 2):
		var a := _bez(p0, cc, p1, i / 10.0)
		var b := _bez(p0, cc, p1, (i + 1) / 10.0)
		_l([a.x, a.y, b.x, b.y], 4, 0.08)
	_p(_ellipse(Vector2(0.4, 0.8), 0.54, 0.16), 3, 0.06)
	_axe_at(0.78, PI + 0.5, Vector2(0.4, 0.02), true)

## Executar: machado descendo e o estouro do impacto no fio.
func _g_axe_impact() -> void:
	_star_at(Vector2(0.52, 0.42), 0.5, 0.22, 8, 4, 0.05, 0.2)
	_axe_at(0.82, 0.9, Vector2(-0.14, -0.12))

## Talho Duplo: dois cortes paralelos que sangram.
func _g_slash_marks() -> void:
	var n := Vector2(0.7, 0.7).normalized()
	for k: float in [-1.0, 1.0]:
		var off := n * (k * 0.34)
		_slash(Vector2(0.74, -0.88) + off, Vector2(-0.74, 0.88) + off, 0.28, 0.22)
	for q in [[-0.36, 0.62], [0.36, 0.76]]:
		_drop_shape(Vector2(q[0], q[1]), 0.1, Color(0.92, 0.14, 0.18), 0.04)

## Tempestade de Aço: dois machados grandes num cabo só, cabeças opostas (hélice), e dois arcos grossos do giro.
func _g_axe_ring() -> void:
	_l(_arc_pts(0, 0, 0.92, -0.3, 0.9, 10), 4, 0.1)
	_l(_arc_pts(0, 0, 0.92, PI - 0.3, PI + 0.9, 10), 4, 0.1)
	_axe_at(0.92, 0.62, Vector2.ZERO)
	_axe_at(0.92, 0.62 + PI, Vector2.ZERO)
	_c(0, 0, 0.13, 4)

## Arremesso Brutal: machado deitado girando, arcos do giro e riscos do voo.
func _g_axe_throw() -> void:
	for y in [-0.36, 0.04, 0.44]:
		_l([-1.0, y, -0.6, y], 4, 0.07)
	_l(_arc_pts(0.2, 0.0, 0.86, -2.7, -1.5, 10), 4, 0.07)
	_l(_arc_pts(0.2, 0.0, 0.86, 0.44, 1.64, 10), 4, 0.07)
	_axe_at(0.84, -1.2, Vector2(0.22, 0.04))

## Carnificina: cutelo de açougueiro pingando sangue.
func _g_cleaver() -> void:
	var ang := -0.42
	var at := Vector2(-0.04, -0.02)
	_p(_xf([0.36, -0.46, 0.98, -0.46, 0.98, -0.22, 0.36, -0.22], 1.0, ang, at), Color(0.5, 0.33, 0.2))
	_p(_xf([-0.86, -0.6, 0.38, -0.6, 0.38, 0.4, -0.7, 0.4, -0.86, 0.22], 1.0, ang, at))
	_p(_xf([-0.84, 0.18, -0.7, 0.4, 0.38, 0.4, 0.38, 0.24], 1.0, ang, at), 4, 0.0)
	var hole: Array = _xf([-0.6, -0.34], 1.0, ang, at)
	_c(hole[0], hole[1], 0.11, INK, 0.0)
	for q in [[0.62, -0.1], [0.68, -0.34]]:
		var r: Array = _xf([q[0], q[1]], 1.0, ang, at)
		_c(r[0], r[1], 0.05, 4, 0.03)
	for q in [[-0.34, 0.74, 0.11], [0.12, 0.6, 0.08]]:
		_drop_shape(Vector2(q[0], q[1]), q[2], Color(0.92, 0.14, 0.18), 0.04)

## Rajada Rubra: três cortes cruzados em estrela.
func _g_crescents() -> void:
	for k in range(3):
		var d := Vector2.from_angle(k * PI / 3.0 + 0.3) * 0.96
		_slash(-d, d, 0.2, 0.14)
	_c(0, 0, 0.12, Color(0.92, 0.14, 0.18), 0.04)

## Redemoinho: um machado grande dentro de uma seta que dá a volta.
func _g_spin_axe() -> void:
	_l(_arc_pts(0, 0, 0.9, -PI * 0.3, PI * 1.28, 30), 4, 0.1)
	_arc_head(Vector2.ZERO, 0.9, PI * 1.28, 1.0, 4)
	_axe_at(0.74, 0.25, Vector2(0.02, 0.04))

## Golpe Final (Gladiador): dois machados cruzados e a estrela da glória.
func _g_finale() -> void:
	_axe_at(0.8, 0.55, Vector2(0.1, 0.14))
	_axe_at(0.8, -0.55, Vector2(-0.1, 0.14), true)
	_star_at(Vector2(0, -0.78), 0.28, 0.12, 5, Color(1.0, 0.82, 0.3))

## Festim de Sangue: taça transbordando sangue.
func _g_goblet() -> void:
	var gold := Color(1.0, 0.8, 0.36)
	var blood := Color(0.86, 0.1, 0.16)
	_p([-0.56, 0.9, -0.34, 0.66, 0.34, 0.66, 0.56, 0.9], gold)
	_p([-0.1, -0.06, 0.1, -0.06, 0.1, 0.7, -0.1, 0.7], gold)
	_c(0, 0.3, 0.14, gold)
	_p(_arc_pts(0, -0.62, 0.66, 0.0, PI, 18), gold)
	_p(_ellipse(Vector2(0, -0.62), 0.6, 0.13), blood, 0.04)
	for q in [[-0.44, -0.6, -0.5, -0.24], [0.3, -0.6, 0.36, -0.36]]:
		_l([q[0], q[1], q[2], q[3]], blood, 0.08)
		_drop_shape(Vector2(q[2], q[3] + 0.12), 0.08, blood, 0.03)

## Brado da Arena: trompa de guerra curva com as ondas do som.
func _g_horn() -> void:
	var p0 := Vector2(-0.9, 0.74)
	var cc := Vector2(-0.56, -0.36)
	var p1 := Vector2(0.34, -0.36)
	var a: Array = []
	var b: Array = []
	for i in range(17):
		var t := i / 16.0
		var p := _bez(p0, cc, p1, t)
		var tg := (_bez(p0, cc, p1, minf(1.0, t + 0.02)) - _bez(p0, cc, p1, maxf(0.0, t - 0.02))).normalized()
		var n := Vector2(-tg.y, tg.x) * lerpf(0.06, 0.34, pow(t, 1.6))
		a.append_array([p.x + n.x, p.y + n.y])
		b.push_front(p.y - n.y)
		b.push_front(p.x - n.x)
	_p(a + b, Color(0.95, 0.88, 0.7))
	for t in [0.42, 0.72]:
		var p := _bez(p0, cc, p1, t)
		var tg := (_bez(p0, cc, p1, t + 0.03) - _bez(p0, cc, p1, t - 0.03)).normalized()
		var n := Vector2(-tg.y, tg.x) * lerpf(0.08, 0.36, pow(t, 1.6))
		_p([p.x + n.x - tg.x * 0.05, p.y + n.y - tg.y * 0.05, p.x + n.x + tg.x * 0.05, p.y + n.y + tg.y * 0.05,
			p.x - n.x + tg.x * 0.05, p.y - n.y + tg.y * 0.05, p.x - n.x - tg.x * 0.05, p.y - n.y - tg.y * 0.05], Color(0.5, 0.33, 0.2), 0.04)
	_p(_ellipse(p1, 0.08, 0.32, 16), INK, 0.0)
	for r in [0.34, 0.58]:
		_l(_arc_pts(p1.x, p1.y, r, -0.62, 0.62, 10), 4, 0.075)

# --- peças de símbolo composto (todas as classes) ---
func _hammer_at(s: float, ang: float, at: Vector2) -> void:
	_p(_xf([-0.08, -0.5, 0.08, -0.5, 0.08, 1.0, -0.08, 1.0], s, ang, at), Color(0.5, 0.33, 0.2))
	_p(_xf([-0.72, -0.86, 0.72, -0.86, 0.72, -0.2, -0.72, -0.2], s, ang, at))
	_p(_xf([0.1, -0.86, 0.72, -0.86, 0.72, -0.2, 0.1, -0.2], s, ang, at), 3, 0.0)
	_p(_xf([-0.14, -0.72, 0.14, -0.72, 0.14, -0.36, -0.14, -0.36], s, ang, at), 4, 0.04)

func _shield_at(s: float, ang: float, at: Vector2, col: Variant = 2) -> void:
	_p(_xf([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0, -0.42, 0.65, -0.78, 0.05, -0.78, -0.72], s, ang, at), col)
	_p(_xf([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0], s, ang, at), 3, 0.0)
	_p(_xf([-0.11, -0.6, 0.11, -0.6, 0.11, -0.2, 0.42, -0.2, 0.42, 0.02, 0.11, 0.02, 0.11, 0.56, -0.11, 0.56, -0.11, 0.02, -0.42, 0.02, -0.42, -0.2, -0.11, -0.2], s, ang, at), 4, 0.04)

## Chão que racha embaixo (laje, rachaduras em leque, poeira dos lados): base dos golpes no chão.
func _quake_base(y: float = 0.52) -> void:
	var rock := Color(0.62, 0.46, 0.3)
	_p([-1.0, y + 0.46, -0.74, y, 0.74, y, 1.0, y + 0.46], rock)
	for q in [[-0.7, y + 0.44], [0.0, y + 0.46], [0.7, y + 0.44]]:
		_l([0.0, y + 0.04, q[0], q[1]], INK, 0.05)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.66, y - 0.12, 0.17, 4, 0.05)
		_c(sgn * 0.86, y - 0.26, 0.11, 4, 0.05)

## Dois arcos de giro em volta de `c` e riscos de voo à esquerda (arma arremessada).
func _thrown_marks(c: Vector2, r: float) -> void:
	for y in [-0.36, 0.04, 0.44]:
		_l([-1.0, y, -0.6, y], 4, 0.07)
	_l(_arc_pts(c.x, c.y, r, -2.7, -1.5, 10), 4, 0.07)
	_l(_arc_pts(c.x, c.y, r, 0.44, 1.64, 10), 4, 0.07)

## Raios curtos saindo de `c` entre os ângulos a0..a1.
func _rays(c: Vector2, r0: float, r1: float, n: int, a0: float = 0.0, a1: float = TAU, col: Variant = 4, w: float = 0.07) -> void:
	for i in range(n):
		var a := lerpf(a0, a1, (i + 0.5) / n)
		var d := Vector2.from_angle(a)
		_l([c.x + d.x * r0, c.y + d.y * r0, c.x + d.x * r1, c.y + d.y * r1], col, w)

# --- Paladino ---
## Estocada Sagrada: espada deitada apontando para a frente, estouro na ponta.
func _g_sword_thrust() -> void:
	_star_at(Vector2(0.8, -0.02), 0.4, 0.16, 6, 4)
	_sword_at(1.04, PI * 0.5, Vector2(-0.24, 0.0))

## Lâmina do Juízo: espada de luz descendo de ponta, raios em cima e estouro no chão.
func _g_sky_sword() -> void:
	_rays(Vector2(0, -0.6), 0.36, 0.7, 5, -PI * 0.95, -PI * 0.05)
	_star_at(Vector2(0, 0.82), 0.36, 0.14, 8, 4)
	_sword_at(0.86, PI, Vector2(0, -0.06))

## Juízo da Alvorada: montante fincado na frente do sol nascente.
func _g_sunrise_sword() -> void:
	_rays(Vector2(0, 0.42), 0.66, 1.0, 7, -PI, 0.0, 4, 0.08)
	_p(_arc_pts(0, 0.42, 0.64, PI, TAU, 16), 3)
	_p([-0.96, 0.42, 0.96, 0.42, 0.96, 0.56, -0.96, 0.56], 4, 0.05)
	_sword_at(0.9, PI, Vector2(0, -0.12))

## Golpe Solar: sol nascendo no horizonte.
func _g_sunrise() -> void:
	var a: Array = []
	for i in range(13):
		var t := PI + PI * i / 12.0
		var r := 1.0 if i % 2 == 1 else 0.62
		a.append_array([cos(t) * r, 0.36 + sin(t) * r])
	_p(a, 3)
	_p(_arc_pts(0, 0.36, 0.5, PI, TAU, 16), 2)
	_p([-0.98, 0.36, 0.98, 0.36, 0.98, 0.54, -0.98, 0.54], 4, 0.05)
	_p([-0.7, 0.66, 0.7, 0.66, 0.7, 0.78, -0.7, 0.78], 4, 0.05)

## Arco Radiante: um corte largo em meia-lua com faíscas.
func _g_arc_slash() -> void:
	_slash(Vector2(0.92, 0.5), Vector2(-0.92, 0.5), 0.96, 0.34)
	for q in [[-0.66, -0.56, 0.18], [0.7, -0.5, 0.14], [0.0, 0.76, 0.16]]:
		_star_at(Vector2(q[0], q[1]), q[2], q[2] * 0.36, 4, 4, 0.04)

## Martelo da Justiça: martelo arremessado girando.
func _g_hammer_throw() -> void:
	_thrown_marks(Vector2(0.2, 0.0), 0.86)
	_hammer_at(0.78, -1.0, Vector2(0.22, 0.04))

## Martelo dos Justos: martelada no chão que racha.
func _g_hammer_quake() -> void:
	_quake_base()
	_hammer_at(0.82, PI, Vector2(0.0, -0.12))

## Martelos Abençoados: três martelos maiores em roda, cabeças para fora e cabos se cruzando no meio
## (sem arcos de giro: o anel de "em volta de si" já está atrás e dois anéis embaralhavam na barra).
func _g_hammer_orbit() -> void:
	for k in range(3):
		var a := TAU * k / 3.0 - PI * 0.5
		_hammer_at(0.62, a + PI * 0.5, Vector2.from_angle(a) * 0.38)

## Céu de Martelos: nuvem de luz soltando martelos.
func _g_hammer_sky() -> void:
	for q in [[-0.5, -0.56, 0.3], [0.5, -0.56, 0.3], [0.0, -0.74, 0.38]]:
		_c(q[0], q[1], q[2], 3)
	_c(0.0, -0.5, 0.26, 3, 0.0)
	for q in [[-0.56, 0.34, 0.44], [0.0, 0.5, 0.5], [0.56, 0.34, 0.44]]:
		_hammer_at(q[2], PI, Vector2(q[0], q[1] - 0.14))

## Muralha de Escudo: escudo-torre retangular de rebites.
func _g_tower_shield() -> void:
	var a: Array = [-0.6, 0.96, -0.6, -0.4]
	a.append_array(_arc_pts(0, -0.4, 0.6, PI, TAU, 12))
	a.append_array([0.6, 0.96])
	_p(a)
	_p([0.12, -0.98, 0.6, -0.4, 0.6, 0.96, 0.12, 0.96], 3, 0.0)
	_p([-0.12, -0.72, 0.12, -0.72, 0.12, 0.8, -0.12, 0.8], 4, 0.04)
	_c(0, 0.04, 0.2, 4, 0.05)
	for q in [[-0.42, -0.5], [0.42, -0.5], [-0.42, 0.78], [0.42, 0.78]]:
		_c(q[0], q[1], 0.06, 4, 0.03)

## Pancada de Escudo: escudo de lado batendo, estouro na frente.
func _g_shield_bash() -> void:
	_star_at(Vector2(0.62, -0.1), 0.42, 0.18, 7, 4)
	_shield_at(0.84, 0.35, Vector2(-0.12, 0.04))

## Golpe de Égide: escudo batido no chão, que racha.
func _g_shield_quake() -> void:
	_quake_base()
	_shield_at(0.7, 0.0, Vector2(0, -0.22))

## Escudo Ricochete: o escudo saltando de alvo em alvo.
func _g_shield_bounce() -> void:
	var pts := [-0.92, 0.82, -0.5, 0.0, -0.08, 0.66, 0.3, -0.12]
	_l(pts, 4, 0.08)
	for i in range(3):
		_star_at(Vector2(pts[i * 2], pts[i * 2 + 1]), 0.2, 0.08, 4, 3, 0.04)
	_shield_at(0.5, 0.4, Vector2(0.5, -0.46))

## Valor: coroa de três pontas com gemas.
func _g_crown() -> void:
	_p([-0.86, 0.6, -0.92, -0.5, -0.46, 0.0, 0.0, -0.78, 0.46, 0.0, 0.92, -0.5, 0.86, 0.6], Color(1.0, 0.8, 0.3))
	_p([-0.86, 0.46, 0.86, 0.46, 0.86, 0.74, -0.86, 0.74], Color(0.86, 0.6, 0.2))
	for q in [[-0.92, -0.5], [0.0, -0.78], [0.92, -0.5]]:
		_c(q[0], q[1], 0.11, 4, 0.04)
	_c(0, 0.22, 0.13, Color(0.9, 0.15, 0.2), 0.04)

## Onda Sagrada: três ondas em arco indo para a frente.
func _g_light_wave() -> void:
	for k in range(3):
		var r := 0.5 + k * 0.34
		_l(_arc_pts(-0.66, 0.0, r, -0.72, 0.72, 12), 2 if k != 1 else 3, 0.16)

## Aura do Bastião: torre de fortaleza com ameias e portão.
func _g_tower() -> void:
	_p([-0.5, -0.46, 0.5, -0.46, 0.56, 0.96, -0.56, 0.96])
	_p([-0.7, -0.98, -0.42, -0.98, -0.42, -0.8, -0.14, -0.8, -0.14, -0.98, 0.14, -0.98, 0.14, -0.8, 0.42, -0.8, 0.42, -0.98, 0.7, -0.98, 0.7, -0.46, -0.7, -0.46], 3)
	var door: Array = [-0.22, 0.96]
	door.append_array(_arc_pts(0, 0.56, 0.22, PI, TAU, 8))
	door.append_array([0.22, 0.96])
	_p(door, INK, 0.0)
	_p([-0.06, -0.24, 0.06, -0.24, 0.06, 0.12, -0.06, 0.12], INK, 0.0)

## Chão Sagrado: círculo de consagração com a cruz no meio.
func _g_sigil() -> void:
	_garc(Vector2.ZERO, 0.8, 40, INK, 0.3)
	_garc(Vector2.ZERO, 0.8, 40, _t[2], 0.15)
	for i in range(4):
		var d := Vector2.from_angle(i * PI * 0.5 + PI * 0.25) * 0.8
		_c(d.x, d.y, 0.12, 4, 0.05)
	_p([-0.1, -0.52, 0.1, -0.52, 0.1, -0.16, 0.38, -0.16, 0.38, 0.04, 0.1, 0.04, 0.1, 0.52, -0.1, 0.52, -0.1, 0.04, -0.38, 0.04, -0.38, -0.16, -0.1, -0.16], 3)

## Coluna da Alvorada: coluna de luz caindo do céu no chão.
func _g_pillar() -> void:
	_p(_ellipse(Vector2(0, 0.72), 0.7, 0.2), 3, 0.06)
	_p([-0.26, -1.04, 0.26, -1.04, 0.3, 0.72, -0.3, 0.72])
	_p([0.04, -1.04, 0.26, -1.04, 0.3, 0.72, 0.06, 0.72], 4, 0.0)
	_rays(Vector2(0, 0.66), 0.42, 0.78, 4, -PI * 0.92, -PI * 0.08, 4, 0.07)

## Bastião da Aurora: estandarte pendurado na trave, cruz no pano, ponta em V.
func _g_banner() -> void:
	_p([-0.06, -1.04, 0.06, -1.04, 0.06, 1.0, -0.06, 1.0], Color(0.56, 0.36, 0.22))
	_p([-0.74, -0.88, 0.74, -0.88, 0.74, -0.74, -0.74, -0.74], Color(0.56, 0.36, 0.22))
	_c(0, -1.0, 0.1, 4, 0.05)
	_p([-0.6, -0.74, 0.6, -0.74, 0.6, 0.66, 0.0, 0.36, -0.6, 0.66])
	_p([0.2, -0.74, 0.6, -0.74, 0.6, 0.66, 0.2, 0.47], 3, 0.0)
	_p([-0.08, -0.56, 0.08, -0.56, 0.08, -0.3, 0.3, -0.3, 0.3, -0.16, 0.08, -0.16, 0.08, 0.2, -0.08, 0.2, -0.08, -0.16, -0.3, -0.16, -0.3, -0.3, -0.08, -0.3], 4, 0.04)

# --- Bispo ---
## Maça de flanges (cabo para baixo quando ang = 0). Cabeça grande e cabo grosso: lê na barra (48 px).
func _mace_at(s: float, ang: float, at: Vector2) -> void:
	_p(_xf([-0.1, -0.4, 0.1, -0.4, 0.1, 0.94, -0.1, 0.94], s, ang, at), Color(0.5, 0.33, 0.2))
	_p(_xf([-0.2, 0.72, 0.2, 0.72, 0.2, 0.88, -0.2, 0.88], s, ang, at), 4, 0.05)
	for k in range(4):
		var a := k * PI * 0.5 + PI * 0.25
		var d := Vector2.from_angle(a)
		var n := Vector2(-d.y, d.x)
		var c := Vector2(0, -0.52)
		_p(_xf([c.x + n.x * 0.2, c.y + n.y * 0.2, c.x + d.x * 0.66, c.y + d.y * 0.66, c.x - n.x * 0.2, c.y - n.y * 0.2], s, ang, at), 3, 0.06)
	var hc: Array = _xf([0, -0.52], s, ang, at)
	_c(hc[0], hc[1], 0.4 * s)
	var tip: Array = _xf([0, -0.98], s, ang, at)
	_c(tip[0], tip[1], 0.12 * s, 4, 0.05)

## Martelada da Fé: maça de flanges, grande e inclinada.
func _g_mace() -> void:
	_mace_at(1.0, 0.36, Vector2(-0.04, 0.06))

## Tremor Sagrado: maça grande batida no chão.
func _g_mace_quake() -> void:
	_quake_base(0.6)
	_mace_at(0.94, PI, Vector2(0.0, -0.08))

## Salto da Fé: três riscos grossos do salto em arco e a maça grande caindo na cratera.
func _g_mace_leap() -> void:
	var p0 := Vector2(-0.96, 0.84)
	var cc := Vector2(-0.8, -0.9)
	var p1 := Vector2(-0.1, -0.6)
	for t0: float in [0.0, 0.36, 0.72]:
		var a := _bez(p0, cc, p1, t0)
		var b := _bez(p0, cc, p1, t0 + 0.2)
		_l([a.x, a.y, b.x, b.y], 4, 0.13)
	_p(_ellipse(Vector2(0.34, 0.8), 0.6, 0.18), 3, 0.06)
	_mace_at(0.9, PI + 0.42, Vector2(0.4, -0.02))

## Cúpula da Graça: cúpula de luz sobre o chão.
func _g_dome() -> void:
	_p([-0.98, 0.5, 0.98, 0.5, 0.9, 0.7, -0.9, 0.7], 3, 0.05)
	_p(_arc_pts(0, 0.5, 0.86, PI, TAU, 24))
	for rx in [0.3, 0.6]:
		var a: Array = []
		for i in range(13):
			var t := PI + PI * i / 12.0
			a.append_array([cos(t) * 0.86 * rx, 0.5 + sin(t) * 0.86])
		_l(a, 3, 0.04)
	_l(_arc_pts(0, 0.5, 0.86, PI + 0.3, PI + 1.0, 8), 4, 0.07)
	_c(0, -0.46, 0.1, 4, 0.05)

## Prece: vela acesa no castiçal, com o halo da chama.
func _g_candle() -> void:
	_rays(Vector2(0, -0.6), 0.36, 0.6, 7, -PI, 0.0)
	_p([-0.62, 0.74, 0.62, 0.74, 0.5, 0.98, -0.5, 0.98], 4, 0.06)
	_p([-0.3, -0.2, 0.3, -0.2, 0.3, 0.76, -0.3, 0.76])
	_p([0.08, -0.2, 0.3, -0.2, 0.3, 0.76, 0.08, 0.76], 3, 0.0)
	_p([-0.3, -0.2, -0.1, -0.2, -0.12, 0.12, -0.24, 0.16, -0.3, 0.06], 4, 0.0)
	_l([0.0, -0.2, 0.0, -0.34], INK, 0.04)
	_p([0.0, -0.98, 0.17, -0.62, 0.12, -0.4, 0.0, -0.33, -0.12, -0.4, -0.17, -0.62], Color(1.0, 0.75, 0.25), 0.05)
	_p([0.0, -0.76, 0.07, -0.56, 0.0, -0.44, -0.07, -0.56], Color(1.0, 0.95, 0.7), 0.0)

## Retorno: cruz ansata (vida que volta), luz em volta.
func _g_ankh() -> void:
	_rays(Vector2(0, -0.48), 0.5, 0.72, 6, -PI, 0.0)
	_garc(Vector2(0, -0.48), 0.3, 28, INK, 0.34)
	_garc(Vector2(0, -0.48), 0.3, 28, _t[2], 0.18)
	_p([-0.56, -0.12, 0.56, -0.12, 0.56, 0.08, -0.56, 0.08])
	_p([-0.11, -0.16, 0.11, -0.16, 0.2, 0.98, -0.2, 0.98])
	_p([0.0, -0.16, 0.11, -0.16, 0.2, 0.98, 0.04, 0.98], 3, 0.0)

## Santuário: fonte com a água caindo dos dois lados.
func _g_fountain() -> void:
	for sgn in [-1.0, 1.0]:
		var a0: float = PI + 0.3 if sgn > 0 else -0.3
		var a1: float = TAU + 0.7 if sgn > 0 else -PI - 0.7
		_l(_arc_pts(sgn * 0.42, -0.2, 0.42, a0, a1, 12), 4, 0.07)
	_p([-0.9, 0.5, 0.9, 0.5, 0.7, 0.96, -0.7, 0.96], 3)
	_p(_ellipse(Vector2(0, 0.5), 0.9, 0.14), 4, 0.05)
	_p([-0.1, -0.3, 0.1, -0.3, 0.14, 0.5, -0.14, 0.5])
	_p([-0.5, -0.36, 0.5, -0.36, 0.3, -0.16, -0.3, -0.16], 3)
	_drop_shape(Vector2(0, -0.56), 0.14, 4, 0.04)

## Luz Protetora: escudo com um coração no lugar da cruz.
func _g_shield_heart() -> void:
	_p([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0, -0.42, 0.65, -0.78, 0.05, -0.78, -0.72])
	_p([0, -0.95, 0.78, -0.72, 0.78, 0.05, 0.42, 0.65, 0, 1.0], 3, 0.0)
	_p(_xf([0, 0.98, -0.82, 0.08, -0.94, -0.3, -0.8, -0.66, -0.46, -0.8, -0.14, -0.68, 0, -0.42, 0.14, -0.68, 0.46, -0.8, 0.8, -0.66, 0.94, -0.3, 0.82, 0.08], 0.46, 0.0, Vector2(0, -0.04)), Color(0.95, 0.3, 0.36), 0.05)

## Hino de Batalha: duas notas ligadas e uma onda de som.
func _g_note() -> void:
	_l(_arc_pts(0.0, 0.1, 0.96, -0.5, 0.2, 8), 4, 0.06)
	_p([-0.38, -0.66, 0.58, -0.86, 0.58, -0.62, -0.38, -0.42])
	for q in [[-0.38, 0.56, -0.66], [0.58, 0.36, -0.86]]:
		_p([q[0] - 0.08, q[2], q[0] + 0.02, q[2], q[0] + 0.02, q[1], q[0] - 0.08, q[1]])
		_p(_xf(_ellipse(Vector2.ZERO, 0.26, 0.18, 16), 1.0, -0.4, Vector2(q[0] - 0.18, q[1] + 0.02)))

## Luz Sagrada: orbe de luz voando, rastro atrás.
func _g_orb() -> void:
	for q in [[-0.24, 0.3], [0.0, 0.42], [0.24, 0.3]]:
		_l([0.2, q[0], -0.98 + q[1], q[0] * 1.5], 4, 0.08)
	_c(0.3, 0.0, 0.5, 2)
	_c(0.3, 0.0, 0.28, 4, 0.0)
	_star_at(Vector2(0.62, -0.62), 0.18, 0.06, 4, 4, 0.04)

# --- Druida ---
## Forma de Urso: cabeça de urso de frente.
func _g_bear() -> void:
	var brown := Color(0.5, 0.34, 0.22)
	var pale := Color(0.84, 0.7, 0.54)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.54, -0.6, 0.26, brown)
		_c(sgn * 0.54, -0.6, 0.12, Color(0.3, 0.2, 0.14), 0.0)
	_c(0, 0.02, 0.72, brown)
	_c(0, 0.3, 0.34, pale)
	_p([-0.13, 0.14, 0.13, 0.14, 0.0, 0.28], INK, 0.03)
	_l([0.0, 0.28, 0.0, 0.42, -0.1, 0.48], INK, 0.03)
	_l([0.0, 0.42, 0.1, 0.48], INK, 0.03)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.27, -0.14, 0.08, INK, 0.0)

## Colosso Primevo: o urso rugindo, ondas do urro.
func _g_bear_roar() -> void:
	for r in [0.34, 0.56]:
		_l(_arc_pts(0.52, 0.06, r, -0.7, 0.7, 10), 4, 0.075)
	_sub_glyph("bear", Vector2(-0.14, 0.06), 0.86)
	_p(_ellipse(Vector2(-0.14, 0.42), 0.15, 0.13, 14), INK, 0.0)

## Pele de Carvalho: bolota com o chapéu riscado e uma folha.
func _g_acorn() -> void:
	_sub_glyph("leaf", Vector2(0.54, -0.5), 0.42, 0.9)
	_p(_ellipse(Vector2(0, 0.24), 0.56, 0.66), Color(0.78, 0.56, 0.32))
	_p(_arc_pts(0, -0.18, 0.72, PI, TAU, 16) + [0.72, -0.08, -0.72, -0.08], Color(0.46, 0.3, 0.18))
	for x in [-0.4, -0.1, 0.2, 0.5]:
		_l([x - 0.12, -0.62, x + 0.12, -0.12], Color(0.3, 0.2, 0.12), 0.03)
	_p([-0.06, -0.9, 0.06, -0.9, 0.08, -0.62, -0.08, -0.62], Color(0.46, 0.3, 0.18), 0.05)
	_c(-0.22, 0.2, 0.08, Color(1, 0.9, 0.7), 0.0)

## Crescimento Selvagem: broto de duas folhas saindo do chão.
func _g_sprout() -> void:
	_p(_arc_pts(0, 0.98, 0.86, PI, TAU, 16), Color(0.5, 0.33, 0.2))
	_l([0.0, 0.3, 0.06, -0.1, 0.0, -0.5], 3, 0.12)
	_sub_glyph("leaf", Vector2(-0.4, -0.38), 0.5, -1.0)
	_sub_glyph("leaf", Vector2(0.42, -0.58), 0.56, 1.0)
	_star_at(Vector2(-0.66, 0.16), 0.16, 0.06, 4, 4, 0.04)

## Garras da Lua Rubra: lua cheia rasgada por três garras.
func _g_moon_claws() -> void:
	_sub_glyph("moon", Vector2(0, 0), 0.92)
	for k: float in [-1.0, 0.0, 1.0]:
		var o := Vector2(0.3, 0.3) * k
		_slash(Vector2(0.62, -0.86) + o, Vector2(-0.62, 0.86) + o, 0.16, 0.12, Color(0.95, 0.3, 0.3))

## Lobo Alfa: o lobo com coroa.
func _g_alpha() -> void:
	_sub_glyph("wolf", Vector2(0.04, 0.14), 0.88)
	_sub_glyph("crown", Vector2(-0.14, -0.74), 0.38, -0.2)

## Chamar a Matilha: dois lobos lado a lado.
func _g_wolf_pair() -> void:
	_sub_glyph("wolf", Vector2(0.3, -0.12), 0.72)
	_sub_glyph("wolf", Vector2(-0.22, 0.2), 0.78)

## Lobos Espirituais: trilha de pegadas.
func _g_paw_trail() -> void:
	_sub_glyph("paw", Vector2(-0.6, 0.6), 0.4, 0.6)
	_sub_glyph("paw", Vector2(0.0, 0.04), 0.44, 0.6)
	_sub_glyph("paw", Vector2(0.58, -0.56), 0.48, 0.6)

## Raízes Ancestrais: cipó grosso e claro em uma volta só, com três folhas grandes (antes fino e escuro no fundo verde).
func _g_vine() -> void:
	var pts: Array = []
	for i in range(31):
		var t := i / 30.0
		var a := PI * 0.6 + t * TAU * 0.95
		var r := lerpf(0.82, 0.2, t)
		pts.append_array([cos(a) * r, sin(a) * r * 1.05])
	_l(pts, 2, 0.24)
	for q in [[0.66, 0.5, 2.2], [-0.72, -0.18, -1.5], [0.46, -0.52, 0.6]]:
		_sub_glyph("leaf", Vector2(q[0], q[1]), 0.46, q[2])

## Enraizar: raízes saindo do chão e se enrolando.
func _g_roots() -> void:
	var wood := Color(0.56, 0.38, 0.22)
	for q in [[-0.5, -0.36, -0.86, -0.56], [0.0, -0.9, 0.3, -0.62], [0.5, -0.4, 0.86, -0.2]]:
		_l([q[0] * 0.6, 0.56, q[0], 0.1, q[0] * 0.7 + q[2] * 0.3, q[1], q[2], q[3]], wood, 0.13)
	_p([-1.0, 0.98, -0.8, 0.5, 0.8, 0.5, 1.0, 0.98], Color(0.4, 0.28, 0.18))
	_p([-0.8, 0.5, 0.8, 0.5, 0.86, 0.62, -0.86, 0.62], 3, 0.0)

## Forma de Ent: árvore com rosto bravo na copa.
func _g_ent() -> void:
	_sub_glyph("tree", Vector2.ZERO, 1.0)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.22, -0.4, 0.09, INK, 0.0)
		_c(sgn * 0.22, -0.4, 0.04, Color(1.0, 0.9, 0.4), 0.0)
		_l([sgn * 0.08, -0.56, sgn * 0.36, -0.64], INK, 0.04)
	_p(_ellipse(Vector2(0, -0.1), 0.16, 0.08, 12), INK, 0.0)

## Coração do Bosque Ancião: árvore com um coração na copa.
func _g_heart_tree() -> void:
	_sub_glyph("tree", Vector2.ZERO, 1.0)
	_sub_glyph("heart", Vector2(0, -0.36), 0.36)

# --- Ranger ---
## Rastro pontilhado em arco que cai numa cratera à direita (salto até o ponto).
func _leap_trail() -> void:
	var p0 := Vector2(-0.94, 0.8)
	var cc := Vector2(-0.6, -1.1)
	var p1 := Vector2(0.2, -0.5)
	for i in range(0, 10, 2):
		var a := _bez(p0, cc, p1, i / 10.0)
		var b := _bez(p0, cc, p1, (i + 1) / 10.0)
		_l([a.x, a.y, b.x, b.y], 4, 0.08)
	_p(_ellipse(Vector2(0.4, 0.8), 0.54, 0.16), 3, 0.06)

## Riscos de voo à esquerda (o que foi lançado).
func _streaks(ys: Array = [-0.36, 0.04, 0.44], x0: float = -1.0, x1: float = -0.6) -> void:
	for y in ys:
		_l([x0, y, x1, y], 4, 0.07)

## Flecha Gélida: flecha com floco de gelo na ponta.
func _g_frost_arrow() -> void:
	_sub_glyph("arrow", Vector2(-0.12, 0.14), 0.92, 0.78)
	_sub_glyph("snowflake", Vector2(0.56, -0.56), 0.42)

## Flecha Explosiva: flecha com estouro na ponta.
func _g_bomb_arrow() -> void:
	_star_at(Vector2(0.52, -0.52), 0.48, 0.2, 8, 4)
	_sub_glyph("arrow", Vector2(-0.14, 0.14), 0.9, 0.78)

## Chuva de Flechas: flechas caindo de cima.
func _g_arrow_rain() -> void:
	for q in [[-0.52, -0.24, 0.56], [0.06, 0.12, 0.62], [0.58, -0.4, 0.5]]:
		_sub_glyph("arrow", Vector2(q[0], q[1]), q[2], PI * 0.82)
	for x in [-0.7, -0.1, 0.5]:
		_l([x, 0.9, x + 0.28, 0.9], 4, 0.06)

## Tiro Múltiplo: três flechas em leque saindo do mesmo ponto.
func _g_arrow_fan() -> void:
	for a in [-0.5, 0.5, 0.0]:
		var d := Vector2(sin(a), -cos(a))
		_sub_glyph("arrow", Vector2(0, 0.84) + d * 0.86, 0.82, a)

## Saraivada: quatro flechas em fila diagonal.
func _g_arrow_volley() -> void:
	for k in [-1.5, -0.5, 0.5, 1.5]:
		_sub_glyph("arrow", Vector2(0.28, 0.28) * k + Vector2(0.7, -0.7) * (0.06 * k), 0.6, 0.78)

## Flecha Perfurante: flecha atravessando dois anéis.
func _g_arrow_pierce() -> void:
	for q in [[-0.36, 0.36], [0.28, -0.28]]:
		_garc(Vector2(q[0], q[1]), 0.3, 24, INK, 0.24)
		_garc(Vector2(q[0], q[1]), 0.3, 24, _t[3], 0.12)
	_sub_glyph("arrow", Vector2(0.0, 0.0), 1.04, 0.78)

## Salto do Predador: rastro em arco e a lança descendo de ponta na cratera.
func _g_spear_leap() -> void:
	_leap_trail()
	_sub_glyph("spear", Vector2(0.42, 0.0), 0.78, PI + 0.4)

## Mergulho: falcão descendo em mergulho, estouro embaixo.
func _g_dive_bird() -> void:
	for q in [[0.3, -0.98, 0.7, -0.6], [0.6, -0.9, 0.98, -0.5]]:
		_l(q, 4, 0.07)
	_star_at(Vector2(-0.56, 0.62), 0.36, 0.14, 7, 4)
	_sub_glyph("bird", Vector2(0.04, -0.04), 0.78, PI - 0.7)

## Torreta de Campo: besta montada num tripé.
func _g_turret() -> void:
	var wood := Color(0.5, 0.33, 0.2)
	for q in [[-0.7, 0.96], [0.0, 1.0], [0.7, 0.96]]:
		_l([0.0, 0.1, q[0], q[1]], wood, 0.12)
	_p([-0.5, -0.24, 0.66, -0.24, 0.66, 0.08, -0.5, 0.08], wood)
	_l(_arc_pts(0.92, -0.08, 0.86, PI - 0.9, PI + 0.9, 12), 2, 0.12)
	_l([0.2, -0.86, 0.2, 0.7], 4, 0.035)
	_sub_glyph("arrow", Vector2(0.26, -0.08), 0.5, PI * 0.5)
	_c(-0.1, 0.1, 0.12, 4, 0.05)

## Olhos do Céu: olho com o falcão por cima.
func _g_eye_wing() -> void:
	_sub_glyph("eye", Vector2(0, 0.24), 0.82)
	_sub_glyph("bird", Vector2(0, -0.64), 0.38)

## Mina Explosiva: bomba redonda com pavio aceso.
func _g_bomb() -> void:
	_c(-0.06, 0.18, 0.64, Color(0.3, 0.3, 0.36))
	_c(-0.26, -0.02, 0.14, Color(0.6, 0.62, 0.7), 0.0)
	_p(_xf([-0.18, -0.12, 0.18, -0.12, 0.18, 0.12, -0.18, 0.12], 1.0, 0.7, Vector2(0.36, -0.36)), Color(0.5, 0.5, 0.56), 0.05)
	_l([0.46, -0.48, 0.62, -0.7, 0.56, -0.86], Color(0.62, 0.44, 0.26), 0.06)
	_star_at(Vector2(0.62, -0.9), 0.22, 0.08, 6, 4, 0.04)

## Laço Selvagem: pegada com um coração.
func _g_paw_heart() -> void:
	_sub_glyph("paw", Vector2(-0.12, 0.14), 0.84)
	_sub_glyph("heart", Vector2(0.58, -0.6), 0.38)

## Brados do Ranger: o grito com o elemento no canto.
func _g_shout_flame() -> void:
	_sub_glyph("shout", Vector2(-0.18, 0.14), 0.82)
	_sub_glyph("flame", Vector2(0.6, -0.6), 0.4)

func _g_shout_frost() -> void:
	_sub_glyph("shout", Vector2(-0.18, 0.14), 0.82)
	_sub_glyph("snowflake", Vector2(0.6, -0.6), 0.4)

func _g_shout_thunder() -> void:
	_sub_glyph("shout", Vector2(-0.18, 0.14), 0.82)
	_sub_glyph("bolt", Vector2(0.6, -0.6), 0.42)

## Lança Incansável: três lanças estocando em fila, riscos atrás.
func _g_spear_flurry() -> void:
	_streaks([-0.56, 0.0, 0.56], -1.0, -0.66)
	for q in [[-0.56, 0.0], [0.0, 0.2], [0.56, -0.1]]:
		_sub_glyph("spear", Vector2(q[1], q[0]), 0.6, PI * 0.5)

## Estocada Dupla: duas lanças paralelas.
func _g_spear_pair() -> void:
	for k in [-1.0, 1.0]:
		_sub_glyph("spear", Vector2(0.24 * k, 0.24 * k), 0.88, 0.78)

## Dardo de Caça: dardo voando, riscos do arremesso.
func _g_javelin() -> void:
	_streaks()
	_l(_arc_pts(0.1, 0.4, 0.9, -2.3, -0.9, 10), 4, 0.05)
	_sub_glyph("spear", Vector2(0.18, -0.02), 0.86, PI * 0.5 - 0.3)

## Tiro Certeiro: bala com um rastro comprido.
func _g_bullet() -> void:
	_streaks([-0.2, 0.0, 0.2], -1.0, -0.1)
	var a: Array = [-0.1, -0.2, 0.42, -0.2]
	a.append_array(_arc_pts(0.42, 0.0, 0.2, -PI * 0.5, PI * 0.5, 8))
	a.append_array([-0.1, 0.2])
	_p(a, Color(0.95, 0.8, 0.45))
	_p([-0.3, -0.22, -0.06, -0.22, -0.06, 0.22, -0.3, 0.22], Color(0.8, 0.55, 0.3))
	_star_at(Vector2(0.86, 0.0), 0.16, 0.06, 4, 4, 0.04)

## Armadilha Lançada: a armadilha voando em arco.
func _g_trap_throw() -> void:
	var p0 := Vector2(-0.94, 0.86)
	var cc := Vector2(-0.6, -0.7)
	var p1 := Vector2(0.0, -0.2)
	for i in range(0, 10, 2):
		var a := _bez(p0, cc, p1, i / 10.0)
		var b := _bez(p0, cc, p1, (i + 1) / 10.0)
		_l([a.x, a.y, b.x, b.y], 4, 0.08)
	_sub_glyph("trap", Vector2(0.34, 0.16), 0.74)

# --- Assassino ---
## Nuvem Tóxica: nuvem com uma caveira.
func _g_skull_cloud() -> void:
	_sub_glyph("cloud", Vector2(0, -0.14), 0.96)
	_sub_glyph("skull", Vector2(0, 0.38), 0.42)

## Leque de Facas: três facas grandes abertas em leque a partir dos cabos (sem miudeza: lê na barra).
func _g_dagger_burst() -> void:
	var s := 0.9
	for a: float in [-0.62, 0.62, 0.0]:
		var c := Vector2(0.8 * s * sin(a), 0.86 - 0.8 * s * cos(a))
		_sub_glyph("dagger", c, s, a)

## Lâmina Pestilenta: adaga com a gota de veneno.
func _g_poison_dagger() -> void:
	_sub_glyph("dagger", Vector2(-0.12, 0.1), 0.96, 0.72)
	_drop_shape(Vector2(0.56, -0.36), 0.2, Color(0.55, 0.95, 0.25))

## Estocada Rápida: adaga deitada estocando, estouro na ponta.
func _g_dagger_thrust() -> void:
	_star_at(Vector2(0.74, 0.0), 0.36, 0.14, 6, 4)
	_sub_glyph("dagger", Vector2(-0.18, 0.0), 1.04, PI * 0.5)

## Lâmina Venenosa: serpente em S com a língua de fora.
func _g_snake() -> void:
	var pts: Array = []
	for i in range(25):
		var t := i / 24.0
		pts.append_array([sin(t * TAU * 0.9) * 0.42, lerpf(0.92, -0.42, t)])
	_l(pts, 2, 0.22)
	var head: Array = _ellipse(Vector2(0.24, -0.6), 0.3, 0.22, 18)
	_p(head)
	_c(0.3, -0.66, 0.06, INK, 0.0)
	_l([0.5, -0.56, 0.72, -0.5, 0.82, -0.58], Color(0.9, 0.2, 0.25), 0.04)
	_l([0.72, -0.5, 0.82, -0.42], Color(0.9, 0.2, 0.25), 0.04)
	for i in [6, 12, 18]:
		_c(float(pts[i * 2]), float(pts[i * 2 + 1]), 0.05, 3, 0.0)

## Golpe Gêmeo: duas adagas paralelas.
func _g_dagger_pair() -> void:
	for k in [-1.0, 1.0]:
		_sub_glyph("dagger", Vector2(0.24 * k, 0.24 * k), 0.86, 0.72)

## Golpe Mortal: adaga na frente de uma lua crescente.
func _g_shadow_dagger() -> void:
	_sub_glyph("moon", Vector2(-0.22, -0.1), 0.82)
	_sub_glyph("dagger", Vector2(0.2, 0.12), 0.88, 0.72)

## Toxina Real: gota de veneno coroada.
func _g_toxin_crown() -> void:
	_sub_glyph("drop", Vector2(-0.12, 0.24), 0.74)
	_sub_glyph("crown", Vector2(0.44, -0.66), 0.4, 0.35)

## Chamado da Frota: navio de velas cheias nas ondas.
func _g_ship() -> void:
	var wood := Color(0.52, 0.34, 0.2)
	_p([-0.06, -0.98, 0.06, -0.98, 0.06, 0.4, -0.06, 0.4], wood)
	_p([-0.62, -0.84, 0.0, -0.84, 0.0, -0.1, -0.7, -0.1, -0.56, -0.48])
	_p([0.06, -0.7, 0.66, -0.66, 0.72, -0.2, 0.06, -0.16], 3)
	_p([0.06, -0.98, 0.4, -0.9, 0.06, -0.82], Color(0.14, 0.12, 0.16), 0.04)
	_p([-0.94, 0.2, 0.96, 0.2, 0.7, 0.62, -0.72, 0.62], wood)
	_p([-0.9, 0.2, 0.94, 0.2, 0.92, 0.3, -0.88, 0.3], 4, 0.0)
	for x in [-0.4, 0.0, 0.4]:
		_c(x, 0.42, 0.07, INK, 0.0)
	for x in [-0.7, 0.0, 0.7]:
		_l(_arc_pts(x, 0.98, 0.3, -PI + 0.4, -0.4, 8), 4, 0.06)

## Bordada: duas pistolas de uma vez.
func _g_pistol_pair() -> void:
	_sub_glyph("pistol", Vector2(-0.08, -0.32), 0.72, -0.1)
	_sub_glyph("pistol", Vector2(0.1, 0.34), 0.72, 0.22)

## Golpe de Mestre: duas espadas cruzadas e a estrela.
func _g_crossed_swords() -> void:
	_sub_glyph("sword", Vector2(0, 0.08), 0.96, 0.78)
	_sub_glyph("sword", Vector2(0, 0.08), 0.96, -0.78)
	_star_at(Vector2(0, -0.82), 0.24, 0.1, 5, Color(1.0, 0.82, 0.3))

## Duelo Supremo: espada atravessada aparando, o arco da guarda na frente e a faísca.
func _g_parry() -> void:
	_l(_arc_pts(0, 0.5, 1.0, -PI * 0.86, -PI * 0.14, 16), 4, 0.1)
	_star_at(Vector2(0.24, -0.5), 0.32, 0.12, 6, 4)
	_sub_glyph("sword", Vector2(-0.04, 0.14), 0.9, PI * 0.5 - 0.3)

## Lâmina Carmesim: espada com a gota de sangue.
func _g_blood_blade() -> void:
	_sub_glyph("sword", Vector2(-0.12, 0.12), 0.94, 0.72)
	_drop_shape(Vector2(0.56, -0.34), 0.2, Color(0.92, 0.14, 0.18))

## Estocada Dupla: florete deitado e dois estalos na ponta.
func _g_rapier_thrust() -> void:
	_streaks([-0.3, 0.3], -1.0, -0.66)
	_star_at(Vector2(0.84, -0.26), 0.24, 0.1, 6, 4)
	_star_at(Vector2(0.7, 0.28), 0.24, 0.1, 6, 4)
	_p([-0.3, -0.05, 0.86, -0.02, 1.0, 0.0, 0.86, 0.02, -0.3, 0.05])
	_garc(Vector2(-0.38, 0.0), 0.2, 20, INK, 0.16)
	_garc(Vector2(-0.38, 0.0), 0.2, 20, _t[4], 0.08)
	_p([-0.8, -0.07, -0.4, -0.07, -0.4, 0.07, -0.8, 0.07], Color(0.46, 0.28, 0.17))
	_c(-0.84, 0.0, 0.1, 4, 0.05)

## Expor Fraqueza: escudo rachado.
func _g_broken_shield() -> void:
	_sub_glyph("shield", Vector2.ZERO, 0.96)
	_l([0.06, -0.94, -0.12, -0.5, 0.14, -0.2, -0.1, 0.24, 0.1, 0.56, 0.0, 0.96], INK, 0.07)

# --- Elementalista ---
## Olhinhos de elemental (invocações).
func _face(c: Vector2, s: float = 1.0) -> void:
	for sgn in [-1.0, 1.0]:
		_c(c.x + sgn * 0.17 * s, c.y, 0.11 * s, Color(1, 1, 1), 0.04)
		_c(c.x + sgn * 0.17 * s, c.y + 0.02 * s, 0.05 * s, INK, 0.0)
	_l([c.x - 0.08 * s, c.y + 0.2 * s, c.x, c.y + 0.25 * s, c.x + 0.08 * s, c.y + 0.2 * s], INK, 0.035)

## Elemental de Fogo: chama com rosto.
func _g_fire_spirit() -> void:
	_sub_glyph("flame", Vector2(0, 0.02), 1.0)
	_face(Vector2(0, 0.32))

## Elemental de Gelo: cristal com rosto e lascas em volta.
func _g_ice_spirit() -> void:
	_sub_glyph("crystal", Vector2(-0.66, 0.3), 0.34, -0.4)
	_sub_glyph("crystal", Vector2(0.66, 0.3), 0.34, 0.4)
	_sub_glyph("crystal", Vector2.ZERO, 1.0)
	_face(Vector2(0, -0.14), 0.9)

## Elemental de Raio: nuvem com rosto soltando raios.
func _g_storm_spirit() -> void:
	_sub_glyph("bolt", Vector2(-0.32, 0.6), 0.42)
	_sub_glyph("bolt", Vector2(0.34, 0.62), 0.42)
	_sub_glyph("cloud", Vector2(0, -0.24), 0.92)
	_face(Vector2(0, -0.2), 1.1)

## Senhor da Tempestade: nuvem com um raio grande embaixo.
func _g_cloud_bolt() -> void:
	_sub_glyph("bolt", Vector2(0.02, 0.44), 0.6)
	_sub_glyph("cloud", Vector2(0, -0.38), 0.9)

## Granizo Trovejante: nuvem soltando pedras de gelo.
func _g_hail() -> void:
	for q in [[-0.5, 0.42, -0.4], [0.0, 0.66, 0.2], [0.5, 0.4, 0.6], [-0.2, 0.92, -0.2], [0.34, 0.9, 0.3]]:
		_sub_glyph("crystal", Vector2(q[0], q[1]), 0.24, q[2])
	_sub_glyph("cloud", Vector2(0, -0.38), 0.9)

## Nevasca: nuvem soltando flocos de neve.
func _g_snow_cloud() -> void:
	for q in [[-0.5, 0.5], [0.06, 0.74], [0.56, 0.46]]:
		_sub_glyph("snowflake", Vector2(q[0], q[1]), 0.26)
	_sub_glyph("cloud", Vector2(0, -0.38), 0.9)

## Olho da Tempestade: o olho com raios dos lados.
func _g_storm_eye() -> void:
	_sub_glyph("bolt", Vector2(-0.6, -0.56), 0.38, -0.3)
	_sub_glyph("bolt", Vector2(0.6, 0.58), 0.38, -0.3)
	_sub_glyph("eye", Vector2.ZERO, 0.92)

## Sobrecarga: núcleo carregado com raios em volta.
func _g_storm_core() -> void:
	_garc(Vector2.ZERO, 0.66, 32, INK, 0.22)
	_garc(Vector2.ZERO, 0.66, 32, _t[3], 0.1)
	for k in range(4):
		var a := TAU * k / 4.0 + PI * 0.25
		_sub_glyph("bolt", Vector2.from_angle(a) * 0.68, 0.3, a + PI * 0.5)
	_c(0, 0, 0.4)
	_c(-0.1, -0.1, 0.14, 4, 0.0)

## Campo Estático: três linhas de faísca em zigue-zague.
func _g_static() -> void:
	for y in [-0.56, 0.0, 0.56]:
		var pts: Array = []
		for i in range(9):
			pts.append_array([-0.9 + i * 0.225, y + (0.16 if i % 2 == 0 else -0.16)])
		_l(pts, 2 if y != 0.0 else 3, 0.1)
	for q in [[-0.6, -0.86], [0.66, 0.84]]:
		_star_at(Vector2(q[0], q[1]), 0.18, 0.07, 4, 4, 0.04)

## Zero Absoluto: bloco de gelo (cubo) com brilho.
func _g_ice_cube() -> void:
	_p([0, -0.9, 0.8, -0.5, 0, -0.1, -0.8, -0.5], 4)
	_p([-0.8, -0.5, 0, -0.1, 0, 0.92, -0.8, 0.52])
	_p([0, -0.1, 0.8, -0.5, 0.8, 0.52, 0, 0.92], 3)
	_l([-0.6, 0.1, -0.3, -0.06], Color(1, 1, 1), 0.05)
	_star_at(Vector2(0.4, -0.52), 0.16, 0.06, 4, Color(1, 1, 1), 0.03)

## Prisma Elemental: prisma partindo a luz em três raios.
func _g_prism() -> void:
	_l([-1.0, 0.24, -0.26, 0.0], Color(1, 1, 1), 0.08)
	for q in [[Color(1.0, 0.45, 0.2), -0.5], [Color(0.4, 0.8, 1.0), 0.0], [Color(1.0, 0.9, 0.3), 0.5]]:
		_l([0.2, 0.0, 1.0, float(q[1])], q[0], 0.09)
	_p([-0.1, -0.82, 0.56, 0.5, -0.76, 0.5])
	_p([-0.1, -0.82, 0.56, 0.5, 0.06, 0.5], 3, 0.0)

## Inverno Eterno: coroa de cristais em roda.
func _g_crystal_ring() -> void:
	for k in range(5):
		var a := TAU * k / 5.0 - PI * 0.5
		_sub_glyph("crystal", Vector2.from_angle(a) * 0.56, 0.42, a + PI * 0.5)
	_sub_glyph("snowflake", Vector2.ZERO, 0.34)

## Bola de Fogo: bola com a chama para trás.
func _g_fireball() -> void:
	_sub_glyph("flame", Vector2(-0.24, 0.24), 0.86, -2.36)
	_c(0.3, -0.3, 0.42, 2)
	_c(0.22, -0.38, 0.18, 4, 0.0)

## Muralha de Fogo: muro de pedra com chamas em cima.
func _g_fire_wall() -> void:
	for x in [-0.56, 0.0, 0.56]:
		_sub_glyph("flame", Vector2(x, -0.3), 0.5)
	_p([-0.96, 0.12, 0.96, 0.12, 0.96, 0.96, -0.96, 0.96], Color(0.5, 0.42, 0.38))
	for y in [0.4, 0.68]:
		_l([-0.96, y, 0.96, y], INK, 0.03)
	for q in [[-0.5, 0.12, 0.4], [0.2, 0.12, 0.4], [-0.16, 0.4, 0.68], [0.54, 0.4, 0.68], [-0.5, 0.68, 0.96], [0.2, 0.68, 0.96]]:
		_l([q[0], q[1], q[0], q[2]], INK, 0.03)

## Choque Térmico: chama e floco lado a lado.
func _g_fire_ice() -> void:
	_sub_glyph("flame", Vector2(-0.38, 0.08), 0.68)
	_sub_glyph("snowflake", Vector2(0.4, -0.02), 0.56)

## Chuva de Meteoros: três meteoros caindo.
func _g_meteor_shower() -> void:
	for q in [[-0.5, -0.38, 0.5], [0.1, 0.18, 0.56], [0.56, -0.52, 0.42]]:
		_sub_glyph("meteor", Vector2(q[0], q[1]), q[2])

## Estilhaçar: cristal rachado soltando lascas.
func _g_shatter() -> void:
	for q in [[-0.7, -0.5, 0.4], [0.72, -0.4, -0.6], [-0.66, 0.6, 2.4], [0.7, 0.62, -2.2]]:
		var c := Vector2(q[0], q[1])
		_p(_xf([0, -0.16, 0.1, 0.0, 0, 0.16, -0.1, 0.0], 1.0, q[2], c), 4, 0.04)
	_sub_glyph("crystal", Vector2.ZERO, 0.9)
	_l([-0.04, -0.8, 0.12, -0.36, -0.12, 0.02, 0.1, 0.4, -0.02, 0.8], INK, 0.05)
	_l([0.12, -0.36, 0.34, -0.3], INK, 0.04)
	_l([-0.12, 0.02, -0.34, 0.12], INK, 0.04)

# --- Necromante ---
## Explosão de Cadáver: estouro com ossos voando.
func _g_bone_burst() -> void:
	_star_at(Vector2.ZERO, 0.56, 0.24, 9, 4)
	for k in range(4):
		var a := TAU * k / 4.0 + PI * 0.25
		_sub_glyph("bone", Vector2.from_angle(a) * 0.6, 0.36, a + PI * 0.5)

## Maldição da Fraqueza: espada partida.
func _g_broken_sword() -> void:
	_sub_glyph("sword", Vector2(-0.1, 0.12), 0.96, 0.72)
	_l([0.06, -0.44, 0.18, -0.26, 0.12, -0.18, 0.26, -0.02], INK, 0.1)
	for q in [[0.56, -0.2], [0.42, 0.04]]:
		_p(_xf([0, -0.1, 0.07, 0.0, 0, 0.1, -0.07, 0.0], 1.0, 0.6, Vector2(q[0], q[1])), 4, 0.04)

## Podridão: poça podre soltando bolhas.
func _g_bubbles() -> void:
	_p(_ellipse(Vector2(0, 0.72), 0.86, 0.22), 3)
	for q in [[-0.34, 0.2, 0.26], [0.28, -0.22, 0.32], [-0.1, -0.72, 0.2], [0.5, 0.42, 0.14]]:
		_c(q[0], q[1], q[2])
		_c(q[0] - q[2] * 0.35, q[1] - q[2] * 0.35, q[2] * 0.3, 4, 0.0)

## Forma Demoníaca: cabeça de demônio com chifres.
func _g_demon() -> void:
	for sgn in [-1.0, 1.0]:
		_p([sgn * 0.3, -0.42, sgn * 0.62, -0.7, sgn * 0.78, -1.02, sgn * 0.86, -0.56, sgn * 0.6, -0.24], 3, 0.05)
	_p([0, -0.62, 0.5, -0.46, 0.62, -0.02, 0.44, 0.5, 0, 0.96, -0.44, 0.5, -0.62, -0.02, -0.5, -0.46])
	_p([0, -0.62, 0.5, -0.46, 0.62, -0.02, 0.44, 0.5, 0, 0.96], 3, 0.0)
	for sgn in [-1.0, 1.0]:
		_p([sgn * 0.08, -0.08, sgn * 0.4, -0.2, sgn * 0.34, -0.02], 4, 0.04)
	_p([-0.26, 0.38, 0.26, 0.38, 0.0, 0.56], INK, 0.0)
	for sgn in [-1.0, 1.0]:
		_p([sgn * 0.16, 0.38, sgn * 0.08, 0.38, sgn * 0.12, 0.5], Color(1, 1, 1), 0.0)

## Rasgar Alma: fantasma rasgado por um corte.
func _g_ghost_rend() -> void:
	_sub_glyph("ghost", Vector2(0, 0.04), 0.92)
	_slash(Vector2(0.9, -0.8), Vector2(-0.9, 0.8), 0.16, 0.14, 4)

## Garra da Cova: mão saindo do chão.
func _g_bone_hand() -> void:
	_sub_glyph("hand", Vector2(0, -0.2), 0.82)
	_quake_base(0.56)

## Colheita Sombria: almas saindo de um estouro.
func _g_soul_burst() -> void:
	_star_at(Vector2.ZERO, 0.4, 0.18, 8, 4)
	for k in range(5):
		var a := TAU * k / 5.0 - PI * 0.5
		_sub_glyph("ghost", Vector2.from_angle(a) * 0.62, 0.32, a + PI * 0.5)

## Ceifa das Almas: a foice dentro de uma seta que dá a volta.
func _g_scythe_spin() -> void:
	_l(_arc_pts(0, 0, 0.92, -PI * 0.3, PI * 1.28, 30), 4, 0.1)
	_arc_head(Vector2.ZERO, 0.92, PI * 1.28, 1.0, 4)
	_sub_glyph("scythe", Vector2(0.04, 0.04), 0.74)

## Ceifeiro Sinistro: o ceifeiro de capuz com a foice atrás.
func _g_grim() -> void:
	_sub_glyph("scythe", Vector2(0.22, -0.08), 0.92, 0.2)
	_p([0, -0.94, 0.4, -0.66, 0.6, -0.04, 0.66, 0.98, -0.66, 0.98, -0.6, -0.04, -0.4, -0.66], Color(0.22, 0.18, 0.26))
	_p(_ellipse(Vector2(0, -0.22), 0.3, 0.36, 16), INK, 0.0)
	for sgn in [-1.0, 1.0]:
		_c(sgn * 0.12, -0.26, 0.06, 4, 0.0)

## Forma de Lich: caveira coroada.
func _g_lich() -> void:
	_sub_glyph("skull", Vector2(0, 0.18), 0.82)
	_sub_glyph("crown", Vector2(0, -0.66), 0.46)

## Maré dos Mortos: onda que traz caveiras.
func _g_skull_wave() -> void:
	_slash(Vector2(0.98, 0.7), Vector2(-0.98, 0.7), 1.1, 0.42, 3)
	for q in [[-0.56, 0.4, 0.3], [0.0, 0.1, 0.36], [0.56, 0.42, 0.3]]:
		_sub_glyph("skull", Vector2(q[0], q[1]), q[2])

## Exército dos Mortos: lápide com cruz no montinho de terra.
func _g_tombstone() -> void:
	_p(_arc_pts(0, 1.0, 0.9, PI, TAU, 16), Color(0.46, 0.34, 0.24))
	var a: Array = [-0.5, 0.6, -0.5, -0.4]
	a.append_array(_arc_pts(0, -0.4, 0.5, PI, TAU, 12))
	a.append_array([0.5, 0.6])
	_p(a, Color(0.66, 0.66, 0.7))
	_p([0.1, -0.88, 0.5, -0.4, 0.5, 0.6, 0.1, 0.6], Color(0.46, 0.46, 0.52), 0.0)
	_p([-0.07, -0.58, 0.07, -0.58, 0.07, 0.1, -0.07, 0.1], INK, 0.0)
	_p([-0.26, -0.36, 0.26, -0.36, 0.26, -0.24, -0.26, -0.24], INK, 0.0)
