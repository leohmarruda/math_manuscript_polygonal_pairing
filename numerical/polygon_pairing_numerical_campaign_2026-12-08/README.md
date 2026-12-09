# Numerical counterexample search: polygon-rectangle pairing (2026-12-08)

Supplementary numerical evidence only. It is not a proof and not a correctness or
novelty verdict. Status of the manuscript claims is unchanged.

## Question
Does any random polygon (including non-convex ones, N up to 10) give a traced
rectangle interval that does NOT join an extremal diameter to a saddle diameter
(or break the other pairing checks)? One such case would refute the conditional
pairing theorem (revision2 main.tex, Thm "Conditional pairing") on that polygon.

## Result
No counterexample found. 1,920 jobs (seeds 0-79, N = 3..10, 3 generators):
- 161 rejected by the genericity screen (`generic_ok`): 10 at N=9, 151 at N=10.
- 1,759 polygons traced: 1,743 passed with the unmodified `trace.py` settings.
- 16 did not pass at baseline (13 FAIL, 3 NaN exceptions). All 16 pass with the
  tight and the tighter settings below. Failure types at baseline: 11 "stuck at
  m~1e-13", 3 "nomatch" at 0.0204-0.0207 (tolerance 0.02), 1 non-involution
  (seed 22, N=4, convex), 3 NaN crashes. The tracer-side cause was not
  investigated in the source; the settings explanation is an inference from
  the reruns passing.
- 17,897 traced ends over completed polygons (baseline pass or fail). Pair types
  (both directions): max/cc-saddle/ce 6632+6630, max/cc-saddle/cc 1177+1176,
  min/ce-saddle/ce 675+675, saddle/cc-min/ce 237+237, min/cc-saddle/ce 166+166,
  min/cc-saddle/cc 63+63. (min/cc occurs here; the v4 campaign reported none.)

Completed polygons by N = 3..10:
- jstar:  80 80 80 80 80 80 74 45
- twoopt: 80 80 80 80 80 78 76 26
- convex: 80 80 80 80 80 80 80 17
Totals: 755 non-convex, 1,001 convex (3 baseline-exception polygons excluded
from this count; they have no stored vertices); 871 clockwise, 885 counterclockwise;
318 polygons with N >= 9, only 88 with N = 10.

## Checks per polygon (same as v4 `trace.py`)
extremal count = saddle count; start orientation sign matches diameter type;
each traced interval joins extremal to saddle; the pairing is an involution.
Only these are tested. Not tested: constant cyclic order along an interval,
the transversality hypotheses P2/P3, circle components.

## Generators (driver.py)
- jstar: jittered equally spaced angles, radii U(0.15,1) (star-shaped, non-convex).
- twoopt: random points in [-1,1]^2 untangled by 2-opt (simple, generally NOT
  star-shaped).
- convex: jittered ellipse-like points, kept only if convex.
- Orientation reversed with probability 1/2. Resampled up to 5000 times until
  `generic_ok` passes; a job that never passes is recorded as `generic`.

## Settings used in rerun.py (trace_tight.py exposes the constants)
| name | HMAX | CUT | STARTED | FTOL | EPS0 |
|---|---|---|---|---|---|
| baseline | 0.02 | 2e-3 | 0.03 | 0.02 | 2e-3 |
| tight | 0.002 | 2e-4 | 0.01 | 0.005 | 5e-4 |
| tighter | 5e-4 | 2e-5 | 0.004 | 0.001 | 1e-4 |

## Limitations
- Same code path as the paper's program: stable diameters come from
  `trace.diameters`, whose completeness is not independently verified. A missing
  diameter would not be detected.
- Sampling is biased toward polygons passing `generic_ok` (stricter than P1-P3),
  and sparse at N=10.
- The flip counter in `trace.py` is disabled (`and False`, line 186), as in v4.
- Only the baseline is a full-campaign run; tight/tighter were run only on the
  16 baseline failures.
- Random sampling cannot cover rare configurations.

## Files
- `evidence/trace.py` : unmodified v4 program, SHA-256 prefix 4e9bb40dd521bccb.
- `evidence/trace_tight.py` : same, with CUT, STARTED, HMAX, FTOL, EPS0 made
  module constants (defaults equal the originals) .
- `driver.py` : generators + parallel campaign. `python driver.py 0 80 out.json`
  (14 worker processes; ~17 min on 16 cores).
- `rerun.py` : reruns the 16 failing cases at three settings (~10 min).
- `results/` : campaign JSON and log, and rerun output.
- Requires NumPy 2.4.4 and SciPy 1.17.1, Python 3.14.
- Source of trace.py: rectangle_pairing_review_2026-10-20_v4.zip, evidence/.
