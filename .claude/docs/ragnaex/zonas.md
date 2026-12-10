<!-- RagnaEx manual (pt-BR) — Layout de zonas. Moved VERBATIM from the old CLAUDE.md on 2026-11-08 (CCGS adoption); imported by CLAUDE.md. Edit here. -->

## Layout de zonas (estilo Erenshor, câmera de cima)

Referência: `C:\Users\luisf\Desktop\projects\erenpg` (`blender/scripts/build_vale_inicial.py`,
`godot/assets/maps/vale_inicial.png`, `ERENSHOR_LIKE_PROJECT.md`). Nada de mapa quadrado com caminhos em cruz/grade.

**Estrutura de toda zona** (1 unidade = 1 m; personagem ≈ 1.7 m; corrida ≈ 5.5 m/s):
- **Vale fechado** de ~240 × 240 m: borda natural (anel de penhascos/montanhas facetadas, floresta densa ou mar) —
  nunca uma borda reta visível. Portais para outras zonas ficam em gargantas/passagens na borda.
- **Hub no centro**: vila murada circular (raio ~25–30 m) com praça radial (chafariz/marco), mercado, NPCs de
  serviço (ferreiro, alquimista, mercador, quest), portões nas direções das estradas. Cabe 10+ bots sem travar.
- **3–5 POIs** a 60–120 m do hub (1–2 min de caminhada): floresta, ruínas com monumento, lago, acampamento,
  boca de caverna/dungeon. Cada POI tem identidade visual própria (cor do chão, props, marco) e seus spawners.
- **Estradas curvas** (catmull-rom, 4 m de largura) ligando hub↔POI e POI↔POI; nunca linha reta, sem becos
  sem saída acidentais. Rio/lago com **pontes** como únicos cruzamentos.
- **Landmark** visível de qualquer ponto (castelo na colina, torre em ruínas, árvore gigante) — fora das rotas
  principais para não esconder o jogador.
- **Leitura de cima** (a câmera é alta, 52°): o que define a zona é o que se vê no chão — estradas de terra,
  muros, telhados, manchas de cor por região (floresta escura, campo claro, pedra da vila, água). Nada alto
  (> 6 m) colado nas estradas perto do hub; o fade de oclusão existe, mas o layout não deve depender dele.
- **Altura**: a sim é plana (andável = plano y = 0). Verticalidade é visual: penhascos da borda, colinas e
  patamares como obstáculos sólidos (não andáveis), muros, castelo sobre base sólida. Rampas/colinas andáveis
  exigem altura na sim (heightmap) — ainda não existe; não prometa isso no layout.

**Pipeline** (Blender = fonte do layout; a sim continua 100% dados):
- `tools/blender/zones/build_<zona>.py` (usando `zone_lib.Zone`: estradas, rio, pontes, penhascos, paliçadas, morros,
  dispersão; e `nature.py`: `scatter`, `shore`, `fix_trees`, `woodland_floor`, `mountain_ring`) constrói a zona inteira por
  loops (nada objeto a objeto) dentro da Collection `Z_<zona>` e exporta o visual para `assets/models/map_<zona>.glb`
  (`MapDef.model = "map_<zona>"`). Sem janela: `blender -b --factory-startup --python <script>` chamando `build(export=True)`.
