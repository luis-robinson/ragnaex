class_name ThemeDungeonsCatalog
extends RefCounted
## Masmorras Temáticas (design/gdd/masmorras-tematicas.md §1, §3.2-§3.5, §11): uma grande e ramificada por ato.
## Tabelas por masmorra (chave = id do mapa). Os monstros/skills moram nos catálogos de sempre (blocos `_theme_dg_*`),
## os números em Balance.THEME_DG_*. O framework da instância (InstanceSystem, DungeonEventSystem, gather `secret`)
## lê exatamente estes nomes: PACKS, BOSSES, QUESTS, TITLES, SECRET_OBJECT, EVENTS.

const DUNGEONS := ["dg_frost_abbey", "dg_ghost_ship", "dg_veiled_library", "dg_drowned_temple", "dg_dwarf_deep"]
const SHORT := {"dg_frost_abbey": "frost", "dg_ghost_ship": "ship", "dg_veiled_library": "library",
	"dg_drowned_temple": "temple", "dg_dwarf_deep": "deep"}
const NAMES := {"dg_frost_abbey": "Mosteiro do Pico Gelado", "dg_ghost_ship": "A Viúva de Breu",
	"dg_veiled_library": "Biblioteca Velada de Lumeria", "dg_drowned_temple": "Santuário Afogado", "dg_dwarf_deep": "Profundas de Durgrim"}
const ACT := {"dg_frost_abbey": 1, "dg_ghost_ship": 2, "dg_veiled_library": 3, "dg_drowned_temple": 4, "dg_dwarf_deep": 5}
## Faixa da masmorra (§1) e o nível dos chefes por tipo de vaga (ala = west/east/north)
const LEVELS := {"dg_frost_abbey": [22, 25], "dg_ghost_ship": [37, 40], "dg_veiled_library": [46, 48],
	"dg_drowned_temple": [52, 53], "dg_dwarf_deep": [57, 58]}
const BOSS_LEVEL := {"dg_frost_abbey": {"wing": 23, "hall": 24, "final": 25}, "dg_ghost_ship": {"wing": 38, "hall": 39, "final": 40},
	"dg_veiled_library": {"wing": 46, "hall": 47, "final": 48}, "dg_drowned_temple": {"wing": 52, "hall": 53, "final": 53},
	"dg_dwarf_deep": {"wing": 57, "hall": 58, "final": 58}}
const SLOTS := ["west", "east", "north", "hall", "final", "secret"]
const WING_SLOTS := ["west", "east", "north"]

## Vaga -> id do chefe. Conselho = Array (o 1º é o que dá XP/saque e conta a vaga; os outros têm 0 XP).
const BOSSES := {
	"dg_frost_abbey": {"west": ["tdg_frost_west"], "east": ["tdg_frost_east"], "north": ["tdg_frost_north_a", "tdg_frost_north_b", "tdg_frost_north_c"],
		"hall": ["tdg_frost_hall"], "final": ["tdg_frost_final"], "secret": ["tdg_frost_secret"]},
	"dg_ghost_ship": {"west": ["tdg_ship_west"], "east": ["tdg_ship_east"], "north": ["tdg_ship_north"],
		"hall": ["tdg_ship_hall_a", "tdg_ship_hall_b", "tdg_ship_hall_c"], "final": ["tdg_ship_final"], "secret": ["tdg_ship_secret"]},
	"dg_veiled_library": {"west": ["tdg_library_west"], "east": ["tdg_library_east"], "north": ["tdg_library_north_a", "tdg_library_north_b", "tdg_library_north_c"],
		"hall": ["tdg_library_hall"], "final": ["tdg_library_final"], "secret": ["tdg_library_secret"]},
	"dg_drowned_temple": {"west": ["tdg_temple_west"], "east": ["tdg_temple_east"], "north": ["tdg_temple_north_a", "tdg_temple_north_b", "tdg_temple_north_c"],
		"hall": ["tdg_temple_hall"], "final": ["tdg_temple_final"], "secret": ["tdg_temple_secret"]},
	"dg_dwarf_deep": {"west": ["tdg_deep_west"], "east": ["tdg_deep_east"], "north": ["tdg_deep_north_a", "tdg_deep_north_b", "tdg_deep_north_c"],
		"hall": ["tdg_deep_hall"], "final": ["tdg_deep_final"], "secret": ["tdg_deep_secret"]},
}

