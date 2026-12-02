# Cartas de Monstro — Ato III (níveis 45-50), 3ª leva

> Apêndice de `design/gdd/cartas.md` (mesmo formato de `cartas-ato1.md` e `cartas-ato2.md`). Status: **APROVADO pelo usuário 2026-12-02 (faixas B, família `festim`, ATK/MATK de volta em Vessaline e Prima-Donna) e implementado (worktree cards34)**; histórico do rascunho:
> (pedido 2026-12-02: "queue full Act III+IV card wave"; perguntas no fim). Par deste arquivo: `cartas-ato4.md` (a faixa nova e
> as tabelas T7 moram lá, porque valem para os dois atos).
> Números: SÓ em `data/balance.gd` (`CARD_COMMON`, `CARD_CORE`, `CARD_GROUP_BONUS`, `CARD_TIER_LEVELS`); esta tabela mostra os
> valores propostos. Dados das cartas: `data/catalog/cards_catalog.gd` (`COMMONS`, `CORES`, `FAMILY`, `GROUP_NAMES`). Implementado 2026-12-02.

## Resumo

| | Quantas |
|---|---|
| Cartas comuns | 12 (4 grupos de 3, G32-G35) |
| Cartas de núcleo de monstro comum | 4 (as 4 elites, com `CARD_ELITE_ROLE_MULT`) |
| Cartas de núcleo de chefe | 8 (2 de campo, 3 de masmorra, chefe principal, raide, Chefe de Mundo) |
| **Total** | **24** |

Quem tem carta (§3.1): todo monstro com XP > 0 que tem spawner em `city_lumeria`, `field_perfume`, `field_parade`, `dg_cellars`,
`dg_mirrors`, `dg_conservatory`, `rift_garden`, `rift_heart`, mais os chefes de campo (`ACT3_FIELD_BOSSES`, spawner do catálogo) e o
Chefe de Mundo da faixa (`WORLD_BOSSES.porcelain_stag`, 45-50). Ficam de fora (0 XP, forma, lacaio, cópia): `convert_dancer` e
`convert_hound` (formas do Convertido: contam pela base, `ShiftSystem`), `vine_sprout`, `reveler_guest`, `chorister_echo`,
`dancer_escort`, `countess_decoy`, `echo_decoy`, `organ_pipe`, `standing_mirror`, `sense_sight/hearing/smell/taste`, `wb_porcelain_guest`.
O Ato III não tem Ecos de chefe nem Reis novos (`elite_of`).

São 16 monstros comuns elegíveis: 4 elites viram núcleo (regra do Ato II) e os 12 restantes fecham 4 grupos de 3.

| Monstro (id) | Nível | Papel | Onde nasce (spawner) |
|---|---|---|---|
| masked_reveler | 45 | comum | city_lumeria, field_perfume, field_parade, dg_cellars |
| veil_dancer | 46 | comum | field_perfume, field_parade, dg_cellars |
| silk_hound | 46 | comum | city_lumeria, field_perfume, field_parade |
| chorister | 46 | comum (à distância) | city_lumeria, field_perfume, field_parade, dg_conservatory |
| thirsty_vine | 46 | bruto (parada, regen) | field_perfume |
| seductress | 46 | comum | dg_mirrors, rift_garden |
| convert | 47 | comum (metamorfose) | field_parade |
| living_censer | 47 | bruto | field_perfume, dg_cellars |
| flayer | 47 | comum | dg_mirrors, rift_garden |
| ceremony_master | 47 | **elite** | city_lumeria, field_perfume, field_parade, dg_cellars, rift_garden |
| vain_reflection | 48 | comum | field_parade, dg_mirrors, dg_conservatory, rift_garden |
| veil_singer | 48 | comum (à distância) | dg_mirrors, rift_garden |
| first_dancer | 48 | **elite** | field_parade, dg_mirrors, dg_conservatory, rift_garden |
| parade_alpha | 49 | bruto | field_parade, rift_garden |
| choir_maestro | 49 | **elite** | field_parade, dg_conservatory, rift_garden |
| thirst_matriarch | 49 | **elite** | rift_garden |
| boss_vindima | 47 | chefe de campo | field_perfume (catálogo) |
| boss_varo | 47 | chefe de masmorra | dg_cellars |
| boss_prima_donna | 48 | chefe de campo | field_parade (catálogo) |
| boss_countess | 49 | chefe de masmorra | dg_mirrors |
| boss_ressoa | 49 | chefe de masmorra (opcional) | dg_conservatory |
| vessaline | 50 | chefe principal | rift_garden |
| boss_sylvare_echo | 50 | raide | rift_heart |
| porcelain_stag | 50 | Chefe de Mundo (MVP faixa 4) | `WorldBossSystem` (field_parade) |

