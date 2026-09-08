#!/usr/bin/env python3
"""profit - CPA media buying economics.

Platform dashboards report spend, leads and CPL. They do not know what a lead is
worth to you, so they cannot tell you whether you made money. This does.

  profit.py rank      perf.csv --payouts payouts.csv --by country
  profit.py health    perf.csv --payouts payouts.csv
  profit.py breakeven --payout 17 --margin 0.30

Pure standard library, Python 3.8+. No network, no dependencies.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict

# --------------------------------------------------------------------------
# input
# --------------------------------------------------------------------------

PERF_REQUIRED = {"country", "currency", "spend", "leads"}


def load_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        die("%s is empty" % path)
    missing = PERF_REQUIRED - set(k.strip() for k in rows[0])
    if missing:
        die("%s is missing required column(s): %s" % (path, ", ".join(sorted(missing))))
    out = []
    for i, r in enumerate(rows, 2):
        r = {(k or "").strip(): (v or "").strip() for k, v in r.items()}
        try:
            r["spend"] = float(r["spend"] or 0)
            r["leads"] = float(r["leads"] or 0)
        except ValueError:
            die("%s line %d: spend and leads must be numbers" % (path, i))
        r["currency"] = (r.get("currency") or "").upper()
        r["country"] = (r.get("country") or "").upper()
        out.append(r)
    return out


def load_payouts(path):
    """country -> (payout, currency). One payout per country, per the offer."""
    payouts = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
            if not r.get("country"):
                continue
            payouts[r["country"].upper()] = (float(r["payout"]), r["currency"].upper())
    return payouts


def load_fx(path):
    """(from, to) -> rate. Same currency is always 1.0 and needs no entry."""
    fx = {}
    if not path:
        return fx
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
            fx[(r["from"].upper(), r["to"].upper())] = float(r["rate"])
    return fx


def convert(amount, src, dst, fx):
    if src == dst:
        return amount
    if (src, dst) in fx:
        return amount * fx[(src, dst)]
    if (dst, src) in fx and fx[(dst, src)]:
        return amount / fx[(dst, src)]
    return None


def die(msg):
    sys.stderr.write("error: %s\n" % msg)
    sys.exit(2)


# --------------------------------------------------------------------------
# the only formula that matters
# --------------------------------------------------------------------------

def rank(rows, payouts, fx, dimension):
    """profit = leads x payout - spend, computed inside a single currency.

    Spend arrives in the ad account's currency; the payout is denominated in the
    network's. Converting the payout into the row's currency keeps every figure
    in one unit. Rows in different currencies are never summed into one bucket:
    the currency is part of the group key.
    """
    groups = {}
    for r in rows:
        key_value = r.get(dimension) or "unassigned"
        gkey = "%s::%s" % (key_value, r["currency"])
        g = groups.get(gkey)
        if g is None:
            g = groups[gkey] = {
                "key": key_value, "dimension": dimension, "currency": r["currency"],
                "leads": 0.0, "spend": 0.0, "revenue": 0.0,
                "missing_payout": False, "missing_fx": False,
                "countries_missing_payout": set(), "fx_pairs_missing": set(),
            }
        g["leads"] += r["leads"]
        g["spend"] += r["spend"]

        raw = payouts.get(r["country"])
        if raw is None:
            if r["leads"] > 0:
                g["missing_payout"] = True
                g["countries_missing_payout"].add(r["country"] or "?")
            continue
        value = convert(raw[0], raw[1], r["currency"], fx)
        if value is None:
            if r["leads"] > 0:
                g["missing_fx"] = True
                g["fx_pairs_missing"].add("%s->%s" % (raw[1], r["currency"]))
            continue
        g["revenue"] += r["leads"] * value

    out = []
    for g in groups.values():
        g["profit"] = g["revenue"] - g["spend"]
        g["roi_pct"] = (g["profit"] / g["spend"] * 100) if g["spend"] else None
        g["cpl"] = (g["spend"] / g["leads"]) if g["leads"] else None
        g["countries_missing_payout"] = sorted(g["countries_missing_payout"])
        g["fx_pairs_missing"] = sorted(g["fx_pairs_missing"])
        g["trustworthy"] = not (g["missing_payout"] or g["missing_fx"])
        out.append(g)
    out.sort(key=lambda g: g["profit"], reverse=True)
    return out


def breakeven(payout, lead_to_sale=1.0, margin=0.0):
    """Break-even CPL is what a lead earns. Target CPL leaves room for the margin.

    lead_to_sale is 1.0 on a straight CPL deal. On a CPS or revshare deal it is
    the share of delivered leads that turn into a paid action.
    """
    be = payout * lead_to_sale
    return be, be * (1 - margin)


# --------------------------------------------------------------------------
# account health triage
# --------------------------------------------------------------------------

CAP_ALERT_MIN = 25.0     # warn below this many currency units of headroom
CAP_ALERT_PCT = 0.15     # or below this share of the cap, whichever is larger


def health(rows, payouts, fx):
    """Group by ad account and flag the states that quietly burn money."""
    accounts = defaultdict(lambda: {"spend": 0.0, "leads": 0.0, "currency": "",
                                    "by_country": defaultdict(lambda: [0.0, 0.0]),
                                    "campaigns": set(), "spending_campaigns": set(),
                                    "name": ""})
    for r in rows:
        acc = r.get("account_id") or r.get("account_name") or "unknown"
        a = accounts[acc]
        a["name"] = r.get("account_name") or acc
        a["currency"] = r["currency"]
        a["spend"] += r["spend"]
        a["leads"] += r["leads"]
        if r.get("country"):
            slot = a["by_country"][r["country"]]
            slot[0] += r["spend"]
            slot[1] += r["leads"]
        camp = r.get("campaign_name") or r.get("campaign_id")
        if camp:
            a["campaigns"].add(camp)
            if r["spend"] > 0:
                a["spending_campaigns"].add(camp)
        for field, label in (("account_status", "status"), ("spend_cap", "cap"),
                             ("amount_spent", "spent")):
            if r.get(field):
                a[label] = r[field]

    report = []
    for acc, a in accounts.items():
        issues = []
        status = str(a.get("status", "")).strip().upper()
        if status and status not in ("1", "ACTIVE"):
            issues.append(("critical", "Account not active (status %s)" % status))
        try:
            cap = float(a.get("cap") or 0) or None
            spent = float(a.get("spent") or 0)
        except ValueError:
            cap, spent = None, 0.0
        if cap:
            left = cap - spent
            if left <= 0:
                issues.append(("critical", "Spend cap reached, delivery stopped"))
            elif left < max(CAP_ALERT_MIN, cap * CAP_ALERT_PCT):
                issues.append(("warning", "Low headroom: %.2f %s left of a %.2f cap"
                               % (left, a["currency"], cap)))
        if a["spend"] > 0 and a["leads"] == 0:
            issues.append(("warning", "Spending with zero leads, the funnel is broken"))
        idle = len(a["campaigns"]) - len(a["spending_campaigns"])
        if idle > 0 and a["spend"] > 0:
            issues.append(("warning", "%d campaign(s) not spending, check approval and delivery" % idle))

        # Per country, never blended: a profitable geo must not hide a losing one.
        for country, (c_spend, c_leads) in sorted(a["by_country"].items()):
            raw = payouts.get(country)
            if not raw:
                if c_leads > 0:
                    issues.append(("warning", "%s: no payout configured, profit unknown" % country))
                continue
            value = convert(raw[0], raw[1], a["currency"], fx)
            if value is None:
                issues.append(("warning", "%s: no FX rate %s to %s, profit unknown"
                               % (country, raw[1], a["currency"])))
                continue
            if c_leads == 0:
                continue
            c_cpl = c_spend / c_leads
            if c_cpl > value:
                issues.append(("critical", "%s: CPL %.2f above payout %.2f, losing %.2f %s per lead"
                               % (country, c_cpl, value, c_cpl - value, a["currency"])))
            elif c_cpl > value * 0.85:
                issues.append(("warning", "%s: CPL %.2f within 15%% of the %.2f payout, margin nearly gone"
                               % (country, c_cpl, value)))

        report.append({
            "account": a["name"], "currency": a["currency"],
            "spend": round(a["spend"], 2), "leads": a["leads"],
            "cpl": round(a["spend"] / a["leads"], 2) if a["leads"] else None,
            "bucket": "critical" if any(s == "critical" for s, _ in issues)
                      else ("warning" if issues else "ok"),
            "issues": [{"severity": s, "label": l} for s, l in issues],
        })
    order = {"critical": 0, "warning": 1, "ok": 2}
    report.sort(key=lambda x: (order[x["bucket"]], -x["spend"]))
    return report


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------

def fmt(v, nd=2):
    return "-" if v is None else ("%.*f" % (nd, v))


def cmd_rank(args):
    rows = load_rows(args.performance)
    result = rank(rows, load_payouts(args.payouts), load_fx(args.fx), args.by)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print("%-26s %6s %10s %10s %10s %8s %8s  %s"
          % (args.by.upper(), "LEADS", "SPEND", "REVENUE", "PROFIT", "ROI%", "CPL", "CUR"))
    for g in result:
        flag = "" if g["trustworthy"] else "  <- incomplete"
        print("%-26s %6.0f %10.2f %10.2f %10.2f %8s %8s  %s%s"
              % (g["key"][:26], g["leads"], g["spend"], g["revenue"], g["profit"],
                 fmt(g["roi_pct"], 1), fmt(g["cpl"]), g["currency"], flag))
    bad = [g for g in result if not g["trustworthy"]]
    if bad:
        print("\nIncomplete rows are ranked on the revenue that could be computed."
              "\nProfit shown is a floor, not the number:")
        for g in bad:
            if g["countries_missing_payout"]:
                print("  %s: no payout set for %s"
                      % (g["key"], ", ".join(g["countries_missing_payout"])))
            if g["fx_pairs_missing"]:
                print("  %s: no FX rate for %s"
                      % (g["key"], ", ".join(g["fx_pairs_missing"])))
    return 0


def cmd_health(args):
    rows = load_rows(args.performance)
    report = health(rows, load_payouts(args.payouts), load_fx(args.fx))
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    for a in report:
        print("\n[%s] %s  spend %.2f %s  leads %.0f  CPL %s"
              % (a["bucket"].upper(), a["account"], a["spend"], a["currency"],
                 a["leads"], fmt(a["cpl"])))
        for i in a["issues"]:
            print("    %-8s %s" % (i["severity"], i["label"]))
    if not any(a["issues"] for a in report):
        print("no issues found")
    return 1 if any(a["bucket"] == "critical" for a in report) else 0


def cmd_breakeven(args):
    be, target = breakeven(args.payout, args.lead_to_sale, args.margin)
    print("payout per lead      %.2f" % args.payout)
    print("lead to sale rate    %.0f%%" % (args.lead_to_sale * 100))
    print("break-even CPL       %.2f   (above this you lose money on every lead)" % be)
    print("target CPL           %.2f   (leaves a %.0f%% margin)" % (target, args.margin * 100))
    print("max daily spend for %d leads/day at target: %.2f"
          % (args.leads_per_day, target * args.leads_per_day))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="profit", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")

    r = sub.add_parser("rank", help="profit and ROI leaderboard")
    r.add_argument("performance")
    r.add_argument("--payouts", required=True)
    r.add_argument("--fx", help="CSV with from,to,rate")
    r.add_argument("--by", default="country",
                   choices=["country", "campaign_name", "account_name", "operator"])
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_rank)

    h = sub.add_parser("health", help="account triage")
    h.add_argument("performance")
    h.add_argument("--payouts", required=True)
    h.add_argument("--fx")
    h.add_argument("--json", action="store_true")
    h.set_defaults(func=cmd_health)

    b = sub.add_parser("breakeven", help="break-even and target CPL")
    b.add_argument("--payout", type=float, required=True)
    b.add_argument("--lead-to-sale", type=float, default=1.0,
                   help="share of leads that convert to a paid action (1.0 on a CPL deal)")
    b.add_argument("--margin", type=float, default=0.30)
    b.add_argument("--leads-per-day", type=int, default=100)
    b.set_defaults(func=cmd_breakeven)

    args = p.parse_args(argv)
    if not getattr(args, "func", None):
        p.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
