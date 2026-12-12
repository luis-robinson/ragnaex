extends Node
## EventBus global. A simulação emite, a apresentação escuta.
## Nenhum sinal carrega nós — só ids e dados simples.
## A sim emite por `post`: com a sim rodando na thread (`deferring_sim`), o evento entra numa fila e sai na thread
## principal em `flush` (na ordem, com o mapa que estava rodando), porque quem escuta mexe em nós.

var deferring_sim: Object = null           # WorldSim rodando fora da thread principal (null = emite na hora)
var _queue: Array = []                       # [sinal, args, mapa]

func post(sig: StringName, ...args: Array) -> void:
	if deferring_sim != null:
		_queue.append([sig, args, deferring_sim.ticking_map])
		return
	callv(&"emit_signal", [sig] + args)

## Emite o que a thread da sim enfileirou (thread principal). `sim.ticking_map` volta ao mapa de cada evento.
func flush(sim: Object) -> void:
	var q := _queue
	_queue = []
	for ev in q:
		sim.ticking_map = ev[2]
		callv(&"emit_signal", [ev[0]] + ev[1])
	sim.ticking_map = ""

func pending() -> int:
	return _queue.size()

signal entity_spawned(entity)            # SimEntity
signal entity_despawned(entity_id: int)
signal entity_changed_map(entity_id: int, map_id: String)
signal damage_dealt(attacker_id: int, target_id: int, amount: int, crit: bool, blocked: bool, kind: String)
signal healed(source_id: int, target_id: int, amount: int)
signal asc_auto_cast(entity_id: int, skill_id: String)     # Ato V: passivo de ascensão lançou a skill sozinho (AscBehaviours.auto_cast)
signal entity_died(entity_id: int, killer_id: int)
signal entity_respawned(entity_id: int)
signal skill_cast(entity_id: int, skill_id: String, phase: String) # "startup" | "active" | "recovery"
signal skill_effect(skill_id: String, origin: Vector3, aim: Vector3, radius: float)
signal projectile_spawned(projectile)      # SimProjectile
signal projectile_removed(projectile_id: int)
signal hit_stop(frames: int, attacker_id: int, target_ids: Array)     # parada LOCAL: só quem bateu e quem apanhou (C2)
signal xp_gained(entity_id: int, amount: int)
signal level_up(entity_id: int, new_level: int)
signal item_gained(entity_id: int, item_id: String, count: int)
signal item_removed(entity_id: int, item_id: String, count: int)
signal loot_dropped(map_id: String, position: Vector3, item_id: String, count: int)
signal equipment_changed(entity_id: int)
signal paragon_changed(entity_id: int)     # Maestria do 60: nível ou pontos mudaram (ParagonSystem)
signal profession_changed(entity_id: int, prof: String, level: int, levels_gained: int)     # ProfessionSystem.add_xp
signal fishing_changed(entity_id: int, state: String)     # FishingSystem: "cast" | "bite" | "caught" | "early" | "escaped" | "cancel"
signal theme_dg_door(map_id: String)     # Masmorra Temática: o jogador andou no portal (ThemeDungeonSystem.portal): abre a janela da porta
signal rift_changed(map_id: String, state: String)     # Fendas do 60 (RiftSystem): "open" | "won" | "closed"
signal raid_changed(state: String)     # raides do 60 (M4; RaidGroupSystem/RaidLadderSystem): linked, unlinked, open, boss_down, wing, won, reset, closed
signal boss_transition(entity_id: int, state: String)     # R1 (M5, R-N2): chefe entra na transição ("hold") / volta ("done"; Vessaline Erguida)
signal council_changed(group: String, state: String)     # R1 (M5, CouncilSystem): "link" (Laço liga/desliga na Heroica), "reset", "down"
signal vault_changed(entity_id: int, state: String)    # Cofre da Concórdia (VaultSystem): "mark" | "open" | "claimed"
signal cards_changed(entity_id: int)       # Cartas de Monstro: encaixe mudou (CardSystem)
signal gems_changed(entity_id: int)        # gemas: engaste mudou (GemSystem)
signal card_found(entity_id: int, card_id: String)     # carta caiu para alguém no mapa do jogador (baú brilhante)
signal quest_accepted(entity_id: int, quest_id: String)
signal quest_progress(entity_id: int, quest_id: String, current: int, needed: int)
signal quest_completed(entity_id: int, quest_id: String)
signal quest_abandoned(entity_id: int, quest_id: String)
signal system_unlocked(entity_id: int, system: String)     # introdução: sistema aberto (UnlockSystem)
signal crafted(entity_id: int, item_id: String, count: int)
signal mastery_changed(entity_id: int, skill_id: String, level: int)
signal chat_message(sender_name: String, text: String, channel: String)
signal notification(text: String)          # texto de sistema (ex.: "Nível 5!")
signal dialog_requested(npc_id: String)
signal potion_used(entity_id: int, slot: int)
signal recall_cast(entity_id: int, phase: String)   # volta à cidade (G): start | done | interrupted | cancel
signal blocked_hit(target_id: int)
signal guard_flanked(target_id: int)        # golpe por fora do arco enquanto segurava a guarda
signal shield_block(target_id: int, attacker_id: int, theme: String, parried: bool, from: Vector3)     # from = origem do golpe
signal buff_applied(entity_id: int, buff_id: String, duration: float)
signal trap_placed(trap_id: int, kind: String, pos: Vector3, radius: float, map_id: String)     # armadilha no chão (Ranger)
signal trap_removed(trap_id: int, triggered: bool)
signal tribute_changed(map_id: String, level: float, band: int, locked: bool)     # medidor do Tributo (≤ 1/s; ato5 §7.1.3)
signal tribute_threshold(map_id: String, threshold: int, up: bool)              # limiar 25/50/75/100 cruzado (na hora)
signal tribute_herald(map_id: String)                                           # o 100 chamou o Arauto para o mapa
signal tribute_fed(boss_id: int, map_id: String)                                # chefe alimentado (tribute_feed / Colheita)
signal creep_changed(map_id: String)     # biomassa do mapa mudou (CreepSystem; no máx. 1 vez por CREEP_TICK_S, ou na hora com set_region)
signal hazard_placed(map_id: String, pos: Vector3, radius: float, delay: float, skill_id: String)     # chefe: círculo de aviso que cai depois de delay s
signal ally_strike_placed(map_id: String, pos: Vector3, radius: float, delay: float, skill_id: String)     # golpe avisado de Suprema (aliado: aviso em areia, nunca vermelho)
signal storm_started(map_id: String, owner_id: int, skill_id: String, center: Vector3, radius: float, duration: float, follows: bool)     # tempestade de Suprema (StormSystem)
signal ultimate_ready(entity_id: int)                      # Carga Suprema encheu (HUD: brilho + som ult_ready)
signal ultimate_cast(entity_id: int, skill_id: String)    # a Suprema saiu (carga gasta)
signal dodged(entity_id: int)
signal raid_event(map_id: String, kind: String)          # investida (RaidSystem): start | arrived | retreat | repelled | retreated
signal siege_event(map_id: String, kind: String)         # cerco (SiegeSystem): harass | horn | repelled | scorch | fire_out
signal road_event_started(map_id: String, kind: String, pos: Vector3)     # evento de estrada (RoadEventSystem)
signal road_event_ended(map_id: String, kind: String, outcome: String)    # resolved | expired | failed | raid
signal boss_hatch(boss_id: int, count: int)     # ovos do ninho chocaram (MobSystem.hatch; Covil do Dragonete)
signal monster_shift(entity_id: int, form_id: String, phase: String)     # metamorfose (ShiftSystem): cast | done | revert | cancel
signal monster_emerged(map_id: String, position: Vector3)
signal gathered(map_id: String, node_index: int, entity_id: int)     # ponto de colheita esvaziou (volta depois)   # chefe saiu da água (respingo no lugar)
signal mount_changed(entity_id: int, mounted: bool)   # montou/desmontou (H, golpe ou dano)                # esquivou um golpe (Assassino)
signal party_invited(from_id: int, to_id: int)
signal party_changed(party_id: int)         # entrou/saiu/líder mudou/desfez (id do grupo afetado)
# Bots com Memória (RosterSystem/GuildSystem; contrato production/session-state/wave3-contract.md). Chat da guilda = chat_message canal "guild"
signal roster_changed()                      # algo do elenco mudou (afinidade, lembranças, nível, guilda, bot no mundo)
signal roster_memory(rid: int, kind: String)     # lembrança nova (salvou, grupo, abandonou, ajudou_pedido, perdeu_saque, corrida)
signal rival_news(rid: int, kind: String, text: String)     # level | boss | race_start | race_won | race_lost | race_expired
signal guild_invite(guild_id: String, from_name: String)     # convite da guilda do elenco (nível GUILD_LEVEL)
signal guild_changed(guild_id: String)       # guilda criada/entrou/saiu/membro mudou
signal bot_help_request(req: Dictionary)     # pedido de socorro novo (marca no minimapa)
signal bot_help_ended(req_id: int, outcome: String)     # helped | expired
# Banco da Guilda (GuildBankSystem; design/gdd/banco-da-guilda.md)
signal guild_bank_changed()                  # itens, ouro, patente, encomendas ou pedidos mudaram
signal guild_mission_back(notice: Dictionary)     # encomenda voltou: cartão à esquerda do minimapa (formato GuildBankSystem.notice_of)
# Campo de Caça da Guilda (ArenaSystem; design/gdd/arena-da-guilda.md)
signal arena_wave(wave: int, info: Dictionary)   # leva começou: {size, elite, boss, mod, mod_label}
signal pvp_changed(what: String)                   # Arena PvP: "start" | "fight" | "end" | "closed" | "shop" | "season"
signal arena_ended(summary: Dictionary)          # corrida acabou: {wave, reason, gold, cards, time, record, new_record, names}
# Prêmios de MVP (MvpSystem; design/gdd/mvp-premios.md)
signal mvp_award(entity_id: int, summary: Dictionary)     # o que um participante ganhou do Chefe de Mundo (MvpSystem.award)
signal mvp_changed(entity_id: int)                         # insígnias, coleção de montaria, escolha ou correio mudaram
# Momentos do Mundo (WorldBossSystem/ChainSystem; design/gdd/momentos-do-mundo.md, contrato wave5-contract.md A)
signal world_boss_warning(boss_id: String, map_id: String, seconds: float)     # aviso 2 min antes (chat de todos os mapas)
signal world_boss_spawned(boss_id: String, map_id: String)
signal world_boss_despawned(boss_id: String, map_id: String)                   # sumiu sem morrer (WORLD_BOSS_LIFE)
signal world_boss_killed(boss_id: String, participants: Array)                 # ids acima de WORLD_BOSS_SHARE_MIN
signal chain_step(chain_id: String, map_id: String, phase: String)             # started | arrived | fell | aborted | cleared | ended
signal world_mark(mark_id: String, on: bool)                                   # marca de mundo ligou/desligou (WorldState)
# Guerra de Guildas (GvgSystem; design/gdd/guerra-de-guildas.md; contrato wave6 §3)
signal gvg_phase(phase: String)                                   # prep | fight | end
signal gvg_plan_changed(side: String, plan_id: String, reason: String)
signal gvg_gate_broken(gate_id: String)                           # main_N | side_N | main_S | side_S
signal gvg_crystal_hit(side: String, pct: float)                  # vida do Cristal (0-1), a cada GVG_CRYSTAL_EVENT_STEP
signal gvg_order(side: String, order_id: String, from_id: int)
signal gvg_ended(winner_side: String, summary: Dictionary)        # resumo: GvgSystem.finish
signal gvg_cannon_fired(cannon_id: int, at: Vector3)              # tiro saiu (o jogo gira o cano e toca o som)
# Casa de Leilões (AuctionSystem; design/gdd/casa-de-leiloes.md; contrato production/session-state/auction-contract.md)
signal auction_sold(listing_id: int, item_id: String, count: int, gold: int)     # anúncio do jogador vendido (gold líquido, já na caixa)
signal auction_expired(listing_id: int, item_id: String, count: int)             # anúncio do jogador venceu: item na caixa
signal auction_changed()                                                         # pulso, anúncio, compra, cancelamento, retirada
