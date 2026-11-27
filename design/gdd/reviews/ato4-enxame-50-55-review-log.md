# Review log — ato4-enxame-50-55.md

## Review — 2026-11-27 — Verdict: NEEDS REVISION
Review mode: lean · Workflow: standard
Scope signal: XL
Specialists: none (lean)
Blocking items: 6 | Recommended: 4
Summary: Solid, buildable act plan; structure follows the project's act-GDD format (§0–§15), which maps onto the 5 standard
sections + Formulas. Two real holes (the `on_creep` hazard flag is used by 3 bosses but never defined; Maré Viva needs an instant
creep toggle that the growth-only CreepSystem cannot do) and four small fixes. None block WP0 (performance), already running.
Prior verdict resolved: First review
Findings:
- [BLOCKING] §7/§4.1: `on_creep` hazard semantics undefined (check time, "whole creep" pulse shape, half-arena shape).
- [BLOCKING] §7.1/§4.1: Maré Viva flips arena halves every 22 s; growth of 2 cells/2 s per node cannot do it — needs an arena override or a hazard model; Mãe-Ninho F3 fill time unstated.
- [BLOCKING] §5 Q4-24: Fumo de Fungo (30 s immune to `devorar`) has no rule in §7.1.3, no constant in §9, no visual in §10.5.
- [BLOCKING] §3/§7.6: Boca-de-Raiz "only spawns on creep" undefined (when checked; what happens when creep recedes under it).
- [BLOCKING] act-wide edge cases missing: stage change with old brood alive, node KILL credit to bots, world boss during S4 recede, quest nodes removed by stage, node respawn time.
- [BLOCKING] stale text vs approved §15: §2.3/§5 RaidSystem vs SIEGE one-segment; §3/§6.6 family "to confirm" vs `family` field; D8 row without the 10% floor.
- [RECOMMENDED] act-wide Dependencies, bidirectional (ato3 south gate/epilogue, ato2-horda F4 feral/retarget, act2-boss-signatures `on_creep`, act2-siege-life one-segment fort).
- [RECOMMENDED] §13 AC4-17: replace the vague probe with a named check (`_check_bot_synapse_focus`, ≥ 90% of 20 trials).
- [RECOMMENDED] §7.2: "pack follows the link" while the synapse kites has no rule.
- [RECOMMENDED] §7.1.3 F-C2: wording of the 10% floor.
Reviewed-Content-Hash: design/gdd/ato4-enxame-50-55.md 4cb482c94a28f8d4152d9683e4e8096fab4b5503
Reviewed-Content-Hash: .claude/skills/design-review/SKILL.md a63d8fba9b7142eeb43791f061e2e1533c429b43
Reviewed-Content-Hash: design/gdd/ato3-excesso-45-50.md 60922992c11d914967955764480588ea890e4d4e

## Revision — 2026-11-27 — Accepted by the user (no re-review)
Review mode: lean · Workflow: standard
Blocking items resolved: 6/6 | Recommended applied: 4/4
Summary: §7.1.6 defines `on_creep` (checked at impact), the `creep_all` shape and the instant arena override (`set_region`);
§7.1.7 the `creep_only` spawner and withering; Fumo de Fungo rule + constant + visual; §2.4 act-wide edge cases; stale text
aligned with the approved §15 (one-segment siege, `MonsterDef.family`, 10% floor); §1.1 act dependencies + back-links in 4 sibling
GDDs; AC4-17 named check. Open: despawn of a live node on stage change (WP5 confirms the hook).
Reviewed-Content-Hash: design/gdd/ato4-enxame-50-55.md 49e5ccc502d1c2c874f6bce86d3e4483ed6cb441
Reviewed-Content-Hash: .claude/skills/design-review/SKILL.md a63d8fba9b7142eeb43791f061e2e1533c429b43
