#!/usr/bin/env python3
"""Regenerate every number in research/food-inspection-comparability-2026-08.md.

No dependencies beyond the stdlib. Hits live Socrata APIs, so numbers drift as
agencies publish; the doc's figures were taken 2026-08-17/18.

    python3 reproduce.py            # everything
    python3 reproduce.py colorado   # section 1
    python3 reproduce.py break      # sections 2.1, 2.2, 2.2b
    python3 reproduce.py listing    # section 2.1b, what changed in October 2018
    python3 reproduce.py inspector  # section 2.3
    python3 reproduce.py provenance # section 2.2c
    python3 reproduce.py screen     # section 3
"""
import json, statistics as st, sys, urllib.parse, urllib.request
from collections import Counter, defaultdict

BOULDER = ("data.colorado.gov", "tuvj-xz3m")   # per checklist item, 2013-2025
TRI     = ("data.colorado.gov", "869n-zj3f")   # per inspection, 56 wide flags, 2019-2022
MARIN   = ("data.marincounty.gov", "73zb-z5me")
WINDOW  = ("2019-01-01", "2022-10-31")         # where Boulder and Tri-County overlap
CHAINS  = ["SUBWAY", "STARBUCKS", "CHIPOTLE", "MCDONALD", "TACO BELL",
           "DOMINO", "WENDY", "JIMMY JOHN", "PANDA EXPRESS"]
MONTGOMERY_ITEMS = [
    "cold_holding_temperature", "cooking_time_and_temperature", "cooling_time_and_temperature",
    "food_from_approved_source", "food_protected_from_contamination",
    "hot_and_cold_running_water_provided", "hot_holding_temperature", "nosmoking_sign_posted",
    "nutritional_labeling", "proper_hand_washing", "proper_sewage_disposal",
    "reheating_time_and_temperature", "rodents_and_insects", "toxic_substances_and_pesticides",
    "trans_fat_ban", "workers_restricted"]


def q(source, **params):
    dom, ds = source
    url = f"https://{dom}/resource/{ds}.json?" + urllib.parse.urlencode(params)
    return json.load(urllib.request.urlopen(url, timeout=120))


def q_all(source, **params):
    """Socrata caps a page at 50k rows; walk until short."""
    out, off = [], 0
    while True:
        page = q(source, **{**params, "$limit": 50000, "$offset": off})
        out += page
        if len(page) < 50000:
            return out
        off += 50000


def dq(s):
    """Marin wraps some string values in literal quote characters, inconsistently
    and only from 2025 on. Grouping without stripping invents six inspectors."""
    s = str(s or "").strip()
    return s[1:-1].strip() if len(s) > 1 and s[0] == '"' and s[-1] == '"' else s


def boulder_violations_per_inspection(where):
    """Boulder publishes one row per checklist ITEM. Only Out* is a violation;
    In / Not Observed / Not Applicable are not. Collapse to inspection level."""
    rows = q_all(BOULDER, **{"$select": "facilityid,inspectiondate,violationstatus", "$where": where})
    per = defaultdict(int)
    for r in rows:
        key = (r.get("facilityid"), r.get("inspectiondate"))
        per[key] += str(r.get("violationstatus", "")).startswith("Out")
    return list(per.values())


def tri_violations_per_inspection(where):
    """Tri-County publishes one row per INSPECTION with 56 binary flags. The two
    total_* columns are the flag sums (verified 200/200 in colorado())."""
    rows = q_all(TRI, **{"$select": "total_foodborne_illness_risk,total_good_retail_practices",
                         "$where": where})
    return [int(r.get("total_foodborne_illness_risk") or 0)
            + int(r.get("total_good_retail_practices") or 0) for r in rows]


