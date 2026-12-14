"""Resumo de um json do swing_compare.py (antes = kit sem postura, depois = kit com a postura a medir).
    python summarize.py <rótulo>=<json> [...] [--top=8] [--played]
--played = só as combinações que o jogo toca (tira a arma que não manda no clipe: axe2h/claw fora do par de machados etc.)."""
import json, math, sys
top = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--top=")), 8)
for a in sys.argv[1:]:
    if a.startswith("--"):
        continue
    tag, path = a.split("=", 1)
    d = json.load(open(path, encoding="utf-8"))
    rows = d["all"]
    for r in rows:
        r["d"] = math.sqrt(sum(c * c for c in r["tip_shift"]))
    ds = sorted(r["d"] for r in rows)
    print("RESUMO %-10s linhas=%d media=%.3f mediana=%.3f pior=%.3f acima_0.10=%d acima_0.20=%d lado/tipo_mudou=%d" % (
        tag, len(ds), sum(ds) / len(ds), ds[len(ds) // 2], ds[-1], sum(x > 0.10 for x in ds), sum(x > 0.20 for x in ds), len(d["changed"])))
    for r in sorted(rows, key=lambda r: -r["d"])[:top]:
        print("   %-16s %-16s d=%.3f %s" % (r["clip"], r["piece"], r["d"], r["tip_shift"]))
