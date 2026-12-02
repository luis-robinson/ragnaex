# Ato V — Ascensão até o 60: passivos de COMPORTAMENTO (proposta, não construída)

Complementa `production/act5-ascension-60-proposal.md`. Decisão do usuário (2026-12-03): pontos da opção A (`ASC_MAX_LEVEL` 60,
2 por nível do 46 ao 60 = +30, **66 no 60**), mas nenhum passivo novo é de atributo: cada um **cria um comportamento ou muda como
uma skill funciona** (exemplo do usuário: "Paladino abaixo de 50% da vida: a cura sai sem preparo, ou se lança sozinha a cada 10 s").
Escrito pelo class-designer. **Nada disto está no código.** Ids de skill conferidos em `skills_catalog.gd`/`classes_catalog.gd`
(master 894e00a); nada repete talento (`class_talents_catalog.gd`), nó de ascensão (`ascension_catalog.gd`) nem peça do 50
(`GearCatalog.LEG50`).

## 1. Estrutura e custo

- Por build, 3 passivos no ramo dela da teia de ascensão: níveis **50 / 55 / 60**, custo **4 / 5 / 6** (= 15).
- Por classe, 3 passivos no ramo **Geral**, todos a partir do **50**, custo **7** cada.
- Conta no 60: 36 (Ato II, já gastos) + 15 (linha da build) + 14 (**2 dos 3 gerais**) = 65 de 66; sobra 1 (4 com a missão opcional
  `hx5_asc_<classe>` da proposta, se existir), que vai para o que a build deixou de fora no 45 (Guardião e Templário têm 42 de conteúdo).
  O 3º geral custa 7: **não cabe**. Ritmo: 50 = 10 pontos (nó 50 + 6 guardados), 51 = 1º geral, 55 = nó 55 + guarda, 56-58 = 2º geral, 60 = nó 60.
- Ids: catálogo `<classe>_a5_<nome>` (na teia vira `<classe>_a_x_<classe>_a5_<nome>`, como os nós de hoje). Números em
  `Balance.ASC5_<PREFIXO>_<NOME>` (um dicionário por passivo); gerais: `ASC_MAX_LEVEL` 60, `ASC_POINTS_PER_LEVEL_LATE` 2,
  `ASC5_LEVELS` [50, 55, 60], `ASC5_BUILD_COST` [4, 5, 6], `ASC5_GENERAL_COST` 7, `ASC5_GENERAL_LEVEL` 50.

**Recomendação: comprar com pontos (não escolha exclusiva tipo talento).** A linha da build se compra inteira; a escolha está nos
gerais (2 de 3 pelo custo), e trocar é o reset de teia de sempre na cidade. Escolha exclusiva (`pick` + `group`) pediria regra nova
na teia de ascensão (hoje só a teia comum tem `pick`) e tiraria o "ganhei algo novo no 55/60" da build. Alternativa barata se o
usuário quiser mais escolha: gerais a 8 de custo (só 1 cabe sem a missão, 2 com ela).

## 2. Ganchos

**Reaproveitados** (zero código novo além dos números):
- `[CT]` = ganchos de talento num nó de ascensão (`skill_mods`/`effects`/`add`, `aura`) lidos por `ClassTalentSystem.refresh`.
  Efeitos de skill já existentes usados: `taunt root pull dot seed zone bounce hop_strikes combust wound_extend riposte summon
  mend_pct_of_dmg sunder stealth dash buff` (stats `thorns`, `cc_resist_pct`, `evasion` já estão em `Stats.STAT_KEYS`).
- `[FX]` = gatilho no formato de `PieceEffects` (`on_trigger`): eventos `block dodge kill cast:<id> hit:<id>`; ações
  `cast cd_reset cd_cut ricochet barrier heal_allies cleanse curse raise`, `icd`, `max_hits`.
- `[FLAG X]` = portão `flag` lido pelo sistema da classe (padrão dos refinos 40/45, `ProgressionSystem.asc_flag`): regra nova
  pequena dentro de um sistema que já existe.

**Novos ganchos (9)**:
| # | Gancho | O que faz (uma linha) |
|---|---|---|
| N1 | `ct` no nó de ascensão | `ClassTalentSystem.refresh` junta também os ganchos dos nós `<classe>_a_x_*` comprados (hoje lê só os `pick`). Só listas (`skill_mods`, `aura`): sem briga com os ganchos de valor único dos talentos. |
| N2 | `fx` no nó de ascensão | Nó com `fx` entra em `Stats.piece_fx` (o mesmo motor das peças do 50; chave de recarga `a5_<id>`, separada das peças). |
| N3 | `AscCond` + `cond_mods` + `when` | Avaliador de condição único: `hp_below`, `mp_above`, `ally_below` (r), `allies_below` (n, r), `buff` (id), `form`, `still_s`, `foes_on_me` (n, r), `foe_off_me` (r), no alvo `t_rooted`, `t_dots` (n), `t_sunder_full`, `t_behind`. `cond_mods` = `skill_mods` que só valem com a condição (lido em `apply_mods`); `when` = a mesma condição num gatilho `fx`. |
| N4 | `auto_cast` | No tick de 0,5 s de `ClassTalentSystem.tick`: com a condição, lança a skill sozinho (`LegendEffects.legend_cast`), `every` s ou `uses_cd` (gasta a recarga real), mira `self`/`ally_low`/`foe`, `power` %. Só se o personagem conhece a skill; não lança atordoado, montado sem `mountable` ou em canal. |
| N5 | evento `kill:<skill>` | O abate guarda a skill que deu o golpe (último `_strike`/dano da skill) e dispara `kill:<id>` além de `kill`. |
| N6 | evento `ambush` | `ShadowSystem.on_ambush` (golpe saindo da furtividade) chama `PieceEffects.on_event(..., "ambush")`. |
| N7 | ação `extend` | `{"do": "extend", "buff": id, "s": x, "cap": y}`: estica um buff seu ativo até um teto. |
| N8 | ação `cast` com `at: "target"` | Lança no lugar do alvo do gatilho (hoje só `self`/`foe`). |
| N9 | `minion_save` | Em `ClassTalentSystem.before_hit`: golpe fatal mata a sua invocação mais perto no lugar e você fica com X% da vida (recarga). |

