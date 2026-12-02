# Design review — ato5-tributo-55-60.md (Act V "O Tributo", 55–60)

- **Date**: 2026-12-02 · **Reviewer**: game-designer (clean context, independent; prior log read last)
- **Scope**: full GDD (§0–§15) against the current master (Act IV built through WP10, `b2a10ff` + uncommitted WP10 work)
- **Method**: read by section; every engine/data name the GDD depends on was grepped in `core/sim/systems`, `core/systems`,
  `core/sim/world_sim.gd`, `data/catalog`, `data/schemas`, `data/balance.gd`, `game/fx`. Formulas recomputed by hand. Godot not run.

## Verdict: **NEEDS REVISION**

The document is complete, carefully cross-referenced and its formulas recompute exactly (F1, F2, the elite HP floor, F10, F-LA,
F-T1 example). The Tribute rule is a sound positive loop with explicit brakes, and its performance design (cost per death,
1 Hz pass, O(1) per tick) fits the ≤ 10 ms/tick budget. Four blockers remain. Two come from the codebase moving since 2026-11-30
(Act IV landed): a world-boss clock constant the GDD extends the wrong way, and ids/names that already exist in the game. The
other two are gaps in numbers that a central acceptance criterion depends on. All four are small fixes; none changes the act's design.

## Section coverage (8 GDD sections, act format)

| Section | Where | Status |
|---|---|---|
| Overview | header + §1 | OK |
| Player Fantasy | §1 (MDA Challenge/Fellowship, SDT) | OK — one inconsistency (R7: Hargo is "optional" but gates the main line) |
| Detailed Rules | §2–§5, §7, §8 | OK, with blockers B2/B3 |
| Formulas | §6, F-T1..F-T3 | OK; recomputed: F1 table, F2 table (horde_late 8,8 / 3,38 / 1,602 / 1,5 / 2,1 match balance.gd l.469–611), Ungido example 26 712 / 247, floor example 45 385 / 68 078, set bonus i_ef 8,0, F-T1 examples, rhythm table within (H) tolerance. Gap: B3 |
| Edge Cases | §2.4, §7.5, §8.6, §5.4 | OK, thorough |
| Dependencies | §1.1, §7.6 | Mostly OK; back-link in `ato4-enxame-50-55.md` l.91 exists. Missing: Guild Hunting Ground (`ArenaSystem`), see R5 |
| Tuning Knobs | §7.7, §9 | OK (safe ranges + what each affects) |
| Acceptance Criteria | §13 (+ §7.8, §8.7, §11.4) | Testable; AC5-07/AC5-12 underspecified (B3), AC5-15 self-contradictory (B4) |

---

## Blockers

### B1 — §1.1, §6.1, §8.4, §9: `WORLD_BOSS_ACT_TOPS += 60` would merge the Act IV and Act V world-boss clocks
**Problem.** The GDD says the constant is "hoje `[30, 45]`" and adds 60. Current code (`data/balance.gd` l.2928) is
`[30, 45, 50]`, with the comment "decisão do usuário 2026-12-01: com 55 os atos III e IV dividiriam o relógio".
`WorldBossSystem.act_of_top` returns `i + 1` for the first top ≥ the band top, else `size + 1`. With `[30, 45, 50, 60]`,
the Act IV world boss `boss_choir` (band [50, 55]) and the Herald (band [55, 60]) both resolve to **act 4**, and every Act V map
(`level_range.y` 60) also resolves to act 4. That is the exact clock-sharing problem the user already rejected for III/IV: the
Herald's reserve clock would tick in Semeadura, and the Coro Faminto's clock would tick in Ferrúndia.
**Fix options.**
- (a, recommended) `WORLD_BOSS_ACT_TOPS += 55` → `[30, 45, 50, 55]`: Act IV = 51–55, Act V = 56+. Fix the "hoje" value in §6.1 and §8.4, and the §9 row.
- (b) `[30, 45, 50, 55, 60]`: same result now, plus a spare act 6 slot. Costs nothing, adds nothing.

### B2 — §0 D1, §3, §7.1.3, §7.4, §10.5, §6.6: ids and names that already exist in the game
**Problem.** Three collisions, each confirmed in code:
1. **Buff id `fervor`** already exists: the Bishop Inquisidor skill `bis_zealot` "Fervor" (`skills_catalog.gd` l.1215,
   `{"id": "fervor", +25% ATK/MATK}`), with `BuffLooks` entry `"fervor": ["power", "holy"]` (`game/fx/buff_looks.gd` l.40).
   The GDD wants `BuffLooks.LOOKS["fervor"]` to show ember cracks (§7.4, §10.5) and `MOB_AURAS["fervor"]` to grant atk/aspd.
   One `BuffLooks` key cannot have two looks. Also, `put_buff`/`drop_buff` work by id, so the Tribute pass and the Inquisidor
   buff share one namespace.
