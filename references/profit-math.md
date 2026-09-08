# Profit math

## The formula

```
revenue = leads x payout(country)          converted into the row's currency
profit  = revenue - spend
ROI%    = profit / spend x 100
CPL     = spend / leads
```

`profit` is money. `ROI%` is efficiency. They disagree constantly and both matter:
a campaign at 400% ROI on 50 EUR of spend earns less than one at 25% on 4,000 EUR.
Rank by profit, allocate by ROI, and never quote one without the other.

## Which revenue, exactly

| Deal type | What a "lead" earns | Lead-to-sale rate |
|---|---|---|
| CPL, all leads paid | the payout | 1.0 |
| CPL, accepted leads only | payout x accepted share | measured, not assumed |
| CPA / CPS | payout x lead-to-sale rate | from the network's report |
| Revshare | average revenue per sale x sale rate | needs a settled cohort, not this week's |
| Hybrid (CPL + revshare tail) | CPL now, revshare later | model them separately, never add an unsettled tail to today's profit |

**The single most expensive mistake in this table** is treating delivered leads as paid
leads. A network that accepts 62% of what you send has cut your effective payout by 38%,
and the platform will never tell you. Only reconciliation does.

## ROI, ROAS and MER

| Metric | Formula | When it is the right one |
|---|---|---|
| ROI% | `(revenue - spend) / spend` | CPA and affiliate work. This is the default here. |
| ROAS | `revenue / spend` | E-commerce, where the platform sees the revenue. Useless on CPA. |
| MER | `total revenue / total ad spend` | Whole-account view across channels. Blind to which channel earned it. |
| Marginal ROAS | `Δrevenue / Δspend` | Scaling decisions. The only one that answers "should I add budget". |

Average ROI tells you what happened. Marginal ROI tells you what to do next. When a
campaign at 60% ROI stops improving as budget rises, the marginal return has already
fallen below the average and the account-level number is still green.

## Currency

Spend is denominated by the ad account. The payout is denominated by the offer.

```
payout_in_row_currency = convert(payout, payout_currency, row_currency)
```

Convert the payout, never the spend. Spend is a recorded fact; the payout is a price
you apply to it. Converting spend introduces an FX assumption into a number that had
none.

Group keys must include the currency. `("FR", "EUR")` and `("FR", "USD")` are two rows,
even though they are the same country: summing them produces a figure in no currency
at all.

Two distinct failure modes, and conflating them is how a configuration gap turns into
a phantom loss:

| Failure | Meaning | Fix |
|---|---|---|
| No payout for the country | You never priced this geo | Add it to `payouts.csv` |
| No FX rate for the pair | You priced it in a currency you cannot convert | Add the rate to `fx.csv` |

In both cases the revenue for those rows is unknown, not zero. Report the result as a
floor and say which rows are incomplete. `profit.py` marks them `<- incomplete`.

## Aggregation rules

1. Never average CPL across different payouts.
2. Never sum profit across currencies.
3. Never compare a period against a period of different length.
4. When a dimension has fewer than ~30 conversions, treat the difference as noise
   unless it is enormous. Most "winning ad set" calls at 8 leads are coin flips.
5. Attribution windows must match on both sides. Platform leads on a 7-day click
   window reconciled against network payouts on the day of delivery will never tie out.

## Sanity checks before anyone acts on the numbers

- Do the leads in the report match the leads the network received, on the same dates?
- Is any country delivering with no payout configured?
- Did an account change state during the period (disabled, cap, budget edit)?
- Is the period long enough that one day cannot dominate it?
- Are test or internal campaigns excluded?
