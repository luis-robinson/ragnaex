# M6 — R2 Coração da Colmeia e R3 O Trono Rubro em alas (PROPOSTA)

> **Status**: DECIDIDO pelo usuário em 2026-12-10 (todas as opções recomendadas; ver "Decisões do usuário" no fim). Números seguem provisórios. Molde = R1/M5 (`fim-de-jogo-60-masmorras-raides.md` §5.4, com as
> decisões de 2026-12-09: uma ala = um mapa = uma instância na Heroica; a Normal é mapa compartilhado; a história passa pelas alas).
> Fixado pelo GDD (§5.1-5.3): R2 = **7 chefes (2 + 3 + 2)**, Normal 55 grupo de 5, Heroica 60 grupo de 10; R3 = **8 chefes (3 + 3 + 2)**,
> Normal 60 grupo de 5, Heroica 60 grupo de 10; o último chefe é o de hoje com as fases que já tem; **2 modelos novos por raide**.
> **Todos os números são provisórios** (`Balance.R2_*` / `Balance.R3_*`); o usuário calibra no teste de jogo. Alvos como no R1: ala ≤ 45 min;
> final com 10 bots vence 60–80% na Heroica (`raid10_probe`, 40 lutas).

**O que já existe e esta proposta reaproveita**: R-N1 Conselho (`CouncilSystem`), R-N2 Transição (`retreat`/`hold`/`shift_to`/`world_mark`,
`heal_each`), R-N3 prêmios da Heroica (`heroic_mount`/`heroic_title`), `rift_boss_mods(<raide>)` com `heroic_set`/`heroic_swap`/`heroic_patch`,
`RaidGroupSystem`, `RaidLadderSystem` (`entry_map`/`first_open_wing`/`_advance`), `VaultSystem.add_mark`, a Corte de hoje
(`RAID_COURTS["hive_heart"]` = 5 origens `_chorus`; `["throne_heart"]` = 6 origens `_guard`), `RAID60_LOOT_PLUS` (R2 +4, R3 +5).
Do Ato IV: `CreepSystem` (`creep_node`, `on_creep`, `creep_targets`, `creep_all` + `drag`, `tide_half`), `lobe_channel`, `lay_eggs`,
marca `soak`/`spread`/`alternate` com `need`/`fail_summon`, ilhas `spots`/`spots_alt`, `ward_of`/`ward_each`/`drop`, `own`.
Do Ato V: `tribute_arena` (`death_need: "duel"`, `death_below`, `death_atk`, Braseiros), `feed_r`/`feed_mult`, `hunt`, `duel`, marca `chains`,
`front_guard`, Muralha (`mob_throne_wall`), barragem com `linger`, `boss_summon` com `far`.

**Regra de elenco proposta (P1)**: os 5 chefes de masmorra/campo de cada ato já estão nas Masmorras Grandes (`rift_hive`: Debulhadora,
Avó-Casulo, Válvula-Mor, Rainha-Ninhada, Mãe-Ninho; `rift_votive`: Hargo, Lanista, Matilheira, Fundidora, Campeão Eterno). Como no R1
(que fez chefes de raide com modelos de monstro do Ato III, não com os chefes da `rift_lumeria`), R2 e R3 usam **modelos de monstro do
ato em escala de chefe + o Chefe de Mundo do ato** (Coro Faminto, Arauto do Tributo), com **ids próprios da raide** (`boss_r2_*`, `boss_r3_*`).

---

## 1. R2 Coração da Colmeia (`hive_heart`, Ato IV) — 7 chefes

| Ala (`id`) | Mapa | Nome | Lixo (Corte `_chorus`) | Chefes (ordem) e tipo de luta | Porta |
|---|---|---|---|---|---|
| `w1` | `hive_heart_w1` (**novo**) | A Garganta da Colmeia | **10 bandos**: 3× `gnawer_b3_chorus`, 2× `leaper_b3_chorus` na Garganta; 2× `sporecaster_b3_chorus`, 1× `synapse_link_chorus` (novo) antes do Gânglio; 2× `carapace_b3_chorus` no Poço | (1) As Três Vozes — **conselho** · (2) A Boca-de-Raiz Anciã — **corrida de dano** | `to_hive_heart_w2`, `bosses` = Três Vozes + Boca |
| `w2` | `hive_heart_w2` (**novo**) | Os Favos da Ninhada | **10 bandos**: 3× `taken_farmer_b1_chorus` + 1× `taken_ox_b2_chorus` (novos) no Campo Tomado; 3× `root_maw_b3_chorus` (novo, parado) nos Favos; 3× `grand_synapse_b3_chorus` na Cratera | (3) O Primeiro Tomado — **lacaios** · (4) A Guardiã dos Favos — **posicionamento** · (5) O Coro Faminto — **interrupção** | `to_hive_heart`, `bosses` = os 3 |
| `w3` | `hive_heart` (o de hoje, mesmo visual; **ganha a Câmara da Crisálida**) | O Coração do Coro | **8 bandos**: 3× `carapace_b3_chorus` + 2× `sporecaster_b3_chorus` até a Câmara; 1× `grand_synapse_b3_chorus` + 2 bandos de elite `leaper_b3_chorus` na antessala (gargalo de hoje, z ≈ 16) | (6) A Crisálida do Coro → A Mariposa — **transição** · (7) O Coração do Coro — **final em 4 fases** | — (saída de hoje para o `hive_core`) |

- Entrada: o portal do `hive_core` (`to_hive_heart`) passa a levar à `w1` (mesma troca do R1: `door_near` procura `wings[0].map`).
- A Corte ganha 5 origens: `synapse_link`, `taken_farmer_b1`, `taken_ox_b2`, `root_maw_b3`, `hive_node` (parado, cospe Roedores). `hx4_raid_court.also_counts` lista todas.
- Toda ala é mapa com biomassa (`creep_node` nos chefes/nós); `CreepView` e `EloThreads` ligam sozinhos (já é por mapa).
- Lacaios novos (0 XP): `voice_node` (Heroica das Vozes, `mob_hive_node`, parado, `creep_node` r 6), `voice_echo` (modelo `mob_synapse`), `taken_ox_add` (`mob_taken_ox`), `comb_larva` (`mob_gnawer_b2`), `chrysalis_node` (`mob_hive_node`).

