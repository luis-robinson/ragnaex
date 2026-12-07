# Elementalista: gestos das skills de estágio do elemental (2026-12-07)

Antes as 6 skills de estágio caíam em `cast`/`attack` do modelo. Agora cada uma tem clipe próprio no modelo do elemento
(`mob_kit.elemental_stage_clips`, impactos em `mob_kit.ELEM_STAGE_IMPACT` = `EntityView.IMPACT_FRAME`):

| skill | clipe | modelo | impacto |
|---|---|---|---|
| elem_salamander_spit | elem_spit | mob_elemental_fire | 8 |
| elem_ifrit_pyre | elem_pyre | mob_elemental_fire | 10 |
| elem_golem_stomp | elem_stomp | mob_elemental_frost | 8 |
| elem_undine_tide | elem_tide | mob_elemental_frost | 8 |
| elem_sylph_arc | elem_arc | mob_elemental_storm | 7 |
| elem_tempest_chain | elem_chain | mob_elemental_storm | 8 |

Tiras: `<elemento>_<clipe>.png` (`lineup.tscn -- --mob_strip=mob_elemental_<e> --anim=<clipe> --toon`).
Refazer: `mob_kit.build_all(out, only=["mob_elemental_fire", "mob_elemental_frost", "mob_elemental_storm"])`.

Proposta (não feita): os estágios Maior/Ancestral usam a MESMA malha do elemental base, só maior. Sugestão: variantes de
malha por estágio (`mob_elemental_<e>_s1/_s2`: coroa/chifres, mais cacos/chamas, núcleo aceso) trocadas pelo `EntityView`.
