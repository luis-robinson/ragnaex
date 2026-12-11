class_name Sfx
extends Node
## Efeitos sonoros lidos do EventBus (como o FxManager; nunca muda a sim).
## Banco: res://assets/audio/sfx/<nome>_<n>.<ogg|wav>, gerado por tools/audio/build_sfx.py (CC0 + sintetizado);
## cada toque sorteia uma variação e um tom levemente diferente.
## Som do mundo sai de um AudioStreamPlayer3D no ponto do evento (o fone/caixa dá a direção), mas o volume
## é pela distância ao JOGADOR (a câmera fica a ~24 m de tudo): cheio até NEAR, some em FAR.
## Briga dos outros sai mais baixa; cada nome tem intervalo mínimo e teto de vozes (batalha grande não vira chiado).

const DIR := "res://assets/audio/sfx/"
const POOL := 28                 # vozes no mundo
const UI_POOL := 6
const NEAR := 8.0
const FAR := 40.0
const OTHERS_DB := -5.0          # golpes de quem não é você nem do seu grupo
const MIN_GAP := 0.035           # s entre dois toques do mesmo nome
const MAX_VOICES := 3            # do mesmo nome ao mesmo tempo
## Volume base por nome (dB). O que não está aqui toca em 0 dB.
const VOL := {
	"swing": -9.0, "hit": -6.0, "crit": -3.0, "hurt": -4.0, "block": -6.0, "parry": -2.0, "dodge": -8.0,
	"cast": -10.0, "bow": -6.0, "gun": -5.0, "arcane": -6.0, "fire": -5.0, "ice": -6.0, "lightning": -6.0,
	"holy": -6.0, "shadow": -5.0, "poison": -7.0, "nature": -6.0, "wind": -7.0, "earth": -4.0, "blood": -6.0,
	"lunar": -6.0, "summon": -6.0, "heal": -8.0, "bone": -6.0, "die_monster": -7.0, "die_boss": -2.0,
	"pickup": -8.0, "coins": -8.0, "gem": -4.0, "potion": -6.0, "equip": -8.0, "craft": -6.0, "gather": -6.0, "fish_cast": -8.0, "fish_bite": -3.0, "fish_catch": -6.0, "enhance_ok": -6.0,
	"door": -8.0, "click": -10.0, "page": -8.0, "ui_open": -14.0, "ui_close": -16.0, "level_up": -3.0, "ult_ready": -5.0, "dash_ready": -17.0,
	"quest_accept": -5.0, "quest_done": -3.0, "recall": -6.0, "recall_done": -5.0, "death": -3.0, "firework": -7.0,
	# Ato II (A Horda)
	"war_drum": -3.0, "drum_beat": -11.0, "net": -6.0, "wolf_howl": -7.0, "wolf_snarl": -8.0, "orc": -7.0,
	"goblin": -9.0, "goblin_shriek": -9.0, "naga": -8.0, "tide": -5.0,
	"troll_growl": -6.0, "troll_grunt": -7.0, "troll_die": -4.0, "troll_slam": -3.0, "troll_regen": -12.0,
	# Monte Kharzun (40-45)
	"lava_bubble": -12.0, "forge_hammer": -12.0, "chain_break": -4.0, "smoke_vanish": -6.0, "dire_howl": -6.0,
	"salamander_hiss": -8.0, "salamander_die": -7.0, "golem_rumble": -5.0, "golem_crumble": -3.0, "boulder": -4.0, "banner_plant": -4.0,
	# assinaturas dos chefes
	"sig_warn": -4.0, "drum_tear": -3.0,
	# Mata dos Zumbidos (4-8)
	"wasp_buzz": -10.0, "wasp_die": -9.0, "bear_growl": -7.0, "bear_roar": -4.0, "hive_crack": -5.0,
	# impactos por alvo (plano de combate 2026-11-23, C3d): golpe físico por família de arma, magia por tema
	"hit_blunt": -7.0, "hit_chop": -7.0, "hit_pierce": -8.0, "impact_fire": -11.0, "impact_ice": -11.0, "impact_lightning": -12.0,
	"impact_holy": -12.0, "impact_shadow": -11.0, "impact_nature": -11.0, "impact_arcane": -12.0,
	# vento antes do impacto das skills rápidas (pacote V2, 2026-11-23)
	"whoosh": -9.0, "whoosh_magic": -13.0,
	# Ato III parte 1 (O Excesso, WP12): sinos, guizos, leques, coro, espelhos, fumo, taças e as 7 assinaturas
	"bells": -6.0, "festim_bell": -12.0, "hound_bells": -9.0, "fan_open": -7.0, "shrill_note": -9.0, "mirror_crack": -4.0,
	"mirror_hum": -7.0, "mirror_flash": -7.0, "smoke_hiss": -14.0, "goblet_break": -7.0, "thirst_sigh": -12.0, "thirst_drain": -6.0,
	"press_creak": -5.0, "press_slam": -3.0, "gulp": -5.0, "toast_clink": -6.0, "aria": -6.0, "canon": -7.0,
	"cortege_horn": -5.0, "cortege_march": -4.0,
	# Ato IV (O Enxame Vivo, WP12, GDD ato4 §10.2): quitina, chiado, esmagar; sinapse, nó, biomassa; assinaturas; vida do Forte
	"chitin_click": -9.0, "swarm_hiss": -10.0, "wet_squash": -8.0, "synapse_hum": -14.0, "synapse_silence": -4.0,
	"node_heartbeat": -9.0, "node_burst": -4.0, "node_sigh": -9.0, "creep_step": -15.0, "creep_hiss": -12.0,
	"root_rise": -5.0, "root_burst": -4.0, "egg_hatch": -6.0, "heavy_egg": -5.0, "egg_slam": -3.0, "acid_tide": -5.0,
	"acid_splash": -6.0, "digest": -5.0, "heart_pulse": -4.0, "vein_burst": -4.0, "unison_voice": -10.0, "unison_snap": -5.0,
	"living_tide": -4.0, "stake_hammer": -10.0, "cart_creak": -12.0, "alarm_bell": -6.0,
	# Ato V (O Tributo, WP12, GDD ato5 §10.2): altar rachado, tambor/trompa do Tributo (longe: altos), cão de brasa, grito do Votivo
	"altar_break": -3.0, "tribute_drum": -2.0, "tribute_horn": -3.0, "hound_howl": -7.0, "votive_cry": -8.0,
	# Fendas do 60 (E6)
	"rift_open": -4.0, "echo_chime": -6.0, "rift_quest": -5.0, "rift_seal": -3.0, "rift_victory": -3.0, "rift_marks": -7.0,
	"ancestral_buy": -5.0, "ancestral_forge": -5.0,
}
## Tema visual (FxManager.theme_of) -> som da skill. Físico não tem: quem soa é o golpe (swing/hit).
const THEME_SOUND := {
	"fire": "fire", "ice": "ice", "lightning": "lightning", "holy": "holy", "lunar": "lunar", "shadow": "shadow",
	"poison": "poison", "bone": "bone", "nature": "nature", "earth": "earth", "blood": "blood", "wind": "wind",
	"heal": "heal", "summon": "summon",
}
const RANGED_SOUND := {"bow": "bow", "rifle": "gun", "pistol": "gun"}
## Golpe físico no alvo pela família da arma de quem bateu ("hit" = lâmina, o som de sempre; sem arma = "hit").
const HIT_SOUND := {"sword": "hit", "sword2h": "hit", "dagger": "hit", "scythe": "hit",
	"mace": "hit_blunt", "mace2h": "hit_blunt", "scepter": "hit_blunt", "staff": "hit_blunt", "wand": "hit_blunt", "claw": "hit_blunt",
	"axe": "hit_chop", "axe2h": "hit_chop", "bow": "hit_pierce", "rifle": "hit_pierce", "pistol": "hit_pierce", "spear": "hit_pierce"}
## Dano mágico no alvo pelo tema (FxManager.theme_of da skill/básico de quem bateu); tema fora da lista = arcano.
const IMPACT_SOUND := {"fire": "impact_fire", "ice": "impact_ice", "lightning": "impact_lightning", "holy": "impact_holy",
	"lunar": "impact_holy", "shadow": "impact_shadow", "bone": "impact_shadow", "blood": "impact_shadow", "nature": "impact_nature",
	"poison": "impact_nature", "earth": "impact_nature", "wind": "impact_nature"}
