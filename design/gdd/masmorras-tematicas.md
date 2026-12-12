# Masmorras Temáticas — uma grande por ato (1–60)

> **Status**: RASCUNHO (2026-12-11). Nada implementado.
> **Pedido do usuário (2026-12-11)**: "add some new big dungeons like wow with themes".
> **Decidido pelo usuário em 2026-12-11**:
> - faixa: uma por ato, de 1 a 60;
> - quantidade: 5;
> - temas: templo submerso / navio fantasma, mina anã / forja, biblioteca arcana em ruínas, cripta de gelo / mosteiro nas montanhas;
> - forma: **ramificada** (alas opcionais e chefe secreto, estilo Dire Maul);
> - depois do rascunho: T1 (a), T4 (a) 6 chefes com 10 modelos novos, **T3 (b) Normal + Heroica do 60**; T2, T5 e T6 seguem a proposta.
>
> O que ainda é proposta está em §0. Reaproveita o que o 60 já tem (ver [fim-de-jogo-60-masmorras-raides.md](fim-de-jogo-60-masmorras-raides.md)):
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
| IV | **Santuário Afogado** (`dg_drowned_temple`) | 52–53 | lagoa ácida de `field_marsh` / `field_spore` | templo submerso: colunas sob a água, sacerdotes afogados que o Enxame tomou, a deusa-peixe de coral |
| V | **Profundas de Durgrim** (`dg_dwarf_deep`) | 57–58 | poço de elevador nas `field_forge` | mina anã abandonada / forja: trilhos, elevadores, golens, autômatos, forja-coração de lava controlada |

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
- **Mapa**: 300 × 300, caminho entrada → final de ~450 m, as alas com ~120 m cada.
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
    - Mosteiro: **Wyrm-Filhote de Geada** (montaria nova, P5);
    - Viúva: **Barco-Espectro** (tingimento).
- **Heroica do 60** (T3 b): a mesma instância, mas todo monstro vira o eco do 60, como nas masmorras do 60 (`RiftSystem.echo_def`, `InstanceSystem` dificuldade `heroic`).
  - **Saque**: lendário do 60 `+3` e chance de Ancestral no final, como a Heroica das masmorras do 60 (§6 do GDD do 60). Conta no Cofre da Concórdia.
  - **Mecânicas**: as mesmas; a Heroica muda os números (`heroic_hp`) e acrescenta 1 mecânica no final e no secreto (`heroic_set`, `rift_boss_mods`).
  - **Abre** com a Normal vencida e o nível 60. O título do secreto na Heroica é outro (ex.: "... Heroico").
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

- **Nível dos monstros**: `nível = faixa.x + floor(progresso × (faixa.y − faixa.x))`, com progresso 0 na entrada e 1 no salão final.
- **Vida do chefe**: `F2(papel, nível) × BOSS_HP_MULT[tipo]`:
  - tipo = ala 1,0 · salão 1,3 · final 1,8 · secreto 2,0;
  - com `Balance.BOSS_CROWD_MULT` como hoje.
- **XP da masmorra completa** ≈ 1,5 nível da faixa (`THEME_DG_XP_LEVELS`), dividida entre bandos (60%), chefes (30%) e missões (10%).
- **Chance do lendário** do final na 1ª vitória: 1,0. Nas vitórias seguintes: `THEME_DG_LEGEND_REPEAT` (0,08).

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

| Constante | Valor | Faixa segura | Efeito |
|---|---|---|---|
| `THEME_DG_SEAL_WINGS` | 2 | 1–3 | alas para abrir o Selo |
| `THEME_DG_BOSS_HP` | ala 1,0 / salão 1,3 / final 1,8 / secreto 2,0 | ±0,3 | duração das lutas |
| `THEME_DG_XP_LEVELS` | 1,5 | 1,0–2,5 | quanto a masmorra sobe o grupo |
| `THEME_DG_LEGEND_REPEAT` | 0,08 | 0–0,2 | lendário depois da 1ª vitória |
| `THEME_DG_PACKS` | 16–20 | 12–24 | duração |
| `THEME_DG_NOTABLE_FROM` | 5 | 3–8 | onde começam os notáveis |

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
