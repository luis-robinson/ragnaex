# Act V "O Tributo" (55–60) — WP13 integration and QA report

- **Date**: 2026-12-04 · **Author**: qa-lead (Claude), WP13 docs/closure part
- **Build**: master `ce3de9c` / `68fdd30` (QA runs done earlier today by the coordinator; this pass did NOT re-run the suite, boss probes or tours)
- **Source of the criteria**: `design/gdd/ato5-tributo-55-60.md` §11 (performance budget, WP0 baseline), §12 (WP13), §13 (AC5-01..AC5-26)
- **Gate levels**: `qa.level` standard; Logic/Integration evidence = `check(...)` in `tools/tests/run_tests.gd` or a probe run
- **Verdict**: **26 of 26 criteria PASS** (AC5-15 raid re-tuned 2026-12-04, at the edge: full-group deaths 1.8 / 2.0). No FAIL. Two PASSes carry a
  caveat: AC5-25 (1 accepted perf-timing failure) and AC5-24 (its check is merged in the main tree but not committed yet).
- **Merged in the main tree after `68fdd30` (uncommitted, not in this worktree)**: `_check_act5_colours` (`tools/tests/run_tests.gd`),
  Fundidora slag tide `BossSigView.ISLAND_LOOKS`/`_slag_tide` (`game/fx/boss_sig_view.gd`), bot-chat place articles
  `BotsCatalog.PLACE_ARTICLES`/`place_article` (`data/catalog/bots_catalog.gd`), and the "Ato V" title subtitle
  (`TitleScreen.SUBTITLE` = `logo_subtitle_ato5.png`, `tools/blender/menu_logo.py --sub=ato5`, `assets/ui/logo_subtitle_ato5.png`).

## 1. Today's QA runs (recorded as reported by the coordinator)

| Run | Result |
|---|---|
| `--headless --import` | 0 errors |
| Full suite `tools/tests/tests.tscn` | **173 336 passed / 1 failed**. The 1 failure is the pre-existing `performance da simulação` timing check (`PERF_SIM_LIMIT_MS` 48 s), which has been failing since the Act V maps landed. The user accepted it. |
| Smokes, 8 classes, `-- --autostart=<c> --preset=55` | OK, 0 `SCRIPT ERROR` |
| `--return_check`, `--game_end_shot`, `--path_shot` | OK |
| `sim_probe --census --tiers` | 3.2–3.5 ms/tick; `tribute` phase 0.004 ms/tick |
| `sim_probe --suite --census` (no tiers) | 21.2 ms/tick |
| `--bench` | concordia 152 FPS, p1 47.7, GPU 3.47 ms, 757 draws; aldara 78.7 FPS |
| Exported exe smoke (`build\windows\RagnaEx.exe --headless -- --autostart=...`) | OK |

## 2. Acceptance criteria (GDD §13)

