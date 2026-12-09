import Pairing.Rev4
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Quantitative estimates behind Lemmas 4.1 and 4.2 (revision 4)
`main.tex` lines 352-517.  Only the explicit finite inequalities are formalized, as statements
about real vectors.  The compactness / subsequence argument of Lemma 4.1 and the use of these
estimates to identify the support assignment are NOT formalized.
-/

namespace Pairing

/-- Euclidean norm on `ℝ × ℝ` (the product norm of mathlib is the sup norm, so we avoid it). -/
noncomputable def nrm (a : Pt) : ℝ := Real.sqrt (normSq a)

theorem normSq_nonneg (a : Pt) : 0 ≤ normSq a := by unfold normSq; positivity

theorem nrm_nonneg (a : Pt) : 0 ≤ nrm a := Real.sqrt_nonneg _

theorem nrm_sq (a : Pt) : nrm a ^ 2 = normSq a := Real.sq_sqrt (normSq_nonneg a)

theorem nrm_pos {a : Pt} (h : a ≠ 0) : 0 < nrm a := by
  have : 0 < normSq (a - 0) := normSq_pos_of_ne h
  rw [sub_zero] at this
  exact Real.sqrt_pos.mpr this

theorem abs_fst_le_nrm (a : Pt) : |a.1| ≤ nrm a :=
  Real.abs_le_sqrt (by unfold normSq; nlinarith [sq_nonneg a.2])

theorem abs_snd_le_nrm (a : Pt) : |a.2| ≤ nrm a :=
  Real.abs_le_sqrt (by unfold normSq; nlinarith [sq_nonneg a.1])

/-- Cauchy-Schwarz. -/
theorem abs_dot_le (a b : Pt) : |dot a b| ≤ nrm a * nrm b := by
  have : |dot a b| ≤ Real.sqrt (normSq a * normSq b) :=
    Real.abs_le_sqrt (by unfold dot normSq; nlinarith [sq_nonneg (a.1 * b.2 - a.2 * b.1)])
  rwa [Real.sqrt_mul (normSq_nonneg a)] at this

theorem nrm_add_le (a b : Pt) : nrm (a + b) ≤ nrm a + nrm b := by
  apply Real.sqrt_le_iff.mpr
  refine ⟨add_nonneg (nrm_nonneg a) (nrm_nonneg b), ?_⟩
  have h1 := abs_dot_le a b
  have h2 := (abs_le.mp h1).2
  have ha := nrm_sq a
  have hb := nrm_sq b
  simp only [normSq, dot, Prod.fst_add, Prod.snd_add] at *
  nlinarith

theorem nrm_neg (a : Pt) : nrm (-a) = nrm a := by simp [nrm, normSq]

theorem nrm_sub_le (a b : Pt) : nrm (a - b) ≤ nrm a + nrm b := by
  rw [sub_eq_add_neg]; simpa [nrm_neg] using nrm_add_le a (-b)

theorem nrm_smul (c : ℝ) (a : Pt) : nrm (c • a) = |c| * nrm a := by
  unfold nrm
  rw [← Real.sqrt_sq_eq_abs, ← Real.sqrt_mul (sq_nonneg c)]
  congr 1; simp [normSq]; ring

/-! ### Lemma 4.1: (L1) the short side becomes vertical -/

/-- (L1), quantitative: if `u ⊥ v` then `|u_x| d ≤ |u| · |(d,0) - v|`
(`|û_x| ≤ |v - (q-p)|/d`, lines 396-401). -/
theorem cone_L1 (u v : Pt) (d : ℝ) (hd : 0 < d) (huv : dot u v = 0) :
    |u.1| * d ≤ nrm u * nrm ((d, 0) - v) := by
  have h : dot u ((d, 0) - v) = u.1 * d := by
    simp only [dot, Prod.fst_sub, Prod.snd_sub] at huv ⊢; linarith
  have := abs_dot_le u ((d, 0) - v)
  rw [h, abs_mul, abs_of_pos hd] at this
  exact this

