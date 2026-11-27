class_name QuestDef
extends Resource

enum Type { KILL, COLLECT, TALK, CRAFT, REACH, DEFEND, TASK }     ## DEFEND: levas repelidas no mapa `target_id` com o jogador na defesa (SiegeSystem)
## TASK: tarefa de introdução (`target_id` = tarefa de UnlockSystem.TASKS; progresso pelo estado do personagem)

@export var id: String = ""
@export var code: String = ""            ## código curto para citar a missão (Q1-07, Q2-R03); vem de QuestCodes.CODES, nunca escrito no catálogo
@export var title: String = ""
@export var description: String = ""
@export var giver_npc: String = ""        ## NPC que dá a quest
@export var turnin_npc: String = ""       ## NPC que recebe (vazio = o mesmo)
@export var type: Type = Type.KILL
@export var target_id: String = ""        ## monster_id / item_id / npc_id / item craftado / mapa ou lugar (REACH) / mapa defendido (DEFEND)
@export var also_counts: Array[String] = [] ## KILL: outros monstros que também contam (ex.: qualquer elfo)
@export var count: int = 1
@export var level_req: int = 1
@export var reward_xp: int = 50
@export var reward_gold: int = 20
@export var reward_items: Dictionary = {}  ## {item_id: count}
@export var give_items: Dictionary = {}    ## entrega: o NPC entrega isto ao aceitar (sai da bolsa se desistir)
@export var reward_title: String = ""      ## título de honra ao concluir (SimEntity.honor_title; janela do personagem e nome)
@export var reward_gear_tier: int = -1    ## >= 0: uma peça comum desse tier (GearCatalog.wearables) que a classe pode usar
@export var repeatable: bool = false       ## recompensa de quadro: pode repetir
@export var prereq_quest: String = ""
@export var prereq_all: Array[String] = [] ## quests extras exigidas (ramos que se juntam)
@export var excludes: Array[String] = []   ## escolha: fechada enquanto alguma destas está ativa ou concluída
@export var map_hint: String = ""          ## onde o objetivo está (texto)
@export var dialog_offer: String = ""
@export var dialog_progress: String = ""
@export var dialog_complete: String = ""

## Título com o código na frente ("Q1-07 · Praga Gelatinosa"); sem código = só o título.
func coded_title() -> String:
	return "%s · %s" % [code, title] if code != "" else title

func turnin() -> String:
	return turnin_npc if turnin_npc != "" else giver_npc
