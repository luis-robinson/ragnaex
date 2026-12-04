class_name BossSigView
extends MeshInstance3D
## Avisos das assinaturas de chefe (GDD design/gdd/act2-boss-signatures.md) desenhados a cada quadro a partir do estado
## da sim (m["hazards"], m["covers"], SimEntity.sig): faixas, anéis, ilhas da maré, chão que fica, marcas que seguem,
## anel do canal, cunha da Muralha com a fúria, sombras seguras atrás dos pedregulhos. Uma malha só (cor no vértice).
## O círculo comum da chuva continua no FxManager (_on_hazard_placed); a investida em linha também (_telegraph).
## Cores (mesma gramática do FxManager.DANGER*): dano = carmim (área fraca + miolo que enche) com borda CREME que pulsa
## enquanto carrega (lava é laranja com crosta escura e nunca tem borda: os dois não se confundem),
## lugar seguro = frio/areia (ilhas da maré, sombra do pedregulho), dividir = SÓ dourado (miolo + borda + vagas; o único
## positivo: nada de verde/branco), sombra/controle = roxo.
## A identidade de cada chefe vem da FORMA (anéis com lascas, faixas com divisas, retícula, machado), nunca de cor contrária.

const RED := Color(0.9, 0.08, 0.16, 0.40)          # carmim (FxManager.DANGER)
const RED_SOLID := Color(0.95, 0.1, 0.16, 0.9)     # traços cheios em carmim (retícula, anel que fecha)
const RED_EDGE := Color(1.0, 0.95, 0.8, 0.95)      # borda creme (FxManager.DANGER_RIM); desenhe com _rim (pulsa)
const RING_WARN_ALL_S := 3.0                        # anel `warn_all`: falta isto para cair = já aparece em perigo (não só o próximo)
const GOLD_RIM := Color(1.0, 0.78, 0.22, 0.95)     # dividir: borda e anel que fecha
const GOLD_LIT := Color(1.0, 0.84, 0.3, 0.95)      # dividir: vaga ocupada
const GOLD_DIM := Color(0.42, 0.3, 0.1, 0.7)       # dividir: vaga vazia
const SAND := Color(0.98, 0.92, 0.7, 0.95)
const FOAM := Color(1.0, 1.0, 1.0, 0.95)
const WATER := Color(0.15, 0.45, 0.95, 0.6)
const POOL := Color(1.0, 0.5, 0.12, 0.38)
const GOLD := Color(1.0, 0.78, 0.22, 0.18)          # dividir: miolo (fraco: o grupo dentro continua visível)
const AMBER := Color(1.0, 0.68, 0.2, 0.30)
const SAFE := Color(0.8, 1.0, 0.92, 0.62)
const DUST := Color(0.62, 0.42, 0.22, 0.42)
const DUST_HOT := Color(1.0, 0.62, 0.25, 0.75)
const VENOM := Color(0.5, 0.26, 0.72, 0.34)       # nuvem das cópias do Shazka: roxo de sombra (a borda quente diz que machuca)
const SHARD_GLOW := Color(1.0, 0.45, 0.15)         # runas das lascas do Gorbash (o .glb traz verde)
const SEG := 40
## Visual das ilhas por skill (efeito `islands`; toda skill de ilhas tem entrada, há check). "sea" = Maré Cheia (Mãe das
## Marés: água, areia, prop_tide_island) e só ela; os outros dizem o chefe pela FORMA, sempre com a moldura de dano
## (_tide_frame: carmim fraco em toda a arena + borda creme na frente que fecha) e ilha fria/areia/pedra.
const ISLAND_LOOKS := {
	"mob_tide_flood": "sea",                                  # Mãe das Marés (Ato II): o mar original
	"mob_founder_tide": "slag", "mob_founder_tide_f3": "slag",   # Fundidora (Ato V): escória e bigornas
	"mob_valve_tide": "acid", "mob_valve_tide_f3": "acid",       # Válvula-Mor (Ato IV): ácido na biomassa, placas de quitina
	"mob_vess_stage": "stage",                                # Vessaline (Ato III): veludo da plateia, tablado sob o holofote
	"mob_echo_stage": "perfume",                              # Eco de Amarante (Ato III): névoa de perfume, ilhas de mármore
	"mob_wb_stag_flare": "lantern",                           # Gamo de Porcelana (chefe de mundo): escuro, poças de luz
}
const ISLAND_STYLES := ["sea", "slag", "acid", "stage", "perfume", "lantern"]
const SLAG := Color(0.4, 0.24, 0.12, 0.72)          # Maré de Escória: brasa/ferrugem escura (matiz ~22°, longe do carmim)
const SLAG_CRUST := Color(0.5, 0.38, 0.22, 0.9)      # crosta de bronze escurecido boiando na escória
const SLAG_GLOW := Color(1.0, 0.56, 0.16, 0.85)      # fenda acesa em volta da crosta (laranja de brasa, não o carmim)
const ANVIL_STONE := Color(0.5, 0.53, 0.56, 0.95)    # bigorna fria: pedra cinza-fria (seguro = frio)
const SAFE_RIM := Color(0.8, 1.0, 0.92, 0.95)        # borda fria das bigornas
const ANVIL_SCALE := 1.6                            # prop_anvil (~1 m) legível de cima no meio da ilha
const SLAG_CRUST_N := 40                             # lascas de crosta no anel de escória (barato: quads do mesmo quadro)
# Maré Ácida (Válvula-Mor): ácido oliva fosco da biomassa (CreepView), bolhas que estouram; ilha = placa de quitina
const ACID := Color(0.3, 0.36, 0.12, 0.74)            # oliva escuro (longe do dourado de dividir)
const ACID_BUBBLE := Color(0.56, 0.62, 0.3, 0.85)
const ACID_BUBBLE_N := 26
const CHITIN := Color(0.6, 0.64, 0.58, 0.95)          # quitina osso-esverdeada (fria, pouco saturada)
const CHITIN_SEAM := Color(0.34, 0.38, 0.33, 0.95)    # junta escura entre as placas
const CHITIN_PLATES := 6
# Palco Seguro (Vessaline): plateia de veludo vinho com pregas de cortina; ilha = tablado sob holofote frio
const VELVET := Color(0.34, 0.07, 0.15, 0.82)
const VELVET_FOLD := Color(0.2, 0.04, 0.1, 0.8)
const VELVET_FOLDS := 36
const STAGE_BOARD := Color(0.74, 0.63, 0.48, 0.95)    # tábuas de madeira clara do tablado (areia: seguro)
const STAGE_SEAM := Color(0.45, 0.36, 0.27, 0.95)
const SPOT_RIM := Color(0.82, 0.9, 1.0, 0.95)         # luz fria do holofote (borda e halo)
# Maré de Perfume (Eco): névoa rosa-poeira com volutas que giram; ilha = mármore veado com aro de espelho
const PERFUME := Color(0.58, 0.3, 0.4, 0.74)          # rosa-vinho fosco: lê sobre o chão malva do Coração
const PERFUME_WISP := Color(0.96, 0.86, 0.84, 0.85)
const PERFUME_WISPS := 20
const MARBLE := Color(0.88, 0.9, 0.92, 0.95)
const MARBLE_VEIN := Color(0.6, 0.63, 0.68, 0.95)
const MIRROR_RIM := Color(0.72, 0.8, 0.9, 0.95)
# Clarão das Lanternas (Gamo): o escuro fecha (tinta noturna); ilha = poça de luz da lanterna caída (creme pálido)
const NIGHT := Color(0.07, 0.08, 0.1, 0.78)            # tinta de breu neutra (sem roxo: roxo é controle)
const LANTERN_LIGHT := Color(0.98, 0.94, 0.8, 0.62)
const LANTERN_RAY := Color(1.0, 0.97, 0.88, 0.7)
const LANTERN_RIM := Color(0.96, 0.95, 0.9, 0.95)
const LANTERN_PAPER := Color(1.0, 0.97, 0.9, 0.95)    # papel aceso (quase branco: não é o dourado de dividir)
const LANTERN_FRAME := Color(0.36, 0.34, 0.38, 0.95)  # varetas escuras do papel
const LANTERN_SIZE := 1.6                            # m por unidade do desenho: lanterna de ~2 m legível a 36 m
## Cores das ilhas (o lugar seguro de cada visual): frio/areia/pedra neutra (há check).
const ISLAND_SAFE_COLORS := [SAND, ANVIL_STONE, SAFE_RIM, CHITIN, STAGE_BOARD, SPOT_RIM, MARBLE, MIRROR_RIM, LANTERN_LIGHT, LANTERN_RIM]
const BRONZE := Color(0.78, 0.55, 0.26, 0.85)        # Bandeira Faminta (Hargo): aro de bronze tracejado, lido pela forma (§4.3)
const BRONZE_DIM := Color(0.55, 0.38, 0.18, 0.5)
const CONTROL := Color(0.5, 0.26, 0.72, 0.30)        # anel do Desafio / correntes do Arauto (FxManager.DANGER_CONTROL)
const CONTROL_RIM := Color(0.62, 0.4, 0.86, 0.95)
const MIRROR_SCALE := 1.3                 # Espelho de Pé (~1,9 m no GLB): legível de cima; a área segura de verdade é o setor SAFE no chão

