<p><a href="#install"><picture><source media="(prefers-reduced-motion: reduce) and (max-width: 767px)" srcset=".github/cover-still-phone.webp"><source media="(prefers-reduced-motion: reduce)" srcset=".github/cover-still.webp"><source media="(max-width: 767px)" srcset=".github/cover-phone.webp"><img src=".github/cover.webp" width="100%" alt="Did the ads make money? A receipt with spend, revenue and profit next to stacks of coins."></picture></a></p>

# Did your ads make money? Profit and ROI by country

Meta and Google show what you spent. They do not know what you were paid. This skill puts the two together in one currency, and your AI agent tells you which country, campaign or account is losing money.

<p><picture><source media="(max-width: 767px)" srcset=".github/steps-phone.webp"><img src=".github/steps.webp" width="100%" alt="Three steps: Give it what you spent and what you were paid. It puts cost and income in the same currency. You see the country that is losing money, which the average hides."></picture></p>

```bash
npx skills add Hiberius/cpa-profit-ops
```

Works with Claude Code, Claude Desktop, Codex, Cursor and any agent that reads a `SKILL.md`. Python 3.8 or later, no dependencies, no network calls, 30 tests, MIT.

## The problem

Meta and Google know what you spent and how many leads they delivered. They do not know
what a lead is worth to you, so **no platform metric can tell you whether you made
money**. ROAS is blind on a CPA deal, CPL is meaningless without a payout next to it, and
a green dashboard only says that the leads were delivered.

```
profit = leads x payout(country) - spend        computed inside ONE currency
ROI%   = profit / spend * 100
```

## What it does

| Command | What you get |
|---|---|
| `rank` | Profit, ROI, revenue and CPL by country, campaign, account or operator. Never sums across currencies. |
| `health` | Account triage: disabled, spend cap reached, low headroom, spending with no leads, CPL above payout, per country. |
| `breakeven` | Break-even and target CPL from the payout, the accepted-lead rate and your margin. |

## How it works inside

<p><picture><source media="(max-width: 767px)" srcset=".github/how-phone.webp"><img src=".github/how.webp" width="100%" alt="Leads × payout − spend, in one currency: spend, leads by country, payouts, convert the payout, profit and roi, rank, triage, target cpl"></picture></p>

## Ten seconds

The numbers below are sample data, the same files you find in [`templates/`](templates/).

```bash
python3 scripts/profit.py rank templates/performance.example.csv \
  --payouts templates/payouts.example.csv --fx templates/fx.example.csv --by country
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

The account's blended CPL is 2.57, and that number alone tells you nothing. Split by country, Morocco is
close to its limit and the Emirates lose 0.94 on every lead. **Blended CPL hides the loser inside the winner**, and that rule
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
mechanics like bidding and audience setup.

## Install

One skill:

```bash
npx skills add Hiberius/cpa-profit-ops
```

Or all ten, from inside Claude Code:

```
/plugin marketplace add Hiberius/hiberius-skills
```

## Documentation

- [`SKILL.md`](SKILL.md): the skill itself, what the agent reads
- [`references/profit-math.md`](references/profit-math.md): formulas, deal types, ROI against ROAS and MER, aggregation rules
- [`references/account-health.md`](references/account-health.md): every triage state with its threshold and what to do about it
- [`references/cpl-benchmarks.md`](references/cpl-benchmarks.md): how to build benchmarks from your own reconciled data, geo tiering, what moves CPL
- [`references/campaign-naming.md`](references/campaign-naming.md): the convention that makes per-operator and per-geo reporting possible

## Related skills

- **[lead-delivery-reconciliation](https://github.com/Hiberius/lead-delivery-reconciliation)**: where the accepted rate in your target CPL comes from
- **[affiliate-tracker-ops](https://github.com/Hiberius/affiliate-tracker-ops)**: the click id and postback layer underneath these numbers
- **[incrementality-testing](https://github.com/Hiberius/incrementality-testing)**: whether the spend caused the result or took credit for it

## Who makes this

[Generation L](https://generationl.agency/?utm_source=github&utm_campaign=cpa-profit-ops) is a lead generation agency in València, run by Christian Calabrò, in design and marketing since 2009. We draw the ads, build the pages and write the code. If you would rather pay for results than for clicks, that is how we work.

**[Get a proposal](https://generationl.agency/get-a-proposal?utm_source=github&utm_campaign=cpa-profit-ops)** or write to [christian@generationl.agency](mailto:christian@generationl.agency). Christian answers.

## Contributing

Issues and pull requests are welcome.

## License

MIT.
