# Cartas de Monstro — Ato IV (níveis 50-55), 4ª leva: o Enxame

> Apêndice de `design/gdd/cartas.md` (mesmo formato de `cartas-ato2.md`; par: `cartas-ato3.md`). Status: **APROVADO pelo usuário 2026-12-02 (opção P (carta por ninhada), faixas B (T7), família `swarm`, sem `creep_def`; creche da Ninhada I em `MapsCatalog.ACT4_NURSERY` (+ Boca-de-Raiz II, achada pelo check de disponibilidade)) e implementado (worktree cards34)**; histórico do rascunho:
> (pedido 2026-12-02: "queue full Act III+IV card wave"; perguntas no fim). GDD do ato: `ato4-enxame-50-55.md` §3, §3.3 ("toda família com
> XP > 0 e spawner ganha carta", T6, família `swarm`), §6.6 (`MonsterDef.family`), §4.2/§8.4 (MVP faixa 5 = núcleo do Coro).
> Números: SÓ em `data/balance.gd`. Dados: `data/catalog/cards_catalog.gd`. Implementado 2026-12-02.

## Resumo

| | Opção P (recomendada): carta por ninhada | Opção F: carta por família |
|---|---|---|
| Cartas comuns | 18 (6 grupos de 3, G36-G41) | 6 (2 grupos) |
| Núcleos de monstro comum | 3 (as 3 sinapses, elites) | 2 (Sinapse, Tomados) |
| Núcleos de chefe | 7 (2 de campo, 2 de masmorra, chefe principal, Chefe de Mundo/MVP, raide) | 7 |
| **Total** | **28** | **15** |

A pergunta 1 decide entre P e F. O GDD do ato diz "missão **e carta** contam por família" (§3); a opção P muda isso para a carta
(a missão continua por família). Por que recomendo P: o Ato IV é feito de ninhadas I/II/III que **substituem** umas às outras no mapa
("o enxame aprendeu"); um grupo de 3 = as 3 ninhadas da mesma família transforma a adaptação do enxame em caçada ("falta a Ninhada III
do Roedor"), dá ao ato um tamanho parecido com o do Ato II (28 vs 37) e não precisa de regra nova no `CardSystem`. O custo de P está
em "Disponibilidade" abaixo: 4 cartas da Ninhada I perdem o lugar de nascer depois de S1/S2 e precisam de spawner fixo.

Quem tem carta (§3.1): todo monstro com XP > 0 do Ato IV, nos mapas `city_semeadura`, `field_living`, `field_spore`, `hive_core`,
`dg_brood`, `dg_digest`, `hive_heart`, na investida de S0 (`SEMEADURA_RAIDS`) e o Chefe de Mundo `boss_choir`. Ficam de fora (0 XP):
`gnawer_spawn`, `hive_egg`, `hatched_carapace`, `thresher_node`, `brood_node`, `chamber_node`, `mother_synapse`, `brood_leaper`,
`choir_lobe`, `pedestal_link`, `pedestal_shell`, `pedestal_hunger`, `pedestal_echo`.

## Faixas (vale para os Atos III e IV)

Hoje: `CARD_TIER_LEVELS = [10, 20, 30, 37, 49]` (T6 = 50+, posto pelo WP do Ato IV; nenhuma carta usa T6 ainda).

- **(A)** manter: Ato IV inteiro = **T6** (valores que já estão no `balance.gd`). Ato III = T5.
- **(B) Recomendado** (pergunta 1 de `cartas-ato3.md`): `[10, 20, 30, 37, 45, 49]` → T5 38-45, T6 46-49 (Ato III), **T7 50-55 (Ato IV)**.
  Uma coluna nova em toda lista, pela regra de escala do Ato II:

```
v(e, T7) = v(e, T6) + k(e) × s(e)
s(e) = v(e, T3) − v(e, T2)        (o passo do Ato I)
k(e) = 1    efeito sem teto (dano, vida, cura, ouro, XP, dash, procs de dano)
     = 0,5  efeito com teto ou de controle (dr_pct, low_dr, cdr, cc_resist_pct, evasion, block, family_def,
            ranged_def, speed_pct, mp_cost_pct, proc_stun)
```

| Símbolo | Tipo | Faixa | Descrição |
|---|---|---|---|
| `v(e, T6)` | float | 0,7-40 | valor do efeito `e` em T6 (hoje no `balance.gd`) |
| `s(e)` | float | 0,1-5 | passo do Ato I entre T2 e T3 |
| `k(e)` | float | {0,5; 1} | passo cheio ou meio passo |
| `v(e, T7)` | float | 0,8-45 | valor novo (resultado) |

**Faixa de saída**: finita e positiva (uma faixa a mais). Maior valor: `gold_pct` núcleo T7 = 45; maior defensivo: `low_dr` núcleo T7 = 30.
Pior caso com 2 núcleos defensivos: `dr_pct` T7 14 + `low_dr` T7 30 = 44 com pouca vida, **acima** do `DR_CAP` 40 → o teto corta em 40
(o teto existe para isso; nenhum núcleo do Ato IV dá `low_dr`, então o caso exige o Brutamontes do Ato II a 25 → 39, ou um `low_dr` T7 futuro).
`cc_resist_pct`: núcleo T7 40 + comum T7 16 + combo 10 = 66 → corta no `CC_RESIST_CAP` 50 (aceitável: é escolha de 3 encaixes).

**Exemplo**: `family_dmg` (comum) T6 16, s = 2, k = 1 → T7 = 18. `dr_pct` (núcleo) T6 13, s = 2, k = 0,5 → T7 = 14.

T7 proposto (índice 6, anexado a cada lista):

| `CARD_COMMON` | T6 → **T7** | | `CARD_CORE` | T6 → **T7** |
|---|---|---|---|---|
| family_dmg | 16 → **18** | | dr_pct | 13 → **14** |
| family_def / ranged_def | 12 → **13** | | kill_heal | 7 → **8** |
| proc_poison | 16 → **18** | | proc_stun | 6,5 → **7** |
| proc_slow | 18 → **20** | | hp_pct | 15 → **17** |
| regen_cut | 3,5 → **4** | | def_pct | 18 → **20** |
| crit | 3,5 → **4** | | atk_pct / matk_pct | 9 → **10** |
| thorns | 14 → **16** | | lifesteal | 7 → **8** |
| block | 5,5 → **6** | | cdr | 11 → **12** |
| cc_resist_pct | 15 → **16** | | crit | 8 → **9** |
| mp_regen_combat | 0,7 → **0,8** | | crit_dmg_pct | 35 → **40** |
| xp_pct | 8 → **9** | | aspd_pct | 15 → **17** |
| hp_pct | 7 → **8** | | dot_pct | 28 → **32** |
| def_pct | 8 → **9** | | low_dr | 27,5 → **30** |
| heal_taken_pct | 9 → **10** | | low_leech | 9 → **10** |
| speed_pct | 6,5 → **7** | | cc_resist_pct | 37,5 → **40** |
| dash_pct | 18 → **20** | | heal_pct / heal_taken_pct | 15 / 18 → **17 / 20** |
| evasion | 2,75 → **3** | | buff_pct / summon_time_pct | 35 → **40** |
| gold_pct | 16 → **18** | | pet_pct | 28 → **32** |
| mp_on_kill | 7 → **8** | | mp_cost_pct / mp_regen_combat | 16,5 / 1,6 → **18 / 1,8** |
| lifesteal | 1,75 → **2** | | frost / fire / storm_pct | 16 → **18** |
| | | | thorns / block | 35 / 11 → **40 / 12** |
| | | | speed_pct / evasion | 13 / 6,5 → **14 / 7** |
| | | | threat_pct / backstab | 40 / 18 → **45 / 20** |
| | | | gold_pct / leader_dmg | 40 / 18 → **45 / 20** |

Com (A) as tabelas não mudam e toda carta abaixo usa a coluna **Valor (A)** (= o T6 de hoje).

## Família nova (`CardsCatalog.FAMILY`)

`swarm` ("o Enxame"), já pedida no GDD do ato (§1.1, §3.3): só dado. Todos os ids de `ACT4_BROOD` com XP > 0 e os 7 chefes do Ato IV.
Mesmo aviso do `horde`/`festim`: ~100% dos abates do ato são `swarm` → uma carta de `family_dmg swarm` (Nó da Colmeia) e uma de
`family_def swarm` (Boi Tomado), nenhum combo com família. Texto: "o Enxame" precisa do ramo "o " no `describe` (ver `cartas-ato3.md`).

## Cartas comuns por grupo — opção P (G = grupo; bônus de 2 e de 3 somam)

| Grupo | Monstro (id) | Nível | Encaixe | Efeito | Valor (B, T7) | Valor (A, T6) | Nome da carta |
|---|---|---|---|---|---|---|---|
| **G36 Roedores** — 2: +6% vida · 3: +4% defesa e devolve 10% | gnawer_b1 | 50 | botas | speed_pct | 7 | 6,5 | Carta do Roedor |
| | gnawer_b2 | 52 | peito | def_pct | 9 | 8 | Carta do Roedor Couraçado |
| | gnawer_b3 | 54 | arma | proc_poison (mordida ácida) | 18 | 16 | Carta do Roedor Ácido |
| **G37 Saltadores** — 2: +1,5% esquiva · 3: +12% dash e +12% dano crítico | leaper_b1 | 50 | botas | dash_pct | 20 | 18 | Carta do Saltador |
| | leaper_b2 | 52 | cabeça | cc_resist_pct | 16 | 15 | Carta do Saltador Enraizante |
| | leaper_b3 | 54 | arma | crit | 4 | 3,5 | Carta do Saltador Duplo |
| **G38 Esporeiros** — 2: +7% mana · 3: +16% dano no tempo e +3% MATK | sporecaster_b1 | 52 | mão sec. | ranged_def | 13 | 12 | Carta do Esporeiro |
| | sporecaster_b2 | 53 | cabeça | mp_regen_combat | 0,8 | 0,7 | Carta do Esporeiro Nebuloso |
| | sporecaster_b3 | 54 | acessório | mp_on_kill | 8 | 7 | Carta do Esporeiro Pestilento |
| **G39 Couraças** — 2: +5% defesa · 3: −10% dano com pouca vida e devolve 8% | carapace_b1 | 50 | peito | hp_pct | 8 | 7 | Carta da Couraça |
| | carapace_b2 | 53 | mão sec. | thorns | 16 | 14 | Carta da Couraça Espinhenta |
| | carapace_b3 | 54 | arma | proc_slow | 20 | 18 | Carta da Couraça Rolante |
| **G40 Bocas-de-Raiz** — 2: +5% vida · 3: abates curam 3% e +0,75% roubo de vida | root_maw_b1 | 51 | peito | heal_taken_pct | 10 | 9 | Carta da Boca-de-Raiz |
| | root_maw_b2 | 52 | arma | regen_cut (a regeneração dela) | 4 s | 3,5 s | Carta da Boca-de-Raiz Faminta |
| | root_maw_b3 | 54 | acessório | lifesteal | 2 | 1,75 | Carta da Boca-de-Raiz Antiga |
| **G41 Lavoura Tomada** — 2: +7% XP · 3: +3% ATK e MATK | taken_farmer_b1 | 50 | acessório | gold_pct | 18 | 16 | Carta do Camponês Tomado |
| | taken_ox_b2 | 51 | mão sec. | family_def swarm | 13 | 12 | Carta do Boi Tomado |
| | hive_node | 51 | arma | family_dmg swarm ("mate o nó") | 18 | 16 | Carta do Nó da Colmeia |

`Balance.CARD_GROUP_BONUS`:

```
"gnawers": [{"hp_pct": 6.0}, {"def_pct": 4.0, "thorns": 10.0}],
"leapers": [{"evasion": 1.5}, {"dash_pct": 12.0, "crit_dmg_pct": 12.0}],
"sporecasters": [{"mp_pct": 7.0}, {"dot_pct": 16.0, "matk_pct": 3.0}],
"carapaces": [{"def_pct": 5.0}, {"low_dr": 10.0, "thorns": 8.0}],
"root_maws": [{"hp_pct": 5.0}, {"kill_heal": 3.0, "lifesteal": 0.75}],
"taken_fields": [{"xp_pct": 7.0}, {"atk_pct": 3.0, "matk_pct": 3.0}],
```

`GROUP_NAMES`: `"gnawers": "Roedores"`, `"leapers": "Saltadores"`, `"sporecasters": "Esporeiros"`, `"carapaces": "Couraças"`,
`"root_maws": "Bocas-de-Raiz"`, `"taken_fields": "Lavoura Tomada"`.

Encaixes (3 diferentes por grupo): G36 botas/peito/arma · G37 botas/cabeça/arma · G38 mão sec./cabeça/acessório · G39 peito/mão sec./arma ·
G40 peito/arma/acessório · G41 acessório/mão sec./arma. Escala: 2 ≈ uma comum T7, 3 ≈ duas (igual aos Atos II e III).

Para que serve cada grupo: **G36** tanque e corpo a corpo (vida, defesa, espinhos) · **G37** quem vive se mexendo e de crítico ·
**G38** magos e dano no tempo · **G39** tanque (pouca vida, espinhos) · **G40** sustento contra as Bocas que regeneram · **G41** a caçada
do começo do ato (XP, ouro, dano/defesa contra o Enxame).

### Disponibilidade (opção P): onde cada carta continua caindo depois do estágio

| Carta | Nasce em | Some em | Situação |
|---|---|---|---|
| gnawer_b1, carapace_b1 | field_living (S0), investida S0, **dg_brood** | — (dg_brood fixo) | ok |
| leaper_b1 | field_living (S0), investida S0 | S1 (`hx4_wall`) | **sem lugar fixo** |
| root_maw_b1 | field_living (S0) | S1 | **sem lugar fixo** |
| taken_farmer_b1 | field_living | S2 (os Tomados somem) | **sem lugar fixo** |
| sporecaster_b1 | — (nenhum spawner hoje) | — | **nunca cai** |
| ninhada II (todas), taken_ox_b2 | field_living S1+, field_spore, dg_brood, dg_digest | — | ok |
| ninhada III (todas) | field_spore S3+, hive_core | — | ok (caçada do fim do ato, de propósito) |
| hive_node | todos os mapas do ato | metade some em S2/S4 nos campos; hive_core fixo | ok |
| synapse_b2, synapse_link, grand_synapse_b3 | field_living/field_spore, dg_brood, dg_digest, hive_core | — | ok |

Com P, o world-builder dá um lugar fixo para as 4 de cima (proposta: um salão do `dg_brood`, a "creche" da Ninhada I, com Saltador,
Esporeiro, Boca-de-Raiz (`creep_only`: o salão tem nó) e Camponês Tomado no Celeiro Inchado; spawners do catálogo no estilo de
`_swarm_spawners`, sem rebuild do Blender). Sem isso, a carta fica impossível depois do estágio e o Bestiário do `field_living` não fecha.

## Opção F (carta por família, como diz o GDD hoje) — resumo

Precisa de regra nova pequena: `CardSystem.card_for_mob` lê `MonsterDef.family` (vazio = o id) e todas as ninhadas dão a mesma carta;
`GameData.card_of` mapeia os ids das ninhadas para a carta da família (`card_<família>`, monstro representante = a Ninhada I para nome e
arte). Sem problema de disponibilidade (qualquer ninhada dá a carta). Cartas:

| Família | Espécie | Encaixe | Efeito | Valor (B) | Valor (A) |
|---|---|---|---|---|---|
| gnawer (G36' Ninhada) | comum | botas | speed_pct | 7 | 6,5 |
| leaper (G36') | comum | arma | crit | 4 | 3,5 |
| carapace (G36') | comum | peito | hp_pct | 8 | 7 |
| sporecaster (G37' Chão Vivo) | comum | mão sec. | ranged_def | 13 | 12 |
| root_maw (G37') | comum | acessório | lifesteal | 2 | 1,75 |
| hive_node (G37') | comum | arma | family_dmg swarm | 18 | 16 |
| taken | núcleo | peito | kill_heal | 8 | 7 |
| synapse | núcleo (elite) | arma | leader_dmg | 20 | 18 |
| + os 7 chefes da tabela de núcleos abaixo | | | | | |

Combos F: `"brood": [{"hp_pct": 6.0}, {"aspd_pct": 6.0, "dash_pct": 10.0}]`, `"living_ground": [{"mp_pct": 7.0}, {"heal_taken_pct": 6.0, "lifesteal": 0.75}]`.

## Cartas de núcleo (as mesmas em P e F, fora as de sinapse/Tomados de F)

| Monstro (id) | Nível | Chefe? | Encaixe | Efeito | Valor (B, T7) | Valor (A, T6) | Nome da carta |
|---|---|---|---|---|---|---|---|
| synapse_b2 | 52 | — (elite) | cabeça | cc_resist_pct ("a mente que segura o bando") | 40 | 37,5 | Carta da Sinapse |
| synapse_link | 53 | — (elite) | acessório | buff_pct | 40 | 35 | Carta da Sinapse-Elo |
| grand_synapse_b3 | 54 | — (elite) | arma | leader_dmg ("mate o elo") | 20 | 18 | Carta da Grande Sinapse |
| boss_thresher | 51 | campo | arma | crit_dmg_pct | 40 | 35 | Carta da Debulhadora |
| boss_brood_queen | 52 | masmorra | arma | dot_pct (ferrão) | 32 | 28 | Carta da Rainha-Ninhada |
| boss_cocoon_grandmother | 53 | campo | acessório | summon_time_pct (a Eclosão) | 40 | 35 | Carta da Avó-Casulo |
| boss_grand_valve | 54 | masmorra | acessório | heal_pct (Digerir) | 17 | 15 | Carta da Válvula-Mor |
| boss_nest_mother | 55 | chefe principal | peito | hp_pct | 17 | 15 | Carta da Mãe-Ninho |
| boss_choir | 55 | Chefe de Mundo (**MVP faixa 5**) | cabeça | cdr (o Uníssono) | 12 | 11 | Carta do Coro Faminto |
| boss_choir_heart | 55 | raide | peito | dr_pct | 14 | 13 | Carta do Coração do Coro |

Cobertura: tanque (hp, dr), corpo a corpo (crit_dmg, leader_dmg), magia/dano no tempo (dot, cdr), cura/apoio (heal_pct, buff_pct),
invocação (summon_time), controle (cc_resist). **MVP**: a Carta de MVP da faixa 5 (`MVP_CARD_CHANCE`, `MvpSystem`) é o núcleo do Coro
(`card_boss_choir`), como o GDD do ato pede (§4.2); nada muda no `MvpSystem` além de a carta existir. Elites: × `CARD_ELITE_ROLE_MULT`.
Dois núcleos de peito de chefe (Mãe-Ninho vida, Coração do Coro redução) competem pelo mesmo encaixe: é de propósito (escolha).

## Taxa de queda (§4 de `cartas.md`; nenhum número de chance muda)

Mesma fórmula e variáveis de `cartas-ato3.md`. **Exemplo** (H, a medir): o Enxame tem vida ×0,7 e spawners ×1,5 (`SWARM_UNIT_MOD`,
`SWARM_SPAWN_MULT`): palpite K ≈ 600-700 → `650 × 0,004 ≈ 2,6` comuns/h (no alvo). Grupo P de ninhada (G36 Roedores) num campo de S3
com ~1/4 dos abates em Roedores II+III e a I só no `dg_brood`: as duas primeiras saem em ~1,5 h; a da Ninhada I exige voltar ao
`dg_brood` (é a "volta de propósito" do §2 de `cartas.md`). Sinapse (~20 abates/h × 10): `20 × 10 / 2000 = 0,1/h` → ~10 h.
Medir com `card_probe` nos níveis 51 (Campos), 53 (Mata) e 55 (Ninho).

## Ganchos novos (código) — 0 (opção P) / 1 regra (opção F)

Todo efeito existe. Proposta de gancho **não** recomendada (pergunta 3): `creep_def` (−% de dano recebido em casa com biomassa).
Recusei por desenho: a biomassa do Ato IV ensina a **sair do chão vivo** (assinaturas `on_creep`); uma carta que deixa ficar nele
desmancha a lição dos chefes. Mudanças pequenas:
1. `CardsCatalog.describe`: ramo "o " ("no Enxame"), compartilhado com o Ato III.
2. (B) T7 em todas as listas + `CARD_TIER_LEVELS` com o 45 (tabela acima).
3. (F) `CardSystem.card_for_mob` + `GameData.card_of` por `MonsterDef.family`.

## Constantes novas (`data/balance.gd`)

- `CARD_GROUP_BONUS`: 6 entradas (P) ou 2 (F).
- (B) T7 anexado a `CARD_COMMON` (21 listas) e `CARD_CORE` (33 listas); `CARD_TIER_LEVELS = [10, 20, 30, 37, 45, 49]`.
- Nenhuma chance nova.

## Arte (`tools/icons/card_icons.tscn`, com janela, + `--import`)

P: 28 ícones (18 comuns, 10 núcleos dourados); F: 15. Os 21 modelos do enxame e os 7 chefes já existem (`swarm_mobs.py`, `swarm_bosses.py`,
WP7a/b), e `swarm_model`/`act4_final` resolvem o GLB final; conferir que nenhum id cai no substituto (`ACT4_STANDIN`: caranguejo, aranha...)
antes da foto. As ninhadas II/III têm malha própria (`mob_<família>_b2|b3`), então as três cartas de um grupo P saem diferentes.

## Critérios de aceite (estendem §8 de `cartas.md`; `_check_cards`, `--only=cards`)

1. Filtro de elegíveis: "nível ≤ 55 e mapas até o 55" (junto com o Ato III). P: os 28 ids de cima com exatamente uma carta (lista `act4`);
   F: os 21 ids de `ACT4_BROOD` com XP > 0 dão a carta da família e o check de "uma carta por monstro" passa a contar por família.
2. `no_card` ganha: `gnawer_spawn`, `hive_egg`, `hatched_carapace`, `thresher_node`, `brood_node`, `chamber_node`, `mother_synapse`,
   `brood_leaper`, `choir_lobe`, `pedestal_link`, `pedestal_shell`, `pedestal_hunger`, `pedestal_echo`.
3. Contagem com os Atos III e IV: P = 123 comuns / 78 núcleos / 41 grupos; F = 111 / 77 / 37 (hoje 93 / 56 / 31).
4. `swarm` existe em `FAMILY`/`FAMILY_NAMES`; todo chefe do Ato IV tem família.
5. (B) `tier_of(50) == 6`, `tier_of(55) == 6`; toda lista com 7 valores; T1-T6 iguais aos de hoje; pontos: `card_hive_node` [6, 18],
   `card_grand_synapse_b3` [6, 20], `card_boss_choir` [6, 12], `card_boss_choir_heart` [6, 14].
6. MVP: com `MVP_CARD_CHANCE` forçado a 1, a luta do Coro dá `card_boss_choir` (check `_check_world_boss_act4` ou o de MVP).
7. (P) Disponibilidade: toda carta do Ato IV tem ≥ 1 spawner válido em **todo** estágio S0-S4 em algum mapa do ato (lê `if`/`unless`
   dos spawners com o `WorldState` de cada estágio). Hoje falha para `leaper_b1`, `root_maw_b1`, `taken_farmer_b1`, `sporecaster_b1`.
8. `card_icons`: `card_<id>.png` para todas; `card_probe` nos níveis 51/53/55: 2-3 cartas/h.

## Perguntas para o usuário

1. **Carta por ninhada (P, 28 cartas, grupos = as 3 ninhadas da família) ou por família (F, 15 cartas, como diz o §3 do GDD do ato)?**
   **Recomendo P**: transforma a adaptação do enxame em caçada e deixa o ato do tamanho do Ato II, sem regra nova no `CardSystem`.
   Custo: spawner fixo para 4 monstros da Ninhada I (trabalho de world-builder, pergunta 2) e trocar uma frase do GDD do Ato IV.
2. **(Se P) Onde a Ninhada I fica para sempre?** Proposta: um salão "creche" no `dg_brood` com Saltador, Esporeiro, Boca-de-Raiz e
   Camponês Tomado (spawners pelo catálogo). Alternativa: deixar os 4 só no S0 e aceitar carta perdível (não recomendo: o Bestiário não fecha).
3. **Gancho `creep_def`** (−% dano na biomassa) para dar identidade ao Ato IV? **Recomendo não** (contraria a lição da biomassa).
4. **Faixa**: T7 = 50-55 (B, com a faixa do Ato III em 45) ou o T6 de hoje (A)? Mesma pergunta 1 de `cartas-ato3.md`; **recomendo B**.
