"""Re-trace the 16 unresolved near-degenerate polygons with
(1) a start point whose size respects the local geometry (edge lengths near p and q),
(2) step sizes proportional to the short side with no floor, so the corrector cannot jump
    to the trivial branch P0=P1, P2=P3 near the ends,
(3) a 'started' flag that triggers once the short side has doubled from its start value,
(4) full failure lists (no truncation) and a guard for a vanishing orientation vector.
Uses the campaign's Poly, jac, diameters, orient_vec unchanged.
usage: python resolve16.py CAMPAIGN_DIR out.json"""
import sys, json, time, importlib.util
import numpy as np

CAMP = sys.argv[1]
spec = importlib.util.spec_from_file_location('tt', CAMP + '/evidence/trace_tight.py')
TT = importlib.util.module_from_spec(spec); spec.loader.exec_module(TT)

HMAX = 2e-3; FTOL = 1e-3; HSTART = 1e-5

def start_point_scaled(poly, D, HSTART):
    p, q = D['p'], D['q']; V, N = poly.V, poly.N
    def vidx(x):
        d = np.linalg.norm(V - x, axis=1); i = int(np.argmin(d)); return i if d[i] < 1e-12 else None
    ip, iq = vidx(p), vidx(q)
    if ip is None: p, q, ip, iq = q, p, iq, ip
    w = q - p; d = np.linalg.norm(w); w = w / d; n = np.array([-w[1], w[0]])
    def corner(ic):
        res = []
        for ray, r in enumerate([V[(ic+1) % N] - V[ic], V[(ic-1) % N] - V[ic]]):
            x, y = r @ w, r @ n
            res.append((y/abs(x), ray, np.sign(x), abs(x)))  # slope, ray, eta, outward coordinate of the ray's far end
        return res
    cp = sorted(corner(ip), key=lambda z: -z[0])
    (a_, ray0, eta, R0), (b_, ray1, _, R1) = cp
    k = a_ - b_
    if iq is not None:
        cq = sorted(corner(iq), key=lambda z: z[0])
        (g_, ray2, etaq, R2), (dl_, ray3, _, R3) = cq
        kq = dl_ - g_
        wv = np.array([kq, kq, k, k])
        lim = min(R0/wv[0], R1/wv[1], R2/wv[2], R3/wv[3], d/wv.max())
        eps = min(HSTART/(k*kq), 0.05*lim)   # short side at the start is about HSTART
        r = eps*wv
        P = [p + r[0]*(eta*w + a_*n), p + r[1]*(eta*w + b_*n), q + r[2]*(etaq*w + g_*n), q + r[3]*(etaq*w + dl_*n)]
        T = np.array([TT.to_param(poly, ip, ray0, P[0]), TT.to_param(poly, ip, ray1, P[1]),
                      TT.to_param(poly, iq, ray2, P[2]), TT.to_param(poly, iq, ray3, P[3])])
    else:
        e = None
        for ee in range(N):
            a, b = V[ee], V[(ee+1) % N]; dd = b - a; s = ((q - a) @ dd)/(dd @ dd)
            if np.linalg.norm(a + s*dd - q) < 1e-10 and 0 < s < 1: e = ee; break
        L = poly.L[e]; room = min(s, 1 - s)*L          # distance from the foot to the nearer edge end
        lim = min(R0, R1, room/max(abs(a_), abs(b_), 1e-12), d)
        h = min(HSTART/k, 0.05*lim)
        P = [p + h*(eta*w + a_*n), p + h*(eta*w + b_*n), q + b_*h*n, q + a_*h*n]
        ep = lambda X: e + ((X - V[e]) @ poly.E[e])/(L**2)
        T = np.array([TT.to_param(poly, ip, ray0, P[0]), TT.to_param(poly, ip, ray1, P[1]), ep(P[2]), ep(P[3])])
    return T

def start_point(poly, D):
    last = 'newton'
    for H in (1e-5, 1e-6, 1e-7, 1e-8, 1e-9):
        T0 = start_point_scaled(poly, D, H)
        Tb = start_point_scaled(poly, D, 0.0)          # the collision state itself
        scale = np.linalg.norm(T0 - Tb)
        T = T0.copy()
        for _ in range(40):
            Fv, _P = poly.F(T)
            if np.linalg.norm(Fv) < 1e-16 + 1e-10*scale**2: break
            T = T - np.linalg.lstsq(TT.jac(poly, T), Fv, rcond=None)[0]
        Fv, P = poly.F(T)
        if np.linalg.norm(Fv) > 1e-13 + 1e-8*scale**2: last = 'newton'; continue
        if np.linalg.norm(T - T0) > 0.2*scale: last = 'moved'; continue
        u, v = P[1] - P[0], P[3] - P[0]
        if u[0]*v[1] - u[1]*v[0] <= 0: last = 'orientation'; continue
        return T, None
    return None, last

