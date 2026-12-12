class_name CardsCatalog
extends RefCounted
## Cartas de Monstro dos Atos I-IV (GDD design/gdd/cartas.md, listas em cartas-ato1.md ... cartas-ato4.md). Números SÓ em Balance.CARD_*.

## Comuns: [monstro, encaixe, efeito, família do efeito ("" = não usa), grupo]
const COMMONS := [
	["slime", "accessory", "mp_on_kill", "", "aldara_fields"],
	["slime_blue", "head", "mp_regen_combat", "", "aldara_fields"],
	["boar", "chest", "hp_pct", "", "aldara_fields"],
	["crab", "offhand", "family_def", "beast", "crab_beach"],
	["crab_sand", "boots", "speed_pct", "", "crab_beach"],
	["crab_hermit", "chest", "def_pct", "", "crab_beach"],
	["wasp", "weapon", "proc_poison", "", "hollow_swarm"],
	["wasp_soldier", "head", "cc_resist_pct", "", "hollow_swarm"],
	["hive", "accessory", "gold_pct", "", "hollow_swarm"],
	["bear_cub", "boots", "dash_pct", "", "bears"],
	["bear", "chest", "hp_pct", "", "bears"],
	["grove_bear", "weapon", "family_dmg", "beast", "bears"],
	["wolf", "boots", "speed_pct", "", "wolf_pack"],
	["grove_wolf", "weapon", "crit", "", "wolf_pack"],
	["rot_wolf", "accessory", "xp_pct", "", "wolf_pack"],
	["zombie", "chest", "heal_taken_pct", "", "catacomb_dead"],
	["bone_recruit", "offhand", "family_def", "undead", "catacomb_dead"],
	["bone_archer", "weapon", "family_dmg", "undead", "catacomb_dead"],
	["wraith", "head", "mp_regen_combat", "", "wraiths"],
	["ghost", "boots", "evasion", "", "wraiths"],
	["rest_thaw_wraith", "weapon", "proc_slow", "", "wraiths"],
	["golem_moss", "chest", "def_pct", "", "quarry_golems"],
	["golem_stone", "offhand", "thorns", "", "quarry_golems"],
	["golem_shard", "weapon", "family_dmg", "construct", "quarry_golems"],
	["bandit_footpad", "boots", "dash_pct", "", "road_gang"],
	["bandit_thief", "accessory", "gold_pct", "", "road_gang"],
	["bandit_archer", "weapon", "crit", "", "road_gang"],
	["bandit", "weapon", "family_dmg", "humanoid", "outlaws"],
	["bandit_outlaw", "head", "cc_resist_pct", "", "outlaws"],
	["marsh_smuggler", "accessory", "xp_pct", "", "outlaws"],
	["spider", "weapon", "proc_poison", "", "spiders"],
	["marsh_spider", "boots", "evasion", "", "spiders"],
	["sap_spider", "offhand", "family_def", "insect", "spiders"],
	["trent_young", "chest", "hp_pct", "", "woken_grove"],
	["ent", "offhand", "thorns", "", "woken_grove"],
	["trent", "head", "cc_resist_pct", "", "woken_grove"],
	["elf_lynx", "boots", "speed_pct", "", "elf_beasts"],
	["griffin", "weapon", "crit", "", "elf_beasts"],
	["griffin_raider", "accessory", "mp_on_kill", "", "elf_beasts"],
	["marsh_leech", "accessory", "lifesteal", "", "marsh"],
	["bog_toad", "chest", "heal_taken_pct", "", "marsh"],
	["web_weaver", "weapon", "proc_slow", "", "marsh"],
	["shaman_shifter", "head", "mp_regen_combat", "", "grove_circle"],
	["shaman_caller", "accessory", "mp_on_kill", "", "grove_circle"],
	["elf_tender", "chest", "hp_pct", "", "grove_circle"],
	["elf_raider", "weapon", "family_dmg", "elf", "elf_scouts"],
	["elf_raider_archer", "offhand", "family_def", "elf", "elf_scouts"],
	["elf_raider_mage", "head", "cc_resist_pct", "", "elf_scouts"],
	["elf_archer", "weapon", "crit", "", "tree_guard"],
	["elf_warrior", "chest", "def_pct", "", "tree_guard"],
	["elf_sergeant", "offhand", "block", "", "tree_guard"],
	["ghoul", "weapon", "proc_slow", "", "ghouls"],
	["rot_ghoul", "accessory", "lifesteal", "", "ghouls"],
	["rest_ghoul", "head", "cc_resist_pct", "", "ghouls"],
	["larva", "accessory", "xp_pct", "", "rot"],
	["rot_zombie", "chest", "heal_taken_pct", "", "rot"],
	["rot_bear", "offhand", "family_def", "undead", "rot"],
	["skel_archer", "weapon", "family_dmg", "undead", "bone_legion"],
	["skeleton", "chest", "def_pct", "", "bone_legion"],
	["skel_guard", "offhand", "block", "", "bone_legion"],
	["rest_bones", "boots", "dash_pct", "", "masterless"],
	["rest_bone_archer", "weapon", "crit", "", "masterless"],
	["rest_lost_adept", "head", "mp_regen_combat", "", "masterless"],
	["cultist", "head", "cc_resist_pct", "", "lich_cult"],
	["citadel_adept", "accessory", "mp_on_kill", "", "lich_cult"],
	["citadel_horror", "offhand", "family_def", "undead", "lich_cult"],
	["night_digger", "boots", "speed_pct", "", "gravediggers"],
	["grave_hauler", "chest", "hp_pct", "", "gravediggers"],
	["carrion_crow", "accessory", "gold_pct", "", "gravediggers"],
	["oath_sworn", "chest", "def_pct", "", "oathsworn"],
	["oath_archer", "weapon", "family_dmg", "undead", "oathsworn"],
	["vel_shade", "boots", "evasion", "", "oathsworn"],
	["archive_copyist", "head", "xp_pct", "", "velthar_archive"],
	["archive_warden", "offhand", "family_def", "construct", "velthar_archive"],
	["ink_wraith", "weapon", "proc_slow", "", "velthar_archive"],
	# Ato II (cartas-ato2.md, G26-G31)
	["goblin_lancer", "boots", "speed_pct", "", "goblin_caves"],
	["goblin_impaler", "weapon", "family_dmg", "horde", "goblin_caves"],
	["goblin_agitator", "head", "cc_resist_pct", "", "goblin_caves"],
	["wolf_rider", "boots", "dash_pct", "", "riders"],
	["wolf_raider", "accessory", "gold_pct", "", "riders"],
	["dire_wolf_rider", "weapon", "proc_slow", "", "riders"],
	["naga_tide", "head", "mp_regen_combat", "", "broken_coast"],
	["naga_warrior", "offhand", "thorns", "", "broken_coast"],
	["orc_recruit", "chest", "hp_pct", "", "broken_coast"],
	["troll_whelp", "chest", "heal_taken_pct", "", "trolls"],
	["troll", "weapon", "regen_cut", "", "trolls"],
	["troll_thrower", "offhand", "family_def", "horde", "trolls"],
	["orc_archer", "weapon", "crit", "", "horde_archers"],
	["orc_crossbow", "offhand", "ranged_def", "", "horde_archers"],
	["orc_fire_archer", "accessory", "mp_on_kill", "", "horde_archers"],
	["dire_wolf", "boots", "evasion", "", "kharzun_slopes"],
	["goblin_assassin", "weapon", "proc_poison", "", "kharzun_slopes"],
	["lava_salamander", "chest", "def_pct", "", "kharzun_slopes"],
	# Ato III (cartas-ato3.md, G32-G35)
	["masked_reveler", "accessory", "gold_pct", "", "revelers"],
	["chorister", "offhand", "ranged_def", "", "revelers"],
	["convert", "head", "cc_resist_pct", "", "revelers"],
	["veil_dancer", "weapon", "crit", "", "parade"],
	["silk_hound", "boots", "dash_pct", "", "parade"],
	["parade_alpha", "chest", "hp_pct", "", "parade"],
	["thirsty_vine", "accessory", "lifesteal", "", "senses"],
	["living_censer", "head", "mp_regen_combat", "", "senses"],
	["vain_reflection", "boots", "evasion", "", "senses"],
	["seductress", "weapon", "family_dmg", "festim", "veiled"],
	["flayer", "chest", "def_pct", "", "veiled"],
	["veil_singer", "offhand", "family_def", "festim", "veiled"],
	# Ato IV (cartas-ato4.md, opção P, G36-G41): uma carta por ninhada; o grupo = as 3 ninhadas da família
	["gnawer_b1", "boots", "speed_pct", "", "gnawers"],
	["gnawer_b2", "chest", "def_pct", "", "gnawers"],
	["gnawer_b3", "weapon", "proc_poison", "", "gnawers"],
	["leaper_b1", "boots", "dash_pct", "", "leapers"],
	["leaper_b2", "head", "cc_resist_pct", "", "leapers"],
	["leaper_b3", "weapon", "crit", "", "leapers"],
	["sporecaster_b1", "offhand", "ranged_def", "", "sporecasters"],
	["sporecaster_b2", "head", "mp_regen_combat", "", "sporecasters"],
	["sporecaster_b3", "accessory", "mp_on_kill", "", "sporecasters"],
	["carapace_b1", "chest", "hp_pct", "", "carapaces"],
	["carapace_b2", "offhand", "thorns", "", "carapaces"],
	["carapace_b3", "weapon", "proc_slow", "", "carapaces"],
	["root_maw_b1", "chest", "heal_taken_pct", "", "root_maws"],
	["root_maw_b2", "weapon", "regen_cut", "", "root_maws"],
	["root_maw_b3", "accessory", "lifesteal", "", "root_maws"],
	["taken_farmer_b1", "accessory", "gold_pct", "", "taken_fields"],
	["taken_ox_b2", "offhand", "family_def", "swarm", "taken_fields"],
	["hive_node", "weapon", "family_dmg", "swarm", "taken_fields"],
	# Ato V (ato5 §6.6, WP3): uma carta por grau (toda carta do Ato V é da faixa de cima, o lixo começa no 56); 3 grupos de 3
	["votive_blade_g1", "weapon", "family_dmg", "votive", "votive_line"],
	["votive_blade_g2", "chest", "def_pct", "", "votive_line"],
	["tribute_altar", "accessory", "lifesteal", "", "votive_line"],
	["ember_hound_g1", "boots", "speed_pct", "", "rubro_pack"],
	["ember_hound_g2", "weapon", "crit", "", "rubro_pack"],
	["rubro_brute_g1", "chest", "hp_pct", "", "rubro_pack"],
	["rubro_brute_g2", "head", "cc_resist_pct", "", "bronze_forges"],
	["votive_molten_g1", "offhand", "ranged_def", "", "bronze_forges"],
	["votive_molten_g2", "accessory", "heal_taken_pct", "", "bronze_forges"],
	# Masmorras Temáticas (P4): 6 comuns por masmorra em 2 grupos de 3 (D7); os outros 2 notáveis viram núcleo (lista CORES)
	["tdg_frost_monk", "chest", "hp_pct", "", "tdg_frost_a"], ["tdg_frost_bellringer", "offhand", "thorns", "", "tdg_frost_a"], ["tdg_frost_hound", "boots", "speed_pct", "", "tdg_frost_a"],
	["tdg_frost_shade", "weapon", "proc_slow", "", "tdg_frost_b"], ["tdg_frost_monk_n", "head", "cc_resist_pct", "", "tdg_frost_b"], ["tdg_frost_bellringer_n", "accessory", "mp_regen_combat", "", "tdg_frost_b"],
	["tdg_ship_drowned", "chest", "heal_taken_pct", "", "tdg_ship_a"], ["tdg_ship_gunner", "weapon", "crit", "", "tdg_ship_a"], ["tdg_ship_rat", "offhand", "thorns", "", "tdg_ship_a"],
	["tdg_ship_wisp", "head", "mp_regen_combat", "", "tdg_ship_b"], ["tdg_ship_gunner_n", "accessory", "gold_pct", "", "tdg_ship_b"], ["tdg_ship_wisp_n", "boots", "dash_pct", "", "tdg_ship_b"],
	["tdg_library_tome", "accessory", "xp_pct", "", "tdg_library_a"], ["tdg_library_golem", "chest", "def_pct", "", "tdg_library_a"], ["tdg_library_scribe", "head", "mp_regen_combat", "", "tdg_library_a"],
	["tdg_library_quill", "boots", "evasion", "", "tdg_library_b"], ["tdg_library_tome_n", "weapon", "proc_poison", "", "tdg_library_b"], ["tdg_library_golem_n", "offhand", "thorns", "", "tdg_library_b"],
	["tdg_temple_acolyte", "chest", "heal_taken_pct", "", "tdg_temple_a"], ["tdg_temple_coral", "offhand", "thorns", "", "tdg_temple_a"], ["tdg_temple_eel", "boots", "speed_pct", "", "tdg_temple_a"],
	["tdg_temple_spawn", "weapon", "proc_poison", "", "tdg_temple_b"], ["tdg_temple_acolyte_n", "head", "cc_resist_pct", "", "tdg_temple_b"], ["tdg_temple_spawn_n", "accessory", "xp_pct", "", "tdg_temple_b"],
	["tdg_deep_automaton", "chest", "def_pct", "", "tdg_deep_a"], ["tdg_deep_miner", "accessory", "gold_pct", "", "tdg_deep_a"], ["tdg_deep_bat", "weapon", "crit", "", "tdg_deep_a"],
	["tdg_deep_slag", "chest", "hp_pct", "", "tdg_deep_b"], ["tdg_deep_slag_n", "head", "cc_resist_pct", "", "tdg_deep_b"], ["tdg_deep_miner_n", "boots", "speed_pct", "", "tdg_deep_b"],
]

