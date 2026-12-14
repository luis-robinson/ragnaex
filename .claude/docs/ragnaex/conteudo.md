<!-- RagnaEx manual (pt-BR) — Como adicionar conteúdo. Moved VERBATIM from the old CLAUDE.md on 2026-11-08 (CCGS adoption); imported by CLAUDE.md. Edit here. -->

## Como adicionar conteúdo

- **Skill**: `data/catalog/skills_catalog.gd` → `_more()` com `_s(...)`/`_buff(...)` (20+ por classe; nível, build e
  arma exigida em cada uma; chega sozinha no nível dela, `ProgressionSystem.grant_level_skills`, e o jogador equipa 6).
  **Rank 1-5** (`e.mastery`, efeitos de `SkillDef.mastery`) sobe no Mestre de Skills (NPC de papel `Balance.SKILL_TRAINER_ROLES`) com ouro +
  materiais da faixa da skill (`Balance.SKILL_RANK_*`; `ProgressionSystem.rank_cost/rank_error/rank_up`, `Sim.skill_rank_*`; bots: `bot_rank`);
  check `_check_skill_ranks`. Na teia o círculo da skill tem "<Skill> Aprimorada" (`_s_`, kind `skill_up`, `Balance.SKILL_UP_POWER`) e
  "<Skill> Ágil" (`_m_`, kind `skill_quick`, `SKILL_QUICK_PCT`), aplicados em `ProgressionSystem._web_upgrades` (check `_check_skill_upgrade_nodes`). `ClassDef.skill_ids` é preenchido sozinho.
  **Cargas** (2026-11-21): skill de dano/controle com recarga base ≥ `Balance.SKILL_CHARGE_MIN_CD` (fora buff longo, aura, forma, invocação, Suprema,
  ascensão: `TreeCatalog.charge_ok`) ganha no círculo "<Skill> em Cargas" (`_k_`, kind `skill_charge`, no lugar do último passivo; ids/posições
  dos outros não mudam). Com ele guarda `SKILL_CHARGE_MAX` usos, MP por uso, e as cargas voltam uma de cada vez (fila) em recarga ×
  `SKILL_CHARGE_RECHARGE_MULT`. Regra em `ChargeSystem` (`e.charges`, fora do save; `e.cooldowns[id]` continua = "tempo até poder lançar",
  0 enquanto sobra carga; dash antes do impacto devolve, `cd_reset` enche). Barra: número no canto + leque claro da próxima carga (`hud._set_charges`);
  ficha J: linha "Cargas". Bots compram o nó das skills da build (`ProgressionSystem.bot_charges`; os testes desligam como `bot_core`) e
  guardam a última carga para chefe/elite (`BotBrain._charge_spend_ok`). Check `_check_skill_charges`.
  Campos em `data/schemas/skill_def.gd`; efeitos suportados por `WorldSim._apply_effects`
  (`dot, slow, stun, root, buff, shield, dash, summon, heal_pct_of_dmg, taunt, boss_summon, wither, mend_pct_of_dmg, combust, bounce, aura, orbit, zone, sunder, sunder_consume, seed, sacrifice, wound_heal, wound_extend, riposte, momentum_spend`; `combust` com `kind: "poison"` = Eviscerar consome os venenos (`WoundSystem`); `riposte` = janela de aparar do Duelista e `momentum_spend` gasta o Ímpeto (`RiposteSystem`; checks `_check_eviscerate_poison`, `_check_bleed_whirl`, `_check_riposte`); `orbit` = martelos que giram e batem de novo com o poder do lançamento (`AuraSystem.start_orbit/orbit_tick`, Martelos Abençoados); aura = liga/desliga em `AuraSystem`, `bounce` = projétil que ricocheteia; `strikes` = sequência de golpes de personagem: N golpes nos tempos `at`, partes `weights` do power, `crit_last` = último crítico garantido, `clips` = um clipe por golpe na `EntityView`; encadear só depois do último; check `_check_crusader_skills`; `SkillDef.clip`/`vfx` forçam clipe e tema); `dot` de skill de fogo vira queimadura sozinho e gelo estilhaça alvo retardado (`Combat.frost_mult`). Mira: SELF/DIRECTION/GROUND/CONE/TARGET.
  A skill entra sozinha na **teia** (estilo Path of Exile, `data/catalog/tree_catalog.gd`): malha de junções e estradas (grade `CELL` irregular,
  sorteio fixo por classe, parte das estradas sai = escolha de rota) com círculos nas casas: de skill (Aprimorada no centro; Ágil/evoluções/passivos em volta) e de
  notável (`ARM_NOTABLES`/`RING_NOTABLES`, duas entradas). Setores por ramo; skill de nível alto mais longe. Há check de folga (`windows.NODE_PX`/`WEB_UNIT`). 7 pontos por nível (`Balance.points_at`); estradas/junções só caminho. Quanto a teia dá: `--headless --path . tools/tests/web_probe.tscn -- [--level=30]` (alvo: média das builds ATK x1,3-1,5 e HP x1,1-1,3, cada build ATK×HP x1,2-2,3; `Balance.WEB_GAIN_*`, check `_check_web_strength`). Bots compram
  caminho na teia (`ProgressionSystem.bot_spend`). Revisar: `--bag_shot=<png> --wins=skills --level=<n> [--build_i=N]` (arrastar/zoom/busca na janela K).
  **Talentos de classe** (aba Talentos): `data/catalog/class_talents_catalog.gd`, 9 linhas (`ROW_LEVELS` 5..45) × 3 por classe, um por linha (nós `pick` `<classe>_c_<id>`;
  35/40/45 têm uma opção por build com a chave `build`, sem trava: só diz qual o bot da build escolhe (nas outras linhas o bot fica com a de maior `ClassTalentSystem.bot_score`: cita skill da build > gancho que serve > números; sem sorteio; exceção por build x linha em `ClassTalentsCatalog.BOT_PREFER`, vence a nota; check `_check_bot_talent_prefs`); os refinos de ascensão viraram portões na teia de ascensão (`AscensionCatalog.NODES`),
  `WorldSim.pick_sibling`, troca na cidade). Ganchos: `permanent`/`aura` (buff da skill sempre ativo / em você e no grupo), `summon_permanent`/`summon_extra`,
  `skill_mods`, `stats`, `form_mult`/`form_time`/`form_stats` (bônus só na forma), `cheat_death`, `ally_save`, `on_kill`, `low_hp`, `execute`, `regen`, `mana_shield`, `ambush_mult`, `trap_max`, `oath_max`, `summon_time` (invocação com tempo dura ×N), `dot_boost` (dano no tempo mágico: duração/dps);
  regras em `core/sim/systems/class_talent_system.gd` (há check que todo gancho/skill citado existe e que toda opção da linha N cita skill aberta até N, `_check_talent_unlock_levels`; gancho genérico conta pela skill do tipo em `ClassTalentSystem._hook_fits`; números novos em `Balance.CT_*`; talento que muda de linha passa por `sanitize_picks` no save). Revisar `--bag_shot=<png> --wins=skills --picks --level=30`.
  **Ascensão** (35/40/45, missão `hx_asc_<classe>`; GDD `ato2-horda` R6): skill com `SkillDef.ascension` entra sozinha na **teia de ascensão** da classe
  (`data/catalog/ascension_catalog.gd`: `NODES[<classe>]` passivos/portões por ramo de build, ids `<classe>_a_*`, `flag` lido pela regra via
  `ProgressionSystem.asc_flag`; pontos próprios `Balance.ASC_POINTS_PER_LEVEL`/`ASC_QUEST_POINTS` = 6/21/36). A barra ganha `Balance.ASC_SLOTS` vagas
  (7, 8, 9, 0) só para skills de ascensão; 1-6 recusam ascensão. Bots: `AscensionCatalog.BOT_ORDER` (+ `BOT_NO_SLOT`), `ProgressionSystem.bot_spend_asc`.
  Peso F5 por build em `Balance.ASC_BUILD_POWER`. Checks `_check_ascensions`, `_check_asc_web_fill`, `_check_ascension_bots`. Exigência no nó (2026-12-07): nó de `NODES` que só vale com uma arma leva `requires` (fichas de `SkillDef.requires`; estado como `gladiator` fica em `ProgressionSystem.STATE_REQS`); a dica da teia (`windows._asc_fit`) diz "Para: build X", "Arma: ... ✔/✖" ou "Arma: qualquer uma" e "Só com: ..."; entradas `_a_in_` apontam a skill (`for_skill`). "Recomendado" na aba Ascensão = `Sim.recommend_asc` (bot_spend_asc numa sombra, cortado nos pontos livres). Check `_check_asc_requirements`; foto `--bag_shot=<png> --wins=skills --asc_tab --ascend --asc_empty --level=36 [--asc_tip=<nó>] [--rec_preview]`. Revisar: `-- --autostart=<c> --ascend --level=40`
  e `--bag_shot=<png> --wins=skills --asc_tab --ascend --level=45`.
  **Suprema do 40** (tecla R, GDD `design/gdd/ultimates-lv40.md`): uma por build em `SkillsCatalog._ultimates()` com `_s(...)` +
  `"ultimate": true`, `"ult_bot": "boss"|"save"|"self"`, nível `Balance.ULT_LEVEL`, custo 0, recarga 0, startup ≤ 0,3 s e id
  `<prefixo>_ult_<nome>`; números SÓ em `Balance.ULT_NUMBERS[<id>]` (o texto lê de lá). Ela não entra na teia, na barra nem em
  `ClassDef.skill_ids` (`GameData.ultimates[classe][build]`; a janela J mostra no fim da aba da build). Mecânicas próprias:
  `storm`, `hop_strikes`, `intercept`, `dot_amp`, `curse_spread`, `pet_revive`, `barrage` de personagem, `summon.ignore_max`,
  buff `end_cast`/`oath_lock` (contratos no `skill_def.gd`; regras em `StormSystem`, `HopSystem`, `InterceptSystem`, `UltEffects`).
  Carga Suprema e o R: `UltimateSystem` (números `Balance.ULT_*`/`BOT_ULT_*`). Ícone: linha em `SKILL_GLYPH` + `make_icons.tscn -- --only=<skill_id>`
  (a Suprema ganha filete dourado sozinha). Checks `--only=ultimate`; ritmo da carga: `boss_probe.tscn -- --lvl=40 --asc --ult --comp=...`
  (linha `ULT`: s até a 1ª cheia, `luta` = s desde que a carga saiu do zero, pts/s por membro; `--ult_trace` = carga a cada 5 s; alvo 45-60 s); foto da moldura: `-- --autostart=elementalist --ascend --level=40 --build_i=0 --ult_shot=<pasta>`.
  Ícone: uma linha `<skill_id>: <símbolo>` em `SKILL_GLYPH` (`tools/icons/make_icons.gd`, agrupado por classe; o símbolo PRINCIPAL é único dentro da classe e não há fallback: check `_check_icon_glyphs_unique`; símbolo novo = função `_g_<nome>`) e rode `.\tools\godot.ps1 --path . tools/icons/make_icons.tscn` + `--import`.
  Fundo vem do tema, marcas (área, cone, avanço) finas ATRÁS do símbolo e selos (buff, dano no tempo, dreno) em discos nos cantos de baixo,
  todos dos dados; símbolo fino/cheio se equilibra em `GLYPH_WEIGHT`. Sombreado toon (`_toon`) e sombra projetada (`_flush` desenha as sombras de todos os símbolos antes) saem sozinhos de `_p`/`_c`/`_l`;
  anel desenhado à mão dentro de um símbolo usa `_garc` (respeita a sombra). `DUP` no log = ícone igual a outro da classe. Revisar com `--sheet=<png> --only=<classe>`.
  Visual: tema (`SkillDef.vfx`, por palavra no id em `SkillsCatalog.VFX_RULES`) → cor/partículas/forma em `game/fx/skill_fx.gd`;
  clipe pela forma da skill em `EntityView._action_clip`. Revisar em loop na **bancada**:
  `.\tools\godot.ps1 --path . -- --showcase=<classe> [--skill=<id>] --out=<pasta>` (folha de 8 quadros por skill + páginas-resumo
  `<classe>_pagina_N.png`; quadro do impacto em amarelo) e `--headless ... --showcase=all --check` (lança as 174 sem erro).
  Notas em `docs/skills_review.md` (pose, tempo, forma, identidade, retorno — 0-2 cada, passa com ≥ 8).
  Clipe por família em `EntityView._action_clip`; poses em `chibi_kit._family_clips`. A cabeça é enorme: `_tame` limita tronco e cabeça dos golpes.
  Filme o clipe de perto (`lineup --strip`, de lado e `--front`): a bancada mostra tempo e efeito, não a pose.