Regras novas em sistemas de classe (`[FLAG]`): **15** (lista no fim da §3).

## 3. Os passivos

Coluna **Ganho**: `D` = DPS de chefe com grupo (como a F5), `B` = só em bando/lacaios, `S` = sobrevivência/EHP, `G` = grupo.

### Paladino
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `paladin_a5_swift_grace` | Graça Ligeira | Vida < 50%: Imposição de Mãos sai sem preparo e sem MP. | pal_lay_hands | `ASC5_PAL_SWIFT_GRACE` {below 0,5, startup 0, mp_mult 0} | N3 | S +4% |
| `paladin_a5_vigil_hands` | Mãos Vigilantes | Você ou aliado a 15 m < 30% e a Imposição pronta: ela se lança sozinha nele (gasta a recarga). | pal_lay_hands | `ASC5_PAL_VIGIL_HANDS` {below 0,3, radius 15} | N4 | G -1 queda/luta em ~25% |
| `paladin_a5_marked_verdict` | Sentença Marcada | Golpe Sagrado que acerta: alvo Sentenciado, +8% de dano recebido por 4 s (1 vez/8 s; teto `MARK_TAKEN_CAP`). | pal_holy_strike | `ASC5_PAL_MARKED_VERDICT` {pct 8, time 4, icd 8} | FX hit -> curse | D grupo +2% |
| `paladin_a5_taunting_throw` | Escudo Provocador | Guardião 50: Escudo Ricochete provoca cada inimigo em que bate (2 s). | pal_shield_throw | `ASC5_PAL_TAUNTING_THROW` {taunt 2} | CT taunt | G (ameaça) |
| `paladin_a5_wall_answer` | Muralha que Responde | Guardião 55: bloquear com a Muralha de Escudo ativa solta um Golpe de Égide de graça (50%; 1/4 s). | pal_shield_wall, pal_aegis_slam | `ASC5_PAL_WALL_ANSWER` {power 50, icd 4} | FX block + when buff | D +3% |
| `paladin_a5_bastion_call` | Chamado do Bastião | Guardião 60: Aura do Bastião ligada e inimigo a 8 m mirando outro aliado: Provocar sai sozinho a cada 8 s (de graça). | pal_bastion_aura, pal_taunt | `ASC5_PAL_BASTION_CALL` {every 8, radius 8} | N4 (`foe_off_me`) | G alto, D 0 |
| `paladin_a5_wave_chain` | Golpe que Ondula | Cruzado 50: Golpe do Cruzado que acerta solta uma Onda Sagrada de graça (40%; 1 por lançamento). | pal_crusader_strike, pal_holy_wave | `ASC5_PAL_WAVE_CHAIN` {power 40} | FX hit max_hits 1 -> cast | D +3% |
| `paladin_a5_lunge_chain` | Estocada Encadeada | Cruzado 55: Estocada Sagrada que mata volta na hora (1/6 s). | pal_lunge | `ASC5_PAL_LUNGE_CHAIN` {icd 6} | N5 -> cd_reset | B, D +1% |
| `paladin_a5_steady_valor` | Valor Inabalável | Cruzado 60: com Valor ativo você não é atordoado, preso nem empurrado. | pal_valor | `ASC5_PAL_STEADY_VALOR` {cc_resist_pct 100} | CT buff | D +3% (chefe com controle) |
| `paladin_a5_bouncing_wrath` | Martelo Errante | Templário 50: Martelo da Ira ricocheteia em 1 inimigo a 6 m (40%). | pal_wrath_hammer | `ASC5_PAL_BOUNCING_WRATH` {pct 40} | FX hit -> ricochet | B, D +1% |
| `paladin_a5_dawn_ground` | Alvorada que Fica | Templário 55: Coluna da Alvorada deixa chão 4 s que pulsa (dano nos inimigos, cura 2% nos aliados). | pal_dawn_pillar | `ASC5_PAL_DAWN_GROUND` {time 4, pulse 1, power 0,25, heal_pct 2} | CT zone | D +2%, G |
| `paladin_a5_falling_wrath` | Ira que Desce | Templário 60: durante a Ira Vingadora, um Martelo dos Justos cai sozinho no inimigo mais perto a cada 3 s (60%). | pal_avenging_wrath, pal_righteous_hammer | `ASC5_PAL_FALLING_WRATH` {every 3, power 60} | N4 (`buff`) | D +5% |

