# CPA Profit Ops

**An Agent Skill for media buyers who get paid per lead, not per click. Profit and ROI
by campaign, country, account and operator, computed from payouts instead of platform
metrics. Plus account triage and break-even CPL.**

[![License: MIT](https://img.shields.io/badge/License-MIT-2ea44f.svg)](LICENSE)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
![Zero dependencies](https://img.shields.io/badge/dependencies-0-6E56CF)
![Meta + Google](https://img.shields.io/badge/Meta%20%2B%20Google-CPA%20%2F%20lead%20gen-0866FF)

```bash
npx skills add Hiberius/cpa-profit-ops
```

Works with Claude Code, Claude Desktop, Codex, Cursor, Windsurf, OpenClaw and anything
else that reads a `SKILL.md`.

---

## The problem

Meta and Google know what you spent and how many leads they delivered. They do not know
what a lead is worth to you. So the dashboard cannot tell you the only thing that
matters:

```
profit = leads x payout(country) - spend
```

Every paid-media skill on the market audits the platform. This one audits the business.

## Ten seconds

```bash
python3 scripts/profit.py rank perf.csv --payouts payouts.csv --fx fx.csv --by country
```

```
COUNTRY                     LEADS      SPEND    REVENUE     PROFIT     ROI%      CPL  CUR
IT                             41     310.00     594.50     284.50     91.8     7.56  EUR
FR                             67     876.30    1139.00     262.70     30.0    13.08  EUR
MA                            214     390.25     449.40      59.15     15.2     1.82  USD
AE                             31     240.00     210.80     -29.20    -12.2     7.74  USD
BE                              7     120.00       0.00    -120.00   -100.0    17.14  EUR  <- incomplete

Incomplete rows are ranked on the revenue that could be computed.
Profit shown is a floor, not the number:
  BE: no payout set for BE
```

Same data, account triage:

```
[CRITICAL] BM1 - Scale  spend 630.25 USD  leads 245  CPL 2.57
    critical AE: CPL 7.74 above payout 6.80, losing 0.94 USD per lead
    warning  MA: CPL 1.82 within 15% of the 2.10 payout, margin nearly gone
```

The account's blended CPL is 2.57 and looks like a disaster. Split by country, one geo
is fine and one is bleeding. **Blended CPL hides the loser inside the winner** — that
rule is the difference between cutting the right campaign and cutting the wrong one.

## What it does

| Command | What you get |
|---|---|
| `rank` | Profit, ROI, revenue and CPL by country, campaign, account or operator. Never sums across currencies. |
| `health` | Account triage: disabled, spend cap reached, low headroom, spending with no leads, CPL above payout, per country. |
| `breakeven` | Break-even and target CPL from the payout, the accepted-lead rate and your margin. |

## The three currency rules

Spend is in the ad account's currency, the payout is in the network's. Break any of
these and you get a number that looks authoritative and is wrong:

1. Convert the **payout** into the row's currency. Never convert spend.
2. Currency is part of the group key. EUR and USD rows are never summed.
3. A missing payout and a missing FX rate are **different** failures. Reporting both as
   zero revenue turns a configuration gap into a fake loss.

## Documentation

- [`SKILL.md`](SKILL.md) — the skill itself, what the agent reads
- [`references/profit-math.md`](references/profit-math.md) — formulas, deal types, ROI vs ROAS vs MER, aggregation rules
- [`references/account-health.md`](references/account-health.md) — every triage state with thresholds and what to do
- [`references/cpl-benchmarks.md`](references/cpl-benchmarks.md) — how to build benchmarks from your own reconciled data, geo tiering, what actually moves CPL
- [`references/campaign-naming.md`](references/campaign-naming.md) — the convention that makes per-operator and per-geo reporting possible, and how to migrate to it

## Input format

Flat CSV. Only `country,currency,spend,leads` are required; every other column adds a
dimension you can rank by. Working examples in [`templates/`](templates/).

## Not in scope

E-commerce ROAS work where the platform sees the revenue, brand campaigns, and platform
mechanics like bidding and audience setup. This skill is about the money, not the buttons.

## License

MIT. No network calls, no telemetry, no dependencies.
