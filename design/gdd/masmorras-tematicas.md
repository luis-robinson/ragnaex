# Masmorras Temáticas — uma grande por ato (1–60)

> **Status**: IMPLEMENTADO (2026-12-11 a 2026-12-14; P0-P5, `wip d10ecf8` no ramo `wt/tdg-int`). Calibração dos chefes em andamento:
> os números vivem só em `data/balance.gd` (`Balance.THEME_DG_*`) e este GDD cita as constantes, não os valores.
> Código: `ThemeDungeonSystem` (core/sim/systems/theme_dungeon_system.gd, contrato no topo), `ThemeDungeonsCatalog`
> (data/catalog/theme_dungeons_catalog.gd), `MapsCatalog.THEME_DUNGEONS`/`_theme_dg`, mapas de `tools/blender/zones/build_theme_dg.py`.
> **Pedido do usuário (2026-12-11)**: "add some new big dungeons like wow with themes".
> **Decidido pelo usuário em 2026-12-11**:
> - faixa: uma por ato, de 1 a 60;
> - quantidade: 5;
> - temas: templo submerso / navio fantasma, mina anã / forja, biblioteca arcana em ruínas, cripta de gelo / mosteiro nas montanhas;
> - forma: **ramificada** (alas opcionais e chefe secreto, estilo Dire Maul);
> - depois do rascunho: T1 (a), T4 (a) 6 chefes com 10 modelos novos, **T3 (b) Normal + Heroica do 60**; T2, T5 e T6 seguem a proposta.
>
> As decisões T1-T6 da §0 foram todas aplicadas como estão na tabela. Reaproveita o que o 60 já tem (ver [fim-de-jogo-60-masmorras-raides.md](fim-de-jogo-60-masmorras-raides.md)):
> - `InstanceSystem`, `DungeonEventSystem`, `BotDungeon`, `EncounterJournal`;
> - o `build_dg60.py`, os `PORTAL_GATES` e o `door` entre mapas.

## 0. Decisões (para o usuário)

| # | Pergunta | Opções | Proposta |
|---|---|---|---|
| T1 | Os 4 temas em 5 atos | (a) **o tema "templo submerso / navio fantasma" vira dois**: Navio Fantasma no Ato II (porto) e Templo Submerso no Ato IV (brejo) · (b) um 5º tema novo | **(a)** |
| T2 | Instância ou mapa compartilhado | (a) **instância do grupo do jogador** (como as Fendas; bots de fora não entram) · (b) mapa compartilhado como os `dg_*` de hoje | **(a)**: chefe com mecânica não convive com bots de fora entrando |
| T3 | Dificuldades | (a) **só Normal** (é masmorra de subir de nível) · (b) Normal + Heroica do 60 | **decidido (b)** pelo usuário em 2026-12-11 |
| T4 | Chefes e modelos | (a) **2 modelos novos por masmorra** (o final e o secreto); os outros 4 chefes reaproveitam corpos com peças/cores novas · (b) tudo novo | **(a)**: 10 modelos novos no Blender |
| T5 | Tamanho | (a) **6 chefes** (3 alas × 1 + 1 do salão + final + secreto), 16–20 bandos, 30–40 min · (b) 4 chefes, ~20 min | **(a)** |
| T6 | Prêmio | (a) **peça azul/roxa por chefe**, 1 lendário do nível garantido no final na 1ª vitória, título no secreto, 1 montaria em 1 delas · (b) só o saque comum | **(a)** |

## 1. Visão geral

Cada ato ganha uma masmorra grande e ramificada, no vão de nível que hoje não tem masmorra:

