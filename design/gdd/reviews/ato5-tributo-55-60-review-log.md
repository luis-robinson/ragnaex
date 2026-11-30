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
