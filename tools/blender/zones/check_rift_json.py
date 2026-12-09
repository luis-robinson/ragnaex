"""Confere o JSON de uma Fenda (build_rifts.py) sem Blender nem Godot: `python tools/blender/zones/check_rift_json.py [ids...]`.

Monta a colisão como o MapGeometry (círculo para hill/pillar/rock..., caixa girada para o resto, lago = círculo), anda
numa grade de 0,5 m a partir de `rift.entry` (boneco de 0,4 m de raio) e imprime `RIFT_CHECK <id> ok|FALHA`:
  * selo aberto: todo salão, todo pouso de objeto, o eco e todo spawner alcançáveis a pé;
  * selo fechado (caixa [largura + 1, 1,6] em `rift.seal`): o salão do Guardião fica isolado e o resto continua ligado;
  * largura livre do vão do selo entre 4 e 6 m;
  * nenhum colisor dentro do raio livre (`clear_r` do boss_hint) dos dois chefes;
  * >= 8 pousos de objeto, todos em salão do meio.

Fenda refeita em masmorra grande (build_dg60.py: o JSON tem também o bloco `"dungeon"`): o selo fechado conta junto com as
portas dos atalhos fechadas (`dungeon.shortcuts[i].choke`), e o que tem de ficar isolado é tudo que o grafo de corredores
põe atrás do selo (ala D, chefe 4, antessala e o Guardião), não só o salão do Guardião; nenhum pouso de objeto atrás do selo.
`DG60_JSON_DIR=<pasta>` lê o JSON de outra pasta (o `--dump` do build_dg60).
"""
import json
import math
import os
import sys
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CIRCLE = {"tree", "rock", "pillar", "well", "fountain", "lamp", "statue", "pine", "dead_tree", "stump", "hill"}
STEP, AGENT = 0.5, 0.4
IDS = ["rift_velthar", "rift_kharzun", "rift_lumeria", "rift_hive", "rift_votive"]


def load(rid):
    base = os.environ.get("DG60_JSON_DIR") or os.path.join(ROOT, "data", "zones")
    return json.load(open(os.path.join(base, rid + ".json"), encoding="utf-8"))


def behind_seal(dg):
    """Masmorra grande: salões que o grafo de corredores deixa fora do alcance da entrada com o selo e os atalhos fechados."""
    cut = {frozenset(dg["seal"]["edge"])} | {frozenset((s["from"], s["to"])) for s in dg["shortcuts"]}
    adj = {}
    for a, b in dg["edges"]:
        if frozenset((a, b)) not in cut:
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
    start = next(n for n, h in dg["halls"].items() if h[3] == "entry")
    seen, todo = {start}, [start]
    while todo:
        for o in adj.get(todo.pop(), ()):
            if o not in seen:
                seen.add(o)
                todo.append(o)
    return set(dg["halls"]) - seen


def colliders(d, extra=()):
    out = []
    for o in d["obstacles"]:
        if not o.get("solid", True) or o["kind"] == "water":
            continue
        x, z = o["pos"]
        sx, _, sz = o["size"]
        if o["kind"] in CIRCLE:
            out.append(("c", x, z, max(sx, sz) * 0.5))
        else:
            out.append(("b", x, z, sx * 0.5, sz * 0.5, math.radians(o.get("rot", 0.0))))
    for w in d.get("water", []):
        if w.get("kind") == "lake":
            out.append(("c", w["pos"][0], w["pos"][1], w["r"] - 0.5))
    out.extend(extra)
    return out


def grid(d, cols):
    half = d["size"][0] * 0.5
    n = int(2 * half / STEP) + 1
    g = bytearray(n * n)                    # 1 = bloqueado
    idx = lambda v: int(round((v + half) / STEP))
    for c in cols:
        if c[0] == "c":
            _, x, z, r = c
            r += AGENT
            for i in range(max(0, idx(x - r)), min(n, idx(x + r) + 1)):
                for j in range(max(0, idx(z - r)), min(n, idx(z + r) + 1)):
                    if (i * STEP - half - x) ** 2 + (j * STEP - half - z) ** 2 <= r * r:
                        g[j * n + i] = 1
        else:
            _, x, z, hx, hz, rot = c
            ux, uz = math.cos(rot), -math.sin(rot)          # eixo x local no jogo (zone_lib.along)
            reach = math.hypot(hx, hz) + AGENT
            for i in range(max(0, idx(x - reach)), min(n, idx(x + reach) + 1)):
                for j in range(max(0, idx(z - reach)), min(n, idx(z + reach) + 1)):
                    dx, dz = i * STEP - half - x, j * STEP - half - z
                    if abs(dx * ux + dz * uz) <= hx + AGENT and abs(-dx * uz + dz * ux) <= hz + AGENT:
                        g[j * n + i] = 1
    return g, n, half


