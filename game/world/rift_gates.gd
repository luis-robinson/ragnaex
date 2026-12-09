class_name RiftGates
extends Node3D
## Portas que fecham da masmorra grande do 60 (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §3.1/§3.4, M1), só apresentação.
## O GLB da Arena Eterna só tem os batentes de pedra (tools/blender/zones/dg60_dress.door_gate, lote "porta"); quem fecha o vão é a
## sim (colisores `rift_gate` do MapDef, RiftSystem.gate_closed). Aqui cada vão ganha uma grade levadiça de ferro com travessas de
## bronze, presa numa verga de bronze sobre os batentes: fechada = grade no chão; aberta = recolhida embaixo da verga (sobe com
## corrente e chacoalho, `chain_break`; desce num baque, `press_slam`). Atalhos abrem quando o chefe deles cai; as portas do Torneio
## descem no `event_start` e sobem no `event_done`/`event_reset`. Os braseiros do Torneio (dungeon.event.braziers) ganham uma coluna
## de fogo (Materials.fire + FireFx) enquanto o evento corre. O selo do Guardião continua a placa jade do RiftView.
## Funções estáticas puras (`gates_of`, `closed`, `shown`, `change`, `sound_of`, `braziers_on`, `brazier_points`) decidem; o nó só desenha.

const IRON := Color(0.25, 0.25, 0.27)        # barras (ferro escuro; nunca vermelho/laranja de aviso)
const BRONZE := Color(0.42, 0.35, 0.24)      # travessas, verga e pontas (bronze fosco: o toon clareia, 0,5 já saía laranja)
const SHADOW := Color(0.08, 0.07, 0.06)      # faixa escura no chão do vão fechado (lê de cima mesmo com a grade de perfil)
const SHADOW_ALPHA := 0.5
const SHADOW_D := 1.6                         # m de fundo da faixa (= colisor, MapsCatalog._gate_wall)
const SHADOW_Y := 0.035
const PALETTE := [IRON, BRONZE, SHADOW]
const GRATE_H := 2.8                          # m da grade fechada (o batente do GLB tem 3,0 m)
const BAR := 0.12                             # espessura da barra
const BAR_GAP := 0.42                         # m entre barras
const BAND_Y := [0.55, 1.5, 2.45]             # alturas das travessas (da ponta de baixo)
const LINTEL_H := 0.42                        # verga de bronze em cima do vão
const LINTEL_OVER := 1.2                      # a verga passa disto de cada lado do vão (cobre os batentes)
const RAISED := 0.08                          # o quanto da grade aparece recolhida (fração da altura)
const OPEN_S := 1.1                           # s da grade subindo
const CLOSE_S := 0.32                         # s da grade descendo (cai)
const RATTLE := 0.035                         # m de chacoalho enquanto anda
const POLL_S := 0.5                           # confere a sim de tempos em tempos (reserva dos eventos)
const FLAME_H := 2.3                          # coluna de fogo do braseiro do Torneio
const FLAME_R := 0.62
const FLAME_BASE_Y := 1.95                    # boca da bacia (dg60_dress: brazier_post h 1,7, s 1,3)
const FLAME_GROW_S := 0.6
const FLAME_COLOR := Color(1.0, 0.56, 0.2)
const FLAME_LIGHT := 2.2

var map_id := ""
var _gates: Array = []                        # {tag, kind, pos, root, grate, closed, k (0 fechada..1 aberta)}
var _braz_points: Array = []
var _braz_node: Node3D = null                 # chamas + FireFx do Torneio (null = apagados)
var _braz_k := 0.0
var _braz_on := false
var _poll := 0.0
var _t := 0.0

static func create(id: String) -> RiftGates:
	var v := RiftGates.new()
	v.name = "RiftGates"
	v.map_id = id
	return v

# ---------------------------------------------------------------- regras puras

## Portas que a sim fecha no mapa: [{tag, kind "seal"|"shortcut"|"event", pos: Vector3, rot (graus), w (m do vão)}].
## Selo = colisores `rift_seal`; o resto = `rift_gate` (largura do vão = tamanho do colisor - 1, MapsCatalog._gate_wall).
static func gates_of(def: MapDef) -> Array:
	var out: Array = []
	if def == null:
		return out
	for ob in def.obstacles:
		var tag := ""
		var kind := ""
		if ob.has("rift_seal"):
			tag = "seal"
			kind = "seal"
		elif ob.has("rift_gate"):
			tag = str(ob["rift_gate"])
			kind = "event" if tag == "event" else "shortcut"
		else:
			continue
		var sz: Vector3 = ob.get("size", Vector3.ONE)
		out.append({"tag": tag, "kind": kind, "pos": ob["pos"], "rot": float(ob.get("rot", 0.0)), "w": maxf(1.0, sz.x - 1.0)})
	return out