- **Acabamento** (Ato II): `zones/dress.py` (`Dress`) junta detalhe de chão e adereços em lotes por célula de 36 m com a cor no
  vértice (materiais `det_vcol_chao` sem sombra/contorno, `det_vcol`, `det_vcol_mini` sem sombra; `glow_*` brilha) e
  `zones/act2_dress.py` tem a função de cada zona (`coast`, `port`, `steppe`, `fort`, `goblin`), chamada logo antes do `z.finish`.
  Peça grande só nasce onde `Dress.ok()` deixa e ganha colisor oculto com `Dress.solid()`; enfeite de conquista (`tag`) nunca colide.
  Usa Random próprio: a sim da zona não muda (só acrescenta colisores no fim). Check `_check_zone_dress`.
  `Zone.arrival()` faz o largo de chegada; `Zone.patch(y=)` separa manchas grandes (duas no mesmo plano brigam: faixas em leque).
  `Dress.mottle(y=, step=)` = altura do 1º tom e degrau entre os planos dos tons (padrão 0,8/0,8 mm; o antigo 0,2 mm brigava no z-buffer).
  **Pilha de planos por zona** (2026-11-13; tudo ABAIXO dos planos de `Zone.patch` 5,0 mm — exceto a lama do mangue — e das manchas/chão dos lugares 6,0+; dois planos
  nunca a menos de 0,4 mm, e 0,4 só onde a sobreposição é pouca): `act2_dress.dry_ground` (estepe, acampamentos, Kharzun) manchas 1,8/2,6/3,4
  (`mottle_y` 1,8, `mottle_step` 0,8) e risco de vento `streak_y` 4,2; chão do acampamento (`fort`) y 1,0; costa/porto campo 0,8/1,6/2,4,
  mata 3,2, areia 4,0, faixa do mangue 4,6, lama 5,2/5,6 (0,4). Mancha nova numa zona: escolha um vão livre dessa pilha e anote no comentário. Pano (bandeira, flâmula,
  estandarte) é dobrado, nunca placa chata: `Dress.cloth()`/`Dress.flag()` no acabamento, `horde.cloth()` nos builds sem `Dress` (cidadela, ruínas).
  Crosta/placa de rocha baixa (lava, basalto) = `Dress.slab()` (talude escuro + tampo claro; gasta os mesmos 3 sorteios do `blob`).
- **Cor do chão** (art review 2026-11-13): enfeite pintado no chão (anéis, raios, selos de arena) só em tons do PRÓPRIO chão
  (`act2_dress.floor_tones()` / `Halls.tones()`, ±13% de valor puxado para o cinza). Anel saturado, cheio ou brilhante no chão é dos avisos
  de golpe (`FxManager.DANGER*`); arena de chefe não é vermelha (basalto). Lava = superfície plana `glow_lava` (o `FIRE_SHADER` não clareia
  faces para cima). Poço de salão/lugar fosco: `pool_glow: False` (`build_dungeons`/`places.py`; sem isso a tinta vira `glow_pool_*`).
  Trilha de lugar conferida à mão que acusa `PLACE_CONFLICT` sem nada sólido no caminho: `trail_ok={"<lugar>"}` no `build_<zona>.py` (só cala o aviso).
- **Conquista no acabamento** (acampamentos da Horda, `act2_dress.fort`): o que troca de dono vai em dois lotes com `tag`, no mesmo ponto:
  `Dress(z, seed, tag="estandarte_horda_det")` (some na retomada) e `tag="estandarte_aurora_det"` (aparece), via `MapDef.conquest_vis`; hoje tendas do pátio,
  bonecos de treino, crânio/pano do pórtico e flâmulas. O colisor fica no lote neutro (um só, vale para os dois). Ao mover uma peça do lote neutro para um
  com tag, gaste no `d.rnd` os sorteios que ela gastava (cada `cyl` sorteia `segs` vezes): `data/zones/<zona>.json` tem de sair byte a byte igual.
  Check `_check_fort_tents`; refazer: `run_zone.py -- build_steppe_forts <pasta> --export --only=fort_trolls,fort_fire,fort_war --no_render`.
  Bonecos de treino: candidatos `[recuo, ângulo]` em `act2_dress.FORT_DRILL` (espelhados em `run_tests.FORT_DRILL`). Quadrantes longe da estrada:
  `act2_dress.fort_far` (rodízio `FAR_KINDS`: fogueira apagada, escaramuça, rastro, monturo, queimado, roda), tudo baixo, sem colisor, no fim do lote neutro.
