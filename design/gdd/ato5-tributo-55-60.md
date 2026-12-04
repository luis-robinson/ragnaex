# Ato V — O Tributo (55–60) — PLANO (ato final)

> **Status**: **Aprovado pelo usuário em 2026-11-30** (§0–§15, seção a seção); **revisado 2026-12-02** (revisão
> `reviews/ato5-tributo-55-60-review-2026-12-02.md`, B1–B4 + R1–R9, decisões do usuário de 2026-12-02). **Construído** (WP0–WP12, 2026-12-02..04); WP13 (integração e QA) fechado em
> 2026-12-04 (AC5-15 calibrada no limite): `production/qa/act5-wp13-report.md`.
> A construção só começa **depois do WP13 do Ato IV** (decisão do usuário 2026-11-30).
> **Author**: game-designer (Claude) · **Data**: 2026-11-30 · **Base**: master `76c6ea4`
> **Decisões do usuário (2026-11-30, vinculantes)**:
> - **Ato V, níveis 55–60, o último ato do jogo**, do tamanho do Ato IV: hub + 2 campos + 2 masmorras + chefe principal 60 +
>   Chefe de Mundo + raide final; `MAX_LEVEL` 60; tela "Fim do Jogo".
> - Regra nova de sim = **Tributo de Sangue**: cada morte num mapa enche o medidor de Tributo daquele mapa; em limiares o deus
>   manda campeões e levas de demônios; altares destrutíveis drenam o medidor. "A guerra se alimenta de guerra."
> - Tema = **deus da guerra de sangue e bronze**, sem nome: guerreiros caídos de todos os povos dos atos anteriores + demônios
>   com chifres e cães; cinza, bronze, forjas, arenas. É só inspiração temática: **nomes, lore, símbolos e desenhos nossos**
>   (lista proibida AC5-18, §0).
> **GDDs pai/irmãos**: [`ato4-enxame-50-55.md`](ato4-enxame-50-55.md) (formato, F1/F2 até 55, `CreepSystem` como molde do
> `TributeSystem`), [`ato3-excesso-45-50.md`](ato3-excesso-45-50.md), [`ato2-horda.md`](ato2-horda.md),
> [`act2-boss-signatures.md`](act2-boss-signatures.md) (R-A..R-G), [`act2-siege-life.md`](act2-siege-life.md),
> [`momentos-do-mundo.md`](momentos-do-mundo.md) (Chefe de Mundo, MVP).
> **Dependência de construção**: a entrada usa `hx4_epilogue` (Ato IV, já no catálogo desde o WP10) e o portal sai do
> `city_semeadura`.
> **Seções padrão (8 do GDD) neste formato de ato**: Visão geral = cabeçalho + §1 · Fantasia = §1 · Regras = §2–§5, §7, §8 ·
> Fórmulas = §6 + F-T1..F-T3 (§7) · Casos de borda = §2.4, §7.5, §8.5 · Dependências = §1.1, §7.6 · Ajustes = §7.7, §9 ·
> Critérios = §13.

---

## 0. Decisões (para o usuário)

**Aprovadas pelo usuário em 2026-11-30** (todas na opção recomendada; ascensão 60 e montaria da raide foram para a §15).

| # | Decisão | Opções | Recomendado | Por quê (uma linha) |
|---|---|---|---|---|
| D1 | Nomes de trabalho | (a) o deus = **o Senhor do Tributo** (sem nome, nunca fala; o assento = **o Trono Rubro**) · a facção = **os Votivos** (guerreiros de todos os povos que se ofereceram em voto a ele; nome decidido pelo usuário em 2026-12-02, no lugar de "Juramentados", que é do Ato I) + **os Rubros** (demônios) · a terra = **Ferrúndia** (planícies de cinza e forjas de bronze) · o hub = **Acampamento da Concórdia** (a aliança de todos os atos) · (b) outros do narrative-director | **(a)** como placeholder | Originais e fáceis de dizer em pt-BR; o hub junta os NPCs dos quatro atos (Brena, Irmã Clara, elfos, clãs livres de Kharzun) para o final. |
| D2 | Entrada | (a) **portal novo no `city_semeadura`** (nível 55 + `hx4_epilogue`) → Concórdia · (b) por Kharzun | **(a)** | Segue o caminho do jogador; mesmo padrão do D2 dos Atos III/IV (o 1º passo é lugar seguro com cristal). |
| D3 | Mapas | (a) **`city_concordia`** (hub sitiado) · **`field_ash`** Campos de Cinza 55–57 · **`field_forge`** Forjas de Bronze 57–59 · **`throne_citadel`** Cidadela do Trono 59–60 · **`dg_arena`** Arena dos Mil Juramentos 56–57 · **`dg_foundry`** Fundição de Almas 58–59 · **`throne_heart`** raide 60 | **(a)** | Mesmo tamanho do Ato IV; o slot de Blender continua o gargalo. |
| D4 | Variação por estágio | (a) **2 graus**: Votivo → **Ungido** (S2+), mesma malha + peças, um `MonsterDef` por grau · (b) 3 graus como as ninhadas | **(a)** | O orçamento de modelos vai para os chefes do final. |
| D5 | Progressão no 60 | (a) **`MAX_LEVEL` 60**, F1/F2 estendidas, teia 56–60, **tier comum 58**, lendário de build + acessórios 60 (12 moedas), começo rápido 55, **ascensão congelada no 45** · (b) igual, com ascensão até 60 | **(a)** | Orçamento F5 medido; (b) vira pergunta aberta (§15). |
| D6 | Tributo: limites | (a) medidor **0–100 por mapa**, só em mapas `tribute: true` (campos, cidadela e masmorras do Ato V), **nunca no hub**, **não é salvo**; morte do lado do jogador pesa muito mais que morte de monstro; sem altar vivo o medidor decai · (b) medidor global | **(a)** | Por mapa = local e legível; sem save = sem migração (precedente D7 do Ato IV). |
| D7 | Tributo: efeitos | (a) **25** patrulha de campeão · **50** matilhas de cães-demônio + aura **`tribute_fervor`** (+ATK dos Votivos) · **75** campeão elite · **100** chama o **Arauto** (Chefe de Mundo) para aquele mapa e volta a 0 · (b) só buff de atributo | **(a)** | "A guerra se alimenta": cada limiar é visível e tem resposta (quebrar altar, não morrer). |
| D8 | Altares | (a) 3–5 por campo, monstro parado (`MonsterDef.tribute_altar`); quebrado = **−25 no medidor** e o ganho da região cai à metade até renascer (`ALTAR_RESPAWN_S` 120 s) · (b) só −25 | **(a)** | Dá o verbo do ato (quebrar o altar) e um motivo para fazer agora. |
| D9 | Chefe principal 60 | (a) **o Campeão Eterno**, grupo de 4 · (b) raide de 5 | **(a)** | Padrão dos chefes de história; a raide fica sendo o teste mais difícil. |
| D10 | Raide final | (a) **O Trono Rubro** (o avatar do deus), raide de 5, abre depois do Campeão; a última luta do jogo · (b) sem raide | **(a)** | É o final. |
| D11 | Chefes de campo | (a) **2** (um por campo), trio, cada um é um **altar-mãe** (enquanto vive, o Tributo do mapa sobe ×2) · (b) 1 | **(a)** | Faixa "grupo" que já existe + motivo de mundo para matá-los. |
| D12 | Chefe de Mundo | (a) **o Arauto do Tributo**: chega quando um mapa do Ato V bate 100; o relógio do `WorldBossSystem` continua de reserva; MVP faixa 6 · (b) só pelo relógio | **(a)** | Liga a regra nova ao sistema de Chefe de Mundo existente. |
| D13 | Montaria nova | (a) **nenhuma** · (b) Corcel de Bronze, prêmio da 1ª vitória na raide | **(a)** | Escopo; (b) vira pergunta aberta (§15). |
| D14 | Fim do jogo | (a) tela **"Fim do Jogo"** + epílogo **"A Última Manhã"** + créditos (`CREDITS.md`); depois seguem chefes de mundo, raide, repetíveis e o Tributo · (b) só missão | **(a)** | Mesmo padrão dos "Fim do Ato" anteriores, com créditos por ser o último. |
| D15 | Paleta | (a) **bronze escurecido, latão fosco, cinza de brasa, ferrugem seca**; vermelho saturado só nos avisos (`FxManager.DANGER*`); chão nos tons do próprio chão · (b) outra direção do art-director | **(a)** | O tema "sangue" puxa para o vermelho, que na gramática de cor é aviso de dano: o sangue fica seco e escuro. |

**Lista proibida (originalidade, AC5-18)**: nenhum nome do Warhammer (Khorne, bloodletter, bloodthirster, juggernaut, flesh hound,
berzerker, "blood for the blood god", "skull throne", "world eaters"); nada de caveira sobre X, estrela de 8 pontas, cão de coleira
de latão, demônio vermelho de pele lisa com lâmina-espada infernal. O símbolo do deus é nosso: **coroa de lâminas quebradas em volta
de uma gota**. Os demônios misturam **ferro fundido + chifre + brasa**: silhuetas pesadas, rachaduras acesas, sem pele vermelha.

