"""Portais do Ato IV para mapas que ainda não estão no MapsCatalog (GDD ato4-enxame-50-55 §2.1). Mesmo contrato do
act3_ready.py: os builds gravam a passagem em data["future_portals"]; quando o mapa entra no catálogo, o id dele vai em
`READY` e a passagem vira portal de verdade, pelo build (`promote(z.data)` antes do `z.finish`) ou sem refazer a zona:

    python tools/blender/zones/act4_ready.py [--apply]

Sem bpy. O portão (nível, missões) de cada portal fica no MapsCatalog.PORTAL_GATES; o que o build sabe vai em
data["portal_gate_hint"][<id>] (`level`, `if`).
"""
import json
import os
import sys

# mapa de destino -> ponto de chegada nele (o `target_pos` do portal).
ARRIVE = {
    "city_semeadura": (-47.8, -73.6),    # build_semeadura imprime "BACK lumeria" (garganta nor-noroeste do Forte)
    "field_living": (-93.4, 0.0),        # build_living_fields imprime "BACK field_living" (chegada oeste dos Campos Vivos)
    "field_spore": (0.0, -90.9),         # build_spore_wood imprime "BACK field_spore" (chegada norte da Mata de Esporos)
    "dg_brood": (0.0, 44.0),             # masmorras: places.DUNGEON_ARRIVE (o mapa é do WP6/WP7)
    "dg_digest": (0.0, 44.0),
    "hive_core": (0.0, 96.5),            # build_hive_core: `spawn` do JSON (chegada sul, na Boca)
    "hive_heart": (0.0, 44.0),           # places.DUNGEON_ARRIVE
}
# mapas já registrados no MapsCatalog (WP5 liga aqui e roda este arquivo com --apply)
READY = ("city_semeadura", "field_living", "field_spore", "dg_brood", "dg_digest", "hive_core", "hive_heart")      # WP5 + WP6 (2026-11-28)
ZONES = ("city_lumeria", "city_semeadura", "field_living", "field_spore", "hive_core")
ROOT = os.environ.get("RAGNAEX_ROOT", os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))).replace("\\", "/")


def promote(data, ready=None):
    """Passa para data["portals"] cada future_portal cujo mapa está em `ready` (padrão READY). Devolve os ids movidos."""
    ready = READY if ready is None else ready
    moved, keep = [], []
    for p in data.get("future_portals", []):
        if p["target_map"] not in ready or p["target_map"] not in ARRIVE:
            keep.append(p)
            continue
        data["portals"].append({"id": p["id"], "pos": list(p["pos"]), "radius": 2.0, "target_map": p["target_map"],
                                "target_pos": list(ARRIVE[p["target_map"]]), "label": p["label"]})
        hint = {k: p[k] for k in ("level", "if", "quest") if k in p}
        if hint:
            data.setdefault("portal_gate_hint", {})[p["id"]] = hint
        moved.append(p["id"])
    if "future_portals" in data:
        data["future_portals"] = keep
    return moved


def main(argv):
    apply = "--apply" in argv
    for zone in ZONES:
        path = "%s/data/zones/%s.json" % (ROOT, zone)
        if not os.path.exists(path):
            print("sem arquivo:", path)
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        moved = promote(data)
        print("%s: %s" % (zone, moved or "nada a mover"))
        if moved and apply:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            print("  gravado:", path)


if __name__ == "__main__":
    main(sys.argv[1:])