def marin_inspections():
    """Collapse Marin's violation-level rows to one record per inspection.

    Marin publishes each inspector's name. The analysis only needs to tell people
    apart, so a name becomes a number here and goes no further."""
    rows = q_all(MARIN, **{"$select": "inspection_id,business_id,inspection_date,inspector,"
                                      "inspection_type,inspection_result,violation_code"})
    out, people = {}, {"": None}
    for r in rows:
        iid = r.get("inspection_id")
        if not iid:
            continue
        d = out.setdefault(iid, {"biz": dq(r.get("business_id")),
                                 "yr": str(r.get("inspection_date"))[:4],
                                 "day": str(r.get("inspection_date"))[:10],
                                 "who": people.setdefault(dq(r.get("inspector")), len(people)),
                                 "type": dq(r.get("inspection_type")),
                                 "res": dq(r.get("inspection_result")), "v": 0})
        if r.get("violation_code"):
            d["v"] += 1
    return out


# --------------------------------------------------------------------------- 1
def colorado():
    print("\n### 1.6  Tri-County flag semantics: do fc01-29 / fc30-56 sum to the totals?")
    ok = 0
    sample = q(TRI, **{"$select": "*", "$limit": 200, "$where": "service_desc like '%Routine%'"})
    for r in sample:
        fr = sum(int(r.get(f"fc{i:02d}", 0) or 0) for i in range(1, 30))
        gr = sum(int(r.get(f"fc{i:02d}", 0) or 0) for i in range(30, 57))
        ok += (fr == int(r.get("total_foodborne_illness_risk") or 0)
               and gr == int(r.get("total_good_retail_practices") or 0))
    print(f"     {ok}/{len(sample)} match  ->  flag=1 means CITED")

    lo, hi = WINDOW
    b_where = f"inspectiontype='ROUTINE INSPECTION' and inspectiondate between '{lo}' and '{hi}'"
    t_where = f"service_desc like '%Routine%' and activity_date between '{lo}' and '{hi}'"

    print("\n### 1.1  Violations per routine inspection, all facilities")
    bv, tv = boulder_violations_per_inspection(b_where), tri_violations_per_inspection(t_where)
    print(f"     Boulder     mean={st.mean(bv):.2f}  median={st.median(bv):.0f}  n={len(bv)}")
    print(f"     Tri-County  mean={st.mean(tv):.2f}  median={st.median(tv):.0f}  n={len(tv)}")
    print(f"     ratio {st.mean(tv)/st.mean(bv):.2f}x")

    print("\n### 1.2  Within Tri-County: three counties, one agency")
    for c in ["Adams", "Arapahoe", "Douglas"]:
        v = tri_violations_per_inspection(f"county='{c}' and {t_where}")
        print(f"     {c:<10} mean={st.mean(v):.2f}  median={st.median(v):.0f}  n={len(v)}")

    print("\n### 1.3  Chain-as-control")
    print(f"     {'chain':<14}{'Boulder':>9}{'n':>5}{'Tri-Cty':>9}{'n':>5}{'diff':>8}")
    tot_b, tot_t = [], []
    for c in CHAINS:
        bc = boulder_violations_per_inspection(f"upper(facilityname) like '%{c}%' and {b_where}")
        tc = tri_violations_per_inspection(f"upper(program_identifier) like '%{c}%' and {t_where}")
        if bc and tc:
            tot_b.append(st.mean(bc)); tot_t.append(st.mean(tc))
            print(f"     {c:<14}{st.mean(bc):>9.2f}{len(bc):>5}{st.mean(tc):>9.2f}{len(tc):>5}"
                  f"{st.mean(tc)-st.mean(bc):>+8.2f}")
    print(f"     {'POOLED':<14}{st.mean(tot_b):>9.2f}{'':>5}{st.mean(tot_t):>9.2f}{'':>5}"
          f"{st.mean(tot_t)-st.mean(tot_b):>+8.2f}   ({st.mean(tot_t)/st.mean(tot_b):.2f}x)")

    print("\n### 1.4  The denominator: what did Boulder actually evaluate?")
    rows = q_all(BOULDER, **{"$select": "facilityid,inspectiondate,violationstatus,violationcode",
                             "$where": b_where})
    items, evaluated, out = defaultdict(int), defaultdict(int), defaultdict(int)
    codes, status = set(), Counter()
    for r in rows:
        k = (r.get("facilityid"), r.get("inspectiondate"))
        s = str(r.get("violationstatus") or "")
        items[k] += 1
        status[s] += 1
        evaluated[k] += (s == "In" or s.startswith("Out"))
        out[k] += s.startswith("Out")
        if r.get("violationcode"):
            codes.add(str(r["violationcode"]))
    ks = list(items)
    rate = st.mean([out[k] / evaluated[k] for k in ks if evaluated[k]])
    print(f"     form items / inspection        {st.mean([items[k] for k in ks]):.1f}")
    print(f"     items EVALUATED / inspection   {st.mean([evaluated[k] for k in ks]):.1f}")
    print(f"     violations / inspection        {st.mean([out[k] for k in ks]):.2f}")
    print(f"     Out-rate per EVALUATED item    {rate*100:.1f}%   vs Tri-County {st.mean(tv)/56*100:.1f}% if all 56")
    print(f"     distinct Boulder violation codes: {len(codes)}  (same FC01-FC56 instrument)")
    print(f"     Not Observed {status['Not Observed']/len(rows)*100:.1f}%, "
          f"Not Applicable {status['Not Applicable']/len(rows)*100:.1f}% of items")
    ev = st.mean([evaluated[k] for k in ks])
    print(f"     smallest possible gap {st.mean(tv)/56/rate:.2f}x (Tri-County checked all 56); "
          f"if it checked {ev:.1f} like Boulder, {st.mean(tv)/ev*100:.0f}% and {st.mean(tv)/ev/rate:.2f}x")

    print("\n### 1.5  Montgomery County MD uses the same vocabulary very differently")
    shares = []
    for col in MONTGOMERY_ITEMS:
        d = q(("data.montgomerycountymd.gov", "dkrp-gr48"),
              **{"$select": f"{col},count(*) as n", "$group": col, "$order": "n desc", "$limit": 12})
        tot = sum(int(r["n"]) for r in d)
        no = sum(int(r["n"]) for r in d if r.get(col) == "Not Observed")
        shares.append(no / tot * 100)
        print(f"     {col:<36} Not Observed = {shares[-1]:.1f}%")
    print(f"     average of {len(shares)} items: {st.mean(shares):.1f}%")