- **Cor da estrada no jogo** (2026-11-13): zona aberta (vale, cidade) pinta o material `road` com a cor do Blender
  (`MapBuilder._blender_road` em `_zone_materials`, como os `patch_*`); fortalezas (`fort_*`), dungeons e cidadelas (`*_citadel`) mantêm a terra
  derivada do chão (`_dirt_color`), porque lá `road` é piso de pátio/corredor. A ponta de estrada que acaba num portal (≤ 6 m) tem o capim
  mascarado nos últimos 43 m e num disco na ponta (`_ends_at_portal`/`_mask_portal_end`, dentro do `_zone_mask`): a malha do GLB ali é mais larga
  que a polilinha da sim. Revisar: `production/qa/evidence/final-qa/roads/<mapa>/`.
- **Vento e fogueiras** (2026-11-30, só visual): um vento só (`shaders/wind.gdshaderinc`, globais `wind_dir/strength/speed` em `[shader_globals]` do `project.godot`; `Wind.apply(def)` no `MapBuilder.build`: 0 em casa/masmorra, `Wind.STRONG` no litoral/estepe). Grama (`grass.gdshader`: fase por tufo + onda clara da rajada), props de planta (`MapBuilder.FOLIAGE_SWAY` → `Materials.foliage`, o contorno recebe o mesmo vento), miudeza `det_vcol_mini` (`MINI_SWAY`) e árvore da zona (nome `_arvore_`/`palm`, `ZONE_TREE_SWAY`) dobram pela altura no mundo (chão y = 0). Chama (`Materials.FIRE_SHADER`) lambe, respira e deita com o vento; `FireFx` (game/world/fire_fx.gd) põe luz que tremula, faíscas e fumaça em cada fogueira: as malhas `glow_brasa*`/`fire` do GLB agrupadas (`FIRE_JOIN`, `FIRE_MAX_SPAN` deixa vala/lava fora) + lareiras; some junto da malha na conquista. Filmar: `-- --autostart=<c> --env_film=<pasta> [--env_map=<id>] [--env_fire=N | --env_at=x,z]` (`env_sheet.png` 3x2). Check `_check_env_wind`.
  Ato I (2026-11-30): chama de espírito/alma (`glow_espirito*`, `soul`) e vela (`glow_vela`) também viram `Materials.fire` (miolo na própria cor) e ponto do `FireFx` (`MapBuilder.fire_kind`: espírito = faíscas na cor, sem fumaça; vela = só luz pequena; o teto `MAX_FIRES` prefere as maiores); os outros `glow_*` respiram (`Materials.glow_pulse`); pano ondula ao vento (`cloth_wave` no toon/contorno: `pano_*`/`bandeira_*`: horde.cloth e o lote de pano do `Dress._bm_cloth`, já nos GLBs); pás de moinho (`*_moinho_pas`) giram num pivô no cubo (`MapBuilder._make_spinners` + `EnvMotion`, velocidade × vento; peça nova que gira = nome em `SPINNER_NAMES`). Ato II: navio ancorado (`sea.ship`, peças `<navio>_casco/_mastro_*/_vela_*`...) balança inteiro num pivô na linha d'água (`MapBuilder._make_ships`, modo `rock` do `EnvMotion`; naufrágio parado), vela `vela_*` ondula como pano e farol aceso (`*_luz_vidro`) ganha dois fachos girando (`_make_beams`, pivô com o nome da lanterna: a conquista liga/desliga junto). Fogueira grande: luz sobe com a largura e o ganho tem teto (`FireFx.LIGHT_SIZE_MAX`/`LIGHT_LIFT_PER_W`). Boias, botes e gaiolas estão nos lotes do acabamento: mexer neles pede rebuild no Blender. Ato III: `Materials.glow_pulse(..., style)` pelo nome (`Materials.glow_style_of`): `glow_lanterna_*` = vela tremendo no papel + lanterna balançando no cordão com o vento, `glow_veu*` = o Véu ondula e cintila, `glow_coracao` = o Coração bate "tum-tum" todo junto, o resto respira (fase contínua no mundo). Fitas, cortinas de palco e véus de pano são `bandeira_pano_*`: já ondulam. Fontes de vinho e sinos do Campanário estão nos lotes: rebuild. Ato IV: `glow_bolsa*` = bolsa âmbar incha e murcha (pela normal, cada uma no seu ritmo, mais cheia = mais acesa), `glow_boca*` = boca do ninho/coração pulsa fundo; `glow_*fogo*` (farol de Semeadura) = fogueira de verdade (`fire_kind`); água `agua_acida*` e `bile` borbulham (`bubble_amount` no `spatial_env_water.gdshader`, `WaterFx.BUBBLE_AMOUNT`). Peça pendurada que balança: `Dress.swing(c, h, nome)` ... `Dress.swing()` (malha própria `det_balanco_<nome>_N`, origem no ponto de pendurar; o jogo gira em volta dela com o vento: `MapBuilder._make_swings`, modo `swing` do `EnvMotion`; ex. sino de Juramentos; o que boia, `boia`/`bote` com origem na linha d'água, sobe, desce e balança no modo `rock`, ganho `MapBuilder.FLOAT_AMP`: boias e botes ancorados do Porto, `act2_dress.port`). Guindaste: a lança do `Dress.crane` (com corda e carga) é peça `swing` "guindaste" no topo do poste e o braço do estaleiro (`*_guindaste_braco`) ganha pivô no topo do poste irmão (`MapBuilder._make_cranes`); os dois giram de um lado para o outro (modo `slew`). Sinos do Campanário de Lumeria: cada sino é `swing` (pendurado pelo topo) e a torre segue noutro `tall`. Teia (`teia*`) vai para o lote `det_vcol_teia` (`dress.WEB_MATS`), que ondula (`MapBuilder.WEB_WAVE`); hoje só o Brejo foi reexportado com isso. Vinho (`vinho*`) vai para o lote `det_vcol_vinho` (`dress.WINE_MATS`): shader `spatial_env_liquid.gdshader` (brilho que roda na superfície, faixas que descem no fio; `MapBuilder._liquid_material`); reexportados Lumeria e Perfume. As jaulas (`act2_dress._cage`) são cercados no chão, não penduradas: ficam paradas. Nenhum desses lotes sorteia: o JSON não muda.
