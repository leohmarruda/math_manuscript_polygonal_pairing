import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Notation

/-!
# Algebraic identities of the polygon-rectangle pairing manuscript
(revision2, `main.tex`, Sections 2-3.)  Finite polynomial identities only;
no claim about Lemmas 4.1/4.2, compactness or the implicit function theorem.
-/

namespace Pairing

abbrev Pt := ℝ × ℝ

def dot (a b : Pt) : ℝ := a.1 * b.1 + a.2 * b.2

/-- `E = P0 - P1 + P2 - P3` (eq:F). -/
def E (P0 P1 P2 P3 : Pt) : Pt := (P0.1 - P1.1 + P2.1 - P3.1, P0.2 - P1.2 + P2.2 - P3.2)

/-- `K = (P1-P0)·(P3-P0)` (eq:F). -/
def K (P0 P1 P2 P3 : Pt) : ℝ := dot (P1.1 - P0.1, P1.2 - P0.2) (P3.1 - P0.1, P3.2 - P0.2)

/-- Cyclic relabeling `c(P0,P1,P2,P3) = (P1,P2,P3,P0)` (eq:cyclic). -/
def c (P : Pt × Pt × Pt × Pt) : Pt × Pt × Pt × Pt := (P.2.1, P.2.2.1, P.2.2.2, P.1)

def EE (P : Pt × Pt × Pt × Pt) : Pt := E P.1 P.2.1 P.2.2.1 P.2.2.2
def KK (P : Pt × Pt × Pt × Pt) : ℝ := K P.1 P.2.1 P.2.2.1 P.2.2.2

/-- eq:cyclic, first part: `E ∘ c = -E`. -/
theorem E_c (P : Pt × Pt × Pt × Pt) : EE (c P) = -(EE P) := by
  obtain ⟨⟨a, b⟩, ⟨c', d⟩, ⟨e, f⟩, ⟨g, h⟩⟩ := P
  simp only [EE, E, c, Prod.mk.injEq, Prod.neg_mk]; constructor <;> ring

/-- eq:cyclic, second part: `K ∘ c = -K - u·E`, `u = P1 - P0`. -/
theorem K_c (P : Pt × Pt × Pt × Pt) :
    KK (c P) = -(KK P) - dot (P.2.1.1 - P.1.1, P.2.1.2 - P.1.2) (EE P) := by
  obtain ⟨⟨a, b⟩, ⟨c', d⟩, ⟨e, f⟩, ⟨g, h⟩⟩ := P
  simp only [KK, K, EE, E, c, dot]; ring

/-- On `E = 0`, `K ∘ c = -K`. -/
theorem K_c_of_E_zero (P : Pt × Pt × Pt × Pt) (h : EE P = 0) : KK (c P) = -(KK P) := by
  rw [K_c, h]; simp [dot]

/-- Four-fold iterate returns the original labeling. -/
theorem c_four (P : Pt × Pt × Pt × Pt) : c (c (c (c P))) = P := by
  obtain ⟨a, b, d, e⟩ := P; rfl

/-! ### Corner-corner model (eq:ccpoints, eq:cckernel) -/

section CC
variable (ηp ηq α β γ δ d : ℝ)

/-- Jacobian `DF(0)` of `(E_x, E_y, K)` in `(r0,r1,r2,r3)` at the collision. -/
def DFcc : Matrix (Fin 3) (Fin 4) ℝ :=
  !![ηp, -ηp, ηq, -ηq; α, -β, γ, -δ; -d*ηp, d*ηp, 0, 0]

/-- Signed cofactors `(-1)^i det DF_{\hat i}` (the vector `V` of eq:orientation). -/
def cof (M : Matrix (Fin 3) (Fin 4) ℝ) : Fin 4 → ℝ := fun i =>
  (-1) ^ (i : ℕ) * (M.submatrix id (Fin.succAbove i)).det

/-- eq:cckernel. Pure polynomial identity (no `η² = 1` needed). -/
theorem cof_cc :
    cof (DFcc ηp ηq α β γ δ d) =
      ![-(d*ηp*ηq)*(δ-γ), -(d*ηp*ηq)*(δ-γ), -(d*ηp*ηq)*(α-β), -(d*ηp*ηq)*(α-β)] := by
  ext i; fin_cases i <;> simp [cof, DFcc, Matrix.det_fin_three, Fin.succAbove] <;> ring

/-- The kernel vector `w = (k_q,k_q,k_p,k_p)` of `DF(0)` (eq:cckernel). -/
theorem DFcc_mulVec_w :
    (DFcc ηp ηq α β γ δ d).mulVec ![δ-γ, δ-γ, α-β, α-β] = 0 := by
  ext i; fin_cases i <;> simp [DFcc, Matrix.mulVec, dotProduct, Fin.sum_univ_four]; ring

