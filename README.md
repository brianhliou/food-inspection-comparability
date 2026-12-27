# food-inspection-comparability

Restaurant inspection violation counts are not comparable across jurisdictions,
across time, or across inspectors. This repo reproduces the measurements behind
[that claim](https://brianhliou.com/posts/restaurant-violations-are-bookkeeping/).

> **Correction, December 2026.** This page said Marin County's violation counts
> fell in 2019 with nothing in the data to explain it. From October 2018 the
> county's public file mostly lists one violation per inspection, and a standard
> comment sends the reader to the county for the full report. The drop is in what
> the file lists and says nothing about how any inspector worked.

Standard library only. No API key, no install.

```bash
python3 reproduce.py             # everything
python3 reproduce.py colorado    # Boulder vs Tri-County, and the denominator
python3 reproduce.py break       # Marin County by year, and across the break
python3 reproduce.py listing     # what changed in Marin's file in October 2018
python3 reproduce.py inspector   # inspector effect under business + year controls
python3 reproduce.py provenance  # record ids, quoting and fill rates by year
python3 reproduce.py screen      # which publishers record what
```

## What it finds

**Between jurisdictions.** Boulder County CO and Tri-County CO run the identical
56-item FDA Food Code checklist and differ 2.65x on violations per routine
inspection (2.10 vs 5.57). Boulder records `Not Observed`; Tri-County's format
cannot. Boulder marks 48% of the form `Not Observed` and 10% `Not Applicable`.
Per *evaluated* item the gap is at least 1.14x. That is the floor, reached only if
Tri-County checked all 56 items; if it checked about 24, as Boulder does, the full
2.65x is back. The published data can't say which.

**Across time.** Marin County CA averaged 4.30 violations per routine inspection
through 2018 and 1.11 since; 2018 to 2019 alone is 3.63 → 1.42. The cause is the
public file. Of routine inspections that found a violation, 13% list exactly one
from January to mid-October 2018 and 90% do from November 2018 to September 2019,
with a comment pointing to the full report on 84%. The same businesses and the same
inspectors on both sides show the same drop, which is what a change in the file
looks like. No county statement about the change was found.

**How common is that?** Not very. Boulder holds between 1.60 and 2.35 violations
per routine inspection across 13 years, Chicago's fail share drifts between 16%
and 25% across 17, and NYC's critical share sits near 53%. Marin is the outlier
of the four, because its file changed. Chicago and NYC are coarser measures than a violation
count, so treat them as weak tests.

**Between inspectors.** After removing business means (1,453 businesses seen by
2+ inspectors) and year means, the strictest and most lenient inspectors with 100
or more inspections are 3.81 violations apart, 172% of the 2.22 mean. Two thirds of
those inspections come after the file changed. Using only the ones before October
2018, the gap is 3.27 violations, 72% of a 4.56 mean.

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
| Montgomery County MD | `data.montgomerycountymd.gov/resource/dkrp-gr48` | per inspection, 16 items |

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
collinear.

Marin publishes inspector names. This code turns each name into a number as it
loads and prints letters, because the finding is about variance and not about
individuals.

MIT licensed.
