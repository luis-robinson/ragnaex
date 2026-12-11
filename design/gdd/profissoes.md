# Profissões — Pesca e Mineração (com Lapidação)

> Status: **RASCUNHO PARA DECISÃO** (2026-12-11, pedido do usuário). Nada implementado. As perguntas abertas estão em §0,
> cada uma com a recomendação; nada é construído antes das respostas.
> Pedido: pesca que dá consumíveis; mineração cujas pedras viram gemas para encaixar em armas e armaduras.
> Liga com `GatherSystem` (colheita com F já existe, inclusive a forma `ore`), receitas (`RecipesCatalog`, forja/alquimia),
> `pocoes-de-caca.md` (consumíveis com buff), `cartas.md` (os 6 encaixes de carta são do PERSONAGEM; as gemas são outra
> coisa, ver P3), `casa-de-leiloes.md` (peixe e gema vendem lá).

## 0. Perguntas abertas (decisão do usuário)

**Decididas em 2026-12-11:** P3 = **b, engaste no personagem** (a peça diz quantos engastes valem); P5 = **a, um toque
no "Fisgou!"**. Abertas: P1, P2, P4, P6, P7 (valem as recomendações até o usuário dizer outra coisa).

| # | Pergunta | Opções | Recomendação |
|---|---|---|---|
| P1 | Profissão tem nível? | a) nível 1-100 por profissão, sobe fazendo · b) sem nível, só a faixa do mapa decide | **a**: dá progressão própria; o nível de profissão destrava águas/veios e receitas |
| P2 | Quantas ao mesmo tempo | a) todas · b) 2 de produção + coleta livre (WoW) | **a**: jogo single-player, sem motivo para travar |
| P3 | Onde a gema fica | a) **no item** (cada peça tem N engastes; trocar de peça leva as gemas junto) · b) **no encaixe do personagem** por slot (como as cartas; trocar de peça não perde) | **b** com o NÚMERO de engastes vindo da peça: o inventário hoje guarda itens por id (pilhas, sem dados por cópia); gema "dentro do item" exige item com dados próprios e muda o save (ver §3.5) |
| P4 | Tirar a gema | a) grátis, volta para a bolsa · b) custa ouro · c) quebra a gema | **b**: ouro baixo (o Lapidário tira), para trocar ter peso sem punir |
| P5 | Pesca: como | a) F na água + barra de tensão (apertar no tempo certo) · b) só F e esperar (como colher) | **a** curto e simples: um toque no "fisgou!", sem minigame longo |
| P6 | Bots | a) bots pescam e mineram (veem-se no mundo, vendem no leilão) · b) só o jogador | **a**: mundo vivo, e o leilão passa a ter gema e peixe |
| P7 | Quem faz a gema | a) nova profissão **Lapidação** (bancada do joalheiro) · b) a forja de hoje | **a**, ligada à Mineração (minerar dá a pedra bruta, lapidar dá a gema) |

## 1. Overview

Duas profissões de coleta e uma de produção:

- **Pesca**: em pontos de pesca nas margens (lago, rio, mar, brejo; tipos em §3.1), F lança a linha; depois de alguns segundos
  "fisgou!" e um toque no tempo certo puxa o peixe. Peixes viram **pratos** no Cozinheiro (ou direto): consumíveis de buff
  longo (comida), poções pequenas e iscas. Raros: peixe dourado (vende caro), baú afundado, um peixe-lenda por ato.
- **Mineração**: **veios** no mundo (já existem pontos `ore` na colheita; ganham tipos e tamanhos). F minera; sai minério
  (forja de hoje) e, às vezes, **pedra preciosa bruta** do tier do mapa.
- **Lapidação**: na bancada do **Lapidário** (NPC novo nas capitais), pedra bruta + ouro vira **Gema** de um tipo e tier.
  Gemas vão nos **engastes**: cada arma/armadura tem de 0 a 3 engastes pela raridade; a gema dá um stat.

## 2. Player Fantasy

"Paro na beira do lago entre uma caçada e outra, e saio com o jantar que me dá +5% de XP por meia hora." "Achei uma
Esmeralda bruta perfeita no fundo da mina de Kharzun: ela vira a gema que fecha o meu crítico." Uma pausa calma entre lutas,
uma meta paralela (o peixe-lenda, a gema perfeita) e um jeito de afinar a build que não depende só do saque.