## Faixas (ver `cartas-ato4.md` § "Faixas")

`CARD_TIER_LEVELS` hoje = `[10, 20, 30, 37, 49]`: o Ato III inteiro (45-49) cai em **T5**, a mesma faixa do Kharzun (38-45), e o 50
em T6. Duas saídas (pergunta 1):

- **(A) Sem faixa nova**: Ato III = T5 (45-49) e T6 (50). Zero mudança de tabela; a carta do Ato III vale o mesmo que a do Kharzun.
- **(B) Recomendado — faixa nova em 45**: `CARD_TIER_LEVELS = [10, 20, 30, 37, 45, 49]` → T5 38-45, **T6 46-49 (Ato III)**,
  **T7 50-55 (Ato IV)**. O T6 que já está no `balance.gd` passa a ser o do Ato III (números iguais); o T7 é um valor novo por lista
  (regra de escala do Ato II, tabela em `cartas-ato4.md`). Ritmo igual ao do Ato II: uma faixa a cada 4-8 níveis.

As tabelas abaixo trazem as duas colunas: **Valor (B)** (recomendado) e **Valor (A)**. Nível 45 (Folião Mascarado) fica em T5 nos dois.

## Família nova (`CardsCatalog.FAMILY`)

`festim` ("o Festim"): só dado no catálogo (`FAMILY` + `FAMILY_NAMES`), não é gancho novo. É a facção `ACT3_FACTION` inteira: Foliões,
Convertidos e os demônios do Véu (os Galgos de Seda são bestas do Véu, não bichos: ficam no `festim`, ao contrário do Lobo Atroz no Ato II).

- `festim`: masked_reveler, convert, ceremony_master, veil_dancer, first_dancer, silk_hound, parade_alpha, chorister, choir_maestro,
  vain_reflection, seductress, flayer, veil_singer, thirst_matriarch; chefes boss_varo, boss_prima_donna, boss_countess, boss_ressoa,
  vessaline, boss_sylvare_echo.
- `construct`: living_censer.
- `plant`: thirsty_vine, boss_vindima.
- `beast`: porcelain_stag (o Gamo é criatura; mesma regra do Rinoceronte da Horda).

Aviso de equilíbrio (igual ao `horde`): ~85% dos abates do Ato III são `festim`, então só **uma** carta comum dá `family_dmg festim`
(Sedutora) e só **uma** dá `family_def festim` (Carpideira), e nenhum combo do ato soma família.

Texto: `CardsCatalog.describe` só trata nome de família que começa com "a " ("na Horda"); "o Festim" sairia "em o Festim". Precisa do
ramo "o " → "no Festim" / "do Festim" (o mesmo vale para "o Enxame" do Ato IV). Mudança de texto, não de regra.

## Cartas comuns por grupo (G = grupo; bônus de 2 e de 3 somam)

