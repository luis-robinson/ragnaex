# Depois do 60 — Masmorras Grandes, Dificuldades e Escada de Raides

> **Status**: RASCUNHO (2026-12-08). Nada implementado. **Decididas pelo usuário em 2026-12-08: D1 (a), D2 (b: 5 chefes, 35–45 min),
> D5 (a), D6 (b: 10 na Heroica)**. D3, D4, D7–D11 seguem como proposta até o usuário trocar.
> Pedido do usuário (2026-12-08): "como vai ser depois do 60? o sistema novo (Fendas/Maestria/Ancestrais), a progressão de raide,
> as masmorras — mas elas precisam ser maiores, tome as masmorras do WoW como exemplo".
> Estende [fim-de-jogo-60.md](fim-de-jogo-60.md) (Fendas, Marca, Ancestrais, Maestria: **continuam valendo**) e mexe nas raides
> `rift_heart` (50), `hive_heart` (55), `throne_heart` (60) ([ato5-tributo-55-60.md](ato5-tributo-55-60.md) §4, Corte de 2026-12-08).

## 0. Decisões (para o usuário)

| # | Pergunta | Opções | Proposta |
|---|---|---|---|
| D1 | Masmorras do 60 x Fendas | (a) as **5 Fendas viram masmorras grandes** (mesmo id, mapa novo) e o nível infinito da Fenda vira a dificuldade **Mítica** delas · (b) 5 masmorras novas à parte, Fendas ficam como estão | **decidido (a)**: uma masmorra por ato já é o tema das Fendas; o jogador aprende o mapa uma vez e sobe de dificuldade nele (como Mítica+ do WoW). `rift_best` do save continua valendo |
| D2 | Tamanho da masmorra | (a) 4 chefes, 16–20 bandos, 25–35 min · (b) **5 chefes, 22–26 bandos, 35–45 min** · (c) 3 chefes, ~20 min | **decidido (b)** (masmorra do WoW clássico/Wrath: 5 chefes) |
| D3 | Dificuldades | (a) **Normal / Heroica / Mítica (nível L)** · (b) só Heroica + Mítica | **(a)**: Normal é onde se aprende o mapa |
| D4 | Afixos na Mítica (estilo Mítica+) | (a) **sim**, 1 a partir do L4, 2 no L7, 3 no L10 · (b) não | **(a)**; **sem relógio** (a D5 do GDD do 60 fica) |
| D5 | Escada de raides | (a) **as 3 raides de hoje crescem em alas** (6/7/8 chefes) e ganham a versão **Heroica do 60**, uma depois da outra · (b) raide nova do 60 do zero, as 3 ficam pequenas | **decidido (a)**: reaproveita história, arte e a Corte já feita; vira a escada R1→R2→R3 |
| D6 | Tamanho do grupo de raide | (a) 5, como hoje · (b) **10 na Heroica do 60** (dois grupos de bots), a Normal do nível do ato fica 5 | **decidido (b)**: raide com 5 é masmorra comprida; mexe em `PartySystem` (arquitetura, ver §9) |
| D7 | Trava (lockout) | (a) **sem trava por tempo real**; o progresso da raide fica salvo até terminar/resetar; 1ª vitória de cada chefe por dificuldade garante peça · (b) trava semanal de tempo real | **(a)**: jogo single-player, sem calendário |
| D8 | Escada de saque | (a) **pelo `+N` das cópias que já existem** (Heroica solta +3, raide Heroica +5...) e Ancestral cai na raide · (b) raridade/ilvl novo | **(a)**: zero sistema novo de item; ver §6 |
| D9 | Chefes inéditos | (a) **masmorras reaproveitam chefes dos atos com mecânica nova; cada raide ganha 2 modelos novos** · (b) tudo reaproveitado · (c) 1 modelo novo por masmorra também | **(a)** |
| D10 | Cofre (estilo Grande Cofre) | (a) **Cofre da Concórdia**: a cada 8 corridas (masmorra/ala) escolhe 1 de 3 peças · (b) não | **(a)**: proteção contra azar |
| D11 | Masmorras de subir de nível (`dg_*` 1–55) | (a) fora deste GDD (as mesmas ferramentas servem depois) · (b) crescer também | **(a)** |

## 1. Fantasia e o laço do 60

O Tributo acabou, mas a memória do mundo ficou rachada. Cada ato virou um lugar que se pode descer de novo, **inteiro**: não um
salão com um chefe, mas uma masmorra de verdade, com corredores, bandos, atalhos, um evento no meio e cinco chefes. O grupo de
bots desce com você, puxa bando por bando e aprende a luta.

**Laço semanal sem semana** (o que o jogador faz no 60, em ordem):
1. **Masmorra Normal** (aprende o mapa) → **Heroica** (lendário 60 +3, primeiras Ancestrais) → **Mítica L** (a Fenda de hoje, infinita, Marcas).
2. **Raide R1** Normal → Heroica do 60 → abre **R2** → abre **R3** (Ancestral +5, montarias, títulos).
3. Tudo dá XP de **Maestria** e **Marcas**; Marcas compram/aprimoram Ancestrais e abrem a **Chave** (já existe).

## 2. Referência: masmorra do WoW → RagnaEx

| | Masmorra WoW (5 jogadores) | RagnaEx hoje (Fenda/`dg_*` 45+) | **Alvo (D2 a)** |
|---|---|---|---|
| Chefes | 3–5 (último com fases) | 1–2 | **5** (4 + final de 3 fases) |
| Bandos | 15–25, com patrulhas | ~10 grupos, ~20 monstros | **22–26 bandos de 3–5 (~90 monstros) + 3–4 patrulhas** |
| Tempo | 25–45 min | 6–10 min | **25–35 min Normal com 5 bots no 60** (era 35–45; §11.2) |
| Forma | linear com 1 bifurcação, atalhos | anel/árvore de 6–9 salões | **18–22 salões**, 1 bifurcação (2 chefes em qualquer ordem), **2 atalhos** que abrem |
| Evento | escolta, manopla, quebra-cabeça | — | **1 evento** por masmorra (§3.3) |
| Bando | 1 "notável" (conjurador a interromper, curandeiro) | todos iguais | **1 notável por bando** a partir do 5º |
| Mapa | — | 200 × 200, uso ~110 m | **360 × 360**, caminho entrada→final **600–700 m** |

Conta do tempo (Normal): 24 bandos × ~50 s + 5 chefes × ~2,5 min + evento ~3 min + caminhada ~4 min ≈ **40 min**.

## 3. Masmorras do 60

### 3.1 Molde de toda masmorra (a "corrida")
1. **Entrada** — eco do NPC (missões de dentro só na Mítica, como hoje), 2 bandos de aquecimento, sem notável.
2. **Ala A** — 4–5 bandos → **Chefe 1** (2 mecânicas, fácil de ler) → abre o **atalho 1** de volta à entrada.
3. **Evento** (§3.3) — 3–4 min, trava a porta até acabar.
4. **Bifurcação** — Ala B e Ala C, 3–4 bandos cada, **Chefe 2 e Chefe 3 em qualquer ordem** (como as Catacumbas).
5. **Selo** — abre com 2 e 3 mortos (`door`/`PORTAL_GATES.bosses`, já existe) → **Ala D**, 4–5 bandos com notáveis →
   **Chefe 4** (o "guardião do salão": luta de lacaios ou conselho) → abre o **atalho 2**.
6. **Antessala** — 2 bandos de elite.
7. **Salão final** — **Chefe 5**, 3 fases, `berserk_after` como os chefes de raide.

Regras:
- Bandos **não renascem** durante a corrida (spawners `spent`, como a Fenda). Patrulhas andam por `MOB_PATROLS`.
- Morrer: renasce na entrada; **atalhos abertos** encurtam a volta (é para isso que eles existem).
- Chefe que reseta (todos morreram ou leash) volta com vida cheia; os bandos mortos continuam mortos.
- Um bando = 3–5 monstros a ≤ 6 m um do outro, aggro em grupo (puxar um puxa o bando). Distância entre bandos ≥ 14 m
  (não puxar dois por acidente). **Notável** = monstro com skill canalizada que se interrompe (`boss_signature`/canal com
  "interrompa!", já lido pela `BossBar`) ou curandeiro, marcado com aro próprio.

### 3.2 As cinco (D1 a: mesmos ids das Fendas)
Chefes = os do ato "em eco", com **uma mecânica nova cada** (D9 a). Todos os monstros e modelos existem.

| Masmorra (`id`) | Chefe 1 | Chefes 2 e 3 (qualquer ordem) | Chefe 4 | Chefe final (3 fases) | Evento |
|---|---|---|---|---|---|
| **Cripta Profunda de Vel'Thar** (`rift_velthar`) | `bone_captain` | `wailing_widow` · `count_vargo` | `crypt_lord` | `lich_king` | **Velas Negras**: acender 4 braseiros enquanto levas de mortos vêm (defesa, `RaidSystem` em miniatura) |
| **Forja Profunda de Kharzun** (`rift_kharzun`) | `boss_crossbow_master` | `boss_ulgra` · `boss_kragmar` | `boss_ghar` (Muralha) | `boss_durgash` | **O Anão Ferreiro**: escolta pela ponte da forja (NPC com `route`, morre = recomeça o evento) |
| **Baile Sem Fim** (`rift_lumeria`) | `boss_varo` | `boss_prima_donna` · `boss_countess` | `boss_ressoa` | `boss_sylvare_echo` | **A Dança dos Espelhos**: pisar nos 5 espelhos na ordem que acende (objetos `use`/`reach`) |
| **Colmeia Profunda** (`rift_hive`) | `boss_thresher` | `boss_cocoon_grandmother` · `boss_grand_valve` | `boss_brood_queen` | `boss_nest_mother` | **Queimar a Biomassa**: 3 nós da colmeia vivos fecham o corredor (`CreepSystem.set_region`) |
| **Arena Eterna** (`rift_votive`) | `boss_hargo` | `boss_lanista` · `boss_houndmistress` | `boss_founder` | `boss_eternal_champion` | **O Torneio**: 3 ondas de duelistas na arena (`tribute_arena` com `death_need`) |

Mecânica nova por chefe: escolhida no pacote de cada masmorra, do cardápio que já existe (`ward`, `phases.summon`, `barrage`,
`islands`, `soak`/`spread`, `hunt`, `duel`, `tide_half`, `sacrifice`, `pull`); só entra regra nova se nenhuma servir.

