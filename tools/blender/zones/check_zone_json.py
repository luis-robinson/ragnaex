"""Confere, sem Godot nem bpy, o JSON de uma zona que ainda não está no MapsCatalog (usado no WP2 do Ato V):
tudo o que a integração precisa existe e é alcançável a pé a partir do `spawn`.

    python tools/blender/zones/check_zone_json.py city_concordia [--map=<png>]
    python tools/blender/zones/check_zone_json.py field_ash | field_forge [--map=<png>]      (WP4: campos do Ato V)

Campos (`field_*`): rio sólido com vão só nos tabuleiros de `bridges` (como act3_fields.walk_check), os 4 tipos de lugar
com as distâncias do `_check_places` (40-112 m do centro, 25 m entre si, 2+ cabanas), altares (3-5, cada um com spawner,
a 30 m+ de cristal, chegadas e NPCs: GDD 7.2), chefe de campo e spawners alcançáveis, par de chegada com a Concórdia.

Colisão como a de MapGeometry.build_collider_grid: obstáculo `solid` vira círculo (tree, rock, pillar, well, fountain,
lamp, statue, pine, dead_tree, stump, hill; raio = maior lado / 2) ou caixa girada; estágio (`if`/`unless`) fora.
Grade de 0,5 m, boneco de raio 0,45 m. Imprime `ZONE_CHECK <zona> ok` ou a lista do que falhou (saída 1).
"""
import colorsys
import json
import math
import os
import sys
from collections import deque

ROOT = os.environ.get("RAGNAEX_ROOT", os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))).replace("\\", "/")
CIRCLE = ("tree", "rock", "pillar", "well", "fountain", "lamp", "statue", "pine", "dead_tree", "stump", "hill")
STEP, AGENT = 0.5, 0.45


def load(zone):
    with open("%s/data/zones/%s.json" % (ROOT, zone), encoding="utf-8") as f:
        return json.load(f)


def grid_of(d):
    half = d["size"][0] * 0.5 + 8.0
    n = int(2 * half / STEP)
    blocked = bytearray(n * n)
    for o in d["obstacles"]:
        if not o.get("solid", True) or "if" in o or "unless" in o or o["kind"] == "water":
            continue
        x, z = o["pos"]
        sx, _sy, sz = o["size"]
        circle = o["kind"] in CIRCLE
        cr = max(sx, sz) * 0.5
        reach = (cr if circle else math.hypot(sx, sz) * 0.5) + AGENT + STEP
        a = math.radians(o.get("rot", 0.0))
        ca, sa = math.cos(a), math.sin(a)
        i0, i1 = int((x - reach + half) / STEP), int((x + reach + half) / STEP) + 1
        j0, j1 = int((z - reach + half) / STEP), int((z + reach + half) / STEP) + 1
        for j in range(max(0, j0), min(n, j1)):
            for i in range(max(0, i0), min(n, i1)):
                px, pz = -half + (i + 0.5) * STEP - x, -half + (j + 0.5) * STEP - z
                if circle:
                    hit = px * px + pz * pz < (cr + AGENT) ** 2
                else:
                    lx, lz = px * ca - pz * sa, px * sa + pz * ca          # jogo -> local (rot Y do jogo)
                    hit = abs(lx) < sx * 0.5 + AGENT and abs(lz) < sz * 0.5 + AGENT
                if hit:
                    blocked[j * n + i] = 1
    for w in d.get("water", []):                      # rio: sólido, com vão só nos tabuleiros das pontes
        if w.get("kind") != "river":
            continue
        pts = w["pts"]
        hw = w["w"] * 0.5 + AGENT * 0.5
        for k in range(len(pts) - 1):
            (ax, az), (bx, bz) = pts[k], pts[k + 1]
            i0, i1 = int((min(ax, bx) - hw + half) / STEP), int((max(ax, bx) + hw + half) / STEP) + 1
            j0, j1 = int((min(az, bz) - hw + half) / STEP), int((max(az, bz) + hw + half) / STEP) + 1
            L2 = (bx - ax) ** 2 + (bz - az) ** 2 or 1e-9
            for j in range(max(0, j0), min(n, j1)):
                for i in range(max(0, i0), min(n, i1)):
                    px, pz = -half + (i + 0.5) * STEP, -half + (j + 0.5) * STEP
                    t = max(0.0, min(1.0, ((px - ax) * (bx - ax) + (pz - az) * (bz - az)) / L2))
                    if math.hypot(px - ax - (bx - ax) * t, pz - az - (bz - az) * t) > hw:
                        continue
                    on = False
                    for br in d.get("bridges", []):
                        ra = math.radians(br["rot"])
                        tx, tz = math.cos(ra), -math.sin(ra)
                        vx, vz = px - br["pos"][0], pz - br["pos"][1]
                        if abs(vx * tx + vz * tz) <= br["len"] * 0.5 + 1.0 and abs(-vx * tz + vz * tx) <= br["w"] * 0.5 - 0.6:
                            on = True
                            break
                    if not on:
                        blocked[j * n + i] = 1
    return blocked, n, half


