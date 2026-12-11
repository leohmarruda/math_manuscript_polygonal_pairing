# Scoping a Lean statement of the Saddle Conjecture

Date: 2026-12-09. Purpose: decide what it would take to state Schwartz's Saddle Conjecture in
Lean 4 with mathlib, and to contribute the statement to Google DeepMind's
[Formal Conjectures](https://github.com/google-deepmind/formal-conjectures) repository. A
formal *statement* is far cheaper than a formal *proof*: it needs definitions and one theorem
with `sorry`, not the argument.

The Lean below is an **uncompiled sketch**. The mathlib names used (`EuclideanSpace`,
`segment`, `IsLocalExtrOn`, `connectedComponentIn`, `Homeomorph`) exist as far as I know, but
nothing here has been checked by `lake build`.

## Why contribute the statement

- Formal Conjectures collects open problems from the literature as Lean statements; AI provers
  and people use it as a target. A formal proof or counterexample produced there would be
  independent verification of the result in this repository.
- Its contribution guide accepts "open problems and conjectures from literature", with
  category `research open` for a problem with no accepted proof. That is the honest category
  here: the candidate proof in this repository is unrefereed.
- Long proofs are not stored there. If a formal proof is ever completed, it stays in its own
  repository and is linked with `@[formal_proof using lean4 at "..."]`.

## The source statement

Schwartz, *Four Lines and a Rectangle*, §3.1 (author's preprint):

- **Diameter:** a chord A of the polygon γ such that, at each endpoint A_j, the polygon near
  A_j lies on one side of the line B_j perpendicular to A at A_j.
- **Extreme diameter:** a diameter that is an extremum of the distance function on γ × γ.
  **Saddle:** a diameter that is not extreme.
- **Proper arc:** an arc component of the space I(γ) of inscribed rectangles along which the
  aspect ratio tends to 0 or ∞ at both ends, the degenerating rectangles accumulating on a
  pair of diameters.
- **Conjecture:** "generically the proper arcs of I(γ) always connect extreme diameters to
  saddles." The section does not define "generic"; its Theorem 3.1 holds for an open dense set
  of polygons, and the text notes that the square is an exception.

## Definitions needed

| Object | Formalization | Effort |
|---|---|---|
| Plane | `EuclideanSpace ℝ (Fin 2)` (written ℝ² below) | none |
| Polygon boundary | union of `segment ℝ (v i) (v (i+1))` over `i : Fin N` | small |
| Simple polygon | injective vertices; nonadjacent edges disjoint; adjacent edges meet only at the shared vertex | small |
| Counterclockwise rectangle | `P0 - P1 + P2 - P3 = 0`, `⟪P1 - P0, P3 - P0⟫ = 0`, `0 < det (P1 - P0) (P3 - P0)` | small |
| Rectangle space and its closure | subset of `Fin 4 → ℝ²` (vertex tuples instead of curve parameters; equivalent because a simple polygon is homeomorphic to a circle) | small |
| Diameter | Schwartz's local one-side condition at both endpoints | small |
| Extreme diameter | `IsLocalExtrOn (fun z => dist z.1 z.2) (Γ ×ˢ Γ) (p, q)` | none |
| Arc component and its ends | component homeomorphic to `Set.Icc 0 1`; ends are the images of 0 and 1 | small |
| Boundary state | a cyclic shift of `(p, p, q, q)` | small |
| Generic | an open set of simple N-gons whose closure contains all simple N-gons | none |

Formal Conjectures also asks for basic API tests of bespoke definitions (category `test` or
`API`), for example that a square is a simple polygon and that its diagonals are diameters.

## Statement sketch (uncompiled)

```lean
open scoped RealInnerProductSpace

local notation "ℝ²" => EuclideanSpace ℝ (Fin 2)

def polygonBoundary {N : ℕ} [NeZero N] (v : Fin N → ℝ²) : Set ℝ² :=
  ⋃ i, segment ℝ (v i) (v (i + 1))

def IsSimplePolygon {N : ℕ} [NeZero N] (v : Fin N → ℝ²) : Prop :=
  Function.Injective v ∧
  (∀ i j : Fin N, j ≠ i → j ≠ i + 1 → i ≠ j + 1 →
      Disjoint (segment ℝ (v i) (v (i + 1))) (segment ℝ (v j) (v (j + 1)))) ∧
  (∀ i : Fin N, segment ℝ (v i) (v (i + 1)) ∩ segment ℝ (v (i + 1)) (v (i + 2)) = {v (i + 1)})

def det2 (a b : ℝ²) : ℝ := a 0 * b 1 - a 1 * b 0

def IsCCWRectangle (P : Fin 4 → ℝ²) : Prop :=
  P 0 - P 1 + P 2 - P 3 = 0 ∧ ⟪P 1 - P 0, P 3 - P 0⟫ = 0 ∧ 0 < det2 (P 1 - P 0) (P 3 - P 0)

def rectClosure (Γ : Set ℝ²) : Set (Fin 4 → ℝ²) :=
  closure {P | (∀ i, P i ∈ Γ) ∧ IsCCWRectangle P}

def OneSideAt (Γ : Set ℝ²) (a b : ℝ²) : Prop :=
  ∃ ε > 0, (∀ x ∈ Γ ∩ Metric.ball a ε, 0 ≤ ⟪x - a, b - a⟫) ∨
           (∀ x ∈ Γ ∩ Metric.ball a ε, ⟪x - a, b - a⟫ ≤ 0)

def IsDiameter (Γ : Set ℝ²) (p q : ℝ²) : Prop :=
  p ∈ Γ ∧ q ∈ Γ ∧ p ≠ q ∧ OneSideAt Γ p q ∧ OneSideAt Γ q p

def IsExtremeDiameter (Γ : Set ℝ²) (p q : ℝ²) : Prop :=
  IsDiameter Γ p q ∧ IsLocalExtrOn (fun z : ℝ² × ℝ² => dist z.1 z.2) (Γ ×ˢ Γ) (p, q)

def IsBoundaryState (e : Fin 4 → ℝ²) (p q : ℝ²) : Prop :=
  ∃ k : Fin 4, e = fun i => ![p, p, q, q] (i + k)

/-- English version: "For a generic simple polygon, every proper arc of the space of
inscribed rectangles connects an extreme diameter to a saddle." (Schwartz, Four Lines and a
Rectangle, §3.1.) -/
@[category research open, AMS 51]
theorem saddle_conjecture (N : ℕ) [NeZero N] (hN : 3 ≤ N) :
    ∃ U : Set (Fin N → ℝ²), IsOpen U ∧ U ⊆ {v | IsSimplePolygon v} ∧
      {v | IsSimplePolygon v} ⊆ closure U ∧
      ∀ v ∈ U, ∀ x ∈ rectClosure (polygonBoundary v),
        ∀ h : connectedComponentIn (rectClosure (polygonBoundary v)) x ≃ₜ Set.Icc (0 : ℝ) 1,
        ∀ p q p' q' : ℝ²,
          IsDiameter (polygonBoundary v) p q → IsDiameter (polygonBoundary v) p' q' →
          IsBoundaryState (h.symm ⟨0, by norm_num⟩) p q →
          IsBoundaryState (h.symm ⟨1, by norm_num⟩) p' q' →
          Xor (IsExtremeDiameter (polygonBoundary v) p q)
              (IsExtremeDiameter (polygonBoundary v) p' q') := by
  sorry
```

Possible variants to add in the same file:
- `research solved`: Schwartz's Theorem 3.2, the case of generic convex quadrilaterals
  (N = 4 with a convexity hypothesis).
- `research open`: the graceful-arc version reported in *Inscribed Rectangle Coincidences*.

## Fidelity questions a reviewer will ask

1. **Proper arcs as hypotheses.** The sketch puts "the ends are boundary states of diameters"
   in the hypotheses, as Schwartz's definition of a proper arc does, instead of claiming it.
   This is the weaker and more faithful reading. Theorem 1.1 of the paper proves the stronger
   form generically.
2. **Labeled versus unlabeled rectangles.** The sketch uses labeled vertex tuples, as the
   paper does. Schwartz's I(γ) may identify relabelings. Each unlabeled arc lifts to four
   labeled ones with the same end diameters, so the statements should agree; this needs a
   sentence in the docstring.
3. **Closure components versus arc components of I(γ).** The sketch quantifies over
   components of the closure. For generic polygons these are the closures of the arcs of I(γ);
   for nongeneric ones they can merge, which the genericity clause covers.
4. **Extremum.** "Extremum of the distance function" is read as a non-strict local
   extremum on γ × γ. Under genericity, strict and non-strict agree.
5. **Generic.** Read as "holds on an open dense set of simple N-gons, for each N ≥ 3",
   matching Theorem 3.1 of *Four Lines*. Schwartz does not fix the notion.
6. **Diameter.** "Lies on one side" is formalized as a closed half-plane condition on a small
   neighborhood of each endpoint, matching the definition the paper compares with in
   Lemma 1.3.

## Effort estimate (~)

| Step | Estimate |
|---|---|
| Lean environment with mathlib and Formal Conjectures, `lake build` | half a day |
| Definitions, statement and variants, compiled | 1–3 days with AI assistance |
| API tests for the bespoke definitions | 1–2 days |
| Fidelity review and docstrings | depends on maintainers' review |
| **Full formal proof of Theorem 1.1 (separate project)** | months; needs the classification of compact one-manifolds, implicit function arguments and semialgebraic dimension theory, much of it absent from mathlib |

## Suggested process

1. Open an issue in Formal Conjectures proposing the Saddle Conjecture, with the source,
   the informal statement and the fidelity questions above. Their guide asks contributors to
   open an issue describing what they plan to contribute.
2. If maintainers agree, compile the definitions and statement, add the tests, and open a pull
   request. Mention the candidate proof in the issue, not in the problem file, because the
   category stays `research open` until a proof is accepted.
3. Keep this repository's `claims.yaml` record `conj-saddle-schwartz` linked to the eventual
   Formal Conjectures entry.
