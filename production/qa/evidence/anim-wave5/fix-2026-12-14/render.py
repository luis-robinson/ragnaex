"""Fotos e conta de chão antes/depois do conserto de 2026-12-14 (pés do atk_spin, martelo do Kragmar).
  blender -b --factory-startup --python production/qa/evidence/anim-wave5/fix-2026-12-14/render.py -- [--before]
      --module=kharzun_mobs --only=mob_kragmar --out=<pasta ABSOLUTA> --poses=attack:5,atk_spin:3 --ground
--before = sem plant_feet (MOB_PLANT=0) e sem a folga de chão do martelo do Kragmar; o resto vai para lumeria_mobs_preview.py."""
import os
import runpy
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
TOOLS = os.path.join(ROOT, "tools", "blender")
sys.path.append(TOOLS)
if "--before" in sys.argv:
    sys.argv.remove("--before")
    os.environ["MOB_PLANT"] = "0"
    import mob_kit as mk
    real = mk.act2_bosses.clear_ground

    def clear_ground(rig, clip, bone, prefixes, *a, **k):
        if rig.name.startswith("mob_kragmar") and any("_hammer" in p for p in prefixes):
            return rig
        return real(rig, clip, bone, prefixes, *a, **k)
    mk.act2_bosses.clear_ground = clear_ground
runpy.run_path(os.path.join(TOOLS, "lumeria_mobs_preview.py"), run_name="__main__")
