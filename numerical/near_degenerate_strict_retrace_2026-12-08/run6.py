import sys, json
camp = sys.argv[1]; sys.argv = ['x', camp, '/dev/null']
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import resolve16 as R
if __name__ == '__main__':
    from multiprocessing import Pool
    data = [x for x in json.load(open(camp + '/results/rerun_of_22_failures_cut2e-6.json')) if x['first_ok'] is not None]
    with Pool(2) as pool: res = list(pool.imap_unordered(R.run, data))
    for r in res: print(r['seed'], r['N'], r['fam'], r['eps'], 'ok' if r['ok'] else 'FAIL', len(r['pairs']), r['fails'])
    json.dump(res, open('rerun6.json', 'w'))