## Núcleos: [monstro, encaixe, efeito]. Chefe ou monstro comum (o MonsterDef diz).
const CORES := [
	["boar_brute", "chest", "hp_pct"], ["crab_king", "offhand", "thorns"], ["bear_mother", "chest", "low_dr"],
	["boar_king", "weapon", "atk_pct"], ["bone_captain", "head", "cc_resist_pct"], ["slime_king", "accessory", "kill_heal"],
	["wailing_widow", "weapon", "dot_pct"], ["count_vargo", "weapon", "lifesteal"], ["golem_ancient", "chest", "dr_pct"],
	["crystal_warden", "head", "crit"], ["quarry_heart", "offhand", "block"], ["bog_mother", "accessory", "heal_taken_pct"],
	["boss_archdruid", "head", "summon_time_pct"], ["boss_sap_mother", "accessory", "heal_pct"], ["spider_queen", "weapon", "proc_stun"],
	["elf_captain_hunter", "boots", "speed_pct"], ["elf_captain_sky", "offhand", "pet_pct"], ["elf_captain_sap", "head", "mp_cost_pct"],
	["elf_king", "weapon", "crit_dmg_pct"], ["bandit_chief", "accessory", "gold_pct"], ["ghoul_giant", "chest", "low_leech"],
	["death_knight", "offhand", "threat_pct"], ["fallen_bearer", "head", "buff_pct"], ["frost_mage", "weapon", "frost_pct"],
	["crypt_lord", "accessory", "mp_regen_combat"], ["boss_azhar_scribe", "head", "cdr"], ["lich_king", "weapon", "matk_pct"],
	["dragonling", "accessory", "fire_pct"],
	["sap_sprout", "boots", "evasion"], ["elf_warden", "chest", "aspd_pct"], ["rest_bear", "chest", "hp_pct"],
	["tower_bat", "weapon", "backstab"], ["golem", "chest", "def_pct"], ["citadel_knight", "offhand", "dr_pct"],
	# Chefes de Mundo do Ato I (momentos-do-mundo §10; Ato II/III depois): presa que atordoa, galhada de espinhos, couro de pedra
	["ancestral_boar", "weapon", "proc_stun"], ["ancient_elk", "offhand", "thorns"], ["ruins_basilisk", "chest", "dr_pct"],
	# Ato II (cartas-ato2.md): chefes de campo/masmorra/fortaleza/cidadela/raide e de mundo
	["boss_tide_mother", "accessory", "heal_pct"], ["boss_agitator_lord", "weapon", "storm_pct"], ["boss_troll_king", "chest", "hp_pct"],
	["boss_crossbow_master", "weapon", "crit_dmg_pct"], ["boss_ghar", "offhand", "thorns"], ["boss_dire_mother", "head", "pet_pct"],
	["boss_shazka", "accessory", "dot_pct"], ["boss_ulgra", "boots", "speed_pct"], ["boss_gorbash", "accessory", "kill_heal"],
	["boss_kragmar", "weapon", "fire_pct"], ["boss_durgash", "head", "cdr"], ["war_rhino", "chest", "def_pct"],
	["iron_wolf_king", "weapon", "aspd_pct"],
	# Ato II: núcleos de monstro comum (2 brutos + 4 elites, estas com Balance.CARD_ELITE_ROLE_MULT)
	["orc_warrior", "head", "buff_pct"], ["troll_brute", "chest", "low_dr"], ["orc_warlord", "weapon", "leader_dmg"],
	["goblin_slayer", "weapon", "backstab"], ["clan_guard", "offhand", "block"], ["basalt_golem", "chest", "dr_pct"],
	# Ato III (cartas-ato3.md): 4 elites (x CARD_ELITE_ROLE_MULT), chefes de campo/masmorra, Vessaline, raide e o Gamo (MVP faixa 4)
	["ceremony_master", "head", "buff_pct"], ["first_dancer", "weapon", "aspd_pct"], ["choir_maestro", "accessory", "mp_cost_pct"],
	["thirst_matriarch", "chest", "low_leech"], ["boss_vindima", "accessory", "kill_heal"], ["boss_varo", "chest", "hp_pct"],
	["boss_prima_donna", "weapon", "matk_pct"], ["boss_countess", "weapon", "crit"], ["boss_ressoa", "head", "cdr"],
	["vessaline", "weapon", "atk_pct"], ["boss_sylvare_echo", "offhand", "dr_pct"], ["porcelain_stag", "boots", "speed_pct"],
	# Ato IV (cartas-ato4.md): 3 sinapses (elites), chefes de campo/masmorra, Mãe-Ninho, Coro Faminto (MVP faixa 5) e a raide
	["synapse_b2", "head", "cc_resist_pct"], ["synapse_link", "accessory", "buff_pct"], ["grand_synapse_b3", "weapon", "leader_dmg"],
	["boss_thresher", "weapon", "crit_dmg_pct"], ["boss_brood_queen", "weapon", "dot_pct"], ["boss_cocoon_grandmother", "accessory", "summon_time_pct"],
	["boss_grand_valve", "accessory", "heal_pct"], ["boss_nest_mother", "chest", "hp_pct"], ["boss_choir", "head", "cdr"],
	["boss_choir_heart", "chest", "dr_pct"],
	# Ato V (WP3): elites votivas (× CARD_ELITE_ROLE_MULT); chefes no WP8
	["votive_bearer_g1", "head", "buff_pct"], ["votive_bearer_g2", "weapon", "leader_dmg"],
	["votive_headsman_g1", "weapon", "crit_dmg_pct"], ["votive_headsman_g2", "chest", "low_dr"],
	# Ato V (WP8): chefes de campo, masmorras, Campeão Eterno, Arauto (MVP faixa 6) e a raide (T8, o topo)
	["boss_hargo", "accessory", "kill_heal"], ["boss_houndmistress", "boots", "speed_pct"], ["boss_lanista", "weapon", "crit_dmg_pct"],
	["boss_founder", "chest", "def_pct"], ["boss_eternal_champion", "weapon", "atk_pct"], ["herald", "head", "cdr"],
	["boss_red_throne", "chest", "dr_pct"],
	# Masmorras Temáticas (P4): 2 notáveis de bando por masmorra ("~2-3 núcleos por zona", cartas.md §3.2)
	["tdg_frost_hound_n", "weapon", "crit"], ["tdg_frost_shade_n", "boots", "evasion"], ["tdg_ship_drowned_n", "head", "cc_resist_pct"], ["tdg_ship_rat_n", "chest", "def_pct"],
	["tdg_library_scribe_n", "accessory", "mp_cost_pct"], ["tdg_library_quill_n", "weapon", "crit"], ["tdg_temple_coral_n", "chest", "hp_pct"], ["tdg_temple_eel_n", "boots", "evasion"],
	["tdg_deep_automaton_n", "offhand", "thorns"], ["tdg_deep_bat_n", "accessory", "kill_heal"],
	# Masmorras Temáticas (P4): núcleo de cada chefe (o conselho conta pelo 1º membro)
	["tdg_frost_west", "accessory", "mp_regen_combat"], ["tdg_frost_east", "weapon", "frost_pct"], ["tdg_frost_north_a", "head", "cdr"],
	["tdg_frost_hall", "chest", "dr_pct"], ["tdg_frost_final", "weapon", "crit_dmg_pct"], ["tdg_frost_secret", "offhand", "block"],
	["tdg_ship_west", "boots", "speed_pct"], ["tdg_ship_east", "chest", "heal_pct"], ["tdg_ship_north", "weapon", "crit"],
	["tdg_ship_hall_a", "head", "threat_pct"], ["tdg_ship_final", "weapon", "lifesteal"], ["tdg_ship_secret", "accessory", "kill_heal"],
	["tdg_library_west", "accessory", "mp_cost_pct"], ["tdg_library_east", "head", "cdr"], ["tdg_library_north_a", "offhand", "dr_pct"],
	["tdg_library_hall", "head", "buff_pct"], ["tdg_library_final", "weapon", "matk_pct"], ["tdg_library_secret", "accessory", "summon_time_pct"],
	["tdg_temple_west", "boots", "evasion"], ["tdg_temple_east", "chest", "low_dr"], ["tdg_temple_north_a", "accessory", "heal_taken_pct"],
	["tdg_temple_hall", "weapon", "dot_pct"], ["tdg_temple_final", "chest", "hp_pct"], ["tdg_temple_secret", "head", "cc_resist_pct"],
	["tdg_deep_west", "chest", "def_pct"], ["tdg_deep_east", "weapon", "fire_pct"], ["tdg_deep_north_a", "offhand", "thorns"],
	["tdg_deep_hall", "weapon", "aspd_pct"], ["tdg_deep_final", "weapon", "atk_pct"], ["tdg_deep_secret", "offhand", "block"],
]