2. **"Juramentado" is already an Act I monster.** `oath_sworn` "Juramentado" (level 25), `oath_archer` "Besteiro Juramentado",
   `oath_risen` "Juramentado Erguido" (`monsters_catalog.gd` l.1473–1497, Lich Citadel). The card group `"oathsworn": "Juramentados"`
   already exists (`cards_catalog.gd` l.176). The Act V faction name, family name and quest text ("O Deus Ungiu os Seus",
   the Pedra do Juramento Quebrado) would show two unrelated "Juramentados" in one game.
3. **The `oath` token is taken.** The ids `oath_*` exist (above). `tools/icons/card_icons.gd` `FAMILY_WORDS` maps any id that
   contains `"oath"` to the **undead** card art (l.44), and the Paladin's shield resource is `shield_charge == "oath"`
   (Juramento). A new faction `"oath"`, a card family `oath`, and the constants `OATH_*` next to `SHIELD_OATH_MAX` make it easy to
   match the wrong thing in grep-driven checks (for example AC5-18 or `_check_cards`).
**Fix options.**
- Rename the buff to a prefixed id (`tribute_fervor` or `fervor_rubro`); the player-facing name can stay "Fervor" if the user wants.
- Rename the faction/family token to something unused (`sworn5`, `tributo`, `ferrundia`), and the constants to match (`TRIBUTE_UNIT_MOD`, `TRIBUTE_GRADE_MODS`...).
- The display name "Juramentados" belongs to the user (see Decisions U1): (a) a new name (e.g. "os Jurados", "os Votivos", "os Prometidos"),
  (b) keep it and make the link canonical (the Act I oathsworn were the god's first followers), or (c) rename the Act I monsters.

### B3 — §4.1, §7.1.6, AC5-07, AC5-12: the Campeão Eterno's core mechanic has no numbers for its echo adds, and reuses the word `ward`
**Problem.** The Campeão's whole fight (target 100–160 s, AC5-12) depends on how fast the group can kill 2 echo adds per 30 s,
and where. §3.2 defines echo HP only for **threshold echoes**: the elite F2 with `OATH_ELITE_HP_FLOOR`, which is about 50 000 HP
at level 60 (×1,5 for the strong echo). The Campeão's adds are "versão de lacaio 0 XP" with no HP, ATK or role. The code
comment says boss adds have no `stat_role` (`balance.gd` l.586), so nothing defines them. If they inherit the threshold-echo
floor, each 30 s wave adds about 100 000 HP to kill, inside 3 m Braseiros. That probably breaks the 100–160 s window and the
bot party. Separately, §4.1/§7.1.6 call the 1 % HP floor "`ward` total", but `ward` already means "fraction of damage cut while
adds live" (`MonsterDef.phases[].ward`, `SimEntity.ward_base`, `world_sim.gd` l.2106). An implementer reading "ward total"
would set `ward: 1.0` (immunity), which is a different rule.
**Fix options.**
- Add a row to §6.2/§3.2: echo add HP = `CHAMPION_ECHO_HP_PCT` × the Campeão's max HP (Act IV precedent: `ACT4_LOBE_HP_PCT` 0,04,
  `ACT4_PEDESTAL_HP_PCT` 0,035), ATK the same way, with a safe range and a worked example. Add it to §7.7 and AC5-07.
- Rename the floor to `hp_floor` / `hold` (key in `tribute_arena`, e.g. `{"hold": 0.01}`) and state that the existing `ward` is untouched.
- Add one line of timeline math: start 40 → needs 2 Braseiro kills (−50), or 1 Braseiro + 0 feeds... → the earliest the hold can drop is about T(F2) + 30 s. This makes AC5-12's 100–160 s checkable on paper before the probe.

### B4 — §4.1 raid row vs §4.2 / AC5-15: the raid berserk ends the fight inside its own target window
**Problem.** The raid row says "berserk ×20 aos ~150 s", while the target is 120–180 s (AC5-15). `BOSS_BERSERK_MULT` is 1,6
globally (`balance.gd` l.1139). "×20" is either a typo or a new per-boss multiplier that is not in §7.7/§9. Either way, a near-wipe
at 150 s makes the 150–180 s half of the target unreachable. The berserk times of the other bosses (150–240 s, Campeão 210 s) sit
outside their windows.
**Fix options.** (a) `berserk_after` ≈ 210–240 s with the global ×1,6 (recommended, the same as the other bosses); (b) keep a hard
enrage, but say what "×20" is, add it as a knob, and move the AC5-15 window to 110–150 s.

---

## Non-blocking recommendations

