# Verification table

Status of each step of the proofs of Theorems 1.1 and 1.2 in `paper/main.tex`, version 1.0
(December 9, 2026). "Argued" means the step is proved in the manuscript but has been checked
only by reading (the author and AI models), not mechanically. Details of each check are in
[`CHECKS.md`](CHECKS.md) and
[`LEAN_FORMALIZATION_NOTE_2026-12-09.md`](LEAN_FORMALIZATION_NOTE_2026-12-09.md).

| Step | Where | Symbolic (SymPy) | Lean 4 | Numerical | Not checked mechanically |
|---|---|---|---|---|---|
| Cofactor orientation; invariance under cyclic relabeling and rotation | §2 | Yes | Matrix identities | Consistent | The calculus step dF' = M dF |
| Corner gluing (Lemma 2.1) | §2 | — | — | Consistent | Argued |
| Two-corner end model: kernel, cofactor, distance expansion, inward sign | §3.1 | Yes | Yes (Jacobian entered by hand) | Consistent | — |
| Corner–edge end model: branch, cofactor, zero set, inward sign | §3.2 | Yes | Yes (Jacobian entered by hand) | Consistent | — |
| Terminology (Lemma 1.3): stable diameters match Schwartz's diameters | §3.3 | — | — | Diameter types re-classified, 0 mismatches | Argued |
| Collision classification (Lemma 4.1) | §4 | — | Quantitative estimates | — | **Compactness and subsequence argument** |
| Full local support (Lemma 4.2) | §4 | — | Numerical estimates only | — | **Statement about neighborhoods of polygons** |
| Proof of Theorem 1.1: ends are exactly the boundary states; perfect matching | §4 | — | — | 1,759 random and 510 near-degenerate polygons, all paired | **Classification of compact one-manifolds; assembly of the lemmas** |
| Graceful components (Corollary 4.3) | §4 | — | — | — | Argued |
| Preliminary algebraic exclusions are open dense (Lemma 5.1) | §5.1 | — | — | — | Argued |
| No rectangle through two polygon vertices (Lemma 5.2) | §5.2 | Incidence minors | Incidence minors, Table 2 | — | **Semialgebraic dimension count** |
| Support exhaustion and rank, (H2) (Lemma 5.3) | §5.3 | Conic example, minors | Conic example, minors | — | **Semialgebraic dimension count** |
| Stationary vertex maps (Lemma 5.4) | §5.4 | Coefficients | Coefficients, right-angle quadratic | — | Remaining argument |
| One-corner faces and completion, (H3) (Lemma 5.5) | §5.5 | Face minor | — | — | **Closure and density argument** |
| Proof of Theorem 1.2 | §5 | — | — | — | Argued |

Steps in bold are where an error, if any, is most likely to sit: they are global or
topological and rely on reading alone.

Adversarial audit: round 1 (Claude, 2026-12-09) covered the steps in bold and Sections 4–5;
one minor gap was fixed and one reference is still to be added. See
[`AUDIT_LOG.md`](AUDIT_LOG.md). The stop rule (two clean rounds by two model families) is
not yet met.

Not done: independent human review; a check that the hypotheses (H2)–(H3) hold on the
polygons used in the numerical campaigns.
