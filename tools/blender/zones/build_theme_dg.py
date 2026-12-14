"""Masmorras Temáticas (GDD design/gdd/masmorras-tematicas.md §1, §3.1, §3.3, §11): uma masmorra grande e RAMIFICADA por ato,
mapa de 300 x 300 m. A receita do build_dg60.py (salões + ligações por DADOS, rocha sólida entre as alas, metros de verdade),
com o molde ramificado: hub de chegada (portal de saída + eco), 3 alas (oeste, leste, norte) que acabam cada uma na arena do
seu chefe e voltam ao hub por um atalho que só abre com o chefe morto, o Selo do Salão no corredor do sul (2 de 3 alas),
a galeria, o Salão (chefe do salão), a antessala, a arena final, e uma sala SECRETA atrás de uma porta numa das alas.

Sem janela (UM mapa por processo; num worktree defina RAGNAEX_ROOT=<raiz>, senão o zone_lib grava no projeto principal):

    blender -b --factory-startup --python tools/blender/zones/build_theme_dg.py -- --only=dg_frost_abbey [--export]
                                                                                  [--shots=<pasta ABSOLUTA>] [--dump=<pasta>]
    ids: dg_frost_abbey, dg_ghost_ship, dg_veiled_library, dg_drowned_temple, dg_dwarf_deep

Saída: `assets/models/map_<id>.glb` + `data/zones/<id>.json`. O JSON leva (contrato do GDD §11):

    "dungeon": o formato do build_dg60 / build_raid (o que o BotDungeon e o InstanceSystem leem):
      "halls": {nome: [x, z, r, papel]}        papel = entry (o hub) | trash | boss (chefe de ala) | hall (o Salão) |
                                               antechamber | final | secret
      "route": [...]                           UMA corrida completa: oeste, leste, norte (cada ala volta ao hub pelo atalho) e o sul
      "edges", "corridors"                     como no dg60 (`choke` = meio do vão + rotação)
      "shortcuts": [{"from", "to", "after_boss": ordem, "choke": [x, z, rot, largura]}]      os 3 atalhos chefe de ala -> hub
      "gates": [{"id", "kind": shortcut | seal | secret, "from", "to", "after_ids": [chefes], "need": quantos de after_ids,
                 "choke": [x, z, rot, largura]}]                       TODA porta que a sim fecha (caixa [largura + 1, alto, 1,6])
      "seal": {"edge", "pos", "width", "rot"}  o Selo do Salão (= gates "gate_seal"; need 2 = Balance.THEME_DG_SEAL_WINGS)
      "packs": [{"id", "at", "pos", "spawners", "notable", "order", "wing", "patrol": bool, "route": [[x, z]...]}]
      "bosses": [{"order", "encounter", "slot": west|east|north|hall|final|secret, "hall", "id", "spawner", "pos"}]
                                               conselho = 3 linhas no mesmo `encounter` (ids `tdg_<curto>_<vaga>_a/_b/_c`)
      "path_len_m" (as 3 alas), "path_len_main_m" (2 alas: oeste + leste), "path_len_direct_m" (hub -> final), "wing_len_m"
    "theme_dg": {"id", "short", "name", "levels", "entrance": {map, portal, pos|null, provisional}, "arrive", "exit",
                 "echo_npc": [x, z, face], "wings": {west|east|north: {hall, boss, halls, len_m, council?}},
                 "seal": {at, gate, need}, "hall": {hall, boss, pos, r, gallery, council?}, "final": {hall, boss, pos, r, antechamber},
                 "secret": {room, pos, r, boss, object: [x, z], object_kind, object_hall, door: [x, z, rot, largura], gate, from},
                 "event": {kind, hall, at, ...pontos do evento}, "shortcuts": [{from_boss, gate, hall, to}],
                 "patrols": [{pack, route}], "families": [...], "catalog_hint": {...}}
    "boss_hint": [um por VAGA, na ordem west, east, north, hall, final, secret]: {"id" (o da vaga), "slot", "hall", "pos",
                 "arena_r", "clear_r", "back": graus do fundo, + os pontos da mecânica (listas de [x, z]; faixas = [x1, z1, x2, z2])}

Conferir: `python tools/blender/zones/check_theme_dg_json.py [ids]` (tem de sair `TDG_CHECK <id> ok` nos 5).
Regras do molde: bando = 1-2 spawners no mesmo ponto, raio PACK_R, 3-5 monstros; >= 14 m entre as bordas de dois bandos; do
5º em diante todo bando tem 1 notável; nada renasce. Chão: só tons do próprio chão; nada vermelho/laranja saturado; lava =
plano `glow_lava`.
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
from zone_lib import Zone, along, disc, mat, poly_dist

MAP_SIZE = 300.0
RIM_R = 130.0             # mesma folga das masmorras grandes para a borda do mapa (154 em 360)
CORRIDOR_W = dg.CORRIDOR_W
SEAL_ROAD_W, SEAL_W = dg.SEAL_ROAD_W, dg.SEAL_W
PACK_R = dg.PACK_R
RESPAWN_NEVER = dg.RESPAWN_NEVER
DOOR_W = dg.DOOR_W
ENTRY_GAP = 5.0
SEAL_NEED = 2             # = Balance.THEME_DG_SEAL_WINGS
NOTABLE_FROM = 5          # = Balance.THEME_DG_NOTABLE_FROM
CLEAR = 0.85              # fração do raio da arena de chefe sem colisor
ROLE_TONE = {"entry": 1.1, "trash": 1.0, "boss": 0.9, "hall": 0.88, "antechamber": 0.95, "final": 0.84, "secret": 0.8}
SLOTS = ["west", "east", "north", "hall", "final", "secret"]
SLOT_HALL = {"west": "boss_w", "east": "boss_e", "north": "boss_n", "hall": "salao", "final": "final", "secret": "secreta"}
COUNCIL_R = 5.5           # os 3 do conselho em roda, a esta distância do centro


def _layout(flip=False, secret="w2", radii=None):
    """O molde: hub um pouco ao norte do centro, alas em laço (oeste e leste simétricas, norte curta), o sul para o Salão e a
    arena final. `flip` espelha o norte e o sul (as alas oeste/leste ficam onde estão); `secret` = de que salão sai a porta."""
    k = -1.0 if flip else 1.0
    H = {
        "hub": (0, -6, 16, "entry"),
        "w1": (-42, -20, 11, "trash"), "w2": (-84, -12, 11, "trash"), "boss_w": (-54, 18, 17, "boss"),
        "e1": (42, -20, 11, "trash"), "e2": (84, -12, 11, "trash"), "boss_e": (54, 18, 17, "boss"),
        "n1": (-22 * k, -52, 11, "trash"), "boss_n": (24 * k, -60, 17, "boss"),
        "galeria": (0, 36, 11, "trash"), "salao": (-34 * k, 64, 18, "hall"),
        "antessala": (-2 * k, 96, 12, "antechamber"), "final": (48 * k, 78, 22, "final"),
    }
    H["secreta"] = {"w2": (-84, -54, 13, "secret"), "e2": (84, -54, 13, "secret"),
                    "n1": (-60 * k, -80, 13, "secret")}[secret]
    for name, r in (radii or {}).items():
        H[name] = H[name][:2] + (r, H[name][3])
    edges = [("hub", "w1"), ("w1", "w2"), ("w2", "boss_w"), ("boss_w", "hub"),
             ("hub", "e1"), ("e1", "e2"), ("e2", "boss_e"), ("boss_e", "hub"),
             ("hub", "n1"), ("n1", "boss_n"), ("boss_n", "hub"),
             ("hub", "galeria"), ("galeria", "salao"), ("salao", "antessala"), ("antessala", "final"),
             (secret, "secreta")]
    bends = {"hub>w1": 0.05, "w1>w2": -0.07, "w2>boss_w": -0.06, "boss_w>hub": -0.04,
             "hub>e1": -0.05, "e1>e2": 0.07, "e2>boss_e": 0.06, "boss_e>hub": 0.04,
             "hub>n1": 0.05 * k, "n1>boss_n": -0.08 * k, "boss_n>hub": 0.04 * k,
             "galeria>salao": 0.06 * k, "salao>antessala": -0.07 * k, "antessala>final": -0.06 * k,
             secret + ">secreta": 0.06}
    return H, edges, bends


ROUTE = ["hub", "w1", "w2", "boss_w", "hub", "e1", "e2", "boss_e", "hub", "n1", "boss_n", "hub",
         "galeria", "salao", "antessala", "final"]
ROUTE_MAIN = ["hub", "w1", "w2", "boss_w", "hub", "e1", "e2", "boss_e", "hub", "galeria", "salao", "antessala", "final"]
ROUTE_DIRECT = ["hub", "galeria", "salao", "antessala", "final"]
WING_ROUTE = {"west": ["hub", "w1", "w2", "boss_w"], "east": ["hub", "e1", "e2", "boss_e"], "north": ["hub", "n1", "boss_n"]}


def _packs(short, fam, secret):
    """17 bandos na ordem da rota: (ala, onde, [(monstro, n)], patrulha?). `onde` = salão | "a>b" (meio do corredor) |
    "a>b@f" (fração do corredor). O notável (do 5º em diante) é o `_n` da 1ª família do bando."""
    m = lambda i: "tdg_%s_%s" % (short, fam[i % 4])
    return [
        ("west", "w1", [(m(0), 3)], False), ("west", "w1>w2", [(m(0), 2), (m(1), 2)], True),
        ("west", "w2", [(m(1), 4)], False), ("west", "w2>boss_w", [(m(0), 4)], False),
        ("east", "e1", [(m(1), 3)], False), ("east", "e1>e2", [(m(2), 3)], True),
        ("east", "e2", [(m(2), 2), (m(1), 2)], False), ("east", "e2>boss_e", [(m(2), 4)], False),
        ("north", "hub>n1@0.5", [(m(3), 3)], False), ("north", "n1", [(m(2), 2), (m(3), 2)], False),
        ("north", "n1>boss_n", [(m(3), 4)], False),
        ("hall", "galeria", [(m(3), 4)], False), ("hall", "galeria>salao", [(m(0), 2), (m(3), 2)], False),
        ("hall", "salao>antessala", [(m(1), 2), (m(2), 2)], True), ("hall", "antessala", [(m(0), 4)], False),
        ("hall", "antessala>final", [(m(3), 4)], False),
        ("secret", secret + ">secreta", [(m(2), 4)], False),
    ]


# Pontos de mecânica por vaga (boss_hint) e do evento: nome -> padrão, sempre RELATIVO ao salão e ao rumo do fundo (o lado
# oposto às bocas): ("ring", n, fração do raio, graus a partir do fundo) | ("back", fração) | ("center",) |
# ("lanes", n, meia-largura em fração do raio) = n faixas paralelas ao eixo frente-fundo, [x1, z1, x2, z2] |
# ("spokes", n, f0, f1) = n raios do centro | ("corridor", "a>b", n) = n pontos ao longo do corredor (rota de escolta).
def _entry(did, short, name, levels, entrance, seed, dress, pal, fam, flip, secret, council, hints, event, obj, radii=None, fill="rock"):
    H, edges, bends = _layout(flip, secret, radii)
    return dict(pal, id=did, short=short, name=name, levels=levels, entrance=entrance, seed=seed, dress=dress, families=fam,
                halls=H, edges=edges, bends=bends, secret_from=secret, council=council, hints=hints, event=event, object=obj,
                packs=_packs(short, fam, secret), fill=fill)


THEME_DG = {
    "dg_frost_abbey": _entry(
        "dg_frost_abbey", "frost", "Mosteiro do Pico Gelado", (22, 25), "field_ruins", 211, "frost",
        {"rock": (0.5, 0.58, 0.68), "floor": (0.6, 0.65, 0.72), "top": (0.9, 0.93, 0.97), "glow": (0.6, 0.86, 1.0),
         "ambient": (0.8, 0.9, 1.0), "sun": 0.7, "music": "masmorra"},
        ["monk", "bellringer", "hound", "shade"], False, "w2", ("north",),
        {"west": {"bells": ("ring", 4, 0.62, 45.0)},
         "east": {"islands": ("ring", 5, 0.52, 36.0)},
         "north": {"council": ("ring", 3, 0.32, 0.0), "pews": ("ring", 4, 0.7, 45.0)},
         "hall": {"frozen": ("ring", 6, 0.66, 30.0)},
         "final": {"perches": ("ring", 3, 0.9, 0.0), "breath_lanes": ("lanes", 3, 0.5), "thin_ice": ("ring", 5, 0.5, 36.0), "lair": ("back", 0.72)},
         "secret": {"bell": ("back", 0.74), "frozen": ("ring", 4, 0.6, 45.0)}},
        {"kind": "procession", "hall": "w2", "points": {"route": ("corridor", "w1>w2", 6), "bell": ("back", 0.72), "spots": ("ring", 6, 0.8, 30.0)}},
        {"kind": "bell", "hall": "n1"}),
    "dg_ghost_ship": _entry(
        "dg_ghost_ship", "ship", "A Viúva de Breu", (37, 40), "city_port", 223, "ship",
        {"rock": (0.2, 0.17, 0.15), "floor": (0.44, 0.35, 0.27), "top": (0.14, 0.12, 0.11), "glow": (0.45, 1.0, 0.8),
         "ambient": (0.72, 0.9, 0.88), "sun": 0.55, "music": "masmorra"},
        ["drowned", "gunner", "rat", "wisp"], True, "e2", ("hall",),
        {"west": {"hooks": ("ring", 4, 0.86, 45.0)},
         "east": {"cauldron": ("back", 0.5), "pools": ("ring", 5, 0.55, 36.0)},
         "north": {"cannons": ("ring", 4, 0.9, 45.0), "barrage_lanes": ("lanes", 3, 0.55)},
         "hall": {"council": ("ring", 3, 0.32, 0.0), "posts": ("ring", 3, 0.7, 60.0)},
         "final": {"mast": ("back", 0.5), "flood_islands": ("ring", 4, 0.6, 45.0), "fire_lanes": ("lanes", 3, 0.5), "helm": ("back", 0.86)},
         "secret": {"helm": ("back", 0.74), "high_ground": ("ring", 3, 0.55, 60.0)}},
        {"kind": "bilge_pump", "hall": "e2", "points": {"holes": ("ring", 3, 0.6, 60.0), "pump": ("center",), "spots": ("ring", 6, 0.84, 30.0)}},
        {"kind": "helm", "hall": "w2"}, fill="water"),
    "dg_veiled_library": _entry(
        "dg_veiled_library", "library", "Biblioteca Velada de Lumeria", (46, 48), "city_lumeria", 227, "library",
        {"rock": (0.3, 0.25, 0.36), "floor": (0.5, 0.42, 0.44), "top": (0.2, 0.17, 0.26), "glow": (0.72, 0.56, 1.0),
         "ambient": (0.92, 0.84, 1.0), "sun": 0.65, "music": "masmorra"},
        ["tome", "scribe", "quill", "golem"], False, "n1", ("north",),
        {"west": {"tome": ("center",), "safe": ("ring", 4, 0.8, 45.0)},
         "east": {"lecterns": ("ring", 4, 0.6, 45.0)},
         "north": {"council": ("ring", 3, 0.32, 0.0), "shelves": ("ring", 3, 0.84, 60.0)},
         "hall": {"marks": ("ring", 3, 0.5, 0.0), "desk": ("back", 0.7)},
         "final": {"portals": ("ring", 4, 0.8, 45.0), "spin_lanes": ("spokes", 4, 0.15, 0.9), "page": ("center",), "pulpit": ("back", 0.76)},
         "secret": {"shelves": ("ring", 5, 0.86, 36.0), "copies": ("ring", 4, 0.5, 45.0)}},
        {"kind": "reading", "hall": "e1", "points": {"reader": ("back", 0.6), "spots": ("ring", 6, 0.82, 30.0), "candles": ("ring", 3, 0.4, 60.0)}},
        {"kind": "book", "hall": "w1"}),
    "dg_drowned_temple": _entry(
        "dg_drowned_temple", "temple", "Santuário Afogado", (52, 53), "field_spore", 229, "temple",
        {"rock": (0.3, 0.42, 0.42), "floor": (0.46, 0.57, 0.53), "top": (0.22, 0.34, 0.32), "glow": (0.76, 0.96, 0.4),
         "ambient": (0.78, 0.96, 0.92), "sun": 0.7, "music": "masmorra"},
        ["acolyte", "eel", "coral", "spawn"], True, "w2", ("north",),
        {"west": {"currents": ("lanes", 3, 0.5), "spouts": ("ring", 4, 0.9, 45.0)},
         "east": {"coral": ("ring", 6, 0.6, 30.0)},
         "north": {"council": ("ring", 3, 0.32, 0.0), "tide_marks": ("ring", 3, 0.75, 60.0)},
         "hall": {"eggs": ("ring", 6, 0.62, 30.0), "currents": ("lanes", 2, 0.4)},
         "final": {"high_ground": ("ring", 4, 0.6, 45.0), "bubbles": ("ring", 6, 0.38, 30.0), "pillars": ("ring", 6, 0.86, 0.0), "shrine": ("back", 0.78)},
         "secret": {"altar": ("back", 0.72), "dream_pools": ("ring", 4, 0.55, 45.0)}},
        {"kind": "sluices", "hall": "w2", "points": {"sluices": ("ring", 2, 0.7, 90.0), "current": ("lanes", 1, 0.0), "spots": ("ring", 6, 0.84, 30.0)}},
        {"kind": "idol", "hall": "e2"}),
    "dg_dwarf_deep": _entry(
        "dg_dwarf_deep", "deep", "Profundas de Durgrim", (57, 58), "field_forge", 233, "deep",
        {"rock": (0.3, 0.26, 0.24), "floor": (0.42, 0.38, 0.35), "top": (0.2, 0.17, 0.16), "glow": (1.0, 0.52, 0.16),
         "ambient": (1.0, 0.86, 0.72), "sun": 0.65, "music": "masmorra"},
        ["miner", "automaton", "bat", "slag"], False, "e2", ("north",),
        {"west": {"rails": ("lanes", 3, 0.55), "switch": ("back", 0.8)},
         "east": {"islands": ("ring", 5, 0.55, 36.0)},
         "north": {"council": ("ring", 3, 0.32, 0.0), "turrets": ("ring", 3, 0.8, 60.0)},
         "hall": {"platform": ("center",), "spots": ("ring", 8, 0.86, 22.5), "chains": ("ring", 4, 0.5, 45.0)},
         "final": {"anvils": ("ring", 4, 0.6, 45.0), "vents": ("ring", 6, 0.86, 30.0), "collapse_lanes": ("lanes", 3, 0.5), "forge": ("back", 0.8)},
         "secret": {"levers": ("ring", 2, 0.8, 90.0), "throne": ("back", 0.74)}},
        {"kind": "elevator", "hall": "salao", "points": {"platform": ("center",), "spots": ("ring", 8, 0.86, 22.5)}, "stops": 3},
        {"kind": "lever", "hall": "n1"}, radii={"salao": 19}),
}


def _key(a, b):
    return "%s>%s" % (a, b)


def _r2(p):
    return [round(p[0], 2), round(p[1], 2)]


def _fill(z, did, style):
    """Sela as alas. "rock" = a rocha do build_dg60. "water" (o navio): os MESMOS colisores, sem malha (o que se vê entre os
    conveses é o mar escuro)."""
    if style == "rock":
        dg._rock_fill(z, did, RIM_R)
        return
    made = []
    old = z.terrace

    def collide(name, c, r, levels, *a, **kw):
        z.ob("hill", c[0], c[1], (2 * r, 1.4, 2 * r), visible=False)
        z.block(c, r + 2)
        made.append(c)

    z.terrace = collide
    try:
        dg._rock_fill(z, did, RIM_R)
    except IndexError:              # não há malha `morro_` para juntar
        pass
    finally:
        z.terrace = old
    print("tdg", did, "colisores de agua:", len(made))


def _rim_collide(z):
    """A corrente de colisão da borda (a do Zone.cliffs), sem o anel de montanhas."""
    steps = 180
    for i in range(0, steps, 2):
        a = math.tau * (i + 1) / steps
        r0 = z.rim_r(a) + 3.5
        seg = r0 * math.tau / steps * 2 * 1.25
        z.ob("cliff", math.cos(a) * r0, math.sin(a) * r0, (seg, 6.0, 7.0), along(-math.sin(a), math.cos(a)), visible=False)


def _mouths(halls, edges, name):
    c = Vector(halls[name]["pos"])
    return [math.atan2(*reversed((Vector(halls[b if a == name else a]["pos"]) - c).to_tuple())) for a, b in edges if name in (a, b)]


def _back(halls, edges, name):
    ms = _mouths(halls, edges, name)
    return math.atan2(-sum(math.sin(m) for m in ms), -sum(math.cos(m) for m in ms))


def _far_angle(halls, edges, name, avoid=()):
    """Rumo (rad) do salão mais longe das bocas (e dos rumos de `avoid`)."""
    ms = _mouths(halls, edges, name) + list(avoid)
    return max((math.radians(g) for g in range(0, 360, 10)),
               key=lambda a: min(abs(math.atan2(math.sin(a - m), math.cos(a - m))) for m in ms))


def _points(spec, hall, back, polys):
    x, y = hall["pos"]
    r = hall["r"]
    P = lambda f, a: [round(x + math.cos(a) * r * f, 2), round(y + math.sin(a) * r * f, 2)]
    kind = spec[0]
    if kind == "center":
        return [[x, y]]
    if kind == "back":
        return [P(spec[1], back)]
    if kind == "ring":
        _, n, f, off = spec
        return [P(f, back + math.radians(off) + math.tau * k / n) for k in range(n)]
    if kind == "lanes":
        _, n, half = spec
        u = Vector((math.cos(back), math.sin(back)))
        v = Vector((-u.y, u.x))
        out = []
        for k in range(n):
            o = 0.0 if n == 1 else (-half + 2.0 * half * k / (n - 1)) * r
            L = math.sqrt(max(1.0, (r * 0.94) ** 2 - o * o))
            a, b = Vector((x, y)) + v * o - u * L, Vector((x, y)) + v * o + u * L
            out.append([round(a.x, 2), round(a.y, 2), round(b.x, 2), round(b.y, 2)])
        return out
    if kind == "spokes":
        _, n, f0, f1 = spec
        return [P(f0, back + math.tau * k / n) + P(f1, back + math.tau * k / n) for k in range(n)]
    if kind == "corridor":
        _, key, n = spec
        poly = polys[key]
        return [_r2(poly[int((len(poly) - 1) * (k + 1) / (n + 1))]) for k in range(n)]
    raise ValueError(spec)


def build_one(did, g, export=False):
    import theme_dg_dress
    short = g["short"]
    halls = {k: {"pos": (float(v[0]), float(v[1])), "r": float(v[2]), "role": v[3], "floor": dg._tone(g["floor"], ROLE_TONE[v[3]])}
             for k, v in g["halls"].items()}
    edges = [tuple(e) for e in g["edges"]]
    sec_from = g["secret_from"]
    hub = halls["hub"]
    hc = Vector(hub["pos"])
    ang = lambda n: math.atan2(halls[n]["pos"][1] - hc.y, halls[n]["pos"][0] - hc.x)
    mid_ang = lambda a, b: math.atan2(math.sin(a) + math.sin(b), math.cos(a) + math.cos(b))
    a_out = mid_ang(ang("galeria"), ang("boss_w"))               # portal de saída: entre a boca do sul e a do atalho oeste
    a_echo = mid_ang(ang("galeria"), ang("boss_e"))              # eco: do outro lado da boca do sul
    out = Vector((math.cos(a_out), math.sin(a_out)))
    exit_pos = _r2(hc + out * (hub["r"] - 3.0))
    entry = _r2(Vector(exit_pos) - out * ENTRY_GAP)
    echo = _r2(hc + Vector((math.cos(a_echo), math.sin(a_echo))) * (hub["r"] - 4.5))
    ground = g.get("ground", g["floor"])
    z = Zone(did, size=MAP_SIZE, rim=(RIM_R, 3.0, 2.0, 1.5), seed=g["seed"], spawn=tuple(entry), palette={
        "cliff_rock": g["rock"], "cliff_rock_d": tuple(c * 0.75 for c in g["rock"]), "cliff_grass": tuple(min(1.0, c * 1.1) for c in g["rock"]),
        "hill_grass": tuple(g["top"]), "road": g["floor"], "street": g["floor"], "snow": (0.93, 0.95, 0.98),
    })
    z.data["portals"].append({"id": "tdg_exit", "pos": list(exit_pos), "radius": 2.0, "target_map": g["entrance"],
                              "target_pos": [0.0, 0.0], "label": "Sair da masmorra"})
    z.block(exit_pos, 7)
    # ---- corredores e portas ----
    doors = {_key("boss_w", "hub"): "shortcut", _key("boss_e", "hub"): "shortcut", _key("boss_n", "hub"): "shortcut",
             _key("hub", "galeria"): "seal", _key(sec_from, "secreta"): "secret"}
    polys, corridors, mids, door_at = {}, [], {}, {}
    for i, (a, b) in enumerate(edges):
        (ax, ay), (bx, by) = halls[a]["pos"], halls[b]["pos"]
        key = _key(a, b)
        bend = g["bends"].get(key, 0.0)
        mid = ((ax + bx) / 2 + (by - ay) * bend, (ay + by) / 2 - (bx - ax) * bend)
        w = SEAL_ROAD_W if doors.get(key) == "seal" else CORRIDOR_W
        poly = z.road("corredor_%d" % i, [(ax, ay), mid, (bx, by)], w=w, end_clearing=False)
        polys[key] = poly
        mids[key] = _r2(mid)
        cp, ct = dg._choke(poly, Vector((ax, ay)), halls[a]["r"], Vector((bx, by)), halls[b]["r"])
        corridors.append({"a": a, "b": b, "mid": mids[key], "choke": [round(cp.x, 2), round(cp.y, 2), round(along(-ct.y, ct.x), 1)],
                          "len": round(dg._poly_len(poly), 1), "w": w, "shortcut": doors.get(key) == "shortcut"})
        if key in doors:
            door_at[key] = (cp, ct, SEAL_W if doors[key] == "seal" else DOOR_W)
    for name, hall in halls.items():
        x, y = hall["pos"]
        z.plaza(name, (x, y), hall["r"], "road")
        bd._room_dress(z, name, hall, halls, edges)
        z.block((x, y), hall["r"] + 4.3)

    def at_point(at):
        if ">" not in at:
            return halls[at]["pos"]
        if "@" in at:
            key, f = at.split("@")
            poly = polys[key]
            return _r2(poly[int((len(poly) - 1) * float(f))])
        return mids[at]

    # ---- bandos (na ordem da rota) ----
    packs = []
    for n, (wing, at, mobs, patrol) in enumerate(g["packs"], 1):
        pos = _r2(at_point(at))
        notable = mobs[0][0] + "_n" if n >= NOTABLE_FROM else None
        route = None
        if patrol:                                                # ronda pelo corredor, de boca a boca
            a, b = at.split(">")
            poly = polys[at]
            ia = next(i for i, p in enumerate(poly) if (p - Vector(halls[a]["pos"])).length >= halls[a]["r"] + 1.0)
            ib = next(i for i in range(len(poly) - 1, -1, -1) if (poly[i] - Vector(halls[b]["pos"])).length >= halls[b]["r"] + 1.0)
            route = [_r2(poly[ia]), pos, _r2(poly[ib]), pos]
        idx = []
        for k, (mob, cnt) in enumerate(mobs + ([(notable, 1)] if notable else [])):
            idx.append(len(z.data["spawners"]))
            z.spawner(mob, pos[0], pos[1], PACK_R, cnt, RESPAWN_NEVER, route=route if k == 0 else None)
        p = {"id": "p%02d" % n, "at": at.split("@")[0], "pos": pos, "spawners": idx, "notable": bool(notable), "order": n,
             "wing": wing, "patrol": bool(patrol)}
        if route:
            p["route"] = route
        packs.append(p)
    # ---- chefes: uma vaga por salão; conselho = 3 no mesmo encontro ----
    bosses, slot_ids = [], {}
    for enc, slot in enumerate(SLOTS, 1):
        hname = SLOT_HALL[slot]
        hx, hy = halls[hname]["pos"]
        sid = "tdg_%s_%s" % (short, slot)
        slot_ids[slot] = sid
        halls[hname]["boss"] = sid
        if slot in g["council"]:
            bk = _back(halls, edges, hname)
            members = [(sid + "_" + "abc"[k], _r2((hx + math.cos(bk + math.tau * k / 3) * COUNCIL_R, hy + math.sin(bk + math.tau * k / 3) * COUNCIL_R)))
                       for k in range(3)]
        else:
            members = [(sid, [hx, hy])]
        for bid, pos in members:
            bosses.append({"order": len(bosses) + 1, "encounter": enc, "slot": slot, "hall": hname, "id": bid,
                           "spawner": len(z.data["spawners"]), "pos": pos})
            z.spawner(bid, pos[0], pos[1], 2, 1, RESPAWN_NEVER)
    ids_of = lambda slot: [b["id"] for b in bosses if b["slot"] == slot]
    # ---- borda e o que sela as alas ----
    if g["fill"] == "rock":
        z.cliffs(snow=short == "frost")
    else:
        _rim_collide(z)
    _fill(z, did, g["fill"])
    z.data["hangouts"] = []
    walk = lambda route: round(sum(dg._poly_len(polys.get(_key(a, b)) or polys[_key(b, a)]) for a, b in zip(route, route[1:])), 1)
    door = lambda key: [round(door_at[key][0].x, 2), round(door_at[key][0].y, 2),
                        round(along(-door_at[key][1].y, door_at[key][1].x), 1), door_at[key][2]]
    wing_ids = ids_of("west") + ids_of("east") + ids_of("north")
    gates, shortcuts = [], []
    for slot in ("west", "east", "north"):
        a = SLOT_HALL[slot]
        gates.append({"id": "gate_" + slot, "kind": "shortcut", "from": a, "to": "hub", "after_ids": ids_of(slot),
                      "need": len(ids_of(slot)), "choke": door(_key(a, "hub"))})
        shortcuts.append({"from": a, "to": "hub", "after_boss": SLOTS.index(slot) + 1, "choke": door(_key(a, "hub"))})
    sk = _key("hub", "galeria")
    seal = {"edge": ["hub", "galeria"], "pos": door(sk)[:2], "width": SEAL_W, "rot": door(sk)[2]}
    # `need` conta ENCONTROS (alas), não ids: o conselho de uma ala são 3 ids e vale 1
    gates.append({"id": "gate_seal", "kind": "seal", "from": "hub", "to": "galeria", "after_ids": wing_ids, "need": SEAL_NEED,
                  "need_unit": "wings", "after_slots": ["west", "east", "north"], "choke": door(sk)})
    ck = _key(sec_from, "secreta")
    gates.append({"id": "gate_secret", "kind": "secret", "from": sec_from, "to": "secreta", "after_ids": wing_ids, "need": 3,
                  "need_unit": "wings", "after_slots": ["west", "east", "north"], "needs_object": True, "choke": door(ck)})
    dng = {
        "halls": {n: [h["pos"][0], h["pos"][1], h["r"], h["role"]] for n, h in halls.items()},
        "route": list(ROUTE), "edges": [list(e) for e in edges], "shortcuts": shortcuts, "gates": gates, "seal": seal,
        "packs": packs, "bosses": bosses,
        "path_len_m": walk(ROUTE), "path_len_main_m": walk(ROUTE_MAIN), "path_len_direct_m": walk(ROUTE_DIRECT),
        "path_len_one_wing_m": walk(ROUTE_MAIN),
        "wing_len_m": {k: walk(v) for k, v in WING_ROUTE.items()},
        "corridors": corridors,
    }
    # ---- pontos de mecânica, evento, objeto secreto ----
    hints = []
    for slot in SLOTS:
        hname = SLOT_HALL[slot]
        hall = halls[hname]
        bk = _back(halls, edges, hname)
        hint = {"id": slot_ids[slot], "slot": slot, "hall": hname, "pos": _r2(hall["pos"]), "arena_r": hall["r"],
                "clear_r": round(hall["r"] * CLEAR, 1), "back": round(math.degrees(bk), 1)}
        if slot in g["council"]:
            hint["ids"] = ids_of(slot)
        for name, spec in g["hints"][slot].items():
            hint[name] = [b["pos"] for b in bosses if b["slot"] == slot] if name == "council" else _points(spec, hall, bk, polys)
        hints.append(hint)
    ev = g["event"]
    eh = halls[ev["hall"]]
    ebk = _back(halls, edges, ev["hall"])
    event = {"kind": ev["kind"], "hall": ev["hall"], "at": _r2(eh["pos"]), "r": eh["r"]}
    for name, spec in ev["points"].items():
        event[name] = _points(spec, eh, ebk, polys)
    for k, v in ev.items():
        if k not in ("kind", "hall", "points"):
            event[k] = v
    oh = halls[g["object"]["hall"]]
    oa = _far_angle(halls, edges, g["object"]["hall"])
    obj = _r2((oh["pos"][0] + math.cos(oa) * oh["r"] * 0.8, oh["pos"][1] + math.sin(oa) * oh["r"] * 0.8))
    look = Vector(entry) - Vector(echo)
    ctx = {"g": g, "short": short, "entry": entry, "exit": exit_pos, "out": (out.x, out.y), "echo": echo,
           "doors": [{"key": k, "kind": doors[k], "pos": (v[0].x, v[0].y), "t": (v[1].x, v[1].y), "width": v[2]} for k, v in door_at.items()],
           "packs": packs, "bosses": bosses, "hints": {h["slot"]: h for h in hints}, "event": event,
           "object": obj, "object_kind": g["object"]["kind"], "object_hall": g["object"]["hall"], "object_ang": oa,
           "glow": g["glow"], "polys": polys, "back": lambda n: _back(halls, edges, n), "secret_from": sec_from}
    theme_dg_dress.DRESS[g["dress"]](z, halls, edges, ctx)
    sec = halls["secreta"]
    z.data["boss_hint"] = hints
    z.data["dungeon"] = dng
    z.data["theme_dg"] = {
        "id": did, "short": short, "name": g["name"], "levels": list(g["levels"]),
        "entrance": {"map": g["entrance"], "portal": "tdg_" + short, "pos": None, "provisional": True},
        "arrive": entry, "exit": exit_pos, "exit_portal": "tdg_exit",
        "echo_npc": [echo[0], echo[1], round(math.degrees(math.atan2(look.x, look.y)), 1)],
        "wings": {slot: dict({"hall": SLOT_HALL[slot], "boss": slot_ids[slot], "halls": WING_ROUTE[slot][1:],
                              "len_m": dng["wing_len_m"][slot]}, **({"council": ids_of(slot)} if slot in g["council"] else {}))
                  for slot in ("west", "east", "north")},
        "seal": {"at": seal["pos"], "gate": "gate_seal", "need": SEAL_NEED, "width": SEAL_W, "rot": seal["rot"]},
        "hall": dict({"hall": "salao", "boss": slot_ids["hall"], "pos": _r2(halls["salao"]["pos"]), "r": halls["salao"]["r"], "gallery": "galeria"},
                     **({"council": ids_of("hall")} if "hall" in g["council"] else {})),
        "final": {"hall": "final", "boss": slot_ids["final"], "pos": _r2(halls["final"]["pos"]), "r": halls["final"]["r"], "antechamber": "antessala"},
        "secret": {"room": "secreta", "pos": _r2(sec["pos"]), "r": sec["r"], "boss": slot_ids["secret"], "object": obj,
                   "object_kind": g["object"]["kind"], "object_hall": g["object"]["hall"], "door": door(ck), "gate": "gate_secret", "from": sec_from},
        "event": event,
        "shortcuts": [{"from_boss": slot_ids[slot], "gate": "gate_" + slot, "hall": SLOT_HALL[slot], "to": "hub"} for slot in ("west", "east", "north")],
        "patrols": [{"pack": p["id"], "route": p["route"]} for p in packs if p["patrol"]],
        "families": ["tdg_%s_%s" % (short, f) for f in g["families"]],
        "catalog_hint": {"name": g["name"], "ground": [round(c * 0.8, 2) for c in ground], "ambient": list(g["ambient"]), "sun": g["sun"],
                         "music": g["music"], "note": "ground = loading_art.ZONES[<id>]['ground'] (o _check_loading_art compara com MapDef.ground_color)"},
    }
    z.cam_game = tuple(hub["pos"])
    data = z.finish(export, poi=halls["final"]["pos"], ground=tuple(c * 0.8 for c in ground))
    print("tdg", did, "saloes:", len(halls), "corredores:", len(edges), "bandos:", len(packs),
          "monstros:", sum(s["count"] for s in data["spawners"]), "colisores:", len(data["obstacles"]),
          "caminho:", dng["path_len_m"], "2 alas:", dng["path_len_main_m"], "direto:", dng["path_len_direct_m"], "alas:", dng["wing_len_m"])
    return data


def shots(data, out_dir, did):
    """Fotos de revisão: de cima (ortográfica) e a câmera do jogo (52 graus, 24 m) no hub, numa ala, nas arenas e nas portas."""
    import render_views
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    d = data["dungeon"]
    t = data["theme_dg"]
    spots = {n: tuple(h[:2]) for n, h in d["halls"].items() if n in ("hub", "w2", "e1", "n1", "boss_w", "boss_e", "boss_n", "salao", "final", "secreta", "antessala")}
    spots["selo"] = tuple(d["seal"]["pos"])
    spots["porta_secreta"] = tuple(t["secret"]["door"][:2])
    spots["atalho_oeste"] = tuple(d["shortcuts"][0]["choke"][:2])
    spots["objeto"] = tuple(t["secret"]["object"])
    spots["corredor"] = tuple(d["packs"][1]["pos"])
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
    bpy.data.objects["CAM_top"].data.ortho_scale = 2.0 * (RIM_R + 8.0)
    render_views.render(out_dir, did, cams=("CAM_top",), size=1600)
    render_views.render(out_dir, did, cams=tuple(cams), size=900)


def build(export=False, only=None, shots_dir=None, dump_dir=None):
    for did, g in THEME_DG.items():
        if only and did not in only:
            continue
        data = build_one(did, g, export)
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
        print("build_theme_dg: passe --only=<um id> (um mapa por processo)")
    else:
        build(export="--export" in args, only=only, shots_dir=sdir, dump_dir=ddir)
