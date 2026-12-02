# Aparência ampliada — cabelos, barbas, cores e pele

**Estado:** **APROVADA PARA IMPLEMENTAR** (2026-11-28, aprovada como escrita pelo usuário) — decisões 1-5 do usuário no §9. **Implementada 2026-12-02** (malhas: `production/session-state/agent-looks-meshes.md`; código: `agent-looks-code.md`). Nota: o `kit_looks` sai com a skin de 18 juntas do kit genérico (não 19); o `KitModel` aceita quando o `head` tem o mesmo índice. Pendente do usuário: comprimento da barba `wizard`.
**Dono:** class-designer (dados/UI) + blender-modeler (Fable, malhas). Sistemas: `LooksCatalog`, `looks.py`, `KitModel.apply_look`, `char_create.gd`.

## 1. Visão geral

A Criação de personagem ganha **12 cabelos novos (24 no total)**, **6 barbas novas (10 + "Sem barba")**, paletas maiores
(cabelo/barba 14 → 24, olhos 10 → 16, marcas 7 → 12), **pele 9 → 18 tons** (12 naturais + 6 de fantasia) e um
**controle de tom** (mais claro / mais escuro) sobre a amostra escolhida de cabelo, barba, olhos e marcas.
O save não muda de formato: cada cor continua um hex final em `look`.

## 2. Fantasia do jogador

"Esse personagem é MEU." Num jogo de câmera alta, cabeça chibi enorme, o cabelo é a maior peça de identidade
visível de cima. Mais cortes e tons deixam o jogador se achar no meio de 66+ bots (que também sorteiam do catálogo novo).

## 3. Regras

### 3.1 Cabelos novos (12) — `LooksCatalog.HAIR`
| id | Nome | Forma (de cima importa mais) |
|---|---|---|
| `side_shave` | Raspado de lado | um lado rente, o outro com mecha longa caindo |
| `high_ponytail` | Rabo alto | rabo saindo do topo da cabeça, balança para trás |
| `long_braids` | Tranças longas | duas tranças até a cintura, na frente dos ombros |
| `mane` | Juba | volume grande e selvagem, pontas para todos os lados |
| `updo` | Penteado preso | coque baixo elegante + franja lateral |
| `wavy` | Ondulado | comprido com ondas largas até os ombros |
| `pixie` | Joãozinho | curto com franja picotada |
| `afro` | Black power | esfera de volume redonda |
| `locs` | Dreads | muitas mechas cilíndricas até os ombros |
| `side_part` | Repartido | curto clássico com risca de lado |
| `hime` | Franja reta | comprido liso, franja reta e mechas laterais retas |
| `twin_buns` | Dois coques | dois coques no alto, dos lados |

Todos valem para os dois sexos (como hoje). Escondidos por peça de cabeça pela mesma regra de hoje (`_hide_hair`).

### 3.2 Barbas novas (6, só masculino) — `LooksCatalog.BEARDS`
| id | Nome | Forma |
|---|---|---|
| `braided` | Trançada | cheia com duas tranças no queixo (anã) |
| `wizard` | Longa de mago | longa e pontuda até o peito |
| `sideburns` | Costeletas | só nas laterais, sem queixo |
| `chinstrap` | Contorno | faixa fina na linha da mandíbula |
| `handlebar` | Bigode guidão | bigode com pontas viradas para cima |
| `boxed` | Aparada | cheia, curta e reta |

Barba longa (`wizard`, `braided`) não pode atravessar peitoral de armadura no `idle`/`run`/golpes: conta de toque igual à dos escudos.

### 3.3 Cores
- **Cabelo/barba** (`HAIR_COLORS`, 24): os 14 atuais (mesmos hex, saves velhos batem) + 10 novos: mais castanhos e loiros
  naturais intermediários, ruivo acobreado, prata-azulado, preto-azulado, rosa pastel, menta, lavanda, branco-gelo.
- **Olhos** (`EYE_COLORS`, 16): os 10 + âmbar, verde-água, cinza-tempestade, rosa, ouro claro, violeta-claro.
- **Marcas** (`MARK_COLORS`, 12): os 7 + turquesa, laranja, rosa, marrom-hena, dourado.
- **Controle de tom**: abaixo das amostras de cabelo, barba, olhos e marcas, 7 passos (−3..+3); cada passo muda a
  luminosidade em `LOOK_SHADE_STEP` (0,08, em `Balance`) mantendo matiz/saturação. O hex gravado é o final.
  Ao reabrir, a UI acha a amostra + passo mais perto do hex salvo (cor fora da paleta = amostra mais perto, passo 0).

### 3.4 Pele (`SKIN_COLORS`, 18)
- 12 naturais em degraus finos, do muito claro ao muito escuro, alternando subtom quente/frio (os 7 naturais atuais entram na lista).
- 6 de fantasia: cinza-cinza (ash), lilás, pálida élfica, verde-orc (o verde atual), azul profundo (o azul atual), bronze-avermelhado.
- Grade da pele em 2 linhas: naturais em cima, fantasia embaixo. Sem controle de tom na pele.

### 3.5 Bots (`random_look`)
Sorteiam de todas as listas novas. Pele: fantasia com chance `LOOK_BOT_FANTASY_SKIN` (0,08), senão natural.
Barba só no masculino (50%, como hoje). Tom: passo sorteado em −1..+1.