var fx                                   # FxManager (main e mapa atual)
var _am := ArrayMesh.new()
var _mat: StandardMaterial3D
var _rock_mat: StandardMaterial3D
var _stones: Dictionary = {}             # id do pedregulho -> MeshInstance3D
var _mirror_ap: Dictionary = {}          # id da cobertura com modelo (Espelho de Pé) -> AnimationPlayer (null = sem clipes)
var _mirror_cracked: Dictionary = {}     # id -> já tocou o `crack`
var _pools: Dictionary = {}              # id do hazard -> poça de lava do Kragmar (prop_kragmar_lavapool)
var _pool_seen: Dictionary = {}
var _props: Dictionary = {}              # chave -> modelo de assinatura (tambor, ilhas, marca, faixas, muralha, fumaça)
var _props_seen: Dictionary = {}
var _shard_mesh: Mesh = null             # lasca do Gorbash (MultiMesh ao longo do anel aceso)
var _tint_hot: Material = null
var _tint_cold: Material = null
var _v := PackedVector3Array()
var _next := {}                          # dono -> hora da próxima faixa/anel a cair (a próxima fica acesa)
var _c := PackedColorArray()
var _rim := RED_EDGE                     # borda creme do quadro (alfa pulsa)
## Modos de contraste (AccessSettings): padrão por mecânica por cima do aviso, juntado na mesma malha do quadro.
var _pat := TelePattern.new()
const PAT_Y := 0.09                      # m: padrões acima de tudo do aviso (0,05-0,085)

## Cor do aviso no modo de contraste atual (desligado = a mesma).
static func _k(col: Color, mech: int) -> Color:
	return AccessSettings.tele_color(mech, col)

func _ready() -> void:
	mesh = _am
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.vertex_color_use_as_albedo = true
	_mat.vertex_color_is_srgb = true
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.disable_fog = true
	_rock_mat = StandardMaterial3D.new()
	_rock_mat.albedo_color = Color(0.52, 0.5, 0.48)
	_rock_mat.roughness = 1.0

func _process(_delta: float) -> void:
	_v.clear()
	_c.clear()
	_pat.clear()
	_rim.a = lerpf(FxManager.DANGER_RIM_LOW_A, RED_EDGE.a, 0.5 + 0.5 * cos(Sim.time * PI / FxManager.DANGER_RIM_PULSE))
	var map_id: String = fx.main.current_map_id if fx and fx.main else ""
	var m: Dictionary = Sim.maps.get(map_id, {})
	var seen := {}
	_pool_seen.clear()
	_props_seen.clear()
	if not m.is_empty():
		var now: float = Sim.time
		_next.clear()
		for h in m.get("hazards", []):
			if (h.get("sig_line", false) or h.get("sig_ring", false)) and not h.get("landed", false):
				var k := int(h["owner"])
				_next[k] = minf(float(_next.get(k, INF)), float(h["at"]))
		for h in m.get("hazards", []):
			_hazard(h, now, m)
		for c in m.get("covers", []):
			seen[int(c["id"])] = true
			_stone(c)
		for e: SimEntity in m["entities"]:
			if e.kind != SimEntity.Kind.MONSTER or not e.is_alive():
				continue
			if e.monster_def.is_boss:
				_boss(e, m, now)
			elif e.monster_def.decoy:                 # Sombras Gêmeas: fumaça girando sob cada cópia
				var sm := _prop("dc_%d" % e.id, "shazka_decoy_smoke", false, Balance.SHAZKA_SMOKE_ALPHA)
				if sm:
					sm.position = Vector3(e.position.x, 0.0, e.position.z)
					sm.rotation.y = now * 0.9 + float(e.id)
	for id in _stones.keys():
		if not seen.has(id):
			(_stones[id] as Node).queue_free()
			_stones.erase(id)
			_mirror_ap.erase(id)
			_mirror_cracked.erase(id)
	for id in _pools.keys():
		if not _pool_seen.has(id):
			if _pools[id] != null:
				(_pools[id] as Node).queue_free()
			_pools.erase(id)
	for k in _props.keys():
		if not _props_seen.has(k):
			if _props[k] != null:
				(_props[k] as Node).queue_free()
			_props.erase(k)
	_am.clear_surfaces()
	if _pat.count() > 0:                   # padrões dos modos de contraste: por cima, na mesma superfície
		_v.append_array(_pat.v)
		_c.append_array(_pat.c)
	if _v.is_empty():
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _v
	arr[Mesh.ARRAY_COLOR] = _c
	_am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_am.surface_set_material(0, _mat)

# --- formas (triângulos com cor no vértice) ---

func _tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	_v.append(a); _v.append(b); _v.append(c)
	_c.append(col); _c.append(col); _c.append(col)

func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	_tri(a, b, c, col)
	_tri(a, c, d, col)

## Anel (ou arco de a0 a a1) entre r0 e r1 em volta de p, na altura y.
func _ring(p: Vector3, r0: float, r1: float, col: Color, y: float, a0: float = 0.0, a1: float = TAU) -> void:
	var n := maxi(6, int(SEG * absf(a1 - a0) / TAU))
	for i in range(n):
		var t0 := a0 + (a1 - a0) * i / n
		var t1 := a0 + (a1 - a0) * (i + 1) / n
		var d0 := Vector3(sin(t0), 0, cos(t0))
		var d1 := Vector3(sin(t1), 0, cos(t1))
		var b := Vector3(p.x, y, p.z)
		_quad(b + d0 * r0, b + d0 * r1, b + d1 * r1, b + d1 * r0, col)

func _disc(p: Vector3, r: float, col: Color, y: float) -> void:
	var b := Vector3(p.x, y, p.z)
	for i in range(SEG):
		var t0 := TAU * i / SEG
		var t1 := TAU * (i + 1) / SEG
		_tri(b, b + Vector3(sin(t0), 0, cos(t0)) * r, b + Vector3(sin(t1), 0, cos(t1)) * r, col)

## Faixa de `start` na direção `dir`, `length` de comprido (só o trecho 0..frac) e `w` de largura.
func _strip(start: Vector3, dir: Vector3, length: float, w: float, col: Color, y: float, frac: float = 1.0) -> void:
	var side := Vector3(-dir.z, 0, dir.x) * (w * 0.5)
	var a := Vector3(start.x, y, start.z)
	var b := a + dir * (length * clampf(frac, 0.0, 1.0))
	_quad(a - side, a + side, b + side, b - side, col)