### Berserker
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `berserker_a5_last_fury` | Fúria Derradeira | Vida < 35% e Fúria pronta: ela se lança sozinha (gasta a recarga). | ber_fury | `ASC5_BER_LAST_FURY` {below 0,35} | N4 uses_cd | S, D +1% |
| `berserker_a5_landing_cleave` | Queda Rachada | Salto Selvagem solta um Rachar de graça onde cai (80%). | ber_leap, ber_cleave | `ASC5_BER_LANDING_CLEAVE` {power 80} | FX cast -> cast self | D +1% |
| `berserker_a5_cleave_wings` | Rachar que Impulsiona | Cada inimigo que o Rachar acerta tira 1 s da recarga do Salto Selvagem (até 4 s). | ber_cleave, ber_leap | `ASC5_BER_CLEAVE_WINGS` {s 1, max_hits 4} | FX hit -> cd_cut | B (mobilidade) |
| `berserker_a5_bouncing_axe` | Machado Ricocheteante | Gêmeos 50: Arremesso Brutal ricocheteia em mais 1 inimigo (60%). | ber_throw_axe | `ASC5_BER_BOUNCING_AXE` {count 1, power 0,6} | CT bounce | B, D +1% |
| `berserker_a5_red_trail` | Rastro Rubro | Gêmeos 55: Investida de Lâminas põe o sangramento do Dilacerar em todos que atravessa. | ber_blade_rush, ber_rend | `ASC5_BER_RED_TRAIL` {dot = o do ber_rend} | CT dot | D +3% |
| `berserker_a5_storm_feeds` | Tempestade que Come | Gêmeos 60: cada abate durante a Tempestade de Lâminas a estica 0,5 s (até +3 s). | ber_bladestorm | `ASC5_BER_STORM_FEEDS` {s 0,5, cap 3} | FX kill + when buff -> N7 | B, D +2% (lacaios) |
| `berserker_a5_running_crack` | Rachadura que Corre | Executor 50: Racha-Terra põe 1 carga de rachadura em cada inimigo atingido. | ber_earthsplitter | `ASC5_BER_RUNNING_CRACK` {add 1} | CT sunder | D +3% |
| `berserker_a5_full_crack` | Rachadura Cheia | Executor 55: Fender Armadura em alvo com rachadura cheia zera o Golpe Avassalador (1/6 s). | ber_sunder, ber_overhead | `ASC5_BER_FULL_CRACK` {icd 6} | FX hit + when `t_sunder_full` -> cd_reset | D +3% |
| `berserker_a5_rolling_heads` | Cabeças Rolam | Executor 60: Decapitar que mata lança outro de graça (70%) no inimigo mais perto a 6 m (até 2 saltos). | ber_decapitate | `ASC5_BER_ROLLING_HEADS` {power 70, radius 6, hops 2} | N5 -> cast foe | B, D 0 |
| `berserker_a5_tiger_slip` | Bote Esquivo | Punhos 50: o próximo golpe direto em 1,5 s depois do Bote do Tigre é esquivado (dá Fúria do Punho e contra-ataque). | ber_tiger_pounce | `ASC5_BER_TIGER_SLIP` {evasion 100, time 1,5} | CT buff | D +2%, S |
| `berserker_a5_stance_burst` | Postura que Explode | Punhos 55: esquivar na Postura do Contra-Golpe solta uma Onda de Choque de graça (40%; 1/3 s). | ber_counter_stance, ber_shockwave | `ASC5_BER_STANCE_BURST` {power 40, icd 3} | FX dodge + when buff | D +3% |
| `berserker_a5_hundred_pull` | Cem Punhos que Puxam | Punhos 60: Cem Punhos puxa os inimigos a 5 m para você antes do 1º soco (chefe não). | ber_hundred_fists | `ASC5_BER_HUNDRED_PULL` {radius 5} | CT pull | B, D 0 |

### Bispo
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `bishop_a5_urgent_heal` | Cura Urgente | Aliado a 15 m < 35%: Curar sai sem preparo. | bis_heal | `ASC5_BIS_URGENT_HEAL` {below 0,35, radius 15} | N3 (`ally_below`) | G |
| `bishop_a5_wandering_renew` | Renovar Errante | A cada 8 s Renovar sai sozinho (60%) no aliado mais ferido a 15 m sem ele. | bis_renew | `ASC5_BIS_WANDERING_RENEW` {every 8, power 60} | N4 ally_low | G |
| `bishop_a5_cleansing_nova` | Nova Purificadora | Nova Sagrada tira 1 efeito ruim do aliado mais ferido a 8 m (1/4 s). | bis_holy_nova | `ASC5_BIS_CLEANSING_NOVA` {icd 4} | FX cast -> cleanse | G |
| `bishop_a5_angel_cover` | Anjo que Cobre | Sacerdote 50: o Anjo Guardião põe Égide Divina sozinho em quem cair abaixo de 40% (1/12 s por anjo). | bis_choir_angel, bis_ward | `ASC5_BIS_ANGEL_COVER` {below 0,4, icd 12} | FLAG ChoirSystem | G alto |
| `bishop_a5_called_miracle` | Milagre Chamado | Sacerdote 55: 3+ aliados a 15 m < 50%: Milagre se lança sozinho (gasta a recarga). | bis_miracle | `ASC5_BIS_CALLED_MIRACLE` {n 3, below 0,5} | N4 uses_cd | G alto |
| `bishop_a5_mend_ground` | Remendo que Fica | Sacerdote 60: Remendo Sagrado deixa chão 5 s que cura quem está dentro (pulso 1 s, 25%). | bis_mend | `ASC5_BIS_MEND_GROUND` {time 5, pulse 1, power 0,25} | CT zone | G |
| `bishop_a5_absolving_hammer` | Martelo que Absolve | Iluminado 50: Martelo de Luz cura o aliado mais ferido em 40% do dano. | bis_hammer | `ASC5_BIS_ABSOLVING_HAMMER` {pct 0,4} | CT mend_pct_of_dmg | G |
| `bishop_a5_exorcism_chain` | Exorcismo em Cadeia | Iluminado 55: Exorcismo que mata lança outro de graça (70%) no inimigo mais perto a 6 m. | bis_exorcism | `ASC5_BIS_EXORCISM_CHAIN` {power 70, radius 6} | N5 -> cast foe | B |
| `bishop_a5_judged_fire` | Julgamento que Consome | Iluminado 60: Julgamento consome a queimadura do Condenar no alvo e causa na hora o que faltava (+20%). | bis_judgement, bis_condemn | `ASC5_BIS_JUDGED_FIRE` {bonus 20} | CT combust | D +4% |
| `bishop_a5_leap_shelter` | Salto Abrigo | Batalha 50: Salto da Fé dá barreira de 8% da vida a você e aliados a 8 m. | bis_faith_leap | `ASC5_BIS_LEAP_SHELTER` {pct 8} | FX cast -> barrier | G |
| `bishop_a5_hymn_guard` | Hino que Protege | Batalha 55: Hino de Batalha ativo: cada bloqueio cura os aliados a 8 m em 2% (1/1,5 s). | bis_battle_hymn | `ASC5_BIS_HYMN_GUARD` {pct 2, icd 1,5} | FX block + when buff -> heal_allies | G |
| `bishop_a5_divine_reset` | Martelo que Reabre | Batalha 60: Martelo Divino zera a recarga do Castigo do Escudo e da Martelada da Fé. | bis_divine_hammer, bis_shield_smite, bis_holy_blow | `ASC5_BIS_DIVINE_RESET` {} | FX cast -> cd_reset x2 | D +4% |