## Voz de monstro pelo id (ou prefixo dele): [ao entrar em luta, ao lançar skill, ao morrer]; "" = nada.
## Ginete = lobo + goblin: uiva ao ver você, rosna no bote e o goblin guincha ao cair.
const MOB_VOICE := {
	"boss_tide_mother": ["tide", "naga", "tide"], "boss_agitator_lord": ["war_drum", "goblin", "goblin_shriek"],
	"goblin_": ["goblin", "goblin", "goblin_shriek"], "wolf_": ["wolf_howl", "wolf_snarl", "goblin_shriek"],
	"orc_": ["orc", "orc", ""], "naga_": ["naga", "naga", ""],
	"troll": ["troll_growl", "troll_grunt", "troll_die"], "boss_troll_king": ["troll_growl", "troll_grunt", "troll_die"],
	"boss_crossbow_master": ["orc", "orc", ""], "boss_ghar": ["orc", "orc", ""],
	# Monte Kharzun (40-45): goblin_/orc_/troll cobrem os da Horda pelo prefixo; nativos com voz própria
	"dire_wolf_rider": ["dire_howl", "wolf_snarl", "goblin_shriek"], "dire_": ["dire_howl", "wolf_snarl", ""],
	"lava_salamander": ["salamander_hiss", "salamander_hiss", "salamander_die"], "basalt_golem": ["golem_rumble", "golem_rumble", "golem_crumble"],
	"clan_guard": ["orc", "orc", ""],
	# Chefes de Kharzun (WP7): vozes de lobo atroz do WP11 onde há; o resto reaproveita as da Horda
	"boss_dire_mother": ["dire_howl", "wolf_snarl", "dire_howl"],
	"boss_shazka": ["goblin", "goblin", "goblin_shriek"], "shadow_apprentice": ["goblin", "goblin", "goblin_shriek"], "shazka_decoy": ["goblin", "goblin", "smoke_vanish"],
	"boss_ulgra": ["dire_howl", "orc", ""], "ulgra_rider": ["dire_howl", "wolf_snarl", "goblin_shriek"],
	"boss_gorbash": ["troll_growl", "troll_grunt", "troll_die"], "stone_shaman": ["troll_growl", "troll_grunt", "troll_die"],
	"boss_kragmar": ["orc", "orc", ""], "forge_golemling": ["orc", "", ""], "boss_durgash": ["orc", "orc", ""], "throne_guard": ["orc", "orc", ""],
	"banner_": ["", "", ""],
	# Mata dos Zumbidos (4-8): "wasp_" pega a vespa-soldado; hive_wasp = vespa da colmeia
	"wasp": ["wasp_buzz", "wasp_buzz", "wasp_die"], "wasp_": ["wasp_buzz", "wasp_buzz", "wasp_die"], "hive_wasp": ["", "wasp_buzz", "wasp_die"],
"shaman_shifter": ["nature", "summon", ""], "shaman_bear": ["bear_growl", "bear_roar", ""], "shaman_wolf": ["wolf_snarl", "wolf_snarl", ""],
	"shaman_hawk": ["wind", "wind", ""], "shaman_caller": ["drum_beat", "summon", ""], "grove_wolf": ["wolf_howl", "wolf_snarl", ""], "grove_bear": ["bear_growl", "bear_growl", ""],
	"grove_boar": ["earth", "", ""], "grove_rabbit": ["nature", "", ""], "grove_deer": ["nature", "", ""], "boss_archdruid": ["nature", "summon", "die_boss"],
	"archdruid_wolf": ["wolf_howl", "wolf_snarl", ""], "archdruid_bear": ["bear_growl", "bear_roar", ""], "archdruid_treant": ["golem_rumble", "earth", ""],
		"bear_cub": ["bear_growl", "bear_growl", ""], "bear_cub_den": ["", "bear_growl", ""], "bear": ["bear_growl", "bear_growl", ""],
	"bear_mother": ["bear_roar", "bear_growl", "bear_roar"], "hive": ["wasp_buzz", "", "hive_crack"],
	# Ato III (WP12): guizos dos Galgos de Seda (e do Galgo do Convertido), Reflexo que racha ao cair, Incensário que chia
	"silk_hound": ["hound_bells", "hound_bells", "die_monster"], "parade_alpha": ["hound_bells", "dire_howl", "die_monster"],
	"convert_hound": ["hound_bells", "hound_bells", "die_monster"], "vain_reflection": ["mirror_hum", "", "mirror_crack"],
	"living_censer": ["smoke_hiss", "", "golem_crumble"], "chorister": ["", "", "die_monster"],
	# Veladas (Ato III §3.1): sem banco próprio ainda; reaproveitam lua/sombra/fumaça (a Matriarca suspira)
	"seductress": ["lunar", "smoke_vanish", "die_monster"], "flayer": ["shadow", "swing", "die_monster"], "veil_singer": ["lunar", "lunar", "die_monster"], "thirst_matriarch": ["thirst_sigh", "smoke_vanish", "die_boss"],
	# Ato III, chefes (WP12): a prensa range na Vindima, a ária na Prima-Donna, o gole no Varo, o vidro na Condessa
	"boss_vindima": ["press_creak", "nature", "golem_crumble"], "boss_prima_donna": ["aria", "shrill_note", "die_boss"],
	"boss_varo": ["gulp", "", "die_boss"], "boss_countess": ["mirror_hum", "", "mirror_crack"], "boss_ressoa": ["canon", "", "die_boss"],
	# Chefes de Mundo (momentos-do-mundo §10): bancos que já existem (javali/alce sem voz própria ainda)
	"ancestral_boar": ["bear_growl", "earth", "die_boss"], "ancient_elk": ["nature", "nature", "golem_crumble"],
	"ruins_basilisk": ["salamander_hiss", "salamander_hiss", "golem_crumble"], "war_rhino": ["war_drum", "troll_grunt", "troll_die"],
	"iron_wolf_king": ["dire_howl", "wolf_snarl", "dire_howl"], "porcelain_stag": ["bells", "bells", "mirror_crack"],
	"wb_iron_wolf": ["dire_howl", "wolf_snarl", ""], "wb_platform_warrior": ["orc", "orc", ""], "wb_ruin_statue": ["golem_rumble", "", "golem_crumble"],
	# Ato IV (O Enxame Vivo, WP12, GDD ato4 §10.2): o enxame não fala; estala a quitina (luta), chia (skill) e esmaga úmido (morte).
	# A ninhada não muda a voz (mesmo prefixo de família). Sinapse morta = "silêncio" (o ferino); nó caído = estouro úmido.
	"gnawer": ["chitin_click", "swarm_hiss", "wet_squash"], "leaper": ["chitin_click", "swarm_hiss", "wet_squash"],
	"brood_leaper": ["chitin_click", "swarm_hiss", "wet_squash"], "sporecaster": ["chitin_click", "swarm_hiss", "wet_squash"],
	"carapace": ["chitin_click", "swarm_hiss", "wet_squash"], "hatched_carapace": ["chitin_click", "swarm_hiss", "wet_squash"],
	"root_maw": ["chitin_click", "swarm_hiss", "wet_squash"], "taken_": ["chitin_click", "swarm_hiss", "wet_squash"],
	"synapse": ["", "swarm_hiss", "synapse_silence"], "grand_synapse": ["", "swarm_hiss", "synapse_silence"], "mother_synapse": ["", "swarm_hiss", "synapse_silence"],
	"hive_node": ["", "", "node_burst"], "thresher_node": ["", "", "node_burst"], "brood_node": ["", "", "node_burst"], "chamber_node": ["", "", "node_burst"],
	"pedestal_": ["", "", "node_burst"],
	# Ato IV, chefes do Enxame (WP8; banco próprio no WP12)
	"boss_thresher": ["chitin_click", "swarm_hiss", "wet_squash"], "boss_cocoon_grandmother": ["chitin_click", "swarm_hiss", "die_boss"],
	"boss_brood_queen": ["chitin_click", "swarm_hiss", "wet_squash"], "boss_grand_valve": ["digest", "swarm_hiss", "die_boss"],
	"boss_nest_mother": ["node_heartbeat", "swarm_hiss", "die_boss"], "boss_choir": ["synapse_hum", "swarm_hiss", "die_boss"],
	"boss_choir_heart": ["node_heartbeat", "swarm_hiss", "die_boss"], "hive_node_chorus": ["", "", "node_burst"],
	# R2 M6: chefes da raide com a voz da origem (Vozes = sinapses, Boca/Tomado/Guardiã = enxame, Coro/Crisálida = coral/casulo)
	"boss_r2_voice_": ["synapse_hum", "swarm_hiss", "synapse_silence"], "boss_r2_root_maw": ["digest", "root_rise", "die_boss"],
	"boss_r2_first_taken": ["chitin_click", "swarm_hiss", "die_boss"], "boss_r2_comb_keeper": ["wasp_buzz", "hive_crack", "die_boss"],
	"boss_r2_choir": ["synapse_hum", "swarm_hiss", "die_boss"], "boss_r2_chrysalis": ["node_heartbeat", "swarm_hiss", "egg_hatch"],
	"boss_r2_moth": ["wasp_buzz", "whoosh_magic", "wasp_die"],
	# R3 M6 (O Trono Rubro): bancos do Ato V. Juramentados bradam como Votivos; o Bruto é trol; a Balança range e martela; a Fornalha ferve
	"boss_r3_sworn_": ["votive_cry", "swing", "die_boss"], "boss_r3_crowned_brute": ["troll_growl", "troll_slam", "troll_die"],
	"boss_r3_standard_bearer": ["war_drum", "drum_beat", "die_boss"], "boss_r3_scales": ["cart_creak", "forge_hammer", "golem_crumble"],
	"boss_r3_living_furnace": ["lava_bubble", "forge_hammer", "golem_crumble"], "boss_r3_executioner": ["war_drum", "hit_chop", "die_boss"],
	"boss_r3_herald": ["tribute_horn", "dire_howl", "die_boss"], "boss_r3_herald_risen": ["tribute_horn", "hound_howl", "die_boss"],
	"sworn_standard": ["", "drum_beat", "altar_break"], "sworn_blade": ["votive_cry", "swing", "die_monster"], "scale_weight": ["", "", "golem_crumble"],
	"molten_drop": ["", "", "lava_bubble"], "offering_altar": ["", "drum_beat", "altar_break"], "throne_echo_": ["votive_cry", "swing", "die_monster"],
	"voice_node": ["", "", "node_burst"], "chrysalis_node": ["", "", "node_burst"], "comb_larva": ["", "", "wet_squash"],     # R2 M6: lacaios "choir_lobe": ["", "", "synapse_silence"], "hive_egg": ["", "", "egg_hatch"],
	# Ato V, os Votivos (WP3; banco próprio no WP12, GDD ato5 §10.2): "votive_" cobre Lâminas, Estandartes, Fundidos, Carrascos e
	# os Ecos (brado votive_cry ao entrar em luta); cães de brasa uivam (hound_howl); o altar bate o tambor e racha como sino (altar_break)
	"votive_": ["votive_cry", "swing", "die_monster"], "ember_hound": ["hound_howl", "wolf_snarl", "die_monster"],
	"rubro_brute": ["troll_grunt", "troll_grunt", "troll_die"], "tribute_altar": ["", "drum_beat", "altar_break"],
	# Ato V, chefes votivos (WP8; banco próprio no WP12): bancos que já existem
	"boss_hargo": ["war_drum", "votive_cry", "die_boss"], "boss_houndmistress": ["hound_howl", "wolf_snarl", "dire_howl"],
	"boss_lanista": ["war_drum", "orc", "die_boss"], "boss_founder": ["golem_rumble", "troll_slam", "golem_crumble"],
	"boss_eternal_champion": ["war_drum", "votive_cry", "die_boss"], "herald": ["tribute_horn", "dire_howl", "die_boss"],
	"boss_red_throne": ["golem_rumble", "troll_slam", "golem_crumble"], "hargo_blade": ["votive_cry", "swing", "die_monster"],
	"hunt_hound": ["hound_howl", "wolf_snarl", "die_monster"], "champion_echo": ["votive_cry", "swing", "die_monster"], "herald_echo": ["votive_cry", "swing", "die_monster"],
	# R1 Coração da Fenda (M5): bancos do Ato III que já existem. Conselho = sineta (Cerimônias), leque (Bailarino), cânone (Maestro);
	# Matriarca suspira e bebe; Alfa com guizos e uivo; Noiva = vidro que canta e racha; Vessaline = fanfarra, a Erguida = ária
	"boss_host_ceremony": ["festim_bell", "toast_clink", "die_boss"], "boss_host_dancer": ["fan_open", "fan_open", "die_boss"],
	"boss_host_maestro": ["canon", "shrill_note", "die_boss"], "boss_thirst_matriarch": ["thirst_sigh", "gulp", "die_boss"],
	"boss_parade_alpha": ["hound_bells", "dire_howl", "die_boss"], "boss_mirror_bride": ["mirror_hum", "mirror_flash", "mirror_crack"],
	"boss_vessaline": ["cortege_horn", "fan_open", "die_boss"], "boss_vessaline_risen": ["aria", "fan_open", "die_boss"],
	"parade_hound": ["hound_bells", "hound_bells", "die_monster"], "veil_bud": ["", "", "nature"], "crown_reflection": ["mirror_hum", "", "mirror_crack"],
}
## Skill com som próprio na fase ativa (no lugar do vento da arma) e no impacto (no lugar do som do tema).
const CAST_SOUND := {"mob_drum_beat": "war_drum", "mob_war_drum": "war_drum", "mob_net_throw": "net",
	# Kharzun: a fumaça avisa o Assassino/Matador antes do bote (aviso curto do plano, §7)
	"mob_shadow_step": "smoke_vanish", "mob_slayer_vanish": "smoke_vanish", "mob_slayer_execute": "smoke_vanish",
	# Estandartes de Clã (Pedra e Forja): o pé do mastro batendo na pedra ao pulsar
	"mob_stone_mend": "banner_plant", "mob_forge_embers": "banner_plant",
	# Mata dos Zumbidos: o rugido da Ursa-Mãe e a colmeia soltando o enxame
	"mob_bear_roar": "bear_roar", "mob_hive_swarm": "wasp_buzz", "mob_entangle": "nature", "mob_call_pack": "wolf_howl", "mob_call_boar": "drum_beat", "mob_call_rabbits": "drum_beat", "mob_call_deer": "drum_beat",
	# Ato III (WP12): o leque-lâmina abre no salto; o Incensário sopra o Fumo Doce
	"mob_fan_leap": "fan_open", "mob_first_fan_leap": "fan_open", "mob_sweet_smoke": "smoke_hiss",
	"mob_wb_rhino_drum": "war_drum",
	# R1 (M5): as skills dos chefes da raide não são boss_signature (SIG_WARN só aceita assinatura): som próprio na fase ativa
	"mob_r1_council_toast": "toast_clink", "mob_r1_council_canon": "canon", "mob_r1_matriarch_goblet": "thirst_sigh", "mob_r1_matriarch_font": "gulp",
	"mob_r1_alpha_howl": "dire_howl", "mob_r1_bride_vows": "mirror_hum", "mob_r1_bride_vows_fast": "mirror_hum", "mob_r1_bride_vows_cracked": "mirror_hum",
	"mob_r1_bride_vows_fast_cracked": "mirror_hum", "mob_r1_bride_bouquet": "bells", "mob_r1_vess_stage": "cortege_horn", "mob_r1_echo_crown": "bells",
	"mob_r1_echo_mirrors": "mirror_hum",     # Corredor de Espelhos (a Coroa Vazia do Eco)
	# R2 M6 (Coração da Colmeia): o que se ouve na fase ativa
	"mob_r2_voice_pulse": "synapse_hum", "mob_r2_voice_shell": "chitin_click", "mob_r2_voice_unison": "unison_voice", "mob_r2_voice_plant": "creep_hiss",
	"mob_r2_voice_roots": "root_rise", "mob_r2_maw_roots": "root_rise", "mob_r2_maw_spit": "egg_hatch", "mob_r2_maw_sweep": "swing", "mob_r2_taken_sow": "smoke_hiss",
	"mob_r2_comb_marks": "wasp_buzz", "mob_r2_comb_honey": "acid_tide", "mob_r2_comb_honey_fast": "acid_tide", "mob_r2_comb_honey_cracked": "acid_tide",
	"mob_r2_comb_honey_fast_cracked": "acid_tide", "mob_r2_chrys_spores": "smoke_hiss", "mob_r2_chrys_silk": "net", "mob_r2_chrys_brood": "egg_hatch",
	"mob_r2_moth_dust": "wasp_buzz", "mob_r2_moth_dust_linger": "wasp_buzz", "mob_r2_moth_beat": "wind", "mob_r2_moth_swoop": "whoosh", "mob_r2_heart_pulse": "heart_pulse",
	# R3 M6 (O Trono Rubro)
	"mob_r3_sworn_volley": "bow", "mob_r3_sworn_chains": "drum_beat", "mob_r3_sworn_fan": "cortege_march", "mob_r3_brute_roar": "troll_growl",
	"mob_r3_bearer_call": "war_drum", "mob_r3_scales_weigh": "bells", "mob_r3_scales_weigh_fast": "bells", "mob_r3_scales_weigh_heroic": "bells",
	"mob_r3_scales_weigh_fast_heroic": "bells", "mob_r3_scales_beam": "cart_creak", "mob_r3_scales_beam_alt": "cart_creak", "mob_r3_scales_pans": "fire",
	"mob_r3_scales_pans_alt": "fire", "mob_r3_furnace_slag": "lava_bubble", "mob_r3_furnace_remelt": "forge_hammer", "mob_r3_furnace_remelt_fast": "forge_hammer",
	"mob_r3_furnace_spouts": "lava_bubble", "mob_r3_exec_sentence": "drum_beat", "mob_r3_exec_duel": "war_drum", "mob_r3_exec_duel_fast": "war_drum",
	"mob_r3_herald_hunt": "tribute_horn", "mob_r3_herald_trench": "fire", "mob_r3_herald_trench_linger": "fire", "mob_r3_throne_duel": "war_drum"}
