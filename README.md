# Extremum–saddle pairing for polygonal rectangle families

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25022328.svg)](https://doi.org/10.5281/zenodo.25022328)

Leo H. M. Arruda — unrefereed candidate proof, version 1.0, December 9, 2026.

> **Status:** unrefereed candidate proof. Not reviewed by a specialist; checked by the author,
> by AI models, symbolically, numerically and partly in Lean 4.
>
> **AI use:** the argument was developed with substantial help from AI language models
> (GPT-6 and Claude Opus), which also wrote most of the check scripts and the Lean code. The
> author directed the work and checked it, but cannot certify every step.
>
> **Verification:** [`paper/notes/VERIFICATION.md`](paper/notes/VERIFICATION.md) lists each
> step of the proof and how it was checked. Local identities and estimates are checked
> symbolically and in Lean; the global and topological steps rely on reading only. An
> adversarial audit by AI models is under way:
> [`paper/notes/AUDIT_LOG.md`](paper/notes/AUDIT_LOG.md).
>
> **Novelty:** no prior proof found within a bounded search dated December 9, 2026; the closest
> work is Greene–Lobb, arXiv:2604.17116. Report:
> [`paper/notes/NOVELTY_CHECK_2026-12-09.md`](paper/notes/NOVELTY_CHECK_2026-12-09.md).
>
> **Known weak points:** the compactness argument of Lemma 4.1; the neighborhood statement of
> Lemma 4.2; the assembly into a compact one-manifold (Theorem 1.1); the semialgebraic
> dimension counts and closure arguments of Section 5. Please report problems, or prior work
> the search missed, in the [issue tracker](https://github.com/leohmarruda/math_manuscript_polygonal_pairing/issues).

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
| `paper/notes/VERIFICATION.md` | Step-by-step verification status of the proofs |
| `paper/notes/NOVELTY_CHECK_2026-12-09.md` | Literature search for prior proofs: sources, verdicts and limits |
| `paper/notes/AUDIT_LOG.md` | Adversarial audit rounds: objections and their resolutions |
| `paper/notes/LEAN_STATEMENT_SCOPING.md` | What a Lean statement of the Saddle Conjecture would need, with an uncompiled sketch |
| `claims.yaml` | Machine-readable record of every definition, hypothesis, theorem and lemma: statement, dependencies, verification status |
| `paper/notes/LEAN_FORMALIZATION_NOTE_2026-12-09.md` | Correspondence between Lean theorems and `main.tex` line numbers |
| `checks/` | SymPy/NumPy checks of the identities in Sections 2, 3 and 5, and an independent re-classification of diameter types |
| `numerical/polygon_pairing_numerical_campaign_2026-12-08/` | Continuation campaign on 1,759 random simple polygons (N = 3–10) |
| `numerical/polygon_pairing_near_degenerate_campaign_2026-12-08/` | Campaign on 510 polygons perturbed to within 10⁻²–10⁻³ of a degeneracy |
| `numerical/near_degenerate_strict_retrace_2026-12-08/` | Strict re-trace that resolves the unresolved and loosely matched cases of the near-degenerate campaign |
| `formal/polygon_pairing_lean_formalization_2026-12-09/` | Lean 4 / mathlib formalization of the finite identities and of the inequalities behind Lemmas 4.1–4.2 |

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

## Changes

Each release is archived on Zenodo. Earlier versions stay available there.

- **Since v1.0 (not yet released):** DOI badge and citation for v1.0 added; `claims.yaml`
  (machine-readable claim records); `paper/notes/LEAN_STATEMENT_SCOPING.md`.

- **v1.0 (2026-12-09)**, first archived release, DOI [10.5281/zenodo.25022328](https://doi.org/10.5281/zenodo.25022328). Changes from the initial upload:
  - Manuscript: title-page status "unrefereed candidate proof"; Greene–Lobb
    (arXiv:2604.17116) cited in §1.2; Lemma 4.1 now states that every point of X∖R is a
    collision (audit round 1, item 1); the placeholders in §7 replaced by the repository
    link; §7 points to the literature search.
  - Added `paper/notes/VERIFICATION.md`, `NOVELTY_CHECK_2026-12-09.md` and `AUDIT_LOG.md`.
  - README status banner; `.zenodo.json` metadata for archiving.
  - Lean folder: `SHA256SUMS.txt` recomputed after Git's line-ending conversion (ERRATA
    item 5); no Lean code changed.
  - Removed the old `supplementary_audits/` folder.

## Citing

Arruda, L. H. M. (2026). *Extremum-saddle pairing for polygonal rectangle families*
(Version 1.0) [Preprint, unrefereed]. Zenodo. https://doi.org/10.5281/zenodo.25022328

See also [`CITATION.cff`](CITATION.cff). Repository:
https://github.com/leohmarruda/math_manuscript_polygonal_pairing. Each release is archived on
Zenodo with its own DOI; cite the version you used.

## License

- Manuscript, notes and other text: [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- Code (Python scripts and Lean sources): [MIT](LICENSE).