## A porta `tag` está fechada agora (a mesma regra dos colisores: MapGeometry.stage_on).
static func closed(sim: WorldSim, tag: String) -> bool:
	if tag == "seal":
		return not RiftSystem.seal_open(sim)
	return RiftSystem.gate_closed(sim, tag)

## Para cada porta de `gates`: tag -> fechada. Várias portas com o mesmo tag (as duas do Torneio) dão uma entrada.
static func shown(sim: WorldSim, gates: Array) -> Dictionary:
	var out := {}
	for g in gates:
		out[str(g["tag"])] = closed(sim, str(g["tag"]))
	return out

## O que muda na porta: "open" (estava fechada e abriu), "close" ou "".
static func change(was_closed: bool, now_closed: bool) -> String:
	if was_closed == now_closed:
		return ""
	return "close" if now_closed else "open"

## Som da porta que muda ("" = nada). O selo já soa pelo Sfx (rift_changed "seal" -> rift_seal).
static func sound_of(kind: String, what: String) -> String:
	if kind == "seal" or what == "":
		return ""
	return "chain_break" if what == "open" else "press_slam"

## Os braseiros do Torneio queimam alto enquanto o evento corre.
static func braziers_on(sim: WorldSim) -> bool:
	return DungeonEventSystem.doors_closed(sim) and str((sim.rift_run.get("event", {}) as Dictionary).get("kind", "")) == "tournament"     # velas: DungeonEventView

## Pontos dos braseiros do evento (dungeon.event.braziers), no chão.
static func brazier_points(def: MapDef) -> Array:
	var out: Array = []
	if def == null:
		return out
	var ev: Variant = def.dungeon.get("event", {})
	if not (ev is Dictionary):
		return out
	for q in (ev as Dictionary).get("braziers", []):
		out.append(Vector3(float(q[0]), 0.0, float(q[1])))
	return out

# ---------------------------------------------------------------- desenho

func _ready() -> void:
	var def: MapDef = GameData.maps.get(map_id)
	if def == null or def.dungeon.is_empty():
		set_process(false)
		return
	var iron := Materials.toon(IRON)
	var bronze := Materials.toon(BRONZE)
	for g in gates_of(def):
		if str(g["kind"]) == "seal":
			continue                                  # selo: placa jade do RiftView
		_gates.append(_build_gate(g, iron, bronze))
	_braz_points = brazier_points(def)
	for g in _gates:
		g["closed"] = closed(Sim, str(g["tag"]))
		g["k"] = 0.0 if g["closed"] else 1.0
		_pose(g, 0.0)
	_set_braziers(braziers_on(Sim), true)
	Events.rift_changed.connect(_on_rift)

func _on_rift(mid: String, _state: String) -> void:
	if mid == map_id:
		_sync(true)

## Confere a sim; `sound` = toca o som de cada porta que muda (uma vez por tag e mudança).
func _sync(sound: bool) -> void:
	var played := {}
	for g in _gates:
		var now := closed(Sim, str(g["tag"]))
		var what := change(bool(g["closed"]), now)
		if what == "":
			continue
		g["closed"] = now
		var s := sound_of(str(g["kind"]), what)
		var key := "%s|%s" % [g["tag"], what]
		if sound and s != "" and not played.has(key) and is_instance_valid(Sfx._inst):
			played[key] = true
			Sfx._inst.play_at(s, g["pos"])
	_set_braziers(braziers_on(Sim), false)

func _process(delta: float) -> void:
	_t += delta
	_poll += delta
	if _poll >= POLL_S:
		_poll = 0.0
		_sync(true)
	for g in _gates:
		var target := 0.0 if g["closed"] else 1.0
		var k: float = g["k"]
		if k == target:
			continue
		var step := delta / (OPEN_S if target > k else CLOSE_S)
		k = minf(target, k + step) if target > k else maxf(target, k - step)
		g["k"] = k
		_pose(g, 0.0 if k == target else RATTLE * sin(_t * 47.0))
	if _braz_node != null:
		_braz_k = minf(1.0, _braz_k + delta / FLAME_GROW_S) if _braz_on else maxf(0.0, _braz_k - delta / FLAME_GROW_S)
		for f in _braz_node.get_children():
			if f is MeshInstance3D:
				var s := maxf(0.01, _braz_k)
				(f as MeshInstance3D).scale = Vector3(s, s * (0.92 + 0.08 * sin(_t * 9.0 + f.position.x)), s)
		if not _braz_on and _braz_k <= 0.0:
			_braz_node.queue_free()
			_braz_node = null

## Grade: escala de 1 (no chão) até RAISED (recolhida na verga), com a origem no alto. `rattle` = chacoalho de lado.
func _pose(g: Dictionary, rattle: float) -> void:
	var k: float = g["k"]
	var e := k * k * (3.0 - 2.0 * k)
	var grate: Node3D = g["grate"]
	grate.scale = Vector3(1.0, lerpf(1.0, RAISED, e), 1.0)
	grate.position = Vector3(rattle, GRATE_H, 0.0)
	var band: MeshInstance3D = g["band"]
	(band.material_override as StandardMaterial3D).albedo_color.a = SHADOW_ALPHA * (1.0 - e)
	band.visible = e < 0.99