### Druida
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `druid_a5_shift_bloom` | Muda que Floresce | Entrar ou sair de forma lança Rebrotar de graça em você (1/10 s). | dru_bear_form, dru_wolf_form, dru_ent_form, dru_alpha_form, dru_bird_form, dru_regrowth | `ASC5_DRU_SHIFT_BLOOM` {icd 10} | FX cast:<forma> -> cast (chave de recarga única) | S |
| `druid_a5_thorn_snare` | Espinho que Prende | Espinhos prendem o 1º alvo 0,6 s (`CcDr` protege o chefe). | dru_thorns | `ASC5_DRU_THORN_SNARE` {root 0,6} | CT root | B |
| `druid_a5_root_spread` | Raiz que Alastra | Enraizar em alvo já preso lança outro de graça no inimigo mais perto a 6 m (1/6 s). | dru_entangle | `ASC5_DRU_ROOT_SPREAD` {radius 6, icd 6} | FX hit + when `t_rooted` | B |
| `druid_a5_oak_thorns` | Carvalho com Espinhos | Urso 50: Pele de Carvalho ativa: 25% do dano corpo a corpo recebido volta para quem bateu. | dru_oak_skin | `ASC5_DRU_OAK_THORNS` {thorns 25} | CT buff | D +2% |
| `druid_a5_stampede_taunt` | Estouro Provocador | Urso 55: Estouro provoca por 3 s todo inimigo que atravessa. | dru_stampede | `ASC5_DRU_STAMPEDE_TAUNT` {taunt 3} | CT taunt | G |
| `druid_a5_mountain_wakes` | Montanha Desperta | Urso 60: 4+ inimigos te mirando a 6 m: Fúria da Montanha se lança sozinha (gasta a recarga). | dru_mountain | `ASC5_DRU_MOUNTAIN_WAKES` {n 4, radius 6} | N4 (`foes_on_me`) | B, S |
| `druid_a5_open_claws` | Garras que Abrem | Lobo 50: Garras em alvo sangrando por você esticam o sangramento 1 s (até +4 s). | dru_claw | `ASC5_DRU_OPEN_CLAWS` {s 1, cap 4} | CT wound_extend | D +3% |
| `druid_a5_frenzy_wolf` | Frenesi da Matilha | Lobo 55: Frenesi chama 1 Lobo Espiritual por 8 s. | dru_frenzy (monstro de dru_spirit_wolves) | `ASC5_DRU_FRENZY_WOLF` {count 1, time 8} | CT summon | D +2% |
| `druid_a5_rampage_hops` | Fúria que Salta | Lobo 60: Fúria Selvagem salta de inimigo em inimigo (até 4 a 8 m), um golpe em cada; sozinho, todos no mesmo. | dru_rampage | `ASC5_DRU_RAMPAGE_HOPS` {hops 4, radius 8} | CT hop_strikes | D +2%, B |
| `druid_a5_swarm_hops` | Enxame que Muda | Xamã 50: quando o Enxame acaba ou o alvo morre, passa para 2 inimigos a 5 m (sem dano extra). | dru_swarm | `ASC5_DRU_SWARM_HOPS` {targets 2, radius 5} | CT seed (spread_dot, power 0) | B, D +1% |
| `druid_a5_grove_answer` | Bosque que Responde | Xamã 55: a cada 6 s Rebrotar sai sozinho (70%) no aliado mais ferido abaixo de 50% a 15 m. | dru_regrowth | `ASC5_DRU_GROVE_ANSWER` {every 6, below 0,5, power 70} | N4 ally_low | G |
| `druid_a5_bird_quick` | Asas Ligeiras | Xamã 60: na forma de Pássaro Arcano, Chuva Estelar e Ciclone saem sem preparo. | dru_bird_form, dru_starfall, dru_cyclone | `ASC5_DRU_BIRD_QUICK` {startup 0} | N3 (`form`) | D +3% |