/-- (B), quantitative: if `u = λ a ≠ 0` for a unit vector `a`, then `|a_x| d ≤ |(d,0) - v|`
(lines 427-430). -/
theorem oneRay_L1 (u v a : Pt) (lam d : ℝ) (hd : 0 < d) (huv : dot u v = 0)
    (hu : u = lam • a) (ha : normSq a = 1) (hl : lam ≠ 0) :
    |a.1| * d ≤ nrm ((d, 0) - v) := by
  have h := cone_L1 u v d hd huv
  have hn : nrm u = |lam| := by rw [hu, nrm_smul]; simp [nrm, ha]
  have hx : |u.1| = |lam| * |a.1| := by rw [hu]; simp [abs_mul]
  rw [hn, hx] at h
  have hl' : 0 < |lam| := abs_pos.mpr hl
  nlinarith

/-- (C), quantitative: if `a, b` are unit vectors with `a_x b_x < 0`, `s, t > 0`,
`u = t b - s a` and `u ⊥ v`, then `min(|a_x|,|b_x|) · d ≤ |(d,0) - v|`
(lines 432-437). -/
theorem oppositeSign_L1 (a b v : Pt) (s t d : ℝ) (hd : 0 < d) (hs : 0 < s) (ht : 0 < t)
    (ha : normSq a = 1) (hb : normSq b = 1) (hab : a.1 * b.1 < 0)
    (huv : dot (t • b - s • a) v = 0) :
    min |a.1| |b.1| * d ≤ nrm ((d, 0) - v) := by
  set u : Pt := t • b - s • a with hu
  set m := min |a.1| |b.1| with hm
  have ha1 : a.1 ≠ 0 := by intro h; rw [h] at hab; simp at hab
  have hb1 : b.1 ≠ 0 := by intro h; rw [h] at hab; simp at hab
  have hmpos : 0 < m := lt_min (abs_pos.mpr ha1) (abs_pos.mpr hb1)
  -- |u_x| = t|b_x| + s|a_x|
  have hux : |u.1| = t * |b.1| + s * |a.1| := by
    have : u.1 = t * b.1 - s * a.1 := by simp [hu]
    rw [this]
    rcases lt_or_gt_of_ne ha1 with h1 | h1
    · have h2 : 0 < b.1 := by nlinarith
      rw [abs_of_pos (by nlinarith : 0 < t * b.1 - s * a.1), abs_of_pos h2, abs_of_neg h1]; ring
    · have h2 : b.1 < 0 := by nlinarith
      rw [abs_of_neg (by nlinarith : t * b.1 - s * a.1 < 0), abs_of_neg h2, abs_of_pos h1]; ring
  have hum : m * (s + t) ≤ |u.1| := by
    rw [hux]; nlinarith [min_le_left |a.1| |b.1|, min_le_right |a.1| |b.1|]
  -- |u| ≤ s + t
  have hnu : nrm u ≤ s + t := by
    apply Real.sqrt_le_iff.mpr
    refine ⟨by linarith, ?_⟩
    have hdot : -1 ≤ dot a b := by
      have := (abs_le.mp (abs_dot_le a b)).1
      have h1 : nrm a = 1 := by simp [nrm, ha]
      have h2 : nrm b = 1 := by simp [nrm, hb]
      rw [h1, h2] at this; linarith
    simp only [normSq, hu, Prod.fst_sub, Prod.snd_sub, Prod.smul_fst, Prod.smul_snd,
      smul_eq_mul]
    simp only [dot] at hdot
    simp only [normSq] at ha hb
    have e1 : t ^ 2 * (b.1 ^ 2 + b.2 ^ 2) = t ^ 2 := by rw [hb]; ring
    have e2 : s ^ 2 * (a.1 ^ 2 + a.2 ^ 2) = s ^ 2 := by rw [ha]; ring
    nlinarith [mul_nonneg (mul_pos hs ht).le (by linarith : 0 ≤ a.1 * b.1 + a.2 * b.2 + 1)]
  have hupos : 0 < nrm u := by
    have : 0 < |u.1| := lt_of_lt_of_le (by positivity) hum
    exact lt_of_lt_of_le this (abs_fst_le_nrm u)
  have hge : m * nrm u ≤ |u.1| := by nlinarith
  have h := cone_L1 u v d hd huv
  nlinarith

/-! ### Lemma 4.1, Table 1: the two pair partitions -/