func _build_gate(g: Dictionary, iron: Material, bronze: Material) -> Dictionary:
	var root := Node3D.new()
	root.position = g["pos"]
	root.rotation.y = deg_to_rad(float(g["rot"]))
	add_child(root)
	var w: float = g["w"]
	# verga de bronze (fica sempre: marca a porta de cima)
	var lintel := MeshInstance3D.new()
	var lb := BoxMesh.new()
	lb.size = Vector3(w + LINTEL_OVER * 2.0, LINTEL_H, 0.55)
	lintel.mesh = lb
	lintel.material_override = bronze
	lintel.position = Vector3(0.0, GRATE_H + LINTEL_H * 0.5, 0.0)
	root.add_child(lintel)
	# grade: barras de ferro + travessas e pontas de bronze, pendurada da origem (alto) para baixo
	var grate := MeshInstance3D.new()
	grate.mesh = _grate_mesh(w, iron, bronze)
	root.add_child(grate)
	# faixa escura no chão do vão: a grade de perfil (câmera alinhada com o vão) vira uma linha; o chão não
	var band := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(w, SHADOW_D)
	band.mesh = pm
	var bm := Materials.flat(Color(SHADOW.r, SHADOW.g, SHADOW.b, SHADOW_ALPHA), true).duplicate() as StandardMaterial3D
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	band.material_override = bm
	band.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	band.position = Vector3(0.0, SHADOW_Y, 0.0)
	root.add_child(band)
	return {"tag": g["tag"], "kind": g["kind"], "pos": g["pos"], "root": root, "grate": grate, "band": band, "closed": true, "k": 0.0}

## Malha da grade (2 superfícies: ferro e bronze), origem no alto, descendo GRATE_H.
static func _grate_mesh(w: float, iron: Material, bronze: Material) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var n := maxi(3, int(round(w / BAR_GAP)))
	var bar := BoxMesh.new()
	bar.size = Vector3(BAR, GRATE_H, BAR)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n + 1:
		var x := -w * 0.5 + w * float(i) / float(n)
		st.append_from(bar, 0, Transform3D(Basis(), Vector3(x, -GRATE_H * 0.5, 0.0)))
	st.commit(mesh)
	mesh.surface_set_material(0, iron)
	var st2 := SurfaceTool.new()
	st2.begin(Mesh.PRIMITIVE_TRIANGLES)
	var band := BoxMesh.new()
	band.size = Vector3(w + 0.1, 0.14, 0.2)
	for y in BAND_Y:
		st2.append_from(band, 0, Transform3D(Basis(), Vector3(0.0, -GRATE_H + float(y), 0.0)))
	var tip := CylinderMesh.new()
	tip.top_radius = 0.1
	tip.bottom_radius = 0.0
	tip.height = 0.32
	tip.radial_segments = 4
	tip.rings = 1
	for i in n + 1:
		var x := -w * 0.5 + w * float(i) / float(n)
		st2.append_from(tip, 0, Transform3D(Basis(), Vector3(x, -GRATE_H - 0.12, 0.0)))
	st2.commit(mesh)
	mesh.surface_set_material(1, bronze)
	return mesh

## Liga/desliga a coluna de fogo dos braseiros do Torneio (cresce/encolhe em FLAME_GROW_S).
func _set_braziers(on: bool, instant: bool) -> void:
	if on == _braz_on and not instant:
		return
	_braz_on = on
	if on and _braz_node == null and not _braz_points.is_empty():
		_braz_node = Node3D.new()
		_braz_node.name = "TourneyFire"
		add_child(_braz_node)
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = FLAME_R
		cone.height = FLAME_H
		cone.radial_segments = 8
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.append_from(cone, 0, Transform3D(Basis(), Vector3(0.0, FLAME_H * 0.5, 0.0)))      # origem na base (o shader lambe pela altura)
		var flame := st.commit()
		var mat := Materials.fire(FLAME_COLOR, 1.6)
		var pts: Array = []
		for q: Vector3 in _braz_points:
			var mi := MeshInstance3D.new()
			mi.mesh = flame
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.position = Vector3(q.x, FLAME_BASE_Y, q.z)
			mi.scale = Vector3.ONE * 0.01
			_braz_node.add_child(mi)
			pts.append({"pos": Vector3(q.x, FLAME_BASE_Y, q.z), "top": FLAME_BASE_Y + FLAME_H, "w": FLAME_R * 2.0, "kind": "fire", "energy": FLAME_LIGHT})
		_braz_node.add_child(FireFx.create(pts))
		_braz_k = 1.0 if instant else 0.0