def flood(blocked, n, half, start):
    cell = lambda p: (int((p[0] + half) / STEP), int((p[1] + half) / STEP))
    seen = bytearray(n * n)
    i, j = cell(start)
    q = deque([(i, j)])
    seen[j * n + i] = 1
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < n and not seen[b * n + a] and not blocked[b * n + a]:
                seen[b * n + a] = 1
                q.append((a, b))
    return seen, cell


def field_checks(zone, d, ok):
    """Campos do Ato V (GDD ato5-tributo-55-60 2.2 e 7.2; regras do `_check_places` e do `_check_world_layout`)."""
    bad = []
    for k in ("altar_hints", "boss_hint", "monster_hint", "landmark", "tribute_hint", "arrive_from_city_concordia", "spawners", "ground_hint"):
        if k not in d:
            bad.append("falta a chave %s" % k)
    if d.get("tribute") is not True:
        bad.append("tribute tem de ser true (D6: campos têm Tributo)")
    pl = d.get("places", [])
    cnt = {}
    for p in pl:
        cnt[p["type"]] = cnt.get(p["type"], 0) + 1
        dist = math.hypot(*p["pos"])
        if not 40.0 < dist < 112.0:
            bad.append("lugar %s a %.0f m do centro (40-112)" % (p["id"], dist))
        for q in pl:
            if q is not p and math.hypot(p["pos"][0] - q["pos"][0], p["pos"][1] - q["pos"][1]) <= 25.0:
                bad.append("lugar %s a menos de 25 m de %s" % (p["id"], q["id"]))
    for t in ("cabin", "camp", "shrine", "dungeon"):
        if cnt.get(t, 0) < 1:
            bad.append("falta lugar do tipo %s" % t)
    if cnt.get("cabin", 0) < 2:
        bad.append("menos de 2 cabanas (%d)" % cnt.get("cabin", 0))
    if len(d["hangouts"]) < 10:
        bad.append("hangouts: %d (mínimo 10)" % len(d["hangouts"]))
    # altares
    hints = d.get("altar_hints", [])
    if not 3 <= len(hints) <= 5:
        bad.append("altares: %d (3-5 por campo)" % len(hints))
    altar_id = d.get("monster_hint", {}).get("altar", "tribute_altar")
    crystal = d["crystal_hint"]["pos"] if isinstance(d.get("crystal_hint"), dict) else d.get("crystal_hint")
    safe = [("cristal", crystal)] + [(k, v) for k, v in d.items() if k.startswith("arrive_from_")]
    safe += [("frente de " + p["id"], p["arrive"]) for p in d.get("future_portals", [])] + [("npc " + k, v[:2]) for k, v in d["npcs"].items()]
    for h in hints:
        if not ok(h["pos"]):
            bad.append("%s fora do chão andável" % h["id"])
        if not any(sp["monster_id"] == altar_id and sp["pos"] == h["pos"] for sp in d["spawners"]):
            bad.append("%s sem spawner de %s no mesmo ponto" % (h["id"], altar_id))
        for name, q in safe:
            if q and math.hypot(h["pos"][0] - q[0], h["pos"][1] - q[1]) < 30.0:
                bad.append("%s a %.0f m de %s (mínimo 30: TRIBUTE_ALTAR_SAFE_R)" % (h["id"], math.hypot(h["pos"][0] - q[0], h["pos"][1] - q[1]), name))
    for sp in d["spawners"]:
        if "tribute_min" in sp and "monster_ids" in sp and sp["monster_ids"][0] != sp["monster_id"]:
            bad.append("spawner tribute_min: monster_id tem de ser o 1º de monster_ids (%s)" % sp["monster_id"])
        if math.hypot(*sp["pos"]) < d["town"]["radius"] + 12.0:
            bad.append("spawner %s a %.0f m do centro (dentro do hub + 12 m)" % (sp["monster_id"], math.hypot(*sp["pos"])))
    for b in d.get("boss_hint", []):
        for name, q in safe[:1] + [x for x in safe if x[0].startswith("arrive_from_")]:
            if q and math.hypot(b["pos"][0] - q[0], b["pos"][1] - q[1]) < 30.0 + b.get("arena_r", 0.0):
                bad.append("arena de %s a %.0f m de %s" % (b["id"], math.hypot(b["pos"][0] - q[0], b["pos"][1] - q[1]), name))
    # pontes: um tabuleiro por cruzamento estrada x rio, cruzando de frente (>= 60 graus)
    rivers = [w for w in d.get("water", []) if w.get("kind") == "river"]
    if rivers:
        def hit(a, b, c, e):
            den = (b[0] - a[0]) * (e[1] - c[1]) - (b[1] - a[1]) * (e[0] - c[0])
            if abs(den) < 1e-9:
                return None
            t = ((c[0] - a[0]) * (e[1] - c[1]) - (c[1] - a[1]) * (e[0] - c[0])) / den
            u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / den
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 else None
        cross = []
        for w in rivers:
            for r in d["roads"]:
                if r["kind"] != "road":
                    continue
                for i in range(len(w["pts"]) - 1):
                    for j in range(len(r["pts"]) - 1):
                        h = hit(w["pts"][i], w["pts"][i + 1], r["pts"][j], r["pts"][j + 1])
                        if h and all(math.hypot(h[0] - c[0][0], h[1] - c[0][1]) > 0.5 for c in cross):
                            rv = (w["pts"][i + 1][0] - w["pts"][i][0], w["pts"][i + 1][1] - w["pts"][i][1])
                            rd = (r["pts"][j + 1][0] - r["pts"][j][0], r["pts"][j + 1][1] - r["pts"][j][1])
                            cs = abs(rv[0] * rd[0] + rv[1] * rd[1]) / (math.hypot(*rv) * math.hypot(*rd))
                            cross.append((h, math.degrees(math.acos(min(1.0, cs)))))
        decks = d.get("bridges", [])
        print("pontes: %d tabuleiros, %d cruzamentos (ângulos %s)" % (len(decks), len(cross), [round(c[1]) for c in cross]))
        if len(decks) != len(cross) or not decks:
            bad.append("pontes: %d tabuleiros para %d cruzamentos" % (len(decks), len(cross)))
        for h, ang in cross:
            if ang < 60.0:
                bad.append("estrada cruza o rio em %s a %.0f graus (mínimo 60)" % ([round(h[0], 1), round(h[1], 1)], ang))
            if all(math.hypot(h[0] - b["pos"][0], h[1] - b["pos"][1]) > 2.0 for b in decks):
                bad.append("cruzamento em %s sem tabuleiro" % [round(h[0], 1), round(h[1], 1)])
    # mundo: par com a Concórdia (rumos opostos +-30, borda >= 60% do meio-lado, volta junto da chegada, act5_ready.ARRIVE)
    hub = load("city_concordia")
    out = next((p for p in hub["portals"] + hub.get("future_portals", []) if p["target_map"] == zone), None)
    back = next((p for p in d["portals"] if p["target_map"] == "city_concordia"), None)
    if out is None or back is None:
        bad.append("falta o par de passagens com city_concordia")
    else:
        bearing = lambda p: math.degrees(math.atan2(p[0], -p[1])) % 360.0
        gap = lambda a, b: abs((a - b + 180.0) % 360.0 - 180.0)
        arrive = d["arrive_from_city_concordia"]
        hub_arrive = out.get("arrive") or out.get("target_pos")
        back_to = out.get("arrive") or next(v for k, v in hub.items() if k == "arrive_from_" + zone)
        g1, g2 = gap(bearing(arrive), bearing(out["pos"]) + 180.0), gap(bearing(back_to), bearing(back["pos"]) + 180.0)
        print("mundo: a Concórdia sai pelo rumo %.0f, chega aqui pelo rumo %.0f (%.0f graus fora do oposto); a volta sai pelo rumo %.0f e chega lá pelo rumo %.0f (%.0f)" % (
            bearing(out["pos"]), bearing(arrive), g1, bearing(back["pos"]), bearing(back_to), g2))
        if g1 > 30.0 or g2 > 30.0:
            bad.append("par com a Concórdia fora do lado oposto (%.0f / %.0f graus; máx 30)" % (g1, g2))
        if list(back["target_pos"]) != list(back_to):
            bad.append("to_city_concordia.target_pos %s != chegada na Concórdia %s" % (back["target_pos"], back_to))
        half = d["size"][0] * 0.5
        for name, p in (("portal de volta", back["pos"]), ("chegada", arrive)):
            if math.hypot(*p) < half * 0.6:
                bad.append("%s a %.0f m do centro (borda = >= %.0f)" % (name, math.hypot(*p), half * 0.6))
        if math.hypot(arrive[0] - back["pos"][0], arrive[1] - back["pos"][1]) > 25.0:
            bad.append("chegada a mais de 25 m do portal de volta")
        import act5_ready
        if list(act5_ready.ARRIVE.get(zone, ())) != list(arrive):
            bad.append("act5_ready.ARRIVE[%s] %s != chegada %s" % (zone, act5_ready.ARRIVE.get(zone), arrive))
    for p in d.get("future_portals", []):
        if p["target_map"].startswith(("throne_", "field_", "city_")) and math.hypot(*p["pos"]) < d["size"][0] * 0.5 * 0.6:
            bad.append("passagem %s a %.0f m do centro (portal de zona fica na borda)" % (p["id"], math.hypot(*p["pos"])))
    return bad


