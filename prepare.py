# Pump Afterlife - step 1: build the launch cohort from our own Solana recorders.
# Input (D:/afterlife-data): pp/new-*.jsonl = every pump.fun create seen on-chain / via PumpPortal (4-14.12),
# pp/mig-*.jsonl = every graduation (bonding curve -> PumpSwap), coinrec/*.jsonl = snapshots of new coins at
# +2 min / +10 min / +1 h / +6 h / +24 h (12-14.12).
# Output data/launches.csv (one row per mint, first time seen) and data/sample.csv (stratified random sample per
# launch day for the Coingecko lookup: up to 2,500 per day + every graduated coin).
import json, glob, csv, random, collections, os, time
random.seed(7)
D = os.environ.get('RAW_DIR', 'D:/afterlife-data'); OUT = os.path.join(os.path.dirname(__file__), 'data')
L = {}
for f in sorted(glob.glob(f'{D}/pp/new-*.jsonl')):
    for l in open(f, encoding='utf-8', errors='ignore'):
        try: r = json.loads(l)
        except Exception: continue
        m = r.get('mint')
        if not m or m in L: continue
        L[m] = {'mint': m, 't': int(r['t'] / 1000), 'creator': r.get('creator', ''), 'dev_sol': r.get('solAmount') or 0,
                'name': (r.get('name') or '')[:40], 'symbol': (r.get('symbol') or r.get('sym') or '')[:20], 'grad_t': ''}
G = {}
for f in sorted(glob.glob(f'{D}/pp/mig-*.jsonl')):
    for l in open(f, encoding='utf-8', errors='ignore'):
        try: r = json.loads(l)
        except Exception: continue
        m = r.get('mint')
        if m and m not in G: G[m] = int(r['t'] / 1000)
for m, t in G.items():
    if m in L: L[m]['grad_t'] = t
day = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t))
by = collections.defaultdict(list)
for r in L.values(): by[day(r['t'])].append(r)
# full launch days only (recorder ran all day): 05-12.12; 04.12 started mid-day, 13-14.12 partial
cnt = collections.Counter(creator for r in L.values() for creator in [r['creator']])
for r in L.values(): r['creator_launches'] = cnt[r['creator']]
os.makedirs(OUT, exist_ok=True)
F = ['mint', 't', 'creator', 'dev_sol', 'name', 'symbol', 'grad_t', 'creator_launches']
with open(f'{OUT}/launches.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, F); w.writeheader(); w.writerows(L.values())
S = []
for d, rs in sorted(by.items()):
    grads = [r for r in rs if r['grad_t']]; rest = [r for r in rs if not r['grad_t']]
    pick = grads + random.sample(rest, min(2500, len(rest)))
    for r in pick: S.append({**r, 'day': d, 'sample_w': (len(rest) / min(2500, len(rest))) if not r['grad_t'] and rest else 1.0})
    print(d, 'launches', len(rs), 'graduated', len(grads), f'({len(grads)/len(rs)*100:.2f}%)', 'sampled', len(pick))
with open(f'{OUT}/sample.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, F + ['day', 'sample_w']); w.writeheader(); w.writerows(S)
print('total launches', len(L), 'graduations matched', sum(1 for r in L.values() if r['grad_t']), 'of', len(G), '| sample', len(S))