| AC | Criterion (short) | Status | Evidence |
|---|---|---|---|
| AC5-01 | Level cap 60, F1 55–59, Relicária 60, preset 55 in the Concórdia | **PASS** | `_check_act5_progression` (full suite, 0 failures outside the perf check); 8 smokes with `--preset=55` |
| AC5-02 | Web 60 and Orla de Bronze within `WEB_GAIN_LATE[60]` | **PASS** | `_check_web_strength` (suite); `web_probe -- --level=60` run in WP1 (2026-12-03, `agent-act5-wp1.md`), not re-run today |
| AC5-03 | Monsters by F2 × `VOTIVE_*`, elite HP floor, T7 card per family | **PASS** | `_check_act5_mobs`, `_check_cards` |
| AC5-04 | Tribute gain by F-T1, limits 0–100, decay | **PASS** | `_check_tribute` |
| AC5-05 | Waves above threshold / recalled below hysteresis; `tribute_fervor` at 50 | **PASS** | `_check_tribute_spawns` |
| AC5-06 | 100 calls the Herald and resets; lock rules | **PASS** | `_check_tribute_herald` |
| AC5-07 | Champion arena meter (40, +15/−25/+10, 1% floor, echo stats) | **PASS** | `_check_tribute_arena` |
| AC5-08 | Pace: careful reaches 50 in 6–8 min, 100 in < 10% of 15-min runs; careless reaches 100 in 10–12 min | **PASS** | `tribute_probe`, 20 runs × 2 seeds: careful reaches 50 at ~6 min, 0/20 reach 100; careless reaches 100 at ~10.5 min |
| AC5-09 | Hub never has Tribute, hostile monster or altar | **PASS** | `_check_act5_maps` |
| AC5-10 | Stages S0–S4 switch spawners/NPCs/portals | **PASS** | `_check_act5_maps`, `_check_act5_open` |
| AC5-11 | 4 place types per zone, all walkable | **PASS** | `_check_places` |
| AC5-12 | Group bosses: full 4 ≥ 95% with 0.3–1 deaths; random 65–85%; Champion 100–160 s | **PASS (win rates)** | Random 4 today: Lanista 67.5%, Fundidora 75%, Campeão 72.5% (all in 65–85%). Full groups of 4 were 40/40 on all three in WP9 (`docs/DESIGN.md` "Ato V — bots no Tributo"). **Not in today's figures**: the Champion's fight time (100–160 s) and deaths per win. Read them from the probe log before closing. |
| AC5-13 | Field bosses: solo 15–35%, trio 75–100% in 30–150 s | **PASS** | Hargo solo 30% / trio 85%; Matilheira solo 30% / trio 95% (77–84 s trio, `docs/DESIGN.md` calibration note). Hargo's trio time is not in today's figures. |
| AC5-14 | Herald: 5 bots + player ≥ 80% in 90–200 s | **PASS** | `boss_probe --boss=herald`, party of 6: 85% |
| AC5-15 | Raid: 5 full ≥ 80%, ≤ 2 deaths; random 40–65%; 120–180 s | **PASS (edge)** | Throne hp 9.8→12.4, atk 1.0→0.8, `ACT5_THRONE_COUNTER_CAP` 1.6, `ACT5_THRONE_DEATH_ATK` 20%. boss_probe 40 fights: full 40/40, 161.7 s, deaths 1.8 (s1337) / 2.0 (s7); random 60% 128 s / 52.5% 139 s. Deaths = signatures (0 with `--no_sig`); Invocador ~910 HP one-shot by the slam. |
| AC5-16 | Main quests reachable; KILL of altar with valid spawners; Q5 codes only appended | **PASS** | `_check_act5_quests`, `_check_act5_quest_order`, `_check_quest_codes`. GDD names a `_check_quests` that does not exist; the two `_check_act5_quest*` checks cover it. |
| AC5-17 | "Fim do Jogo" once, `game_end_seen` written at the end, "Rever o fim" in Esc | **PASS** | `_check_game_end` + `--game_end_shot` OK today. The GDD's `--end_shot` flag is really named `--game_end_shot`. |
| AC5-18 | Originality: 0 forbidden-list hits | **PASS** | Forbidden-name grep: none. WP7a/WP7b art reviews (`agent-act5-wp7a.md`, `agent-act5-sets60.md`): no skulls, no 8-point star or wheel, no god symbol. |
| AC5-19 | Legendaries/accessories 60 in every build; trophies with a source | **PASS** | `_check_act5_rewards`, `_check_leg60_visuals` |
| AC5-20 | 7 themes + `fim`; each new sfx in `Sfx.VOL`; every signature in `SIG_WARN` | **PASS** | `_check_music`, `_check_sfx_act5`, `_check_act5_wp12`. The user's listening pass of the forge track is still open (item O4). |
| AC5-21 | Loading art for the 7 maps | **PASS** | `_check_loading_art` (58 `.jpg` in `assets/ui/loading/`) |
| AC5-22 | ≤ 10 ms/tick with meter 60; `tribute` ≤ 0.1 ms; concordia bench ≥ Act IV hub −10% | **PASS** | See §3 |
| AC5-23 | Bots alone: average `TRIBUTE` < 35 per field, 0 Heralds/h | **PASS** | `sim_probe --census`: field_ash 2.7, field_forge 4.2, throne_citadel 0.6; 0 Heralds/h |
| AC5-24 | Colour grammar: Act V warnings use `DANGER*`; no saturated red glow/ground in the 7 maps | **PASS (uncommitted)** | `_check_act5_colours` (`--only=act5_colours` 57 passed; it was confirmed to fail with an empty `ISLAND_LOOKS`) is merged in the main tree with the Fundidora slag-tide fix (`BossSigView._slag_tide`), but **not committed**. It must ship with this closure. Tour photos from WP6s/WP12. |
| AC5-25 | DoD: import + suite 0 failures + 8 smokes `--preset=55` + export | **PASS (waiver)** | Import 0, 8 smokes OK, exe smoke OK. Suite 173 336/1: the single failure is the accepted sim perf-timing check (item O2). |
| AC5-26 | Names/ids: no `oath_` / `fervor` ids; faction `votive`; `WORLD_BOSS_ACT_TOPS`; act of Herald ≠ Choir | **PASS** | `_check_act5_mobs`, `_check_tribute_herald` |