const EFFECT_SOUND := {"mob_tide_pull": "tide", "mob_tide_wave": "tide", "mob_tide_geysers": "tide",
	"mob_troll_slam": "troll_slam", "mob_rock_quake": "troll_slam",
	"mob_boulder_toss": "boulder", "mob_basalt_stomp": "troll_slam", "mob_brute_quake": "troll_slam",
	# Ato III (WP12): a nota aguda do Coro estoura no chão; a taça do Folião/Varo quebra no alvo
	"mob_shrill_note": "shrill_note", "mob_goblet_throw": "goblet_break", "mob_varo_goblet": "goblet_break",
	# R1 (M5): Beijo que drena, taça/coroa que quebram, investida pela avenida, Votos (o espelho brilha), vidro da estufa caindo
	"mob_r1_matriarch_kiss": "thirst_drain", "mob_r1_matriarch_goblet": "goblet_break", "mob_r1_echo_crown": "goblet_break", "mob_r1_alpha_charge": "earth", "mob_r1_alpha_bite": "wolf_snarl",
	"mob_r1_bride_vows": "mirror_flash", "mob_r1_bride_vows_fast": "mirror_flash", "mob_r1_bride_vows_cracked": "mirror_flash",
	"mob_r1_bride_vows_fast_cracked": "mirror_flash", "mob_r1_vess_glass": "mirror_crack", "mob_r1_vess_glass_linger": "mirror_crack",
	"mob_r1_echo_mirrors": "mirror_flash",
	# R2 M6: no impacto
	"mob_r2_voice_bite": "hit_pierce", "mob_r2_voice_gulp": "gulp", "mob_r2_maw_bite": "wet_squash", "mob_r2_maw_swallow": "gulp", "mob_r2_taken_reap": "hit_chop",
	"mob_r2_comb_claw": "chitin_click", "mob_r2_comb_honey": "acid_splash", "mob_r2_comb_honey_fast": "acid_splash", "mob_r2_comb_honey_cracked": "acid_splash",
	"mob_r2_comb_honey_fast_cracked": "acid_splash", "mob_r2_moth_claw": "hit_pierce", "mob_r2_moth_swoop": "earth",
	# R3 M6: no impacto
	"mob_r3_sworn_volley": "hit_pierce", "mob_r3_sworn_strikes": "hit_chop", "mob_r3_sworn_chains": "chain_break", "mob_r3_brute_smash": "troll_slam", "mob_r3_brute_smash_twice": "troll_slam",
	"mob_r3_bearer_pole": "hit_blunt", "mob_r3_scales_sweep": "hit_blunt", "mob_r3_scales_weigh": "goblet_break", "mob_r3_scales_weigh_fast": "goblet_break",
	"mob_r3_scales_weigh_heroic": "goblet_break", "mob_r3_scales_weigh_fast_heroic": "goblet_break", "mob_r3_scales_beam": "earth", "mob_r3_scales_beam_alt": "earth",
	"mob_r3_scales_pans": "impact_fire", "mob_r3_scales_pans_alt": "impact_fire", "mob_r3_furnace_fist": "hit_blunt", "mob_r3_furnace_spouts": "impact_fire",
	"mob_r3_exec_axe": "hit_chop", "mob_r3_exec_sentence": "chain_break", "mob_r3_herald_trench": "impact_fire", "mob_r3_herald_trench_linger": "impact_fire"}