# ------------------------------------------------------------------------- 2.1
def marin_break():
    R = [d for d in marin_inspections().values() if d["type"] == "Routine" and d["yr"].isdigit()]
    by = defaultdict(list)
    for d in R:
        by[d["yr"]].append(d)

    print("\n### 2.1 / 2.2b  Marin by year")
    print(f"     {'yr':<6}{'n':>7}{'NOVIOL':>9}{'MAJOR':>8}{'MINOR':>8}{'v/insp':>9}{'v per viol insp':>17}")
    for y in sorted(by):
        g = by[y]; n = len(g); c = Counter(d["res"] for d in g)
        viol = [d["v"] for d in g if d["res"] != "NOVIOL"]
        print(f"     {y:<6}{n:>7}{c['NOVIOL']/n*100:>8.0f}%{c['VIOLFOUND']/n*100:>7.0f}%"
              f"{c['VIOLMINOR']/n*100:>7.0f}%{sum(d['v'] for d in g)/n:>9.2f}"
              f"{(sum(viol)/len(viol) if viol else 0):>17.2f}")

    clear = lambda ys: st.mean([d["res"] == "NOVIOL" for d in R if int(d["yr"]) in ys]) * 100
    print(f"     no violation found: {clear(range(2014, 2019)):.1f}% through 2018, "
          f"{clear({2019, 2020, 2022, 2023, 2024, 2025}):.1f}% in 2019-2025 without 2021, "
          f"{clear({2021}):.1f}% in 2021")

    print("\n### 2.2  Is the 2019 break staff turnover, or the department?")
    pre, post = defaultdict(list), defaultdict(list)
    for d in R:
        (pre if int(d["yr"]) <= 2018 else post)[d["who"]].append(d["v"])
    both = [w for w in pre if w in post and len(pre[w]) >= 40 and len(post[w]) >= 40]
    print(f"     {'inspector':<24}{'pre-2019':>10}{'n':>6}{'2019+':>9}{'n':>6}{'change':>9}")
    for label, w in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", sorted(both, key=lambda w: -st.mean(pre[w]))):
        a, b = st.mean(pre[w]), st.mean(post[w])
        print(f"     {label:<24}{a:>10.2f}{len(pre[w]):>6}{b:>9.2f}{len(post[w]):>6}{b-a:>+9.2f}")
    A = st.mean([st.mean(pre[w]) for w in both]); B = st.mean([st.mean(post[w]) for w in both])
    print(f"     same-inspector pooled {A:.2f} -> {B:.2f}  ({(B-A)/A*100:+.0f}%), "
          f"all same direction: {all(st.mean(post[w]) < st.mean(pre[w]) for w in both)}")

    ap = [d["v"] for d in R if int(d["yr"]) <= 2018]; aq = [d["v"] for d in R if int(d["yr"]) >= 2019]
    print(f"     department-wide       {st.mean(ap):.2f} -> {st.mean(aq):.2f}  ({st.mean(aq)/st.mean(ap):.2f}x)")

    bp, bq_ = defaultdict(list), defaultdict(list)
    for d in R:
        (bp if int(d["yr"]) <= 2018 else bq_)[d["biz"]].append(d["v"])
    same = [b for b in bp if b in bq_ and len(bp[b]) >= 2 and len(bq_[b]) >= 2]
    print(f"     SAME {len(same)} businesses  {st.mean([st.mean(bp[b]) for b in same]):.2f} -> "
          f"{st.mean([st.mean(bq_[b]) for b in same]):.2f}")


