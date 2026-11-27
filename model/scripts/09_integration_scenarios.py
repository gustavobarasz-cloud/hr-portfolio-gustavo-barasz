"""
Step 09: Duplication map and integration scenarios A / B / C.

Question: how much of the $13.6M synergy target can the combined workforce
deliver, at what one-time cost, and with what risk?

Method
  1. Duplication map. Every add-on position gets a role group:
       - capability (protected): hardware engineering, manufacturing, supply
         chain, field service, software developers, sales coverage. This is
         what Nebuchadnezzar is buying; no scenario removes it, except the
         sales-coverage lever in C, which is flagged as a revenue risk.
       - duplicate leadership, back office, IT infrastructure and support,
         marketing and customer service, business support: work the platform
         already does.
     The platform side has one structural lever: the department-leader layer
     found in step 01 (42 leaders, median 3 direct reports).
     Design decision (Nov 27, with Gus): merge department leaders in pairs.
     Each kept leader runs 6-9 regional leaders; function heads keep 2-3
     directs. Rejected: removing the whole layer ($19.9M, function heads with
     12-18 directs, past McKinsey's 11-15 facilitator range for Technology);
     pairs plus folding Compliance into Legal and Strategy into Finance
     ($14.9M), kept as a later option.
  2. Seven levers, each with explicit settings. A setting is a list of
     positions, chosen by rule (role first, then lowest position ID), never
     by percentage. Scenarios are combinations of settings, so every dollar
     traces back to named roles.
  3. Run-rate savings = base pay x benefits load (1 / 0.702, BLS ECEC June
     2025), for FILLED positions only. Vacant positions removed save nothing
     against the baseline P&L, which already excludes them.
  4. One-time costs:
       - Severance on base pay: P-level 1 week per year of service (the most
         common formula, WorldatWork via SHRM); managers and executives 2 weeks
         per year (median for officers/executives, PlanSponsor). Minimum 4
         weeks, maximum 26 weeks (common floor and cap: Hewitt, Pave).
         Tenure: the platform's own records; the add-on uses the BLS median
         for manufacturing, 4.9 years (Employee Tenure, January 2026).
       - Benefits continuation: 3 months of the non-wage cost (SHRM: 3 months
         is typical for non-cash severance benefits).
       - Retention awards for key add-on talent: 40% of base for salaried
         employees, 140% for the CEO if kept (WTW 2024 M&A Retention Study
         averages). The pool is checked against WTW's "under 2% of purchase
         price".
       - Other integration costs (systems, program office, advisors):
         ASSUMPTION 0.5x run-rate savings, so that the total lands inside
         Deloitte's 0.5x-1.5x range for one-time costs. The check below tests
         the total, not just this line.
  5. Ramp to full run rate: 40% in year 1, 80% in year 2, 100% in year 3
     (BCG: 70% of buyers need 2-3 years; average 2.8).
  6. Capacity checks after each scenario: manager spans against McKinsey's
     archetypes (player/coach 3-5, coach 6-7, supervisor 8-10, facilitator
     11-15), and HR staff per 100 employees against SHRM's 2025 median (1.98).

Outputs (data/outputs/)
  duplication_map.csv        one row per add-on position with its role group
  lever_options.csv          every lever x setting: positions, savings, one-time cost
  scenario_positions.csv     each removed position, the lever and scenarios that remove it
  integration_scenarios.csv  A / B / C totals, payback, EBITDA bridge, checks
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "outputs"

LOAD = 1 / 0.702                      # BLS ECEC June 2025
ADDON_TENURE_YEARS = 4.9              # BLS median tenure, manufacturing, Jan 2026
PLATFORM_TENURE_FALLBACK = 3.8        # BLS median, professional & business services, Jan 2026
SEV_WEEKS_PER_YEAR = {"P": 1, "M": 2, "E": 2}
SEV_MIN_WEEKS, SEV_MAX_WEEKS = 4, 26
BENEFIT_MONTHS = 3
RETENTION_PCT = 0.40                  # WTW 2024: salaried employees, total award
RETENTION_PCT_CEO = 1.40              # WTW 2024: CEO
OTHER_ONE_TIME_X = 0.5                # ASSUMPTION: systems, PMO, advisors as a multiple of run-rate savings
RAMP = [0.40, 0.80, 1.00]             # BCG: 2-3 years to full run rate
SHRM_HR_PER_100 = 1.98                # SHRM CHRO benchmarking 2025 median

plat = pd.read_csv(CLEAN / "platform_positions_priced.csv")
addon = pd.read_csv(CLEAN / "addon_positions.csv")
deal = pd.read_csv(OUT / "deal_terms.csv").set_index("item").value
pnl = pd.read_csv(OUT / "baseline_pnl.csv")
TARGET = float(deal["Run-rate cost synergy target ($M)"])
PRICE = float(deal["Purchase price, enterprise value ($M)"])
ADDON_EBITDA = float(pnl[(pnl.company == "Add-on") & (pnl.line == "EBITDA (approx.)")].value.iloc[0])
COMBINED_EBITDA = float(deal["Combined EBITDA before synergies ($M)"])

addon["lvl"] = addon.level.str[0]
plat["lvl"] = plat.level.str[0]

# ---------------------------------------------------------------- 1. duplication map
CAPABILITY_FAMILIES = {"Hardware Engineering", "Product & Program Management", "Manufacturing & Production",
                       "Supply Chain & Logistics", "Field Service & Maintenance"}
IT_SUPPORT_SOC = {"15-1211", "15-1212", "15-1231", "15-1232", "15-1241", "15-1242", "15-1244"}


def role_group(r):
    if r.level == "E1 Executive":
        return "Leadership"
    if r.level == "M3 Function head":
        return "Leadership" if r.function in {"Finance", "Human Resources", "Marketing", "Technology", "Sales"} \
            else "Capability (protected)"           # Operations and Engineering heads run the device business
    if r.job_family in CAPABILITY_FAMILIES:
        return "Capability (protected)"
    if r.job_family in {"Finance & Accounting", "Human Resources", "Legal, Risk & Compliance"}:
        return "Back office"
    if r.job_family == "Software & IT":
        return "IT infrastructure & support" if r.soc_code in IT_SUPPORT_SOC else "Capability (protected)"
    if r.job_family == "Marketing" or r.soc_code == "43-4051":
        return "Marketing & customer service"
    if r.job_family == "Operations & Business Support":
        return "Business support"
    if r.job_family == "Sales & Account Management":
        return "Sales coverage"
    return "Capability (protected)"


addon["role_group"] = addon.apply(role_group, axis=1)
plat_family_counts = plat[plat.filled].groupby("job_family").size()
addon["platform_same_family"] = addon.job_family.map(plat_family_counts).fillna(0).astype(int)
addon[["desk_id", "function", "job_family", "soc_code", "soc_title", "level", "role_group",
       "platform_same_family", "base_pay_2025"]].to_csv(OUT / "duplication_map.csv", index=False)


# ---------------------------------------------------------------- 2. levers
def pick(df, soc, n=None, level=None, function=None):
    """Positions with this SOC code (and level/function if given), lowest IDs first."""
    s = df[df.soc_code == soc]
    if level:
        s = s[s.level == level]
    if function:
        s = s[s.function == function]
    s = s.sort_values("desk_id")
    ids = list(s.desk_id)
    if n is not None:
        assert len(ids) >= n, (soc, level, n, len(ids))
        ids = ids[:n]
    return ids


A = addon
HEAD = "M3 Function head"
lev = {}

lev["Leadership"] = {
    "Off": [],
    "Light": pick(A, "11-3031", level=HEAD) + pick(A, "11-3121", level=HEAD),
}
lev["Leadership"]["Medium"] = lev["Leadership"]["Light"] + pick(A, "11-2021", level=HEAD) + pick(A, "11-3021", level=HEAD)
lev["Leadership"]["Full"] = lev["Leadership"]["Medium"] + pick(A, "11-1011") + pick(A, "11-2022", level=HEAD)

lev["Back office"] = {
    "Off": [],
    "Light": pick(A, "11-3031", 1, level="M1 Team leader") + pick(A, "13-2051") + pick(A, "43-3031")
    + pick(A, "13-1071", 1) + pick(A, "23-1011"),
}
lev["Back office"]["Medium"] = lev["Back office"]["Light"] + pick(A, "13-2011", 3) + pick(A, "13-1071", 2)[1:] \
    + pick(A, "13-1151")
lev["Back office"]["Full"] = lev["Back office"]["Medium"] + pick(A, "11-3031", 2, level="M1 Team leader")[1:] \
    + pick(A, "13-1071", 3)[2:]

lev["IT infrastructure & support"] = {
    "Off": [],
    "Light": pick(A, "15-1232", 5),
}
lev["IT infrastructure & support"]["Medium"] = lev["IT infrastructure & support"]["Light"] + pick(A, "15-1231") \
    + pick(A, "15-1244", 1) + pick(A, "15-1242")
lev["IT infrastructure & support"]["Full"] = lev["IT infrastructure & support"]["Medium"] + pick(A, "15-1241", 2) \
    + pick(A, "15-1211", 2) + pick(A, "15-1244", 2)[1:]

lev["Marketing & customer service"] = {
    "Off": [],
    "Medium": pick(A, "11-2032") + pick(A, "27-3031") + pick(A, "13-1161", 2) + pick(A, "43-4051"),
}
lev["Marketing & customer service"]["Full"] = lev["Marketing & customer service"]["Medium"] \
    + pick(A, "11-2021", 2, level="M1 Team leader") + pick(A, "13-1161", 4)[2:]

lev["Business support"] = {
    "Off": [],
    "Light": pick(A, "43-9061") + pick(A, "43-9021") + pick(A, "43-6011", 1),
}
lev["Business support"]["Medium"] = lev["Business support"]["Light"] + pick(A, "11-3012") + pick(A, "13-1111", 3) \
    + pick(A, "13-1199", 2) + pick(A, "43-6014")
lev["Business support"]["Full"] = lev["Business support"]["Medium"] + pick(A, "13-1111", 6)[3:] \
    + pick(A, "13-1199", 5)[2:] + pick(A, "43-6011", 2)[1:] + pick(A, "11-1021", 2, level="P Professional")

lev["Sales coverage"] = {
    "Off": [],
    "Full": pick(A, "11-2022", level="P Professional") + pick(A, "41-9099") + pick(A, "41-3091", 1),
}

# Platform: department-leader layer. Outside Sales, every department leader
# manages 3 regional leaders. Merge them in pairs within each function (a
# trio when the count is odd): the kept leader manages 6 (or 9) regional
# leaders, McKinsey's "coach" (6-7) or "supervisor" (8-10) range.
P = plat.copy()
dl = P[(P.layer == 3) & (P.function != "Sales")].sort_values("desk_id")
merge_dl, reassign = [], {}
for fn, g in dl.groupby("function"):
    ids = list(g.desk_id)
    groups = [ids[i:i + 2] for i in range(0, len(ids), 2)]
    if len(groups[-1]) == 1:
        groups[-2] = groups[-2] + groups[-1]
        groups = groups[:-1]
    for grp in groups:
        for gone in grp[1:]:
            merge_dl.append(gone)
            reassign[gone] = grp[0]

# Regional leaders with only 2 direct reports: merge in pairs under the same
# (post-merge) parent, preferring to remove a vacant seat first.
P["parent_after_dl"] = P.parent_id.map(lambda x: reassign.get(x, x))
rl2 = P[(P.layer == 4) & (P.is_manager) & (P.span_all == 2)].copy()
merge_rl, reassign_rl = [], {}
for parent, g in rl2.groupby("parent_after_dl"):
    g = g.sort_values(["filled", "desk_id"], ascending=[True, True])   # vacant first
    ids = list(g.desk_id)
    for i in range(0, len(ids) - 1, 2):
        gone, keep = ids[i], ids[i + 1]
        merge_rl.append(gone)
        reassign_rl[gone] = keep

lev["Platform layers"] = {"Off": [], "Medium": merge_dl, "Full": merge_dl + merge_rl}

LEVER_ORDER = ["Leadership", "Back office", "IT infrastructure & support", "Marketing & customer service",
               "Business support", "Sales coverage", "Platform layers"]
LEVER_COMPANY = {k: ("Platform" if k == "Platform layers" else "Add-on") for k in LEVER_ORDER}

SCENARIOS = {
    "A": {"name": "Share the back office", "settings": {
        "Leadership": "Light", "Back office": "Light", "IT infrastructure & support": "Light",
        "Marketing & customer service": "Off", "Business support": "Light", "Sales coverage": "Off",
        "Platform layers": "Off"}},
    "B": {"name": "Integrate functions, fix the narrow layer", "settings": {
        "Leadership": "Medium", "Back office": "Medium", "IT infrastructure & support": "Medium",
        "Marketing & customer service": "Medium", "Business support": "Medium", "Sales coverage": "Off",
        "Platform layers": "Medium"}},
    "C": {"name": "Full integration", "settings": {
        "Leadership": "Full", "Back office": "Full", "IT infrastructure & support": "Full",
        "Marketing & customer service": "Full", "Business support": "Full", "Sales coverage": "Full",
        "Platform layers": "Full"}},
}

# ---------------------------------------------------------------- 3-4. money per position
pos = pd.concat([
    addon.assign(company="Add-on", tenure=ADDON_TENURE_YEARS, title=addon.soc_title)[
        ["desk_id", "company", "function", "job_family", "level", "lvl", "soc_code", "title", "base_pay_2025", "filled", "tenure", "is_manager"]],
    plat.assign(company="Platform", tenure=plat.tenure_years.fillna(PLATFORM_TENURE_FALLBACK), title=plat.job_name)[
        ["desk_id", "company", "function", "job_family", "level", "lvl", "soc_code", "title", "base_pay_2025", "filled", "tenure", "is_manager"]],
])
pos["desk_id"] = pos.desk_id.astype(str)
pos["sev_weeks"] = (pos.lvl.map(SEV_WEEKS_PER_YEAR) * pos.tenure).clip(SEV_MIN_WEEKS, SEV_MAX_WEEKS)
pos["run_rate"] = pos.base_pay_2025 * LOAD * pos.filled / 1e6
pos["severance"] = pos.base_pay_2025 * pos.sev_weeks / 52 * pos.filled / 1e6
pos["hr_filled"] = ((pos.job_family == "Human Resources") & pos.filled).astype(int)
pos["benefits_cont"] = pos.base_pay_2025 * (LOAD - 1) * BENEFIT_MONTHS / 12 * pos.filled / 1e6
pos = pos.set_index(["company", "desk_id"])


def ids_of(lever, setting):
    return [(LEVER_COMPANY[lever], str(i)) for i in lev[lever][setting]]


opt_rows = []
for lever in LEVER_ORDER:
    for setting, ids in lev[lever].items():
        s = pos.loc[ids_of(lever, setting)] if ids else pos.iloc[0:0]
        opt_rows.append({"lever": lever, "company": LEVER_COMPANY[lever], "setting": setting,
                         "positions": len(s), "filled": int(s.filled.sum()),
                         "run_rate_musd": s.run_rate.sum(), "severance_musd": s.severance.sum(),
                         "benefits_cont_musd": s.benefits_cont.sum(), "hr_removed": int(s.hr_filled.sum()),
                         "roles": "; ".join(f"{t} ({n})" for t, n in s.title.value_counts().items())})
options = pd.DataFrame(opt_rows)
options.to_csv(OUT / "lever_options.csv", index=False, float_format="%.4f")

# ---------------------------------------------------------------- scenario totals and checks
removed_rows = []
for lever in LEVER_ORDER:
    for setting, ids in lev[lever].items():
        for c, i in ids_of(lever, setting):
            removed_rows.append({"company": c, "desk_id": i, "lever": lever, "setting": setting})
rem = pd.DataFrame(removed_rows)
sp = []
for (c, i, lever), g in rem.groupby(["company", "desk_id", "lever"]):
    row = {"company": c, "desk_id": i, "lever": lever, "title": pos.loc[(c, i)].title}
    for k, sc in SCENARIOS.items():
        row[f"in_{k}"] = sc["settings"][lever] in set(g.setting)
    sp.append(row)
spos = pd.DataFrame(sp).sort_values(["lever", "company", "desk_id"])
spos.to_csv(OUT / "scenario_positions.csv", index=False)

# Retention recipients: key add-on talent that stays, in priority order.
RET_COUNT = {"A": 15, "B": 25, "C": 40}
prio = addon.copy()
prio["rank_key"] = 9
prio.loc[prio.level == "E1 Executive", "rank_key"] = 0
prio.loc[prio.level == HEAD, "rank_key"] = 1
prio.loc[(prio.function.isin(["Engineering", "Technology"])) & (prio.level == "M1 Team leader"), "rank_key"] = 2
prio.loc[prio.soc_code.isin(["41-9031", "17-2061", "17-2071", "17-2072"]), "rank_key"] = 3
prio.loc[prio.soc_code.isin(["15-1252", "15-1221"]), "rank_key"] = 4
prio = prio.sort_values(["rank_key", "base_pay_2025", "desk_id"], ascending=[True, False, True])

# Export the top of the ranking so the site's scenario modeler can recompute the pool for any lever mix.
# Only the Leadership lever ever removes a ranked person (checked here); settings are nested, so the
# first setting that removes someone is enough.
LEAD_ORDER = ["Off", "Light", "Medium", "Full"]
other_full = {str(i) for l in LEVER_ORDER if l != "Leadership" for st in lev[l] for i in lev[l][st]}
top = prio.head(60).copy()
assert not (set(top.desk_id.astype(str)) & other_full), "a retention recipient is removed by a non-leadership lever"
for a_, b_ in zip(LEAD_ORDER, LEAD_ORDER[1:]):
    assert set(lev["Leadership"][a_]) <= set(lev["Leadership"][b_]), "leadership settings are not nested"
def removed_at(i):
    for k, st in enumerate(LEAD_ORDER):
        if i in set(lev["Leadership"][st]):
            return k
    return None
top["award_musd"] = top.base_pay_2025 * top.level.eq("E1 Executive").map({True: RETENTION_PCT_CEO, False: RETENTION_PCT}) / 1e6
top["leadership_removed_at"] = top.desk_id.map(removed_at)
top[["desk_id", "soc_title", "level", "award_musd", "leadership_removed_at"]].to_csv(OUT / "retention_ranking.csv", index=False, float_format="%.6f")

hr_family_all = int(((plat.job_family == "Human Resources") & plat.filled).sum()
                    + ((addon.job_family == "Human Resources") & addon.filled).sum())
combined_filled = int(plat.filled.sum() + addon.filled.sum())

sc_rows = []
for k, sc in SCENARIOS.items():
    ids = [x for lever in LEVER_ORDER for x in ids_of(lever, sc["settings"][lever])]
    assert len(ids) == len(set(ids)), "a position is removed by two levers"
    s = pos.loc[ids]
    run_rate = s.run_rate.sum()
    sev = s.severance.sum() + s.benefits_cont.sum()
    removed_addon = {i for c, i in ids if c == "Add-on"}
    keep = prio[~prio.desk_id.astype(str).isin(removed_addon)].head(RET_COUNT[k])
    retention = (keep.base_pay_2025 * keep.level.eq("E1 Executive").map({True: RETENTION_PCT_CEO, False: RETENTION_PCT})).sum() / 1e6
    other = OTHER_ONE_TIME_X * run_rate
    one_time = sev + retention + other
    capability_cut = int(addon[addon.desk_id.astype(str).isin(removed_addon)].role_group.eq("Capability (protected)").sum())

    # spans after the platform merges
    plat_removed = {i for c, i in ids if c == "Platform"}
    pp = plat[~plat.desk_id.astype(str).isin(plat_removed)].copy()
    rmap = {**{str(a): str(b) for a, b in reassign.items()}, **{str(a): str(b) for a, b in reassign_rl.items()}}

    def resolve(x):
        x = str(int(x)) if pd.notna(x) else None
        while x in rmap and x in plat_removed:
            x = rmap[x]
        return x
    pp["parent_new"] = pp.parent_id.map(resolve)
    spans = pp.groupby("parent_new").size()
    def layer_spans(layer):
        ids = pp[(pp.layer == layer) & (pp.function != "Sales") & pp.is_manager].desk_id.astype(str)
        return spans.reindex(ids).fillna(0)
    fh_spans, dl_spans, rl_spans = layer_spans(2), layer_spans(3), layer_spans(4)
    # payback with the ramp: one-time costs up front, savings build over three years
    cum, t = 0.0, None
    for yr, r in enumerate(RAMP + [1.0] * 7, start=1):
        if t is None and cum + r * run_rate >= one_time:
            t = yr - 1 + (one_time - cum) / (r * run_rate)
        cum += r * run_rate

    hr_left = hr_family_all - int(s.hr_filled.sum())
    heads_after = combined_filled - int(s.filled.sum())
    sc_rows.append({
        "scenario": k, "name": sc["name"], **{f"lever: {l}": sc["settings"][l] for l in LEVER_ORDER},
        "positions_removed": len(ids), "filled_removed": int(s.filled.sum()),
        "addon_removed": len(removed_addon), "addon_share_removed": len(removed_addon) / len(addon),
        "platform_removed": len(plat_removed), "platform_vacant_removed": int((~s.filled).sum()),
        "combined_share_removed": int(s.filled.sum()) / combined_filled,
        "run_rate_musd": run_rate, "pct_of_target": run_rate / TARGET, "gap_to_target_musd": TARGET - run_rate,
        "severance_and_benefits_musd": sev, "retention_musd": retention, "retention_recipients": len(keep),
        "retention_pct_of_price": retention / PRICE, "other_one_time_musd": other, "one_time_musd": one_time,
        "one_time_x_run_rate": one_time / run_rate, "payback_years": t,
        "year1_savings_musd": run_rate * RAMP[0], "year2_savings_musd": run_rate * RAMP[1], "year3_savings_musd": run_rate * RAMP[2],
        "combined_ebitda_before": COMBINED_EBITDA, "combined_ebitda_run_rate": COMBINED_EBITDA + run_rate,
        "price_to_addon_ebitda_plus_savings": PRICE / (ADDON_EBITDA + run_rate),
        "capability_roles_removed": capability_cut,
        "sales_roles_removed": len(ids_of("Sales coverage", sc["settings"]["Sales coverage"])),
        # spans outside Sales (Sales was not redesigned): function heads, department leaders, regional leaders
        "function_head_span_min": int(fh_spans.min()), "function_head_span_max": int(fh_spans.max()),
        "dept_leader_span_min": int(dl_spans.min()), "dept_leader_span_max": int(dl_spans.max()),
        "regional_leaders_span_2_or_less": int(rl_spans.between(1, 2).sum()),
        "hr_per_100_after": hr_left / heads_after * 100,
        "hr_benchmark_per_100": SHRM_HR_PER_100,
    })

scen = pd.DataFrame(sc_rows)
scen.to_csv(OUT / "integration_scenarios.csv", index=False, float_format="%.4f")

pd.set_option("display.width", 200)
print(options[["lever", "setting", "positions", "filled", "run_rate_musd", "severance_musd"]].round(2).to_string(index=False))
print(scen.drop(columns=[c for c in scen.columns if c.startswith("lever: ")]).T.to_string())
print("Duplication map:", addon.role_group.value_counts().to_dict())