/-- eq:ccdistance, with `p' = (ηp s, m s)`, `q' = (d + ηq t, n t)`. -/
theorem cc_distance (s t m n : ℝ) :
    ((d + ηq*t - ηp*s)^2 + (n*t - m*s)^2) / 2 - d^2/2 =
      d*(ηq*t - ηp*s) + ((ηq*t - ηp*s)^2 + (n*t - m*s)^2)/2 := by ring

end CC

/-! ### Corner-edge model (eq:cepoints ... eq:cedistance) -/

section CE
variable (η α β d : ℝ)

/-- `P_i` of eq:cepoints in coordinates `(r0, r1, y2, y3)`. -/
def ceE (r0 r1 y2 y3 : ℝ) : ℝ × ℝ × ℝ :=
  (η*r0 - η*r1, α*r0 - β*r1 + y2 - y3,
   η*(r1-r0)*(d - η*r0) + (β*r1 - α*r0)*(y3 - α*r0))

/-- `E = 0` forces `r0 = r1` and `y3 - y2 = k r0` (uses `η ≠ 0`). -/
theorem ce_E_zero (hη : η ≠ 0) {r0 r1 y2 y3 : ℝ}
    (hx : η*r0 - η*r1 = 0) (hy : α*r0 - β*r1 + y2 - y3 = 0) :
    r1 = r0 ∧ y3 - y2 = (α-β)*r0 := by
  have h : r1 = r0 := by
    have : η * (r0 - r1) = 0 := by linarith
    rcases mul_eq_zero.mp this with h | h
    · exact absurd h hη
    · linarith
  subst h; exact ⟨rfl, by linarith⟩

/-- On `E = 0`, `K = -k h (y3 - α h)` (here `h = r0`). -/
theorem ce_K_formula {h y2 y3 : ℝ} :
    (ceE η α β d h h y2 y3).2.2 = -((α-β)*h)*(y3 - α*h) := by
  simp only [ceE]; ring

/-- eq:cebranch: for `h ≠ 0`, `k ≠ 0`, `F = 0` iff `(y2, y3) = (βh, αh)`. -/
theorem ce_branch {h y2 y3 : ℝ} (hh : h ≠ 0) (hk : α - β ≠ 0)
    (hy : α*h - β*h + y2 - y3 = 0) (hK : (ceE η α β d h h y2 y3).2.2 = 0) :
    y2 = β*h ∧ y3 = α*h := by
  rw [ce_K_formula η α β d] at hK
  have h1 : (α-β)*h ≠ 0 := mul_ne_zero hk hh
  have : y3 - α*h = 0 := by
    rcases mul_eq_zero.mp (by linarith : ((α-β)*h)*(y3 - α*h) = 0) with h2 | h2
    · exact absurd h2 h1
    · exact h2
  constructor <;> linarith

/-- Jacobian of `(E_x,E_y,K)` in `(r0,r1,y2,y3)` along the branch `(h,h,βh,αh)`. -/
def DFce (h : ℝ) : Matrix (Fin 3) (Fin 4) ℝ :=
  !![η, -η, 0, 0; α, -β, 1, -1; -η*(d-η*h) + (α-β)*α*h, η*(d-η*h), 0, -(α-β)*h]

/-- eq:cekernel: `cof DF = η k h (1,1,β,α)`. -/
theorem cof_ce (hη : η^2 = 1) (h : ℝ) :
    cof (DFce η α β d h) = ![η*(α-β)*h, η*(α-β)*h, η*(α-β)*h*β, η*(α-β)*h*α] := by
  ext i; fin_cases i <;> simp [cof, DFce, Matrix.det_fin_three, Fin.succAbove] <;>
    linear_combination (exp := 1) (0:ℝ) * hη

/-- eq:cedistance, with `p' = (η s, m s)`, `q' = (d, y)`, `η² = 1`. -/
theorem ce_distance (hη : η^2 = 1) (s m y : ℝ) :
    ((d - η*s)^2 + (y - m*s)^2) / 2 - d^2/2 = -d*η*s + s^2/2 + (y - m*s)^2/2 := by
  linear_combination (s^2/2) * hη

end CE

#print axioms E_c
#print axioms K_c
#print axioms cof_cc
#print axioms DFcc_mulVec_w
#print axioms cc_distance
#print axioms ce_E_zero
#print axioms ce_branch
#print axioms cof_ce
#print axioms ce_distance

end Pairing