## Aura de monstro (MonsterDef.aura) que soa em laço enquanto o dono vive: o tambor do Agitador.
## Assinaturas dos chefes (design/gdd/act2-boss-signatures.md): aviso quando o desenho aparece no chão.
## skill -> [fase do skill_cast em que o desenho aparece, sons...]. Toca cheio: o aviso é para o grupo todo.
## Três Botes avisa só no 1º bote (os outros já têm o rosnado da voz).
const SIG_WARN := {
	"mob_tide_flood": ["active", "sig_warn", "tide"],              # ilhas aparecem
	"mob_drum_frenzy": ["active", "sig_warn", "war_drum"],         # o canal começa
	"mob_troll_avalanche": ["startup", "sig_warn", "golem_rumble"],   # 2,5 s de preparo: a montanha ronca
	"mob_marksman_brand": ["active", "sig_warn"],                  # marcas nas vítimas
	"mob_ghar_wall": ["active", "sig_warn", "block"],              # os escudos travam
	"mob_dire_pounce": ["startup", "sig_warn"],                    # faixa do 1º bote
	"mob_shazka_twins": ["active", "sig_warn", "smoke_vanish"],    # some na fumaça (as cópias saem dela)
	"mob_ulgra_stampede": ["active", "sig_warn", "wolf_howl"],     # faixas do estouro no chão
	"mob_gorbash_waves": ["active", "sig_warn", "golem_rumble"],   # anéis das pisadas no chão
	"mob_kragmar_temper": ["active", "sig_warn", "forge_hammer"],  # círculos das poças no chão (o martelo bate na lava)
	"mob_durgash_throneaxe": ["active", "sig_warn", "war_drum"],   # círculo dourado na vítima (o trono chama o machado)
	"mob_vindima_press": ["active", "sig_warn", "press_creak"],     # o puxão das vinhas e o círculo da prensa: o fuso range
	"mob_prima_aria": ["active", "sig_warn", "aria"],              # os três anéis da ária no chão: três notas que sobem
	"mob_vess_cortege": ["active", "sig_warn", "cortege_horn"],    # as 4 faixas do cortejo: a fanfarra desafinada
	"mob_r1_council_cortege": ["active", "sig_warn", "cortege_horn"],     # R1: o cortejo do Bailarino (o mesmo som do da Vessaline)
	"mob_echo_thirst": ["active", "sig_warn", "thirst_sigh"],      # marca dourada (dividir) ou roxa (espalhar): o suspiro da Velada
	"mob_varo_banquet": ["active", "sig_warn", "gulp"],            # o canal do Banquete começa (ele bebe do barril)
	"mob_countess_gaze": ["startup", "sig_warn", "mirror_hum"],    # 3 s de preparo: os Espelhos de Pé sobem (vidro cantando)
	"mob_ressoa_canon": ["active", "sig_warn", "canon"],           # as marcas do Cânone nas vítimas: a frase em três vozes
	"mob_read_name": ["active", "sig_warn", "smoke_vanish"],       # Escrivão de Azhar: a leitura começa (interrompa!)
	"mob_roll_call": ["startup", "sig_warn", "mirror_hum"],        # 3 s de preparo da Chamada: as estantes se erguem
	# Chefes de Mundo: o desenho aparece no chão (faixas, anéis, marcas, ilhas)
	"mob_wb_boar_trail": ["active", "sig_warn", "earth"], "mob_wb_elk_eruption": ["active", "sig_warn", "golem_rumble"],
	"mob_wb_bas_gaze": ["active", "sig_warn", "salamander_hiss"], "mob_wb_rhino_trample": ["active", "sig_warn", "war_drum"],
	"mob_wb_wolf_hunt": ["active", "sig_warn", "dire_howl"], "mob_wb_stag_flare": ["active", "sig_warn", "bells"],
	# Ato IV (WP8): círculos nos que pisam no chão vivo, ovos, ovo pesado, maré/ilhas, canal, veias do pulso, lobos, meia arena
	# (WP12: banco próprio do enxame; o Uníssono ainda toca uma voz por lobo canalizando, ver _unison_voices)
	"mob_thresher_roots": ["active", "sig_warn", "root_rise"], "mob_granny_hatch": ["active", "sig_warn", "egg_hatch"], "mob_granny_hatch_f3": ["active", "sig_warn", "egg_hatch"],
	"mob_queen_heavy_egg": ["active", "sig_warn", "heavy_egg"], "mob_valve_tide": ["active", "sig_warn", "acid_tide"], "mob_valve_tide_f3": ["active", "sig_warn", "acid_tide"],
	"mob_valve_digest": ["active", "sig_warn", "digest"], "mob_mother_pulse": ["active", "sig_warn", "heart_pulse"], "mob_mother_pulse_f4": ["active", "sig_warn", "heart_pulse"],
	"mob_choir_unison": ["active", "sig_warn", "unison_voice"], "mob_choir_unison_f3": ["active", "sig_warn", "unison_voice"], "mob_r2_choir_unison_heroic": ["active", "sig_warn", "unison_voice"], "mob_heart_tide": ["active", "sig_warn", "living_tide"],
	# Ato V (WP8): bandeira que chama, caçada, desafio, maré de escória, molde, glória, correntes, muralha/gota/maré do Trono
	"mob_hargo_call": ["active", "sig_warn", "war_drum"], "mob_hm_hunt": ["active", "sig_warn", "dire_howl"], "mob_hm_hunt_f3": ["active", "sig_warn", "dire_howl"],
	"mob_lanista_duel": ["active", "sig_warn", "war_drum"], "mob_founder_tide": ["active", "sig_warn", "golem_rumble"], "mob_founder_tide_f3": ["active", "sig_warn", "golem_rumble"],
	"mob_founder_mold": ["active", "sig_warn", "golem_rumble"], "mob_champ_echoes": ["active", "sig_warn", "war_drum"], "mob_herald_chains": ["active", "sig_warn", "drum_beat"],
	"mob_throne_wall": ["active", "sig_warn", "war_drum"], "mob_throne_marks": ["active", "sig_warn", "bells"], "mob_throne_tide": ["active", "sig_warn", "nature"],
	"mob_dg60_hargo_chains": ["active", "sig_warn", "drum_beat"], "mob_dg60_hound_prey": ["active", "sig_warn", "dire_howl"],     # Arena Eterna (M1)
	"mob_dg60_champ_glory": ["active", "sig_warn", "bells"], "mob_dg60_champ_duel": ["active", "sig_warn", "war_drum"],
	# Masmorras grandes do 60, as outras quatro (M3): assinaturas novas/heroicas dos chefes
	"mob_dg60_captain_muster": ["active", "sig_warn", "war_drum"], "mob_dg60_widow_stay": ["active", "sig_warn", "thirst_sigh"], "mob_dg60_vargo_bleed": ["active", "sig_warn", "drum_beat"],
	"mob_dg60_vargo_feast": ["active", "sig_warn", "gulp"], "mob_dg60_crypt_breath": ["active", "sig_warn", "bells"], "mob_dg60_crypt_embrace": ["active", "sig_warn", "press_creak"],
	"mob_dg60_lich_phylactery": ["active", "sig_warn", "heavy_egg"], "mob_dg60_lich_winter": ["active", "sig_warn", "golem_rumble"], "mob_dg60_crossbow_siege": ["active", "sig_warn", "war_drum"],
	"mob_dg60_ulgra_hunt": ["active", "sig_warn", "wolf_howl"], "mob_dg60_kragmar_ingot": ["active", "sig_warn", "forge_hammer"], "mob_dg60_ghar_honor": ["active", "sig_warn", "war_drum"],
	"mob_dg60_durgash_chains": ["active", "sig_warn", "drum_beat"], "mob_dg60_durgash_quake": ["active", "sig_warn", "golem_rumble"], "mob_dg60_varo_toast": ["active", "sig_warn", "bells"],
	"mob_dg60_prima_duet": ["active", "sig_warn", "aria"], "mob_dg60_countess_duel": ["active", "sig_warn", "mirror_hum"], "mob_dg60_ressoa_tutti": ["active", "sig_warn", "canon"],
	"mob_dg60_ressoa_crescendo": ["active", "sig_warn", "unison_voice"], "mob_dg60_echo_last_sip": ["active", "sig_warn", "press_creak"], "mob_dg60_thresher_hunt": ["active", "sig_warn", "root_rise"],
	"mob_dg60_granny_silk": ["active", "sig_warn", "egg_hatch"], "mob_dg60_valve_bubbles": ["active", "sig_warn", "acid_tide"], "mob_dg60_queen_buzz": ["active", "sig_warn", "heart_pulse"],
	"mob_dg60_mother_heartbeat": ["active", "sig_warn", "heart_pulse"],
}
## Impacto/quebra das assinaturas (id do skill_effect, inclusive os que não são skill: BossSignatures.*_FX).
const SIG_EFFECT := {
	"mob_tide_flood": "tide", "mob_troll_avalanche": "troll_slam",
	BossSignatures.COVER_BREAK_FX: "golem_crumble", BossSignatures.CHANNEL_BREAK_FX: "drum_tear",
	BossSignatures.COUNTER_FX: "troll_slam",
	"mob_ulgra_stampede": "earth", "mob_gorbash_waves": "troll_slam", BossSignatures.DECOY_FX: "smoke_vanish",
	"mob_kragmar_temper": "lava_bubble",
	"mob_durgash_throneaxe": "troll_slam",
	"mob_vindima_press": "press_slam", "mob_prima_aria": "shrill_note",
	"mob_vess_cortege": "cortege_march", "mob_r1_council_cortege": "cortege_march", "mob_echo_thirst": "thirst_drain",
	"mob_varo_banquet": "toast_clink", "mob_countess_gaze": "mirror_flash", "mob_ressoa_canon": "shrill_note",
	"mob_read_name": "smoke_vanish", "mob_roll_call": "mirror_flash",
	"mob_wb_boar_trail": "earth", "mob_wb_elk_eruption": "golem_crumble", "mob_wb_bas_gaze": "golem_crumble",
	"mob_wb_rhino_trample": "troll_slam", "mob_wb_wolf_hunt": "troll_slam", "mob_wb_stag_flare": "mirror_flash",
	BossSignatures.MIRROR_RISE_FX: "mirror_hum", BossSignatures.MIRROR_CRACK_FX: "mirror_crack",
	"mob_thresher_roots": "root_burst", "mob_granny_hatch": "egg_hatch", "mob_granny_hatch_f3": "egg_hatch", "mob_queen_heavy_egg": "egg_slam",
	"mob_valve_tide": "acid_splash", "mob_valve_tide_f3": "acid_splash", "mob_valve_digest": "acid_splash", "mob_mother_pulse": "vein_burst", "mob_mother_pulse_f4": "vein_burst",
	"mob_choir_unison": "unison_snap", "mob_choir_unison_f3": "unison_snap", "mob_r2_choir_unison_heroic": "unison_snap", "mob_heart_tide": "root_burst",
	"mob_hargo_call": "war_drum", "mob_hm_hunt": "troll_slam", "mob_hm_hunt_f3": "troll_slam", "mob_lanista_duel": "war_drum",
	"mob_founder_tide": "golem_crumble", "mob_founder_tide_f3": "golem_crumble", "mob_founder_mold": "golem_crumble", "mob_champ_echoes": "war_drum",
	"mob_herald_chains": "troll_slam", "mob_throne_wall": "troll_slam", "mob_throne_marks": "goblet_break", "mob_throne_tide": "earth",
	"mob_dg60_hargo_chains": "troll_slam", "mob_dg60_hound_prey": "troll_slam", "mob_dg60_champ_glory": "goblet_break", "mob_dg60_champ_duel": "war_drum",
	# Masmorras grandes do 60 (M3)
	"mob_dg60_captain_muster": "troll_slam", "mob_dg60_widow_stay": "war_drum", "mob_dg60_vargo_bleed": "thirst_drain", "mob_dg60_vargo_feast": "goblet_break",
	"mob_dg60_crypt_breath": "troll_slam", "mob_dg60_crypt_embrace": "press_slam", "mob_dg60_lich_phylactery": "egg_slam", "mob_dg60_lich_winter": "earth",
	"mob_dg60_crossbow_siege": "troll_slam", "mob_dg60_ulgra_hunt": "troll_slam", "mob_dg60_kragmar_ingot": "golem_crumble", "mob_dg60_ghar_honor": "war_drum",
	"mob_dg60_durgash_chains": "troll_slam", "mob_dg60_durgash_quake": "earth", "mob_dg60_varo_toast": "toast_clink", "mob_dg60_prima_duet": "shrill_note",
	"mob_dg60_countess_duel": "mirror_flash", "mob_dg60_ressoa_tutti": "goblet_break", "mob_dg60_ressoa_crescendo": "unison_snap", "mob_dg60_echo_last_sip": "press_slam",
	"mob_dg60_thresher_hunt": "root_burst", "mob_dg60_granny_silk": "root_burst", "mob_dg60_valve_bubbles": "acid_splash", "mob_dg60_queen_buzz": "earth",
	"mob_dg60_mother_heartbeat": "vein_burst",
}
const AURA_SOUND := {"agitator": "drum_beat", "agitator_boss": "drum_beat", "clan_wolf": "drum_beat", "festim": "festim_bell", "sede": "thirst_sigh", "sense_sight": "drum_beat",
	# Ato IV (WP12): o elo da sinapse zumbe baixo enquanto liga o bando (o Coro e os pedestais do elo/casca também)
	"synapse": "synapse_hum", "synapse_link": "synapse_hum", "synapse_great": "synapse_hum", "choir": "synapse_hum",
	"pedestal_link": "synapse_hum", "pedestal_shell": "synapse_hum",
	"votive_banner": "drum_beat", "votive_banner_g2": "drum_beat"}     # Ato V: o tambor do Porta-Estandarte