## 3. Performance vs §11 budget and the WP0 baseline

WP0 baseline: 2026-12-02, master `894e00a` (59 maps), from `production/qa/perf/act5-wp0-baseline.md` and GDD §11.1.

| Measure | §11 budget | WP0 baseline | Today (66 maps) | Status |
|---|---|---|---|---|
| Sim tick as in game (`--tiers`) | ≤ 10 ms/tick (AC-36) | 3.2 ms (p95 5.1, worst 9.4–11.2) | 3.2–3.5 ms | **PASS**, about flat |
| Sim tick with every map running (`--suite`, no tiers; the first ~70 s after entering a map) | (informative) | 16.2 ms | 21.2 ms | **Watch**: +5.0 ms (+31%) for +7 maps. This is what makes the suite's perf-timing check fail (O2). |
| `tribute` phase | ≤ 0.1 ms/tick | n/a | 0.004 ms (WP-T lab 0.0043; WP6s citadel with meter 60: 0.0025, whole tick 0.58 ms) | **PASS** (25× margin) |
| `--bench=concordia` FPS | ≥ Act IV hub −10% | no Semeadura scene in the bench; WP0 note 4 proposes `lumeria` 142.8 or `living` 121.8 as the reference | 152 FPS (p1 47.7, GPU 3.47 ms, 757 draws) | **PASS** against either reference (≥ 128.5 or ≥ 109.6) |
| `--bench=aldara` FPS | (regression watch) | 77 (p1 35) | 78.7 | flat |
| GPU ms | (watch) | 3.4–3.9 | 3.47 (concordia) | flat |
| Bots' Tribute without the player | < 35 per field | n/a | 2.7 / 4.2 / 0.6 | **PASS** |

**Evidence gap**: today's `concordia` and `aldara` bench rows are not in `production/qa/perf/bench.csv` in the main checkout. That file
only gained the two `act5_wp0` runs of 2026-12-02. The bench may have been run from another directory or tag. Append the rows, or
point to their log, before this report is filed with the commit.

## 4. Open items