| Ato | Masmorra (id) | Níveis | Entrada | Tema |
|---|---|---|---|---|
| I | **Mosteiro do Pico Gelado** (`dg_frost_abbey`) | 22–25 | garganta nas montanhas da borda de `field_ruins` | cripta de gelo / mosteiro: monges congelados, sinos, catacumbas de gelo, um wyrm de geada |
| II | **A Viúva de Breu** (`dg_ghost_ship`) | 37–40 | cais quebrado de `city_port` (barco espectral ancorado) | navio fantasma: convés, porões alagados, capitão-espectro, tripulação de afogados |
| III | **Biblioteca Velada de Lumeria** (`dg_veiled_library`) | 46–48 | porta lacrada sob `city_lumeria` | biblioteca arcana em ruínas: estantes que flutuam, livros vivos, portais de leitura, o arquimago bibliotecário |
| IV | **Santuário Afogado** (`dg_drowned_temple`) | 52–53 | lagoa ácida de `field_spore` (ver nota) | templo submerso: colunas sob a água, sacerdotes afogados que o Enxame tomou, a deusa-peixe de coral |
| V | **Profundas de Durgrim** (`dg_dwarf_deep`) | 57–58 | poço de elevador nas `field_forge` | mina anã abandonada / forja: trilhos, elevadores, golens, autômatos, forja-coração de lava controlada |

**Entradas no jogo**: o mapa de entrada é o `entrance` de `MapsCatalog.THEME_DUNGEONS`, e `MapsCatalog._theme_portals` reescreve
o portal de saída de dentro da masmorra para ele. Divergência conhecida: o `data/zones/dg_drowned_temple.json` (do `build_theme_dg.py`)
ainda leva `entrance.map` e o portal de saída para `field_marsh`, mas o catálogo diz `field_spore`, e no jogo vale o catálogo. Nenhuma
das cinco tem ponto fixo de portal (`portal` [x, z]) no catálogo: o portal `tdg_<curto>` usa o ponto provisório (`_tdg_portal_pos`).

Os nomes são originais e não copiam nada de masmorras de outros jogos. O estilo "Dire Maul" é a **forma**: alas, ordem livre, chefe secreto.

## 2. Fantasia do jogador

Descer com o grupo de bots num lugar que tem **história e escolha**:
- Qual ala primeiro?
- Vale abrir o atalho?
- Achar a sala secreta?

A masmorra fica na memória pelo tema, pela forma e pelo chefe do fim. Não é um salão com um chefe.

## 3. Regras

### 3.1 Molde ramificado (todas as cinco)

```
Entrada (hub com o eco/NPC, 2 bandos)
 ├── Ala Oeste: 4–5 bandos → Chefe A ─┐
 ├── Ala Leste: 4–5 bandos → Chefe B ─┼─ 2 de 3 alas abrem o Selo do Salão
 └── Ala Norte: 3–4 bandos → Chefe C ─┘
Selo do Salão → Salão: 3 bandos de elite → Chefe do Salão (conselho ou lacaios) → Antessala → **Chefe Final** (3 fases)
Sala secreta: a porta abre só se as 3 alas estiverem limpas E um objeto do tema for usado (sino, timão, livro, ídolo, alavanca) → **Chefe Secreto**
```

- **Ordem livre**: as 3 alas em qualquer ordem. O Selo abre com **2 de 3** chefes de ala mortos, porque a 3ª ala é opcional para o caminho principal. A regra usa `PORTAL_GATES.bosses` com contagem mínima (regra nova: `bosses_min`).
- **Atalhos**: cada chefe de ala abre uma porta de volta ao hub (`DungeonEventSystem`, já existe nas masmorras do 60).
- **Evento**: um por masmorra, numa das alas (§3.3).
- **Secreto**: o objeto fica escondido e não aparece no minimapa. O diário U mostra "???" até ser achado. Exige as 3 alas, então o grupo é premiado por fazer tudo.
- **Mapa**: os 5 mapas do Blender (`build_theme_dg.py`, `MAP_SIZE`/`RIM_R`) têm 300 × 300 m. Medido nos JSONs: caminho com as 3 alas
  ~723 m, caminho principal (2 alas) ~565 m, hub → final direto ~186 m, cada ala ~130 m. Sem JSON, a sim usa o mapa PROVISÓRIO plano
  de `Balance.THEME_DG_SIZE` (260 × 260, `MapsCatalog.TDG_LAYOUT`).