### 3.6 Criação (`char_create.gd`)
Aba Cabelo: 24 estilos numa grade de 4 colunas (rola se precisar) em vez da fileira; o resto da tela não muda.
A grade cabe em 1280x720 sem cobrir o pedestal.

### 3.7 Arquivo de aparência (decisão 5 = A)
- `looks.py` passa a exportar `assets/models/kit_looks_<male|female>.glb`: SÓ as malhas `base_hair_*`, `base_beard_*`,
  `base_eyes_*`, `base_brows_*`, `base_mouth_*`, `base_marks_*` + o MESMO esqueleto de 19 ossos (como `build_kit_a2`).
  Os kits de classe e os genéricos de NPC deixam de ter essas malhas (corpo, armaduras e armas iguais).
- `KitModel`: a aparência sempre vem desse arquivo (`load_addon("_looks")`, cena guardada por sexo, carregada uma vez
  no boot junto com os kits). Só as peças escolhidas viram nós do boneco; troca de look na Criação troca os nós.
  Elas entram em `_nodes` como hoje (fusão, cor por material `hair`/`beard`/`iris`/`m_skin`/`mark`, hit flash, `_hide_hair`).
- Sem o arquivo (build antigo): boneco sem cabelo, sem erro; há check de que o arquivo existe e tem todo id do catálogo.
- Custo: medir `--perf` (cidade cheia) antes/depois; draws e FPS não podem piorar.

## 4. Fórmulas
`shade(hex, k) = HSL(h, s, clamp(l + k * LOOK_SHADE_STEP, 0.04, 0.96))`, `k ∈ {−3..+3}`.

## 5. Casos de borda
- Save antigo: hex e ids antigos continuam válidos; id desconhecido cai no padrão (`normalized`, como hoje).
- Kit antigo sem as malhas novas: `_look_shows` já cai no `short` — mantém.
- NPC (`kit_male`/`kit_female`) também ganha os estilos (moradores mais variados).
- Peça de cabeça de conjunto esconde qualquer cabelo, inclusive `afro`/`mane` (volume maior: conferir que nada vaza pela borda do capuz/elmo; se vazar, o estilo entra na lista "esconde sempre").

## 6. Dependências
`LooksCatalog`, `looks.py` + `chibi_kit.build_kits`, `KitModel` (`apply_look`, addon), `char_create.gd`, `pedestal_preview.gd`, `SaveSystem` (sem mudança de formato), `Balance` (3 números novos).

## 7. Números (`Balance`)
| Número | Valor | Faixa segura | Afeta |
|---|---|---|---|
| `LOOK_SHADE_STEP` | 0,08 | 0,05-0,12 | quanto cada passo clareia/escurece (acima de 0,12 os extremos lavam ou viram preto no toon) |
| `LOOK_SHADE_STEPS` | 3 | 2-4 | passos para cada lado |
| `LOOK_BOT_FANTASY_SKIN` | 0,08 | 0-0,2 | quantos bots com pele de fantasia na multidão |

Exemplo: cabelo `a0663a` (L ≈ 0,43), passo +2 → L 0,59 (castanho claro); passo −3 → L 0,19 (castanho quase preto).

## 8. Critérios de aceite
1. 24 cabelos e 10 barbas existem como malha nos dois sexos, em todos os kits (ou no arquivo de aparência, §9.5); check por id do catálogo.
2. Todo kit continua abaixo de 200 malhas por boneco (check existente).
3. Barbas longas: 0 cruzamentos com peitoral nos clipes de pé (sonda/check).
4. Save com look antigo carrega igual (hex e ids); save com hex sombreado volta para a mesma amostra + passo.
5. Bots sorteiam os estilos novos (amostra de 500 looks cobre todos os ids).
6. Fotos retidas em `production/qa/evidence/aparencia/`: folha de 24 cabelos x 2 sexos (câmera do jogo e de perto), folha de barbas, tela da Criação em cada aba.
7. Suíte 0 falhas + smoke.

## 9. Decisões
1. Cabelos: +12 (24). — usuário, 2026-11-27
2. Barbas: +6, só masculino. — usuário, 2026-11-27
3. Cores: mais amostras + controle de tom. — usuário, 2026-11-27
4. Pele: 12 naturais + 6 de fantasia. — usuário, 2026-11-27
5. **Onde moram as malhas: A (arquivo de aparência por sexo).** — usuário, 2026-11-27 Hoje cada cabelo/barba é uma malha dentro de todo kit de classe; o kit do
   Paladino tem 195 de 200. +18 malhas não cabem.
   - **A (recomendada):** tirar TODAS as malhas de aparência (cabelo, barba, olhos, sobrancelha, boca, marcas) dos kits
     de classe para `kit_looks_<sexo>.glb` (mesmo esqueleto), lido uma vez e guardado, anexando ao boneco só as peças
     escolhidas, pelo mesmo caminho do `load_addon` do Ato II. Libera ~30 malhas por kit e cada boneco carrega menos.
   - **B:** manter nos kits e compensar juntando mais peças de conjunto do Paladino por slot. Não escala para a próxima leva.