def trace(poly, T, diams, maxit=2_000_000):
    def short(T):
        P = poly.F(T)[1]; return min(np.linalg.norm(P[1]-P[0]), np.linalg.norm(P[3]-P[0]))
    V = TT.orient_vec(poly, T, 1.0); V = V/np.linalg.norm(V)
    m0 = short(T)
    delta = 1.0 if short(T + 1e-3*m0*V) > m0 else -1.0
    cut = m0/20; started = False; mmax = m0; it = 0  # started once m > 2 m0
    while it < maxit:
        it += 1
        F_, P = poly.F(T); u, v = P[1]-P[0], P[3]-P[0]; nu, nv = np.linalg.norm(u), np.linalg.norm(v); m = min(nu, nv)
        mmax = max(mmax, m)
        if started and m < cut:
            r = TT.finish(poly, P, nu, nv, diams)
            # report the distance to the nearest diameter as well
            return r + (delta, mmax, it)
        if m > 2*m0: started = True
        hmax = min(HMAX, 0.15*m)
        Vv = TT.orient_vec(poly, T, delta); nrm = np.linalg.norm(Vv)
        if not np.isfinite(nrm) or nrm < 1e-300: return ('fail', 'zeroV at m=%.3g' % m, delta, mmax, it)
        tan = delta*Vv/nrm
        hc = np.inf; cidx = None
        for i in range(4):
            if abs(tan[i]) < 1e-14: continue
            tt = T[i]; tgt = np.floor(tt+1e-12)+1 if tan[i] > 0 else np.ceil(tt-1e-12)-1
            dist = (tgt - tt)/tan[i]
            if dist < hc: hc, cidx, ctgt = dist, i, tgt
        good = False; h = hmax
        while h > 1e-15:
            cross = hc <= h; hh = hc if cross else h
            Tn = T + hh*tan
            if cross: Tn[cidx] = ctgt
            ok = False
            for _ in range(25):
                Fv, Pn = poly.F(Tn)
                if np.linalg.norm(Fv) < 1e-14 + 1e-12*m: ok = True; break
                Jn = TT.jac(poly, Tn, tan)
                try:
                    if cross:
                        oth = [i for i in range(4) if i != cidx]; Tn[oth] -= np.linalg.solve(Jn[:, oth], Fv)
                    else:
                        Tn = Tn - np.linalg.solve(np.vstack([Jn, tan[None, :]]), np.r_[Fv, 0.0])
                except np.linalg.LinAlgError: break
            if ok:
                un, vn = Pn[1]-Pn[0], Pn[3]-Pn[0]
                mn = min(np.linalg.norm(un), np.linalg.norm(vn))
                # accept only small, forward, orientation-preserving steps that do not collapse the short side
                if (un[0]*vn[1]-un[1]*vn[0] > 0 and np.linalg.norm(Tn-T) < 2*hh+1e-15 and np.dot(Tn-T, tan) > 0
                        and mn > 0.5*m):
                    good = True; break
            h = hh/2
        if not good: return ('fail', 'stuck at m=%.3g (m0=%.3g, cut=%.3g, started=%s)' % (m, m0, cut, started), delta, mmax, it)
        T = Tn
    return ('fail', 'maxit', delta, mmax, it)

def finish_dist(poly, P, diams):
    pass

def run(x):
    V = np.array(x['V']); poly = TT.Poly(V); TT.FTOL = FTOL
    diams = TT.diameters(poly)
    ext = sum(d['type'] != 'saddle' for d in diams); sad = len(diams) - ext
    out = dict(seed=x['seed'], N=x['N'], fam=x['fam'], eps=x['eps'], ext=ext, sad=sad, fails=[], pairs=[], notes=[])
    if ext != sad: out['fails'].append('count')
    ends = {}; t0 = time.time()
    for k, D in enumerate(diams):
        T, why = start_point(poly, D)
        if T is None: out['fails'].append(['start', k, why]); continue
        r = trace(poly, T, diams)
        if r[0] != 'end': out['fails'].append([k, list(map(str, r))]); continue
        j, delta = r[1], r[2]; ends[k] = j
        if (delta > 0) != (diams[k]['type'] != 'saddle'): out['fails'].append(['startsign', k, diams[k]['type'], delta])
        out['pairs'].append([k, j, diams[k]['type'] + '/' + diams[k]['kind'], diams[j]['type'] + '/' + diams[j]['kind'], float(r[3]), int(r[4])])
        if (diams[k]['type'] == 'saddle') == (diams[j]['type'] == 'saddle') or j == k:
            out['fails'].append(['pair', k, j, diams[k]['type'], diams[j]['type']])
    for k, j in ends.items():
        if ends.get(j) != k: out['fails'].append(['noninvolution', k, j])
    out['ok'] = not out['fails']; out['time'] = round(time.time() - t0, 1)
    return out

if __name__ == '__main__':
    from multiprocessing import Pool
    data = [x for x in json.load(open(CAMP + '/results/rerun_of_22_failures_cut2e-6.json')) if x['first_ok'] is None]
    print(len(data), 'unresolved polygons', flush=True)
    res = []
    with Pool(2) as pool:
        for r in pool.imap_unordered(run, data, chunksize=1):
            res.append(r)
            print(r['seed'], r['N'], r['fam'], r['eps'], 'ok' if r['ok'] else 'FAIL', 'ext', r['ext'], 'sad', r['sad'],
                  'pairs', len(r['pairs']), r['time'], 's', r['fails'], flush=True)
    json.dump(res, open(sys.argv[2], 'w'))
    print('resolved', sum(r['ok'] for r in res), 'of', len(res))
