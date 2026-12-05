# Animation audit — attacks, skills, impact, hits and death (2026-12-05)

Audit only: no code, data, Blender script or asset was changed. Requested by the user ("we must improve the animation
for the attacks"; all of basic combo, skill clips, impact feel, one class/weapon, taking hits/death). Coordinator
follow-up: the user named the worst three — **Berserker axes**, **Ranger bow**, **two-handed sword (Paladin Cruzado)** —
so they come first and deepest; the rest is shorter.

Evidence: `production/qa/evidence/anim-audit-2026-12-05/`
- `prio/<class>_<build>_<clip>_f<first frame>_{side,front,game}.png` — frame-by-frame strips: 8 copies, one per 24 fps
  frame from `f<N>` (step 1, or step 2 where the file list below says so). `game` = 52° from above, `--yaw=35 --high`.
- `<class>_<build>_<clip>_{side,game}.png` — whole clip in 8 evenly spaced copies (other classes).
- `mob_<model>_<clip>.png`, `druid_form_<form>_<clip>.png` — monsters and druid forms.
- `arcs/<class>_<build>/strip_cam24_<take>.png` (+ `.txt`) — 18 consecutive 60 Hz frames at the real game camera with
  WeaponArcs, hit-stop and numbers; impact cell outlined in yellow. `full_cam24_<take>_imp.png` = whole screen just
  after the damage tick. NOTE: the arc_film default spot has a guard-tower roof in the foreground (pink) covering the
  lower half; the character is still visible. Use `--map/--at` next time.
- `anim_probe.csv` / `.log` (8 class kits, 5 forms, 7 mobs), `combat_probe.log` (`--verbose`, all 24 builds, `flags=0`),
  `clip_routes.csv` / `.log` (`clip_route_probe`: every skill of every build -> clip).

Reproduce: see "How the evidence was made" at the end.

---

## 0. The one thing to understand first: what the game camera actually shows

`full_cam24_*_imp.png` shows the real scale: at the 24 m / 52° camera the character is ~70 px tall and ~60% of that is
the head (or helmet/hat) seen from above. Arms, hands and anything held at chest height are hidden under the head
disc. In every arc strip the body of the Berserker/Paladin does not visibly change for 18 frames; the only things that
read are: (a) the WeaponArcs crescent, (b) the damage number, (c) a weapon that leaves the head silhouette.

So the animation fixes that pay off are the ones that change the **silhouette seen from above**:
1. the weapon must **leave the head disc** (out to the side/front at arm's length, or high above it) on the windup and
   on the impact;
2. **root/hips travel** (a visible lunge/step of 0.15-0.3 m toward the target on impact and a settle back) — that is
   whole-body motion the camera does see;
3. **timing contrast** (hold before, snap through, short settle) — the clip speed math in `EntityView` currently
   flattens this (see §4.1).
Chest-level arm acting (most of the current clips) is invisible in play no matter how well it is keyed.

---

## 1. PRIORITY A — Berserker axes (Carniceiro dual axes, Executor two-handed axe, Punhos)

Clips involved (from `clip_routes.log`): basic of Carniceiro = `atk_dual_a`/`atk_dual_b` alternating; basic of
Executor = `atk_sweep` (every swing, no combo); 13 Berserker skills use `atk_sweep`, 8 use `atk_spin`, 7
`atk_finisher`, 4 `atk_flurry`, 4 `atk_dual_a`, 4 `atk_charge`, 4 `atk_leap`. The axe has **no clip of its own**: the
dual axe borrows the dual-sword cut, the two-handed axe borrows the generic "wide body sweep".

### A1. The axe never chops — the dual clips keep it vertical at the chest (worst) — M, Blender rebuild
- What: `atk_dual_a/b` (`chibi_kit.animate_combat`, lines ~989-1004, keys 3/4/5/7/12) key only upper_arm/forearm;
  `hand.R`/`hand.L` stay at READY, so the axe head points straight up the whole time. The "cut" is the forearm crossing
  the chest by ~0.3 m. Front strip: on the wind (f2-f4) both axes come to the sternum and the off-hand axe disappears
  behind the fists; at impact (f5) the axe lies diagonally across the face; f9-f13 both axes sit upright under the
  chin, unchanged. Side strip: at impact the main axe swings behind the body and vanishes. Game camera: at impact
  (cells 5-8) no axe at all is visible, only shoulder pads.
- Evidence: `prio/berserker_carniceiro_atk_dual_a_f1_{front,side,game}.png`, `..._f6_{front,side,game}.png`,
  `prio/berserker_carniceiro_atk_dual_b_f1_{front,side}.png`, `arcs/berserker_carniceiro/strip_cam24_axeA.png`,
  `full_cam24_axeA_imp.png`.
- Probe: `atk_dual_b` hand.R speed peak at frame 2 (impact 5) — the fastest motion is the wind, not the hit (expected
  for the off-hand clip, but nothing else carries the strike); travel 1088-1150° (the 1H sword clip is 1277°, the
  sweep 2042°); length 0.46 s = 11 frames, 2 frames of anticipation.
- Fix (new `atk_axe_a/b`, or axe keys inside dual when `weapon=axe`): a diagonal **overhead chop**, alternating hands.
  Key draft per clip (24 fps, impact 5 like now so the sim timing and `IMPACT_FRAME` do not change):
  - 1 READY; **3 coil**: striking arm high and back (upper_arm ≈ (-150, ±40, 0), forearm -60, `hand` cocked so the
    head points back/down behind the shoulder — the head must stick out **above and outside** the helmet), spine
    yaw ±30 away, hips drop 0.03, off-hand axe forward-low in guard (out to the side, not under the chin);
  - **4 smear**: arm at 45° in front, axe head leading (one frame);
  - **5 impact**: arm extended down-forward to waist height at arm's length (upper_arm ≈ (-60, ∓20, 0), forearm -10),
    axe head pointing forward-down past the body outline, hips forward 0.12-0.18 m (root lunge), front knee bent;
  - **6-7 follow**: axe continues to the opposite hip, torso keeps rotating 10°, off-hand axe pulls back (counter);
  - **8 settle** halfway back, **11 READY**. Mirror for B. Make the off-hand axe start its coil during the main
    hand's follow (overlap) so A->B chains.
  Also key `hand.*` on every pose (that is the root cause: hand rotation stays at READY).
  Size M (two clips, new `WeaponArcs.CLIP_ARC`/`ARC_ROLES` rows from the swing table), needs a kit rebuild for the
  classes that hold axes (`berserker`; NPC/mob axes use `MOB_ATTACK["axe"]="atk_1h_a"` and are unaffected).

### A2. `atk_sweep` (two-handed axe basic + 13 skills) holds the axe upright and one-handed — M, Blender rebuild
- What: `_family_clips` builds `atk_sweep` from `_arms(ARM_BACK_HIGH_R, ARM_FRONT)` -> `_arms(ARM_FRONT,
  ARM_SIDE_LOW_R)`. Those arm presets were solved for a **sword pointing up** in one hand: at the hit pose `ARM_FRONT`
  has `hand.R (-150, 165, -15)` = weapon vertical, and the left arm goes to `ARM_SIDE_LOW_R` (hanging by the hip), so a
  two-handed great-axe is swung with one hand and points at the sky at the moment of impact. Side strip (8 copies over
  22 frames): copies 4-6 show the great-axe vertical **behind the head**; copy 7 is the first one where the axe is in
  front. Game camera: during the wind and impact the axe head sits **on top of the head disc**; it only appears out
  front in the follow-through (copy 7).
- Evidence: `berserker_executor_atk_sweep_{side,game}.png`, `prio/berserker_executor_atk_sweep_f1_*` (step 2),
  `arcs/berserker_executor/strip_cam24_axe2h.png` (the body does not change in any of the 18 cells; the crescent is
  born at 25% progress and sits frozen for cells 6-11 = 100 ms of 2x2 hit-stop).
- Probe: travel 2042°, hand peak at frame 7 (impact 8, fine), peak 41° (upper_arm.R).
- Fix: a two-handed **horizontal** sweep for `axe2h`/`sword2h`/`mace2h` (new `atk_sweep_2h`, routed in
  `clip_for_skill` when `w in TWO_HANDED_MELEE`): both hands on the haft (left hand below the right on the shaft —
  solve with FK targets like `crusader_chain_solve.py` does), weapon **horizontal** (head out to the side at shoulder
  height on the coil, 0.6-0.8 m from the body so it clears the head disc from above), coil 5 (spine yaw -58 like now),
  smear 7, impact 8 with the head leading in front, follow 12 continuing past the target side, root step 0.12 m.
  Keep the old one-handed `atk_sweep` for 1H weapons. Size M; kit rebuild for berserker, paladin, druid (mace2h).
  Also update `MOB_ATTACK["axe2h"]` / `MOB_RETIME` users (Durgash, Ghar, Orc Warlord) or they keep the old clip — fine
  either way, mobs have their own `_retimed_copy`.

### A3. The Executor has no combo — every basic is the same `atk_sweep` — S, code only
- What: `EntityView.clip_for_skill` returns `atk_sweep` for every `axe2h` basic (line ~2300), no `combo`. The basic
  cooldown is 0.85 s, so the identical 0.88 s clip repeats forever.
- Fix: alternate `atk_sweep` (left->right) with its mirror, or A = sweep, B = overhead (`atk_finisher` is already an
  overhead slam and reads well from above: `arcs/berserker_executor/strip_cam24_overhead.png`, the axe leaves the head
  disc in cells 9-11). A 2-step combo for 2H axes costs one mirrored clip in Blender or zero clips if the overhead is
  used. `WeaponArcs.sweep_of` already alternates sides by combo.

### A4. Basic axe timing is the same as a dagger's — S, data (Balance) + EntityView
- What: every melee basic has `startup 0.12` (`GameData.basic_skill_for_class`), so the 2H axe's 0.375 s windup
  (`atk_sweep` impact frame 8) is skipped/compressed to 0.12 s at `WINDUP_MAX_SPEED` 2.2x (combat_probe:
  `basico atk_sweep: ... startup 0.12 cd 0.74 s1 2.20 s2 0.43`), then the follow-through crawls at 0.43x0.88 ≈ 0.95x
  for the rest of the 0.74 s. Executor and Carniceiro both measure `basico=1.50 golpes/s` — the heavy axe hits exactly
  as often as the dual axes' alternating pair. Weight cannot come from a clip that is played in 0.12 s.
- Fix: per-family basic startup in `Balance` (e.g. `BASIC_STARTUP_BY_WEAPON = {"axe2h": 0.2, "sword2h": 0.2,
  "mace2h": 0.2, "dagger": 0.1}`), read in `basic_skill_for_class`; keep the cooldown, so DPS is unchanged and only the
  wind/follow split moves. 0.2 s stays inside the ≤ 0.3 s responsiveness rule; `cancel_after`/buffer unchanged.
  Re-run `combat_probe` (must stay at 0 FLAG) and the DPS checks.

### A5. Axe skills are generic: `atk_spin` barely moves, flurry/claw are not axe gestures — M
- `atk_spin` (8 Berserker skills incl. Whirlwind, Bladestorm, Steel Whirl, Axe Storm): travel **774°** — the lowest of
  all attack clips (1H basic 1277°, sweep 2042°); it is a rigid root rotation with the arms in one fixed pose
  (`spin_arms`), hand peak at frame 10 vs impact 8. From above it is a turning hat. Fix: add a coil (one-quarter turn
  back, 3 frames), arms extended so both axes stick out past the head disc during the turn (upper_arm ≈ -90 with the
  axe heads horizontal), a slight lean into the spin, and a settle with the axes trailing (overlap). `ACTIVE_LOOP`
  replays it, so the loop seam must be clean. Evidence: `prio/berserker_executor_atk_spin_f1_*`.
- `atk_flurry` (Hack, Crimson Flurry, Twin Fang, Fist Flurry) and `atk_claw` (Rend) are thrust/claw-rake poses built
  from `ARM_FRONT`/`ARM_SIDE_LOW_R` (weapon vertical, same root cause as A2). With axes they read as punches. Fix: when
  `w=axe`, route flurry to an alternating A1-chop loop (two A1 clips back to back at 1.5x), and claw to a crossed
  double chop. Evidence: `prio/berserker_carniceiro_atk_{flurry,claw}_f1_*` (step 2).

### A6. Punhos (claws) — S/M
- Basic `atk_dual_a/b` with claws: from the game camera the claws are invisible behind the helmet brim in 6 of 8 copies
  (`berserker_punhos_atk_dual_a_game.png`). The fix for A1 (hands out to arm's length on impact, root lunge) helps;
  claws also need the hand keyed so the blades point forward (jab), not up.

---

## 2. PRIORITY B — Ranger bow (Caçador)

Clips: basic = `atk_bow` (every shot, no combo), skills `atk_bow` ×6 (Power Shot, Piercing, Frost, Explosive, Anchor,
Sic), `atk_shoot_multi` ×4 (Multishot, Volley, Rain, Barrage). `atk_bow_charge` (C2, 0.96 s, held draw) exists in the
Ranger kit but **no bow skill reaches it**: the route needs `startup >= BOW_CHARGE_STARTUP` (0.2 s) and every bow skill
has the default startup, so it is dead content.

### B1. The bow is hugged against the chest; there is no visible draw or release (worst of the three) — M, Blender rebuild
- What: in `_ranged_and_magic` (chibi_kit ~1352-1362) the stance is `side = spine yaw 48 + chest 8 = 56°`, but
  `atk_bow` is in `TAMED_CLIPS` and `_tame` clamps the body yaw to `BODY_YAW` 40° and turns the head back. The bow arm
  (`upper_arm.L (-88, 28, 30)`, "resolved numerically" before `_tame` existed) is no longer pointing at the target after
  the clamp. Result in the strips: from f3 the bow stands **vertical, flush against the front of the torso**; the
  drawing hand stays at the sternum; draw (f7) and release (f8) differ by a few degrees; there is **no arrow** in the
  hand or on the string; f8-f11 the lower limb of the bow nearly touches the ground next to the feet. Side view: the
  character turns its back to the camera and the bow is a vertical line at the shoulder. Game camera: a hat with a
  thin vertical stick beside it in every frame; nothing changes between aim, draw and release. In the real game
  camera (`arcs/ranger_cacador/strip_cam24_bow.png`, 18 frames around the shot) the bow is **not visible in any
  frame** and the Ranger's silhouette does not change at all; the shot is read only from the arrow leaving the head.
- Evidence: `prio/ranger_cacador_atk_bow_f1_{front,side,game}.png`, `..._f8_{front,side,game}.png`,
  `arcs/ranger_cacador/strip_cam24_bow.png`, `strip_cam24_power.png`, `strip_cam24_multi.png`.
- Probe: hand.R speed peak **5.7 m/s** (sword basics 10-18 m/s) at frame 5, i.e. on the raise, not the release (8);
  travel 1315°; peak 37° forearm.R (the release snap is the only fast bone, and it happens next to the face where the
  head covers it).
- Fix (re-solve the clip with FK targets after `_tame`, the way `archetype_clips_solve.py` does with `ck._tame`):
  - bow arm **fully extended toward the aim** at shoulder height (hand.L ≈ 0.45 m in front of the chest), bow **canted
    ~30-40°** off vertical (a canted bow reads as a curve from above, a vertical one is a line);
  - 1 READY; **3 nock**: drawing hand goes to the quiver/hip and back to the string (one big readable arm swing out
    of the head disc); **5 aim**; **7 full draw**: draw elbow pulled **back and out to the side**, level with the
    shoulder (elbow ~0.35 m behind the shoulder — visible from above as a spike sticking out of the silhouette), spine
    yaw 40, hips settle 0.03;
  - **8 release**: draw hand flies back past the ear and opens (2 frames, the fastest motion of the clip), bow arm
    kicks forward/down 10°, head/torso jolt back 4-6° (recoil);
  - **10-13 follow-through hold**: both arms stay extended 3-4 frames (archer's follow-through — this is the "pose"
    the player should see), then settle; **16 READY**.
  - Kit: add an arrow mesh on the right hand (`wpn_arrow`, visible from nock to release, hidden on release frame by
    the `KitModel` like `set_offhand_thrown`) — without it the draw has no subject.
  Size M (one clip + arrow piece + show/hide hook), kit rebuild for ranger (and any kit that `MOB_ATTACK["bow"]`
  uses: elf bowmen get the fix too through `mob_clips`).

### B2. The arrow carries the whole shot, and the plain one is tiny — S, code only
- What: `FxManager._on_projectile` draws a physical arrow as a 6×6 cm brown box shaft + 14 cm grey prism, **no
  fletching**, at 22 m/s; a plain physical arrow (no build `look`) gets **no trail** ("sem rastro brilhante", V5). The
  Caçador basic has the `ice` signature look and gets a dotted white trail, which is what makes
  `arcs/ranger_cacador/strip_cam24_bow.png` readable at all — without the look the shot is 1-3 px of brown over
  brown/green ground. No string flash at the release; the arrow appears ~0.6 m in front of the head, not from the bow.
- Fix: arrow 1.5-2x thicker with light fletching (pale cream feathers, the head silver), a short thin **white streak
  trail** (2-3 segments, alpha ≤ 0.35, not glowing, so it does not read as magic), and a one-frame string-snap spark
  at the bow on the release tick (tiny white `SkillFx.flash`, scale ≤ basic tier). Hit: a small wood-splinter burst +
  the arrow sticking in the target for 0.3 s. Size S (FxManager/SkillFx).

### B3. The archer freezes when the arrow lands (hit-stop on the shooter) — S, code
- What: projectile hits post `hit_stop` with the **owner** in the list (`world_sim.gd` 2026-2027 and 1930-1931); for
  non-arc hits `FxManager._on_hit_stop_event` calls `_local_stop(frames, [attacker_id] + target_ids)`. The arrow
  lands 0.2-0.6 s after the release, i.e. during the follow-through or the **next draw** (Caçador fires 2.25 shots/s,
  `combat_probe`), so the archer hitches 2+ frames at a random point of the clip, every shot. Same for the rifle
  (Atirador) and every magic bolt (Elementalist, Necromancer, Bishop staff basics).
- Fix: for projectile hits, stop only the target (and keep the small camera shake). Either drop `owner.id` at the two
  sim posts (core, one-line each) or pass a `ranged` flag and filter in `_on_hit_stop_event`. Size S. Add a check
  (`_check_hit_feedback`: a projectile hit does not freeze the owner).

### B4. `atk_shoot_multi` and `atk_bow_charge` — S/M
- `atk_shoot_multi` (4 skills) shares B1's stance (same `side`/`aim`/`draw`), so it has the same hugged bow; the
  "sweep while releasing" (`rel_b`, spine 62 -> 30) is clamped by `_tame` to 40 -> 30, a 10° sweep. Fix with B1 (it
  reuses the same poses) and make the fan sweep a root/hips yaw so the tame clamp does not eat it.
  Evidence: `prio/ranger_cacador_atk_shoot_multi_f3_*`.
- `atk_bow_charge`: give Power Shot / Piercing Arrow a startup ≥ 0.2 s (data, `skills_catalog`) so the held-draw clip
  is actually used, or lower `BOW_CHARGE_STARTUP` to the default. Evidence of the clip itself:
  `prio/ranger_cacador_atk_bow_charge_f1_*` (step 2). Size S (data), mind `combat_probe` (preparo) and DPS.

### B5. Basic bow has no rhythm variety — S
- Every shot is the identical clip; `combo` is not used for bows. A second variant (draw from the back quiver vs the
  hip) or a slight alternating stance shift would break the metronome. Lower priority than B1-B3.

---

## 3. PRIORITY C — Two-handed sword (Paladin Cruzado basic + Golpe do Cruzado chain)

Clips: basic = `atk_2h` (every swing, no combo); skills: Golpe do Cruzado = `atk_2h_chain_a/b/c` (`strikes`), Holy
Strike/Twin Slash = `atk_sweep`, Blade Dance = `atk_spin`, Judgement Blade = `atk_leap`, Lunge = `atk_charge`, Flurry =
`atk_flurry`, Justice Hammer = `atk_throw`, Trample = `atk_finisher`.

### C1. The 2H basic shows its windup hidden behind the head and the hit as a low poke — M, Blender rebuild
- What: `atk_2h` (`animate_combat` 980-987) = READY (1) -> `over_wind` (7) -> `over_hit` (10) -> hold `over_hit` (14) ->
  READY (20). Frames 1-6 are a slow drift into the wind (COIL_FRAME 7). Frame-by-frame
  (`prio/paladin_cruzado_atk_2h_f3_side.png`): f4-f7 the blade sits behind the head almost still, f8 it pops to
  vertical in front of the face, f9-f10 it is already horizontal at chest height — the whole downswing is ~1.5 frames
  with no smear pose. The hit pose then holds (10-14) with the blade pointing **forward / forward-down** (it reads as a
  stab, not a cleave), and from 14 the blade **rises again** to the guard (no follow-through below the target). Game camera: on the wind the sword is completely under the head disc (only the
  tip pokes out); it appears only at impact.
- Evidence: `paladin_cruzado_atk_2h_{side,game}.png`, `prio/paladin_cruzado_atk_2h_f3_{side,front,game}.png`,
  `arcs/paladin_cruzado/strip_cam24_sword2h.png` (standing S arc, pillar of gold; the body never changes).
- Probe: `hold 0.08 s` (the 10-14 hold, the only clip besides `atk_staff` with a dead hold), peak 18° (upper_arm.L) —
  the softest attack clip in the kit; hand speed 10.7 m/s at frame 9.
- In game (combat_probe `basico atk_2h: clipe 0.79s startup 0.12 cd 0.70 s1 2.20 s2 0.33`): the clip starts at
  0.111 s (frame 3.7) and runs the wind at 2.2x — the player sees 0.12 s of wind — then plays the remaining 0.42 s of
  clip over 0.58 s (0.33 × 2.2 = 0.73x), most of it the 10-14 hold and the slow rise back.
- Fix (keys, 24 fps, keep impact 10): 1 READY; **4 coil** (blade over the right shoulder, pointing back and **out to
  the side** so it clears the head disc, spine yaw -25 / pitch -18, weight on the back foot); **7 top** (blade
  vertical above the head, arms high, rise on toes, hips +0.04); **9 smear**; **10 impact** blade horizontal at waist
  height in front, arms extended, root forward 0.15 m, front knee deep; **12 follow-through** blade continues down to
  the left hip (tip near the ground, the "weight" frame); **15 recover** halfway; **20 READY**. Remove the 10-14 hold
  (or reduce it to 1 frame of impact hold, the hit-stop already gives the pause).

### C2. The 2H basic has no combo, although a 3-hit 2H chain already exists — S, code only
- What: `clip_for_skill` returns `atk_2h` for every basic with `TWO_HANDED_MELEE`. The Paladin kit already has
  `atk_2h_chain_a/b/c` (FK-solved, two hands on the hilt, feet planted, impacts 5/6/7) and they read **better** from
  the game camera than `atk_2h`: in `prio/paladin_cruzado_atk_2h_chain_a_f1_game.png` the blade is out in front of the
  helmet in 6 of 8 frames.
- Fix: for `sword2h`/`mace2h` basics on kits that have them (`CLASS_ONLY_CLIPS`), cycle `combo % 3` -> chain a, b, c
  (impact frames 5/6/7 with startup 0.12-0.2 = speed 1.4-2.0x, no new clip). Keep `atk_2h` for kits without the chain
  (bishop/druid mace2h, mobs). `WeaponArcs.CLIP_ARC` already has rows for the chain clips. Size S; check in
  `_check_clip_routing` + `combat_probe` (combo must reset after `basic_cd × 2` idle so the first swing is always a).

### C3. The Cruzado chain: windup frames are still, swings happen in 2 frames, b reads as a thrust — M, re-solve (no new clip)
- What (`crusader_chain_solve.py` CLIPS): chain_a has 2 frames of anticipation (1 -> 3 -> impact 5); chain_b starts from
  `A_FOLLOW` and its frames 1-4 are almost identical (side strip: four still copies with the sword hidden on the far
  side, back to the camera), then the whole backhand happens between 5 and 7; at impact (6) the blade points straight
  forward — from the side it is a thrust. The hand stays at chest height in a ~0.25 m box for a and b (`hand` z 0.70-0.77
  in chest space), so the blade pivots around the wrists like a windscreen wiper; all of the "swing" is blade
  rotation, not arm travel. Feet are planted (`FEET`) in a and b: no weight shift until c.
- Evidence: `prio/paladin_cruzado_atk_2h_chain_{a,b}_f1_{side,front,game}.png`, `..._chain_c_f1_*` (step 2),
  `arcs/paladin_cruzado/strip_cam24_crusader.png`.
- Fix (only the solver tables + `--write` + kit rebuild; impacts/`at` unchanged): (a) give chain_a a real coil at 3
  (hands to the right shoulder, hand z 0.85-0.9, blade pointing back — the B_FOLLOW-like high start) so the cut travels
  high-right -> low-left; (b) make chain_b's frames 2-4 a **re-chamber** (hands lift over the left shoulder while the
  hips counter-rotate), so the backhand is low-left -> high-right, not a forward pose; (c) add a hips/root shift
  toward the strike side on each impact (`hips` x ±0.04, forward 0.06-0.1) and let the trailing foot slide/pivot
  (heel lift) instead of `FEET` everywhere. The chain is the best 2H material in the game — it needs bigger arcs, not
  a rewrite.

### C4. `atk_sweep` with a two-handed sword (Holy Strike, Twin Slash) — see A2
- Same one-handed vertical-weapon problem as A2 (`prio/paladin_cruzado_atk_sweep_f1_*`). The A2 fix (`atk_sweep_2h`)
  covers the Paladin too.

---

## 4. Systemic findings (all classes)

### 4.1 Basic timing: 2x windup, then slow-motion follow-through (every melee build) — S, EntityView/Balance
- `windup_timing` squeezes the whole windup into the 0.12 s basic startup (up to 2.2x, and it skips the start of the clip
  when that is not enough), then `_animate_glb` stretches the rest of the clip over the remaining cooldown, down to
  `HELD_BASIC_MIN_SPEED` 0.28 (combat_probe, held basic): 1H `s1 2.08 s2 0.29-0.31` (follow-through at ~0.6x), 2H
  `2.20 / 0.33`, sweep `2.20 / 0.43`, dual `1.39 / 0.32-0.34`, staff `1.39 / 0.47-0.57`, rifle `0.95 / 0.50`.
  So ~80% of every held-basic cycle is the follow-through/return at 0.5-0.7x. That is the "floaty / mushy" feel: the
  contrast is backwards (animation principle: slow-in to the coil, snap through the hit, quick settle, **then** idle
  in guard).
- Fix: instead of stretching the whole remainder, play the follow-through at ≥1x and **hold the guard/ready pose** for
  the rest of the cooldown (or blend into a short "ready" idle). Concretely in `_animate_glb` on `_retimed`: clamp the
  post-impact speed to ≥ 0.9 and let the clip end early (state holds the last frame = READY, which every attack clip
  ends on). Together with 4.2 (per-weapon startup) this gives heavy weapons a visible windup and light weapons a crisp
  rhythm. Measure with `combat_probe` (`parado_na_tela` must stay 0.00 — the end pose is READY, not idle, so it is
  not counted as standing still; verify).

### 4.2 Same basic startup for all melee weapons — S, Balance (see A4)
`startup 0.12` for dagger, sword, 2H sword, 2H axe and mace; `basico` cadence 1.50/s for 1H and 2H Paladin builds.

### 4.3 No combo variety except 1H (a/b) and dual (a/b) — S/M
Single-clip basics: `atk_2h` (Cruzado, Druid Urso with mace2h), `atk_sweep` (Executor), `atk_bow`, `atk_rifle`,
`atk_thrust` (Lanceiro), `atk_staff` (all casters, scythe, scepter), `atk_dagger` (single dagger). Cheapest wins:
2H -> chain a/b/c (C2, free); axe2h -> sweep / overhead (A3); spear -> thrust / `atk_sweep`-like haft swing; staff ->
`atk_staff` / mirrored. Each new variant = one mirrored clip.

### 4.4 Every kit plays byte-identical clips — no class/sex personality — L
`anim_probe.csv`: every attack, hit and die clip has the same length, peak, travel and hand speed in all 8 class kits
and both sexes (e.g. `hit` = 0.42 s / 543° / 4.66 m/s everywhere; `die` = 1.21 s / 1498° everywhere). A Berserker
swings a 1H sword exactly like a Bishop. Not urgent, but worth a "class stance" layer later (e.g. Berserker wider
base + lower hips on every attack via a hips offset per class in `chibi_kit`, Assassin lighter/forward).

### 4.5 Arm/weapon acting lives under the head disc — design rule for every fix
All fixes above should be reviewed at `--yaw=35 --high` first: the weapon must clear the head disc on the coil and
on the impact. Suggest adding this as a rule in `docs/animations_review.md` ("S" score = measured at the game camera).

---

## 5. Skill clips (all classes)

From `clip_routes.log` (unique skill × build, after `refine_clip`):

| class | most used clips |
|---|---|
| bishop | `cast_holy` **35**, `buff_guard` 7, `cast_channel` 3, `summon` 3 |
| paladin | `cast_holy` **15**, `atk_sweep` 6, `buff_guard` 5, `atk_finisher` 4, `buff_power` 4 |
| necromancer | `cast_shadow` **24**, `summon` 9, `cast_ground` 6 |
| elementalist | `cast_bolt` 14, `cast_fire` 13, `cast_ice` 12, `summon` 6 |
| druid | `cast_nature` **19**; in forms every attack -> `maul`, every spell/buff -> `roar` |
| berserker | `atk_sweep` **13**, `buff_power` 10, `atk_spin` 8, `atk_finisher` 7, `shout` 7 |
| assassin | `atk_throw` 10, `atk_flurry` 7, `atk_finisher` 6, `atk_dual_a` 5, `atk_pistol` 5 |
| ranger | `atk_throw` 8, `atk_bow` 6, `atk_rifle` 5, `atk_shoot_multi` 4, `shout` 4 |

Weakest families (ranked):
1. **Druid forms** — bear Maul, Claw, Savage, Lacerate, Maim all play `maul`; Thorns, Entangle, Regrowth, Prowl,
   Frenzy, Bellow all play `roar` (`combat_probe.log` "clipe X -> roar"). The form basic plays `attack` (travel 769°,
   weaker than `maul` 1002-1208°; bear `attack` has 0.17 s dead hold). Fix: form basic = `maul` alternating with a
   mirrored maul; one `bite`/`swipe` clip per form for the heavy hits (M, `druid_sets.form_clips` rebuild).
   Evidence: `druid_form_{wolf,bear}_{attack,maul,hit}.png`.
2. **`cast_holy` ×50 (Bishop + Paladin)** — the same pray-then-glory clip for heals, buffs, damage, auras and the
   Paladin's ground hammers (`pal_wrath_hammer`, `pal_hallowed_ground`, `pal_dawn_pillar` have `clip: cast_holy`
   written although they are physical ground slams for a mace user). Fix: Templário ground hammers -> `atk_finisher` or
   a hammer-slam; split `cast_holy` into a heal (`cast_target`-like, palm toward the ally) and a smite (thrust).
3. **`cast_shadow` ×24 (Necromancer)** — reworked in C9 and reads; the issue is repetition, not quality.
4. **`atk_spin` ×14** — lowest travel of any attack clip (A5).
5. **`atk_sweep` ×23** — weapon vertical/one-handed (A2).
Ultimates of type SELF reuse `buff_power`/`shout` (known, `docs/skills_review.md`).

---

## 6. Impact feel

Ranked:
1. **Archer/caster self-freeze on projectile hits** (B3). S.
2. **Basic timing contrast** (4.1). S.
3. **Body does not sell the hit**: on the attacker side there is no root lunge on impact in most clips (hips forward
   ≤ 0.1 m), and from the game camera the attacker's body is static for the whole arc strip (all `arcs/*` strips).
   The WeaponArcs crescent carries 100% of the impact read. Fix in clips (root forward 0.12-0.2 m on impact frames,
   settle back in follow-through) — part of A1/A2/C1 — or a code "lunge" in `EntityView` (like the `_push` already
   applied to targets) as a cheap global layer: on the impact tick translate `model_root` 0.12 m along facing and
   ease back in 0.15 s. S, code.
4. **Arc lags the damage tick on finishers**: `arcs/berserker_carniceiro/strip_cam24_butcher.png` and
   `berserker_executor/strip_cam24_overhead.png` — impact cell 9 (yellow) but the crescent appears at cell 11-12 (33-50
   ms late); basics are 1 cell late (cell 6 vs 5). Check `WeaponArcs` spawn path for `atk_finisher` (the `S` arc of the
   main hand vs the `F` arc of the off hand in `ARC_ROLES`). S.
5. **Damage numbers sit on the impact point** and cover the crescent/target in every arc strip (already noted in
   `docs/skills_review.md`). Offset them up/aside for the first 0.1 s. S.
6. Hit-stop numbers are sane (basic 2 frames × family `stop_mult` 1.5-2 for axes/2H, cap 12) and local; no change.

---

## 7. Taking hits and death

### 7.1 Player characters almost never react to normal hits — S, HitReact constants
- `HitReact.HEAVY_PCT` = 0.08: only hits ≥ 8% of max HP trigger `HitFlinch`; below that the only feedback is the
  flash. Normal trash-mob hits on a geared character are below that, so in regular play the character takes hits
  like a statue. The kit's `hit` clip (0.42 s) is played only while STUNNED.
- Fix: two tiers — light (≥ 2-3%): `HitFlinch` at 8-12° (MAX_DEG × 0.3) with IN 0.04 / OUT 0.18 and a 0.05 m model
  push away from the attacker; heavy (≥ 8%): current 34° + the `hit` clip layered only when IDLE. Rate-limit (one
  reaction per 0.25 s). Measure real hit % with `boss_probe --why` / a band_probe hunt before choosing the threshold.
- `HitFlinch` bends spine/chest/neck around the bone's local axis; from above a 34° lean moves the head ~0.18 m —
  visible. Add a tiny squash (scale y 0.94 for 2 frames) for the light tier: the head disc is what the camera sees.

### 7.2 Druid forms (and demon/lich forms) never flinch — S
`EntityView.react_hit` returns for `form_view != null` (and has a duplicated `return` on line ~2397-2398). The form
`hit` clip exists (0.38 s, 256° travel). Fix: play `hit` additively for forms (or a model_root push + squash). Note
the form `hit` is weak itself (256° travel, 12° peak).

### 7.3 Monster hit reaction is cut short and slides — S
- Monsters play `hit` for `_flinch` = 0.22 s and then fade back to idle/run with 0.12 s, so the 0.38-0.42 s `hit` clip
  never shows its recovery (cut at ~55%). While MOVING the `hit` clip plays at 1x while the body keeps sliding at run
  speed (feet frozen, body gliding).
- Fix: hold the flinch for the clip length × 0.7 (≈ 0.28 s) and only when not moving, or when moving use an additive
  flinch (`HitFlinch` works on any `Skeleton3D` with spine/chest/neck; mob humanoids have them; quadrupeds need
  body/head bones). S.

### 7.4 Death — M
- Player/humanoid `die` (1.21 s): stagger (4) -> kneel (11) -> down (19) -> bounce (22). Peak only **9°/frame** and
  the fastest hand motion is at frame 17: a slow, even collapse with no "hit" at the start (no impact recoil frame).
  Fix: frame 2-3 a sharp recoil away from the killing blow (spine -30, head back, arms flung), then the buckle.
  Evidence: `paladin_guardiao_die_{side,game}.png`, `ranger_cacador_die_side.png`.
- **Corpse fade starts before humanoid mobs finish falling**: `CORPSE_TIME` 1.6 s and `_corpse_fade` starts at
  1.6 - 0.9 = 0.7 s, but the humanoid `die` reaches the ground at frame 19 = 0.75 s and bounces at 0.88 s, while
  sinking 0.5 m and fading. The player never sees a body lying still. Fix: `Balance.CORPSE_TIME` 2.2-2.5 s or start
  the fade at `max(clip length, CORPSE_TIME - 0.9)`. S (data/presentation). (Quadruped `die` 0.96 s lands at ~0.5 s,
  OK.)
- **`mob_slime die` is completely static**: anim_probe `travel 0`, `hold 0.78` of 0.79 s — the slime just fades out.
  Fix: a squash -> splat -> flatten clip (scale on `body_2`). S, Blender (mob_kit slime). Evidence:
  `mob_slime_die.png`.
- All humanoid mobs share one `die` (byte-identical to the player's); all quadrupeds share one. Directionless (always
  falls backwards). Optional later: 2 variants (forward/back) chosen by the killing blow's direction relative to the
  facing.
- Kill feedback: `FxManager._on_died` only draws a dim grey ring. A kill deserves +2 hit-stop frames and a small
  knockback impulse on the corpse (presentation push like `_push`). S.

---

## 8. Other classes (brief)

- **Paladin Guardião / Templário (1H + shield)**: `atk_1h_a/b` fine from the side; from above the sword is under the
  head in 5 of 8 copies (`paladin_guardiao_atk_1h_{a,b}_game.png`). `atk_1h_b` hand peak at frame 3 (impact 7): the
  backhand's fastest motion is the wind. Probe has the 95° tranco `atk_1h_b` on skill->basic transitions (pal_wrath_hammer).
- **Bishop**: mace+shield basic = `atk_1h_a/b` (as Paladin). Scepter basic = `atk_staff` — reads well
  (`bishop_inquisidor_atk_staff_side.png`). 35 skills on `cast_holy` (§5).
- **Druid**: Xamã staff = `atk_staff` (ok). Lobo dual mace -> `atk_dual_a` (A1 problem with maces: weapon vertical).
  Forms §5/§7.2.
- **Ranger Atirador (rifle)**: `atk_rifle` travel 645° (the lowest of all basics), peak 11°, kick is a ~28° barrel lift;
  reads as a twitch from above. Needs a bigger recoil (shoulder and root back 0.08 m, muzzle up 25°) and a muzzle flash.
  **Lanceiro (spear)**: `atk_thrust` is good (19.9 m/s hand peak on frame 5, lunge 0.22 m) — the best basic in the game
  by the numbers; single clip, no combo.
- **Assassin**: Lâminas dual daggers fine and fast (3.25 hits/s); Duelista dual swords = A1 problem (blade vertical);
  Corsário `atk_pistol` travel 819° / hold 0.13 s and `atk_slash_shot` hand peak frame 4 vs impact 9 (the sabre cut is
  done before the shot). `atk_flurry` has the 94° tranco on `ass_backstab` (basico->skill).
- **Elementalist**: casts are the best-covered family (C2/C9); fine. Staff basic `atk_staff` hold 0.10 s.
- **Necromancer**: scythe basic = `atk_staff` (a poke with a scythe). A scythe should reap: route the scythe basic to a
  short `atk_scythe_reap` variant (exists, C2, travel 3261°) or a sweep. S (routing) if a shortened copy is cut.

---

## 9. Proposed fix order

**Wave 1 — code/data only, no Blender (1-2 days)**
1. B3 projectile hit-stop no longer freezes the shooter (core 2 lines or FxManager filter) + check.
2. 4.1 basic post-impact speed ≥ 0.9x, hold READY for the rest of the cooldown (EntityView `_animate_glb`).
3. A4/4.2 per-weapon basic startup in `Balance` (2H 0.2 s, dagger 0.1 s).
4. C2 2H basic cycles `atk_2h_chain_a/b/c` on the Paladin kit; A3 Executor A/B (sweep / overhead).
5. 6.3 global attacker lunge on the impact tick (EntityView, presentation push).
6. 7.1 light-hit flinch tier, 7.2 form flinch, 7.3 monster flinch hold, 7.4 corpse fade after the fall + kill
   hit-stop.
7. B2 arrow mesh/fletching/trail + release spark; B4 give Power Shot/Piercing a 0.2 s startup (bow charge used).
Gate: `combat_probe` 0 FLAG, `_check_clip_routing`, `_check_hit_feedback`, DPS checks, smoke on ranger/berserker/paladin.

**Wave 2 — the three named worst, Blender (kit rebuild per class)**
1. B1 bow re-solve after `_tame` (FK targets, arm extended, canted bow, wide draw elbow, follow-through hold) + arrow
   in hand; `atk_shoot_multi` with it.
2. A1 axe chop clips (`atk_axe_a/b`, hands keyed) + A2 `atk_sweep_2h` (two hands on the haft, weapon horizontal).
3. C1 `atk_2h` re-key (coil out of the head disc, follow-through to the hip, no 10-14 hold); C3 chain re-solve with
   bigger hand travel and hip shift.
Review every clip at `--yaw=35 --high` and with `arc_film` before the kit export; re-run `tools/blender/shield_mount.py
-- --check` for the Paladin kit and the swing table (`swing_rows.py --write`) because the arcs read from it.

**Wave 3 — breadth**
1. A5 `atk_spin` with coil/extended arms; axe flurry/claw routing.
2. Druid form basics and per-form heavy clips; `cast_holy` split; Templário ground hammers off `cast_holy`.
3. `die` recoil frame; `mob_slime die`; rifle recoil; scythe basic reap.

**Wave 4 — polish**
Combo variants for spear/staff/bow; class stance layer (4.4); directional death variants; damage-number offset.

---

## How the evidence was made

```
# probes (headless)
<godot> --headless --path . tools/tests/anim_probe.tscn -- --models=kit_paladin_male,...,mob_slime --csv=<dir>/anim_probe.csv
<godot> --headless --path . tools/tests/combat_probe.tscn -- --verbose
<godot> --headless --path . tools/tests/clip_route_probe.tscn -- --out=<dir>/clip_routes.csv
# frame-by-frame strips (windowed, off-screen)
<godot> --path . --position -4000,-4000 --audio-driver Dummy tools/lineup/lineup.tscn -- --shot=<png> \
   --strip=<class> --set=<build> --level=30 --anim=<clip> --frames=8 --f0=<frame> --fstep=<1|2> [--front | --yaw=35 --high]
# game-camera impact strips
GODOT=<non-console exe> tools/lineup/arc_film.sh --class=<c> --build=<b> --take=<label>:<skill|basic>:: --cams=24 --out=<dir>
```
Note: `lineup --strip` keeps the camera of the 8-copy layout for `--frames >= 8`; use `--frames=8` (12 copies get cut).