- **Mecânicas do preenchimento de skills** (2026-11-19, GDD `skills-fill-2026-11-19`; números em `Balance.HALLOWED_ZONE/FAITH_BANNER_ZONE/SUNDER*/EMBER_SEED/DARK_OFFERING`):
  `zone` = chão que fica e pulsa (`TrapSystem.place_zone`, kind `zone` em `m["traps"]`; desenho `FxManager._zone_fx`; `ally_buff` entra em `BuffLooks.sources`);
  `sunder`/`sunder_consume` = cargas no debuff `sunder` (marca) que o finalizador gasta (`SunderSystem`); `seed` = semente que estoura no fim ou na morte do alvo e
  espalha o `dot` (`SeedSystem`, gancho no fim do debuff e em `_kill`); `sacrifice` = oferece as próprias invocações (`SummonRites`; `try_cast` recusa sem nenhuma).
  Condições de bot em `BotBrain._fill_ok`. Checks `_check_skill_fill` (≥ 8 por build, ≥ 4 gerais), `_check_zone_pulse`, `_check_sunder`, `_check_seed`, `_check_sacrifice`.
- **Escudo**: linha em `GearCatalog.SHIELDS` (modelo próprio em `tools/blender/shield_kit.py`, um por escudo; afinidade em `GearCatalog.SHIELD_AFFINITY` dá Juramento/Graça; ícone é foto do modelo: `tools/icons/shield_icons.tscn`; `shield_effect` = reação ao bloquear).
  Rode `build_kits` e `tools/icons/shield_icons.tscn` (com janela) + `--import`. Revisar: `-- --autostart=paladin --block_shot=<png> [--shield=<id>]`, `lineup.tscn -- --shields [--page=N] --anim=block_shield`, `--block_film`; montagem e guarda: `tools/blender/shield_mount.py` (sem args resolve `SHIELD_*` no idle; `-- --guard` acha o braço do
  `block_shield`; `-- --check` conta toques fora do braço esquerdo em idle/corrida/guarda, cada escudo nos clipes que ele toca). Mudou montagem ou pose: rode `--check`.
  Montagem rente (2026-11-15): todo escudo do jogador tem entrada em `chibi_kit.SHIELD_MOUNTS` (placa encostada no antebraço até onde o tamanho deixa)
  e a alça vai soldada na malha dele (não existe mais `wpn_off_grip`). Escudo novo ou pose de guarda/corrida mudada:
  `blender -b --factory-startup --python tools/blender/shield_mount_study.py -- --out=<pasta> [--only=<estilo>]` (procura, mede, fotografa antes/depois;
  `--kit_mounts` só confere as do kit, `--wear=<estilo de conjunto>` veste um conjunto na foto) e `python tools/blender/shield_mount_apply.py <pasta>/study.json`
  (o apply troca só os estilos do json; os outros ficam como estão).
  Escudos altos (2026-11-16): os 17 estilos de `shield_kit.TALL` (= `KitModel.TALL_SHIELDS`, mantenha os dois iguais) correm em `run_shield_tall` (braço do escudo quieto)
  e bloqueiam em `block_shield_tall` (braço mais baixo); montados, `block_ride_tall` (clipe do kit: braço aberto para a esquerda, placa de pé por fora do ombro da montaria; `chibi_kit.SHIELD_RIDE_TALL`, achado e conferido por `tools/blender/shield_ride_solve.py -- solve|check --mount=mob_horse,mob_dire_wolf_mount`). Os clipes só existem nos kits de `SHIELD_CLASSES`
  (`chibi_kit.animate_tall_shield`) e quem escolhe é `KitModel.tall_clip/run_clip/guard_clip` (`tall_shield`, ligado no `apply_equipment`); a montagem deles é medida nesses
  clipes (`ck.shield_clip`). Cinco têm o canto do cotovelo aparado (`shield_kit.ELBOW`, só no kit do jogador): mexeu lá = estudo `--only=<estilo>`, apply, kits e ícone.
  Escudo alto novo: entra em `TALL` e em `TALL_SHIELDS` antes do estudo. Revisar: `lineup.tscn -- --shields --styles=<estilo>,... --anim=run|block_shield [--phase=0.25]
  [--shield_view=game|side] [--plain]`, `--strip=<classe> --shield=<item>`, `--mounted --guard=<item>,... [--shield_side]`. Check `_check_tall_shields`.
  Escudo e chão (2026-11-17): o chibi tem o cotovelo a ~0,55 m do chão, então TODO escudo passava do chão (até 0,8 m). Nos kits de `SHIELD_CLASSES` o rig tem o osso
  `shield_tip.L` e a parte da placa abaixo do braço pesa nele em rampa (`chibi_kit.skin_shield_tip`); no jogo `ShieldGround` (`game/entities/shield_ground.gd`, criado pelo
  `KitModel`) sobe o osso só o que falta para a ponta ficar no chão do pai do kit (na sela e no pulo a placa volta inteira). Com o osso em repouso a malha é a de sempre
  (montagem, ícones, monstros). Medir: `--headless --path . tools/tests/shield_probe.tscn -- [--kits=paladin_male] [--all]` (ponto mais baixo por clipe antes/depois e
  arestas do escudo que cruzam a montaria na guarda montada); o check `_check_shield_ground_and_ride` exige 0 em todo clipe de pé (fora `die`/`gather_*`; até 8 cm em
  `cast_nature`/`atk_finisher`/`atk_leap`/`attack`) e 0 cruzamentos com cavalo e lobo. Escudo novo ganha a rampa sozinho; montaria nova: rode o `shield_ride_solve.py -- check`.
- **Build**: uma entrada `_b(...)` em `classes_catalog.gd` diz tudo da build: armas, armadura, atributos, skills em prioridade,
  `passives`/`set_extra`, `of` ("do X" das peças), `signature` (magia-assinatura + `look` do básico), `legend` (kind/name/skill
  da arma lendária; build com papel por arma em `GearCatalog.WEAPON_ROLES`: espada ataca com o `legend`, maça defende com Baluarte,
  escudo do conjunto em `DETERMINATION_SHIELDS` ganha Determinação) e, no Elementalista, `element`. Números por build ficam em `Balance` (`BUILD_POWER`, `SIGNATURE_BUILD_POWER`,
  `LEGEND_NUMBERS`; check `_check_build_entries`). Uma build nova ganha conjuntos lendários sozinha (`gear_catalog.gd`) e um
  **Ápice** (35/40/45, `design/gdd/apice-sets.md`) com uma linha em `GearCatalog.APEX` + números em `Balance.APEX_NUMBERS`; a regra do
  5 peças mora em `FusionEffects` (id `apice_<build>`; checks `_check_apex_sets`/`_check_apex_rules`/`_check_apex_save`, `--only=apex`).
  Acessórios lendários (Manto/Medalhão/Anel/Sinete 35/40/45, `GearCatalog.legendary_accessories`) também saem sozinhos, mas a build nova
  precisa de entrada em `Balance.LEG_ACC_BUILDS` (stat de cada peça, de `LEG_ACC_STEP`) e da arte (`item_icons.tscn -- --only=leg_acc_`); check `_check_legendary_accessories`.
- **Evolução** (skill ou dash): `data/catalog/talents_catalog.gd` (`TalentDef`; dash = `skill_id: "dash"`).
- **Item/equipamento**: `items_catalog.gd` (atributos FOR/AGI/VIT/WILL/INT vêm de equipamento e dos nós de atributo da teia). Ícone: sem `icon` próprio, arte pintada
  `art_<id>.png` por `tools/icons/item_icons.gd` (laço sobre todos os itens; forma por `ItemIcons.art_key`: tipo de arma, slot + `armor_style`,
  palavra no id do material; cor principal = `icon_color`, acabamento/gema/brilho pela raridade) sobre a moldura `slot_r<raridade>.png`
  (fotos de conjunto/escudo também vão na moldura, recuadas 10%).
  Forma nova = `_a_<chave>` em `item_icons.gd` (há check). Rodar `item_icons.tscn [-- --only=<id> --sheet=<png>]` (com janela) e `--import`.
  Loja do mercador (`npc_ui._shop`): grade da mercadoria e da bolsa, abas, clique/Shift, "vender materiais" (`junk_of`); revisar `--bag_shot=<png> --wins= --shop`.
  Bolsa ↔ boneco por arrastar e soltar (`windows._drag_from_bag/_drop_on_slot/_drop_on_bag`; clique = soltar sem arrastar); conferir com `--bag_shot=<png> --dnd_check`.
  Barra do HUD: poção da bolsa → F1-F3 e skill da janela K → 1-6 por arrastar (`hud._drop_potion_slot/_drop_skill_slot`, botão direito esvazia); mouse simulado: `--bag_shot=<png> --wins= --hotbar_drag_check`. Clique em janela não ataca/bloqueia (o segurar só vale se o clique começou no mundo, `player_controller.attack_down/block_down`): `-- --autostart=<c> --bag_shot=<png> --wins= --ui_click_check` (check `_check_ui_click_gate`). A barra (moldura, recarga em leque, atalhos, XP em 20 gomos) é `game/ui/action_bar.gd`; revisar com `-- --autostart=<c> [--preset=20] --screenshot=<png>`.
  Dash (Shift) na barra: vaga `ActionBar.dash_slot` (grupo das poções; leque + número de cargas, `hud._update_dash_slot`) e gomos nos pés
  (`game/player/dash_gauge.gd`, `DashGauge.pip_state`); revisar `-- --autostart=<c> --dash_shot=<pasta> [--dash_talent=ass_t_double_step]`.
  Reflexo Vaidoso no tom de quem olha: material `*_shade` fica fora da fusão (`RigidMerge.is_shade`) e `EntityView.update_shade`; foto `--reflection_shot=<pasta>`.
  Montaria (H): o ícone segue o tipo escolhido (`ActionBar.mount_icon/set_mount_kind`, `action_mount_<kind>.png`, fallback cavalo); tipo novo =
  entrada `mount_<kind>` em `ACTION_ICONS` do `make_icons.gd` (+ glifo, ex. `_g_wolf`) e `make_icons.tscn -- --only=action` + `--import` (check em `_check_action_bar`).
  Cuidador de montarias (`npc_ui.mount_options/pick_mount`, estáticos; botões "Em uso / Trocar para / (travado)" + linha com a quest que destrava;
  check `_check_mount_keeper_ui`): revisar `--bag_shot=<png> --wins= --mount_keeper [--quests=hx_ov_hatch | --mount_kind=dire_wolf]`.
  Barra de buffs/debuffs do HUD: ícone da skill/item que deu (`hud._buff_source`) ou `status_<estado>.png` (`make_icons.tscn -- --only=status`),
  tempo embaixo; revisar com `--bag_shot=<png> --status_demo --wins=`.
  A mesma arte boia sobre o baú no chão (`LootChest`) e aparece no aviso de item pego (`hud._on_item_gained`); revisar com `-- --loot_demo --screenshot=<png>`.
  Revisar: `-- --autostart=<classe> --bag_shot=<png>`. Armas novas por tier e
  lendários/conjuntos são gerados por loops em `gear_catalog.gd` (números em `Balance.GEAR_*`/`SET_*`/`LEGENDARY_*`).
- **Forja/alquimia**: não fazem armas nem armaduras (essas caem de monstro: `WorldSim.gear_pool` por tier, filtradas pela classe; nível 1 na loja).
  Fazem joias e capas por tier x tema (`RecipesCatalog.gear_recipes`, laço; 9 focos em `GearCatalog.THEMES` desde 2026-12-04: Guerreiro, Caçador, Sábio + Protetor VIT/FOR, Bravo FOR/AGI, Clérigo WILL/INT, Batedor AGI/VIT, Arcano INT/VIT, Místico WILL/VIT; os novos pedem os materiais/troféus do tema de origem, `GearCatalog.THEME_PARENT`/`theme_base`; mana em `Balance.MANA_ACC_THEMES`/`MANA_SAGE_THEMES`; check `_check_jewel_themes`) e Bolsas Ampliadas (`bag_t0..3`; bolsa tem limite de pilhas). Bolsas são vestidas em `Balance.BAG_SLOTS` (4) vagas, estilo WoW, repetidas valem
  (`SimEntity.bags`, `ItemSystem.equip_bag/unequip_bag`, `Sim.equip_bag`; +`Balance.BAG_SIZES` 6/8/10/12; tirar/trocar recusa se os itens não cabem); barra das vagas no topo da
  janela I (`windows._bag_bar`); revisar `--bag_shot=<png> --wins=inventory --bags=bag_t3,bag_t1`. Save: `bags` (o `bag_bonus` antigo vira N Bolsas II, `SaveSystem.load_bags`).
  Aprimoramento no ferreiro: `WorldSim.enhance`/`enhance_cost` (+1..+9, nunca quebra; `Balance.PLUS_*`), por CÓPIA: a peça aprimorada vira a versão `<id>+N` (`GameData.plus_item`, stats da base com o bônus; `ItemDef.base_id/plus`; saves voltam por `GameData.resolve_item`);
  brilho `plus_glow` no toon (`KitModel.plus_glow_color`). Material do lendário por nível: 20 élfico, 25/30 Prata Consagrada/Fragmento da Aurora,
  35 Insígnia da Horda/Presa de Troll (`Balance.PLUS_HORDE_*`, 2026-12-07: caem nos mapas 30-35), 40/45 Aço Anão/Brasa de Kharzun (só Ferreiro Anão). Revisar: `lineup.tscn -- --plus_demo --strip=<classe>` e `--bag_shot=<png> --wins= --enhance`.
