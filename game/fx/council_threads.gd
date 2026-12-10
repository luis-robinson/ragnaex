class_name CouncilThreads
extends MeshInstance3D
## Laço do Conselho (R1 Coração da Fenda, M5, R-N1; GDD fim-de-jogo-60-masmorras-raides §5.4; só apresentação, só lê a sim):
## um fio DOURADO fino entre dois membros do conselho enquanto o buff `council_link` está ativo (CouncilSystem.update põe
## `link` = id do membro perto). Dourado = "dividir/separar" na gramática de perigo (nunca o carmim do dano): o fio diz
## "estes dois estão ligados, afaste-os". Mesmo molde do EloThreads: UMA ImmediateMesh refeita por quadro (1 draw call),
## sem nó por fio, sem sombra, sem alocação por quadro além do array reusado. Uma conta clara corre e volta no fio.
## Criado pelo main só em mapa com chefe de conselho (has_council); null nos outros.

const MAX_THREADS := 6                # 3 membros = no máximo 3 pares; folga para dois conselhos no mesmo mapa
const SEGS := 10                      # trechos por fio
const WIDTH := 0.05                   # m: meia-largura da fita (virada para a câmera)
const SAG := 0.25                     # m que o meio desce por 10 m de comprimento (teto 0,5): o fio fica quase esticado
const LIFT := 0.6                     # × altura do modelo: de onde o fio sai (peito)
const GOLD := Color(0.86, 0.66, 0.24, 0.62)       # ouro fosco (BossSigView.GOLD_RIM é o aviso de dividir no chão; o fio é mais baixo)
const GOLD_LIT := Color(1.0, 0.88, 0.5, 0.92)     # conta que corre
const BEAD := 0.16                    # fração do fio que a conta ocupa
const BEAD_PERIOD_S := 1.6            # s de uma ida da conta (vai e volta: o laço "pulsa" entre os dois)

var map_id := ""
var main: Node = null                 # main (views para a posição suavizada e a altura; câmera)
var threads := 0                      # fios desenhados no último quadro (testes/medida)
var _im := ImmediateMesh.new()
var _ends := PackedVector3Array()     # pares (membro, membro) do quadro, reusado
var _ids := PackedInt64Array()        # pares de ids já postos no quadro (sem fio duplo), reusado

## O mapa tem chefe de conselho (MonsterDef.council) em algum spawner?
static func has_council(def: MapDef) -> bool:
	if def == null:
		return false
	var mods := MapsCatalog.rift_boss_mods(def.id)
	for sp in def.spawners:
		var md: MonsterDef = GameData.monsters.get(str(sp.get("monster_id", "")))
		if md != null and md.council != "" and can_link(md, mods):
			return true
	return false

## O conselho pode ganhar o Laço (council_link)? Do MonsterDef ou do heroic_set da masmorra/raide. O R2 (Três Vozes,
## decisão P3 a) não tem Laço: sem fio, sem nó no mapa.
static func can_link(md: MonsterDef, mods: Dictionary) -> bool:
	if md.council_link:
		return true
	var hs: Dictionary = (mods.get(md.id, {}) as Dictionary).get("heroic_set", {})
	return bool(hs.get("council_link", false))

static func create(id: String, main_node: Node) -> CouncilThreads:
	if not has_council(GameData.maps.get(id)):
		return null
	var t := CouncilThreads.new()
	t.name = "CouncilThreads"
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
	extra_cull_margin = 16384.0       # malha refeita no mundo: nunca some por AABB velha

func _process(_delta: float) -> void:
	var m: Dictionary = Sim.maps.get(map_id, {})
	var eye := Vector3.INF
	if main != null and main.get("camera") != null:
		var rig: CameraRig = main.camera
		if rig.cam != null:
			eye = rig.cam.global_position
	collect(m, Sim.entities, _ends, _ids, _views())
	if eye == Vector3.INF:
		eye = (Sim.player.position if Sim.player != null else Vector3.ZERO) + Vector3(0, 20, 15)
	draw(eye)

func _views() -> Dictionary:
	return main.views if main != null and main.get("views") != null else {}

## Pares de membros ligados (buff council_link com `link` vivo no mesmo mapa) do mapa `m` (`ents` = Sim.entities), no máximo
## MAX_THREADS, em `out` (limpo antes; pontos na altura do peito). `ids` = rascunho reusado (pares já postos: A-B e B-A = um fio).
## `views` = EntityView por id ({} = posição da sim). Devolve quantos fios. Ex.: Heroica, Cerimônias e Bailarino a 6 m = 1.
static func collect(m: Dictionary, ents: Dictionary, out: PackedVector3Array, ids: PackedInt64Array, views: Dictionary) -> int:
	out.clear()
	ids.clear()
	if m.is_empty():
		return 0
	var n := 0
	for e: SimEntity in m["entities"]:
		if n >= MAX_THREADS:
			break
		if e.kind != SimEntity.Kind.MONSTER or e.buffs.is_empty() or not e.is_alive() or e.monster_def == null or e.monster_def.council == "":
			continue
		var to := -1
		for b in e.buffs:
			if b.get("id") == CouncilSystem.LINK_BUFF and b.has("link"):
				to = int(b["link"])
				break
		if to < 0:
			continue
		var o: SimEntity = ents.get(to)
		if o == null or not o.is_alive() or o.map_id != e.map_id:
			continue
		var lo := mini(e.id, to)
		var hi := maxi(e.id, to)
		var dup := false
		for i in range(0, ids.size(), 2):
			if ids[i] == lo and ids[i + 1] == hi:
				dup = true
				break
		if dup:
			continue
		ids.append(lo)
		ids.append(hi)
		out.append(_point(e, views))
		out.append(_point(o, views))
		n += 1
	return n

static func _point(e: SimEntity, views: Dictionary) -> Vector3:
	var v: EntityView = views.get(e.id)
	if v != null and v.visible:
		return v.position + Vector3(0, v._status_head() * LIFT, 0)
	return e.position + Vector3(0, 1.4 * maxf(0.6, e.radius), 0)

## Refaz a malha com os pares de _ends: uma fita por fio, virada para `eye`.
func draw(eye: Vector3) -> void:
	_im.clear_surfaces()
	threads = _ends.size() / 2
	if threads == 0:
		return
	var ph := fmod(Time.get_ticks_msec() * 0.001, CreepView.TIME_ROLLOVER_S) / BEAD_PERIOD_S
	var bead := 1.0 - absf(fmod(ph, 2.0) - 1.0)          # vai e volta (0 -> 1 -> 0)
	_im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in threads:
		var a := _ends[i * 2]
		var b := _ends[i * 2 + 1]
		var ln := a.distance_to(b)
		if ln < 0.3:
			continue
		var sag := minf(0.5, SAG * ln / 10.0)
		var dir := (a - b) / ln
		var prev := b
		var prev_side := Vector3.ZERO
		for k in range(SEGS + 1):
			var u := float(k) / SEGS
			var p := b.lerp(a, u) - Vector3(0, sag * 4.0 * u * (1.0 - u), 0)
			var side := dir.cross(eye - p).normalized() * WIDTH
			if k > 0:
				var c0 := _col(float(k - 1) / SEGS, bead)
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
	return GOLD.lerp(GOLD_LIT, clampf(1.0 - absf(u - bead) / BEAD, 0.0, 1.0))
