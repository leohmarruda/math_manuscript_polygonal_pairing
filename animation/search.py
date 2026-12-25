"""Pick a small, generic, readable example polygon (random star-shaped polygons)."""
import numpy as np
from pairing import diameters, simple, solve

rng = np.random.default_rng(5)
good = []
for trial in range(200000):
    n = int(rng.integers(5, 8))
    th = np.sort(rng.random(n)) * 2 * np.pi
    if np.diff(np.append(th, th[0] + 2 * np.pi)).min() < 0.45:
        continue
    r = rng.uniform(1.3, 3.0, n)
    v = np.round(np.column_stack([1.35 * r * np.cos(th), r * np.sin(th)]), 2)
    if not simple(v):
        continue
    a, b = np.roll(v, 1, axis=0) - v, np.roll(v, -1, axis=0) - v
    ang = np.degrees(np.arccos((a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1)))
    if ang.max() > 150 or ang.min() < 45 or np.linalg.norm(a, axis=1).min() < 1.3:
        continue  # every corner must be visible
    d = diameters(v)
    ext = sum(x["kind"] != "saddle" for x in d)
    if not (3 <= ext <= 4 and 2 * ext == len(d)):
        continue
    ends = np.array([e for x in d for e in (x["p"], x["q"])])
    gaps = np.linalg.norm(ends[:, None] - ends[None], axis=2)
    if np.any((gaps > 1e-9) & (gaps < 0.45)):
        continue  # chord ends either coincide or are clearly apart
    try:
        d, arcs = solve(v)
    except Exception:
        continue
    ends = sorted(a[1] for a in arcs)
    if ends != [i for i, x in enumerate(d) if x["kind"] == "saddle"] or max(a[3] for a in arcs) > 0.02:
        continue
    # readability: large rectangles in every family, and rectangles inside the polygon's frame
    big = min(max(min(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])) for p in a[2]) for a in arcs)
    kinds = {x["kind"] for x in d}
    score = big + 0.3 * len(kinds) - 0.05 * n
    good.append((score, big, ext, [[float(a), float(b)] for a, b in v]))
    print(trial, n, ext, round(big, 2), flush=True)
    if len(good) >= 12:
        break
for g in sorted(good, reverse=True)[:4]:
    print(round(g[0], 2), round(g[1], 2), g[2], g[3])
