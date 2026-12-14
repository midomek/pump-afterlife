# Pump Afterlife 🪦

**What really happens to a pump.fun coin after launch?** We recorded every coin launched on pump.fun for 11 days straight from the Solana chain (314,066 coins), followed thousands of them through their first day, and then checked where every one of them is today with the CoinGecko API.

The answer is a graveyard. Then we turned it into two tools: **check any coin** against the odds of its cohort, and **scan any wallet** to see how many of its tokens are already dead.

**Live site:** https://midomek.github.io/pump-afterlife/ · **Demo video:** https://youtu.be/Yqi9AbnL6Bo

![Pump Afterlife hero](shots/hero.png)

## What we found

| | |
|---|---|
| New pump.fun coins per day | **~34,000** |
| Ever graduate to a real pool (PumpSwap) | **1.8%** |
| Still trading **6 hours** after launch | **0.9%** |
| Non-graduated coins alive after **3+ days** | **0.15%** (about 1 in 660) |
| Graduated coins alive after 3+ days / thriving | **5.9%** / **0.27%** |
| Launches made by wallets that launched **100+ coins** | **48%** |
| Coins launched by **one** wallet in 11 days | **2,259** |

1. **The first day is a cliff, not a curve.** About 69% of new coins see some trading in their first hour (mostly their own launch trades). Six hours later, 0.9% are still trading; at 24 hours, 0.4%. The median coin's market cap never moves from its launch price (~$1,600): most coins are never bought by anyone but their creator.
2. **Graduation helps, but it is not safety.** Graduated coins are ~39× more likely to be alive after 3 days, yet 94% of graduates are dead within days too, and only 0.27% are thriving (FDV ≥ $100k and ≥ $10k daily volume).
3. **Early money beats marketing.** Coins that trade $50k+ in their first 10 minutes are alive a day later 19% of the time; under $1k, essentially never. More than 20 holders at 10 minutes: ~11%. An X account plus a website: 1.1% (vs 0.1% with nothing). Socials are free to fake; real buyers are not.
4. **Surviving is not winning.** Buy those hyped coins (≥ $10k first-10-min volume, > 20 holders) at minute 10 and the median result is **−45% an hour later, −68% at 6 hours, −73% at 24 hours**; only 16% of buyers are up after an hour (n = 471). Ordinary coins mostly sit at their launch price. The early money is exit liquidity for whoever came first.
5. **Coin factories.** Almost half of all launches come from wallets that launched more than 100 coins, and just 100 wallets produce 22% of pump.fun. Their coins survive the least (0.07% after 3 days). A large creator buy at launch (10+ SOL) is the strongest launch-time signal: 2.0% alive after 3+ days, about 8× the average launch (0.26%).

![Where are they now](shots/survival.png)
![Surviving is not winning](shots/hype.png)

## Who it is for

- **People who buy new memecoins**: before you buy, see how coins like this one usually end. Paste the address into *Check a coin*.
- **Anyone holding old memecoins**: *Your wallet's graveyard* shows how many of your tokens are dead, zombies (liquidity but no trading) or alive, with a one-click share line.
- **Writers and researchers** covering launchpads: a reproducible, weighted survival study with the raw launch list included.

![Your wallet's graveyard](shots/wallet.png)

## How CoinGecko API is used

CoinGecko data is the "afterlife" half of the study and powers both tools:

- **`cg_fetch.py`** calls the CoinGecko onchain API **`/onchain/networks/solana/tokens/multi/{addresses}`** (30 tokens per call, 4 parallel requests, ~1,200 calls) for 35,389 sampled coins: liquidity (`total_reserve_in_usd`), 24 h volume, FDV, price, and **`launchpad_details`** (graduation percentage, completed). This single snapshot decides which coins are alive, zombie or dead, by age and by group.
- **The website's tools** use **GeckoTerminal**, CoinGecko's public onchain API (no key in the browser): `/tokens/{address}?include=top_pools` for *Check a coin* (state, launchpad status, pool age) and `/tokens/multi/...` for the wallet scan.
- Data is attributed wherever it is shown, per the CoinGecko attribution guide.

## How Solana is used

- **Onchain launch data:** the launch list (every pump.fun create and every bonding-curve → PumpSwap migration, 3–14 Dec 2026) comes from our own recorders listening to the pump.fun program on Solana.
- **Wallet reading:** *Your wallet's graveyard* reads a wallet's Solana token balances (Jupiter's free balances endpoint, with Solana RPC `getTokenAccountsByOwner` as fallback), optionally after a read-only **Phantom** connect. Nothing is ever signed.

## Run it yourself

Requirements: Python 3.10+ (standard library only for the analysis), any static web server.

```bash
git clone https://github.com/midomek/pump-afterlife && cd pump-afterlife
cp .env.example .env            # put your CoinGecko API key in COINGECKO_API_KEY

# 1. (optional) take a fresh "where are they now" snapshot of the included sample
export COINGECKO_API_KEY=...     # Windows PowerShell: $env:COINGECKO_API_KEY="..."
rm -f data/cg_now.jsonl
python cg_fetch.py               # ~10 min, ~1,200 API calls
python analyze_now.py            # -> data/now.json
python summary.py                # -> data/summary.json

# 2. view the site
python -m http.server 8000       # open http://localhost:8000
```

Included data: `data/launches.csv.gz` (all 402,900 recorded launches; 314,066 pump.fun vanity addresses are used), `data/sample.csv` (the weighted sample), and the aggregated `data/*.json` the site reads. `prepare.py`, `analyze_24h.py` and `analyze_hype.py` rebuild the sample and the first-day table from the raw recorder files (`RAW_DIR`), which are too large for the repo.

## Method and limits

- **Weighting:** every graduated coin is included; non-graduated coins are a random 2,500 per launch day, weighted back to the day's total, so percentages describe *all* launches.
- **Alive** = at least $100 traded in the last 24 hours (CoinGecko snapshot, 14 Dec 2026 14:57 UTC). **Zombie** (tools only) = liquidity but no trading. FDV of an untraded coin is stale, so life is judged by volume.
- **First day:** our coin recorder snapshots about a quarter of new coins at +2 min / +10 min / +1 h / +6 h / +24 h (11,936 coins with the full day, 12–14 Dec). "Trading" there = volume in the hour before the snapshot.
- Ages run from 0.4 to 10.6 days; 30-day survival needs more time. A coin with $100 of volume can still be a dead project; this is a lower bound on death, not an upper one.

## Built during the hackathon

Everything in this repository (analysis, site, tools) was built in December 2026 for the Long Tail hackathon; the Solana recorders that produced the launch list were started on 3 December.

## License

MIT. Not financial advice: if anything, the opposite.
