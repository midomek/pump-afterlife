# Pump Afterlife - step 2: where is every sampled coin NOW? Coingecko onchain API (tokens/multi, 30 addresses per call):
# liquidity (total_reserve_in_usd), 24h volume, FDV, price, launchpad graduation status. Key from env COINGECKO_API_KEY
# or C:/Users/fniem/.ssh/coingecko.txt (never committed). 4 parallel requests, well under the 500/min limit.
# Output data/cg_now.jsonl: {'mint', 'snap_t', 'found', 'liq', 'vol24', 'fdv', 'price', 'grad_pct', 'completed'}
import csv, json, os, time, urllib.request, urllib.error, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get('COINGECKO_API_KEY') or open(os.path.expanduser('~/.ssh/coingecko.txt')).read().strip()
rows = list(csv.DictReader(open(f'{HERE}/data/sample.csv', encoding='utf-8')))
OUT = f'{HERE}/data/cg_now.jsonl'
done = set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['mint'])
todo = [r['mint'] for r in rows if r['mint'] not in done]
print('to fetch', len(todo), flush=True)
def get(u):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'x-cg-pro-api-key': KEY, 'accept': 'application/json'}), timeout=30) as h: return json.load(h)
        except urllib.error.HTTPError as e:
            time.sleep(5 * (k + 1)) if e.code == 429 else time.sleep(2)
        except Exception: time.sleep(3)
    return None
f = open(OUT, 'a')
import threading
from concurrent.futures import ThreadPoolExecutor
lock = threading.Lock(); cnt = [0]
def one(b):
    snap = int(time.time())
    j = get('https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/multi/' + ','.join(b))
    if j is None: return  # retried on the next run
    seen = {}
    num = lambda v: float(v) if v not in (None, '') else None
    for x in j.get('data', []):
        a = x['attributes']; lp = a.get('launchpad_details') or {}
        seen[a['address']] = {'liq': num(a.get('total_reserve_in_usd')), 'vol24': num((a.get('volume_usd') or {}).get('h24')), 'fdv': num(a.get('fdv_usd')),
                              'price': num(a.get('price_usd')), 'grad_pct': lp.get('graduation_percentage'), 'completed': lp.get('completed')}
    with lock:
        for m in b: f.write(json.dumps({'mint': m, 'snap_t': snap, 'found': m in seen, **seen.get(m, {})}) + '\n')
        f.flush(); cnt[0] += 1
        if cnt[0] % 100 == 0: print(time.strftime('%H:%M:%S'), cnt[0] * 30, 'of', len(todo), flush=True)
# 4 parallel requests (~4 s latency each) = ~60 calls/min, far under the 500/min plan limit
with ThreadPoolExecutor(4) as ex: list(ex.map(one, [todo[i:i + 30] for i in range(0, len(todo), 30)]))
print('done', flush=True)