- **Biomassa no chão** (Ato IV, 2026-12-02; GDD `ato4-enxame-50-55` §7.4; só visual): `CreepView` (game/world/creep_view.gd), criado no `main._show_map` para
  mapa com `m["creep"]`, é UM plano do tamanho da grade com `shaders/creep_ground.gdshader`, que lê duas texturas R8 de w × h (1 texel por casa de 4 m,
  > 0 = biomassa efetiva; sem arena forçada é o `cover` cru, cópia nativa; o shader interpola o "> 0" à mão): `creep_prev` (o que se via) e `creep_now`, com `blend` 0 -> 1 em `CreepView.BLEND_S` (cada ponto troca num instante
  próprio pelo ruído: a frente cresce/recua viva). Sobe a textura só no `Events.creep_changed` do mapa e só se algum byte mudou. Borda torcida por ruído,
  membrana em células com dobras, veias ocre-oliva foscas (alfa <= 0,6) com pulso lento só de valor, crosta clara de osso na beira; cores de
  `CreepView.look_colors(ground_color)` (chão puxado para oliva escuro; nunca vermelho/laranja/dourado/roxo saturado fora do aviso). Alto contraste: tracejado frio na beira. A grama do mapa murcha em cima (`grass.gdshader`, `creep_on`). Altura do plano:
  `max(MapsCatalog.creep_plane_y, CreepView.OVER_ROAD_Y)` = 15,5 mm nos campos (acima da estrada 12 e dos largos 14 mm: o enxame come a estrada),
  26,6 mm nas masmorras; a faixa 15-16 mm fica livre nos mapas com biomassa. Check `_check_creep_view` (`--only=creep_view`). Fotos:
  `-- --autostart=<c> --creep_shot=<pasta> [--creep_map=field_living,hive_core,dg_brood] [--creep_at=x,z] [--creep_dist=24] [--creep_speed=8]`
  (`<mapa>_a_spread/_b_contrast/_c_receding/_d_receded/_e_regrow.png`: mata os nós a 45 m e acelera o tempo pelo `DevRunner.set_time_scale`).
  Custo: bancada `-- --bench=living` (cena extra, fora das 5 da spec) contra `--no_creep_view` (sem o plano nem a grama ligada); ~+1 ms de GPU a 1080p.
  **Aviso do chão vivo nas veias** (2026-12-02, GDD §4.3): golpe pendente `creep_all` (Pulso do Coração) ou `half` + `on_creep` (Maré Viva) do mapa vai ao shader
  como uniforms (`CreepView.update_warn` a cada quadro, `warn_zones_of` puro; até `CreepView.WARN_MAX` = 4 golpes: `warn_zone` cx, cz, raio (0 = sem limite),
  metade 1 N/2 S/3 E/4 W; `warn_t` = carga): só as VEIAS da biomassa acendem em `FxManager.DANGER` (área fraca desde o começo + miolo que cresce do centro,
  batida que acelera até o golpe, borda creme no raio), a membrana não. Contraste (`AccessSettings`): cor por `tele_color(DAMAGE)` e listras diagonais do
  `TelePattern` (`warn_hatch`). Com o `CreepView` na tela (`CreepView.shown_map`, `BossSigView.creep_in_shader`) o `BossSigView` não desenha os quadrados
  de `_creep_warn`; sem ele (mapa sem plano, `--no_creep_view`) os quadrados voltam. A meia-lua/costura da Maré Viva continua do `BossSigView` (a metade que
  liga inclui chão ainda limpo), com o miolo fraco quando as veias acendem (`BossSigView.TIDE_FILL_VEINS`; sem o plano, `TIDE_FILL`). Batida: `CreepView.beat(p)` = a conta do shader (mesmo relógio, rollover 3600 s); o Nó da Colmeia pulsa o brilho nela
  (`EntityView._swarm_look`, `NODE_PULSE` 0,6-1,4 × `emission_amount`).