# ------------------------------------------------------------------------ 2.1b
def listing():
    """From October 2018 the public file mostly lists one violation per inspection,
    and the comment sends the reader to the county for the full report."""
    routine = """inspection_type in ('Routine','"Routine"')"""
    print("\n### 2.1b  What changed: the public file stopped listing every violation")
    months = q(MARIN, **{"$select": "date_trunc_ym(inspection_date) as m,count(violation_code) as v,"
                                    "count(distinct inspection_id) as n",
                         "$where": f"{routine} and inspection_date between '2018-01-01' and '2020-03-31'",
                         "$group": "m", "$order": "m"})
    print("     listed per routine inspection, by month")
    for r in months:
        print(f"     {r['m'][:7]}  {int(r['v'])/int(r['n']):.2f}  (n={r['n']})")
    print("     routine inspections that found a violation")
    for lo, hi, label in [("2018-01-01", "2018-10-15", "Jan to mid-Oct 2018"),
                          ("2018-11-01", "2019-10-01", "Nov 2018 to Sep 2019")]:
        rows = q(MARIN, **{"$select": "inspection_id,count(violation_code) as v,sum(case("
                                      "inspector_comments like '%inspection report%',1,true,0)) as c",
                           "$where": f"{routine} and inspection_result != 'NOVIOL' and "
                                     f"inspection_date >= '{lo}' and inspection_date < '{hi}'",
                           "$group": "inspection_id", "$limit": 50000})
        one = sum(int(r["v"]) == 1 for r in rows); note = sum(int(r["c"]) > 0 for r in rows)
        print(f"     {label:<21} n={len(rows):<5} list exactly one: {one/len(rows)*100:.0f}%   "
              f"comment points to the report: {note/len(rows)*100:.0f}%")


# ------------------------------------------------------------------------- 2.3
def inspector():
    R = [d for d in marin_inspections().values()
         if d["type"] == "Routine" and d["who"] and d["yr"].isdigit()]
    inspector_spread(R, "2.3   all years")
    # After September 2018 the count is partly how many violations the file lists.
    inspector_spread([d for d in R if d["day"] < "2018-10-01"], "2.3b  before the file changed")