### 3.3 Eventos (ferramentas que já existem)
| Tipo | Como | Feito com |
|---|---|---|
| Defesa | segurar um ponto N ondas | `RaidSystem` (rota curta dentro do mapa) |
| Escolta | NPC anda uma rota; morre = recomeça | NPC com `route` + `GuardBrain` |
| Quebra-cabeça | objetos na ordem certa | objetos `rift` de `use`/`reach` (E4) |
| Limpeza | matar os nós para abrir a passagem | `CreepSystem` / spawners com `if` |
| Torneio | ondas numa arena fechada | `tribute_arena` |

**Como ficou (M3, 2026-12-08).** Os cinco tipos moram num só `DungeonEventSystem` (despacho por `dungeon.event.kind`, `NAMES`,
`info()` com `text` para o rastreador); todos fecham as mesmas portas `rift_gate` "event" enquanto correm, começam com o 1º chefe
morto e alguém no salão, e voltam ao começo se o grupo inteiro cai. Números em `Balance.DG60_EVENT_*`; check `_check_dg60_events`.
- **Velas Negras** (`candles`, Vel'Thar): as 5 velas (`braziers`) são objetos F no `m["gather"]` (chave `event`, forma `candle` do
  GatherView), prontos só com o evento correndo; canal de `GATHER_TIME` que o golpe não corta, jogador ou bot. Levas de 3 mortos do
  Ato I a cada 14 s enquanto houver vela apagada; todas acesas + leva morta = feito. Rastreador "Velas 3/5"; acesa = chama lilás (`DungeonEventView`).
- **O Anão Ferreiro** (`escort`, Kharzun): NPC sentinela sem cérebro (eco do `guard_knight`, vida 4× a média do grupo) que a regra anda
  pela `route` a 2,4 m/s só com alguém do grupo a até 9 m; levas de 3 orcs/goblins a cada 14 s vão nele. Caiu = leva some, ele renasce no
  começo (portas seguem fechadas); chegou = feito. Rastreador "Ferreiro 60%". (No lugar de `route` + `GuardBrain`: o GuardBrain sairia da rota para brigar.)
- **A Dança dos Espelhos** (`mirrors`, Lumeria): ordem dos 5 pelo rng da sim; um acende por vez (facho jade) e alguém pisa nele (1,6 m) em
  9 s. Entrar noutro espelho ainda não pisado ou o tempo acabar = 3 convidados de castigo e a sequência recomeça (ordem nova). 3 sequências +
  leva morta = feito. Rastreador "Sequência 2/3".
- **Queimar a Biomassa** (`nodes`, Colmeia): 3 `hive_node` nos `nodes` (cospem Roedores; a biomassa do `CreepSystem` recua sozinha quando
  cada um cai) + 2 do enxame a cada 20 s. Os 3 mortos = feito. Rastreador "Nós 1/3".
- **Bots** (`BotDungeon.event_task`, também com o jogador liderando): dano acende a vela apagada mais perto (divisão gulosa por id) e aperta F;
  todos ficam com o ferreiro e batem nos atacantes (quem cura cola nele); o bot (não tanque) mais perto vai ao espelho aceso e `event_guard`
  tira todo passo de espelho errado; dano bate nos nós. Grupo de 5 bots sem jogador termina os quatro no check (18-47 s de evento).

### 3.4 Arena Eterna — mecânicas (M1)
Só nos ecos da instância (`MapsCatalog.rift_boss_mods("rift_votive")`, aplicadas em `RiftSystem.echo_def`); o chefe do catálogo e o de
subir de nível não mudam. "Nova" vale em todas as dificuldades; "Heroica" vale na Heroica e na Mítica. Números em `Balance.DG60_*`.
O Torneio (evento): depois do Hargo, entrar no salão fecha as portas; `DG60_EVENT_WAVES` (3) ondas de 2/3/4 duelistas votivos, a
última com um eco de campeão (`votive_echo_death_knight`); onda limpa = a próxima em 2 s; o grupo inteiro morto zera o evento.

| Chefe | | Mecânica | O que o jogador vê | Como vencer | Bots |
|---|---|---|---|---|---|
| Hargo | Nova | **Cinza da Bandeira** (`mob_dg60_hargo_ash`, `barrage`) | 3 círculos avisados (vermelho-laranja) caem em volta de alguém | sair dos círculos antes de caírem | fogem (barrage) |
| Hargo | Heroica | **Correntes da Bandeira** (`mob_dg60_hargo_chains`, marca `spread` ×3, roxo) | três aliados ganham correntes com um círculo cada | afastar-se uns dos outros até elas estourarem | sim (spread) |
| Lanista | Nova | **Rede da Arena** (`mob_dg60_lanista_net`, `barrage` em anéis + lentidão) | dois anéis avisados se abrem em volta dele, um depois do outro | ficar no vão entre os anéis ou longe | fogem (barrage) |
| Lanista | Heroica | **Carrascos Protegem** (fase a 55%: 2 Carrascos pelos portões + `ward` 60%) | "Protegido" na barra; dois Carrascos entram | matar os Carrascos (o escudo cai com eles) | sim (tirar lacaio) |
| Matilheira | Nova | **Presa Dividida** (`mob_dg60_hound_prey`, marca `soak`, dourado) | um círculo dourado segue uma vítima por 5 s | todos dentro do círculo: o golpe se divide | sim (soak) |
| Matilheira | Heroica | **Trela de Ferro** (`mob_dg60_hound_leash`, `pull` + lentidão) | ela puxa quem está mais longe para a boca | curandeiros/atiradores perto de pilares; o tanque vira a boca | nada a fazer (só dano) |
| Fundidora | Nova | **Brutos do Molde** (fase a 50%: 2 Brutos Moldados + `ward` 60%) | "Protegido"; dois Brutos saem do molde | matar os Brutos (ou deixá-los no tanque e virar o dano) | sim (tirar lacaio) |
| Fundidora | Heroica | **Chuva de Bronze** (`mob_dg60_founder_rain`, `barrage` com poças que ficam 6 s) | 4 círculos avisados; o bronze fica no chão e queima | sair e arrastar a chefe para longe das poças | fogem do aviso; poça que fica: parcial |
| Campeão Eterno | Nova | **Glória Dividida** (`mob_dg60_champ_glory`, marca `alternate`: dourado juntar / roxo espalhar) | ou um círculo dourado (juntar) ou dois roxos (espalhar), alternando | ler a cor: dourado = todos juntos, roxo = longe | sim (soak/spread) |
| Campeão Eterno | Heroica | **O Último Duelo** (`mob_dg60_champ_duel`, `duel`) | anel roxo prende o desafiado com o Campeão; quem entra sangra | o desafiado aguenta/bate sozinho; o resto fica fora e cuida dos ecos | sim (BotTribute: Desafio) |

### 3.5 Mecânicas das outras quatro (M3)
Mesmo molde do §3.4: `MapsCatalog.rift_boss_mods(<rid>)`, só nos ecos da instância grande (`RiftSystem.apply_boss_mods`); o chefe do
catálogo, a Fenda pequena (sem bloco `dungeon`) e o chefe de subir de nível não mudam. "Nova" = todas as dificuldades; "Heroica" =
Heroica e Mítica. Skills `mob_dg60_*` (skills_catalog), números em `Balance.DG60_*` (comuns + blocos `DG60_VT_*`, `DG60_KZ_*`,
`DG60_LU_*`, `DG60_HV_*`), som das assinaturas em `Sfx.SIG_WARN`/`SIG_EFFECT`. Check `_check_dg60_boss_mods` (`--only=dg60_boss_mods`).
Regras do pacote: só efeitos que já existem (nenhuma regra nova); tudo relativo ao chefe (faixas, anéis, marcas, caçada, duelo,
puxão): **nenhuma depende de ponto do mapa** (`boss_hint`), então os mapas podem mudar sem mexer aqui; sem ilhas (pediriam visual
novo em `BossSigView.ISLAND_LOOKS`). Contra o "um golpe só" da Arena: fora das marcas de dividir, nenhum golpe novo passa de
1,5 × ATK (check); a ameaça é ficar parado ou no lugar errado. Comuns: anéis que pulsam = `DG60_PULSE_RINGS` (2 anéis, 2 pisadas,
a 2ª 2,5 m mais para fora: o lugar seguro muda); Caçada = vão `ACT5_HUNT_GAP` (o mesmo que os bots seguem), aviso 1,8 s;
Duelo = anel `ACT5_DUEL_R` por `ACT5_DUEL_TIME`, preparo 1,5 s; "precisa de N" = `DG60_NEED_N` (3) embaixo, senão cai inteiro e
nascem lacaios.
Vorgul (sonda M3, Normal, 1 corrida cada): com o kit de sempre a ×20 de vida as chuvas no mais longe matavam a retaguarda sem
parar: Saraivada somada 1900 s / 44 mortes; sem a Saraivada 1222 / 43 (o kit é a causa); trocando só o Virote Perfurante > 2400 / 46;
trocando o Virote e a Chuva de Flechas de Fogo pela Saraivada 636 / 18. A mecânica nova é essa troca (fase `drop` em
`DG60_KZ_CROSSBOW_SWAP_HP`), não um golpe a mais. Ainda acima do Hargo (~160 s): calibrar com mais corridas.

