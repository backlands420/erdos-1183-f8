"""Independent verifier for F(8) >= 8 (Erdos problem #1183, union-only function). Standard library only.

usage: python verify.py CERT_DIR [case ...]      (no case numbers = all 330)

For each case it reads CERT_DIR/<case>.cnf.xz and CERT_DIR/<case>.lrat.xz and checks
  1. every clause of the CNF is one of the sound types below (no SAT solver, no generator code used);
  2. the LRAT proof derives the empty clause by reverse unit propagation (a RAT hint is rejected
     when it is reached). Only the deduction is checked, not the whole LRAT syntax: hints after a conflict and
     text after the empty clause are ignored.

Variables. 1..256: variable s+1 is true iff the set with bit mask s has colour 1.
Then 64 'prefix equal' variables for each pair i<j of elements of the same type, then H[s,k], k=2..7:
'some union-closed family of one colour with largest member s has at least k members'.
Case number = position in product((0,1), combinations_with_replacement(range(4),8)): the colour of the full
set, and for each element i the type colour({i}) + 2*colour(complement of {i}). The empty set has colour 0.
"""
import lzma, os, sys, time
from itertools import combinations, combinations_with_replacement, product
if not __debug__: raise SystemExit("do not run with python -O: the checks are assert statements")
Q = 8
CASES = list(product((0, 1), combinations_with_replacement(range(4), 8)))


def read_cnf(path):
    out = []
    with lzma.open(path, "rt") as f:
        h = f.readline().split()
        for l in f:
            c = tuple(map(int, l.split())); assert c[-1] == 0 and 0 not in c[:-1]; out.append(c[:-1])
    assert h[:2] == ["p", "cnf"] and int(h[3]) == len(out), "header"
    return out


def check_clauses(cls, case):
    top, types = CASES[case]
    units = {-1, 256 if top else -256}
    for i, t in enumerate(types):
        units.add((1 << i) + 1 if t & 1 else -(1 << i) - 1)
        s = 255 ^ (1 << i); units.add(s + 1 if t >> 1 else -s - 1)
    # symmetry breaking: colouring <= its image under the transposition (i j), sets compared by increasing mask
    sym = set(); e = 257
    for i, j in combinations(range(8), 2):
        if types[i] != types[j]: continue
        pre = []
        for s in range(256):
            if s >> i & 1 and not s >> j & 1:
                x, y = s + 1, (s ^ (1 << i) ^ (1 << j)) + 1
                for c in ([-x, y], [x, y, e], [-x, -y, e]): sym.add(frozenset(pre + c))
                pre = [-e]; e += 1
    H0 = e; Hend = H0 + 256 * 6; count = dict.fromkeys(("unit", "symmetry", "monotone", "size", "family"), 0)
    for c in cls:
        fs = frozenset(c)
        if len(c) == 1 and c[0] in units: count["unit"] += 1; continue
        if fs in sym: count["symmetry"] += 1; continue
        col = [l for l in fs if abs(l) <= 256]; hs = [l for l in fs if abs(l) > 256]
        assert all(H0 <= abs(l) < Hend for l in hs), ("unknown variable", c)
        dec = lambda l: ((abs(l) - H0) // 6, (abs(l) - H0) % 6 + 2)
        neg = [dec(l) for l in hs if l < 0]; pos = [dec(l) for l in hs if l > 0]
        assert len(neg) <= 1 and len(pos) <= 1, c
        if not col:
            (s, k), = neg
            if pos: assert pos[0][0] == s and pos[0][1] <= k, c; count["monotone"] += 1
            else: assert k > 1 << bin(s).count("1"), c; count["size"] += 1
            continue
        # 'family' clause: not all sets of X have colour b, or [H[w,j] false], or H[t,k] true (k=8: impossible)
        assert len({l > 0 for l in col}) == 1, ("mixed colours", c)
        b = 0 if col[0] > 0 else 1; X = {abs(l) - 1 for l in col}; t = max(X)
        assert all(s | t == t for s in X), ("no largest member", c)
        if neg:                                   # a family below w (w in X) with j members, plus the rest of X
            (w, j), = neg; R = X - {w}
            assert w in X and w and all(s | w == s and s != w for s in R), c
            assert all(x | y in R for x in R for y in R), ("not closed", c); size = len(R) + j
        else:
            if b == 0: X = X | {0}
            assert all(x | y in X for x in X for y in X), ("not closed", c); size = len(X)
        if pos: assert pos[0][0] == t and pos[0][1] <= size, ("too few members", c)
        else: assert size >= Q, ("too few members", c)
        count["family"] += 1
    return count


def check_lrat(cls, path):
    base = {i + 1: c for i, c in enumerate(cls)}; steps = 0
    with lzma.open(path, "rt") as f:
        for line in f:
            a = line.split()
            if a[1] == "d":
                for x in a[2:-1]: base.pop(int(x), None)
                continue
            a = list(map(int, a)); z = a.index(0); c = a[1:z]; false = set(c); steps += 1
            assert a[-1] == 0 and a[0] not in base
            for h in a[z + 1:-1]:
                assert h > 0, "RAT step"
                r = [x for x in base[h] if x not in false]
                if not r: break
                assert len(r) == 1, "hint is not unit"
                false.add(-r[0])
            else: raise AssertionError("step without conflict")
            if not c: return steps
            base[a[0]] = tuple(c)
    raise AssertionError("empty clause not reached")


if __name__ == "__main__":
    d = sys.argv[1]; todo = list(map(int, sys.argv[2:])) or range(330); ok = set()
    assert len(CASES) == 330 and all(0 <= k < 330 for k in todo), "case numbers are 0..329"
    for k in todo:
        t = time.time(); cls = read_cnf(os.path.join(d, f"{k}.cnf.xz"))
        n = check_clauses(cls, k); s = check_lrat(cls, os.path.join(d, f"{k}.lrat.xz")); ok.add(k)
        print(k, CASES[k], "OK", n, "steps", s, "%.0fs" % (time.time() - t), flush=True)
    print("VERIFIED", len(ok), "of 330 cases", "(complete)" if ok == set(range(330)) else "(sample only)")
