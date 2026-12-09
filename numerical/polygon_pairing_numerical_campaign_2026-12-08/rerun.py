import sys, os, json, importlib.util, time
import numpy as np
import driver
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'evidence')
spec=importlib.util.spec_from_file_location('tt',os.path.join(S,'trace_tight.py')); TT=importlib.util.module_from_spec(spec); spec.loader.exec_module(TT)
driver.T=TT   # driver functions now use the tunable tracer
def regen(seed,N,kind):
    rng=np.random.default_rng(seed*1000+N)
    for att in range(5000):
        V=driver.gen(rng,N,kind)
        if V is None: continue
        if rng.random()<0.5: V=V[::-1].copy()
        if kind=='convex' and not driver.is_convex(V): continue
        p=TT.Poly(V)
        if TT.generic_ok(p): return p
cases=[(10,9,'twoopt'),(18,10,'twoopt'),(18,8,'twoopt'),(22,4,'convex'),(24,9,'twoopt'),(26,9,'twoopt'),(29,9,'twoopt'),(38,6,'twoopt'),(41,10,'twoopt'),(42,10,'twoopt'),(54,8,'twoopt'),(55,8,'twoopt'),(60,4,'twoopt'),(62,10,'twoopt'),(64,8,'twoopt'),(66,9,'twoopt')]
settings=[dict(name='baseline'),
          dict(name='tight',HMAX=0.002,CUT=2e-4,STARTED=0.01,FTOL=0.005,EPS0=5e-4),
          dict(name='tighter',HMAX=5e-4,CUT=2e-5,STARTED=0.004,FTOL=0.001,EPS0=1e-4)]
for st in settings:
    for k in ('HMAX','CUT','STARTED','FTOL','EPS0'):
        setattr(TT,k,st.get(k,{'HMAX':0.02,'CUT':2e-3,'STARTED':0.03,'FTOL':0.02,'EPS0':2e-3}[k]))
    print('==',st['name'],flush=True)
    for (s,N,k) in cases:
        poly=regen(s,N,k); t0=time.time()
        try: r=driver.run_poly(poly,s,N,k)
        except Exception as ex: print(s,N,k,'EXC',repr(ex)); continue
        print(s,N,k,'OK' if r['ok'] else 'FAIL',r['ext'],r['sad'],[str(f)[:70] for f in r['fails'][:2]],round(time.time()-t0,1),flush=True)
