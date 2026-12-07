# Ranger: Torreta de Campo e Mergulho (auditoria da ascensão, 2026-12-07)

- `before_turret_side.png` / `after_turret_side.png`: `ran_turret` tocava `atk_throw` (o mosquete saía arremessado); agora `deploy_turret`
  (ajoelha e crava com a mão esquerda, o mosquete fica na mão). Impacto no quadro 7 e preparo 4, os mesmos do `atk_throw`.
- `after_turret_male_high.png`: o mesmo clipe no kit masculino, de cima.
- `showcase_ran_turret.png`: bancada (`--showcase=ranger --skill=ran_turret --build=atirador`), quadro do impacto em amarelo.
- `before_dive_side.png` / `after_dive_side.png`: `cast_target` (Mergulho) com o arco do conjunto 35; antes a ponta de baixo
  arrastava no chão nos quadros 4-6, agora o ponto mais baixo de qualquer arco do kit fica >= 3 cm (check `_check_asc_clips`).
- A bancada não lança `ran_dive` ("não saiu (arco)"): o lançamento é recusado na bancada (causa não investigada, provável falcão ausente); a prova é a tira do lineup.

Refazer: `chibi_kit.build_kits(out, only=["ranger"])` (os `_a3`/`_a5` saem com o mesmo md5).
Tiras: `lineup.tscn -- --strip=ranger --set=atirador --level=35 --anim=deploy_turret --frames=6 [--high --yaw=35]`
e `--set=cacador --anim=cast_target --frames=6`.
