# Review log — ato5-tributo-55-60.md

## Review — 2026-11-30 — Verdict: NEEDS REVISION (revised the same day, awaiting re-review)
Review mode: lean · Workflow: standard
Scope signal: XL
Specialists: none (lean)
Blocking items: 3 | Recommended: 5
Summary: Complete act GDD (§0–§15, sections mapped in the header). Formulas recomputed from balance.gd at 76c6ea4 and consistent
with Act IV at level 54/55. Three blockers: elite/echo HP below common HP (horde_late ×8.8 on commons), the Lanista's arena meter
had no effect, and the sibling GDDs did not reference Act V. All fixed the same day (user chose "revise now"); a clean-context
re-review decides APPROVED.
Prior verdict resolved: First review
Findings:
- [BLOCKING] §6.2/§3.2: elite and echo HP lower than common HP at the same level -> fixed: `OATH_ELITE_HP_FLOOR` 2.0 (1.5–3.0), AC5-03
- [BLOCKING] §4/§7.1.6: Lanista arena meter undefined -> fixed: at >= 40 the Desafio repeats every 12 s (knobs in §7.7)
- [BLOCKING] §1.1/§7.6: dependencies not bidirectional -> fixed: one line in ato4-enxame-50-55, momentos-do-mundo, ato2-horda, act2-boss-signatures
- [RECOMMENDED] §6.6/§7.1.6/§7.2: stale "proposta" wording -> marked decided
- [RECOMMENDED] §14: F4 safety brake not a knob -> `TRIBUTE_ARENA_F4_DECAY` (off) in §7.7
- [RECOMMENDED] §13 AC5-24 not measurable -> rewritten with `_check_act5_colours`
- [RECOMMENDED] §6.6: T6 card question missing from §15 -> §15 #9
- [RECOMMENDED] §6.3: gear formula (L+4)/28 not found in data/ -> already §15 #4 (WP1 confirms)
- Note: gdd-structure-check.sh reports all 8 English sections ABSENT for the act format (false negative, same as Act IV)
Reviewed-Content-Hash: design/gdd/ato5-tributo-55-60.md 18b7bd1111c72817e7e2a35e30af5eae6ea3f8c0
Reviewed-Content-Hash: .claude/skills/design-review/SKILL.md a63d8fba9b7142eeb43791f061e2e1533c429b43
Reviewed-Content-Hash: design/gdd/ato4-enxame-50-55.md c579ecefcdf7d47da00fae6c2765854c51b9bace
Reviewed-Content-Hash: design/gdd/momentos-do-mundo.md d6cc7b3684d038e84505f8b38941d89c892c8ee4
Reviewed-Content-Hash: design/gdd/ato2-horda.md ae342516971e69a767668318e709e12519d2c53e
Reviewed-Content-Hash: design/gdd/act2-boss-signatures.md b8eac776e3b90a74b4c787c823227528c28b07f8

## Review — 2026-12-02 re-review — Verdict: NEEDS REVISION -> revised the same day (user approved "apply all")
Review mode: full, clean context · Workflow: standard
Report: design/gdd/reviews/ato5-tributo-55-60-review-2026-12-02.md
Specialists: none (game-designer alone; codebase grepped at master b2a10ff + uncommitted Act IV WP10)
Blocking items: 4 | Recommended: 16
Summary: formulas recompute exactly; the 2026-11-30 blockers stay fixed. Four new blockers: two from code that landed after
2026-11-30 (world-boss act tops, id/name collisions) and two number gaps behind AC5-07/AC5-12/AC5-15. All fixed in the GDD the
same day after the user's decisions below.
Prior verdict resolved: yes (2026-11-30 blockers re-verified)
Findings:
- [BLOCKING] B1 §1.1/§6.1/§8.4/§9: `WORLD_BOSS_ACT_TOPS += 60` would put the Act IV and Act V world bosses on one clock (code is
  [30,45,50]) -> [30,45,50,55] (decided by the user 2026-12-02); AC5-26
- [BLOCKING] B2: buff `fervor` (Bishop bis_zealot), "Juramentado"/`oath_*` (Act I monsters, card group `oathsworn`) and the `oath`
  token already exist -> faction "os Votivos" + token `votive` (decided by the user 2026-12-02), `VOTIVE_*`, materials `votive_*`,
  buff `tribute_fervor` ("Fervor Votivo"), card family `votive`; alternatives kept as history in §15 #11; AC5-26
- [BLOCKING] B3 §3.2/§4.1/§7.1.6: Campeão echo adds had no stats and "ward total" overloaded `ward` -> light adds (decided by the user):
  `CHAMPION_ECHO_HP_PCT` 0.03 (0.02–0.05), `CHAMPION_ECHO_ATK_PCT` 0.25 (0.15–0.40), floor renamed `hp_floor`
  (`TRIBUTE_ARENA_HP_FLOOR` 0.01), timeline table: ~133 s good group, ~160 s worst accepted case; AC5-07 rewritten
- [BLOCKING] B4 §4.1: raid berserk "×20 at ~150 s" inside the 120–180 s window -> `berserk_after` 225 s (210–240) with the normal
  1.6 (decided by the user)
- [RECOMMENDED] R1 `summon_to` contract (warn map/at, event_map, no clock re-roll) · R2 `MVP_COINS += 7` (H) · R3 Debulhadora echo
  in (§15 #6 closed) · R4 §15 #8 closed · R5 Guild Hunting Ground dependency: decided by the user (partial: altars, tribute spawns
  and echoes out; Hargo/Matilheira as plain field bosses), `ARENA_BAND_MULT[55]` · R6 one type per quest: main line renumbered
  Q5-01..Q5-17 · R7 Hargo optional: decided by the user (side quest; Q5-06 needs only Q5-03) · R8 Hargo's circle: bronze dashed rim +
  sigil proposed, colour still OPEN (§15 #13) · R9 `tribute_of` returns the live dict, no copy · minor: "2 of 5 altars", line refs,
  §15 #5 narrowed, end screen reuses the act-end path
- Not applied (minor, left to the WP-T probe): R13 rhythm table rounding; R14 solo row note
- Open for the user: §15 #13 (circle colour) and the earlier #1, #2, #3, #4, #5, #7, #9, #10
- Next: a short confirmation pass (no new review needed unless the user wants one); build still waits for Act IV WP13