| Masmorra | Chefe | | Mecânica | O que o jogador vê | Como vencer | Bots |
|---|---|---|---|---|---|---|
| Vel'Thar | Capitão de Ossos | Nova | **Muralha de Lanças** (`mob_dg60_captain_spears`, 3 faixas) | três faixas paralelas avisadas cruzam alguém | sair das faixas | fogem (barrage) |
| Vel'Thar | Capitão de Ossos | Heroica | **Caça aos Desgarrados** (`mob_dg60_captain_muster`, `hunt`, 2 Servos de Ossos) | quem ficou a > 12 m de todos ganha uma faixa de salto; servos caem no fim | ficar perto de um aliado | sim (Caçada) |
| Vel'Thar | Viúva Lamentosa | Nova | **Lamento em Ondas** (`mob_dg60_widow_waves`, 2 anéis + lentidão) | dois anéis em volta dela, um depois do outro | ficar no vão ou longe | fogem |
| Vel'Thar | Viúva Lamentosa | Heroica | **Fique Comigo** (`mob_dg60_widow_stay`, `duel`) | anel roxo prende um com ela; quem entra sangra | o preso aguenta; o resto fica fora | sim (anel) |
| Vel'Thar | Conde Vargo | Nova | **Sangria** (`mob_dg60_vargo_bleed`, espalhar ×2, sangue fica 4 s) | dois círculos seguem duas vítimas e deixam poça | afastar-se e largar a poça longe | sim (spread) |
| Vel'Thar | Conde Vargo | Heroica | **Banquete de Sangue** (`mob_dg60_vargo_feast`, canal 4 s) | "INTERROMPAM O BANQUETE!"; completo = cura 5% + ATK +20% | bater/atordoar no canal (vulnerável 15%) | sim (canal) |
| Vel'Thar | Senhor da Cripta | Nova | **Fôlego Roubado** (`mob_dg60_crypt_breath`, dividir) | círculo dourado segue uma vítima por 5 s | todos dentro | sim (soak) |
| Vel'Thar | Senhor da Cripta | Heroica | **Abraço da Cripta** (`mob_dg60_crypt_embrace`, puxa a 14 m + círculo de 6 m em 2 s) | todos puxados para ele, círculo em volta | correr para fora dos 6 m | fogem |
| Vel'Thar | Azhar, o Lich-Rei | Nova | **Filactéria Partida** (`mob_dg60_lich_phylactery`, dividir com 3) | círculo dourado; com < 3 dentro cai inteiro e 2 Ossos se erguem | 3+ juntos | sim (soak) |
| Vel'Thar | Azhar, o Lich-Rei | Heroica | **Inverno Eterno** (`mob_dg60_lich_winter`, anéis que pulsam + lentidão de gelo) | dois anéis, duas pisadas; a 2ª mais longe | mexer-se entre as pisadas | fogem |
| Kharzun | Mestre Besteiro Vorgul | Nova | **Saraivada em Fileiras** (fase a 98%: entra `mob_dg60_crossbow_volley`, 3 faixas avisadas; saem o Virote Perfurante sem aviso e a Chuva de Flechas de Fogo, `drop`) | três faixas de virotes no lugar das chuvas que caçavam a retaguarda | sair das faixas | fogem |
| Kharzun | Mestre Besteiro Vorgul | Heroica | **Virote de Cerco** (`mob_dg60_crossbow_siege`, dividir) | círculo dourado na vítima | todos dentro | sim (soak) |
| Kharzun | Ulgra Presa-Atroz | Nova | **Cerco dos Ginetes** (`mob_dg60_ulgra_circle`, 2 anéis + lentidão) | dois anéis em volta dela | vão ou longe | fogem |
| Kharzun | Ulgra Presa-Atroz | Heroica | **Caça da Presa-Atroz** (`mob_dg60_ulgra_hunt`, `hunt`, 1 Ginete) | o isolado ganha a faixa; um Ginete cai | ficar perto de alguém | sim (Caçada) |
| Kharzun | Kragmar Martelo-Negro | Nova | **Fendas de Lava** (`mob_dg60_kragmar_cracks`, 2 faixas que ficam 5 s) | faixas avisadas viram lava | sair e não voltar | fogem do aviso; lava que fica: parcial |
| Kharzun | Kragmar Martelo-Negro | Heroica | **Lingote Pesado** (`mob_dg60_kragmar_ingot`, dividir com 3) | círculo dourado; com < 3 vira 2 golens | 3+ juntos | sim (soak) |
| Kharzun | Senhor da Guerra Ghar | Nova | **Corrente do Senhor da Guerra** (`mob_dg60_ghar_chain`, puxa o mais longe + raiz) | o de trás é puxado para a frente dele | ficar atrás de cobertura / tanque vira | nada a fazer (só dano) |
| Kharzun | Senhor da Guerra Ghar | Heroica | **Duelo de Honra** (`mob_dg60_ghar_honor`, `duel`) | anel roxo, um contra um | o preso aguenta; o resto fora | sim (anel) |
| Kharzun | Durgash | Nova | **Correntes dos Clãs** (`mob_dg60_durgash_chains`, espalhar ×3, roxo) | três correntes com círculo | afastar-se | sim (spread) |
| Kharzun | Durgash | Heroica | **Terremoto do Trono** (`mob_dg60_durgash_quake`, anéis que pulsam) | duas pisadas, a 2ª mais longe | mexer-se | fogem |
| Lumeria | Varo Taça-Cheia | Nova | **Brinde do Anfitrião** (`mob_dg60_varo_toast`, dividir) | círculo dourado | todos dentro | sim (soak) |
| Lumeria | Varo Taça-Cheia | Heroica | **Convidados de Honra** (fase a 50%: 2 Convidados + `ward` 60%) | "Protegido"; dois convidados entram | matar os convidados | sim (tirar lacaio) |
| Lumeria | A Prima-Donna | Nova | **Dueto Desafinado** (`mob_dg60_prima_duet`, espalhar ×2) | dois círculos seguem duas vítimas | afastar-se | sim (spread) |
| Lumeria | A Prima-Donna | Heroica | **Holofotes** (`mob_dg60_prima_lights`, 3 faixas + lentidão) | três faixas de luz | sair das faixas | fogem |
| Lumeria | A Condessa Refletida | Nova | **Valsa Refletida** (`mob_dg60_countess_waltz`, cortejo de 3 faixas encadeadas) | três faixas em cadeia; ela investe por elas | sair do caminho | fogem |
| Lumeria | A Condessa Refletida | Heroica | **Duelo de Esgrima** (`mob_dg60_countess_duel`, `duel`) | anel roxo | o preso aguenta; o resto fora | sim (anel) |
| Lumeria | Mestra Ressoa | Nova | **Tutti e Solo** (`mob_dg60_ressoa_tutti`, marca alternada) | dourado (juntar) ou dois roxos (espalhar) | ler a cor | sim |
| Lumeria | Mestra Ressoa | Heroica | **Crescendo** (`mob_dg60_ressoa_crescendo`, anéis que pulsam) | duas pisadas | mexer-se | fogem |
| Lumeria | O Eco de Amarante | Nova | **Corredor de Espelhos** (`mob_dg60_echo_mirrors`, 3 faixas que ficam 3 s) | faixas que cortam e ficam | sair e não voltar | fogem do aviso |
| Lumeria | O Eco de Amarante | Heroica | **Gole Final** (`mob_dg60_echo_last_sip`, puxa + círculo de 6 m) | puxados para ela, círculo em volta | correr para fora | fogem |
| Colmeia | A Debulhadora | Nova | **Sulcos** (`mob_dg60_thresher_furrows`, 3 faixas) | três faixas | sair | fogem |
| Colmeia | A Debulhadora | Heroica | **Debulha os Desgarrados** (`mob_dg60_thresher_hunt`, `hunt`, 2 Roedores) | o isolado ganha a faixa | ficar perto de alguém | sim (Caçada) |
| Colmeia | A Avó-Casulo | Nova | **Fios de Seda** (`mob_dg60_granny_silk`, espalhar ×2 + raiz 1 s, roxo) | dois fios com círculo | afastar-se | sim (spread) |
| Colmeia | A Avó-Casulo | Heroica | **Teia que se Fecha** (`mob_dg60_granny_web`, 2 anéis + raiz 1 s) | dois anéis | vão ou longe | fogem |
| Colmeia | A Válvula-Mor | Nova | **Contração** (`mob_dg60_valve_squeeze`, anéis a 6-9 e 12-15 m) | dois anéis largos em volta dela | colado nela ou bem longe | fogem |
| Colmeia | A Válvula-Mor | Heroica | **Bolhas Ácidas** (`mob_dg60_valve_bubbles`, espalhar ×3, ácido fica 5 s) | três círculos que deixam poça | espalhar e largar longe | sim (spread) |
| Colmeia | A Rainha-Ninhada | Nova | **Geleia Real** (`mob_dg60_queen_jelly`, 3 círculos que ficam 5 s) | círculos que viram poça | sair e arrastar a chefe | fogem do aviso; poça: parcial |
| Colmeia | A Rainha-Ninhada | Heroica | **Zumbido da Ninhada** (`mob_dg60_queen_buzz`, anéis que pulsam) | duas pisadas | mexer-se | fogem |
| Colmeia | A Mãe-Ninho | Nova | **Batimento Duplo** (`mob_dg60_mother_heartbeat`, marca alternada) | dourado ou roxo | ler a cor | sim |
| Colmeia | A Mãe-Ninho | Heroica | **Raízes em Fileira** (`mob_dg60_mother_roots`, 4 faixas + raiz 1 s) | quatro faixas | sair | fogem |

## 4. Dificuldades (D3, D4)

A escala é **por entidade** na instância (`SimEntity.rift_level/rift_hp_mult/rift_atk_mult`, já existe); o `MonsterDef` não muda.

| Dificuldade | Monstros | Chefes | Saque (§6) | Abre com |
|---|---|---|---|---|
| **Normal** | eco do 60 × `DG60_NORMAL` (**bandos HP ×15, chefes HP ×20, ATK ×1,25**; decisão do usuário 2026-12-08 depois da sonda do M1: "×5 HP, 26 bandos", alvo 25–35 min) | mecânicas base | lendário 60 +0/+1 | nível 60 + `ACT5_END_QUEST` |
| **Heroica** | × `DG60_HEROIC` (HP 1,4 / ATK 1,0; era 1,6/1,3: perdia 2/2 com a Normal nova, §11.2) | + **1 mecânica heroica** (fase com `heroic: true`) | lendário 60 +3, Ancestral 5% no final | Normal vencida |
| **Mítica L** | masmorra grande: Heroica × `RIFT_HP_GROWTH^L` / `RIFT_ATK_GROWTH^L` (L1 já acima da Heroica; `diff_hp_mult(..., big)`); Fenda pequena: fórmula de sempre | heroica + afixos | Marcas + regra de hoje | Heroica vencida; L sobe como hoje (vencer = +1, 3 missões = +2) |

**Afixos da Mítica** (D4 a; um sorteio fixo por nível, igual para todos os mapas naquele nível; nada de relógio):
- L1+: **Fortificado** (L ímpar: bandos HP ×1,3, ATK ×1,15) ou **Tirânico** (L par: chefes HP ×1,4, ATK ×1,15).
- L4+ (+1), L7+ (+2), L10+ (+3), de: **Vulcânico** (círculos avisados sob quem está longe: `place_barrage`),
  **Sanguinário** (monstro morto deixa poça que cura monstros: `zone`), **Inspirador** (1 por bando dá imunidade a controle aos
  vizinhos: aura), **Explosivo** (orbe de 1 golpe que estoura em 6 s: monstro novo simples), **Tributo** (cada morte do grupo
  = +5% ATK dos monstros até o fim: regra do Ato V).
- Afixo novo = regra só de sim, números em `Balance.MYTHIC_AFFIX_*`, aviso na gramática de cor (`FxManager.DANGER*`); os bots
  já fogem de `barrage` e de chão avisado.
