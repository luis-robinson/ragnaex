# Arenas PvP — duelos e equipes contra bots

> Status: **RASCUNHO PARA DECISÃO** (2026-12-11, pedido do usuário). Nada implementado. As perguntas abertas estão em §0,
> cada uma com a recomendação; nada é construído antes das respostas.
> Depende de `guerra-de-guildas.md` (personagem contra personagem já existe: `gvg_side`, `GvgBrain`), `bots-com-memoria.md`
> (elenco, rival, guildas de bots), `fim-de-jogo-60.md` (Maestria). Liga com `casa-de-leiloes.md` (a moeda não vende).

## 0. Perguntas abertas (decisão do usuário)

**Decididas em 2026-12-11:** P2 = **c, só no 60** (o PvP é fim de jogo); P5 = **a, Insígnias + loja**, sem equipamento PvP.
Abertas: P1, P3, P4, P6, P7 (valem as recomendações até o usuário dizer outra coisa).

| # | Pergunta | Opções | Recomendação |
|---|---|---|---|
| P1 | Formatos | a) 1×1, 2×2, 3×3 · b) só 1×1 e 3×3 · c) + 5×5 | **a**: 1×1 (duelo), 2×2 e 3×3; o 5×5 já é quase a GvG |
| P2 | Nível | a) todos sobem/descem para 60 (atributos de equipamento do 60) · b) faixas de 10 em 10 com escala · c) só no 60 | **b**: faixa do jogador (10-19, 20-29... 60), todos nivelados ao topo da faixa; dá PvP desde cedo |
| P3 | Equipamento | a) o seu, de verdade · b) equipamento igualado (molde por build) · c) o seu, com teto de raridade | **a** com a escala do P2: o que você juntou importa, como no WoW |
| P4 | Regras de PvP | a) multiplicadores só no PvP (dano, cura, controle com rendimento decrescente) · b) as mesmas regras do PvE | **a** (sem isso um atordoamento em cadeia ou um chefe de cura decide a luta) |
| P5 | Recompensa | a) moeda própria (Insígnia de Arena) + loja (títulos, montaria, cosméticos, consumíveis) · b) + equipamento PvP com stat próprio (resiliência) | **a**: sem equipamento PvP, para não criar uma segunda trilha de itens |
| P6 | Temporadas | a) sem temporada, classificação contínua · b) temporada de N horas de jogo com prêmio no fim | **b** com 20 h de jogo: título e montaria da temporada pelo pico de classificação |
| P7 | Quantas lutas | a) livre · b) cargas como o Campo de Caça (1 por X min de jogo) | **a** livre: a luta é curta e a moeda por luta cai depois da 10ª do dia de jogo |

## 1. Overview

Um **Mestre da Arena** em cada capital (Aldara primeiro) abre a janela **Arena**: o jogador escolhe o formato (1×1, 2×2,
3×3), forma o time com bots do grupo/guilda ou entra sozinho (a fila completa com bots do elenco) e luta contra um time de
**bots de outra guilda ou do elenco** (o rival aparece com frequência). A luta acontece numa **arena instanciada**
pequena (40-60 m, `MapDef.instance`), com pilares para se esconder e uma **runa de cura** no centro que reaparece. Vence quem
derruba o time inteiro; aos **3 min** um **círculo de fogo** fecha a arena (sem empate eterno). Cada luta mexe na
**classificação** (pontos tipo Elo por formato) e paga **Insígnias de Arena**, gastas na loja do Mestre.

## 2. Player Fantasy

"Desafiei o meu rival e ganhei no último segundo." O PvP é o lugar de provar a build: ler o adversário, guardar o dash
para o atordoamento, quebrar a linha de visão no pilar. Os bots têm nome, guilda e memória: perder para o mesmo Duelista
três vezes vira história, e o chat comenta.

## 3. Detailed Rules

**3.1 Fila.** Janela Arena → formato → **Entrar**. Sozinho em 2×2/3×3 = completa com bots do seu elenco/guilda pelo papel
que falta (tanque/cura/dano, mesma regra do bot líder). Adversário: um time de bots montado pela classificação (`ARENA_PVP_MATCH_SPREAD`),
de uma guilda de bots (`BotsCatalog.BOT_GUILDS`) ou do elenco; o **rival** entra em 1 a cada `ARENA_PVP_RIVAL_EVERY` lutas.

**3.2 Arena.** 3 mapas pequenos por rodízio (Blender, `build_pvp_arenas.py`): **Fosso de Aldara** (redondo, 4 pilares),
**Ponte de Kharzun** (comprida, queda nas pontas = sem queda: muro), **Jardim de Lumeria** (sebes baixas). Tudo plano (a sim é plana).
Entrada pelos dois lados, portões abrem depois de `ARENA_PVP_PREP_S` (15 s: buffs e posição).

**3.3 Luta.** Times = lados (`pvp_side`, o mesmo mecanismo do `gvg_side`: quem é do outro lado é hostil). Sem renascer.
Morto assiste. Poções: `ARENA_PVP_POTIONS` por luta (padrão 2). Invocações contam como do dono. Suprema (R) vale, carga
começa em 0. Aos `ARENA_PVP_SHRINK_S` (180 s) o círculo fecha até o centro em 60 s (dano % da vida por s fora).

**3.4 Regras só no PvP** (P4): dano × `PVP_DMG_MULT`, cura × `PVP_HEAL_MULT` (× o fator do formato `PVP_FORMAT_MULT`: 2x2/3x3 dano ×4, cura ×0,3, calibrado 2026-12-11; sem ele o time com curandeiro e tanque só caía no círculo); controle (atordoar, enraizar, lentidão,
medo) com **rendimento decrescente** por alvo: 100% → 50% → 25% → imune por `PVP_DR_RESET_S`. Execuções e
"% da vida máxima" de monstro não valem em personagem (já é regra de chefe/elite).