## Famílias de bando (§3.4): [família, nome comum, nome notável]. Ids: tdg_<curto>_<família> e tdg_<curto>_<família>_n.
const FAMILIES := {
	"dg_frost_abbey": [["monk", "Monge Congelado", "Prior Congelado"], ["bellringer", "Sineiro de Gelo", "Mestre-Sineiro"],
		["hound", "Cão da Geada", "Cão-Alfa da Geada"], ["shade", "Sombra do Claustro", "Lamento do Claustro"]],
	"dg_ghost_ship": [["drowned", "Afogado do Convés", "Contramestre Afogado"], ["gunner", "Artilheiro Espectral", "Mestre-Artilheiro"],
		["rat", "Rato do Porão", "Rato-Rei do Porão"], ["wisp", "Fogo-Fátuo do Convés", "Lanterna Afogada"]],
	"dg_veiled_library": [["tome", "Tomo Errante", "Grimório Faminto"], ["golem", "Golem de Estante", "Golem-Arquivo"],
		["scribe", "Escriba Cego", "Escriba-Chefe"], ["quill", "Pena Errante", "Pena-Mestra"]],
	"dg_drowned_temple": [["acolyte", "Acólito Afogado", "Sumo-Acólito Afogado"], ["coral", "Coral Rastejante", "Coral-Matriz"],
		["eel", "Saltador da Lagoa", "Saltador-Rei da Lagoa"], ["spawn", "Cria Submersa", "Cria das Profundas"]],
	"dg_dwarf_deep": [["automaton", "Autômato Mineiro", "Autômato-Capataz"], ["slag", "Golem de Escória", "Golem de Basalto"],
		["miner", "Mineiro Perdido", "Capataz Perdido"], ["bat", "Morcego das Galerias", "Morcego-Rei das Galerias"]],
}

## Bandos por zona (§3.1; contrato do agente da sim): [{"zone": hub|west|east|north|hall|ante, "mobs": [[id, n], ...]}, ...] na ordem do caminho.
## hub 2, alas 5/5/3, salão 3 de elite, antessala 1 = 19 (THEME_DG_PACKS 16-20). Notáveis (`_n`) a partir do 5º bando (THEME_DG_NOTABLE_FROM).
static func _packs(s: String, f: Array) -> Array:
	var a := "tdg_%s_%s" % [s, f[0]]
	var b := "tdg_%s_%s" % [s, f[1]]
	var c := "tdg_%s_%s" % [s, f[2]]
	var d := "tdg_%s_%s" % [s, f[3]]
	var rows := [
		["hub", [[a, 3]]], ["hub", [[b, 2], [a, 1]]],
		["west", [[a, 3]]], ["west", [[c, 3]]], ["west", [[a, 2], [a + "_n", 1]]], ["west", [[c, 2], [c + "_n", 1]]], ["west", [[a, 2], [c, 1], [a + "_n", 1]]],
		["east", [[b, 3]]], ["east", [[d, 3]]], ["east", [[b, 2], [b + "_n", 1]]], ["east", [[d, 2], [d + "_n", 1]]], ["east", [[b, 2], [d, 1], [d + "_n", 1]]],
		["north", [[c, 2], [d, 1], [c + "_n", 1]]], ["north", [[a, 2], [b, 1], [b + "_n", 1]]], ["north", [[d, 2], [a, 1], [a + "_n", 1]]],
		["hall", [[a + "_n", 1], [b + "_n", 1], [c, 2]]], ["hall", [[c + "_n", 1], [d + "_n", 1], [a, 2]]], ["hall", [[a + "_n", 1], [d + "_n", 1], [b, 2]]],
		["ante", [[b + "_n", 1], [c + "_n", 1], [d, 2]]],
	]
	var out: Array = []
	for r: Array in rows:
		out.append({"zone": r[0], "mobs": r[1]})
	return out

