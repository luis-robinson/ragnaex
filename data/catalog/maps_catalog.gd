class_name MapsCatalog
extends RefCounted
## Zonas estilo Erenshor (Blender → data/zones/*.json): Vale de Aldara (cidade murada + Campina 1-10),
## Floresta (10-20) e Ruínas (20-30). Aqui ficam nomes, falas, cores e população; o layout vem do JSON.
## Paleta inspirada em Tree of Savior: pastel quente, pedra creme, verdes suaves.

const C_STONE := Color(0.86, 0.80, 0.68)
const C_ROOF := Color(0.80, 0.42, 0.34)
const C_ROOF2 := Color(0.45, 0.55, 0.72)
const C_WOOD := Color(0.55, 0.40, 0.27)
const C_TREE := Color(0.40, 0.66, 0.38)
const C_TREE_DARK := Color(0.30, 0.52, 0.34)
const C_ROCK := Color(0.62, 0.60, 0.58)
const C_RUIN := Color(0.70, 0.68, 0.62)

static func _mk(d: Dictionary) -> MapDef:
	var m := MapDef.new()
	CatalogUtil.fill(m, d)
	return m

static func _ob(kind: String, x: float, z: float, sx: float, sy: float, sz: float, color: Color, rot: float = 0.0, solid: bool = true) -> Dictionary:
	return {"kind": kind, "pos": Vector3(x, 0, z), "size": Vector3(sx, sy, sz), "rot": rot, "color": color, "solid": solid}

static func _house(x: float, z: float, w: float, d: float, rot: float = 0.0, roof: Color = C_ROOF) -> Dictionary:
	var o := _ob("house", x, z, w, 3.2, d, C_STONE, rot)
	o["roof"] = roof
	return o

static func _tree(x: float, z: float, s: float = 1.0, dark: bool = false) -> Dictionary:
	return _ob("tree", x, z, 1.6 * s, 3.5 * s, 1.6 * s, C_TREE_DARK if dark else C_TREE)

static func _rock(x: float, z: float, s: float = 1.0) -> Dictionary:
	return _ob("rock", x, z, 1.4 * s, 0.9 * s, 1.2 * s, C_ROCK)

static func _npc(id: String, name: String, x: float, z: float, role: String, color: Color, dialog: Array, facing: float = 180.0, shop: Array = []) -> Dictionary:
	return {"id": id, "name": name, "pos": Vector3(x, 0, z), "role": role, "color": color, "dialog": dialog, "facing": facing, "shop": shop}

static func _portal(id: String, x: float, z: float, target: String, tx: float, tz: float, label: String) -> Dictionary:
	return {"id": id, "pos": Vector3(x, 0, z), "radius": 1.8, "target_map": target, "target_pos": Vector3(tx, 0, tz), "label": label}

static func _sp(monster: String, x: float, z: float, radius: float, count: int, respawn: float = 14.0) -> Dictionary:
	return {"monster_id": monster, "pos": Vector3(x, 0, z), "radius": radius, "count": count, "respawn": respawn}

static func build() -> Array:
	var out: Array = [_aldara(), _hollow(), _crab_beach(), _grove(), _forest(), _ruins(), _elf_city(), _port(), _coast(), _steppe(), _kharzun(), _kharzun_citadel(), _lumeria(), _perfume(), _parade(), _rift_garden(), _semeadura(), _living_fields(), _spore_wood(), _hive_core(), _concordia(), _ash_fields(), _bronze_forges(), _throne_citadel()]
	if marsh_ready():
		out.append(_marsh())
	if oaths_ready():
		out.append(_oaths())
	for fid in FORT_DEFS:
		out.append(_fort(fid))
	for did in DUNGEON_DEFS:
		if did == VIVEIRO_ID and not viveiro_ready():      # Viveiro de Seiva: só com o JSON do Blender
			continue
		if did == ARCHIVE_ID and not archive_ready():      # Arquivo de Vel'Thar: só com o JSON do Blender (e o Campo na sim)
			continue
		if did in R1_WING_MAPS and not r1_wings_ready():   # R1 M5: alas novas só com os JSONs do Blender
			continue
		if did in R2_WING_MAPS and not r2_wings_ready():   # R2 M6: idem
			continue
		if did in R3_WING_MAPS and not r3_wings_ready():   # R3 M6: idem
			continue
		out.append(_dungeon(did))
	for aid in PVP_ARENAS:
		out.append(_pvp_arena(aid))          # Arena PvP (ArenaPvpSystem): instância da luta
	out.append(_guild_grounds())             # Campo de Caça da Guilda (instância só do grupo do jogador)
	out.append(_gvg_field())                 # Guerra de Guildas: dois castelos (instância da guerra)
	for rid in RIFTS:
		out.append(_rift(rid))                   # Fendas do 60 (instância só do grupo; RiftSystem cria/apaga o mapa na sim)
	for tid in THEME_DUNGEONS:
		out.append(_theme_dg(tid))               # Masmorras Temáticas (instância do grupo; ThemeDungeonSystem)
	_theme_portals(out)                          # portal tdg_<curto> no mapa de entrada + saída de dentro
	var doors := {}
	for host in interior_hosts():
		doors.merge(_interior_doors(load_zone(host), host))
	for iid in INTERIORS:
		out.append(_interior(iid, doors))
	for md in out:
		md.gather = gather_rules(md.id)
		_apply_barks(md.npcs)
	_drop_dangling_portals(out)
	return out

## Portal para mapa que não entrou no catálogo (ex.: garganta do Bastião exportada antes do Campo dos Juramentos ser ligado) sai:
## ninguém (jogador ou bot) atravessa para um mapa que a sim não conhece.
static func _drop_dangling_portals(maps: Array) -> void:
	var ids := {}
	for md in maps:
		ids[(md as MapDef).id] = true
	for md in maps:
		var keep: Array = []
		for p in (md as MapDef).portals:
			if ids.has(String(p.get("target_map", ""))):
				keep.append(p)
		(md as MapDef).portals = keep

## Cristais de retorno (role "crystal", modelo prop_crystal): vincular = G e renascer ali. Posição (x, z) na praça.
## Quest que vincula o jogador ao cristal do mapa ao ser concluída (Ato II: morrer não manda de volta a Aldara).
const QUEST_BIND := {"hx_crossing": "city_port"}
## Quadro de Caçadas do Porto: na estátua do centro da praça (obstáculo "statue" do city_port.json em [0, 5]).
const PORT_BOARD_AT := [0.0, 5.0]
const CRYSTALS := {"city_aldara": [-6.4, 5.2], "field_forest": [-5.5, -5.5], "field_ruins": [25.6, 4.6], "city_port": [6.5, 13.0], "field_steppe": [-6.9, 4.0], "field_kharzun": [-12.79, 5.69],
	"city_lumeria": [-71.43, -6.71], "field_parade": [5.3, 5.3], "rift_garden": [5.05, -6.46],
	"city_semeadura": [2.19, 6.01], "field_spore": [5.23, 5.23], "hive_core": [-3.0, 77.65],       # Ato IV: crystal_hint dos JSON
	"city_concordia": [1.37, 6.46], "field_ash": [0.76, 4.33], "field_forge": [0.76, 4.33], "throne_citadel": [-15.24, 74.33]}       # Ato V: crystal_hint dos JSON
## Cristal que só aparece num estágio (Ato III: o Posto dos Lúcidos do Cortejo ganha cristal em L2 = hx3_cellars).
const CRYSTAL_IF := {"field_parade": "hx3_cellars", "rift_garden": "hx3_veil", "field_spore": "hx4_harvest", "hive_core": "hx4_mother",
	"field_ash": Q5_LINE, "field_forge": Q5_ARENA, "throne_citadel": Q5_CHAMPION}      # Ato V: Posto dos Batedores em S1, Clãs Livres em S2, Posto da Aliança (Cidadela) em S4      # Fenda: cristal no Posto da Aurora em L4 (crystal_hint do JSON)
const CRYSTAL_LINES := ["Uma pedra azul que zumbe baixinho. Toque para lembrar deste lugar.", "Os viajantes juram que o cristal os puxa de volta para casa."]

static func crystal_npc(map_id: String) -> Array:
	if not CRYSTALS.has(map_id):
		return []
	var p: Array = CRYSTALS[map_id]
	var d := _npc("crystal_" + map_id, "Cristal de Retorno", float(p[0]), float(p[1]), "crystal", Color(0.45, 0.75, 1.0), CRYSTAL_LINES)
	d["model"] = "prop_crystal"
	if CRYSTAL_IF.has(map_id):
		d["if"] = CRYSTAL_IF[map_id]
	return [d]

## Mestres de Skills (role "trainer", Balance.SKILL_TRAINER_ROLES; plano tidy-painting-biscuit 2026-11-18): um por hub, posição escrita
## aqui (sem marcador no JSON), em chão livre (folga >= 1 m, 2,5 m de outro NPC, fora da faixa das bancas de Aldara;
## achado por `tools/tests/trainer_probe.tscn -- --pick`). A Ordem dos Mestres segue a Aurora: em cada posto, um instrutor que
## ensina a DOMINAR o que o nível já deu (rank 1-5 por ouro + materiais da faixa). Mesma cor (índigo) em todos, para achar de longe.
## mapa -> [nome, x, z, facing, falas].
const TRAINER_COLOR := Color(0.32, 0.36, 0.78)
const TRAINER_LINES := ["Toda skill chega sozinha com o nível. Eu ensino a dominá-la: rank 1 a 5, pago em ouro e materiais da caçada.",
	"Cada rank pede um pouco mais de nível, de ouro e de material. Do rank 4 em diante, também um material raro da região."]
const TRAINERS := {
	"city_aldara": ["Isadora, Mestra de Skills", -6.2, -16.9, 20.0, ["Aqui no pátio do Quartel eu treino quem volta da Campina. Os bonecos aguentam tudo: bata à vontade. Minério de ferro e casco de caranguejo: é com isso que se paga o começo."]],
	"field_forest": ["Teodoro, Mestre de Skills", -14.0, -0.5, 90.0, ["Seda de aranha e pó de cova pagam o treino na Floresta. Os elfos não esperam você ficar pronto."]],
	"elf_city": ["Ayla, Mestra de Skills", 28.0, 80.0, 200.0, ["Treino no acampamento do cerco. Antes de entrar no anel élfico, domine o que você já sabe."]],
	"field_ruins": ["Valério, Mestre de Skills", -9.0, -22.0, 0.0, ["Fragmento de osso e insígnia de bandido nas skills do meio do caminho; minério estelar e relíquia nas de nível 24 em diante."]],
	"city_port": ["Celina, Mestra de Skills", 4.0, -4.25, 180.0, ["A Ordem cruzou o mar com a colônia. Presa de orc e de goblin pagam as skills do Ato II."]],
	"field_kharzun": ["Gaspar, Mestre de Skills", -11.0, -3.0, 90.0, ["Aço de orc e presa de troll: as skills mais altas pedem o que só esta montanha dá."]],
	"city_lumeria": ["Leonor, Mestra de Skills", -84.36, 11.98, 142.0, ["Treino atrás das barricadas. Lá fora eles dançam rápido: quem não domina a própria skill vira par de baile."]],
	"city_semeadura": ["Otávio, Mestre de Skills", 9.65, -1.7, 100.0, ["Quitina Viva e Glândula de Sinapse pagam o treino daqui. O enxame aprende; quem não domina a própria skill vira comida."]],
	"city_concordia": ["Heitor, Mestre de Skills", 9.65, -1.7, 100.0, ["Bronze Jurado e Brasa de Juramento pagam o treino aqui. O último ato não perdoa skill mal aprendida."]],     # Ato V: trainer_hint do JSON
}

## O Mestre de Skills do hub `map_id` (lista vazia se o mapa não tem).
static func trainer_npc(map_id: String) -> Array:
	if not TRAINERS.has(map_id):
		return []
	var t: Array = TRAINERS[map_id]
	var d := _npc("trainer_" + map_id, t[0], float(t[1]), float(t[2]), "trainer", TRAINER_COLOR, TRAINER_LINES + (t[4] as Array), float(t[3]))
	d["look_seed"] = 700 + map_id.length() * 13
	return [d]

## Intendente das Caçadas (mvp-premios.md §3.6; MvpSystem): loja de Insígnias de Caçada e correio dos prêmios de MVP, nas
## capitais. Posição escrita aqui, perto do Mestre de Skills (`trainer_probe.tscn -- --pick --anchors=...`).
## mapa -> [nome, x, z, facing, falas].
const INTENDANT_COLOR := Color(0.78, 0.36, 0.3)
const INTENDANT_LINES := ["Caçou o Chefe de Mundo? Insígnia se troca aqui: pergaminho de refino, cor e armadura de montaria.",
	"Bolsa cheia na hora do prêmio? O baú e o pergaminho esperam no meu correio."]
const INTENDANTS := {
	"city_aldara": ["Intendente Bruna, das Caçadas", -2.0, -17.0, 180.0, ["O Javali Ancestral acorda de tempos em tempos no Vale. Quem ajuda a derrubar leva insígnia."]],
	"field_ruins": ["Intendente Osvaldo, das Caçadas", -5.0, -22.0, 180.0, ["Alce, basilisco... a Aurora paga quem segura os grandes longe das muralhas."]],
	"field_kharzun": ["Intendente Ragna, das Caçadas", -10.0, -0.5, 90.0, ["O Rei dos Lobos de Ferro anda pelo Kharzun. A barda dele vale mais que muita espada."]],
	"city_lumeria": ["Intendente Aurélio, das Caçadas", -80.0, 12.0, 142.0, ["Até o gamo daqui é de porcelana. Traga insígnias e eu arranjo um igual para você montar."]],
	"city_semeadura": ["Intendente Doroteia, das Caçadas", -9.42, -2.7, -106.0, ["Dizem que na Cratera da Queda o chão pensa. Quem voltar de lá com insígnia tem crédito comigo."]],
	"city_concordia": ["Intendente Gilda, das Caçadas", -9.42, -2.7, -106.0, ["Quando o Tributo enche, o Arauto vem. Quem ajudar a derrubar tem insígnia comigo."]],     # Ato V: intendant_hint
}

## Leiloeiro (casa-de-leiloes.md §3.1/D4; AuctionSystem): papel Balance.AUCTION_NPC_ROLE nas três capitais, um mercado só.
## Posição escrita aqui, perto do mercador da praça (`trainer_probe.tscn -- --pick --anchors=...`); Lumeria: no Bairro, sem `if`
## (existe em todos os estágios L0-L4). mapa -> [nome, x, z, facing, falas].
const AUCTIONEER_COLOR := Color(0.86, 0.62, 0.3)
const AUCTIONEER_LINES := ["Anuncie aqui o que não quer e compre o que os outros acharam. É um balcão só, de Aldara a Lumeria.",
	"Vendeu? O ouro espera na minha caixa. Não vendeu no prazo? O item volta para ela. A taxa, essa fica comigo."]
const AUCTIONEERS := {
	"city_aldara": ["Leiloeira Benedita", 19.0, -10.75, 90.0, ["Carta repetida vale mais aqui do que no balcão do Tobias. Quase sempre."]],
	"city_port": ["Leiloeiro Anselmo", -4.0, 9.0, 180.0, ["Tudo que chega no navio passa por mim primeiro. Quase tudo."]],
	"city_lumeria": ["Leiloeira Madalena", -87.0, 0.0, 90.0, ["Máscara, taça, carta: em Lumeria tudo tem preço. Até o silêncio."]],
	"city_semeadura": ["Leiloeiro Custódio", -5.48, 8.12, -34.0, ["Em cerco, até casca de bicho tem freguês. Anuncie, que alguém de Lumeria compra."]],
	"city_concordia": ["Leiloeira Quitéria", -5.48, 8.12, -34.0, ["Cinco povos, uma moeda. Até o bronze dos Votivos tem preço aqui."]],     # Ato V: auction_hint
}

## Lapidário (GDD profissoes §3.3, P7 = a): um por capital, ao lado do Leiloeiro (posição conferida em chão livre, sonda 2026-12-11).
## map -> [nome, x, z, olhar, falas extras]. Vende as picaretas (GemsCatalog.pick_id).
const LAPIDARIES := {
	"city_aldara": ["Lapidária Celeste", 17.5, -7.0, 180.0, ["Cobre na Colina, prata nas Ruínas. Pedra bruta, qualquer uma, eu sei abrir."]],
	"city_port": ["Lapidário Joaquim", -1.0, 9.0, 180.0, ["O mitril das montanhas chega aqui sujo de orc. Sai daqui brilhando."]],
	"city_lumeria": ["Lapidária Flávia", -84.0, 0.0, 180.0, ["Em Lumeria toda máscara tinha uma pedra. As pedras eu guardei."]],
	"city_semeadura": ["Lapidário Ezequiel", -2.5, 8.0, 180.0, ["Aurorita cresce onde o enxame não pisou. Traga que eu corto."]],
	"city_concordia": ["Lapidária Rosalina", -2.5, 8.0, 180.0, ["Cinco povos, uma bancada. Gema perfeita não tem bandeira."]],
}
const LAPIDARY_COLOR := Color(0.55, 0.72, 0.9)
const LAPIDARY_LINES := ["Pedra bruta mais um pouco de ouro: a gema sai daqui. Três iguais, eu junto numa melhor.",
	"Engastar é com você, na sua ficha. Tirar a gema da peça, só comigo: cobro pelo cuidado."]

## O Lapidário do hub `map_id` (lista vazia se o mapa não tem).
static func lapidary_npc(map_id: String) -> Array:
	if not LAPIDARIES.has(map_id):
		return []
	var t: Array = LAPIDARIES[map_id]
	var shop: Array = []
	for n in range(1, Balance.MINE_PICK_PRICE.size() + 1):
		shop.append(GemsCatalog.pick_id(n))
	var d := _npc("lapidary_" + map_id, t[0], float(t[1]), float(t[2]), Balance.LAPIDARY_NPC_ROLE, LAPIDARY_COLOR, LAPIDARY_LINES + (t[4] as Array), float(t[3]), shop)
	d["look_seed"] = 1700 + map_id.length() * 23
	return [d]

## Mestre da Arena PvP (arenas-pvp.md §3.1): [nome, x, z, virado]. Aldara: ao lado do pátio de treino do Quartel.
const ARENA_MASTERS := {
	"city_aldara": ["Mestre da Arena Brásio", -2.0, -18.6, 200.0],
}
const ARENA_MASTER_COLOR := Color(0.85, 0.62, 0.3)
const ARENA_MASTER_LINES := ["No Fosso, na Ponte ou no Jardim: aqui ninguém luta contra monstro. Só contra quem treinou tanto quanto você.",
	"Venceu, ganha Insígnia. Perdeu, ganha Insígnia também, só que menos. E aprende."]

static func arena_master_npc(map_id: String) -> Array:
	if not ARENA_MASTERS.has(map_id):
		return []
	var t: Array = ARENA_MASTERS[map_id]
	var d := _npc("arena_master_" + map_id, t[0], float(t[1]), float(t[2]), Balance.PVP_NPC_ROLE, ARENA_MASTER_COLOR, ARENA_MASTER_LINES, float(t[3]))
	d["look_seed"] = 1700
	return [d]

## O Leiloeiro do hub `map_id` (lista vazia se o mapa não tem).
static func auction_npc(map_id: String) -> Array:
	if not AUCTIONEERS.has(map_id):
		return []
	var t: Array = AUCTIONEERS[map_id]
	var d := _npc("auction_" + map_id, t[0], float(t[1]), float(t[2]), Balance.AUCTION_NPC_ROLE, AUCTIONEER_COLOR, AUCTIONEER_LINES + (t[4] as Array), float(t[3]))
	d["look_seed"] = 1300 + map_id.length() * 19
	return [d]

## O Intendente das Caçadas do hub `map_id` (lista vazia se o mapa não tem).
static func intendant_npc(map_id: String) -> Array:
	if not INTENDANTS.has(map_id):
		return []
	var t: Array = INTENDANTS[map_id]
	var d := _npc("hunt_" + map_id, t[0], float(t[1]), float(t[2]), "hunt", INTENDANT_COLOR, INTENDANT_LINES + (t[4] as Array), float(t[3]))
	d["look_seed"] = 900 + map_id.length() * 17
	return [d]

## Bastião da Aurora (terceiro andar): serviços na praça da catedral; posições do JSON.
const DAWN_NPCS := {
	"dawn_commander": ["Marechal Aldric", "quest", Color(0.4, 0.5, 0.8), ["Três portões, três fortalezas, uma cidade. Seguramos o que dá e retomamos o resto.", "O pântano a oeste é o mais fraco deles. Começamos por lá."]],
	"high_priest": ["Alta Sacerdotisa Lyria", "quest", Color(0.97, 0.92, 0.7), ["A Luz não some. Ela só espera alguém acender de novo. Se quiser recomeçar seu caminho, eu desfaço o que aprendeu.", "Cada fortaleza retomada vira um posto da Aurora. É assim que a noite encolhe."]],
	"dawn_smith": ["Doran, o Ferreiro da Aurora", "smith", Color(0.7, 0.55, 0.4), ["Prata consagrada leva uma peça lendária onde o ferro não chega.", "Do +6 em diante, só um Fragmento da Aurora segura o encanto."]],
	"dawn_merchant": ["Mercador Tobias", "merchant", Color(0.8, 0.7, 0.5), ["Água benta, ataduras e poções. Na guerra, tudo vende."]],
	"dawn_relic": ["Irmão Anselmo, o Relicário", "relic", Color(0.95, 0.7, 0.3), ["Moedas lendárias viram armas e armaduras de lenda. Escolha a peça.", "Também troco ouro por moedas, se a guerra apertar."]],
	"dawn_storage": ["Guarda-volumes Berta", "storage", Color(0.5, 0.6, 0.75), ["O cofre da catedral guarda o que não cabe na bolsa.", "É o mesmo depósito de Aldara: o que deixar lá aparece aqui."]],
	"dawn_alchemist": ["Irmã Celes", "alchemy", Color(0.6, 0.8, 0.7), ["Bile pútrida queima limpo num caldeirão consagrado. Traga que eu cuido."]],
}
## Fronts que se limpam com a conquista: peças do map_field_ruins.glb pelo nome (`tag`), mostradas com `if`/`unless`.
const DAWN_CONQUEST_VIS := [
	{"tag": "chao_front_ghoul", "unless": "dw_ghoul_boss"}, {"tag": "ninho_putrido", "unless": "dw_ghoul_boss"}, {"tag": "limpo_ghoul", "if": "dw_ghoul_boss"},
	{"tag": "chao_front_bones", "unless": "dw_bones_boss"}, {"tag": "limpo_bones", "if": "dw_bones_boss"},
	{"tag": "chao_front_frost", "unless": "dw_frost_boss"}, {"tag": "limpo_frost", "if": "dw_frost_boss"},
	# WP6 (dawn-band-refactor §6.2, dawn_dress.bastion): enfermaria de cada portão cheia até o forte do lado cair, vazia depois;
	# obras no anel depois do Lich. Espelho do `stage_tags` do field_ruins.json (há check).
	{"tag": "enf_cheia_ghoul", "unless": "dw_ghoul_boss"}, {"tag": "enf_vazia_ghoul", "if": "dw_ghoul_boss"},
	{"tag": "enf_cheia_bones", "unless": "dw_bones_boss"}, {"tag": "enf_vazia_bones", "if": "dw_bones_boss"},
	{"tag": "enf_cheia_frost", "unless": "dw_frost_boss"}, {"tag": "enf_vazia_frost", "if": "dw_frost_boss"},
	{"tag": "obra_anel", "if": "dw_lich"},
]

## Guarnição: marcadores `dawn_g_<lado>_<papel>_<n>` do JSON viram NPCs lutadores (guard_<papel>) com o modelo deles,
## renascendo em DAWN_RESPAWN s (a luta é constante). Os do posto avançado só ficam enquanto o front não caiu? Ficam sempre.
const DAWN_ROLE_NAMES := {"wall": ["Besteiro da Torre"], "knight": ["Sir Gareth", "Sir Edwin", "Dama Rowena", "Sir Alaric", "Dama Isolde", "Sir Cedric"],
	"spearman": ["Lanceiro Tomás", "Lanceira Bia", "Lanceiro Hugo", "Lanceira Nell", "Lanceiro Pim", "Lanceiro Joca", "Lanceira Mar", "Lanceiro Davi", "Lanceira Clô", "Lanceiro Rui", "Lanceira Ada", "Lanceiro Teo"],
	"paladin": ["Paladino Benedito", "Paladina Aurélia"], "priest": ["Irmã Eulália", "Irmã Inês", "Irmã Lúcia"],
	"crossbow": ["Besteiro Fábio", "Besteira Lia", "Besteiro Caio", "Besteira Bel", "Besteiro Nico", "Besteira Su", "Besteiro Gil", "Besteira Ana", "Besteiro Leo"]}
const DAWN_ROLE_LINES := {"wall": ["Daqui de cima eu vejo todos chegando.", "Um virote não mata, mas atrasa."], "knight": ["Portão firme. Nenhum osso passa por aqui.", "Escudos à frente quando a trompa soar."],
	"spearman": ["A lança mantém o morto longe. É o que basta.", "Dizem que o Carniçal come os que caem. Não caia."],
	"paladin": ["Que a Luz guarde quem guarda os portões.", "Ferido? Fique perto de mim."], "priest": ["Fique na luz e eu fecho suas feridas.", "Rezo pelos vivos. Os mortos já tiveram a vez deles."],
	"crossbow": ["Do muro eu acerto o que você não alcança.", "Morcegos são os piores. Rápidos e baixos."]}
const DAWN_RESPAWN := 12.0

## Festa da vitória (fim do Ato I): quem só aparece depois que o Lich cai (`if` = quest do Lich; WorldState faz nascer).
## mapa -> id -> [nome, papel, cor, falas, x, z, passeio m].
const VICTORY_QUEST := "dw_lich"
const ACT_END_QUEST := "dw_epilogue"      # entregar ao Ancião Ravi = fim do Ato I (tela de encerramento do HUD)
const FESTIVAL := {
	"city_aldara": {
		"fest_bard": ["Bardo Fennel, o Moço", "villager", Color(0.55, 0.8, 0.45), ["♪ E o Lich caiu, caiu, caiu... e Aldara cantou! ♪", "Estou compondo a sua canção. Rima com \"Azhar\"? Só \"jantar\"."], -9.8, -1.4, 3.0],
		"fest_dancer_a": ["Dançarina Mel", "villager", Color(0.95, 0.55, 0.6), ["Dança comigo! Hoje ninguém fica parado na praça!", "Três dias de festa, foi o que o Ancião prometeu."], 9.8, -1.4, 4.0],
		"fest_dancer_b": ["Tico Saltitante", "villager", Color(0.95, 0.8, 0.35), ["A noite acabou! A NOITE ACABOU!", "Eu sempre soube que você ia voltar."], -3.6, 3.8, 4.0],
		"fest_brewer": ["Mestre Cervejeiro Duda", "villager", Color(0.7, 0.5, 0.3), ["Cerveja por conta da casa para o herói da Aurora!", "Barril novo, aberto em sua honra."], 4.2, -3.8, 2.0],
	},
	"field_ruins": {
		"fest_soldier_a": ["Soldado Bruno", "guard", Color(0.85, 0.85, 0.9), ["Vencemos! Vou dormir uma semana inteira.", "Nenhum osso se mexe mais na garganta."], 10.0, 6.0, 3.0],
		"fest_soldier_b": ["Arqueira Tainá", "guard", Color(0.8, 0.9, 0.8), ["Os fogos são ideia do Comandante. Bonitos, não?", "Guardei a última flecha. De lembrança."], 10.0, -6.0, 3.0],
		"fest_cleric": ["Irmã Alba", "villager", Color(0.95, 0.9, 0.75), ["Que a luz da Aurora fique com você, sempre.", "Rezamos pelos que não voltaram da Cidadela."], 6.0, 15.0, 2.0],
	},
}

static func festival(map_id: String, table: Dictionary = FESTIVAL, quest: String = VICTORY_QUEST) -> Array:
	var out: Array = []
	var t: Dictionary = table.get(map_id, {})
	for nid in t:
		var v: Array = t[nid]
		var d := _npc(nid, v[0], float(v[4]), float(v[5]), v[1], v[2], v[3], 180.0)
		d["wander"] = float(v[6])
		d["if"] = quest
		out.append(d)
	return out

## Fim do Ato II (K4): Durgash cai (`hx_warlord`) e o porto e o acampamento festejam (fogos do FestivalFx, mesmo formato
## do FESTIVAL). Entregar o epílogo à Governadora Alba = tela "Fim do Ato II" (hud.show_act_end(2)).
const VICTORY2_QUEST := "hx_warlord"
const ACT2_END_QUEST := "hx_act2_epilogue"
const FESTIVAL_ACT2 := {
	"city_port": {
		"fest2_bard": ["Bardo Tadeu do Cais", "villager", Color(0.55, 0.8, 0.5), ["♪ Subiu a montanha, desceu o Grão-Senhor! ♪", "Rima com \"Durgash\"? Só \"cachaça\", e olhe lá."], -6.0, 14.0, 3.0],
		"fest2_sailor": ["Marujo Fred", "villager", Color(0.45, 0.62, 0.85), ["O óleo do farol virou fogo de festa. A Ilda deixou!", "Três semanas de paliçada e hoje ninguém sobe no muro."], 6.0, 14.0, 4.0],
		"fest2_dancer": ["Dançarina Lis", "villager", Color(0.95, 0.6, 0.55), ["Dança comigo! A Horda largou o machado!", "Hoje o porto não dorme."], 0.0, 20.0, 4.0],
	},
	"field_kharzun": {
		"fest2_soldier": ["Soldado Joel", "guard", Color(0.85, 0.85, 0.9), ["Acampamento? Isto aqui vai virar vila.", "Dormi a noite inteira. A primeira desde as Estepes."], 8.0, 8.0, 3.0],
		"fest2_dwarf": ["Anã Frerin", "villager", Color(0.66, 0.5, 0.4), ["Cerveja de pedra! Receita anã, quinze anos guardada.", "O Thrain dançou. Ninguém vai acreditar."], -6.0, -8.0, 3.0],
		"fest2_freed": ["Liberta Joana", "villager", Color(0.7, 0.6, 0.5), ["Sem corrente, sem chicote, com fogos. Que dia.", "Vou voltar para Aldara. Depois da festa."], 8.0, -8.0, 3.0],
	},
}

static func dawn_garrison(npc_pos: Dictionary, prefix: String = "dawn_g_") -> Array:
	var out: Array = []
	var count := {}
	var seed := 401
	var ids: Array = npc_pos.keys()
	ids.sort()
	for nid in ids:
		if not str(nid).begins_with(prefix):
			continue
		var parts := str(nid).split("_")
		var role := ""
		for r in DAWN_ROLE_NAMES:
			if parts.has(r):
				role = r
		var mdef: MonsterDef = GameData.monsters.get("guard_wall_crossbow" if role == "wall" else "guard_" + role)
		if role == "" or mdef == null:
			continue
		var k: int = count.get(role, 0)
		count[role] = k + 1
		var names: Array = DAWN_ROLE_NAMES[role]
		var p: Array = npc_pos[nid]
		var d := _npc(nid, names[k % names.size()], float(p[0]), float(p[1]), "guard", Color(0.85, 0.85, 0.9), DAWN_ROLE_LINES[role], float(p[2]))
		d["fighter"] = "guard_wall_crossbow" if role == "wall" else "guard_" + role
		if role == "wall":
			d["perch"] = 8.4                    # no alto da torre (visual); a sim fica no chão
		d["model"] = mdef.model
		d["respawn"] = DAWN_RESPAWN
		d["look_seed"] = seed
		seed += 13
		if role == "paladin":                 # paladinos rondam o anel da praça
			var a0 := atan2(float(p[1]), float(p[0]))
			d["route"] = range(12).map(func(i): return [cos(a0 + i * TAU / 12.0) * 30.0, sin(a0 + i * TAU / 12.0) * 30.0])     # 12 pontos: a corda de 6 cortava o cristal (25,6; 4,6)
		out.append(d)
	return out

static func dawn_services(npc_pos: Dictionary) -> Array:
	var out: Array = []
	for nid in DAWN_NPCS:
		var n: Array = DAWN_NPCS[nid]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if n[1] == "merchant" else [])
		if n.size() > 4:
			d["model"] = n[4]
		out.append(d)
	return out

## Fortalezas dos mortos-vivos e a Cidadela (tools/blender/zones/build_dawn_forts.py): cada uma tem a quest do chefe
## (`quest`) que a retoma: mortos somem, nasce o assentamento (NPCs `settler`, guarnição `g`) e o assalto da seguinte sobe.
const FORT_DEFS := {
	"fort_ghoul": {"name": "Covil do Carniçal", "levels": Vector2i(20, 23), "quest": "dw_ghoul_boss", "posts": "dw_ghoul_posts",
		"ground": Color(0.4, 0.38, 0.24), "ambient": Color(0.72, 0.78, 0.62), "sun": 0.75},
	"fort_bones": {"name": "Fortaleza dos Ossos", "levels": Vector2i(21, 24), "quest": "dw_bones_boss", "posts": "dw_bones_posts",
		"ground": Color(0.56, 0.54, 0.5), "ambient": Color(0.72, 0.72, 0.8), "sun": 0.75},
	"fort_frost": {"name": "Torre do Mago Gélido", "levels": Vector2i(23, 26), "quest": "dw_frost_boss", "posts": "dw_frost_posts",
		"ground": Color(0.74, 0.82, 0.9), "ambient": Color(0.75, 0.85, 1.0), "sun": 0.85},
	"lich_citadel": {"name": "Cidadela do Lich", "levels": Vector2i(29, 30), "quest": "dw_lich", "posts": "dw_lich",
		"ground": Color(0.32, 0.28, 0.36), "ambient": Color(0.62, 0.55, 0.78), "sun": 0.6},
	# Ato II, Estepes de Cinza (tools/blender/zones/build_steppe_forts.py): acampamentos de guerra da Horda, em qualquer ordem.
	# Sem missão de postos: os postos avançados viram guarda aliada junto com o acampamento. `horde` = estandartes do GLB trocam.
	"fort_trolls": {"name": "Toca do Rei-da-Rocha", "levels": Vector2i(35, 38), "quest": Q_FORT_TROLLS, "posts": Q_FORT_TROLLS, "boss": "boss_troll_king",
		"ground": Color(0.6, 0.55, 0.46), "ambient": Color(0.95, 0.9, 0.82), "sun": 1.1, "horde": true},
	"fort_fire": {"name": "Paliçada das Flechas de Fogo", "levels": Vector2i(36, 39), "quest": Q_FORT_FIRE, "posts": Q_FORT_FIRE, "boss": "boss_crossbow_master",
		"ground": Color(0.44, 0.39, 0.34), "ambient": Color(0.98, 0.86, 0.76), "sun": 1.05, "horde": true},
	"fort_war": {"name": "Arraial de Ghar", "levels": Vector2i(37, 40), "quest": Q_FORT_WAR, "posts": Q_FORT_WAR, "boss": "boss_ghar",
		"ground": Color(0.66, 0.52, 0.36), "ambient": Color(0.98, 0.9, 0.8), "sun": 1.15, "horde": true},
}
## Missões que retomam os acampamentos das Estepes (estágios E1-E3 do GDD do Ato II; E4 = escolha dos Desertores).
const Q_FORT_TROLLS := "hx_fort_trolls"
const Q_FORT_FIRE := "hx_fort_fire"
const Q_FORT_WAR := "hx_fort_war"
const Q_STEPPE_FORTS := [Q_FORT_TROLLS, Q_FORT_FIRE, Q_FORT_WAR]      # os três = E5 (caminho da montanha)
const Q_DESERTERS_HELP := "hx_deserters_help"
const Q_DESERTERS_TURN := "hx_deserters_turn"

## Estandartes do acampamento: vermelho da Horda antes, branco-dourado da Aurora depois. A regra mais específica vem
## por último (o nome "tenda_ghar_aurora" também contém "tenda_ghar"; vale a última que casar).
static func horde_fort_vis(quest: String, command_tent: bool) -> Array:
	var out: Array = [{"tag": "estandarte_horda", "unless": quest}, {"tag": "estandarte_aurora", "if": quest}]
	if command_tent:                     # Arraial de Ghar: a tenda de comando também troca de dono
		out.append_array([{"tag": "tenda_ghar", "unless": quest}, {"tag": "tenda_ghar_aurora", "if": quest}])
	return out
## Por fortaleza: [prisioneiros (somem na retomada)], [assentamento (aparece na retomada)]: nome, papel, cor, falas.
const FORT_NPCS := {
	"fort_ghoul": {
		"prisoner": [["Soldado Breno", ["Eles comem os que caem. Eu fingi estar morto três dias.", "O Gigante dorme no monte de carne, no fundo do pátio."]],
			["Irmã Vânia", ["A Luz ainda me ouve, mesmo aqui.", "As larvas saem da barriga dele. Mate as pequenas antes."]],
			["Caçador Ezequiel", ["Os lobos podres correm mais que você. Não fuja deles em campo aberto."]]],
		"settler": [["Capitã Rena", "quest", ["O Covil é nosso. Daqui a Aurora marcha para o norte, contra a Fortaleza dos Ossos.", "Meus soldados sobem a estrada a cada pouco. Vá com eles."]],
			["Ferreiro de Campo Otto", "smith", ["Ferro bento conserta o que a bile corroeu."]],
			["Mercadora Lúcia", "merchant", ["Trouxe o que deu da cidade. Na linha de frente, tudo acaba rápido."]]],
	},
	"fort_bones": {
		"prisoner": [["Sir Malcom", ["Jurei à Aurora antes de Vorhag jurar à noite. Fomos irmãos.", "O escudo deles não para golpe pelas costas."]],
			["Escriba Tereza", ["Ele comanda pelo medo. Sem ele, os ossos se desmancham."]],
			["Arqueiro Davi", ["Os arqueiros de osso miram em quem está parado. Mexa-se."]]],
		"settler": [["Comandante Viana", "quest", ["A Fortaleza dos Ossos caiu. Resta a Torre ao sul, e depois o próprio Lich.", "Os adeptos usam gelo e morcegos. Fogo e luz funcionam."]],
			["Armeira Glória", "smith", ["Osso negro derretido dá um aço que não enferruja. Quer ver?"]],
			["Mercador Pietro", "merchant", ["Ataduras, poções e água benta. Na Torre vai precisar."]]],
	},
	"fort_frost": {
		"prisoner": [["Mago Aurélio", ["Morvath foi meu mestre. Ele congelou o próprio coração para não sentir.", "A nevasca dele cobre o chão: saia do círculo azul."]],
			["Irmã Lis", ["Os espectros somem quando ele cai. Não perca tempo com eles."]],
			["Guarda Nuno", ["Não fique perto da torre quando o gelo começar a cantar."]]],
		"settler": [["Paladina Sofia", "quest", ["A Torre é nossa. Agora a Cidadela: o Lich-Rei espera no trono, atrás de três portões.", "Leve um grupo. A Aurora inteira vai com você."]],
			["Ferreira Inês", "smith", ["O frio da Torre tempera bem uma lâmina. Que ironia."]],
			["Mercador Aldo", "merchant", ["Poções quentes, cobertores e flechas. O de sempre."]]],
	},
	"lich_citadel": {
		"prisoner": [["Alma Presa", ["Ele guarda as almas da cidade antiga no trono. Liberte-nos."]], ["Cavaleiro Esquecido", ["Três portões. Cada um com a guarda de uma fortaleza."]],
			["Velha Sacerdotisa", ["A noite tem um coração. Está no peito dele."]]],
		"settler": [["Arauto da Aurora", "quest", ["A Cidadela caiu. A noite recua, mas não morre. Volte quando quiser caçar o que sobrou."]],
			["Ferreiro Real Bento", "smith", ["Fragmentos da Aurora: só aqui eu consigo trabalhar o +9."]],
			["Intendente Clara", "merchant", ["A guerra acabou para uns. Para nós, a cidade começa agora."]]],
	},
	# Estepes de Cinza: os presos são colonos da caravana; retomado, o acampamento vira posto aliado com ferreiro de campo
	"fort_trolls": {
		"prisoner": [["Carroceiro Elói", ["Eles não nos comeram ainda porque o Rei-da-Rocha gosta de guardar para depois.", "Troll machucado se fecha sozinho. Fogo e veneno seguram a ferida aberta."]],
			["Colona Marta", ["A ponte da fenda é o único caminho. Eles sabem disso melhor que nós."]],
			["Batedora Íris", ["O grandão dorme na boca da caverna. Os pequenos jogam pedra de longe."]]],
		"settler": [["Capataz Elói", "quest", ["A Toca é nossa. A pedra daqui vai virar muro no Posto da Caravana.", "Os trolls que sobraram foram para o Cemitério dos Mamutes. Lá eles sempre voltam."]],
			["Ferreira de Campo Dalva", "smith", ["Pedra de troll amola qualquer lâmina. Só não pergunte de onde tirei."]],
			["Mercadora Marta", "merchant", ["Da jaula para o balcão. Kharzun tem dessas."]]],
	},
	"fort_fire": {
		"prisoner": [["Arqueiro Simão", ["Eles acendem a flecha no braseiro antes de puxar. Círculo vermelho no chão: saia. Sempre saia."]],
			["Colono Bento", ["Queimaram três carroças só para treinar a mira."]],
			["Irmã Glória", ["O Mestre Besteiro não erra parado. Não deixe ele ficar parado."]]],
		"settler": [["Sargento Simão", "quest", ["A Paliçada caiu. Daqui as nossas flechas cobrem a estrada do sudeste.", "Sem as torres deles, a caravana volta a andar de dia."]],
			["Ferreiro de Campo Juca", "smith", ["Ponta de flecha, fivela, ferradura. Carvão é o que não falta aqui."]],
			["Mercador Bento", "merchant", ["O que não queimou, eu vendo."]]],
	},
	"fort_war": {
		"prisoner": [["Sir Otávio", ["Ghar luta na arena com quem ele respeita. Não é um elogio que eu queira de novo.", "Quando ele grita, o bando inteiro bate mais forte."]],
			["Colona Rute", ["Os Agitadores ficam atrás, batendo tambor. Sem eles a tropa murcha."]],
			["Escudeiro Téo", ["A tenda vermelha no fundo é a dele. Ninguém entra sem ser chamado."]]],
		"settler": [["Capitão Otávio", "quest", ["O Arraial é da Aurora. Com os três acampamentos nas nossas mãos, o passo da montanha fica sem guarda.", "A Horda recuou para Kharzun. Ela não foge: ela junta força."]],
			["Ferreira de Campo Zélia", "smith", ["Aço de orc é pesado e honesto. Dá para trabalhar."]],
			["Mercadora Rute", "merchant", ["Tambor de guerra dá um bom barril, sabia?"]]],
	},
}
const FORT_RESPAWN := 12.0

static func fort_npcs(fid: String, npc_pos: Dictionary) -> Array:
	var fd: Dictionary = FORT_DEFS[fid]
	var tab: Dictionary = FORT_NPCS[fid]
	var out: Array = []
	for k in range(tab["prisoner"].size()):
		var nid := "%s_prisoner_%d" % [fid, k]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		var d := _npc(nid, tab["prisoner"][k][0], float(p[0]), float(p[1]), "villager", Color(0.6, 0.55, 0.5), tab["prisoner"][k][1], float(p[2]))
		d["unless"] = fd["quest"]
		d["look_seed"] = 700 + k * 17 + fid.length()
		out.append(d)
	for k in range(tab["settler"].size()):
		var nid := "%s_settler_%d" % [fid, k]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		var row: Array = tab["settler"][k]
		var d := _npc(nid, row[0], float(p[0]), float(p[1]), row[1], Color(0.9, 0.85, 0.7), row[2], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if row[1] == "merchant" else [])
		d["if"] = fd["quest"]
		out.append(d)
	# guarnição do assentamento (depois da retomada) e dos postos avançados (depois dos postos)
	for d in dawn_garrison(npc_pos, fid + "_g_"):
		d["if"] = fd["quest"]
		d["respawn"] = FORT_RESPAWN
		out.append(d)
	for d in dawn_garrison(npc_pos, fid + "_post_"):
		d["if"] = fd["posts"]
		d["respawn"] = FORT_RESPAWN
		out.append(d)
	return out

static func _fort(fid: String) -> MapDef:
	var fd: Dictionary = FORT_DEFS[fid]
	var z := load_zone(fid)
	var extra := fort_npcs(fid, z["npc_pos"])
	z.erase("npc_pos")
	z.merge({"id": fid, "name": fd["name"], "is_town": false, "level_range": fd["levels"], "ground_color": fd["ground"], "ground_color_alt": (fd["ground"] as Color).darkened(0.08),
		"ambient": fd["ambient"], "sun_energy": float(fd["sun"]), "bot_population": 0, "npcs": extra})
	if fd.get("horde", false):           # acampamentos da Horda: estandartes trocam de cor na retomada
		z["conquest_vis"] = horde_fort_vis(fd["quest"], fid == "fort_war")
	else:                                # Ato I (WP6, dawn_dress.fort/citadel): lote das trevas / lote da Aurora pelo `stage_tags` do JSON
		z["conquest_vis"] = (act3_zone_data(fid).get("stage_tags", []) as Array).duplicate(true)
	if FORT_LIFE.has(fid):               # cativos que carregam antes; vida da Aurora depois da retomada
		extra.append_array(living_npcs(FORT_LIFE[fid]["pre"], fid + "_", {"unless": fd["quest"]}))
		extra.append_array(living_npcs(FORT_LIFE[fid]["post"], fid + "_", {"if": fd["quest"]}))
	return _mk(z)

## NPCs dos lugares da zona `id` (cabanas e santuários).
static func _place_npcs(id: String, npc_pos: Dictionary) -> Array:
	var out: Array = []
	var table: Dictionary = PLACE_NPCS.get(id, {})
	for nid in table:
		var n: Array = table[nid]
		var p: Array = npc_pos.get(nid, PLACE_NPC_AT.get(nid, [0.0, 0.0, 180.0]))
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]))
		if n.size() > 4:
			d["model"] = n[4]          # pedra/marco que "fala": prop no lugar do boneco
		d.merge(PLACE_NPC_COND.get(nid, {}))
		out.append(d)
	return out

## Moradores que passeiam (VILLAGERS) prontos para o MapDef.
static func villagers(table: Dictionary = VILLAGERS) -> Array:
	var out: Array = []
	var seed := 11 if table == VILLAGERS else 29
	for vid in table:
		var v: Array = table[vid]
		var d := _npc(vid, v[0], float(v[3][0]), float(v[3][1]), "villager", v[1], v[2], float((seed * 47) % 360))
		if v[4] is Array:
			d["route"] = v[4]
		elif v[4] is Dictionary:          # no posto (pescador na vara): extras de LIVING_NPCS (`facing`, `perch`, `reach`)
			for k in ["facing", "perch", "reach"]:
				if v[4].has(k):
					d[k] = v[4][k]
		else:
			d["wander"] = float(v[4])
		d["look_seed"] = seed
		if v.size() > 5:                  # modelo próprio (cidadão élfico): sem o kit humano
			d["model"] = v[5]
		for k in VILLAGER_EXTRAS.get(vid, {}):       # pregão / carga de quem trabalha na feira
			d[k] = VILLAGER_EXTRAS[vid][k]
		seed += 7
		out.append(d)
	return out

# ---------------------------------------------------------------------------
## Casas de Aldara que abrem: porta na frente da casa (a mais perto de `house` no JSON) = portal só do jogador.
## Sala centrada em (0, 0), largura x fundo em `size`; a porta de saída fica no meio da parede da frente (+z, lado da câmera).
## Móveis: [tipo, x, z, largura, altura, fundo, giro°, cor, sólido]. NPCs: id -> [nome, papel, cor, falas, x, z, virado°, passeio m].
## `map` = mapa onde fica a casa (sem a chave: Aldara).
const C_FLOOR := Color(0.62, 0.46, 0.32)
const INTERIORS := {
	"in_tavern": {"name": "Taverna do Javali Dourado", "label": "Taverna", "house": [10.2, 20.3], "size": [18.0, 14.0], "floor": Color(0.6, 0.43, 0.3),
		"light": Color(1.0, 0.78, 0.5),
		"furniture": [["counter", 0.0, -4.6, 5.0, 1.1, 0.9, 0.0, C_WOOD, true], ["shelf", -2.6, -6.5, 2.2, 2.2, 0.5, 0.0, Color(0.7, 0.35, 0.3), true],
			["shelf", 2.6, -6.5, 2.2, 2.2, 0.5, 0.0, Color(0.35, 0.5, 0.7), true], ["fireplace", -7.0, -6.3, 2.2, 2.6, 0.9, 0.0, C_STONE, true],
			["barrel", 7.6, -6.2, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["barrel", 6.6, -6.3, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["barrel", 7.6, -5.2, 0.8, 1.0, 0.8, 0.0, C_WOOD, true],
			["rug", 0.0, 4.2, 4.0, 0.05, 2.4, 0.0, Color(0.7, 0.25, 0.22), false]],
		"tables": [[-5.0, 0.0], [0.0, 0.4], [5.0, 0.0], [-5.0, 3.6], [5.0, 3.6]],
		"npcs": {"tav_barkeep": ["Taberneiro Gus", "villager", Color(0.75, 0.55, 0.35), ["Bem-vindo ao Javali Dourado! Hidromel, cerveja preta ou suco de amora?", "Quem volta vivo da Campina sempre tem uma história. E sede."], 0.0, -5.7, 0.0, 0.0],
			"tav_bard": ["Bardo Lírio", "villager", Color(0.45, 0.7, 0.55), ["♪ O Caranguejo-Rei saiu do lago... e o herói correu pro lado errado! ♪", "Pague uma rodada e eu canto a sua história."], -6.0, -3.6, 30.0, 2.5],
			"tav_patron_a": ["Velho Bento", "villager", Color(0.55, 0.5, 0.45), ["No meu tempo a gente caçava javali de pau e pedra.", "Mais uma, Gus!"], -5.0, 1.2, 180.0, 0.0],
			"tav_patron_b": ["Caçadora Ivy", "villager", Color(0.4, 0.6, 0.4), ["Os lobos das colinas andam em bando agora. Cuidado.", "Ouvi dizer que o Rei Javali odeia fogo."], 5.0, -1.1, 0.0, 0.0]}},
	"in_elder": {"name": "Casa do Ancião", "label": "Casa do Ancião", "house": [9.6, -18.8], "size": [14.0, 11.0], "floor": Color(0.55, 0.42, 0.34),
		"light": Color(1.0, 0.85, 0.65),
		"furniture": [["shelf", -3.5, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.45, 0.35, 0.6), true], ["shelf", -1.0, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.6, 0.3, 0.3), true],
			["fireplace", 4.0, -4.8, 2.2, 2.6, 0.9, 0.0, C_STONE, true], ["bed", -5.4, -1.6, 2.0, 0.8, 1.0, 90.0, Color(0.45, 0.4, 0.65), true],
			["table", 1.5, 0.6, 2.0, 0.85, 1.0, 0.0, C_WOOD, true], ["rug", 1.5, 0.6, 4.0, 0.05, 2.8, 0.0, Color(0.42, 0.36, 0.6), false],
			["crate", 5.8, 1.5, 0.9, 0.9, 0.9, 15.0, C_WOOD, true]],
		"tables": [],
		"npcs": {"eld_scribe": ["Escriba Tomé", "villager", Color(0.6, 0.55, 0.75), ["O Ancião me ditou a história de Aldara inteira. Trezentos anos... e três tinteiros.", "Os mapas antigos falam de uma cripta sob as Ruínas."], 1.5, -0.4, 0.0, 0.0],
			"eld_wife": ["Dona Iolanda", "villager", Color(0.8, 0.6, 0.7), ["O Ravi passa o dia na praça. Eu cuido da casa e dos livros dele.", "Leve um chá para a viagem. Faz bem para o peito."], 3.0, -2.6, 200.0, 2.0]}},
	"in_smithy": {"name": "Oficina do Ferreiro", "label": "Oficina", "house": [-20.5, -11.8], "size": [14.0, 11.0], "floor": Color(0.5, 0.46, 0.42),
		"light": Color(1.0, 0.65, 0.4),
		"furniture": [["fireplace", -4.0, -4.8, 2.6, 2.8, 1.0, 0.0, C_STONE, true], ["anvil", -1.0, -2.0, 1.0, 1.0, 0.6, 0.0, C_ROCK, true],
			["anvil", 2.5, -2.4, 1.0, 1.0, 0.6, 20.0, C_ROCK, true], ["shelf", 3.5, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.5, 0.5, 0.55), true],
			["barrel", 5.6, -4.6, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["crate", 5.8, 0.5, 1.0, 1.0, 1.0, 10.0, C_WOOD, true], ["crate", 5.6, 1.7, 0.9, 0.9, 0.9, -12.0, C_WOOD, true],
			["table", -4.5, 1.2, 2.0, 0.85, 1.0, 90.0, C_WOOD, true]],
		"tables": [],
		"npcs": {"smi_apprentice": ["Aprendiz Duda", "villager", Color(0.75, 0.45, 0.3), ["Mestre Brom atende lá fora; aqui é onde o ferro apanha.", "Um dia vou forjar uma lâmina lendária. Hoje eu varro o chão."], 0.6, -2.0, 270.0, 0.0],
			"smi_miner": ["Mineiro Ruy", "villager", Color(0.55, 0.5, 0.5), ["Trouxe minério das colinas. Os lobos quase me pegaram.", "Pedra boa mesmo só nas Ruínas, mas lá ninguém vai."], -3.2, 2.6, 120.0, 2.5]}},
	"in_apothecary": {"name": "Botica da Alquimista", "label": "Botica", "house": [-21.5, 9.5], "size": [14.0, 11.0], "floor": Color(0.5, 0.55, 0.45),
		"light": Color(0.75, 1.0, 0.75),
		"furniture": [["cauldron", 0.0, -2.0, 1.2, 1.0, 1.2, 0.0, Color(0.35, 0.85, 0.45), true], ["shelf", -3.6, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.4, 0.7, 0.5), true],
			["shelf", -1.2, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.6, 0.4, 0.7), true], ["shelf", 1.2, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.85, 0.6, 0.3), true],
			["counter", 4.2, -1.0, 3.0, 1.1, 0.9, 90.0, C_WOOD, true], ["barrel", 5.8, -4.6, 0.8, 1.0, 0.8, 0.0, C_WOOD, true],
			["table", -4.5, 1.2, 2.0, 0.85, 1.0, 0.0, C_WOOD, true], ["rug", 0.0, 2.6, 3.4, 0.05, 2.0, 0.0, Color(0.3, 0.55, 0.4), false]],
		"tables": [],
		"npcs": {"apo_assistant": ["Assistente Mel", "villager", Color(0.55, 0.8, 0.55), ["Não encoste no caldeirão! Da última vez o gato ficou verde.", "Gel de slime azul dá poção de mana. A Lyra jura."], 1.4, -2.2, 250.0, 2.0],
			"apo_patient": ["Lenhador Tico", "villager", Color(0.6, 0.45, 0.3), ["Um javali me pegou de jeito. Estou esperando o unguento.", "Ai, ai... nunca mais corto lenha perto do bosque."], -4.5, 2.4, 180.0, 0.0]}},
	"in_home": {"name": "Casa da Família Sol", "label": "Casa", "house": [-34.95, -6.79], "size": [14.0, 11.0], "floor": Color(0.64, 0.5, 0.36),
		"light": Color(1.0, 0.85, 0.6),
		"furniture": [["bed", -5.2, -3.8, 2.0, 0.8, 1.0, 90.0, Color(0.75, 0.4, 0.35), true], ["bed", -3.4, -3.8, 2.0, 0.8, 1.0, 90.0, Color(0.4, 0.55, 0.75), true],
			["fireplace", 3.5, -4.8, 2.2, 2.6, 0.9, 0.0, C_STONE, true], ["table", 2.0, 0.6, 2.0, 0.85, 1.0, 0.0, C_WOOD, true],
			["shelf", 0.0, -5.0, 2.2, 2.2, 0.5, 0.0, Color(0.8, 0.6, 0.35), true], ["rug", -2.0, 1.4, 3.0, 0.05, 2.0, 0.0, Color(0.85, 0.6, 0.3), false],
			["barrel", 5.8, -4.6, 0.8, 1.0, 0.8, 0.0, C_WOOD, true]],
		"tables": [],
		"npcs": {"home_mother": ["Dona Marta", "villager", Color(0.85, 0.55, 0.45), ["Limpe os pés! Acabei de varrer.", "Meu marido está na fazenda. Se o vir, diga que a sopa esfria."], 2.0, -1.0, 0.0, 3.0],
			"home_kid": ["Nino", "villager", Color(0.95, 0.7, 0.4), ["Você é aventureiro de verdade? Me mostra a espada!", "Quando crescer quero ser Paladino. Ou padeiro."], -2.0, 1.2, 0.0, 3.5]}},
	# Porto Esperança (Ato II): a taverna dos colonos, marinheiros e caçadores de recompensa
	"in_port_tavern": {"map": "city_port", "name": "Taverna da Âncora", "label": "Taverna", "house": [-29.0, 16.0], "size": [18.0, 14.0], "floor": Color(0.55, 0.42, 0.3),
		"light": Color(1.0, 0.8, 0.55),
		"furniture": [["counter", 0.0, -4.6, 5.0, 1.1, 0.9, 0.0, C_WOOD, true], ["shelf", -2.6, -6.5, 2.2, 2.2, 0.5, 0.0, Color(0.35, 0.5, 0.7), true],
			["fireplace", -7.0, -6.3, 2.2, 2.6, 0.9, 0.0, C_STONE, true], ["barrel", 7.6, -6.2, 0.8, 1.0, 0.8, 0.0, C_WOOD, true],
			["barrel", 6.6, -6.3, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["crate", 7.4, -4.8, 0.9, 0.9, 0.9, 15.0, C_WOOD, true],
			["rug", 0.0, 4.2, 4.0, 0.05, 2.4, 0.0, Color(0.25, 0.4, 0.62), false]],
		"tables": [[-5.0, 0.0], [0.0, 0.4], [5.0, 0.0], [-5.0, 3.6], [5.0, 3.6]],
		"npcs": {"ptav_keeper": ["Taberneira Marisa", "villager", Color(0.7, 0.45, 0.35), ["Rum de Kharzun, ensopado de peixe e notícia fresca. Escolha.", "Os ginetes não entram aqui. Ainda."], 0.0, -5.7, 0.0, 0.0],
			"ptav_sailor": ["Marujo Lino", "villager", Color(0.4, 0.55, 0.75), ["Trinta dias de mar e a primeira coisa que vejo em terra é um goblin com lança.", "O Capitão Bren jura que volta ao Bastião toda semana. Eu fico."], 5.0, -1.1, 0.0, 0.0],
			"ptav_hunter": ["Caçadora Vesna", "villager", Color(0.45, 0.6, 0.4), ["O quadro de caçadas fica cheio de lobo e goblin. Pagam bem.", "Lobo de ginete morde mais que o goblin em cima dele."], -5.0, 1.2, 180.0, 0.0],
			"ptav_bard": ["Bardo Tavio", "villager", Color(0.6, 0.5, 0.8), ["♪ Atravessamos o mar atrás de esperança... e achamos orcs! ♪", "Uma moeda e eu canto o naufrágio do Gaivota."], -6.0, -3.6, 30.0, 2.5]}},
	# Armazém da Colônia: tudo que o navio traz passa por aqui antes de ir para o mercado ou para o muro
	"in_port_warehouse": {"map": "city_port", "name": "Armazém da Colônia", "label": "Armazém", "house": [21.9, -13.9], "size": [16.0, 12.0], "floor": Color(0.5, 0.42, 0.34),
		"light": Color(1.0, 0.86, 0.62),
		"furniture": [["crate", -6.2, -4.6, 1.2, 1.2, 1.2, 10.0, C_WOOD, true], ["crate", -4.8, -4.8, 1.0, 1.0, 1.0, -8.0, C_WOOD, true], ["crate", -6.0, -3.2, 1.0, 1.0, 1.0, 25.0, C_WOOD, true],
			["barrel", 5.6, -4.8, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["barrel", 6.6, -4.8, 0.8, 1.0, 0.8, 0.0, C_WOOD, true], ["barrel", 6.1, -3.8, 0.8, 1.0, 0.8, 0.0, C_WOOD, true],
			["shelf", -1.4, -5.2, 2.2, 2.2, 0.5, 0.0, Color(0.55, 0.45, 0.35), true], ["shelf", 1.4, -5.2, 2.2, 2.2, 0.5, 0.0, Color(0.45, 0.5, 0.6), true],
			["table", 4.6, 1.6, 2.0, 0.85, 1.0, 90.0, C_WOOD, true], ["crate", -6.2, 2.2, 1.1, 1.1, 1.1, 40.0, C_WOOD, true], ["rug", 0.0, 2.6, 3.0, 0.05, 2.0, 0.0, Color(0.45, 0.5, 0.42), false]],
		"tables": [],
		"npcs": {"pwh_quartermaster": ["Intendente Moura", "villager", Color(0.6, 0.55, 0.7), ["Cada prego que chega, eu anoto. Cada prego que some, eu descubro quem levou.", "Pólvora no canto seco, farinha no alto, rum trancado. Regra do armazém."], 4.6, -0.8, 270.0, 0.0],
			"pwh_stevedore": ["Estivador Bóris", "villager", Color(0.62, 0.48, 0.36), ["Empilho caixa desde o primeiro navio. Já sei o que tem dentro pelo peso.", "Essa aqui chacoalha. Não é para chacoalhar."], -3.4, -1.6, 120.0, 2.5],
			"pwh_stowaway": ["Tinoco", "villager", Color(0.95, 0.72, 0.4), ["Shhh! Eu vim escondido no navio. A Intendente acha que eu sou caixa.", "Se perguntarem, você não me viu atrás dos barris."], 6.2, -2.4, 200.0, 0.0]}},
	# Lumeria (Ato III, GDD ato3 §5 "O Duque"): o Salão do Duque no Palácio, porta lateral a leste; abre com hx3_duke_hall
	# (PORTAL_GATES["door_in_duke_hall"]). Joalheira do 48 (anel/amuleto/capa do tier comum 48: npc[9] = "jewels48").
	"in_duke_hall": {"map": "city_lumeria", "name": "Salão do Duque", "label": "Salão do Duque", "house": [75.0, -4.0], "size": [22.0, 16.0],
		"floor": Color(0.82, 0.76, 0.7), "light": Color(1.0, 0.88, 0.86),
		"furniture": [["rug", 0.0, 0.5, 3.0, 0.05, 12.0, 0.0, Color(0.55, 0.14, 0.22), false],
			["pillar", -4.5, -4.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true], ["pillar", 4.5, -4.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true],
			["pillar", -4.5, -0.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true], ["pillar", 4.5, -0.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true],
			["pillar", -4.5, 3.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true], ["pillar", 4.5, 3.5, 0.9, 3.0, 0.9, 0.0, Color(0.93, 0.89, 0.82), true],
			["fireplace", 0.0, -7.3, 2.6, 2.8, 0.9, 0.0, C_STONE, true], ["lamp", -2.4, -7.0, 0.4, 2.2, 0.4, 0.0, Color(0.9, 0.74, 0.36), true],
			["lamp", 2.4, -7.0, 0.4, 2.2, 0.4, 0.0, Color(0.9, 0.74, 0.36), true],
			["counter", -7.4, -4.6, 4.0, 1.1, 0.9, 0.0, Color(0.42, 0.2, 0.24), true], ["shelf", -8.8, -7.4, 2.2, 2.2, 0.5, 0.0, Color(0.9, 0.74, 0.36), true],
			["shelf", -6.2, -7.4, 2.2, 2.2, 0.5, 0.0, Color(0.95, 0.6, 0.72), true], ["statue", 8.0, -6.2, 1.2, 2.6, 1.2, 0.0, Color(0.94, 0.9, 0.84), true],
			["bench", -9.6, 2.0, 2.4, 0.5, 0.8, 90.0, C_WOOD, true], ["bench", 9.6, 2.0, 2.4, 0.5, 0.8, 90.0, C_WOOD, true],
			["flowers", -9.4, 6.4, 1.2, 0.6, 1.2, 0.0, Color(0.95, 0.6, 0.72), false], ["flowers", 9.4, 6.4, 1.2, 0.6, 1.2, 0.0, Color(0.95, 0.6, 0.72), false],
			["rug", 7.4, 2.4, 3.2, 0.05, 2.2, 0.0, Color(0.42, 0.2, 0.3), false]],
		"tables": [[7.4, 2.4]],
		"npcs": {"duke_jeweller": ["Joalheira Celina", "merchant", Color(0.95, 0.7, 0.78), ["Anéis, amuletos e capas de quem já acordou. Nada aqui foi usado em baile.", "O Duque mandou derreter as máscaras do salão. Eu guardei só o ouro."], -7.4, -6.0, 0.0, 0.0, "", "jewels48"],
			"duke_butler": ["Mordomo Anselmo", "villager", Color(0.5, 0.42, 0.55), ["Quarenta anos de pé, segurando a mesma bandeja. Agora eu sento quando quero.", "O salão está aberto a quem ficou acordado. Limpe os pés: o tapete é de antes da festa."], 2.0, -4.6, 180.0, 2.0],
			"duke_lucid": ["Lúcida Marieta", "villager", Color(0.6, 0.62, 0.7), ["Pão, silêncio e um teto. Ninguém aqui pede mais nada.", "Eu dancei aqui uma vez. Hoje eu só como sentada no chão, e é melhor."], 7.4, 0.8, 180.0, 0.0]}},
}

## Pontos de colheita (F): item, forma, centro [x, z], raio e quantos. A sim espalha em chão livre (sempre igual por mapa).
## Pesca (design/gdd/profissoes.md §3.1; FishingSystem): pontos por mapa. `at` = centro (lago: centro do lago;
## rio: ponto no rio), `radius` = raio da água (o personagem pesca a até radius + Balance.FISH_NEAR do centro),
## `water` lake|river|sea|swamp|acid, `act` = faixa (peixes do ato, nível de Pesca de Balance.FISH_ACT_PROF_LEVEL).
## Sem pontos em masmorra/instância. Ato V: lava (`water: "lava"`), só com a vara do topo (Balance.FISH_LAVA_ROD_TIER).
const FISHING := {
	"city_aldara": [{"at": Vector2(6.66, 88.82), "radius": 16.0, "water": "lake", "act": 1},
		{"at": Vector2(-63.57, -54.59), "radius": 7.5, "water": "river", "act": 1}],
	"field_forest": [{"at": Vector2(-30.0, 84.0), "radius": 10.0, "water": "lake", "act": 1}],
	"field_grove": [{"at": Vector2(-22.0, -36.0), "radius": 6.2, "water": "river", "act": 1}],
	"field_marsh": [{"at": Vector2(8.0, 48.0), "radius": 16.0, "water": "swamp", "act": 1}],
	"field_crab_beach": [{"at": Vector2(-58.0, 0.0), "radius": 62.0, "water": "sea", "act": 1}],
	"field_ruins": [{"at": Vector2(125.8, -33.7), "radius": 22.0, "water": "lake", "act": 1}],
	"city_port": [{"at": Vector2(0.0, 172.0), "radius": 105.0, "water": "sea", "act": 2}],
	"field_coast": [{"at": Vector2(30.0, 200.0), "radius": 125.0, "water": "sea", "act": 2}],
	"field_steppe": [{"at": Vector2(-47.42, -24.71), "radius": 8.0, "water": "river", "act": 2}],
	"fort_frost": [{"at": Vector2(82.0, -10.0), "radius": 8.5, "water": "lake", "act": 2}],
	"fort_ghoul": [{"at": Vector2(66.0, 0.0), "radius": 10.0, "water": "lake", "act": 2}],
	"rift_garden": [{"at": Vector2(66.0, 54.0), "radius": 11.0, "water": "lake", "act": 3}],
	"field_perfume": [{"at": Vector2(50.79, -40.07), "radius": 7.5, "water": "river", "act": 3}],
	"field_parade": [{"at": Vector2(-66.0, 68.0), "radius": 9.0, "water": "lake", "act": 3}],
	"field_oaths": [{"at": Vector2(48.18, 41.33), "radius": 6.2, "water": "river", "act": 3}],
	"city_semeadura": [{"at": Vector2(-98.06, -24.0), "radius": 7.5, "water": "river", "act": 4}],
	"field_living": [{"at": Vector2(-27.0, 80.0), "radius": 8.0, "water": "swamp", "act": 4}],
	"field_spore": [{"at": Vector2(44.0, 52.0), "radius": 8.0, "water": "swamp", "act": 4}],
	"hive_core": [{"at": Vector2(0.0, 4.0), "radius": 15.0, "water": "acid", "act": 4}],
	# Ato V: rio de lava das Forjas (só a vara do topo; os outros mapas do ato não têm lava na sim)
	"field_forge": [{"at": Vector2(-90.0, -39.48), "radius": 7.5, "water": "lava", "act": 5},
		{"at": Vector2(-30.12, -36.75), "radius": 7.5, "water": "lava", "act": 5},
		{"at": Vector2(30.24, -31.61), "radius": 7.5, "water": "lava", "act": 5},
		{"at": Vector2(93.9, -28.52), "radius": 7.5, "water": "lava", "act": 5}],
}

const GATHER := {
	"city_aldara": [["herb_green", "herb", [-34.0, 48.0], 12.0, 6], ["herb_green", "herb", [42.0, 46.0], 12.0, 5], ["herb_blue", "herb_blue", [6.7, 88.8], 23.0, 7],
		["iron_ore", "ore", [-6.7, -93.6], 18.0, 6]],
	# Praia dos Caranguejos: conchas na areia seca, de ponta a ponta (l2_cascos e a repetível beach_shells do Joca)
	"field_crab_beach": [["crab_shell", "shell", [16.0, -39.0], 9.0, 4], ["crab_shell", "shell", [22.0, 8.0], 9.0, 4], ["crab_shell", "shell", [10.0, 47.0], 9.0, 4]],
	"field_forest": [["forest_mushroom", "mushroom", [-44.0, 30.0], 18.0, 7], ["forest_mushroom", "mushroom", [74.0, 45.0], 15.0, 4],
		["herb_blue", "herb_blue", [-28.0, -90.0], 14.0, 4], ["stolen_goods", "crate", [50.0, -36.0], 13.0, 6]],
	"field_ruins": [["ancient_relic", "relic", [60.0, 80.0], 14.0, 7], ["ancient_relic", "relic", [24.0, -86.0], 10.0, 3],
		["star_ore", "star", [-57.0, 53.0], 14.0, 5], ["iron_ore", "ore", [-80.0, -42.0], 14.0, 4]],
	# Cidade Élfica: ervas na margem do lago, cogumelos sob o bosque dos trents, pedra-estrela no Altar da Lua
	# e caixotes de Aço Élfico no acampamento da patrulha (guardados pelos guerreiros)
	# Porto Esperança: conchas na areia ao lado do cais
	# Mata dos Zumbidos: ervas nas trilhas, cogumelos à sombra, favos nas caixas de abelha que os ursos derrubaram (clareira da Colmeia)
	"field_grove": [["herb_blue", "herb_blue", [-40.0, 14.0], 10.0, 4], ["forest_mushroom", "mushroom", [-20.0, -40.0], 12.0, 5], ["herb_green", "herb", [10.0, 40.0], 12.0, 4]],
	# Brejo das Teias (GDD brejo-das-teias §3.7): erva azul no Charco, âmbar na borda da Mata das Teias, cogumelo na beira da lagoa
	# Campo dos Juramentos (GDD campo-dos-juramentos §3.7): cacos nas Ruas Afundadas, pedra-estrela no pé do Zigurate, erva azul a oeste
	# Arquivo de Vel'Thar: a Página de Vorhag no Salão dos Registros (só serve à quest va4)
	"dg_archive": [["vorhag_page", "relic", [37.5, 7.5], 3.0, 1]],
	"field_oaths": [["ancient_relic", "relic", [54.0, -60.0], 10.0, 4], ["star_ore", "ore", [70.0, -14.0], 8.0, 3], ["herb_blue", "herb_blue", [-60.0, 24.0], 10.0, 4]],
	"field_marsh": [["herb_blue", "herb_blue", [-60.0, -32.0], 10.0, 4], ["amber_sap", "star", [48.0, -36.0], 9.0, 3], ["forest_mushroom", "mushroom", [-30.0, 40.0], 10.0, 4]],
	"field_hollow": [["herb_green", "herb", [-20.0, 4.0], 10.0, 5], ["herb_green", "herb", [4.0, 30.0], 10.0, 4], ["forest_mushroom", "mushroom", [-30.0, 50.0], 12.0, 5],
		["forest_mushroom", "mushroom", [44.0, 8.0], 10.0, 4], ["honey_comb", "crate", [10.0, 63.0], 9.0, 5]],
	"city_port": [["crab_shell", "shell", [16.0, 60.0], 5.0, 3], ["palisade_log", "crate", [-33.0, 62.0], 6.0, 6]],      # toras do estaleiro (hx_df_logs)
	# Costa Partida: conchas na praia, erva azul no mangue, ferro nas falésias
	"field_coast": [["crab_shell", "shell", [-4.0, 64.0], 10.0, 5], ["herb_blue", "herb_blue", [-78.0, 2.0], 10.0, 4], ["iron_ore", "ore", [-10.0, -70.0], 10.0, 4]],
	# Estepes de Cinza: ferro nas duas pontas do norte, erva azul no capim e as presas do Cemitério dos Mamutes (entre os trolls do sudoeste)
	"field_steppe": [["iron_ore", "ore", [-70.0, -34.0], 9.0, 4], ["herb_blue", "herb_blue", [-38.0, 40.0], 8.0, 4], ["iron_ore", "ore", [54.0, -78.0], 9.0, 4],
		["mammoth_tusk", "relic", [-78.0, 63.0], 9.0, 5]],
	# Monte Kharzun: Aço Anão na boca das Minas, Basalto Rúnico perto do santuário anão, erva azul no caminho da cabana do xamã
	# (Erva de Cinza, Ovo do Lobo Atroz e Brasa de Kharzun com estágio = WP10; gather_hint no JSON)
	"field_kharzun": [["dwarf_steel", "ore", [-86.0, -6.0], 12.0, 6], ["basalt_ore", "ore", [-74.0, 52.0], 9.0, 4], ["herb_blue", "herb_blue", [-42.0, 32.0], 12.0, 6],
		["kharzun_ember_core", "star", [72.0, -52.0], 9.0, 4, {"if": Q_KH_FORGE}]],     # K1c: brasa na Forja Negra retomada
	# Salão dos Matadores: ervas da cripta de venenos (sala lateral). Cidadela: basalto na caverna dos trolls, aço anão na fundição
	"dg_slayers": [["herb_blue", "herb_blue", [30.0, -15.0], 7.0, 4]],
	"kharzun_citadel": [["basalt_ore", "ore", [44.0, 44.0], 7.0, 3], ["dwarf_steel", "ore", [34.0, 2.0], 7.0, 3]],
	"elf_city": [["herb_blue", "herb_blue", [-70.0, 30.0], 12.0, 5], ["forest_mushroom", "mushroom", [58.0, -40.0], 14.0, 5],
		["star_ore", "star", [-40.0, -92.0], 12.0, 5], ["elf_steel", "crate", [70.0, 64.0], 10.0, 4]],
	# Ato III (gather_hint dos JSON): Fitas do Festim nas caixas da festa, Porcelana Chorosa nos cacos de máscara, Uvas Amargas
	# nos terraços (WP11); engrenagens e flores de papel seguem sem item (as missões usam KILL/COLLECT de material)
	"city_lumeria": [["festim_ribbon", "crate", [44.0, 44.0], 9.0, 4], ["weeping_porcelain", "relic", [10.0, -53.0], 6.0, 2]],
	"field_perfume": [["festim_ribbon", "crate", [18.0, -66.0], 7.0, 4], ["weeping_porcelain", "relic", [80.0, -10.0], 6.0, 2], ["herb_blue", "herb_blue", [38.0, 16.0], 6.0, 3],
		["bitter_grapes", "herb", [-66.0, -16.0], 14.0, 6], ["bitter_grapes", "herb", [76.0, 32.0], 10.0, 4]],      # Uvas Amargas (gather_hint; hx3_grapes, Vinho Claro)
	# Ato IV (gather_hint dos JSON; os itens de missão do WP10 entram com as missões): Quitina Viva nas carcaças do enxame
	"field_living": [["living_chitin", "shell", [16.0, -44.0], 7.0, 3], ["living_chitin", "shell", [64.0, 66.0], 7.0, 3]],
	"field_spore": [["living_chitin", "shell", [47.0, 32.0], 7.0, 3], ["living_chitin", "shell", [-18.0, 71.0], 7.0, 3]],
	"hive_core": [["living_chitin", "shell", [78.0, -8.0], 5.0, 3], ["living_chitin", "shell", [-78.0, -8.0], 5.0, 3], ["synapse_gland", "mushroom", [30.0, 28.0], 6.0, 2],
		["synapse_gland", "mushroom", [-36.0, -52.0], 6.0, 2]],
	"field_parade": [["festim_ribbon", "crate", [12.0, -62.0], 8.0, 5], ["festim_ribbon", "crate", [-64.0, 36.0], 7.0, 3], ["weeping_porcelain", "relic", [55.0, -63.0], 6.0, 2],
		["weeping_porcelain", "relic", [-52.0, 74.0], 6.0, 2]],
	# Ato V (gather_hint dos JSON; os itens de missão do WP10 entram com as missões): Bronze Jurado no minério, Brasa de Juramento nas Forjas
	"field_ash": [["votive_bronze", "ore", [-36.0, 48.0], 6.0, 3], ["votive_bronze", "ore", [22.0, -56.0], 6.0, 3]],
	"field_forge": [["votive_bronze", "ore", [-55.0, 19.0], 6.0, 3], ["votive_bronze", "ore", [-14.0, -50.0], 6.0, 3], ["votive_ember", "star", [20.0, -64.0], 5.0, 2]],
	"throne_citadel": [["votive_bronze", "ore", [-84.0, 10.0], 5.0, 3], ["votive_bronze", "ore", [44.0, 70.0], 5.0, 3], ["votive_ember", "star", [-22.0, -50.0], 5.0, 2],      # gather_hint do JSON (WP6)
		["votive_ember", "star", [90.0, -6.0], 4.0, 2]],
}

## Bichos de ambiente (só apresentação, game/world/ambient_life.gd): por mapa, [tipo, centro [x, z], raio, quantos].
const AMBIENT_LIFE := {
	# Acampamento da Concórdia (Ato V): corvos sobre a Linha de Estacas e o Cemitério de Bandeiras, mariposas na Mesa da Concórdia
	"city_concordia": [["crow", [0.0, -55.0], 16.0, 4], ["crow", [61.0, -5.0], 14.0, 3], ["moth", [0.0, 0.0], 6.0, 6], ["crow", [-62.0, 26.0], 10.0, 2]],
	"field_ash": [["crow", [-66.0, 0.0], 18.0, 4], ["vulture", [6.0, -60.0], 16.0, 3], ["crow", [52.0, -41.0], 12.0, 3]],
	"field_forge": [["ember", [4.0, -65.0], 12.0, 10], ["ember", [0.5, -30.0], 14.0, 8], ["vulture", [43.0, 55.0], 14.0, 3]],
	# Forte Semeadura (Ato IV): corvos sobre os silos queimados e a Trincheira, mariposas no braseiro do farol
	"city_semeadura": [["crow", [3.0, -74.0], 16.0, 4], ["crow", [0.0, 56.0], 18.0, 3], ["moth", [14.14, -14.14], 6.0, 6], ["crow", [-72.0, -12.0], 12.0, 2]],
	# Cidade Élfica (faixa élfica viva): gaviões altos sobre o lago oeste no lugar dos grifos (só visual), borboletas no jardim da
	# Saelis, mariposas nas lanternas da feira e corvos sobre o Forte da Matilha
	"elf_city": [["hawk", [-98.0, 20.0], 22.0, 2], ["butterfly", [-35.4, 35.4], 8.0, 6], ["moth", [35.4, 35.4], 8.0, 6], ["crow", [14.0, -90.0], 12.0, 3]],
	# Vale de Aldara: galinhas no cercado do celeiro e na fazenda, corvos no trigal (GDD living-towns R5)
	# Posto dos Caçadores: corvos sobre a paliçada e mariposas na luz da Fogueira Comunal
	"field_forest": [["crow", [-5.0, 0.0], 18.0, 4], ["moth", [-5.0, 0.0], 5.0, 7]],
	# Bastião da Aurora (faixa da Aurora viva, B6): corvos sobre o front oeste e o cemitério do Osric, morcegos no front sul,
	# mariposas nas lanternas da praça (pombas depois do Lich pedem bicho condicional na apresentação: em aberto)
	"field_ruins": [["crow", [-84.0, 0.0], 14.0, 4], ["bat", [0.0, 88.0], 12.0, 4], ["moth", [13.8, 23.8], 5.0, 6], ["moth", [-13.8, -23.8], 5.0, 6],
		["crow", [74.0, -38.0], 8.0, 3]],
	# Mata dos Zumbidos: corvos sobre o acampamento, mariposas na fogueira e no Prado de Flores
	"field_grove": [["crow", [-58.0, -6.0], 14.0, 3], ["moth", [-58.0, -6.0], 5.0, 6], ["crow", [50.0, 13.0], 22.0, 5]],
	"field_hollow": [["crow", [2.0, -12.0], 16.0, 3], ["moth", [2.0, -12.0], 5.0, 6], ["moth", [-45.0, 30.0], 10.0, 6]],
	# Praia dos Caranguejos: gaivotas no rancho do Joca, no meio da praia e no Recife do Rei; caranguejinhos (enfeite) na areia do rancho
	"field_crab_beach": [["gull", [-38.0, -68.0], 14.0, 5], ["gull", [6.0, 2.0], 24.0, 6], ["gull", [-30.0, 62.0], 14.0, 4], ["crab", [-40.0, -70.0], 6.0, 4]],
	"city_aldara": [["hen", [-15.6, 16.4], 2.0, 4], ["hen", [-63.0, 70.0], 5.0, 5], ["crow", [-70.0, 76.0], 9.0, 3]],
	"city_port": [["gull", [0.0, 58.0], 16.0, 6], ["gull", [0.0, 10.0], 24.0, 3], ["crab", [16.0, 62.0], 6.0, 4], ["crab", [-18.0, 60.0], 5.0, 3]],
	"field_coast": [["gull", [-10.0, 72.0], 24.0, 6], ["gull", [50.0, 62.0], 14.0, 4], ["gull", [-82.0, 30.0], 16.0, 3], ["crab", [16.0, 72.0], 10.0, 5],
		["crab", [-70.0, 52.0], 7.0, 3], ["crab", [-14.0, 76.0], 8.0, 4], ["crow", [70.0, -55.0], 10.0, 3]],
	"dg_goblin": [["bat", [0.0, 25.0], 9.0, 5], ["bat", [-38.0, -5.0], 8.0, 4], ["bat", [35.0, -20.0], 8.0, 4], ["bat", [0.0, -50.0], 7.0, 3]],
	"field_steppe": [["hawk", [0.0, 0.0], 30.0, 2], ["vulture", [-78.0, 63.0], 14.0, 4], ["hawk", [60.0, -35.0], 22.0, 2], ["vulture", [68.0, 48.0], 16.0, 3],
		["moth", [-34.0, 22.0], 8.0, 7], ["moth", [-40.0, 50.0], 8.0, 6]],
	"fort_trolls": [["vulture", [-30.0, 0.0], 16.0, 4], ["crow", [13.0, 0.0], 12.0, 3]],
	"fort_fire": [["crow", [24.6, 17.2], 15.0, 5], ["vulture", [-20.0, -40.0], 18.0, 2]],
	"fort_war": [["vulture", [26.0, -15.0], 16.0, 4], ["crow", [-21.0, 8.0], 12.0, 4]],
	# Monte Kharzun: corvos de cinza sobre a paliçada e as Minas, abutres no Canil e na encosta, brasas no ar sobre a lava
	"field_kharzun": [["crow", [0.0, 0.0], 22.0, 4], ["crow", [-80.0, -4.0], 12.0, 4], ["vulture", [88.0, 10.0], 16.0, 4], ["vulture", [0.0, -93.0], 18.0, 3],
		["hawk", [-40.0, 40.0], 26.0, 2], ["ember", [20.0, -49.0], 12.0, 10], ["ember", [60.0, -47.0], 12.0, 10], ["ember", [-25.0, -64.0], 10.0, 8],
		["ember", [100.0, -41.0], 10.0, 8], ["ember", [-60.0, 73.0], 10.0, 8], ["ember", [56.0, -76.0], 7.0, 8]],
	"dg_slayers": [["bat", [0.0, 27.5], 9.0, 4], ["bat", [-15.0, -10.0], 9.0, 4], ["bat", [5.0, -50.0], 9.0, 3]],
	"kharzun_citadel": [["bat", [0.0, 36.0], 12.0, 5], ["bat", [72.0, 24.0], 7.0, 4], ["bat", [0.0, -54.0], 12.0, 4]],
	# Ato III (WP12): pombos nos telhados do Bairro e da Praça, mariposas nas lanternas que nunca apagam, borboletas no Jardim das Fontes
	"city_lumeria": [["dove", [-75.0, 0.0], 16.0, 5], ["moth", [-75.0, 0.0], 6.0, 6], ["moth", [0.0, 0.0], 10.0, 8], ["dove", [0.0, -62.0], 14.0, 5], ["moth", [51.0, -4.0], 8.0, 6],
		["butterfly", [4.0, 62.0], 10.0, 8], ["butterfly", [-31.8, 43.2], 6.0, 5]],
	"field_perfume": [["crow", [0.0, 0.0], 18.0, 3], ["crow", [-76.0, -2.0], 20.0, 4], ["moth", [-40.0, -57.0], 12.0, 8], ["moth", [-48.0, 79.0], 6.0, 6]],
	"field_parade": [["crow", [0.0, 0.0], 16.0, 3], ["crow", [-75.0, 24.0], 18.0, 4], ["moth", [30.0, 71.0], 10.0, 8], ["moth", [10.0, -75.0], 10.0, 6]],
}

## Veios novos da Mineração (GDD profissoes §3.2, AC2: >= 6 veios por ato): mesmo formato do GATHER, somados DEPOIS dos pontos
## de sempre (as posições espalhadas dos antigos não mudam). Minério = o do tier da faixa (Balance.MINE_TIERS); centros conferidos
## em chão livre (sonda do agente de gemas, 2026-12-11).
const MINE_VEINS := {
	"field_hollow": [["copper_ore", "ore", [-58.0, 46.0], 6.0, 3], ["copper_ore", "ore", [22.0, -42.0], 6.0, 3]],
	"field_forest": [["iron_ore", "ore", [-62.0, 18.0], 6.0, 3]],
	"field_grove": [["iron_ore", "ore", [46.0, -42.0], 6.0, 3]],
	"field_ruins": [["silver_ore", "ore", [58.0, 26.0], 6.0, 3], ["silver_ore", "ore", [-30.0, -86.0], 6.0, 3]],
	"field_perfume": [["adamantite_ore", "ore", [-62.0, 42.0], 6.0, 3], ["adamantite_ore", "ore", [34.0, -30.0], 6.0, 3]],
	"field_parade": [["adamantite_ore", "ore", [-94.0, -46.0], 6.0, 3], ["adamantite_ore", "ore", [26.0, -30.0], 6.0, 3]],
	"field_living": [["aurora_ore", "ore", [-76.0, -28.0], 6.0, 3], ["aurora_ore", "ore", [44.0, 44.0], 6.0, 3]],
	"field_spore": [["aurora_ore", "ore", [-60.0, 20.0], 6.0, 3], ["aurora_ore", "ore", [36.0, -4.0], 6.0, 3]],
}

## Ponto de colheita: [item, forma, centro, raio, quantos, (opcional) {"if"/"unless": quest}] (estágio por WorldState).
static func gather_rules(map_id: String) -> Array:
	var out: Array = []
	for g in GATHER.get(map_id, []) + MINE_VEINS.get(map_id, []):
		var r := {"item": g[0], "kind": g[1], "at": Vector3(g[2][0], 0, g[2][1]), "radius": g[3], "count": g[4]}
		if g.size() > 5:
			for k in ["if", "unless"]:
				if (g[5] as Dictionary).has(k):
					r[k] = g[5][k]
		out.append(r)
	return out

## Porta de cada casa que abre: centro da casa no JSON (a mais perto de `house`), direção da frente e ponto da porta.
static func _interior_doors(z: Dictionary, host: String = "city_aldara") -> Dictionary:
	var out := {}
	for iid in INTERIORS:
		if interior_map(iid) != host:
			continue
		var want := Vector3(INTERIORS[iid]["house"][0], 0, INTERIORS[iid]["house"][1])
		var best: Dictionary = {}
		var bd := 1e9
		for o in z["obstacles"]:
			if o.get("kind", "") != "house":
				continue
			var d: float = (o["pos"] as Vector3).distance_to(want)
			if d < bd:
				bd = d
				best = o
		if best.is_empty():
			continue
		var rot := deg_to_rad(float(best.get("rot", 0.0)))
		var front := Vector3(sin(rot), 0, cos(rot))             # o modelo da casa tem a porta em +z local
		var depth: float = (best["size"] as Vector3).z
		out[iid] = {"door": (best["pos"] as Vector3) + front * (depth * 0.5 + 0.9), "front": front}
	return out

## Mapa onde fica a casa que abre (sem `map`: Aldara).
static func interior_map(id: String) -> String:
	return str(INTERIORS[id].get("map", "city_aldara"))

## Mapas que têm casa que abre.
static func interior_hosts() -> Array:
	var out: Array = []
	for iid in INTERIORS:
		if not out.has(interior_map(iid)):
			out.append(interior_map(iid))
	return out

static func _interior(id: String, doors: Dictionary) -> MapDef:
	var d: Dictionary = INTERIORS[id]
	var host := interior_map(id)
	var w: float = d["size"][0]
	var h: float = d["size"][1]
	var obs: Array = []
	# paredes: fundo e lados altos; frente baixa (lado da câmera) com o vão da porta
	var nx := ceili(w / 4.0)
	var nz := ceili(h / 4.0)
	for i in range(nx):
		var x := -w * 0.5 + (i + 0.5) * w / nx
		obs.append(_ob("iwall", x, -h * 0.5 - 0.15, w / nx, 3.0, 0.3, C_STONE))
	var side_len := w * 0.5 - 1.0           # frente: um pedaço de cada lado do vão da porta (2 m)
	for sx in [-1.0, 1.0]:
		obs.append(_ob("iwall", sx * (1.0 + side_len * 0.5), h * 0.5 + 0.15, side_len, 0.9, 0.3, C_STONE))
	for i in range(nz):
		var zz := -h * 0.5 + (i + 0.5) * h / nz
		for sx in [-1.0, 1.0]:
			obs.append(_ob("iwall", sx * (w * 0.5 + 0.15), zz, 0.3, 3.0, h / nz, C_STONE))
	var door := _ob("door", 0.0, h * 0.5 + 0.15, 1.6, 2.3, 0.3, C_WOOD)
	door["solid"] = false
	obs.append(door)
	for f in d["furniture"]:
		var o := _ob(f[0], float(f[1]), float(f[2]), float(f[3]), float(f[4]), float(f[5]), f[7], float(f[6]), bool(f[8]))
		obs.append(o)
	for t in d["tables"]:                   # mesa + 2 banquinhos (taverna cheia)
		obs.append(_ob("table", float(t[0]), float(t[1]), 2.0, 0.85, 1.0, C_WOOD))
		for sx in [-1.0, 1.0]:
			obs.append(_ob("stool", float(t[0]) + sx * 0.0, float(t[1]) + sx * 0.95, 0.5, 0.5, 0.5, C_WOOD, 0.0, false))
	var npcs: Array = []
	for nid in d["npcs"]:
		var n: Array = d["npcs"][nid]
		var nd := _npc(nid, n[0], float(n[4]), float(n[5]), n[1], n[2], n[3], float(n[6]))
		if float(n[7]) > 0.0:
			nd["wander"] = float(n[7])
		if n.size() > 8 and str(n[8]) != "":     # quadro/objeto que "fala": prop no lugar do boneco
			nd["model"] = n[8]
		if n.size() > 9:                    # loja do morador (só "jewels48" hoje: joias/capas do tier comum 48)
			nd["shop"] = interior_shop(str(n[9]))
		nd["look_seed"] = absi(nid.hash()) % 100000
		npcs.append(nd)
	var back: Dictionary = doors.get(id, {"door": Vector3.ZERO, "front": Vector3(0, 0, 1)})
	var out_pos: Vector3 = back["door"] + back["front"] * 1.9
	var exit := _portal("exit_" + id, 0.0, h * 0.5 - 0.45, host, out_pos.x, out_pos.z, "Sair")
	exit["radius"] = 0.9
	exit["door"] = true
	var band: Vector2i = {"city_aldara": Vector2i(1, 30), "city_lumeria": Vector2i(45, 50)}.get(host, Vector2i(30, 45))
	return _mk({"id": id, "name": d["name"], "is_town": true, "interior": true, "level_range": band, "parent_map": host,
		"size": Vector2(w, h), "ground_color": d["floor"], "ground_color_alt": (d["floor"] as Color).darkened(0.1), "ambient": d["light"],
		"sun_energy": 0.9, "spawn_point": Vector3(0, 0, h * 0.5 - 2.6), "obstacles": obs, "portals": [exit], "npcs": npcs, "bot_population": 0})

## Mercadoria de morador de interior. "jewels48" = anel, amuleto e capa dos 3 temas no tier comum 48 (Joalheira do Duque).
static func interior_shop(key: String) -> Array:
	var out: Array = []
	if key == "jewels48":
		var top: int = Balance.COMMON_TIER_LEVELS.find(48)          # a Joalheira do Duque vende o 48 (o 54 do Ato IV não)
		for piece in GearCatalog.THEME_PIECES:
			for theme in GearCatalog.THEMES:
				out.append("%s_%s_t%d" % [piece, theme, top])
	return out

## Portas das casas em Aldara (entram no MapDef do vale).
static func _door_portals(doors: Dictionary, host: String = "city_aldara") -> Array:
	var out: Array = []
	for iid in doors:
		if interior_map(iid) != host:
			continue
		var p: Vector3 = doors[iid]["door"]
		var d: Dictionary = INTERIORS[iid]
		var pt := _portal("door_" + iid, p.x, p.z, iid, 0.0, float(d["size"][1]) * 0.5 - 2.6, d["label"])
		pt["radius"] = 0.8
		pt["player_only"] = true             # bots e moradores passam na frente sem entrar
		pt["door"] = true
		if PORTAL_GATES.has(pt["id"]):        # casa que só abre com missão (Salão do Duque)
			pt["gate"] = PORTAL_GATES[pt["id"]]
		out.append(pt)
	return out

static func _dungeon(id: String) -> MapDef:
	var d: Dictionary = DUNGEON_DEFS[id]
	var z := load_zone(id)
	var npcs := _place_npcs(id, z["npc_pos"]) + living_npcs(LIVING_NPCS.get(id, {}))
	if r1_wings_ready():                    # R1 M5: a Vigia sai do Coração (3ª ala) e vai para a entrada da raide (1ª ala)
		if id == "rift_heart":
			npcs = npcs.filter(func(n): return not R1_WING_NPCS.has(str(n["id"])))
		elif id == R1_WING_MAPS[0]:
			npcs.append_array(_r1_entry_npcs(z))
	if r2_wings_ready():                    # R2 M6: a Coletora sai do Coração do Coro (3ª ala) e vai para a entrada da raide (1ª ala)
		if id == "hive_heart":
			npcs = npcs.filter(func(n): return not R2_WING_NPCS.has(str(n["id"])))
		elif id == R2_WING_MAPS[0]:
			npcs.append_array(_wing_entry_npcs(z, "hive_heart", R2_WING_NPCS))
	if r3_wings_ready():                    # R3 M6: Brann sai do Trono (3ª ala) e vai para a entrada da raide (1ª ala)
		if id == "throne_heart":
			npcs = npcs.filter(func(n): return not R3_WING_NPCS.has(str(n["id"])))
		elif id == R3_WING_MAPS[0]:
			npcs.append_array(_wing_entry_npcs(z, "throne_heart", R3_WING_NPCS))
	z.erase("npc_pos")
	if id in ACT4_WP6_MAPS:                 # Ato IV: raio dos nós, Boca-de-Raiz só na biomassa, válvulas (sem o × do enxame)
		var raw := act3_zone_data(id)
		_swarm_spawners(z, raw, false)
		_valves(z, raw, id)
	if id in ACT5_WP6_MAPS:                 # Ato V: graus por estágio na Arena, ajustes votivos, chefe só se já existe (WP8)
		_act5_dungeon(z, act3_zone_data(id), id)
	var col: Color = d["ground"]
	var parent: String = d["parent"]
	if id == "rift_heart" and r1_wings_ready():
		parent = "rift_heart_w2"                # R1 M5: o Coração é a 3ª ala
	if id == "hive_heart" and r2_wings_ready():
		parent = "hive_heart_w2"                # R2 M6: o Coração do Coro é a 3ª ala
	if id == "throne_heart" and r3_wings_ready():
		parent = "throne_heart_w2"              # R3 M6: a Sala do Trono é a 3ª ala
	z.merge({"id": id, "name": d["name"], "is_town": false, "level_range": d["levels"], "parent_map": parent,
		"ground_color": col, "ground_color_alt": col.darkened(0.08), "ambient": d["ambient"], "sun_energy": d["sun"], "bot_population": 0, "npcs": npcs})
	var md := _mk(z)
	var raw := act3_zone_data(id) if FileAccess.file_exists(ZONE_PATH % id) else {}
	if r1_wings_ready() and (id in R1_WING_MAPS or id == "rift_heart"):
		_wing_dungeon(md, raw)
	elif r2_wings_ready() and (id in R2_WING_MAPS or id == "hive_heart"):     # R2/R3 M6: o mesmo molde (sem isso os bots não têm rota)
		_wing_dungeon(md, raw)
	elif r3_wings_ready() and (id in R3_WING_MAPS or id == "throne_heart"):
		_wing_dungeon(md, raw)
	if md.conquest_vis.is_empty():          # salão de 2 estados (Estufa R1, Câmara R2, Oferendas R3): lotes det_<tag> por marca de mundo
		md.conquest_vis = (raw.get("stage_tags", []) as Array).duplicate(true)
	return md

## Lugar de masmorra (boca de caverna, coliseu): a chegada de missão (REACH) vale até a porta dele. O centro do lugar fica dentro
## do prédio/rocha, e a porta pode estar além de QuestSystem.REACH_RANGE (Coliseu dos Campos de Cinza: 15,6 m, o chão andável
## mais perto a 13,7 m: a missão nunca fechava e a porta pedia a missão). `reach` = distância até o portal mais perto
## (a até Balance.PLACE_DOOR_MAX m) + Balance.PLACE_DOOR_PAD; lido por QuestSystem._arrived.
static func _place_reach(places: Array, portals: Array) -> void:
	for pl: Dictionary in places:
		if str(pl["type"]) != "dungeon":
			continue
		var best := INF
		for pt: Dictionary in portals:
			best = minf(best, (pt["pos"] as Vector3).distance_to(pl["pos"]))
		if best <= Balance.PLACE_DOOR_MAX and best + Balance.PLACE_DOOR_PAD > QuestSystem.REACH_RANGE:
			pl["reach"] = best + Balance.PLACE_DOOR_PAD

## Ala de raide (R1 M5): o bloco "dungeon" do JSON vira MapDef.dungeon (rota, bandos, salões: BotDungeon segue a rota) e cada
## `gates[]` vira um colisor de estágio "after:<ids>" (InstanceSystem.gate_closed: fechado só na Heroica, até os chefes caírem).
## Índices de packs/bosses = os spawners do JSON, que vêm primeiro no MapDef (os do catálogo entram depois).
static func _wing_dungeon(md: MapDef, raw: Dictionary) -> void:
	var db: Variant = raw.get("dungeon", {})
	if not (db is Dictionary) or (db as Dictionary).is_empty():
		return
	md.dungeon = (db as Dictionary).duplicate(true)
	for g in md.dungeon.get("gates", []):
		var q: Array = g.get("choke", [])
		if q.size() >= 3:
			md.obstacles.append(_gate_wall(q, "after:" + ",".join(g.get("after_ids", []))))

# ---------------------------------------------------------------------------
## Vale de Aldara: zona estilo Erenshor gerada no Blender (tools/blender/zones/build_city_aldara.py).
## O JSON traz colisão, props, spawners, posições de NPC, portais, estradas e água; aqui ficam nomes e falas.
const ALDARA_NPCS := {
	"elder": ["Ancião Ravi", "quest", Color(0.75, 0.65, 0.9), ["Aldara resiste há 300 anos. Com gente como você, resiste mais 300.", "Fale com a Capitã Mira se procura trabalho."]],
	"captain": ["Capitã Mira", "quest", Color(0.85, 0.7, 0.4), ["A guarda está sem braços. Monstros na Campina, bandidos na Floresta...", "WASD para mover, botão esquerdo ataca, direito bloqueia. 1-6 são skills."]],
	"smith": ["Brom, o Ferreiro", "smith", Color(0.8, 0.5, 0.3), ["Anéis e amuletos eu forjo com o que você trouxer. E aprimoro sua arma e armadura: +1 até +9, sem quebrar.", "No +5 a peça começa a brilhar. No +9... você vai ver de longe."]],
	"alchemist": ["Lyra, a Alquimista", "alchemy", Color(0.5, 0.8, 0.6), ["Gel de slime, erva verde... poção de vida. Simples assim.", "Poções vão em F1, F2 e F3. Configure na bolsa (tecla I)."]],
	"merchant": ["Mercador Tobias", "merchant", Color(0.9, 0.8, 0.5), ["Poções, elixires e um bom preço pelo que você trouxe das caçadas."]],
	"relic": ["Iara, a Relicária", "relic", Color(0.95, 0.6, 0.25), ["Moedas lendárias? Eu forjo a peça que você escolher.", "Nível 5 custa 1 moeda, nível 10 custa 2, e assim por diante."]],
	"storage": ["Guarda-volumes Nilo", "storage", Color(0.45, 0.6, 0.75), ["Deixe aqui o que não cabe na bolsa. Fica tudo guardado, até você voltar.", "Cada personagem tem o seu depósito. Ninguém mexe."]],
	"board": ["Quadro de Avisos", "board", Color(0.6, 0.45, 0.3), ["Procura-se: aventureiros para a Campina (1-10), Floresta (10-20) e Ruínas (20-30).", "Dica: skills chegam com o nível; o rank delas sobe com a Mestra de Skills, no pátio de treino do Quartel (norte).", "Feira do Trigo todos os dias na rua do Mercado (leste). Ofícios a oeste: ferraria e botica. A Estátua do Fundador fica no pátio a nordeste."]],
	"guard_s": ["Guarda", "guard", Color(0.6, 0.6, 0.75), ["O portão sul leva ao lago dos slimes. Monstros fracos, bons para começar."]],
	"guard_e": ["Guarda", "guard", Color(0.6, 0.6, 0.75), ["Estrada leste: bosque dos javalis e, no fim do vale, o desfiladeiro da Floresta (nível 10+)."]],
	"guard_w": ["Guarda", "guard", Color(0.6, 0.6, 0.75), ["Oeste: a ponte do rio, a clareira do Rei Javali e a passagem para as Ruínas (nível 20+)."]],
	"guard_n": ["Guarda", "guard", Color(0.6, 0.6, 0.75), ["Ao norte ficam as colinas dos lobos. O castelo na colina é do conde; ninguém sobe lá."]],
	"meadow_guard": ["Guarda da Estrada", "guard", Color(0.6, 0.6, 0.75), ["Slimes no lago, javalis no bosque a leste, lobos nas colinas ao norte. O Rei Javali fica na clareira a oeste."]],
}
## Moradores de Aldara que passeiam (a cidade não fica parada): nome, cor, falas, casa [x, z] e
## raio de passeio (`wander`) ou ronda por pontos (`route`). Cada um tem um visual sorteado pela semente.
const VILLAGERS := {
	"vil_farmer": ["Lavrador Beto", Color(0.62, 0.5, 0.3), ["O trigo vai bem este ano. Os slimes azuis é que comem as cenouras.", "Se for à fazenda, diga ao Ferdinando que eu mandei lembranças."], [-66.5, 67.0], 5.0],
	"vil_fisher": ["Pescadora Nalu", Color(0.4, 0.6, 0.75), ["Os caranguejos tomaram a enseada depois do lago: a passagem fica na margem sul. Dizem que tem um enorme lá no fundo.", "Peixe bom aqui só no píer. O resto é pinça."], [8.5, 68.5], 2.5],
	"vil_kid_a": ["Pipo", Color(0.95, 0.75, 0.35), ["Quando eu crescer vou caçar o Rei Javali!", "Você já viu o castelo da colina por dentro? Eu não."], [-3.0, -5.5], 7.0],
	"vil_kid_b": ["Lia", Color(0.9, 0.5, 0.65), ["Pega-pega! Você tá com ele!", "Minha mãe disse para eu não passar do portão."], [5.5, 5.5], 7.0],
	"vil_couple_a": ["Dona Celeste", Color(0.75, 0.55, 0.8), ["Cinquenta anos de casados e ele ainda me traz flores do lago.", "Que dia bonito no pátio do Fundador."], [20.6, -24.4], 2.0],
	"vil_couple_b": ["Seu Augusto", Color(0.5, 0.45, 0.4), ["As flores do lago? Ah... eu compro do mercador. Não conte a ela.", "No meu tempo os slimes eram menores."], [24.6, -24.0], 2.0],
	"vil_baker": ["Padeira Rosa", Color(0.95, 0.85, 0.6), ["Pão quentinho para quem volta da caça!", "Farinha da fazenda, mel da floresta. Simples e bom."], [16.8, 7.81], {"facing": 180.0}],
	"vil_bard": ["Bardo Fennel", Color(0.55, 0.75, 0.45), ["♪ Lá na Campina o javali corria... ♪", "Toda canção precisa de um herói. Está procurando trabalho?"], [3.2, 18.2], 2.0],
	"vil_monk": ["Irmão Odo", Color(0.85, 0.8, 0.7), ["Que a luz guie seus passos pela Campina.", "Os mortos das Ruínas não descansam. Reze por eles."], [8.6, -7.6], 3.5],
	"vil_porter": ["Carregador Juca", Color(0.6, 0.45, 0.35), ["Caixas para o mercador, caixas para o ferreiro... minhas costas!", "Se vir o Tobias, diga que a carga atrasou."], [-7.03, 23.87], [[-7.03, 23.87], [-2.6, 22.2], [-1.5, 14.0], [1.6, 9.2], [9.0, 1.2], [15.0, 1.6], [16.8, 4.41], [15.0, 1.6], [9.0, 1.2], [1.6, 9.2], [-1.5, 14.0], [-2.6, 22.2]]],
	"vil_patrol": ["Guarda de Ronda", Color(0.6, 0.6, 0.75), ["Ronda tranquila. Os monstros não passam do muro.", "Mantenha a arma na bainha dentro da vila."], [0.0, -30.0], [[0.0, -30.0], [11.5, -27.7], [21.2, -21.2], [27.7, -11.5], [29.4, -5.9], [27.7, -11.5], [21.2, -21.2], [11.5, -27.7], [0.0, -30.0], [-11.5, -27.7], [-21.2, -21.2], [-27.7, -11.5], [-29.4, -5.9], [-27.7, -11.5], [-21.2, -21.2], [-11.5, -27.7]]],      # ronda pela metade norte da Rua da Ronda (raio 30, lado do Quartel): vai até quase o leste, volta, vai até quase o oeste
}
## Extras dos moradores de Aldara que trabalham na Feira do Trigo (GDD living-towns R1/R2): a Padeira fica na banca dela
## (pregão) e o Carregador leva os sacos da carroça do celeiro às bancas.
const VILLAGER_EXTRAS := {
	# Faixa élfica viva (GDD elf-band-living §3.1/3.2): a Mensageira Aryn cumpre a fala ("recados para os fortes") e para em cada forte
	# até o Rei; a ronda da Lúthia contorna a cerca do pátio do Quartel (a perna antiga cruzava a cerca em 34,6/-23,5); Dalva e Tito
	# correm para a Fogueira Comunal quando há leva viva no Posto (`alarm`, NpcSystem).
	"elf_courier": {"unless": "el6_king", "flow": true, "barks": ["Recado para o forte!", "Não me atrase, humano.", "Ida e volta, todo dia."],
		"route": [[40.6, 10.9], [42.0, 0.0], [52.8, 0.0], [64.0, 0.0], [66.0, 0.0], [69.3, 1.9], [72.0, 4.0], [72.8, 7.9], [73.0, 10.0], [74.6, 13.2, 8], [73.0, 10.0], [72.8, 7.9], [72.0, 4.0], [69.3, 1.9], [66.0, 0.0], [56.0, 0.0], [46.0, -3.0], [40.7, -10.4], [32.0, -19.0], [30.6, -28.8], [22.0, -35.5], [13.0, -39.9], [4.0, -41.5], [0.0, -46.4], [0.0, -56.0], [0.0, -64.0], [0.0, -66.0], [3.1, -68.0], [6.0, -70.0], [8.7, -72.7], [10.0, -74.0], [11.4, -75.6, 8], [10.0, -74.0], [8.7, -72.7], [6.0, -70.0], [3.1, -68.0], [0.0, -66.0], [0.0, -56.0], [-3.0, -46.0], [-7.9, -41.2], [-17.0, -37.0], [-26.6, -38.0], [-30.3, -43.2], [-34.0, -48.5], [-36.7, -52.4], [-37.9, -54.1], [-39.4, -58.2], [-41.0, -64.0], [-40.6, -67.2, 8], [-41.0, -64.0], [-39.4, -58.2], [-37.9, -54.1], [-36.7, -52.4], [-34.0, -48.5], [-30.3, -43.2], [-26.8, -32.4], [-33.0, -24.0], [-39.0, -15.5], [-41.7, 5.3], [-38.0, 15.0], [-34.0, 24.7], [-26.0, 32.0], [-17.9, 38.0], [-8.0, 40.5], [2.6, 41.9], [13.0, 39.5], [22.5, 35.5], [24.5, 31.0], [30.0, 24.0], [36.8, 20.2]]},
	"elf_walker_b": {"route": [[-39.5, -14.4], [-17.7, -38.1], [14.4, -39.5], [30.6, -28.8], [32.0, -19.0], [38.1, -17.7], [39.5, 14.4], [17.7, 38.1], [-14.4, 39.5], [-38.1, 17.7]]},
	"post_refugee_a": {"alarm": [-5.0, 3.9]},
	"post_refugee_kid": {"alarm": [-1.2, 1.0]},
	"vil_baker": {"barks": ["Pão quentinho!", "Saiu do forno agora!", "Leva um pra viagem!"]},
	"vil_porter": {"carry": "carry_sack", "barks": ["Saco de farinha passando!", "Ai, minhas costas...", "Mais um pra banca da Rosa!"]},
}
## Cidadãos da Cidade Élfica (neutros: não atacam nem são alvo): [nome, cor da roupa, falas, casa [x,z], passeio m | rota, modelo].
const ELF_CITIZENS := {
	"elf_vendor_a": ["Mercadora Lírien", Color(0.85, 0.6, 0.4), ["Mel de flor-da-lua, fresquinho. Humano paga o dobro.", "O cerco espanta os compradores. Os soldados não."], [35.2, 29.6], 3.0, "mob_elf_citizen_f"],
	"elf_vendor_b": ["Tecelão Faelar", Color(0.55, 0.65, 0.9), ["Seda de aranha tingida com seiva. Brilha no escuro.", "O rei nos mandou tecer capas para o exército. Só capas."], [29.6, 37.8], 3.0, "mob_elf_citizen"],
	"elf_vendor_c": ["Herbanária Nilya", Color(0.5, 0.8, 0.5), ["Folha de prata para febre, raiz-de-sombra para coragem.", "Você não devia estar aqui. Mas compra alguma coisa?"], [37.4, 36.1], 3.0, "mob_elf_citizen_f"],
	"elf_kid_a": ["Pequeno Thaeo", Color(0.95, 0.75, 0.4), ["Um humano! De verdade! Posso tocar na armadura?", "Meu pai é arqueiro no muro. Ele acerta uma folha a cem passos."], [-25.9, 33.1], 7.0, "mob_elf_citizen"],
	"elf_kid_b": ["Pequena Ilsa", Color(0.9, 0.55, 0.75), ["Os grifos do Capitão Aerion comem peixe do lago. Eu dou pra eles!", "Shhh, a guarda tá passando."], [-29.6, 37.8], 7.0, "mob_elf_citizen_f"],
	"elf_gardener": ["Jardineira Saelis", Color(0.6, 0.85, 0.55), ["Cada flor deste jardim foi plantada no dia em que um elfo nasceu.", "O rei mandou cortar as árvores de fora para os fortes. Chorei a semana inteira."], [-43.3, 33.9], 5.0, "mob_elf_citizen_f"],
	"elf_scribe": ["Escriba Orelien", Color(0.75, 0.7, 0.95), ["Registro cada investida contra os humanos. O livro está ficando grosso.", "A Árvore-Mãe tem três mil anéis. Eu contei duzentos."], [-24.4, -8.9], 4.0, "mob_elf_citizen"],
	"elf_priestess": ["Sacerdotisa Myrel", Color(0.92, 0.92, 0.98), ["A seiva escolheu o rei. Ou o rei escolheu a seiva? Já não sei.", "Reze baixo perto da porta do tronco: os guardiões não gostam de barulho."], [20.8, 12.0], 4.0, "mob_elf_citizen_f"],
	"elf_smith": ["Ferreira Thalindra", Color(0.75, 0.5, 0.35), ["Aço élfico se forja frio, com paciência e canção.", "Tudo que eu faço vai para o quartel. Tudo."], [40.5, -29.4], 4.0, "mob_elf_citizen_f"],
	"elf_recruit": ["Recruta Caelan", Color(0.5, 0.7, 0.55), ["Amanhã é meu primeiro turno no muro. Não conta pro sargento que eu tremo.", "Os capitães moram nos fortes lá fora. A Sylvara corre mais que os linces dela."], [43.2, -15.7], 4.0, "mob_elf_citizen"],
	"elf_elder": ["Ancião Vaeril", Color(0.85, 0.85, 0.8), ["No meu tempo, humanos e elfos dividiam a Floresta.", "Aelthar era um bom menino antes da seiva."], [-28.2, 10.3], 3.0, "mob_elf_citizen"],
	"elf_courier": ["Mensageira Aryn", Color(0.55, 0.75, 0.85), ["Recados para os fortes, todo dia, ida e volta.", "Não me atrase, humano."], [40.6, 10.9], [[40.6, 10.9], [21.0, 36.4], [-10.9, 40.6], [-36.4, 21.0], [-40.6, -10.9], [-21.0, -36.4], [10.9, -40.6], [36.4, -21.0]], "mob_elf_citizen_f"],
	"elf_walker_a": ["Bardo Elrion", Color(0.7, 0.55, 0.85), ["♪ A Árvore canta, o rei escuta, os humanos tremem... ♪", "Você daria um bom vilão para a minha canção."], [27.0, 0.0], [[27.0, 0.0], [19.1, 19.1], [0.0, 27.0], [-19.1, 19.1], [-27.0, 0.0], [-19.1, -19.1], [-0.0, -27.0], [19.1, -19.1]], "mob_elf_citizen"],
	"elf_walker_b": ["Patrulheira Lúthia", Color(0.4, 0.6, 0.45), ["Folga hoje. Mesmo assim, não tiro o arco das costas.", "Os sargentos fazem a ronda no anel de fora. Eu só passeio."], [-39.5, -14.4], [[-39.5, -14.4], [-17.7, -38.1], [14.4, -39.5], [38.1, -17.7], [39.5, 14.4], [17.7, 38.1], [-14.4, 39.5], [-38.1, 17.7]], "mob_elf_citizen_f"],
	"elf_baker": ["Padeiro Haldir", Color(0.95, 0.85, 0.6), ["Pão de nozes e mel. Lembas é coisa de outro povo.", "Leva um? É de graça para quem não está brigando."], [13.7, 37.6], 3.0, "mob_elf_citizen"],
	"elf_carpenter": ["Entalhadora Vanya", Color(0.65, 0.5, 0.35), ["As casas crescem das árvores; eu só convenço os galhos.", "Aquela casa ali levou três verões para ficar pronta."], [-38.1, -22.0], 5.0, "mob_elf_citizen_f"],
}
## Moradores do Posto dos Caçadores (refugiados da Floresta sob cerco), mesmo formato de VILLAGERS.
const POST_VILLAGERS := {
	"post_refugee_a": ["Refugiada Dalva", Color(0.7, 0.55, 0.5), ["Morávamos perto da Árvore-Mãe. Os elfos deram um dia para sairmos. Saímos em meio.", "Meu marido ficou para soltar as cabras. Ainda espero ele no portão norte."], [-14.0, 8.0], 4.0],
	"post_refugee_kid": ["Tito", Color(0.95, 0.7, 0.4), ["Eu vi um grifo de perto! Ele era maior que a casa!", "A Caçadora Lis prometeu me ensinar a atirar quando os elfos forem embora."], [-2.0, 10.0], 7.0],
	"post_trapper": ["Armadilheiro Joca", Color(0.55, 0.45, 0.3), ["Armadilha de urso não segura lince élfico. Já tentei. Perdi a armadilha.", "Os bandidos da paliçada pagam bem por pele. Eu não vendo pra bandido. Quase nunca."], [4.0, -4.0], 5.0],
	"post_wounded": ["Batedor Sílvio", Color(0.6, 0.6, 0.7), ["Flecha élfica no ombro. O Boticário diz que eu tive sorte: era das que só prendem.", "Se for ao Ninho, leve fogo. A Rainha odeia fogo. E leve gente."], [-12.0, -2.0], 2.0],
	"post_bard": ["Menestrel Aurélio", Color(0.75, 0.5, 0.75), ["♪ Ó Posto de madeira, que a trompa não derrube... ♪", "Estou compondo a balada do cerco. Falta um herói. E um final feliz."], [-4.0, -8.0], 5.0],
	"post_cook": ["Cozinheira Bia", Color(0.9, 0.75, 0.55), ["Ensopado de cogumelo da floresta! Os escuros não, esses dão sonho estranho.", "Quem segura o portão come primeiro. Regra da casa."], [2.0, 4.0], 3.0],
}

## Posto dos Caçadores (hub da Floresta): serviços e sentinelas. id -> [nome, papel, cor, falas, extras].
## Extras: `fighter` = monstro de onde vêm atributos/alcance (NPC que luta, GuardBrain), `gear` = peças do kit, `route` = ronda.
const FOREST_NPCS := {
	"forest_commander": ["Comandante Hela", "quest", Color(0.75, 0.55, 0.4), ["Os elfos descem pela garganta norte toda semana. Agora, todo dia.", "Segure o portão norte e eu te dou trabalho de verdade."], {}],
	"forest_smith": ["Gunnar, o Armeiro", "smith", Color(0.7, 0.45, 0.3), ["Aço élfico... leve feito pena e duro feito pedra. Com ele eu levo uma peça da Glória mais longe que qualquer minério.", "Do +6 em diante só a seiva da Árvore-Mãe segura o encanto."], {}],
	"forest_merchant": ["Mercadora Ilsa", "merchant", Color(0.85, 0.7, 0.45), ["Flechas, poções e ataduras. Com elfos na porta, o estoque vai rápido."], {"shop": "merchant"}],
	"forest_alchemist": ["Boticário Fen", "alchemy", Color(0.5, 0.75, 0.6), ["Seiva élfica fecha ferida em minutos. Pena que custa uma batalha pra conseguir."], {}],
	"guard_w_0_0": ["Soldado Bram", "guard", Color(0.55, 0.55, 0.65), ["Portão norte. Se ouvir a trompa élfica, corra pra cá."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron", "helm_iron"]}],
	"guard_w_0_1": ["Soldada Kira", "guard", Color(0.55, 0.55, 0.65), ["Eles são rápidos. Não deixe os arqueiros ficarem atrás de você."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron", "helm_iron"]}],
	"guard_w_1_0": ["Soldado Otto", "guard", Color(0.55, 0.55, 0.65), ["Portão oeste: a estrada de Aldara. Tranquilo, por enquanto."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"]}],
	"guard_w_2_0": ["Soldado Ivo", "guard", Color(0.55, 0.55, 0.65), ["Portão leste. A ponte é nossa; os bandidos que tentem."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"],
		"route": [[15.0, 0.0], [3.0, 0.0]]}],
	"guard_w_3_0": ["Soldada Meri", "guard", Color(0.55, 0.55, 0.65), ["Portão sul. Do pântano só vem mosquito e aranha."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"],
		"route": [[-5.0, 20.0], [-5.0, 8.0]]}],
	"guard_w_0_2": ["Soldado Davi", "guard", Color(0.55, 0.55, 0.65), ["Quatro no portão norte agora. A Comandante não quer surpresa."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron", "helm_iron"]}],
	"guard_w_0_3": ["Soldada Yara", "guard", Color(0.55, 0.55, 0.65), ["Mago élfico? Derrube ele e os espíritos somem junto."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron", "helm_iron"]}],
	"guard_w_1_1": ["Soldado Caio", "guard", Color(0.55, 0.55, 0.65), ["Se o norte cair, eles entram por aqui. Fico de olho."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"]}],
	"guard_w_2_1": ["Soldada Tânia", "guard", Color(0.55, 0.55, 0.65), ["Batedor ferido puxa o arco. Não pense que ele desistiu."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"]}],
	"guard_w_3_1": ["Soldado Juno", "guard", Color(0.55, 0.55, 0.65), ["O pântano é quieto. Quieto demais."], {"fighter": "guard_warrior", "gear": ["sword_iron", "shield_iron"]}],
	"guard_a_0": ["Caçadora Lis", "guard", Color(0.45, 0.6, 0.4), ["Da torre eu vejo a Árvore-Mãe. E os elfos que saem de baixo dela."], {"fighter": "guard_archer", "gear": ["bow_ent"]}],
	"guard_a_1": ["Caçador Rui", "guard", Color(0.45, 0.6, 0.4), ["Flecha élfica prende o pé no chão. Pule pro lado antes que ela chegue."], {"fighter": "guard_archer", "gear": ["bow_ent"]}],
	"guard_a_2": ["Caçadora Nea", "guard", Color(0.45, 0.6, 0.4), ["Os linces vêm na frente. Derrube eles e o resto perde o faro."], {"fighter": "guard_archer", "gear": ["bow_hunter"]}],
	"guard_a_3": ["Caçador Teodoro", "guard", Color(0.45, 0.6, 0.4), ["Grifo? Mire nas asas. Ou corra. Eu corro."], {"fighter": "guard_archer", "gear": ["bow_hunter"]}],
	"guard_a_4": ["Caçadora Mira", "guard", Color(0.45, 0.6, 0.4), ["O lince salta longe. Quando ele agachar, saia do lugar."], {"fighter": "guard_archer", "gear": ["bow_ent"]}],
	"guard_a_5": ["Caçador Breno", "guard", Color(0.45, 0.6, 0.4), ["Eles miram em quem cura. Protejam o Fen!"], {"fighter": "guard_archer", "gear": ["bow_ent"]}],
	"guard_a_6": ["Caçadora Sol", "guard", Color(0.45, 0.6, 0.4), ["Do muro leste eu cubro a ponte e o portão norte."], {"fighter": "guard_archer", "gear": ["bow_hunter"]}],
	"guard_a_7": ["Caçador Abel", "guard", Color(0.45, 0.6, 0.4), ["Três levas por dia. Minha aljava não aguenta."], {"fighter": "guard_archer", "gear": ["bow_hunter"]}],
}
## Levas aliadas que marcham, por mapa e id do assalto no JSON (WorldState.update_assaults):
##   fighters {guard_id: n}, every (s entre levas), max (vivos ao mesmo tempo), first, say, if/unless (quests).
## Surtida da catedral: quando uma leva chega à muralha, estes saem pela porta até o portão atacado (recarga em Balance).
const SORTIES := {
	"field_ruins": {"from": Vector3(-16.0, 0.0, 0.0), "cooldown": 270.0,     # bastiao-cerco-vivo R10: ~1 surtida a cada 2ª leva em p3/p4
		"fighters": {"guard_knight": 6, "guard_spearman": 6, "guard_paladin": 2, "guard_crossbow": 3, "guard_priest": 3},
		"say": "Os portões da catedral se abrem: vinte soldados da Aurora saem em socorro do portão!"},
}

const ASSAULTS := {
	# reforços: cada fortaleza retomada manda soldados ao Bastião de tempos em tempos (descem a estrada do front até a praça)
	"field_ruins": {
		"reforco_ghoul": {"fighters": {"guard_knight": 1, "guard_spearman": 1, "guard_priest": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 20.0,
			"if": "dw_ghoul_boss", "say": "Reforços do Covil chegam pela garganta oeste!"},
		"reforco_bones": {"fighters": {"guard_knight": 1, "guard_spearman": 1, "guard_crossbow": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 40.0,
			"if": "dw_bones_boss", "say": "Reforços da Fortaleza dos Ossos chegam pela garganta norte!"},
		"reforco_frost": {"fighters": {"guard_knight": 1, "guard_paladin": 1, "guard_crossbow": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 60.0,
			"if": "dw_frost_boss", "say": "Reforços da Torre chegam pela garganta sul!"},
	},
	"fort_bones": {"aurora": {"fighters": {"guard_knight": 1, "guard_spearman": 2, "guard_priest": 1}, "every": Balance.ASSAULT_FORT_EVERY, "max": Balance.ASSAULT_FORT_MAX, "first": 6.0,
		"power": Balance.ASSAULT_FORT_POWER,
		"if": "dw_ghoul_boss", "unless": "dw_bones_boss", "say": "Trompas da Aurora na estrada: os soldados do Covil sobem contra a Fortaleza dos Ossos!"}},
	"fort_frost": {"aurora": {"fighters": {"guard_knight": 1, "guard_paladin": 1, "guard_crossbow": 1, "guard_priest": 1}, "every": Balance.ASSAULT_FORT_EVERY, "max": Balance.ASSAULT_FORT_MAX, "first": 6.0,
		"power": Balance.ASSAULT_FORT_POWER,
		"if": "dw_bones_boss", "unless": "dw_frost_boss", "say": "A Aurora marcha sobre a Torre do Mago!"}},
	"lich_citadel": {"aurora": {"fighters": {"guard_knight": 3, "guard_paladin": 2, "guard_spearman": 2, "guard_priest": 2}, "every": 40.0, "max": 14, "first": 4.0,
		"if": "dw_frost_boss", "unless": "dw_lich", "say": "A Ofensiva da Aurora sobe a rampa da Cidadela!"}},
	# Estepes de Cinza: cada acampamento retomado manda reforço ao Posto da Caravana pela estrada do lado dele
	"field_steppe": {
		"reforco_trolls": {"fighters": {"guard_knight": 1, "guard_spearman": 1, "guard_priest": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 20.0,
			"power": Balance.STEPPE_GUARD_POWER, "if": Q_FORT_TROLLS, "say": "Reforços da Toca chegam pela ponte do oeste!"},
		"reforco_war": {"fighters": {"guard_knight": 1, "guard_paladin": 1, "guard_crossbow": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 40.0,
			"power": Balance.STEPPE_GUARD_POWER, "if": Q_FORT_WAR, "say": "Reforços do Arraial descem a estrada do nordeste!"},
		"reforco_fire": {"fighters": {"guard_knight": 1, "guard_spearman": 1, "guard_crossbow": 1}, "every": 120.0, "max": Balance.REINFORCE_MAX, "first": 60.0,
			"power": Balance.STEPPE_GUARD_POWER, "if": Q_FORT_FIRE, "say": "Reforços da Paliçada chegam pela estrada do sudeste!"},
	},
	# Monte Kharzun K2-K3: a Ofensiva da Aurora sobe a avenida do acampamento até o portão da cidadela (apoio, não limpeza)
	"field_kharzun": {
		"ariete": {"fighters": {"guard_knight": 2, "guard_spearman": 1, "guard_priest": 1}, "every": Balance.ASSAULT_FORT_EVERY, "max": Balance.ASSAULT_FORT_MAX, "first": 8.0,
			"power": Balance.ASSAULT_FORT_POWER, "if": Q_KH_GATE, "unless": Q_KH_WARLORD, "say": "Trompas da Aurora: a Ofensiva sobe a avenida rumo ao portão da Cidadela!"},
	},
	# Cidadela de Kharzun K2-K3: a mesma Ofensiva entra pela garganta, atravessa a barbacã e briga no pátio de armas (apoio)
	"kharzun_citadel": {
		"aurora": {"fighters": {"guard_knight": 2, "guard_paladin": 1, "guard_priest": 1}, "every": Balance.ASSAULT_FORT_EVERY, "max": Balance.ASSAULT_FORT_MAX, "first": 6.0,
			"power": Balance.ASSAULT_FORT_POWER, "if": Q_KH_GATE, "unless": Q_KH_WARLORD, "say": "A Ofensiva da Aurora rompe a barbacã: ao pátio de armas!"},
	},
}

# ---------------------------------------------------------------------------
## Ato II (Costa Partida / Porto Esperança / Grutas Goblin). Monstros com id do contrato que ainda não existem no catálogo
## nascem como o substituto daqui (nível 25-30 parecido). INTEGRAÇÃO: quando o pacote de monstros entrar, esvazie STAND_INS.
## Fase 2 (Estepes de Cinza, 35-40): trolls, arqueiros, guerreiro orc e os três chefes já existem (sem substituto).
## Ato IV (WP6/WP8): os chefes das masmorras, do Ninho e da raide ainda não existem; nascem como um chefe do Ato III de força
## parecida até o WP8 entrar. INTEGRAÇÃO (WP8): tire cada linha quando o chefe de verdade existir no monsters_catalog.
const STAND_INS := {}     # Ato IV: os chefes de verdade chegaram (WP8, MonstersCatalog.ACT4_BOSSES)
## Quests que abrem portões e ainda não existem neste ramo (pacote de missões, WP9). INTEGRAÇÃO: esvazie quando chegarem.
const PENDING_GATE_QUESTS := []   # Ato III: as missões da Fenda/raide chegaram (WP10b)
## Ato IV: missões citadas por portão/cerco do WP5 que chegam no pacote de missões (WP10; o check pede que saiam daqui quando existirem).
const PENDING_GATE_QUESTS_ACT4 := []   # Ato IV: as missões chegaram (WP10)
## NPCs de cabana cujas quests vêm do pacote de missões (ainda fora deste ramo). INTEGRAÇÃO: esvazie quando as quests chegarem.
const PENDING_GIVERS := []   # Kharzun: as cadeias do Xamã Exilado e dos Libertos chegaram (WP9)
## Ato III parte 1 (WP5): cabanas que ainda não dão missão; as cadeias paralelas chegam no WP10 (GDD ato3-excesso-45-50 §5).
const PENDING_GIVERS_ACT3 := []
## Ato IV (WP5): cabanas e acampamentos esperam as cadeias do WP10 (GDD ato4 §5, paralelas Q4-15..Q4-29).
const PENDING_GIVERS_ACT4 := []   # WP10: as cabanas do Ato IV já dão missão (QuestsCatalog.ACT4_CHAINS)

## Id de monstro que existe no jogo: o do contrato ou, enquanto ele não chega, o substituto.
static func mob(id: String) -> String:
	if GameData.monsters.has(id) or not STAND_INS.has(id):
		return id
	return STAND_INS[id]

## Levas de investida com os ids trocados por `mob` (waves, scale_extra, reclaim_extra, leader).
static func _mob_raid(d: Dictionary) -> Dictionary:
	for w in d.get("waves", []):
		var mobs := {}
		for k in w["mobs"]:
			mobs[mob(k)] = int(mobs.get(mob(k), 0)) + int(w["mobs"][k])
		w["mobs"] = mobs
	if d.has("leader"):
		d["leader"] = mob(d["leader"])
	return d

## Missões que mudam o cenário da Costa/Porto (estágios C1-C4 do GDD do Ato II).
const Q_PALISADE := "hx_palisade"
const Q_LIGHTHOUSE := "hx_lighthouse"
const Q_RIDERS := "hx_riders_camp"
const Q_GOBLIN_BOSS := "hx_goblin_boss"

## Porto Esperança: serviços (posição do JSON). id -> [nome, papel, cor, falas, extras {if, shop}].
const PORT_NPCS := {
	"port_governor": ["Governadora Alba Ventura", "quest", Color(0.55, 0.62, 0.85), ["Porto Esperança tem três semanas, uma paliçada pela metade e uma Horda inteira do outro lado do morro.", "Feche a paliçada primeiro. Depois a gente pensa em sonhar."], {}],
	"port_smith": ["Ferreiro Caetano", "smith", Color(0.72, 0.5, 0.36), ["Aço de Kharzun é escuro e teimoso. Eu sou mais.", "Anéis, amuletos e aprimoramento. O que vier da Horda eu derreto."], {}],
	"port_alchemist": ["Alquimista Odila", "alchemy", Color(0.5, 0.78, 0.62), ["Alga da maré e erva azul dão uma poção que segura mordida de lobo.", "Cuidado com a rede dos saqueadores: corte com a lâmina, não com a mão."], {}],
	"port_merchant": ["Mercador Jonas", "merchant", Color(0.86, 0.74, 0.48), ["Poções e ataduras chegaram no último navio. O resto é promessa."], {"shop": "merchant"}],
	"port_storage": ["Guarda-volumes Nair", "storage", Color(0.45, 0.6, 0.75), ["O baú da colônia é o mesmo depósito de Aldara. Cruzou o mar com a gente."], {}],
	"port_import_merchant": ["Dona Celina, a Importadora", "merchant", Color(0.92, 0.7, 0.5), ["Com o farol aceso, o segundo navio achou a baía. E trouxe minhas caixas!", "Elixires do continente, a preço de continente."], {"shop": "merchant", "if": Q_LIGHTHOUSE}],
	"port_sailor": ["Marinheira Dora", "villager", Color(0.4, 0.55, 0.78), ["O navio volta ao Bastião sempre que alguém pisa no cais. O Capitão não gosta de esperar.", "Daqui até o Bastião é um dia de vento bom."], {}],
}
## Mestres de ascensão (QuestsCatalog.ASC_MASTERS) e o memorial do Estrela (O Diário do Capitão), na praça do porto.
## id -> [nome, papel, cor, falas, x, z, facing, extras {if, model}].
const PORT_EXTRA_NPCS := {
	"master_paladin": ["Sir Aldwin", "quest", Color(0.95, 0.85, 0.5), ["Cavaleiro da Aurora. Vim com a frota e trouxe a sela; o cavalo ficou com a Horda.", "Aos 35, venha falar comigo. Um paladino montado vale por dez a pé."], 12.7, -4.7, -45.0, {}],
	"master_elementalist": ["Arquimaga Ysolde", "quest", Color(0.4, 0.6, 0.95), ["O mar de Kharzun tem magia na água. Os elementais sentem.", "Aos 35, traga o seu elemental. Ele pode crescer muito mais."], 15.6, 17.0, -120.0, {}],
	"master_berserker": ["Gorm Duas-Lâminas", "quest", Color(0.8, 0.35, 0.25), ["Mercenário. Pago por cabeça, mas aqui a cabeça é verde.", "Aos 35 eu te ensino a erguer dois machados de duas mãos. Se aguentar."], -12.7, -4.7, 45.0, {}],
	"master_bishop": ["Madre Celene", "quest", Color(0.95, 0.95, 0.88), ["Capelã da frota. A Luz atravessou o mar com a gente; o Coro ficou do outro lado.", "Aos 35, me ajude a reacender o Santuário Afogado e o Coro canta aqui também."], 9.0, 23.6, -150.0, {}],
	"master_druid": ["Ancião Bhoran", "quest", Color(0.45, 0.7, 0.35), ["Naufraguei aqui antes de vocês. O mangue me deu comida e conselho.", "Aos 35, tenho uma semente para você. Ela não pega em terra salgada sem ajuda."], -9.0, 23.6, 150.0, {}],
	"master_ranger": ["Kaya Olho-de-Falcão", "quest", Color(0.55, 0.7, 0.45), ["Batedora da colônia. Vi pegadas de tigre do tamanho da minha mão aberta.", "Aos 35, venha caçar comigo. Arco, mosquete ou lança, o rastro é o mesmo."], 18.2, -2.5, -60.0, {}],
	"master_assassin": ["Ninguém", "quest", Color(0.3, 0.28, 0.38), ["Você não me viu. Eu vi você.", "Aos 35, procure ninguém. Sou eu."], -15.6, 17.0, 120.0, {}],
	"master_necromancer": ["O Último Escriba de Azhar", "quest", Color(0.55, 0.8, 0.65), ["Eu escrevia os decretos do Lich. Agora escrevo o meu arrependimento.", "Aos 35, um necromante pode aprender o que Azhar sabia, e usar melhor."], -15.6, -1.0, 60.0, {}],
	"port_memorial": ["Memorial do Estrela", "board", Color(0.8, 0.82, 0.85), ["'Ao Estrela e ao Capitão Odran, que chegaram primeiro.'", "Embaixo, a última linha do diário: 'Eles fogem do leste.'"], -10.4, 14.0, 120.0, {"if": "hx_dc_diary", "model": "prop_statue"}],
}
## Colonos que passeiam no porto (formato de VILLAGERS; no lugar do passeio, um dicionário `{stay, facing, perch, reach}` = fica no posto).
const PORT_VILLAGERS := {
	"port_vil_builder": ["Carpinteiro Bruno", Color(0.6, 0.45, 0.3), ["Cada estaca dessa paliçada passou pela minha mão. Faltam trezentas.", "Se os ginetes derrubarem de novo, eu levanto de novo."], [-12.0, 2.0], 5.0],
	"port_vil_fisher": ["Pescadora Iara", Color(0.4, 0.6, 0.75), ["Peixe aqui é grande e bravo. Igual a tudo em Kharzun.", "As nagas roubam a rede. Eu roubo de volta."], [-7.8, 71.0],
		{"stay": true, "facing": 90.0, "perch": PIER_DECK, "reach": PIER_REACH}],     # vara do cais oeste, a 1ª da margem (dá quest: fala da margem)
	"port_vil_kid": ["Chico", Color(0.95, 0.75, 0.35), ["Eu vi um goblin! Ele era menor que eu!", "Minha mãe disse que lobo com goblin em cima é pior que lobo sozinho."], [3.0, 14.0], 6.0],
	"port_vil_nurse": ["Enfermeira Rute", Color(0.92, 0.88, 0.8), ["Mordida de lobo, flecha goblin, insolação. O porto inteiro passa por mim.", "Se for à praia, volte antes da maré."], [10.0, 2.0], 3.0],
	"port_vil_porter": ["Estivador Gil", Color(0.6, 0.45, 0.35), ["Caixa do navio pro mercado, do mercado pro muro, do muro pro navio...", "O segundo navio? Só quando acenderem o farol."], [0.0, 30.0], [[0.0, 30.0], [-2.0, 50.0], [0.0, 30.0], [8.0, 14.0]]],
	"port_vil_monk": ["Irmão Celso", Color(0.85, 0.8, 0.7), ["Trouxemos a Luz pelo mar. Ela não enjoa.", "Rezo pelos que ficaram no Gaivota."], [-8.0, 2.0], 3.0],
}
## Costa Partida: guia na encruzilhada, colonos da fazenda (C3) e a aldeia goblin mista (C4).
## id -> [nome, papel, cor, falas, x, z, passeio m, if] (posição do JSON quando houver marcador com o id).
const COAST_NPCS := {
	"coast_scout": ["Batedora Nádia", "guard", Color(0.5, 0.65, 0.5), ["Praia e nagas ao sul, goblins no mangue a oeste, ginetes no nordeste, orcs nas falésias ao norte.", "O farol no promontório se vê de qualquer canto. Perdeu o rumo, procure ele.", "As Grutas Goblin ficam ao norte da aldeia de palafitas. Leve grupo: o Agitador-Mor bate o tambor e o bando fica bravo."], 0.0, 0.0, 0.0, ""],
	"coast_farmer_a": ["Colona Fátima", "villager", Color(0.75, 0.6, 0.4), ["Onde os lobos dormiam agora tem nabo. Melhor troca não há.", "Os ginetes que sobraram passam de longe."], 64.0, -48.0, 4.0, Q_RIDERS],
	"coast_farmer_b": ["Colono Abel", "villager", Color(0.6, 0.5, 0.35), ["Terra boa, essa. Os ginetes adubaram bem.", "A Governadora prometeu sementes no próximo navio."], 80.0, -50.0, 4.0, Q_RIDERS],
	"goblin_nikki": ["Nikki, a Goblin Comerciante", "merchant", Color(0.55, 0.75, 0.4), ["Agitador caiu, Nikki vende! Tudo honesto. Quase tudo.", "Humano paga em ouro, goblin paga em coisa brilhante. Nikki aceita os dois."], -87.0, 22.0, 0.0, Q_GOBLIN_BOSS],
	"goblin_villager_a": ["Gobo, o Pescador", "villager", Color(0.5, 0.7, 0.4), ["Sem tambor, sem guerra. Gobo pesca agora.", "Humano grande. Gobo gosta de humano grande que não pisa em Gobo."], -90.0, 27.0, 2.0, Q_GOBLIN_BOSS],
	"goblin_villager_b": ["Ziza", "villager", Color(0.6, 0.7, 0.45), ["O Agitador gritava a noite toda. Agora dá pra dormir.", "Os orcs vão voltar. Os orcs sempre voltam."], -96.0, 22.0, 2.0, Q_GOBLIN_BOSS],
	# fins das paralelas da Costa (quests_catalog.act2): o lugar ganha gente nova
	"coast_survivor_lia": ["Lia, a Cozinheira", "villager", Color(0.85, 0.6, 0.45), ["Três semanas comendo peixe cru no recife. Hoje tem ensopado, e quem reclamar lava a panela.", "O Tomás chorou quando me viu. Não conte pra ninguém."], -71.0, 44.0, 2.0, "hx_nf_rescue"],
	"coast_pearl_diver": ["Naia, a Mergulhadora", "villager", Color(0.35, 0.65, 0.75), ["Sem a Mãe das Marés, o recife é só ostra e silêncio.", "Uma pérola por mergulho, se a maré deixar."], -4.0, 56.0, 3.0, "hx_pe_mother"],
	"goblin_drummer": ["Tum-Tum, o Tamborileiro", "villager", Color(0.5, 0.72, 0.38), ["Bum, bum! Tambor de feira! Ninguém briga, todo mundo compra!", "Antes Tum-Tum tocava para guerra. Agora toca para a Nikki."], -83.0, 22.0, 0.0, "hx_nk_drum"],
}
## Cerco Vivo do porto (design/gdd/act2-siege-life.md; rotas no JSON). Quem solta as levas é o SiegeSystem (SIEGE["city_port"]):
## uma por vez, revezando os lados; trecho aberto = a brecha dele (cerco_<id>), fechado = o portão (muralha); depois do
## Acampamento dos Ginetes só a patrulha rara. Cadência "Intenso": leva a cada 90 s ±20% (x Balance.SIEGE_EVERY_MULT da pressão).
## Leva: ginetes e lanceiros na frente, um Saqueador (rede e bote) de líder e um Arqueiro Orc atrás; a grande traz empaladores.
const PORT_WAVE := [{"mobs": {"wolf_rider": 3, "goblin_lancer": 2, "orc_archer": 1, "wolf_raider": 1}}, {"mobs": {"goblin_impaler": 2}, "every_nth": 3}]
const PORT_RAIDS := {
	"cerco_ne": {"every": 90.0, "jitter": 18.0, "lifetime": 200.0, "waves": PORT_WAVE,
		"say_start": "Uivos na garganta nordeste: os ginetes descem para o Vão da Garganta!",
		"say_arrived": "Os ginetes entraram pelo Vão da Garganta! Segurem a brecha!",
		"say_repelled": "Os ginetes foram rechaçados no Vão da Garganta. A colônia resiste!",
		"say_retreat": "Os ginetes que sobraram somem morro acima."},
	"cerco_e": {"every": 90.0, "jitter": 18.0, "lifetime": 200.0, "waves": PORT_WAVE,
		"say_start": "Poeira na trilha do farolete: os ginetes rodeiam para o trecho leste!",
		"say_arrived": "Os ginetes entraram pelo trecho leste da paliçada! Segurem a brecha!",
		"say_repelled": "O trecho leste segurou. A colônia resiste!",
		"say_retreat": "Os ginetes largam o trecho leste e somem no morro."},
	"cerco_n": {"every": 90.0, "jitter": 18.0, "lifetime": 200.0, "waves": PORT_WAVE,
		"say_start": "Uivos ao norte: os ginetes vêm para o vão ao lado do portão!",
		"say_arrived": "Os ginetes entraram pelo vão do portão norte! Segurem a brecha!",
		"say_repelled": "O vão do portão norte segurou. A colônia resiste!",
		"say_retreat": "Os ginetes recuam do portão norte."},
	"muralha": {"every": 90.0, "jitter": 18.0, "lifetime": 200.0,
		"waves": [{"mobs": {"wolf_rider": 3, "goblin_lancer": 3, "orc_archer": 1, "wolf_raider": 1}}, {"mobs": {"goblin_impaler": 2}, "every_nth": 3}],
		"say_start": "Tambores e uivos: os ginetes descem contra o portão norte!",
		"say_arrived": "Os ginetes batem no portão norte! A paliçada segura!",
		"say_repelled": "A investida quebrou no portão norte!",
		"say_retreat": "Os ginetes recuam da paliçada."},
	"patrulha": {"every": 300.0, "jitter": 60.0, "lifetime": 160.0,
		"waves": [{"mobs": {"wolf_rider": 3}}],
		"say_start": "Uma patrulha de ginetes ronda o portão norte.",
		"say_arrived": "A patrulha de ginetes chegou ao portão norte.",
		"say_repelled": "A patrulha de ginetes foi espantada.",
		"say_retreat": "A patrulha volta para o morro."},
	"assedio": {"kind": "harass"},
}
## Cerco por mapa (MapDef.siege, SiegeSystem). `segments` = trechos da paliçada (ids/quests = build_city_port.SEGMENTS; há check):
## fecha com a quest dele ou com `close_all`. `pressure` = 1ª linha que vale (3 Fúria, 2 Cerco, 1 Fustigar, 0 Paz).
const Q_STAKES := "hx_stakes"
const Q_DF_LOGS := "hx_df_logs"
const Q_DF_TOWER := "hx_df_tower"
## Cerco do Posto dos Caçadores (design/gdd/elf-siege-posto.md). Mesmo total da investida antiga (~25 elfos / 240 s), dividido:
## uma leva de 10-12 a cada ~120 s, revezando portão oeste (flanco das teias), portão norte e portão leste (flanco do bosque).
## Escalões (Balance.SIEGE_STAGGER): linces, espadas, arqueiros/magos e grifos saem uns depois dos outros.
const FOREST_FLANK_WAVE := [{"mobs": {"elf_lynx": 2, "elf_raider": 4, "elf_raider_archer": 3, "elf_raider_mage": 1}}, {"mobs": {"griffin_raider": 2, "elf_lynx": 1}, "every_nth": 3}]
const FOREST_GATE_WAVE := [{"mobs": {"elf_lynx": 2, "elf_raider": 5, "elf_raider_archer": 3, "elf_raider_mage": 2}}, {"mobs": {"griffin_raider": 2, "elf_lynx": 1}, "every_nth": 3}]
## reforço por passo de força (nível do jogador acima de Balance.RAID_SCALE_FROM): somado a cada leva
const FOREST_SCALE_EXTRA := {3: {"elf_raider": 2}, 5: {"elf_raider_archer": 1}}
const FOREST_RAIDS := {
	"muralha_norte": {"every": 120.0, "jitter": 20.0, "lifetime": 200.0, "waves": FOREST_GATE_WAVE, "scale_extra": FOREST_SCALE_EXTRA,
		"say_start": "Trompas élficas na garganta norte! A leva desce a estrada rumo ao portão norte do Posto!",
		"say_arrived": "Os elfos chegaram ao portão norte do Posto!",
		"say_repelled": "A investida quebrou no portão norte. O Posto resiste!",
		"say_retreat": "Os elfos sobreviventes recuam para a garganta.", "say_strong": "As trompas soam mais graves: a investida veio reforçada!"},
	"flanco_oeste": {"every": 120.0, "jitter": 20.0, "lifetime": 200.0, "waves": FOREST_FLANK_WAVE, "scale_extra": FOREST_SCALE_EXTRA,
		"say_start": "Trompas a noroeste: uma leva élfica rodeia pela trilha das teias rumo ao Portão Oeste!",
		"say_arrived": "Os elfos chegaram ao Portão Oeste! Segurem o portão das teias!",
		"say_repelled": "O Portão Oeste segurou. O Posto resiste!",
		"say_retreat": "Os elfos largam o Portão Oeste e somem na mata.", "say_strong": "As trompas soam mais graves: a investida veio reforçada!"},
	"flanco_leste": {"every": 120.0, "jitter": 20.0, "lifetime": 200.0, "waves": FOREST_FLANK_WAVE, "scale_extra": FOREST_SCALE_EXTRA,
		"say_start": "Linces farejam o bosque a nordeste: uma leva élfica desce rumo ao Portão Leste!",
		"say_arrived": "Os elfos chegaram ao Portão Leste, junto da ponte! Segurem o portão!",
		"say_repelled": "O Portão Leste segurou. O Posto resiste!",
		"say_retreat": "Os elfos largam o Portão Leste e voltam para o bosque.", "say_strong": "As trompas soam mais graves: a investida veio reforçada!"},
	"patrulha_norte": {"every": 150.0, "jitter": 30.0, "lifetime": 160.0, "waves": [{"mobs": {"elf_raider": 2, "elf_lynx": 2}}],
		"say_start": "Uma patrulha élfica desce a estrada da garganta.",
		"say_arrived": "A patrulha élfica chegou ao portão norte.",
		"say_repelled": "A patrulha élfica foi espantada.",
		"say_retreat": "A patrulha élfica volta para a garganta."},
	"assedio_crista": {"kind": "harass"},
}
## Rotas do cerco do Posto: `raids` de data/zones/field_forest.json (build_field_forest.RAIDS, uma por lado; `unless` da rota do
## flanco = condição do trecho, SiegeSystem.segment_cond; tudo cala com el6_king). O `raid` antigo (from = chegada élfica) saiu.
const Q_ELF_KING := "el6_king"
## Reserva do Posto (`responder`): corre para o portão atacado (SiegeSystem._responders).
const FOREST_SIEGE_RESPONDERS := ["guard_w_0_3", "guard_w_3_1"]
const SIEGE := {
	"field_forest": {"kind": "gates", "morale_buff": "posto_de_pe",
		"segments": [{"id": "oeste", "quest": "els_steel", "label": "Portão das Teias", "route": "flanco_oeste"},
			{"id": "leste", "quest": "els_lynx", "label": "Portão da Ponte", "route": "flanco_leste"}],
		"close_all": Q_ELF_KING, "rotation": ["oeste", "gate", "leste", "gate"],
		"gate_route": "muralha_norte", "low_route": "patrulha_norte", "harass_route": "assedio_crista", "harass_mob": "elf_raider_archer",
		"volley_skill": "mob_root_arrow",
		"pressure": [{"p": 0, "if": Q_ELF_KING}, {"p": 3, "if": "el5_wardens"}, {"p": 2, "if": "el1_alarm"}, {"p": 1}],
		"say_harass": "Arqueiros élficos na crista a nordeste do portão norte! Saiam dos círculos ou derrubem os arqueiros!",
		"say_horn": "Uma trompa élfica soa na estrada: os batedores chamaram a próxima leva!",
		"say_scorch": "Os elfos incendiaram as barracas do Posto! Repilam a próxima leva para apagar o fogo."},
	"city_port": {
		"segments": [{"id": "ne", "quest": Q_STAKES, "label": "Vão da Garganta", "route": "cerco_ne"},
			{"id": "e", "quest": Q_DF_LOGS, "label": "Trecho do Farolete", "route": "cerco_e"},
			{"id": "n", "quest": Q_DF_TOWER, "label": "Vão do Portão Norte", "route": "cerco_n"}],
		"close_all": Q_PALISADE, "gate_route": "muralha", "low_route": "patrulha", "harass_route": "assedio", "harass_mob": "orc_archer",
		"pressure": [{"p": 0, "if": "hx_warlord"}, {"p": 1, "if": Q_RIDERS}, {"p": 3, "if": "hx_banners"}, {"p": 2}],
		"say_harass": "Flechas de fogo da crista nordeste! Saiam dos círculos!",
		"say_horn": "Uma trompa soa na estrada: os batedores chamaram a próxima leva!",
		"say_scorch": "Os ginetes puseram fogo nas casas! Repilam a próxima leva para apagar as chamas."},
	# Bastião da Aurora (design/gdd/bastiao-cerco-vivo.md): os 3 fronts são trechos; forte retomado = lado calado (sem gate_route,
	# skip_closed = S2); pressão conta fortes (p4 = último front, p0 = os três). Tabelas por pressão em Balance.SIEGE_MAP.field_ruins (S1).
	"field_ruins": {"kind": "fronts",      # trechos = portões de pedra: sem obra/colisor de estágio, sem fumaça no horizonte
		"segments": [{"id": "ghoul", "quest": "dw_ghoul_boss", "label": "Portão do Pântano", "route": "cerco_ghoul"},
			{"id": "bones", "quest": "dw_bones_boss", "label": "Portão dos Ossos", "route": "cerco_bones"},
			{"id": "frost", "quest": "dw_frost_boss", "label": "Portão do Gelo", "route": "cerco_frost"}],
		"skip_closed": true, "low_route": "patrulha_oeste", "harass_route": "assedio_norte", "harass_mob": "skel_archer",
		"volley_skill": "mob_volley", "morale_buff": "muralha_de_pe",
		"pressure": [{"p": 0, "if": DAWN_FORT_QUESTS},
			{"p": 4, "if": ["dw_ghoul_boss", "dw_bones_boss"]}, {"p": 4, "if": ["dw_ghoul_boss", "dw_frost_boss"]}, {"p": 4, "if": ["dw_bones_boss", "dw_frost_boss"]},
			{"p": 3, "if": "dw_ghoul_boss"}, {"p": 3, "if": "dw_bones_boss"}, {"p": 3, "if": "dw_frost_boss"},
			{"p": 2, "if": "dw_gates"}, {"p": 1}],
		"say_harass": "Arqueiros de osso no outeiro a nordeste do Portão dos Ossos! Saiam dos círculos ou derrubem os arqueiros!",
		"say_horn": "Uma trompa soa na estrada de um front: os batedores chamaram a próxima leva!",
		"say_scorch": "Os mortos puseram fogo no pátio do portão! Repilam a próxima leva para apagar as chamas."},
	# Forte Semeadura (Ato IV, GDD ato4 §5 / §15 #2): cerco de UM trecho (a Trincheira de Fogo), pressão fixa em Fustigar (1):
	# só a `low_route` (= a rota do trecho) solta levas; hx4_wall fecha o trecho e cala o cerco (pressão 0). Sem assédio nem portão.
	"city_semeadura": {"kind": "trench", "morale_buff": "muralha_de_pe",       # trench = um trecho só, sem portão, assédio, batedores nem colisor de obra
		"segments": [{"id": "trincheira", "quest": Q4_WALL, "label": "Trincheira de Fogo", "route": "cerco_trincheira"}],
		"low_route": "cerco_trincheira", "pressure": [{"p": 0, "if": Q4_WALL}, {"p": 1}],
		"say_scorch": "A Ninhada pisoteou a Trincheira e apagou as tochas! Repilam a próxima leva para reacender a linha."},
	# Acampamento da Concórdia (Ato V, GDD ato5 §2.3 S0): cerco de UM trecho (a Linha de Estacas), pressão 1 até hx5_line. Sem
	# `close_all` (a peça pal_estacas_obra/pronta do JSON troca só com o trecho).
	"city_concordia": {"kind": "trench", "morale_buff": "muralha_de_pe",
		"segments": [{"id": "estacas", "quest": Q5_LINE, "label": "Linha de Estacas", "route": "cerco_estacas"}],
		"low_route": "cerco_estacas", "pressure": [{"p": 0, "if": Q5_LINE}, {"p": 1}],
		"say_scorch": "Os Votivos derrubaram estacas da Linha! Repilam a próxima fila para fincar de novo."},
}
## Fortes do Bastião: os três retomados = fim do cerco (pressão 0).
const DAWN_FORT_QUESTS := ["dw_ghoul_boss", "dw_bones_boss", "dw_frost_boss"]
## Reserva do Bastião (`responder`): os lanceiros do portão leste (o lado sem front) correm para o portão atacado.
const DAWN_SIEGE_RESPONDERS := ["dawn_g_east_spearman_0", "dawn_g_east_spearman_1"]

## Condição (`if`) de um posto de besteiros do muro novo: o trecho dele fechado, ou a paliçada inteira (torres do portão).
static func port_wall_cond(nid: String) -> String:
	for seg in SIEGE["city_port"]["segments"]:
		if nid.begins_with("port_w_%s_" % seg["id"]):
			return "%s|%s" % [seg["quest"], Q_PALISADE]
	return Q_PALISADE

## Peças do GLB trocadas por trecho: `pal_<id>_obra` (andaime e toras) até fechar, `pal_<id>_pronta` (estacas, tochas, torre) depois.
static func siege_conquest_vis(map_id: String) -> Array:
	var out: Array = []
	var cfg: Dictionary = SIEGE.get(map_id, {})
	for seg in cfg.get("segments", []):
		var cond := "%s|%s" % [seg["quest"], cfg["close_all"]]
		out.append_array([{"tag": "pal_%s_obra" % seg["id"], "unless": cond}, {"tag": "pal_%s_pronta" % seg["id"], "if": cond}])
	return out

## Cenário de guerra do porto (act2_dress.port_siege): enfermaria (fica), feridos e refugiados (somem com a vitória), formato de LIVING_NPCS.
const PORT_SIEGE_NPCS := {
	"port_wounded_a": ["Soldado Ferido", Color(0.7, 0.66, 0.6), ["Flecha goblin no ombro. A Salete diz que eu volto pro muro em uma semana.", "Segurei o vão até o braço não levantar mais."],
		["Ai...", "Água, por favor.", "Eles vêm de novo?"], [28.4, 13.2], 0.0, {"stay": true, "facing": 200.0}],
	"port_wounded_b": ["Carpinteiro Ferido", Color(0.66, 0.5, 0.36), ["O andaime caiu comigo em cima quando os lobos passaram.", "Diga ao Bruno que eu ainda sei segurar um martelo."],
		["Minha perna...", "Fecharam o vão?", "Uf."], [26.6, 12.8], 0.0, {"stay": true, "facing": 180.0, "unless": Q_PALISADE}],
	"port_wounded_c": ["Colona Queimada", Color(0.8, 0.62, 0.5), ["Minha casa era a do telhado verde. Agora é cinza.", "Tirei o Chico pela janela. O resto ficou."],
		["Ainda sinto a fumaça.", "Obrigada, Salete.", "Minha casa..."], [24.9, 12.4], 0.0, {"stay": true, "facing": 160.0, "unless": Q_PALISADE}],
	"port_refugee_a": ["Viúva do Gaivota", Color(0.6, 0.56, 0.62), ["O Gaivota afundou com tudo o que a gente tinha. Sobrou a roupa do corpo e esta panela.", "A Governadora prometeu casa quando o muro fechar."],
		["Tem sopa, se quiser.", "Menino, sai de perto do muro!", "Ainda bem que tem fogo."], [15.6, 47.6], 0.0, {"stay": true, "facing": 100.0, "unless": Q_RIDERS}],
	"port_refugee_b": ["Marujo do Gaivota", Color(0.42, 0.52, 0.66), ["Nadei até a praia com um barril debaixo do braço. O barril era de rum, ao menos.", "Quando os ginetes sumirem do morro eu volto pro mar."],
		["Frio de rachar.", "Ouviu a trompa?", "Barco bom, o Gaivota."], [18.6, 47.4], 0.0, {"stay": true, "facing": 260.0, "unless": Q_RIDERS}],
	"port_refugee_c": ["Velha Benta", Color(0.72, 0.66, 0.58), ["Já fugi de guerra duas vezes. Na terceira eu fico sentada.", "Lobo com goblin em cima. No meu tempo lobo andava sozinho."],
		["Hmpf.", "Passa esse cobertor.", "De novo essas trompas."], [17.2, 44.8], 0.0, {"stay": true, "facing": 0.0, "unless": Q_RIDERS}],
	"port_refugee_d": ["Menino do Gaivota", Color(0.9, 0.74, 0.44), ["Eu carrego as trouxas do cais pra tenda. Um dia eu carrego uma espada.", "Minha mãe diz que a gente vai morar dentro do muro."],
		["Deixa que eu levo!", "Pesado...", "Eu vi os lobos!"], [19.5, 48.6], [[19.5, 48.6], [10.0, 50.5], [3.5, 52.5], [10.0, 50.5]], {"carry": "carry_sack", "unless": Q_RIDERS}],
	# depois do Acampamento dos Ginetes: dois refugiados viram moradores
	"port_settler_a": ["Viúva do Gaivota", Color(0.6, 0.56, 0.62), ["Casa com telhado! Nunca achei que ia chorar por um telhado.", "Os ginetes sumiram do morro. Dá até pra ouvir o mar de novo."],
		["Bom dia!", "Varrendo, varrendo...", "Que sossego."], [-7.0, 26.0], 3.0, {"if": Q_RIDERS}],
	"port_settler_b": ["Marujo do Gaivota", Color(0.42, 0.52, 0.66), ["Fiquei em terra. A Dora diz que marujo em terra cria raiz e barriga.", "Ajudo no cais. O mar fica ali, me esperando."],
		["Ê, vida boa.", "Alguém viu o Leo?", "Hoje não tem trompa."], [9.0, -5.0], 3.0, {"if": Q_RIDERS}],
}
## Curandeira da enfermaria (serviço: poções e elixires): [nome, cor, falas, x, z, virada°].
const PORT_HEALER := ["Curandeira Salete", Color(0.92, 0.9, 0.84), ["Mordida de lobo eu costuro. Flecha de fogo eu só enfaixo e rezo.", "Leve poção. Quem volta inteiro do muro me poupa atadura."], 22.9, 13.7, 255.0]
const HEALER_SHOP := ["potion_hp_s", "potion_mp_s", "potion_hp_m", "potion_mp_m", "elixir_stone"]

## Peças do GLB que mudam com o estágio (MapBuilder.apply_conquest).
const PORT_CONQUEST_VIS := [{"tag": "casa_nova", "if": Q_PALISADE}, {"tag": "casa_queimada", "unless": Q_PALISADE}, {"tag": "refugiados", "unless": Q_RIDERS},
	{"tag": "farolete_luz", "if": Q_LIGHTHOUSE}, {"tag": "farolete_apagado", "unless": Q_LIGHTHOUSE}, {"tag": "navio2_", "if": Q_LIGHTHOUSE}]
const COAST_CONQUEST_VIS := [{"tag": "farol_luz", "if": Q_LIGHTHOUSE}, {"tag": "farol_apagado", "unless": Q_LIGHTHOUSE},
	{"tag": "passo_estepes_fechado", "unless": Q_GOBLIN_BOSS}, {"tag": "passo_estepes_aberto", "if": Q_GOBLIN_BOSS}]     # C4: passagem das Estepes

# ---------------------------------------------------------------------------
## Estepes de Cinza (Ato II, fase 2, 35-40): tools/blender/zones/build_field_steppe.py. Posto da Caravana no centro.
## id -> [nome, papel, cor, falas, extras {shop, if, unless}] (posição do JSON).
const STEPPE_NPCS := {
	"caravan_master": ["Mestre da Caravana Horácio", "quest", Color(0.82, 0.66, 0.38), ["Três acampamentos de guerra, três estradas, e a minha caravana parada no meio. Escolha um lado e comece.", "Trolls a oeste depois da ponte, a tropa de Ghar a nordeste, as flechas de fogo a sudeste. O Totem Partido marca o norte.", "Cada acampamento que cair vira posto nosso. Os que sobrarem vão bater com mais raiva, então não demore entre um e outro."], {}],
	"steppe_smith": ["Ferreiro Baltazar", "smith", Color(0.7, 0.5, 0.36), ["Forja em cima de roda. Onde a caravana para, eu acendo.", "Aprimoro e faço joias. Presa de troll dá um cabo que não racha."], {}],
	"steppe_alchemist": ["Alquimista Jandira", "alchemy", Color(0.5, 0.76, 0.62), ["Troll se fecha sozinho. Fogo e veneno deixam a ferida aberta: leve os dois.", "O talho do Carniceiro sangra como veneno: troll cortado assim também não fecha.", "Capim de cinza dá um chá horrível e uma poção ótima."], {}],
	"steppe_merchant": ["Mercadora Noêmia", "merchant", Color(0.86, 0.72, 0.46), ["Poção, atadura e corda. O que a Horda não levou está na minha carroça."], {"shop": "merchant"}],
	"steppe_storage": ["Guarda-volumes Tibério", "storage", Color(0.45, 0.6, 0.75), ["O baú da caravana é o mesmo de Aldara e do porto. Ele viaja melhor que a gente."], {}],
	"deserter_chief": ["Urzog, Chefe dos Desertores", "quest", Color(0.5, 0.62, 0.42), ["Largamos o estandarte de Ghar. Quem larga o estandarte não tem para onde voltar.", "A Horda não desce a montanha por gosto. Alguma coisa empurra ela do leste."], {"unless": Q_DESERTERS_TURN}],
	"deserter_merchant": ["Brakka, a Mercadora Orc", "merchant", Color(0.56, 0.7, 0.4), ["Ouro humano compra igual. Brakka não pergunta de quem era.", "Você ficou do lado de Urzog. Brakka faz preço de amigo."], {"shop": "merchant", "if": Q_DESERTERS_HELP}],
	"deserter_wolf_keeper": ["Gruk, o Tratador de Lobos", "villager", Color(0.5, 0.56, 0.44), ["Lobo de montaria não morde quem dá comida. Quase nunca.", "Urzog disse que humano amigo pode montar. Gruk ainda está pensando no preço."], {"if": Q_DESERTERS_HELP}],
	# fins das paralelas das Estepes (QuestsCatalog.STEPPE_CHAINS): o lugar ganha gente nova. `pos` = [x, z, giro] (não vem do JSON).
	"caravan_trader": ["Lívia, da Segunda Caravana", "merchant", Color(0.8, 0.58, 0.42), ["A primeira carga chegou inteira ao porto. A segunda caravana sou eu.", "Sal do porto, pano de Aldara e notícia fresca. A notícia é de graça."], {"shop": "merchant", "if": "hx_cv_goods", "pos": [13.0, -1.0, -90.0]}],
	"ivory_carver": ["Tobias, o Entalhador", "villager", Color(0.9, 0.86, 0.72), ["Marfim de mamute não lasca. Dá pente, dá cabo, dá peça de jogo.", "A Sabá acha a presa, eu acho o que tem dentro dela."], {"if": "hx_mi_bulls", "pos": [-58.8, 76.4, -160.0]}],
	"wind_shaman": ["Morga, a Velha do Vento", "villager", Color(0.46, 0.58, 0.44), ["Morga entalhou os riscos do alto quando era menina. A mão tremia. Ainda treme.", "A Horda não foge de vocês, humano. Vocês só estão no caminho.", "Não pergunte o nome. Quem deu nome, ele ouviu."], {"if": "hx_tv_east", "pos": [24.2, -60.2, -140.0]}],
	"wolf_runner": ["Zuri, a Corredora", "villager", Color(0.7, 0.5, 0.36), ["Vi o filhote passar pela fumaça dos batedores. Quero um igual.", "Do canil ao Totem, ida e volta: o Dinho ainda ganha. Por enquanto."], {"if": "hx_cl_scouts", "pos": [35.6, 76.4, -145.0]}],
}

## Peças do map_field_steppe.glb que trocam com o estágio: por acampamento (E1-E3) e o passo de Kharzun (E5 = os três).
static func steppe_conquest_vis() -> Array:
	var out: Array = []
	for side in ["trolls", "fire", "war"]:
		var q: String = "hx_fort_" + side
		out.append_array([{"tag": "estandarte_horda_" + side, "unless": q}, {"tag": "estandarte_aurora_" + side, "if": q},
			{"tag": "chao_front_" + side, "unless": q}, {"tag": "limpo_" + side, "if": q},
			{"tag": "torre_horda_%s_teto" % side, "unless": q}, {"tag": "torre_aurora_" + side, "if": q}])
	out.append_array([{"tag": "passo_fechado", "unless": Q_STEPPE_FORTS}, {"tag": "passo_aberto", "if": Q_STEPPE_FORTS}])
	return out

## Investidas sobre o Posto da Caravana (E0): uma por lado, calada pela quest do acampamento (rota no JSON). As que
## sobram crescem a cada acampamento retomado (Balance.RAID_RECLAIM_MULT) e ganham `reclaim_extra`.
const STEPPE_RAIDS := {
	"trolls": {"every": 220.0, "first": 80.0, "jitter": 44.0, "lifetime": 200.0,
		"waves": [{"mobs": {"troll_whelp": 4, "wolf_raider": 1}}, {"mobs": {"troll": 1}, "every_nth": 2}],
		"say_start": "O chão treme a oeste: os trolls cruzam a ponte rumo ao Posto da Caravana!",
		"say_arrived": "Os trolls chegaram ao vão oeste das carroças!",
		"say_repelled": "Os trolls foram derrubados no vão oeste. As carroças aguentaram!",
		"say_retreat": "Os trolls que sobraram voltam para a ponte.",
		"reclaim_extra": {1: {"troll": 1}, 2: {"troll": 2}},
		"say_reclaim": "A Toca ruge pelos acampamentos perdidos: os trolls vêm em maior número!",
		"say_last": "Só a Toca resiste e joga tudo contra o Posto da Caravana: sozinho você não segura a última frente. Chame aliados (forme um grupo) antes de defender o vão oeste!"},
	"war": {"every": 240.0, "first": 150.0, "jitter": 48.0, "lifetime": 200.0,
		"waves": [{"mobs": {"orc_warrior": 6, "goblin_agitator": 1, "wolf_raider": 1}}],
		"say_start": "Tambores no nordeste: a tropa de Ghar marcha contra o Posto da Caravana!",
		"say_arrived": "Os guerreiros de Ghar bateram no vão leste!",
		"say_repelled": "A tropa de Ghar quebrou no vão leste!",
		"say_retreat": "Os guerreiros recuam para o Arraial.",
		"reclaim_extra": {1: {"orc_warrior": 2}, 2: {"goblin_agitator": 1, "orc_warrior": 2}},
		"say_reclaim": "Ghar manda mais guerreiros pelos acampamentos perdidos!",
		"say_last": "Só Ghar resiste e joga a tropa inteira contra o Posto da Caravana: sozinho você não segura a última frente. Chame aliados (forme um grupo) antes de defender o vão leste!"},
	"fire": {"every": 260.0, "first": 220.0, "jitter": 52.0, "lifetime": 200.0,
		"waves": [{"mobs": {"orc_archer": 6, "orc_crossbow": 2}}, {"mobs": {"wolf_raider": 1}, "every_nth": 2}],
		"say_start": "Fumaça no sudeste: os arqueiros de fogo avançam sobre o Posto da Caravana!",
		"say_arrived": "Flechas de fogo caem no vão leste! Saiam dos círculos!",
		"say_repelled": "Os arqueiros foram postos para correr. As lonas ainda estão inteiras!",
		"say_retreat": "Os arqueiros recuam para a Paliçada.",
		"reclaim_extra": {1: {"orc_crossbow": 1}, 2: {"orc_crossbow": 2}},
		"say_reclaim": "A Paliçada responde aos acampamentos perdidos com mais arcos!",
		"say_last": "Só a Paliçada resiste e despeja todos os arcos sobre o Posto da Caravana: sozinho você não segura a última frente. Chame aliados (forme um grupo) antes de defendê-lo!"},
}
# ---------------------------------------------------------------------------
## Vida dos mapas do Ato II (estivadores, pescadores, caravana, pastores, cativos, guarnição depois da retomada).
## mapa -> id -> [nome, cor, falas, barks, casa [x, z], passeio m | rota [[x, z]...] | {"ring": [cx, cz, raio, pontos, fase°]}, extras].
## Extras: `carry` (carga no ombro `carry_crate|carry_sack|carry_log|carry_rock` ou `cart` = puxa a carroça, `cart_draft` = anda ao lado do cavalo que a puxa; só visual,
## CarryPose), `if`/`unless` (quest), `model` (monstro/cavalo no lugar do kit humano), `fighter` (sentinela que luta: atributos do
## monstro `guard_*`, GuardBrain), `power` (vida/ataque x), `role` (padrão "villager"). Barks = falas soltas sobre a cabeça
## quando o jogador passa perto (só apresentação, game/world/ambient_life.gd).
## Altura do tabuleiro dos cais do Porto (sea.pier, y0 das varas em act2_dress.port).
const PIER_DECK := 0.7
## Cais é água na sim: o jogador fala com o pescador da margem (alcance de conversa + este tanto, m).
const PIER_REACH := 2.0
## `stay` = fica no posto (sem passeio: pescador na vara), `facing` = para onde olha (graus), `perch` = altura visual do piso
## (pescador no cais: a sim é plana e o cais é só visual, então o posto fica fora da água andável e o boneco sobe ao tabuleiro).
## Postos dos pescadores = varas de `act2_dress.port/coast` (fishing_pole): atrás do cabo, olhando para a água.
## Pontos de evento de estrada que o build da zona ainda não grava (protótipo da faixa élfica viva; BLENDER REQUEST: virar
## `SPAWN_event_<tipo>_NN` no build_<zona>.py nos mesmos pontos). Só valem se o JSON não tiver `events`. mapa -> [[tipo, x, z, monstro]].
const CATALOG_EVENT_POINTS := {
	"field_forest": [["ambush", -79.2, 9.9, "bandit"], ["ambush", 27.5, 58.2, "bandit"], ["ambush", 24.4, -81.9, "bandit"]],
	"elf_city": [["prisoner", 45.0, -73.2, "elf_warrior"], ["prisoner", 84.3, -30.5, "elf_warrior"], ["prisoner", -82.4, 50.9, "elf_warrior"]],
	# Bastião (E1, Relíquia na Estrada): fora do anel, longe dos postos da guarnição, das chegadas e dos portais (BLENDER REQUEST WP6)
	"field_ruins": [["relic", -84.0, 36.0, "cultist"], ["relic", -72.0, -72.0, "cultist"], ["relic", -66.0, 72.0, "cultist"]],
}

static func catalog_event_points(id: String) -> Array:
	var out: Array = []
	for p in CATALOG_EVENT_POINTS.get(id, []):
		out.append({"kind": str(p[0]), "pos": Vector3(float(p[1]), 0.0, float(p[2])), "mob": str(p[3])})
	return out

## Cenário da Cidade Élfica que troca com o Rei (GDD elf-band-living 3.4): lotes com `tag` do build_elf_city.py (`living_dress`),
## nunca sólidos. Guerra: estandartes verde-prata nos 6 portões e nos 3 fortes, cavaletes de lanças no Quartel, cochos de seiva na
## praça, jaulas fechadas nos fortes. Trégua: mastros com fita de luto, vigília na praça, caixotes de arcos entregues, jaulas
## abertas, barraca do emissário humano.
const ELF_CONQUEST_VIS := [{"tag": "elfa_guerra_det", "unless": "el6_king"}, {"tag": "elfa_tregua_det", "if": "el6_king"}]
## O Posto dos Caçadores esvazia com o Rei: lotes com `tag` do town_dress.posto (build_field_forest.py), nunca sólidos. Guerra:
## esteiras de dormir em volta das 4 carroças e a carroça do Simão; paz: só as esteiras de quem ficou e a carga que a carroça deixou.
const POSTO_CONQUEST_VIS := [{"tag": "posto_guerra_det", "unless": "el6_king"}, {"tag": "posto_paz_det", "if": "el6_king"}]

## Faixa élfica viva (GDD design/gdd/elf-band-living.md): teto de NPCs de rotina vivos ao mesmo tempo na Cidade Élfica, por estado.
const ELF_LIVING_MAX := 10
## Faixa da Aurora viva: teto de NPCs de rotina vivos ao mesmo tempo no Bastião, por estado (cerco / depois do Lich).
const DAWN_LIVING_MAX := 10
const LIVING_NPCS := {
	"city_concordia": CONCORDIA_LIVING,       # Ato V (tabela no fim do arquivo)
	# Forte Semeadura (Ato IV, GDD ato4 §10.3; rotas do living_hint de data/zones/city_semeadura.json): estacas para a Trincheira
	# até S1, grão dos silos e farinha do moinho, a carroça de Lumeria, a vigia do muro; em S2 a lavoura volta, em S4 a dança.
	"city_semeadura": {
		"stake_carrier_a": ["Carregador Elói", Color(0.56, 0.44, 0.32), ["Estaca pra Trincheira. Cada uma que eu finco é um palmo a mais de chão nosso.", "O fogo segura eles. A madeira segura o fogo."],
			["Estaca passando!", "Abre caminho!", "Mais uma pra linha."], [-8.69, 16.33], [[-8.69, 16.33, 4.0], [0.0, 28.0], [1.5, 40.0], [-1.0, 49.0], [-9.2, 52.19, 5.0], [-1.0, 49.0], [1.5, 40.0], [0.0, 28.0]], {"carry": "carry_log", "unless": "hx4_wall", "alarm": [3.0, -5.2]}],
		"stake_carrier_b": ["Carregadora Dita", Color(0.6, 0.48, 0.36), ["Meu marido fincava cerca. Agora eu finco estaca de guerra.", "Lá fora o trigo se mexe sem vento. Não olho muito."],
			["Pro sul!", "Pesada, essa.", "Segura a ponta!"], [-11.39, 14.58], [[-11.39, 14.58, 4.0], [0.0, 28.0], [1.5, 40.0], [-1.0, 49.0], [9.2, 52.19, 5.0], [-1.0, 49.0], [1.5, 40.0], [0.0, 28.0]], {"carry": "carry_log", "unless": "hx4_wall", "alarm": [3.0, -5.2]}],
		"sack_farmer_a": ["Lavrador Inácio", Color(0.62, 0.54, 0.38), ["O que sobrou dos silos vem pra dentro do muro. Grão chamuscado ainda é grão.", "Ninguém planta enquanto o chão come."],
			["Grão pro forte!", "Uf.", "Mais um saco."], [2.0, -63.0], [[2.0, -63.0, 5.0], [-2.0, -53.0], [3.0, -42.0], [0.0, -28.0], [0.0, -33.0], [-12.0, -34.0], [-21.27, -23.17, 5.0], [-12.0, -34.0], [0.0, -33.0], [0.0, -28.0], [3.0, -42.0], [-2.0, -53.0]], {"carry": "carry_sack", "alarm": [3.0, -5.2]}],
		"sack_farmer_b": ["Quim, do Moinho", Color(0.66, 0.6, 0.46), ["O moinho parou de girar, mas a pedra ainda mói se a gente empurrar.", "Farinha pouca, boca muita. O Comandante divide."],
			["Farinha!", "Do moinho pro forte.", "Ai, as costas."], [60.3, -13.68], [[60.3, -13.68, 5.0], [57.0, -3.0], [28.0, 0.0], [-5.57, -11.25, 5.0], [28.0, 0.0], [57.0, -3.0]], {"carry": "carry_sack", "alarm": [3.0, -5.2]}],
		"supply_cart": ["Carroceiro Tião", Color(0.5, 0.46, 0.4), ["Venho de Lumeria com o que a Irmã Clara manda. Volto com quem quer ir embora.", "A estrada norte ainda é nossa. Até quando, não sei."],
			["Ê, boi!", "Carga de Lumeria!", "Abre o portão oeste!"], [-47.8, -73.6], [[-47.8, -73.6], [-53.0, -62.0], [-58.0, -44.0], [-54.0, -26.0], [-44.0, -10.0], [-37.0, -2.5], [-26.0, 0.0, 8.0], [-37.0, -2.5], [-44.0, -10.0], [-54.0, -26.0], [-58.0, -44.0], [-53.0, -62.0]], {"carry": "cart_draft", "flow": true, "alarm": [3.0, -5.2]}],
		"wall_watch": ["Vigia Custódia", Color(0.58, 0.6, 0.66), ["Eu ando o muro inteiro e volto. Se o chão escurecer de um lado, eu grito.", "De noite o campo faz barulho de mastigar."],
			["Tudo quieto...", "Olho no sul!", "Nada no norte."], [26.87, 4.26], [[26.87, 4.26], [24.24, 12.35], [19.23, 19.23], [12.35, 24.24], [4.26, 26.87], [-4.26, 26.87], [-12.35, 24.24], [-19.23, 19.23], [-24.24, 12.35], [-26.87, 4.26], [-26.87, -4.26], [-24.24, -12.35], [-19.23, -19.23], [-12.35, -24.24], [-4.26, -26.87], [4.26, -26.87], [12.35, -24.24], [19.23, -19.23], [24.24, -12.35], [26.87, -4.26]], {"flow": true, "alarm": [3.0, -5.2],
			"alarm_cry": ["O SINO! O chão escureceu no sul!", "Ninhada na Trincheira! Todo mundo pra dentro!", "Pro centro do forte, já!"]}],
		"field_farmer_a": ["Lavradora Graça", Color(0.7, 0.58, 0.42), ["A terra voltou a ser terra. Ainda cheira a podre, mas aceita semente.", "Planto rente ao muro. Longe, ainda não tenho coragem."],
			["Semente na cova.", "Cresce, cresce.", "Terra boa de novo."], [29.88, -25.07], [[29.88, -25.07, 8.0], [19.72, -37.08, 8.0]], {"if": "hx4_harvest", "alarm": [3.0, -5.2]}],
		"field_farmer_b": ["Lavrador Firmino", Color(0.6, 0.56, 0.4), ["Arado velho, boi magro, e mesmo assim a gente lavra.", "Depois da Rainha cair, o chão parou de pulsar. Dá para ouvir minhoca de novo."],
			["Rego reto!", "Mais um sulco.", "Opa, pedra."], [-36.65, 13.34], [[-36.65, 13.34, 8.0], [-38.37, -17.08, 8.0]], {"if": "hx4_harvest", "alarm": [3.0, -5.2]}],
		"plaza_child_a": ["Menina Lia", Color(0.86, 0.72, 0.5), ["O meu avô diz que o trigo não morde mais. Eu ainda corro dele.", "Quando eu crescer eu vou ser vigia do muro!"],
			["Pega-pega!", "Não me pega!", "Hihi!"], [-3.46, 2.0], [[-3.46, 2.0], [3.0, 5.2], [4.23, -1.54], [1.5, -5.0], [-5.2, -3.0]], {"flow": true, "if": "hx4_harvest", "alarm": [3.0, -5.2]}],
		"harvest_dancer": ["Ceifeira Rosinha", Color(0.9, 0.78, 0.46), ["Primeiro trigo verde em dois anos. A gente dança em volta, que é o costume.", "Pão de trigo nosso. Pode chorar, todo mundo chorou."],
			["Colheita!", "Dança, Forte!", "Trigo verde!"], [-21.43, -10.5], [[-21.43, -10.5], [-22.02, -17.24], [-17.24, -22.02], [-10.5, -21.43], [-6.62, -15.89], [-8.37, -8.0], [-14.0, -6.0]], {"flow": true, "if": "hx4_epilogue"}],
		# Refugiados (Q4-28/29, WP12): os que vieram da estrada da Trincheira entram no forte com hx4_refugees_1 e ficam até a colheita.
		"sem_refugee_a": ["Refugiada Benedita", Color(0.66, 0.56, 0.5), ["A gente dormiu três noites num celeiro com o chão mexendo. Aqui o chão é chão.", "Trouxe a semente da minha horta no bolso. É o que sobrou da casa."],
			["Ai, minhas costas...", "Alguém viu meu menino?", "Caldo quente, graças a Deus."], [-8.5, 7.0], [[-8.5, 7.0, 8.0], [-9.0, 2.0], [-6.5, -1.5, 6.0], [-9.0, 2.0]], {"if": "hx4_refugees_1", "unless": "hx4_epilogue", "alarm": [3.0, -5.2]}],
		"sem_refugee_b": ["Refugiado Severino", Color(0.58, 0.52, 0.44), ["Eu era boiadeiro. Vi meu boi andar de volta pro pasto com os olhos acesos. Não era mais meu boi.", "O Comandante deu um canto pra gente perto do muro. Já é mais do que a estrada deu."],
			["Mais um saco.", "Onde boto isso?", "Pro muro, pro muro."], [-14.0, -4.0], [[-14.0, -4.0, 6.0], [-10.0, -6.5], [-5.57, -11.25, 5.0], [-10.0, -6.5]], {"carry": "carry_sack", "if": "hx4_refugees_1", "alarm": [3.0, -5.2]}],
		"sem_refugee_c": ["Refugiada Zefa", Color(0.7, 0.6, 0.52), ["Costuro saco pra grão e mortalha pra quem não volta. As duas coisas andam faltando.", "Meu marido ficou na Trincheira. Diz que de lá vê a nossa roça. Eu não pergunto como ela está."],
			["Linha e agulha...", "Mais um remendo.", "Segura aqui pra mim?"], [5.2, 7.4], 0.0, {"stay": true, "facing": 200.0, "if": "hx4_refugees_1", "alarm": [3.0, -5.2]}],
		"sem_refugee_d": ["Menino Tonho", Color(0.84, 0.7, 0.5), ["O trigo lá de casa me pegou pelo pé. Eu puxei e o sapato ficou. Agora só tenho um.", "Quando eu crescer vou ser lanceiro da Trincheira, igual meu pai."],
			["Cadê meu sapato?", "Mãe, olha!", "Eu não tô com medo."], [-9.0, 2.0], [[-9.0, 2.0], [-6.5, -1.5], [-3.46, 2.0], [-6.0, 5.5]], {"flow": true, "if": "hx4_refugees_1", "unless": "hx4_harvest", "alarm": [3.0, -5.2]}],
	},
	# Floresta Sombria (GDD living-towns R8): lenhadores trazem toras da mata do oeste até a forja do Posto e o caçador volta
	# da estrada sul com as peles para o mercado (pontos das estradas do JSON; `flow` + paradas [x, z, s] nas pontas).
	"field_forest": {
		"post_logger_a": ["Lenhador Otto", Color(0.56, 0.42, 0.3), ["Tora pra paliçada, tora pra forja, tora pra fogueira da Bia. A mata dá, mas cobra.", "Do lado de lá do rio eu não corto. Lá as árvores andam."],
			["Tora passando!", "Uf... essa pesa.", "Abre o portão oeste!"], [-60.72, 2.36], [[-60.72, 2.36, 12], [-58.57, -0.2], [-56.43, -2.14], [-54, -3], [-51, -2.29], [-47.89, -0.27], [-44.8, 2.36], [-41.86, 4.9], [-39.19, 6.65], [-36.35, 6.89], [-33.65, 5.19], [-31.37, 2.5], [-29, 0], [-22, 0], [-15.5, -2.6, 10], [-22, 0], [-29, 0], [-31.37, 2.5], [-33.65, 5.19], [-36.35, 6.89], [-39.19, 6.65], [-41.86, 4.9], [-44.8, 2.36], [-47.89, -0.27], [-51, -2.29], [-54, -3], [-56.43, -2.14], [-58.57, -0.2]], {"carry": "carry_log", "flow": true}],
		"post_logger_b": ["Lenhadora Ilda", Color(0.5, 0.46, 0.34), ["O Otto corta, eu carrego. Depois a gente troca. Ele nunca lembra de trocar.", "Aranha em tronco oco é o que mais tem. Eu bato antes de pegar."],
			["Mais uma pra forja!", "Cuidado com o pé!", "Lenha seca, lenha boa."], [-15.5, -2.6], [[-15.5, -2.6, 10], [-22, 0], [-29, 0], [-31.37, 2.5], [-33.65, 5.19], [-36.35, 6.89], [-39.19, 6.65], [-41.86, 4.9], [-44.8, 2.36], [-47.89, -0.27], [-51, -2.29], [-54, -3], [-56.43, -2.14], [-58.57, -0.2], [-60.72, 2.36, 12], [-58.57, -0.2], [-56.43, -2.14], [-54, -3], [-51, -2.29], [-47.89, -0.27], [-44.8, 2.36], [-41.86, 4.9], [-39.19, 6.65], [-36.35, 6.89], [-33.65, 5.19], [-31.37, 2.5], [-29, 0], [-22, 0]], {"carry": "carry_log", "flow": true}],
		"post_hunter": ["Caçador Raul", Color(0.52, 0.5, 0.36), ["Pele de lobo, pele de javali, e uma que eu não sei de quê. O Joca diz que compra.", "No sul os bandidos armam emboscada na estrada. Eu ando pelo mato."],
			["Peles frescas!", "Hoje a caça foi boa.", "Bia, guarda um prato pra mim!"], [6.0, 50.0], [[6, 50, 10], [3.16, 47.79], [0.5, 45.27], [-1.88, 42.57], [-3.88, 39.84], [-5.43, 37.22], [-6.54, 34.18], [-6.48, 30.72], [-5.66, 27.37], [-5, 24], [-5, 14], [-3.6, 10, 10], [-5, 14], [-5, 24], [-5.66, 27.37], [-6.48, 30.72], [-6.54, 34.18], [-5.43, 37.22], [-3.88, 39.84], [-1.88, 42.57], [0.5, 45.27], [3.16, 47.79]], {"carry": "carry_sack", "flow": true}],
		# Faixa élfica viva (GDD elf-band-living §3.1): vigia da Trompa do Cerco (grita no alarme), carroça de refugiados de Aldara e
		# refugiados que correm para a Fogueira Comunal (`alarm` = abrigo enquanto houver leva viva no mapa) até o Rei; depois, a família
		# voltando para casa pela estrada da garganta e o marido da Dalva (que ficou para soltar as cabras).
		"post_l_horn": ["Vigia Lauro", Color(0.55, 0.5, 0.42), ["Esta trompa era do meu avô. Ele tocava para chamar o gado. Eu toco para chamar a gente.", "Quando ela soar, larga o que estiver fazendo e corre pra fogueira. Quem segura o portão é a guarda."],
			["Olho na garganta...", "Tudo quieto. Por enquanto.", "Ouvi um galho. Foi um galho."], [-2.4, -18.5], 0.0, {"stay": true, "facing": 180.0,
			"alarm_cry": ["Elfos na garganta! Todo mundo pra fogueira!", "A TROMPA! Eles vêm aí!", "Pro centro! Pro centro, já!"]}],
		"post_l_cart": ["Carroceira Joana", Color(0.62, 0.5, 0.38), ["Trago o que Aldara manda: farinha, flecha, atadura. E gente. Sempre mais gente.", "Na estrada do oeste os salteadores esperam carroça sozinha. A Mula Teimosa não para por nada."],
			["Eia, Teimosa!", "Abre o portão oeste!", "Mais uma família pra fogueira da Bia."], [-90.7, 9.8], [[-90.7, 9.8], [-79.2, 9.9], [-70.0, 9.0], [-60.7, 2.4], [-54.0, -3.0], [-44.8, 2.4], [-36.4, 6.9], [-29.0, 0.0], [-22.0, 0.0], [-18.0, 1.8, 16], [-22.0, 0.0], [-29.0, 0.0], [-36.4, 6.9], [-44.8, 2.4], [-54.0, -3.0], [-60.7, 2.4], [-70.0, 9.0], [-79.2, 9.9]],
			{"carry": "cart_draft", "flow": true, "unless": "el6_king"}],
		"post_l_refugee_a": ["Refugiado Simão", Color(0.58, 0.52, 0.46), ["Tinha um pomar perto da Árvore-Mãe. Agora tenho uma carroça emprestada e um cobertor.", "Os elfos não nos odeiam. Eles só não nos veem. É pior."],
			["Mais um dia...", "Cadê a minha trouxa?", "Ô Bia, sobrou caldo?"], [-5.0, -3.9], [[-5.0, -3.9], [-1.1, 0.0], [-5.0, 3.9], [-5.0, 12.0], [-5.0, 3.9], [-1.1, 0.0]], {"alarm": [-1.2, -1.4], "unless": "el6_king"}],
		"post_l_refugee_b": ["Refugiada Cida", Color(0.66, 0.55, 0.5), ["Estico as peles no varal do Joca e levo as secas pra Bia. Ninguém aqui fica parado.", "Se a trompa toca, eu largo tudo. Até as peles."],
			["Pele seca, pele molhada...", "Ai, que cheiro.", "Já vou, já vou!"], [-9.5, 10.5], [[-9.5, 10.5, 6], [-8.0, 8.0], [-6.5, 4.6, 6], [-8.0, 8.0]], {"carry": "carry_sack", "alarm": [-8.9, -0.8], "unless": "el6_king"}],
		"post_l_return": ["Refugiado Simão", Color(0.58, 0.52, 0.46), ["O Rei caiu e a garganta abriu. Vou ver o que sobrou do meu pomar.", "Se as árvores ainda estiverem de pé, eu volto com maçã pra todo mundo."],
			["Pra casa!", "Será que o pomar...", "Olha a estrada livre!"], [-5.0, -14.0], [[-5.0, -14.0], [-5.0, -20.3], [-5.0, -24.0], [0.2, -29.6], [1.7, -35.3], [-1.8, -40.7], [-8.0, -46.0, 10], [-1.8, -40.7], [1.7, -35.3], [0.2, -29.6], [-5.0, -24.0], [-5.0, -20.3]],
			{"carry": "carry_sack", "flow": true, "if": "el6_king"}],
		"post_l_husband": ["Seu Bento", Color(0.5, 0.46, 0.4), ["Soltei as cabras e me escondi num tronco oco até o fim. Os elfos passaram por mim cem vezes.", "A Dalva esperou no portão todo dia. Agora quem não larga a mão dela sou eu."],
			["Dalva, olha as cabras!", "Tô aqui, mulher. Tô aqui.", "Nunca mais saio de perto."], [-13.0, 6.2], 0.0, {"stay": true, "facing": 60.0, "if": BENTO_HOME}],
	},
	# Faixa da Aurora viva (GDD dawn-band-refactor-proposal §6, D6 "B"; WP5 2026-11-25; falas provisórias, writer revisa): o Bastião trabalha
	# para o cerco. Aguadeiras da catedral levam água benta aos 4 portões, o aprendiz do Doran leva virotes às torres, o ajudante do
	# Osric puxa a carroça dos mortos do portão oeste ao cemitério (até os 3 fortes caírem), a carroça da escavação traz cacos de
	# Vel'Thar ao Irmão Anselmo. Alarme: com leva viva no mapa os civis correm para as portas da catedral (`alarm`) e o vigia grita.
	# Depois do Lich (`if: dw_lich`): pedreiros reconstroem o anel. Teto: MapsCatalog.DAWN_LIVING_MAX por estado.
	"field_ruins": {
		"dawn_l_water_a": ["Irmã Benta", Color(0.95, 0.92, 0.82), ["Água benta não mata morto. Mas faz ele pensar duas vezes.", "Norte e oeste são meus. A Irmã Clara cuida do leste e do sul."],
			["Água benta no portão norte!", "Abram, é a água!", "Um balde por torre, nem mais."], [12.0, -3.0], [[12.0, -3.0, 6], [22.0, -5.0], [29.0, -7.8], [26.0, -15.0], [21.2, -21.2], [15.0, -26.0], [7.8, -29.0], [0.0, -30.0], [0.0, -37.0], [0.0, -44.0], [0.0, -50.0, 10], [0.0, -44.0], [0.0, -37.0], [0.0, -30.0], [-7.8, -29.0], [-15.0, -26.0], [-21.2, -21.2], [-26.0, -15.0], [-29.0, -7.8], [-30.0, 0.0], [-37.0, 0.0], [-44.0, 0.0], [-50.0, 0.0, 10], [-44.0, 0.0], [-37.0, 0.0], [-30.0, 0.0], [-29.0, 7.8], [-26.0, 15.0], [-21.2, 21.2], [-15.0, 26.0], [-7.8, 29.0], [0.0, 30.0], [7.8, 29.0], [15.0, 26.0], [21.2, 21.2], [26.0, 15.0], [29.0, 7.8], [22.0, 5.0]],
			{"carry": "carry_sack", "flow": true, "alarm": [0.0, -11.5], "unless": "dw_lich"}],
		"dawn_l_water_b": ["Irmã Clara", Color(0.93, 0.9, 0.86), ["Cada portão bebe um balde por noite. A Luz não tem pressa, mas eu tenho.", "No sul faz frio de verdade. A água benta congela no balde."],
			["Água benta no portão sul!", "Com licença, soldado!", "Mais um balde e eu descanso."], [12.0, 3.0], [[12.0, 3.0, 6], [24.0, 2.0], [31.0, 0.0], [37.0, 0.0], [44.0, 0.0], [50.0, 0.0, 10], [44.0, 0.0], [37.0, 0.0], [30.0, 0.0], [29.0, 7.8], [26.0, 15.0], [21.2, 21.2], [15.0, 26.0], [7.8, 29.0], [0.0, 30.0], [0.0, 37.0], [0.0, 44.0], [0.0, 50.0, 10], [0.0, 44.0], [0.0, 37.0], [0.0, 30.0], [7.8, 29.0], [15.0, 26.0], [21.2, 21.2], [26.0, 15.0], [29.0, 7.8], [22.0, 5.0]],
			{"carry": "carry_sack", "flow": true, "alarm": [0.0, 11.5], "unless": "dw_lich"}],
		"dawn_l_bolts": ["Aprendiz Tibério", Color(0.62, 0.5, 0.4), ["O mestre Doran forja, eu carrego. Cada caixa tem cem virotes e pesa como um morto.", "Os besteiros da torre gastam mais virote do que eu consigo levar."],
			["Virotes pra torre!", "Cem virotes, contados!", "Quem pediu virote?"], [22.0, 10.0], [[22.0, 10.0, 8], [29.0, 7.8], [31.0, 1.5], [37.0, 1.5], [44.0, 1.5], [44.3, 7.8], [43.5, 11.6], [43.5, 11.6, 8], [44.8, 3.9], [44.8, -3.9], [43.5, -11.6, 8], [44.3, -7.8], [44.8, -3.9], [44.0, -1.5], [37.0, -1.5], [31.0, -1.5], [30.0, 6.0]],
			{"carry": "carry_crate", "flow": true, "unless": "dw_lich"}],
		"dawn_l_burial": ["Dimas, Ajudante do Coveiro", Color(0.5, 0.5, 0.56), ["Eu puxo, o Osric enterra. Do portão oeste ao cemitério, toda vez que a trompa cala.", "Os nossos vão em pano branco. Os deles, a gente queima antes."],
			["Mais um. Dos nossos.", "Abram caminho pra carroça.", "Devagar, que ele já não tem pressa."], [-48.0, 3.0], [[-48.0, 3.0, 10], [-44.0, 0.0], [-37.0, 0.0], [-30.0, 0.0], [-29.0, 7.8], [-26.0, 15.0], [-21.2, 21.2], [-15.0, 26.0], [-7.8, 29.0], [0.0, 30.0], [7.8, 29.0], [15.0, 26.0], [21.2, 21.2], [26.0, 15.0], [29.0, 7.8], [30.0, 0.0], [37.0, 0.0], [44.0, 0.0], [51.0, 0.0], [57.0, 0.0], [64.0, 2.0], [70.0, 4.0], [76.0, 2.0], [82.0, -1.0], [88.0, -4.0], [88.0, -12.0], [88.0, -19.0], [89.0, -23.0], [84.0, -29.0], [79.0, -33.0], [75.0, -35.0, 14], [79.0, -33.0], [84.0, -29.0], [89.0, -23.0], [88.0, -19.0], [88.0, -12.0], [88.0, -4.0], [82.0, -1.0], [76.0, 2.0], [70.0, 4.0], [64.0, 2.0], [57.0, 0.0], [51.0, 0.0], [44.0, 0.0], [37.0, 0.0], [30.0, 0.0], [29.0, 7.8], [26.0, 15.0], [21.2, 21.2], [15.0, 26.0], [7.8, 29.0], [0.0, 30.0], [-7.8, 29.0], [-15.0, 26.0], [-21.2, 21.2], [-26.0, 15.0], [-29.0, 7.8], [-30.0, 0.0], [-37.0, 0.0], [-44.0, 0.0]],
			{"carry": "cart", "flow": true, "unless": ["dw_ghoul_boss", "dw_bones_boss", "dw_frost_boss"]}],
		"dawn_l_dig_cart": ["Carregador Nuno", Color(0.66, 0.54, 0.38), ["A Vera cava, eu trago. Caco de Vel'Thar vai pro Irmão Anselmo, e ele não deixa ninguém olhar.", "Tem nome escrito nesses cacos. Muito nome. Parece uma lista."],
			["Cacos de Vel'Thar!", "Eia, Pardo!", "Cuidado que quebra!"], [53.0, 82.0], [[53.0, 82.0, 12], [53.0, 77.0], [53.0, 71.0], [54.0, 64.0], [56.0, 59.0], [59.0, 53.0], [63.0, 48.0], [66.0, 42.0], [72.0, 38.0], [78.0, 34.0], [80.0, 29.0], [79.0, 23.0], [77.0, 17.0], [74.0, 10.0], [72.0, 4.0], [64.0, 2.0], [57.0, 0.0], [51.0, 0.0], [44.0, 0.0], [37.0, 0.0], [31.0, -2.0], [29.9, -2.6], [28.7, -8.6], [26.4, -14.2], [23.0, -19.3], [20.0, -22.0, 14], [23.0, -19.3], [26.4, -14.2], [28.7, -8.6], [29.9, -2.6], [31.0, -2.0], [37.0, 0.0], [44.0, 0.0], [51.0, 0.0], [57.0, 0.0], [64.0, 2.0], [72.0, 4.0], [74.0, 10.0], [77.0, 17.0], [79.0, 23.0], [80.0, 29.0], [78.0, 34.0], [72.0, 38.0], [66.0, 42.0], [63.0, 48.0], [59.0, 53.0], [56.0, 59.0], [54.0, 64.0], [53.0, 71.0], [53.0, 77.0]],
			{"carry": "cart_draft", "flow": true}],
		"dawn_l_refugee_a": ["Refugiada Marta", Color(0.66, 0.56, 0.5), ["Morava no pântano antes do Carniçal. Agora moro numa barraca do lado da feira.", "Quando a trompa toca, a gente corre pra catedral. A Lyria abre a porta pra todo mundo."],
			["Cadê meu menino?", "Pão de ontem, de novo.", "Será que o pântano volta a ser pântano?"], [26.0, 15.0], [[26.0, 15.0, 8], [23.0, 19.0], [19.0, 23.0], [13.0, 27.0, 8], [19.0, 23.0], [23.0, 19.0]],
			{"alarm": [12.0, 4.0], "unless": "dw_lich"}],
		"dawn_l_refugee_b": ["Velho Ambrósio", Color(0.6, 0.58, 0.54), ["Fui sentinela de Vel'Thar no tempo do meu avô. Quer dizer, meu avô foi. Eu só ouvi.", "Carrego lenha pro relicário. O Anselmo diz que os cacos gostam de calor."],
			["Ai, as costas...", "Lenha seca, lenha boa.", "No meu tempo os mortos ficavam quietos."], [23.0, -19.0], [[23.0, -19.0, 8], [19.0, -23.0], [13.0, -27.0], [7.0, -29.0, 8], [13.0, -27.0], [19.0, -23.0]],
			{"carry": "carry_sack", "alarm": [12.0, -4.0], "unless": "dw_lich"}],
		"dawn_l_horn": ["Vigia Severo", Color(0.58, 0.56, 0.62), ["Daqui do portão oeste eu ouço o pântano respirar. Quando ele prende o fôlego, eu toco.", "Trompa curta, eles vêm de um lado. Três vezes, de todos."],
			["Olho no pântano...", "Quieto demais.", "Ouvi osso. Foi osso."], [-46.0, 4.0], 0.0, {"stay": true, "facing": 270.0,
			"alarm_cry": ["Trompas no pântano! Para a catedral!", "Eles vêm aí! Civis para dentro!", "Portões! Todo mundo para a catedral, já!"]}],
		"dawn_l_mason_a": ["Pedreiro Gaspar", Color(0.72, 0.66, 0.56), ["A noite caiu e o muro ficou. Agora é tapar os buracos que ela deixou.", "Pedra de Vel'Thar no muro novo. O Anselmo benzeu cada uma."],
			["Pedra passando!", "Mais uma pro anel!", "Ninguém encosta na argamassa!"], [46.0, 0.0], [[46.0, 0.0, 10], [44.0, 0.0], [37.0, 0.0], [30.0, 0.0], [29.0, 7.8], [26.0, 15.0], [21.2, 21.2], [15.0, 26.0], [7.8, 29.0], [0.0, 30.0], [-7.8, 29.0], [-15.0, 26.0], [-21.2, 21.2], [-26.0, 15.0], [-29.0, 7.8], [-30.0, 0.0], [-37.0, 0.0], [-44.0, 0.0], [-46.0, 0.0, 10], [-44.0, 0.0], [-37.0, 0.0], [-30.0, 0.0], [-29.0, 7.8], [-26.0, 15.0], [-21.2, 21.2], [-15.0, 26.0], [-7.8, 29.0], [0.0, 30.0], [7.8, 29.0], [15.0, 26.0], [21.2, 21.2], [26.0, 15.0], [29.0, 7.8], [30.0, 0.0], [37.0, 0.0], [44.0, 0.0]],
			{"carry": "carry_rock", "flow": true, "if": "dw_lich"}],
		"dawn_l_mason_b": ["Pedreira Dulce", Color(0.7, 0.62, 0.58), ["Do portão norte ao sul, pedra por pedra. Em um ano ninguém lembra que teve cerco.", "Eu lembro. Por isso faço o muro bonito."],
			["Olha a pedra!", "Prumo, prumo!", "Essa é pro portão sul."], [0.0, -50.0], [[0.0, -50.0, 10], [0.0, -44.0], [0.0, -37.0], [0.0, -30.0], [7.8, -29.0], [15.0, -26.0], [21.2, -21.2], [26.0, -15.0], [29.0, -7.8], [30.0, 0.0], [29.0, 7.8], [26.0, 15.0], [21.2, 21.2], [15.0, 26.0], [7.8, 29.0], [0.0, 30.0], [0.0, 37.0], [0.0, 44.0], [0.0, 50.0, 10], [0.0, 44.0], [0.0, 37.0], [0.0, 30.0], [7.8, 29.0], [15.0, 26.0], [21.2, 21.2], [26.0, 15.0], [29.0, 7.8], [30.0, 0.0], [29.0, -7.8], [26.0, -15.0], [21.2, -21.2], [15.0, -26.0], [7.8, -29.0], [0.0, -30.0], [0.0, -37.0], [0.0, -44.0]],
			{"carry": "carry_rock", "flow": true, "if": "dw_lich"}],
	},
	# Faixa élfica viva (GDD elf-band-living §3.1): a Cidade Élfica trabalha para a guerra até o Rei (`unless`) e entra em luto e trégua
	# depois (`if`). Rotas em chão livre conferidas no _check_living_routes; fortes = lugares do JSON (forte_matilha/ninho/seiva).
	# Coletores de seiva (2026-11-24, decisão do usuário): param FORA dos portões leste/noroeste (cochos = build_elf_city.SAP_STOPS), não na praça:
	# menos bonecos na praça em guerra. Vigília, viúva e emissário ficam no sul/sudeste da Árvore-Mãe (o norte fica atrás do tronco na câmera).
	# Teto: MapsCatalog.ELF_LIVING_MAX vivos por estado. A Mensageira Aryn (guerra) é a `elf_courier` do ELF_CITIZENS (rota em VILLAGER_EXTRAS).
	"elf_city": {
		"elv_apprentice": ["Aprendiz Fendrel", Color(0.62, 0.48, 0.36), ["A Mestra Thalindra forja, eu carrego. Lança para o quartel, lança para o muro.", "Ela canta enquanto bate o aço. Eu só conto os passos."],
			["Lanças para o quartel!", "Abram caminho!", "Mais uma caixa..."], [42.5, -33.5], [[42.5, -33.5, 10], [44.0, -27.0], [44.1, -23.5, 8], [42.5, -15.0], [41.5, -11.0], [46.0, -6.0], [52.8, 0.0], [62.4, 0.0, 6], [52.8, 0.0], [46.0, -6.0], [41.5, -11.0], [42.5, -15.0], [44.1, -23.5], [44.0, -27.0]],
			{"carry": "carry_crate", "model": "mob_elf_citizen", "unless": "el6_king"}],
		"elv_sap_a": ["Coletor Ithil", Color(0.7, 0.62, 0.3), ["Tiro a seiva da Árvore-Mãe e levo ao Forte da Seiva. O capitão bebe e fica... diferente.", "A casca está mais quente que no verão passado. Árvore não devia ter febre."],
			["Seiva para o forte!", "Não derrame, não derrame...", "Ela está quente hoje."], [71.1, -0.5], [[71.1, -0.5, 10], [72.0, 4.0], [72.8, 7.9], [73.0, 10.0], [74.6, 12.6, 8],
			[73.0, 10.0], [72.8, 7.9], [72.0, 4.0]], {"carry": "carry_sack", "flow": true, "model": "mob_elf_citizen", "unless": "el6_king"}],
		"elv_sap_b": ["Coletora Merien", Color(0.66, 0.6, 0.34), ["A árvore geme quando a gente tira. Baixinho. Só quem encosta a orelha ouve.", "O Forte do Ninho quer seiva para os grifos. Grifo bebendo seiva. Onde já se viu."],
			["Mais um balde...", "Desculpa, árvore.", "Para o Ninho!"], [-37.8, -63.0], [[-37.8, -63.0, 10], [-41.0, -64.0], [-40.2, -66.6, 8],
			[-41.0, -64.0]], {"carry": "carry_sack", "flow": true, "model": "mob_elf_citizen_f", "unless": "el6_king"}],
		"elv_recruit": ["Recruta Nerys", Color(0.5, 0.66, 0.52), ["O Caelan treme no muro. Eu tremo no pátio. A gente se reveza.", "Mira na folha, não no humano. É o que o sargento diz. Não ajuda."],
			["Um, dois... solta!", "Errei. De novo.", "Arco firme, arco firme."], [41.0, -21.5], 0.0, {"stay": true, "facing": 60.0, "model": "mob_elf_citizen_f", "unless": "el6_king"}],
		"elv_captive_hunter": ["Cativo Abel", Color(0.6, 0.55, 0.48), ["Sou lenhador de Aldara. A Sylvara me pegou cortando onde não devia. Agora eu limpo jaula de lince.", "Os linces comem antes dos presos. Eu como depois dos linces."],
			["Me tirem daqui!", "Shhh, o lince...", "Socorro..."], [11.8, -82.8], 0.0, {"stay": true, "facing": 0.0, "unless": "el6_king"}],
		"elv_captive_sky": ["Cativa Rosa", Color(0.66, 0.56, 0.5), ["Me fazem dar peixe aos grifos. Se o peixe acaba, eu sou o próximo prato, dizem. Riem.", "Os grifos são mansos com quem tem medo. Eu tenho muito."],
			["Peixe, peixe...", "Não me olha assim, bicho.", "Alguém aí?"], [-44.5, -75.0], 0.0, {"stay": true, "facing": 40.0, "unless": "el6_king"}],
		"elv_captive_sap": ["Cativo Nestor", Color(0.6, 0.56, 0.5), ["Carrego os baldes de seiva até o capitão. O cheiro sobe na cabeça. Já vi a árvore falar.", "Não beba a seiva. Nunca. Nem um gole."],
			["Balde pesado...", "A árvore chora.", "Me soltem!"], [83.0, 14.8], 0.0, {"stay": true, "facing": -90.0, "unless": "el6_king"}],
		"elv_camp_runner": ["Batedor Quim", Color(0.55, 0.5, 0.4), ["Flechas da cabana da Yara para a patrulha, recado da patrulha para a Yara. Corre, Quim.", "Daqui se ouve a canção dos elfos de noite. Bonita. Dá raiva de ser bonita."],
			["Flechas chegando!", "Recado pra Yara!", "Abaixa, abaixa!"], [30.0, 76.0], [[30.0, 76.0, 8], [29.6, 75.2], [30.1, 72.1], [37.4, 70.7], [43.9, 68.8], [50.7, 65.9], [56.2, 62.6], [57.5, 61.7], [60.4, 63.6], [62.4, 66.2], [63.6, 68.8, 8],
			[62.4, 66.2], [60.4, 63.6], [57.5, 61.7], [56.2, 62.6], [50.7, 65.9], [43.9, 68.8], [37.4, 70.7], [30.1, 72.1], [29.6, 75.2]], {"carry": "carry_sack", "flow": true, "unless": "el6_king"}],
		"elv_courier_peace": ["Mensageira Aryn", Color(0.55, 0.75, 0.85), ["Agora levo recados aos humanos. A resposta da trégua, a lista dos presos, o caminho dos refugiados.", "Corro do mesmo jeito. Só que agora ninguém atira em mim no caminho."],
			["Recado da trégua!", "Para a cabana da Yara!", "Sem pressa hoje. Quase."], [0.0, 40.0], [[0.0, 40.0], [0.0, 52.8], [0.0, 64.0], [0.0, 66.0], [-1.7, 68.8], [-4.1, 71.9], [-2.7, 75.6], [4.2, 74.9], [11.3, 74.2], [18.4, 73.5], [25.2, 72.7], [29.6, 73.5], [29.8, 75.4, 10],
			[29.6, 73.5], [25.2, 72.7], [18.4, 73.5], [11.3, 74.2], [4.2, 74.9], [-2.7, 75.6], [-4.1, 71.9], [-1.7, 68.8], [0.0, 66.0], [0.0, 64.0], [0.0, 52.8]], {"flow": true, "model": "mob_elf_citizen_f", "if": "el6_king"}],
		"elv_apprentice_peace": ["Aprendiz Fendrel", Color(0.62, 0.48, 0.36), ["Agora levo as lanças de volta. A Mestra Thalindra diz que lança boa vira enxada boa.", "O quartel está vazio. Dá para ouvir os pássaros lá dentro."],
			["Lança vira enxada!", "De volta à forja!", "Mais leve na volta."], [42.5, -33.5], [[42.5, -33.5, 10], [44.0, -27.0], [44.1, -23.5, 8], [42.5, -15.0], [41.5, -11.0], [46.0, -6.0], [52.8, 0.0], [62.4, 0.0, 6], [52.8, 0.0], [46.0, -6.0], [41.5, -11.0], [42.5, -15.0], [44.1, -23.5], [44.0, -27.0]],
			{"carry": "carry_crate", "model": "mob_elf_citizen", "if": "el6_king"}],
		"elv_sap_peace": ["Coletora Merien", Color(0.66, 0.6, 0.34), ["Devolvo a seiva à terra do jardim da Saelis. A árvore parou de gemer.", "Sem rei para beber, a seiva dorme. Eu também durmo melhor."],
			["De volta à terra.", "Dorme, árvore.", "A Saelis vai gostar."], [-12.5, 8.5], [[-12.5, 8.5, 10], [-20.0, 12.0], [-23.4, 13.5], [-28.0, 21.0], [-30.0, 30.0, 10], [-28.0, 21.0], [-23.4, 13.5], [-20.0, 12.0]],
			{"carry": "carry_sack", "model": "mob_elf_citizen_f", "if": "el6_king"}],
		"elv_mourner": ["Viúva Elandra", Color(0.4, 0.42, 0.55), ["Aelthar foi meu rei antes de ser o rei da seiva. Choro pelo primeiro.", "Acendemos uma lanterna por cada um que caiu nos fortes. Dos dois lados."],
			["...", "Descanse, menino.", "A árvore está quieta."], [9.4, 16.3], 0.0, {"stay": true, "facing": 264.0, "model": "mob_elf_citizen_f", "if": "el6_king"}],
		"elv_envoy": ["Emissário Bento Sá", Color(0.6, 0.62, 0.72), ["A Comandante Hela me mandou esperar aqui. Paz não se assina. Se espera.", "Eles me dão chá de flor-da-lua. Amargo. Eu bebo e agradeço."],
			["Pela trégua.", "Bom dia, senhora élfica.", "Ainda esperando..."], [-7.5, 19.0], 0.0, {"stay": true, "facing": 200.0, "if": "el6_king"}],
		"elv_fort_hunter": ["Guarda Desarmado Faelan", Color(0.42, 0.58, 0.46), ["O forte é só madeira agora. Soltei os linces na mata; eles voltaram para dormir na jaula.", "A Sylvara corria mais que todos. Não correu mais que o fim."],
			["Arco na parede.", "Sem ronda hoje.", "Os linces sentem falta dela."], [11.8, -82.8], 0.0, {"stay": true, "facing": 0.0, "model": "mob_elf_citizen", "if": "el6_king"}],
		"elv_fort_sky": ["Tratadora Lysa", Color(0.5, 0.62, 0.7), ["Abri as jaulas. Os grifos ficaram. Bicho preso esquece que tem asa.", "A Rosa, a humana, me ensinou a escamar peixe direito. Devo isso a ela."],
			["Voa, voa...", "Ninguém vai te montar mais.", "Peixe fresco, sem ordem."], [-44.5, -75.0], 0.0, {"stay": true, "facing": 40.0, "model": "mob_elf_citizen_f", "if": "el6_king"}],
		"elv_fort_sap": ["Sentinela Desarmada Ilyra", Color(0.6, 0.6, 0.42), ["Derramamos os baldes de seiva no chão. A terra bebeu tudo e ficou verde em uma noite.", "Ainda sinto o cheiro. Doce. Errado."],
			["Nada para guardar.", "Chão verde...", "Vai, humano, passa."], [83.0, 14.8], 0.0, {"stay": true, "facing": -90.0, "model": "mob_elf_citizen_f", "if": "el6_king"}],
		"elv_camp_cook": ["Cozinheira Nena", Color(0.86, 0.74, 0.55), ["Fogueira acesa de dia, sem medo de flecha. Faz tempo que eu não fazia isso.", "Até elfo vem provar o caldo agora. Reclamam do sal."],
			["Caldo quente!", "Senta, senta.", "Hoje ninguém fica de guarda com fome."], [66.0, 66.0], 0.0, {"stay": true, "facing": 180.0, "if": "el6_king"}],
	},
	# Vale de Aldara (GDD living-towns P1): a Feira do Trigo com feirantes no posto (pregão) e fregueses de banca em banca (R2),
	# e a Carroça da Colheita que vai da fazenda ao celeiro (avenida sul) e volta (R1; `flow` = não para nos pontos da estrada,
	# ponto [x, z, s] = parada de s segundos). Vila de bairros (2026-11-21): a feira é a rua do Mercado (avenida leste); postos dos
	# feirantes = atrás do balcão (`keeper_posts` do JSON) e os fregueses param na frente (`front_posts`), do lado da avenida.
	"city_aldara": {
		"ald_carter": ["Carroceiro Dimas", Color(0.64, 0.5, 0.34), ["Trigo da fazenda pro celeiro, farinha do celeiro pra feira. A vila come porque a roda gira.", "O Ferdinando enche a carroça, o Juca esvazia. Eu e o Trovão só andamos."],
			["Eia, Trovão!", "Trigo passando!", "Abre o portão sul!"], [-53.28, 71.04], [[-53.28, 71.04, 16], [-50.37, 72.75], [-44.37, 76.52], [-38.52, 79.97], [-33.29, 82.13], [-26.02, 82.22], [-19.85, 79.41], [-15.36, 74.65], [-11.07, 69.07], [-5.36, 66.4], [1.83, 66.95], [5.42, 67.22], [6.91, 60.38], [5.58, 54.06], [-0.23, 49.34], [-5.62, 44.52], [-6.26, 41.53], [-5.88, 38.12], [-4.34, 34.78], [-2.17, 31.45], [-1.04, 27.86], [-2.0, 24.8], [-7.03, 23.87, 18], [-2.0, 24.8], [-1.04, 27.86], [-2.17, 31.45], [-4.34, 34.78], [-5.88, 38.12], [-6.26, 41.53], [-5.62, 44.52], [-0.23, 49.34], [5.58, 54.06], [6.91, 60.38], [5.42, 67.22], [1.83, 66.95], [-5.36, 66.4], [-11.07, 69.07], [-15.36, 74.65], [-19.85, 79.41], [-26.02, 82.22], [-33.29, 82.13], [-38.52, 79.97], [-44.37, 76.52], [-50.37, 72.75]], {"carry": "cart_draft", "flow": true}],
		"ald_keeper_veg": ["Verdureira Zefa", Color(0.5, 0.68, 0.4), ["Cenoura, couve e nabo, tudo colhido hoje. O que o slime azul não comeu.", "Feira boa é feira cheia. Hoje está boa."],
			["Olha a couve!", "Cenoura doce, freguesa!", "Colhido hoje cedo!"], [15.6, -4.81], 0.0, {"stay": true, "facing": -20.0}],
		"ald_keeper_cheese": ["Queijeiro Malaquias", Color(0.9, 0.82, 0.55), ["Queijo curado três luas. Mais que isso e ele sai andando sozinho.", "Leite das cabras do vale. Brabas, as cabras. O queijo é manso."],
			["Queijo curado!", "Prova, prova que é de graça!", "Meia roda por duas moedas!"], [26.8, -5.0], 0.0, {"stay": true, "facing": -20.0}],
		"ald_keeper_fish": ["Peixeiro Tico", Color(0.45, 0.6, 0.74), ["Peixe do lago, pescado pela Nalu de madrugada. Caranguejo eu não vendo: eles vendem a gente.", "Fresco até o sol do meio-dia. Depois vira ensopado."],
			["Peixe do lago!", "Fresquinho, fresquinho!", "Leva dois!"], [22.4, 7.53], 0.0, {"stay": true, "facing": 180.0}],
		"ald_keeper_flowers": ["Florista Dora", Color(0.9, 0.6, 0.72), ["Flores do lago e mel da floresta. O Seu Augusto é meu melhor freguês, mas é segredo.", "Uma flor na lapela dá sorte na Campina. Dizem."],
			["Olha o mel!", "Flores do lago!", "Um ramo pra dar sorte!"], [28.0, 6.44], 0.0, {"stay": true, "facing": 180.0}],
		"ald_shopper_a": ["Dona Marta", Color(0.72, 0.52, 0.46), ["Pão na Rosa, flor na Dora, e ainda falta a louça. Feira é assim: a gente vem por um e leva três.", "Você é dos que caçam na Campina? Então coma antes de ir."],
			["Quanto é esse?", "Tá caro...", "Deixa eu ver esse aí."], [16.8, 4.41], [[16.8, 4.41], [24.6, -2.7], [20.1, -7.4], [24.6, -2.7]], {}],
		"ald_shopper_b": ["Seu Jonas", Color(0.5, 0.52, 0.6), ["Venho buscar água e saio com um queijo. Todo dia. O Malaquias sabe vender.", "O poço é mais velho que a muralha, sabia?"],
			["Bom dia, Zefa!", "Enche o balde...", "Me vê meia roda."], [13.4, -2.51], [[13.4, -2.51], [22.4, 4.13], [28.0, 3.04], [22.4, 4.13]], {}],
		"ald_shopper_c": ["Moça Lina", Color(0.86, 0.7, 0.5), ["Minha mãe mandou comprar peixe e pano. O troco é meu, ela disse. Não vai sobrar troco.", "A balança do trigo não mente. O Ancião confere toda lua."],
			["Esse pano é bonito.", "Peixe pra hoje!", "Ai, que cheiro bom."], [22.4, 4.13], [[22.4, 4.13], [16.8, 4.41], [13.4, -2.51], [16.8, 4.41]], {}],
		"ald_shopper_d": ["Velho Honório", Color(0.58, 0.56, 0.5), ["Setenta feiras do trigo eu já vi. Esta é a mais cheia desde a seca.", "No meu tempo a mó girava. Agora só pesa. Pesa bem."],
			["Hum... e o pão?", "Devagar, devagar.", "Tobias, e a minha encomenda?"], [20.1, -7.4], [[20.1, -7.4], [28.0, 3.04], [16.8, 4.41], [28.0, 3.04]], {}],
	},
	"city_port": {
		"port_vil_docker_a": ["Estivador Ramiro", Color(0.62, 0.46, 0.34), ["Do navio pro mercado, do mercado pro navio. O mar não descansa, eu também não.", "Caixa com furo é da Celina. Caixa inteira é do Jonas. Não troque."],
			["Olha a caixa!", "Abre caminho, abre caminho!", "Essa aqui é peixe. Ou era."], [-2.0, 54.0], [[-2.0, 54.0], [0.0, 44.0], [0.0, 32.0], [-8.0, 27.0], [0.0, 32.0], [0.0, 44.0]], {"carry": "carry_crate"}],
		"port_vil_docker_b": ["Estivadora Tânia", Color(0.55, 0.42, 0.36), ["Pólvora, prego e farinha vão pro armazém. O resto vai pra onde a Governadora mandar.", "Já carreguei um barril de rum morro acima com um goblin pendurado. Ganhei o barril."],
			["Mais uma pro armazém!", "Quem largou essa corda aqui?", "Costas de ferro, joelho de vidro."], [2.0, 52.0], [[2.0, 52.0], [0.0, 40.0], [3.0, 24.0], [13.0, 12.0], [18.0, -4.0], [13.0, 12.0], [3.0, 24.0], [0.0, 40.0]], {"carry": "carry_sack"}],
		"port_vil_docker_c": ["Carregador Bastos", Color(0.58, 0.5, 0.38), ["Estaca nova pro portão norte. Cada uma pesa um marujo.", "O Bruno conta as estacas. Eu conto as farpas."],
			["Estaca pro portão!", "Uf... falta pouco.", "Sai da frente que isso é madeira de lei!"], [-1.0, 48.0], [[-1.0, 48.0], [0.0, 38.0], [-3.0, 24.0], [-14.0, 10.0], [-2.0, -10.0], [2.0, -20.0], [-2.0, -10.0], [-14.0, 10.0], [-3.0, 24.0], [0.0, 38.0]], {"carry": "carry_log"}],
		"port_vil_fisher_b": ["Pescador Duarte", Color(0.4, 0.55, 0.7), ["Robalo de Kharzun tem dente. Robalo de casa não tinha.", "Se a linha puxar pra baixo, é peixe. Se puxar pra cima, é naga. Solte."],
			["Hoje tá dando...", "Shhh, espanta o peixe.", "Mais um! Pequeno, mas é um."], [14.2, 69.5], 0.0, {"stay": true, "facing": 90.0, "perch": PIER_DECK, "reach": PIER_REACH}],
		"port_vil_fisher_c": ["Velho Anselmo", Color(0.5, 0.55, 0.62), ["Pesco desde menino. Do outro lado do mar o peixe era mais educado.", "Gaivota esperta rouba da cesta. Gaivota burra rouba do anzol."],
			["Xô, gaivota!", "No meu tempo...", "A maré vira já, já."], [-13.1, 65.5], 0.0, {"stay": true, "facing": 7.0}],      # vara da praia (act2_dress.PORT_SHORE_POLE): em chão seco, fala-se de perto
		"port_vil_carter": ["Carroceiro Miguel", Color(0.6, 0.48, 0.36), ["Do cais pro mercado, do mercado pro cais. A carroça range, mas chega.", "Roda de carroça gasta mais que bota. Pergunte ao ferreiro."],
			["Olha a roda!", "Devagar na ladeira...", "Carga do navio, passando!"], [0.0, 40.0], [[0.0, 40.0], [3.0, 24.0], [13.0, 12.0], [3.0, 24.0], [0.0, 40.0], [2.0, 52.0]], {"carry": "cart"}],
		"port_vil_hawker_a": ["Peixeira Joana", Color(0.75, 0.5, 0.45), ["Peixe de manhã, ensopado de tarde, sopa de espinha de noite. Nada se perde.", "O porto come o que o mar dá. E o mar anda generoso."],
			["Peixe fresco! Fresquinho!", "Leva dois, paga um e meio!", "Olha o robalo, freguês!"], [9.0, 27.0], 2.0, {}],
		"port_vil_hawker_b": ["Vendedor Quim", Color(0.8, 0.68, 0.4), ["Corda, rede, anzol, vela de sebo. O que o navio trouxe, eu revendo.", "Pechinchar é permitido. Ganhar a pechincha, não."],
			["Corda boa, corda forte!", "Vela de sebo pra noite comprida!", "Anzol, rede, tudo aqui!"], [-9.0, 27.0], 2.0, {}],
		"port_vil_sailor_a": ["Marujo Pedrão", Color(0.38, 0.5, 0.72), ["Cruzei o mar sete vezes. Na oitava, fico.", "O Andorinha é bom barco. O Gaivota também era."],
			["Ê, terra firme!", "Alguém viu meu chapéu?", "Vento bom pro Bastião hoje."], [-2.0, 50.0], 4.0, {}],
		"port_vil_sailor_b": ["Grumete Leo", Color(0.45, 0.6, 0.8), ["O Capitão diz que grumete não faz pergunta. Eu faço baixinho.", "Já vi uma naga do mastro. Ela me viu também."],
			["Sim, senhor!", "Nó de marinheiro, nó de marinheiro...", "Esfrega, esfrega."], [-4.0, 52.0], [[-4.0, 52.0], [3.0, 51.0], [2.0, 56.0], [-3.0, 56.0]], {}],
		"port_vil_kid_b": ["Belinha", Color(0.92, 0.6, 0.7), ["Eu e o Chico vamos ser batedores igual a Kaya!", "Minha mãe costura vela. Eu costuro boneca de vela."],
			["Não me pega!", "Lá vem o lobo! Corre!", "Um, dois, três... pique!"], [-5.0, 13.0], 7.0, {}],
		"port_vil_kid_c": ["Zeca", Color(0.95, 0.7, 0.35), ["Achei uma concha que canta. Escuta! ...Tá, agora não tá cantando.", "Quando eu crescer vou ter um navio só meu."],
			["Achei uma concha!", "Tô com fome...", "Ei, aventureiro!"], [5.0, 21.0], 7.0, {}],
		"port_vil_washer": ["Lavadeira Dita", Color(0.85, 0.82, 0.7), ["Água doce só nesse poço. A do mar deixa a roupa dura feito couro.", "Sangue de goblin sai com cinza e paciência. Muita paciência."],
			["Ai, minhas costas.", "Mais um balde...", "Roupa de soldado, sempre suja."], [16.0, -4.0], 2.5, {}],
		"port_vil_apprentice": ["Aprendiz Davi", Color(0.65, 0.5, 0.36), ["O Bruno diz que eu martelo torto. Eu digo que a estaca é que é torta.", "Quando a paliçada fechar, vou dormir uma semana."],
			["Martelo, prego, martelo...", "Ai, meu dedo!", "Mais trezentas, ele disse..."], [-5.0, -17.0], 3.0, {"unless": Q_PALISADE}],
		"port_vil_widow": ["Dona Clotilde", Color(0.6, 0.5, 0.65), ["Meu filho veio no Estrela, antes de todos. Eu vim atrás.", "Sento aqui e olho o mar. Às vezes ele responde."],
			["Que vento frio...", "Ele chegou primeiro.", "O mar sempre devolve alguma coisa."], [-16.0, 21.0], 2.0, {}],
		# C1: a guarda ronda o anel de dentro da paliçada nova
		"port_vil_watch_a": ["Sentinela Abreu", Color(0.62, 0.62, 0.72), ["Ronda do anel. Do portão norte ao cais, e de volta.", "Desde que a paliçada fechou, a gente dorme por turnos. Antes, não dormia."],
			["Tudo calmo no anel.", "Atenção no portão norte!", "Ronda!"], [20.0, 8.0], {"ring": [0.0, 8.0, 20.0, 8, 0.0]}, {"fighter": "guard_spearman", "if": Q_PALISADE}],
		"port_vil_watch_b": ["Sentinela Faria", Color(0.62, 0.62, 0.72), ["Do lado oeste dá pra ver a estrada da Costa. Ginete vem sempre do morro.", "Besteiro no muro, lança no chão. Assim o porto aguenta."],
			["Nada no oeste.", "Olho no morro!", "Ronda!"], [-20.0, 8.0], {"ring": [0.0, 8.0, 20.0, 8, 180.0]}, {"fighter": "guard_spearman", "if": Q_PALISADE}],
	},
	"field_coast": {
		"coast_refugee_a": ["Refugiada Leonor", Color(0.7, 0.55, 0.5), ["Saímos da fazenda dos Prado quando os ginetes chegaram. Paramos aqui porque a Nádia tem fogo e arco.", "O porto está cheio. A encruzilhada, não."],
			["Tem lugar no fogo, viu?", "Cadê o Pedrinho?!", "Mais um dia."], [4.0, 4.0], 4.0, {}],
		"coast_refugee_kid": ["Pedrinho", Color(0.95, 0.72, 0.4), ["A Batedora Nádia disse que eu posso vigiar a estrada. Eu vigio!", "Vi um caranguejo do tamanho de um gato."],
			["Vigiando!", "Tem um caranguejo ali!", "Mãe, olha!"], [-4.0, 6.0], 6.0, {}],
		"coast_cook": ["Cozinheiro Valdo", Color(0.88, 0.78, 0.58), ["Sopa de alga, sopa de peixe, sopa de alga com peixe. Cardápio da encruzilhada.", "Quem passa pela estrada come. Quem fica, ajuda a mexer."],
			["Sopa quente!", "Mexe, mexe...", "Mais sal, menos areia."], [-6.0, -4.0], 2.0, {}],
		"coast_fisher_shore": ["Pescador Isaías", Color(0.42, 0.58, 0.72), ["A Ilda me deixa pescar perto do farol. Em troca, eu levo o óleo.", "Naga não gosta de luz. Desde que o farol acendeu, durmo melhor."],
			["Peixe no balde!", "Olha a onda...", "Hoje o mar tá manso."], [47.1, 74.1], 0.0, {"stay": true, "facing": 352.0}],
		"coast_fisher_b": ["Pescadora Marta", Color(0.48, 0.6, 0.66), ["O Isaías pesca de manhã, eu de tarde. Assim a gente não briga pelo peixe.", "Caranguejo grande na rede é sinal de naga perto. Recolho e vou embora."],
			["Hoje tá dando...", "Shhh, espanta o peixe.", "Mais um! Pequeno, mas é um."], [54.2, 75.3], 0.0, {"stay": true, "facing": 349.0}],
		"coast_fisher_c": ["Pescador Tonho", Color(0.55, 0.5, 0.42), ["Do lado de cá do farol o mar é mais manso. Do lado de lá, é das nagas.", "Isca de alga não presta. Isca de caranguejo presta, se você pegar o caranguejo antes."],
			["Xô, gaivota!", "A maré vira já, já.", "Peixe no balde!"], [38.1, 73.2], 0.0, {"stay": true, "facing": 356.4}],
		"coast_shell_a": ["Catadora Rosa", Color(0.78, 0.6, 0.5), ["Concha de caranguejo vira prato, colher e botão. O Tomás me ensinou.", "Não pise na areia molhada perto das pedras: é onde elas dormem."],
			["Mais uma concha...", "Essa tá inteira!", "Ai, belisca!"], [-70.0, 40.0], 3.0, {}],
		"coast_shell_b": ["Catador Zé", Color(0.6, 0.52, 0.42), ["Sem a Mãe das Marés, a praia é de quem chega cedo.", "Pérola pequena eu vendo. Pérola grande eu escondo."],
			["Maré baixa, cesta cheia!", "Pérola não, só concha...", "Bom dia, praia!"], [-10.0, 60.0], 3.0, {"if": "hx_pe_mother"}],
		"coast_walkers": ["Família Prado", Color(0.66, 0.5, 0.38), ["Vamos pro porto. A Governadora prometeu teto pra quem trabalhar.", "Os ginetes queimaram o celeiro. A gente salvou a carroça e a avó."],
			["Falta muito?", "Olha o farol, ali!", "Anda, anda, antes de escurecer."], [12.0, 1.0], [[12.0, 1.0], [35.0, 6.0], [60.0, 2.0], [88.0, 4.0], [99.0, 13.0], [88.0, 4.0], [60.0, 2.0], [35.0, 6.0]], {}],
		"coast_patrol_a": ["Patrulheiro Hugo", Color(0.6, 0.62, 0.7), ["Ronda da estrada do porto. Ginete solto não passa daqui.", "A Governadora mandou dois. Mandou certo."],
			["Estrada limpa.", "Olho no nordeste!", "Ronda!"], [14.0, 2.0], [[14.0, 2.0], [35.0, 6.0], [60.0, 2.0], [88.0, 4.0], [60.0, 2.0], [35.0, 6.0]], {"fighter": "guard_spearman"}],
		"coast_patrol_b": ["Besteira Lídia", Color(0.6, 0.62, 0.7), ["Virote no ginete, nunca no lobo. Lobo sem dono volta pra casa.", "Da estrada eu vejo o farol. Ele me vê também."],
			["Nada à vista.", "Virote pronto!", "Ronda!"], [88.0, 4.0], [[88.0, 4.0], [60.0, 2.0], [35.0, 6.0], [14.0, 2.0], [35.0, 6.0], [60.0, 2.0]], {"fighter": "guard_crossbow"}],
		"coast_farm_plow": ["Colono Ezequias", Color(0.62, 0.5, 0.34), ["Arar terra de lobo dá trabalho. Sai osso de todo canto.", "Nabo, cebola, abóbora. A Fátima quer flores. Vai ter flores."],
			["Ôa, ôa...", "Mais um sulco.", "Terra boa, essa."], [62.0, -46.0], [[62.0, -46.0], [76.0, -46.0], [76.0, -50.0], [62.0, -50.0]], {"if": Q_RIDERS}],
		"goblin_fisher_a": ["Bibo, o Pescador de Palafita", Color(0.5, 0.7, 0.4), ["Bibo pesca de cima da casa. Peixe sobe, Bibo desce a lança.", "Humano quer peixe? Bibo troca por coisa brilhante."],
			["Peixe! Peixe!", "Bibo viu primeiro!", "Hehehe."], [-92.0, 18.0], 2.0, {"if": Q_GOBLIN_BOSS, "model": "mob_goblin_lancer"}],
		"goblin_kid": ["Nhac", Color(0.55, 0.72, 0.42), ["Nhac nunca viu humano tão perto. Humano tem cheiro de sabão.", "Tum-Tum ensina Nhac a bater tambor. Sem guerra."],
			["Humano! Humano!", "Nhac corre mais!", "Bum, bum!"], [-88.0, 26.0], 4.0, {"if": Q_GOBLIN_BOSS, "model": "mob_goblin_lancer"}],
	},
	"dg_goblin": {
		"dgg_captive_a": ["Cativo Tadeu", Color(0.58, 0.52, 0.46), ["Eles nos pegaram na praia do Gaivota. Cavamos dia e noite atrás de pedra brilhante.", "O Agitador-Mor bate o tambor e os pequenos ficam loucos. Derrube o tambor."],
			["Mais pedra... mais pedra...", "Socorro! Aqui!", "Não olhe pra eles."], [-8.0, 22.0], [[-8.0, 22.0], [-18.0, 18.0], [-26.0, 12.0], [-18.0, 18.0]], {"unless": Q_GOBLIN_BOSS, "carry": "carry_rock"}],
		"dgg_captive_b": ["Cativa Celsa", Color(0.62, 0.55, 0.5), ["Cozinho pra eles. Eles comem tudo cru, mas querem que eu cozinhe. Goblin é assim.", "A saída é pelo norte. Eu sei. Eles sabem que eu sei."],
			["Mexe a panela...", "Só mais um pouco.", "Leve-nos daqui!"], [-34.0, -2.0], 1.0, {"unless": Q_GOBLIN_BOSS}],
		"dgg_captive_c": ["Cativo Abílio", Color(0.6, 0.5, 0.42), ["Ferreiro do Gaivota. Agora afio lança de goblin. Afio mal, de propósito.", "O salão do leste é dos orcs. Eles não deixam goblin entrar lá."],
			["Afio mal, afio mal...", "Psst! Aqui!", "Corrente pesada..."], [30.0, -16.0], 1.0, {"unless": Q_GOBLIN_BOSS}],
	},
	"field_steppe": {
		"steppe_vil_wheel": ["Rodeiro Fabrício", Color(0.6, 0.46, 0.32), ["Roda quebrada não espera a guerra acabar. Eu também não.", "Cada carroça desse anel é uma muralha. Cada roda, um portão."],
			["Toc, toc, toc...", "Raio novo, roda nova.", "Segura essa, menino!"], [-8.0, -7.0], 2.0, {}],
		"steppe_vil_cook": ["Cozinheira Benedita", Color(0.9, 0.76, 0.56), ["Ensopado de cabrito e capim de cinza. O capim é pra dar cor.", "Quem defende o vão come primeiro. Regra da caravana."],
			["Panela no fogo!", "Quem quer caldo?", "Sem lenha, sem comida!"], [10.0, 10.0], 2.0, {}],
		"steppe_vil_kid": ["Juju", Color(0.95, 0.7, 0.45), ["O Dinho deixou eu dar comida pro lobo dele. Ele lambeu minha mão inteira!", "Quando os trolls vêm, eu me escondo embaixo da carroça da Noêmia."],
			["Pega-pega!", "Eu vi um troll!", "Lobinho, lobinho!"], [-2.0, -6.0], 6.0, {}],
		"steppe_vil_washer": ["Lavadeira Sônia", Color(0.82, 0.8, 0.7), ["Água aqui vem do poço ou do céu. O céu anda mesquinho.", "Pano de Aldara, poeira de Kharzun. Nunca fica limpo."],
			["Poeira, sempre poeira...", "Mais um balde.", "Vento seca rápido, ao menos."], [-7.0, 9.0], 3.0, {}],
		"steppe_vil_clerk": ["Contadora Hilda", Color(0.7, 0.66, 0.8), ["Sal, pano, ferro, flecha. Anoto tudo que entra e tudo que a Horda leva.", "O Horácio manda. Eu conto. Quem conta, manda um pouco também."],
			["Doze sacos, treze barris...", "Isso não bate.", "Quem mexeu no meu livro?"], [4.0, -10.0], 2.0, {}],
		"steppe_caravan_a": ["Carroceiro Alcides", Color(0.62, 0.5, 0.36), ["Do passo da Costa até o Posto: meio dia, se o lobo deixar.", "Sal pra cá, ferro pra lá. A estrada é o que segura essa terra junta."],
			["Eia! Eia!", "Estrada ruim, carga boa.", "Mais um morro..."], [-15.0, 88.0], [[-15.0, 88.0], [-9.0, 82.0], [3.0, 70.0], [6.0, 60.0], [4.0, 48.0], [2.0, 32.0], [0.0, 14.0], [2.0, 32.0], [4.0, 48.0], [6.0, 60.0], [3.0, 70.0], [-9.0, 82.0]], {"carry": "cart_draft"}],
		"steppe_caravan_b": ["Carroceira Nena", Color(0.7, 0.52, 0.4), ["Meu pai puxava carroça em Aldara. Eu puxo em Kharzun. A carroça é a mesma.", "Ouviu tambor, para. Ouviu uivo, corre."],
			["Segura a carga!", "Falta pouco pro Posto.", "Ê, burro teimoso!"], [2.0, 30.0], [[2.0, 30.0], [4.0, 48.0], [6.0, 60.0], [3.0, 70.0], [-9.0, 82.0], [-15.0, 88.0], [-9.0, 82.0], [3.0, 70.0], [6.0, 60.0], [4.0, 48.0], [2.0, 32.0], [0.0, 14.0]], {"carry": "cart_draft"}],
		"steppe_caravan_guard": ["Escolta Rui", Color(0.6, 0.62, 0.7), ["Escolto a caravana da Costa até o Posto. Ida e volta, todo dia.", "Saqueador ataca a última carroça. Eu ando atrás."],
			["Caravana passando!", "Olho no capim!", "Mantenham a fila!"], [-9.0, 82.0], [[-9.0, 82.0], [3.0, 70.0], [6.0, 60.0], [4.0, 48.0], [2.0, 32.0], [4.0, 48.0], [6.0, 60.0], [3.0, 70.0], [-9.0, 82.0], [-15.0, 88.0]],
			{"fighter": "guard_spearman", "power": Balance.STEPPE_GUARD_POWER}],
		"steppe_vil_herder": ["Pastor Damião", Color(0.66, 0.58, 0.4), ["Cavalo de carroça precisa de capim. Capim bom só aqui, entre o Posto e o rio.", "Se os cavalos correm, eu corro atrás. Se correm pro rio, rezo."],
			["Ê, ê, cavalinho!", "Fica junto!", "Assobio... fiu-fiu!"], [-28.0, 22.0], 6.0, {}],
		"steppe_horse_a": ["Cavalo da Caravana", Color(0.55, 0.4, 0.28), ["(O cavalo bufa e volta a pastar.)", "(Ele mastiga capim de cinza com cara de quem já comeu coisa melhor.)"],
			[], [-25.0, 25.0], 5.0, {"model": "mob_horse"}],
		"steppe_horse_b": ["Égua Malhada", Color(0.75, 0.7, 0.62), ["(A égua sacode a crina e encosta o focinho na sua mão.)", "(Ela não liga para a guerra. Liga para o capim.)"],
			[], [-32.0, 18.0], 5.0, {"model": "mob_horse"}],
		"steppe_horse_c": ["Potro", Color(0.45, 0.32, 0.22), ["(O potro corre em volta da égua e para, curioso, olhando você.)"],
			[], [-29.0, 27.0], 6.0, {"model": "mob_horse"}],
		# rebanho do pastor (mob_kit quadruped "sheep"/"goat"): pasta ao lado dos cavalos da caravana
		"steppe_sheep_a": ["Ovelha", Color(0.94, 0.92, 0.86), ["(A ovelha mastiga devagar e olha através de você.)", "(Lã cheia de poeira de cinza. Ela não parece se importar.)"],
			[], [-34.0, 26.0], 4.0, {"model": "mob_sheep"}],
		"steppe_sheep_b": ["Ovelha Velha", Color(0.9, 0.88, 0.82), ["(Ela bale uma vez, rouca, e volta ao capim.)"],
			[], [-37.0, 21.0], 4.0, {"model": "mob_sheep"}],
		"steppe_sheep_c": ["Ovelha", Color(0.94, 0.92, 0.86), ["(A ovelha se afasta dois passos e continua pastando, de olho em você.)"],
			[], [-31.0, 30.0], 4.0, {"model": "mob_sheep"}],
		"steppe_goat_a": ["Cabra da Benedita", Color(0.8, 0.74, 0.64), ["(A cabra tenta comer a ponta do seu cinto.)", "(Ela encara você com a calma de quem já fugiu de troll.)"],
			[], [-24.0, 19.0], 5.0, {"model": "mob_goat"}],
		"steppe_goat_b": ["Cabrito", Color(0.84, 0.78, 0.68), ["(O cabrito dá uma cabeçada de leve no seu joelho e sai pulando.)"],
			[], [-27.0, 16.0], 6.0, {"model": "mob_goat"}],
		"deserter_vil_a": ["Desertor Mug", Color(0.5, 0.6, 0.42), ["Mug carregou estandarte de Ghar dez invernos. Estandarte pesa menos que vergonha.", "Humano olha torto pra Mug. Justo. Mug olhava torto pra humano."],
			["Hmpf.", "Mug afia machado. Só por costume.", "Fogo bom hoje."], [-40.0, -84.0], 3.0, {"unless": Q_DESERTERS_TURN, "model": "mob_orc_recruit"}],
		"deserter_vil_b": ["Desertora Shara", Color(0.52, 0.62, 0.44), ["Shara cozinha para quem largou a Horda. Panela grande, poucos dentes.", "Do leste vem um frio que não é inverno. Os velhos sabem. Os velhos fugiram primeiro."],
			["Come, come.", "Carne seca de novo...", "Shara ouve tambor longe."], [-33.0, -86.0], 2.0, {"unless": Q_DESERTERS_TURN, "model": "mob_orc_recruit"}],
		"deserter_vil_c": ["Pip, o Goblin Fugido", Color(0.55, 0.72, 0.4), ["Pip fugiu do Agitador. Agitador grita, Pip não gosta de grito.", "Orc grande dá comida pra Pip. Orc grande é bom. Às vezes."],
			["Pip não fez nada!", "Hehe, brilhante!", "Pip vigia, Pip vigia."], [-38.0, -78.0], 4.0, {"unless": Q_DESERTERS_TURN, "model": "mob_goblin_lancer"}],
		"deserter_wolf_a": ["Lobo de Montaria", Color(0.45, 0.42, 0.4), ["(O lobo rosna baixinho, depois boceja e deita de novo.)"],
			[], [-42.0, -74.0], 3.0, {"if": Q_DESERTERS_HELP, "model": "mob_wolf"}],
		"deserter_wolf_b": ["Loba Cinzenta", Color(0.55, 0.52, 0.5), ["(A loba fareja seu cinto. Você tinha carne seca. Tinha.)"],
			[], [-44.0, -78.0], 3.0, {"if": Q_DESERTERS_HELP, "model": "mob_wolf"}],
	},
	# Monte Kharzun: o Acampamento Avançado da Aurora (praça radial, enfermaria na tenda do oeste, bonecos de treino a oeste,
	# bigorna a leste) e a estrada das carroças até a garganta sul. Libertos (K1) e orcs rendidos (K4) entram por estágio.
	"field_kharzun": {
		"kh_drill_a": ["Recruta Tobias", Color(0.62, 0.62, 0.72), ["O sargento manda dar mil golpes no boneco. O boneco ainda não caiu.", "Nas Estepes eu era tropeiro. Aqui me deram lança e pressa."],
			["Um! Dois! Três!", "Escudo alto, escudo alto...", "Esse boneco tem cara de orc."], [-13.5, -2.5], [[-13.5, -2.5], [-14.5, -6.5]], {}],
		"kh_drill_b": ["Recruta Marta", Color(0.66, 0.6, 0.72), ["Lobo atroz pula no pescoço. O sargento diz: escudo antes do medo.", "Treino de manhã, ronda à tarde, carta pra casa de noite."],
			["Golpe, giro, golpe!", "De novo!", "Ai, meu ombro..."], [-15.5, -1.5], [[-15.5, -1.5], [-16.5, -4.0]], {}],
		"kh_drill_sergeant": ["Sargento Bráulio", Color(0.6, 0.6, 0.68), ["Recruta que treina não morre no portão. Recruta que reclama, às vezes.", "Assassino goblin vem pelas costas de quem cura. Por isso a gente olha pra trás."],
			["Mais firme, recruta!", "Isso é golpe ou aceno?", "Fileira! Agora!"], [-12.5, 0.5], 0.6, {}],
		"kh_wounded_a": ["Soldado Ferido Caio", Color(0.7, 0.62, 0.55), ["Uma salamandra cuspiu na minha perna. A Cecília diz que fico bom. A perna não tem tanta certeza.", "Não vá à Forja sem poção. Eu fui."],
			["Ai...", "Água, por favor.", "Já volto pra linha, já volto."], [-10.0, -15.8], 0.5, {}],
		"kh_wounded_b": ["Batedora Ferida Lena", Color(0.68, 0.6, 0.58), ["O Matador sumiu na fumaça e apareceu atrás do nosso clérigo. Eu me joguei na frente.", "Quando vir fumaça, proteja quem cura. Foi o que aprendi."],
			["Fumaça... olha a fumaça.", "Tô bem, tô bem.", "Cadê o clérigo?"], [-15.8, -16.6], 0.4, {}],
		"kh_smith_apprentice": ["Aprendiz Tião", Color(0.66, 0.5, 0.36), ["Carvão da montanha queima azul. O Galdino diz que é bom sinal.", "Afio dez lanças por dia. A montanha cega onze."],
			["Mais carvão!", "Fole, fole...", "Quente, quente!"], [12.5, -5.0], [[12.5, -5.0], [12.8, -9.5]], {"carry": "carry_sack"}],
		"kh_cook": ["Cozinheiro Josué", Color(0.88, 0.78, 0.58), ["Pão duro das Estepes e caldo de cabrito. Na montanha nada cresce, então tudo sobe de carroça.", "Braseiro aceso a noite toda: frio de montanha mata mais que orc."],
			["Caldo quente!", "Quem quer pão?", "Fila, fila!"], [-2.0, -6.5], 1.0, {}],
		"kh_carter_a": ["Carroceiro Severino", Color(0.62, 0.5, 0.36), ["Das Estepes até aqui é uma subida só. A carroça reclama, o burro reclama, eu reclamo.", "Flecha, pão e atadura. Volto com ferido e carta."],
			["Eia! Eia!", "Abre o portão!", "Carga das Estepes!"], [1.0, 16.0], [[1.0, 16.0], [0.5, 24.0], [3.0, 34.0], [4.0, 44.0], [0.0, 53.0], [-4.0, 63.0], [-2.0, 72.0], [3.0, 81.0], [0.5, 86.0], [3.0, 81.0], [-2.0, 72.0], [-4.0, 63.0], [0.0, 53.0], [4.0, 44.0], [3.0, 34.0], [0.5, 24.0]], {"carry": "cart"}],
		"kh_carter_b": ["Carroceira Zélia", Color(0.7, 0.52, 0.4), ["Lobo atroz não ataca carroça com escolta. Ataca a de trás. Eu vou na frente.", "Da garganta sul à paliçada: meio dia, se a cinza deixar."],
			["Segura a carga!", "Falta pouco pro acampamento.", "Cinza, sempre cinza..."], [0.5, 86.0], [[0.5, 86.0], [3.0, 81.0], [-2.0, 72.0], [-4.0, 63.0], [0.0, 53.0], [4.0, 44.0], [3.0, 34.0], [0.5, 24.0], [1.0, 16.0], [0.5, 24.0], [3.0, 34.0], [4.0, 44.0], [0.0, 53.0], [-4.0, 63.0], [-2.0, 72.0], [3.0, 81.0]], {"carry": "cart"}],
		"kh_carter_escort": ["Escolta Ademar", Color(0.6, 0.62, 0.7), ["Escolto as carroças da garganta sul até a paliçada. Ida e volta, todo dia.", "Ginete ataca a última carroça. Eu ando atrás."],
			["Carroça passando!", "Olho na encosta!", "Mantenham a fila!"], [0.5, 24.0], [[0.5, 24.0], [3.0, 34.0], [4.0, 44.0], [0.0, 53.0], [-4.0, 63.0], [-2.0, 72.0], [3.0, 81.0], [0.5, 86.0], [3.0, 81.0], [-2.0, 72.0], [-4.0, 63.0], [0.0, 53.0], [4.0, 44.0], [3.0, 34.0]],
			{"fighter": "guard_spearman", "power": Balance.KHARZUN_GUARD_POWER}],
		# K1 (Minas libertadas): anões e humanos soltos carregam o que salvaram, do posto dos libertos até a praça
		"kh_freed_carrier_a": ["Liberto Anão Nori", Color(0.6, 0.48, 0.38), ["Quinze anos carregando pedra para orc. Agora carrego para mim. Pesa menos.", "O posto dos libertos tem cama e sopa. A Aurora tem lança. Bom negócio."],
			["Pra praça!", "Sem corrente, sem capataz!", "Mais uma caixa."], [31.0, 55.0], [[31.0, 55.0], [33.0, 47.0], [23.0, 43.0], [12.0, 42.0], [4.0, 44.0], [3.0, 34.0], [0.5, 24.0], [1.0, 17.0], [0.5, 24.0], [3.0, 34.0], [4.0, 44.0], [12.0, 42.0], [23.0, 43.0], [33.0, 47.0]], {"if": "hx_mines", "carry": "carry_crate"}],
		"kh_freed_carrier_b": ["Liberta Joaquina", Color(0.66, 0.56, 0.48), ["Vim com a caravana de Aldara e fiquei na corrente. Volto com a próxima, se a montanha deixar.", "Carrego o que sobrou das Minas. Ferro é ferro, mesmo roubado."],
			["Ferro pro Thrain!", "Devagar, devagar...", "Liberdade cansa também."], [12.0, 42.0], [[12.0, 42.0], [4.0, 44.0], [3.0, 34.0], [0.5, 24.0], [1.0, 17.0], [0.5, 24.0], [3.0, 34.0], [4.0, 44.0], [12.0, 42.0], [23.0, 43.0], [33.0, 47.0], [23.0, 43.0]], {"if": "hx_mines", "carry": "carry_rock"}],
		"kh_freed_anvil": ["Fole Anão Bifur", Color(0.62, 0.48, 0.36), ["O Thrain bate, eu sopro o fole. Quinze anos de corrente e ainda sei o ritmo.", "Aço Anão não se apressa. Nem anão."],
			["Fole! Fole!", "Mais quente, mais quente.", "Hah! Esse ficou bom."], [6.0, -11.5], 0.8, {"if": "hx_mines"}],
		# K4 (Durgash caiu): orc rendido carrega sacos na praça
		"kh_orc_porter": ["Orc Rendido Ugluk", Color(0.5, 0.58, 0.42), ["Durgash caiu. Ugluk carrega saco. Saco não grita com Ugluk.", "Humano dá comida se Ugluk carrega. Durgash dava chicote."],
			["Saco pro humano.", "Ugluk carrega!", "Hmpf."], [-3.0, 10.5], [[-3.0, 10.5], [-1.5, 18.0], [4.0, 18.5], [3.5, 12.0]], {"if": "hx_warlord", "carry": "carry_sack", "model": "mob_orc_recruit"}],
	},
	# Lumeria (Ato III, GDD §10): Lúcidos carregando móveis em volta do sino abafado da praça do Bairro (anel de 6 m: fora dele há
	# bancas, caixotes e lampiões) e um que traz portas do portão oeste
	"city_lumeria": {
		"lum_mover_a": ["Lúcido Sebastião", Color(0.56, 0.6, 0.7), ["Cadeira, mesa, armário: tudo vira muro. A festa não entra pela porta de ninguém aqui.", "Durmo de dia, carrego de noite. Quando eles cantam mais alto, carrego mais rápido."],
			["Mais um armário para a porta!", "Segura aí, segura!", "Barricada não se faz sozinha."], [-69.0, 0.0], [[-69.0, 0.0, 6], [-70.1, 3.5], [-73.1, 5.7], [-76.9, 5.7], [-79.9, 3.5], [-81.0, 0.0, 6], [-79.9, -3.5], [-76.9, -5.7], [-73.1, -5.7], [-70.1, -3.5]], {"carry": "carry_crate", "flow": true}],
		"lum_mover_b": ["Lúcida Conceição", Color(0.62, 0.58, 0.66), ["Eu era costureira do Duque. Agora costuro saco de areia.", "Não olhe muito para as lanternas. Elas chamam."],
			["Areia para a porta norte!", "Cuidado com o pé!", "Ninguém dorme enquanto o muro não fecha."], [-69.3, -1.9], [[-69.3, -1.9, 6], [-71.5, -4.9], [-75.0, -6.0], [-78.5, -4.9], [-80.7, -1.9], [-80.7, 1.9, 6], [-78.5, 4.9], [-75.0, 6.0], [-71.5, 4.9], [-69.3, 1.9]], {"carry": "carry_sack", "flow": true}],
		"lum_mover_c": ["Lúcido Fausto", Color(0.5, 0.56, 0.62), ["Trouxe a porta da minha casa. Minha casa não precisa mais de porta.", "Do portão oeste se vê a montanha. Às vezes dá vontade de voltar."],
			["Porta nova para o muro!", "Mais madeira!", "Quase lá."], [-93.22, 3.21], [[-93.22, 3.21, 5], [-88.6, 0.0], [-81.6, 0.0, 5], [-88.6, 0.0]], {"carry": "carry_log"}],
		# L4 Manhã em Lumeria (WP12, GDD §2.3): varredores tirando o confete da praça do Bairro e da rua do portão oeste
		"lum_sweeper_a": ["Varredora Firmina", Color(0.7, 0.68, 0.62), ["Confete de quarenta anos. Embaixo dele ainda tem a calçada que meu avô assentou.", "O sino calou e eu dormi doze horas. Doze!"],
			["Olha a vassoura!", "Mais um monte de fita.", "Bom dia, bom dia!"], [-70.1, -3.5], [[-70.1, -3.5, 8], [-73.1, -5.7], [-76.9, -5.7], [-79.9, -3.5, 8], [-81.0, 0.0], [-79.9, 3.5, 8], [-76.9, 5.7], [-73.1, 5.7], [-70.1, 3.5, 8], [-69.0, 0.0]], {"if": "hx3_veil", "flow": true}],
		"lum_sweeper_b": ["Varredor Otílio", Color(0.64, 0.66, 0.7), ["Varro até o portão oeste e volto. Amanhã varro até o portão norte.", "Achei uma máscara no confete. Joguei no fogo. Não quero nem saber."],
			["Licença, licença!", "Montinho de confete passando.", "A manhã chegou, gente!"], [-81.6, 0.0], [[-81.6, 0.0, 8], [-88.6, 0.0], [-93.22, 3.21, 8], [-88.6, 0.0]], {"if": "hx3_veil", "carry": "carry_sack"}],
	},
	# Vinhas do Perfume (L2 Vindima, living_hint do JSON): vinhateiros libertos colhem nos terraços depois das Adegas
	"field_perfume": {
		"freed_vintner_a": ["Vinhateiro Liberto Joaquim", Color(0.56, 0.44, 0.58), ["Colher sem beber. Faz quarenta anos que eu não fazia isso.", "A uva ainda canta. Mas canta baixinho agora."],
			["Uva madura!", "Mais uma caixa!", "Para a Quinta!"], [-66.0, 12.0], [[-66.0, 12.0, 6], [-58.0, 24.0], [-62.0, 36.0, 6], [-68.0, 8.0]], {"carry": "carry_crate", "if": "hx3_cellars"}],
		"freed_vintner_b": ["Vinhateira Liberta Rosa", Color(0.6, 0.48, 0.56), ["As adegas estão quietas. Dá para ouvir o vento nas vinhas de novo.", "Bento chorou quando viu a gente colhendo."],
			["Saco cheio!", "Os terraços voltaram a ser nossos.", "Cuidado com os galgos!"], [-54.0, -10.0], [[-54.0, -10.0, 6], [-64.0, -20.0], [-72.0, 1.0, 6]], {"carry": "carry_sack", "if": "hx3_cellars"}],
		"freed_vintner_c": ["Vinhateiro Liberto Caetano", Color(0.52, 0.46, 0.6), ["Do outro lado do riacho as vinhas são as mais velhas. E as mais teimosas.", "Vinho claro. É isso que a gente vai fazer agora."],
			["Caixa para o santuário!", "Mais um terraço limpo.", "Uva sem perfume, enfim."], [74.0, 26.0], [[74.0, 26.0, 6], [80.0, 38.0], [70.0, 46.0, 6]], {"carry": "carry_crate", "if": "hx3_cellars"}],
	},
}

## Acampamentos da Horda (fort_trolls/fire/war): cativos que carregam antes da retomada; a vida da Aurora depois.
## Mesmo formato de LIVING_NPCS; `pre` vale `unless` a quest do acampamento e `post` vale `if` (FORT_DEFS).
## Fortes do Ato I (WP6, dawn-band-refactor §6): cativos trabalham nos "lugares do mal" do lote das trevas (Covil: carne ao
## monte de carniça; Ossos: lustram a armadura negra; Torre: quebram gelo negro) e, retomado, sapador na bancada, cozinha no
## fogo, ferido na enfermaria e 2 sentinelas (pontos do dawn_dress.fort, girados pelo `turn` do JSON). Cidadela: depois do
## Lich, procissão de sacerdotisas ao trono e a carroça da Intendência. Teto: FORT_LIFE_MAX por estado (há check).
const FORT_LIFE_MAX := 6
const FORT_LIFE := {
	"fort_ghoul": {
		"pre": {"captive_a": ["Cativo Rui", Color(0.6, 0.55, 0.48), ["Carne pro monte. O Gigante conta os pedaços, juro que conta.", "Carrego de olho fechado. Se abrir, reconheço alguém."], ["Mais um saco...", "Não olha, não olha.", "Me tirem daqui!"], [-8.0, 4.0], [[-8.0, 4.0, 4], [-15.0, 8.0, 4], [-8.0, 4.0, 4], [-15.0, -2.0, 4]], {"carry": "carry_sack"}],
			"captive_b": ["Cativa Celina", Color(0.66, 0.56, 0.5), ["Do monte do pátio pro monte do fundo. As larvas seguem o cheiro.", "A Irmã Vânia reza baixinho. Eu carrego e escuto."], ["Pesado...", "Ele está acordando?", "Socorro..."], [-22.0, 12.0], [[-22.0, 12.0, 4], [-35.0, 13.0, 4]], {"carry": "carry_sack"}]},
		"post": {"sapper": ["Sapador Ulisses", Color(0.7, 0.6, 0.45), ["Desmonto o monte de carniça e queimo longe da água. Depois, bancada nova no lugar.", "Cal e fogo. É o que limpa um covil."], ["Cal aqui!", "Mais uma carrada pro fogo.", "Um monte a menos."], [-15.0, 8.0], [[-15.0, 8.0, 6], [-20.0, 4.0], [-28.0, 4.0], [-34.0, 12.0, 6], [-28.0, 4.0], [-20.0, 4.0]], {}],
			"cook": ["Cozinheira Benta", Color(0.88, 0.76, 0.56), ["Sopa de feijão e pão quente. Cheiro bom, enfim, nesse pátio.", "Primeiro comem os que foram presos. Depois os soldados."], ["Sopa quente!", "Fila, fila!", "Tem pão!"], [-21.5, -8.5], 2.0, {}],
			"wounded": ["Soldado Ferido Abel", Color(0.6, 0.6, 0.7), ["Mordida de lobo podre. A Irmã diz que a febre passa.", "Fingi de morto do lado do Breno. Agora a gente ri disso."], ["Ai, a perna...", "Já passa.", "Viva a Aurora!"], [-11.0, 14.0], 1.0, {}],
			"watch_a": ["Sentinela Rocha", Color(0.62, 0.62, 0.72), ["Ronda do Covil. Nada se mexe no monte, nem larva.", "Os lobos podres ainda farejam a estrada do pântano."], ["Covil seguro!", "Olho no pântano!", "Ronda!"], [-8.0, 0.0], [[-8.0, 0.0], [-12.0, 12.0], [-20.0, 20.0], [-34.0, 20.0], [-48.0, 10.0], [-50.0, 0.0], [-48.0, -10.0], [-34.0, -20.0], [-20.0, -16.0], [-10.0, -10.0]], {"fighter": "guard_spearman"}],
			"watch_b": ["Sentinela Ivone", Color(0.62, 0.62, 0.72), ["Do portão eu vejo a estrada do Bastião. Os reforços sobem por ela.", "Virote bento: o morto não levanta duas vezes."], ["Portão firme!", "Virote pronto!", "Ronda!"], [-6.0, 4.0], [[-6.0, 4.0], [-6.0, -4.0], [-14.0, -8.0], [-6.0, -4.0]], {"fighter": "guard_crossbow"}]},
	},
	"fort_bones": {
		"pre": {"captive_a": ["Cativo Brás", Color(0.6, 0.55, 0.48), ["Lustro armadura negra. Vorhag quer ver a cara dele em cada peitoral.", "Se ficar fosca, o cavaleiro de osso me bate com a manopla."], ["Esfrega, esfrega...", "Brilha, maldita.", "Me tirem daqui!"], [-12.0, -15.5], [[-12.0, -15.5, 6], [-8.0, -15.5, 6]], {}],
			"captive_b": ["Cativa Noêmia", Color(0.66, 0.56, 0.5), ["Óleo e pano. Óleo e pano. Até a mão esquecer que é mão.", "A Escriba Tereza conta os dias riscando a parede."], ["Óleo, pano...", "Ele está olhando.", "Por favor..."], [-2.0, -15.5], [[-2.0, -15.5, 6], [2.0, -15.5, 6]], {}]},
		"post": {"sapper": ["Sapadora Marta", Color(0.7, 0.6, 0.45), ["Desmonto os cavaletes das armaduras negras. Ferro bom vai pra Armeira Glória.", "O osso vira cal. O ferro vira ferradura."], ["Mais uma peça!", "Ferro pra forja!", "Um cavalete a menos."], [-8.0, -15.0], [[-8.0, -15.0, 6], [-4.0, -20.0], [-4.0, -28.0], [-12.0, -34.0, 6], [-4.0, -28.0], [-4.0, -20.0]], {}],
			"cook": ["Cozinheiro Tadeu", Color(0.88, 0.76, 0.56), ["Ensopado de cevada. Nessa fortaleza ninguém comia havia um século.", "Coma devagar. Ninguém vai tirar o prato de você."], ["Ensopado!", "Prato quente!", "Sobrou pra você."], [8.5, -21.5], 2.0, {}],
			"wounded": ["Escudeira Ferida Lara", Color(0.6, 0.6, 0.7), ["Espada de cavaleiro morto corta frio. A ferida fica gelada.", "Sir Malcom me ensinou: escudo alto, pés firmes. Funcionou quase sempre."], ["Ai...", "Já tô de pé!", "Pela Aurora!"], [-16.0, -11.0], 1.0, {}],
			"watch_a": ["Sentinela Prado", Color(0.62, 0.62, 0.72), ["Ronda dos Ossos. Cripta fechada, tumba lacrada.", "Se um osso estalar de noite, eu grito."], ["Ossos quietos!", "Olho na cripta!", "Ronda!"], [0.0, -8.0], [[0.0, -8.0], [-12.0, -12.0], [-20.0, -20.0], [-20.0, -34.0], [-10.0, -48.0], [0.0, -50.0], [10.0, -48.0], [20.0, -34.0], [16.0, -20.0], [10.0, -10.0]], {"fighter": "guard_spearman"}],
			"watch_b": ["Sentinela Júlia", Color(0.62, 0.62, 0.72), ["Do portão vejo a estrada do norte. Nada sobe sem eu ver.", "Arqueiro de osso mira em quem fica parado. Eu não fico."], ["Portão firme!", "Nada à vista.", "Ronda!"], [-4.0, -6.0], [[-4.0, -6.0], [4.0, -6.0], [8.0, -14.0], [4.0, -6.0]], {"fighter": "guard_crossbow"}]},
	},
	"fort_frost": {
		"pre": {"captive_a": ["Cativo Teodoro", Color(0.6, 0.55, 0.48), ["Quebro gelo negro e carrego pro portão. O Mago quer o pátio limpo pros rituais.", "O gelo canta quando quebra. Não gosto da música."], ["Gelo, mais gelo...", "Minhas mãos...", "Socorro!"], [10.0, 14.0], [[10.0, 14.0, 5], [4.0, 8.0], [-2.0, 14.0, 5], [4.0, 8.0]], {"carry": "carry_rock"}],
			"captive_b": ["Cativa Rosa", Color(0.66, 0.56, 0.5), ["Pedra de gelo pra lá, pedra de gelo pra cá. O frio não sai do osso.", "O Mago Aurélio diz que o gelo derrete quando o mestre cair."], ["Frio, frio...", "Ele está vendo.", "Só mais uma."], [12.0, 22.0], [[12.0, 22.0, 5], [14.0, 35.0, 5]], {"carry": "carry_rock"}]},
		"post": {"sapper": ["Sapador Edu", Color(0.7, 0.6, 0.45), ["Derreto o gelo negro com brasa e sal. Embaixo tinha pedra boa.", "O banco do sapador fica onde o gelo cantava. Agora só canta o martelo."], ["Brasa no gelo!", "Mais sal!", "Um bloco a menos."], [8.0, 15.0], [[8.0, 15.0, 6], [4.0, 20.0], [4.0, 28.0], [12.0, 34.0, 6], [4.0, 28.0], [4.0, 20.0]], {}],
			"cook": ["Cozinheira Zuleica", Color(0.88, 0.76, 0.56), ["Caldo bem quente. Na Torre, é o melhor remédio.", "Esquenta as mãos no fogo antes de pegar a tigela."], ["Caldo quente!", "Venha, venha!", "Ninguém passa frio."], [-8.5, 21.5], 2.0, {}],
			"wounded": ["Guarda Ferido Nuno", Color(0.6, 0.6, 0.7), ["Fiquei perto da torre quando o gelo cantou. Eu avisei os outros.", "Os dedos voltam a mexer. Devagar."], ["Frio...", "Tô melhorando.", "Viva a Aurora!"], [16.0, 11.0], 1.0, {}],
			"watch_a": ["Sentinela Brito", Color(0.62, 0.62, 0.72), ["Ronda da Torre. Espectro que volta, encontra lança.", "O chão ainda estala de manhã. É só gelo velho."], ["Torre segura!", "Olho no gelo!", "Ronda!"], [0.0, 8.0], [[0.0, 8.0], [12.0, 12.0], [20.0, 20.0], [20.0, 34.0], [10.0, 48.0], [0.0, 50.0], [-10.0, 48.0], [-20.0, 34.0], [-16.0, 20.0], [-10.0, 10.0]], {"fighter": "guard_spearman"}],
			"watch_b": ["Sentinela Olga", Color(0.62, 0.62, 0.72), ["Do portão vejo a estrada do sul. O Bastião manda brasa a cada dia.", "Virote não congela. Eu testei."], ["Portão firme!", "Virote pronto!", "Ronda!"], [4.0, 6.0], [[4.0, 6.0], [-4.0, 6.0], [-8.0, 14.0], [-4.0, 6.0]], {"fighter": "guard_crossbow"}]},
	},
	"lich_citadel": {
		"pre": {},
		"post": {"priestess_a": ["Sacerdotisa Aurenha", Color(0.97, 0.93, 0.78), ["Levamos luz ao trono vazio. Cada vela é um nome que ele roubou.", "A Alta Sacerdotisa Lyria pediu: devagar, sem pressa. A noite já não corre atrás."], ["Luz ao trono.", "Um nome, uma vela.", "Devagar..."], [-4.2, 1.6], [[-4.2, 1.6, 6], [4.2, -6.9], [12.9, -16.6, 6], [4.2, -6.9]], {"flow": true}],
			"priestess_b": ["Sacerdotisa Celeste", Color(0.95, 0.9, 0.74), ["As almas presas saíram com o primeiro sol. Agora rezamos pelas que não acharam o caminho.", "Siga a procissão se quiser. Ninguém canta alto aqui."], ["Que a Luz guie.", "Silêncio no estrado.", "Pelos que ficaram."], [-4.0, 4.5], [[-4.0, 4.5, 6], [5.4, -5.9], [14.1, -15.6, 6], [5.4, -5.9]], {"flow": true}],
			"priestess_c": ["Noviça Íris", Color(0.98, 0.95, 0.84), ["Carrego as flores. Brancas pelos mortos, douradas pela Aurora.", "Nunca tinha visto o trono. É só uma cadeira, no fim."], ["Flores ao trono.", "Com licença.", "Que bonito, as velas."], [-1.2, 4.3], [[-1.2, 4.3, 6], [6.5, -4.9], [15.2, -14.6, 6], [6.5, -4.9]], {"flow": true}],
			"quartermaster": ["Carroceiro da Intendência Joca", Color(0.72, 0.6, 0.44), ["A Intendente Clara manda e eu puxo. Pão, pano e prego pra cidade nova.", "Da carroça ao estrado e de volta. A carroça conhece o caminho melhor que eu."], ["Carga da Intendência!", "Abram caminho!", "Pão pra cidade!"], [-1.5, -15.5], [[-1.5, -15.5, 8], [5.2, -8.8], [10.6, -14.7, 4], [5.2, -8.8]], {"carry": "cart"}]},
	},
	"fort_trolls": {
		"pre": {"captive_a": ["Cativo Lauro", Color(0.6, 0.55, 0.48), ["Pedra pra cá, pedra pra lá. O Rei-da-Rocha quer um trono maior.", "Troll não dorme. Só fecha os olhos e escuta."], ["Mais pedra...", "Me tirem daqui!", "Calado, calado..."], [-16.0, 4.0], [[-16.0, 4.0], [-20.0, -2.0], [-28.0, -4.0], [-20.0, -2.0]], {"carry": "carry_rock"}],
			"captive_b": ["Cativa Odete", Color(0.66, 0.56, 0.5), ["Eles nos fazem rolar as pedras até a boca da caverna. O grandão empilha.", "O fogo das tochas espanta os pequenos. Pena que eles apagam."], ["Ai, minhas mãos.", "Ele está olhando...", "Mais uma, só mais uma."], [-14.0, 6.0], [[-14.0, 6.0], [-8.0, 2.0], [-14.0, -2.0], [-8.0, 2.0]], {}]},
		"post": {"sapper": ["Sapadora Joana", Color(0.7, 0.6, 0.45), ["Desmonto o trono de pedra do Rei. Vira muro no Posto, pedra por pedra.", "Cuidado onde pisa: troll esconde osso até debaixo da terra."], ["Martelo e cunha!", "Essa pedra é minha.", "Um trono a menos."], [-14.0, 4.0], [[-14.0, 4.0], [-26.0, 4.0], [-26.0, -6.0], [-14.0, -4.0]], {}],
			"cook": ["Cozinheiro Dimas", Color(0.88, 0.76, 0.56), ["Caldo de raiz e pão duro. Na Toca, é banquete.", "O primeiro prato é dos que ficaram presos aqui. Depois, os soldados."], ["Caldo quente!", "Fila, fila!", "Tem mais pão ali."], [-18.0, -4.0], 2.0, {}],
			"wounded": ["Soldado Ferido Neto", Color(0.6, 0.6, 0.7), ["Uma pedra de trollzinho na cabeça. Pequeno, mas mira bem.", "A Dalva amolou minha espada com pedra de troll. Agora ela corta até vergonha."], ["Ai, a cabeça...", "Tô bem, tô bem.", "Viva a Aurora!"], [-8.0, -12.0], 1.0, {}],
			"watch_a": ["Sentinela Barros", Color(0.62, 0.62, 0.72), ["Ronda da Toca. Troll que volta, encontra lança.", "Os do Cemitério dos Mamutes farejam a gente. Que farejem."], ["Toca segura!", "Olho na caverna!", "Ronda!"], [-6.0, 4.0], [[-6.0, 4.0], [-20.0, 4.0], [-34.0, 4.0], [-20.0, 4.0]], {"fighter": "guard_spearman"}],
			"watch_b": ["Sentinela Vilma", Color(0.62, 0.62, 0.72), ["Do alto da pedra se vê a ponte da fenda. Ninguém cruza sem eu ver.", "Fogo nas tochas, sempre. Troll odeia."], ["Nada na ponte.", "Tocha acesa!", "Ronda!"], [-8.0, -2.0], [[-8.0, -2.0], [-22.0, -2.0], [-34.0, -2.0], [-22.0, -2.0]], {"fighter": "guard_crossbow"}]},
	},
	"fort_fire": {
		"pre": {"captive_a": ["Cativo Hélio", Color(0.6, 0.55, 0.48), ["Eu carrego o carvão dos braseiros. Eles acendem as flechas no fogo que eu carrego.", "O Mestre Besteiro treina mira nas carroças. Às vezes, em nós."], ["Carvão, mais carvão...", "Queima! Queima a mão!", "Não atirem!"], [20.0, -4.0], [[20.0, -4.0], [14.0, 6.0], [10.0, 14.0], [14.0, 6.0]], {"carry": "carry_sack"}],
			"captive_b": ["Cativa Dora", Color(0.66, 0.56, 0.5), ["Emplumo flecha pra orc. Pena de corvo, cola de osso.", "Se eu emplumar torto, a flecha erra. Eu emplumo torto."], ["Pena, cola, pena...", "Torto, bem torto.", "Socorro..."], [24.0, -2.0], 1.5, {}]},
		"post": {"sapper": ["Sapador Ivo", Color(0.7, 0.6, 0.45), ["Apago braseiro por braseiro. Carvão bom vai pro ferreiro.", "Cinza da Paliçada vai adubar a horta do Posto."], ["Água no braseiro!", "Cinza pra todo lado...", "Um fogo a menos."], [6.0, 10.0], [[6.0, 10.0], [16.0, 14.0], [22.0, 6.0], [14.0, 8.0]], {}],
			"cook": ["Cozinheira Lena", Color(0.88, 0.76, 0.56), ["Assado no braseiro dos orcs. Ironia tem gosto bom.", "Coma antes que esfrie. Aqui nada esfria, na verdade."], ["Assado na brasa!", "Prato quente!", "Sobrou pra você."], [4.0, 14.0], 2.0, {}],
			"wounded": ["Arqueira Ferida Cida", Color(0.6, 0.6, 0.7), ["Flecha de fogo no braço. Queima duas vezes: quando entra e quando tira.", "O Simão disse que eu mirei melhor que ele. Ele mente bem."], ["Arde...", "Já, já eu volto.", "Saia do círculo!"], [8.0, 20.0], 1.0, {}],
			"watch_a": ["Sentinela Couto", Color(0.62, 0.62, 0.72), ["Ronda da Paliçada. Da torre deles a estrada do sudeste é nossa.", "As flechas de fogo que sobraram, eu guardo pra Horda."], ["Paliçada segura!", "Olho na estrada!", "Ronda!"], [8.0, 8.0], [[8.0, 8.0], [24.0, 6.0], [40.0, 10.0], [24.0, 6.0]], {"fighter": "guard_spearman"}],
			"watch_b": ["Sentinela Rosa", Color(0.62, 0.62, 0.72), ["Virote frio vale mais que flecha de fogo. Não espalha, mas acerta.", "Daqui eu vejo a fumaça das Estepes."], ["Nada à vista.", "Virote pronto!", "Ronda!"], [8.0, 14.0], [[8.0, 14.0], [12.0, 32.0], [28.0, 33.0], [12.0, 32.0]], {"fighter": "guard_crossbow"}]},
	},
	"fort_war": {
		"pre": {"captive_a": ["Cativo Mauro", Color(0.6, 0.55, 0.48), ["Ghar faz a gente varrer a arena antes da luta. Depois, a gente varre a gente.", "Os Agitadores batem o tambor e os orcs gritam. Ninguém dorme no Arraial."], ["Varre, varre...", "Não quero lutar!", "Shhh, o tambor."], [6.0, -20.0], [[6.0, -20.0], [4.0, -12.0], [12.0, -8.0], [4.0, -12.0]], {}],
			"captive_b": ["Cativa Inês", Color(0.66, 0.56, 0.5), ["Remendo couro de lobo pros ginetes. A agulha é de osso. De quem, eu não pergunto.", "A tenda vermelha tem cheiro de ferro. Ghar dorme de armadura."], ["Agulha, linha...", "Socorro!", "Ele vem aí."], [7.0, -25.0], 1.5, {}]},
		"post": {"sapper": ["Sapador Tonho", Color(0.7, 0.6, 0.45), ["Desmonto a arena do Ghar. Madeira boa, sangue velho.", "A tenda vermelha virou enfermaria. Ghar odiaria. Por isso ficou bonito."], ["Tábua solta!", "Mais um poste...", "Arena fechada!"], [16.0, -10.0], [[16.0, -10.0], [30.0, -10.0], [34.0, -18.0], [20.0, -18.0]], {}],
			"cook": ["Cozinheiro Gaspar", Color(0.88, 0.76, 0.56), ["Os orcs deixaram um caldeirão do tamanho de um barco. Cabe o Arraial inteiro.", "Carne de javali da estepe. Ou de algo parecido."], ["Caldeirão cheio!", "Venha, venha!", "Ninguém fica com fome."], [20.0, 2.0], 2.0, {}],
			"wounded": ["Escudeiro Ferido Téo", Color(0.6, 0.6, 0.7), ["O Capitão Otávio me carregou nas costas na retomada. Agora eu carrego o escudo dele.", "Ghar bate como uma porta caindo. Eu sei. Fui a porta."], ["Ai...", "Já tô de pé!", "Pela Aurora!"], [14.0, 6.0], 1.0, {}],
			"watch_a": ["Sentinela Prates", Color(0.62, 0.62, 0.72), ["Ronda do Arraial. O passo da montanha está logo ali, e lá a Horda junta força.", "Tambor longe? É vento. Tambor perto? Grite."], ["Arraial seguro!", "Olho no passo!", "Ronda!"], [6.0, -4.0], [[6.0, -4.0], [16.0, -14.0], [36.0, -12.0], [16.0, -14.0]], {"fighter": "guard_knight"}],
			"watch_b": ["Sentinela Duda", Color(0.62, 0.62, 0.72), ["Do lado de cá a estrada desce pras Estepes. Os reforços vêm por ela.", "Ghar caiu, mas o Grão-Senhor não."], ["Nada no passo.", "Reforços na estrada!", "Ronda!"], [6.0, 0.0], [[6.0, 0.0], [22.0, 0.0], [40.0, 0.0], [22.0, 0.0]], {"fighter": "guard_spearman"}]},
	},
}

## Rondas de monstro que não vêm do JSON (Blender): mapa -> [[monstro, x, z, raio, quantos, respawn, rota [[x, z]...], unless, (extras)]].
## Extras `{"horn": true}` = batedores do Cerco Vivo: em luta há Balance.SIEGE_HORN_DELAY s tocam a trompa (SiegeSystem).
## Bando pequeno que anda entre salões/postos: o lugar não fica parado esperando o jogador.
const MOB_PATROLS := {
	# Porto: batedores ginetes na estrada da Costa e na trilha da garganta (até o Acampamento dos Ginetes cair)
	"city_port": [["wolf_rider", -62.0, -16.0, 3.0, 2, 45.0, [[-62.0, -16.0], [-70.0, -24.0], [-62.0, -16.0], [-50.0, -40.0], [-24.0, -52.0], [-50.0, -40.0]], Q_RIDERS, {"horn": true}],
		["wolf_rider", 50.0, -34.0, 3.0, 2, 45.0, [[50.0, -34.0], [56.0, -10.0], [50.0, -34.0], [30.0, -52.0]], Q_RIDERS, {"horn": true}]],
	"dg_goblin": [["goblin_lancer", 0.0, 25.0, 3.0, 2, 30.0, [[0.0, 25.0], [-19.0, 18.0], [-36.0, -2.0], [-18.0, -2.0], [1.0, -2.0], [-18.0, -2.0], [-36.0, -2.0], [-19.0, 18.0]], ""]],
	"fort_trolls": [["troll_whelp", 26.0, 3.0, 3.0, 2, 30.0, [[26.0, 3.0], [36.0, -11.0], [53.0, -14.0], [64.0, -4.0], [53.0, -14.0], [36.0, -11.0]], Q_FORT_TROLLS]],
	"fort_fire": [["orc_archer", -36.0, -20.0, 3.0, 2, 30.0, [[-36.0, -20.0], [-31.0, -10.0], [-17.0, -11.0], [-5.0, -8.0], [-17.0, -11.0], [-31.0, -10.0]], Q_FORT_FIRE]],
	# Posto dos Caçadores: linces batedores com trompa na estrada da garganta e na trilha das teias (até o Rei cair)
	"field_forest": [["elf_lynx", 2.0, -66.0, 3.0, 2, 60.0, [[2.0, -66.0], [8.0, -80.0], [2.0, -66.0], [-8.0, -46.0]], Q_ELF_KING, {"horn": true}],
		["elf_lynx", -40.0, -72.0, 3.0, 2, 60.0, [[-40.0, -72.0], [-48.0, -58.0], [-22.0, -54.0], [-48.0, -58.0]], Q_ELF_KING, {"horn": true}]],
	# Bastião: batedores com trompa nas estradas dos três fronts (somem com o forte do lado; bastiao-cerco-vivo R9)
	"field_ruins": [["rot_wolf", -74.0, -20.0, 3.0, 2, 60.0, [[-74.0, -20.0], [-66.0, -8.0], [-74.0, 14.0], [-66.0, -8.0]], "dw_ghoul_boss", {"horn": true}],
		["skeleton", -14.0, -72.0, 3.0, 2, 60.0, [[-14.0, -72.0], [-6.0, -64.0], [2.0, -72.0], [-6.0, -64.0]], "dw_bones_boss", {"horn": true}],
		["tower_bat", 14.0, 74.0, 3.0, 2, 60.0, [[14.0, 74.0], [4.0, 66.0], [-14.0, 76.0], [4.0, 66.0]], "dw_frost_boss", {"horn": true}]],
	"fort_war": [["orc_warrior", -39.0, 20.0, 3.0, 2, 30.0, [[-39.0, 20.0], [-35.0, 8.0], [-21.0, 8.0], [-7.0, 7.0], [-21.0, 8.0], [-35.0, 8.0]], Q_FORT_WAR]],
	# Ato III (patrol_hint dos JSON): Ronda do Festim pelas ruas do anel leste de Lumeria (some em L3b, GDD §5) e a matilha de
	# Galgos que corre os terraços do Perfume
	"city_lumeria": [["masked_reveler", 15.5, -62.0, 3.0, 3, 24.0, [[15.5, -62.0], [24.2, -58.0], [31.6, -51.4], [38.0, -43.0], [43.2, -34.3], [47.7, -25.5], [50.8, -16.2],
		[51.0, 6.5], [54.7, 15.4], [54.7, 25.6], [52.3, 35.3], [47.1, 43.8], [40.0, 51.0], [31.7, 57.4], [22.0, 61.5]], "hx3_veil_open"]],
	"field_perfume": [["silk_hound", -70.0, 4.0, 3.0, 3, 26.0, [[-70.0, 4.0], [-73.9, -6.0], [-76.1, -15.7], [-74.8, -25.8], [-69.5, -33.9], [-62.0, -39.0], [-52.8, -36.6],
		[-43.2, -36.3], [-33.7, -38.2], [-24.0, -41.0], [-14.6, -44.6], [-5.1, -48.7]], ""]],
}

## Falas soltas (barks) de NPCs que já existiam: id -> falas curtas que aparecem sobre a cabeça quando o jogador passa.
const BARKS := {
	# Monte Kharzun: serviços e gente do acampamento (os de estágio só aparecem quando o estágio chega)
	"kharzun_commander": ["Ninguém sai sozinho!", "Minas, Canil, Forja. Nessa ordem.", "A montanha é nossa até o pico."],
	"kharzun_smith": ["Bigorna livre!", "Lâmina cega? Traz aqui.", "Carvão de montanha, fogo bom."],
	"kharzun_alchemist": ["Poção antes da trilha!", "Antídoto pro veneno goblin!", "Não toque na retorta."],
	"kharzun_merchant": ["Atadura, poção, flecha!", "Carroça nova chegou!", "Preço de linha de frente."],
	"kharzun_storage": ["Baú seguro aqui.", "Guardo tudo, até brasa.", "Próximo!"],
	"masters_herald": ["Os mestres observam.", "No 45 eu te espero.", "Ascender é só o começo."],
	"dwarf_smith": ["Aço Anão não perdoa pressa.", "Lendário 40? Traga aqui.", "Clang! Clang! Hah!"],
	"kharzun_arms_merchant": ["Machado ainda quente!", "Arma de 40, da Forja!", "A Horda pagava pior."],
	"kharzun_wolf_keeper": ["Quieto, lobo.", "Sela firme, escudo alto.", "Ele escolheu você."],
	"kharzun_siege_engineer": ["Catapulta pronta!", "Mais pedra morro acima!", "Mira na muralha de cima!"],
	"kharzun_orc_surrendered_a": ["Gorbag carrega caixa.", "Machado? Gorbag largou.", "Hmpf."],
	"kharzun_orc_surrendered_b": ["Fogos a leste...", "A montanha está quieta.", "Shagra observa."],
	"mine_slave_a": ["Corrente pesada...", "Psst! Tire o capataz!", "Mais pedra, mais pedra."],
	"mine_slave_b": ["Socorro! Aqui!", "O tambor de novo não...", "Leve-nos daqui!"],
	"mine_slave_c": ["Inscrição antiga ali...", "Silêncio, o capataz!", "Bato devagar, de propósito."],
	"forge_dwarf_a": ["A Forja é nossa!", "Brasa! Pinça, pinça!", "Fogo bom, vizinho ruim."],
	"forge_dwarf_b": ["Martelo pra cada clã!", "Lava no canal, cuidado!", "Bigorna de basalto!"],
	"port_governor": ["Mais estacas no norte!", "Porto Esperança não cai.", "Alguém viu o Bruno?"],
	"port_sailor": ["O navio sai quando você pisar.", "Vento bom hoje!"],
	"port_merchant": ["Poção nova do último navio!", "Ataduras, ataduras!"],
	"port_vil_builder": ["Mais uma estaca!", "Segura firme aí!", "Faltam trezentas..."],
	"port_vil_fisher": ["Peixe bravo, esse!", "Devolve minha rede, naga!"],
	"beach_fisher": ["Olha a pinça!", "Casco bom, eu compro!", "Maré cheia, rede vazia..."],
	"port_vil_kid": ["Eu vi um goblin!", "Corre, Belinha!"],
	"port_vil_nurse": ["Próximo!", "Morde a tira e aguenta."],
	"port_vil_porter": ["Caixa pro mercado!", "Minhas costas..."],
	"port_vil_monk": ["A Luz atravessou o mar.", "Paz a quem chega."],
	"coast_scout": ["Estrada livre por ora.", "Olho no farol!"],
	"coast_farmer_a": ["Nabo novo!", "Sai, corvo!"],
	"coast_farmer_b": ["Terra boa!", "Mais um sulco."],
	"goblin_nikki": ["Nikki vende! Nikki vende!", "Coisa brilhante? Nikki compra!"],
	"goblin_villager_a": ["Gobo pesca!", "Peixe pra todo mundo!"],
	"goblin_villager_b": ["Silêncio bom...", "Orc volta. Sempre volta."],
	"goblin_drummer": ["Bum, bum, bum!", "Tambor de feira!"],
	"coast_survivor_lia": ["Ensopado!", "Quem reclamar lava a panela!"],
	"coast_pearl_diver": ["Lá vou eu!", "Maré boa pra mergulho."],
	"caravan_master": ["Caravana não para!", "Escolha um lado e vá!"],
	"steppe_merchant": ["Corda, poção, atadura!", "O que a Horda não levou!"],
	"deserter_chief": ["Urzog não volta.", "O leste empurra."],
	"deserter_wolf_keeper": ["Lobo come primeiro.", "Quieto, lobo."],
	"caravan_trader": ["Sal do porto!", "Notícia fresca, de graça!"],
	"wind_shaman": ["O vento fala...", "Não diga o nome."],
}
## Prisioneiros e colonos dos acampamentos (FORT_NPCS): barks por papel.
const FORT_BARKS := {"prisoner": ["Tirem a gente daqui!", "Ele está vindo...", "Por favor..."],
	"settler": ["Pela Aurora!", "O acampamento é nosso.", "Mais um posto pra caravana."]}

static func _route_of(r: Variant) -> Variant:
	if r is Dictionary and (r as Dictionary).has("ring"):
		var g: Array = r["ring"]
		var a0 := deg_to_rad(float(g[4]))
		var pts: Array = []
		for i in int(g[3]):
			var a := a0 + i * TAU / float(g[3])
			pts.append([snappedf(float(g[0]) + cos(a) * float(g[2]), 0.1), snappedf(float(g[1]) + sin(a) * float(g[2]), 0.1)])
		return pts
	return r

## Linhas de LIVING_NPCS/FORT_LIFE prontas para o MapDef (`prefix` no id; `cond` = {if/unless} herdado).
static func living_npcs(table: Dictionary, prefix: String = "", cond: Dictionary = {}) -> Array:
	var out: Array = []
	var seed := 900 + prefix.length() * 31
	for vid in table:
		var v: Array = table[vid]
		var ex: Dictionary = v[6]
		var fighter := str(ex.get("fighter", ""))
		var d := _npc(prefix + vid, v[0], float(v[4][0]), float(v[4][1]), "guard" if fighter != "" else str(ex.get("role", "villager")), v[1], v[2],
			float(ex.get("facing", (seed * 47) % 360)))
		var r: Variant = _route_of(v[5])
		if ex.get("stay", false):
			pass                                 # no posto (pescador na vara): nem passeio nem ronda
		elif r is Array:
			d["route"] = r
		else:
			d["wander"] = float(r)
		if not (v[3] as Array).is_empty():
			d["barks"] = v[3]
		for k in ["if", "unless", "model", "power", "carry", "perch", "reach", "flow", "alarm", "alarm_cry"]:
			if ex.has(k):
				d[k] = ex[k]
		for k in cond:
			d[k] = cond[k]
		if fighter != "":
			d["fighter"] = fighter
			d["respawn"] = FORT_RESPAWN
			var mdef: MonsterDef = GameData.monsters.get(fighter)
			if mdef != null and not d.has("model"):
				d["model"] = mdef.model
		d["look_seed"] = seed
		seed += 7
		out.append(d)
	return out

## Barks dos NPCs que já existiam (BARKS e, nos acampamentos, prisioneiros/colonos por papel).
static func _apply_barks(npcs: Array) -> void:
	for n in npcs:
		var nid: String = n.get("id", "")
		if BARKS.has(nid) and not n.has("barks"):
			n["barks"] = BARKS[nid]
		elif nid.begins_with("fort_") and not n.has("barks"):
			for role in FORT_BARKS:
				if nid.contains("_%s_" % role):
					n["barks"] = FORT_BARKS[role]

## Eventos de estrada (RoadEventSystem; GDD design/gdd/living-towns.md 3.5): regras por mapa e tipo. Os pontos vêm do build
## da zona (`events` no JSON -> MapDef.road_events); números em Balance.EVENT_*. `count` = [mín, máx] de monstros,
## `victim` = [nome, cor] do NPC (nunca morre), `home` = para onde ele volta, `reward_item` x `reward_count` para cada um
## que contribuiu (consumível; nunca equipamento nem moeda lendária).
const ROAD_EVENTS := {
	# Faixa élfica viva (GDD elf-band-living §3.3): Emboscada na Trilha (P3, estradas da Floresta) e Patrulha com Prisioneiro (P4, estradas
	# entre os fortes; `unless` = o tipo deixa de valer depois do Rei, RoadEventSystem.valid_points).
	"field_forest": {
		"ambush": {"name": "Emboscada na Trilha", "mob": "bandit", "mob_name": "Salteador da Trilha", "count": [2, 3],
			"victim": ["Carroceiro Tião", Color(0.6, 0.5, 0.38)], "home": [-5.0, 0.0],
			"cry": ["Salteadores! Levaram a mula e querem a carroça!", "Socorro! Bandidos na trilha!", "Larguem a carga, seus ratos!"],
			"thanks": ["Ufa! A carga era farinha pro Posto. Leve estas poções, o Fen me dá outras.", "Você chegou na hora. Fique com isto, é o que eu posso."],
			"flee": ["São muitos! Vou correr pro Posto!", "Fica com a carroça, eu fico com a vida!"],
			"bot_chat": ["Espantei uns salteadores de cima de um carroceiro na trilha.", "Emboscada na estrada da Floresta de novo. Resolvido.", "Bandido em trilha é bandido no chão."],
			"reward_item": "potion_hp_m", "reward_count": 2},
	},
	"elf_city": {
		"prisoner": {"name": "Patrulha com Prisioneiro", "mob": "elf_warrior", "mob_name": "Escolta Élfica", "count": [2, 3], "unless": "el6_king",
			"victim": ["Refugiado Amarrado", Color(0.62, 0.54, 0.46)], "home": [32.3, 77.2],
			"cry": ["Me levam pro forte! Alguém!", "Humano! Aqui! Corta essa corda!", "Não quero ir pro Ninho!"],
			"thanks": ["A corda... obrigado. Vou pra cabana da Yara. Leve isto, roubei dos elfos.", "Livre! Fique com estas poções, eram da escolta."],
			"flee": ["Me soltei! Vou correr pra cabana da Yara!", "Não fico pra ver o fim disso!"],
			"bot_chat": ["Soltei um refugiado de uma escolta élfica na estrada dos fortes.", "Patrulha élfica levando prisioneiro. Não leva mais.", "Mais um humano tirado da corda."],
			"reward_item": "potion_mp_m", "reward_count": 2},
	},
	# Faixa da Aurora viva (E1): Penitentes do Culto da Noite cercam o carregador do relicário (cacos de Vel'Thar para o Irmão
	# Anselmo). Só enquanto o Lich vive.
	"field_ruins": {
		"relic": {"name": "Relíquia na Estrada", "mob": "cultist", "mob_name": "Penitente da Noite", "count": [2, 3], "unless": "dw_lich",
			"victim": ["Carregador do Relicário", Color(0.66, 0.56, 0.42)], "home": [20.0, -22.0],
			"cry": ["Penitentes! Querem os cacos!", "Socorro! Isto é do Irmão Anselmo!", "Larguem! São só pedras velhas!"],
			"thanks": ["Os cacos estão inteiros. O Anselmo vai querer saber. Leve estas poções.", "Obrigado. Eles disseram um nome... Azhar. Fique com isto."],
			"flee": ["São muitos! Vou correr pra catedral!", "Fiquem com os cacos, eu fico com a vida!"],
			"bot_chat": ["Espantei uns Penitentes de cima de um carregador do relicário.", "Culto da Noite atrás de cacos de Vel'Thar de novo. Resolvido.", "Penitente na estrada é penitente no chão."],
			"reward_item": "potion_hp_m", "reward_count": 2},
	},
	"city_aldara": {
		"wolves": {"name": "Lobos no Lavrador", "mob": "wolf", "mob_name": "Lobo Faminto", "count": [2, 3],
			"victim": ["Lavrador Chico", Color(0.66, 0.54, 0.34)], "home": [-66.5, 67.0],
			"cry": ["Socorro! Os lobos!", "Alguém me ajude! Lobos na estrada!", "Sai, bicho! Socorro!"],
			"thanks": ["Obrigado! Achei que era o meu fim. Leve isto, é pouco, mas é de coração.", "Você me salvou! Fique com isto. A fazenda agradece."],
			"flee": ["Não aguento mais... vou correr pra vila!", "Ai! Me morderam! Fujam!"],
			"bot_chat": ["Salvei um lavrador dos lobos lá na estrada!", "Tinha um lavrador cercado de lobos. Agora não tem mais lobo.", "Lobo na estrada de novo. Resolvido."],
			"reward_item": "potion_hp_s", "reward_count": 2},
	},
	# Festim Sem Fim (GDD ato3-excesso-45-50 §7; decisão do usuário: só nos campos, nunca nas ruas de Lumeria). Prêmios: o GDD
	# pede Vinho Claro e poção de vida G, que ainda não existem (WP10/WP11): poção M no lugar; Fita e Porcelana já existem.
	"field_perfume": {
		"banquet": {"name": "Banquete na Estrada", "mob": "masked_reveler", "mob_name": "Folião Anfitrião", "count": [3, 4],
			"victim": ["Viajante Empanturrado", Color(0.72, 0.6, 0.5)], "home": [0.0, 6.0],
			"cry": ["Chega! Eu não aguento mais comer!", "Me soltem da mesa! Socorro!", "Mais um prato não, por favor!"],
			"thanks": ["Obrigado... acho que nunca mais olho para uma uva. Leve isto.", "Você me tirou da mesa. Fique com estas poções, eu não consigo nem olhar."],
			"flee": ["Eles vão me fazer comer de novo! Vou correr para a Quinta!", "Não volto para aquela mesa!"],
			"bot_chat": ["Tirei um viajante de um banquete na estrada. O cara estava verde.", "Banquete dos foliões no vinhedo de novo. Desmanchei a mesa.", "Folião servindo comida à força. Resolvido."],
			"reward_item": "potion_hp_m", "reward_count": 3},
		"sweet_smoke": {"name": "Fumo no Vinhedo", "mob": "living_censer", "mob_name": "Incensário Vivo", "count": [1, 2],
			"victim": ["Vinhateiro Desmaiado", Color(0.5, 0.42, 0.56)], "home": [0.0, 6.0],
			"cry": ["Que cheiro doce... não consigo levantar...", "Alguém... apague esse fumo...", "As uvas estão cantando..."],
			"thanks": ["O ar limpou. Achei isto preso no incensário; é seu.", "Obrigado. Esse fumo deixa a gente feliz e parado. Tome."],
			"flee": ["Preciso de ar! Vou para a Quinta!", "Minha cabeça... vou embora daqui."],
			"bot_chat": ["Apaguei um incensário que estava dopando um vinhateiro.", "Fumo doce no vinhedo. Prenda a respiração e bata.", "Mais um incensário a menos nos terraços."],
			"reward_item": "weeping_porcelain", "reward_count": 1},
	},
	"field_parade": {
		"forced_dance": {"name": "Dança Forçada", "mob": "veil_dancer", "mob_name": "Bailarino do Véu", "count": [2, 3],
			"victim": ["Moradora Presa na Roda", Color(0.82, 0.62, 0.7)], "home": [0.0, 4.0],
			"cry": ["Meus pés não param! Socorro!", "Me tirem desta roda!", "Não quero mais dançar!"],
			"thanks": ["Meus pés... pararam. Obrigada. Leve isto, eu não preciso mais.", "Você quebrou a roda! Fique com estas poções."],
			"flee": ["Vou correr antes que a música volte!", "Para o Posto, para o Posto!"],
			"bot_chat": ["Quebrei uma roda de dança na avenida. Quem para leva a dança.", "Bailarinos prendendo gente de novo no Cortejo. Resolvido.", "Tirei uma moça da Dança Forçada."],
			"reward_item": "potion_mp_m", "reward_count": 2},
		"choir_corner": {"name": "Coro na Esquina", "mob": "chorister", "mob_name": "Corista da Esquina", "count": [2, 3],
			"victim": ["Guarda que Canta", Color(0.62, 0.66, 0.78)], "home": [0.0, 4.0],
			"cry": ["Lá-lá-lá... não consigo parar de cantar!", "Façam o coro calar! Lá-lá...", "Minha garganta... lá-lá-lá!"],
			"thanks": ["Silêncio, enfim. Estas fitas estavam no meu pescoço; leve.", "Obrigado. Nunca mais canto nem no banho."],
			"flee": ["Vou para o Posto antes que eu cante de novo!", "Não aguento a voz delas!"],
			"bot_chat": ["Calei um coro de esquina no Cortejo.", "Coristas prendendo um guarda na cantoria. Resolvido.", "Coro na esquina de novo. Agora é silêncio."],
			"reward_item": "festim_ribbon", "reward_count": 3},
	},
}

## Spawners que vêm do catálogo, no formato do JSON (passam pela mesma conta de densidade do load_zone): a sim honra `if`/`unless`
## em qualquer spawner (WorldState), então não precisa refazer a zona no Blender. Faixa da Aurora, conquista B (D5, 2026-11-25):
## **Restos da Noite** no front retomado do Bastião (`if` = chefe do forte; metade da densidade do front, monstros 25-28) e o
## **bolsão** no fundo de cada forte retomado ("a ala que ninguém limpou", >= 35 m da guarnição e dos postos) com o **eco** do chefe
## (count 1, Balance.DAWN_ECHO_RESPAWN). mapa -> [[monstro, x, z, raio, quantos, recarga s, quest do `if`]].
const CATALOG_SPAWNERS := {
	# Raides por dentro (2026-12-08): a Corte no corredor entre a entrada (z 44) e o gargalo da arena (z 16); o chefe fica em (0, -17,5)
	# (as três salas de raide saem do mesmo desenho do build_dungeons). count > 1 dobra pela densidade de masmorra
	# (SPAWN_COUNT_MULT_DUNGEON); o bando 1 fica a ~15 m da chegada (fora do aggro).
	"rift_heart": [
		["veil_singer_court", -3.0, 29.0, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["vain_reflection_court", 3.0, 29.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""],
		["parade_alpha_court", -2.5, 23.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["first_dancer_court", 3.0, 23.0, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
		["choir_maestro_court", 0.0, 19.5, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
	],
	"hive_heart": [
		["gnawer_b3_chorus", -3.0, 29.0, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["leaper_b3_chorus", 3.0, 29.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""],
		["sporecaster_b3_chorus", -2.5, 23.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["carapace_b3_chorus", 3.0, 23.0, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
		["grand_synapse_b3_chorus", 0.0, 19.5, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
	],
	"throne_heart": [
		["votive_blade_g2_guard", -3.0, 29.0, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["ember_hound_g2_guard", 3.0, 29.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""],
		["votive_molten_g2_guard", -2.5, 23.5, 3.0, 2, Balance.RAID_COURT_RESPAWN_S, ""], ["rubro_brute_g2_guard", 3.0, 23.0, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
		["votive_headsman_g2_guard", -2.0, 19.5, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""], ["votive_bearer_g2_guard", 2.0, 19.5, 2.0, 1, Balance.RAID_COURT_RESPAWN_S, ""],
	],
	"field_ruins": [
		["rest_ghoul", -87.5, -9.2, 8.0, 3, 22.0, "dw_ghoul_boss"], ["rest_bear", -91.3, -29.7, 8.0, 2, 26.0, "dw_ghoul_boss"], ["rest_ghoul", -83.7, 27.2, 8.0, 2, 22.0, "dw_ghoul_boss"],
		["rest_bones", -27.2, -83.7, 8.0, 3, 20.0, "dw_bones_boss"], ["rest_bone_archer", -46.0, -78.0, 6.0, 2, 22.0, "dw_bones_boss"],
		["rest_lost_adept", 27.2, 83.7, 8.0, 3, 22.0, "dw_frost_boss"], ["rest_thaw_wraith", -9.2, 87.5, 8.0, 3, 24.0, "dw_frost_boss"],
	],
	"fort_ghoul": [["rest_ghoul", -14.0, 74.0, 7.0, 3, 22.0, "dw_ghoul_boss"], ["rest_bear", -4.0, 84.0, 6.0, 1, 30.0, "dw_ghoul_boss"],
		["echo_ghoul_giant", -24.0, 86.0, 2.0, 1, Balance.DAWN_ECHO_RESPAWN, "dw_ghoul_boss"]],
	"fort_bones": [["rest_bones", -62.0, 20.0, 7.0, 3, 20.0, "dw_bones_boss"], ["rest_bone_archer", -70.0, 32.0, 6.0, 2, 22.0, "dw_bones_boss"],
		["echo_death_knight", -74.0, 8.0, 2.0, 1, Balance.DAWN_ECHO_RESPAWN, "dw_bones_boss"]],
	"fort_frost": [["rest_thaw_wraith", 30.0, -60.0, 7.0, 3, 24.0, "dw_frost_boss"], ["rest_lost_adept", 22.0, -54.0, 6.0, 2, 22.0, "dw_frost_boss"],
		["echo_frost_mage", 20.0, -72.0, 2.0, 1, Balance.DAWN_ECHO_RESPAWN, "dw_frost_boss"]],
	# Caça em volta do Porto (pedido do jogador 2026-12-04; MonstersCatalog._port_hunt): 4 áreas fora da paliçada, longe das rotas do
	# Cerco Vivo, dos batedores e da chegada; nível sobe com a distância do navio. Praia do farolete (30), hortas do oeste (31-32),
	# bosque leste (32-33), mata do norte junto da garganta dos ginetes (34). Caçadas no Quadro de Caçadas da praça (HUNT_GIVERS).
	"city_port": [["naga_surf", 66.0, 58.0, 7.0, 3, 20.0, ""], ["goblin_wrecker", 62.0, 46.0, 6.0, 2, 20.0, ""],
		["goblin_gleaner", -82.0, 16.0, 7.0, 3, 20.0, ""], ["goblin_fencer", -78.0, 30.0, 6.0, 2, 22.0, ""],
		["wolf_grove_rider", 74.0, 6.0, 8.0, 3, 22.0, ""], ["orc_forager", 78.0, 20.0, 6.0, 2, 22.0, ""],
		["wolf_marauder", -10.0, -70.0, 8.0, 2, 24.0, ""], ["orc_woodcutter", 8.0, -74.0, 8.0, 3, 24.0, ""]],
}
## Áreas de caça do Porto (nome, centro, raio) para o check e o roteiro: os spawners de cima caem dentro delas.
const PORT_HUNT_AREAS := [["Praia do Farolete", [64.0, 52.0], 14.0], ["Hortas do Oeste", [-80.0, 23.0], 16.0],
	["Bosque Leste", [76.0, 13.0], 16.0], ["Mata do Norte", [-1.0, -72.0], 18.0]]

## Ato IV, creche da Ninhada I (cartas-ato4.md, opção P): a carta é por ninhada e a Ninhada I some dos Campos no S1/S2
## (e o Esporeiro I nunca teve spawner). No Celeiro Inchado ela fica para sempre: Saltador e Esporeiro no porão (sala sem
## saída, junto da Couraça I), Camponês Tomado no túnel de entrada (os Tomados entraram atrás dos bichos) e a Boca-de-Raiz
## no viveiro (sala com biomassa do nó; `creep_only` vem do _swarm_spawners), com a Boca-de-Raiz II, que seca dos campos no S4
## (o check de disponibilidade achou). "" = sem `if` (vale em todo estágio).
const ACT4_NURSERY := {
	"dg_brood": [["leaper_b1", 37.5, 7.5, 4.5, 2, 30.0, ""], ["sporecaster_b1", 37.5, 7.5, 4.5, 2, 30.0, ""],
		["taken_farmer_b1", 7.0, 26.0, 3.0, 2, 30.0, ""], ["root_maw_b1", -32.5, -10.0, 6.0, 1, 45.0, ""],
		["root_maw_b2", -30.0, -6.0, 5.0, 1, 45.0, ""]],
}

static func catalog_spawners(id: String) -> Array:
	var out: Array = []
	if id == "rift_heart" and r1_wings_ready():
		return out                                   # R1 M5: os bandos das 3 alas vêm dos JSONs (spawners da Corte)
	if id == "hive_heart":                           # R2 M6: a Crisálida (e a Corte da 3ª ala) vêm do JSON quando o salão novo existe
		if r2_hall_ready():
			return out
		var at: Array = Balance.R2_CHRYS_FALLBACK_AT
		out.append({"monster_id": "boss_r2_chrysalis", "pos": [float(at[0]), float(at[1])], "radius": 1.0, "count": 1, "respawn": 600.0})
		if r2_wings_ready():
			return out                               # a Corte de hoje vai para as alas (JSONs)
	if id == "throne_heart":                         # R3 M6: o Arauto (e a Corte da 3ª ala) vêm do JSON quando o Salão das Oferendas existe
		if r3_hall_ready():
			return out
		var ha: Array = Balance.R3_HERALD_FALLBACK_AT
		out.append({"monster_id": "boss_r3_herald", "pos": [float(ha[0]), float(ha[1])], "radius": 1.0, "count": 1, "respawn": 600.0})
		if r3_wings_ready():
			return out
	for r in CATALOG_SPAWNERS.get(id, []) + ACT4_NURSERY.get(id, []):
		var sp := {"monster_id": r[0], "pos": [r[1], r[2]], "radius": r[3], "count": r[4], "respawn": r[5]}
		if str(r[6]) != "":
			sp["if"] = r[6]
		out.append(sp)
	return out

## Rondas de monstro de MOB_PATROLS como spawners (mesmo formato do JSON).
static func mob_patrols(id: String) -> Array:
	var out: Array = []
	for p in MOB_PATROLS.get(id, []):
		var sp := _sp(mob(p[0]), float(p[1]), float(p[2]), float(p[3]), int(p[4]), float(p[5]) * Balance.SPAWN_RESPAWN_MULT)
		sp["route"] = (p[6] as Array).map(func(q): return Vector3(float(q[0]), 0.0, float(q[1])))
		if str(p[7]) != "":
			sp["unless"] = p[7]
		if p.size() > 8:
			sp.merge(p[8])
		out.append(sp)
	return out

## Capitão Bren (cais leste do Bastião): fica ao lado do portal com portão `to_city_port`.
const BREN := ["Capitão Bren", "villager", Color(0.45, 0.5, 0.7), ["O Gaivota afundou, mas o Andorinha cruza. Kharzun fica a um dia de vento.", "Pise no cais e zarpamos. Só levo quem terminou o que começou em Aldara."]]

## Investidas por zona: levas (`every_nth` = só a cada N levas), ritmo e falas. A rota vem do JSON (Blender).
const RAIDS := {
	# Posto dos Caçadores: Cerco Vivo (design/gdd/elf-siege-posto.md; SIEGE["field_forest"], rotas no `raids` do JSON: build_field_forest.RAIDS)
	"field_forest": FOREST_RAIDS,
	# Porto Esperança (Ato II): os ginetes descem a garganta nordeste (rotas cerco/muralha/patrulha = C0/C1/C3)
	"city_port": PORT_RAIDS,
	# Monte Kharzun (Ato II, 40-45): Contra-ataque da Horda em duas frentes (Canil e Cidadela), até K1b/K2
	"field_kharzun": KHARZUN_RAIDS,
	# Estepes de Cinza (Ato II): três lados, regra do Bastião
	"field_steppe": STEPPE_RAIDS,
	# Bastião da Aurora: Cerco Vivo (design/gdd/bastiao-cerco-vivo.md; SIEGE["field_ruins"], rotas no `raids` do JSON: build_field_ruins).
	# Uma leva por vez, revezando os portões dos fronts abertos; o forte retomado fecha o trecho dele (o lado cala) e a pressão sobe a
	# frequência, nunca o tamanho (D4). A força acompanha o jogador até o 30 (Balance.RAID_SCALE_TO_MAP).
	"field_ruins": DAWN_RAIDS,
	# Forte Semeadura (Ato IV, S0): a Ninhada I sobe pelo sul até a Trincheira (SIEGE["city_semeadura"], rota no `raids` do JSON)
	"city_semeadura": SEMEADURA_RAIDS,
	# Acampamento da Concórdia (Ato V, S0): Votivos descem do norte até a Linha de Estacas (SIEGE["city_concordia"])
	"city_concordia": CONCORDIA_RAIDS,
}

## Levas do Cerco Vivo do Bastião (bastiao-cerco-vivo §3.4): normal + leva grande (`every_nth` -> Balance.SIEGE_MAP.field_ruins.big_nth).
const DAWN_RAIDS := {
	"cerco_ghoul": {"every": 150.0, "jitter": 20.0, "lifetime": 180.0,
		"waves": [{"mobs": {"larva": 20, "rot_zombie": 10, "rot_ghoul": 7, "rot_wolf": 4}}, {"mobs": {"rot_bear": 3, "citadel_horror": 1}, "every_nth": 3}],
		"say_start": "Trompas no pântano! A ninhada do Carniçal marcha contra o Portão do Pântano, a oeste!",
		"say_arrived": "Os mortos do Carniçal chegaram ao Portão do Pântano!",
		"say_repelled": "A ninhada foi queimada no Portão do Pântano. O Bastião resiste!",
		"say_retreat": "A ninhada recua para o pântano.", "say_strong": "O pântano ferve: a ninhada veio reforçada!"},
	"cerco_bones": {"every": 150.0, "jitter": 20.0, "lifetime": 180.0,
		"waves": [{"mobs": {"skeleton": 16, "skel_archer": 10, "skel_guard": 7}}, {"mobs": {"skel_guard": 3, "citadel_knight": 1}, "every_nth": 3}],
		"say_start": "Tambores de osso ao norte! A legião de Vorhag marcha contra o Portão dos Ossos!",
		"say_arrived": "Os esqueletos chegaram ao Portão dos Ossos! Escudos à frente!",
		"say_repelled": "A legião foi quebrada no Portão dos Ossos. O Bastião resiste!",
		"say_retreat": "Os esqueletos recuam em fileira para o norte.", "say_strong": "Os tambores batem mais forte: a legião veio reforçada!"},
	"cerco_frost": {"every": 150.0, "jitter": 20.0, "lifetime": 180.0,
		"waves": [{"mobs": {"cultist": 9, "tower_bat": 10, "ghost": 8, "citadel_adept": 5}}, {"mobs": {"citadel_knight": 3}, "every_nth": 3}],
		"say_start": "Um vento gelado vem do sul! Os adeptos da Torre marcham contra o Portão do Gelo!",
		"say_arrived": "Os adeptos chegaram ao Portão do Gelo!",
		"say_repelled": "O frio recua: o Portão do Gelo resistiu!",
		"say_retreat": "Os adeptos recuam para a Torre.", "say_strong": "A nevasca engrossa: a Torre mandou mais gente!"},
	"patrulha_oeste": {"every": 150.0, "jitter": 20.0, "lifetime": 150.0, "waves": [{"mobs": {"larva": 6, "rot_zombie": 2}}],
		"say_start": "Larvas se arrastam do pântano rumo ao Portão do Pântano.",
		"say_arrived": "As larvas chegaram ao Portão do Pântano.",
		"say_repelled": "As larvas foram esmagadas no portão.",
		"say_retreat": "As larvas voltam para o pântano."},
	"assedio_norte": {"kind": "harass"},
}

## NPCs do Posto dos Caçadores prontos para o MapDef (posições do JSON).
static func forest_npcs(npc_pos: Dictionary) -> Array:
	var out: Array = []
	var seed := 101
	for nid in FOREST_NPCS:
		var n: Array = FOREST_NPCS[nid]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		var ex: Dictionary = n[4]
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if ex.get("shop", "") == "merchant" else [])
		for k in ["fighter", "gear", "route"]:
			if ex.has(k):
				d[k] = ex[k]
		if ex.has("fighter"):
			d["look_seed"] = seed
			seed += 13
		out.append(d)
	return out

## Seu Bento volta ao Posto (post_l_husband) só com o Rei caído E a carta entregue; até lá mora no Brejo (marsh_bento).
## Lista = todas (WorldState.active). Sem o Brejo no jogo (marsh_ready) vale só o Rei: `bento_home()`.
const BENTO_HOME := ["el6_king", "m9_letter"]
static func bento_home() -> Variant:
	return BENTO_HOME if marsh_ready() else "el6_king"
## Condições (`if`/`unless`) de NPC de lugar, por id.
const PLACE_NPC_COND := {"marsh_bento": {"unless": BENTO_HOME}}

## NPCs dos lugares (places.py), por zona: nome, papel, cor, falas. A posição vem do JSON.
## Lugar de NPC de PLACE_NPCS que o JSON da zona não marca ([x, z, olhar]).
const PLACE_NPC_AT := {"raid50_warden": [-6.0, 47.0, 135.0], "raid55_warden": [-6.0, 47.0, 135.0], "raid60_warden": [-6.0, 47.0, 135.0]}

const PLACE_NPCS := {
	# Raides por dentro (2026-12-08): quem guarda a entrada dá as 3 missões de dentro (Balance.RAID_COURT_*; a 3ª libera a montaria da raide)
	"hive_heart": {
		"raid55_warden": ["Coletora Imara, a Surda", "quest", Color(0.7, 0.72, 0.58), ["Fiquei surda no primeiro verão do Coro. Foi o que me salvou: o canto não entra.", "Aqui dentro o enxame canta junto. Cale um, e os outros desafinam."]],
	},
	"throne_heart": {
		"raid60_warden": ["Brann, o Sem-Marca", "quest", Color(0.66, 0.56, 0.46), ["Eu vesti o bronze deles. Raspei a marca do peito com a faca. Sei onde a Guarda Rubra dorme.", "O Trono não perdoa quem foge. Eu também não perdoo ele."]],
	},
	"rift_heart": {
		"raid50_warden": ["Vigia Odete, a Lúcida", "quest", Color(0.86, 0.8, 0.88), ["Fiquei acordada quarenta anos para chegar até aqui. Agora não durmo enquanto aquilo cantar.", "A Corte não morre: dança de novo. Mas dança mais devagar depois de cada vez."]],
	},
	# Ato V (GDD ato5 §2.2): tabelas no fim do arquivo; cadeias de missão no WP10 (PENDING_GIVERS_ACT5)
	"city_concordia": CONCORDIA_PLACE_NPCS, "field_ash": ASH_PLACE_NPCS, "field_forge": FORGE_PLACE_NPCS,
	# Ato IV (GDD ato4 §2.2): lugares do Forte e dos dois campos; as cadeias de missão são do WP10 (PENDING_GIVERS_ACT4)
	"city_semeadura": {
		"old_miller": ["Moleiro Zacarias", "quest", Color(0.72, 0.66, 0.54), ["O moinho parou quando as pás pegaram raiz. Raiz que sobe do chão, moço.", "Eu fico. Moinho sem moleiro vira ninho."]],
		"refugee_elder": ["Anciã Joaquina", "quest", Color(0.64, 0.58, 0.56), ["Viemos de Verdália a pé. O trigo comeu a estrada atrás da gente.", "Contei trinta e dois quando saímos. Hoje somos dezenove."]],
		"seed_altar": ["Altar da Primeira Semente", "board", Color(0.7, 0.66, 0.52), ["Pedra baixa com um grão de trigo esculpido, gasto de tanto dedo.", "Gravado: 'Quem planta primeiro, colhe por último.'"], "prop_statue"],
	},
	"field_living": {
		"beekeeper_alda": ["Viúva Alda, a Apicultora", "quest", Color(0.82, 0.7, 0.42), ["As abelhas não saem mais. Ficam na caixa, zumbindo baixo, como se escutassem outra coisa.", "O mel ainda é bom. É a única coisa aqui que ainda é boa."]],
		"trigal_watchman": ["Vigia Bartolo", "quest", Color(0.56, 0.54, 0.44), ["Eu vigiava ladrão de trigo. Agora vigio o trigo.", "As fileiras andam de noite. Um palmo, dois. Eu marco com pedra."]],
		"reaper_captain": ["Capitão Ceifeiro Rodrigo", "quest", Color(0.62, 0.48, 0.36), ["Ceifeiro corta trigo. Agora a gente corta o que o trigo virou.", "Boi Tomado não sente foice. Mire nas juntas, onde o fungo sai."]],
		"harvest_chapel": ["Capela da Colheita", "board", Color(0.76, 0.72, 0.6), ["Um santuário de pedra coberto de raiz. As velas ainda estão no lugar.", "Na pedra do altar: 'Que o pão volte à mesa.'"], "prop_statue"],
	},
	"field_spore": {
		"mycologist": ["Micólogo Severo", "quest", Color(0.6, 0.66, 0.52), ["Fungo não pensa. Mas este aqui obedece. E quem obedece, ouve alguém.", "Traga glândula de sinapse inteira. Furada não me serve."]],
		"spore_scout": ["Batedora Neves", "quest", Color(0.56, 0.62, 0.7), ["Daqui eu vejo a Cratera. Às vezes o chão de lá respira.", "Ande na terra limpa. Onde o musgo brilha, ele te segura."]],
		"names_stone": ["Pedra dos Nomes", "board", Color(0.72, 0.72, 0.66), ["Uma pedra alta com nomes riscados a faca. Os de baixo, quase apagados.", "Alguém deixou um ramo de trigo seco aos pés dela."], "prop_statue"],
	},
	# Brejo das Teias (12-16): cabanas da Benzedeira e do Bento, Altar Afogado (pedidos de caça). GDD brejo-das-teias §3.4
	"field_marsh": {
		"marsh_healer": ["Benzedeira Zefa", "quest", Color(0.62, 0.55, 0.42), ["Sapo-boi tem couro que tira febre e sanguessuga tira sangue ruim. O brejo dá tudo, só cobra caro.", "A água que desce do leste está cor de mel. Bicho que bebe dela cresce. Gente, não sei."]],
		"marsh_bento": ["Seu Bento, o Cabreiro", "quest", Color(0.58, 0.5, 0.38), ["As cabras correram para o sul e eu fui atrás. Quando vi, o brejo tinha fechado em volta.", "Não volto para o Posto com elfo descendo do norte. Daqui eu vejo quem chega."]],
		"marsh_altar": ["Altar Afogado", "board", Color(0.6, 0.66, 0.5), ["Pedra élfica meio enterrada na lama, com um veio dourado. Pedidos de caça presos com espinho.", "Gravado em élfico: 'A seiva desce. Sempre desce.'"], "prop_ruin"],
	},
	# Campo dos Juramentos (24-28): cabanas do Sineiro e da Corveira, Pedra dos Nomes (pedidos de caça). GDD campo-dos-juramentos §3.4
	"field_oaths": {
		"oaths_bellringer": ["Velho Sineiro Abel", "quest", Color(0.6, 0.56, 0.5), ["O sino tocou a retirada naquela noite. Toca sozinho desde então.", "Quando ele toca de dia, as Sombras saem das ruas afundadas. Quando toca de noite, eu tampo os ouvidos."]],
		"oaths_crowkeeper": ["Corveira Matilde", "quest", Color(0.3, 0.3, 0.36), ["Corvo come de tudo. Menos dos Juramentados. Corvo sabe.", "Pena de carniça é leve e não apodrece. Serve de pena de escrever, de flecha e de aviso."]],
		"oaths_stone": ["Pedra dos Nomes", "board", Color(0.72, 0.7, 0.64), ["Nomes riscados a ponta de espada. Uns riscados duas vezes.", "Pedidos de caça presos com cera de vela entre os nomes dos mortos."], "prop_ruin"],
	},
	"city_aldara": {
		"woodcutter_nils": ["Nils, o Lenhador", "quest", Color(0.7, 0.5, 0.35), ["Do outro lado do rio a mata é minha. Pelo menos era, antes dos lobos.", "A cidade fica pra lá da ponte. Daqui só se ouve o machado."]],
		"hermit_ines": ["Eremita Inês", "quest", Color(0.6, 0.75, 0.7), ["Vim pra cá atrás de silêncio. A gruta a nordeste não deixa: ela goteja e borbulha.", "Algo grande mora lá embaixo e não é um slime comum."]],
		"founder_statue": ["Estátua do Fundador", "board", Color(0.8, 0.78, 0.72), ["O nome se gastou, como os do Marco do vale. Em Aldara ele é só o Semeador: quem plantou o primeiro trigo, há 300 anos.", "Na base, quase apagado: 'Enquanto a mó pesar o trigo, Aldara resiste.'"], "prop_statue"],
		"stone_marker": ["Marco de Aldara", "board", Color(0.72, 0.7, 0.66), ["Aqui os fundadores juraram defender o vale. Os nomes estão gastos, a promessa não.", "Dizem que quem descansa neste círculo sonha com o mapa do vale."], "prop_statue"],
	},
	"field_forest": {
		"herbalist_maren": ["Maren, a Herborista", "quest", Color(0.55, 0.75, 0.5), ["Seda de aranha fecha ferida melhor que linha. Pena que vem com a aranha.", "No sudoeste há um buraco na terra. As teias saem de lá."]],
		"hunter_dario": ["Dario, o Caçador", "quest", Color(0.6, 0.55, 0.4), ["Os ents andam. Devagar, mas andam. E o bosque deles cresce.", "Do meu posto vejo a paliçada dos bandidos e não gosto do que vejo."]],
		"stone_druid": ["Círculo Druídico", "board", Color(0.6, 0.75, 0.6), ["Pedras frias, musgo novo. Os druidas se foram; a Árvore-Mãe ainda escuta.", "Gravado: 'Quem corta a raiz perde o caminho'."], "prop_ruin"],
	},
	"elf_city": {
		"siege_scout": ["Batedora Yara", "quest", Color(0.6, 0.5, 0.38), ["O cerco começa aqui. Daqui eu conto cada elfo que sai daquele anel.", "A porta no tronco da Árvore-Mãe desce até o salão do rei. Ninguém voltou de lá ainda."]],
		"elf_deserter": ["Caelir, o Exilado", "quest", Color(0.55, 0.8, 0.65), ["Aelthar não era assim. A seiva da Árvore subiu à cabeça dele.", "Os trents obedecem a quem tem a seiva. Corte a raiz e eles dormem."]],
		"moon_altar": ["Altar da Lua", "board", Color(0.8, 0.85, 0.95), ["Pedra branca, fria como luar. Pedidos de caça presos com fios de prata.", "Gravado em élfico: 'A Árvore não pertence ao rei'."], "prop_statue"],
	},
	"field_ruins": {
		"dawn_board": ["Capela dos Pedidos", "board", Color(0.9, 0.85, 0.7), ["Pedidos da guarnição, pregados com cera da vela do altar.", "'Quem trouxer a cabeça de um morto ganha o pão de um vivo.'"], "prop_statue"],
		"gravedigger_osric": ["Osric, o Coveiro", "quest", Color(0.55, 0.55, 0.65), ["Enterro os mesmos mortos toda semana. Eles é que não colaboram.", "Os espectros vêm do norte. Os esqueletos, de qualquer lugar."]],
		"digger_vera": ["Vera, a Escavadora", "quest", Color(0.75, 0.6, 0.4), ["Vim atrás de ouro e achei uma cripta sob o zigurate.", "O Senhor da Cripta ainda dá ordens. Ouvi."]],
	},
	"field_coast": {
		"castaway_tomas": ["Tomás, o Náufrago", "quest", Color(0.62, 0.55, 0.42), ["O Gaivota afundou a meio dia do porto. Eu nadei. Os outros... ainda estão na praia, de um jeito ou de outro.", "As nagas sobem com a maré. Ataque quando a água recua."]],
		"keeper_ilda": ["Ilda, a Faroleira", "quest", Color(0.85, 0.82, 0.75), ["O farol está apagado desde que os goblins levaram o óleo. Sem luz, navio nenhum acha a baía.", "Do alto da torre eu via a Horda inteira descendo a montanha. Agora não vejo nada."]],
		"drowned_altar": ["Santuário Afogado", "board", Color(0.6, 0.72, 0.75), ["Pedra da Aurora, mais velha que o porto. A maré cobre o altar duas vezes por dia.", "Gravado em letra antiga: 'Quem chegou primeiro por mar não voltou'."], "prop_statue"],
	},
	"field_steppe": {
		"ivory_hunter": ["Sabá, a Caçadora de Marfim", "quest", Color(0.86, 0.8, 0.62), ["Os mamutes vinham morrer aqui muito antes da Horda. Os trolls só vieram roer o que sobrou.", "Presa inteira vale uma carroça. Presa roída vale um cabo de faca."]],
		"wolf_racer": ["Dinho, o Corredor de Lobos", "quest", Color(0.62, 0.56, 0.44), ["Peguei um filhote dos saqueadores. Agora ele corre para mim, não para eles.", "Daqui ao Totem e de volta antes do sol mexer: essa é a corrida."]],
		"wind_totem": ["Totem dos Ventos", "board", Color(0.6, 0.78, 0.78), ["Um toco entalhado ao pé do Totem Partido. O vento assobia pelos olhos dele.", "Riscado na madeira, em orc antigo: 'O que quebrou o grande veio do leste'."], "prop_statue"],
	},
	"field_kharzun": {
		"exiled_shaman": ["Ushka, o Xamã Exilado", "quest", Color(0.46, 0.56, 0.4), ["Ushka foi xamã de Durgash. Ushka falou o que via no fogo e Durgash quebrou o cajado de Ushka.", "Os Matadores entram no paredão do noroeste. Ushka sabe a palavra que abre a porta. Ainda não."], "mob_orc_recruit"],
		"freed_foreman": ["Capataz Liberto Bráulio", "quest", Color(0.66, 0.56, 0.44), ["Quinze anos batendo pedra para a Horda. Agora bato para quem me soltou.", "O Canil fica a leste. Os lobos atrozes uivam a noite inteira; quando calarem, vou buscar os ovos."]],
		"dwarf_runestone": ["Pedra Rúnica Partida", "board", Color(0.62, 0.6, 0.66), ["Runas anãs rachadas ao meio. A metade de cima fala de uma forja; a de baixo, de correntes.", "Alguém gravou por cima, em orc: 'a montanha é nossa'. As runas brilham mais forte que o risco."], "prop_statue"],
	},
	"city_lumeria": {
		"clockmaker": ["Relojoeiro Otaviano", "quest", Color(0.62, 0.58, 0.5), ["O relógio da praça parou na meia-noite da primeira festa. Desde então é sempre meia-noite.", "Engrenagem eu tenho. Falta coragem para atravessar o Mercado."]],
		"sealed_chapel": ["Capela Selada", "board", Color(0.84, 0.84, 0.9), ["Portas pregadas por dentro. Alguém rezou aqui até a voz acabar.", "Riscado na madeira: 'Ela não quer ser adorada. Ela quer ser desejada'."], "prop_statue"],
	},
	"field_perfume": {
		"perfume_cooper": ["Tanoeiro Rufino", "quest", Color(0.6, 0.46, 0.32), ["Faço barril há trinta anos. Nunca vi vinho que não acaba.", "O barril que eu faço hoje, eles enchem amanhã. Eu queria fazer um que ficasse vazio."]],
		"perfume_distiller": ["Destiladora Amália", "quest", Color(0.64, 0.56, 0.72), ["Do perfume eu tiro o sono. O que sobra é quase remédio.", "Traga fumo dos incensários. Eu ensino o que fazer com ele."]],
		"fugitive_elder": ["Ancião Fugido Bartolomeu", "quest", Color(0.66, 0.62, 0.56), ["Saímos da cidade de madrugada, quando a música baixa. Três de nós ficaram para trás.", "Os que ficam na festa não lembram do próprio nome."]],
		"fugitive_cook": ["Cozinheira Fugida Zuleica", "villager", Color(0.74, 0.6, 0.5), ["Cozinhei para o Duque vinte anos. Agora cozinho para quem fugiu. É melhor.", "Pão sem vinho. Aqui é assim."]],
		"aurora_shrine_perfume": ["Santuário Profanado da Aurora", "board", Color(0.84, 0.8, 0.7), ["A pedra da Aurora está coberta de fitas e de batom. Alguém riu muito aqui.", "Por baixo das fitas, gravado: 'A luz também cansa. Deixe-a dormir'."], "prop_statue"],
	},
	"field_parade": {
		"parade_prompter": ["Ponto Ermelindo", "quest", Color(0.58, 0.52, 0.62), ["Eu sopro as falas há quarenta anos. Os atores nunca erram. Nunca param.", "O Conservatório tem um coro que canta ferido. Eu sei a deixa para entrar."]],
		"parade_seamstress": ["Costureira Benedita", "quest", Color(0.78, 0.62, 0.68), ["Costurei todos os figurinos do Cortejo. Se eu parar, eles dançam pelados. E nem iam notar.", "Flor de papel não murcha. Por isso eles gostam tanto."]],
		"broken_mask_altar": ["Altar da Máscara Partida", "board", Color(0.86, 0.84, 0.82), ["Um altar de cacos brancos. Cada máscara quebrada deixou aqui um rosto que lembrou o próprio nome.", "Escrito em giz: 'Sem máscara, ninguém dança'."], "prop_statue"],
	},
	"dg_pedreira": {
		"miner_tadeu": ["Mestre Tadeu, o Mineiro", "quest", Color(0.7, 0.55, 0.35), ["Abrimos a pedreira atrás de ferro e acordamos a montanha.", "A oeste o musgo anda; a leste o cristal canta. O veio do fundo só abre quando os dois guardiões caírem."]],
		"miner_rosa": ["Rosa, a Cartógrafa", "quest", Color(0.6, 0.7, 0.8), ["Eu mapeio, eles quebram. Não é uma boa parceria.", "Golem de cristal atira de longe. Chegue perto ou procure cobertura."]],
	},
	"dg_catacumbas": {
		"sister_odete": ["Irmã Odete", "quest", Color(0.85, 0.85, 0.95), ["Rezo aqui embaixo porque lá em cima ninguém quis ouvir.", "A oeste marcha a guarda do Conde; a leste chora a viúva dele. O selo ao norte só cede quando os dois caírem."]],
		"gravedigger_bento": ["Bento, o Coveiro", "quest", Color(0.6, 0.55, 0.5), ["Meu avô cavou estas galerias. Meu pai fechou. Alguém abriu.", "Ela chora mais alto de noite. Aqui embaixo é sempre noite."]],
	},
}
## Dungeons (tools/blender/zones/build_dungeons.py): mapas compartilhados pequenos; a entrada fica em `parent`.
const DUNGEON_DEFS := {
	"dg_gruta": {"name": "Gruta Gotejante", "parent": "city_aldara", "levels": Vector2i(6, 10), "ground": Color(0.3, 0.34, 0.36), "ambient": Color(0.6, 0.72, 0.85), "sun": 0.7},
	"dg_catacumbas": {"name": "Catacumbas do Conde", "parent": "city_aldara", "levels": Vector2i(8, 13), "bosses": 2, "ground": Color(0.28, 0.27, 0.3), "ambient": Color(0.62, 0.6, 0.78), "sun": 0.6},
	"dg_catacumbas_trono": {"name": "Trono do Conde", "parent": "dg_catacumbas", "levels": Vector2i(11, 13), "ground": Color(0.26, 0.22, 0.3), "ambient": Color(0.68, 0.5, 0.8), "sun": 0.55},
	"dg_pedreira": {"name": "Pedreira dos Golens", "parent": "field_forest", "levels": Vector2i(11, 15), "bosses": 2, "ground": Color(0.42, 0.36, 0.28), "ambient": Color(0.82, 0.78, 0.72), "sun": 0.7},
	"dg_pedreira_coracao": {"name": "Coração da Pedreira", "parent": "dg_pedreira", "levels": Vector2i(14, 16), "ground": Color(0.4, 0.3, 0.24), "ambient": Color(0.9, 0.7, 0.6), "sun": 0.65},
	"dg_ninho": {"name": "Ninho Profundo", "parent": "field_forest", "levels": Vector2i(15, 20), "ground": Color(0.26, 0.3, 0.24), "ambient": Color(0.6, 0.78, 0.62), "sun": 0.65},
	"dg_coracao": {"name": "Coração da Árvore", "parent": "elf_city", "levels": Vector2i(19, 22), "ground": Color(0.4, 0.34, 0.26), "ambient": Color(0.7, 0.92, 0.7), "sun": 0.65},
	# Covil do Dragonete (2026-11-21): só a luta com o Dragonete Ancestral e o ninho de ovos (MonsterDef.eggs); entrada no rochedo do Bastião
	"dg_covil_dragao": {"name": "Covil do Dragonete", "parent": "field_ruins", "levels": Vector2i(28, 30), "ground": Color(0.34, 0.27, 0.23), "ambient": Color(0.9, 0.74, 0.62), "sun": 0.6},
	"dg_cripta": {"name": "Cripta de Vel'Thar", "parent": "field_ruins", "levels": Vector2i(25, 30), "ground": Color(0.3, 0.28, 0.32), "ambient": Color(0.66, 0.58, 0.82), "sun": 0.6},
	"dg_goblin": {"name": "Grutas Goblin", "parent": "field_coast", "levels": Vector2i(32, 35), "ground": Color(0.34, 0.32, 0.24), "ambient": Color(0.85, 0.7, 0.6), "sun": 0.65},
	# Salão dos Matadores (Monte Kharzun): vestíbulo, galeria de treino, cripta de venenos (lateral) e a arena do Mestre Matador
	"dg_slayers": {"name": "Salão dos Matadores", "parent": "field_kharzun", "levels": Vector2i(42, 44), "ground": Color(0.26, 0.23, 0.29), "ambient": Color(0.74, 0.62, 0.9), "sun": 0.6},
	# Ato III (WP6, build_dungeons.py): Adegas do Banquete (Lagar do Perfume), Galeria dos Espelhos (Ópera de Lumeria),
	# Conservatório do Coro Ferido (opcional, onda 4) e a sala da raide (rift_heart, sem o prefixo dg_: entra aqui como masmorra)
	"dg_cellars": {"name": "Adegas do Banquete", "parent": "field_perfume", "levels": Vector2i(46, 47), "ground": Color(0.3, 0.25, 0.27), "ambient": Color(0.86, 0.7, 0.78), "sun": 0.6},
	"dg_mirrors": {"name": "Galeria dos Espelhos", "parent": "city_lumeria", "levels": Vector2i(48, 49), "ground": Color(0.46, 0.43, 0.46), "ambient": Color(0.9, 0.84, 0.94), "sun": 0.7},
	"dg_conservatory": {"name": "Conservatório do Coro Ferido", "parent": "field_parade", "levels": Vector2i(48, 49), "ground": Color(0.4, 0.34, 0.3), "ambient": Color(0.92, 0.8, 0.7), "sun": 0.65},
	"rift_heart": {"name": "O Coração do Jardim", "parent": "rift_garden", "levels": Vector2i(50, 50), "ground": Color(0.6, 0.6, 0.66), "ambient": Color(1.0, 0.88, 0.94), "sun": 0.75},
	# R1 M5 (§5.4): as duas alas novas antes do Coração; só entram com o JSON do Blender (r1_wings_ready)
	"rift_heart_w1": {"name": "Os Salões da Corte", "parent": "rift_garden", "levels": Vector2i(50, 50), "ground": Color(0.6, 0.58, 0.62), "ambient": Color(1.0, 0.88, 0.94), "sun": 0.75},
	"rift_heart_w2": {"name": "O Desfile dos Espelhos", "parent": "rift_heart_w1", "levels": Vector2i(50, 50), "ground": Color(0.62, 0.62, 0.68), "ambient": Color(0.92, 0.9, 1.0), "sun": 0.75},
	# Viveiro de Seiva (GDD viveiro-de-seiva): berçário élfico sob a raiz do Brejo; só entra com data/zones/dg_viveiro.json (viveiro_ready)
	"dg_viveiro": {"name": "Viveiro de Seiva", "parent": "field_marsh", "levels": Vector2i(17, 19), "ground": Color(0.5, 0.44, 0.3), "ambient": Color(0.95, 0.84, 0.62), "sun": 0.65},
	# Arquivo de Vel'Thar (GDD arquivo-de-velthar): salões de registro sob o zigurate do Campo; só entra com data/zones/dg_archive.json (archive_ready)
	"dg_archive": {"name": "Arquivo de Vel'Thar", "parent": "field_oaths", "levels": Vector2i(27, 29), "ground": Color(0.56, 0.52, 0.44), "ambient": Color(0.92, 0.82, 0.62), "sun": 0.6},
	# Ato IV (WP6, build_dungeons.py + hive_dress.py): Túneis da Ninhada (Celeiro Inchado), Câmaras de Digestão (Recife de Quitina) e a
	# sala da raide (hive_heart, sem o prefixo dg_). Ajustes do enxame nos spawners: MapsCatalog._swarm_spawners (sem o × do enxame).
	"dg_brood": {"name": "Túneis da Ninhada", "parent": "field_living", "levels": Vector2i(51, 52), "ground": Color(0.34, 0.3, 0.24), "ambient": Color(0.86, 0.82, 0.66), "sun": 0.6},
	"dg_digest": {"name": "Câmaras de Digestão", "parent": "field_spore", "levels": Vector2i(53, 54), "ground": Color(0.42, 0.44, 0.34), "ambient": Color(0.86, 0.9, 0.72), "sun": 0.6},
	"hive_heart": {"name": "O Coração do Coro", "parent": "hive_core", "levels": Vector2i(55, 55), "ground": Color(0.44, 0.46, 0.36), "ambient": Color(0.95, 0.9, 0.75), "sun": 0.65},
	# R2 M6 (m6-r2-r3-proposta §1/§5): as duas alas novas antes do Coração do Coro; só entram com o JSON do Blender (r2_wings_ready)
	"hive_heart_w1": {"name": "A Garganta da Colmeia", "parent": "hive_core", "levels": Vector2i(55, 55), "ground": Color(0.42, 0.42, 0.34), "ambient": Color(0.95, 0.9, 0.75), "sun": 0.65},
	"hive_heart_w2": {"name": "Os Favos da Ninhada", "parent": "hive_heart_w1", "levels": Vector2i(55, 55), "ground": Color(0.46, 0.42, 0.32), "ambient": Color(0.96, 0.88, 0.7), "sun": 0.65},
	# Ato V (WP6, build_dungeons.py + throne_dress.py): Arena dos Mil Juramentos (Coliseu dos Campos de Cinza), Fundição de Almas
	# (Forjas de Bronze) e a sala da raide (throne_heart, Porta do Trono da Cidadela). Regras: MapsCatalog._act5_dungeon (sem Tributo).
	"dg_arena": {"name": "Arena dos Mil Juramentos", "parent": "field_ash", "levels": Vector2i(56, 57), "ground": Color(0.4, 0.36, 0.3), "ambient": Color(0.96, 0.86, 0.74), "sun": 0.65},
	"dg_foundry": {"name": "Fundição de Almas", "parent": "field_forge", "levels": Vector2i(58, 59), "ground": Color(0.34, 0.33, 0.34), "ambient": Color(1.0, 0.84, 0.7), "sun": 0.6},
	"throne_heart": {"name": "O Trono Rubro", "parent": "throne_citadel", "levels": Vector2i(60, 60), "ground": Color(0.44, 0.38, 0.3), "ambient": Color(1.0, 0.88, 0.76), "sun": 0.65},
	# R3 M6 (m6-r2-r3-proposta §2/§5): as duas alas novas antes da Sala do Trono; só entram com o JSON do Blender (r3_wings_ready)
	"throne_heart_w1": {"name": "O Pátio da Guarda Rubra", "parent": "throne_citadel", "levels": Vector2i(60, 60), "ground": Color(0.42, 0.37, 0.3), "ambient": Color(1.0, 0.88, 0.76), "sun": 0.65},
	"throne_heart_w2": {"name": "As Forjas do Juramento", "parent": "throne_heart_w1", "levels": Vector2i(60, 60), "ground": Color(0.38, 0.34, 0.3), "ambient": Color(1.0, 0.84, 0.7), "sun": 0.6},
}
## Portões de progressão por id de portal (só o jogador; ver WorldSim.portal_block_reason). `bosses` = selo: save antigo não abre.
const PORTAL_GATES := {
	"to_dg_catacumbas": {"level": 8, "quest": "c1_digging", "text": "Catacumbas: a entrada ainda está soterrada. Fale com o Ancião Ravi."},
	"to_dg_catacumbas_trono": {"bosses": ["bone_captain", "wailing_widow"], "text": "O selo só cede quando o Capitão de Ossos e a Viúva Lamentosa caírem."},
	"to_dg_pedreira_coracao": {"bosses": ["golem_ancient", "crystal_warden"], "text": "O veio está fechado: o Golem Ancestral e a Guardiã de Cristal ainda montam guarda."},
	"to_forest": {"level": 10, "quest": "c5_report", "text": "O desfiladeiro está fechado por ordem da Capitã Mira até resolverem as Catacumbas."},
	"to_ruins": {"level": 20, "quest": "el6_king", "text": "A passagem está vigiada: enquanto o Rei Élfico atacar a Floresta, a guarda não libera o caminho do Bastião."},
	"to_fort_ghoul": {"level": 20, "quest": "dw_gates", "text": "O Marechal Aldric só abre o portão oeste para quem já segurou os portões do Bastião."},
	"to_fort_bones": {"level": 21, "quest": "dw_ghoul_boss", "text": "A Fortaleza dos Ossos: só com o Covil do Carniçal retomado a Aurora tem soldados para subir."},
	"to_fort_frost": {"level": 23, "quest": "dw_bones_boss", "text": "A Torre do Mago: primeiro a Fortaleza dos Ossos tem de cair."},
	"to_lich_citadel": {"level": 29, "quest": "dw_frost_boss", "text": "O selo da Cidadela só cede quando as três fortalezas forem da Aurora."},
	"to_elf_city": {"level": 16, "text": "A garganta élfica: a Comandante Hela só deixa passar quem tem nível 16."},
	# Ato II: o navio do Capitão Bren só zarpa para Kharzun depois do epílogo do Ato I (a volta não tem portão)
	"to_city_port": {"level": 30, "quest": ACT_END_QUEST, "text": "Termine o que começou em Aldara. O Capitão Bren só zarpa com quem fechou a história do Lich."},
	# Estepes de Cinza: a passagem abre em C4 (Agitador-Mor). Os acampamentos valem em qualquer ordem: só nível.
	"to_field_steppe": {"level": 35, "quest": Q_GOBLIN_BOSS, "text": "A garganta das Estepes está fechada por estacas da Horda. Enquanto o Agitador-Mor bater o tambor nas Grutas, ninguém passa."},
	"to_fort_trolls": {"level": 35, "text": "A Toca do Rei-da-Rocha: o Mestre da Caravana só deixa subir quem tem nível 35."},
	"to_fort_fire": {"level": 36, "text": "A Paliçada das Flechas de Fogo: o Mestre da Caravana só deixa subir quem tem nível 36."},
	"to_fort_war": {"level": 37, "text": "O Arraial de Ghar: o Mestre da Caravana só deixa subir quem tem nível 37."},
	# E5 Caminho da montanha: os três acampamentos retomados (`quests` = todas, qualquer ordem). O portal `to_field_kharzun`
	# ainda não existe (data/zones/field_steppe.json, chave future_portals): ganha este portão quando field_kharzun existir.
	"to_field_kharzun": {"level": 40, "quests": Q_STEPPE_FORTS, "text": "O caminho da montanha segue fechado: a Horda ainda segura acampamentos na estepe. Retome os três antes de subir para Kharzun."},
	# Monte Kharzun: o Salão dos Matadores abre com a palavra do Xamã Exilado (sem nível); a Cidadela, com o aríete no portão (K2)
	"to_dg_slayers": {"quest": "hx_slayers_open", "text": "A pedra do paredão não cede. O Xamã Exilado sabe a palavra que abre o Salão dos Matadores."},
	"to_kharzun_citadel": {"level": 43, "quest": Q_KH_GATE, "text": "O portão da Cidadela está trancado por dentro. Leve o aríete da Aurora até ele antes de subir."},
	# Ato III (GDD ato3-excesso-45-50 §2.1, AC3-01): a garganta leste do Kharzun só abre depois do epílogo do Ato II; a volta é livre
	"to_city_lumeria": {"level": 45, "quest": ACT2_END_QUEST, "text": "A garganta leste segue fechada pela Aurora. Termine o que começou no Monte Kharzun antes de seguir as lanternas."},
	# L1 Silêncio: o portão sudeste de Lumeria (Avenida do Cortejo) só abre com os sinos calados
	"to_field_parade": {"level": 47, "quest": "hx3_bells", "text": "O portão sudeste vibra com os sinos. Enquanto o campanário tocar, o Cortejo não deixa ninguém passar."},
	# Ato III (WP6, GDD §2.1/§2.3): masmorras, o Véu e a raide (as voltas são livres)
	"to_dg_cellars": {"level": 46, "quest": "hx3_cellars_open", "text": "A porta do Lagar está escorada por dentro. O Vinhateiro Bento sabe como abri-la."},
	"to_dg_mirrors": {"level": 48, "quest": "hx3_bells", "text": "As portas da Ópera tremem com os sinos. Enquanto o campanário tocar, o Palácio não abre."},
	"to_dg_conservatory": {"level": 48, "quest": "hx3_choir_open", "text": "O Conservatório só abre para quem tem a batuta do Maestro do Coro. Fale com o Ponto, na tenda."},
	"to_rift_garden": {"level": 49, "quests": ["hx3_mirrors", "hx3_veil_open"], "text": "O Véu ainda não se rasgou. Derrube a Condessa Refletida e leve a procissão dos Lúcidos até o Palco Grande."},
	# R1 M5 (§5.4, AC-R1-3): portas de ala da Normal = chefes da ala anterior (por personagem, bosses_killed)
	"wing_rift_heart_w2": {"bosses": ["boss_host_ceremony", "boss_host_dancer", "boss_host_maestro", "boss_thirst_matriarch"],
		"text": "A Adega só abre quando o Conselho e a Matriarca caírem."},
	"wing_rift_heart": {"bosses": ["boss_parade_alpha", "boss_mirror_bride"], "text": "O fim do Lago só abre quando o Alfa e a Noiva caírem."},
	# R2 M6 (§1): portas de ala da Normal = chefes da ala anterior
	"wing_hive_heart_w2": {"bosses": ["boss_r2_voice_link", "boss_r2_voice_shell", "boss_r2_voice_hunger", "boss_r2_root_maw"],
		"text": "Os Favos só abrem quando as Três Vozes e a Boca-de-Raiz Anciã caírem."},
	"wing_hive_heart": {"bosses": ["boss_r2_first_taken", "boss_r2_comb_keeper", "boss_r2_choir"],
		"text": "O Coração só abre quando o Primeiro Tomado, a Guardiã dos Favos e o Coro caírem."},
	# R3 M6 (§2): portas de ala da Normal = chefes da ala anterior
	"wing_throne_heart_w2": {"bosses": ["boss_r3_sworn_elf", "boss_r3_sworn_orc", "boss_r3_sworn_lum", "boss_r3_crowned_brute", "boss_r3_standard_bearer"],
		"text": "As Forjas só abrem quando os Juramentados, o Bruto Coroado e a Porta-Estandarte caírem."},
	"wing_throne_heart": {"bosses": ["boss_r3_scales", "boss_r3_living_furnace", "boss_r3_executioner"],
		"text": "A Sala do Trono só abre quando a Balança, a Fornalha e o Executor caírem."},
	"to_rift_heart": {"quest": "hx3_veil",     # nível 50 só sugerido (decisão do jogador 2026-12-08)
		 "text": "A Porta do Coração está selada enquanto a Anfitriã reinar no Pavilhão."},
	# Salão do Duque (porta lateral do Palácio, casa que abre): o Duque reabre o salão em hx3_duke_hall
	# Viveiro de Seiva (Brejo das Teias): só nível, sem quest (o Brejo e o Viveiro são opcionais)
	"to_dg_viveiro": {"level": 17, "text": "A raiz se fecha como um punho. A seiva lá dentro queima quem ainda é fraco: volte no nível 17."},
	# Arquivo de Vel'Thar (Campo dos Juramentos; decisão U1 = A): nível 27 + a conversa com a Senna (oj11)
	"to_dg_archive": {"level": 27, "quest": "oj11_senna", "text": "A porta do zigurate tem nomes riscados até a soleira. Sem saber o que se lê lá dentro, ela não abre: fale com a Erudita Senna (nível 27)."},
	# Ato IV (GDD ato4 §2.1, AC4-01): o postigo sul de Lumeria só abre no 50 com o epílogo do Ato III; a volta é livre.
	"to_city_semeadura": {"level": 50, "quest": ACT3_END_QUEST, "text": "O postigo sul está escorado. A Irmã Clara só manda gente para o sul depois que a Manhã chegar a Lumeria."},
	"to_field_living": {"level": 50, "text": "O Comandante fecha o portão leste para quem ainda não tem nível 50: lá fora o trigo come gente."},
	"to_field_spore": {"level": 52, "quest": Q4_WALL, "text": "A porta sul do Forte só abre com a Trincheira reacesa (nível 52). Fale com o Comandante Brena."},
	# Ato V (GDD ato5 §2.1): porta norte de Semeadura no 55 com o epílogo do Ato IV; portão oeste da Concórdia no 55; portão norte
	# no 57 com a Linha segura (hx5_line). As voltas são livres (_act5_free_back).
	"to_city_concordia": {"level": 55, "quest": Q4_EPILOGUE, "text": "A porta norte está trancada. A Comandante Brena só abre para quem viu a colheita voltar (nível 55)."},
	"to_field_ash": {"level": 55, "text": "O portão oeste dá para os Campos de Cinza. A Marechala só deixa sair quem tem nível 55."},
	"to_field_forge": {"level": 57, "quest": Q5_LINE, "text": "O portão norte fica fechado enquanto a Linha de Estacas não estiver segura (nível 57). Fale com o Sargento Aragão."},
	"door_in_duke_hall": {"level": 48, "quest": "hx3_duke_hall", "text": "A porta lateral do Palácio está trancada. O Duque Leopoldo só reabre o salão quando as máscaras forem quebradas."},
}
const MERCHANT_SHOP := ["potion_hp_s", "potion_mp_s", "potion_hp_m", "potion_mp_m", "elixir_might", "elixir_stone", "cap_leather", "boots_leather",
	"rod_t1", "rod_t2", "rod_t3", "rod_t4"]     # varas de pesca (profissoes.md §3.1)
const ZONE_PATH := "res://data/zones/%s.json"

## Masmorra = prefixo dg_ OU entrada em DUNGEON_DEFS (a sala da raide `rift_heart` não tem o prefixo). Densidade de spawn de masmorra.
static func is_dungeon_id(id: String) -> bool:
	return id.begins_with("dg_") or DUNGEON_DEFS.has(id)

static func _v3(a: Array) -> Vector3:
	return Vector3(float(a[0]), 0, float(a[1]))

static func _pts(a: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in a:
		out.append(Vector2(float(p[0]), float(p[1])))
	return out

static func _col(a: Variant, fallback: Color) -> Color:
	return Color(float(a[0]), float(a[1]), float(a[2])) if a is Array else fallback

## Lê data/zones/<id>.json (exportado pelo Blender) num dicionário pronto para _mk.
static func load_zone(id: String) -> Dictionary:
	var f := FileAccess.open(ZONE_PATH % id, FileAccess.READ)
	if f == null:
		push_error("zona sem JSON: " + id)
		return {}
	return zone_from(id, JSON.parse_string(f.get_as_text()))

## O mesmo que load_zone com o JSON já lido (`z` muda: passe uma cópia rasa se ainda for usar o original).
static func zone_from(id: String, z: Dictionary) -> Dictionary:
	var obs: Array = []
	for o in z["obstacles"]:
		var kind: String = o["kind"]
		var d := _ob(kind, float(o["pos"][0]), float(o["pos"][1]), float(o["size"][0]), float(o["size"][1]), float(o["size"][2]),
			_col(o.get("color"), C_STONE if kind != "tree" else C_TREE), float(o.get("rot", 0.0)), bool(o.get("solid", true)))
		if o.has("y"):
			d["pos"].y = float(o["y"])          # só visual (árvore no patamar da montanha); a sim usa x/z
		if not bool(o.get("visible", true)):
			d["hidden"] = true                # só colisão: o visual vem do map_<zona>.glb
		if o.has("roof"):
			d["roof"] = _col(o["roof"], C_ROOF)
		for k in ["if", "unless", "mark", "no_mark"]:          # conquista (WorldState): prop sem colisão que o jogo mostra/esconde, ou colisor do estágio (solid); marca de mundo (R1: Estufa partida)
			if o.has(k):
				d[k] = o[k]
		obs.append(d)
	if CRYSTALS.has(id):                  # cristal de retorno: coluna sólida invisível (o visual é o prop do NPC)
		var cp: Array = CRYSTALS[id]
		var c := _ob("pillar", float(cp[0]), float(cp[1]), 1.1, 2.6, 1.1, C_STONE, 0.0, true)
		c["hidden"] = true
		if CRYSTAL_IF.has(id):            # cristal de estágio: a coluna só colide com ele de pé
			c["if"] = CRYSTAL_IF[id]
		obs.append(c)
	var portals: Array = []
	for p in z["portals"]:
		var label: String = p["label"]
		if p["target_map"] == "field_ruins" and label.begins_with("Ruínas"):
			label = "Bastião da Aurora (Lv 20-30)"     # as Ruínas viraram o Bastião (o JSON de Aldara guarda o nome antigo)
		var pid := str(p["id"])
		var to_map := str(p["target_map"])
		var to_pos: Array = p["target_pos"]
		if r1_wings_ready() and (to_map in R1_WING_MAPS or to_map == "rift_heart"):
			var w := r1_wing_arrival(id, to_map)             # R1 M5: chegada pelo bloco "raid" do JSON da ala
			if not w.is_empty():
				to_pos = w
			if id == "rift_garden" and to_map == "rift_heart":
				to_map = "rift_heart_w1"                     # a porta do Jardim leva à 1ª ala
				to_pos = r1_wing_arrival(id, to_map)
			elif not wing_block(z).is_empty() and pid.begins_with("to_"):
				pid = "wing_" + to_map                       # id único (o "to_rift_heart" é o portão do Jardim: gates_open por id)
		if r2_wings_ready() and (to_map in R2_WING_MAPS or to_map == "hive_heart"):
			var w2 := r1_wing_arrival(id, to_map)            # R2 M6: mesma regra do R1 (bloco de ala do JSON)
			if not w2.is_empty():
				to_pos = w2
			if id == "hive_core" and to_map == "hive_heart":
				to_map = "hive_heart_w1"                     # a Porta do Coração do Ninho leva à 1ª ala
				var a1 := r1_wing_arrival(id, to_map)
				if not a1.is_empty():
					to_pos = a1
			elif not wing_block(z).is_empty() and pid.begins_with("to_"):
				pid = "wing_" + to_map                       # o "to_hive_heart" do Ninho continua o portão da raide
		if r3_wings_ready() and (to_map in R3_WING_MAPS or to_map == "throne_heart"):
			var w3 := r1_wing_arrival(id, to_map)            # R3 M6: mesma regra do R1 (bloco de ala do JSON)
			if not w3.is_empty():
				to_pos = w3
			if id == "throne_citadel" and to_map == "throne_heart":
				to_map = "throne_heart_w1"                   # a Porta do Trono da Cidadela leva à 1ª ala
				var b1 := r1_wing_arrival(id, to_map)
				if not b1.is_empty():
					to_pos = b1
			elif not wing_block(z).is_empty() and pid.begins_with("to_"):
				pid = "wing_" + to_map                       # o "to_throne_heart" da Cidadela continua o portão da raide
		portals.append(_portal(pid, float(p["pos"][0]), float(p["pos"][1]), to_map, float(to_pos[0]), float(to_pos[1]), label))
		if PORTAL_GATES.has(pid):
			portals[-1]["gate"] = PORTAL_GATES[pid]
		elif MARSH_GATES.has(p["id"]):       # Brejo das Teias: portão fora de PORTAL_GATES enquanto o portal não está no JSON da Floresta
			portals[-1]["gate"] = MARSH_GATES[p["id"]]
		elif OATHS_GATES.has(p["id"]):       # Campo dos Juramentos: portão só por nível (campo opcional)
			portals[-1]["gate"] = OATHS_GATES[p["id"]]
		elif ACT4_WP6_GATES.has(p["id"]):    # Ato IV: masmorras/Ninho do WP6 (o portal sai de future_portals quando o mapa entra)
			portals[-1]["gate"] = ACT4_WP6_GATES[p["id"]]
		elif ACT5_WP6_GATES.has(p["id"]):    # Ato V: Arena, Fundição, Cidadela e raide (WP6)
			portals[-1]["gate"] = ACT5_WP6_GATES[p["id"]]
	z["spawners"] = (z["spawners"] as Array) + catalog_spawners(id)     # Restos da Noite e ecos (CATALOG_SPAWNERS)
	var spawners: Array = []
	var dense: float = Balance.SPAWN_COUNT_MULT_DUNGEON if is_dungeon_id(id) or RIFTS.has(id) else Balance.SPAWN_COUNT_MULT     # Fenda (E3) = masmorra
	var more: float = float(Balance.SPAWN_MAP_MULT.get(id, 1.0))     # mapa com gente a mais: conta x mult, raio x √mult
	if is_raid_wing(id):                   # ala de raide: bandos como o mapa foi feito (Balance.RAID_TRASH_MULT)
		dense = Balance.RAID_TRASH_MULT
		more = 1.0
	for s in z["spawners"]:
		var n := int(s["count"])
		var r := float(s["radius"])
		if n > 1:              # chefe único (count 1) continua único
			n = int(round(n * dense * more))
			r *= sqrt(more)
		spawners.append(_sp(mob(s["monster_id"]), float(s["pos"][0]), float(s["pos"][1]), r, n, float(s["respawn"]) * Balance.SPAWN_RESPAWN_MULT))
		if s.has("emerge"):            # chefe que sai da água: [x, z, raio] do lago
			spawners[-1]["emerge"] = s["emerge"]
		if s.has("route"):             # ronda: o líder (e a escolta dele) percorre estes pontos
			spawners[-1]["route"] = (s["route"] as Array).map(func(q): return _v3(q))
		for k in ["if", "unless", "mark", "no_mark"]:     # conquista (WorldState): spawner que só vale antes/depois de uma quest (ou com uma marca de mundo)
			if s.has(k):
				spawners[-1][k] = s[k]
	spawners.append_array(mob_patrols(id))   # rondas de monstro do catálogo (MOB_PATROLS)
	var hangouts: Array = []
	for h in z["hangouts"]:
		hangouts.append(_v3(h))
	var gates: Array = []
	for g in z["town"]["gates"]:
		gates.append(_v3(g))
	var roads: Array = []
	for r in z["roads"]:
		roads.append({"kind": r["kind"], "w": float(r["w"]), "pts": _pts(r["pts"]), "r": float(r.get("r", 0.0))})
	var road_events: Array = []          # pontos de evento de estrada (SPAWN_event_* do build; RoadEventSystem)
	for ev in z.get("events", []):
		road_events.append({"kind": str(ev["kind"]), "pos": _v3(ev["pos"]), "mob": str(ev.get("mob", ""))})
	var places: Array = []
	for p in z.get("places", []):
		places.append({"id": p["id"], "type": p["type"], "pos": _v3(p["pos"]), "style": str(p.get("style", ""))})
	var water: Array = []
	for w in z["water"]:
		if w["kind"] == "lake":
			water.append({"kind": "lake", "pos": Vector2(float(w["pos"][0]), float(w["pos"][1])), "r": float(w["r"])})
			if w.has("shore"):           # mar (Ato II): faixa de areia sem grama
				water[-1]["shore"] = float(w["shore"])
		else:
			water.append({"kind": w["kind"], "w": float(w["w"]), "pts": _pts(w["pts"])})
		if w.has("material"):
			water[-1]["material"] = str(w["material"])
	var water_tints := {}                  # água com cor própria da zona (mangue): material -> cor do Blender
	for k in z.get("water_tints", {}):
		water_tints[str(k)] = _col(z["water_tints"][k], Color.WHITE)
	var raid := {}
	if is_raid_route(z.get("raid")):   # investida: rota do JSON (Blender) + levas e falas daqui (RAIDS); bloco de ala da raide (R1) não
		var r: Dictionary = z["raid"]
		raid = _mob_raid(RAIDS.get(id, {}).duplicate(true))
		raid["from"] = _v3(r["from"])
		raid["target"] = _v3(r["target"])
		raid["radius"] = float(r["radius"])
		raid["route"] = (r["route"] as Array).map(func(q): return _v3(q))
	var raids: Array = []
	for r in z.get("raids", []):       # cidade atacada por vários lados: uma rota por lado, levas em RAIDS[<mapa>][<lado>]
		var d: Dictionary = _mob_raid((RAIDS.get(id, {}) as Dictionary).get(str(r["side"]), {}).duplicate(true))
		d["side"] = str(r["side"])
		d["from"] = _v3(r["from"])
		d["target"] = _v3(r["target"])
		d["radius"] = float(r["radius"])
		d["route"] = (r["route"] as Array).map(func(q): return _v3(q))
		for k in ["if", "unless"]:
			if r.has(k):
				d[k] = r[k]
		if raid.is_empty():
			raid = d
		else:
			raids.append(d)
	var assaults: Array = []
	for a in z.get("assaults", []):    # levas aliadas que marcham (WorldState): rota do JSON + tropa e ritmo de ASSAULTS
		var d: Dictionary = (ASSAULTS.get(id, {}) as Dictionary).get(str(a["id"]), {}).duplicate(true)
		d["id"] = str(a["id"])
		d["from"] = _v3(a["from"])
		d["target"] = _v3(a["target"])
		d["radius"] = float(a.get("radius", 10.0))
		d["route"] = (a["route"] as Array).map(func(q): return _v3(q))
		assaults.append(d)
	var fx: Array = []
	for mk in z.get("fx", []):         # marcadores de efeito (fumaça/fogo do Cerco Vivo): só apresentação
		var d := {"kind": str(mk["kind"]), "pos": _v3(mk["pos"])}
		for k in ["if", "unless"]:
			if mk.has(k):
				d[k] = mk[k]
		fx.append(d)
	_place_reach(places, portals)
	return {"size": Vector2(float(z["size"][0]), float(z["size"][1])), "spawn_point": _v3(z["spawn"]), "obstacles": obs, "raid": raid,
		"raids": raids, "assaults": assaults, "fx": fx,
		"portals": portals, "spawners": spawners, "bot_hangouts": hangouts, "npc_pos": z["npcs"],
		"town_center": _v3(z["town"]["center"]), "town_radius": float(z["town"]["radius"]), "town_gates": gates,
		"roads": roads, "water": water, "water_tints": water_tints, "model": "map_" + id, "places": places, "road_events": road_events,
		"boss_points": boss_points_all(z)}

## boss_hint do JSON (um dicionário ou uma lista deles) achatado para MapDef.boss_points: cada lista de pontos [[x, z], ...] e cada
## ponto [x, z] vira chave -> [[x, z], ...] (e "<id do chefe>:<chave>"); a posição do chefe fica em "<id do chefe>".
## Ex.: {"id": "boss_vessaline", "pos": [0, 40], "vess_retreat": [0, 54], "buds": [[10, 40], ...]} ->
## {"boss_vessaline": [[0, 40]], "vess_retreat": [[0, 54]], "boss_vessaline:vess_retreat": [[0, 54]], "buds": [...], ...}.
## Pontos de todos os blocos de chefe do JSON ("boss_hint" e "boss_hint_<chefe>", ex. boss_hint_vessaline da Estufa).
static func boss_points_all(z: Dictionary) -> Dictionary:
	var out := boss_points_of(z.get("boss_hint", []))
	for k in z:
		if str(k).begins_with("boss_hint_"):
			out.merge(boss_points_of(z[k]), true)
	return out

static func boss_points_of(hint: Variant) -> Dictionary:
	var out := {}
	var rows: Array = hint if hint is Array else ([hint] if hint is Dictionary else [])
	for b in rows:
		if not (b is Dictionary):
			continue
		var bid := str((b as Dictionary).get("id", ""))
		for k in b:
			var v: Variant = (b as Dictionary)[k]
			if not (v is Array) or (v as Array).is_empty():
				continue
			var pts: Array = []
			if (v as Array)[0] is Array:
				for q in v:
					if q is Array and (q as Array).size() >= 2 and (q[0] is float or q[0] is int):
						pts.append([float(q[0]), float(q[1])])
			elif (v as Array).size() >= 2 and (v[0] is float or v[0] is int) and (v[1] is float or v[1] is int):
				pts.append([float(v[0]), float(v[1])])
			if pts.is_empty():
				continue
			var key := bid if str(k) == "pos" and bid != "" else str(k)
			if str(k) != "pos":
				out[key] = pts
				if bid != "":
					out["%s:%s" % [bid, k]] = pts
			elif bid != "":
				out[bid] = pts
	return out

## Bonecos de treino (monstro `training_dummy`, MonsterDef.dummy): [x, z] por mapa, um spawner fixo (raio 0) por boneco.
## Aldara: no pátio de treino do Quartel, ao norte da praça (`dummies` do town.centerpiece do JSON; há check).
const TRAINING_DUMMIES := {
	"city_aldara": [[-7.6, -20.3], [-10.4, -22.7], [-12.4, -19.7]],
}

static func training_dummies(map_id: String) -> Array:
	var out: Array = []
	for p in TRAINING_DUMMIES.get(map_id, []):
		out.append(_sp("training_dummy", float(p[0]), float(p[1]), 0.0, 1, 5.0))
	return out

static func _aldara() -> MapDef:
	var z := load_zone("city_aldara")
	z["spawners"] = (z["spawners"] as Array) + training_dummies("city_aldara")
	var npcs: Array = []
	var npc_pos: Dictionary = z.get("npc_pos", {})
	for nid in ALDARA_NPCS:
		var n: Array = ALDARA_NPCS[nid]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		npcs.append(_npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]), MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if nid == "merchant" else []))
	npcs.append_array(_place_npcs("city_aldara", npc_pos))
	npcs.append_array(crystal_npc("city_aldara"))
	npcs.append_array(trainer_npc("city_aldara"))
	npcs.append_array(intendant_npc("city_aldara"))
	npcs.append_array(auction_npc("city_aldara"))
	npcs.append_array(lapidary_npc("city_aldara"))     # Lapidário (gems)
	npcs.append_array(arena_master_npc("city_aldara"))     # Arena PvP (ArenaPvpSystem)
	npcs.append_array(villagers())
	npcs.append_array(living_npcs(LIVING_NPCS["city_aldara"]))
	npcs.append_array(festival("city_aldara"))
	z["portals"] = (z["portals"] as Array) + _door_portals(_interior_doors(z))
	z.erase("npc_pos")
	z.merge({
		"id": "city_aldara", "name": "Vale de Aldara", "is_town": true, "level_range": Vector2i(1, 10),
		"ground_color": Color(0.48, 0.68, 0.38), "ground_color_alt": Color(0.44, 0.63, 0.35), "ambient": Color(0.97, 0.94, 0.86), "sun_energy": 1.28,
		"bot_population": 13, "npcs": npcs,     # bots: era 22 (2026-11-18 playtest: praça cheia, um mapa só)
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Floresta Sombria: tools/blender/zones/build_field_forest.py (Posto dos Caçadores murado no hub, sob cerco élfico).
static func _forest() -> MapDef:
	var z := load_zone("field_forest")
	var p: Array = z["npc_pos"].get("ranger_post", [0.0, 0.0, 180.0])
	if (z["road_events"] as Array).is_empty():         # faixa élfica viva: pontos do catálogo até o build gravar (BLENDER REQUEST)
		z["road_events"] = catalog_event_points("field_forest")
	var extra := _place_npcs("field_forest", z["npc_pos"]) + forest_npcs(z["npc_pos"]) + villagers(POST_VILLAGERS) + living_npcs(LIVING_NPCS["field_forest"]) + crystal_npc("field_forest") + trainer_npc("field_forest")
	for d in extra:                       # Cerco: reserva que corre ao portão atacado
		if FOREST_SIEGE_RESPONDERS.has(str(d.get("id", ""))):
			d["responder"] = true
		if str(d.get("id", "")) == "post_l_husband":
			d["if"] = bento_home()        # sem o Brejo no jogo não há carta: vale só o Rei
	z["siege"] = SIEGE["field_forest"]
	z.erase("npc_pos")
	z.merge({
		"id": "field_forest", "name": "Floresta Sombria", "is_town": false, "hub": true, "level_range": Vector2i(10, 20),
		"ground_color": Color(0.36, 0.52, 0.34), "ground_color_alt": Color(0.32, 0.48, 0.31), "ambient": Color(0.75, 0.85, 0.8), "sun_energy": 0.95,
		"bot_population": 6, "conquest_vis": POSTO_CONQUEST_VIS.duplicate(true),
		"npcs": [_npc("ranger_post", "Ranger Teo", float(p[0]), float(p[1]), "quest", Color(0.5, 0.75, 0.55),
			["Ninhos de aranha a noroeste e no sudoeste, perto do pântano. Os bandidos se fecharam na paliçada a nordeste; ents no bosque a sudeste.",
			"A Árvore-Mãe ao norte se vê de qualquer lugar. Atrás dela, a garganta dos elfos: é de lá que vêm as investidas.", "Não lute com o Chefe sozinho abaixo do nível 17."], float(p[2]))] + extra,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Mata dos Zumbidos (4-8, ramo lateral): tools/blender/zones/build_field_hollow.py. Acampamento dos mateiros sem muro nem cristal.
const HOLLOW_NPCS := {
	"hollow_brena": ["Mateira Brena", "quest", Color(0.55, 0.62, 0.35), ["Somos mateiros: mel, couro e lenha. A mata dava para todo mundo até as vespas grandes chegarem.", "Fique nas trilhas. Entre as árvores o urso te vê antes de você ver ele."]],
	"hollow_osvaldo": ["Apicultor Osvaldo", "quest", Color(0.9, 0.75, 0.35), ["Abelha boa não pica sem motivo. Vespa pica por esporte.", "Meu mel adoça metade do pão de Aldara. A Padeira Rosa que o diga."]],
	"hollow_rui": ["Caçador Rui", "quest", Color(0.5, 0.4, 0.3), ["Urso pardo é lento até não ser mais. Nunca dê as costas.", "Do leste para o nordeste é terra de urso. A toca grande, então, nem pensar."]],
	"hollow_apprentice": ["Aprendiz Tavinho", "quest", Color(0.75, 0.7, 0.45), ["Shhh! Elas ouvem a gente!", "A Brena vai me matar. Se as vespas não matarem antes."]],
}

static func _hollow() -> MapDef:
	var z := load_zone("field_hollow")
	var npcs: Array = []
	for nid in HOLLOW_NPCS:
		var n: Array = HOLLOW_NPCS[nid]
		var p: Array = z["npc_pos"].get(nid, [0.0, 0.0, 180.0])
		npcs.append(_npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2])))
	z.erase("npc_pos")
	z.merge({
		"id": "field_hollow", "name": "Mata dos Zumbidos", "is_town": false, "level_range": Vector2i(4, 8),
		"ground_color": Color(0.3, 0.45, 0.29), "ground_color_alt": Color(0.27, 0.41, 0.26), "ambient": Color(0.78, 0.86, 0.74), "sun_energy": 0.95,
		"bot_population": 3, "npcs": npcs,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Praia dos Caranguejos (3-8, área de farm ao sul do Vale): tools/blender/zones/build_field_crab_beach.py. Enseada com a baía a
## oeste; chegada e rancho do Pescador Joca na ponta norte (sem muro nem cristal), Recife do Rei na ponta sul (o Caranguejo-Rei
## sai do mar: spawner com `emerge`). Matilhas de `crab`, `crab_hermit` e `crab_sand` pela praia e pelas dunas (contagens no build,
## x Balance.SPAWN_MAP_MULT na sim). O Joca dá as caçadas repetíveis da praia (QuestsCatalog.HUNT_GIVERS) e os Cascos para a Rede.
const BEACH_NPCS := {
	"beach_fisher": ["Pescador Joca", "quest", Color(0.36, 0.56, 0.7), ["Trinta anos de rede e nunca vi tanta pinça numa praia só. Bom pra você, ruim pro meu píer.",
		"Casco de caranguejo dá o melhor peso de rede que existe. Traga os que achar, eu pago sempre.",
		"O grandão sai do mar lá na ponta sul, onde ficam as costelas do bicho velho. Não vá sozinho."]],
}

static func _crab_beach() -> MapDef:
	var z := load_zone("field_crab_beach")
	var npcs: Array = []
	for nid in BEACH_NPCS:
		var n: Array = BEACH_NPCS[nid]
		var p: Array = z["npc_pos"].get(nid, [0.0, 0.0, 180.0])
		npcs.append(_npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2])))
	z.erase("npc_pos")
	z.merge({
		"id": "field_crab_beach", "name": "Praia dos Caranguejos", "is_town": false, "level_range": Vector2i(3, 8),
		"ground_color": Color(0.7, 0.71, 0.46), "ground_color_alt": Color(0.65, 0.67, 0.43), "ambient": Color(0.96, 0.96, 0.92), "sun_energy": 1.2,     # capim de duna, luz de praia
		"bot_population": 2, "npcs": npcs,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Brejo das Teias (12-16, campo opcional ao sul da Floresta; GDD design/gdd/brejo-das-teias.md): tools/blender/zones/build_field_marsh.py.
## Palafitas do Brejo no centro (sem muro nem cristal), Charco dos Sapos (O), Mata das Teias (NE), Cais dos Contrabandistas (SO),
## Ponta da Bocarra (SE, mini-chefe), Viveiro de Seiva reservado (L, future_portals). O mapa só entra quando o JSON do Brejo existe
## E o da Floresta já tem a garganta sul (`arrive_from_field_marsh`): antes disso nada do Brejo aparece (quests também esperam).
const MARSH_ID := "field_marsh"
const MARSH_NPCS := {
	"marsh_guide": ["Barqueira Ondina", "quest", Color(0.45, 0.58, 0.55), ["Charco dos sapos a oeste, teias a nordeste, contrabandista no canal do sudoeste. A Bocarra fica na ponta da lagoa: dessa ninguém chega perto.", "Ande nas tábuas e nas trilhas. Lama funda segura a bota e a aranha não espera."]],
	"marsh_merchant": ["Mascate Lino", "merchant", Color(0.75, 0.62, 0.4), ["Aqui embaixo se paga em seda e couro de sapo. Poção eu tenho, troco não.", "Tudo o que sobe o canal passa por mim. Quase tudo."]],
}
## Portão do portal da Floresta para o Brejo (só por nível: o Brejo é opcional). Lido no load_zone ao lado de PORTAL_GATES.
const MARSH_GATES := {"to_field_marsh": {"level": 12, "text": "A Soldada Meri barra a trilha do sul: \"Lá embaixo é sapo do tamanho de boi. Volte no nível 12.\""}}

## O Brejo está pronto para a sim: JSON da zona exportado e garganta sul da Floresta no JSON dela.
static func marsh_ready() -> bool:
	if not FileAccess.file_exists(ZONE_PATH % MARSH_ID) or not FileAccess.file_exists(ZONE_PATH % "field_forest"):
		return false
	return FileAccess.get_file_as_string(ZONE_PATH % "field_forest").contains("arrive_from_field_marsh")

## Viveiro de Seiva (17-19): a masmorra entra quando o Blender exportou o JSON dela (o portal do Brejo sai de future_portals
## na mesma leva). Antes disso nada do Viveiro aparece (quests também esperam).
const VIVEIRO_ID := "dg_viveiro"

## R1 Coração da Fenda (M5): as duas alas novas (JSON do Blender, build_raid.py/raid_r1.py).
const R1_WING_MAPS := ["rift_heart_w1", "rift_heart_w2"]
static var _r1_ready := -1
static func r1_wings_ready() -> bool:
	if _r1_ready < 0:
		_r1_ready = 1 if R1_WING_MAPS.all(func(m): return FileAccess.file_exists(ZONE_PATH % m)) else 0
	return _r1_ready == 1

## Chegada em `to_map` vindo de `from_map` pelo bloco "raid" do JSON da ala: `arrive` (vindo da anterior/de fora) ou `arrive_back`
## (voltando da seguinte). [] = sem bloco.
static var _raid_blocks := {}
static func r1_wing_arrival(from_map: String, to_map: String) -> Array:
	if not _raid_blocks.has(to_map):
		_raid_blocks[to_map] = wing_block(act3_zone_data(to_map))
	var r: Dictionary = _raid_blocks[to_map]
	if r.is_empty():
		return []
	var back := str(r.get("next", "")) == from_map and from_map != ""
	var at: Variant = r.get("arrive_back" if back else "arrive", [])
	return at if at is Array and (at as Array).size() >= 2 else []

## Mapa é ala de alguma raide do RAID_LADDER (R1/R2/R3). Ex.: is_raid_wing("hive_heart") = true.
static func is_raid_wing(map_id: String) -> bool:
	for r in RAID_LADDER:
		for w in RAID_LADDER[r]["wings"]:
			if str(w["map"]) == map_id:
				return true
	return false

## Bloco de ala de raide do JSON (R1 M5): `raid_wing`, ou o `raid` antigo quando tem `wing` (e não é rota de investida). {} = não é ala.
## Ex.: rift_heart_w1.json -> {"id": "rift_heart", "wing": 1, "next": "rift_heart_w2", "arrive": [...], ...}.
static func wing_block(z: Dictionary) -> Dictionary:
	var w: Variant = z.get("raid_wing", null)
	if w is Dictionary:
		return w
	var r: Variant = z.get("raid", null)
	if r is Dictionary and (r as Dictionary).has("wing") and not is_raid_route(r):
		return r
	return {}

## O `raid` do JSON é uma rota de investida (from, target, radius, route), não o bloco de ala da raide.
static func is_raid_route(r: Variant) -> bool:
	return r is Dictionary and ["from", "target", "radius", "route"].all(func(k): return (r as Dictionary).has(k))

## R2 Coração da Colmeia (M6): as duas alas novas (JSON do Blender). Sem elas a R2 é a ala de hoje (RAID_LADDER filtra as alas).
const R2_WING_MAPS := ["hive_heart_w1", "hive_heart_w2"]
static func r2_wings_ready() -> bool:
	return R2_WING_MAPS.all(func(m): return FileAccess.file_exists(ZONE_PATH % m))

## O salão novo da 3ª ala (Câmara da Crisálida) está no JSON do hive_heart quando ele traz o spawner da Crisálida.
## Antes disso a Crisálida nasce em Balance.R2_CHRYS_FALLBACK_AT (corredor de hoje) com os pontos de R2_HINT_FALLBACK.
static func r2_hall_ready() -> bool:
	return FileAccess.get_file_as_string(ZONE_PATH % "hive_heart").contains("boss_r2_chrysalis")

## NPCs da entrada da raide R2 que moram na 1ª ala: id -> [dx, dz, olhar] a partir da chegada; SPAWN_npc_<id> do JSON vence.
const R2_WING_NPCS := {"raid55_warden": [4.0, -3.0, 135.0]}

## R3 O Trono Rubro (M6): as duas alas novas (JSON do Blender). Sem elas a R3 é a ala de hoje (RAID_LADDER filtra as alas).
const R3_WING_MAPS := ["throne_heart_w1", "throne_heart_w2"]
static func r3_wings_ready() -> bool:
	return R3_WING_MAPS.all(func(m): return FileAccess.file_exists(ZONE_PATH % m))

## O Salão das Oferendas (3ª ala) está no JSON do throne_heart quando ele traz o spawner do Arauto da raide.
## Antes disso o Arauto nasce em Balance.R3_HERALD_FALLBACK_AT (corredor de hoje) com os pontos de R3_HINT_FALLBACK.
static func r3_hall_ready() -> bool:
	return FileAccess.get_file_as_string(ZONE_PATH % "throne_heart").contains("boss_r3_herald")

## NPCs da entrada da raide R3 que moram na 1ª ala (como R2_WING_NPCS).
const R3_WING_NPCS := {"raid60_warden": [4.0, -3.0, 135.0]}

## NPCs de `table` (id -> [dx, dz, olhar] da chegada) para a 1ª ala de uma raide; os dados de nome/falas vêm de PLACE_NPCS[raid_map].
static func _wing_entry_npcs(z: Dictionary, raid_map: String, table: Dictionary) -> Array:
	var pos: Dictionary = (z["npc_pos"] as Dictionary).duplicate()
	var sp: Vector3 = z["spawn_point"]
	for nid in table:
		if not pos.has(nid):
			var o: Array = table[nid]
			pos[nid] = [sp.x + float(o[0]), sp.z + float(o[1]), float(o[2])]
	var out: Array = []
	for n in _place_npcs(raid_map, pos):
		if table.has(str(n["id"])):
			out.append(n)
	return out

## NPCs da entrada da raide R1 que moram na 1ª ala: id -> [dx, dz, olhar] a partir da chegada (`spawn` do JSON); SPAWN_npc_<id> do JSON vence.
const R1_WING_NPCS := {"raid50_warden": [4.0, -3.0, 135.0]}

static func _r1_entry_npcs(z: Dictionary) -> Array:
	var pos: Dictionary = (z["npc_pos"] as Dictionary).duplicate()
	var sp: Vector3 = z["spawn_point"]
	for nid in R1_WING_NPCS:
		if not pos.has(nid):
			var o: Array = R1_WING_NPCS[nid]
			pos[nid] = [sp.x + float(o[0]), sp.z + float(o[1]), float(o[2])]
	var out: Array = []
	for n in _place_npcs("rift_heart", pos):
		if R1_WING_NPCS.has(str(n["id"])):
			out.append(n)
	return out

static func viveiro_ready() -> bool:
	return FileAccess.file_exists(ZONE_PATH % VIVEIRO_ID) and marsh_ready()

## Arquivo de Vel'Thar (27-29, GDD design/gdd/arquivo-de-velthar.md): entra quando o Blender exportou o JSON dele E o Campo
## dos Juramentos está na sim (o portal do Campo sai de future_portals na mesma leva). Antes disso nada do Arquivo aparece.
const ARCHIVE_ID := "dg_archive"

static func archive_ready() -> bool:
	return FileAccess.file_exists(ZONE_PATH % ARCHIVE_ID) and oaths_ready()

# ---------------------------------------------------------------------------
## Campo dos Juramentos (24-28, campo opcional atrás da Escavação da Vera, SE do Bastião; GDD design/gdd/campo-dos-juramentos.md):
## tools/blender/zones/build_field_oaths.py. Acampamento da Vigília no centro (sem muro nem cristal), Cemitério dos Cavaleiros (O),
## Ruas Afundadas (NE), Vala dos Cavadores (SO, camp), Colina do Estandarte (SE, Sir Edran), Zigurate do Arquivo reservado (L,
## future_portals). Entra quando o JSON do Campo existe E o do Bastião tem a garganta (`arrive_from_field_oaths`).
const OATHS_ID := "field_oaths"
## Sir Malcom só existe livre depois da Fortaleza dos Ossos (o preso de FORT_NPCS some na retomada): nunca dois ao mesmo tempo.
const OATHS_MALCOM_IF := "dw_bones_boss"
const OATHS_NPCS := {
	"oaths_guide": ["Batedora Cândida", "quest", Color(0.62, 0.58, 0.42), ["Os mortos ficam nas fileiras deles. Os vivos cavam. Desconfie dos vivos.", "Cemitério a oeste, ruas afundadas a nordeste, a vala dos cavadores a sudoeste. Na colina do sudeste ninguém sobe sozinho."]],
	"oaths_merchant": ["Vivandeira Rosália", "merchant", Color(0.72, 0.6, 0.45), ["Água benta acabou. Tenho poção e pão duro.", "Compro o que você tirar dos mortos. Eles não reclamam, e eu não pergunto."]],
	"oaths_malcom": ["Sir Malcom", "quest", Color(0.78, 0.7, 0.45), ["Enterramos o Vorhag aqui. Um caixão leve demais.", "Jurei à Aurora antes de Vorhag jurar à noite. Fomos irmãos. Quero saber por quê."]],
}
## Portão do portal do Bastião para o Campo (só por nível: o Campo é opcional). Lido no load_zone ao lado de PORTAL_GATES.
const OATHS_GATES := {"to_field_oaths": {"level": 24, "text": "Vera segura a lanterna na boca da vala: \"Do outro lado tem cavaleiro morto que ainda marcha em fila. Volte no nível 24.\""}}

## O Campo está pronto para a sim: JSON da zona exportado e garganta SE do Bastião no JSON dele.
static func oaths_ready() -> bool:
	if not FileAccess.file_exists(ZONE_PATH % OATHS_ID) or not FileAccess.file_exists(ZONE_PATH % "field_ruins"):
		return false
	return FileAccess.get_file_as_string(ZONE_PATH % "field_ruins").contains("arrive_from_field_oaths")

static func _oaths() -> MapDef:
	var z := load_zone(OATHS_ID)
	var npcs: Array = []
	for nid in OATHS_NPCS:
		var n: Array = OATHS_NPCS[nid]
		var p: Array = z["npc_pos"].get(nid, [0.0, 0.0, 180.0])
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			["potion_hp_s", "potion_hp_m", "potion_mp_s", "potion_mp_m"] if n[1] == "merchant" else [])
		if nid == "oaths_malcom":
			d["if"] = OATHS_MALCOM_IF
		npcs.append(d)
	npcs.append_array(_place_npcs(OATHS_ID, z["npc_pos"]))
	z.erase("npc_pos")
	z.merge({
		"id": OATHS_ID, "name": "Campo dos Juramentos", "is_town": false, "level_range": Vector2i(24, 28),
		"ground_color": Color(0.52, 0.52, 0.44), "ground_color_alt": Color(0.48, 0.48, 0.41), "ambient": Color(0.78, 0.78, 0.84), "sun_energy": 0.88,     # capim seco cinza (= loading_art.ZONES)
		"bot_population": 3, "npcs": npcs,
	})
	return _mk(z)

static func _marsh() -> MapDef:
	var z := load_zone(MARSH_ID)
	var npcs: Array = []
	for nid in MARSH_NPCS:
		var n: Array = MARSH_NPCS[nid]
		var p: Array = z["npc_pos"].get(nid, [0.0, 0.0, 180.0])
		npcs.append(_npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			["potion_hp_s", "potion_hp_m", "potion_mp_s", "potion_mp_m"] if n[1] == "merchant" else []))
	npcs.append_array(_place_npcs(MARSH_ID, z["npc_pos"]))
	z.erase("npc_pos")
	z.merge({
		"id": MARSH_ID, "name": "Brejo das Teias", "is_town": false, "level_range": Vector2i(12, 16),
		"ground_color": Color(0.3, 0.38, 0.27), "ground_color_alt": Color(0.27, 0.35, 0.25), "ambient": Color(0.74, 0.82, 0.74), "sun_energy": 0.9,
		"bot_population": 3, "npcs": npcs,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Bosque dos Xamãs (14-18, ramo lateral a leste da Floresta): tools/blender/zones/build_field_grove.py. Posto da Guardiã sem muro
## nem cristal na entrada; aldeia hostil dos xamãs no centro-leste, bosque do Arquidruida ao sudeste.
const GROVE_NPCS := {
	"grove_warden": ["Guardiã Aiyra", "quest", Color(0.45, 0.6, 0.4), ["Eles não eram assim. O Arquidruida ensinou a virar bicho e esqueceram como voltar a ser gente.", "Se um xamã começar a girar folhas em volta do corpo, decida rápido: urso, lobo ou gavião."]],
	"grove_herbalist": ["Herbalista Jurema", "quest", Color(0.7, 0.75, 0.45), ["Pena, casca e pele pintada: com isso eu faço o unguento que tira o cheiro de bicho de você.", "O gavião foge quando você chega perto. Não corra atrás dele no meio da aldeia."]],
	"grove_scout": ["Batedor Caíque", "quest", Color(0.5, 0.45, 0.35), ["Os Chamadores ficam atrás, batendo tambor, e os bichos vêm por eles. Mate o tambor primeiro.", "O lobo some no mato antes de morder. Se ficar quieto demais, levante a guarda."]],
}

static func _grove() -> MapDef:
	var z := load_zone("field_grove")
	var npcs: Array = []
	for nid in GROVE_NPCS:
		var n: Array = GROVE_NPCS[nid]
		var p: Array = z["npc_pos"].get(nid, [0.0, 0.0, 180.0])
		npcs.append(_npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2])))
	z.erase("npc_pos")
	z.merge({
		"id": "field_grove", "name": "Bosque dos Xamãs", "is_town": false, "level_range": Vector2i(14, 18),
		"ground_color": Color(0.25, 0.42, 0.36), "ground_color_alt": Color(0.23, 0.39, 0.33), "ambient": Color(0.74, 0.84, 0.8), "sun_energy": 0.9,
		"bot_population": 3, "npcs": npcs,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Cidade Élfica: tools/blender/zones/build_elf_city.py (anel élfico em volta da Árvore-Mãe Ancestral; cerco humano na entrada sul).
## Grupos de dentro do anel da Cidade Élfica (pedido 2026-11-19: "na cidade mesmo deveria ter mais inimigos"): [x, z, [[monstro, quantos], ...]].
## Pontos andáveis achados no mapa, longe de NPCs, das rotas dos sargentos e da entrada do Coração; um spawner por tipo no mesmo ponto.
const ELF_CITY_GROUPS := [
	[0.0, 26.0, [["elf_warrior", 2], ["elf_archer", 1]]], [-26.0, 0.0, [["elf_warrior", 1], ["elf_archer", 1], ["elf_warden", 1]]],
	[27.7, -16.0, [["elf_warrior", 2], ["elf_archer", 1]]], [-15.0, 41.3, [["elf_warrior", 1], ["elf_archer", 1], ["elf_warden", 1]]],
	[-28.3, -33.7, [["elf_warrior", 2], ["elf_archer", 1]]], [15.0, -41.3, [["elf_warrior", 1], ["elf_archer", 1], ["elf_warden", 1]]],
]

static func elf_city_groups() -> Array:
	var out: Array = []
	for g in ELF_CITY_GROUPS:
		for m in g[2]:
			out.append(_sp(str(m[0]), float(g[0]), float(g[1]), 3.0, int(m[1]), 30.0 * Balance.SPAWN_RESPAWN_MULT))
	return out

static func _elf_city() -> MapDef:
	var z := load_zone("elf_city")
	z["spawners"] = (z["spawners"] as Array) + elf_city_groups()
	var extra := _place_npcs("elf_city", z["npc_pos"]) + villagers(ELF_CITIZENS) + trainer_npc("elf_city") + living_npcs(LIVING_NPCS["elf_city"])
	if (z["road_events"] as Array).is_empty():
		z["road_events"] = catalog_event_points("elf_city")
	z.erase("npc_pos")
	z.merge({
		"id": "elf_city", "name": "Cidade Élfica", "is_town": false, "level_range": Vector2i(17, 21),
		"ground_color": Color(0.42, 0.6, 0.44), "ground_color_alt": Color(0.38, 0.56, 0.41), "ambient": Color(0.82, 0.95, 0.86), "sun_energy": 1.05,
		"bot_population": 5, "npcs": extra, "conquest_vis": ELF_CONQUEST_VIS.duplicate(true),
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Ruínas de Vel'Thar: tools/blender/zones/build_field_ruins.py (praça antiga da erudita no hub).
static func _ruins() -> MapDef:
	var z := load_zone("field_ruins")
	var p: Array = z["npc_pos"].get("ruins_scholar", [0.0, 0.0, 180.0])
	if (z["road_events"] as Array).is_empty():         # faixa da Aurora viva: pontos do catálogo até o build gravar (BLENDER REQUEST)
		z["road_events"] = catalog_event_points("field_ruins")
	var garrison := dawn_garrison(z["npc_pos"])
	for d in garrison:                                   # reserva do cerco (SiegeSystem._responders)
		if DAWN_SIEGE_RESPONDERS.has(str(d["id"])):
			d["responder"] = true
	var extra := _place_npcs("field_ruins", z["npc_pos"]) + dawn_services(z["npc_pos"]) + garrison + crystal_npc("field_ruins") + trainer_npc("field_ruins") + intendant_npc("field_ruins") + festival("field_ruins") + living_npcs(LIVING_NPCS["field_ruins"])
	var bp: Array = z["npc_pos"].get("port_captain_bren", [0.0, 0.0, 180.0])
	extra.append(_npc("port_captain_bren", BREN[0], float(bp[0]), float(bp[1]), BREN[1], BREN[2], BREN[3], float(bp[2])))
	z.erase("npc_pos")
	z.merge({
		"id": "field_ruins", "name": "Bastião da Aurora", "is_town": false, "hub": true, "level_range": Vector2i(20, 30), "sortie": SORTIES["field_ruins"],
		"siege": SIEGE["field_ruins"],
		"conquest_vis": DAWN_CONQUEST_VIS,
		"ground_color": Color(0.55, 0.56, 0.46), "ground_color_alt": Color(0.5, 0.52, 0.43), "ambient": Color(0.78, 0.78, 0.86), "sun_energy": 0.9,
		"bot_population": 3,     # 2026-11-18 playtest: era 6
		"npcs": [_npc("ruins_scholar", "Erudita Senna", float(p[0]), float(p[1]), "quest", Color(0.8, 0.75, 0.9),
			["Estudo os mortos para a Alta Sacerdotisa. Cada fortaleza tem um senhor, e cada senhor um ponto fraco.",
			"A cripta ao norte é mais velha que a cidade. O Senhor dela ainda dá ordens lá embaixo."], float(p[2]))] + extra,
	})
	return _mk(z)

# ---------------------------------------------------------------------------
## Porto Esperança (Ato II): tools/blender/zones/build_city_port.py. Hub da Costa: cristal, serviços, taverna que abre,
## navio de volta ao Bastião (portal sem portão), Cerco Vivo dos ginetes (SIEGE: trechos da paliçada, levas, assédio, batedores).
static func _port() -> MapDef:
	var z := load_zone("city_port")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs: Array = []
	for nid in PORT_NPCS:
		var n: Array = PORT_NPCS[nid]
		var ex: Dictionary = n[4]
		var p: Array = npc_pos.get(nid, [0.0, 0.0, 180.0])
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if ex.get("shop", "") == "merchant" else [])
		if ex.has("if"):
			d["if"] = ex["if"]
		npcs.append(d)
	for nid in PORT_EXTRA_NPCS:                           # mestres de ascensão e o memorial
		var n: Array = PORT_EXTRA_NPCS[nid]
		var ex: Dictionary = n[7]
		var d := _npc(nid, n[0], float(n[4]), float(n[5]), n[1], n[2], n[3], float(n[6]))
		if ex.has("if"):
			d["if"] = ex["if"]
		if ex.has("model"):
			d["model"] = ex["model"]
		d["look_seed"] = 500 + nid.length() * 11
		npcs.append(d)
	npcs.append_array(trainer_npc("city_port"))
	npcs.append_array(auction_npc("city_port"))
	npcs.append_array(lapidary_npc("city_port"))     # Lapidário (gems)
	npcs.append_array(festival("city_port", FESTIVAL_ACT2, VICTORY2_QUEST))   # fim do Ato II
	for d in dawn_garrison(npc_pos, "port_g_"):           # guarnição: Balance.PORT_GUARD_POWER (vida ainda x PORT_GUARD_HP)
		d["hp_power"] = Balance.PORT_GUARD_HP
		if not str(d["id"]).contains("crossbow"):         # lanceiros e cavaleiro do portão também acodem a brecha; os besteiros ficam (portão nunca vazio)
			d["responder"] = true
		if not is_equal_approx(Balance.PORT_GUARD_POWER, 1.0):
			d["power"] = Balance.PORT_GUARD_POWER
		npcs.append(d)
	for d in dawn_garrison(npc_pos, "port_r_"):           # reserva da praça: corre para a brecha atacada (SiegeSystem, `responder`)
		d["responder"] = true
		d["hp_power"] = Balance.PORT_GUARD_HP
		if not is_equal_approx(Balance.PORT_GUARD_POWER, 1.0):
			d["power"] = Balance.PORT_GUARD_POWER
		npcs.append(d)
	for d in dawn_garrison(npc_pos, "port_w_"):           # besteiros do muro novo: 2 por trecho fechado + 2 nas torres do portão (hx_palisade)
		d["if"] = port_wall_cond(d["id"])
		d["hp_power"] = Balance.PORT_GUARD_HP
		if not is_equal_approx(Balance.PORT_GUARD_POWER, 1.0):
			d["power"] = Balance.PORT_GUARD_POWER
		npcs.append(d)
	npcs.append_array(villagers(PORT_VILLAGERS))
	npcs.append_array(living_npcs(LIVING_NPCS["city_port"]))
	npcs.append_array(living_npcs(PORT_SIEGE_NPCS))      # Cerco Vivo: feridos, refugiados e os que viram moradores
	var healer := _npc("port_healer", PORT_HEALER[0], float(PORT_HEALER[3]), float(PORT_HEALER[4]), "merchant", PORT_HEALER[1], PORT_HEALER[2], float(PORT_HEALER[5]), HEALER_SHOP)
	healer["look_seed"] = 977
	npcs.append(healer)
	npcs.append_array(crystal_npc("city_port"))
	# Quadro de Caçadas na estátua do centro da praça (pedido do jogador 2026-12-04; antes era a estante da taverna). Sem modelo
	# próprio (a estátua é do cenário): nome e ícone de quadro sobem acima dela.
	var board := _npc("ptav_board", "Quadro de Caçadas", PORT_BOARD_AT[0], PORT_BOARD_AT[1], "board", Color(0.6, 0.45, 0.3),
		["Pedidos pregados com faca no pé da estátua: lobo, goblin, naga, orc. O porto paga.", "Rabiscado na pedra: 'Quem trouxer o tambor do Agitador bebe de graça.'"])
	board["model"] = "none"
	board["top"] = 2.3
	npcs.append(board)
	z["portals"] = (z["portals"] as Array) + _door_portals(_interior_doors(z, "city_port"), "city_port")
	z.erase("npc_pos")
	z.merge({"id": "city_port", "name": "Porto Esperança", "is_town": false, "hub": true, "level_range": Vector2i(30, 35),
		"conquest_vis": PORT_CONQUEST_VIS + siege_conquest_vis("city_port"), "siege": SIEGE["city_port"],
		"ground_color": Color(0.62, 0.62, 0.44), "ground_color_alt": Color(0.57, 0.57, 0.41), "ambient": Color(0.92, 0.95, 0.98), "sun_energy": 1.2,     # chão de porto: capim salgado e areia, não o verde de Aldara
		"bot_population": 9, "npcs": npcs})
	return _mk(z)

## Costa Partida (Ato II, 30-35): tools/blender/zones/build_field_coast.py. Mar ao sul (lago gigante), mangue com pontes.
static func _coast() -> MapDef:
	var z := load_zone("field_coast")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_coast", npc_pos)
	for nid in COAST_NPCS:
		var n: Array = COAST_NPCS[nid]
		var p: Array = npc_pos.get(nid, [n[4], n[5], 180.0])
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]) if p.size() > 2 else 180.0,
			MERCHANT_SHOP + GearCatalog.shop_ids() if n[1] == "merchant" else [])
		if float(n[6]) > 0.0:
			d["wander"] = float(n[6])
		if str(n[7]) != "":
			d["if"] = n[7]
		d["look_seed"] = 300 + nid.length() * 7
		if nid.begins_with("goblin_"):              # goblins da aldeia mista: modelo de goblin, não o kit humano
			d["model"] = "mob_goblin_lancer"
		npcs.append(d)
	npcs.append_array(living_npcs(LIVING_NPCS["field_coast"]))
	z.erase("npc_pos")
	z.merge({"id": "field_coast", "name": "Costa Partida", "is_town": false, "level_range": Vector2i(30, 35),
		"conquest_vis": COAST_CONQUEST_VIS,
		"ground_color": Color(0.64, 0.66, 0.46), "ground_color_alt": Color(0.58, 0.61, 0.42), "ambient": Color(0.95, 0.96, 0.95), "sun_energy": 1.25,     # capim de duna (areia e sal)
		"bot_population": 6, "npcs": npcs})
	return _mk(z)

## Estepes de Cinza (Ato II, 35-40): tools/blender/zones/build_field_steppe.py. Posto da Caravana (anel de carroças) no
## centro, três acampamentos de guerra com investida própria (E0-E3), Desertores (E4), passo de Kharzun fechado (E5).
static func _steppe() -> MapDef:
	var z := load_zone("field_steppe")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_steppe", npc_pos)
	for nid in STEPPE_NPCS:
		var n: Array = STEPPE_NPCS[nid]
		var ex: Dictionary = n[4]
		var p: Array = ex.get("pos", npc_pos.get(nid, [0.0, 0.0, 180.0]))
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if ex.get("shop", "") == "merchant" else [])
		for k in ["if", "unless"]:
			if ex.has(k):
				d[k] = ex[k]
		d["look_seed"] = 600 + nid.length() * 9
		if nid.begins_with("deserter_"):            # desertores orcs (Urzog, Brakka, Gruk): modelo de orc, não o kit humano
			d["model"] = "mob_orc_recruit"
		npcs.append(d)
	for d in dawn_garrison(npc_pos, "steppe_g_"):                       # sentinelas nos vãos do Posto (veteranos: Balance.STEPPE_GUARD_POWER)
		d["power"] = Balance.STEPPE_GUARD_POWER
		npcs.append(d)
	for side in ["trolls", "fire", "war"]:                             # posto aliado no lugar do acampamento retomado
		for d in dawn_garrison(npc_pos, "steppe_p_%s_" % side):
			d["if"] = "hx_fort_" + side
			npcs.append(d)
	npcs.append_array(living_npcs(LIVING_NPCS["field_steppe"]))
	npcs.append_array(crystal_npc("field_steppe"))
	z.erase("npc_pos")
	z.merge({"id": "field_steppe", "name": "Estepes de Cinza", "is_town": false, "hub": true, "level_range": Vector2i(35, 40),
		"conquest_vis": steppe_conquest_vis(),
		"ground_color": Color(0.74, 0.62, 0.34), "ground_color_alt": Color(0.68, 0.56, 0.31), "ambient": Color(0.98, 0.92, 0.82), "sun_energy": 1.2,
		"bot_population": 6, "npcs": npcs})
	return _mk(z)

# ---------------------------------------------------------------------------
## Monte Kharzun (Ato II, fase 3, 40-45): tools/blender/zones/build_kharzun.py. Acampamento Avançado da Aurora no centro
## (paliçada + carroças), Minas a oeste, Canil a leste, Forja Negra a nordeste além da lava, Salão dos Matadores a noroeste,
## Portão da Cidadela ao norte. Estágios K0-K4 (design/gdd/kharzun-fase3-plan.md §2.4) pelas quests abaixo; as missões são do WP9.
const Q_KH_MINES := "hx_mines"              # K1 Correntes: escravos libertados, Ferreiro Anão, lanceiros libertos no muro
const Q_KH_KENNEL := "hx_kennel"            # K1b Canil: a frente do Canil cala
const Q_KH_FORGE := "hx_black_forge"        # K1c Forja: a Forja Negra vira aliada (mercador de armas, anões)
const Q_KH_SLAYERS := "hx_slayers"          # K1d Matadores: emboscadas de Assassinos nas estradas param
const Q_KH_GATE := "hx_citadel_gate"        # K2 Portão: Contra-ataque para, máquinas de cerco, Ofensiva sobe
const Q_KH_CLANS := ["hx_clan_wolf", "hx_clan_stone", "hx_clan_forge"]   # K3: sala do trono (cidadela, WP6)
const Q_KH_WARLORD := "hx_warlord"          # K4 Fim do Ato II: orcs rendidos no acampamento, festa
## Toda regra if/unless do Kharzun (spawners, peças, NPCs, levas) só cita estas (check `_check_kharzun_map`).
## Missões laterais que só fazem aparecer um NPC (não mudam o estágio): a tratadora do lobo atroz (WP10).
const KHARZUN_SIDE_QUESTS := ["hx_ov_hatch"]
const KHARZUN_STAGE_QUESTS := [Q_KH_MINES, Q_KH_KENNEL, Q_KH_FORGE, Q_KH_SLAYERS, Q_KH_GATE, "hx_clan_wolf", "hx_clan_stone", "hx_clan_forge", Q_KH_WARLORD]

## Acampamento: serviços e gente por estágio. id -> [nome, papel, cor, falas, extras {shop, model}] (posição do JSON;
## o estágio de cada um vem de `stage_npcs` do JSON). Falas de rua em BARKS; a gente que anda em LIVING_NPCS["field_kharzun"].
const KHARZUN_NPCS := {
	"kharzun_commander": ["Comandante Isolda Brasa", "quest", Color(0.86, 0.78, 0.52), ["Bem-vindo à ponta da lança. Atrás de nós, as Estepes. À frente, uma montanha inteira de orcs que não tem para onde correr.", "Minas a oeste, Canil a leste, a Forja do outro lado da lava. Quem fica para trás é caçado: andem em grupo."], {}],
	"kharzun_smith": ["Ferreiro Galdino, da Aurora", "smith", Color(0.7, 0.52, 0.38), ["Bigorna de campo, carvão de montanha. O calor daqui faz metade do meu trabalho.", "Aprimoro e faço joias. Para mais que isso, procure quem conhece o aço desta pedra."], {}],
	"kharzun_alchemist": ["Alquimista Cecília", "alchemy", Color(0.52, 0.76, 0.6), ["Escama de salamandra ferve sozinha na retorta. Útil, se você tiver luva.", "Contra o veneno dos Assassinos, poção antes de entrar na trilha, não depois."], {}],
	"kharzun_merchant": ["Intendente Rogério", "merchant", Color(0.86, 0.72, 0.46), ["Poção, atadura e flecha. A carroça das Estepes sobe duas vezes por dia, se o lobo deixar.",
		"Venda o que a montanha te deu: escama, pele, minério. Eu revendo nas Estepes pelo dobro e ninguém reclama."], {"shop": "merchant"}],
	"kharzun_storage": ["Guarda-volumes Amélia", "storage", Color(0.45, 0.6, 0.75), ["O baú do acampamento é o mesmo de Aldara, do porto e da caravana. Não me pergunte como.",
		"Deixe aqui o que não vai usar na subida. Bolsa leve, pé ligeiro."], {}],
	"kharzun_board": ["Quadro de Caçadas", "board", Color(0.72, 0.62, 0.46), ["Pedidos pregados numa estaca: lobos atrozes, salamandras, golens de basalto.", "Um bilhete torto: quem trouxer brasa da Forja tem cama perto do braseiro."], {"model": "prop_statue"}],
	"masters_herald": ["Arauto dos Mestres", "quest", Color(0.95, 0.85, 0.55), ["Os mestres do porto mandaram eu esperar aqui. Dizem que no topo da montanha se vê quem aprendeu de verdade.", "Volte aos 45. Tenho uma prova para quem já ascendeu."], {}],
	"dwarf_smith": ["Ferreiro Anão Thrain", "smith", Color(0.72, 0.5, 0.34), ["Quinze anos batendo aço para orc. Agora bato para mim, e para quem me tirou da corrente.", "Aço Anão leva lendário onde o ferro humano não chega. Brasa de Kharzun, mais longe ainda."],
		{"dialog_after": {"hx_dw_forge": ["Lendário de nível 40 ou mais? Traga Aço Anão até o +5. Do +6 em diante, só Brasa de Kharzun segura o encanto.", "Brasa sai da Forja Negra e dos golens. Aço, das Minas. O resto é martelo, e martelo eu tenho."]}}],
	# falas de base = lobo ainda travado (dica da missão); dialog_after hx_ov_hatch = lobo liberado (MOUNT_KINDS.dire_wolf.quest)
	"kharzun_wolf_keeper": ["Tratadora Nara, dos Lobos", "villager", Color(0.6, 0.6, 0.64), ["Lobo atroz só aceita sela de quem viu nascer. O Capataz Bráulio guarda os ovos: faça \"Calor de Montanha\" com ele e volte aqui.",
		"Por enquanto, só cavalo. Os ovos precisam de escama de salamandra morna, e salamandra mora na Forja Negra."],
		{"if": "hx_ov_hatch", "pos": [-12.5, 8.0, 70.0],
		 "dialog_after": {"hx_ov_hatch": ["O filhote do Bráulio cresceu rápido. Já aguenta sela, e já escolheu você.", "Lobo atroz anda o mesmo que cavalo. Só assusta mais. Quer trocar de montaria, é comigo."]}}],
	"kharzun_arms_merchant": ["Armeira Dagna", "merchant", Color(0.74, 0.56, 0.4), ["A Forja Negra fazia machado para a Horda. Agora faz para quem paga.", "Arma de nível 40, recém-saída da bigorna. Ainda quente."], {"shop": "merchant"}],
	"kharzun_siege_engineer": ["Engenheiro Valério", "villager", Color(0.66, 0.6, 0.5), ["O aríete passou. Agora as catapultas cuidam das muralhas de cima.", "Cada pedra que jogo na cidadela, carrego primeiro morro acima."], {}],
	"kharzun_orc_surrendered_a": ["Orc Rendido Gorbag", "villager", Color(0.5, 0.58, 0.42), ["Durgash caiu. Gorbag largou o machado. Gorbag não sabe fazer outra coisa ainda.", "Humano manda carregar caixa. Gorbag carrega caixa."], {"model": "mob_orc_recruit"}],
	"kharzun_orc_surrendered_b": ["Orc Rendida Shagra", "villager", Color(0.52, 0.6, 0.44), ["A montanha não empurra mais. Agora é o leste que empurra.", "Shagra viu fogos a leste. Não eram nossos."], {"model": "mob_orc_recruit"}],
	"mine_slave_a": ["Escravo Anão Borin", "villager", Color(0.6, 0.48, 0.38), ["A corrente é curta e o capataz é comprido. Tire o capataz.", "Os trolls carregam a pedra. Nós quebramos."], {}],
	"mine_slave_b": ["Escrava Inês", "villager", Color(0.66, 0.56, 0.48), ["Vim com a caravana de Aldara. Fiquei com a corrente.", "O Agitador bate o tambor e o chicote vem junto."], {}],
	"mine_slave_c": ["Escravo Anão Dwalin", "villager", Color(0.58, 0.46, 0.36), ["Lá no fundo tem inscrição antiga. Não é anã, não é orc.", "Se nos soltar, a Forja Negra fica sem mão de obra. Pense nisso."], {}],
	"forge_dwarf_a": ["Fundidor Anão Kili", "villager", Color(0.62, 0.48, 0.36), ["A Forja é nossa de novo. O fogo nunca soube de quem era.", "Brasa de Kharzun arde três dias. Pegue com pinça."], {}],
	"forge_dwarf_b": ["Fundidora Anã Dís", "villager", Color(0.66, 0.5, 0.4), ["Lava canalizada, bigorna de basalto. Melhor forja do mundo, pior vizinhança.", "Martelo novo para cada clã que cair."], {}],
}
const KHARZUN_RESPAWN := 12.0

## Contra-ataque da Horda sobre o acampamento (K0): Canil pelo portão leste (calado em K1b), Cidadela pelo portão norte
## (calada em K2). Rotas no JSON (Blender); a frente que sobra engrossa (Balance.RAID_RECLAIM_MULT).
const KHARZUN_RAIDS := {
	"kennel": {"every": 240.0, "first": 90.0, "jitter": 48.0, "lifetime": 200.0,
		"waves": [{"mobs": {"dire_wolf_rider": 2, "dire_wolf": 3}}, {"mobs": {"orc_warlord": 1}, "every_nth": 3}],
		"say_start": "Uivos no leste: os ginetes do Canil descem contra o acampamento!",
		"say_arrived": "Os lobos atrozes bateram no portão leste!",
		"say_repelled": "Os ginetes do Canil foram rechaçados no portão leste!",
		"say_retreat": "Os lobos que sobraram voltam uivando para o Canil.",
		"reclaim_extra": {1: {"dire_wolf_rider": 1}},
		"say_reclaim": "O Canil uiva mais alto: a montanha joga mais ginetes contra o acampamento!",
		"say_last": "Só o Canil ainda ataca, e com tudo: chame aliados (forme um grupo) antes de defender o portão leste!"},
	"citadel": {"every": 260.0, "first": 170.0, "jitter": 52.0, "lifetime": 210.0,
		"waves": [{"mobs": {"goblin_assassin": 3, "dire_wolf_rider": 2}}, {"mobs": {"orc_warlord": 1}, "every_nth": 3}],
		"say_start": "Tambores na encosta: a Cidadela manda uma leva pela avenida do norte!",
		"say_arrived": "Assassinos e ginetes chegaram ao portão norte! Protejam quem cura!",
		"say_repelled": "A leva da Cidadela quebrou no portão norte!",
		"say_retreat": "Os orcs recuam encosta acima.",
		"reclaim_extra": {1: {"goblin_assassin": 1, "dire_wolf_rider": 1}},
		"say_reclaim": "Durgash responde ao Canil perdido: a leva da Cidadela vem maior!",
		"say_last": "Só a Cidadela ainda ataca e despeja a encosta inteira: chame aliados (forme um grupo) antes de defender o portão norte!"},
}

## Regras de estágio do JSON (peças do GLB e NPCs), exportadas pelo build_kharzun.py.
static func kharzun_stage_data() -> Dictionary:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % "field_kharzun"))
	return raw if raw is Dictionary else {}

static func _kharzun() -> MapDef:
	var z := load_zone("field_kharzun")
	var raw := kharzun_stage_data()
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_kharzun", npc_pos)
	for nid in KHARZUN_NPCS:
		var n: Array = KHARZUN_NPCS[nid]
		var ex: Dictionary = n[4]
		var p: Array = ex.get("pos", npc_pos.get(nid, [0.0, 0.0, 180.0]))      # sem marcador no JSON: posição escrita aqui
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]),
			MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items) if ex.get("shop", "") == "merchant" else [])
		if ex.has("model"):
			d["model"] = ex["model"]
		for k in ["dialog_after", "if"]:              # falas depois de missão; NPC de missão lateral (tratadora: hx_ov_hatch)
			if ex.has(k):
				d[k] = ex[k]
		d["look_seed"] = 900 + nid.length() * 11
		npcs.append(d)
	for d in dawn_garrison(npc_pos, "kharzun_g_") + dawn_garrison(npc_pos, "kharzun_f_"):   # guarnição (veteranos) e lanceiros libertos (K1)
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		npcs.append(d)
	npcs.append_array(crystal_npc("field_kharzun"))
	npcs.append_array(trainer_npc("field_kharzun"))
	npcs.append_array(intendant_npc("field_kharzun"))
	npcs.append_array(festival("field_kharzun", FESTIVAL_ACT2, VICTORY2_QUEST))   # K4: festa no acampamento
	for pt in z["portals"]:                          # a volta às Estepes é livre (o id to_field_steppe é o portão da Costa)
		if pt["target_map"] == "field_steppe":
			pt.erase("gate")
	var stage: Dictionary = raw.get("stage_npcs", {})
	for d in npcs:                                   # quem aparece/some com o estágio (JSON)
		var rule: Dictionary = stage.get(d["id"], {})
		for k in ["if", "unless"]:
			if rule.has(k):
				d[k] = rule[k]
	npcs.append_array(living_npcs(LIVING_NPCS["field_kharzun"]))     # gente que anda (WP11); o estágio vem no extra de cada um
	z.erase("npc_pos")
	z.merge({"id": "field_kharzun", "name": "Monte Kharzun", "is_town": false, "hub": true, "level_range": Vector2i(40, 45),
		"conquest_vis": (raw.get("stage_tags", []) as Array).duplicate(true),
		"ground_color": Color(0.38, 0.31, 0.31), "ground_color_alt": Color(0.34, 0.28, 0.28), "ambient": Color(0.98, 0.84, 0.76), "sun_energy": 1.0,
		"bot_population": 6, "npcs": npcs})
	return _mk(z)

# ---------------------------------------------------------------------------
## Cidadela de Kharzun (Ato II, fase 3, 44-45): tools/blender/zones/build_kharzun_citadel.py. Mapa de masmorra (`parent_map`
## field_kharzun: sem montaria, bots só com o grupo do jogador) entalhado no pico: barbacã, pátio de armas, três alas com
## um chefe de clã cada (Lobo a oeste, Pedra a leste, Forja a nordeste; qualquer ordem) e a sala do trono ao norte.
## A porta do trono é um colisor de estágio: fechada até os três clãs caírem (Q_KH_CLANS, K3); Durgash só nasce com ela aberta.
const CITADEL_ID := "kharzun_citadel"
## Peças do GLB que trocam: folhas da porta do trono e o braseiro de cada clã na antecâmara (apagado -> aceso na cor do clã).
const CITADEL_CONQUEST_VIS := [
	{"tag": "trono_fechado", "unless": Q_KH_CLANS}, {"tag": "trono_aberto", "if": Q_KH_CLANS},
	{"tag": "cla_lobo_vivo", "unless": "hx_clan_wolf"}, {"tag": "cla_lobo_caido", "if": "hx_clan_wolf"},
	{"tag": "cla_pedra_vivo", "unless": "hx_clan_stone"}, {"tag": "cla_pedra_caido", "if": "hx_clan_stone"},
	{"tag": "cla_forja_vivo", "unless": "hx_clan_forge"}, {"tag": "cla_forja_caido", "if": "hx_clan_forge"},
]

## Dados do JSON da cidadela para sondas, IA e missões: `arenas` (chefe -> pos, r, salão; Durgash: soquetes dos três
## Estandartes de Clã, porta, estrado), `wings` (ala -> boca, chefe, quest, salões) e `throne` (porta, quests, chefe).
static func citadel_data() -> Dictionary:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % CITADEL_ID))
	return raw if raw is Dictionary else {}

static func _kharzun_citadel() -> MapDef:
	var z := load_zone(CITADEL_ID)
	z.erase("npc_pos")
	var col := Color(0.3, 0.27, 0.29)
	z.merge({"id": CITADEL_ID, "name": "Cidadela de Kharzun", "is_town": false, "level_range": Vector2i(44, 45), "parent_map": "field_kharzun", "mounts_ok": true,
		"conquest_vis": CITADEL_CONQUEST_VIS.duplicate(true),
		"ground_color": col, "ground_color_alt": col.darkened(0.08), "ambient": Color(0.98, 0.74, 0.62), "sun_energy": 0.65, "bot_population": 0, "npcs": []})
	return _mk(z)

# ---------------------------------------------------------------------------
## Ato III parte 1 — O Excesso (45-50; GDD design/gdd/ato3-excesso-45-50.md, WP5). Três mapas do Blender:
## Lumeria, a Festa Eterna (tools/blender/zones/build_lumeria.py; hub = Bairro dos Lúcidos a oeste, centro (-75, 0)),
## Vinhas do Perfume (build_perfume.py) e Avenida do Cortejo (build_parade.py; os dois com act3_fields.py).
## Estágios L0-L4 (GDD §2.3) pelas missões abaixo (WP10); peças do GLB por `stage_tags` e NPCs por `stage_npcs` dos JSON.
const Q3_BELLS := "hx3_bells"           # L1 Silêncio: sinos calam, Ferreiro Anão e Arauto chegam, portão do Cortejo abre
const Q3_CELLARS := "hx3_cellars"       # L2 Vindima: névoa do Perfume cai, vinhateiros libertos colhem, cristal no Posto
const Q3_MIRRORS := "hx3_mirrors"       # L3 Reflexo: metade das lanternas apaga, Duque libertado
const Q3_VEIL_OPEN := "hx3_veil_open"   # L3b Véu: Posto da Aurora na boca do Véu, a Ronda do Festim para
const Q3_VEIL := "hx3_veil"             # L4 Manhã
const ACT3_STAGE_QUESTS := [Q3_BELLS, Q3_CELLARS, Q3_MIRRORS, Q3_VEIL_OPEN, Q3_VEIL]
## Fim do Ato III parte 1 (D14): Vessaline cai (L4) e Lumeria amanhece (MANHA_LUMERIA); entregar o epílogo à Irmã Clara =
## tela "Fim do Ato III — Parte 1" (hud.show_act_end(3)).
const VICTORY3_QUEST := Q3_VEIL
const ACT3_END_QUEST := "hx3_epilogue"
## Manhã em Lumeria (L4): gente varrendo confete no Bairro dos Lúcidos. Mesmo formato do FESTIVAL (mapa -> id -> [nome, papel, cor, falas, x, z, passeio m]).
const MANHA_LUMERIA := {
	"city_lumeria": {
		"manha_sweeper": ["Varredor Quirino", "villager", Color(0.74, 0.7, 0.62), ["Quarenta anos de confete. Vou varrer até o ano que vem.", "Bom dia! Faz tanto tempo que eu não dizia isso."], -66.0, 10.0, 3.0],
		"manha_baker": ["Padeira Cândida", "villager", Color(0.9, 0.8, 0.62), ["Pão! Pão de verdade, sem vinho na massa.", "Acendi o forno às seis. Seis da manhã. Existe seis da manhã de novo."], -84.0, 10.0, 2.0],
		"manha_child": ["Menino Elias", "villager", Color(0.7, 0.78, 0.9), ["A música parou! Dá para ouvir os passarinhos!", "Minha mãe dormiu a noite inteira. Ela nunca dorme."], -75.0, -12.0, 4.0],
	},
}
## Procissão dos Lúcidos (hx3_veil_open, L3b): leva aliada que sai do portão norte do Posto e sobe até o Palco Grande (Véu).
## O JSON do Cortejo não tem `assaults`: a rota fica aqui (pontos [x, z] conferidos no check `_check_act3_quests2`).
const PROCESSION := {"from": [0.0, 17.0], "route": [[-2.0, 22.0], [-5.0, 28.0], [-8.0, 34.0], [-6.0, 42.0], [0.0, 50.0], [8.0, 56.0]], "target": [16.0, 61.0], "radius": 6.0,
	"fighters": {"guard_knight": 1, "guard_spearman": 1, "guard_priest": 1}, "first": 6.0,
	"if": "hx3_matriarch", "unless": Q3_VEIL_OPEN, "say": "Os Lúcidos saem do Posto em procissão, de olhos abertos, rumo ao Palco Grande!"}

static func procession_assault() -> Dictionary:
	var d: Dictionary = PROCESSION.duplicate(true)
	d["id"] = "procissao"
	d["from"] = _v3(PROCESSION["from"])
	d["target"] = _v3(PROCESSION["target"])
	d["route"] = (PROCESSION["route"] as Array).map(func(q): return _v3(q))
	d["every"] = Balance.ASSAULT_FORT_EVERY
	d["max"] = Balance.ASSAULT_FORT_MAX
	d["power"] = Balance.ACT3_PROCESSION_POWER
	return d
const ACT3_MAPS := ["city_lumeria", "field_perfume", "field_parade"]
## WP6: a Fenda (campo 49-50, build_rift.py), as três masmorras e a sala da raide (build_dungeons.py).
const ACT3_WP6_MAPS := ["rift_garden", "dg_cellars", "dg_mirrors", "dg_conservatory", "rift_heart"]

## Lumeria: serviços do Bairro dos Lúcidos. id -> [nome, papel, cor, falas, extras {shop, model}] (posição do JSON;
## estágio de `stage_npcs`). O Ferreiro Anão daqui é Balin, irmão de Thrain (Thrain fica no Kharzun: nada some de lá).
const LUMERIA_NPCS := {
	"sister_celeste": ["Irmã Clara", "quest", Color(0.9, 0.88, 0.96), ["Quarenta anos de música. No começo era bonito. Depois ninguém soube mais como parar.",
		"Os Lúcidos são os que ainda dormem à noite. Trancamos o bairro com os próprios móveis. Bem-vindos ao lado de dentro."], {}],
	"lumeria_smith": ["Ferreira Brites", "smith", Color(0.7, 0.52, 0.4), ["Aqui dentro eu conserto lâmina e faço joia. Lá fora eles só querem taça.", "O martelo é o único som do bairro que não é música."], {}],
	"lumeria_alchemist": ["Boticário Severino", "alchemy", Color(0.56, 0.74, 0.62), ["Perfume é veneno que cheira bem. Eu destilo o contrário.", "Uva do Perfume dá sono doce. Dose certa, dá remédio."], {}],
	"lumeria_merchant": ["Mercadora Joana", "merchant", Color(0.84, 0.7, 0.5), ["Poção e atadura, como em qualquer cerco. A diferença é que aqui o cerco canta.",
		"Venda o que tirar dos foliões. Fita e porcelana valem mais que ouro neste bairro."], {"shop": "merchant"}],
	"lumeria_storage": ["Guarda-volumes Lázaro", "storage", Color(0.5, 0.58, 0.74), ["O baú é o mesmo de Aldara, do porto e da montanha. A Aurora tem seus segredos.", "Deixe aqui o que pesa. Lá fora é preciso correr."], {}],
	"lumeria_board": ["Quadro dos Lúcidos", "board", Color(0.76, 0.7, 0.78), ["Bilhetes presos com alfinete de chapéu: galgos nos vinhedos, coristas nas esquinas.", "Um papel em letra tremida: 'Quem trouxer fitas do Festim ganha pão e silêncio'."], {"model": "prop_statue"}],
	"lumeria_relic": ["Irmão Teodósio, o Relicário", "relic", Color(0.95, 0.72, 0.36), ["Moeda lendária vira peça de lenda, aqui como em toda parte.", "Ouro compra moeda, se a pressa apertar. A festa lá fora não espera."], {}],
	"lumeria_masters_herald": ["Arauto dos Mestres", "quest", Color(0.95, 0.85, 0.55), ["A Ordem mandou eu seguir quem ascendeu. Seguir, não salvar.", "Os sinos calaram. Agora dá para ouvir o que os mestres ensinam."], {}],
	"lumeria_dwarf_smith": ["Ferreiro Anão Balin", "smith", Color(0.72, 0.5, 0.34), ["Thrain ficou na montanha. Eu vim com o aço que ele mandou.",
		"Lendário de nível 40 ou 45? Aço Anão até o +5, Brasa de Kharzun daí em diante. Martelo anão não liga para música.",
		"O do 50 é feito daqui: Fita do Festim até o +5, Porcelana Chorosa daí em diante. Qualquer bigorna serve.",
		"Trouxe uma carga de Aço Anão e Brasa da montanha. Pague o frete e é seu."], {"shop": "dwarf"}],     # 2026-12-08: desde o L0, vende os materiais do lendário 40+
	"duke_lumeria": ["Duque Leopoldo de Lumeria", "quest", Color(0.86, 0.78, 0.92), ["Eu dei a primeira festa. Eu achei que seria uma noite só.", "Meu reflexo governou por mim quarenta anos. E governou melhor. É isso que mais dói."], {"pos": [60.0, 2.0, 270.0]}],   # longe da porta da Ópera (>= 6 m do portal)
}

## Vinhas do Perfume: a Quinta (hub, sem cristal) e as cabanas. Mesmo formato de LUMERIA_NPCS.
const PERFUME_NPCS := {
	"perfume_vintner": ["Vinhateiro Bento", "quest", Color(0.56, 0.42, 0.58), ["Três gerações nesta quinta. Agora as vinhas bebem quem passa.", "O Lagar ao norte tem uma porta para as adegas. O Anfitrião mora lá embaixo."], {}],
	"perfume_lucid_scout": ["Batedora Íris, dos Lúcidos", "villager", Color(0.6, 0.66, 0.78), ["Não respire fundo perto da névoa. Ela deixa a gente contente e parado.", "Galgos correm os terraços em matilha. Quem fica parado vira caça."], {}],
}

## Avenida do Cortejo: o Posto dos Lúcidos (hub; cristal em L2) e as cabanas. Mesmo formato.
const PARADE_NPCS := {
	"parade_post_captain": ["Capitão Lúcido Afonso", "quest", Color(0.56, 0.62, 0.76), ["O Cortejo passa por aqui desde que eu era menino. Nunca chegou a lugar nenhum.", "Os Convertidos ainda têm rosto de gente. É o que mais dói."], {}],
	"parade_post_quartermaster": ["Intendente Matilde", "merchant", Color(0.8, 0.68, 0.5), ["Poção, corda e cera de ouvido. Aqui a cera vende mais que a poção.", "Venda o que tirar do Cortejo. Fita é moeda neste posto."], {"shop": "merchant"}],
	"parade_post_medic": ["Médica Rosário", "merchant", Color(0.92, 0.9, 0.84), ["Pé de quem dançou três dias eu sei tratar. Mordida de galgo também.", "Poção antes da avenida, não depois."], {"shop": "healer"}],
	"veil_aurora_officer": ["Tenente Selene, da Aurora", "quest", Color(0.92, 0.84, 0.56), ["A Aurora segura a boca do Véu. Do outro lado é jardim, e jardim nenhum é tão bonito sem motivo.", "Quem entra no Jardim volta diferente. Volte."], {}],
}

## Veladas (GDD ato3 §3.1) na Avenida (47-48): [monstro, x, z, raio, quantos, renascer s]. Ficam no catálogo (não no JSON
## do Blender) até o próximo build da zona; o bando da Matriarca (+2 Sedutoras +1 Açoitadora) fica no sul, perto dos Carros.
## TODO(rift_garden, WP6): a Fenda (49-50) leva todas + 2-3 Matriarcas em bandos mistos (ver production/session-state/agent-demon-catalog.md).
const THIRST_SPAWNS := {
	"field_parade": [["seductress", -62.0, -4.0, 6.0, 3, 26.0], ["seductress", 24.0, -56.0, 6.0, 3, 26.0],
		["flayer", 20.0, 38.0, 6.0, 2, 26.0], ["flayer", 74.0, -46.0, 6.0, 2, 26.0],
		["veil_singer", -14.0, 80.0, 6.0, 2, 28.0], ["veil_singer", -30.0, -30.0, 6.0, 2, 28.0],
		["thirst_matriarch", 34.0, -86.0, 4.0, 1, 180.0]],
}

static func thirst_spawners(map_id: String) -> Array:
	var out: Array = []
	for r in THIRST_SPAWNS.get(map_id, []):
		var n := int(r[4])
		if n > 1:
			n = int(round(n * Balance.SPAWN_COUNT_MULT))
		out.append(_sp(mob(r[0]), float(r[1]), float(r[2]), float(r[3]), n, float(r[5]) * Balance.SPAWN_RESPAWN_MULT))
	return out

## Sentinelas das portas dos hubs dos campos (sem marcador no JSON: [x, z, virado°] escritos aqui; viram `dawn_garrison`).
## A Quinta do Perfume e o Posto do Cortejo não têm muro que segure galgo: dois lanceiros e dois besteiros da Aurora.
const ACT3_HUB_GUARDS := {
	"field_perfume": {"perfume_g_spearman_0": [14.0, 3.0, 90.0], "perfume_g_crossbow_1": [-14.0, -3.0, 270.0], "perfume_g_spearman_2": [3.0, -14.0, 180.0], "perfume_g_crossbow_3": [-3.0, 14.0, 0.0]},
	"field_parade": {"parade_g_spearman_0": [-12.0, 3.0, 270.0], "parade_g_crossbow_1": [12.0, -3.0, 90.0], "parade_g_spearman_2": [3.0, 12.0, 0.0], "parade_g_crossbow_3": [-3.0, -12.0, 180.0]},
}

## Dados do JSON de uma zona do Ato III (stage_tags, stage_npcs, ...).
static func act3_zone_data(map_id: String) -> Dictionary:
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % map_id))
	return raw if raw is Dictionary else {}

## NPCs de uma tabela do Ato III prontos para o MapDef (posição do JSON; loja por `shop`).
static func _act3_npcs(table: Dictionary, npc_pos: Dictionary, seed0: int) -> Array:
	var out: Array = []
	for nid in table:
		var n: Array = table[nid]
		var ex: Dictionary = n[4]
		var p: Array = ex.get("pos", npc_pos.get(nid, [0.0, 0.0, 180.0]))
		var shop: Array = []
		if ex.get("shop", "") == "merchant":
			shop = MERCHANT_SHOP + GearCatalog.shop_ids() + GearCatalog.starter_weapon_ids(GameData.items)
		elif ex.get("shop", "") == "healer":
			shop = HEALER_SHOP
		elif ex.get("shop", "") == "dwarf":          # Ferreiro Anão longe do Kharzun: materiais do lendário 40+
			shop = [Balance.PLUS_KHARZUN_STEEL, Balance.PLUS_KHARZUN_EMBER]
		var d := _npc(nid, n[0], float(p[0]), float(p[1]), n[1], n[2], n[3], float(p[2]), shop)
		for k in ["model", "if", "unless", "dialog_after"]:
			if ex.has(k):
				d[k] = ex[k]
		d["look_seed"] = seed0 + nid.length() * 11
		out.append(d)
	return out

## Estágio de quem aparece/some (stage_npcs do JSON), portais de volta sem portão e o resto comum aos três mapas.
static func _act3_finish(z: Dictionary, id: String, npcs: Array, raw: Dictionary) -> void:
	var stage: Dictionary = raw.get("stage_npcs", {})
	for d in npcs:
		var rule: Dictionary = stage.get(d["id"], {})
		for k in ["if", "unless"]:
			if rule.has(k):
				d[k] = rule[k]
	for pt in z["portals"]:                    # ids reaproveitados (to_field_kharzun das Estepes, to_city_lumeria do Kharzun): a volta é livre
		if pt["target_map"] in ["field_kharzun", "city_lumeria"]:
			pt.erase("gate")
	z["conquest_vis"] = (raw.get("stage_tags", []) as Array).duplicate(true)
	z["npcs"] = npcs
	z.erase("npc_pos")

## Chefes de mundo do Ato III (WP8a, D11): um spawner por `world_boss_hint` do JSON (posição/raio do Blender), renasce em
## Balance.WORLD_BOSS_RESPAWN_S. O chefe tem de existir no catálogo (MonstersCatalog.ACT3_FIELD_BOSSES).
static func _world_bosses(z: Dictionary, raw: Dictionary) -> void:
	for wb in raw.get("world_boss_hint", []):
		if GameData.monsters.has(str(wb["id"])) and not MonstersCatalog.WORLD_BOSSES.has(str(wb["id"])):     # Chefe de Mundo (Coro) nasce pelo WorldBossSystem
			z["spawners"].append(_sp(str(wb["id"]), float(wb["pos"][0]), float(wb["pos"][1]), float(wb.get("radius", 2.0)), 1, Balance.WORLD_BOSS_RESPAWN_S))

static func _hub_guards(map_id: String) -> Array:
	var out: Array = []
	for d in dawn_garrison(ACT3_HUB_GUARDS.get(map_id, {}), map_id.trim_prefix("field_") + "_g_"):
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		out.append(d)
	return out

## Lumeria, a Festa Eterna (45-47): cidade murada; o hub seguro é o Bairro dos Lúcidos (oeste). Festim só nos campos (decisão
## do usuário): os pontos de evento do JSON ficam fora (`road_events` vazio).
static func _lumeria() -> MapDef:
	var z := load_zone("city_lumeria")
	var raw := act3_zone_data("city_lumeria")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("city_lumeria", npc_pos) + _act3_npcs(LUMERIA_NPCS, npc_pos, 1100)
	for d in dawn_garrison(npc_pos, "lumeria_g_"):          # guarnição das portas do Bairro
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		npcs.append(d)
	npcs.append_array(crystal_npc("city_lumeria"))
	npcs.append_array(trainer_npc("city_lumeria"))
	npcs.append_array(intendant_npc("city_lumeria"))
	npcs.append_array(auction_npc("city_lumeria"))
	npcs.append_array(lapidary_npc("city_lumeria"))     # Lapidário (gems)
	npcs.append_array(living_npcs(LIVING_NPCS["city_lumeria"]))
	npcs.append_array(festival("city_lumeria", MANHA_LUMERIA, VICTORY3_QUEST))   # L4: Manhã em Lumeria
	z["portals"] = (z["portals"] as Array) + _door_portals(_interior_doors(z, "city_lumeria"), "city_lumeria")   # Salão do Duque
	_act3_finish(z, "city_lumeria", npcs, raw)
	z.merge({"id": "city_lumeria", "name": "Lumeria, a Festa Eterna", "is_town": false, "hub": true, "level_range": Vector2i(45, 47), "road_events": [],
		"ground_color": Color(0.76, 0.69, 0.64), "ground_color_alt": Color(0.71, 0.64, 0.6), "ambient": Color(1.0, 0.9, 0.92), "sun_energy": 1.1,
		"bot_population": 8}, true)
	return _mk(z)

## Vinhas do Perfume (45-47): a Quinta do Vinhateiro no centro (sem cristal), Lagar ao norte (dg_cellars, WP6), chefe de mundo
## Dona Vindima no Poço de Névoa (WP8a: spawner do world_boss_hint). Festim: Banquete e Fumo no Vinhedo.
static func _perfume() -> MapDef:
	var z := load_zone("field_perfume")
	var raw := act3_zone_data("field_perfume")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_perfume", npc_pos) + _act3_npcs(PERFUME_NPCS, npc_pos, 1200)
	npcs.append_array(_hub_guards("field_perfume"))
	npcs.append_array(living_npcs(LIVING_NPCS["field_perfume"]))
	_act3_finish(z, "field_perfume", npcs, raw)
	_world_bosses(z, raw)
	z.merge({"id": "field_perfume", "name": "Vinhas do Perfume", "is_town": false, "level_range": Vector2i(45, 47),
		"ground_color": Color(0.6, 0.66, 0.48), "ground_color_alt": Color(0.56, 0.61, 0.45), "ambient": Color(0.96, 0.92, 0.98), "sun_energy": 1.15,
		"bot_population": 6}, true)
	return _mk(z)

## Avenida do Cortejo (47-49): Posto dos Lúcidos no centro (cristal em L2), Palco Grande ao norte (Véu, L3b; rift_garden WP6),
## chefe de mundo Prima-Donna (WP8). Festim: Dança Forçada e Coro na Esquina.
static func _parade() -> MapDef:
	var z := load_zone("field_parade")
	var raw := act3_zone_data("field_parade")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_parade", npc_pos) + _act3_npcs(PARADE_NPCS, npc_pos, 1300)
	npcs.append_array(_hub_guards("field_parade"))
	npcs.append_array(crystal_npc("field_parade"))
	_act3_finish(z, "field_parade", npcs, raw)
	_world_bosses(z, raw)
	z["spawners"].append_array(thirst_spawners("field_parade"))       # Veladas (§3.1)
	z["assaults"].append(procession_assault())                         # L3b: procissão dos Lúcidos (hx3_veil_open)
	z.merge({"id": "field_parade", "name": "Avenida do Cortejo", "is_town": false, "hub": true, "level_range": Vector2i(47, 49),
		"ground_color": Color(0.66, 0.69, 0.5), "ground_color_alt": Color(0.61, 0.64, 0.47), "ambient": Color(1.0, 0.94, 0.9), "sun_energy": 1.1,
		"bot_population": 5}, true)
	return _mk(z)

## A Fenda: Posto da Aurora na boca do Véu (hub sem muro, raio 14; NPCs do JSON). Mesmo formato de LUMERIA_NPCS.
const RIFT_NPCS := {
	"rift_aurora_captain": ["Capitã Aurélia, da Aurora", "quest", Color(0.94, 0.84, 0.52), ["A Aurora segura este posto e mais nada. Lá dentro o jardim escolhe quem volta.",
		"O Pavilhão fica ao norte. A Anfitriã não sai de lá: quem dança com ela é que vai."], {}],
	"rift_aurora_quartermaster": ["Intendente Teobaldo", "merchant", Color(0.8, 0.7, 0.5), ["Poção, corda e pano para tapar o nariz. O perfume daqui derruba mais que lâmina.",
		"Venda o que tirar das demônias. Porcelana vale ouro do lado de cá do Véu."], {"shop": "merchant"}],
	"rift_aurora_medic": ["Irmã Clemência", "merchant", Color(0.92, 0.9, 0.86), ["Corte de fita-lâmina não fecha sozinho. Poção antes, não depois.", "Quem volta do Pavilhão volta sem cheiro nenhum. É assim que eu sei quem lutou."], {"shop": "healer"}],
}

## O Roseiral Sem Fim (49-50, mapa próprio do Blender): Posto da Aurora (cristal em L4), Pavilhão da Anfitriã ao norte
## (Vessaline, spawner do JSON), Porta do Coração (rift_heart, só hx3_veil; nível 50 sugerido). Montaria vale (é campo, não masmorra).
static func _rift_garden() -> MapDef:
	var z := load_zone("rift_garden")
	var raw := act3_zone_data("rift_garden")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("rift_garden", npc_pos) + _act3_npcs(RIFT_NPCS, npc_pos, 1400)
	npcs.append_array(crystal_npc("rift_garden"))
	_act3_finish(z, "rift_garden", npcs, raw)
	for pt in z["portals"]:                    # to_field_parade: mesmo id do portão de Lumeria, mas a volta é livre
		if pt["target_map"] == "field_parade":
			pt.erase("gate")
	z.merge({"id": "rift_garden", "name": "O Roseiral Sem Fim", "is_town": false, "hub": true, "level_range": Vector2i(49, 50),
		"ground_color": Color(0.72, 0.78, 0.7), "ground_color_alt": Color(0.68, 0.73, 0.66), "ambient": Color(1.0, 0.9, 0.94), "sun_energy": 1.05,
		"bot_population": 4}, true)
	return _mk(z)

# ---------------------------------------------------------------------------
## Fendas do 60 (design/gdd/fim-de-jogo-60.md §2; RiftSystem, pacote E2). Uma instância por Fenda (`MapDef.instance`): o mapa só
## existe na sim enquanto o grupo do jogador está dentro (RiftSystem.open cria do zero, a saída apaga). Entrada pela Pedra das
## Fendas (papel Balance.RIFT_NPC_ROLE) na praça da Concórdia; a saída é o portal `rift_exit`, de volta para a frente da Pedra.
## id -> name (nome do mapa), short (nome na Pedra), source (masmorra de origem: cenário provisório e chão/luz), boss (1º chefe),
## guardian (chefe cuja queda vence a Fenda; o salão dele abre com o selo), act, echo (nome do eco de NPC na entrada) e quests (as 4
## missões de dentro, o eco dá 3 sorteadas; E4): type use (objeto com F, `shape` do GatherView) | kill (`target` nasce nos pontos) |
## collect (peça por abate, Balance.RIFT_COLLECT_DROP) | reach (chegar perto de N pontos). Mapa: data/zones/<id>.json com o bloco
## "rift" (E3) quando existe; senão a masmorra de origem com os pontos calculados (`_rift_layout`).
const RIFTS := {
	"rift_velthar": {"name": "Cripta Profunda de Vel'Thar", "short": "Cripta de Vel'Thar", "source": "dg_cripta", "boss": "count_vargo", "guardian": "lich_king", "act": 1,
		"echo": "Eco da Irmã Odete", "quests": [
			{"id": "prisoners", "type": "use", "shape": "cage", "count": 3, "text": "Solte os prisioneiros"},
			{"id": "candles", "type": "use", "shape": "candle", "count": 4, "text": "Apague as velas negras"},
			{"id": "necromancer", "type": "kill", "target": "cultist", "count": 1, "text": "Mate o Necromante errante"},
			{"id": "bones", "type": "collect", "count": 10, "text": "Junte ossos rúnicos"}]},
	"rift_kharzun": {"name": "Forja Profunda de Kharzun", "short": "Forja de Kharzun", "source": "dg_slayers", "boss": "boss_ghar", "guardian": "boss_durgash", "act": 2,
		"echo": "Eco do Capataz Bráulio", "quests": [
			{"id": "drums", "type": "use", "shape": "drum", "count": 3, "text": "Quebre os tambores de guerra"},
			{"id": "shamans", "type": "kill", "target": "shaman_shifter", "count": 2, "text": "Mate os xamãs metamorfos"},
			{"id": "smith", "type": "use", "shape": "cage", "count": 1, "text": "Salve o anão ferreiro"},
			{"id": "furnaces", "type": "use", "shape": "brazier", "count": 4, "text": "Apague as fornalhas"}]},
	"rift_lumeria": {"name": "Baile Sem Fim", "short": "Baile de Lumeria", "source": "dg_mirrors", "boss": "boss_countess", "guardian": "boss_sylvare_echo", "act": 3,
		"echo": "Eco do Relojoeiro Otaviano", "quests": [
			{"id": "mirrors", "type": "use", "shape": "mirror", "count": 5, "text": "Quebre os espelhos"},
			{"id": "guests", "type": "reach", "count": 3, "text": "Ache os convidados mascarados"},
			{"id": "incense", "type": "use", "shape": "censer", "count": 1, "text": "Apague o incenso"},
			{"id": "maestro", "type": "kill", "target": "choir_maestro", "count": 1, "text": "Derrube o Maestro"}]},
	"rift_hive": {"name": "Colmeia Profunda", "short": "Colmeia do Enxame", "source": "dg_brood", "boss": "boss_brood_queen", "guardian": "boss_nest_mother", "act": 4,
		"echo": "Eco de um Colono de Semeadura", "quests": [
			{"id": "nodes", "type": "kill", "target": "hive_node", "count": 4, "text": "Queime os nós da colmeia"},
			{"id": "synapses", "type": "kill", "target": "synapse_b2", "count": 2, "text": "Mate as sinapses"},
			{"id": "cocoons", "type": "use", "shape": "cocoon", "count": 3, "text": "Salve os casulados"},
			{"id": "creep", "type": "reach", "count": 3, "text": "Limpe a biomassa dos salões"}]},
	"rift_votive": {"name": "Arena Eterna", "short": "Arena Eterna", "source": "dg_arena", "boss": "boss_lanista", "guardian": "boss_eternal_champion", "act": 5,
		"echo": "Eco da Capitã Leonora", "quests": [
			{"id": "altars", "type": "use", "shape": "altar", "count": 3, "text": "Quebre os altares"},
			{"id": "duels", "type": "kill", "target": "votive_headsman_g1", "count": 2, "text": "Vença os duelos"},
			{"id": "braziers", "type": "use", "shape": "brazier", "count": 4, "text": "Apague os braseiros"},
			{"id": "herald", "type": "kill", "target": "herald_echo", "count": 1, "text": "Mate o Arauto menor"}]},
}
## Escada de raides do 60 (M4, GDD fim-de-jogo-60-masmorras-raides §5; RaidLadderSystem). Ordem = a escada (R1 -> R2 -> R3).
## `normal_quests` = missão de história que já derrubou o final na Normal (save antigo: vale como Normal vencida).
## `normal_level` = nível da peça garantida da 1ª vitória Normal. `wings` = alas em ordem (M4: cada raide = 1 ala no mapa de hoje;
## M5 divide em 3); ala = {id, name, map, bosses: [ids em ordem], loot: {chefe: [slots]} (vazio = qualquer peça)}. Último chefe da
## última ala = o final (vencer zera o progresso salvo daquela dificuldade).
## RAID_LADDER = esta tabela com as alas cujo mapa ainda não existe tiradas (R2 M6: sem os JSONs das alas novas a R2 é a ala de hoje).
const RAID_LADDER_ALL := {
	"rift_heart": {"name": "Coração da Fenda", "short": "R1", "act": 3, "normal_level": 50, "normal_quests": ["hx3_echo"],
		# M5 (§5.4): 3 alas = 3 mapas; o Conselho conta pelo Mestre de Cerimônias (os outros dois morrem junto: CouncilSystem)
		"heroic_mount": "black_mirror_stag", "heroic_title": Balance.R1_HEROIC_TITLE,
		"wings": [
			{"id": "w1", "name": "Os Salões da Corte", "map": "rift_heart_w1", "bosses": ["boss_host_ceremony", "boss_thirst_matriarch"],
				"loot": {"boss_host_ceremony": ["head", "gloves"], "boss_thirst_matriarch": ["legs", "boots"]}},
			{"id": "w2", "name": "O Desfile dos Espelhos", "map": "rift_heart_w2", "bosses": ["boss_parade_alpha", "boss_mirror_bride"],
				"loot": {"boss_parade_alpha": ["body", "head"], "boss_mirror_bride": ["gloves", "legs"]}},
			{"id": "w3", "name": "O Coração do Jardim", "map": "rift_heart", "bosses": ["boss_vessaline", "boss_sylvare_echo"],
				"loot": {"boss_vessaline": ["body", "boots"], "boss_sylvare_echo": ["weapon", "offhand"]}}]},
	"hive_heart": {"name": "Coração da Colmeia", "short": "R2", "act": 4, "normal_level": 55, "normal_quests": ["hx4_heart"],
		# M6 (m6-r2-r3-proposta §1): 3 alas = 3 mapas; o Conselho conta pela Voz do Elo (as outras duas morrem junto: CouncilSystem)
		"heroic_mount": "coral_scarab", "heroic_title": Balance.R2_HEROIC_TITLE,
		"wings": [
			{"id": "w1", "name": "A Garganta da Colmeia", "map": "hive_heart_w1", "bosses": ["boss_r2_voice_link", "boss_r2_root_maw"],
				"loot": {"boss_r2_voice_link": ["head", "gloves"], "boss_r2_root_maw": ["legs", "boots"]}},
			{"id": "w2", "name": "Os Favos da Ninhada", "map": "hive_heart_w2", "bosses": ["boss_r2_first_taken", "boss_r2_comb_keeper", "boss_r2_choir"],
				"loot": {"boss_r2_first_taken": ["body", "gloves"], "boss_r2_comb_keeper": ["head", "legs"], "boss_r2_choir": ["body", "boots"]}},
			{"id": "w3", "name": "O Coração do Coro", "map": "hive_heart", "bosses": ["boss_r2_chrysalis", "boss_choir_heart"],
				"loot": {"boss_r2_chrysalis": ["gloves", "boots"], "boss_choir_heart": ["weapon", "offhand"]}}]},
	"throne_heart": {"name": "O Trono Rubro", "short": "R3", "act": 5, "normal_level": 60, "normal_quests": ["hx5_throne"],
		# M6 (m6-r2-r3-proposta §2): 3 alas = 3 mapas; o Conselho conta por Aelira (os outros dois morrem junto: CouncilSystem)
		"heroic_mount": "veiled_ash_lion", "heroic_title": Balance.R3_HEROIC_TITLE,
		"wings": [
			{"id": "w1", "name": "O Pátio da Guarda Rubra", "map": "throne_heart_w1", "bosses": ["boss_r3_sworn_elf", "boss_r3_crowned_brute", "boss_r3_standard_bearer"],
				"loot": {"boss_r3_sworn_elf": ["head", "gloves"], "boss_r3_crowned_brute": ["legs", "boots"], "boss_r3_standard_bearer": ["body", "head"]}},
			{"id": "w2", "name": "As Forjas do Juramento", "map": "throne_heart_w2", "bosses": ["boss_r3_scales", "boss_r3_living_furnace", "boss_r3_executioner"],
				"loot": {"boss_r3_scales": ["gloves", "legs"], "boss_r3_living_furnace": ["boots", "body"], "boss_r3_executioner": ["gloves", "boots"]}},
			{"id": "w3", "name": "A Sala do Trono", "map": "throne_heart", "bosses": ["boss_r3_herald", "boss_red_throne"],
				"loot": {"boss_r3_herald": ["body", "legs"], "boss_red_throne": ["weapon", "offhand"]}}]},
}
const RAID_ORDER := ["rift_heart", "hive_heart", "throne_heart"]
static var RAID_LADDER: Dictionary = _raid_ladder()

## RAID_LADDER_ALL sem as alas cujo JSON ainda não existe (as de hoje sempre ficam: mapas do catálogo antigo).
static func _raid_ladder() -> Dictionary:
	var out: Dictionary = RAID_LADDER_ALL.duplicate(true)
	for r in out:
		var ws: Array = out[r]["wings"]
		out[r]["wings"] = ws.filter(func(w): return not (str(w["map"]) in ["hive_heart_w1", "hive_heart_w2", "throne_heart_w1", "throne_heart_w2"]) \
			or FileAccess.file_exists("res://data/zones/%s.json" % str(w["map"])))
	return out

## Masmorra grande do 60 (M1, GDD fim-de-jogo-60-masmorras-raides §3.4): mecânicas a mais dos chefes da Fenda `rid`, só nos ecos
## da instância com bloco "dungeon" (RiftSystem.echo_def; o MonsterDef do catálogo e os chefes de subir de nível não mudam).
## chefe -> {add_skills, add_phases (todas as dificuldades), heroic_skills, heroic_phases (Heroica e Mítica)}. Fase = a do MonsterDef.
static func rift_boss_mods(rid: String) -> Dictionary:
	match rid:
		# R1 M5 (§5.4, AC-R1-6): exatamente 1 mecânica a mais por chefe, só na Heroica. Chaves genéricas novas (InstanceSystem.apply_boss_mods):
		# heroic_set {campo: valor}, heroic_swap {skill: skill nova} (lista e fases), heroic_patch [{at: vida da fase, set: {...}}]
		"rift_heart_w1":
			return {
				"boss_host_ceremony": {"heroic_set": {"council_link": true}, "heroic_hp": Balance.R1_COUNCIL_HEROIC_HP},
				"boss_host_dancer": {"heroic_set": {"council_link": true}, "heroic_hp": Balance.R1_COUNCIL_HEROIC_HP},
				"boss_host_maestro": {"heroic_set": {"council_link": true}, "heroic_hp": Balance.R1_COUNCIL_HEROIC_HP},
				"boss_thirst_matriarch": {"heroic_skills": ["mob_r1_matriarch_font"]},
			}
		"rift_heart_w2":
			return {
				"boss_parade_alpha": {"heroic_patch": [
					{"at": 0.75, "set": {"ward": Balance.R1_ALPHA_WARD_EACH, "ward_each": true, "summon": {"pick": "far"}}},
					{"at": 0.45, "set": {"ward": Balance.R1_ALPHA_WARD_EACH, "ward_each": true, "summon": {"pick": "far"}}}]},
				"boss_mirror_bride": {"heroic_swap": {"mob_r1_bride_vows": "mob_r1_bride_vows_cracked", "mob_r1_bride_vows_fast": "mob_r1_bride_vows_fast_cracked"}},
			}
		"rift_heart":
			return {
				"boss_vessaline": {"heroic_swap": {"mob_r1_vess_glass": "mob_r1_vess_glass_linger"}},
				"boss_vessaline_risen": {"heroic_swap": {"mob_r1_vess_glass": "mob_r1_vess_glass_linger"}},
				"boss_sylvare_echo": {"heroic_phases": [{"hp": 0.4, "skills": ["mob_dg60_echo_last_sip"]}], "heroic_berserk_s": Balance.R1_ECHO_HEROIC_BERSERK_S},
			}
		# R2 M6 (§1): 1 mecânica a mais por chefe, só na Heroica (mesmas chaves genéricas do R1)
		"hive_heart_w1":
			return {
				"boss_r2_voice_link": {"heroic_skills": ["mob_r2_voice_plant", "mob_r2_voice_roots"], "heroic_hp": Balance.R2_VOICE_HEROIC_HP},
				"boss_r2_voice_shell": {"heroic_skills": ["mob_r2_voice_plant", "mob_r2_voice_roots"], "heroic_hp": Balance.R2_VOICE_HEROIC_HP},
				"boss_r2_voice_hunger": {"heroic_skills": ["mob_r2_voice_plant", "mob_r2_voice_roots"], "heroic_hp": Balance.R2_VOICE_HEROIC_HP},
				"boss_r2_root_maw": {"heroic_skills": ["mob_r2_maw_swallow"], "heroic_berserk_s": Balance.R2_MAW_HEROIC_BERSERK_S},
			}
		"hive_heart_w2":
			return {
				"boss_r2_first_taken": {"heroic_patch": [
					{"at": 0.75, "set": {"ward": Balance.R2_TAKEN_WARD_EACH, "ward_each": true, "summon": {"pick": "far"}}},
					{"at": 0.45, "set": {"ward": Balance.R2_TAKEN_WARD_EACH, "ward_each": true, "summon": {"pick": "far"}}}]},
				"boss_r2_comb_keeper": {"heroic_swap": {"mob_r2_comb_honey": "mob_r2_comb_honey_cracked", "mob_r2_comb_honey_fast": "mob_r2_comb_honey_fast_cracked"}},
				"boss_r2_choir": {"heroic_swap": {"mob_choir_unison": "mob_r2_choir_unison_heroic", "mob_choir_unison_f3": "mob_r2_choir_unison_heroic"}},
			}
		"hive_heart":
			return {
				"boss_r2_moth": {"heroic_swap": {"mob_r2_moth_dust": "mob_r2_moth_dust_linger"}},
				"boss_choir_heart": {"heroic_phases": [{"hp": 0.4, "say": "(o Pedestal da Fome volta a acender)",
					"summon": {"id": "pedestal_hunger", "own": true, "count": 1, "max": 1, "abs": true, "at": [[-8.49, -9.01]]}}],
					"heroic_berserk_s": Balance.R2_HEART_HEROIC_BERSERK_S},
				"pedestal_link": {"heroic_hp": Balance.R2_PEDESTAL_HEROIC_HP},
				"pedestal_shell": {"heroic_hp": Balance.R2_PEDESTAL_HEROIC_HP},
				"pedestal_hunger": {"heroic_hp": Balance.R2_PEDESTAL_HEROIC_HP},
				"pedestal_echo": {"heroic_hp": Balance.R2_PEDESTAL_HEROIC_HP},
			}
		# R3 M6 (§2): 1 mecânica a mais por chefe, só na Heroica (mesmas chaves genéricas do R1)
		"throne_heart_w1":
			return {
				"boss_r3_sworn_elf": {"heroic_set": {"council_link": true}},
				"boss_r3_sworn_orc": {"heroic_set": {"council_link": true}},
				"boss_r3_sworn_lum": {"heroic_set": {"council_link": true}},
				"boss_r3_crowned_brute": {"heroic_swap": {"mob_r3_brute_smash": "mob_r3_brute_smash_twice"}, "heroic_berserk_s": Balance.R3_BRUTE_HEROIC_BERSERK_S},
				"boss_r3_standard_bearer": {"heroic_patch": [
					{"at": 0.7, "set": {"ward": Balance.R3_BEARER_WARD_EACH, "ward_each": true}},
					{"at": 0.4, "set": {"ward": Balance.R3_BEARER_WARD_EACH, "ward_each": true}}]},
			}
		"throne_heart_w2":
			return {
				"boss_r3_scales": {"heroic_swap": {"mob_r3_scales_weigh": "mob_r3_scales_weigh_heroic", "mob_r3_scales_weigh_fast": "mob_r3_scales_weigh_fast_heroic"},
					"heroic_skills": ["mob_r3_scales_pans"],
					"heroic_phases": [{"hp": 0.55, "skills": ["mob_r3_scales_pans_alt"], "drop": ["mob_r3_scales_pans"]}]},
				"boss_r3_living_furnace": {"heroic_skills": ["mob_r3_furnace_spouts"]},
				"boss_r3_executioner": {"heroic_swap": {"mob_r3_exec_duel": "mob_r3_exec_duel_fast"},
					"heroic_set": {"tribute_arena": {"start": 0.0, "feed": 0.0, "brazier": 0.0, "death": Balance.ACT5_DUEL_DEATH, "hp_floor": 0.0, "fresh": true,
						"death_atk": Balance.R3_EXEC_DEATH_ATK_HEROIC, "death_need": "duel"}}},
			}
		"throne_heart":
			return {
				"boss_r3_herald_risen": {"heroic_swap": {"mob_r3_herald_trench": "mob_r3_herald_trench_linger"}},
				"boss_red_throne": {"heroic_phases": [{"hp": 0.4, "skills": ["mob_r3_throne_duel"]}]},
			}
		"rift_votive":
			return {
				"boss_hargo": {"add_skills": ["mob_dg60_hargo_ash"], "heroic_skills": ["mob_dg60_hargo_chains"]},
				"boss_lanista": {"add_skills": ["mob_dg60_lanista_net"], "heroic_phases": [{"hp": Balance.DG60_LANISTA_WARD_HP,
					"say": "(o Lanista ergue o tridente: \"Carrascos! Protejam o dono da arena!\")", "ward": Balance.DG60_LANISTA_WARD,
					"ward_of": "lanista_headsman", "summon": {"id": "lanista_headsman", "count": 2, "max": 2, "at": MonstersCatalog.ACT5_HEADSMAN_GATES}}]},
				"boss_houndmistress": {"add_skills": ["mob_dg60_hound_prey"], "heroic_skills": ["mob_dg60_hound_leash"]},
				"boss_founder": {"add_phases": [{"hp": Balance.DG60_FOUNDER_WARD_HP, "say": "(dois Brutos saem do molde e guardam o cadinho: enquanto vivem, ela não se fere!)",
					"ward": Balance.DG60_FOUNDER_WARD, "ward_of": "founder_brute", "summon": {"id": "founder_brute", "count": 2, "max": 3}}],
					"heroic_skills": ["mob_dg60_founder_rain"]},
				"boss_eternal_champion": {"add_skills": ["mob_dg60_champ_glory"], "heroic_skills": ["mob_dg60_champ_duel"]},
			}
		# M3 (§3.5): as outras quatro. Tudo relativo ao chefe (faixas, anéis, marcas, caçada, duelo): nenhum ponto do mapa
		"rift_velthar":
			return {
				"bone_captain": {"add_skills": ["mob_dg60_captain_spears"], "heroic_skills": ["mob_dg60_captain_muster"]},
				"wailing_widow": {"add_skills": ["mob_dg60_widow_waves"], "heroic_skills": ["mob_dg60_widow_stay"]},
				"count_vargo": {"add_skills": ["mob_dg60_vargo_bleed"], "heroic_skills": ["mob_dg60_vargo_feast"]},
				"crypt_lord": {"add_skills": ["mob_dg60_crypt_breath"], "heroic_skills": ["mob_dg60_crypt_embrace"]},
				"lich_king": {"add_skills": ["mob_dg60_lich_phylactery"], "heroic_skills": ["mob_dg60_lich_winter"]},
			}
		"rift_kharzun":
			return {
				# Vorgul: com vida ×20 o kit de chuvas no mais longe (Virote Perfurante sem aviso + Chuva de Flechas de Fogo) matava a retaguarda
				# sem parar (sonda M3, Normal: 1900 s e 44 mortes; sem a Saraivada 1222/43; trocando os dois por ela 636/18). A mecânica nova
				# é essa troca: a Saraivada avisada entra e os dois saem logo no começo da luta (fase `drop`)
				"boss_crossbow_master": {"add_phases": [{"hp": Balance.DG60_KZ_CROSSBOW_SWAP_HP, "say": "Besteiros, em fileiras! Varram o salão!",
					"skills": ["mob_dg60_crossbow_volley"], "drop": ["mob_bolt_pierce", "mob_fire_rain"]}], "heroic_skills": ["mob_dg60_crossbow_siege"]},
				"boss_ulgra": {"add_skills": ["mob_dg60_ulgra_circle"], "heroic_skills": ["mob_dg60_ulgra_hunt"]},
				"boss_kragmar": {"add_skills": ["mob_dg60_kragmar_cracks"], "heroic_skills": ["mob_dg60_kragmar_ingot"]},
				"boss_ghar": {"add_skills": ["mob_dg60_ghar_chain"], "heroic_skills": ["mob_dg60_ghar_honor"]},
				"boss_durgash": {"add_skills": ["mob_dg60_durgash_chains"], "heroic_skills": ["mob_dg60_durgash_quake"]},
			}
		"rift_lumeria":
			return {
				"boss_varo": {"add_skills": ["mob_dg60_varo_toast"], "heroic_phases": [{"hp": Balance.DG60_LU_VARO_WARD_HP,
					"say": "Convidados de honra! Protejam o anfitrião!", "ward": Balance.DG60_LU_VARO_WARD, "ward_of": "reveler_guest",
					"summon": {"id": "reveler_guest", "count": 2, "max": 3}}]},
				"boss_prima_donna": {"add_skills": ["mob_dg60_prima_duet"], "heroic_skills": ["mob_dg60_prima_lights"], "heroic_hp": Balance.DG60_LU_PRIMA_HEROIC_HP},
				"boss_countess": {"add_skills": ["mob_dg60_countess_waltz"], "heroic_skills": ["mob_dg60_countess_duel"]},
				"boss_ressoa": {"add_skills": ["mob_dg60_ressoa_tutti"], "heroic_skills": ["mob_dg60_ressoa_crescendo"]},
				"boss_sylvare_echo": {"add_skills": ["mob_dg60_echo_mirrors"], "heroic_skills": ["mob_dg60_echo_last_sip"]},
			}
		"rift_hive":
			return {
				"boss_thresher": {"add_skills": ["mob_dg60_thresher_furrows"], "heroic_skills": ["mob_dg60_thresher_hunt"]},
				"boss_cocoon_grandmother": {"add_skills": ["mob_dg60_granny_silk"], "heroic_skills": ["mob_dg60_granny_web"]},
				"boss_grand_valve": {"add_skills": ["mob_dg60_valve_squeeze"], "heroic_skills": ["mob_dg60_valve_bubbles"]},
				"boss_brood_queen": {"add_skills": ["mob_dg60_queen_jelly"], "heroic_skills": ["mob_dg60_queen_buzz"]},
				"boss_nest_mother": {"add_skills": ["mob_dg60_mother_heartbeat"], "heroic_skills": ["mob_dg60_mother_roots"]},
			}
	return {}

const RIFT_ECHO_LINES := ["Eu lembro de quem caiu aqui. Faça o que eu peço e o salão do Guardião se abre.",
	"Cada missão cumprida vale Marcas a mais quando a Fenda cair. As três juntas abrem dois níveis."]
## Pedra das Fendas: [nome, x, z, facing, modelo] (chão livre da praça, ao norte do cristal; fora da rua do portão norte).
const RIFT_STONES := {
	"city_concordia": ["Pedra das Fendas", 3.0, 12.5, 194.0, "prop_pillar"],
}
## Mestre das Fendas (E5, §4): [nome, x, z, facing] ao lado da Pedra; troca Marcas por Sets Ancestrais, aprimora e vende a Chave.
const RIFT_VENDORS := {
	"city_concordia": ["Mestre das Fendas Oren", 5.8, 13.4, 200.0],
}
const RIFT_VENDOR_LINES := ["Cada Marca é um eco vencido. Traga o bastante e eu forjo com elas o que o mundo esqueceu: os Sets Ancestrais.",
	"Peça Ancestral só eu aprimoro, e só com Marcas. Nunca quebra."]
const RIFT_STONE_COLOR := Color(0.25, 1.0, 0.6)      # jade da raridade Ancestral (D6)
const RIFT_STONE_LINES := ["A pedra está rachada por dentro. Em cada fenda, um eco do que já caiu: mais forte a cada vez que alguém desce.",
	"Toque a pedra, escolha a Fenda e o nível. Vencer o Guardião abre o próximo."]
const RIFT_EXIT_GAP := 2.2              # m da Pedra até onde quem sai da Fenda chega (lado da praça)
const RIFT_ENTRY_GAP := 5.0             # m do portal de saída até a entrada da Fenda (para dentro)

## A Pedra das Fendas do hub `map_id` (lista vazia se não tem).
static func rift_stone_npc(map_id: String) -> Array:
	if not RIFT_STONES.has(map_id):
		return []
	var t: Array = RIFT_STONES[map_id]
	var d := _npc("rift_stone_" + map_id, t[0], float(t[1]), float(t[2]), Balance.RIFT_NPC_ROLE, RIFT_STONE_COLOR, RIFT_STONE_LINES, float(t[3]))
	d["model"] = str(t[4])
	return [d]

static func rift_vendor_npc(map_id: String) -> Array:
	if not RIFT_VENDORS.has(map_id):
		return []
	var t: Array = RIFT_VENDORS[map_id]
	return [_npc("rift_vendor_" + map_id, t[0], float(t[1]), float(t[2]), Balance.ANCESTRAL_VENDOR_ROLE, RIFT_STONE_COLOR, RIFT_VENDOR_LINES, float(t[3]))]

## Onde quem sai de uma Fenda chega: [mapa, ponto na frente da Pedra, virado para a praça].
static func rift_exit_place() -> Array:
	var hub: String = RIFT_STONES.keys()[0]
	var t: Array = RIFT_STONES[hub]
	var stone := Vector3(float(t[1]), 0.0, float(t[2]))
	var dir := Vector3(-stone.x, 0.0, -stone.z).normalized()
	return [hub, stone + dir * RIFT_EXIT_GAP]

## MapDef da Fenda `rid` (instância, sem bots de fora, um portal de saída para a frente da Pedra, o eco na entrada e o selo do
## Guardião). Com data/zones/<rid>.json (E3) o mapa é o próprio, pontos do bloco "rift" do JSON; sem ele, a masmorra de origem com
## os chefes trocados (1º chefe + Guardião) e os pontos calculados (`_rift_layout`). Nenhum código muda quando o JSON chega.
## Masmorra grande do 60 (M1): `zone` = JSON de onde o mapa sai (padrão: o da própria Fenda; os testes passam um mapa de
## laboratório, ex. rift_map("rift_votive", "dg60_spike")). Com bloco "dungeon" no JSON: MapDef.dungeon = o bloco como veio,
## contagem dos spawners crua do JSON (bando como foi desenhado), selo = dungeon.seal e portas de atalho/evento (`rift_gate`).
static func rift_map(rid: String, zone: String = "") -> MapDef:
	return _rift(rid, zone)

static func _rift(rid: String, zone: String = "") -> MapDef:
	var r: Dictionary = RIFTS[rid]
	var src_id := str(r["source"])
	var md: MapDef
	var raw: Dictionary = {}
	var guard_at := Vector3.INF
	var zid := zone if zone != "" else rid
	var dg: Dictionary = {}
	if FileAccess.file_exists(ZONE_PATH % zid):
		var z := load_zone(zid)
		z.erase("npc_pos")
		var full := act3_zone_data(zid)
		var rb: Variant = full.get("rift", {})
		raw = rb if rb is Dictionary else {}
		var db: Variant = full.get("dungeon", {})
		if db is Dictionary and not (db as Dictionary).is_empty():
			dg = (db as Dictionary).duplicate(true)
			var sps: Array = z["spawners"]
			var rs: Array = full.get("spawners", [])
			for i in mini(sps.size(), rs.size()):          # índices = os de dungeon.packs/bosses: sem SPAWN_COUNT_MULT
				sps[i]["count"] = int(rs[i]["count"])
				sps[i]["radius"] = float(rs[i]["radius"])
		if full.has("creep_hint"):          # Colmeia: raio da biomassa dos nós (CreepSystem cria a grade no load_map)
			_swarm_spawners(z, full, false)
		var d: Dictionary = DUNGEON_DEFS[src_id]
		var hint: Dictionary = raw.get("catalog_hint", {})       # nome/chão/luz do E3 (= loading_art.ZONES; check)
		var col: Color = _col(hint.get("ground"), d["ground"])
		z.merge({"id": rid, "name": str(hint.get("name", r["name"])), "is_town": false, "level_range": d["levels"], "parent_map": "", "ground_color": col,
			"ground_color_alt": col.darkened(0.08), "ambient": _col(hint.get("ambient"), d["ambient"]), "sun_energy": float(hint.get("sun", d["sun"])),
			"bot_population": 0, "npcs": []})
		md = _mk(z)
		md.model = "map_" + zid
		raw = raw.duplicate()
		raw["boss_hint"] = full.get("boss_hint", [])
		var ds: Variant = dg.get("seal", {})
		if ds is Dictionary and (ds as Dictionary).has("pos"):        # masmorra grande: o selo é o da bifurcação (dungeon.seal)
			raw["seal"] = [float(ds["pos"][0]), float(ds["pos"][1]), float(ds.get("width", 6.0)), float(ds.get("rot", 0.0))]
	else:
		md = _dungeon(src_id)
		md.model = "map_" + src_id          # cenário provisório até o E3
		var keep: Array = []                # sem os chefes da origem (e sem altar do Tributo): entram o 1º chefe e o Guardião
		var far := -1.0
		var out0: Vector3 = md.portals[0]["pos"] if not md.portals.is_empty() else md.spawn_point
		for sp in md.spawners:
			var mdef: MonsterDef = GameData.monsters.get(str(sp["monster_id"]))
			if mdef != null and (mdef.is_boss or not mdef.tribute_altar.is_empty()):
				if mdef.is_boss and (sp["pos"] as Vector3).distance_to(out0) > far:
					far = (sp["pos"] as Vector3).distance_to(out0)
					guard_at = sp["pos"]
				continue
			keep.append(sp)
		md.spawners = keep
	var lay := _rift_layout(md, r, raw, guard_at)
	md.id = rid
	if raw.is_empty():
		md.name = str(r["name"])
	md.instance = true
	md.parent_map = ""                     # não é masmorra de zona: bots de fora não acham caminho (instância)
	md.level_range = Vector2i(Balance.RIFT_LEVEL, Balance.RIFT_LEVEL)
	md.bot_hangouts = []
	md.bot_population = 0
	md.spawn_point = lay["entry"]
	var ex := rift_exit_place()
	var out_pos: Vector3 = lay["exit"]
	md.portals = [_portal("rift_exit", out_pos.x, out_pos.z, str(ex[0]), (ex[1] as Vector3).x, (ex[1] as Vector3).z, "Sair da Fenda")]
	for k in [["boss", "boss_hall"], ["guardian", "guardian_hall"]]:      # 1º chefe e Guardião: do JSON (SPAWN_mob) ou no centro do salão
		var mid := str(r[k[0]])
		if not md.spawners.any(func(sp): return str(sp["monster_id"]) == mid):
			var at: Vector3 = lay[k[1]][0]
			md.spawners.append(_sp(mid, at.x, at.z, 2.0, 1, 9999.0))
	var echo: Array = lay["echo"]
	var ep: Vector3 = echo[0]
	md.npcs = [_npc("rift_echo_" + rid, str(r["echo"]), ep.x, ep.z, Balance.RIFT_ECHO_ROLE, RIFT_STONE_COLOR, RIFT_ECHO_LINES, float(echo[1]))]
	md.obstacles = md.obstacles + rift_seal_obstacles(lay["seal"]) + dungeon_gate_obstacles(dg)
	md.rift_layout = lay
	md.dungeon = dg
	return md

## Portas da masmorra grande (M1), colisores de estágio `rift_gate` (RiftSystem.gate_closed, via MapGeometry.stage_on):
## "shortcut:<i>" = atalho i (fechado até o chefe `after_boss` cair), "event" = portas do evento (fechadas enquanto ele corre).
## Ponto do atalho: shortcuts[i].choke [x, z, rot, largura]; sem ele, o choke do corredor `shortcut` que liga from/to (M0).
static func dungeon_gate_obstacles(dg: Dictionary) -> Array:
	var out: Array = []
	var scs: Array = dg.get("shortcuts", [])
	for i in scs.size():
		var ch := shortcut_choke(dg, scs[i])
		if ch.size() >= 3:
			out.append(_gate_wall(ch, "shortcut:%d" % i))
	var ev: Variant = dg.get("event", {})
	if ev is Dictionary:
		for d in (ev as Dictionary).get("doors", []):
			if (d as Array).size() >= 3:
				out.append(_gate_wall(d, "event"))
	return out

## [x, z, rot, largura] da porta de um atalho ([] = sem ponto).
static func shortcut_choke(dg: Dictionary, sc: Dictionary) -> Array:
	if sc.has("choke"):
		return sc["choke"]
	var ends := [str(sc.get("from", "")), str(sc.get("to", ""))]
	for c in dg.get("corridors", []):
		if bool(c.get("shortcut", false)) and str(c["a"]) in ends and str(c["b"]) in ends and c.has("choke"):
			var q: Array = c["choke"]
			return [float(q[0]), float(q[1]), float(q[2]) if q.size() > 2 else 0.0, float(c.get("w", 6.0))]
	return []

static func _gate_wall(q: Array, tag: String) -> Dictionary:
	var w: float = float(q[3]) if q.size() > 3 else 6.0
	var o := _ob("wall", float(q[0]), float(q[1]), w + 1.0, 2.6, 1.6, C_STONE, float(q[2]))
	o["hidden"] = true
	o["rift_gate"] = tag
	return o

## Pontos da Fenda: o bloco "rift" do JSON (E3: entry [x,z], echo_npc [x,z,facing], seal [x,z,largura,rot], boss_hall/guardian_hall
## [x,z,r], objects [[x,z]...], exit [x,z]) e, para o que faltar, a conta na masmorra de origem: saída = o portal dela, entrada
## RIFT_ENTRY_GAP m para dentro, Guardião = o chefe mais longe da saída (`guard_at`), selo = anel em volta do salão dele, 1º chefe =
## o centro de spawner a RIFT_BOSS_HALL_MIN+ m do Guardião mais longe dos dois extremos, objetos = centros dos spawners fora do anel.
static func _rift_layout(md: MapDef, r: Dictionary, raw: Dictionary, guard_at: Vector3) -> Dictionary:
	var out_pos: Vector3 = md.portals[0]["pos"] if not md.portals.is_empty() else md.spawn_point
	if raw.has("exit"):
		out_pos = _v3(raw["exit"])
	var inward := Vector3(-out_pos.x, 0.0, -out_pos.z)
	var entry := out_pos + (inward.normalized() * RIFT_ENTRY_GAP if inward.length() > 0.5 else Vector3(0, 0, RIFT_ENTRY_GAP))
	if raw.has("entry"):
		entry = _v3(raw["entry"])
	if guard_at == Vector3.INF:             # JSON sem salão: o spawner do Guardião, senão o mais longe da entrada
		var best := -1.0
		for sp in md.spawners:
			var p: Vector3 = sp["pos"]
			if str(sp["monster_id"]) == str(r["guardian"]):
				guard_at = p
				break
			if p.distance_to(entry) > best:
				best = p.distance_to(entry)
				guard_at = p
	var gr := Balance.RIFT_SEAL_RING_R
	if raw.has("guardian_hall"):
		var gh: Array = raw["guardian_hall"]
		guard_at = _v3(gh)
		gr = float(gh[2]) if gh.size() > 2 else gr
	var hall := Vector3.INF
	var hall_r := 6.0
	var hb := -1.0
	var objects: Array = []
	for sp in md.spawners:
		var p: Vector3 = sp["pos"]
		var dg := p.distance_to(guard_at)
		if dg < gr + 2.0 or str(sp["monster_id"]) == str(r["guardian"]):
			continue
		if str(sp["monster_id"]) == str(r["boss"]):
			hall = p
			hb = INF
		if not objects.has(p):
			objects.append(p)
		if dg >= Balance.RIFT_BOSS_HALL_MIN and minf(dg, p.distance_to(entry)) > hb:
			hb = minf(dg, p.distance_to(entry))
			hall = p
	if hall == Vector3.INF:
		hall = entry.lerp(guard_at, 0.5)
	if raw.has("boss_hall"):
		var bh: Array = raw["boss_hall"]
		hall = _v3(bh)
		hall_r = float(bh[2]) if bh.size() > 2 else hall_r
	if raw.has("objects") and not (raw["objects"] as Array).is_empty():
		objects = (raw["objects"] as Array).map(func(q): return _v3(q))
	var side := Vector3(-inward.z, 0.0, inward.x).normalized() if inward.length() > 0.5 else Vector3.RIGHT
	var echo: Array = [entry + side * Balance.RIFT_ECHO_GAP, rad_to_deg(atan2(-side.x, -side.z))]
	if raw.has("echo_npc"):
		var en: Array = raw["echo_npc"]
		echo = [_v3(en), float(en[2]) if en.size() > 2 else 180.0]
	var seal := {"kind": "ring", "pos": guard_at, "r": gr}
	if raw.has("seal"):
		var sl: Array = raw["seal"]
		seal = {"kind": "wall", "pos": _v3(sl), "w": float(sl[2]) if sl.size() > 2 else 6.0, "rot": float(sl[3]) if sl.size() > 3 else 0.0}
	var shifts := {}                        # chefe com pontos ABSOLUTOS do mapa de origem: desvio para esta Fenda (boss_hint.abs_shift)
	for bh in raw.get("boss_hint", []):
		if bh is Dictionary and (bh as Dictionary).has("abs_shift"):
			shifts[str(bh["id"])] = _v3(bh["abs_shift"])
	return {"entry": entry, "exit": out_pos, "echo": echo, "boss_hall": [hall, hall_r], "guardian_hall": [guard_at, gr],
		"objects": objects, "seal": seal, "abs_shift": shifts}

## Colisores do selo do Guardião (sólidos, invisíveis: o desenho é do RiftView; valem enquanto o selo está fechado,
## MapGeometry.stage_on). Anel = RIFT_SEAL_SEGMENTS caixas tangentes; parede = uma caixa (porta do salão no mapa do E3).
static func rift_seal_obstacles(seal: Dictionary) -> Array:
	var out: Array = []
	var c: Vector3 = seal["pos"]
	if str(seal["kind"]) == "wall":
		out.append(_ob("wall", c.x, c.z, float(seal["w"]) + 1.0, 2.6, 1.6, C_STONE, float(seal["rot"])))     # E3: as laterais da porta já têm colisor
	else:
		var n := Balance.RIFT_SEAL_SEGMENTS
		var rr := float(seal["r"])
		for i in n:
			var a := TAU * float(i) / float(n)
			out.append(_ob("wall", c.x + cos(a) * rr, c.z + sin(a) * rr, TAU * rr / float(n) * 1.15, 2.6, 0.8, C_STONE, rad_to_deg(-(a + PI * 0.5))))
	for o in out:
		o["hidden"] = true
		o["rift_seal"] = true
	return out

# ---------------------------------------------------------------------------
## Campo de Caça da Guilda (design/gdd/arena-da-guilda.md; ArenaSystem): arena redonda (~40 m) com 4 portões a 20 m do centro,
## pilares baixos entre 8 e 12 m e o ponto de saída perto do portão sul. Instância (`MapDef.instance`): sem portal, só o grupo
## que entrou pela janela da Guilda. Visual do Blender (`map_guild_grounds.glb` + `data/zones/guild_grounds.json`); sem o JSON,
## blocagem só do catálogo (muro em anel + pilares). Portões e saída: do JSON (`gates`/`exit`) ou destas constantes.
const GUILD_GROUNDS_ID := "guild_grounds"
const GUILD_GROUNDS_GATES := {"N": [0.0, -20.0], "E": [20.0, 0.0], "S": [0.0, 20.0], "W": [-20.0, 0.0]}
const GUILD_GROUNDS_EXIT := [0.0, 16.5]
const GUILD_GROUNDS_RADIUS := 22.0        # muro do anel (blocagem)
const GUILD_GROUNDS_PILLARS := [[10.0, 30.0], [9.0, 102.0], [11.0, 174.0], [9.5, 246.0], [10.5, 318.0]]     # [raio, ângulo]
const GUILD_GROUNDS_ZONE_KEYS := ["size", "spawn", "obstacles", "portals", "spawners", "hangouts", "npcs", "town", "roads", "water"]

static func _guild_grounds() -> MapDef:
	var d := {"id": GUILD_GROUNDS_ID, "name": "Campo de Caça da Guilda", "is_town": false, "instance": true, "level_range": Vector2i(15, 50),
		"size": Vector2(48, 48), "ground_color": Color(0.5, 0.66, 0.4), "ground_color_alt": Color(0.5, 0.66, 0.4).darkened(0.08),
		"ambient": Color(0.95, 0.92, 0.85), "sun_energy": 1.15, "spawn_point": Vector3.ZERO, "bot_population": 0}
	var raw := guild_grounds_raw()
	if not raw.is_empty() and GUILD_GROUNDS_ZONE_KEYS.all(func(k): return raw.has(k)):
		var z := load_zone(GUILD_GROUNDS_ID)
		z.erase("npc_pos")
		z["portals"] = []                    # a saída é do ArenaSystem (ponto TRIG_exit), não um portal
		z["spawners"] = []                   # as levas são do ArenaSystem
		z["raid"] = {}
		z["raids"] = []
		z["bot_hangouts"] = []
		d.merge(z, true)
		d["spawn_point"] = Vector3.ZERO
		return _mk(d)
	var obs: Array = []
	var n := 28
	for i in n:                              # muro do anel (com o portão no lugar de cada ponto cardeal só no visual)
		var a := TAU * (i + 0.5) / n
		var w := TAU * GUILD_GROUNDS_RADIUS / n + 0.3
		obs.append(_ob("wall", cos(a) * GUILD_GROUNDS_RADIUS, sin(a) * GUILD_GROUNDS_RADIUS, w, 2.4, 0.8, C_STONE, -rad_to_deg(a) + 90.0))
	for pl in GUILD_GROUNDS_PILLARS:
		var a := deg_to_rad(float(pl[1]))
		obs.append(_ob("pillar", cos(a) * float(pl[0]), sin(a) * float(pl[0]), 1.4, 1.6, 1.4, C_RUIN))
	d["obstacles"] = obs
	return _mk(d)

## JSON cru da arena ({} sem o arquivo): o MapDef e os portões/saída leem dele.
static func guild_grounds_raw() -> Dictionary:
	if not FileAccess.file_exists(ZONE_PATH % GUILD_GROUNDS_ID):
		return {}
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % GUILD_GROUNDS_ID))
	return v if v is Dictionary else {}

## Portões das levas (Vector3, ordem N, E, S, W): `gates` do JSON (dicionário nome -> [x, z] ou lista de {id, pos}) ou as constantes.
static func guild_grounds_gates() -> Array:
	var raw := guild_grounds_raw()
	var src: Variant = raw.get("gates", (raw.get("arena", {}) as Dictionary).get("gates") if raw.get("arena") is Dictionary else null)
	var out: Array = []
	if src is Dictionary:
		for k in ["N", "E", "S", "W"]:
			var key: String = k if (src as Dictionary).has(k) else "gate_" + k
			if (src as Dictionary).has(key):
				out.append(_v3(src[key]))
	elif src is Array:
		for g in src:
			if g is Dictionary and g.has("pos"):
				out.append(_v3(g["pos"]))
			elif g is Array:
				out.append(_v3(g))
	if out.size() < 2:
		out.clear()
		for k in ["N", "E", "S", "W"]:
			out.append(_v3(GUILD_GROUNDS_GATES[k]))
	return out

## Ponto de saída (TRIG_exit): `exit` do JSON ou a constante.
static func guild_grounds_exit() -> Vector3:
	var raw := guild_grounds_raw()
	var e: Variant = raw.get("exit", (raw.get("arena", {}) as Dictionary).get("exit") if raw.get("arena") is Dictionary else null)
	if e is Array and (e as Array).size() >= 2:
		return _v3(e)
	if e is Dictionary and (e as Dictionary).has("pos"):
		return _v3(e["pos"])
	return _v3(GUILD_GROUNDS_EXIT)

# ---------------------------------------------------------------------------
## Guerra de Guildas (design/gdd/guerra-de-guildas.md; GvgSystem; contrato wave6 §1): ~200 × 120 m, castelo NORTE (z < 0)
## e SUL (z > 0) espelhados pelo centro, rio leste-oeste em z 0 com pontes em x ±45 e o morro dos canhões no meio.
## Visual do Blender (`map_gvg_field.glb` + `data/zones/gvg_field.json`); sem o JSON, blocagem só do catálogo (muralhas,
## salão, rio). Os colisores dos portões NÃO entram no mapa: a barreira de cada portão é do GvgSystem (o lado dono passa).
const GVG_FIELD_ID := "gvg_field"
## Pontos do lado NORTE (o sul é o espelho -x, -z). Marcadores do JSON vencem (`markers`: SPAWN_side_N, OBJ_gate_main_N...).
const GVG_POINTS_N := {"spawn": [0.0, -54.0], "forward": [0.0, -24.0], "gate_main": [0.0, -30.0], "gate_side": [-38.0, -40.0],
	"crystal": [0.0, -48.0], "cannon_01": [-14.0, -33.0], "cannon_02": [14.0, -33.0], "cannon_03": [-30.0, -37.0], "cannon_04": [30.0, -37.0],
	"ram_spawn_01": [-6.0, -18.0], "ram_spawn_02": [6.0, -18.0]}
const GVG_HILL_CANNONS := {"cannon_hill_01": [-6.0, -4.0], "cannon_hill_02": [6.0, 4.0]}
## Estrada dos aríetes do NORTE (contra o portão principal do SUL), um por ponte; o sul é o espelho.
const GVG_RAM_ROUTES_N := {"ram_01": [[-6.0, -18.0], [-45.0, -8.0], [-45.0, 8.0], [-18.0, 20.0], [0.0, 26.6]],
	"ram_02": [[6.0, -18.0], [45.0, -8.0], [45.0, 8.0], [18.0, 20.0], [0.0, 26.6]]}
const GVG_GATE_HALF := {"main": 3.0, "side": 2.0}       # meia-largura da passagem (m)
const GVG_ZONE_KEYS := ["size", "spawn", "obstacles", "portals", "spawners", "hangouts", "npcs", "town", "roads", "water"]

static func _gvg_field() -> MapDef:
	var d := {"id": GVG_FIELD_ID, "name": "Campo da Guerra", "is_town": false, "instance": true, "level_range": Vector2i(10, 50),
		"size": Vector2(200, 120), "ground_color": Color(0.46, 0.58, 0.36), "ground_color_alt": Color(0.42, 0.53, 0.33),
		"ambient": Color(0.95, 0.9, 0.84), "sun_energy": 1.1, "spawn_point": _v3(GVG_POINTS_N["spawn"]) * -1.0, "bot_population": 0}
	var raw := gvg_field_raw()
	if not raw.is_empty() and GVG_ZONE_KEYS.all(func(k): return raw.has(k)):
		var z := load_zone(GVG_FIELD_ID)
		z.erase("npc_pos")
		z["portals"] = []                    # sair é do GvgSystem
		z["spawners"] = []
		z["raid"] = {}
		z["raids"] = []
		z["bot_hangouts"] = []
		var gates: Array = []
		for k in ["main_N", "side_N", "rear_N", "main_S", "side_S", "rear_S"]:     # postigo de trás: só o dono passa (barreira do GvgSystem)
			gates.append(gvg_point("gate_" + k))
		z["obstacles"] = (z["obstacles"] as Array).filter(func(o: Dictionary): return not gates.any(func(g: Vector3): return Vector2(o["pos"].x - g.x, o["pos"].z - g.z).length() < 1.2))
		d.merge(z, true)
		d["spawn_point"] = gvg_point("spawn_S")
		return _mk(d)
	var obs: Array = []
	for sg in [1.0, -1.0]:                     # 1 = norte; -1 = sul (espelho)
		for w in [[-20.5, -30.0, 35.0, 1.6], [20.5, -30.0, 35.0, 1.6], [-9.5, -42.0, 13.0, 1.2], [9.5, -42.0, 13.0, 1.2], [0.0, -51.0, 33.0, 1.2]]:
			obs.append(_ob("wall", float(w[0]) * sg, float(w[1]) * sg, float(w[2]), 4.0, float(w[3]), C_STONE))
		for w in [[-38.0, -34.0, 8.0], [-38.0, -51.0, 18.0], [38.0, -45.0, 30.0], [-16.0, -46.5, 9.0], [16.0, -46.5, 9.0]]:
			obs.append(_ob("wall", float(w[0]) * sg, float(w[1]) * sg, 1.6, 4.0, float(w[2]), C_STONE))
	for seg in [[-100.0, -48.0], [-42.0, -12.0], [12.0, 42.0], [48.0, 100.0]]:     # rio (as pontes e a ilha do morro ficam livres)
		var x0: float = seg[0]
		var x1: float = seg[1]
		obs.append(_ob("rock", (x0 + x1) * 0.5, 0.0, x1 - x0, 0.6, 4.0, Color(0.3, 0.45, 0.62)))
	for r in [[-30.0, 5.0], [30.0, -5.0], [-70.0, 18.0], [70.0, -18.0], [-66.0, -22.0], [66.0, 22.0]]:     # ruínas para se cobrir
		obs.append(_ob("pillar", float(r[0]), float(r[1]), 2.2, 2.0, 2.2, C_RUIN))
	d["obstacles"] = obs
	return _mk(d)

## JSON cru do campo da guerra ({} sem o arquivo).
static var _gvg_raw: Dictionary = {}           # JSON lido uma vez (gvg_point/gate_box_of rodam na guerra: 1 leitura ≈ 6 ms)

## Só leitura: o dicionário é o do cache.
static func gvg_field_raw() -> Dictionary:
	if not _gvg_raw.is_empty():
		return _gvg_raw
	if not FileAccess.file_exists(ZONE_PATH % GVG_FIELD_ID):
		return {}
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % GVG_FIELD_ID))
	_gvg_raw = v if v is Dictionary else {}
	return _gvg_raw

## Ponto da guerra por chave "<nome>_<N|S>" (spawn_N, forward_S, gate_main_N, gate_side_S, crystal_N, cannon_N_01, ram_spawn_S_02)
## ou "cannon_hill_01": marcador do JSON (SPAWN_side_N, SPAWN_forward_N, OBJ_gate_main_N, OBJ_cannon_N_01...) ou as constantes.
static func gvg_point(key: String) -> Vector3:
	var raw := gvg_field_raw()
	var mk: Dictionary = raw.get("markers", {}) if raw.get("markers") is Dictionary else {}
	var names := {"spawn": "SPAWN_side_", "forward": "SPAWN_forward_"}
	var side := ""
	var base := key
	if key.begins_with("cannon_hill"):
		var hn := "OBJ_" + key
		if mk.has(hn) and mk[hn] is Dictionary and mk[hn].has("pos"):
			return _v3(mk[hn]["pos"])
		return _v3(GVG_HILL_CANNONS.get(key, [0.0, 0.0]))
	for s in ["_N", "_S"]:
		if key.ends_with(s) or key.contains(s + "_"):
			side = s.substr(1)
			base = key.replace(s, "")
	var mname: String = str(names.get(base, "OBJ_" + base + "_")) + side
	if base.begins_with("cannon_") or base.begins_with("ram_spawn_"):
		var num := base.get_slice("_", base.get_slice_count("_") - 1)
		mname = "OBJ_" + base.trim_suffix("_" + num) + "_" + side + "_" + num
	if mk.has(mname) and mk[mname] is Dictionary and mk[mname].has("pos"):
		return _v3(mk[mname]["pos"])
	var p := _v3(GVG_POINTS_N.get(base, [0.0, 0.0]))
	return p if side == "N" else p * -1.0

## Estrada do aríete `ram_<NN>` do lado `side` (contra o portão principal do outro lado): JSON `gvg.ram_routes` ou as constantes.
static func gvg_ram_route(side: String, ram: String) -> Array:
	var raw := gvg_field_raw()
	var g: Dictionary = raw.get("gvg", {}) if raw.get("gvg") is Dictionary else {}
	var rr: Dictionary = g.get("ram_routes", {}) if g.get("ram_routes") is Dictionary else {}
	var key := "%s_%s" % [ram, side]
	var out: Array = []
	if rr.get(key) is Array:
		for pt in rr[key]:
			out.append(_v3(pt))
		return out
	for pt in GVG_RAM_ROUTES_N.get(ram, []):
		out.append(_v3(pt) * (1.0 if side == "N" else -1.0))
	return out

# ---------------------------------------------------------------------------
## Ato IV — O Enxame Vivo (50-55; GDD design/gdd/ato4-enxame-50-55.md, WP5). Três mapas do Blender: o Forte Semeadura
## (hub sitiado, tools/blender/zones/build_semeadura.py), os Campos Vivos (build_living_fields.py) e a Mata de Esporos
## (build_spore_wood.py). Estágios S0-S4 (GDD §2.3) pelas missões abaixo (WP10): spawners, nós, NPCs e peças do GLB por
## `if`/`unless` (WorldState). O Ninho, as duas masmorras e a raide são do WP6 (ACT4_WP6_MAPS): até entrarem no catálogo,
## as passagens ficam em `future_portals` dos JSON (tools/blender/zones/act4_ready.py) e os portões em ACT4_WP6_GATES.
const Q4_WALL := "hx4_wall"            # S1 Muralha: Trincheira reacesa, cerco cala, Ninhada II nos Campos, porta sul abre
const Q4_HARVEST := "hx4_harvest"      # S2 Colheita: metade dos nós dos Campos some, Tomados somem, cristal no Posto, dg_digest
const Q4_SPORES := "hx4_spores"        # S3 Esporos: Ninhada III na Mata, Pilar para, Boca do Ninho abre
const Q4_MOTHER := "hx4_mother"        # S4 Silêncio: os nós que sobram nos campos secam
const Q4_EPILOGUE := "hx4_epilogue"    # fim do ato (trigo verde, tela "Fim do Ato IV")
const ACT4_END_QUEST := Q4_EPILOGUE    # entregar à Comandante Brena = tela "Fim do Ato IV" (hud.show_act_end(4))
const ACT4_STAGE_QUESTS := [Q4_WALL, Q4_HARVEST, Q4_SPORES, Q4_MOTHER, Q4_EPILOGUE]
const ACT4_MAPS := ["city_semeadura", "field_living", "field_spore"]
## WP6 (Fable, em paralelo): entram no catálogo quando os JSON/GLB chegarem (passos no production/session-state/agent-act4-wp5.md).
const ACT4_WP6_MAPS := ["hive_core", "dg_brood", "dg_digest", "hive_heart"]
## Portões das passagens do WP6: aplicados pelo load_zone quando o portal sair de future_portals (como MARSH_GATES).
const ACT4_WP6_GATES := {
	"to_dg_brood": {"level": 51, "quest": "hx4_brood_open", "text": "O Celeiro Inchado está trancado por dentro, e a porta pulsa. O Velho Tomé sabe por onde se entra."},
	"to_dg_digest": {"level": 53, "quest": Q4_HARVEST, "text": "O Recife de Quitina está fechado como uma concha. Primeiro derrube a Rainha-Ninhada dos Túneis."},
	"to_hive_core": {"level": 54, "quest": Q4_SPORES, "text": "A Boca do Ninho está cerrada. Enquanto o Pilar-esporo soltar nuvens, ela não abre."},
	"to_hive_heart": {"level": 55, "quest": Q4_MOTHER, "text": "A Porta do Coração só se abre quando a Mãe-Ninho cair. Ela ainda pulsa do outro lado."},
}

## Forte Semeadura: serviços da praça (posição do npc_pos do JSON; estágio de `stage_npcs`). Mesmo formato de LUMERIA_NPCS.
const SEMEADURA_NPCS := {
	"semeadura_commander": ["Comandante Brena", "quest", Color(0.62, 0.6, 0.66), ["O Forte Semeadura é o último muro de Verdália. Atrás dele tem gente; na frente, o campo que come.",
		"Tochas na Trincheira, estacas no vão, e ninguém pisa no chão escuro sem motivo."], {}],
	"semeadura_board": ["Quadro do Forte", "board", Color(0.7, 0.64, 0.52), ["Bilhetes presos com espinho: \"nó perto dos silos\", \"roedores no trigal\", \"quem viu o Tobias?\".",
		"Um aviso em letra firme: \"Quebrem os nós. O chão volta a ser terra.\""], {"model": "prop_statue"}],
	"semeadura_smith": ["Ferreiro Damião", "smith", Color(0.68, 0.5, 0.36), ["Casca de enxame é dura, mas racha no calor. Eu faço joia dela.", "Aprimoro o que você trouxer. O martelo não tem medo de bicho."], {}],
	"semeadura_alchemist": ["Alquimista Leocádia", "alchemy", Color(0.54, 0.72, 0.56), ["O musgo que eles trazem nas costas cura o enxame. Eu destilo o que cura a gente.", "Poção antes da Trincheira, não depois."], {}],
	"semeadura_merchant": ["Mercador Silvano", "merchant", Color(0.82, 0.68, 0.46), ["O que chega de Lumeria pela estrada norte eu vendo. O que você tira dos bichos, eu compro.", "Quitina tem saída. Ninguém sabe para quê, mas tem."], {"shop": "merchant"}],
	"semeadura_storage": ["Guarda-volumes Ezequiel", "storage", Color(0.48, 0.58, 0.72), ["O baú é o mesmo de Aldara a Lumeria. Aqui ele só fica mais cheio de casca.", "Deixe o peso aqui. Lá fora, quem anda devagar é comido."], {}],
	"semeadura_relic": ["Irmão Fausto, o Relicário", "relic", Color(0.94, 0.72, 0.38), ["Moeda lendária vira peça de lenda, até num forte sitiado.", "Ouro compra moeda, se a pressa apertar."], {}],
	"semeadura_lucid_0": ["Lúcida Isaura", "villager", Color(0.62, 0.64, 0.74), ["A Irmã Clara mandou a gente. Quem aprendeu a ficar acordado aprende a segurar tocha.", "Lá em Lumeria o problema era a música. Aqui é o silêncio do campo."], {}],
	"semeadura_lucid_1": ["Lúcido Matias", "villager", Color(0.58, 0.62, 0.72), ["Trouxemos pão e óleo para as tochas. A estrada norte ainda é segura.", "Dizem que o zumbido cresce à noite. Eu durmo de qualquer jeito: aprendi em Lumeria."], {}],
	"trench_sergeant": ["Sargento Rocha", "quest", Color(0.6, 0.56, 0.5), ["A Trincheira é a linha. Atrás dela, o Forte; na frente, o que sobe do sul.", "Eles chegam em bando e pisam a brasa. Segure a linha até a leva quebrar."], {}],
	"semeadura_refugee_a": ["Refugiado Elias", "villager", Color(0.6, 0.54, 0.48), ["Eu tinha um trigal. Agora o trigal me tem.", "A Anciã Joaquina conta a gente toda manhã."], {"wander": 2.0}],
	"semeadura_refugee_b": ["Refugiada Marta", "villager", Color(0.66, 0.56, 0.52), ["Minha filha dorme abraçada na foice do pai. Não tiro dela.", "Pão de Lumeria é duro, mas é pão."], {"wander": 2.0}],
	"semeadura_refugee_c": ["Refugiado Teodoro", "villager", Color(0.56, 0.52, 0.46), ["O boi da gente foi o primeiro a mudar. Os olhos ficaram de casca.", "Eu não volto pro sul. Nem quando acabar."], {"wander": 2.0}],
	"semeadura_refugee_d": ["Menino Davi", "villager", Color(0.84, 0.7, 0.48), ["Eu vi uma estrela verde cair! Fez um barulho de panela!", "Minha mãe diz que o zumbido é só o vento."], {"wander": 2.0}],
}

## Campos Vivos: a Granja do Velho Tomé (hub sem cristal) e o Posto dos Ceifeiros. Mesmo formato.
const LIVING_FIELD_NPCS := {
	"old_tome": ["Velho Tomé", "quest", Color(0.62, 0.56, 0.44), ["Setenta colheitas nesta granja. Nunca vi trigo com fome.", "Minha família foi para os silos quando o chão escureceu. Ninguém voltou."], {}],
	"granja_hand": ["Peão Joel", "villager", Color(0.58, 0.5, 0.38), ["Eu fecho a cerca toda noite. De manhã tem raiz por baixo.", "Seu Tomé não sai daqui. Então eu também não."], {"wander": 3.0}],
	"granja_healer": ["Curandeira Benvinda", "merchant", Color(0.92, 0.88, 0.82), ["Mordida de roedor inflama. Poção cedo, antes da febre.", "O chão escuro chupa a força da gente. Saia de cima dele e beba."], {"shop": "healer"}],
	"reaper_quartermaster": ["Intendente Ceifeira Socorro", "merchant", Color(0.78, 0.66, 0.48), ["Corda, poção e pedra de amolar. Foice cega não corta casca.", "Venda o que tirar dos bichos. A Granja precisa de tudo."], {"shop": "merchant"}],
}

## Mata de Esporos: o Posto Avançado da Trincheira (hub; cristal em S2). Mesmo formato.
const SPORE_NPCS := {
	"outpost_sergeant": ["Sargenta Valéria", "quest", Color(0.58, 0.6, 0.64), ["O Posto Avançado é uma promessa: se a Trincheira aguentou, a Mata também cai.", "As sinapses ficam atrás do bando. Mate o que brilha e o resto se perde."], {}],
	"outpost_quartermaster": ["Intendente Abílio", "merchant", Color(0.8, 0.68, 0.5), ["Poção, corda e pano molhado para o esporo. O pano vende mais.", "Quitina e glândula: eu compro tudo que o Micólogo não quiser."], {"shop": "merchant"}],
	"outpost_medic": ["Enfermeira Iolanda", "merchant", Color(0.92, 0.9, 0.86), ["Esporo no pulmão eu não tiro. Poção eu dou.", "Quem volta da Cratera volta calado. É assim que eu sei quem chegou perto."], {"shop": "healer"}],
}

## Sentinelas das portas dos hubs dos campos ([x, z, virado°] escritos aqui; viram `dawn_garrison`, força Balance.KHARZUN_GUARD_POWER).
const ACT4_HUB_GUARDS := {
	"field_living": {"living_g_spearman_0": [12.0, 3.0, 90.0], "living_g_crossbow_1": [-12.0, -3.0, 270.0], "living_g_spearman_2": [3.0, -12.0, 180.0], "living_g_crossbow_3": [-3.0, 12.0, 0.0]},
	"field_spore": {"spore_g_spearman_0": [3.0, -12.0, 180.0], "spore_g_crossbow_1": [12.0, -3.0, 90.0], "spore_g_spearman_2": [-3.0, 12.0, 0.0], "spore_g_crossbow_3": [-12.0, 3.0, 270.0]},
	"hive_core": {"hive_core_g_spearman_0": [9.0, 74.0, 90.0], "hive_core_g_crossbow_1": [-9.0, 70.0, 270.0], "hive_core_g_spearman_2": [2.0, 63.0, 0.0], "hive_core_g_crossbow_3": [-2.0, 81.0, 180.0]},
}

## Investida de S0 (GDD ato4 §2.3/§5): a Ninhada I sobe pelo sul até o vão da Trincheira. Uma rota só (`cerco_trincheira` do JSON,
## `unless hx4_wall`), no relógio do SiegeSystem em pressão 1 (SIEGE["city_semeadura"]); números do ritmo em Balance.SIEGE_MAP.
const SEMEADURA_RAIDS := {
	"cerco_trincheira": {"every": 120.0, "jitter": 20.0, "lifetime": 200.0,
		"waves": [{"mobs": {"gnawer_b1": 5, "leaper_b1": 2}}, {"mobs": {"carapace_b1": 1}, "every_nth": 2}],
		"say_start": "Um zumbido sobe do sul: a Ninhada atravessa o restolho rumo à Trincheira de Fogo!",
		"say_arrived": "A Ninhada chegou à Trincheira! Segurem a linha das tochas!",
		"say_repelled": "A leva quebrou na Trincheira. As tochas seguem acesas!",
		"say_retreat": "O que sobrou da leva volta rastejando para o chão escuro."},
}

## Ajustes dos spawners do enxame (catálogo, sobre o que o JSON traz):
## - `unless` em lista vira "a|b" (qualquer uma; o WorldState lê lista como "todas"): a Boca-de-Raiz da Ninhada I some no S1;
## - bandos do enxame (count > 1) x Balance.SWARM_SPAWN_MULT (raio x √mult: mesma densidade);
## - Boca-de-Raiz só nasce na biomassa (`creep_only`, GDD §7.1.7);
## - Nó da Colmeia: raio de biomassa do JSON (`creep_radius`, creep_hint.nodes) e renascer em Balance.NODE_RESPAWN_S;
## - Grande Sinapse do Pilar existe a partir de S2 (a Q4-11, que liga o S3, pede 2 delas junto ao Pilar).
const PILLAR_SYNAPSE := [-30.0, 62.0]

static func _swarm_spawners(z: Dictionary, raw: Dictionary, mult: bool = true, map_id: String = "") -> void:
	var radii := {}
	for n in (raw.get("creep_hint", {}) as Dictionary).get("nodes", []):
		if n is Array and (n as Array).size() >= 3:
			radii[Vector2(float(n[0]), float(n[1]))] = float(n[2])
	var default_r := float((raw.get("creep_hint", {}) as Dictionary).get("node_radius", 0.0))
	for sp in z["spawners"]:
		var mid: String = sp["monster_id"]
		if sp.get("unless") is Array:
			sp["unless"] = "|".join((sp["unless"] as Array).map(func(x): return str(x)))
		var swarm: bool = MonstersCatalog.ACT4_BROOD.has(mid) and mid != "hive_node"
		if mult and swarm and int(sp["count"]) > 1:
			sp["count"] = int(round(int(sp["count"]) * Balance.SWARM_SPAWN_MULT))
			sp["radius"] = float(sp["radius"]) * sqrt(Balance.SWARM_SPAWN_MULT)
		var map_k := float(Balance.SWARM_MAP_SPAWN_MULT.get(map_id, 1.0))
		if mult and swarm and map_k != 1.0:          # mapa com bando a mais (Balance.SWARM_MAP_SPAWN_MULT): mesma densidade, raio x √k
			sp["count"] = maxi(1, int(round(int(sp["count"]) * map_k)))
			sp["radius"] = float(sp["radius"]) * sqrt(map_k)
		if mid.begins_with("root_maw"):
			sp["creep_only"] = true
		if mid == "hive_node":
			var key := Vector2(sp["pos"].x, sp["pos"].z)
			var r: float = float(radii.get(key, default_r))
			if r > 0.0:
				sp["creep_radius"] = r
			sp["respawn"] = Balance.NODE_RESPAWN_S
		if mid == "grand_synapse_b3" and Vector2(sp["pos"].x - PILLAR_SYNAPSE[0], sp["pos"].z - PILLAR_SYNAPSE[1]).length() < 1.0:
			sp.erase("unless")
			sp["if"] = Q4_HARVEST

## Chefes de campo (boss_hint dos JSON, WP8): um spawner por chefe que já existe no catálogo; renasce em WORLD_BOSS_RESPAWN_S.
static func _field_bosses(z: Dictionary, raw: Dictionary) -> void:
	for b in raw.get("boss_hint", []):
		var bid: String = FIELD_BOSS_ALIAS.get(str(b["id"]), str(b["id"]))
		if GameData.monsters.has(bid):
			z["spawners"].append(_sp(bid, float(b["pos"][0]), float(b["pos"][1]), 2.0, 1, Balance.WORLD_BOSS_RESPAWN_S))

## boss_hint do JSON com outro id que o do catálogo (Ato V: o build_bronze_forges grava "boss_matilheira").
const FIELD_BOSS_ALIAS := {"boss_matilheira": "boss_houndmistress"}

## Volta para o Forte sem portão (o id `to_city_semeadura` é o mesmo do postigo de Lumeria).
static func _act4_free_back(z: Dictionary) -> void:
	for pt in z["portals"]:
		if pt["target_map"] in ["city_semeadura", "city_lumeria"]:
			pt.erase("gate")

static func _act4_guards(map_id: String) -> Array:
	var out: Array = []
	for d in dawn_garrison(ACT4_HUB_GUARDS.get(map_id, {}), map_id.trim_prefix("field_") + "_g_"):
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		out.append(d)
	return out

## Forte Semeadura (50-55): forte murado de raio 30 no centro (cristal e serviços na praça, Torre do Farol), Silos Queimados
## ao norte, Moinho Partido a leste (portão para os Campos), Trincheira de Fogo ao sul (cerco de S0, porta para a Mata),
## Acampamento dos Refugiados a oeste (chegada de Lumeria). Nós ao sul da Trincheira até o S1 (Q4-02).
static func _semeadura() -> MapDef:
	var z := load_zone("city_semeadura")
	var raw := act3_zone_data("city_semeadura")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("city_semeadura", npc_pos) + _act3_npcs(SEMEADURA_NPCS, npc_pos, 1500)
	for d in npcs:
		var ex: Dictionary = (SEMEADURA_NPCS.get(d["id"], ["", "", Color.WHITE, [], {}]) as Array)[4]
		if ex.has("wander"):
			d["wander"] = ex["wander"]
	for pre in ["semeadura_g_", "semeadura_t_"]:                 # portas do muro e postos da Trincheira
		for d in dawn_garrison(npc_pos, pre):
			d["power"] = Balance.KHARZUN_GUARD_POWER
			d["respawn"] = KHARZUN_RESPAWN
			if pre == "semeadura_t_" and not str(d["id"]).contains("crossbow"):
				d["responder"] = true                            # lanceiros da Trincheira acodem o vão (SiegeSystem)
			npcs.append(d)
	npcs.append_array(crystal_npc("city_semeadura"))
	npcs.append_array(trainer_npc("city_semeadura"))
	npcs.append_array(intendant_npc("city_semeadura"))
	npcs.append_array(auction_npc("city_semeadura"))
	npcs.append_array(lapidary_npc("city_semeadura"))     # Lapidário (gems)
	npcs.append_array(living_npcs(LIVING_NPCS["city_semeadura"]))
	_act3_finish(z, "city_semeadura", npcs, raw)
	_act4_free_back(z)
	_swarm_spawners(z, raw)
	z.merge({"id": "city_semeadura", "name": "Forte Semeadura", "is_town": false, "hub": true, "level_range": Vector2i(50, 55), "road_events": [],
		"siege": SIEGE["city_semeadura"],
		"ground_color": Color(0.5, 0.44, 0.35), "ground_color_alt": Color(0.46, 0.4, 0.32), "ambient": Color(0.98, 0.9, 0.82), "sun_energy": 1.1,
		"bot_population": 8}, true)
	return _mk(z)

## Campos Vivos (50-52): Granja do Velho Tomé no centro (sem cristal), Trigal Carnívoro (O), Celeiro Inchado (N, dg_brood WP6),
## Capela da Colheita (L), Posto dos Ceifeiros (S), Poço de Raiz (chefe de campo, WP8). Ninhada I até S1, II depois; Tomados até S2.
static func _living_fields() -> MapDef:
	var z := load_zone("field_living")
	var raw := act3_zone_data("field_living")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_living", npc_pos) + _act3_npcs(LIVING_FIELD_NPCS, npc_pos, 1600)
	for d in npcs:
		var ex: Dictionary = (LIVING_FIELD_NPCS.get(d["id"], ["", "", Color.WHITE, [], {}]) as Array)[4]
		if ex.has("wander"):
			d["wander"] = ex["wander"]
	npcs.append_array(_act4_guards("field_living"))
	_act3_finish(z, "field_living", npcs, raw)
	_act4_free_back(z)
	_swarm_spawners(z, raw, true, "field_living")
	_field_bosses(z, raw)
	z.merge({"id": "field_living", "name": "Campos Vivos", "is_town": false, "level_range": Vector2i(50, 52),
		"ground_color": Color(0.68, 0.66, 0.44), "ground_color_alt": Color(0.63, 0.61, 0.41), "ambient": Color(0.98, 0.95, 0.86), "sun_energy": 1.15,
		"bot_population": 6}, true)
	return _mk(z)

## Mata de Esporos (52-54): Posto Avançado da Trincheira no centro (cristal em S2), Bosque de Talos (O), Recife de Quitina (N,
## dg_digest WP6), Cratera da Queda (L, Coro Faminto WP8), Ninho Velho (S, chefe de campo WP8), Boca do Ninho (hive_core WP6).
static func _spore_wood() -> MapDef:
	var z := load_zone("field_spore")
	var raw := act3_zone_data("field_spore")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_spore", npc_pos) + _act3_npcs(SPORE_NPCS, npc_pos, 1700)
	npcs.append_array(_act4_guards("field_spore"))
	npcs.append_array(crystal_npc("field_spore"))
	_act3_finish(z, "field_spore", npcs, raw)
	_act4_free_back(z)
	_swarm_spawners(z, raw)
	_field_bosses(z, raw)
	_world_bosses(z, raw)
	z.merge({"id": "field_spore", "name": "Mata de Esporos", "is_town": false, "hub": true, "level_range": Vector2i(52, 54),
		"ground_color": Color(0.58, 0.58, 0.45), "ground_color_alt": Color(0.54, 0.54, 0.42), "ambient": Color(0.94, 0.96, 0.88), "sun_energy": 1.05,
		"bot_population": 5}, true)
	return _mk(z)

## Ninho e o resto do WP6 (GDD ato4 §2.2): o Posto da Trincheira na Boca (hub, raio 12; cristal em S4), Ninhada III só (o mapa abre
## em S3), 23 nós que nunca saem por estágio (o Ninho continua vivo em S4), Câmara da Mãe ao norte, Porta do Coração (hive_heart).
const HIVE_NPCS := {
	"hive_trench_captain": ["Capitã Inês, da Trincheira", "quest", Color(0.6, 0.58, 0.62), ["Estamos dentro. Daqui para a frente o chão é carne, e a carne lembra de quem pisa.",
		"A Mãe fica ao norte, debaixo do coração. Quebre os nós no caminho, senão não sobra chão para ficar de pé."], {}],
	"hive_trench_quartermaster": ["Intendente Lauro", "merchant", Color(0.8, 0.68, 0.5), ["Poção, corda e pano para o nariz. Aqui dentro o ar morde.",
		"Quitina daqui é a mais dura que eu já vi. Compro tudo."], {"shop": "merchant"}],
	"hive_trench_medic": ["Enfermeiro Caetano", "merchant", Color(0.92, 0.9, 0.86), ["Ácido do lago come a bota primeiro, depois o pé. Não pise na água.",
		"Poção antes da Câmara, não depois."], {"shop": "healer"}],
}
## Válvulas das Câmaras de Digestão (GDD §2.2; valve_hint do JSON): a caixa sela a saída do salão enquanto o nó dele vive. O nó
## morto liga a marca de mundo `valve_<mapa>_<id>` por Balance.VALVE_OPEN_S (CreepSystem.on_node_death, chave `opens` do spawner);
## a caixa tem `no_mark` (WorldState) e sai da colisão e da vista enquanto a marca vale.
static func valve_mark(map_id: String, vid: String) -> String:
	return "valve_%s_%s" % [map_id, vid]

static func _valves(z: Dictionary, raw: Dictionary, map_id: String) -> void:
	for v in (raw.get("valve_hint", {}) as Dictionary).get("valves", []):
		var mark := valve_mark(map_id, str(v["id"]))
		var sz: Array = v.get("size", [1.6, 3.0, 12.0])
		var ob := _ob("wall", float(v["pos"][0]), float(v["pos"][1]), float(sz[0]), float(sz[1]), float(sz[2]), Color(0.66, 0.68, 0.5), float(v.get("rot", 0.0)))
		ob["no_mark"] = mark
		z["obstacles"].append(ob)
		var np := Vector2(float(v["node"][0]), float(v["node"][1]))
		for sp in z["spawners"]:
			if sp["monster_id"] == "hive_node" and Vector2(sp["pos"].x, sp["pos"].z).distance_to(np) < 1.0:
				sp["opens"] = mark

## Altura (m) do plano da biomassa no mapa (creep_hint.plane_y_mm do JSON; padrão 6,6 mm): nas masmorras do Ato IV o piso dos
## salões fica a 20-24 mm e o plano sobe para 26,6 mm. Para a apresentação (creep_view).
static func creep_plane_y(map_id: String) -> float:
	var raw := act3_zone_data(map_id)
	return float((raw.get("creep_hint", {}) as Dictionary).get("plane_y_mm", 6.6)) / 1000.0

static func _hive_core() -> MapDef:
	var z := load_zone("hive_core")
	var raw := act3_zone_data("hive_core")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _act3_npcs(HIVE_NPCS, npc_pos, 1800)
	npcs.append_array(_act4_guards("hive_core"))
	npcs.append_array(crystal_npc("hive_core"))
	_act3_finish(z, "hive_core", npcs, raw)
	_act4_free_back(z)
	for pt in z["portals"]:                    # volta para a Mata sem portão (o id é o mesmo da Boca do Ninho? não: to_field_spore)
		if pt["target_map"] == "field_spore":
			pt.erase("gate")
	_swarm_spawners(z, raw)
	z.merge({"id": "hive_core", "name": "O Ninho", "is_town": false, "hub": true, "level_range": Vector2i(54, 55), "mounts_ok": true,
		"ground_color": Color(0.5, 0.52, 0.4), "ground_color_alt": Color(0.46, 0.48, 0.37), "ambient": Color(0.94, 0.9, 0.78), "sun_energy": 0.95,
		"bot_population": 3}, true)
	return _mk(z)

# ---------------------------------------------------------------------------
## Ato V — O Tributo (55-60; GDD design/gdd/ato5-tributo-55-60.md, WP5). Três mapas do Blender: o Acampamento da Concórdia
## (hub sitiado, tools/blender/zones/build_concordia.py), os Campos de Cinza (build_ash_fields.py) e as Forjas de Bronze
## (build_bronze_forges.py). Estágios S0-S4 (GDD §2.3) pelas missões abaixo (WP10): spawners, NPCs, cristais, portais e peças do
## GLB por `if`/`unless` (WorldState). Tributo de Sangue só nos campos (MapDef.tribute; nunca no hub, AC5-09). A Arena, a Fundição,
## a Cidadela e a raide são do WP6 (ACT5_WP6_MAPS): até entrarem, as passagens ficam em `future_portals` dos JSON
## (tools/blender/zones/act5_ready.py) e os portões em ACT5_WP6_GATES.
const Q5_LINE := "hx5_line"            # S1 Linha: o cerco para, tendas dos povos, cristal no Posto dos Batedores, abre field_forge
const Q5_ARENA := "hx5_arena"          # S2 Unção: Ungidos (g2) nos dois campos, abre dg_foundry, cristal nos Clãs Livres
const Q5_FOUNDRY := "hx5_foundry"      # S3 Portão: 2 dos 5 altares dos Campos de Cinza somem, abre throne_citadel
const Q5_CHAMPION := "hx5_champion"    # S4 Última Manhã: os altares dos campos secam (o Tributo dos campos não sobe mais), throne_heart
const Q5_EPILOGUE := "hx5_epilogue"    # fim do jogo (tela "Fim do Jogo", WP10)
const ACT5_STAGE_QUESTS := [Q5_LINE, Q5_ARENA, Q5_FOUNDRY, Q5_CHAMPION, Q5_EPILOGUE]
const ACT5_MAPS := ["city_concordia", "field_ash", "field_forge"]
const ACT5_FIELDS := ["field_ash", "field_forge"]
const ACT5_WP6_MAPS := ["dg_arena", "dg_foundry", "throne_citadel", "throne_heart"]
## Missões que os portões e o cerco pedem: chegaram no WP10 (QuestsCatalog.act5_tribute); as listas ficam vazias (o check acusa id pendente).
const PENDING_GATE_QUESTS_ACT5 := []
## Cabanas/acampamentos com NPC de missão: as cadeias chegaram no WP10 (QuestsCatalog.ACT5_CHAINS).
const PENDING_GIVERS_ACT5 := []
## Entregar o epílogo à Marechala = tela "Fim do Jogo" + créditos (GameEndScreen, uma vez por personagem: SimEntity.game_end_seen).
const ACT5_END_QUEST := Q5_EPILOGUE
## Portões das passagens do WP6 (aplicados pelo load_zone quando o portal sair de future_portals). `hx5_colosseum` = Q5-06 (REACH ao
## Coliseu, WP10: o id é desta tabela).
const ACT5_WP6_GATES := {
	"to_dg_arena": {"level": 56, "quest": "hx5_colosseum", "text": "Areia escorre pela porta do Coliseu. Ninguém desce sem antes achar a entrada com os Batedores (nível 56)."},
	"to_dg_foundry": {"level": 58, "quest": Q5_ARENA, "text": "A Fundição está fechada a ferro quente. Só depois que o Lanista cair os Clãs Livres arrombam o portão (nível 58)."},
	"to_throne_citadel": {"level": 59, "quest": Q5_FOUNDRY, "text": "O Portão do Trono não cede enquanto a Fundidora alimentar a chama dele (nível 59)."},
	"to_throne_heart": {"level": 60, "quest": Q5_CHAMPION, "text": "O Trono Rubro dorme atrás do Campeão Eterno. Derrube-o primeiro (nível 60)."},
}
## Pacote de Cães de Brasa: matilha de 3 (GDD §3.3), fora do × de densidade e do VOTIVE_SPAWN_MULT.
const VOTIVE_HOUND_PACK := 3

## Concórdia: serviços da praça e tendas dos povos (posição do npc_pos do JSON; estágio de `stage_npcs`). Formato de LUMERIA_NPCS.
## Nomes são provisórios (GDD §5: placeholders até o narrative-director).
const CONCORDIA_NPCS := {
	"concordia_leader": ["Marechala Vitória, da Concórdia", "quest", Color(0.66, 0.6, 0.5), ["Cinco povos, um acampamento, uma linha de estacas. Ninguém aqui confia em ninguém, e é por isso que funciona.",
		"Os Votivos não morrem direito. Morrem e o chão fica com sede. Quebre os altares antes de encher o chão de corpos."], {}],
	"concordia_board": ["Quadro da Concórdia", "board", Color(0.7, 0.64, 0.52), ["Avisos em cinco letras diferentes. Um diz: \"altar perto da trincheira velha\". Outro só tem um desenho de cão em chamas.",
		"Embaixo, riscado a faca: \"quem matar demais perto do altar, chama o Arauto\"."], {"model": "prop_statue"}],
	"concordia_smith": ["Ferreira Odete", "smith", Color(0.7, 0.5, 0.36), ["Bronze dos Votivos é morno mesmo frio. Eu bato assim mesmo.", "Aprimoro o que você trouxer. O malho não pergunta de que povo você é."], {}],
	"concordia_alchemist": ["Alquimista Severino", "alchemy", Color(0.56, 0.7, 0.58), ["Brasa de Juramento não apaga nem na água. Na poção, ela segura o fôlego.", "Poção antes do altar. Depois, só reza."], {}],
	"concordia_merchant": ["Mercadora Iracema", "merchant", Color(0.82, 0.68, 0.46), ["Chega carroça de Semeadura toda manhã. O que não é pão, eu vendo.", "Bronze Jurado eu compro. Ninguém sabe derreter, mas todo mundo quer."], {"shop": "merchant"}],
	"concordia_storage": ["Guarda-volumes Firmino", "storage", Color(0.48, 0.58, 0.72), ["O baú é o mesmo de Aldara até aqui. Nunca perdi uma moeda; já perdi muito sono.", "Deixe o peso aqui. Na cinza, quem anda pesado afunda."], {}],
	"concordia_relic": ["Irmã Rosália, a Relicária", "relic", Color(0.94, 0.72, 0.38), ["Moeda lendária vira peça de lenda, até no fim do mundo.", "Ouro compra moeda, se a pressa apertar."], {}],
	# Tratador de montarias do hub do Ato V (Balance.MOUNT_KEEPER_NPCS): troca a montaria (H), inclusive o Corcel de Bronze da raide.
	"concordia_mount_keeper": ["Cavalariço Jonas, da Concórdia", "villager", Color(0.6, 0.5, 0.38), ["Cavalo de Aldara, lobo de Kharzun, bicho de cada povo: aqui todo mundo come do mesmo cocho. Quer trocar de montaria, é comigo.",
		"Dizem que no Trono Rubro tem um corcel de bronze que não cansa. Quem trouxer um, eu escovo. Com lixa, mas escovo."], {}],
	"concordia_envoy_aurora": ["Emissária da Aurora", "quest", Color(0.3, 0.42, 0.72), ["A Aurora mandou escudos e quem sabe rezar. Os dois acabam rápido aqui.", "Já seguramos portão contra morto que andava. Morto que jura é pior."], {}],
	"concordia_envoy_elfos": ["Emissário dos Elfos", "quest", Color(0.36, 0.62, 0.42), ["Os nossos arqueiros estão na Linha. Pedi que não errassem; eles riram.", "Vinte anos de guerra com vocês. Agora a gente divide a fogueira."], {}],
	"concordia_envoy_kharzun": ["Emissário dos Clãs Livres", "quest", Color(0.82, 0.48, 0.2), ["Os clãs que largaram o Senhor da Guerra vieram. Os outros viraram Votivo.", "Orc jura uma vez. O Trono Rubro fez eles jurarem de novo. Isso eu não perdoo."], {}],
	"concordia_envoy_lumeria": ["Emissária de Lumeria", "quest", Color(0.62, 0.5, 0.8), ["Lumeria acordou da festa. Viemos ver o que se faz acordado.", "Trouxe lanternas. Aqui a noite é vermelha demais."], {}],
	"concordia_envoy_semeadura": ["Emissário de Semeadura", "quest", Color(0.88, 0.76, 0.36), ["O trigo verde voltou em Semeadura. A gente trouxe pão, e trouxe foice.", "O Forte aguentou o enxame. A Concórdia aguenta isso."], {}],
	"line_sergeant": ["Sargento Aragão, da Linha", "quest", Color(0.6, 0.56, 0.5), ["A Linha de Estacas é tudo que separa o Acampamento da cinza. Cada estaca tem um nome riscado.",
		"Eles vêm em bando e não recuam. Segure a leva no vão até ela quebrar."], {}],
	"concordia_wounded_a": ["Ferido Otacílio", "villager", Color(0.6, 0.54, 0.48), ["Ele caiu e levantou. Eu vi. Caiu e levantou com o mesmo juramento na boca.", "Não é a perna que dói. É lembrar."], {"unless": Q5_EPILOGUE}],
	"concordia_wounded_b": ["Ferida Marisa", "villager", Color(0.66, 0.56, 0.52), ["Era batedora. Agora conto estaca de deitada.", "A Curandeira diz que eu volto pra Linha. Eu acredito nela."], {"unless": Q5_EPILOGUE}],
	"concordia_wounded_c": ["Ferido Bartolomeu", "villager", Color(0.56, 0.52, 0.46), ["Os cães de brasa mordem e a mordida continua queimando.", "Água. Só isso. Água."], {"unless": Q5_EPILOGUE}],
	"concordia_wounded_d": ["Ferida Celeste", "villager", Color(0.84, 0.7, 0.58), ["Eu era de Lumeria. Dancei três anos sem parar. Isso aqui cansa mais.", "Quando sarar, vou pra tenda do meu povo."], {"unless": Q5_EPILOGUE}],
}

## Campos de Cinza: o Posto dos Batedores (hub; cristal em S1) e o ferido do Bivaque Perdido. Mesmo formato.
const ASH_NPCS := {
	"scout_captain": ["Capitão Batedor Silas", "quest", Color(0.6, 0.58, 0.5), ["O Posto é a ponta da Concórdia na cinza. Daqui a gente vê os altares acenderem.",
		"Matar Votivo perto de altar alimenta o altar. Quebre a pedra primeiro, depois a fila."], {}],
	"scout_quartermaster": ["Intendente Neusa", "merchant", Color(0.8, 0.68, 0.5), ["Poção, corda e pano para o rosto. A cinza entra em tudo.", "Bronze e brasa, eu compro. A Concórdia derrete depois."], {"shop": "merchant"}],
	"scout_healer": ["Curandeiro Abel", "merchant", Color(0.92, 0.9, 0.86), ["Queimadura de cão de brasa eu enfaixo. A febre do juramento, não.", "Poção cedo. Na cinza ninguém espera você."], {"shop": "healer"}],
	"lost_bivouac_wounded": ["Batedor Cosme, ferido", "villager", Color(0.58, 0.54, 0.46), ["A patrulha acampou aqui e não voltou. Eu fiquei porque não consigo andar.", "Ouvi espadas a noite toda. Ninguém gritou. Isso é o pior."], {}],
}

## Forjas de Bronze: o Acampamento dos Clãs Livres (hub; cristal em S2) e o 2º olheiro. Mesmo formato.
const FORGE_NPCS := {
	"clan_chief": ["Chefe Brakka, dos Clãs Livres", "quest", Color(0.6, 0.5, 0.4), ["Os clãs que juraram ao Trono viraram bronze. Os que não juraram estão aqui, comigo.",
		"A forja deles nunca apaga. A gente apaga um ferreiro de cada vez."], {}],
	"clan_provisioner": ["Provedora Urza", "merchant", Color(0.8, 0.66, 0.48), ["Carne seca, poção e pedra de amolar. O resto, os Ungidos levaram.", "Bronze Jurado? Compro. Meu clã sabe o que fazer com ele."], {"shop": "merchant"}],
	"clan_smith": ["Ferreiro Durgan", "smith", Color(0.66, 0.46, 0.32), ["Eu malhava pro Senhor da Guerra. Agora malho contra quem ficou do lado dele.", "Aprimoro sua peça na bigorna do clã. Ela não tem juramento nenhum."], {}],
	"forge_lookout_b": ["Olheiro Morv", "villager", Color(0.56, 0.5, 0.42), ["Daqui eu vejo a Forja-Mãe respirar. Quando ela clareia, sai mais Votivo.", "A Kesha anota. Eu só aponto."], {}],
	# Votivo Arrependido (GDD §5.2): o eco que escreveu a carvão na Pedra do Juramento Quebrado; não luta. Marcador
	# SPAWN_npc_vow_penitent em build_bronze_forges.vow_penitent (dentro da roda de pedras, virado para o monólito).
	"vow_penitent": ["Votivo Arrependido", "villager", Color(0.5, 0.44, 0.36), ["Fui eu que escrevi na pedra. Jurei a ele na frente de três exércitos. Desjurei sozinho, aqui, com um toco de carvão.",
		"O voto ainda puxa. Sinto a chama me chamando de volta pro Trono toda noite. Eu fico ajoelhado até passar.",
		"Não me agradeça. Os que se derreteram na Forja eram meus irmãos de fileira. Soltar eles é o que falta."], {}],
}

## Lugares (places do JSON) do Ato V. Formato de PLACE_NPCS: nome, papel, cor, falas (+ modelo da pedra que fala).
const CONCORDIA_PLACE_NPCS := {
	"concordia_chronicler": ["Cronista Teófilo, de Lumeria", "quest", Color(0.62, 0.56, 0.74), ["Escrevo tudo: quem chegou, quem caiu, quem dividiu o pão com quem.", "Daqui a cem anos alguém vai querer saber como cinco povos aguentaram uma noite juntos."]],
	"concordia_healer": ["Curandeira Benta", "quest", Color(0.92, 0.88, 0.82), ["Elfo, orc, gente de Lumeria: sangue é tudo vermelho na atadura.", "Me traga poção. Aqui elas acabam antes do dia."]],
	"five_banners_stone": ["Pedra das Cinco Bandeiras", "board", Color(0.74, 0.7, 0.62), ["Uma pedra alta com cinco fitas amarradas, uma de cada cor.", "Gravado em cinco línguas a mesma frase: 'Juntos, ou não.'"], "prop_statue"],
}
const ASH_PLACE_NPCS := {
	"ash_gravedigger": ["Coveiro Anacleto", "quest", Color(0.6, 0.55, 0.5), ["Enterro estandarte. Gente eu já desisti: eles levantam.", "Cada bandeira que eu enterro é um juramento a menos chamando o Trono."]],
	"ash_trench_veteran": ["Veterano Gervásio, o Trincheiro", "quest", Color(0.56, 0.54, 0.48), ["Cavei estas trincheiras numa guerra que ninguém lembra. Agora elas servem de novo.", "Abaixe a cabeça na vala. Os Carrascos miram em quem fica de pé."]],
	"lost_bivouac_scout": ["Batedora Jussara", "quest", Color(0.62, 0.58, 0.5), ["Eu era da patrulha que acampou aqui. Sobrou eu e o Cosme.", "As outras três trincheiras ainda têm gente nossa. Ou o que sobrou."]],
	"thousand_tombs_stone": ["Santuário das Mil Tumbas", "board", Color(0.72, 0.7, 0.66), ["Mil lápides sem nome, uma ao lado da outra, todas viradas para o norte.", "Na base: 'Juraram e cumpriram. Deixem dormir.'"], "prop_statue"],
}
const FORGE_PLACE_NPCS := {
	"deserter_smelter": ["Fundidor Varão, o Desertor", "quest", Color(0.66, 0.5, 0.38), ["Eu fundia o bronze dos juramentos. Um dia li o que estava escrito no molde e fugi.", "Sei fazer peça que não queima a mão. Traga material e eu mostro."]],
	"forge_charcoaler": ["Carvoeiro Tibúrcio", "quest", Color(0.46, 0.42, 0.4), ["Carvão é o que alimenta a Forja-Mãe. Eu parei de vender. Eles vieram buscar.", "Meu forno fica quieto agora. Quieto e escondido."]],
	"forge_lookout": ["Olheira Kesha", "quest", Color(0.6, 0.54, 0.44), ["Do alto eu conto os Ungidos que saem da Forja-Mãe. A conta só cresce.", "O Portão do Trono fica a nordeste. Ninguém que passou voltou para contar."]],
	"broken_vow_stone": ["Pedra do Juramento Quebrado", "board", Color(0.7, 0.62, 0.5), ["Uma pedra rachada ao meio, com um juramento gravado dos dois lados da rachadura.", "Alguém escreveu por cima, a carvão: 'Eu desisti. Ainda dá tempo.'"], "prop_statue"],
}

## Sentinelas das portas dos hubs dos campos ([x, z, virado°]; viram `dawn_garrison`, força Balance.KHARZUN_GUARD_POWER).
const ACT5_HUB_GUARDS := {
	"field_ash": {"ash_g_spearman_0": [12.0, 3.0, 90.0], "ash_g_crossbow_1": [-12.0, -3.0, 270.0], "ash_g_spearman_2": [3.0, -12.0, 180.0], "ash_g_crossbow_3": [-3.0, 12.0, 0.0]},
	"field_forge": {"forge_g_spearman_0": [3.0, 12.0, 0.0], "forge_g_crossbow_1": [12.0, -3.0, 90.0], "forge_g_spearman_2": [-3.0, -12.0, 180.0], "forge_g_crossbow_3": [-12.0, 3.0, 270.0]},
}
## Concórdia: sentinelas da Linha de Estacas (`concordia_l_<papel>_<n>` do JSON; élficas no arco, lanceiros acodem o vão) e a guarda da
## chegada de Semeadura. Papel -> monstro lutador.
const CONCORDIA_LINE_FIGHTERS := {"archer": "guard_archer", "spearman": "guard_spearman"}
const CONCORDIA_LINE_NAMES := {"archer": ["Sentinela Élfica Nyriel", "Sentinela Élfica Tauren"], "spearman": ["Lanceiro Joaquim, da Linha", "Lanceira Tereza, da Linha"]}
## Modelo próprio por papel (guard_archer não tem GLB: as Caçadoras do Posto são bonecos do kit com arco). Sentinela élfica = arqueiro élfico.
const CONCORDIA_LINE_MODELS := {"archer": "mob_elf_archer"}
const CONCORDIA_ARRIVAL_GUARDS := {"concordia_arrival_guard_a": "Guarda Ulisses, da Estrada", "concordia_arrival_guard_b": "Guarda Ivone, da Estrada"}

## Investida de S0 (GDD §2.3/§5): Votivos descem do norte até o vão da Linha de Estacas. Uma rota só (`cerco_estacas` do JSON,
## `unless hx5_line`), no relógio do SiegeSystem em pressão 1 (SIEGE["city_concordia"]); números do ritmo em Balance.SIEGE_MAP.
const CONCORDIA_RAIDS := {
	"cerco_estacas": {"every": 120.0, "jitter": 20.0, "lifetime": 200.0,
		"waves": [{"mobs": {"votive_blade_g1": 4, "ember_hound_g1": 2}}, {"mobs": {"votive_bearer_g1": 1}, "every_nth": 2}],
		"say_start": "Tambores de bronze ao norte: uma fila de Votivos marcha pela cinza rumo à Linha de Estacas!",
		"say_arrived": "Os Votivos chegaram às estacas! Segurem o vão!",
		"say_repelled": "A fila quebrou na Linha. As estacas seguem de pé!",
		"say_retreat": "O que sobrou da fila volta para a cinza, ainda murmurando o juramento."},
}

## Ajustes dos spawners votivos (catálogo, sobre o que o JSON traz; GDD §3.3/§7.2/§11.2):
## - chaves do Tributo do JSON (`tribute_min`, `monster_ids`) passam para o MapDef (o load_zone não as conhece);
## - `unless` em lista vira "a|b" (qualquer uma; o WorldState lê lista como "todas"): guardas de altar somem com a Unção OU o S3/S4;
## - bandos votivos (count > 1) × Balance.VOTIVE_SPAWN_MULT (raio × √mult: mesma densidade); Cães de Brasa em matilha de 3;
## - altar renasce em TRIBUTE_ALTAR_RESPAWN_S e ondas do Tributo em TRIBUTE_SPAWN_RESPAWN_S (sem o × de respawn dos campos).
static func _votive_spawners(z: Dictionary, raw: Dictionary, as_built: bool = false, map_id: String = "") -> void:     # as_built = ala de raide (conta do mapa)
	var map_k := float(Balance.VOTIVE_MAP_SPAWN_MULT.get(map_id, 1.0))
	var src: Array = raw.get("spawners", [])
	var sps: Array = z["spawners"]
	for i in mini(src.size(), sps.size()):
		var s: Dictionary = src[i]
		var sp: Dictionary = sps[i]
		if s.has("tribute_min"):
			sp["tribute_min"] = float(s["tribute_min"])
			sp["respawn"] = Balance.TRIBUTE_SPAWN_RESPAWN_S
		if s.has("monster_ids"):
			sp["monster_ids"] = (s["monster_ids"] as Array).map(func(x): return str(x))
		if sp.get("unless") is Array:
			sp["unless"] = "|".join((sp["unless"] as Array).map(func(x): return str(x)))
		var mid: String = sp["monster_id"]
		var md: MonsterDef = GameData.monsters.get(mid)
		if md == null:
			continue
		if not md.tribute_altar.is_empty():
			sp["respawn"] = Balance.TRIBUTE_ALTAR_RESPAWN_S
		elif as_built:
			continue
		elif mid.begins_with("ember_hound"):
			sp["count"] = VOTIVE_HOUND_PACK
		elif md.faction == Balance.TRIBUTE_FACTION and int(sp["count"]) > 1:
			sp["count"] = maxi(2, int(round(int(sp["count"]) * Balance.VOTIVE_SPAWN_MULT)))
			sp["radius"] = float(sp["radius"]) * sqrt(Balance.VOTIVE_SPAWN_MULT)
		if map_k != 1.0 and not as_built and not s.has("tribute_min") and md.tribute_altar.is_empty() and not md.is_boss \
				and (md.faction == Balance.TRIBUTE_FACTION or mid.begins_with("ember_hound")):   # mapa com bando a mais (VOTIVE_MAP_SPAWN_MULT)
			sp["count"] = maxi(1, int(round(int(sp["count"]) * map_k)))    # mesmo raio: bando mais denso (raio maior invadia o lugar do Arauto)

## Volta para o hub sem portão (ids reaproveitados: `to_city_semeadura` é também o postigo de Lumeria, `to_city_concordia` a porta
## norte de Semeadura).
static func _act5_free_back(z: Dictionary) -> void:
	for pt in z["portals"]:
		if pt["target_map"] in ["city_semeadura", "city_concordia"]:
			pt.erase("gate")

static func _act5_guards(map_id: String) -> Array:
	var out: Array = []
	for d in dawn_garrison(ACT5_HUB_GUARDS.get(map_id, {}), map_id.trim_prefix("field_") + "_g_"):
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		out.append(d)
	return out

## NPCs de uma tabela do Ato V (posição do JSON) com `if`/`unless`/`wander` do próprio registro.
static func _act5_npcs(table: Dictionary, npc_pos: Dictionary, seed0: int) -> Array:
	var out := _act3_npcs(table, npc_pos, seed0)
	for d in out:
		var ex: Dictionary = (table[d["id"]] as Array)[4]
		for k in ["if", "unless", "wander"]:
			if ex.has(k):
				d[k] = ex[k]
	return out

## Sentinelas da Linha de Estacas e guardas da chegada (Concórdia): lutadores com nome, renascem como a guarnição.
static func _concordia_fighters(npc_pos: Dictionary) -> Array:
	var out: Array = []
	var count := {}
	var seed := 1960
	var ids: Array = npc_pos.keys()
	ids.sort()
	for nid in ids:
		var role := ""
		var nm := ""
		if str(nid).begins_with("concordia_l_"):
			for r in CONCORDIA_LINE_FIGHTERS:
				if str(nid).split("_").has(r):
					role = r
			if role == "":
				continue
			var k: int = count.get(role, 0)
			count[role] = k + 1
			var names: Array = CONCORDIA_LINE_NAMES[role]
			nm = names[k % names.size()]
		elif CONCORDIA_ARRIVAL_GUARDS.has(nid):
			role = "spearman"
			nm = CONCORDIA_ARRIVAL_GUARDS[nid]
		else:
			continue
		var fighter: String = CONCORDIA_LINE_FIGHTERS[role]
		var mdef: MonsterDef = GameData.monsters.get(fighter)
		if mdef == null:
			continue
		var p: Array = npc_pos[nid]
		var d := _npc(nid, nm, float(p[0]), float(p[1]), "guard", Color(0.85, 0.85, 0.9), DAWN_ROLE_LINES["crossbow" if role == "archer" else "spearman"], float(p[2]))
		d["fighter"] = fighter
		d["model"] = CONCORDIA_LINE_MODELS.get(role, mdef.model)
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		d["look_seed"] = seed
		seed += 13
		if role == "spearman" and str(nid).begins_with("concordia_l_"):
			d["responder"] = true                    # lanceiros da Linha acodem o vão (SiegeSystem)
		out.append(d)
	return out

## Acampamento da Concórdia (55-60): acampamento murado de raio 30 no centro (Mesa da Concórdia, cristal, serviços, tendas dos
## cinco povos em S1), Linha de Estacas ao norte (cerco de S0), Cemitério de Bandeiras (L), Poço da Aliança (S), chegada de
## Semeadura (SO), portão oeste (Campos de Cinza) e norte (Forjas, S1). Nunca tem Tributo, monstro, nem altar (AC5-09).
static func _concordia() -> MapDef:
	var z := load_zone("city_concordia")
	var raw := act3_zone_data("city_concordia")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("city_concordia", npc_pos) + _act5_npcs(CONCORDIA_NPCS, npc_pos, 1900)
	for d in dawn_garrison(npc_pos, "concordia_g_"):                # portas da paliçada
		d["power"] = Balance.KHARZUN_GUARD_POWER
		d["respawn"] = KHARZUN_RESPAWN
		npcs.append(d)
	npcs.append_array(_concordia_fighters(npc_pos))
	npcs.append_array(crystal_npc("city_concordia"))
	npcs.append_array(trainer_npc("city_concordia"))
	npcs.append_array(intendant_npc("city_concordia"))
	npcs.append_array(auction_npc("city_concordia"))
	npcs.append_array(lapidary_npc("city_concordia"))     # Lapidário (gems)
	npcs.append_array(rift_stone_npc("city_concordia"))       # Pedra das Fendas (fim de jogo do 60, RiftSystem)
	npcs.append_array(rift_vendor_npc("city_concordia"))      # Mestre das Fendas (E5, AncestralSystem)
	npcs.append_array(living_npcs(LIVING_NPCS["city_concordia"]))
	_act3_finish(z, "city_concordia", npcs, raw)
	_act5_free_back(z)
	z.merge({"id": "city_concordia", "name": "Acampamento da Concórdia", "is_town": false, "hub": true, "level_range": Vector2i(55, 60), "road_events": [],
		"siege": SIEGE["city_concordia"],
		"ground_color": Color(0.55, 0.54, 0.52), "ground_color_alt": Color(0.51, 0.5, 0.48), "ambient": Color(0.96, 0.92, 0.86), "sun_energy": 1.05,
		"bot_population": 8}, true)
	return _mk(z)

## Campos de Cinza (55-57): Posto dos Batedores no centro (cristal em S1), Trincheiras Velhas (O), Campo das Espadas (N), Altar Partido
## (NE, Hargo WP8), Torre caída (S), Coliseu enterrado (dg_arena WP6), colosso de bronze caído (marco). 5 altares (3 em S3), secam em S4.
static func _ash_fields() -> MapDef:
	var z := load_zone("field_ash")
	var raw := act3_zone_data("field_ash")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_ash", npc_pos) + _act5_npcs(ASH_NPCS, npc_pos, 2000)
	npcs.append_array(_act5_guards("field_ash"))
	npcs.append_array(crystal_npc("field_ash"))
	_act3_finish(z, "field_ash", npcs, raw)
	_act5_free_back(z)
	_votive_spawners(z, raw, false, "field_ash")
	_field_bosses(z, raw)
	z.merge({"id": "field_ash", "name": "Campos de Cinza", "is_town": false, "hub": true, "level_range": Vector2i(55, 57),
		"tribute": {"herald": true, "herald_at": [0.0, -66.0], "gain_unless": Q5_CHAMPION},
		"ground_color": Color(0.62, 0.61, 0.59), "ground_color_alt": Color(0.58, 0.57, 0.55), "ambient": Color(0.96, 0.92, 0.86), "sun_energy": 1.05,
		"bot_population": 6}, true)
	return _mk(z)

## Forjas de Bronze (57-59): Acampamento dos Clãs Livres no centro (cristal em S2), Forja-Mãe (N), Rio de Escória (3 pontes), Pátio dos
## Ungidos (O), Canil dos Rubros (SE, Matilheira WP8), Fundição (dg_foundry WP6), Portão do Trono (NE, throne_citadel WP6). 4 altares.
static func _bronze_forges() -> MapDef:
	var z := load_zone("field_forge")
	var raw := act3_zone_data("field_forge")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _place_npcs("field_forge", npc_pos) + _act5_npcs(FORGE_NPCS, npc_pos, 2100)
	npcs.append_array(_act5_guards("field_forge"))
	npcs.append_array(crystal_npc("field_forge"))
	_act3_finish(z, "field_forge", npcs, raw)
	_act5_free_back(z)
	_votive_spawners(z, raw, false, "field_forge")
	_field_bosses(z, raw)
	z.merge({"id": "field_forge", "name": "Forjas de Bronze", "is_town": false, "hub": true, "level_range": Vector2i(57, 59),
		"tribute": {"herald": true, "herald_at": [6.0, -53.0], "gain_unless": Q5_CHAMPION},
		"ground_color": Color(0.4, 0.39, 0.41), "ground_color_alt": Color(0.37, 0.36, 0.38), "ambient": Color(1.0, 0.9, 0.82), "sun_energy": 1.0,
		"bot_population": 5}, true)
	return _mk(z)

# ---------------------------------------------------------------------------
## Ato V WP6 (sim): masmorras, Cidadela e raide (regras aprovadas em design/gdd/ato5-masmorras-regras.md).
## Chefes de masmorra/raide/Cidadela são do WP8 (paralelo): o spawner do JSON (boss_hint) só fica se o monstro já existe no catálogo.
static func _act5_boss_ids(raw: Dictionary) -> Array:
	var hint: Variant = raw.get("boss_hint", [])
	var rows: Array = hint if hint is Array else [hint]
	return rows.map(func(b): return str((b as Dictionary).get("id", "")))

## Quantos chefes do mapa do WP6 já estão no catálogo (os checks de masmorra contam 0 chefe enquanto o WP8 não chega).
static func act5_bosses_ready(map_id: String) -> int:
	return _act5_boss_ids(act3_zone_data(map_id)).filter(func(b): return GameData.monsters.has(b)).size()

## Spawner com `unless` acrescido (texto "a|b": qualquer uma das duas).
static func _add_unless(sp: Dictionary, q: String) -> void:
	var old := str(sp.get("unless", ""))
	sp["unless"] = q if old == "" or old == q else "%s|%s" % [old, q]

static func _drop_missing_bosses(z: Dictionary, raw: Dictionary) -> void:
	var bosses := _act5_boss_ids(raw)
	z["spawners"] = (z["spawners"] as Array).filter(func(sp): return not (str(sp["monster_id"]) in bosses) or GameData.monsters.has(str(sp["monster_id"])))

## Masmorras e raide (ato5-masmorras-regras.md §1/§4): ajustes votivos de sempre; a Arena troca de grau com o estágio (Votivo `_g1`
## antes de hx5_arena, Ungido `_g2` depois: o catálogo duplica cada spawner, o build_graph não tem condição); sem Tributo.
static func _act5_dungeon(z: Dictionary, raw: Dictionary, id: String) -> void:
	_votive_spawners(z, raw, is_raid_wing(id))
	_drop_missing_bosses(z, raw)
	if id == "dg_arena":
		var extra: Array = []
		for sp in z["spawners"]:
			var mid: String = sp["monster_id"]
			if not mid.ends_with("_g1"):
				continue
			var g2 := mid.trim_suffix("_g1") + "_g2"
			if not GameData.monsters.has(g2):
				continue
			var twin: Dictionary = sp.duplicate(true)
			twin["monster_id"] = g2
			twin["if"] = Q5_ARENA
			_add_unless(sp, Q5_ARENA)
			extra.append(twin)
		z["spawners"] = (z["spawners"] as Array) + extra
	z.erase("tribute")

## Posto da Aliança na entrada da Cidadela (hub, raio 12; cristal em S4). Nomes provisórios (GDD §5: placeholders).
const CITADEL_NPCS := {
	"citadel_post_captain": ["Capitã Leonora, da Aliança", "quest", Color(0.62, 0.58, 0.52), ["O Posto é o último pedaço de chão nosso antes do Trono. Daqui para cima, tudo jura.",
		"A Galeria guarda os mortos de todas as guerras. Não pare para olhar: eles olham de volta."], {}],
	"citadel_post_quartermaster": ["Intendente Rufino", "merchant", Color(0.8, 0.68, 0.5), ["Poção, corda e pedra de amolar. Lá em cima não tem mercador.",
		"Bronze Jurado e Brasa eu compro. A Concórdia derrete tudo depois."], {"shop": "merchant"}],
	"citadel_post_medic": ["Curandeira Ilda", "merchant", Color(0.92, 0.9, 0.86), ["Queimadura de brasa votiva não fecha sozinha. Poção cedo.",
		"Quem volta da Arena do Campeão volta calado. Eu só enfaixo."], {"shop": "healer"}],
}
## Ecos Votivos (GDD §3.2): os 6 nichos da Galeria sorteiam qualquer um (ato5-masmorras-regras.md §3).
const ACT5_ECHO_IDS := ["votive_echo_death_knight", "votive_echo_elf_king", "votive_echo_ghar", "votive_echo_kragmar", "votive_echo_prima_donna", "votive_echo_thresher"]

## Cidadela do Trono (59-60; build_throne_citadel.py): Posto da Aliança na garganta sul (cristal em S4), Rampa de Terraços (visual),
## Pátio das Lâminas, Galeria dos Campeões (6 nichos de eco, O), Câmara de Armas (L), Arena do Campeão (N, WP8), Porta do Trono
## (throne_heart, S4) e o Trono Rubro ao fundo (marco). Tudo Ungido (o mapa abre em S3). Em S4 os 3 altares, os guardas deles e as
## ondas do Tributo param de nascer (`unless hx5_champion`, ato5-masmorras-regras.md §2); a Galeria continua.
static func _throne_citadel() -> MapDef:
	var z := load_zone("throne_citadel")
	var raw := act3_zone_data("throne_citadel")
	var npc_pos: Dictionary = z["npc_pos"]
	var npcs := _act5_npcs(CITADEL_NPCS, npc_pos, 2200)
	npcs.append_array(crystal_npc("throne_citadel"))
	_act3_finish(z, "throne_citadel", npcs, raw)
	for pt in z["portals"]:                    # volta para as Forjas sem portão
		if pt["target_map"] == "field_forge":
			pt.erase("gate")
	_votive_spawners(z, raw)
	_drop_missing_bosses(z, raw)
	var altars: Array = (raw.get("altar_hints", []) as Array).map(func(a): return Vector2(float(a["pos"][0]), float(a["pos"][1])))
	var niches: Array = (raw.get("echo_hints", []) as Array).map(func(a): return Vector2(float(a["pos"][0]), float(a["pos"][1])))
	for sp in z["spawners"]:
		var at := Vector2(sp["pos"].x, sp["pos"].z)
		var at_altar: bool = altars.any(func(q): return at.distance_to(q) < 0.5)
		if at_altar or sp.has("tribute_min"):
			_add_unless(sp, Q5_CHAMPION)
		elif str(sp["monster_id"]) in ACT5_ECHO_IDS and niches.any(func(q): return at.distance_to(q) < 0.5):
			var own: int = ACT5_ECHO_IDS.find(str(sp["monster_id"]))      # a lista começa pelo eco do nicho (monster_id = o 1º)
			sp["monster_ids"] = ACT5_ECHO_IDS.slice(own) + ACT5_ECHO_IDS.slice(0, own)
	z.merge({"id": "throne_citadel", "name": "Cidadela do Trono", "is_town": false, "hub": true, "level_range": Vector2i(59, 60), "mounts_ok": true,
		"tribute": {"herald": true, "herald_at": [0.0, 17.5], "gain_unless": Q5_CHAMPION},
		"ground_color": Color(0.5, 0.49, 0.48), "ground_color_alt": Color(0.46, 0.45, 0.44), "ambient": Color(0.98, 0.9, 0.82), "sun_energy": 1.0,
		"bot_population": 3}, true)
	return _mk(z)

## Concórdia (GDD §10.3; rotas do living_hint de data/zones/city_concordia.json): estacas para a Linha até S1, água do Poço,
## a carroça de Semeadura, a vigia da paliçada, sentinelas élficas na Linha; ferreiro dos clãs, cozinheira, escriba e curandeira
## chegam com as tendas (S1); criança na praça no fim (S4).
const CONCORDIA_LIVING := {
	"stake_carrier_a": ["Carregador Damasceno", Color(0.56, 0.44, 0.32), ["Estaca pra Linha. Cada uma leva um nome riscado de quem já caiu.", "A cinza não segura estaca. A gente finca fundo."],
		["Estaca passando!", "Abre caminho!", "Mais uma pra Linha."], [-9.54, -12.21], [[-9.54, -12.21, 4.0], [0.0, -28.0], [2.0, -39.0], [1.0, -45.5], [-12.58, -50.46, 5.0], [1.0, -45.5], [2.0, -39.0], [0.0, -28.0]], {"carry": "carry_log", "unless": Q5_LINE, "alarm": [3.0, 5.2]}],
	"stake_carrier_b": ["Carregadora Zuleica", Color(0.6, 0.48, 0.36), ["Lá em Kharzun eu carregava pedra. Aqui é madeira; pesa igual.", "Não olho pro norte. Olho pra estaca."],
		["Pro norte!", "Pesada, essa.", "Segura a ponta!"], [-14.37, -5.81], [[-14.37, -5.81, 4.0], [0.0, -28.0], [2.0, -39.0], [1.0, -45.5], [14.33, -49.99, 5.0], [1.0, -45.5], [2.0, -39.0], [0.0, -28.0]], {"carry": "carry_log", "unless": Q5_LINE, "alarm": [3.0, 5.2]}],
	"kharzun_smith": ["Ferreiro Gorr, dos Clãs", Color(0.74, 0.5, 0.3), ["Malho do meu clã, ferro da Aurora. Nunca pensei ver isso.", "Caixa de rebite pra Linha. Depois, mais uma."],
		["Rebite!", "Abre aí.", "Ferro pro norte."], [-12.85, 8.67], [[-12.85, 8.67, 6.0], [-8.5, 9.0], [-5.0, 0.0], [7.14, -9.14, 8.0], [-5.0, 0.0], [-8.5, 9.0]], {"carry": "carry_crate", "if": Q5_LINE, "alarm": [3.0, 5.2]}],
	"semeadura_cook": ["Cozinheira Joana, de Semeadura", Color(0.88, 0.74, 0.42), ["Trigo verde de Semeadura vira pão na Concórdia. É o que a gente sabe dar.", "Elfo come pouco, orc come muito. Eu cozinho pros dois."],
		["Pão quente!", "Mais farinha!", "Quem tem fome?"], [-6.79, 13.93], [[-6.79, 13.93, 5.0], [-3.68, 14.75, 8.0]], {"carry": "carry_sack", "if": Q5_LINE, "alarm": [3.0, 5.2]}],
	"elf_sentinel_walk": ["Sentinela Élfica Ilyra", Color(0.36, 0.62, 0.42), ["Ronda da Linha, lado oeste. Nenhum Votivo passa sem ganhar uma flecha.", "Os humanos dormem pouco. Nós, menos ainda."],
		["Oeste limpo.", "Olho na cinza.", "Nada se mexe."], [-34.13, -37.9], [[-34.13, -37.9], [-19.1, -47.29], [-8.86, -50.23], [-19.1, -47.29]], {"flow": true, "fighter": "guard_archer", "power": Balance.KHARZUN_GUARD_POWER, "model": "mob_elf_archer"}],
	"elf_sentinel_walk_b": ["Sentinela Élfico Caelan", Color(0.34, 0.58, 0.4), ["Lado leste da Linha. Daqui eu vejo o brilho da Forja-Mãe.", "Já atirei em humano daqui. Hoje atiro por eles."],
		["Leste limpo.", "Fumaça no norte.", "Firmes."], [34.13, -37.9], [[34.13, -37.9], [19.1, -47.29], [8.86, -50.23], [19.1, -47.29]], {"flow": true, "fighter": "guard_archer", "power": Balance.KHARZUN_GUARD_POWER, "model": "mob_elf_archer"}],
	"lumeria_scribe": ["Escriba Aurélia, de Lumeria", Color(0.62, 0.5, 0.8), ["Levo os nomes da Tenda do Cronista para a Mesa. Toda noite a lista muda.", "Em Lumeria eu copiava convites. Aqui eu copio o que importa."],
		["Com licença!", "Mais nomes.", "A lista cresce."], [54.2, -31.4], [[54.2, -31.4, 8.0], [43.0, -18.0], [45.0, 3.0], [28.0, 0.0], [9.54, 12.21, 8.0], [28.0, 0.0], [45.0, 3.0], [43.0, -18.0]], {"if": Q5_LINE, "alarm": [3.0, 5.2]}],
	"aurora_healer_walk": ["Irmã Constância, da Aurora", Color(0.92, 0.9, 0.84), ["Ataduras dos Feridos para a tenda da Aurora, e de volta.", "A Luz cura. A atadura ajuda a Luz."],
		["Ataduras!", "Abram caminho.", "Força, irmãos."], [-62.13, 26.43], [[-62.13, 26.43, 6.0], [-48.5, 20.0], [-44.0, 4.0], [-28.0, 0.0], [-9.54, -12.21, 6.0], [-28.0, 0.0], [-44.0, 4.0], [-48.5, 20.0]], {"carry": "carry_crate", "if": Q5_LINE, "alarm": [3.0, 5.2]}],
	"water_carrier": ["Aguadeiro Matias", Color(0.5, 0.58, 0.68), ["Água do Poço da Aliança. Cinco povos, um poço só.", "O poço é a única coisa aqui que ninguém discute."],
		["Água!", "Balde cheio.", "Do poço pra praça."], [3.0, 62.5], [[3.0, 62.5, 5.0], [0.5, 56.0], [-1.0, 49.0], [1.5, 40.0], [0.0, 28.0], [0.61, 17.49, 5.0], [0.0, 28.0], [1.5, 40.0], [-1.0, 49.0], [0.5, 56.0]], {"carry": "carry_sack", "alarm": [3.0, 5.2]}],
	"supply_cart": ["Carroceiro Silvério", Color(0.5, 0.46, 0.4), ["Venho de Semeadura com o que o Forte manda. Volto vazio, que ninguém quer sair daqui.", "A estrada do sul ainda é nossa."],
		["Ê, boi!", "Carga de Semeadura!", "Abre o portão!"], [-48.4, 69.2], [[-48.4, 69.2], [-47.0, 57.0], [-43.5, 45.0], [-39.0, 35.0], [-48.5, 20.0], [-44.0, 4.0], [-38.0, 1.5], [-26.0, 0.0, 8.0], [-38.0, 1.5], [-44.0, 4.0], [-48.5, 20.0], [-39.0, 35.0], [-43.5, 45.0], [-47.0, 57.0]], {"carry": "cart_draft", "alarm": [3.0, 5.2], "flow": true}],
	"camp_watch": ["Vigia Leôncio", Color(0.58, 0.6, 0.66), ["Ando a paliçada inteira e volto. Se a cinza se mexer, eu grito.", "De noite a cinza estala. Parece passo."],
		["Tudo quieto...", "Olho no norte!", "Paliçada firme."], [15.65, 2.2], [[15.65, 2.2], [11.17, 11.17], [5.4, 14.85], [-5.92, 14.65], [-11.74, 10.57], [-15.33, 3.82], [-15.56, -2.74], [-12.0, -8.0], [-11.0, -12.0], [-5.92, -14.65], [5.92, -14.65], [14.65, -5.92]], {"alarm": [3.0, 5.2], "flow": true}],
	"plaza_child_a": ["Menino Pedro", Color(0.86, 0.72, 0.5), ["A guerra acabou! O vigia disse que agora eu posso correr na praça!", "Quando crescer vou ser emissário dos cinco povos!"],
		["Pega-pega!", "Não me pega!", "Hihi!"], [-3.98, 2.3], [[-3.98, 2.3], [3.1, 5.37], [4.51, -1.64], [0.5, -4.6], [-5.37, -3.1]], {"if": Q5_EPILOGUE, "flow": true}],
}

# ---------------------------------------------------------------------------
# Arenas PvP (design/gdd/arenas-pvp.md §3.2). Mapa PROVISÓRIO plano com pilares até o JSON do Blender chegar
# (data/zones/<id>.json, tools/blender/zones/build_pvp.py): o JSON vale quando tem o bloco "arena" = {spawns: {a, b}, rune,
# fire: {center, radius}, gates: {a|b: {choke, grate}}, catalog_hint: {ground, ambient, sun, music}} e as chaves de zona.
# Portões sem colisor: o preparo segura cada um a até 4 m da largada (ArenaPvpSystem._hold).
const PVP_ARENAS := ["pvp_pit", "pvp_bridge", "pvp_garden"]
const PVP_ARENA_INFO := {
	"pvp_pit": {"name": "Fosso de Aldara", "shape": "round", "r": 20.0, "ground": Color(0.58, 0.5, 0.4), "start": 12.0,
		"pillars": [[7.0, 45.0], [7.0, 135.0], [7.0, 225.0], [7.0, 315.0]]},
	"pvp_bridge": {"name": "Ponte de Kharzun", "shape": "long", "w": 50.0, "h": 14.0, "ground": Color(0.5, 0.45, 0.42), "start": 18.0,
		"pillars": [[0.0, 0.0], [-9.0, 3.5], [9.0, -3.5]]},
	"pvp_garden": {"name": "Jardim de Lumeria", "shape": "round", "r": 21.0, "ground": Color(0.5, 0.62, 0.45), "start": 13.0,
		"hedges": [[0.0, 6.0, 6.0, 0.0], [0.0, -6.0, 6.0, 0.0], [6.5, 0.0, 4.0, 90.0], [-6.5, 0.0, 4.0, 90.0]]}}
const PVP_ZONE_KEYS := ["size", "spawn", "obstacles", "arena"]

static var _pvp_cache: Dictionary = {}       # id -> JSON da arena ({} = sem): lido uma vez (a IA pede o centro a cada pensamento)

static func _pvp_raw(id: String) -> Dictionary:
	if _pvp_cache.has(id):
		return _pvp_cache[id]
	var out: Dictionary = {}
	if FileAccess.file_exists(ZONE_PATH % id):
		var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(ZONE_PATH % id))
		if v is Dictionary and PVP_ZONE_KEYS.all(func(k): return (v as Dictionary).has(k)):
			out = v
	_pvp_cache[id] = out
	return out

static func _pvp_arena(id: String) -> MapDef:
	var info: Dictionary = PVP_ARENA_INFO[id]
	var g: Color = info["ground"]
	var d := {"id": id, "name": str(info["name"]), "is_town": false, "instance": true, "level_range": Vector2i(60, 60),
		"size": Vector2(60, 60), "ground_color": g, "ground_color_alt": g.darkened(0.08), "ambient": Color(0.95, 0.92, 0.85),
		"sun_energy": 1.15, "spawn_point": Vector3.ZERO, "bot_population": 0}
	var raw := _pvp_raw(id)
	if not raw.is_empty():
		var hint: Dictionary = raw["arena"].get("catalog_hint", {})
		if hint.get("ground") is Array:
			var gc := Color(float(hint["ground"][0]), float(hint["ground"][1]), float(hint["ground"][2]))
			d["ground_color"] = gc
			d["ground_color_alt"] = gc.darkened(0.08)
		if hint.get("ambient") is Array:
			d["ambient"] = Color(float(hint["ambient"][0]), float(hint["ambient"][1]), float(hint["ambient"][2]))
		d["sun_energy"] = float(hint.get("sun", 1.0))
		var z := load_zone(id)
		z.erase("npc_pos")
		for k in ["portals", "spawners", "raids", "bot_hangouts"]:
			z[k] = []
		z["raid"] = {}
		d.merge(z, true)
		d["spawn_point"] = Vector3.ZERO
		return _mk(d)
	var obs: Array = []
	if str(info["shape"]) == "round":
		var r: float = info["r"]
		var n := 28
		for i in n:
			var a := TAU * (i + 0.5) / n
			obs.append(_ob("wall", cos(a) * r, sin(a) * r, TAU * r / n + 0.3, 2.4, 0.8, C_STONE, -rad_to_deg(a) + 90.0))
	else:
		var w: float = info["w"]
		var h: float = info["h"]
		obs.append(_ob("wall", 0.0, -h * 0.5, w, 2.4, 0.8, C_STONE))
		obs.append(_ob("wall", 0.0, h * 0.5, w, 2.4, 0.8, C_STONE))
		obs.append(_ob("wall", -w * 0.5, 0.0, 0.8, 2.4, h, C_STONE))
		obs.append(_ob("wall", w * 0.5, 0.0, 0.8, 2.4, h, C_STONE))
	for pl in info.get("pillars", []):
		var px: float = float(pl[0]) * cos(deg_to_rad(float(pl[1]))) if str(info["shape"]) == "round" else float(pl[0])
		var pz: float = float(pl[0]) * sin(deg_to_rad(float(pl[1]))) if str(info["shape"]) == "round" else float(pl[1])
		obs.append(_ob("pillar", px, pz, 1.6, 3.0, 1.6, C_RUIN))
	for hd in info.get("hedges", []):
		obs.append(_ob("hedge", float(hd[0]), float(hd[1]), float(hd[2]), 1.1, 1.0, Color(0.3, 0.45, 0.28), float(hd[3])))
	d["obstacles"] = obs
	return _mk(d)

## Raio do círculo no começo da luta.
static func pvp_radius(id: String) -> float:
	var raw := _pvp_raw(id)
	if not raw.is_empty():
		return float((raw["arena"].get("fire", {}) as Dictionary).get("radius", Balance.ARENA_PVP_RADIUS))
	var info: Dictionary = PVP_ARENA_INFO.get(id, {})
	return float(info.get("r", float(info.get("w", 36.0)) * 0.5)) - 1.0 if not info.is_empty() else Balance.ARENA_PVP_RADIUS

static func pvp_center(id: String) -> Vector3:
	var raw := _pvp_raw(id)
	if not raw.is_empty() and raw["arena"].get("rune") is Array:
		return Vector3(float(raw["arena"]["rune"][0]), 0.0, float(raw["arena"]["rune"][1]))
	return Vector3.ZERO

## Pontos de largada do lado "A" (oeste) ou "B" (leste), 5 por lado.
static func pvp_spawns(id: String, side: String) -> Array:
	var raw := _pvp_raw(id)
	var key := "a" if side == "A" else "b"
	var sp: Dictionary = raw["arena"].get("spawns", {}) if not raw.is_empty() else {}
	if sp.get(key) is Array and not (sp[key] as Array).is_empty():
		return (sp[key] as Array).map(func(p): return Vector3(float(p[0]), 0.0, float(p[1])))
	var info: Dictionary = PVP_ARENA_INFO.get(id, {"start": 12.0})
	var x: float = float(info["start"]) * (-1.0 if side == "A" else 1.0)
	var out: Array = []
	for i in 5:
		out.append(Vector3(x, 0.0, (float(i) - 2.0) * 1.6))
	return out

# ----------------------------------------------------------------------------
# MASMORRAS TEMÁTICAS (GDD design/gdd/masmorras-tematicas.md §1/§11; pacote P0). Instância do grupo do jogador (ThemeDungeonSystem).
# Mapa: data/zones/<id>.json (bloco "dungeon" + "theme_dg" do build_theme_dg.py) ou o PROVISÓRIO plano daqui (_tdg_provisional).
# ----------------------------------------------------------------------------
## Vagas de chefe, na ordem do diário. Chefe = tdg_<curto>_<vaga> (conselho: ThemeDungeonsCatalog.BOSSES).
const THEME_DG_SLOTS := ["west", "east", "north", "hall", "final", "secret"]
const THEME_DG_WINGS := ["west", "east", "north"]
## Placa da saída da masmorra temática (fica perto da chegada: com o nome do mapa de fora lia como o nome da zona)
const THEME_DG_EXIT_LABEL := "Sair da masmorra"
const THEME_DG_SLOT_NAMES := {"west": "Ala Oeste", "east": "Ala Leste", "north": "Ala Norte", "hall": "Salão", "final": "Chefe Final", "secret": "Secreto",
	"hub": "Entrada", "ante": "Antessala"}
## id -> short, name, act, levels (faixa §1), entrance (mapa do portal), ground/ambient/sun (provisório); `portal` [x, z] opcional
## (ponto do agente de mapas no mapa de entrada; sem ele, ponto provisório calculado em _tdg_portal_pos).
const THEME_DUNGEONS := {
	"dg_frost_abbey": {"short": "frost", "name": "Mosteiro do Pico Gelado", "act": 1, "levels": Vector2i(22, 25), "entrance": "field_ruins",
		"ground": Color(0.66, 0.72, 0.78), "ambient": Color(0.82, 0.9, 1.0), "sun": 1.0},
	"dg_ghost_ship": {"short": "ship", "name": "A Viúva de Breu", "act": 2, "levels": Vector2i(37, 40), "entrance": "city_port",
		"ground": Color(0.36, 0.31, 0.27), "ambient": Color(0.7, 0.8, 0.85), "sun": 0.8},
	"dg_veiled_library": {"short": "library", "name": "Biblioteca Velada de Lumeria", "act": 3, "levels": Vector2i(46, 48), "entrance": "city_lumeria",
		"ground": Color(0.5, 0.42, 0.5), "ambient": Color(0.92, 0.85, 1.0), "sun": 0.9},
	"dg_drowned_temple": {"short": "temple", "name": "Santuário Afogado", "act": 4, "levels": Vector2i(52, 53), "entrance": "field_spore",
		"ground": Color(0.36, 0.48, 0.46), "ambient": Color(0.75, 0.95, 0.9), "sun": 0.8},
	"dg_dwarf_deep": {"short": "deep", "name": "Profundas de Durgrim", "act": 5, "levels": Vector2i(57, 58), "entrance": "field_forge",
		"ground": Color(0.4, 0.36, 0.33), "ambient": Color(1.0, 0.85, 0.7), "sun": 0.85},
}
## Mapa PROVISÓRIO (sem JSON): 260 × 260, entrada ao sul. Hub ao sul; alas Oeste/Leste em salas nas laterais e Norte no meio;
## muro do Selo em z = 0 (vão em x = 0); Salão ao norte dele, Antessala atrás do muro z = -65, arena final em z -125..-85;
## sala secreta no canto sudeste. Pontos [x, z]; bandos = vagas por zona (o k-ésimo bando de PACKS da zona vai na vaga k).
const TDG_LAYOUT := {
	"entry": [0, 116], "exit": [0, 125],
	"bosses": {"west": [-100, 40], "east": [100, 40], "north": [0, 28], "hall": [0, -40], "final": [0, -108], "secret": [114, 110]},
	"secret_object": [32, 44],
	"packs": {"hub": [[-18, 96], [18, 96]], "west": [[-45, 86], [-52, 58], [-85, 70], [-112, 66], [-80, 34]],
		"east": [[45, 86], [52, 58], [85, 70], [112, 66], [80, 34]], "north": [[-52, 30], [52, 30], [-24, 42], [22, 20]],
		"hall": [[-30, -18], [30, -18], [-32, -52]], "ante": [[25, -75]]},
}

static func is_theme_dg(map_id: String) -> bool:
	return THEME_DUNGEONS.has(map_id)

## Ids de MonsterDef de uma vaga (conselho = vários). Ex.: theme_slot_ids("dg_frost_abbey", "final") = ["tdg_frost_final"].
static var _tdg_hint_ids := {}           # "<id>|<vaga>" -> ids do boss_hint do JSON (conselho = _a/_b/_c), lido no _tdg_from_json

static func theme_slot_ids(id: String, slot: String) -> Array:
	var b: Dictionary = ThemeDungeonsCatalog.BOSSES.get(id, {})
	if b.has(slot) and not (b[slot] as Array).is_empty():
		return (b[slot] as Array).map(func(x): return str(x))
	if _tdg_hint_ids.has(id + "|" + slot):
		return (_tdg_hint_ids[id + "|" + slot] as Array).duplicate()
	return ["tdg_%s_%s" % [str(THEME_DUNGEONS[id]["short"]), slot]]

static func _tdg_xz(v: Variant) -> Variant:
	if v is Array and (v as Array).size() >= 2:
		return Vector3(float(v[0]), 0.0, float(v[1]))
	if v is Dictionary:
		for k in ["at", "boss", "pos"]:
			if (v as Dictionary).has(k):
				return _tdg_xz(v[k])
	return null

## MapDef da masmorra temática (instância; ThemeDungeonSystem cria/apaga o mapa na sim).
static func _theme_dg(id: String) -> MapDef:
	var t: Dictionary = THEME_DUNGEONS[id]
	var md: MapDef
	var lay := {"tdg": id, "slots": {}, "secret_object": null, "anchors": []}
	# JSON (~400 KB) lido UMA vez por mapa e solto no fim desta função (antes: 3 leituras por mapa no load_all)
	var full := act3_zone_data(id) if FileAccess.file_exists(ZONE_PATH % id) else {}
	if not full.is_empty():
		md = _tdg_from_json(id, lay, full)
	else:
		md = _tdg_provisional(id, lay)
	md.id = id
	md.name = str(t["name"])
	md.is_town = false
	md.instance = true
	md.parent_map = ""
	md.level_range = t["levels"]
	md.bot_hangouts = []
	md.bot_population = 0
	md.npcs = _tdg_keepers(id, md.spawn_point, full)
	var hint: Dictionary = lay.get("hint", {})          # theme_dg.catalog_hint do JSON vence (igual ao loading_art.ZONES)
	lay.erase("hint")
	md.ground_color = _tdg_color(hint.get("ground"), t["ground"])
	md.ground_color_alt = md.ground_color.darkened(0.08)
	md.ambient = _tdg_color(hint.get("ambient"), t["ambient"])
	md.sun_energy = float(hint.get("sun", t["sun"]))
	# âncoras do gradiente de nível (§4): entrada (0) e cada vaga de chefe (Balance.THEME_DG_PROGRESS)
	var anchors: Array = [[md.spawn_point, 0.0]]
	for s in lay["slots"]:
		anchors.append([lay["slots"][s], float(Balance.THEME_DG_PROGRESS.get(s, 0.5))])
	lay["anchors"] = anchors
	md.rift_layout = {"theme_dg": lay}
	return md

## Guardião(ões) da masmorra (ThemeDungeonsCatalog.NPCS) no ponto do eco do JSON (theme_dg.echo_npc = [x, z, frente]);
## sem JSON, ao lado da chegada. Dá/recebe as missões 2-3 (§3.6).
static func _tdg_keepers(id: String, arrive: Vector3, full: Dictionary) -> Array:
	var at: Array = [arrive.x + 4.0, arrive.z + 3.0, 180.0]
	if not full.is_empty():
		var tv: Variant = full.get("theme_dg", {})
		if tv is Dictionary and (tv as Dictionary).get("echo_npc") is Array and ((tv as Dictionary)["echo_npc"] as Array).size() >= 2:
			at = tv["echo_npc"]
	var out: Array = []
	var tab: Dictionary = ThemeDungeonsCatalog.NPCS.get(id, {})
	for nid in tab:
		var n: Array = tab[nid]
		out.append(_npc(nid, n[0], float(at[0]), float(at[1]), n[1], n[2], n[3], float(at[2]) if at.size() > 2 else 180.0))
	return out

static func _tdg_color(v: Variant, fallback: Color) -> Color:
	return Color(float(v[0]), float(v[1]), float(v[2])) if v is Array and (v as Array).size() >= 3 else fallback

static func _tdg_provisional(id: String, lay: Dictionary) -> MapDef:
	var L := TDG_LAYOUT
	var h := Balance.THEME_DG_SIZE * 0.5
	var obs: Array = []
	# muro do Selo (z = 0) e muro da Antessala (z = -65), de borda a borda
	obs.append_array(_tdg_line(true, 0.0, -h, h, [[0.0, 8.0, "tdg_seal"]]))
	obs.append_array(_tdg_line(true, -65.0, -h, h, [[0.0, 8.0, ""]]))
	# salas: [x0, z0, x1, z1] + portas [lado n|s|w|e, ponto, largura, tag ("" = aberta)]
	obs.append_array(_tdg_room(-125, 20, -65, 80, [["e", 70.0, 8.0, ""], ["e", 32.0, 6.0, "tdg_short:west"]]))
	obs.append_array(_tdg_room(65, 20, 125, 80, [["w", 70.0, 8.0, ""], ["w", 32.0, 6.0, "tdg_short:east"]]))
	obs.append_array(_tdg_room(-40, 12, 40, 50, [["s", 0.0, 8.0, ""], ["n", 25.0, 6.0, "tdg_short:north"]]))
	obs.append_array(_tdg_room(-40, -125, 40, -85, [["s", 0.0, 8.0, ""]]))
	obs.append_array(_tdg_room(100, 95, 125, 125, [["w", 110.0, 5.0, "tdg_secret"]]))
	var sps: Array = []
	var packs: Array = []
	var by_zone := {}
	for pk in ThemeDungeonsCatalog.PACKS.get(id, []):
		var z := str(pk.get("zone", "hub"))
		var k := int(by_zone.get(z, 0))
		by_zone[z] = k + 1
		var slots: Array = L["packs"].get(z, L["packs"]["hub"])
		var q: Array = slots[k % slots.size()]
		var at := Vector3(float(q[0]), 0, float(q[1])) + (Vector3(4.0 * float(k / slots.size()), 0, 0))
		var idx: Array = []
		for mob in pk.get("mobs", []):
			idx.append(sps.size())
			sps.append(_sp(str(mob[0]), at.x, at.z, 5.0, int(mob[1]), 9999.0))
		packs.append({"spawners": idx, "zone": z})
	var bosses: Array = []
	var order := 1
	for s in THEME_DG_SLOTS:
		var p: Array = L["bosses"][s]
		var at := Vector3(float(p[0]), 0, float(p[1]))
		lay["slots"][s] = at
		var ids := theme_slot_ids(id, s)
		for i in ids.size():
			var off := Vector3(4.0 * cos(TAU * i / ids.size()), 0, 4.0 * sin(TAU * i / ids.size())) if ids.size() > 1 else Vector3.ZERO
			sps.append(_sp(str(ids[i]), at.x + off.x, at.z + off.z, 1.5, 1, 9999.0))
			bosses.append({"id": str(ids[i]), "order": order, "encounter": order, "fork": false, "slot": s})     # conselho: mesma vaga = mesmo encontro (BotDungeon)
		order += 1
	lay["secret_object"] = Vector3(float(L["secret_object"][0]), 0, float(L["secret_object"][1]))
	var en: Array = L["entry"]
	var ex: Array = L["exit"]
	var md := _mk({"id": id, "name": id, "size": Vector2(Balance.THEME_DG_SIZE, Balance.THEME_DG_SIZE), "spawn_point": Vector3(float(en[0]), 0, float(en[1])),
		"obstacles": obs, "spawners": sps, "portals": []})
	md.dungeon = {"bosses": bosses, "packs": packs, "halls": [], "route": [], "shortcuts": [], "provisional": true}
	lay["exit"] = Vector3(float(ex[0]), 0, float(ex[1]))
	return md

## Muro reto com vãos. `along_x` = o muro corre em x na linha z = `at` (senão corre em z na linha x = `at`), de `a` a `b`.
## Vão = [centro, largura, tag]: tag "" = aberto; com tag = porta de estágio (colisor `rift_gate`, InstanceSystem.gate_closed).
static func _tdg_line(along_x: bool, at: float, a: float, b: float, gaps: Array) -> Array:
	var out: Array = []
	var cur := a
	var gs := gaps.duplicate()
	gs.sort_custom(func(p, q): return float(p[0]) < float(q[0]))
	for g in gs:
		var g0 := float(g[0]) - float(g[1]) * 0.5
		var g1 := float(g[0]) + float(g[1]) * 0.5
		if g0 > cur:
			out.append(_tdg_wall(along_x, at, cur, g0, ""))
		if str(g[2]) != "":
			out.append(_tdg_wall(along_x, at, g0, g1, str(g[2])))
		cur = g1
	if b > cur:
		out.append(_tdg_wall(along_x, at, cur, b, ""))
	return out

static func _tdg_wall(along_x: bool, at: float, a: float, b: float, tag: String) -> Dictionary:
	var mid := (a + b) * 0.5
	var ln := b - a + (0.0 if tag == "" else 0.6)
	var o := _ob("wall", mid if along_x else at, at if along_x else mid, ln if along_x else 2.0, 3.0 if tag == "" else 2.6, 2.0 if along_x else ln, C_STONE)
	if tag != "":
		o["hidden"] = true
		o["rift_gate"] = tag
	return o

static func _tdg_room(x0: float, z0: float, x1: float, z1: float, doors: Array) -> Array:
	var out: Array = []
	for side in ["n", "s", "w", "e"]:
		var gaps: Array = []
		for d in doors:
			if str(d[0]) == side:
				gaps.append([float(d[1]), float(d[2]), str(d[3])])
		match side:
			"n": out.append_array(_tdg_line(true, z0, x0 - 1.0, x1 + 1.0, gaps))
			"s": out.append_array(_tdg_line(true, z1, x0 - 1.0, x1 + 1.0, gaps))
			"w": out.append_array(_tdg_line(false, x0, z0, z1, gaps))
			"e": out.append_array(_tdg_line(false, x1, z0, z1, gaps))
	return out

## Mapa do Blender (§11): `dungeon` (formato do build_dg60) + `theme_dg` {wings: {west|east|north: {hall, boss}}, seal: {at, gate},
## hall, final, secret: {room, object [x,z], door}, event, shortcuts: [{from_boss, gate}], exit}. Porta = [x, z, rot°, largura].
## Ponto de chefe = `boss` [x, z] da vaga ou o spawner do id da vaga; vaga sem spawner e com ponto ganha um.
static func _tdg_from_json(id: String, lay: Dictionary, full: Dictionary) -> MapDef:
	var z := zone_from(id, full.duplicate())      # cópia rasa: zone_from troca z["spawners"], e abaixo `full` precisa do original
	z.erase("npc_pos")
	var db: Variant = full.get("dungeon", {})
	var dg: Dictionary = (db as Dictionary).duplicate(true) if db is Dictionary else {}
	var tv: Variant = full.get("theme_dg", {})
	var tb: Dictionary = tv if tv is Dictionary else {}
	var sps: Array = z["spawners"]
	var rs: Array = full.get("spawners", [])
	for i in mini(sps.size(), rs.size()):          # índices = os de dungeon.packs/bosses: sem SPAWN_COUNT_MULT
		sps[i]["count"] = int(rs[i]["count"])
		sps[i]["radius"] = float(rs[i]["radius"])
		if rs[i].get("route") is Array:          # patrulha (3 por mapa): MobSystem quer Vector3
			sps[i]["route"] = (rs[i]["route"] as Array).map(func(q): return Vector3(float(q[0]), 0.0, float(q[1])))
	var md := _mk(z)
	md.model = "map_" + id
	md.boss_points = boss_points_all(full)
	# boss_hint = lista, um item por vaga (pos, arena_r, ids do conselho e os pontos da mecânica)
	var hint_pos := {}
	var slot_of_id := {}
	var bh: Variant = full.get("boss_hint", [])
	for h in (bh if bh is Array else []):
		if not (h is Dictionary) or not (h as Dictionary).has("slot"):
			continue
		var s := str(h["slot"])
		var ids: Array = (h.get("ids", []) as Array).map(func(x): return str(x)) if h.get("ids") is Array else [str(h.get("id", ""))]
		_tdg_hint_ids[id + "|" + s] = ids
		hint_pos[s] = _tdg_xz(h.get("pos"))
		for x in ids:
			slot_of_id[x] = s
	var ch: Variant = tb.get("catalog_hint", {})
	lay["hint"] = ch if ch is Dictionary else {}
	# portas: dungeon.gates[] (choke = [x, z, rot, largura]); atalho = vaga do 1º after_ids, selo/secreta pelas regras da sim
	var gates: Array = []
	for g in dg.get("gates", []):
		if not (g is Dictionary) or not (g["choke"] is Array):
			continue
		var kind := str(g.get("kind", ""))
		var tag := "tdg_seal" if kind == "seal" else ("tdg_secret" if kind == "secret" else "")
		if kind == "shortcut":
			var a: Array = g.get("after_ids", [])
			tag = "tdg_short:" + str(slot_of_id.get(str(a[0]) if not a.is_empty() else "", ""))
		if tag != "" and tag != "tdg_short:":
			gates.append(_gate_wall(g["choke"], tag))
	var sec: Dictionary = tb.get("secret", {}) if tb.get("secret") is Dictionary else {}
	lay["secret_object"] = _tdg_xz(sec.get("object"))
	var dg_ev := dg.duplicate()
	dg_ev.erase("shortcuts")                    # atalhos já viraram tdg_short:<vaga> (não as portas genéricas da DG60)
	md.obstacles = md.obstacles + gates + dungeon_gate_obstacles(dg_ev)
	var pts := {}
	for s in THEME_DG_SLOTS:
		var p: Variant = hint_pos.get(s)
		var ids := theme_slot_ids(id, s)
		for sp in md.spawners:
			if str(sp["monster_id"]) in ids and p == null:
				p = sp["pos"]
		if p == null:
			continue
		pts[s] = p
		for i in ids.size():
			if not md.spawners.any(func(sp): return str(sp["monster_id"]) == str(ids[i])):
				md.spawners.append(_sp(str(ids[i]), (p as Vector3).x + 4.0 * i, (p as Vector3).z, 1.5, 1, 9999.0))
	lay["slots"] = pts
	var bosses: Array = []
	var order := 1
	for s in THEME_DG_SLOTS:
		for bid in theme_slot_ids(id, s):
			bosses.append({"id": str(bid), "order": order, "encounter": order, "fork": false, "slot": s})
		order += 1
	dg["bosses"] = bosses                     # a ordem/vaga do contrato vence (o JSON pode não ter `slot`)
	dg.erase("shortcuts")                     # sem atalho genérico da DG60 (aviso duplo; conselho abriria no 1º membro)
	md.dungeon = dg
	var ex: Variant = _tdg_xz(tb.get("exit"))
	lay["exit"] = ex if ex != null else md.spawn_point + Vector3(0, 0, 8)
	return md

## Portais: `tdg_<curto>` no mapa de entrada (ponto do agente de mapas ou provisório) e `tdg_exit` dentro, de volta à frente dele.
static func _theme_portals(out: Array) -> void:
	var by_id := {}
	for md in out:
		by_id[(md as MapDef).id] = md
	for id in THEME_DUNGEONS:
		var t: Dictionary = THEME_DUNGEONS[id]
		var host: MapDef = by_id.get(str(t["entrance"]))
		var inst: MapDef = by_id.get(id)
		if host == null or inst == null:
			continue
		var p := _tdg_portal_pos(host, t)
		var back := _tdg_free(host, p + (Vector3(-p.x, 0, -p.z).normalized() * 5.0 if p.length() > 1.0 else Vector3(0, 0, 5)))
		var pt := _portal("tdg_" + str(t["short"]), p.x, p.z, id, inst.spawn_point.x, inst.spawn_point.z, str(t["name"]))
		pt["radius"] = 2.0
		pt["theme_dg"] = id
		host.portals.append(pt)
		var lay: Dictionary = inst.rift_layout["theme_dg"]
		var ex: Vector3 = lay["exit"]
		inst.portals = [_portal("tdg_exit", ex.x, ex.z, host.id, back.x, back.z, THEME_DG_EXIT_LABEL)]
		lay["back"] = [host.id, back]

## Ponto provisório do portal: 1º portal do mapa de entrada, THEME_DG_PORTAL_INSET m para o centro e 6 m de lado, num lugar livre.
static func _tdg_portal_pos(host: MapDef, t: Dictionary) -> Vector3:
	var fixed: Variant = _tdg_xz(t.get("portal"))
	if fixed != null:
		return fixed
	var base: Vector3 = host.portals[0]["pos"] if not host.portals.is_empty() else host.spawn_point
	var dir := Vector3(-base.x, 0, -base.z).normalized() if base.length() > 1.0 else Vector3(0, 0, 1)
	return _tdg_free(host, base + dir * Balance.THEME_DG_PORTAL_INSET + Vector3(dir.z, 0, -dir.x) * 6.0)

## Ponto livre perto de `p` (sem obstáculo sólido, água nem outro portal; dentro do mapa). Busca em espiral até 40 m.
static func _tdg_free(md: MapDef, p: Vector3) -> Vector3:
	for r in range(0, 42, 2):
		for k in (1 if r == 0 else 12):
			var c := p + Vector3(cos(TAU * k / 12.0), 0, sin(TAU * k / 12.0)) * float(r)
			if not _tdg_blocked(md, c):
				return c
	return p

static func _tdg_blocked(md: MapDef, c: Vector3) -> bool:
	if absf(c.x) > md.size.x * 0.5 - 8.0 or absf(c.z) > md.size.y * 0.5 - 8.0:
		return true
	for ob in md.obstacles:
		if not bool(ob.get("solid", true)):
			continue
		var s: Vector3 = ob.get("size", Vector3.ONE)
		var pos: Vector3 = ob["pos"]
		var rr := maxf(s.x, s.z) * 0.5 + 2.5
		if Vector2(c.x - pos.x, c.z - pos.z).length() < rr:
			return true
	for w in md.water:
		if str(w.get("kind", "")) == "lake":
			var lp: Variant = w.get("pos")
			var l2: Vector2 = lp if lp is Vector2 else Vector2((lp as Vector3).x, (lp as Vector3).z) if lp is Vector3 else Vector2.ZERO
			if l2.distance_to(Vector2(c.x, c.z)) < float(w.get("r", 0.0)) + 4.0:
				return true
		else:
			var pts: Variant = w.get("pts", [])
			var arr: Array = Array(pts) if pts is PackedVector2Array else pts
			for i in arr.size() - 1:
				var a: Vector2 = arr[i]
				var b: Vector2 = arr[i + 1]
				if Geometry2D.get_closest_point_to_segment(Vector2(c.x, c.z), a, b).distance_to(Vector2(c.x, c.z)) < float(w.get("w", 6.0)) * 0.5 + 4.0:
					return true
	for pt in md.portals:
		if (pt["pos"] as Vector3).distance_to(c) < 8.0:
			return true
	return false