## Eco de chefe dá a carta do chefe original (com Balance.CARD_CHANCE_ECHO).
## Acampamento Bandido (cadeia da Campina, momentos-do-mundo §3.2) também: bandido do acampamento dá a carta do bandido original.
const ECHOES := {"echo_ghoul_giant": "ghoul_giant", "echo_death_knight": "death_knight", "echo_frost_mage": "frost_mage",
	"boss_host_ceremony": "ceremony_master", "boss_thirst_matriarch": "thirst_matriarch", "boss_vessaline": "vessaline",     # R1 M5: chefes da raide = carta da origem (núcleo/chefe)
	"camp_bandit": "bandit_footpad", "camp_bandit_boss": "bandit",
	# Ecos Votivos (Ato V §3.2): a carta do chefe original, limiar 25 e eco forte do 75
	"votive_echo_death_knight": "death_knight", "votive_echo_death_knight_elite": "death_knight",
	"votive_echo_elf_king": "elf_king", "votive_echo_elf_king_elite": "elf_king",
	"votive_echo_ghar": "boss_ghar", "votive_echo_ghar_elite": "boss_ghar",
	"votive_echo_kragmar": "boss_kragmar", "votive_echo_kragmar_elite": "boss_kragmar",
	"votive_echo_prima_donna": "boss_prima_donna", "votive_echo_prima_donna_elite": "boss_prima_donna",
	"votive_echo_thresher": "boss_thresher", "votive_echo_thresher_elite": "boss_thresher",
	# R2 M6: chefes da raide = carta da origem (núcleo/chefe); a Crisálida (ovo da Avó em escala de chefe) dá a da Avó-Casulo
	"boss_r2_voice_link": "synapse_link", "boss_r2_choir": "boss_choir", "boss_r2_chrysalis": "boss_cocoon_grandmother",
	# R3 M6: chefes do Trono Rubro = carta da origem (núcleo/chefe); a Balança (substituto do Fundador) dá a do Fundador
	"boss_r3_standard_bearer": "votive_bearer_g2", "boss_r3_executioner": "votive_headsman_g2", "boss_r3_scales": "boss_founder", "boss_r3_herald": "herald"}

