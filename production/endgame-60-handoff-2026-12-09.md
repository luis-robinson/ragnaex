# Level-60 endgame: handoff 2026-12-09 → 2026-12-10

The spec is `design/gdd/fim-de-jogo-60-masmorras-raides.md`. The R1 design is in §5.4, with the user's decisions in the "Decisões do usuário (2026-12-09)" block at its end.
The previous handoff is `production/endgame-60-handoff-2026-12-08.md`.

## Done today (pushed)
- `7c0b4df`: M0–M3, the big dungeons, plus DESIGN.md and manual entries.
- `2138bfa`: M4, the 10-man Heroic raids: RaidGroupSystem, RaidLadderSystem, RaidFrames, RaidDoorUi, `/r`.
  - Full suite 197410/0; smoke and exe smoke OK.
  - Desktop `RagnaEx.exe` = the M4 build (08:08).

## M5 (R1 Coração da Fenda in 3 wings): in progress, NOTHING COMMITTED
The user said: "save this and let's wait for tomorrow". Nothing is running now.

**User decisions (2026-12-09):**
- Roster:
  - W1: Conselho dos Anfitriões (3 bosses, shared HP) + Matriarca da Sede.
  - W2: Alfa do Desfile + Noiva dos Espelhos (new model).
  - W3: Vessaline (transition, new risen model) + Eco de Sylvare (new 25% phase, Normal too).
- Wing maps:
  - `rift_heart_w1` and `rift_heart_w2` are new.
  - `rift_heart` = wing 3, with a Vessaline hall added.
  - The Normal-50 (5 players) uses the same 3 wings, and the story quest `hx3_echo` goes through all 3 wings (no shortcut).
- Rules approved: R-N1 CouncilSystem, R-N2 transition phase keys (retreat/hold/shift_to/world_mark), R-N3 Heroic mount + title.
- P1: one wing per instance.
- P3: council AoE counts half on Heroic.
- P4: the Matriarca channels in place.
- P5: Cervo de Vidro Negro = `mirror_stag` recoloured.
- Title: "Quem Fechou o Baile".

**State of each piece:**
1. **Models: DONE.**
   - `tools/blender/lumeria_raid.py` → `mob_mirror_bride.glb` (scale 1.4) and `mob_vessaline_risen.glb` (scale 1.25).
   - Previews in `production/qa/evidence/dg60/m5/models/`; manual line added to `modelos.md`.
   - Open: the Bride reads pale, and the risen form's arms are small.
2. **Maps: FIRST PASS ONLY.**
   - Built by the Fable agent, which stopped on its Fable usage limit (resets Dec 10, 1 pm America/Sao_Paulo). Resume that same agent (SendMessage) once the limit resets; don't start a new one.
   - Files: `tools/blender/zones/build_raid.py` + `raid_r1.py`; edits to `build_dg60.py`, `build_dungeons.py`, `places.py`, `act3_dress.py`; `data/zones/rift_heart_w1/_w2.json` (new); `rift_heart.json` rebuilt; GLBs; shots in `production/qa/evidence/dg60/m5/maps/`.
   - Problems:
     - `check_dg60_json.py` fails on all 3 (KeyError `seal`: the checker expects the 5-boss dungeon layout, so it needs a wing mode).
     - Not reviewed or polished.
     - It REBUILT `rift_heart` into a new 260 m dungeon-style layout. The Eco arena kept its exact points (0, -17.5) and its islands. The user had chosen "rift_heart keeps its look".
   - **OPEN QUESTION FOR THE USER**: keep the new layout, or restore today's look and only attach the Vessaline hall? (Recommended: restore.)
   - Also pass to the map agent: spec §5.4 "Para o construtor de mapas" (line ~456). The lake floor between the Bride's islands is walkable.
3. **Sim: about half done** (gameplay-programmer agent; it hit the 20-turn limit, then stopped for the day).
   - Notes: `production/session-state/m5-sim-notes.md` (plan + checklist).
   - Done:
     - Balance: `R1_*`, crowd rows up to 10, the `black_mirror_stag` mount.
     - MonsterDef `council`/`council_link`, MapDef `boss_points`.
     - MobSystem transition keys; ShiftSystem `apply_to`.
     - CouncilSystem (new, `core/sim/systems/council_system.gd`), with hooks in `_deal_damage`/`_kill`.
     - MonsterBrain `_hold`; events `boss_transition` / `council_changed`.
   - To do:
     - Monster/skill catalog entries for the 6 bosses + adds; loot positions; RAID_LADDER with 3 wings; `rift_boss_mods`.
     - RaidLadder wing advance; map wiring (rift_garden portal → w1, wing portals `wing_rift_heart_<i>`).
     - Mount/title; `BotDungeon.council_hold`.
     - Checks `_check_r1_council/_transition/_wings/_loot`; works-proof probe.
   - The tree is mid-change: run `--import` + `--only` checks before trusting a build. **Do not export** until M5 passes the suite.
4. **Still to do after the sim:**
   - game/ side: `BossSigView.ISLAND_LOOKS` for the Bride; council/transition visuals; boss sounds (`Sfx.MOB_VOICE`/`SIG_WARN`).
   - `loading_art` for w1/w2; DESIGN.md + manual entry; full suite; export.

## Also pushed later on 2026-12-09
- `5b0d973`: Campos Vivos (`field_living`, 50-52) with double the swarm (`Balance.SWARM_MAP_SPAWN_MULT`); 134 -> 245 monsters, tick 3.6 ms.
- `e4bb6fa`: Veredito do Carrasco = ground leap (11 m) + landing hit + 4 follow-up strikes; marks only a bonus. Also applied to the M5 working tree.
  - Open: each follow-up strike draws a ring as big as the landing area (`fx_manager.gd`, an excluded file).
- Desktop exe = the `e4bb6fa` build (09:28).
- Both were tested and exported from a clean worktree, because the main tree is mid-M5. The first-pass wing JSONs have a `"raid"` key that `MapsCatalog.load_zone` reads as the investida, and map loading breaks.
  - Fix in M5: rename the wing block, or make `load_zone` skip it.

## Leave out of every commit
`game/dev/showcase.gd`, `game/entities/entity_view.gd`, `game/fx/fx_manager.gd` (the separate Veredito jump work), plus the unrelated untracked `production/qa/evidence/dash-display|dawn-*` folders.

## First steps tomorrow
1. Ask the open question about the wing-3 look.
2. After 1 pm, resume the Fable map agent with that answer and the checker fix. Meanwhile resume the sim agent (it continues from `m5-sim-notes.md`).
3. Agent notes: the `game-designer` agent type fails here (it auto-loads the balance-check skill, which needs shell approval); use general-purpose for design text. Agents stop every 20 turns: resume them with SendMessage.