- **Viagem pelos cristais** (2026-12-04): todo mapa de `MapsCatalog.CRYSTALS` em que o jogador entra fica conhecido (`SimEntity.known_crystals`, save `crystals`; save antigo deduz por `PortalSystem.crystal_backfill`); perto de um cristal (`Balance.CRYSTAL_TRAVEL_NEAR`) a janela dele lista os conhecidos com cristal ativo (`CRYSTAL_IF`) e viaja de graça (`Sim.crystal_travel`, o grupo perto vai junto). Check `_check_crystal_travel`.
- **NPC de serviço** (2026-11-25): `NpcServices` (game/ui/npc_services.gd) diz o serviço pelo `role` (mercador, depósito, ferreiro, alquimista, Mestre de Skills, relicária, cristal, quadro; tratador de `Balance.MOUNT_KEEPER_NPCS` = montarias): ícone `service_<serviço>.png` sobre a cabeça (`EntityView.service_icon`; com "!"/"?" vai para o lado), nome dourado e o mesmo ícone em pé no minimapa (`Minimap._draw_services`). Papel novo de serviço = entrada em `NpcServices.SERVICES`/`LABELS` + `SERVICE_ICONS` no `make_icons.gd` (+ símbolo `_g_*`) e `make_icons.tscn -- --only=service` + `--import`. Check `_check_npc_services`.
- **Boneco de treino** (2026-11-19): monstro `training_dummy` (`MonsterDef.dummy`, modelo `mob_training_dummy`, `mob_kit`), 99999 de vida, DEF/MDEF 0, nunca cai de 1 HP (`_deal_damage`/`_kill`),
  parado `Balance.DUMMY_REGEN_DELAY` s se recompõe e volta ao lugar (`MobSystem.update_dummy`); só o jogador e invocações dele (`SimEntity.player_owned`) o acertam (`is_hostile_to`),
  sem aggro/XP/saque; bots não o caçam nem ajudam nele. Lugares em `MapsCatalog.TRAINING_DUMMIES` (Aldara: pátio de treino do Quartel, ao norte da praça). Check `_check_training_dummy` (`--only=training_dummy`).
- **Janela de Skills (J)** (2026-11-19): `windows._book` (abas = builds da classe + "Gerais" (build "") + "Ascensão" a partir de `ASC_LEVEL`; bloqueadas em cinza),
  ficha de números de agora em `game/ui/skill_sheet.gd` (`SkillSheet`: `ProgressionSystem.resolve_skill` + Stats, mesmas contas de `_apply_skill`/`_apply_effects`/`calc_damage` sem sorteio).
  Efeito novo que deve aparecer na ficha: linha em `SkillSheet._effect_rows`. A janela K perdeu a lista de skills (ficou a barra + botão para a J). Check `_check_skill_book`;
  revisar `-- --autostart=<c> --bag_shot=<png> --wins=book [--book_tab=<build>|geral|asc] --level=<n>`.
- **Buffs longos** (2026-11-19): buffs de "ligar e esquecer" (armaduras de Gelo/Ossos/Abençoada, Casca, Carvalho, Bênção, Égide, Hino, Bênção do Bosque, Pacto Sombrio,
  Matilha, Lâmina Pestilenta) duram `Balance.BUFF_KEEP_S` (60 s; texto via `SkillsCatalog._keep_s()`); escudo absorvente e buffs de explosão (Fúria, Ira, Muralha...) seguem curtos.
  Buff novo desse tipo: entra em `run_tests.KEEP_BUFFS` (check `_check_keep_buffs`). Lentidão de gelo: `slow.frost` marcado em `GameData.load_all` (elemento frost ou tema ice) → `Combat.frost_attack_mult` (check `_check_frost_aspd`).
- **Monstro**: `monsters_catalog.gd` + loot table + spawner em `maps_catalog.gd` (+ modelo `mob_<id>` no Blender).
  **Metamorfose** (xamã que vira bicho; `core/sim/systems/shift_system.gd`, contrato no topo do arquivo): `MonsterDef.shift_forms = [{"form": <id>, "weight": n}]` (+ `shift_cast` s, 0 = `Balance.SHIFT_CAST_S`); a forma é outro MonsterDef completo (modelo, vida, skills, alcance, `ranged`, aggro/leash, nome curto "Urso" → placa "Xamã (Urso)"), `shift_stealth` = entra furtiva e o 1º golpe é emboscada × `SHIFT_AMBUSH_MULT`, `kite` = atirador que recua a menos de `SHIFT_KITE_DIST`. Sorteia 1 forma por luta (rng da sim) ao ganhar alvo, conjura, troca guardando o % da vida/aggro/buffs; volta no leash, `reset_boss` ou `SHIFT_REVERT_S` s fora de combate. Morre como a forma, mas XP/saque/quest KILL/Rei contam pela BASE (quest mira o id da base; forma com `xp: 0` e sem loot). Desenho: `EntityView._swap_monster_model` (troca o modelo quando `monster_def` muda) + `FxManager._on_monster_shift` (`Events.monster_shift`, tema nature). Check `_check_monster_shift` (`--only=shift`).
- **Enxame do Ato IV** (GDD `ato4-enxame-50-55` §3/§7; resumo em `docs/DESIGN.md` "Ato IV — O Enxame Vivo"): monstro do enxame = linha em
  `MonstersCatalog.ACT4_BROOD` (`<família>_b1..b3` = ninhada, `[ninhada, família]`); atributos pela F2 × `Balance.SWARM_UNIT_MOD` × `BROOD_MODS`, facção
  `swarm`, modelo por `MonstersCatalog.swarm_model` (`ACT4_FINAL`, senão `mob_<família>[_b2|_b3]`; sem GLB cai no `ACT4_STANDIN`). Quest "mate N" da família
  conta as 3 ninhadas (`family:<família>`). **Biomassa**: `CreepSystem` (core/sim/systems/creep_system.gd, contrato no topo; estado só em `m["creep"]`,
  criado no `load_map` se algum spawner tem `MonsterDef.creep_node` {radius 14-24, mother}); números SÓ em `Balance.CREEP_*`; spawner `creep_only` nasce
  só em casa com biomassa (Boca-de-Raiz); chefe liga/limpa arena por `CreepSystem.set_region`; golpe `on_creep`/`creep_all` só pega quem pisa nela.
  **Sinapse**: aura com `elo: true` e desânimo `feral: true` em `Balance.MOB_AURAS` (`AuraSystem.mob_aura`/`is_feral`). Estágio do mapa = spawners/NPCs
  com `if`/`unless` nas missões de `MapsCatalog.ACT4_STAGE_QUESTS` (S1 `hx4_wall` .. S4 `hx4_mother`). Checks `--only=creep,creep_hazards,synapse,act4_mobs,act4_maps,act4_wp6,act4_quests`;
  bots `_check_bot_act4` (`BotSwarm`); sondas `sim_probe -- --creep_test --phases --map=creep_probe` (fase `creep`) e `--census` (linha `CREEP` por mapa).
- **Tributo do Ato V** (GDD `ato5-tributo-55-60` §7; resumo em `docs/DESIGN.md` "Ato V — O Tributo"): regra em `TributeSystem`
  (core/sim/systems/tribute_system.gd, contrato no topo; estado só em `m["tribute"]`, criado no `load_map` quando `MapDef.tribute` não é vazio;
  nunca no hub, fora do save); números SÓ em `Balance.TRIBUTE_*`. Custo só por morte (`WorldSim._kill` → `on_death`); altar = `MonsterDef.tribute_altar`;
  ondas/Ecos = spawner com `tribute_min` (+ `monster_ids`); o 100 chama o `herald` por `WorldBossSystem.summon_to`; arena do Campeão = `MonsterDef.tribute_arena`.
  Monstro votivo = linha em `MonstersCatalog.ACT5_GRADE` (`<família>_g1/_g2`, atributos por `_act5_mods`: F2 × `VOTIVE_UNIT_MOD` × `VOTIVE_GRADE_MODS`), Ecos em
  `ACT5_ECHOES`; estágio do mapa = `MapsCatalog.ACT5_STAGE_QUESTS`. Checks `--only=tribute,tribute_spawns,tribute_herald,tribute_arena,act5_mobs,act5_maps,act5_open,act5_quests,game_end,act5_rewards,act5_colours`;
  sondas `tools/tests/tribute_probe.tscn` (ritmo, AC5-08), `sim_probe -- --tribute_test --phases --map=tribute_probe`, `--census` (linha `TRIBUTE`); foto do medidor `--spot_shot ... --tribute=<n>`.
  Fim do Jogo: `GameEndScreen` (game/ui/game_end_screen.gd), `SimEntity.game_end_seen`, `MapsCatalog.ACT5_END_QUEST`; foto `-- --autostart=<c> --game_end_shot=<png>`.
  Corcel de Bronze: `MOUNT_KINDS.bronze_steed`, modelo `mob_mount_bronze_steed` (`tools/blender/votive_bosses.py`). Relatório de fechamento: `production/qa/act5-wp13-report.md`.
- **Lugar** (cabana com NPC, acampamento, santuário, entrada de dungeon): uma linha em `PLACES` no `build_<zona>.py`; a forma
  vem de `tools/blender/zones/places.py`. NPC novo vai em `MapsCatalog.PLACE_NPCS` e toda cabana dá quest (lateral, em `quests_catalog.gd`).
  `_check_places` exige os 4 tipos por zona e prova que tudo é alcançável a pé. `PLACE_CONFLICT` no build = lugar colado em estrada/rio.
- **Casa que abre** (interior): entrada em `MapsCatalog.INTERIORS` (casa do JSON mais perto de `house`, sala, móveis, NPCs); porta só do jogador
  (`player_only`), saída volta para a frente da casa; `MapDef.interior`. Móvel novo = função em `prop_kit.py` (+ `BUILDERS`) e `build_all(only=[...])`.
  Revisar: `-- --tour=<pasta> --tour_map=<in_id>`. Morador que passeia: `MapsCatalog.VILLAGERS` (`wander`/`route`).
- **Dungeon**: entrada em `places.DUNGEONS` + `MapsCatalog.DUNGEON_DEFS`; o mapa sai de `build_dungeons.py` (forma única por loop).
  É mapa compartilhado (`MapDef.parent_map`), não instância; bots não caçam lá sozinhos.
  Dungeon ramificada: `layout` em `places.DUNGEONS` (salões + ligações, `build_dungeons.build_graph`; rocha sólida sela as alas). `door` = selo para outro mapa
  (`parent_map` em cadeia, que bots seguem). `bosses` no `DUNGEON_DEFS` se houver mais de um; NPCs de dentro em `PLACE_NPCS[<dungeon>]`.
- **Faixa de nível (teste de jogo)**: `--headless --path . tools/tests/band_probe.tscn -- [--from=10] [--to=20] [--trials=16] [--only=audit|duel] [--mob=<id>] [--why]`
  (auditoria das quests + caçada de 4 monstros seguidos por bot do nível; `travou` com `--why` mostra por quê). Mexeu em monstro da faixa: rode.
