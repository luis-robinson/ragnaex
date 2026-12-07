# Combate Montado — visual (auditoria de ascensão 35-45, 2026-12-07)

Só apresentação: nenhum tempo, dano ou quadro de impacto mudou. Nenhum GLB antigo foi refeito (md5 igual);
novos: `prop_pal_banner.glb`, `prop_pal_lance.glb`.

| Item | Antes | Depois |
|---|---|---|
| Pisotear: o corcel empina | montaria tocava `run` | `after/empinar_*.png` (cavalo, rinoceronte, lobo, lagarto; quadros 1/4/6/8), `after/jogo_pisotear_alto.png`, `after/jogo_pisotear_impacto.png` |
| Estandarte (`tem_banner`) | nada na tela | `after/estandarte_4_direcoes.png`, `after/jogo_estandarte_yaw0.png`, `after/jogo_estandarte_yaw180.png` |
| Lança Pesada (`cru_lance`) | estocada de espada | `after/jogo_lanca_guardada.png`, `after/jogo_carga_lanca_0..3.png`, `after/lanca_em_riste_lado.png`, `after/lanca_em_riste_jogo.png` |
| Asas do Modo Arcano | `before/asas_master.png`, `before/asas_yaw0.png`, `before/asas_yaw135.png` | `after/asas_yaw0.png`, `after/asas_yaw45.png`, `after/asas_yaw225.png` |
| Par de Titã na sela | `before/titan_x_lado.png`, `before/titan_x_jogo.png` | `after/titan_x_lado.png`, `after/titan_x_jogo.png`, `after/titan_a_lado.png`, `after/titan_slam_lado.png` |

Decisões:
- Empinar = clipe `rear` gerado em tempo de execução (`MountRear`) para as 9 montarias, sem refazer GLB.
- Lança = prop à parte; guardada atrás da sela, em riste (nivelada, só o avanço segue a mão) na Carga Montada, a arma some da mão.
- Estandarte = prop à parte, filho do kit (acompanha a sela e o empinar).

Limites conhecidos:
- Modo Arcano desmonta e montar o desliga: "asas montado" não acontece no jogo; as fotos são a pé.
- Só o Paladino luta montado (`Balance.MOUNT_FIGHT_CLASSES`); o Berserker desmonta ao agir, então os clipes `_ride` do par de Titã só aparecem hoje no lineup.
- Estandarte com a montaria virada para a direita da tela (yaw 0) aparece mais de quina que nas outras direções.

Verificação: `--only=mounted,shield_ground_and_ride,anim_wave1,titan_grip,kit_addon,weapon_arcs` = 20976 passed, 0 failed;
`combat_probe -- --class=paladin,berserker` = flags 0. Check novo: `_check_mounted_gear` (61 checks; 24 falham com as regras desligadas).