# --- hazards ---

func _hazard(h: Dictionary, now: float, m: Dictionary) -> void:
	var p: Vector3 = h["pos"]
	var total: float = maxf(0.2, float(h["at"]) - float(h.get("t0", float(h["at"]) - 1.5)))
	var t := clampf(1.0 - (float(h["at"]) - now) / total, 0.0, 1.0)
	if h.get("landed", false):                     # chão que fica (poça, fogo)
		var r := float(h["radius"]) if str(h.get("shape", "circle")) != "line" else float(h["width"]) * 0.5
		if str(h.get("shape", "circle")) == "circle" and h.get("empower") is Dictionary and _lava_pool(h, now):
			return                                     # Têmpera na Lava: modelo da poça (some aos poucos no fim)
		if h.get("duel", false):                     # Desafio (Lanista): anel roxo de controle; dentro só o desafiado
			var cm := AccessSettings.Mech.CONTROL
			_disc(p, r, _k(Color(CONTROL, 0.14), cm), 0.06)
			_ring(p, r - 0.3, r, _k(CONTROL_RIM, cm), 0.068)
			_ring(p, r - 0.55, r - 0.4, _rim, 0.066)
			_pat.circle(cm, p, r, _rim, _k(CONTROL_RIM, cm), PAT_Y)
			return
		if str(h.get("shape", "circle")) == "circle":
			var mech := AccessSettings.Mech.CONTROL if h.get("decoy_cloud", false) else AccessSettings.Mech.DAMAGE
			var pc := _k(VENOM if h.get("decoy_cloud", false) else POOL, mech)
			_disc(p, r, pc, 0.06)
			_ring(p, r - 0.12, r, _rim if h.get("decoy_cloud", false) else Color(pc.r, pc.g, pc.b, 0.8), 0.065)
			_pat.circle(mech, p, r, _rim, Color(pc, 0.6), PAT_Y)
		elif str(h.get("shape", "")) == "line":         # faixa que fica (cauda de fitas do Cortejo): a poça esticada
			var lc := _k(POOL, AccessSettings.Mech.DAMAGE)
			_strip(p, h["dir"], float(h["length"]), float(h["width"]), lc, 0.06)
			_pat.strip(AccessSettings.Mech.DAMAGE, p, h["dir"], float(h["length"]), float(h["width"]), _rim, Color(lc, 0.6), PAT_Y)
		return
	if h.get("invert", false):                     # Maré Cheia: a água fecha da borda, as ilhas ficam secas
		var c: Vector3 = h.get("center", p)
		var rr := float(h.get("range", Balance.BOSS_INVERT_RANGE))
		match str(ISLAND_LOOKS.get(str(h.get("skill", "")), "sea")):
			"slag":
				_slag_tide(h, p, c, rr, t, now)
				return
			"acid":
				_acid_tide(h, p, c, rr, t, now)
				return
			"stage":
				_stage_tide(h, p, c, rr, t, now)
				return
			"perfume":
				_perfume_tide(h, p, c, rr, t, now)
				return
			"lantern":
				_lantern_tide(h, p, c, rr, t, now)
				return
		if int(h["group"]) == int(h["id"]):
			var wc := _k(WATER, AccessSettings.Mech.DAMAGE)          # a água que fecha é o perigo
			_ring(c, rr * (1.0 - t * 0.98), rr, wc, 0.05)
			_ring(c, rr - 0.25, rr, _k(Color(0.6, 0.85, 1.0, 0.9), AccessSettings.Mech.DAMAGE), 0.055)
			_pat.circle(AccessSettings.Mech.DAMAGE, c, rr, _rim, Color(wc, 0.6), PAT_Y, rr * (1.0 - t * 0.98))
		_disc(p, float(h["radius"]), _k(SAND, AccessSettings.Mech.SAFE), 0.08)
		_ring(p, float(h["radius"]) - 0.35, float(h["radius"]), FOAM, 0.085)
		_pat.circle(AccessSettings.Mech.SAFE, p, float(h["radius"]) - 0.5, FOAM, FOAM, PAT_Y + 0.004)
		var k := float(h["radius"]) / 2.5                # prop_tide_island: ilha de 2,5 m; prop_tide_floodring: espuma 2,6-3,4 m em volta
		for pair in [["is_%d", "tide_island"], ["fl_%d", "tide_floodring"]]:
			var n := _prop(str(pair[0]) % int(h["id"]), str(pair[1]))
			if n:
				n.position = Vector3(p.x, 0.0, p.z)
				n.scale = Vector3(k, 1.0, k)
				if str(pair[1]) == "tide_floodring":
					n.rotation.y = now * 0.25
		return
	if h.get("mark", false):
		var r := float(h["radius"])
		if str(h.get("mode", "")) == "soak":         # dividir: círculo dourado com vagas que acendem
			var soak := AccessSettings.Mech.SOAK
			_disc(p, r, _k(GOLD, soak), 0.07)
			_ring(p, r - 0.2, r, _k(GOLD_RIM, soak), 0.075)
			_pat.circle(soak, p, r, _k(GOLD_RIM, soak), _k(GOLD_LIT, soak), PAT_Y)
			var inside := 0
			for o: SimEntity in m.get("chars", m["entities"]):
				if o.is_alive() and o.is_character() and Vector2(o.position.x - p.x, o.position.z - p.z).length() <= r + o.radius:
					inside += 1
			for k in range(3):
				var a := TAU * k / 3.0 + now * 0.6
				_disc(p + Vector3(sin(a), 0, cos(a)) * (r * 0.62), 0.35, _k(GOLD_LIT if k < inside else GOLD_DIM, soak), 0.08)
			# Machado do Trono: prop_durgash_throneaxe (3,25 m, ponta da lâmina na origem) gira devagar sobre o círculo
			# e desce até cravar no chão quando a marca cai; o anel de dentro fecha com o tempo
			_ring(p, maxf(0.0, r * (1.0 - t) - 0.12), maxf(0.12, r * (1.0 - t)), _k(GOLD_RIM, soak), 0.078)
			if str(h.get("skill", "")) == "mob_durgash_throneaxe":
				var ax := _prop("ax_%d" % int(h["id"]), "durgash_throneaxe", true)
				if ax:
					ax.position = Vector3(p.x, Balance.DURGASH_AXE_HOVER * (1.0 - t * t), p.z)
					ax.rotation.y = now * 1.2
		else:                                         # espalhar: retícula vermelha + anel que encolhe até a explosão
			var spread := AccessSettings.Mech.SPREAD
			var sc := Color(CONTROL_RIM, RED_SOLID.a) if h.get("chains", false) else RED_SOLID     # Correntes do Arauto: roxo
			_ring(p, r - 0.18, r, _rim, 0.07)
			_ring(p, maxf(0.0, r * (1.0 - t) - 0.15), maxf(0.15, r * (1.0 - t)), _k(sc, spread), 0.075)
			_disc(p, r, _k(Color(sc, 0.16), spread), 0.065)
			_pat.circle(spread, p, r + 0.2, _rim, _rim, PAT_Y)
			for k in range(4):
				var a := TAU * k / 4.0
				var d := Vector3(sin(a), 0, cos(a))
				_strip(p + d * (r * 0.55), d, r * 0.55, 0.16, _k(RED_SOLID, spread), 0.072)
			var br := _prop("br_%d" % int(h["id"]), "vorgul_brand")       # Marca do Atirador: retícula 1 m (escala pelo raio) + seta sobre a vítima
			if br:
				br.position = Vector3(p.x, 0.0, p.z)
				br.scale = Vector3(r, 1.0, r)
				br.rotation.y = now * 0.6
				var arrow := br.find_child("brand_arrow", true, false) as Node3D
				if arrow:
					arrow.scale = Vector3(1.0 / r, 1.0, 1.0 / r)
					arrow.position.y = 0.18 * sin(now * 5.0)
		return
	match str(h.get("shape", "circle")):
		"creep_all":                                  # Pulso do Coração (Ato IV): as veias da biomassa no raio acendem na cor de dano
			if not creep_in_shader(str(m["def"].id)):  # com o plano do CreepView o aviso é dele (creep_ground.gdshader)
				_creep_warn(h, p, float(h["radius"]), "", t, m)
		"half":                                       # Maré Viva (Ato IV): a metade que vai ligar, na cor de dano, enchendo do centro
			var dmg := AccessSettings.Mech.DAMAGE
			var r := float(h["radius"])
			var arc: Array = HALF_ARC.get(str(h["half"]), [0.0, TAU])
			var fa: Array = TIDE_FILL_VEINS if creep_in_shader(str(m["def"].id)) else TIDE_FILL     # com as veias acesas o miolo fica fraco
			_ring(p, 0.0, r, _k(Color(RED, float(fa[0])), dmg), 0.066, float(arc[0]), float(arc[1]))
			_ring(p, 0.0, r * t, _k(Color(RED, float(fa[1])), dmg), 0.07, float(arc[0]), float(arc[1]))
			_ring(p, r - 0.2, r, _rim, 0.074, float(arc[0]), float(arc[1]))
			var a := Vector3(sin(float(arc[0])), 0, cos(float(arc[0])))     # o diâmetro (a costura) bem marcado
			_strip(p - a * r, a, r * 2.0, 0.22, _rim, 0.075)
		"line":                                       # Estouro da Matilha: poeira marrom com setas do galope; a próxima acesa
			var dir: Vector3 = h["dir"]
			var hot: bool = is_equal_approx(float(_next.get(int(h["owner"]), -1.0)), float(h["at"]))
			var w := float(h["width"])
			var ln := float(h["length"])
			if not h.get("hunt", false):                # Caçada (Matilheira): só a faixa de dano, sem a poeira do Estouro
				_stampede(h, p, dir, ln, w, hot)
			_strip(p, dir, ln, w, DUST if not hot else Color(0.8, 0.5, 0.22, 0.55), 0.06)
			_strip(p, dir, ln, w, _k(Color(RED, 0.5 if hot else 0.3), AccessSettings.Mech.DAMAGE), 0.065, t)
			_pat.strip(AccessSettings.Mech.DAMAGE, p, dir, ln, w, _rim if hot else Color(RED_EDGE, 0.6),
				_k(Color(RED_SOLID, 0.55 if hot else 0.3), AccessSettings.Mech.DAMAGE), PAT_Y)
			var side := Vector3(-dir.z, 0, dir.x)
			for k in [-1.0, 1.0]:
				_strip(p + side * (w * 0.5 - 0.1) * k, dir, ln, 0.18, DUST_HOT if hot else Color(0.85, 0.6, 0.35, 0.6), 0.07)
			var arrows := int(ln / 4.0)
			for i in range(arrows):                   # divisas (>) correndo no sentido do galope
				var c := p + dir * (ln * fmod(i + 0.5 + fmod(now * 1.5, 1.0), float(arrows)) / arrows)
				for k in [-1.0, 1.0]:
					var tip: Vector3 = c + dir * 0.6
					var back: Vector3 = c - dir * 0.5 + side * (w * 0.32) * k
					_quad(Vector3(back.x, 0.075, back.z), Vector3(tip.x, 0.075, tip.z), Vector3(tip.x, 0.075, tip.z) - dir * 0.35, Vector3(back.x, 0.075, back.z) - dir * 0.35,
						DUST_HOT if hot else Color(0.95, 0.75, 0.45, 0.7))
		"ring":                                       # Ondas da Montanha: rachadura; o próximo anel aceso
			var hot: bool = is_equal_approx(float(_next.get(int(h["owner"]), -1.0)), float(h["at"]))
			if hot:                                   # só o que cai agora é cheio; os outros, rachadura fina (não pinta a arena toda)
				var dmg := AccessSettings.Mech.DAMAGE
				_ring(p, float(h["inner"]), float(h["radius"]), _k(Color(RED, 0.12), dmg), 0.07)          # área fraca
				var mid := (float(h["inner"]) + float(h["radius"])) * 0.5                                 # miolo enche do meio para as bordas
				var half := (float(h["radius"]) - float(h["inner"])) * 0.5 * t
				_ring(p, mid - half, mid + half, _k(Color(RED, 0.28), dmg), 0.072)
				_pat.circle(dmg, p, float(h["radius"]), _rim, _k(Color(RED_SOLID, 0.55), dmg), PAT_Y, float(h["inner"]))
				_shards(h, p, t)
			var edge := _rim if hot else Color(0.35, 0.22, 0.15, 0.55)
			var ew := 0.12
			if not hot and h.get("warn_all", false) and float(h["at"]) - now <= RING_WARN_ALL_S:
				# Erupção de Cristal (Alce Ancião): todo anel que cai logo já sai na gramática de perigo, mais fraco que o aceso
				_ring(p, float(h["inner"]), float(h["radius"]), _k(Color(RED, 0.07), AccessSettings.Mech.DAMAGE), 0.066)
				edge = Color(RED_EDGE, 0.7)
				ew = 0.2
			_ring(p, float(h["radius"]) - ew, float(h["radius"]), edge, 0.065)
			_ring(p, float(h["inner"]), float(h["inner"]) + ew, edge, 0.065)

