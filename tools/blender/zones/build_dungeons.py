"""Dungeons (mapas compartilhados pequenos): uma única forma, gerada por loop para cada entrada de places.DUNGEONS.
Chegada ao sul, três salões ligados por corredor curvo entre paredões, salão do chefe ao norte.
Com `layout` em places.DUNGEONS a forma é outra (build_graph): salões e ligações por dados, rocha sólida entre as alas.

    import sys; sys.path += [r"C:/Users/luisf/Desktop/projects/ragnaex/tools/blender/zones"]
    import build_dungeons as z; z.build(export=True)
"""
import math
import random
import bpy
from mathutils import Vector
import act2_dress
import act3_dress
import archive_dress
import hive_dress
import places
import raid_m6
import raid_r1
import throne_dress
import viveiro_dress
from zone_lib import Zone, poly_dist, disc, mat

DRESS = dict(act3_dress.DRESS, **viveiro_dress.DRESS, **archive_dress.DRESS, **hive_dress.DRESS, **throne_dress.DRESS, **raid_r1.DRESS_DUNGEON)      # acabamento por masmorra: fn(z, rooms, edges)
DRESS.update(raid_m6.DRESS_DUNGEON)      # M6: hive_heart / throne_heart = o acabamento de sempre + o salão novo da ala 3
SCALE = 1.25           # dungeons maiores para grupos: salões, distâncias e corredores (a chegada/saída não muda)
ROOMS = [(-20 * SCALE, 22 * SCALE), (20 * SCALE, 2 * SCALE), (-14 * SCALE, -18 * SCALE)]
BOSS_ROOM = (8 * SCALE, -40 * SCALE)
ROOM_R = 11.0 * SCALE
BOSS_R = 13.0 * SCALE
WALKWAY = 5.0 * 1.15
CORRIDOR_PACK_N = 2     # bando de corredor (x Balance.SPAWN_COUNT_MULT_DUNGEON no jogo)
CORRIDOR_PACK_R = 3.0
MAP_SIZE = 200.0       # era 170: cabe o vale maior
RIM_R = 76.0           # era 62


def _scaled_layout(L):
    """Cópia do layout com posições e raios dos salões, NPCs e selo multiplicados por SCALE (chegada fica onde está)."""
    out = dict(L)
    out["rooms"] = {k: dict(v, pos=(v["pos"][0] * SCALE, v["pos"][1] * SCALE), r=v["r"] * SCALE) for k, v in L["rooms"].items()}
    out["npcs"] = {k: (x * SCALE, y * SCALE, f) for k, (x, y, f) in L.get("npcs", {}).items()}
    if "door" in L:
        out["door"] = dict(L["door"], pos=(L["door"]["pos"][0] * SCALE, L["door"]["pos"][1] * SCALE))
    return out