| Grupo | Monstro (id) | Nível | Encaixe | Efeito | T (B) | Valor (B) | Valor (A) | Nome da carta |
|---|---|---|---|---|---|---|---|---|
| **G32 Foliões** — 2: +7% XP · 3: −10% controle e +7% mana | masked_reveler | 45 | acessório | gold_pct | 5 | 14 | 14 | Carta do Folião Mascarado |
| | chorister | 46 | mão sec. | ranged_def | 6 | 12 | 11 | Carta da Corista Ferida |
| | convert | 47 | cabeça | cc_resist_pct | 6 | 15 | 14 | Carta do Convertido |
| **G33 Desfile** — 2: +4% velocidade · 3: +6% vel. de ataque e +1,5% esquiva | veil_dancer | 46 | arma | crit | 6 | 3,5 | 3 | Carta do Bailarino do Véu |
| | silk_hound | 46 | botas | dash_pct | 6 | 18 | 16 | Carta do Galgo de Seda |
| | parade_alpha | 49 | peito | hp_pct | 6 | 7 | 6 | Carta do Galgo Alfa do Cortejo |
| **G34 Os Sentidos** — 2: +7% cura recebida · 3: −3% recarga e −6% custo de mana | thirsty_vine | 46 | acessório | lifesteal | 6 | 1,75 | 1,5 | Carta da Vinha Sedenta |
| | living_censer | 47 | cabeça | mp_regen_combat | 6 | 0,7 | 0,6 | Carta do Incensário Vivo |
| | vain_reflection | 48 | botas | evasion | 6 | 2,75 | 2,5 | Carta do Reflexo Vaidoso |
| **G35 Veladas** — 2: +1% roubo de vida · 3: +6% roubo de vida com pouca vida e +6% cura recebida | seductress | 46 | arma | family_dmg festim | 6 | 16 | 14 | Carta da Sedutora |
| | flayer | 47 | peito | def_pct | 6 | 8 | 7 | Carta da Açoitadora |
| | veil_singer | 48 | mão sec. | family_def festim | 6 | 12 | 11 | Carta da Carpideira |

`Balance.CARD_GROUP_BONUS` (chaves = stats ou ganchos de carta, como no Ato II):

```
"revelers": [{"xp_pct": 7.0}, {"cc_resist_pct": 10.0, "mp_pct": 7.0}],
"parade": [{"speed_pct": 4.0}, {"aspd_pct": 6.0, "evasion": 1.5}],
"senses": [{"heal_taken_pct": 7.0}, {"cdr": 3.0, "mp_cost_pct": 6.0}],
"veiled": [{"lifesteal": 1.0}, {"low_leech": 6.0, "heal_taken_pct": 6.0}],
```

`CardsCatalog.GROUP_NAMES`: `"revelers": "Foliões"`, `"parade": "Desfile"`, `"senses": "Os Sentidos"`, `"veiled": "Veladas"`.

Escala dos combos: bônus de 2 ≈ uma comum de T6 (ex.: +7% XP = `xp_pct` T6 comum 8 menos um degrau), de 3 ≈ duas (ex.: −3% recarga +
−6% custo ≈ metade de um núcleo de cada). Cada grupo tem 3 encaixes diferentes (check §8.2):
G32 acessório/mão sec./cabeça · G33 arma/botas/peito · G34 acessório/cabeça/botas · G35 arma/peito/mão sec.

Para que serve cada grupo (sem repetir ascensão, Ápice, lendário 50 nem Suprema; nada de efeito de skill/build, regra do Ato II):
- **G32 Foliões** — a primeira caçada do ato (ruas de Lumeria, 45-47): progresso (XP, ouro) e resistência ao controle dos Convertidos.
- **G33 Desfile** — corpo a corpo móvel (Assassino, Lanceiro, Druida Lobo, Berserker): crítico, dash, ritmo.
- **G34 Os Sentidos** — magos e curandeiros de longa luta (Elementalista, Necromante, Bispo): mana e sustento. O nome amarra o grupo
  aos Quatro Sentidos do Eco de Amarante (olfato = Incensário, paladar = Vinha, visão = Reflexo).
- **G35 Veladas** — a caçada final da Fenda (Jardim, Espelhos): dano e defesa contra o Festim + o tema "sede" (roubo de vida).

## Cartas de núcleo