- **Fio do elo e ferino** (Ato IV, 2026-12-02, GDD §7.4; só visual): `EloThreads` (game/fx/elo_threads.gd, criado no `main._show_map` só em mapa com
  monstro de aura de elo, `has_links`) = UMA `ImmediateMesh` refeita por quadro com um fio âmbar fosco e pendurado de cada monstro com o buff `elo` até a
  sinapse (`aura_from`), conta clara correndo na batida; só fios a até `RANGE_M` (30 m) do alvo da câmera, teto `MAX_THREADS` (24), nó da colmeia fora
  (recebe o elo pela facção, mas não caça); `--no_elo_threads` = A/B. Ferino (buff `feral` da sinapse morta): `EntityView._swarm_look` apaga as peças acesas
  (`FERAL_GLOW` × emissão + cor escurecida `FERAL_DARKEN`) e dá tremidas curtas no desenho (`FERAL_TWITCH_*`); volta no fim do debuff. Corpo do ferino em cinza de cinzas
  (`BuffLooks` `["smoke", "earth"]` + `QUIET_ENTRY`: entrada só com anel cinza, sem estouro de tema; roxo é só do controle). Check
  `_check_act4_polish` (`--only=act4_polish`). Fotos: `-- --autostart=<c> --preset=50 --polish_shot=<pasta> [--polish_map=<id>]` (`a_elo`, `b_feral[_close]`,
  `c_pulse_early/late/contrast/colorblind`, `d_tide`, `e_fallback`; no estágio sem sinapse põe uma no maior bando, só dev).