- **Feito (M2, 2026-12-08)**: `AffixSystem` (core/sim/systems/affix_system.gd, contrato no topo), ganchos no `RiftSystem`
  (prepare/on_kill/tick/info), `Sim.rift_affixes(L)`, linha na janela da Pedra. Sorteio: extra i (0..2) = `MYTHIC_AFFIX_POOL[(L + 2i) % 5]`
  (L4 Tributo; L7 Inspirador + Tributo; L10 Vulcânico + Inspirador + Tributo; os 5 aparecem entre L4 e L13). Números:
  Fortificado bandos HP ×1,3 / ATK ×1,15; Tirânico chefes HP ×1,4 / ATK ×1,15; **Vulcânico** a cada 7 s, quem está a > 7 m (e ≤ 30 m)
  de todo monstro na briga ganha um círculo de 2,4 m que cai em 1,6 s (golpe 0,9 × ATK do monstro mais perto, não esquivável; vermelho-laranja);
  **Sanguinário** poça de 3 m por 16 s (monstro com XP; lacaio de chefe não deixa), cura 5% da vida máxima por s aos monstros dentro (até 10 poças; névoa verde-doente + gotas
  no monstro curado, buff `affix_sanguine`; não é aviso de dano); **Inspirador** 1 por bando (≥ 2 vivos), raio 8 m, imunidade a controle
  renovada a cada 0,5 s (auréola no inspirador, borda de "imune" nos vizinhos; nunca chefe); **Explosivo** a cada 9 s de briga um
  orbe `mythic_orb` (1 de vida, parado, modelo do Ovo, chama acesa) perto de um monstro na briga, até 3; vivo em 6 s estoura 25% da vida
  de todo personagem a até 40 m; **Tributo** +5% ATK por morte do grupo (soma, vale para quem nasce depois). Bots: DPS a até 26 m
  troca para o orbe; quem segura um monstro dentro da poça o arrasta 3,5 m para fora. Check `_check_mythic_affixes` (`--only=mythic_affixes`);
  sonda `dungeon_probe -- --dg=rift_votive --diff=mythic --mythic_level=10` (linha AFFIX); fotos `-- --rift_shot=<pasta> --rift_affixes`.

## 5. Escada de raides (D5 a, D6 b)

### 5.1 Forma
Raide do WoW = 8–10 chefes em alas. Aqui: **cada raide vira 3 alas = 3 mapas encadeados** por porta (`parent_map` em cadeia,
como as Catacumbas → Trono). Cada ala ~30–45 min; a raide inteira ~1h30–2h. A Corte de 2026-12-08 vira o lixo da 1ª ala.

| Raide | Hoje | **Alvo** | Normal (como hoje) | **Heroica do 60** |
|---|---|---|---|---|
| **R1 Coração da Fenda** (`rift_heart`, Ato III) | Corte + Eco de Sylvare | **6 chefes** (2 + 2 + 2) | 50, grupo de 5 | 60, grupo de 10 |
| **R2 Coração da Colmeia** (`hive_heart`, Ato IV) | Coro + Coração do Coro | **7 chefes** (2 + 3 + 2) | 55, 5 | 60, 10 |
| **R3 O Trono Rubro** (`throne_heart`, Ato V) | Guarda + Trono Rubro | **8 chefes** (3 + 3 + 2) | 60, 5 | 60, 10 |

- Último chefe de cada raide = **o chefe de hoje** (Sylvare, Coração do Coro, Trono Rubro), sem perder as fases que já tem.
- Cada raide ganha **2 modelos novos** (D9 a; Blender/Fable) e reaproveita o resto dos modelos do ato.
- **Tipos de luta** que toda raide tem de misturar (o que faz raide do WoW parecer raide): **conselho** (2–3 chefes juntos que
  dividem a vida ou se curam), **corrida de dano** (`berserk_after` curto, pouca mecânica), **posicionamento** (`soak`/`spread`,
  ilhas), **lacaios** (`ward` enquanto vivem), **transição** (fase em que o chefe sai e a arena muda), **final de 3–4 fases**.
- Portas de ala: abrem com os chefes da ala anterior mortos (`PORTAL_GATES.bosses`).

### 5.2 Progressão (a escada)
- **R1 Heroica** abre com a R1 Normal vencida. **R2 Heroica** abre com o final da R1 Heroica. **R3 Heroica** com o da R2.
- **Progresso salvo (D7 a)**: chefes mortos ficam mortos naquela dificuldade até o jogador vencer o final ou apertar
  "Recomeçar raide" na porta (equivalente ao ID do WoW, sem relógio). Sair no meio não perde o que caiu.
- **Primeira vitória**: cada chefe, por dificuldade, solta 1 peça garantida da build do jogador na 1ª vez; depois a chance normal.
- Recompensas de topo: título por raide Heroica completa, **montaria** no final de cada Heroica (as de hoje ficam na Normal),
  feito "Escada Completa" (as 3 Heroicas) com montaria própria.

### 5.3 Grupo de 10 (D6 b)
- Na Heroica do 60 o jogador leva **o próprio grupo de 5 + um 2º grupo de bots** (montado pelo bot líder: 1 tanque, 1 cura,
  3 dano), juntos num **grupo de raide** que só existe dentro da instância.
- `BOSS_CROWD_MULT` vai até 10; quadros do grupo mostram os 10 compactos; o chat `/r`.
- Bots do 2º grupo: mesmo elenco/guilda primeiro (`RosterSystem`), senão bots da faixa.

### 5.4 R1 Coração da Fenda — alas e chefes (M5)
> **Status**: RASCUNHO (2026-12-09). Fixado pelo usuário: 3 alas = 3 mapas encadeados, 6 chefes (2+2+2), as mesmas alas na Normal
> (50, grupo de 5, mapa compartilhado) e na Heroica (60, instância de 10 do M4); `hx3_echo` continua fechando no chefe final; 2 modelos
> novos só (`mob_mirror_bride`, `mob_vessaline_risen`). **Todos os números abaixo são provisórios** (`Balance.R1_*`): o usuário calibra
> no teste de jogo. Alvos para a calibração: ala ≤ 45 min; final com 10 bots vence 60–80% na Heroica (`boss_probe --party=10`).

**Alas** (`MapsCatalog.RAID_LADDER["rift_heart"].wings`, em ordem; o final da raide = último chefe da última ala, `RaidLadderSystem.final_boss`):

| Ala (`id`) | Mapa | Nome | Lixo (bandos de 3–5; Corte = `MonstersCatalog.RAID_COURTS["rift_heart"]`, sufixo `_court`) | Chefes (ordem) | Porta para a próxima |
|---|---|---|---|---|---|
| `w1` | `rift_heart_w1` (**novo**) | Os Salões da Corte | **10 bandos**: 2× `masked_reveler_court` (novo na Corte) na Galeria; 2× `veil_singer_court`, 1× `first_dancer_court`, 1× `choir_maestro_court` antes do Salão de Baile; depois do Conselho, no Corredor das Veladas, 2× `seductress_court` + 2× `flayer_court` (novos) — o 5º bando em diante leva 1 notável (Carpideira/Maestro: canal "interrompa!") | (1) Conselho dos Anfitriões · (2) Matriarca da Sede | portal `to_rift_heart_w2` na Adega, `PORTAL_GATES.bosses` = os 3 do Conselho + a Matriarca |
| `w2` | `rift_heart_w2` (**novo**) | O Desfile dos Espelhos | **10 bandos**: 3× `silk_hound_court` (novo) nos Canis; 2× `parade_alpha_court` + 2× `veil_dancer_court` (novo) na Avenida; 3× `vain_reflection_court` nas margens do Lago | (3) Alfa do Desfile · (4) Noiva dos Espelhos | portal `to_rift_heart` no fim do Lago, `bosses` = Alfa + Noiva |
| `w3` | `rift_heart` (o de hoje, mesmo visual; **ganha a Estufa**) | O Coração do Jardim | **8 bandos**: 3× `living_censer_court` + 2× `convert_court` (novos) até a Estufa; 1× `chorister_court` (novo) + 2 bandos de elite `convert_court` na antessala (o gargalo de hoje, z ≈ 16) | (5) Vessaline · (6) O Eco de Amarante | — (fim; saída = portal de volta ao `rift_garden`, como hoje) |

- **Porta de entrada**: o portal do `rift_garden` passa a levar ao `rift_heart_w1` (não mais ao `rift_heart`). **Mudança pequena de regra**:
  `RaidLadderSystem.door_near/door_near_any` hoje procuram portal com `target_map == raid`; passam a procurar `target_map == wings[0].map`.
- **Normal** (mapa compartilhado, como hoje): portas de ala = `PORTAL_GATES[<portal>].bosses` (já existe; vale por personagem,
  `e.bosses_killed`: quem já matou os chefes da ala uma vez passa direto, como o selo das Catacumbas). Bandos com `RAID_COURT_RESPAWN_S`.
  `hx3_echo`, `hx3_raid_echo` continuam no `boss_sylvare_echo`.
- **Heroica** (instância): uma ala aberta por vez (ver Pergunta P1): a porta da raide abre a 1ª ala que tem chefe vivo no progresso
  salvo; o portal de fim de ala, com os chefes dela mortos (na corrida ou no salvo), fecha a instância da ala e abre a da próxima com o
  mesmo grupo de raide. Bandos `spent` (não renascem na corrida); os de ala já limpa no salvo nascem de novo ao reabrir (só os chefes ficam mortos).
- A Corte de hoje (`CATALOG_SPAWNERS["rift_heart"]`) sai do `rift_heart` e vai para os spawners da `w1`/`w2`; o corredor z 16–44 do
  `rift_heart` vira o caminho Estufa → antessala. A Corte ganha 9 origens novas em `RAID_COURTS["rift_heart"].names` (mesma conta de
  `RAID_COURT_*`; carta por `CardsCatalog.VARIANTS`, voz por prefixo); `hx3_raid_court.also_counts` passa a listar todas, `map_hint` = "Os Salões da Corte".
- Lacaios novos (0 XP, sem saque): `parade_hound` (modelo `mob_silk_hound`), `veil_bud` (modelo `mob_thirsty_vine`, parado), `crown_reflection`
  (modelo `mob_vain_reflection`). Chefes novos são ids próprios da raide (a Vessaline de história, `vessaline`, fica no Pavilhão do `rift_garden`).

**Regras novas (precisam de aprovação; o resto é cardápio que já existe)**:
- **R-N1 Conselho** (`CouncilSystem`, core/sim/systems/council_system.gd, contrato no topo): `MonsterDef.council = "<grupo>"`. Os membros
  vivos do mesmo grupo no mesmo mapa **dividem uma vida só** (`max_hp` do conselho = soma; todo dano/cura em um vai para o total e os três
  mostram o mesmo %; as fases de cada um disparam no mesmo limiar), **aggro em grupo** (puxar um puxa os três), **reset em grupo** (um volta
  pelo leash = os três voltam com vida cheia), **morrem juntos** (XP/saque/1ª vitória contam uma vez, pelo 1º da lista `RAID_LADDER`, os três
  entram em `bosses_killed`). Heroica: **Laço do Conselho** — membro a até `R1_COUNCIL_LINK_M` de outro membro ganha `ward`
  `R1_COUNCIL_LINK_WARD` (buff `council_link`, fio dourado entre os dois). Nada mais.
