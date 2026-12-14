# Pump Afterlife - where are they now? Joins the launch sample (our on-chain recorders) with the Coingecko snapshot.
# Every graduated coin is in the sample (weight 1); non-graduated coins are a random 2,500 per launch day, weighted up to
# the day's full count, so percentages describe ALL launches. Definitions (from the Coingecko snapshot):
#   alive    = 24 h volume >= $100 (someone still trades it)
#   valuable = FDV >= $30k
#   thriving = FDV >= $100k and 24 h volume >= $10k
# Output data/now.json for the site.
import csv, json, os, collections, time, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
S = {r['mint']: r for r in csv.DictReader(open(f'{HERE}/data/sample.csv', encoding='utf-8'))}
CG = {}
for l in open(f'{HERE}/data/cg_now.jsonl'):
    r = json.loads(l); CG[r['mint']] = r
snap = st.median(r['snap_t'] for r in CG.values())
rows = []
for m, s in S.items():
    if not m.endswith('pump') or m not in CG: continue
    c = CG[m]; vol = c.get('vol24') or 0; fdv = c.get('fdv') or 0
    rows.append({'day': s['day'], 'age_d': (snap - int(s['t'])) / 86400, 'w': float(s['sample_w']), 'grad': bool(s['grad_t']),
                 'dev': float(s['dev_sol'] or 0), 'cl': int(s['creator_launches']), 'found': c['found'],
                 'alive': vol >= 100, 'valuable': fdv >= 30000, 'thriving': fdv >= 100000 and vol >= 10000, 'fdv': fdv, 'vol': vol})
print('rows', len(rows), 'found by Coingecko', sum(r['found'] for r in rows), 'snapshot', time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(snap)))
def agg(rs):
    W = sum(r['w'] for r in rs)
    return {'n': len(rs), 'weight': W, **{k: sum(r['w'] for r in rs if r[k]) / W * 100 for k in ('alive', 'valuable', 'thriving')}} if W else None
out = {'snapshot_utc': time.strftime('%Y-%m-%d %H:%M', time.gmtime(snap)), 'by_day': [], 'grad': {}, 'dev': [], 'creator': []}
print('\nBY LAUNCH DAY (all launches, weighted):')
for d in sorted({r['day'] for r in rows}):
    g = [r for r in rows if r['day'] == d]; a = agg(g); ag = agg([r for r in g if r['grad']]); an = agg([r for r in g if not r['grad']])
    age = st.median(r['age_d'] for r in g)
    out['by_day'].append({'day': d, 'age_d': age, 'all': a, 'grad': ag, 'nongrad': an})
    print(f"  {d} age {age:4.1f} d | all: alive {a['alive']:5.2f}% valuable {a['valuable']:5.2f}% thriving {a['thriving']:5.3f}% | graduated n{ag['n'] if ag else 0}: alive {ag['alive'] if ag else 0:5.1f}% valuable {ag['valuable'] if ag else 0:5.1f}% thriving {ag['thriving'] if ag else 0:5.2f}% | not graduated: alive {an['alive']:5.2f}%")
old = [r for r in rows if r['age_d'] >= 3]
for lab, f in (('graduated', lambda r: r['grad']), ('not graduated', lambda r: not r['grad'])):
    out['grad'][lab] = agg([r for r in old if f(r)])
print('\nAGE >= 3 DAYS:', {k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in out['grad'].items()})
for lab, lo, hi in (('0', 0, 1e-9), ('< 0.1', 1e-9, 0.1), ('0.1 - 0.5', 0.1, 0.5), ('0.5 - 2', 0.5, 2), ('2 - 10', 2, 10), ('>= 10', 10, 1e9)):
    a = agg([r for r in old if lo <= r['dev'] < hi])
    if a: out['dev'].append({'group': lab, **a}); print(f"  creator buy {lab:10} SOL n{a['n']:5}: alive {a['alive']:5.2f}% valuable {a['valuable']:5.2f}% thriving {a['thriving']:5.3f}%")
for lab, lo, hi in (('1 (first coin)', 1, 2), ('2 - 5', 2, 6), ('6 - 20', 6, 21), ('21 - 100', 21, 101), ('> 100', 101, 1e9)):
    a = agg([r for r in old if lo <= r['cl'] < hi])
    if a: out['creator'].append({'group': lab, **a}); print(f"  creator launches {lab:14} n{a['n']:5}: alive {a['alive']:5.2f}% valuable {a['valuable']:5.2f}% thriving {a['thriving']:5.3f}%")
# serial creators: share of all launches
L = list(csv.DictReader(open(f'{HERE}/data/launches.csv', encoding='utf-8') if os.path.exists(f'{HERE}/data/launches.csv') else __import__('gzip').open(f'{HERE}/data/launches.csv.gz', 'rt', encoding='utf-8')))
cl = collections.Counter(r['creator'] for r in L if r['mint'].endswith('pump'))
tot = sum(cl.values()); top = sorted(cl.values(), reverse=True)
out['creators'] = {'launches': tot, 'creators': len(cl), 'share_by_100plus': sum(v for v in cl.values() if v > 100) / tot * 100,
                   'share_top100_wallets': sum(top[:100]) / tot * 100, 'max_one_wallet': top[0], 'single_launch_creators_pct': sum(1 for v in cl.values() if v == 1) / len(cl) * 100}
print('\nCREATORS:', out['creators'])
json.dump(out, open(f'{HERE}/data/now.json', 'w'), indent=1)
