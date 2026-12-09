class_name DungeonEventView
extends Node3D
## Estado legível dos eventos novos da masmorra grande do 60 (M3, GDD fim-de-jogo-60-masmorras-raides §3.3), só apresentação.
## Velas Negras: a vela apagada é o objeto F do GatherView (brilho jade); acesa, ganha aqui uma chama fria que fica até o fim.
## Dança dos Espelhos: cada espelho tem um disco fino no chão (apagado = prata fosca, pisado na sequência = jade claro) e o aceso
## ganha um facho jade em pé (nunca anel cheio/vermelho no chão: isso é aviso de golpe). Lê a sim (DungeonEventSystem) a cada POLL_S
## e no rift_changed. Funções estáticas puras (`candle_states`, `mirror_states`) decidem; o nó só desenha.

const POLL_S := 0.25
const FLAME := Color(0.55, 0.5, 1.0)          # chama da vela negra (fria, lilás: não confunde com o fogo dos braseiros)
const FLAME_H := 0.55
const FLAME_Y := 0.6                          # topo das velas do GatherView ("candle")
const JADE := Color(0.25, 1.0, 0.6)
const SILVER := Color(0.62, 0.66, 0.7)
const DISC_R := 1.6                           # = Balance.DG60_EVENT_MIRROR_R (o disco mostra onde pisar)
const DISC_Y := 0.03
const BEAM_H := 5.0
const BEAM_R := 0.35

var map_id := ""
var _kind := ""
var _flames: Array = []                       # MeshInstance3D por vela
var _discs: Array = []                        # MeshInstance3D por espelho
var _beams: Array = []
var _mats: Dictionary = {}
var _poll := 0.0
var _t := 0.0

static func create(id: String) -> DungeonEventView:
	var v := DungeonEventView.new()
	v.name = "DungeonEvent"
	v.map_id = id
	return v

# ---------------------------------------------------------------- regras puras

## Velas: [bool aceso] na ordem dos pontos (vazio = outro tipo/sem corrida neste mapa).
static func candle_states(sim: WorldSim, id: String) -> Array:
	var ev := _event(sim, id)
	return (ev.get("lit", []) as Array).duplicate() if str(ev.get("kind", "")) == "candles" else []

## Espelhos: ["lit" | "done" | "off"] por espelho ("done" = pisado nesta sequência; tudo "done" com o evento acabado).
static func mirror_states(sim: WorldSim, id: String) -> Array:
	var ev := _event(sim, id)
	if str(ev.get("kind", "")) != "mirrors":
		return []
	var out: Array = []
	var st := str(ev.get("state", "idle"))
	var stepped: Array = ev.get("stepped", [])
	for k in stepped.size():
		if st == "done":
			out.append("done")
		elif k == int(ev.get("lit_i", -1)) and st == "running":
			out.append("lit")
		else:
			out.append("done" if bool(stepped[k]) and st == "running" else "off")
	return out

static func _event(sim: WorldSim, id: String) -> Dictionary:
	if sim == null or sim.rift_run.is_empty() or str(sim.rift_run.get("map", "")) != id:
		return {}
	return sim.rift_run.get("event", {})

# ---------------------------------------------------------------- desenho

func _ready() -> void:
	var def: MapDef = GameData.maps.get(map_id)
	var ev: Variant = def.dungeon.get("event", {}) if def != null else {}
	if not (ev is Dictionary):
		set_process(false)
		return
	_kind = str((ev as Dictionary).get("kind", ""))
	match _kind:
		"candles":
			var mesh := _cone(0.09, FLAME_H)
			var mat := Materials.fire(FLAME, 1.6)
			for q in (ev as Dictionary).get("braziers", []):
				var mi := MeshInstance3D.new()
				mi.mesh = mesh
				mi.material_override = mat
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.position = Vector3(float(q[0]), FLAME_Y, float(q[1]))
				mi.visible = false
				add_child(mi)
				_flames.append(mi)
		"mirrors":
			_mats = {"off": Materials.glow(Color(SILVER.r, SILVER.g, SILVER.b, 0.22), 0.6),
				"done": Materials.glow(Color(JADE.r, JADE.g, JADE.b, 0.3), 0.9),
				"lit": Materials.glow(Color(JADE.r, JADE.g, JADE.b, 0.45), 1.6)}
			var disc := CylinderMesh.new()
			disc.top_radius = DISC_R
			disc.bottom_radius = DISC_R
			disc.height = 0.02
			disc.radial_segments = 24
			var beam := CylinderMesh.new()
			beam.top_radius = BEAM_R * 0.4
			beam.bottom_radius = BEAM_R
			beam.height = BEAM_H
			beam.radial_segments = 8
			var bmat := Materials.glow(Color(JADE.r, JADE.g, JADE.b, 0.4), 1.8)
			for q in (ev as Dictionary).get("mirrors", []):
				var at := Vector3(float(q[0]), 0.0, float(q[1]))
				var d := MeshInstance3D.new()
				d.mesh = disc
				d.material_override = _mats["off"]
				d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				d.position = at + Vector3(0.0, DISC_Y, 0.0)
				add_child(d)
				_discs.append(d)
				var b := MeshInstance3D.new()
				b.mesh = beam
				b.material_override = bmat
				b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				b.position = at + Vector3(0.0, BEAM_H * 0.5, 0.0)
				b.visible = false
				add_child(b)
				_beams.append(b)
		_:
			set_process(false)
			return
	Events.rift_changed.connect(_on_rift)
	_sync()

func _on_rift(mid: String, _state: String) -> void:
	if mid == map_id:
		_sync()

func _process(delta: float) -> void:
	_t += delta
	_poll -= delta
	if _poll <= 0.0:
		_poll = POLL_S
		_sync()
	var s := 1.0 + 0.12 * sin(_t * 7.0)
	for f: MeshInstance3D in _flames:
		if f.visible:
			f.scale = Vector3(1.0, s, 1.0)
	for b: MeshInstance3D in _beams:
		if b.visible:
			b.scale = Vector3(s, 1.0, s)

func _sync() -> void:
	if _kind == "candles":
		var lit := candle_states(Sim, map_id)
		for i in _flames.size():
			(_flames[i] as MeshInstance3D).visible = i < lit.size() and bool(lit[i])
	elif _kind == "mirrors":
		var st := mirror_states(Sim, map_id)
		for i in _discs.size():
			var k: String = str(st[i]) if i < st.size() else "off"
			(_discs[i] as MeshInstance3D).material_override = _mats[k]
			(_beams[i] as MeshInstance3D).visible = k == "lit"

func _cone(r: float, h: float) -> ArrayMesh:
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = r
	cone.height = h
	cone.radial_segments = 8
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.append_from(cone, 0, Transform3D(Basis(), Vector3(0.0, h * 0.5, 0.0)))     # origem na base (o shader lambe pela altura)
	return st.commit()
