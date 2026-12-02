class_name EloThreads
extends MeshInstance3D
## Fio do elo (GDD ato4-enxame-50-55 §7.4 e §11.2; só apresentação, só lê a sim): um fio âmbar fosco e fino de cada monstro
## com o buff `elo` (AuraSystem.mob_aura põe `aura_from` = id da sinapse) até a sinapse dele. Uma ImmediateMesh refeita a cada
## quadro = 1 draw call para todos os fios do mapa; sem nó por fio, sem sombra. Só os fios a até RANGE_M m do alvo da câmera
## e no máximo MAX_THREADS (os mais perto primeiro não precisa: a ordem de m["entities"] é estável e o teto quase nunca chega).
## O fio cai um pouco no meio (pendurado) e uma conta clara corre da sinapse para o monstro na batida das veias
## (CreepView.PULSE_PERIOD_S): só valor, sem trocar o tom (o âmbar fica longe do vermelho-laranja de dano, §4.4).
## Criado pelo main por mapa que tem monstro com aura de elo (has_links); null nos outros.

const RANGE_M := 30.0                 # m do alvo da câmera (o jogador) até o meio do fio
const MAX_THREADS := 24               # teto por quadro (§11.2)
const SEGS := 8                       # trechos por fio (a curva do fio pendurado)
const WIDTH := 0.04                   # m: meia-largura da fita (virada para a câmera)
const SAG := 0.35                     # m que o meio do fio desce por 10 m de comprimento (teto 0,6)
const LIFT := 0.55                    # × altura do modelo: de onde o fio sai (peito, não pés)
const AMBER := Color(0.66, 0.5, 0.28, 0.6)       # âmbar fosco (BuffLooks "elo" é mais claro: as motas brilham, o fio não)
const AMBER_LIT := Color(0.88, 0.72, 0.45, 0.8)  # conta da batida
const BEAD := 0.18                    # fração do fio que a conta ocupa

var map_id := ""
var main: Node = null                 # main (views para a posição suavizada e a altura; câmera)
var threads := 0                      # fios desenhados no último quadro (testes/medida)
var _im := ImmediateMesh.new()
var _ends := PackedVector3Array()     # pares (monstro, sinapse) do quadro, reusado

## O mapa tem monstro que espalha o elo (aura de facção com id "elo" em Balance.MOB_AURAS)?
static func has_links(def: MapDef) -> bool:
	if def == null:
		return false
	for sp in def.spawners:
		var md: MonsterDef = GameData.monsters.get(str(sp.get("monster_id", "")))
		if md != null and md.aura != "" and str((Balance.MOB_AURAS.get(md.aura, {}) as Dictionary).get("id", "")) == "elo":
			return true
	return false

static func create(id: String, main_node: Node) -> EloThreads:
	if not has_links(GameData.maps.get(id)):
		return null
	var t := EloThreads.new()
	t.name = "EloThreads"
	t.map_id = id
	t.main = main_node
	return t

func _ready() -> void:
	mesh = _im
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.disable_fog = true
	material_override = mat
	extra_cull_margin = 16384.0       # a malha é refeita no mundo inteiro: nunca some por AABB velha

func _process(_delta: float) -> void:
	var m: Dictionary = Sim.maps.get(map_id, {})
	var center := Vector3.INF
	var cam_n: Node3D = null
	if main != null and main.get("camera") != null:
		var rig: CameraRig = main.camera
		if rig.target != null:
			center = rig.target.global_position
		cam_n = rig.cam
	elif Sim.player != null:
		center = Sim.player.position
	collect(m, Sim.entities, center, _ends, _views())
	draw(cam_n.global_position if cam_n != null else center + Vector3(0, 20, 15))

func _views() -> Dictionary:
	return main.views if main != null and main.get("views") != null else {}

## Pares (monstro, sinapse) do mapa `m` (`ents` = Sim.entities) a até RANGE_M m de `center` (INF = sem limite), no máximo MAX_THREADS, em `out`
## (limpo antes; pontos já na altura do peito). `views` = EntityView por id (posição suavizada e altura; {} = a da sim).
## Devolve quantos fios. Sem alocação além do array reusado.
static func collect(m: Dictionary, ents: Dictionary, center: Vector3, out: PackedVector3Array, views: Dictionary) -> int:
	out.clear()
	if m.is_empty():
		return 0
	var r2 := RANGE_M * RANGE_M
	var n := 0
	for e: SimEntity in m["entities"]:
		if n >= MAX_THREADS:
			break
		if e.kind != SimEntity.Kind.MONSTER or e.buffs.is_empty() or not e.is_alive() or not e.monster_def.creep_node.is_empty():
			continue                                         # nó da colmeia também recebe o elo (facção), mas não caça: sem fio
		var from_id := -1
		for b in e.buffs:
			if b.get("id") == "elo" and b.has("aura_from"):
				from_id = int(b["aura_from"])
				break
		if from_id < 0:
			continue
		var s: SimEntity = ents.get(from_id)
		if s == null or not s.is_alive() or s.map_id != e.map_id:
			continue
		var a := _point(e, views)
		var b := _point(s, views)
		if center != Vector3.INF:
			var mid := (a + b) * 0.5
			var dx := mid.x - center.x
			var dz := mid.z - center.z
			if dx * dx + dz * dz > r2:
				continue
		out.append(a)
		out.append(b)
		n += 1
	return n

static func _point(e: SimEntity, views: Dictionary) -> Vector3:
	var v: EntityView = views.get(e.id)
	if v != null and v.visible:
		return v.position + Vector3(0, v._status_head() * LIFT, 0)
	return e.position + Vector3(0, 1.2 * maxf(0.6, e.radius), 0)

## Refaz a malha com os pares de _ends: uma fita por fio, virada para `eye`.
func draw(eye: Vector3) -> void:
	_im.clear_surfaces()
	threads = _ends.size() / 2
	if threads == 0:
		return
	var ph := fmod(Time.get_ticks_msec() * 0.001, CreepView.TIME_ROLLOVER_S) / CreepView.PULSE_PERIOD_S
	var bead := fmod(ph, 1.0)                            # a conta corre da sinapse (b) para o monstro (a) a cada batida
	_im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in threads:
		var a := _ends[i * 2]
		var b := _ends[i * 2 + 1]
		var ln := a.distance_to(b)
		if ln < 0.3:
			continue
		var sag := minf(0.6, SAG * ln / 10.0)
		var prev := b
		var prev_side := Vector3.ZERO
		for k in range(SEGS + 1):
			var u := float(k) / SEGS                         # 0 = sinapse, 1 = monstro
			var p := b.lerp(a, u) - Vector3(0, sag * 4.0 * u * (1.0 - u), 0)
			var dir := (a - b) / ln
			var side := dir.cross(eye - p).normalized() * WIDTH
			if k > 0:
				var u0 := float(k - 1) / SEGS
				var c0 := _col(u0, bead)
				var c1 := _col(u, bead)
				_v(prev - prev_side, c0); _v(prev + prev_side, c0); _v(p + side, c1)
				_v(prev - prev_side, c0); _v(p + side, c1); _v(p - side, c1)
			prev = p
			prev_side = side
	_im.surface_end()

func _v(p: Vector3, c: Color) -> void:
	_im.surface_set_color(c)
	_im.surface_add_vertex(p)

static func _col(u: float, bead: float) -> Color:
	var d := absf(u - bead)
	return AMBER.lerp(AMBER_LIT, clampf(1.0 - d / BEAD, 0.0, 1.0))
