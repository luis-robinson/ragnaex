"""Confere, sem Godot nem bpy, o JSON de uma zona que ainda não está no MapsCatalog (usado no WP2 do Ato V):
tudo o que a integração precisa existe e é alcançável a pé a partir do `spawn`.

    python tools/blender/zones/check_zone_json.py city_concordia [--map=<png>]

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


def main(argv):
    zone = argv[0]
    d = load(zone)
    bad = []
    need = ("spawn", "town", "obstacles", "portals", "npcs", "hangouts", "roads", "places", "poi", "stage_tags", "future_portals", "crystal_hint")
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
            pts.append((k, d[k]))
    strict = ("spawn", "hangout", "portal", "future", "raid", "living", "crystal")
    for name, p in pts:
        good = ok(p) if name.startswith(strict) else near_ok(p, 6.0 if name.startswith("poi") else 1.5)      # POI = centro de peça grande
        if not good:
            bad.append("%s em %s: fora do chão andável a partir do spawn" % (name, [round(p[0], 1), round(p[1], 1)]))
    # lugares: os 3 tipos de cidade, cada um com NPC que existe
    types = sorted(p["type"] for p in d.get("places", []))
    if types != ["cabin", "camp", "shrine"]:
        bad.append("places: tipos %s (esperado cabin, camp, shrine: regra de cidade)" % types)
    for p in d.get("places", []):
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
