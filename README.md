# Steady Trend Perps Paper Bot

[make.fun bounty](https://make.fun/bounty/predicted-perps-week-01)

Low-exposure long-only trend strategy on BTC/ETH/SOL perpetuals for
predicted.gg paper trading. 4% target weight per name (~12% gross max),
4h EMA20>EMA50 trend filter, 3% stop from average entry, rebalance each run.
Designed for steady risk-adjusted return under MPPM(gamma=10).
Every race order tagged `mf1.<commit8>.<n>`.

- `strategy.py` — order planning (pure, self-tested)
- `runner.py` — live runner, API key from `PREDICTED_API_KEY` env only
- `main.py` — copies `PREDICTED.json` bind receipt to `/output/`

![make.fun](https://make.fun/badge/predicted-perps-week-01.svg)
![rank](https://make.fun/badge/predicted-perps-week-01/gunstery/makefun-predicted-perps/rank.svg)
![reward](https://make.fun/badge/predicted-perps-week-01/gunstery/makefun-predicted-perps/reward.svg)
