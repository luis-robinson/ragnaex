# Roteiro do Ato V (nível 55-60): O Tributo

Tema: a guerra que se alimenta de guerra. Depois que a Colheita voltou, os mortos de todas as guerras do jogo (a Horda, o
cerco élfico, a Cidadela do Lich, o Festim, o Enxame) não descansam: um deus sem nome, o Senhor do Tributo, chamou todos ao
Trono Rubro. Eles voltam como **Votivos**, guerreiros que juraram de novo, ao lado dos **Rubros** (demônios de ferro, chifre
e brasa). Os povos que lutaram entre si se juntam no **Acampamento da Concórdia**, liderado pela Marechala Vitória. É o último
ato do jogo. Texto provisório (nomes e falas até o passe do narrative-director, GDD `ato5-tributo-55-60.md` §15 #7).

**A regra do ato: o Tributo de Sangue.** Nos Campos de Cinza, nas Forjas de Bronze e na Cidadela, toda morte enche o medidor
do mapa (no alto da tela); morte do seu lado pesa muito mais que a de monstro. Em 25 chega uma patrulha de campeão, em 50
matilhas de cães e o Fervor Votivo, em 75 um campeão elite, em 100 o **Arauto do Tributo** (Chefe de Mundo). Os **Altares
do Tributo** drenam: altar quebrado tira 25 e corta o ganho da região pela metade até renascer (2 min). Sem altar vivo, o
medidor baixa sozinho. Regra prática: **quebre a pedra primeiro, depois a fila, e não morra perto do altar**. O hub nunca tem
Tributo nem monstro.

O cenário muda com as missões (estágios do GDD §2.3):
- **S0 Cerco** (chegada): filas de Votivos descem do norte até a Linha de Estacas da Concórdia (Cerco Vivo de um trecho).
  Campos de Cinza com Votivos (grau 1), cinco altares. O portão norte (Forjas) fica fechado.
- **S1 Linha** (`hx5_line`): o cerco para, as tendas dos cinco povos chegam à Concórdia, cristal no Posto dos Batedores,
  o portão norte abre para as Forjas de Bronze (nível 57).
- **S2 Unção** (`hx5_arena`, o Lanista na Arena dos Mil Juramentos): "o deus ungiu os seus": os **Ungidos** (grau 2)
  trocam os Votivos nos dois campos e na Arena; a Fundição abre (nível 58); cristal nos Clãs Livres.
- **S3 Portão** (`hx5_foundry`, a Fundidora): dois dos cinco altares dos Campos de Cinza somem; o Portão do Trono abre para
  a Cidadela (nível 59).
- **S4 Última Manhã** (`hx5_champion`, o Campeão Eterno): os altares dos campos e da cidadela secam, cristal na Cidadela, a
  Porta do Trono (raide) abre no nível 60. Entregar o epílogo à Marechala = tela **"Fim do Jogo"** + créditos.

Quem chega: pela porta norte do Forte Semeadura, aberta pelo epílogo do Ato IV, no nível 55. O começo rápido 55 já nasce na
Concórdia. Código de cada missão (Q5-..) aparece no rastreador e na janela L.

Ordem das masmorras: o Coliseu (Arena, Q5-06/07) abre só com a Q5-03 (Hargo é opcional); a Fundição pede o Lanista; a Cidadela
pede a Fundidora. Hargo e a Matilheira são chefes de campo de trio (enquanto vivem, o Tributo do mapa sobe em dobro).

## Nível 55: o Acampamento sitiado (S0)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-01 Os Mortos Não Descansam | Comandante Brena (Semeadura) → Marechala Vitória | Porta norte do Forte Semeadura até a Concórdia. |
| Q5-02 A Linha de Estacas | Marechala → Sargento Aragão | Repelir 2 filas de Votivos no vão da Linha de Estacas (norte do Acampamento). |
| Q5-03 Quebrar o Primeiro Altar | Aragão → Capitão Batedor Silas | 2 Altares do Tributo nos Campos de Cinza (portão oeste). Puxe a guarda para longe da pedra. Peça + Moeda. |
| Q5-19 Estandartes na Cinza (Coveiro) | Coveiro Anacleto → Santuário das Mil Tumbas | Entrega: o feixe de estandartes até o santuário (sudeste do Posto). |
| Q5-21 Trincheiras Velhas (Veterano) | Veterano Gervásio | 10 Votivos de lâmina nas Trincheiras Velhas (oeste dos Campos). |
| Q5-31 Poções para o Posto (Feridos) | Curandeira Benta → Curandeiro Abel | Entrega: o cesto de poções até o Posto dos Batedores. |

## Nível 56: a Linha segura (S1)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-04 A Linha Segura | Silas → Marechala | Contar que os altares caíram. **S1: o cerco para, tendas dos povos, cristal no Posto, portão norte abre (57).** Moeda. |
| Q5-05 Bandeiras de Cada Povo | Marechala | Passar pelas tendas e amarrar a fita na Pedra das Cinco Bandeiras (sudeste do Acampamento). |
| Q5-06 O Coliseu Enterrado | Silas | Achar a entrada do Coliseu (sudoeste dos Campos). Abre a Arena dos Mil Juramentos (nível 56). |
| Q5-18 Hargo, o Insepulto | Silas | Chefe de campo (trio) no Altar Partido (leste dos Campos). Mate os lacaios fora do aro de bronze da Bandeira Faminta. Peça + Moeda. |
| Q5-20 Deixem Dormir (Mil Tumbas) | Santuário das Mil Tumbas | Depois do feixe: 5 Porta-Estandartes (atrás dos bandos). Moeda. |
| Q5-22 O Bivaque Perdido (Veterano) | Veterano → Batedora Jussara | Achar o acampamento da patrulha sumida (sul dos Campos). |
| Q5-23 Os Cães da Noite (Bivaque) | Batedora Jussara | 8 Cães de Brasa (os lacaios dos altares não contam). Moeda. |
| Q5-29 Mil Nomes Sem Nome (Cronista) | Cronista Teófilo | Ir ao Santuário das Mil Tumbas e ler a base. |
| Q5-32 Os Escudos da Aurora (povos) | Emissária da Aurora | 12 Votivos de lâmina. |
| Q5-33 A Ronda de Ilyra (povos) | Emissário dos Elfos → Sentinela Ilyra | Achar a sentinela élfica na ronda da paliçada. |
| Q5-35 A Escriba Acordada (povos) | Emissária de Lumeria → Escriba Aurélia | Levar o recado das lanternas. |
| Q5-36 Foice de Bronze (povos) | Emissário de Semeadura → Ferreira Odete | 8 Bronzes Jurados. Moeda. |

## Nível 57: a Arena e as Forjas (S1 → S2)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-07 O Lanista | Silas | Arena dos Mil Juramentos, grupo de 4: no Desafio o desafiado fica no anel (entrar dói); cure quem está dentro. **S2 Unção: Ungidos, a Fundição abre (58).** Peça + Moedas. |
| Q5-09 Os Clãs Livres | Marechala → Chefe Brakka | Portão norte (nível 57) até o Acampamento dos Clãs Livres, nas Forjas. |
| Q5-10 Bronze para a Aliança | Brakka → Ferreiro Durgan | 10 Bronzes Jurados (Votivos e veios de minério, F). Peça + Moeda. |
| Q5-24 Brasa que Não Apaga (Fundidor) | Fundidor Varão | 4 Brasas de Juramento (elites, ecos e veios de brasa). |
| Q5-28 O Juramento Quebrado (Pedra) | Pedra do Juramento Quebrado | 8 Fundidos. Moeda. |
| Q5-34 O Ferreiro dos Clãs (povos) | Emissário dos Clãs Livres → Durgan | Levar o recado ao Durgan, nas Forjas. Moeda. |

## Nível 58: a Unção e a Fundição (S2)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-08 O Deus Ungiu os Seus | Brakka | Depois do Lanista: 12 Ungidos de qualquer tipo. |
| Q5-11 A Fundidora | Brakka | Fundição de Almas (sudoeste das Forjas, nível 58), grupo de 4: interrompa o Moldar o Ungido; na Maré de Escória fique nas bigornas frias. **S3: dois altares dos Campos somem, o Portão do Trono abre (59).** Peça + Moedas. |
| Q5-25 Peça Sem Voto (Fundidor) | Fundidor Varão | Forjar o anel de Bronze Jurado do guerreiro num ferreiro da aliança. Moeda. |
| Q5-26 Quem Busca o Carvão (Carvoeiro) | Carvoeiro Tibúrcio | 4 Carrascos (elite). |
| Q5-27 Os Brutos do Fole (Carvoeiro) | Carvoeiro | 6 Brutos Rubros. Moeda. |
| Q5-30 A Pedra Rachada (Cronista) | Cronista | Ir à Pedra do Juramento Quebrado (leste das Forjas). Moeda. |
| Q5-37 Juntos, ou Não (Pedra) | Pedra das Cinco Bandeiras | Depois das cinco cenas dos povos: o sexto nó. Moedas. |
| Q5-38 A Matilheira | Brakka | Chefe de campo (trio) no Canil dos Rubros (sul das Forjas): na Caçada, fiquem a menos de 12 m uns dos outros. Peça + Moeda. |

## Nível 59: a Cidadela do Trono (S3 → S4)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-12 O Portão do Trono | Brakka → Olheira Kesha | Subir à Vigia dos Olheiros (norte das Forjas). |
| Q5-13 Apagar o Portão | Kesha → Capitã Leonora | 3 Altares do Tributo nas Forjas; depois o Portão do Trono até o Posto da Aliança. Moeda. |
| Q5-14 A Galeria dos Campeões | Capitã Leonora | 3 ecos na Galeria (cada nicho sorteia um velho inimigo). Peça. |
| Q5-15 O Campeão Eterno | Capitã Leonora | Arena do Campeão, grupo de 4: leve os ecos aos Braseiros da Aliança (círculos frios, -25) e não os mate perto dele (+15). **S4. Título "Campeão dos Campeões".** Peça + Moedas. |
| Q5-16 A Última Manhã | Capitã Leonora → Marechala | Contar à Marechala. **Tela "Fim do Jogo" + créditos** (uma vez; depois "Rever o fim" no Esc). Moedas. |

## Nível 60: depois da Última Manhã (S4)

| Quest | Quem dá | O que é |
|---|---|---|
| Q5-17 O Trono Rubro | Marechala | Raide de 5 pela Porta do Trono (Cidadela): Muralha de Escudos, Brinde Dividido, a biomassa numa metade e as três juntas. **Título "Quem Encerrou a Guerra"** + Brasas + Moedas (sem XP de missão). |

## Repetíveis (quadro da Concórdia)

Q5-R01 Concórdia: Quebre os Altares (5, qualquer mapa do Ato V) · Q5-R02 Concórdia: Rubros (12 Brutos ou Cães de Brasa) ·
Q5-R03 Concórdia: O Arauto (Chefe de Mundo; conta por participação). As caçadas por monstro dos mapas do Ato V são estas: o
gerador de caçadas não cria outras ali.

Entregas repetíveis (2026-12-04): Q5-R04 Bronze para a Linha (12 Bronzes Votivos, Ferreira Odete) · Q5-R05 Brasa de Juramento
(3 Brasas Votivas, Alquimista Severino) · Q5-R06 Estacas de Bronze (10 Bronzes, Intendente Neusa, Campos de Cinza) ·
Q5-R07 O Malho do Durgan (15 Bronzes, Ferreiro Durgan, Forjas; depois de "Bronze para a Aliança") · Q5-R08 Brasas para o Posto
(5 Brasas, Intendente Rufino, Cidadela).

Raide por dentro (2026-12-08): na entrada do Trono Rubro, **Brann, o Sem-Marca** dá 3 repetíveis em corrente: Q5-R09 A Guarda Rubra
(12 da Guarda no corredor) · Q5-R10 Sem Carrasco, Sem Estandarte (4 oficiais da Guarda) · Q5-R11 O Trono Vazio (o Trono Rubro).
Ouro + Bronze/Brasa Votiva; a 1ª vitória pela Q5-R11 dá o **Leão de Brasa** (montaria).

## Mudanças em relação ao GDD (WP10, 2026-12-03)

- Uma missão tem um objetivo só: "Bandeiras de Cada Povo" (TALK ×5) virou a fala na Pedra das Cinco Bandeiras + uma cena curta
  por emissário (Q5-32..36) e o fecho na pedra (Q5-37).
- O Coliseu (Q5-06) pede só a Q5-03; os Clãs Livres (Q5-09) pedem a Q5-05 (precisa do portão norte, S1); a Q5-08 pede o
  Lanista e os Clãs; a Fundidora pede a Q5-08 e o Bronze (Q5-10).
- O Portão do Trono (Q5-12) é um REACH à Vigia dos Olheiros (o portal não é lugar do mapa); a Q5-13 é entregue do outro lado,
  à Capitã Leonora, no Posto da Aliança.
- Toda missão com XP vai até o nível 59 (a faixa 55-60 da XP de missão); a raide do 60 dá só título, troféu e moedas.
- Batedores "REACH 3 trincheiras" virou abate nas Trincheiras Velhas + o Bivaque Perdido; os Carrascos ficaram com o Carvoeiro.
- A Pedra do Juramento Quebrado pede Fundidos; o Votivo arrependido que fala ali ainda não existe como NPC (pendente: um
  `SPAWN_npc_` no build das Forjas).