- **Bandos nos mapas de verdade**: 17 por masmorra (`build_theme_dg._packs`): Oeste 4, Leste 4, Norte 3, galeria → salão → antessala → final 5,
  corredor da sala secreta 1; o hub não tem bando. 3 deles são patrulhas (um em cada corredor oeste/leste e um entre salão e antessala).
  O mapa provisório usa outra tabela, `ThemeDungeonsCatalog.PACKS` (19: hub 2, alas 5/5/3, salão 3, antessala 1).
- **Duração alvo** (5 bots do nível): Normal com tudo ~35 min; só o caminho principal ~22 min.

### 3.2 Chefes (6 por masmorra; mecânicas com as ferramentas de chefe que já existem)

Cada chefe tem **2 mecânicas** (ala), **3** (salão) ou **3 fases** (final, secreto), com aviso pela gramática de cor (`FxManager.DANGER*`). Ferramentas:
- `MonsterDef.phases`;
- `barrage`, `pull`, `islands`, `ward`, `council`, `hold`/`shift_to`;
- `boss_summon`, `mob_pick`, `lay_eggs`.

| Masmorra | Ala Oeste | Ala Leste | Ala Norte | Salão | Final | Secreto |
|---|---|---|---|---|---|---|
| Mosteiro do Pico Gelado | Irmão Sineiro (sinos: ondas em anel) | A Noviça de Gelo (ilhas de gelo que derretem) | Abade Ossogelo (conselho de 3 monges) | Guardião do Claustro (lacaios congelados que quebram) | **Vasthra, o Wyrm de Geada** (fases: chão, voo com sopro em faixa, gelo fino) | **O Primeiro Abade** (sino tocado 3×; tempo congelado) |
| A Viúva de Breu | Contramestre Corda-Podre (puxa com gancho) | A Cozinheira Afogada (caldeirão: poças) | Canhoneiro Sem-Olho (barragem de balas) | Os Três Imediatos (conselho) | **Capitão Morwen Breu** (fases: convés, porão inundando, mastro em chamas) | **A Viúva** (timão girado; maré que sobe) |
| Biblioteca Velada | Tomo Faminto (engole quem fica perto) | A Leitora Cega (silêncio: punição a quem lança skill) | Estantes Vivas (conselho de 3 estantes) | O Revisor (marca páginas: dividir dano) | **Arquimago Selen Vaux** (fases: portais, biblioteca girando, a página final) | **O Índice** (livro certo tirado da estante; cópias do grupo) |
| Santuário Afogado | Sacerdotisa de Escama (correntes de água empurram) | O Coral que Come (cresce e prende) | Tríade da Maré (conselho) | Arauto do Enxame na água (ovos na corrente) | **Nhaal, a Deusa de Coral** (fases: maré alta, bolhas, o templo desaba) | **O Peixe Que Sonha** (ídolo devolvido ao altar) |
| Profundas de Durgrim | Capataz Autômato (trilhos: carrinhos atravessam) | Golem de Escória (ilhas de lava controlada) | Os Engenheiros (conselho anão) | O Elevador (evento-chefe: ondas enquanto desce) | **Durgrim, o Coração-Forja** (fases: martelo, forja aberta, colapso da mina) | **O Rei Sob a Pedra** (alavanca dupla com o grupo dividido) |

**Modelos novos (T4 a)**, 10 no total: os 5 finais e os 5 secretos (Blender, `tools/blender/theme_bosses.py`). Os chefes de ala e de salão reaproveitam corpos que já existem, como humanoides do kit, `mob_kit`, golens, elementais e votivos, com peças e cores do tema.

### 3.3 Eventos (um por masmorra, `DungeonEventSystem`)