def inspector_spread(R, title):
    gm = st.mean([d["v"] for d in R])
    print(f"\n### {title}: {len(R)} routine inspections, {len({d['biz'] for d in R})} businesses, "
          f"{len({d['who'] for d in R})} inspectors, mean {gm:.2f} violations")

    bizv, bizw, yv = defaultdict(list), defaultdict(set), defaultdict(list)
    for d in R:
        bizv[d["biz"]].append(d["v"]); bizw[d["biz"]].add(d["who"]); yv[d["yr"]].append(d["v"])
    multi = {b for b in bizw if len(bizw[b]) >= 2}
    bm = {b: st.mean(bizv[b]) for b in multi}
    ym = {y: st.mean(v) for y, v in yv.items()}

    stages = {"raw": lambda d: d["v"],
              "- business mean": lambda d: d["v"] - bm[d["biz"]],
              "- business - year": lambda d: d["v"] - bm[d["biz"]] - (ym[d["yr"]] - gm)}
    for label, f in stages.items():
        acc = defaultdict(list)
        for d in R:
            if label == "raw" or d["biz"] in multi:
                acc[d["who"]].append(f(d))
        means = [st.mean(v) for v in acc.values() if len(v) >= 100]
        print(f"     {label:<20} {len(means)} inspectors with 100+, spread {min(means):+.2f} to {max(means):+.2f}  "
              f"range={max(means)-min(means):.2f} = {(max(means)-min(means))/gm*100:.0f}% of mean  "
              f"sd={st.pstdev(means):.2f}")

    vt = st.pvariance([d["v"] for d in R])
    vb = st.pvariance([st.mean(v) for v in bizv.values() if len(v) >= 3])
    acc = defaultdict(list)
    for d in R:
        acc[d["who"]].append(d["v"])
    vi = st.pvariance([st.mean(v) for v in acc.values() if len(v) >= 100])
    print(f"     variance shares: business {vb/vt*100:.0f}%  inspector {vi/vt*100:.0f}%  (total {vt:.2f})")


# ------------------------------------------------------------------------ 2.2c
def provenance():
    rows = q_all(MARIN)
    yr = lambda r: str(r.get("inspection_date"))[:4]
    years = sorted({yr(r) for r in rows if yr(r).isdigit()})
    print("\n### 2.2c  Does the 2019 break look like a migration?")
    print(f"     {'yr':<6}{'rows':>7}{'name quoted':>14}{'inspector quoted':>18}"
          f"{'id min':>9}{'id max':>9}{'inspector fill':>16}{'placard':>9}{'description':>13}")
    for y in years:
        g = [r for r in rows if yr(r) == y]
        ids = [int(r["inspection_id"]) for r in g if str(r.get("inspection_id", "")).isdigit()]
        quoted = lambda f: sum(1 for r in g if str(r.get(f, "")).startswith('"')) / len(g) * 100
        fill = lambda f: sum(1 for r in g if r.get(f) not in (None, "")) / len(g) * 100
        print(f"     {y:<6}{len(g):>7}{quoted('business_name'):>13.0f}%{quoted('inspector'):>17.0f}%"
              f"{min(ids):>9}{max(ids):>9}{fill('inspector'):>15.0f}%"
              f"{fill('placard'):>8.0f}%{fill('violation_description'):>12.0f}%")
    print("     -> ids continuous and the extract fingerprint changes at 2025, so no sign of a")
    print("        migration; violation_description does drop at the break, see listing()")