- **Chefe com mecânica**: dano escala com quem luta contra ele (`Balance.BOSS_CROWD_MULT`, `MobSystem.crowd_of`; check `_check_boss_crowd`);
  `MonsterDef.phases` (`hp`, `say`, `skills`, `summon` [+`pick`], `enrage`, `ward` = corte de dano enquanto um lacaio vive) em `MobSystem.update_boss`;
  `berserk_after` (s de luta → dano × `Balance.BOSS_BERSERK_MULT`); `SkillDef.mob_pick` (`far`/`random`/`soft`: num CHEFE a skill mira outra vítima, o aggro fica no tanque;
  `SkillsCatalog.BOSS_PICK` liga em skills já existentes); efeitos `barrage` (círculos avisados que caem depois, `m["hazards"]`, `MobSystem.place_barrage/update_hazards`; bots fogem)
  e `pull` (gancho). Skill de invocar (`boss_summon`) ou BUFF de chefe vale a qualquer distância (`MonsterBrain._skill_reach`): lacaios no ritmo da recarga.
  Grupos e faixas (campo/elite/grupo) em `boss_probe.GROUPS/BANDS`; `--bands` imprime `OUT_OF_BAND`, `--kite` testa atirador a 9,5 m+, `--why` mostra dano por fonte e estado do chefe. `intro`/`last_words` = falas de abertura/queda; lacaios com 0 XP via `summon` ou efeito `boss_summon` (nunca o `summon` de jogador).
  Chefe sem alvo reseta (`reset_boss`). Calibre rodando a luta com bots: eles têm ATK de equipamento do nível, bem acima do inicial.
  Sonda: `--headless --path . tools/tests/boss_probe.tscn -- [--party=1,3] [--trials=20] [--boss=<id>,...]` (vitórias, tempo, mortes).
  Use 20+ lutas (solo oscila ±10 pontos com 20; confirme com 40). Tabela calibrada em `docs/DESIGN.md` (Chefes).
  Aviso de skill nova de chefe segue a gramática de cor (`FxManager.DANGER*`, cabeçalho do `BossSigView`): dano = vermelho-laranja (área fraca
  + borda + miolo que cresce), seguro = frio/areia, dividir = dourado, sombra/controle = roxo; identidade do chefe pela FORMA, nunca por cor
  contrária (`glow_*` verde/ciano de prop de aviso vira quente, ex. `SHARD_GLOW`). Golpe físico de monstro = tema `blood`, não `physical`.
  Skill com `islands` = entrada em `BossSigView.ISLAND_LOOKS` (estilo em `ISLAND_STYLES`; o mar `sea` é só da Maré Cheia, `mob_tide_flood`); check `_check_island_looks`.
  Dano de zona avisada no chão (assinatura/perigo de chefe) NÃO é esquivado pela AGI (decisão 2026-11-13): passa por `BossSignatures._hit` →
  `_deal_damage(..., dodgeable=false)`; só sair da zona salva. Mecânica nova de chão de chefe usa o mesmo caminho (check em `_check_boss_sig_rules`).
  Aviso de golpe no chão vivo (Pulso do Coração, Maré Viva): com o plano da biomassa na tela são as VEIAS que acendem na cor de dano (shader
  `creep_ground`, `CreepView.update_warn`; ver `zonas.md` "Aviso do chão vivo nas veias"), nunca o chão inteiro; os quadrados de `BossSigView._creep_warn` são a reserva.
  Ato IV (WP8, `docs/DESIGN.md` "Ato IV — chefes do Enxame", check `_check_act4_bosses`): fase com `ward_of` (prefixo dos lacaios que seguram o
  escudo), `ward_each` (escudo × vivos) e `drop` (skill que sai); `boss_summon`/`summon` com `own`; efeitos `lay_eggs` (ovos com tempo),
  `lobe_channel` (canal R-C nos lacaios), `tide_half` (meia arena de biomassa); barrage `creep_targets`/`creep_all` + `drag`; marca `need`/`fail_summon`;
  ilhas `spots_alt`. Chefe com `creep_node` (raio 0 = só liga a grade da biomassa do mapa).
  Ato V (WP8, `docs/DESIGN.md` "Ato V — chefes votivos", check `_check_act5_bosses`): fase com `feed_r`/`feed_mult` (raio/força do
  `Balance.TRIBUTE_FEED` do chefe, em `e.sig`); `tribute_arena` aceita `death_need: "duel"`, `death_below` (vida), `death_atk` (+% ATK por
  queda, buff `arena_fury`), `fast_at`/`fast_gap` e `braziers` com `rel` (offsets da casa; `TributeSystem.brazier_points`); efeitos `hunt`
  (Caçada: faixa até quem está a > `gap` m de todo aliado, cães no fim) e `duel` (anel que prende o desafiado; quem entra sangra);
  ilhas `at_alt`; marca `chains` (roxo); `boss_summon`/`summon` com `far`. Trono Rubro: `idle_throne` -> `rise` (EntityView._sig_base).
  Arenas sem mapa no catálogo: `boss_probe.PROVISIONAL` (chão plano com o chefe no ponto do boss_hint).
  Bots do Ato V (WP9): `BotTribute` (core/sim/ai/bot_tribute.gd; números `Balance.BOT_TRIBUTE_*`; `docs/DESIGN.md` "Ato V — bots no Tributo"):
  altar na escolha/foco, sem 2º bando com o medidor alto, Bandeira Faminta, Caçada, Desafio, Glória Sem Fim. Check `_check_bot_act5`; A/B `--no_tribute_ai`.
- **Preparo das skills (C8, decisão do usuário 2026-11-23)**: skill de classe **pesada** = poder >= `Balance.HEAVY_SKILL_POWER_MULT` (2x) o do
  básico da classe (já com `BUILD_POWER`) começa em >= `HEAVY_SKILL_STARTUP_MIN` (0,2 s): `GameData._heavy_startup` sobe sozinho ao carregar
  (o clipe acompanha, `EntityView.windup_timing`); investida (`dash`) e Suprema ficam fora. Teto `SKILL_STARTUP_MAX` (0,3 s), com **exceção escrita**
  até `SKILL_STARTUP_EXCEPTION_MAX` (0,6 s) para: invocação (`summon`), área grande (raio >= `BIG_AREA_RADIUS` 4 m), golpe no chão (GROUND) com raio
  >= `GROUND_AREA_RADIUS` 2 m (o preparo é o aviso para o grupo), canal e skill de ascensão. Subiu o preparo e o clipe corre demais depois do impacto
  (`combat_probe` FLAG)? Aumente a `recovery` (ex.: Apunhalar 0,3). Check `_check_heavy_startup`.
- **Resposta/fluidez do combate**: `--headless --path . tools/tests/combat_probe.tscn -- [--class=<id>,...] [--verbose]` (nível 30, cada build, bonecos parados):
  latência do comando, trava, encadear no básico, buffer, dash cancela, impacto do clipe no tick do dano, golpe que para antes da fase ativa
  e quanto o boneco fica parado entre básicos segurados. `FLAG` = problema; mexeu em timing de skill ou clipe, rode e deixe em 0 (o Cruzado tem 0,16 s de ritmo de arma pesada, aceito).
  Formas de bicho: `EntityView.FORM_CLIP` manda o gesto humano para `maul/pounce/slam/roar/brace` (`druid_sets.form_clips`); gesto longo repete na fase ativa (`ACTIVE_LOOP`).
  Filme de clipe de monstro/forma: `lineup.tscn -- --mob_strip=<modelo> --anim=<clipe>`.
- **Barra do chefe (C4, 2026-11-23)**: `game/ui/boss_bar.gd` (`BossBar`, topo central do HUD; estáticos puros `pick/engaged/phase_marks/cast_info/mech_of`): chefe de verdade (`BossLock.is_lockable`) a até `Balance.BOSS_LOCK_RELEASE` m brigando com você ou o grupo (ameaça/aggro/dano) ou o travado; nome, fases ◆/◇ + marcas na vida, %, "Protegido" (ward), conjuração (canal de assinatura com "interrompa!", contragolpe, Muralha, preparação/canal ≥ `CAST_MIN_S`) na cor da gramática de perigo (`AccessSettings.tele_color`). Check `_check_boss_bar`; revisar `-- --autostart=<c> --boss_bar_shot=<pasta> [--boss=<id>] [--bar_skill=<id>]`.
- **Retorno no corpo e no som (C3, 2026-11-23)**: `HitReact` (game/fx/hit_react.gd, nó do main, ouve `damage_dealt`): personagem com golpe ≥ 8% da vida inclina o tronco por cima do clipe (`HitFlinch`, SkeletonModifier3D aditivo, ~0,3 s, sem tirar o controle); chefe tem postura (não encolhe no clarão; só golpe ≥ 5% ou interrompido). Controle no corpo: `BuffLooks.CC_LOOKS` (estrelas, raízes `CcLook.roots`, rastro `CcLook.drag`, anel de gelo só no lento de gelo). Som por alvo: `Sfx.HIT_SOUND` (arma) e `Sfx.IMPACT_SOUND` (tema), banco `hit_blunt/hit_chop/hit_pierce/impact_*`. Check `_check_hit_feedback`.
- **Trava no chefe (Tab, 2026-11-18)**: só apresentação, `game/player/boss_lock.gd` (`BossLock`, funções puras) + `PlayerController` (ação `lock_target` no InputMap).
  Só chefe de verdade (`is_boss`, sem `elite_of`, sem `decoy`) até `Balance.BOSS_LOCK_RANGE`; o sob o cursor vence o mais perto; sem chefe = aviso "Nenhum chefe por perto".
  Travado: W/S = raio, A/D = órbita no raio guardado (persegue um ponto `BOSS_LOCK_ORBIT_AHEAD` à frente no círculo: não espirala), mira de TUDO = chefe (a sim limita GROUND ao alcance).
  Solta: Tab, chefe morto/sumido/resetado (`adds_epoch`), troca de mapa, além de `BOSS_LOCK_RELEASE`, jogador morto; montar NÃO solta. Marca: `LockMarker` (mira dourada nos pés + seta branca), etiqueta "Travado" no HUD.
  Check `_check_boss_lock`; revisar: `-- --autostart=<c> --lock_shot=<pasta> [--boss=<id>]` (imprime `LOCK_SHOT` com o raio antes/depois do D).
- **Arco de golpe por família de arma** (`game/fx/weapon_arcs.gd`, `WeaponArcs`; só apresentação, nunca muda tempo nem dano): no tick do dano de golpe
  físico em cone (básico e skills de leque) desenha um crescente do tamanho do cone REAL da `SkillDef`, faíscas/estrela no alvo e hit-stop LOCAL (só quem bate e quem apanha).
  `FAMILIES[<tipo de arma>]` = aparência: `band` (cor da faixa no tema físico; tema mágico usa a cor do tema puxada para o branco, `THEME_WHITE`, e `THEME_WHITE_BY`
  por tema, ex. `blood` 0,35: o vermelho cheio é do aviso de golpe), `rim` (contorno; família invertida = faixa escura e contorno claro, os machados), `glow`, `stop_mult`
  (× quadros de parada da sim, teto `STOP_CAP_FRAMES`), `angle_pad/inner/tilt/height/life/push`; arco em pé exige `S_KEYS`, cunha de estocada `W_KEYS`; `"on": false` = só cor decidida.
  Cores: `production/qa/attack-arc-colours.md`. `CLIP_ARC["clipe|família"]` (ou `"clipe|*"`) = `[lado, forma, início]`: lado +1/-1/0 (para onde a lâmina corre no impacto;
  0 = de cima), forma `F` crescente deitado / `S` em pé / `W` cunha, 3º número opcional = progresso com que o arco nasce (golpe já passou do pico). Os lados saem da tabela de
  golpes medida nos kits, `production/qa/evidence/attack-arcs/swing_table.json` (evidência; os checks `_check_weapon_arcs*` a releem). Família nova: linha em `FAMILIES`
  (cor aprovada no doc de cores) + linhas `CLIP_ARC` dos clipes dela conferidas na tabela + check; sem linha a arma fica no rastro antigo.
  **Formas de bicho do Druida** (onda 6): `FORM_FAMILY` (lobo/Alfa = `form_wolf`, urso = `form_bear`, Ent = `form_ent`) vence a arma; marcas no CHÃO (forma K, riscos de garra,
  `K_KEYS`, nunca aro/disco (`QUIET_FORMS` = Ent, urso, lobo, Alfa: o pisão sai sem o aro do golpe em volta de si), alfa ≤ 0,6, vida ≤ 0,2 s, sempre a cor da forma, nunca a do tema: vermelho no chão é aviso de chefe) por `FORM_ARC["clipe do bicho|forma"]` = `[tipo rake/skid/stomp/bite, x, z, quadro(, alfa)]`
  (contato medido no modelo; quadro > 0 = gancho da `EntityView`, a 2ª garra do maul); `FORM_STANDING` = crescente em pé (galho do Ent). Pool próprio `K_POOL`.
  Medir ossos de um GLB por quadro: `--headless --path . -s tools/lineup/arc_measure.gd -- --model=<glb> --clip=<clipe> [--bones=hand.R,hand.L] [--from=N --to=N]`.
  Revisar: `tools/lineup/arc_film.sh --class=<c> [--build=<b>] [--main=<item|tipo>] [--off=<item|tipo|none>] [--skill=<id|basic|basic_phys>] [--name=<rótulo>] [--cams=9,24]
  [--map=<id> [--at=x,z]] --out=<pasta>` (várias tomadas: `--take=<rótulo>:<skill>:<main>:<off>[:<build>[:<forma>]]` repetido, `--form=<wolf|bear|alpha|ent>`; um Godot por câmera, janela fora da tela, sem som):
  `strip_cam<C>_<rótulo>.png` (18 quadros a 60 Hz, impacto em amarelo) + `.txt` (tempo/clipe por quadro) e `full_cam<C>_<rótulo>_imp.png` (tela inteira logo depois do dano).
- **Colheita**: ponto em `MapsCatalog.GATHER[<mapa>]` (item, forma `herb|herb_blue|ore|star|shell|mushroom|relic|crate`, centro, raio, quantos); a sim espalha
  (`GatherSystem.spread_gather`), F colhe (`GatherSystem.start_gather/update_gather`), visual em `game/world/gather_view.gd`. Item novo precisa de arte (`item_icons`).
- **Entrega**: quest COLLECT com `give_items` (o pacote) e `turnin_npc` diferente do `giver_npc`. XP de quest é escalada por faixa (`QuestsCatalog.scale_xp`):
  o número escrito vale como peso; o teste confere 40-50% da faixa e 10+ quests por faixa.
