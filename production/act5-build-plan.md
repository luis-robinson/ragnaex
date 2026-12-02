# Act V "O Tributo" (55–60) — build plan

Source of truth: `design/gdd/ato5-tributo-55-60.md` (approved 2026-11-30, revised 2026-12-02). §12 = work packages, §13 = acceptance
criteria. Act IV WP13 closed 2026-12-03 (894e00a), so the build may start. This file only adapts §12 to the current way of working.

## Ground rules (from Act IV)
- **3 agents at a time** (user rule 2026-12-02, replaces the GDD's "2"), at most **2 Godot processes per agent**; Fable only for Blender.
- Each long agent works in a **persistent worktree** `.claude/worktrees/act5-<wp>` (branch `wt/act5-<wp>` from master, `.godot` copied),
  spawned without `isolation`, with a notes file `production/session-state/agent-act5-<wp>.md` (agents stop every ~20 turns).
- Merge one worktree at a time, 3-way per file, keep each file's line endings; full suite 0 failed + smoke before asking to commit.
- Evidence in `production/qa/evidence/ato5/<wp>/` (stays local, not committed).
- Approved schema changes only: `MapDef.tribute`, `MonsterDef.tribute_altar`/`tribute_arena`, spawner keys `tribute_min`/`monster_ids`,
  save key `game_end_seen`. Anything else goes back to the user.

## Waves (3 slots; the Blender slot counts as one)

| Wave | Slot A (code) | Slot B (code) | Slot C (Blender, Fable) |
|---|---|---|---|
| 1 | **WP0** perf baseline (performance-analyst, P) → then **WP-T** TributeSystem (gameplay-programmer, G) | **WP1** level cap 60 (class-designer, G) | **WP2** `build_concordia.py` + Semeadura north door (G) |
| 2 | WP-T (cont.) | **WP3** monsters 55–60, stand-ins (world-builder, G; needs WP1 + WP-T) | **WP4** `build_ash_fields.py` + `build_bronze_forges.py` (G) |
| 3 | **WP5** maps in the sim (world-builder, G) | **WP8** bosses on provisional arenas (world-builder + systems-designer, G) | WP4 (cont.) → **WP7** models (G) |
| 4 | **WP6** citadel/dungeons/raid, sim half (world-builder) | **WP9** bot AI (ai-programmer, M) | **WP6** Blender half (G) → WP7 (cont.) |
| 5 | **WP10** quests + "Fim do Jogo" + roteiro (M) | **WP11** rewards (class-designer, M) | WP7 (cont.) / icons |
| 6 | **WP12** music, sfx, life, loading art (M) | **WP13** integration + QA (M) | — |

Critical path: WP2 → WP4 → WP5 → WP6 → WP8 → WP10 → WP13 (~16–20 agent-days). The Blender slot is the bottleneck; stand-ins carry
WP3/WP8/WP9 until WP7 lands.

## Wave 1 briefs (short)
- **WP0** (P): `sim_probe --phases --suite`, `--bench` on today's master; numbers written into GDD §11.1 before any Act V map.
- **WP-T** (after WP0): `TributeSystem` (§7) + `_kill` hook + spawner `tribute_min`/`monster_ids` + `WorldBossSystem.summon_to` +
  `tribute_arena` + `_check_tribute*` + `tribute_probe` + `tribute` phase in `sim_probe` + `KILLS/min` census line (§15 #10);
  test map with 2 altars; minimal HUD meter + `BuffLooks`.
- **WP1**: `MAX_LEVEL` 60, F1/`XP_BANDS`, `LEGENDARY_LEVELS` 60, `LEG_ACC_STEP`, tier 58, Relicária, Orla de Bronze,
  `WEB_GAIN_LATE[60]`, preset 55, `SKILL_RANK_MATS`, `CARD_TIER_LEVELS`; locate `gear_factor` (§15 #4).
- **WP2**: Concórdia hub (sieged camp, Linha de Estacas, tents per stage) via `/layout-zone` loop (score ≥ 8) + north door in
  `build_semeadura` (JSON diff: only the new portal + arrival may change).

## Open questions (GDD §15) — who decides, and when it blocks
| # | Question | Blocks | Default if unanswered |
|---|---|---|---|
| 1 | Ascension up to 60? | WP1 | frozen at 45 (D5 a) |
| 2 | Corcel de Bronze mount for the first raid win? | WP11 | no mount (D13 a) |
| 3 | New meshes for the level-60 legendary sets? | WP7/WP11 | 6th colour on the level-50 mesh |
| 9 | Level-55 trash in `field_ash` gives T6 cards — accept, or start trash at 56? | WP3 | accept |
| 13 | Hargo's Bandeira Faminta circle colour | WP8 | bronze dashed ring + banner symbol (by shape) |
| 4, 5, 10 | gear_factor location, monster riposte, Tribute pace | WP1/WP3/WP-T | agents answer in their WP |
| 7 | Final names/texts with narrative-director | WP10 | placeholders of D1 |

## User decisions 2026-12-03
- Wave 1 starts now (3 agents).
- §15 #1 ascension up to 60: YES -> WP1 drafts the proposal (points 46-60, new ascension-web nodes, quest?) for approval; build after.
- §15 #3 new level-60 set meshes per build: YES (addon kit like Act III; WP7/WP11 grow; Fable).
- §15 #2 Corcel de Bronze mount for the first raid win: YES (model WP7, reward WP11).
- §15 #9 field_ash trash starts at 56 (all Act V cards T7).
- §15 #13 Hargo circle: bronze dashed ring + banner symbol.
