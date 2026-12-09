"""Rerun the FAIL polygons of a near-degenerate campaign with a very small end cutoff.
usage: python rerun_near_failures.py in.json out.json"""
import sys, json, time, collections
import numpy as np
import near, driver
TT = near.TT
RUNGS = [('cut2e-6_tightmatch', dict(HMAX=2e-3, CUT=2e-6, STARTED=4e-3, FTOL=5e-3, EPS0=1e-2)),
         ('cut2e-6_nearest',    dict(HMAX=2e-3, CUT=2e-6, STARTED=4e-3, FTOL=1.0,  EPS0=1e-2)),
         ('cut2e-6_eps1e-3',    dict(HMAX=5e-4, CUT=2e-6, STARTED=4e-3, FTOL=1.0,  EPS0=1e-3))]
def job(x):
    p = TT.Poly(np.array(x['V'])); TT.ADAPT_STARTED = True
    out = dict(seed=x['seed'], N=x['N'], fam=x['fam'], eps=x['eps'], V=x['V'], rungs={})
    for name, st in RUNGS:
        for k, v in st.items(): setattr(TT, k, v)
        t0 = time.time()
        try: r = driver.run_poly(p, x['seed'], x['N'], x['fam'])
        except Exception as ex: r = dict(ok=False, fails=['EXC ' + repr(ex)], pairs=[], ext=-1, sad=-1)
        out['rungs'][name] = dict(ok=r['ok'], ext=r['ext'], sad=r['sad'], fails=[str(f)[:90] for f in r['fails'][:3]],
                                  types=[q[2] + '|' + q[3] for q in r['pairs']], time=round(time.time() - t0, 1))
        if r['ok']: out['first_ok'] = name; break
    else: out['first_ok'] = None
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    data = [x for x in json.load(open(sys.argv[1])) if x['status'] == 'FAIL']
    print(len(data), 'failed polygons', flush=True)
    res = []
    with Pool(14) as pool:
        for r in pool.imap_unordered(job, data, chunksize=1):
            res.append(r); print(r['seed'], r['N'], r['fam'], r['eps'], '->', r['first_ok'], flush=True)
    json.dump(res, open(sys.argv[2], 'w')); print(collections.Counter(r['first_ok'] for r in res))
