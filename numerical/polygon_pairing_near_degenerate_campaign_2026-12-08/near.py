"""Near-degenerate polygon campaign: relaxed genericity filter + fine tracer settings.
usage: python near.py SEED_LO SEED_HI out.json"""
import sys, os, json, time, importlib.util, collections
import numpy as np, zlib
import driver
LADDER = ('fine1', 'fine2', 'fine3', 'loose')
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('tt', os.path.join(HERE, 'evidence', 'trace_tight.py'))
TT = importlib.util.module_from_spec(spec); spec.loader.exec_module(TT)
driver.T = TT
SET = {'fine1': dict(HMAX=2e-3, CUT=2e-4, STARTED=4e-3, FTOL=5e-3, EPS0=1e-2),
       'fine2': dict(HMAX=5e-4, CUT=2e-5, STARTED=4e-3, FTOL=1e-3, EPS0=1e-3),
       'fine3': dict(HMAX=1e-3, CUT=5e-5, STARTED=2e-2, FTOL=2e-3, EPS0=3e-2),
       'loose': dict(HMAX=2e-3, CUT=2e-4, STARTED=4e-3, FTOL=1.0, EPS0=1e-2)}  # nearest-diameter match, no radius
def apply(name):
    TT.ADAPT_STARTED = True
    for k, v in SET[name].items(): setattr(TT, k, v)

def rot(v, a): c, s = np.cos(a), np.sin(a); return np.array([c*v[0]-s*v[1], s*v[0]+c*v[1]])
def simple(V):
    N = len(V)
    for i in range(N):
        for j in range(i+2, N):
            if i == 0 and j == N-1: continue
            if driver.segs_cross(V[i], V[(i+1)%N], V[j], V[(j+1)%N]): return False
    return True

def perturb(V, fam, eps, rng):
    V = V.copy(); N = len(V); sgn = rng.choice([-1, 1])
    i = int(rng.integers(N))
    if fam == 'flat':
        a, b = V[i-1], V[(i+1)%N]; t = rng.uniform(.3, .7); d = b-a
        V[i] = a+t*d + sgn*eps*np.array([-d[1], d[0]])
    elif fam == 'parallel':
        e = int(rng.integers(N)); f = int(rng.integers(N))
        if abs(e-f) % N in (0, 1, N-1): return None
        de = V[(e+1)%N]-V[e]; L = np.linalg.norm(V[(f+1)%N]-V[f])
        V[(f+1)%N] = V[f] + rot(de/np.linalg.norm(de), sgn*eps)*L*rng.choice([-1, 1])
    elif fam == 'perp':
        j = int(rng.integers(N))
        if j in (i, (i+1)%N, (i-1)%N): return None
        w = np.linalg.norm(V[j]-V[i]); r = V[(i+rng.choice([-1, 1]))%N]-V[i]
        V[j] = V[i] + w*rot(r/np.linalg.norm(r), np.pi/2+sgn*eps)*rng.choice([-1, 1])
    elif fam in ('nearedge', 'nearend'):
        e = int(rng.integers(N))
        if e == i or (e+1)%N == i: return None
        a, b = V[e], V[(e+1)%N]; d = b-a
        s = rng.uniform(.2, .8) if fam == 'nearedge' else rng.choice([eps, 1-eps])
        V[i] = a+s*d + sgn*(eps if fam == 'nearedge' else rng.uniform(.05, .3))*np.array([-d[1], d[0]])
    return V

def relaxed_ok(poly, tol=1e-4):
    V, N = poly.V, poly.N
    def rays(i): return [V[(i+1)%N]-V[i], V[(i-1)%N]-V[i]]
    for i in range(N):
        a, b = rays(i)
        if abs(a[0]*b[1]-a[1]*b[0])/np.linalg.norm(a)/np.linalg.norm(b) < tol: return False
        for j in range(N):
            if j == i: continue
            w = V[j]-V[i]; nw = np.linalg.norm(w)
            if nw < 1e-3: return False
            for r in rays(i):
                if abs(r@w)/np.linalg.norm(r)/nw < tol: return False
        for e in range(N):
            if e == i or (e+1)%N == i: continue
            a_, b_ = V[e], V[(e+1)%N]; d = b_-a_; s = ((V[i]-a_)@d)/(d@d)
            if abs(s) < tol or abs(s-1) < tol: return False
            if 0 < s < 1:
                w = a_+s*d-V[i]; nw = np.linalg.norm(w)
                if nw < 1e-3: return False
                for r in rays(i):
                    if abs(r@w)/np.linalg.norm(r)/nw < tol: return False
    for e in range(N):
        for f in range(e+1, N):
            a, b = poly.E[e], poly.E[f]
            if abs(a[0]*b[1]-a[1]*b[0])/np.linalg.norm(a)/np.linalg.norm(b) < tol: return False
    return True

def job(args):
    seed, N, fam, eps = args
    rng = np.random.default_rng(zlib.crc32(f'{seed}|{N}|{fam}|{eps}'.encode()))
    for att in range(3000):
        base = driver.gen(rng, N, rng.choice(['jstar', 'twoopt']))
        if base is None: continue
        V = perturb(base, fam, eps, rng)
        if V is None or not simple(V): continue
        if rng.random() < .5: V = V[::-1].copy()
        p = TT.Poly(V)
        if relaxed_ok(p): break
    else: return dict(seed=seed, N=N, fam=fam, eps=eps, status='gen')
    out = dict(seed=seed, N=N, fam=fam, eps=eps, V=V.tolist(), convex=driver.is_convex(V))
    for name in LADDER:
        apply(name); t0 = time.time()
        try: r = driver.run_poly(p, seed, N, fam)
        except Exception as ex: r = dict(ok=False, fails=['EXC '+repr(ex)], pairs=[], ext=-1, sad=-1)
        out[name] = dict(ok=r['ok'], fails=[str(f)[:90] for f in r['fails'][:3]], ext=r['ext'], sad=r['sad'], npairs=len(r['pairs']),
                         types=[p_[2]+'|'+p_[3] for p_ in r['pairs']], time=round(time.time()-t0, 1))
        if r['ok']: break
    ran = [n for n in LADDER if n in out]
    out['status'] = ('ok_' + ran[-1]) if out[ran[-1]]['ok'] else 'FAIL'
    return out

if __name__ == '__main__':
    from multiprocessing import Pool
    lo, hi, outf = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = [(s, N, f, e) for s in range(lo, hi) for N in range(4, 11) if N <= 8 or s < lo+2
            for f in ('flat', 'parallel', 'perp', 'nearedge', 'nearend') for e in (1e-2, 3e-3, 1e-3)]
    res = []; t0 = time.time()
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, jobs, chunksize=1):
            res.append(r)
            if r['status'] == 'FAIL': print('FAIL', r['seed'], r['N'], r['fam'], r['eps'], r[[n for n in LADDER if n in r][-1]]['fails'], flush=True)
            if len(res) % 50 == 0: print(len(res), '/', len(jobs), round(time.time()-t0), 's', flush=True)
    json.dump(res, open(outf, 'w')); print(collections.Counter(r['status'] for r in res))