- Mar com ondas quebrando na areia: mapa em `WaterFx.SURF_MAPS` (uniform `surf_amount` do `spatial_env_water.gdshader`, padrão 0). Foto de
  carregamento de zona com mar de outro lado: `"sea": "W"` em `loading_art.ZONES`. Zona girada no fim do build: `Zone.apply_turn` (Praia dos Caranguejos).
- **Ato III, Fenda e masmorras** (WP6, 2026-11-23): `build_rift.py` = `rift_garden` (laço: Posto da Aurora no centro com o Véu, anel de
  mármore, Pavilhão da Vessaline ao norte com 20 m livres, Alameda dos Espelhos, Lago de Perfume, Labirinto de Sebes, Porta do Coração);
  sebe = `build_rift.hedge/hedge_ring` (muro baixo com colisor). Masmorras `dg_cellars`, `dg_mirrors`, `dg_conservatory` e a raide
  `rift_heart` saem do `build_dungeons` (entradas em `places.DUNGEONS` com `return`; opções novas de salão `pillars: False` e bando de
  ligação `None` = sem bando) e o acabamento de `zones/act3_dress.py` (`DRESS[<id>]`; pontos da mecânica do chefe em `data["boss_hint"]`).
  Passagem para mapa ainda fora do catálogo fica em `future_portals`; quando o mapa entra: id em `act3_ready.READY` e
  `python tools/blender/zones/act3_ready.py --apply` (reescreve só o JSON, igual ao que o build gravaria; os builds chamam `promote`).
- **Ato V** (WP2/WP4/WP6): `build_concordia.py` (hub sitiado, Linha de Estacas, tendas por estágio), `build_ash_fields.py`, `build_bronze_forges.py`
  (altares, escória, Portão do Trono) e `build_throne_citadel.py`; masmorras `dg_arena`/`dg_foundry` e a raide `throne_heart` saem do `build_dungeons`.
  Acabamento em `zones/act5_dress.py`, campos em `zones/act5_fields.py`; passagens futuras e chegadas em `zones/act5_ready.py` (`ARRIVE`,
  `CONCORDIA_GATE_ARRIVE`), conferidas por `python tools/blender/zones/check_zone_json.py <zona>`.
- **Raides em alas** (M5 R1, M6 R2/R3): cada raide são 3 mapas em cadeia. Alas 1 e 2 = mapas novos de 260 m pelo
  `tools/blender/zones/build_raid.py` (receita do `build_dg60`: salões, ligações, portas, bandos e chefes por DADOS em `WINGS` do
  `raid_r1.py` (R1 `rift_heart_w1/_w2`) e do `raid_m6.py` (R2 `hive_heart_w1/_w2`, R3 `throne_heart_w1/_w2`); uma função de acabamento por
  ala em `DRESS`, que devolve `{"hints": [um por chefe], "arenas": {...}}`). Ala 3 = o mapa de SEMPRE (`rift_heart`, `hive_heart`,
  `throne_heart` em `places.DUNGEONS`, pelo `build_dungeons`) + UM salão novo antes da arena, pelos ganchos `DRESS_DUNGEON`
  (`raid_r1.heart_w3`, `raid_m6.hive_w3`/`throne_w3`): o gancho chama o acabamento antigo só com os salões/ligações/corredores de antes e
  com `skip=` (peça que cairia na boca nova vai para um lote à parte), então o sorteio e o visual antigos não mudam; ligação nova entra
  DEPOIS das antigas em `edges` (a curva do corredor alterna pelo índice). Chaves novas de `places.DUNGEONS[<id>]`: `size`/`rim_r` (mapa
  maior), `arrive` (chegada), `exit` (portal de saída) e `more_exits` = `[(sufixo, pos)]` (portais extras `out_<zona><sufixo>`: a saída
  antiga ao lado da arena). Um mapa por processo: `blender -b --factory-startup --python tools/blender/zones/build_raid.py --
  --only=<id> [--export] [--shots=<pasta ABSOLUTA>]`. O JSON leva `dungeon` (halls, route, gates, packs, bosses), `raid_wing` (ala,
  prev/next, arrive, arrive_back, portals, arenas, floor_states) e os pontos da mecânica em `boss_hint` (lista por chefe nas alas 1-2;
  na ala 3 o dicionário do chefe final + `boss_hint_<chefe>` do salão novo). Salão de 2 estados (Estufa `r1_estufa_partida`, Câmara
  `r2_casulo_aberto`, Oferendas `r3_oferendas_rachado`): dois lotes com `tag` em `stage_tags` (`no_mark`/`mark`) e colisor baixo com
  `mark`. Conferir (tem de sair `DG60_CHECK <mapa> ok` nos 9): `python tools/blender/zones/check_dg60_json.py <ids>` (modo ala; tabela
  `RAIDS`: ordem das alas, saída, pontos por ala e os pontos do chefe final que não podem mudar). A sim liga as alas quando os JSONs
  existem (`MapsCatalog.r1/r2/r3_wings_ready`, `r2_hall_ready`/`r3_hall_ready`). Foto de carregamento: `loading_art.ZONES`/`BOSSES`.