const AURA_BEAT := 0.6           # s entre batidas do laço da aura
## Monstro sem aura que soa em laço enquanto vive (id -> som): o Incensário chiando o Fumo Doce.
## Ato IV: os nós da colmeia batem como coração (NODE_BEAT, o mesmo relógio para todos: o chão "bate" junto).
const MOB_LOOP := {"living_censer": "smoke_hiss", "hive_node": "node_heartbeat", "thresher_node": "node_heartbeat",
	"brood_node": "node_heartbeat", "chamber_node": "node_heartbeat"}
const NODE_BEAT := CreepView.PULSE_PERIOD_S  # s entre batidas do nó = pulso do chão (GDD ato4 §7.4)
## Som de laço mais longo que a batida do tambor: s entre dois toques do MESMO monstro (o resto segue AURA_BEAT).
const LOOP_EVERY := {"festim_bell": 1.8, "thirst_sigh": 2.6, "smoke_hiss": 2.2, "synapse_hum": 1.3, "node_heartbeat": NODE_BEAT}
## Uníssono Faminto (Coro, ato4 §10.2): cada lobo canalizando soa uma nota do acorde (por índice) e o tom sobe até o fim do canal.
const UNISON_NOTES := [1.0, 1.26, 1.5]          # tríade: 3 lobos; quebrar um = o acorde perde a nota dele
const UNISON_RISE := 0.5                        # × no tom no fim do canal (sobe de 1,0 a 1,5)
const UNISON_BEAT := 0.9
## Biomassa (ato4 §7.4/§10.2): passo úmido do jogador em cima (1 a cada CREEP_STEP_M andados) e chiado 1 vez quando o devorar pega.
const CREEP_STEP_M := 1.9
## Vida do Forte (ato4 §10.2): martelo na Trincheira até a obra fechar, carroça de sementes rangendo e o sino no alarme.
## mapa -> {pos, missão que cala, s entre toques, m até onde o som "chega perto"}
## `sound` = outro som no lugar da estaca (padrão stake_hammer). Forjas de Bronze (ato5 §10.2): a Forja-Mãe martela o tempo todo.
const PLACE_HAMMERS := {"city_semeadura": {"pos": Vector2(0.0, 51.0), "until": "hx4_wall", "every": 2.4, "near": 30.0},
	"field_forge": {"pos": Vector2(4.0, -65.0), "every": 1.9, "near": 36.0, "sound": "forge_hammer"}}
## Tributo (ato5 §7.4/§10.2): tambor distante em cada limiar que sobe (25/50/75), o tom sobe TRIBUTE_DRUM_PITCH por limiar;
## trompa no 100 e quando o Arauto é chamado (os dois saem juntos: uma trompa só em TRIBUTE_HORN_GAP s).
const TRIBUTE_DRUM_PITCH := 0.12
const TRIBUTE_HORN_GAP := 4.0
const CART_SOUND_MAPS := {"city_semeadura": "cart_creak"}     # carroça (carry cart/cart_draft) andando rangendo
const CART_RANGE := 16.0
const CART_BEAT := 2.2
## Sinos do lugar (mapa -> ponto do campanário, missão que os cala, s entre peais, m até onde o som "chega perto"):
## Lumeria toca até os Sinos Mudos (L1, hx3_bells); longe do campanário o peal soa do ponto a `near` m (fraco, mas sempre).
const PLACE_BELLS := {"city_lumeria": {"pos": Vector2(0.0, -6.0), "until": "hx3_bells", "every": 6.0, "near": 32.0},
	"elf_city": {"pos": Vector2(0.0, -10.0), "since": "el6_king", "every": 14.0, "near": 30.0}}     # faixa élfica viva: sino de luto pelo Rei
## Buff de monstro que pulsa enquanto dura: a carne do troll se fechando (MobSystem.update_regen). Um pulso por
## vez no mapa (o mais perto), a cada BUFF_BEAT s.
const BUFF_SOUND := {"troll_regen": "troll_regen"}
const BUFF_BEAT := 1.6
## Laços do lugar (Kharzun): lava borbulhando no ponto de lava mais perto e martelo na bigorna dos ferreiros/fundidores.
const LAVA_RANGE := 16.0         # m da borda da lava ao jogador
const LAVA_BEAT := 1.7
const HAMMER_NPCS := {"dwarf_smith": true, "kharzun_smith": true, "forge_dwarf_a": true, "forge_dwarf_b": true,
	"elf_smith": true}      # faixa élfica viva: forja da Thalindra
const HAMMER_RANGE := 18.0
const HAMMER_BEAT := 2.6
## Missão concluída que soa no mundo (a corrente das Minas parte quando os escravos são soltos).
const QUEST_SOUND := {"hx_mines": "chain_break"}
const SCAN_EVERY := 0.2          # s entre varreduras dos monstros do mapa (quem entrou em luta, auras)
const VOICE_GAP := 0.5           # s entre duas vozes iguais (bando que acorda junto não vira coro)

static var _inst: Sfx = null

var main                                   # Main (mapa atual)
var bank: Dictionary = {}                  # nome -> Array[AudioStream]
var _players: Array[AudioStreamPlayer3D] = []
var _ui_players: Array[AudioStreamPlayer] = []
var _next := 0
var _ui_next := 0
var _last_at: Dictionary = {}              # nome -> tempo (s) do último toque
var _quiet_until := 0.0                    # equipar/itens do carregamento não soam
var _gold := -1
var played: Dictionary = {}                # nome -> vezes que tocou (o smoke imprime)
var _scan := 0.0
var _beat := 0.0
var _buff_beat := 0.0
var _lava_beat := 0.0
var _hammer_beat := 0.0
var _bell_beat := 0.0
var _loop_at: Dictionary = {}              # id do monstro -> tempo (s) do último toque do laço (LOOP_EVERY)
var _angry: Dictionary = {}                # id do monstro -> true (já em luta na última varredura)
var _voice_at: Dictionary = {}             # voz -> tempo (s) da última
var _unison_beat := 0.0
var _place_hammer_beat := 0.0
var _cart_beat := 0.0
var _step_m := 0.0                         # m andados em cima da biomassa desde o último passo úmido
var _step_from := Vector3.INF
var _devour := false                       # jogador tinha devorar no quadro anterior
var _receding: Dictionary = {}             # id do nó morto -> Vector3 (recuando; some = suspiro)

## Toca um som de interface (cliques, janelas). Sem Sfx na árvore (testes, ferramentas), não faz nada.
## Contagem do que tocou nesta partida (smoke/revisão).
static func played_summary() -> String:
	if not is_instance_valid(_inst):
		return "sem Sfx"
	var keys: Array = _inst.played.keys()
	keys.sort()
	return ", ".join(keys.map(func(k): return "%s=%d" % [k, _inst.played[k]]))

static func ui(sound: String) -> void:
	if is_instance_valid(_inst):
		_inst.play_ui(sound)

func _ready() -> void:
	_inst = self
	AudioSettings.load_and_apply()
	_load_bank()
	for i in POOL:
		var p := AudioStreamPlayer3D.new()
		p.bus = &"SFX"
		p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED     # volume vem da distância ao jogador
		p.panning_strength = 0.6
		add_child(p)
		_players.append(p)
	for i in UI_POOL:
		var u := AudioStreamPlayer.new()
		u.bus = &"UI"
		add_child(u)
		_ui_players.append(u)
	_quiet_until = _now() + 2.0
	get_tree().node_added.connect(_on_node_added)
	Events.skill_cast.connect(_on_skill_cast)
	Events.skill_effect.connect(_on_skill_effect)
	Events.projectile_spawned.connect(_on_projectile)
	Events.damage_dealt.connect(_on_damage)
	Events.blocked_hit.connect(_on_block)
	Events.monster_shift.connect(_on_monster_shift)
	Events.shield_block.connect(_on_shield_block)
	Events.dodged.connect(_on_dodged)
	Events.entity_died.connect(_on_died)
	Events.level_up.connect(_on_level_up)
	Events.ultimate_ready.connect(func(id: int): _player_sound(id, "ult_ready", true))     # Carga Suprema cheia (R)
	Events.item_gained.connect(_on_item_gained)
	Events.card_found.connect(func(_id: int, _c: String): play_ui("gem"); play_ui("coins"))     # Carta de Monstro caiu no seu mapa
	Events.potion_used.connect(func(id: int, _s: int): _player_sound(id, "potion"))
	Events.equipment_changed.connect(_on_equipment_changed)
	Events.quest_accepted.connect(func(id: int, _q: String): _player_sound(id, "quest_accept", true))
	Events.quest_completed.connect(_on_quest_completed)
	Events.crafted.connect(func(id: int, _i: String, _c: int): _player_sound(id, "craft"))
	Events.gathered.connect(func(_m: String, _n: int, id: int): _player_sound(id, "gather"))
	Events.recall_cast.connect(_on_recall)
	Events.entity_changed_map.connect(_on_changed_map)
	Events.monster_emerged.connect(_on_emerged)
	Events.road_event_started.connect(_on_road_event)
	Events.creep_changed.connect(_on_creep_changed)
	Events.tribute_threshold.connect(_on_tribute_threshold)
	Events.tribute_herald.connect(_on_tribute_herald)
	Events.rift_changed.connect(_on_rift_changed)
	Events.boss_transition.connect(_on_boss_transition)

