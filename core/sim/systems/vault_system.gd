class_name VaultSystem
extends RefCounted
## Cofre da Concórdia (GDD design/gdd/fim-de-jogo-60-masmorras-raides.md §6, D10 a; pacote M2). Sem estado próprio.
## Contrato:
## - Estado por personagem: SimEntity.vault (save "vault", opcional; {} = cofre vazio) =
##   {"marks": n, "best_plus": n, "source": texto, "ancestral": bool, "choices": [ids <base>+N], "carry": {marks, best_plus, source, ancestral}}.
## - Marca: `add_mark(sim, e, plus, source, ancestral)` = +1 marca. Hoje só o RiftSystem.win chama (Heroica/Mítica vencida, `rift_won`);
##   as alas de raide (M4/M5) chamam a mesma função. O cofre guarda o MAIOR +N entre as marcas que tem (empate: a Ancestral vence) e de onde
##   ele veio (`source`, texto pronto). +N por fonte: Heroica = Balance.DG60_LOOT_PLUS["heroic"][1] (+3); Mítica L = Balance.VAULT_MYTHIC_PLUS
##   (+3, +4 de L10, +5 de L15); Mítica L >= RIFT_ANCESTRAL_DROP_FROM (10) = peça Ancestral. Normal não dá marca.
## - Abre com Balance.VAULT_EVERY marcas: sorteia NA HORA (rng da sim) VAULT_CHOICES peças e guarda em "choices" (reabrir mostra as mesmas).
##   Posições = slots das peças do lendário 60 da build (pieces + alt_pieces: armadura + arma(s)) ou do conjunto Ancestral. Primeiro os slots
##   que o jogador NÃO tem no +N do cofre (bolsa, vestido e depósito: peça das duas listas da build, raridade >= a do cofre, plus >= N);
##   faltando, completa com qualquer slot. Cada posição vira GameData.plus_item(peça, N).
## - Cofre aberto: marcas novas vão para "carry" (o próximo ciclo); `claim(sim, e, i)` dá a escolha i (bolsa) e o cofre vira o "carry".
## - Evento Events.vault_changed(entity_id, estado): "mark" | "open" | "claimed". Bots não usam.
## API (Sim.*): vault_info(e) / vault_claim(e, i) / vault_claim_error(e, i).
##   info: {marks, every, best_plus, source, ancestral, open, carry, choices: [{id, name, plus, slot, rarity}]}.
## Ex.: `VaultSystem.add_mark(sim, p, 3, "Arena Eterna · Heroica")`; `VaultSystem.claim(sim, p, 0)`.

## Cofre normalizado de `e` (cria as chaves que faltam; o dicionário é o do personagem).
static func state(e: SimEntity) -> Dictionary:
	var v := e.vault
	if not v.has("marks"):
		v["marks"] = 0
	if not v.has("best_plus"):
		v["best_plus"] = 0
	if not v.has("source"):
		v["source"] = ""
	if not v.has("ancestral"):
		v["ancestral"] = false
	if not v.has("choices"):
		v["choices"] = []
	return v

static func is_open(e: SimEntity) -> bool:
	return e != null and int(e.vault.get("marks", 0)) >= Balance.VAULT_EVERY

## +N da marca de uma Mítica de nível L (Balance.VAULT_MYTHIC_PLUS: [L mínimo, +N], em ordem). Ex.: mythic_plus(12) = 4.
static func mythic_plus(level: int) -> int:
	var n := 0
	for row: Array in Balance.VAULT_MYTHIC_PLUS:
		if level >= int(row[0]):
			n = int(row[1])
	return n

## RiftSystem.win: Heroica ou Mítica vencida = 1 marca (Normal = nada). Devolve se deu.
static func rift_won(sim: WorldSim, e: SimEntity, rid: String, diff: String, level: int) -> bool:
	if e == null or e.kind != SimEntity.Kind.PLAYER or not (diff in ["heroic", "mythic"]):
		return false
	var nm: String = GameData.maps[rid].name if GameData.maps.has(rid) else rid
	if diff == "heroic":
		add_mark(sim, e, int(Balance.DG60_LOOT_PLUS["heroic"][1]), "%s · Heroica" % nm)
	else:
		add_mark(sim, e, mythic_plus(level), "%s · Mítica %d" % [nm, level], level >= Balance.RIFT_ANCESTRAL_DROP_FROM)
	return true

