"""Run resolve16's tracer on campaign polygons selected by status. usage: python run_subset.py CAMP STATUS out.json"""
import sys, json, importlib.util, collections
camp, status, outf = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ['x', camp, outf]
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import resolve16 as R
if __name__ == '__main__':
    from multiprocessing import Pool
    allp = json.load(open(camp + '/results/near_campaign_seeds_0_5.json'))
    data = [x for x in allp if x.get('status') == status or (status == 'all' and 'V' in x)]
    print(len(data), 'polygons with status', status, flush=True)
    res = []
    with Pool(2) as pool:
        for r in pool.imap_unordered(R.run, data, chunksize=1):
            res.append(r)
            print(len(res), r['seed'], r['N'], r['fam'], r['eps'], 'ok' if r['ok'] else 'FAIL', r['time'], flush=True)
            if not r['ok']: print('FAIL', r['seed'], r['N'], r['fam'], r['eps'], r['fails'], flush=True)
    json.dump(res, open(outf, 'w'))
    print('ok', sum(r['ok'] for r in res), 'of', len(res), '| traced ends', sum(len(r['pairs']) for r in res))
    print(collections.Counter(p[2].split('/')[0] + '->' + p[3].split('/')[0] for r in res for p in r['pairs']))
