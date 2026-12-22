# Research log

Problem: https://erdosproblemaday.com/problem/1183 (F(n), closed under unions only). Date: 22 December 2026.

1. **Status check.** Report 1183 gives F(1..7). Pull request 19 of ndrorchestration/ndrorchestration has F(8) ≤ 8 and leaves 7 or 8 undecided. arXiv:2610.02833 states that it settles the two asymptotic conjectures; it does not give F(8). Open here: is F(8) equal to 7 or 8?
2. **Upper bound.** All colourings that depend only on set size were ranked by exhaustive search; the best has maximum 8.
3. **First attempt (Claude).** Lazy SAT: add the clause of each monochromatic family found in the current model. It reproduced F(6)=5 and F(7)≥7 but stalled at n=8 after about 40 rounds.
4. **Case split.** 330 cases by the colours of the full set, the singletons and their complements. About 80 cases were solved this way; others took over 10 minutes.
5. **Counting variables.** Variables for "a family of at least k sets below T" cut hard cases from minutes to under one minute, but symmetric cases still ran past 15 minutes. Symmetry breaking fixed those.
6. **Independent program (ChatGPT).** Written before reading Claude's code, with stronger rules and symmetry breaking. It reproduces F(6)=5 and F(7)=7 and solved most n=8 cases in seconds. It was then run on all 330 cases. This is `solver.py`.
7. **Certificates.** Every clause was recorded; CaDiCaL produced an LRAT proof of each CNF; the proofs were trimmed.
8. **Verification.** `verify.py` was written separately from both solvers. It accepts all 330 trimmed certificates, and `controls.py` shows it rejects damaged ones.
9. **Second check (ChatGPT).** A separate program, sharing no code with `verify.py` or `solver.py`, checked the 1,246,047 clauses and re-derived the 4,663,984 proof steps by resolution. It accepts all 330 cases. ChatGPT also wrote `solver.py`, so the search itself was not repeated by a second program on all cases.
10. **Overlap of methods.** Claude's own programs separately found 167 of the 330 cases unsatisfiable, without saved proofs. All agree.

The timings, the ranking in item 2 and the 167 cases in item 10 are reported from our logs and are not needed for the proof.

Not done: no proof assistant was used, no human expert has reviewed the argument, and we do not know a proof without a computer.