/-- Adjacent pairs `01 | 23`: with `u = P1 - P0 = P2 - P3 ≠ 0` parallel to both ray lines
(directions `a`, `b`), the ray lines are parallel. -/
theorem partition_adjacent (u a b : Pt) (hu : u ≠ 0) (h1 : det2 u a = 0) (h2 : det2 u b = 0) :
    det2 a b = 0 := by
  by_contra hne
  apply hu
  have e1 : det2 a b * u.1 = 0 := by simp only [det2] at *; linear_combination (-b.1) * h1 + a.1 * h2
  have e2 : det2 a b * u.2 = 0 := by simp only [det2] at *; linear_combination (-b.2) * h1 + a.2 * h2
  exact Prod.ext ((mul_eq_zero.mp e1).resolve_left hne) ((mul_eq_zero.mp e2).resolve_left hne)

/-- Opposite pairs `02 | 13`, placing `O` at the origin: if `P0, P2` lie on the ray `s ↦ s a`
and `P1, P3` on the ray `s ↦ s b` (`s ≥ 0`, `a ∦ b`), and the diagonals have a common midpoint
(`P0 + P2 = P1 + P3`, from `E = 0`), then `P0 = P2`. -/
theorem partition_opposite (a b : Pt) (hab : det2 a b ≠ 0) (s t s' t' : ℝ)
    (hs : 0 ≤ s) (ht : 0 ≤ t) (hs' : 0 ≤ s') (ht' : 0 ≤ t')
    (hmid : s • a + t • a = s' • b + t' • b) : s • a = t • a := by
  have h1 : (s + t) * det2 a b = 0 := by
    have := congrArg (fun w => det2 w b) hmid
    simp only [det2, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul] at this ⊢
    linarith
  have h2 : (s' + t') * det2 a b = 0 := by
    have := congrArg (fun w => det2 a w) hmid
    simp only [det2, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul] at this ⊢
    linarith
  have h3 := (mul_eq_zero.mp h1).resolve_right hab
  have hs0 : s = 0 := by linarith
  have ht0 : t = 0 := by linarith
  rw [hs0, ht0]

/-! ### Lemma 4.2: explicit estimates (lines 470-504) -/

/-- Cone (lines 470-475): with `p = 0`, `q = (d,0)`, `|P0 - p| < ρ`, `|P3 - q| < ρ`,
`ρ < χ d / 4` and `u ⊥ v = P3 - P0`: `|û_x| < χ/2`, i.e. `|u_x| < (χ/2)|u|`. -/
theorem cone_bound (u P0 P3 : Pt) (d χ ρ : ℝ) (hd : 0 < d) (hχ : 0 < χ)
    (hρ : ρ < χ * d / 4) (hu : u ≠ 0) (huv : dot u (P3 - P0) = 0)
    (h0 : nrm P0 < ρ) (h3 : nrm (P3 - (d, 0)) < ρ) :
    |u.1| < χ / 2 * nrm u := by
  have hL := cone_L1 u (P3 - P0) d hd huv
  have key : ((d, 0) : Pt) - (P3 - P0) = P0 - (P3 - (d, 0)) := by
    ext <;> simp <;> ring
  rw [key] at hL
  have hle : nrm (P0 - (P3 - (d, 0))) < 2 * ρ := by
    have := nrm_sub_le P0 (P3 - (d, 0)); linarith
  have hn := nrm_pos hu
  have h1 : |u.1| * d < nrm u * (2 * ρ) := by
    calc |u.1| * d ≤ nrm u * nrm (P0 - (P3 - (d, 0))) := hL
      _ < nrm u * (2 * ρ) := mul_lt_mul_of_pos_left hle hn
  have h2 : |u.1| * d < (χ / 2 * nrm u) * d := by nlinarith
  exact lt_of_mul_lt_mul_right h2 hd.le

/-- Exhaustion of supports (lines 477-479): two points on one ray (or the corner and a point on
one ray) give `u = λ a` with `a` a unit ray vector, `|a_x| ≥ χ`, contradicting the cone. -/
theorem ray_exhaust (u a : Pt) (lam χ : ℝ) (hχ : 0 < χ) (hcone : |u.1| < χ / 2 * nrm u)
    (hu : u = lam • a) (ha : normSq a = 1) (hχa : χ ≤ |a.1|) (hl : lam ≠ 0) : False := by
  have hn : nrm u = |lam| := by rw [hu, nrm_smul]; simp [nrm, ha]
  have hx : |u.1| = |lam| * |a.1| := by rw [hu]; simp [abs_mul]
  rw [hn, hx] at hcone
  have hl' : 0 < |lam| := abs_pos.mpr hl
  nlinarith

