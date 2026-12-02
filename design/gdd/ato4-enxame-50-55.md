# Ato IV — O Enxame Vivo (50–55) — PLANO

> **Status**: **Aprovado pelo usuário em 2026-11-27** (D1–D15 e §15 nas opções recomendadas; visual 55 = opção a). Nada
> implementado; construção pelas ondas da §12, cada uma com aprovação.
> **Author**: game-designer (Claude) · **Data**: 2026-11-27 · **Base**: master `2faccd2`
> **Decisões do usuário (2026-11-27, vinculantes)**:
> - **Ato IV, níveis 50–55**, uma faixa do tamanho da parte 1 do Ato III. As partes 2–3 do Ato III deixam de ser o próximo passo.
> - Tema = **enxame devorador**: campos vivos, monstros que se adaptam, mente de colmeia, biomassa. É só inspiração temática:
>   **nomes, lore e desenhos nossos** (mesma regra do AC3-18).
> - **Adaptação só por estágio de missão**: nenhuma regra que aprende o dano ou responde à composição do grupo. Cada estágio
>   do `WorldState` liga uma **ninhada** nova (variantes mutadas e mais fortes das mesmas famílias).
> - **Biomassa que se espalha (sistema novo de sim)**: o chão vivo cresce em tempo real a partir de **nós da colmeia**
>   destrutíveis, fortalece o enxame, deixa lentos e drena os outros, e recua quando os nós morrem. Bots aprendem a atacar nós.
> - **Criaturas-sinapse**: emitem o **elo** (aura de facção) que fortalece e coordena o enxame; quando morrem, o enxame
>   em volta fica **ferino** por alguns segundos.
> **GDDs pai/irmãos**: [`ato3-excesso-45-50.md`](ato3-excesso-45-50.md) (formato, F1/F2 estendidas, §8, §11),
> [`ato2-horda.md`](ato2-horda.md) (R4 cenários que crescem, F1, F2, F4 aura), [`act2-boss-signatures.md`](act2-boss-signatures.md)
> (R-A..R-G), [`act2-siege-life.md`](act2-siege-life.md) (hub sob pressão).
> **Seções padrão (8 do GDD) neste formato de ato**: Visão geral = cabeçalho + §1 · Fantasia = §1 · Regras = §2–§5, §7, §8 ·
> Fórmulas = §6 + F-C1/F-C2/F-S1 (§7) · Casos de borda = §2.4, §7.5, §8.5 · Dependências = §1.1, §7.6 · Ajustes = §7.7, §9 ·
> Critérios = §13.

---

## 0. Decisões (para o usuário)

