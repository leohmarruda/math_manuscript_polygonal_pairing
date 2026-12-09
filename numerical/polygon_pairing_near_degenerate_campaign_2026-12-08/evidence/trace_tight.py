"""Independent numerical test: trace inscribed-rectangle curves on random polygons,
classify stable diameters by distance type (direct geometry, no orientation),
and check that every traced interval joins an extremal to a saddle diameter."""
import numpy as np, sys, math
ADAPT_STARTED=False; CUT=2e-3; STARTED=0.03; HMAX=0.02; FTOL=0.02; EPS0=2e-3

def make_polygon(rng, N, kind):
    if kind in ('star', 'spiky'):
        ang = np.sort(rng.uniform(0, 2*np.pi, N))
        if np.min(np.diff(np.r_[ang, ang[0]+2*np.pi])) < 0.15: return None
        r = rng.uniform(0.35, 1.0, N) if kind == 'star' else rng.uniform(0.12, 1.0, N)
        V = np.c_[r*np.cos(ang), r*np.sin(ang)]
    else:  # convex
        pts = rng.normal(size=(N*3, 2))
        from scipy.spatial import ConvexHull
        h = ConvexHull(pts); V = pts[h.vertices]
        if len(V) != N:
            V = V[:N] if len(V) > N else None
            if V is None: return None
    return V

class Poly:
    def __init__(s, V):
        s.V = V; s.N = len(V); s.E = np.roll(V, -1, 0) - V
        s.L = np.linalg.norm(s.E, axis=1)
    def pt(s, t):
        t = t % s.N; k = int(np.floor(t)); f = t - k
        if k >= s.N: k -= s.N
        return s.V[k] + f*s.E[k]
    def F(s, T):
        P = [s.pt(t) for t in T]
        E = P[0]-P[1]+P[2]-P[3]
        K = (P[1]-P[0]) @ (P[3]-P[0])
        return np.array([E[0], E[1], K]), P

def jac(poly, T, dirn=None):
    N = poly.N
    ks = []
    for i, t in enumerate(T):
        tt = t % N
        if dirn is not None and dirn[i] < 0: k = int(np.ceil(tt-1e-10))-1
        else: k = int(np.floor(tt+1e-10))
        ks.append(k % N)
    Ts = [poly.E[k] for k in ks]
    P = [poly.pt(t) for t in T]
    u = P[1]-P[0]; v = P[3]-P[0]
    J = np.zeros((3, 4))
    sg = [1, -1, 1, -1]
    for i in range(4):
        J[0, i] = sg[i]*Ts[i][0]; J[1, i] = sg[i]*Ts[i][1]
    J[2, 0] = -Ts[0] @ v - u @ Ts[0]
    J[2, 1] = Ts[1] @ v
    J[2, 2] = 0.0
    J[2, 3] = u @ Ts[3]
    return J

def diameters(poly):
    """stable diameters: list of dict(p,q,type,kind)"""
    V, N = poly.V, poly.N
    out = []
    def rays(i):
        return [V[(i+1) % N]-V[i], V[(i-1) % N]-V[i]]
    # corner-corner
    for i in range(N):
        for j in range(i+1, N):
            w = V[j]-V[i]; w /= np.linalg.norm(w)
            ri = [r @ w for r in rays(i)]
            rj = [r @ (-w) for r in rays(j)]  # toward p positive
            if ri[0]*ri[1] > 0 and rj[0]*rj[1] > 0:
                toward_q = ri[0] > 0; toward_p = rj[0] > 0
                typ = 'max' if (toward_q and toward_p) else ('min' if (not toward_q and not toward_p) else 'saddle')
                out.append(dict(p=V[i].copy(), q=V[j].copy(), type=typ, kind='cc'))
    # corner-edge
    for i in range(N):
        for e in range(N):
            if e == i or (e+1) % N == i: continue
            a, b = V[e], V[(e+1) % N]
            d = b-a; s = ((V[i]-a) @ d)/(d @ d)
            if not (1e-6 < s < 1-1e-6): continue
            q = a+s*d; w = q-V[i]; nw = np.linalg.norm(w)
            if nw < 1e-9: continue
            w /= nw
            ri = [r @ w for r in rays(i)]
            if ri[0]*ri[1] > 0:
                typ = 'saddle' if ri[0] > 0 else 'min'
                out.append(dict(p=V[i].copy(), q=q, type=typ, kind='ce'))
    return out

