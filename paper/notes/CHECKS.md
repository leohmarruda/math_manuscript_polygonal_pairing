# Checks run on the manuscript

These checks confirm identities, local computations and numerical behavior. They are not a
verdict on the correctness of the whole proof or on its novelty. Section and equation numbers
refer to `paper/main.tex`.

## Symbolic (SymPy / NumPy), folder `checks/`
- `sec23_checks.py` (Sections 2–3): the Laplace identity DF·V = 0; cyclic relabeling and plane
  rotation preserve the oriented tangent (200 and 100 random rectangles); both end-model
  cofactors and distance expansions; inward signs on the exact corner–edge branch. All pass.
- `sec5_identities_check.py` (Section 5): endpoint derivatives and the four directional minors
  of Lemma 5.2 (the first equals |v|²(B−A)·v exactly on incidence); infeasibility of every row
  of Table 2; the example conic and det Q = 3; the minors for adjacent and opposite repetition;
  p₀/z₀² − p₂/(1+z₁²) = 1; the leading coefficient φ(u·v); the face minor −a c_x d_y; invariance
  of F under the label reflection. All pass.
- `typing_check.py`: reclassifies every stable diameter of the random-polygon campaign as
  minimum, maximum or saddle by sampling the distance function directly: 17,918 diameters,
  0 mismatches with the campaign's labels.

## Numerical, folder `numerical/`
- Random simple polygons, N = 3–10: 1,759 polygons. Every interval traced from every stable
  diameter joins an extremal to a saddle diameter, the orientation points inward exactly at
  extremal ends, and the ends pair reciprocally. First-run failures were traced to tracer
  settings and cleared on rerun.
- Near-degenerate polygons, N = 4–10: 510 polygons perturbed to within 10⁻²–10⁻³ of a
  degeneracy. The campaign left 16 unresolved and 70 matched only loosely; the strict re-trace
  in `near_degenerate_strict_retrace_2026-12-08/` resolves all 86 with end-matching radius
  10⁻³ and no failure of any check. 5,286 diameters reclassified independently, 0 mismatches.
- Not tested: adversarial searches, polygons closer to degeneracy, the hypotheses (H2)–(H3)
  themselves, constant cyclic order, circle components.

## Lean 4, folder `formal/`
- The finite identities of Sections 2, 3 and 5, Tables 1 and 2, and the explicit inequalities
  behind Lemmas 4.1 and 4.2, with no `sorry` and only the standard axioms (build log and axiom
  audit included). The Jacobian matrices are entered by hand rather than derived. See
  `LEAN_FORMALIZATION_NOTE_2026-12-09.md` for the theorem-by-line correspondence.
- Not formalized: the implicit function theorem steps, the compactness argument, the
  semialgebraic dimension counts and the classification of compact one-manifolds.