def flood(g, n, half, start):
    idx = lambda v: int(round((v + half) / STEP))
    seen = bytearray(n * n)
    s = idx(start[1]) * n + idx(start[0])
    if g[s]:
        return seen
    seen[s] = 1
    q = deque([s])
    while q:
        c = q.popleft()
        i, j = c % n, c // n
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < n:
                k = b * n + a
                if not g[k] and not seen[k]:
                    seen[k] = 1
                    q.append(k)
    return seen


def check(rid):
    d = load(rid)
    r = d["rift"]
    dg = d.get("dungeon")
    bad = []
    half = d["size"][0] * 0.5
    idx = lambda v: int(round((v + half) / STEP))
    at = lambda seen, n, p: seen[idx(p[1]) * n + idx(p[0])]
    g, n, _ = grid(d, colliders(d))
    seen = flood(g, n, half, r["entry"])
    for name, hall in r["halls"].items():
        if not at(seen, n, hall):
            bad.append("salao %s fora de alcance" % name)
    for q in r["objects"]:
        if not at(seen, n, q):
            bad.append("pouso %s fora de alcance" % q)
    if not at(seen, n, r["echo_npc"]):
        bad.append("eco fora de alcance")
    for s in d["spawners"]:
        if not at(seen, n, s["pos"]):
            bad.append("spawner %s %s fora de alcance" % (s["monster_id"], s["pos"]))
    for p in d["portals"]:
        if not at(seen, n, p["pos"]):
            bad.append("portal %s fora de alcance" % p["id"])
    sx, sz, sw, srot = r["seal"]
    door = ("b", sx, sz, (sw + 1.0) * 0.5, 0.8, math.radians(srot))
    doors = [door]
    behind = {k for k, v in r["halls"].items() if v[3] == "guardian"}
    if dg:                                           # masmorra grande: atalhos fechados junto, isolado = atrás do selo no grafo
        doors += [("b", c[0], c[1], (c[3] + 1.0) * 0.5, 0.8, math.radians(c[2])) for c in (s["choke"] for s in dg["shortcuts"])]
        behind = behind_seal(dg)
    g2, _, _ = grid(d, colliders(d, doors))
    seen2 = flood(g2, n, half, r["entry"])
    if at(seen2, n, r["guardian_hall"]):
        bad.append("selo fechado NAO isola o Guardiao")
    for name, hall in r["halls"].items():
        if name in behind and at(seen2, n, hall) and hall[3] != "guardian":
            bad.append("selo fechado NAO isola o salao %s" % name)
        if name not in behind and not at(seen2, n, hall):
            bad.append("selo fechado isola o salao %s" % name)
    if dg and set(r["object_halls"]) & behind:
        bad.append("pouso de objeto atras do selo: %s" % sorted(set(r["object_halls"]) & behind))
    ux, uz = math.cos(math.radians(srot)), -math.sin(math.radians(srot))
    width = 0.0
    for sgn in (-1, 1):                              # largura livre do vão (sem o raio do boneco)
        t = 0.0
        while t < 12.0 and not any(
                (c[0] == "c" and (sx + ux * t * sgn - c[1]) ** 2 + (sz + uz * t * sgn - c[2]) ** 2 <= c[3] ** 2) or
                (c[0] == "b" and abs((sx + ux * t * sgn - c[1]) * math.cos(c[5]) - (sz + uz * t * sgn - c[2]) * math.sin(c[5])) <= c[3] and
                 abs((sx + ux * t * sgn - c[1]) * math.sin(c[5]) + (sz + uz * t * sgn - c[2]) * math.cos(c[5])) <= c[4])
                for c in colliders(d)):
            t += 0.05
        width += t
    if not 4.0 <= width <= 6.0:
        bad.append("vao do selo com %.2f m" % width)
    for b in d.get("boss_hint", []):
        x, z = b["pos"]
        for c in colliders(d):
            reach = c[3] if c[0] == "c" else math.hypot(c[3], c[4])
            if math.hypot(c[1] - x, c[2] - z) - reach < b["clear_r"] - 0.05:
                bad.append("colisor em %.1f, %.1f dentro do raio livre de %s" % (c[1], c[2], b["id"]))
                break
    mids = {k for k, v in r["halls"].items() if v[3] == "mid"}
    if len(r["objects"]) < 8 or not set(r["object_halls"]) <= mids:
        bad.append("pousos de objeto: %d em %s" % (len(r["objects"]), sorted(set(r["object_halls"]))))
    mobs = {}
    for s in d["spawners"]:
        mobs[s["monster_id"]] = mobs.get(s["monster_id"], 0) + s["count"]
    print("RIFT_CHECK %s %s vao=%.2f objetos=%d colisores=%d spawners=%d (%s)" % (
        rid, "ok" if not bad else "FALHA", width, len(r["objects"]), len(d["obstacles"]), len(d["spawners"]),
        ", ".join("%s x%d" % kv for kv in sorted(mobs.items()))))
    for b in bad:
        print("  -", b)
    return not bad


if __name__ == "__main__":
    ids = sys.argv[1:] or IDS
    sys.exit(0 if all([check(i) for i in ids]) else 1)
