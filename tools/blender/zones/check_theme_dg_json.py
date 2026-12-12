"""Confere data/zones/<masmorra temática>.json (build_theme_dg.py; GDD design/gdd/masmorras-tematicas.md §11) sem Blender nem Godot:

    python tools/blender/zones/check_theme_dg_json.py [ids]        ->  TDG_CHECK <id> ok | FALHA

Contagens (14 salões, 16-20 bandos, 3 patrulhas com rota, 6 slots de chefe), spawners usados uma vez, tudo alcançável a pé
desde a chegada (salões, bandos, pontos de patrulha, chefes, portal, eco, objeto secreto, evento, pontos de `boss_hint`),
arena livre de colisor, vão das portas, e o que cada porta fechada isola: atalho = nada; Selo = galeria..final; porta
secreta = só a sala secreta; tudo fechado = as três alas ainda abertas. `DG60_JSON_DIR=<pasta>` lê de outra pasta (`--dump`).
"""
import math
import sys

import check_rift_json as cr

IDS = ["dg_frost_abbey", "dg_ghost_ship", "dg_veiled_library", "dg_drowned_temple", "dg_dwarf_deep"]
SLOTS = ["west", "east", "north", "hall", "final", "secret"]
PACK_GAP = 14.0
BEHIND_SEAL = {"galeria", "salao", "antessala", "final"}


def _door(ch):
    x, z, rot, w = ch
    return ("b", x, z, w * 0.5 + 2.5, 0.7, math.radians(rot))


def _pts(v):
    """Pontos [x, z] dentro de um valor de hint/evento (listas de pontos; faixas [x0, z0, x1, z1] dão as duas pontas)."""
    out = []
    if isinstance(v, list) and v and isinstance(v[0], list):
        for q in v:
            if len(q) == 2:
                out.append(q)
            elif len(q) == 4:                                   # faixa: as pontas encostam na parede; confere a 15% e 85%
                out += [[q[0] + (q[2] - q[0]) * t, q[1] + (q[3] - q[1]) * t] for t in (0.15, 0.5, 0.85)]
    return out


