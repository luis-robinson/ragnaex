# WP2 (Ato IV) — Forte Semeadura (`city_semeadura`): loop de layout

Build: `tools/blender/zones/build_semeadura.py` (+ `act4_dress.py`), Blender 5.2.2 sem janela (`run_zone.py`).
Fotos: Workbench, cor do material (os `glow_*` não brilham na foto; o chão do preview sai mais claro que os lotes de cor
no vértice, que a foto lineariza: o contraste real do vale é menor que o da foto).
`SEMEADURA_STAGE=s0|s1|s4` esconde, só na foto, os lotes dos outros estágios (o GLB leva todos).

Critérios (0-2): legibilidade · fluxo · ritmo · borda/altura · multidão.

| Iteração | Pasta | Leg. | Fluxo | Ritmo | Borda | Multidão | Total | O que estava fraco / o que mudou |
|---|---|---|---|---|---|---|---|---|
| 1 | `it1/` (S0) | 2 | 2 | 2 | 1 | 1 | 8 | Forte = ilha cinza num anel escuro, 4 portões, anel de estradas fechado. Fraco: Trincheira quase invisível de cima, anel queimado preto demais, praça igual ao chão do forte e vazia, farol some. |
| 2 | `it2/` (S0), `it3_s1/` (S1) | 2 | 2 | 2 | 1 | 1 | 8 | Faixa de cinza clara + fiada de estacas baixas na Trincheira (metade só em S1), anel queimado mais claro, calçada em volta do farol. Fraco: praça ainda nua, paleta fria demais. |
| 3 | `it3/` (S0) | 2 | 2 | 2 | 1 | 2 | 9 | Paleta mais quente (chão cinza-palha, encosta parda), praça creme com dois anéis em tons do piso, Marco da Semeadura maior, toldos dos ofícios. |
| final | `final_s0/`, `final_s1/`, `final_s4/` | 2 | 2 | 2 | 1 | 2 | **9** | Morros antes dos talhões (não se sobrepõem), sem os raios da praça (anel + cruz lia como mira), fogo do farol fora da malha alta (voltou a ser `glow_`). |

Notas por critério (final):
- **Legibilidade 2**: o forte cinza no anel queimado é achado de qualquer ponto; todas as estradas dão num portão.
- **Fluxo 2**: 4 estradas radiais curvas + anel norte (silos <-> leste / oeste) + ronda sul por dentro da Trincheira; sem beco
  (o terreiro dos Silos é POI de fim de estrada, com saída pelos dois anéis).
- **Ritmo 2**: Silos 74 m · Moinho 68 m · Acampamento 73 m · Altar 73 m · Trincheira 57 m (a linha do cerco fica de propósito
  um pouco aquém de 60 m) · gargantas 88-97 m.
- **Borda/altura 1**: anel de morros queimados, rio raso a oeste, dois morros sólidos; o marco (Torre do Farol, 16 m, GDD) fica
  DENTRO do forte e é baixo para se ver do vale todo: lê de perto e pelo braseiro (`glow_farol_fogo`), não de longe.
- **Multidão 2**: praça r = 13 m + pátio até r = 22 m; 10 serviços em roda (sul da praça aberto), 15 pontos de bot, 8 sentinelas.

Conferências sem Godot (`walk_check.py`, grade de 0,5 m, andarilho de 0,45 m): muralha fechada fora dos 4 portões, portões
passáveis; 32 NPCs, 15 pontos de bot, 5 nós, 3 portais + chegadas, rota do cerco e as 10 rotas de vida alcançáveis da chegada.
Nós da colmeia: 50,7-54,8 m da muralha (mín. 40), todos ao sul, depois da Trincheira. JSON idêntico (md5) nas três fotos.

Lumeria (`lumeria/`): postigo sul em (15,1 · 91,8), portal (15,96 · 89,57), rumo 170 a 91 m do centro; chegada do Forte no
rumo 327 (22,9 graus fora do oposto; o `_check_world_layout` aceita 30).