### Ranger
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `ranger_a5_anchor_retreat` | Recuo Ancorado | Recuar dispara uma Flecha Âncora de graça (60%) no inimigo mais perto a 12 m. | ran_disengage, ran_anchor | `ASC5_RAN_ANCHOR_RETREAT` {power 60, radius 12} | FX cast -> cast foe | S |
| `ranger_a5_quick_dressing` | Curativo Rápido | Vida < 40% e Curativo de Campo pronto: ele sai sozinho. | ran_field_dressing | `ASC5_RAN_QUICK_DRESSING` {below 0,4} | N4 uses_cd | S |
| `ranger_a5_planted_shot` | Tiro Plantado | Parado há 1 s: Tiro Poderoso atravessa todos na linha. | ran_power_shot | `ASC5_RAN_PLANTED_SHOT` {still_s 1} | N3 (`still_s`) | B, D +1% |
| `ranger_a5_frost_field` | Chão Gélido | Caçador 50: Flecha Gélida deixa chão de gelo de 3 m por 4 s (retarda 30%). | ran_frost_arrow | `ASC5_RAN_FROST_FIELD` {radius 3, time 4, slow 30} | CT zone | G, D +1% (gelo) |
| `ranger_a5_net_volley` | Rede e Saraivada | Caçador 55: Rede solta uma Saraivada de graça (50%) no inimigo mais perto. | ran_net, ran_volley | `ASC5_RAN_NET_VOLLEY` {power 50} | FX cast -> cast foe | D +2% |
| `ranger_a5_paired_hunt` | Caça em Par | Caçador 60: o mergulho do falcão manda o lince dar o Ataque da Fera no mesmo alvo (50%; 1/8 s). | ran_dive, ran_sic | `ASC5_RAN_PAIRED_HUNT` {power 50, icd 8} | FLAG FalconSystem.dive | D +3% |
| `ranger_a5_chain_mines` | Minas em Cadeia | Atirador 50: Mina Explosiva que explode detona as suas outras armadilhas a 5 m (cada uma com o efeito dela). | ran_mine, ran_trap, ran_frost_trap | `ASC5_RAN_CHAIN_MINES` {radius 5} | FLAG TrapSystem.update_traps | B, D +2% |
| `ranger_a5_spotter_turret` | Torreta Observadora | Atirador 55: a torreta põe Foco Mortal no alvo dela a cada 8 s. | ran_turret, ran_mark | `ASC5_RAN_SPOTTER_TURRET` {every 8} | FLAG RangerAscension | D +3% |
| `ranger_a5_unblinking` | Olho que Não Pisca | Atirador 60: com Olho de Águia, Tiro na Cabeça sai sem preparo e cada acerto tira 2 s da recarga dele. | ran_deadeye, ran_headshot | `ASC5_RAN_UNBLINKING` {startup 0, s 2} | N3 + FX hit when buff -> cd_cut | D +4% |
| `ranger_a5_pinning_javelin` | Dardo que Prega | Lanceiro 50: Dardo de Caça prende o alvo 0,6 s. | ran_javelin | `ASC5_RAN_PINNING_JAVELIN` {root 0,6} | CT root | G |
| `ranger_a5_impale_drag` | Empalar e Arrastar | Lanceiro 55: Empalar puxa o alvo 4 m até você (chefe não). | ran_impale | `ASC5_RAN_IMPALE_DRAG` {dist 4} | CT pull | B |
| `ranger_a5_landing_shout` | Pouso Bradado | Lanceiro 60: Salto Dracônico ao pousar renova o Brado ativo e repete o pulso dele no grupo. | ran_dragon_jump, ran_shout_flame/frost/thunder | `ASC5_RAN_LANDING_SHOUT` {} | FLAG RangerAscension (Brados) | D +3%, G |

### Assassino
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `assassin_a5_back_step` | Volta às Sombras | Apunhalar pelas costas zera o Passo das Sombras (1/6 s). | ass_backstab, ass_shadowstep | `ASC5_ASS_BACK_STEP` {icd 6} | FX hit + when `t_behind` -> cd_reset | D +1% |
| `assassin_a5_shadow_parry` | Sombra Vigia | Com o clone da Sombra Gêmea vivo, o 1º golpe direto em você vai para o clone (0 de dano; 1 por clone). | ass_twin_shadow | `ASC5_ASS_SHADOW_PARRY` {} | FLAG ShadowSystem | S |
| `assassin_a5_last_shadow` | Última Sombra | Vida < 30% e Passo das Sombras pronto: ele sai sozinho para trás do inimigo mais perto e você fica furtivo 1,5 s. | ass_shadowstep | `ASC5_ASS_LAST_SHADOW` {below 0,3, stealth 1,5} | N4 uses_cd + N3 (stealth) | S |
| `assassin_a5_poison_fan` | Leque Envenenado | Lâminas 50: Leque de Facas põe o veneno da Lâmina Venenosa em cada alvo. | ass_fan, ass_poison | `ASC5_ASS_POISON_FAN` {dot = o do ass_poison} | CT dot | D +3% |
| `assassin_a5_evis_spread` | Eviscerar que Espalha | Lâminas 55: Eviscerar que consome 3+ venenos põe 2 venenos novos em cada inimigo a 4 m. | ass_eviscerate | `ASC5_ASS_EVIS_SPREAD` {min 3, n 2, radius 4} | FLAG WoundSystem.consume | B, D +1% |
| `assassin_a5_vanish_dance` | Dança ao Sair | Lâminas 60: o golpe que sai da furtividade lança a Dança da Morte de graça (60%; 1/10 s). | ass_vanish, ass_dance | `ASC5_ASS_VANISH_DANCE` {power 60, icd 10} | N6 -> cast self | D +4% |
| `assassin_a5_cross_guard` | Corte que Guarda | Duelista 50: Corte Cruzado abre 1 s de janela de aparar. | ass_cross_slash | `ASC5_ASS_CROSS_GUARD` {window 1} | CT riposte | D +2%, S |
| `assassin_a5_whirl_parry` | Turbilhão que Apara | Duelista 55: durante o Turbilhão de Aço você apara também projéteis de frente. | ass_steel_whirl | `ASC5_ASS_WHIRL_PARRY` {} | FLAG RiposteSystem.on_hit | S, D +1% |
| `assassin_a5_master_echo` | Golpe de Mestre Ecoa | Duelista 60: Golpe de Mestre com 3 de Ímpeto chama o clone por 2 s, que repete o golpe. | ass_master | `ASC5_ASS_MASTER_ECHO` {momentum 3, time 2} | FLAG ShadowSystem | D +4% |
| `assassin_a5_loaded_dice` | Dados Viciados | Corsário 50: Dados da Sorte: o pior resultado é rolado de novo (1 vez). | ass_dice | `ASC5_ASS_LOADED_DICE` {} | FLAG regra do efeito `dice` | D +2% |
| `assassin_a5_boarding_shot` | Abordagem a Tiros | Corsário 55: Gancho de Abordagem dispara um Tiro de Pistola de graça ao chegar. | ass_grapple, ass_pistol_shot | `ASC5_ASS_BOARDING_SHOT` {power 100} | FX cast -> cast foe | D +2% |
| `assassin_a5_flag_salvo` | Salva da Bandeira | Corsário 60: com a Bandeira Negra, uma Bordada sai sozinha a cada 4 s (40%) no inimigo mais perto. | ass_black_flag, ass_broadside | `ASC5_ASS_FLAG_SALVO` {every 4, power 40} | N4 (`buff`) | D +5% |