**Nomes e ids já usados no jogo (decisão do usuário 2026-12-02, revisão B2)**: a facção era "os Juramentados" no rascunho, mas
"Juramentado" já é monstro do Ato I (`oath_sworn` "Juramentado", `oath_archer` "Besteiro Juramentado", `oath_risen` "Juramentado
Erguido", Cidadela do Lich) e "Juramentados" já é grupo de carta (`oathsworn`). Esses ficam como estão. O Ato V usa **"os Votivos"**
(os que se ofereceram em voto ao deus) e o token **`votive`** (facção, família de carta, constantes `VOTIVE_*`, materiais
`votive_*`); **nunca o prefixo `oath_`**, que também é o recurso do Paladino (`shield_charge "oath"`, Juramento) e a palavra
`"oath"` do `card_icons.FAMILY_WORDS` (arte de morto-vivo). A aura de facção é **`tribute_fervor`** (nome na tela "Fervor Votivo"):
o id `fervor` é do Fervor do Inquisidor do Bispo (`bis_zealot`, `BuffLooks` sagrado); não reusar.

## 1. Objetivos e fantasia (55–60)

**Aprovada pelo usuário em 2026-11-30.**

**Objetivo de produto**: levar `MAX_LEVEL` de 55 a **60** e **fechar o jogo** com um inimigo de identidade oposta às três
anteriores (a Horda era **aço e clã**, o Excesso **velocidade e beleza**, o Enxame **quantidade e terreno**; o Tributo é **poucos,
fortes e famintos de morte**). Uma regra nova de sim, **`TributeSystem`** (§7): cada morte no mapa, de qualquer lado, alimenta o
deus. Todo o resto usa ferramentas existentes: estágios do `WorldState` com `if`/`unless`, F2, `MOB_AURAS`, fases, `ward`, `summon`,
R-A..R-G, `mob_pick`, `SiegeSystem`, `RoadEventSystem`, `WorldBossSystem`, `MvpSystem`.

**Fantasia (MDA)**: estética-alvo **Challenge** (lutar sem morrer: morrer fortalece o inimigo) e **Fellowship** (a aliança de
todos os povos), mais a **catarse de final**. Frase-guia: *"Ele não quer vencer. Quer que a guerra nunca acabe."*
- **55–57, os Campos de Cinza** (`field_ash`): o campo de uma batalha que nunca terminou. Ensina a **regra do altar**: o medidor
  sobe, campeões chegam; quebre o altar e a maré baixa. Grau Votivo.
- **57–59, as Forjas de Bronze** (`field_forge`): onde os Votivos são forjados. Os **Ungidos** (S2) aparecem e os
  **cães-demônio** caçam quem foge. Junta altar + limiares altos.
- **59–60, a Cidadela do Trono** (`throne_citadel`): o **Campeão Eterno**, o guerreiro que venceu todos os torneios do deus e não
  cai enquanto houver Tributo. Depois, a raide **O Trono Rubro** (`throne_heart`): o avatar do deus, a última luta do jogo.
- **Arco narrativo**: depois que a Colheita volta (fim do Ato IV), os mortos de todas as guerras do jogo (a Horda, o cerco élfico,
  a Cidadela do Lich, o Festim, o Enxame) não descansam: foram chamados ao Trono. **Ecos de velhos inimigos voltam como
  campeões Votivos** (mesmo nome com epíteto, modelo reaproveitado com peças de bronze e brasa). Os povos que lutaram entre si
  se juntam na Concórdia. O fim é **"A Última Manhã"**: a primeira guerra do mundo que termina de verdade.
- **SDT**: Autonomia (ordem livre entre as duas masmorras depois de S1; Arauto e chefes de campo opcionais) · Competência (cada
  chefe ensina um verbo: quebrar o altar, não morrer, dividir, interromper, **escolher quem matar**) · Relação (NPCs dos quatro
  atos juntos; o elenco de bots comenta altares e mortes).
- **Ritmo** (F1 estendida, §6): ~78 min por nível; faixa 55–60 ≈ **6,5 h**, com 50% do XP vindo de missões.

### 1.1 Dependências do ato (dos dois lados)
| Documento / sistema | O que o Ato V usa | O que o outro lado ganha (linha a escrever lá) |
|---|---|---|
| `ato4-enxame-50-55.md` | `hx4_epilogue`, `city_semeadura`, F1/F2/F10 até 55, formato, `CreepSystem` como molde | §2/§5: portal norte do Forte Semeadura (abre em S4) + 1 linha de gancho no epílogo ("os mortos não descansam") |
| `ato2-horda.md` F4 (aura de facção) | `MOB_AURAS`, `AuraSystem.mob_aura` | aura nova `tribute_fervor` ligada ao limiar 50 do Tributo |
| `act2-boss-signatures.md` (R-A..R-G) | círculos, marcas, canais, `repeat` | flag nova `tribute_feed` (morte de lacaio perto do chefe alimenta o chefe, §4/§7) |
| `act2-siege-life.md` (Cerco Vivo) | `SiegeSystem`, DEFEND | a Concórdia é um cerco de **um trecho** em S0 |
| `momentos-do-mundo.md` / `WorldBossSystem` / `MvpSystem` | relógio, aviso, MVP | o Arauto chega por gatilho de Tributo (D12, `WorldBossSystem.summon_to`) + faixa MVP 6 + `WORLD_BOSS_ACT_TOPS` `[30, 45, 50, 55]` (ato próprio, 56+) |
| `cartas.md` (`CardSystem`) | faixas de carta | T7 + família `votive` |
| `bots-com-memoria.md` (`RosterSystem`) | ritmo de fala | falas novas sobre altar, Tributo alto e morte |
| `ato3-lendarios-50.md` | malha do 50 (addon `_a3`) | a cor 60 "bronze e cinza" (§8) |
| `arena-da-guilda.md` (`ArenaSystem`, Campo de Caça da Guilda) | sorteio de monstros/chefes de campo pelo nível do grupo (`ARENA_BAND_SPREAD`/`ARENA_BOSS_SPREAD`) | no 56+ o sorteio alcança o Ato V. **Decidido (usuário 2026-12-02)**: altares, monstros de spawner `tribute_min` e ecos ficam **fora** do sorteio; Hargo e a Matilheira entram como chefes de campo comuns (sem efeito de altar-mãe: a instância não tem `tribute`). `ARENA_BAND_MULT[55]` novo (WP3, medido no `arena_probe`); linha de volta no `arena-da-guilda.md` quando construído |

## 2. Zonas

**Aprovada pelo usuário em 2026-11-30.**

### 2.1 Mapa do mundo
```
 city_semeadura ─(portal norte, NOVO; nível 55 + hx4_epilogue)─> city_concordia (Acampamento da Concórdia, hub sitiado, 55–60)
                                                                   │ portão oeste                 │ portão norte (nível 57 + hx5_line)
                                                            field_ash (55–57)                field_forge (57–59)
                                                              └ dg_arena (56–57)               ├ dg_foundry (58–59; hx5_arena)
                                                                                               └ Portão do Trono ─(nível 59 + hx5_foundry)─> throne_citadel (59–60)
                                                                                                                                    └ throne_heart (raide, 60; hx5_champion)
```
O `city_semeadura` ganha uma **porta norte** (no WP2 do Ato V; o JSON é comparado antes/depois e só pode mudar o portal novo +
`SPAWN_chegada_city_concordia`), aberta só em S4 do Ato IV. O **Arauto** (Chefe de Mundo, D12) pode aparecer em `field_ash`,
`field_forge` ou `throne_citadel`: no mapa do Ato V que chegar a 100 de Tributo (§7).

### 2.2 Tabela das zonas
| Mapa | Faixa | Hub / serviços | POIs (60–120 m do centro) | Marco | Leitura de cima |
|---|---|---|---|---|---|
| `city_concordia`: Acampamento da Concórdia (vale ~240 × 240 m; acampamento murado no centro) | 55–60 (hub) | **Acampamento** (paliçada + anel de carroças, raio ~30 m): cristal, líder da aliança (placeholder), ferreiro, alquimista, mercador, Mestre de Skills, quadro de caçadas, Relicária, Intendente, Leiloeiro, tendas de cada povo (Aurora, elfos, clãs livres de Kharzun, Lumeria, Semeadura) a partir de S1 | Linha de Estacas (N, trecho do cerco), Cemitério de Bandeiras (E), Poço da Aliança (S), chegada de Semeadura (W) | **Mastro das Cinco Bandeiras** (16 m, fora das estradas) | ilha de **lona clara** e madeira num chão de **cinza**; as cinco bandeiras em cores diferentes leem como "todos juntos" |
| `field_ash`: os Campos de Cinza (vale) | 55–57 | Posto dos Batedores (acampamento, cristal em S1) | Trincheiras Velhas (W), Campo das Espadas Fincadas (N), **Altar Partido** (E, chefe de campo 1), Torre de Vigia caída (S), **Coliseu enterrado** (entrada `dg_arena`) | **colosso de bronze caído**, meio enterrado num morro | cinza clara com crateras escuras; espadas fincadas em leque; trincheiras como riscos escuros |
| `field_forge`: as Forjas de Bronze (vale) | 57–59 | Acampamento dos Clãs Livres (cristal em S2) | Forja-Mãe (N), Rio de Escória (só pontes), Pátio dos Ungidos (W), **Canil dos Rubros** (S, chefe de campo 2), Fundição (entrada `dg_foundry`), **Portão do Trono** (NE, portal para `throne_citadel`) | **chaminés de bronze** de 18 m com brasa no topo | basalto escuro; escória = superfície plana `glow_lava` em veios (regra de `zonas.md`); latão nos telhados |
| `throne_citadel`: a Cidadela do Trono (mapa gerado por laço, como `hive_core`) | 59–60 | Posto da Aliança na entrada (cristal em S4) | Rampa de Terraços (visual; a sim é plana), Galeria dos Campeões (ecos), Câmara de Armas, **Arena do Campeão** (N, chefe 60), Porta do Trono (`throne_heart`, S4) | **o Trono Rubro** visível ao fundo (visual) | pedra cinza e bronze; muros baixos (≤ 3 m) perto do caminho; **nada vermelho no chão** |
| `dg_arena`: a Arena dos Mil Juramentos (masmorra, `parent_map: field_ash`) | 56–57 | — | `layout` com 3 salões + 1 lateral: celas, arquibancada, arena | — | areia escura, grades, estandartes dobrados (`Dress.cloth`) |
| `dg_foundry`: a Fundição de Almas (masmorra, `parent_map: field_forge`) | 58–59 | — | `layout` em cadeia: fornalhas, moldes, cadinho | — | escória fosca (`pool_glow: False` fora da lava) |
| `throne_heart`: O Trono Rubro (raide) | 60 | — | arena redonda de ~40 m em volta do Trono | — | piso de bronze em tons próprios |

As regras de `zonas.md` valem em tudo (vale de ~240 m com borda natural: Concórdia = morros de cinza; Campos = trincheiras e
morros; Forjas = penhascos de basalto; Cidadela = muralhas). Os **4 tipos de lugar** por zona de campo (`_check_places`):

| Zona | Cabana | Acampamento | Santuário | Entrada de masmorra |
|---|---|---|---|---|
| `city_concordia` (regra de cidade do `city_port`) | Tenda do Cronista | Acampamento dos Feridos | Pedra das Cinco Bandeiras | — |
| `field_ash` | Cabana do Coveiro | Posto dos Batedores | Santuário das Mil Tumbas | Coliseu enterrado (`dg_arena`) |
| `field_forge` | Cabana do Fundidor Desertor | Acampamento dos Clãs Livres | Pedra do Juramento Quebrado | Fundição (`dg_foundry`) |

### 2.3 Estágios (WorldState, `quests_completed`)
| Estágio | Gatilho | Muda |
|---|---|---|
| S0 Cerco | chegada | investida de Votivos na Concórdia (Cerco Vivo de **um trecho**, Linha de Estacas, relógio só com o jogador no mapa); Tributo ativo nos campos; portão norte fechado |
| S1 Linha | `hx5_line` | o cerco para; as tendas dos povos chegam (NPCs `if`); cristal no Posto dos Batedores; abre `field_forge` |
| S2 Unção | `hx5_arena` (depois de `dg_arena`) | **"o deus ungiu os seus"**: os **Ungidos** trocam os Votivos nos dois campos (spawners `if`/`unless`); abre `dg_foundry`; cristal nos Clãs Livres |
| S3 Portão | `hx5_foundry` (depois de `dg_foundry`) | 2 dos 5 altares do `field_ash` somem (`unless`, ficam 3); abre `throne_citadel` |
| S4 Última Manhã | `hx5_champion` (+ epílogo `hx5_epilogue`) | os altares dos campos secam (o Tributo dos campos só sobe com o Arauto; cidadela e raide continuam), cinza assentada e brotos (lote `tag`), música calma no hub, cristal na cidadela, `throne_heart` abre, tela **"Fim do Jogo"** + créditos |

O hub nunca tem monstro hostil nem Tributo, em nenhum estágio (check). A investida de S0 para na Linha de Estacas.

### 2.4 Casos de borda do ato
| Caso | Resultado |
|---|---|
| Estágio muda com Votivos vivos | Ficam até morrer, resetar ou voltar pelo `leash`; só o que nasce depois segue o estágio (regra de hoje do `if`/`unless`). Graus misturados por alguns minutos são aceitos. |
| Estágio tira altar (`unless`) com o altar vivo | Mesmo gancho do Ato IV: `WorldState.update` recolhe o monstro de spawner sem alvo (`sim.despawn`: sem XP, saque ou crédito); em luta, fica até largar o alvo e não renasce. |
| Tributo chega a 100 com o Arauto já vivo noutro mapa | O medidor trava em 100 (não passa nem chama outro) até o Arauto sumir; aí o 1º mapa a 100 o chama. |
| Jogador sai do mapa com o Tributo alto | O estado fica no mapa; mapa congelado (`TierSystem`) não ganha nem decai; ao descongelar segue de onde parou. |
| Save carregado no meio do ato | O estágio sai só de `quests_completed`; o Tributo volta a 0 (D6: não é salvo). Nada a migrar. |
| Jogador morre com o Tributo alto | Conta como morte do lado do jogador (§7, peso alto); renasce no cristal normalmente. |

## 3. Monstros 55–60

**Aprovada pelo usuário em 2026-11-30.**

Os atributos saem **só da F2** estendida (§6), com o `mod_unidade` **"votivo"** (o oposto do Enxame: vida ×1,3, ATK ×1,1,
spawners com ×0,8 monstros) e o `mod_grau` **Ungido** (S2+: vida ×1,15 / ATK ×1,1 + uma mecânica a mais). A facção `"votive"` recebe a
aura `tribute_fervor` no limiar 50 do Tributo (§7). Os desenhos são nossos (lista proibida no §0).
**Silhueta da facção**: humanoides em **armadura remendada de bronze** por cima do equipamento do povo de origem (orc, humano,
elfo, lumeriano: o `look`/armadura do kit genérico varia por sorteio), **rachaduras acesas de brasa** nas juntas e uma **gota de
bronze** no peito. Demônios (**Rubros**) = **ferro fundido + chifre + brasa**, pesados, sem pele vermelha.

**Graus (D4)**: cada família tem **Votivo** e **Ungido**: mesma malha + peças (placas, chifres, brasa mais forte), um
`MonsterDef` por grau (id `<família>_g1|g2`); missão e carta contam por `MonsterDef.family` (campo do Ato IV).
Mecânicas com **(?)** precisam de ferramenta confirmada no WP3; se não existir, saem ou viram pergunta.

| Família | Votivo (55–57) | Ungido (S2+) | Papel F2 | Conceito de modelo |
|---|---|---|---|---|
| **Lâminas** (infantaria) | **Votivo**: `strikes` 2 | **Ungido de Lâmina**: + aparar curto (0,5 s, avisado; `riposte` de monstro **(?)**) | comum | kit genérico com as 4 origens + placas de bronze |
| **Porta-Estandartes** | **Porta-Estandarte**: aura local `tribute_fervor` 10 m, `kite` | **Estandarte Ungido**: morto, os Votivos a ≤ 10 m ficam **enfurecidos** 4 s (+25% ATK, −20% DEF): o grupo decide se mata primeiro ou por último | elite leve (vida ×0,8) | kit + estandarte dobrado (`Dress.cloth`/`horde.cloth`) com a coroa de lâminas |
| **Cães Rubros** (demônio) | **Cão de Brasa**: matilha de 3, `mob_pick: soft` (caça o mais fraco), rápido | **Cão Ungido**: salto (`dash` 7 m, avisado em linha) no alvo **mais longe** (`mob_pick: far`: caça quem foge) | comum rápido (vida ×0,8, vel. ×1,2) | quadrúpede de ferro fundido, chifres para trás, brasa no peito; **sem coleira** |
| **Brutos Rubros** (demônio) | **Rubro Bruto**: investida (`dash` 6 m) + `stun` 1 s | **Bruto Ungido**: `repeat` (R-D) de 2 investidas | bruto (vida ×1,6) | bípede curvado de ferro, braços até o chão, chifres em arco, costas de chaminé |
| **Fundidos** (só `field_forge`, `dg_foundry`) | **Fundido**: à distância, escória (`barrage` R-A `linger` 3 s) | **Fundido Ungido**: a poça também dá `dot` de fogo | comum à distância | constructo de bronze com um cadinho no lugar da cabeça |
| **Carrascos** | **Carrasco**: golpe com **+50% em alvo < 30% da vida** (`execute` de monstro **(?)**; ensina: não fique baixo) | **Carrasco Ungido**: + `pull` no alvo mais fraco | elite | kit grande, capuz de couro, machado de lua (sem caveira) |

### 3.1 Altar do Tributo (D8, §7)
| Monstro | Onde | Papel F2 | Mecânica | Conceito de modelo |
|---|---|---|---|---|
| **Altar do Tributo** | 3–5 por campo; salões marcados das masmorras; cidadela | bruto parado (vida ×2,0, DEF ×0,5), **0 de ataque**, XP de comum | `tribute_altar` (§7.2); com jogador a ≤ 10 m chama 1 Cão de Brasa (0 XP) a cada ~15 s, teto 3 **(?)** | bacia de bronze sobre tripé de lâminas, com a coroa de lâminas quebradas e brasa |
| **Altar-Mãe** | o chefe de campo (D11) | — (é do chefe) | enquanto vive, o ganho de Tributo do mapa ×2 | — |

### 3.2 Campeões e ecos (limiares 25 e 75, §7)
Os mortos de todos os atos voltam como **Ecos Votivos**: o **modelo do chefe original** com bronze e brasa por cima (tinta +
`glow`, **sem malha nova**), nome com epíteto ("Ghar, o Votivo"), F2 de **elite** (limiar 25) ou **elite forte** (75: vida ×1,5),
com o **piso de vida de campeão** da §6.2 (nunca menos que `VOTIVE_ELITE_HP_FLOOR` × um comum do mesmo nível),
1–2 skills do chefe original, **sem fases nem assinatura**, 0 de saque de chefe (saque de elite).
- Ato I: **Eco do Cavaleiro da Morte** (`mob_death_knight`), **Eco do Rei Élfico** (`mob_elf_king`)
- Ato II: **Eco de Ghar** (`mob_ghar`, com a Muralha de Escudos), **Eco de Kragmar** (`mob_kragmar`)
- Ato III: **Eco da Prima-Donna** (`mob_prima_donna`)
- Ato IV: **Eco da Debulhadora** (`mob_thresher`, modelo já entregue pelo WP7b do Ato IV: entra no sorteio)

**Ecos-lacaio do Campeão Eterno** (F2 do chefe, §4.1; revisão B3, decisão do usuário 2026-12-02 = **lacaios leves**: o teste é
**onde** matar, não quanto dano dar). Não usam a F2 de papel nem o piso de campeão (esses valem só para elites e para os ecos dos
limiares 25/75); 0 de XP, sem saque. Atributos tirados do próprio Campeão:
`HP_eco = CHAMPION_ECHO_HP_PCT × HP_max(Campeão)` e `ATK_eco = CHAMPION_ECHO_ATK_PCT × ATK(Campeão)`.

| Símbolo | Tipo | Padrão | Faixa segura | O quê |
|---|---|---|---|---|
| `CHAMPION_ECHO_HP_PCT` | float | **0,03** | 0,02–0,05 | vida de cada eco-lacaio × a vida máxima do Campeão (precedente: `ACT4_LOBE_HP_PCT` 0,04, `ACT4_PEDESTAL_HP_PCT` 0,035) |
| `CHAMPION_ECHO_ATK_PCT` | float | **0,25** | 0,15–0,40 | ATK de cada eco-lacaio × o ATK do Campeão |

Exemplo: se o grupo completo de 4 tira a vida inteira do Campeão em 110 s de dano puro (D = H ÷ 110, a premissa de calibração da
§7.1.6), um eco de 0,03 × H cai em 0,03 × 110 ≈ **3,3 s** do dano do grupo inteiro (~4 s com troca de alvo). Faixa da saída: linear
na vida do chefe; com 0,02–0,05 o eco leva 2,2–5,5 s.

### 3.3 Ritmo, bandos e materiais
**Ritmo por nível**: 55–56 Concórdia/Campos (Lâminas, Cães, Porta-Estandartes, altares) · 56–57 Arena (Lâminas, Carrascos, Brutos) ·
57–58 Forjas (Fundidos, Brutos, Cães; Ungidos em S2) · 58–59 Fundição (Fundidos Ungidos, Carrascos) · 59–60 Cidadela (tudo Ungido +
ecos fixos na Galeria dos Campeões).
**Bandos**: Porta-Estandarte + 3 Lâminas · Cão de Brasa ×3 · Rubro Bruto + 2 Lâminas · Carrasco + 2 Fundidos · Altar + 2 Lâminas de guarda.
**Materiais** (comum / raro; também `SKILL_RANK_MATS`, joias/capas do tier 58 e as receitas 60): **Bronze Jurado** / **Brasa de
Juramento**; troféus dos chefes (§4).
**Cartas** (`CardSystem`): toda família com XP > 0 e spawner ganha carta; faixa nova **T7** em `CARD_TIER_LEVELS`, família `votive`.
Os ecos não ganham carta nova (usam a do chefe original).

## 4. Chefes (grupo primeiro)

**Aprovada pelo usuário em 2026-11-30.**

Regras (as mesmas do Ato IV §4): vida/ATK pela F2 estendida (§6) × `unit_mods`; 3–4 fases; lacaios 0 XP; berserk 150–240 s;
**uma assinatura** por chefe sobre R-A..R-G (`act2-boss-signatures.md`), medida ligada; 40 lutas, `--seed` padrão e 7;
`intro`/`last_words` placeholder até o narrative-director.

**Flag nova pequena: `tribute_feed`** (fase do chefe): lacaio que morre a ≤ `TRIBUTE_FEED_RADIUS` (8 m) do chefe o **alimenta**
(cura `TRIBUTE_FEED_HEAL` e/ou acumula ATK, por chefe) e soma ao Tributo da arena (§7.1). É a regra do ato cobrada na luta:
**onde** se mata importa.

**O arco do Tributo nos chefes**: Hargo **ensina** (matar longe dele) → Matilheira e masmorras **variam** (ficar junto, duelo,
interromper o molde) → o Campeão **cobra** (o Tributo da arena é a vida dele) → o Arauto e a raide **misturam tudo**.

### 4.1 Tabela
| Chefe | Onde / nível | Faixa | Fases (ferramentas existentes) | Assinatura · verbo |
|---|---|---|---|---|
| **Hargo, o Insepulto** | `field_ash`, Altar Partido, 56, **campo** (altar-mãe, D11) | trio | F1: golpe de bandeira (`cone`), investida avisada; F2 65%: `summon` 4 Lâminas a cada ~20 s; F3 30%: `enrage` + Bandeira Faminta mais larga | **Bandeira Faminta** · *matar longe dele*: lacaio morto a ≤ 8 m (`tribute_feed`) cura 3% e dá +5% de ATK (acumula); o círculo da bandeira é marcado no chão por **forma**: aro de bronze tracejado com o símbolo da bandeira repetido em volta (cor da facção, fora das famílias de dano e de chão seguro; **não** areia, que na gramática é seguro). Proposta de trabalho; a cor final é a pergunta aberta §15 #13 (alternativa: roxo de controle) |
| **A Matilheira** | `field_forge`, Canil dos Rubros, 58, **campo** (altar-mãe, D11) | trio | F1: mordida (`cone`), uivo (`slow`); F2 60%: `summon` 3 Cães de Brasa; F3 30%: `enrage` + Caçada a cada 16 s | **Caçada** · *ficar junto*: a cada 24 s, quem estiver a > 12 m do aliado mais perto leva o salto de 2 Cães Ungidos (avisado em linha 1,5 s); solo = sempre leva (por isso é de trio) |
| **O Lanista** | `dg_arena`, arena, 57 | grupo de 4 | F1: chicote (`pull` no mais longe), tridente (`strikes` 3); F2 65%: Desafio; F3 30%: `summon` 2 Carrascos + `enrage` | **Desafio** · *o duelo*: prende 1 jogador `random` com ele num anel de 6 m por 8 s (R-A com a regra trocada: **entrar** no anel dói; **(?)** flag `ring_in` se o `invert` não servir); se o desafiado cair, o Tributo da arena dele sobe (+20) e o chefe ganha +10% de ATK. Com o Tributo da arena **≥ 40** (2 quedas), o Desafio volta a cada **12 s** em vez de 20 s (`TRIBUTE_LANISTA_FAST_AT` / `_FAST_GAP`): cada desafiado que cai acelera a arena. Anel **roxo** (controle) |
| **A Fundidora** | `dg_foundry`, cadinho, 59 | grupo de 4 | F1: pinça (`cone`), jato de escória (`barrage` `linger`); F2 60%: Moldar o Ungido; F3 30%: Maré de Escória mais rápida + `enrage` | **Moldar o Ungido** · *interromper*: canal (R-C) 4 s sobre o corpo de um lacaio morto; termina = nasce um Bruto Ungido (0 XP); quebrado = `vuln` 15% 6 s. Junto: **Maré de Escória** (R-A `invert`, como a Maré Cheia: só as 4 bigornas ficam seguras, e mudam de lugar) |
| **O Campeão Eterno** (**chefe principal**) | `throne_citadel`, Arena do Campeão, 60 | **grupo de 4** (D9) | F1 100%: `strikes` 3 com o último crítico, investida, aparar; F2 70%: `summon` 2 ecos-lacaio (§3.2: leves, `CHAMPION_ECHO_HP_PCT` 0,03 da vida dele) a cada ~30 s; F3 40%: Glória Sem Fim exigida; F4 15%: `enrage`; berserk 210 s | **Glória Sem Fim** · *escolher onde matar*: o Campeão **não cai abaixo de 1%** (piso `hp_floor` do `tribute_arena`, §7.1.6; **não** é o `ward` de fase, que continua sendo corte de dano com lacaio vivo) enquanto o **Tributo da arena** > 0. Eco morto perto dele (`tribute_feed`) = +15 de Tributo; morto dentro de um dos **4 Braseiros da Aliança** (círculos fixos, cor fria) = **−25**. A arena começa com 40; no fim da F3 o grupo precisa zerar para terminar |
| **O Arauto do Tributo** (**Chefe de Mundo**, D12) | o mapa do Ato V que chegou a 100, 60 | **5+** (bots do mundo vêm, `WorldBossSystem`) | F1: correntes (R-B `spread` em 3), corneta (`stun` em anel); F2 66%: `summon` 2 ecos; F3 33%: Colheita mais forte + `enrage` | **Colheita** · *não morrer*: toda morte a ≤ 30 m (de qualquer lado, lacaio também) cura 5% e soma ao Tributo do mapa; quando ele cai, o Tributo do mapa volta a 0 e os altares do mapa caem juntos (renascem no tempo normal). MVP faixa 6 |
| **O Trono Rubro** (**raide final**, D10) | `throne_heart`, 60 | **raide de 5** | **cada fase traz a mecânica de um ato**: F1 100% Horda = Muralha de Escudos (ir para as costas, regra do Ghar); F2 70% Excesso = marca dupla `soak`/`spread` (Brinde Dividido); F3 40% Enxame = biomassa numa metade da arena que troca de lado (`CreepSystem.set_region`, Maré Viva); F4 15% = as três juntas + o Tributo da arena (cada morte = +10% de ATK do deus); `berserk_after` **225 s** (faixa 210–240, `BOSS_BERSERK_MULT` 1,6 de sempre: depois da janela de 120–180 s, decisão do usuário 2026-12-02) | **O Preço da Guerra** · *tudo o que você aprendeu*: a última luta do jogo cobra uma regra de cada ato, uma de cada vez e depois juntas |

**Modelos** (silhuetas nossas, lista proibida do §0): **Hargo** = cavaleiro gigante insepulto com **elmo fechado de bronze**
(nada de caveira à mostra) e bandeira rasgada · **Matilheira** = demônio quadrúpede grande de ferro fundido, chifres em coroa, brasa
no ventre · **Lanista** = homem gordo de toga, chicote e tridente, **máscara de bronze sorridente** · **Fundidora** = cadinho com braços
de pinça sobre quatro pernas de bigorna · **Campeão Eterno** = guerreiro alto (corpo do kit, proporção de chefe) com armadura que junta
peças de **todos os povos**, espada larga e um aro de lâminas quebradas nas costas · **Arauto** = cavaleiro-demônio a pé, corneta de
chifre, correntes · **Trono Rubro** = trono de bronze de 8 m que **se levanta** e vira uma figura sentada de braços longos, coroa de
lâminas quebradas (o deus nunca mostra rosto).

### 4.2 Alvos (R8 do Ato II, estendidos)
- **Chefes de grupo** (Lanista, Fundidora, Campeão): completo de 4 (Guardião, Sacerdote, Executor, Fogo) ≥ 95% com 0,3–1 morte;
  4 sorteados 65–85%; Campeão em 100–160 s.
- **Campo** (Hargo, Matilheira): solo 15–35%, trio 75–100% em 30–150 s (`boss_probe --bands`); renascem em `WORLD_BOSS_RESPAWN_S`.
- **Arauto**: 5 bots da faixa + jogador ≥ 80% em 90–200 s; sozinho = < 10% (é de mundo).
- **Raide**: 5 completos ≥ 80% com ≤ 2 mortes; 5 sorteados 40–65%; 120–180 s.

### 4.3 Gramática de cor (FxManager.DANGER, regra de `conteudo.md`)
Aviso de dano = vermelho-laranja; Braseiros da Aliança e bigornas seguras = frio/areia (**frio/areia = só chão seguro**); marcas
de dividir = dourado; anel do Desafio e correntes do Arauto = roxo (controle). O círculo da Bandeira Faminta de Hargo (nem dano nem
seguro) se lê pela forma: aro de bronze tracejado + símbolo da bandeira (proposta; §15 #13). O tema "sangue" nunca vira chão vermelho: sangue no cenário é **seco e escuro**.
Golpe físico de monstro = tema `blood` (regra existente).

## 5. Missões

**Aprovada pelo usuário em 2026-11-30.** Códigos por `tools/tests/quest_codes.tscn` (Q5-xx, só acrescenta); principais primeiro
no catálogo; NPCs placeholder até o narrative-director. XP pela regra `QuestsCatalog.scale_xp` (40–50% da faixa, 10+ por faixa).

### 5.1 Principais (`hx5_*`)
| Código | Missão | Tipo | Onde | Nota |
|---|---|---|---|---|
| Q5-01 | Os Mortos Não Descansam | TALK | Semeadura → Concórdia | gancho do epílogo do Ato IV |
| Q5-02 | A Linha de Estacas | DEFEND (`target_id` = `city_concordia`) | Concórdia | o cerco de S0 |
| Q5-03 | Quebrar o Primeiro Altar | KILL 2 Altares do Tributo | `field_ash` | ensina a regra (§7) |
| Q5-04 | A Linha Segura (`hx5_line`) | TALK | Concórdia | → S1, as tendas dos povos chegam |
| Q5-05 | Bandeiras de Cada Povo | TALK ×5 | Concórdia | apresenta as tendas (Aurora, elfos, clãs livres, Lumeria, Semeadura) |
| Q5-06 | O Coliseu Enterrado | REACH | `field_ash` | `prereq` só a Q5-03 (Hargo é opcional, decisão do usuário 2026-12-02); abre `dg_arena` |
| Q5-07 | O Lanista (`hx5_arena`) | KILL | `dg_arena` | → S2 Unção |
| Q5-08 | O Deus Ungiu os Seus | KILL `family:` Ungidos | `field_forge` | |
| Q5-09 | Os Clãs Livres | TALK | `field_forge` | |
| Q5-10 | Bronze para a Aliança | COLLECT Bronze Jurado | `field_forge` | `prereq` Q5-09 |
| Q5-11 | A Fundidora (`hx5_foundry`) | KILL | `dg_foundry` | → S3 (é ela que abre `throne_citadel`, §2.1/§2.3) |
| Q5-12 | O Portão do Trono | REACH | `field_forge` | leva ao Portão do Trono |
| Q5-13 | Apagar o Portão | KILL 3 Altares | `field_forge` | `prereq` Q5-12; `prereq` da Q5-14 |
| Q5-14 | A Galeria dos Campeões | KILL 3 ecos | `throne_citadel` | despedida dos velhos inimigos |
| Q5-15 | O Campeão Eterno (`hx5_champion`) | KILL | `throne_citadel` | → S4 |
| Q5-16 | A Última Manhã (`hx5_epilogue`) | TALK | Concórdia | tela "Fim do Jogo" + créditos |
| Q5-17 | O Trono Rubro | KILL (raide) | `throne_heart` | pós-jogo; título "Quem Encerrou a Guerra" |

Revisão 2026-12-02: `QuestDef` tem **um** `type` por missão, então as antigas "TALK + COLLECT" e "REACH + KILL" viraram duas missões
cada; Hargo saiu da linha principal (vira lateral, §5.2). Nada foi construído, então a renumeração não quebra código (os códigos só
congelam quando o `quest_codes.tscn` rodar no WP10).

### 5.2 Laterais (~14; toda cabana dá missão, regra de `_check_places`)
**Hargo, o Insepulto** (KILL, trio, opcional; conta por quem divide o abate) · Coveiro (enterrar 10 estandartes: COLLECT com `give_items`) · Batedores (REACH 3 trincheiras) · Fundidor Desertor (CRAFT) · Pedra do
Juramento Quebrado (TALK com um Votivo arrependido, eco que **não** luta) · Matilheira (KILL, trio) · Carrascos (KILL elites) ·
Tenda do Cronista (REACH aos 4 marcos) · Acampamento dos Feridos (entrega de poções, `turnin_npc` diferente) · **uma cena por povo**
na Concórdia (5): curtas, fecham o arco de um NPC de cada ato anterior.

### 5.3 Repetíveis (quadro)
Q5-R01 quebrar altares (qualquer mapa do Ato V) · Q5-R02 família de demônios (Cães/Brutos) · Q5-R03 o Arauto (conta por MVP).

### 5.4 Regras de borda
- Missão KILL de altar: só conta altar que existe no estágio em que a missão é aceita (Q5-03 em S0–S2 no `field_ash`; Q5-13 no
  `field_forge`, onde os altares só secam em S4). Check igual ao do Ato IV (≥ N spawners de altar válidos no estágio).
- Q5-14 conta qualquer eco da Galeria (fixos, não dependem do Tributo).
- Q5-16 abre a tela "Fim do Jogo" uma vez por personagem; depois o jogo segue (D14).

## 6. Fórmulas

**Aprovada pelo usuário em 2026-11-30** (§6 e §7 juntas; mudanças de esquema `MapDef.tribute`, `MonsterDef.tribute_altar`/`tribute_arena`, chaves de spawner `tribute_min`/`monster_ids` aprovadas para WP1/WP-T; propostas do rascunho aceitas, inclusive mundo ×0,3, masmorra/raide travam em 100, chamados pelo Tributo = lacaio, crítico da carta T7 em 37,5).

Valores reais lidos em `data/balance.gd` no master `76c6ea4` (linhas entre parênteses). **(H)** = hipótese, calibrada no WP
indicado. **(?)** = depende de ferramenta que ainda não existe no código.

### 6.1 F1 estendida — XP para o próximo nível (55–59)
A fórmula não muda (Ato II F1, a mesma dos Atos III/IV): `level_minutes(L) = XP_MIN_BASE + XP_MIN_PER_LEVEL × (XP_ACT2_FROM − 1) +
XP_MIN_PER_LEVEL_ACT2 × (L − 30)` = `57,25 + 0,75 × (L − 30)` (l.212–213, 222–223, 2401–2404);
`xp_base(L) = round10(level_minutes(L) × XP_KILLS_PER_MIN × mob_xp(L) ÷ (1 − XP_QUEST_SHARE))` (3,0; 0,45; l.214, 217, 2389–2393),
`mob_xp(L) = XP_MOB_BASE + XP_MOB_PER_LEVEL × L = 6 + 4,5 L` (l.215–216, 2396); exigida = `xp_base × XP_LEVEL_MULT` (2,0, l.211).
0 em `MAX_LEVEL` (55 → **60**, l.4).

| Símbolo | Tipo | Faixa | O quê |
|---|---|---|---|
| `L` | int | 55–59 | nível atual (60 = teto, 0 de XP) |
| `level_minutes` | float | 76,00–79,00 | minutos planejados no nível |
| `mob_xp` | float | 253,5–271,5 | XP de um comum do nível |
| `xp_base` | int | 105 090–116 990 | curva base (calibra recompensas: `QuestsCatalog.scale_xp`) |
| exigida | int | 210 180–233 980 | o que a barra pede |

| L | minutos | mob_xp | xp_base (curva) | exigida (× 2,0) |
|---|---|---|---|---|
| 54 (confere) | 75,25 | 249,0 | 102 200 (= Ato IV ✓) | 204 400 |
| 55 | 76,00 | 253,5 | **105 090** | 210 180 |
| 56 | 76,75 | 258,0 | 108 010 | 216 020 |
| 57 | 77,50 | 262,5 | 110 970 | 221 940 |
| 58 | 78,25 | 267,0 | 113 960 | 227 920 |
| 59 | 79,00 | 271,5 | 116 990 | 233 980 |

Exemplo: L = 57 → 77,5 × 3 × 262,5 ÷ 0,55 = 110 965,9 → **110 970**. Faixa 55–60 = **387,5 min ≈ 6,5 h** pela curva (50–55 =
6,1 h; média 77,5 min/nível ≈ o alvo de ~78 do §1). Soma da faixa: base **555 020**, exigida **1 110 040**. Saída sem teto, mas
crescente e monótona em `L`; nunca negativa (todos os termos > 0 para L ≥ 1).
`XP_BANDS += [55, 60]` (l.228), `XP_QUEST_SHARE_BAND[55] = 0,5` (l.220): missões dão ~metade da fatia planejada, como no 45–55.
`WORLD_BOSS_ACT_TOPS`: hoje `[30, 45, 50]` (decisão do usuário 2026-12-01) → **`[30, 45, 50, 55]`** (decisão do usuário 2026-12-02,
revisão B1). `WorldBossSystem.act_of_top` devolve o 1º topo ≥ o topo da faixa: o Coro Faminto (faixa [50, 55]) fica no ato 4 e o Arauto
(faixa [55, 60]) e todo mapa do Ato V (`level_range.y` 60) no **ato 5**: os dois relógios nunca se dividem. (Com `+= 60` os dois
cairiam no ato 4, o mesmo problema que o usuário recusou para os Atos III/IV.)

### 6.2 F2 estendida — atributos dos monstros 55–60
A mesma função (`Balance.horde_stat`, sem teto, l.595–607) com os fatores de papel de hoje (`horde_late`, l.584–592):
`stat(papel, L) = ANCHOR30[papel][stat] × (1 + k × (L − 30)) × horde_late(papel, stat, L) × mod_unidade × mod_grau`.

| Símbolo | Tipo | Faixa | O quê |
|---|---|---|---|
| `ANCHOR30` | float | tabela l.446–451 | comum 720/60, bruto 1 200/88, elite 3 600/75, chefe 90 000/100 (HP/ATK) |
| `k` | float | HP 0,065 · ATK 0,04 | `HORDE_K_HP`/`HORDE_K_ATK` (l.452–453) |
| `horde_late` | float | 1,0–8,8 | produto `HORDE_LATE_35` × `HORDE_LATE_40` × `ACT3_LATE_45` (l.469–472, 580, 2443): HP comum 8,8, bruto 3,38, elite/chefe 1,0; ATK comum 1,602, bruto 1,5, elite 2,1, chefe 1,0 |
| `mod_unidade` | float | 0,6–2,0 (check) | **"votivo"**: HP ×1,3, ATK ×1,1 (§3); constante nova `VOTIVE_UNIT_MOD` |
| `mod_grau` | float | 1,0–1,5 | Votivo 1,0/1,0 · **Ungido** HP ×1,15, ATK ×1,1 (`VOTIVE_GRADE_MODS`) |
| DEF | float | 32–96 | `base + d × (L − 30)` (comum `HORDE_D_DEF_COMMON` 0,8; resto `HORDE_D_DEF` 1,8; l.454–455) |

Fatores do 60: HP × **2,95**, ATK × **2,20**. Do 55 para o 60: HP ×1,124, ATK ×1,100 (50→55 foi ×1,141 / ×1,111).

| Papel | HP 55 → 60 (F2 crua × `horde_late`) | ATK 55 → 60 (idem) | DEF 55 → 60 |
|---|---|---|---|
| comum | 16 632 → **18 691** | 192 → **211** | 32 → 36 |
| bruto | 10 647 → **11 965** | 264 → **290** | 83 → 92 |
| elite | 9 450 → **10 620** | 315 → **347** | 87 → 96 |
| chefe | 236 250 → **265 500** | 200 → **220** | 79 → 88 |

(A tabela do Ato IV §6.2 mostrava HP sem o `ACT3_LATE_45` e ATK cru; aqui vão **todos** os fatores que o código aplica, para a
leitura ser direta. Chefe: `horde_late` = 1, a vida/ATK final vem do `mod_unidade` do chefe, calibrado no `boss_probe`.)

Exemplo (Ungido de Lâmina, comum, nível 58, S2): HP = 720 × 2,82 × 8,8 × 1,3 × 1,15 = **26 712**; ATK = 60 × 2,12 × 1,602 ×
1,1 × 1,1 = **247**; DEF = 12 + 0,8 × 28 = **34**. O mesmo monstro Votivo (S0–S1): HP 23 228, ATK 224.
Faixa da saída: sem teto (linear em `L`); o check `_check_act5_mods` mantém `mod_unidade × mod_grau` em 0,6–2,0 (Ungido
votivo = HP 1,495, ATK 1,21 ✓) e o `ACT3_MOD_FLOOR` (0,6, l.2431) continua o piso.
Spawners da facção com ×`VOTIVE_SPAWN_MULT` (0,8) monstros: menos corpos, mais vida — o oposto do Enxame (`SWARM_SPAWN_MULT` 1,5).

**Piso de vida de campeão (revisão 2026-11-30)**: pela tabela, o elite do 60 (10 620) tem **menos** vida que o comum (18 691), porque
o `horde_late` dá ×8,8 ao comum e ×1,0 ao elite (o mesmo achado do Ato IV: Sinapse com menos vida que um Roedor). Para o "campeão"
ser campeão, todo **elite `votive`** (Porta-Estandarte, Carrasco, ecos) usa
`HP_elite_final = max(HP_F2_elite × mods, VOTIVE_ELITE_HP_FLOOR × HP_F2_comum(L) × mod_unidade × mod_grau)` com
`VOTIVE_ELITE_HP_FLOOR` = **2,0** (faixa segura 1,5–3,0). O eco forte do limiar 75 aplica o ×1,5 **depois** do piso.
Exemplo (eco do limiar 25, nível 57, S0): elite F2 = 3 600 × (1 + 0,065 × 27) = 9 918 × 1,3 = 12 893; comum F2 = 720 × 2,755 ×
8,8 = 17 456; piso = 2,0 × 17 456 × 1,3 = **45 385** → vale o piso (2× uma Lâmina do mesmo nível). Eco forte (75): 45 385 × 1,5 =
**68 078**.
O ATK do elite não muda (já é o maior da tabela). `band_probe` confere: tempo para matar um eco ≈ 2–3× o de um comum.
**Poder do jogador 55 → 60** **(H)**: equipamento comum ×1,069 (tier 54 → 58, F10), lendário ×1,085, teia +36 pontos. O monstro
sobe HP ×1,12 / ATK ×1,10, e o Ungido soma ×1,15/×1,1 no 57+. O 58–60 fica **um pouco mais duro** que o 55–57, como no Ato IV;
o alvo do `band_probe` (14–22% de vida perdida, AC3-07) mede por grau.

### 6.3 F10 estendida — equipamento 58 e 60
`gear_factor(L) = (L + 4) ÷ 28` (F10 do Ato II; **não achei a expressão literal em `data/`**: conferir no WP1 onde o
`GearCatalog` a calcula) → 58: **2,214** (tier comum novo; `COMMON_TIER_LEVELS += 58`, l.1536, índice 8; nome de trabalho
"de Bronze Jurado"; cor nova em `GearCatalog.COMMON_TIER_TINT[8]` = bronze escurecido, D15; raridade épica, só gerado;
`SKILL_RANK_MATS += ["votive_bronze", "votive_ember"]`, l.257) · 60: **2,286** (× `LEGENDARY_MULT` 1,2, l.1560 = **2,743**).
Do 55 para o 60: comum ×1,069 (62/58), lendário ×1,085 (64/59).
Lendário 60 = índice **11** de `LEGENDARY_LEVELS` (l.1559), preço **12 moedas** (i + 1, l.1704).
Bônus de conjunto: `i_ef = min(i, SET_PCT_FULL_TIERS) + SET_PCT_LATE_RATE × max(0, i − 5)` (l.1710–1711, 2421) = 5 + 0,5 × 6 = **8,0**.

| Bônus | Fórmula (l.1716–1721) | 55 (i_ef 7,5) | 60 (i_ef 8,0) |
|---|---|---|---|
| 4 peças: dano da skill-assinatura | 20 + 4 × i_ef | 50% | **52%** |
| 5 peças: % do stat da classe | 6 + 2 × i_ef | 21% | **22%** |
| 5 peças: −% recarga | 10 + 2 × i_ef | 25% | **26%** |

Os atributos de 2/3 peças seguem a regra linear do `GearCatalog` com i = 11 (check `_check_act2_gear` estendido). Ápice e
híbridos do 60: **não** (D5; `HYBRID_LATE_LEVELS` fica `[55]`, l.1728). `GBANK_LEGEND_MAX_LEVEL` (50) não muda.

### 6.4 F-LA estendida — acessórios lendários 60
O mesmo passo constante dos Atos III/IV: `v60 = v55 + (v55 − v50)` em cada lista de `LEG_ACC_STEP` (l.1481–1489);
`LEG_ACC_LEVELS += 60` (l.1480). Tetos na **soma** (l.1519–1525): `CRIT_DMG_CAP` 40, `DOT_PCT_CAP` 60, `CC_RESIST_CAP` 50,
`MP_COST_CAP` 30, `SUMMON_TIME_CAP` 60.

| Stat | 50 / 55 | **60** | Stat | 50 / 55 | **60** |
|---|---|---|---|---|---|
| atk_pct / matk_pct | 3,0 / 3,5 | **4,0** | threat_pct | 25 / 30 | **35** |
| aspd_pct | 5,0 / 6,0 | **7,0** | cc_resist_pct | 25 / 30 | **35** |
| crit_dmg_pct | 9,5 / 11,0 | **12,5** | dot_pct | 12 / 14 | **16** |
| hp_pct / def_pct | 6,0 / 7,0 | **8,0** | mp_cost_pct | 7 / 8 | **9** |
| summon_time_pct | 25 / 30 | **35** | buff_pct | 12 / 14 | **16** |

Exemplo (Guardião, Sinete = cc_resist_pct): 35 sozinho; com o núcleo de carta T7 (37,5 + 1,25 = 38,75, §6.6) passa de 50 e o
teto corta em **50**: o check confere que o teto vale na soma, não que a peça fica abaixo dele. Conferir a F-LA1 (`G_acc ≤ 0,08`)
no `web_probe --level=60`.

### 6.5 Teia 56–60
`MASTERY_POINTS_PER_LEVEL` 7 (l.234) + `MASTERY_BONUS_LEVELS += 60` (l.235) → 384 (55) + 5 × 7 + 1 = **420 no 60**. Os 36 pontos vão
para a **Orla de Bronze**, 3º anel por fora da Orla Funda, mesma construção (`tree_catalog._deep_rim_web` → `_bronze_rim_web`),
sorteio próprio. Constantes novas espelhando `WEB_DEEP_RIM_*` (l.321–330):

| Constante | Orla Funda (55) | **Orla de Bronze (60)** **(H)** |
|---|---|---|
| `_GRID_K` / `_MIN_K` | 13 / 9,0 | **16 / 12,0** |
| `_CELLS` / `_GERAL_CELLS` | 3 / 2 | **3 / 2** |
| `_LEVEL` | [51, 54] | **[56, 59]** |
| `_KEYSTONE_LEVEL` / `_KEYSTONE_SCALE` / `_KEYSTONE_ATTR` | 53 / 0,5 / 6 | **58 / 0,5 / 8** |
| `_NOTABLE_ATTR` / `_PASSIVE_MULT` | 16 / 1,0 | **22 / 1,0** (passo de +6 por anel, como 10 → 16) |

Faixa nova **(H)**: `WEB_GAIN_LATE[60] = {atk [1,4, 1,95], hp [1,16, 1,5], build [1,35, 3,4]}` (l.280–285); Elementalista
`WEB_GAIN_BUILD_CLASS[60] = [1,35, 3,6]` (l.288). O piso de ATK fica 1,4 (não 1,45) pela mesma razão da decisão de 2026-11-30 no 55
(a média ficava colada no piso). Medida no `web_probe --level=60`; folga de desenho (`windows.NODE_PX`/`WEB_UNIT`) conferida pelo
check da teia com o anel novo.

### 6.6 Cartas — faixa T7
`CARD_TIER_LEVELS += 55` (hoje `[10, 20, 30, 37, 49]`; as referências `l.NNN` ao `balance.gd` nesta seção e na §6 são do
`76c6ea4` e andaram: o WP1 confere pelo nome): nível do monstro ≤ 55 = T6, **> 55 = T7**. Recomendado 55 (e não 54) para **não mudar
nenhuma carta do Ato IV** (os chefes 55 do Ato IV seguem T6); o preço é que o lixo nível 55 do `field_ash` dá T6 (§15 #9).
Cada lista de `CARD_COMMON`/`CARD_CORE` (l.2562–2579) ganha a 7ª posição `T7 = T6 + (T6 − T5)` (o passo já traz o k = 0,5 dos efeitos
com teto/controle). Ex.: comum `family_dmg` 14/16 → **18**, `hp_pct` 6/7 → **8**, `cc_resist_pct` 14/15 → **16**; núcleo `atk_pct`
8/9 → **10**, `crit_dmg_pct` 30/35 → **40** → **37,5** (meio passo, decidido 2026-11-30: 40 bateria o `CRIT_DMG_CAP` sozinho),
`cc_resist_pct` 35/37,5 → **40**. Família nova `votive` em `CardsCatalog.FAMILY`; grupo novo em `CARD_GROUP_BONUS` (§8).

---

## 7. Tributo de Sangue (regra nova)

Uma regra nova de sim em `core/sim/systems/tribute_system.gd` (`TributeSystem`, funções estáticas `f(sim, ...)`, estado só no
mapa), no molde do `CreepSystem` (Ato IV §7.1). Números só em `Balance.TRIBUTE_*` (§7.7, §9). **(H)** = hipótese, calibrada no
WP-T com `tribute_probe` **(?)** / `sim_probe`. Leitura de sistemas: é um **laço positivo de propósito** (morte → medidor →
mais inimigos → mais morte), com **três freios** (altar, decaimento, Arauto que zera) e um **amortecedor** (o que o próprio
Tributo chama vale pouco).

### 7.1 `TributeSystem`

**Mudanças de esquema** (aprovadas pelo usuário em 2026-11-30):
- `MapDef.tribute: Dictionary` — `{}` = sem Tributo (o hub, todo mapa fora do Ato V). Chaves: `herald` (bool: 100 chama o Arauto
  aqui; `field_ash`, `field_forge`, `throne_citadel`), `herald_at` ([x, z], onde ele nasce), `gain_unless` (quest: com ela feita o
  mapa só ganha pela Colheita do Arauto; os campos usam `hx5_champion`, S4).
- `MonsterDef.tribute_altar: Dictionary` — `{}` = não é altar; `{"mother": bool}` (o chefe de campo é altar-mãe, D11).
- `MonsterDef.tribute_arena: Dictionary` — medidor de arena do chefe (Campeão Eterno; §7.1.6).
- Chave de **spawner** `tribute_min` (int 25/50/75; dado em `MapDef`, como `if`/`unless`/`creep_only`, sem mudar `MonsterDef`).
- Flag de fase de chefe `tribute_feed` (§4).

**Estado** (por mapa, em `m["tribute"]`, criado em `load_map` só se `def.tribute` não é vazio; **não é salvo**, D6):

| Campo | Tipo | Faixa | O quê |
|---|---|---|---|
| `level` | float | 0–100 | o medidor |
| `band` | int | 0–4 | último limiar cruzado (0, 25, 50, 75, 100 → 0..4), com histerese (§7.1.3) |
| `altars` | Dictionary | ≤ 6 | id do spawner do altar → `{pos: Vector3, alive: bool, back_at: float, mother: bool}` |
| `alive_altars` | int | 0–6 | contador mantido nos ganchos (o decaimento não procura nada) |
| `mothers` | int | 0–2 | altares-mãe vivos |
| `feeders` | Array[int] | ≤ 2 | ids de chefes vivos com `tribute_feed` (registrados no `spawn_monster`, tirados no `_kill`/`despawn`) |
| `t` | float | 0–`TRIBUTE_TICK_S` | relógio da passada lenta |
| `locked` | bool | — | 100 com o Arauto (ou outro Chefe de Mundo) vivo/avisado |

**7.1.1 Ganchos** (todo custo é **por morte**, não por entidade por tick):
- `WorldSim._kill` → `TributeSystem.on_death(sim, e, killer)` logo depois do `AuraSystem.on_mob_death` (l.2322) **e** no ramo de
  personagem (jogador/bot). Sai na hora se `e.map_id` não tem `m["tribute"]`. Custo: ≤ 6 distâncias (altares) + ≤ 2 (alimentadores).
- `WorldSim.spawn_monster` (ao lado do `CreepSystem.on_node_spawn`, l.283) → altar vira `alive`, `alive_altars += 1`; chefe com
  `tribute_feed` entra em `feeders`.
- `MobSystem.update_spawners` (l.522): logo depois do `WorldState.active`, `if not TributeSystem.spawner_ok(sim, m, sdef): continue`
  (uma comparação de float; spawner sem `tribute_min` = sempre ok).
- `WorldSim.tick` (ao lado do `CreepSystem.tick`, l.652–656): `if m.has("tribute"): TributeSystem.tick(sim, m, mdt)` — faz o
  decaimento, a passada lenta de 1 s (§7.1.3) e os eventos. Fase de perfil `tribute`.

**F-T1 (ganho por morte)**:
`Δ = W(vítima) × k_matador × k_região × k_mãe × k_estágio` e `level = min(TRIBUTE_MAX, level + Δ)` (com `locked`, fica em 100).

| Símbolo | Tipo | Faixa | O quê |
|---|---|---|---|
| `W(vítima)` | float | 0–5 | `TRIBUTE_W[classe]`: **comum 0,5 · bruto 0,75 · elite 1,0** (pelo `stat_role`) · **eco 2,0** (`MonsterDef` com `echo`) · **lacaio 0,25** (0 de XP: lacaio de chefe, cão do altar, e tudo que nasceu de spawner `tribute_min` e não é eco) · **personagem 5,0** (jogador, bot, membro do grupo, sentinela `fighter`) · **0**: altar (o altar drena, F-T3), chefe, invocação de jogador/bot, boneco, NPC sem `fighter` |
| `k_matador` | float | `TRIBUTE_WORLD_BOT_MULT` 0,3 ou 1 | 0,3 se a vítima é monstro e o matador (ou o dono da invocação que matou) é **bot fora do grupo do jogador**; senão 1. Morte de personagem: sempre 1 |
| `k_região` | float | 0,5 ou 1 | `TRIBUTE_ALTAR_REGION_MULT` 0,5 se a morte foi a ≤ `TRIBUTE_ALTAR_REGION_R` (40 m) de um altar **quebrado** que ainda não renasceu; não acumula com dois altares quebrados |
| `k_mãe` | float | 1 ou `TRIBUTE_MOTHER_MULT` 2 | 2 enquanto `mothers > 0` (chefe de campo vivo) |
| `k_estágio` | float | 0 ou 1 | 0 com a quest `gain_unless` feita (campos em S4), exceto Colheita do Arauto |
| `Δ` | float | 0–10 | ganho; máximo = personagem com mãe viva (5 × 2), mínimo 0 |

Alimentar o chefe (`tribute_feed`, §4): lacaio que morre a ≤ `TRIBUTE_FEED_RADIUS` (8 m) do alimentador **mais perto** troca o
`W` dele por `TRIBUTE_FEED_GAIN` (2,0) e vai para o **medidor de arena** do chefe se ele tem um (§7.1.6), senão para o do mapa (com
`k_mãe`). O efeito no chefe (cura, ATK) é por chefe: `TRIBUTE_FEED[<boss_id>] = {heal_pct, atk_pct, atk_max}` (Hargo 3 / 5 / 6).
Colheita do Arauto = o mesmo gancho com raio `TRIBUTE_HERALD_REAP_R` (30 m), **toda** vítima (personagem também), cura 5%.

**Exemplo F-T1** (campo, chefe de campo vivo, nenhum altar quebrado): bot do grupo morre → 5,0 × 1 × 1 × 2 × 1 = **+10**. Lâmina
morta por um bot de fora do grupo, a 30 m de um altar quebrado → 0,5 × 0,3 × 0,5 × 2 = **+0,15**.

**F-T2 (limiares → o que nasce)**. Faixas pelo `level` com histerese: sobe para a faixa `b` quando `level ≥ limiar(b)`, desce quando
`level < limiar(b) − TRIBUTE_HYSTERESIS` (10). Sem `random`: tudo é dado de spawner.

| Limiar | O que acontece | Como (ferramenta) |
|---|---|---|
| **25** | patrulha de campeão: 1 **eco** (F2 elite) + 2 Lâminas de escolta, numa rota de patrulha do campo | spawner `tribute_min: 25`, `count 1`, `escort`, `route` (existentes); eco sorteado de uma lista por spawner `monster_ids` **(?)** (hoje o spawner tem um `monster_id` só: chave nova, sorteio no rng da sim) |
| **50** | 2 matilhas de **3 Cães de Brasa** + aura de facção **`tribute_fervor`** em todo monstro `votive` acordado do mapa | 2 spawners `tribute_min: 50`, `count 3`, `route` passando pelas áreas de caça; `tribute_fervor` = passada de 1 s (§7.1.3) |
| **75** | **eco elite forte** (vida ×1,5, §3.2), 1 por mapa | spawner `tribute_min: 75`, `count 1` |
| **100** | mapa com `herald`: chama o **Arauto** (aviso `TRIBUTE_HERALD_WARN_S` 20 s em `herald_at`) e `level = 0`. Arauto (ou qualquer Chefe de Mundo) já vivo/avisado → `locked`: o medidor fica em 100 e não chama | `WorldBossSystem.summon_to(sim, "herald", map_id, at, warn_s)` (novo, WP-T): hoje `spawn`/`warn` usam o mapa fixo de `WORLD_BOSSES[bid]`. Contrato (revisão R1): guarda `map` e `at` em `st.warn`; `event_map` lê `warn.map` antes do mapa do catálogo (o `TierSystem` mantém o mapa certo rodando nos 20 s de aviso); `spawn` usa `warn.map/at` quando existem; **não** sorteia de novo o relógio de reserva (`bands[bid].left` fica); `blocked` confere o mapa dado. Coberto pelo `_check_tribute_herald` |

- **Nascimento**: `spawner_ok` = `tribute_min` ausente ou `level ≥ tribute_min`. Com o mapa abaixo, o spawner fica calado (o timer
  não anda). O que nasce do Tributo usa `respawn` = `TRIBUTE_SPAWN_RESPAWN_S` (90 s; lido do `Balance` no catálogo).
- **Recolher** (espelha o `unless` do `WorldState.update`, l.59–68): na passada de 1 s, spawner com `tribute_min` e
  `level < tribute_min − TRIBUTE_HYSTERESIS` recolhe os monstros **sem alvo** (`sim.despawn`: sem XP, saque, crédito **nem
  Tributo**); em luta ficam até largar o alvo.
- Mapa sem `herald` (masmorras, raide): o 100 não chama ninguém; o medidor fica em 100 (o 75 e o `tribute_fervor` continuam) até drenar.

**Exemplo F-T2**: o grupo bate 25,2 → no mesmo tick o spawner do campeão é liberado; o timer dele começa em 0 no carregamento, então o
eco nasce no próximo `update_spawners`. Drena para 20 (altar quebrado): o eco em luta fica; se o grupo larga, ele some quando o
medidor estiver < 15.

**F-T3 (dreno e decaimento)**:
- Altar morto (`_kill` de monstro com `tribute_altar`, mãe também): `level = max(0, level − TRIBUTE_ALTAR_DRAIN)` (25); a região
  dele passa a ×0,5 (`k_região`) até `back_at = time + TRIBUTE_ALTAR_RESPAWN_S` (120 s; o `ALTAR_RESPAWN_S` do D8, com o prefixo da
  regra de nomes). Altar recolhido por estágio (`unless`) **não** drena (não morreu).
- Decaimento: `alive_altars == 0` → `level = max(0, level − TRIBUTE_DECAY_PER_S × dt)` (0,5/s = 30/min). Com algum altar vivo: 0.
- Arauto morre → `level = 0` e todo altar vivo do mapa morre junto (sem drenar, já zerou; as regiões ficam ×0,5 até renascerem).

| Símbolo | Tipo | Faixa | O quê |
|---|---|---|---|
| `TRIBUTE_ALTAR_DRAIN` | float | 15–40 | quanto um altar quebrado tira |
| `TRIBUTE_DECAY_PER_S` | float | 0,25–1,0 | decaimento sem altar vivo |
| `dt` | float | tick | tempo do mapa (o mapa longe/congelado não roda: não decai) |
| `level` | float | 0–100 | resultado, preso em [0, 100] |

Exemplo: medidor 60, o grupo quebra os 2 últimos altares vivos em 40 s: 60 − 25 − 25 = 10; sem altar vivo, decai 0,5/s → **0 em 20 s**.
Os altares voltam 120 s depois de cada um: o mapa fica "limpo" ~1,5 min. Leitura: quebrar **todos** é o jeito de zerar o mapa.

**7.1.2 Ritmo (simulação de mesa, (H), alvo do WP-T)**. Premissas: grupo de 4 (jogador + 3 bots do grupo) caçando com **6
abates/min** (corpos com vida ×1,3 e spawners ×0,8; medir no `sim_probe --census`), mistura 70% comum / 20% bruto / 10% elite →
`W` médio = 0,5 × 0,7 + 0,75 × 0,2 + 1,0 × 0,1 = **0,60**; chefe de campo vivo (×2) → **7,2/min** brutos.

| Cenário | Linha do tempo | Resultado |
|---|---|---|
| **Cuidadoso** (0 mortes; quebra o altar mais perto quando passa de 50) | 0 → 25 em 3,5 min; o eco da patrulha morto (+4) → 33 aos 4,5 min; 50 aos **~6,9 min**; quebra 1 altar (−25 → ~27) e caça 2 min a ×0,5 (3,6/min) | oscila **30–60**; 75 só com uma morte e nenhum altar por ~4 min; **100 raro** ✓ |
| **Descuidado** (ignora altares; 2 mortes de bot, aos 7 e 9 min) | 50 aos 6,9 min; matilhas somam ~+2/min (cães = lacaio 0,25 × 2) → 9,2/min; mortes +10 cada; eco forte aos ~8,5 min (+4) | **100 aos ~10,5 min** ✓ (sem as 2 mortes: ~12,5 min) |
| **Acampamento de 5 min** (o pedido do enunciado) | 5 × 7,2 = 36 + patrulha (+4) | **~40** sem quebrar altar; quebrando o altar do acampamento aos 3 min: 21,6 − 25 → 0, depois 2 min a 3,6/min → **~7** |

Bots de fora do grupo no mesmo mapa (k = 0,3; ~4 bots a ~2 abates/min = +1,4/min com mãe viva) somam pouco e **também quebram
altares** (§7.3): o líquido esperado deles é ≈ 0. Se o `sim_probe` mostrar mapa sem jogador subindo sozinho para 100, o primeiro botão
é `TRIBUTE_WORLD_BOT_MULT` (0,3 → 0,15).

**7.1.3 Passada lenta** (a cada `TRIBUTE_TICK_S` = 1 s por mapa): (1) atualiza `band` (histerese) e posta
`Events.post(&"tribute_threshold", map_id, limiar, subiu)` quando muda; (2) recolhe por `tribute_min` (≤ 6 spawners por mapa);
(3) com `band ≥ 2`, renova `tribute_fervor` (`put_buff`, `remaining` = `TRIBUTE_FERVOR_KEEP` 2 s: cai sozinho 2 s depois de o medidor
descer) em todo monstro **acordado** vivo com `faction == "votive"` — é a **única** passada por entidades, 1×/s e só com o medidor
alto; (4) posta `Events.post(&"tribute_changed", map_id, level, band, locked)` se `floor(level)` mudou desde o último (≤ 1/s; o
cruzamento de limiar posta na hora). Nunca `.emit` em `core/`.
`tribute_fervor` (`MOB_AURAS["tribute_fervor"]` serve ao Porta-Estandarte, raio 10 m; o do mapa usa **o mesmo id**, então não soma):
`atk_pct` +15, `aspd_pct` +10 **(H)**.

**7.1.4 Repasses** (os únicos no fim do `world_sim.gd`): `Sim.tribute_of(map_id) -> Dictionary` (só leitura: `level`, `band`,
`locked`, altares com `pos/alive/back_at`; `{}` = mapa sem Tributo) e `Sim.tribute_set(map_id, level)` (só testes/sondas/fotos).
`tribute_of` devolve o `m["tribute"]` **vivo** do mapa (só leitura por contrato, **sem cópia**) e um `{}` constante para mapa sem
Tributo: os bots o leem a cada decisão sem alocar (revisão R9; o HUD também lê, nunca escreve).

**7.1.5 Desempenho (AC-36)**: por tick, mapa com Tributo paga `if m.has("tribute")` + um `if` de decaimento + o contador da passada:
**O(1)**. Por morte: O(altares + alimentadores) ≤ 8 distâncias, sem alocação. Por segundo: a passada do `tribute_fervor` (O(monstros `votive`
acordados), só em `band ≥ 2`) e a de recolher (≤ 6 spawners). Alvo: fase `tribute` ≤ **0,1 ms/tick** de média no `sim_probe --phases
--map=field_forge` com o medidor em 60; 0 alocação no caminho do tick.

**7.1.6 Medidor de arena do chefe** (`MonsterDef.tribute_arena`; estado em `e.tribute_arena: float` na entidade do chefe, zera no
`reset_boss` e morre com ele; não toca no medidor do mapa). Campeão Eterno: `{start: 40, feed: 15, brazier: −25, death: 10}`:
- começa em `TRIBUTE_ARENA_START` (40) quando a luta começa;
- eco (lacaio) morto a ≤ 8 m do Campeão: **+15**; morto dentro de um dos 4 **Braseiros da Aliança** (raio `TRIBUTE_BRAZIER_R` 3 m,
  posições no `boss_hint` do JSON) **com o Campeão a mais de 8 m**: **−25**; nenhum dos dois: 0. **Perto do Campeão vence o
  Braseiro**: o tanque tem de manter o Campeão longe dos Braseiros (é o verbo "escolher onde matar");
- personagem morto na arena: **+10** (`TRIBUTE_ARENA_DEATH`; decidido 2026-11-30: "morrer alimenta");
- teto `TRIBUTE_ARENA_MAX` 100, piso 0. Enquanto > 0, vale o **piso de vida** `hp_floor` (chave do `tribute_arena`,
  `TRIBUTE_ARENA_HP_FLOOR` 0,01): a vida não desce de 1%. **Não** é o `ward` de fase (`MonsterDef.phases[].ward`, `SimEntity.ward_base`
  = fração de dano cortada com lacaio vivo), que não muda (revisão B3).
Exemplo: F2 aos ~35 s, 2 ecos a cada 30 s. Onda 1: um no Braseiro, um perto dele → 40 − 25 + 15 = 30. Onda 2: os dois em Braseiros
→ 30 − 50 → **0**: o piso cai. Um bot morre na F3 → 10: o Campeão volta a segurar 1% até a próxima onda ir para um Braseiro.

**Linha do tempo da luta (revisão B3; confere a janela de 100–160 s do AC5-12 antes da sonda)**. Premissa de calibração: os
`unit_mods` do Campeão são acertados no `boss_probe` para o grupo completo de 4 tirar a vida inteira dele em ~**110 s** de dano puro
(D = H ÷ 110). Eco-lacaio = 0,03 × H (§3.2) ≈ 3,3 s do grupo; com andar até o Braseiro, ~**8 s por onda** de 2.

| Trecho | Conta | Tempo |
|---|---|---|
| F1 (100% → 70%) | 0,30 × 110 | ~33 s |
| Ondas da F2 em diante | a cada 30 s desde 33 s: 33, 63, 93, (123) | 8 s cada |
| Dano que falta de 70% a 1% | 0,69 × 110 | 76 s |
| Medidor (caso típico) | 40 → onda 1 (Braseiro + perto: 30) → onda 2 (2 Braseiros: 0) | zera aos ~75 s, bem antes do 1% |
| **Grupo bom** | 33 + 76 + 3 × 8 | **~133 s** (com a 4ª onda antes do fim: ~141 s) |
| **Pior caso aceito** | uma morte na F3 (+10) com ele em 1%: espera a próxima onda (≤ 30 s) | **~160 s** |
| Nunca usar Braseiro | o medidor nunca zera; `berserk_after` 210 s × `BOSS_BERSERK_MULT` 1,6 | derrota (a falha desenhada) |

Conclusão: a janela de **100–160 s** do AC5-12 fica de pé com ecos leves; se o `boss_probe` mostrar > 160 s, o primeiro botão é
`CHAMPION_ECHO_HP_PCT` (0,03 → 0,02), depois `TRIBUTE_ARENA_START` (40 → 30).

O Lanista usa o mesmo campo com `{start: 0, death: 20, hp_floor: 0, fast_at: 40, fast_gap: 12}`: o desafiado que cai soma +20
(e +10% de ATK, número dele); com o medidor ≥ `fast_at` a recarga do Desafio cai de 20 s para `fast_gap` (12 s). Sem piso: ele
sempre pode cair. Exemplo: duas quedas = 40 → o Desafio passa a 12 s até o fim da luta (o medidor não desce; só o `reset_boss` zera).
`hp_floor: 0` é o padrão de todo chefe que não seja o Campeão.

### 7.2 Altares do Tributo

- **Monstro** (§3.1): parado (`move_speed` 0), facção `votive`, 0 de ataque, sem aggro próprio (fora de `crowd_of`), bruto F2 com vida
  ×2,0 e DEF ×0,5, XP de comum. `MonsterDef.tribute_altar = {"mother": false}`. Cão do altar: jogador a ≤ 10 m → 1 Cão de Brasa
  (0 XP) a cada ~15 s, teto 3 por altar, pelo `boss_summon` com teto que já existe **(?)** (conferir no WP3 se o `boss_summon` vale
  em monstro que não é chefe; senão vira skill `summon` com `MonsterBrain._skill_reach`).
- **Quantos e onde**: 3–5 por campo (`field_ash` 5 em S0–S2 e 3 em S3, os outros 2 com `unless "hx5_foundry"`; `field_forge` 4;
  `throne_citadel` 3; 1–2 por masmorra, em salões marcados). Cada um com 2 Lâminas de guarda (bando do §3.3). Nunca a menos de
  `TRIBUTE_ALTAR_SAFE_R` (30 m) de cristal, chegada de portal ou lugar com NPC (check), para quem chega não nascer dentro de
  uma região ativa.
- **Renascer**: spawner próprio com `respawn` = `TRIBUTE_ALTAR_RESPAWN_S` (120 s). Em S4 os altares dos campos secam (`unless
  "hx5_champion"`): sem altar vivo, o medidor dos campos decai até 0 e fica lá (`k_estágio` = 0), salvo Colheita do Arauto.
- **Altar-mãe** = o chefe de campo (Hargo, Matilheira): `tribute_altar = {"mother": true}`. Vivo: `k_mãe` ×2 no mapa. Morto: drena
  −25 como altar, a região dele fica ×0,5 por 120 s e o ×2 some até ele renascer (`WORLD_BOSS_RESPAWN_S` 600 s, l.2447). Decidido
  2026-11-30: a morte da mãe também drena.
- Crédito de missão: KILL de altar (Q5-03, Q5-13, Q5-R01) conta pelo `MonsterDef.family` `tribute_altar`.

### 7.3 Bots

Números em `Balance.BOT_TRIBUTE_*` (§7.7). Tudo em `BotBrain`, sem estado novo fora de `BotBrain.lead`; leitura por
`Sim.tribute_of` (um dicionário por mapa, sem procura):
- **Altar primeiro**: altar vivo a ≤ `BOT_TRIBUTE_ALTAR_R` (25 m) entra na escolha de alvo com peso × `BOT_TRIBUTE_ALTAR_WEIGHT`
  (3); com `band ≥ 2` o raio sobe para `BOT_TRIBUTE_ALTAR_R_HIGH` (45 m) e o bot à toa **vai** até o altar mais perto. Em grupo: DPS e
  líder quebram, o tanque segura o bando, o curador cura (mesma divisão do nó do Ato IV). Nunca troca chefe por altar.
- **Não alimentar**: com `band ≥ 2`, o bot não puxa um 2º bando estando em luta e o líder (`BotLeaderSystem`) não escolhe área de
  caça a ≤ 40 m de altar vivo sem antes quebrá-lo; com `band ≥ 3`, a vida para recuar/beber poção sobe `BOT_TRIBUTE_SAFE_PCT` (+15
  pontos) — morrer custa +5 a +10.
- **Alimentador**: contra chefe com `tribute_feed`, DPS dão peso × `BOT_TRIBUTE_FEED_WEIGHT` (0,5) a lacaio a ≤ 8 m do chefe (batem nos
  de longe primeiro). Campeão: bot com `pull`/empurrão prefere eco **dentro** de Braseiro **(?)** (posição por `boss_hint`; se ficar
  caro no WP9, sai e o probe mede sem).
- **Fala**: linhas novas no `RosterSystem` (altar quebrado, limiar 75, "o Arauto está vindo"), no ritmo de `ROSTER_CHAT_GAP`.
- Medida: `sim_probe --census` ganha `TRIBUTE` por mapa (média, máximo, minutos ≥ 50, chamadas do Arauto por hora); alvo sem o
  jogador: média < 35 e **0 chamadas do Arauto** por hora só com bots.

### 7.4 Apresentação (`game/`, só lê)

- **Medidor no HUD** (`game/ui/tribute_meter.gd`, só nos mapas com `Sim.tribute_of` não vazio): faixa de bronze sob o minimapa,
  0–100, com 4 marcas (25/50/75/100) e o símbolo do deus (coroa de lâminas quebradas em volta de uma gota). Atualiza no
  `tribute_changed`; no `tribute_threshold` a marca pulsa e sobe uma linha no chat ("O Senhor do Tributo manda um campeão.").
  `locked` = a marca do 100 acesa com a dica "O Arauto já caminha por outra terra". Contraste alto: número ao lado. Check
  `_check_tribute_hud` + foto `-- --autostart=<c> --tribute_shot=<pasta> [--tribute=<n>]` **(?)** (flag nova).
- **Tinta do mundo**: o ambiente do mapa puxa para **cinza de brasa e bronze** com o medidor (saturação −, névoa de cinza +, faíscas
  no ar a partir de 50); **nunca vermelho** (gramática de perigo, D15). Lê o `level` com `lerp` de peso `minf(1.0, delta * k)`.
- **Corpo**: `BuffLooks.LOOKS["tribute_fervor"]` (rachaduras de brasa mais acesas + faíscas no ombro); altar com brasa que cresce com o
  medidor, apagado e rachado quando quebrado (malha `die`). Ícone `status_tribute_fervor.png` (`make_icons.tscn -- --only=status`).
- **Minimapa**: altares vivos (símbolo de bronze) e quebrados (cinza com o anel do tempo até renascer).
- **Barra do chefe** (`BossBar`): linha "Tributo da arena: N" e "Protegido" enquanto o piso `hp_floor` segura (`e.tribute_arena > 0`); os Braseiros em cor fria/
  areia (§4.3).
- **Som** (§10): tambor grave num limiar (um por limiar, sobe de tom), "estalo de bronze" do altar quebrado, corneta distante no
  aviso do Arauto.

### 7.5 Casos de borda (o que acontece)

| Caso | Resultado |
|---|---|
| Morte no hub (`city_concordia`) | Nada: `tribute` vazio no hub (check: nenhum mapa `is_town` tem `tribute`). |
| Duas mortes no mesmo tick passam de 100 | A primeira que chega a 100 chama o Arauto e zera; o resto daquele tick soma a partir de 0. |
| 100 com o Arauto (ou outro Chefe de Mundo) vivo ou avisado | `locked`: fica em 100, não chama. Altar quebrado ainda drena (100 → 75) e o decaimento vale: travar não congela. Quando o chefe some, o 1º mapa em 100 na ordem do `sim.maps` (determinística) chama. |
| Arauto some sem morrer (`WORLD_BOSS_LIFE` 15 min) | O medidor do mapa fica como está; altares continuam. Só a morte dele zera. |
| Arauto chamado pelo relógio (reserva, D12) | Nasce no mapa fixo da entrada `WORLD_BOSSES`; a Colheita dele alimenta aquele mapa. |
| Monstro recolhido (estágio, `tribute_min`, leash, murcha) | Não é morte: 0 de Tributo, 0 de dreno. |
| Invocação de jogador/bot morre (Necromante, pet do Ranger, Legião) | `W` = 0. |
| Personagem é revivido e morre de novo | Conta de novo (cada morte é uma morte). |
| Bot de fora do grupo morre | Peso cheio (5): personagem é sempre `k_matador` = 1. |
| Matador desconhecido (dano no tempo de quem já saiu) | `k_matador` = 1. |
| Lacaio a ≤ 8 m de dois alimentadores | Conta só para o mais perto. |
| Lacaio morre depois do chefe (dano no tempo) | O chefe saiu de `feeders`: vale `W` de lacaio no mapa. |
| Eco perto do Campeão e dentro do Braseiro | Perto do Campeão vence: +15. |
| `reset_boss` do Campeão | `tribute_arena` volta a 40; o medidor do mapa não muda. |
| Jogador sai do mapa / mapa congelado (`TierSystem`) | Estado fica; mapa parado não ganha nem decai; o `thaw` não mexe no Tributo (só nos spawners). |
| Save carregado | Todo medidor volta a 0 (D6). |
| Altar renasce dentro da região de outro altar ainda quebrado | A região do outro segue ×0,5 até o tempo dele. |
| Estágio muda com patrulha do Tributo viva | Regra de §2.4 (fica até morrer ou largar o alvo). |
| Masmorra/raide em 100 | Não chama ninguém; fica em 100 até drenar (o 75 e o `tribute_fervor` continuam). |

### 7.6 Dependências (dos dois lados)

- **Usa**: `WorldSim._kill`/`spawn_monster`/`despawn`/`tick`, `MobSystem.update_spawners` (gancho `spawner_ok`), `WorldState`
  (mesma lógica de recolher do `unless`), `WorldBossSystem` (chamar o Arauto num mapa dado **(?)**, `event_map`, `blocked`),
  `MvpSystem` (prêmio do Arauto, faixa 6), `AuraSystem`/`MOB_AURAS` (id `tribute_fervor`), `SimEntity.put_buff`, `PartySystem` (quem é do
  grupo, para `k_matador`), `BotBrain`/`BotLeaderSystem`, `RosterSystem` (falas), `TierSystem` (mapa congelado não roda), `Events`.
- **É usado por**: §2 (S4 seca altares e liga `gain_unless`), §3.1–3.2 (altar, cães, ecos dos limiares), §4 (`tribute_feed` de Hargo,
  Lanista; arena do Campeão; Colheita do Arauto; raide F4), §5 (Q5-03, Q5-13, Q5-R01 = KILL de altar), §10 (sons), §11 (custo),
  `BossBar` e HUD.
- Documentos a atualizar quando construído: `docs/DESIGN.md` (regra nova), `conteudo.md` (como pôr altar e spawner `tribute_min`
  num mapa), `desempenho.md` (custo), `momentos-do-mundo.md` (Arauto chamado por gatilho), `ato2-horda.md` F4 (aura `tribute_fervor` de mapa),
  `act2-boss-signatures.md` (`tribute_feed`, medidor de arena).

### 7.7 Botões de ajuste (faixas seguras)

| Constante | Padrão | Faixa segura | Mexe em |
|---|---|---|---|
| `TRIBUTE_MAX` | 100 | fixo | escala do medidor (os limiares são frações dele) |
| `TRIBUTE_W` (comum/bruto/elite/lacaio/eco/personagem) | 0,5/0,75/1,0/0,25/2,0/5,0 | comum 0,3–0,8 · personagem 3–8 | ritmo da subida (F-T1); a razão personagem ÷ comum (10) é o "morrer pesa" |
| `TRIBUTE_MOTHER_MULT` | 2,0 | 1,5–3 | valor de matar o chefe de campo |
| `TRIBUTE_WORLD_BOT_MULT` | 0,3 | 0,1–0,5 | quanto os bots do mundo enchem o mapa sozinhos |
| `TRIBUTE_ALTAR_DRAIN` | 25 | 15–40 | quanto vale quebrar um altar |
| `TRIBUTE_ALTAR_REGION_R` / `_REGION_MULT` | 40 m / 0,5 | 25–60 / 0,3–0,8 | o "depois" de quebrar o altar |
| `TRIBUTE_ALTAR_RESPAWN_S` | 120 s | 60–240 | janela de calmaria |
| `TRIBUTE_ALTAR_SAFE_R` | 30 m | 20–50 | folga de cristal/chegada |
| `TRIBUTE_DECAY_PER_S` | 0,5 | 0,25–1,0 | recompensa de quebrar todos |
| `TRIBUTE_HYSTERESIS` | 10 | 5–15 | quanto o limiar "segura" antes de recolher (abaixo de 5 pisca) |
| `TRIBUTE_SPAWN_RESPAWN_S` | 90 s | 60–180 | ritmo das ondas do Tributo |
| `TRIBUTE_TICK_S` / `TRIBUTE_FERVOR_KEEP` | 1 / 2 s | 0,5–2 / 1–4 | resposta e custo da passada lenta |
| `tribute_fervor` (atk/aspd) | +15 / +10 | +10…+25 / 0…+15 | perigo do 50+ |
| `TRIBUTE_FEED_RADIUS` / `_FEED_GAIN` | 8 m / 2,0 | 5–12 / 1–4 | o verbo "matar longe" |
| `TRIBUTE_HERALD_WARN_S` / `_HERALD_REAP_R` | 20 s / 30 m | 10–60 / 20–40 | tempo de preparar / alcance da Colheita |
| `TRIBUTE_ARENA_START` / `_FEED` / `_BRAZIER` / `_DEATH` | 40 / +15 / −25 / +10 | 20–60 / 10–20 / −15…−40 / 0–20 | duração da F3 do Campeão |
| `TRIBUTE_BRAZIER_R` | 3 m | 2–5 | dificuldade de levar o eco ao Braseiro |
| `TRIBUTE_LANISTA_FAST_AT` / `_FAST_GAP` | 40 / 12 s | 20–60 / 8–16 s | quanto as quedas no Desafio aceleram o Lanista |
| `TRIBUTE_ARENA_HP_FLOOR` | 0,01 | 0,005–0,03 | vida em que o Campeão para enquanto o medidor de arena > 0 (chave `hp_floor`) |
| `CHAMPION_ECHO_HP_PCT` / `CHAMPION_ECHO_ATK_PCT` | 0,03 / 0,25 | 0,02–0,05 / 0,15–0,40 | peso dos ecos-lacaio do Campeão (§3.2): quanto do dano do grupo cada onda desvia; tempo da luta (§7.1.6) |
| `TRIBUTE_ARENA_F4_DECAY` | 0 /s | 0–2 /s | freio de segurança do Campeão: na F4 o medidor de arena desce sozinho (0 = desligado; ligar só se o `boss_probe` mostrar luta presa com bots) |
| `BOT_TRIBUTE_ALTAR_R` / `_R_HIGH` / `_WEIGHT` | 25 / 45 m / 3 | 15–40 / 30–60 / 1,5–5 | quanto os bots "pensam" no altar |
| `BOT_TRIBUTE_SAFE_PCT` / `BOT_TRIBUTE_FEED_WEIGHT` | +15 / 0,5 | 0–25 / 0,2–1 | cuidado dos bots com o medidor alto |

### 7.8 Critérios desta seção (entram no §13)

- `_check_tribute`: num mapa de teste com `tribute`, morte de comum soma 0,5 × `k`; de personagem 5 × `k`; com mãe viva ×2; a ≤ 40 m de
  altar quebrado ×0,5; invocação 0; recolhido 0; altar morto −25; sem altar vivo decai 0,5/s; nunca sai de [0, 100]; hub sem `tribute`.
- `_check_tribute_spawns`: spawner `tribute_min: 25` só nasce com o medidor ≥ 25; recolhe o monstro sem alvo abaixo de 15 e não o em
  luta; `tribute_fervor` em todo `votive` acordado com o medidor ≥ 50 e sumido 2 s depois de cair abaixo de 40.
- `_check_tribute_herald`: 100 com `herald` chama o Arauto em `herald_at` e zera; com outro Chefe de Mundo vivo trava em 100; a morte do
  Arauto zera e derruba os altares; masmorra em 100 não chama.
- `_check_tribute_arena`: Campeão começa em 40; eco a ≤ 8 m +15; no Braseiro com ele longe −25; a vida não passa de 1% com o medidor > 0;
  `reset_boss` volta a 40.
- Ritmo **(H)** (WP-T, `tribute_probe` **(?)** com grupo de 4 bots, 20 corridas, `--seed` padrão e 7): cuidadoso chega a 50 em 6–8 min
  e a 100 em < 10% das corridas de 15 min; descuidado (sem altar) chega a 100 em 10–12 min.
- Desempenho: `sim_probe --phases --map=field_forge` com o medidor em 60 ≤ 10 ms/tick; fase `tribute` ≤ 0,1 ms/tick; 0 alocação no
  caminho do tick (contagem de objetos igual antes/depois de 600 ticks).
- Bots: `sim_probe --census` sem o jogador → `TRIBUTE` médio < 35 por campo e 0 Arautos chamados por hora.

## 8. Recompensas e progressão (nível 60) e o fim do jogo

**Aprovada pelo usuário em 2026-11-30** (inclui o campo novo de save `game_end_seen`, mudança de esquema aprovada).

### 8.1 Nível e curva
- `MAX_LEVEL` 55 → **60**; F1 §6.1 (`XP_BANDS += [55, 60]`); Relicária mostra o 60 (**12 moedas**, F10 §6.3).
- Teia 56–60 na **Orla de Bronze** (§6.5); talentos de classe e ascensão **não** mudam (D5: `ASC_MAX_LEVEL` 45).
- Começo rápido **55** (`--preset=55` e botão "Debug" da Criação) → Acampamento da Concórdia, equipamento tier 54 + lendário 55.

### 8.2 Equipamento comum e de ofício (tier 58)
- `gear_pool` do tier 58 cai de monstro de nível 56+ (`LEGENDARY_LEVEL_SLACK` 2, como no Ato IV).
- Joias e capas **"da Concórdia"** por tier × tema (`RecipesCatalog.gear_recipes`), com **Bronze Jurado** / **Brasa de Juramento**;
  os mesmos dois materiais entram em `SKILL_RANK_MATS` da faixa 55–60.

### 8.3 Lendários 60
- Lendário de build 60 (F10 §6.3, índice 11 de `LEGENDARY_LEVELS`) com a **mesma malha do 50** (addon `_a3`) numa 6ª cor,
  **"bronze e cinza"** (`GearCatalog.ACT5_COLORS`: cor = bronze escurecido, destaque = cinza de brasa, brilho = brasa baixa).
  Malhas novas no 60 = pergunta aberta (§15).
- Acessórios lendários 60 (Manto/Medalhão/Anel/Sinete): um passo de `LEG_ACC_STEP` (F-LA §6.4); arte por `item_icons.tscn`.

### 8.4 Chefes, mundo e raide
- **Troféus** (material de receita 60; o uso como material de rank 5 saiu, decisão do usuário 2026-12-03: nenhuma skill de rank chega ao rank 5 no 55+): Bandeira de Hargo · Corrente Partida da Matilheira · Máscara do Lanista · Molde da
  Fundidora · Espada do Campeão · Corneta do Arauto · Coroa Partida (raide).
- **Títulos**: "Campeão dos Campeões" (Campeão Eterno), "Quem Encerrou a Guerra" (1ª vitória na raide), "Quebra-Altares" (Q5-R01 ×10).
- **MVP**: faixa nova para 55–60 (`MVP_BAND_STARTS += 55`, hoje `[1, 10, 20, 30, 40, 50]` → índice 6 = "faixa 6"), com
  **`MVP_COINS += 7` (H)** (lista paralela, hoje `[2, 3, 3, 4, 5, 6]`), e `WORLD_BOSS_ACT_TOPS` `[30, 45, 50, 55]` (§6.1).

### 8.5 O fim do jogo (D14)
- Entregar a Q5-16 (`hx5_epilogue`) abre a tela **"Fim do Jogo"** (mesmo caminho das telas de fim de ato: `MapsCatalog.ACT5_END_QUEST`
  no gancho de entrega do `hud.gd`, variante de `show_act_end`; o `game_end_seen` cobre só a janela fechada no meio): texto do epílogo "A Última Manhã" sobre as cinco bandeiras da
  aliança, depois os **créditos** rolando (lidos de `CREDITS.md`); o botão "Continuar" volta ao jogo no hub.
- Save: campo novo `game_end_seen` (bool, padrão `false`; save antigo sem o campo = `false`). A tela abre sozinha **uma vez** por
  personagem; depois, o menu Esc ganha **"Rever o fim"**.
- Depois do fim o jogo segue: chefes de campo, Arauto, raide, repetíveis e o Tributo continuam (S4).

### 8.6 Regras de borda
- Personagem 60 com XP cheia: a barra fica cheia e a XP extra não acumula (regra de `MAX_LEVEL` de hoje).
- Janela fechada no meio da tela: `game_end_seen` só vira `true` quando os créditos terminam ou o jogador aperta "Continuar"; se a
  janela fechar antes, a tela abre de novo no próximo carregamento.
- `--autostart`/testes: a tela não abre sozinha (só com `--game_end_shot=<png>`).

### 8.7 Critérios desta seção (entram no §13)
- `_check_act5_progression`: `MAX_LEVEL` 60; XP 55–59 = tabela F1 (±10); Relicária oferece o 60 por 12 moedas; preset 55 nasce na
  Concórdia com tier 54.
- `_check_act5_rewards`: toda build tem lendário 60 na cor `ACT5_COLORS`; acessórios 60 em toda `LEG_ACC_BUILDS`; troféus com fonte.
- `_check_game_end`: entregar Q5-16 marca `game_end_seen` só depois do "Continuar"; save sem o campo carrega `false`; segunda entrega
  não abre a tela.

## 9. Constantes de balanceamento (só em `data/balance.gd`)

**Aprovada pelo usuário em 2026-11-30.** A fonte de cada valor é a seção citada; esta lista é o índice para o WP1/WP-T (não duplica
as faixas seguras: os botões do Tributo ficam na §7.7).

| Grupo | Constantes | Valor / fonte |
|---|---|---|
| Progressão (WP1) | `MAX_LEVEL`, `XP_BANDS`, `XP_QUEST_SHARE_BAND[55]`, `LEGENDARY_LEVELS += 60`, `LEG_ACC_STEP` (60), `WEB_GAIN_LATE[60]`, anel da Orla de Bronze, `CARD_TIER_LEVELS += 55`, `SKILL_RANK_MATS` 55–60 | §6.1, §6.3–§6.6 |
| Monstros (WP3) | `VOTIVE_UNIT_MOD` (vida ×1,3, ATK ×1,1), `VOTIVE_SPAWN_MULT` 0,8, `VOTIVE_GRADE_MODS` (Ungido vida ×1,15 / ATK ×1,1), `VOTIVE_ELITE_HP_FLOOR` 2,0 (1,5–3,0), ecos (elite / elite ×1,5) | §3, §6.2 |
| Tributo (WP-T) | `TRIBUTE_*` (pesos, mãe, mundo ×0,3, altar, decaimento, histerese, ondas, `tribute_fervor`, `feed`, Arauto, arena) | §7.7 |
| Bots (WP9) | `BOT_TRIBUTE_*` | §7.3, §7.7 |
| Monstros (WP3/WP8) | `CHAMPION_ECHO_HP_PCT` 0,03 (0,02–0,05), `CHAMPION_ECHO_ATK_PCT` 0,25 (0,15–0,40); `ARENA_BAND_MULT[55]` (Campo de Caça da Guilda, medido) | §3.2, §7.1.6, §1.1 |
| Mundo (WP8) | `MVP_BAND_STARTS += 55`, `MVP_COINS += 7` (H), `WORLD_BOSS_ACT_TOPS` → `[30, 45, 50, 55]`, `WORLD_BOSSES` (Arauto, mapa móvel via `summon_to`, contrato na §7.1 F-T2) | §4, §6.1, §8.4 |
| Recompensas (WP11) | `ACT5_COLORS`, troféus, títulos | §8 |

### 9.1 O que **não** muda
`ASC_MAX_LEVEL` 45 e o orçamento F5; `HYBRID_LATE_LEVELS` `[55]`; as constantes `CREEP_*` do Ato IV; `GBANK_LEGEND_MAX_LEVEL`;
`WORLD_BOSS_EVERY` (o relógio continua de reserva para o Arauto).

## 10. Música, som, vida e arte de carregamento

**Aprovada pelo usuário em 2026-11-30.**

### 10.1 Música (`build_music.py`, CC0 com licença conferida na página, créditos em `CREDITS.md`, `Music.MAP_THEME`)
Temas novos: `concordia` (hub; tenso em S0, calmo de S1 em diante), `ash` (Campos de Cinza), `forge` (Forjas), `citadel` (Cidadela),
`arena` (masmorras do ato), `throne` (raide, a última faixa do jogo) e **`fim`** (tela "Fim do Jogo" e créditos). Por cima continuam
"chefe" e "investida". Check `_check_music` cobre os 7 mapas.

### 10.2 Sons (`build_sfx.py`, volume em `Sfx.VOL` para cada nome; `SYNTH` com semente fixa)
`altar_break` (sino rachado), `tribute_drum` (tambor de guerra distante nos limiares 25/50/75), `tribute_horn` (trompa no 100 e na
chegada do Arauto), `hound_howl`, `forge_hammer` (ambiente das Forjas), `votive_cry` (grito do Votivo ao entrar em luta, por
`MOB_VOICE` com prefixo). Toda assinatura de chefe nova entra em `SIG_WARN`/`SIG_EFFECT` (check existente).

### 10.3 Vida (`MapsCatalog.LIVING_NPCS`, `TOWN_LIVING += city_concordia`, `_check_living_routes`)
Cada tenda de povo da Concórdia tem uma rotina (ferreiro de Kharzun, cozinheira de Semeadura, sentinelas élficas na Linha de Estacas,
cronista de Lumeria, curandeira da Aurora). Em S0 só sentinelas e feridos; o resto chega em S1 (`if`). Os bots do elenco
(`RosterSystem`) ganham falas sobre altar, Tributo alto e o Arauto.

### 10.4 Arte de carregamento (`tools/blender/loading_art.py`)
`ZONES` e `BOSSES` ganham os 7 mapas (`city_concordia`, `field_ash`, `field_forge`, `throne_citadel`, `dg_arena`, `dg_foundry`,
`throne_heart`) e um `.jpg` de cada (check `_check_loading_art`).

### 10.5 Corpo e ícones (`BuffLooks.LOOKS`, `make_icons.tscn -- --only=status`)
`tribute_fervor` (brasa nos ombros), `enfurecido` (vapor escuro curto, nunca vermelho saturado no chão), marca da Caçada, corrente do Arauto;
ícone de status para cada um. Medidor do Tributo no HUD (§7.4) com arte própria.

## 11. Orçamento de desempenho (AC-36: ≤ 10 ms/tick)

**Aprovada pelo usuário em 2026-11-30.**

### 11.1 Ponto de partida
Medido no **WP0 do Ato V** em 2026-12-02, master `894e00a` (Ato IV completo, 59 mapas), sem outro Godot aberto no começo e no fim;
cada medida 2 vezes em sequência (valor = média das duas). Detalhes e logs: `production/qa/perf/act5-wp0-baseline.md`.

- **Sim** (`sim_probe --phases --suite`, 1200 ticks, aquecimento 300): sem congelar mapas (os 59 rodando) **16,2 ms/tick**
  (p95 22,4, pior 31,2; soma `fac872ee` nas duas); como no jogo (`--tiers`, 1 rodando e 58 congelados) **3,2 ms/tick** (p95 5,1,
  pior 9,4-11,2; soma `c0d69f89`). Fases sem congelar: `commands` 8,0, `entities` 4,4, `map_city_aldara` 3,3, `upd_MONSTER` 2,0,
  `index_map` 1,7, `think_bot` 1,6, `apply_MONSTER` 1,4, `think_mob` 1,2, `upd_BOT` 1,0, `creep` 0,03 ms/tick (fases aninhadas: não
  somam). Com `--tiers`: `map_city_aldara` 2,9, `commands` 1,7, `entities` 1,0 ms/tick.
- **Bancada** (`--bench`, 5 cenas, 1600x900, nível 30, tag `act5_wp0`): aldara 77 FPS (p1 35, 1297 draws), field_fight 77 (p1 29,
  tick 5,8 ms, 1420 draws), siege 87 (p1 36), lumeria 143 (p1 56), dungeon 156 (p1 102); GPU 3,4-3,9 ms em todas; memória ~770 MB;
  troca de mapa (montar) 167-438 ms, tela 600-1010 ms.
- Atenção: o `field_fight` caiu de ~110 FPS (2026-11-30, `05a4350`) para ~77 (o tick subiu de ~4,0 para ~5,8 ms; a queda já
  aparecia no `5de1b7f`, 85 FPS). Os ≤ 10 ms/tick do AC-36 valem como no jogo (3,2); sem congelar já passam (16,2), e é o que o
  mundo roda nos primeiros ~70 s depois de entrar (`TIER_DEMOTE_S`). A bancada não tem cena da Semeadura (hub do Ato IV, §11.4).

### 11.2 Orçamento do ato
- `TributeSystem`: O(1) por tick, até 8 contas de distância por morte, uma passada por segundo para o `tribute_fervor` → fase `tribute`
  ≤ **0,1 ms/tick** (§7.8).
- Spawners do Ato V com ×0,8 monstros (`VOTIVE_SPAWN_MULT`) seguram a contagem de entidades abaixo da dos campos do Ato IV.
- Ecos reaproveitam modelos que já estão no jogo (sem malha nova; o `ModelCache` já os conhece).
- `--bench` ganha a cena `concordia` (hub cheio, nível 60).

### 11.3 Regras de construção que seguram o orçamento
- Nada de laço sobre `m["entities"]` por tick no Tributo; o gancho é a morte.
- Mapas do Ato V entram no `TierSystem` como os outros (congelados sem o jogador); o Tributo não descongela mapa.
- Cada `build_<zona>.py` passa pelo `Dress` (lotes por célula) e pelas distâncias de desenho de sempre.

### 11.4 Critérios desta seção (entram no §13)
- `sim_probe --phases --map=field_forge` ≤ 10 ms/tick com o medidor em 60; `--bench=concordia` com FPS ≥ o do hub do Ato IV −10%.

## 12. Pacotes de trabalho

**Aprovada pelo usuário em 2026-11-30.** Regras do Ato IV: **no máximo 2 agentes ao mesmo tempo, 2 processos Godot cada**; Fable só
para Blender; worktree semeado do master, merge 3-way por arquivo, um de cada vez; nada de commit ou push sem o autor mandar.
> **Estado (2026-12-04)**: WP0–WP12 construídos; WP13 feito (suíte, smokes `--preset=55`, sondas, desempenho, export, `DESIGN.md`/README;
> relatório `production/qa/act5-wp13-report.md`); a calibração da raide (AC5-15) segue em andamento.

P ≤ ½ dia, M ~1 dia, G 2+ dias. Todo WP de zona: `/layout-zone` com nota **≥ 8** em ≤ 6 iterações + tour. As mudanças de esquema da
§7 (`MapDef.tribute`, `MonsterDef.tribute_altar`/`tribute_arena`, chaves `tribute_min`/`monster_ids`) e da §8 (`game_end_seen`) já
estão aprovadas; outra mudança de esquema volta para o autor. **A 1ª onda só começa depois do WP13 do Ato IV.**

| WP | O quê | Agente | Depende de | Tam. |
|---|---|---|---|---|
| **WP0** | Linha de base de desempenho (§11.1) no master do dia | performance-analyst | Ato IV WP13 | P |
| WP1 | Teto 60: `MAX_LEVEL`, F1, `XP_BANDS`, `LEGENDARY_LEVELS` 60, `LEG_ACC_STEP`, tier 58, Relicária, **Orla de Bronze**, `WEB_GAIN_LATE[60]`, preset 55, `SKILL_RANK_MATS`, `CARD_TIER_LEVELS` (§6, §9); achar onde mora o `gear_factor` (§15 #4) | class-designer | WP0 | G |
| **WP-T** | **`TributeSystem`** (§7) + gancho no `_kill` + `tribute_min`/`monster_ids` no spawner + `WorldBossSystem.summon_to` + `tribute_arena` + checks `_check_tribute*` + `tribute_probe` + fase `tribute` no `sim_probe`; mapa de teste com 2 altares; apresentação mínima (medidor no HUD, `BuffLooks`) | gameplay-programmer | WP0 | G |
| WP2 | `build_concordia.py` (acampamento sitiado, Linha de Estacas, tendas por estágio) + porta norte no `build_semeadura.py` (JSON comparado antes/depois) | blender-modeler (**Fable**) | — | G |
| WP3 | Monstros 55–60 com **stand-ins** (6 famílias × 2 graus, altar, ecos com `monster_ids`, `VOTIVE_*`, skills, loot, cartas T7) + `band_probe 55–60` | world-builder | WP1, WP-T | G |
| WP4 | `build_ash_fields.py` + `build_bronze_forges.py` (altares, colosso, escória, Portão do Trono) | blender-modeler (**Fable**) | WP2 | G |
| WP5 | Mapas na sim: `maps_catalog` (7 mapas, `tribute: true`, spawners por estágio S0–S4, NPCs, `GATHER`, cristais), `PORTAL_GATES`, cerco S0 + DEFEND | world-builder | WP2/WP4 (JSON), WP3, WP-T | G |
| WP6 | `throne_citadel` (laço) + `dg_arena` + `dg_foundry` (`build_dungeons`) + `throne_heart` (raide) | Fable + world-builder | WP4, WP5 | G |
| WP7 | Modelos: 6 famílias com peças de Ungido, altar, 7 chefes (o Trono que se levanta); ecos = só tinta/brilho — **lista proibida AC5-18** na revisão | blender-modeler (**Fable**) | slot após WP4 | G |
| WP8 | Chefes: fases, assinaturas (+ `tribute_feed`, anel do Desafio), Arauto no `WorldBossSystem` + MVP 55, raide com as três mecânicas; `boss_probe` (40 lutas, 2 sementes, `--bands`, grupo primeiro) | world-builder + systems-designer | WP3, WP-T; arenas WP6 | G |
| WP9 | IA dos bots: altares, medidor alto, Braseiros, Caçada, anel do Desafio, raide (§7.3); `sim_probe --census` (`TRIBUTE`) | ai-programmer | WP-T, WP3, WP8 | M |
| WP10 | Missões Q5-01..Q5-17 + laterais + R01..R03 (`quest_codes.tscn`) + tela **"Fim do Jogo"** + créditos + `docs/roteiro_55_60.md` + aba Roteiro | world-builder (+ narrative-director, writer, ui-programmer na tela) | WP5, WP8 | M |
| WP11 | Recompensas (§8): `ACT5_COLORS`, ícones, receitas 58/60, materiais, troféus, títulos | class-designer (+ Fable só para ícones de conjunto) | WP1, WP10 | M |
| WP12 | Música, sfx, vida, arte de carregamento, `BuffLooks` finais (§10) | sound-designer + world-builder | WP5 | M |
| WP13 | Integração + QA: suíte, smokes 8 classes (`--preset=55`), tours, sondas, perf, export, `DESIGN.md`/README/manual | qa-lead | todos | M |

**Ondas** (2 agentes por vez; o slot de Blender conta como 1): 1. WP0 ∥ WP2 · 2. WP-T ∥ WP2 → WP1 · 3. WP3 ∥ WP4 · 4. WP5 ∥ WP4/WP7 ·
5. WP8 (arena provisória) ∥ WP6 · 6. WP9 ∥ WP7 · 7. WP10 ∥ WP11 · 8. WP12 ∥ WP13.
**Caminho crítico**: WP2 → WP4 → WP5 → WP6 → WP8 → WP10 → WP13; estimativa **~16–20 dias de agente**. Cada WP fecha com `--import` +
suíte 0 falhas + smoke sem `SCRIPT ERROR` + evidência em `production/qa/evidence/ato5/<wp>/`.

## 13. Critérios de aceitação (testáveis)

**Aprovada pelo usuário em 2026-11-30.** Check = `check(...)` em `tools/tests/run_tests.gd` (nomes **propostos**). Evidência =
PNG/registro em `production/qa/evidence/ato5/<wp>/`.

> **Estado (2026-12-04, WP13)**: 26 PASS, 0 FAIL (AC5-15 no limite: mortes do grupo completo 1,8/2,0); AC5-24 coberto por
> `_check_act5_colours`/`_check_island_looks`; limite do check de tempo da sim subido para 57 s (decisão do usuário). Tabela com evidências: `production/qa/act5-wp13-report.md`.

| AC | Critério | Como verificar |
|---|---|---|
| AC5-01 | Teto 60: `MAX_LEVEL` 60, XP 55–59 da F1 (±10), Relicária 60 por 12 moedas, preset 55 na Concórdia | `_check_act5_progression` |
| AC5-02 | Teia 60 e Orla de Bronze dentro de `WEB_GAIN_LATE[60]` | `web_probe -- --level=60`, `_check_web_strength` |
| AC5-03 | Monstros 55–60 só pela F2 × `VOTIVE_*`; todo elite `votive` (ecos inclusive) com vida ≥ `VOTIVE_ELITE_HP_FLOOR` × o comum do mesmo nível; toda família com carta T7 | `_check_act5_mobs`, `_check_cards` |
| AC5-04 | Ganho do Tributo pela F-T1 (pesos, mãe ×2, mundo ×0,3, região ×0,5, lacaio 0,25), limites 0–100, decaimento sem altar | `_check_tribute` |
| AC5-05 | Ondas do Tributo nascem só acima do limiar e são recolhidas abaixo da histerese; `tribute_fervor` no 50 | `_check_tribute_spawns` |
| AC5-06 | 100 chama o Arauto no mapa (campo) e zera; trava com outro vivo; masmorra/raide travam em 100 | `_check_tribute_herald` |
| AC5-07 | Arena do Campeão: 40 no início, +15 / −25 / +10, piso `hp_floor` (1%) com o medidor > 0 (o `ward` de fase não muda), reset volta a 40; ecos-lacaio com vida = `CHAMPION_ECHO_HP_PCT` × a do Campeão e ATK = `CHAMPION_ECHO_ATK_PCT` × o dele | `_check_tribute_arena` |
| AC5-08 | Ritmo: cuidadoso chega a 50 em 6–8 min e a 100 em < 10% das corridas de 15 min; descuidado a 100 em 10–12 min | `tribute_probe` (20 corridas, 2 sementes) |
| AC5-09 | O hub nunca tem Tributo, monstro hostil ou altar, em nenhum estágio | `_check_act5_maps` |
| AC5-10 | Estágios S0–S4 ligam/desligam spawners, NPCs e portais como a §2.3 | `_check_act5_maps` |
| AC5-11 | 4 tipos de lugar por zona e tudo alcançável a pé | `_check_places` |
| AC5-12 | Chefes de grupo: completo de 4 ≥ 95% com 0,3–1 morte; sorteados 65–85%; Campeão 100–160 s | `boss_probe` 40 lutas × 2 sementes |
| AC5-13 | Campo: solo 15–35%, trio 75–100% em 30–150 s | `boss_probe --bands` |
| AC5-14 | Arauto: 5 bots + jogador ≥ 80% em 90–200 s | `boss_probe --boss=herald` |
| AC5-15 | Raide: 5 completos ≥ 80% com ≤ 2 mortes; sorteados 40–65%; 120–180 s (`berserk_after` 225 s, fora da janela) | `boss_probe --party=5` |
| AC5-26 | Nomes e ids: nenhum id novo do Ato V com o prefixo `oath_` nem buff `fervor`; facção/família de carta `votive`; os monstros do Ato I `oath_*` e o grupo de carta `oathsworn` sem mudança; `WORLD_BOSS_ACT_TOPS` = `[30, 45, 50, 55]` e `WorldBossSystem.act_of_boss("herald")` = 5 ≠ `act_of_boss("boss_choir")` = 4 | `_check_act5_mobs`, `_check_tribute_herald` |
| AC5-16 | Missões: toda principal alcançável; KILL de altar com spawners válidos no estágio; códigos Q5 só acrescentados | `_check_act5_quests`, `_check_act5_quest_order`, `_check_quest_codes`, `band_probe` |
| AC5-17 | "Fim do Jogo" abre uma vez, grava `game_end_seen` só no fim; "Rever o fim" no Esc | `_check_game_end` + foto `--game_end_shot` |
| **AC5-18** | **Originalidade**: 0 ocorrências da lista proibida (§0) em dados, textos, nomes de modelo e GDD | grep da lista + revisão de arte do WP7 |
| AC5-19 | Lendários/acessórios 60 em toda build; troféus com fonte | `_check_act5_rewards` |
| AC5-20 | Música e som: 7 temas + `fim`; cada sfx novo em `Sfx.VOL`; toda assinatura em `SIG_WARN` | `_check_music`, checks de som |
| AC5-21 | Arte de carregamento dos 7 mapas | `_check_loading_art` |
| AC5-22 | Desempenho: ≤ 10 ms/tick com medidor 60; fase `tribute` ≤ 0,1 ms; `--bench=concordia` ≥ hub do Ato IV −10% (a bancada não tem cena da Semeadura: comparação no relatório WP13) | `sim_probe --phases`, `--bench` |
| AC5-23 | Bots: sem jogador, `TRIBUTE` médio < 35 por campo e 0 Arautos por hora | `sim_probe --census` |
| AC5-24 | Gramática de cor: todo `SIG_WARN`/aviso novo do Ato V usa uma cor de `FxManager.DANGER*` (ou fria/dourada/roxa da §4.3); nenhum material `glow_*` ou de chão dos 7 mapas com saturação HSV > 0,6 no matiz 345°–15° (vermelho) | `_check_act5_colours` + fotos `--tour` de evidência |
| AC5-25 | Definition of done: `--import` + suíte 0 falhas + smoke das 8 classes com `--preset=55` sem `SCRIPT ERROR` + export | `/test`, exe |

## 14. Riscos

| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| O Ato IV ainda não acabou (WP7–WP13) | certa | atraso | o Ato V só começa depois do WP13 do Ato IV (decisão do autor) |
| Laço do Tributo dispara (morte → onda → morte) | média | alto | freios: altar, decaimento, mundo ×0,3, ondas do Tributo como lacaio, histerese; `tribute_probe` no WP-T antes de qualquer mapa |
| Arauto em mapa móvel precisa de ferramenta nova (`summon_to`) | média | médio | no WP-T; plano B: o Arauto só no lugar fixo do `field_forge` e o 100 adianta o relógio |
| Campeão trava se o grupo (bots) não levar ecos aos Braseiros | média | alto | WP9 ensina os bots; teto de segurança: berserk 210 s e o botão `TRIBUTE_ARENA_F4_DECAY` (§7.7; desligado, liga só se o probe mostrar luta presa) |
| Raide com três mecânicas juntas sobrecarrega o grupo de bots | média | médio | calibrar fase a fase no WP8; a F4 pode cair para duas mecânicas; o berserk (225 s, ×1,6) é a válvula de segurança, depois da janela |
| Slot de Blender é o gargalo (7 mapas + 7 chefes) | alta | médio | stand-ins seguram WP3/WP8/WP9; ecos sem malha nova |
| Tick acima de 10 ms | média | alto | WP0 primeiro; `VOTIVE_SPAWN_MULT` 0,8; Tributo O(mortes) |
| Tema "sangue" puxa para vermelho e copia o visual da inspiração | média | médio | paleta D15, lista proibida AC5-18, revisão de arte no WP7 |
| Feedback "morrer fortalece" frustra jogador solo | média | médio | campos afinados para caçar em dupla/grupo com bots; altares e decaimento dão saída sem grupo |

## 15. Perguntas abertas

1. ~~**Ascensão até 60**~~ **Fechada 2026-12-03 (usuário): SIM** (D5 b). O WP1 escreve a proposta (pontos 46–60, nós novos da teia de
   ascensão, missão?) e ela volta ao usuário antes de construir.
2. ~~**Corcel de Bronze**~~ **Fechada 2026-12-03 (usuário): SIM** (D13 b): montaria da 1ª vitória na raide (modelo no WP7, prêmio no WP11).
3. ~~**Malhas novas** no lendário 60~~ **Fechada 2026-12-03 (usuário): SIM**, visual próprio por build no nível 60 (kit extra, como o
   Ato III; carga grande de Fable no WP7/WP11). Spec: [`ato5-conjuntos-60.md`](ato5-conjuntos-60.md).
4. Onde mora o `gear_factor(L) = (L + 4) ÷ 28` no código (WP1 confirma; o valor do tier 58 depende disso).
5. `riposte` de **monstro** existe ou precisa ser criado (WP3)? (Estreitada em 2026-12-02: o efeito `execute` já existe no caminho
   comum de skill, `world_sim.gd` + `ShadowSystem.execution_mult`; o WP3 só confere com quem lança sendo monstro. O `riposte` é buff de
   jogador, `RiposteSystem`.) Se não der, o Ungido de Lâmina troca de mecânica.
6. ~~O **Eco da Debulhadora** depende do modelo do WP7 do Ato IV.~~ **Fechada 2026-12-02**: `mob_thresher.glb` existe; entra no sorteio (§3.2).
7. Nomes e textos finais (deus, terra, hub, chefes, epílogo) com o narrative-director (a facção já está decidida, #11).
8. ~~Linhas de volta no `ato4-enxame-50-55.md`.~~ **Fechada 2026-12-02**: já escritas (`ato4-enxame-50-55.md` §1.1, linhas 91–93).
9. Cartas: com `CARD_TIER_LEVELS += 55` o monstro nível 55 do `field_ash` dá carta T6 (as do Ato IV não mudam). Aceitar, ou subir o
   lixo do início do `field_ash` para 56? **Fechada 2026-12-03 (usuário): sobe para 56** (toda carta do Ato V é T7).
10. Ritmo do Tributo: a simulação de mesa da §7.1.2 supõe 6 abates/min por grupo de 4; o WP-T troca pela medida do
   `sim_probe --census` (linha nova `KILLS/min` por mapa) antes de afinar os pesos.
11. ~~Nome da facção.~~ **Fechada 2026-12-02 (usuário)**: **"os Votivos"**, token `votive` (§0). Histórico: "Juramentados" saiu por
    colidir com o Ato I; alternativas consideradas e não escolhidas: "os Ofertados", "os Tributários".
12. ~~Hargo na linha principal?~~ **Fechada 2026-12-02 (usuário)**: Hargo é **opcional** (lateral, §5.2); a Q5-06 (Coliseu) exige só
    a Q5-03. Nenhum chefe de trio fica no caminho principal; o "opcional" da §1 vale.
13. **Cor do círculo da Bandeira Faminta (Hargo)**: não é dano nem chão seguro, então nem vermelho-laranja nem frio/areia.
    Recomendado: **aro de bronze tracejado + símbolo da bandeira repetido** (cor da facção, lido pela forma, regra "identidade pela
    FORMA" de `conteudo.md`). Alternativa: roxo (família de controle). Decide o usuário (com o art-director). **Fechada 2026-12-03 (usuário): aro de bronze tracejado + bandeira.**
14. ~~Ato V no Campo de Caça da Guilda?~~ **Fechada 2026-12-02 (usuário, parcial)**: altares, monstros de spawner `tribute_min` e ecos
    ficam fora do sorteio do `ArenaSystem`; Hargo e a Matilheira entram como chefes de campo comuns (sem altar-mãe) (§1.1).
15. **Masmorras, cidadela e raide (revisão do WP6, usuário 2026-12-03)**: arena muda de grau com o estágio, altares da cidadela
    secam em S4, galeria sorteia o eco, Tributo só nos campos e na cidadela (muda o D6). Spec: [`ato5-masmorras-regras.md`](ato5-masmorras-regras.md).
