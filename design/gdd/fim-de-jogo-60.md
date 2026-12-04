# Fim de Jogo do 60 — Fendas, Sets Ancestrais e Maestria

> **Status**: Aprovado pelo usuário em 2026-12-04 (D1-D6, D9, D10 decididas; D7 nome da moeda e D8 lugar da Pedra são propostas que valem até o usuário trocar). Ordem: E1 Maestria primeiro.
> Decisões do usuário (2026-12-04): 5 instâncias, uma por ato · níveis infinitos estilo Fenda Maior (Diablo 3) · moeda própria
> trocada por sets do 60 mais fortes que o lendário, um por build (5 peças + arma), cor verde · Maestria estilo Paragon (D3),
> XP vira pontos, 4 abas, teto de 50 fora dos atributos.
> Depende de: Ato V completo ([ato5-tributo-55-60.md](ato5-tributo-55-60.md)), conjuntos do 60 ([ato5-conjuntos-60.md](ato5-conjuntos-60.md)).

## 0. Decisões (para o usuário)

| # | Pergunta | Proposta | Status |
|---|---|---|---|
| D1 | Quantas instâncias, que temas | 5, uma por ato (§2) | **decidido** |
| D2 | Modo | Níveis infinitos (Fenda nível 1, 2, 3...) (§3) | **decidido** |
| D3 | Sets | 1 por build, 5 peças + arma, raridade nova (§6) | **decidido** |
| D4 | Maestria | XP → pontos, 4 abas, teto 50 fora de Atributos (§7) | **decidido** |
| D5 | Fenda com relógio? | **Não.** Vencer abre +1 nível; as 3 missões de dentro feitas dão +1 a mais | **decidido** |
| D6 | Cor da raridade nova | **Jade com brilho** `(0.25, 1.0, 0.6)` + nome "Ancestral". O verde claro de hoje é do "incomum" (raridade 1) e fica | **decidido** |
| D7 | Nome da moeda | **Marca da Fenda** | aberto |
| D8 | Onde se entra | **Pedra das Fendas** na praça da Concórdia (NPC novo, papel `rift`) | aberto |
| D10 | Aprimorar o set | +1 a +9 só com Marcas (§6) | **decidido** |
| D9 | Bots no 60 ganham Maestria? | **Sim**, pelo tempo de jogo do jogador (mesmo ritmo), pontos distribuídos pela build | **decidido** |

## 1. Fantasia
O fim do Tributo abriu rachaduras na memória do mundo: cada ato ficou gravado numa **Fenda**, e o que foi derrotado volta mais forte
a cada vez que alguém desce. O jogador desce com o grupo de bots, cumpre as missões que os ecos deixaram lá dentro, derruba o
Guardião da Fenda e sobe um nível. A recompensa é a **Marca da Fenda**, trocada pelos **Sets Ancestrais**, e cada XP depois do 60
vira um ponto de **Maestria**: o personagem nunca para de crescer.

## 2. As 5 Fendas (instâncias)
Mapa novo por Fenda (layout do `build_dungeons`, salões e ligações), monstros e chefes que já existem, em versão "eco" (escala da Fenda).

| Fenda | Tema | Salões | Chefes (eco) | Missões de dentro (sorteio de 3) |
|---|---|---|---|---|
| `rift_velthar` | Cripta de Vel'Thar (Ato I) | 6 | Conde das Catacumbas → Lich da Cidadela | soltar 3 prisioneiros, apagar 4 velas negras, matar o Necromante errante, juntar 10 ossos rúnicos |
| `rift_kharzun` | Forja de Kharzun (Ato II) | 6 | Ghar → Durgash | quebrar 3 tambores de guerra, matar 2 xamãs metamorfos, salvar o anão ferreiro, apagar 4 fornalhas |
| `rift_lumeria` | Baile de Lumeria (Ato III) | 6 | Condessa Refletida → Eco de Sylvare | quebrar 5 espelhos, achar 3 convidados mascarados, apagar o incenso, derrubar o Maestro |
| `rift_hive` | Colmeia do Enxame (Ato IV) | 6 | Rainha-Ninhada → Mãe-Ninho | queimar 4 nós da colmeia, matar 2 sinapses, salvar 3 casulados, limpar a biomassa de 3 salões |
| `rift_votive` | Arena Votiva (Ato V) | 6 | Lanista → Campeão Eterno | quebrar 3 altares, vencer 2 duelos, apagar 4 braseiros, matar o Arauto menor |