- **Portão de progressão**: `MapsCatalog.PORTAL_GATES` (id do portal → `level`, `quest`, `quests` = várias, todas exigidas, `bosses`, `text`); vale só para o jogador. Save sem `save_version` passa por `grandfather_gates`.
- **Cidade com identidade / evento de estrada** (GDD `living-towns`): centro e quadrantes de cidade em `tools/blender/zones/town_dress.py` (lotes `Dress`;
  zona antiga sem `Zone` usa `town_dress.shim`; resumo em `data["town"]["centerpiece"]`, check `_check_town_identity`). Rotina de NPC = linha em
  `MapsCatalog.LIVING_NPCS[<mapa>]` (`flow` = não para nos pontos da rota, ponto `[x, z, s]` = parada; check `_check_living_routes`, mapa novo entra em `TOWN_LIVING`).
  Evento de estrada: ponto em `EVENT_POINTS` do `build_<zona>.py` (vira `SPAWN_event_<tipo>_NN` e `events` no JSON → `MapDef.road_events`; `EVENT_CONFLICT` = ponto fora das regras)
  + regras em `MapsCatalog.ROAD_EVENTS[<mapa>][<tipo>]` (monstro, vítima, falas, prêmio consumível) + números `Balance.EVENT_*`; sim em `RoadEventSystem`
  (`Sim.road_event_status/road_event_start`). Filmar: `-- --autostart=<classe> --event_shot=<png> [--event_point=N]`. Check `_check_road_events`.
  Faixa élfica viva (GDD `elf-band-living`, 2026-11-24): `alarm: [x, z]` num NPC de rotina = abrigo enquanto houver leva de investida/cerco viva no mapa
  (`NpcSystem.alarm_on` = `RoadEventSystem.raid_on`; `alarm_cry` = grito + trompa em `AmbientLife._on_alarm`); regra de evento aceita `if`/`unless`
  (o tipo some do sorteio); `MapsCatalog.CATALOG_EVENT_POINTS` = pontos provisórios só para mapa cujo JSON não tem `events`. Check `_check_elf_living`.
- **Investida / sentinela**: rota em `z.data["raid"]` no `build_<zona>.py` (from, route, target, radius) + levas/ritmo/falas em `MapsCatalog.RAIDS`;
  `RaidSystem` (relógio só com o jogador no mapa) e a marcha em `MonsterBrain._march`. Sentinela = NPC com `fighter` (monstro `guard_*` dá
  atributos), `gear` e `route`, em `MapsCatalog.FOREST_NPCS`; `GuardBrain`. Calibrar: `--headless --path . tools/tests/raid_probe.tscn -- [--trials=20] [--bots=0,1,3]`
  (repelidas, chegada, mortes, `presos` = FLAG). Filmar: `-- --autostart=<classe> --raid_shot=<png>`.
- **Cerco Vivo** (GDD `design/gdd/act2-siege-life.md`; P1 = Porto Esperança): `MapsCatalog.SIEGE[<mapa>]` (→ `MapDef.siege`) liga o relógio do
  `SiegeSystem` (core/sim/systems/siege_system.gd) no lugar do relógio de cada rota: uma leva por vez, revezando os `segments` (trechos da
  paliçada: `{id, quest, label, route}`). Trecho aberto = rota `cerco_<id>` (`unless "quest|close_all"`; no WorldState um id `"a|b"` vale com
  qualquer uma das duas) e a Horda entra pela brecha; fechado = a leva daquele lado vai ao `gate_route`. `pressure` (1ª linha que vale: 3 Fúria,
  2 Cerco, 1 Fustigar = só `low_route`, 0 Paz) escala frequência/tamanho/leva grande (`Balance.SIEGE_EVERY_MULT/SIZE_MULT/BIG_NTH`). Assédio =
  rota `kind: "harass"` (`harass_route`, `harass_mob`): atiradores no `from`, salva de círculos avisados em % da vida (não esquivável, só
  jogador/bots, fora de `SiegeSystem.safe_points`). Batedores = `MOB_PATROLS` com extras `{"horn": true}` (não contam em `MapDef.has_hunting`).
  Reserva = sentinela com `responder` (prefixo `port_r_`). Repelida = buff `colonia_de_pe` + conta quest `DEFEND` (tipo novo: `target_id` = mapa);
  chegou e não foi repelida = Chamas (só visual: marcadores `fire` de `z.data["fx"]`, `game/world/siege_fx.gd`, que também faz a fumaça
  `smoke`/`smoke_low` com `if`/`unless`). No Blender: `build_city_port.SEGMENTS` (espelho dos `segments`; há check), peças `pal_<id>_obra_*` /
  `pal_<id>_pronta_*` e lotes com `tag` em `act2_dress.port_siege` (casas queimadas/novas, refugiados, torre, enfermaria). Números só em
  `Balance.SIEGE_*` (cadência "Intenso": leva a cada 90 s). Checks `--only=siege`; medir: `raid_probe.tscn -- --map=city_port --side=cerco_ne --bots=0`
  (uma rota) e `-- --map=city_port --siege_run=1800 --bots=0 --level=32 [--quests=...]` (relógio de verdade: repelidas, intervalo entre eventos,
  XP/min); fotos: `-- --autostart=paladin --siege_shot=<pasta> [--quests=hx_palisade]`.
- **Bot líder** (2026-11-23): jogador passa a liderança (janela P "Líder" ou `/lider <nome>`; retoma com "Retomar a liderança" ou `/lider`) → `BotLeaderSystem`
  (estado em `BotBrain.lead`): completa o grupo (papel que falta primeiro, um convite por vez, segura a saída na vila até encher), espera o jogador e conta o plano
  no canal do grupo (falas `BotsCatalog.LEADER_LINES`, ritmo `Balance.BOT_LEADER_*`; janela P mostra o plano, `Sim.party_plan`). Só no grupo do jogador. Check `_check_bot_leader`;
  filmar `-- --autostart=<c> --bot_leader_shot=<png> [--bot_leader_wait=<s>]`.
- **Bots com Memória** (2026-11-26, GDD `design/gdd/bots-com-memoria.md`, contrato da UI `production/session-state/wave3-contract.md`): elenco fixo de `Balance.ROSTER_SIZE` bots por save
  (`RosterSystem`, estado `Sim.roster`/`Sim.social`, `SimEntity.roster_id`; liga só com `Sim.roster_start()`, chamado em `main._spawn_player`; save antigo sorteia dos bots de agora), lembranças
  (`salvou`, `grupo`, `abandonou`, `ajudou_pedido`, `perdeu_saque`, `corrida`; pesos `BOT_MEMORY_WEIGHT`), rival (`RIVAL_CLASS`, ±1 nível, notícias, corrida de chefe com título), pedido de socorro
  (`BOT_HELP_*`, `Sim.help_requests`), comemoração e ritmo de fala (`BOT_CAST_LINE_GAP`, `ROSTER_CHAT_GAP`; `RosterSystem.can_speak`). Guildas em `GuildSystem` (`Sim.guilds`): a do elenco no
  `GUILD_LEVEL` (nome de `BotsCatalog.GUILD_NAMES`), fundar no NPC `GUILD_NPC_ROLES`, guildas de bots `BotsCatalog.BOT_GUILDS` (GvG); chat = canal `"guild"`. Falas `BotsCatalog.ROSTER_LINES`.
  Save: campos `roster`/`guild`. Check `_check_roster` (`--only=roster`); foto: `Sim.dev_social_demo(level)`.
  Rival no grupo (2026-12-04): Convidar na aba Rival (`Sim.rival_invite[_error]`, `RosterSystem.rival_invite`): de qualquer mapa, larga o grupo de bots
  (`PartySystem.joins_player_anyway`: rival e membros da guilda, só quando o jogador convida), sem limite de nível; fala `rival_party_join`; corrida suspensa. Também na janela P (`windows._rival_invite_row`); convidado pelo jogador, rival/guilda que montou outro grupo no meio larga e aceita (`BotBrain.wants_party`). No seu grupo e no mesmo mapa, provoca no canal do grupo a cada `Balance.RIVAL_PARTY_TALK_MIN..MAX` s (`RosterSystem._rival_party_talk`, falas `rival_party_banter`). Check `_check_roster_rival_invite`.
  Banco (2026-12-04): bots põem o que acharam, da bolsa/ouro deles, na loja da vila (`GuildBankSystem.bot_stash`, chamado no `BotBrain` antes de `_sell_materials`;
  `Balance.GUILD_BANK_*`); o pulso não cria item (`GUILD_BANK_ROLL_DEPOSITS`), membro em mapa congelado "caça longe" para a própria bolsa e faz a volta (`_away_trip`, `GUILD_BANK_AWAY_KILLS_PER_MIN`); tirar pede crédito (`GUILD_BANK_TAKE_CREDIT`) e a peça vai para o corpo do bot.
  Check `_check_guild_bank_bot_stash` (`--only=guild_bank`); sonda `tools/tests/gbank_probe.tscn -- --minutes=60 --tiers [--map=<id> --party=N] [--rival]`.
  Teto `GBANK_SLOTS` (2026-12-07): `_trim` só tira o que um BOT pôs (o do jogador nunca some; antes as cartas dele, as mais baratas, saíam primeiro);
  com as vagas cheias só de itens do jogador, `deposit_error` recusa ("Banco cheio").
  Guilda que cresce (2026-12-01, GDD §3.4b): 1 recruta (bot novo do elenco) a cada `GUILD_RECRUIT_EVERY` níveis, teto `GUILD_MEMBERS_MAX`
  (`GuildSystem.grow`, campo `recruits`), passo de nível (2026-12-03: piso `GUILD_FLOOR_BEHIND` em `keep_pace`, a cada passada/subida de nível/carga/Convidar; XP de abate
  × `GuildSystem.catchup_mult` e avanço sozinho `_trickle` para quem está `GUILD_CATCHUP_FROM`+ atrás, com ou sem corpo; `GUILD_CATCHUP_*`)
  e Convidar de qualquer mapa sem limite de nível/afinidade (`Sim.guild_invite_member[_error]`; encomenda do banco = `GuildBankSystem.recall`,
  `PartySystem.party_invite_error` isenta `GuildSystem.is_mate`), botão no cartão do membro em `GuildUi._member_row`. Check `_check_guild_growth` (`--only=guild_growth`).
- **Cartas de monstro** (GDD `design/gdd/cartas.md`, listas `cartas-ato1.md`/`cartas-ato2.md`): dados em `data/catalog/cards_catalog.gd` (`COMMONS`, `CORES`, `FAMILY`, `GROUP_NAMES`), números SÓ em `Balance.CARD_*` (uma lista por efeito com um valor por faixa de `CARD_TIER_LEVELS`), regras/ganchos em `CardSystem` (efeito novo = entra em `CardSystem.HOOKS` + texto em `CardsCatalog.describe`). Arte: `tools/icons/card_icons.tscn` (com janela) + `--import`. Monstro novo com XP > 0 e spawner precisa de carta (check `_check_cards`, `--only=cards`). Sonda: `card_probe.tscn -- [--level=N] [--per_mob]`; fotos `-- --autostart=<c> --cards_shot=<pasta> [--cards_act2]`.
- **Maestria do 60** (Paragon, GDD `design/gdd/fim-de-jogo-60.md` §7, pacote E1): no 60 o XP vai para `SimEntity.paragon_xp` (`ProgressionSystem.gain_xp` → `ParagonSystem.gain`);
  nível n → n+1 custa `ParagonSystem.xp_for(n)` = `xp_for_level(59)` × `PARAGON_XP_MULT` × (1 + `PARAGON_XP_GROWTH` × n), 1 ponto por nível, sem teto. 4 abas (`ParagonSystem.TABS`):
  Atributos (`attr_*`, +`PARAGON_ATTR`, sem teto), Ataque, Defesa, Utilidade (`PARAGON_CAP` pontos por stat); valor por ponto em `Balance.PARAGON_STEP` (chaves de `Stats.STAT_KEYS`;
  novas: `aoe_pct` = dano de skill de área, `Combat.is_area_skill` (SELF/GROUND/CONE com raio, fora o básico); `mp_regen_pct`; `gold_find_pct` em `CardSystem.gold_mult`). Soma em
  `SimEntity.paragon_bonus` (formato de buff, entra no `recompute_stats`). Reset grátis. API `Sim.paragon_add/paragon_add_error/paragon_reset/paragon_info`; evento `Events.paragon_changed`.
  Bots no 60 (D9) não juntam XP: `ParagonSystem.bot_catchup` os põe no nível do jogador e `bot_spend` gasta em rodízio por `Balance.PARAGON_BOT_ORDER[<papel>]` ("main" = atributo da build).
  Save: campo opcional `paragon` = {xp, level, alloc} (save antigo = 0; ponto acima do teto/stat que saiu volta livre). Janela `ParagonUi` (game/ui/paragon_ui.gd, ação `ui_paragon`,
  padrão N); no 60 a barra de XP mostra a Maestria (`ActionBar.set_paragon_xp`). Check `_check_paragon` (`--only=paragon`); revisar
  `-- --autostart=<c> --level=60 --bag_shot=<png> --wins=paragon --paragon=160 [--paragon_tab=attributes|attack|defense|utility] [--paragon_spend]`.