def to_param(poly, i_corner, ray, P):
    """param of world point P on given ray of corner i (ray 0 outgoing edge i, ray 1 incoming edge i-1)"""
    if ray == 0:
        return i_corner + ((P-poly.V[i_corner]) @ poly.E[i_corner])/(poly.L[i_corner]**2)
    k = (i_corner-1) % poly.N
    # point on edge k at fraction f
    return k + ((P-poly.V[k]) @ poly.E[k])/(poly.L[k]**2)

def start_point(poly, D, eps=None):
    eps = EPS0 if eps is None else eps
    eps0 = eps
    """Initial point near chord D in state (p,p,q,q) with p on left. returns T or None"""
    p, q = D['p'], D['q']
    V, N = poly.V, poly.N
    # identify corner indices
    def vidx(x):
        d = np.linalg.norm(V-x, axis=1); i = int(np.argmin(d)); return i if d[i] < 1e-12 else None
    ip, iq = vidx(p), vidx(q)
    if ip is None: p, q, ip, iq = q, p, iq, ip  # corner must be p
    w = (q-p); d = np.linalg.norm(w); w /= d; n = np.array([-w[1], w[0]])
    def corner_pts(ic, sgnx):
        # two rays; return list of (alpha, ray, eta)
        res = []
        for ray, r in enumerate([V[(ic+1) % N]-V[ic], V[(ic-1) % N]-V[ic]]):
            x = r @ w; y = r @ n
            res.append((y/abs(x), ray, np.sign(x), r/np.linalg.norm(r)))
        return res
    cp = sorted(corner_pts(ip, 1), key=lambda z: -z[0])  # P0 = larger alpha
    (a_, ray0, eta, r0u), (b_, ray1, _, r1u) = cp[0], cp[1]
    k = a_-b_
    mx = max(abs(a_), abs(b_), 1.0)
    if iq is not None:
        cq = sorted(corner_pts(iq, 1), key=lambda z: z[0])  # P2 smaller gamma, P3 larger delta
        (g_, ray2, etaq, r2u), (dl_, ray3, _, r3u) = cq[0], cq[1]
        kq = dl_-g_
        mx = max(mx, abs(g_), abs(dl_))
        eps = eps0/mx/max(1.0, k, kq)
        r = eps*np.array([kq, kq, k, k])
        P0 = p + r[0]*(eta*w + a_*n); P1 = p + r[1]*(eta*w + b_*n)
        P2 = q + r[2]*(etaq*w + g_*n); P3 = q + r[3]*(etaq*w + dl_*n)
        # careful: corner q is at iq
        T = np.array([to_param(poly, ip, ray0, P0), to_param(poly, ip, ray1, P1),
                      to_param(poly, iq, ray2, P2), to_param(poly, iq, ray3, P3)])
    else:
        # q on edge e
        # find edge
        e = None
        for ee in range(N):
            a, b = V[ee], V[(ee+1) % N]
            dd = b-a; s = ((q-a) @ dd)/(dd @ dd)
            if abs(np.linalg.norm(a+s*dd-q)) < 1e-10 and 0 < s < 1: e = ee; break
        eps = eps0/mx/max(1.0, k)
        h = eps
        P0 = p + h*(eta*w + a_*n); P1 = p + h*(eta*w + b_*n)
        # P2,P3 on edge at (d, beta h),(d, alpha h) in frame
        P2 = q + b_*h*n; P3 = q + a_*h*n
        def ep(P): return e + ((P-V[e]) @ poly.E[e])/(poly.L[e]**2)
        T = np.array([to_param(poly, ip, ray0, P0), to_param(poly, ip, ray1, P1), ep(P2), ep(P3)])
    # newton project
    for _ in range(30):
        Fv, P = poly.F(T)
        if np.linalg.norm(Fv) < 1e-14: break
        J = jac(poly, T)
        T = T - np.linalg.lstsq(J, Fv, rcond=None)[0]
    Fv, P = poly.F(T)
    if np.linalg.norm(Fv) > 1e-11: return None
    u, v = P[1]-P[0], P[3]-P[0]
    if u[0]*v[1]-u[1]*v[0] <= 0: return None
    return T

