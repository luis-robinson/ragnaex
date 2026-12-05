# Proposal: class stance layer (audit 4.4) — not implemented

Problem: every kit plays byte-identical attack/hit/die clips (anim_probe), so a Berserker swings like a Bishop.

Option A (code, S/M): an additive `SkeletonModifier3D` per kit, like `HitFlinch`, active only while an `atk_*`
clip plays. Per class, a hips offset + spine lean + stance width read from a table
(`EntityView.CLASS_STANCE`, presentation constants). Examples: Berserker hips -0.05 m, spine +8° forward,
wider feet; Assassin hips +0.03 m, spine +12° forward; Paladin/Bishop upright, 0°. Cost: one modifier per view,
no new clips. Risk: feet slide (offsetting hips without IK moves the feet) and the shield ground fix
(`ShieldGround`) and `HitFlinch` both write the same bones, so the order matters.

Option B (Blender, M per class): `chibi_kit` gets a per-class pose delta applied while baking the attack clips
(hips/spine keys only); the kit export already runs per class. No runtime cost, feet stay planted, but every
class kit is rebuilt and the swing table / arcs re-measured.

Recommendation: B for the four melee classes (Berserker, Paladin, Assassin, Druid human), after the wave 3 clips
land; A only if a kit rebuild is not wanted. Gate: `anim_probe` shows a per-class difference in hips height and
spine lean; `combat_probe` 0 FLAG; arcs table re-measured.
