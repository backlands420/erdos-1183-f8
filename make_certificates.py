"""Runs solver.py on the 330 cases, records every clause and asks CaDiCaL for an LRAT proof of each CNF.
usage: make_certificates.py MOD REM [seconds]   (cases k with k % MOD == REM; output in cert2/)
Needs python-sat and a CaDiCaL >= 1.9 binary (environment variable CADICAL). Then run trim.py and verify.py."""
import gzip, hashlib, importlib.util, os, subprocess, sys, time

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solver.py"); CAD = os.environ.get("CADICAL", "cadical")
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("gpt", RUTA); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
Real = G.Cadical195; REG = []


class Graba:
    def __enter__(s): s.r = Real(); REG.clear(); return s
    def __exit__(s, *a): s.r.delete()
    def add_clause(s, c): c = list(c); REG.append(c); s.r.add_clause(c)
    def __getattr__(s, n): return getattr(s.r, n)


G.Cadical195 = Graba
mod, res = int(sys.argv[1]), int(sys.argv[2]); lim = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
os.makedirs("cert2", exist_ok=True); t00 = time.time(); red = G.Subsets(8)
for ci in range(res, 330, mod):
    fin = f"cert2/{ci}.txt"
    if os.path.exists(fin): continue
    if time.time() - t00 > lim: break
    t0 = time.time()
    try:
        G.lower(red, 8, ci)                       # lanza RuntimeError("contraejemplo") si no es UNSAT
    except RuntimeError as e:
        print("CONTRAEJEMPLO", ci, e, flush=True); open(f"cert2/CANDIDATO_{ci}.txt", "w").write(repr(e)); continue
    t1 = time.time(); m = max(abs(x) for c in REG for x in c)
    txt = f"p cnf {m} {len(REG)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in REG)
    w = f"cert2/tmp_{os.getpid()}"; open(w + ".cnf", "w", newline="\n").write(txt)
    r = subprocess.run([CAD, "-q", "--no-binary", "--lrat", w + ".cnf", w + ".lrat"], capture_output=True, text=True)
    if r.returncode != 20: print("SIN CERTIFICAR", ci, r.returncode, r.stderr[:200], flush=True); continue
    mb = os.path.getsize(w + ".lrat") / 1e6
    with gzip.GzipFile(f"cert2/{ci}.cnf.gz", "wb", mtime=0) as g: g.write(txt.encode())
    with gzip.GzipFile(f"cert2/{ci}.lrat.gz", "wb", mtime=0) as g: g.write(open(w + ".lrat", "rb").read())
    s = f"{ci} {G.profiles(8)[ci]} UNSAT PROOF WRITTEN clausulas {len(REG)} lratMB {mb:.1f} cnf_sha256 {hashlib.sha256(txt.encode()).hexdigest()} s {t1 - t0:.0f}+{time.time() - t1:.0f}"
    open(fin, "w").write(s + "\n"); print(s, flush=True)
print("FIN", res, flush=True)
