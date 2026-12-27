# Live runner: reads key from env only (never commit keys), places tagged
# paper orders on predicted.gg. Run every 4h; idempotent via client_order_id
# sequence persisted in state.json beside this file.
import json, os, urllib.request
import strategy

BASE = "https://predicted.gg"
KEY = os.environ["PREDICTED_API_KEY"]
COMMIT8 = os.environ.get("COMMIT8", "00000000")
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
OKX = {"BTC-PERP.HYPERLIQUID": "BTC-USDT-SWAP", "ETH-PERP.HYPERLIQUID": "ETH-USDT-SWAP",
       "SOL-PERP.HYPERLIQUID": "SOL-USDT-SWAP"}

def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def closes(sym):
    url = f"https://www.okx.com/api/v5/market/candles?instId={OKX[sym]}&bar=4H&limit=60"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        rows = json.loads(r.read())["data"]
    return [float(x[4]) for x in reversed(rows)]  # oldest first

def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"n": 1}
    acct = call("GET", "/v1/account")
    equity = float(acct.get("equity_usd") or acct.get("equity") or 100000)
    pos = call("GET", "/v1/positions")
    positions, marks, avg = {}, {}, {}
    for p in pos.get("positions", pos if isinstance(pos, list) else []):
        sym = p.get("symbol")
        if sym in strategy.UNIVERSE:
            positions[sym] = float(p.get("value_usd") or 0)
            if p.get("mark_price"): marks[sym] = float(p["mark_price"])
            if p.get("avg_entry_price"): avg[sym] = float(p["avg_entry_price"])
    orders = strategy.plan(positions, equity, {s: closes(s) for s in strategy.UNIVERSE},
                           marks, avg, COMMIT8, state["n"])
    for o in orders:
        print(call("POST", "/v1/orders", o))
        state["n"] += 1
    json.dump(state, open(STATE, "w"))
    print(f"placed {len(orders)} orders")

if __name__ == "__main__":
    main()