## Variante de monstro comum (mesmo modelo/papel, outro lugar): dá a carta do monstro de origem com a chance de sempre
## (não a do Eco), conta no bestiário dele e herda a família. Caça em volta do Porto (2026-12-04, MonstersCatalog._port_hunt).
const VARIANTS := {"naga_surf": "naga_tide", "goblin_wrecker": "goblin_lancer", "goblin_gleaner": "goblin_lancer",
	"goblin_fencer": "goblin_impaler", "wolf_grove_rider": "wolf_rider", "orc_forager": "orc_recruit",
	"wolf_marauder": "wolf_raider", "orc_woodcutter": "orc_recruit",
	# Corte das raides (MonstersCatalog.RAID_COURTS): a carta do monstro de origem
	"veil_singer_court": "veil_singer", "vain_reflection_court": "vain_reflection", "first_dancer_court": "first_dancer",
	"parade_alpha_court": "parade_alpha", "choir_maestro_court": "choir_maestro",
	"masked_reveler_court": "masked_reveler", "seductress_court": "seductress", "flayer_court": "flayer", "silk_hound_court": "silk_hound",
	"veil_dancer_court": "veil_dancer", "living_censer_court": "living_censer", "convert_court": "convert", "chorister_court": "chorister",     # R1 M5
	"boss_parade_alpha": "parade_alpha",     # R1 M5: chefe da raide = carta da origem (núcleo/chefe vão em ECHOES)
	"boss_mirror_bride": "vain_reflection",     # R1 M5: a Noiva (modelo novo) dá a carta do Reflexo até ganhar carta própria
	"gnawer_b3_chorus": "gnawer_b3", "leaper_b3_chorus": "leaper_b3", "sporecaster_b3_chorus": "sporecaster_b3",
	"carapace_b3_chorus": "carapace_b3", "grand_synapse_b3_chorus": "grand_synapse_b3",
	"synapse_link_chorus": "synapse_link", "taken_farmer_b1_chorus": "taken_farmer_b1", "taken_ox_b2_chorus": "taken_ox_b2",
	"root_maw_b3_chorus": "root_maw_b3", "hive_node_chorus": "hive_node",     # R2 M6: as origens novas da Corte
	"boss_r2_root_maw": "root_maw_b3", "boss_r2_first_taken": "taken_farmer_b1",     # R2 M6: chefe da raide = carta da origem (comum)
	"boss_r2_comb_keeper": "carapace_b3",     # R2 M6: a Guardiã (modelo novo) dá a carta da Couraça até ganhar carta própria
	"votive_blade_g2_guard": "votive_blade_g2", "ember_hound_g2_guard": "ember_hound_g2", "rubro_brute_g2_guard": "rubro_brute_g2",
	"votive_molten_g2_guard": "votive_molten_g2", "votive_headsman_g2_guard": "votive_headsman_g2", "votive_bearer_g2_guard": "votive_bearer_g2",
	"tribute_altar_guard": "tribute_altar",     # R3 M6: o Altar da Guarda Rubra (Corte da 1ª ala)
	"boss_r3_sworn_elf": "votive_blade_g2", "boss_r3_crowned_brute": "rubro_brute_g2", "boss_r3_living_furnace": "votive_molten_g2"}     # R3 M6: chefe da raide = carta da origem (comum)