## Maré Viva: alfa da área fraca e do miolo que enche. Com o shader da biomassa na tela as veias acesas levam a leitura e o miolo
## fica fraco (decisão 2026-12-02; costura e borda continuam fortes); sem ele (reserva) os valores de antes.
const TIDE_FILL := [0.12, 0.22]
const TIDE_FILL_VEINS := [0.05, 0.09]

## Arco (a0, a1) de cada metade da arena no desenho (_ring: direção = (sin t, 0, cos t); norte = -z, como CreepSystem.set_region).
const HALF_ARC := {"N": [PI * 0.5, PI * 1.5], "S": [-PI * 0.5, PI * 0.5], "E": [0.0, PI], "W": [PI, TAU]}

## O aviso do chão vivo deste mapa sai no shader da biomassa (CreepView na tela)? Senão, os quadrados de _creep_warn (reserva).
static func creep_in_shader(map_id: String) -> bool:
	return map_id != "" and CreepView.shown_map == map_id

## Aviso de golpe do chão vivo (creep_all), RESERVA para mapa sem CreepView (ou --no_creep_view): cada casa com biomassa a `r` m de `p` (0 = todas) ganha um quadrado na cor de dano
## que acende com o tempo `t` (as "veias" do plano da biomassa; o plano em si é do CreepView). `half` = só a metade.
func _creep_warn(_h: Dictionary, p: Vector3, r: float, half: String, t: float, m: Dictionary) -> void:
	var c: Dictionary = Sim.creep_grid(str(m["def"].id))
	if c.is_empty():
		return
	var cell: float = c["cell"]
	var w: int = c["w"]
	var cover: PackedByteArray = c["cover"]
	var force: PackedByteArray = c["force"]
	var col := _k(Color(RED, 0.1 + 0.25 * t), AccessSettings.Mech.DAMAGE)
	var x0 := 0
	var x1 := w - 1
	var z0 := 0
	var z1 := int(c["h"]) - 1
	if r > 0.0:
		x0 = maxi(0, floori((p.x - r - float(c["ox"])) / cell))
		x1 = mini(w - 1, floori((p.x + r - float(c["ox"])) / cell))
		z0 = maxi(0, floori((p.z - r - float(c["oz"])) / cell))
		z1 = mini(int(c["h"]) - 1, floori((p.z + r - float(c["oz"])) / cell))
	var g := cell * 0.5 - 0.15
	for iz in range(z0, z1 + 1):
		for ix in range(x0, x1 + 1):
			var i := iz * w + ix
			if not (force[i] == CreepSystem.FORCE_ON or (force[i] == 0 and cover[i] > 0)):
				continue
			var q := Vector3(float(c["ox"]) + (ix + 0.5) * cell, 0.068, float(c["oz"]) + (iz + 0.5) * cell)
			if r > 0.0 and Vector2(q.x - p.x, q.z - p.z).length() > r:
				continue
			_quad(q + Vector3(-g, 0, -g), q + Vector3(g, 0, -g), q + Vector3(g, 0, g), q + Vector3(-g, 0, g), col)