def cof(J):
    return np.array([(-1)**i*np.linalg.det(J[:, [j for j in range(4) if j != i]]) for i in range(4)])

def orient_vec(poly, T, delta):
    V0 = cof(jac(poly, T, None))
    V1 = cof(jac(poly, T, delta*V0))
    # verify kink coordinate sign consistency
    return V1

def trace(poly, T, diams, maxit=400000):
    def ushort(T): P = poly.F(T)[1]; return np.linalg.norm(P[1]-P[0])
    V = orient_vec(poly, T, 1.0); V /= np.linalg.norm(V)
    delta = 1.0 if ushort(T+1e-5*V) > ushort(T) else -1.0
    it = 0; started = False; flips = 0
    _P0 = poly.F(T)[1]; _m0 = min(np.linalg.norm(_P0[1]-_P0[0]), np.linalg.norm(_P0[3]-_P0[0]))
    STARTEDL = max(min(STARTED, 3*_m0), 3*CUT) if ADAPT_STARTED else STARTED
    prevV = None
    while it < maxit:
        it += 1
        _, P = poly.F(T)
        u, v = P[1]-P[0], P[3]-P[0]
        nu, nv = np.linalg.norm(u), np.linalg.norm(v)
        m = min(nu, nv)
        if started and m < CUT:
            r = finish(poly, P, nu, nv, diams)
            return r + (delta, flips)
        if m > STARTEDL: started = True
        hmax = min(HMAX, 0.15*m + 1e-4) if m < 0.05 else HMAX
        V = orient_vec(poly, T, delta)
        nrm = np.linalg.norm(V)
        tan = delta*V/nrm
        if prevV is not None and tan @ prevV < 0.3 and False: flips += 1
        hc = np.inf; cidx = None
        for i in range(4):
            if abs(tan[i]) < 1e-14: continue
            tt = T[i]
            if tan[i] > 0: tgt = np.floor(tt+1e-10)+1
            else: tgt = np.ceil(tt-1e-10)-1
            dist = (tgt-tt)/tan[i]
            if dist < hc: hc = dist; cidx = i; ctgt = tgt
        good = False; h = hmax
        while h > 1e-9:
            cross = hc <= h
            hh = hc if cross else h
            Tn = T + hh*tan
            if cross: Tn[cidx] = ctgt
            ok = False
            for _ in range(25):
                Fv, Pn = poly.F(Tn)
                if np.linalg.norm(Fv) < 1e-13: ok = True; break
                Jn = jac(poly, Tn, tan)
                if cross:
                    oth = [i for i in range(4) if i != cidx]
                    try: dT = np.linalg.solve(Jn[:, oth], Fv)
                    except np.linalg.LinAlgError: break
                    Tn[oth] -= dT
                else:
                    A = np.vstack([Jn, tan[None, :]])
                    try: Tn = Tn - np.linalg.solve(A, np.r_[Fv, 0.0])
                    except np.linalg.LinAlgError: break
            if ok:
                un, vn = Pn[1]-Pn[0], Pn[3]-Pn[0]
                if un[0]*vn[1]-un[1]*vn[0] > 0 and np.linalg.norm(Tn-T) < 2*hh+1e-12 and np.dot(Tn-T, tan) > 0:
                    good = True; break
            h = hh/2
        if not good: return ('fail', 'stuck at m=%.3g' % m, delta, flips)
        prevV = tan; T = Tn
    return ('fail', 'maxit', delta, flips)

def finish(poly, P, nu, nv, diams):
    if nu < nv: p = (P[0]+P[1])/2; q = (P[2]+P[3])/2
    else: p = (P[0]+P[3])/2; q = (P[1]+P[2])/2
    best = None
    for k, D in enumerate(diams):
        d1 = np.linalg.norm(D['p']-p)+np.linalg.norm(D['q']-q)
        d2 = np.linalg.norm(D['p']-q)+np.linalg.norm(D['q']-p)
        dd = min(d1, d2)
        if best is None or dd < best[0]: best = (dd, k)
    if best[0] > FTOL: return ('fail', 'nomatch %.3g' % best[0])
    return ('end', best[1])