/-- Slope order (lines 484-495): `A = r_a (η, m_a)`, `B = r_b (η, m_b)`, `D = A - B`,
`D_y = m_a r_a - m_b r_b`.  If `|r_a - r_b| < θ (r_a + r_b)`, `|m_a - m_b| ≥ g`,
`|m_a|, |m_b| ≤ M` and `M θ < g/2`, then `D_y` has the sign of `m_a - m_b`. -/
theorem slope_order (ra rb ma mb θ g M : ℝ) (hra : 0 < ra) (hrb : 0 < rb) (hθ : 0 ≤ θ)
    (hr : |ra - rb| < θ * (ra + rb)) (hg : 0 < g) (hgap : g ≤ |ma - mb|)
    (hma : |ma| ≤ M) (hmb : |mb| ≤ M) (hMθ : M * θ < g / 2) :
    0 < (ma - mb) * (ma * ra - mb * rb) := by
  set S := ra + rb with hS
  have hSpos : 0 < S := by linarith
  have hM : 0 ≤ M := (abs_nonneg _).trans hma
  have hσ : |ma + mb| ≤ 2 * M := (abs_add_le _ _).trans (by linarith)
  have hσT : |(ma + mb) * (ra - rb)| < |ma - mb| * S := by
    rw [abs_mul]
    calc |ma + mb| * |ra - rb| ≤ (2 * M) * |ra - rb| :=
          mul_le_mul_of_nonneg_right hσ (abs_nonneg _)
      _ ≤ (2 * M) * (θ * S) := mul_le_mul_of_nonneg_left hr.le (by linarith)
      _ < g * S := by nlinarith
      _ ≤ |ma - mb| * S := mul_le_mul_of_nonneg_right hgap hSpos.le
  have hdpos : 0 < |ma - mb| := lt_of_lt_of_le hg hgap
  have h2 : |(ma - mb) * ((ma + mb) * (ra - rb))| < (ma - mb) ^ 2 * S := by
    rw [abs_mul]
    have : |ma - mb| * |(ma + mb) * (ra - rb)| < |ma - mb| * (|ma - mb| * S) :=
      mul_lt_mul_of_pos_left hσT hdpos
    calc |ma - mb| * |(ma + mb) * (ra - rb)| < |ma - mb| * (|ma - mb| * S) := this
      _ = (ma - mb) ^ 2 * S := by rw [← sq_abs (ma - mb)]; ring
  have hlow := (abs_lt.mp h2).1
  have hid : (ma - mb) * (ma * ra - mb * rb) =
      ((ma - mb) ^ 2 * S + (ma - mb) * ((ma + mb) * (ra - rb))) / 2 := by
    rw [hS]; ring
  rw [hid]; linarith