Regras:
- **Privada**: a Fenda é um mapa só do grupo do jogador (`MapDef.instance = true`): bots de fora não entram nem caçam; ao entrar, o
  mapa é **refeito do zero** (spawners cheios, chefes vivos, missões sorteadas); ao sair, some (fora do save).
- **Acesso**: nível 60 e a missão final do Ato V feita (`MapsCatalog.ACT5_END_QUEST`). A Pedra das Fendas mostra as 5 e o maior
  nível aberto de cada.
- **Missões de dentro** (estilo WoW): o eco de um NPC na entrada dá as 3 missões do sorteio (tipos que já existem: KILL, COLLECT,
  REACH, mais "interagir com objeto" = colheita com forma própria). Não vão para o diário; ficam no rastreador enquanto durar a Fenda.
  Cada missão feita dá +`RIFT_QUEST_COINS` Marcas; as 3 feitas dão +1 nível a mais no avanço.
- **Guardião**: o 2º chefe só abre (selo `door`, como nas masmorras ramificadas) depois do 1º chefe e de 2 das 3 missões.
- Morrer dentro: renasce na entrada da Fenda (não na cidade).

## 3. Níveis da Fenda (fórmulas)
`L` = nível escolhido (1 = o que se abre primeiro; não há teto). Por Fenda, guarda o maior aberto (`rift_best[<fenda>]`).

- Vida dos monstros: `HP(L) = HP_base(60) × RIFT_HP_BASE × RIFT_HP_GROWTH^(L−1)` com `RIFT_HP_BASE = 1,3`, `RIFT_HP_GROWTH = 1,17`.
- Dano dos monstros: `ATK(L) = ATK_base(60) × RIFT_ATK_BASE × RIFT_ATK_GROWTH^(L−1)` com `RIFT_ATK_BASE = 1,1`, `RIFT_ATK_GROWTH = 1,08`.
  (Nível 10: HP ×5,3, ATK ×2,2; nível 20: HP ×25, ATK ×4,8. O teto prático vem do equipamento + Maestria, como no D3.)
- Moeda por Fenda vencida: `marcas(L) = RIFT_COINS_BASE + RIFT_COINS_PER_LEVEL × L` (`8 + 2L`) + `RIFT_QUEST_COINS` (3) por missão.
  Ex.: nível 10 com as 3 missões = 8 + 20 + 9 = 37 Marcas.
- Avanço (D5, sem relógio): vencer abre L+1; as 3 missões feitas abrem L+2.
- XP: abate na Fenda vale × `RIFT_XP_MULT(L) = 1 + 0,1 × L` (só conta para a Maestria; o 60 não sobe mais).
- Saque comum: o do monstro 60 de sempre; o Guardião sempre solta 1 peça do Ato V da build (lendário 60) no nível 1-4, e a partir
  do nível `RIFT_ANCESTRAL_DROP_FROM` (10) tem `RIFT_ANCESTRAL_DROP_PCT` (5%) de soltar uma peça Ancestral.

Calibração: com `boss_probe`/`rift_probe` (grupo de 5 bots no 60, lendário do 60 sem Maestria) o nível 1 tem de sair em 8–12 min e
o nível 10 em 12–15 min com Maestria 100 e 2 peças Ancestrais. Números ficam só em `Balance.RIFT_*`.

## 4. Moeda — Marca da Fenda
- Item `rift_mark` (material, pilha 9999, não vende). Guardada no inventário/depósito como as outras.
- Gasta no **Mestre das Fendas** (NPC na Concórdia ao lado da Pedra, papel `rift_vendor`): Sets Ancestrais (§6) e, como alívio,
  `rift_key` (abre direto um nível até `rift_best − 5` em outra Fenda: espalha o progresso entre as 5).

## 5. Bots nas Fendas
- Só o grupo do jogador entra. Os bots do grupo seguem o líder como numa masmorra e já sabem as mecânicas dos chefes de origem.
- Objetos de missão: bots ajudam a matar, não interagem (o jogador faz as "interagir").
- Rival/guilda chamados pelo Convidar entram normalmente (são do grupo).

