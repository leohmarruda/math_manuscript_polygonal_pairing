# Near-degenerate polygons: numerical counterexample search (2026-12-08)

Addendum to `polygon_pairing_numerical_campaign_2026-12-08` (random polygons).
Supplementary numerical evidence only; not a proof, and not a correctness or
novelty verdict. Status of the manuscript claims is unchanged.

## Question
Do polygons close to violating P1 (near-flat corners, near-parallel edges,
near-perpendicular chords, vertices near edges or near edge endpoints) give a
traced rectangle interval that fails to join an extremal diameter to a saddle
diameter, or break the other pairing checks of `trace.py`?

## Result
No counterexample found, but 16 of 510 polygons remain UNRESOLVED (inconclusive).

| Outcome | Polygons |
|---|---|
| Pass, tight match (end within 0.005 of a diameter) | 424 |
| Pass, only with nearest-diameter matching (no radius) | 70 |
| Unresolved after all rungs | 16 |

- Campaign: seeds 0-5 at N = 4..8, seeds 0-1 at N = 9, 10; 5 families x
  eps in {1e-2, 3e-3, 1e-3}: 510 polygons, 430 non-convex. Passing ends: 4,914
  in the campaign plus 112 in the rerun of the failures.
- 22 polygons failed the campaign ladder. Rerun with end cutoff 2e-6: 6 pass
  (4 tight match, 2 nearest match), 16 do not.
- The 16 unresolved: 11 `nearend` (eps 1e-3 or 3e-3), 2 `flat`, 2 `perp`,
  1 `parallel`. Failure types: start point could not be built for one diameter
  (so its interval was never traced and the partner end then fails the involution
  check) in most; tracer stall (m ~ 1e-13..1e-16) in some; one `maxit`; one NaN
  crash. In all 16 the extremal count equals the saddle count and no same-kind
  pairing is listed, BUT the stored failure lists are truncated to 3 entries per
  rung, so a same-kind pairing could be hidden. Treat the 16 as inconclusive,
  not as passes. Likely cause (an inference, not isolated): the start-point
  construction, for diameters whose foot point lies within ~1e-3 of an edge
  endpoint. Raw polygons for all 22 are in `results/rerun_of_22_failures_cut2e-6.json` (`V`).

## Worked example: why the end cutoff matters
Seed 2, N=6, `nearedge`, eps 1e-3 (`results/worked_example_seed2_N6_nearedge.json`).
Vertex V2 is nearly flat (turn sine -1.4e-3), so edges V1V2 and V2V3 are about
1.3e-4 apart near the end chord. With end cutoff 2e-4 the trace stopped at a
thin rectangle (sides 2e-4 x 1.68), 0.895 from every enumerated diameter, and
the result did not change when the step was reduced 400x. With cutoff <= 2e-6
the curve continues and ends at the listed diameter 6 (saddle, corner-edge); it
started at diameter 0 (max, corner-corner): extremal to saddle. So the failure
was the cutoff reading a genuinely thin rectangle as a collision. Only this
one case was verified in detail; the same cause is likely, not shown, for the
other "nomatch" failures that cleared at lower cutoff.

## Method
- Base polygons: jittered star or 2-opt simple (non-star) polygons; one vertex
  or edge perturbed by family: `flat` (corner near collinear), `parallel`
  (two edges nearly parallel), `perp` (chord nearly perpendicular to an incident
  edge), `nearedge` (vertex near the interior of a non-incident edge),
  `nearend` (vertex near the end of a non-incident edge). Simple polygons only,
  random orientation. Seeds are reproducible (crc32 of seed|N|family|eps).
- Filter: relaxed. Rejects only polygons within 1e-4 (relative) of an exact
  degeneracy (corner sine, chord/ray sine, vertex-to-edge parameter margin,
  edge-parallelism sine); the random-polygon campaign used thresholds 0.03-0.15.
- Checks: those of v4 `trace.py` (extremal count = saddle count; start sign;
  each interval extremal to saddle; involution). Not tested: constant cyclic order, P2/P3, circles.
- Ladder (first rung that passes is recorded):
  | rung | HMAX | CUT | STARTED | FTOL | EPS0 |
  |---|---|---|---|---|---|
  | fine1 | 2e-3 | 2e-4 | 4e-3 | 5e-3 | 1e-2 |
  | fine2 | 5e-4 | 2e-5 | 4e-3 | 1e-3 | 1e-3 |
  | fine3 | 1e-3 | 5e-5 | 2e-2 | 2e-3 | 3e-2 |
  | loose | 2e-3 | 2e-4 | 4e-3 | 1.0 | 1e-2 |
  Rerun of failures (`rerun_near_failures.py`): CUT 2e-6 at tight match (FTOL
  5e-3), then nearest match, then nearest match with HMAX 5e-4, EPS0 1e-3.
- `trace_tight.py` differs from v4 `trace.py` by exposing constants and an
  optional adaptive started-threshold (`ADAPT_STARTED`, on in these runs):
  started when m > max(min(STARTED, 3*m0), 3*CUT), m0 = initial m.

## Lessons from development (affect any reuse)
- Start offset EPS0 <= 1e-4 puts the start point at m ~ 1e-6 where the corrector
  collapses onto the trivial branch P0=P1, P2=P3 (solves F=0, excluded from R).
  This produced false stalls and very slow runs; keep EPS0 >= 1e-3.
- A fixed match radius (0.02) fails on near-degenerate ends that converge
  slowly; `loose` removes the radius, which is weaker evidence (nearest diameter).
- A first full run was stopped at 50/945 jobs (too slow, seeding not reproducible
  because of Python string hashing); it is not part of the results.

## Limits
- Same stable-diameter enumeration as the paper's program; a missing diameter
  would not be detected.
- Random perturbation, not adversarial search; N = 9, 10 only 60 polygons.
- 70 passes depend on nearest-diameter matching; 16 polygons unresolved.
- Flip counter in `trace.py` disabled (`and False`, line 186), as in v4.

## Files
`evidence/trace.py` (unmodified v4, SHA-256 prefix 4e9bb40dd521bccb),
`evidence/trace_tight.py`, `driver.py` (generators of the first packet, used for
`gen`, `run_poly`), `near.py` (`python near.py 0 6 out.json`, 510 jobs, ~48 min on 16
cores), `rerun_near_failures.py` (`python rerun_near_failures.py in.json out.json`),
`results/`. Requires NumPy 2.4.4, SciPy 1.17.1, Python 3.14.
