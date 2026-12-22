"""FAB-ERDOS-1183-33. Python 3.12 y python-sat. Sin archivos de salida.
Uso: python -B CHATGPT_1183_comprobacion_v01.py [controles|176|186|148|288 ...]
Opcional: 'pool' seguido de la ruta a pool.txt para auditar sus familias aparte.
"""
import os
import sys
import time
from itertools import combinations, combinations_with_replacement, product, count, islice
from threading import Timer
import pysat
from pysat.solvers import Cadical195

def require(test, detail):
    if not test:
        raise ValueError(detail)

def profiles(n):
    return list(product((0, 1), combinations_with_replacement(range(4), n)))

class Subsets:
    def __init__(self, n):
        self.n, self.N = n, 1 << n
        self.top = self.N - 1
        self.bits = [1 << x for x in range(self.N)]
        # fiber[s][u] = todos los x < s tales que x | s = u.
        self.fiber = []
        for s in range(self.N):
            row = [0] * self.N
            for x in range(s):
                row[x | s] |= self.bits[x]
            self.fiber.append(row)

    def families(self, colors, q, root=None):
        """Genera las familias de tamaño q, opcionalmente con máximo root."""
        require(q >= 2, q)
        def extend(f, pool, need):
            while pool.bit_count() >= need:
                s = pool.bit_length() - 1
                pool ^= bits[s]
                if need == 1:
                    yield f + (s,)
                else:
                    row = fiber[s]
                    allowed = row[s]
                    for u in f:
                        allowed |= row[u]
                    yield from extend(f + (s,), pool & allowed, need - 1)
        bits, fiber = self.bits, self.fiber
        if root is not None:
            mask = sum(bits[i] for i in range(root) if colors[i] == colors[root])
            yield from extend((root,), mask & fiber[root][root], q - 1)
            return
        for c in (0, 1):
            yield from extend((), sum(bits[i] for i,v in enumerate(colors) if v == c), q)

    def by_weight(self, word):
        return [int(word[i.bit_count()]) for i in range(self.N)]

    def upper(self, q):
        for suffix in product("01", repeat=self.n):
            word = "0" + "".join(suffix)
            if next(self.families(self.by_weight(word), q+1), None) is None:
                print("F(%d) <= %d" % (self.n, q), word)
                return
        raise RuntimeError("Sin testigo por niveles")

def check(f, colors, q):
    require(len(set(f)) == len(f) == q and len({colors[x] for x in f}) == 1
            and all((x | y) in f for x in f for y in f), f)

def lex(sat, n, types, fresh):
    # Vector de colores lexicográficamente mínimo frente a cada trasposición admisible.
    for i, j in combinations(range(n), 2):
        if types[i] != types[j]:
            continue
        a, b = 1 << i, 1 << j
        prefix = []
        for x in range(1 << n):
            if (x & (a | b)) != a:
                continue
            p, r = x+1, (x ^ a ^ b)+1
            sat.add_clause(prefix + [-p, r])
            eq = next(fresh)
            sat.add_clause(prefix + [p, r, eq])
            sat.add_clause(prefix + [-p, -r, eq])
            prefix = [-eq]

def encode(sat, lattice, q, case):
    n, N, U = lattice.n, lattice.N, lattice.top
    fixed = {0:0}
    types = [0]*n
    if case is not None:
        top, types = profiles(n)[case]
        fixed[U] = top
        for i,t in enumerate(types):
            fixed[1 << i] = t & 1
            fixed[U ^ (1 << i)] = t >> 1
    for s,c in fixed.items():
        sat.add_clause([s+1 if c else -s-1])
    fresh = count(N+1)
    lex(sat, n, types, fresh)
    # H[s,k] representa al menos k miembros del color de s con máximo s.
    # Solo se fuerza en un sentido. Una estrella consta de hijos inmediatos y su padre.
    H = {(s,k):next(fresh) for s in range(N) for k in range(2,q)}
    for (s,k),v in H.items():
        if k > 2:
            sat.add_clause([-v,H[s,k-1]])
        if k > 1 << s.bit_count():
            sat.add_clause([-v])
    def color(s,c):
        return s+1 if c else -s-1
    for t in range(1,N):
        children = [t ^ (1 << i) for i in range(n) if t >> i & 1]
        for c in (0,1):
            if fixed.get(t,c) != c:
                continue
            nt = -color(t,c)
            s = (t-1) & t
            while True:
                if fixed.get(s,c) == c:
                    for k in range(1,min(1 << s.bit_count(),q-1)+1):
                        sat.add_clause([nt,-color(s,c)] + ([-H[s,k]] if k>1 else [])
                                       + ([H[t,k+1]] if k+1 < q else []))
                if not s:
                    break
                s = (s-1) & t
            for m in range(2,min(len(children),q-1)+1):
                for group in combinations(children,m):
                    k = m+1+(c == 0)
                    base = [nt]+[-color(x,c) for x in group]
                    sat.add_clause(base+([H[t,k]] if k < q else []))
                    # Se añade una familia cuyo máximo esté en la intersección.
                    z = t
                    for x in group:
                        z &= x
                    w = z
                    while w and m+2 <= q:
                        if fixed.get(w,c) == c:
                            for j in range(1+(c==0),min(q-m-1,1 << w.bit_count())+1):
                                sat.add_clause(base+[-color(w,c)]+([-H[w,j]] if j>1 else [])
                                               + ([H[t,m+1+j]] if m+1+j<q else []))
                        w = (w-1) & z
    return H