## 6. Sets Ancestrais (raridade nova, verde jade)
- Raridade `RARITY_ANCESTRAL = 5`, cor D6, acima da lendária (4). `ItemDef.is_legendary()` continua valendo para 4 e 5.
- **24 sets**, um por build: as 5 peças de armadura + a arma (a 2ª arma das builds de duas armas, como no `alt_pieces`).
- Força: atributos/ATK/DEF × `ANCESTRAL_MULT = 1,4` (o lendário é × 1,2: ~+17%), nível 60.
- Bônus do set (2/4/5 peças), por build, em `Balance.ANCESTRAL_NUMBERS[<build>]`:
  - 2 peças: +% da stat principal da build (`stat` do `_b`), ex. +10% ATK.
  - 4 peças: a skill-assinatura da build ganha um efeito (ex.: Guardião, Muralha dá escudo ao grupo; Fogo, Bola de Fogo explode 2×).
  - 5 peças: dano/cura da build × 1,25 + um gancho próprio (regra em `FusionEffects`, id `ancestral_<build>`, como o Ápice).
- Preço: peça de armadura `ANCESTRAL_PRICE_ARMOR` (60 Marcas), arma 120 (≈ 5–7 Fendas de nível 10 por peça).
- **Aprimorar (D10, pedido do usuário 2026-12-04)**: peça Ancestral sobe de +1 a +9 **só com Marcas da Fenda**, no Mestre das Fendas
  (o ferreiro recusa: `enhance_cost` devolve erro para raridade 5). Usa a mesma cópia `<id>+N` e os mesmos bônus por + do
  aprimoramento de hoje (`Balance.PLUS_*`, `GameData.plus_item`), nunca quebra. Custo do +N: `ANCESTRAL_PLUS_MARKS[N-1]` =
  `[10, 15, 20, 30, 40, 55, 70, 90, 120]` (+1..+9 = 450 Marcas, ~12 Fendas de nível 10 por peça).
- Visual: **a malha do set do 60 da build** recolorida (`GearCatalog.ANCESTRAL_VISUALS`: cor jade + brilho `tint_glow` verde),
  sem Blender. Ícones: `set_icons.tscn` na cor nova.

## 7. Maestria do 60 (Paragon)
- No 60 o XP continua: vai para `paragon_xp`. Cada **nível de Maestria** custa `PARAGON_XP(n) = xp_for_level(59) × PARAGON_XP_MULT
  × (1 + PARAGON_XP_GROWTH × n)` com `PARAGON_XP_MULT = 0,5`, `PARAGON_XP_GROWTH = 0,02` e dá 1 ponto. Sem teto de nível.
- Janela nova (tecla na `KeyBindings`, padrão `N`), 4 abas, o jogador põe cada ponto onde quiser; botão "Resetar" (grátis).

| Aba | Stat (por ponto) | Teto |
|---|---|---|
| Atributos | FOR / AGI / INT / VIT / WILL +`PARAGON_ATTR` (5 na escala nova) | sem teto |
| Ataque | ATK% +0,5 · MATK% +0,5 · crítico +0,1 · dano crítico +1 · vel. de ataque +0,2% · **dano em área +0,5%** | 50 pts cada |
| Defesa | DEF% +0,5 · vida% +0,5 · redução de dano +0,1% · resistência a controle +1% · bloqueio +0,1 | 50 pts cada |
| Utilidade | velocidade de movimento +0,2% · regeneração de MP +1% · custo de MP −0,2% · ouro +1% · recarga −0,1% | 50 pts cada |

- Stats só de `Stats.STAT_KEYS`; "dano em área" é stat nova (`aoe_pct`: dano de skill com raio > 0), lida em `Stats.compute`.
- Bots no 60 (D9): ganham Maestria no mesmo ritmo do jogador (`ParagonSystem.bot_catchup`) e gastam por uma ordem da build
  (`Balance.PARAGON_BOT_ORDER[<papel>]`: tanque Defesa, curador Utilidade/WILL, dano Ataque/atributo).

## 8. Save (campos novos, opcionais)
`paragon` = `{"xp", "level", "alloc": {<stat>: pontos}}`; `rift` = `{"best": {<fenda>: L}}`. A Fenda em andamento não é salva:
sair do jogo dentro dela volta para a Concórdia.