def generic_ok(poly, tol=0.06):
    V, N = poly.V, poly.N
    def rays(i): return [V[(i+1) % N]-V[i], V[(i-1) % N]-V[i]]
    for i in range(N):
        a, b = rays(i)
        if abs(a[0]*b[1]-a[1]*b[0])/np.linalg.norm(a)/np.linalg.norm(b) < 0.15: return False
        for j in range(N):
            if j == i: continue
            w = V[j]-V[i]; nw = np.linalg.norm(w)
            if nw < 0.05: return False
            for r in rays(i):
                if abs(r@w)/np.linalg.norm(r)/nw < tol: return False
        for e in range(N):
            if e == i or (e+1) % N == i: continue
            a, b = V[e], V[(e+1) % N]; d = b-a; s = ((V[i]-a)@d)/(d@d)
            if -0.03 < s < 0.03 or 0.97 < s < 1.03: return False
            q = a+s*d; w = q-V[i]; nw = np.linalg.norm(w)
            if 0 < s < 1:
                if nw < 0.05: return False
                for r in rays(i):
                    if abs(r@w)/np.linalg.norm(r)/nw < tol: return False
    # parallel edges
    for e in range(N):
        for f in range(e+1, N):
            a, b = poly.E[e], poly.E[f]
            if abs(a[0]*b[1]-a[1]*b[0])/np.linalg.norm(a)/np.linalg.norm(b) < 0.05: return False
    return True

def run(seed, N, kind):
    rng = np.random.default_rng(seed)
    V = make_polygon(rng, N, kind)
    if V is None: return None
    poly = Poly(V)
    if not generic_ok(poly): return None
    diams = diameters(poly)
    nmax = sum(d['type'] == 'max' for d in diams); nmin = sum(d['type'] == 'min' for d in diams)
    nsad = sum(d['type'] == 'saddle' for d in diams)
    res = dict(seed=seed, N=N, kind=kind, ext=nmax+nmin, sad=nsad, ok=True, fails=[], pairs=[])
    if nmax+nmin != nsad: res['ok'] = False; res['fails'].append('count')
    ends = {}
    for k, D in enumerate(diams):
        T = start_point(poly, D)
        if T is None: res['ok'] = False; res['fails'].append(('start', k)); continue
        r = trace(poly, T, diams)
        if r[0] != 'end': res['ok'] = False; res['fails'].append((k, r)); continue
        j = r[1]; ends[k] = j; delta = r[2]
        # proof's sign claim: inward orientation sign = +1 at extremal, -1 at saddle
        if (delta > 0) != (diams[k]['type'] != 'saddle'): res['ok'] = False; res['fails'].append(('startsign', k, diams[k]['type'], delta))
        a, b = diams[k]['type'] == 'saddle', diams[j]['type'] == 'saddle'
        res['pairs'].append((k, j, diams[k]['type']+'/'+diams[k]['kind'], diams[j]['type']+'/'+diams[j]['kind']))
        if a == b or j == k: res['ok'] = False; res['fails'].append(('pair', k, j, diams[k]['type'], diams[j]['type']))
    # consistency: involution
    for k, j in ends.items():
        if ends.get(j) != k: res['ok'] = False; res['fails'].append(('noninvolution', k, j))
    return res

if __name__ == '__main__':
    lo, hi = int(sys.argv[1]), int(sys.argv[2]); tot = bad = 0; npairs = 0
    types = {}
    for seed in range(lo, hi):
        for N in (5, 6, 7, 8, 9, 10):
            for kind in ('spiky', 'spiky', 'star'):
                try: r = run(seed, N, kind)
                except Exception as ex: print('EXC', seed, N, kind, repr(ex)); continue
                if r is None: continue
                tot += 1; npairs += len(r['pairs'])
                for p in r['pairs']: types[(p[2], p[3])] = types.get((p[2], p[3]), 0)+1
                if not r['ok']:
                    bad += 1; print('FAIL', r['seed'], r['N'], r['kind'], r['ext'], r['sad'], r['fails'][:4], flush=True)
    print('polygons', tot, 'bad', bad, 'traced ends', npairs); print(types)