| # | Section | Finding | Suggested fix |
|---|---|---|---|
| R1 | §7.1, §7.6 | `WorldBossSystem.summon_to` (already marked **(?)**): `event_map` reads the map of the **warn** from `WORLD_BOSSES[bid].map` (l.93), and `warn()` re-rolls the band clock (l.114). A triggered Herald would make `TierSystem` keep the wrong map alive during the 20 s warn, and would reset the reserve clock. | Spec `summon_to` to store `map`/`at` in `st.warn`, make `event_map` read that first, and say whether a triggered summon re-rolls the band clock. Add it to `_check_tribute_herald`. |
| R2 | §8.4, §9 | `MVP_BAND_STARTS += 55` is right (index 6 = "faixa 6"), but `MVP_COINS` is a parallel list (`[2,3,3,4,5,6]`) and needs a 7th value, as Act IV §9 did ("+ 6 (H)"). | Add `MVP_COINS += 6–7 (H)` to §9. |
| R3 | §3.2, §15 #6 | `assets/models/mob_thresher.glb` exists now (Act IV WP7b). The "until then out of the draw" clause and §15 #6 are stale. | Mark it resolved: the Eco da Debulhadora goes into the draw. |
| R4 | §15 #8 | The back-link is already written (`ato4-enxame-50-55.md` l.91–93). | Close #8. |
| R5 | §1.1, §7.6 | Missing dependency: the Guild Hunting Ground (`ArenaSystem`, `arena-da-guilda.md`) picks field monsters and field bosses by party level (`ARENA_BAND_SPREAD`/`ARENA_BOSS_SPREAD`), and `ARENA_BAND_MULT` stops at 50. At 56+ it will pull Act V monsters, including altars, `tribute_min` spawns and the altar-mothers Hargo/Matilheira, into an instance with no Tribute. | Say which Act V monsters are excluded from the arena pool (altars, threshold echoes; Hargo/Matilheira as plain field bosses?). Add `ARENA_BAND_MULT[55]`. Back-link in `arena-da-guilda.md`. |
| R6 | §5.1 | `QuestDef` has one `type`. "Q5-10 TALK + COLLECT" and "Q5-12 REACH + KILL 3 Altares" are two quests each, so the code table changes (append-only `quest_codes.tscn`). | Split them now (Q5-10a/b or renumber before any code is frozen), and give each its stage gate. |
| R7 | §1 SDT vs §5.1 | §1 says the field bosses are optional, but Q5-06 (Hargo, trio) is the `prereq` of Q5-07, which opens `dg_arena` → S2. So a trio field boss gates the main line. | Either make Q5-06 a side quest (Q5-07 needs only Q5-03), or drop "optional" from §1. This is a user decision (U3). |
| R8 | §4.1, §4.3 | Hargo's "don't kill here" circle is drawn in sand, which the colour grammar reserves for **safe** areas (the Braseiros and anvils use the same family). Players will read it as "kill adds here", the opposite of the verb. | Use a distinct non-damage cue: a neutral bronze rim plus the banner's icon, or the purple control family. This is a user/art-director call (U4). |
| R9 | §7.3, §7.1.4 | `Sim.tribute_of` returns a Dictionary. If it builds a copy, every bot think allocates, against the "0 allocation" rule in §7.1.5. | State that it returns the live `m["tribute"]` (read-only by contract) or a cached snapshot rebuilt in the 1 Hz pass. |
| R10 | §4.1 raid F3 | `CreepSystem.set_region` exists (`creep_system.gd` l.321) but needs a creep grid on the map (`creep_node` radius 0). Creep buffs go to `CREEP_SWARM_FACTION` "swarm", not the Act V faction. | Say that `throne_heart` gets a creep grid, and whether the god or his adds get the creep buff (probably none: the creep only slows/drains players). |
| R11 | §3 / §15 #5 | The `execute` effect already exists on the generic skill path (`world_sim.gd` l.1549, `ShadowSystem.execution_mult`). `riposte` is a player buff (`RiposteSystem`, `RIPOSTE_BUFF`). | Narrow §15 #5: check `execution_mult` with a monster caster; only the monster `riposte` is open. |
| R12 | §2.3 vs §7.2 | "metade dos altares do `field_ash` some" vs "5 → 3" (2 of 5). | Say "2 of the 5". |
| R13 | §7.1.2 | The rhythm table is internally a bit loose: 25 at 3,5 min + 1 min at 7,2/min + echo 4 gives about 36 at 4,5 min, not 33, and 50 lands at about 6,4 min, not 6,9. It is inside the (H) tolerance and AC5-08's 6–8 min. | Recompute or round explicitly. Note that `k_mãe` ×2 is the **default** state (the field boss is alive about 90 % of the time, respawning every 600 s), so killing Hargo is the real lever. State that in §7.1. |
| R14 | §4.2, AC5-13 | The field-boss **solo** target (15–35 %) is a band ceiling (existing `boss_probe --bands` practice). It is fine under the group-first rule as long as it is never used to tune boss numbers. | Add one line: tuning uses trio/party results only; the solo row only checks the "too easy alone" ceiling. |
| R15 | §8.5 | The existing act-end screens fire on the quest turn-in event (`hud.gd` l.1511–1516, `MapsCatalog.ACT*_END_QUEST`). | Say "Fim do Jogo" reuses that path (`ACT5_END_QUEST`, `hud.show_act_end(5)` variant) plus the approved `game_end_seen` for the closed-window case. |
| R16 | §6.6 | `CARD_TIER_LEVELS` is `[10, 20, 30, 37, 49]` today (the line refs are stale). `+= 55` is still correct. | Update the line refs at WP1. Same for other `l.NNN` references to `balance.gd`, which drifted. |

