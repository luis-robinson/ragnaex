# Ato V — Conjuntos lendários do nível 60 (visual próprio por build)

> **Status**: Aprovado pelo usuário em 2026-12-03 (GDD `ato5-tributo-55-60.md` §15 #3 = SIM). Onda 1 construída (2026-12-03), aguardando revisão do usuário.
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
| `ran_c60` | Ranger Caçador — Batedora das Cinco Bandeiras | Clãs livres de Kharzun / presa | Capuz curto cinza, pala de bronze com duas presas pequenas, UMA presa grande de lado no lugar da pena | Ombreira de bronze com presas só no esquerdo | Aljava de bronze: **cinco flechas com penas nas cinco cores + as cinco fitas na boca dela** |
| `ass_l60` | Assassino Lâminas — Ferrão da Concórdia | Semeadura / gota de âmbar em garras de quitina | Capuz justo cinza, meia-máscara de bronze, crista de três placas (casca de besouro), âmbar na testa | Ferrão de duas lâminas de bronze | Três gotas de âmbar na bandoleira; **as cinco fitas voam do nó do lenço na nuca** (por cima da capa) |
| `ele_f60` | Elementalista Fogo — Braseiro da Última Manhã | Aurora / meio-sol nascente | Cabelo solto pelos lados, **coroa alta de bronze com calota e quatro pontas em pé**, braseiro de ferro no alto, meio-sol na testa; **as cinco fitas caem do aro da coroa** | Prato de bronze com um braseiro pequeno em cada ombro | Túnica = pano cinza (tint2); gola larga de bronze |
| `nec_i60` | Necromante Invocador — Guardião das Cinzas | Lumeria / porcelana (urna com faixa de seda) | Capuz alto cinza caindo para trás com **manga de bronze em volta do cone, testeira e placas de têmpora**, arco de bronze em volta do rosto com placa de porcelana; **as cinco fitas (de luto) na ponta do capuz** | Urna de porcelana de pé no esquerdo; três lâminas de bronze no direito | Sem caveira (AC5-18): carrega as cinzas dos que caíram; duas urnas no cinto |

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
