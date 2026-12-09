import Pairing.Identities
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-!
# Revision 4 (2026-12-08): further algebraic facts
Sections 2 and 5 of `polygon_rectangle_pairing_revision4_2026-12-08/main.tex`.
Only finite polynomial / linear-algebra facts.  No claim about the implicit function
theorem, semialgebraic dimension counts, compactness or 1-manifold classification.
-/

namespace Pairing

/-! ### Orientation (main.tex lines 184-206) -/

/-- Laplace expansion: `DF · V = 0` for `V_i = (-1)^i det DF_{\hat i}` (line 187). -/
theorem mulVec_cof (M : Matrix (Fin 3) (Fin 4) ℝ) : M.mulVec (cof M) = 0 := by
  ext i; fin_cases i <;>
  simp [cof, Matrix.mulVec, dotProduct, Fin.sum_univ_four, Matrix.det_fin_three, Fin.succAbove] <;>
  ring

/-- `cof (A * J) = det A • cof J` for a `3×3` matrix `A` (Cauchy-Binet for minors). -/
theorem cof_mul (A : Matrix (Fin 3) (Fin 3) ℝ) (J : Matrix (Fin 3) (Fin 4) ℝ) (i : Fin 4) :
    cof (A * J) i = A.det * cof J i := by
  have : (A * J).submatrix id (Fin.succAbove i) = A * J.submatrix id (Fin.succAbove i) := by
    ext r c; simp [Matrix.mul_apply, Matrix.submatrix_apply]
  simp only [cof, this, Matrix.det_mul]; ring

/-- The matrix `M` of line 199. -/
def Mcyc (ux uy : ℝ) : Matrix (Fin 3) (Fin 3) ℝ := !![-1, 0, 0; 0, -1, 0; -ux, -uy, -1]

/-- `det M = -1` (line 199). -/
theorem det_Mcyc (ux uy : ℝ) : (Mcyc ux uy).det = -1 := by
  simp [Mcyc, Matrix.det_fin_three]

/-- Relabeling columns by `j ↦ j+1` (a 4-cycle, sign `-1`) negates the signed cofactors,
shifted by one. -/
theorem cof_shift (J : Matrix (Fin 3) (Fin 4) ℝ) (j : Fin 4) :
    cof (J.submatrix id (· + 1)) j = -(cof J (j + 1)) := by
  fin_cases j <;>
  simp [cof, Matrix.det_fin_three, Fin.succAbove, Matrix.submatrix_apply] <;>
  ring

/-- `V' = V` (lines 201-203): if `J' = M · J · Π` with `det M = -1` and `Π` the 4-cycle of
columns, then `V'_j = V_{j+1}`, i.e. the cyclic relabeling preserves the induced orientation. -/
theorem cof_cyclic_orientation (ux uy : ℝ) (J : Matrix (Fin 3) (Fin 4) ℝ) (j : Fin 4) :
    cof (Mcyc ux uy * J.submatrix id (· + 1)) j = cof J (j + 1) := by
  rw [cof_mul, det_Mcyc, cof_shift]; ring

/-! ### Rotations preserve `E`-rotation and `K` (lines 204-206) -/

/-- Rotation by `(c, s)`. -/
def rot (c s : ℝ) (p : Pt) : Pt := (c * p.1 - s * p.2, s * p.1 + c * p.2)

theorem E_rot (c s : ℝ) (P0 P1 P2 P3 : Pt) :
    E (rot c s P0) (rot c s P1) (rot c s P2) (rot c s P3) = rot c s (E P0 P1 P2 P3) := by
  simp only [E, rot, Prod.mk.injEq]; constructor <;> ring

theorem K_rot (c s : ℝ) (h : c ^ 2 + s ^ 2 = 1) (P0 P1 P2 P3 : Pt) :
    K (rot c s P0) (rot c s P1) (rot c s P2) (rot c s P3) = K P0 P1 P2 P3 := by
  simp only [K, rot, dot]
  linear_combination
    ((P1.1 - P0.1) * (P3.1 - P0.1) + (P1.2 - P0.2) * (P3.2 - P0.2)) * h

