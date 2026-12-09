# Fim de jogo do 60: continuação (handoff 2026-12-08 → 2026-12-09)

This is a working spec for picking up tomorrow. The design source of truth is `design/gdd/fim-de-jogo-60-masmorras-raides.md` (the "spec").
This file records what exists, what is uncommitted, what is still open, and the next package (M4), broken down into tasks.

## 1. State at the end of 2026-12-08

| WP | Status | Notes |
|---|---|---|
| M0 spike | done | 360 m map + BotDungeon + `dungeon_probe`; the size fits (≤ 10 ms/tick) |
| M1 Arena Eterna (`rift_votive`) | done | 5 bosses, Torneio, shortcuts, Normal/Heroica/Mítica, loot, Diário de Encontros (U) |
| M2 | done | `InstanceSystem` (refactor), Mythic affixes (`AffixSystem`), Cofre da Concórdia (`VaultSystem`) |
| M3 the other 4 dungeons | done | Vel'Thar, Kharzun, Lumeria, Colmeia: maps (Fable), 20 boss mechanics, 4 events, loading pictures |
| M4 10-man raid group + saved progress + raid door | **next** | §3 below |
| M5 R1 in 3 wings | pending | |
| M6 R2, R3 | pending | |
| M7 calibration / sound / QA / DESIGN.md | pending | the user balances in the playtest (decision 2026-12-08) |

**Verification:**
- Full suite: 197347 passed, 1 failed. The failure was the `dg60_gate_view` test fixture, fixed and rerun: 15/0.
- `--autostart=berserker` smoke: 0 SCRIPT ERROR.
- Export done; the exported exe smoke passes.
- `C:\Users\luisf\Desktop\RagnaEx.exe` replaced (18:44).

**NOTHING IS COMMITTED.** M0–M3 are all in the working tree on `master`. The last push is `e0eb68d`.

## 2. User decisions (keep)
- D1 a: the Fendas become the big dungeons, with the same ids.
- D2 b: 5 bosses and 22–26 packs.
- D5 a: raids grow into wings.
- D6 b: Heroic is a 10-man group.
- Name: "Arena Eterna" (rift_votive). The other four are "Cripta Profunda de Vel'Thar", "Forja Profunda de Kharzun", "Baile Sem Fim" and "Colmeia Profunda".
- Run length: "×5 HP, 26 packs". The values are `DG60_NORMAL` {pack_hp 15, boss_hp 20, atk 1.25}, and AC2 = 25–35 min.
- `DG60_HEROIC` {hp 1.4, atk 1.0}. At 1.6/1.3 it lost 2/2.
- Big-dungeon Mythic = Heroic × `RIFT_*_GROWTH^L`. The Tributo affix is capped at +50%.
- **"i will balance during the playtest"**: no more run-length or boss-damage calibration probes. Probes only confirm that the run works (bots finish, events reach `done`, no stuck bots).

## 3. Next package: M4 (spec §5.2, §5.3, §11, AC6/AC7)
Goal: the raid plumbing, before any new raid content (M5). There are no new maps here.

### 3.1 10-man raid group (spec §5.3, AC7)
- `RaidGroupSystem` (new, `core/sim/systems/`) or an extension of `PartySystem`. It is a group of 2 parties (5 + 5) that exists **only inside the instance**. On leaving, the two groups of 5 come back.
- The 2nd party is built by the bot leader (`BotLeaderSystem`): 1 tank, 1 healer, 3 DPS. It takes roster/guild members first (`RosterSystem`, `GuildSystem.is_mate`), then bots from the band.
- `BOSS_CROWD_MULT` up to 10 (check that the table goes to 10).
- `kill_sharers`, loot split, threat and heals must see the 10.
- `BotBrain` group AI by role, with 2 tanks (main/off: the tank swap can wait for M5) and 2 healers (split by party).
- HUD: compact frames for the 10; chat `/r`.
- Architecture question for the user: a new system or `PartySystem` with `raid_id`? (Guided mode: it touches the sim/presentation split and new systems.)

### 3.2 Saved progress (spec §5.2 D7 a, AC6)
- Per raid × difficulty: dead bosses stay dead until the final boss is beaten or the player presses "Recomeçar raide" at the door. There is no timer.
- New optional save field (e.g. `raid_lockout`); old saves default to 0 (AC10).
- First win per boss × difficulty: 1 guaranteed piece of the player's build.

### 3.3 Raid door
- Wing doors open when the previous wing's bosses are dead (`PORTAL_GATES.bosses` or instance gates; reuse `InstanceSystem.gate_closed`).
- The door window shows Normal/Heroica, the saved progress and "Recomeçar raide". Heroic unlock order: R1 Heroic after R1 Normal, R2 Heroic after the R1 Heroic final, R3 Heroic after R2.

### 3.4 How to measure it
- `boss_probe --party=10`.
- New check(s) `_check_raid_group`, `_check_raid_lockout`.
- Photos of the 10 frames and the door window.

### 3.5 Suggested agents (as in M2/M3)
- **Sim:** raid group + lockout + door rules (gameplay-programmer).
- **UI:** 10 frames + door window + `/r` (ui-programmer), after the sim contract.
- **Bot AI** for 2 tanks / 2 healers (ai-programmer). Pending only for M5 if the tank swap is needed.

