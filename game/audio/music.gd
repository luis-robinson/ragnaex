class_name Music
extends Node
## Música (barramento "Music", volume no Esc → Som). Banco em assets/audio/music/<tema>.<ogg|mp3> (CC0, gerado por
## tools/audio/build_music.py; créditos em CREDITS.md). Tema do lugar pelo mapa do jogador; por cima, "chefe" (chefe de
## verdade em luta perto do jogador) e "investida" (leva atacando o mapa). Troca suave entre duas vozes.
## Só lê o estado da sim (presentation); confere 2x por segundo.

const DIR := "res://assets/audio/music/"
const FADE := 1.6                      # s da troca entre temas
const CHECK_EVERY := 0.5
const BOSS_RANGE := 32.0               # m: chefe em luta até aqui troca para o tema de chefe
const THEMES := ["aldara", "taverna", "campo", "elfos", "bastiao", "masmorra", "caverna", "catacumbas", "trevas", "cidadela", "chefe", "investida",
	"porto", "costa", "goblins", "horda", "kharzun", "kharzun_citadel",
	"lumeria", "lumeria_morning", "perfume", "parade", "rift", "rift_raid", "espelhos", "adegas", "coro", "arena", "guerra",
	"semeadura", "semeadura_harvest", "living_fields", "spore_wood", "hive", "hive_raid", "choir_hunger",
	"concordia", "concordia_calm", "ash", "forge", "citadel", "votive_arena", "throne", "fim"]
## tema que reusa a faixa de outro (sem arquivo próprio): Campo de Caça da Guilda toca a da investida (levas)
## Guerra de Guildas toca os tambores de guerra do Kharzun (GDD pede tema "guerra": faixa própria ainda em aberto)
const FILE_OF := {"arena": "investida", "guerra": "kharzun"}
## mapa -> tema; o resto sai de theme_for() (masmorras, fortalezas, interiores)
const MAP_THEME := {"city_aldara": "aldara", "field_hollow": "campo", "field_crab_beach": "costa", "field_grove": "campo", "field_marsh": "campo", "field_oaths": "trevas", "dg_viveiro": "elfos", "dg_archive": "catacumbas", "in_tavern": "taverna", "field_forest": "campo", "elf_city": "elfos",
	"field_ruins": "bastiao", "lich_citadel": "cidadela", "dg_catacumbas": "catacumbas", "dg_catacumbas_trono": "catacumbas",
	"dg_gruta": "caverna", "dg_pedreira": "caverna", "dg_pedreira_coracao": "caverna", "dg_covil_dragao": "caverna",
	# Ato II: Porto Esperança, Costa Partida e Grutas Goblin (tambores); a taverna do porto usa a do Ato I
	"city_port": "porto", "in_port_tavern": "taverna", "in_port_warehouse": "porto", "field_coast": "costa", "dg_goblin": "goblins",
	# Ato II (fase 2): Estepes e os três acampamentos da Horda (os "fort_" do Ato I seguem em "trevas")
	"field_steppe": "horda", "fort_trolls": "horda", "fort_fire": "horda", "fort_war": "horda",
	# Ato II (fase 3): Monte Kharzun e Salão dos Matadores (tambores de guerra); a Cidadela com coro grave (raide)
	"field_kharzun": "kharzun", "dg_slayers": "kharzun", "kharzun_citadel": "kharzun_citadel",
	# Ato III parte 1 (WP12): valsa de caixinha de música desafinada na cidade (de manhã, L4, ver theme_for_stage), cordas lentas
	# nas Vinhas, a marcha que se repete demais no Cortejo; Fenda no coro etéreo sem percussão, raide no coro com órgão;
	# Adegas na valsa da morte, Galeria dos Espelhos no baile dos fantasmas, Conservatório no coro ferido
	"city_lumeria": "lumeria", "field_perfume": "perfume", "field_parade": "parade",
	"rift_garden": "rift", "rift_heart": "rift_raid", "rift_heart_w1": "rift_raid", "rift_heart_w2": "rift_raid", "dg_cellars": "adegas", "dg_mirrors": "espelhos", "dg_conservatory": "coro", "in_duke_hall": "lumeria",
	# Ato IV (WP12, GDD ato4 §10.1): violão e cordas tensos no Forte, insetos e drone nos Campos, sintetizador úmido na Mata,
	# batida de coração no Ninho e nas masmorras, a raide com batida que acelera
	"city_semeadura": "semeadura", "field_living": "living_fields", "field_spore": "spore_wood",
	"hive_core": "hive", "dg_brood": "hive", "dg_digest": "hive", "hive_heart": "hive_raid", "hive_heart_w1": "hive_raid", "hive_heart_w2": "hive_raid",
	# Ato V (WP12, GDD ato5 §10.1): marcha tensa na Concórdia sitiada (calma de S1 em diante, STAGE_THEME), ruína desolada nos
	# Campos de Cinza, a indústria de guerra nas Forjas, órgão sombrio na Cidadela, o lamento do gladiador nas duas masmorras
	# ("votive_arena" = o tema "arena" do GDD) e o fim épico na raide do Trono; "fim" toca na tela do Fim do Jogo (GameEndScreen)
	"city_concordia": "concordia", "field_ash": "ash", "field_forge": "forge",
	"dg_arena": "votive_arena", "dg_foundry": "votive_arena", "throne_citadel": "citadel", "throne_heart": "throne", "throne_heart_w1": "throne", "throne_heart_w2": "throne",
	"guild_grounds": "arena", "gvg_field": "guerra",
	"pvp_pit": "arena", "pvp_bridge": "arena", "pvp_garden": "lumeria",     # Arena PvP (catalog_hint.music do build_pvp.py)
	# Fendas do 60 (E2): o tema da masmorra de origem até o E6 dar faixa própria
	"rift_velthar": "masmorra", "dg_frost_abbey": "masmorra", "dg_ghost_ship": "masmorra", "dg_veiled_library": "masmorra",
	"dg_drowned_temple": "masmorra", "dg_dwarf_deep": "masmorra", "rift_kharzun": "kharzun", "rift_lumeria": "espelhos", "rift_hive": "hive", "rift_votive": "votive_arena"}
