<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img alt="CPA Profit Ops: an Agent Skill computing profit, ROI and break-even CPL for affiliate and lead generation media buying on Meta and Google Ads" src="assets/hero-dark.svg" width="100%">
  </picture>
</p>

<h1 align="center">CPA Profit Ops</h1>

<p align="center"><b>Profit and ROI by country, campaign, ad account and operator, computed from real affiliate payouts instead of platform metrics. Plus ad account triage and break-even CPL for CPA and lead-gen media buying.</b></p>

<p align="center">
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-2ea44f.svg"></a>
  <img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-6E56CF">
  <img alt="No network calls" src="https://img.shields.io/badge/network-never-8f9bb8">
  <img alt="31 tests" src="https://img.shields.io/badge/tests-31%20passing-2ea44f">
</p>

<p align="center">
  <code>npx skills add Hiberius/cpa-profit-ops</code>
</p>

<p align="center">
  <sub>Works with Claude Code, Claude Desktop, Codex, Cursor, Windsurf, OpenClaw and
  anything else that reads a <code>SKILL.md</code>.</sub>
</p>

---


## The problem

Meta and Google know what you spent and how many leads they delivered. They do not know
what a lead is worth to you, so **no platform metric can tell you whether you made
money**. ROAS is blind on a CPA deal, CPL is meaningless without a payout next to it, and
a green dashboard on a lead-gen account is a statement about delivery, not about profit.

```
profit = leads x payout(country) - spend        computed inside ONE currency
ROI%   = profit / spend * 100
```

Every paid-media skill on the market audits the platform. This one audits the business.

## What it does

| Command | What you get |
|---|---|
| `rank` | Profit, ROI, revenue and CPL by country, campaign, account or operator. Never sums across currencies. |
| `health` | Account triage: disabled, spend cap reached, low headroom, spending with no leads, CPL above payout, per country. |
| `breakeven` | Break-even and target CPL from the payout, the accepted-lead rate and your margin. |


## How it works inside

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/diagram-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/diagram-light.svg">
    <img alt="How CPA Profit Ops works: payouts converted into the ad account currency, then profit, ranking, account triage and target CPL" src="assets/diagram-dark.svg" width="100%">
  </picture>
</p>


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

The account's blended CPL is 2.57 and looks like a disaster. Split by country, one geo is
fine and one is bleeding. **Blended CPL hides the loser inside the winner**, and that rule
is the difference between cutting the right campaign and cutting the wrong one.

## The three currency rules

Spend is in the ad account's currency, the payout is in the network's. Break any of these
and you get a number that looks authoritative and is wrong:

1. Convert the **payout** into the row's currency. Never convert spend, which is a fact.
2. Currency is part of the group key. EUR and USD rows are never summed.
3. A missing payout and a missing FX rate are **different** failures. Reporting both as
   zero revenue turns a configuration gap into a fake loss.

## Input format

Flat CSV. Only `country,currency,spend,leads` are required; every other column adds a
dimension you can rank by. Working examples in [`templates/`](templates/).

## Not in scope

E-commerce ROAS work where the platform sees the revenue, brand campaigns, and platform
mechanics like bidding and audience setup. This skill is about the money, not the buttons.


## Documentation

- [`SKILL.md`](SKILL.md) — the skill itself, what the agent reads
- [`references/profit-math.md`](references/profit-math.md) — formulas, deal types, ROI against ROAS and MER, aggregation rules
- [`references/account-health.md`](references/account-health.md) — every triage state with its threshold and what to do about it
- [`references/cpl-benchmarks.md`](references/cpl-benchmarks.md) — how to build benchmarks from your own reconciled data, geo tiering, what moves CPL
- [`references/campaign-naming.md`](references/campaign-naming.md) — the convention that makes per-operator and per-geo reporting possible


## Related skills

- **[lead-delivery-reconciliation](https://github.com/Hiberius/lead-delivery-reconciliation)** — where the accepted rate in your target CPL comes from
- **[affiliate-tracker-ops](https://github.com/Hiberius/affiliate-tracker-ops)** — the click id and postback layer underneath these numbers
- **[incrementality-testing](https://github.com/Hiberius/incrementality-testing)** — whether the spend caused the result or took credit for it

All ten in one install:

```
/plugin marketplace add Hiberius/hiberius-skills
```


## Work with me

I build the systems these skills came out of: performance marketing infrastructure,
lead pipelines, ad account tooling, internal automation, and products on the Cloudflare
edge stack. If you need something like this built properly, I take on freelance and
contract work.

**[Christian Calabro — github.com/Hiberius](https://github.com/Hiberius)**

Performance marketing · media buying · TypeScript · Cloudflare Workers · Next.js · Python

---

## Contributing

Issues and pull requests welcome. The rule for a change to the skill itself: it has to
be something you learned by getting it wrong once, not something you read in the docs.

## License

MIT. No network calls, no telemetry, no dependencies.
