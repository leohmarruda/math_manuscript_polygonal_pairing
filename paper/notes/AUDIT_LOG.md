# Adversarial audit log: `paper/main.tex`

Each round gives a reviewer model the full manuscript and asks it to break the proof: find a
counterexample, a gap or an unjustified step. Every objection is recorded with its resolution.
An audit by AI models is not independent verification, and reviewers from the same model
family share blind spots.

**Stop rule (fixed before round 1):** two consecutive clean rounds (no objection of severity
"fatal" or "gap" left unresolved, and no substantive change to the manuscript), after the last
substantive change, by reviewers from at least two model families (for example Anthropic and
OpenAI).

**Status after round 1:** not met. 0 clean rounds since the last substantive change.

---

## Round 1, 2026-12-09

- **Reviewer:** Claude Opus 5.5 (Anthropic).
- **Limitation:** not a fresh reviewer. The same model family helped expand Lemmas 4.1–4.2
  earlier in this project, and this session had seen the manuscript's development.
- **Scope:** the steps marked as checked by reading only in [`VERIFICATION.md`](VERIFICATION.md):
  Lemma 4.1 (compactness and subsequence argument), Lemma 4.2 (neighborhood statement), the
  proof of Theorem 1.1 (assembly, cyclic action, matching), Corollary 4.3, Lemmas 5.1–5.5
  (dimension counts, stationary sets, face split) and the proof of Theorem 1.2. Sections 2–3
  were not re-audited; their identities are checked symbolically and in Lean.
- **Instruction:** re-derive each inequality and each case split; look for an omitted case, a
  hypothesis used but not stated, or a limit argument that assumes what it proves.

| # | Location | Objection | Severity | Resolution |
|---|---|---|---|---|
| 1 | Lemma 4.1 / proof of Thm 1.1 | The proof of Theorem 1.1 uses that every point of X∖R is a collision, but this was not stated. A limit of rectangles with both sides nonzero could a priori be a degenerate or clockwise configuration. | Gap (minor) | **Fixed** (v1.0): added to the proof of Lemma 4.1. If u, v ≠ 0 at the limit, the points are distinct and \|det(u,v)\| = \|u\|\|v\| > 0, so det(u,v) > 0 by continuity and the limit is in R. |
| 2 | Proof of Thm 1.1 | The classification of compact one-manifolds is used for a *piecewise smooth* one-manifold with boundary, and no reference is given. | Presentation | **Open:** add a reference for the topological classification of compact one-manifolds with boundary. |
| 3 | §3.2, used in Thm 1.1 | In the corner–edge model the cofactor is ηkh(1,1,β,α), which vanishes at the end state h = 0. Is the "inward sign" well defined? | Check | **Rebutted:** the orientation is used only on h > 0, where its sign is constant along the exact linear branch; the end is a half-chart given by that branch. |
| 4 | Lemma 4.2 | Does "after shrinking ρ" break the earlier estimates? | Check | **Rebutted:** every estimate needs only an upper bound on ρ. |
| 5 | Proof of Thm 1.1, cyclic action | Freeness needs no point of X fixed by c or c². | Check | **Rebutted** given item 1: c fixes only all-equal tuples and c² only opposite collisions; Lemma 4.1 excludes both. |
| 6 | Lemma 5.2 | Re-derived the same-edge minor (1): the determinant is \|v\|²(B−A)·v, matching the manuscript. Checked rows of Table 2 and the N = 3 case. | Check | **Rebutted:** no omitted case found. |
| 7 | Lemma 5.3 | Does det Q ≠ 0 suffice for rank three at every affine point of the full-line locus? | Check | **Rebutted:** a nonsingular projective conic has no singular points, so dq ≠ 0 at each affine zero. |
| 8 | Lemma 5.4 | Re-derived p(y) and the identity p₀/z₀² − p₂/(1+z₁²) = 1. Checked the "at most two rectangles with Pᵢ = O" bound against the arc argument. | Check | **Rebutted.** |
| 9 | Lemma 5.5 | Checked the dimension count (dim Z ≤ 2N−2, dim W ≤ 2N−1 < 2N) and the (1,1) face minor −a·c_x·d_y. | Check | **Rebutted.** |

**Round result:** not clean (item 1 was a gap, fixed by a substantive addition).

---

## Instruction for round 2 (use with a reviewer from another model family)

Attach `paper/main.pdf` (or `main.tex`) and paste:

> You are reviewing a mathematical manuscript as an adversarial referee. Your only goal is to
> find errors. For Lemmas 4.1, 4.2 and 5.1–5.5 and the proofs of Theorems 1.1 and 1.2:
> re-derive each inequality and each case split; look for an omitted case, a hypothesis used
> but not stated, a limit argument that assumes what it proves, or a dimension count that does
> not hold. For each problem, give its location, a concrete counterexample or the exact
> missing implication, and a severity: fatal (the theorem as stated is false or unproved),
> gap (a step needs an argument that is missing but plausibly exists), or presentation. Name
> the single step you consider most likely to fail. If you find nothing, say "no gap found
> within scope" and list what you checked. Do not summarize the paper or praise it.
