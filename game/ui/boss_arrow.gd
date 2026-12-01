class_name BossArrow
extends Control
## Seta laranja do Chefe de Mundo na tela (só apresentação; lê Sim.world_boss_status()).
## Chefe avisado/vivo no seu mapa: aponta para ele; noutro mapa: aponta para o portal do caminho.
## Fora da tela = presa na borda apontando o rumo; na tela = seta que balança sobre o ponto (ponta para baixo).
## Funções puras (`target`, `edge_place`) para os testes (_check_boss_arrow).

const C_ACTIVE := Color(1.0, 0.5, 0.12)      # vivo: laranja cheio
const C_WARNED := Color(1.0, 0.72, 0.3)      # avisado: laranja claro (como no minimapa)
const C_EDGE := Color(0.22, 0.08, 0.0)
const MARGIN := 46.0                         # px da borda da tela
const LIFT := 2.2                            # m acima do ponto (cabeça do chefe / topo do portal)
const ARROW := 28.0                          # tamanho da seta em px
const MINIMAP_BOX := Vector2(330.0, 450.0)   # canto de cima à direita (minimapa + nome da zona + quests): a seta desce abaixo dele

var _font: Font

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_font = ThemeDB.fallback_font

func _process(_delta: float) -> void:
	queue_redraw()

## Para onde a seta aponta: {} = nada a mostrar; senão {pos: Vector3, via_portal: bool, name, active: bool, label}.
static func target(wb: Dictionary, p: SimEntity) -> Dictionary:
	if p == null or not (bool(wb.get("active", false)) or bool(wb.get("warned", false))):
		return {}
	var at: Array = wb.get("at", [0.0, 0.0])
	var name: String = str(wb.get("name", ""))
	var out := {"active": bool(wb.get("active", false)), "name": name}
	var boss_map: String = str(wb.get("map", ""))
	if boss_map == "" or boss_map == p.map_id:
		out["pos"] = Vector3(float(at[0]), 0.0, float(at[1]))
		out["via_portal"] = false
		out["label"] = "%s · %d m" % [name, roundi(Vector2(p.position.x, p.position.z).distance_to(Vector2(float(at[0]), float(at[1]))))]
		return out
	var def: MapDef = GameData.maps.get(p.map_id)
	if def == null or def.portals.is_empty():
		return {}
	var pt := PortalSystem.portal_towards(def, boss_map)
	if pt.is_empty():
		return {}
	out["pos"] = pt["pos"]
	out["via_portal"] = true
	var where: String = GameData.maps[boss_map].name if GameData.maps.has(boss_map) else boss_map
	out["label"] = "%s · %s" % [name, where]
	return out

## Onde desenhar a seta para um ponto já projetado na tela: {at: Vector2, dir: Vector2 (rumo), edge: bool}.
## `behind` = o ponto está atrás da câmera (a projeção vem espelhada: inverte o rumo).
static func edge_place(screen: Vector2, size: Vector2, behind: bool, margin: float = MARGIN) -> Dictionary:
	var c := size * 0.5
	var rel := screen - c
	if behind:
		rel = -rel
		if rel.length() < 1.0:
			rel = Vector2(0, 1)
	var half := c - Vector2(margin, margin)
	var inside := not behind and absf(rel.x) <= half.x and absf(rel.y) <= half.y
	if inside:
		return {"at": screen, "dir": Vector2(0, 1), "edge": false}
	# escala o vetor até tocar o retângulo interno (mantém o rumo)
	var k := minf(half.x / maxf(absf(rel.x), 0.001), half.y / maxf(absf(rel.y), 0.001))
	return {"at": c + rel * k, "dir": rel.normalized(), "edge": true}

func _draw() -> void:
	var p: SimEntity = Sim.player
	if p == null or not p.is_alive():
		return
	var t := target(Sim.world_boss_status(), p)
	if t.is_empty():
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var pos: Vector3 = t["pos"]
	var world := Vector3(pos.x, LIFT, pos.z)
	var vs := get_viewport_rect().size           # tela inteira (o nó pode nascer com tamanho 0)
	var place := edge_place(cam.unproject_position(world), vs, cam.is_position_behind(world))
	var col: Color = C_ACTIVE if bool(t["active"]) else C_WARNED
	var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.006)
	var dir: Vector2 = place["dir"]
	var at: Vector2 = place["at"]
	if not bool(place["edge"]):
		at -= dir * (ARROW + 8.0 * pulse)          # na tela: flutua sobre o ponto, ponta para baixo
	else:
		if at.x > vs.x - MINIMAP_BOX.x and at.y < MINIMAP_BOX.y:
			at.y = MINIMAP_BOX.y                   # não cobre o minimapa: desce pela borda direita
		at -= dir * (ARROW + 5.0 * pulse)          # a ponta encosta na borda
	_arrow(at, dir, col)
	var txt: String = t["label"]
	var w := _font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
	# nome para dentro da tela, atrás da seta (do lado oposto à ponta)
	var back := at - dir * (ARROW * 0.9 + 12.0)
	var lp := back - Vector2(w * 0.5, -6.0) - Vector2(dir.x * w * 0.5, 0.0) if bool(place["edge"]) else at - Vector2(w * 0.5, ARROW * 0.9 + 10.0)
	lp.x = clampf(lp.x, 8.0, vs.x - w - 8.0)
	lp.y = clampf(lp.y, 22.0, vs.y - 8.0)
	draw_string_outline(_font, lp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 5, C_EDGE)
	draw_string(_font, lp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, col)

func _arrow(at: Vector2, dir: Vector2, col: Color) -> void:
	var sd := Vector2(-dir.y, dir.x)
	var tip := at + dir * ARROW
	var pts := PackedVector2Array([tip, at - dir * ARROW * 0.6 + sd * ARROW * 0.8, at - dir * ARROW * 0.2, at - dir * ARROW * 0.6 - sd * ARROW * 0.8])
	draw_colored_polygon(pts, col)
	pts.append(tip)
	draw_polyline(pts, C_EDGE, 3.0, true)