## Checks passed (no action)
- Group-first: every boss target is a party/trio/raid composition with 40 fights × 2 seeds; the Herald is "5 bots + player".
- Performance: the Tribute is O(1) per tick, O(≤ 8) per death, with a 1 Hz pass gated by `band ≥ 2`. The 0,1 ms phase budget and
  the `field_forge` ≤ 10 ms/tick AC are measurable. The ×0,8 spawn multiplier offsets the Act IV ×1,5.
- Colour grammar: D15 palette, "nothing red on the ground", Braseiros cold, Desafio/chains purple, split gold, AC5-24 measurable
  (except R8).
- Act IV hand-offs: preset 55 = tier 54 + legendary 55; F1 at 54 = 102 200 matches Act IV; `hx4_epilogue` exists
  (`quests_catalog.gd` l.1118); `LEGENDARY_LEVELS` (11 entries → index 11 = 12 coins), `COMMON_TIER_LEVELS` (index 8 = 58),
  `LEG_ACC_LEVELS`, `HYBRID_LATE_LEVELS [55]`, `MASTERY_BONUS_LEVELS`, `MAX_LEVEL 55` all match. KILL by `family:<id>` exists
  (`quest_system.gd` l.114/246).
- Existing hooks exist with the cited names: `CreepSystem.on_node_spawn/tick/set_region`, `AuraSystem.on_mob_death/mob_aura`,
  `MobSystem.update_spawners/reset_boss/crowd_of`, `TierSystem.thaw/active_maps`, `WorldBossSystem.warn/spawn/event_map/blocked`,
  `MvpSystem`, `RosterSystem`, `BotLeaderSystem`, `SiegeSystem`, quest type `DEFEND`, `MonsterDef.family/faction/aura/stat_role/unit_mods/kite`.
- Project rules (`conteudo.md`): numbers only in `Balance`, checks named per rule, 4 place types per zone, cards for every XP>0
  monster, `SIG_WARN`/`SIG_EFFECT`, music/loading art mirrors, quest codes append-only.

## Decisions that belong to the user
- **U1 (B2)**: the Act V faction's display name, given that "Juramentado(s)" is an Act I monster and card group. Options: new name /
  keep it and make the Act I link canonical / rename the Act I monsters. (The internal id rename is an implementation detail.)
- **U2 (B1)**: confirm that the Herald gets its own act clock (`WORLD_BOSS_ACT_TOPS` `[30, 45, 50, 55]`), as the user decided for
  III/IV on 2026-12-01.
- **U3 (R7)**: is Hargo (trio field boss) a gate on the main line, or optional as §1 says?
- **U4 (R8)**: the colour/marker of Hargo's "feeding circle" (it is neither damage nor safe ground).
- **U5 (B4)**: the raid's fail state: soft berserk past the window (recommended), or a hard enrage with a shorter window.
- **U6 (B3)**: the order of magnitude of the Campeão's echo adds (light adds that make positioning the test, recommended, vs heavy
  adds that make DPS the test).
- **U7 (R5)**: whether Act V monsters and altar-mothers enter the Guild Hunting Ground pool.
- Still open from §15: #1 ascension to 60, #2 Bronze Steed, #3 new level-60 meshes, #7 final names (narrative-director), #9 T6
  cards at level 55, #10 the measured kill rate.

## Note on the prior review
The 2026-11-30 log's three blockers (elite HP floor, Lanista meter, bidirectional dependencies) are fixed in the document and were
re-verified here. None of the four blockers above was in scope then: B1 and B2 come from code that landed after 2026-11-30
(`WORLD_BOSS_ACT_TOPS` changed on 2026-12-01; the id collisions were never grepped), and B3/B4 are number gaps the lean pass did not
reach.