func _exit_tree() -> void:
	if _inst == self:
		_inst = null

func _now() -> float:
	return Time.get_ticks_msec() / 1000.0

## Lê o banco pelo prefixo (funciona no jogo exportado: list_directory vê os recursos importados).
func _load_bank() -> void:
	for f in ResourceLoader.list_directory(DIR):
		var file := String(f)
		if not (file.ends_with(".ogg") or file.ends_with(".wav")):
			continue
		var key := file.get_basename()
		key = key.substr(0, key.rfind("_"))
		var s: AudioStream = load(DIR + file)
		if s:
			if not bank.has(key):
				bank[key] = []
			bank[key].append(s)

# ---------------------------------------------------------------- tocar
## Som no mundo, no ponto `pos`. `mine` = do jogador/grupo (volume cheio; os outros saem mais baixos).
func play_at(sound: String, pos: Vector3, mine: bool = true, extra_db: float = 0.0, pitch: float = -1.0) -> void:
	if not bank.has(sound) or not _gap_ok(sound):
		return
	var p: SimEntity = Sim.player
	var d := 0.0 if p == null else pos.distance_to(p.position)
	if d >= FAR:
		return
	var g := 1.0 if d <= NEAR else 1.0 - (d - NEAR) / (FAR - NEAR)
	var db: float = float(VOL.get(sound, 0.0)) + linear_to_db(g) + extra_db + (0.0 if mine else OTHERS_DB)
	var pl := _voice(sound)
	if pl == null:
		return
	pl.stream = _pick(sound)
	pl.global_position = pos + Vector3(0, 1.0, 0)
	pl.volume_db = db
	pl.pitch_scale = randf_range(0.93, 1.07) if pitch <= 0.0 else pitch
	pl.set_meta("sound", sound)
	pl.play()
	played[sound] = int(played.get(sound, 0)) + 1

func play_ui(sound: String) -> void:
	if not bank.has(sound) or not _gap_ok(sound):
		return
	var u := _ui_players[_ui_next]
	_ui_next = (_ui_next + 1) % _ui_players.size()
	u.stream = _pick(sound)
	u.volume_db = float(VOL.get(sound, 0.0))
	u.pitch_scale = randf_range(0.97, 1.03)
	u.play()
	played[sound] = int(played.get(sound, 0)) + 1

func _pick(sound: String) -> AudioStream:
	var arr: Array = bank[sound]
	return arr[randi() % arr.size()]

func _gap_ok(sound: String) -> bool:
	var t := _now()
	if t - float(_last_at.get(sound, -1.0)) < MIN_GAP:
		return false
	_last_at[sound] = t
	return true

## Voz livre; se o nome já tem MAX_VOICES tocando, não toca; senão rouba a mais antiga do rodízio.
func _voice(sound: String) -> AudioStreamPlayer3D:
	var same := 0
	for pl in _players:
		if pl.playing and pl.get_meta("sound", "") == sound:
			same += 1
	if same >= MAX_VOICES:
		return null
	for i in _players.size():
		var pl := _players[(_next + i) % _players.size()]
		if not pl.playing:
			_next = (_next + i + 1) % _players.size()
			return pl
	var steal := _players[_next]
	_next = (_next + 1) % _players.size()
	return steal

# ---------------------------------------------------------------- quem
func _here(e: SimEntity) -> bool:
	return e != null and main != null and e.map_id == main.current_map_id

## Do jogador ou do grupo dele (e invocações): o mesmo critério dos números de dano.
func _mine(e: SimEntity) -> bool:
	var p: SimEntity = Sim.player
	if p == null or e == null:
		return false
	if e == p or e.owner_id == p.id:
		return true
	return p.party_id >= 0 and e.party_id == p.party_id

func _player_sound(id: int, sound: String, as_ui: bool = false) -> void:
	var p: SimEntity = Sim.player
	if p == null or id != p.id:
		return
	if as_ui:
		play_ui(sound)
	else:
		play_at(sound, p.position)

# ---------------------------------------------------------------- eventos
## Golpe físico: o vento da arma no começo da fase ativa. Magia demorada: o zumbido da preparação.
func _on_skill_cast(id: int, skill_id: String, phase: String) -> void:
	var e: SimEntity = Sim.get_entity(id)
	if not _here(e) or skill_id == "jump":
		return
	if skill_id == "dash":
		play_at("dodge", e.position, _mine(e), -2.0)
		return
	var s: SkillDef = GameData.skill_or_basic(skill_id)
	if s == null:
		return
	if e.kind == SimEntity.Kind.MONSTER:
		if phase == "startup" and GameData.skills.has(skill_id):      # skill de verdade, não o golpe básico
			_mob_voice(e, 1)
		if SIG_WARN.has(skill_id):
			_sig_warn(e, skill_id, phase)
		if CAST_SOUND.has(skill_id):
			if phase == "active":
				play_at(CAST_SOUND[skill_id], e.position)
			return
	var ranged := e.stats != null and RANGED_SOUND.has(e.stats.weapon_type)
	var whoosh := whoosh_of(e, s, ranged)
	if phase == "startup" and whoosh != "":
		_schedule_whoosh(e, s, whoosh)
	if phase == "startup" and s.kind != SkillDef.Kind.PHYSICAL and s.kind != SkillDef.Kind.HEAL and s.startup >= 0.2:
		play_at("cast", e.position, _mine(e))
	elif phase == "active" and s.kind == SkillDef.Kind.PHYSICAL and not ranged and whoosh == "":
		play_at("swing", e.position, _mine(e), -3.0 if e.kind == SimEntity.Kind.MONSTER else 0.0)

## Vento antes do impacto (pacote V2, 2026-11-23): skill de personagem (não o básico, não monstro) soa WHOOSH_LEAD s
## antes do tick do dano; golpe corpo a corpo = "whoosh" (no lugar do "swing" da fase ativa), magia rápida =
## "whoosh_magic" (a demorada já tem o "cast" da preparação). "" = sem vento.
const WHOOSH_LEAD := 0.08
const WHOOSH_MAGIC_MAX_STARTUP := 0.2
static func whoosh_of(e: SimEntity, s: SkillDef, ranged: bool) -> String:
	if e == null or s == null or e.kind == SimEntity.Kind.MONSTER or s.id.begins_with("basic_"):
		return ""
	if s.kind == SkillDef.Kind.PHYSICAL:
		return "" if ranged else "whoosh"
	if s.kind == SkillDef.Kind.MAGICAL and s.startup < WHOOSH_MAGIC_MAX_STARTUP:
		return "whoosh_magic"
	return ""

## Toca o vento WHOOSH_LEAD s antes do fim do preparo, se a skill ainda estiver no preparo (cancelada = nada).
func _schedule_whoosh(e: SimEntity, s: SkillDef, sound: String) -> void:
	var wait := s.startup - WHOOSH_LEAD
	if wait <= 0.01:
		play_at(sound, e.position, _mine(e))
		return
	var id := e.id
	get_tree().create_timer(wait).timeout.connect(_whoosh_now.bind(id, s, sound))

func _whoosh_now(id: int, s: SkillDef, sound: String) -> void:
	var e: SimEntity = Sim.get_entity(id)
	if _here(e) and e.state == SimEntity.State.CASTING and e.current_skill == s:
		play_at(sound, e.position, _mine(e))

## Impacto de skill (não do básico, que soa no golpe): som do tema no ponto mirado.
func _on_skill_effect(skill_id: String, origin: Vector3, aim: Vector3, _radius: float) -> void:
	if SIG_EFFECT.has(skill_id):
		if main != null and (Sim.ticking_map == "" or Sim.ticking_map == main.current_map_id):
			play_at(SIG_EFFECT[skill_id], origin)
		return
	if not GameData.skills.has(skill_id):
		return
	var s: SkillDef = GameData.skills[skill_id]
	var snd: String = EFFECT_SOUND.get(skill_id, THEME_SOUND.get(FxManager.theme_of(s), ""))
	if snd == "" and s.kind == SkillDef.Kind.MAGICAL:
		snd = "arcane"
	if snd == "":
		return
	var p: SimEntity = Sim.player
	var at := aim if s.target in [SkillDef.Target.GROUND, SkillDef.Target.TARGET] else origin
	var mine := p != null and origin.distance_to(p.position) < 1.5
	play_at(snd, at, mine or p == null)

## Aviso de assinatura de chefe (SIG_WARN) na fase em que o desenho aparece.
func _sig_warn(e: SimEntity, skill_id: String, phase: String) -> void:
	var row: Array = SIG_WARN[skill_id]
	if phase != str(row[0]):
		return
	if e.sig.has("seq") and str(e.sig["seq"].get("skill", "")) == skill_id:
		return                         # bote seguinte da sequência: só o 1º avisa
	for i in range(1, row.size()):
		play_at(str(row[i]), e.position)

func _on_projectile(pr: SimProjectile) -> void:
	var e: SimEntity = Sim.get_entity(pr.owner_id)
	if not _here(e) or e.stats == null:
		return
	var snd: String = RANGED_SOUND.get(e.stats.weapon_type, "")
	if snd != "" and (pr.skill == null or pr.skill.kind == SkillDef.Kind.PHYSICAL):
		play_at(snd, e.position, _mine(e))

func _on_damage(attacker_id: int, target_id: int, amount: int, crit: bool, blocked: bool, kind: String) -> void:
	if blocked or amount <= 0 or kind in ["dot", "dot_fire", "aura", "interrupt"]:
		return
	var t: SimEntity = Sim.get_entity(target_id)
	if not _here(t):
		return
	var a: SimEntity = Sim.get_entity(attacker_id)
	if t == Sim.player:
		play_at("hurt", t.position)
		return
	var mine := _mine(a) or _mine(t)
	if kind == "magical":
		play_at(impact_sound(a), t.position, mine)
	else:
		play_at(hit_sound(a), t.position, mine)
	if crit and mine:
		play_at("crit", t.position, true)