const PACK_ZONES := ["hub", "west", "east", "north", "hall", "ante"]
static var PACKS := _all_packs()

## Famílias na ordem de FAMILIES (ids iguais aos spawners do mapa: tdg_<curto>_<família>[_n]).
static func _all_packs() -> Dictionary:
	var out := {}
	for mid: String in FAMILIES:
		var f: Array = []
		for row: Array in FAMILIES[mid]:
			f.append(row[0])
		out[mid] = _packs(SHORT[mid], f)
	return out

## Missões (§3.5): a 1ª na cidade do ato, 2 no NPC da entrada (mate o final, ache o secreto). quests_catalog.theme_dg().
const QUESTS := {
	"dg_frost_abbey": ["tdg_frost_q1", "tdg_frost_q2", "tdg_frost_q3"],
	"dg_ghost_ship": ["tdg_ship_q1", "tdg_ship_q2", "tdg_ship_q3"],
	"dg_veiled_library": ["tdg_library_q1", "tdg_library_q2", "tdg_library_q3"],
	"dg_drowned_temple": ["tdg_temple_q1", "tdg_temple_q2", "tdg_temple_q3"],
	"dg_dwarf_deep": ["tdg_deep_q1", "tdg_deep_q2", "tdg_deep_q3"],
}

## Título do secreto (§3.5): Normal e Heroica do 60
const TITLES := {
	"dg_frost_abbey": {"normal": "Quem Tocou o Sino", "heroic": "Quem Tocou o Sino, Heroico"},
	"dg_ghost_ship": {"normal": "Viúvo do Mar", "heroic": "Viúvo do Mar, Heroico"},
	"dg_veiled_library": {"normal": "Leitor do Índice", "heroic": "Leitor do Índice, Heroico"},
	"dg_drowned_temple": {"normal": "Quem Acordou o Peixe", "heroic": "Quem Acordou o Peixe, Heroico"},
	"dg_dwarf_deep": {"normal": "Herdeiro Sob a Pedra", "heroic": "Herdeiro Sob a Pedra, Heroico"},
}

## Prêmio cosmético do secreto (§3.5): montaria nova (Balance.MOUNT_KINDS) ou tingimento (Balance.THEME_DG_DYE_*)
const SECRET_REWARD := {"dg_frost_abbey": {"mount": "frost_wyrmling"}, "dg_ghost_ship": {"dye": "Barco-Espectro"}}

## Objeto da sala secreta (§3.1): gather com a chave `secret` (forma do GatherView); só acende com as 3 alas limpas.
const SECRET_OBJECT := {
	"dg_frost_abbey": {"name": "Sino do Primeiro Abade", "shape": "relic", "say": "O sino rachado toca três vezes. O gelo da parede do fundo estala."},
	"dg_ghost_ship": {"name": "Timão da Viúva", "shape": "crate", "say": "O timão gira sozinho até o fim. Lá embaixo, a água começa a subir."},
	"dg_veiled_library": {"name": "O Livro Certo", "shape": "relic", "say": "Você tira o livro da estante. Todas as outras estantes se viram para você."},
	"dg_drowned_temple": {"name": "Ídolo de Coral", "shape": "shell", "say": "O ídolo volta ao altar. A água do templo para de correr, e algo grande suspira."},
	"dg_dwarf_deep": {"name": "Alavanca Dupla", "shape": "ore", "say": "As duas alavancas descem juntas. A rocha do fundo da mina se abre como uma porta."},
}

