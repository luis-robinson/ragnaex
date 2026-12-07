# Elemental: um corpo por estágio (2026-12-07)

Antes: os três estágios de cada elemento usavam o mesmo GLB (`mob_elemental_<forma>`), só maior e com brilho na pele.
Agora o Maior e o Ancestral têm malha própria (`tools/blender/elemental_stages.py`), com o mesmo rig e os mesmos clipes
(nomes, duração, chaves e impacto iguais: `_check_elemental_stage_models`).

| Arquivo | O que mostra |
|---|---|
| `before_lineup_game.png` | antes: o que o jogo mostrava nos 9 estágios (o mesmo modelo 3x por elemento), câmera do jogo |
| `after_lineup_game.png` / `after_lineup_game_side.png` | depois: os 9 modelos lado a lado (fogo, gelo, raio; Básico, Maior, Ancestral), de frente e de lado, `--toon --view=game` |
| `after_close_stage2.png` / `after_close_stage3.png` | Salamandra, Golem de Gelo, Silfo / Ifrit, Ondina, Tempestade de perto (câmera do jogo a 9 m) |
| `game/elem_<forma>_<estágio>.png` | no jogo, ao lado do mago, com a escala e o brilho do estágio (`--elem_shot`) |
| `preview/` | folhas do Blender (frente, costas, lado, câmera do jogo, cabeça), poses dos clipes e `ground.txt` (z mínimo por clipe) |

Chão: nada abaixo de 0 fora do `die` (menor folga 0,025 m, redemoinho da Ondina no osso `root`).

Comandos:
- `lineup.tscn -- --mobs=mob_elemental_fire,mob_elemental_fire_2,... --toon --view=game --gap=2.6 --cam_dist=24 [--yaws=90,...]`
- `-- --autostart=elementalist --level=40 --ascend --elem_shot=<pasta>`
- `lumeria_mobs_preview.py -- --module=elemental_stages --out=<pasta absoluta> --ground`