- **Fendas do 60** (GDD `design/gdd/fim-de-jogo-60.md` §2-§4/§8/§13, pacotes E2/E4): regra em `RiftSystem` (core/sim/systems/rift_system.gd, contrato no topo);
  catálogo `MapsCatalog.RIFTS` (as 5: `rift_velthar`/`kharzun`/`lumeria`/`hive`/`votive`; id → nome, masmorra de origem `source`, 1º chefe `boss`, Guardião, ato,
  `echo` e as 4 `quests`) e `MapsCatalog._rift` (MapDef `instance`, um eco de NPC, portal `rift_exit` para a frente da Pedra). Mapa: `data/zones/<rift>.json` (E3,
  bloco `"rift"`: entry, echo_npc, seal, boss_hall, guardian_hall, objects, exit) quando existe; senão o cenário PROVISÓRIO da masmorra de origem, sem os chefes
  dela, com o 1º chefe e o Guardião postos e os pontos calculados (`_rift_layout` → `MapDef.rift_layout`). **Missões de dentro (E4)**: o eco na entrada dá
  `RIFT_QUESTS_DRAWN` das 4 (sorteio do rng da sim) quando o jogador chega a `RIFT_ECHO_NEAR` m; tipos `kill` (alvos nascem nos `objects`), `use` (objeto no
  `m["gather"]` com a chave `rift`, F só do jogador, forma em `GatherView._rift_shape`; bots nunca), `reach` (fachos jade do `RiftView`) e `collect`
  (`RIFT_COLLECT_DROP` por abate); fora do diário, no topo do rastreador (`RiftUi.tracker_text`). **Selo do Guardião**: colisores `rift_seal` (anel de
  `RIFT_SEAL_SEGMENTS` caixas no provisório, parede do JSON no E3; `MapGeometry.stage_on`) até o 1º chefe cair E `RIFT_SEAL_QUESTS` missões estarem feitas;
  abre com `rift_changed(id, "seal")` e a barreira jade do `RiftView` (game/world/rift_view.gd) some. Caçadas (`QuestsCatalog.hunts`) ignoram as Fendas. O mapa só existe na sim com a Fenda aberta: `RiftSystem.open`
  cria do zero (spawners cheios de uma vez e `spent`: não repõem; `WorldSim.load_map` recusa a Fenda fora disso) e o jogador sair (portal, G, troca de mapa)
  fecha no tick seguinte (`RiftSystem.tick` → `close`: bots do grupo saem junto, o resto some, `sim.maps.erase`). Só o grupo do jogador (o jogador vira o
  líder; `RiftSystem.admits` no `party_catchup`; bot de fora no mapa é mandado para casa; `BotBrain._plan_trip` ignora `instance`). Escala por entidade
  (`SimEntity.rift_level/rift_hp_mult/rift_atk_mult`, aplicada no `recompute_stats`; o MonsterDef do catálogo não muda): todo monstro vira o eco do 60
  (`RiftSystem.echo_def`: F2 do papel no 60) × `RIFT_HP_BASE·RIFT_HP_GROWTH^(L−1)` / `RIFT_ATK_BASE·RIFT_ATK_GROWTH^(L−1)`; XP × `1 + RIFT_XP_MULT_PER_LEVEL·L`.
  Sem relógio (D5). O Guardião cai = `rift_mark` (Marca da Fenda, pilha 9999, não vende) `RIFT_COINS_BASE + RIFT_COINS_PER_LEVEL·L` (+`RIFT_QUEST_COINS` por
  missão de dentro, E4) e `SimEntity.rift_best[<fenda>]` = L+1 (L+2 com as missões, E4). Morrer dentro renasce na entrada (`ProgressionSystem.respawn_character`).
  Acesso: nível 60 + `MapsCatalog.ACT5_END_QUEST` + perto da Pedra; nível ≤ maior aberto. Números SÓ em `Balance.RIFT_*`. Pedra das Fendas = `MapsCatalog.RIFT_STONES`
  (papel `Balance.RIFT_NPC_ROLE`, serviço `rift` em `NpcServices`), janela `RiftUi` (game/ui/rift_ui.gd, modo `rift` do `npc_ui`). API `Sim.rift_open/rift_open_error/
  rift_info/rift_leave`; evento `Events.rift_changed`. Save: campo opcional `rift` = {"best": {...}}; a Fenda em andamento nunca vai no save (`RiftSystem.save_place`/
  `loaded_place` = frente da Pedra). Fenda nova: linha em `RIFTS` + `Music.MAP_THEME` + `.jpg` em `assets/ui/loading` + entrada em `loading_art.ZONES`.
  Checks `_check_rift`, `_check_rift_missions` (`--only=rift`); fotos `-- --autostart=<c> --rift_shot=<pasta> [--rift_level=N] [--rift_id=<fenda>]` (Pedra, janela,
  entrada, eco, objeto, bando, selo fechado/aberto, vitória); custo: `sim_probe.tscn -- --rift=<fenda> [--rift_level=25] --tiers [--at=x,z]` (AC8 ≤ 10 ms/tick).
  Som e eco (E6): `Sfx.rift_sound(state, antes, agora)` liga o `Events.rift_changed` aos sons `rift_open`, `echo_chime`, `rift_quest`, `rift_seal`,
  `rift_victory` + `rift_marks` (Mestre: `ancestral_buy`/`ancestral_forge`); o eco de NPC (`rift_echo_*`) ganha `EchoLook` (game/fx/echo_look.gd: brilho jade,
  flutua e pisca, só apresentação). Check `_check_sfx_rift` (`--only=sfx`); QA em `production/qa/e6-qa.md`.
- **Sets Ancestrais / Mestre das Fendas** (2026-12-05, GDD `fim-de-jogo-60.md` §4/§6, pacote E5; resumo em `docs/DESIGN.md`): raridade 5
  (`ItemDef.RARITY_ANCESTRAL`, jade, `UiKit.RARITY_NAMES/COLORS`, moldura `slot_r5`). Conjuntos gerados em `GearCatalog.ancestral_sets` (um por build com
  entrada em `GearCatalog.ANCESTRAL` + `Balance.ANCESTRAL_NUMBERS`: `main` 2 peças, `sig` mod da assinatura 4 peças, `hook` + números do 5 peças;
  ganchos em `FusionEffects` id `ancestral_<build>`). Build nova = linha nas duas + `ACT5_VISUALS` (a malha) + ícones `set_icons.tscn -- --only=anc_<estilo>` e
  `item_icons.tscn -- --only=anc_<classe>_<build>` + `--import`. Loja/aprimorar/Chave/drop do Guardião em `AncestralSystem` (`Sim.ancestral_*`, `Sim.rift_key_buy`),
  janela `AncestralUi` (modo `ancestral` do `npc_ui`), NPC `MapsCatalog.RIFT_VENDORS` (papel `rift_vendor`, serviço em `NpcServices` + `SERVICE_ICONS`).
  Checks `_check_ancestral_sets/_shop/_drop`; fotos `-- --autostart=<c> --ancestral_shot=<pasta>`.
- **Masmorras Grandes do 60** (2026-12-08, GDD `design/gdd/fim-de-jogo-60-masmorras-raides.md`, M0-M3; resumo em `docs/DESIGN.md`): as 5 Fendas
  (mesmos ids) são masmorras de 5 chefes, 22-26 bandos, atalhos e um evento, em Normal/Heroica/Mítica L. Mapa: `tools/blender/zones/build_dg60.py --
  --only=<fenda> --export` (+ `dg60_<fenda>.py`, `dg60_dress.py`; conferir `check_dg60_json.py`/`check_rift_json.py`; alas da R1 (`rift_heart_w1`/`_w2`/`rift_heart`): o mesmo `check_dg60_json.py` entra no modo ala sozinho (bloco `raid_wing`/`raid` com `wing`, ou `--wing`)); bloco `"dungeon"` do JSON →
  `MapDef.dungeon`. Instância genérica `InstanceSystem` (contrato no topo; raide nova reusa), evento novo = `kind` no `DungeonEventSystem` (+ desenho
  em `DungeonEventView`), mecânica de chefe da masmorra = `MapsCatalog.rift_boss_mods`, afixo = `AffixSystem`, marcas/Cofre = `VaultSystem.add_mark`;
  números SÓ em `Balance.DG60_*`/`MYTHIC_AFFIX_*`/`VAULT_*`/`BOT_DG_*`. Bots: `BotDungeon` (só grupo sem o jogador). Diário U = `EncounterJournal`
  (lê dos dados). Save: `dungeon60`, `vault` (opcionais). Checks `--only=dg60_arena,dg60_boss_mods,dg60_events,dg60_gate_view,bot_dungeon,instance_system,mythic_affixes,vault,encounter_journal`;
  sonda `tools/tests/dungeon_probe.tscn -- --dg=<fenda> --diff=normal|heroic|mythic [--trials=N]`.
- **R1 em 3 alas** (M5, 2026-12-10, GDD `fim-de-jogo-60-masmorras-raides.md` §5.4; resumo em `docs/DESIGN.md` "M5"): ala = mapa = instância
  (`MapsCatalog.R1_WING_MAPS`, `RAID_LADDER[<raide>].wings` com `map`/`bosses`/`loot`; `RaidLadderSystem.entry_map/raid_of_map/first_open_wing/_advance`;
  portal `wing_<mapa>` com os chefes da ala em `PORTAL_GATES`). Ala nova de raide = mapa no `DUNGEON_DEFS` + linha em `wings`; bloco `raid_wing` do JSON
  (`MapsCatalog.wing_block`; o `raid` de rota continua investida, `is_raid_route`). Pontos de mecânica = `boss_hint` do JSON (`MapDef.boss_points`,
  `MobSystem.hint_points`; reserva `Balance.R1_HINT_FALLBACK`). Conselho = `MonsterDef.council` (`CouncilSystem`: vida/aggro/reset/morte juntos;
  Heroica `council_link` + área dividida; bots `BotDungeon.council_hold`). Transição de chefe = chaves de fase `retreat`/`hold`/`shift_to`/`world_mark`
  (`MobSystem`, `ShiftSystem.apply_to`). Heroica por `rift_boss_mods` com `heroic_set`/`heroic_swap`/`heroic_patch`; ajuste fino (não conta como mecânica): `heroic_hp` (× vida do eco; Conselho `R1_COUNCIL_HEROIC_HP`) e `heroic_berserk_s` (Eco `R1_ECHO_HEROIC_BERSERK_S`); prêmio `heroic_mount`/`heroic_title`.
  Números SÓ em `Balance.R1_*`. Checks `--only=r1_`; sondas `raid10_probe.tscn -- --raid=rift_heart --wing=N [--boss=<id>]` e
  `boss_probe.tscn -- --party=5 --boss=<chefe do R1>` (o Conselho nasce com os 3).
- **R2 em 3 alas** (M6, 2026-12-10, GDD `design/gdd/m6-r2-r3-proposta.md` §1; lado da sim): mesmo molde do R1. `MapsCatalog.RAID_LADDER` é `static var`
  = `RAID_LADDER_ALL` sem as alas cujo JSON não existe (`R2_WING_MAPS`, `r2_wings_ready`): sem o Blender a R2 é a ala de hoje (Crisálida + Coração).
  Salão da Crisálida: `r2_hall_ready` (JSON do `hive_heart` com o spawner dela); antes, `Balance.R2_CHRYS_FALLBACK_AT`. Pontos `boss_hint` (council, pens,
  combs, lobes, roots, maw_nodes) com reserva `Balance.R2_HINT_FALLBACK` (`MobSystem.hint_xz` para `boss_r2_*`). Chefes `boss_r2_*` em
  `MonstersCatalog._r2_raid_bosses` (Conselho `voices`; Crisálida -> Mariposa por `hold`/`shift_to`), skills `SkillsCatalog._r2_skills`, modelos novos por
  `MonstersCatalog.r2_model` (GLB ou substituto `R2_STANDIN`). Heroica em `rift_boss_mods("hive_heart_w1|_w2|hive_heart")`; montaria `coral_scarab`
  (`raid`), título `Balance.R2_HEROIC_TITLE`. Coração: O Último Batimento a 25% (também na Normal). Números SÓ em `Balance.R2_*`. Checks `--only=r2_`;
  sonda `boss_probe.tscn -- --party=5 --boss=boss_r2_chrysalis,boss_choir_heart` (os das alas 1/2 dão SKIP até o JSON chegar).
