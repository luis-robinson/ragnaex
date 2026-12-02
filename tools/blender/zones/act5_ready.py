"""Portais do Ato V para mapas que ainda não estão no MapsCatalog (GDD ato5-tributo-55-60 §2.1). Mesmo contrato do
act4_ready.py: os builds gravam a passagem em data["future_portals"]; quando o mapa entra no catálogo, o id dele vai em
`READY` e a passagem vira portal de verdade, pelo build (`promote(z.data)` antes do `z.finish`) ou sem refazer a zona:

    python tools/blender/zones/act5_ready.py [--apply]

Sem bpy. O portão (nível, missões) de cada portal fica no MapsCatalog.PORTAL_GATES; o que o build sabe vai em
data["portal_gate_hint"][<id>] (`level`, `if`).
"""
import json
import os
import sys

# mapa de destino -> ponto de chegada nele (o `target_pos` do portal).
ARRIVE = {
    "city_concordia": (-48.4, 69.2),     # build_concordia imprime "BACK semeadura" (garganta sudoeste do Acampamento)
    "field_ash": (85.4, 18.2),           # build_ash_fields imprime "BACK field_ash" (garganta leste, rumo 102)
    "field_forge": (-22.4, 89.9),        # build_bronze_forges imprime "BACK field_forge" (garganta sul, rumo 194)
    "throne_citadel": (-41.3, 88.5),     # build_throne_citadel imprime "BACK throne_citadel" (garganta sul-sudoeste, rumo 205)
    "dg_arena": (0.0, 44.0),             # places.DUNGEON_ARRIVE (WP6): toda masmorra chega no mesmo ponto
    "dg_foundry": (0.0, 44.0),
    "throne_heart": (0.0, 44.0),         # raide (a Porta do Trono da throne_citadel, S4)
}
# chegada nas Forjas de quem volta da Cidadela do Trono (build_bronze_forges imprime "BACK throne_citadel")
FIELD_FORGE_THRONE_ARRIVE = (65.4, -65.4)
# chegada em city_semeadura de quem volta da Concórdia (build_semeadura imprime "BACK concordia": a porta norte)
SEMEADURA_NORTH_ARRIVE = (25.1, -89.9)
# chegada na Concórdia de quem volta de cada campo (o `arrive` das passagens do hub; some do JSON quando a passagem é promovida)
CONCORDIA_GATE_ARRIVE = {"to_field_ash": (-93.4, 0.0), "to_field_forge": (0.0, -92.9)}
# mapas já registrados no MapsCatalog (WP5 liga aqui e roda este arquivo com --apply)
READY = ("city_concordia", "field_ash", "field_forge", "dg_arena", "dg_foundry", "throne_citadel", "throne_heart")
ZONES = ("city_semeadura", "city_concordia", "field_ash", "field_forge", "throne_citadel")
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
