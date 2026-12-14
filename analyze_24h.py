# Pump Afterlife - the first 24 hours (coinrec snapshots of every new pump.fun coin at +2 min / +10 min / +1 h / +6 h / +24 h,
# 12-14.12). 'Alive' at an age = it traded in the hour before that snapshot (v1h >= $50). Which launch-time signals
# predict being alive at 24 h? Output data/first24h.json for the site.
import json, glob, collections, statistics as st, os
HERE = os.path.dirname(os.path.abspath(__file__))
C = collections.defaultdict(dict)
for f in sorted(glob.glob(os.environ.get('RAW_DIR', 'D:/afterlife-data') + '/coinrec/*.jsonl')):
    for l in open(f, encoding='utf-8', errors='ignore'):
        try: r = json.loads(l)
        except Exception: continue
        if r.get('k') != 'snap' or not r['mint'].endswith('pump'): continue
        C[r['mint']][r['ageS']] = r
AGES = [(120, '2 min'), (600, '10 min'), (3600, '1 h'), (21600, '6 h'), (86400, '24 h')]
full = {m: s for m, s in C.items() if 120 in s and 86400 in s}
print('coins with a +2 min snapshot', sum(1 for s in C.values() if 120 in s), '| with +2 min and +24 h', len(full))
alive = lambda r: (r.get('v1h') or 0) >= 50
out = {'n': len(full), 'curve': [], 'signals': {}}
for a, lab in AGES:
    rs = [s[a] for s in full.values() if a in s]
    al = sum(1 for r in rs if alive(r)); mc = [r.get('mcap') or 0 for r in rs]
    big = sum(1 for x in mc if x >= 30000); bigger = sum(1 for x in mc if x >= 100000)
    out['curve'].append({'age': lab, 'n': len(rs), 'alive_pct': al / len(rs) * 100, 'mcap_med': st.median(mc), 'over30k_pct': big / len(rs) * 100, 'over100k_pct': bigger / len(rs) * 100})
    print(f'{lab:6} n{len(rs):6} traded last hour {al/len(rs)*100:5.1f}% | mcap median ${st.median(mc):,.0f} | >= $30k {big/len(rs)*100:5.2f}% | >= $100k {bigger/len(rs)*100:5.2f}%')
def split(name, fn, buckets):
    res = []
    for lab, test in buckets:
        g = [s for s in full.values() if test(fn(s))]
        if len(g) < 30: continue
        res.append({'group': lab, 'n': len(g), 'alive24_pct': sum(1 for s in g if alive(s[86400])) / len(g) * 100,
                    'over30k24_pct': sum(1 for s in g if (s[86400].get('mcap') or 0) >= 30000) / len(g) * 100})
    out['signals'][name] = res
    print('\n' + name); [print(f"  {x['group']:24} n{x['n']:6}  alive at 24 h {x['alive24_pct']:5.1f}%  >= $30k at 24 h {x['over30k24_pct']:5.2f}%") for x in res]
first = lambda s: s[120]
split('Socials at launch', lambda s: (bool(first(s).get('twitter')), bool(first(s).get('website'))),
      [('no X, no website', lambda v: v == (False, False)), ('X only', lambda v: v == (True, False)), ('website only', lambda v: v == (False, True)), ('X + website', lambda v: v == (True, True))])
split('Creator buy at launch (SOL)', lambda s: first(s).get('devBuySol') or 0,
      [('0 (no buy)', lambda v: v == 0), ('< 0.1', lambda v: 0 < v < 0.1), ('0.1 - 0.5', lambda v: 0.1 <= v < 0.5), ('0.5 - 2', lambda v: 0.5 <= v < 2), ('2 - 10', lambda v: 2 <= v < 10), ('>= 10', lambda v: v >= 10)])
split('Traded volume in the first 10 min', lambda s: (s.get(600) or {}).get('v1h') or 0,
      [('< $100', lambda v: v < 100), ('$100 - 1k', lambda v: 100 <= v < 1000), ('$1k - 10k', lambda v: 1000 <= v < 10000), ('$10k - 50k', lambda v: 10000 <= v < 50000), ('>= $50k', lambda v: v >= 50000)])
split('Holders at 10 min', lambda s: (s.get(600) or {}).get('holders'),
      [('unknown', lambda v: v is None), ('1 - 5', lambda v: v is not None and v <= 5), ('6 - 20', lambda v: v is not None and 6 <= v <= 20), ('21 - 100', lambda v: v is not None and 21 <= v <= 100), ('> 100', lambda v: v is not None and v > 100)])
split('Top-10 holders share at 10 min', lambda s: (s.get(600) or {}).get('top10'),
      [('unknown', lambda v: v is None), ('< 20%', lambda v: v is not None and v < 20), ('20 - 40%', lambda v: v is not None and 20 <= v < 40), ('40 - 60%', lambda v: v is not None and 40 <= v < 60), ('>= 60%', lambda v: v is not None and v >= 60)])
json.dump(out, open(f'{HERE}/data/first24h.json', 'w'), indent=1)
