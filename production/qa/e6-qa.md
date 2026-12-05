# E6 parte B — polimento e QA das Fendas (fim-de-jogo-60 §11 E6)

Data: 2026-12-05 · worktree `wt/e6-polish` (de `ad3195b`) · evidência: `production/qa/evidence/endgame/e6/`

## Som (novo)

Sons SYNTH em `tools/audio/build_sfx.py` (`--only=rift_open,echo_chime,rift_quest,rift_seal,rift_victory,rift_marks,ancestral_buy,ancestral_forge`), volume em `Sfx.VOL`:

| Momento | Gancho | Som |
|---|---|---|
| Entrar na Fenda | `rift_changed` "open" | `rift_open` (estalo de pedra/vidro + sopro que puxa + grave que cai + brilho de jade) |
| Eco dá as missões | "given" | `echo_chime` (sinos fantasmas desafinados com eco de salão) |
| Missão cumprida | "quest" só quando `quests_done` sobe (o evento também sai a cada item de coleta) | `rift_quest` |
| Selo se quebra | "seal" | `rift_seal` (pedra arrastando + batida + escada de jade) |
| Guardião caiu | "won" | `rift_victory` (acorde de metal que sobe + sinos) e, 1,1 s depois, `rift_marks` (Marcas tilintando) |
| Fechar a Fenda | "closed" | mudo |
| Comprar no Mestre das Fendas | `AncestralUi._buy` (sucesso) | `ancestral_buy` |
| Aprimorar Ancestral | `AncestralUi._forge` (sucesso) | `ancestral_forge` |
| Comprar Chave | `AncestralUi._key` (sucesso) | `coins` (já existia) |

Regra pura `Sfx.rift_sound(state, done_before, done_now)`; check `_check_sfx_rift` (dentro de `--only=sfx`). Nenhum evento novo: tudo pelo `Events.rift_changed` existente e pela UI.

## Música

`Music.MAP_THEME`: `rift_velthar` = `masmorra`, `rift_kharzun` = `kharzun`, `rift_lumeria` = `espelhos`, `rift_hive` = `hive`, `rift_votive` = `votive_arena` (todas com faixa no disco; check novo).
Chefe e Guardião: `RiftSystem.echo_def` duplica o MonsterDef (mantém `id`, `is_boss`, `elite_of`), então `Music._boss_fight` acha os dois e a camada "chefe" toca. Sem lacuna: nada mudou.

## Eco (visual)

`game/fx/echo_look.gd` (`EchoLook`, só apresentação), ligado em `EntityView._build_model` (ramo do kit) para NPC de id `rift_echo_*`:
véu aditivo de jade por cima das malhas (`material_overlay`, borda fresnel + faixas que sobem), sem sombra, paira 0,22 m com sobe-desce de 7 cm e tremeluz
(`EchoLook.flicker`, "soluço" a cada ~3,7 s). Reaplica o véu a cada 0,5 s (a fusão do kit refaz as malhas ao vestir). Sem modelo novo.
Antes: `before/d2_echo.png`, `before/f_guardian.png` (aldeão verde liso). Depois: `rift_*/f_guardian.png` / `e_pack.png` (eco no canto superior esquerdo).

## QA por Fenda (fotos `rift_<id>/a_stone .. g_won.png`, `ancestral/a_vendor .. e_wear_close.png`)

Rodadas: `-- --autostart=paladin --rift_shot=<pasta> --rift_id=<id>` (janela fora da tela, `--audio-driver Dummy`), 0 `SCRIPT ERROR` nas 5 e no `--ancestral_shot`.

| Fenda | Luz das salas | Costuras de jade | Rastreador / minimapa / foto de carregamento | Observação |
|---|---|---|---|---|
| Vel'Thar | roxo escuro mas legível (personagem e props lidos) | jade cheio na barreira do selo, legível; costuras no chão discretas | ok: 3 missões + selo; minimapa com salões e bandos | `f_guardian` mostra o selo fechado bem (barreira verde translúcida) |
| Kharzun | boa (terra quente) | jade forte, lê bem no marrom | ok | — |
| Lumeria | clara (tabuleiro rosa) | — | ok | morte do jogador no `d3_object` expôs o bug do texto de renascer (abaixo) |
| Colmeia | oliva médio, legível | jade saturado nas rachas grandes, um pouco forte mas não confunde com aviso | ok | — |
| Votiva | boa (areia) | jade forte nas rachas, ok | ok | — |

Nota: no E3 Kharzun/Colmeia/Votiva saíam escuras; com a luz de agora (catálogo `ambient`/`sun` do `catalog_hint`) as três se leem bem na câmera do jogo: nenhuma mudança de luz em dados foi necessária.

### Corrigido
1. **Texto de morte dentro da Fenda** (`core/sim/world_sim.gd`, `_kill` do jogador): a notificação dizia "Renascendo no Vale de Aldara" enquanto o painel do HUD dizia "Renascendo na Fenda de Lumeria" (o certo: a Fenda renasce na entrada). Agora usa `RiftSystem.holds` como o HUD. Evidência: `rift_lumeria/d3_object.png` (antes da correção).
2. **Eco sem leitura de fantasma**: `EchoLook` (acima). Antes `before/f_guardian.png`; depois `rift_hive/f_guardian.png`, `rift_votive/f_guardian.png`, `rift_velthar/e_pack.png`.
3. **Fenda muda**: 8 sons novos + `coins` na Chave (acima).

### Abertos (não corrigidos, baixo)
- `f_guardian` do `--rift_shot` em Kharzun/Colmeia/Votiva/Lumeria fotografa a entrada, não o selo (o log imprime `seal_front` certo; em Vel'Thar sai certo). É só a ferramenta de revisão (a câmera não chega ao ponto em 2 s); jogo não afetado.
- Rótulo do portal "Sair da Fenda" nasce colado à câmera na entrada e fica grande sobre a barra de ações (`rift_hive/f_guardian.png`, `rift_votive/f_guardian.png`, `before/f_guardian.png`). É o `Label3D` de todo portal (`MapBuilder`) somado ao ponto de entrada (JSON do Blender) a poucos metros do portal; mexer pede decisão (afastar a entrada no Blender ou limitar o tamanho na tela de todo rótulo de portal).
- Avisos de item (`Elmo da Muralha Primeva`, canto inferior direito) encostam na ponta direita da barra de ações (`ancestral/c_plus.png`); comportamento geral do HUD, não das Fendas.
- O eco fica sob o quadro do jogador no canto superior esquerdo em várias fotos (posição do eco perto da entrada + câmera); no jogo a câmera segue o jogador, então some ao andar.

## Testes
- `--only=sfx,rift,ancestral`: 1805 passed, 0 failed (depois da correção do texto de morte).
- Suíte completa: **188889 passed, 0 failed** (`test_full.log`; rodou antes da correção de 1 linha do texto de morte, que foi coberta pelo `--only` acima).
- Smoke `-- --autostart=paladin`: 0 `SCRIPT ERROR`, `SMOKE OK` (`smoke.log`).