## Tema por estágio (só lê `quests_completed` do jogador): mapa -> [missão, tema depois dela]. Manhã em Lumeria (L4, GDD ato3 §2.3).
## Forte Semeadura em S4 (hx4_epilogue): a colheita volta, a mesma família calma (GDD ato4 §10.1).
## Concórdia: tensa em S0 (cerco), calma depois da Linha de Estacas (hx5_line, S1; GDD ato5 §10.1/§2.3).
const STAGE_THEME := {"city_lumeria": ["hx3_veil", "lumeria_morning"], "city_semeadura": ["hx4_epilogue", "semeadura_harvest"],
	"city_concordia": ["hx5_line", "concordia_calm"]}
## Tema da tela do Fim do Jogo e dos créditos (GameEndScreen): vence o do lugar enquanto a tela está aberta.
const END_THEME := "fim"
## Chefe com camada própria no lugar de "chefe" (id do MonsterDef -> tema): o Coro Faminto pressiona com drone e zumbido (ato4 §10.1).
const BOSS_THEME := {"boss_choir": "choir_hunger"}

var main                                # Main
var current := ""
var played: Dictionary = {}             # tema -> vezes que começou (o smoke imprime)
var _streams: Dictionary = {}           # tema -> AudioStream (em loop)
var _voices: Array[AudioStreamPlayer] = []
var _active := 0                        # voz que está subindo
var _check := 0.0

func _ready() -> void:
	for i in 2:
		var p := AudioStreamPlayer.new()
		p.bus = &"Music"
		p.volume_db = -80.0
		add_child(p)
		_voices.append(p)

## Solta os streams (saída do jogo / troca de cena): o AudioServer só larga o playback no próximo passo de mixagem.
func release_streams() -> void:
	for v in _voices:
		v.stop()
		v.stream = null

func _exit_tree() -> void:
	release_streams()