## Pedregulho do Troll Rei: o modelo prop_avalanche_stone (toon, MapBuilder.prop_model; raio 1,2 m no modelo), na escala da cobertura.
func _stone(c: Dictionary) -> void:
	var id := int(c["id"])
	if _stones.has(id):
		if c.get("cracked", false) and not _mirror_cracked.has(id):
			_mirror_cracked[id] = true
			var ap: AnimationPlayer = _mirror_ap.get(id)
			if ap and ap.has_animation("crack"):
				ap.play("crack")
				if ap.has_animation("idle_cracked"):
					ap.queue("idle_cracked")
		return
	if c.has("model"):
		var mn := _mirror(c)
		if mn:
			add_child(mn)
			_stones[id] = mn
			return
	var r := float(c["radius"])
	var k := r / 1.2
	var node: Node3D = MapBuilder.prop_model("avalanche_stone", Vector3(2.4, 2.56, 2.4) * k)
	var y := 0.0
	if node == null:                         # sem o modelo: esfera achatada cinza
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = r
		sm.height = r * 1.4
		sm.radial_segments = 7
		sm.rings = 4
		mi.mesh = sm
		mi.material_override = _rock_mat
		node = mi
		y = r * 0.45
	var p: Vector3 = c["pos"]
	node.position = Vector3(p.x, y, p.z)
	node.rotation.y = float(id) * 1.7
	add_child(node)
	_stones[id] = node

## Espelho de Pé (Olhar Que Julga, Condessa): o GLB de monstro `c["model"]` em toon (como os props), virado para o dono
## da cobertura; toca `idle` e, quando a sim marca `cracked`, `crack` e depois `idle_cracked` (_stone). null = sem o modelo.
func _mirror(c: Dictionary) -> Node3D:
	var path := "res://assets/models/%s.glb" % str(c["model"])
	if not ResourceLoader.exists(path):
		return null
	var inst: Node3D = (load(path) as PackedScene).instantiate()
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		for i in range(m.get_surface_override_material_count()):
			var base := m.get_active_material(i)
			var col: Color = base.albedo_color if base is BaseMaterial3D else Color(0.85, 0.88, 0.95)
			var emission: float = base.emission_energy_multiplier if (base is BaseMaterial3D and base.emission_enabled) else 0.0
			m.set_surface_override_material(i, Materials.toon(col, true, minf(emission, 2.0)))
	var holder := Node3D.new()
	holder.add_child(inst)
	holder.scale = Vector3.ONE * MIRROR_SCALE
	var p: Vector3 = c["pos"]
	holder.position = Vector3(p.x, 0.0, p.z)
	var owner: SimEntity = Sim.entities.get(int(c["owner"]))
	if owner:
		holder.rotation.y = atan2(owner.position.x - p.x, owner.position.z - p.z)
	var aps := inst.find_children("*", "AnimationPlayer", true, false)
	var ap: AnimationPlayer = aps[0] if not aps.is_empty() else null
	if ap:
		for a in ["idle", "idle_cracked"]:
			if ap.has_animation(a):
				ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR     # glTF chega sem laço (recurso compartilhado)
		if ap.has_animation("idle"):
			ap.play("idle")
	_mirror_ap[int(c["id"])] = ap
	return holder

## Poça de lava do Kragmar: prop_kragmar_lavapool (lava ~2,2 m de raio na escala 1, borda 2,5 m), lava com o material de
## fogo (convenção glow_lava do MapBuilder). Nos 2 s finais afunda. false = sem o modelo (desenha o disco).
func _lava_pool(h: Dictionary, now: float) -> bool:
	var id := int(h["id"])
	_pool_seen[id] = true
	if not _pools.has(id):
		var holder: Node3D = MapBuilder.prop_model("kragmar_lavapool", Vector3.ONE)
		if holder != null and holder.get_child_count() == 0:
			holder.free()                    # modelo vazio: vale como sem modelo (desenha o disco, sem nó solto)
			holder = null
		if holder != null:
			var inst := holder.get_child(0) as Node3D
			inst.scale = Vector3.ONE * (float(h["radius"]) / 2.2)
			for mi in inst.find_children("*", "MeshInstance3D", true, false):
				var mm := mi as MeshInstance3D
				mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				for i in range(mm.mesh.get_surface_count()):
					var src := mm.mesh.surface_get_material(i)
					if src != null and src.resource_name.begins_with("glow_lava"):
						var col: Color = (src as BaseMaterial3D).albedo_color if src is BaseMaterial3D else Color(1.0, 0.45, 0.1)
						mm.set_surface_override_material(i, Materials.fire(col.srgb_to_linear()))
			var p: Vector3 = h["pos"]
			holder.position = Vector3(p.x, 0.0, p.z)
			holder.rotation.y = float(id) * 2.3
			add_child(holder)
		_pools[id] = holder
	var node: Node3D = _pools[id]
	if node == null:
		return false
	var left := float(h.get("until", now + 99.0)) - now
	node.position.y = -0.08 * (1.0 - clampf(left / 2.0, 0.0, 1.0))
	return true

# --- chefes: canal, Muralha, preparo da Avalanche, Têmpera ---