- **R-N2 Transição** (chaves de fase novas no `MobSystem.update_boss`, sem sistema novo): `retreat: [x, z]` (absoluto; o chefe corre/salta
  até lá, larga o alvo e fica parado), `hold: {"ward_of": "<prefixo>", "max_s": s}` (enquanto houver lacaio vivo com o prefixo e o tempo não
  acabar: `ward` 1,0 = não toma dano, não ataca, só lança as skills da fase), `shift_to: "<forma>"` (no fim do `hold`: `ShiftSystem.apply`
  numa forma que é outro `MonsterDef` completo, guardando o % da vida/aggro/buffs; XP/saque/abate pela base, como o xamã) e `world_mark:
  [id, s]` (`WorldState.set_mark`; o chão/colisores com `mark`/`no_mark` trocam, como a válvula do Ato IV). `reset_boss` limpa a marca e reverte a forma.
- **R-N3 Prêmios da Heroica**: `RAID_LADDER[raid].heroic_mount` (tipo de `MOUNT_KINDS` com chave nova `"raid": "<raide>"`, liberado pela 1ª
  vitória Heroica do final) e `heroic_title` (título quando os 6 chefes caíram na Heroica numa mesma "vida" do progresso salvo).
- Nenhuma ilha, marca, barragem, canal ou caçada nova como regra: só skills `mob_r1_*` novas no `skills_catalog` com efeitos que existem.
  Ilhas novas pedem entrada em `BossSigView.ISLAND_LOOKS` (há check) e assinaturas pedem `Sfx.SIG_WARN`/`SIG_EFFECT`.

**Heroica = + 1 mecânica por chefe**: tudo que é "Heroica" vai em `MapsCatalog.rift_boss_mods("rift_heart")` (`heroic_skills`/`heroic_phases`,
`InstanceSystem.apply_boss_mods`, já existe e só liga fora da Normal); o `MonsterDef` do catálogo é a Normal. Escala Heroica = eco do 60 ×
`RAID60_HEROIC` (M4). Dano por gente: os 6 entram em `BOSS_CROWD_RAID` com linha até 10 (hoje vai até 5; o M4 estendeu `BOSS_CROWD_MULT`).

#### (1) Conselho dos Anfitriões — conselho (ala 1, Salão de Baile)
`boss_host_ceremony` "Mestre de Cerimônias" (`mob_ceremony_master`), `boss_host_dancer` "O Primeiro Bailarino" (`mob_first_dancer`),
`boss_host_maestro` "O Maestro da Corte" (`mob_choir_maestro`); `council: "hosts"`. Nível 50, cada um `unit_mods` hp `R1_COUNCIL_HP` (vida
**somada** = 3×), atk `R1_COUNCIL_ATK`; `berserk_after` `R1_COUNCIL_BERSERK_S`. Arena: Salão de Baile r ≈ 22, 3 pontos de partida a 120° (r ≈ 9).

| Fase (vida do conselho) | O que acontece | Ferramenta |
|---|---|---|
| 100–66% | Cerimônias: **Brinde de Honra** (canal 4 s "INTERROMPAM O BRINDE!"; completo = conselho cura `R1_COUNCIL_TOAST_HEAL` e ATK +20% 20 s). Bailarino: **Cortejo** (3 faixas em cadeia, ele investe por elas). Maestro: **Cânone** (espalhar ×2) | canal (`BossSignatures.channel_start`, molde `mob_dg60_vargo_feast`); `place_cortege` (molde `mob_vess_cortege`); marca `spread` (molde `mob_ressoa_canon`) |
| 66% | "A segunda valsa!" — Maestro chama 2 `chorister_echo` (sem `ward`) | `phases.summon` |
| 33% | "Último número." — os três `enrage` 1,2 | `enrage` |
| **Heroica** | **Laço do Conselho**: dois a ≤ `R1_COUNCIL_LINK_M` (8 m) um do outro ganham `ward` 0,5 | R-N1 |

- Normal × Heroica: Normal = só a vida dividida (pode bater no mais perto; dano em área rende). Heroica = os tanques têm de **separar** os
  três (um em cada ponto) e o dano troca de alvo; dano em área que pega dois juntos rende metade se a P3 for (b) (parte da R-N1).
- Falas: intro (Cerimônias) "Senhoras, senhores, convidados sem convite... o baile vai começar." · última (Maestro) "(a batuta cai) ...e ninguém aplaudiu."
- Bots: dano bate no que o tanque segura (`BotBrain`), canal do Cerimônias vai para quem interrompe (regra de canal de hoje). **Heroica**:
  regra nova pequena de bot (`BotDungeon.council_hold`): os 2 tanques do grupo de raide + o tanque do 2º grupo levam cada um o seu membro
  para o ponto dele (`boss_hint.council` do JSON); com 2 tanques só, o 3º membro vai para o tanque principal **no ponto mais longe dos outros dois**.

#### (2) Matriarca da Sede — corrida de dano (ala 1, Adega da Sede)
`boss_thirst_matriarch` "A Matriarca da Sede" (`mob_thirst_matriarch`). Nível 50, hp `R1_MATRIARCH_HP`, atk `R1_MATRIARCH_ATK`; **`berserk_after`
`R1_MATRIARCH_BERSERK_S` (150 s) com `berserk_mult` `R1_MATRIARCH_BERSERK_MULT`** = é a luta. Arena: Adega r ≈ 18, 4 fontes de vinho (pontos).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Beijo da Sede** (golpe no tanque que cura `R1_MATRIARCH_DRAIN` do dano) · **Taça Transbordante** (dividir com `need` 3; com < 3 dentro bate inteiro e nascem 2 `vine_sprout`) | `heal_pct_of_dmg`; marca `soak` + `need`/`fail_summon` (Ovo Pesado) |
| 35% | "Mais! MAIS!" `enrage` 1,25 | `enrage` |
| **Heroica** | **Fontes Sedentas**: a cada `R1_MATRIARCH_FONT_EVERY_S` ela corre a uma das 4 fontes e bebe (canal `R1_MATRIARCH_FONT_S` "INTERROMPAM!"; completo = cura 5% + ATK +20% até o fim) | `retreat` só com o canal (R-N2) — **ou**, sem R-N2, o canal parado onde está (`mob_dg60_vargo_feast` com números próprios) |

- Normal × Heroica: Normal = bater rápido, dividir a taça. Heroica = + guardar interrupção para as fontes (um canal completo quase sempre = fúria antes do fim).
- Falas: intro "Que sede... Vocês trouxeram as taças? Não? Então vocês SÃO as taças." · última "(o vinho escorre das fontes) ...ainda... com sede..."
- Bots: nada novo (dividir `soak` e canal já existem).

#### (3) Alfa do Desfile — lacaios (ala 2, Avenida do Desfile)
`boss_parade_alpha` "O Alfa do Desfile" (`mob_parade_alpha`). Nível 50, hp `R1_ALPHA_HP`, atk `R1_ALPHA_ATK`, `berserk_after` 240. Arena: Avenida ~50 × 20,
4 canis nas laterais (`boss_hint.kennels`, pontos absolutos).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Investida do Desfile** (faixa avisada pela avenida) · **Uivo** (todos os cães +ATK 10 s) | `place_lines`/`atk_charge` do kit; buff de monstro |
| 75% | "Matilha! Em fila!" — 2 `parade_hound` saem de 2 canis; `ward` `R1_ALPHA_WARD` (0,6) enquanto viverem, `ward_of: "parade_hound"` | `phases.summon` (`abs`, `at` = canis) + `ward`/`ward_of` |
| 45% | 3 `parade_hound` (os 4 canis em rodízio), mesmo `ward` | idem |
| 20% | "(o Alfa uiva sozinho)" `enrage` 1,3 | `enrage` |
| **Heroica** | **Matilha Inteira**: os cães correm atrás de quem está longe (`pick: "far"`) e cada cão vivo vale `R1_ALPHA_WARD_EACH` (0,2; `ward_each`) — 4 cães = 80% | `summon.pick` + `ward_each` |

- Normal × Heroica: Normal = matar os cães (o escudo cai com eles). Heroica = cães vão nos curandeiros/atiradores; 2º grupo de bots segura os cães.
- Falas: intro "(o Alfa abana a cauda de fitas; os canis rangem)" · última "(a coleira de seda solta; os cães param de latir)"
- Bots: "tirar lacaio" já existe (regra do `ward`).