def check(did):
    d = cr.load(did)
    dg, th, hints = d["dungeon"], d["theme_dg"], d["boss_hint"]
    err = []
    bad = lambda cond, msg: err.append(msg) if cond else None
    halls = dg["halls"]
    short = th["short"]
    bad(d["size"][0] != 300, "tamanho %s" % d["size"])
    bad(len(halls) != 14, "salões %d" % len(halls))
    packs = dg["packs"]
    bad(not 16 <= len(packs) <= 20, "bandos %d" % len(packs))
    pat = [p for p in packs if p["patrol"]]
    bad(len(pat) != 3 or any(len(p.get("route", ())) < 2 for p in pat), "patrulhas %d" % len(pat))
    bad(sorted({b["slot"] for b in dg["bosses"]}) != sorted(SLOTS), "slots de chefe")
    bad(sorted(h["slot"] for h in hints) != sorted(SLOTS), "boss_hint por slot")
    used = [i for p in packs for i in p["spawners"]] + [b["spawner"] for b in dg["bosses"]]
    bad(len(used) != len(set(used)) or sorted(used) != list(range(len(d["spawners"]))), "spawners usados %d de %d" % (len(set(used)), len(d["spawners"])))
    for p in packs:
        sp = [d["spawners"][i] for i in p["spawners"]]
        n = sum(s["count"] for s in sp)
        bad(not 3 <= n <= 6, "%s tamanho %d" % (p["id"], n))
        bad(any(s["radius"] > 3.01 or s["respawn"] < 9999 for s in sp), "%s raio/respawn" % p["id"])
        bad(any(not s["monster_id"].startswith("tdg_%s_" % short) for s in sp), "%s id" % p["id"])
        bad(p["notable"] != (p["order"] >= 5), "%s notável" % p["id"])
    for b in dg["bosses"]:
        s = d["spawners"][b["spawner"]]
        bad(s["monster_id"] != b["id"] or s["count"] != 1 or not b["id"].startswith("tdg_%s_%s" % (short, b["slot"])), "chefe %s" % b["id"])
    enc = {}
    for b in dg["bosses"]:
        enc.setdefault(b["slot"], []).append(b)
    for i, p in enumerate(packs):
        for q in packs[i + 1:]:
            bad(math.dist(p["pos"], q["pos"]) < PACK_GAP, "bandos colados %s %s %.1f" % (p["id"], q["id"], math.dist(p["pos"], q["pos"])))
        for b in dg["bosses"]:
            bad(math.dist(p["pos"], b["pos"]) < PACK_GAP, "bando %s colado no chefe %s" % (p["id"], b["id"]))
    # contrato §11
    for k in ("wings", "seal", "hall", "final", "secret", "event", "shortcuts", "arrive", "exit", "echo_npc"):
        bad(k not in th, "theme_dg sem %s" % k)
    for w in ("west", "east", "north"):
        bad(th["wings"][w]["hall"] not in halls or not th["wings"][w]["boss"], "ala %s" % w)
    bad(len(th["shortcuts"]) != 3, "atalhos")
    gates = {g["id"]: g for g in dg["gates"]}
    bad(sorted(g["kind"] for g in dg["gates"]) != ["seal", "secret", "shortcut", "shortcut", "shortcut"], "portas")
    bad(th["seal"]["gate"] not in gates or th["secret"]["gate"] not in gates, "porta do selo/secreta")
    # alcance
    base = cr.colliders(d)
    start = d["spawn"]
    g, n, half = cr.grid(d, base)
    idx = lambda v: int(round((v + half) / cr.STEP))
    at = lambda seen, p: seen[idx(p[1]) * n + idx(p[0])]
    seen = cr.flood(g, n, half, start)
    def near(sn, p, r=2.5):                                     # ponto de peça na parede (sino, estante, canhão): chega-se a r m dele
        k = int(r / cr.STEP)
        i0, j0 = idx(p[0]), idx(p[1])
        return any(sn[j * n + i] for i in range(i0 - k, i0 + k + 1) for j in range(j0 - k, j0 + k + 1)
                   if 0 <= i < n and 0 <= j < n and (i - i0) ** 2 + (j - j0) ** 2 <= k * k)
    STRICT = ("spots", "council", "route")                      # onde nasce/anda monstro: o ponto exato tem de estar livre
    want = [("salão " + k, h[:2]) for k, h in halls.items() if h[3] != "entry"]
    for p in packs:
        want.append(("bando " + p["id"], p["pos"]))
        want += [("rota " + p["id"], q) for q in p.get("route", ())]
    want += [("chefe " + b["id"], b["pos"]) for b in dg["bosses"]]
    want += [("portal", d["portals"][0]["pos"]), ("eco", th["echo_npc"][:2])]
    for k, v in th["event"].items():
        want += [("evento." + k, q) for q in _pts(v)]
    for h in hints:
        for k, v in h.items():
            want += [("%s.%s" % (h["id"], k), q) for q in _pts(v)]
    for name, p in want:
        strict = "." not in name or name.rsplit(".", 1)[1] in STRICT
        bad(not (at(seen, p) if strict else near(seen, p)), "inalcançável: %s %s" % (name, p))
    bad(not near(seen, th["secret"]["object"], 1.5), "objeto secreto fora de alcance")
    bad(math.dist(d["portals"][0]["pos"], start) > 6.0, "portal longe da chegada")
    for h in hints:                                             # arena livre
        x, z, r = h["pos"][0], h["pos"][1], h["clear_r"]
        k = 0
        for i in range(idx(x - r), idx(x + r) + 1):
            for j in range(idx(z - r), idx(z + r) + 1):
                if (i * cr.STEP - half - x) ** 2 + (j * cr.STEP - half - z) ** 2 <= (r - 0.5) ** 2 and g[j * n + i]:
                    k += 1
        bad(k > 0, "arena %s com colisor (%d casas)" % (h["id"], k))
    for gt in dg["gates"]:                                      # vão livre da porta
        x, z, rot, w = gt["choke"]
        ux, uz = math.cos(math.radians(rot)), -math.sin(math.radians(rot))
        free = 0
        for s in (-1, 1):
            t = 0.0
            while t < 8.0 and not g[idx(z + uz * s * t) * n + idx(x + ux * s * t)]:
                t += 0.25
            free += t
        free += 2 * cr.AGENT - 0.25
        bad(not 3.6 <= free <= 8.0, "vão de %s = %.1f m" % (gt["id"], free))
    def reach(closed):
        gg, nn, hh = cr.grid(d, base + [_door(gates[k]["choke"]) for k in closed])
        s = cr.flood(gg, nn, hh, start)
        return {k for k, h in halls.items() if at(s, h[:2] if h[3] != "entry" else start)}
    every = set(halls)
    for k, gt in gates.items():
        got = every - reach([k])
        exp = set() if gt["kind"] == "shortcut" else (BEHIND_SEAL if gt["kind"] == "seal" else {th["secret"]["room"]})
        bad(got != exp, "porta %s fechada isola %s (esperado %s)" % (k, sorted(got), sorted(exp)))
    got = every - reach(list(gates))
    bad(got != BEHIND_SEAL | {th["secret"]["room"]}, "tudo fechado isola %s" % sorted(got))
    print("TDG_CHECK %s %s  bandos=%d monstros=%d caminho2alas=%.0fm direto=%.0fm alas=%s" % (
        did, "ok" if not err else "FALHA", len(packs), sum(s["count"] for s in d["spawners"]), dg["path_len_main_m"], dg["path_len_direct_m"], dg["wing_len_m"]))
    for e in err[:30]:
        print("   - " + e)
    return not err


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or IDS
    sys.exit(0 if all([check(i) for i in ids]) else 1)
