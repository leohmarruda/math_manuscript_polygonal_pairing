# Extremum–saddle pairing for polygonal rectangle families

Leo H. M. Arruda — working draft for mathematical review, December 9, 2026.

> **Status.** This is a *candidate* proof, developed with substantial help from AI language
> models (GPT-6 and Claude Opus) and checked by the author. Its correctness and priority have
> not been independently certified. The symbolic, numerical and Lean checks in this repository
> confirm identities, local computations and numerical behavior; they are not a verdict on
> the correctness or novelty of the argument.

## The result in one paragraph

Schwartz's Saddle Conjecture asserts that, for a generic polygon, each interval component of
the space of inscribed rectangles joins a distance-extremal diameter to a distance-saddle
diameter. The manuscript gives a candidate proof for an open dense set of simple polygons with
a fixed number of vertices. The method is an orientation of the space of inscribed rectangles,
defined by cofactors of the constraint Jacobian, which is invariant under cyclic relabeling,
extends across polygon corners and points into a component exactly at its extremal end.

**Read first:** [`paper/main.pdf`](paper/main.pdf).

## Contents

| Path | What it is |
|---|---|
| `paper/main.tex`, `paper/main.pdf` | The manuscript |
| `paper/notes/CHECKS.md` | Which symbolic, numerical and Lean checks were run, and what they show |
| `paper/notes/LEAN_FORMALIZATION_NOTE_2026-12-09.md` | Correspondence between Lean theorems and `main.tex` line numbers |
| `checks/` | SymPy/NumPy checks of the identities in Sections 2, 3 and 5, and an independent re-classification of diameter types |
| `numerical/polygon_pairing_numerical_campaign_2026-12-08/` | Continuation campaign on 1,759 random simple polygons (N = 3–10) |
| `numerical/polygon_pairing_near_degenerate_campaign_2026-12-08/` | Campaign on 510 polygons perturbed to within 10⁻²–10⁻³ of a degeneracy |
| `numerical/near_degenerate_strict_retrace_2026-12-08/` | Strict re-trace that resolves the unresolved and loosely matched cases of the near-degenerate campaign |
| `formal/polygon_pairing_lean_formalization_2026-12-09/` | Lean 4 / mathlib formalization of the finite identities and of the inequalities behind Lemmas 4.1–4.2 |
| `supplementary_audits/` | Earlier audits and the research record (see the README there) |

Each folder has its own README with scope and limits.

## Reproducing

- **Paper:** `cd paper && pdflatex main.tex && pdflatex main.tex` (TeX Live; packages
  `amsmath`, `amssymb`, `booktabs`, `float`).
- **Symbolic checks:** Python 3 with SymPy and NumPy.
  `python checks/sec5_identities_check.py`, `python checks/sec23_checks.py`.
- **Diameter re-classification:**
  `python checks/typing_check.py numerical/polygon_pairing_numerical_campaign_2026-12-08`.
- **Numerical campaigns:** Python 3 with NumPy and SciPy; see the README in each folder
  (the full campaigns take tens of minutes on several cores).
- **Lean:** Lean 4.35.0 with mathlib v4.35.0; see
  `formal/polygon_pairing_lean_formalization_2026-12-09/README.md`.

Local paths in the run logs were replaced by `<scratch>`.

## What is not covered

The global and topological steps of the proof — the implicit function theorem steps, the
compactness argument, the semialgebraic dimension counts and the classification of compact
one-manifolds — are argued in the manuscript but not formalized. The numerical campaigns use
random perturbations, not adversarial searches, and do not test the hypotheses (H2)–(H3)
themselves. Independent specialist review remains necessary.

## Citing

See [`CITATION.cff`](CITATION.cff). If this repository is archived on Zenodo, cite the DOI
of the release.

## License

- Manuscript, notes and other text: [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- Code (Python scripts and Lean sources): [MIT](LICENSE).