## Tema de um mapa: tabela, depois por família (masmorra, fortaleza, interior da vila); "" = silêncio.
static func theme_for(map_id: String) -> String:
	if MAP_THEME.has(map_id):
		return MAP_THEME[map_id]
	if map_id.begins_with("dg_"):
		return "masmorra"
	if map_id.begins_with("fort_"):
		return "trevas"
	if map_id.begins_with("in_"):
		return "aldara"
	return ""

## Tema do mapa no estágio do mundo: a troca de STAGE_THEME vale quando a missão está em `done`; senão theme_for.
static func theme_for_stage(map_id: String, done: Array) -> String:
	if STAGE_THEME.has(map_id):
		var st: Array = STAGE_THEME[map_id]
		if str(st[0]) in done:
			return str(st[1])
	return theme_for(map_id)

## Caminho da faixa do tema, sem extensão (FILE_OF: tema que reusa a de outro).
static func file_for(theme: String) -> String:
	return DIR + str(FILE_OF.get(theme, theme))

func _stream(theme: String) -> AudioStream:
	if _streams.has(theme):
		return _streams[theme]
	var s: AudioStream = null
	for ext in ["ogg", "mp3"]:
		var path: String = file_for(theme) + "." + str(ext)
		if ResourceLoader.exists(path):
			s = load(path)
			break
	if s is AudioStreamOggVorbis:
		(s as AudioStreamOggVorbis).loop = true
	elif s is AudioStreamMP3:
		(s as AudioStreamMP3).loop = true
	_streams[theme] = s
	return s

func _process(delta: float) -> void:
	_check -= delta
	if _check <= 0.0:
		_check = CHECK_EVERY
		var want := _wanted()
		if want != current:
			_switch(want)
	# troca suave: a voz ativa sobe, a outra desce (linear em amplitude)
	for i in _voices.size():
		var v := _voices[i]
		var lin := db_to_linear(v.volume_db)
		var target := 1.0 if i == _active and current != "" else 0.0
		lin = move_toward(lin, target, delta / FADE)
		v.volume_db = linear_to_db(maxf(lin, 0.0001))
		if lin <= 0.0001 and v.playing and i != _active:
			v.stop()

func _wanted() -> String:
	if end_screen_open(main):
		return END_THEME
	var p: SimEntity = Sim.player
	if p == null:
		return ""
	var boss := _boss_fight(p)
	if boss != "":
		return boss_theme(boss)
	var rs: Dictionary = RaidSystem.status(Sim, p.map_id)
	if bool(rs.get("active", false)) and str(rs.get("phase", "")) != "retreat":
		return "investida"
	return theme_for_stage(p.map_id, p.quests_completed)

## A tela do Fim do Jogo está aberta no HUD do `m` (Main)? Ela vence chefe, investida e lugar.
static func end_screen_open(m) -> bool:
	return m != null and m.hud != null and m.hud.get("game_end_screen") != null

## Tema por cima de um chefe em luta: BOSS_THEME ou "chefe".
static func boss_theme(boss_id: String) -> String:
	return str(BOSS_THEME.get(boss_id, "chefe"))

## Id do chefe de verdade (não os elites "Rei") vivo, em luta (com alvo) e perto do jogador; "" = nenhum.
func _boss_fight(p: SimEntity) -> String:
	var m: Dictionary = Sim.maps.get(p.map_id, {})
	if m.is_empty():
		return ""
	for e in m["entities"]:
		if e.kind != SimEntity.Kind.MONSTER or e.monster_def == null or not e.monster_def.is_boss or e.monster_def.elite_of != "":
			continue
		if e.is_alive() and e.aggro_target >= 0 and e.position.distance_to(p.position) < BOSS_RANGE:
			return e.monster_def.id
	return ""

func _switch(theme: String) -> void:
	current = theme
	if theme == "":
		_active = 1 - _active          # nenhuma voz sobe: as duas descem
		return
	var s := _stream(theme)
	if s == null:
		current = ""
		return
	_active = 1 - _active
	var v := _voices[_active]
	v.stream = s
	v.volume_db = -80.0
	v.play()
	played[theme] = int(played.get(theme, 0)) + 1
