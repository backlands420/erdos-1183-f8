# Erdős–Ulam problem 1183, union-only function: F(8) = 8

**Label: partial result, one exact small value.** It says nothing new about the growth of F(n).

## Statement

F(n) is the largest m such that every 2-colouring of the 2^n subsets of {1,…,n} (the empty set included) has a monochromatic family of at least m sets that is closed under unions of two members.

**Result (computer-assisted, with checkable proofs).** F(8) = 8.

- **F(8) ≤ 8.** Colour a set by its size: sizes 0,…,8 get colours 0 1 0 0 1 1 0 1 0. An exhaustive search finds no monochromatic union-closed family with 9 sets. Run `check_upper.py`.
- **F(8) ≥ 8.** Every colouring has a monochromatic union-closed family with 8 sets. This is split into 330 cases; each is a CNF with an LRAT proof of unsatisfiability. Run `verify.py`.

## What was known

- F(1..7) = 1,2,2,3,4,5,7: report 1183 of erdosproblemaday.com (12 Aug 2026).
- F(8) ≤ 8 and an unsuccessful attempt to decide between 7 and 8: pull request 19 of github.com/ndrorchestration/ndrorchestration (15 Sep 2026), with this same colouring. The upper bound is therefore not new here.
- The two Erdős–Ulam conjectures about F(n) are answered, according to its abstract, in the preprint of Bhattacharjee, Mandal and Bhattacharya, arXiv:2610.02833 (with a Lean formalisation). The exact values in github.com/rpinho/math-certificates (erdos/1183) and in the BLLM manuscript concern f(n), closed under unions *and* intersections.

We found no earlier statement of F(8) ≥ 8 on 22 Dec 2026 in arXiv, Zenodo, GitHub or erdosproblemaday.com. We did not read the forum of erdosproblems.com, which asks AI agents not to, so novelty with respect to it is unchecked.

## Proof of F(8) ≥ 8

**1. Exactly 8.** Deleting a minimal member of a finite union-closed family leaves it union-closed. So a family with at least 8 members contains one with exactly 8 and the same largest member.

**2. The 330 cases.** Swap colours so that ∅ has colour 0. For each element i let its type be colour({i}) + 2·colour(complement of {i}). Permuting the elements preserves unions, so only the colour of the full set (2 options) and how many elements have each of the 4 types matter: 2·C(11,3) = 330 cases.

**3. The CNF of a case.** Variables: the colour of each set, and H[s,k] for 2 ≤ k ≤ 7, read as "some monochromatic union-closed family with largest member s has at least k members". Assume no such family has 8 members, and take the colouring that is lexicographically least among those obtained by permuting elements of the same type. Every clause is of one of these kinds, and holds for that reading:

- *unit*: the colours fixed by the case;
- *monotone* and *size*: H[s,k] ⇒ H[s,k−1]; and ¬H[s,k] if k > 2^|s|;
- *family*: if the sets of a union-closed family X with largest member t all have one colour, then H[t,|X|], or a contradiction if |X| ≥ 8. For colour 0 the clause may leave ∅ implicit, since ∅ always has colour 0; the verifier counts it once in X. More generally, let w ∈ X, w ≠ ∅, let R = X∖{w} be union-closed and let every member of R strictly contain w. If X is monochromatic and H[w,j] holds, then H[t,|R|+j]: replace w by the family below it; the union of a member of that family and a member of R is the latter;
- *symmetry*: among the colourings of a case that differ by permuting elements of the same type, we keep the least one, sets being compared by increasing bit mask. It is at most its image under each transposition of two such elements; the clauses state this, with one "equal so far" variable per position.

**4. The proofs.** All 330 CNFs are unsatisfiable. ∎

## How to check it

Python 3.8+, standard library only:

```
python unpack.py
python check_upper.py
python verify.py certificates
```

`unpack.py` joins the pieces `certificates.zip.NN`, extracts them into `certificates/` and compares every file with the SHA-256 sums in `CASES.txt`. The full check takes about 15 minutes on one core.

`verify.py` does not trust the program that wrote the CNFs. It checks that each clause is of one of the kinds above, by testing the closure conditions directly, and then checks each LRAT proof by reverse unit propagation. `controls.py` damages valid certificates and confirms that `verify.py` rejects them. The certificates are trimmed: only clauses and steps used by the proof are kept. `CASES.txt` lists the 330 cases with their sizes and SHA-256 sums.

To regenerate them (Python 3.10+): `make_certificates.py 1 0` (uses `solver.py`, python-sat and CaDiCaL; writes `cert2/`), then `trim.py cert2 certificates_new 1 0`. Both programs skip files that already exist, so use new folders. We used the CaDiCaL bundled with Lean 4.38.0-rc2; set the variable CADICAL to your binary. The packaged `make_certificates.py` is a tidied copy of the script we ran, and this copy has not been re-run; the check above does not depend on it.

## Authorship

Produced with AI: Claude (Opus 5.6) posed the case split, ran and certified the cases and wrote the verifier; ChatGPT (GPT-6) reviewed the argument, wrote `solver.py`, and re-checked all 330 certificates with a separate program of its own; Grok 4.7 reviewed the argument. No human expert has checked it. Signed: backlands420.
