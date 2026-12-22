"""Keep only the clauses and steps an LRAT proof really uses. usage: trim.py SRC DST MOD REM"""
import gzip, lzma, os, sys
src, dst, mod, rem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(dst, exist_ok=True)
for k in range(rem, 330, mod):
    if os.path.exists(f"{dst}/{k}.lrat.xz") or not os.path.exists(f"{src}/{k}.txt"): continue
    with gzip.open(f"{src}/{k}.cnf.gz", "rt") as f:
        head = f.readline().split(); cls = f.read().splitlines()
    n = len(cls); steps = []
    with gzip.open(f"{src}/{k}.lrat.gz", "rt") as f:
        for l in f:
            a = l.split()
            if a[1] == "d": continue
            z = a.index("0"); steps.append((int(a[0]), a[1:z], list(map(int, a[z + 1:-1]))))
            if z == 1: break
    if not steps or steps[-1][1]: print("sin clausula vacia", k); continue
    used = {steps[-1][0]}
    for i, c, h in reversed(steps):
        if i in used: used.update(h)
    new = {}; core = []
    for i in range(1, n + 1):
        if i in used: core.append(cls[i - 1]); new[i] = len(core)
    out = []; m = len(core)
    for i, c, h in steps:
        if i in used:
            m += 1; new[i] = m; out.append(" ".join([str(m), *c, "0", *(str(new[x]) for x in h), "0"]))
    p = lzma.PRESET_DEFAULT
    for nam, t in ((f"{k}.cnf.xz", f"p cnf {head[2]} {len(core)}\n" + "\n".join(core) + "\n"), (f"{k}.lrat.xz", "\n".join(out) + "\n")):
        with lzma.open(f"{dst}/{nam}.part", "wb", preset=p) as f: f.write(t.encode())
        os.replace(f"{dst}/{nam}.part", f"{dst}/{nam}")
    print(k, n, "->", len(core), "clausulas;", len(steps), "->", len(out), "pasos", flush=True)
