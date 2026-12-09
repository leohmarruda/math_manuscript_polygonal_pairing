# Independent check of the campaign's diameter typing: classify each stable
# diameter by sampling the squared distance on nearby polygon points.
import sys, json, importlib.util, numpy as np
camp = sys.argv[1]
spec = importlib.util.spec_from_file_location('tr', camp + '/evidence/trace_tight.py')
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
res = json.load(open(camp + '/results/near_campaign_seeds_0_5.json'))

def local_dirs(V, x):
    """unit directions of the polygon leaving point x (two rays at a corner, +/- edge dir otherwise)"""
    N = len(V)
    d = np.linalg.norm(V - x, axis=1); i = int(np.argmin(d))
    if d[i] < 1e-12:
        r = [V[(i+1) % N]-V[i], V[(i-1) % N]-V[i]]
    else:
        for e in range(N):
            a, b = V[e], V[(e+1) % N]; dd = b-a; s = ((x-a)@dd)/(dd@dd)
            if 0 < s < 1 and np.linalg.norm(a+s*dd-x) < 1e-10: r = [dd, -dd]; break
    return [v/np.linalg.norm(v) for v in r]

def classify(V, p, q, h=1e-6, n=40):
    Dp, Dq = local_dirs(V, p), local_dirs(V, q)
    f0 = np.sum((p-q)**2)
    ss = np.linspace(0, h, n+1)[1:]; tt = np.r_[0.0, ss]
    S, Tt = np.meshgrid(ss, tt, indexing='ij')
    vals = []
    for a in Dp:
        for b in Dq:
            for (A, B) in ((S, Tt), (Tt, S)):
                X = p[0]+A*a[0]-q[0]-B*b[0]; Y = p[1]+A*a[1]-q[1]-B*b[1]
                vals.append((X**2+Y**2-f0).ravel())
    vals = np.concatenate(vals)
    if np.all(vals > 0): return 'min'
    if np.all(vals < 0): return 'max'
    return 'saddle'

tot = mism = 0
for r in res:
    if 'V' not in r: continue
    V = np.array(r['V']); poly = T.Poly(V)
    for D in T.diameters(poly):
        tot += 1
        c = classify(V, D['p'], D['q'])
        if c != D['type']:
            mism += 1
            if mism <= 5: print('mismatch', r['seed'], r['N'], r['kind'], D['type'], D['kind'], c)
print('diameters checked', tot, 'mismatches', mism)