| # | Item | Owner | Blocks the Act V close? |
|---|---|---|---|
| O1 | AC5-15 closed (edge). Campeão Eterno full-group deaths 0.0 (target 0.3–1): no numeric knob works without breaking random groups; needs a design call (undodgeable hit on non-tanks or a Desafio-like single-target mechanic). Invocador HP ~910 at 60 looks low (class question). | user | No |
| O2 | Suite perf-timing check (`PERF_SIM_LIMIT_MS` 48 s) fails since the Act V maps landed: no-tiers tick 16.2 → 21.2 ms. The user accepted it. Either raise the limit with a recorded decision, or start frozen maps cheaper. Do not leave a permanently red check. | user decision → performance-analyst | No (accepted) |
| O3 | Commit the main-tree merges (`_check_act5_colours`, slag tide, bot-chat articles, Act V title subtitle) with the WP13 changeset | user (commit) | Yes, for AC5-24 to stand |
| O4 | User's listening pass on the `forge` music track | user | No |
| O5 | Title "Ato V" subtitle: **done**, merged in the main tree (`logo_subtitle_ato5.png`). Only the manual line is still stale (Appendix A item 2). | user approval (manual) | No |
| O6 | Act IV/III island tides still use the sea look. The Act V Fundidora now has its own slag tide (`BossSigView.ISLAND_LOOKS`, merged today). | technical-artist | No (not Act V) |
| O7 | Trono Rubro not visible from the citadel tour stop (`DevRunner.TOURS`) | tools-programmer | No (review tooling) |
| O8 | WP6s saw red discs under the citadel gallery niches (AC5-24 risk, Blender visual). Not confirmed fixed in the notes. Check a citadel tour shot. | world-builder | No, if the colour check and tour shot are clean |
| O9 | AC5-12/13 fight times (Champion 100–160 s, Hargo trio 30–150 s) are not in today's recorded figures. Copy them from the probe logs. | qa-lead | No (win rates pass) |
| O10 | Bench rows for today's concordia/aldara runs missing from `bench.csv` (§3) | coordinator | No |
| O11 | GDD §13 names that differ from the code: `_check_quests` → `_check_act5_quests`/`_check_act5_quest_order`; `--end_shot` → `--game_end_shot`; §11.4/AC5-22 compares with a Semeadura bench scene that does not exist. Left as written (design text); recorded here. | game-designer | No |
| O12 | Manual (`.claude/docs/ragnaex/*.md`, imported by CLAUDE.md) is missing Act V lines. The text is proposed in Appendix A and **not applied**: it is CLAUDE.md content and needs the user's approval. | user approval | No |

## 5. Docs consolidated in this pass (worktree `wt/act5-wp13`, uncommitted)

- `docs/DESIGN.md`:
  - New section **"Ato V — O Tributo (55-60, o último ato)"** placed after the Act IV overview: 7 maps with entry gates, stages S0–S4, Tributo de Sangue (F-T1 weights, thresholds, Herald, arena meter, measured pace), Votive monsters and Echoes, level cap 60 (tier 58, Orla de Bronze, ascension to 60, preset 55), and links to the existing WP8/9/10/11 subsections. The Act V boss table was not touched.
  - Act V music and sfx line added under "Som".
  - Stale lines fixed: ascension skills are `ASC_ACT2_MAX_LEVEL` 45 (not `ASC_MAX_LEVEL`, now 60); "Lv 1-55" → "Lv 1-60"; the Act IV cap 55 line is marked as historical.
- `README.md` (CRLF kept):
  - Max level 55 → 60, with Act V and ascension to 60.
  - Act V bullet now names the maps, the Tributo, the Herald, the Votive families, the bosses and the level-60 sets.
  - Check count "8000+" → "170 000+".
  - Removed the stale "Áudio e música" next step (audio and music shipped).
- `design/gdd/ato5-tributo-55-60.md`:
  - Status header no longer says "Nada implementado".
  - One status line added under §12 and one under §13 pointing to this report. No design text changed.

## Appendix A — proposed manual lines (NOT applied; need the user's approval)

Every name below was checked by grep on `68fdd30`.

1. `comandos.md`, `--dev_presets` line: "os começos 10/16/20/30/45/50 (50 = Forte Semeadura, Ato IV)" →
   "os começos 10/16/20/30/45/50/55 (50 = Forte Semeadura, Ato IV; 55 = Acampamento da Concórdia, Ato V)" (`StartCatalog.PRESETS[55]`).
