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
- Druida Lobo: armadura das formas (lobo/alfa) como no Ato III, se couber; senão fica para a onda 2.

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
| `ber_e60` | Berserker Executor — Carrasco da Aliança | Clãs livres de Kharzun / chifre e presa | Capuz de carrasco cinza, testeira e queixeira de bronze com duas presas, dois chifres de clã (o direito serrado, tampa de latão) | Ombreira grande só no esquerdo (duas lâminas + três presas), **as cinco fitas voando da borda dela**; calota de ferro no direito | Placa redonda de barriga com fresta acesa; avental cinza |
| `bis_s60` | Bispo Sacerdote — Véu da Concórdia | Lumeria / placa de porcelana com laço de seda | Véu cinza claro, diadema de bronze com a placa na testa, auréola de latão em pé atrás da cabeça; **as cinco fitas caem da auréola** | Duas lâminas de bronze; braseiro de vigília no esquerdo | Túnica = pano cinza (tint2), bronze só nas placas |
| `dru_w60` | Druida Lobo — Matilha da Concórdia | Elfos / folha | Meio-elmo de bronze em cabeça de lobo (olhos de brasa), crina de cinco folhas élficas; **as cinco fitas = cauda de vento atrás do elmo** | Três folhas de bronze sobrepostas, gola de pelo cinza | Armadura das formas (lobo/Alfa) fica para a onda 2: cai na do 50 na cor do 60 |
| `ran_c60` | Ranger Caçador — Batedora das Cinco Bandeiras | Clãs livres de Kharzun / presa | Capuz curto cinza, pala de bronze com duas presas pequenas, UMA presa grande de lado no lugar da pena | Ombreira de bronze com presas só no esquerdo | Aljava de bronze: **cinco flechas com penas nas cinco cores + as cinco fitas na boca dela** |
| `ass_l60` | Assassino Lâminas — Ferrão da Concórdia | Semeadura / gota de âmbar em garras de quitina | Capuz justo cinza, meia-máscara de bronze, crista de três placas (casca de besouro), âmbar na testa | Ferrão de duas lâminas de bronze | Três gotas de âmbar na bandoleira; **as cinco fitas voam do nó do lenço na nuca** (por cima da capa) |
| `ele_f60` | Elementalista Fogo — Braseiro da Última Manhã | Aurora / meio-sol nascente | Cabelo solto, coroa de bronze com braseiro de ferro no alto, meio-sol na testa; **as cinco fitas caem do aro da coroa** | Prato de bronze com um braseiro pequeno em cada ombro | Túnica = pano cinza (tint2); gola larga de bronze |
| `nec_i60` | Necromante Invocador — Guardião das Cinzas | Lumeria / porcelana (urna com faixa de seda) | Capuz alto cinza caindo para trás, arco de bronze em volta do rosto com placa de porcelana; **as cinco fitas (de luto) na ponta do capuz** | Urna de porcelana de pé no esquerdo; três lâminas de bronze no direito | Sem caveira (AC5-18): carrega as cinzas dos que caíram; duas urnas no cinto |

**Notas da onda 1 (2026-12-03)**: cores por build em `GearCatalog.ACT5_VISUALS` (base `ACT5_COLORS`); classes de pano vestem a
túnica em `tint2` (cinza) e o bronze fica nas placas. As cinco fitas têm cor fixa (`concordia_kit.RIBBONS`: Aurora marfim, elfos
verde-sálvia, Kharzun tijolo, Lumeria azul-lilás, Semeadura ocre). 4 malhas por build no `_a5`. Check `_check_leg60_visuals`.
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
