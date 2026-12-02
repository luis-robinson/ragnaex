"""Peças de DADOS comuns aos dois campos do Ato V, "O Tributo" (Campos de Cinza e Forjas de Bronze; GDD
ato5-tributo-55-60 §2, §3, §7.2): chegada, graus por estágio nos spawners (Votivo -> Ungido), altares do Tributo com a
guarda, ondas do Tributo (`tribute_min`), conta de vivos e a conferência dos 30 m dos altares. As peças visuais ficam em
act5_dress.py.

Ids de monstro são PROVISÓRIOS (o WP3 define os de verdade; o WP5 troca pelo mapa `monster_hint` de cada JSON):
  <família>_g1 (Votivo, `unless hx5_arena`) / <família>_g2 (Ungido, `if hx5_arena`): GDD D4.
  FAMILIES: lâmina, porta-estandarte, cão de brasa, rubro bruto, fundido (só Forjas), carrasco.
  ALTAR_ID: o Altar do Tributo (MonsterDef.tribute_altar = {"mother": false}); os chefes de campo são altar-mãe.
  ECHOES: Ecos Votivos (limiares 25 e 75 do Tributo; spawner com `monster_ids` + `tribute_min`, chaves do WP-T).

Pilha de planos do chão dos dois campos (mm): manchas do vale 0,8/1,6/2,4 · crateras / lajes 3,2 (miolo 3,6) · trincheira
4,4 · manchas de POI e arenas 5,2 (tons da arena 5,6) · chão dos lugares 6,0 · fuligem dos altares 6,6 · calor da escória
7,1 · margem do rio 8,0 · crosta da escória 9,2 · acostamento 9,8 · trilha 10,8 · veios de escória 11,2 · estrada 12 ·
largos 14 · escória (rio) 20.
"""
import math
import os

from mathutils import Vector

Y_MOTTLE, Y_CRATER, Y_CRATER_IN, Y_TRENCH, Y_PATCH, Y_ARENA, Y_PLACE, Y_SOOT, Y_HEAT, Y_VEIN = \
    0.0008, 0.0032, 0.0036, 0.0044, 0.0052, 0.0056, 0.0060, 0.0066, 0.0071, 0.0112
LINE_Q, ARENA_Q, FOUNDRY_Q, CHAMPION_Q, EPILOGUE_Q = "hx5_line", "hx5_arena", "hx5_foundry", "hx5_champion", "hx5_epilogue"
FAMILIES = {"blade": "votive_blade", "bearer": "votive_bearer", "hound": "ember_hound", "brute": "rubro_brute",
            "molten": "votive_molten", "headsman": "votive_headsman"}
ALTAR_ID = "tribute_altar"
ECHOES = ["votive_echo_death_knight", "votive_echo_elf_king", "votive_echo_ghar", "votive_echo_kragmar",
          "votive_echo_prima_donna", "votive_echo_thresher"]
ALTAR_RESPAWN_S, ALTAR_SAFE_R = 120.0, 30.0          # Balance.TRIBUTE_ALTAR_RESPAWN_S / TRIBUTE_ALTAR_SAFE_R (espelho)
VOTIVE_MULT = 1.6 * 0.8                               # Balance.SPAWN_COUNT_MULT x mod "votivo" (GDD §3: x0,8 monstros)
GRADES = (("g1", {"unless": ARENA_Q}), ("g2", {"if": ARENA_Q}))


def polar(z, deg, inset):
    a = math.radians(deg)
    r = z.rim_r(a) - inset
    return (round(math.cos(a) * r, 1), round(math.sin(a) * r, 1))


def _merge(when, extra):
    """Junta duas condições de estágio ({"if": q, "unless": q|[q]}): as listas de `unless` somam."""
    out = dict(when or {})
    for k, v in (extra or {}).items():
        if k in out:
            a = out[k] if isinstance(out[k], list) else [out[k]]
            b = v if isinstance(v, list) else [v]
            out[k] = a + [q for q in b if q not in a]
        else:
            out[k] = v
    return out


def graded(z, family, x, zz, r, n, respawn, route=None, when=None, **extra):
    """Um ponto, uma família, um spawner por grau: Votivo (`unless hx5_arena`) e Ungido (`if hx5_arena`). `extra` = chaves
    a mais no spawner (ex. tribute_min=50). Só um vale por vez (o `if`/`unless` é lido no nascimento, GDD §2.4)."""
    for suf, w in GRADES:
        d = {"monster_id": "%s_%s" % (FAMILIES[family], suf), "pos": [x, zz], "radius": r, "count": n, "respawn": respawn}
        d.update(_merge(w, when))
        d.update(extra)
        if route:
            d["route"] = [[round(p[0], 2), round(p[1], 2)] for p in route]
        z.data["spawners"].append(d)