def build_one(did, g, export):
    f = g["flip"]
    z = Zone(did, size=MAP_SIZE, rim=(RIM_R, 3.0, 2.0, 1.5), seed=g["seed"], spawn=places.DUNGEON_ARRIVE, palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(c * 1.1 for c in g["rock"]),
        "hill_grass": tuple(g.get("top", tuple(c * 1.2 for c in g["rock"]))), "road": g["floor"], "street": g["floor"],
    })
    rnd = random.Random(g["seed"])
    rooms = [(x * f, y) for x, y in ROOMS]
    boss = (BOSS_ROOM[0] * f, BOSS_ROOM[1])
    z.data["portals"].append({"id": "to_" + g["zone"], "pos": list(places.DUNGEON_EXIT), "radius": 2.0, "target_map": g["zone"],
                              "target_pos": list(places.gate_return(g)), "label": "Saída"})
    z.block(places.DUNGEON_EXIT, 7)
    z.plaza("entrada", places.DUNGEON_ARRIVE, 8.0, "road")
    path = [places.DUNGEON_ARRIVE] + rooms + [boss]
    for i, ((ax, ay), (bx, by)) in enumerate(zip(path, path[1:])):
        mid = ((ax + bx) / 2 + (by - ay) * 0.18, (ay + by) / 2 - (bx - ax) * 0.18)
        z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=WALKWAY, end_clearing=False)
        # bando no meio do corredor (o maior ficou longo): bicho do salão seguinte; o 1º corredor (da chegada) fica livre
        if i >= 1:
            mob = g["rooms"][min(i, len(g["rooms"]) - 1)][0]
            z.spawner(mob, mid[0], mid[1], CORRIDOR_PACK_R, CORRIDOR_PACK_N, 30.0)
    for i, ((x, y), (mob, n)) in enumerate(zip(rooms, g["rooms"])):
        z.plaza("salao_%d" % i, (x, y), ROOM_R, "road")
        z.block((x, y), ROOM_R + 2)
        z.spawner(mob, x, y, ROOM_R - 3.0, n, 30.0)
    z.plaza("chefe", boss, BOSS_R, "road")
    z.block(boss, BOSS_R + 2)
    z.spawner(g["boss"], boss[0], boss[1], 2, 1, 240.0)
    z.ob("statue", boss[0], boss[1] - 9.0, (1.8, 3.0, 1.8), color=g["glow"])
    for q, _ in places._ring(boss, BOSS_R - 1.2, 8, 0.4):
        z.ob("pillar", q.x, q.y, (1.0, 3.6, 1.0), color=tuple(c * 1.25 for c in g["rock"]))
    # paredões entre os salões: o que não é chão vira rocha, formando corredores
    z.cliffs(snow=False)
    terraces = 0
    for _ in range(600):
        a = rnd.uniform(0, math.tau)
        r = (RIM_R - 4.0) * math.sqrt(rnd.random())
        x, y = math.cos(a) * r, math.sin(a) * r
        size = rnd.uniform(5.0, 8.0)
        if z.free(x, y, size + 3.5) and terraces < 40:
            z.terrace("paredao_%d" % terraces, (round(x, 1), round(y, 1)), round(size, 1), rnd.choice((2, 3)))
            z.block((x, y), size + 1.0)
            terraces += 1
    # tochas com a cor da dungeon ao longo do caminho e pedras soltas
    for name, poly in z.road_polys.items():
        for i in range(6, len(poly) - 4, 11):
            p, t = poly[i], (poly[i + 1] - poly[i]).normalized()
            q = p + Vector((-t.y, t.x)) * (WALKWAY * 0.5 + 0.8) * (1 if i % 2 else -1)
            z.ob("lamp", q.x, q.y, (0.4, 2.4, 0.4))
    z.scatter("rock", [((0, 0), RIM_R - 6.0, 45)], 0, (1.4, 0.9, 1.2), [tuple(c * 1.3 for c in g["rock"])], margin=3.5, spacing=3.0, scale=(0.8, 1.7))
    z.data["hangouts"] = []
    print("dungeon", did, "paredoes:", terraces)
    return z.finish(export, poi=boss, ground=g["floor"])