### Elementalista
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `elementalist_a5_guarding_elemental` | Elemental Guardião | Vida < 35%: o elemental passa sozinho ao modo proteger por 6 s e depois volta (1/30 s). | ele_asc_command | `ASC5_ELE_GUARDING` {below 0,35, time 6, icd 30} | FLAG ElementalSystem | S |
| `elementalist_a5_prism_blink` | Prisma que Abre | Prisma Elemental zera a recarga do Piscar. | ele_prism, ele_blink | `ASC5_ELE_PRISM_BLINK` {} | FX cast -> cd_reset | S |
| `elementalist_a5_flare_leap` | Choque que Salta | Choque Térmico ricocheteia em 1 inimigo a 6 m (60%). | ele_frost_flare | `ASC5_ELE_FLARE_LEAP` {pct 60} | FX hit -> ricochet | B, D +1% |
| `elementalist_a5_combust_seed` | Combustão que Semeia | Fogo 50: Combustão planta a Semente Ígnea em cada alvo que acerta. | ele_combustion, ele_ember_seed | `ASC5_ELE_COMBUST_SEED` {= números da Semente} | CT seed | D +3% |
| `elementalist_a5_meteor_ground` | Cratera Ardente | Fogo 55: Meteoro deixa chão em chamas 4 s (renova a queimadura). | ele_meteor | `ASC5_ELE_METEOR_GROUND` {time 4, pulse 1} | CT zone | D +2% |
| `elementalist_a5_fire_elemental` | Elemental Incendiário | Fogo 60: o elemental na forma de fogo lança a sua Onda de Chamas (40%) no alvo dele a cada 6 s. | ele_summon_fire, ele_flame_wave | `ASC5_ELE_FIRE_ELEMENTAL` {every 6, power 40} | FLAG ElementalSystem | D +3% |
| `elementalist_a5_shatter_nova` | Estilhaço Gelado | Gelo 50: Estilhaçar solta uma Nova de Gelo de graça (40%) no lugar do alvo. | ele_shatter, ele_frost_nova | `ASC5_ELE_SHATTER_NOVA` {power 40} | FX hit -> cast N8 | D +2% |
| `elementalist_a5_shared_armor` | Armadura Partilhada | Gelo 55: Armadura de Gelo vale também para o grupo a 15 m (50% da força). | ele_frost_armor | `ASC5_ELE_SHARED_ARMOR` {strength 0,5} | CT aura | G |
| `elementalist_a5_ice_ring` | Anel da Geleira | Gelo 60: Geleira deixa um anel de gelo 4 s; inimigo que cruza a borda fica preso 1 s (1 vez por inimigo). | ele_glacier | `ASC5_ELE_ICE_RING` {time 4, root 1} | FLAG TrapSystem (muralha com prisão) | G, D 0 |
| `elementalist_a5_static_step` | Passo Estático | Raio 50: Passo Relampejante deixa um Campo Estático de graça (60%) onde você chega. | ele_bolt_step, ele_static | `ASC5_ELE_STATIC_STEP` {power 60} | FX cast -> cast self | D +2% |
| `elementalist_a5_overload_arc` | Sobrecarga em Arco | Raio 55: durante a Sobrecarga, Faísca acerta até 3 alvos. | ele_overload, ele_spark | `ASC5_ELE_OVERLOAD_ARC` {max_targets 3} | N3 (`buff`) | B, D +1% |
| `elementalist_a5_called_thunder` | Trovão Chamado | Raio 60: durante o Senhor da Tempestade, um Trovão cai sozinho no inimigo mais perto a cada 3 s (50%). | ele_storm_lord, ele_thunder | `ASC5_ELE_CALLED_THUNDER` {every 3, power 50} | N4 (`buff`) | D +5% |

