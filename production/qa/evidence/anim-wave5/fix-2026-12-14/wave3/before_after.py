"""Tabela antes/depois da 3ª passada.  python before_after.py > before_after.txt
antes = before/survey_all.txt (MOB_HELD=0 MOB_FLOAT=0), depois = after/survey_all.txt; verificações: duração, quadril e tornozelo."""
import collections

SKIP = ("die", "run", "idle", "jump", "fall", "land", "atk_leap", "pounce", "dash", "atk_charge", "atk_finisher")   # mob_wave.FLOAT_SKIP


def load(path):
    wpn, flo, sink, clips = {}, {}, {}, {}
    for ln in open(path, encoding="utf-8"):
        p = ln.split()
        if not p:
            continue
        kv = dict(x.split("=", 1) for x in p[3:] if "=" in x)
        if p[0] == "WPN":
            wpn[(p[1], p[2])] = (float(kv["min"]), kv["peca"], int(kv["abaixo"]))
        elif p[0] == "FLOAT":
            flo[(p[1], p[2])] = (float(kv["max"]), float(kv["sola"]), int(kv["quadros"]))
        elif p[0] == "SINK" and "H" in kv:
            sink[(p[1], p[2])] = (kv["end"], kv["H"], float(kv["worst"]))
        elif p[0] == "CLIPS":
            clips[p[1]] = " ".join(p[2:])
    return wpn, flo, sink, clips


bw, bf, bs, bc = load("before/survey_all.txt")
aw, af, as_, ac = load("after/survey_all.txt")
print("# 3ª passada (2026-12-14): arma/escudo/adereço da mão abaixo do chão e pés que flutuam, 106 humanoides")
print("# antes = a mesma árvore com MOB_HELD=0 MOB_FLOAT=0; depois = o que foi exportado")
print()
print("## Verificações")
print("clipes e durações iguais (linhas CLIPS):", bc == ac, "| modelos:", len(ac))
print("quadril por quadro igual em todos os clipes (H das linhas SINK):", all(bs[k][:2] == as_[k][:2] for k in bs), "| pares modelo-clipe:", len(bs))
print("pior descida do tornozelo contra o quadro 1 do clipe, fora die/run/idle e os de chão = idle (dash/atk_charge/jump): antes %.3f depois %.3f" % (
    min(v[2] for k, v in bs.items() if k[1] not in ("die", "run", "idle", "dash", "atk_charge", "jump")), min(v[2] for k, v in as_.items() if k[1] not in ("die", "run", "idle", "dash", "atk_charge", "jump"))))
print()
print("## 1. Peça da mão abaixo do chão (mínimo em m; <lim = modelos com a peça a mais de 5 mm sob o chão)")
print("%-14s %4s | %5s %8s | %5s %8s | pior modelo antes (peça)" % ("clipe", "mod", "<lim", "pior a", "<lim", "pior d"))
by = collections.defaultdict(list)
for (m, c), v in bw.items():
    by[c].append((v[0], m, v[1], aw[(m, c)][0]))
ta = td = 0
for c in sorted(by, key=lambda c: min(by[c])[0]):
    r = sorted(by[c])
    na = sum(1 for x in r if x[0] < -0.005)
    nd = sum(1 for x in r if x[3] < -0.005)
    if not na and not nd:
        continue
    if c != "die":
        ta += na
        td += nd
    print("%-14s %4d | %5d %8.3f | %5d %8.3f | %s (%s)%s" % (c, len(r), na, r[0][0], nd, min(x[3] for x in r), r[0][1], r[0][2], "   fora: o corpo deita e afunda" if c == "die" else ""))
ma = {m for (m, c), v in bw.items() if c != "die" and v[0] < -0.005}
md = {m for (m, c), v in aw.items() if c != "die" and v[0] < -0.005}
print("pares modelo-clipe fora o die: antes %d (em %d modelos) -> depois %d (em %d modelos)" % (ta, len(ma), td, len(md)))
print()
print("### por modelo (fora o die)")
print("# depois: o giro tem teto de 35 graus por quadro e não leva a peça para trás do tronco; o que sobra é resíduo aceito")
print("%-26s %6s %8s %-13s | %6s %8s %-13s" % ("modelo", "clipes", "pior a", "clipe", "clipes", "pior d", "clipe"))
for m in sorted(ma, key=lambda m: min(v[0] for (mm, c), v in bw.items() if mm == m and c != "die")):
    b = sorted((v[0], c) for (mm, c), v in bw.items() if mm == m and c != "die" and v[0] < -0.005)
    a = sorted((v[0], c) for (mm, c), v in aw.items() if mm == m and c != "die")
    print("%-26s %6d %8.3f %-13s | %6d %8.3f %-13s" % (m, len(b), b[0][0], b[0][1], sum(1 for x in a if x[0] < -0.005), a[0][0], a[0][1] if a[0][0] < -0.005 else "-"))
print()
print("### resíduo: pares modelo-clipe ainda abaixo do chão, por profundidade")
res = [v[0] for (m, c), v in aw.items() if c != "die" and v[0] < -0.005]
bef = [v[0] for (m, c), v in bw.items() if c != "die" and v[0] < -0.005]
for lo, hi in ((0.005, 0.05), (0.05, 0.15), (0.15, 0.3), (0.3, 0.6), (0.6, 9.0)):
    print("%.3f-%.2f m: antes %3d  depois %3d" % (lo, hi, sum(1 for x in bef if lo < -x <= hi), sum(1 for x in res if lo < -x <= hi)))
print()
print("## 2. Pés que flutuam (os DOIS pés acima da guarda; tornoz = tornozelo, sola = ponto mais baixo da malha do pé; m)")
print("%-14s %4s | %5s %7s %7s | %5s %7s %7s | %s" % ("clipe", "mod", ">2cm", "tornoz", "sola", ">2cm", "tornoz", "sola", "mediana da sola a -> d"))
by = collections.defaultdict(list)
for (m, c), v in bf.items():
    by[c].append((v[1], v[0], af[(m, c)][1], af[(m, c)][0]))
ta = td = 0
for c in sorted(by, key=lambda c: -max(by[c])[0]):
    r = by[c]
    na = sum(1 for x in r if x[0] > 0.02)
    nd = sum(1 for x in r if x[2] > 0.02)
    if not na and not nd:
        continue
    note = "   fora (FLOAT_SKIP)" if c in SKIP else ""
    if c not in SKIP:
        ta += na
        td += nd
    sa = sorted(x[0] for x in r)
    sd = sorted(x[2] for x in r)
    print("%-14s %4d | %5d %7.3f %7.3f | %5d %7.3f %7.3f | %.3f -> %.3f%s" % (c, len(r), na, max(x[1] for x in r), sa[-1], nd, max(x[3] for x in r), sd[-1], sa[len(sa) // 2], sd[len(sd) // 2], note))
print("pares modelo-clipe com a sola > 2 cm no ar, fora os clipes de FLOAT_SKIP: antes %d -> depois %d" % (ta, td))
print()
print("## 3. Clipes tratados (linhas ground_feet / clear_held de after/fix_log.txt: clipe:modelos)")
for tag in ("ground_feet", "clear_held"):
    c = collections.Counter()
    seen = set()
    for ln in open("after/fix_log.txt", encoding="utf-8"):
        p = ln.split()
        if p[0] == tag and (p[1], p[2]) not in seen:
            seen.add((p[1], p[2]))
            c[p[2]] += 1
    print(tag, "| modelos:", len({m for m, _c in seen}), "|", " ".join("%s:%d" % kv for kv in sorted(c.items(), key=lambda kv: -kv[1])))
