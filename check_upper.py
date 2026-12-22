"""F(8) <= 8: colour a set by its size, sizes 0..8 -> 0 1 0 0 1 1 0 1 0. Exhaustive search. Standard library only.

A finite union-closed family listed by decreasing bit mask has every prefix union-closed, so the search
adds sets in decreasing order and keeps a set only if its unions with the chosen sets are already chosen.
"""
if not __debug__: raise SystemExit("do not run with python -O: the checks are assert statements")
WORD = "010011010"


def largest(colour_of, n):
    best = []
    for b in (0, 1):
        sets = [s for s in range((1 << n) - 1, -1, -1) if colour_of(s) == b]; top = 0

        def grow(fam, cand):
            nonlocal top
            top = max(top, len(fam))
            for i, s in enumerate(cand):
                if len(fam) + len(cand) - i <= top: return
                g = fam | {s}
                grow(g, [x for x in cand[i + 1:] if x | s in g])
        grow(frozenset(), sets); best.append(top)
    return best


if __name__ == "__main__":
    size = lambda s: bin(s).count("1")
    # controls: known optimal colourings for n = 6 (F=5) and n = 7 (F=7), and a constant colouring that must fail
    assert max(largest(lambda s: int("0011010"[size(s)]), 6)) == 5
    assert max(largest(lambda s: int("00011010"[size(s)]), 7)) == 7
    assert max(largest(lambda s: 0, 3)) == 8
    r = largest(lambda s: int(WORD[size(s)]), 8)
    print("largest monochromatic union-closed families (colour 0, colour 1):", r)
    assert max(r) == 8
    print("VERIFIED: F(8) <= 8")