## Família de cada monstro do Ato I (alvo de family_dmg / family_def). Chefes também.
const FAMILY := {
	"beast": ["boar", "wolf", "crab", "crab_sand", "crab_hermit", "bear_cub", "bear", "grove_bear", "grove_wolf", "elf_lynx",
		"griffin", "griffin_raider", "bog_toad", "tower_bat", "carrion_crow", "rest_bear", "boar_brute", "boar_king", "crab_king",
		"bear_mother", "bog_mother", "dragonling", "elf_captain_sky", "ancestral_boar", "ancient_elk", "ruins_basilisk",
		"dire_wolf", "lava_salamander", "boss_dire_mother", "war_rhino", "iron_wolf_king", "porcelain_stag"],
	"insect": ["wasp", "wasp_soldier", "hive", "spider", "marsh_spider", "sap_spider", "marsh_leech", "web_weaver", "larva", "spider_queen"],
	"undead": ["zombie", "bone_recruit", "bone_archer", "ghoul", "wraith", "ghost", "rest_thaw_wraith", "rot_wolf", "rot_zombie",
		"rot_ghoul", "rest_ghoul", "rot_bear", "skel_archer", "skeleton", "skel_guard", "rest_bones", "rest_bone_archer",
		"citadel_horror", "citadel_knight", "oath_sworn", "oath_archer", "vel_shade", "night_digger", "grave_hauler", "ink_wraith",
		"bone_captain", "wailing_widow", "count_vargo", "ghoul_giant", "echo_ghoul_giant", "death_knight", "echo_death_knight",
		"fallen_bearer", "crypt_lord", "lich_king", "boss_azhar_scribe"],
	"humanoid": ["bandit_footpad", "bandit_thief", "bandit_archer", "bandit", "bandit_outlaw", "marsh_smuggler", "shaman_shifter",
		"shaman_caller", "cultist", "citadel_adept", "rest_lost_adept", "archive_copyist", "bandit_chief", "boss_archdruid",
		"frost_mage", "echo_frost_mage", "naga_tide", "naga_warrior", "boss_tide_mother"],
	"elf": ["elf_raider", "elf_raider_archer", "elf_raider_mage", "elf_archer", "elf_warrior", "elf_sergeant", "elf_warden",
		"elf_tender", "elf_captain_hunter", "elf_captain_sap", "elf_king"],
	"construct": ["slime", "slime_blue", "golem_moss", "golem_stone", "golem_shard", "golem", "archive_warden", "slime_king",
		"golem_ancient", "crystal_warden", "quarry_heart", "basalt_golem", "living_censer"],
	"plant": ["trent_young", "ent", "trent", "sap_sprout", "boss_sap_mother", "thirsty_vine", "boss_vindima"],
	# Ato II: a Horda (goblins, orcs, trolls, ginetes); bichos da Horda ficam em beast
	"horde": ["goblin_lancer", "goblin_impaler", "goblin_agitator", "wolf_rider", "wolf_raider", "dire_wolf_rider", "orc_recruit",
		"orc_warrior", "orc_warlord", "troll_whelp", "troll", "troll_thrower", "troll_brute", "orc_archer", "orc_crossbow",
		"orc_fire_archer", "goblin_assassin", "goblin_slayer", "clan_guard", "boss_agitator_lord", "boss_troll_king",
		"boss_crossbow_master", "boss_ghar", "boss_shazka", "boss_ulgra", "boss_gorbash", "boss_kragmar", "boss_durgash"],
	# Ato III: o Festim (Foliões, Convertidos e demônios do Véu; os Galgos de Seda são bestas do Véu, não bichos)
	"festim": ["masked_reveler", "convert", "ceremony_master", "veil_dancer", "first_dancer", "silk_hound", "parade_alpha",
		"chorister", "choir_maestro", "vain_reflection", "seductress", "flayer", "veil_singer", "thirst_matriarch",
		"boss_varo", "boss_prima_donna", "boss_countess", "boss_ressoa", "vessaline", "boss_sylvare_echo"],
	# Ato IV: o Enxame (toda ninhada com XP e os 7 chefes)
	"swarm": ["gnawer_b1", "gnawer_b2", "gnawer_b3", "leaper_b1", "leaper_b2", "leaper_b3", "sporecaster_b1", "sporecaster_b2",
		"sporecaster_b3", "carapace_b1", "carapace_b2", "carapace_b3", "root_maw_b1", "root_maw_b2", "root_maw_b3",
		"taken_farmer_b1", "taken_ox_b2", "hive_node", "synapse_b2", "synapse_link", "grand_synapse_b3", "boss_thresher",
		"boss_brood_queen", "boss_cocoon_grandmother", "boss_grand_valve", "boss_nest_mother", "boss_choir", "boss_choir_heart"],
	# Ato V: os Votivos (Lâminas, Porta-Estandartes, Cães e Brutos Rubros, Fundidos, Carrascos, o Altar)
	"votive": ["votive_blade_g1", "votive_blade_g2", "votive_bearer_g1", "votive_bearer_g2", "ember_hound_g1", "ember_hound_g2",
		"rubro_brute_g1", "rubro_brute_g2", "votive_molten_g1", "votive_molten_g2", "votive_headsman_g1", "votive_headsman_g2",
		"tribute_altar", "boss_hargo", "boss_houndmistress", "boss_lanista", "boss_founder", "boss_eternal_champion", "herald", "boss_red_throne"],
}