func _boss(e: SimEntity, m: Dictionary, now: float) -> void:
	var p := e.position
	_votive(e, now)
	if e.sig.has("decoys"):                          # Sombras Gêmeas: só o verdadeiro tem sombra (reforço para chão escuro de masmorra)
		_disc(p, e.radius * 1.5, Color(0.0, 0.0, 0.0, 0.6), 0.04)
		_disc(p, e.radius * 1.05, Color(0.0, 0.0, 0.0, 0.35), 0.045)
	var temper := e.buff_stacks(BossSignatures.TEMPER_BUFF)
	if temper > 0:                                   # Têmpera: anel em brasa nos pés que fecha com os acúmulos + brasas sobre a cabeça
		var r0 := e.radius + 0.5
		_ring(p, r0, r0 + 0.35, Color(0.2, 0.06, 0.02, 0.55), 0.07)
		_ring(p, r0, r0 + 0.35, Color(1.0, 0.45, 0.08, 0.95), 0.075, 0.0, TAU * float(temper) / float(Balance.KRAGMAR_TEMPER_MAX))
		var ty := 2.3 * e.monster_def.scale + 0.3
		for i in range(temper):
			var off := (float(i) - (temper - 1) * 0.5) * 0.45
			_disc(p + Vector3(off, 0, 0), 0.17, Color(1.0, 0.5 + 0.08 * i, 0.1, 1.0), ty)
	if e.sig.has("channel"):
		var dr := _prop("dr_%d" % e.id, "grukk_wardrum", true)       # Rufar da Turba: tambor plantado ao lado do Grukk enquanto o canal dura
		if dr and not dr.has_meta("planted"):
			dr.set_meta("planted", true)
			var f0 := e.forward()
			var side := Vector3(-f0.z, 0, f0.x)
			dr.position = Vector3(p.x, 0.0, p.z) + side * (e.radius + Balance.GRUKK_DRUM_GAP)
			dr.rotation.y = e.facing
		var k := BossSignatures.channel_progress(Sim, e)
		var r := e.radius + 1.6
		_ring(p, r, r + 0.45, Color(0.15, 0.08, 0.05, 0.6), 0.07)
		_ring(p, r, r + 0.45, Color(1.0, 0.35 + 0.4 * k, 0.1, 0.95), 0.075, 0.0, TAU * k)
	if e.sig.has("wall") and Balance.GHAR_SIDE_SHIELDS:              # Muralha: os escudos dos lados (o da frente é o do braço do modelo)
		var sw := _prop("sw_%d" % e.id, "ghar_shieldwall", true)
		if sw:
			sw.position = Vector3(p.x, 0.0, p.z)
			sw.rotation.y = e.facing
			sw.scale = Vector3.ONE * Balance.GHAR_SHIELDWALL_SCALE
	if e.sig.has("wall"):
		var f := e.forward()
		var half := deg_to_rad(Balance.GHAR_WALL_ARC_DEG * 0.5)
		var a := atan2(f.x, f.z)
		_ring(p, e.radius + 0.2, e.radius + 4.0, AMBER, 0.06, a - half, a + half)
		_ring(p, e.radius + 3.75, e.radius + 4.0, Color(1.0, 0.75, 0.25, 0.9), 0.065, a - half, a + half)
		var fury := int(e.sig["wall"]["fury"])
		var y := 2.3 * e.monster_def.scale + 0.3
		for i in range(mini(fury, 12)):
			var off := (float(i) - (mini(fury, 12) - 1) * 0.5) * 0.45
			_disc(p + Vector3(off, 0, 0), 0.17, Color(1.0, 0.45, 0.1, 1.0), y)
	if e.current_skill != null and e.skill_phase == "startup" and e.current_skill.effects.has("avalanche"):
		var rr := float((e.current_skill.effects["avalanche"] as Dictionary).get("radius", 18.0))
		_ring(p, rr - 0.3, rr, _rim, 0.06)
		_ring(p, 0.0, rr, _k(Color(RED, 0.10), AccessSettings.Mech.DAMAGE), 0.05)
		_pat.circle(AccessSettings.Mech.DAMAGE, p, rr, _rim, _k(Color(RED_SOLID, 0.5), AccessSettings.Mech.DAMAGE), PAT_Y, 0.0, 0.0, TAU, BossSignatures.covers_of(m, e.id).is_empty())     # com abrigo: sem listras (o setor seguro fica limpo)
		for c in BossSignatures.covers_of(m, e.id):
			var cp: Vector3 = c["pos"]
			var d := Vector2(cp.x - p.x, cp.z - p.z)
			var dl := d.length()
			if dl <= float(c["radius"]) or dl >= rr:
				continue
			var mid := atan2(d.x, d.y)
			var half := asin(clampf(float(c["radius"]) / dl, 0.0, 1.0))
			_ring(p, dl, rr, _k(SAFE, AccessSettings.Mech.SAFE), 0.065, mid - half, mid + half)
			_pat.circle(AccessSettings.Mech.SAFE, p, rr, FOAM, FOAM, PAT_Y + 0.004, dl, mid - half, mid + half)

## Ato V: Bandeira Faminta (raio de alimentar do Hargo: aro de bronze TRACEJADO + o símbolo da bandeira em volta, nem dano
## nem seguro, §4.3/§15 #13) e os Braseiros da Aliança do Campeão (frio = chão seguro), só com o chefe em luta.
func _votive(e: SimEntity, now: float) -> void:
	if e.aggro_target < 0:
		return
	var cfg: Dictionary = Balance.TRIBUTE_FEED.get(e.monster_def.id, {})
	if not cfg.is_empty() and not cfg.get("reap", false):
		var r := float(e.sig.get("feed_r", Balance.TRIBUTE_FEED_RADIUS))
		var n := 28
		for i in range(n):
			if i % 2 == 1:
				continue
			var a0 := TAU * i / n + now * 0.15
			_ring(e.position, r - 0.22, r, BRONZE, 0.064, a0, a0 + TAU / n)
		for k in range(6):                         # bandeirinha: mastro + pano triangular
			var a := TAU * k / 6.0 + now * 0.15
			var c := e.position + Vector3(sin(a), 0, cos(a)) * (r + 0.6)
			var out := Vector3(sin(a), 0, cos(a))
			var side := Vector3(-out.z, 0, out.x)
			_strip(c - out * 0.35, out, 0.7, 0.08, BRONZE, 0.066)
			_tri(Vector3(c.x, 0.066, c.z) + out * 0.35, Vector3(c.x, 0.066, c.z) + out * 0.1, Vector3(c.x, 0.066, c.z) + out * 0.22 + side * 0.4, BRONZE_DIM)
	if not e.monster_def.tribute_arena.has("braziers"):
		return
	var safe := AccessSettings.Mech.SAFE
	for b in TributeSystem.brazier_points(e):
		var bp: Vector3 = b
		_disc(bp, Balance.TRIBUTE_BRAZIER_R, _k(Color(SAFE, 0.22), safe), 0.06)
		_ring(bp, Balance.TRIBUTE_BRAZIER_R - 0.25, Balance.TRIBUTE_BRAZIER_R, FOAM, 0.065)
		_pat.circle(safe, bp, Balance.TRIBUTE_BRAZIER_R - 0.4, FOAM, FOAM, PAT_Y + 0.004)
	for k in range(int(ceilf(e.tribute_arena / 10.0))):     # medidor de arena: brasas sobre a cabeça (10 por brasa)
		var off := (float(k) - (ceilf(e.tribute_arena / 10.0) - 1.0) * 0.5) * 0.4
		_disc(e.position + Vector3(off, 0, 0), 0.15, Color(1.0, 0.55, 0.2, 1.0), 2.3 * e.monster_def.scale + 0.3)

## Maré de Escória (Fundidora): a escória fecha da borda (brasa/ferrugem com crosta de latão por cima, área fraca
## em carmim desde o começo + borda creme na frente da maré = gramática de dano); as bigornas são pedra fria com
## borda fria e o prop_anvil no meio. Só quads do quadro (ImmediateMesh) + 1 prop por bigorna.
func _slag_tide(h: Dictionary, p: Vector3, c: Vector3, rr: float, t: float, now: float) -> void:
	var dmg := AccessSettings.Mech.DAMAGE
	var r := float(h["radius"])
	if int(h["group"]) == int(h["id"]):              # o anel de escória sai uma vez por maré (a 1ª ilha do grupo)
		var front := rr * (1.0 - t * 0.98)
		_ring(c, 0.0, rr, _k(Color(RED, FxManager.DANGER_BASE_A * 0.7), dmg), 0.048)     # área fraca: toda a arena vai ser pega
		_ring(c, front, rr, _k(SLAG, dmg), 0.05)
		for i in range(SLAG_CRUST_N):                  # lascas de crosta boiando devagar na escória
			var a := TAU * i / SLAG_CRUST_N + now * 0.08 + float(i % 3) * 0.2
			var rad := lerpf(front, rr, 0.12 + 0.8 * fposmod(i * 0.618, 1.0))
			if rad - front < 0.6:
				continue
			var arc := 1.4 / maxf(rad, 1.0)              # placa de ~1,4 m em qualquer raio
			var w := 0.12 / maxf(rad, 1.0)               # fenda acesa de ~0,12 m em volta
			_ring(c, rad - 0.36, rad + 0.36, SLAG_GLOW, 0.053, a - w, a + arc + w)
			_ring(c, rad - 0.24, rad + 0.24, SLAG_CRUST, 0.054, a, a + arc)
		_ring(c, maxf(0.0, front - 0.22), front, _rim, 0.056)                       # frente da maré: borda creme que pulsa
		_ring(c, rr - 0.25, rr, _rim, 0.056)
		_pat.circle(dmg, c, rr, _rim, Color(_k(RED, dmg), 0.6), PAT_Y, front)
	_disc(p, r, _k(ANVIL_STONE, AccessSettings.Mech.SAFE), 0.08)
	_ring(p, r - 0.3, r, _k(SAFE_RIM, AccessSettings.Mech.SAFE), 0.085)
	_pat.circle(AccessSettings.Mech.SAFE, p, r - 0.5, FOAM, FOAM, PAT_Y + 0.004)
	var anv := _prop("anv_%d" % int(h["id"]), "anvil", true)
	if anv:
		anv.position = Vector3(p.x, 0.0, p.z)
		anv.rotation.y = float(int(h["id"]) % 4) * 0.8
		anv.scale = Vector3.ONE * ANVIL_SCALE