## 3. Detailed Rules

**3.1 Pesca.**
- **Pontos de pesca**: marcados nos mapas com água (`MapsCatalog.FISHING[<mapa>]`: centro, raio, tipo de água
  `lake|river|sea|swamp|acid`, faixa de nível). O jogador fica perto da água (`FISH_NEAR` m) e aperta F (vara: item de bolsa,
  vendida pelo mercador, tiers por nível de profissão).
- **Ciclo**: lança (anim de lançar), espera `FISH_WAIT_MIN..MAX` s (boia na água, a sim sorteia), **"Fisgou!"** (som + boia
  afunda): apertar F nos próximos `FISH_HOOK_WINDOW` s puxa; antes = assusta e recomeça; depois = escapou. Levar dano ou
  andar cancela. Sem minigame longo (P5).
- **O que sai**: tabela por tipo de água × faixa do mapa (`FishingCatalog`): peixes comuns (comida), incomuns (poção),
  raros (vendem caro / ingrediente de prato forte), lixo (bota velha: vende 1), **baú afundado** (ouro, consumível, às vezes
  pedra bruta), e um **peixe-lenda** por ato (1 vez por personagem: título + troféu na casa).
- **Pratos**: o Cozinheiro (NPC; ou o Alquimista se não quiser NPC novo) cozinha: **comida** = buff longo `FOOD_BUFF_S`
  (30 min de jogo, 1 comida por vez, não soma com outra comida): +HP regen, +XP de monstro, +achado de ouro, +stat pequeno
  por build (FOR/AGI/INT...). Não substitui as poções de caça (outra vaga de buff).

**3.2 Mineração.**
- **Veios**: os pontos `ore` de hoje passam a ter tipo (cobre, ferro, prata, mitril, adamantina, aurora... por faixa) e um
  nível de profissão mínimo. F minera em `MINE_TIME` s (barra, como a colheita); o veio esgota e volta em `MINE_RESPAWN` s.
- **O que sai**: minério do tipo (material que a forja já usa ou novos) + chance `MINE_GEM_CHANCE` de **pedra bruta**
  (Rubi, Safira, Esmeralda, Topázio, Ametista, Diamante) do tier do mapa. Veio **rico** (raro, brilha) dá mais.

**3.3 Lapidação.**
- Bancada do Lapidário: `pedra bruta ×N + ouro → Gema` (`RecipesCatalog.gem_recipes`, laço tier × tipo, como as joias de hoje).
  Tiers: **Lascada** (1-20), **Polida** (20-40), **Brilhante** (40-55), **Perfeita** (55-60). Juntar 3 gemas iguais sobe um
  tier (com ouro).
- **Tipos** (stat por tier em `Balance.GEM_STATS`): Rubi = ATK/MATK, Safira = MP e regen de MP, Esmeralda = crítico,
  Topázio = velocidade de ataque, Ametista = DEF/MDEF, Diamante = HP. Cores lidas de cima: cada gema brilha na peça.
- Nível de profissão sobe lapidando; tier maior exige nível.

**3.4 Engastes** (P3 = b, recomendada).
- Cada peça tem `sockets` por raridade: comum 0, incomum 1, rara 1, épica 2, lendária 2, ancestral 3 (`Balance.SOCKETS_BY_RARITY`).
- O personagem tem **vagas de gema por slot de equipamento** (`SimEntity.gems[slot] = [gem_id, ...]`). Vale o número de
  engastes da peça vestida naquele slot: peça com menos engastes = as gemas a mais ficam **inativas** (guardadas), voltam a
  valer ao vestir peça com mais. Trocar de peça não perde nada.
- Encaixar: janela do personagem (C), arrastar a gema para o engaste. Tirar: no Lapidário, custa `GEM_REMOVE_GOLD` × tier (P4).
- Os stats das gemas entram em `Stats.compute` como os das cartas.

**3.5 Alternativa P3 = a (gema dentro do item)**: exige que cada cópia de item tenha dados próprios (hoje o item é um id;
o aprimoramento +N já é uma CÓPIA com id próprio). Seria preciso item com instância (`{"id": ..., "gems": [...]}`) na bolsa,
no equipamento, no depósito, no banco da guilda, na Casa de Leilões e no save, com migração dos saves. É uma mudança de
formato de save grande; por isso a recomendação é a P3 = b.