## Falas do bot que achou uma carta (%s = nome da carta).
const BOT_LINES := ["Opa! %s!", "Caiu uma %s aqui!", "Olha só, %s. Alguém quer?", "%s! Essa vai para a coleção.",
	"Mais uma: %s."]

## Nome das famílias e dos grupos (texto do jogo).
const FAMILY_NAMES := {"beast": "feras", "insect": "insetos", "undead": "mortos-vivos", "humanoid": "humanos",
	"elf": "elfos", "construct": "constructos", "plant": "plantas", "horde": "a Horda", "festim": "o Festim", "swarm": "o Enxame", "votive": "os Votivos"}
const GROUP_NAMES := {
	"aldara_fields": "Campos de Aldara", "crab_beach": "Praia dos Caranguejos", "hollow_swarm": "Enxame do Vale",
	"bears": "Ursos da Mata", "wolf_pack": "Matilha", "catacomb_dead": "Mortos da Catacumba", "wraiths": "Espectros",
	"quarry_golems": "Golens da Pedreira", "road_gang": "Bando da Estrada", "outlaws": "Fora da Lei", "spiders": "Aranhas",
	"woken_grove": "Bosque Desperto", "elf_beasts": "Feras Élficas", "marsh": "Brejo", "grove_circle": "Círculo do Bosque",
	"elf_scouts": "Batedores Élficos", "tree_guard": "Guarda da Árvore", "ghouls": "Carniçais", "rot": "Podridão",
	"bone_legion": "Legião de Ossos", "masterless": "Desgarrados", "lich_cult": "Culto do Lich", "gravediggers": "Coveiros",
	"oathsworn": "Juramentados", "velthar_archive": "Arquivo de Vel'Thar",
	"goblin_caves": "Grutas Goblin", "riders": "Ginetes", "broken_coast": "Costa Partida", "trolls": "Trolls",
	"horde_archers": "Arqueiros da Horda", "kharzun_slopes": "Encostas de Kharzun",
	"revelers": "Foliões", "parade": "Desfile", "senses": "Os Sentidos", "veiled": "Veladas",
	"gnawers": "Roedores", "leapers": "Saltadores", "sporecasters": "Esporeiros", "carapaces": "Couraças",
	"root_maws": "Bocas-de-Raiz", "taken_fields": "Lavoura Tomada",
	"votive_line": "Linha Votiva", "rubro_pack": "Matilha Rubra", "bronze_forges": "Forjas de Bronze",
	"tdg_frost_a": "Claustro Gelado", "tdg_frost_b": "Coro do Pico", "tdg_ship_a": "Tripulação de Breu", "tdg_ship_b": "Luzes do Porão",
	"tdg_library_a": "Estantes Vivas", "tdg_library_b": "Penas e Tomos", "tdg_temple_a": "Fiéis da Lagoa", "tdg_temple_b": "Crias do Fundo",
	"tdg_deep_a": "Galerias de Durgrim", "tdg_deep_b": "Escória e Basalto"}
