# Pump Afterlife - "surviving is not winning": what a buyer at +10 min gets from the coins with the best survival
# signal (>= $10k traded in the first 10 min and > 20 holders), vs all coins with >= $1k first-10-min volume.
# Return = market cap at +1 h / +6 h / +24 h over market cap at +10 min, minus a 2.5% round-trip cost (coinrec, 12-14.12).
import json, glob, collections, statistics as st, os
HERE = os.path.dirname(os.path.abspath(__file__))
C = collections.defaultdict(dict)
for f in sorted(glob.glob(os.environ.get('RAW_DIR', 'D:/afterlife-data') + '/coinrec/*.jsonl')):
    for l in open(f, encoding='utf-8', errors='ignore'):
        try: r = json.loads(l)
        except Exception: continue
        if r.get('k') == 'snap' and r['mint'].endswith('pump'): C[r['mint']][r['ageS']] = r
out = []
for H, lab in ((3600, '1 h'), (21600, '6 h'), (86400, '24 h')):
    g = {'hyped': [], 'base': []}
    for s in C.values():
        a, b = s.get(600), s.get(H)
        if not a or not b or not a.get('mcap') or b.get('mcap') is None: continue
        r = b['mcap'] / a['mcap'] * 0.975 - 1; v = a.get('v1h') or 0
        if v >= 1000: g['base'].append(r)
        if v >= 10000 and (a.get('holders') or 0) > 20: g['hyped'].append(r)
    row = {'h': lab, **{k: {'n': len(x), 'med': st.median(x) * 100, 'mean': st.mean(x) * 100, 'win': sum(y > 0 for y in x) / len(x) * 100} for k, x in g.items()}}
    out.append(row); print(row)
json.dump(out, open(f'{HERE}/data/hype.json', 'w'), indent=1)