| Masmorra | Evento |
|---|---|
| Mosteiro | **Procissão dos Sinos**: escoltar o noviço vivo até o sino; ondas de monges congelados |
| Viúva de Breu | **Bomba no Porão**: tapar 3 buracos enquanto a água sobe (objetos com F, ondas de afogados) |
| Biblioteca | **Leitura em Voz Alta**: o NPC lê, o grupo segura 3 ondas de livros vivos sem deixar o silêncio cair |
| Santuário | **Comportas**: abrir 2 comportas (F) e segurar a corrente que traz o Enxame |
| Durgrim | **O Elevador**: o chefe do salão é o próprio evento (defender o elevador por 3 paradas) |

### 3.4 Monstros

Cada masmorra tem **4 famílias de bando** do tema, em 2 graus (comum e notável). O notável tem de ser interrompido ou cura os outros, a partir do 5º bando.
- Os monstros usam modelos que já existem (recolorir e reequipar) sempre que der.
- Faltando silhueta, vai 1 modelo novo de bando por masmorra (opcional, P5).
- Cada monstro novo com XP ganha uma carta (`_check_cards`).

### 3.5 Prêmio (T6 a)

- **Chefes de ala e de salão**: saque do nível (azul/roxo), pelo `LootSystem` de sempre.
- **Final**: na 1ª vitória, uma peça lendária do nível, garantida, da build do jogador.
- **Secreto**:
  - título;
  - 1 cosmético (recolorir uma montaria) em duas delas:
    - Mosteiro: **Wyrm-Filhote de Geada** (`Balance.MOUNT_KINDS.frost_wyrmling`): destravada pela missão `tdg_frost_q3`
      ("Três Badaladas", mate o secreto). Não é modelo novo: é um recolor do lagarto das ruínas (`MountLook` aponta para
      `mob_mount_ruins_lizard`, cores em `Balance.MOUNT_DYES.frost_wyrmling`);
    - Viúva: **Barco-Espectro** (tingimento `dye:<THEME_DG_DYE_KIND>:<THEME_DG_DYE_INDEX>`, na 1ª vitória do secreto em qualquer dificuldade).
- **Heroica do 60** (T3 b): a mesma instância. Todo monstro vira o eco do 60 (`InstanceSystem.echo_def`: F2 do papel no 60), multiplicado
  pelos números DESTA masmorra, não pelos `DG60_*` da masmorra grande (`ThemeDungeonSystem.heroic_mults`, chamado no `prepare`):
  - vida = eco × `unit_mods.hp` do próprio monstro (`THEME_DG_PARTY_HP`, conselho `THEME_DG_COUNCIL_HP` ou `THEME_DG_PACK_MODS`)
    × `THEME_DG_HEROIC.boss_hp` (chefe) ou `.pack_hp` (bando e lacaio) × `THEME_DG_BOSS_HP[vaga]` (só chefe);
  - ataque = eco × `unit_mods.atk` (`THEME_DG_ATK`, `THEME_DG_COUNCIL_ATK` ou bando) × `THEME_DG_HEROIC.atk`;
  - sem fúria por tempo (o eco usa `RIFT_BERSERK_TIME_MULT` = 0).
  - **Saque**: no final, 1ª vitória = lendário do 60 com `+THEME_DG_HEROIC_PLUS` (depois `THEME_DG_LEGEND_REPEAT`), chance de Ancestral
    (`RIFT_ANCESTRAL_DROP_PCT`) e marca do Cofre da Concórdia (`VaultSystem.add_mark`).
  - **Mecânicas**: as mesmas, mais 1 skill no final e no secreto (`ThemeDungeonsCatalog.BOSS_MODS`, chave `heroic_skills`, aplicada por
    `InstanceSystem.apply_boss_mods`). Ala e salão só mudam os números.
  - **Abre** com a Normal vencida e `THEME_DG_HEROIC_LEVEL`. O título do secreto na Heroica é outro (`ThemeDungeonsCatalog.TITLES[id].heroic`).