## Evento por masmorra (§3.3, DungeonEventSystem): kind + parâmetros. `waves` = ondas de bando (ids das famílias da masmorra).
const EVENTS := {
	"dg_frost_abbey": {"kind": "escort", "name": "Procissão dos Sinos", "zone": "west", "npc": "tdg_frost_novice", "npc_name": "Noviço Edrin",
		"waves": [{"tdg_frost_monk": 3}, {"tdg_frost_monk": 2, "tdg_frost_bellringer": 1}, {"tdg_frost_monk": 2, "tdg_frost_monk_n": 1}], "every_s": 25.0,
		"say": "O noviço ergue a lanterna e começa a andar até o sino. Os monges congelados acordam no caminho."},
	"dg_ghost_ship": {"kind": "plug_holes", "name": "Bomba no Porão", "zone": "east", "holes": 3, "plug_s": 3.0, "flood_s": 150.0,
		"waves": [{"tdg_ship_drowned": 3}, {"tdg_ship_drowned": 2, "tdg_ship_rat": 1}, {"tdg_ship_drowned": 2, "tdg_ship_drowned_n": 1}], "every_s": 30.0,
		"say": "O casco range: três buracos jorram água. Tapem os buracos (F) antes que o porão encha."},
	"dg_veiled_library": {"kind": "hold_reading", "name": "Leitura em Voz Alta", "zone": "east", "npc": "tdg_library_reader", "npc_name": "Leitora Ismênia",
		"read_s": 90.0, "waves": [{"tdg_library_tome": 3}, {"tdg_library_tome": 2, "tdg_library_quill": 2}, {"tdg_library_tome": 2, "tdg_library_tome_n": 1}],
		"say": "Ismênia abre o livro e lê alto. Os livros vivos odeiam o som: não deixem a leitura parar."},
	"dg_drowned_temple": {"kind": "floodgates", "name": "Comportas", "zone": "north", "gates": 2, "open_s": 4.0, "hold_s": 60.0,
		"waves": [{"tdg_temple_eel": 3}, {"tdg_temple_spawn": 2, "tdg_temple_eel": 1}, {"tdg_temple_eel": 2, "tdg_temple_eel_n": 1}], "every_s": 20.0,
		"say": "Abram as duas comportas (F) e segurem: a corrente traz o Enxame junto com a água."},
	"dg_dwarf_deep": {"kind": "elevator", "name": "O Elevador", "zone": "hall", "boss": "tdg_deep_hall", "stops": 3,
		"waves": [{"tdg_deep_automaton": 3}, {"tdg_deep_miner": 2, "tdg_deep_bat": 2}, {"tdg_deep_automaton": 2, "tdg_deep_slag_n": 1}],
		"say": "A plataforma range e começa a descer. Cada parada, a mina manda o que tem."},
}

## NPCs da entrada (eco/guia que dá 2 das 3 missões): formato de MapsCatalog.PLACE_NPCS [nome, papel, cor, falas].
const NPCS := {
	"dg_frost_abbey": {"tdg_frost_keeper": ["Irmã Velda, a Última Sineira", "quest", Color(0.78, 0.86, 0.92),
		["Os irmãos não morreram. Congelaram rezando. Não sei o que é pior.", "Se ouvir um sino que ninguém tocou, corra."]]},
	"dg_ghost_ship": {"tdg_ship_keeper": ["Grumete Tobias", "quest", Color(0.5, 0.6, 0.58),
		["Eu era o grumete. Pulei antes do capitão ver. Ele ainda me procura.", "Ela não afunda. Já tentaram."]]},
	"dg_veiled_library": {"tdg_library_keeper": ["Bibliotecária Auren", "quest", Color(0.72, 0.62, 0.86),
		["Silêncio... não por educação. Os livros ouvem.", "Selen Vaux catalogou tudo. Inclusive quem entrou."]]},
	"dg_drowned_temple": {"tdg_temple_keeper": ["Mergulhadora Iolanda", "quest", Color(0.46, 0.66, 0.62),
		["Eu desço com uma pedra amarrada e subo com menos fôlego a cada vez.", "Os sacerdotes ainda rezam. Só que agora o Enxame responde."]]},
	"dg_dwarf_deep": {"tdg_deep_keeper": ["Mestra-Mineira Brunhild", "quest", Color(0.62, 0.5, 0.36),
		["Durgrim fechou o poço por dentro. Ninguém fecha um poço por dentro.", "Os autômatos ainda batem o ponto. Todos os dias. Há cem anos."]]},
}
## NPC da cidade do ato que dá a 1ª missão (existe no MapDef da cidade/campo de entrada)
const CITY_GIVER := {"dg_frost_abbey": "ruins_scholar", "dg_ghost_ship": "port_sailor", "dg_veiled_library": "lumeria_alchemist",
	"dg_drowned_temple": "mycologist", "dg_dwarf_deep": "forge_charcoaler"}