## Moldura de dano das marés com visual próprio: carmim fraco em toda a arena desde o começo, a faixa `band` que fecha
## da borda até `front`, borda creme que pulsa na frente e na borda de fora, padrão do contraste. Devolve a frente.
func _tide_frame(c: Vector3, rr: float, t: float, band: Color) -> float:
	var dmg := AccessSettings.Mech.DAMAGE
	var front := rr * (1.0 - t * 0.98)
	_ring(c, 0.0, rr, _k(Color(RED, FxManager.DANGER_BASE_A * 0.7), dmg), 0.048)
	_ring(c, front, rr, _k(band, dmg), 0.05)
	_ring(c, maxf(0.0, front - 0.22), front, _rim, 0.056)
	_ring(c, rr - 0.25, rr, _rim, 0.056)
	_pat.circle(dmg, c, rr, _rim, Color(_k(RED, dmg), 0.6), PAT_Y, front)
	return front

## Ilha segura comum: disco + aro + padrão SAFE do contraste.
func _island_base(p: Vector3, r: float, fill: Color, rim: Color) -> void:
	_disc(p, r, _k(fill, AccessSettings.Mech.SAFE), 0.08)
	_ring(p, r - 0.3, r, _k(rim, AccessSettings.Mech.SAFE), 0.085)
	_pat.circle(AccessSettings.Mech.SAFE, p, r - 0.5, FOAM, FOAM, PAT_Y + 0.004)

## Maré Ácida (Válvula-Mor, Ato IV): ácido oliva da cisterna com bolhas que incham e estouram (anel); as ilhas são
## placas de quitina em gomos (juntas escuras), sem prop. Só quads do quadro.
func _acid_tide(h: Dictionary, p: Vector3, c: Vector3, rr: float, t: float, now: float) -> void:
	var r := float(h["radius"])
	if int(h["group"]) == int(h["id"]):
		var front := _tide_frame(c, rr, t, ACID)
		for i in range(ACID_BUBBLE_N):
			var ph := fposmod(now * 0.7 + i * 0.37, 1.0)     # vida da bolha: incha e estoura
			var a := TAU * fposmod(i * 0.618 + floorf(now * 0.7 + i * 0.37) * 0.29, 1.0)
			var rad := lerpf(front, rr, 0.1 + 0.85 * fposmod(i * 0.414 + floorf(now * 0.7 + i * 0.37) * 0.17, 1.0))
			if rad - front < 0.5:
				continue
			var q := c + Vector3(sin(a), 0, cos(a)) * rad
			var br := 0.12 + 0.3 * ph
			if ph < 0.85:
				_disc(q, br, ACID_BUBBLE, 0.053)
			else:
				_ring(q, br, br + 0.08, ACID_BUBBLE, 0.053)
	_island_base(p, r, CHITIN, CHITIN)
	var rot := float(int(h["id"]) % 5) * 0.4
	for i in range(CHITIN_PLATES):                       # juntas das placas: raios + aro de dentro
		var a := rot + TAU * i / CHITIN_PLATES
		_strip(Vector3(p.x, 0, p.z) + Vector3(sin(a), 0, cos(a)) * (r * 0.38), Vector3(sin(a), 0, cos(a)), r * 0.62 - 0.3, 0.1, CHITIN_SEAM, 0.082)
	_ring(p, r * 0.34, r * 0.38 + 0.05, CHITIN_SEAM, 0.082)

## Palco Seguro (Vessaline, Ato III): a plateia de veludo vinho fecha, com pregas de cortina; as ilhas são tablados de
## madeira clara (tábuas) sob um holofote frio (halo e aro frios). Sem prop.
func _stage_tide(h: Dictionary, p: Vector3, c: Vector3, rr: float, t: float, _now: float) -> void:
	var r := float(h["radius"])
	if int(h["group"]) == int(h["id"]):
		var front := _tide_frame(c, rr, t, VELVET)
		for i in range(VELVET_FOLDS):                    # pregas: cunhas escuras alternadas, do pé da cortina à borda
			var a := TAU * i / VELVET_FOLDS
			_ring(c, front + 0.3, rr - 0.3, VELVET_FOLD, 0.052, a, a + TAU / VELVET_FOLDS * 0.4)
	_ring(p, r, r + 0.6, _k(Color(SPOT_RIM, 0.28), AccessSettings.Mech.SAFE), 0.078)     # halo do holofote
	_island_base(p, r, STAGE_BOARD, SPOT_RIM)
	var dir := Vector3(sin(0.6), 0, cos(0.6))            # tábuas paralelas (todas as ilhas no mesmo sentido: um palco só)
	var side := Vector3(-dir.z, 0, dir.x)
	var x := -r + 0.9
	while x < r - 0.6:
		var half := sqrt(maxf(0.0, (r - 0.35) * (r - 0.35) - x * x))
		_strip(Vector3(p.x, 0, p.z) + side * x - dir * half, dir, half * 2.0, 0.06, STAGE_SEAM, 0.082)
		x += 0.75

## Maré de Perfume (Eco de Amarante, Ato III): névoa rosa-poeira com volutas que giram devagar; as ilhas são mármore
## claro com veios e aro de espelho frio. Sem prop.
func _perfume_tide(h: Dictionary, p: Vector3, c: Vector3, rr: float, t: float, now: float) -> void:
	var r := float(h["radius"])
	if int(h["group"]) == int(h["id"]):
		var front := _tide_frame(c, rr, t, PERFUME)
		for i in range(PERFUME_WISPS):                   # voluta: três arcos que se afinam e se afastam (espiral)
			var a := TAU * i / PERFUME_WISPS + now * (0.12 if i % 2 == 0 else -0.08)
			var rad := lerpf(front, rr, 0.25 + 0.6 * fposmod(i * 0.618, 1.0))
			if rad - front < 1.0:
				continue
			for k in range(3):
				var rk := rad + 0.35 * k
				var w := 0.2 - 0.05 * k
				var a0 := a + 0.8 * k / maxf(rk, 1.0)
				_ring(c, rk - w, rk + w, PERFUME_WISP, 0.053, a0, a0 + 3.4 / maxf(rk, 1.0))
	_island_base(p, r, MARBLE, MIRROR_RIM)
	var vs := float(int(h["id"]) % 7)
	for i in range(3):                                   # veios: cordas tortas em dois trechos
		var a := vs * 0.9 + i * 1.1
		var d := Vector3(sin(a), 0, cos(a))
		var off := Vector3(-d.z, 0, d.x) * (r * (0.45 * (i - 1)))
		var start := Vector3(p.x, 0, p.z) + off - d * (r * 0.7)
		var bend := Vector3(sin(a + 0.35), 0, cos(a + 0.35))
		_strip(start, d, r * 0.7, 0.05, MARBLE_VEIN, 0.082)
		_strip(start + d * (r * 0.7), bend, r * 0.55, 0.04, MARBLE_VEIN, 0.082)

