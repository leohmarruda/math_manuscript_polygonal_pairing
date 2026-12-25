"""Stable diameters of a polygon and numerically traced families of inscribed rectangles.

Follows paper/main.tex: E = P0-P1+P2-P3, K = (P1-P0).(P3-P0), orientation V_i = (-1)^i det DF_i
(column i deleted). Each family is started at an extremal diameter and followed along +V.
"""
import numpy as np


def simple(v):
    n = len(v)
    cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            a, b, c, d = v[i], v[(i + 1) % n], v[j], v[(j + 1) % n]
            if cr(b - a, c - a) * cr(b - a, d - a) < 0 and cr(d - c, a - c) * cr(d - c, b - c) < 0:
                return False
    return True


def side_of_corner(v, i, towards):
    """+1/-1 if both edges at corner i lie strictly on one side of the perpendicular, else 0."""
    n = len(v)
    u = towards / np.linalg.norm(towards)
    s = [np.dot(w - v[i], u) / np.linalg.norm(w - v[i]) for w in (v[i - 1], v[(i + 1) % n])]
    if min(s) > 0.03:
        return 1
    if max(s) < -0.03:
        return -1
    return 0


def diameters(v):
    """Stable diameters as dicts: end points, supports and kind ('min', 'max' or 'saddle')."""
    n, out = len(v), []
    for i in range(n):
        for j in range(i + 1, n):
            a, b = side_of_corner(v, i, v[j] - v[i]), side_of_corner(v, j, v[i] - v[j])
            if a and b:
                kind = "saddle" if a != b else ("max" if a == 1 else "min")  # +1: rays point inward
                out.append(dict(p=v[i], q=v[j], corner=(i, j), edge=None, kind=kind))
        for e in range(n):
            if i in (e, (e + 1) % n):
                continue
            a, d = v[e], v[(e + 1) % n] - v[e]
            s = np.dot(v[i] - a, d) / np.dot(d, d)
            if 0.03 < s < 0.97:
                foot = a + s * d
                c = side_of_corner(v, i, foot - v[i])
                if c:
                    out.append(dict(p=v[i], q=foot, corner=(i,), edge=(e, s), kind="min" if c < 0 else "saddle"))
    return out


