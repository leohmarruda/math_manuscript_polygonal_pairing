"""Check the example shown, without using the tracer's own tests."""
import numpy as np

from pairing import POLYGON, solve

v = POLYGON
n = len(v)


def boundary_distance(p):
    out = []
    for i in range(n):
        a, d = v[i], v[(i + 1) % n] - v[i]
        t = np.clip(np.dot(p - a, d) / np.dot(d, d), 0, 1)
        out.append(np.linalg.norm(p - a - t * d))
    return min(out)


def near(p, r=2e-3, m=81):
    """Boundary points within r of p."""
    pts = []
    for i in range(n):
        a, d = v[i], v[(i + 1) % n] - v[i]
        L = np.linalg.norm(d)
        t0 = np.clip(np.dot(p - a, d) / L**2, 0, 1)
        if np.linalg.norm(p - a - t0 * d) < 1e-9:
            t = np.linspace(max(0, t0 - r / L), min(1, t0 + r / L), m)
            pts.append(a + t[:, None] * d)
    return np.vstack(pts)


def sampled_kind(dia):
    a, b = near(dia["p"]), near(dia["q"])
    diff = np.linalg.norm(a[:, None] - b[None], axis=2) - np.linalg.norm(dia["p"] - dia["q"])
    longer, shorter = np.any(diff > 1e-9), np.any(diff < -1e-9)
    return "saddle" if longer and shorter else ("min" if longer else "max")


dias, arcs = solve(v)
for d in dias:
    assert sampled_kind(d) == d["kind"], d
worst, count = 0.0, 0
for i, j, path, end_error in arcs:
    assert dias[i]["kind"] != "saddle" and dias[j]["kind"] == "saddle"
    for r in path:
        u, w = r[1] - r[0], r[3] - r[0]
        worst = max(worst, np.linalg.norm(r[2] - r[0] - u - w), abs(u @ w),
                    *[boundary_distance(p) for p in r])
        assert u[0] * w[1] - u[1] * w[0] > 0, "not counterclockwise"
        count += 1
    # no jumps between consecutive rectangles
    assert np.linalg.norm(np.diff(path, axis=0), axis=2).max() < 0.05
assert sorted(a[1] for a in arcs) == [k for k, d in enumerate(dias) if d["kind"] == "saddle"]
assert worst < 1e-8
print(f"OK: {len(dias)} stable diameters ({len(arcs)} extrema, {len(arcs)} saddles), each saddle reached once")
print(f"{count} traced rectangles, worst rectangle/boundary error {worst:.1e}, "
      f"worst end-to-diameter distance {max(a[3] for a in arcs):.1e}")
