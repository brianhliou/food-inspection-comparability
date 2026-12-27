# food-inspection-comparability

Restaurant inspection violation counts are not comparable across jurisdictions,
across time, or across inspectors. This repo reproduces the measurements behind
[that claim](https://brianhliou.com/posts/restaurant-violations-are-bookkeeping/).

Standard library only. No API key, no install.

```bash
python3 reproduce.py             # everything
python3 reproduce.py colorado    # Boulder vs Tri-County, and the denominator
python3 reproduce.py break       # Marin County's 2019 discontinuity
python3 reproduce.py inspector   # inspector effect under business + year controls
python3 reproduce.py provenance  # negative control: not a migration
python3 reproduce.py screen      # which publishers record what
```

## What it finds

**Between jurisdictions.** Boulder County CO and Tri-County CO run the identical
56-item FDA Food Code checklist and differ 2.65x on violations per routine
inspection (2.10 vs 5.57). Boulder records `Not Observed`; Tri-County's format
cannot, so Boulder leaves ~58% of the form unevaluated. Per *evaluated* item the
gap collapses to about 1.14x, and Tri-County's true denominator is unrecoverable.

**Across time.** Marin County CA fell from 4.30 to 1.11 violations per routine
inspection at the 2018/2019 boundary. The same eight inspectors who span the
break all drop (−69% pooled); the same 1,059 businesses inspected on both sides
go 4.58 → 1.11. Inspection volume rose. The violation code vocabulary did not
change.

**How common is that?** Not very. Boulder holds between 1.60 and 2.35 violations
per routine inspection across 13 years, Chicago's fail share drifts between 16%
and 25% across 17, and NYC's critical share sits near 53%. Marin is the outlier,
one of four long series. Chicago and NYC are coarser measures than a violation
count, so treat them as weak tests.

**Between inspectors.** After removing business means (1,453 businesses seen by
2+ inspectors) and year means, inspector identity still moves the count by 3.81
violations, 172% of the 2.22 mean.

## Three traps this code encodes

1. **Boulder rows are checklist items, not violations.** Only `Out*` statuses are
   violations; `In`, `Not Observed`, and `Not Applicable` are not. Counting rows
   overstates violations roughly 5x.
2. **Tri-County has no denominator.** Its 56 binary flags collapse in-compliance
   and not-observed into the same zero.
3. **Marin quotes strings inconsistently**, and only from 2025 on. Grouping
   `inspector` without stripping quotes invents six inspectors who don't exist
   (46 raw strings, 40 real people).

## Data sources

All public Socrata endpoints, no authentication:

| Jurisdiction | Dataset | Granularity |
|---|---|---|
| Boulder County CO | `data.colorado.gov/resource/tuvj-xz3m` | per checklist item |
| Tri-County CO | `data.colorado.gov/resource/869n-zj3f` | per inspection, 56 flags |
| Marin County CA | `data.marincounty.gov/resource/73zb-z5me` | per violation, names the inspector |
| Montgomery County MD | `data.montgomerycountymd.gov/resource/dkrp-gr48` | per inspection, 15 items |

The endpoints are live, so numbers drift as agencies publish. Figures in the post
were taken 2026-08-17/18; a rerun a day later moved the Marin business count
1,059 → 1,064 and the inspector spread 172% → 170%. Findings are stable, third
digits are not.

Note for anyone starting here: `data.kingcounty.gov/resource/f29f-zza5` is dead
and still circulates. King County's live dataset is `r878-4sxa`, and it doesn't
name the inspector.

## Method caveat

The inspector analysis is arithmetic demeaning, not a fitted model: subtract the
business mean, subtract the year mean, average the residual by inspector. Good
for direction and magnitude, not standard errors. Inspector and year are partly
collinear. The other two findings are raw means under exact controls and don't
have that problem.

Marin publishes inspector names. This code turns each name into a number as it
loads and prints letters, because the finding is about variance and not about
individuals.

MIT licensed.
