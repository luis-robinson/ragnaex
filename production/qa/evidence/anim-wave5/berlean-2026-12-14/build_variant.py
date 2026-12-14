"""Monta kit_berserker_<sexo>.glb com um STANCE de teste, sem editar o chibi_kit (só para medir).

    blender -b --factory-startup --python <este arquivo> -- --out=<pasta ABSOLUTA> [--sex=male,female] [--off] [--lean=7 --drop= --back= --wide= --head= --arms= --ease=p0:p1|none]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "tools", "blender")))
import chibi_kit as ck

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=""):
    for a in ARGS:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


if "--off" in ARGS:
    ck.STANCE.pop("berserker", None)
else:
    for k in ("lean", "drop", "back", "wide", "head", "arms"):
        if arg("--" + k):
            ck.STANCE["berserker"][k] = float(arg("--" + k))
if arg("--ease") and "berserker" in ck.STANCE:
    ck.STANCE["berserker"]["ease"] = tuple(float(x) for x in arg("--ease").split(":")) if arg("--ease") != "none" else None
print("STANCE_USED", ck.STANCE.get("berserker"))
os.makedirs(arg("--out"), exist_ok=True)
for sex in arg("--sex", "male").split(","):
    ck.build_kit(sex, arg("--out"), "berserker")
print("STANCE_LOG", {k[1]: round(v, 4) for k, v in ck.STANCE_LOG.items() if v > 0.002})
for clip in arg("--trace", "atk_2h,atk_axe_a,atk_axe_b,atk_charge").split(","):
    for bone in ("hand.R", "hand.L"):
        tr = ck.GROUND_TRACE.get((clip, bone))
        if tr:
            imp = ck.IMPACT.get(clip, 0)
            print("GTRACE %s %s imp=%d giro=%s folga0=%s" % (clip, bone, imp, [round(float(x)) for x in tr[0]], [round(float(x), 2) for x in tr[1]]))
