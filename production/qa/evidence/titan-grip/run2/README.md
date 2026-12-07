# Par de Titã: corrida com os dois machados à frente (2026-12-07)

Pedido do jogador: "a animação do berserker é legal, para um assassino; ele deveria correr com os dois machados na frente".

## O que mudou

- `run_titan` (17 quadros, laço, mesmo nome e duração): antes os machados iam baixos para trás, um de cada lado, braços quase
  parados. Agora é uma carga: mãos à frente do peito, os DOIS machados apontados para a frente e um pouco para cima (18°),
  quase paralelos (9° abertos), fios para fora e para cima como chifres; o pé dos cabos passa ao lado do tronco. Corpo
  pesado: tronco 8° mais deitado, torção a 30% da corrida comum (os machados não varrem de lado), quadril 2,5 cm mais baixo
  com tranco de 4 cm (era 3), coxas 7° abertas, e os dois braços socam juntos a cada passada (5°, atrasados).
- `idle_titan`: NÃO mudou (decisão): a guarda parada já lê como guerreiro (machados em pé abertos em V, lâminas para fora),
  é o 1º/último quadro de todos os golpes do par e a fonte do `ride_titan` (livre do pescoço do cavalo).
- `dash_titan`: byte a byte igual (passou a usar `DASH_R`, a pose de braços de antes, em vez da chave da corrida).
- Só o clipe `run_titan` difere nos dois kits do Berserker (`glb_anim_diff.py`: 79 clipes, 142 malhas iguais); os outros
  441 GLBs de `assets/models` têm o mesmo md5.

## Arquivos

- `tools/blender/titan_clips_solve.py`: `RUN_T`/`RUN_HIPS`/`RUN_R` novos, `DASH_R`, folha `--shots` mostra o ciclo inteiro.
- `tools/blender/titan_clips_data.py`: regerado pelo solver (só as 2 linhas do `run_titan`).
- `tools/blender/chibi_kit.py`: `titan_run_pose`/`titan_idle_pose` (saíram de dentro do `animate_titan`), `TITAN_RUN_*`.
- `assets/models/kit_berserker_<male|female>.glb`; `.claude/docs/ragnaex/modelos.md` (linha "Par de Titã").

## Medidas

- `titan_run_check.py` (kit montado com as 78 malhas de corpo/armadura e os 8 machados de 2 mãos x 2 mãos, 2 passos por
  quadro): `run_titan` 0 cruzamentos machado x corpo/cabeça/armadura nos dois sexos, ponto mais baixo dos machados 0,357 m
  (`titan_run_check.log`). Não mede as armaduras dos kits extras (50/60): conferidas no olho em `after/run_titan_high_lv50/60.png`.
- `anim_probe` (`anim_probe.log`): `run_titan` costura 0,0°, pico 13°/quadro (igual ao `run`), cabeça mínima 0,86 m.
- Testes `--only=titan_grip,anim_wave1,anim,mounted`: 711 passed, 0 failed (`tests.log`).
- `combat_probe -- --class=berserker`: `PROBE_END flags=0` (`combat_probe.log`).

## Fotos (`before/` x `after/`, `film.sh <before|after>`)

- `run_titan_side/front/game.png` (filme de 8 instantes), `run_titan_high.png` e `run_titan_high_back.png` (câmera do jogo,
  52°, de frente e de costas em 3/4), `after/run_titan_high_lv50.png`/`lv60.png` (conjuntos do 50 e do 60).
- `idle_titan_*.png` (igual antes/depois), `mounted.png` (`--mounted --titan`: igual, livre do pescoço do cavalo).
- `solver_sheet_run_titan.png`: folha do solver sem janela (boneco nu, 4 câmeras).