# --------------------------------------------------------------------------- 3
def screen():
    print("\n### 3  Does the publisher record non-observations or the inspector?")
    for dom, ds, label in [
            ("data.colorado.gov", "tuvj-xz3m", "Boulder County CO"),
            ("data.montgomerycountymd.gov", "dkrp-gr48", "Montgomery County MD"),
            ("data.marincounty.gov", "73zb-z5me", "Marin County CA"),
            ("data.colorado.gov", "869n-zj3f", "Tri-County CO"),
            ("data.kingcounty.gov", "r878-4sxa", "King County WA"),
            ("data.cityofchicago.org", "4ijn-s7e5", "Chicago IL"),
            ("data.cityofnewyork.us", "43nn-pn8j", "New York NY"),
            ("data.fultoncountyga.gov", "56iw-x8kz", "Fulton County GA"),
            ("data.cincinnati-oh.gov", "rg6p-b3h3", "Cincinnati OH"),
            ("data.delaware.gov", "384s-wygj", "Delaware"),
            ("data.brla.gov", "ux2t-b9wr", "Baton Rouge LA")]:
        try:
            cols = list(q((dom, ds), **{"$limit": 1})[0].keys())
            named = any("inspector" == c or c.startswith("inspector_") and c == "inspector" for c in cols)
            print(f"     {label:<22} {ds:<12} inspector={'YES' if 'inspector' in cols else 'no':<4} "
                  f"cols={len(cols)}")
        except Exception as e:
            print(f"     {label:<22} {ds:<12} ERR {type(e).__name__}")
    print("     (non-observation recording is a value-level property; see colorado() 1.4 and 1.5)")


# --------------------------------------------------------------------------- 4
def replicate():
    """How common is a Marin-sized break? Check three other long series."""
    def flag(series):
        ys = sorted(series)
        return [f"{a}->{b} ({series[b]/series[a]:.2f}x)" for a, b in zip(ys, ys[1:])
                if series[a] > 0 and not 0.65 <= series[b] / series[a] <= 1.54]

    print("\n### 4  Is the Marin break typical?\n")
    rows = q_all(BOULDER, **{"$select": "facilityid,inspectiondate,violationstatus",
                             "$where": "inspectiontype='ROUTINE INSPECTION'"})
    per, yr = defaultdict(int), {}
    for r in rows:
        k = (r.get("facilityid"), r.get("inspectiondate"))
        per[k] += str(r.get("violationstatus", "")).startswith("Out")
        yr[k] = str(r.get("inspectiondate"))[:4]
    byy = defaultdict(list)
    for k, v in per.items():
        if yr[k].isdigit():
            byy[yr[k]].append(v)
    S = {y: st.mean(v) for y, v in byy.items() if len(v) >= 150}
    print("  Boulder CO, violations per routine inspection (same measure as Marin):")
    print("   ", "  ".join(f"{y}:{S[y]:.2f}" for y in sorted(S)))
    print("    breaks >35%:", flag(S) or "none")

    for dom, ds, field, hit, label, floor in [
            ("data.cityofchicago.org", "4ijn-s7e5", "results", "Fail", "Chicago, share failing", 2000),
            ("data.cityofnewyork.us", "43nn-pn8j", "critical_flag", "Critical",
             "NYC, share critical", 5000)]:
        d = q((dom, ds), **{"$select": f"date_extract_y(inspection_date) AS y,{field},count(*) AS n",
                            "$group": f"y,{field}", "$order": "y", "$limit": 500})
        tot, sub = defaultdict(int), defaultdict(int)
        for r in d:
            y = str(r["y"]); n = int(r["n"]); tot[y] += n
            if r.get(field) == hit:
                sub[y] += n
        S = {y: sub[y] / tot[y] for y in tot if tot[y] >= floor and y != "1900"}
        print(f"\n  {label}:")
        print("   ", "  ".join(f"{y}:{S[y]*100:.1f}%" for y in sorted(S)))
        print("    breaks >35%:", flag(S) or "none")
    print("\n  -> Marin is the outlier, because its file changed (2.1b). Chicago/NYC use coarser measures than a")
    print("     violation count, and NYC's series only reaches back to 2022.")


SECTIONS = {"colorado": colorado, "break": marin_break, "listing": listing, "inspector": inspector,
            "provenance": provenance, "screen": screen, "replicate": replicate}

if __name__ == "__main__":
    want = sys.argv[1:] or list(SECTIONS)
    for name in want:
        if name not in SECTIONS:
            sys.exit(f"unknown section {name!r}; pick from {', '.join(SECTIONS)}")
        SECTIONS[name]()