## +1 marca no cofre de `e` com o +N `plus` vindo de `source` (texto); `ancestral` = a marca dá peça Ancestral.
static func add_mark(sim: WorldSim, e: SimEntity, plus: int, source: String, ancestral: bool = false) -> void:
	if e == null:
		return
	var v := state(e)
	var was_open := is_open(e)
	var tgt: Dictionary = v
	if was_open:
		if not v.has("carry"):
			v["carry"] = {"marks": 0, "best_plus": 0, "source": "", "ancestral": false}
		tgt = v["carry"]
	tgt["marks"] = int(tgt.get("marks", 0)) + 1
	plus = clampi(plus, 0, Balance.PLUS_MAX)
	var bp := int(tgt.get("best_plus", 0))
	if int(tgt["marks"]) == 1 or plus > bp or (plus == bp and ancestral and not bool(tgt.get("ancestral", false))):
		tgt["best_plus"] = plus
		tgt["source"] = source
		tgt["ancestral"] = ancestral
	if not was_open and is_open(e):
		v["choices"] = roll(sim, e)
		_note(sim, e, "O Cofre da Concórdia se abriu: escolha 1 de %d peças +%d com o Mestre das Fendas!" % [(v["choices"] as Array).size(), int(v["best_plus"])])
		Events.post(&"vault_changed", e.id, "open")
	else:
		var m := int(v["marks"]) if not was_open else int(v["carry"]["marks"])
		_note(sim, e, "Cofre da Concórdia: marca %d/%d (%s)." % [m, Balance.VAULT_EVERY, source] if not was_open
			else "Cofre da Concórdia: marca guardada para o próximo (%d/%d)." % [m, Balance.VAULT_EVERY])
		Events.post(&"vault_changed", e.id, "mark")

## Posições da build de `e`: slot (int) -> [ids base] do conjunto (Ancestral ou lendário 60), na ordem das peças.
static func positions(e: SimEntity, ancestral: bool) -> Dictionary:
	var out := {}
	if e == null or e.class_def == null or e.build_id == "":
		return out
	var sd: SetDef = AncestralSystem.set_of(e.class_def.id, e.build_id) if ancestral \
		else GameData.sets.get(GameData.set_id_for(e.class_def.id, e.build_id, Balance.ACT5_SET_LEVEL))
	if sd == null:
		return out
	for iid in sd.pieces + sd.alt_pieces:
		var it: ItemDef = GameData.items.get(iid)
		if it == null:
			continue
		if not out.has(int(it.slot)):
			out[int(it.slot)] = []
		out[int(it.slot)].append(str(iid))
	return out

## `e` já tem o slot no +N do cofre: peça da build (lendário 60 ou Ancestral) desse slot, raridade >= `rarity`, plus >= `plus`
## (bolsa, vestido ou depósito).
static func owns_slot(e: SimEntity, slot: int, plus: int, rarity: int) -> bool:
	var bases := {}
	for anc in [false, true]:
		for iid in positions(e, anc).get(slot, []):
			bases[iid] = true
	var ids: Array = e.inventory.keys() + e.storage.keys()
	for it: ItemDef in e.equipment.values():
		if it != null:
			ids.append(it.id)
	for iid in ids:
		var it: ItemDef = GameData.items.get(str(iid))
		if it == null:
			continue
		var base := it.base_id if it.base_id != "" else it.id
		if bases.has(base) and it.rarity >= rarity and it.plus >= plus:
			return true
	return false

## Sorteia as escolhas (rng da sim): primeiro slots que faltam no +N, depois qualquer um. Ids já no +N.
static func roll(sim: WorldSim, e: SimEntity) -> Array:
	var v := state(e)
	var plus := int(v["best_plus"])
	var pos := positions(e, bool(v["ancestral"]))
	if pos.is_empty():
		return []
	var slots: Array = pos.keys()
	slots.sort()
	var rarity: int = (GameData.items[pos[slots[0]][0]] as ItemDef).rarity
	var missing: Array = slots.filter(func(s): return not owns_slot(e, int(s), plus, rarity))
	var rest: Array = slots.filter(func(s): return not (s in missing))
	_shuffle(sim, missing)
	_shuffle(sim, rest)
	var out: Array = []
	for s in (missing + rest).slice(0, Balance.VAULT_CHOICES):
		var opts: Array = pos[s]
		var base: ItemDef = GameData.items[str(opts[sim.rng.randi() % opts.size()])]
		out.append(GameData.plus_item(base, plus).id)
	return out

static func _shuffle(sim: WorldSim, arr: Array) -> void:
	for i in range(arr.size() - 1, 0, -1):
		var j := sim.rng.randi_range(0, i)
		var t: Variant = arr[i]
		arr[i] = arr[j]
		arr[j] = t