- **R3 em 3 alas** (M6, 2026-12-10, GDD `m6-r2-r3-proposta.md` §2; lado da sim; notas `production/session-state/m6-r3-sim-notes.md`): o molde do R2 no Trono Rubro.
  Alas `R3_WING_MAPS`/`r3_wings_ready` (sem JSON: Arauto + Trono no mapa de hoje); Salão das Oferendas `r3_hall_ready` (antes, `Balance.R3_HERALD_FALLBACK_AT`); pontos
  `boss_hint` (council, standards, pans, pans_alt, spouts, gates, altars, trenches, herald_retreat, quarters) com reserva `Balance.R3_HINT_FALLBACK`. Chefes em
  `MonstersCatalog._r3_raid_bosses` (Conselho `sworn` com Laço por grupo `Balance.COUNCIL_LINK_BY_GROUP`; Arauto -> Arauto Desperto por `hold`/`shift_to`), skills
  `SkillsCatalog._r3_skills`, modelos `r3_model` (substitutos `R3_STANDIN`). Regras novas: `tribute_arena.hunger` (Bandeira Faminta / Colheita, `TributeSystem._hunger`;
  nunca no hold nem com lacaio dele) e `fresh` (medidor zera no 1º tick de luta, `arena_fresh`); fase `front_guard` (`MobSystem.front_guard_of`); `spawn_adds` com `ids`
  (eco sorteado do Preço dos Cinco, Trono 25%, também na Normal); faixas `barrage` com `hint` (`BossSignatures._hint_lines`, pick all/random/fullest); marca com `split`
  + `BotDungeon.split_soak` (Pesagem: duas marcas, cada bot vai a uma). Heroica em `rift_boss_mods("throne_heart_w1|_w2|throne_heart")`; montaria `veiled_ash_lion`
  (`raid`), título `Balance.R3_HEROIC_TITLE`; Escada Completa (as 3 Heroicas) = `RaidLadderSystem.ladder_done/_ladder_feat`, título `Balance.LADDER_FEAT_TITLE`
  e a montaria com `ladder` (`concord_steed`). Números SÓ em `Balance.R3_*`. Checks `--only=r3_`; sonda `boss_probe.tscn -- --party=5 --boss=boss_r3_herald,boss_red_throne`.
- **Masmorras Temáticas** (2026-12-11, GDD `design/gdd/masmorras-tematicas.md`; resumo em `docs/DESIGN.md` "Masmorras Temáticas"): uma grande e ramificada
  por ato, instância do grupo do jogador: `dg_frost_abbey` (22-25, entrada `field_ruins`), `dg_ghost_ship` (37-40, `city_port`), `dg_veiled_library` (46-48,
  `city_lumeria`), `dg_drowned_temple` (52-53, `field_spore`), `dg_dwarf_deep` (57-58, `field_forge`). Regra em `ThemeDungeonSystem` (core/sim/systems/theme_dungeon_system.gd,
  contrato no topo; corrida kind `"theme"` sobre a `InstanceSystem`, estado em `sim.rift_run`, fora do save; API `Sim.theme_dg_open/_open_error/_info/_pick/_door_near/_leave/_tracker`).
  Mapas: `MapsCatalog.THEME_DUNGEONS` (curto, nome, ato, faixa, entrada, cores) + `_theme_dg` (JSON `data/zones/<id>.json` do `build_theme_dg.py`, blocos `dungeon`/`theme_dg`/`boss_hint`,
  lido por `_tdg_from_json`; sem JSON, provisório plano `_tdg_provisional`/`TDG_LAYOUT`, lado `THEME_DG_SIZE`). O portal `tdg_<curto>` do mapa de entrada só posta
  `Events.theme_dg_door`: perto (`THEME_DG_DOOR_NEAR`) o HUD mostra "[F] Porta" e abre `ThemeDgDoorUi` (game/ui/theme_dg_door_ui.gd, modo `theme_dg_door` do `npc_ui`:
  "Recomendado: nível X–Y", Normal/Heroica, Entrar). Sem trava de nível; Heroica = Normal vencida + `THEME_DG_HEROIC_LEVEL`. Vagas `west/east/north/hall/final/secret`
  (`MapsCatalog.theme_slot_ids`; conselho `_a/_b/_c`, só o `_a` dá XP/saque/carta; vaga sem MonsterDef conta limpa): ala caída abre a porta `tdg_short:<ala>`,
  `THEME_DG_SEAL_WINGS` alas abrem `tdg_seal`, as 3 acendem o objeto secreto (gather com a chave `secret`, F só do jogador, fora do minimapa) que abre `tdg_secret`.
  Nível pelo progresso (`THEME_DG_PROGRESS` por vaga, passo `THEME_DG_LEVEL_STEP`, `ThemeDungeonSystem.level_def`); Heroica = eco do 60 da `InstanceSystem` × `unit_mods` do monstro × `THEME_DG_HEROIC` (`ThemeDungeonSystem.heroic_mults`; NÃO os `DG60_*`, sem fúria por tempo) +
  `ThemeDungeonsCatalog.BOSS_MODS` (+1 mecânica no final e no secreto). Conteúdo em `data/catalog/theme_dungeons_catalog.gd` (`ThemeDungeonsCatalog`: `DUNGEONS/SHORT/NAMES/ACT/LEVELS/BOSS_LEVEL`,
  `BOSSES`, `FAMILIES` → `PACKS`, `QUESTS`, `TITLES`, `SECRET_OBJECT`, `SECRET_REWARD`, `EVENTS` (kinds `escort`/`plug_holes`/`hold_reading`/`floodgates`/`elevator` no
  `DungeonEventSystem`), guardiões `NPCS` (`MapsCatalog._tdg_keepers`, no `echo_npc` do JSON), `CITY_GIVER`, `BOSS_MODS`); monstros `MonstersCatalog._theme_dg_monsters/_theme_dg_bosses/_theme_dg_loot`
  (ids `tdg_<curto>_<vaga>` e `tdg_<curto>_<família>[_n]`; `_n` = notável com a Prece, `THEME_DG_MEND_*`; modelo `tdg_model` = GLB `mob_tdg_<curto>_final|secret` ou `TDG_STANDIN`,
  escala `TDG_MODEL_SCALE`; modelos em `modelos.md`, `theme_bosses_a/_b.py`), skills `SkillsCatalog._theme_dg_skills`, ilhas em `BossSigView.ISLAND_LOOKS`, missões `QuestsCatalog.theme_dg`
  (3 por masmorra, Q1..Q5), cartas (`CardsCatalog`, grupos `tdg_<curto>_a/_b`, família `TDG_FAMILY`), `Music.MAP_THEME` = `masmorra`, `loading_art.ZONES`.
  Números SÓ em `Balance.THEME_DG_*`: vida/ATK do chefe = F2 × `THEME_DG_PARTY_HP`/`THEME_DG_ATK[curto]` no catálogo, × `THEME_DG_BOSS_HP[vaga]` na instância (nunca no catálogo);
  conselho `THEME_DG_COUNCIL_*`; bandos `THEME_DG_PACK_MODS`; XP/fúria `THEME_DG_BOSS_XP`/`THEME_DG_BERSERK`; mecânicas `THEME_DG_RING/LINE/CIRCLE/ISLAND_*`, `THEME_DG_CHANNEL_*`, `THEME_DG_ADD_HP`/`WARD`.
  Prêmios (`final_prize`/`secret_prize`): final = lendário da build na 1ª vitória (depois `THEME_DG_LEGEND_REPEAT`; Heroica do 60 +`THEME_DG_HEROIC_PLUS`, chance de Ancestral, marca do Cofre),
  secreto = título (`TITLES`, em `SimEntity.raid["titles"]`); vitórias e "secreto achado" em `SimEntity.dungeon60[id]` (save `dungeon60`). Montaria Wyrm-Filhote de Geada
  (`MOUNT_KINDS.frost_wyrmling`, missão `tdg_frost_q3` = matar o secreto do Mosteiro) e tingimento Barco-Espectro (7ª cor do cavalo, `THEME_DG_DYE_KIND/INDEX/COLOR`, travado em
  `MountSystem.dye_owned` até `dye:horse:6`, dado pelo secreto da Viúva). Fora das Caçadas (`QuestsCatalog.hunts`); bots de fora são expulsos (`InstanceSystem.expel_outsiders`);
  o líder anuncia a ala (`BotLeaderSystem.announce_wing`, falas `wing_next/wing_seal/wing_final`). Masmorra nova (6ª): id em `THEME_DUNGEONS` e em todas as tabelas do
  `ThemeDungeonsCatalog`, chefes/bandos/skills pelos geradores `_theme_dg_*`, `THEME_DG_PARTY_HP`/`THEME_DG_ATK[curto]`, cartas + arte (`card_icons.tscn`) + `--import`, missões
  (+ `quest_codes.tscn`), NPC `CITY_GIVER` no mapa da cidade, `Music.MAP_THEME`, `loading_art.ZONES`/`BOSSES`, JSON pelo `build_theme_dg.py`. Checks `--only=theme_dg`
  (`_check_theme_dg_maps/_run/_json/_door_ui/_content`); JSON: `python tools/blender/zones/check_theme_dg_json.py [ids]` (`TDG_CHECK <id> ok`); sondas
  `boss_probe.tscn -- --party=5 --trials=20 --boss=tdg_frost_west,tdg_frost_final [--tdg_heroic --lvl=60]` (arenas `tdgp_<chefe>` com o × da vaga) e
  `dungeon_probe.tscn -- --dg=dg_frost_abbey --level=25 [--diff=heroic]`; foto `-- --theme_dg_shot=<pasta>` (`a_door_locked`, `b_door_heroic`, `c_inside`).
- **Arena PvP** (2026-12-11, GDD `design/gdd/arenas-pvp.md`; só no 60, sem escala, Insígnias + loja): regra em `ArenaPvpSystem` (core/sim/systems/arena_pvp_system.gd, contrato no topo;
  estado em `Sim.pvp`, luta em `pvp["match"]`, fora do save), números SÓ em `Balance.PVP_*`/`ARENA_PVP_*` (bloco "PvP"). Lados = `SimEntity.pvp_side` "A"/"B" (`is_hostile_to`/`is_friend`;
  invocação herda), vida × `PVP_HP_MULT` (`recompute_stats` com `pvp_side`), dano/cura × `PVP_DMG_MULT`/`PVP_HEAL_MULT` (`_deal_damage`/`_heal`; fora do círculo a cura × `PVP_ZONE_HEAL_MULT`), controle com retorno decrescente `CcDrSystem._apply_pvp` (`PVP_DR`), morto fica caído até o fim, sem perda de XP.
  Formatos 1x1/2x2/3x3 (`PVP_FORMATS`); o time completa com bots do grupo e recrutas pelo papel (`_fill_roles`); adversário da tabela de bots (`pvp["bots"]`, pulso `bot_season_tick` com rng próprio)
  e o rival a cada `ARENA_PVP_RIVAL_EVERY`. Mapas `MapsCatalog.PVP_ARENAS` (`pvp_pit/pvp_bridge/pvp_garden`, JSON `data/zones/pvp_*.json` bloco `arena` de `build_pvp.py`; sem o JSON, provisório plano).
  Preparo segura a largada (portões sem colisor), círculo fecha depois de `ARENA_PVP_SHRINK_S`. Elo por formato, faixas `PVP_RATING_TIERS`, temporada `PVP_SEASON_H`. Loja `PVP_SHOP` (títulos em
  `SimEntity.raid["titles"]`, montaria `arena_steed` recolor do Corcel de Bronze, consumíveis). Bots: `PvpBrain` (core/sim/ai/pvp_brain.gd, hook no `BotBrain._think`). Mestre da Arena
  (`MapsCatalog.ARENA_MASTERS`, papel `Balance.PVP_NPC_ROLE`, serviço `pvp`), janela `ArenaPvpUi` (modo `pvp` do `npc_ui`), placar `PvpHud`. API `Sim.pvp_*`; evento `Events.pvp_changed`; save `pvp` (opcional).
  Recrutas do lado do jogador entram no grupo dele na luta (`_join_party`). Check `_check_pvp` (`--only=pvp`); sonda `tools/tests/pvp_probe.tscn -- [--fmt=1x1|2x2|3x3] [--fights=8] [--matrix [--part=i/n]]
  [--builds=c:b,...] [--hp=/--dmg=/--heal=] [--verbose] [--trace] [--phases]` (só os mapas da arena, ~0,2 ms/tick; JSON da arena em cache: `MapsCatalog._pvp_cache`).
- **Casa de Leilões** (2026-11-27, GDD `design/gdd/casa-de-leiloes.md`): regra em `AuctionSystem` (`Sim.auction_*`; números `Balance.AUCTION_*`), Leiloeiro por `MapsCatalog.auction_npc(<mapa>)`,
  janela `AuctionUi` (game/ui/auction_ui.gd, modo `auction` do `npc_ui`; `static var src` = sim falsa nos testes). Campo de texto da janela: o pulso do mercado (`Events.auction_changed`) não
  reconstrói com foco num `LineEdit` (`AuctionUi.defer_refresh` + `npc_ui._process`); SpinBox novo liga o `text_changed` do `get_line_edit()` (`AuctionUi._typed`). Checks `--only=auction,auction_ui`;
  sonda `tools/tests/auction_probe.tscn [-- --hunt]`; fotos `-- --auction_shot=<pasta>`.
