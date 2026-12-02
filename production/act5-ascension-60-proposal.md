# Ato V — Ascensão até o 60 (PROPOSTA, não construída)

Rascunho de seção para o GDD `design/gdd/ato5-tributo-55-60.md` (§15 #1 fechada em 2026-12-03: SIM). Escrito no WP1 (class-designer).
**Nada disto está no código.** O usuário escolhe a opção antes de alguém construir.

## Hoje (medido no código, master 894e00a)
- Ascensão abre no 35 com a missão `hx_asc_<classe>`; pontos próprios `ASC_POINTS_PER_LEVEL` 3 por nível do 35 ao `ASC_MAX_LEVEL` 45
  + `ASC_QUEST_POINTS` 3 = **6 / 21 / 36** pontos (35 / 40 / 45).
- Teia de ascensão (`AscensionCatalog.NODES`): por classe ~105 nós no total do catálogo; skills de ascensão (42 no jogo) com maestria 0-5,
  portões de build (refinos 40/45, custo 3, `flag` lido pelo sistema da classe), barra com `ASC_SLOTS` 4 vagas (7, 8, 9, 0).
- Orçamento F5 (Ato II): +8% / +6% / +6% por degrau (35/40/45), **≤ ×1,215** no 45, por `ASC_BUILD_POWER`; sempre abaixo de 1/3 do ganho
  da teia. Bots: `AscensionCatalog.BOT_ORDER` + `ProgressionSystem.bot_spend_asc`. Save: só os nós comprados (`tree` com ids `<classe>_a_*`).

## Opções

| | A — "Mais pontos, mesmos nós" | B — "Dois refinos novos por build" (recomendada) | C — "Uma 5ª skill de ascensão" |
|---|---|---|---|
| Pontos 46-60 | `ASC_MAX_LEVEL` 60, 2 por nível = **+30** (66 no 60) | `ASC_MAX_LEVEL` 60, **2 por nível** = +30 (66 no 60) | 3 por nível = +45 (81 no 60) |
| Nós novos | 0 portões; só passivos de atributo/`%` no fim de cada espinha (3-4 por ramo, níveis 48-58) | por build **2 portões** (50 e 55; custo 3, `flag` novo lido pelo sistema da classe) + **1 portão no 60** (custo 4); no Geral 3 passivos (48/53/58). ≈ 24 × 3 + 8 × 3 = **96 nós** | B + **1 skill de ascensão nova por build** (nível 55) na barra |
| Skill / missão | nenhuma | nenhuma skill; missão **opcional** `hx5_asc_<classe>` (lateral do Ato V, Q5-L) que dá +3 pontos (nada trava sem ela) | skill nova + missão obrigatória `hx5_asc_<classe>`; 5ª vaga na barra (`ASC_SLOTS` 5) |
| F5 | +4% no total (passivos): ≤ ×1,26 no 60 | **+6% no 50/55 juntos e +4% no 60** = ≤ ×1,215 × 1,06 × 1,04 ≈ **×1,34** no 60, por `ASC_BUILD_POWER`; teto "1/3 da teia" no 60 (teia ATK×HP média ≈ ×2,0 no `web_probe --level=60`) | ≥ ×1,45; passa de 1/3 da teia: pede rebalanço da teia ou de chefes 55-60 |
| Bots | `BOT_ORDER` inalterado + passivos no fim | `BOT_ORDER[<classe>]` ganha os 3 portões por build na ordem 50 → 55 → 60, depois os passivos do Geral | igual a B + skill no `_slot_bot` (vaga 5) e `BotBrain` para a skill nova |
| Save | nada novo (ids `<classe>_a_*` novos; `sanitize` já ignora nó desconhecido) | idem; missão opcional = campo de quests de sempre | `ASC_SLOTS` 5 muda a barra salva: migração de save (mudança de esquema, volta ao usuário) |
| Arte / Blender | nenhuma | ícones dos nós (glifos, `make_icons`) | 24 skills × ícone + VFX + clipe; carga grande |
| Custo | P (½ dia) | M (2-3 dias: 72 refinos com regra, checks, sonda) | G (6+ dias, 24 mecânicas novas) |

## Recomendação: **B**
Dá "a ascensão continua" com escolha de verdade (refinos que mudam a mecânica da build, como os 40/45 do Ato II), sem mexer na barra,
sem migração de save e dentro de um F5 medido. A pede quase nada mas não muda o jeito de jogar; C estoura o orçamento e o slot de Blender
já é o gargalo do Ato V.

## Plano de B (se aprovado)
- `Balance`: `ASC_MAX_LEVEL` 45 → 60; `ASC_POINTS_PER_LEVEL_LATE` 2 (46-60) e `ASC_QUEST_POINTS_ACT5` 3 (missão opcional); `ASC_GAIN_LATE`
  [0,03 (50), 0,03 (55), 0,04 (60)]; flags `ASC5_<BUILD>_*` e os números de cada refino (nada solto nos sistemas).
- `AscensionCatalog.NODES[<classe>]`: 3 portões por build + 3 passivos do Geral; `BOT_ORDER` estendido; regra de cada `flag` no sistema da
  classe (`TitanSystem`, `NecroAscension`, `RangerAscension`, `DruidAscension`...).
- Missão `hx5_asc_<classe>` (WP10, código Q5-L*), TALK com o mestre de ascensão da classe na Concórdia.
- Sonda: `boss_probe --comp ... --tank_lock --asc_base --lvl=60` (80+ lutas por braço): ganho por build a ±3 p.p. da média das 24.
- Checks: `_check_asc60_points` (6/21/36 iguais até o 45, 66 no 60, +3 da missão opcional), `_check_asc60_nodes` (3 portões por build nos
  níveis 50/55/60, stats só de `Stats.STAT_KEYS`, toda `flag` lida por algum sistema), `_check_asc60_bots` (bot no 60 gasta tudo, nada
  acima do nível), `_check_ascension_bots`/`_check_asc_web_fill` estendidos, `web_probe --level=60` intacto (ascensão é teia à parte).
- Docs: GDD ato5 §6 (F5 estendida), §8.1, §9.1 (`ASC_MAX_LEVEL` deixa de ser "não muda"), `conteudo.md` (Ascensão 35/40/45 → até 60).