| Monstro (id) | Nível | Chefe? | Encaixe | Efeito | T (B) | Valor (B) | Valor (A) | Nome da carta |
|---|---|---|---|---|---|---|---|---|
| ceremony_master | 47 | — (elite) | cabeça | buff_pct (o brinde que anima o bando) | 6 | 35 | 30 | Carta do Mestre de Cerimônias |
| first_dancer | 48 | — (elite) | arma | aspd_pct | 6 | 15 | 13 | Carta do Primeiro Bailarino |
| choir_maestro | 49 | — (elite) | acessório | mp_cost_pct | 6 | 16,5 | 15 | Carta do Maestro do Coro |
| thirst_matriarch | 49 | — (elite) | peito | low_leech | 6 | 9 | 8 | Carta da Matriarca Velada |
| boss_vindima | 47 | campo | acessório | kill_heal ("mais um gole") | 6 | 7 | 6 | Carta de Dona Vindima |
| boss_varo | 47 | masmorra | peito | hp_pct | 6 | 15 | 13 | Carta de Varo Taça-Cheia |
| boss_prima_donna | 48 | campo | arma | matk_pct | 6 | 9 | 8 | Carta da Prima-Donna |
| boss_countess | 49 | masmorra | arma | crit | 6 | 8 | 7 | Carta da Condessa Refletida |
| boss_ressoa | 49 | masmorra | cabeça | cdr | 6 | 11 | 10 | Carta da Mestra Ressoa |
| vessaline | 50 | chefe principal | arma | atk_pct | 7 | 10 | 9 | Carta de Vessaline |
| boss_sylvare_echo | 50 | raide | mão sec. | dr_pct | 7 | 14 | 13 | Carta do Eco de Amarante |
| porcelain_stag | 50 | mundo (MVP faixa 4) | botas | speed_pct | 7 | 14 | 13 | Carta do Gamo de Porcelana |

Cobertura por papel: tanque (hp, dr), corpo a corpo (aspd, crit, atk), magia (matk, cdr, mp_cost), cura/apoio (buff_pct, kill_heal),
sustento (low_leech), mobilidade (speed). O Ato II não deu `atk_pct`/`matk_pct`; aqui eles voltam só nos dois chefes "de vitrine"
(Prima-Donna MATK, Vessaline ATK), um ponto acima do Rei Javali/Lich do Ato I. A Carta de MVP do Gamo (`MVP_CARD_CHANCE`, faixa 4) é o
núcleo dele, como o Javali/Alce/Basilisco/Rinoceronte/Lobo de Ferro.

Pior caso defensivo com 2 núcleos (B): `dr_pct` 14 (Eco) + `low_dr` 25 (Brutamontes, Ato II) = 39 com pouca vida, abaixo do `DR_CAP` 40.

## Taxa de queda (§4 de `cartas.md`; nenhum número de chance muda)

`cartas/h = K × Σ (fração de abates do monstro m × p(m))` — mesma fórmula e tabela de variáveis de `cartas-ato2.md`.

| Símbolo | Tipo | Faixa | Descrição |
|---|---|---|---|
| `K` | float | 300-800 | abates por hora no nível (medido no `card_probe`) |
| `p(m)` | float | 0,0005-0,083 | chance da carta do monstro `m` por abate (por personagem que divide) |
| cartas/h | float | 0-4 | resultado; alvo D3 = 2-3 |

**Exemplo** (H = hipótese a medir): os monstros do Ato III têm vida de demônio (`ACT3_DEMON_MODS`) e andam em bandos com elite, então
o palpite é K ≈ 400-500 (abaixo do Ato II) → `450 × 0,004 ≈ 1,8` comuns/h, **abaixo** do alvo. Grupo G35 (Rift, ~1/3 dos abates em cada
Velada): cada carta a ~0,6/h, as três em `(1 + 1/2 + 1/3) / 0,6 ≈ 3,1 h`. Núcleo de elite (Matriarca, ~15 abates/h, × 10):
`15 × 10 / 2000 = 0,075/h` → ~13 h esperadas (dentro das ~20 h aceitas no Ato II).
Se o `card_probe` medir < 2 cartas/h no 46 e no 49, a resposta é a do Ato II (pergunta 3): multiplicador por faixa, não chance nova.

## Ganchos novos (código) — 0

Todo efeito acima já existe (`CardSystem.HOOKS` ou stat de `Stats.STAT_KEYS`). Mudanças de código pequenas:
1. `CardsCatalog.describe`: nome de família com "o " ("no Festim", "do Festim").
2. Opção (B): um valor a mais em cada lista `CARD_COMMON`/`CARD_CORE` (tabela em `cartas-ato4.md`) e `CARD_TIER_LEVELS` com o 45.

## Constantes novas (`data/balance.gd`)

- `CARD_GROUP_BONUS`: 4 entradas (acima).
- (B) `CARD_TIER_LEVELS = [10, 20, 30, 37, 45, 49]` + T7 em todas as listas (`cartas-ato4.md`).
- Nenhuma chance nova. `CARD_ELITE_ROLE_MULT` (×10) vale para as 4 elites.