### Necromante
| id | Nome | Gatilho -> efeito | Skills | Números | Gancho | Ganho |
|---|---|---|---|---|---|---|
| `necromancer_a5_desperate_drain` | Dreno Desesperado | Vida < 40%: Drenar Vida sai sem preparo e cura 40% do dano (era 20%). | nec_drain | `ASC5_NEC_DESPERATE_DRAIN` {below 0,4, heal 0,4} | N3 | S |
| `necromancer_a5_bone_wall_rise` | Muralha que Ergue | Muralha de Ossos ergue 2 esqueletos por 6 s. | nec_bone_wall | `ASC5_NEC_BONE_WALL_RISE` {n 2, time 6} | FX cast -> raise x2 | D +1%, S |
| `necromancer_a5_minion_shield` | Servo Escudo | Golpe fatal: a sua invocação mais perto a 10 m cai no seu lugar e você fica com 20% da vida (1/90 s). | (todas as invocações) | `ASC5_NEC_MINION_SHIELD` {radius 10, hp 0,2, cd 90} | N9 | S alto |
| `necromancer_a5_useful_corpse` | Cadáver Útil | Invocador 50: Explosão de Cadáver que mata ergue 1 esqueleto por 8 s (até 3 por explosão). | nec_corpse_explosion | `ASC5_NEC_USEFUL_CORPSE` {time 8, max 3} | N5 -> raise | B |
| `necromancer_a5_king_command` | Rei que Comanda | Invocador 55: o Rei Esqueleto provoca os inimigos a 6 m dele a cada 8 s. | nec_skeleton_king | `ASC5_NEC_KING_COMMAND` {every 8, radius 6} | FLAG NecroAscension (IA da invocação) | S, G |
| `necromancer_a5_lich_curses` | Lich Maldizente | Invocador 60: o Lich põe Maldição da Fraqueza sozinho no alvo dele a cada 8 s. | nec_lich, nec_curse_weakness | `ASC5_NEC_LICH_CURSES` {every 8} | FLAG NecroAscension (IA da invocação) | D +2%, S |
| `necromancer_a5_soul_seed` | Alma Semeada | Ceifador 50: Rasgar Alma planta semente: em 5 s (ou na morte) estoura uma Colheita (40%) a 3 m. | nec_soul_rend, nec_harvest | `ASC5_NEC_SOUL_SEED` {time 5, power 0,4, radius 3} | CT seed | D +3% |
| `necromancer_a5_demon_reach` | Alcance do Demônio | Ceifador 55: na Forma Demoníaca, Ceifar avança 5 m até o alvo. | nec_demon_form, nec_reap | `ASC5_NEC_DEMON_REACH` {dist 5} | N3 (`form`) -> dash | D +2% |
| `necromancer_a5_endless_grim` | Ceifeiro Insaciável | Ceifador 60: Ceifeiro Sinistro que mata volta na hora (1/10 s). | nec_grim | `ASC5_NEC_ENDLESS_GRIM` {icd 10} | N5 -> cd_reset | B, D +1% |
| `necromancer_a5_flay_rot` | Açoite que Apodrece | Sombras 50: Açoite Mental põe Podridão no alvo. | nec_mind_flay, nec_rot | `ASC5_NEC_FLAY_ROT` {dot = o do nec_rot} | CT dot | D +3% |
| `necromancer_a5_soul_mend` | Alma que Remenda | Sombras 55: Sugar Alma cura também o aliado mais ferido em 30% do dano. | nec_drain_soul | `ASC5_NEC_SOUL_MEND` {pct 0,3} | CT mend_pct_of_dmg | G |
| `necromancer_a5_endless_plague` | Contágio Perpétuo | Sombras 60: inimigo com 3+ danos no tempo seus que morre lança Pandemia de graça (60%) onde caiu (1/4 s). | nec_pandemic | `ASC5_NEC_ENDLESS_PLAGUE` {dots 3, power 60, icd 4} | FX kill + when `t_dots` -> cast N8 | B, D +2% |

**Contagem de ganchos por passivo (96; um passivo pode usar dois)**: CT 29 · FX 25 (vários com `when` do N3) · N4 auto_cast 12 · N3 como gancho principal 9 ·
N5 kill:<skill> 5 · N6/N7/N8/N9 1/1/2/1 · FLAG 15. **Novos: 9 ganchos** (N1-N9; N1/N2 são encanamento, N3-N9 mecânica).
FLAGs (regras novas em sistema que já existe): ChoirSystem 1, FalconSystem 1, TrapSystem 2, RangerAscension 2, ShadowSystem 2,
WoundSystem 1, RiposteSystem 1, `dice` 1, ElementalSystem 2, NecroAscension 2.

## 4. Bots

- **Compra**: `ProgressionSystem.bot_spend_asc` ganha, depois do `BOT_ORDER` de hoje, a linha da build na ordem 50 -> 55 -> 60
  (comprar assim que o nível e os pontos deixam; guardar pontos para o próximo nó da linha vence o geral) e os 2 gerais de
  `AscensionCatalog.BOT_GENERALS["<classe>/<build>"]` (tabela nova, 2 ids por build; sem sorteio). Sugestão: tanques e curas
  pegam os de grupo/sobrevivência (Mãos Vigilantes + Graça Ligeira; Cura Urgente + Renovar Errante; Muda que Floresce + Espinho);
  DPS pegam o geral de dano + o de sobrevivência automático (Sentença Marcada + Mãos Vigilantes; Fúria Derradeira + Queda Rachada;
  Recuo Ancorado + Curativo Rápido; Volta às Sombras + Última Sombra; Prisma que Abre + Choque que Salta; Servo Escudo + Muralha que Ergue).
- **Funciona sem mudar o BotBrain** (a sim faz por eles): todo N4, todo CT/FX, todos os FLAG de invocação/torreta/anjo/armadilha.
- **Precisam de BotBrain** (`_fill_ok`/condições, como os de hoje):
  1. N4 com `uses_cd` (Mãos Vigilantes, Fúria Derradeira, Milagre Chamado, Montanha Desperta, Curativo Rápido, Última Sombra):
     o bot não deve lançar essa skill na mão fora de emergência (segura para o automático; senão a regra nunca dispara).
  2. `paladin_a5_bastion_call`: o tanque bot conta o Provocar automático antes de gastar o dele (`BotBrain._tank_pull`).
  3. `ranger_a5_planted_shot`: atirador bot para 1 s antes do Tiro Poderoso quando o chefe não o mira.
  4. N5 (resets no abate: Estocada, Decapitar, Exorcismo, Ceifeiro): preferir a skill em alvo abaixo de 25% da vida.
  5. `assassin_a5_vanish_dance` / Sombra: o bot Lâminas já usa Sumir; nenhuma mudança, só conferir na sonda.
  6. `berserker_a5_tiger_slip`, `assassin_a5_cross_guard`: lançar quando o alvo está batendo (o bot já tem `RiposteSystem.bot_wants`; reusar).
  7. Puxões (`pull`): bot não usa Cem Punhos/Empalar em chefe esperando puxar (o efeito já ignora chefe; só a nota).

