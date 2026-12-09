import sys, importlib.util, json, time, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'evidence', 'trace.py')
spec = importlib.util.spec_from_file_location('trace_mod', D); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def segs_cross(a,b,c,d):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0

def two_opt(rng, N):
    V = rng.uniform(-1,1,(N,2))
    for _ in range(500):
        found=False
        for i in range(N):
            for j in range(i+2,N):
                if i==0 and j==N-1: continue
                if segs_cross(V[i],V[(i+1)%N],V[j],V[(j+1)%N]):
                    V[i+1:j+1]=V[i+1:j+1][::-1].copy(); found=True; break
            if found: break
        if not found: return V
    return None

def gen(rng, N, kind):
    if kind=='jstar':
        ang = 2*np.pi*(np.arange(N)+rng.uniform(-.3,.3,N))/N + rng.uniform(0,6.3)
        r = rng.uniform(0.15,1.0,N); return np.c_[r*np.cos(ang), r*np.sin(ang)]
    if kind=='twoopt': return two_opt(rng,N)
    if kind=='convex':
        ang = 2*np.pi*(np.arange(N)+rng.uniform(-.3,.3,N))/N
        return np.c_[np.cos(ang)*rng.uniform(.6,1), np.sin(ang)*rng.uniform(.6,1)]
def is_convex(V):
    N=len(V); s=[]
    for i in range(N):
        a=V[(i+1)%N]-V[i]; b=V[(i+2)%N]-V[(i+1)%N]; s.append(a[0]*b[1]-a[1]*b[0])
    return all(x>0 for x in s) or all(x<0 for x in s)

def run_poly(poly, seed, N, kind):
    diams = T.diameters(poly)
    nmax = sum(d['type']=='max' for d in diams); nmin = sum(d['type']=='min' for d in diams)
    nsad = sum(d['type']=='saddle' for d in diams)
    res = dict(seed=seed,N=N,kind=kind,ext=nmax+nmin,sad=nsad,ok=True,fails=[],pairs=[])
    if nmax+nmin != nsad: res['ok']=False; res['fails'].append('count')
    ends={}
    for k,Dm in enumerate(diams):
        Tp = T.start_point(poly,Dm)
        if Tp is None: res['ok']=False; res['fails'].append(('start',k)); continue
        r = T.trace(poly,Tp,diams)
        if r[0]!='end': res['ok']=False; res['fails'].append((k,list(map(str,r)))); continue
        j=r[1]; ends[k]=j; delta=r[2]
        if (delta>0)!=(diams[k]['type']!='saddle'): res['ok']=False; res['fails'].append(('startsign',k,diams[k]['type'],delta))
        a,b = diams[k]['type']=='saddle', diams[j]['type']=='saddle'
        res['pairs'].append((k,j,diams[k]['type']+'/'+diams[k]['kind'],diams[j]['type']+'/'+diams[j]['kind']))
        if a==b or j==k: res['ok']=False; res['fails'].append(('pair',k,j,diams[k]['type'],diams[j]['type']))
    for k,j in ends.items():
        if ends.get(j)!=k: res['ok']=False; res['fails'].append(('noninvolution',k,j))
    return res

def one(args):
    seed,N,kind = args
    rng = np.random.default_rng(seed*1000+N)
    poly=None
    for att in range(5000):
        V = gen(rng,N,kind)
        if V is None: continue
        if rng.random()<0.5: V=V[::-1].copy()
        if kind=='convex' and not is_convex(V): continue
        p = T.Poly(V)
        if T.generic_ok(p): poly=p; break
    if poly is None: return dict(seed=seed,N=N,kind=kind,status='generic')
    V=poly.V
    t0=time.time()
    try: r = run_poly(poly, seed, N, kind)
    except Exception as ex: return dict(seed=seed,N=N,kind=kind,status='exc',msg=repr(ex))
    r['status']='ok' if r['ok'] else 'FAIL'; r['time']=time.time()-t0; r['V']=V.tolist(); r['cw']=bool(np.sum(V[:,0]*np.roll(V[:,1],-1)-np.roll(V[:,0],-1)*V[:,1])<0)
    r['convex']=is_convex(V); return r

if __name__=='__main__':
    from multiprocessing import Pool
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]
    kinds=sys.argv[4].split(',') if len(sys.argv)>4 else ['jstar','twoopt','convex']
    jobs=[(s,N,k) for s in range(lo,hi) for N in range(3,11) for k in kinds]
    res=[]; t0=time.time()
    with Pool(14) as p:
        for r in p.imap_unordered(one,jobs,chunksize=1):
            res.append(r)
            if r['status']=='FAIL': print('FAIL',r['seed'],r['N'],r['kind'],r['fails'][:3],flush=True)
            if r['status']=='exc': print('EXC',r['seed'],r['N'],r['kind'],r['msg'],flush=True)
            if len(res)%100==0: print(len(res),'/',len(jobs),round(time.time()-t0),'s',flush=True)
    json.dump(res,open(out,'w'))
    from collections import Counter
    print(Counter(r['status'] for r in res))
