# Calibração das Fendas (E6 parte A) — 2026-12-05

GDD `design/gdd/fim-de-jogo-60.md` §3 (calibração), §12 AC3/AC7/AC8, §14. Sonda nova: `tools/tests/rift_probe.tscn`.

## Sonda

`godot --headless --path . tools/tests/rift_probe.tscn -- --rift=<id>|all --level=L --trials=N [--comp=...] [--gear=act5|ancestral[:N]] [--paragon=N] [--limit=s] [--verbose] [--hp_x=k]`

- Grupo de 5 no 60 (padrão: paladin:guardiao, bishop:sacerdote, berserker, elementalist, ranger), lendário do Ato V do 60 (5 peças + armas do conjunto),
  5 poções de vida M + 3 de mana por membro, `HuntPotionSystem.bots_drink = false`.
- Líder = o próprio `Sim.player` (`RiftSystem.admits` só aceita o grupo do jogador) pilotado por um `BotBrain` da sonda (`RiftLeadBrain`):
  luta com o que está a 14 m com linha livre (ou bate no grupo), senão anda pelo grafo das estradas do mapa até o objetivo:
  eco → objetos de "use" (F, só ele, como o jogador) → pontos de "ache" → alvos de "mate" → 1º chefe → bando (peças de "junte") → Guardião.
  Os outros 4 são bots comuns seguindo o líder. Comando por `Sim.set_player_command`.
- Linha por luta `TRIAL` (tempo total, lixo+missões até o 1º chefe, 1º chefe, até o Guardião, Guardião, mortes, wipes, poções) e
  resumo `RIFT <id> L=<n> win=k/N min=<mediana> p25/p75 deaths wipes pots`.
- `STUCK` só fora de luta (as primeiras "travas" eram lutas longas de chefe, não caminho; nenhum ponto do mapa prendeu personagem).

## Constantes (antes → depois)

| Constante | Antes (GDD) | Depois | Por quê |
|---|---|---|---|
| `RIFT_HP_BASE` | 1,3 | **14,0** | nível 1 saía em 2,5-3 min (alvo 8-12) |
| `RIFT_HP_GROWTH` | 1,17 | **1,035** | com 1,17 (e com 1,08/1,055) o nível 10 passava de 17-42 min com Maestria 100 + 2 Ancestrais |
| `RIFT_ATK_BASE` | 1,1 | 1,1 | — |
| `RIFT_ATK_GROWTH` | 1,08 | **1,025** | mortes no 10 (29-78 por corrida com 1,05) |
| `RIFT_SPAWN_MULT` (novo) | — | **2,0** | densidade do bando (chefes no número do mapa); pouco efeito no tempo (o grupo mata em área), mais monstros na sala |
| `RIFT_BOSS_HP` (novo) | — | **0,5** | o Guardião levava 6 de 12 min no nível 1 |
| `RIFT_BERSERK_TIME_MULT` (novo) | — | **0,0** | eco sem fúria por tempo (D5, sem relógio): Eco de Amarante (120 s, ×20) e Durgash (128 s, ×20) viravam luta sem fim |
| `RIFT_ECHO_HP` (novo) | — | Eco de Amarante + 4 Sentidos, Durgash + 3 Estandartes: **0,4** | chefes de RAIDE com lacaios de escudo |

Multiplicadores: L1 vida ×14 (chefe ×7), dano ×1,1; L10 ×19,1 / ×1,37; L25 ×31,9 / ×1,99. Código: `RiftSystem.hp_mult_for`, `spawn_count`, `echo_hp`, `echo_def` (fúria).

## Resultados (mediana em min; L1 = lendário 60 sem Maestria; L10 = Maestria 100 + 2 peças Ancestrais)

| Fenda | L1 (alvo 8-12) | L10 (alvo 12-15) | Observação |
|---|---|---|---|
| rift_velthar | 7,5 (3/3; p75 7,8) | 11,1 (1/1, 14 mortes) | levemente rápido no 1 |
| rift_kharzun | 12,1 (2/2; p25 10,7) | 25,0 (1/1) | 10 longo (1 luta só; com crescimento 1,055 deu 18,9) |
| rift_lumeria | **0/3 (43 mortes)** | **0/1** | ABERTO — ver abaixo |
| rift_hive | 11,4 (3/3; p75 18,7) | 14,9 (1/1) | variância alta no 1 |
| rift_votive | 7,0 (3/3; p75 8,9) | 7,9 (1/1) | rápido (Campeão cai fácil) |

L1 das 4 Fendas jogáveis: mediana 7-12 min. L10 com o crescimento final: 1 luta por Fenda (pouca amostra). Rodadas: r5 (L1, HP 14/1,055,
chefes 0,5, sem a tabela do Durgash), r6 (Durgash 0,4 verificado: 2/2 em 10,7/12,1 min; antes 1/3), r7 (L10 com o crescimento final).

## AC8 (desempenho)

`sim_probe -- --rift=rift_velthar --rift_level=25 --tiers`: **1,33 ms/tick** (93 monstros, densidade 2,0) → RIFT_SPAWN_MULT 2,0 mantido.
Sem `--tiers` (os 67 mapas rodando, fora do jogo) 15 ms/tick: não é a condição do jogo.

## §14 (nível 25)

Não rodei uma Fenda inteira no 25. Pela fórmula: vida ×31,9 (chefe ×16), dano ×1,99 — o crescimento ficou bem mais lento que o do GDD
(1,17^24 = ×43 só no crescimento). Risco a acompanhar: com 1,035 o "teto prático" vem bem mais tarde; os % com teto (crítico, roubo de vida,
escudo) não foram medidos no 25. Seguimento: `rift_probe -- --rift=all --level=25 --paragon=300 --gear=ancestral:5`.

## Abertos (seguimento)

1. **rift_lumeria (Eco de Amarante) continua perdendo** depois de tirar a fúria e baixar a vida (0,4 × 0,5): 0/3 no 1, 43 mortes, Guardião
   30+ min. Com a fúria fora e vida ×7 (antes da tabela) ganhou 2/2 (11,2/18,6 min, 5-6 mortes) — pouca amostra; a piora com MENOS vida sugere
   mecânica de fase (Reflexos/`mob_echo_decoys`, `mob_echo_stage` aos 40%, cópias com `SHAZKA_DECOY_DMG`) que os bots não resolvem quando as fases
   chegam rápido. Próximo passo: `--why` (dano no grupo por fonte) no rift_probe e conferir `BotBrain` contra as cópias.
2. Durgash: a tabela 0,4 resolveu (2/2), mas a causa (aura dos Estandartes x escudo de 60%) não foi isolada.
3. L10 com 1 luta por Fenda; kharzun 25 min e votive 7,9 min fora da faixa. Rodar `--trials=3`.
4. Votive rápida nos dois níveis (Campeão Eterno): candidato a entrada própria em `RIFT_ECHO_HP` > 1.
5. A sonda usa a mesma ordem de objetivos sempre; o jogador real pode ser mais lento (fala com o eco, procura objetos).
