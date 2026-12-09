# Addendum to the near-degenerate campaign: strict re-trace (2026-12-08)

Supplementary numerical evidence only; not a proof, and not a correctness or
novelty verdict. Status of the manuscript claims is unchanged.

## Question
Can the 16 UNRESOLVED polygons and the 70 polygons that passed only with
nearest-diameter matching in `polygon_pairing_near_degenerate_campaign_2026-12-08`
be settled with strict end matching?

## Result
Yes, for all 86. Together with the campaign's own 424 tight passes, every one of
the 510 near-degenerate polygons now passes all checks with strict matching.

| Group | Polygons | Result here | Traced ends |
|---|---|---|---|
| Unresolved in the campaign | 16 | 16 pass | 260 |
| Campaign passes with nearest matching only (`ok_loose`) | 68 | 68 pass | 782 |
| Rerun passes with nearest matching only | 2 | 2 pass | 36 |

Checks are those of the campaign's `run_poly`: extremal count = saddle count; inward
orientation sign at every start (+ at extremal, − at saddle); every traced interval
joins an extremal to a saddle diameter; ends form an involution. End matching here
uses radius 1e-3 (the campaign's "tight" radius was 5e-3). Failure lists are stored
in full, not truncated. No same-kind pairing, sign error or count mismatch occurred.
Pairings in the 68: max→saddle 318, saddle→max 318, min→saddle 73, saddle→min 73.

Independent typing check (`typing_near.py`): all 5,286 diameters of the 510 polygons
were reclassified by sampling the distance function (h = 1e-6): 0 mismatches.

## Cause of the earlier failures (diagnosed on seed 4, N = 4, `nearend`)
The polygon has two nearly coincident diameters: a corner–corner chord V2V3 (max,
length 0.536656) and a corner–edge chord from V3 whose foot lies about 2e-3 from V2
(saddle, length 0.536652). They are joined by a very short interval whose largest
short side is about 2e-3. The campaign's start point had a short side of about 2e-3,
comparable to the whole interval, so the "started" flag never switched on and the
tracer ran past the end into the trivial branch (the "stuck at m ≈ 1e-16" reports).
For other diameters the start offset left the edge carrying the foot point, so the
Newton projection failed (the "start" reports). Only this case was inspected in
detail; the fix below cleared all 16, which is consistent with, but does not prove,
the same cause in each.

## Changes in `resolve16.py` (uses the campaign's `Poly`, `jac`, `diameters`,
`orient_vec`, `finish` unchanged)
1. Start point sized from the target short side (1e-5, then 1e-6 … 1e-9 if needed),
   bounded by 5% of the room left on every edge involved; a start is accepted only
   if Newton converges and moves the guess by at most 20% of its offset.
2. Step size 0.15 × short side with no floor (the campaign used +1e-4), and steps
   that halve the short side are rejected, so the corrector cannot jump to the
   trivial branch.
3. "Started" once the short side has doubled; end cutoff = start short side / 20.
4. A vanishing orientation vector is reported instead of crashing.

## Limits
- Same diameter enumeration and classification as the campaign.
- One rerun-tight polygon (seed 2, N 6, `nearedge`, eps 1e-3: the campaign's worked
  example) stalls in this tracer inside a genuinely thin rectangle (short side
  about 8e-6, mid-interval). It passed in the campaign's rerun with cutoff 2e-6;
  that result stands, but it is not reproduced here.
- Random perturbations, not adversarial search; N = 9, 10 have 60 polygons.
- Not tested: constant cyclic order, P2/P3, circle components.

## Files
`resolve16.py` (tracer; `python resolve16.py CAMPAIGN_DIR out.json` re-traces the 16),
`run_subset.py` (`python run_subset.py CAMPAIGN_DIR ok_loose out.json`),
`run6.py` (the 6 rerun passes), `typing_near.py` (`python typing_near.py CAMPAIGN_DIR`),
`results/` (JSON outputs and the run log). Python 3.13, NumPy, SciPy; about 15 min
on 2 cores for all runs.
