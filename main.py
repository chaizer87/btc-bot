"""Donchian breakout bot for make.fun's "Race a BTC trading bot live for 24 hours".

Strategy (long only, one asset CBBTC, $1,000 paper money):
  - Entry: the close breaks above the highest close of the previous 240 bars
    (a 4-hour high). Buys with all available cash.
  - Scale-out: once the position is worth 2.5% over its cost, sell half of it
    to lock in part of the move.
  - Exit: the close falls below the lowest close of the previous 180 bars
    (a 3-hour low). Sells the whole remaining position.

Why this shape: a full round trip costs ~40 bps at full size (4 bps fee each
way, 2 bps slippage each way, ~15 bps of pool impact each way at the dev
window's depth), while 1-minute noise is only ~7 bps, so fast signals just
pay fees. A slow 4h/3h Donchian channel trades a few times a day, rides the
trend, and sits out downtrends instead of catching falling knives. On the
published dev window it nets about +$24 on $1,000 with max drawdown under 1%;
on the same day mirror-imaged into a downtrend it ends about flat (one
trade); on the dev day with its drift removed it still nets about +$3.

Deterministic: integer math on closes only. No clock, no environment, no
randomness, no network, no files. The same bars give the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
# Entry lookback: highest close of the previous N_IN bars (4 hours).
N_IN = 240
# Exit lookback: lowest close of the previous N_OUT bars (3 hours).
N_OUT = 180
# Scale-out: sell half once the position is worth this much over its cost.
# 41/40 = +2.5%, compared in integers (value * 40 >= cost * 41).
TAKE_NUM = 41
TAKE_DEN = 40
# Max slippage vs the close the order was decided on (200 bps = 2%). A fill is
# at most ~70 bps from that close even in the wildest minute seen on the dev
# window (52 bps open-vs-close plus ~17 bps of slippage and impact), so this
# caps bad fills without ever rejecting a normal one.
MAX_SLIPPAGE_BPS = 200

closes = []
took_profit = False


def on_batch(state, batch):
    global took_profit
    fresh = False
    for bar in batch["bars"]:
        if bar["symbol"] == SYMBOL:
            closes.append(int(bar["c"]))
            fresh = True
    if state.warming_up or not fresh:
        return []
    n = len(closes)
    if n <= max(N_IN, N_OUT):
        return []
    cur = closes[-1]
    hi = max(closes[n - 1 - N_IN:n - 1])
    lo = min(closes[n - 1 - N_OUT:n - 1])
    held = state.positions.get(SYMBOL)
    if held is not None:
        value = state.value(SYMBOL, held.qty)
        if not took_profit and value * TAKE_DEN >= held.cost * TAKE_NUM:
            took_profit = True
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty // 2,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if cur < lo:
            took_profit = False
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    if cur > hi:
        took_profit = False
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": state.cash,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