def _hint_points(b):
    """Todos os pontos [x, z] de uma dica de chefe (listas de pontos e dicionários com `pos`)."""
    out = []
    for k, v in b.items():
        if k == "pos":
            continue
        if isinstance(v, dict) and "pos" in v:
            out.append((k, v["pos"]))
        elif isinstance(v, list) and v and isinstance(v[0], (int, float)) and len(v) == 2:
            out.append((k, v))
        elif isinstance(v, list) and v and isinstance(v[0], list):
            out += [("%s[%d]" % (k, i), q[:2]) for i, q in enumerate(v)]
    return out


def act5_wp6_checks(zone, d, ok, dungeon):
    """WP6 do Ato V: masmorras (dg_arena, dg_foundry), raide (throne_heart) e a Cidadela do Trono. GDD 2.2, 4.1, 7.2."""
    import act5_ready
    bad = []
    for k in ("boss_hint", "altar_hints", "monster_hint", "spawners"):
        if k not in d:
            bad.append("falta a chave %s" % k)
    if d.get("tribute") is not True:
        bad.append("tribute tem de ser true (D6)")
    bosses = d["boss_hint"] if isinstance(d.get("boss_hint"), list) else [d.get("boss_hint", {})]
    solids = [o for o in d["obstacles"] if o.get("solid", True) and o["kind"] not in ("water", "cliff")]
    for b in bosses:
        if not any(sp["monster_id"] == b["id"] and sp["pos"] == b["pos"] for sp in d["spawners"]):
            bad.append("chefe %s sem spawner no ponto da dica" % b["id"])
        cr = b.get("clear_r", b.get("arena_r", 0.0))
        for o in solids:
            dist = math.hypot(o["pos"][0] - b["pos"][0], o["pos"][1] - b["pos"][1]) - (max if o["kind"] in CIRCLE else min)(o["size"][0], o["size"][2]) * 0.5      # caixa: o lado comprido corre pela parede
            if dist < cr - 0.3:
                bad.append("colisor %s em %s dentro do raio livre de %s (%.1f < %.1f)" % (o["kind"], o["pos"], b["id"], dist, cr))
        for name, q in _hint_points(b):
            dist = math.hypot(q[0] - b["pos"][0], q[1] - b["pos"][1])
            if name.startswith(("heart", "throne", "tribune", "landmark")):
                continue
            if not ok(q):
                bad.append("%s.%s em %s: fora do chão andável" % (b["id"], name, q))
            if dist > b.get("arena_r", 1e9) + 0.5 and not name.startswith("entry"):
                bad.append("%s.%s a %.1f m do centro (arena_r %.1f)" % (b["id"], name, dist, b["arena_r"]))
    hints = d.get("altar_hints", [])
    lim = (1, 2) if zone.startswith("dg_") else ((0, 0) if dungeon else (3, 3))
    if not lim[0] <= len(hints) <= lim[1]:
        bad.append("altares: %d (esperado %d-%d: GDD 7.2)" % (len(hints), lim[0], lim[1]))
    crystal = d["crystal_hint"]["pos"] if isinstance(d.get("crystal_hint"), dict) else None
    safe = [("chegada", d["spawn"]), ("cristal", crystal)] + [(k, v) for k, v in d.items() if k.startswith("arrive_from_")]
    safe += [("frente de " + p["id"], p["arrive"]) for p in d.get("future_portals", [])] + [("npc " + k, v[:2]) for k, v in d["npcs"].items()]
    for h in hints:
        if not ok(h["pos"]):
            bad.append("%s fora do chão andável" % h["id"])
        if not any(sp["monster_id"] == "tribute_altar" and sp["pos"] == h["pos"] for sp in d["spawners"]):
            bad.append("%s sem spawner de tribute_altar no mesmo ponto" % h["id"])
        for name, q in safe:
            if q and math.hypot(h["pos"][0] - q[0], h["pos"][1] - q[1]) < 30.0:
                bad.append("%s a %.0f m de %s (mínimo 30)" % (h["id"], math.hypot(h["pos"][0] - q[0], h["pos"][1] - q[1]), name))
        for b in bosses:
            if math.hypot(h["pos"][0] - b["pos"][0], h["pos"][1] - b["pos"][1]) < b.get("arena_r", 0.0) + 8.0:
                bad.append("%s colado na arena de %s" % (h["id"], b["id"]))
    known = {"votive_blade", "votive_bearer", "ember_hound", "rubro_brute", "votive_molten", "votive_headsman"}
    live = 0
    for sp in d["spawners"]:
        ids = sp.get("monster_ids", [sp["monster_id"]])
        for mid in ids:
            fam = mid.rsplit("_", 1)[0]
            if not (mid == "tribute_altar" or mid.startswith(("boss_", "votive_echo_")) or (fam in known and mid.endswith(("_g1", "_g2")))):
                bad.append("spawner com id fora do WP3: %s" % mid)
            if mid.startswith("oath_"):
                bad.append("AC5-26: id com prefixo oath_ (%s)" % mid)
        if "tribute_min" not in sp:
            live += int(math.ceil(sp["count"] * 1.6 * 0.8)) if sp["count"] > 1 else 1
    cap = 70 if dungeon else 110
    print("vivos (x1,28, sem ondas do Tributo): %d [teto %d]" % (live, cap))
    if live > cap:
        bad.append("vivos %d > %d" % (live, cap))
    if list(act5_ready.ARRIVE.get(zone, ())) != list(d["spawn"]):
        bad.append("act5_ready.ARRIVE[%s] %s != chegada %s" % (zone, act5_ready.ARRIVE.get(zone), d["spawn"]))
    # par com o mapa de fora: a saída volta para a frente da passagem futura de lá
    parent = {"dg_arena": "field_ash", "dg_foundry": "field_forge", "throne_heart": "throne_citadel", "throne_citadel": "field_forge"}[zone]
    back = next((p for p in d["portals"] if p["target_map"] == parent), None)
    try:
        par = load(parent)
    except OSError:
        par = None
    if back is None:
        bad.append("falta a saída para %s" % parent)
    elif par is None:
        bad.append("sem o JSON de %s para conferir a volta" % parent)
    else:
        out = next((p for p in par["portals"] + par.get("future_portals", []) if p["target_map"] == zone), None)
        if out is None:
            bad.append("%s não tem passagem para %s" % (parent, zone))
        else:
            to = out.get("arrive") or par.get("arrive_from_" + zone)
            if [round(v, 2) for v in back["target_pos"]] != [round(v, 2) for v in to]:
                bad.append("saída %s.target_pos %s != frente da passagem em %s %s" % (back["id"], back["target_pos"], parent, to))
            if not dungeon:
                bearing = lambda p: math.degrees(math.atan2(p[0], -p[1])) % 360.0
                gap = lambda a, b: abs((a - b + 180.0) % 360.0 - 180.0)
                g1, g2 = gap(bearing(d["spawn"]), bearing(out["pos"]) + 180.0), gap(bearing(to), bearing(back["pos"]) + 180.0)
                print("mundo: %s sai pelo rumo %.0f, chega aqui pelo rumo %.0f (%.0f graus fora do oposto); a volta sai pelo rumo %.0f e chega lá pelo rumo %.0f (%.0f)" % (
                    parent, bearing(out["pos"]), bearing(d["spawn"]), g1, bearing(back["pos"]), bearing(to), g2))
                if g1 > 30.0 or g2 > 30.0:
                    bad.append("par com %s fora do lado oposto (%.0f / %.0f graus; máx 30)" % (parent, g1, g2))
                half = d["size"][0] * 0.5
                for name, p in (("portal de volta", back["pos"]), ("chegada", d["spawn"])):
                    if math.hypot(*p) < half * 0.6:
                        bad.append("%s a %.0f m do centro (borda = >= %.0f)" % (name, math.hypot(*p), half * 0.6))
    if zone == "throne_citadel":
        for k in ("town", "poi", "stage_tags", "crystal_hint", "landmark", "echo_hints", "terrace_hint", "ground_hint"):
            if k not in d:
                bad.append("falta a chave %s" % k)
        fp = next((p for p in d.get("future_portals", []) if p["target_map"] == "throne_heart"), None)
        if fp is None or fp.get("if") != "hx5_champion":
            bad.append("falta a passagem futura para throne_heart com `if hx5_champion`")
        if d.get("crystal_hint", {}).get("if") != "hx5_champion":
            bad.append("cristal da cidadela tem de ser `if hx5_champion` (S4)")
        if len(d["hangouts"]) < 10:
            bad.append("hangouts: %d (mínimo 10)" % len(d["hangouts"]))
        b = bosses[0]
        br = b.get("braziers", [])
        if len(br) != 4:
            bad.append("Braseiros da Aliança: %d (esperado 4)" % len(br))
        echoes = [sp for sp in d["spawners"] if sp["monster_id"].startswith("votive_echo_") and "tribute_min" not in sp]
        if len(echoes) < 4:
            bad.append("ecos fixos da Galeria: %d (mínimo 4)" % len(echoes))
        for sp in d["spawners"]:
            if math.hypot(sp["pos"][0] - d["town"]["center"][0], sp["pos"][1] - d["town"]["center"][1]) < d["town"]["radius"] + 12.0:
                bad.append("spawner %s dentro do Posto + 12 m" % sp["monster_id"])
            if sp["monster_id"].endswith("_g1"):
                bad.append("cidadela: tudo Ungido (%s)" % sp["monster_id"])
        for o in d["obstacles"]:                              # muros baixos perto do caminho (<= 3 m a menos de 6 m de estrada)
            if o["kind"] != "wall" or o["size"][1] <= 3.0:
                continue
            for r in d["roads"]:
                if r["kind"] == "road" and any(math.hypot(o["pos"][0] - q[0], o["pos"][1] - q[1]) < 6.0 for q in r["pts"]):
                    bad.append("muro de %.1f m colado na estrada em %s (máx 3)" % (o["size"][1], o["pos"]))
                    break
    return bad


