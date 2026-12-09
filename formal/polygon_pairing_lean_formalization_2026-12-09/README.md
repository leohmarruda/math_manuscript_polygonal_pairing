# formal/pairing: Lean 4 pilot for the polygon-rectangle pairing manuscript

Scope: finite algebra and explicit inequalities only. Nothing here verifies the
manuscript's theorems. Genericity, the implicit function theorem, compactness,
semialgebraic dimension counts and the classification of compact one-manifolds
are not formalized.

Lean/mathlib v4.35.0 (`.lake/packages` is an NTFS junction to
`..\..\..\lean_shared\packages`). Import only the mathlib modules needed.

## Files and sources

| File | Source (revision 2 `main.tex`, rev. 2026-10-27, or revision 4, 2026-12-08) | Content |
|---|---|---|
| `Pairing/Identities.lean` | rev. 2, eq:cyclic, eq:cckernel, eq:ccdistance, eq:cebranch, eq:cekernel, eq:cedistance | E, K under cyclic relabeling; cofactors; distance expansions; corner-edge branch |
| `Pairing/Rev4.lean` | rev. 4 §2, §5 | Laplace identity, orientation under relabeling, rectangle parametrization, Lemma 5.2 minors, Table 2, conic example, H2 minors, stationary-coefficient identities |
| `Pairing/Estimates.lean` | rev. 4 Lemmas 4.1, 4.2 (lines 352-517 of the draft before the introduction; 369-534 now) | Euclidean norm toolkit; (L1), (B), (C) in quantitative form; the two pair partitions; cone bound; ray exhaustion; slope order (with the choice of rho); vertical order |

## What the statements do and do not say

- Estimates are quantitative statements about vectors in R x R with explicit
  hypotheses. They replace "tends to zero" by a bound; the subsequence argument
  of Lemma 4.1 and the identification of the support assignment from these bounds
  are not formalized.
- `adj_minor` and `opp_minor` take the partial derivatives as written out (checked
  with computer algebra), not derived in Lean. The same holds for the Jacobians
  `DFcc` and `DFce` used by `cof_cc` and `cof_ce`: Lean checks the cofactors of these
  hand-entered matrices, not that they are the derivatives of F (checked separately in
  SymPy, `checks/sec23_checks.py` of the paper package). `gInc_step_A/B` show the incidence
  functions are affine in each endpoint, so those derivative formulas are exact.
- `cof_cyclic_orientation` is the matrix identity cof(M J Pi) = shifted cof(J);
  the step dF' = M dF (calculus) is not formalized.
- `vertical_order` uses `|u_x| < |u_y|` instead of the manuscript's `sqrt(3)/2`
  arithmetic; the conclusion is the same and the constants are slightly different.
- `slope_order_of_cone` takes `|(eta, m)| <= 1/chi` as a hypothesis (it follows from
  the definition of chi, which is not formalized).

## Build and audit (2026-12-09)

Lean 4.35.0, mathlib v4.35.0 (see `audit/versions.txt`).

- `lake build`: completed successfully, 2278 jobs, exit 0 (`audit/lake_build.log`).
- No `sorry`, `admit` or `axiom` declaration in `Pairing.lean` or `Pairing/*.lean`
  (textual search: 0 hits).
- Every file ends with `#print axioms` lines. Audited theorems: 9 (Identities),
  30 (Rev4), 16 (Estimates) = 55. All depend only on `propext`, `Classical.choice`,
  `Quot.sound` (`audit/axioms_*.txt`). Declarations without a `#print axioms` line
  (helper lemmas, definitions) were compiled but not individually listed.

## Setup

Unzip, then create the shared-package link (not included): the folder `.lake/packages`
must point to a mathlib v4.35.0 checkout (this project used an NTFS junction to a shared
`lean_shared/packages`). Keep `lake-manifest.json` as is; do not run `lake update`.
`lake build` then builds; `lake env lean Pairing/Estimates.lean` checks one file.
Importing only the needed mathlib modules keeps builds fast.

Status: builds, no sorry, audited axioms standard. This is not a verification of the
manuscript's theorems; see "What the statements do and do not say" above.