## Som do golpe físico no alvo pela arma de quem bateu (HIT_SOUND).
static func hit_sound(a: SimEntity) -> String:
	if a == null or a.stats == null:
		return "hit"
	return str(HIT_SOUND.get(a.stats.weapon_type, "hit"))

## Som do impacto mágico no alvo pelo tema da skill em curso (ou do básico) de quem bateu (IMPACT_SOUND).
static func impact_sound(a: SimEntity) -> String:
	if a == null:
		return "impact_arcane"
	var s: SkillDef = a.current_skill if a.current_skill != null else a.basic_skill
	return str(IMPACT_SOUND.get(FxManager.theme_of(s), "impact_arcane"))

## Metamorfose de monstro (ShiftSystem): giro de folhas na conjuração, voz do bicho ao virar.
const SHIFT_SOUND := {"cast": "summon", "shaman_bear": "bear_roar", "shaman_wolf": "wolf_howl", "shaman_hawk": "wind", "revert": "nature",
	"boss_vessaline_risen": "aria",     # R1: a Vessaline volta Erguida cantando
	"boss_r2_moth": "wasp_buzz",
	"boss_r3_herald_risen": "tribute_drum"}     # R3: o Arauto volta Desperto no tambor do Tributo     # R2: a Mariposa sai zumbindo do casulo
## Transição de chefe (R1 R-N2, Events.boss_transition "hold"): id da base do chefe -> sons ao ficar intocável ("" = qualquer outro).
## A volta ("done") soa pelo monster_shift (SHIFT_SOUND da forma) quando há shift_to.
const TRANSITION_SOUND := {"boss_vessaline": ["sig_warn", "mirror_crack"], "boss_r2_chrysalis": ["sig_warn", "hive_crack"],
	"boss_r3_herald": ["sig_warn", "tribute_horn"], "": ["sig_warn"]}     # R3: a corneta chama as oferendas

func _on_monster_shift(id: int, form_id: String, phase: String) -> void:
	var e: SimEntity = Sim.get_entity(id)
	if not _here(e):
		return
	var snd := ""
	match phase:
		"cast": snd = SHIFT_SOUND["cast"]
		"done": snd = str(SHIFT_SOUND.get(form_id, "nature"))
		"revert": snd = SHIFT_SOUND["revert"]
	if snd != "":
		play_at(snd, e.position, false)

func _on_boss_transition(id: int, state: String) -> void:
	var e: SimEntity = Sim.get_entity(id)
	if state != "hold" or not _here(e):
		return
	for snd in transition_sounds(ShiftSystem.base_def(e).id):
		play_at(str(snd), e.position)

## Sons da transição "hold" do chefe de base `base_id` (sem linha própria = TRANSITION_SOUND[""]).
static func transition_sounds(base_id: String) -> Array:
	return TRANSITION_SOUND.get(base_id, TRANSITION_SOUND[""])

func _on_block(id: int) -> void:
	var t: SimEntity = Sim.get_entity(id)
	if _here(t):
		play_at("block", t.position, _mine(t))

func _on_shield_block(id: int, _attacker: int, _theme: String, parried: bool, _from: Vector3) -> void:
	var t: SimEntity = Sim.get_entity(id)
	if _here(t):
		play_at("parry" if parried else "block", t.position, _mine(t))

func _on_dodged(id: int) -> void:
	var t: SimEntity = Sim.get_entity(id)
	if _here(t):
		play_at("dodge", t.position, _mine(t))

func _on_died(id: int, _killer: int) -> void:
	var e: SimEntity = Sim.get_entity(id)
	if not _here(e):
		return
	if e == Sim.player:
		play_ui("death")
	elif e.kind == SimEntity.Kind.MONSTER:
		var boss := e.monster_def != null and e.monster_def.is_boss
		play_at("die_boss" if boss else "die_monster", e.position, true)
		_mob_voice(e, 2)

## Evento de estrada no mapa do jogador (grito de socorro): toque curto de aviso.
func _on_road_event(map_id: String, _kind: String, _pos: Vector3) -> void:
	if Sim.player != null and Sim.player.map_id == map_id:
		_player_sound(Sim.player.id, "quest_accept", true)

func _on_level_up(id: int, _lv: int) -> void:
	_player_sound(id, "level_up", true)

func _on_item_gained(id: int, item_id: String, _count: int) -> void:
	if Sim.player == null or id != Sim.player.id or _now() < _quiet_until:
		return
	var it: ItemDef = GameData.items.get(item_id)
	play_ui("gem" if it != null and it.rarity >= 3 else "pickup")

func _on_equipment_changed(id: int) -> void:
	if _now() >= _quiet_until:
		_player_sound(id, "equip", true)

func _on_recall(id: int, phase: String) -> void:
	if phase == "start":
		_player_sound(id, "recall")
	elif phase == "done":
		_player_sound(id, "recall_done", true)

## Limiar do Tributo no mapa do jogador: tambor que sobe de tom (25/50/75) ou a trompa (100). Só quando sobe.
func _on_tribute_threshold(map_id: String, threshold: int, up: bool) -> void:
	if not up or main == null or map_id != main.current_map_id or Sim.player == null:
		return
	var p: SimEntity = Sim.player
	if threshold >= int(Balance.TRIBUTE_MAX):
		_tribute_horn(p)
	else:
		play_at("tribute_drum", p.position, true, 0.0, tribute_drum_pitch(threshold))

## O 100 chamou o Arauto para o mapa do jogador: a trompa (uma só com a do limiar 100).
func _on_tribute_herald(map_id: String) -> void:
	if main != null and map_id == main.current_map_id and Sim.player != null:
		_tribute_horn(Sim.player)

func _tribute_horn(p: SimEntity) -> void:
	var t := _now()
	if t - float(_voice_at.get("tribute_horn", -100.0)) < TRIBUTE_HORN_GAP:
		return
	_voice_at["tribute_horn"] = t
	play_at("tribute_horn", p.position)

## Tom do tambor do Tributo no limiar (25 = 1,0; cada limiar acima sobe TRIBUTE_DRUM_PITCH).
static func tribute_drum_pitch(threshold: int) -> float:
	return 1.0 + TRIBUTE_DRUM_PITCH * maxf(0.0, float(threshold) / 25.0 - 1.0)

## Fendas do 60 (fim-de-jogo-60 §11 E6): som por estado do `rift_changed`. "quest" só toca quando uma missão FECHOU
## (o evento também sai a cada item de coleta); "closed" fica mudo; as Marcas tilintam logo depois da vitória.
const RIFT_SOUNDS := {"open": "rift_open", "given": "echo_chime", "quest": "rift_quest", "seal": "rift_seal", "won": "rift_victory"}
const RIFT_MARKS_DELAY := 1.1           # s depois do acorde da vitória
var _rift_done := 0                     # missões cumpridas da corrida no último evento

## Som do estado da Fenda (puro): "" = nada. `done_before`/`done_now` = missões cumpridas antes/depois do evento.
static func rift_sound(state: String, done_before: int, done_now: int) -> String:
	if state == "quest" and done_now <= done_before:
		return ""
	return str(RIFT_SOUNDS.get(state, ""))

func _on_rift_changed(map_id: String, state: String) -> void:
	var p: SimEntity = Sim.player
	if p == null or p.map_id != map_id:
		return
	var done := int(Sim.rift_run.get("quests_done", 0))
	var s := rift_sound(state, _rift_done, done)
	_rift_done = done
	if s == "":
		return
	play_ui(s)
	if state == "won" and is_inside_tree():
		get_tree().create_timer(RIFT_MARKS_DELAY).timeout.connect(func(): play_ui("rift_marks"))

## Entrar/sair de casa: porta.
func _on_changed_map(id: int, map_id: String) -> void:
	var p: SimEntity = Sim.player
	if p == null or id != p.id:
		return
	_receding.clear()                      # suspiro só dos nós do mapa em que você está
	_step_from = Vector3.INF
	var m: MapDef = GameData.maps.get(map_id)
	var prev: MapDef = GameData.maps.get(main.current_map_id) if main else null
	if (m and m.interior) or (prev and prev.interior):
		play_ui("door")

## Chefe que sai da água (MobSystem): respingo no lugar.
func _on_emerged(map_id: String, pos: Vector3) -> void:
	if main != null and map_id == main.current_map_id:
		play_at("tide", pos)

# ---------------------------------------------------------------- vozes de monstro
## Linha de MOB_VOICE do monstro: id exato, depois prefixo (a elite fala como o monstro de origem).
static func voice_of(def: MonsterDef) -> Array:
	if def == null:
		return []
	var id: String = def.elite_of if def.elite_of != "" else def.id
	if MOB_VOICE.has(id):
		return MOB_VOICE[id]
	for k in MOB_VOICE:
		if id.begins_with(k):
			return MOB_VOICE[k]
	return []

## `slot`: 0 = entrou em luta, 1 = lança skill, 2 = morreu.
func _mob_voice(e: SimEntity, slot: int) -> void:
	var v := voice_of(e.monster_def)
	if v.is_empty() or str(v[slot]) == "":
		return
	var snd := str(v[slot])
	var t := _now()
	if t - float(_voice_at.get(snd, -10.0)) < VOICE_GAP:
		return
	_voice_at[snd] = t
	play_at(snd, e.position)

## Varre os monstros do mapa: quem acabou de ganhar alvo solta a voz; aura viva bate o tambor no ritmo.
func _scan_mobs(delta: float) -> void:
	_scan -= delta
	_beat -= delta
	_buff_beat -= delta
	if _scan > 0.0 or main == null:
		return
	_scan = SCAN_EVERY
	var p: SimEntity = Sim.player
	var beat := _beat <= 0.0
	if beat:
		_beat = AURA_BEAT
	var pulse := _buff_beat <= 0.0
	var pulse_at: SimEntity = null
	var pulse_d := FAR
	var pulse_snd := ""
	var angry := {}
	for e: SimEntity in Sim.map_entities(main.current_map_id):
		if e.kind != SimEntity.Kind.MONSTER or e.monster_def == null or e.dormant or not e.is_alive():
			continue
		if e.position.distance_to(p.position) >= FAR:
			continue
		var loop_snd := loop_sound(e.monster_def)
		if loop_snd != "":
			if LOOP_EVERY.has(loop_snd):
				var tn := _now()
				if tn - float(_loop_at.get(e.id, -100.0)) >= float(LOOP_EVERY[loop_snd]):
					_loop_at[e.id] = tn
					play_at(loop_snd, e.position)
			elif beat:
				play_at(loop_snd, e.position)
		if pulse and not e.buffs.is_empty():
			var d: float = e.position.distance_to(p.position)
			if d < pulse_d:
				for b in BUFF_SOUND:
					if e.buff_stacks(b) > 0:
						pulse_at = e
						pulse_d = d
						pulse_snd = BUFF_SOUND[b]
		if e.aggro_target >= 0:
			angry[e.id] = true
			if not _angry.has(e.id):
				_mob_voice(e, 0)
	_angry = angry
	if pulse_at != null:
		_buff_beat = BUFF_BEAT
		play_at(pulse_snd, pulse_at.position)