class Tracer:
    def __init__(self, v):
        self.v, self.n = v, len(v)

    def points(self, edges, s):
        a = self.v[edges]
        return a + s[:, None] * (self.v[(edges + 1) % self.n] - a)

    def f(self, edges, s):
        p = self.points(edges, s)
        e = p[0] - p[1] + p[2] - p[3]
        return np.array([e[0], e[1], np.dot(p[1] - p[0], p[3] - p[0])])

    def jac(self, edges, s):
        p = self.points(edges, s)
        d = self.v[(edges + 1) % self.n] - self.v[edges]
        u, w = p[1] - p[0], p[3] - p[0]
        j = np.zeros((3, 4))
        for k, sign in enumerate([1, -1, 1, -1]):
            j[:2, k] = sign * d[k]
        j[2] = [-d[0] @ (u + w), d[1] @ w, 0, d[3] @ u]
        return j

    def orient(self, edges, s):
        j = self.jac(edges, s)
        c = np.array([(-1) ** i * np.linalg.det(np.delete(j, i, axis=1)) for i in range(4)])
        return c / np.linalg.norm(c)

    def correct(self, edges, s, fixed=None):
        free = [k for k in range(4) if k != fixed]
        s = s.copy()
        for _ in range(30):
            f = self.f(edges, s)
            if np.linalg.norm(f) < 1e-11:
                return s
            s[free] -= np.linalg.lstsq(self.jac(edges, s)[:, free], f, rcond=None)[0]
        raise RuntimeError("corrector failed")

    def start(self, dia, h=2e-3):
        """A tiny rectangle next to the boundary state (p, p, q, q), from the models of Section 3."""
        v, n = self.v, self.n
        p, q = dia["p"], dia["q"]
        d = np.linalg.norm(q - p)
        ex = (q - p) / d
        ey = np.array([-ex[1], ex[0]])

        def rays(i, origin):
            out = []
            for edge, far, s0, ds in [(i, v[(i + 1) % n], 0, 1), ((i - 1) % n, v[i - 1], 1, -1)]:
                x, y = (far - origin) @ ex, (far - origin) @ ey
                out.append(dict(edge=edge, eta=np.sign(x), m=y / abs(x), x=abs(x), s0=s0, ds=ds))
            return sorted(out, key=lambda r: -r["m"])

        def at(ray, r):  # r = absolute horizontal displacement from the corner
            return ray["edge"], ray["s0"] + ray["ds"] * r / ray["x"]

        hi, lo = rays(dia["corner"][0], p)
        if dia["edge"] is None:
            qa, qb = rays(dia["corner"][1], q)  # qa: larger slope (P3), qb: smaller (P2)
            kp, kq = hi["m"] - lo["m"], qa["m"] - qb["m"]
            where = [at(hi, h * kq), at(lo, h * kq), at(qb, h * kp), at(qa, h * kp)]
        else:
            e, s = dia["edge"]
            length = v[(e + 1) % n] - v[e]
            where = [at(hi, h), at(lo, h)]
            where += [(e, s + h * m / (length @ ey)) for m in (lo["m"], hi["m"])]
        edges = np.array([w[0] for w in where])
        return edges, self.correct(edges, np.array([w[1] for w in where]))

    def trace(self, dia, step=4e-3, limit=20000):
        edges, s = self.start(dia)
        path = [self.points(edges, s)]
        size0 = np.linalg.norm(path[0][1] - path[0][0])
        vdir = self.orient(edges, s)
        first = self.points(edges, s + 1e-4 * vdir)
        assert np.linalg.norm(first[1] - first[0]) > size0, "orientation must point inward at an extremum"
        for _ in range(limit):
            h = step
            p = path[-1]
            short = min(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0]))
            h = min(step, max(0.3 * short / max(np.linalg.norm(self.v, axis=1)), 2e-4))
            t = self.orient(edges, s)
            new = s + h * t
            over = [(((1 if new[k] > 1 else 0) - s[k]) / (new[k] - s[k]), k) for k in range(4) if not 0 <= new[k] <= 1]
            if over:  # stop exactly on the corner, then continue on the neighbouring edge
                frac, k = min(over)
                end = 1 if new[k] > 1 else 0
                guess = s + frac * h * t
                guess[k] = end
                s = self.correct(edges, guess, fixed=k)
                edges = edges.copy()
                edges[k] = (edges[k] + (1 if end == 1 else -1)) % self.n
                s[k] = 0.0 if end == 1 else 1.0
            else:
                s = self.correct(edges, new)
            path.append(self.points(edges, s))
            p = path[-1]
            now = min(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0]))
            if now < 4e-3 and now < short:
                return np.array(path)
        raise RuntimeError("family did not end")


def matched_end(rect, dias):
    """Which diameter a nearly collapsed rectangle sits on, and the distance to it."""
    u, w = np.linalg.norm(rect[1] - rect[0]), np.linalg.norm(rect[3] - rect[0])
    pairs = [(0, 1), (3, 2)] if u < w else [(0, 3), (1, 2)]
    a, b = (rect[list(k)].mean(0) for k in pairs)
    err = [min(max(np.linalg.norm(a - d["p"]), np.linalg.norm(b - d["q"])),
               max(np.linalg.norm(b - d["p"]), np.linalg.norm(a - d["q"]))) for d in dias]
    return int(np.argmin(err)), min(err)


def solve(v):
    """All extremum-started families of v: list of (start index, end index, path, end error)."""
    dias = diameters(v)
    tracer = Tracer(v)
    arcs = []
    for i, d in enumerate(dias):
        if d["kind"] != "saddle":
            path = tracer.trace(d)
            j, err = matched_end(path[-1], dias)
            arcs.append((i, j, path, err))
    return dias, arcs


# Chosen with search.py
POLYGON = np.array([[0.32, 1.76], [-1.54, 1.99], [-3.57, 0.26], [-2.08, -2.41], [0.95, -2.28]])
