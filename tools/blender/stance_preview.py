"""Prévia sem janela da postura por classe (chibi_kit.STANCE / apply_stance, onda 5) e dos clipes de um kit em geral.

    blender -b --factory-startup --python tools/blender/stance_preview.py -- --out=<pasta ABSOLUTA> [--class=berserker,assassin]
            [--clips=atk_1h_a,atk_dual_a] [--sex=male] [--step=1] [--weapons=axe,axe:off] [--tile=170x210] [--no_ground]
            [--lean=9 --drop=0.05 --back=0.02 --wide=0.06 --head=0.6]     (experimenta um delta sem editar o chibi_kit)
            [--plain]                                                      (só o "depois": folha de um clipe novo, sem antes/depois)

Monta só o corpo + as armas pedidas (não o kit inteiro: segundos em vez de minutos), anima como o build_kit da classe e grava,
por clipe, uma folha `<classe>_<clipe>.png`: de cima para baixo câmera do jogo (52°) de frente ANTES / DEPOIS, câmera do jogo de
costas ANTES / DEPOIS e lado ANTES / DEPOIS; o quadro do impacto tem fundo amarelo. Imprime, por clipe, no quadro do impacto:
altura do quadril, inclinação do tronco, avanço da cabeça, ponta da arma (x, y, z) antes e depois e o pior resto dos pés.
Linha `STANCE <classe> <clipe> ...` = o que o delta mudou (o x da ponta mostra se o lado do golpe mudou: não pode trocar de sinal).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import chibi_kit as ck

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=""):
    for a in ARGS:
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default


DEFAULT_WEAPONS = {"berserker": "axe,axe:off", "assassin": "dagger,dagger:off", "paladin": "sword,shield:off", "druid": "mace,mace:off",
                   "bishop": "mace,shield:off", "ranger": "bow", "elementalist": "staff", "necromancer": "scythe"}
DEFAULT_CLIPS = {"berserker": "atk_axe_a,atk_sweep_2h,atk_spin", "assassin": "atk_dual_a,atk_dagger,atk_flurry",
                 "paladin": "atk_1h_a,atk_2h_chain_a,atk_hammer_ground", "druid": "atk_dual_a,atk_2h,atk_staff",
                 "bishop": "atk_1h_a,atk_hammer_ground", "ranger": "atk_bow", "elementalist": "atk_staff", "necromancer": "atk_scythe_a"}
TW, TH = [int(x) for x in arg("--tile", "170x210").split("x")]


def build(cid, sex, weapons, stance):
    ck.clear()
    base = ck.build_base("base", sex, 0.0, ck.KIT_HAIR, "hair")
    base["player_kit"] = True
    if cid in ck.ARROW_CLASSES:
        ck.add_arrow_bone(base)
    mats = ck._kit_mats()
    for w in weapons:
        t, _, hand = w.partition(":")
        ck.kit_weapon(base, t, hand or "main", mats)
    rig = base["rig"]
    if cid in ck.SHIELD_CLASSES:
        ck.add_shield_tip(rig)
    ck.animate(rig, "all")
    ck.animate_combat(rig)
    ck.animate_v3(rig)
    if cid in ck.SHIELD_CLASSES:
        ck.animate_tall_shield(rig)
    if cid in ck.CHAIN_CLASSES:
        ck.animate_crusader(rig, sex)
    ck.animate_archetypes(rig, sex, cid)
    ck.animate_wave2(rig, sex, cid)
    ck.animate_wave3(rig, sex, cid)
    if hasattr(ck, "animate_wave5"):
        ck.animate_wave5(rig, sex, cid)
    log = {}
    if stance:
        log = ck.apply_stance(rig, cid)
    if "--no_ground" not in ARGS:
        ck.clear_weapons(rig, cid)
    for o in bpy.context.scene.objects:
        if "." in o.name:
            o.name = o.name.replace(".", "_")
    return base, log


def scene_setup():
    sc = bpy.context.scene
    for name, col in (("tint", (0.55, 0.75, 0.95)), ("hair", ck.KIT_HAIR)):
        m = bpy.data.materials.get(name)
        if m:
            m.diffuse_color = (*col, 1.0)
    for m in bpy.data.materials:
        try:
            bsdf = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
        except Exception:
            pass
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = TW, TH
    sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.show_cavity = True
    sc.world = sc.world or bpy.data.worlds.new("w")
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new("floor", me)
    fm = bpy.data.materials.new("floor")
    fm.diffuse_color = (0.42, 0.5, 0.4, 1)
    me.materials.append(fm)
    sc.collection.objects.link(fl)
    cam = bpy.data.objects.new("sp_cam", bpy.data.cameras.new("sp_cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = float(arg("--ortho", "3.0"))
    sc.camera = cam
    return cam


A52 = math.radians(52)


def game(yaw_deg):
    y = math.radians(yaw_deg)
    return ((math.sin(y) * 8 * math.cos(A52), -math.cos(y) * 8 * math.cos(A52), 0.8 + 8 * math.sin(A52)), (0, 0, 0.8))


VIEWS = [game(35), game(215), ((-8, -0.6, 1.6), (0, 0, 0.85))]


def tip_of(rig):
    """Ponta (vértice mais longe da mão) da arma da mão direita, no espaço do rig."""
    pb = rig.pose.bones["hand.R"]
    best = None
    for o in rig.children:
        if o.type == "MESH" and o.name.startswith("wpn_main_") and not o.hide_render:
            g = pb.bone.head_local
            far = max((v.co for v in o.data.vertices), key=lambda c: (o.matrix_world @ c - g).length)
            p = pb.matrix @ pb.bone.matrix_local.inverted() @ (o.matrix_world @ far)
            if best is None:
                best = p
    return best


def measure(rig, clip, f):
    sc = bpy.context.scene
    ad = rig.animation_data
    for t in ad.nla_tracks:
        t.mute = t.name != clip
    sc.frame_set(f)
    pb = rig.pose.bones
    hips = pb["hips"].matrix.to_translation()
    head = pb["head"].matrix.to_translation()
    chest = pb["chest"].matrix.to_3x3() @ Vector((0, 1, 0))
    lean = math.degrees(math.atan2(-chest.y, chest.z))
    feet = [pb["foot.R"].matrix.to_translation(), pb["foot.L"].matrix.to_translation()]
    return {"hips_z": hips.z, "lean": lean, "head_fwd": -head.y, "tip": tip_of(rig), "feet": feet}


def render_rows(rig, cam, clip, frames, imp, out_dir):
    import numpy as np
    sc = bpy.context.scene
    ad = rig.animation_data
    rig.hide_render = True
    for t in ad.nla_tracks:
        t.mute = t.name != clip
    rows = []
    for eye, tgt in VIEWS:
        tiles = []
        for f in frames:
            sc.frame_set(f)
            sc.world.color = (0.62, 0.56, 0.2) if f == imp else (0.33, 0.36, 0.4)
            cam.location = Vector(eye)
            cam.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
            path = os.path.join(out_dir, "_t.png")
            sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(path)
            tiles.append(np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4))
            bpy.data.images.remove(img)
        rows.append(np.concatenate(tiles, axis=1))
    return rows


def run():
    import numpy as np
    out_dir = arg("--out")
    os.makedirs(out_dir, exist_ok=True)
    sex = arg("--sex", "male")
    step = int(arg("--step", "1"))
    plain = "--plain" in ARGS
    for cid in [c for c in arg("--class", "berserker,assassin,paladin,druid").split(",") if c]:
        if any(arg("--" + k) for k in ("lean", "drop", "back", "wide", "head")):
            cfg = dict(ck.STANCE.get(cid, {"lean": 0.0, "drop": 0.0, "back": 0.0, "wide": 0.0, "head": 0.6}))
            for k in cfg:
                if arg("--" + k):
                    cfg[k] = float(arg("--" + k))
            ck.STANCE[cid] = cfg
        weapons = [w for w in arg("--weapons", DEFAULT_WEAPONS.get(cid, "sword")).split(",") if w]
        clips = [c for c in arg("--clips", DEFAULT_CLIPS.get(cid, "atk_1h_a")).split(",") if c]
        shots = {}
        meas = {}
        for tag, stance in (("depois", True),) if plain else (("antes", False), ("depois", True)):
            base, log = build(cid, sex, weapons, stance)
            rig = base["rig"]
            cam = scene_setup()
            tracks = ck._tracks(rig)
            for clip in clips:
                if clip not in tracks:
                    print("SEM CLIPE", cid, clip)
                    continue
                end = int(round(tracks[clip].strips[0].action.frame_range[1]))
                imp = ck.IMPACT.get(clip, 0)
                frames = sorted(set(list(range(1, end + 1, step)) + ([imp] if imp else []) + [end]))
                shots.setdefault(clip, {})[tag] = render_rows(rig, cam, clip, frames, imp, out_dir)
                meas.setdefault(clip, {})[tag] = (measure(rig, clip, imp or max(1, end // 2)), log.get(clip, 0.0))
        for clip, by in shots.items():
            rows = []
            for i in range(len(VIEWS)):
                for tag in ("antes", "depois"):
                    if tag in by:
                        rows.append(by[tag][i])
            sheet = np.concatenate(rows[::-1], axis=0)
            res = bpy.data.images.new("sp_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
            res.pixels = sheet.ravel().tolist()
            res.filepath_raw = os.path.join(out_dir, "%s_%s%s.png" % (cid, clip, arg("--tag", "")))
            res.file_format = "PNG"
            res.save()
            bpy.data.images.remove(res)
            m = meas[clip]
            line = "STANCE %s %s" % (cid, clip)
            for tag in ("antes", "depois"):
                if tag in m:
                    d, err = m[tag]
                    tip = d["tip"]
                    line += " | %s quadril_z=%.3f tronco=%.1f cabeca_frente=%.3f ponta=%s pes=(%.3f %.3f %.3f)/(%.3f %.3f %.3f) resto_pe=%.4f" % (
                        tag, d["hips_z"], d["lean"], d["head_fwd"], "(%.2f %.2f %.2f)" % tuple(tip) if tip else "-",
                        *d["feet"][0], *d["feet"][1], err)
            print(line)
    t = os.path.join(out_dir, "_t.png")
    if os.path.exists(t):
        os.remove(t)


if __name__ == "__main__":
    run()