func _on_quest_completed(id: int, quest_id: String) -> void:
	_player_sound(id, "quest_done", true)
	var p: SimEntity = Sim.player
	if QUEST_SOUND.has(quest_id) and p != null and p.id == id:
		play_at(QUEST_SOUND[quest_id], p.position)

## Ponto de lava mais perto de `pos` no mapa (borda do rio/lago); Vector3.INF se não houver lava.
static func nearest_lava(def: MapDef, pos: Vector3) -> Vector3:
	var best := Vector3.INF
	var bd := INF
	var p2 := Vector2(pos.x, pos.z)
	for w in def.water:
		if not (bool(w.get("lava", false)) or str(w.get("material", "")) == "glow_lava"):
			continue
		var q := Vector2.INF
		var d := INF
		if w["kind"] == "lake":
			var c: Vector2 = w["pos"]
			var r := float(w["r"])
			q = c + (p2 - c).limit_length(r)
			d = maxf(0.0, p2.distance_to(c) - r)
		else:
			var pts: PackedVector2Array = w["pts"]
			for i in range(pts.size() - 1):
				var s := Geometry2D.get_closest_point_to_segment(p2, pts[i], pts[i + 1])
				var sd := maxf(0.0, s.distance_to(p2) - float(w["w"]) * 0.5)
				if sd < d:
					d = sd
					q = s
		if d < bd:
			bd = d
			best = Vector3(q.x, 0.0, q.y)
	return best

## Som em laço do monstro: a aura dele (AURA_SOUND) ou o laço próprio pelo id (MOB_LOOP); "" = nenhum.
static func loop_sound(def: MonsterDef) -> String:
	if def == null:
		return ""
	if AURA_SOUND.has(def.aura):
		return AURA_SOUND[def.aura]
	return str(MOB_LOOP.get(def.id, ""))

## Sinos do lugar ainda tocam? (só lê `done` = quests_completed do jogador). Ponto do campanário ou Vector3.INF.
static func place_bells_at(map_id: String, done: Array) -> Vector3:
	if not PLACE_BELLS.has(map_id):
		return Vector3.INF
	var b: Dictionary = PLACE_BELLS[map_id]
	if (b.has("until") and str(b["until"]) in done) or (b.has("since") and not str(b["since"]) in done):
		return Vector3.INF
	var v: Vector2 = b["pos"]
	return Vector3(v.x, 0.0, v.y)

## Laços do lugar: lava perto e martelo da forja (um de cada por vez, no mais perto) e os sinos da cidade.
func _place_loops(delta: float) -> void:
	_lava_beat -= delta
	_hammer_beat -= delta
	_bell_beat -= delta
	if main == null or not Sim.maps.has(main.current_map_id):
		return
	var p: SimEntity = Sim.player
	var m: Dictionary = Sim.maps[main.current_map_id]
	if _bell_beat <= 0.0:
		var bell := place_bells_at(main.current_map_id, p.quests_completed)
		if bell != Vector3.INF:
			var b: Dictionary = PLACE_BELLS[main.current_map_id]
			_bell_beat = float(b["every"])
			play_at("bells", p.position + (bell - p.position).limit_length(float(b["near"])))
		else:
			_bell_beat = 1.0
	if _lava_beat <= 0.0:
		_lava_beat = LAVA_BEAT
		var q := nearest_lava(m["def"], p.position)
		if q != Vector3.INF and q.distance_to(p.position) < LAVA_RANGE:
			play_at("lava_bubble", q)
	if _hammer_beat <= 0.0:
		_hammer_beat = HAMMER_BEAT
		var best: SimEntity = null
		var bd := HAMMER_RANGE
		for e: SimEntity in m["entities"]:
			if e.kind != SimEntity.Kind.NPC or not HAMMER_NPCS.has(str(e.npc_data.get("id", ""))):
				continue
			var d := e.position.distance_to(p.position)
			if d < bd:
				bd = d
				best = e
		if best != null:
			play_at("forge_hammer", best.position)

## Ouro só sobe por venda, quest ou saque: moedas.
func _process(delta: float) -> void:
	var p: SimEntity = Sim.player
	if p == null:
		return
	_scan_mobs(delta)
	_place_loops(delta)
	_unison_voices(delta)
	_creep_feet(p)
	_fort_life(delta, p)
	if _gold >= 0 and p.gold > _gold and _now() >= _quiet_until:
		play_ui("coins")
	_gold = p.gold

## Todo botão da interface clica (janelas são refeitas em código, então liga na criação).
func _on_node_added(n: Node) -> void:
	if n is BaseButton and not (n as BaseButton).pressed.is_connected(_click):
		(n as BaseButton).pressed.connect(_click)

func _click() -> void:
	play_ui("click")

# ---------------------------------------------------------------- Ato IV (O Enxame Vivo, WP12)
## Tom da voz do lobo `index` do Uníssono com o canal em `progress` (0..1): nota do acorde × subida até o fim.
static func unison_pitch(index: int, progress: float) -> float:
	var note: float = UNISON_NOTES[posmod(index, UNISON_NOTES.size())]
	return note * (1.0 + UNISON_RISE * clampf(progress, 0.0, 1.0))

## Lobos do Coro canalizando (sig.channel com lobe_of): uma voz por lobo vivo no ritmo UNISON_BEAT. Só lê a sim.
func _unison_voices(delta: float) -> void:
	_unison_beat -= delta
	if _unison_beat > 0.0 or main == null:
		return
	_unison_beat = UNISON_BEAT
	var p: SimEntity = Sim.player
	var lobes: Array = []
	for e: SimEntity in Sim.map_entities(main.current_map_id):
		if e.kind == SimEntity.Kind.MONSTER and e.is_alive() and e.sig.has("channel") and (e.sig["channel"] as Dictionary).has("lobe_of") \
				and e.position.distance_to(p.position) < FAR:
			lobes.append(e)
	lobes.sort_custom(func(a: SimEntity, b: SimEntity): return a.id < b.id)
	for i in lobes.size():
		var o: SimEntity = lobes[i]
		var c: Dictionary = o.sig["channel"]
		var span := maxf(0.01, float(c["until"]) - float(c["start"]))
		var prog := (Sim.time - float(c["start"])) / span
		play_at("unison_voice", o.position, true, 0.0, unison_pitch(i, prog))

## Passo úmido do jogador andando em cima da biomassa e o chiado do devorar quando pega (1 vez).
func _creep_feet(p: SimEntity) -> void:
	var dev := false
	for d in p.debuffs:
		if d.get("id") == Balance.CREEP_DEBUFF:
			dev = true
			break
	if dev and not _devour:
		play_at("creep_hiss", p.position)
	_devour = dev
	if _step_from == Vector3.INF:
		_step_from = p.position
		return
	var moved := p.position.distance_to(_step_from)
	_step_from = p.position
	if moved <= 0.0 or moved > 4.0 or not Sim.creep_at(p.map_id, p.position):
		_step_m = 0.0
		return
	_step_m += moved
	if _step_m >= CREEP_STEP_M:
		_step_m = 0.0
		play_at("creep_step", p.position)

## Biomassa mudou no mapa: o nó morto que acabou de recuar todo (sumiu da lista) solta o suspiro no lugar dele.
func _on_creep_changed(map_id: String) -> void:
	if main == null or map_id != main.current_map_id:
		return
	var c: Dictionary = Sim.creep_grid(map_id)
	if c.is_empty():
		return
	var nodes: Dictionary = c["nodes"]
	for nid in _receding.keys():
		if not nodes.has(nid):
			play_at("node_sigh", _receding[nid])
			_receding.erase(nid)
	for nid in nodes:
		var n: Dictionary = nodes[nid]
		if not bool(n["alive"]) and not _receding.has(nid):
			_receding[nid] = Vector3(float(n["x"]), 0.0, float(n["z"]))

## Martelo da paliçada no estágio dele (PLACE_HAMMERS) e a carroça rangendo andando perto (CART_SOUND_MAPS).
func _fort_life(delta: float, p: SimEntity) -> void:
	_place_hammer_beat -= delta
	_cart_beat -= delta
	if main == null:
		return
	var mid: String = main.current_map_id
	if _place_hammer_beat <= 0.0:
		_place_hammer_beat = 1.0
		var at := place_hammer_at(mid, p.quests_completed)
		if at != Vector3.INF:
			var h: Dictionary = PLACE_HAMMERS[mid]
			_place_hammer_beat = float(h["every"])
			if at.distance_to(p.position) < FAR + float(h["near"]):
				play_at(str(h.get("sound", "stake_hammer")), p.position + (at - p.position).limit_length(float(h["near"])))
	if _cart_beat <= 0.0 and CART_SOUND_MAPS.has(mid) and Sim.maps.has(mid):
		_cart_beat = CART_BEAT
		for e: SimEntity in Sim.maps[mid]["entities"]:
			if e.kind == SimEntity.Kind.NPC and str(e.npc_data.get("carry", "")) in ["cart", "cart_draft"] \
					and e.position.distance_to(p.position) < CART_RANGE and e.velocity.length() > 0.3:
				play_at(str(CART_SOUND_MAPS[mid]), e.position, false)
				break

## Ponto do martelo da paliçada no mapa enquanto a obra não fecha (só lê `done`); Vector3.INF = calado.
static func place_hammer_at(map_id: String, done: Array) -> Vector3:
	if not PLACE_HAMMERS.has(map_id):
		return Vector3.INF
	var h: Dictionary = PLACE_HAMMERS[map_id]
	if h.has("until") and str(h["until"]) in done:
		return Vector3.INF
	var v: Vector2 = h["pos"]
	return Vector3(v.x, 0.0, v.y)