## Heroica do 60 (T3 b, §3.5): +1 mecânica no final e no secreto (chaves de InstanceSystem.apply_boss_mods); ala/salão só números.
const BOSS_MODS := {
	"dg_frost_abbey": {"tdg_frost_final": {"heroic_skills": ["mob_tdg_frost_final_hug"]}, "tdg_frost_secret": {"heroic_skills": ["mob_tdg_frost_secret_vow"]}},
	"dg_ghost_ship": {"tdg_ship_final": {"heroic_skills": ["mob_tdg_ship_final_anchor"]}, "tdg_ship_secret": {"heroic_skills": ["mob_tdg_ship_secret_hook"]}},
	"dg_veiled_library": {"tdg_library_final": {"heroic_skills": ["mob_tdg_library_final_note"]}, "tdg_library_secret": {"heroic_skills": ["mob_tdg_library_secret_hook"]}},
	"dg_drowned_temple": {"tdg_temple_final": {"heroic_skills": ["mob_tdg_temple_final_tithe"]}, "tdg_temple_secret": {"heroic_skills": ["mob_tdg_temple_secret_ripple"]}},
	"dg_dwarf_deep": {"tdg_deep_final": {"heroic_skills": ["mob_tdg_deep_final_hook"]}, "tdg_deep_secret": {"heroic_skills": ["mob_tdg_deep_secret_slag"]}},
}

## Mecânicas a mais de um chefe nesta masmorra (formato de MapsCatalog.rift_boss_mods; {} = nenhuma).
static func boss_mods(map_id: String) -> Dictionary:
	return BOSS_MODS.get(map_id, {})

## Id do mapa pelo prefixo curto ("frost" -> "dg_frost_abbey"); "" se não houver.
static func map_of_short(short: String) -> String:
	for mid in SHORT:
		if SHORT[mid] == short:
			return mid
	return ""

## Todos os ids de chefe (com os membros do conselho), na ordem das vagas.
static func all_boss_ids() -> Array:
	var out: Array = []
	for mid in DUNGEONS:
		for slot in SLOTS:
			var v: Variant = BOSSES[mid][slot]
			if v is Array:
				out.append_array(v)
			else:
				out.append(v)
	return out

## Id principal da vaga (o 1º do conselho).
static func boss_of(map_id: String, slot: String) -> String:
	var v: Variant = BOSSES[map_id][slot]
	return str(v[0]) if v is Array else str(v)

## Vaga e masmorra de um chefe: {"map": id, "slot": vaga}, ou {} se não é chefe daqui.
static func slot_of(boss_id: String) -> Dictionary:
	for mid in DUNGEONS:
		for slot in SLOTS:
			var v: Variant = BOSSES[mid][slot]
			if (v is Array and boss_id in v) or str(v) == boss_id:
				return {"map": mid, "slot": slot}
	return {}
