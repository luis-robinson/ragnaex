# Desempenho: medir o FPS, tela de carregamento entre mapas e mapas congelados

> Status: **APROVADA PARA IMPLEMENTAR** (decisões em §9; P0, P1, P2 e P4 feitas 2026-11-30) (2026-11-30, pedido do usuário: "criar uma spec
> para checar o FPS e formas de melhorar; talvez as áreas onde o jogador não está possam ser lazy loading"; depois: "tela de
> carregamento toda vez que o jogador entra numa masmorra ou outro mapa; congelar, sem avançar o tempo todo, só um pouco;
> painel por opção de linha de comando"). Nada implementado. Histórico: `docs/otimizacao.md`.

## 0. Linha de base medida hoje (2026-11-30, master 792fcef, máquina sem outro Godot aberto)

`--perf` (Aldara cheia, 1920x1080, janela fora da tela) e `sim_probe --ticks=1200 --phases --census`:

| O quê | Valor | Leitura |
|---|---|---|
| FPS / quadro | **26,8 / 37,3 ms** | era 59-110 em 2026-11-09; o mundo cresceu (Atos III e IV) |
| tick da sim | **13,0 ms** (sonda: média 12,5, p95 16,6, pior 22,1) | orçamento do AC-36 do Ato II era ≤ 10 ms |
| ticks por quadro | **1,97** | o quadro lento pede 2 passos de física; cada passo = 1 tick |
| espera do `Sim.sync` por passo | média 11,1 ms, pior 33,3 ms | a thread principal fica parada esperando a sim |
| scripts das views | 5,6 ms/quadro (76 bonecos visíveis) | 2º maior custo da thread principal |
| GPU / CPU de render | 8,0 / 2,1 ms | **não** é o gargalo |
| draws (cor / sombra / 2D) | 190 / 797 / 339 | ok |
| mapas na sim / entidades / bots | 59 / ~7.600 / 113 | todos carregados e simulados desde o boot |
| troca de mapa (`map_build`) | ~870 ms | travada visível ao passar por portal |

**Onde vai o tick (ms/tick, média por tick do mundo inteiro):**

| Grupo | ms/tick | Parte |
|---|---|---|
| Mapa do jogador (Aldara) | 2,83 | 22% |
| 16 campos/cidades **sem o jogador** com bots (Ruínas 0,92, Lumeria 0,72, Esporos 0,66, Estepe 0,58, Costa 0,58...) | ~8,8 | **68%** |
| 41 masmorras, fortalezas, interiores (sem bots: quase tudo dormindo) | ~1,3 | 10% |

Conclusão: o jogo está **preso na CPU da sim**, e ~3/4 dela vai para mapas que o jogador não vê, mesmo rodando só 1 tick em
cada 4 (`Balance.AWAY_MAP_EVERY`). O que custa nesses mapas são **bots caçando**. A espiral: tick de 13 ms a 60 Hz = 78% de um
núcleo; o quadro atrasa, a física pede 2 passos, a sim pede 26 ms por quadro, o FPS cai para ~27.

### Bancada P0 (2026-11-30, `--bench --bench_tag=base`, primeira rodada, linhas em `production/qa/perf/bench.csv`)

| Cena | FPS | 1% pior | tick (ms) | ticks/quadro | espera do sync (ms/quadro) | views (ms) | GPU (ms) |
|---|---|---|---|---|---|---|---|
| aldara | 27,8 | 18,1 | 12,8 | 1,95 | 21,9 | 5,0 | 10,7 |
| field_fight | 27,6 | 16,7 | 14,4 | 1,95 | 25,2 | 1,9 | 8,2 |
| siege | 26,8 | 17,2 | 12,9 | 1,99 | 22,0 | 4,2 | 9,1 |
| lumeria | 29,3 | 14,6 | 14,0 | 1,91 | 24,1 | 1,9 | 10,1 |
| dungeon | 46,0 | 26,9 | 13,3 | 1,30 | 15,0 | 1,1 | 6,2 |

Trocas de mapa (`build_ms`): Aldara → Ruínas 419, Ruínas → Porto 394, Porto → Lumeria 290, Lumeria → Catacumbas 178.
Leitura: até a masmorra (mapa pequeno, quase sem nada) fica em 46 FPS com 13 ms de tick: o custo é do resto do mundo. A thread
principal passa ~22-25 ms de cada quadro esperando a sim.

### P1 feita (2026-11-30)

Tela em toda troca de mapa do jogador + estado "chegando". `--zone_shot`: Aldara → Catacumbas 664 ms de tela (montagem 431 ms),
Aldara → Taverna 605 ms (montagem 39 ms; segura o mínimo de 0,6 s). Fotos em `production/qa/evidence/perf/zone/`. De quebra:
a dica da tela mostrava `{move}`/`{ui_skills}` crus (também no Carregamento do início); agora passa por `KeyBindings.fill`.
Desvio do texto de B5/edge cases: no `--headless` a tela roda igual (não há atalho próprio); quem pula a tela são as fotos/filmes/tours.

### P2 feita (2026-11-30): mapas congelados

`TierSystem` (core/sim/systems/tier_system.gd), ligado por `Sim.tiers_on` (o jogo liga; `--no_tiers` desliga; testes,
servidor e sondas: desligado, a não ser `sim_probe -- --tiers`). Com ele desligado a soma de conferência do `sim_probe` é a
mesma de antes (`f91c971a`, AC-7).

- **Quem roda**: o mapa do jogador, o de quem está no grupo dele e o do **Chefe de Mundo** avisado ou vivo. As exceções de
  Guerra de Guildas e corrida do rival saíram: a auditoria (C5) mostrou que a guerra sempre roda no mapa do jogador e a corrida
  do rival é só relógio, sem mapa.
- **Auditoria C5, o que foi tratado**: (1) bots saíam do mapa do jogador para um congelado e não voltavam (Aldara 14 → 3 bots
  em 5 min) → **decisão do usuário: trazer de volta** (`TierSystem.pump_bots`: mapa do jogador abaixo do `bot_population`
  dele puxa 1 bot da faixa de um vizinho congelado a cada recálculo, chegando pelo portal; `Balance.TIER_PUMP_PER_REFRESH`);
  (2) leva de investida/assédio congelada no mapa de um Chefe de Mundo o segurava para sempre → `WorldBossSystem.blocked`
  ignora mapa congelado; (3) mapa do Chefe de Mundo roda enquanto ele está avisado/vivo (`WorldBossSystem.event_map`);
  (4) o descongelar só roda spawners (não os relógios de investida/cerco/evento/cadeia, que pulariam até 120 s na chegada);
  (5) `party_catchup` não puxa bot para grupo só de bots com líder em mapa congelado.
- **Aceito sem mudar** (minor): conversa global fica com os bots do mapa do jogador; amigos do elenco sobem menos de nível
  (só ganham XP caçando); pedido de socorro de bot num mapa congelado mostra a situação parada; a biomassa do Ato IV avança só
  os 120 s; o assalto aliado do WorldState pausa.
- **Números** (`sim_probe`, 18.000 ticks = 5 min de jogo, jogador em Aldara): tick 13,6 → **2,0 ms**; bots em Aldara (média)
  6,8 sem congelar, 5,2 congelando sem trazer de volta, **6,3** com `pump_bots`.
- **Bancada** (`--bench`, janela, pares alternados; com camadas a bancada congela já na troca de cena, regime de jogo):

  | Cena | `--no_tiers` (2 rodadas) | camadas (2 rodadas) | tick (ms) antes → depois |
  |---|---|---|---|
  | aldara | 27,2 / 26,4 | **74,7 / 80,0** | 13,0 → 3,7 |
  | field_fight | 27,1 / 27,3 | **101,5 / 112,6** | 14,2 → 4,3 |
  | siege | 25,5 / 27,0 | **81,5 / 83,6** | 13,5 → 2,5 |
  | lumeria | 27,1 / 28,6 | **155,2 / 134,9** | 15,0 → 2,5 |
  | dungeon | 41,6 / 40,8 | **143,3 / 158,6** | 13,5 → 1,4 |

  Espera do sync: 22-27 → 0,04-0,5 ms/quadro. AC-1 (Aldara ≥ 58 FPS, tick ≤ 6 ms, ticks/quadro ≤ 1,1, espera ≤ 3 ms) e AC-2 (≥ 50 FPS; siege tick ≤ 10 ms) passam. AC-3 (tela ≤ 1,5 s):
  0,7-1,1 s na maioria, **Ruínas → Porto 1,9-2,0 s** e Porto → Lumeria 1,5 s ainda acima/na borda → P4 (pré-carga) fica como opção.
- **Testes**: `_check_sim_tiers` roda no FIM da suíte (mexe no mundo: monstros a mais na estepe, ids). Rodando antes, a média
  da teia no 55 (`_check_web_strength`, ATK x1,45 com alvo [1,45; 1,85]) caía da borda: o número está colado no piso e vira com
  qualquer mudança pequena do mundo do teste (ponto a rever na próxima calibração da teia).

### P4 feita (2026-11-30): modelos guardados entre mapas + vizinhos pré-carregados

Medido antes: o GLB do mapa é pouco (22-31 ms frio); o que pesava era que soltar todos os bonecos na troca tirava os kits do
cache do Godot e eles voltavam do disco (kit de classe ~45 ms frio, kit genérico ~20 ms; `load()` depois de soltar = frio).
`ModelCache` (game/world/model_cache.gd, só apresentação): `hold_loaded()` no começo do `_show_map` segura kits e modelos já
carregados; `prefetch(mapa)` no fim pede em thread (`ResourceLoader.load_threaded_request`) o GLB do cenário + monstros dos
spawners (com escolta/formas) + NPCs com modelo do mapa atual e dos vizinhos a 1 portal, e solta o resto (kits ficam sempre);
`poll()` no `_process`. `--no_model_cache` = como antes. Atrás da tela os bonecos nascem com 40 ms/quadro
(`main.ZONE_VIEW_BUDGET_MS`) e a tela espera só os que a câmera mostra (`main.ZONE_SETTLE_RADIUS` 35 m; o resto vem pela fila,
mais perto primeiro). Check `_check_model_cache`. Fases da troca na bancada (`fases: 1o_quadro montar bonecos`).

| Troca (tela, s) | sem cache | com cache | + 40 ms/quadro + raio 35 m |
|---|---|---|---|
| Aldara → Ruínas | 1,18 / 0,96 | 1,02 / 1,00 | **0,95 / 0,85** |
| Ruínas → Porto | 2,31 / 2,36 | 1,79 / 1,73 | **1,55 / 1,38** |
| Porto → Lumeria | 1,63 / 1,65 | 1,21 / 1,20 | **1,15 / 1,14** |
| Lumeria → Catacumbas | 0,83 / 0,81 | 0,69 / 0,70 | **0,60 / 0,60** |

No `--headless` a pré-carga em thread fica desligada (`ModelCache.threaded`): o renderizador falso não aguenta malha criada fora da thread principal (segfault no smoke); lá só segura o que já está carregado. Com janela, 6 rodadas da bancada sem nenhum erro de RID.
O Porto fica na borda do AC-3: 36-48 bonecos a até 35 m da chegada, ~20 ms cada (montar o kit + fundir as peças).

**Criação de boneco mais rápida (2026-11-30, pedido do usuário "para o Porto")**: medido por etapa (`KitModel.prof`, na linha
`fases` da bancada): na chegada ao Porto (32 bonecos) a fusão das peças (`KitModel._remerge`) era 345 ms (~11 ms por boneco),
equipar 70, aparência + instanciar + esconder + esqueleto ~50. A fusão remontava com `SurfaceTool` a geometria de cada boneco
mesmo quando as peças eram as mesmas de outro (só a cor muda). Agora `KitModel._group_arrays` guarda a geometria por grupo
(material + malhas na ordem; teto `GEO_CACHE_MAX` 600) e o boneco só refaz a cor do vértice, como o `RigidMerge` dos monstros.
O cache vive a sessão inteira (os kits ficam carregados pelo `ModelCache`, então as malhas são as mesmas). `--no_geo_cache` = como
antes. Check `_check_kit_geo_cache`. Bancada, pares alternados:

| Troca | sem cache de geometria | com |
|---|---|---|
| Ruínas → Porto (tela) | 1,14 / 1,09 s | **0,96 / 0,99 s** |
| — fusão das peças | 393 / 356 ms | 246 / 247 ms (aproveitamento ~46%) |
| Porto → Lumeria (tela) | 1,14 / 0,92 s | 0,98 / 1,03 s (ruído) |

O que sobra na fusão são as combinações novas de peças (bots com equipamento variado); depois disso o maior pedaço da troca é
montar o cenário (`montar` ~380 ms no Porto, `MapBuilder.build`), não os bonecos.

## 1. Overview

Três partes:

- **A. Medir sempre do mesmo jeito**: bancada `--bench` (5 cenas fixas, uma linha por cena, histórico em
  `production/qa/perf/bench.csv`) e painel de desempenho por opção de linha de comando (`--perf_hud`).
- **B. Tela de carregamento em toda troca de mapa** (portal, masmorra, casa, recall, cristal, portal do grupo): a mesma
  `LoadingScreen` do início cobre a montagem do mapa novo (hoje uma travada de ~870 ms sem aviso) e o descongelar (C).
- **C. Mapas congelados**: só o mapa do jogador roda (mais as exceções de §3.3 C1). Os outros ficam **parados**; ao entrar,
  durante a tela de carregamento, o mapa avança **um pouco** (no máximo `Balance.TIER_THAW_MAX_S`, padrão 120 s) e pronto.
  O mundo longe do jogador não evolui sozinho por horas.

## 2. Player Fantasy

"O mundo roda liso em qualquer cidade cheia." Trocar de mapa é um momento claro (arte da zona, nome, faixa de nível, como
um MMO clássico), e o mapa novo chega arrumado: monstros nos lugares, bots caçando, nada de loot velho. Nenhum golpe pega o
jogador enquanto a tela está na frente. 60 FPS no lugar de 27.

## 3. Detailed Rules

### 3.1 Parte A — bancada e painel

**A1. Bancada `--bench`** (dev, com janela; `game/dev/dev_runner.gd`, reaproveita o `--perf`): roda em sequência, no mesmo
processo, as cenas de `BENCH_SCENES` (lista no `dev_runner`, não é balanceamento):

| Cena | Onde | O que estressa |
|---|---|---|
| `aldara` | praça de Aldara | cidade cheia (a cena do §0) |
| `field_fight` | Ruínas, no spawner mais cheio, jogador batendo | briga em campo com bots |
| `siege` | Porto Esperança, Cerco Vivo com a maior leva nos portões (`perf_force_raid`) | investida + mapa de cidade |
| `lumeria` | praça de Lumeria | cidade do Ato III |
| `dungeon` | `dg_catacumbas` na sala do chefe | sala fechada, efeitos de chefe |

Cada cena espera assentar (`settle_s`, como o `--perf`), mede 10 s e imprime
`BENCH <cena> fps=<média> p1=<1% pior> frame_p95_ms= sim_tick_ms= ticks_per_frame= sync_avg_ms= views_ms= gpu_ms= draws= mem_mb= running_maps=`
e mais uma linha `BENCH map_change <de>-><para> screen_ms= build_ms= thaw_ms=` para uma troca por portal e uma por recall.
No fim acrescenta tudo em `production/qa/perf/bench.csv` com data, `git rev-parse --short HEAD`, resolução e `--gfx`.
`--bench=<cena,...>` roda só essas; `--bench_tag=<texto>` marca a rodada (`base`, `congelado`...).
Comparação (regra de `docs/otimizacao.md`): pares alternados base/novo, 2-3 rodadas; FPS absoluto só com a máquina calma.

**A2. Painel `--perf_hud`** (só opção de linha de comando; decisão 3 do usuário): canto superior com FPS, quadro (média e pior
de 1 s), tick da sim, ticks por quadro, espera do sync, draws, GPU e quantos mapas estão rodando / congelados. Texto refeito a
cada 0,5 s (nada por quadro). Sem tecla nem item de menu.

**A3. `PerfWatch`** grava também `ticks_per_frame`, `sync_avg_ms`, mapas rodando e os 3 mapas mais caros.

**A4. `sim_probe --census`** ganha a coluna `estado` (rodando/congelado) por mapa e um resumo `TIERS rodando=.. congelados=.. ms=..`.

### 3.2 Parte B — tela de carregamento entre mapas

**B1. Quando.** Toda vez que o **jogador** muda de mapa (`main._on_changed_map` com `e == Sim.player`), por qualquer
caminho: portal, entrada/saída de masmorra e de casa, recall, cristal, portal do grupo, morte com volta à cidade. Bots e
monstros trocando de mapa não mostram nada.

**B2. Como.** `main` cria a `LoadingScreen` (overlay `CanvasLayer` 100, a mesma do início) com `show_zone(<mapa novo>)`:
arte `assets/ui/loading/<mapa>.jpg` (interiores sem arte usam o degradê de entardecer que já existe), nome e faixa de nível.
Etapas novas no `STEPS` de troca (`map_thaw`, `map_build`, `views`), em quadros separados com `await`:
1. descongela o mapa na sim (C3) — feito **pela sim**, chamado na mesma passagem de portal (a sim não espera a tela);
2. `_show_map(map_id)` (monta o visual);
3. `_settle_views()` (bonecos de perto, como no início);
4. `finish()` (100%, segura e some).

**B3. Tempo mínimo e máximo.** A tela fica pelo menos `ZONE_SCREEN_MIN_S` (0,6 s, constante do `LoadingScreen`, não é
balanceamento; sem isso uma casa pisca a tela) e some assim que o mapa está pronto. Não há máximo: se a montagem falhar,
o erro vai ao log e a tela some mesmo assim (no jogo, ao contrário do início, não volta ao menu).

**B4. O jogador durante a tela ("chegando").** Na sim, o jogador que muda de mapa ganha o estado `arriving`
(`SimEntity.arriving_until = sim.time + Balance.ARRIVAL_MAX_S`): monstros não o escolhem como alvo, dano e controle não o
atingem, ele não anda nem lança (comandos ignorados). Sai do estado quando a apresentação chama `Sim.arrival_done()` (no
`finish()` da tela) ou quando `ARRIVAL_MAX_S` (5 s) passa, o que vier antes. Sem jogador (testes) nada muda. Bots do grupo
que atravessam junto não ganham o estado (a sim continua igual para eles).

**B5. Pré-carga do GLB do vizinho** (opcional, fase P4): só se a tela ficar mais de 1,5 s em alguma troca medida na bancada.
`ResourceLoader.load_threaded_request` dos `map_<zona>.glb` dos mapas a 1 portal, guardados até o jogador sair do mapa.

### 3.3 Parte C — mapas congelados

**C1. Quem roda.** `TierSystem` (novo, `core/sim/systems/tier_system.gd`, estático; estado em `m["frozen"]`, `m["frozen_at"]`)
decide, na troca de mapa do jogador e a cada `Balance.TIER_REFRESH_S`:

| Estado | Quais mapas | Roda |
|---|---|---|
| **Foco** | o mapa do jogador | todo tick |
| **Ativo** | mapa com membro do grupo do jogador; ou com evento ligado que conta para o jogador (Guerra de Guildas, corrida de chefe do rival); ou a até `Balance.TIER_NEAR_HOPS` portais do Foco (decisão 2 pendente; padrão **0** (decisão 2), porque a tela de carregamento já cobre a chegada) | a cada `AWAY_MAP_EVERY` (4) ticks, passo somado (como hoje) |
| **Congelado** | o resto | **não roda** |

Grafo de portais (só usado se `TIER_NEAR_HOPS` > 0): portais + `parent_map` + saídas de interior, montado no `GameData.load_all`.
Sem jogador (testes, futuro servidor) tudo é Foco: **o comportamento dos testes atuais não muda.**

**C2. Congelar.** `m["frozen"] = true`, `m["frozen_at"] = sim.time`. As entidades ficam na lista, paradas. Um mapa só
congela depois de `Balance.TIER_DEMOTE_S` (30 s) fora do Foco/Ativo (ir e voltar pela mesma porta não congela).

**C3. Descongelar com avanço curto** (decisão 1 do usuário). `TierSystem.thaw(sim, m)`:
`t = min(sim.time - frozen_at, Balance.TIER_THAW_MAX_S)`; uma passada O(entidades do mapa), **sem ticks de recuperação**:

1. **Spawners**: cada vaga vazia renasce se `t` cobre o `respawn` dela (F2); timers avançam `t`.
2. **Monstros vivos**: buffs/debuffs/dano no tempo com restante ≤ `t` acabam; os outros descontam `t`. Monstro ferido e sem
   alvo volta cheio e ao ponto do spawner só se `t` ≥ o tempo do leash (o mesmo que aconteceria jogando). Aggro some.
3. **Chão**: loot, projéteis, armadilhas, zonas e `hazards` com vida ≤ `t` somem; os outros descontam `t`.
4. **Bots**: vida/mana sobem a regeneração de `t` (até cheias), recargas descontam `t`, alvo some. **Sem XP, nível ou
   saque ganhos** e sem mudar de lugar: o bot continua onde estava (o avanço é pequeno de propósito).
5. Cooldowns de todos descontam `t`. `WorldState`/conquista já são globais.

Consequência aceita: o mundo longe do jogador **não evolui** enquanto ele está fora (bots não sobem de nível nem trocam de
mapa sozinhos lá). Os bots que vivem perto do jogador (no mesmo mapa e no grupo) continuam evoluindo normalmente.

**C4. Bots que estavam indo para outro mapa.** Bot que atravessa um portal para um mapa congelado entra nele e congela junto.
Bot preso a meio caminho não existe (a travessia é instantânea na sim).

**C5. Quem precisa de mapa longe vivo** (auditoria obrigatória na fase P2, lista inicial):

| Sistema | Lê mapa longe? | Tratamento |
|---|---|---|
| Grupo (`PartySystem`) | membro em outro mapa | mapa com membro = Ativo |
| Bots com Memória (rival, notícias, pedido de socorro) | rival caça/corre chefe longe; pedido de socorro de bot longe | corrida de chefe ligada = Ativo; pedido de socorro só sai de mapa rodando (a auditar se hoje vem de longe) |
| Guerra de Guildas | batalha num mapa próprio | guerra ligada = Ativo |
| Investida/Cerco (`RaidSystem`, `SiegeSystem`), eventos de estrada | relógio só com o jogador no mapa | sem mudança |
| Leilão (`AuctionSystem`) | não é por mapa | conferir se a "caça" dele lê bots de outros mapas |
| `BotBandSystem` (cidade com bots da faixa, `home_map`) | bots que voltam para casa | a auditar: com o mundo parado, a praça pode esvaziar/encher? |
| Missões que contam abates do mundo | a auditar | — |

## 4. Formulas

**F1. Custo do tick.**
`tick_ms ≈ C_foco + Σ_{m ∈ Ativo} C_m / AWAY_MAP_EVERY`, congelados = 0. `C_m` = custo de 1 tick cheio do mapa m
(`C_m/4` = número da tabela do §0).
- `TIER_NEAR_HOPS = 0`, sem grupo/evento, em Aldara: `2,83 + 0 ≈ 2,9 ms` (hoje 13,0).
- `TIER_NEAR_HOPS = 1` em Aldara (Floresta 0,43 + Ruínas 0,92 + Mata 0,15 + Praia 0,39 + Gruta 0,04 + Catacumbas 0,06 +
  interiores 0,05): `2,83 + 2,04 ≈ 4,9 ms`.
- Pior caso esperado: Kharzun com investida e grupo de 4 bots: ~4-7 ms.

**F2. Renascimentos no descongelar.** Por spawner: `n = min(vagas_vazias, floor((timer + t) / respawn))`; o resto vira o timer.
Exemplo: spawner de 5 com 3 vazias, `respawn` 12 s, timer 4 s, `t` = 120 s → `floor(124/12)` = 10 → enche as 3, timer 0.

**F3. Regeneração no descongelar.** `hp = min(max_hp, hp + regen_hp_s × t)` (o mesmo regen fora de combate da sim).

**F4. Orçamentos.** `ticks_per_frame = sim_ticks / frames` (alvo ≤ 1,1 com vsync 60); `sync_avg_ms` = espera média por passo.

## 5. Edge Cases

- **Teleporte para mapa congelado** (cristal, recall, portal do grupo, morte): igual a portal; descongela na troca, tela na frente.
- **Ir e voltar pela mesma porta**: o mapa de origem só congela depois de `TIER_DEMOTE_S`; voltar antes = nada a descongelar.
  A tela aparece nas duas trocas (mínimo 0,6 s cada).
- **Volta depois de horas**: avança só `TIER_THAW_MAX_S`. Monstros mortos com `respawn` > 120 s (chefes, elites) continuam mortos
  até o relógio deles fechar rodando. Isso é intencional: quem matou o chefe e saiu não o encontra vivo de novo de graça.
- **Bot do grupo do jogador ficou em outro mapa**: o mapa dele fica Ativo; o catchup do grupo já existente o traz.
- **Golpe/projétil a caminho quando o jogador atravessa**: o jogador está em `arriving`; o projétil é do mapa antigo e não o acha.
- **`arriving` preso** (a tela travou, headless sem tela): cai sozinho em `ARRIVAL_MAX_S`. Headless/autostart/testes: a
  apresentação chama `arrival_done()` na hora (sem tela no `--headless`).
- **Fotos de revisão e tours** (`--tour`, `*_shot`, `*_film`): pulam a tela (a montagem continua síncrona, como hoje no
  autostart), para não aparecer o overlay nas fotos.
- **Save/load**: `frozen`, `frozen_at` e `arriving_until` **não** entram no save; ao carregar tudo nasce rodando e o 1º refresh
  congela. Formato do save inalterado.
- **Testes e servidor** (sem `Sim.player`): tudo Foco, nada congela, ninguém em `arriving`. Os checks novos criam o jogador.
- **`--no_away`** continua (tudo Foco); novo `--no_tiers` desliga só o congelamento (os congelados viram Ativo) para A/B.
- **Soma de conferência do `sim_probe`**: muda com o congelamento (mudança de comportamento). Com `--no_tiers`, idêntica à de antes.
- **Ato IV, biomassa (`CreepSystem`)**: avança `t` no descongelar com a mesma regra do passo somado (`creep_system.gd:183`).

## 6. Dependencies

- Sim: `WorldSim.tick` (laço de mapas, `away_every`), `PortalSystem` (troca de mapa, recall, home), `MobSystem` (spawners,
  leash, aggro: ignorar `arriving`), `Combat`/`_deal_damage` (imune em `arriving`), `LootSystem`, `TrapSystem`, `CreepSystem`,
  `PartySystem`, `RosterSystem`/`GuildSystem` (`design/gdd/bots-com-memoria.md`), `BotBandSystem`.
- Apresentação: `main._on_changed_map`/`_show_map`/`_settle_views`, `LoadingScreen` (etapas de troca, mínimo), `SimSync`,
  `PerfWatch`, `DevRunner` (`--perf`, `--bench`, `--perf_hud`), `Hud.on_map_changed` (o aviso "— <mapa> —" sai depois da tela).
- Docs ao implementar: `docs/otimizacao.md` (seção nova), `.claude/docs/ragnaex/desempenho.md` (`--bench`, `--perf_hud`,
  `--no_tiers`), `.claude/docs/ragnaex/comandos.md` (tela de carregamento também na troca de mapa), `docs/DESIGN.md`
  (regras: "mapa longe fica parado e avança até 2 min na volta" e "jogador chegando é intocável"),
  `bots-com-memoria.md` (rival/socorro só de mapa rodando).

## 7. Tuning Knobs (em `data/balance.gd`, salvo onde dito)

| Constante | Padrão | Faixa segura | O que muda |
|---|---|---|---|
| `TIER_THAW_MAX_S` | 120 | 30-300 | quanto o mapa avança ao descongelar; mais = mapa mais "vivido", menos = mais igual a quando saiu |
| `TIER_NEAR_HOPS` | 0 | 0-1 | 1 = vizinhos também rodam (+~2 ms em Aldara), útil só se a decisão for não congelar vizinhos |
| `TIER_DEMOTE_S` | 30 | 10-120 | tempo fora antes de congelar |
| `TIER_REFRESH_S` | 5 | 2-10 | recálculo de quem roda (além da troca de mapa) |
| `ARRIVAL_MAX_S` | 5 | 2-10 | teto do estado `arriving` se a tela não avisar |
| `AWAY_MAP_EVERY` | 4 (existe) | 4 | não mexer (passo maior muda combate; decidido em 2026-11-07) |
| `ZONE_SCREEN_MIN_S` (`LoadingScreen`, apresentação) | 0,6 | 0,3-1,0 | tela mínima por troca |

## 8. Acceptance Criteria

Medidos com `--bench` em pares alternados (base `--no_tiers` / novo), 1920x1080, máquina calma:

1. **AC-1** `aldara`: FPS ≥ 58 (vsync 60), `sim_tick_ms` ≤ 4, `ticks_per_frame` ≤ 1,1, `sync_avg_ms` ≤ 3.
2. **AC-2** `field_fight`, `lumeria` e `siege`: FPS ≥ 50; `siege`: `sim_tick_ms` ≤ 10 (como o AC-36 do Ato II).
3. **AC-3** troca de mapa: a tela cobre tudo (nenhum quadro do mapa velho/novo pela metade); `screen_ms` ≤ 1.500 por portal
   e por recall; aviso "— <mapa> —" depois da tela. Fotos em `production/qa/evidence/perf/` (portal, masmorra, casa).
4. **AC-4** `--bench` grava as linhas em `production/qa/perf/bench.csv` com hash e data; `--perf_hud` aparece (foto).
5. **AC-5** check `_check_sim_tiers` (`--only=tiers`): jogador em Aldara → Kharzun congelado e Aldara Foco; mapa congelado não
   muda posição/vida em 600 ticks; descongelar depois de 600 s avança só 120 s (F2 com o exemplo; loot de vida 60 s some, de
   vida 300 s fica com 180 s; chefe com `respawn` 600 s continua morto); bot do grupo em outro mapa = Ativo; `TIER_DEMOTE_S`
   respeitado; bots sem XP/nível novos.
6. **AC-6** check `_check_arrival`: jogador em `arriving` não é alvo nem toma dano/controle e não anda; sai por
   `arrival_done()` ou em `ARRIVAL_MAX_S`; bots nunca ficam em `arriving`.
7. **AC-7** `--no_tiers`: soma de conferência do `sim_probe` idêntica à do master de antes.
8. **AC-8** suíte (0 failed), smoke `--autostart` sem `SCRIPT ERROR`, `--path_shot` e `--return_check` ok, `band_probe` e
   `boss_probe` sem mudança (rodam sem jogador), `stuck_probe` 30 min sem bots presos novos.
9. **AC-9** jogo (olho): Aldara → Floresta → masmorra → recall → casa, voltar à Floresta depois de 10 min: tela em todas,
   nenhum golpe na chegada, Floresta com monstros nos lugares e sem loot velho.

### Fases (cada uma fecha com bancada antes/depois)

- **P0 — Medir** (Parte A). Sem mudar comportamento. Rodar a base e guardar no CSV.
- **P1 — Tela entre mapas + `arriving`** (Parte B). Sem congelar ainda; mede `screen_ms`/`build_ms`.
- **P2 — Auditoria** (C5) e **congelar/descongelar** (C1-C4), com `--no_tiers`; AC-5/7.
- **P3 — Views** (5,6 ms/quadro), só se AC-1/2 ainda falharem.
- **P4 — Pré-carga do GLB vizinho** (B5), só se `screen_ms` passar de 1,5 s.

## 9. Decisões do usuário

1. ~~Bots em mapas longe~~ → **congelar, com avanço curto** (sem progresso resumido de bot). Feito em C3 (2026-11-30).
2. **Vizinhos rodando?** Com a tela de carregamento, proposto **não** (`TIER_NEAR_HOPS = 0`: só o mapa do jogador + exceções;
   ~2,9 ms em Aldara). **Aprovado pelo usuário (2026-11-30).**
3. ~~Tecla do painel~~ → **só opção de linha de comando `--perf_hud`** (2026-11-30).
4. **Ordem**: P0 → P1 → P2 em sequência, uma bancada por fase. **Aprovado (2026-11-30).**
6. ~~Bots que saem para mapa congelado não voltam~~ → **trazer de volta** pelo portal, um por recálculo (2026-11-30). Feito em `TierSystem.pump_bots`.
5. Tela também nas casas (interiores)? Pedido: "toda vez que o jogador entra numa masmorra ou outro mapa" → sim, com o degradê
   (casas não têm arte própria) e mínimo de 0,6 s. Decisão minha, registrada; mudar se ficar chato.
