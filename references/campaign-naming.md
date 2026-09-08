# Campaign naming

Every filter, ranking and report downstream reads structure out of the campaign name.
Without a convention, `--by operator` and `--by country` cannot exist, and neither can
any per-geo profit view.

## The convention

```
{GEO}-{VERTICAL}-{OBJECTIVE}-{OFFER_OR_TRACKER_ID}-{OPERATOR}-{DDMM}

FR-SOLAR-LEADGEN-zt4471-marco-2609
MA-MVAS-DISPLAY-of8812-sara-1509
IT-FOREX-LEADGEN-lb2201-marco-0110
```

Rules that make it machine-readable:

- **Fixed order, always.** Parsers split on position, not on meaning.
- **One separator, `-`, and never inside a field.** Free text with a hyphen breaks every split.
- **ISO country codes.** `GB` not `UK`, `AE` not `UAE`. Pick one and never mix.
- **Uppercase for fixed vocabularies** (geo, vertical, objective), lowercase for identifiers.
- **The tracker or offer id goes in the name.** It is what ties platform spend to network
  revenue. Without it, reconciliation is manual forever.
- **No spaces, no client names, no emoji, no "copy of", no "TEST 2 FINAL".**

Ad sets and ads inherit the campaign prefix and add one field each:

```
FR-SOLAR-LEADGEN-zt4471-marco-2609 / AS-25-45-M / AD-video-hook3
```

## Vocabularies

Keep them short and closed. Two people inventing `LEADGEN` and `LEAD_GEN` in the same
account is how a report ends up with two of everything.

| Field | Example values |
|---|---|
| GEO | ISO 3166-1 alpha-2, plus a language suffix where it matters: `BE-FR`, `BE-NL` |
| VERTICAL | `SOLAR` `FOREX` `MVAS` `NUTRA` `AUTO` `UTIL` `EDU` `TELCO` |
| OBJECTIVE | `LEADGEN` `TRAFFIC` `CONV` `DISPLAY` `RETARGET` |
| OPERATOR | the buyer's short handle, one per person |

## Migrating an account that already has three conventions

1. **Freeze it.** Publish the convention and stop new campaigns from breaking it. Nothing
   else works until new names are clean.
2. **Do not rename live campaigns.** On Meta a rename does not reset learning, but it does
   break every historical export, dashboard filter and saved report that matched on the
   old string. Rename only what is paused.
3. **Map instead.** Keep a `legacy_name -> parsed fields` CSV for the historical period
   and parse new campaigns directly. Two months later the map stops mattering.
4. **Validate on write.** A regex in whatever creates campaigns beats a policy document
   nobody reads.

```
^[A-Z]{2}(-[A-Z]{2})?-[A-Z]+-[A-Z]+-[a-z0-9]+-[a-z]+-\d{4}$
```
