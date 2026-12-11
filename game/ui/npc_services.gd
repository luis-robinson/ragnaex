class_name NpcServices
extends RefCounted
## Serviço de um NPC (vende, guarda, forja...): ícone sobre a cabeça (EntityView), cor do nome e ícone no minimapa.
## Só apresentação: lê `npc_data.role` (MapsCatalog) e o id (tratador de montarias). Quest não é serviço: tem o "!"/"?".
## Ícones `assets/icons/service_<serviço>.png`, feitos por `tools/icons/make_icons.tscn -- --only=service` (SERVICE_ICONS).

## Papéis que viram serviço (a ordem é a da legenda).
const SERVICES := ["merchant", "storage", "smith", "alchemy", "trainer", "relic", "crystal", "board", "mount", "hunt", "auction", "rift", "rift_vendor", "lapidary", "pvp"]
const LABELS := {"merchant": "Mercador", "storage": "Depósito", "smith": "Ferreiro", "alchemy": "Alquimista", "trainer": "Mestre de Skills",
	"relic": "Relicária", "crystal": "Cristal", "board": "Quadro", "mount": "Montarias", "hunt": "Caçadas", "auction": "Leiloeiro", "rift": "Fendas", "rift_vendor": "Mestre das Fendas", "lapidary": "Lapidário", "pvp": "Arena"}
const NAME_COLOR := Color(1.0, 0.84, 0.42)       # nome de quem presta serviço (morador fica verde)
const HEAD_SIZE := 0.5                           # m: largura do ícone sobre a cabeça
const HEAD_GAP := 0.05                           # m no plano da tela: vão entre o topo do nome e o "!"/"?" ou o ícone (e entre os dois)
const MAP_SIZE := 15.0                           # px: ícone no minimapa (o mapa grande usa x1,4)

## Pilha sobre a cabeça, no plano da tela (billboard), em m a partir do pé do nome: o nome ocupa [lift, lift + name_h];
## "!"/"?" (mark_w x mark_h, centrado) e ícone (HEAD_SIZE x icon_h) nascem NO TOPO do nome, nunca por cima dele.
## Com marca e ícone, o ícone vai para a esquerda do "!" sem encostar. Devolve {"base", "icon_x", "top"} (m).
static func head_stack(name_h: float, lift: float, mark_on: bool, icon_on: bool, mark_w: float, mark_h: float, icon_h: float = HEAD_SIZE) -> Dictionary:
	var base := lift + name_h + HEAD_GAP
	var top := lift + name_h
	if mark_on:
		top = maxf(top, base + mark_h)
	if icon_on:
		top = maxf(top, base + icon_h)
	var icon_x := -(mark_w * 0.5 + HEAD_GAP + HEAD_SIZE * 0.5) if mark_on and icon_on else 0.0
	return {"base": base, "icon_x": icon_x, "top": top}

static var _tex := {}

## Serviço do NPC ("" = morador, guarda, quest).
static func service_of(npc: Dictionary) -> String:
	if str(npc.get("id", "")) in Balance.MOUNT_KEEPER_NPCS:
		return "mount"
	var r := str(npc.get("role", ""))
	return r if r in SERVICES else ""

static func icon(service: String) -> Texture2D:
	if service == "":
		return null
	if not _tex.has(service):
		var path := "res://assets/icons/service_%s.png" % service
		_tex[service] = load(path) if ResourceLoader.exists(path) else null
	return _tex[service]
