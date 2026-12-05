class_name AncestralSystem
extends RefCounted
## Sets Ancestrais e o Mestre das Fendas (GDD design/gdd/fim-de-jogo-60.md §3/§4/§6, D3/D6/D10; pacote E5). Sem estado.
## Contrato:
## - Catálogo: GearCatalog.ancestral_sets (24 conjuntos, raridade ItemDef.RARITY_ANCESTRAL, ids set_<classe>_anc_<build>_60).
## - Loja: o Mestre das Fendas (NPC de papel Balance.ANCESTRAL_VENDOR_ROLE, perto da Pedra na Concórdia) troca Marcas da Fenda
##   (Balance.ANCESTRAL_MARK) por peças (`price`: armadura ANCESTRAL_PRICE_ARMOR, arma ANCESTRAL_PRICE_WEAPON) e pela Chave da Fenda.
## - Aprimorar (D10): +1..+9 só aqui, só com Marcas (`plus_cost` = ANCESTRAL_PLUS_MARKS[N-1]), mesma cópia <id>+N de
##   GameData.plus_item e mesmos bônus por +; nunca quebra. O ferreiro recusa (ItemSystem.enhance_cost devolve "error").
## - Chave da Fenda (§4): `key_level` = maior nível aberto noutra Fenda − RIFT_KEY_GAP; RiftSystem.open_error aceita um nível
##   acima do aberto até lá se houver chave, e RiftSystem.open gasta 1 (`spend_key`). Só a Fenda de Vel'Thar existe hoje: a chave
##   só serve quando houver duas (E3/E4).
## - Guardião (§3): `guardian_drop` no RiftSystem.win: nível 1..RIFT_ACT5_DROP_UNTIL = 1 peça do conjunto do 60 da build; a partir
##   de RIFT_ANCESTRAL_DROP_FROM, RIFT_ANCESTRAL_DROP_PCT % de 1 peça Ancestral da build. rng da sim.
## - Bots: não compram (nota do E5); nada aqui é chamado pela IA e o _gear_bot nunca pede raridade 5.
## Ex.: `AncestralSystem.buy(sim, p, "anc_paladin_guardiao_head")`; `AncestralSystem.plus(sim, p, iid, -1)`.

## Conjunto Ancestral da build ({} via null = build sem conjunto).
static func set_of(class_id: String, build_id: String) -> SetDef:
	return GameData.sets.get(GearCatalog.ancestral_set_id(class_id, build_id))

## Mestre das Fendas a até ANCESTRAL_VENDOR_NEAR m de `e` (null = longe).
static func vendor_near(sim: WorldSim, e: SimEntity) -> SimEntity:
	if e == null or not sim.maps.has(e.map_id):
		return null
	for o: SimEntity in sim.maps[e.map_id]["entities"]:
		if o.kind == SimEntity.Kind.NPC and str(o.npc_data.get("role", "")) == Balance.ANCESTRAL_VENDOR_ROLE \
				and o.position.distance_to(e.position) <= Balance.ANCESTRAL_VENDOR_NEAR:
			return o
	return null

## Peças à venda para a classe de `e`: os conjuntos das builds dela (a build atual primeiro), armadura e depois armas.
static func offer(e: SimEntity) -> Array:
	var out: Array = []
	if e == null or e.class_def == null:
		return out
	var bids: Array = []
	if e.build_id != "":
		bids.append(e.build_id)
	for b in e.class_def.builds:
		if not (str(b["id"]) in bids):
			bids.append(str(b["id"]))
	for bid in bids:
		var sd := set_of(e.class_def.id, bid)
		if sd:
			out.append_array(sd.pieces)
			out.append_array(sd.alt_pieces)
	return out

## Preço em Marcas (arma, 2ª arma e mão secundária = ANCESTRAL_PRICE_WEAPON).
static func price(it: ItemDef) -> int:
	return Balance.ANCESTRAL_PRICE_WEAPON if it.slot in [ItemDef.Slot.WEAPON, ItemDef.Slot.OFFHAND] else Balance.ANCESTRAL_PRICE_ARMOR

static func marks(e: SimEntity) -> int:
	return int(e.inventory.get(Balance.ANCESTRAL_MARK, 0))

## Por que não compra ("" = pode).
static func buy_error(sim: WorldSim, e: SimEntity, item_id: String) -> String:
	var it: ItemDef = GameData.items.get(item_id)
	if it == null or not it.is_ancestral() or not (item_id in offer(e)):
		return "Peça indisponível para sua classe."
	if vendor_near(sim, e) == null:
		return "Fale com o Mestre das Fendas (Concórdia)."
	if e.level < it.level_req:
		return "Requer nível %d." % it.level_req
	if marks(e) < price(it):
		return "Faltam %d Marcas da Fenda." % (price(it) - marks(e))
	return ""

static func buy(sim: WorldSim, e: SimEntity, item_id: String) -> bool:
	var why := buy_error(sim, e, item_id)
	if why != "":
		_note(sim, e, why)
		return false
	var it: ItemDef = GameData.items[item_id]
	e.remove_item(Balance.ANCESTRAL_MARK, price(it))
	e.add_item(item_id, 1)
	_note(sim, e, "✦ ANCESTRAL: %s!" % it.name)
	return true

# --- aprimorar com Marcas (D10) ---------------------------------------------------------------------------------
## Marcas para levar a peça de +cur a +cur+1 (-1 = já no máximo).
static func plus_cost(cur: int) -> int:
	return int(Balance.ANCESTRAL_PLUS_MARKS[cur]) if cur >= 0 and cur < Balance.ANCESTRAL_PLUS_MARKS.size() and cur < Balance.PLUS_MAX else -1