def _rock_fill(z, did, g_walls="", rim=RIM_R):
    """Preenche com rocha tudo que não é chão: é isso que sela as alas. Grade hexagonal cheia (círculos se sobrepõem)."""
    step, r = 5.6, 4.0
    spots = []
    n = int(rim / step) + 3             # cobre até a borda (sem anel de chão solto entre a rocha e o penhasco)
    for row in range(-n, n + 1):
        y = row * step * 0.87
        for col in range(-n, n + 1):
            x = (col + 0.5 * (row % 2)) * step
            if z.free(x, y, r + WALKWAY * 0.5 + 0.3):
                spots.append((round(x, 1), round(y, 1)))
    # anel junto à borda: a grade para 3 m antes do penhasco (e a borda ondula), sobrava um corredor em volta do mapa
    # que ligava as alas. Rocha em toda a volta, menos onde há chão de verdade (salão, corredor).
    k = int(math.tau * rim / 3.2)
    for i in range(k):
        a = math.tau * i / k
        rr = z.rim_r(a) - 1.8
        x, y = math.cos(a) * rr, math.sin(a) * rr
        p = Vector((x, y))
        if any((p - c).length < cr for c, cr in z.blocked) or any(poly_dist(p, poly) <= r + WALKWAY * 0.5 + 0.3 for poly in z.road_polys.values()):
            continue
        spots.append((round(x, 1), round(y, 1)))
    bark = g_walls == "bark"
    rnd = random.Random(len(did) * 7)
    for i, c in enumerate(spots):
        z.terrace("parede_%d" % i, c, r, rnd.choice((2, 3)) if bark else 1)     # casca: paredes altas e irregulares
    # uma malha só por material: centenas de objetos virariam centenas de draw calls
    objs = [o for o in z.coll.objects if o.name.startswith(z.P + "morro_")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    print("dungeon", did, "paredes:", len(spots))


def _room_dress(z, name, room, rooms, edges):
    """Identidade da sala vista de cima: `floor` = mancha de chão com cor própria; `decor` = [(kind, n, (sx, sy, sz), cor)]
    num anel por dentro da parede, longe das bocas dos corredores (nada no caminho)."""
    x, y = room["pos"]
    r = room["r"]
    if "floor" in room:
        mname = "patch_" + name
        if mname not in z.M:
            z.M[mname] = mat(mname, room["floor"])
        disc(z.coll, z.P + "chao_" + name, (x, y), r * 0.86, 0.02, z.M[mname], 36, 0.12, len(name))
    mouths = []
    for a, b in edges:
        if name in (a, b):
            ox, oy = rooms[b if a == name else a]["pos"]
            mouths.append(math.atan2(oy - y, ox - x))
    rnd = random.Random(len(name) * 97 + int(x * 3 + y))
    if "pool" in room:                       # poça brilhante no centro (seiva, lava...)
        pm = ("glow_pool_" if room.get("pool_glow", True) else "patch_pool_") + name      # `pool_glow` False = tinta fosca (não brilha)
        if pm not in z.M:
            z.M[pm] = mat(pm, room["pool"])
        disc(z.coll, z.P + "poca_" + name, (x, y), r * room.get("pool_r", 0.22), 0.03, z.M[pm], 24, 0.2, len(name) + 1)
    rings = [(k, n, sz, col, 0.66, 0.84) for k, n, sz, col in room.get("decor", [])] + [(k, n, sz, col, 0.3, 0.55) for k, n, sz, col in room.get("inner", [])]
    for kind, n, size, color, r_in, r_out in rings:
        placed, tries = 0, 0
        while placed < n and tries < n * 12:
            tries += 1
            a = rnd.uniform(0, math.tau)
            if any(abs(math.atan2(math.sin(a - m), math.cos(a - m))) < 0.5 for m in mouths):
                continue
            rr = r * rnd.uniform(r_in, r_out)
            k = rnd.uniform(0.75, 1.25)
            z.ob(kind, x + math.cos(a) * rr, y + math.sin(a) * rr, (size[0] * k, size[1] * k, size[2] * k), rnd.uniform(0, 360), color=color)
            placed += 1


def build_graph(did, g, export):
    """Dungeon ramificada: salões e ligações vêm de `g["layout"]`. Um mapa pode terminar num selo (portal para o próximo)."""
    L = _scaled_layout(g["layout"])
    rim_r = g.get("rim_r", RIM_R)                                 # `size` / `rim_r` = mapa maior (ala 3 da raide R1)
    exit_pos = tuple(g.get("exit", places.DUNGEON_EXIT))          # `arrive` / `exit` = chegada fora do ponto de sempre (ala 3 da R1)
    z = Zone(did, size=g.get("size", MAP_SIZE), rim=(rim_r, 3.0, 2.0, 1.5), seed=g["seed"], spawn=tuple(g.get("arrive", places.DUNGEON_ARRIVE)), palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(c * 1.1 for c in g["rock"]),
        "hill_grass": tuple(g.get("top", tuple(c * 1.2 for c in g["rock"]))), "road": g["floor"], "street": g["floor"],      # `top` = cor do alto das paredes
    })
    rooms = dict(L["rooms"])
    rooms["chegada"] = {"pos": places.DUNGEON_ARRIVE, "r": 8}
    # "out_": a volta nunca herda o portão da ida (PORTAL_GATES é por id)
    z.data["portals"].append({"id": "out_" + g["zone"], "pos": list(exit_pos), "radius": 2.0, "target_map": g["zone"],
                              "target_pos": list(places.gate_return(g)), "label": "Saída"})
    z.block(exit_pos, 7)
    for sfx, pos in g.get("more_exits", []):                      # outra saída (id `out_<zona><sufixo>`)
        z.data["portals"].append({"id": "out_" + g["zone"] + sfx, "pos": list(pos), "radius": 2.0, "target_map": g["zone"],
                                  "target_pos": list(places.gate_return(g)), "label": "Saída"})
        z.block(pos, 7)
    for i, (a, b) in enumerate(L["edges"]):
        (ax, ay), (bx, by) = rooms[a]["pos"], rooms[b]["pos"]
        bend = 0.14 if i % 2 else -0.14
        mid = ((ax + bx) / 2 + (by - ay) * bend, (ay + by) / 2 - (bx - ax) * bend)
        z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=WALKWAY + 1.0, end_clearing=False)
        # bando no meio do corredor: bicho de um dos salões das pontas; corredor que sai da chegada fica livre
        if "chegada" in (a, b) or "vestibulo" in (a, b):
            continue
        packs = L.get("packs", {})
        pack = packs.get("%s>%s" % (a, b))                        # bando escolhido para esta ligação (places.DUNGEONS)
        if "%s>%s" % (a, b) in packs and pack is None:
            continue                                              # `None` = ligação sem bando (corredor curto na porta do chefe)
        mobs = rooms[b].get("mobs") or rooms[a].get("mobs")
        if pack:
            z.spawner(pack[0], mid[0], mid[1], CORRIDOR_PACK_R, pack[1], 30.0)
        elif mobs:
            z.spawner(mobs[i % len(mobs)][0], mid[0], mid[1], CORRIDOR_PACK_R, CORRIDOR_PACK_N, 30.0)
    for name, room in rooms.items():
        x, y = room["pos"]
        z.plaza(name, (x, y), room["r"], "road")
        _room_dress(z, name, room, rooms, L["edges"])
        z.block((x, y), room["r"] + 4.3)          # raio do salão + raio da rocha: a parede encosta na borda
        for mob, n in room.get("mobs", []):
            ox, oy = room.get("mob_off", (0.0, 0.0))       # bando recuado da chegada (places.DUNGEONS)
            z.spawner(mob, x + ox, y + oy, room["r"] - 3.0, n, 30.0)
        if "boss" in room:
            z.spawner(room["boss"], x, y, 2, 1, room.get("respawn", 240.0))      # `respawn` do salão (s); sem ele, 4 min
            if room.get("statue", True):                                         # `statue` False = salão sem a estátua do fundo
                z.ob("statue", x, y - room["r"] + 3.5, (1.8, 3.0, 1.8), color=g["glow"])
            for q, _ in places._ring((x, y), room["r"] - 1.2, 8 if room.get("pillars", True) else 0, 0.4):      # `pillars` False = salão sem cobertura
                z.ob("pillar", q.x, q.y, (1.0, 3.6, 1.0), color=tuple(c * 1.25 for c in g["rock"]))
    for nid, (x, y, face) in L.get("npcs", {}).items():
        z.npc(nid, x, y, face)
    door = L.get("door")
    if door:
        x, y = door["pos"]
        z.data["portals"].append({"id": "to_" + door["target"], "pos": [x, y], "radius": 2.0, "target_map": door["target"],
                                  "target_pos": list(places.DUNGEON_ARRIVE), "label": door["label"]})
        z.block(door["pos"], 5)
        for k in (-1, 1):
            z.ob("pillar", x + 3.0 * k, y - 0.5, (1.1, 4.2, 1.1), color=g["glow"])
    z.cliffs(snow=False)
    _rock_fill(z, did, g.get("walls", ""), g.get("rim_r", RIM_R))
    for name, poly in z.road_polys.items():
        for i in range(4, len(poly) - 3, 9):
            p, t = poly[i], (poly[i + 1] - poly[i]).normalized()
            q = p + Vector((-t.y, t.x)) * (WALKWAY * 0.5 + 0.1) * (1 if i % 2 else -1)
            if did in DRESS:
                continue                                          # Ato III e Viveiro: a luz dos corredores é do acabamento
            if all((q - Vector(r["pos"])).length > r["r"] + 1.0 for r in rooms.values()):     # postes só nos corredores
                z.ob("elf_lantern" if g.get("style") == "tree" else "lamp", q.x, q.y, (0.6, 2.4, 0.6) if g.get("style") == "tree" else (0.4, 2.4, 0.4))
    z.data["hangouts"] = []
    if did == "dg_goblin":                # acabamento do Ato II (estalagmites, cogumelos, lava, runas): act2_dress.goblin
        act2_dress.goblin(z, rooms, L["edges"])
    if did == "dg_covil_dragao":          # Covil do Dragonete: ninho no centro, estalagmites, ossos, lava na borda
        act2_dress.dragon_lair(z, rooms, L["edges"])
    if did == "dg_slayers":               # Salão dos Matadores: bonecos de treino, alvos, venenos, panos roxos, arena do Mestre
        act2_dress.slayers(z, rooms, L["edges"])
    if did in DRESS:                      # Ato III (Adegas, Galeria dos Espelhos, Conservatório, Coração do Jardim), Viveiro de Seiva, Arquivo de Vel'Thar, Atos IV e V
        DRESS[did](z, rooms, L["edges"])
    boss_pos = next(r["pos"] for r in L["rooms"].values() if "boss" in r)
    return z.finish(export, poi=boss_pos, ground=g["floor"])


def build(export=False, only=None):
    for did, g in places.DUNGEONS.items():
        if only and did not in only:
            continue
        if g.get("reserved"):             # entrada reservada (só a boca na zona; o mapa ainda não existe): sem GLB/JSON
            continue
        (build_graph if "layout" in g else build_one)(did, g, export)