| # | Decisão | Opções | Recomendado | Por quê (uma linha) |
|---|---|---|---|---|
| D1 | Nomes de trabalho | (a) o enxame = **a Grande Fome** (povo) / **o Enxame Vivo** (nome do ato) · a mente = **o Coro Faminto** (nunca "fala", só pressiona) · a terra = **Verdália**, o celeiro do sul · o hub = **Forte Semeadura** · (b) outros do narrative-director | **(a)** como placeholder | Originais e fáceis de dizer em pt-BR; nada que lembre Warhammer. O texto final fica com o narrative-director. |
| D2 | Origem e entrada | (a) **chuva de esporos**: no epílogo do Ato III caem "estrelas verdes" ao sul; portal novo no **portão sul de Lumeria** (nível 50 + `hx3_epilogue`) chega direto no Forte Semeadura · (b) o enxame sobe de baixo da terra, entrada pela Fenda | **(a)** | Liga com o fim do Ato III sem mexer na Fenda. Mesmo padrão do D2 do Ato III (o 1º passo é um lugar seguro com cristal). |
| D3 | Quantos mapas | (a) **`city_semeadura` (hub sitiado) + `field_living` (50–52) + `field_spore` (52–54) + `hive_core` (54–55, chefe principal) + 2 masmorras + sala da raide** · (b) +3ª masmorra (cortável, onda 4) | **(a)**, com (b) só se o Blender e o tick deixarem | O mesmo tamanho da parte 1 do Ato III. O gargalo continua sendo o slot de Blender. |
| D4 | Ninhadas (adaptação por estágio) | (a) **3 ninhadas** (I, II, III) por família: mesma malha base + peças mutadas, um `MonsterDef` por variante, F2 + `mod_ninhada`; o spawner usa `if`/`unless` (já existe em `world_state.gd`) · (b) 2 ninhadas | **(a)** | "O enxame aprendeu" fica visível a cada estágio sem regra nova de sim: só dados e modelo. |
| D5 | Progressão no 55 | (a) **`MAX_LEVEL` 55**, F1/F2 estendidas, teia 51–55 (Orla continua), **tier comum 54**, lendário de build + acessórios 55 (11 moedas), começo rápido 50, **ascensão congelada no 45** · (b) igual, com ascensão até 55 | **(a)** | Precedente do D5 do Ato III: o orçamento F5 está medido e não existe conteúdo de ascensão novo. |
| D6 | Ferino (sinapse morta) | (a) **solta o alvo, vagueia/foge 4 s, −30% ATK, +20% de dano recebido**; não ataca o próprio enxame · (b) igual, e ataca o vizinho do enxame | **(a)** | (b) mexe em `is_hostile_to`, que é a base de tudo. (a) dá a mesma janela de "agora!" com só um debuff. |
| D7 | Biomassa: limites | (a) **nunca dentro do raio do hub/povoado, da água ou do sólido**; grade de 4 m; cresce 1 casa a cada `CREEP_TICK_S` (2 s) até o raio do nó; recua em `CREEP_RECEDE_S` por casa; **não é salva** (renasce dos nós vivos) · (b) é salva | **(a)** | Não precisa de mudança no save. Nó destruído por missão some por `unless` e a biomassa some junto. |
| D8 | Efeito da biomassa | (a) enxame em cima: buff **`biomassa`** (+regen, +15% de velocidade); os outros: debuff **`devorar`** (−20% de velocidade, dreno de 1% da vida máx./s em pulsos de `DOT_PULSE_S`, **parando em 10% da vida**, §15 #3); bots e jogador iguais · (b) só a lentidão | **(a)** | O chão vira um recurso tático: quem luta em cima da biomassa perde, e quebrar o nó primeiro vale a pena. |
| D9 | Chefe principal 55 | (a) **grupo de 4** (o padrão dos chefes de história) · (b) raide de 5 | **(a)** | Mesmo motivo do D8 do Ato III: a raide fica sendo o teste mais difícil. |
| D10 | Raide opcional | (a) **"O Coração do Coro"**: sala própria, abre depois do chefe 55; a raide liga e desliga a biomassa da arena e tem sinapses-pedestal (soak × spread) · (b) sem raide no Ato IV | **(a)** | Usa as duas regras novas na luta mais difícil do ato. |
| D11 | Chefes de mundo | (a) **2 chefes de campo** (um em cada campo), afinados para **trio**, renascem em `WORLD_BOSS_RESPAWN_S`; cada um é um **nó-mãe** (a biomassa do campo inteiro engrossa enquanto ele vive) · (b) 1 só | **(a)** | Segue a faixa "grupo" que já existe e dá um motivo de mundo para matá-los. |
| D15 | **A mente como Chefe de Mundo** (pedido do usuário 2026-11-27) | (a) **o Coro Faminto é o Chefe de Mundo da faixa 50–55** (`MonstersCatalog.WORLD_BOSSES`, relógio do `WorldBossSystem`, aviso no chat, `MvpSystem` com faixa nova 5): ele **se ergue** num lugar fixo, a **Cratera da Queda** na `field_spore` (onde as estrelas verdes caíram), e some em `WORLD_BOSS_LIFE` min "recolhendo-se para o fundo". Luta para **5+ (bots do mundo vêm)**: é **sinapse-mãe** (o elo cobre a arena inteira) e **nó-mãe** (a biomassa da arena cresce rápido), com **3 lobos-sinapse** que nascem em volta: cada lobo morto tira um terço do `ward` e deixa os lacaios ferinos; sem lobos, ele fica exposto. Na história **ele não morre**: o chefe 55 do Ninho mata o **corpo** da colmeia (a Mãe-Ninho) e a mente segue voltando, como conteúdo de fim de jogo · (b) o Coro como chefe principal 55 da história, sem Chefe de Mundo | **(a)** | Usa o sistema de Chefes de Mundo que já existe (só uma entrada nova + `WORLD_BOSS_ACT_TOPS` com o ato 4 + faixa 5 do MVP), junta as duas regras novas na maior luta aberta do ato e explica por que a fome "nunca acaba". |
| D12 | Montaria nova | (a) **sem montaria nova**; a biomassa vale também montado · (b) besouro-montaria como prêmio de MVP | **(a)** | Escopo. O MVP já tem seis montarias novas. |
| D13 | Fim do ato | (a) **tela "Fim do Ato IV"** + epílogo "A Colheita Volta" (Verdália replantada) · (b) só missão | **(a)** | Mesmo padrão de "Fim do Ato II" e "Fim do Ato III — Parte 1". |
| D14 | Paleta | (a) enxame em **osso-esverdeado, âmbar e verde-musgo** (quitina + fungo + coral); **nada de roxo dominante** (roxo é aviso de controle na gramática de cor); biomassa no chão nos **tons do próprio chão** puxados para oliva escuro · (b) outra direção do art-director | **(a)** | Foge da paleta clássica da inspiração e não briga com `FxManager.DANGER*` (regra de `zonas.md`: chão saturado é aviso). |

**Lista proibida (originalidade, AC4-18)**: nenhum nome do Warhammer (tirano, ladrão de genes, gaunt, lictor, zoântropo,
carnifex, norn, biovore, ripper, "hive fleet"); nada de tirano bípede de 4 braços com foices, crista de carapaça em leque,
roxo + osso. As famílias do enxame misturam **inseto + fungo + coral/planta carnívora**: silhuetas baixas, muitas patas, bolsas
de esporo, raízes.

---

## 1. Objetivos e fantasia (50–55)

**Objetivo de produto**: levar `MAX_LEVEL` de 50 a **55** e abrir o Ato IV com um inimigo de identidade oposta às duas anteriores
(a Horda era **aço e clã**, o Excesso era **velocidade e beleza**; o Enxame é **quantidade, fome e terreno**). Este é o primeiro ato
em que **o próprio chão é o inimigo**. Duas regras novas de sim, nada mais: **biomassa** (`CreepSystem`) e **sinapse** (aura +
ferino). Todo o resto usa ferramentas existentes: estágios do `WorldState` com `if`/`unless`, F2, `MOB_AURAS`, fases, `ward`, `summon`,
`barrage` + Hazard v2 (R-A), marca (R-B), canal (R-C), `repeat` (R-D), cobertura (R-E), `mob_pick`, `ShiftSystem`, `SiegeSystem`,
`RoadEventSystem`.

**Fantasia (MDA)**: estética-alvo **Challenge** (ler o terreno: onde lutar, o que quebrar primeiro) e **Fellowship** (o grupo
segura a linha enquanto alguém quebra o nó). A frase-guia é **Discovery/Narrative**: "A fome não tem rosto. Tem campo, tem chão,
e o chão está com fome."
- **50–52, os Campos Vivos**: o celeiro de Verdália virou carne verde. O grupo chega ao Forte Semeadura, o último povoado
  murado, sitiado. Ensina a **regra do nó**: biomassa = luta ruim; quebre o nó e o chão volta a ser terra. Ninhada I.
- **52–54, a Mata de Esporos**: a floresta que o enxame plantou. As **sinapses** aparecem (bandos que se movem juntos) e ensinam
  a **regra da sinapse**: mate o elo e o bando desmancha. Ninhada II ("o enxame aprendeu": couraça, ácido, saltos).
- **54–55, o Ninho**: o interior vivo da colmeia. A Ninhada III junta as duas regras. O chefe 55 fecha o ato; a raide é o teste de 5.
- **SDT**: Autonomia (ordem livre entre as duas masmorras depois do 1º estágio; chefes de mundo opcionais) · Competência (cada
  chefe ensina um verbo: quebrar o nó, matar o elo, sair do chão, dividir, interromper) · Relação (os sitiados do Forte, a
  colheita que volta no epílogo, NPCs que vêm de Lumeria: Irmã Clara manda os Lúcidos).
- **Arco narrativo**: depois da Manhã em Lumeria, "estrelas verdes" caem ao sul (gancho novo no epílogo do Ato III, só texto).
  Os refugiados de Verdália chegam a Lumeria: "o trigo come gente". O Coro Faminto nunca fala. Ele é **ouvido** como um zumbido
  que cresce em cada estágio (música e som, §10). O chefe 55 do Ninho (a **Mãe-Ninho**, o corpo da colmeia) fecha a história,
  mas a mente sobrevive: o **Coro Faminto se ergue** na Cratera da Queda como **Chefe de Mundo** da faixa (D15). O zumbido no
  chat é o aviso de que ele vem.
- **Ritmo** (F1 estendida, §6.1): ~72 min no 50 → ~75 no 54 (curva base). Faixa 50–55 ≈ **6,1 h**, com 50% do XP vindo de missões.

### 1.1 Dependências do ato (dos dois lados)
| Documento / sistema | O que o Ato IV usa | O que o outro lado ganha (linha a escrever lá) |
|---|---|---|
| `ato3-excesso-45-50.md` | `hx3_epilogue`, `city_lumeria`, F1/F2/F10 até 50, formato | §2/§5: portão sul de Lumeria (só abre em L4) + 1 linha de gancho no epílogo ("estrelas verdes ao sul") |
| `ato2-horda.md` F4 (aura de facção) | `MOB_AURAS`, `AuraSystem.mob_aura/on_mob_death` | a aura ganha `feral` no desânimo e a regra do alvo do elo (§7.2) |
| `act2-boss-signatures.md` (R-A..R-G) | círculos, `invert`, marcas, canais, `repeat` | flag nova `on_creep` e forma `creep_all` no R-A (§7.1.6) |
| `act2-siege-life.md` (Cerco Vivo) | `SiegeSystem`, DEFEND | o Forte Semeadura é um cerco de **um trecho só** (Trincheira, só em S0) |
| `momentos-do-mundo.md` / `WorldBossSystem` / `MvpSystem` | relógio, aviso, MVP | o Coro Faminto + faixa MVP 5 (D15) |
| `cartas.md` (`CardSystem`) | faixas de carta | T7 + família `swarm` (`cartas-ato4.md`) |
| `bots-com-memoria.md` (`RosterSystem`) | ritmo de fala | 3 falas novas sobre nó/sinapse (§10.3) |
| `ato3-lendarios-50.md` | malha do 50 (addon `_a3`) | a 5ª cor "quitina e âmbar" no 55 (§8.3) |

**Estendido por** [`ato5-tributo-55-60.md`](ato5-tributo-55-60.md) (Ato V, 55–60, o ato final): o `city_semeadura` ganha uma
**porta norte** para o Acampamento da Concórdia (nível 55 + `hx4_epilogue`, aberta só em S4) e o epílogo `hx4_epilogue` ganha uma
linha de gancho ("os mortos não descansam"); F1/F2/F10 e o `CreepSystem` (molde do `TributeSystem`) seguem de lá.

---

## 2. Zonas

### 2.1 Mapa do mundo
```
 city_lumeria ──(portão sul, NOVO; nível 50 + hx3_epilogue)──> city_semeadura (Forte Semeadura, hub sitiado, 50–55)
                                                                  │ portão leste                 │ portão sul (nível 52 + hx4_wall)
                                                           field_living (50–52)             field_spore (52–54)
                                                             └ dg_brood (51–52)               ├ dg_digest (53–54; hx4_harvest)
                                                                                              ├ Cratera da Queda (Chefe de Mundo: Coro Faminto, D15)
                                                                                              └ Boca do Ninho ─(nível 54 + hx4_spores)─> hive_core (54–55)
                                                                                                                                  └ hive_heart (raide, 55; hx4_mother)
```
O `city_lumeria` ganha uma **porta sul** (no WP2 do Ato IV, sem mexer no resto: o JSON é comparado antes/depois e só pode mudar o
portal novo + `SPAWN_chegada_city_semeadura`). A porta só abre depois da Manhã (L4), o que evita o Festim nas ruas no caminho.

### 2.2 Tabela das zonas
| Mapa | Faixa | Hub / serviços | POIs (60–120 m do centro) | Marco | Leitura de cima |
|---|---|---|---|---|---|
| `city_semeadura`: Forte Semeadura (vale ~240 × 240 m; forte murado no centro, campos queimados em volta) | 50–55 (hub) | **Forte** (muralha circular de pedra e estacas, raio ~30 m): cristal, Comandante Brena (líder, placeholder), ferreiro, alquimista, mercador, Mestre de Skills, quadro de caçadas, Relicária, Intendente das Caçadas, Leiloeiro (cidade de faixa), Lúcidos de Lumeria (S1) | Silos Queimados (N), Moinho Partido (E, portão leste), Trincheira de Fogo (S, portão sul: a linha de tochas que segura a biomassa), Acampamento dos Refugiados (W, chegada de Lumeria) | **Torre do Farol de Fogo** no forte (16 m, braseiro sempre aceso; fora das estradas) | o forte é uma ilha **cinza-pedra** num anel de terra **queimada e escura**; a **Trincheira de Fogo** é uma linha de brasa em arco ao sul; a biomassa começa logo depois dela (D7: nunca dentro do raio do forte) |
| `field_living`: os Campos Vivos (vale) | 50–52 | Granja do Velho Tomé (cabana, sem cristal) | Trigal Carnívoro (W, fileiras de trigo que se mexem), Celeiro Inchado (N, entrada `dg_brood`), Capela da Colheita (E, santuário tomado), Posto dos Ceifeiros (S, acampamento de milícia), Poço de Raiz (centro-N, chefe de campo 1) | **Espantalho gigante** coberto de casulos, num morro | **retalhos de lavoura** (faixas retas de cor do campo) comidos por **manchas de biomassa oliva escura** que crescem a partir dos nós; estradas de terra clara; cerca quebrada |
| `field_spore`: a Mata de Esporos (vale) | 52–54 | Posto Avançado da Trincheira (acampamento, cristal em S2) | Bosque de Talos (W, cogumelos-árvore de 8–12 m, longe das estradas), Recife de Quitina (N, entrada `dg_digest`), **Cratera da Queda** (E, arena do Chefe de Mundo, ~36 m), Ninho Velho (S, chefe de campo 2), **Boca do Ninho** (centro-N, portal para `hive_core`) | **Pilar-esporo**: torre de coral-fungo de 20 m, que solta nuvens de esporos (fx) | **o chão vivo é a regra**, não a exceção: a biomassa cobre ~50% em S0; manchas de **musgo âmbar** e **osso-esverdeado** em tons do próprio chão; a névoa de esporos é só fx, nunca chão saturado |
| `hive_core`: o Ninho (mapa gerado por laço, como `rift_garden`) | 54–55 | Posto da Trincheira na Boca (S3; cristal em S4) | Galeria de Costelas, Lago Digestivo (colide como água, fosco), Câmaras de Ninhada (POI em anel, sem becos acidentais), **Câmara da Mãe** (N, arena do chefe 55), Porta do Coração (`hive_heart`, S4) | **Coração pulsante** visível acima da Câmara da Mãe (visual, sim plana) | paredes de quitina e costela como **muros baixos** (≤ 3 m perto do caminho), chão orgânico em **tons de oliva e osso** (nunca vermelho: §4.3), veias de luz âmbar fracas |
| `dg_brood`: os Túneis da Ninhada (masmorra, `parent_map: field_living`) | 51–52 | — | `layout` com 3 salões + 1 lateral: túnel de raiz, viveiro de ovos, câmara da rainha-ninhada | — | terra escura, casulos nas paredes, poças foscas (`pool_glow: False`) |
| `dg_digest`: as Câmaras de Digestão (masmorra, `parent_map: field_spore`) | 53–54 | — | `layout` em cadeia: estômago, válvulas (portas que abrem com a morte de nós), cisterna de ácido | — | chão em tons de oliva e osso; **ácido = lago fosco que colide**, nunca verde neon |
| `hive_heart`: o Coração do Coro (raide) | 55 | — | arena redonda de ~40 m, 4 pedestais-sinapse | — | piso de quitina fosca; a biomassa da arena liga/desliga (D10) |

As regras de `zonas.md` valem em tudo: vale de ~240 m com borda natural (Semeadura = morros queimados + rio raso a oeste; Campos =
cerca-viva e colinas; Mata = penhascos de coral-fungo; Ninho = paredes de quitina), estradas catmull-rom de 4 m, 3–5 POIs, e os
**4 tipos de lugar** por zona de campo (`_check_places`):

| Zona | Cabana | Acampamento | Santuário | Entrada de masmorra |
|---|---|---|---|---|
| `city_semeadura` (como `city_port`) | Moinho Partido | Acampamento dos Refugiados | Altar da Primeira Semente | — (as masmorras ficam nos campos; o check segue a regra de cidade do `city_port`) |
| `field_living` | Granja do Velho Tomé | Posto dos Ceifeiros | Capela da Colheita | Celeiro Inchado (`dg_brood`) |
| `field_spore` | Cabana do Micólogo | Posto Avançado da Trincheira | Pedra dos Nomes (memorial dos que o enxame levou) | Recife de Quitina (`dg_digest`) |

**Biomassa por mapa (S0, antes das missões)**: `city_semeadura` ~15% (só fora da Trincheira, ao sul) · `field_living` ~30% ·
`field_spore` ~50% · `hive_core` ~70% · masmorras: só em salões marcados (`creep: true` no salão) · `hive_heart`: liga/desliga
(D10). Os números saem do raio dos nós colocados (§7); a porcentagem é o alvo de layout, conferido por check (§13).
**Medido na sim (WP5, 2026-11-28, máscara real da §7.1.2, casas andáveis da grade)**: Forte 8,6% (S0) · Campos 22,2% (S0–S1) e 12,2% (S2–S3) ·
Mata 37,1% (S0–S3) · 0% nos dois campos em S4. Fica abaixo do alvo do Blender (15/30/50) porque a máscara da sim tira também as casas de
sólido (árvores, cercas), de NPC de serviço/lugar e de portal; o `creep_hint` do JSON conta só a borda. O check usa a medida da sim
(`ACT4_CREEP_PCT`); se o autor quiser o alvo cheio, o caminho é raio de nó maior no `build_<zona>.py` (WP2/WP4), não regra nova.

### 2.3 Estágios (WorldState, `quests_completed`): a adaptação por ninhada (D4)
| Estágio | Gatilho | Muda |
|---|---|---|
| S0 Cerco | chegada | Forte trancado; **investida** da Ninhada I pelo sul (Cerco Vivo de **um trecho só**, `MapsCatalog.SIEGE` com o trecho `trincheira`, relógio só com o jogador no mapa; §15 #2) até a Trincheira; nós vivos em todos os campos; `field_living` = Ninhada I; porta sul do forte fechada |
| S1 Muralha | `hx4_wall` | a Trincheira de Fogo é reacesa (fx `if`) e os nós ao sul do forte morrem de vez (`unless`): o hub perde a biomassa; os Lúcidos chegam de Lumeria (NPCs `if`); porta sul abre (`field_spore`); **"o enxame aprendeu"**: a Ninhada II substitui a I no `field_living` (spawners `if`/`unless`) |
| S2 Colheita | `hx4_harvest` (depois de `dg_brood`) | metade dos nós do `field_living` some (`unless`): a biomassa cai à metade; os camponeses voltam a colher (`LIVING_NPCS`, `CarryPose`); cristal no Posto Avançado; `dg_digest` abre |
| S3 Esporos | `hx4_spores` (depois de `dg_digest`) | a Ninhada III aparece na `field_spore`; o Pilar-esporo para de soltar nuvens (fx `unless`); a **Boca do Ninho** abre (`hive_core`); o zumbido fica mais alto (som de ambiente) |
| S4 Silêncio | `hx4_mother` (+ epílogo `hx4_epilogue`) | **A Colheita Volta**: os nós que sobram nos campos secam (a biomassa recua até zerar nos campos; o Ninho continua vivo), trigo verde no `field_living` (lote `tag`), música calma no hub, cristal no Ninho, `hive_heart` abre, tela "Fim do Ato IV". **O Coro Faminto continua aparecendo** como Chefe de Mundo (D15) |

O hub nunca tem monstro hostil nem biomassa, em nenhum estágio (check). A investida de S0 para na Trincheira, fora do forte, como
as rotas do Porto Esperança.

### 2.4 Casos de borda do ato (o que acontece)
| Caso | Resultado |
|---|---|
| Estágio muda com o jogador no mapa e monstros da ninhada velha vivos | Os vivos ficam até morrer, resetar ou voltar pelo `leash`; só o que **nasce** depois segue o estágio novo (o `if`/`unless` do spawner é lido no nascimento, como hoje). Ninhadas misturadas por alguns minutos são aceitas. |
| Estágio tira nós (`unless`) com o nó vivo | **Confirmado no WP5 (2026-11-28)**: o gancho existe. `WorldState.update` (a cada 1 s por mapa) recolhe os monstros de spawner que deixou de valer **se estão sem alvo** (`sim.despawn`: sem XP, saque nem crédito de missão); o `CreepSystem` vê o nó sumido no passo seguinte e a biomassa dele recua em `t_limpo` (F-C1). Nó em luta (com alvo) fica até largar o alvo ou morrer, e aí não renasce. Check `_check_act4_maps` (Campos: S1 → S2 recolhe o nó vivo sem XP e a biomassa limpa em `t_limpo`). A história (S1, S2, S4) não depende do instante: depende de o nó **não voltar**. |
| Nó morto por bot de fora do grupo | Crédito de KILL segue a regra de hoje (`PartySystem.kill_sharers`): só quem divide o abate conta. O jogador não perde nada: os nós renascem em `NODE_RESPAWN_S` (90 s). |
| Missão precisa de nós num estágio que os tira | As contagens usam nós que existem no estágio da missão: Q4-02 (S0, sul do forte), Q4-05 (`field_living`: metade continua em S2+), Q4-12 (`hive_core`, nunca tirados), Q4-R02 (qualquer mapa). Check: cada KILL de nó tem ≥ N spawners de nó válidos no estágio em que a missão é aceita. |
| Nó renasce perto do jogador | Cresce do zero (§7.1.1); longe (> `CREEP_FULL_SPAWN_DIST`) nasce cheio. |
| Coro Faminto em S4 | Os nós do `field_spore` secam em S4, mas o Coro traz o **próprio nó-mãe** (nasce com ele, fase F1): a biomassa da Cratera existe só enquanto ele está de pé e recua quando ele some (`WORLD_BOSS_LIFE`) ou morre. |
| Jogador morre na biomassa | Renasce no cristal (sempre mascarado, §7.1.2). |
| Save carregado no meio do ato | O estágio sai só de `quests_completed`; a biomassa nasce cheia dos nós vivos (D7). Nada a migrar. |
| Jogador sai do Forte durante o cerco de S0 | O relógio do cerco para (regra do `SiegeSystem`: só com o jogador no mapa). |
| Válvula das Câmaras de Digestão (`dg_digest`) | **Construído no WP5 parte 2 (2026-11-28)**: a caixa do `valve_hint` é um colisor com `no_mark`; o spawner do nó do salão tem `opens`; o nó morto liga a marca de mundo `valve_dg_digest_<id>` por `Balance.VALVE_OPEN_S` (90 s = `NODE_RESPAWN_S`) e a passagem abre (colisão refeita em ≤ 1 s). Quando o nó renasce e a marca vence, a válvula fecha de novo; quem estiver dentro do colisor é empurrado para fora. Check `_check_act4_wp6`. |

## 3. Monstros 50–55

Os atributos saem **só da F2** estendida (§6), com o `mod_unidade` **"enxame"** (vida ×0,7, ATK ×1,0, spawners com ×1,5
monstros: o Enxame é **quantidade**) e o `mod_ninhada` (§6: II = vida ×1,15 / ATK ×1,1; III = vida ×1,3 / ATK ×1,2). A facção
`"swarm"` recebe a aura `synapse` (§7) e o buff da biomassa. Os desenhos são nossos (lista proibida no §0). **Silhueta-chave da
facção**: corpo **baixo e largo, muitas patas, bolsas de esporo translúcidas âmbar nas costas, placas de quitina cor de osso
esverdeado com musgo nas juntas**. Ninguém anda ereto como um humano; a única exceção são os Tomados, que são gente.

**Ninhadas (D4)**: cada família tem **I, II e III**. A ninhada nova é a **mesma malha base + peças mutadas** (placas extras,
espinhos, bolsas de ácido, cor da bolsa mais quente), com um `MonsterDef` por variante (id `<família>_b1|b2|b3`). A missão conta
**por família** (campo novo `MonsterDef.family`, decidido no §15 #1; a quest KILL conta por `family`, mesma ideia da base do `ShiftSystem`); a carta é
**por ninhada** (decisão do usuário 2026-12-02, opção P de `cartas-ato4.md`: as 3 ninhadas de uma família formam o grupo de combo; a Ninhada I
fica para sempre na creche do `dg_brood`, `MapsCatalog.ACT4_NURSERY`).
Mecânicas marcadas com **(?)** ainda precisam ter a ferramenta confirmada no WP3; se a ferramenta não existir, a mecânica sai
ou vira pergunta para o usuário.

| Família | Ninhada I (50–52) | Ninhada II (S1+, "aprendeu") | Ninhada III (S3+, "aprendeu de novo") | Papel F2 | Conceito de modelo |
|---|---|---|---|---|---|
| **Roedores** (infantaria) | **Roedor**: bando de 5, mordida rápida (`attack_cooldown` ×0,8) | **Roedor Couraçado**: +DEF (`def` ×1,5), placa nas costas | **Roedor Ácido**: mordida com `dot` de ácido (físico, 4 s); na morte deixa poça (`barrage` R-A `linger` no próprio lugar) **(?)** | comum (o grosso do enxame) | besouro-roedor do tamanho de um cão, seis patas curtas, mandíbula larga **na horizontal**, bolsa âmbar no dorso |
| **Saltadores** | **Saltador**: Salto (clone de `mob_lynx_leap`, `dash` 8 m, `mob_pick: soft`), avisado em linha | **Saltador Enraizante**: o pouso dá `root` 1,2 s em 2 m | **Saltador Duplo**: `repeat` (R-D) de 2 saltos re-mirados | comum (atk ×1,15, vida ×0,8) | grilo-espinho de pernas traseiras enormes, **sem braços**, cabeça de fungo em cúpula |
| **Esporeiros** (à distância) | **Esporeiro**: `kite`; Esporo: projétil com `slow` 25% | **Esporeiro Nebuloso**: Nuvem (`barrage` R-A `linger` 4 s, `slow` 30%) | **Esporeiro Pestilento**: a nuvem também dá `dot` de veneno (mágico) | comum à distância | cogumelo que anda em quatro raízes; o chapéu se abre em leque e solta a nuvem |
| **Couraças** (brutos) | **Couraça**: investida (`dash` 6 m) + `stun` 1 s no 1º alvo | **Couraça Espinhenta**: + `wound` (sangramento) na investida | **Couraça Rolante**: rola (`repeat` de 2 investidas, avisadas em linha) | bruto (vida ×1,6) | besouro-tatu do tamanho de um boi, casco em gomos de osso com musgo, **se enrola em bola** na investida |
| **Tomados** (infestados, só `field_living`) | **Camponês Tomado**: humano lento, golpe de foice; a morte solta 2 Roedores (`summon` de lacaio 0 XP) **(?)** | **Boi Tomado**: bruto, investida | — (os Tomados somem em S2: a colheita volta) | comum / bruto | humano do kit genérico com roupa de lavrador e **fungo-coral saindo dos ombros**; boi = monstro de peças rígidas novo com casulos no lombo |
| **Raízes** (nativas da biomassa) | **Boca-de-Raiz**: parada, só nasce **dentro da biomassa**; `root` 1,5 s + `pull` no mais longe (`mob_pick: far`) | **Boca-de-Raiz Faminta**: + regeneração (`regen`, F3: fogo e veneno cortam) | **Boca-de-Raiz Antiga**: + `boss_summon` de 2 Roedores a cada ~20 s, com teto **(?)** | bruto (vida ×1,6, parada) | flor carnívora que sai do chão: pétalas de quitina, dentes de osso, cabo de raízes |

### 3.1 Sinapses (a mente no campo, D6)
A sinapse emite a aura `synapse` (§7): os aliados do enxame no raio ganham ATK/vel. de ataque e **atacam o alvo dela**. Quando
ela morre, eles ficam **`ferino`** (D6). Ela é sempre **elite**, sempre com escolta e sempre fica **atrás** do bando (`kite`). A
regra de ensino: **mate o elo e o bando desmancha**.

| Monstro | Nív. / ninhada | Papel F2 | Mecânica (ferramenta existente) | Conceito de modelo |
|---|---|---|---|---|
| **Sinapse** | 52, II | elite (vida ×0,8) | aura `synapse` raio 12 m; `kite`; Pulso: `barrage` R-A `ring` no alvo do bando; escolta 4 Roedores + 1 Saltador | **saco de coral translúcido** do tamanho de um homem sobre 3 pernas finas de raiz, com veias de luz âmbar que pulsam no ritmo da aura |
| **Sinapse-Elo** | 53, II/III | elite | raio 16 m; quando outra sinapse a ≤ 30 m morre, **ela puxa o bando órfão** (o ferino dura metade) **(?)** | igual, mais alta, com 2 sacos ligados por um cordão |
| **Grande Sinapse** | 54, III | elite (vida ×1,0) | raio 16 m; **canal** (R-C) "Pulso do Coro" 3 s: se não for quebrado, o bando ganha +30% de ATK por 10 s; se for quebrado, `stun` 2 s nela | 3 sacos em coroa, pernas mais longas |

### 3.2 Nós da colmeia (D7, §7)
| Monstro | Onde | Papel F2 | Mecânica | Conceito de modelo |
|---|---|---|---|---|
| **Nó da Colmeia** | todos os campos, salões marcados | bruto parado (vida ×2,0, DEF ×0,5: feito para cair rápido para quem foca nele), **0 de ataque**, XP de comum | `creep_node` (raio 14–24 m, §7); não persegue; com jogador a ≤ 10 m, cospe 2 Roedores (lacaio de 0 XP) a cada ~15 s, com teto de 4 vivos **(?)** | casulo-coração de 2–3 m, meio enterrado, **raízes em estrela** que saem dele e afundam no chão; pulsa devagar |
| **Nó-Mãe** | 1 por campo (o chefe de campo é o nó-mãe, D11) e o Coro (D15) | — (é do chefe) | raio do mapa inteiro **engrossa** (a biomassa cresce ×2 mais rápido) enquanto ele vive | — |

### 3.3 Ritmo, bandos e materiais
**Ritmo por nível**: 50–51 Semeadura/Campos (Roedor, Saltador, Tomados, Couraça, Nós) · 51–52 Túneis da Ninhada (Roedor, Couraça,
Boca-de-Raiz) · 52–53 Campos em S1 + Mata (Ninhada II inteira, Sinapse, Esporeiro) · 53–54 Câmaras de Digestão (Esporeiro
Nebuloso, Sinapse-Elo, Couraça Espinhenta) · 54–55 Mata em S3 + Ninho (Ninhada III inteira, Grande Sinapse, bandos mistos).
**Bandos**: Sinapse + 4 Roedores + 1 Saltador · Sinapse-Elo + 2 Couraças + 2 Esporeiros · Grande Sinapse + 3 Saltadores Duplos + 2
Esporeiros Pestilentos · 5 Roedores soltos (sem sinapse: "cardume") · Camponês Tomado + Boi Tomado.
**Materiais** (comum / raro; também `SKILL_RANK_MATS`, joias/capas do tier 54 e as receitas 55): **Quitina Viva** / **Glândula de
Sinapse**; troféus dos chefes (§4): Coroa da Rainha-Ninhada, Válvula de Digestão, Coração da Mãe-Ninho, Lobo do Coro. Com isto,
os materiais provisórios de Kharzun do tier 48 também podem ser trocados (pergunta aberta, §15).
**Cartas** (`CardSystem`; lista em `cartas-ato4.md`, opção P): todo monstro com XP > 0 e spawner ganha carta, uma por ninhada (regra do
`_check_cards`). A faixa nova é **T7** em `CARD_TIER_LEVELS = [10, 20, 30, 37, 45, 49]` (o Ato III ficou com a T6, 46-49), com família de carta `swarm`.

## 4. Chefes (grupo primeiro: calibrar em grupo de bots, nunca pela vitória solo)

Regras (as mesmas do Ato III §4): vida/ATK pela F2 estendida (§6) × `unit_mods` **(H)**; 3–4 fases; lacaios 0 XP; berserk 150–240 s;
**uma assinatura** por chefe sobre R-A..R-G (`act2-boss-signatures.md`), medida ligada; 40 lutas, `--seed` padrão e 7;
`intro`/`last_words` placeholder até o narrative-director. O enxame não fala: os chefes "falam" por **som** (zumbido, estalo,
batida). As falas no chat são de NPC (o Comandante ou um Lúcido narra).

**O arco da biomassa nos chefes** (a regra nova ensinada, depois cobrada): o chefe de campo 1 **ensina** (círculos só em quem
está na biomassa) → as masmorras **variam** (biomassa em salões; ilhas) → a Mãe-Ninho **cobra** (o chão vivo inteiro bate) → o Coro
e a raide **misturam** biomassa + sinapse. A regra de "dano só para quem está na biomassa" é **uma condição nova pequena** no
Hazard v2 (R-A: `on_creep: true` = o círculo/pulso só acerta quem está numa casa com biomassa **no impacto**), definida na §7.1.6.

### 4.1 Tabela
| Chefe | Onde / nível | Faixa | Fases (ferramentas existentes) | Assinatura · verbo |
|---|---|---|---|---|
| **A Debulhadora** (Velha Ceifa) | `field_living`, Poço de Raiz, 51, **campo** (nó-mãe, D11) | trio | F1: mandíbula em leque (`cone`), investida (`dash` 8 m, avisada em linha); F2 70%: `summon` 4 Roedores + 1 Nó (`ward` 0,4 enquanto o nó vive); F3 35%: `enrage` + investidas em `repeat` de 2 | **Raiz Que Sobe** · *sair da biomassa*: a cada 26 s (K), círculos de 3 m (R-A `circle`, `on_creep`) caem **só em quem está pisando na biomassa**, avisados 1,6 s; quem está na terra limpa leva 0. Matar o nó da F2 limpa um pedaço da arena |
| **A Avó-Casulo** | `field_spore`, Ninho Velho, 53, **campo** (nó-mãe, D11) | trio | F1: cuspe de ácido no mais longe (`mob_pick: far`, `dot`), Nuvem (R-A `linger`); F2 65%: Eclosão (assinatura); F3 30%: `enrage` + Eclosão com 6 ovos | **Eclosão** · *trocar de alvo*: põe 4 Ovos (lacaios parados, vida ~2% do chefe); depois de 10 s, **cada ovo vivo choca** 1 Couraça da ninhada atual **(?)** (ovo = lacaio com tempo de vida que, no fim, invoca: ferramenta a confirmar; plano B: os ovos são `ward` 0,15 cada e a Eclosão vira `summon` só dos ovos que sobrarem, via contagem) |
| **A Rainha-Ninhada** | `dg_brood`, câmara final, 52 | grupo de 4 | F1: ferrão (`strikes` 2), Postura; F2 65%: o salão vira biomassa (nós de canto, `ward` 0,5 com ≥ 1 vivo); F3 30%: `enrage` | **Ovo Pesado** · *dividir*: marca dourada (R-B `soak`, `power` total 2,0) num jogador `random`; se ≥ 3 dividirem, o ovo quebra limpo; se não, `summon` de 3 Roedores ali (o ovo choca) e o dano cai inteiro em quem ficou |
| **A Válvula-Mor** (o Estômago) | `dg_digest`, cisterna, 54 | grupo de 4 | F1: tentáculo (`pull` no mais longe), ácido (`dot`); F2 60%: **Digerir** = canal (R-C) 4 s a cada 32 s: se terminar, cura 6% e o ácido sobe (`linger` maior); se for quebrado, `vuln` 15% 6 s; F3 30%: Maré Ácida mais rápida + `enrage` | **Maré Ácida** · *ir para a ilha*: o chão da cisterna inunda (R-A `invert`, como a Maré Cheia: só as 4 ilhas de válvula ficam seguras); as ilhas mudam de lugar a cada maré |
| **A Mãe-Ninho** (**chefe principal**) | `hive_core`, Câmara da Mãe, 55 | **grupo de 4** (D9) | F1 100%: golpe de garra (`cone`), Saltadores avisados; F2 70%: `summon` 2 Sinapses (escoltas; `ward` 0,5 com ≥ 1 viva: **mate o elo**); F3 40%: 4 **Nós de Câmara** (nó-mãe) nascem nos cantos e a biomassa enche a sala em **~8–12 s** (F-C1: 4 nós × 4 casas/tick); F4 15%: `enrage` + Pulso mais curto; berserk 210 s | **Pulso do Coração** · *limpar o chão*: a cada 24 s (K), o coração bate. **Toda casa com biomassa** na sala dá dano (`on_creep`, `power` 2,4) e um `pull` de 2 m para o centro, avisado 2 s pelo brilho das veias (cor de dano). Na F3 o grupo precisa **matar os Nós de Câmara** para abrir chão limpo, senão não há onde ficar |
| **O Coro Faminto** (**Chefe de Mundo**, D15) | `field_spore`, Cratera da Queda, 55 | **5+** (bots da faixa vêm, `WorldBossSystem`) | F1 100%: **3 Lobos-Sinapse** (lacaios parados em volta, `ward` 1/3 cada: **com os 3 vivos ele não leva dano**); a biomassa da cratera cresce ×2 (nó-mãe); F2 66%: os lobos voltam + Saltadores Duplos em ondas; F3 33%: os dois, com Uníssono mais curto + `enrage` | **Uníssono Faminto** · *interromper em três lugares*: os 3 lobos abrem **canal (R-C) ao mesmo tempo**, 4 s; cada canal que termina dá +20% de ATK ao enxame da cratera por 15 s (acumula 3×) e um anel de dano em todos a ≤ 30 m; é preciso **3 interrupções** ao mesmo tempo, então o grupo tem de se dividir. Lobo morto = bando dele `ferino` (D6) |
| **O Coração do Coro** (**raide**, D10) | `hive_heart`, 55 | **raide de 5** | F1 100%: Maré Viva (assinatura) + garras; F2 70%: **4 pedestais-sinapse** (lacaios parados, vida ~3,5% cada, `ward` 0,6 com ≥ 1 vivo), cada um com uma aura: Elo (bando +ATK), Casca (chefe −dano), Fome (cura 1%/s do chefe), Eco (Pulso em todos a cada 6 s); F3 40%: marca dupla `soak`/`spread` (R-B, igual ao Brinde Dividido); F4 15%: `enrage`; berserk ×20 aos ~120 s | **Maré Viva** · *mudar de lado*: a biomassa da arena **liga numa metade e desliga na outra** (N/S, depois L/O) a cada 22 s, avisada 2 s: **sobreposição de arena** instantânea (`CreepSystem.set_region`, §7.1.6) + um golpe `creep_all` (`on_creep`) na troca; na F3 vem junto com a marca dupla, então o grupo divide e troca de lado ao mesmo tempo |

Modelos dos chefes (silhuetas nossas, lista proibida do §0): **Debulhadora** = besouro-debulhador do tamanho de uma carroça, mandíbulas
em **pente horizontal**, palha e trigo presos no casco · **Avó-Casulo** = aranha-fungo gorda e lenta, **abdômen de casulos** que pulsam,
sem olhos · **Rainha-Ninhada** = vespa-larva **deitada**, corpo longo de anéis, ferrão de osso na cauda, asas atrofiadas (não voa) ·
**Válvula-Mor** = **anel de músculo** com tentáculos em volta de um poço de ácido: o chefe é o buraco · **Mãe-Ninho** = colina de carne e
quitina com **o coração exposto em cima**, quatro braços-raiz que saem do chão (não é bípede, não tem foices) · **Coro Faminto** = um
**cérebro-coral gigante** meio enterrado na cratera, com três lobos que pulsam fora de ritmo e um zumbido visível (ondas no ar);
nunca levanta · **Coração do Coro** = um coração-flor que se abre em pétalas de quitina, no centro de uma rede de raízes.

### 4.2 Alvos (R8 do Ato II, estendidos)
- **Chefes de grupo** (Rainha-Ninhada, Válvula-Mor, Mãe-Ninho): completo de 4 (Guardião, Sacerdote, Executor, Fogo) ≥ 95% com
  0,3–1 morte; 4 sorteados 65–85%; Mãe-Ninho em 90–150 s.
- **Campo** (Debulhadora, Avó-Casulo): solo 15–35%, trio 75–100% em 30–150 s (`boss_probe --bands`, faixa grupo); renascem em
  `WORLD_BOSS_RESPAWN_S`.
- **Chefe de Mundo** (Coro Faminto): mesma faixa dos Chefes de Mundo de hoje (`momentos-do-mundo.md` §10: o jogador + bots do mundo
  vencem ~80% dentro de `WORLD_BOSS_LIFE`); **sozinho com 4 bots do grupo ≤ 30%** (ele pede o mundo). Prêmio pelo `MvpSystem`,
  **faixa 5 nova** (`MVP_COINS[5]`, `mvp_chest_5`; a Carta de MVP é o núcleo do Coro).
- **Raide** (Coração do Coro): 5 completo (+ Bispo Batalha ou Druida Urso) **75–85%** com 0,5–2 mortes, ~120 s; 5 sorteados 45–65%;
  4 completo ≤ 10%. Ponto de partida **(H)**: a tabela calibrada do Eco (`BOSS_CROWD_RAID` `[1, 1, 1, 2, 8,5, 4,55]`, `unit_mods` do Eco).
  **Lembrete (decisão do usuário 2026-11-23 sobre o Eco)**: se a raide ficar mais difícil que o alvo, o usuário decide se aceita.
- **Bots precisam** (WP9): sair da biomassa quando há aviso `on_creep`, atacar nó/lobo/pedestal na fase certa, dividir-se para 3
  interrupções (o Coro), soak/spread por cor (já fazem).

### 4.3 Gramática de cor (FxManager.DANGER, regra de `conteudo.md`)
- **Dano** = vermelho-laranja: Raiz Que Sobe, Pulso do Coração (as **veias** da biomassa acendem em vermelho-laranja no aviso, não
  o chão inteiro), Maré Ácida, anel do Uníssono, investidas.
- **Seguro** = frio/areia: ilhas da Maré Ácida, a metade desligada da Maré Viva, terra limpa (a terra limpa já é a cor do chão).
- **Dividir** = dourado com pips (Ovo Pesado, marca dupla da raide); **controle/espalhar** = roxo (`pull`, `root`, spread).
- **Canal** (Digerir, Uníssono, Pulso do Coro) = a barra do chefe com "interrompa!" (`BossBar`).

### 4.4 Risco de paleta (para art-director)
O **âmbar** das bolsas e das veias do enxame fica perto do **laranja de dano**. Regra proposta: âmbar só em **corpos e bolsas**
(volumes, nunca plano no chão) e com brilho baixo; **veia de biomassa no chão = ocre-oliva fosco com pulso lento só de valor (decisão do usuário 2026-12-02), e só vira vermelho-laranja no
aviso** (é o aviso). O ácido é **oliva fosco** (`pool_glow: False`), nunca verde neon. A biomassa em si (§7) é tom do próprio chão
puxado para oliva/osso, ±13% como o `floor_tones`: lê como "chão doente", não como aviso.

## 5. Missões

XP por `QuestsCatalog.scale_xp` (40–50% da faixa, **10+ por faixa**). Ids `hx4_*`. Só os tipos que já existem (KILL, COLLECT, TALK,
CRAFT, REACH, **DEFEND** do Cerco Vivo). **"O enxame aprendeu"** é contado sempre pelo mesmo molde: quando um estágio liga uma
ninhada nova, o NPC que entrega a missão do estágio diz o que mudou ("agora eles têm casca", "agora eles pulam duas vezes"), e a
1ª caçada da ninhada nova é uma missão curta de KILL, que serve de apresentação. Matar nó = KILL do id do nó (o nó tem XP de comum, §3.2).

**Linha principal (14)**:
1. **Q4-01** `hx4_arrival` *Estrelas Verdes* — REACH `city_semeadura` + TALK Comandante Brena (S0). Dada pela Irmã Clara em Lumeria depois do
   epílogo do Ato III (o epílogo ganha 1 linha de gancho: "caíram estrelas verdes ao sul").
2. **Q4-02** `hx4_trench` *A Linha de Fogo* — **DEFEND** `city_semeadura` ×2 (repelir 2 levas da investida de S0 na Trincheira) + KILL 3 Nós ao
   sul do forte.
3. **Q4-03** `hx4_wall` *A Muralha Acesa* — COLLECT 6 Quitina Viva + TALK o ferreiro (a Trincheira é reacesa) → **S1**. Brena: "Eles voltaram
   com casca. Aprenderam com o nosso fogo."
4. **Q4-04** `hx4_brood2` *Casca Nova* — KILL 10 Roedores Couraçados no `field_living` (apresenta a Ninhada II).
5. **Q4-05** `hx4_scarecrow` *O Espantalho* — REACH o Espantalho gigante + KILL 6 Nós no `field_living` (ensina a regra do nó longe do hub).
6. **Q4-06** `hx4_brood_open` *O Celeiro Inchado* — TALK o Velho Tomé (entrada; portão de missão da masmorra).
7. **Q4-07** `hx4_harvest` *A Rainha-Ninhada* — KILL Rainha-Ninhada (`dg_brood`) → **S2**.
8. **Q4-08** `hx4_spore` *Para a Mata* — REACH `field_spore` + TALK o Micólogo.
9. **Q4-09** `hx4_synapse` *O Elo* — KILL 3 Sinapses (ensina a regra da sinapse; o texto diz "mate o que fica atrás").
10. **Q4-10** `hx4_digest` *A Válvula-Mor* — KILL Válvula-Mor (`dg_digest`); 9 e 10 em **qualquer ordem** depois de 8 (`prereq_all` no 11).
11. **Q4-11** `hx4_spores` *O Pilar* — KILL 2 Grandes Sinapses junto ao Pilar-esporo + REACH a Boca do Ninho → **S3**. O Micólogo: "Aprenderam
    de novo. Agora sabem pular duas vezes."
12. **Q4-12** `hx4_nest` *Dentro* — REACH `hive_core` + KILL 8 Nós de Câmara / Ninhada III.
13. **Q4-13** `hx4_mother` *A Mãe-Ninho* — KILL Mãe-Ninho → **S4**.
14. **Q4-14** `hx4_epilogue` *A Colheita Volta* — TALK Comandante Brena (o 1º trigo verde) → tela "Fim do Ato IV" (D13). Fala final:
    "O corpo caiu. O zumbido, não." (gancho do Coro, D15).

**Paralelas que crescem** (toda cabana/acampamento abre cadeia, `_check_places`). Cada etapa tem o seu código:

| Código | Id | Cadeia (lugar) | Etapa |
|---|---|---|---|
| **Q4-15** | `hx4_tome_1` | O Velho Tomé (Granja) | achar a família (REACH + TALK nos Silos Queimados) |
| **Q4-16** | `hx4_tome_2` | O Velho Tomé | KILL 6 Camponeses Tomados ("deixe-os descansar") |
| **Q4-17** | `hx4_tome_3` | O Velho Tomé | CRAFT "Semente Limpa" (item de missão; em S2 a granja replanta: lote `tag` de trigo verde) |
| **Q4-18** | `hx4_reapers_1` | Os Ceifeiros (Posto dos Ceifeiros) | KILL 4 Bois Tomados |
| **Q4-19** | `hx4_reapers_2` | Os Ceifeiros | COLLECT 8 Quitina Viva |
| **Q4-20** | `hx4_reapers_3` | Os Ceifeiros | TALK: o posto ganha um ferreiro de campo (NPC `if`) |
| **Q4-21** | `hx4_chapel_1` | A Capela da Colheita (santuário) | KILL 5 Bocas-de-Raiz em volta da capela |
| **Q4-22** | `hx4_chapel_2` | A Capela da Colheita | TALK no altar → **título** "Que Volta a Plantar" |
| **Q4-23** | `hx4_myco_1` | O Micólogo (Cabana do Micólogo) | COLLECT 6 Glândulas de Sinapse |
| **Q4-24** | `hx4_myco_2` | O Micólogo | CRAFT "Fumo de Fungo" (consumível: 30 s em que a biomassa não dá `devorar` em você; receita no alquimista) |
| **Q4-25** | `hx4_myco_3` | O Micólogo | REACH o Bosque de Talos |
| **Q4-26** | `hx4_names_1` | A Pedra dos Nomes (santuário da Mata) | COLLECT 5 Placas de Identificação (drop raro dos Tomados) |
| **Q4-27** | `hx4_names_2` | A Pedra dos Nomes | TALK: os nomes são lidos (lore) |
| **Q4-28** | `hx4_refugees_1` | Os Refugiados (Acampamento dos Refugiados) | escoltar 3 refugiados da Trincheira até o forte (molde das escoltas da Cidade Élfica) |
| **Q4-29** | `hx4_refugees_2` | Os Refugiados | TALK: NPCs novos no hub |
| **Q4-30** | `hx4_thresher` | Chefe de campo (quadro do forte) | KILL A Debulhadora (conta na faixa, não é portão) |
| **Q4-31** | `hx4_cocoon` | Chefe de campo (quadro do forte) | KILL A Avó-Casulo (conta na faixa, não é portão) |
| **Q4-32** | `hx4_choir` | **Chefe de Mundo** (Brena, S4) | *O Zumbido*: participar de 1 vitória sobre o Coro Faminto → moedas de caçada; repetível semanal no quadro, como as missões de MVP; 0 XP de missão (a XP é a do chefe) |
| **Q4-33** | `hx4_heart` | **Raide** (Brena, S4) | KILL Coração do Coro → moedas + título "Mais Forte que a Fome" + troféu (Pétala de Quitina, adereço só visual); 0 XP |
| **Q4-R01** | `hx4_board_*` | Repetíveis do quadro do forte | caçadas geradas ↻: Roedor, Saltador, Esporeiro, Couraça da ninhada atual |
| **Q4-R02** | `hx4_board_nodes` | Repetível | "quebre 8 nós" |
| **Q4-R03** | `hx4_chitin` | Repetível | *Quitina Viva*: COLLECT 10 → moedas e material raro |

**Código de missão no jogo (pedido do usuário 2026-11-27):** todo `QuestDef` ganha um código curto (`Q4-07`), mostrado **na janela
de missões e no rastreador**, para o jogador poder dizer "a Q4-07 travou". O código é um dado do catálogo; o save continua
guardando o `id`. **Já feito para os Atos I–III (2026-11-27, pedido do usuário)**: campo `QuestDef.code`, tabela congelada
`data/catalog/quest_codes.gd` (`QuestCodes.CODES`; repetíveis `Qn-R..`), gerador `tools/tests/quest_codes.tscn` (só acrescenta) e check
`_check_quest_codes`. As missões do Ato IV ganham código pelo mesmo gerador quando entrarem no catálogo; o WP10 confere que a
ordem do catálogo dá os números desta tabela (principais primeiro).

**Contagem**: 14 principais + 15 paralelas (sem raide, Chefe de Mundo nem repetíveis) + 2 chefes de campo = **31 não repetíveis**
na faixa 50–55 (≥ 10 ✓).

**Construído no WP10 (2026-12-01)**: `QuestsCatalog.act4_swarm()` (+ `ACT4_MAIN`, `ACT4_CHAINS`), códigos Q4-01..Q4-33 iguais à tabela
acima (gerador `quest_codes.tscn`), tela "Fim do Ato IV" (`MapsCatalog.ACT4_END_QUEST`, `hud.show_act_end(4)`), `docs/roteiro_50_55.md`
e a faixa "50-55 Semeadura" na aba Roteiro; check `_check_act4_quests`. Ajustes ao que o motor faz hoje:
- **Um objetivo por missão** (`QuestDef`): Q4-02 é só a DEFEND (os 3 nós ao sul do forte ficaram com o Moleiro, Q4-34); Q4-05, Q4-11 e
  Q4-12 são só a KILL (o lugar vai no texto); Q4-01/Q4-08 são REACH com entrega ao NPC (o TALK é a entrega).
- **REACH só em mapa ou `places` do JSON**: a família do Tomé (Q4-15) é TALK com a Anciã Joaquina; o Bosque de Talos (Q4-25) virou o
  acampamento `patrulha_perdida`.
- **Sem tipo de escolta**: Q4-28 = limpar a estrada (KILL 12 Roedores, `family:gnawer`).
- **Sem NPC novo** (posição sai do JSON do Blender): o ferreiro de campo (Q4-20) é a Intendente Socorro; os NPCs novos do hub (Q4-29)
  ficam no texto.
- **Contagens que sobrevivem aos estágios**: Tomados = `family:taken` (Bois no `dg_brood` sempre), Bocas-de-Raiz = `family:root_maw`
  (o Ninho sempre tem). O check exige spawner válido quando a missão abre **e** depois de todos os estágios.
- **Q4-32/Q4-33 de uma vez** (não repetíveis, como a raide do Ato III; o código fica sem R). Q4-R01..R04 = caçadas por família no quadro
  (`hx4_board_*`), Q4-R05 nós, Q4-R06 Quitina; os mapas do Ato IV seguem fora das caçadas geradas (`HUNT_PENDING_MAPS`).
- **Cabanas do WP5 sem cadeia no plano** ganharam uma missão cada: Moleiro (Q4-34), Apicultora (Q4-35), Vigia (Q4-36), Batedora (Q4-37).
- **Passe de XP (2026-12-03, decisão do usuário)**: o nível 53 tinha 3 missões; entraram Q4-38 `hx4_outpost_1` *Pulo Duplo* (Sargenta
  Valéria, KILL 8 `family:leaper`), Q4-39 `hx4_outpost_2` *Casca no Recife* (Valéria, KILL 6 `family:carapace`) e Q4-40 `hx4_scout_2`
  *Notícia da Cratera* (Batedora Neves → Valéria, TALK; a cadeia da Batedora termina nela). Q4-32 passa a ter XP de missão
  (peso 9000, como os chefes de masmorra; a tabela acima dizia 0); Q4-33 (raide) fica em 0: a Porta do Coração pede 55, onde XP não
  conta (como `hx3_echo` no Ato III). O total da faixa não muda: `scale_xp` dá 50% da curva base
  (= 25% da XP exigida, que é `XP_LEVEL_MULT` × a base, como em toda faixa).
- Itens novos: Semente Limpa (`clean_seed_herb`), Fumo de Fungo (`fungus_smoke`, buff `CREEP_SMOKE_BUFF`), Placa de Identificação
  (`taken_id_badge`, `ACT4_ID_BADGE_CHANCE` nos Tomados), Pétala de Quitina (`chitin_petal_scale`, troféu; visual no WP11).

**Investidas**: só em S0 no `city_semeadura` (Ninhada I pelo sul até a Trincheira). **Decidido (§15 #2)**: o Forte entra em
`MapsCatalog.SIEGE` com **um trecho só** (`trincheira`, `pressure` fixo em "Fustigar" 1), relógio do `SiegeSystem` só com o jogador
no mapa; a DEFEND da missão 2 conta as levas repelidas pelo caminho que já existe (`siege_system.gd` l.198). Em S1 o cerco desliga
(`unless "hx4_wall"` na entrada `SIEGE`). Os campos não têm investida; quem faz o
papel de "o mundo empurra" ali é a **biomassa**.

**Construído no WP5 (2026-11-28), resolve o (?) do R10**: `MapsCatalog.SIEGE["city_semeadura"]` com o trecho único `trincheira`
(`quest`/`close_all` = `hx4_wall`), `low_route` = a rota do JSON `cerco_trincheira` (`unless hx4_wall`) e `pressure`
`[{p 0 if hx4_wall}, {p 1}]`: em pressão 1 o `SiegeSystem` só solta levas pela `low_route` (sem assédio nem portão). Levas em
`MapsCatalog.SEMEADURA_RAIDS` (5 Roedores + 2 Saltadores da Ninhada I; +1 Couraça a cada 2ª leva), ritmo em `Balance.SIEGE_MAP.city_semeadura`
(1ª leva 40 s, `every` 120 s × 1,0, tamanho × 1,0) e `RAID_SCALE_TO_MAP.city_semeadura` = 15 (sem passo de força: a Ninhada já é 50).
A DEFEND da Q4-02 é `type DEFEND`, `target_id` `city_semeadura`, `count` 2: conta pelo `QuestSystem.on_defend` de sempre (conferido no
`_check_act4_maps` com uma DEFEND de teste). Lanceiros da Trincheira (`semeadura_t_*`) são `responder`. Nenhuma regra nova de sim.

## 6. Fórmulas

### 6.1 F1 estendida — XP para o próximo nível (50–54)
A fórmula não muda (Ato II F1, a mesma do Ato III §6.1): `level_minutes(L) = 57,25 + XP_MIN_PER_LEVEL_ACT2 × (L − 30)` (0,75);
`xp_base(L) = round10(level_minutes(L) × XP_KILLS_PER_MIN × mob_xp(L) ÷ (1 − XP_QUEST_SHARE))` (3; 0,45), `mob_xp(L) = 6 + 4,5 L`;
a XP exigida no jogo é `xp_base × XP_LEVEL_MULT` (2,0, decisão de 2026-11-24). 0 em `MAX_LEVEL` (55).

| L | minutos | mob_xp | xp_base (curva) | exigida (× 2,0) |
|---|---|---|---|---|
| 49 (confere) | 71,50 | 226,5 | 88 340 (= Ato III ✓) | 176 680 |
| 50 | 72,25 | 231,0 | **91 040** (±10) | 182 080 |
| 51 | 73,00 | 235,5 | 93 770 | 187 540 |
| 52 | 73,75 | 240,0 | 96 550 | 193 100 |
| 53 | 74,50 | 244,5 | 99 360 | 198 720 |
| 54 | 75,25 | 249,0 | 102 200 | 204 400 |

Exemplo: L = 52 → 73,75 × 3 × 240 ÷ 0,55 = 96 545 → **96 550**. A faixa 50–55 dá **368,75 min ≈ 6,1 h** pela curva (45–50 = 5,8 h): o
crescimento continua suave. `XP_BANDS += [50, 55]`, `XP_QUEST_SHARE_BAND[50] = 0,5` (missões dão ~metade da fatia planejada, como no
45–50; o resto vem de caçadas, quadro, nós, chefes de campo e masmorras).

### 6.2 F2 estendida — atributos dos monstros 50–55
A mesma função de hoje (`Balance.horde_stat`, sem teto, `data/balance.gd` l.536–539):
`stat(papel, L) = ANCORA30[papel][stat] × (1 + k × (L − 30)) × mod_unidade × mod_ninhada × horde_late(papel, stat, L)`.
Fatores no 55: HP × **2,625** (`HORDE_K_HP` 0,065), ATK × **2,00** (`HORDE_K_ATK` 0,04). Do 50 para o 55: HP ×1,141, ATK ×1,111.
`ACT3_LATE_45` **continua valendo** no 50+ (o fator de calibragem do 45 não muda; sem chave nova).

| Papel | HP 50 → 55 (sem `ACT3_LATE_45`) | ATK 50 → 55 | DEF 55 |
|---|---|---|---|
| comum | 7 286 → 8 316 | 108 → 120 | 32 |
| bruto | 4 664 → 5 323 | 158 → 176 | 83 |
| elite | 8 280 → 9 450 | 135 → 150 | 87 |
| chefe | 207 000 → **236 250** | 180 → **200** | 79 |

**Modificadores do enxame (no catálogo, números em `Balance`)** **(H)**, calibrados no `band_probe` (WP3):
- `mod_unidade` **"enxame"**: hp ×0,7, atk ×1,0. Os spawners do enxame nascem com ×`SWARM_SPAWN_MULT` (1,5) monstros: a
  ameaça vem do número, não do monstro sozinho. As elites (sinapses) não têm o ×0,7 (já usam o hp da tabela de elite, §3.1).
- `mod_ninhada` (`Balance.BROOD_MODS`): **I** = 1,0 / 1,0 · **II** = hp ×1,15, atk ×1,1 · **III** = hp ×1,3, atk ×1,2. Faixa segura
  1,0–1,5 (check). É o único número que conta "o enxame aprendeu", além da mecânica nova de cada ninhada.

Exemplo (Roedor Couraçado, ninhada II, nível 52): HP = 7 286 × (2,43 ÷ 2,30) × 2,0 (`ACT3_LATE_45` comum) × 0,7 × 1,15 = **12 390**;
ATK = 108 × (1,88 ÷ 1,80) × 1,6 × 1,0 × 1,1 = **199**.
**Poder do jogador 50 → 55** **(H)**: equipamento comum ×1,115 (tier 48 → 54, F10), lendário ×1,093, teia +36 pontos. O monstro sobe
HP ×1,14 / ATK ×1,11, e as **ninhadas II/III somam até ×1,3/×1,2** no fim da faixa. Por isso o 54–55 **fica de propósito um pouco mais
duro** que o 50–52: é a pressão da adaptação. O alvo do `band_probe` (AC4-07) mede isso por ninhada.

### 6.3 F10 estendida — equipamento 54 e 55
`gear_factor(L) = (L + 4) ÷ 28` → 54: **2,071** (tier comum novo; `COMMON_TIER_LEVELS += 54`; nome de trabalho "de Quitina-Ferro",
cor própria em `COMMON_TIER_TINT`, raridade épica, só gerado) · 55: **2,107** (× `LEGENDARY_MULT` 1,2 = **2,529**). Lendário 55 =
índice **10** de `LEGENDARY_LEVELS`, preço **11 moedas** (i + 1). Bônus de conjunto: `i_ef = min(i,5) + 0,5 × max(0, i − 5)` = **7,5** →
4 peças **50%** de dano de skill (série 46/48 → 50); o resto da série das 5 peças segue a regra do `GearCatalog` com i = 10
(conferido no WP1; check `_check_act2_gear` estendido). Ápice e híbridos do 55: **não** (precedente do D6 do Ato III).

### 6.4 F-LA estendida — acessórios lendários 55
O mesmo passo constante do Ato III: `v55 = v50 + (v50 − v45)`, limitado pelos tetos (`CRIT_DMG_CAP` 40, `DOT_PCT_CAP` 60,
`CC_RESIST_CAP` 50, `MP_COST_CAP` 30, `SUMMON_TIME_CAP` 60). Ex.: atk_pct 2,5/3,0 → **3,5**; aspd_pct 4,0/5,0 → **6,0**; crit_dmg_pct
8,0/9,5 → **11,0**; threat_pct 20/25 → **30**; cc_resist_pct 20/25 → **30**. Conferir a F-LA1 (`G_acc ≤ 0,08`) no `web_probe --level=55`.

### 6.5 Teia 51–55
`MASTERY_POINTS_PER_LEVEL` 7 + `MASTERY_BONUS_LEVELS += 55` → 348 (50) + 35 + 1 = **384 no 55**. Os 36 pontos vão para a **Orla
Funda**, um 2º anel por fora da Orla (mesma construção do `tree_catalog._outer_web`, `WEB_RIM_CELLS` 3 casas por setor de build + 2 no
Geral), com nível exigido 51 (perto) a 54 (longe). Faixa nova **(H)**: `WEB_GAIN_LATE[55] = {atk [1,45, 1,85], hp [1,14, 1,46], build
[1,35, 3,2]}`; Elementalista `[1,35, 3,4]`. Medida no `web_probe --level=55` (AC4-13).

### 6.6 Ninhada e missão (contagem)
`conta(quest KILL alvo F, morto m) = (m.family == F)`: a ninhada não muda a família, então "mate 10 Roedores" conta I, II e III.
O `band_probe` também conta por família (a carta é por ninhada, `cartas-ato4.md` opção P). A quest de apresentação de ninhada (ex.: Q4-04) mira a **variante** (`roedor_b2`). **Decidido (§15 #1)**: campo novo `MonsterDef.family` (String; vazio = o próprio id), lido por `QuestSystem` (KILL com `target_id` de família = `family:<nome>`) e `band_probe`.

## 7. Biomassa e sinapse (regras novas)

Duas regras novas de sim, as duas em `core/sim/systems/` como funções estáticas `f(sim, ...)`, sem estado próprio fora do mapa.
Números só em `Balance` (§9). **(H)** = hipótese, calibrada no WP-C/WP9.

### 7.1 `CreepSystem` — a biomassa (D7, D8)

**Estado** (por mapa, em `m["creep"]`, criado em `load_map` só se o mapa tem algum spawner de nó; mapa sem nó não paga nada):

| Campo | Tipo | O quê |
|---|---|---|
| `cell` | float | lado da casa = `CREEP_CELL` (4 m) |
| `ox`, `oz`, `w`, `h` | float/int | canto e tamanho da grade (limites do mapa ÷ `cell`; zona de 240 m → 60 × 60 = 3 600 casas) |
| `mask` | `PackedByteArray` | 1 = a casa pode ter biomassa (feita uma vez, §7.1.2) |
| `cover` | `PackedByteArray` | quantos nós cobrem a casa agora (0 = chão limpo; teto 255) |
| `nodes` | Dictionary | id do nó → `{cells: PackedInt32Array, grown: int, alive: bool, mother: bool}` |
| `dirty` | bool | algo mudou desde o último `creep_changed` |

**7.1.1 Crescer e recuar (cursor por nó)**. Quando um nó nasce, o sistema monta **uma vez** a lista `cells` das casas com
`mask = 1` dentro do raio dele (`MonsterDef.creep_node.radius`), **em ordem de distância** ao nó (empate: índice da casa, para
ser determinístico). O nó guarda um cursor `grown`: as casas `cells[0 .. grown)` são dele (cada uma soma 1 no `cover`).
- A cada `CREEP_TICK_S` (2 s): nó **vivo** → `grown += CREEP_GROW_CELLS` (× `CREEP_MOTHER_MULT` se é nó-mãe ou se há nó-mãe vivo
  no mapa), até `cells.size()`; nó **morto** → `grown -= CREEP_RECEDE_CELLS` (as mais longe saem primeiro) até 0, e aí o registro
  some. Cada casa que entra/sai só mexe no seu byte de `cover`: **sem alocação por tick** (regra de `desempenho.md`).
- A biomassa existe numa casa enquanto `cover > 0`: dois nós que se cruzam não somam efeito, e a casa só limpa quando o último
  nó que a cobria recuou.
- **Começo cheio**: no `load_map` (e quando um nó renasce do spawner com o jogador longe, a mais de `CREEP_FULL_SPAWN_DIST` 40 m),
  o cursor já nasce em `cells.size()`. O mundo carrega com a biomassa estabelecida; só nó que renasce **à vista** cresce do zero.
- Mapa sem o jogador: o tick do mapa já roda a cada `AWAY_MAP_EVERY` (4) ticks; o crescimento usa o tempo acumulado, então a
  velocidade é a mesma.

**F-C1 (crescimento)**: `n_casas(r) ≈ π r² ÷ CREEP_CELL²`; `t_cheio(r) = ceil(n_casas ÷ (CREEP_GROW_CELLS × k_mãe)) × CREEP_TICK_S`;
`t_limpo(r) = ceil(n_casas ÷ CREEP_RECEDE_CELLS) × CREEP_TICK_S`.
Variáveis: `r` raio do nó (14–24 m), `CREEP_CELL` 4 m, `CREEP_GROW_CELLS` 2, `CREEP_RECEDE_CELLS` 4, `k_mãe` 1 ou 2, `CREEP_TICK_S` 2 s.
Exemplo: nó de 20 m → 1 257 m² ÷ 16 = **79 casas** (menos as mascaradas) → cheio em ceil(79 ÷ 2) × 2 = **80 s** (40 s com nó-mãe);
depois de morto, limpo em ceil(79 ÷ 4) × 2 = **40 s**. Faixa esperada: cheio 50–150 s, limpo 25–75 s. Leitura de jogo: matar o nó
"devolve" o chão em menos de um minuto, e um nó esquecido volta a cobrir a área em pouco mais de um minuto.

**7.1.2 Máscara (onde NUNCA há biomassa)**, montada uma vez por mapa, logo depois de `MapGeometry.build_collider_grid`:
- casa cujo centro é **sólido** ou **água** (mesmas perguntas que o andar usa; ponte = andável, então ponte pode ter biomassa);
- dentro de `town_radius + CREEP_TOWN_MARGIN` (8 m) de povoado murado ou de `is_town` (o Forte Semeadura **nunca** tem biomassa
  dentro do muro, mesmo em S0);
- a `CREEP_SAFE_R` (10 m) de **cristal**, **chegada de portal** e **ponto seguro** (`SiegeSystem.safe_points`): quem chega nunca nasce
  em cima de biomassa;
- a ≤ `CREEP_SAFE_R` de NPC de serviço e de lugar (`PLACES`) com NPC.
Estrada **não** é mascarada: o enxame come a estrada (é a imagem do ato).

**7.1.3 Efeito em quem está em cima** (D8). A cada `CREEP_EFFECT_S` (0,5 s = `DOT_PULSE_S`), para cada entidade **acordada** viva do
mapa: uma conta de casa (`floori((x − ox) ÷ cell)`, sem procura) e um `if cover > 0`.
- **Enxame** (`monster_def.faction == "swarm"`): buff **`biomassa`** (`regen_pct` `CREEP_SWARM_REGEN_PCT` 1%/s da vida máx. em
  pulsos, `speed_pct` +15), `remaining` = `CREEP_STATUS_KEEP` (1,0 s): renova enquanto está em cima, cai 1 s depois de sair.
- **Personagens** (jogador e bots, montados ou não), **invocações** e **sentinelas** (`fighter`): debuff **`devorar`**
  (`speed_pct` −20, dreno `CREEP_DRAIN_PCT` 1% da vida máx. por segundo em pulsos), mesmo `remaining`. O dreno **não mata**: para
  em `CREEP_DRAIN_FLOOR` (10% da vida) — a biomassa empurra, quem mata é o enxame **(H)**. Não é esquivável nem bloqueável
  (não é golpe); `cc_resist_pct` **não** corta a lentidão (é chão, não controle).
- **Outros monstros** (fora do enxame, bonecos de treino, NPC sem `fighter`): nada.
- Os dois usam `put_buff`/`put_debuff` (renova pelo id, não soma) e entram em `BuffLooks.LOOKS`.
- **Fumo de Fungo** (consumível da Q4-24, receita no alquimista): buff `fumo_de_fungo` por `CREEP_SMOKE_S` (30 s). Com ele o
  `CreepSystem` **não aplica `devorar`** nessa entidade (nem lentidão nem dreno); os golpes `on_creep` de chefe **continuam** valendo
  (o fumo protege do chão, não da assinatura). Bots não usam (só o jogador; poção de bolsa comum).

**F-C2 (custo de ficar em cima)**: `perda_por_s = CREEP_DRAIN_PCT × vida_máx` até `CREEP_DRAIN_FLOOR`. Exemplo: bot de 18 000 de
vida perde 180/s; da vida cheia até o piso de 10% (perde 90% da vida) leva **90 s** parado sem cura. Com a lentidão de 20% e o enxame +15% mais rápido
e regenerando 1%/s, lutar em cima da biomassa é ruim mas não é morte certa: o certo é puxar o bando para fora ou quebrar o nó.

**7.1.4 Nó da colmeia** (`MonsterDef.creep_node = {radius, mother}`, mudança de esquema aprovada no D7): monstro parado
(`move_speed` 0), facção `swarm`, 0 de ataque, sem aggro próprio (não entra em `crowd_of`). O nó entra em `m["creep"].nodes` ao
nascer e vira `alive = false` no `_kill` (gancho ao lado do `AuraSystem.on_mob_death`). Os lacaios que ele cospe (§3.2 **(?)**)
usam `boss_summon` com teto, sem regra nova. Nó tirado por estágio (`unless` no spawner) simplesmente não nasce: a biomassa dele
nunca aparece (com o começo cheio, quem volta ao mapa já o vê limpo).

**7.1.5 Eventos**: `Events.post(&"creep_changed", map_id)` no máximo 1 vez por `CREEP_TICK_S` por mapa e só com `dirty`
(nunca `.emit` em `core/`). `Sim.creep_at(map_id, pos) -> bool` e `Sim.creep_grid(map_id) -> Dictionary` (só leitura, para a
apresentação e os testes): os dois únicos repasses novos no fim do `world_sim.gd`.

**7.1.6 Perigo `on_creep`, golpe `creep_all` e sobreposição de arena** (o que os chefes da §4 usam):
- **`on_creep: true`** num perigo do Hazard v2 (R-A): o aviso é desenhado como sempre (círculo/anel/forma), e **no instante do
  impacto** o dano só vale para alvo cuja casa tem biomassa (`Sim.creep_at`). Sair da biomassa durante o aviso salva: é o verbo
  (Raiz Que Sobe). Não esquivável pela AGI (regra das zonas avisadas).
- **Forma `creep_all`** (nova no R-A): sem círculo; no impacto acerta **todo alvo em casa com biomassa** dentro de `radius` do dono
  (0 = mapa inteiro). Aviso = as veias do plano de biomassa acendem na cor de dano por `warn` s (a apresentação lê o perigo vivo
  do mapa; `BossSigView`). Usado no Pulso do Coração e na troca da Maré Viva.
- **Sobreposição de arena** (`CreepSystem.set_region(sim, map_id, center, radius, half, mode)`): terceiro byte por casa, `force`
  (0 = normal, 1 = biomassa forçada, 2 = limpa forçada); biomassa efetiva = `force == 1` ou (`force == 0` e `cover > 0`).
  `half` = `""` (disco inteiro) ou `"N"|"S"|"E"|"W"` (meio disco). **Instantâneo**: marca `dirty` e posta `creep_changed` na hora
  (fora do ritmo de `CREEP_TICK_S`). A máscara (§7.1.2) continua valendo. Quem chama: fase ou assinatura de chefe; `reset_boss`,
  morte do chefe e o fim da luta zeram o `force` da arena. Custo: uma passada nas casas do disco (≤ ~80 para 40 m), só na troca.
- A Maré Viva = a cada 22 s, aviso de 2 s com a metade que **vai ligar** desenhada na cor de dano; na troca, `set_region` liga
  essa metade e limpa a outra, e um `creep_all` (`power` da §4.1, **(K)**) acerta quem ficou na metade que ligou.

**7.1.7 Monstro que só nasce na biomassa** (Boca-de-Raiz): chave de spawner `creep_only: true` (dado do spawner em `MapDef`, sem
mudança de esquema do `MonsterDef`). O spawner sorteia o ponto como hoje e só aceita casa com biomassa efetiva; até
`CREEP_SPAWN_TRIES` (6) tentativas, senão espera e tenta de novo no próximo `CREEP_TICK_S`. Boca-de-Raiz viva cuja casa fica **sem
biomassa por `CREEP_WITHER_S` (3 s)** murcha: morre **sem XP, saque nem crédito de missão** (o recuo não paga), com a animação `die`.

### 7.2 Sinapse — o elo e o ferino (D6)

Reusa a aura de facção (`MonsterDef.aura` → `Balance.MOB_AURAS`, `AuraSystem.mob_aura` / `on_mob_death`), que já tem buff em quem
está no raio e **desânimo na morte** (`demoralize`, Agitador da Horda). Entradas novas (números (H), §9):

| Aura | Buff `elo` (aliados do enxame no raio) | Na morte (`demoralize` → id `ferino`) |
|---|---|---|
| `synapse` (Sinapse) | raio 12 m: `atk_pct` +15, `aspd_pct` +10 | raio 14 m, 4 s: `atk_pct` −30, `dr_pct` −20 (= +20% de dano recebido), `feral` |
| `synapse_link` (Sinapse-Elo) | raio 16 m: igual | raio 18 m, 4 s: igual |
| `synapse_great` (Grande Sinapse) | raio 16 m: `atk_pct` +20, `aspd_pct` +15 | raio 18 m, 5 s: igual |
| `choir` (Coro Faminto, D15) | raio = arena: `atk_pct` +10 | — (ele não morre na luta de lobos: o ferino vem dos **lobos**, que usam `synapse_great`) |

**Duas linhas novas de regra** (o resto é o que já existe):
1. **Alvo do elo**: monstro com o buff `elo` e **sem alvo** (ou longe do próprio alvo mais que `SYNAPSE_RETARGET_M` 6 m do que o
   alvo da sinapse) passa a mirar o **alvo da sinapse** (`aura_from`). Só troca alvo vazio ou fraco: não arranca o bando do tanque
   que já segura a ameaça (a ameaça continua mandando quando existe). Custo: dentro do laço que já existe do `mob_aura`.
2. **Ferino** (chave `feral: true` no `demoralize`): além do −ATK/+dano recebido, o `MonsterBrain` lê o debuff `ferino` e o monstro
   **larga o alvo e a ameaça**, anda para longe do personagem mais perto por `SYNAPSE_FERAL_FLEE_S` (1,5 s) e depois vaga até o
   fim do debuff, **sem atacar ninguém**; não ataca o próprio enxame (D6 a). Golpe recebido durante o ferino **não** o tira do
   ferino. Fim do debuff = volta a caçar normalmente (aggro por proximidade).

**F-S1 (janela do ferino)**: `dano_extra_janela = Σ_bando (DPS_grupo × 0,20 × t_ferino)` e `dano_evitado = Σ_bando (ATK_bando × t_ferino)`.
Exemplo: bando Sinapse + 4 Roedores + 1 Saltador; grupo de 4 com ~6 000 DPS somado; ferino 4 s → +4 800 de dano no bando e
**4 s sem nenhum golpe do bando** (≈ 5 monstros × ~2 golpes de ~110 = ~1 100 de dano evitado). Leitura: matar o elo primeiro
vale ~1 golpe a mais de "respiro" por membro do bando. Faixa segura do ferino: 2–6 s (abaixo de 2 s não se lê; acima de 6 s o
bando vira saco de pancada).

**Regras de borda da sinapse**:
- Duas sinapses no mesmo bando: o `elo` renova pelo id (não soma). Morre uma, os do raio ficam ferinos **mesmo dentro do raio da
  outra**: o ferino vence o elo durante a duração (o `MonsterBrain` olha o ferino antes do alvo do elo).
- Exceção da Sinapse-Elo **(?)** (§3.1): quando outra sinapse morre a ≤ 30 m dela, o ferino do bando órfão dura metade. Se ficar
  caro, cai no WP3 sem mudar o resto.
- Sinapse em `kite` que se afasta: **o bando não a segue** (nenhuma regra de seguir); cada membro mantém o próprio alvo e o próprio
  `leash`. Quem sai do raio perde o `elo` em `AURA_KEEP`. O elo nunca puxa bando para dentro da cidade (os bandos do enxame nascem a
  ≥ 40 m do muro, §2, e o `leash` normal vale).
- Ferino é `mob_stat` (só monstro); não aparece no jogador.

### 7.3 Bots (WP9)

Números em `Balance.BOT_CREEP_*` / `BOT_SYNAPSE_*` (§9). Tudo em `BotBrain`, sem estado novo fora de `BotBrain.lead`:
- **Nó**: se o bot está em cima de biomassa **ou** há nó vivo a ≤ `BOT_CREEP_NODE_R` (18 m), o nó entra na escolha de alvo com peso
  × `BOT_CREEP_NODE_WEIGHT` (3). Em grupo, só os DPS e o líder quebram nó; o tanque segura o bando, o curador cura. Nunca troca
  um chefe por nó.
- **Sinapse**: elite com aura `synapse*` tem peso × `BOT_SYNAPSE_WEIGHT` (2,5) para DPS de longe e quem tem `pull`/controle (o mesmo
  gancho do "tirar lacaio"). Sinapse em canal (Grande Sinapse) = alvo de interrupção como os canais de chefe (R-C).
- **Ferino**: bot não persegue monstro ferino que se afasta mais de `BOT_FERAL_CHASE_M` (8 m); bate no que está perto.
- **Chão**: ponto de encontro (`_pick_hangout`) e ponto de caça nunca em casa com biomassa; o bot à toa sai de cima da biomassa.
  Caminho que **desvia** de biomassa só se o desvio for ≤ `BOT_CREEP_DETOUR` (1,3 ×) o caminho direto — **(?)** se o custo de
  rota for alto, o WP9 corta esse item e deixa só o resto.
- Medida: `sim_probe --census` mostra por mapa quantos bots estão em cima de biomassa (`CREEP` = % do tempo; alvo < 25% fora de
  luta) e quantos nós cada mapa perdeu por hora com bots e sem o jogador.

### 7.4 Apresentação (`game/`, só lê)

- **`game/world/creep_view.gd`** (criado pelo `main` por mapa com `m["creep"]`): **1 plano** do tamanho da grade com o shader
  `shaders/creep_ground.gdshader`, que lê uma `ImageTexture` R8 de `w × h` (o `cover` > 0 vira 255) com filtro linear (borda
  macia) + ruído de veias que pulsam devagar. **1 draw call**, sem sombra, sem contorno. No `creep_changed`, `Image.set_data` +
  `texture.update` (≤ 3,6 KB).
- **Plano na pilha do chão** (regra de `zonas.md`): construído a y = **15,5 mm** nos campos (`CreepView.OVER_ROAD_Y`, acima da estrada
  12 e dos largos 14 mm: o enxame come a estrada; decisão do usuário 2026-12-02, antes 6,6 mm) e 26,6 mm nas masmorras; a faixa
  15-16 mm fica livre nos mapas com biomassa.
- **Cor** (D14): tons do **próprio chão** puxados para oliva escuro e veias ocre-oliva foscas (alfa ≤ 0,6); nunca vermelho, laranja,
  dourado ou roxo saturado (são da gramática de perigo). Contraste alto (`AccessSettings.contrast` ≥ 1): borda tracejada fria
  na beira da biomassa (o mesmo `TelePattern`), porque ficar em cima custa vida.
- **Corpo**: `BuffLooks.LOOKS` para `biomassa` (brilho úmido verde-musgo nas costas do enxame), `devorar` (raízes finas nos pés,
  parecidas com `CcLook.roots`, em oliva), `elo` (fio âmbar fino do monstro até a sinapse, só a ≤ 30 m da câmera e no máximo
  24 fios por quadro) e `ferino` (olhos apagados + tremida curta). Ícones de status `status_<id>.png` (`make_icons.tscn -- --only=status`).
- **Nó**: modelo próprio (§3.2); a pulsação do nó e das veias do shader usam o mesmo relógio (o chão "bate" junto com o coração).
- Som (§10): passo úmido em cima da biomassa (`Sfx`, por `creep_at` do jogador a cada passo), pulso grave do nó em laço
  (`AURA_SOUND`), "estalo" quando o nó morre e um suspiro curto quando a biomassa termina de recuar (`creep_changed` com 0 casas do nó).

### 7.5 Casos de borda (o que acontece)

| Caso | Resultado |
|---|---|
| Nó nasce dentro da máscara (erro de dado) | O nó existe, mas `cells` fica vazio: nenhuma biomassa. O check `_check_creep` falha se um spawner de nó está a menos de `CREEP_CELL` de casa mascarada **no centro**. |
| Dois nós cobrem a mesma casa e um morre | A casa continua com biomassa (`cover` ainda > 0) até o outro recuar também. |
| Nó morre e renasce (spawner) antes de recuar tudo | O registro velho é apagado e o novo começa do cursor atual da área (as casas que ainda estão cobertas pelo velho passam direto para o novo): sem "piscar". |
| Jogador muda de mapa e volta | A biomassa continuou no mapa longe (tick a cada 4); volta como está. Não há salvo: depois de carregar o jogo, começo cheio. |
| Personagem com 10% de vida parado na biomassa | Para de perder vida (piso). Lentidão continua. |
| Montado / no pulo / no dash | Tudo vale: é a casa do `position` (a sim é plana). |
| Invocação de jogador | Recebe `devorar` (incentiva não largar o pet em cima). |
| Bando do enxame persegue alguém para fora da biomassa | Perde o `biomassa` 1 s depois; nada mais. |
| Chefe com arena que liga/desliga biomassa (raide D10, Coro D15) | O chefe usa um nó-mãe próprio que nasce/morre com a fase (`phases.summon` do nó; sem regra nova). |
| Biomassa sob ponte | Pode ter (ponte é andável). A água em volta não. |
| Teste longo / mundo sem jogador | Igual, com o tick de mapa longe. `sim_probe` mede (§11). |
| Sinapse morre fora da vista | Ferino acontece igual (sim não depende da câmera); o fio `elo` só não é desenhado. |

### 7.6 Dependências (dos dois lados)

- **Usa**: `MapGeometry` (sólido/água, limites), `SiegeSystem.safe_points`, `MapDef` (`town_radius`, portais, cristal, `PLACES`),
  `AuraSystem` (aura de facção, `on_mob_death`), `SimEntity.put_buff/put_debuff`, `MonsterBrain` (alvo, fuga), `BotBrain`,
  `Balance.DOT_PULSE_S`/`AWAY_MAP_EVERY`, `Events`.
- **É usado por**: §2 (estágios tiram nós por `unless`), §3 (nós, sinapses, Boca-de-Raiz que só nasce na biomassa: o spawner
  pergunta `Sim.creep_at`), §4 (Debulhadora `on_creep`, Coro, raide), §5 (Q4-02 e Q4-R2 "quebre nós" = KILL do nó), R-A..R-G
  (`on_creep` é a flag nova de perigo de chão, §4), `HazardSystem`/`BossSignatures` (só leem `creep_at`).
- Documentos a atualizar quando construído: `docs/DESIGN.md` (regra nova), `conteudo.md` (como pôr nó num mapa),
  `desempenho.md` (custo), `ato2-horda.md` F4 (aura de facção ganha `feral` e o alvo do elo).

### 7.7 Botões de ajuste (faixas seguras)

| Constante | Padrão | Faixa segura | Mexe em |
|---|---|---|---|
| `CREEP_CELL` | 4 m | 3–6 | finura da borda e custo (casas = área ÷ cell²) |
| `CREEP_TICK_S` | 2 s | 1–4 | ritmo do crescimento e quantas vezes a textura atualiza |
| `CREEP_GROW_CELLS` | 2 | 1–6 | quanto tempo um nó leva para cobrir a área (F-C1) |
| `CREEP_RECEDE_CELLS` | 4 | 2–10 | quão rápido o chão "volta" depois do nó morto |
| `CREEP_MOTHER_MULT` | 2,0 | 1,5–3 | pressão enquanto o chefe de campo / Coro vive |
| `CREEP_TOWN_MARGIN` / `CREEP_SAFE_R` | 8 / 10 m | 4–16 | folga em volta de vila, cristal, chegada |
| `CREEP_EFFECT_S` / `CREEP_STATUS_KEEP` | 0,5 / 1,0 s | 0,25–1 / 0,5–2 | resposta ao pisar/sair |
| `CREEP_DRAIN_PCT` / `CREEP_DRAIN_FLOOR` | 1% / 10% | 0,5–2% / 5–30% | o quanto ficar em cima custa |
| `devorar.speed_pct` / `biomassa.speed_pct` | −20 / +15 | −10…−35 / 0…+25 | vantagem tática do chão |
| `CREEP_SWARM_REGEN_PCT` | 1%/s | 0–2 | enxame em cima "não morre" (incentivo a puxar) |
| `SYNAPSE_*` (raio, elo, ferino) | §7.2 | ferino 2–6 s, elo atk +10…+25 | valor de matar o elo primeiro (F-S1) |
| `SYNAPSE_RETARGET_M` / `SYNAPSE_FERAL_FLEE_S` | 6 m / 1,5 s | 3–12 / 0,5–3 | coordenação do bando / leitura do ferino |
| `BOT_CREEP_NODE_R` / `_WEIGHT` / `BOT_SYNAPSE_WEIGHT` | 18 m / 3 / 2,5 | 10–30 / 1,5–5 / 1,5–4 | quanto os bots "pensam" no nó e no elo |

### 7.8 Critérios desta seção (entram no §13)

- `_check_creep`: nó de raio 20 m num mapa de teste cobre **cells.size()** casas em `t_cheio` ±1 tick e limpa em `t_limpo` ±1 tick
  depois de morto; casa sob dois nós só limpa quando os dois recuam; nenhuma casa dentro de vila/cristal/chegada/água/sólido; o
  enxame em cima ganha `biomassa`, o personagem ganha `devorar`, o dreno para em 10%; mapa sem nó não cria `m["creep"]`.
- `_check_synapse`: monstro do enxame no raio ganha `elo` e pega o alvo da sinapse quando está sem alvo; a sinapse morre → os do
  raio ficam `ferino` (sem atacar por toda a duração, mesmo apanhando), os de fora não; ferino vence elo de outra sinapse.
- Desempenho: `sim_probe --phases --map=field_living` com biomassa ligada ≤ 10 ms/tick; fase `creep` ≤ 0,3 ms/tick; 0 alocação no
  tick (contagem de objetos igual antes/depois de 600 ticks).
- Bots: `sim_probe --census` → `CREEP` < 25% do tempo fora de luta; pelo menos 1 nó quebrado por hora em cada campo só por bots.

## 8. Recompensas e progressão (nível 55)

Mesmo molde do §8 do Ato III (e do adendo `ato3-lendarios-50.md`), um degrau acima. Nada de sistema novo de recompensa: só
linhas novas nas tabelas que já existem. Números de F10/F-LA/teia no §6; constantes no §9.

### 8.1 Nível e curva
- `MAX_LEVEL` 50 → **55**; F1 §6.1 (`XP_BANDS += [50, 55]`); Relicária mostra o 55 (**11 moedas**, F10 §6.3).
- Teia: **384 pontos no 55**, os 36 novos na **Orla Funda** (§6.5). Talentos de classe: **nada novo** (as 9 linhas param no 45).
- **Ascensão congelada no 45** (D5): sem nó, ponto ou skill de ascensão nova. Suprema do 40: igual.
- Começo rápido **50** (`StartCatalog.PRESETS[50]`): nível 50, `hx3_epilogue` concluída, ascensão feita, teias e teia de ascensão
  gastas pelos bots (`bot_spend`/`bot_spend_asc`), conjunto lendário 50 via `START_PRESET_COINS`, ouro 30 000, grupo pronto de 4
  (Guardião, Sacerdote, Executor, Fogo — trocando o da classe do jogador), mapa `city_semeadura` na chegada, `welcome` com a dica
  "a Trincheira do sul é a 1ª missão". Botão de 50 no seletor "Debug" da Criação (como 10/16/20/30/45).

### 8.2 Equipamento comum e de ofício (tier 54)
- **Tier comum 54** (`COMMON_TIER_LEVELS += 54`, F10 2,071): armas/armaduras caem de monstro **52+** (folga `LEGENDARY_LEVEL_SLACK` 2, igual aos outros tiers; decisão do usuário 2026-12-03) (`WorldSim.gear_pool`, filtradas
  pela classe); nome de trabalho **"de Quitina-Ferro"**, cor própria em `COMMON_TIER_TINT` (osso-esverdeado, D14), raridade épica,
  só gerado (sem malha nova: os estilos comuns de hoje, na cor nova).
- Joias e capas 54 por receita (`RecipesCatalog.gear_recipes`, tier novo) com **Quitina Viva** (comum) + **Glândula de Sinapse** (rara).
- `SKILL_RANK_MATS` da faixa 50–55 = `["living_chitin", "synapse_gland"]` (+ erva da faixa, se o tema pedir) para o Mestre de Skills.
- **Joias/capas 55 "da Semeadura"** (o mesmo papel das "de Lumeria" no 50): `<peça>_<tema>_s55`, épicas, F10 do 55 ×
  `SEMEADURA_JEWEL_MULT` (1,1, igual ao `LUMERIA_JEWEL_MULT`), papéis/mana do tier 54; acima da comum 54, **abaixo** do acessório
  lendário 55. Receita: 10 Quitinas + 6 Glândulas + **troféu** do tema (§8.4). Quem fabrica: o Ferreiro/Alquimista do Forte Semeadura.
- **Aprimoramento** +1..+9: o Ferreiro do Forte, regra `PLUS_*` atual (nada novo; a 55 usa o mesmo custo por faixa da 50 **(H)**,
  conferido no `farm_probe`).

### 8.3 Lendários 55
- **Conjuntos de build 55** (D5): 24 conjuntos (8 classes × 3 builds) no índice **10** de `LEGENDARY_LEVELS` (`+= 55`), 11 moedas,
  bônus de 4 peças **50%** (F10 §6.3), mesmos efeitos de peça do adendo do 50 com os números do índice 10 (`LEGEND_NUMBERS`
  estendidos por regra, não à mão). **Híbridos 55: sim**, pelo mesmo laço (`gear_catalog.gd` gera sozinho); **Ápice 55: não**
  (precedente do D6 do Ato III).
- **Acessórios lendários 55** (Manto/Medalhão/Anel/Sinete): `LEG_ACC_BUILDS` ganha o 55 pelo passo constante (F-LA §6.4), arte
  `item_icons.tscn -- --only=leg_acc_` na cor nova.
- **Visual** (**aprovado pelo usuário em 2026-11-27, opção (a)**): **a malha do 50 (addon `_a3`) numa 5ª cor da escada**: 35 ferro de Kharzun, 40 cor
  de guerra, 45 apogeu, 50 porcelana e ouro velho, **55 "quitina e âmbar"** (osso-esverdeado + destaque âmbar fosco + brilho
  `tint_glow` verde-musgo; nada de roxo, D14). Epíteto novo em `TIER_EPITHETS`: **"da Colheita Guardada"** (placeholder do
  narrative-director). Ícones `set_icons.tscn` na cor do 55. Custo: **0 malha nova** (só uma linha de cor por build em
  `ACT3_VISUALS` → `ACT4_COLORS`). A alternativa (malha nova por build, addon `_a4`, 24 desenhos) fica como onda opcional e
  passa pelo slot de Blender, que já é o gargalo (§12, §14).

### 8.4 Chefes, mundo e raide
| Fonte | O que dá |
|---|---|
| Chefes de masmorra e o chefe 55 (Rainha-Ninhada, Válvula-Mor, Mãe-Ninho) | moedas lendárias (regra atual) + **troféu** 100% (`RecipesCatalog.SWARM_TROPHIES`): **Coroa da Rainha-Ninhada** (Guerreiro), **Válvula de Digestão** (Caçador), **Coração da Mãe-Ninho** (Sábio, amuleto) |
| Chefes de campo (Debulhadora, Avó-Casulo; trio) | moedas + 2–4 Glândulas + chance de **Foice da Debulhadora** / **Seda da Avó** (troféu da capa / do anel) **(H)** |
| **Coro Faminto** (Chefe de Mundo, D15) | `MvpSystem` com **faixa 5** nova (índice 5 = a 6ª entrada: `MVP_BAND_STARTS += 50`, `MVP_COINS` + 1 valor; prêmio de MVP + prêmios de participação como as outras faixas; Pergaminho Superior vale, `MVP_SUPER_MIN_BAND` 4 ≤ 5); **Lobo do Coro** (troféu raro, joia 55 de sábio) com chance; `WORLD_BOSS_ACT_TOPS += 50` (os topos são o fim de cada ato: 50 fecha o Ato III e o Coro, 55, cai no ato 4; com 55 os Atos III e IV dividiriam o relógio). Missão semanal Q4-32 = moedas de caçada. |
| **Raide "Coração do Coro"** | moedas + título **"Mais Forte que a Fome"** (`honor_title`, Q4-33) + **Pétala de Quitina** (adereço só visual, sem stats) |
| Missão final Q4-13 | título **"Quem Guardou a Colheita"** + peça vestível `reward_gear_tier` 54 |
| Nós da colmeia | XP de comum, sem saque de equipamento; 25% de 1 Quitina Viva (é o "farm" do material comum enquanto se limpa o campo) **(H)** |
| Cartas (`CardSystem`) | faixa **T7** em `CARD_TIER_LEVELS` (§3.3; o 45 entrou para o Ato III), um valor novo por lista `CARD_*` (`cartas-ato4.md`) |

- Montaria: **nenhuma nova** (D12). Ouro por missão/abate: a F de ouro atual, sem mudança.
- Repetíveis do quadro (Q4-R01..R03): moedas de caçada e Quitina, como as do 45–50.

### 8.5 Regras de borda
- Personagem 55 com XP cheia: a barra fica cheia e a XP extra não acumula (regra de `MAX_LEVEL` de hoje).
- Save antigo (nível ≤ 50): nada a migrar. O que é novo (tier 54, lendário 55, Orla Funda) só aparece ao chegar no nível.
- Bot da faixa 50–55 (`BotBandSystem`): veste o tier 54 a partir do 53 e o lendário 55 por moedas, como os bots do 45–50 (`_gear_bot`).
- Troféu duplicado: vai para a bolsa (empilha), como os de Lumeria.

### 8.6 Critérios desta seção (entram no §13)
- `_check_act4_progression`: `MAX_LEVEL` 55; XP exigida 50–54 = tabela F1 (±10); 384 pontos no 55; Relicária oferece o 55 por 11
  moedas; tier 54 cai de monstro 52+ e não antes; joia "da Semeadura" fica entre a comum 54 e o acessório lendário 55 em poder (F10).
- `_check_act4_rewards`: todo chefe do Ato IV com troféu tem a receita que o usa; MVP faixa 5 dá prêmio ao Coro; títulos existem.
- `web_probe --level=55` dentro de `WEB_GAIN_LATE[55]`; `boss_probe` do chefe 55 com o conjunto 55 (AC4-07/AC4-13).

## 9. Constantes de balanceamento (só em `data/balance.gd`)

Toda constante nova ou estendida do Ato IV, num lugar só. **(H)** = hipótese calibrada no WP indicado; a faixa segura vira check
quando houver uma. Nada de número do ato no catálogo ou em `core/`/`game/`.

### 9.1 Progressão (WP1)
| Constante | Hoje | Proposta | Por quê / fonte |
|---|---|---|---|
| `MAX_LEVEL` | 50 | **55** | D5, §8.1 |
| `XP_BANDS` | … [45, 50] | + **[50, 55]** | auditoria de missões por faixa (F1 §6.1) |
| `XP_QUEST_SHARE_BAND` | … 45: 0,5 | + **50: 0,5** | igual ao 45–50; 31 missões cobrem (§5) |
| `XP_MIN_PER_LEVEL_ACT2` / `XP_LEVEL_MULT` | 0,75 / 2,0 | **sem mudança** | F1 dá 6,1 h na curva (§6.1) |
| `MASTERY_BONUS_LEVELS` | [10..50] | + **55** | 384 pontos no 55 (§6.5) |
| `WEB_RIM_*` (Orla Funda) | Orla: 3, 2, [46, 49] | + **2º anel**: `WEB_DEEP_RIM_CELLS` 3, `WEB_DEEP_RIM_GERAL_CELLS` 2, `WEB_DEEP_RIM_LEVEL` [51, 54] | §6.5 |
| `WEB_GAIN_LATE` | 40, 45, 50 | + **55: atk [1,45, 1,85], hp [1,14, 1,46], build [1,35, 3,2]** (H) | `web_probe --level=55` |
| `WEB_GAIN_BUILD_CLASS` | elementalist … 50 | + **55: [1,35, 3,4]** (H) | vida base baixa do Elementalista |
| `ASC_MAX_LEVEL` | 45 | **45** (sem mudança, D5) | orçamento F5 fechado |
| `LEGENDARY_LEVELS` | … 50 | + **55** (índice 10, 11 moedas) | F10 §6.3 |
| `HYBRID_LEVELS` | [35, 40, 45, 50] | + **55** | híbridos + acessórios lendários 55 saem do laço (§8.3) |
| `LEG_ACC_STEP` / `LEG_ACC_BUILDS` | até 50 | **valor do 55** pelo passo constante, dentro dos tetos | F-LA §6.4 |
| `COMMON_TIER_LEVELS` | … 48 | + **54** | tier "de Quitina-Ferro" (§8.2) |
| `COMMON_TIER_TINT` | … 48 | + **54: osso-esverdeado** | D14 |
| `TIER_EPITHETS` | … 50 | + **55: "da Colheita Guardada"** | §8.3 (placeholder) |
| `ACT4_COLORS` (nova) | — | 1 linha por build: cor/destaque/brilho do 55 sobre a malha do 50 | §8.3 opção (a) |
| `SKILL_RANK_MATS` | 7 tiers | + **1 tier** `["living_chitin", "synapse_gland"]` | §8.2 |
| `SEMEADURA_JEWEL_MULT` (nova) | — | **1,1** (faixa 1,0–1,2) | igual a `LUMERIA_JEWEL_MULT`; joia 55 entre a comum 54 e o lendário (§8.2) |
| `CARD_TIER_LEVELS` | [10, 20, 30, 37] | + **45, 49** (≤ 45 = T5, 46-49 = T6 do Ato III, acima = **T7**) + 1 valor por lista `CARD_*` | §3.3, §8.4, `cartas-ato4.md` |
| `START_PRESET_*` | 45 | + preset **50** em `StartCatalog.PRESETS` (ouro 30 000) | §8.1 |

### 9.2 Monstros e mundo (WP3, WP5, WP8)
| Constante | Hoje | Proposta | Por quê / fonte |
|---|---|---|---|
| `HORDE_K_HP` / `HORDE_K_ATK` / `ACT3_LATE_45` | 0,065 / 0,04 / atuais | **sem mudança** | F2 §6.2 continua até 55 |
| mod_unidade **"enxame"** (`SWARM_UNIT_MOD`) | — | **hp 0,7, atk 1,0** (dentro de `ACT3_MOD_FLOOR` 0,6) | ameaça pelo número (§6.2) |
| `SWARM_SPAWN_MULT` (nova) | — | **1,5** (faixa 1,0–2,0) (H) | spawners do enxame nascem com mais monstros; medir tick (§11) |
| `BROOD_MODS` (nova) | — | **I 1,0/1,0 · II 1,15/1,1 · III 1,3/1,2** (hp/atk; faixa 1,0–1,5, check) | adaptação por estágio (D4, §6.2) |
| `MOB_AURAS["synapse"]` | — | elo raio 12, atk +15, aspd +10; ferino raio 14, 4 s, atk −30, `dr_pct` −20, `feral` | §7.2 |
| `MOB_AURAS["synapse_link"]` | — | elo raio 16, igual; ferino raio 18, 4 s | §7.2 |
| `MOB_AURAS["synapse_great"]` | — | elo raio 16, atk +20, aspd +15; ferino raio 18, 5 s | §7.2 |
| `MOB_AURAS["choir"]` | — | elo raio = arena (40), atk +10; sem ferino próprio | D15 |
| `SYNAPSE_RETARGET_M` / `SYNAPSE_FERAL_FLEE_S` | — | **6 m / 1,5 s** | §7.2, faixas §7.7 |
| `ACT4_*` assinaturas de chefe | — | Raiz Que Sobe, Eclosão, Ovo Pesado, Maré Ácida, Digerir, Pulso do Coração, Uníssono Faminto, Maré Viva (intervalos/power **(K)** da §4.1) | números da assinatura só aqui |
| `BOSS_CROWD_RAID` | … `boss_sylvare_echo` | + **Coração do Coro: ponto de partida = a linha calibrada do Eco** `[1, 1, 1, 2, 8,5, 4,55]` (H, §4.2) | raide de 5 (D10) |
| `WORLD_BOSS_ACT_TOPS` | [30, 45] | + **50** | fecha o Ato III; o Coro Faminto (D15, 55) fica no ato 4 |
| `WORLD_BOSS_RESPAWN_S` / `WORLD_BOSS_LIFE` | 600 / 15 min | **sem mudança** | chefes de campo e Coro usam o ritmo atual |
| `WORLD_BOSS_HP_MOD_MAX` | 30 | **sem mudança** (o Coro cabe) (H) | conferido no `boss_probe` (WP8) |
| `MVP_BAND_STARTS` | [1, 10, 20, 30, 40] | + **50** (faixa 5, índice) e `MVP_COINS` + **6** (H) | §8.4 |
| `NODE_CHITIN_CHANCE` (nova) | — | **0,25** (faixa 0,1–0,5) (H) | Quitina dos nós (§8.4); `farm_probe` |

### 9.3 Biomassa e bots (WP-C, WP9) — copiado da §7.7 para ficar num lugar só
| Constante | Padrão | Faixa segura |
|---|---|---|
| `CREEP_CELL` | 4,0 m | 3–6 |
| `CREEP_TICK_S` | 2,0 s | 1–4 |
| `CREEP_GROW_CELLS` / `CREEP_RECEDE_CELLS` | 2 / 4 | 1–6 / 2–10 |
| `CREEP_MOTHER_MULT` | 2,0 | 1,5–3 |
| `CREEP_FULL_SPAWN_DIST` | 40 m | 30–60 |
| `CREEP_TOWN_MARGIN` / `CREEP_SAFE_R` | 8 / 10 m | 4–16 |
| `CREEP_EFFECT_S` / `CREEP_STATUS_KEEP` | 0,5 / 1,0 s | 0,25–1 / 0,5–2 |
| `CREEP_SWARM_SPEED_PCT` / `CREEP_SWARM_REGEN_PCT` | +15 / 1%/s | 0…+25 / 0–2 |
| `CREEP_SLOW_PCT` / `CREEP_DRAIN_PCT` / `CREEP_DRAIN_FLOOR` | −20 / 1%/s / 10% | −10…−35 / 0,5–2 / 5–30 |
| `BOT_CREEP_NODE_R` / `BOT_CREEP_NODE_WEIGHT` | 18 m / 3 | 10–30 / 1,5–5 |
| `BOT_SYNAPSE_WEIGHT` / `BOT_FERAL_CHASE_M` | 2,5 / 8 m | 1,5–4 / 4–15 |
| `BOT_CREEP_DETOUR` | 1,3 × (pode sair, §7.3 **(?)**) | 1,1–1,6 |
| `CREEP_SMOKE_S` (Fumo de Fungo) | 30 s | 15–60 |
| `CREEP_SPAWN_TRIES` / `CREEP_WITHER_S` (Boca-de-Raiz) | 6 / 3 s | 3–10 / 1–6 |
| `NODE_RESPAWN_S` (nó da colmeia) | 90 s | 60–180 |

### 9.4 O que **não** muda
`EVENT_*` (estrada: o ato não tem Festim próprio), `PLUS_*` (aprimoramento), `SIEGE_*` (o Forte usa só a investida de S0, §5),
`ULT_*`, `CT_*`, `ASC_*`, `BOSS_BERSERK_MULT`, `BOSS_CROWD_MULT` (fora a linha nova da raide), `DOT_PULSE_S`, `AWAY_MAP_EVERY`.

**Check** (`_check_act4_balance`): toda constante desta tabela existe em `Balance`, as faixas seguras marcadas são respeitadas
(`BROOD_MODS`, `SEMEADURA_JEWEL_MULT`, `CREEP_*`, `SYNAPSE_*`) e nenhum número do ato aparece literal em `core/` ou `game/`
(mesma varredura dos checks de hoje).

## 10. Música, som, vida e arte de carregamento

Tudo pelas ferramentas que já existem; cada linha nova tem check que já exige (`_check_music`, `Sfx.VOL`, `SIG_WARN`,
`_check_living_routes`, `_check_loading_art`, `BuffLooks`). A identidade sonora do ato é **"o campo que respira"**: zumbido grave
contínuo, estalos de quitina, chiado úmido. Nada de coro "falando": o Coro Faminto **pressiona**, nunca diz palavras (D1).

### 10.1 Música (`build_music.py`, CC0 com licença conferida na página, créditos em `CREDITS.md`, `Music.MAP_THEME`)
| Tema | Onde | Direção (para a busca CC0) |
|---|---|---|
| `semeadura` | `city_semeadura` (S0–S3) | campo de fazenda tenso: violão/rabeca simples + tambor baixo de marcha; esperança cansada |
| `semeadura_harvest` | `city_semeadura` em S4 (`hx4_epilogue`) | a mesma família, calma (como `lumeria_morning`): a colheita volta |
| `living_fields` | `field_living` | drone grave + percussão orgânica esparsa (madeira, sementes); sem melodia forte |
| `spore_wood` | `field_spore` | ambiente úmido, sintetizador abafado, pulsos lentos |
| `hive` | `hive_core`, `dg_brood`, `dg_digest` | drone pulsante (o "coração"), sem percussão regular |
| `hive_raid` | `hive_heart` (raide) | `hive` + batida acelerando (a Maré Viva) |
| `choir_hunger` | por cima, durante o Coro Faminto (Chefe de Mundo) | camada nova como "chefe": drone + zumbido em acorde; entra na troca de música do `WorldBossSystem` (aviso no chat) |

"chefe" e "investida" seguem por cima como hoje (a investida só existe em S0). **(?)** Se a busca CC0 não achar 7 faixas boas, `hive`
e `hive_raid` viram a mesma faixa com volume/filtro diferentes (sem tema novo no `Music`), e `spore_wood` reusa `living_fields`.
Mapa novo sem tema = falha no `_check_music`.

### 10.2 Sons (`build_sfx.py`, `Sfx.VOL` para cada nome novo; a maioria `SYNTH` com semente fixa)
- **Enxame** (`MOB_VOICE` por prefixo de id: Roedor, Saltador, Esporeiro, Couraça, Tomados, Boca-de-Raiz): estalo de quitina (entrar
  em luta), chiado (lançar skill), esmagar úmido (morrer). A **ninhada não muda a voz** (mesmo prefixo de família, §6.6).
- **Sinapse**: `AURA_SOUND` = zumbido baixo em laço enquanto o elo está ligado; morte = **"silêncio"** curto (o zumbido corta de uma vez
  + estalo seco): é o som do ferino, a pista sonora de "agora!".
- **Nó da colmeia**: `AURA_SOUND` = batida de coração lenta (no mesmo relógio da pulsação do nó e das veias, §7.4); morte = estouro
  úmido; fim do recuo = suspiro curto (`creep_changed` com 0 casas daquele nó).
- **Biomassa**: passo úmido do jogador em cima (`creep_at` a cada passo, só o jogador, teto 1 som por passo); `devorar` aplicado =
  chiado curto 1 vez ao entrar (não em laço: o dreno já mostra o número).
- **Chefes** (§4): `SIG_WARN` + `SIG_EFFECT` de cada assinatura nova (Raiz Que Sobe, Eclosão, Ovo Pesado, Maré Ácida, Digerir, Pulso
  do Coração, Uníssono Faminto, Maré Viva; o check exige todas). Uníssono Faminto: os 3 lobos zumbem juntos e o tom sobe até o fim
  do canal (quebrar 1 lobo = o acorde perde uma nota).
- **Vida no hub**: martelo na paliçada, carroça de sementes, sino de alarme do forte (o `alarm_cry` de hoje, em S0).

### 10.3 Vida (`MapsCatalog.LIVING_NPCS`, `TOWN_LIVING += city_semeadura`, `_check_living_routes`)
- **S0–S1**: soldados levando estacas à Trincheira, lavradores com sacos (`carry_sack`), carroça de mantimentos (`cart_draft`), uma
  vigia que faz ronda na paliçada; `alarm: [x, z]` em todos (abrigo enquanto houver leva de investida, regra de 2026-11-24).
- **S2 em diante**: lavradores voltam ao campo perto do muro (rota fora da biomassa: a máscara já garante 8 m), crianças na praça.
- **S4**: festa da colheita pequena (rota `flow` em volta do celeiro), sem música nova além de `semeadura_harvest`.
- **Refugiados** (Q4-28/29): 4 NPCs novos que aparecem por `if` no estágio, com falas de lugar.
- Bots: falas `place:semeadura` e 3 linhas sobre biomassa/sinapse em `BotsCatalog.LINES` ("quebra o nó primeiro!", "mata o saco
  brilhante!", "tô atolado nesse chão") — `RosterSystem.can_speak` dita o ritmo.

### 10.4 Arte de carregamento (`tools/blender/loading_art.py`)
- `ZONES` (nome, chão, clima, câmera) **à mão** para os 7 mapas novos: `city_semeadura`, `field_living`, `field_spore`, `hive_core`,
  `dg_brood`, `dg_digest`, `hive_heart`. `field_living`/`field_spore` saem **com a biomassa pintada** (a foto vem do modelo do
  Blender, que não tem a biomassa da sim): o `loading_art.py` ganha um plano de biomassa simples nas casas dos nós do JSON **(?)**
  (se ficar caro, a foto sai sem ela e a placa de carregamento só diz o nome).
- `BOSSES`: Rainha-Ninhada (`dg_brood`), Válvula-Mor (`dg_digest`), Mãe-Ninho (`hive_core`), Coração do Coro (`hive_heart`),
  modelo e escala iguais ao catálogo (`_check_loading_art`).
- Logo: `menu_logo.py` ganha `logo_subtitle_ato4.png` ("Ato IV — O Enxame Vivo") para a tela "Fim do Ato III → Ato IV" e o título.

### 10.5 Corpo e ícones (`BuffLooks.LOOKS`, `make_icons.tscn -- --only=status`)
Buffs/debuffs novos com visual (check exige): `biomassa`, `devorar`, `elo`, `ferino` (§7.4), `fumo_de_fungo` (fumaça cinza baixa em volta dos pés), mais os das assinaturas de chefe da §4
(ex.: marca do Ovo Pesado, ácido da Maré Ácida). Ícones `status_<id>.png` e, no MVP, o ícone da faixa 5 se a janela tiver um por faixa.

### 10.6 Critérios desta seção (entram no §13)
- `_check_music` com os 7 mapas novos com tema (ou o reuso escrito acima); `SMOKE MUSICA:` mostra `semeadura` no hub.
- `Sfx.VOL` tem todo nome novo; toda assinatura nova tem `SIG_WARN`/`SIG_EFFECT`; `SMOKE SOM:` mostra o passo úmido num campo.
- `_check_living_routes` passa com `city_semeadura`; `_check_loading_art` passa com os 7 `.jpg` e os 4 chefes.
- Revisão de ouvido (sem check): 1 gravação de 60 s em cada campo com uma sinapse morrendo e um nó caindo, anotada em
  `production/qa/evidence/ato4/audio/`.

## 11. Orçamento de desempenho (AC-36 continua: ≤ 10 ms/tick)

### 11.1 Ponto de partida (medido em 2026-11-27, antes de qualquer linha do Ato IV)
- O check `performance da simulação` (3 000 ticks com todos os mapas cheios, sem o jogador; limite `PERF_SIM_LIMIT_MS` 40 s ×
  lentidão da máquina) **já falha no master `2faccd2`**: 47,0 s contra 43,1 s (máquina ×1,08); na árvore com os códigos de missão,
  43,7 s contra 42,4 s. A medida de 2026-11-21 era ~36 s com 3 mapas do Ato III; desde então entraram chefes de mundo, guilda,
  guerra de castelo e cartas. **Não há folga hoje.**
- Por isso o Ato IV começa com um **WP0 de desempenho** (§12): achar o que subiu desde 2026-11-21 (`sim_probe --phases --suite`,
  comparar fases com `4cbf7bf`) e voltar a ≤ 40 s quieto, **antes** de pôr 7 mapas novos no mundo. Se o WP0 não chegar lá, a regra
  é a do usuário de 2026-11-23: o limite só sobe com decisão dele, com a medida nova escrita aqui.
- **Resultado do WP0 (2026-11-27)**: sem regressão única. Mundo da suíte: 3 432 entidades contra 3 030 no `4cbf7bf` (+13%: Brejo das
  Teias, Campo dos Juramentos, Arquivo, Viveiro, praia ×2, Hollow mais cheio) e custo por entidade +15% (bots, índice do mapa, saque,
  NPCs). Uma passada de otimização (grade reaproveitada, chaves inteiras) deu o mesmo tempo lado a lado (12,1 vs 12,3 ms/tick, soma
  igual) e foi descartada. **Decisão do usuário**: limite novo **48 s** (pior medida normalizada 43,5 s + ~10%). O Ato IV entra
  nesse limite: cada mapa novo cabe no orçamento da §11.2 e a suíte confere.

### 11.2 Orçamento do ato
| Medida | Limite | Como medir |
|---|---|---|
| Tick médio com `city_semeadura` + `field_living` + 10 bots | **≤ 10 ms** | `sim_probe.tscn -- --phases --map=field_living` e `--census` |
| Fase `creep` (crescimento + efeito, todos os mapas) | **≤ 0,3 ms/tick** médio, ≤ 1 ms no pior tick | `sim_probe --phases` (fase nova) |
| Fase `aura` com sinapses (elo + alvo do elo) | **≤ +0,2 ms/tick** sobre a medida sem sinapse | `sim_probe --phases`, mapa com 6 sinapses vivas |
| Check `performance da simulação` com os 7 mapas novos | **≤ limite do WP0** (meta 40 s × lentidão) | suíte inteira, máquina quieta |
| Vivos por mapa | `field_living` ≤ 150, `field_spore` ≤ 150 (o ×1,5 de `SWARM_SPAWN_MULT` entra aqui: bandos maiores, **menos** spawners), `hive_core` ≤ 110, masmorras ≤ 70, raide ≤ 25, `city_semeadura` ≤ 90 | `sim_probe --census` |
| Lacaios cuspidos (nós, Boca-de-Raiz Antiga, Tomados) | teto por fonte (§3) + **teto por mapa 24** | check + `--census` |
| Memória da biomassa | ≤ 4 KB por mapa (3 600 casas × `mask` + `cover`) + listas `cells` dos nós (≤ 2 KB por nó) | check do tamanho |
| Alocação no tick | **0** novos objetos por tick em `CreepSystem` e no laço do elo (`docs/otimizacao.md`) | contagem de objetos antes/depois de 600 ticks (§7.8) |
| FPS no hub e num campo com 10+ bots | nenhum trecho < 25 FPS (`PerfWatch`) | `--perf --perf_at=<hub>` e `--soak=300 --soak_map=field_living` |
| Draws num campo | ≤ `field_kharzun` + **1** (o plano da biomassa) + fios do `elo` (teto 24, em 1 `ImmediateMesh` por quadro) | `--perf` |
| Textura da biomassa | atualização ≤ 1 vez por `CREEP_TICK_S` por mapa visível; ≤ 0,1 ms no quadro | `--perf` |
| GLB por mapa | ≤ ~6 MB | arquivo |
| Kits | < 200 malhas; **0 malha nova de conjunto** (visual 55 = opção a, §8.3) | check existente |
| Carregamento | `sim_maps` + `map_build` sobem no máximo +0,5 s com os 7 mapas (`BOOT` no log) | clique → mundo |

### 11.3 Regras de construção que seguram o orçamento
- **Mapa longe**: biomassa e elo rodam no tick de mapa longe (`AWAY_MAP_EVERY`), com o tempo acumulado (§7.1.1); nada roda por
  quadro na sim.
- **Efeito da biomassa** só em entidades **acordadas** e a cada `CREEP_EFFECT_S` (0,5 s), com contador por mapa (não por entidade).
- **Spawners do enxame**: o ×1,5 vem de bandos maiores, com **menos** spawners por mapa que um campo do Ato III, para o total de
  vivos caber na tabela; monstro dormindo continua dormindo (o enxame não acorda por biomassa).
- **Elo**: o "alvo da sinapse" é lido dentro do laço que o `AuraSystem.mob_aura` já faz (sem 2ª passada sobre `m["entities"]`).
- **Apresentação**: 1 plano por mapa visível (não por nó); fio do `elo` só a ≤ 30 m da câmera; som do passo úmido só do jogador.
- Se a fase `creep` passar do orçamento: subir `CREEP_TICK_S` (até 4 s) e `CREEP_EFFECT_S` (até 1 s) antes de mexer na regra.

### 11.4 Critérios desta seção (entram no §13)
- WP0 escreve aqui a medida quieta do check de desempenho antes e depois, e o que mudou.
- Com o ato inteiro carregado: tabela 11.2 toda dentro do limite, medida anotada em `docs/otimizacao.md` e em
  `production/qa/evidence/ato4/perf/`.

## 12. Pacotes de trabalho

Regra do autor (2026-11-27): **no máximo 2 agentes ao mesmo tempo, 2 processos Godot cada** (4 no total); Fable só para Blender.
Worktree semeado do master, merge 3-way por arquivo, um de cada vez. Nada de commit ou push sem o autor mandar. P ≤ ½ dia, M ~1 dia,
G 2+ dias. Todo WP de zona: `/layout-zone` com nota **≥ 8** em ≤ 6 iterações + tour. Mudança de esquema (`MonsterDef.creep_node`,
`family` se escolhido) já aprovada no D7/§6.6; outra mudança de esquema volta para o autor.

| WP | O quê | Agente | Depende de | Tam. |
|---|---|---|---|---|
| **WP0** | **Desempenho primeiro** (§11.1): `sim_probe --phases --suite` contra `4cbf7bf`, achar o que subiu, voltar o check `performance da simulação` a ≤ 40 s quieto (ou levar a medida ao autor); anotar em §11.1 e `docs/otimizacao.md` | performance-analyst | — | M |
| WP1 | Teto 55: `MAX_LEVEL`, F1, `XP_BANDS`, `LEGENDARY_LEVELS`/`HYBRID_LEVELS` 55, `LEG_ACC_STEP`, tier 54 + cor, Relicária, **Orla Funda**, `WEB_GAIN_LATE[55]`, preset 50, `SKILL_RANK_MATS`, `CARD_TIER_LEVELS` (§9.1) | class-designer | — | G |
| WP2 | `build_semeadura.py` (forte sitiado, Trincheira, paliçada por estágio) + portão sul no `build_lumeria.py` | blender-modeler (**Fable**) | — | G |
| WP-C | **`CreepSystem`** (§7.1) + elo/ferino (§7.2) + `MonsterDef.creep_node` + checks `_check_creep`/`_check_synapse` + fase `creep` no `sim_probe`; mapa de teste com 2 nós; apresentação mínima (`creep_view.gd` + shader, `BuffLooks`) | gameplay-programmer (+ godot-shader-specialist no shader) | WP0 | G |
| WP3 | Monstros 50–55 no catálogo com **stand-ins** (6 famílias × 3 ninhadas, sinapses, nós; F2, `SWARM_UNIT_MOD`, `BROOD_MODS`, escoltas, skills, loot, cartas) + família (§6.6) + `band_probe 50–55` | world-builder | WP1, WP-C | G |
| WP4 | `build_living_fields.py` + `build_spore_wood.py` (pontos de nó, Cratera da Queda, campos comidos) | blender-modeler (**Fable**) | WP2 | G |
| WP5 | Mapas na sim: `maps_catalog` (4 mapas, spawners com `if`/`unless` por estágio S0–S4, NPCs, `GATHER`, cristais), `PORTAL_GATES`, investida S0 + DEFEND (§5 **(?)**), máscara da biomassa nos mapas reais | world-builder | WP2/WP4 (JSON), WP3, WP-C | G |
| WP6 | `hive_core` + `dg_brood` + `dg_digest` (`build_dungeons`) + `hive_heart` (raide) | Fable + world-builder | WP4, WP5 | G |
| WP7 | Modelos: 6 famílias com peças de ninhada II/III na mesma base, sinapses, nós, Boca-de-Raiz, Tomados + 6 chefes + Coro (3 lobos) — **lista proibida AC4-18** na revisão | blender-modeler (**Fable**) | slot após WP4 | G |
| WP8 | Chefes: fases, assinaturas sobre R-A..R-G (+ flag `on_creep`), Coro no `WorldBossSystem` + MVP faixa 5, raide; `boss_probe` (40 lutas, 2 sementes, `--bands`, grupo primeiro) | world-builder + systems-designer | WP3, WP-C; arena final WP6 | G |
| WP9 | IA dos bots: nós, sinapse, ferino, chão (§7.3); raide (pedestais, soak × spread); viagem ao Forte aos 50; `sim_probe --census` (`CREEP`) | ai-programmer | WP-C, WP3, WP8 | M |
| WP10 | Missões Q4-01..Q4-33 + R01..R03 (principais primeiro no catálogo; **`quest_codes.tscn`** dá os códigos) + tela "Fim do Ato IV" + `docs/roteiro_50_55.md` + aba Roteiro | world-builder (+ narrative-director, writer) | WP5, WP8 | M |
| WP11 | Recompensas (§8): cor 55 "quitina e âmbar" (`ACT4_COLORS`), ícones, receitas 54/55, Quitina/Glândula, troféus, títulos, joias "da Semeadura" | class-designer (+ Fable só para ícones de conjunto) | WP1, WP10 | M |
| WP12 | Música, sfx, vida, arte de carregamento, `BuffLooks` finais, logo (§10) | sound-designer + world-builder | WP5 | M |
| WP13 | Integração + QA: suíte, smokes 8 classes (`--preset=50`), tours, sondas (§11.2), perf, export, `DESIGN.md`/README/manual | qa-lead | todos | M |

**Ondas** (2 agentes por vez; o slot de Blender conta como 1 dos 2):
1. **WP0** (performance-analyst) ∥ **WP2** (Fable)
2. **WP-C** ∥ WP2 (continua) → **WP1** quando WP-C fechar
3. **WP3** ∥ **WP4** (Fable)
4. **WP5** ∥ WP4/**WP7** (Fable)
5. **WP8** (arena provisória) ∥ **WP6** (Fable)
6. **WP9** ∥ WP7 (Fable)
7. **WP10** ∥ **WP11**
8. **WP12** ∥ **WP13** (sem commit até o autor mandar)

**Caminho crítico**: WP2 → WP4 → WP5 → WP6 → WP8 (arena final) → WP10 → WP13. O slot de Blender é o gargalo; stand-ins seguram
WP3/WP8/WP9. Com 2 agentes, o ato leva mais tempo de relógio que o Ato III (que rodou com 5): estimativa **~16–20 dias de agente**,
**~8–10 ondas de trabalho**. Itens **(?)** que podem cair sem mudar o resto: desvio de biomassa no caminho dos bots (WP9), Sinapse-Elo
puxando bando órfão (WP3), biomassa pintada na arte de carregamento (WP12), 7 faixas de música (WP12).

**Antes de cada onda**: o autor aprova o pacote (o que entra, quais agentes). Cada WP fecha com: `--import` + suíte 0 falhas (fora o
check de desempenho até o WP0 decidir) + smoke sem `SCRIPT ERROR` + evidência em `production/qa/evidence/ato4/<wp>/`.

### 12.1 Critérios desta seção (entram no §13)
- Cada WP tem dono, dependência e evidência; nenhum WP de código começa antes do GDD aprovado.
- No máximo 2 agentes e 4 Godot ao mesmo tempo em toda a construção (`Get-CimInstance Win32_Process` antes de cada largada).

## 13. Critérios de aceitação (testáveis)

Check = `check(...)` em `tools/tests/run_tests.gd` (nomes **propostos**). Evidência = PNG/registro em `production/qa/evidence/ato4/<wp>/`.
Os números de alvo vêm das seções citadas; mudou lá, muda aqui.

- **AC4-01 (portal)** GIVEN jogador 50 sem `hx3_epilogue`, WHEN entra no portão sul de Lumeria, THEN não passa e vê o texto do
  portão; com ela chega ao `SPAWN_chegada_city_lumeria` do Forte Semeadura; a volta não tem portão. — `_check_act4_gate`.
- **AC4-02 (teto, §8.1/§6.1)** `MAX_LEVEL` 55; XP exigida 50–54 = tabela F1 ±10 (`xp_for_level(54)` = 204 400), `xp_for_level(55)` = 0;
  384 pontos no 55; Relicária mostra o 55 e cobra 11 moedas; 4 peças do lendário 55 = 50%. — `_check_act4_progression`.
- **AC4-03 (zonas)** `city_semeadura`, `field_living`, `field_spore` com os 4 tipos de lugar, tudo alcançável a pé, `level_range`
  certo, tema de música; `/layout-zone` ≥ 8 cada; tour `-- --tour=<pasta> --tour_map=<mapa>`. — `_check_places`, `_check_music`,
  `_check_town_identity`.
- **AC4-04 (estágios, §2.3)** para cada gatilho S1–S4 o conteúdo (spawners de ninhada, nós, NPCs, investida) é o do estágio e sem ele
  o anterior; o hub nunca tem monstro hostil nem biomassa em nenhum estágio. — `_check_act4_stages`.
- **AC4-05 (biomassa, §7.1/§7.8)** nó de 20 m cobre todas as suas casas em `t_cheio` ±1 tick e limpa em `t_limpo` ±1 tick depois de
  morto; casa sob 2 nós só limpa quando os 2 recuam; 0 casa dentro de vila/cristal/chegada/água/sólido; enxame em cima ganha
  `biomassa`, personagem ganha `devorar`, o dreno para em 10% da vida; mapa sem nó não cria `m["creep"]`; começo cheio no
  `load_map`; `set_region` liga/limpa a metade na hora e o reset do chefe zera; `on_creep` acerta só quem está na biomassa
  no impacto e `creep_all` acerta todos os que estão; com `fumo_de_fungo` não há `devorar`; Boca-de-Raiz só nasce em casa com
  biomassa e murcha sem XP depois de 3 s fora dela. — `_check_creep`, `_check_creep_hazards`.
- **AC4-06 (sinapse, §7.2)** enxame no raio ganha `elo` e, sem alvo, pega o alvo da sinapse; sinapse morre → os do raio ficam
  `ferino` toda a duração **sem atacar** (mesmo apanhando) e com +20% de dano recebido; os de fora não; ferino vence o elo de outra
  sinapse; o jogador nunca recebe `ferino`. — `_check_synapse`.
- **AC4-07 (faixa, §6.2)** `band_probe.tscn -- --from=50 --to=55 --trials=16 --why`: 0 `travou`; tempo por abate ±25% da faixa 45–50
  na ninhada I; vida perdida por caçada 14–22% (ninhada I/II) e **18–28% (ninhada III)**, a pressão escrita na §6.2; `--only=audit`:
  XP de missão 40–50% e ≥ 10 missões; `BROOD_MODS` dentro de 1,0–1,5. — sonda + `_check_act4_balance`.
- **AC4-08 (monstros)** atributos = F2 × `SWARM_UNIT_MOD` × `BROOD_MODS` ±2%; toda família tem as 3 ninhadas; quest "mate N <família>"
  conta as 3 (§6.6); todo monstro com XP > 0 e spawner tem carta (T7, uma por ninhada). — `_check_act4_mobs`, `_check_cards`.
- **AC4-09 (chefes de grupo, §4.2)** Rainha-Ninhada, Válvula-Mor, Mãe-Ninho: completo de 4 ≥ 95% (0,3–1 morte), 4 sorteados 65–85%,
  Mãe-Ninho em 90–150 s. — `boss_probe.tscn -- --party=4 --comp=paladin:guardiao,bishop:sacerdote,berserker:executor,elementalist:fogo
  --trials=40 --boss=<id>` (+ `--seed=7`).
- **AC4-10 (campo, §4.2)** Debulhadora e Avó-Casulo: solo 15–35%, trio 75–100% em 30–150 s; enquanto vivas, a biomassa do campo cresce
  × `CREEP_MOTHER_MULT`. — `boss_probe -- --bands --boss=<id>` + `_check_creep` (nó-mãe).
- **AC4-11 (Chefe de Mundo, D15)** o Coro se ergue na Cratera da Queda pelo relógio do `WorldBossSystem`, avisa no chat, some em
  `WORLD_BOSS_LIFE`; cada lobo morto tira 1/3 do `ward` e deixa os lacaios do raio ferinos; jogador + bots do mundo ~80%; sozinho com 4
  do grupo ≤ 30%; MVP faixa 5 paga. — `_check_world_boss_act4` + `boss_probe -- --boss=boss_choir --world`.
- **AC4-12 (raide, §4.2)** Coração do Coro: 5 completo 75–85% (~120 s, 0,5–2 mortes); 5 sorteados 45–65%; 4 completo ≤ 10%; bots quebram
  ≥ 1 pedestal em 30 s na fase certa. Se ficar acima do alvo de dificuldade, **o autor decide** (precedente do Eco). — `boss_probe
  -- --party=5 --comp=...,bishop:batalha --trials=40 --boss=boss_choir_heart --why`.
- **AC4-13 (teia, §6.5)** `web_probe.tscn -- --level=55`: média e cada build dentro de `WEB_GAIN_LATE[55]`; F-LA1 `G_acc ≤ 0,08` no 55. —
  `_check_web_strength`.
- **AC4-14 (assinaturas)** cada assinatura nova: dano certo (dentro/fora, coberto/descoberto, dividido por N, canal quebrado, `on_creep`
  só em quem está na biomassa); som de aviso existe; cor pela gramática; não esquivável pela AGI. — `_check_act4_signatures`,
  `_check_boss_sig_rules`.
- **AC4-15 (recompensas, §8)** conjunto/híbrido/acessório 55 para as 24 builds na cor "quitina e âmbar" (`ACT4_COLORS`); tier 54 cai de
  monstro 52+ e não antes; joia "da Semeadura" entre a comum 54 e o lendário 55; todo troféu tem receita; preset 50 abre no Forte com
  grupo de 4. — `_check_act4_rewards`, `_check_legendary_accessories`, `_check_start_presets`.
- **AC4-16 (missões e fim, §5)** Q4-01..Q4-33 e Q4-R01..R03 existem com **esses códigos** (`QuestCodes.CODES`); ≥ 10 não repetíveis
  na faixa; `hx4_mother` + `hx4_epilogue` → S4 e tela "Fim do Ato IV". — `_check_quest_codes`, `_check_act4_quests` + `-- --autostart=<c>
  --act_end_shot=<png>`.
- **AC4-17 (bots, §7.3)** `sim_probe.tscn -- --ticks=18000 --census`: `CREEP` < 25% do tempo fora de luta; ≥ 1 nó quebrado por hora em cada
  campo só por bots; **`_check_bot_synapse_focus`**: bando fixo de teste (Sinapse + 4 Roedores, nível 52) contra grupo de 4 bots
  (Guardião, Sacerdote, Executor, Fogo), 20 rodadas com sementes fixas: o 1º alvo dos 2 DPS é a sinapse em **≥ 90%** das rodadas e o
  tanque segura ≥ 3 dos Roedores. — sonda + `_check_bot_creep` + `_check_bot_synapse_focus`.
- **AC4-18 (originalidade)** revisão de nomes/silhuetas contra a lista proibida da §0 (nenhum nome do Warhammer; sem tirano bípede de
  4 braços com foices, crista em leque, roxo + osso) — evidência: folha `lineup.tscn -- --mobs=...` dos 6 famílias × 3 ninhadas,
  sinapses, nós e chefes **aprovada pelo autor**.
- **AC4-19 (desempenho, §11)** WP0 fechado (check `performance da simulação` ≤ limite decidido); `sim_probe --phases --map=field_living`
  ≤ 10 ms/tick, fase `creep` ≤ 0,3 ms médio; `--census` dentro dos tetos da §11.2; 0 alocação no tick; `--perf --perf_at=<hub>` e
  `--soak=300 --soak_map=field_living` sem trecho < 25 FPS.
- **AC4-20 (apresentação)** biomassa visível nos tons do chão (sem cor de perigo), borda tracejada no contraste alto, fio do `elo` ≤ 24,
  `BuffLooks` dos 4 status novos; foto `-- --autostart=<c> --creep_shot=<pasta>` (flag nova) aprovada pelo autor. — `_check_creep_view`
  (só dados: plano por mapa, textura `w × h`).
- **AC4-21 (som e carregamento, §10)** `_check_music` (7 mapas), `Sfx.VOL` completo, `_check_living_routes` com o Forte,
  `_check_loading_art` com os 7 `.jpg` e os 4 chefes; `SMOKE SOM:` mostra o passo úmido.
- **AC4-22 (DoD)** `--import` + suíte 0 failed + smokes das 8 classes (`-- --autostart=<c>` e `--preset=50`) 0 `SCRIPT ERROR`; export +
  smoke do .exe; `docs/DESIGN.md`, README e o manual (`conteudo.md`, `desempenho.md`) atualizados com biomassa, sinapse e o ato.

## 14. Riscos

| # | Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|---|
| R1 | **Desempenho**: o check da sim já falha no master (47,0 s vs 43,1 s); 7 mapas + biomassa + bandos ×1,5 pioram | alta | alto | **WP0 primeiro** (§11.1); orçamento da §11.2; tetos de vivos e lacaios por mapa; `CREEP_TICK_S`/`CREEP_EFFECT_S` como válvula; `SWARM_SPAWN_MULT` pode cair para 1,0 sem mudar a regra |
| R2 | **Slot de Blender** (2 agentes, 1 Fable): 4 zonas + 3 salões + ~25 modelos é o caminho crítico | alta | alto | stand-ins seguram WP3/WP8/WP9; visual 55 = 0 malha nova (§8.3); ninhadas = peças sobre a mesma base; 3ª masmorra já cortada (D3) |
| R3 | **Biomassa ilegível ou feia** no chão (briga com manchas, estrada, cor de perigo) | média | médio | plano próprio a 15,5 mm (§7.4), tons do chão (D14), revisão por foto (AC4-20) antes de espalhar nos campos; o mapa de teste do WP-C vem primeiro |
| R4 | **Biomassa frustrante**: lentidão + dreno parece punição, não tática | média | médio | dreno com piso de 10% (não mata), faixas da §7.7, `band_probe` mede vida perdida (AC4-07); `CREEP_DRAIN_PCT` 0 é um botão válido |
| R5 | **Ferino confuso** (o bando "some" e o jogador não entende) | média | baixo | som de silêncio + olhos apagados (§10.2/§7.4), dica no texto da 1ª missão com sinapse (Q4-09), bots falam "mata o saco brilhante!" |
| R6 | **Bots presos ou lentos** na biomassa e nos nós (stuck, grupo que não anda) | média | médio | WP9 com `stuck_probe` e `sim_probe --census` (`CREEP`); desvio de rota é opcional (§7.3 **(?)**); nó não puxa o bot para fora do grupo |
| R7 | **Dificuldade da ninhada III** acima do aceitável (54–55 vira muro) | média | médio | `BROOD_MODS` com faixa 1,0–1,5 e alvo próprio no AC4-07; o autor decide se aceita (precedente do Eco) |
| R8 | **Originalidade**: o tema puxa para silhuetas conhecidas | média | alto | lista proibida (§0), mistura inseto + fungo + coral, AC4-18 com folha aprovada pelo autor antes do WP7 fechar |
| R9 | **Mudança de esquema** (`creep_node`, talvez `family`) quebra catálogo/save | baixa | médio | `CatalogUtil.fill` acusa chave errada (`_check_catalog_keys`); biomassa não vai ao save (D7); `catalog_dump` antes/depois |
| R10 | **DEFEND fora do cerco** (Q4-02) precisa de regra nova | média | baixo | WP5 escolhe o menor caminho (§5 **(?)**): Forte em `SIEGE` com 1 trecho ou 1 linha no `RaidSystem` |
| R11 | **Música CC0** insuficiente para 7 temas | média | baixo | reuso escrito na §10.1 |
| R12 | **Códigos de missão** mudam se o catálogo for reordenado | baixa | baixo | tabela congelada + gerador que só acrescenta (já feito); AC4-16 confere os códigos do ato |
| R13 | **Escopo**: 2 agentes por vez deixam o ato longo (~16–20 dias de agente) | alta | médio | ondas com aprovação; itens **(?)** cortáveis (§12); D3 (b) e malhas 55 próprias ficam fora |

---

## 15. Perguntas abertas

Decididas nesta rodada (2026-11-27): D1–D15 (todas na recomendada); visual dos lendários 55 = **opção (a)**, malha do 50 na cor
"quitina e âmbar"; códigos de missão em **todos os atos**, já no jogo (janela, rastreador, NPC).

**Resposta do usuário (2026-11-27, "do it")**: todas ficam na **opção recomendada** abaixo (1 campo `family`; 2 Forte em `SIEGE`;
3 piso de 10%; 4 o WP3 confirma ou corta e avisa; 5 manter só se barato; 6 o limite novo volta ao autor com a medida; 7 nomes
continuam placeholder até o narrative-director propor; 8–10 decididos no WP correspondente; 11 commit só quando o autor mandar).

Lista original:
1. **Família de monstro** (§6.6, WP3): campo novo `MonsterDef.family` (mudança de esquema; recomendado: claro, serve à carta, à quest e
   à sonda) ou prefixo do id (sem esquema, mais frágil)?
2. **DEFEND do Forte** (§5, WP5): Forte em `MapsCatalog.SIEGE` com um trecho só (reusa tudo, recomendado) ou 1 linha nova no
   `RaidSystem` para contar DEFEND sem cerco?
3. **Dreno da biomassa** (D8/§7.1.3): piso de 10% (recomendado, não mata) ou dreno até a morte?
4. **Mecânicas (?) do §3** (WP3): Camponês Tomado solta Roedores na morte, Boca-de-Raiz Antiga invoca, Nó cospe lacaios, Sinapse-Elo
   puxa bando órfão: confirmar ferramenta ou cortar? (recomendado: o WP3 confirma; sem ferramenta, corta e avisa).
5. **Desvio de biomassa nos bots** (§7.3, WP9): manter se for barato, cortar se o custo de rota passar do orçamento?
6. **WP0**: se o check de desempenho não voltar a 40 s, o autor aceita um limite novo (com a medida escrita)?
7. **Nomes finais** (D1): Grande Fome, Enxame Vivo, Coro Faminto, Verdália, Forte Semeadura, chefes, títulos e epíteto "da Colheita
   Guardada" — narrative-director propõe, o autor decide.
8. **Materiais provisórios do tier 48** de Kharzun: trocar por Quitina/Glândula no 50+ (§3.3) ou deixar?
9. **Arte de carregamento com biomassa** (§10.4): vale o custo no `loading_art.py`?
10. **Raide**: dá algo visível além do título e da Pétala de Quitina (aura, insígnia)?
11. **Commit dos códigos de missão** (Atos I–III, já prontos e testados): quando o autor mandar.