## 4. Open issues (they don't block M4)
1. **Elementalist inside rock** in boss fights (Kharzun, Vel'Thar). The cause is unknown; blink (`ele_blink`) goes through `_move` and collides. The new rule now teleports it to the leader after 10 s without getting closer (`BOT_DG_STUCK_LEAD_MOVE`), so it is mitigated, not fixed.
2. **Kharzun Normal ran out of time** in the bot test. Kragmar took 1351 s and the run never reached Durgash. The crossbow master went from 1900 s to 636 s after the fix (warned volley instead of `mob_bolt_pierce`/`mob_fire_rain`). Balance: for the playtest.
3. **Bot runs 44–54 min** (target 25–35). Bosses hit melee for 100–200% of max HP on Heroic. Balance: for the playtest.
4. **Events may be easy** (bots finish in 18–49 s, 1 fail in 4). Knobs: `DG60_EVENT_*`.
5. The escort does not use `GuardBrain`: the rule moves the NPC itself. This is written in §3.3.
6. Duplicate pickup toast in `RiftSystem.dungeon_drop` / `AncestralSystem.guardian_drop`.
7. Shortcut gates read edge-on from the default camera.
8. Sanguinário pools don't hurt players (the spec doesn't say whether they should).
9. Mythic L10 is not calibrated.
10. `docs/DESIGN.md` and the manual (`.claude/docs/ragnaex/conteudo.md`) have no entries yet for the big dungeons, affixes, Cofre, events and InstanceSystem. Doing this before the commit is recommended.
11. `InstanceSystem.prepare` still calls `RiftSystem.echo_def` / `hp_mult_for` / `atk_mult` (one dependency back). Turn it into a per-instance profile when the raids arrive (M4/M5).

## 5. What a commit of M0–M3 would contain (suggestion; the user decides)
- **Code:**
  - `core/`: new files `bot_dungeon`, `affix_system`, `dungeon_event_system`, `instance_system`, `vault_system`; edited `rift_system`, `world_sim`, `entity`, `bot_brain`, `monster_brain`, `gather_system`, `map_geometry`, `events`, `save_system`.
  - `data/`: `balance`, `maps_catalog`, `monsters_catalog`, `skills_catalog`, `map_def`.
  - `game/`: new `encounter_journal`, `vault_ui`, `rift_gates`, `dungeon_event_view`; edited `rift_ui`, `rift_view`, `hud`, `npc_ui`, `windows`, `ancestral_ui`, `sfx`, `buff_looks`, `key_bindings`, `dev_runner`.
  - Also `project.godot` (U key).
- **Content:** `data/zones/rift_*.json` (5) + `dg60_spike.json`, `assets/models/map_rift_*.glb` (5) + `map_dg60_spike.glb`, `assets/ui/loading/rift_*.jpg` (5).
- **Tools:**
  - `tools/blender/zones/` `build_dg60.py`, `dg60_dress.py`, `dg60_rift_*.py` (4), `check_dg60_json.py`; edited `build_rifts.py`, `check_rift_json.py`, `loading_art.py`.
  - `tools/tests/` `dungeon_probe.*`, `run_tests.gd`.
- **Doc:** `design/gdd/fim-de-jogo-60-masmorras-raides.md`, this file. Evidence in `production/qa/evidence/dg60/` (m1, m2, m3).
- **LEAVE OUT** (someone else's work, uncommitted before this package): `game/dev/showcase.gd`, `game/entities/entity_view.gd`, `game/fx/fx_manager.gd`.
  - Before committing, check that the M0–M3 work didn't touch those three (`git diff` on each): the agents were told not to touch them.
  - Also leave out the old `production/merge-*` and `production/qa/*` folders unrelated to the dg60 work.
- **Suggested message:** `feat(endgame): big level-60 dungeons M0-M3 - five dungeons with difficulties, events, affixes, Cofre, Diário`.

## 6. Commands tomorrow
- **Godot headless:** `C:/Users/luisf/Desktop/Godot_v4.7.2-stable_win64.exe --headless --path . ...` under `timeout`, at most ~6 processes in total, with the full suite run alone (the perf check fails with other Godot processes running).
- **Run probe:**
  `tools/tests/dungeon_probe.tscn -- --dg=<rid> --diff=normal|heroic|mythic [--mythic_level=N] [--trials=N] [--seed=N] [--minutes=N] [--hp_x=pack,boss] [--atk_x=n]`
  It prints the `TRIAL`/`DGPROBE`/`SEGMENTS`/`EVENT`/`MORTE`/`STUCK` lines.
- **Maps:**
  `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/blender/zones/build_dg60.py -- --only=<rid> --export --shots=<abs>`
  then `python tools/blender/zones/check_dg60_json.py <rid>` and `check_rift_json.py <rid>`.
- **Dungeon checks:** `--only=dg60_arena,dg60_boss_mods,dg60_events,dg60_gate_view,bot_dungeon,instance_system,mythic_affixes,vault,rift,rift_missions,rift_points,rift_ui,encounter_journal`.
- **Agent scratch and notes:** `C:\Users\luisf\AppData\Local\Temp\claude\s\671552075595\scratchpad\m3_*_notes.md` (may be cleared by a reboot; what matters is here and in the spec).

## 7. First questions tomorrow
1. Commit M0–M3 now (with DESIGN.md/manual first), or continue with M4 and commit together?
2. M4 architecture: a new `RaidGroupSystem`, or `PartySystem` with `raid_id`?
3. Should the 2nd party of 5 in the Heroic come only from the roster/guild, or also from bots of the band?
