# Necromante: clipes de foice na Forma de Lich (2026-12-07)

`form_lich.glb` não tinha os clipes de classe do Necromante: o básico caía em `atk_staff` e as skills nos substitutos de
`CLIP_FALLBACK`. Agora o modelo traz `atk_scythe_a`, `atk_scythe_b`, `atk_scythe_reap`, `cast_curse` e `summon_rise` com as
MESMAS chaves do kit (`mob_kit.FORM_CLASS_CLIPS` / `form_class_clips`), então impactos e durações são os do kit; o jogo os
acha sozinho (`has_animation` vem antes do substituto).

- `lich_<clipe>.png`: tiras na forma (`lineup.tscn -- --mob_strip=form_lich --anim=<clipe> --toon`).
- `nec_atk_scythe_a.png`: o mesmo clipe no kit humano, para comparar.

Refazer: `mob_kit.build_all(out, only=["form_lich"])`. Fora do escopo: `form_demon` continua sem esses clipes.
