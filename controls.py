"""Negative controls: damaged certificates must be rejected. usage: python controls.py CERT_DIR [case]"""
import lzma, os, sys, tempfile
from verify import CASES, check_clauses, check_lrat, read_cnf
d = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 176
cls = read_cnf(os.path.join(d, f"{k}.cnf.xz")); proof = os.path.join(d, f"{k}.lrat.xz")
check_clauses(cls, k); check_lrat(cls, proof); print("intact certificate accepted")


def rejected(name, f):
    try: f()
    except (AssertionError, KeyError) as e: print("rejected:", name, "-", str(e)[:60])
    else: raise SystemExit("NOT REJECTED: " + name)


fam = next(i for i, c in enumerate(cls) if len(c) > 5 and all(abs(l) <= 256 for l in c))
def change(i, c): return cls[:i] + [c] + cls[i + 1:]
rejected("a set removed from an 8-set family", lambda: check_clauses(change(fam, cls[fam][1:]), k))
rejected("one literal with the other colour", lambda: check_clauses(change(fam, (-cls[fam][0],) + cls[fam][1:]), k))
rejected("clauses read as another case", lambda: check_clauses(cls, next(j for j in range(330) if CASES[j][0] != CASES[k][0])))
rejected("a clause weakened with a new variable", lambda: check_lrat(change(0, cls[0] + (99999,)), proof))
lines = lzma.open(proof, "rt").read().splitlines()
with tempfile.TemporaryDirectory() as t:
    q = os.path.join(t, "p.xz")
    with lzma.open(q, "wt") as f: f.write("\n".join(lines[:-1]) + "\n")
    rejected("proof without its last step", lambda: check_lrat(cls, q))
print("ALL CONTROLS PASSED")