## 5. Poder (estimativa, sonda manda)

Orçamento: hoje ≤ ×1,215 no 45; proposta B ≈ ×1,34 no 60 = **+10% em cima do 45** (+6% no 50/55, +4% no 60). Aqui: linha da
build ≈ +6 a +8% de DPS de chefe (ou o equivalente em grupo/EHP), 2 gerais ≈ +1 a +3%.

| Build | 50/55/60 (D) | Gerais (2 do bot) | Total D | Nota |
|---|---|---|---|---|
| Guardião | 0 / +3 / 0 | +2 | ≈ +5% | tanque: paga em ameaça + EHP do grupo (Chamado do Bastião, Mãos Vigilantes) |
| Cruzado | +3 / +1 / +3 | +2 | ≈ +9% | |
| Templário | +1 / +2 / +5 | +2 | ≈ +10% | **vigiar** Ira que Desce |
| Gêmeos | +1 / +3 / +2 | +2 | ≈ +8% | |
| Executor | +3 / +3 / 0 | +2 | ≈ +8% | 60 só vale em bando |
| Punhos | +2 / +3 / 0 | +2 | ≈ +7% | **abaixo** (60 sem valor de chefe); Bote Esquivo dá EHP alto |
| Sacerdote | G / G / G | G | ≈ 0% D | cura: **vigiar** Milagre Chamado + Anjo que Cobre (grupo pode ficar fácil demais) |
| Iluminado | G / B / +4 | +1 | ≈ +5% | **abaixo** em chefe solo-alvo; ganha em grupo (cura) |
| Batalha | G / G / +4 | +1 | ≈ +5% | metade do ganho é cura de grupo |
| Urso | +2 / G / B | +1 | ≈ +3% | tanque |
| Lobo | +3 / +2 / +2 | +1 | ≈ +8% | |
| Xamã | +1 / G / +3 | +1 | ≈ +5% | metade do ganho é cura |
| Caçador | +1 / +2 / +3 | +1 | ≈ +7% | |
| Atirador | +2 / +3 / +4 | +1 | ≈ +10% | **vigiar** (já é o de maior `ASC_BUILD_POWER`) |
| Lanceiro | G / B / +3 | +1 | ≈ +4% | **abaixo** |
| Lâminas | +3 / +1 / +4 | +1 | ≈ +9% | |
| Duelista | +2 / +1 / +4 | +1 | ≈ +8% | |
| Corsário | +2 / +2 / +5 | +1 | ≈ +10% | **vigiar** Salva da Bandeira (com `ass_c_flag` a bandeira dura 50% a mais) |
| Fogo | +3 / +2 / +3 | +1 | ≈ +9% | |
| Gelo | +2 / G / 0 | +1 | ≈ +3% | **abaixo** (controle e grupo; Anel da Geleira é 0 de dano) |
| Raio | +2 / +1 / +5 | +1 | ≈ +9% | **vigiar** Trovão Chamado |
| Invocador | B / S / +2 | +1 | ≈ +3% | **abaixo** |
| Ceifador | +3 / +2 / +1 | +1 | ≈ +7% | |
| Sombras | +3 / G / +2 | +1 | ≈ +6% | |

**Fora da faixa**: acima ("vigiar", ≥ +10%): Templário, Atirador, Corsário, Raio (todos por um N4 "chuva durante o buff":
mexer só em `every`/`power`). Abaixo (≤ +5% de dano): Punhos, Iluminado, Lanceiro, Gelo, Invocador, Urso (tanque, aceitável),
Guardião (tanque, aceitável). Para os de dano abaixo, o ajuste é `power`/`icd` nos números ou trocar o 60 por um passivo de chefe
(ex.: Punhos 60 -> Cem Punhos com 1 golpe extra por carga de Fúria). Curas: medir por `baixa`/`mortes` no `boss_probe --comp`, não por DPS.

## 6. Mostrar primeiro (os 5 mais "a cara da build")

1. **Mãos Vigilantes** (Paladino, geral) — o exemplo do usuário: a Imposição de Mãos salva o aliado sozinha.
2. **Ira que Desce** (Templário 60) — durante a Ira Vingadora, martelos caem do céu sozinhos.
3. **Fúria que Salta** (Lobo 60) — a Fúria Selvagem vira uma caçada saltando de presa em presa.
4. **Minas em Cadeia** (Atirador 50) — uma mina detona o campo inteiro de armadilhas.
5. **Servo Escudo** (Necromante, geral) — na hora de morrer, um servo morre por você.

## 7. Perguntas em aberto

1. Comprar com pontos (recomendado: linha inteira + 2 de 3 gerais) ou escolha exclusiva por linha como os talentos?
2. `auto_cast` com `uses_cd` gasta a recarga real (proposto) ou é um lançamento à parte, de graça, com recarga própria?
3. Lançamento automático precisa de aviso: número flutuante "(auto)" + o mesmo VFX da skill? (proposto sim; `game/` lê um evento).
4. Puxões (`pull`) nunca em chefe e em elite? (proposto: chefe não; elite sim).
5. A missão opcional `hx5_asc_<classe>` (+3) continua? Com ela sobram 4 pontos: ainda não dá o 3º geral (custo 7), de propósito.
6. Paladino Guardião e Templário já deixavam 6 pontos de fora no 45: com 1-4 de sobra no 60 ainda ficam de fora 2-5. Aceito?
7. Os "vigiar" (Templário, Atirador, Corsário, Raio) — cortar já no número (`power` 60 -> 45) ou esperar a sonda?