**3.5 Nível** (P2 = só no 60): a janela da Arena abre no nível 60 (`PVP_MIN_LEVEL`). Sem escala: cada um luta com o que
tem (equipamento, teia, talentos, ascensão, Maestria). Bots adversários são do 60 com equipamento da classificação deles.

**3.6 Classificação.** Um número por formato, começa em `PVP_RATING_START` (1500). Elo simples com `PVP_RATING_K`.
Faixas de nome (Bronze < 1600, Prata < 1800, Ouro < 2000, Mestre < 2200, Grão-Mestre). Bots têm classificação
própria e sobem/descem jogando entre si fora da tela (pulso barato, `ArenaPvpSystem.bot_season_tick`), para a tabela viver.

**3.7 Insígnias e loja.** Vitória `PVP_COIN_WIN`, derrota `PVP_COIN_LOSS`; depois da `PVP_COIN_DAILY_FULL`ª luta do dia de
jogo, metade. Loja: títulos por faixa, a montaria **Grifo de Bronze da Arena** (recolorido de um modelo existente),
estandarte nas costas, poções/elixires, Pedras de Engaste (liga com `profissoes.md`).

**3.8 Bots no PvP.** `PvpBrain` por cima do `BotBrain`, aproveitando o `GvgBrain` (papéis, foco de alvo): foco no curandeiro ou
no mais fraco, tanque provoca/separa, curandeiro se esconde no pilar, guarda o dash para sair do controle. Em time (2026-12-11):
foco único por lado com prioridade ao curandeiro e troca pegajosa (`PvpBrain.team_focus`), tanque na frente sem voltar ao cercado e sem guarda reativa
(`PVP_BOT_BLOCK`), curandeiro atrás do tanque (`healer_spot`), ninguém sai do círculo; números `PVP_BOT_*`. Três dificuldades
de bot pela classificação (tempo de reação e quão bem guardam o dash).

**3.9 Temporada** (P6): dura `PVP_SEASON_H` horas de jogo (save). No fim: título e montaria pelo pico; classificação volta
70% para 1500.

## 4. Formulas

- Elo: `E = 1 / (1 + 10^((Rb − Ra) / 400))`, `Ra' = Ra + K × (S − E)`, S = 1 vitória / 0 derrota; time = média do time.
- DR de controle: `dur = dur_base × PVP_DR[n]`, n = controles do mesmo tipo nos últimos `PVP_DR_RESET_S` s.
- Círculo: raio `r(t) = r0 × (1 − (t − 180)/60)`, dano/s fora `PVP_ZONE_PCT` % da vida máxima.

## 5. Edge Cases

- Jogador sai/fecha no meio: derrota, sem Insígnia. Bot do seu time desconecta? Não existe (sim).
- Empate (os dois últimos morrem no mesmo tick): derrota para os dois lados, sem perda de classificação.
- Invocação permanente / torreta: morre com o dono; não segura a vitória sozinha.
- Furtividade: revela ao levar dano e aos 150 s.
- Forma (Druida/Necromante): mantém; sai da forma não reabre a luta.
- Save: luta em andamento nunca vai no save; ao carregar, o jogador volta para a frente do Mestre.

## 6. Dependencies

`GvgSystem`/`GvgBrain` (lados hostis, papéis), `RosterSystem`/`GuildSystem` (adversários, rival, falas), `InstanceSystem`
(arena instanciada), `ParagonSystem` (Maestria conta), `Combat` (multiplicadores PvP, DR), `SaveSystem` (campo opcional `pvp`),
UI: `ArenaPvpUi` (janela do Mestre), placar no HUD, tabela de classificação.

## 7. Tuning Knobs (`data/balance.gd`, prefixo `PVP_*` / `ARENA_PVP_*`)

`PVP_DMG_MULT` 0,6 · `PVP_HEAL_MULT` 0,6 · `PVP_DR` [1,0, 0,5, 0,25, 0] · `PVP_DR_RESET_S` 15 · `ARENA_PVP_PREP_S` 15 ·
`ARENA_PVP_SHRINK_S` 180 · `PVP_ZONE_PCT` 5 · `ARENA_PVP_POTIONS` 2 · `PVP_RATING_START` 1500 · `PVP_RATING_K` 32 ·
`ARENA_PVP_MATCH_SPREAD` 150 · `ARENA_PVP_RIVAL_EVERY` 5 · `PVP_COIN_WIN` 30 · `PVP_COIN_LOSS` 10 · `PVP_COIN_DAILY_FULL` 10 ·
`PVP_SEASON_H` 20 · `PVP_MIN_LEVEL` 60.

## 8. Acceptance Criteria

- AC1: 1×1, 2×2 e 3×3 abrem, terminam e pagam; luta média 60-150 s com bots do mesmo nível (sonda `pvp_probe`).
- AC2: nenhuma build vence mais de 65% das lutas 1×1 contra a média das outras no 60 (sonda, 40 lutas por par).
- AC3: controle em cadeia: ninguém fica mais de 4 s seguidos sem agir (DR).
- AC4: classificação sobe/desce pelo Elo; tabela mostra os bots vivos; temporada fecha e paga.
- AC5: o círculo fecha toda luta até 4 min; nada de empate eterno.
- AC6: save sem `pvp` carrega igual; save com `pvp` guarda classificação, Insígnias e temporada.
- AC7: checks `--only=pvp`; fotos de cada arena, da janela e do placar.