- **Grupo (party)**: regras na sim (`PartySystem`, via `Sim.party_*`, `kill_sharers`; aliado = `SimEntity.is_friend`), números em `Balance.PARTY_*`,
  bots em `BotBrain._follow/_gather_party/wants_party`; UI em `hud.gd` (quadros/convite/comandos de chat) e janela `party` (P).
  IA de grupo por papel da build (posição contra chefe, ameaça, cura no tanque, tirar lacaio; `Balance.BOT_*`, check `_check_bot_group`; tanque seguidor abre sozinho no chefe a até `BOT_TANK_PULL_BOSS` m do líder, `BotBrain._tank_pull`, check `_check_tank_pull`). Medir:
  `boss_probe.tscn -- --party=5 --comp=paladin:guardiao,bishop:sacerdote,... [--why]` (aggro no tanque, `frente` = dano no lugar errado, `ritmo`, `cura_tq`).
  Sob pressão: `--dmg=6` (ATK/MATK do chefe ×6; grupo de 4 vence ~80%) ou `--under=N` (bots N níveis abaixo); `baixa`/`baixa_tq`/`pocoes`/`mortes` medem a cura.
  **Bots presos** (2026-11-17): povoado murado (`town_radius` + portões no JSON, com ou sem `is_town`) passa por `BotBrain._route` (portão com histerese, anel em volta
  do muro `_ring`); monstro calmo com a linha bloqueada não é escolhido (`MapGeometry.line_walkable`); sem chegar perto em `BOT_CHASE_STALL` s larga e ignora (`_stalled`/`_drop`);
  ponta de rio a ≤ 3 m de lago fecha (`MapGeometry.river_lake_joins`); seguidor espera na porta só do jogador (`_wait_at_door`; catchup e portal do grupo não entram em casa).
  Medir: `tools/tests/stuck_probe.tscn -- --minutes=30 --seed=<n> --out=<json>` + `python tools/tests/stuck_cluster.py <jsons>`; checks `_check_bot_unstuck`, `_check_water_lines_walk`.
  **Faixa dos bots** (2026-11-18, `BotBandSystem`): cidade nasce na faixa dela (`spawn_levels`, `BOT_BAND_SLACK`) e espalhada (`spawn_spots`: no máx. `BOT_SQUARE_CAP` na praça);
  bot sem cristal volta/renasce no povoado com cristal da faixa (`home_map`, `BOT_HOME_STEP_UP`; no grupo do jogador = casa do jogador, via `PortalSystem.home_of(e, sim)`);
  à toa em povoado de faixa baixa sai para caçar (`below_band`); ponto de encontro com menos gente (`BotBrain._pick_hangout`). Medir: `sim_probe.tscn -- --ticks=18000 --census` (`BAND`/`BANDAVG`); check `_check_bot_band`.
- **Quest**: `quests_catalog.gd` (KILL/COLLECT/TALK/CRAFT/REACH; NPC giver precisa existir em algum `MapDef.npcs`). `prereq_all` junta ramos, `reward_gear_tier` dá peça vestível, `repeatable` é recompensa de quadro.
  Chegada (REACH) com `turnin_npc` no lugar: quem chega sem ter pegado a missão também a recebe de quem a entrega, e ela fecha na hora (`QuestSystem.arrival_offer`; ex.: Isolda e "A Ponta de Lança"; check `_check_reach_turnin_offer`).
  Título por repetições de um repetível (Quebra-Altares, Q5-R01 × 10): `Balance.QUEST_COUNT_TITLES` (a missão fica até `count` vezes em `quests_completed`, sem campo novo no save; `QuestSystem.repeat_count`, `SimEntity.honor_title`).
  **Código** (2026-11-27): toda missão tem `QuestDef.code` (`Q1-07`; repetível `Q1-R07`; ato pela seção do catálogo) da tabela congelada
  `data/catalog/quest_codes.gd`, mostrado no rastreador, na janela L e no NPC (`QuestDef.coded_title()`). Missão nova: rode
  `--headless --path . tools/tests/quest_codes.tscn` (só acrescenta, nunca renumera). Check `_check_quest_codes`.
- **Mapa/zona**: siga "Layout de zonas" abaixo (`/layout-zone`). O `MapDef` continua sendo a verdade da sim
  (obstáculos = colisão, portais, spawners, NPCs); o visual da zona vem do Blender (`map_<zona>.glb`).
- **Som**: banco em `assets/audio/sfx/<nome>_<n>.<ogg|wav>`, todo gerado por `python tools/audio/build_sfx.py [--only=<nome>,...]` (+ `--import`; `--only` refaz só esses nomes): `CC0` = arquivos dos pacotes
  do OpenGameArt (baixados para `.godot/sfx_cache`), `SYNTH` = funções `s_<nome>` (biblioteca padrão, semente fixa). Nome novo precisa de volume em `Sfx.VOL`
  (`game/audio/sfx.gd`; há check) e de um gancho em evento lá. Tema de skill novo = entrada em `Sfx.THEME_SOUND`. Monstros: `Sfx.MOB_VOICE` (id ou prefixo → [entrar em luta, lançar skill, morrer]),
  `CAST_SOUND` (skill com som próprio na fase ativa), `EFFECT_SOUND` (no impacto), `AURA_SOUND` (aura de `MonsterDef.aura` em laço, ex. tambor do Agitador), `BUFF_SOUND` (buff de monstro que pulsa enquanto dura, ex. regeneração do troll).
  Assinaturas de chefe: `SIG_WARN` (skill `boss_signature` → [fase em que o desenho aparece, sons]; toda assinatura precisa, há check) e `SIG_EFFECT`
  (impacto/quebra, inclusive ids que não são skill: `BossSignatures.*_FX`).
  O smoke imprime `SMOKE SOM:` (o que tocou).
- **Música**: `game/audio/music.gd` (`Music`, criado no `main`, barramento `Music`): tema do lugar (`Music.MAP_THEME` / `theme_for`: masmorras,
  fortalezas, interiores por família), por cima "chefe" (chefe de verdade em luta a 32 m) e "investida" (leva no mapa). Faixas CC0 do OpenGameArt
  em `assets/audio/music/<tema>.<ogg|mp3>`, geradas por `python tools/audio/build_music.py` (licença conferida na página de cada faixa; créditos
  em `CREDITS.md`). Mapa ou tema novo = entrada aqui e lá (check `_check_music`). O smoke imprime `SMOKE MUSICA:`.
  Ato V (2026-12-03): `concordia` (S0) / `concordia_calm` (de S1, `hx5_line`), `ash`, `forge`, `citadel`, `votive_arena` (masmorras; `arena` já é o campo da guilda), `throne`, e `fim` na tela Fim do Jogo (`Music.END_THEME`).
  Sons do Tributo: `altar_break`, `tribute_drum` (25/50/75, tom sobe), `tribute_horn` (100 e Arauto), `hound_howl`, `votive_cry`; martelo de forja por `PLACE_HAMMERS` com `sound`. Marca da Caçada/Correntes do Arauto viram ícone de status (`Hud.boss_marks_of`, chave `prey` no perigo); `--spot_shot ... --tribute=<n>` fotografa o medidor.
- Sempre adicione um `check(...)` em `tools/tests/run_tests.gd` para conteúdo/regra nova.
- **Chaves dos catálogos** (check `_check_catalog_keys`): os `_mk` passam por `CatalogUtil.fill` (chave que o Resource não tem
  = falha no teste, não some mais em silêncio). Stat de passivo/`set_extra`/bônus/buff só de `Stats.STAT_KEYS` (stat novo = ler
  em `Stats.compute` E pôr na lista); efeito de skill só de `SkillDef.EFFECT_KEYS` (efeito novo = entra na lista e o `_s` o manda para `effects`).
- **Refatorar catálogo sem mudar dado**: `--headless --path . tools/tests/catalog_dump.tscn -- --out=<arquivo>` antes e depois
  (skills, itens, conjuntos, classes, monstros, quests, receitas, mapas, evoluções; dicionários em ordem) e `diff` vazio.

- **Arte do início** (tela inicial; spec `design/ux/start-flow.md`): cenário 3D `tools/blender/menu_set.py` → `assets/models/menu_set.glb` (acampamento de Aldara ao entardecer; vazios `SPOT_pedestal`, `CAM_title/list/create`, `LIGHT_fire`, `LIGHT_lantern`,
  `MS_flames`, `MS_sparks`; cores em `menu_set.DUSK`; revisar com `tools/menu_set_view.tscn -- --menu_set_shot=<png>`); `tools/blender/menu_silhouette.py` → `assets/models/menu_silhouette.glb` (manequim do pedestal do espaço vazio, clipe `idle`);
  `tools/blender/menu_logo.py` → `assets/ui/logo_ragnaex.png` + `logo_subtitle_<ato>.png` (`menu_logo.SUBS`, `-- --sub=ato5`, 4º campo opcional = `pal`/`accent` do ato; o título mostra o ato mais novo, `TitleScreen.SUBTITLE` = Ato V, e `SUBTITLE_W` segue a largura do PNG; o `ato4` fica para a tela "Fim do Ato III" e o `ato5` para a do "Fim do Ato IV", `Hud.ACT_END_LOGO`). Carregamento: `tools/blender/loading_art.py` (`blender -b --factory-startup --python tools/blender/loading_art.py -- [--only=a,b] [--scale=0.5] [--top] [--sheet]`)
  tira uma foto por zona do modelo real (`map_<zona>.glb` + `data/zones/<zona>.json`) e grava `assets/ui/loading/<mapa>.jpg` (1600x900; 58 hoje, os 7 do Ato V inclusos); `LoadingScreen` lê `res://assets/ui/loading/<mapa>.jpg` e sem arquivo usa o degradê de entardecer.
  **`ZONES` (nome, chão, clima, câmera) e `BOSSES` (modelo do chefe por masmorra) em `loading_art.py` espelham o catálogo À MÃO**: mapa novo, mudança de `ground_color` ou chefe novo de masmorra = atualizar lá e refazer o `.jpg` (check `_check_loading_art`: `.jpg` de todo mapa com cenário fora os interiores, nome/chão de `ZONES`, modelo/escala de `BOSSES`, chefe com spawner no mapa).
- **Mineração, Lapidação e Gemas** (2026-12-11, GDD `design/gdd/profissoes.md` §3.2-§3.4; P3 = engaste no personagem, P4 = tirar custa ouro): pontos `ore` da colheita viram
  veios (`MiningSystem`: tier pela faixa do mapa em `Balance.MINE_TIERS`, `MINE_TIME`/`MINE_RESPAWN`, pedra bruta `rough_<tipo>_<t>` com `MINE_GEM_CHANCE`, veio rico fixo
  por mapa × `MINE_RICH_MULT`; abaixo do nível de Mineração do veio sai só o minério). Veios novos em `MapsCatalog.MINE_VEINS` (somados depois do `GATHER`). Itens/receitas em
  `data/catalog/gems_catalog.gd` (`GemsCatalog`: minérios novos, brutas, gemas `gem_<tipo>_<t>` 1 Lascada .. 4 Perfeita, picaretas; receitas station `lapidary`). Engastes:
  `ItemDef.sockets()` (`Balance.SOCKETS_BY_RARITY`), `SimEntity.gems[slot]`, regras em `GemSystem` (stats no `recompute_stats`, save `gems`, `Sim.gem_*`). Lapidário:
  `MapsCatalog.LAPIDARIES` (5 capitais), serviço `lapidary`, janela `LapidaryUi` (modo do `npc_ui`); janela C: aba Gemas + pontinhos nos quadrados (`GemTab`). Veios no jogo:
  `prop_vein_<key>[_rich]`/`prop_vein_empty` no `GatherView`. Bots: `BotBrain._mine`, `GemSystem.bot_socket`, leilão `MiningSystem.band_materials`. `ProfessionSystem` é do
  agente da pesca. Checks `--only=mining,gems,lapidary`.
- **Profissões / Pesca / Cozinha** (2026-12-11, GDD `design/gdd/profissoes.md`): `ProfessionSystem` (core/sim/systems/profession_system.gd; API compartilhada com a Mineração/Lapidação: `IDS`, `level`, `add_xp(sim, e, prof, n, alvo)`, `xp_for`, `info`, `to_save/from_save`; estado `SimEntity.professions`, save opcional `professions` com a comida ativa dentro).
  Pesca: pontos em `MapsCatalog.FISHING[<mapa>]` (`at`, `radius`, `water` lake|river|sea|swamp|acid|lava, `act`; Ato V = 4 pontos no rio de lava das Forjas, só com a vara do topo `Balance.FISH_LAVA_ROD_TIER`), regra em `FishingSystem` (F lança, "Fisgou!" em 4-12 s, F em 0,8 s puxa; `e.fish_state`, fora do save; eventos `Events.fishing_changed`/`profession_changed`); peixes/lixo/varas/pratos em `data/catalog/fishing_catalog.gd` (`fish_<ato>_<c1|c2|u|r|l>`, `food_<ato>_<a|b|c>`, `rod_t1..4` no `MERCHANT_SHOP`); números SÓ no bloco "Pesca/Profissões" do `Balance`.
  Cozinha: estação `cook` (botão "Cozinhar" do Alquimista, `CraftPanel.station_override`), `CookingSystem` (buff id `food` com `keep_death` + flag `food`: uma comida por vez, fora das Poções de Caça; clique na bolsa come, `Sim.eat_food`). Bots: `BotFishing` (pausa de pesca à toa na cidade, excedente em `AuctionSystem.bot_sell`). Tela: `FishingFx` (vara `KitModel.set_gathering("fish")`, linha, boia, "!"), sons `fish_cast/bite/catch`, aba "Profissões" da janela C (`ProfessionsUi`). Checks `--only=fishing,professions`; foto `-- --autostart=<c> --fish_shot=<pasta> [--fish_close]`.