- **Missões**: 3 por masmorra. Uma pega na cidade do ato; duas dentro, no eco/NPC da entrada (mate o final, ache o secreto, recupere um objeto). Todas com código `Q<ato>-NN`.

### 3.6 Bots

- **Grupo do jogador**: `BotDungeon` (já faz o 60) cuida de bandos, chefes de ala e conselho.
- **Regras novas**:
  - escolher a ala na ordem do líder;
  - evitar a área do evento;
  - não procurar o objeto secreto, que fica com o jogador.
- **Bots de fora**: não entram (instância, T2 a).
- **Bot líder** (`BotLeaderSystem`): passa a anunciar a ala.

### 3.7 Interface

- **Diário U** (`EncounterJournal`): uma página por masmorra, com o mapa das alas, os 6 chefes (o secreto como "???" até ser achado) e o saque.
- **Rastreador**: "Alas: 2/3 · Selo aberto · Secreto: ?".
- **Carregamento**: arte de cada masmorra (`loading_art.py`).
- **Música**: um tema por masmorra (`Music.MAP_THEME`).

## 4. Fórmulas

Os valores atuais estão só em `data/balance.gd` (calibração em andamento); aqui ficam as contas.

- **Nível dos monstros (Normal)**: `nível = faixa.x + floor(progresso × (faixa.y − faixa.x))`. Progresso 0 na entrada; cada vaga tem
  o seu em `THEME_DG_PROGRESS`, e um bando interpola entre as duas âncoras mais perto (`ThemeDungeonSystem.level_at`). O chefe nasce no
  nível do ponto da vaga dele. O monstro vem do catálogo num nível próprio e é levado ao nível do gradiente por
  `stat × (1 + THEME_DG_LEVEL_STEP[stat])^(nível novo − nível do catálogo)` (hp, atk/matk, def/mdef; `level_def`).
- **Vida do chefe (Normal)**: `F2(chefe, nível) × THEME_DG_PARTY_HP[masmorra] × (THEME_DG_COUNCIL_HP se for conselho) × THEME_DG_BOSS_HP[vaga]`.
  - O catálogo põe `THEME_DG_PARTY_HP` (e o conselho) no `unit_mods.hp` (`MonstersCatalog._tdg_boss`); a instância multiplica por
    `THEME_DG_BOSS_HP[vaga]` no `prepare`;
  - ataque: `F2 × THEME_DG_ATK[masmorra] × (THEME_DG_COUNCIL_ATK se for conselho)`;
  - `Balance.BOSS_CROWD_MULT` vale como em todo chefe; fúria por tempo em `THEME_DG_BERSERK[vaga]` (só Normal).
- **Bandos**: `F2(comum|elite, nível) × THEME_DG_PACK_MODS[common|notable]`; lacaios `F2(bruto) × THEME_DG_ADD_HP`.
- **Heroica**: §3.5 (`ThemeDungeonSystem.heroic_mults`).
- **XP**: chefe principal da vaga = `Balance.mob_xp(nível) × THEME_DG_BOSS_XP[vaga]` (os outros do conselho dão 0); bando = `mob_xp(nível) ×`
  o peso do comum/notável fixado no `MonstersCatalog._theme_dg_monsters`; o gradiente reescala pela razão `mob_xp(novo)/mob_xp(catálogo)`.
  Não há meta de "níveis por masmorra" no código (a antiga `THEME_DG_XP_LEVELS` saiu do `balance.gd` em 2026-12-14 sem nunca ter sido lida).
- **Chance do lendário** do final: 1,0 na 1ª vitória de cada dificuldade; nas seguintes, `THEME_DG_LEGEND_REPEAT`.

## 5. Casos de borda