/-- Vertical order (lines 497-504): if `|u_x| < |u|/2`, `|P0 - p| < ρ`, `|P3 - q| < ρ`,
`ρ < d/4`, and the rectangle is counterclockwise (`det(u, v) > 0`), then `u_y < 0`:
`P0` lies above `P1`. -/
theorem vertical_order (u P0 P3 : Pt) (d ρ : ℝ) (hd : 0 < d) (hρ : ρ < d / 4)
    (hcone : |u.1| < 1 / 2 * nrm u) (h0 : nrm P0 < ρ) (h3 : nrm (P3 - (d, 0)) < ρ)
    (hdet : 0 < det2 u (P3 - P0)) : u.2 < 0 := by
  have hn := nrm_sq u
  have hu1 : u.1 ^ 2 < (1 / 2 * nrm u) ^ 2 := by
    have := abs_nonneg u.1
    nlinarith [sq_abs u.1]
  simp only [normSq] at hn
  have h3u : 3 * u.1 ^ 2 < u.2 ^ 2 := by nlinarith
  have hu2ne : u.2 ≠ 0 := by
    intro h; rw [h] at h3u; nlinarith [sq_nonneg u.1]
  by_contra hnot
  have hu2 : 0 < u.2 := lt_of_le_of_ne (not_lt.mp hnot) (Ne.symm hu2ne)
  have hlt : |u.1| < u.2 := abs_lt_of_sq_lt_sq (by nlinarith) hu2.le
  have a0 := abs_fst_le_nrm P0
  have a0' := abs_snd_le_nrm P0
  have a3 := abs_fst_le_nrm (P3 - (d, 0))
  have a3' := abs_snd_le_nrm (P3 - (d, 0))
  simp only [Prod.fst_sub, Prod.snd_sub] at a3 a3'
  have hv1 : d / 2 < P3.1 - P0.1 := by
    have := (abs_lt.mp (lt_of_le_of_lt a0 h0)).2
    have := (abs_lt.mp (lt_of_le_of_lt a3 h3)).1
    linarith
  have hv2 : |P3.2 - P0.2| < 2 * ρ := by
    have h1 := abs_lt.mp (lt_of_le_of_lt a0' h0)
    have h2 := abs_lt.mp (lt_of_le_of_lt a3' h3)
    rw [abs_lt]; constructor <;> simp at h2 <;> linarith [h1.1, h1.2, h2.1, h2.2]
  have hd2 : det2 u (P3 - P0) = u.1 * (P3.2 - P0.2) - u.2 * (P3.1 - P0.1) := by
    simp [det2]
  rw [hd2] at hdet
  have e1 : u.1 * (P3.2 - P0.2) ≤ |u.1| * |P3.2 - P0.2| := by
    rw [← abs_mul]; exact le_abs_self _
  have e2 : |u.1| * |P3.2 - P0.2| ≤ u.2 * (2 * ρ) :=
    mul_le_mul hlt.le hv2.le (abs_nonneg _) hu2.le
  have hρd : 2 * ρ < d / 2 := by linarith
  nlinarith [mul_pos hu2 (sub_pos.mpr (lt_trans hρd hv1))]

/-- The intermediate form of the cone estimate: `|u_x| < (2ρ/d) |u|` (line 473). -/
theorem cone_rho (u P0 P3 : Pt) (d ρ : ℝ) (hd : 0 < d) (hu : u ≠ 0)
    (huv : dot u (P3 - P0) = 0) (h0 : nrm P0 < ρ) (h3 : nrm (P3 - (d, 0)) < ρ) :
    |u.1| < 2 * ρ / d * nrm u := by
  have hL := cone_L1 u (P3 - P0) d hd huv
  have key : ((d, 0) : Pt) - (P3 - P0) = P0 - (P3 - (d, 0)) := by
    ext <;> simp <;> ring
  rw [key] at hL
  have hle : nrm (P0 - (P3 - (d, 0))) < 2 * ρ := by
    have := nrm_sub_le P0 (P3 - (d, 0)); linarith
  have hn := nrm_pos hu
  have h1 : |u.1| * d < nrm u * (2 * ρ) :=
    lt_of_le_of_lt hL (mul_lt_mul_of_pos_left hle hn)
  rw [div_mul_eq_mul_div, lt_div_iff₀ hd]; linarith

/-- From the cone estimate to `|r_a - r_b| < θ (r_a + r_b)` with `θ = 2ρ/(χ d)`
(lines 485-489).  Here `u = B - A`, `A = r_a (η, m_a)`, `B = r_b (η, m_b)`, `η² = 1`, and
`|(η, m)| ≤ 1/χ` for both rays (which follows from `χ ≤ |η| / |(η, m)|`). -/
theorem ray_gap_bound (ra rb ma mb η χ ρ d : ℝ) (hra : 0 < ra) (hrb : 0 < rb) (hη : η ^ 2 = 1)
    (hd : 0 < d) (hχ : 0 < χ) (hρ : 0 ≤ ρ)
    (hA : nrm (η, ma) ≤ 1 / χ) (hB : nrm (η, mb) ≤ 1 / χ)
    (hcone : |(rb • ((η, mb) : Pt) - ra • ((η, ma) : Pt)).1| <
      2 * ρ / d * nrm (rb • ((η, mb) : Pt) - ra • ((η, ma) : Pt))) :
    |ra - rb| < 2 * ρ / (χ * d) * (ra + rb) := by
  set u : Pt := rb • ((η, mb) : Pt) - ra • ((η, ma) : Pt) with hu
  have hx : |u.1| = |ra - rb| := by
    have : u.1 = η * (rb - ra) := by simp [hu]; ring
    rw [this, abs_mul, abs_sub_comm rb ra]
    have : |η| = 1 := by
      have h1 := sq_abs η
      have h2 := abs_nonneg η
      nlinarith
    rw [this]; ring
  have hnu : nrm u ≤ (ra + rb) / χ := by
    have h1 := nrm_sub_le (rb • ((η, mb) : Pt)) (ra • ((η, ma) : Pt))
    rw [nrm_smul, nrm_smul, abs_of_pos hra, abs_of_pos hrb] at h1
    have : rb * nrm (η, mb) + ra * nrm (η, ma) ≤ (ra + rb) / χ := by
      have e1 : rb * nrm (η, mb) ≤ rb * (1 / χ) := mul_le_mul_of_nonneg_left hB hrb.le
      have e2 : ra * nrm (η, ma) ≤ ra * (1 / χ) := mul_le_mul_of_nonneg_left hA hra.le
      have : (ra + rb) / χ = ra * (1 / χ) + rb * (1 / χ) := by ring
      linarith
    linarith
  rw [hx] at hcone
  have hc : 0 ≤ 2 * ρ / d := by positivity
  calc |ra - rb| < 2 * ρ / d * nrm u := hcone
    _ ≤ 2 * ρ / d * ((ra + rb) / χ) := mul_le_mul_of_nonneg_left hnu hc
    _ = 2 * ρ / (χ * d) * (ra + rb) := by field_simp

/-- Choice of `ρ` (lines 459-461, 493): `ρ M < χ g d / 4` gives `M θ < g/2` for
`θ = 2ρ/(χ d)`. -/
theorem rho_slope (ρ M g χ d : ℝ) (hχ : 0 < χ) (hd : 0 < d) (h : ρ * M < χ * g * d / 4) :
    M * (2 * ρ / (χ * d)) < g / 2 := by
  have hp : 0 < χ * d := mul_pos hχ hd
  rw [show M * (2 * ρ / (χ * d)) = 2 * (ρ * M) / (χ * d) by ring, div_lt_iff₀ hp]
  nlinarith

/-- The whole slope-order step of Lemma 4.2, from the cone estimate and the choice of `ρ`:
the higher point lies on the ray of larger slope. -/
theorem slope_order_of_cone (ra rb ma mb η χ ρ d g M : ℝ) (hra : 0 < ra) (hrb : 0 < rb)
    (hη : η ^ 2 = 1) (hd : 0 < d) (hχ : 0 < χ) (hρ : 0 ≤ ρ) (hg : 0 < g)
    (hA : nrm (η, ma) ≤ 1 / χ) (hB : nrm (η, mb) ≤ 1 / χ)
    (hcone : |(rb • ((η, mb) : Pt) - ra • ((η, ma) : Pt)).1| <
      2 * ρ / d * nrm (rb • ((η, mb) : Pt) - ra • ((η, ma) : Pt)))
    (hgap : g ≤ |ma - mb|) (hma : |ma| ≤ M) (hmb : |mb| ≤ M)
    (hρM : ρ * M < χ * g * d / 4) :
    0 < (ma - mb) * (ma * ra - mb * rb) :=
  slope_order ra rb ma mb (2 * ρ / (χ * d)) g M hra hrb (by positivity)
    (ray_gap_bound ra rb ma mb η χ ρ d hra hrb hη hd hχ hρ hA hB hcone) hg hgap hma hmb
    (rho_slope ρ M g χ d hχ hd hρM)
#print axioms cone_rho
#print axioms ray_gap_bound
#print axioms rho_slope
#print axioms slope_order_of_cone

#print axioms nrm_add_le
#print axioms abs_dot_le
#print axioms nrm_smul
#print axioms cone_L1
#print axioms oneRay_L1
#print axioms oppositeSign_L1
#print axioms partition_adjacent
#print axioms partition_opposite
#print axioms cone_bound
#print axioms ray_exhaust
#print axioms slope_order
#print axioms vertical_order

end Pairing