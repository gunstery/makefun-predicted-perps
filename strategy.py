# Steady crypto-perps paper strategy for predicted.gg, scored by MPPM(gamma=10).
# Gamma=10 punishes variance hard, so: tiny gross exposure, long-only trend
# filter, slow rebalance, hard trend-flip exit. Every race order is tagged
# mf1.<commit8>.<n> (100% tagged, >80% required).
UNIVERSE = ["BTC-PERP.HYPERLIQUID", "ETH-PERP.HYPERLIQUID", "SOL-PERP.HYPERLIQUID"]
TARGET_WEIGHT = 0.04        # 4% of equity per name, ~12% gross max, rest cash
MAX_TRADES_PER_RUN = 3
MIN_TRADE_USD = 300.0
STOP_PCT = 0.03             # exit a name if mark falls 3% below avg entry


def tag(commit8, n):
    return f"mf1.{commit8}.{n}"


def ema(values, period):
    if not values:
        return None
    k = 2.0 / (period + 1)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1 - k)
    return out


def trend_up(closes):
    """4h closes, oldest first. Long only when EMA20 > EMA50."""
    if len(closes) < 50:
        return False
    return ema(closes, 20) > ema(closes, 50)


def plan(positions, equity, closes_by_symbol, marks, avg_entry, commit8, start_n=1):
    """positions/marks/avg_entry: {symbol: usd_value/price/price}.
    Returns tagged market orders (notional USD) toward target weight,
    zero weight when trend is down or stop is hit."""
    orders, n = [], start_n
    for sym in UNIVERSE:
        if len(orders) >= MAX_TRADES_PER_RUN:
            break
        held = positions.get(sym, 0.0)
        stopped = (held > 0 and avg_entry.get(sym) and marks.get(sym)
                   and marks[sym] < avg_entry[sym] * (1 - STOP_PCT))
        target = equity * TARGET_WEIGHT if (trend_up(closes_by_symbol.get(sym, []))
                                            and not stopped) else 0.0
        diff = target - held
        if abs(diff) >= MIN_TRADE_USD:
            orders.append({"symbol": sym, "asset_class": "crypto",
                           "side": "buy" if diff > 0 else "sell",
                           "type": "market", "notional": f"{abs(diff):.2f}",
                           "time_in_force": "gtc",
                           "client_order_id": tag(commit8, n)})
            n += 1
    return orders


if __name__ == "__main__":
    up = [100 + i for i in range(60)]
    down = [200 - i for i in range(60)]
    closes = {UNIVERSE[0]: up, UNIVERSE[1]: up, UNIVERSE[2]: down}
    demo = plan({}, 100000, closes, {}, {}, "abcd1234")
    assert len(demo) == 2 and all(o["side"] == "buy" for o in demo)
    assert all(o["client_order_id"].startswith("mf1.abcd1234.") for o in demo)
    # stop-loss: held BTC, mark 4% below entry -> full exit order
    demo2 = plan({UNIVERSE[0]: 4000.0}, 100000, closes,
                 {UNIVERSE[0]: 96.0}, {UNIVERSE[0]: 100.0}, "abcd1234")
    assert demo2[0]["side"] == "sell" and demo2[0]["notional"] == "4000.00"
    print("perps strategy selftest ok", demo)
