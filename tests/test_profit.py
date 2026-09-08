#!/usr/bin/env python3
"""Zero-dependency test suite. Run: python3 tests/test_profit.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import profit  # noqa: E402

FAILED = []


def check(name, cond, detail=""):
    if cond:
        print("  ok   %s" % name)
    else:
        print("  FAIL %s %s" % (name, detail))
        FAILED.append(name)


def row(country, currency, spend, leads, **kw):
    r = {"country": country, "currency": currency, "spend": float(spend),
         "leads": float(leads)}
    r.update(kw)
    return r


PAYOUTS = {"FR": (17.0, "EUR"), "MA": (2.10, "USD"), "AE": (6.80, "USD")}
FX = {("EUR", "USD"): 1.09, ("USD", "EUR"): 0.917}

print("the formula")
res = profit.rank([row("FR", "EUR", 500, 40)], PAYOUTS, FX, "country")
check("profit = leads x payout - spend", abs(res[0]["profit"] - (40 * 17 - 500)) < 1e-9)
check("roi percent", abs(res[0]["roi_pct"] - (180 / 500 * 100)) < 1e-9)
check("cpl", abs(res[0]["cpl"] - 12.5) < 1e-9)
check("result is trustworthy", res[0]["trustworthy"])

print("currency")
res = profit.rank([row("FR", "USD", 500, 40)], PAYOUTS, FX, "country")
check("payout converted into the row currency",
      abs(res[0]["revenue"] - 40 * 17.0 * 1.09) < 1e-6)
mixed = profit.rank([row("FR", "EUR", 100, 10), row("FR", "USD", 100, 10)],
                    PAYOUTS, FX, "country")
check("currencies are never summed into one group", len(mixed) == 2)
check("both groups keep their own currency",
      {g["currency"] for g in mixed} == {"EUR", "USD"})

print("failure modes are distinguished")
res = profit.rank([row("BE", "EUR", 120, 7)], PAYOUTS, FX, "country")
check("missing payout is flagged", res[0]["missing_payout"])
check("missing payout is not a missing rate", not res[0]["missing_fx"])
check("missing payout names the country", res[0]["countries_missing_payout"] == ["BE"])
check("incomplete result is not trustworthy", not res[0]["trustworthy"])
res = profit.rank([row("MA", "GBP", 100, 50)], PAYOUTS, {}, "country")
check("missing fx rate is flagged", res[0]["missing_fx"])
check("missing fx is not a missing payout", not res[0]["missing_payout"])
check("missing fx names the pair", res[0]["fx_pairs_missing"] == ["USD->GBP"])
res = profit.rank([row("BE", "EUR", 120, 0)], PAYOUTS, FX, "country")
check("zero leads with no payout is not an error", not res[0]["missing_payout"])

print("ranking")
res = profit.rank([row("FR", "EUR", 100, 20), row("MA", "EUR", 100, 5)],
                  PAYOUTS, FX, "country")
check("sorted by profit descending", res[0]["key"] == "FR")
res = profit.rank([row("FR", "EUR", 100, 20, operator="marco"),
                   row("FR", "EUR", 50, 2, operator="luca")], PAYOUTS, FX, "operator")
check("groups by operator", {g["key"] for g in res} == {"marco", "luca"})

print("account health, per country not blended")
rows = [row("MA", "USD", 180, 99, account_id="a1", account_name="A", account_status="1"),
        row("AE", "USD", 240, 31, account_id="a1", account_name="A", account_status="1")]
issues = profit.health(rows, PAYOUTS, FX)[0]["issues"]
labels = " | ".join(i["label"] for i in issues)
check("losing country is named", "AE" in labels and "above payout" in labels)
check("profitable country is not called a loss",
      "MA: CPL" not in labels or "above payout" not in labels.split("MA: CPL")[1][:40])
check("bucket is critical", profit.health(rows, PAYOUTS, FX)[0]["bucket"] == "critical")

rows = [row("FR", "EUR", 95, 0, account_id="a2", account_name="B",
            account_status="2", spend_cap="1000", amount_spent="1000")]
issues = " | ".join(i["label"] for i in profit.health(rows, PAYOUTS, FX)[0]["issues"])
check("inactive account is flagged", "not active" in issues)
check("exhausted cap is flagged", "cap reached" in issues)
check("spend with zero leads is flagged", "zero leads" in issues)

rows = [row("FR", "EUR", 100, 10, account_id="a3", account_name="C",
            account_status="1", spend_cap="5000", amount_spent="4870")]
issues = " | ".join(i["label"] for i in profit.health(rows, PAYOUTS, FX)[0]["issues"])
check("low headroom is flagged", "Low headroom" in issues)

rows = [row("FR", "EUR", 155, 10, account_id="a4", account_name="D", account_status="1")]
issues = " | ".join(i["label"] for i in profit.health(rows, PAYOUTS, FX)[0]["issues"])
check("margin nearly gone is a warning, not a loss",
      "margin nearly gone" in issues and "above payout" not in issues)

rows = [row("FR", "EUR", 100, 20, account_id="a5", account_name="E", account_status="1")]
check("a healthy account has no issues",
      profit.health(rows, PAYOUTS, FX)[0]["bucket"] == "ok")

print("break-even")
be, target = profit.breakeven(17.0, 1.0, 0.30)
check("break-even on a cpl deal is the payout", abs(be - 17.0) < 1e-9)
check("target leaves the margin", abs(target - 11.9) < 1e-9)
be, target = profit.breakeven(50.0, 0.4, 0.25)
check("accepted rate lowers break-even", abs(be - 20.0) < 1e-9)
check("target follows the accepted rate", abs(target - 15.0) < 1e-9)

print("")
if FAILED:
    print("%d test(s) failed: %s" % (len(FAILED), ", ".join(FAILED)))
    sys.exit(1)
print("all tests passed")
