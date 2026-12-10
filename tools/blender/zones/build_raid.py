"""Raides de 10 em alas (pacote M5; GDD design/gdd/fim-de-jogo-60-masmorras-raides.md): R1 "Coração da Fenda" = 3 alas =
3 mapas em cadeia. As alas 1 e 2 saem daqui (mapa de 260 x 260 m, a receita do build_dg60.py: salões + ligações por dados,
rocha sólida entre as alas, metros de verdade); a ala 3 é o `rift_heart` de sempre (build_dungeons + places.DUNGEONS, com o
salão novo da Vessaline) e ganha os mesmos blocos pelo gancho `raid_r1.heart_w3`.

Sem janela (UM mapa por processo: a cena não é limpa entre mapas):

    blender -b --factory-startup --python tools/blender/zones/build_raid.py -- --only=rift_heart_w1 [--export]
                                                                              [--shots=<pasta ABSOLUTA>] [--dump=<pasta>]
    ids: rift_heart_w1, rift_heart_w2, rift_heart (ala 3) · M6 (raid_m6.py): hive_heart_w1, hive_heart_w2, hive_heart ·
         throne_heart_w1, throne_heart_w2, throne_heart

Saída: `assets/models/map_<id>.glb` + `data/zones/<id>.json`. O JSON leva o bloco `"dungeon"` do build_dg60 (halls, route,
edges, packs, bosses, corridors, path_len_m: o que o BotDungeon e o InstanceSystem leem), com estas diferenças de ala:

    "halls": {nome: [x, z, r, papel]}        papel = entry | trash | boss | final (o último chefe da ala; o portal para a ala
                                             seguinte fica no fundo dele: a sim tranca por PORTAL_GATES / fecha a instância)
    "shortcuts": []                          ala não tem atalho nem selo (não há a chave "seal")
    "gates": [{"id", "from", "to", "after_encounter": n, "after_ids": [chefes], "choke": [x, z, rot, largura]}]
                                             porta FECHADA até o encontro n cair (todos os chefes de `after_ids`). Mesmo
                                             formato do `shortcuts[i].choke`: uma caixa [largura + 1, alto, 1,6] com essa
                                             rotação fecha o vão (batentes sólidos dos dois lados). Colisor `rift_gate`.
    "bosses": [{"order", "encounter", "hall", "id", "spawner", "pos": [x, z]}]
                                             `order` 1..N sem repetir; `encounter` = a luta (o conselho da ala 1 são 3
                                             chefes no encontro 1, cada um no seu pouso; `pos` = o ponto do spawner)
e o bloco `"raid_wing"` (para quem liga a ala na sim; MapsCatalog.wing_block):

    "raid_wing": {"id": "rift_heart", "wing": 1..3, "name", "prev": mapa de onde se chega, "next": mapa seguinte ("" na última),
             "arrive": [x, z] (= spawn), "arrive_back": [x, z] (quem volta da ala seguinte), "portals": {id: [x, z]},
             "arenas": {salão: {"pos", "r", "clear_r", "encounter", "bosses": [ids], ...pontos da mecânica}},
             "gates": (os mesmos de dungeon.gates), "floor_states": [{"hall", "tags": [fase 1, fase 2]}] (só a ala 3)}
`"boss_hint"`: lista, um por chefe na ordem (alas 1 e 2); no `rift_heart` continua o dicionário do Eco (pontos ABSOLUTOS).

Conferir: `python tools/blender/zones/check_dg60_json.py rift_heart_w1 rift_heart_w2 rift_heart` (modo ala: JSON com
`"raid_wing"`; tem de sair `DG60_CHECK <mapa> ok` nos três).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from mathutils import Vector

import build_dg60 as dg
import build_dungeons as bd
import places
import raid_m6
import raid_r1
from zone_lib import Zone, along, disc, mat, ribbon

MAP_SIZE = 260.0
RIM_R = 112.0             # mesma proporção das masmorras grandes (154 num mapa de 360)
PACK_R = dg.PACK_R
RESPAWN_NEVER = dg.RESPAWN_NEVER
DOOR_W = dg.DOOR_W
ARRIVE_GAP = 5.0          # do portal até o ponto de chegada, para dentro do salão
ROLE_TONE = dg.ROLE_TONE
WINGS = dict(raid_r1.WINGS, **raid_m6.WINGS)
DRESS = dict(raid_r1.DRESS, **raid_m6.DRESS)
WING3 = ["rift_heart", "hive_heart", "throne_heart"]      # ala 3 = o mapa de sempre (places.DUNGEONS + gancho DRESS_DUNGEON)


def _stadium(z, name, hall):
    """Salão comprido (avenida): retângulo de `len` x `w` com as pontas redondas, eixo `deg` (graus do jogo). Chão numa fita
    só + as duas pontas; para a sim e para a rocha é uma fila de círculos."""
    sh = hall["shape"]
    c = Vector(hall["pos"])
    u = Vector((math.cos(math.radians(sh["deg"])), math.sin(math.radians(sh["deg"]))))
    half = sh["len"] * 0.5 - sh["w"] * 0.5
    a, b = c - u * half, c + u * half
    n = int(2 * half / 2.0)
    poly = [a + (b - a) * (i / n) for i in range(n + 1)]
    mname = "patch_" + name
    if mname not in z.M:
        z.M[mname] = mat(mname, hall["floor"])
    ribbon(z.coll, z.P + "praca_" + name, poly, sh["w"], 0.014, z.M["road"])
    ribbon(z.coll, z.P + "chao_" + name, poly, sh["w"] * 0.9, 0.02, z.M[mname])
    for tag, q in (("a", a), ("b", b)):
        disc(z.coll, z.P + "praca_%s_%s" % (name, tag), (q.x, q.y), sh["w"] * 0.5, 0.014, z.M["road"], 40, 0.0, 1)
        disc(z.coll, z.P + "chao_%s_%s" % (name, tag), (q.x, q.y), sh["w"] * 0.45, 0.02, z.M[mname], 36, 0.0, 2)
    k = int(2 * half / 3.0) + 1
    for i in range(k + 1):
        q = a + (b - a) * (i / k)
        z.block((q.x, q.y), sh["w"] * 0.5 + 4.3)
        if i % 2 == 0 or i == k:
            z.data["roads"].append({"kind": "street", "w": 0, "pts": [[round(q.x, 2), round(q.y, 2)]], "r": sh["w"] * 0.5})


def build_wing(did, g, export=False):
    halls = {k: {"pos": (float(v[0]), float(v[1])), "r": float(v[2]), "role": v[3], "floor": dg._tone(g["floor"], ROLE_TONE[v[3]])}
             for k, v in g["halls"].items()}
    for k, sh in g.get("shapes", {}).items():
        halls[k]["shape"] = dict(sh)
    for k, col in g.get("floors", {}).items():
        halls[k]["floor"] = tuple(col)
    rc = lambda n: halls[n]["shape"]["len"] * 0.5 if "shape" in halls[n] else halls[n]["r"]      # raio na direção das bocas
    edges = [tuple(e) for e in g["edges"]]
    ent_name = next(k for k, v in halls.items() if v["role"] == "entry")
    final_name = next(k for k, v in halls.items() if v["role"] == "final")
    ent = halls[ent_name]
    out = dg._mouth_out(halls, edges, ent_name)
    back_pos = (round(ent["pos"][0] + out.x * (ent["r"] - 3.0), 2), round(ent["pos"][1] + out.y * (ent["r"] - 3.0), 2))
    entry = (round(back_pos[0] - out.x * ARRIVE_GAP, 2), round(back_pos[1] - out.y * ARRIVE_GAP, 2))
    z = Zone(did, size=MAP_SIZE, rim=(RIM_R, 3.0, 2.0, 1.5), seed=g["seed"], spawn=entry, palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(c * 1.1 for c in g["rock"]),
        "hill_grass": tuple(g["top"]), "road": g["floor"], "street": g["floor"],
    })
    prev = g["prev"]
    z.data["portals"].append({"id": prev["id"], "pos": list(back_pos), "radius": 2.0, "target_map": prev["map"],
                              "target_pos": list(prev["pos"]), "label": prev["label"]})
    z.block(back_pos, 7)
    portals = {prev["id"]: list(back_pos)}
    # a porta para a ala seguinte: portal no FUNDO da arena do último chefe (a sim tranca por PORTAL_GATES / fecha a instância)
    fin = halls[final_name]
    out2 = dg._mouth_out(halls, edges, final_name)
    next_pos = (round(fin["pos"][0] + out2.x * (fin["r"] - 3.0), 2), round(fin["pos"][1] + out2.y * (fin["r"] - 3.0), 2))
    arrive_back = [round(next_pos[0] - out2.x * ARRIVE_GAP, 2), round(next_pos[1] - out2.y * ARRIVE_GAP, 2)]
    nx = g["next"]
    z.data["portals"].append({"id": nx["id"], "pos": list(next_pos), "radius": 2.0, "target_map": nx["map"],
                              "target_pos": list(nx["pos"]), "label": nx["label"]})
    portals[nx["id"]] = list(next_pos)
    bends = g.get("bends", {})
    gate_keys = {dg._key(a, b): n for a, b, n in g["gates"]}
    polys, corridors, mids, door_at = {}, [], {}, {}
    for i, (a, b) in enumerate(edges):
        (ax, ay), (bx, by) = halls[a]["pos"], halls[b]["pos"]
        key = dg._key(a, b)
        bend = bends.get(key, 0.0)
        mid = ((ax + bx) / 2 + (by - ay) * bend, (ay + by) / 2 - (bx - ax) * bend)
        poly = z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=dg.CORRIDOR_W, end_clearing=False)
        polys[key] = poly
        mids[key] = (round(mid[0], 2), round(mid[1], 2))
        cp, ct = dg._choke(poly, Vector((ax, ay)), rc(a), Vector((bx, by)), rc(b))
        corridors.append({"a": a, "b": b, "mid": list(mids[key]), "choke": [round(cp.x, 2), round(cp.y, 2), round(along(-ct.y, ct.x), 1)],
                          "len": round(dg._poly_len(poly), 1), "w": dg.CORRIDOR_W, "shortcut": False})
        if key in gate_keys:
            door_at[key] = (cp, ct)
    for name, hall in halls.items():
        x, y = hall["pos"]
        if "shape" in hall:
            _stadium(z, name, hall)
            continue
        z.plaza(name, (x, y), hall["r"], "road")
        bd._room_dress(z, name, hall, halls, edges)
        z.block((x, y), hall["r"] + 4.3)
    packs = []
    for n, row in enumerate(g["packs"], 1):
        at, mobs, notable = row[:3]
        pos = row[3] if len(row) > 3 else (mids[at] if ">" in at else halls[at]["pos"])
        idx = []
        for mob, cnt in mobs + ([(notable, 1)] if notable else []):
            idx.append(len(z.data["spawners"]))
            z.spawner(mob, round(pos[0], 2), round(pos[1], 2), PACK_R, cnt, RESPAWN_NEVER)
        packs.append({"id": "p%02d" % n, "at": at, "pos": [round(pos[0], 2), round(pos[1], 2)], "spawners": idx,
                      "notable": bool(notable), "order": n})
    bosses = []
    for n, (hall, bid, enc, off) in enumerate(g["bosses"], 1):
        hx, hy = halls[hall]["pos"]
        pos = [round(hx + (off[0] if off else 0.0), 2), round(hy + (off[1] if off else 0.0), 2)]
        bosses.append({"order": n, "encounter": enc, "hall": hall, "id": bid, "spawner": len(z.data["spawners"]), "pos": pos})
        z.spawner(bid, pos[0], pos[1], 2, 1, RESPAWN_NEVER)
    z.cliffs(snow=False)
    dg._rock_fill(z, did, RIM_R)
    z.data["hangouts"] = []

    def walk(route):
        return sum(dg._poly_len(polys.get(dg._key(a, b)) or polys[dg._key(b, a)]) for a, b in zip(route, route[1:]))

    door = lambda key: [round(door_at[key][0].x, 2), round(door_at[key][0].y, 2), round(along(-door_at[key][1].y, door_at[key][1].x), 1), DOOR_W]
    gates = []
    for a, b, enc in g["gates"]:
        gates.append({"id": "gate_%d" % enc, "from": a, "to": b, "after_encounter": enc,
                      "after_ids": [x["id"] for x in bosses if x["encounter"] == enc], "choke": door(dg._key(a, b))})
    dng = {
        "halls": {n: [h["pos"][0], h["pos"][1], h["r"], h["role"]] for n, h in halls.items()},
        "route": list(g["route"]),
        "edges": [list(e) for e in edges],
        "shortcuts": [],
        "gates": gates,
        "packs": packs,
        "bosses": bosses,
        "path_len_m": round(walk(g["route"]), 1),
        "path_len_one_wing_m": round(walk(g["route"]), 1),
        "corridors": corridors,
    }
    shapes = {n: dict(h["shape"]) for n, h in halls.items() if "shape" in h}
    if shapes:
        dng["shapes"] = shapes                                   # salão que não é círculo: {"kind": "stadium", "len", "w", "deg"}
    for b in bosses:
        halls[b["hall"]].setdefault("bosses", []).append(b)
    ctx = {"entry": entry, "back": back_pos, "out": (out.x, out.y), "entry_hall": ent_name, "final_hall": final_name,
           "next": next_pos, "out2": (out2.x, out2.y),
           "doors": [((p.x, p.y), (t.x, t.y), DOOR_W) for p, t in door_at.values()],
           "packs": [p["pos"] for p in packs], "themes": g.get("themes", {}), "glow": g["glow"]}
    info = DRESS[g["dress"]](z, halls, edges, ctx)
    z.data["boss_hint"] = info["hints"]
    z.data["dungeon"] = dng
    z.data["raid_wing"] = {
        "id": g["raid"], "wing": g["wing"], "name": g["name"], "prev": prev["map"], "next": g["next"]["map"],
        "arrive": list(entry), "arrive_back": arrive_back, "portals": portals,
        "arenas": info["arenas"], "gates": gates,
        "catalog_hint": {"name": g["name"], "ground": [round(c * 0.8, 2) for c in g["floor"]], "ambient": list(g["ambient"]), "sun": g["sun"],
                         "music": g.get("music", "rift_raid"), "note": "ground = loading_art.ZONES[<id>]['ground'] (o _check_loading_art compara com MapDef.ground_color)"},
    }
    z.cam_game = tuple(ent["pos"])
    data = z.finish(export, poi=halls[final_name]["pos"], ground=g["floor"])
    print("raid", did, "saloes:", len(halls), "corredores:", len(edges), "bandos:", len(packs),
          "monstros:", sum(s["count"] for s in data["spawners"]), "colisores:", len(data["obstacles"]), "caminho:", dng["path_len_m"])
    return data


def shots(data, out_dir, did):
    """Fotos de revisão: de cima (ortográfica) e a câmera do jogo (52 graus, 24 m) em cada salão, porta e chegada."""
    import render_views
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    d = data["dungeon"]
    spots = {n: tuple(h[:2]) for n, h in d["halls"].items()}
    for gt in d.get("gates", []):
        spots[gt["id"]] = tuple(gt["choke"][:2])
    for name, sh in d.get("shapes", {}).items():                  # salão comprido: as duas pontas também
        c = Vector(d["halls"][name][:2])
        u = Vector((math.cos(math.radians(sh["deg"])), math.sin(math.radians(sh["deg"]))))
        for tag, k in (("a", -1), ("b", 1)):
            q = c + u * k * (sh["len"] * 0.5 - 9.0)
            spots["%s_%s" % (name, tag)] = (q.x, q.y)
    for p in d["packs"][:1] + d["packs"][len(d["packs"]) // 2:len(d["packs"]) // 2 + 1]:
        if ">" in p["at"]:
            spots["bando_" + p["id"]] = tuple(p["pos"])
    cams = []
    for name, pos in spots.items():
        cd = bpy.data.cameras.new("CAM_h_" + name)
        cd.lens_unit = "FOV"
        cd.angle = math.radians(56)
        cd.clip_start = 2.0
        co = bpy.data.objects.new("CAM_h_" + name, cd)
        tgt = Vector((pos[0], -pos[1], 0.8))
        co.location = tgt + Vector((0, -math.cos(math.radians(52)) * 24, math.sin(math.radians(52)) * 24))
        co.rotation_euler = (math.radians(38), 0, 0)
        sc.collection.objects.link(co)
        cams.append(co.name)
    half = data["size"][0] * 0.5
    bpy.data.objects["CAM_top"].data.ortho_scale = 2.0 * (half * 0.9)
    render_views.render(out_dir, did, cams=("CAM_top",), size=1600)
    render_views.render(out_dir, did, cams=tuple(cams), size=900)


def build(export=False, only=None, shots_dir=None, dump_dir=None):
    ids = list(WINGS) + WING3
    for did in ids:
        if only and did not in only:
            continue
        if did in WING3:                                          # ala 3: o mapa de sempre (places.DUNGEONS + raid_r1.heart_w3 / raid_m6.*_w3)
            data = bd.build_graph(did, places.DUNGEONS[did], export)
        else:
            data = build_wing(did, WINGS[did], export)
        if dump_dir:
            import json
            os.makedirs(dump_dir, exist_ok=True)
            with open(os.path.join(dump_dir, did + ".json"), "w", encoding="utf-8") as f:
                json.dump(data, f)
        if shots_dir:
            shots(data, shots_dir, did)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = next((a.split("=", 1)[1].split(",") for a in args if a.startswith("--only=")), None)
    sdir = next((a.split("=", 1)[1] for a in args if a.startswith("--shots=")), None)
    ddir = next((a.split("=", 1)[1] for a in args if a.startswith("--dump=")), None)
    if not only or len(only) != 1:
        print("build_raid: passe --only=<um id> (um mapa por processo)")
    else:
        build(export="--export" in args, only=only, shots_dir=sdir, dump_dir=ddir)