const SLOT_NAMES := {"weapon": "Arma", "offhand": "Mão secundária", "head": "Cabeça", "chest": "Peito", "boots": "Botas",
	"accessory": "Acessório"}

## Texto de um efeito (carta ou combo). Ex.: describe("family_dmg", 8, "undead") -> "+8% de dano em mortos-vivos".
static func describe(effect: String, v: float, family: String = "") -> String:
	var n := ("%d" % int(v)) if is_equal_approx(v, roundf(v)) else ("%.2f" % v).rstrip("0").replace(".", ",")
	var fam: String = FAMILY_NAMES.get(family, family)
	match effect:
		"family_dmg": return "+%s%% de dano %s" % [n, _prep(fam, "na", "no", "em")]
		"family_def": return "-%s%% de dano recebido %s" % [n, _prep(fam, "da", "do", "de")]
		"proc_poison": return "%s%% de chance de envenenar ao acertar" % n
		"proc_slow": return "%s%% de chance de deixar lento ao acertar" % n
		"proc_stun": return "%s%% de chance de atordoar ao acertar" % n
		"kill_heal": return "Abates curam %s%% da vida" % n
		"xp_pct": return "+%s%% de XP de abate" % n
		"gold_pct": return "+%s%% de ouro de monstros" % n
		"dash_pct": return "+%s%% de distância do dash" % n
		"crit": return "+%s%% de crítico" % n
		"thorns": return "Devolve %s%% do dano corpo a corpo" % n
		"block": return "+%s%% de bloqueio (com escudo)" % n
		"cc_resist_pct": return "-%s%% de duração de controle" % n
		"mp_regen_combat": return "+%s%% de mana/s em combate" % n
		"hp_pct": return "+%s%% de vida" % n
		"mp_pct": return "+%s%% de mana" % n
		"def_pct": return "+%s%% de defesa" % n
		"heal_taken_pct": return "+%s%% de cura recebida" % n
		"speed_pct": return "+%s%% de velocidade" % n
		"evasion": return "+%s%% de esquiva" % n
		"mp_on_kill": return "Abates devolvem %s%% da mana" % n
		"lifesteal": return "+%s%% de roubo de vida" % n
		"dr_pct": return "-%s%% de todo dano recebido" % n
		"low_dr": return "-%s%% de dano recebido com pouca vida" % n
		"low_leech": return "+%s%% de roubo de vida com pouca vida" % n
		"atk_pct": return "+%s%% de ATK" % n
		"matk_pct": return "+%s%% de MATK" % n
		"cdr": return "-%s%% de recarga das skills" % n
		"crit_dmg_pct": return "+%s%% de dano crítico" % n
		"aspd_pct": return "+%s%% de velocidade de ataque" % n
		"dot_pct": return "+%s%% de dano no tempo" % n
		"heal_pct": return "+%s%% de cura" % n
		"buff_pct": return "+%s%% de duração das bênçãos" % n
		"summon_time_pct": return "+%s%% de duração das invocações" % n
		"pet_pct": return "+%s%% de vida e ataque do companheiro" % n
		"mp_cost_pct": return "-%s%% de custo de mana" % n
		"frost_pct": return "+%s%% de dano de gelo" % n
		"fire_pct": return "+%s%% de dano de fogo" % n
		"threat_pct": return "+%s%% de ameaça" % n
		"backstab": return "+%s%% de dano pelas costas" % n
		"hit_slow": return "Golpes físicos deixam %s%% de lentidão" % n
		"storm_pct": return "+%s%% de dano de raio" % n
		"regen_cut": return "Golpes cortam a regeneração por %s s" % n
		"ranged_def": return "-%s%% de dano recebido de ataques à distância" % n
		"leader_dmg": return "+%s%% de dano em líderes, elites e chefes" % n
	return "%s %s" % [effect, n]

## Preposição + nome da família: "a Horda" -> "na Horda", "o Festim" -> "no Festim", "feras" -> "em feras".
static func _prep(fam: String, fem: String, masc: String, plain: String) -> String:
	if fam.begins_with("a "):
		return "%s %s" % [fem, fam.substr(2)]
	if fam.begins_with("o "):
		return "%s %s" % [masc, fam.substr(2)]
	if fam.begins_with("os "):                       # "os Votivos" -> "nos Votivos" / "dos Votivos"
		return "%ss %s" % [masc, fam.substr(3)]
	return "%s %s" % [plain, fam]

## Texto de um bônus de combo (dicionário de Balance.CARD_GROUP_BONUS).
static func describe_bonus(b: Dictionary) -> String:
	var parts: Array = []
	for k in b:
		if b[k] is Dictionary:
			for f in b[k]:
				parts.append(describe(k, float(b[k][f]), f))
		else:
			parts.append(describe(k, float(b[k])))
	return ", ".join(parts)

