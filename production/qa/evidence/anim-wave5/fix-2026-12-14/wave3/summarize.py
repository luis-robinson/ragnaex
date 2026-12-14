"""Resume as linhas WPN (arma/escudo/adereço abaixo do chão) e FLOAT (os dois pés no ar) do mob_wave_check.py --survey.
python summarize.py <survey_all.txt> [wpn|float|models]"""
import sys, collections
mode = sys.argv[2] if len(sys.argv) > 2 else "wpn"
LIM_W, LIM_F = -0.005, 0.02
wpn = collections.defaultdict(dict)      # modelo -> clipe -> (min, quadro, peça, osso, abaixo)
flo = collections.defaultdict(list)      # clipe -> [(max, modelo, quadro, quadros)]
held = {}
for ln in open(sys.argv[1], encoding="utf-8"):
    p = ln.split()
    if not p:
        continue
    kv = dict(x.split("=", 1) for x in p[3:] if "=" in x)
    if p[0] == "HELD":
        held[p[1]] = p[2:]
    elif p[0] == "WPN":
        wpn[p[1]][p[2]] = (float(kv["min"]), int(kv["quadro"]), kv["peca"], kv["osso"], int(kv["abaixo"]))
    elif p[0] == "FLOAT":
        flo[p[2]].append((float(kv["max"]), p[1], int(kv["quadro"]), int(kv["quadros"])))
if mode == "wpn":
    by = collections.defaultdict(list)
    for m, d in wpn.items():
        for c, r in d.items():
            by[c].append((r[0], m, r[1], r[2], r[4]))
    print("modelos com peça na mão: %d de %d | limite %.3f m" % (sum(1 for h in held.values() if h != ["-"]), len(held), LIM_W))
    print("%-16s %4s %5s %8s %-26s %6s %s" % ("clipe", "mod", "<lim", "pior", "pior modelo", "quadro", "peça"))
    tot = totnd = 0
    for c in sorted(by, key=lambda c: min(by[c])[0]):
        rows = sorted(by[c])
        n = sum(1 for r in rows if r[0] < LIM_W)
        tot += n
        totnd += n if c != "die" else 0
        print("%-16s %4d %5d %8.3f %-26s %6d %s" % (c, len(rows), n, rows[0][0], rows[0][1], rows[0][2], rows[0][3]))
    worst = min((r[0] for c in by if c != "die" for r in by[c]), default=0.0)
    print("pares modelo-clipe com peça abaixo do chão: %d | fora o die: %d (pior %.3f) | modelos fora o die: %d" % (
        tot, totnd, worst, sum(1 for m, d in wpn.items() if any(r[0] < LIM_W for c, r in d.items() if c != "die"))))
elif mode == "models":
    for m in sorted(wpn, key=lambda m: min([r[0] for c, r in wpn[m].items() if c != "die"] or [0])):
        bad = sorted((r[0], c, r[2]) for c, r in wpn[m].items() if c != "die" and r[0] < LIM_W)
        if bad:
            print("%-26s %2d clipes pior %.3f %-14s | %s" % (m, len(bad), bad[0][0], bad[0][1], " ".join("%s:%.2f" % (c, z) for z, c, _p in bad)), "|", ",".join(sorted({p for _z, _c, p in bad})))
else:
    print("limite %.2f m (os DOIS pés acima da guarda)" % LIM_F)
    print("%-16s %4s %5s %8s %8s %-26s %6s" % ("clipe", "mod", ">lim", "pior", "mediana", "pior modelo", "quadro"))
    tot = 0
    for c in sorted(flo, key=lambda c: -max(flo[c])[0]):
        rows = sorted(flo[c], reverse=True)
        n = sum(1 for r in rows if r[0] > LIM_F)
        tot += n
        print("%-16s %4d %5d %8.3f %8.3f %-26s %6d" % (c, len(rows), n, rows[0][0], rows[len(rows) // 2][0], rows[0][1], rows[0][2]))
    print("pares modelo-clipe acima do limite:", tot)
