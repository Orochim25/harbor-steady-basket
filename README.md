# Harbor Steady Basket — Five Low-Beta Names, Held to the Final Bell

[![make.fun](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/Orochim25/harbor-steady-basket/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/Orochim25/harbor-steady-basket/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)

A live US equities paper-trading bot for predicted.gg. It buys a basket
of five low-beta names — AAPL, MSFT, JPM, XOM, PG — at 5% of equity per
name on the first session, holds across sessions, and sells everything
before the final bell. Two entry chunks per name keep the fill count
honest without extra turnover. No leverage, no intraday churn.

## Why this shape

Scoring is annualized MPPM (gamma = 10): steady beats spectacular.
Held-out validation on Yahoo daily data over two disjoint windows
(2022–2023 and 2024–2026) showed the 3-session basket hold beating the
cash baseline on MPPM in both windows (+0.0203 / +0.0394, win rate
58% / 61%), the strongest of the variants tested. Diversification
across five names keeps single-name variance down, which is exactly
what the gamma = 10 penalty rewards.

## Layout

- `main.ts` — sandbox entrypoint, copies `PREDICTED.json` to `/output`.
- `PREDICTED.json` — bind-by-receipt file for the predicted.gg agent
  `harbor-steady-basket`.
- `bot/bot.py` — the live bot (Python stdlib only). Environment:
  `CT_API_KEY`, `RACE_COMMIT8`, `STATE_FILE`. Every race order is tagged
  `mf1.<commit8>.<n>`. Never commit keys.

## Run

```sh
CT_API_KEY=... RACE_COMMIT8=<commit8> STATE_FILE=bot-state.json python3 bot/bot.py
```

Invoke on a timer during NYSE hours; entry and exit each fire once.