def altars(z, pts, guards=2):
    """Altares do Tributo: pts = [(x, z, quest que o tira | None)]. Todo altar seca em S4 (`unless hx5_champion`); os que
    têm quest somem antes (S3). Cada um: spawner próprio (respawn 120 s) + 2 Lâminas de guarda no mesmo ponto, com a mesma
    condição. Devolve a lista para data["altar_hints"]."""
    out = []
    for i, (x, zz, q) in enumerate(pts):
        gone = [q, CHAMPION_Q] if q else CHAMPION_Q
        z.spawner(ALTAR_ID, x, zz, 1.0, 1, ALTAR_RESPAWN_S, when={"unless": gone})
        graded(z, "blade", x, zz, 4.5, guards, 40.0, when={"unless": gone})
        z.block((x, zz), 6.0)
        out.append({"id": "altar_%d" % (i + 1), "pos": [x, zz], "unless": gone, "guards": guards, "respawn": ALTAR_RESPAWN_S})
    return out


def wave(z, tribute_min, x, zz, r=4.0, n=1, family=None, ids=None, route=None, respawn=90.0, when=None):
    """Onda do Tributo (spawner que só nasce com o medidor >= tribute_min; WP-T): família graduada ou `ids` (sorteio)."""
    if family:
        return graded(z, family, x, zz, r, n, respawn, route=route, when=when, tribute_min=tribute_min)
    d = {"monster_id": ids[0], "monster_ids": list(ids), "pos": [x, zz], "radius": r, "count": n, "respawn": respawn, "tribute_min": tribute_min}
    d.update(when or {})
    if route:
        d["route"] = [[round(p[0], 2), round(p[1], 2)] for p in route]
    z.data["spawners"].append(d)


def live_count(z, quests=(), mult=VOTIVE_MULT, tribute=0):
    """Vivos no estágio `quests` (ids feitos) com o medidor em `tribute`; altar e chefe contam 1."""
    done = set(quests)
    ids = lambda v: v if isinstance(v, list) else [v]
    n = 0
    for s in z.data["spawners"]:
        if "if" in s and not all(q in done for q in ids(s["if"])):
            continue
        if "unless" in s and any(q in done for q in ids(s["unless"])):
            continue
        if s.get("tribute_min", 0) > tribute:
            continue
        c = s["count"]
        n += int(math.ceil(c * mult)) if c > 1 else 1
    return n


def altar_conflicts(z, hints, safe):
    """GDD §7.2: nenhum altar a menos de 30 m de cristal, chegada de portal ou lugar com NPC. safe = [(nome, (x, z))]."""
    bad = []
    for h in hints:
        p = Vector(h["pos"])
        for name, q in safe:
            d = (p - Vector(q[:2])).length
            if d < ALTAR_SAFE_R:
                bad.append("%s a %.0f m de %s" % (h["id"], d, name))
    return bad


def stage_hide(z, env, table):
    """Só para a foto (depois do export): esconde os lotes `det_<tag>_` dos outros estágios. table = {estágio: (tags)}."""
    for o in z.coll.objects:
        if any(("det_%s_" % t) in o.name for t in table.get(os.environ.get(env, ""), ())):
            o.hide_render = True


def markers(z):
    """Vazios de leitura no Blender (fora da Collection: não vão para o GLB; a verdade é o JSON)."""
    import bpy
    from zone_lib import B

    def empty(name, p, kind="PLAIN_AXES", size=1.0):
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = kind
        e.empty_display_size = size
        e.location = B(p[0], p[1], 0.2)
        z.sc.collection.objects.link(e)

    d = z.data
    empty("SPAWN_player_01", d["spawn"], "ARROWS", 1.5)
    for nid, v in d["npcs"].items():
        empty("SPAWN_npc_" + nid, v[:2])
    for i, h in enumerate(d["hangouts"]):
        empty("SPAWN_hangout_%02d" % (i + 1), h, "CIRCLE", 1.0)
    for k, v in d.items():
        if k.startswith("arrive_from_"):
            empty("SPAWN_chegada_" + k[len("arrive_from_"):], v, "ARROWS", 1.5)
    for p in d.get("future_portals", []):
        empty("TRIG_portal_" + p["target_map"], p["pos"], "SPHERE", 2.0)
    for h in d.get("altar_hints", []):
        empty("SPAWN_altar_" + h["id"], h["pos"], "CONE", 1.5)


def poi_camera(env="ZONE_POI_DIST"):
    """Só para a foto: afasta a CAM_poi (padrão 24 m) para caber uma peça grande (marco). ZONE_POI_DIST=<m>."""
    import bpy
    dist = float(os.environ.get(env, "0") or 0)
    cam = bpy.data.objects.get("CAM_poi")
    if dist > 0 and cam is not None:
        off = Vector((0, -math.cos(math.radians(52)) * 24, math.sin(math.radians(52)) * 24))
        cam.location = (cam.location - off) + off * (dist / 24.0)
        cam.data.clip_end = max(cam.data.clip_end, dist * 6)