- A dispersão de uma zona muda quando lugares/trilhas mudam: chegadas de portal precisam estar reservadas (`block`/`spots`).
- Água e morros colidem na sim (`MapGeometry.build_collider_grid`): o rio só tem vão nas pontes, que nascem onde uma estrada
  (`kind: "road"`) cruza o rio. Bots usam `water_path`; mudou rio/ponte, rode os testes de travessia (`_cross_river`).
  Toda zona chama `nature.clear_banks` depois de espalhar a vegetação: corredor de 2 m livre nas margens (sem bolsões; há check).
- Marcadores no Blender viram dados da sim (exportados para `data/zones/<zona>.json` e lidos pelo `maps_catalog.gd`):
  `OB_box_<nome>` / `OB_circle_<nome>` (colisão: tamanho/rotação do objeto), `SPAWN_player_01`,
  `SPAWN_mob_<monster_id>_NN` (raio no nome ou custom prop `radius`), `SPAWN_npc_<npc_id>`,
  `SPAWN_hangout_NN` (pontos de bot), `TRIG_portal_<zona_destino>` (+ `SPAWN_chegada_<zona_origem>` no destino).
- Nomes do visual: `Z_<zona>_<tipo>_<nome>` (`terreno`, `estrada`, `agua`, `ponte`, `muro`, `casa`, `prop`,
  `arvore`, `penhasco`). Materiais `tint`/`roof` funcionam como nos props (cor vinda dos dados).
- Nunca apague objetos fora de `Z_<zona_atual>`, `OB_*`, `SPAWN_*`, `TRIG_*` da zona atual. Não salve `.blend`
  de outro projeto aberto no Blender do usuário — confira `bpy.data.filepath` antes.

**Loop de layout** (`/layout-zone <zona — descrição>`, `/layout-check`): blocagem primeiro (cores lisas), depois
detalhe. A cada iteração tire 3 screenshots — `CAM_top` (ortográfica sobre a zona), `CAM_game` (a câmera do jogo:
52°, distância 24 m, olhando o hub) e `CAM_poi` (câmera do jogo num POI) — e dê nota 0–2 em:
legibilidade (acho o hub de qualquer ponto?), fluxo (estradas curvas, sem becos), ritmo (hub→POI 60–120 m),
borda/altura (borda natural, landmark, patamares visuais), multidão (hub comporta 10+ bots). Corrija só os pontos
fracos e repita; pare com nota ≥ 8 (máx 6 iterações). Depois valide no jogo (tour de screenshots pela zona) e rode
testes + smoke (tour: `-- --tour=<pasta> [--tour_map=<zona>]` salva screenshots dos POIs).
