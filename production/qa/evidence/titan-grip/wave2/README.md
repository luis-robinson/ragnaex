# Par de Titã, onda 2 (2026-12-07)

Reações, movimento, sela e golpes de skill com um machado de 2 mãos em cada mão (Empunhadura de Titã do Berserker).
Antes: esses clipes eram os comuns (uma arma), com o 2º machado em cima do 1º ou atravessando o corpo.

## Pastas

- `after/<clipe>_<side|front|game>.png` — filme do clipe novo no jogo (`lineup --strip=berserker --set=executor --level=35 --titan`):
  de lado, de frente e na câmera do jogo (`--high --yaw=35 --frames=6`).
  - Reações/movimento (o nome do arquivo é o clipe comum; o que toca é `<clipe>_titan`): `hit`, `jump`, `fall`, `land`, `dash`,
    `block` (os dois machados cruzados na frente), `die` (cai com um machado de cada lado).
  - Golpes de skill: `atk_titan_leap` (Salto), `atk_titan_charge` (investida, machados à frente), `atk_titan_spin` (giro, braços abertos),
    `atk_titan_flurry` (rajada direito/esquerdo/direito), `atk_titan_claw` (rasgar: os dois de cima em X), `atk_titan_throw` (arremesso),
    `shout_titan` (brado), `buff_power_titan` (Fúria: cruza e ergue os dois).
- `before/<clipe>_<side|front>.png` — o mesmo par tocando o clipe comum (`--plain`), para comparar.
- `mounted/` — `ride_before.png` (rédeas: os dois machados juntos sobre o pescoço do cavalo) x `ride_after.png` (`ride_titan`: guarda do
  par, um machado de cada lado); `strike_*.png` = golpes da sela no quadro do impacto (clipes do par + pernas na sela).
- `blender/` — folhas de revisão do solver (`titan_clips_solve.py --dry --shots`), logs do solver e do build dos kits.

## Tabelas e logs

- `clip_table_before.log` / `clip_table_after.log` — skill do Berserker -> clipe com 1 machado -> clipe com o par
  (`clip_table.tscn`). Depois: só `cast_holy` (Chakra) e `buff_focus` (Postura de Contra-ataque) ficam comuns; são skills só de garra.
- `tests_before.log` — os checks novos falhando antes da mudança; `tests_r1.log`, `tests_after.log` — depois (0 falhas).
- `arc_atk_titan_<leap|flurry|claw|spin>.log` — mãos por quadro (`arc_measure.gd`): salto, rajada e rasgar descem de cima (linhas `S` do `CLIP_ARC`).
- `combat_probe.log` — `combat_probe -- --class=berserker`: `flags=0`.

## Refazer

`bash production/qa/evidence/titan-grip/wave2/film_all.sh` (da raiz do projeto; um Godot por vez).
