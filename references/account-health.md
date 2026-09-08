# Account health triage

Everything here is a state that looks normal in the interface while costing money.
Run the triage daily on active accounts; the states below are ordered by how much
damage they do before anyone notices.

## Critical

**Account disabled or under review.**
Delivery is stopped. Every downstream number is stale, and the report will keep showing
yesterday's spend as if it were today's. Check `account_status` and `disable_reason`
directly from the API, not from the UI badge, which lags.

**Spend cap reached.**
The silent one. Campaigns still read ACTIVE, the account still looks healthy, and
nothing delivers. On accounts with a cap set at BM level this can stop an entire
business manager overnight.

**CPL above the payout for that country.**
Every lead loses money. Evaluate per country, never on the blended account CPL: a
profitable geo hides a losing one for weeks.

## Warning

**Budget headroom below `max(25 currency units, 15% of the cap)`.**
You will stop mid-flight, and it will be overnight. Two thresholds because a percentage
alone fails on small caps and a flat number alone fails on large ones.

**CPL within 15% of the payout.**
Margin is effectively gone. One CPM shift, one creative fatiguing, one competitor
entering the auction and it inverts. Treat as a countdown, not a status.

**Spending with zero leads over 7 days.**
The funnel is broken, not the campaign: pixel, lead form, thank-you page, or a landing
page that stopped resolving. Check the form submission directly before touching bids.

**Active campaigns not spending.**
Rejected creative, an audience that emptied out, a bid below the floor, or a schedule
that ended. Count campaigns with zero spend against campaigns that are ACTIVE.

**A delivering country with no payout configured.**
Not a platform problem. You are flying blind on that geo and the profit figure for the
whole account is a floor.

## Checks the script cannot do for you

- **Payment method health.** A card about to fail produces the same silence as a cap.
- **Page and pixel status.** A restricted page kills delivery across every account using it.
- **Business manager level limits.** Account-level caps are not the only caps.
- **Lead form field changes.** A form edit can silently break the downstream integration
  while Meta keeps reporting leads.
- **Network-side pause.** The offer can be capped or paused while your campaigns keep buying.

## Daily order of operations

1. Health triage first. A broken account makes every optimisation decision wrong.
2. Reconciliation second. Yesterday's accepted leads, not delivered leads.
3. Profit ranking third, on reconciled numbers.
4. Only then: bids, budgets, creatives.

Doing step 4 before step 1 is the most common way to spend a morning optimising a
campaign that was never running.