def main(argv):
    zone = argv[0]
    d = load(zone)
    bad = []
    dungeon = zone.startswith("dg_") or zone == "throne_heart"
    wp6 = dungeon or zone == "throne_citadel"
    need = ("spawn", "town", "obstacles", "portals", "npcs", "hangouts", "roads", "places", "poi", "stage_tags", "future_portals", "crystal_hint")
    if dungeon:
        need = ("spawn", "obstacles", "portals", "npcs", "hangouts", "roads", "spawners", "boss_hint")
    for k in need:
        if k not in d:
            bad.append("falta a chave %s" % k)
    blocked, n, half = grid_of(d)
    seen, cell = flood(blocked, n, half, d["spawn"])

    def ok(p):
        i, j = cell(p)
        return 0 <= i < n and 0 <= j < n and bool(seen[j * n + i])

    def near_ok(p, r=1.5):                  # NPC/prop encostado: vale um ponto alcançável a até r
        return ok(p) or any(ok((p[0] + math.cos(t) * r, p[1] + math.sin(t) * r)) for t in [k * math.pi / 4 for k in range(8)])

    pts = [("spawn", d["spawn"])]
    pts += [("npc " + k, v[:2]) for k, v in d["npcs"].items()]
    pts += [("hangout %d" % i, h) for i, h in enumerate(d["hangouts"])]
    pts += [("poi " + k, v) for k, v in d.get("poi", {}).items()]
    pts += [("portal " + p["id"], p["pos"]) for p in d["portals"]]
    for p in d.get("future_portals", []):
        pts += [("future " + p["id"], p["pos"]), ("future arrive " + p["id"], p["arrive"])]
    for r in d.get("raids", []):
        pts += [("raid from " + r["side"], r["from"]), ("raid target " + r["side"], r["target"])] + [("raid route " + r["side"], q) for q in r["route"]]
    for lv in d.get("living_hint", []):
        pts += [("living %s #%d" % (lv["id"], i), q[:2]) for i, q in enumerate(lv["route"])]
    for g in d.get("gather_hint", []):
        pts.append(("gather " + g["item"], g["pos"]))
    for k in ("crystal_hint", "trainer_hint", "intendant_hint", "auction_hint"):
        if k in d:
            pts.append((k, d[k]["pos"] if isinstance(d[k], dict) else d[k]))
    field = zone.startswith("field_")
    for i, sp in enumerate(d.get("spawners", [])):
        pts.append(("spawner %d %s" % (i, sp["monster_id"]), sp["pos"]))
        pts += [("spawner route %d" % i, q) for q in sp.get("route", [])]
    for b in (d.get("boss_hint", []) if isinstance(d.get("boss_hint", []), list) else [d["boss_hint"]]):
        pts.append(("boss " + b["id"], b["pos"]))
    if "landmark" in d and "reach" in d["landmark"]:
        pts.append(("landmark reach", d["landmark"]["reach"]))
    for e in d.get("echo_hints", []):
        pts.append(("spawner eco " + e["id"], e["pos"]))
    strict = ("spawn", "hangout", "portal", "future", "raid", "living", "crystal", "spawner", "boss", "landmark")
    for name, p in pts:
        good = ok(p) if name.startswith(strict) else near_ok(p, 6.0 if name.startswith("poi") else 1.5)      # POI = centro de peça grande
        if not good:
            bad.append("%s em %s: fora do chão andável a partir do spawn" % (name, [round(p[0], 1), round(p[1], 1)]))
    # lugares: os 3 tipos de cidade, cada um com NPC que existe
    types = sorted(p["type"] for p in d.get("places", []))
    if wp6:
        bad += act5_wp6_checks(zone, d, ok, dungeon)
    if not field and not wp6 and types != ["cabin", "camp", "shrine"]:
        bad.append("places: tipos %s (esperado cabin, camp, shrine: regra de cidade)" % types)
    if field:
        bad += field_checks(zone, d, ok)
    for p in d.get("places", []):
        if p["type"] == "dungeon":
            continue
        if p.get("npc") not in d["npcs"]:
            bad.append("place %s: npc %s não existe" % (p["id"], p.get("npc")))
    for nid in d.get("stage_npcs", {}):
        if nid not in d["npcs"]:
            bad.append("stage_npcs: %s não existe em npcs" % nid)
    if zone == "city_concordia":
        if d.get("spawners"):
            bad.append("AC5-09: o hub não pode ter spawner (%d)" % len(d["spawners"]))
        if len(d["hangouts"]) < 10:
            bad.append("hangouts: %d (mínimo 10)" % len(d["hangouts"]))
        ids = {p["id"]: p for p in d["portals"] + d.get("future_portals", [])}
        for pid in ("to_city_semeadura", "to_field_ash", "to_field_forge"):
            if pid not in ids:
                bad.append("falta a passagem %s" % pid)
        # _check_world_layout: borda do vale (>= 60% do meio-lado) e rumo da chegada x oposto da saída de Semeadura (+-30)
        sem = load("city_semeadura")
        out = next((p for p in sem["portals"] + sem.get("future_portals", []) if p["target_map"] == zone), None)
        if out is None:
            bad.append("city_semeadura não tem passagem para %s" % zone)
        else:
            bearing = lambda p: math.degrees(math.atan2(p[0], -p[1])) % 360.0
            gap = lambda a, b: abs((a - b + 180.0) % 360.0 - 180.0)
            arrive = d["arrive_from_city_semeadura"]
            g = gap(bearing(arrive), bearing(out["pos"]) + 180.0)
            print("mundo: Semeadura sai pelo rumo %.0f, chega aqui pelo rumo %.0f (%.0f graus fora do oposto; máx 30)" % (bearing(out["pos"]), bearing(arrive), g))
            if g > 30.0:
                bad.append("chegada de Semeadura fora do lado oposto (%.0f graus)" % g)
            back = ids["to_city_semeadura"]
            g2 = gap(bearing(sem["arrive_from_city_concordia"]), bearing(back["pos"]) + 180.0)
            print("mundo: a volta sai pelo rumo %.0f, chega em Semeadura pelo rumo %.0f (%.0f graus fora do oposto)" % (bearing(back["pos"]), bearing(sem["arrive_from_city_concordia"]), g2))
            if g2 > 30.0:
                bad.append("volta a Semeadura fora do lado oposto (%.0f graus)" % g2)
            if list(back["target_pos"]) != list(sem["arrive_from_city_concordia"]):
                bad.append("to_city_semeadura.target_pos %s != chegada em Semeadura %s" % (back["target_pos"], sem["arrive_from_city_concordia"]))
            for name, p, hs in (("portal de volta", back["pos"], d["size"][0] * 0.5), ("chegada", arrive, d["size"][0] * 0.5),
                                ("saída de Semeadura", out["pos"], sem["size"][0] * 0.5), ("chegada em Semeadura", sem["arrive_from_city_concordia"], sem["size"][0] * 0.5)):
                if math.hypot(*p) < hs * 0.6:
                    bad.append("%s a %.0f m do centro (borda = >= %.0f)" % (name, math.hypot(*p), hs * 0.6))
            if math.hypot(arrive[0] - back["pos"][0], arrive[1] - back["pos"][1]) > 25.0:
                bad.append("chegada a mais de 25 m do portal de volta")
            import act5_ready
            if list(act5_ready.ARRIVE[zone]) != list(arrive):
                bad.append("act5_ready.ARRIVE[%s] %s != chegada %s" % (zone, act5_ready.ARRIVE[zone], arrive))
    # AC5-24 no JSON: cor de obstáculo visível com vermelho saturado (o resto das cores é do build: RED_CONFLICT no log)
    for o in d["obstacles"]:
        c = o.get("color")
        if c:
            h, s, _v = colorsys.rgb_to_hsv(*c[:3])
            if (h * 360.0 >= 345.0 or h * 360.0 <= 15.0) and s > 0.6:
                bad.append("cor vermelha saturada em %s %s" % (o["kind"], c))
    walk = sum(1 for k in range(n * n) if seen[k])
    print("%s: %d obstáculos (%d sólidos), %d NPCs, %d hangouts, %d estradas, chão alcançável %.0f m2" % (
        zone, len(d["obstacles"]), sum(1 for o in d["obstacles"] if o.get("solid", True)), len(d["npcs"]), len(d["hangouts"]), len(d["roads"]), walk * STEP * STEP))
    out_png = next((a.split("=", 1)[1] for a in argv if a.startswith("--map=")), None)
    if out_png:
        try:
            import struct
            import zlib
            rows = []
            for j in range(n):
                row = bytearray([0])
                for i in range(n):
                    row.append(40 if blocked[j * n + i] else (200 if seen[j * n + i] else 110))
                rows.append(bytes(row))
            raw = zlib.compress(b"".join(rows))
            chunk = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
            with open(out_png, "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 0, 0, 0, 0)) + chunk(b"IDAT", raw) + chunk(b"IEND", b""))
            print("mapa de colisão:", out_png)
        except Exception as e:      # só diagnóstico
            print("sem mapa:", e)
    for b in bad:
        print("ZONE_CHECK_FAIL %s: %s" % (zone, b))
    print("ZONE_CHECK %s %s" % (zone, "ok" if not bad else "%d falhas" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main(sys.argv[1:]))