## Escolhas do cofre aberto (sorteia se faltam: save que perdeu ids). Vazio = fechado.
static func choices(sim: WorldSim, e: SimEntity) -> Array:
	if not is_open(e):
		return []
	var v := state(e)
	if (v["choices"] as Array).is_empty():
		v["choices"] = roll(sim, e)
	return v["choices"]

## Por que não pega a escolha `index` ("" = pode).
static func claim_error(sim: WorldSim, e: SimEntity, index: int) -> String:
	if e == null:
		return "Não dá agora."
	if not is_open(e):
		return "O Cofre abre com %d marcas (você tem %d)." % [Balance.VAULT_EVERY, int(e.vault.get("marks", 0))]
	var ch := choices(sim, e)
	if ch.is_empty():
		return "Nenhuma peça para a sua build."
	if index < 0 or index >= ch.size() or not GameData.resolve_item(str(ch[index])):
		return "Escolha inválida."
	return ""

## Pega a escolha `index`: a peça vai para a bolsa e o cofre recomeça (com as marcas guardadas no "carry"). Devolve o id ("" = nada).
static func claim(sim: WorldSim, e: SimEntity, index: int) -> String:
	var why := claim_error(sim, e, index)
	if why != "":
		_note(sim, e, why)
		return ""
	var iid := str(e.vault["choices"][index])
	var carry: Dictionary = e.vault.get("carry", {})
	e.vault = {}
	if not carry.is_empty():
		e.vault = {"marks": int(carry.get("marks", 0)), "best_plus": int(carry.get("best_plus", 0)),
			"source": str(carry.get("source", "")), "ancestral": bool(carry.get("ancestral", false)), "choices": []}
	e.add_item(iid, 1)                       # add_item já posta item_gained (aviso de item pego)
	var it: ItemDef = GameData.items[iid]
	_note(sim, e, "%s %s!" % ["✦ ANCESTRAL:" if it.is_ancestral() else "★ LENDÁRIO:", it.name])
	if is_open(e):
		state(e)["choices"] = roll(sim, e)
	Events.post(&"vault_changed", e.id, "claimed")
	return iid

## Janela do Cofre (só dados).
static func info(sim: WorldSim, e: SimEntity) -> Dictionary:
	if e == null:
		return {}
	var v := state(e)
	var rows: Array = []
	for iid in choices(sim, e):
		var it: ItemDef = GameData.items.get(str(iid))
		if it != null:
			rows.append({"id": it.id, "name": it.name, "plus": it.plus, "slot": int(it.slot), "rarity": it.rarity})
	return {"marks": int(v["marks"]), "every": Balance.VAULT_EVERY, "best_plus": int(v["best_plus"]), "source": str(v["source"]),
		"ancestral": bool(v["ancestral"]), "open": is_open(e), "carry": int((v.get("carry", {}) as Dictionary).get("marks", 0)), "choices": rows}

# --- save (campo opcional "vault") ---
static func to_save(e: SimEntity) -> Dictionary:
	return e.vault.duplicate(true)

## Save sem o campo = cofre vazio. Escolhas que não resolvem mais (GameData.resolve_item) saem; sem nenhuma, o cofre aberto sorteia de novo.
static func from_save(e: SimEntity, d: Dictionary) -> void:
	e.vault = {}
	var r: Variant = d.get("vault", {})
	if not (r is Dictionary) or (r as Dictionary).is_empty():
		return
	var src: Dictionary = r
	e.vault = _clean(src)
	var ch: Array = []
	var raw: Variant = src.get("choices", [])
	if raw is Array:
		for iid in raw:
			if GameData.resolve_item(str(iid)):
				ch.append(str(iid))
	e.vault["choices"] = ch
	var c: Variant = src.get("carry", {})
	if c is Dictionary and not (c as Dictionary).is_empty():
		e.vault["carry"] = _clean(c)
		(e.vault["carry"] as Dictionary).erase("choices")

static func _clean(src: Dictionary) -> Dictionary:
	return {"marks": maxi(0, int(src.get("marks", 0))), "best_plus": clampi(int(src.get("best_plus", 0)), 0, Balance.PLUS_MAX),
		"source": str(src.get("source", "")), "ancestral": bool(src.get("ancestral", false)), "choices": []}

static func _note(sim: WorldSim, e: SimEntity, msg: String) -> void:
	if e == sim.player:
		Events.post(&"notification", msg)
