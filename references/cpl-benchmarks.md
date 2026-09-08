# CPL benchmarks

## Start here: published benchmarks are close to useless

Every public CPL benchmark averages across offers, funnels, creative quality, seasons
and traffic sources that have nothing in common with yours. They are worth exactly one
thing: noticing that you are off by an order of magnitude. They cannot tell you whether
14.20 EUR is good for your offer today.

**Build your own.** Your reconciled history is the only benchmark that describes the
auction you actually buy in.

## Building one

For each `(country, vertical, objective, placement)` bucket, from reconciled data only:

| Field | How |
|---|---|
| `n_days` | Days of data. Below 14, do not call it a benchmark. |
| `leads` | Accepted leads, not delivered leads. |
| `cpl_p25 / p50 / p75` | Percentiles, not the mean. CPL distributions have a long right tail and the mean sits above most of your days. |
| `payout` | Current payout for that country. |
| `margin_p50` | `(payout - cpl_p50) / payout`. This is the number to compare across geos. |
| `updated` | Date. A benchmark older than a quarter is a historical note. |

Percentiles matter: p50 is your normal day, p75 is your bad day, and the gap between
them is how much variance you must be able to absorb before a bad week kills the month.

## Geo tiering

Tiers are a planning shortcut, not a fact. They order geos by auction cost, not by
profitability: a Tier 3 geo with a 2 USD payout can be worse business than a Tier 1 geo
with a 40 EUR payout.

| Tier | Typical markets | CPM level | Payouts | Practical note |
|---|---|---|---|---|
| 1 | US, UK, CA, AU, DE, FR, NL, Nordics | highest | highest | Creative quality dominates; the auction punishes weak hooks hardest here |
| 2 | IT, ES, PL, PT, BR, MX, AR, GR | middle | middle | Best margin per unit of effort in most lead-gen verticals |
| 3 | MENA, West Africa, South and Southeast Asia | lowest | lowest | Volume plays; lead quality and delivery reliability decide the outcome, not CPL |

Within a tier, **language matters more than borders**. FR and BE-FR share creative;
BE-NL does not. AE, MA and EG are one tier and three different creative problems.

## What actually moves CPL, in rough order of size

1. **The offer and the payout.** A better offer beats every optimisation.
2. **Creative.** Hook in the first second, then the promise. Usually a 2-3x range on
   the same audience.
3. **Landing page and form friction.** Every extra required field costs conversions.
   Address and phone are the two expensive ones.
4. **Geo and language match.** Machine-translated copy in a Tier 3 market reliably
   underperforms native copy written for it.
5. **Placement.** Feed and Reels behave differently enough that a blended CPL across
   them hides the answer.
6. **Season and competition.** Q4 in commerce-adjacent verticals, Ramadan in MENA,
   local election windows, the January insurance and finance rush.
7. **Bidding and structure.** Real, and smaller than everything above it. This is where
   most people spend their time.

## Using a benchmark correctly

- Compare against **your own p50 for the same bucket**, same period length, same placement mix.
- A CPL 30% above p50 with stable CPM is a creative or funnel problem.
- A CPL 30% above p50 with CPM also up 30% is an auction problem: the fix is timing,
  targeting breadth or a different geo, not a new headline.
- Never compare a partial day against a full one, or a week containing a weekend against
  one that does not.

## The only benchmark that decides anything

```
break-even CPL = payout x accepted rate
target CPL     = break-even CPL x (1 - target margin)
```

If your CPL is under target, the campaign works, whatever any published benchmark says.
If it is over, it does not, however good the number looks next to an industry average.
