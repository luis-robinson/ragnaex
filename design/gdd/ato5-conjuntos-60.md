# Ato V — Conjuntos lendários do nível 60 (visual próprio por build)

> **Status**: Aprovado pelo usuário em 2026-12-03 (GDD `ato5-tributo-55-60.md` §15 #3 = SIM). Onda 1 + revisão 1 no master; ondas 2 e 3 e a passada de silhueta construídas (2026-12-03, §9-§11), aguardando revisão do usuário.
> **Pai**: [`ato5-tributo-55-60.md`](ato5-tributo-55-60.md) §8.3 · **Molde**: lendários do 50 (`ato3-lendarios-50.md` §3.5/§8).

## 1. Visão geral
Cada uma das 24 builds ganha uma malha nova para o conjunto lendário do nível 60 (no lugar da "6ª cor na malha do 50" do §8.3).
As malhas vão num **kit extra** `kit_<classe>_<sexo>_a5.glb`, como o `_a3` do Ato III; o kit principal não ganha malha (teto de 200).

## 2. Fantasia
"A última armadura da aliança": a build mantém a identidade da classe e veste **placas de bronze escurecido + pano cinza de brasa**,
com **um símbolo pequeno de um dos cinco povos** da Concórdia e as **cinco fitas** (cinco cores apagadas) num ponto que se lê de cima.

## 3. Regras
- Estilo `<pre>_<b>60` (ex.: `pal_g60`), `ACT5_SETS` no `<classe>_sets.py`, motivos num módulo próprio (`tools/blender/concordia_kit.py`).
- Símbolos dos povos: Aurora = sol · elfos = folha · clãs livres de Kharzun = chifre/presa · Lumeria = porcelana/seda ·
  Semeadura = âmbar/quitina. Um por build (escolha do modelador, registrada na tabela §6).
- Cores: `GearCatalog.ACT5_COLORS` (bronze escurecido; destaque cinza de brasa; brilho = brasa baixa, nunca vermelho saturado).
- Cabeça e ombros primeiro (câmera de cima); peça de ombro por fora da cabeça chibi; casca de elmo engrossa para fora.
- **Originalidade (AC5-18)**: nada de caveira, estrela de 8 pontas ou formas do Warhammer; o símbolo do deus **não** vai em conjunto de jogador.
- Jogo: `KitModel` reconhece o sufixo `_a5` (estilos que terminam em `60`); `GearCatalog.ACT5_VISUALS["<classe>_<build>"]` =
  estilo/ícone/cor/destaque/brilho; sem o arquivo `_a5` o boneco cai no visual do 50 (`_a3`) e depois no do 30.
- Druida Lobo: armadura das formas (lobo/alfa) como no Ato III: `druid_sets.ACT5_FORM` + `form_armor5` (`frm_dru_w60_*` no
  `form_wolf` e no `form_alpha`, postas DEPOIS da conta de chão: clipes iguais). Feita na revisão da onda 1 (§7).

## 4. Ondas
1. Uma build por classe: `pal_g60`, `ber_e60`, `bis_s60`, `dru_w60`, `ran_c60`, `ass_l60`, `ele_f60`, `nec_i60` (em andamento).
2. Segunda build de cada classe. 3. Terceira build de cada classe. 4. Armas despertas do 60 (se o usuário quiser; hoje a arma continua a do 50).
Depois das duas primeiras da onda 1: folhas de prévia + lineup na câmera do jogo para revisão.

## 5. Critérios de aceitação
- `_check_leg60_visuals`: toda build da onda tem estilo, entrada em `ACT5_VISUALS`, ícone, malhas no `_a5` e queda para o 50 sem o arquivo.
- Kit principal inalterado (< 200 malhas); `_a5` ≤ ~18 malhas por classe.
- Lineup `--tiers --levels=50,60 --view=game` sem peça atravessando o corpo; foto em `production/qa/evidence/ato5/sets60/`.
- Revisão de originalidade (AC5-18) anotada nas notas do agente.

## 6. Tabela das builds (preenchida na construção)
| Estilo | Build | Povo/símbolo | Peça de cabeça | Ombros | Observação |
|---|---|---|---|---|---|
| `pal_g60` | Paladino Guardião — Muralha das Cinco Bandeiras | Aurora / meio-sol nascente (5 raios) | Elmo fechado de bronze, fresta em T acesa, crista de meio-sol de orelha a orelha; **as cinco fitas = cortina da nuca do elmo** | Três lâminas + ameia de bronze em pé na borda de fora, com seteira acesa | Meio-sol no peito e nas costas; tabardo cinza |
| `ber_e60` | Berserker Executor — Carrasco da Aliança | Clãs livres de Kharzun / chifre e presa | Capuz de carrasco cinza com **calota de bronze cobrindo o alto inteiro** (aba de latão, crista de 5 rebites, placa de nuca), testeira e queixeira de bronze com duas presas, dois chifres de clã (o direito serrado, tampa de latão) | Ombreira grande só no esquerdo (duas lâminas + três presas), **as cinco fitas voando da borda dela**; calota de ferro no direito | Placa redonda de barriga com fresta acesa; avental cinza |
| `bis_s60` | Bispo Sacerdote — Véu da Concórdia | Lumeria / placa de porcelana com laço de seda | Véu cinza claro sob uma **calota de bronze em gomos** (nervuras de latão, botão de porcelana, placas de têmpora), diadema de bronze com a placa na testa, auréola de latão em pé atrás da cabeça; **as cinco fitas caem da auréola** | Duas lâminas de bronze; braseiro de vigília no esquerdo | Túnica = pano cinza (tint2), bronze só nas placas |
| `dru_w60` | Druida Lobo — Matilha da Concórdia | Elfos / folha | Meio-elmo de bronze em cabeça de lobo (olhos de brasa), crina de cinco folhas élficas; **as cinco fitas = cauda de vento atrás do elmo** | Três folhas de bronze sobrepostas, gola de pelo cinza | Formas (lobo e Alfa): `frm_dru_w60_*` = testeira de bronze com olhos de brasa, crina de cinco folhas élficas pela espinha, gorjal com gola de pelo cinza, três lâminas de bronze no lombo, folhas de bronze nos ombros, grevas, **as cinco fitas = cauda de vento atrás da barda** |
| `ran_c60` | Ranger Caçador — Batedora das Cinco Bandeiras | Clãs livres de Kharzun / presa | Capuz curto cinza com **calota de bronze no alto** (costura de latão, placa de nuca; onda 2, §8.1), pala de bronze com duas presas pequenas, UMA presa grande de lado no lugar da pena | Ombreira de bronze com presas só no esquerdo | Aljava de bronze: **cinco flechas com penas nas cinco cores + as cinco fitas na boca dela** |
| `ass_l60` | Assassino Lâminas — Ferrão da Concórdia | Semeadura / gota de âmbar em garras de quitina | Capuz justo cinza com **calota de bronze no alto** (aba de latão, têmporas e nuca de bronze; onda 2, §8.1), meia-máscara de bronze, crista de três placas (casca de besouro), âmbar na testa | Ferrão de duas lâminas de bronze | Três gotas de âmbar na bandoleira; **as cinco fitas voam do nó do lenço na nuca** (por cima da capa) |
| `ele_f60` | Elementalista Fogo — Braseiro da Última Manhã | Aurora / meio-sol nascente | Cabelo solto pelos lados, **coroa alta de bronze com calota e quatro pontas em pé**, braseiro de ferro no alto, meio-sol na testa; **as cinco fitas caem do aro da coroa** | Prato de bronze com um braseiro pequeno em cada ombro | Túnica = pano cinza (tint2); gola larga de bronze |
| `nec_i60` | Necromante Invocador — Guardião das Cinzas | Lumeria / porcelana (urna com faixa de seda) | Capuz alto cinza caindo para trás com **manga de bronze em volta do cone, testeira e placas de têmpora**, arco de bronze em volta do rosto com placa de porcelana; **as cinco fitas (de luto) na ponta do capuz** | Urna de porcelana de pé no esquerdo; três lâminas de bronze no direito | Sem caveira (AC5-18): carrega as cinzas dos que caíram; duas urnas no cinto |
| `pal_c60` | Paladino Cruzado — Juramento da Folha de Bronze | Elfos / folha | Elmo aberto de bronze (nasal, bochechas), **duas asas em folha de bronze** abrindo para os lados e para trás, folha verde em pé na testa | Três lâminas + uma folha de bronze em pé na borda de fora | **As cinco fitas num mastro curto de latão nas costas**, em leque acima da cabeça, folha élfica na ponta; folha no peito e no tabardo |
| `ber_g60` | Berserker Carniceiro — Casca-Dura da Aliança | Semeadura / âmbar e quitina | Elmo de bronze em casca de besouro (costura de quitina), **duas mandíbulas de besouro-veado** saindo da testa, âmbar entre elas; **as cinco fitas = penacho no alto do elmo** | Três cascas (bronze, quitina, bronze) com gota de âmbar e espinho de quitina | Faixas de casca na barriga, escarcelas de casca |
| `bis_i60` | Bispo Inquisidor — Mitra do Último Meio-Dia | Aurora / meio-sol nascente | Véu cinza sob uma **mitra alta de bronze** (duas placas em ponta, calota, arestas de latão, brasa no vão) com o meio-sol na frente; **as cinco fitas = ínfulas da mitra** | Duas lâminas de bronze com um meio-sol em pé | Túnica cinza (tint2), gola larga e escapulário de bronze com o sol |
| `dru_b60` | Druida Urso — Guarda do Âmbar | Semeadura / âmbar e quitina | Meio-elmo de bronze em cabeça de urso (focinho curto, orelhas redondas, olhos de brasa), **três gotas de âmbar em fila no alto**, escamas de quitina na nuca | Ombros largos de duas cascas (bronze, quitina) com gota grande de âmbar; **as cinco fitas voam do ombro direito** | Urso: `frm_dru_b60_*` (`_bear_armor5`) = testeira e focinheira de bronze, âmbar na testa, três cascas largas no lombo com âmbar, gorjal com gola de pelo, **as cinco fitas atrás da barda**; clipes do `form_bear.glb` idênticos (300/300 canais). Ent segue na armadura do 50 |
| `ran_a60` | Ranger Atirador — Vigia da Folha | Elfos / folha | **Chapéu de ferro em bronze** (copa com nervuras, aba larga: de cima um disco de bronze), folha élfica grande no lugar da pena, óculos de mira de latão; **as cinco fitas na faixa do chapéu**, por cima da aba | Ombreira de bronze com duas folhas só no esquerdo | Bandoleira com cartuchos de latão, polvorinho de bronze |
| `ass_d60` | Assassino Duelista — Laurel da Concórdia | Elfos / folha | Touca cinza com calota de bronze e **coroa de louros** (folhas de bronze e verdes alternadas), dominó de bronze com olhos de brasa | **Meia-capa cinza no ombro esquerdo com broche de folha e as cinco fitas**; duas folhas de bronze no direito | Colete abotoado de latão, gorjal de bronze |
| `ele_g60` | Elementalista Gelo — Âmbar do Último Inverno | Semeadura / âmbar e quitina | Cabelo solto, coroa de bronze com calota e **leque de cinco cristais de âmbar** em garras de quitina (aleta de bronze atrás de cada um), âmbar na testa; **as cinco fitas caem da base do leque** | Prato de bronze com uma gota grande de âmbar | Túnica cinza (tint2), gola larga de bronze com filete de quitina |
| `nec_c60` | Necromante Ceifador — Ceifeiro dos Clãs | Clãs livres de Kharzun / chifre e presa | Capuz cinza com **calota de bronze** (rebites), bico de bronze sobre a testa, duas presas emoldurando o rosto, **dois chifres de clã varrendo para trás**; **as cinco fitas de luto na ponta do chifre esquerdo** | Chifre grande em pé num prato de bronze no esquerdo; três lâminas no direito | Sem caveira (AC5-18); presas cruzadas no peito e no cinto, farrapos na gola |
| `pal_t60` | Paladino Templário — Alvorada do Juízo | Aurora / meio-sol | Elmo-balde de bronze de **topo chato**, cruz de latão; **meio-sol grande de bronze em pé atrás da cabeça**, as cinco fitas penduradas do horizonte dele | Quadradas, duas lâminas e um raio em pé | Tabardo largo cinza com meio-sol |
| `ber_m60` | Berserker Punhos — Javali da Aliança | Clãs livres de Kharzun / presa | Meio-elmo com queixada e **duas presas de javali enormes** para fora e para cima; **rabo de cavalo alto** em argolas, as cinco fitas na ponta | Nus, argola de bronze no braço | Manoplas redondas de bronze com presas nos nós |
| `bis_b60` | Bispo Batalha — Canga dos Clãs | Clãs livres de Kharzun / chifre | Celada aberta com **dois chifres de touro deitados para os lados** (contorno em T); as cinco fitas penduradas das argolas dos chifres | Três lâminas e uma presa | Colar de presas, escapulário de bronze |
| `dru_x60` | Druida Xamã — Folha do Último Outono | Elfos / folha | **Chapéu-folha** de bronze em amêndoa, ponta para a frente, talo curvo atrás com as cinco fitas; touca cinza por baixo | Duas folhas (bronze e verde) | Sem forma de lobo/urso (Pássaro segue no 50) |
| `ran_l60` | Ranger Lanceiro — Besouro da Semeadura | Semeadura / âmbar e quitina | Elmo de besouro-rinoceronte: **chifre de quitina em forquilha** para a frente e para cima, gota de âmbar | Esquerdo de três lâminas (bronze, quitina, bronze) | **Élitros de bronze em V nas costas**, as cinco fitas como asas de dentro |
| `ass_c60` | Assassino Corsário — Almirante do Último Baile | Lumeria / placa de porcelana com laço | **Bicorne de bronze atravessado**, pontas caídas, tope de porcelana; as cinco fitas na ponta esquerda; lenço cinza | Dragonas com franja de latão | Casaca cinza de abas compridas, alamares |
| `ele_r60` | Elementalista Raio — Meio-Dia Claro | Aurora / meio-sol | **Aro de bronze deitado** bem maior que a cabeça, cinco raios só na metade de trás (meio-sol visto de cima), uma fita por raio; cabelo à mostra, touca pequena, brasa no alto | Prato com meio-sol em pé | Túnica cinza, estola de bronze |
| `nec_s60` | Necromante Sombras (`necromancer_pestilento`) — Véu do Último Baile | Lumeria / placa de porcelana com laço | **Cone alto de bronze** inclinado para trás com aros de latão; véu cinza e as cinco fitas caindo da ponta; placa na testa | Prato; urna pequena no esquerdo | Túnica cinza, estola de bronze |

**Notas da onda 1 (2026-12-03)**: cores por build em `GearCatalog.ACT5_VISUALS` (base `ACT5_COLORS`); classes de pano vestem a
túnica em `tint2` (cinza) e o bronze fica nas placas. As cinco fitas têm cor fixa (`concordia_kit.RIBBONS`: Aurora marfim, elfos
verde-sálvia, Kharzun tijolo, Lumeria azul-lilás, Semeadura ocre; trocadas na revisão, §7). 4 malhas por build no `_a5`. Check `_check_leg60_visuals`.
Evidência: `production/qa/evidence/ato5/sets60/` (`preview/` Blender, `lineup/` jogo 50 x 60).

## 7. Revisão da onda 1 (decisões do usuário, 2026-12-03)
- **Bronze mais dourado/oliva**: o bronze lia como marrom/cobre no toon; puxar para amarelo-oliva (vale para `ACT5_COLORS` e para as
  cores por build de `ACT5_VISUALS`).
- **Mais bronze na cabeça** das classes de pano (Bispo, Elementalista, Necromante) e no capuz do Berserker: de cima, todo conjunto lê "bronze".
- **Símbolos equilibrados**: as ondas 2 e 3 favorecem elfos e Semeadura para fechar ~5 builds por povo (onda 1: Aurora 2, Lumeria 2,
  Kharzun 2, elfos 1, Semeadura 1).
- **Fitas mais vivas**: as cinco cores mais saturadas (nunca vermelho de aviso).
- **Formas do Druida agora**: armadura de lobo/alfa do `dru_w60` antes da onda 2.
- Onda 1 mesclada no master (2026-12-03); os ajustes acima entram por cima dela.

### 7.1 O que mudou (revisão construída em 2026-12-02, worktree `act5-sets60b`)
- **Bronze** (`tint`): matiz de ~36° (marrom-cobre no toon) para ~44-50° (amarelo-oliva), mesma claridade. Pano (`tint2`) e
  brasa (`tint_glow`) não mudaram. `concordia_preview.PALETTE` espelha.

  | | antes | depois |
  |---|---|---|
  | `ACT5_COLORS[0]` | 0,58 / 0,44 / 0,24 | 0,58 / 0,505 / 0,27 |
  | `pal_g60` | 0,60 / 0,46 / 0,25 | 0,60 / 0,525 / 0,28 |
  | `ber_e60` | 0,54 / 0,40 / 0,22 | 0,52 / 0,455 / 0,24 |
  | `bis_s60` | 0,64 / 0,50 / 0,28 | 0,64 / 0,565 / 0,32 |
  | `dru_w60` | 0,56 / 0,44 / 0,24 | 0,53 / 0,50 / 0,27 (o mais oliva: elfos) |
  | `ran_c60` | 0,58 / 0,45 / 0,25 | 0,57 / 0,50 / 0,27 |
  | `ass_l60` | 0,50 / 0,38 / 0,22 | 0,48 / 0,43 / 0,24 |
  | `ele_f60` | 0,62 / 0,46 / 0,24 | 0,62 / 0,535 / 0,27 |
  | `nec_i60` | 0,52 / 0,40 / 0,26 | 0,51 / 0,46 / 0,28 |
- **Cabeça de bronze**: `bis_s60` calota em gomos + têmporas; `ele_f60` coroa alta com calota e pontas; `nec_i60` manga de
  bronze no cone do capuz + testeira + têmporas; `ber_e60` calota no alto inteiro do capuz + placa de nuca (tabela §6).
- **Fitas** (`concordia_kit.RIBBONS`): Aurora 0,86/0,83/0,73 -> 0,98/0,93/0,72 · elfos 0,34/0,52/0,33 -> 0,20/0,64/0,30 ·
  Kharzun tijolo 0,63/0,33/0,22 -> **vinho-ameixa** 0,52/0,17/0,40 (o tijolo saturado caía no laranja/vermelho de aviso;
  matiz ~325°, escuro, longe do carmim `FxManager.DANGER` e da lava) · Lumeria 0,40/0,45/0,70 -> 0,30/0,42/0,92 ·
  Semeadura ocre 0,78/0,55/0,15 -> amarelo-mel 0,96/0,76/0,12 (mais claro que o latão dos filetes).
- **Formas do Druida**: `druid_sets.form_armor5` / `ACT5_FORM` (lobo) e o mesmo laço no `druid_ancestral` (Alfa); 6 malhas
  `frm_dru_w60_<slot>_<osso>` em cada forma; os 300 canais de animação de `form_wolf.glb` e `form_alpha.glb` saíram idênticos.
  Ent, Pássaro e urso seguem na armadura do 50 na cor do 60. `_check_druid_builds` voltou a exigir a malha do 60.
- **Plano dos símbolos (ondas 2 e 3, 16 builds; alvo ~5 por povo, hoje Aurora 2, Lumeria 2, Kharzun 2, elfos 1, Semeadura 1)**:
  onda 2 = elfos 3, Semeadura 3, Aurora 1, Kharzun 1; onda 3 = elfos 1, Semeadura 1, Aurora 2, Lumeria 2, Kharzun 2
  (total: elfos 5, Semeadura 5, Aurora 5, Kharzun 5, Lumeria 4). Proposta por build, a confirmar no começo de cada onda:
  onda 2: `pal_c60` elfos, `ber_g60` Semeadura, `bis_i60` Aurora, `dru_b60` Semeadura, `ran_a60` elfos, `ass_d60` elfos,
  `ele_g60` Semeadura, `nec_c60` Kharzun; onda 3: `pal_t60` Aurora, `ber_m60` Kharzun, `bis_b60` Kharzun, `dru_x60` elfos,
  `ran_l60` Semeadura, `ass_c60` Lumeria, `ele_r60` Aurora, `nec_s60` Lumeria.
- Evidência: `production/qa/evidence/ato5/sets60/rev1/` (`preview/` Blender, `lineup/` jogo 50 x 60 na câmera do jogo e de
  perto, `forms/` lobo e Alfa 50 x 60).

## 8. Pendente para o usuário (revisão 1 da onda 1, 2026-12-03)
- **Fita de Kharzun**: a revisão trocou o tijolo por **ameixa escuro** (matiz ~325°), porque um tijolo saturado cai no
  vermelho/laranja de aviso (`FxManager.DANGER`). Aceitar o ameixa ou voltar ao tijolo apagado — a decidir.
- **Capuz do Ranger (`ran_c60`) e do Assassino (`ass_l60`)**: de cima ainda leem cinza (não estavam na lista do §7). Dar a eles o
  mesmo tratamento de bronze na cabeça — a decidir.
- **Commit da revisão 1** e **início da onda 2** (plano de símbolos §7.1: elfos 3, Semeadura 3, Aurora 1, Kharzun 1) aguardam o usuário.
- Evidência da revisão 1: `production/qa/evidence/ato5/sets60/rev1/` (`sheet_game_50_60.png`, `sheet_close_50_60.png`, formas do Druida).

### 8.1 Decidido (usuário, 2026-12-03, sessão 2)
- Fita de Kharzun: fica o **ameixa escuro**.
- Capuz do Ranger (`ran_c60`) e do Assassino (`ass_l60`): **ganham bronze na cabeça**, na mesma passada da onda 2.
- Onda 2 **começa** com o plano de símbolos do §7.1 (`pal_c60` elfos, `ber_g60` Semeadura, `bis_i60` Aurora, `dru_b60` Semeadura,
  `ran_a60` elfos, `ass_d60` elfos, `ele_g60` Semeadura, `nec_c60` Kharzun).
- Revisão 1: commit + push junto com o WP8 quando a suíte passar.

## 9. Onda 2 (construída em 2026-12-03, worktree `act5-sets60w2`)
- 8 builds (tabela §6): `pal_c60`, `ber_g60`, `bis_i60`, `dru_b60`, `ran_a60`, `ass_d60`, `ele_g60`, `nec_c60`; símbolos conforme o §8.1
  (elfos 3, Semeadura 3, Aurora 1, Kharzun 1; total até aqui: elfos 4, Semeadura 4, Aurora 3, Kharzun 3, Lumeria 2).
- Cada `kit_<classe>_<sexo>_a5.glb` tem agora 8 malhas (2 builds x 4; teto ~18). Cores por build em `GearCatalog.ACT5_VISUALS`
  (bronze dourado/oliva da revisão 1; `concordia_preview.PALETTE` espelha).
- **Capuz do Ranger e do Assassino (§8.1)**: `concordia_kit.cap` = calota de bronze um pouco mais estreita e mais alta que o capuz
  (sai dele do meio da cabeça para cima, sem borda serrilhada), com aba de latão; usada em `ran_c60`, `ass_l60`, `ass_d60` e `nec_c60`.
- **Urso do Druida**: `druid_sets._bear_armor5` (ramo `bear` da `form_armor5`, `ACT5_FORM["dru_b60"] = "bear"`), posta depois da conta
  de chão; `form_bear.glb` reexportado com os 300 canais de animação idênticos. Ent, Pássaro: armadura do 50 na cor do 60.
- Originalidade (AC5-18): sem caveira, sem estrela de 8 pontas (o sol é sempre o meio-sol de 5 raios), sem o símbolo do deus.
- Checks: `_check_leg60_visuals` exige 16 estilos (2 por classe), os 8 da onda 2 e a armadura `frm_dru_b60_*` no urso.
- Evidência: `production/qa/evidence/ato5/sets60/wave2/` (`preview/` Blender; `lineup/` jogo 50 x 60: `sheet_game_50_60.png`,
  `sheet_close_50_60.png`, urso `druid_guardiao_verde_50_60_game_bear.png`).
- Feito (2026-12-04): parágrafo "Ato V, lendários do nível 60" no `modelos.md`. A onda 3 e a passada de silhueta estão nos §10 e §11.

## 10. Passada de silhueta (decisão do usuário, 2026-12-03; worktree `act5-sets60w2`)
Problema: na câmera do jogo a maioria das cabeças do 60 lia como a mesma cúpula de bronze oliva. Regra nova, sem mudar as do §3/§5:
cada build tem de ser reconhecida **só pelo contorno** (preenchimento chapado, câmera de 52°), o bronze continua a leitura dominante
mas a área varia (aba, coroa, faixa, armação aberta, pano à mostra), e as cinco fitas entram no contorno quando ajuda.
- Ferramenta: `blender -b --factory-startup --python tools/blender/concordia_silhouette.py -- --out=<pasta ABSOLUTA> [--styles=a,b] [--cols=8] [--name=silhouette]`
  (linha de cima de frente, de baixo de costas). `concordia_kit.cap(..., wide=)` = faixa de bronze em vez de calota; `concordia_kit.cut`.
- O que mudou (só a cabeça, salvo nota), nota = contorno / bronze / povo (0-2 cada):

  | Estilo | Mudança | Nota |
  |---|---|---|
  | `pal_g60` | leque do meio-sol maior, de orelha a orelha | 2/2/2 |
  | `ber_e60` | chifre inteiro bem mais comprido e aberto | 1/2/2 |
  | `bis_s60` | sem mudança (o aro de contas já sai do contorno; o mais fraco da onda 1) | 1/2/1 |
  | `dru_w60` | orelhas de lobo altas e abertas | 2/2/2 |
  | `ran_c60` | calota só na metade da frente (boné), pala comprida, ponta do capuz comprida de pano, presa grande de lado | 2/1/2 |
  | `ass_l60` | faixa de bronze (pano dos lados) + **cauda de ferrão** em gomos por cima da cabeça, bulbo de âmbar | 2/1/2 |
  | `ele_f60` | braseiro grande no alto de uma haste (tocha), pontas da coroa abertas | 2/2/2 |
  | `nec_i60` | ponta do capuz comprida para trás | 1/1/2 |
  | `pal_c60` | asas-folha maiores e mais abertas | 2/2/2 |
  | `ber_g60` | pinças bem abertas, passam dos lados da cabeça | 2/2/2 |
  | `bis_i60` | mitra mais alta e larga no meio (pipa) | 2/2/2 |
  | `dru_b60` | orelhas redondas grandes | 1/2/1 |
  | `ran_a60` | aba bem mais larga, folha grande | 2/2/2 |
  | `ass_d60` | calota pequena só no alto, louros crescem até a nuca (duas asas de folha) | 2/1/2 |
  | `ele_g60` | leque aberto, cristais compridos | 2/2/2 |
  | `nec_c60` | sem mudança (dois chifres para trás já leem) | 2/2/2 |

- Formas do Druida: não mudaram (`form_*.glb` intactos; só a malha humana de `dru_w60`/`dru_b60`).
- Evidência: `production/qa/evidence/ato5/sets60/wave2b/` (`silhouette_before.png`, `silhouette_after.png` com as 24;
  `lineup/sheet_game_50_60.png`, `lineup/sheet_close_50_60.png`). Ícones dos 16 estilos refeitos.
- Fracos assumidos: `bis_s60`, `dru_b60`, `nec_i60`, `ber_e60` (contorno 1). `ele_f60`: a brasa do braseiro ficou um disco laranja
  grande visto de cima (é `tint_glow`, não vermelho de aviso; conferir no jogo).

## 11. Onda 3 (construída em 2026-12-03, worktree `act5-sets60w2`)
- 8 builds (tabela §6), desenhadas pelo contorno primeiro: `pal_t60`, `ber_m60`, `bis_b60`, `dru_x60`, `ran_l60`, `ass_c60`, `ele_r60`,
  `nec_s60`. Total de símbolos nas 24: elfos 5, Semeadura 5, Aurora 5, Kharzun 5, Lumeria 4.
- Notas (contorno / bronze / povo): `pal_t60` 2/2/2 · `ber_m60` 2/2/2 · `bis_b60` 2/2/2 · `dru_x60` 2/2/1 · `ran_l60` 1/2/2 (o chifre
  aponta para a câmera de frente) · `ass_c60` 2/2/1 · `ele_r60` 2/1/2 (cabelo da classe à mostra) · `nec_s60` 2/2/1.
- Cada `kit_<classe>_<sexo>_a5.glb` tem 12 malhas (3 builds x 4; teto 18). `dru_x60` não tem armadura de forma (o Xamã não vira lobo/urso).
- Escudos: `pal_t60`/`bis_b60` seguem com o escudo do 50 (ícone `*_60_offhand` por `shield_icons.tscn -- --set_level=60`).
- Check `_check_leg60_visuals`: 24 estilos, 3 por classe, os 8 da onda 3.
- Evidência: `production/qa/evidence/ato5/sets60/wave3/` (`preview/`, `lineup/` com `sheet_game_50_60.png` e `sheet_close_50_60.png`).
- Pendente: revisão do usuário; só o `idle` foi conferido contra furos; parágrafo do `modelos.md`.