## Faixa pelo nível do monstro.

## Família (family_dmg/family_def) dos monstros das Masmorras Temáticas, à parte para não inchar FAMILY (GameData junta as duas).
const TDG_FAMILY := {
	"tdg_frost_monk": "humanoid", "tdg_frost_monk_n": "humanoid", "tdg_frost_bellringer": "humanoid", "tdg_frost_bellringer_n": "humanoid",
	"tdg_frost_hound": "beast", "tdg_frost_hound_n": "beast", "tdg_frost_shade": "undead", "tdg_frost_shade_n": "undead",
	"tdg_frost_west": "undead", "tdg_frost_east": "humanoid", "tdg_frost_north_a": "undead", "tdg_frost_hall": "construct", "tdg_frost_final": "beast", "tdg_frost_secret": "undead",
	"tdg_ship_drowned": "undead", "tdg_ship_drowned_n": "undead", "tdg_ship_gunner": "undead", "tdg_ship_gunner_n": "undead",
	"tdg_ship_rat": "beast", "tdg_ship_rat_n": "beast", "tdg_ship_wisp": "undead", "tdg_ship_wisp_n": "undead",
	"tdg_ship_west": "undead", "tdg_ship_east": "undead", "tdg_ship_north": "undead", "tdg_ship_hall_a": "undead", "tdg_ship_final": "undead", "tdg_ship_secret": "undead",
	"tdg_library_tome": "construct", "tdg_library_tome_n": "construct", "tdg_library_golem": "construct", "tdg_library_golem_n": "construct",
	"tdg_library_scribe": "festim", "tdg_library_scribe_n": "festim", "tdg_library_quill": "construct", "tdg_library_quill_n": "construct",
	"tdg_library_west": "construct", "tdg_library_east": "festim", "tdg_library_north_a": "construct", "tdg_library_hall": "festim", "tdg_library_final": "festim", "tdg_library_secret": "construct",
	"tdg_temple_acolyte": "humanoid", "tdg_temple_acolyte_n": "humanoid", "tdg_temple_coral": "swarm", "tdg_temple_coral_n": "swarm",
	"tdg_temple_eel": "beast", "tdg_temple_eel_n": "beast", "tdg_temple_spawn": "swarm", "tdg_temple_spawn_n": "swarm",
	"tdg_temple_west": "humanoid", "tdg_temple_east": "swarm", "tdg_temple_north_a": "humanoid", "tdg_temple_hall": "swarm", "tdg_temple_final": "swarm", "tdg_temple_secret": "beast",
	"tdg_deep_automaton": "construct", "tdg_deep_automaton_n": "construct", "tdg_deep_slag": "construct", "tdg_deep_slag_n": "construct",
	"tdg_deep_miner": "humanoid", "tdg_deep_miner_n": "humanoid", "tdg_deep_bat": "beast", "tdg_deep_bat_n": "beast",
	"tdg_deep_west": "construct", "tdg_deep_east": "construct", "tdg_deep_north_a": "humanoid", "tdg_deep_hall": "construct", "tdg_deep_final": "construct", "tdg_deep_secret": "humanoid",
}

static func tier_of(level: int) -> int:
	var t := 0
	for lv in Balance.CARD_TIER_LEVELS:
		if level > int(lv):
			t += 1
	return t

## Monta as CardDef (CatalogUtil.fill). `monsters` = GameData.monsters (nome e nível); monstro que falta fica de fora.
static func build(monsters: Dictionary) -> Array[CardDef]:
	var out: Array[CardDef] = []
	var fam_of := {}
	for f in FAMILY:
		for mid in FAMILY[f]:
			fam_of[mid] = f
	for r in COMMONS:
		var c := _mk(monsters, str(r[0]), {"slot": r[1], "effect": r[2], "family": r[3], "group": r[4]}, false)
		if c:
			out.append(c)
	for r in CORES:
		var c := _mk(monsters, str(r[0]), {"slot": r[1], "effect": r[2]}, true)
		if c:
			out.append(c)
	return out

static func _mk(monsters: Dictionary, mid: String, d: Dictionary, core: bool) -> CardDef:
	var m: MonsterDef = monsters.get(mid)
	if m == null:
		push_warning("CardsCatalog: monstro sem def %s" % mid)
		return null
	var c := CardDef.new()
	var full := d.duplicate()
	full["id"] = "card_" + mid
	full["monster_id"] = mid
	full["name"] = "Carta de " + m.name
	full["core"] = core
	full["boss"] = m.is_boss
	full["tier"] = tier_of(m.level)
	var table: Dictionary = Balance.CARD_CORE if core else Balance.CARD_COMMON
	full["value"] = float(table[d["effect"]][full["tier"]]) if table.has(d["effect"]) else 0.0
	CatalogUtil.fill(c, full)
	return c

## Item da bolsa de uma carta (tipo CARD, empilha, preço baixo; ícone assets/icons/card_<monstro>.png).
static func item_for(c: CardDef) -> ItemDef:
	var it := ItemDef.new()
	it.id = c.id
	it.name = c.name
	it.type = ItemDef.Type.CARD
	it.rarity = 3 if c.core else 2
	it.price = Balance.CARD_PRICE_CORE if c.core else Balance.CARD_PRICE_COMMON
	it.stack_max = 99
	it.icon = c.id
	it.icon_color = Color(0.95, 0.78, 0.3) if c.core else Color(0.75, 0.7, 0.95)
	var fam := c.family
	it.description = "%s — %s: %s" % ["Núcleo" if c.core else "Carta", SLOT_NAMES.get(c.slot, c.slot), describe(c.effect, c.value, fam)]
	if c.group != "":
		it.description += "\nGrupo: %s" % GROUP_NAMES.get(c.group, c.group)
	return it
