"""Resume as linhas SINK do mob_wave_check.py --survey por clipe.  python summarize.py <survey_all.txt> [limite m]"""
import sys, re, collections
lim = float(sys.argv[2]) if len(sys.argv) > 2 else 0.03
IDLE_REF = ("dash", "atk_charge", "jump")
by = collections.defaultdict(list)
models = set()
for ln in open(sys.argv[1], encoding="utf-8"):
    p = ln.split()
    if len(p) < 6 or not p[3].startswith("end="):
        continue
    model, clip = p[1], p[2]
    kv = dict(x.split("=", 1) for x in p[3:] if "=" in x)
    R = [float(x) for x in kv["R"].split(",")]
    L = [float(x) for x in kv["L"].split(",")]
    ref = [float(x) for x in kv["ref"].split("/")]
    idle = [float(x) for x in kv["idle"].split("/")]
    models.add(model)
    w = float(kv["worst"])
    if clip in IDLE_REF:          # chão = idle (mob_wave.PLANT_IDLE_REF); arquivo sem vsidle (levantamento de antes): conta dos cm arredondados
        w = float(kv["vsidle"]) if "vsidle" in kv else min(0.0, min(ref[0] + min(R) / 100.0 - idle[0], ref[1] + min(L) / 100.0 - idle[1]))
    by[clip].append((w, model, int(kv["quadro"]), max(max(R), max(L)) / 100.0, max(abs(ref[0] - idle[0]), abs(ref[1] - idle[1]))))
print("modelos", len(models), "limite", lim)
print("%-18s %4s %5s %8s %8s %-26s %6s %8s %8s" % ("clipe", "mod", ">lim", "pior", "mediana", "pior modelo", "quadro", "sobe max", "ref-idle"))
tot = 0
for clip in sorted(by, key=lambda c: min(x[0] for x in by[c])):
    rows = sorted(by[clip])
    n = sum(1 for r in rows if r[0] < -lim)
    tot += n
    print("%-18s %4d %5d %8.3f %8.3f %-26s %6d %8.3f %8.3f" % (clip, len(rows), n, rows[0][0], rows[len(rows) // 2][0], rows[0][1], rows[0][2], max(r[3] for r in rows), max(r[4] for r in rows)))
print("pares modelo-clipe acima do limite:", tot, "| fora die/run/idle:", sum(1 for c in by if c not in ("die", "run", "idle") for r in by[c] if r[0] < -lim),
      "pior fora die/run/idle: %.3f" % min(r[0] for c in by if c not in ("die", "run", "idle") for r in by[c]))
