---
name: cpa-profit-ops
description: Use when deciding whether paid traffic actually made money rather than whether it hit a platform metric - reading a CPA or lead-gen report, ranking campaigns, countries, accounts or operators by profit, setting or defending a CPL target, triaging ad accounts that spend without producing, reconciling platform-reported leads against what an affiliate network paid, or working with spend and payouts denominated in different currencies.
---

# CPA Profit Ops

## Overview

Meta and Google know what you spent and how many leads they delivered. They do not
know what a lead is worth to you, so **no platform metric can tell you whether you
made money**. ROAS is blind on a CPA deal, CPL is meaningless without a payout next
to it, and a green dashboard on a lead-gen account is a statement about delivery,
not about profit.

**Core formula, and it is the only one that matters:**

```
profit = leads x payout(country) - spend        computed inside ONE currency
ROI%   = profit / spend * 100
```

Everything else in this skill exists to keep that formula honest.

## When to use

- Reading any CPA, CPL, lead-gen or affiliate campaign report
- Ranking campaigns, ad accounts, countries or operators by what they earned
- Setting a CPL target, or arguing about one with a client or a network
- An account is spending and you are not sure whether it is winning
- Spend is in one currency and the payout is in another
- Deciding what to scale, what to cut, and what to leave alone

**Not for:** e-commerce ROAS work where the platform sees the revenue, brand campaigns
with no direct response, or platform mechanics (bidding, learning phase, audience
setup). Those are different jobs.

## The four questions, in order

| Question | Command |
|---|---|
| Did we make money, and where | `profit.py rank perf.csv --payouts payouts.csv --by country` |
| Which account is quietly bleeding | `profit.py health perf.csv --payouts payouts.csv` |
| What CPL can we afford | `profit.py breakeven --payout 17 --margin 0.30` |
| Who is responsible | `--by operator`, which needs a naming convention (see below) |

Input is a flat CSV of `country,currency,spend,leads` plus whatever dimensions you
have. Templates in `templates/`. The script is stdlib-only Python, no network.

## The currency trap

Spend arrives in the **ad account's** currency. Payouts are denominated in the
**network's**. Three rules, and breaking any of them produces a number that looks
authoritative and is wrong:

1. **Convert the payout into the row's currency**, never the other way round, and never
   convert spend. Spend is a fact; the payout is a price you are applying to it.
2. **Currency is part of the group key.** Never sum EUR and USD rows into one profit
   figure. Report them side by side.
3. **A missing payout and a missing FX rate are different failures.** One means "set a
   price for this country", the other means "I have a price I cannot apply". Reporting
   both as zero revenue turns a configuration gap into a fake loss. The script flags
   these separately and marks the result as a floor, not the number.

## Per country, never blended

An account at CPL 2.57 against a 2.10 payout looks like it is losing money everywhere.
Split it by country and the truth appears: one geo at 1.82 is profitable, another at
7.74 against a 6.80 payout is eating the margin. Blended CPL hides the loser inside
the winner. **Always evaluate CPL against the payout of the same country.**

Same rule for accounts, campaigns and operators. Any average across different payouts
is a number nobody can act on.

## Account health triage

Ranked by how much money the state burns while looking normal:

| Severity | State | What it means |
|---|---|---|
| critical | Account disabled or under review | Delivery stopped. Everything downstream is stale. |
| critical | Spend cap reached | Silent stop. The campaign looks active and delivers nothing. |
| critical | CPL above the payout for that country | Every lead loses money. Cut or fix today. |
| warning | Headroom below `max(25 units, 15% of cap)` | You will stop mid-flight, usually overnight. |
| warning | CPL within 15% of the payout | The margin is gone; one CPM shift and it inverts. |
| warning | Spending with zero leads over 7 days | Broken pixel, broken form, broken landing page. |
| warning | Active campaigns not spending | Rejected creative, empty audience, or a bid floor. |
| warning | No payout configured for a delivering country | You are flying blind on that geo. |

Full rules and thresholds: `references/account-health.md`.

## What a lead is worth

Break-even CPL is what a lead earns you. Target CPL is what leaves a margin.

```
break-even CPL = payout x lead-to-sale rate
target CPL     = break-even CPL x (1 - target margin)
```

On a straight CPL deal the lead-to-sale rate is 1.0. On CPS, revshare or a network
that pays only for accepted leads, it is the share that survives. **Use the accepted
rate, not the delivered rate** - a network that pays for 62% of what you send has
effectively cut your payout by 38%, and only reconciliation tells you that number.

Benchmarks are the wrong place to start and the right place to sanity check. Build
your own from your own reconciled data: `references/cpl-benchmarks.md` has the method,
the geo tiering, and the checks that catch a benchmark that has gone stale.

## Naming is what makes any of this possible

`--by operator`, `--by country` and every filter downstream depend on structure being
readable from the campaign name. One convention, applied everywhere:

```
{GEO}-{VERTICAL}-{OBJECTIVE}-{OFFER_OR_TRACKER_ID}-{OPERATOR}-{DATE}
FR-SOLAR-LEADGEN-zt4471-marco-2609
```

Fixed order, fixed separator, no spaces, no free text. Details and the migration path
for an account that already has three conventions: `references/campaign-naming.md`.

## Common mistakes

- **Trusting platform-reported leads as revenue.** They are a delivery count. Revenue is
  what the network accepted and paid. The gap is often 20-40%.
- **Averaging CPL across countries or offers.** Produces a number that describes nobody.
- **Optimising to CPL instead of profit.** The cheapest geo is frequently the one with a
  payout too low to matter.
- **Killing a campaign on one bad day.** Compare like periods and check whether the
  account state changed before blaming the creative.
- **Scaling on gross profit before payout reconciliation.** You scale, the network
  rejects a third of the volume, and the winner was never a winner.
- **One currency in the head, another in the spreadsheet.** See the currency trap above.