- **Grupo sai no meio**: a instância fica salva até o jogador sair do mapa, como as Fendas. Voltar abre uma instância nova; o progresso não é guardado no save.
- **Jogador abaixo da faixa entra**: entra (não há trava de nível, só a dificuldade). A janela do portal avisa "Recomendado: nível X–Y".
- **Selo com 2 alas e o grupo volta à 3ª depois**: pode. O secreto exige as 3, e o objeto só acende quando as 3 estiverem limpas.
- **Bots morrem todos**: renascem na entrada da instância (`ProgressionSystem.respawn_character`), como nas Fendas.
- **Save antigo**: nada muda, porque as masmorras são instâncias. Os campos novos de 1ª vitória vão no `dungeon60`, que já guarda vitórias (chave por id).

## 6. Dependências

- **Mapas**: `MapsCatalog`, `MapGeometry`, `InstanceSystem`, `DungeonEventSystem`, `MobSystem` (chefes), `BossSignatures`/`BossSigView` (avisos).
- **Grupo e saque**: `BotDungeon`, `BotLeaderSystem`, `LootSystem`, `QuestSystem`, `EncounterJournal`, `CardSystem`.
- **Apresentação e arte**: `Music`, `loading_art.py`, `build_dg60.py` (mapas), Blender (`theme_bosses.py`, montaria).
- **Ida e volta**: os 5 mapas de entrada ganham o portal. O GDD do 60 (§D11) passa a apontar para este.

## 7. Números de ajuste (só em `data/balance.gd`)

Valores: ver `data/balance.gd` (bloco "Masmorras Temáticas"); a calibração ainda mexe nos de vida/ataque.

| Constante | Faixa segura | Efeito |
|---|---|---|
| `THEME_DG_SEAL_WINGS` | 1–3 | alas para abrir o Selo (o Blender espelha em `SEAL_NEED`) |
| `THEME_DG_BOSS_HP` (por vaga) | ±0,3 | duração das lutas (Normal e Heroica) |
| `THEME_DG_PARTY_HP` / `THEME_DG_ATK` (por masmorra) | calibrar na `boss_probe --party=5` | vida/ataque dos chefes para 5 bots do nível |
| `THEME_DG_COUNCIL_HP` / `THEME_DG_COUNCIL_ATK` | 0,3–0,6 | cada membro do conselho |
| `THEME_DG_PACK_MODS`, `THEME_DG_ADD_HP` | ±0,3 | bandos e lacaios |
| `THEME_DG_BOSS_XP`, `THEME_DG_BERSERK` (por vaga) | — | XP do chefe; fúria por tempo (Normal) |
| `THEME_DG_PROGRESS`, `THEME_DG_LEVEL_STEP` | — | gradiente de nível |
| `THEME_DG_HEROIC` (boss_hp, pack_hp, atk) | calibrar no 60 | Heroica sobre o eco |
| `THEME_DG_HEROIC_LEVEL`, `THEME_DG_HEROIC_PLUS` | — | abrir a Heroica; `+N` do lendário |
| `THEME_DG_LEGEND_REPEAT` | 0–0,2 | lendário depois da 1ª vitória |
| `THEME_DG_PACKS` | 12–24 | só referência: nenhum código lê (os mapas têm 17, o provisório 19) |
| `THEME_DG_NOTABLE_FROM` | 3–8 | só referência na sim; o Blender usa o espelho `NOTABLE_FROM` do `build_theme_dg.py` |

## 8. Critérios de aceitação

1. As 5 masmorras abrem pelos portais das entradas, cada uma como instância do grupo do jogador.
2. Cada uma tem 3 alas, Selo (2 de 3), salão, final e secreto. A sonda `dungeon_probe` vence o caminho principal com 5 bots do nível em ≥ 80% das corridas, em 18–28 min, e o caminho completo em 28–42 min.
3. O secreto só aparece com as 3 alas limpas e o objeto usado. O diário mostra "???" antes.
4. Cada chefe tem as mecânicas da §3.2 com aviso no chão. Dano de chão avisado não é esquivável (regra de 2026-11-13).
5. Os 10 modelos novos (finais e secretos) existem e passam a conta de chão. A carga de cada mapa ≤ 10 ms/tick na `sim_probe`.
6. O 1º final dá o lendário da build e o secreto dá o título. Missões, cartas, música e arte de carregamento existem e há check para cada um.
7. Bots de fora nunca entram. Os bots do grupo seguem a ala escolhida, não morrem presos (`stuck_probe` 0 no mapa) e não usam o objeto secreto.
8. A suíte completa passa e o smoke não tem `SCRIPT ERROR`.