**3.6 Nível de profissão.** 1-100 por profissão (P1). XP por ação (`PROF_XP_*`), maior em águas/veios/receitas acima do seu
nível, quase nada bem abaixo. Destrava: vara/picareta melhor, águas e veios de tier, receitas. Mostrado na aba
**Profissões** (janela nova ou aba da C).

**3.7 Bots** (P6): bots à toa na cidade às vezes vão pescar no ponto mais perto ou minerar no caminho da caça; vendem o
excedente na Casa de Leilões. Bots encaixam gemas da faixa deles (regra simples por build: stat principal).

## 4. Formulas

- Espera da pesca: `t = rng(FISH_WAIT_MIN, FISH_WAIT_MAX) × (1 − bônus da vara)`.
- Raridade do peixe: peso da tabela × (1 + `FISH_LUCK_PER_LEVEL` × (nível_prof − nível_água)), só para cima.
- Pedra bruta: `chance = MINE_GEM_CHANCE × (rico ? MINE_RICH_MULT : 1)`.
- Gema: stat = `GEM_STATS[tipo][tier]`; subir tier = 3 iguais + `GEM_UPGRADE_GOLD[tier]`.
- XP de profissão: `xp = PROF_XP_BASE × clamp(1 + (nível_alvo − nível_prof)/10, 0.1, 2.0)`.

## 5. Edge Cases

- Pescar montado: desce do cavalo (como colher). Em masmorra/instância: sem pontos de pesca.
- Bolsa cheia: o peixe cai no chão como saque.
- Gema numa peça de duas mãos: o slot da mão secundária fica com 0 engastes (as gemas dele ficam inativas).
- Druida/Necromante em forma: gemas valem (são do personagem).
- Save antigo: sem `gems`/`professions` = tudo zerado; itens antigos ganham engastes pela raridade (é dado do ItemDef).
- Leilão: gemas e peixes vendem; comida pronta também.

## 6. Dependencies

`GatherSystem` (F, barra, esgotar/voltar), `RecipesCatalog` (lapidação, cozinha), `ItemsCatalog`/`ItemDef` (`sockets`),
`Stats.compute` (gemas), `SaveSystem` (campos opcionais `professions`, `gems`), `AuctionSystem`, `BotBrain` (pausas de pesca/mina),
Blender: varas, picaretas, boia, veios por tipo, bancada do Lapidário, ícones das gemas/peixes/pratos (`item_icons`).
Novos sistemas: `FishingSystem`, `ProfessionSystem`, `GemSystem` (estáticos, sem estado próprio).

## 7. Tuning Knobs (`data/balance.gd`)

`FISH_NEAR` 3 · `FISH_WAIT_MIN/MAX` 4/12 s · `FISH_HOOK_WINDOW` 0,8 s · `FOOD_BUFF_S` 1800 · `MINE_TIME` 2,5 s ·
`MINE_RESPAWN` 120 s · `MINE_GEM_CHANCE` 0,08 · `MINE_RICH_MULT` 3 · `SOCKETS_BY_RARITY` · `GEM_STATS` · `GEM_UPGRADE_GOLD` ·
`GEM_REMOVE_GOLD` · `PROF_XP_BASE` · `PROF_MAX_LEVEL` 100 · `FISH_LUCK_PER_LEVEL`.

## 8. Acceptance Criteria

- AC1: pescar num ponto dá peixe em 5-15 s; apertar fora da janela perde; dano/andar cancela.
- AC2: cada ato tem ≥ 4 pontos de pesca e ≥ 6 veios com o tipo da faixa; peixe-lenda dá título uma vez.
- AC3: comida dá o buff por 30 min de jogo, uma de cada vez, e não ocupa a vaga das poções de caça.
- AC4: pedra bruta cai na taxa (sonda: 1 a cada ~12 veios); lapidar e subir tier funcionam; gemas somam no `Stats.compute`.
- AC5: trocar de peça não perde gema; peça com menos engastes desliga as a mais e religa ao voltar.
- AC6: save antigo carrega igual; novo guarda níveis, gemas e engastes.
- AC7: bots pescam/mineram e põem no leilão sem travar o mundo (tick ≤ orçamento).
- AC8: checks `--only=fishing,mining,gems,professions`; fotos da pesca, do veio, da bancada e da janela C com gemas.