## Clarão das Lanternas (Gamo de Porcelana): o escuro (tinta noturna) fecha da borda; as ilhas são poças de luz creme
## com raios suaves em volta da lanterna de papel caída (desenhada em quads, sem prop).
func _lantern_tide(h: Dictionary, p: Vector3, c: Vector3, rr: float, t: float, now: float) -> void:
	var r := float(h["radius"])
	if int(h["group"]) == int(h["id"]):
		_tide_frame(c, rr, t, NIGHT)
	_island_base(p, r, LANTERN_LIGHT, LANTERN_RIM)
	var flick := 0.85 + 0.15 * sin(now * 9.0 + float(h["id"]))
	for i in range(8):                                   # raios de luz saindo da lanterna (cunhas claras)
		var a := TAU * i / 8.0 + float(int(h["id"]) % 3) * 0.3
		_ring(p, 0.5, (r - 0.4) * flick, Color(LANTERN_RAY, LANTERN_RAY.a * flick), 0.082, a, a + 0.18)
	# a lanterna de papel tombada (de lado, vista de cima): corpo em gomos com aros escuros e tampas nas pontas
	var la := float(int(h["id"]) % 4) * 0.8
	var ld := Vector3(sin(la), 0, cos(la))
	var lc := Vector3(p.x, 0, p.z)
	var k := LANTERN_SIZE
	for i in range(5):                                   # gomos: mais largos no meio (barril)
		var u := (float(i) - 2.0) * 0.26 * k
		var w := (0.86 - 0.1 * absf(float(i) - 2.0) * absf(float(i) - 2.0)) * k
		_strip(lc + ld * (u - 0.13 * k), ld, 0.26 * k, w, LANTERN_PAPER, 0.086)
		_strip(lc + ld * (u + 0.11 * k), ld, 0.04 * k, w, LANTERN_FRAME, 0.087)
	for sgn in [-1.0, 1.0]:                              # tampas escuras
		_strip(lc + ld * ((sgn * 0.65 - 0.06) * k), ld, 0.12 * k, 0.5 * k, LANTERN_FRAME, 0.087)

# --- modelos das assinaturas (dressing: o aviso colorido continua sendo a leitura do perigo) ---

## Modelo prop_<kind> no tamanho do Blender (MapBuilder.prop_model: toon + contorno), brilho glow_* como no mapa
## (glow_lava/glow_brasa = fogo, outros glow_ = brilho), sem sombra salvo `shadow`; `alpha` > 0 = translúcido (fumaça).
## Superfícies `tint` ficam no meta "tint" ([MeshInstance3D, índice]) para a cor mudar depois.
func _sig_model(kind: String, shadow: bool = false, alpha: float = 0.0) -> Node3D:
	var holder: Node3D = MapBuilder.prop_model(kind, Vector3.ONE)
	if holder == null:
		return null
	if holder.get_child_count() > 0 and holder.get_child(0) is Node3D:
		(holder.get_child(0) as Node3D).scale = Vector3.ONE
	var tints: Array = []
	for mi in holder.find_children("*", "MeshInstance3D", true, false):
		var mm := mi as MeshInstance3D
		if not shadow:
			mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in range(mm.mesh.get_surface_count()):
			var src := mm.mesh.surface_get_material(i)
			var nm := src.resource_name if src else ""
			var col: Color = (src as BaseMaterial3D).albedo_color if src is BaseMaterial3D else Color(0.8, 0.8, 0.8)
			if nm.begins_with("glow_lava") or nm.begins_with("glow_brasa"):
				mm.set_surface_override_material(i, Materials.fire(col.srgb_to_linear()))
			elif nm.begins_with("glow_"):
				mm.set_surface_override_material(i, Materials.glow(col.srgb_to_linear(), 1.5))
			elif alpha > 0.0:
				var c := col.srgb_to_linear()
				mm.set_surface_override_material(i, Materials.flat(Color(c.r, c.g, c.b, alpha), true))
			elif nm == "tint":
				tints.append([mm, i])
	holder.set_meta("tint", tints)
	return holder

## Modelo de assinatura por chave (criado na 1ª vez, solto quando a chave some do quadro). null = sem o .glb.
func _prop(key: String, kind: String, shadow: bool = false, alpha: float = 0.0) -> Node3D:
	_props_seen[key] = true
	if not _props.has(key):
		var n := _sig_model(kind, shadow, alpha)
		if n:
			add_child(n)
		_props[key] = n
	return _props[key]

## Estouro da Matilha: prop_ulgra_stampede (faixa 3 × 10 m, galope +Z) ladrilhado ao longo da faixa; divisas `tint`
## quentes na próxima faixa a cair (ordem), apagadas nas outras.
func _stampede(h: Dictionary, p: Vector3, dir: Vector3, ln: float, w: float, hot: bool) -> void:
	var n := maxi(1, roundi(ln / 10.0))
	var seg := ln / n
	if _tint_hot == null:
		_tint_hot = Materials.toon(Color(1.0, 0.38, 0.12), true, 1.2)
		_tint_cold = Materials.toon(Color(0.42, 0.36, 0.32))
	for i in range(n):
		var node := _prop("ln_%d_%d" % [int(h["id"]), i], "ulgra_stampede")
		if node == null:
			return
		var c := p + dir * (seg * (i + 0.5))
		node.position = Vector3(c.x, Balance.ULGRA_LANE_SINK, c.z)
		node.rotation.y = atan2(dir.x, dir.z)
		node.scale = Vector3(w / 3.12, 1.0, seg / 10.0)
		for t in node.get_meta("tint", []):
			(t[0] as MeshInstance3D).set_surface_override_material(int(t[1]), _tint_hot if hot else _tint_cold)

## Ondas da Montanha: lascas (prop_gorbash_shockshard, 1,2 m, para fora = +Z) em MultiMesh no meio do anel aceso,
## subindo do chão enquanto o aviso enche (t 0 -> 1).
func _shards(h: Dictionary, p: Vector3, t: float) -> void:
	var key := "rg_%d" % int(h["id"])
	_props_seen[key] = true
	if not _props.has(key):
		var node: MultiMeshInstance3D = null
		var mesh := _shard()
		if mesh != null:
			var mid := (float(h["inner"]) + float(h["radius"])) * 0.5
			var cnt := maxi(6, int(TAU * mid / 1.25))
			var k := clampf((float(h["radius"]) - float(h["inner"])) / 1.6, 0.8, 1.4)
			var mmesh := MultiMesh.new()
			mmesh.transform_format = MultiMesh.TRANSFORM_3D
			mmesh.mesh = mesh
			mmesh.instance_count = cnt
			for i in range(cnt):
				var a := TAU * (i + 0.5) / cnt
				var b := Basis(Vector3.UP, a).scaled(Vector3(k, k * (0.8 + 0.4 * float((i * 7) % 5) / 4.0), k))
				mmesh.set_instance_transform(i, Transform3D(b, Vector3(sin(a), 0, cos(a)) * mid))
			node = MultiMeshInstance3D.new()
			node.multimesh = mmesh
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.position = Vector3(p.x, 0.0, p.z)
			add_child(node)
		_props[key] = node
	var mm: Node3D = _props[key]
	if mm:
		mm.position.y = lerpf(-0.75, 0.0, clampf(t * 1.15, 0.0, 1.0))

func _shard() -> Mesh:
	if _shard_mesh == null:
		var holder := _sig_model("gorbash_shockshard")
		if holder == null:
			return null
		var src := holder.find_children("*", "MeshInstance3D", true, false)
		if not src.is_empty():
			var mi := src[0] as MeshInstance3D
			var mesh := mi.mesh.duplicate() as Mesh
			for i in range(mesh.get_surface_count()):
				var mat := mi.get_surface_override_material(i)
				var src_mat := mi.mesh.surface_get_material(i)
				if src_mat != null and src_mat.resource_name.begins_with("glow_"):     # runas verdes do .glb -> perigo (verde = seguro/cura)
					mat = Materials.glow(SHARD_GLOW.srgb_to_linear(), 1.5)
				if mat != null:
					mesh.surface_set_material(i, mat)
			_shard_mesh = mesh
		holder.free()
	return _shard_mesh
