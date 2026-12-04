class_name NameplateCrowd
extends RefCounted
## Matilha densa (canil: 15 nomes um em cima do outro): monstro comum no meio de muitos esconde o NOME (a barra de
## vida fica). Volta o nome: mouse em cima, alvo do jogador, ou um dos AGGRO_NAMES agressores mais perto do jogador.
## Chefe, elite, NPC, bot e jogador sempre mostram. Passada única a cada 0,2 s (main._cull_views), não por boneco.

const RADIUS := 4.0             # m: vizinhos que contam como a mesma matilha
const CROWD_N := 4              # comuns dentro do raio (contando ele) para esconder o nome
const AGGRO_NAMES := 2          # agressores do jogador na matilha que mantêm o nome (os mais perto)
const HOVER_DIST := 1.4         # m do ponto do mouse no chão para contar como "em cima"

## Comum = monstro sem papel de destaque (chefe, rei de elite, papel elite/chefe da F2 mostram sempre).
static func is_trash(e: SimEntity) -> bool:
	if e.kind != SimEntity.Kind.MONSTER or e.monster_def == null:
		return false
	var md := e.monster_def
	return not md.is_boss and md.elite_of == "" and not (md.stat_role in ["elite", "chefe"])

## Quem esconde o nome. `pts` = posições dos comuns; `keep` = força mostrar (mouse/alvo/agressor escolhido).
## Devolve um bool por entrada: true = nome escondido.
static func hidden_names(pts: Array[Vector3], keep: Array[bool], radius: float = RADIUS, crowd_n: int = CROWD_N) -> Array[bool]:
	var out: Array[bool] = []
	out.resize(pts.size())
	var r2 := radius * radius
	for i in pts.size():
		if keep[i]:
			continue
		var n := 0
		for j in pts.size():
			var dx := pts[i].x - pts[j].x
			var dz := pts[i].z - pts[j].z
			if dx * dx + dz * dz <= r2:
				n += 1
				if n >= crowd_n:
					break
		out[i] = n >= crowd_n
	return out

## Os `n` índices mais perto de `at` entre `idx` (agressores do jogador).
static func nearest(pts: Array[Vector3], idx: Array[int], at: Vector3, n: int) -> Array[int]:
	var s := idx.duplicate()
	s.sort_custom(func(a: int, b: int) -> bool: return pts[a].distance_squared_to(at) < pts[b].distance_squared_to(at))
	return s.slice(0, n)

## Passada do main: marca EntityView.set_crowd_hidden nos comuns visíveis do mapa atual.
static func update(views: Dictionary, player: SimEntity, aim: Vector3) -> void:
	if player == null:
		return
	var vs: Array[EntityView] = []
	var pts: Array[Vector3] = []
	var keep: Array[bool] = []
	var aggro: Array[int] = []
	var hover := -1
	var best := HOVER_DIST * HOVER_DIST
	for id in views:
		var v: EntityView = views[id]
		var e: SimEntity = v.entity
		if not v.visible or e == null or e.map_id != player.map_id or not is_trash(e) or not e.is_alive():
			if v.visible:
				v.set_crowd_hidden(false)
			continue
		var i := vs.size()
		vs.append(v)
		pts.append(e.position)
		keep.append(e.id == player.last_target_id)
		if e.aggro_target == player.id:
			aggro.append(i)
		var dx := e.position.x - aim.x
		var dz := e.position.z - aim.z
		if dx * dx + dz * dz < best:
			best = dx * dx + dz * dz
			hover = i
	if hover >= 0:
		keep[hover] = true
	for i in nearest(pts, aggro, player.position, AGGRO_NAMES):
		keep[i] = true
	var hid := hidden_names(pts, keep)
	for i in vs.size():
		vs[i].set_crowd_hidden(hid[i])

# ---------------------------------------------------------------------------
## Nomes que se cobrem (chegada da Concórdia, grupo de bots na praça): jogador, NPC e bot têm a caixa do nome (+ "!"/ícone)
## medida na tela; na ordem de prioridade, cada um sobe só o que precisa para sair de cima dos já postos (EntityView.plate_lift).
const STACK_GAP_PX := 3.0        # px entre duas caixas empilhadas
const STACK_MAX_PX := 150.0      # px: mais que isso volta ao lugar (melhor um encontro que um nome voando longe do boneco)
const STACK_PASSES := 8

## Quanto cada caixa sobe (px, para cima) para não cobrir as anteriores. `rects` na tela (y para baixo), na ordem de prioridade.
static func stack_lifts(rects: Array[Rect2], gap: float = STACK_GAP_PX, max_lift: float = STACK_MAX_PX) -> Array[float]:
	var out: Array[float] = []
	var placed: Array[Rect2] = []
	for r in rects:
		var lift := 0.0
		for _pass in STACK_PASSES:
			var cur := Rect2(r.position - Vector2(0.0, lift), r.size)
			var hit := false
			for q in placed:
				if cur.intersects(q):
					lift = r.end.y - q.position.y + gap          # o pé desta caixa vai para cima do topo da outra
					hit = true
					break
			if not hit:
				break
		if lift > max_lift:
			lift = 0.0
		out.append(lift)
		placed.append(Rect2(r.position - Vector2(0.0, lift), r.size))
	return out

## Ordem: jogador, NPC (parado: fica no lugar), bot; empate = mais perto do jogador primeiro.
static func stack_rank(kind: int) -> int:
	match kind:
		SimEntity.Kind.PLAYER:
			return 0
		SimEntity.Kind.NPC:
			return 1
	return 2

## Passada do main (a cada 0,2 s): mede e escreve EntityView.plate_lift. Monstro e invocação não entram (a matilha cuida deles).
static func declutter(views: Dictionary, player: SimEntity, cam: Camera3D) -> void:
	if player == null or cam == null:
		return
	var items: Array = []           # [rank, dist2, view, rect, px_per_m]
	var vp := cam.get_viewport().get_visible_rect()
	for id in views:
		var v: EntityView = views[id]
		var e: SimEntity = v.entity
		if e == null or v.nameplate == null:
			continue
		if not v.visible or not v.nameplate.visible or e.map_id != player.map_id \
				or not (e.kind in [SimEntity.Kind.PLAYER, SimEntity.Kind.NPC, SimEntity.Kind.BOT]):
			v.plate_lift = 0.0
			continue
		var at := v.nameplate.global_position
		if cam.is_position_behind(at):
			v.plate_lift = 0.0
			continue
		var a := cam.unproject_position(at)
		var s := (cam.unproject_position(at + cam.global_basis.y) - a).length()      # px por m no plano da tela, nessa profundidade
		var size := v.name_size_m()
		var top: float = v.head_stack_at(0.0)["top"]
		var rect := Rect2(a.x - size.x * s * 0.5, a.y - top * s, size.x * s, top * s)
		if not rect.intersects(vp.grow(STACK_MAX_PX)):
			v.plate_lift = 0.0
			continue
		items.append([stack_rank(e.kind), e.position.distance_squared_to(player.position), v, rect, s])
	items.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0] or (x[0] == y[0] and x[1] < y[1]))
	var rects: Array[Rect2] = []
	for it in items:
		rects.append(it[3])
	var lifts := stack_lifts(rects)
	for i in items.size():
		var v: EntityView = items[i][2]
		v.plate_lift = lifts[i] / maxf(float(items[i][4]), 0.001)