## 9. Pacotes de trabalho (ordem)

- **P0 — molde e sim**:
  - `bosses_min` nos portões;
  - instância de subir de nível;
  - rastreador;
  - diário com "???";
  - objeto secreto (gather com chave `secret`);
  - um mapa provisório plano para testar.
- **P1 — mapas**: 5 mapas no Blender (`build_theme_dg.py`, a receita do `build_dg60`: salões, ligações, portas, bandos, chefes por DADOS) e o acabamento de cada tema.
- **P2 — chefes**: as mecânicas dos 30 chefes, em data + `MonstersCatalog`/`SkillsCatalog`, calibradas com `boss_probe`.
- **P3 — modelos**: os 10 modelos novos e as peças dos chefes reaproveitados.
- **P4 — conteúdo**: monstros dos bandos, cartas, missões, saque, música, arte de carregamento e entradas nos mapas.
- **P5 — polimento**:
  - montaria Wyrm-Filhote;
  - modelos de bando opcionais;
  - fotos;
  - sondas (`dungeon_probe`, `stuck_probe`);
  - suíte completa.

## 11. Contrato entre os pacotes (ids e formatos; todos seguem isto)

- **Masmorras**: `dg_frost_abbey`, `dg_ghost_ship`, `dg_veiled_library`, `dg_drowned_temple` e `dg_dwarf_deep`.
  - Prefixo curto: `frost`, `ship`, `library`, `temple`, `deep`.
- **Chefes** (`MonsterDef.id`): `tdg_<curto>_<vaga>`.
  - Vagas: `west`, `east`, `north`, `hall`, `final`, `secret`. Ex.: `tdg_frost_final`.
  - O conselho usa ids extras `tdg_<curto>_north_a/_b/_c`, ou `hall_a..c`.
- **Modelos novos**: `mob_tdg_<curto>_final` e `mob_tdg_<curto>_secret` (10).
  - Os outros chefes usam modelos que já existem (campo `model` do MonsterDef).
- **Monstros de bando**: `tdg_<curto>_<família>[_n]`, onde `_n` é o notável.
- **Mapa**: `data/zones/<id>.json` + `assets/models/map_<id>.glb`, saídos de `tools/blender/zones/build_theme_dg.py`. O JSON leva:
  - `dungeon` = o mesmo formato do `build_dg60` (halls, route, gates, packs, bosses);
  - `theme_dg` = `{wings: {west, east, north: {hall, boss}}, seal: {at, gate}, hall: {...}, final: {...}, secret: {room, object: [x,z], door}, event: {kind, at, ...}, shortcuts: [{from_boss, gate}]}`;
  - `boss_hint` por chefe (pontos da mecânica).
- **Sem JSON**: a sim usa um mapa PROVISÓRIO plano gerado pelo catálogo, com os mesmos salões em grade.
- **Entradas**: portal `tdg_<curto>` no mapa de entrada da §1 (pontos dados pelo agente de mapas, ou provisórios).
- **Números**: só em `Balance.THEME_DG_*`.

## 10. Riscos

- **Tamanho**: 30 chefes é o maior pacote de conteúdo até agora. Mitigação: as alas e o salão reaproveitam corpos, e as mecânicas usam ferramentas que já existem.
- **Bots em mapa ramificado**: escolha de ala e atalhos. Mitigação: o `BotDungeon` já navega pelas masmorras de 5 chefes do 60, e a ordem da ala vem do líder.
- **Desempenho**: 5 mapas novos de 300 m. Mitigação: instância (só existe com o grupo dentro) e mapas congelados (`TierSystem`).
