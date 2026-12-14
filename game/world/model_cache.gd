class_name ModelCache
extends RefCounted
## Modelos guardados entre trocas de mapa e pré-carga dos vizinhos (design/gdd/desempenho-fps.md B5).
## Sem referência viva, um GLB sai do cache do Godot e o próximo load() lê o disco de novo (kit de classe ~45 ms,
## mapa ~30 ms). Na troca de mapa todos os bonecos são soltos ao mesmo tempo: os kits iam embora e voltavam do disco.
## Aqui: (1) `hold_loaded()` antes de soltar os bonecos segura kits e monstros já carregados; (2) `prefetch(map_id)`
## depois da troca pede em thread o GLB do mapa, dos monstros e NPCs do mapa atual e dos vizinhos (portais); o resto solta.
## `poll()` no _process entrega o que a thread terminou. Só apresentação (nada de sim).
## `prefetch(map_id, entities)` também pede os corpos de elemental dos magos ascendidos do mapa; `warm(entities)` pede os
## novos no meio do mapa (nível/ascensão) e `warm_arrival(e, mapa)` cobre quem chega depois da troca (sem soltar nada).
## Uso: `ModelCache.hold_loaded()` antes de `_show_map`; `ModelCache.prefetch(map_id, entities)` depois; `ModelCache.poll()` todo quadro.

const MODELS := "res://assets/models/%s.glb"

static var _held: Dictionary = {}       # caminho -> Resource (a referência que mantém o cache do Godot)
static var _pending: Dictionary = {}    # caminho -> true (pedido em thread)
static var enabled := true              # --no_model_cache: como antes (medir A/B)
## Carga em thread só com renderizador de verdade: no --headless o renderizador falso não aguenta malha criada fora da
## thread principal (RID errado, segfault). Lá só segura o que já está carregado.
static var threaded := DisplayServer.get_name() != "headless"
static var _kits: PackedStringArray = []      # listas por mapa e dos kits: montadas uma vez (o catálogo não muda no jogo)
static var _by_map: Dictionary = {}
static var _extra: Dictionary = {}            # caminho -> true: corpos de elemental pedidos para quem está no mapa (elem_paths)
static var _elem_cache: Dictionary = {}       # maior estágio aberto -> lista de elem_paths (igual para todo mago; limpa em clear)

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

## Corpos do elemental do Elementalista que `entities` podem chamar (EntityView.elem_model): para cada mago ascendido
## (ElementalSystem.ascended), as 3 formas no Básico e nos estágios que o nível dele já abre (Balance.ELEM_STAGE_LEVEL).
## O estágio sobe sem troca de mapa e a forma troca a qualquer hora: pega tudo que o nível permite (no máx. 9 GLBs).
## Puro (há check). Ex.: `ModelCache.elem_paths(Sim.map_entities(map_id))`.
static func elem_paths(entities: Array) -> PackedStringArray:
	var out := PackedStringArray()
	var top := -1                        # maior estágio aberto entre os magos (as listas são iguais para todos)
	for e in entities:
		if e is SimEntity and ElementalSystem.ascended(e):
			for i in range(Balance.ELEM_STAGE_LEVEL.size() - 1, -1, -1):
				if e.level >= int(Balance.ELEM_STAGE_LEVEL[i]):
					top = maxi(top, i)
					break
	if top < 0:
		return out
	if _elem_cache.has(top):
		return _elem_cache[top]
	for form: String in SkillsCatalog.ELEM_FORMS:
		var md: MonsterDef = GameData.monsters.get(SkillsCatalog.ELEM_FORM_MONSTER[form])
		if md == null or md.model == "":
			continue
		for st in range(top + 1):
			_add(out, MODELS % EntityView.elem_model(md.model, st))
	_elem_cache[top] = out
	return out

## Depois da troca: pede em thread o que o mapa novo e os vizinhos usam (+ corpos de elemental de quem está no mapa,
## `entities`) e solta o resto. Ex.: `ModelCache.prefetch(map_id, Sim.map_entities(map_id))`.
static func prefetch(map_id: String, entities: Array = []) -> void:
	if not enabled:
		return
	var want := wanted(map_id)
	_extra.clear()
	var elem := elem_paths(entities)
	for p in elem:
		want[p] = true
	for p in _held.keys():
		if not want.has(p):
			_held.erase(p)
	var ok := _request(want)
	for p in elem:
		if ok.has(p):
			_extra[p] = true

## No meio do mapa (subiu de nível, ascendeu): pede os corpos de elemental novos sem soltar nada.
## Devolve quantos caminhos novos pediu (0 = já conhecidos). Ex.: `ModelCache.warm(Sim.map_entities(current_map_id))`.
static func warm(entities: Array) -> int:
	if not enabled:
		return 0
	var want := {}
	for p in elem_paths(entities):
		if not _extra.has(p):
			want[p] = true
	var ok := _request(want)
	for p in ok:
		_extra[p] = true            # só marca o que foi pedido/segurado de fato: falha tenta de novo
	return ok.size()

## Alguém apareceu no mapa mostrado depois da troca (nasceu, chegou por portal, alcançou o grupo): se for um mago
## ascendido, pede os corpos de elemental dele (o prefetch da troca não o viu). Barato para os outros (ascended() falha
## logo) e sem repetir (warm pula o que já pediu). Devolve quantos pediu (há check).
## Ex.: `ModelCache.warm_arrival(e, current_map_id)` no `main._queue_view`.
static func warm_arrival(e: SimEntity, shown_map: String) -> int:
	if e == null or shown_map == "" or e.map_id != shown_map or not ElementalSystem.ascended(e):
		return 0
	return warm([e])

## Devolve os caminhos que ficaram pedidos ou segurados (já seguros, pendentes ou recém-pedidos com sucesso).
static func _request(want: Dictionary) -> Dictionary:
	var ok := {}
	for p in want:
		if _held.has(p) or _pending.has(p):
			ok[p] = true
		elif ResourceLoader.has_cached(p):
			_held[p] = load(p)
			ok[p] = true
		elif not threaded:
			ok[p] = true                # headless: não pedir é a regra, não uma falha (nada a repetir)
		elif ResourceLoader.load_threaded_request(p) == OK:
			_pending[p] = true
			ok[p] = true
	return ok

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
	_extra.clear()
	_elem_cache.clear()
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