### (1) As Três Vozes — conselho (ala 1, Gânglio)
`boss_r2_voice_link` "A Voz do Elo" (`mob_synapse_link`), `boss_r2_voice_shell` "A Voz da Casca" (`mob_synapse`), `boss_r2_voice_hunger`
"A Voz da Fome" (`mob_grand_synapse`); `council: "voices"`, escala 1,8. Cada um carrega a aura de hoje do pedestal da cor dele
(`MOB_AURAS`: Elo +ATK no enxame, Casca −dano, Fome cura). Arena: Gânglio r ≈ 22, 3 pontos a 120° (r ≈ 9).

| Fase (vida do conselho) | O que acontece | Ferramenta |
|---|---|---|
| 100–66% | Elo: **Pulso do Elo** (anéis em volta). Casca: **Couraça Partilhada** (buff de monstro −30% dano no conselho por 8 s, fica no corpo da Casca). Fome: **Gole** (golpe no tanque que cura 30% do dano) | barrage `ring` (molde `mob_dg60_valve_squeeze`); buff de monstro; `heal_pct_of_dmg` |
| 66% | "Três vozes, um canto." — **Uníssono** (os três canalizam 4 s; canal completo = +20% ATK no conselho 15 s) | `lobe_channel` (molde `mob_choir_unison`) |
| 33% | `enrage` 1,25 | `enrage` |
| **Heroica** | **Chão que Escuta**: a cada `R2_VOICE_NODE_EVERY_S` (20 s) cada membro planta um `voice_node` parado **onde está** (`creep_node` r 6, teto 3 por membro, matável); quem pisa na biomassa leva **Raiz que Sobe**; os tanques arrastam os membros para longe dos nós e o dano limpa os nós | `phases`/skill `summon` com `own` de um nó parado (molde `thresher_node`) + `on_creep` (molde `mob_thresher_roots`). **Sem regra nova**: `creep_node` num chefe que anda **não** segue o corpo (as casas são calculadas uma vez no `CreepSystem.add_node`), por isso o nó é um lacaio parado |

- Normal × Heroica: Normal = vida dividida, quebrar o Uníssono. Heroica = separar os três **e** fugir da biomassa que cada um faz; o Laço do R-N1 fica desligado aqui (P3).
- Falas: intro "(três zumbidos, um por cor; depois, o mesmo zumbido)" · última "(as três luzes se apagam ao mesmo tempo; o silêncio dura um segundo a mais que devia)".
- Bots: `council_hold` (R1) + fuga de `on_creep` (já existe).
- Saque: `head`, `gloves`.

### (2) A Boca-de-Raiz Anciã — corrida de dano (ala 1, Poço de Raiz)
`boss_r2_root_maw` (`mob_root_maw_b3`, escala 2,6, **parada**). `berserk_after` `R2_MAW_BERSERK_S` (150 s) × `R2_MAW_BERSERK_MULT`. Nó-mãe:
a biomassa cresce do centro e **come a arena** (é o relógio que se vê). Arena r ≈ 18.

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Mordida da Raiz** (tanque) · **Varredura** (`atk_sweep` em leque) · **Raiz Que Sobe** em quem pisa na biomassa | kit `root_maw` + `on_creep` |
| 100–0% | a cada 30 s cospe 3 `gnawer_spawn` (sem `ward`) | `phases.summon` |
| 40% | "(a boca escancara)" `enrage` 1,25; 2 `chamber_node` (nó-mãe) brotam ao lado dela e a biomassa avança mais rápido | `enrage` + `phases.summon` `own` (molde Mãe-Ninho 40%). Uma fase **não** troca o raio de um nó (não há chave; o raio é lido uma vez no `add_node`): o crescimento vem dos nós novos, sem regra nova |
| **Heroica** | **Engolir**: puxa o mais longe para 3 m e prende 2 s (`pull` + raiz) a cada 20 s | `pull` (molde `mob_dg60_ghar_chain`) |

- Normal × Heroica: Normal = bater rápido, ficar fora da biomassa. Heroica = + curar quem foi engolido.
- Falas: intro "(o chão do poço se abre num círculo de dentes de raiz)" · última "(a boca fecha devagar; a raiz seca de fora para dentro)".
- Saque: `legs`, `boots`.