/-- The `2×2` rotation matrix acting on `(E_x, E_y)` has determinant one. -/
theorem det_rot (c s : ℝ) (h : c ^ 2 + s ^ 2 = 1) :
    (!![c, -s; s, c] : Matrix (Fin 2) (Fin 2) ℝ).det = 1 := by
  simp [Matrix.det_fin_two]; linarith

/-! ### Rectangle space (eq:rectspace, line 614) -/

def det2 (a b : Pt) : ℝ := a.1 * b.2 - a.2 * b.1
def Jr (a : Pt) : Pt := (-a.2, a.1)

/-- `R = (p, p+u, p+u+hJu, p+hJu)` satisfies the rectangle equations. -/
theorem rect_param_EK (p u : Pt) (h : ℝ) :
    EE (p, p + u, p + u + h • Jr u, p + h • Jr u) = 0 ∧
    KK (p, p + u, p + u + h • Jr u, p + h • Jr u) = 0 := by
  constructor
  · simp only [EE, E, Jr, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
    ext <;> simp <;> ring
  · simp only [KK, K, dot, Jr, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
    ring

/-- Converse: `E = 0`, `K = 0` and counterclockwise orientation give the parametrization with
`h > 0`. -/
theorem rect_of_EK (P0 P1 P2 P3 : Pt) (hE : E P0 P1 P2 P3 = 0) (hK : K P0 P1 P2 P3 = 0)
    (hd : 0 < det2 (P1 - P0) (P3 - P0)) :
    ∃ h : ℝ, 0 < h ∧ P3 = P0 + h • Jr (P1 - P0) ∧ P2 = P1 + h • Jr (P1 - P0) := by
  have hE1 : P0.1 - P1.1 + P2.1 - P3.1 = 0 := congrArg Prod.fst hE
  have hE2 : P0.2 - P1.2 + P2.2 - P3.2 = 0 := congrArg Prod.snd hE
  simp only [K, dot] at hK
  simp only [det2, Prod.fst_sub, Prod.snd_sub] at hd
  have hn : 0 < (P1.1 - P0.1) ^ 2 + (P1.2 - P0.2) ^ 2 := by
    rcases (eq_or_ne (P1.1 - P0.1) 0) with h1 | h1
    · rcases (eq_or_ne (P1.2 - P0.2) 0) with h2 | h2
      · exfalso; rw [h1, h2] at hd; simp at hd
      · positivity
    · positivity
  have hn' : (P1.1 - P0.1) ^ 2 + (P1.2 - P0.2) ^ 2 ≠ 0 := hn.ne'
  refine ⟨((P1.1 - P0.1) * (P3.2 - P0.2) - (P1.2 - P0.2) * (P3.1 - P0.1)) /
    ((P1.1 - P0.1) ^ 2 + (P1.2 - P0.2) ^ 2), div_pos hd hn, ?_, ?_⟩
  · ext <;> simp only [Jr, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
      Prod.fst_sub, Prod.snd_sub, smul_eq_mul] <;> field_simp
    · linear_combination (P1.1 - P0.1) * hK
    · linear_combination (P1.2 - P0.2) * hK
  · ext <;> simp only [Jr, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
      Prod.fst_sub, Prod.snd_sub, smul_eq_mul] <;> field_simp
    · linear_combination (P1.1 - P0.1) * hK + ((P1.1 - P0.1) ^ 2 + (P1.2 - P0.2) ^ 2) * hE1
    · linear_combination (P1.2 - P0.2) * hK + ((P1.1 - P0.1) ^ 2 + (P1.2 - P0.2) ^ 2) * hE2
/-! ### Lemma 5.2: incidence minors (lines 624-649, 700-702) -/

def normSq (a : Pt) : ℝ := a.1 ^ 2 + a.2 ^ 2

theorem normSq_pos_of_ne {a b : Pt} (h : a ≠ b) : 0 < normSq (a - b) := by
  by_contra hle
  simp only [normSq, Prod.fst_sub, Prod.snd_sub] at hle
  have h1 : a.1 - b.1 = 0 := by nlinarith [sq_nonneg (a.1 - b.1), sq_nonneg (a.2 - b.2)]
  have h2 : a.2 - b.2 = 0 := by nlinarith [sq_nonneg (a.1 - b.1), sq_nonneg (a.2 - b.2)]
  exact h (Prod.ext (by linarith) (by linarith))

theorem det2_self_J (w : Pt) : det2 w (Jr w) = normSq w := by
  simp [det2, Jr, normSq]; ring

theorem det2_J_left (w x : Pt) : det2 (Jr w) x = -dot w x := by
  simp [det2, Jr, dot]; ring

/-- `g_Y(A,B) = det(Y - A, B - A)` (line 624). -/
def gInc (Y A B : Pt) : ℝ := det2 (Y - A) (B - A)

/-- eq:incderiv, first formula: `g` is affine in `A`, with increment `det(H, Y - B)`. -/
theorem gInc_step_A (Y A B H : Pt) : gInc Y (A + H) B - gInc Y A B = det2 H (Y - B) := by
  simp [gInc, det2]; ring

/-- eq:incderiv, second formula: `g` is affine in `B`, with increment `det(Y - A, H)`. -/
theorem gInc_step_B (Y A B H : Pt) : gInc Y A (B + H) - gInc Y A B = det2 (Y - A) H := by
  simp [gInc, det2]; ring

/-- eq:sameminor, polynomial identity: with `v = Y2 - Y1` and both endpoint variations in
direction `Jv`, the `2×2` determinant is `|v|² (B-A)·v`. -/
theorem same_minor (A B Y1 Y2 : Pt) :
    det2 (Jr (Y2 - Y1)) (Y1 - B) * det2 (Y2 - A) (Jr (Y2 - Y1)) -
      det2 (Y1 - A) (Jr (Y2 - Y1)) * det2 (Jr (Y2 - Y1)) (Y2 - B) =
    normSq (Y2 - Y1) * dot (B - A) (Y2 - Y1) := by
  simp [det2, Jr, normSq, dot]; ring

/-- Nonvanishing of eq:sameminor on the incidence (`Y1, Y2` on line `AB`, `A ≠ B`,
`Y1 ≠ Y2`). -/
theorem same_minor_ne (A B Y1 Y2 : Pt) (hAB : B ≠ A) (hY : Y2 ≠ Y1)
    (c1 : gInc Y1 A B = 0) (c2 : gInc Y2 A B = 0) :
    normSq (Y2 - Y1) * dot (B - A) (Y2 - Y1) ≠ 0 := by
  have hv := normSq_pos_of_ne hY
  have hw := normSq_pos_of_ne hAB
  have hdet : det2 (B - A) (Y2 - Y1) = 0 := by
    simp only [gInc, det2, Prod.fst_sub, Prod.snd_sub] at c1 c2 ⊢; linarith
  have hlag : dot (B - A) (Y2 - Y1) ^ 2 + det2 (B - A) (Y2 - Y1) ^ 2 =
      normSq (B - A) * normSq (Y2 - Y1) := by
    simp [dot, det2, normSq]; ring
  rw [hdet] at hlag
  have hd : dot (B - A) (Y2 - Y1) ≠ 0 := by
    intro h0; rw [h0] at hlag; nlinarith [mul_pos hw hv]
  exact mul_ne_zero hv.ne' hd

/-- eq:sharedminor entries (line 645). -/
theorem shared_minor_entries (A Z B Y1 Y2 : Pt) :
    det2 (Y1 - A) (Jr (Y1 - A)) = normSq (Y1 - A) ∧
    det2 (Jr (Y1 - A)) (Y2 - B) = dot (B - Y2) (Y1 - A) ∧
    det2 (Y2 - Z) (Jr (Y2 - Z)) = normSq (Y2 - Z) := by
  refine ⟨det2_self_J _, ?_, det2_self_J _⟩
  rw [det2_J_left]; simp [dot]; ring

/-- Items 2-4: the determinant of the (diagonal or lower-triangular) minor is strictly positive
when `Y1 ≠ A` and `Y2 ≠ Z`. -/
theorem minor_det_pos {Y1 A Y2 Z : Pt} (h1 : Y1 ≠ A) (h2 : Y2 ≠ Z) (c : ℝ) :
    0 < (!![normSq (Y1 - A), 0; c, normSq (Y2 - Z)] : Matrix (Fin 2) (Fin 2) ℝ).det := by
  rw [Matrix.det_fin_two_of]; simpa using mul_pos (normSq_pos_of_ne h1) (normSq_pos_of_ne h2)

/-! ### Table 2 (lines 660-675): a shared free endpoint with both outer endpoints fixed -/

/-- `Y` lies strictly between `U` and `Z`. -/
def Between (U Y Z : Pt) : Prop := ∃ θ : ℝ, 0 < θ ∧ θ < 1 ∧ Y = U + θ • (Z - U)

private theorem eq_zero_of_mul_eq_zero_pos {θ x : ℝ} (h : 0 < θ) (e : θ * x = 0) : x = 0 :=
  (mul_eq_zero.mp e).resolve_left h.ne'

/-- Row 1: `U,U' = R0,R1`, `Y1,Y2 = R3,R2`: lines `x = 0`, `x = 1`. -/
theorem fourrow1 : ¬ ∃ Z : Pt, Between (0, 0) (0, 1) Z ∧ Between (1, 0) (1, 1) Z := by
  rintro ⟨Z, ⟨θ, h0, h1, e1⟩, ⟨φ, k0, k1, e2⟩⟩
  simp only [Prod.ext_iff, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
    Prod.fst_sub, Prod.snd_sub, smul_eq_mul] at e1 e2
  have hx : Z.1 = 0 := eq_zero_of_mul_eq_zero_pos h0 (by linarith [e1.1])
  have : φ * (Z.1 - 1) = 0 := by linarith [e2.1]
  rw [hx] at this; nlinarith

/-- Row 2: `U,U' = R0,R1`, `Y1,Y2 = R2,R3`: `Z = (1/2,1/2)` but `Y1,Y2` lie beyond it. -/
theorem fourrow2 : ¬ ∃ Z : Pt, Between (0, 0) (1, 1) Z ∧ Between (1, 0) (0, 1) Z := by
  rintro ⟨Z, ⟨θ, h0, h1, e1⟩, ⟨φ, k0, k1, e2⟩⟩
  simp only [Prod.ext_iff, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
    Prod.fst_sub, Prod.snd_sub, smul_eq_mul] at e1 e2
  have hx : θ * Z.1 = 1 := by linarith [e1.1]
  have hZ : 1 < Z.1 := by
    by_contra hle; have hle := not_lt.mp hle; nlinarith
  have : φ * (Z.1 - 1) = -1 := by linarith [e2.1]
  nlinarith [mul_pos k0 (sub_pos.mpr hZ)]

/-- Row 3: `U,U' = R0,R2`, `Y1,Y2 = R1,R3`: lines `y = 0`, `y = 1`. -/
theorem fourrow3 : ¬ ∃ Z : Pt, Between (0, 0) (1, 0) Z ∧ Between (1, 1) (0, 1) Z := by
  rintro ⟨Z, ⟨θ, h0, h1, e1⟩, ⟨φ, k0, k1, e2⟩⟩
  simp only [Prod.ext_iff, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
    Prod.fst_sub, Prod.snd_sub, smul_eq_mul] at e1 e2
  have hy : Z.2 = 0 := eq_zero_of_mul_eq_zero_pos h0 (by linarith [e1.2])
  have : φ * (Z.2 - 1) = 0 := by linarith [e2.2]
  rw [hy] at this; nlinarith

/-- Row 4: `U,U' = R0,R2`, `Y1,Y2 = R3,R1`: lines `x = 0`, `x = 1`. -/
theorem fourrow4 : ¬ ∃ Z : Pt, Between (0, 0) (0, 1) Z ∧ Between (1, 1) (1, 0) Z := by
  rintro ⟨Z, ⟨θ, h0, h1, e1⟩, ⟨φ, k0, k1, e2⟩⟩
  simp only [Prod.ext_iff, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd,
    Prod.fst_sub, Prod.snd_sub, smul_eq_mul] at e1 e2
  have hx : Z.1 = 0 := eq_zero_of_mul_eq_zero_pos h0 (by linarith [e1.1])
  have : φ * (Z.1 - 1) = 0 := by linarith [e2.1]
  rw [hx] at this; nlinarith

/-! ### Lemma 5.3: conic example and H2 minors (lines 734-776) -/

/-- Four distinct lines `y=0, y=x, y=2x+1, y=3x+4` (eq:conic): `E = 0` iff the stated affine
relations hold. -/
theorem conic_E_iff (x0 x1 x2 x3 : ℝ) :
    E (x0, 0) (x1, x1) (x2, 2 * x2 + 1) (x3, 3 * x3 + 4) = 0 ↔
      x2 = 2 * x1 - 3 * x0 - 3 ∧ x3 = x1 - 2 * x0 - 3 := by
  simp only [E, Prod.ext_iff, Prod.fst_zero, Prod.snd_zero]
  constructor
  · rintro ⟨h1, h2⟩; constructor <;> linarith
  · rintro ⟨h1, h2⟩; subst h1; subst h2; constructor <;> ring

/-- On `E = 0`, `K = q(x0, x1)` with `q = 3x0² - 10x0x1 + 4x1² + 3x0 - 8x1` (eq:conic). -/
theorem conic_K (x0 x1 : ℝ) :
    K (x0, 0) (x1, x1) (2 * x1 - 3 * x0 - 3, 2 * (2 * x1 - 3 * x0 - 3) + 1)
      (x1 - 2 * x0 - 3, 3 * (x1 - 2 * x0 - 3) + 4) =
    3 * x0 ^ 2 - 10 * x0 * x1 + 4 * x1 ^ 2 + 3 * x0 - 8 * x1 := by
  simp [K, dot]; ring

/-- `q` is the quadratic form of the symmetric homogenized matrix `Q`, and `det Q = 3`. -/
noncomputable def Qconic : Matrix (Fin 3) (Fin 3) ℝ := !![3, -5, 3/2; -5, 4, -4; 3/2, -4, 0]

theorem det_Qconic : Qconic.det = 3 := by
  simp [Qconic, Matrix.det_fin_three]; norm_num

theorem conic_form (x0 x1 : ℝ) :
    dotProduct ![x0, x1, 1] (Qconic.mulVec ![x0, x1, 1]) =
      3 * x0 ^ 2 - 10 * x0 * x1 + 4 * x1 ^ 2 + 3 * x0 - 8 * x1 := by
  simp [Qconic, Matrix.mulVec, dotProduct, Fin.sum_univ_three]; ring

/-- eq:adjminor: explicit partials of `(E_x, E_y, K)` in `(x0,x1,x2)` for adjacent repetition
(`P0=(x0,0), P1=(x1,0), P2=(x2,m2x2+b2), P3=(x3,m3x3+b3)`). The partials are written out here,
not derived in Lean. Determinant `= m2 (x1 - x0)`. -/
theorem adj_minor (m2 x0 x1 x3 : ℝ) :
    (!![1, -1, 1; 0, 0, m2; -(x3 - x0) - (x1 - x0), x3 - x0, 0] :
      Matrix (Fin 3) (Fin 3) ℝ).det = m2 * (x1 - x0) := by
  simp [Matrix.det_fin_three]; ring

/-- eq:oppminor: explicit partials in `(x0, x2, z)` for opposite repetition, with
`X1 = u0 + u1 y`, `X3 = v0 + v1 z`. Determinant `= X1 + X3 - 2 x0`, which equals `x2 - x0`
on `E_x = 0`. -/
theorem opp_minor (X1 X3 x0 v1 y : ℝ) :
    (!![1, 1, -v1; 0, 0, -1; 2 * x0 - X1 - X3, 0, (X1 - x0) * v1 + y] :
      Matrix (Fin 3) (Fin 3) ℝ).det = X1 + X3 - 2 * x0 := by
  simp [Matrix.det_fin_three]; ring

theorem opp_minor_on_Ex (X1 X3 x0 x2 : ℝ) (hEx : x0 - X1 + x2 - X3 = 0) :
    X1 + X3 - 2 * x0 = x2 - x0 := by linarith

/-! ### Lemma 5.4: stationary vertex maps (lines 801-827) -/

/-- eq:stationary expanded: `p(y) = p0 + p1 y + p2 y²` with explicit coefficients. -/
theorem stationary_expand (c1 z0 z1 y : ℝ) :
    c1 ^ 2 * ((z0 + z1 * y) ^ 2 + y ^ 2) - (z1 * (z0 + z1 * y) + y) ^ 2 =
      z0 ^ 2 * (c1 ^ 2 - z1 ^ 2) + 2 * z0 * z1 * (c1 ^ 2 - 1 - z1 ^ 2) * y +
        (1 + z1 ^ 2) * (c1 ^ 2 - 1 - z1 ^ 2) * y ^ 2 := by ring

/-- eq:stationarycoef. -/
theorem stationary_coef (c1 z0 z1 : ℝ) (hz : z0 ≠ 0) :
    z0 ^ 2 * (c1 ^ 2 - z1 ^ 2) / z0 ^ 2 - (1 + z1 ^ 2) * (c1 ^ 2 - 1 - z1 ^ 2) / (1 + z1 ^ 2) = 1 := by
  have h1 : (1 + z1 ^ 2) ≠ 0 := by positivity
  field_simp; ring

/-- `p0` and `p2` do not both vanish when `z0 ≠ 0` (so `p` is a nonzero polynomial). -/
theorem stationary_not_both_zero (c1 z0 z1 : ℝ) (hz : z0 ≠ 0)
    (h0 : z0 ^ 2 * (c1 ^ 2 - z1 ^ 2) = 0) (h2 : (1 + z1 ^ 2) * (c1 ^ 2 - 1 - z1 ^ 2) = 0) :
    False := by
  have := stationary_coef c1 z0 z1 hz
  rw [h0, h2] at this; simp at this

/-- Four-support case: the right-angle condition `Y1·Y2 = 0` on `Y1 = A + s u`,
`Y2 = B + (φ s + ψ) v` is quadratic in `s` with leading coefficient `φ (u·v)`. -/
theorem right_angle_quadratic (A B u v : Pt) (φ ψ s : ℝ) :
    dot (A + s • u) (B + (φ * s + ψ) • v) =
      φ * dot u v * s ^ 2 + (dot u B + ψ * dot u v + φ * dot A v) * s + dot A (B + ψ • v) := by
  simp [dot]; ring

/-- The opposite-line equation `n·(Y1+Y2) = n0` gives `t = φ s + ψ` with `φ = -(n·u)/(n·v)`. -/
theorem opposite_line_linear (A B u v n : Pt) (n0 s t : ℝ) (hv : dot n v ≠ 0)
    (h : dot n (A + s • u + (B + t • v)) = n0) :
    t = -(dot n u / dot n v) * s + (n0 - dot n A - dot n B) / dot n v := by
  field_simp
  simp only [dot, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul] at h hv ⊢
  linear_combination h

/-! ### One corner and one edge: zero set in the `Y` coordinate (lines 317-325) -/

theorem ce_zero_set (d s Y : ℝ) : -d * s + s ^ 2 / 2 + Y ^ 2 / 2 = 0 ↔ Y ^ 2 = 2 * d * s - s ^ 2 := by
  constructor <;> intro h <;> linarith

#print axioms mulVec_cof
#print axioms cof_cyclic_orientation
#print axioms det_Mcyc
#print axioms K_rot
#print axioms E_rot
#print axioms det_rot
#print axioms rect_param_EK
#print axioms rect_of_EK
#print axioms gInc_step_A
#print axioms gInc_step_B
#print axioms same_minor
#print axioms same_minor_ne
#print axioms shared_minor_entries
#print axioms minor_det_pos
#print axioms fourrow1
#print axioms fourrow2
#print axioms fourrow3
#print axioms fourrow4
#print axioms conic_E_iff
#print axioms conic_K
#print axioms det_Qconic
#print axioms conic_form
#print axioms adj_minor
#print axioms opp_minor
#print axioms stationary_expand
#print axioms stationary_coef
#print axioms stationary_not_both_zero
#print axioms right_angle_quadratic
#print axioms opposite_line_linear
#print axioms ce_zero_set

end Pairing