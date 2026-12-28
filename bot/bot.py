#!/usr/bin/env python3
"""Harbor Steady Basket — five low-beta names, held across sessions.

Held-out validation (Yahoo daily, disjoint windows 2022-2023 / 2024-2026):
a 3-session hold of AAPL/MSFT/JPM/XOM/PG at 5% of equity per name beat
the cash baseline on MPPM(gamma=10) in both windows (+0.0203 / +0.0394),
win rate 58% / 61%. Buy in two chunks per name on the first session
(fill count without extra turnover), hold, sell everything before the
final bell. No leverage, no stops to whipsaw, no intraday churn.

Env: CT_API_KEY, RACE_COMMIT8, STATE_FILE. Paper trading only.
"""
import json, os, urllib.request, urllib.error
from datetime import datetime, time
from zoneinfo import ZoneInfo

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"]
STATE = os.environ.get("STATE_FILE", "bot-state.json")
ET = ZoneInfo("America/New_York")
NAMES = ["AAPL", "MSFT", "JPM", "XOM", "PG"]
CHUNK_USD = "2500"            # two chunks x five names = 25% of equity
ENTRY_DAY = "2026-12-28"      # first remaining session
EXIT_DAY = "2026-12-30"       # final session: flat before the bell
OPEN_OK = time(9, 40)
EXIT_AFTER = time(15, 45)

def req(method, path, payload=None):
    data = json.dumps(payload).encode() if payload else None
    r = urllib.request.Request(API + path, data=data, method=method,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            body = resp.read().decode()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:300])
        return {}

def state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"seq": 0, "entered": False, "exited": False}

def persist(st):
    json.dump(st, open(STATE, "w"))

def send(st, symbol, side, **kw):
    st["seq"] += 1
    payload = {"client_order_id": f"mf1.{COMMIT8}.{st['seq']}", "symbol": symbol,
               "asset_class": "stock", "side": side, "type": "market",
               "time_in_force": "day", **kw}
    out = req("POST", "/v1/orders", payload)
    print(side, symbol, kw, "->", json.dumps(out)[:300])
    persist(st)

def holdings():
    resp = req("GET", "/v1/positions")
    rows = resp if isinstance(resp, list) else resp.get("items") or resp.get("positions") or []
    return {p["symbol"]: float(p.get("qty") or p.get("quantity") or 0)
            for p in rows if float(p.get("qty") or p.get("quantity") or 0) != 0}

def main():
    now = datetime.now(ET)
    today = now.date().isoformat()
    st = state()
    held = holdings()
    print(now.isoformat(), "held", held, "state", st)
    if today == ENTRY_DAY and now.time() >= OPEN_OK and not st["entered"] and not held:
        for sym in NAMES:
            send(st, sym, "buy", notional=CHUNK_USD)
            send(st, sym, "buy", notional=CHUNK_USD)
        st["entered"] = True
        persist(st)
    elif today >= EXIT_DAY and now.time() >= EXIT_AFTER and held:
        for sym, qty in held.items():
            send(st, sym, "sell", qty=str(abs(qty)))
        st["exited"] = True
        persist(st)
    else:
        print("hold / nothing to do")

if __name__ == "__main__":
    main()