## Arte (`tools/icons/card_icons.tscn`, com janela, + `--import`)

24 ícones `assets/icons/card_<monstro>.png` (foto do modelo na moldura; dourada nos 12 núcleos). Rodar com `-- --only=` os ids da lista.
Atenção ao modelo: as Veladas usam `thirst_model` (substituto `mob_elf_*` se o GLB final faltar) e os chefes do WP6 usam
`act3_boss_model`; a foto sai do modelo que o catálogo resolve **na hora**. Conferir que `mob_seductress`, `mob_flayer`, `mob_veil_singer`,
`mob_thirst_matriarch`, `mob_varo`, `mob_countess`, `mob_ressoa`, `mob_vessaline` e `mob_sylvare_echo` existem antes de gerar
(senão a carta sai com cara de elfo). Folha de revisão: `card_icons.tscn -- --only=<ids> --sheet=<png>` se a ferramenta tiver a opção.

## Critérios de aceite (estendem §8 de `cartas.md`; `_check_cards`, `--only=cards`)

1. Filtro de elegíveis: "nível ≤ 45 e mapas até o 45" passa a "nível ≤ 55 e mapas até o 55" (junto com o Ato IV, `cartas-ato4.md`).
   Os 24 monstros da tabela de cima têm exatamente uma carta cada (lista `act3` no check, como a `act2`).
2. `masked_reveler` **sai** da lista `no_card` (hoje ela afirma "o Ato III sem carta"); entram nela `convert_dancer`, `convert_hound`,
   `vine_sprout`, `reveler_guest`, `chorister_echo`, `dancer_escort`, `countess_decoy`, `echo_decoy`, `organ_pipe`, `standing_mirror`,
   `sense_sight`, `sense_hearing`, `sense_smell`, `sense_taste`, `wb_porcelain_guest`.
3. Contagem: hoje 93 comuns / 56 núcleos / 31 grupos; com o Ato III 105 / 68 / 35 (com o Ato IV, ver `cartas-ato4.md`).
4. `festim` existe em `FAMILY` e `FAMILY_NAMES`; `describe("family_dmg", 16, "festim")` = "+16% de dano no Festim" (não "em o").
5. (B) `tier_of(45) == 4`, `tier_of(46) == 5`, `tier_of(49) == 5`, `tier_of(50) == 6`; toda lista tem `CARD_TIER_LEVELS.size() + 1` = 7 valores;
   T1-T6 iguais aos de hoje (o check "T1-T3 do Ato I iguais" ganha "T4-T6 iguais").
6. Pontos de valor (`spot`): `card_masked_reveler` [4, 14], `card_seductress` [5, 16], `card_ceremony_master` [5, 35],
   `card_vessaline` [6, 10], `card_boss_sylvare_echo` [6, 14] (com A: os índices 4/4/4/5/5 e os valores da coluna A).
7. `card_icons`: há `card_<id>.png` para os 24.
8. `card_probe` nos níveis 46 (Perfume/Desfile) e 49 (Fenda): 2-3 cartas/h, com bots do nível.

## Perguntas para o usuário

1. **Faixa do Ato III**: (A) manter `CARD_TIER_LEVELS` como está (Ato III = T5, igual ao Kharzun) ou (B) faixa nova em 45 (T6 = 46-49,
   T7 = 50-55)? **Recomendo (B)**: sem ela a carta do Ato III não é melhor que a do Kharzun e o jogador não tem motivo de trocar no meio
   do caminho; o custo é uma coluna a mais nas tabelas e o Ato IV usar T7 em vez do T6 previsto no GDD do Ato IV (§3.3/§8.4).
2. **Família `festim`** (Foliões + demônios do Véu, Galgos dentro) em vez de espalhar em `humanoid`/`beast`? **Recomendo `festim`**,
   com o mesmo limite do Ato II (uma carta de dano e uma de defesa de família).
3. **`atk_pct`/`matk_pct` de volta** em Vessaline e Prima-Donna (o Ato II tirou)? **Recomendo sim**: são chefes de vitrine e o valor
   (B) 10/9 fica 1 ponto acima do T5 que já existe na tabela.