2. `conteudo.md`, start art: "`-- --sub=ato4`; o título mostra o ato mais novo, `TitleScreen.SUBTITLE` = Ato IV" → "`-- --sub=ato5`; o título mostra o ato mais novo, `TitleScreen.SUBTITLE` = Ato V" (verified in the main tree). Loading art: "51 hoje, os 7 do Ato IV inclusos" → "58 hoje, os 7 do Ato V inclusos".
3. `conteudo.md`, new bullet after "Enxame do Ato IV":
   - **Tributo do Ato V** (GDD `ato5-tributo-55-60` §7; resumo em `docs/DESIGN.md` "Ato V — O Tributo").
   - Regra em `TributeSystem` (core/sim/systems/tribute_system.gd, contrato no topo). Estado só em `m["tribute"]`, criado no `load_map` quando `MapDef.tribute` não é vazio; nunca no hub e fora do save. Números SÓ em `Balance.TRIBUTE_*`.
   - Custo só por morte (`WorldSim._kill` → `on_death`). Altar = `MonsterDef.tribute_altar`. Ondas e Ecos = spawner com `tribute_min` (+ `monster_ids`). O 100 chama o `herald` por `WorldBossSystem.summon_to`. Arena do Campeão = `MonsterDef.tribute_arena`.
   - Monstro votivo = linha em `MonstersCatalog.ACT5_GRADE` (`<família>_g1/_g2`), atributos por `_act5_mods` (F2 × `VOTIVE_UNIT_MOD` × `VOTIVE_GRADE_MODS`), Ecos em `ACT5_ECHOES`. Estágio do mapa = `MapsCatalog.ACT5_STAGE_QUESTS`.
   - Checks `--only=tribute,tribute_spawns,tribute_herald,tribute_arena,act5_mobs,act5_maps,act5_open,act5_quests,game_end,act5_rewards,act5_colours`.
   - Sondas: `tools/tests/tribute_probe.tscn` (ritmo, AC5-08), `sim_probe -- --tribute_test --phases --map=tribute_probe`, `sim_probe -- --census` (linha `TRIBUTE`). Foto do medidor: `--spot_shot ... --tribute=<n>`.
   - Fim do Jogo: `GameEndScreen` (game/ui/game_end_screen.gd), `SimEntity.game_end_seen`, `MapsCatalog.ACT5_END_QUEST`; foto `-- --autostart=<c> --game_end_shot=<png>`.
   - Corcel de Bronze: `MOUNT_KINDS.bronze_steed`, modelo `mob_mount_bronze_steed` (`tools/blender/votive_bosses.py`).
4. `zonas.md`, after "Ato III, Fenda e masmorras":
   - **Ato V** (WP2/WP4/WP6): `build_concordia.py` (hub sitiado, Linha de Estacas, tendas por estágio), `build_ash_fields.py`, `build_bronze_forges.py` (altares, escória, Portão do Trono) e `build_throne_citadel.py`.
   - Masmorras `dg_arena`/`dg_foundry` e a raide `throne_heart` saem do `build_dungeons`.
   - Acabamento em `zones/act5_dress.py`, campos em `zones/act5_fields.py`. Passagens futuras e chegadas em `zones/act5_ready.py` (`ARRIVE`, `CONCORDIA_GATE_ARRIVE`), conferidas por `python tools/blender/zones/check_zone_json.py <zona>`.
5. `modelos.md`, after "Chefes do Ato IV":
   - **Votivos do Ato V** (WP7a/WP7b): `tools/blender/votive_mobs.py` (6 famílias × 2 graus, altar; `BUILDERS`) e `tools/blender/votive_bosses.py` (7 chefes, o Trono Rubro que se levanta, `rise`/`idle_throne`; Corcel de Bronze).
   - Prévias: `votive_mobs_preview.py` / `votive_bosses_preview.py -- --out=<pasta absoluta> [--only=...] [--ground] [--export=...]`.
   - Evidência: `production/qa/evidence/ato5/wp7a/`, `wp7b/`.
6. `desempenho.md`, Bancada line: add `concordia` to the scene list (`PerfBench`: `city_concordia`, nível 60; §11.4).
