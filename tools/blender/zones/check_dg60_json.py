"""Confere o JSON de uma masmorra grande do 60 (build_dg60.py) sem Blender nem Godot:
`python tools/blender/zones/check_dg60_json.py [ids...]`. Imprime os números e `DG60_CHECK <id> ok|FALHA`:

  * contagens: 18-22 salões, 22-26 bandos, 5 chefes, 2 atalhos; todo índice de spawner válido e usado uma vez só;
  * bando: 1-2 spawners no mesmo ponto, 3-5 monstros, raio <= 3 m; notável do 5º em diante; sem renascer;
  * >= 14 m entre as bordas de dois bandos quaisquer (e bando x chefe);
  * rota: começa na entrada, acaba no final, dois salões seguidos têm corredor, os chefes saem na ordem (2 e 3 livres),
    os bandos na ordem em que a rota passa;
  * selo: vão livre de 4-6 m; fechado (com os atalhos fechados) isola a ala D, o chefe 4 e o final;
  * colisão (a do MapGeometry, via check_rift_json): tudo alcançável a pé da entrada; com TODOS os corredores fechados
    no `choke`, nenhum salão alcança outro (as alas só se ligam pelos corredores: a rocha sela).

Masmorra de verdade (M1: JSON com o bloco `"rift"`, ex. `rift_votive`), além do de cima:
  * caminho por uma ala entre 600 e 700 m; nenhum corredor a < 10 m de bando alheio (na de laboratório só informa);
  * `shortcuts[i].choke` = [x, z, rot, width]: vão livre de 5-7 m; cada porta fechada sozinha (caixa [width + 1, 1,6]) não
    isola nada; selo + atalhos fechados isolam exatamente o que o grafo põe atrás do selo;
  * `event`: salão de papel `event`, 2 portas (entrada e saída, nos corredores do salão, vão de 5-7 m), 6-8 pousos dentro
    do salão, alcançáveis, a >= 6 m um do outro e fora das bocas, >= 4 braseiros; as duas portas fechadas isolam o salão
    e tudo que vem depois (o que o grafo diz);
  * `bosses`: `fork` só nos chefes 2 e 3; o bloco `rift` aponta o mesmo selo, o salão do 1º chefe e do Guardião, portal
    `rift_exit` a 5 m do `spawn`, nenhum pouso de objeto atrás do selo; um `boss_hint` por chefe, na ordem.
`DG60_JSON_DIR=<pasta>` lê o JSON de outra pasta (o `--dump` do build_dg60).

Ala de raide (R1 M5 `rift_heart*`; R2/R3 M6 `hive_heart*`/`throne_heart*`: tabela `RAIDS`): entra sozinha quando o JSON tem o bloco de ala (`raid_wing`, ou
`raid` com `wing` e sem as chaves de rota de investida: o `MapsCatalog.wing_block`), quando o id está em `R1_WINGS`, ou com `--wing` (força o modo ala; o número da
ala sai do bloco ou da posição em `R1_WINGS`). Imprime `DG60_WING ...` e `DG60_CHECK <id> ok|FALHA` e confere o que a sim lê:
  * ordem: o mapa é a ala N de `R1_WINGS`; `prev`/`next` do bloco batem com a ordem; `arrive` = `spawn` (±0,5 m);
  * `boss_hint` (+ `boss_hint_<chefe>`) achatado como `MapsCatalog.boss_points_all` tem os pontos de `WING_POINTS[N]`
    (ala 1 `council` 3; ala 2 `kennels` 4 e `boss_mirror_bride:islands` 5; ala 3 `vess_retreat` 1, `buds` 4,
    `boss_vessaline:islands` 4, `pedestals` 4); ala 3: o Eco em (0, -17,5) ±0,5 (boss_hint e spawner) e os 4 pedestais de hoje;
  * lixo = spawners que não são `boss_*`, juntos pelo ponto: 8-12 bandos de 3-5, >= 14 m entre as bordas (como na masmorra);
  * portais: o da frente `to_<próxima>` (a sim troca o id por `wing_<próxima>`, que tem de estar em `PORTAL_GATES`) e a saída
    (ala 1: `rift_garden`; ala 2+: a ala anterior ou o `rift_garden`); os pontos de `portals` do bloco batem com os do JSON;
  * tudo dentro do mapa e alcançável a pé do `spawn` (colisão do check_rift_json; obstáculos com `mark` ficam de fora = chão inicial):
    spawn, `arrive_back`, bandos, chefes, portais e todo ponto exigido.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_rift_json as cr

ROOT = cr.ROOT
# monstros de bando e notáveis por masmorra (M3: cada uma com os do seu ato). Masmorra fora daqui: qualquer id do monsters_catalog
# e notável = spawner de 1 num bando de 2 spawners (o líder sozinho).
MOBS = {
    "rift_votive": {"votive_blade_g2", "ember_hound_g2", "votive_molten_g2", "rubro_brute_g2", "votive_headsman_g2", "votive_bearer_g2"},
    "rift_kharzun": {"orc_warrior", "orc_archer", "orc_crossbow", "orc_fire_archer", "troll_brute", "troll_thrower", "clan_guard",
                     "lava_salamander", "dire_wolf", "dire_wolf_rider", "wolf_raider", "goblin_assassin",
                     "orc_warlord", "basalt_golem", "goblin_slayer"},
}
NOTABLES = {
    "rift_votive": {"votive_bearer_g2", "votive_headsman_g2"},
    "rift_kharzun": {"orc_warlord", "basalt_golem", "goblin_slayer"},
}


def _catalog_ids():
    import re
    with open(os.path.join(ROOT, "data", "catalog", "monsters_catalog.gd"), encoding="utf-8") as f:
        return set(re.findall(r'"([a-z0-9_]+)"', f.read()))


def _mob_ok(did, mid):
    return mid in MOBS[did] if did in MOBS else (mid in _CAT and not mid.startswith("boss_"))


def _notable(did, sp, idx, i):
    if did in NOTABLES:
        return sp[i]["monster_id"] in NOTABLES[did] and sp[i]["count"] == 1
    return len(idx) == 2 and sp[i]["count"] == 1
PACK_GAP = 14.0
PLUG_HALF = 11.0          # meia largura da caixa que fecha um corredor no teste de vazamento (boca de salões colados é larga)


# Tipos de evento (GDD §3.2/§3.3) -> pontos próprios exigidos no bloco "event" (quantos; "route" = no mínimo). Todos têm salão de papel
# "event", 2 portas e 6-8 pousos ("spots", onde entram as levas / ficam os inimigos); torneio e velas também 4+ braseiros.
EVENT_KINDS = {
    "tournament": {},                       # Arena Eterna: 3 ondas de duelistas
    "candles": {},                          # Vel'Thar, Velas Negras: os 4+ "braziers" são as velas que o grupo acende (F) sob levas
    "escort": {"route": 4},                 # Kharzun, O Anão Ferreiro: o NPC anda "route" [[x, z]...] de porta a porta; morre = recomeça
    "mirrors": {"mirrors": 5},              # Lumeria, Dança dos Espelhos: pisar nos 5 espelhos na ordem que acende
    "nodes": {"nodes": 3},                  # Colmeia, Queimar a Biomassa: 3 nós vivos seguram a porta de saída
}

_CAT = _catalog_ids()


def check(did):
    d = cr.load(did)
    m1 = "rift" in d                                 # masmorra de verdade (portas que fecham, evento, bloco rift)
    g = d["dungeon"]
    sp = d["spawners"]
    halls, packs, bosses = g["halls"], g["packs"], g["bosses"]
    bad = []
    roles = {}
    for h in halls.values():
        roles[h[3]] = roles.get(h[3], 0) + 1
    if not 18 <= len(halls) <= 22:
        bad.append("saloes %d" % len(halls))
    if not 22 <= len(packs) <= 26:
        bad.append("bandos %d" % len(packs))
    if len(bosses) != 5 or len(g["shortcuts"]) != 2:
        bad.append("chefes/atalhos")
    edges = {frozenset(e) for e in g["edges"]}
    for s in g["shortcuts"]:
        if frozenset((s["from"], s["to"])) not in edges:
            bad.append("atalho sem corredor %s" % s)
    # spawners
    used = []
    sizes = []
    for p in packs:
        idx = p["spawners"]
        if not 1 <= len(idx) <= 2 or any(not 0 <= i < len(sp) for i in idx):
            bad.append("%s indices %s" % (p["id"], idx))
            continue
        used += idx
        n = sum(sp[i]["count"] for i in idx)
        sizes.append(n)
        if not 3 <= n <= 5:
            bad.append("%s com %d monstros" % (p["id"], n))
        for i in idx:
            s = sp[i]
            if s["pos"] != p["pos"] or s["radius"] > 3.0 or s["respawn"] < 99999 or not _mob_ok(did, s["monster_id"]):
                bad.append("%s spawner %d fora do molde" % (p["id"], i))
        has = any(_notable(did, sp, idx, i) for i in idx)
        if p["notable"] != has or (p["order"] >= 5) != p["notable"]:
            bad.append("%s notavel" % p["id"])
    for b in bosses:
        s = sp[b["spawner"]]
        used.append(b["spawner"])
        if s["monster_id"] != b["id"] or s["pos"] != halls[b["hall"]][:2] or s["respawn"] < 99999:
            bad.append("chefe %s" % b)
    if sorted(used) != list(range(len(sp))):
        bad.append("spawners fora de bando/chefe ou repetidos")
    # espaçamento (borda a borda): bando x bando e bando x chefe
    pts = [(p["id"], p["pos"], max(sp[i]["radius"] for i in p["spawners"])) for p in packs]
    gap_min, gap_pair = 1e9, None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            e = math.dist(pts[i][1], pts[j][1]) - pts[i][2] - pts[j][2]
            if e < gap_min:
                gap_min, gap_pair = e, (pts[i][0], pts[j][0])
    if gap_min < PACK_GAP:
        bad.append("bandos a %.1f m %s" % (gap_min, gap_pair))
    boss_gap = min(math.dist(p[1], halls[b["hall"]][:2]) - p[2] for p in pts for b in bosses)
    if boss_gap < PACK_GAP:
        bad.append("bando a %.1f m de chefe" % boss_gap)
    # corredor que passa a < 10 m (aggro) de um bando que não é dele nem dos salões das pontas: só informa
    near = []
    lens = {}
    for c, e in zip(g["corridors"], g["edges"]):
        lens[frozenset(e)] = c["len"]
    for r in d["roads"]:
        if r["kind"] != "road":
            continue
        a, b = r["pts"][0], r["pts"][-1]
        ends = {n for n, h in halls.items() if math.dist(h[:2], a) < 0.6 or math.dist(h[:2], b) < 0.6}
        for p in packs:
            if p["at"] in ends or set(p["at"].split(">")) == ends:
                continue
            dmin = min(math.dist(q, p["pos"]) for q in r["pts"])
            if dmin - r["w"] * 0.5 < 10.0:
                near.append("%s<-%s %.1f" % (p["id"], ">".join(sorted(ends)), dmin - r["w"] * 0.5))
    # rota
    route = g["route"]
    if halls[route[0]][3] != "entry" or halls[route[-1]][3] != "final":
        bad.append("rota nao vai da entrada ao final")
    if any(frozenset(e) not in edges for e in zip(route, route[1:])):
        bad.append("rota com passo sem corredor")
    if set(route) != set(halls):
        bad.append("rota nao passa em todo salao")
    first = {}
    for i, h in enumerate(route):
        first.setdefault(h, i)
    order = [first[b["hall"]] for b in bosses]
    if order != sorted(order):
        bad.append("chefes fora da ordem da rota")
    step_of = {}
    for i, (a, b) in enumerate(zip(route, route[1:])):
        step_of.setdefault(a, i * 2)
        step_of.setdefault("%s>%s" % (a, b), i * 2 + 1)
        step_of.setdefault("%s>%s" % (b, a), i * 2 + 1)
    step_of.setdefault(route[-1], len(route) * 2)
    seq = [step_of.get(p["at"], -1) for p in sorted(packs, key=lambda p: p["order"])]
    if -1 in seq or seq != sorted(seq) or [p["order"] for p in sorted(packs, key=lambda p: p["order"])] != list(range(1, len(packs) + 1)):
        bad.append("bandos fora da ordem da rota")
    walk = sum(lens[frozenset(e)] for e in zip(route, route[1:]))
    if abs(walk - g["path_len_m"]) > 0.6:
        bad.append("path_len_m %.1f x soma %.1f" % (g["path_len_m"], walk))
    # colisão
    half = d["size"][0] * 0.5
    idx = lambda v: int(round((v + half) / cr.STEP))
    cols = cr.colliders(d)
    grid, n, _ = cr.grid(d, cols)
    at = lambda seen, p: seen[idx(p[1]) * n + idx(p[0])]
    seen = cr.flood(grid, n, half, d["spawn"])
    for name, h in halls.items():
        if not at(seen, h):
            bad.append("salao %s fora de alcance" % name)
    for i, s in enumerate(sp):
        if not at(seen, s["pos"]):
            bad.append("spawner %d fora de alcance" % i)
    walkable = sum(seen)
    plugs = [("b", c["choke"][0], c["choke"][1], PLUG_HALF, 0.8, math.radians(c["choke"][2])) for c in g["corridors"]]
    grid2, n, _ = cr.grid(d, cols + plugs)
    leaks = []
    for name, h in halls.items():
        s2 = cr.flood(grid2, n, half, h)
        for other, o in halls.items():
            if other != name and at(s2, o):
                leaks.append((name, other))
    if leaks:
        bad.append("vazamento entre saloes: %s" % sorted({tuple(sorted(l)) for l in leaks}))
    sx, sz = g["seal"]["pos"]
    sr = math.radians(g["seal"]["rot"])
    ux, uz = math.cos(sr), -math.sin(sr)
    free_w = 0.0
    for sgn in (1, -1):
        t = 0.0
        while t < 8.0 and not grid[idx(sz + uz * t * sgn) * n + idx(sx + ux * t * sgn)]:
            t += 0.25
        free_w += t
    free_w += 2 * cr.AGENT - 0.25
    # selo fechado (caixa [vão + 1, 1,6]) + atalhos fechados: a ala D, o chefe 4 e o final ficam isolados da entrada
    shut = [("b", sx, sz, g["seal"]["width"] * 0.5 + 0.5, 0.8, sr)]
    shut += [plugs[i] for i, c in enumerate(g["corridors"]) if c["shortcut"]]
    grid3, n, _ = cr.grid(d, cols + shut)
    s3 = cr.flood(grid3, n, half, d["spawn"])
    behind = [h for h in halls if not at(s3, halls[h])]
    if not m1 and sorted(behind) != sorted(cr.behind_seal(g)):
        bad.append("selo fechado isola %s" % behind)

    def width_at(c):                                 # largura livre de um vão [x, z, rot]
        ux2, uz2 = math.cos(math.radians(c[2])), -math.sin(math.radians(c[2]))
        w = 0.0
        for sgn in (1, -1):
            t = 0.0
            while t < 10.0 and not grid[idx(c[1] + uz2 * t * sgn) * n + idx(c[0] + ux2 * t * sgn)]:
                t += 0.25
            w += t
        return w + 2 * cr.AGENT - 0.25

    def reach(cut):                                  # salões que o grafo alcança da entrada sem os corredores `cut`
        adj = {}
        for a, b in g["edges"]:
            if frozenset((a, b)) not in cut:
                adj.setdefault(a, set()).add(b)
                adj.setdefault(b, set()).add(a)
        start = next(k for k, h in halls.items() if h[3] == "entry")
        got, todo = {start}, [start]
        while todo:
            for o in adj.get(todo.pop(), ()):
                if o not in got:
                    got.add(o)
                    todo.append(o)
        return got

    def closed(label, doors):                        # doors = [(corredor, [x, z, rot, width])]: fecha e compara com o grafo
        gd, _, _ = cr.grid(d, [("b", c[0], c[1], (c[3] + 1.0) * 0.5, 0.8, math.radians(c[2])) for _, c in doors])
        gg = bytearray(a | b for a, b in zip(grid, gd))
        sx_ = cr.flood(gg, n, half, d["spawn"])
        got = {k for k in halls if at(sx_, halls[k])}
        want = reach({e for e, _ in doors})
        if got != want:
            bad.append("%s: alcanca %s, o grafo diz %s" % (label, sorted(got - want) or "-", sorted(want - got) or "-"))

    doors_w = []
    if m1:
        if not 600.0 <= g["path_len_one_wing_m"] <= 700.0:
            bad.append("caminho por uma ala %.1f m" % g["path_len_one_wing_m"])
        if near:
            bad.append("corredor a < 10 m de bando alheio: %s" % near)
        seal_door = (frozenset(g["seal"]["edge"]), g["seal"]["pos"] + [g["seal"]["rot"], g["seal"]["width"]])
        sc_doors = []
        for s in g["shortcuts"]:
            c = s.get("choke")
            if not c or len(c) != 4:
                bad.append("atalho sem choke %s" % s)
                continue
            sc_doors.append((frozenset((s["from"], s["to"])), c))
            doors_w.append(("atalho %s>%s" % (s["from"], s["to"]), c))
        for e, c in sc_doors:
            closed("atalho %s fechado" % sorted(e), [(e, c)])
        closed("selo + atalhos fechados", [seal_door] + sc_doors)
        ev = g.get("event")
        if not ev or halls.get(ev.get("hall"), [0, 0, 0, ""])[3] != "event" or ev.get("kind") not in EVENT_KINDS:
            bad.append("evento ausente, fora do salao de evento ou de tipo desconhecido (%s)" % (ev or {}).get("kind"))
        else:
            eh = halls[ev["hall"]]
            ev_doors = []
            for c in ev["doors"]:
                e = next((frozenset(ed) for ed, co in zip(g["edges"], g["corridors"])
                          if ev["hall"] in ed and math.dist(co["choke"][:2], c[:2]) < 1.0), None)
                if e is None:
                    bad.append("porta do evento fora dos corredores do salao %s" % c)
                else:
                    ev_doors.append((e, c))
                    doors_w.append(("evento %s" % sorted(e), c))
            if len(ev["doors"]) != 2:
                bad.append("evento com %d portas" % len(ev["doors"]))
            closed("portas do evento fechadas", ev_doors)
            spots = ev["spots"]
            if not 6 <= len(spots) <= 8:
                bad.append("evento com %d pousos" % len(spots))
            for q in spots:
                if math.dist(q, eh[:2]) > eh[2] - 1.0 or not at(seen, q):
                    bad.append("pouso do evento fora do salao/alcance %s" % q)
                if any(math.dist(q, c[:2]) < 6.0 for _, c in ev_doors):
                    bad.append("pouso do evento numa porta %s" % q)
            if any(math.dist(a, b) < 6.0 for i, a in enumerate(spots) for b in spots[i + 1:]):
                bad.append("pousos do evento a < 6 m")
            if ev["kind"] in ("tournament", "candles") and (len(ev.get("braziers", [])) < 4
                                                           or any(math.dist(q, eh[:2]) > eh[2] for q in ev["braziers"])):
                bad.append("braseiros do evento")
            for key, need in EVENT_KINDS[ev["kind"]].items():       # pontos próprios do tipo, dentro do salão e alcançáveis
                pts = ev.get(key, [])
                if len(pts) != need if key != "route" else len(pts) < need:
                    bad.append("evento %s: %s com %d pontos" % (ev["kind"], key, len(pts)))
                for q in pts:
                    if (key != "route" and math.dist(q[:2], eh[:2]) > eh[2] - 1.0) or not at(seen, q[:2]):
                        bad.append("evento %s: %s fora do salao/alcance %s" % (ev["kind"], key, q))
        for label, c in doors_w:
            if not 5.0 <= width_at(c) <= 7.0:
                bad.append("vao %s com %.1f m" % (label, width_at(c)))
        if {b["order"] for b in bosses if b.get("fork")} != {2, 3}:
            bad.append("fork fora dos chefes 2 e 3")
        if [halls[b["hall"]][3] for b in bosses] != ["boss"] * 4 + ["final"] or [b["order"] for b in bosses] != [1, 2, 3, 4, 5]:
            bad.append("chefes fora dos saloes de chefe / da ordem")
        r = d["rift"]
        by_id = {b["id"]: b for b in bosses}
        if r["seal"][:2] != g["seal"]["pos"] or r["boss"] not in by_id or r["guardian"] != bosses[-1]["id"]:
            bad.append("bloco rift: selo/chefes")
        elif r["boss_hall"][:2] != halls[by_id[r["boss"]]["hall"]][:2] or r["guardian_hall"][:2] != halls[bosses[-1]["hall"]][:2]:
            bad.append("bloco rift: saloes dos chefes")
        ex = [p for p in d["portals"] if p["id"] == "rift_exit"]
        if len(ex) != 1 or r["exit"] != ex[0]["pos"] or r["entry"] != d["spawn"] or abs(math.dist(r["entry"], r["exit"]) - 5.0) > 0.05:
            bad.append("bloco rift: portal de saida / chegada")
        back = cr.behind_seal(g)
        if len(r["objects"]) < 8 or set(r["object_halls"]) & back or any(halls[k][3] != "trash" for k in r["object_halls"]):
            bad.append("bloco rift: pousos de objeto")
        if [b.get("id") for b in d.get("boss_hint", [])] != [b["id"] for b in bosses]:
            bad.append("boss_hint: um por chefe, na ordem")
    if not 4.0 <= free_w <= 6.0:
        bad.append("vao do selo %.1f m" % free_w)
    kinds = {}
    for o in d["obstacles"]:
        kinds[o["kind"]] = kinds.get(o["kind"], 0) + 1
    print("DG60 %s mapa=%dx%d saloes=%d %s corredores=%d bandos=%d monstros=%d (por bando %d-%d) chefes=%d spawners=%d" % (
        did, d["size"][0], d["size"][1], len(halls), roles, len(g["edges"]), len(packs), sum(sizes), min(sizes), max(sizes), len(bosses), len(sp)))
    print("DG60 %s caminho_rota=%.1f m uma_ala=%.1f m | menor_folga_bandos=%.1f m %s | bando-chefe=%.1f m | selo_livre=%.1f m" % (
        did, g["path_len_m"], g["path_len_one_wing_m"], gap_min, gap_pair, boss_gap, free_w))
    print("DG60 %s colisores=%d %s | chao_andavel=%.0f m2 | corredor a <10 m de bando alheio: %s" % (
        did, len(d["obstacles"]), kinds, walkable * cr.STEP * cr.STEP, near or "nenhum"))
    if m1:
        print("DG60 %s portas: %s | evento: %d pousos, %d braseiros | atras do selo: %s" % (
            did, ", ".join("%s %.1f m" % (l, width_at(c)) for l, c in doors_w), len(g["event"]["spots"]) if g.get("event") else 0,
            len(g["event"].get("braziers", [])) if g.get("event") else 0, sorted(behind)))
    print("DG60_CHECK %s %s" % (did, "ok" if not bad else "FALHA: " + "; ".join(bad)))
    return not bad


# --- Ala de raide (R1 M5) ---------------------------------------------------------------------------------------------
R1_WINGS = ["rift_heart_w1", "rift_heart_w2", "rift_heart"]   # espelho de MapsCatalog.RAID_LADDER["rift_heart"].wings (ordem)
RAID_EXIT = "rift_garden"                                      # de onde a raide entra e para onde a saída leva
WING_POINTS = {                                                # chave achatada do boss_hint -> quantos pontos a sim espera
    1: {"council": 3},
    2: {"kennels": 4, "boss_mirror_bride:islands": 5},
    3: {"vess_retreat": 1, "buds": 4, "boss_vessaline:islands": 4, "pedestals": 4},
}
ECHO_ID, ECHO_POS, ECHO_TOL = "boss_sylvare_echo", (0.0, -17.5), 0.5
ECHO_PEDESTALS = [(8.49, -25.99), (8.49, -9.01), (-8.49, -9.01), (-8.49, -25.99)]   # GDD §5.4 "não mudar"
WING_PACKS = (8, 12)
# M6: as três raides em alas. `points` = chave achatada do boss_hint -> quantos pontos a sim espera, por ala; `final` = (chefe
# final, casa, chave dos pontos que não podem mudar, pontos do mapa de antes das alas).
RAIDS = {
    "rift_heart": {"wings": R1_WINGS, "exit": RAID_EXIT, "points": WING_POINTS, "final": (ECHO_ID, ECHO_POS, "pedestals", ECHO_PEDESTALS)},
    "hive_heart": {"wings": ["hive_heart_w1", "hive_heart_w2", "hive_heart"], "exit": "hive_core",
                   "points": {1: {"council": 3, "maw_nodes": 2}, 2: {"pens": 4, "combs": 5, "lobes": 3}, 3: {"roots": 4, "pedestals": 4}},
                   "final": ("boss_choir_heart", (0.0, -17.5), "pedestals", [(8.49, -25.99), (8.49, -9.01), (-8.49, -9.01), (-8.49, -25.99)])},
    "throne_heart": {"wings": ["throne_heart_w1", "throne_heart_w2", "throne_heart"], "exit": "throne_citadel",
                     "points": {1: {"council": 3, "standards": 4}, 2: {"spouts": 4, "pans": 2, "pans_alt": 2, "gates": 2},
                                3: {"altars": 4, "trenches": 4, "herald_retreat": 1, "quarters": 4}},
                     "final": ("boss_red_throne", (0.0, -17.5), "quarters", [(8.49, -25.99), (8.49, -9.01), (-8.49, -9.01), (-8.49, -25.99)])},
}
ALL_WINGS = [m for v in RAIDS.values() for m in v["wings"]]


def is_raid_route(r):
    return isinstance(r, dict) and all(k in r for k in ("from", "target", "radius", "route"))


def wing_block(d):
    """Igual a MapsCatalog.wing_block: `raid_wing`, ou `raid` com `wing` que não é rota de investida. {} = não é ala."""
    w = d.get("raid_wing")
    if isinstance(w, dict):
        return w
    r = d.get("raid")
    if isinstance(r, dict) and "wing" in r and not is_raid_route(r):
        return r
    return {}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _points_of(hint):
    """Igual a MapsCatalog.boss_points_of: chave -> [[x, z], ...] (e "<chefe>:<chave>"); "pos" vira "<chefe>"."""
    out = {}
    rows = hint if isinstance(hint, list) else ([hint] if isinstance(hint, dict) else [])
    for b in rows:
        if not isinstance(b, dict):
            continue
        bid = str(b.get("id", ""))
        for k, v in b.items():
            if not isinstance(v, list) or not v:
                continue
            if isinstance(v[0], list):
                pts = [[float(q[0]), float(q[1])] for q in v if isinstance(q, list) and len(q) >= 2 and _num(q[0])]
            elif len(v) >= 2 and _num(v[0]) and _num(v[1]):
                pts = [[float(v[0]), float(v[1])]]
            else:
                pts = []
            if not pts:
                continue
            if k != "pos":
                out[k] = pts
                if bid:
                    out["%s:%s" % (bid, k)] = pts
            elif bid:
                out[bid] = pts
    return out


def boss_points(d):
    """Igual a MapsCatalog.boss_points_all: "boss_hint" e depois todo "boss_hint_<chefe>" (o de depois vence)."""
    out = _points_of(d.get("boss_hint", []))
    for k in d:
        if k.startswith("boss_hint_"):
            out.update(_points_of(d[k]))
    return out


def _gated_portals():
    import re
    with open(os.path.join(ROOT, "data", "catalog", "maps_catalog.gd"), encoding="utf-8") as f:
        return set(re.findall(r'^\s*"(wing_[a-z0-9_]+)"\s*:', f.read(), re.M))


def check_wing(did):
    rid = next((r for r, v in RAIDS.items() if did in v["wings"]), None)
    if rid is None:
        rid = str(wing_block(cr.load(did)).get("id", ""))
    if rid not in RAIDS:
        print("DG60_CHECK %s FALHA: raide desconhecida (%s, fora de RAIDS)" % (did, rid))
        return False
    wings_, exit_, points_all = RAIDS[rid]["wings"], RAIDS[rid]["exit"], RAIDS[rid]["points"]
    fin_id, fin_pos, fin_key, fin_pts = RAIDS[rid]["final"]
    d = cr.load(did)
    w = wing_block(d)
    bad = []
    if not w:
        bad.append("sem bloco de ala (raid_wing / raid com wing)")
    n = w.get("wing") if isinstance(w.get("wing"), int) else (wings_.index(did) + 1 if did in wings_ else 0)
    if not 1 <= n <= len(wings_):
        print("DG60_CHECK %s FALHA: ala desconhecida (wing=%s, fora de wings_)" % (did, w.get("wing")))
        return False
    if wings_[n - 1] != did:
        bad.append("ala %d deveria ser o mapa %s" % (n, wings_[n - 1]))
    prev = exit_ if n == 1 else wings_[n - 2]
    nxt = wings_[n] if n < len(wings_) else ""
    if w and (w.get("prev", prev) != prev or w.get("next", nxt) != nxt):
        bad.append("prev/next do bloco %s/%s (ordem: %s/%s)" % (w.get("prev"), w.get("next"), prev, nxt or '""'))
    # chão inicial: obstáculo com `mark` só existe com a marca ligada (ex. cacos da Estufa partida)
    d0 = dict(d, obstacles=[o for o in d["obstacles"] if "mark" not in o])
    half = d["size"][0] * 0.5
    idx = lambda v: int(round((v + half) / cr.STEP))
    grid, n_, _ = cr.grid(d0, cr.colliders(d0))
    seen = cr.flood(grid, n_, half, d["spawn"])

    def walk(label, p):
        if abs(p[0]) > half - 1.0 or abs(p[1]) > half - 1.0:
            bad.append("%s %s fora do mapa" % (label, [round(v, 2) for v in p[:2]]))
        elif not seen[idx(p[1]) * n_ + idx(p[0])]:
            bad.append("%s %s fora de alcance" % (label, [round(v, 2) for v in p[:2]]))

    walk("spawn", d["spawn"])
    if w.get("arrive") and math.dist(w["arrive"][:2], d["spawn"][:2]) > 0.5:
        bad.append("arrive %s longe do spawn %s" % (w["arrive"], d["spawn"]))
    if w.get("arrive_back"):
        walk("arrive_back", w["arrive_back"])
    # lixo: spawners que não são chefe, juntos pelo ponto (bando de 1-2 spawners no mesmo lugar)
    sp = d["spawners"]
    packs = []
    for s in sp:
        if s["monster_id"].startswith("boss_"):
            walk("chefe %s" % s["monster_id"], s["pos"])
            continue
        p = next((p for p in packs if math.dist(p["pos"], s["pos"]) < 0.5), None)
        if p is None:
            p = {"pos": s["pos"], "n": 0, "r": 0.0, "mobs": []}
            packs.append(p)
        p["n"] += s["count"]
        p["r"] = max(p["r"], float(s["radius"]))
        p["mobs"].append(s["monster_id"])
    if not WING_PACKS[0] <= len(packs) <= WING_PACKS[1]:
        bad.append("%d bandos (%d-%d)" % (len(packs), WING_PACKS[0], WING_PACKS[1]))
    for p in packs:
        if not 3 <= p["n"] <= 5:
            bad.append("bando em %s com %d monstros" % (p["pos"], p["n"]))
        walk("bando", p["pos"])
    gap_min, gap_pair = 1e9, None
    for i in range(len(packs)):
        for j in range(i + 1, len(packs)):
            e = math.dist(packs[i]["pos"], packs[j]["pos"]) - packs[i]["r"] - packs[j]["r"]
            if e < gap_min:
                gap_min, gap_pair = e, (packs[i]["pos"], packs[j]["pos"])
    if gap_min < PACK_GAP:
        bad.append("bandos a %.1f m %s" % (gap_min, gap_pair))
    dg_packs = len(d.get("dungeon", {}).get("packs", [])) if isinstance(d.get("dungeon"), dict) else None
    # pontos da mecânica (boss_hint achatado como a sim)
    pts = boss_points(d)
    for key, need in points_all[n].items():
        got = pts.get(key, [])
        if len(got) != need:
            bad.append("boss_hint %s com %d pontos (quer %d)" % (key, len(got), need))
        for q in got:
            walk("boss_hint %s" % key, q)
    if n == 3:
        e = pts.get(fin_id, [])
        if len(e) != 1 or math.dist(e[0], fin_pos) > ECHO_TOL:
            bad.append("chefe final no boss_hint em %s (quer %s +-%.1f)" % (e, list(fin_pos), ECHO_TOL))
        es = [s for s in sp if s["monster_id"] == fin_id]
        if len(es) != 1 or math.dist(es[0]["pos"], fin_pos) > ECHO_TOL:
            bad.append("spawner do chefe final %s" % [s["pos"] for s in es])
        ped = pts.get(fin_key, [])
        if len(ped) == 4 and any(min(math.dist(q, r) for r in ped) > ECHO_TOL for q in fin_pts):
            bad.append("pontos do chefe final (%s) mudaram: %s" % (fin_key, ped))
    # chão com a marca ligada (ex. `r1_estufa_partida`): os cacos não podem fechar pontos, chefes nem portais
    marks = sorted({str(o["mark"]) for o in d["obstacles"] if "mark" in o})
    if marks:
        gm, _, _ = cr.grid(d, cr.colliders(d))
        sm = cr.flood(gm, n_, half, d["spawn"])
        for label, q in ([("boss_hint %s" % k, q) for k in points_all[n] for q in pts.get(k, [])]
                         + [("chefe %s" % s["monster_id"], s["pos"]) for s in sp if s["monster_id"].startswith("boss_")]
                         + [("portal %s" % p["id"], p["pos"]) for p in d["portals"]]):
            if not sm[idx(q[1]) * n_ + idx(q[0])]:
                bad.append("com a marca %s: %s %s fora de alcance" % (marks, label, [round(v, 2) for v in q[:2]]))
    # portais
    portals = d["portals"]
    for p in portals:
        walk("portal %s" % p["id"], p["pos"])
    if nxt:
        fwd = [p for p in portals if p["target_map"] == nxt]
        if len(fwd) != 1 or fwd[0]["id"] != "to_" + nxt:
            bad.append("portal da frente para %s: %s (quer 1, id to_%s)" % (nxt, [p["id"] for p in fwd], nxt))
        if "wing_" + nxt not in _gated_portals():
            bad.append("wing_%s fora de PORTAL_GATES" % nxt)
    exits = [p for p in portals if p["target_map"] in ({exit_} if n == 1 else {prev, exit_})]
    if not exits:
        bad.append("sem portal de saida (%s)" % (exit_ if n == 1 else prev + " ou " + exit_))
    for pid, q in (w.get("portals") or {}).items():
        jp = next((p for p in portals if p["id"] == pid), None)
        if jp is None or math.dist(jp["pos"], q[:2]) > 0.5:
            bad.append("bloco portals.%s nao bate com o portal do JSON" % pid)
    print("DG60_WING %s ala=%d prev=%s next=%s mapa=%dx%d bandos=%d (dungeon.packs=%s) monstros=%d (por bando %d-%d) "
          "menor_folga_bandos=%.1f m chefes=%s" % (
              did, n, prev, nxt or "-", d["size"][0], d["size"][1], len(packs), dg_packs, sum(p["n"] for p in packs),
              min((p["n"] for p in packs), default=0), max((p["n"] for p in packs), default=0), gap_min,
              [s["monster_id"] for s in sp if s["monster_id"].startswith("boss_")]))
    print("DG60_WING %s pontos: %s | portais: %s | chao_andavel=%.0f m2" % (
        did, ", ".join("%s=%d" % (k, len(pts.get(k, []))) for k in points_all[n]),
        ", ".join("%s->%s" % (p["id"], p["target_map"]) for p in portals), sum(seen) * cr.STEP * cr.STEP))
    print("DG60_CHECK %s %s" % (did, "ok" if not bad else "FALHA: " + "; ".join(bad)))
    return not bad


if __name__ == "__main__":
    force_wing = "--wing" in sys.argv[1:]
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or ["dg60_spike"]
    # ala: --wing, bloco de ala no JSON, ou um mapa de R1_WINGS (sem o bloco vira falha, não KeyError do modo masmorra)
    sys.exit(0 if all([check_wing(i) if force_wing or i in ALL_WINGS or wing_block(cr.load(i)) else check(i) for i in ids]) else 1)
