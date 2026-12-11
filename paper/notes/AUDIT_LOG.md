# Adversarial audit log: `paper/main.tex`

Each round gives a reviewer model the full manuscript and asks it to break the proof: find a
counterexample, a gap or an unjustified step. Every objection is recorded with its resolution.
An audit by AI models is not independent verification, and reviewers from the same model
family share blind spots.

**Stop rule (fixed before round 1):** two consecutive clean rounds (no objection of severity
"fatal" or "gap" left unresolved, and no substantive change to the manuscript), after the last
substantive change, by reviewers from at least two model families (for example Anthropic and
OpenAI).

**Working-source status after round 2:** stop rule remains open. One clean scoped round
since the last substantive change. The archived v1.0 record reflects round 1.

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

## Round 2, 2026-12-10

- Reviewer: a fresh OpenAI model agent given the full working manuscript without the
  prior audit findings. This is a different model family from round 1 and the same
  family as one of the manuscript's collaborators. It is model audit evidence.
- Scope: Lemmas 4.1–4.2 and 5.1–5.5, the assemblies of Theorems 1.1 and 1.2,
  and Corollary 4.3. The reviewer used the manuscript's semialgebraic dimension facts.
- [observation: scoped analytic audit] No proof gap found. The reviewer rederived all
  four incidence minors in Lemma 5.2 and checked all shared-endpoint cases before
  projection. The weakest checked step was Lemma 5.5's unused-incident-line argument.
  The reviewer checked that the retained support lines alone determine the stationary
  configurations and that the omitted line contributes just one parameter.

| Location | Finding | Severity | Disposition |
| --- | --- | --- | --- |
| Theorem 1.1 and its proof | Four-parameter cyclic order is defined on the interval interior, where the parameters are distinct. | Presentation | Explicitly restricted the sentence to the interval interior. |
| Corner gluing | The formula for the orientation component applies a sign to the minor, so using “signed cofactor” for that minor was ambiguous. | Presentation | Defined the minor as the determinant obtained by deleting the column. |
| Lemma 5.1 | The line chart is valid after adjacent collinearity and vertical edges are excluded in vertex coordinates. | Check | The reviewer confirmed that the chart and subsequent density argument apply. |
| Lemma 5.5, face split | A prior internal check exhibited a rectangle vertex on an extended incident line whose physical supporting edge is different. | Presentation | Clarified the face counts in the working source before round 2. |

The reference requested in round 1 for compact one-manifold classification is still
open as a presentation item. No substantive proof change in this round.

**Round result:** one clean scoped round. The stop rule requires another consecutive
clean round from a different model family.

### Targeted follow-up on the unused support line (2026-12-11 UTC)

[observation: collaborator reconstruction and exact symbolic check] Use horizontal
coordinates on the retained, nonvertical supporting lines. The chain rule gives
the polygon-coordinate Jacobian by multiplying each line-coordinate column by
the nonzero parameter derivative of its horizontal coordinate. Deleting column
\(i\) leaves the product of the other three column scales in the determinant.
Reversing an edge parameter tests the sign case. A zero scale would require a
vertical support or zero edge speed, both outside this chart. Varying the omitted
line can change these scales and the physical segment limits. The line-coordinate
equations and the vanishing condition themselves use only the retained supports.
The working proof now spells out this coordinate change. The finite-fiber and
dimension argument is the same as in round 2.

Executed from the project root with Python 3.14.0 and SymPy 1.14.0. The four
deleted-column identities for a symbolic 3-by-4 Jacobian all returned zero
differences. This verifies the rescaling identity. The finite-fiber and
dimension steps were checked analytically.

```powershell
python -c 'import sympy as s; from math import prod; J=s.Matrix(3,4,s.symbols("a:12")); d=s.symbols("d:4"); D=s.diag(*d); assert all(s.expand((J*D)[:,[j for j in range(4) if j!=i]].det()-prod(d[j] for j in range(4) if j!=i)*J[:,[j for j in range(4) if j!=i]].det())==0 for i in range(4)); print("PASS")'
```

**Round 3 attempt:** Claude Code 2.1.322, configured for Opus, returned a DNS
error (ENOTFOUND) before any audit response. The analysis above is a collaborator
check. The clean-round count remains one.

---

## Instruction for the next round (use with a reviewer from another model family)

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