def lower(lattice, q, case=None):
    start = time.monotonic()
    count = rounds = 0
    with Cadical195() as sat:
        H = encode(sat,lattice,q,case)
        while True:
            sat.conf_budget(20000)
            result = sat.solve_limited()
            if result is None:
                continue
            if result is False:
                break
            require(result is True, "Estado SAT desconocido")
            model = sat.get_model()
            require(all(abs(x)==i for i,x in enumerate(model,1)), "Orden del modelo")
            colors = [int(x>0) for x in model[:lattice.N]]
            rounds += 1
            old = count
            for t in range(1,lattice.N):
                k = next((i for i in range(2,q) if model[H[t,i]-1]<0),q)
                for f in islice(lattice.families(colors,k,t),24):
                    check(f,colors,k)
                    sign = 1 - 2*colors[t]
                    sat.add_clause([sign*(x+1) for x in f]+([H[t,k]] if k<q else []))
                    count += 1
            if count == old:
                require(next(lattice.families(colors,q),None) is None, "Revisar el separador")
                raise RuntimeError(("contraejemplo",case,colors))
            if rounds % 100 == 0:
                print("avance",case,rounds,count,round(time.monotonic()-start,2))
    print("UNSAT", lattice.n,q,case,profiles(lattice.n)[case] if case is not None else "global",
          "modelos",rounds,"cortes",count,"s",round(time.monotonic()-start,3))

def audit_pool(path):
    with open(path, encoding="ascii") as data:
        rows = 0
        for rows,line in enumerate(data,1):
            f = tuple(map(int,line.split()))
            require(all(0 <= x < 256 for x in f),rows)
            check(f,[0]*256,8)
        require(rows>0, "Fichero vacío")
        print("Familias válidas en pool:",rows)

def controls():
    small = Subsets(2)
    require(not list(small.families([0,1,1,0],3)), "aceptar")
    bad = [0,1,1,1]
    require(list(small.families(bad,3)) == [(3,2,1)], "rechazar")
    for word,expected in (("0110",True),("0111",False)):
        with Cadical195() as sat:
            encode(sat,small,3,None)
            for i,b in enumerate(word,1):
                sat.add_clause([i if b=="1" else -i])
            require(sat.solve() is expected,word)
    print("n=2, evitar 3: acepta 0110, rechaza 0111 (SAT y enumeración)")
    # Contraste directo sin usar fiber ni el orden decreciente para decidir el cierre.
    three = Subsets(3)
    closed = [f for k in range(2,9) for f in combinations(range(8),k)
              if all((x|y) in f for x in f for y in f)]
    for colors in product((0,1), repeat=8):
        truth = {f[::-1] for f in closed if len({colors[x] for x in f})==1}
        found = [f for k in range(2,9) for f in three.families(colors,k)]
        require(set(found)==truth and len(found)==len(truth),colors)
    print("n=3: 256 coloreados contrastados por fuerza bruta")
    for n,q in ((6,5),(7,7)):
        lattice = Subsets(n)
        lattice.upper(q)
        lower(lattice,q)
    lattice = Subsets(8)
    require(len(set(profiles(8))) == 330,"perfiles")
    require(next(lattice.families(lattice.by_weight("010011010"),9),None) is None, "cota 8")
    print("F(8) <= 8 confirmado")

def timeout():
    print("INCONCLUSO: límite de tiempo",flush=True)
    os._exit(2)

if __name__ == "__main__":
    timer = Timer(540, timeout)
    timer.daemon = True
    timer.start()
    print(sys.version.split()[0],pysat.__version__)
    tasks = sys.argv[1:] or ["controles","176","186","148","288"]
    if tasks[0]=="pool":
        require(len(tasks)==2, "Indicar solo la ruta del pool")
        audit_pool(tasks[1])
        tasks = []
    for task in tasks:
        if task == "controles":
            controls()
        else:
            require(int(task) in (176,186,148,288),task)
            lower(Subsets(8),8,int(task))
    timer.cancel()
