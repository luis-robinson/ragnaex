# Ato V — Conjuntos lendários do nível 60 (visual próprio por build)

> **Status**: Aprovado pelo usuário em 2026-12-03 (GDD `ato5-tributo-55-60.md` §15 #3 = SIM). Em construção (onda 1).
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