## 9. Constantes (só em `data/balance.gd`)
`RIFT_HP_BASE/GROWTH`, `RIFT_ATK_BASE/GROWTH`, `RIFT_COINS_BASE/PER_LEVEL`, `RIFT_QUEST_COINS`, `ANCESTRAL_PLUS_MARKS`,
`RIFT_XP_MULT_PER_LEVEL`, `RIFT_ANCESTRAL_DROP_*`, `ANCESTRAL_MULT`, `ANCESTRAL_PRICE_*`, `ANCESTRAL_NUMBERS`,
`PARAGON_XP_MULT/GROWTH`, `PARAGON_ATTR`, `PARAGON_STEP[<stat>]`, `PARAGON_CAP`, `PARAGON_SHIFT_STEP` (Shift + clique = 10), `PARAGON_BOT_ORDER`.

## 10. Arquitetura (o que é novo)
- `RiftSystem` (core/sim/systems/rift_system.gd): abrir Fenda (carrega o mapa da Fenda com id próprio, refaz spawners com a escala
  de `L`), missões de dentro, abertura do Guardião, fim (moeda, avanço), saída. Escala dos monstros por `SimEntity` (mult na
  criação), sem mexer nos `MonsterDef`.
- `ParagonSystem`: XP do 60, níveis, alocação, reset, bots. Stats entram no `Stats.compute` como os da teia.
- Mapa privado: `MapDef.instance` + `TierSystem.active_maps` (roda só com o grupo dentro) + `BotBrain` ignora o mapa.
- UI: janela da Pedra (5 Fendas, nível, recorde), missões no rastreador, loja do Mestre, janela de Maestria.
- Blender: 5 mapas (`build_dungeons`, com `places.DUNGEONS`); nenhum modelo novo.

## 11. Pacotes de trabalho
| WP | O quê | Quem |
|---|---|---|
| E1 | `ParagonSystem` + stats + janela + save + bots | sim/UI |
| E2 | `RiftSystem` (mapa privado, escala, relógio, moeda, avanço) com 1 Fenda de teste | sim |
| E3 | 5 mapas das Fendas (Blender, Fable) | Blender |
| E4 | Missões de dentro + Guardião + spawners das 5 | conteúdo |
| E5 | Raridade Ancestral + 24 sets + loja + visuais recoloridos + ícones | conteúdo/arte |
| E6 | Calibração (`rift_probe`), som/música, foto de carregamento, QA | balance/QA |

## 12. Critérios de aceitação
- AC1: sem nível 60 ou sem a missão final, a Pedra recusa com o motivo; com, mostra as 5 Fendas.
- AC2: entrar cria um mapa só do grupo; bots de fora nunca entram; sair o apaga.
- AC3: HP/ATK dos monstros batem com as fórmulas do §3 para L = 1, 10, 25 (check).
- AC4: vencer abre L+1; com as 3 missões, L+2; moeda = 8 + 2L + 3 por missão.
- AC4b: peça Ancestral sobe +1..+9 só com Marcas no Mestre das Fendas; o ferreiro recusa; nunca quebra.
- AC5: 24 sets Ancestrais, raridade 5, × 1,4, bônus 2/4/5 com regra própria; preço e compra na loja.
- AC6: no 60 o XP vira Maestria; pontos respeitam o teto 50 fora de Atributos; reset devolve tudo; save ida e volta.
- AC7: `rift_probe` nível 1 em 8–12 min com grupo de 5 bots no lendário 60.
- AC8: ≤ 10 ms/tick com uma Fenda nível 25 cheia.

## 13. Casos de borda
- Grupo inteiro morto na Fenda: todos renascem na entrada; os monstros feridos não se curam.
- Jogador sai da Fenda (portal, G, fechar o jogo): a Fenda acaba sem moeda; o mapa é apagado; bots do grupo saem junto.
- Bot do grupo longe na hora de entrar: o `party_catchup` o traz para a entrada da Fenda.
- Nível escolhido acima do `rift_best`: a Pedra recusa ("abra o nível N antes").
- Maestria com stat no teto: o botão + fica apagado; reset devolve todos os pontos.
- Peça Ancestral num save antigo sem a raridade 5: não acontece (itens novos); a loja recusa sem Marcas suficientes.

## 14. Riscos
- Escala infinita × números do jogo (crítico, roubo de vida, escudo em % da vida): limitar os % que já têm teto (`CRIT_DMG_CAP` etc.).
- Bots morrendo em níveis altos: o jogador escolhe o nível; a calibração mira o nível 10 como "farm confortável".
- Mapa privado é o primeiro mapa criado e apagado em jogo: cuidado com views/cache (`ModelCache`, `main._show_map`).
