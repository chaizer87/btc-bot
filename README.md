# btc-bot

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/chaizer87/btc-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/chaizer87/btc-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A Donchian breakout bot trading Coinbase Wrapped BTC (cbBTC) against USDC,
one-minute bars, long only, $1,000 of paper money. Entered in make.fun's
"Race a BTC trading bot live for 24 hours".

## Strategy

- **Entry:** the close breaks above the highest close of the previous 240
  bars (a 4-hour high). Buys with all available cash.
- **Scale-out:** once the position is worth 2.5% over its cost, sell half of
  it to lock in part of the move.
- **Exit:** the close falls below the lowest close of the previous 180 bars
  (a 3-hour low). Sells the whole remaining position.

A full round trip costs about 40 bps at full size (4 bps fee each way, 2 bps
slippage each way, ~15 bps of pool impact each way at the dev window's
depth), while 1-minute noise is only ~7 bps, so fast signals just pay fees.
A slow 4h/3h channel trades a few times a day, rides the trend, and sits out
downtrends instead of catching falling knives.

Dev-window result (offline replay with the harness's exact fill math):
net PnL about +$24 on $1,000, 5 trades, max drawdown under 1%.

## Run it

```sh
python3 -P -s main.py
```

Standard library only. Deterministic: integer math on closes only — no clock,
no environment, no randomness, no network, no files.

---

<sub>Entered on [make.fun](https://make.fun/?ref=1j9gn8a9&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