### (3) O Primeiro Tomado — lacaios (ala 2, Campo Tomado)
`boss_r2_first_taken` "O Primeiro Tomado" (`mob_taken_farmer`, escala 1,7; a foice do kit). Arena: um sítio tomado ~40 × 30 com 4 currais (`boss_hint.pens`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Ceifa** (leque) · **Semeadura** (3 círculos de esporo que ficam 4 s) | `atk_sweep`; barrage `linger` |
| 75% | "Puxa, boi!" — 2 `taken_ox_add` saem de 2 currais e **investem** em faixa; `ward` 0,6 com `ward_of: "taken_ox_add"` | `phases.summon` (`abs`, `at` = currais) + `ward_of` |
| 45% | 3 bois (rodízio dos currais), mesmo `ward` | idem |
| 20% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Arado**: cada boi vivo vale `R2_TAKEN_WARD_EACH` (0,2) e os bois investem em quem está longe (`pick: "far"`) | `ward_each` + `summon.pick` |

- Falas: intro "(ele ergue a foice como quem cumprimenta um vizinho; os olhos são âmbar)" · última "(a foice cai na terra; por um instante, ele olha para as mãos)".
- Saque: `body`, `gloves`.

### (4) A Guardiã dos Favos — posicionamento (ala 2, Salão dos Favos) — **modelo novo `mob_comb_keeper`**
`boss_r2_comb_keeper`. Arena ~44 × 44 com **5 placas de âmbar** r ≈ 4 no chão (`boss_hint.combs`: centro + 4 a ~11 m).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Mel que Queima** a cada `R2_COMB_ISLAND_EVERY` (26 s): a biomassa da sala inteira acende; só as placas de âmbar salvam | `islands` com `spots` (ilhas fixas) |
| 100–0% | **Gota de Âmbar** (dividir, dourado) e **Fio de Resina** (espalhar ×2 + raiz 1 s, roxo), alternando | marca `alternate` |
| 60% | "Os favos estão cheios." — 4 `comb_larva` saem das placas de fora (sem `ward`) | `phases.summon` (`abs`) |
| 30% | `enrage` 1,25 + Mel a cada 18 s | `enrage` + `skills`/`drop` |
| **Heroica** | **Favos que Racham**: só 3 das 5 placas valem, alternando | `spots_alt` |

- Ilhas novas = entrada `mob_r2_comb_honey` em `BossSigView.ISLAND_LOOKS` (âmbar fosco nas placas; o aviso nas veias da biomassa, nunca o chão todo).
- Falas: intro "(a montanha de favos nas costas dela se mexe sozinha; algo lá dentro bate nas paredes de cera)" · última "(os favos racham um a um; escorre âmbar, frio)".
- Saque: `head`, `legs`.

### (5) O Coro Faminto — interrupção (ala 2, Cratera Funda)
`boss_r2_choir` (`mob_hungry_choir`; mesmo kit do Chefe de Mundo, id da raide; o de `field_spore` não muda). Parado; 3 `choir_lobe` nos pontos
do JSON. **Sem regra nova**: o de hoje já é luta de interromper em três lugares.

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100% | 3 Lobos-Sinapse, `ward_each` 1/3 | de hoje |
| 66% | lobos de novo + Saltadores | de hoje |
| 33% | Uníssono a cada 22 s + fúria | de hoje (`lobe_channel`) |
| **Heroica** | **Coro Afinado**: o Uníssono só quebra se os 3 canais caírem **com até 3 s de diferença**; senão o que ficou completa sozinho | **decidido (P5 a)**: sem a sincronia; Heroica = Uníssono a cada 16 s (`heroic_swap`) |

- Na raide o mapa não é campo: sem `WorldBossSystem`, sem MVP; vida `R2_CHOIR_HP` (a de hoje é para 8).
- Saque: `body`, `boots`.

### (6) A Crisálida do Coro → A Mariposa do Coro — transição (ala 3, Câmara da Crisálida) — **modelo novo `mob_choir_moth`**
`boss_r2_chrysalis` "A Crisálida do Coro" (`mob_hive_egg` em escala 3,2, **parada**, não ataca de perto); forma da transição
`boss_r2_moth` "A Mariposa do Coro" (`MonsterDef` completo). Arena r ≈ 20, 2 estados do chão (`world_mark` `r2_casulo_aberto`), 4 raízes (`boss_hint.roots`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–60% | A Crisálida pulsa: **Esporos** (barragem) e **Fio de Seda** (espalhar ×2) | barrage; marca `spread` |
| 80% | 2 `brood_leaper` por ciclo (`own`, teto 4) | `phases.summon` |
| **60% Transição** | "(a casca range; alguma coisa lá dentro respira)" — `hold` enquanto viverem 4 `chrysalis_node` nas raízes ou até `R2_CHRYS_HOLD_MAX_S` (45 s); os nós enchem a sala de biomassa (nó-mãe) | R-N2 `hold` + `phases.summon` `abs` + `creep_node` |
| fim do `hold` | a casca abre (`world_mark`: cacos de casca com colisor baixo) e sai **A Mariposa** (`shift_to`); cada nó vivo = cura `R2_CHRYS_NODE_HEAL` (3%) | R-N2 `shift_to` + `heal_each` |
| 60–15% (Mariposa) | voa sobre a arena: **Pó das Asas** (círculo em cada vítima na biomassa) · **Bater de Asas** (anéis que pulsam) · **Rasante** (faixa) | `creep_targets`; barrage `ring` 2 pisadas; `place_lines` |
| 15% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Pó que Fica**: o Pó das Asas deixa poça `R2_MOTH_DUST_LINGER` (6 s) | barrage `linger` |

- Falas: intro "(um casulo do tamanho de uma casa, preso por raízes; ele bate, devagar)" · transição "(a casca range...)" · última "(as asas se fecham sobre o corpo; o pó âmbar cai como neve parada)".
- Bots: como a Vessaline (`hold` = não é alvo; nós = tirar lacaio).
- Saque: `gloves`, `boots` (ver nota de saque).

### (7) O Coração do Coro — final em 4 fases (ala 3, arena de hoje, centro (0, -17,5))
`boss_choir_heart` **sem mudar o que existe** (pedestais nos 4 pontos de hoje, Maré Viva, marca dupla, `berserk_after` 120 × 20). **Fase nova**, entre 40% e 15%:

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–70% | Maré Viva (de hoje) | `tide_half` |
| 70% | 4 pedestais-sinapse, `ward` 0,6 (de hoje) | `phases.summon` `abs` |
| 40% | marca dupla dividir + espalhar (de hoje) | `mob_heart_double_mark` |
| **25% (nova) O Último Batimento** | "(a rede de raízes inteira puxa para o centro)" — **Pulso do Coração** a cada 18 s (toda casa com biomassa bate e arrasta 2 m para o centro; o aviso acende as veias) | `creep_all` + `drag` (molde `mob_mother_pulse`, números `R2_HEART_PULSE_*`) |
| 15% | fúria (de hoje) | `enrage` |
| **Heroica** | **Fome Volta**: a 40% o Pedestal da Fome renasce (sem `ward`, só cura) | `heroic_phases` + `summon` `pedestal_hunger` |

- `hx4_heart` e `hx4_raid_heart` continuam fechando aqui. A fase nova vale também na Normal (P8).
- Saque: **`weapon`**, `offhand`.

**Saque R2** (2 posições por chefe; Heroica = Ancestral +4): Vozes `head`/`gloves` · Boca `legs`/`boots` · Tomado `body`/`gloves` · Guardiã `head`/`legs` ·
Coro `body`/`boots` · Crisálida `gloves`/`boots` · Coração `weapon`/`offhand`.

---

## 2. R3 O Trono Rubro (`throne_heart`, Ato V) — 8 chefes

| Ala (`id`) | Mapa | Nome | Lixo (Corte `_guard`) | Chefes (ordem) e tipo | Porta |
|---|---|---|---|---|---|
| `w1` | `throne_heart_w1` (**novo**) | O Pátio da Guarda Rubra | **11 bandos**: 3× `votive_blade_g2_guard`, 2× `ember_hound_g2_guard` no Pórtico; 2× `votive_bearer_g2_guard` + 1× `votive_headsman_g2_guard` no Pátio; 3× `rubro_brute_g2_guard` no Quartel | (1) Os Três Juramentados — **conselho** · (2) O Bruto Coroado — **corrida de dano** · (3) A Porta-Estandarte — **lacaios** | `to_throne_heart_w2`, `bosses` = os 3 |
| `w2` | `throne_heart_w2` (**novo**) | As Forjas do Juramento | **10 bandos**: 3× `votive_molten_g2_guard` nas Bicas; 2× `tribute_altar_guard` (novo, parado, com 2 Lâminas) + 2× `votive_headsman_g2_guard` na Galeria; 3× `votive_blade_g2_guard` no Cadafalso | (4) A Balança do Tributo — **posicionamento** · (5) A Fornalha Viva — **interrupção** · (6) O Executor do Trono — **duelo** | `to_throne_heart`, `bosses` = os 3 |
| `w3` | `throne_heart` (o de hoje; **ganha o Salão das Oferendas**) | A Sala do Trono | **8 bandos**: 3× `ember_hound_g2_guard` + 2× `rubro_brute_g2_guard` até o Salão; 1× `votive_bearer_g2_guard` + 2 bandos de elite `votive_headsman_g2_guard` na antessala | (7) O Arauto → O Arauto Desperto — **transição** · (8) O Trono Rubro — **final em 4+1 fases** | — (saída de hoje para a `throne_citadel`) |

- Entrada: o portal da Cidadela (`to_throne_heart`) leva à `w1`. Corte ganha `tribute_altar` (sem Tributo: o mapa da raide não tem `MapDef.tribute`; o altar aqui é só um bando parado que cura os vizinhos).
- **Tributo na raide**: só pelo `tribute_arena` dos chefes (como o Trono de hoje). Nenhuma ala liga o medidor de mapa (`TributeSystem` fora).
- Lacaios novos (0 XP): `sworn_standard` (estandarte parado, `mob_votive_banner`), `scale_weight` (`mob_red_brute`), `molten_drop` (`mob_molten`), `offering_altar` (`mob_tribute_altar`), `throne_echo_*` (ecos dos povos, modelos de `ACT5_ECHOES`).

### (1) Os Três Juramentados — conselho (ala 1, Pátio)
`boss_r3_sworn_elf` "Aelira, a Juramentada" (`mob_votive_blade_elf_g2`), `boss_r3_sworn_orc` "Grusk, o Juramentado" (`mob_votive_blade_orc_g2`),
`boss_r3_sworn_lum` "Celeste, a Juramentada" (`mob_votive_blade_lum_g2`); escala 1,7; `council: "sworn"`. Três de três povos que trocaram a fita pelo bronze.

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–66% | Aelira: **Saraivada** (3 faixas). Grusk: **Correntes do Clã** (espalhar ×3, roxo). Celeste: **Leque Votivo** (cortejo de 3 faixas) | `place_lines`; marca `chains`/`spread`; `place_cortege` |
| 66% | "Pelo Trono, não pelos nossos." — `front_guard` nos três (apara pela frente: bater pelas costas) | `front_guard` (`VOTIVE_FRONT_GUARD`) |
| 33% | `enrage` 1,25 | `enrage` |
| **Heroica** | **Juramento Mútuo** = Laço do Conselho (R-N1, `R3_SWORN_LINK_*`) | R-N1 |

- Falas: intro (Grusk) "A gente também tinha fita. Ficou pequena." · última (Aelira) "(as três lâminas caem juntas; uma fita velha escapa de dentro da armadura)".
- Saque: `head`, `gloves`.

### (2) O Bruto Coroado — corrida de dano (ala 1, Quartel)
`boss_r3_crowned_brute` (`mob_red_brute_g2`, escala 2,3). `berserk_after` `R3_BRUTE_BERSERK_S` (150 s); `tribute_arena` com `death_atk`
`R3_BRUTE_DEATH_ATK` (cada queda = +ATK nele): morrer encurta a luta.

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Pancada** (tanque, forte) · **Investida Rubra** (faixa) · **Brado** (lento em volta) | kit `rubro_brute` |
| 35% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Coroa Pesada**: Pancada com `repeat` 2 (troca de tanque no 2º golpe) | `repeat` (R-D) |

- Falas: intro "(ele ajeita a coroa de lata torta na cabeça e ri)" · última "(a coroa rola longe; ninguém vai buscar)".
- Saque: `legs`, `boots`.

### (3) A Porta-Estandarte — lacaios (ala 1, Praça dos Estandartes)
`boss_r3_standard_bearer` (`mob_votive_banner_g2`, escala 1,9). 4 bases de estandarte (`boss_hint.standards`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Golpe de Haste** · **Bandeira Faminta** em volta dela (Lâmina morta perto cura e +ATK) | kit `votive_bearer`; `feed_r` (molde Hargo) |
| 70% | 2 `sworn_standard` fincados nas bases, `ward` 0,6 com `ward_of` | `phases.summon` `abs` + `ward_of` |
| 40% | 4 estandartes + 2 Lâminas | idem |
| 15% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Estandartes em Linha**: `ward_each` 0,2 e cada estandarte vivo dá +5% ATK no Pátio | `ward_each` + aura de monstro |

- Saque: `body`, `head`.

### (4) A Balança do Tributo — posicionamento (ala 2, Salão da Pesagem) — **modelo novo `mob_tribute_scales`**
`boss_r3_scales`. Arena r ≈ 20 com **2 pratos no chão** (ilhas r ≈ 4,5, `boss_hint.pans`, ~12 m entre eles) e 4 pousos.

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Pesagem** a cada 24 s: **duas** marcas douradas de dividir ao mesmo tempo, uma em cada prato; cada uma precisa de `need` 3, senão cai inteira e nasce um `scale_weight` | marca `soak` `count` 2 + `need`/`fail_summon` (já existe: o `need` vai em cada círculo, `BossSignatures.place_marks`/`_land`) |
| 100–0% | **Fiel da Balança** (faixa do chefe ao prato mais cheio) | `place_lines` |
| 55% | "Pesado demais de um lado." — os pratos **trocam** de lugar (ilhas `at_alt`) | `at_alt` |
| 25% | `enrage` 1,25 + Pesagem a cada 16 s | `enrage` + `drop` |
| **Heroica** | **Prato Único**: entre as Pesagens, o prato com menos gente queima (ilhas invertidas: quem está fora de um prato perto dela leva) | `islands` com `spots` dos pratos |

- Normal × Heroica: Normal = 5 → dividir 3+2 erra; a Normal usa `need` 2 (`R3_SCALES_NEED_NORMAL`). Heroica = 10 em dois grupos de 5.
- Falas: intro "(os pratos rangem nas correntes; tudo o que já foi pago pesa num deles)" · última "(a balança tomba para o lado vazio)".
- Bots: `soak` já reparte; regra nova pequena `BotDungeon.split_soak` (metade por marca, pelo número de raide) se P4 = a.
- Saque: `gloves`, `legs`.

### (5) A Fornalha Viva — interrupção (ala 2, Bicas de Bronze)
`boss_r3_living_furnace` (`mob_molten_g2`, escala 2,4). 4 bicas de bronze (`boss_hint.spouts`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Escória** (poças `linger` 5 s) · **Refundir** (canal 4 s "INTERROMPAM!"; completo = cura 5% + 2 `molten_drop`) | barrage `linger`; `boss_channel` com `on_done` |
| 60% | Refundir a cada 20 s | `drop`/`skills` |
| 30% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Bicas Abertas**: a cada 30 s uma das 4 bicas derrama e a faixa até o centro vira lava por 8 s | barrage `line` + `linger` com `at` nas bicas |

- Saque: `boots`, `body`.

### (6) O Executor do Trono — duelo (ala 2, Cadafalso)
`boss_r3_executioner` (`mob_executioner_g2`, escala 2,0). `tribute_arena` `death_need: "duel"`, `death_atk` (molde Lanista).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Machado do Carrasco** (golpe lento, forte) · **Sentença** (marca roxa num não-tanque, `chains`) | kit `executioner`; marca `chains` |
| 65% | **Desafio** (anel roxo 8 s, prende um; quem entra sangra) | `duel` |
| 30% | 2 `lanista_headsman` pelos portões + `enrage` 1,3 | `phases.summon` `abs` |
| **Heroica** | **Fila do Cadafalso**: Desafio a cada 14 s e o desafiado caído vira +20% ATK nele | `heroic_patch` no `duel` + `death_atk` |

- Saque: `gloves`, `boots`.

### (7) O Arauto do Tributo → O Arauto Desperto — transição (ala 3, Salão das Oferendas) — **modelo novo `mob_herald_risen`**
`boss_r3_herald` "O Arauto do Tributo" (`mob_herald`, kit do Chefe de Mundo, id da raide) e a forma `boss_r3_herald_risen` "O Arauto Desperto".
Arena r ≈ 20, 4 altares (`boss_hint.altars`), ponto `boss_hint.herald_retreat` no fundo, 2 estados (`world_mark` `r3_oferendas_rachado`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–55% | Talho, **Correntes** (marca roxa em 3), Corneta (anéis + atordoar) | de hoje |
| **55% Transição** | "A corneta chama, e as oferendas respondem." — recua (`retreat`), `hold` enquanto viverem 4 `offering_altar` ou até `R3_HERALD_HOLD_MAX_S` (45 s); **Colheita** ligada: toda morte a 30 m cura o Arauto | R-N2 + `feed_mult` |
| fim do `hold` | o chão racha (`world_mark`: valas de brasa com colisor baixo) e ele volta **Desperto** (`shift_to`); altar vivo = cura `R3_HERALD_ALTAR_HEAL` (3%) | R-N2 `shift_to` + `heal_each` |
| 55–15% (Desperto) | **Caçada** (quem fica a > 12 m de todos leva a faixa e 2 cães) · **Correntes Erguidas** (espalhar ×3) · **Brasa nas Valas** (faixas pelas valas) | `hunt`; marca `chains`; barrage `line` |
| 15% | `enrage` 1,3 | `enrage` |
| **Heroica** | **Cinza que Fica**: as faixas das valas ficam `R3_HERALD_LINGER` (6 s) | barrage `linger` |

- O Arauto Chefe de Mundo (`herald`) não muda. Falas: intro "(a corneta soa, longa; desta vez, ninguém do lado de fora ouve)" · última "(as correntes caem; o Arauto, pela primeira vez, fica em silêncio)".
- Saque: `body`, `legs`.

### (8) O Trono Rubro — final (ala 3, arena de hoje, centro (0, -17,5))
`boss_red_throne` **sem mudar o que existe** (Muralha nas costas, Gota Dividida, Maré do Trono, F4 "tudo junto" com `death_atk`). **Fase nova** entre 40% e F4:

| Fase | O que acontece | Ferramenta |
|---|---|---|
| F1 | Muralha (de hoje) | `mob_throne_wall` |
| 70% | Gota Dividida (de hoje) | marca dupla |
| 40% | Maré do Trono (de hoje) | `tide_half` |
| **25% (nova) O Preço dos Cinco** | "(cinco sombras se erguem; cada uma já foi alguém)" — 2 ecos de povos (`throne_echo_*` com modelos de `ACT5_ECHOES`, sorteio do rng da sim) nos `quarters`, `ward_each` 0,3 | `phases.summon` `abs` + `ward_each` |
| F4 (`ACT5_THRONE_F4`) | tudo junto + cada queda +ATK (de hoje) | `enrage` + `death_atk` |
| **Heroica** | **O Último Duelo**: a partir de 40%, Desafio a cada 20 s | `heroic_phases` + `duel` |

- `hx5_throne` e `hx5_raid_throne` continuam fechando aqui; o Fim do Jogo segue no mesmo ponto.
- Saque: **`weapon`**, `offhand`.

**Saque R3** (Heroica = Ancestral +5): Juramentados `head`/`gloves` · Bruto `legs`/`boots` · Porta-Estandarte `body`/`head` · Balança `gloves`/`legs` ·
Fornalha `boots`/`body` · Executor `gloves`/`boots` · Arauto `body`/`legs` · Trono `weapon`/`offhand`.

---

## 3. Regras novas (precisam de aprovação; o resto é cardápio que já existe)

- ~~R-N4 Coro Afinado~~ **descartada** (P5 a, 2026-12-10): a Heroica do Coro é só o Uníssono a cada 16 s (`heroic_swap`).
- ~~R-N5 Pesagem~~ **não é regra nova** (conferido 2026-12-10): `place_marks` cria um hazard por vítima e copia `need`/`fail_summon` em cada um;
  `_land` conta os personagens dentro de **cada** círculo. Só falta o bot: `BotDungeon.split_soak` (metade da raide por marca), regra pequena de bot.
  Atenção: a vítima é sorteada (`no_tank`), os dois círculos podem cair perto; os pratos (ilhas) são o lugar onde o grupo leva cada marca.
- Nenhuma outra: transições usam R-N2, conselhos R-N1, prêmios R-N3. Ilhas novas pedem `BossSigView.ISLAND_LOOKS` (`mob_r2_comb_honey`,
  `mob_r3_scales_pans`); assinaturas pedem `Sfx.SIG_WARN`/`SIG_EFFECT`; skills `mob_r2_*`/`mob_r3_*` no `skills_catalog`.

## 4. Modelos novos (2 por raide; Blender/Fable)

**R2 `mob_comb_keeper` — A Guardiã dos Favos** (`swarm_bosses.py`, peças rígidas, `_sclip`; escala 1,3). Bicho de seis patas baixo e largo,
corpo de tatuzinho com placas de quitina osso-esverdeada (paleta do `swarm_bosses`), carregando nas costas uma **montanha de favos** de cera
(osso `tail`/`hive`) com células acesas em âmbar fosco (`glow_<id>_amber`, energia ≤ 1,5) e larvas que se mexem dentro (escala no osso `core`).
Cabeça pequena e cega, com dois palpos que pingam resina. Lida de cima: a mancha âmbar dos favos. Clipes do kit de chefe (`FAMILIES`);
`cast_ground` = bate as patas e os favos pingam (Mel que Queima), `summon` = os favos se abrem (larvas), `shout` = favos vibram. Nada roxo/vermelho no corpo.

**R2 `mob_choir_moth` — A Mariposa do Coro** (peças rígidas; flutua como o `mob_sylvare_echo`: inclinação no `body`, `root` erguido; escala 1,5).
Mariposa grande cujo tórax é um **cérebro-coral** (o mesmo material do Coro Faminto) com a fenda acesa; quatro asas largas (`wing_fl/fr/bl/br`)
com **olhos de âmbar** desenhados (círculos foscos, não brilho cheio), antenas plumosas, restos da casca da Crisálida presos nas patas. Bater
de asas lento no `idle`; `cast_ground` = asas para baixo (Bater de Asas), `atk_charge` = rasante, `cast` = sacode o pó. Pó como peças pequenas no `root`.

**R3 `mob_tribute_scales` — A Balança do Tributo** (`votive_bosses.py`, peças rígidas; escala 1,6). Construto de bronze escurecido: tronco-
pilar com um elmo sem rosto, uma **trave nos ombros** com dois **pratos** pendurados por correntes (ossos `pan_l`/`pan_r`, que inclinam),
pernas grossas como colunas, brasa baixa (`tint_glow` laranja-âmbar, nunca o vermelho de aviso) nos pratos. Na trave, os cinco nós de fita
pendurados (cores de `concordia_kit.RIBBONS`, queimadas nas pontas). Sem coroa de lâminas nem gota (símbolo do deus). `cast_ground` = um prato
desce com força, `atk_sweep` = varre com a trave, `summon` = um peso cai do prato.

**R3 `mob_herald_risen` — O Arauto Desperto** (rígido; escala 2,6, como o `herald`). O Arauto depois de beber as oferendas: mais alto, o
corpo de fuligem rachado com brasa por dentro, a corneta **partida e fundida** no peito, e as correntes de hoje **erguidas** atrás dele em
seis pontas, como asas rígidas (ossos `chain_*`). Pés não tocam o chão (paira baixo). `cast_ground` = as correntes descem, `shout` =
a corneta no peito sopra, `atk_charge` = avanço. Sem caveira, sem estrela de 8 pontas, sem a coroa do deus.

## 5. Mapas das alas

| Mapa | Novo? | Salões e pontos (`boss_hint`) | Notas para o construtor (`build_dungeons` + `act4_dress`/`act5_dress`) |
|---|---|---|---|
| `hive_heart_w1` | **novo** | Garganta (~50 m, curva) · **Gânglio** r ≈ 22, `council` 3 pontos a 120° r ≈ 9 · Corredor de Raiz · **Poço de Raiz** r ≈ 18, chefe no centro | biomassa em toda a ala (plano a 26,6 mm como nas masmorras); 10 bandos ≥ 14 m; chegada `SPAWN_chegada_hive_core` |
| `hive_heart_w2` | **novo** | **Campo Tomado** ~40 × 30, `pens` 4 currais · **Salão dos Favos** ~44 × 44, `combs` 5 placas r ≈ 4 (centro + 4 a ~11 m, tom âmbar fosco do chão) · **Cratera Funda** r ≈ 20, `lobes` 3 pontos (igual `ACT4_LOBES` relativo) | placas = manchas no vão livre da pilha de planos; nada saturado no chão; 10 bandos |
| `hive_heart` | **o de hoje** + salão novo | **Câmara da Crisálida** r ≈ 20 antes da arena: `chrysalis` (centro), `roots` 4 a r ≈ 10; 2 estados (`no_mark`/`mark: r2_casulo_aberto`, cacos com colisor baixo) · arena do Coração **não mudar** (centro (0, -17,5), pedestais, metades) | a Corte de hoje sai do corredor z 16–44 e vai para as alas (como no R1) |
| `throne_heart_w1` | **novo** | Pórtico (~40 m) · **Pátio** r ≈ 22, `council` 3 pontos · **Quartel** r ≈ 16 · **Praça dos Estandartes** r ≈ 18, `standards` 4 bases | bronze/cinza do Ato V; flâmulas = `horde.cloth`/`Dress.flag` (dobradas) |
| `throne_heart_w2` | **novo** | Bicas (`spouts` 4) **Fornalha** r ≈ 18 · Galeria · **Salão da Pesagem** r ≈ 20, `pans` 2 ilhas r ≈ 4,5 + `pans_alt` · **Cadafalso** r ≈ 18, `gates` 2 portões | lava = `glow_lava` plana só nas bicas; o chão da Pesagem em tons do próprio chão |
| `throne_heart` | **o de hoje** + salão novo | **Salão das Oferendas** r ≈ 20: `altars` 4 a r ≈ 10, `herald_retreat` no fundo; 2 estados (`r3_oferendas_rachado`: valas de brasa) · arena do Trono **não mudar** (`quarters`, `behind`, `faces`, metades) | fogueiras/brasas viram `FireFx` sozinhas (`glow_brasa*`) |

## 6. Recompensas da Heroica (R-N3)

| Raide | Montaria da Heroica (`raid`) | Título (todos os chefes na Heroica numa mesma vida) |
|---|---|---|
| R2 | **Escaravelho de Coral** (`coral_scarab`): recolor do `amber_scarab` — quitina escura, carapaça cor de coral-cérebro fosco, filete âmbar | **"Quem Calou o Coro"** |
| R3 | **Leão de Cinza Velada** (`veiled_ash_lion`): recolor do `ember_lion` — cinza claro, crina de fuligem, brasa âmbar baixa | **"Quem Não Pagou o Preço"** |
| Escada Completa (R1 + R2 + R3 Heroicas) | **Corcel da Concórdia** (`concord_steed`): recolor do `bronze_steed` em jade escuro com latão (P7) | feito + título **"Da Escada Inteira"** |

As montarias da Normal ficam como hoje (Escaravelho de Âmbar, Leão de Brasa, Corcel de Bronze). Ala Heroica limpa = 1 marca do Cofre (+4 R2, +5 R3).

## 7. Perguntas abertas (para o usuário)

**P1 Elenco**: de onde vêm os chefes novos?
(a) **[recomendo]** modelos de monstro do ato em escala de chefe + o Chefe de Mundo do ato (Coro Faminto, Arauto), ids próprios da raide; os 5 chefes de cada `rift_hive`/`rift_votive` ficam só lá.
(b) reusar chefes da masmorra grande (Debulhadora, Lanista...) como ecos da raide (menos trabalho de kit, repete o que o jogador já viu no 60).

**P2 História**: `hx4_heart` (55) e `hx5_throne` (60) passam pelas 3 alas?
(a) **[recomendo]** sim, como o R1 (P2 do M5): a história faz os 7/8 chefes na Normal.
(b) atalho só para a história (portal direto à ala 3 com a missão ativa).

**P3 Conselhos**: o que é a Heroica de cada conselho?
(a) **[recomendo]** R2 = chão de biomassa em volta de cada Voz (sem Laço); R3 = Laço do R-N1 de novo. Cada raide tem uma leitura diferente.
(b) Laço nos dois (mais simples, repetido).

**P4 Balança (R-N5)**: Pesagem com duas marcas de dividir ao mesmo tempo?
(a) **[recomendo]** sim, `need` por marca (regra pequena se o `mark` não fizer isso hoje) + bot `split_soak`.
(b) uma marca só, `alternate` com espalhar (sem regra nova; a luta fica parecida com a Noiva do R1).

**P5 Coro Afinado (R-N4)**: a Heroica do Coro pede canais sincronizados?
(a) **[recomendo]** não: Uníssono a cada 16 s na Heroica (sem regra nova; os bots já quebram ~20% e a sincronia seria injusta com eles).
(b) sim, `sync_s` (regra nova + bot que espera os outros dois).

**P6 Modelos novos**: aprova os quatro (Guardiã dos Favos, Mariposa do Coro, Balança do Tributo, Arauto Desperto)?
(a) **[recomendo]** sim, os quatro.
(b) trocar o Arauto Desperto por uma forma do Campeão (e o Arauto fica só Chefe de Mundo); a R3 usa então outro modelo novo para a transição.

**P7 Montarias**: Heroicas e Escada Completa.
(a) **[recomendo]** três recolores (Escaravelho de Coral, Leão de Cinza Velada, Corcel da Concórdia), nenhum modelo a mais.
(b) recolores nas Heroicas + **modelo novo** para a Escada (5º modelo de M6).
(c) Escada só com título (sem montaria).

**P8 Fase nova dos finais** (O Último Batimento / O Preço dos Cinco):
(a) **[recomendo]** vale também na Normal (como o Eco do R1); recalibrar `BOSS_CROWD_RAID`.
(b) só na Heroica (a Normal de hoje fica igual).

**P9 Mapa da ala 3**: `hive_heart` e `throne_heart`.
(a) **[recomendo]** o de hoje, mesmo visual, + o salão novo antes da arena (como a Estufa do R1).
(b) refazer a ala 3 inteira no molde 360 × 360 das alas novas.

**P10 Corrida do R3**: o Bruto Coroado com `death_atk` (cada queda o deixa mais forte) é corrida de dano + "não morrer". Aceita?
(a) **[recomendo]** sim (é o tema do Tributo).
(b) só `berserk_after` curto, sem `death_atk`.

## 8. Tamanho e riscos

| Pacote | Sim (core/data) | Blender | Jogo (game/) |
|---|---|---|---|
| **M6a R2** | 7 chefes + 5 lacaios + 5 origens da Corte, ~20 skills `mob_r2_*`, `RAID_LADDER` em 3 alas, `PORTAL_GATES`, `rift_boss_mods("hive_heart")`, `R2_*`, checks `--only=r2_` (mesmo molde dos `r1_`) — **M** | 2 modelos (swarm_bosses), 2 mapas novos + salão na ala 3 — **G** | `ISLAND_LOOKS`, `SIG_WARN`/`SIG_EFFECT`, `MOUNT_DYES`, `loading_art` (2 jpgs), `Music.MAP_THEME`, Diário — **P** |
| **M6b R3** | 8 chefes + 5 lacaios + 1 origem, ~22 skills, R-N5 (se P4 a), `R3_*`, checks `--only=r3_` — **M** | 2 modelos (votive_bosses), 2 mapas + salão — **G** | idem — **P** |
| Comum | Escada Completa (feito + montaria + título), 3 montarias no `MOUNT_KINDS` — **P** | — | ícones `action_mount_*` — **P** |

Ordem sugerida: R2 sim → R2 Blender (mapas primeiro, modelos em paralelo) → R2 sondas; depois R3 igual. ~2 dias por raide no ritmo do M5.

**Riscos**:
- **Bots na Balança**: dividir 10 em 5 + 5 pelas marcas é decisão nova de bot; sem ela a Heroica falha sempre (por isso a P4 b existe).
- **Biomassa em 3 mapas com 10 bots**: `CreepSystem` é ≤ 0,3 ms/tick num mapa; o Conselho Heroico planta até 9 nós parados (`voice_node`; nó que anda não existe e não foi pedido) — medir a fase `creep` com eles.
- **Coro Faminto em grupo de 5 (Normal 55)**: hoje é Chefe de Mundo para 8; o completo de 4 vence 0/20. Precisa de vida própria `R2_CHOIR_HP` e talvez 2 lobos na Normal.
- **Tributo na raide**: `tribute_arena` de 3 chefes da R3 (Bruto, Executor, Trono) — o medidor de arena precisa zerar entre lutas na mesma ala.
- **Arauto em transição**: `shift_to` de chefe de mundo com `feed_mult` (Colheita) ligada no `hold` pode curar com a morte de bots do 2º grupo — calibrar para não virar parede.
- **Duelo com 10**: `duel` com tanque desafiado em grupo de 10 = o 2º tanque pega; testar `BotTribute` no grupo de raide.
- **Orçamento**: ≤ 10 ms/tick por ala com 10 bots (`sim_probe --tiers`) nas duas raides; mapas de 360 × 360 com biomassa são o caso pior.
- **Originalidade**: nomes, falas e símbolos acima são próprios; nada da coroa-de-lâminas-com-gota fora do Trono.

## Decisões do usuário (2026-12-10)

Todas as opções recomendadas foram aceitas:
- **P1** (a) modelos de monstro do ato em escala de chefe + o Chefe de Mundo do ato (Coro Faminto, Arauto), ids próprios da raide; os chefes de `rift_hive`/`rift_votive` ficam só lá.
- **P2** (a) a história (`hx4_heart` no 55, `hx5_throne` no 60) passa pelas 3 alas e por todos os chefes; sem atalho.
- **P3** (a) Heroica do conselho R2 = biomassa em volta de cada Voz (sem Laço); R3 = Laço do R-N1.
- **P4** (a) Pesagem com duas marcas de dividir ao mesmo tempo, `need` por marca + bot `BotDungeon.split_soak`.
- **P5** (a) sem canais sincronizados: Heroica do Coro = Uníssono a cada 16 s; R-N4 descartada.
- **P6** (a) os 4 modelos novos: `mob_comb_keeper`, `mob_choir_moth`, `mob_tribute_scales`, `mob_herald_risen`.
- **P7** (a) três recolores: `coral_scarab`, `veiled_ash_lion`, `concord_steed` (Escada Completa); nenhum modelo a mais.
- **P8** (a) a fase nova dos finais vale também na Normal; recalibrar `BOSS_CROWD_RAID`.
- **P9** (a) ala 3 = mapa de hoje, mesmo visual, + salão novo antes da arena.
- **P10** (a) Bruto Coroado com `death_atk` (corrida de dano + "não morrer").

**Premissas conferidas no código (2026-12-10)**:
- **`need` por círculo com `count: 2`**: **confirmado**. `BossSignatures.place_marks` cria um hazard por vítima e copia `need`/`fail_summon`
  em cada um; `_land` conta os personagens dentro de cada círculo. A Pesagem não é regra nova (R-N5 cai); só a regra de bot `split_soak`.
- **`creep_node` num chefe que anda segue o corpo**: **não existe**. `CreepSystem.add_node` calcula as casas do raio uma vez, na posição de
  nascer. Sem regra nova: a Heroica das Três Vozes passa a plantar `voice_node` parados (lacaio com `creep_node` r 6, `own`, teto 3 por membro, matável).
- **Fase troca o raio de um nó**: **não existe** (nenhuma chave de fase; o raio é lido uma vez no `add_node`). Sem regra nova: a Boca-de-Raiz
  a 40% chama 2 `chamber_node` (nó-mãe) ao lado dela, como a Mãe-Ninho.

**Regras novas que restam no M6**: nenhuma de sistema (R-N1/R-N2/R-N3 já existem); uma regra pequena de bot (`split_soak`) e chaves de conteúdo
(`RAID_LADDER` em alas, `rift_boss_mods`, `R2_*`/`R3_*`, 3 montarias com `"raid"`, feito Escada Completa).