## Por que não aprimora ("" = pode). slot >= 0: a peça vestida nesse slot; senão uma cópia da bolsa.
static func plus_error(sim: WorldSim, e: SimEntity, item_id: String, slot: int = -1) -> String:
	var it: ItemDef = GameData.items.get(item_id)
	if it == null or not it.is_ancestral():
		return "Só peça Ancestral."
	if vendor_near(sim, e) == null:
		return "Fale com o Mestre das Fendas (Concórdia)."
	var owned: bool = (e.equipment.get(slot) != null and e.equipment[slot].id == item_id) if slot >= 0 else e.has_item(item_id)
	if not owned:
		return "Você não tem esse item."
	var c := plus_cost(it.plus)
	if c < 0:
		return "Já está no máximo (+%d)." % Balance.PLUS_MAX
	if marks(e) < c:
		return "Faltam %d Marcas da Fenda." % (c - marks(e))
	return ""

## Aprimora UMA cópia em +1 (nunca quebra); devolve a versão nova (ou null).
static func plus(sim: WorldSim, e: SimEntity, item_id: String, slot: int = -1) -> ItemDef:
	var why := plus_error(sim, e, item_id, slot)
	if why != "":
		_note(sim, e, why)
		return null
	var it: ItemDef = GameData.items[item_id]
	var base: ItemDef = GameData.items.get(it.base_id, it) if it.base_id != "" else it
	e.remove_item(Balance.ANCESTRAL_MARK, plus_cost(it.plus))
	var nxt := GameData.plus_item(base, it.plus + 1)
	if slot >= 0:
		e.equipment[slot] = nxt
	else:
		e.remove_item(item_id, 1)
		e.add_item(nxt.id, 1)
	e.recompute_stats()
	Events.post(&"equipment_changed", e.id)
	_note(sim, e, "%s pronto!" % nxt.name)
	return nxt

# --- Chave da Fenda (§4) ----------------------------------------------------------------------------------------
## Maior nível que uma chave abre em `rid`: o maior aberto noutra Fenda − RIFT_KEY_GAP (0 = nenhum).
static func key_level(e: SimEntity, rid: String) -> int:
	var top := 0
	for r in MapsCatalog.RIFTS:
		if r != rid:
			top = maxi(top, RiftSystem.best(e, r))
	return maxi(0, top - Balance.RIFT_KEY_GAP)

## Uma chave deixa abrir `rid` no nível `level` (acima do aberto lá, até key_level).
static func key_opens(e: SimEntity, rid: String, level: int) -> bool:
	return e != null and e.has_item("rift_key") and level > RiftSystem.best(e, rid) and level <= key_level(e, rid)

## Gasta a chave se o nível passou do aberto (chamado no RiftSystem.open antes de abrir). true = gastou.
static func spend_key(e: SimEntity, rid: String, level: int) -> bool:
	if not key_opens(e, rid, level):
		return false
	e.remove_item("rift_key", 1)
	return true

static func buy_key_error(sim: WorldSim, e: SimEntity) -> String:
	if vendor_near(sim, e) == null:
		return "Fale com o Mestre das Fendas (Concórdia)."
	if marks(e) < Balance.RIFT_KEY_PRICE:
		return "Faltam %d Marcas da Fenda." % (Balance.RIFT_KEY_PRICE - marks(e))
	return ""

static func buy_key(sim: WorldSim, e: SimEntity) -> bool:
	var why := buy_key_error(sim, e)
	if why != "":
		_note(sim, e, why)
		return false
	e.remove_item(Balance.ANCESTRAL_MARK, Balance.RIFT_KEY_PRICE)
	e.add_item("rift_key", 1)
	_note(sim, e, "Chave da Fenda comprada.")
	return true

# --- Guardião (§3) ----------------------------------------------------------------------------------------------
## Peça que o Guardião de uma Fenda de nível `level` solta para `p` ("" = nada). Não entrega: só sorteia.
static func guardian_pick(sim: WorldSim, p: SimEntity, level: int) -> String:
	if p == null or p.class_def == null or p.build_id == "":
		return ""
	var pool: Array = []
	if level <= Balance.RIFT_ACT5_DROP_UNTIL:
		var sd: SetDef = GameData.sets.get(GameData.set_id_for(p.class_def.id, p.build_id, Balance.ACT5_SET_LEVEL))
		if sd:
			pool = sd.pieces + sd.alt_pieces
	elif level >= Balance.RIFT_ANCESTRAL_DROP_FROM and sim.rng.randf() * 100.0 < Balance.RIFT_ANCESTRAL_DROP_PCT:
		var an := set_of(p.class_def.id, p.build_id)
		if an:
			pool = an.pieces + an.alt_pieces
	if pool.is_empty():
		return ""
	return str(pool[sim.rng.randi() % pool.size()])

## RiftSystem.win: entrega a peça do Guardião ao jogador (bolsa). Devolve o id ("" = nada).
static func guardian_drop(sim: WorldSim, p: SimEntity, level: int) -> String:
	var iid := guardian_pick(sim, p, level)
	if iid == "":
		return ""
	p.add_item(iid, 1)
	var it: ItemDef = GameData.items[iid]
	if p == sim.player:
		Events.post(&"item_gained", p.id, iid, 1)
		Events.post(&"notification", "%s %s!" % ["✦ ANCESTRAL:" if it.is_ancestral() else "★ LENDÁRIO:", it.name])
	return iid

static func _note(sim: WorldSim, e: SimEntity, msg: String) -> void:
	if e == sim.player:
		Events.post(&"notification", "Mestre das Fendas: " + msg)
