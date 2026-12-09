# Lean formalization of finite parts of this manuscript (2026-12-09)

This note records Lean 4 work done against `main.tex` of this folder. It does not change
`main.tex` or `README.md`. The work is a partial, mechanical
check of finite algebra and explicit inequalities. It is not a verification of any theorem
of the manuscript, and the manuscript's own statements that added prose needs independent
review are unchanged.

## Where it is
- In this package: `formal/polygon_pairing_lean_formalization_2026-12-09/`, with the comment
  errata listed in its `ERRATA_2026-12-09.md` (no Lean code changed).
- Project: `math_Toeplitz/formal/pairing/` (Lean/mathlib v4.35.0).
- Packet: `math_Toeplitz/deliverables/packets/polygon_pairing/polygon_pairing_lean_formalization_2026-12-09.zip`
  (sources, README, `lake build` log, `#print axioms` output, SHA-256 sums).

## Build status (2026-12-09)
`lake build` completed successfully (2278 jobs). No `sorry`, `admit` or user `axiom`.
55 theorems carry a `#print axioms` line (9 + 30 + 16 across `Identities`, `Rev4`,
`Estimates`); all depend only on `propext`, `Classical.choice`, `Quot.sound`. Helper lemmas
and definitions without such a line compiled but were not individually listed.

## Correspondence with `main.tex` (line numbers of the current file; the comments inside the Lean
sources use the numbering before the introduction was added, 17 lower)
| Lines | Content | Lean |
|---|---|---|
| 201-204 | Laplace identity `DF V = 0`, `V_i = (-1)^i det DF_{\hat i}` | `mulVec_cof` |
| 208-220 | `E∘c = -E`, `K∘c = -K - u·E`, `det M = -1`, `V' = V` | `E_c`, `K_c`, `det_Mcyc`, `cof_cyclic_orientation` (matrix identity only) |
| 221-223 | rotations preserve the orientation | `E_rot`, `K_rot`, `det_rot` |
| 262-269 | two-corner kernel and cofactor | `cof_cc`, `DFcc_mulVec_w` |
| 286-291, 330-333 | distance expansions | `cc_distance`, `ce_distance` |
| 311-323 | corner-edge branch and cofactor | `ce_E_zero`, `ce_K_formula`, `ce_branch`, `cof_ce` |
| 334-342 | zero set `Y² = 2ds - s²` | `ce_zero_set` |
| 413-418, 444-454 | (L1), (B), (C) of Lemma 4.1, quantitative | `cone_L1`, `oneRay_L1`, `oppositeSign_L1` |
| 383-399 | Table 1, the two pair partitions | `partition_adjacent`, `partition_opposite` |
| 487-492 | cone estimate with explicit `rho` | `cone_rho`, `cone_bound` |
| 494-496 | exhaustion of supports | `ray_exhaust` |
| 501-512 | slope order and choice of `rho` | `ray_gap_bound`, `rho_slope`, `slope_order`, `slope_order_of_cone` |
| 514-521 | vertical order | `vertical_order` |
| 631 | rectangle space parametrization | `rect_param_EK`, `rect_of_EK` |
| 641-666, 717-719 | incidence minors, Lemma 5.2 | `gInc_step_A/B`, `same_minor`, `same_minor_ne`, `shared_minor_entries`, `minor_det_pos` |
| 677-692 | Table 2 (four rows) | `fourrow1`-`fourrow4` |
| 765-793 | conic example `det Q = 3`, H2 minors | `conic_E_iff`, `conic_K`, `det_Qconic`, `conic_form`, `adj_minor`, `opp_minor` |
| 818-844 | stationary coefficients, right-angle quadratic | `stationary_expand`, `stationary_coef`, `stationary_not_both_zero`, `right_angle_quadratic`, `opposite_line_linear` |

No error was found in these formulas or estimates.

## Not formalized
Implicit function theorem steps; compactness and the subsequence argument of Lemma 4.1;
use of the estimates to identify the support assignment (Lemma 4.2 is formalized only as its
numerical estimates, not as a statement about neighborhoods of polygons); Lemmas 5.1-5.5
beyond the algebra above (genericity, semialgebraic dimension counts, closure and density);
the classification of compact one-manifolds; Theorem 1.1 and Corollary graceful.

## Caveats on the Lean statements
- `adj_minor` and `opp_minor` take the partial derivatives as written out (checked with
  computer algebra), not derived in Lean. The same holds for the Jacobians `DFcc` and `DFce`
  behind `cof_cc` and `cof_ce`: Lean checks the cofactors of these hand-entered matrices, not
  that they are the derivatives of F (checked in SymPy, `checks/sec23_checks.py`).
- `cof_cyclic_orientation` is the matrix identity; the calculus step `dF' = M dF` is not
  formalized.
- `vertical_order` uses `|u_x| < |u_y|` instead of the `sqrt(3)/2` arithmetic of line 501;
  same conclusion, slightly different constants.
- `slope_order_of_cone` takes `|(eta,m)| <= 1/chi` as a hypothesis.
- The estimates are stated for vectors with explicit bounds, not as limits.

## Related evidence packets (numerical, same folder of packets)
- `polygon_pairing_numerical_campaign_2026-12-08.zip` (random polygons).
- `polygon_pairing_near_degenerate_campaign_2026-12-08.zip` (near-degenerate polygons;
  16 of 510 unresolved in that campaign; all 16, and the 70 nearest-match-only polygons,
  resolved with strict matching in `numerical/near_degenerate_strict_retrace_2026-12-08/`).