#### (4) Noiva dos Espelhos — posicionamento (ala 2, Lago dos Espelhos)
`boss_mirror_bride` "A Noiva dos Espelhos" (**modelo novo `mob_mirror_bride`**). Nível 50, hp `R1_BRIDE_HP`, atk `R1_BRIDE_ATK`, `berserk_after` 240.
Arena: Lago dos Espelhos com **5 ilhas r ≈ 4** (`boss_hint.islands`: centro + 4 a ~11 m); **o chão entre as ilhas é andável** (espelho d'água raso, sem colisor de água).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–0% | **Votos Partidos** a cada `R1_BRIDE_ISLAND_EVERY` (28 s): as 5 ilhas acendem; quem está perto dela e fora de todas leva o golpe em `R1_BRIDE_ISLAND_DELAY` (3,5 s) | `islands` com `spots` (ilhas FIXAS do mapa) |
| 100–0% | **Buquê** (dividir, dourado) e **Véu** (espalhar ×2, roxo) se alternando | marca `alternate` |
| 60% | "Cada reflexo tem um noivo." — 2 `crown_reflection` nas ilhas de fora (sem `ward`) | `phases.summon` |
| 30% | `enrage` 1,25 + **Votos Partidos** a cada 20 s | `enrage` + `skills` (versão rápida, `drop` a lenta) |
| **Heroica** | **Ilhas que Racham**: em cada Votos só 3 das 5 ilhas valem (a outra metade, alternando a cada vez: `spots`/`spots_alt`); com 10 pessoas cabe ~3 por ilha | `spots_alt` (Válvula-Mor) |

- Normal × Heroica: Normal = 5 ilhas para 5 pessoas (sobra). Heroica = 3 ilhas para 10 (espremido): ler qual acendeu.
- Ilhas novas = entrada `mob_r1_bride_vows` em `BossSigView.ISLAND_LOOKS` (estilo espelho, prata fria; nunca vermelho no chão fora do aviso).
- Falas: intro "Vieram ao casamento? Fiquem para a lua de mel. Para sempre." · última "(o véu se parte em cem reflexos) ...e ninguém disse sim."
- Bots: ilhas e `soak`/`spread` já existem (fogem para a ilha mais perto que vale).

#### (5) Vessaline — transição (ala 3, Estufa da Vessaline)
`boss_vessaline` "Vessaline, a Anfitriã Desperta" (`mob_vessaline`; forma da transição `boss_vessaline_risen` "Vessaline Erguida", **modelo novo
`mob_vessaline_risen`**, `MonsterDef` completo com as fases que faltam). Nível 50, hp `R1_VESS_HP`, atk `R1_VESS_ATK`, `berserk_after` 300 (conta só fora do `hold`).
Arena: Estufa r ≈ 20, **2 estados do chão** (inteira / partida, por `world_mark` `r1_estufa_partida`), ponto `boss_hint.vess_retreat` no fundo, 4 canteiros (`boss_hint.buds`).

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–75% | kit de hoje: Leques, Salto Leque (soft), **Cortejo de Lâminas** | `mob_first_fan_strikes`, `mob_first_fan_leap`, `mob_vess_cortege` |
| 75% | 2 `dancer_escort`, `ward` 0,5 (de hoje) | `phases.summon` + `ward` |
| **50% Transição** | "O véu se ergue. Dancem SEM mim." — corre a `vess_retreat` (R-N2 `retreat`), fica intocável (`hold`) enquanto viverem 4 `veil_bud` nos canteiros ou até `R1_VESS_HOLD_MAX_S` (45 s); o vidro da estufa cai (`world_mark` → chão partido; colisores de cacos com `mark`) e chove **Vidro** (círculos avisados) | R-N2 + `phases.summon` (`abs`) + `barrage` |
| fim do `hold` | volta como **Vessaline Erguida** (`shift_to`): cada `veil_bud` vivo no fim do tempo = cura `R1_VESS_BUD_HEAL` (3%) | R-N2 `shift_to` |
| 50–15% (Erguida) | **Palco Seguro** nas ilhas da estufa partida + Fumo Doce + Cortejo | `mob_vess_stage` (`at` = ilhas do chão partido), `mob_sweet_smoke`, `mob_vess_cortege` |
| 15% | "Fiquem. Dancem até o fim!" `enrage` 1,3 | `enrage` |
| **Heroica** | **Cacos que Ficam**: o Vidro da transição e do Palco deixa poça cortante `R1_VESS_SHARD_LINGER` (6 s) | `barrage` com `linger` (molde Chuva de Bronze) |

- Normal × Heroica: Normal = matar os botões rápido. Heroica = matar os botões **sem pisar nos cacos**; o chão encolhe.
- Falas: intro "(a cauda de fitas se abre) De novo, queridos? A festa nunca acabou. Vocês é que saíram cedo." · transição "O véu se ergue.
  Dancem SEM mim." · última "(a lágrima dourada escorre) Ela... ainda está com sede. Vão. Ela espera por vocês."
- Bots: botões = "tirar lacaio" (o `ward` de hoje já os põe no lacaio); barragem e poça já fogem. **Caso novo**: chefe com `hold` não é alvo de
  dano (como lacaio de chefe com escudo); o tanque fica no meio dos canteiros.

#### (6) O Eco de Amarante — final em 4 fases (ala 3, arena de hoje, centro (0, -17,5))
`boss_sylvare_echo` **sem mudar o que existe** (pedestais nos pontos absolutos de hoje, cópias, ilhas da sala, `berserk_after` 120 × 20).
**Fase nova**, entre a de 40% e a fúria de 15%:

| Fase | O que acontece | Ferramenta |
|---|---|---|
| 100–70% | Brinde Dividido (de hoje) | marca `alternate` |
| 70% | Os Quatro Sentidos (4 pedestais, `ward` 0,6) (de hoje) | `phases.summon` `abs` |
| 40% | Cópias + Maré de Perfume (ilhas) (de hoje) | `decoys` + `islands` |
| **25% (nova) A Coroa Vazia** | "(a coroa vazia gira) Bebam por ela." — **Corredor de Espelhos** (faixas que ficam 3 s) + **Coroa** (dividir com `need` `R1_ECHO_CROWN_NEED` = 3; com menos, 2 `crown_reflection`) | `mob_dg60_echo_mirrors` (já existe) + marca `soak` `need`/`fail_summon` (`mob_r1_echo_crown`) |
| 15% | fúria (de hoje) | `enrage` |
| **Heroica** | **Gole Final** a partir de 40%: puxa todos e fecha um círculo de 6 m | `mob_dg60_echo_last_sip` (já existe) em `heroic_phases` |

- `hx3_echo` (história, 50) e `hx3_raid_echo` continuam fechando aqui. A fase nova vale também na Normal (recalibrar `BOSS_CROWD_RAID`).
- Falas: intro e última de hoje; fase nova acima.

**Saque por chefe** (`RAID_LADDER["rift_heart"].wings[].loot` = posições fixas; Normal = como hoje, lendário 50 da build no `normal_level`;
Heroica = **Ancestral +3** (`RAID60_LOOT_PLUS`); 1ª vitória garante a peça, M4):

| Chefe | Posições | Chefe | Posições |
|---|---|---|---|
| (1) Conselho | `head`, `gloves` | (4) Noiva | `gloves`, `legs` |
| (2) Matriarca | `legs`, `boots` | (5) Vessaline | `body`, `boots` |
| (3) Alfa | `body`, `head` | (6) Eco | **`weapon`**, `offhand` (build sem 2ª mão: qualquer armadura) |

- **Montaria da Heroica**: **Cervo de Vidro Negro** (`black_mirror_stag`), o modelo do Cervo de Espelhos (`mirror_stag`) recolorido: vidro negro
  com filete de ouro e uma lágrima dourada acesa na fronte (cores em `MOUNT_DYES`, nada de vermelho de aviso); `"raid": "rift_heart"` (R-N3). O Cervo
  de Espelhos continua sendo o da Normal (`hx3_raid_echo`).
- **Título** da Heroica completa (os 6 na Heroica): **"Quem Fechou o Baile"** (R-N3).
- Ala Heroica limpa = 1 marca do Cofre (`VaultSystem.add_mark`, já no M4).

**Números provisórios** (`data/balance.gd`, bloco `R1_*`; Normal no catálogo, Heroica pelo `RAID60_HEROIC`):
`R1_COUNCIL_HP` 2,4 (×3 somado) · `R1_COUNCIL_ATK` 1,4 · `R1_COUNCIL_BERSERK_S` 240 · `R1_COUNCIL_TOAST_HEAL` 0,05 · `R1_COUNCIL_LINK_M` 8,0 ·
`R1_COUNCIL_LINK_WARD` 0,5 · `R1_MATRIARCH_HP` 5,0 · `R1_MATRIARCH_ATK` 1,6 · `R1_MATRIARCH_BERSERK_S` 150 · `R1_MATRIARCH_BERSERK_MULT` 6,0 ·
`R1_MATRIARCH_DRAIN` 0,3 · `R1_MATRIARCH_FONT_EVERY_S` 25 · `R1_MATRIARCH_FONT_S` 4,0 · `R1_ALPHA_HP` 4,5 · `R1_ALPHA_ATK` 1,5 · `R1_ALPHA_WARD` 0,6 ·
`R1_ALPHA_WARD_EACH` 0,2 · `R1_BRIDE_HP` 5,0 · `R1_BRIDE_ATK` 1,5 · `R1_BRIDE_ISLAND_EVERY` 28 · `R1_BRIDE_ISLAND_DELAY` 3,5 · `R1_BRIDE_ISLAND_R` 4,0 ·
`R1_VESS_HP` 6,5 · `R1_VESS_ATK` 1,3 · `R1_VESS_HOLD_MAX_S` 45 · `R1_VESS_BUD_HEAL` 0,03 · `R1_VESS_SHARD_LINGER` 6,0 · `R1_ECHO_CROWN_NEED` 3 ·
`R1_PACKS` {w1: 10, w2: 10, w3: 8}. Conta de tempo por ala (Normal, 5 bots no 50): 10 bandos × ~50 s + 2 chefes × ~4 min + caminhada ~4 min ≈ 20 min;
Heroica (10 no 60, × `RAID60_HEROIC`) ~30–40 min (≤ 45 min).

**Critérios de aceitação (M5)**:
- AC-R1-1: `RAID_LADDER["rift_heart"]` tem 3 alas (`rift_heart_w1`, `rift_heart_w2`, `rift_heart`) e 6 chefes na ordem acima; `final_boss` = `boss_sylvare_echo` (check).
- AC-R1-2: cada ala tem 8–12 bandos de 3–5 a ≥ 14 m um do outro; a arena do Eco segue em (0, -17,5) com os 4 pedestais nos pontos de hoje (check pelo JSON).
- AC-R1-3: Normal: portal `w1→w2` recusa sem os 4 chefes da ala 1 em `bosses_killed`; `w2→w3` sem Alfa e Noiva; o portal do `rift_garden` leva à `w1`; `door_near` acha a porta (check).
- AC-R1-4: Conselho: dano em um baixa o % dos três igual; os três morrem no mesmo tick; XP/saque/1ª vitória uma vez; um volta pelo leash = os três com vida cheia; Heroica: dois a ≤ 8 m têm `council_link` e o dano neles cai 50% (check).
- AC-R1-5: Vessaline: a 50% vai ao `vess_retreat`, não toma dano com `veil_bud` vivo, a marca `r1_estufa_partida` liga; botões mortos ou 45 s = volta como `boss_vessaline_risen` com o mesmo % (+3% por botão vivo); o abate conta `boss_vessaline` (check).
- AC-R1-6: Heroica: cada chefe tem exatamente 1 mecânica a mais (`rift_boss_mods("rift_heart")`) e a Normal não a tem (check).
- AC-R1-7: saque: cada chefe só solta as 2 posições da tabela; arma só no Eco; Heroica = Ancestral +3; 1ª vitória Heroica do Eco libera `black_mirror_stag`; os 6 na Heroica = título (check).
- AC-R1-8: `hx3_echo` e `hx3_raid_echo` fecham com o Eco na Normal; `hx3_raid_court` conta todas as origens da Corte (check).
- AC-R1-9: `dungeon_probe`/`boss_probe`: cada ala ≤ 45 min na Heroica com 10 bots; final com 10 bots vence 60–80% na Heroica (40 lutas); ≤ 10 ms/tick por ala com 10 bots (`sim_probe --tiers`).
- AC-R1-10: fotos: Salão de Baile com o laço, Adega, Avenida com os cães, Lago com as 3 ilhas que valem, Estufa inteira e partida, Eco na fase da Coroa (`production/qa/evidence/raid60/r1/`).

**Casos de borda**:
- **Membro do Conselho reseta** (leash de um só): os três resetam juntos (vida cheia, fases zeradas, `council_link` sai). Um morto antes do reset não existe: morrem juntos.
- **Conselho na Normal com 5**: 1 tanque segura os três no mesmo ponto (sem laço na Normal); a vida somada é a mesma de um chefe comum de 5 (`R1_COUNCIL_HP` × 3 ≈ 7,2 contra 4–6,5 dos outros; calibrar).
- **Wipe no meio da transição**: `reset_boss` → a Vessaline reverte a forma (`ShiftSystem.revert`), os `veil_bud` somem (`adds_epoch`), a marca do chão desliga, volta ao ponto de casa com vida cheia.
- **Wipe com a Vessaline no `retreat`**: igual (o `hold` não segura o reset: sem alvo vivo = reset).
- **Sair entre alas (Heroica)**: os chefes mortos ficam no progresso salvo; reabrir a porta abre a 1ª ala com chefe vivo; os bandos das alas limpas renascem só se o jogador voltar a elas (não precisa).
- **Sair no meio de uma luta (Heroica)**: a instância fecha; o chefe vivo continua vivo no salvo (nada muda do M4).
- **Normal com chefes da ala anterior vivos por renascimento**: a porta só olha `bosses_killed` do personagem (uma vez por personagem), como as Catacumbas.
- **Normal com 5 na Noiva**: 5 ilhas, 5 pessoas; com 4 (bot morto), sobra ilha; `need` 3 da Taça/Coroa com 2 vivos = falha (bate inteiro + lacaios), sem travar.
- **Noiva puxada para longe das ilhas** (leash 40 m): o golpe das ilhas só pega quem está a `BOSS_INVERT_RANGE` dela (de hoje); o tanque a segura no centro.
- **`hx3_echo` com save antigo** (já tinha passado o portal da raide): `grandfather_gates` não abre portões de chefe; o jogador de história faz as alas 1–2 (ver P2).
- **Corte na `w1` x Conselho com o mesmo modelo** (Primeiro Bailarino, Maestro): placa com nome e aro de chefe diferenciam; o Galgo Alfa da Corte vai para a `w2`.

**Para o construtor de mapas** (Blender, `build_dungeons`/acabamento de `act3_dress`; pontos da mecânica em `data["boss_hint"]`; compatível com o rascunho já passado):

| Mapa | Salão | Forma / raio | Pontos (`boss_hint`) | Notas |
|---|---|---|---|---|
| `rift_heart_w1` | Galeria de Entrada | corredor ~40 m | chegada `SPAWN_chegada_rift_garden` | 2 bandos |
| | **Salão de Baile** | circular r ≈ 22 | `council`: 3 pontos a 120°, r ≈ 9 do centro; entrada por 1 lado | piso de mármore em tons do chão (nada de anel saturado); 4 bandos antes |
| | Corredor das Veladas | ~60 m, 1 curva | — | 4 bandos ≥ 14 m |
| | **Adega da Sede** | circular r ≈ 18 | `fonts`: 4 fontes de vinho a r ≈ 12 (diagonais) | fontes = lote `det_vcol_vinho` (já existe); portal `TRIG_portal_rift_heart_w2` no fundo |
| `rift_heart_w2` | Canis | 2 salas pequenas ~16 m | — | 3 bandos de galgos |
| | **Avenida do Desfile** | ~50 × 20 | `kennels`: 4 canis nas laterais (2 de cada lado, ~12 m entre eles) | 4 bandos antes; chefe no meio da avenida |
| | **Lago dos Espelhos** | ~44 × 44 | `islands`: 5 ilhas r ≈ 4 (centro + 4 a ~11 m) | **chão entre ilhas andável** (espelho raso, sem `agua` com colisor); 3 bandos nas margens; portal `TRIG_portal_rift_heart` |
| `rift_heart` | **Estufa da Vessaline** (nova, antes da arena) | circular r ≈ 20 | `vess_retreat` (fundo, ~14 m do centro); `buds`: 4 canteiros a r ≈ 10; ilhas do Palco Seguro (4, r ≈ 3, no chão partido) | **2 estados**: vidro inteiro (`no_mark: r1_estufa_partida`) e partido (`mark: r1_estufa_partida`, cacos com colisor baixo só por fora das ilhas); 3+2 bandos até aqui |
| | Antessala (gargalo z ≈ 16) e **arena do Eco** | a de hoje | **não mudar**: centro (0, -17,5), pedestais (±8,49, -25,99/-9,01), ilhas da sala | 1 + 2 bandos de elite na antessala |

**Decisões do usuário (2026-12-09)**: R-N1 Conselho, R-N2 Transição e R-N3 recompensas da Heroica **aprovadas**.
- **P1** (a) uma ala por instância: a porta de fim de ala fecha esta e abre a próxima com o mesmo grupo; o progresso por chefe passa adiante.
- **P2** (a) a história no 50 (`hx3_echo`) passa pelas 3 alas e os 6 chefes; **sem atalho** de história.
- **P3** (b) dano em área que pega dois membros do Conselho rende metade na Heroica.
- **P4** Matriarca Heroica: canal parado onde está (sem regra nova).
- **P5** Cervo de Vidro Negro = recolor do `mirror_stag`. A fase nova do Eco (25%, "A Coroa Vazia") vale também na Normal.

### 5.5 R2 e R3 — alas e chefes (M6)
R2/R3 (M6): ver `m6-r2-r3-proposta.md` (decidido 2026-12-10).

## 6. Saque (D8 a, D10 a)

Sem raridade nova. A escada usa a raridade (lendária 4 → Ancestral 5) e o `+N` das cópias (`GameData.plus_item`, até `PLUS_MAX` 9).

| Fonte | Peça | `+N` ao cair |
|---|---|---|
| Masmorra Normal | lendário 60 da build | +0/+1 |
| Masmorra Heroica | lendário 60 · Ancestral 5% no final | +3 |
| Mítica L (Fenda) | regra de hoje (Marcas; Ancestral 5% de L10) | +3, +4 de L10, +5 de L15 |
| Raide Normal (nível do ato) | como hoje | — |
| Raide Heroica R1 / R2 / R3 | **Ancestral** da build (tabela por chefe: cada chefe solta 2 posições fixas, como no WoW) | +3 / +4 / +5 |

- **Tabela por chefe**: cada chefe tem as suas posições (ex.: chefe 1 = cabeça/luvas) e a arma só no final; o **Diário de
  Encontros** (§8) mostra a tabela.
- **Cofre da Concórdia** (D10 a): cada masmorra Heroica/Mítica ou ala de raide vencida = 1 marca; a cada 8 → escolhe 1 de 3
  peças (posições que o jogador ainda não tem no melhor `+N`).
  **Feito (M2, 2026-12-08)** — `VaultSystem` (core/sim/systems/vault_system.gd), janela `VaultUi` (botão "Cofre da Concórdia" no
  Mestre das Fendas), check `_check_vault` (`--only=vault`), fotos `production/qa/evidence/dg60/m2/vault/` (`-- --vault_shot=<pasta>`):
  - Marca: `RiftSystem.win` → `VaultSystem.rift_won`: Heroica da masmorra grande = +`DG60_LOOT_PLUS.heroic` (+3); Mítica de qualquer
    Fenda = `VAULT_MYTHIC_PLUS` (+3, +4 de L10, +5 de L15) e, de L `RIFT_ANCESTRAL_DROP_FROM` (10), peça **Ancestral**. Normal e bots: nada.
    As alas de raide (M4/M5) chamam `VaultSystem.add_mark(sim, e, plus, origem, ancestral)`.
  - O Cofre guarda o maior `+N` entre as marcas (empate: a Ancestral vence) e a origem dele.
  - Com `VAULT_EVERY` (8) abre e sorteia na hora (rng da sim) `VAULT_CHOICES` (3) peças, guardadas no save (reabrir = as mesmas).
    Posições = slots das peças do lendário 60 da build (5 de armadura + arma/2ª arma/mão secundária) ou do conjunto Ancestral.
    Entram primeiro os slots que o jogador **não tem** no `+N` (bolsa, vestido, depósito: peça da build, raridade ≥ a do Cofre,
    `+N` ≥); faltando, completa com qualquer slot. Cada peça = `GameData.plus_item(peça, N)`.
  - "Escolher" = a peça vai para a bolsa e as marcas zeram. Marca ganha com o Cofre aberto fica guardada para o próximo (não se perde).
  - Save: campo opcional `vault` = `{marks, best_plus, source, ancestral, choices, carry}`; save antigo = Cofre vazio; escolha que não
    resolve mais (`GameData.resolve_item`) sai, e sem nenhuma o Cofre aberto sorteia de novo.
- Marcas continuam aprimorando Ancestral até +9 (nada muda no §6 do GDD do 60).

## 7. Bots em masmorra grande (o maior risco)

Masmorra 4× maior com bots puxando tudo = morte. Regra nova, molde `BotSwarm`/`BotTribute`: **`BotDungeon`**
(core/sim/ai/bot_dungeon.gd, números `Balance.BOT_DG_*`):
- **Rota**: a masmorra exporta a ordem dos salões (`MapDef.dungeon_route`, do grafo do `build_graph`). O líder (jogador ou bot
  líder) anda; o grupo segue em fila nos corredores.
- **Puxar um bando por vez**: o tanque para a `BOT_DG_PULL_DIST` do próximo bando, espera vida ≥ 80% e MP do curador ≥ 50%,
  puxa e **recua** até o grupo. Dano só ataca o que o tanque segura (como contra chefe). Nenhum bot entra no aggro de outro bando.
- **Patrulha**: espera ela passar se a rota cruza o caminho dela em < `BOT_DG_PATROL_WAIT` s.
- **Notável**: quem tem interrupção guarda para o canal do notável (mesma regra do canal de chefe).
- **Evento**: escolta = guardar o NPC; defesa = ficar no ponto; quebra-cabeça = só o jogador (como os objetos da Fenda).
- Jogador puxa dois bandos: os bots lutam (não ficam parados); a regra é só para quando o bot decide.
- Medir: `tools/tests/dungeon_probe.tscn -- --dg=<id> --diff=normal|heroic|mythic --level=L --trials=N` (tempo por trecho,
  mortes, bandos puxados juntos, travados). **FLAG** = 2 bandos ao mesmo tempo por decisão de bot, ou bot preso > 10 s.

## 8. Interface
- **Pedra das Fendas → Mesa das Masmorras**: as 5 masmorras, a dificuldade (Normal / Heroica / Mítica L), recorde, afixos do L.
- **Porta da raide**: dificuldade, chefes mortos (progresso salvo), "Recomeçar raide".
- **Diário de Encontros** (estilo Encounter Journal, janela nova): por masmorra/raide, os chefes, o que cada fase faz (texto
  gerado dos dados das fases/skills, como a `SkillSheet`) e a tabela de saque.
- Rastreador: "Masmorra: 2/5 chefes · 11/24 bandos" (bandos contam como missão "limpeza" opcional; 100% dá +1 Marca na Mítica).
- Minimapa: salões já vistos, atalhos (fechado/aberto), chefes vivos.

## 9. Arquitetura (o que é novo — precisa de aprovação)
- **`InstanceSystem`** (core/sim/systems/instance_system.gd): o abrir/fechar/escalar da `RiftSystem` vira genérico (instância de
  masmorra em qualquer dificuldade e de raide Heroica); a `RiftSystem` fica só com o que é da Mítica (nível, missões, Marcas, afixos).
  A Normal de hoje das raides continua mapa compartilhado (como agora); a Heroica é instância.
  **Feito (M3, refactor sem mudar comportamento)**: `InstanceSystem` tem abrir/fechar (`open`/`close`/`leave`), spawners cheios uma vez (`fill`),
  escala por dificuldade (`prepare`, `diff_hp_mult`/`diff_atk_mult`, `apply_boss_mods`), portas (`gate_closed`/`seal_open`), chefes (`boss_down`,
  `dungeon_drop` +N), admissão (`admits`/`expel_outsiders`), ponto de entrada e `dungeon60` (`mark_cleared`/`to_save`); estado segue em
  `sim.rift_run`. A `RiftSystem` ficou com nível L/fórmula da Fenda, `echo_def`, missões de dentro, Marcas, `win`, selo com missões, `rift_best`,
  ganchos de afixos/Cofre, e repassa o resto (API de sempre). Falta: a volta `InstanceSystem.prepare -> RiftSystem.echo_def/hp_mult_for`
  (perfil da Fenda) vira perfil por instância quando a raide Heroica (M4/M5) entrar. Check `_check_instance_system`.
- **Grupo de raide** (D6 b; decisão do usuário 2026-12-09): sistema próprio `RaidGroupSystem` (não um campo no `PartySystem`),
  que liga 2 grupos de 5 só dentro da instância (`SimEntity.raid_key` entra no `group_key()`: `kill_sharers`, `is_friend`,
  `crowd_of`), `BOSS_CROWD_MULT` até 10. O 2º grupo (1 tanque, 1 curandeiro, 3 DPS) é montado pela lógica do bot líder: elenco/guilda
  primeiro, depois bots da faixa, então a raide sempre enche. Ao fechar, os dois grupos de 5 voltam como estavam.
  Escada/porta/progresso salvo em `RaidLadderSystem`; contrato da UI em `production/session-state/m4-contract.md`.
- **Mapa 360 × 360**: `build_dungeons.MAP_SIZE` por masmorra; grade de colisão maior (custo × 3,2 em memória); orçamento
  ≤ 10 ms/tick com a masmorra cheia e 10 bots (raide). Monstros dormindo longe do grupo (como hoje).
- **Atalhos**: colisor com condição (`MapGeometry.stage_on`, como o selo da Fenda) que abre com o chefe X morto na instância.
- **Save** (campos opcionais): `dungeon60` = `{<id>: {"normal": bool, "heroic": bool}}`; `raid` =
  `{<raid>: {<dif>: [chefes mortos]}, "first": [<chefe>|<dif>]}`; `vault` = `{"marks", "best_plus", "source", "ancestral", "choices", "carry"}` (M2, §6). A instância em andamento não é salva
  (exceto o progresso de raide, que é a lista de chefes).
- `core/` sem Node/Input; UI só lê (`Sim.instance_*`, `Sim.raid_*`, `Events.instance_changed`).

## 10. Constantes (só em `data/balance.gd`)
`DG60_NORMAL`, `DG60_HEROIC`, `DG60_SPAWN_*`, `MYTHIC_AFFIX_*` (+ `MYTHIC_AFFIX_LEVELS` = [4, 7, 10]), `RAID_HEROIC_LEVEL` (60),
`RAID_HEROIC_SIZE` (10), `RAID_HEROIC_MODS`, `LOOT_PLUS_BY_SOURCE`, `FIRST_KILL_*`, `VAULT_EVERY` (8), `VAULT_CHOICES` (3),
`BOT_DG_PULL_DIST`, `BOT_DG_REST_HP`, `BOT_DG_REST_MP`, `BOT_DG_PATROL_WAIT`, `BOSS_CROWD_MULT` (estendido a 10).

## 11. Pacotes de trabalho (ordem)
Estado em 2026-12-08: **M0–M3 feitos** (não commitados); próximo = M4. Continuação: `production/endgame-60-handoff-2026-12-08.md`.

| WP | O quê | Quem | Sai quando |
|---|---|---|---|
| **M0 Spike** | 1 mapa 360×360 de blocagem + `BotDungeon` mínimo (puxar 1 bando) + `dungeon_probe` | sim + Blender | tick ≤ 10 ms, bots fazem 24 bandos sem puxar 2 — **confirma que o tamanho cabe** |
| **M1 Fatia vertical** | `rift_votive` (Arena Eterna) completa: 5 chefes, evento, atalhos, Normal/Heroica/Mítica, saque, Diário | todos | 25–35 min Normal com 5 bots (`dungeon_probe`; §11.2), screenshots |
| M2 | `InstanceSystem` + Mesa das Masmorras + afixos da Mítica + Cofre | sim/UI | checks + fotos |
| M3 | as outras 4 masmorras (Blender ×4 em paralelo, Fable) + chefes | Blender/conteúdo | idem M1 por masmorra |
| M4 | grupo de raide de 10 + progresso salvo + porta da raide | sim/UI | check + `boss_probe --party=10` |
| M5 | R1 em 3 alas (6 chefes, 2 modelos novos) | todos | ala ≤ 45 min, final com 10 bots vence 60–80% na Heroica |
| M6 | R2 (7 chefes), R3 (8 chefes) | todos | idem |
| M7 | Calibração, música/som, fotos de carregamento, QA, DESIGN.md | balance/QA | §12 |

### 11.2 Duração da Normal (2026-12-08, sonda no mapa real)
`dungeon_probe --dg=rift_votive --diff=normal` (5 bots, lendário 60): com ×3/×4 e ATK ×1 = **9,7 min** (o mapa real vira eco do 60 e perde o
×1,5 de vida/×1,2 de ATK dos votivos que o laboratório tinha: por isso 22 min lá). Vida ×12/×16 = 20 min; ×15/×20 + ATK ×1,25 = 24 min
(bando ~27 s, chefe ~2 min); só vida até 35–45 min pedia ×24–27 (chefe ~4 min). Decisão do usuário: **×15/×20, ATK ×1,25, 26 bandos,
alvo 25–35 min**; a Mítica da masmorra grande sai da Heroica (a escada não pode descer).

### 11.1 Resultado do M0 (2026-12-08)
Mapa de laboratório `dg60_spike` (`tools/blender/zones/build_dg60.py`, fora do catálogo): 360 m, 19 salões, 22 bandos (95 monstros) +
5 chefes, 2 atalhos, caminho 850 m com as duas alas (625 m por uma). `dungeon_probe` com 5 bots no 60 (lendário do 60):
**1,21 ms/tick** (p95 1,93; alvo ≤ 10), `BotDungeon` ligado = **0 bandos puxados juntos** (1,3 por corrida sem ele), 0 grupos
mortos; mas a corrida durou **~10 min** (bando ~7 s, chefe 22–45 s). Decisão do usuário: a Normal sobe a vida (bandos ×3, chefes ×4,
§4), estimativa 30–40 min. Bots presos (FLAG_STUCK 0–3 por corrida) → passos pelo grafo de corredores (em andamento no M0).

## 12. Critérios de aceitação
- AC1: cada masmorra do 60 tem 5 chefes, 22–26 bandos, 2 atalhos, 1 evento; caminho entrada→final 600–700 m (check pelo JSON).
- AC2: Normal com 5 bots no lendário 60 sem Maestria: **25–35 min** (era 35–45; mudado pelo usuário em 2026-12-08: só vida levava a lutas-esponja), ≤ 2 mortes de grupo inteiro (`dungeon_probe`, 10 corridas).
- AC3: Heroica abre só com a Normal vencida; Mítica L1 só com a Heroica; HP/ATK batem com §4 (check).
- AC4: afixos aparecem nos níveis 1/4/7/10 com os efeitos do §4 e aviso na gramática de cor (check + fotos).
- AC5: bots: 0 FLAG de "dois bandos por decisão de bot" e 0 presos > 10 s em 10 corridas por masmorra.
- AC6: raide: alas abrem pelos chefes; progresso salvo ida e volta; "Recomeçar raide" zera; 1ª vitória garante a peça.
- AC7: grupo de 10 só existe na instância; fora dela voltam dois grupos de 5; `BOSS_CROWD_MULT[10]` usado (check).
- AC8: ≤ 10 ms/tick com a masmorra cheia (~90 monstros) + 5 bots e com a ala de raide + 10 bots (`sim_probe --tiers`).
- AC9: saque segue a tabela do §6 (`+N` por fonte, posições por chefe); Cofre dá 1 de 3 a cada 8.
- AC10: saves antigos: `rift_best` mantido; campos novos opcionais.

## 13. Casos de borda
- Grupo inteiro morre no evento de escolta: o evento recomeça do início; bandos mortos continuam mortos.
- Jogador sai da masmorra no meio: a instância some (como a Fenda); na raide, só o progresso de chefes fica.
- Jogador puxa o chefe 4 ou o final sem os chefes 2 e 3: impossível, o selo está fechado.
- Grupo de raide com membro do 1º grupo morto fora da luta: renasce na entrada da ala.
- Jogador abaixo do 60 com grupo de 60: a Mesa recusa ("só no 60").
- Afixo Inspirador + chefe: não vale em chefe (só bandos).
- Bot preso num corredor: `_stalled` de hoje + teleporte para o líder depois de `BOT_DG_STUCK_S` (só na instância).

## 14. Riscos
- **Tamanho × bots** (o pior): masmorra grande só funciona se os bots puxarem direito. Por isso o M0 vem antes de tudo.
- **Desempenho**: ~90 monstros + 10 bots + mapa 3,2× maior. Mitigação: dormindo longe, mapa só com o grupo, M0 mede.
- **Conteúdo**: 25 chefes de masmorra + 21 de raide. Mitigação: reaproveitar modelos (D9), fatia vertical primeiro, uma
  masmorra por agente em paralelo.
- **Repetição**: os mesmos chefes do leveling. Mitigação: uma mecânica nova por chefe + heroica + afixos.
- **Grupo de 10** mexe em grupo, UI e chefes ao mesmo tempo (D6 b): o M4 isola isso num pacote só, antes das raides.
