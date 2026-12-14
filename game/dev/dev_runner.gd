class_name DevRunner
extends Node
## Modos de revisão e medição da linha de comando (`-- --autostart`, `--bag_shot`, `--tour`, `--soak`, `--perf`...).
## Só existe quando há argumentos depois de `--`; o Main chama `before_start`, `after_start` e `tick`.
## Fotos da tela inicial (RETURN_CHECK, --select_shot, --title_shot) ficam em game/menu/start.gd.
## Pode mexer direto no estado da sim (montar cenas de revisão) — o jogo normal nunca passa por aqui.

var main: Node                    # game/main.gd

## Paradas nas fortalezas: já no mapa girado (zone_lib.FORT_TURN; o desenho original tem a chegada ao sul).
const TOURS := {
	# Ato IV (Enxame, 50-55): `poi`/`places`/`boss_hint` dos JSON; masmorras = salões (`street` das roads) e meio dos corredores.
	# Chefe: parada na borda da arena, não em cima dele. Sólidos (farol, coração, poço) ficam ao lado.
	"city_semeadura": [["chegada", Vector3(-47.8, 0, -73.6)], ["praca", Vector3(0.0, 0, 6.0)], ["farol", Vector3(8.0, 0, -8.0)], ["celeiro", Vector3(-8.0, 0, -8.0)],
		["silos", Vector3(3.0, 0, -66.0)], ["moinho", Vector3(56.0, 0, -8.0)], ["refugiados", Vector3(-66.0, 0, -6.0)], ["altar", Vector3(-60.0, 0, 26.0)],
		["trincheira", Vector3(0.0, 0, 54.0)], ["ninhos_sul", Vector3(18.0, 0, 74.0)], ["portao_leste", Vector3(91.3, 0, 0.0)], ["portao_sul", Vector3(0.0, 0, 94.0)]],
	"field_living": [["chegada", Vector3(-93.4, 0, 0.0)], ["granja", Vector3(0.0, 0, 4.0)], ["vigia", Vector3(-82.0, 0, 40.0)], ["trigal", Vector3(-45.0, 0, 35.0)],
		["apiario", Vector3(-47.0, 0, -50.0)], ["celeiro", Vector3(-6.0, 0, -72.0)], ["debulhadora", Vector3(36.0, 0, -36.0)], ["capela", Vector3(80.0, 0, 8.0)],
		["espantalho", Vector3(68.0, 0, 65.0)], ["posto", Vector3(14.0, 0, 76.0)]],
	"field_spore": [["chegada", Vector3(0.0, 0, -90.9)], ["posto", Vector3(0.0, 0, 5.0)], ["boca", Vector3(-29.0, 0, -36.0)], ["recife", Vector3(41.9, 0, -68.8)],
		["micologo", Vector3(-53.0, 0, -18.0)], ["batedor", Vector3(50.0, 0, -30.0)], ["coro", Vector3(62.0, 0, 10.0)], ["bosque", Vector3(-63.0, 0, 16.0)],
		["pilar", Vector3(-38.0, 0, 66.0)], ["pedra", Vector3(-31.0, 0, 72.0)], ["avo_casulo", Vector3(4.0, 0, 72.0)], ["patrulha", Vector3(66.0, 0, 53.0)]],
	# Ato V (Tributo, 55-60): `poi`/`places`/`hangouts` dos JSON; chefe de campo: parada na borda da arena.
	# A câmera (yaw 0) olha para o norte (-z): a tela vê ~10 m ao norte, ~8 m ao sul e ~20 m de lado:
	# altar-mor 8 m ao norte (fora da arena, H(r+5,2, -52°)); colosso: a leste do morro, elmo e braço à esquerda.
	"city_concordia": [["chegada", Vector3(-48.4, 0, 69.2)], ["praca", Vector3(-3.3, 0, 5.72)], ["mesa", Vector3(5.26, 0, -1.92)], ["tendas", Vector3(-11.74, 0, 10.57)],
		["linha", Vector3(0.0, 0, -53.0)], ["cemiterio", Vector3(61.0, 0, -5.0)], ["cronista", Vector3(54.2, 0, -31.4)], ["pedra", Vector3(52.0, 0, 44.0)],
		["poco", Vector3(1.5, 0, 40.0)], ["feridos", Vector3(-62.13, 0, 26.43)], ["portao_oeste", Vector3(-93.4, 0, 0.0)], ["portao_norte", Vector3(0.0, 0, -92.9)]],
	"field_ash": [["chegada", Vector3(85.4, 0, 18.2)], ["posto", Vector3(-1.28, 0, 7.29)], ["trincheiras", Vector3(-56.0, 0, 0.0)], ["espadas", Vector3(6.0, 0, -52.0)],
		["altar_partido", Vector3(64.0, 0, -51.0)], ["torre", Vector3(1.0, 0, 56.0)], ["coliseu", Vector3(-38.1, 0, -51.08)], ["colosso", Vector3(-38.0, 0, 63.0)],
		["coveiro", Vector3(37.0, 0, 73.0)], ["tumbas", Vector3(61.0, 0, 51.0)], ["bivaque", Vector3(-23.67, 0, -70.92)]],
	"field_forge": [["chegada", Vector3(-22.4, 0, 89.9)], ["acampamento", Vector3(-1.28, 0, 7.29)], ["ponte", Vector3(-0.07, 0, -37.99)], ["forja", Vector3(4.0, 0, -67.0)],
		["patio", Vector3(-75.0, 0, 13.0)], ["canil", Vector3(47.0, 0, 67.0)], ["fundicao", Vector3(-40.0, 0, -65.6)], ["portao_trono", Vector3(65.4, 0, -65.4)],
		["desertor", Vector3(-64.0, 0, 46.0)], ["carvoeiro", Vector3(73.0, 0, -1.5)], ["juramento", Vector3(71.0, 0, 31.0)], ["olheiros", Vector3(25.62, 0, -71.17)]],
	# Ato V WP6: `poi` da Cidadela; salões das masmorras (places.DUNGEONS × 1,25) e pousos da arena da raide
	"throne_citadel": [["chegada", Vector3(-41.3, 0, 88.5)], ["posto", Vector3(-16.0, 0, 73.0)], ["rampa", Vector3(0.0, 0, 34.0)], ["patio", Vector3(0.0, 0, 17.5)],
		["galeria", Vector3(-56.0, 0, 4.0)], ["armas", Vector3(72.0, 0, 4.0)], ["arena", Vector3(0.0, 0, -58.0)], ["trono", Vector3(0.0, 0, -76.0)], ["porta", Vector3(67.0, 0, -46.0)]],
	"dg_arena": [["chegada", Vector3(0.0, 0, 44.0)], ["celas", Vector3(0.0, 0, 19.0)], ["arsenal", Vector3(37.5, 0, 7.5)], ["arquibancada", Vector3(-28.5, 0, -7.0)],
		["arena_norte", Vector3(7.5, 0, -33.0)], ["arena", Vector3(7.5, 0, -45.0)], ["tribuna", Vector3(16.0, 0, -52.0)]],
	"dg_foundry": [["chegada", Vector3(0.0, 0, 44.0)], ["fornalhas", Vector3(0.0, 0, 19.0)], ["moldes", Vector3(-34.5, 0, -5.5)], ["cadinho_entrada", Vector3(-1.1, 0, -37.83)],
		["cadinho", Vector3(7.5, 0, -45.0)], ["bigorna_l", Vector3(16.1, 0, -52.17)], ["bigorna_n", Vector3(14.67, 0, -36.4)]],
	"throne_heart": [["chegada", Vector3(0.0, 0, 44.0)], ["limiar", Vector3(0.0, 0, 30.0)], ["arena_entrada", Vector3(0.0, 0, -10.0)], ["quarto_ne", Vector3(8.49, 0, -25.99)],
		["quarto_se", Vector3(8.49, 0, -9.01)], ["quarto_so", Vector3(-8.49, 0, -9.01)], ["quarto_no", Vector3(-8.49, 0, -25.99)]],
	"hive_core": [["chegada", Vector3(0.0, 0, 96.5)], ["posto", Vector3(0.0, 0, 75.0)], ["galeria", Vector3(0.0, 0, 40.0)], ["lago", Vector3(0.0, 0, 32.0)],
		["ninhada", Vector3(42.0, 0, 46.0)], ["oeste", Vector3(-64.0, 0, 8.0)], ["porta", Vector3(71.0, 0, -43.0)], ["camara_entrada", Vector3(0.0, 0, -52.0)],
		["camara", Vector3(0.0, 0, -62.0)], ["coracao", Vector3(0.0, 0, -88.0)]],
	"dg_brood": [["chegada", Vector3(0.0, 0, 44.0)], ["tunel_entrada", Vector3(2.2, 0, 31.3)], ["tunel", Vector3(0.0, 0, 25.0)], ["corredor_porao", Vector3(17.8, 0, 10.4)],
		["porao", Vector3(37.5, 0, 7.5)], ["corredor_viveiro", Vector3(-12.5, 0, 1.8)], ["viveiro", Vector3(-32.5, 0, -10.0)], ["corredor_camara", Vector3(-16.2, 0, -34.1)],
		["camara", Vector3(7.5, 0, -36.0)]],
	"dg_digest": [["chegada", Vector3(0.0, 0, 44.0)], ["estomago", Vector3(0.0, 0, 25.0)], ["corredor_1", Vector3(-22.3, 0, 22.1)], ["valvula_1", Vector3(-37.5, 0, 10.0)],
		["corredor_2", Vector3(-30.6, 0, -11.2)], ["valvula_2", Vector3(-35.0, 0, -30.0)], ["corredor_3", Vector3(-12.7, 0, -44.3)], ["cisterna", Vector3(11.2, 0, -34.4)]],
	"hive_heart": [["chegada", Vector3(0.0, 0, 44.0)], ["limiar", Vector3(0.0, 0, 30.0)], ["corredor", Vector3(-6.6, 0, 4.7)], ["arena_entrada", Vector3(-3.3, 0, -8.0)],
		["arena_leste", Vector3(12.0, 0, -17.5)], ["arena_oeste", Vector3(-12.0, 0, -17.5)], ["arena_sul", Vector3(0.0, 0, -30.0)], ["coracao", Vector3(0.0, 0, -12.0)]],
	# Ato III parte 1 (WP5): Lumeria e os dois campos (paradas = `poi` dos JSON; no Bairro, Mercado e Jardim, ao lado do sino/fonte sólidos)
	"city_lumeria": [["chegada", Vector3(-96.0, 0, 0.0)], ["bairro", Vector3(-70.0, 0, -3.0)], ["praca", Vector3(0.0, 0, 0.0)], ["mercado", Vector3(5.0, 0, -56.0)], ["opera", Vector3(51.0, 0, -4.0)], ["jardim", Vector3(4.0, 0, 54.0)], ["relojoeiro", Vector3(46.61, 0, -48.36)], ["capela", Vector3(-31.84, 0, 43.24)], ["portao_n", Vector3(0.0, 0, -94.0)], ["portao_se", Vector3(72.01, 0, 60.42)]],
	"field_perfume": [["chegada", Vector3(0.0, 0, 107.7)], ["quinta", Vector3(0.0, 0, 6.5)], ["terracos", Vector3(-76.0, 0, -2.0)], ["lagar", Vector3(10.0, 0, -72.0)], ["marco", Vector3(10.0, 0, -54.0)], ["nevoa", Vector3(-40.0, 0, -57.0)], ["santuario", Vector3(82.0, 0, -16.0)], ["fugidos", Vector3(-45.0, 0, 75.0)], ["tanoeiro", Vector3(22.0, 0, 66.0)], ["destiladora", Vector3(79.0, 0, -45.0)]],
	"field_parade": [["chegada", Vector3(-76.7, 0, -64.4)], ["posto", Vector3(0.0, 0, 5.0)], ["arco", Vector3(-42.0, 0, -12.0)], ["arquibancadas", Vector3(-75.0, 0, 24.0)], ["carros", Vector3(10.0, 0, -75.0)], ["conservatorio", Vector3(75.0, 0, -8.0)], ["palco", Vector3(30.0, 0, 71.0)], ["veu", Vector3(16.0, 0, 61.0)], ["ponto", Vector3(41.0, 0, 17.0)], ["costureira", Vector3(-30.0, 0, 85.0)], ["altar", Vector3(59.0, 0, -67.0)], ["arraial", Vector3(-13.0, 0, -87.0)]],
	# Ato III WP6: a Fenda (poi do JSON) e as masmorras/raide (chegada, salões, sala do chefe)
	"rift_garden": [["chegada", Vector3(0.0, 0, -4.0)], ["posto", Vector3(0.0, 0, 4.0)], ["pavilhao", Vector3(0.0, 0, -62.0)], ["espelhos", Vector3(-84.0, 0, 8.0)], ["lago", Vector3(50.0, 0, 30.0)], ["labirinto", Vector3(-48.0, 0, 68.0)], ["coracao", Vector3(74.0, 0, -45.0)], ["anel_sul", Vector3(2.0, 0, 58.0)]],
	"dg_cellars": [["chegada", Vector3(0.0, 0, 40.0)], ["toneis", Vector3(0.0, 0, 18.0)], ["lateral", Vector3(-27.5, 0, -5.0)], ["leste", Vector3(37.5, 0, 10.0)], ["lagar", Vector3(7.5, 0, -32.0)], ["lagar_prensa", Vector3(7.5, 0, -50.0)]],
	"dg_mirrors": [["chegada", Vector3(0.0, 0, 40.0)], ["foyer", Vector3(0.0, 0, 21.5)], ["galeria", Vector3(0.0, 0, -7.5)], ["oeste", Vector3(-37.5, 0, -7.5)], ["leste", Vector3(37.5, 0, -7.5)], ["salao", Vector3(0.0, 0, -34.0)]],
	"dg_conservatory": [["chegada", Vector3(0.0, 0, 40.0)], ["entrada", Vector3(0.0, 0, 19.0)], ["oeste", Vector3(-37.5, 0, -5.0)], ["leste", Vector3(37.5, 0, -5.0)], ["concerto", Vector3(0.0, 0, -34.0)]],
	"rift_heart": [["chegada", Vector3(0.0, 0, 40.0)], ["arena", Vector3(0.0, 0, -4.0)], ["chefe", Vector3(0.0, 0, -28.0)]],
	# Ato II, fase 1: Costa Partida, Porto Esperança e Grutas Goblin
	"field_coast": [["ponte_costa", Vector3(-62.2, 0, 38.9)], ["encruzilhada", Vector3(4, 0, 6)], ["praia", Vector3(-12, 0, 62)], ["mae_das_mares", Vector3(4, 0, 60)], ["farol", Vector3(54, 0, 74)],
		["santuario", Vector3(86, 0, 26)], ["ginetes", Vector3(62, 0, -50)], ["falesias", Vector3(-6, 0, -74)], ["palafitas", Vector3(-78, 0, 18)],
		["grutas", Vector3(-70, 0, -28)], ["ponte_mangue", Vector3(-52, 0, -10)], ["chegada", Vector3(92, 0, 12)], ["passo_estepes", Vector3(28, 0, -72)],
		["varas_farol", Vector3(46, 0, 71)]],
	"city_port": [["chegada_navio", Vector3(-3, 0, 52)], ["praca", Vector3(0, 0, 18)], ["portao_norte", Vector3(0, 0, -30)], ["cais", Vector3(4, 0, 58)],
		["farolete", Vector3(45, 0, 56)], ["taverna", Vector3(-21, 0, 14)], ["garganta", Vector3(40, 0, -60)],
		["estaleiro", Vector3(-40, 0, 58)], ["hortas", Vector3(-62, 0, 2)], ["posto", Vector3(57, 0, -26)], ["portao_oeste", Vector3(-40, 0, 8)], ["garganta_costa", Vector3(-72, 0, -25)],
		["pescadores_cais", Vector3(3, 0, 66)], ["cais_oeste", Vector3(-6, 0, 65.5)]],
	# Ato II, fase 2: Estepes de Cinza e os três acampamentos de guerra
	"field_steppe": [["posto_caravana", Vector3(0, 0, 4)], ["vao_oeste", Vector3(-24, 0, 0)], ["ponte_oeste", Vector3(-45, 0, -5)], ["front_trolls", Vector3(-80, 0, 2)],
		["front_ghar", Vector3(58, 0, -32)], ["front_fogo", Vector3(66, 0, 46)], ["mamutes", Vector3(-84, 0, 52)], ["desertores", Vector3(-34, 0, -78)],
		["totem_partido", Vector3(34, 0, -68)], ["totem_ventos", Vector3(22, 0, -58)], ["passo_kharzun", Vector3(0, 0, -92)], ["chegada_costa", Vector3(-15, 0, 88)],
		["cabana_marfim", Vector3(-56, 0, 78)], ["ravina_leste", Vector3(96, 0, 22)]],
	# Ato II, fase 3: Monte Kharzun
	"field_kharzun": [["acampamento", Vector3(0, 0, 4)], ["chegada", Vector3(0, 0, 88)], ["portao_leste", Vector3(30, 0, 0)], ["canil", Vector3(84, 0, 6)],
		["minas", Vector3(-76, 0, -2)], ["cabana_xama", Vector3(-44, 0, 20)], ["santuario_anoes", Vector3(-72, 0, 42)], ["libertos", Vector3(32, 0, 56)],
		["ponte_norte", Vector3(1.6, 0, -50)], ["forja", Vector3(56, 0, -68)], ["matadores", Vector3(-66, 0, -60)], ["portao_cidadela", Vector3(0, 0, -84)]],
	# Salão dos Matadores e Cidadela de Kharzun (masmorras do Monte Kharzun)
	"dg_slayers": [["entrada", Vector3(0, 0, 40)], ["vestibulo", Vector3(0, 0, 29)], ["galeria", Vector3(-15, 0, -8)], ["venenos", Vector3(30, 0, -13)], ["mestre", Vector3(5, 0, -46)]],
	"kharzun_citadel": [["chegada", Vector3(0, 0, 94)], ["barbaca", Vector3(0, 0, 74)], ["patio", Vector3(0, 0, 40)], ["canis", Vector3(-44, 0, 46)], ["rampa", Vector3(-72, 0, 26)],
		["arena_lobo", Vector3(-78, 0, -6)], ["caverna", Vector3(44, 0, 46)], ["pocas", Vector3(72, 0, 26)], ["arena_pedra", Vector3(78, 0, -6)], ["fundicao", Vector3(34, 0, 4)],
		["arena_forja", Vector3(50, 0, -40)], ["selo", Vector3(0, 0, -4)], ["porta_trono", Vector3(0, 0, -20)], ["trono", Vector3(0, 0, -48)]],
	"fort_trolls": [["chegada", Vector3(90, 0, 0)], ["ponte_fenda", Vector3(44, 0, -13)], ["portao", Vector3(4, 0, 0)], ["toca", Vector3(-30, 0, 0)]],
	"fort_fire": [["chegada", Vector3(-73.7, 0, -51.6)], ["torres", Vector3(-41, 0, -28.7)], ["portao", Vector3(-3.3, 0, -2.3)], ["pira", Vector3(27.9, 0, 19.5)]],
	"fort_war": [["chegada", Vector3(-77.9, 0, 45)], ["posto", Vector3(-59.6, 0, -23.3)], ["portao", Vector3(-3.5, 0, 2)], ["arena", Vector3(24.2, 0, -14)]],
	"dg_goblin": [["entrada", Vector3(0, 0, 40)], ["lamacal", Vector3(0, 0, 26)], ["forja", Vector3(-36, 0, -4)], ["tambores", Vector3(34, 0, -18)], ["selo", Vector3(0, 0, -42)]],
	"dg_gruta": [["entrada", Vector3(0, 0, 40)], ["salao", Vector3(-20, 0, 22)], ["chefe", Vector3(8, 0, -30)]],
	"dg_catacumbas": [["entrada", Vector3(0, 0, 40)], ["vestibulo", Vector3(0, 0, 22)], ["oeste", Vector3(-30, 0, 18)], ["capitao", Vector3(-24, 0, -32)], ["alcova", Vector3(40, 0, 38)], ["viuva", Vector3(24, 0, -32)], ["selo", Vector3(0, 0, -6)]],
	"dg_catacumbas_trono": [["galeria", Vector3(0, 0, 18)], ["trono", Vector3(0, 0, -14)]],
	"dg_coracao": [["entrada", Vector3(0, 0, 40)], ["raizes", Vector3(0, 0, 24)], ["seiva", Vector3(-30, 0, -8)], ["trono", Vector3(8, 0, -40)]],
	"dg_pedreira": [["entrada", Vector3(0, 0, 40)], ["mineiros", Vector3(0, 0, 26)], ["musgo", Vector3(-36, 0, 18)], ["ancestral", Vector3(-30, 0, -38)],
		["cristal", Vector3(36, 0, 18)], ["guardia", Vector3(30, 0, -38)], ["veio", Vector3(0, 0, -8)]],
	"dg_pedreira_coracao": [["galeria", Vector3(0, 0, 22)], ["coracao", Vector3(0, 0, -16)]],
	"dg_ninho": [["entrada", Vector3(0, 0, 40)], ["salao", Vector3(20, 0, 22)], ["chefe", Vector3(-8, 0, -30)]],
	"dg_cripta": [["entrada", Vector3(0, 0, 40)], ["salao", Vector3(-20, 0, 22)], ["chefe", Vector3(8, 0, -30)]],
	"field_crab_beach": [["chegada", Vector3(-20.9, 0, -77.9)], ["rancho", Vector3(-37, 0, -68)], ["praia_norte", Vector3(2, 0, -40)], ["meio", Vector3(15, 0, 2.5)],
		["praia_sul", Vector3(2, 0, 45)], ["recife_rei", Vector3(-29, 0, 64)], ["areal", Vector3(52, 0, 40)], ["lagoa", Vector3(54, 0, -2)], ["coqueiral", Vector3(36, 0, -44)]],
	"field_hollow": [["chegada", Vector3(33.6, 0, -75.5)], ["acampamento", Vector3(2, 0, -12)], ["prado", Vector3(-45, 0, 30)], ["colmeia", Vector3(10, 0, 58)],
		["filhotes", Vector3(41, 0, 21)], ["ursos", Vector3(70, 0, -36)], ["toca", Vector3(50, 0, 50)], ["aprendiz", Vector3(-64, 0, 48)]],
	"field_grove": [["chegada", Vector3(-80, 0, -6)], ["posto", Vector3(-56, 0, -4)], ["aldeia", Vector3(46, 0, 8)], ["arquidruida", Vector3(44, 0, -42)], ["lobos", Vector3(-40, 0, -46)], ["ursos", Vector3(56, 0, 50)], ["chamados", Vector3(18, 0, 56)]],
	"field_forest": [["ponte_leste", Vector3(32.2, 0, -2)], ["cristal_posto", Vector3(-2.5, 0, -1.5)], ["herborista", Vector3(-41, 0, 38)], ["cacador", Vector3(62, 0, -14)], ["emboscada", Vector3(38, 0, 88)], ["circulo", Vector3(-27, 0, -92)], ["ninho", Vector3(-60, 0, 86)], ["pedreira", Vector3(-74, 0, -26)],
		["hub", Vector3(0, 0, 5)], ["chegada", Vector3(-100, 0, 9)], ["ponte", Vector3(26, 0, -6)],
		["bandidos_portao", Vector3(52, 0, -40)], ["bandidos_centro", Vector3(66, 0, -56)], ["aranhas", Vector3(-50, 0, -50)],
		["ents", Vector3(56, 0, 54)], ["arvore_mae", Vector3(8, 0, -76)], ["pantano", Vector3(-30, 0, 66)],
		["borda_norte", Vector3(-18, 0, -104)], ["borda_leste", Vector3(94, 0, 25)],
		["garganta_sul", Vector3(-17, 0, 101)], ["trilha_sul", Vector3(-8, 0, 88)], ["posto_norte", Vector3(-6, 0, -8)]],
	"field_oaths": [["chegada", Vector3(-53, 0, -63)], ["vigilia", Vector3(0, 0, 4)], ["cemiterio", Vector3(-70, 0, 8)], ["tumulo_vorhag", Vector3(-78, 0, -6)],
		["ruas", Vector3(50, 0, -48)], ["vala", Vector3(-40, 0, 56)], ["colina", Vector3(46, 0, 58)], ["zigurate", Vector3(72, 0, 6)],
		["estandarte", Vector3(-26, 0, -10)], ["sineiro", Vector3(-56, 0, -34)], ["corveira", Vector3(18, 0, -72)], ["pedra_nomes", Vector3(-14, 0, -54)],
		["ponte_se", Vector3(42.5, 0, 43)], ["ponte_sul", Vector3(-16, 0, 79)]],
	"field_marsh": [["chegada", Vector3(-7.4, 0, -82)], ["hub", Vector3(0, 0, 4)], ["charco", Vector3(-62, 0, -12)], ["mata_teias", Vector3(54, 0, -42)],
		["cais", Vector3(-38, 0, 64)], ["ponta_bocarra", Vector3(44, 0, 66)], ["benzedeira", Vector3(-56, 0, 28)], ["bento", Vector3(22, 0, -66)],
		["altar", Vector3(-22, 0, -50)], ["viveiro", Vector3(66, 0, 2)], ["lagoa", Vector3(-12, 0, 42)], ["cipreste", Vector3(-26, 0, -30)],
		["ponte_corrego", Vector3(38, 0, 28)], ["ponte_sul", Vector3(-31, 0, 71)]],
	"fort_ghoul": [["chegada", Vector3(90, 0, 0)], ["lagoa", Vector3(74, 0, 14)], ["ninho_oeste", Vector3(58, 0, 52)], ["ponte_oeste", Vector3(42.7, 0, 52.7)], ["ponte_leste", Vector3(38.3, 0, -42.5)], ["ninho_leste", Vector3(18, 0, -50)], ["brecha", Vector3(6, 0, 0)], ["patio", Vector3(-22, 0, -4)], ["cranio", Vector3(-50, 0, 0)]],
	"fort_bones": [["chegada", Vector3(0, 0, 90)], ["cemiterio", Vector3(-60, 0, 84)], ["ponte_ossos", Vector3(-6, 0, 50)], ["cripta_oeste", Vector3(-50, 0, 66)], ["cripta_leste", Vector3(52, 0, 16)], ["patamar", Vector3(-20, 0, 0)], ["portao", Vector3(0, 0, 4)], ["patio", Vector3(4, 0, -22)]],
	"fort_frost": [["chegada", Vector3(0, 0, -90)], ["lago", Vector3(12, 0, -56)], ["navio", Vector3(30, 0, -84)], ["acamp_oeste", Vector3(54, 0, -40)], ["acamp_leste", Vector3(-52, 0, -30)], ["ponte_gelo", Vector3(0, 0, -10)], ["patio", Vector3(-4, 0, 22)]],
	"lich_citadel": [["chegada", Vector3(-58.9, 0, 65.4)], ["portao_cidade", Vector3(-47.1, 0, 46.4)], ["avenida", Vector3(-32.4, 0, 30)], ["rua_oeste", Vector3(-66.9, 0, -6.4)],
		["posto_oeste", Vector3(-64.8, 0, -20.7)], ["posto_leste", Vector3(32.5, 0, 53.5)], ["ossuario", Vector3(-7.7, 0, 14.6)], ["anel_leste", Vector3(44.9, 0, 18.9)],
		["portao_palacio", Vector3(-1.3, 0, 1.5)], ["trono", Vector3(20.4, 0, -16.6)], ["cemiterio", Vector3(20.1, 0, -76.1)]],
	"field_ruins": [["cais_bren", Vector3(86, 0, -22)], ["front_oeste", Vector3(-78, 0, -13)], ["torre", Vector3(-66, 0, 24)], ["praca_catedral", Vector3(0, 0, 18)], ["mercado", Vector3(26, 0, 30)], ["quartel", Vector3(-26, 0, -30)], ["portao_oeste", Vector3(-46, 0, 0)],
		["portao_norte", Vector3(0, 0, -46)], ["portao_sul", Vector3(0, 0, 46)], ["front_carnical", Vector3(-76, 0, -6)], ["front_ossos", Vector3(8, 0, -80)],
		["front_gelo", Vector3(-6, 0, 80)], ["cripta", Vector3(20, 0, -80)], ["chegada", Vector3(94, 0, -5)], ["dragonete", Vector3(64, 0, 44)], ["capela", Vector3(90, 0, 18)],
		["ninho", Vector3(-66, 0, 36)], ["coveiro", Vector3(70, 0, -32)]],
	"elf_city": [["praca_arvore", Vector3(12, 0, 14)], ["mercado", Vector3(30, 0, 30)], ["quartel", Vector3(40, 0, -20)], ["jardim", Vector3(-30, 0, 30)],
		["anel_externo", Vector3(-42, 0, -4)], ["casas_norte", Vector3(-6, 0, -46)], ["portao_sul", Vector3(0, 0, 66)], ["chegada", Vector3(0, 0, 92)],
		["forte_matilha", Vector3(16, 0, -76)], ["forte_ninho", Vector3(-40, 0, -68)], ["forte_seiva", Vector3(76, 0, 14)], ["bosque", Vector3(60, 0, -50)],
		["poco", Vector3(-90, 0, 8)], ["cerco", Vector3(30, 0, 74)],
		["ponte_oeste", Vector3(-80.9, 0, 1.7)], ["ponte_sudoeste", Vector3(-53.1, 0, 83.6)], ["margem_oeste", Vector3(-76, 0, 60)],
		["praca_vigilia", Vector3(7, 0, 17.5)], ["praca_emissario", Vector3(-8, 0, 19.5)], ["portao_leste_seiva", Vector3(70, 0, 1)], ["portao_no_seiva", Vector3(-38, 0, -61)]],      # cenário que troca com o Rei (lotes elfa_guerra_det / elfa_tregua_det)
}
const TOUR := [["ponte_lago", Vector3(-15.5, 0, 70)], ["anciao", Vector3(2, 0, -8)], ["lenhador", Vector3(-92, 0, -46)], ["eremita", Vector3(47, 0, 96)], ["covil", Vector3(-20, 0, -48)], ["marco", Vector3(-54, 0, 78)], ["gruta", Vector3(84, 0, -29)],
	["hub", Vector3(0, 0, 4)], ["portao_sul", Vector3(0, 0, 38)], ["lago", Vector3(6, 0, 58)],
	["bosque", Vector3(66, 0, 8)], ["colinas", Vector3(-4, 0, -68)], ["clareira", Vector3(-70, 0, 26)],
	["castelo", Vector3(28, 0, -38)], ["ponte", Vector3(-47, 0, 9)], ["fazenda", Vector3(-48, 0, 58)],
	["portal_floresta", Vector3(94, 0, -28)], ["portal_ruinas", Vector3(-94, 0, -26)],
	["borda_norte", Vector3(0, 0, -111)], ["borda_leste", Vector3(107, 0, 39)], ["borda_sudoeste", Vector3(-58, 0, 100)]]

var _smoke_test := false
var _smoke_t := 0.0
var _smoke_stage := 0
var _shot_path := ""
var _tour_dir := ""          # --tour=<pasta>: screenshots pelos POIs da zona e sai
var _tour_i := 0
var _tour_t := 0.0
var _tour_map := "city_aldara"
var _water_dir := ""         # --water_tour=<pasta>: foto da água em vários mapas (rio, ponte, lago, mar...) e sai
var _water_i := 0
var _water_t := 0.0
var _tour_k := 0                         # foto da parada atual (--tour_seq)
var showcase: Showcase = null     # --showcase=<classe|all> [--skill=<id>] --out=<pasta> [--check]: bancada de skills
var _playtest_dir := ""
var _playtest: Playtest = null
var _soak_left := 0.0
var _soak_brain: BotBrain = null
var _soak_t := 0.0
var _soak_frames := 0
var _soak_ticks0 := 0
var _soak_worst := 0.0

var _soak_map := ""
var _soak_boss := ""            # --soak_boss=<id>: o grupo vai até o chefe e briga com ele (medir FPS na luta)
var _soak_boss_placed := false
var _soak_gpu := 0.0
var _soak_rcpu := 0.0
var _soak_phys := 0.0
var _soak_draws := 0.0
var _boot_left := 0.0            # --boot_trace=<s>: linha BOOTFPS por segundo desde o mundo pronto (FPS, tick, mapas parados)
var _boot_t := 0.0
var _boot_frames := 0
var _boot_worst := 0.0
var _boot_total := 0.0

## Só a DECISÃO da partida automática, sem efeito nenhum (a tela inicial chama antes de montar o menu; design/ux/start-flow.md §8).
## Devolve a classe ("" = tela inicial). Decidem: --autostart, --tour, --water_tour, --showcase, --playtest, --soak, --perf;
## --preset/--level/--ascend/--gear são parâmetros e nunca disparam. `returning` (voltou pelo Esc) cancela tudo.
static func autostart_class(args: PackedStringArray, returning: bool) -> String:
	if returning:
		return ""
	var autostart := ""
	if _arg_flag(args, "--tour"):
		autostart = "paladin"
	if _arg_flag(args, "--water_tour"):
		autostart = "paladin"
	if "--autostart" in args or _arg_flag(args, "--autostart"):
		autostart = _arg_value(args, "--autostart", "paladin")
	if _arg_flag(args, "--showcase"):
		var sc_cls := _arg_value(args, "--showcase")
		autostart = sc_cls if GameData.classes.has(sc_cls) else "paladin"
	if _arg_flag(args, "--playtest"):
		autostart = "paladin" if autostart == "" else autostart
	if _arg_flag(args, "--soak"):
		autostart = "berserker" if autostart == "" else autostart
	if "--perf" in args or "--bench" in args or _arg_flag(args, "--bench"):
		autostart = "paladin"
	return autostart

## `--x=<valor>` está em `args` (como DevArgs.flag, mas sobre uma lista dada).
static func _arg_flag(args: PackedStringArray, name: String) -> bool:
	for a in args:
		if a.begins_with(name + "="):
			return true
	return false

## Valor de `--x=<valor>` em `args` (o último); `default` se não veio.
static func _arg_value(args: PackedStringArray, name: String, default: String = "") -> String:
	var out := default
	var pre := name + "="
	for a in args:
		if a.begins_with(pre):
			out = a.substr(pre.length())
	return out

## Antes do jogo (no main): liga as chaves de medição e monta o que a partida automática pede. A decisão em si é
## `autostart_class` (a tela inicial já a tomou); devolve a mesma classe ("" = partida do jogador).
## `returning` = não é partida automática (voltou pelo Esc / veio do menu): não arma tour nem bancada.
func before_start(returning: bool) -> String:
	var autostart := autostart_class(DevArgs.all(), returning)
	_shot_path = DevArgs.value("--screenshot")
	if DevArgs.flag("--bind"):          # --bind=potion_1:Z[,ação:tecla]: teclas trocadas só nesta partida (não grava o settings.cfg)
		print("BIND %d %s" % [KeyBindings.apply_spec(DevArgs.value("--bind")), DevArgs.value("--bind")])
	_tour_map = DevArgs.value("--tour_map", _tour_map)
	if DevArgs.flag("--tour"):
		_tour_dir = DevArgs.value("--tour")
	if DevArgs.flag("--water_tour"):
		_water_dir = DevArgs.value("--water_tour")
	if DevArgs.flag("--showcase") and not returning:
		var sc_cls := DevArgs.value("--showcase")
		showcase = Showcase.new()
		showcase.setup(main, sc_cls, DevArgs.value("--skill"), DevArgs.value("--out"), DevArgs.has("--check"))
	if DevArgs.flag("--gfx"):        # --gfx=<n>: preset de GraphicsSettings só nesta partida (não salva); comparar FPS/imagem
		GraphicsSettings.preset = clampi(int(DevArgs.value("--gfx")), 0, GraphicsSettings.PRESETS.size() - 1)
		GraphicsSettings.apply(main.get_viewport())
	# Acessibilidade só nesta partida (não salva): --contrast=0|1|2 (avisos), --ally_fx=0|1|2, --shake=0..1, --flash=0..1
	if DevArgs.flag("--contrast"):
		AccessSettings.contrast = clampi(int(DevArgs.value("--contrast")), 0, AccessSettings.CONTRAST_NAMES.size() - 1)
	if DevArgs.flag("--ally_fx"):
		AccessSettings.ally_fx = clampi(int(DevArgs.value("--ally_fx")), 0, AccessSettings.DENSITY_NAMES.size() - 1)
	if DevArgs.flag("--shake"):
		AccessSettings.set_shake(float(DevArgs.value("--shake")), false)
	if DevArgs.flag("--flash"):
		AccessSettings.set_flash(float(DevArgs.value("--flash")), false)
	if DevArgs.has("--fx_shadows"):      # medir: efeitos com sombra (como era)
		FxManager.fx_shadows = true
	if DevArgs.has("--no_buff_fx"):     # medir: sem buffs no boneco (BuffAura)
		BuffAura.enabled = false
	if DevArgs.has("--no_prune"):
		KitModel.prune = false
	if DevArgs.has("--no_away"):
		Sim.away_every = 1
	if DevArgs.has("--no_merge"):
		KitModel.merge = false
		RigidMerge.enabled = false
	if DevArgs.has("--no_vcol_merge"):  # fusão antiga do kit: uma superfície por cor
		KitModel.vcol_merge = false
	main._cull_test = DevArgs.value("--cull_test")          # hide|noproc (medir: só esconde / só para de processar)
	if DevArgs.flag("--view_budget"):    # ms por quadro para criar bonecos da fila (0 = tudo de uma vez, como antes)
		main.view_budget_ms = float(DevArgs.value("--view_budget"))
	elif _review_shots():                # foto/filme de revisão: todos os bonecos já no quadro (o orçamento é para jogar)
		main.view_budget_ms = 0.0
	if DevArgs.has("--anim_test"):
		EntityView.anim_test = true
	if DevArgs.has("--no_anim_lod"):
		EntityView.anim_lod = false
	if DevArgs.flag("--cull"):        # medir: distância de corte dos bonecos
		main.VIEW_CULL_DIST = float(DevArgs.value("--cull"))
	_soak_map = DevArgs.value("--soak_map")
	_soak_boss = DevArgs.value("--soak_boss")
	if _soak_boss != "":                 # mapa do chefe: o do spawner dele
		for mid in GameData.maps:
			for sp in GameData.maps[mid].spawners:
				if sp["monster_id"] == _soak_boss:
					_soak_map = mid
	if DevArgs.flag("--playtest"):    # playtest: segue a cadeia principal como jogador e grava log/fotos (game/dev/playtest.gd)
		_playtest_dir = DevArgs.value("--playtest")
	if DevArgs.flag("--boot_trace"):  # medir o começo: FPS/tick por segundo (o jogador fica parado; sai no fim)
		_boot_left = float(DevArgs.value("--boot_trace"))
	if DevArgs.flag("--soak"):        # joga sozinho (cérebro de bot) por N s e imprime FPS/nós/memória a cada 5 s
		_soak_left = float(DevArgs.value("--soak"))
	if DevArgs.flag("--fish_shot"):     # pesca (profissoes.md §3.1): <pasta>/a_cast.png, b_bite.png, c_caught.png
		_fish_shot.call_deferred(DevArgs.value("--fish_shot"))
	if DevArgs.flag("--gather_shot"):   # colhendo minério e erva (fotos <png>_ore.png / <png>_herb.png)
		_gather_shot.call_deferred(DevArgs.value("--gather_shot"))
	if DevArgs.flag("--recall_shot"):   # --recall_shot=<png> [--recall_close]: barreira nas barras, F1-F3 com recargas próprias, volta à cidade (quadros) e interrupção
		_recall_shot.call_deferred(DevArgs.value("--recall_shot"))
	if DevArgs.has("--perf") and not returning:     # mede a cidade cheia por ~8 s e sai (FPS, draw calls, nós, tempo da sim)
		_perf_run()
	if (DevArgs.has("--bench") or DevArgs.flag("--bench")) and not returning:     # bancada: 5 cenas fixas, linha BENCH por cena + production/qa/perf/bench.csv
		var bench := PerfBench.new()
		bench.name = "PerfBench"
		bench.main = main
		bench.dev = self
		add_child(bench)
		var only := DevArgs.value("--bench")
		bench.run.call_deferred(PackedStringArray() if only == "" else only.split(","), DevArgs.value("--bench_tag"))
	if returning:
		autostart = ""
		_tour_dir = ""
		showcase = null
	return autostart

## Modo de revisão que tira foto/filme (o boneco tem de estar lá quando a foto sai): `*shot*`, `*film*`, `--tour`...
static func _review_shots() -> bool:
	return review_shots_in(DevArgs.all())

## Pura: os argumentos pedem foto/filme/tour (revisão que não pode ter caixa no meio da tela).
static func review_shots_in(args: PackedStringArray) -> bool:
	for a in args:
		for k in ["shot", "film", "tour", "showcase", "playtest", "sheet"]:
			if a.begins_with("--") and a.split("=")[0].contains(k):
				return true
	return false

## Logo depois do start_game da partida automática: monta a cena de revisão pedida.
func after_start() -> void:
	if DevArgs.has("--return_check"):      # revisão: menu do Esc (foto) e "voltar ao menu"
		_menu_check()
		return
	if DevArgs.flag("--tip_shot"):          # revisão: cartão de dica (--tip=<id>, padrão attack)
		_tip_shot(DevArgs.value("--tip_shot"))
		return
	if DevArgs.flag("--act_end_shot"):      # revisão: festa do fim do Ato I (praça) e a tela de encerramento
		_act_end_shot(DevArgs.value("--act_end_shot"))
		return
	_smoke_test = showcase == null and not DevArgs.has("--perf") and not (DevArgs.has("--bench") or DevArgs.flag("--bench"))
	if DevArgs.flag("--zone_shot"):       # --zone_shot=<pasta> [--zone_to=<mapa>]: tela de carregamento da troca de mapa (meio e depois)
		_smoke_test = false
		_zone_shot.call_deferred(DevArgs.value("--zone_shot"), DevArgs.value("--zone_to", "dg_catacumbas"))
		return
	if DevArgs.flag("--block_shot"):      # fotos do bloqueio e do aparar (escudo: --shield=<id>)
		_smoke_test = false
		_block_shot(DevArgs.value("--block_shot"))
	if DevArgs.flag("--probe_px") or DevArgs.flag("--probe_at"):   # lista o que se desenha perto de um ponto (pixel 1920x1080 ou x,z) e sai
		_smoke_test = false
		_probe_near.call_deferred()
	if showcase:
		main.camera.distance = 9.0
		main.add_child(showcase)
	if DevArgs.flag("--map_shot"):  # foto do mapa em tela cheia (M) e sai
		_smoke_test = false
		_map_shot.call_deferred(DevArgs.value("--map_shot"))
	if DevArgs.flag("--quests"):    # começa com estas quests concluídas (revisar conquista: --quests=dw_ghoul_boss)
		for qid in DevArgs.value("--quests").split(","):
			if not Sim.player.quests_completed.has(qid):
				Sim.player.quests_completed.append(qid)
		MapBuilder.apply_conquest(main.map_node)
	if DevArgs.flag("--mount_kind"):    # --mount_kind=dire_wolf: libera (missão) e escolhe o bicho (revisar a montaria)
		var mk := DevArgs.value("--mount_kind")
		var mq: String = Balance.MOUNT_KINDS.get(mk, {}).get("quest", "")
		if mq != "" and not Sim.player.quests_completed.has(mq):
			Sim.player.quests_completed.append(mq)
		Sim.set_mount_kind(Sim.player, mk)
	if DevArgs.has("--mount"):      # começa a cavalo (revisar a montaria)
		Sim.player.mounted = true
	if DevArgs.has("--ascend") and not DevArgs.flag("--bag_shot"):     # ascendido (nível 35 ou --level): teias gastas como bot, barra de 10
		_ascend_player()
	if DevArgs.has("--loot_demo"):  # amostra de drops ao lado do jogador (revisar o baú)
		_smoke_test = false
		_loot_demo()
	if DevArgs.flag("--gear"):      # --gear=<set_id>: começa vestindo um conjunto (revisar visual/ícones do lendário no smoke)
		_wear_set(DevArgs.value("--gear"))
	if DevArgs.flag("--bag_shot"):      # foto da bolsa e da ficha com uma amostra de cada tipo de item
		_smoke_test = false
		_bag_shot(DevArgs.value("--bag_shot"))
	if DevArgs.flag("--mvp_shot"):      # --mvp_shot=<pasta>: prêmio de MVP, Baú, loja do Intendente, pergaminho no ferreiro, aba Montaria; sai
		_smoke_test = false
		_mvp_shot(DevArgs.value("--mvp_shot"), DevArgs.value("--mvp_kind", "war_boar"), DevArgs.value("--mvp_barding", "barding_iron"))
	if DevArgs.flag("--cards_shot"):    # --cards_shot=<pasta>: janela C aba Cartas, Bestiário e baú de carta no chão; sai
		_smoke_test = false
		_cards_shot(DevArgs.value("--cards_shot"))
	if DevArgs.flag("--auto_potion_shot"):     # --auto_potion_shot=<pasta>: aba Auto-poção no Esc e o "A" nas vagas da barra; sai
		_smoke_test = false
		_auto_potion_shot(DevArgs.value("--auto_potion_shot"))
	if DevArgs.flag("--ult_shot"):      # --ult_shot=<pasta>: moldura da Suprema (R) travada, vazia, meia, cheia e na trava + chuva no chão; sai
		_smoke_test = false
		_ult_shot(DevArgs.value("--ult_shot"))
	if DevArgs.flag("--elem_shot"):     # --elem_shot=<pasta>: o elemental de cada forma em cada estágio ao lado do mago (elem_<forma>_<estágio>.png); sai
		_smoke_test = false
		_elem_shot(DevArgs.value("--elem_shot"))
	if DevArgs.flag("--boss_film"):     # --boss_film=<chefe>[,..] --out=<pasta>: cada skill do chefe lançada num grupo parado, 3 quadros por skill
		_smoke_test = false
		_boss_film(Array(DevArgs.value("--boss_film").split(",")), DevArgs.value("--out"))
	if DevArgs.flag("--world_boss"):    # --world_boss=<id>[,..] [--world_boss_shot=<pasta>]: chefe de mundo SÓ PARA TESTE (sem nascer na hora ainda)
		_smoke_test = false
		_world_boss.call_deferred(Array(DevArgs.value("--world_boss").split(",")), DevArgs.value("--world_boss_shot"))
	if DevArgs.flag("--boss_arrow_shot"):  # --boss_arrow_shot=<pasta>: seta laranja do Chefe de Mundo (outro mapa = portal; mesmo mapa = borda; vivo; mapa grande); sai
		_smoke_test = false
		_boss_arrow_shot.call_deferred(DevArgs.value("--boss_arrow_shot"))
	if DevArgs.flag("--moments_shot"):  # --moments_shot=<pasta>: Momentos do Mundo (aviso no chat + mapa, luta com bots chegando, caravana, Feira, Acampamento); sai
		_smoke_test = false
		_moments_shot.call_deferred(DevArgs.value("--moments_shot"))
	if DevArgs.flag("--arena_shot"):    # --arena_shot=<pasta>: Campo de Caça da Guilda (aba, sem entrada, pausa, leva 10 com chefe, resumo); sai
		_smoke_test = false
		_arena_shot(DevArgs.value("--arena_shot"))
	if DevArgs.flag("--guild_shot"):    # --guild_shot=<pasta>: convite, fundar, janela O (abas), chat Guilda, socorro no minimapa, plaquinhas; sai
		_smoke_test = false
		_guild_shot(DevArgs.value("--guild_shot"))
	if DevArgs.flag("--guild_invite_shot"):   # --guild_invite_shot=<pasta>: janela O com membro muito abaixo (Convidar aceso) e depois do piso; sai
		_smoke_test = false
		_guild_invite_shot(DevArgs.value("--guild_invite_shot"))
	if DevArgs.flag("--gvg_shot"):      # --gvg_shot=<pasta>: Guerra de Guildas (aba Guerra, preparação, faixa com portão caindo, roda, canhão, resumo); sai
		_smoke_test = false
		_gvg_shot(DevArgs.value("--gvg_shot"))
	if DevArgs.flag("--gvg_real_shot"): # --gvg_real_shot=<pasta> [--gvg_defend]: guerra DE VERDADE no gvg_field (preparação, luta, castelo S, resumo); sai
		_smoke_test = false
		_gvg_real_shot(DevArgs.value("--gvg_real_shot"))
	if DevArgs.flag("--auction_shot"):  # --auction_shot=<pasta>: Leiloeiro (ícone, diálogo, abas Comprar/Vender/Meus anúncios/Caixa, aviso de venda); sai
		_smoke_test = false
		_auction_shot(DevArgs.value("--auction_shot"))
	if DevArgs.flag("--rift_shot"):     # --rift_shot=<pasta> [--rift_level=N]: Pedra das Fendas (janela) e a Fenda por dentro no nível N; sai
		_smoke_test = false
		if DevArgs.has("--rift_gates"):    # --rift_shot=<pasta> --rift_gates: portas da Arena Eterna (M1) numa corrida Normal
			_rift_gates_shot(DevArgs.value("--rift_shot"))
		elif DevArgs.has("--rift_affixes"):     # --rift_shot=<pasta> --rift_affixes: afixos da Mítica (M2), uma cena por afixo
			_rift_affix_shot(DevArgs.value("--rift_shot"))
		else:
			_rift_shot(DevArgs.value("--rift_shot"))
	if DevArgs.flag("--dg60_ui_shot"):  # --dg60_ui_shot=<pasta>: Pedra com Normal/Heroica/Mítica, Diário de Encontros e o rastreador da masmorra grande; sai
		_smoke_test = false
		_dg60_ui_shot(DevArgs.value("--dg60_ui_shot"))
	if DevArgs.flag("--ancestral_shot"):    # --ancestral_shot=<pasta>: Mestre das Fendas (loja, aprimorar) e o Set Ancestral vestido; sai
		_smoke_test = false
		_ancestral_shot(DevArgs.value("--ancestral_shot"))
	if DevArgs.flag("--vault_shot"):    # --vault_shot=<pasta>: Cofre da Concórdia (M2) em 3/8, aberto com 3 peças e depois de escolher; sai
		_smoke_test = false
		_vault_shot(DevArgs.value("--vault_shot"))
	if DevArgs.flag("--theme_dg_shot"):  # --theme_dg_shot=<pasta>: porta da Masmorra Temática (Heroica trancada/aberta) e o rastreador dentro; sai
		_smoke_test = false
		_theme_dg_shot(DevArgs.value("--theme_dg_shot"))
	if DevArgs.flag("--raid60_shot"):   # --raid60_shot=<pasta>: porta da raide do 60 (trancada/aberta), os 10 quadros dentro da Heroica e o /r; sai
		_smoke_test = false
		_raid60_shot(DevArgs.value("--raid60_shot"))
	if DevArgs.flag("--gbank_shot"):    # --gbank_shot=<pasta> [--gbank_rank=<id>]: banco da guilda (abas, aviso de volta, aba Missões); sai
		_smoke_test = false
		_gbank_shot(DevArgs.value("--gbank_shot"))
	if DevArgs.flag("--bot_leader_shot"):    # --bot_leader_shot=<png> [--bot_leader_wait=<s>]: bot líder completa o grupo e fala o plano; foto do chat + janela P
		_smoke_test = false
		_bot_leader_shot(DevArgs.value("--bot_leader_shot"))
	if DevArgs.flag("--event_shot"):    # --event_shot=<png> [--event_point=N]: evento de estrada em andamento (RoadEventSystem) e sai
		_smoke_test = false
		_event_shot(DevArgs.value("--event_shot"))
	if DevArgs.flag("--siege_shot"):    # --siege_shot=<pasta> [--quests=...]: Cerco Vivo do Porto (cais, brechas, cenário, assédio, leva, Chamas) e sai
		_smoke_test = false
		_siege_shot(DevArgs.value("--siege_shot"))
	if DevArgs.flag("--raid_shot"):     # --raid_shot=<png>: investida élfica na Floresta (fotos _marcha e _portao) e sai
		_smoke_test = false
		_raid_shot(DevArgs.value("--raid_shot"))
	if DevArgs.flag("--siege_perf"):    # --siege_perf=<png>: último front do Bastião (Covil e Ossos retomados) no portão sul; FPS e sim
		_smoke_test = false
		_siege_perf(DevArgs.value("--siege_perf"))
	if DevArgs.flag("--sig_film"):      # --sig_film=<png>: cada build da classe segurando o ataque num boneco, assinatura forçada (uma linha por build)
		_smoke_test = false
		_sig_film(DevArgs.value("--sig_film"))
	if DevArgs.flag("--npc_shot"):      # --npc_shot=<png> --npc=<id> [--level=N] [--gold=N]: diálogo do NPC aberto
		_smoke_test = false
		_npc_shot(DevArgs.value("--npc_shot"), DevArgs.value("--npc", "elder"))
	if DevArgs.flag("--repeat_shot"):   # --repeat_shot=<png>: quest repetível no diálogo do quadro (_dialogo), no rastreador e na janela L (_janela)
		_smoke_test = false
		_repeat_shot(DevArgs.value("--repeat_shot"))
	if DevArgs.flag("--elf_shot"):      # --elf_shot=<png>: leva élfica parada ao lado do jogador (batedor, batedor com arco, mago, lince, grifo, espírito)
		_smoke_test = false
		_elf_shot(DevArgs.value("--elf_shot"))
	if DevArgs.flag("--aura_shot"):     # --aura_shot=<png>: bando da Horda com Agitador ao lado do jogador (anel do raio da aura no chão, buffados marcados)
		_smoke_test = false
		_aura_shot(DevArgs.value("--aura_shot"))
	if DevArgs.flag("--reflection_shot"):   # --reflection_shot=<pasta>: Reflexo Vaidoso no tom de quem olha (2 classes + sem alvo)
		_smoke_test = false
		Callable(preload("res://game/dev/reflection_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--reflection_shot"))
	if DevArgs.flag("--creep_shot"):    # --creep_shot=<pasta> [--creep_map=<id>,...]: biomassa do Ato IV (cheia, contraste, recuando, limpa, crescendo)
		_smoke_test = false
		Callable(preload("res://game/dev/creep_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--creep_shot"))
	if DevArgs.flag("--polish_shot"):   # --polish_shot=<pasta> [--polish_map=<id>]: fio do elo, ferino e aviso do chão vivo nas veias (Ato IV)
		_smoke_test = false
		Callable(preload("res://game/dev/polish_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--polish_shot"))
	if DevArgs.flag("--r3_shot"):       # --r3_shot=<pasta>: R3 O Trono Rubro (M6): pratos, faixas dos pontos, Desafio, transição do Arauto
		_smoke_test = false
		Callable(preload("res://game/dev/r3_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--r3_shot"))
	if DevArgs.flag("--r2_shot"):       # --r2_shot=<pasta>: R2 Coração da Colmeia (M6): placas de âmbar, transição da Crisálida
		_smoke_test = false
		Callable(preload("res://game/dev/r2_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--r2_shot"))
	if DevArgs.flag("--r1_shot"):       # --r1_shot=<pasta>: R1 Coração da Fenda (M5): fio do Laço, ilhas de espelho, transição da Vessaline
		_smoke_test = false
		Callable(preload("res://game/dev/r1_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--r1_shot"))
	if DevArgs.flag("--dash_shot"):     # --dash_shot=<pasta> [--dash_talent=<id>]: gomos do dash nos pés + vaga Shift (DashGauge)
		_smoke_test = false
		Callable(preload("res://game/dev/dash_shot.gd"), "run").call_deferred(self, main, DevArgs.value("--dash_shot"))
	if DevArgs.flag("--quest_shot"):    # --quest_shot=<png>: seta amarela do minimapa (objetivo neste mapa / noutro mapa) e sai
		_smoke_test = false
		_quest_shot(DevArgs.value("--quest_shot"))
	if DevArgs.flag("--morph_film"):    # --morph_film=<png> [--morph=phantom|demon|wolf|bear]: quadros da transformação de perto
		_smoke_test = false
		_morph_film(DevArgs.value("--morph_film"), DevArgs.value("--morph", "phantom"))
	if DevArgs.flag("--buff_shot"):     # --buff_shot=<pasta> [--only=<id>,...] [--close]: cada buff num boneco (ao lado de um sem buff), câmera do jogo
		_smoke_test = false
		_buff_shot(DevArgs.value("--buff_shot"), DevArgs.value("--only"))
	if DevArgs.flag("--spot_shot"):     # --spot_shot=<png> --spot=<mapa>:<x>,<z> [--dist=14] [--wait=3] [--hide] [--form=<forma>] [--tribute=<n>]: foto de um ponto do mapa (adereços, vida)
		_smoke_test = false
		_spot_shot.call_deferred(DevArgs.value("--spot_shot"))
	if DevArgs.flag("--sig_shot"):      # --sig_shot=<pasta> [--boss=<id>,...]: aviso de cada assinatura de chefe (GDD act2-boss-signatures)
		_smoke_test = false
		_sig_shot.call_deferred(DevArgs.value("--sig_shot"))
	if DevArgs.flag("--lock_shot"):     # --lock_shot=<pasta> [--boss=<id>]: Tab trava no chefe, D gira em volta e W chega perto (fotos + raio no log)
		_smoke_test = false
		_lock_shot.call_deferred(DevArgs.value("--lock_shot"))
	if DevArgs.flag("--game_end_shot"):  # --game_end_shot=<png>: tela "Fim do Jogo" (Ato V §8.5): <png> = epílogo, <png>_creditos = créditos rolando
		_smoke_test = false
		_game_end_shot.call_deferred(DevArgs.value("--game_end_shot"))
	if DevArgs.flag("--boss_bar_shot"):  # --boss_bar_shot=<pasta> [--boss=<id>]: barra do chefe no topo do HUD (C4 2026-11-23)
		_smoke_test = false
		_boss_bar_shot.call_deferred(DevArgs.value("--boss_bar_shot"))
	if DevArgs.flag("--env_film"):      # --env_film=<pasta> [--env_map=<id>] [--env_fire=N | --env_at=x,z]: vento e fogueira (quadros a cada 0,12 s perto da N-ésima fogueira)
		_smoke_test = false
		_env_film.call_deferred(DevArgs.value("--env_film"))
	if DevArgs.flag("--react_film"):    # --react_film=<pasta> [--boss=<id>] [--mob=<id>] [--part=flinch,poise,cc]: retorno no corpo (C3 2026-11-23)
		_smoke_test = false
		_react_film.call_deferred(DevArgs.value("--react_film"))
	if DevArgs.flag("--shift_shot"):    # --shift_shot=<pasta> [--form=bear|wolf|hawk]: xamã metamorfo no Bosque (antes, conjura, forma, furtivo/distância, volta)
		_smoke_test = false
		_shift_shot.call_deferred(DevArgs.value("--shift_shot"), DevArgs.value("--form"))
	if DevArgs.flag("--grove_boss_shot"):    # --grove_boss_shot=<pasta>: Arquidruida com 2 aliados: Enlaçar (roxo) e as fases 75/50/25% (lobos, ursos, árvores)
		_smoke_test = false
		_grove_boss_shot.call_deferred(DevArgs.value("--grove_boss_shot"))
	if DevArgs.flag("--carry_shot"):    # --carry_shot=<png>: um morador com cada carga (caixa, saco, estaca, pedra), de 3/4 (_jogo) e de lado (_lado)
		_smoke_test = false
		_carry_shot.call_deferred(DevArgs.value("--carry_shot"))
	if DevArgs.flag("--ride_shot"):     # --ride_shot=<pasta>: Paladino ascendido a cavalo: básico, Carga, Pisotear e Modo Arcano (asas)
		_smoke_test = false
		_ride_shot(DevArgs.value("--ride_shot"))
	if DevArgs.flag("--choir_shot"):    # --choir_shot=<png>: Bispo ascendido: Barreira Sagrada + Anjo Guardião (_cupula) e a bênção (_bencao)
		_smoke_test = false
		_choir_shot.call_deferred(DevArgs.value("--choir_shot"))
	if DevArgs.flag("--asc_shot"):      # --asc_shot=<png>: Ranger ascendido: torreta (_torreta) e Salto Dracônico (_salto, _queda); Assassino: clone (_clone, _golpe) e Execução (_execucao)
		_smoke_test = false
		_asc_shot.call_deferred(DevArgs.value("--asc_shot"))
	if DevArgs.flag("--lord_shot"):     # --lord_shot=<png>: Necromante ascendido: Pacto + Miasma (_miasma), Marca da Cova (_cova), Forma de Lich (_lich)
		_smoke_test = false
		_lord_shot.call_deferred(DevArgs.value("--lord_shot"))
	if DevArgs.flag("--falcon_shot"):   # --falcon_shot=<png>: Caçador ascendido: falcão planando (_falcao), mergulho (_mergulho) e Revoada (_revoada)
		_smoke_test = false
		_falcon_shot.call_deferred(DevArgs.value("--falcon_shot"))
	if DevArgs.flag("--buff_cast"):     # --buff_cast=<skill_id> [--buff_hold]: o jogador lança o buff no início (com --buff_hold dura até o --screenshot)
		_cast_buff_at_start.call_deferred(DevArgs.value("--buff_cast"))

## Tempo acelerado das revisões (creep_shot): o Engine.time_scale só muda aqui no DevRunner (check do hit-stop local).
func set_time_scale(x: float) -> void:
	Engine.time_scale = x

## Chamado pelo _process do Main com o jogo rodando.
func tick(delta: float) -> void:
	if _playtest_dir != "":
		if _playtest == null and Sim.player != null:
			_smoke_test = false
			Engine.time_scale = float(DevArgs.value("--speed", "1"))
			_playtest = Playtest.new()
			_playtest.setup(main, _playtest_dir, float(DevArgs.value("--playtest_time", "600")))
		if _playtest and not _playtest.tick(delta):
			get_tree().quit()
		return
	if _soak_left > 0.0:
		_soak(delta)
	if _boot_left > 0.0:
		_boot_trace(delta)
		return
	if _water_dir != "":
		_water_tour(delta)
	elif _tour_dir != "":
		_tour(delta)
	elif _smoke_test:
		_smoke(delta)

const SIG_SHOTS := [0.15, 0.35, 0.55, 0.8, 1.05, 1.35, 1.7, 2.1]

func _sig_film(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	main.controller.set_physics_process(false)
	Sim._change_map(p, "field_forest", Vector3(-90, 0, 9))
	main.camera.distance = 9.0
	await get_tree().create_timer(1.5).timeout
	Sim.signature_force = true
	var rows: Array = []
	for b in p.class_def.builds:
		p.build_id = b["id"]
		Sim._gear_bot(p)
		Sim._skill_bot(p)
		p.recompute_stats()
		var mob: SimEntity = Sim.spawn_monster(GameData.monsters["spider"], "field_forest", p.position + Vector3(2.2, 0, -1.2))
		mob.brain = null
		mob.stats.max_hp = 1.0e7
		mob.hp = 1.0e7
		await get_tree().create_timer(0.6).timeout
		p.sig_ready_at = 0.0
		var frames: Array = []
		var t0 := Time.get_ticks_msec()
		for at in SIG_SHOTS:
			while (Time.get_ticks_msec() - t0) / 1000.0 < float(at):
				var c := InputCommand.new()
				c.aim = mob.position
				c.attack = true
				Sim.set_player_command(c)
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			frames.append(get_viewport().get_texture().get_image())
		rows.append(frames)
		Sim.set_player_command(InputCommand.new())
		Sim.despawn(mob)
		await get_tree().create_timer(0.8).timeout
	Sim.signature_force = false
	var full: Image = rows[0][0]
	var ch := int(full.get_height() * 0.5)
	var cw := int(ch * 0.9)
	var cx := (full.get_width() - cw) / 2 + int(cw * 0.12)
	var cy := (full.get_height() - ch) / 2 - int(ch * 0.08)
	var sheet := Image.create(cw * SIG_SHOTS.size(), ch * rows.size(), false, full.get_format())
	for r in range(rows.size()):
		for i in range(SIG_SHOTS.size()):
			sheet.blit_rect(rows[r][i], Rect2i(cx, cy, cw, ch), Vector2i(i * cw, r * ch))
	sheet.resize(sheet.get_width() / 2, sheet.get_height() / 2)
	sheet.save_png(path)
	print("SIG_FILM %s builds=%d" % [path, rows.size()])
	get_tree().quit()

func _npc_shot(path: String, npc_id: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	if DevArgs.flag("--level"):
		p.level = int(DevArgs.value("--level"))
	p.gold = int(DevArgs.value("--gold", str(p.gold)))
	for e in Sim.map_entities(p.map_id):
		if e.kind == SimEntity.Kind.NPC and e.npc_data.get("id", "") == npc_id:
			p.position = e.position + Vector3(0, 0, 1.6)
	await get_tree().create_timer(1.2).timeout
	Events.dialog_requested.emit(npc_id)
	await get_tree().create_timer(0.8).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("NPC_SHOT " + path)
	get_tree().quit()

func _repeat_shot(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	p.level = 12
	QuestSystem.accept(p, GameData.quests["h_slime"])
	p.quests_completed.append("b_wolves")
	p.quests_completed.append("q01_welcome")
	for e in Sim.map_entities(p.map_id):
		if e.kind == SimEntity.Kind.NPC and e.npc_data.get("id", "") == "board":
			p.position = e.position + Vector3(0, 0, 2)
	await get_tree().create_timer(1.2).timeout
	Events.dialog_requested.emit("board")
	await get_tree().create_timer(0.8).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path.replace(".png", "_dialogo.png"))
	main.hud.npc_ui.close()
	main.hud.windows_script.toggle("quests")
	await get_tree().create_timer(0.8).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path.replace(".png", "_janela.png"))
	print("REPEAT_SHOT " + path)
	get_tree().quit()

func _elf_shot(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	Sim._change_map(p, "field_forest", Vector3(-5, 0, 40))
	await get_tree().create_timer(1.0).timeout
	var ids := ["elf_raider", "elf_raider", "elf_raider_mage", "elf_raider_archer", "elf_lynx", "griffin_raider", "elf_wisp"]
	for i in ids.size():
		var mdef: MonsterDef = RaidSystem.scaled_def(Sim, GameData.monsters[ids[i]], 0)
		var e := Sim.spawn_monster(mdef, "field_forest", p.position + Vector3(-6.0 + i * 2.0, 0, -3.5))
		e.brain = null
		e.facing = 0.0
		if i == 1:
			e.stance = "bow"                       # o segundo batedor já trocou para o arco
	main.camera.distance = 13.0
	await get_tree().create_timer(2.0).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("ELF_SHOT " + path)
	get_tree().quit()

## Bando com Agitador parado (e o Agitador-Mor mais longe): anel do raio no chão, quem está dentro com a marca do buff
## e um de fora sem ela. Fotos <png> (Agitador) e <png>_boss.png (Agitador-Mor).
func _aura_shot(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	Sim._change_map(p, "field_coast", Vector3(4, 0, 6))
	await get_tree().create_timer(1.0).timeout
	for e in Sim.map_entities("field_coast").duplicate():
		if e.kind == SimEntity.Kind.MONSTER:
			Sim.despawn(e)
	Sim.maps["field_coast"]["spawners"].clear()
	var shots := [["goblin_agitator", Vector3(0, 0, -7), path], ["boss_agitator_lord", Vector3(60, 0, -9), path.replace(".png", "_boss.png")]]
	for sh in shots:
		var c: Vector3 = p.position + sh[1]
		var reach := FxManager.mob_aura_reach(GameData.monsters[sh[0]])
		var pack := [[sh[0], Vector3.ZERO], ["goblin_lancer", Vector3(-3, 0, 2)], ["goblin_lancer", Vector3(3.5, 0, 1.5)], ["orc_recruit", Vector3(0, 0, 4)],
			["goblin_impaler", Vector3(-reach * 0.8, 0, -1)], ["goblin_lancer", Vector3(reach + 2.5, 0, 2)]]      # o último fica fora do raio
		for it in pack:
			var e := Sim.spawn_monster(GameData.monsters[it[0]], "field_coast", c + it[1])
			e.brain = null
			e.facing = 0.0
	main.camera.distance = main.camera.max_distance
	for sh in shots:
		p.position = p.position + Vector3(sh[1].x, 0, 0)
		await get_tree().create_timer(2.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(sh[2])
		print("AURA_SHOT " + str(sh[2]))
	get_tree().quit()

## Fotos da seta da quest: rastreia uma quest com alvo neste mapa (<png>_aqui.png) e outra noutro mapa
## (<png>_portal.png, aponta para o portal), recortadas no minimapa + rastreador.
func _quest_shot(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	var here := ""
	var away := ""
	for qid in GameData.quests:
		var obj: Dictionary = QuestSystem.objective(p, GameData.quests[qid])
		if obj.is_empty():
			continue
		if here == "" and obj["map"] == p.map_id and p.position.distance_to(obj["pos"]) > 60.0:
			here = qid
		elif away == "" and obj["map"] != p.map_id:
			away = qid
	for qid in [here, away]:
		if qid != "":
			p.quests_active[qid] = 0
	var hud = main.hud
	for pair in [[here, "_aqui"], [away, "_portal"]]:
		if pair[0] == "":
			continue
		hud.tracked_quest_id = pair[0]
		hud.refresh_quest_tracker()
		await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var w := img.get_width()
		img = img.get_region(Rect2i(w - 420, 0, 420, 520))
		img.save_png(path.replace(".png", pair[1] + ".png"))
		print("QUEST_SHOT %s %s guide=%s" % [pair[0], pair[1], QuestSystem.guide_point(p, GameData.quests[pair[0]])])
	get_tree().quit()

## Filme da transformação: câmera perto, liga a forma e fotografa os instantes (linha de cima), segura a forma
## (último quadro da linha) e desliga (linha de baixo). Uma folha só, recortada em volta do jogador.
const MORPH_SHOTS := [0.0, 0.06, 0.12, 0.18, 0.26, 0.36, 0.5, 1.2]

func _morph_film(path: String, form: String) -> void:
	main.camera.distance = 7.0
	Sim.player.brain = null
	await get_tree().create_timer(1.5).timeout
	var rows: Array = []
	for row in range(2):
		var frames: Array = []
		Sim._apply_effects(Sim.player, Sim.player, {"form": form}, 1.0)      # liga, depois desliga (alterna)
		var t0 := Time.get_ticks_msec()
		for at in MORPH_SHOTS:
			while (Time.get_ticks_msec() - t0) / 1000.0 < float(at):
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			frames.append(get_viewport().get_texture().get_image())
		rows.append(frames)
		await get_tree().create_timer(0.8).timeout
	var full: Image = rows[0][0]
	var ch := int(full.get_height() * 0.62)
	var cw := int(ch * 0.62)
	var cx := (full.get_width() - cw) / 2
	var cy := (full.get_height() - ch) / 2 - int(ch * 0.08)
	var sheet := Image.create(cw * MORPH_SHOTS.size(), ch * 2, false, full.get_format())
	for r in range(2):
		for i in range(MORPH_SHOTS.size()):
			var img: Image = rows[r][i]
			sheet.blit_rect(img, Rect2i(cx, cy, cw, ch), Vector2i(i * cw, r * ch))
	sheet.save_png(path)
	print("MORPH_FILM ok %s" % path)
	get_tree().quit()

## Buff no boneco (BuffAura): para cada buff de BuffLooks (ou --only), dois bonecos da classe dona lado a lado —
## à esquerda sem nada, à direita com o buff — fotografados pela câmera do jogo no estouro (_pop) e parado.
## Saída: <pasta>/<id>.png, <pasta>/<id>_pop.png e <pasta>/folha.png (todas as fotos paradas, 6 por linha, ordem do log).
const BUFF_SHOT_EXTRA := ["shield@necromancer", "shield@elementalist", "bastion_aura@ally", "blessing@ally",
	"dbf_slow", "dbf_root", "dbf_stun", "dbf_burn", "dbf_poison", "dbf_curse"]
const BUFF_SHOT_CLASS := {"legend_frenzy": "berserker", "bastion": "paladin", "juramento": "paladin", "wild_run": "druid", "shield": "paladin",
	"elixir": "berserker", "stoneskin": "paladin", "apex_tempest": "berserker", "apex_cadence": "assassin",
	"fus_aurora": "bishop"}

func _buff_shot(dir: String, only: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	Sim._change_map(p, "city_aldara", Vector3(DevArgs.value("--buff_at", "4,0,34").split(",")[0].to_float(), 0, DevArgs.value("--buff_at", "4,0,34").split(",")[2].to_float()))
	main.camera.distance = 9.0 if DevArgs.has("--close") else 24.0
	await get_tree().create_timer(1.2).timeout
	if main.views.has(p.id):            # o jogador fica no meio (a câmera o segue), invisível
		var pv: EntityView = main.views[p.id]
		pv.model_root.visible = false
		pv.hide_name_dev()
		if pv.hp_bar:
			pv.hp_bar.visible = false
	var ids: Array = []
	for id in BuffLooks.LOOKS:
		if BuffLooks.LOOKS[id][0] != "form":
			ids.append(id)
	ids += BUFF_SHOT_EXTRA
	if only != "":
		ids = Array(only.split(","))
	var shots: Array = []
	for id in ids:
		var parts: PackedStringArray = str(id).split("@")
		var bid: String = parts[0]
		var extra: String = parts[1] if parts.size() > 1 else ""
		var cls_id := _buff_class(bid, extra)
		var cls: ClassDef = GameData.classes.get(cls_id, p.class_def)
		var cam_pos: Vector3 = main.camera.cam.global_position
		var pair: Array = []
		for k in 2:
			var b := Sim.spawn_bot(cls, "B%d" % k, p.map_id, p.position + Vector3(-0.9 + 1.8 * k, 0, 0), 30)
			b.brain = null
			b.ct = {}
			b.buffs.clear()
			b.recompute_stats()
			b.face_towards(Vector3(cam_pos.x, 0, cam_pos.z))
			pair.append(b)
		await get_tree().create_timer(0.8).timeout
		for v in main.views.values():        # só o par aparece (bots, guardas e o jogador somem da foto)
			var ev: EntityView = v
			if not pair.has(ev.entity):
				ev.model_root.visible = false
				ev.hide_name_dev()
				if ev.hp_bar:
					ev.hp_bar.visible = false
		var t: SimEntity = pair[1]
		_put_buff_demo(t, bid, extra, pair[0])
		for b in t.buffs:
			if float(b.get("remaining", 0.0)) != INF:
				b["remaining"] = 999.0
		await get_tree().create_timer(0.12).timeout
		await RenderingServer.frame_post_draw
		var pop := _buff_crop(p.position)
		await get_tree().create_timer(1.3).timeout
		await RenderingServer.frame_post_draw
		var still := _buff_crop(p.position)
		var fname := str(id).replace("@", "_")
		pop.save_png(dir.path_join(fname + "_pop.png"))
		still.save_png(dir.path_join(fname + ".png"))
		shots.append(still)
		print("BUFF_SHOT %d %s (%s) -> %s" % [shots.size(), id, cls_id, dir.path_join(fname + ".png")])
		for b in pair:
			Sim.despawn(b)
		await get_tree().create_timer(0.2).timeout
	if shots.size() > 1:
		var w: int = shots[0].get_width()
		var h: int = shots[0].get_height()
		var cols := mini(6, shots.size())
		var rows := (shots.size() + cols - 1) / cols
		var sheet := Image.create(w * cols, h * rows, false, shots[0].get_format())
		for i in shots.size():
			sheet.blit_rect(shots[i], Rect2i(0, 0, w, h), Vector2i((i % cols) * w, (i / cols) * h))
		sheet.save_png(dir.path_join("folha.png"))
	print("BUFF_SHOT_END %d" % shots.size())
	get_tree().quit()

func _buff_class(bid: String, extra: String) -> String:
	if extra != "" and extra != "ally":
		return extra
	if BUFF_SHOT_CLASS.has(bid):
		return BUFF_SHOT_CLASS[bid]
	for sid in GameData.skills:
		var s: SkillDef = GameData.skills[sid]
		if s.effects.get("buff") is Dictionary and s.effects["buff"].get("id", "") == bid and s.class_id != "":
			return s.class_id
	return Sim.player.class_def.id

## Põe o buff (ou debuff de amostra, "dbf_*") como a sim poria: pela skill que o dá, pelo item, ou o dicionário do sistema.
func _put_buff_demo(t: SimEntity, bid: String, extra: String, other: SimEntity) -> void:
	match bid:
		"dbf_slow":
			t.debuffs.append({"kind": "slow", "remaining": 999.0, "pct": 30.0})
			return
		"dbf_root":
			t.debuffs.append({"kind": "root", "remaining": 999.0})
			return
		"dbf_stun":
			t.set_state(SimEntity.State.STUNNED, 999.0)
			return
		"dbf_burn":
			t.debuffs.append({"kind": "dot", "remaining": 999.0, "dps": 0.0, "fire": true, "src": -1})
			return
		"dbf_poison":
			t.debuffs.append({"kind": "dot", "remaining": 999.0, "dps": 0.0, "src": -1})
			return
		"dbf_curse":
			t.debuffs.append({"kind": "curse", "remaining": 999.0, "taken_pct": 0.0, "weaken_pct": 0.0})
			return
		"shield":
			Sim._apply_effects(t, t, {"shield": {"amount_pct_hp": 25, "duration": 6}}, 1.0)
			return
		"legend_frenzy":
			t.put_buff({"id": "legend_frenzy", "remaining": 999.0, "stacks": 3, "aspd_pct": 15.0})
			return
		"bastion":
			t.put_buff({"id": "bastion", "remaining": 999.0, "def_pct": 10})
			return
		"juramento":
			t.put_buff({"id": "juramento", "remaining": 999.0, "stacks": 3})
			return
	for iid in GameData.items:
		var it: ItemDef = GameData.items[iid]
		if it.consume.get("buff") is Dictionary and it.consume["buff"].get("id", "") == bid:
			Sim._apply_effects(t, t, {"buff": it.consume["buff"]}, 1.0)
			return
	for tid in GameData.talents:
		var td: TalentDef = GameData.talents[tid]
		if td.mods.get("buff") is Dictionary and td.mods["buff"].get("id", "") == bid:
			Sim._apply_effects(t, t, {"buff": td.mods["buff"]}, 1.0)
			return
	for sid in GameData.skills:
		var s: SkillDef = GameData.skills[sid]
		if s.effects.get("buff") is Dictionary and s.effects["buff"].get("id", "") == bid:
			if extra == "ally":            # aura/bênção recebida de um aliado: a versão fraca (só a borda)
				var nb: Dictionary = s.effects["buff"].duplicate()
				nb.erase("toggle")
				nb["aura_from"] = other.id
				nb["remaining"] = 999.0
				t.put_buff(nb)
				t.recompute_stats()
				return
			var fx := {"buff": s.effects["buff"]}
			if s.effects.has("shield"):
				fx["shield"] = s.effects["shield"]
			Sim._apply_effects(t, t, fx, 1.0)
			return
	if BuffLooks.SYSTEM_BUFFS.has(bid):      # buff que a sim põe no código (Fusões etc.): o id basta para o visual
		t.put_buff({"id": bid, "remaining": 999.0, "stacks": 3})
		return
	push_warning("buff_shot: sem fonte para " + bid)

## Recorte da tela em volta dos dois bonecos (o par fica no centro da câmera, que segue o jogador escondido).
func _buff_crop(at: Vector3) -> Image:
	var img := get_viewport().get_texture().get_image()
	var c: Vector2 = main.camera.cam.unproject_position(at + Vector3(0, 0.9, 0))
	var vs := get_viewport().get_visible_rect().size
	var sx := img.get_width() / vs.x
	var ch := int(img.get_height() * (0.62 if DevArgs.has("--close") else 0.3))
	var cw := int(ch * 1.25)
	var r := Rect2i(int(c.x * sx) - cw / 2, int(c.y * sx) - ch / 2, cw, ch)
	r = r.intersection(Rect2i(0, 0, img.get_width(), img.get_height()))
	return img.get_region(r)

## --ascend: o jogador ascendido (nível >= ASC_LEVEL, missão hx_asc_<classe>), com a teia comum e a de ascensão gastas como
## um bot da build e a barra de 10 montada (7-0 = ascensão). Revisar a barra e a aba Ascensão da janela K.
func _ascend_player() -> void:
	var ap: SimEntity = Sim.player
	ap.level = maxi(ap.level, Balance.ASC_LEVEL)
	if ap.build_id == "" and not ap.class_def.builds.is_empty():
		ap.build_id = ap.class_def.builds[int(DevArgs.value("--build_i", "0"))]["id"]
	if not ap.quests_completed.has("hx_asc_" + ap.class_def.id):
		ap.quests_completed.append("hx_asc_" + ap.class_def.id)
	if not DevArgs.flag("--level"):
		ProgressionSystem.bot_spend(Sim, ap, true)
	ProgressionSystem.bot_spend_asc(Sim, ap)
	Sim._slot_bot(ap)
	ap.recompute_stats()
	ap.heal_full()
	Events.equipment_changed.emit(ap.id)
	ModelCache.warm(Sim.map_entities(ap.map_id))      # ascendeu fora da missão: pede os corpos de elemental como o main faz

## --spot_shot=<png>: leva o jogador (parado) a um ponto de um mapa e fotografa com a câmera do jogo. Revisar adereços de
## zona, NPCs que carregam carga, rebanho; --form=<forma> põe o jogador na forma (ex.: lich) antes da foto.
## Com --autostart: --level=N (teia gasta como bot da build, igual ao --tour) e --mount (fica montado: o jogador
## não leva golpe direto durante a espera, senão cai do cavalo). --spot ausente ou mapa inválido = erro e sai
## (antes caía calado em Aldara, nível 1).
## --charge_demo (com --bag_shot e --level): barra com as skills da build e as de cargas em estados diferentes
## (cheia, 1, 2 e 3 gastas), para a foto do número de cargas e do leque da próxima carga.
func _charge_demo(p: SimEntity) -> void:
	Sim._slot_bot(p)
	var k := 0
	for s: SkillDef in p.skills:
		if s == null or ChargeSystem.max_of(p, s.id) <= 1:
			continue
		var used := k % (Balance.SKILL_CHARGE_MAX + 1)
		k += 1
		if used == 0:
			continue
		var full := s.cooldown * Balance.SKILL_CHARGE_RECHARGE_MULT
		p.charges[s.id] = [used, full * 0.6, full]
		if used >= Balance.SKILL_CHARGE_MAX:
			p.cooldowns[s.id] = full * 0.6
	print("CHARGE_DEMO %s" % str(p.charges.keys()))

func _spot_shot(path: String) -> void:
	var spot := DevArgs.value("--spot")
	var xz := spot.get_slice(":", 1).split(",")
	var map_id := spot.get_slice(":", 0)
	if not GameData.maps.has(map_id) or xz.size() < 2:
		push_error("SPOT_SHOT: use --spot=<mapa>:<x>,<z> (veio '%s')" % spot)
		get_tree().quit(1)
		return
	var at := Vector3(float(xz[0]), 0, float(xz[1]))
	Sim.sync()                                  # o tick pode estar rodando na thread (SimSync)
	var p: SimEntity = Sim.player
	p.brain = null
	var form := DevArgs.value("--form")
	if DevArgs.flag("--level"):
		p.level = int(DevArgs.value("--level"))
		if p.build_id == "" and form != "":
			p.build_id = _build_for_form(p, form)       # --form=wolf: teia gasta como a build do Lobo, não a 1ª
		if p.build_id == "" and not p.class_def.builds.is_empty():
			p.build_id = p.class_def.builds[0]["id"]
		ProgressionSystem.bot_spend(Sim, p, true)
		p.recompute_stats()
		Events.equipment_changed.emit(p.id)
	Sim._change_map(p, map_id, at)
	if DevArgs.has("--mount") and not GameData.maps[map_id].no_mount():     # o after_start só liga a flag; o boneco precisa do aviso
		p.mounted = true
		Events.post(&"mount_changed", p.id, true)
	p.iframe_left = 2.0                         # cobre a chegada (1 s) até o laço da espera
	main.camera.distance = float(DevArgs.value("--dist", "14"))
	if form != "":
		_arm_for_form(p, form)      # a forma exige arma (FORM_REQUIRES): sem ela o recompute_stats volta à forma humana
		if p.form != form:          # liga/desliga: não desligar a que o --gear já ligou
			Sim._apply_effects(p, p, {"form": form}, 1.0)
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	p.position = at
	p.stats.max_hp = 1.0e9
	p.hp = 1.0e9
	if DevArgs.flag("--tribute"):               # --tribute=<0..99>: medidor do Tributo do mapa (arte do medidor, Ato V WP12)
		TributeSystem.set_level(Sim, map_id, float(DevArgs.value("--tribute")))
	if DevArgs.has("--hide") and main.views.has(p.id):
		main.views[p.id].visible = false
	var wait_end := Time.get_ticks_msec() + int(float(DevArgs.value("--wait", "3")) * 1000.0)
	while Time.get_ticks_msec() < wait_end:     # turista: golpe direto passa (não cai do cavalo, foto sem tela de morte)
		Sim.sync()
		p.iframe_left = 1.0
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("SPOT_SHOT %s %s draws=%d" % [spot, path, int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))])
	get_tree().quit()

## Build da classe cuja arma serve à forma (lobo -> Fera, urso -> Guardião); "" se nenhuma.
func _build_for_form(p: SimEntity, form: String) -> String:
	var req: String = str(Balance.FORM_REQUIRES.get(form, ""))
	var t := req.substr(5) if req.begins_with("dual_") else req
	for b in p.class_def.builds:
		if (b["main"] as Array).has(t):
			return str(b["id"])
	return ""

## Veste a arma (e a 2ª, se dupla) que a forma exige: da bolsa se tiver, senão a comum de menor nível do tipo.
func _arm_for_form(p: SimEntity, form: String) -> void:
	var req: String = str(Balance.FORM_REQUIRES.get(form, ""))
	if req == "" or p.stats.meets([req]):
		return
	var dual := req.begins_with("dual_")
	var t := req.substr(5) if dual else req
	for to_off in ([false, true] if dual else [false]):
		var pick := ""
		for iid in p.inventory:
			var it: ItemDef = GameData.items.get(iid)
			if it and it.weapon_type == t and int(p.inventory[iid]) > 0:
				pick = iid
				break
		if pick == "":
			var best_lv := 1 << 30
			for iid in GameData.items:
				var it: ItemDef = GameData.items[iid]
				if it.weapon_type == t and it.slot == ItemDef.Slot.WEAPON and not it.is_legendary() and it.set_id == "" and it.level_req < best_lv:
					best_lv = it.level_req
					pick = iid
			if pick == "":
				return
			p.add_item(pick)
		Sim.equip(p, pick, to_off)
	p.recompute_stats()
	Events.equipment_changed.emit(p.id)

## --carry_shot=<png>: moradores parados com cada carga de CarryPose lado a lado (altura da carga no ombro/braços).
## Duas fotos: câmera do jogo de perto (_jogo) e quase de lado (_lado).
func _carry_shot(path: String) -> void:
	var p: SimEntity = Sim.player
	p.brain = null
	var at := Vector3(-14, 0, 40)
	Sim._change_map(p, "city_aldara", at)
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	var kinds := ["carry_crate", "carry_sack", "carry_log", "carry_rock"]
	if DevArgs.flag("--carry"):         # --carry=cart_draft: só essa carga (carroça de tiro com o cavalo), com mais distância
		kinds = [DevArgs.value("--carry")]
	for i in kinds.size():
		var n := {"id": "carry_demo_%d" % i, "name": kinds[i], "pos": at + Vector3(-2.7 + i * 1.8, 0, -2.0), "role": "villager",
			"color": Color(0.6, 0.5, 0.4), "dialog": [], "facing": 20.0, "carry": kinds[i], "look_seed": 900 + i * 7}
		if DevArgs.flag("--carry"):     # uma carga só: no centro da foto, de lado (--facing=<graus>)
			n["pos"] = at
			n["facing"] = float(DevArgs.value("--facing", "110"))
		Sim._spawn_npc(n, p.map_id)
	await get_tree().create_timer(1.5).timeout
	Sim.sync()
	if main.views.has(p.id):
		main.views[p.id].model_root.visible = false
		main.views[p.id].hide_name_dev()
	main.camera.distance = 11.0 if DevArgs.flag("--carry") else 7.0
	for shot in [["_jogo", 52.0], ["_lado", 12.0]]:
		main.camera.pitch_deg = float(shot[1])
		await get_tree().create_timer(0.6).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(path.replace(".png", str(shot[0]) + ".png"))
	print("CARRY_SHOT " + path)
	get_tree().quit()

## --ride_shot=<pasta>: Combate Montado (ascensão do Paladino). Um bot paladino ascendido a cavalo, de 3/4 para a câmera,
## golpeia um boneco: fotos no impacto do básico, da Carga Montada e do Pisotear, e do Modo Arcano (desce, rajada, asas).
## Por último a Muralha a Cavalo (escudo erguido; --shield_turn=<graus> gira o inimigo a partir da câmera) e sai.
func _ride_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	Sim._change_map(p, "city_aldara", Vector3(4, 0, 34))
	main.camera.distance = 11.0
	await get_tree().create_timer(1.2).timeout
	Sim.sync()
	if main.views.has(p.id):
		main.views[p.id].model_root.visible = false
		main.views[p.id].hide_name_dev()
	var r: SimEntity = Sim.spawn_bot(GameData.classes["paladin"], "Cavaleiro", p.map_id, p.position + Vector3(-1.5, 0, 0), 30)
	r.brain = null
	r.level = Balance.ASC_LEVEL
	r.quests_completed.append("hx_asc_paladin")
	if DevArgs.flag("--mount_kind"):      # --mount_kind=dire_wolf: o cavaleiro monta o lobo atroz
		r.quests_completed.append(str(Balance.MOUNT_KINDS.get(DevArgs.value("--mount_kind"), {}).get("quest", "")))
		Sim.set_mount_kind(r, DevArgs.value("--mount_kind"))
	if DevArgs.flag("--ride_build"):      # --ride_build=<build>: equipamento da build (cores do Estandarte/lança)
		r.build_id = DevArgs.value("--ride_build")
		Sim._gear_bot(r)
	var asc_nodes: Dictionary = ProgressionSystem.asc_tree_of(r).get("nodes", {})
	for want in DevArgs.value("--ride_nodes").split(",", false):     # --ride_nodes=cru_lance,tem_banner: nós da teia de ascensão (id, fim do id ou flag)
		for nid: String in asc_nodes:
			if nid == want or nid.ends_with(want) or str(asc_nodes[nid].get("flag", "")) == want:
				r.asc_tree[nid] = true
	for sid in ProgressionSystem.ascension_skills(r):
		r.learned[sid] = true
	r.ensure_slots()
	for i in 3:
		r.skills[Balance.SKILL_SLOTS + i] = GameData.skills[["pal_mounted_charge", "pal_trample", "pal_arcane_mode"][i]]     # barra 7-9
	r.recompute_stats()
	r.heal_full()
	r.mounted = true
	var ride_lift := float(DevArgs.value("--ride_lift", "0"))               # --ride_lift=<m>: sobe o centro do recorte (estandarte, lança em pé)
	var ride_turn := deg_to_rad(float(DevArgs.value("--ride_yaw", "0")))     # --ride_yaw=<graus>: gira o alvo em volta do cavaleiro (para onde ele olha)
	var dummy: SimEntity = Sim.spawn_monster(GameData.monsters["slime"], p.map_id, r.position + Vector3(2.4, 0, 0.6).rotated(Vector3.UP, ride_turn))
	dummy.brain = null
	dummy.stats.max_hp = 1.0e9
	dummy.hp = 1.0e9
	r.face_towards(dummy.position)
	if DevArgs.has("--ride_clean"):       # --ride_clean: sem nome/barra sobre o cavaleiro e o alvo (ver estandarte e lança)
		await get_tree().create_timer(0.3).timeout
		for ce: SimEntity in [r, dummy]:
			if main.views.has(ce.id):
				main.views[ce.id].hide_name_dev()
	var home: Vector3 = r.position
	await get_tree().create_timer(1.0).timeout
	var shots: Array = []
	var steps: Array = [["basico", -1], ["pisotear", 1], ["carga", 0], ["asas", 2]]
	if DevArgs.flag("--ride_steps"):      # --ride_steps=parado,pisotear,...: só estes passos ("parado" = na sela, sem golpe)
		steps = []
		for sn in DevArgs.value("--ride_steps").split(",", false):
			steps.append([sn, {"basico": -1, "pisotear": 1, "carga": 0, "asas": 2}.get(sn, -2)])
	for step in steps:
		Sim.sync()
		r.set_state(SimEntity.State.IDLE)
		r.current_skill = null
		r.cooldowns.clear()
		r.mp = r.stats.max_mp
		r.position = home
		dummy.position = home + (Vector3(7.0, 0, 0.6) if step[0] == "carga" else Vector3(2.4, 0, 0.6)).rotated(Vector3.UP, ride_turn)
		r.face_towards(dummy.position)
		var startup := 0.15
		if int(step[1]) < -1:
			startup = 0.5
		elif int(step[1]) < 0:
			var bs: SkillDef = MountedCombat.mounted_basic(Sim, r.basic_skill)
			Sim._start_skill(r, bs, -1, dummy.position)
			startup = bs.startup
		else:
			Sim.try_cast(r, Balance.SKILL_SLOTS + int(step[1]), dummy.position, Sim.maps[r.map_id])
			startup = r.current_skill.startup if r.current_skill else 0.15
		if step[0] == "carga":            # a Carga em 4 tempos (preparo, impacto, corrida, fim): montado_carga_0..3.png
			await get_tree().create_timer(startup * 0.5).timeout
			for ci in 4:
				await RenderingServer.frame_post_draw
				_buff_crop((main.views[r.id].global_position if main.views.has(r.id) else r.position) + Vector3(0, ride_lift, 0)).save_png(dir.path_join("montado_carga_%d.png" % ci))
				await get_tree().create_timer(startup * 0.5 if ci == 0 else 0.07).timeout
		elif step[0] == "pisotear":         # a montaria no alto (antes das patas baterem) e depois o impacto
			await get_tree().create_timer(startup * 0.5).timeout
			await RenderingServer.frame_post_draw
			_buff_crop(r.position + Vector3(0, ride_lift, 0)).save_png(dir.path_join("montado_pisotear_alto.png"))
			await get_tree().create_timer(startup * 0.4).timeout
		else:
			await get_tree().create_timer(maxf(0.05, startup * 0.9) if step[0] != "asas" else 0.9).timeout
		await RenderingServer.frame_post_draw
		var img := _buff_crop(r.position + Vector3(0, ride_lift, 0))
		img.save_png(dir.path_join("montado_%s.png" % step[0]))
		shots.append(img)
		print("RIDE_SHOT %s montado=%s asas=%s pos=%s img=%dx%d" % [step[0], str(r.mounted), str(Sim.arcane_on(r)), str(r.position), img.get_width(), img.get_height()])
		await get_tree().create_timer(0.6).timeout
		Sim.sync()
		if step[0] != "asas":
			r.mounted = true
	# Muralha a Cavalo (Guardião 45): escudo erguido na sela
	Sim.sync()
	MountedCombat.arcane_off(Sim, r, "")
	r.build_id = "guardiao"
	Sim._gear_bot(r)
	r.recompute_stats()
	r.set_state(SimEntity.State.IDLE)
	r.current_skill = null
	r.position = home
	r.mounted = true
	# o escudo encara o inimigo: com o inimigo de lado para a câmera ele aparece de perfil (fino). Inimigo a 3/4 entre
	# a câmera e o lado, para a face do escudo aparecer por cima do pescoço do cavalo.
	var to_cam: Vector3 = main.camera.cam.global_position - home
	to_cam.y = 0.0
	dummy.position = home + to_cam.normalized().rotated(Vector3.UP, deg_to_rad(float(DevArgs.value("--shield_turn", "-35")))) * 2.6
	r.face_towards(dummy.position)
	r.is_blocking = true
	r.set_state(SimEntity.State.BLOCKING)
	await get_tree().create_timer(0.8).timeout
	await RenderingServer.frame_post_draw
	var bimg := _buff_crop(r.position + Vector3(0, ride_lift, 0))
	bimg.save_png(dir.path_join("montado_escudo.png"))
	shots.append(bimg)
	print("RIDE_SHOT escudo montado=%s bloqueando=%s escudo=%s" % [str(r.mounted), str(r.is_blocking), str(r.stats.has_shield)])
	if shots.size() > 1:
		var w: int = shots[0].get_width()
		var h: int = shots[0].get_height()
		var sheet := Image.create(w * shots.size(), h, false, shots[0].get_format())
		for i in shots.size():
			sheet.blit_rect(shots[i], Rect2i(0, 0, mini(w, shots[i].get_width()), mini(h, shots[i].get_height())), Vector2i(i * w, 0))
		sheet.save_png(dir.path_join("montado_folha.png"))
	print("RIDE_SHOT_END %d" % shots.size())
	get_tree().quit()
## Ascensão do Bispo (Ato II, Coro Celeste): ascende o jogador com dois aliados de grupo e um boneco inimigo, chama o
## Anjo Guardião, ergue a Barreira Sagrada e fotografa; depois lança as bênçãos e fotografa. Sai no fim.
func _choir_shot(path: String) -> void:
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	var p := Sim.player
	p.level = maxi(p.level, Balance.RES_LEVEL)
	if not p.quests_completed.has("hx_asc_bishop"):
		p.quests_completed.append("hx_asc_bishop")
	var m: Dictionary = Sim.maps[p.map_id]
	var def: MapDef = m["def"]
	p.position = MapGeometry.random_walkable(Sim, def, def.town_center + Vector3(-9, 0, 9), 1.0)
	p.facing = PI * 0.75
	var fwd := p.forward()
	var side := Vector3(-fwd.z, 0, fwd.x)
	var mates: Array = []
	for row in [["paladin", "guardiao", fwd * 3.0 + side * 1.5], ["berserker", "carniceiro", fwd * 2.0 - side * 2.0]]:
		var b := Sim.spawn_bot(GameData.classes[row[0]], "Aliado", p.map_id, p.position + row[2], 35)
		b.brain = null
		b.hp = b.stats.max_hp * 0.45
		b.facing = p.facing
		Sim.party_invite(p, b)
		Sim.party_accept(b)
		mates.append(b)
	var d := Sim.spawn_monster(GameData.monsters["golem"], p.map_id, p.position + fwd * 9.0)
	d.brain = null
	d.stats.max_hp = 1.0e7
	d.hp = d.stats.max_hp
	p.ensure_slots()
	var ids := ["bis_choir_angel", "bis_choir_barrier", "bis_choir_wings", "bis_choir_aegis"]
	for i in ids.size():
		p.learned[ids[i]] = true              # (sem teia de ascensão comprada: só a foto)
		p.skills[Balance.SKILL_SLOTS + i] = GameData.skills[ids[i]]
	p.mp = p.stats.max_mp
	p.cooldowns.clear()
	await get_tree().create_timer(0.4).timeout
	Sim.sync()
	print("CHOIR_SHOT anjo cast=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS, p.position, m)))
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	print("CHOIR_SHOT barreira cast=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS + 1, p.position + fwd * 2.0, m)))
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	print("CHOIR_SHOT anjos=%d cupulas=%d" % [ChoirSystem.angels_of(Sim, p).size(), ChoirSystem.barriers(m).size()])
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_cupula.png")
	for i in [2, 3]:
		Sim.sync()
		p.mp = p.stats.max_mp
		print("CHOIR_SHOT bencao cast=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS + i, p.position, m)))
		await get_tree().create_timer(0.9).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_bencao.png")
	print("CHOIR_SHOT done")
	get_tree().quit()

## Ascensão do Ranger (Ato II): ascende o jogador, monta a torreta perto de dois bonecos e fotografa; depois troca para a
## lança, salta e fotografa no alto e no pouso. Sai no fim.
func _asc_shot(path: String) -> void:
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	var p := Sim.player
	if p.class_def.id == "assassin":
		_asc_shot_assassin(path)
		return
	p.level = maxi(p.level, Balance.ASC_LEVEL)
	if not p.quests_completed.has("hx_asc_ranger"):
		p.quests_completed.append("hx_asc_ranger")
	var m: Dictionary = Sim.maps[p.map_id]
	var def: MapDef = m["def"]
	p.position = MapGeometry.random_walkable(Sim, def, def.town_center + Vector3(-9, 0, 9), 1.0)     # praça aberta, longe de porta/portal
	p.facing = PI * 0.75
	var fwd := p.forward()
	var dummies: Array = []
	for off in [Vector3(-1.5, 0, 0), Vector3(1.5, 0, 0)]:
		var d := Sim.spawn_monster(GameData.monsters["golem"], p.map_id, p.position + fwd * 9.0 + off)
		d.brain = null
		d.stats.max_hp = 1.0e7
		d.hp = d.stats.max_hp
		dummies.append(d)
	var shots := {"rifle": ["ran_turret", fwd * 3.5 + Vector3(-2.0, 0, 0)], "spear": ["ran_dragon_jump", fwd * 7.5]}
	for w in ["rifle", "spear"]:
		Sim.sync()
		var it: ItemDef = GameData.items.get(w + "_t3", GameData.items.get(w + "_t0"))
		p.equipment[ItemDef.Slot.WEAPON] = it
		p.equipment.erase(ItemDef.Slot.OFFHAND)
		p.recompute_stats()
		p.hp = p.stats.max_hp
		p.mp = p.stats.max_mp
		Events.equipment_changed.emit(p.id)
		await get_tree().create_timer(0.5).timeout
		Sim.sync()
		var sid: String = shots[w][0]
		p.ensure_slots()
		p.learned[sid] = true                 # (sem teia de ascensão comprada: só a foto)
		p.skills[Balance.SKILL_SLOTS] = GameData.skills[sid]     # vaga 7: só skills de ascensão
		p.cooldowns.clear()
		var ok := Sim.try_cast(p, Balance.SKILL_SLOTS, p.position + shots[w][1], m)
		print("ASC_SHOT %s cast=%s" % [sid, str(ok)])
		if sid == "ran_turret":
			await get_tree().create_timer(2.2).timeout
			get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_torreta.png")
		else:
			var s: SkillDef = GameData.skills[sid]
			while p.sky_left <= 0.0 or p.state_time < s.startup + s.active * 0.3:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_salto.png")
			while p.sky_left > 0.0:
				await get_tree().process_frame
			await get_tree().create_timer(0.3).timeout      # o golpe sai da furtividade no início; o dano vem no ativo
			get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_queda.png")
	print("ASC_SHOT done")
	get_tree().quit()

## Ascensão do Necromante (Senhor dos Mortos): ascende o jogador (45), ergue cães, lança o Pacto e o Miasma em dois bonecos
## (_miasma), marca e derruba um bando de lobos (_cova) e entra na Forma de Lich (_lich).
func _lord_shot(path: String) -> void:
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	var p := Sim.player
	p.brain = null
	p.level = maxi(p.level, Balance.ASC_ACT2_MAX_LEVEL)
	if not p.quests_completed.has("hx_asc_necromancer"):
		p.quests_completed.append("hx_asc_necromancer")
	p.recompute_stats()
	p.heal_full()
	var m: Dictionary = Sim.maps[p.map_id]
	var def: MapDef = m["def"]
	p.position = MapGeometry.random_walkable(Sim, def, def.town_center + Vector3(-9, 0, 9), 1.0)
	p.facing = PI * 0.75
	var fwd := p.forward()
	var side := Vector3(fwd.z, 0, -fwd.x)
	for off in [-1.5, 1.5]:
		var d := Sim.spawn_monster(GameData.monsters["golem"], p.map_id, p.position + fwd * 6.0 + side * off)
		d.brain = null
		d.stats.max_hp = 1.0e7
		d.hp = d.stats.max_hp
	var base := path.trim_suffix(".png")
	var cast := func(sid: String, aim: Vector3) -> void:
		Sim.sync()
		p.learned[sid] = true                 # (sem teia comprada: só a foto)
		p.skill_aim = aim
		p.face_towards(aim)
		Sim._apply_skill(p, Sim.resolve_skill(p, GameData.skills[sid]), m)
	cast.call("nec_bone_hound", p.position + fwd)
	cast.call("nec_bone_hound", p.position + fwd)
	await get_tree().create_timer(0.8).timeout
	cast.call("nec_asc_pact", p.position + fwd)
	cast.call("nec_asc_miasma", p.position + fwd * 6.0)
	await get_tree().create_timer(1.6).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(base + "_miasma.png")
	print("LORD_SHOT miasma invocações=%d nuvem=%s" % [NecroAscension.minions_of(Sim, p).size(), str(not NecroAscension.miasma_of(Sim, p).is_empty())])
	Sim.sync()
	var wolves: Array = []
	for i in range(3):
		var w := Sim.spawn_monster(GameData.monsters["wolf"], p.map_id, p.position + side * 5.0 + fwd * (1.2 * i))
		w.brain = null
		wolves.append(w)
	await get_tree().create_timer(0.4).timeout
	cast.call("nec_asc_grave_mark", p.position + side * 5.0 + fwd * 1.2)
	await get_tree().create_timer(0.5).timeout
	Sim.sync()
	for w in wolves:
		Sim._deal_damage(p, w, int(w.stats.max_hp) + 10, false, false, "magical")
	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(base + "_cova.png")
	print("LORD_SHOT cova erguidos=%d" % NecroAscension.graves_of(Sim, p).size())
	Sim.sync()
	Sim._apply_effects(p, p, {"form": "lich"}, 1.0)
	cast.call("nec_bone_hound", p.position + fwd)
	await get_tree().create_timer(1.6).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(base + "_lich.png")
	print("LORD_SHOT lich forma=%s invocações=%d" % [p.form, NecroAscension.minions_of(Sim, p).size()])
## Ascensão do Assassino (Sombras Gêmeas): ascende o jogador, chama o clone ao lado de um boneco (_clone), golpeia com o
## clone repetindo (_golpe) e executa o boneco abaixo de 25% (_execucao). Sai no fim.
func _asc_shot_assassin(path: String) -> void:
	var p := Sim.player
	p.level = maxi(p.level, Balance.ASC_LEVEL)
	if not p.quests_completed.has("hx_asc_assassin"):
		p.quests_completed.append("hx_asc_assassin")
	var m: Dictionary = Sim.maps[p.map_id]
	var def: MapDef = m["def"]
	p.position = MapGeometry.random_walkable(Sim, def, def.town_center + Vector3(2, 0, 7), 0.5)      # praça aberta, à frente do chafariz
	p.facing = PI * 0.75
	var d := Sim.spawn_monster(GameData.monsters["golem"], p.map_id, p.position + p.forward() * 1.7)
	d.brain = null
	d.stats.max_hp = 1.0e6
	d.hp = d.stats.max_hp
	p.ensure_slots()
	var i := 0
	for sid in [Balance.SHADOW_SKILL, Balance.EXECUTION_SKILL]:
		p.learned[sid] = true                 # (sem teia de ascensão comprada: só a foto)
		p.skills[Balance.SKILL_SLOTS + i] = GameData.skills[sid]
		i += 1
	p.cooldowns.clear()
	p.mp = p.stats.max_mp
	print("ASC_SHOT %s cast=%s" % [Balance.SHADOW_SKILL, str(Sim.try_cast(p, Balance.SKILL_SLOTS, d.position, m))])
	await get_tree().create_timer(0.9).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_clone.png")
	Sim.sync()
	var c := ShadowSystem.clone_of(Sim, p)
	Sim._start_skill(p, p.basic_skill, -1, d.position)
	var guard := 0
	while c != null and guard < 240 and not (c.state == SimEntity.State.CASTING and c.skill_applied):
		guard += 1
		await get_tree().process_frame
	await get_tree().create_timer(0.05).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_golpe.png")
	await get_tree().create_timer(0.5).timeout
	Sim.sync()
	d.hp = d.stats.max_hp * 0.2
	p.mp = p.stats.max_mp
	print("ASC_SHOT %s cast=%s" % [Balance.EXECUTION_SKILL, str(Sim.try_cast(p, Balance.SKILL_SLOTS + 1, d.position, m))])
	await get_tree().create_timer(GameData.skills[Balance.EXECUTION_SKILL].startup + 0.12).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_execucao.png")
	print("ASC_SHOT done")
	get_tree().quit()

## Ascensão do Caçador (Falcoeiro): ascende o jogador com arco, chama o falcão e fotografa planando, no meio de um
## Mergulho e na Revoada (Olhos do Céu com o refino 45). Sai no fim.
func _falcon_shot(path: String) -> void:
	await get_tree().create_timer(1.0).timeout
	Sim.sync()
	var p := Sim.player
	p.level = Balance.ASC_ACT2_MAX_LEVEL
	if not p.quests_completed.has("hx_asc_ranger"):
		p.quests_completed.append("hx_asc_ranger")
	var m: Dictionary = Sim.maps[p.map_id]
	var def: MapDef = m["def"]
	p.position = MapGeometry.random_walkable(Sim, def, def.town_center + Vector3(-5, 0, 5), 1.0)
	p.facing = PI * 1.25
	var fwd := p.forward()
	p.equipment[ItemDef.Slot.WEAPON] = GameData.items.get("bow_dragon", GameData.items.get("bow_short"))
	p.equipment.erase(ItemDef.Slot.OFFHAND)
	p.recompute_stats()
	p.heal_full()
	Events.equipment_changed.emit(p.id)
	var dummies: Array = []
	for off in [Vector3(-2.5, 0, 0), Vector3(0, 0, 0), Vector3(2.5, 0, 0)]:
		var d := Sim.spawn_monster(GameData.monsters["golem"], p.map_id, p.position + fwd * 7.0 + off)
		d.brain = null
		d.stats.max_hp = 1.0e7
		d.hp = d.stats.max_hp
		d.aggro_target = p.id
		dummies.append(d)
	p.ensure_slots()
	var ids := ["ran_falcon", "ran_dive", "ran_sky_eyes"]
	for i in range(ids.size()):
		p.learned[ids[i]] = true              # (sem teia de ascensão comprada: só a foto)
		p.skills[Balance.SKILL_SLOTS + i] = GameData.skills[ids[i]]
	p.asc_tree["ranger_a_x_falcon_flock"] = true
	p.cooldowns.clear()
	await get_tree().create_timer(0.5).timeout
	Sim.sync()
	p.mp = p.stats.max_mp
	print("FALCON_SHOT chamado=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS, p.position, m)))
	await get_tree().create_timer(1.6).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_falcao.png")
	Sim.sync()
	p.falcon_cd = 99.0                        # só os mergulhos pedidos aparecem
	print("FALCON_SHOT mergulho=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS + 1, dummies[1].position, m)))
	var guard := 0
	while p.falcon_dive_pos.is_empty() and guard < 240:
		guard += 1
		await get_tree().process_frame
	await get_tree().create_timer(Balance.FALCON_DIVE_SHOW * 0.3).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_mergulho.png")
	await get_tree().create_timer(1.5).timeout
	Sim.sync()
	var seen := p.falcon_dive_time
	print("FALCON_SHOT olhos=%s" % str(Sim.try_cast(p, Balance.SKILL_SLOTS + 2, p.position, m)))
	guard = 0
	while p.falcon_dive_time == seen and guard < 240:
		guard += 1
		await get_tree().process_frame
	await get_tree().create_timer(Balance.FALCON_DIVE_SHOW * 0.3).timeout
	get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_revoada.png")
	print("FALCON_SHOT presas=%d buff=%s" % [dummies.filter(func(d): return Combat.has_prey(d)).size(), str(p.buffs.any(func(b): return b.get("id") == FalconSystem.EYES_BUFF))])
	get_tree().quit()

## --buff_cast=<skill>: lança o buff no jogador logo no início (o --screenshot do smoke sai com ele).
func _cast_buff_at_start(sid: String) -> void:
	await get_tree().create_timer(0.6).timeout
	var s: SkillDef = GameData.skills.get(sid)
	if s == null:
		push_warning("buff_cast: skill desconhecida " + sid)
		return
	var fx := {}
	for k in ["buff", "shield", "form", "stealth"]:
		if s.effects.has(k):
			fx[k] = s.effects[k]
	Sim._apply_effects(Sim.player, Sim.player, fx, 1.0)
	if DevArgs.has("--buff_hold"):          # o buff dura a partida toda (a foto do smoke sai no fim)
		for b in Sim.player.buffs:
			b["remaining"] = 600.0
	var got: Array = []
	for b in Sim.player.buffs:
		got.append(b.get("id"))
	print("BUFF_CAST %s buffs=%s shield=%d" % [sid, str(got), int(Sim.player.shield_hp)])

## Investida élfica: leva o jogador à Floresta, solta uma leva e fotografa a marcha na estrada norte e a luta no portão.
## O jogador fica de pé no caminho (vida cheia o tempo todo) para a câmera seguir a ação.
## --arena_shot=<pasta>: Campo de Caça da Guilda com a sim de verdade (Sim.dev_social_demo + convite aceito): aba "Campo de
## Caça" com entradas e sem entrada, a arena na pausa, a leva 10 com o chefe da faixa e o resumo depois de sair. Imprime ARENA_SHOT.
func _arena_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	Sim.dev_social_demo(30)
	Sim.guild_respond(true)
	for r in Sim.roster:                     # o elenco do demo nasce baixo: a guilda da foto no nível do jogador
		var be: SimEntity = RosterSystem.entity_of(Sim, r)
		if be:
			r["level"] = p.level
			RosterSystem.set_level(Sim, be, p.level, str(r["build"]))
	Events.flush(Sim)
	await get_tree().process_frame
	if hud.guild_hud and hud.guild_hud.has_method("close_invite"):
		hud.guild_hud.close_invite()
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.6).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("ARENA_SHOT %s" % n)
	Sim.sync()
	Sim.arena["charges"] = 2.4
	GuildUi.tab = "hunt"
	hud.windows_script.toggle("guild")
	await shot.call("a_aba")
	Sim.sync()
	Sim.arena["charges"] = 0.3
	hud.windows_script.refresh_window("guild")
	await shot.call("a_aba_sem_entrada")
	hud.windows_script.close("guild")
	Sim.sync()
	Sim.arena["charges"] = 1.0
	var hf: Dictionary = Sim.guild_hunt_field()
	print("ARENA_SHOT entrar=%s bots=%s" % [Sim.arena_enter(hf.get("suggested", [])), hf.get("suggested", [])])
	await get_tree().create_timer(2.5).timeout
	await shot.call("b_pausa")
	Sim.sync()
	var run: Dictionary = ArenaSystem.run_of(Sim)
	run["wave"] = 9                         # pula para a leva 10 (chefe da faixa)
	p.hp = p.stats.max_hp
	Sim.arena_next()
	await get_tree().create_timer(float(DevArgs.value("--arena_wait", "7"))).timeout
	Sim.sync()
	print("ARENA_SHOT leva=%s" % [Sim.arena_status()])
	main.camera.distance = main.camera.distance * 1.15
	await shot.call("c_leva10_chefe")
	Sim.sync()
	Sim.arena_leave()
	Events.flush(Sim)
	await get_tree().create_timer(2.5).timeout
	await shot.call("d_resumo")
	get_tree().quit()

## --guild_shot=<pasta>: lado social (bots-com-memoria) com a fonte falsa GuildFake (formatos do wave3-contract):
## convite, recusa com "Fundar guilda", aceitar, janela O em cada aba, chat na aba Guilda, pedido de socorro no
## minimapa e plaquinhas "[LAN] Nome" / rival ⚔ nos bots perto. Imprime GUILD_SHOT.
func _guild_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var fake := GuildFake.new()
	GuildUi.src = fake
	var near: Array = Sim.map_entities(p.map_id).filter(func(e): return e.kind == SimEntity.Kind.BOT and e.is_alive())
	near.sort_custom(func(a, b): return a.position.distance_squared_to(p.position) < b.position.distance_squared_to(p.position))
	near = near.slice(0, 10)
	fake.bind_entities(near)
	for i in mini(4, near.size()):          # quatro conhecidos em volta do jogador para as plaquinhas
		var e: SimEntity = near[i]
		e.brain = null
		e.position = p.position + Vector3(-3.0 + 2.0 * i, 0, 2.5 - 1.5 * (i % 2))
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.5).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("GUILD_SHOT %s" % n)
	hud.guild_hud.on_guild_invite("g_lanternas", "Rook")
	await shot.call("a_convite")
	hud.guild_hud.refuse_invite()
	GuildUi.found_name = "Ordem do Ocaso"
	hud.windows_script.refresh_window("guild")
	await shot.call("b_fundar")
	hud.windows_script.close("guild")
	fake.offer["state"] = "pending"
	hud.guild_hud.on_guild_invite("g_lanternas", "Rook")
	hud.guild_hud.accept_invite()
	for t in ["members", "known", "rival"]:
		GuildUi.tab = t
		GuildUi.selected_rid = 1
		if hud.windows_script.is_open("guild"):
			hud.windows_script.refresh_window("guild")
		else:
			hud.windows_script.toggle("guild")
		await shot.call("c_aba_" + t)
	hud.windows_script.close("guild")
	for l in [["Rook", "Bora na Cripta hoje à noite?"], ["Lina", "Eu levo as poções."], [p.name, "Fechou, eu tanko."], ["Tork", "kkkk de novo o Conde"]]:
		Events.chat_message.emit(l[0], l[1], "guild")
	hud.set_chat_tab("guild")
	await shot.call("d_chat_guilda")
	hud.set_chat_tab("all")
	var q := fake.add_request(7, "Rook", p.map_id, p.position + Vector3(22, 0, -14))
	hud.guild_hud.on_help_request(q)
	await shot.call("e_socorro")
	var far := fake.add_request(8, "Vey", p.map_id, p.position + Vector3(160, 0, 90))
	hud.guild_hud.on_help_request(far)
	await shot.call("e_socorro_borda")
	print("GUILD_SHOT marcas=%d" % hud.minimap.help_marks.size())
	hud.guild_hud.on_help_ended(7, "helped")
	fake.end_request(7)
	print("GUILD_SHOT marcas_depois=%d" % hud.minimap.help_marks.size())
	GuildUi.revision += 1
	main.camera.distance = main.camera.min_distance
	await shot.call("f_plaquinhas")
	for e in near.slice(0, 4):
		print("GUILD_SHOT placa %s" % GuildUi.plate_for(e))
	GuildUi.src = null
	get_tree().quit()

## --guild_invite_shot=<pasta>: guilda de verdade (Sim.dev_social_demo(25) + convite aceito); um membro no nível 9 com as
## passadas do elenco paradas (a_abaixo: Convidar aceso a 16 níveis), depois uma passada (b_piso: subiu ao piso). Imprime GUILD_INVITE_SHOT.
func _guild_invite_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	Sim.dev_social_demo(25)
	Sim.guild_respond(true)
	Sim.social["next_update"] = 1.0e12         # só a foto: segura as passadas para ver o membro antes do piso
	var g: Dictionary = Sim.player_guild()
	var slow: Dictionary = {}
	for m in g.get("members", []):
		var r := RosterSystem.entry(Sim, int(m["rid"]))
		var be: SimEntity = RosterSystem.entity_of(Sim, r)
		if be == null:
			continue
		var lv := 9 if slow.is_empty() else p.level - 2
		if slow.is_empty():
			slow = r
		r["level"] = lv
		RosterSystem.set_level(Sim, be, lv, str(r["build"]))
	Events.flush(Sim)
	await get_tree().process_frame
	if hud.guild_hud and hud.guild_hud.has_method("close_invite"):
		hud.guild_hud.close_invite()
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.6).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("GUILD_INVITE_SHOT %s" % n)
	GuildUi.tab = "members"
	hud.windows_script.toggle("guild")
	Sim.sync()
	print("GUILD_INVITE_SHOT antes %s Nv.%d jogador %d erro='%s'" % [slow.get("name", "?"), int(slow.get("level", 0)), p.level,
		Sim.guild_invite_member_error(int(slow.get("rid", -1)))])
	await shot.call("a_abaixo")
	Sim.sync()
	Sim.social["next_update"] = float(Sim.social["clock"])
	await get_tree().create_timer(1.5).timeout
	Sim.sync()
	hud.windows_script.refresh_window("guild")
	print("GUILD_INVITE_SHOT depois %s Nv.%d erro='%s'" % [slow.get("name", "?"), int(slow.get("level", 0)), Sim.guild_invite_member_error(int(slow.get("rid", -1)))])
	await shot.call("b_piso")
	get_tree().quit()

## --gvg_shot=<pasta>: UI da Guerra de Guildas com a fonte falsa GvgFake (formatos do wave6-contract §3; a sim de verdade
## precisa do mapa gvg_field): aba Guerra (livre e bloqueada), preparação, faixa da guerra com o portão caindo e o chat do
## campo, dica do canhão, roda de ordens, canhão operado com o anel de recarga e o resumo. Imprime GVG_SHOT.
func _gvg_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var fake := GvgFake.new()
	GuildUi.src = fake
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.5).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("GVG_SHOT %s" % n)
	GuildUi.tab = "war"
	hud.windows_script.toggle("guild")
	await shot.call("a_aba_guerra")
	fake.can_start = false
	fake.why = "Espere 4 min para a próxima guerra."
	hud.windows_script.refresh_window("guild")
	await shot.call("a_aba_guerra_bloqueada")
	hud.windows_script.close("guild")
	fake.setup_war(p.id, p.name, "S", true, "prep")
	hud.gvg_hud.refresh()
	await shot.call("b_preparacao")
	hud.gvg_hud.prep.find_child("role_artilharia", true, false).pressed.emit()
	await shot.call("b_preparacao_papel")
	fake.war["phase"] = "fight"
	fake.war["time_left"] = 734.0
	fake.war["gates"]["main_N"] = 0.18
	fake.war["gates"]["side_N"] = 0.62
	fake.war["crystal_N"] = 0.94
	fake.war["gates"]["side_S"] = 0.8
	for l in [["Rook", "Portão em 30%! Muro no aríete, Ponta nos canhões da esquerda!", "guild"], ["Lina", "Curando o Muro.", "guild"],
			["Garra", "eles estão vindo pela lateral!", "war"], ["Ferrum", "segura o portão, segura!", "war"]]:
		Events.chat_message.emit(l[0], l[1], l[2])
	hud.gvg_hud.refresh()
	await shot.call("c_guerra")
	fake.war["gates"]["main_N"] = 0.0
	hud.gvg_hud._on_gate_broken("main_N")
	fake.add_cannon(990001, p.position + Vector3(1.5, 0, 0), "S")
	hud.gvg_hud.refresh()
	await shot.call("c_guerra_portao_caiu")
	hud.gvg_hud.open_wheel()
	hud.gvg_hud.wheel.hover = 0
	hud.gvg_hud.wheel.queue_redraw()
	await shot.call("d_roda")
	hud.gvg_hud.wheel.confirm(0)
	print("GVG_SHOT ordem=%s" % [fake.calls.back()])
	fake.objs[0]["operator_id"] = p.id
	fake.objs[0]["cd"] = 3.5
	fake.war["player_commands"] = true
	Input.warp_mouse(get_viewport().get_visible_rect().size * Vector2(0.62, 0.42))
	hud.gvg_hud.refresh()
	await shot.call("e_canhao")
	fake.war["phase"] = "end"
	hud.gvg_hud.show_summary("S", {"time": 812.0, "how": "crystal", "insignias": 60, "gold": 2400,
		"player": {"kills": 7, "deaths": 2, "gate_dmg": 18400, "crystal_dmg": 9200, "cannon_hits": 4},
		"comment": {"name": "Rook", "text": "Que cerco! O portão não durou nada."}})
	await shot.call("f_resumo")
	GuildUi.src = null
	get_tree().quit()

## --gvg_real_shot=<pasta> [--gvg_defend]: guerra de verdade (Sim.gvg_start) no mapa gvg_field, sem fonte falsa: guilda do
## demo do banco, preparação, luta em vários tempos (paleta toon, oclusão do muro no castelo S, portões _broken escondidos)
## e o resumo depois de sair (gvg_leave). Imprime GVG_REAL.
func _gvg_real_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	Sim.dev_gbank_demo(32)
	Events.flush(Sim)
	await get_tree().process_frame
	if hud.guild_hud and hud.guild_hud.has_method("close_invite"):
		hud.guild_hud.close_invite()
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.6).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("GVG_REAL %s" % n)
	GuildUi.tab = "war"
	hud.windows_script.toggle("guild")
	await shot.call("a_aba_guerra_real")
	hud.windows_script.close("guild")
	var gw: Dictionary = Sim.guild_war()
	var gs: Array = gw.get("guilds", [])
	if gs.is_empty():
		print("GVG_REAL sem guildas: %s" % gw.get("why", ""))
		get_tree().quit()
		return
	var defend := DevArgs.has("--gvg_defend") or DevArgs.flag("--gvg_defend")   # `flag` só conta `--x=`: o --gvg_defend sozinho caía no ataque
	var r := Sim.gvg_start(str(gs[0]["id"]), not defend)
	print("GVG_REAL start=%s vs %s %s" % [r if r != "" else "ok", gs[0]["name"], "defesa" if defend else "ataque"])
	await get_tree().create_timer(3.0).timeout
	await shot.call("b_preparacao_real")
	Sim.sync()
	var st: Dictionary = Sim.gvg_status()
	print("GVG_REAL fase=%s mapa=%s elenco=%d" % [st.get("phase", ""), Sim.player.map_id, GvgUi.roster(st, str(st.get("player_side", ""))).size()])
	await get_tree().create_timer(Balance.GVG_PREP_S).timeout
	await shot.call("c_luta_inicio")
	var t0 := 0
	for k in [20, 45, 90]:                       # s de luta em cada foto
		await get_tree().create_timer(float(k - t0)).timeout
		t0 = k
		Sim.sync()
		st = Sim.gvg_status()
		print("GVG_REAL t=%d fase=%s portoes=%s cristais=%.2f/%.2f" % [k, st.get("phase", ""), st.get("gates", {}), float(st.get("crystal_N", 0.0)), float(st.get("crystal_S", 0.0))])
		await shot.call("d_luta_%03d" % k)
		hud.gvg_hud.open_wheel()
		if k == 20:
			await shot.call("d_roda_real")
		hud.gvg_hud.wheel.close()
		hud._update_blocking()
	await _gvg_peek(shot)
	Sim.sync()
	Sim.gvg_leave()
	Events.flush(Sim)
	await get_tree().create_timer(1.0).timeout
	await shot.call("e_resumo_real")
	get_tree().quit()

## Fotos da câmera fora do jogador (só a câmera anda): frente do castelo Norte (portão main_N) e o aríete vivo mais
## adiantado, se houver. Imprime GVG_REAL ram com vida/distância ao portão mais perto e os golpes de aríete da guerra.
func _gvg_peek(shot: Callable) -> void:
	Sim.sync()
	var objs: Array = Sim.gvg_objects()
	var spots: Array = []                       # [nome da foto, posição]
	var gates: Array[Vector3] = []
	for o: Dictionary in objs:
		var e: SimEntity = Sim.get_entity(int(o.get("id", -1)))
		if e == null:
			continue
		if e.gvg_obj == "gate":
			gates.append(e.position)
		if str(o.get("key", "")) == "main_N":
			spots.append(["f_frente_norte", e.position + Vector3(0, 0, 6)])
	var ram: SimEntity = null
	var ram_d := INF
	for o: Dictionary in objs:
		var e: SimEntity = Sim.get_entity(int(o.get("id", -1)))
		if e == null or e.gvg_obj != "ram" or not e.is_alive():
			continue
		var d := INF
		for g in gates:
			d = minf(d, e.position.distance_to(g))
		if d < ram_d:
			ram = e
			ram_d = d
	var stats: Dictionary = Sim.gvg.get("stats", {})
	if ram:
		print("GVG_REAL ram hp=%.0f/%.0f def=%.0f gate_dist=%.1f ram_hits=%s" % [ram.hp, ram.stats.max_hp, ram.stats.pdef, ram_d, stats.get("ram_hits", "?")])
		spots.append(["g_ariete", ram.position])
	else:
		print("GVG_REAL ram nenhum vivo ram_hits=%s rams_lost=%s" % [stats.get("ram_hits", "?"), Sim.gvg_status().get("score", {}).get("rams_lost", "?")])
	var cam = main.camera
	var keep: Node3D = cam.target
	var mark := Node3D.new()
	main.add_child(mark)
	cam.target = mark
	for sp in spots:
		mark.global_position = sp[1]
		await get_tree().create_timer(1.5).timeout
		await shot.call(str(sp[0]))
	cam.target = keep
	mark.queue_free()

## --auction_shot=<pasta> (casa-de-leiloes.md §8): mercado de verdade (pulsos do AuctionSystem), jogador nível 20 ao lado da
## Leiloeira de Aldara com cartas/materiais/poções; a_npc (ícone de serviço), b_dialog, c_buy, d_buy_cards, e_sell, f_mine,
## g_mail e h_notice (o aviso que a sim manda quando um bot compra). Imprime AUCTION_SHOT.
func _auction_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var t: Array = MapsCatalog.AUCTIONEERS["city_aldara"]
	if p.map_id != "city_aldara":
		PortalSystem.change_map(Sim, p, "city_aldara", Vector3(float(t[1]) - 2.5, 0, float(t[2])))
	p.position = Vector3(float(t[1]) - 2.5, 0, float(t[2]) + 1.0)
	p.level = 20
	p.recompute_stats()
	p.gold = 4800
	if not Sim.auction_on:
		AuctionSystem.start(Sim)
	for i in 12:                       # vitrine cheia: 12 pulsos de mercado (~24 min de jogo)
		AuctionSystem.pulse(Sim)
	var ids: Array = GameData.items.keys()
	ids.sort()
	var card := ""
	var mats: Array = []
	for iid in ids:
		var it: ItemDef = GameData.items[iid]
		if Sim.auction_sellable(iid) != "" or it.level_req > 20:
			continue
		if it.type == ItemDef.Type.CARD and card == "":
			card = iid
		elif it.type == ItemDef.Type.MATERIAL and mats.size() < 4 and it.price >= 8:
			mats.append(iid)
	if card != "":
		p.add_item(card, 3)
	for m in mats:
		p.add_item(m, 7)
	p.add_item("potion_hp_m", 5)
	# dois anúncios meus, uma compra e um cancelado (a Caixa fica com 2-3 entradas)
	for m in mats.slice(0, 2):
		print("AUCTION_SHOT list %s: %s" % [m, Sim.auction_list(p, m, 3, Sim.auction_suggest(m), 8)])
	var rows: Array = Sim.auction_search({"level_min": 10, "level_max": 19})
	for r: Dictionary in rows:
		if not r["mine"] and int(r["total"]) < p.gold / 4:
			print("AUCTION_SHOT buy %s: %s" % [r["name"], Sim.auction_buy(p, int(r["id"]))])
			break
	if card != "":
		Sim.auction_list(p, card, 1, Sim.auction_suggest(card), 2)
		var mine: Array = Sim.auction_status(p)["listings"]
		print("AUCTION_SHOT cancel: %s" % Sim.auction_cancel(p, int(mine[mine.size() - 1]["id"])))
	var pulses := 0
	while pulses < 40 and not (Sim.auction_status(p)["mail"] as Array).any(func(m: Dictionary): return m["kind"] == "gold"):
		AuctionSystem.pulse(Sim)          # um bot compra um dos meus (venda de verdade: ouro na Caixa + aviso da sim)
		pulses += 1
	print("AUCTION_SHOT pulses until a sale: %d" % pulses)
	Events.flush(Sim)
	await get_tree().process_frame
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.6).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("AUCTION_SHOT %s" % n)
	main.camera.distance = 11.0
	await get_tree().create_timer(1.5).timeout
	await shot.call("a_npc")
	var ui = hud.npc_ui
	ui.open("auction_city_aldara")
	await shot.call("b_dialog")
	ui.mode = "auction"
	AuctionUi.f_band = -1
	if hud.guild_hud and hud.guild_hud.has_method("close_invite"):
		hud.guild_hud.close_invite()
	for tb in [["buy", "c_buy"], ["card", "d_buy_cards"], ["sell", "e_sell"], ["mine", "f_mine"], ["mail", "g_mail"]]:
		AuctionUi.msg = ""
		if tb[0] == "card":
			AuctionUi.tab = "buy"
			AuctionUi.f_type = "card"
			AuctionUi.f_band = -1
		else:
			AuctionUi.tab = str(tb[0])
			AuctionUi.f_type = ""
		if tb[0] == "sell":
			AuctionUi.select(mats[2] if mats.size() > 2 else card)
		ui._rebuild()
		await shot.call(str(tb[1]))
	ui.close()
	var sold: Array = (Sim.auction_status(p)["mail"] as Array).filter(func(m: Dictionary): return m["kind"] == "gold")
	Events.notification.emit("Leilão: %s (+%d ouro na caixa)" % [sold[0]["text"], int(sold[0]["gold"])] if not sold.is_empty() else "Leilão: nada vendido")
	await shot.call("h_notice")
	var st: Dictionary = Sim.auction_status(p)
	print("AUCTION_SHOT ok listings=%d mine=%d mail=%d" % [Sim.auction_search().size(), (st["listings"] as Array).size(), (st["mail"] as Array).size()])
	get_tree().quit()

## --rift_shot=<pasta> [--rift_level=N] [--rift_id=<fenda>] (fim-de-jogo-60 §2, E2/E4; E4: d2_echo = missões do eco, d3_object =
## objeto de missão com o aviso do F e o rastreador, f_guardian = selo fechado visto de fora, f2_seal_open = selo aberto): jogador 60 com o epílogo do Ato V na frente da Pedra das Fendas;
## a_stone (Pedra e ícone), b_dialog, c_window (janela com o nível N escolhido), d_entry (entrada da Fenda), e_pack (perto de
## um bando, alvo no eco), f_guardian (o Guardião) e g_won (vitória: aviso das Marcas). Imprime RIFT_SHOT.
func _rift_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	var rid := DevArgs.value("--rift_id") if DevArgs.flag("--rift_id") else "rift_velthar"
	var lv := maxi(1, int(DevArgs.value("--rift_level"))) if DevArgs.flag("--rift_level") else 1
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	if not (MapsCatalog.ACT5_END_QUEST in p.quests_completed):
		p.quests_completed.append(MapsCatalog.ACT5_END_QUEST)
	p.rift_best[rid] = maxi(lv, 3)
	p.recompute_stats()
	p.heal_full()
	var ex := MapsCatalog.rift_exit_place()
	if p.map_id != str(ex[0]):
		PortalSystem.change_map(Sim, p, str(ex[0]), ex[1])
	p.position = ex[1] + Vector3(0, 0, -1.0)
	Events.flush(Sim)
	main.camera.distance = 11.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("RIFT_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	await shot.call("a_stone")
	var ui = hud.npc_ui
	ui.open("rift_stone_" + str(ex[0]))
	await shot.call("b_dialog")
	ui.mode = "rift"
	RiftUi.pick[rid] = lv
	ui._rebuild()
	await shot.call("c_window")
	ui.close()
	Sim.sync()
	print("RIFT_SHOT open=%s level=%d" % [Sim.rift_open(p, rid, lv), lv])
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	await shot.call("d_entry")
	Sim.sync()
	ui.open("rift_echo_" + rid)
	await shot.call("d2_echo")
	ui.close()
	Sim.sync()
	for nd in Sim.maps[rid].get("gather", []):
		if nd.has("rift"):
			for x: SimEntity in Sim.map_entities(rid):     # foto: sem o bando em volta do objeto (o jogador sozinho morreria)
				if x.kind == SimEntity.Kind.MONSTER and x.is_alive() and not x.monster_def.is_boss and x.position.distance_to(nd["pos"]) < 14.0:
					Sim.despawn(x)
			p.position = MapGeometry.random_walkable(Sim, GameData.maps[rid], nd["pos"] + Vector3(1.2, 0, 1.2), 0.5)
			main.camera.distance = 9.0
			Events.flush(Sim)
			await get_tree().create_timer(1.5).timeout
			await shot.call("d3_object")
			main.camera.distance = 11.0
			Sim.sync()
			break
	var mobs: Array = Sim.map_entities(rid).filter(func(x: SimEntity): return x.kind == SimEntity.Kind.MONSTER and not x.monster_def.is_boss)
	mobs.sort_custom(func(a: SimEntity, b: SimEntity): return a.position.distance_to(p.position) < b.position.distance_to(p.position))
	p.iframe_left = 1.0e6       # só a foto: o paladino do 60 morria no bando do e_pack e o f_guardian saía na entrada (renasceu lá)
	if not mobs.is_empty():
		var m0: SimEntity = mobs[0]
		p.position = MapGeometry.random_walkable(Sim, GameData.maps[rid], m0.position + Vector3(4, 0, 4), 1.0)
		print("RIFT_SHOT mob %s lv=%d hp=%d atk=%.1f rift_level=%d" % [m0.name, m0.level, int(m0.stats.max_hp), m0.stats.patk, m0.rift_level])
	Events.flush(Sim)
	await get_tree().create_timer(2.0).timeout
	await shot.call("e_pack")
	Sim.sync()
	var g: SimEntity = null
	for x: SimEntity in Sim.map_entities(rid):
		if x.monster_def != null and x.monster_def.id == str(MapsCatalog.RIFTS[rid]["guardian"]):
			g = x
	if g != null:
		var gh: Array = GameData.maps[rid].rift_layout["guardian_hall"]
		var out := (p.position - (gh[0] as Vector3)).normalized() if p.position.distance_to(gh[0]) > 1.0 else Vector3(0, 0, 1)
		p.position = MapGeometry.random_walkable(Sim, GameData.maps[rid], (gh[0] as Vector3) + out * (float(gh[1]) + 4.0), 1.0)     # de fora do selo
		var seal: Dictionary = GameData.maps[rid].rift_layout["seal"]
		if str(seal["kind"]) == "wall":                    # mapa do E3: na frente da porta selada, do lado de fora do salão
			var sp: Vector3 = seal["pos"]
			var ang := -deg_to_rad(float(seal["rot"]))      # normal da parede (a mesma conta do _rift_seal_cross dos testes)
			var n := Vector3(-sin(ang), 0, cos(ang))
			if n.dot(sp - (gh[0] as Vector3)) < 0.0:
				n = -n
			for d in [5.0, 4.0, 6.0, 3.0, 7.0, 2.5]:
				if MapGeometry.is_walkable(Sim, sp + n * float(d), GameData.maps[rid]):
					p.position = sp + n * float(d)
					break
			print("RIFT_SHOT seal_front %s" % str(p.position))
		main.camera.distance = 18.0
		print("RIFT_SHOT guardian %s lv=%d hp=%d atk=%.1f" % [g.name, g.level, int(g.stats.max_hp), g.stats.patk])
	Events.flush(Sim)
	await get_tree().create_timer(2.0).timeout
	await shot.call("f_guardian")
	Sim.sync()
	for x: SimEntity in Sim.map_entities(rid):          # abre o selo pelo caminho da sim: 1º chefe cai e duas missões feitas
		if x.monster_def != null and x.monster_def.id == str(MapsCatalog.RIFTS[rid]["boss"]) and x.is_alive():
			Sim._kill(x, p)
	var qs: Array = Sim.rift_run.get("quests", [])
	for i in mini(2, qs.size()):
		RiftSystem.progress(Sim, i, int(qs[i]["count"]))
	print("RIFT_SHOT seal_open=%s quests_done=%d" % [RiftSystem.seal_open(Sim), int(Sim.rift_run.get("quests_done", 0))])
	Events.flush(Sim)
	await get_tree().create_timer(1.6).timeout
	await shot.call("f2_seal_open")
	Sim.sync()
	if g != null:
		g.tribute_arena = 0.0
	if g != null:
		Sim._kill(g, p)
	Events.flush(Sim)
	await shot.call("g_won")
	print("RIFT_SHOT ok best=%d marks=%d" % [RiftSystem.best(p, rid), int(p.inventory.get("rift_mark", 0))])
	get_tree().quit()

## --rift_shot=<pasta> --rift_affixes [--rift_id=<fenda>] (fim-de-jogo-60-masmorras-raides §4, M2; AffixSystem): a_window (Pedra com a
## linha dos afixos da Mítica L10), depois uma Mítica L10 aberta direto e uma cena por afixo (forçado com AffixSystem.force): b_fortified
## (bando), b2_tyrannical (chefe), c_volcanic (círculos avisados), d_sanguine (poça e monstro curado), e_inspiring (auréola + vizinhos
## imunes), f_explosive (orbes), f2_explosive_burst (estouro), g_tribute (aviso). O jogador fica furtivo (os monstros não o veem). Imprime AFFIX_SHOT.
func _rift_affix_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	var rid := DevArgs.value("--rift_id") if DevArgs.flag("--rift_id") else "rift_velthar"
	var lv := 10
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	if not (MapsCatalog.ACT5_END_QUEST in p.quests_completed):
		p.quests_completed.append(MapsCatalog.ACT5_END_QUEST)
	p.rift_best[rid] = lv
	p.recompute_stats()
	p.heal_full()
	var ex := MapsCatalog.rift_exit_place()
	if p.map_id != str(ex[0]):
		PortalSystem.change_map(Sim, p, str(ex[0]), ex[1])
	p.position = ex[1] + Vector3(0, 0, -1.0)
	Events.flush(Sim)
	main.camera.distance = 11.0
	var shot := func(n: String, wait: float) -> void:
		await get_tree().create_timer(wait).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("AFFIX_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	var ui = hud.npc_ui
	ui.open("rift_stone_" + str(ex[0]))
	ui.mode = "rift"
	RiftUi.pick[rid] = lv
	ui._rebuild()
	await shot.call("a_window", 0.8)
	print("AFFIX_SHOT line=%s" % RiftUi.affix_line({}, lv))
	ui.close()
	Sim.sync()
	RiftSystem.start(Sim, p, rid, lv, "mythic")
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	Sim.sync()
	var def: MapDef = GameData.maps[rid]
	var m: Dictionary = Sim.maps[rid]
	var st := AffixSystem.state(Sim)
	print("AFFIX_SHOT run L%d afixos=%s" % [lv, st["ids"]])
	var pack_def: MonsterDef = null
	var boss_def: MonsterDef = null
	for x: SimEntity in Sim.map_entities(rid):
		if x.kind == SimEntity.Kind.MONSTER and x.shift_base == null and x.monster_def.shift_forms.is_empty():
			if x.monster_def.is_boss and boss_def == null and x.monster_def.id == str(MapsCatalog.RIFTS[rid]["boss"]):
				boss_def = GameData.monsters.get(x.monster_def.id)
			elif not x.monster_def.is_boss and pack_def == null and not x.monster_def.ranged:
				pack_def = GameData.monsters.get(x.monster_def.id)
	var gh: Array = def.rift_layout.get("guardian_hall", [def.spawn_point + Vector3(0, 0, 9), 4.0])     # salão aberto (o Guardião sai na limpeza)
	var P := MapGeometry.random_walkable(Sim, def, gh[0], 2.0)
	# cena limpa: some com todo monstro a 40 m, o jogador "chegando" (nada o pega) e na frente da cena
	var clear := func(ids: Array) -> void:
		Sim.sync()
		st["ids"] = ids.duplicate()
		for x: SimEntity in Sim.map_entities(rid):
			if x.kind == SimEntity.Kind.MONSTER and x.position.distance_to(P) < 40.0:
				Sim.despawn(x)
		for pl in (st["pools"] as Array):
			Events.post(&"trap_removed", int(pl["id"]), false)
		st["pools"] = []
		st["orbs"] = []
		st["inspirers"] = []
		st["insp_done"] = true
		m["hazards"] = []
		p.heal_full()
		p.stealth_left = 9999.0           # foto: os monstros não o veem (sem "Esquiva!" na tela)
		p.position = P + Vector3(0, 0, 3.5)
		main.camera.distance = 16.0
		Events.flush(Sim)
	var calm := func(x: SimEntity) -> void:
		x.aggro_target = -1
		x.threat.clear()
	# Fortificado: bando com vida ×1,3
	clear.call(["fortified"])
	var pk: Array = []
	for k in 3:
		pk.append(Sim.spawn_monster(pack_def, rid, P + Vector3(float(k) * 1.6 - 1.6, 0, 0)))
	print("AFFIX_SHOT fortified %s hp=%d atk=%.0f hp_mult=%.2f atk_mult=%.2f" % [pack_def.id, int(pk[0].stats.max_hp), pk[0].stats.patk, pk[0].rift_hp_mult, pk[0].rift_atk_mult])
	await shot.call("b_fortified", 1.5)
	# Tirânico: chefe com vida ×1,4
	clear.call(["tyrannical"])
	if boss_def != null:
		var bz := Sim.spawn_monster(boss_def, rid, P)
		print("AFFIX_SHOT tyrannical %s hp=%d atk=%.0f hp_mult=%.2f atk_mult=%.2f" % [boss_def.id, int(bz.stats.max_hp), bz.stats.patk, bz.rift_hp_mult, bz.rift_atk_mult])
	await shot.call("b2_tyrannical", 1.5)
	# Vulcânico: círculos avisados sob quem está longe
	clear.call(["volcanic"])
	var a := Sim.spawn_monster(pack_def, rid, P + Vector3(0, 0, -3.5))
	a.aggro_target = p.id
	AffixSystem.place_volcanic(Sim, m, a, p.position)
	AffixSystem.place_volcanic(Sim, m, a, p.position + Vector3(3.5, 0, 1.0))
	AffixSystem.place_volcanic(Sim, m, a, p.position + Vector3(-3.0, 0, -1.5))
	Events.flush(Sim)
	await shot.call("c_volcanic", 0.9)
	# Sanguinário: um morto deixa a poça e cura o vizinho ferido
	clear.call(["sanguine"])
	var s1 := Sim.spawn_monster(pack_def, rid, P)
	var s2 := Sim.spawn_monster(pack_def, rid, P + Vector3(1.2, 0, 0.6))
	calm.call(s1)
	s1.hp = s1.stats.max_hp * 0.4
	Sim._kill(s2, p)
	Events.flush(Sim)
	main.camera.distance = 12.0
	await shot.call("d_sanguine", 1.6)
	Sim.sync()
	print("AFFIX_SHOT sanguine pools=%d hp=%.0f/%.0f healed=%d" % [(st["pools"] as Array).size(), s1.hp, s1.stats.max_hp, int(st["stats"]["healed"])])
	# Inspirador: 1 com auréola, vizinhos imunes a controle
	clear.call(["inspiring"])
	var ins: Array = []
	for k in 4:
		var ang := TAU * float(k) / 4.0
		ins.append(Sim.spawn_monster(pack_def, rid, P + Vector3(cos(ang), 0, sin(ang)) * (0.0 if k == 0 else 2.2)))
	var src: SimEntity = ins[0]
	src.put_buff({"id": AffixSystem.INSPIRING_BUFF, "remaining": AffixSystem.FOREVER})
	Events.post(&"buff_applied", src.id, AffixSystem.INSPIRING_BUFF, AffixSystem.FOREVER)
	st["inspirers"] = [src.id]
	st["insp_t"] = 0.0
	for x in ins:
		calm.call(x)
	Events.flush(Sim)
	await shot.call("e_inspiring", 1.8)
	Sim.sync()
	print("AFFIX_SHOT inspiring vizinhos_imunes=%d" % ins.filter(func(x: SimEntity): return x.cc_immune_left > 0.0).size())
	# Explosivo: orbes acesos; depois o estouro
	clear.call(["explosive"])
	var anchor := Sim.spawn_monster(pack_def, rid, P + Vector3(0, 0, -3))
	calm.call(anchor)
	for k in 3:
		AffixSystem.spawn_orb(Sim, m, anchor)
	Events.flush(Sim)
	await shot.call("f_explosive", 1.2)
	Sim.sync()
	for rec in st["orbs"]:
		rec["at"] = Sim.time + 0.2
	await shot.call("f2_explosive_burst", 0.5)
	Sim.sync()
	print("AFFIX_SHOT explosive burst=%d" % int(st["stats"]["orbs_burst"]))
	# Tributo: o aviso de +5% por queda
	clear.call(["tribute"])
	var tg := Sim.spawn_monster(pack_def, rid, P)
	calm.call(tg)
	AffixSystem.add_tribute(Sim, m)
	AffixSystem.add_tribute(Sim, m)
	Events.flush(Sim)
	print("AFFIX_SHOT tribute=%d atk_mult=%.3f" % [int(st["tribute"]), tg.rift_atk_mult])
	await shot.call("g_tribute", 0.6)
	print("AFFIX_SHOT ok")
	get_tree().quit()

## --rift_shot=<pasta> --rift_gates (fim-de-jogo-60-masmorras-raides §3.1/§3.4, M1; RiftGates): corrida Normal da Arena Eterna
## (rift_votive) aberta direto e as portas em cada estado: a_shortcut_closed (atalho 1 fechado, visto do lado da entrada),
## b_shortcut_opening / b2_shortcut_open (Hargo cai: a grade sobe), c_event_closed (Torneio na onda 1: portas descidas e braseiros
## acesos), c2_event_wide (o salão de longe), d_event_opening / d2_event_open (Torneio acabou), e_seal (selo jade fechado),
## e2_seal_open (os dois da bifurcação caem). Imprime RIFT_GATES_SHOT.
func _rift_gates_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var rid := "rift_votive"
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	p.recompute_stats()
	p.heal_full()
	var ex := MapsCatalog.rift_exit_place()
	if p.map_id != str(ex[0]):
		PortalSystem.change_map(Sim, p, str(ex[0]), ex[1])
	RiftSystem.start(Sim, p, rid, 1, "normal")
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	var def: MapDef = GameData.maps[rid]
	var shot := func(n: String, wait: float) -> void:
		await get_tree().create_timer(wait).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("RIFT_GATES_SHOT %s" % n)
	var gates := RiftGates.gates_of(def)
	var gate_of := func(tag: String) -> Dictionary:
		for g in gates:
			if str(g["tag"]) == tag:
				return g
		return {}
	# jogador na frente da porta, do lado de `toward`; tira os monstros comuns em volta (a foto é da porta)
	var stand := func(g: Dictionary, toward: Vector3, dist: float) -> void:
		Sim.sync()
		var gp: Vector3 = g["pos"]
		var ang := -deg_to_rad(float(g["rot"]))
		var n := Vector3(-sin(ang), 0, cos(ang))
		if n.dot(toward - gp) < 0.0:
			n = -n
		for d in [dist, dist - 1.0, dist + 1.0, dist - 2.0, dist + 2.0]:
			if MapGeometry.is_walkable(Sim, gp + n * float(d), def):
				p.position = gp + n * float(d)
				break
		for x: SimEntity in Sim.map_entities(rid):
			if x.kind == SimEntity.Kind.MONSTER and x.is_alive() and not x.monster_def.is_boss and x.position.distance_to(p.position) < 24.0 \
					and not ((Sim.rift_run["event"] as Dictionary).get("alive", []) as Array).has(x.id):
				Sim.despawn(x)
		p.heal_full()
		Events.flush(Sim)
		var gv := get_tree().root.find_child("RiftGates", true, false)
		print("RIFT_GATES_SHOT stand %s gate=%s rot=%.1f player=%s view=%s" % [g["tag"], str(gp), float(g["rot"]), str(p.position), gv != null and gv.get_child_count() > 0])
	var boss := func(order: int) -> SimEntity:
		var bid := ""
		for b in Sim.rift_run["bosses"]:
			if int(b["order"]) == order:
				bid = str(b["id"])
		for x: SimEntity in Sim.map_entities(rid):
			if x.monster_def != null and x.monster_def.id == bid and x.is_alive():
				return x
		return null
	# 1) atalho 1 (Hargo -> entrada) fechado, visto do lado da entrada; Hargo cai e a grade sobe
	main.camera.distance = 14.0
	var sc: Dictionary = gate_of.call("shortcut:0")
	stand.call(sc, def.spawn_point, 2.6)
	await shot.call("a_shortcut_closed", 1.5)
	Sim.sync()
	var hargo: SimEntity = boss.call(1)
	if hargo != null:
		Sim._kill(hargo, p)
	Events.flush(Sim)
	await shot.call("b_shortcut_opening", 0.45)
	await shot.call("b2_shortcut_open", 1.4)
	Sim.sync()
	print("RIFT_GATES_SHOT shortcut0_closed=%s shortcut1_closed=%s" % [RiftSystem.gate_closed(Sim, "shortcut:0"), RiftSystem.gate_closed(Sim, "shortcut:1")])
	# 2) o Torneio: entra no salão, as portas descem e os braseiros acendem
	var ev: Dictionary = Sim.rift_run["event"]
	var hall_c: Vector3 = ev["hall"][0]
	p.position = hall_c
	Events.flush(Sim)
	await get_tree().create_timer(0.5).timeout
	Sim.sync()
	print("RIFT_GATES_SHOT event=%s wave=%d" % [str(ev["state"]), int(ev["wave"])])
	var door: Dictionary = gate_of.call("event")
	main.camera.distance = 14.0
	stand.call(door, hall_c, 2.6)
	await shot.call("c_event_closed", 1.0)
	Sim.sync()
	p.position = hall_c
	p.heal_full()
	main.camera.distance = 36.0
	Events.flush(Sim)
	await shot.call("c2_event_wide", 1.2)
	Sim.sync()
	for id in (ev["alive"] as Array).duplicate():          # acaba o Torneio pelo caminho da sim: última onda limpa
		var mob: SimEntity = Sim.entities.get(int(id))
		if mob != null:
			Sim.despawn(mob)
	ev["wave"] = int(ev["waves"])
	main.camera.distance = 14.0
	stand.call(door, hall_c, 2.6)
	await get_tree().create_timer(0.1).timeout
	await shot.call("d_event_opening", 0.4)
	await shot.call("d2_event_open", 1.6)
	Sim.sync()
	print("RIFT_GATES_SHOT event=%s doors_closed=%s" % [str(ev["state"]), RiftSystem.gate_closed(Sim, "event")])
	# 3) o selo jade, visto de fora do salão do Guardião; os dois da bifurcação caem e ele some
	var seal: Dictionary = gate_of.call("seal")
	var gh: Array = def.rift_layout["guardian_hall"]
	var away: Vector3 = (seal["pos"] as Vector3) * 2.0 - (gh[0] as Vector3)
	for x: SimEntity in Sim.map_entities(rid):          # foto da porta: sem bando correndo atrás
		if x.kind == SimEntity.Kind.MONSTER and x.is_alive() and not x.monster_def.is_boss:
			Sim.despawn(x)
	main.camera.distance = 15.0
	stand.call(seal, away, 3.0)
	await shot.call("e_seal", 1.5)
	Sim.sync()
	for o in [2, 3]:
		var b: SimEntity = boss.call(o)
		if b != null:
			Sim._kill(b, p)
	Events.flush(Sim)
	await shot.call("e2_seal_open", 1.8)
	print("RIFT_GATES_SHOT ok seal_open=%s" % RiftSystem.seal_open(Sim))
	get_tree().quit()

## --dg60_ui_shot=<pasta> (fim-de-jogo-60-masmorras-raides §8, M1): Pedra das Fendas com a Arena Eterna em cada estado da
## dificuldade (a_normal = só a Normal, b_heroic = Heroica aberta, c_mythic = Mítica no nível 4), o Diário de Encontros
## (d_journal, d2_journal_heroic com a aba de saque da Heroica, d3_journal_soon numa masmorra sem dados) e o rastreador numa
## corrida Normal de verdade (e_tracker: chefe 1 morto e atalho aberto; e2_tracker_event: O Torneio na onda 2).
## Sem o bloco "dungeon" no mapa do catálogo, troca SÓ NESTA PARTIDA o rift_votive pelo de laboratório (MapsCatalog.rift_map
## com o dg60_spike). Imprime DG60_UI_SHOT.
func _dg60_ui_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	var rid := "rift_votive"
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var lab := (GameData.maps[rid].dungeon as Dictionary).is_empty()
	if lab:
		GameData.maps[rid] = MapsCatalog.rift_map(rid, "dg60_spike")
	print("DG60_UI_SHOT map=%s big=%s" % ["dg60_spike (laboratório)" if lab else rid, RiftSystem.is_big(rid)])
	p.level = Balance.MAX_LEVEL
	if not (MapsCatalog.ACT5_END_QUEST in p.quests_completed):
		p.quests_completed.append(MapsCatalog.ACT5_END_QUEST)
	p.recompute_stats()
	p.heal_full()
	var ex := MapsCatalog.rift_exit_place()
	if p.map_id != str(ex[0]):
		PortalSystem.change_map(Sim, p, str(ex[0]), ex[1])
	p.position = ex[1] + Vector3(0, 0, -1.0)
	Events.flush(Sim)
	main.camera.distance = 11.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("DG60_UI_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	var ui = hud.npc_ui
	var stone := func(n: String, done: Dictionary, lv: int) -> void:
		Sim.sync()
		p.dungeon60 = {rid: done} if not done.is_empty() else {}
		RiftUi.diff_pick.clear()
		RiftUi.pick[rid] = lv
		ui.open("rift_stone_" + str(ex[0]))
		ui.mode = "rift"
		ui._rebuild()
		await get_tree().process_frame
		var sc: ScrollContainer = null
		for c in ui.find_children("*", "ScrollContainer", true, false):
			sc = c
		if sc != null:                     # a Arena Eterna é a última linha: rola até ela
			await get_tree().process_frame
			sc.scroll_vertical = int(sc.get_v_scroll_bar().max_value)
		await shot.call(n)
		ui.close()
	await stone.call("a_normal", {}, 1)
	await stone.call("b_heroic", {"normal": true}, 1)
	await stone.call("c_mythic", {"normal": true, "heroic": true}, 4)
	var w = hud.windows_script
	EncounterJournal.sel = rid
	EncounterJournal.loot_diff = "normal"
	w.toggle("journal")
	await shot.call("d_journal")
	EncounterJournal.loot_diff = "heroic"
	w.refresh_window("journal")
	var jsc: ScrollContainer = w.wins["journal"]["scroll"] if w.wins.has("journal") else null
	if jsc != null:
		await get_tree().process_frame
		jsc.scroll_vertical = int(jsc.get_v_scroll_bar().max_value)
	await shot.call("d2_journal_heroic")
	for r in MapsCatalog.RIFTS:
		if not EncounterJournal.has_data(str(r)):
			EncounterJournal.sel = str(r)
			break
	w.refresh_window("journal")
	await shot.call("d3_journal_soon")
	w.close("journal")
	# corrida Normal de verdade
	Sim.sync()
	p.dungeon60 = {}
	var why: String = Sim.rift_open(p, rid, 1, "normal")
	print("DG60_UI_SHOT open=%s" % why)
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	Sim.sync()
	p.stats.max_hp *= 50.0              # foto: o jogador sozinho no meio do Torneio
	p.heal_full()
	var run: Dictionary = Sim.rift_run
	for b: Dictionary in run.get("bosses", []):
		if int(b["order"]) == 1:
			for x: SimEntity in Sim.map_entities(rid):
				if x.monster_def != null and x.monster_def.id == str(b["id"]) and x.is_alive():
					Sim._kill(x, p)
	var mobs: Array = Sim.map_entities(rid).filter(func(x: SimEntity): return x.kind == SimEntity.Kind.MONSTER and x.is_alive() and not x.monster_def.is_boss)
	mobs.sort_custom(func(a: SimEntity, b: SimEntity): return a.position.distance_to(p.position) < b.position.distance_to(p.position))
	for i in mini(12, mobs.size()):
		Sim._kill(mobs[i], p)
	Events.flush(Sim)
	await get_tree().create_timer(2.0).timeout
	await shot.call("e_tracker")
	Sim.sync()
	var ev: Dictionary = Sim.rift_run.get("event", {})
	if ev.has("hall"):
		var hall: Array = ev["hall"]
		p.position = MapGeometry.random_walkable(Sim, GameData.maps[rid], hall[0] as Vector3, 1.0)
		for k in 30:                        # o tick abre o Torneio com o jogador no salão; mata a 1ª onda
			await get_tree().create_timer(0.2).timeout
			Sim.sync()
			ev = Sim.rift_run.get("event", {})
			if str(ev.get("state", "")) == "running" and int(ev.get("wave", 0)) == 1:
				for id in (ev.get("alive", []) as Array).duplicate():
					var m: SimEntity = Sim.entities.get(int(id))
					if m != null and m.is_alive():
						Sim._kill(m, p)
			if str(ev.get("state", "")) == "running" and int(ev.get("wave", 0)) >= 2:
				break
		print("DG60_UI_SHOT event=%s wave=%d" % [str(ev.get("state", "")), int(ev.get("wave", 0))])
	else:                                   # mapa sem o bloco "event" (laboratório do M0): o estado do Torneio posto à mão, só para a foto
		Sim.rift_run["event"] = {"state": "running", "wave": 2, "waves": Balance.DG60_EVENT_WAVES, "alive": [], "next_at": 1.0e9,
			"hall": [p.position, 12.0], "spots": [p.position], "after_boss": 1, "kind": "tournament"}
		print("DG60_UI_SHOT event=posto à mão (mapa sem evento)")
	Events.flush(Sim)
	await get_tree().create_timer(1.0).timeout
	await shot.call("e2_tracker_event")
	print("DG60_UI_SHOT ok tracker=%s" % RiftUi.tracker_text(RiftUi.run_of(p)).replace("\n", " | "))
	get_tree().quit()

## --ancestral_shot=<pasta> (fim-de-jogo-60 §4/§6, E5): jogador 60 com Marcas ao lado do Mestre das Fendas; a_vendor (NPC e
## ícone), b_shop (loja da build), c_plus (aba Aprimorar com a peça comprada), d_wear e e_wear_close (o Set Ancestral da build
## vestido, +9 na cabeça). Imprime ANCESTRAL_SHOT.
func _ancestral_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	p.recompute_stats()
	p.heal_full()
	var hub := "city_concordia"
	var t: Array = MapsCatalog.RIFT_VENDORS[hub]
	var vpos := Vector3(float(t[1]), 0, float(t[2]))
	if p.map_id != hub:
		PortalSystem.change_map(Sim, p, hub, vpos + Vector3(-1.5, 0, -1.5))
	p.position = vpos + Vector3(-1.5, 0, -1.5)
	p.add_item(Balance.ANCESTRAL_MARK, 900)
	Events.flush(Sim)
	main.camera.distance = 11.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("ANCESTRAL_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	await shot.call("a_vendor")
	var ui = hud.npc_ui
	ui.open("rift_vendor_" + hub)
	ui.mode = "ancestral"
	AncestralUi.tab = "shop"
	ui._rebuild()
	await shot.call("b_shop")
	var sd := AncestralSystem.set_of(p.class_def.id, p.build_id if p.build_id != "" else str(p.class_def.builds[0]["id"]))
	Sim.sync()
	var bought := Sim.ancestral_buy(p, sd.pieces[0])
	var nx: ItemDef = Sim.ancestral_plus(p, sd.pieces[0], -1)
	AncestralUi.tab = "plus"
	ui._rebuild()
	await shot.call("c_plus")
	ui.close()
	Sim.sync()
	for iid in sd.pieces:
		var it: ItemDef = GameData.items[iid]
		p.equipment[it.slot] = it
	p.equipment[ItemDef.Slot.HEAD] = GameData.plus_item(GameData.items[sd.pieces[0]], 9)
	for iid in sd.alt_pieces:
		var w: ItemDef = GameData.items[iid]
		if iid.ends_with("_weapon"):
			p.equipment[ItemDef.Slot.WEAPON] = w
		elif iid.ends_with("_offhand"):
			p.equipment[ItemDef.Slot.OFFHAND] = w
	p.recompute_stats()
	Events.post(&"equipment_changed", p.id)
	Events.flush(Sim)
	await get_tree().create_timer(2.0).timeout
	await shot.call("d_wear")
	main.camera.distance = 5.5
	await get_tree().create_timer(1.5).timeout
	await shot.call("e_wear_close")
	print("ANCESTRAL_SHOT ok set=%s bought=%s plus=%s fusion=%s face=%s marks=%d" % [sd.id, bought, nx.id if nx else "-", FusionEffects.fid(p), FusionEffects.face(p), int(p.inventory.get(Balance.ANCESTRAL_MARK, 0))])
	get_tree().quit()

## --vault_shot=<pasta> (fim-de-jogo-60-masmorras-raides §6, M2; VaultSystem/VaultUi): jogador 60 ao lado do Mestre das Fendas;
## a_3de8 (3 marcas da Heroica), b_open (8 marcas, a melhor da Mítica 11, cabeça +4 já na bolsa: as 3 peças pulam esse slot),
## c_claimed (depois de "Escolher" a 1ª). Imprime VAULT_SHOT.
func _vault_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	if p.build_id == "":
		p.build_id = str(p.class_def.builds[0]["id"])
	p.recompute_stats()
	p.heal_full()
	var hub := "city_concordia"
	var t: Array = MapsCatalog.RIFT_VENDORS[hub]
	var vpos := Vector3(float(t[1]), 0, float(t[2]))
	if p.map_id != hub:
		PortalSystem.change_map(Sim, p, hub, vpos + Vector3(-1.5, 0, -1.5))
	p.position = vpos + Vector3(-1.5, 0, -1.5)
	p.vault = {}
	var arena: String = GameData.maps["rift_votive"].name
	for i in 3:
		VaultSystem.add_mark(Sim, p, 3, "%s · Heroica" % arena)
	Events.flush(Sim)
	main.camera.distance = 11.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("VAULT_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	var ui = hud.npc_ui
	ui.open("rift_vendor_" + hub)
	ui.mode = "vault"
	VaultUi.msg = ""
	ui._rebuild()
	await shot.call("a_3de8")
	Sim.sync()
	var head: Array = VaultSystem.positions(p, false).get(ItemDef.Slot.HEAD, [])
	if not head.is_empty():
		p.add_item(GameData.plus_item(GameData.items[str(head[0])], 4).id, 1)
	VaultSystem.add_mark(Sim, p, VaultSystem.mythic_plus(11), "Fenda de Vel'Thar · Mítica 11")
	for i in Balance.VAULT_EVERY - 4:
		VaultSystem.add_mark(Sim, p, 3, "%s · Heroica" % arena)
	Events.flush(Sim)
	ui._rebuild()
	await shot.call("b_open")
	var info: Dictionary = Sim.vault_info(p)
	print("VAULT_SHOT open=%s plus=%d choices=%s" % [info["open"], int(info["best_plus"]), (info["choices"] as Array).map(func(r): return r["id"])])
	Sim.sync()
	VaultUi._claim(ui, 0)
	Events.flush(Sim)
	await shot.call("c_claimed")
	info = Sim.vault_info(p)
	print("VAULT_SHOT ok marks=%d open=%s msg=%s" % [int(info["marks"]), info["open"], VaultUi.msg])
	get_tree().quit()

## --raid60_shot=<pasta> (fim-de-jogo-60-masmorras-raides §5.2/§5.3/§8, M4; RaidDoorUi/RaidFrames): jogador 60 com grupo de 5
## na porta da Coração da Fenda (Jardim): a_door_locked (Heroica trancada), b_door_open (Normal vencida + um chefe salvo, só foto),
## c_raid_frames (Entrar: os 10 quadros na instância), d_raid_chat (/r do jogador e respostas no canal "raid"),
## e_raid_dead (um do 2º grupo caído). Imprime RAID_SHOT.
func _raid60_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	p.level = Balance.MAX_LEVEL
	if p.build_id == "":
		p.build_id = str(p.class_def.builds[0]["id"])
	p.recompute_stats()
	p.heal_full()
	var raid := "rift_heart"
	var outside := "rift_garden"
	var door := Vector3.ZERO
	for pt: Dictionary in GameData.maps[outside].portals:
		if str(pt["target_map"]) == raid:
			door = pt["pos"]
	var spot := MapGeometry.random_walkable(Sim, GameData.maps[outside], door + Vector3(4, 0, 4), 0.6) if Sim.maps.has(outside) else door + Vector3(4, 0, 4)
	if p.map_id != outside:
		PortalSystem.change_map(Sim, p, outside, spot)
	p.position = spot
	for b: SimEntity in RaidGroupSystem.pick_second(Sim, p).slice(0, Balance.PARTY_MAX - 1):
		Sim.party_invite(p, b)
		PartySystem.party_accept(Sim, b)
	p.raid = {}
	Events.flush(Sim)
	main.camera.distance = 14.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("RAID60_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	var ui = hud.npc_ui
	print("RAID60_SHOT door=%s near=%s party=%d" % [hud.raid_door, RaidDoorUi.door_at(Sim.map_def(p.map_id), p.position), Sim.party_members(p).size()])
	ui.open_raid_door(raid)
	await shot.call("a_door_locked")
	Sim.sync()
	var fin := RaidLadderSystem.final_boss(raid)
	p.raid = {"first": ["%s|normal" % fin], raid: {"heroic": [fin]}}      # só foto: mostra um chefe salvo
	ui._rebuild()
	await shot.call("b_door_open")
	Sim.sync()
	p.raid = {"first": ["%s|normal" % fin]}
	RaidDoorUi._enter(ui, "heroic")
	print("RAID60_SHOT enter msg=\"%s\"" % RaidDoorUi.msg)
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	Sim.sync()
	var info: Dictionary = Sim.raid_info()
	print("RAID60_SHOT active=%s members=%d frames=%d" % [info.get("active", false), Sim.raid_members().size(), hud.raid_frames.size()])
	await shot.call("c_raid_frames")
	hud._chat_command("/r Tanques no chefe, cura no 2º grupo!")
	var ms: Array = Sim.raid_members()
	if ms.size() > 6:
		Events.chat_message.emit((ms[6] as SimEntity).name, "Pronto aqui no grupo 2.", "raid")
		Events.chat_message.emit((ms[1] as SimEntity).name, "bora!", "raid")
	Events.flush(Sim)
	await shot.call("d_raid_chat")
	Sim.sync()
	if ms.size() > 7:
		var victim: SimEntity = ms[7]
		victim.hp = 0                     # só foto (dev): estado de morto no quadro
		Sim._kill(victim, null)
		Events.flush(Sim)
	await shot.call("e_raid_dead")
	get_tree().quit()

## --gbank_shot=<pasta>: Banco da Guilda com a sim de verdade (Sim.dev_gbank_demo: guilda aceita, patente --gbank_rank,
## pulsos, uma encomenda de volta e outra andando): aba Banco em cada sub-aba, o aviso à esquerda do minimapa e a aba
## Missões que o clique nele abre. Imprime GBANK_SHOT.
func _gbank_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	Sim.dev_gbank_demo(32, DevArgs.value("--gbank_rank", "oficial"))
	Events.flush(Sim)
	await get_tree().process_frame
	if hud.guild_hud and hud.guild_hud.has_method("close_invite"):
		hud.guild_hud.close_invite()           # o demo aceita o convite pela sim: fecha o quadro do convite
	for id in ["star_ore", "potion_hp_m"]:
		if GameData.items.has(id):
			p.add_item(id, 6)
	var bank: Dictionary = Sim.guild_bank()
	print("GBANK_SHOT itens=%d ouro=%d patente=%s avisos=%d pedidos=%d" % [(bank.get("items", []) as Array).size(), int(bank.get("gold", 0)),
		bank.get("rank", ""), (bank.get("notices", []) as Array).size(), (bank.get("requests", []) as Array).size()])
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.6).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("GBANK_SHOT %s" % n)
	GuildUi.tab = "bank"
	for sb in ["gear", "card", "material", "gold"]:
		GuildBankUi.sub = sb
		if hud.windows_script.is_open("guild"):
			hud.windows_script.refresh_window("guild")
		else:
			hud.windows_script.toggle("guild")
		await shot.call("a_banco_" + sb)
	hud.windows_script.close("guild")
	# aviso único à esquerda do minimapa; clique = janela da Guilda na aba Missões
	var notice: GuildMissionNotice = hud.root.get_node_or_null("GuildMissionNotice") if hud.get("root") else null
	await shot.call("b_aviso")
	if notice:
		print("GBANK_SHOT aviso=\"%s\" visivel=%s" % [notice.text_label.text, notice.panel.visible])
		notice.open_missions()
		await shot.call("c_missoes")
		print("GBANK_SHOT janela=%s aba=%s" % [hud.windows_script.is_open("guild"), GuildUi.tab])
	get_tree().quit()

## --bot_leader_shot=<png>: o bot mais perto entra no grupo do jogador e vira líder (BotLeaderSystem); espera
## --bot_leader_wait s (padrão 30) recrutando/falando e fotografa o chat do grupo com a janela P aberta. Imprime BOT_LEADER_SHOT.
func _bot_leader_shot(path: String) -> void:
	var p := Sim.player
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var near: Array = Sim.map_entities(p.map_id).filter(func(e): return e.kind == SimEntity.Kind.BOT and e.party_id < 0 and e.is_alive() \
		and absi(e.level - p.level) <= Balance.PARTY_LEVEL_GAP)
	near.sort_custom(func(a, b): return a.position.distance_squared_to(p.position) < b.position.distance_squared_to(p.position))
	if near.is_empty():
		print("BOT_LEADER_SHOT sem bot por perto")
		get_tree().quit()
		return
	var lead: SimEntity = near[0]
	var lines: Array = []
	var listen := func(who: String, text: String, ch: String): lines.append("[%s] %s: %s" % [ch, who, text])
	Events.chat_message.connect(listen)
	Sim.party_invite(p, lead)
	Sim.party_accept(lead)
	Sim.party_promote(p, lead)
	var wait := float(DevArgs.value("--bot_leader_wait", "30"))
	var t := 0.0
	var n0 := -1
	while t < wait + 30.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		p.hp = p.stats.max_hp
		if t >= wait and n0 < 0:
			n0 = lines.size()
		if n0 >= 0 and lines.size() > n0 and str(lines.back()).begins_with("[party] %s:" % lead.name):
			break                                 # foto logo depois de uma fala do líder: ela está no fim do chat
	Sim.sync()
	main.hud.windows_script.toggle("party")
	await get_tree().create_timer(0.5).timeout
	get_viewport().get_texture().get_image().save_png(path)
	Events.chat_message.disconnect(listen)
	for l in lines:
		if str(l).begins_with("[party]"):
			print("BOT_LEADER_SHOT %s" % l)
	print("BOT_LEADER_SHOT lider=%s membros=%d plano=%s" % [lead.name, Sim.party_members(p).size(), Sim.party_plan(p)])
	get_tree().quit()

## --event_shot=<png>: põe o jogador perto de um ponto de evento de estrada do mapa dele, começa o evento e fotografa
## (`_grito` logo no começo, `_luta` com os monstros em cima dele). Imprime EVENT_SHOT com o estado.
func _event_shot(path: String) -> void:
	var p := Sim.player
	await get_tree().create_timer(2.0).timeout
	var def: MapDef = GameData.maps[p.map_id]
	var i := int(DevArgs.value("--event_point", "0"))
	if def.road_events.size() <= i:
		print("EVENT_SHOT sem ponto %d em %s" % [i, def.id])
		get_tree().quit()
		return
	var pos: Vector3 = def.road_events[i]["pos"]
	Sim.sync()
	p.position = pos + (def.town_center - pos).normalized() * 9.0
	var a := Sim.road_event_start(def.id, i)
	for sh in [[1.5, "_grito"], [5.0, "_luta"]]:
		await get_tree().create_timer(float(sh[0])).timeout
		Sim.sync()
		p.hp = p.stats.max_hp
		get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + str(sh[1]) + ".png")
		print("EVENT_SHOT %s %s" % [sh[1], Sim.road_event_status(def.id)])
	print("EVENT_SHOT ids=%d" % (a.get("ids", []) as Array).size())
	get_tree().quit()

func _raid_shot(path: String) -> void:
	var p := Sim.player
	var def: MapDef = GameData.maps["field_forest"]
	Sim._change_map(p, def.id, def.raid["route"][3])
	await get_tree().create_timer(2.5).timeout
	var m: Dictionary = Sim.maps[def.id]
	for e in m["entities"]:
		if e.kind == SimEntity.Kind.MONSTER and e.raid_id < 0:
			e.brain = null                    # só a investida se mexe
	RaidSystem.start_raid(Sim, m)
	var t := 0.0
	var shots := [[Balance.RAID_MUSTER + 14.0, "_marcha", def.raid["route"][3]], [-1.0, "_portao", def.raid["route"][def.raid["route"].size() - 1]]]
	for sh in shots:
		p.position = sh[2] + Vector3(0, 0, 3)
		while true:
			await get_tree().process_frame
			t += get_process_delta_time()
			p.hp = p.stats.max_hp
			var st := RaidSystem.state(m)
			if (float(sh[0]) > 0.0 and float(st["t"]) >= float(sh[0])) or (float(sh[0]) < 0.0 and st["arrived"] and float(st["t"]) > 4.0 + float(st.get("arrived_t", 0.0))) or t > 150.0:
				break
			if st["arrived"] and not st.has("arrived_t"):
				st["arrived_t"] = st["t"]
		get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + sh[1] + ".png")
		print("RAID60_SHOT %s t=%.0f vivos=%d" % [sh[1], float(RaidSystem.state(m)["t"]), RaidSystem.state(m)["ids"].size()])
	get_tree().quit()

## Fotos do Cerco Vivo em Porto Esperança (estágio = --quests): cais/prancha do navio, as três brechas, casas queimadas,
## refugiados, enfermaria, uma salva de assédio no meio do aviso, a leva chegando e as Chamas.
func _siege_shot(dir: String) -> void:
	var p := Sim.player
	var def: MapDef = GameData.maps["city_port"]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir) if dir.begins_with("res://") else dir)
	Sim._change_map(p, def.id, def.spawn_point)
	await get_tree().create_timer(2.5).timeout
	p.hp = p.stats.max_hp * 1000.0          # jogador de nível baixo: a leva não pode mandá-lo de volta à cidade no meio das fotos
	p.brain = null                          # sem o piloto automático do autostart (ele voltava para a cidade durante a leva)
	var m: Dictionary = Sim.maps[def.id]
	var st := SiegeSystem.state(m)
	st["hold"] = true
	MapBuilder.apply_conquest(main.map_node)
	var all := RaidSystem.routes(def)
	var snap := func(tag: String) -> void:
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, tag])
		print("SIEGE_SHOT %s" % tag)
	var spots := [["cais_prancha", Vector3(-9.5, 0, 61.0)], ["cais_barreira", Vector3(-8.0, 0, 66.2)], ["refugiados", Vector3(17.0, 0, 49.5)], ["enfermaria", Vector3(24.5, 0, 16.5)]]
	for seg in def.siege["segments"]:
		spots.append(["brecha_" + str(seg["id"]), all[SiegeSystem.route_index(def, seg["route"])]["target"]])
	for mk in def.fx:
		if mk["kind"] == "fire":
			spots.append(["casa_%d" % spots.size(), mk["pos"] + Vector3(0, 0, 5.0)])
	for sp in spots:
		p.position = sp[1]
		p.hp = p.stats.max_hp * 1000.0
		await get_tree().create_timer(1.2).timeout
		snap.call(sp[0])
	# assédio: atiradores no ponto de tiro, a salva no meio do aviso
	var aim := SiegeSystem.harass_aim(Sim, def)
	p.position = aim + Vector3(0, 0, 4.0)
	var shooters := SiegeSystem.start_harass(Sim, m)
	SiegeSystem.volley(Sim, m, shooters)
	st["shot"] = true
	await get_tree().create_timer(Balance.SIEGE_HARASS_WARN * 0.6).timeout
	snap.call("assedio_salva")
	p.position = all[SiegeSystem.route_index(def, def.siege["harass_route"])]["from"] + Vector3(0, 0, 5.0)
	await get_tree().create_timer(1.0).timeout
	snap.call("assedio_atiradores")
	for id in shooters:
		if Sim.entities.has(id):
			Sim.despawn(Sim.entities[id])
	st["shooters"] = []
	# leva: o lado da vez (brecha aberta ou portão)
	var i := SiegeSystem.next_route(Sim, m, maxi(2, SiegeSystem.pressure(Sim, def)))
	if i >= 0:
		SiegeSystem.start_wave(Sim, m, i)
		p.position = all[i]["target"] + Vector3(0, 0, 3.0)
		var t := 0.0
		var rs := RaidSystem.state(m, i)
		var marched := false
		while t < 120.0 and not (rs["ids"] as Array).is_empty() and not (rs["arrived"] and float(rs["t"]) > float(rs.get("arrived_t", 1e9)) + 3.0):
			await get_tree().process_frame
			t += get_process_delta_time()
			p.hp = p.stats.max_hp * 1000.0
			if p.map_id != def.id:                # algo levou o jogador embora (visto: volta para Aldara no meio da leva): traz de volta
				print("SIEGE_SHOT jogador estava em %s t=%.0f state=%s" % [p.map_id, float(rs["t"]), str(p.state)])
				Sim._change_map(p, def.id, all[i]["target"] + Vector3(0, 0, 3.0))
				await get_tree().create_timer(1.5).timeout
			if rs["arrived"] and not rs.has("arrived_t"):
				rs["arrived_t"] = rs["t"]
			if not marched and float(rs["t"]) >= Balance.RAID_MUSTER + 10.0:       # a leva em marcha: a câmera vai até ela
				marched = true
				var lead: SimEntity = Sim.entities.get(rs["ids"][0])
				if lead != null:
					p.position = MapGeometry.random_walkable(Sim, def, (lead.position as Vector3).lerp(def.town_center, 0.12), 1.5)
					for _f in 40:                     # a câmera chega; o jogador (nível baixo) não pode morrer no meio da leva
						p.hp = p.stats.max_hp
						await get_tree().process_frame
					snap.call("leva_marcha")
					p.position = all[i]["target"] + Vector3(0, 0, 3.0)
		snap.call("leva_%s" % str(all[i]["side"]))
		print("SIEGE_SHOT leva t=%.0f vivos=%d" % [float(rs["t"]), (rs["ids"] as Array).size()])
	# Chamas
	if p.map_id != def.id:
		Sim._change_map(p, def.id, def.spawn_point)
		await get_tree().create_timer(1.5).timeout
	st["scorch"] = true
	Events.siege_event.emit(def.id, "scorch")
	var fire: Array = def.fx.filter(func(mk): return mk["kind"] == "fire")
	if not fire.is_empty():
		p.position = fire[0]["pos"] + Vector3(0, 0, 6.0)
		await get_tree().create_timer(2.5).timeout
		snap.call("chamas")
	get_tree().quit()

## Carga do último front: Bastião com Covil e Ossos retomados (a Torre joga tudo: leva x2, teto RAID_WAVE_CAP_LAST, líder),
## reforços das duas fortalezas na praça, jogador (imortal) no portão sul. A cada 5 s: FPS, pior quadro, ms/tick da sim,
## vivos da leva; foto quando a leva chega ao portão. Medir com janela (o FPS headless não vale).
func _siege_perf(path: String) -> void:
	var p := Sim.player
	for q in ["dw_gates", "dw_ghoul_posts", "dw_ghoul_boss", "dw_bones_posts", "dw_bones_boss"]:
		if not p.quests_completed.has(q):
			p.quests_completed.append(q)
	var def: MapDef = GameData.maps["field_ruins"]
	var frost := -1
	for i in RaidSystem.routes(def).size():
		if RaidSystem.route_def(def, i).get("side", "") == "frost":
			frost = i
	var gate := RaidSystem.gate_point(def, frost)
	Sim._change_map(p, def.id, gate + Vector3(0, 0, -4))
	await get_tree().create_timer(2.0).timeout
	MapBuilder.apply_conquest(main.map_node)
	var m: Dictionary = Sim.maps[def.id]
	for i in def.assaults.size():                  # reforços já descidos (até o max de cada fortaleza retomada)
		if WorldState.active(Sim, def.assaults[i]):
			for id in WorldState.spawn_assault(Sim, m, i):
				var e: SimEntity = Sim.entities[id]
				e.position = MapGeometry.random_walkable(Sim, def, def.assaults[i]["target"], 4.0)
				e.raid_leg = (e.npc_data["march"] as Array).size() - 1
	var ids := RaidSystem.start_raid(Sim, m, frost)
	print("SIEGE start leva=%d" % ids.size())
	var t := 0.0
	var frames := 0
	var worst := 0.0
	var t_win := 0.0
	var shot := false
	var fps_sum := 0.0
	var fps_n := 0
	var worst_all := 0.0
	while t < float(DevArgs.value("--siege_time", "90")):
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		t_win += dt
		frames += 1
		worst = maxf(worst, dt)
		p.hp = p.stats.max_hp
		var st := RaidSystem.state(m, frost)
		if not shot and st["arrived"]:
			shot = true
			get_viewport().get_texture().get_image().save_png(path)
		if t_win >= 5.0:
			var fps := frames / t_win
			fps_sum += fps
			fps_n += 1
			worst_all = maxf(worst_all, worst)
			print("SIEGE t=%.0f fps=%.1f worst_ms=%.0f tick_ms=%.2f leva_viva=%d entidades=%d views=%d" % [t, fps, worst * 1000.0, Sim.tick_usec / 1000.0,
				(st["ids"] as Array).size(), m["entities"].size(), main.views.size()])
			frames = 0
			worst = 0.0
			t_win = 0.0
	var mus: Music = main.get_node_or_null("Music")
	print("SIEGE_END fps_medio=%.1f pior_ms=%.0f musica=%s tocadas=%s" % [fps_sum / maxf(1, fps_n), worst_all * 1000.0, mus.current if mus else "-", mus.played if mus else {}])
	get_tree().quit()

## --boss_film=<chefe>[,<chefe>...] --out=<pasta>: no mapa do chefe, ele lança cada skill do kit (base + fases) num grupo
## parado (jogador ao lado, bot a 11 m). Uma folha por skill: preparo, impacto e depois (chuva: até os círculos caírem).
## Revisa gesto, aviso no chão, corda do gancho e lacaios. Sai no fim.
func _boss_film(ids: Array, out: String) -> void:
	DirAccess.make_dir_recursive_absolute(out)
	var p := Sim.player
	var probe = load("res://tools/tests/boss_probe.gd")
	for bid in ids:
		var md: MonsterDef = GameData.monsters.get(bid)
		if md == null or not probe.BOSSES.has(bid):
			print("BOSS_FILM %s: chefe desconhecido" % bid)
			continue
		var mid: String = probe.BOSSES[bid]
		var at := Vector3.ZERO
		for sp in GameData.maps[mid].spawners:
			if sp["monster_id"] == bid:
				at = sp["pos"]
		if MonstersCatalog.WORLD_BOSSES.has(bid):       # chefe de mundo: lugar provisório do catálogo
			at = Vector3(float(MonstersCatalog.WORLD_BOSSES[bid]["at"][0]), 0.0, float(MonstersCatalog.WORLD_BOSSES[bid]["at"][1]))
		Sim._change_map(p, mid, at + Vector3(2.5, 0, 2.0))
		await get_tree().create_timer(2.0).timeout
		var m: Dictionary = Sim.maps[mid]
		m["spawners"].clear()
		for e in m["entities"].duplicate():
			if e != p and e.kind != SimEntity.Kind.NPC:
				Sim.despawn(e)
		var boss := Sim.spawn_monster(md, mid, at)
		boss.brain = null
		var far := Sim.spawn_bot(GameData.classes["ranger"], "Longe", mid, at + Vector3(-9.0, 0, 6.0), md.level)
		far.brain = null
		p.brain = null
		var kit: Array = md.skill_ids.duplicate()      # cópia: Array(tipado) devolve o MESMO array (append mexeria no MonsterDef)
		for ph in md.phases:
			for sid in ph.get("skills", []):
				if not kit.has(sid):
					kit.append(sid)
		Sim._add_skills(boss, kit.filter(func(sid): return not boss.skills.any(func(s): return s != null and s.id == sid)))
		for sid in kit:
			var s: SkillDef = GameData.skills.get(sid)
			if s == null:
				continue
			for e in [p, far, boss]:
				e.hp = e.stats.max_hp
				e.debuffs.clear()
				e.set_state(SimEntity.State.IDLE)
			p.position = at + Vector3(2.5, 0, 2.0)
			far.position = at + Vector3(-9.0, 0, 6.0)
			boss.cooldowns.clear()
			boss.aggro_target = p.id
			var victim := p
			if s.mob_pick != "":
				victim = MobSystem.pick_victim(Sim, boss, s.mob_pick)
			var aim: Vector3 = (victim if victim else p).position
			boss.face_towards(aim)
			var slot := -1
			for i in range(boss.skills.size()):
				if boss.skills[i] != null and boss.skills[i].id == sid:
					slot = i
			if slot < 0 or not Sim.try_cast(boss, slot, aim, m):
				print("BOSS_FILM %s %s: não lançou" % [bid, sid])
				continue
			var times: Array = [s.startup * 0.5, s.startup + s.active * 0.5, s.startup + s.active + 0.35]
			if s.effects.has("barrage"):
				var d := float(s.effects["barrage"].get("delay", Balance.BOSS_HAZARD_DELAY))
				times = [s.startup * 0.6, s.startup + d * 0.6, s.startup + d + 0.1]
			var frames: Array = []
			var t0 := Time.get_ticks_msec()
			for want in times:
				while (Time.get_ticks_msec() - t0) / 1000.0 < float(want):
					await get_tree().process_frame
					p.hp = p.stats.max_hp
					far.hp = far.stats.max_hp
				var img := get_viewport().get_texture().get_image()
				img.resize(img.get_width() / 2, img.get_height() / 2)
				frames.append(img)
			var sheet := Image.create(frames[0].get_width() * frames.size(), frames[0].get_height(), false, frames[0].get_format())
			for i in range(frames.size()):
				sheet.blit_rect(frames[i], Rect2i(Vector2i.ZERO, frames[i].get_size()), Vector2i(frames[0].get_width() * i, 0))
			var path := "%s/%s_%s.png" % [out, bid, sid]
			sheet.save_png(path)
			print("BOSS_FILM %s %s -> %s" % [bid, sid, path])
			await get_tree().create_timer(maxf(0.3, s.recovery + 0.3)).timeout
			for e in m["entities"].duplicate():
				if e.boss_id == boss.id:
					Sim.despawn(e)
		Sim.despawn(boss)
		Sim.despawn(far)
	print("BOSS_FILM_END")
	get_tree().quit()

func _loot_demo() -> void:
	var lm: Dictionary = Sim.maps[Sim.player.map_id]
	var samples := ["gold", "legend_coin", "slime_gel", "sword_iron", "leg_paladin_guardiao_30_head"]
	for i in range(samples.size()):
		if samples[i] == "gold" or GameData.items.has(samples[i]):
			var lp: Vector3 = Sim.player.position + Vector3(-2.4 + i * 1.2, 0, 2.0)
			lm["loot"].append({"pos": lp, "item": samples[i], "count": 1, "timer": 999.0, "owner": -1, "free_at": 0.0})
			Events.loot_dropped.emit(Sim.player.map_id, lp, samples[i], 1)
	var king := Sim.spawn_monster(Sim.elite_def(GameData.monsters["slime"]), Sim.player.map_id, Sim.player.position + Vector3(3.5, 0, -2.5))
	king.brain = null                     # Rei Slime parado ao lado (revisar tamanho e cor)
	king.hp = king.stats.max_hp * 0.3     # barras de vida: Rei a 30%, jogador a 50%
	king.aggro_target = Sim.player.id
	Sim.player.hp = Sim.player.stats.max_hp * 0.5
	# itens entrando na bolsa: aparece o aviso de "pegou" com a arte
	get_tree().create_timer(1.6).timeout.connect(func(): Sim.player.add_item("wolf_pelt", 3); Sim.player.add_item("sword_iron", 1); Sim.player.add_item("potion_mp_m", 2))
	_demo_shot()

func _wear_set(set_id: String) -> void:
	var sd: SetDef = GameData.sets.get(set_id)
	if sd == null:
		return
	Sim.player.level = maxi(Sim.player.level, sd.level)
	var wear: Array = sd.pieces.duplicate()
	if sd.is_apex():             # Ápice: arma principal e mão secundária da build
		wear.append_array(sd.alt_pieces.filter(func(x): return x.ends_with("_weapon") or x.ends_with("_offhand")))
	elif sd.is_hybrid():           # híbrido: armas da build A (ou B com --face=b)
		var side: String = sd.pair[1] if DevArgs.value("--face") == "b" else sd.pair[0]
		wear.append_array(sd.alt_pieces.filter(func(x): return x.contains("_%s_weapon" % side) or x.contains("_%s_offhand" % side)))
	if DevArgs.flag("--gear_partial"):      # --gear_partial=N: só as N primeiras peças de armadura (revisar peça faltando na aba Conjuntos)
		var keep: Array = sd.armor.slice(0, int(DevArgs.value("--gear_partial")))
		wear = wear.filter(func(x): return keep.has(x) or not sd.armor.has(x))
		var sd2: SetDef = GameData.sets.get(DevArgs.value("--gear2", ""))
		if sd2:                             # --gear2=<set_id>: as peças que faltam vêm de outro conjunto (2 cartões)
			wear.append_array(sd2.armor.slice(keep.size()))
	for iid in wear:
		Sim.player.add_item(iid)
		Sim.equip(Sim.player, iid, iid.ends_with("_offhand") and GameData.items[iid].weapon_type != "shield")
	if DevArgs.flag("--form"):      # --form=wolf|bear: já começa transformado (revisar a forma do Druida)
		Sim._apply_effects(Sim.player, Sim.player, {"form": DevArgs.value("--form")}, 1.0)
	if DevArgs.has("--mace"):     # --mace: a maça/martelo do conjunto na mão (Templário: é a arma principal, a 2ª peça é a espada)
		for mid in sd.pieces + sd.alt_pieces:
			var mit: ItemDef = GameData.items.get(mid)
			if mit and mit.weapon_type in ["mace", "mace2h"] and not mid.ends_with("_offhand"):
				Sim.player.add_item(mid)
				Sim.equip(Sim.player, mid, false)
				break

static func _grow_aldara(v: Vector3) -> Vector3:
	var r := Vector2(v.x, v.z).length()
	if r <= 36.0:
		return v
	var k := (36.0 + (r - 36.0) * 1.2) / r
	return Vector3(v.x * k, v.y, v.z * k)

func _gather_shot(path: String) -> void:
	await get_tree().create_timer(3.0).timeout
	_smoke_test = false                          # o smoke mandaria andar/atacar (cancela a colheita)
	var p := Sim.player
	p.mounted = false
	for want in ["ore", "herb"]:
		for g in Sim.maps[p.map_id]["gather"]:
			if g["kind"] == want:
				g["ready_at"] = 0.0
				p.position = g["pos"] + Vector3(0.9, 0, 0.6)
				main.views[p.id].position = p.position
				main.views[p.id]._smooth_pos = p.position
				break
		await get_tree().create_timer(0.6).timeout
		var cmd := InputCommand.new()
		cmd.interact = true
		cmd.aim = p.position
		Sim.set_player_command(cmd)
		await get_tree().process_frame
		Sim.set_player_command(InputCommand.new())
		await get_tree().create_timer(0.55).timeout
		print("GATHER_SHOT %s gathering=%.2f" % [want, p.gather_left])
		get_viewport().get_texture().get_image().save_png(path.trim_suffix(".png") + "_" + want + ".png")
		await get_tree().create_timer(1.0).timeout
	get_tree().quit()

## Pesca: põe o jogador na margem do 1º ponto do mapa (Aldara), lança, força a fisgada e puxa (só dev).
func _fish_shot(dir: String) -> void:
	await get_tree().create_timer(3.0).timeout
	_smoke_test = false
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	p.mounted = false
	p.add_item("rod_t1", 1)
	var at := BotFishing.shore_point(Sim, p, GameData.maps[p.map_id]) if not FishingSystem.spots_of(p.map_id).is_empty() else Vector3.INF
	if at == Vector3.INF:
		print("FISH_SHOT sem ponto de pesca em %s" % p.map_id)
		get_tree().quit()
		return
	_place(p, at)
	if DevArgs.has("--fish_close"):
		main.camera.distance = 10.0
	await get_tree().create_timer(1.0).timeout
	p.combat_timer = 0.0
	var cmd := InputCommand.new()
	cmd.interact = true
	cmd.aim = p.position
	Sim.set_player_command(cmd)
	await get_tree().process_frame
	Sim.set_player_command(InputCommand.new())
	await get_tree().create_timer(1.0).timeout
	if p.fish_state.is_empty():                  # F caiu num NPC/colheita perto: lança direto
		p.combat_timer = 0.0
		Sim.fish_press(p)
		await get_tree().create_timer(0.8).timeout
	print("FISH_SHOT cast state=%s err=%s combat=%.1f gather=%.1f" % [str(p.fish_state.get("phase", "")), Sim.fishing_error(p), p.combat_timer, p.gather_left])
	get_viewport().get_texture().get_image().save_png(dir.path_join("a_cast.png"))
	if not p.fish_state.is_empty():
		p.fish_state["t"] = 0.05
	if DevArgs.has("--fish_close"):
		main.camera.distance = 7.0
	await get_tree().create_timer(0.35).timeout
	var ffx = main.get_node_or_null("FishingFx")
	var kv = main.views[p.id].kit if main.views.has(p.id) else null
	print("FISH_SHOT bite state=%s rigs=%d rod=%s bobber=%s" % [str(p.fish_state.get("phase", "")), ffx._rigs.size() if ffx else -1,
		str(kv._rod.visible) if kv and kv._rod else "none", str(ffx._rigs.values()[0]["at"] if ffx and not ffx._rigs.is_empty() else Vector3.INF)])
	get_viewport().get_texture().get_image().save_png(dir.path_join("b_bite.png"))
	Sim.fish_press(p)
	await get_tree().create_timer(0.8).timeout
	print("FISH_SHOT stations=%d" % (ffx.station_count() if ffx else -1))
	print("FISH_SHOT caught fishing_lv=%d xp=%d" % [ProfessionSystem.level(p, "fishing"), ProfessionSystem.xp(p, "fishing")])
	get_viewport().get_texture().get_image().save_png(dir.path_join("c_caught.png"))
	get_tree().quit()

func _recall_shot(path: String) -> void:
	await get_tree().create_timer(3.0).timeout
	_smoke_test = false
	var p := Sim.player
	var base := path.trim_suffix(".png")
	var out := p.position if Sim.recall_blocked(p) == "" else Vector3(70, 0, 10)     # na cidade: fora das muralhas (dentro, G não começa)
	_place(p, out)
	if DevArgs.has("--recall_close"):
		main.camera.distance = 8.0
	p.hp = p.stats.max_hp * 0.7
	p.shield_hp = p.stats.max_hp * 0.22             # como a Armadura de Gelo
	p.buffs.append({"id": "shield", "remaining": 12.0})
	for iid in ["potion_hp_s", "potion_mp_s", "potion_hp_m"]:
		p.add_item(iid, 5)
	Sim.set_potion_slot(p, 0, "potion_hp_s"); Sim.set_potion_slot(p, 1, "potion_mp_s"); Sim.set_potion_slot(p, 2, "potion_hp_m")
	p.potion_cds[0] = 3.6
	p.potion_cds[2] = 1.4
	var near: Array = Sim.map_entities(p.map_id).filter(func(e): return e.kind == SimEntity.Kind.BOT and e.party_id < 0 and e.is_alive())
	if p.party_id < 0 and near.size() > 0 and Sim.party_invite(p, near[0]):
		Sim.party_accept(near[0])
	var nsh := 0
	for m in Sim.party_members(p):
		if m != p:                                      # 1º: passa do máximo (faixa no fim); 2º: cabe depois da vida
			m.hp = m.stats.max_hp * (0.8 if nsh == 0 else 0.5)
			m.shield_hp = m.stats.max_hp * (0.5 if nsh == 0 else 0.25)
			nsh += 1
			if nsh >= 2:
				break
	await get_tree().create_timer(0.4).timeout
	main.controller.queue_recall()                 # o mesmo caminho do G e do clique no slot
	var shots := [0.35, 1.0, 1.8, 2.6, 3.2]
	var t0 := 0.0
	for k in range(shots.size()):
		await get_tree().create_timer(shots[k] - t0).timeout
		t0 = shots[k]
		print("RECALL_SHOT %d recall_left=%.2f map=%s" % [k, p.recall_left, p.map_id])
		get_viewport().get_texture().get_image().save_png("%s_%d.png" % [base, k])
	await get_tree().create_timer(1.2).timeout
	print("RECALL_SHOT done map=%s pos=%s" % [p.map_id, str(p.position)])
	# de novo, e um golpe interrompe
	_place(p, p.position if Sim.recall_blocked(p) == "" else Vector3(70, 0, 10))
	await get_tree().create_timer(0.8).timeout
	main.controller.queue_recall()
	await get_tree().create_timer(1.2).timeout
	var mob := Sim.spawn_monster(GameData.monsters["slime"], p.map_id, p.position + Vector3(2, 0, 1))
	mob.brain = null
	p.shield_hp = 0.0
	Sim._deal_damage(mob, p, 25, false, false, "physical")
	await get_tree().create_timer(0.25).timeout
	print("RECALL_SHOT interrupted recall_left=%.2f" % p.recall_left)
	get_viewport().get_texture().get_image().save_png("%s_interrompido.png" % base)
	get_tree().quit()

func _place(p: SimEntity, at: Vector3) -> void:
	p.position = at
	main.views[p.id].position = at
	main.views[p.id]._smooth_pos = at

func _tip_shot(path: String) -> void:
	await get_tree().create_timer(1.0).timeout
	var tips: Tips = main.hud.tips
	tips.seen.clear()
	tips._queue.clear()
	tips._hide_card()
	tips._gap = 0.0
	tips.request(DevArgs.value("--tip", "attack"))
	await get_tree().create_timer(1.0).timeout
	print("TIP na tela: ", tips.current(), " rect=", tips._card.get_global_rect() if tips._card else Rect2(), " tips=", tips.get_global_rect(), " vis=", tips.is_visible_in_tree())
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()

## Lich morto: festeiros nascem e os fogos começam (foto <png>_festa.png); depois a tela do fim do ato (<png>).
func _act_end_shot(path: String) -> void:
	Sim.sync()
	var act := int(DevArgs.value("--act", "1"))           # --act=2: fim do Ato II (vá ao porto/acampamento com --map); --act=3: Lumeria
	Sim.player.quests_completed.append([MapsCatalog.VICTORY_QUEST, MapsCatalog.VICTORY_QUEST, MapsCatalog.VICTORY2_QUEST, MapsCatalog.VICTORY3_QUEST,
		MapsCatalog.Q4_MOTHER][clampi(act, 1, 4)])      # --act=4: S4 Silêncio no Forte Semeadura (--preset=50)
	await get_tree().create_timer(3.0).timeout
	var fest: FestivalFx = main.world_root.get_node("FestivalFx")
	for i in 3:
		fest.launch()
	await get_tree().create_timer(fest.RISE + 0.25).timeout
	get_viewport().get_texture().get_image().save_png(path.get_basename() + "_festa.png")
	main.hud.show_act_end(act)
	await get_tree().create_timer(1.0).timeout
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()

func _menu_check() -> void:
	await get_tree().create_timer(1.5).timeout
	main.hud.open_game_menu()
	await get_tree().create_timer(0.5).timeout
	if DevArgs.flag("--menu_shot"):
		get_viewport().get_texture().get_image().save_png(DevArgs.value("--menu_shot"))
	print("RETURN_CHECK views=%d fila=%d" % [main.views.size(), main.view_queue.size()])     # fila com gente longe: a volta não pode tropeçar nela
	main.hud._menu_to_title()

## --cards_shot=<pasta>: Cartas de Monstro (GDD cartas.md): encaixa 5 cartas (2 núcleos, Matilha completa), bestiário com a
## Praia completa e alguns vistos, abre a janela C na aba Cartas (a_cards.png), o Bestiário (b_bestiary.png) e solta um baú de
## carta comum e um de núcleo ao lado do jogador (c_drop.png). `--cards_act2` = encaixa cartas do Ato II (cartas-ato2.md).
func _cards_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(2.5).timeout
	Sim.sync()
	var p: SimEntity = Sim.player
	var bag: Array = ["card_wolf", "card_grove_wolf", "card_rot_wolf", "card_golem_ancient", "card_bone_captain", "card_crab", "card_spider", "card_crab_king"]
	var sockets: Array = [["boots", "card_wolf"], ["weapon", "card_grove_wolf"], ["accessory", "card_rot_wolf"], ["chest", "card_golem_ancient"], ["head", "card_bone_captain"]]
	if DevArgs.has("--cards_act2"):     # Ato II (cartas-ato2.md): núcleo leader_dmg + Durgash, Trolls (2), Lobo Atroz, Arco de Fogo
		bag = ["card_orc_warlord", "card_boss_durgash", "card_troll_thrower", "card_troll_whelp", "card_dire_wolf", "card_orc_fire_archer", "card_troll", "card_orc_crossbow", "card_boss_ulgra"]
		sockets = [["weapon", "card_orc_warlord"], ["head", "card_boss_durgash"], ["offhand", "card_troll_thrower"], ["chest", "card_troll_whelp"], ["boots", "card_dire_wolf"], ["accessory", "card_orc_fire_archer"]]
	for c in bag:
		p.add_item(c, 1)
	for pair in sockets:
		var err: String = Sim.card_socket(p, pair[0], pair[1])
		if err != "":
			print("CARDS_SHOT encaixe ", pair, " ", err)
	for cid in CardSystem.cards_of_map("field_crab_beach") + ["card_wolf", "card_grove_wolf", "card_rot_wolf", "card_golem_ancient", "card_bone_captain", "card_spider"] + bag:
		p.bestiary[GameData.cards[cid].monster_id] = CardSystem.SEEN | CardSystem.FOUND
	for mid in ["slime", "slime_blue", "boar", "zombie", "bone_archer", "wasp"]:
		p.bestiary[mid] = int(p.bestiary.get(mid, 0)) | CardSystem.SEEN
	var w = main.hud.windows_script
	w._char_tab = "cards"
	w.toggle("character")
	w.toggle("inventory")
	await get_tree().create_timer(0.8).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("a_cards.png"))
	w.close_all()
	w.toggle("bestiary")
	await get_tree().create_timer(0.8).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("b_bestiary.png"))
	w.close_all()
	var lm: Dictionary = Sim.maps[p.map_id]
	for i in range(2):
		var cid: String = ["card_wasp", "card_bear_mother"][i]
		var lp: Vector3 = p.position + Vector3(-1.2 + i * 2.4, 0, 2.0)
		lm["loot"].append({"pos": lp, "item": cid, "count": 1, "timer": 999.0, "owner": p.id, "free_at": 999999.0, "card": true})
		Events.loot_dropped.emit(p.map_id, lp, cid, 1)
	Events.chat_message.emit("Cartas", "%s achou a %s!" % [p.name, GameData.cards["card_bear_mother"].name], "system")
	await get_tree().create_timer(1.2).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("c_drop.png"))
	print("CARDS_SHOT ok cards=%s stats=%s" % [p.cards, p.card_fx.get("stats", {})])
	get_tree().quit()

## --mvp_shot=<pasta> [--mvp_kind=<tipo>] [--mvp_barding=<estilo>] (mvp-premios.md): a_award (resumo do prêmio do Javali),
## b_chest (escolha do Baú), c_shop (Intendente das Caçadas), d_refine (botão do Pergaminho no ferreiro), e_mount_tab (aba
## Montaria com o tipo/armadura) e f_mounted (montado no mundo). Chama MvpSystem.award direto (sem a luta).
func _mvp_shot(dir: String, kind: String, barding: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(2.5).timeout
	Sim.sync()
	var p: SimEntity = Sim.player
	var w = main.hud.windows_script
	var shot := func(f: String) -> void:
		get_viewport().get_texture().get_image().save_png(dir.path_join(f))
	Sim.mvp_award("ancestral_boar", [p.id], {"scroll": true, "super": false, "cosmetic": true, "card": true})
	await get_tree().create_timer(0.8).timeout
	shot.call("a_award.png")
	main.hud.mvp_ui._close_award()
	main.hud.mvp_ui.open_chest("mvp_chest_0")
	await get_tree().create_timer(0.6).timeout
	shot.call("b_chest.png")
	main.hud.mvp_ui._close_chest()
	# loja: lutas e insígnias de exemplo
	p.mvp_coins = 74
	p.mvp_fights = {"ancestral_boar": Balance.MVP_MOUNT_FIGHTS, "ancient_elk": 2}
	main.hud.npc_ui.open("hunt_city_aldara")
	main.hud.npc_ui.mode = "hunt"
	main.hud.npc_ui._rebuild()
	await get_tree().create_timer(0.6).timeout
	shot.call("c_shop.png")
	main.hud.npc_ui.close()
	# pergaminho no ferreiro: peito em +2
	var sl: int = ItemDef.Slot.BODY
	var body: ItemDef = p.equipment.get(sl)
	if body:
		p.equipment[sl] = GameData.plus_item(RefinePanel.base_of(body), 2)
		p.add_item(Balance.MVP_SCROLL, 2)
		var smith := ""
		for n in Sim.maps[p.map_id]["def"].npcs:
			if n["role"] == "smith" and smith == "":
				smith = n["id"]
		main.hud.npc_ui.open(smith)
		main.hud.npc_ui.mode = "enhance"
		main.hud.npc_ui.refine_panel.select(p.equipment[sl].id, sl)
		main.hud.npc_ui._rebuild()
		await get_tree().create_timer(0.6).timeout
		shot.call("d_refine.png")
		main.hud.npc_ui.close()
	# aba Montaria
	var boss := str(Balance.MOUNT_KINDS.get(kind, {}).get("mvp", ""))
	for key in MvpSystem.cosmetics_of(boss):
		MvpSystem.grant_cosmetic(Sim, p, key)
	MvpSystem.grant_cosmetic(Sim, p, "barding:" + barding)
	Sim.set_mount_look(p, kind, 1, barding)
	p.mounted = true
	w._char_tab = "mount"
	w.toggle("character")
	await get_tree().create_timer(1.5).timeout
	shot.call("e_mount_tab.png")
	var cwin: Dictionary = w.wins.get("character", {})
	if cwin.has("scroll"):                 # listas de Cor e Armadura (embaixo da prévia)
		(cwin["scroll"] as ScrollContainer).scroll_vertical = 100000
		await get_tree().create_timer(0.4).timeout
		shot.call("e2_mount_tab_lists.png")
	w.close_all()
	main.camera.distance = 9.0
	await get_tree().create_timer(1.2).timeout
	shot.call("f_mounted.png")
	print("MVP_SHOT ok coins=%d kind=%s dye=%d barding=%s model=%s cosmetics=%s" % [p.mvp_coins, p.mount_kind, p.mount_dye, p.mount_barding, MountLook.model_of(p.mount_kind), p.mount_cosmetics.keys()])
	get_tree().quit()

## --auto_potion_shot=<pasta>: liga Vida (F1) e Elixir (F3) com poções na barra, abre o Esc na aba Auto-poção
## (<pasta>/auto_tab.png) e fecha para a barra com o "A" (<pasta>/auto_bar.png + recorte auto_bar_crop.png).
func _auto_potion_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(2.5).timeout
	Sim.sync()
	var p: SimEntity = Sim.player
	for it in ["potion_hp_s", "potion_mp_s", "elixir_might"]:
		p.add_item(it, 5)
	p.potion_slots = ["potion_hp_s", "potion_mp_s", "elixir_might"] as Array[String]
	Sim.set_auto_potion(p, {"hp_on": true, "hp_pct": 45, "elx_on": true})
	await get_tree().create_timer(0.5).timeout
	main.hud.open_game_menu()
	var sps: Array = main.hud.game_menu.find_children("*", "SettingsPanel", true, false)
	(sps[0] as SettingsPanel).show_tab(SettingsPanel.TAB_AUTO)
	await get_tree().create_timer(0.5).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("auto_tab.png"))
	main.hud.close_game_menu()
	await get_tree().create_timer(0.5).timeout
	var img := get_viewport().get_texture().get_image()
	img.save_png(dir.path_join("auto_bar.png"))
	var r: Rect2 = main.hud.action_bar.get_global_rect()
	var k := Vector2(img.get_size()) / get_viewport().get_visible_rect().size     # janela esticada: rect lógico -> pixels
	img.get_region(Rect2i(r.position * k, r.size * k)).save_png(dir.path_join("auto_bar_crop.png"))
	print("AUTO_POTION_SHOT ok ", ItemSystem.auto_potion_config(p))
	get_tree().quit()

## --ult_shot=<pasta>: estados da moldura do R (GDD ultimates-lv40 §8): travada (nível 35), vazia, meia, cheia, na trava
## depois de soltar; recorte da barra em <pasta>/ult_<estado>.png e a tela inteira da cheia e da Chuva de Meteoros caindo.
## Use com `-- --autostart=elementalist --ascend --level=40 --build_i=0` (a 1ª build do Elementalista é o Fogo).
func _ult_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(2.5).timeout
	var p: SimEntity = Sim.player
	var states := [["travada", 35, 0.0, false], ["vazia", 40, 0.0, false], ["meia", 40, 0.5, false], ["cheia", 40, 1.0, false], ["trava", 40, 0.35, true]]
	for st in states:
		Sim.sync()
		p.level = int(st[1])
		UltimateSystem.refresh(Sim, p)
		for f in range(24):                         # segura o estado (o medidor esvaziaria fora de luta)
			Sim.sync()
			p.ult_charge = Balance.ULT_MAX * float(st[2])
			p.ult_combat_t = Sim.time - Balance.ULT_COMBAT_WINDOW - 0.5
			p.ult_gap_until = Sim.time + 12.0 if st[3] else 0.0
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		var k := Vector2(img.get_size()) / get_viewport().get_visible_rect().size      # janela maior que a tela lógica
		var g: Rect2 = main.hud.action_bar.ult.get_global_rect().grow(40)
		var r := Rect2(g.position * k, g.size * k)
		r = r.intersection(Rect2(Vector2.ZERO, Vector2(img.get_size())))
		img.get_region(Rect2i(r)).save_png(dir.path_join("ult_%s.png" % st[0]))
		if st[0] == "cheia":
			img.save_png(dir.path_join("ult_tela_cheia.png"))
		print("ULT_SHOT %s carga=%.0f trava=%s" % [st[0], p.ult_charge, Sim.ultimate_lock(p)])
	# a Chuva de Meteoros caindo (o R de verdade, com monstros por perto)
	Sim.sync()
	p.ult_gap_until = 0.0
	p.ult_charge = Balance.ULT_MAX
	var at := p.position + p.forward() * 3.0
	for i in range(3):
		var mob: SimEntity = Sim.spawn_monster(GameData.monsters["golem"], p.map_id, at + Vector3(float(i) * 2.0 - 2.0, 0, 1.5))
		mob.brain = null
		mob.hp = 1.0e6
	var cmd := InputCommand.new()
	cmd.ultimate = true
	cmd.aim = at
	Sim.set_player_command(cmd)
	await get_tree().create_timer(2.2).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("ult_chuva.png"))
	print("ULT_SHOT chuva tempestades=%d" % StormSystem.storms_of(Sim, p).size())
	get_tree().quit()

## --elem_shot=<pasta>: corpo do elemental por estágio (EntityView.elem_model): chama cada forma no Básico, Maior e Ancestral
## ao lado do mago e grava o recorte do meio da tela em <pasta>/elem_<forma>_<estágio>.png.
## Use com `-- --autostart=elementalist --ascend --level=40`.
func _elem_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	Sim.sync()
	if DevArgs.flag("--level"):          # o Ancestral só existe no 40 (ElementalSystem.stage_of); sem isso a foto fica no 35 do --ascend
		Sim.player.level = maxi(Sim.player.level, int(DevArgs.value("--level")))
	ModelCache.warm(Sim.map_entities(Sim.player.map_id))     # nível posto à mão não emite Events.level_up (o gancho do main)
	await get_tree().create_timer(2.5).timeout
	var p: SimEntity = Sim.player
	for stage in range(Balance.ELEM_STAGE_XP.size()):
		for form: String in SkillsCatalog.ELEM_FORMS:
			Sim.sync()
			p.elem_stage = stage
			var mpath := "res://assets/models/%s.glb" % EntityView.elem_model(GameData.monsters[SkillsCatalog.ELEM_FORM_MONSTER[form]].model, stage)
			var cached := ResourceLoader.has_cached(mpath)     # pré-carregado (ModelCache.elem_paths)? senão o boneco lê o disco
			var tl := Time.get_ticks_usec()
			var _res := load(mpath)                             # o mesmo load() que o EntityView faria: o custo na thread principal
			var load_ms := (Time.get_ticks_usec() - tl) / 1000.0
			var sm := ElementalSystem.summon(Sim, p, form, 1.0, p.position + Vector3(1.8, 0, 0.6))
			sm.brain = null
			sm.facing = 0.0
			var worst := 0.0                                    # pior quadro logo depois de chamar (o boneco nasce num deles)
			var tf := Time.get_ticks_usec()
			for _i in range(4):
				await get_tree().process_frame
				var now := Time.get_ticks_usec()
				worst = maxf(worst, (now - tf) / 1000.0)
				tf = now
			await get_tree().create_timer(0.8).timeout
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var sz := Vector2i(img.get_size())
			img.get_region(Rect2i(sz.x / 2 - sz.x / 5, sz.y / 2 - sz.y / 4, sz.x * 2 / 5, sz.y / 2)).save_png(dir.path_join("elem_%s_%d.png" % [form, stage + 1]))
			var v: EntityView = main.views.get(sm.id)
			print("ELEM_SHOT %s estágio=%d nome=%s modelo=%s escala=%.2f cache=%s load_ms=%.1f pior_quadro_ms=%.1f" % [form, stage + 1, sm.name, v.model_name_shown if v else "?", sm.scale, cached, load_ms, worst])
	get_tree().quit()

func _demo_shot() -> void:
	await get_tree().create_timer(2.0).timeout
	if _shot_path != "":
		get_viewport().get_texture().get_image().save_png(_shot_path)
	get_tree().quit()

func _map_shot(path: String) -> void:
	await get_tree().create_timer(2.0).timeout
	main.hud.toggle_world_map()
	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("MAP_SHOT ", path)
	get_tree().quit()

func _perf_run() -> void:
	await get_tree().create_timer(1.0).timeout
	if DevArgs.flag("--perf_map") and Sim.player:     # medir dentro de outro mapa (ex.: --perf_map=dg_catacumbas)
		var pm := DevArgs.value("--perf_map")
		Sim._change_map(Sim.player, pm, GameData.maps[pm].spawn_point)
		Sim._process_map_changes()
	if DevArgs.flag("--perf_at") and Sim.player:      # medir num ponto do mapa (ex.: --perf_at=80,14)
		var xz := DevArgs.value("--perf_at").split(",")
		Sim.player.position = Vector3(float(xz[0]), 0, float(xz[1]))
	if DevArgs.flag("--perf_raid") and Sim.player:    # pior caso da investida: --perf_raid=<retomadas>, leva do norte na muralha + surtida
		perf_force_raid(int(DevArgs.value("--perf_raid")))
	if DevArgs.flag("--shadow_max"):                   # experimento: alcance da sombra do sol (m) e divisão das cascatas
		for l in main.map_node.find_children("*", "DirectionalLight3D", true, false):
			l.directional_shadow_max_distance = float(DevArgs.value("--shadow_max"))
			if DevArgs.flag("--shadow_split"):
				l.directional_shadow_split_1 = float(DevArgs.value("--shadow_split"))
	if DevArgs.has("--no_prop_shadow"):                # experimento: props do mapa sem sombra
		for g in main.map_node.find_children("*", "GeometryInstance3D", true, false):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if DevArgs.has("--hide_minimap"):                  # experimento: custo do minimapa (2D)
		main.hud.minimap.visible = false
	if DevArgs.flag("--hide_props"):                   # experimento: some com props por nome (ex.: --hide_props=prop_rock,prop_bush)
		var pre := DevArgs.value("--hide_props").split(",")
		for mi in main.map_node.find_children("*", "MeshInstance3D", true, false):
			for p in pre:
				if str(mi.name).begins_with(p):
					mi.visible = false
	# espera assentar: spawners do mapa cheios (1º enchimento) e a fila de bonecos de perto vazia por 1 s; teto 15 s
	var st0 := Time.get_ticks_usec()
	var calm := 0.0
	var settle := 0.0
	while true:
		await get_tree().process_frame
		settle = (Time.get_ticks_usec() - st0) / 1_000_000.0
		var ok: bool = settle >= 2.5 and _perf_primed() and main.views_pending_near() == 0
		calm = calm + get_process_delta_time() if ok else 0.0
		if calm >= 1.0 or settle >= 15.0:
			break
	print("PERF settle_s=%.1f primed=%s views_queued=%d (perto=%d) map_build_ms=%.0f" % [settle, str(_perf_primed()), main.view_queue.size(), main.views_pending_near(), main.map_build_ms])
	Sim.profile = true
	Sim.prof.clear()
	if get_tree().physics_frame.is_connected(Sim.sync):     # mede cada espera do Sim.sync no passo de física (thread + Events.flush)
		get_tree().physics_frame.disconnect(Sim.sync)
		get_tree().physics_frame.connect(_perf_sync_step)
	_sync_worst = 0.0; _sync_sum = 0.0; _sync_n = 0
	if DevArgs.has("--test_no_anim"):
		for v in main.views.values():
			for a in v.find_children("*", "AnimationMixer", true, false):
				a.process_mode = Node.PROCESS_MODE_DISABLED
	if DevArgs.has("--test_no_labels") or DevArgs.has("--test_no_shadow"):
		for v in main.views.values():
			for g in v.find_children("*", "GeometryInstance3D", true, false):
				if g is Label3D and DevArgs.has("--test_no_labels"):
					g.visible = false
				elif DevArgs.has("--test_no_shadow"):
					g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var ticks0 := Sim.tick_count
	EntityView.prof_us = 0.0
	var frames := 0
	var t0 := Time.get_ticks_usec()
	var sim_us := 0.0
	var draws := 0.0
	var tick_sum := 0.0
	var proc_us := 0.0
	var gpu_sum := 0.0
	var rcpu_sum := 0.0
	while Time.get_ticks_usec() - t0 < 5_000_000:
		await get_tree().process_frame
		frames += 1
		tick_sum += Sim.tick_usec
		draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		sim_us += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1_000_000.0
		proc_us += Performance.get_monitor(Performance.TIME_PROCESS) * 1_000_000.0
		gpu_sum += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
		rcpu_sum += RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid())
	var secs := (Time.get_ticks_usec() - t0) / 1_000_000.0
	print("PERF sim_tick_ms=%.2f away=%d ticks_per_frame=%.2f" % [tick_sum / frames / 1000.0, Sim.away_every, float(Sim.tick_count - ticks0) / frames])
	print("PERF sync_step avg_ms=%.2f worst_ms=%.2f steps=%d (espera do Sim.sync + Events.flush por passo de física)" % [_sync_sum / maxi(1, _sync_n), _sync_worst, _sync_n])
	print("PERF views_script_ms=%.2f per_frame (%d bonecos visíveis)" % [EntityView.prof_us / frames / 1000.0, main.views.values().filter(func(v): return v.visible).size()])
	var nt := maxi(1, Sim.tick_count - ticks0)
	var keys: Array = Sim.prof.keys()
	keys.sort_custom(func(a, b): return Sim.prof[a] > Sim.prof[b])
	for k in keys:
		print("PERF   %-24s %.3f ms/tick" % [k, Sim.prof[k] / nt / 1000.0])
	var counts := {}
	for mid in Sim.maps:
		for e in Sim.maps[mid]["entities"]:
			var key: String = "%s:%s" % [mid, SimEntity.Kind.keys()[e.kind]]
			counts[key] = int(counts.get(key, 0)) + 1
	print("PERF entities ", counts)
	var merged := 0
	var msurf := 0
	var vis_src := 0
	for v in main.views.values():
		if not v.visible or v.kit == null:
			continue
		for mi in v.kit.find_children("*", "MeshInstance3D", true, false):
			if mi.name == "KitMerged":
				merged += 1
				msurf += mi.mesh.get_surface_count() if mi.mesh else 0
			elif mi.visible and mi.name != "WeaponTrail":
				vis_src += 1
	print("PERF kits merged=%d surfaces=%d visible_unmerged_pieces=%d" % [merged, msurf, vis_src])
	var esurf := {}                      # superfícies desenhadas dos bonecos visíveis por tipo de malha (cada uma: cor + contorno + sombras)
	for v in main.views.values():
		if not v.visible:
			continue
		for mi in v.find_children("*", "MeshInstance3D", true, false):
			if mi.is_visible_in_tree() and mi.mesh:
				var k := str(mi.name) if str(mi.name) in ["KitMerged", "RigidMerged", "SkinMerged"] else "outros"
				esurf[k] = int(esurf.get(k, 0)) + mi.mesh.get_surface_count()
	print("PERF entity_surfaces ", esurf)
	# triângulos por grupo de malha (prefixo do nome) e por dono: mapa x bonecos
	var tri := {}
	var cnt := {}
	for mi in get_tree().root.find_children("*", "MeshInstance3D", true, false):
		if not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		var n := 0
		for si in range(mi.mesh.get_surface_count()):
			var arr: Array = mi.mesh.surface_get_arrays(si)
			n += (arr[Mesh.ARRAY_INDEX].size() if arr[Mesh.ARRAY_INDEX] != null else arr[Mesh.ARRAY_VERTEX].size()) / 3
		var key: String = String(mi.name).rstrip("0123456789._").left(28)
		var p_node: Node = mi
		var owner_kind := "?"
		while p_node:
			if p_node is EntityView:
				owner_kind = "entity"
				break
			p_node = p_node.get_parent()
		if owner_kind == "entity":
			key = "ENTITY"
		tri[key] = int(tri.get(key, 0)) + n
		cnt[key] = int(cnt.get(key, 0)) + 1
	var tk: Array = tri.keys()
	tk.sort_custom(func(a, b): return tri[a] > tri[b])
	for k in tk.slice(0, 18):
		print("PERF   tri %-28s %8d  (%d malhas)" % [k, tri[k], cnt[k]])
	print("PERF avg process_ms=%.2f physics_max1s_ms=%.2f gpu_ms=%.2f render_cpu_ms=%.2f" % [proc_us / frames / 1000.0, sim_us / frames / 1000.0, gpu_sum / frames, rcpu_sum / frames])
	print("PERF process_ms=%.2f phys_objects=%d pairs=%d islands=%d gpu_ms=%.2f cpu_ms=%.2f prims=%d" % [Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS), Performance.get_monitor(Performance.PHYSICS_3D_COLLISION_PAIRS),
		Performance.get_monitor(Performance.PHYSICS_3D_ISLAND_COUNT), RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()),
		RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	var vp_rid := get_viewport().get_viewport_rid()      # último quadro, só a passada de cor (sem sombras): objetos e draws
	print("PERF canvas_pass objects=%d draws=%d" % [
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	print("PERF visible_pass objects=%d draws=%d prims=%d | shadow_pass objects=%d draws=%d" % [
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
		RenderingServer.viewport_get_render_info(vp_rid, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	print("PERF fps=%.1f frame_ms=%.2f draws=%.0f nodes=%d objects=%d mem_mb=%.0f physics_max1s_ms=%.2f prune=%s" % [frames / secs, secs * 1000.0 / frames,
		draws / frames, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_COUNT),
		Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, sim_us / frames / 1000.0, str(KitModel.prune)])
	get_tree().quit()

## --zone_shot: entra no mapa `to` como por um portal; foto com a tela no meio da troca, foto depois que ela some.
func _zone_shot(dir: String, to: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(1.5).timeout
	var from := Sim.player.map_id
	Sim._change_map(Sim.player, to, GameData.maps[to].spawn_point)
	Sim._process_map_changes()
	await RenderingServer.frame_post_draw                  # 1º quadro com a tela (a montagem vem no seguinte)
	get_viewport().get_texture().get_image().save_png(dir.path_join("zone_mid.png"))
	var arriving: bool = Sim.player.arrive_left > 0.0 and main.zone_busy
	while main.zone_busy:
		await get_tree().process_frame
	await get_tree().create_timer(1.2).timeout             # a tela some (HOLD_S + FADE_S)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join("zone_after.png"))
	print("ZONE_SHOT %s->%s screen_ms=%.0f build_ms=%.0f chegando_no_meio=%s chegando_depois=%s" % [from, to, main.zone_screen_ms,
		main.map_build_ms, str(arriving), str(Sim.player.arrive_left > 0.0)])
	get_tree().quit()

## --perf_raid / --bench siege: a maior leva da investida do mapa do jogador, já nos portões, e o jogador junto.
## `reclaimed` = retomadas forçadas (pior caso das rotas). Devolve quantos invasores saíram.
func perf_force_raid(reclaimed: int) -> int:
	var m: Dictionary = Sim.maps[Sim.player.map_id]
	var def: MapDef = m["def"]
	RaidSystem.state(m)["force_reclaimed"] = reclaimed
	var ri := 0
	for i in RaidSystem.routes(def).size():
		if RaidSystem.route_def(def, i).get("side", "") in ["bones", "cerco_ghoul"]:
			ri = i
	if SiegeSystem.managed(def):                 # Cerco Vivo: a maior leva (grande, p2) com todos os escalões de uma vez
		SiegeSystem.state(m)["hold"] = true
		if not Sim.player.quests_completed.has("dw_gates") and def.id == "field_ruins":
			Sim.player.quests_completed.append("dw_gates")
		RaidSystem.state(m, ri)["n"] = int(SiegeSystem.big_nth(Sim, m, 3)) - 1
	var ids := RaidSystem.start_raid(Sim, m, ri)
	var rst := RaidSystem.state(m, ri)
	while not (rst.get("pending", []) as Array).is_empty():
		RaidSystem._release(Sim, m, rst, ri, true)           # _release já soma em rst["ids"] (o mesmo Array de `ids`)
	var gate := RaidSystem.gate_point(def, ri)
	for id in ids:
		Sim.entities[id].position = Sim.random_walkable(def, gate * 1.25, 8.0)
	Sim.player.position = gate * 0.9
	print("PERF raid=%d invasores" % ids.size())
	return ids.size()

## --perf: todos os spawners ativos do mapa do jogador já encheram a 1ª vez.
func _perf_primed() -> bool:
	if Sim.player == null:
		return true
	for sp in Sim.maps[Sim.player.map_id]["spawners"]:
		if not sp.get("primed", false) and WorldState.active(Sim, sp["def"]):
			return false
	return true

var _sync_worst := 0.0
var _sync_sum := 0.0
var _sync_n := 0
## --perf: Sim.sync do passo de física, cronometrado (physics_ms do Godot é o PIOR passo de cada segundo).
func _perf_sync_step() -> void:
	var t := Time.get_ticks_usec()
	Sim.sync()
	var ms := (Time.get_ticks_usec() - t) / 1000.0
	_sync_worst = maxf(_sync_worst, ms)
	_sync_sum += ms
	_sync_n += 1

## Confere o arrastar e soltar: capacete da bolsa no slot da cabeça, depois de volta para a bolsa; anel no 2º slot.
func _fake_drag(from: Control, to: Control) -> void:
	var vp := get_viewport()
	var a := from.get_global_transform_with_canvas() * Vector2(minf(40.0, from.size.x * 0.5), minf(12.0, from.size.y * 0.5))
	var b := to.get_global_transform_with_canvas() * (to.size * 0.5)
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.position = a; ev.global_position = a
	vp.push_input(ev, true)
	for k in range(1, 13):
		var mv := InputEventMouseMotion.new()
		mv.button_mask = MOUSE_BUTTON_MASK_LEFT
		mv.position = a.lerp(b, k / 12.0); mv.global_position = mv.position
		mv.relative = (b - a) / 12.0
		vp.push_input(mv, true)
		await get_tree().process_frame
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.pressed = false
	up.position = b; up.global_position = b
	vp.push_input(up, true)
	await get_tree().process_frame

func _hotbar_drag_check() -> void:
	var w = main.hud.windows_script
	var p := Sim.player
	p.add_item("potion_hp_m", 3)
	Sim.set_potion_slot(p, 2, "")
	w.close_all()
	w.toggle("inventory")
	await get_tree().process_frame
	await get_tree().process_frame
	var cell: Control = w.drag_sources.get("potion_hp_m")
	if cell:
		await _fake_drag(cell, main.hud.potion_slots[2]["root"])
	print("HOTBAR_DRAG potion F3=%s ok=%s" % [p.potion_slots[2], p.potion_slots[2] == "potion_hp_m"])
	w.close_all()
	var sid := ""
	for s in p.class_def.skill_ids:
		if p.knows(s) and p.slot_of(s) != 5 and not GameData.skills[s].ascension:
			sid = s
			break
	if sid != "":
		w._book_tab = GameData.skills[sid].build if GameData.skills[sid].build != "" else "geral"     # janela J na aba da skill
	w.toggle("book")
	await get_tree().process_frame
	await get_tree().process_frame
	var card: Control = w.drag_sources.get(sid)
	if card:
		await _fake_drag(card, w.drag_sources["bar_5"])      # barra da própria janela J (o HUD fica atrás dela)
	var got5: String = p.skills[5].id if p.skills.size() > 5 and p.skills[5] else ""
	print("HOTBAR_DRAG skill K-bar %s slot6=%s ok=%s" % [sid, got5, got5 == sid and sid != ""])
	w.close_all()
	await get_tree().process_frame
	await _fake_drag(main.hud.skill_slots[5]["root"], main.hud.skill_slots[0]["root"])     # HUD 6 -> 1: troca
	var got0: String = p.skills[0].id if p.skills[0] else ""
	print("HOTBAR_DRAG hud 6->1 slot1=%s ok=%s" % [got0, got0 == sid])
	await _hotbar_clear_check()

## Playtest 2026-11-16 ("com a bolsa/ficha aberta, o botão esquerdo ataca"). Eventos pelo Input de verdade
## (Input.parse_input_event atualiza Input.is_action_pressed, como o mouse; push_input não), segurando o botão
## alguns passos e contando os comandos do controle com ataque/bloqueio. Imprime UI_CLICK <alvo> ... ok=.
func _ui_click_check() -> void:
	var w = main.hud.windows_script
	var pc: PlayerController = main.controller
	w.close_all()
	w.toggle("inventory")
	w.toggle("character")
	await get_tree().process_frame
	await get_tree().process_frame
	var vp_size := get_viewport().get_visible_rect().size
	var world_at := vp_size * Vector2(0.5, 0.3)          # céu/chão no meio da tela, fora das janelas
	var spots := []
	for wn in ["inventory", "character"]:
		var pnl: Control = w.wins[wn]["panel"]
		spots.append([wn + "_titulo", pnl.get_global_transform_with_canvas() * Vector2(pnl.size.x * 0.4, 12.0)])
		spots.append([wn + "_corpo", pnl.get_global_transform_with_canvas() * Vector2(pnl.size.x * 0.5, pnl.size.y - 14.0)])
	var bar: Control = main.hud.skill_slots[0]["root"]
	spots.append(["barra_1", bar.get_global_transform_with_canvas() * (bar.size * 0.5)])
	var all_ok := true
	for sp in spots:
		var at: Vector2 = sp[1]
		var hov := await _ui_hold(at, at, MOUSE_BUTTON_LEFT)
		var ok: bool = hov[0] == 0 and hov[1] != ""
		all_ok = all_ok and ok
		print("UI_CLICK %s LMB attack_ticks=%d hovered=%s ok=%s" % [sp[0], hov[0], hov[1], ok])
		if not str(sp[0]).begins_with("barra"):      # RMB num slot da barra esvazia o slot (comportamento da barra)
			var hb := await _ui_hold(at, at, MOUSE_BUTTON_RIGHT)
			var okb: bool = hb[0] == 0
			all_ok = all_ok and okb
			print("UI_CLICK %s RMB block_ticks=%d ok=%s" % [sp[0], hb[0], okb])
	var hw := await _ui_hold(world_at, world_at, MOUSE_BUTTON_LEFT)
	print("UI_CLICK mundo LMB attack_ticks=%d hovered=%s ok=%s" % [hw[0], hw[1], hw[0] > 0])
	all_ok = all_ok and hw[0] > 0 and hw[1] == ""
	var hr := await _ui_hold(world_at, world_at, MOUSE_BUTTON_RIGHT)
	print("UI_CLICK mundo RMB block_ticks=%d ok=%s" % [hr[0], hr[0] > 0])
	all_ok = all_ok and hr[0] > 0
	# segurou no mundo e passou por cima da bolsa: continua (o aperto decide); soltar sobre a janela encerra
	var bag_at: Vector2 = spots[1][1]
	var hm := await _ui_hold(world_at, bag_at, MOUSE_BUTTON_LEFT)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var after_release: bool = pc.last_cmd != null and pc.last_cmd.attack
	print("UI_CLICK mundo->bolsa LMB attack_ticks=%d solto_na_janela_ataca=%s ok=%s" % [hm[0], after_release, hm[0] > 0 and not after_release])
	all_ok = all_ok and hm[0] > 0 and not after_release
	# arrastar da bolsa e soltar no mundo: nenhum golpe no caminho nem ao soltar
	var hd := await _ui_hold(bag_at, world_at, MOUSE_BUTTON_LEFT)
	await get_tree().physics_frame
	var drag_after: bool = pc.last_cmd != null and pc.last_cmd.attack
	print("UI_CLICK bolsa->mundo LMB attack_ticks=%d solto_no_mundo_ataca=%s ok=%s" % [hd[0], drag_after, hd[0] == 0 and not drag_after])
	all_ok = all_ok and hd[0] == 0 and not drag_after
	print("UI_CLICK all ok=%s" % all_ok)

## Aperta `button` em `from` (coordenadas da viewport), arrasta até `to` e segura ~10 passos de física, solta em `to`.
## Devolve [passos com ataque (LMB) ou bloqueio (RMB) no comando do controle, controle sob o mouse no aperto ("" = mundo)].
func _ui_hold(from: Vector2, to: Vector2, button: MouseButton) -> Array:
	var pc: PlayerController = main.controller
	var xf := get_viewport().get_screen_transform()       # viewport -> janela (o Input recebe coordenadas da janela)
	Input.warp_mouse(xf * from)
	var mv0 := InputEventMouseMotion.new()
	mv0.position = xf * from; mv0.global_position = mv0.position
	Input.parse_input_event(mv0)
	await get_tree().process_frame
	await get_tree().process_frame
	var hc := get_viewport().gui_get_hovered_control()
	var hovered := "" if hc == null else str(hc.get_class())
	var mask := MOUSE_BUTTON_MASK_LEFT if button == MOUSE_BUTTON_LEFT else MOUSE_BUTTON_MASK_RIGHT
	var ev := InputEventMouseButton.new()
	ev.button_index = button
	ev.button_mask = mask
	ev.pressed = true
	ev.position = xf * from; ev.global_position = ev.position
	Input.parse_input_event(ev)
	var ticks := 0
	for k in range(12):
		var p: Vector2 = from.lerp(to, minf(1.0, k / 6.0))
		var mv := InputEventMouseMotion.new()
		mv.button_mask = mask
		mv.position = xf * p; mv.global_position = mv.position
		mv.relative = (to - from) / 6.0 if k <= 6 else Vector2.ZERO
		Input.parse_input_event(mv)
		await get_tree().physics_frame
		await get_tree().process_frame
		if pc.last_cmd and ((button == MOUSE_BUTTON_LEFT and pc.last_cmd.attack) or (button == MOUSE_BUTTON_RIGHT and pc.last_cmd.block)):
			ticks += 1
	var up := InputEventMouseButton.new()
	up.button_index = button
	up.pressed = false
	up.position = xf * to; up.global_position = up.position
	Input.parse_input_event(up)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame
	return [ticks, hovered]

## Relato do Lanceiro (2026-11-16): skill de arco presa na barra. --lancer = Ranger nível 20 da build Lanceiro com lança;
## botão direito num slot do HUD esvazia, skill da janela K por cima de uma de arco a troca, arrastar para fora da barra tira.
func _hotbar_clear_check() -> void:
	var w = main.hud.windows_script
	var p := Sim.player
	if DevArgs.has("--lancer") and p.class_def.id == "ranger":
		p.level = 20
		p.build_id = "lanceiro"
		ProgressionSystem.bot_spend(Sim, p, true)
		p.build_id = ""
		for iid in GameData.items:
			var it: ItemDef = GameData.items[iid]
			if it.weapon_type == "spear" and it.level_req <= p.level and it.base_id == "":
				p.equipment[it.slot] = it
				break
		var lan: Array = p.class_def.build_by_id("lanceiro").get("skills", [])
		var k := 2
		for i in range(Balance.SKILL_SLOTS):
			p.skills[i] = null
		p.skills[0] = GameData.skills["ran_power_shot"]     # o começo do Ranger: 2 de arco + 4 de lança
		p.skills[1] = GameData.skills["ran_disengage"]
		for sid in lan:
			if k < Balance.SKILL_SLOTS and p.knows(sid) and p.slot_of(sid) < 0:
				p.skills[k] = GameData.skills[sid]
				k += 1
		p.recompute_stats()
		Events.equipment_changed.emit(p.id)
		await get_tree().process_frame
	print("HOTBAR_CLEAR bar=%s" % [p.skills.slice(0, Balance.SKILL_SLOTS).map(func(s): return s.id if s else "")])
	var vp := get_viewport()
	var at: Vector2 = main.hud.skill_slots[0]["root"].get_global_transform_with_canvas() * (main.hud.skill_slots[0]["root"].size * 0.5)
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_RIGHT
	ev.pressed = true
	ev.position = at; ev.global_position = at
	vp.push_input(ev, true)
	var up: InputEventMouseButton = ev.duplicate()
	up.pressed = false
	vp.push_input(up, true)
	await get_tree().process_frame
	print("HOTBAR_CLEAR right-click slot1 empty=%s ok=%s" % [p.skills[0] == null, p.skills[0] == null])
	var spare := ""
	for s in p.class_def.skill_ids:
		if p.knows(s) and p.slot_of(s) < 0 and not GameData.skills[s].ascension and (spare == "" or p.stats.meets(GameData.skills[s].requires)):
			spare = s          # de preferência uma que a arma na mão permite
			if p.stats.meets(GameData.skills[s].requires):
				break
	var bow_at := -1
	for i in range(Balance.SKILL_SLOTS):
		if p.skills[i] and p.skills[i].id != spare and not p.stats.meets(p.skills[i].requires):
			bow_at = i
			break
	bow_at = bow_at if bow_at >= 0 else 1
	var was: String = p.skills[bow_at].id if p.skills[bow_at] else ""
	if spare != "":
		w._book_tab = GameData.skills[spare].build if GameData.skills[spare].build != "" else "geral"     # janela J na aba da skill
	w.toggle("book")
	await get_tree().process_frame
	await get_tree().process_frame
	var card: Control = w.drag_sources.get(spare)
	if card:
		await _fake_drag(card, w.drag_sources["bar_%d" % bow_at])
	var now: String = p.skills[bow_at].id if p.skills[bow_at] else ""
	print("HOTBAR_CLEAR K %s over %s slot%d=%s ok=%s" % [spare, was, bow_at + 1, now, now == spare and spare != "" and p.slot_of(was) < 0])
	w.close_all()
	await get_tree().process_frame
	var gone: String = p.skills[2].id if p.skills[2] else ""
	var hud_root: Control = main.hud.skill_slots[2]["root"]
	var off := Control.new()             # alvo do arrasto: um ponto no meio da tela, longe da barra
	off.size = Vector2(4, 4)
	off.position = get_viewport().get_visible_rect().size * Vector2(0.5, 0.35)
	main.hud.add_child(off)
	await get_tree().process_frame
	await _fake_drag(hud_root, off)
	off.queue_free()
	print("HOTBAR_CLEAR drag-off %s slot3 empty=%s ok=%s" % [gone, p.skills[2] == null, gone != "" and p.skills[2] == null])
	if DevArgs.has("--field"):          # fora da cidade: a troca é recusada e o aviso aparece na tela (foto logo depois)
		var md: MapDef = Sim.maps[p.map_id]["def"]
		for r in [40.0, 60.0, 80.0, 100.0]:
			var spot: Vector3 = md.town_center + Vector3(r, 0, 0)
			if not md.in_hub(spot) and Sim.is_walkable(spot, md):
				p.position = spot
				break
		await get_tree().create_timer(0.5).timeout
		var keep: String = p.skills[3].id if p.skills[3] else ""
		var at3: Vector2 = main.hud.skill_slots[3]["root"].get_global_transform_with_canvas() * (main.hud.skill_slots[3]["root"].size * 0.5)
		var rc := InputEventMouseButton.new()
		rc.button_index = MOUSE_BUTTON_RIGHT
		rc.pressed = true
		rc.position = at3; rc.global_position = at3
		vp.push_input(rc, true)
		await get_tree().process_frame
		print("HOTBAR_CLEAR field right-click kept=%s ok=%s" % [keep, p.skills[3] != null and p.skills[3].id == keep])
	await get_tree().create_timer(0.3).timeout

func _dnd_check() -> void:
	var w = main.hud.windows_script
	var p := Sim.player
	var ok := true
	var head := ""
	var ring := ""
	for iid in p.inventory:
		var it: ItemDef = GameData.items[iid]
		if head == "" and it.slot == ItemDef.Slot.HEAD and Sim.equip_error(p, it) == "":
			head = iid
		if ring == "" and it.slot == ItemDef.Slot.RING and Sim.equip_error(p, it) == "":
			ring = iid
	ok = ok and head != "" and w._can_drop_on_slot(Vector2.ZERO, {"rx_drag": "bag", "item": head}, ItemDef.Slot.HEAD)
	ok = ok and not w._can_drop_on_slot(Vector2.ZERO, {"rx_drag": "bag", "item": head}, ItemDef.Slot.BOOTS)
	w._drop_on_slot(Vector2.ZERO, {"rx_drag": "bag", "item": head}, ItemDef.Slot.HEAD)
	ok = ok and p.equipment.get(ItemDef.Slot.HEAD) != null and p.equipment[ItemDef.Slot.HEAD].id == head
	ok = ok and w._can_drop_on_bag(Vector2.ZERO, {"rx_drag": "slot", "slot": ItemDef.Slot.HEAD})
	w._drop_on_bag(Vector2.ZERO, {"rx_drag": "slot", "slot": ItemDef.Slot.HEAD})
	ok = ok and p.equipment.get(ItemDef.Slot.HEAD) == null and p.has_item(head)
	if ring != "":
		w._drop_on_slot(Vector2.ZERO, {"rx_drag": "bag", "item": ring}, ItemDef.Slot.RING2)
		ok = ok and p.equipment.get(ItemDef.Slot.RING2) != null and p.equipment.get(ItemDef.Slot.RING) == null
	print("DND_CHECK ", "ok" if ok else "FAIL", " head=", head, " ring=", ring)

## Teia: 3 passos de roda (afasta) pelo mesmo _web_input da janela, foto, compra um nó disponível como o clique faz
## (_web_buy reconstrói a janela) e deixa a foto final para o _bag_shot. Relato: "o clique compra, mas as linhas somem".
func _web_click_check(path: String) -> void:
	var ws = main.hud.windows_script
	await get_tree().process_frame
	var view: Control = ws._web_view
	var web: Control = ws._web_node
	for k in int(DevArgs.value("--wheel", "3")):
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_WHEEL_DOWN if not DevArgs.has("--zoom_in") else MOUSE_BUTTON_WHEEL_UP
		ev.pressed = true
		ev.position = view.size * 0.5 + Vector2(140, 90)
		ws._web_input(ev, view, web)
	if DevArgs.flag("--pan"):                 # arrasto (x,y em px) pelo mesmo _web_input: leva a origem da teia para longe
		var pan := Array(DevArgs.value("--pan").split(","))
		ws._web_dragging = true
		var mv := InputEventMouseMotion.new()
		mv.button_mask = MOUSE_BUTTON_MASK_LEFT
		mv.relative = Vector2(float(pan[0]), float(pan[1]))
		ws._web_input(mv, view, web)
		ws._web_dragging = false
	await get_tree().create_timer(0.4).timeout
	get_viewport().get_texture().get_image().save_png(path.get_basename() + "_antes.png")
	var p := Sim.player
	var tr: Dictionary = GameData.trees.get(p.class_def.id, {})
	for nid in tr.get("nodes", {}):
		if not p.tree.has(nid) and Sim.tree_block_reason(p, nid) == "" and tr["nodes"][nid]["kind"] != "pick":
			ws._web_moved = 0.0
			ws._web_buy(p, nid)
			print("WEB_CLICK comprado=%s zoom=%.2f" % [nid, ws._web_zoom])
			break
	await get_tree().create_timer(0.4).timeout
## --mine_pose: linha MINE_POSE com o clipe do jogador e onde está a picareta (conferir sem foto).
func _mine_pose_report() -> void:
	var v = main.views.get(Sim.player.id)
	if v == null or v.kit == null:
		print("MINE_POSE sem boneco")
		return
	var tool: Node3D = v.kit._tool
	var tip := Vector3.ZERO
	if tool:
		var pk := tool.get_node_or_null("Pickaxe") as Node3D
		tip = (pk.global_transform * Vector3(0, 0.45, 0)) if pk else tool.global_position
	print("MINE_POSE clip=%s tool=%s hand=%s head=%s player=%s" % [v.anim.current_animation if v.anim else "-", tool != null and tool.visible,
		tool.global_position if tool else Vector3.ZERO, tip, v.global_position])

## --gems: amostra de engastes e gemas para as fotos (janela C aba Gemas, bancada do Lapidário). Só dev: troca peças sem regra.
func _gem_demo() -> void:
	var p: SimEntity = Sim.player
	var lv := p.level
	for slot in GemSystem.SLOTS:
		var cur: ItemDef = p.equipment.get(slot)
		if cur != null and cur.sockets() >= 2:
			continue
		var best: ItemDef = null
		for iid in GameData.items:
			var it: ItemDef = GameData.items[iid]
			if it.type != ItemDef.Type.EQUIPMENT or it.slot != slot or it.base_id != "" or it.level_req > lv or it.sockets() < 1:
				continue
			if cur != null and slot in [ItemDef.Slot.WEAPON, ItemDef.Slot.OFFHAND] and it.weapon_type != cur.weapon_type:
				continue
			if best == null or it.rarity > best.rarity or (it.rarity == best.rarity and it.level_req > best.level_req):
				best = it
		if best != null:
			p.equipment[slot] = best
	var kinds: Array = GemsCatalog.TYPES.keys()
	var k := 0
	for slot in GemSystem.SLOTS:
		var n := GemSystem.sockets_of(p, slot)
		if n <= 0 or slot == ItemDef.Slot.RING2:
			continue
		var row: Array = []
		for i in n:
			row.append(GemsCatalog.gem_id(kinds[k % kinds.size()], 1 + (k % 4)))
			k += 1
		if n == 1 and slot == ItemDef.Slot.AMULET:
			row.append(GemsCatalog.gem_id("diamond", 4))      # sobra: fica guardada, inativa
		p.gems[slot] = row
	for t in kinds:
		p.add_item(GemsCatalog.rough_id(t, 2), 2)
	p.add_item(GemsCatalog.gem_id("ruby", 2), 3)
	p.add_item(GemsCatalog.gem_id("emerald", 1), 4)
	p.add_item(GemsCatalog.gem_id("topaz", 3), 1)
	p.add_item(GemsCatalog.pick_id(2))
	ProfessionSystem.from_save(p, {"professions": {"mining": {"level": 32, "xp": 40}, "lapidary": {"level": 41, "xp": 90}}})
	p.gold = maxi(p.gold, 8000)
	p.recompute_stats()
	Events.post(&"gems_changed", p.id)
	Events.post(&"equipment_changed", p.id)


func _bag_shot(path: String) -> void:
	var seen := {}
	for iid in GameData.items:
		var it: ItemDef = GameData.items[iid]
		var g := UiKit.item_glyph(it) if it.icon == "" else "own_" + it.icon.get_slice("_", 0)
		if not seen.has(g) and Sim.player.inventory.size() < 40:
			seen[g] = true
			Sim.player.add_item(iid)
	if DevArgs.flag("--quest_demo"):    # N quests ativas no painel (revisar a rolagem: QUEST_ROWS visíveis)
		var want := int(DevArgs.value("--quest_demo"))
		for qid in GameData.quests:
			if Sim.player.quests_active.size() >= want:
				break
			if not GameData.quests[qid].repeatable:
				Sim.player.quests_active[qid] = 0          # direto (sem pré-requisito): só para ver o painel cheio
		main.hud.refresh_quest_tracker()
	if DevArgs.flag("--bags"):          # bolsas vestidas nas vagas: --bags=bag_t3,bag_t0 (ids na ordem das vagas)
		for bid in DevArgs.value("--bags").split(","):
			Sim.player.add_item(bid)
			Sim.equip_bag(Sim.player, bid)
	var wins := ["inventory", "character"]
	if DevArgs.flag("--wins"):          # outras janelas: --wins=skills (com --level=N para um boneco do meio do jogo)
		wins = Array(DevArgs.value("--wins").split(","))
	if DevArgs.flag("--level"):
		var lv := int(DevArgs.value("--level"))
		Sim.player.level = lv
		if Sim.player.build_id == "" and not Sim.player.class_def.builds.is_empty():
			Sim.player.build_id = Sim.player.class_def.builds[int(DevArgs.value("--build_i", "0"))]["id"]
		ProgressionSystem.bot_spend(Sim, Sim.player, true)       # teia gasta como um bot da build (--build_i=N escolhe a build)
		Sim.player.mastery_points += int(DevArgs.value("--spare", "4"))     # sobra para ver nós verdes
		if DevArgs.has("--charge_demo"):    # barra com as skills da build e cargas gastas (1, 2 e 3 usadas): revisar o número e o leque
			_charge_demo(Sim.player)
	if DevArgs.flag("--paragon"):        # Maestria (com --level=60 --wins=paragon): --paragon=N níveis, --paragon_tab=attack|..., --paragon_spend
		Sim.player.recompute_stats()
		ParagonSystem.dev_grant(Sim, Sim.player, int(DevArgs.value("--paragon")))
		if DevArgs.flag("--paragon_tab"):
			ParagonUi.tab = DevArgs.value("--paragon_tab")
		if DevArgs.has("--paragon_spend"):     # amostra: alguns pontos gastos (um stat no teto)
			for st in ["atk_pct", "crit", "crit_dmg_pct", "aoe_pct", "attr_FOR", "def_pct", "hp_pct", "cdr"]:
				Sim.paragon_add(Sim.player, st, 50 if st == "atk_pct" else 12)
	if DevArgs.has("--asc") or DevArgs.has("--ascend"):             # ascensão feita (precisa de --level=35+): Elementalista chama o elemental (--elem_stage=N, --elem_xp=N)
		var ap: SimEntity = Sim.player
		_ascend_player()
		if DevArgs.has("--asc_tab"):    # janela K na aba Ascensão (com --wins=skills)
			main.hud.windows_script._skills_tab = "asc"
		if DevArgs.has("--asc_empty"):  # teia de ascensão sem nada comprado (como quem acabou de ascender)
			ProgressionSystem.asc_reset(Sim, ap)
			ap.recompute_stats()
		if DevArgs.has("--titan"):      # Berserker ascendido: machado de 2 mãos nas duas mãos (revisar a linha "Golpe duplo" da ficha C)
			var tid: String = DevArgs.value("--titan") if DevArgs.flag("--titan") else "axe_golem"
			ap.add_item(tid, 2)
			Sim.equip(ap, tid)
			Sim.equip(ap, tid, true)
		ap.elem_stage = int(DevArgs.value("--elem_stage", "0"))
		ap.elem_xp = int(DevArgs.value("--elem_xp", "0"))
		ap.mp = ap.stats.max_mp
		Sim.elem_command(ap, ElementalSystem.default_form(ap), "")
	if DevArgs.has("--status_demo"):     # buffs e debuffs de amostra na barra (revisar ícones e tempos)
		Sim.player.buffs.append({"id": "elixir", "remaining": 44.0, "atk_pct": 20})
		Sim.player.buffs.append({"id": "hunt_xp", "remaining": 1740.0, "keep_death": true, "xp_pct": 25.0})     # Poções de Caça
		Sim.player.buffs.append({"id": "hunt_drop", "remaining": 620.0, "keep_death": true, "drop_pct": 50.0})
		Sim.player.buffs.append({"id": "frost_armor", "remaining": 7.2, "def_pct": 30})
		Sim.player.buffs.append({"id": "juramento", "remaining": 5.0, "stacks": 3})
		Sim.player.debuffs.append({"kind": "dot", "remaining": 3.4, "dps": 0.0, "fire": true, "src": -1})
		Sim.player.debuffs.append({"kind": "dot", "remaining": 8.0, "dps": 0.0, "src": -1})
		Sim.player.debuffs.append({"kind": "slow", "remaining": 2.6, "pct": 30.0})
		Sim.player.debuffs.append({"kind": "curse", "remaining": 75.0, "taken_pct": 0.0, "weaken_pct": 0.0})
	if DevArgs.flag("--roteiro"):        # janela L na aba Roteiro: --roteiro=1_10|10_20|20_30 (com --wins=quests)
		main.hud.windows_script._quests_tab = "roteiro"
		main.hud.windows_script._roteiro_band = DevArgs.value("--roteiro")
	if DevArgs.flag("--char_tab"):       # janela C numa aba: --char_tab=status|sets
		main.hud.windows_script._char_tab = DevArgs.value("--char_tab")
	if DevArgs.flag("--book_tab"):       # janela J numa aba: --book_tab=<build>|geral|asc (com --wins=book)
		main.hud.windows_script._book_tab = DevArgs.value("--book_tab")
	if DevArgs.has("--picks"):           # janela K na aba Talentos (revisar as escolhas)
		main.hud.windows_script._skills_tab = "picks"
	if DevArgs.flag("--web_zoom"):       # teia: zoom e deslocamento iniciais (--web_pan=x,y em px), p.ex. a Fronteira inteira
		main.hud.windows_script._web_zoom = float(DevArgs.value("--web_zoom"))
		var pan := DevArgs.value("--web_pan", "0,0").split(",")
		main.hud.windows_script._web_pan = Vector2(float(pan[0]), float(pan[1]))
	if DevArgs.has("--dnd_check"):      # arrastar e soltar pelos mesmos métodos da janela
		_dnd_check()
	await get_tree().create_timer(0.5).timeout
	for w in wins:
		if w != "":
			main.hud.windows_script.toggle(w)
	if DevArgs.has("--rec_preview"):          # janela K com a prévia do "Recomendado" acesa (introdução dos sistemas)
		main.hud.windows_script._rec_preview()
	if DevArgs.flag("--asc_tip"):             # dica de um nó da teia de ascensão: --asc_tip=<id do nó>, p.ex. berserker_a_x_second_axe
		var ws = main.hud.windows_script
		var an: Dictionary = GameData.asc_trees[Sim.player.class_def.id]["nodes"].get(DevArgs.value("--asc_tip"), {})
		if not an.is_empty():
			ws.show_tip(ws._tree_tip(Sim.player, an, ws._web_owned(Sim.player, an["id"]), Sim.tree_block_reason(Sim.player, an["id"])))
	if DevArgs.has("--hotbar_drag_check"):    # mouse simulado: poção da bolsa -> F3, skill da janela K -> slot 6
		await _hotbar_drag_check()
	if DevArgs.has("--ui_click_check"):       # mouse real (Input.parse_input_event): clique em janela/barra não ataca, no mundo ataca
		await _ui_click_check()
	if DevArgs.has("--web_click_check"):      # teia (janela K): zoom pela roda e compra de um nó; foto antes em <png>_antes.png
		await _web_click_check(path)
	if DevArgs.has("--craft_check"):      # forja aberta e rolada: a rolagem não pode voltar ao topo
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open("smith")
		main.hud.npc_ui.mode = "craft"
		main.hud.npc_ui._rebuild()
		await get_tree().process_frame
		await get_tree().process_frame
		main.hud.npc_ui._scroll.scroll_vertical = 300
		var at0: int = main.hud.npc_ui._scroll.scroll_vertical
		await get_tree().create_timer(4.0).timeout          # bots pegando itens na cidade não mexem na janela
		var at1: int = main.hud.npc_ui._scroll.scroll_vertical
		Sim.player.add_item("iron_ore", 1)                  # item do jogador: reconstrói e mantém a rolagem
		await get_tree().create_timer(0.3).timeout
		print("CRAFT_CHECK start=%d after_bots=%d after_rebuild=%d" % [at0, at1, main.hud.npc_ui._scroll.scroll_vertical])
	if DevArgs.has("--craft_tip") or DevArgs.flag("--craft_tip"):      # forja/caldeirão: mouse sobre o cartão (--craft_tip=<receita>, padrão: 1º amuleto)
		var station := "alchemist" if DevArgs.value("--craft_tip").begins_with("rec_cape") or DevArgs.value("--craft_tip").begins_with("rec_bag") or DevArgs.value("--craft_tip").begins_with("rec_potion") or DevArgs.value("--craft_tip").begins_with("rec_hunt") else "smith"
		main.hud.windows_script.close_all()
		main.hud.npc_ui.force_compact = DevArgs.has("--npc_compact")      # janela estreita: uma coluna
		if DevArgs.has("--craft_mats") and GameData.recipes.has(DevArgs.value("--craft_tip")):     # material para 5 da receita (lote)
			var mr: RecipeDef = GameData.recipes[DevArgs.value("--craft_tip")]
			for k in mr.ingredients:
				if DevArgs.has("--craft_stored"):     # metade guardada no depósito: a linha mostra "(N no depósito)" e o lote conta
					Sim.player.add_item(k, int(mr.ingredients[k]) * 2)
					Sim.player.storage[k] = int(mr.ingredients[k]) * 3
				else:
					Sim.player.add_item(k, int(mr.ingredients[k]) * 5)
			Sim.player.gold = maxi(Sim.player.gold, mr.gold_cost * 5)
			for i in range(Balance.BAG_SLOTS):        # bolsas grandes: a amostra de bolsa cheia não trava o lote
				Sim.player.add_item("bag_t3", 1)
				Sim.equip_bag(Sim.player, "bag_t3", i)
		main.hud.npc_ui.open(station)
		main.hud.npc_ui.mode = "craft"
		var rid := DevArgs.value("--craft_tip")
		if rid != "" and GameData.recipes.has(rid):       # aba da receita + seleção
			var cp: CraftPanel = main.hud.npc_ui.craft_panel
			cp.tab[cp.station()] = CraftPanel.tab_of(GameData.items.get(GameData.recipes[rid].result_item))
			cp.selected[cp.station()] = rid
		main.hud.npc_ui._rebuild()
		await get_tree().process_frame
		await get_tree().process_frame
		if rid == "":
			rid = main.hud.npc_ui.craft_panel.selected.get(main.hud.npc_ui.craft_panel.station(), "")
		var cc: Control = main.hud.npc_ui.craft_cards.get(rid)
		var src: Control = null
		if DevArgs.has("--craft_src"):         # mouse sobre o 1º material que falta: abre o ⓘ "de onde vem"
			for iid in main.hud.npc_ui.craft_panel.mat_rows:
				if src == null or not Sim.player.has_item(iid, 1):
					src = main.hud.npc_ui.craft_panel.mat_rows[iid]
		if src:
			var mv := InputEventMouseMotion.new()
			mv.position = src.get_global_transform_with_canvas() * Vector2(14, src.size.y * 0.5)
			mv.global_position = mv.position
			get_viewport().push_input(mv, true)
			Input.warp_mouse(mv.position)
			await get_tree().create_timer(0.3).timeout
		var tp = main.hud.windows_script.get("tooltip")
		print("CRAFT_TIP %s card=%s tip_visible=%s" % [rid, cc != null, tp.visible if tp is Control else "?"])
	if DevArgs.has("--enhance") or DevArgs.flag("--enhance"):          # ferreiro: aprimorar; arma +9 e peito +5 para ver o brilho (--enhance=dwarf_smith: Thrain e lendário 40+)
		var pp := Sim.player
		var smith_id := DevArgs.value("--enhance")
		smith_id = smith_id if smith_id != "" else "smith"
		pp.gold = 5000
		pp.add_item("iron_ore", 30)
		pp.add_item("star_ore", 6)
		if smith_id in Balance.PLUS_KHARZUN_SMITHS:
			pp.gold = 200000
			pp.add_item(Balance.PLUS_KHARZUN_STEEL, 20)
			pp.add_item(Balance.PLUS_KHARZUN_EMBER, 4)
			var lp: Array = GameData.legendary_pool(pp.class_def, Balance.PLUS_KHARZUN_LEVEL)
			if not lp.is_empty():                # vestido: aparece no topo da lista (o +N vem do laço abaixo)
				var li: ItemDef = GameData.items[lp[0]]
				pp.equipment[li.slot] = li
		for sl in pp.equipment:
			var eit: ItemDef = pp.equipment[sl]
			if eit:
				pp.equipment[sl] = GameData.plus_item(eit, 9 if sl == ItemDef.Slot.WEAPON else ((4 if DevArgs.flag("--refine_to") else 5) if sl == ItemDef.Slot.BODY else 2))
		pp.recompute_stats()
		Events.equipment_changed.emit(pp.id)
		main.hud.windows_script.close_all()
		if DevArgs.has("--glow_only"):     # sem janela, câmera perto: ver o brilho do +9/+5
			main.camera.distance = main.camera.min_distance
			main.hud.root.visible = false
			await get_tree().create_timer(0.8).timeout
		else:
			main.hud.npc_ui.force_compact = DevArgs.has("--npc_compact")
			main.hud.npc_ui.open(smith_id)
			main.hud.npc_ui.mode = "enhance"
			var rp: RefinePanel = main.hud.npc_ui.refine_panel
			if DevArgs.flag("--refine_to"):        # peito +4 selecionado e refinado até +N: o clarão e "A peça brilha!"
				var body_it: ItemDef = pp.equipment.get(ItemDef.Slot.BODY)
				if body_it:
					rp.sel_id = body_it.id
					rp.sel_slot = ItemDef.Slot.BODY
					main.hud.npc_ui._rebuild()
					await get_tree().process_frame
					rp.do_refine(body_it.id, ItemDef.Slot.BODY, int(DevArgs.value("--refine_to")))
					await get_tree().create_timer(0.08).timeout
			elif DevArgs.flag("--refine_target"):   # alvo do "Até +N" no peito
				var bi: ItemDef = pp.equipment.get(ItemDef.Slot.BODY)
				if bi:
					rp.sel_id = bi.id
					rp.sel_slot = ItemDef.Slot.BODY
					rp.target = int(DevArgs.value("--refine_target"))
			if not DevArgs.flag("--refine_to"):
				main.hud.npc_ui._rebuild()
	if DevArgs.has("--trainer"):          # Mestre de Skills: ouro + materiais de amostra, painel aberto sem exigir o NPC por perto
		var tp := Sim.player
		tp.gold = int(DevArgs.value("--gold", "3000"))
		for mats in Balance.SKILL_RANK_MATS.slice(0, 3):
			tp.add_item(str(mats[0]), 6)
			tp.add_item(str(mats[1]), 1)
		var sks: Array = main.hud.npc_ui.trainer_skills(Sim, tp)
		for i in range(mini(3, sks.size())):        # alguns ranks feitos: gomos, máximo e custos maiores à vista
			tp.mastery[sks[i]] = [5, 2, 1][i]
		main.hud.windows_script.close_all()
		var tid := ""
		for mid in GameData.maps:
			for n in GameData.maps[mid].npcs:
				if n.get("role", "") in Balance.SKILL_TRAINER_ROLES and tid == "":
					tid = n["id"]
		var ui = main.hud.npc_ui
		ui.trainer_free = true
		if tid != "":
			ui.open(tid)
		else:                                # sem NPC no catálogo ainda: painel com um Mestre de mentira
			ui.npc_id = "trainer_dev"
			ui.npc = {"id": "trainer_dev", "name": "Mestre de Skills", "role": "trainer"}
		ui.mode = "trainer"
		ui._rebuild()
		if DevArgs.has("--new_skill_demo"):   # cartão de skill nova do level-up
			main.hud._notify("Nova skill: %s (tecla K)" % GameData.skills[sks[0]].name)
	if DevArgs.has("--gems"):             # gemas de amostra: peças com engastes, gemas engastadas (uma sobrando, inativa), brutas e gemas na bolsa
		_gem_demo()
	if DevArgs.has("--lapidary"):         # bancada do Lapidário (com --gems): lapidar, juntar e tirar gemas
		LapidaryUi.free = true
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open("lapidary_" + str(Sim.player.map_id))
		main.hud.npc_ui.mode = "lapidary"
		main.hud.npc_ui._rebuild()
	if DevArgs.has("--mine_pose"):        # minerando parado (picareta na mão direita, arma guardada): --mine_pose[=<s> no clipe antes da foto]
		Sim.player.gather_node = {"kind": "ore", "item": "copper_ore", "tier": 0}
		Sim.player.gather_left = 9999.0
		Sim.player.facing = deg_to_rad(float(DevArgs.value("--mine_face", "0")))      # para onde o boneco olha (0 = +Z)
		main.camera.distance = float(DevArgs.value("--mine_dist", "10"))
		main.camera.pitch_deg = float(DevArgs.value("--mine_pitch", "52"))      # mais baixo (ex. 25) para ver a picareta de lado
		main.camera._target_yaw = deg_to_rad(float(DevArgs.value("--mine_yaw", "0")))
	if DevArgs.has("--shop"):             # loja do mercador com a bolsa de amostra (revisar compra/venda)
		Sim.player.gold = 350
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open("merchant")
		main.hud.npc_ui.mode = "shop"
		main.hud.npc_ui._rebuild()
	if DevArgs.has("--relic"):            # janela da Relicária com moedas (revisar a troca)
		for n in Sim.maps[Sim.player.map_id]["def"].npcs:
			if n["role"] == "relic":
				Sim.player.position = n["pos"] + Vector3(0, 0, 1.5)
		Sim.player.add_item("legend_coin", 3)
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open("relic")
		main.hud.npc_ui.mode = "relic"
		main.hud.npc_ui._rebuild()
	if DevArgs.flag("--item_tip"):        # dica de um item (--item_tip=<id>): vai para a bolsa e a dica abre ao lado (revisar textos)
		var tip_id := DevArgs.value("--item_tip")
		if GameData.items.has(tip_id):
			Sim.player.add_item(tip_id)
			main.hud.windows_script.show_tip(UiKit.item_tooltip(GameData.items[tip_id]))
			main.hud.windows_script.tooltip.position = Vector2(40, 120)
	if DevArgs.has("--storage"):          # janela do depósito, perto do Guarda-volumes
		for n in Sim.maps[Sim.player.map_id]["def"].npcs:
			if n["role"] == "storage":
				Sim.player.position = n["pos"] + Vector3(0, 0, 1.5)
		Sim.player.storage = {"wolf_pelt": 6, "iron_ore": 12, "potion_hp_m": 3}
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open("storage")
		main.hud.npc_ui.mode = "storage"
		main.hud.npc_ui._rebuild()
	if DevArgs.has("--mount_keeper"):     # tratadora de montarias (Kharzun): --quests=hx_ov_hatch libera o lobo, --mount_kind=dire_wolf já o escolhe
		main.hud.windows_script.close_all()
		main.hud.npc_ui.open(Balance.MOUNT_KEEPER_NPCS[0])
	await get_tree().create_timer(1.0).timeout
	if DevArgs.has("--relic_end"):        # Relicária rolada até o fim (híbridos 35/40 ficam embaixo)
		for sc in main.hud.npc_ui.win.find_children("*", "ScrollContainer", true, false):
			sc.scroll_vertical = 100000
		await get_tree().create_timer(0.3).timeout
	if DevArgs.has("--fps"):              # média de FPS por 3 s com a janela aberta (custo da UI)
		var t0 := Time.get_ticks_msec()
		var frames := 0
		while Time.get_ticks_msec() - t0 < 3000:
			await get_tree().process_frame
			frames += 1
		print("BAG_FPS %.1f" % (frames / 3.0))
	var cw: Dictionary = main.hud.windows_script.wins.get("character", {})
	if not cw.is_empty():               # tamanho da janela C (unidades da tela base 1600×900)
		var cr: Rect2 = (cw["panel"] as Control).get_global_rect()
		print("CHARWIN size=%dx%d pos=%d,%d vp=%s" % [cr.size.x, cr.size.y, cr.position.x, cr.position.y, get_viewport().get_visible_rect().size])
	if DevArgs.has("--mine_pose"):
		var mv = main.views.get(Sim.player.id)
		if DevArgs.flag("--mine_phase") and mv != null and mv.anim != null:     # quadro fixo do clipe (s): 0 = no alto, 0,32 = golpe
			mv.anim.seek(float(DevArgs.value("--mine_phase")), true)
			mv.anim.pause()
			await get_tree().process_frame
			await get_tree().process_frame
		_mine_pose_report()
	get_viewport().get_texture().get_image().save_png(path)
	print("bag_shot: " + path)
	get_tree().quit()

func _block_shot(path: String) -> void:
	await get_tree().create_timer(2.0).timeout
	var p: SimEntity = Sim.player
	var shield := DevArgs.value("--shield", "shield_deus_guerra")
	p.equipment[ItemDef.Slot.OFFHAND] = GameData.items[shield]
	p.recompute_stats()
	Events.equipment_changed.emit(p.id)
	var foe: SimEntity = Sim.spawn_monster(GameData.monsters["wolf"], p.map_id, p.position + Vector3(1.4, 0, -1.2))
	foe.state_time = 0.0
	await get_tree().create_timer(0.3).timeout
	for shot in ["_bloqueio", "_aparo"]:
		p.face_towards(foe.position)
		p.is_blocking = true                     # o comando do tick limpa: precisa valer no golpe
		p.parry_left = Balance.PARRY_WINDOW if shot == "_aparo" else 0.0
		p.shield_react_cd = 0.0
		Sim._deal_damage(foe, p, 30, false, true, "physical")
		await get_tree().create_timer(0.14, true, false, true).timeout
		get_viewport().get_texture().get_image().save_png(path.replace(".png", shot + ".png"))
		await get_tree().create_timer(1.2).timeout
	Sim.running = false                          # sem tick a guarda fica erguida: foto limpa do arco
	p.is_blocking = true
	await get_tree().create_timer(0.3).timeout
	get_viewport().get_texture().get_image().save_png(path.replace(".png", "_arco.png"))
	get_tree().quit()

## Investigar mancha na tela: `--probe_px=X,Y` (pixel numa tela 1920x1080, levado ao chão y=0 pela câmera) ou
## `--probe_at=x,z`; `--probe_r=<m>` (6). Imprime `PROBE` de cada MeshInstance3D/Decal/Sprite3D/Label3D/luz
## nesse raio (nome, caminho, malha, material, cor, transparência, script do dono) e salva `--screenshot`.
func _probe_near() -> void:
	await get_tree().create_timer(2.5).timeout
	var cam := get_viewport().get_camera_3d()
	var at := Vector3.ZERO
	if DevArgs.flag("--probe_at"):
		var v := DevArgs.value("--probe_at").split(",")
		at = Vector3(float(v[0]), 0, float(v[1]))
	else:
		var v := DevArgs.value("--probe_px").split(",")
		var vs := get_viewport().get_visible_rect().size
		var px := Vector2(float(v[0]) * vs.x / 1920.0, float(v[1]) * vs.y / 1080.0)
		var o := cam.project_ray_origin(px)
		var d := cam.project_ray_normal(px)
		if absf(d.y) > 0.0001:
			at = o + d * (-o.y / d.y)
	var r := float(DevArgs.value("--probe_r", "6"))
	print("PROBE ponto=", at, " jogador=", Sim.player.position if Sim.player else Vector3.ZERO, " raio=", r)
	for n in get_tree().root.find_children("*", "VisualInstance3D", true, false):
		var vi := n as Node3D
		if not vi.is_visible_in_tree():
			continue
		var gp := vi.global_position
		if Vector2(gp.x - at.x, gp.z - at.z).length() > r:
			continue
		var info := "PROBE %s pos=%s path=%s" % [vi.get_class(), gp, vi.get_path()]
		var owner_script := ""
		var up: Node = vi
		while up and owner_script == "":
			if up.get_script():
				owner_script = (up.get_script() as Script).resource_path
			up = up.get_parent()
		info += " script=" + owner_script
		if vi is MeshInstance3D:
			var mi := vi as MeshInstance3D
			info += " mesh=%s aabb=%s" % [mi.mesh.get_class() if mi.mesh else "-", mi.get_aabb().size]
			var mat: Material = mi.material_override
			if mat == null and mi.mesh and mi.mesh.get_surface_count() > 0:
				mat = mi.get_active_material(0)
			if mat is BaseMaterial3D:
				var bm := mat as BaseMaterial3D
				info += " mat=Base albedo=%s transp=%d emis=%s" % [bm.albedo_color, bm.transparency, bm.emission if bm.emission_enabled else Color.BLACK]
			elif mat is ShaderMaterial:
				info += " mat=Shader " + ((mat as ShaderMaterial).shader.resource_path if (mat as ShaderMaterial).shader else "")
		elif vi is Label3D:
			info += " text=" + (vi as Label3D).text.replace("\n", "|")
		elif vi is Light3D:
			info += " light=%s" % (vi as Light3D).light_color
		print(info)
	if _shot_path != "":
		get_viewport().get_texture().get_image().save_png(_shot_path)
	get_tree().quit()

## Paradas da revisão da água: [nome, mapa, tipo (bridge|river|lake|fixed), índice ou ponto].
const WATER_STOPS := [
	["aldara_ponte", "city_aldara", "bridge", 0], ["aldara_rio", "city_aldara", "river", 0], ["aldara_lago", "city_aldara", "lake", 0],
	["floresta_lago", "field_forest", "lake", 0], ["floresta_rio", "field_forest", "river", 0],
	["costa_mar", "field_coast", "lake", 0], ["costa_mangue", "field_coast", "river", 0],
	["porto_cais", "city_port", "fixed", Vector3(4, 0, 58)], ["porto_mar", "city_port", "lake", 0],
	["elfos_riacho", "elf_city", "river", 0], ["elfos_poco", "elf_city", "lake", 1],
	["gelo_lago", "fort_frost", "lake", 0], ["gelo_rio", "fort_frost", "river", 0],
	["lich_poco", "lich_citadel", "lake", 0], ["bile_lago", "fort_ghoul", "lake", 0],
]

func _water_stop_pos(def: MapDef, kind: String, arg) -> Vector3:
	if kind == "fixed":
		return arg
	if kind == "bridge":
		var cr := MapGeometry.water_crossings(def)
		return Vector3(cr[0]["pos"].x, 0, cr[0]["pos"].y) if not cr.is_empty() else Vector3.ZERO
	var n := 0
	for w in def.water:
		if w["kind"] != kind:
			continue
		if n == int(arg):
			if kind == "lake":
				var c: Vector2 = w["pos"]
				var toward := (-c).normalized() if c.length() > 1.0 else Vector2.RIGHT
				var q := c + toward * (float(w["r"]) + 1.5)
				return Vector3(q.x, 0, q.y)
			var pts: PackedVector2Array = w["pts"]
			var i := pts.size() / 2
			var d := (pts[mini(i + 1, pts.size() - 1)] - pts[i]).normalized()
			var q := pts[i] + Vector2(-d.y, d.x) * (float(w["w"]) * 0.5 + 1.2)
			return Vector3(q.x, 0, q.y)
		n += 1
	return Vector3.ZERO

func _water_tour(delta: float) -> void:
	_water_t += delta
	var p := Sim.player
	p.hp = p.stats.max_hp
	if _water_t < 2.0:
		return
	if _water_i >= WATER_STOPS.size():
		get_tree().quit()
		return
	var st: Array = WATER_STOPS[_water_i]
	if DevArgs.flag("--water_only") and not str(st[0]).contains(DevArgs.value("--water_only")):
		_water_i += 1
		return
	var def: MapDef = GameData.maps[st[1]]
	var pos := _water_stop_pos(def, st[2], st[3])
	if p.map_id != st[1]:
		Sim._change_map(p, st[1], pos)
		_water_t = 0.5
		return
	if not has_meta("water_moved"):
		set_meta("water_moved", true)
		p.position = pos
		_water_t = 2.0
	elif _water_t > 4.0:
		get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [_water_dir, _water_i, st[0]])
		if DevArgs.has("--water_mask") and main.map_node and main.map_node.has_meta("water_fx"):     # a textura de margem como PNG
			var wf: WaterFx = main.map_node.get_meta("water_fx")
			Image.create_from_data(wf._bake_size.x, wf._bake_size.y, false, Image.FORMAT_L8, wf._bake_bytes).save_png("%s/%02d_%s_mask.png" % [_water_dir, _water_i, st[0]])
		_water_i += 1
		remove_meta("water_moved")

func _tour(delta: float) -> void:
	_tour_t += delta
	var p := Sim.player
	if not has_meta("tour_leveled"):          # --level=N: turista do nível da zona (teia gasta como bot da build)
		set_meta("tour_leveled", true)
		if DevArgs.flag("--level"):
			p.level = int(DevArgs.value("--level"))
			if p.build_id == "" and not p.class_def.builds.is_empty():
				p.build_id = p.class_def.builds[0]["id"]
			ProgressionSystem.bot_spend(Sim, p, true)
			p.recompute_stats()
	p.hp = p.stats.max_hp
	p.iframe_left = 1.0                        # turista não leva golpe direto (a foto não vira tela de morte)
	if DevArgs.has("--far"):                   # zoom máximo do jogador: ver marcos e o desenho da zona
		main.camera.distance = main.camera.max_distance
	if _tour_t < 2.0:
		return
	var stops: Array = TOURS.get(_tour_map, TOUR)
	if GameData.maps.has(_tour_map) and GameData.maps[_tour_map].interior:      # casa: uma foto da sala, perto da porta
		stops = [["sala", Vector3(0, 0, GameData.maps[_tour_map].size.y * 0.5 - 3.0)]]
	elif not TOURS.has(_tour_map):             # paradas do Vale: escritas no layout antigo; o vale cresceu 20% (places.grow_aldara)
		stops = stops.map(func(st): return [st[0], _grow_aldara(st[1])])
		stops.append(["garganta_praia", Vector3(6.7, 0, 111.0)])      # a praia virou zona própria (field_crab_beach); aqui ficou a garganta
		stops.append(["portas_casas", Vector3(13.0, 0, 12.0)])
	if p.map_id != _tour_map:
		Sim._change_map(p, _tour_map, stops[0][1])
		_tour_t = 0.5
		return
	if _tour_i >= stops.size():
		get_tree().quit()
		return
	if not has_meta("tour_moved"):
		set_meta("tour_moved", true)
		p.position = stops[_tour_i][1]
		_tour_t = 2.0
	elif _tour_t > 3.6 + _tour_k * float(DevArgs.value("--tour_gap", "1.5")):
		var seq := int(DevArgs.value("--tour_seq", "1"))     # --tour_seq=N: N fotos por parada (ver movimento), --tour_gap s entre elas
		var suffix := "" if seq <= 1 else "_%d" % _tour_k
		get_viewport().get_texture().get_image().save_png("%s/tour_%s_%02d_%s%s.png" % [_tour_dir, _tour_map, _tour_i, stops[_tour_i][0], suffix])
		_tour_k += 1
		if _tour_k >= seq:
			_tour_k = 0
			_tour_i += 1
			remove_meta("tour_moved")

func _soak_fight(p: SimEntity) -> void:
	p.hp = p.stats.max_hp
	p.mp = p.stats.max_mp
	var best: SimEntity = null
	var bd := 1e9
	for e in Sim.map_entities(p.map_id):
		if e.kind == SimEntity.Kind.MONSTER and e.is_alive() and (_soak_boss == "" or e.monster_def.id == _soak_boss or e.boss_id >= 0):
			var d: float = e.position.distance_squared_to(p.position)
			if d < bd:
				bd = d
				best = e
	var cmd := InputCommand.new()
	if best:
		var to := best.position - p.position
		cmd.aim = best.position
		if to.length() > 2.0:
			cmd.move = Vector2(to.x, to.z).normalized()
		else:
			cmd.attack = true
			cmd.skill_slot = (Engine.get_process_frames() / 10) % 6 if Engine.get_process_frames() % 10 == 0 else -1
	Sim.set_player_command(cmd)

## Sessão longa automática: o jogador vira um bot (caça, viaja, entra em dungeon) e a cada 5 s sai uma linha de medição.
## --boot_trace: uma linha por segundo de jogo com o mundo pronto (o começo é o que se mede: mapas ainda rodando).
func _boot_trace(delta: float) -> void:
	if Sim.player == null:
		return
	_smoke_test = false
	_boot_t += delta
	_boot_total += delta
	_boot_frames += 1
	_boot_worst = maxf(_boot_worst, delta)
	if _boot_t >= 1.0:
		var frozen := 0
		for mid in Sim.maps:
			if TierSystem.frozen(Sim.maps[mid]):
				frozen += 1
		print("BOOTFPS t=%.0f fps=%.1f worst_ms=%.0f tick_ms=%.2f sim_t=%.1f frozen=%d/%d ents=%d" % [_boot_total, _boot_frames / _boot_t,
			_boot_worst * 1000.0, Sim.tick_usec / 1000.0, Sim.time, frozen, Sim.maps.size(), Sim.entities.size()])
		_boot_t = 0.0
		_boot_frames = 0
		_boot_worst = 0.0
	if _boot_total >= _boot_left:
		_boot_left = 0.0
		get_tree().quit()

func _soak(delta: float) -> void:
	var p := Sim.player
	if p == null:
		return
	if _soak_brain == null:
		_soak_brain = BotBrain.new()
		_soak_brain.setup(p, Sim.rng)
		_smoke_test = false
		Sim.profile = true
		_soak_ticks0 = Sim.tick_count
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
		EntityView.prof_us = 0.0
		if DevArgs.has("--exp_no_hud"):              # medir: HUD inteiro desligado (não desenha nem processa)
			main.hud.visible = false
			main.hud.process_mode = Node.PROCESS_MODE_DISABLED
		if DevArgs.has("--exp_no_minimap"):          # medir: só o minimapa desligado
			main.hud.minimap.visible = false
			main.hud.minimap.process_mode = Node.PROCESS_MODE_DISABLED
	_soak_gpu += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
	_soak_rcpu += RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid())
	_soak_phys += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	_soak_draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	_soak_left -= delta
	_soak_t += delta
	_soak_frames += 1
	_soak_worst = maxf(_soak_worst, delta)
	if _soak_map != "" and p.map_id != _soak_map:
		Sim._change_map(p, _soak_map, GameData.maps[_soak_map].spawn_point)
		Sim._process_map_changes()
		p.level = 12
		p.mastery_points = 40
		Sim.grant_level_skills(p)                  # skills do nível 12 e enche a barra
		p.recompute_stats()
		var k := 0
		for cid in ["paladin", "bishop", "elementalist"]:      # grupo de bots junto, brigando também
			var b := Sim.spawn_bot(GameData.classes[cid], "Grupo%d" % k, _soak_map, p.position + Vector3(2 + k, 0, 2), 12)
			Sim.party_invite(p, b)
			Sim.party_accept(b)
			k += 1
	if _soak_boss != "" and not _soak_boss_placed and p.map_id == _soak_map:
		for e in Sim.map_entities(p.map_id):           # chega com o grupo ao lado do chefe
			if e.kind == SimEntity.Kind.MONSTER and e.monster_def.id == _soak_boss and e.is_alive():
				for c in Sim.map_entities(p.map_id):
					if c == p or (c.kind == SimEntity.Kind.BOT and Sim.same_party(c, p)):
						c.position = e.position + Vector3(4, 0, 4)
				_soak_boss_placed = true
	if _soak_map != "":
		_soak_fight(p)                     # dungeon: briga com o monstro mais perto (bot não caça em dungeon sozinho)
	elif Sim.maps.has(p.map_id):
		Sim.set_player_command(_soak_brain.think(p, Sim, Sim.maps[p.map_id], delta))
	if _soak_t >= 5.0:
		var near := 0
		for e in Sim.map_entities(p.map_id):
			if e.kind == SimEntity.Kind.MONSTER and not e.dormant:
				near += 1
		print("SOAK t=%.0f fps=%.1f map=%s lv=%d awake_mobs=%d nodes=%d objects=%d mem_mb=%.0f tick_ms=%.2f views=%d worst_ms=%.0f" % [Time.get_ticks_msec() / 1000.0,
			_soak_frames / _soak_t, p.map_id, p.level, near, Performance.get_monitor(Performance.OBJECT_NODE_COUNT),
			Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, Sim.tick_usec / 1000.0, main.views.size(), _soak_worst * 1000.0])
		var fx_n: int = main.fx.get_child_count() if main.fx else 0
		if main.fx:
			var kinds := {}
			for c in main.fx.get_children():
				var k: String = c.get_class() + ":" + String(c.name).rstrip("0123456789@")
				kinds[k] = int(kinds.get(k, 0)) + 1
			print("SOAKFX ", kinds)
		var vis_by := {}
		for v in main.views.values():
			if v.visible:
				var kk: String = SimEntity.Kind.keys()[v.entity.kind]
				vis_by[kk] = int(vis_by.get(kk, 0)) + 1
		print("SOAKUI hud_ms=%.2f minimap_ms=%.2f" % [Hud.prof_us / maxf(1, _soak_frames) / 1000.0, Minimap.prof_us / maxf(1, _soak_frames) / 1000.0])
		print("SOAKF frame_ms=%.2f render_cpu_ms=%.2f physics_ms=%.2f" % [_soak_t * 1000.0 / maxf(1, _soak_frames), _soak_rcpu / maxf(1, _soak_frames), _soak_phys / maxf(1, _soak_frames)])
		_soak_rcpu = 0.0
		_soak_phys = 0.0
		Hud.prof_us = 0.0
		Minimap.prof_us = 0.0
		print("SOAKX views_ms=%.2f gpu_ms=%.2f draws=%.0f fx_nodes=%d process_ms=%.2f visiveis=%s" % [EntityView.prof_us / maxf(1, _soak_frames) / 1000.0,
			_soak_gpu / maxf(1, _soak_frames), _soak_draws / maxf(1, _soak_frames), fx_n, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, vis_by])
		EntityView.prof_us = 0.0
		_soak_gpu = 0.0
		_soak_draws = 0.0
		_soak_worst = 0.0
		_soak_t = 0.0
		_soak_frames = 0
	if _soak_left <= 0.0:
		var nt := maxi(1, Sim.tick_count - _soak_ticks0)
		var keys: Array = Sim.prof.keys()
		keys.sort_custom(func(a, b): return Sim.prof[a] > Sim.prof[b])
		for k in keys.slice(0, 14):
			print("SOAK   %-24s %.3f ms/tick" % [k, Sim.prof[k] / nt / 1000.0])
		print("SMOKE SOM: " + Sfx.played_summary())          # o que soou e tocou no mapa visitado (--soak_map)
		var mus: Music = main.get_node_or_null("Music")
		if mus:
			print("SMOKE MUSICA: atual=%s tocadas=%s" % [mus.current, mus.played])
		get_tree().quit()

func _smoke(delta: float) -> void:
	_smoke_t += delta
	var p := Sim.player
	var cmd := InputCommand.new()
	cmd.aim = p.position + p.forward() * 3.0
	match _smoke_stage:
		0:
			cmd.move = Vector2(0, 1)
			cmd.jump = _smoke_t > 0.8 and _smoke_t < 0.85      # pula correndo (pulo + pouso no smoke)
			if _smoke_t > 2.0: _smoke_stage = 1
		1:
			cmd.attack = true
			cmd.skill_slot = int(_smoke_t * 4.0) % 6
			if _smoke_t > 4.0: _smoke_stage = 2
		2:
			cmd.dash = true
			cmd.potion_slot = 0
			main.hud.windows_script.toggle("inventory")
			main.hud.windows_script.toggle("character")
			main.hud.windows_script.toggle("skills")
			main.hud.windows_script.toggle("quests")
			main.hud.windows_script.close_all()
			main.hud.npc_ui.open("elder")
			main.hud.npc_ui.mode = "shop"; main.hud.npc_ui._rebuild()
			main.hud.npc_ui.mode = "craft"; main.hud.npc_ui._rebuild()
			main.hud.npc_ui.close()
			_smoke_party(p)
			if _shot_path != "":
				main.hud.windows_script.toggle("skills")
				_smoke_stage = 20
			else:
				_smoke_stage = 3
		20:
			if _smoke_t > 4.6:
				get_viewport().get_texture().get_image().save_png(_shot_path.replace(".png", "_skills.png"))
				main.hud.windows_script.close_all()
				main.hud.windows_script.toggle("character")
				main.hud.windows_script.toggle("inventory")
				_smoke_stage = 22
		22:
			if _smoke_t > 5.0:
				get_viewport().get_texture().get_image().save_png(_shot_path.replace(".png", "_char.png"))
				main.hud.windows_script.close_all()
				main.hud.windows_script.toggle("party")
				_smoke_stage = 23
		23:
			if _smoke_t > 5.3:
				get_viewport().get_texture().get_image().save_png(_shot_path.replace(".png", "_party.png"))
				main.hud.windows_script.close_all()
				main.hud.npc_ui.open("smith")
				main.hud.npc_ui.mode = "craft"; main.hud.npc_ui._rebuild()
				_smoke_stage = 21
		21:
			if _smoke_t > 5.9:
				get_viewport().get_texture().get_image().save_png(_shot_path.replace(".png", "_craft.png"))
				main.hud.npc_ui.close()
				_smoke_stage = 3
		3:
			if _shot_path != "":
				var img := get_viewport().get_texture().get_image()
				img.save_png(_shot_path.replace(".png", "_town.png"))
			p.position = Vector3(6, 0, 52)      # Campina: estrada sul, perto do lago dos slimes
			_smoke_stage = 4
			_smoke_t = 0.0
		4:
			if _smoke_t > 0.3 and not has_meta("smoke_mobs"):
				set_meta("smoke_mobs", true)
				for i in range(3):
					Sim.spawn_monster(GameData.monsters["slime"], p.map_id, p.position + Vector3(2.5 + i * 0.8, 0, 1.0 + i * 0.6))
				Sim.spawn_monster(GameData.monsters["wolf"], p.map_id, p.position + Vector3(-3.0, 0, 2.0))
			cmd.aim = p.position + Vector3(3.0, 0, 1.5)
			if _smoke_t > 0.6:
				cmd.attack = true
			if _smoke_t > 1.4 and _smoke_t < 1.5:
				cmd.skill_slot = 0
			if _smoke_t > 2.0:
				Input.action_press("skill_4")
			if _smoke_t > 2.6: _smoke_stage = 5
		5:
			if _shot_path != "":
				var img := get_viewport().get_texture().get_image()
				img.save_png(_shot_path)
				print("screenshot: " + _shot_path)
			print("SMOKE OK: map=%s hp=%d entities=%d views=%d" % [p.map_id, p.hp, Sim.entities.size(), main.views.size()])
			print("SMOKE SOM: " + Sfx.played_summary())
			var mus: Music = main.get_node_or_null("Music")
			if mus:
				print("SMOKE MUSICA: atual=%s tocadas=%s" % [mus.current, mus.played])
			get_tree().quit(0)
	Sim.set_player_command(cmd)

## Smoke do grupo: bot convida o jogador (popup → aceitar), passa a liderança, jogador convida mais um bot.
func _smoke_party(p: SimEntity) -> void:
	var near: Array = Sim.map_entities(p.map_id).filter(func(e): return e.kind == SimEntity.Kind.BOT and e.party_id < 0 and e.is_alive())
	near.sort_custom(func(a, b): return a.position.distance_squared_to(p.position) < b.position.distance_squared_to(p.position))
	if near.size() < 2:
		print("SMOKE party: poucos bots por perto")
		return
	Sim.party_invite(near[0], p)
	main.hud.answer_invite(true)
	Sim.party_promote(near[0], p)
	Sim.party_invite(p, near[1])
	Sim.party_accept(near[1])
	main.hud._chat_command("/p bora pra campina")
	main.hud.windows_script.toggle("party")
	main.hud.windows_script.close("party")
	print("SMOKE party: %d membros, líder=%s" % [Sim.party_members(p).size(), Sim.party_leader(p).name])

## --sig_shot=<pasta> [--boss=<id>,...]: aviso de cada assinatura de chefe (GDD act2-boss-signatures) visto da câmera do jogo.
## Leva o jogador (imortal) ao chefe, dois aliados parados ao lado, lança a assinatura e fotografa no meio do aviso.
const BOSS_SIG_SHOTS := {"boss_tide_mother": ["mob_tide_flood", 1.9, 30.0], "boss_agitator_lord": ["mob_drum_frenzy", 2.4, 20.0],
	"boss_troll_king": ["mob_troll_avalanche", 1.4, 30.0], "boss_crossbow_master": ["mob_marksman_brand", 2.2, 20.0],
	"boss_ghar": ["mob_ghar_wall", 1.2, 18.0], "boss_dire_mother": ["mob_dire_pounce", 0.45, 20.0],
	"boss_shazka": ["mob_shazka_twins", 2.7, 20.0], "boss_ulgra": ["mob_ulgra_stampede", 1.7, 30.0], "boss_gorbash": ["mob_gorbash_waves", 2.2, 30.0],
	"boss_kragmar": ["mob_kragmar_temper", 4.6, 22.0], "boss_durgash": ["mob_durgash_throneaxe", 3.0, 22.0]}

func _sig_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var only := DevArgs.value("--boss")
	var p: SimEntity = Sim.player
	p.brain = null
	var shots: Dictionary = BOSS_SIG_SHOTS.duplicate()
	# --sig_skill=<skill> [--sig_wait=<s>] [--sig_dist=<m>] [--sig_map=<mapa>] [--sig_burst=N]: filma qualquer skill de
	# qualquer monstro (--boss=<monstro>); burst = N quadros seguidos a partir da espera (_1.._N)
	if DevArgs.flag("--sig_skill"):
		shots = {only: [DevArgs.value("--sig_skill"), float(DevArgs.value("--sig_wait", "0.45")), float(DevArgs.value("--sig_dist", "14"))]}
	var want_map := DevArgs.value("--sig_map")
	for bid in shots:
		if only != "" and not bid in only.split(","):
			continue
		var map_id := ""
		var home := Vector3.ZERO
		for mid in GameData.maps:
			if want_map != "" and mid != want_map:
				continue
			for sp in GameData.maps[mid].spawners:
				if sp["monster_id"] == bid and map_id == "":
					map_id = mid
					home = sp["pos"]
		if map_id == "":
			push_error("SIG_SHOT: %s sem spawner" % bid)
			continue
		Sim.sync()
		Sim._change_map(p, map_id, home + Vector3(7, 0, 0))
		var arrive := Time.get_ticks_msec() + 2000
		while Time.get_ticks_msec() < arrive:      # chegada: imortal antes da escolta do chefe chegar
			Sim.sync()
			p.iframe_left = 1.0
			p.stats.max_hp = 1.0e9
			p.hp = 1.0e9
			await get_tree().process_frame
		Sim.sync()
		var boss: SimEntity = null
		for e: SimEntity in Sim.maps[map_id]["entities"]:
			if e.monster_def != null and e.monster_def.id == bid and e.is_alive():
				boss = e
		if boss == null and bid == "boss_durgash":         # o spawner do trono tem condição (os três clãs): põe direto
			boss = Sim.spawn_monster(GameData.monsters[bid], map_id, home)
		if boss == null:
			push_error("SIG_SHOT: %s não nasceu em %s" % [bid, map_id])
			continue
		var keep_brain = boss.brain
		boss.brain = null
		p.stats.max_hp = 1.0e9
		p.hp = 1.0e9
		p.position = boss.position + Vector3(0, 0, 3.0)
		var allies: Array = []
		for i in 2:
			var b: SimEntity = Sim.spawn_bot(GameData.classes[["paladin", "bishop"][i]], "Aliado %d" % i, map_id, boss.position + Vector3(-3.0 + 6.0 * i, 0, -3.5), boss.level)
			b.brain = null
			b.stats.max_hp = 1.0e9
			b.hp = 1.0e9
			allies.append(b)
		boss.aggro_target = p.id
		p.last_target_id = boss.id            # como em luta: o anel creme do alvo fica sob o chefe
		boss.crowd = 3
		boss.face_towards(p.position)
		main.camera.distance = float(DevArgs.value("--sig_cam", str(shots[bid][2])))     # --sig_cam=<m>: zoom da foto (nomes a 24/34 m)
		await get_tree().create_timer(1.0).timeout
		Sim.sync()
		var s: SkillDef = GameData.skills[shots[bid][0]]
		Sim._add_skills(boss, [s.id])
		if bid == "boss_troll_king":
			for i in 2:                       # chuva de pedras antes: pedregulhos no chão
				BossSignatures.add_cover(Sim, Sim.maps[map_id], boss, boss.position + Vector3(6.0 * (1 - 2 * i), 0, 4.0))
		Sim._start_skill(boss, s, boss.skills.find(s), p.position if bid != "boss_dire_mother" else p.position + Vector3(0, 0, 5))
		if bid == "boss_dire_mother":
			p.position = boss.position + Vector3(0, 0, 8)
		if bid == "boss_countess":                # Olhar Que Julga: um aliado atrás do 1º espelho (ele racha no golpe)
			var cv: Array = BossSignatures.covers_of(Sim.maps[map_id], boss.id)
			if not cv.is_empty():
				var cp: Vector3 = cv[0]["pos"]
				allies[0].position = cp + Vector3(cp.x - boss.position.x, 0, cp.z - boss.position.z).normalized() * 2.0
		var wait_end := Time.get_ticks_msec() + int(float(shots[bid][1]) * 1000.0)
		while Time.get_ticks_msec() < wait_end:
			Sim.sync()
			p.iframe_left = 1.0
			if bid == "boss_kragmar" and BossSignatures.in_empower_pool(Sim.maps[map_id], boss):
				if boss.buff_stacks(BossSignatures.TEMPER_BUFF) < 3:       # foto: já temperado (anel e brasas da Têmpera)
					boss.put_buff({"id": BossSignatures.TEMPER_BUFF, "remaining": 1.0e9, "stacks": 3})
					MobSystem._apply_fury(boss)
			if bid == "boss_durgash":                       # Machado do Trono: o grupo junta na vítima (as vagas acendem)
				for h in Sim.maps[map_id].get("hazards", []):
					if str(h.get("mode", "")) == "soak" and not h.has("posed"):
						h["posed"] = true
						var c: Vector3 = h["pos"]
						var k := 0
						for o in [p] + allies:
							if o.id != int(h["victim"]):
								o.position = c + Vector3(1.2 * (k * 2 - 1), 0, 0.9)
								k += 1
			if bid == "boss_ghar" and boss.sig.has("wall") and int(boss.sig["wall"]["fury"]) < 4:
				Sim._deal_damage(p, boss, 5, false, false, "physical")      # golpes de frente: fúria contida (pips)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := dir.path_join("%s.png" % bid)
		get_viewport().get_texture().get_image().save_png(path)
		print("SIG_SHOT %s %s" % [bid, path])
		for i in int(DevArgs.value("--sig_burst", "0")):        # quadros seguidos (golpe curto: impacto some em ~0,4 s)
			Sim.sync()
			p.iframe_left = 1.0
			await RenderingServer.frame_post_draw
			var bp := dir.path_join("%s_%d.png" % [bid, i + 1])
			get_viewport().get_texture().get_image().save_png(bp)
			print("SIG_SHOT %s %s" % [bid, bp])
		Sim.sync()
		for b in allies:
			Sim.despawn(b)
		Sim.reset_boss(boss)
		boss.brain = keep_brain
	get_tree().quit()

## Revisão da trava no chefe (Tab, BossLock): jogador imortal a 7 m do chefe parado, trava, segura D e depois W.
## Grava <pasta>/lock_0_travado.png, lock_1_orbita.png, lock_2_perto.png e lock_3_solto.png; imprime LOCK_SHOT com o raio.
func _lock_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var bid := DevArgs.value("--boss", "boss_troll_king")
	var p: SimEntity = Sim.player
	p.brain = null
	var map_id := ""
	var home := Vector3.ZERO
	for mid in GameData.maps:
		for sp in GameData.maps[mid].spawners:
			if sp["monster_id"] == bid and map_id == "":
				map_id = mid
				home = sp["pos"]
	if map_id == "" and MonstersCatalog.WORLD_BOSSES.has(bid):     # Chefe de Mundo (sem spawner): o lugar dele
		map_id = str(MonstersCatalog.WORLD_BOSSES[bid]["map"])
		home = WorldBossSystem.spot(bid)
	if map_id == "":
		push_error("LOCK_SHOT: %s sem spawner" % bid)
		get_tree().quit()
		return
	Sim.sync()
	Sim._change_map(p, map_id, home + Vector3(7, 0, 0))
	var arrive := Time.get_ticks_msec() + 2000
	while Time.get_ticks_msec() < arrive:
		Sim.sync()
		p.iframe_left = 1.0
		p.stats.max_hp = 1.0e9
		p.hp = 1.0e9
		await get_tree().process_frame
	Sim.sync()
	var boss: SimEntity = null
	for e: SimEntity in Sim.maps[map_id]["entities"]:
		if e.monster_def != null and e.monster_def.id == bid and e.is_alive():
			boss = e
	if boss == null:
		boss = Sim.spawn_monster(GameData.monsters[bid], map_id, home)
	boss.brain = null
	for e: SimEntity in Sim.maps[map_id]["entities"]:     # o resto do mapa não entra na foto brigando
		if e.kind == SimEntity.Kind.MONSTER and e != boss:
			e.brain = null
	p.position = boss.position + Vector3(0, 0, 7.0)
	main.camera.distance = 22.0
	await get_tree().create_timer(0.8).timeout
	Sim.sync()
	main.controller.toggle_lock(Vector3(9999, 0, 9999))     # cursor longe: escolhe o mais perto
	await get_tree().create_timer(0.6).timeout
	await _lock_snap(dir + "/lock_0_travado.png", p, boss)
	var r0 := Vector2(p.position.x - boss.position.x, p.position.z - boss.position.z).length()
	Input.action_press("move_right")
	await get_tree().create_timer(2.5).timeout
	await _lock_snap(dir + "/lock_1_orbita.png", p, boss)
	Input.action_release("move_right")
	Sim.sync()
	var r1 := Vector2(p.position.x - boss.position.x, p.position.z - boss.position.z).length()
	Input.action_press("move_forward")
	await get_tree().create_timer(0.6).timeout
	Input.action_release("move_forward")
	await _lock_snap(dir + "/lock_2_perto.png", p, boss)
	Sim.sync()
	var r2 := Vector2(p.position.x - boss.position.x, p.position.z - boss.position.z).length()
	print("LOCK_SHOT boss=%s locked=%s r_start=%.2f r_after_D=%.2f r_after_W=%.2f" % [bid, main.controller.lock.target_id == boss.id, r0, r1, r2])
	main.controller.toggle_lock(Vector3.ZERO)
	await get_tree().create_timer(0.4).timeout
	await _lock_snap(dir + "/lock_3_solto.png", p, boss)
	print("LOCK_SHOT released=%s" % (not main.controller.lock.active()))
	get_tree().quit()

## Barra do chefe (BossBar, C4 2026-11-23): jogador imortal a 7 m do chefe parado, que briga com ele (ameaça), com 55% da vida.
## Grava <pasta>/bar_0_luta.png (vida + fases), bar_1_canal.png (Rufar da Turba no meio do canal: barra de conjuração),
## bar_2_trava_ward.png (Tab travado, 20%, protegido pelos lacaios) e bar_3_reset.png (chefe resetado: a barra some).
## Imprime BOSS_BAR <foto> visible=<bool> cast=<texto>.
func _boss_bar_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var bid := DevArgs.value("--boss", "boss_agitator_lord")
	var p: SimEntity = Sim.player
	p.brain = null
	var map_id := ""
	var home := Vector3.ZERO
	for mid in GameData.maps:
		for sp in GameData.maps[mid].spawners:
			if sp["monster_id"] == bid and map_id == "":
				map_id = mid
				home = sp["pos"]
	if map_id == "" and MonstersCatalog.WORLD_BOSSES.has(bid):     # Chefe de Mundo (sem spawner): o lugar dele
		map_id = str(MonstersCatalog.WORLD_BOSSES[bid]["map"])
		home = WorldBossSystem.spot(bid)
	if map_id == "":
		push_error("BOSS_BAR: %s sem spawner" % bid)
		get_tree().quit()
		return
	Sim.sync()
	Sim._change_map(p, map_id, home + Vector3(7, 0, 0))
	var arrive := Time.get_ticks_msec() + 2000
	while Time.get_ticks_msec() < arrive:
		Sim.sync()
		p.iframe_left = 1.0
		p.stats.max_hp = 1.0e9
		p.hp = 1.0e9
		await get_tree().process_frame
	Sim.sync()
	var boss: SimEntity = null
	for e: SimEntity in Sim.maps[map_id]["entities"]:
		if e.monster_def != null and e.monster_def.id == bid and e.is_alive():
			boss = e
	if boss == null:
		boss = Sim.spawn_monster(GameData.monsters[bid], map_id, home)
	boss.brain = null
	for e: SimEntity in Sim.maps[map_id]["entities"]:
		if e.kind == SimEntity.Kind.MONSTER and e != boss:
			e.brain = null
	p.position = boss.position + Vector3(0, 0, 7.0)
	boss.face_towards(p.position)
	main.camera.distance = 22.0
	boss.hp = boss.stats.max_hp * 0.55
	boss.phase = mini(1, boss.monster_def.phases.size())
	boss.threat[p.id] = 100.0
	boss.aggro_target = p.id
	await _bar_snap(dir + "/bar_0_luta.png", p, 0.8)
	Sim.sync()
	var s: SkillDef = GameData.skills.get(DevArgs.value("--bar_skill", "mob_drum_frenzy"))
	if s:
		Sim._add_skills(boss, [s.id])
		Sim._start_skill(boss, s, boss.skills.find(s), p.position)
	await _bar_snap(dir + "/bar_1_canal.png", p, s.startup + 1.2 if s else 0.5)
	if DevArgs.has("--bar_raid"):          # investida no mapa do chefe + fala do chefe + aviso: as faixas empilham (hud._stack_top_lane)
		var hud = main.hud
		hud._raid_t = 999.0
		hud.raid_label.text = "Investida: 7 de 12 inimigos na muralha"
		hud.raid_banner.visible = true
		hud._boss_line("%s: Pedra não sangra." % boss.name)
		hud._notify("Aviso de teste: notificação abaixo das faixas")
		await _bar_snap(dir + "/bar_4_raid.png", p, 0.4)
		var r1: Rect2 = hud.boss_bar.get_global_rect()
		var r2: Rect2 = hud.raid_banner.get_global_rect()
		var r3: Rect2 = hud.boss_banner.get_global_rect()
		print("BOSS_BAR raid stack bar=%s raid=%s line=%s overlap=%s" % [r1, r2, r3, r1.intersects(r2) or r2.intersects(r3) or r1.intersects(r3)])
		hud._raid_t = 0.0
	Sim.sync()
	boss.hp = boss.stats.max_hp * 0.2
	boss.phase = boss.monster_def.phases.size()
	boss.threat[p.id] = 100.0
	boss.aggro_target = p.id
	main.controller.toggle_lock(Vector3(9999, 0, 9999))
	var until := Time.get_ticks_msec() + 500
	while Time.get_ticks_msec() < until:
		Sim.sync()
		boss.ward = 0.5                       # foto: como se os lacaios da fase vivessem
		p.iframe_left = 1.0
		await get_tree().process_frame
	await _bar_snap(dir + "/bar_2_trava_ward.png", p, 0.0)
	Sim.sync()
	main.controller.toggle_lock(Vector3.ZERO)
	Sim.reset_boss(boss)
	boss.aggro_target = -1                 # o cérebro largaria o alvo no reset (aqui está desligado)
	await _bar_snap(dir + "/bar_3_reset.png", p, 0.6)
	get_tree().quit()

## Filme do retorno no corpo (C3, plano de combate 2026-11-23). Jogador escondido em Aldara; tudo fora do filme parado e escondido.
## flinch.png: linhas = golpe de 10% e 25% da vida no paladino da direita (o da esquerda é a régua), vindo do centro; colunas = REACT_TIMES.
## poise.png: cima monstro comum, baixo chefe; 5 "membros do grupo" batem 1,5% da vida em revezamento (POISE_EVERY s);
##   a última coluna é um golpe de 6% no chefe. Imprime REACT_FILM poise mob=<quadros encolhido>/<n> boss=<n>/<n>.
## cc_game.png / cc_close.png: preso (raízes), atordoado (estrelas), lento andando em círculo (rastro) e lento de gelo (anel).
const REACT_TIMES := [0.0, 0.03, 0.06, 0.1, 0.15, 0.22, 0.3, 0.4]
const POISE_EVERY := 0.18
const POISE_SHOTS := [0.35, 0.8, 1.25, 1.7, 2.15]

func _react_film(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var parts: String = DevArgs.value("--part", "flinch,poise,cc")
	var p: SimEntity = Sim.player
	p.brain = null
	Sim.sync()
	Sim._change_map(p, "city_aldara", Vector3(4, 0, 34))
	await get_tree().create_timer(1.5).timeout
	Sim.sync()
	for e: SimEntity in Sim.maps[p.map_id]["entities"]:
		if e != p:
			e.brain = null
	var bid: String = DevArgs.value("--boss", "boss_troll_king")
	var mob_id: String = DevArgs.value("--mob", "")
	if mob_id == "":
		for mid in GameData.maps:
			for sp in GameData.maps[mid].spawners:
				var md: MonsterDef = GameData.monsters.get(sp["monster_id"])
				if mob_id == "" and md != null and not md.is_boss and md.level >= 30 and not md.dummy:
					mob_id = md.id
	var right: Vector3 = main.camera.cam.global_basis.x
	right = Vector3(right.x, 0, right.z).normalized()
	var cam_pos: Vector3 = main.camera.cam.global_position
	var flash0 := AccessSettings.flash
	AccessSettings.flash = 0.0 if DevArgs.has("--no_flash") else flash0     # sem o clarão branco a pose aparece nos 1ºs quadros
	if "flinch" in parts:
		await _rf_flinch(dir, p, right, cam_pos)
	if "poise" in parts:
		await _rf_poise(dir, p, right, cam_pos, bid, mob_id)
	if "cc" in parts:
		await _rf_cc(dir, p, right, cam_pos, mob_id)
	AccessSettings.flash = flash0
	print("REACT_FILM_END")
	get_tree().quit()

## Esconde todo boneco fora de `keep` (e as placas de nome/vida).
func _rf_hide(keep: Array) -> void:
	for v in main.views.values():
		var ev: EntityView = v
		var show: bool = keep.has(ev.entity)
		ev.model_root.visible = show
		if not show:
			ev.hide_name_dev()
			if ev.hp_bar:
				ev.hp_bar.visible = false

func _rf_grab() -> Image:
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()

## Recorte de altura `hf` da tela (largura = hf × aspect) centrado no ponto do mundo.
func _rf_crop(img: Image, at: Vector3, hf: float, aspect: float) -> Image:
	var c: Vector2 = main.camera.cam.unproject_position(at)
	var sx := img.get_width() / get_viewport().get_visible_rect().size.x
	var ch := int(img.get_height() * hf)
	var cw := int(ch * aspect)
	var r := Rect2i(int(c.x * sx) - cw / 2, int(c.y * sx) - ch / 2, cw, ch)
	var out := Image.create(cw, ch, false, img.get_format())
	out.fill(Color(0, 0, 0))
	var src := r.intersection(Rect2i(0, 0, img.get_width(), img.get_height()))
	out.blit_rect(img, src, src.position - r.position)
	return out

func _rf_sheet(rows: Array, path: String) -> void:
	var w: int = rows[0][0].get_width()
	var h: int = rows[0][0].get_height()
	var cols := 0
	for r in rows:
		cols = maxi(cols, r.size())
	var sheet := Image.create(w * cols, h * rows.size(), false, rows[0][0].get_format())
	for y in rows.size():
		for x in rows[y].size():
			sheet.blit_rect(rows[y][x], Rect2i(0, 0, w, h), Vector2i(x * w, y * h))
			sheet.fill_rect(Rect2i(x * w, y * h, 1, h), Color(0, 0, 0))
	sheet.save_png(path)
	print("REACT_FILM %s" % path)

func _rf_flinch(dir: String, p: SimEntity, right: Vector3, cam_pos: Vector3) -> void:
	main.camera.distance = 9.0
	var cls: ClassDef = GameData.classes["paladin"]
	var rows: Array = []
	for pct in [10, 25]:
		var pair: Array = []
		for k in 2:
			var b := Sim.spawn_bot(cls, "F%d" % k, p.map_id, p.position + right * (-0.9 + 1.8 * k), 30)
			b.brain = null
			b.ct = {}
			b.buffs.clear()
			b.recompute_stats()
			b.face_towards(Vector3(cam_pos.x, 0, cam_pos.z))
			pair.append(b)
		await get_tree().create_timer(1.0).timeout
		_rf_hide(pair)
		await get_tree().create_timer(0.3).timeout
		Sim.sync()
		var t: SimEntity = pair[1]
		var meas := {}
		var tv: EntityView = main.views.get(t.id)
		if tv and tv.kit and tv.kit.skeleton:
			tv.kit.skeleton.skeleton_updated.connect(_rf_measure.bind(tv.kit.skeleton, right, meas))
		Sim._deal_damage(p, t, int(t.stats.max_hp * pct / 100.0), false, false, "physical")
		var t0 := Time.get_ticks_msec()
		var frames: Array = []
		var busy: Array = []
		for at in REACT_TIMES:
			while (Time.get_ticks_msec() - t0) / 1000.0 < float(at):
				await get_tree().process_frame
			var img: Image = await _rf_grab()
			frames.append(_rf_crop(img, p.position + Vector3(0, 0.55, 0), 0.75, 0.95))
			busy.append(main.views[t.id].flinching() if main.views.has(t.id) else false)
			busy.append("%.2f" % float(meas.get("d", 0.0)))
		rows.append(frames)
		print("REACT_FILM flinch %d%% strength=%.2f busy=%s" % [pct, HitReact.strength(t, int(t.stats.max_hp * pct / 100.0), false, "physical"), busy])
		for b in pair:
			Sim.despawn(b)
		await get_tree().create_timer(0.3).timeout
	_rf_sheet(rows, dir.path_join("flinch.png"))

## Deslocamento (m, para a direita da tela) da cabeça em relação ao quadril, lido depois dos modificadores (skeleton_updated).
func _rf_measure(sk: Skeleton3D, right: Vector3, out: Dictionary) -> void:
	var h := sk.find_bone("head")
	var hip := sk.find_bone("hips")
	if h >= 0 and hip >= 0:
		out["d"] = (sk.global_transform.basis * (sk.get_bone_global_pose(h).origin - sk.get_bone_global_pose(hip).origin)).dot(right)

func _rf_poise(dir: String, p: SimEntity, right: Vector3, cam_pos: Vector3, bid: String, mob_id: String) -> void:
	main.camera.distance = 16.0
	var face := Vector3(cam_pos.x, 0, cam_pos.z)
	var mob := Sim.spawn_monster(GameData.monsters[mob_id], p.map_id, p.position - right * 5.0)
	var boss := Sim.spawn_monster(GameData.monsters[bid], p.map_id, p.position - right * 0.5)
	var group: Array = []
	for k in 5:
		var cid: String = ["paladin", "berserker", "ranger", "elementalist", "bishop"][k]
		var g := Sim.spawn_bot(GameData.classes[cid], "G%d" % k, p.map_id, p.position - (face - p.position).normalized() * 3.0 + right * (k - 2), 30)
		g.brain = null
		group.append(g)
	for e: SimEntity in [mob, boss]:
		e.brain = null
		e.face_towards(face)
	await get_tree().create_timer(1.2).timeout
	_rf_hide([mob, boss])
	await get_tree().create_timer(0.3).timeout
	var mv: EntityView = main.views[mob.id]
	var bv: EntityView = main.views[boss.id]
	var top: Array = []
	var bottom: Array = []
	var n := 0
	var mob_f := 0
	var boss_f := 0
	var t0 := Time.get_ticks_msec()
	var next_hit := 0.0
	var k := 0
	var shot := 0
	while true:
		var el := (Time.get_ticks_msec() - t0) / 1000.0
		if el > 2.4:
			break
		Sim.sync()
		if el >= next_hit:
			next_hit += POISE_EVERY
			var g: SimEntity = group[k % group.size()]
			k += 1
			for e: SimEntity in [mob, boss]:
				e.hp = e.stats.max_hp
				Sim._deal_damage(g, e, maxi(1, int(e.stats.max_hp * 0.015)), false, false, "physical")
				e.face_towards(face)
		var img: Image = await _rf_grab()
		n += 1
		mob_f += 1 if mv.flinching() else 0
		boss_f += 1 if bv.flinching() else 0
		if shot < POISE_SHOTS.size() and el >= float(POISE_SHOTS[shot]):
			shot += 1
			top.append(_rf_crop(img, mob.position + Vector3(0, 1.0, 0), 0.6, 0.75))
			bottom.append(_rf_crop(img, boss.position + Vector3(0, 2.0, 0), 0.6, 0.75))
	print("REACT_FILM poise mob=%d/%d boss=%d/%d (golpes de 1,5%% a cada %.2f s)" % [mob_f, n, boss_f, n, POISE_EVERY])
	await get_tree().create_timer(0.5).timeout
	Sim.sync()
	boss.hp = boss.stats.max_hp
	Sim._deal_damage(group[0], boss, int(boss.stats.max_hp * 0.06), false, false, "physical")
	await get_tree().create_timer(0.06).timeout
	var big: Image = await _rf_grab()
	print("REACT_FILM poise big_hit boss_flinch=%s" % bv.flinching())
	top.append(_rf_crop(big, mob.position + Vector3(0, 1.0, 0), 0.6, 0.75))
	bottom.append(_rf_crop(big, boss.position + Vector3(0, 2.0, 0), 0.6, 0.75))
	_rf_sheet([top, bottom], dir.path_join("poise.png"))
	for e in [mob, boss] + group:
		Sim.despawn(e)
	await get_tree().create_timer(0.3).timeout

func _rf_cc(dir: String, p: SimEntity, right: Vector3, cam_pos: Vector3, mob_id: String) -> void:
	var face := Vector3(cam_pos.x, 0, cam_pos.z)
	var cls: ClassDef = GameData.classes["paladin"]
	var subs: Array = []
	for k in 4:
		var e := Sim.spawn_monster(GameData.monsters[mob_id], p.map_id, p.position + right * (-5.0 + 2.0 * k))
		e.brain = null
		e.face_towards(face)
		subs.append(e)
	var ally := Sim.spawn_bot(cls, "R", p.map_id, p.position + (face - p.position).normalized() * 2.5 - right * 3.5, 30)
	ally.brain = null
	ally.face_towards(face)
	subs[0].debuffs.append({"kind": "root", "remaining": 999.0})
	ally.debuffs.append({"kind": "root", "remaining": 999.0})
	subs[1].set_state(SimEntity.State.STUNNED, 999.0)
	subs[2].debuffs.append({"kind": "slow", "remaining": 999.0, "pct": 30.0})
	subs[3].debuffs.append({"kind": "slow", "remaining": 999.0, "pct": 30.0, "frost": true})
	await get_tree().create_timer(1.0).timeout
	_rf_hide(subs + [ally])
	var walk_c: Vector3 = subs[2].position
	for cam in [[24.0, "cc_game.png"], [12.0, "cc_close.png"]]:
		main.camera.distance = float(cam[0])
		var t0 := Time.get_ticks_msec()
		var img: Image
		while (Time.get_ticks_msec() - t0) / 1000.0 < 2.2:
			Sim.sync()
			var a := (Time.get_ticks_msec() - t0) / 1000.0 * 1.4
			var w: SimEntity = subs[2]
			var to := walk_c + Vector3(cos(a), 0, sin(a)) * 1.4
			w.velocity = (to - w.position) * 60.0
			w.position = to
			w.face_towards(to + Vector3(-sin(a), 0, cos(a)))
			w.state = SimEntity.State.MOVING
			subs[1].set_state(SimEntity.State.STUNNED, 999.0)
			img = await _rf_grab()
		var full: Image = _rf_crop(img, p.position - right * 2.0 + Vector3(0, 0.8, 0), 0.55 if cam[0] > 20.0 else 0.8, 1.9)
		full.save_png(dir.path_join(str(cam[1])))
		print("REACT_FILM %s" % dir.path_join(str(cam[1])))
	for e in subs + [ally]:
		Sim.despawn(e)

func _bar_snap(path: String, p: SimEntity, wait: float) -> void:
	var until := Time.get_ticks_msec() + int(wait * 1000.0)
	while Time.get_ticks_msec() < until:
		Sim.sync()
		p.iframe_left = 1.0
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	var bar: BossBar = main.hud.boss_bar
	print("BOSS_BAR %s visible=%s cast=%s" % [path, bar.visible, bar._cast.text if bar._cast.visible else "-"])

func _lock_snap(path: String, p: SimEntity, boss: SimEntity) -> void:
	Sim.sync()
	p.hp = p.stats.max_hp
	boss.hp = boss.stats.max_hp
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("LOCK_SHOT " + path)


## Revisão da metamorfose de monstro (ShiftSystem): jogador imortal no Bosque dos Xamãs ao lado de um shaman_shifter, forma
## forçada (--form) ou as três em sequência. Grava <pasta>/shift_<forma>_0_antes .. _4_volta.png e imprime SHIFT_SHOT.
func _shift_shot(dir: String, only: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	var spot := _grove_spot("shaman_shifter")
	await _grove_enter(p, spot + Vector3(0, 0, 4.5))
	var forms: Array = ["bear", "wolf", "hawk"] if only == "" else [only]
	main.camera.distance = float(DevArgs.value("--shift_cam", "15"))
	for f: String in forms:
		var fid := "shaman_" + f
		_grove_clear(spot, 30.0)
		p.stealth_left = 0.0
		p.position = spot + Vector3(0, 0, 8.0 if f == "wolf" else 4.5)     # lobo: na borda do aggro, corre furtivo até o bote
		main.camera.distance = float(DevArgs.value("--shift_cam", "19" if f == "wolf" else "15"))
		var s := Sim.spawn_monster(GameData.monsters["shaman_shifter"], "field_grove", spot)
		var brain = s.brain
		s.brain = null
		s.face_towards(p.position)
		p.last_target_id = s.id
		await _grove_hold(p, 1.2)
		await _shift_snap(dir, f, "0_antes", s)
		Sim.sync()
		s.brain = brain
		s.aggro_target = p.id
		s.aggro_timer = Balance.AGGRO_LOSE_TIME
		s.shift_pick = fid
		s.shift_left = Balance.SHIFT_CAST_S
		Events.post(&"monster_shift", s.id, fid, "cast")
		await _grove_hold(p, Balance.SHIFT_CAST_S * 0.55)
		await _shift_snap(dir, f, "1_conjura", s)
		var t_end := Time.get_ticks_msec() + 4000
		while s.shift_base == null and Time.get_ticks_msec() < t_end:
			await _grove_hold(p, 0.0)
		if f == "wolf":
			await _grove_hold(p, 0.15)
			await _shift_snap(dir, f, "2_forma", s)       # furtivo: quase transparente
			await get_tree().create_timer(0.35).timeout
			if s.stealth_left > 0.0:
				await _shift_snap(dir, f, "2b_furtivo", s)
			Sim.sync()
			var hp0 := p.hp
			t_end = Time.get_ticks_msec() + 6000
			while s.stealth_left > 0.0 and Time.get_ticks_msec() < t_end:     # sem reencher a vida: mede o 1º golpe
				Sim.sync()
				await get_tree().process_frame
			await get_tree().create_timer(0.3).timeout      # o golpe sai da furtividade no início; o dano vem no ativo
			Sim.sync()
			print("SHIFT_SHOT wolf ambush stealth_left=%.2f first_hit=%.0f" % [s.stealth_left, hp0 - p.hp])
			await _shift_snap(dir, f, "3_emboscada", s)
			hp0 = p.hp
			await get_tree().create_timer(2.5).timeout
			Sim.sync()
			print("SHIFT_SHOT wolf next_hits_2.5s=%.0f" % (hp0 - p.hp))
		elif f == "hawk":
			await _grove_hold(p, 0.6)
			await _shift_snap(dir, f, "2_forma", s)
			var d0 := p.position.distance_to(s.position)
			var walk := Time.get_ticks_msec() + 2600
			var shot := false
			while Time.get_ticks_msec() < walk:          # o jogador avança no gavião: ele recua entre os tiros
				Sim.sync()
				var to := s.position - p.position
				to.y = 0.0
				if to.length() > 2.0:
					p.position += to.normalized() * 4.0 * get_process_delta_time()
					p.face_towards(s.position)
				await _grove_hold(p, 0.0)
				if not shot and walk - Time.get_ticks_msec() < 1600 and s.basic_cd > 0.0 and s.state == SimEntity.State.MOVING:
					shot = true                                  # recuando depois do tiro
					await _shift_snap(dir, f, "3_distancia", s)
				if Engine.get_process_frames() % 20 == 0:
					print("SHIFT_SHOT hawk d=%.2f home=%.2f cd=%.2f aggro=%d p=%d state=%d act=%s basic=%s brain=%s" % [p.position.distance_to(s.position), s.position.distance_to(s.home_position), s.basic_cd, s.aggro_target, p.id, s.state, s.can_act(), s.basic_skill.id if s.basic_skill else "-", s.brain != null])
			print("SHIFT_SHOT hawk dist_start=%.2f dist_end=%.2f shot=%s" % [d0, p.position.distance_to(s.position), shot])
			if not shot:
				await _shift_snap(dir, f, "3_distancia", s)
		else:
			await _grove_hold(p, 0.6)
			await _shift_snap(dir, f, "2_forma", s)
			await _grove_hold(p, 1.6)
			await _shift_snap(dir, f, "3_luta", s)
		# sai de combate: jogador furtivo (o monstro perde o alvo) até voltar à base
		Sim.sync()
		p.stealth_left = 1.0e9
		s.aggro_target = -1
		s.threat.clear()
		t_end = Time.get_ticks_msec() + int((Balance.SHIFT_REVERT_S + 12.0) * 1000.0)
		while s.shift_base != null and Time.get_ticks_msec() < t_end:
			await _grove_hold(p, 0.0)
		Sim.sync()
		p.position = s.position + Vector3(0, 0, 4.5)        # câmera volta para o xamã (o jogador continua furtivo)
		await _grove_hold(p, 0.45)
		print("SHIFT_SHOT %s reverted=%s name=%s" % [f, s.shift_base == null, s.name])
		await _shift_snap(dir, f, "4_volta", s)
		Sim.sync()
		Sim.despawn(s)
	p.stealth_left = 0.0
	print("SHIFT_SHOT_END")
	get_tree().quit()

func _shift_snap(dir: String, f: String, tag: String, s: SimEntity) -> void:
	Sim.sync()
	await RenderingServer.frame_post_draw
	var path := dir.path_join("shift_%s_%s.png" % [f, tag])
	get_viewport().get_texture().get_image().save_png(path)
	var v = main.views.get(s.id)
	print("SHIFT_SHOT %s def=%s name=%s stealth=%.2f shift_left=%.2f view=%s -> %s" % [tag, s.monster_def.id, s.name, s.stealth_left, s.shift_left, v != null, path])

## Revisão do Arquidruida (boss_archdruid): Enlaçar (aviso roxo) e as fases de 75/50/25% com 2 aliados. <pasta>/boss_*.png.
func _grove_boss_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	var home := _grove_spot("boss_archdruid")
	await _grove_enter(p, home + Vector3(0, 0, 7))
	var m: Dictionary = Sim.maps["field_grove"]
	var boss: SimEntity = null
	for e: SimEntity in m["entities"]:
		if e.monster_def != null and e.monster_def.id == "boss_archdruid" and e.is_alive():
			boss = e
	if boss == null:
		boss = Sim.spawn_monster(GameData.monsters["boss_archdruid"], "field_grove", home)
	_grove_clear(home, 40.0, boss)
	p.position = boss.position + Vector3(0, 0, 6)
	var allies: Array = []
	for i in 2:
		var b: SimEntity = Sim.spawn_bot(GameData.classes[["paladin", "bishop"][i]], "Aliado %d" % i, "field_grove", boss.position + Vector3(-3.0 + 6.0 * i, 0, 4.0), boss.level)
		b.stats.max_hp = 1.0e9
		b.hp = 1.0e9
		Sim.party_invite(p, b)
		allies.append(b)
	boss.aggro_target = p.id
	boss.aggro_timer = Balance.AGGRO_LOSE_TIME
	p.last_target_id = boss.id
	main.camera.distance = float(DevArgs.value("--shift_cam", "22"))
	await _grove_hold(p, 1.0, allies)
	# Enlaçar forçado no jogador: aviso roxo (gramática de controle)
	Sim.sync()
	var s: SkillDef = GameData.skills["mob_entangle"]
	if boss.skills.find(s) < 0:
		Sim._add_skills(boss, [s.id])
	boss.face_towards(p.position)
	if boss.state == SimEntity.State.CASTING:
		Sim._end_skill(boss)
	Sim._start_skill(boss, s, boss.skills.find(s), p.position)
	await _grove_hold(p, s.startup * 0.6, allies)
	await _boss_snap(dir, "0_enlacar", boss)
	await _grove_hold(p, 1.5, allies)
	for row in [[0.74, "1_lobos"], [0.49, "2_ursos"], [0.24, "3_arvores"]]:
		Sim.sync()
		boss.hp = boss.stats.max_hp * float(row[0])
		await _grove_hold(p, 1.8, allies)
		var n := 0
		for e: SimEntity in m["entities"]:
			if e.boss_id == boss.id and e.is_alive():
				n += 1
		print("GROVE_BOSS %s hp=%.0f%% summons=%d" % [row[1], 100.0 * boss.hp / boss.stats.max_hp, n])
		await _boss_snap(dir, str(row[1]), boss)
	print("GROVE_BOSS_END")
	get_tree().quit()

func _boss_snap(dir: String, tag: String, boss: SimEntity) -> void:
	Sim.sync()
	await RenderingServer.frame_post_draw
	var path := dir.path_join("boss_%s.png" % tag)
	get_viewport().get_texture().get_image().save_png(path)
	print("GROVE_BOSS %s state=%d -> %s" % [tag, boss.state, path])

## Ponto do 1º spawner de `mid` no Bosque dos Xamãs.
func _grove_spot(mid: String) -> Vector3:
	for sp in GameData.maps["field_grove"].spawners:
		if sp["monster_id"] == mid:
			return sp["pos"]
	push_error("GROVE: %s sem spawner" % mid)
	return Vector3.ZERO

## Leva o jogador (imortal) ao Bosque e espera o mapa montar; nada renasce no meio das fotos.
func _grove_enter(p: SimEntity, at: Vector3) -> void:
	Sim.sync()
	Sim._change_map(p, "field_grove", at)
	await _grove_hold(p, 2.0)
	Sim.sync()
	Sim.maps["field_grove"]["spawners"].clear()

## Tira monstros (fora `keep`) num raio do ponto para a foto ficar limpa.
func _grove_clear(at: Vector3, r: float, keep: SimEntity = null) -> void:
	Sim.sync()
	for e: SimEntity in Sim.maps["field_grove"]["entities"].duplicate():
		if e != keep and e.kind == SimEntity.Kind.MONSTER and e.position.distance_to(at) < r:
			Sim.despawn(e)

## Espera `sec` s com o jogador (e aliados) imortais; 0 = um quadro.
func _grove_hold(p: SimEntity, sec: float, extra: Array = []) -> void:
	var end := Time.get_ticks_msec() + int(sec * 1000.0)
	while true:
		Sim.sync()
		p.stats.max_hp = 1.0e9
		p.hp = 1.0e9
		for b: SimEntity in extra:
			b.hp = b.stats.max_hp
		await get_tree().process_frame
		if Time.get_ticks_msec() >= end:
			break

## --world_boss=<id>[,<id>...] [--world_boss_shot=<pasta>] (chefes de mundo, momentos-do-mundo §10; SÓ PARA TESTE até a onda 5).
## Sem pasta: o 1º chefe nasce a 12 m do jogador, no mapa dele, e o jogo segue (lutar à mão).
## Com pasta: para cada chefe vai ao lugar provisório (MonstersCatalog.WORLD_BOSSES), põe 7 bots do nível dele lutando
## (cérebro da boss_probe), espera a luta engatar, força a assinatura e tira a foto no meio do aviso (+ uma da luta). Sai no fim.
func _world_boss(ids: Array, shot_dir: String) -> void:
	var p: SimEntity = Sim.player
	if shot_dir == "":
		var md: MonsterDef = GameData.monsters.get(str(ids[0]))
		if md == null or not MonstersCatalog.WORLD_BOSSES.has(md.id):
			push_error("WORLD_BOSS: %s não é chefe de mundo" % str(ids[0]))
			return
		Sim.sync()
		var at: Vector3 = p.position + p.forward() * 12.0
		var b := Sim.spawn_monster(md, p.map_id, MapGeometry.random_walkable(Sim, Sim.maps[p.map_id]["def"], at, 2.0))
		print("WORLD_BOSS %s nasceu em %s (%s)" % [md.id, p.map_id, str(b.position)])
		return
	DirAccess.make_dir_recursive_absolute(shot_dir)
	var probe = load("res://tools/tests/boss_probe.gd")
	for bid in ids:
		var md: MonsterDef = GameData.monsters.get(str(bid))
		if md == null or not MonstersCatalog.WORLD_BOSSES.has(md.id):
			print("WORLD_BOSS %s: não é chefe de mundo" % bid)
			continue
		var wb: Dictionary = MonstersCatalog.WORLD_BOSSES[md.id]
		var mid: String = wb["map"]
		var home := Vector3(float(wb["at"][0]), 0.0, float(wb["at"][1]))
		Sim.sync()
		Sim._change_map(p, mid, home + Vector3(0, 0, 11.0))
		var arrive := Time.get_ticks_msec() + 2500
		while Time.get_ticks_msec() < arrive:
			Sim.sync()
			p.iframe_left = 1.0
			await get_tree().process_frame
		Sim.sync()
		var m: Dictionary = Sim.maps[mid]
		m["spawners"].clear()
		for e in m["entities"].duplicate():
			if e != p and e.kind != SimEntity.Kind.NPC:
				Sim.despawn(e)
		m["hazards"] = []
		p.brain = null
		p.level = maxi(p.level, md.level)
		var boss := Sim.spawn_monster(md, mid, home)
		var classes: Array = GameData.classes.keys()
		classes.sort()
		var bots: Array = []
		for i in range(7):
			var ang := TAU * float(i) / 7.0
			var bot := Sim.spawn_bot(GameData.classes[classes[i % classes.size()]], "Teste%d" % i, mid, home + Vector3(cos(ang), 0, sin(ang)) * 7.0, md.level)
			var sb = probe.StayBrain.new()
			sb.setup(bot, Sim.rng)
			sb.boss_id = boss.id
			sb.personality = 1.0
			bot.brain = sb
			bots.append(bot)
		boss.aggro_target = bots[0].id
		boss.aggro_timer = 5.0
		var fight_until := Time.get_ticks_msec() + 6000
		while Time.get_ticks_msec() < fight_until:
			Sim.sync()
			p.iframe_left = 1.0
			p.hp = p.stats.max_hp
			p.position = boss.position + Vector3(0, 0, 5.0)
			main.camera.distance = 30.0
			_wb_hide_popups()
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_luta.png" % [shot_dir, md.id])
		Sim.sync()
		var sig: SkillDef = null
		for s: SkillDef in boss.skills:
			if s != null and s.boss_signature:
				sig = s
		var warn := 1.5
		if sig:
			var aim: Vector3 = bots[2].position if bots[2].is_alive() else p.position
			boss.cooldowns.erase(sig.id)
			Sim._start_skill(boss, sig, boss.skills.find(sig), aim)
			var fx := sig.effects
			for k in ["barrage", "islands", "mark"]:
				if fx.get(k) is Dictionary:
					warn = float(fx[k].get("delay", fx[k].get("time", 1.5)))
		var until := Time.get_ticks_msec() + int((sig.startup if sig else 0.0) * 1000.0 + warn * 600.0)
		while Time.get_ticks_msec() < until:
			Sim.sync()
			p.iframe_left = 1.0
			p.hp = p.stats.max_hp
			p.position = boss.position + Vector3(0, 0, 5.0)
			_wb_hide_popups()
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := "%s/%s_assinatura.png" % [shot_dir, md.id]
		get_viewport().get_texture().get_image().save_png(path)
		print("WORLD_BOSS_SHOT %s %s hazards=%d hp=%.0f%% -> %s" % [md.id, sig.id if sig else "-", (m.get("hazards", []) as Array).size(), 100.0 * boss.hp / boss.stats.max_hp, path])
		for e in m["entities"].duplicate():
			if e != p and e.kind != SimEntity.Kind.NPC:
				Sim.despawn(e)
		m["hazards"] = []
	get_tree().quit()

## Foto de revisão: esconde convites que abrem sozinhos por cima da luta (guilda dos bots).
func _wb_hide_popups() -> void:
	for l: Label in main.hud.find_children("*", "Label", true, false):
		if l.visible and l.text.contains("convidou"):
			var n: Node = l
			while n != null and n != main.hud and not (n is PanelContainer or n is Panel):
				n = n.get_parent()
			if n is CanvasItem:
				(n as CanvasItem).visible = false

## --moments_shot=<pasta> (momentos-do-mundo §3.3/§8): a_aviso.png (chat + faixa), b_mapa.png (marca no mapa grande),
## c_luta.png (Javali Ancestral com os bots da faixa chegando; imprime quantos chegaram), d_caravana.png, e_feira.png,
## f_acampamento.png. Usa os caminhos de verdade (WorldBossSystem/ChainSystem), sem save.
func _moments_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	await _wait_s(1.0)
	Sim.sync()
	if p.map_id != "city_aldara":
		Sim._change_map(p, "city_aldara", Vector3(2.0, 0.0, 6.0))
		await _wait_s(2.5)
	Sim.sync()
	p.level = maxi(p.level, 8)
	p.position = Vector3(2.0, 0.0, 6.0)
	Sim.world_boss_warn("ancestral_boar", 100.0)
	await _wait_s(2.0)
	await _moments_png(dir, "a_aviso")
	main.hud.toggle_world_map()
	await _wait_s(1.0)
	await _moments_png(dir, "b_mapa")
	main.hud.toggle_world_map()
	# nasce; bots da faixa no Vale (e na vila) correm para lá
	Sim.sync()
	var boss: SimEntity = Sim.world_boss_spawn("ancestral_boar")
	if boss == null:
		print("MOMENTS_SHOT: chefe não nasceu")
		get_tree().quit()
		return
	var classes: Array = GameData.classes.keys()
	classes.sort()
	var bots: Array = []
	for i in 8:
		var from := Vector3(-30.0 + 6.0 * i, 0.0, 30.0 - 3.0 * i)
		var b := Sim.spawn_bot(GameData.classes[classes[i % classes.size()]], "Caçador%d" % i, "city_aldara", MapGeometry.random_walkable(Sim, Sim.maps["city_aldara"]["def"], from, 4.0), 8 + i % 3)
		bots.append(b)
	var spot := boss.position
	var until := Time.get_ticks_msec() + 26000
	var close := 0
	while Time.get_ticks_msec() < until:
		Sim.sync()
		p.iframe_left = 1.0
		p.hp = p.stats.max_hp
		p.position = spot + Vector3(0.0, 0.0, 9.0)
		close = bots.filter(func(b): return b.is_alive() and b.position.distance_to(boss.position) <= Balance.WORLD_BOSS_ARRIVE_M).size()
		if close >= 6 and Time.get_ticks_msec() > until - 18000:
			break
		_wb_hide_popups()
		await get_tree().process_frame
	main.camera.distance = 30.0
	await _wait_s(0.6)
	await _moments_png(dir, "c_luta")
	print("MOMENTS_SHOT luta: %d de %d bots chegaram (%.0f m)" % [close, bots.size(), Balance.WORLD_BOSS_ARRIVE_M])
	Sim.sync()
	WorldBossSystem.despawn(Sim, "shot")
	for b in bots:
		Sim.despawn(b)
	main.camera.distance = 24.0
	# caravana (passo da cadeia) no ponto mais perto
	var def: MapDef = Sim.maps["city_aldara"]["def"]
	var pt: Vector3 = def.road_events[0]["pos"]
	p.position = MapGeometry.random_walkable(Sim, def, pt + (def.town_center - pt).normalized() * 45.0, 3.0)
	var m: Dictionary = Sim.maps["city_aldara"]
	RoadEventSystem.finish(Sim, m, "expired")
	Sim.chain_start("campina", 0)
	await _wait_s(0.3)
	Sim.sync()
	p.position = pt + (def.town_center - pt).normalized() * 9.0
	await _wait_s(2.5)
	await _moments_png(dir, "d_caravana")
	Sim.sync()
	var ev: Dictionary = RoadEventSystem.state(Sim, m)["active"]
	if not ev.is_empty():
		ev["credit"][p.id] = true
	RoadEventSystem.finish(Sim, m, "resolved")      # chegou: Feira
	p.position = Vector3(0.5, 0.0, 4.0)
	await _wait_s(3.0)
	await _moments_png(dir, "e_feira")
	Sim.sync()
	ChainSystem.end_mark(Sim, "campina", "ended")
	ChainSystem.state(Sim, "campina")["cool"] = 0.0
	Sim.chain_start("campina", 1)
	Sim.sync()
	RoadEventSystem.finish(Sim, m, "failed")         # caiu: Acampamento Bandido
	var camp: Vector3 = Sim.chain_status("city_aldara")["pos"]
	p.position = MapGeometry.random_walkable(Sim, def, camp + (def.town_center - camp).normalized() * 6.0, 2.0)
	var stop := Time.get_ticks_msec() + 3000
	while Time.get_ticks_msec() < stop:
		Sim.sync()
		p.iframe_left = 1.0
		p.hp = p.stats.max_hp
		await get_tree().process_frame
	await _moments_png(dir, "f_acampamento")
	print("MOMENTS_SHOT ok -> %s" % dir)
	get_tree().quit()

func _wait_s(s: float) -> void:
	var until := Time.get_ticks_msec() + int(s * 1000.0)
	while Time.get_ticks_msec() < until:
		Sim.sync()
		if Sim.player:
			Sim.player.iframe_left = 1.0
		await get_tree().process_frame

## --boss_arrow_shot=<pasta> (BossArrow): a_portal.png (Alce avisado na Floresta: seta no portal do caminho),
## b_mesmo_mapa.png (Javali avisado na Campina, fora da tela), c_vivo.png (Javali vivo), d_mapa.png (mapa grande). Sai no fim.
func _boss_arrow_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	await _wait_s(1.0)
	Sim.sync()
	if p.map_id != "city_aldara":
		Sim._change_map(p, "city_aldara", Vector3(2.0, 0.0, 6.0))
		await _wait_s(2.5)
	Sim.sync()
	p.level = maxi(p.level, 12)
	p.position = Vector3(2.0, 0.0, 6.0)
	Sim.world_boss_warn("ancient_elk", 100.0)
	await _wait_s(1.5)
	print("BOSS_ARROW portal: ", BossArrow.target(Sim.world_boss_status(), p))
	await _moments_png(dir, "a_portal")
	Sim.sync()
	Sim.world_boss_warn("ancestral_boar", 100.0)
	await _wait_s(1.5)
	print("BOSS_ARROW mesmo mapa: ", BossArrow.target(Sim.world_boss_status(), p))
	await _moments_png(dir, "b_mesmo_mapa")
	Sim.sync()
	var boss: SimEntity = Sim.world_boss_spawn("ancestral_boar")
	await _wait_s(1.5)
	print("BOSS_ARROW vivo: ", boss != null, " ", BossArrow.target(Sim.world_boss_status(), p))
	await _moments_png(dir, "c_vivo")
	main.hud.toggle_world_map()
	await _wait_s(1.0)
	await _moments_png(dir, "d_mapa")
	get_tree().quit()

func _moments_png(dir: String, fname: String) -> void:
	_wb_hide_popups()
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, fname])

## Filme do ambiente: o jogador ao lado de uma fogueira do mapa, 10 quadros (copas, grama, chama, faíscas, fumaça).
## Imprime `ENV_FILM fires=<n> lights=<n>` para conferir quantas fogueiras o MapBuilder achou.
func _env_film(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p: SimEntity = Sim.player
	p.brain = null
	var map_id: String = DevArgs.value("--env_map", "city_aldara")
	Sim.sync()
	Sim._change_map(p, map_id, p.position if p.map_id == map_id else GameData.maps[map_id].spawn_point)
	await get_tree().create_timer(1.0).timeout
	var fx: FireFx = main.map_node.get_node_or_null("FireFx") if main.map_node else null
	var lights: Array = fx.find_children("*", "OmniLight3D", false, false) if fx else []
	print("ENV_FILM fires=%d lights=%d" % [lights.size(), lights.size()])
	if DevArgs.flag("--env_at"):          # --env_at=x,z: ponto fixo (árvores, grama) no lugar da fogueira
		var xz := DevArgs.value("--env_at").split(",")
		Sim.sync()
		p.position = Vector3(float(xz[0]), 0.0, float(xz[1]))
	elif not lights.is_empty():
		var k: int = clampi(int(DevArgs.value("--env_fire", "0")), 0, lights.size() - 1)
		var lp: Vector3 = (lights[k] as Node3D).global_position
		Sim.sync()
		p.position = Vector3(lp.x + 2.5, 0.0, lp.z + 2.5)
	await get_tree().create_timer(2.5).timeout
	var shots: Array[Image] = []
	for i in range(6):
		var img := get_viewport().get_texture().get_image()
		img.save_png(dir.path_join("env_%02d.png" % i))
		shots.append(img)
		await get_tree().create_timer(0.2).timeout
	# folha 3x2 do miolo da tela (perto do jogador), para comparar os quadros lado a lado
	var sz := shots[0].get_size()
	var crop := Rect2i(sz.x / 2 - 420, sz.y / 2 - 300, 840, 520)
	var sheet := Image.create(crop.size.x * 3, crop.size.y * 2, false, shots[0].get_format())
	for i in range(shots.size()):
		sheet.blit_rect(shots[i], crop, Vector2i((i % 3) * crop.size.x, (i / 3) * crop.size.y))
	sheet.save_png(dir.path_join("env_sheet.png"))
	print("ENV_FILM_END")
	get_tree().quit()

## Foto da tela "Fim do Jogo" (Ato V, §8.5/AC5-17): o epílogo e os créditos no meio da rolagem; imprime GAME_END_SHOT e sai.
func _game_end_shot(path: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var hud = main.hud
	hud.show_game_end()
	var scr: GameEndScreen = hud.game_end_screen
	await get_tree().create_timer(GameEndScreen.FADE_IN + 0.4).timeout     # fade de entrada + layout
	scr.seek(2.0)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	scr.seek(GameEndScreen.STORY_S + 9.0)
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path2 := path.replace(".png", "_creditos.png")
	get_viewport().get_texture().get_image().save_png(path2)
	print("GAME_END_SHOT %s %s lines=%d seen_before=%s" % [path, path2, GameEndScreen.credit_lines().size(), Sim.player.game_end_seen])
	scr._on_continue()
	await get_tree().process_frame
	print("GAME_END_SHOT continuar seen_after=%s screen=%s" % [Sim.player.game_end_seen, hud.game_end_screen != null])
	get_tree().quit()

## --theme_dg_shot=<pasta> (masmorras-tematicas §3.7): jogador 24 com grupo na porta do Mosteiro do Pico Gelado (field_ruins):
## a_door_locked (Heroica trancada), b_door_heroic (Normal vencida + nível 60, Heroica marcada; só foto), c_inside (Entrar na Normal:
## rastreador "Alas" e o anúncio da ala no chat). Imprime THEME_DG_SHOT.
func _theme_dg_shot(dir: String) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var p := Sim.player
	var hud = main.hud
	await get_tree().create_timer(2.0).timeout
	Sim.sync()
	var id := "dg_frost_abbey"
	var host := str(MapsCatalog.THEME_DUNGEONS[id]["entrance"])
	p.level = 24
	if p.build_id == "":
		p.build_id = str(p.class_def.builds[0]["id"])
	p.recompute_stats()
	p.heal_full()
	var back: Array = ThemeDungeonSystem.layout(id)["back"]
	var spot: Vector3 = back[1]
	if p.map_id != host:
		PortalSystem.change_map(Sim, p, host, spot)
	p.position = spot
	for b: SimEntity in Sim.entities.values():
		if Sim.party_members(p).size() >= 3:
			break
		if b.kind == SimEntity.Kind.BOT and b.party_id < 0 and b.is_alive():
			Sim.party_invite(p, b)
			PartySystem.party_accept(Sim, b)
	p.dungeon60 = {}
	Events.flush(Sim)
	main.camera.distance = 14.0
	var shot := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join(n + ".png"))
		print("THEME_DG_SHOT %s" % n)
	await get_tree().create_timer(2.5).timeout
	var ui = hud.npc_ui
	print("THEME_DG_SHOT door=%s near=%s party=%d" % [hud.tdg_door, Sim.theme_dg_door_near(p), Sim.party_members(p).size()])
	ui.open_theme_dg_door(id)
	await shot.call("a_door_locked")
	Sim.sync()
	p.dungeon60 = {id: {"normal": true, "heroic": false}}
	p.level = Balance.THEME_DG_HEROIC_LEVEL
	ThemeDgDoorUi.sel = "heroic"
	ui._rebuild()
	await shot.call("b_door_heroic")
	Sim.sync()
	p.dungeon60 = {}
	p.level = 24
	p.recompute_stats()
	ThemeDgDoorUi.sel = "normal"
	ThemeDgDoorUi._enter(ui)
	print("THEME_DG_SHOT enter msg=\"%s\" run=%s" % [ThemeDgDoorUi.msg, ThemeDungeonSystem.is_run(Sim)])
	Events.flush(Sim)
	await get_tree().create_timer(3.0).timeout
	Sim.sync()
	print("THEME_DG_SHOT tracker=\"%s\"" % Sim.theme_dg_tracker())
	await shot.call("c_inside")
	print("THEME_DG_SHOT ok")
	get_tree().quit()
