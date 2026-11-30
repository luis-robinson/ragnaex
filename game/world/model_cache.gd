class_name ModelCache
extends RefCounted
## Modelos guardados entre trocas de mapa e pré-carga dos vizinhos (design/gdd/desempenho-fps.md B5).
## Sem referência viva, um GLB sai do cache do Godot e o próximo load() lê o disco de novo (kit de classe ~45 ms,
## mapa ~30 ms). Na troca de mapa todos os bonecos são soltos ao mesmo tempo: os kits iam embora e voltavam do disco.
## Aqui: (1) `hold_loaded()` antes de soltar os bonecos segura kits e monstros já carregados; (2) `prefetch(map_id)`
## depois da troca pede em thread o GLB do mapa, dos monstros e NPCs do mapa atual e dos vizinhos (portais); o resto solta.
## `poll()` no _process entrega o que a thread terminou. Só apresentação (nada de sim).
## Uso: `ModelCache.hold_loaded()` antes de `_show_map`; `ModelCache.prefetch(map_id)` depois; `ModelCache.poll()` todo quadro.

const MODELS := "res://assets/models/%s.glb"

static var _held: Dictionary = {}       # caminho -> Resource (a referência que mantém o cache do Godot)
static var _pending: Dictionary = {}    # caminho -> true (pedido em thread)
static var enabled := true              # --no_model_cache: como antes (medir A/B)
## Carga em thread só com renderizador de verdade: no --headless o renderizador falso não aguenta malha criada fora da
## thread principal (RID errado, segfault). Lá só segura o que já está carregado.
static var threaded := DisplayServer.get_name() != "headless"
static var _kits: PackedStringArray = []      # listas por mapa e dos kits: montadas uma vez (o catálogo não muda no jogo)
static var _by_map: Dictionary = {}

## Kits de personagem (classes x corpos + genéricos): ficam sempre (poucos, e todo mapa com gente usa).
static func kit_paths() -> PackedStringArray:
	if not _kits.is_empty():
		return _kits
	var out := PackedStringArray()
	for body in ["male", "female"]:
		_add(out, KitModel.path_for(body))
		for cid in GameData.classes:
			_add(out, KitModel.path_for(body, cid))
	_kits = out
	return out

## Tudo que o mapa `map_id` usa: GLB do cenário, monstros dos spawners (com escolta e formas) e NPCs com modelo próprio.
static func map_paths(map_id: String) -> PackedStringArray:
	if _by_map.has(map_id):
		return _by_map[map_id]
	var out := PackedStringArray()
	var def: MapDef = GameData.maps.get(map_id)
	if def == null:
		return out
	if def.model != "":
		_add(out, MODELS % def.model)
	for sp: Dictionary in def.spawners:
		_add_monster(out, str(sp.get("monster_id", "")), 0)
	for n: Dictionary in def.npcs:
		if str(n.get("model", "")) != "":
			_add(out, MODELS % str(n["model"]))
	_by_map[map_id] = out
	return out

## Mapas a um portal de `map_id` (portais do mapa; masmorra também volta ao `parent_map`).
static func neighbors(map_id: String) -> PackedStringArray:
	var out := PackedStringArray()
	var def: MapDef = GameData.maps.get(map_id)
	if def == null:
		return out
	for po: Dictionary in def.portals:
		var t := str(po.get("target_map", ""))
		if t != "" and t != map_id and GameData.maps.has(t) and not out.has(t):
			out.append(t)
	if def.parent_map != "" and GameData.maps.has(def.parent_map) and not out.has(def.parent_map):
		out.append(def.parent_map)
	return out

## O que deve ficar guardado com o jogador em `map_id`: kits + o mapa atual + os vizinhos (puro: há check).
static func wanted(map_id: String) -> Dictionary:
	var out := {}
	for p in kit_paths():
		out[p] = true
	for p in map_paths(map_id):
		out[p] = true
	for nb in neighbors(map_id):
		for p in map_paths(nb):
			out[p] = true
	return out

## Antes de soltar os bonecos: segura o que já está carregado (kits, monstros, mapa atual) para não ler o disco de novo.
static func hold_loaded() -> void:
	if not enabled:
		return
	for p in kit_paths():
		_hold_if_cached(p)
	for mid in GameData.maps:
		for p in map_paths(mid):
			_hold_if_cached(p)

## Depois da troca: pede em thread o que o mapa novo e os vizinhos usam e solta o resto.
static func prefetch(map_id: String) -> void:
	if not enabled:
		return
	var want := wanted(map_id)
	for p in _held.keys():
		if not want.has(p):
			_held.erase(p)
	for p in want:
		if _held.has(p) or _pending.has(p):
			continue
		if ResourceLoader.has_cached(p):
			_held[p] = load(p)
		elif threaded and ResourceLoader.load_threaded_request(p) == OK:
			_pending[p] = true

## Todo quadro: guarda o que a thread terminou (barato: só olha os pedidos abertos).
static func poll() -> void:
	if _pending.is_empty():
		return
	for p in _pending.keys():
		var st := ResourceLoader.load_threaded_get_status(p)
		if st == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			continue
		_pending.erase(p)
		if st == ResourceLoader.THREAD_LOAD_LOADED:
			_held[p] = ResourceLoader.load_threaded_get(p)

## Quantos guardados / pedidos (medição: --bench, checks).
static func held_count() -> int:
	return _held.size()

static func pending_count() -> int:
	return _pending.size()

## Esquece tudo (voltar ao menu).
static func clear() -> void:
	_held.clear()
	for p in _pending.keys():
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(p)      # entrega e solta: pedido pendurado não fica preso no ResourceLoader
	_pending.clear()

static func _hold_if_cached(p: String) -> void:
	if not _held.has(p) and ResourceLoader.has_cached(p):
		_held[p] = load(p)

static func _add_monster(out: PackedStringArray, id: String, depth: int) -> void:
	var md: MonsterDef = GameData.monsters.get(id)
	if md == null or depth > 2:
		return
	if md.model != "":
		_add(out, MODELS % md.model)
	if md.escort.has("id"):
		_add_monster(out, str(md.escort["id"]), depth + 1)
	for f in md.shift_forms:
		if f is Dictionary:
			_add_monster(out, str(f.get("form", "")), depth + 1)

static func _add(out: PackedStringArray, p: String) -> void:
	if p != "" and not out.has(p) and ResourceLoader.exists(p):
		out.append(p)
