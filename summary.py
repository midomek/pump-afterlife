# Pump Afterlife - headline numbers for the site (data/summary.json).
import csv, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
L = [r for r in csv.DictReader(open(f'{HERE}/data/launches.csv', encoding='utf-8') if os.path.exists(f'{HERE}/data/launches.csv') else __import__('gzip').open(f'{HERE}/data/launches.csv.gz', 'rt', encoding='utf-8')) if r['mint'].endswith('pump')]
full = [r for r in L if '2026-12-05' <= time.strftime('%Y-%m-%d', time.gmtime(int(r['t']))) <= '2026-12-12']
g = sum(1 for r in full if r['grad_t'])
now = json.load(open(f'{HERE}/data/now.json')); f24 = json.load(open(f'{HERE}/data/first24h.json'))
s = {'launches': len(L), 'first': time.strftime('%d %b', time.gmtime(min(int(r['t']) for r in L))), 'last': time.strftime('%d %b', time.gmtime(max(int(r['t']) for r in L))),
     'per_day': len(full) / 8, 'grad_pct': g / len(full) * 100, 'alive_3d_nongrad': now['grad']['not graduated']['alive'], 'alive_3d_grad': now['grad']['graduated']['alive'],
     'thriving_3d_grad': now['grad']['graduated']['thriving'], 'trade_6h': f24['curve'][3]['alive_pct'], 'trade_24h': f24['curve'][4]['alive_pct'], 'n24': f24['n'],
     'snapshot_utc': now['snapshot_utc'], **{'cr_' + k: v for k, v in now['creators'].items()}}
json.dump(s, open(f'{HERE}/data/summary.json', 'w'), indent=1); print(s)
