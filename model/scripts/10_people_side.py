"""
Step 10: The people side of scenario B.

Three analyses, each built only from data already in the pipeline plus O*NET Knowledge:

1. Change impact map. Every position in the combined company falls into one group
   by what scenario B does to it. Each group is rated Low / Medium / High on four
   dimensions a change plan has to answer for: the work itself, the skills it
   needs, the manager, and job security. Ratings are rules written below, not
   judgment calls made per group.

2. Skills and knowledge. Where B moves work between people, compare what the
   work requires (O*NET) on each side.
   - Same occupation on both sides => O*NET shows no skill gap. That's the
     finding: the shared-services handover and the cross-sell are knowledge
     transfers about a different business, not reskilling.
   - The knowledge gap is measured from O*NET Knowledge (33 areas, Level 0-7),
     weighted by each company's headcount. That's the curriculum: what the
     platform's people need to learn about a hardware business, and the reverse.
   - Teachers: the add-on specialists B deliberately keeps in each absorbed area.

3. Levels of work. Jaques: each management layer should add a distinct level of
   work. The data can show structural signals (who reports to whom); it cannot
   measure time span of discretion. That needs interviews, so this step writes
   the signals and the decision rule, and the interview guide carries the test.

Outputs (data/outputs/)
  change_impact.csv     group, positions, ratings on four dimensions
  knowledge_gap.csv     33 knowledge areas: weighted level per company and the gap
  shared_occupations.csv  for each absorbed area: share of add-on positions whose
                          occupation also exists at the platform
  layer_signals.csv     structural signals for the department-leader layer
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "outputs"
RAW = ROOT / "data" / "raw" / "onet"

plat = pd.read_csv(CLEAN / "platform_positions_priced.csv")
addon = pd.read_csv(CLEAN / "addon_positions.csv")
dup = pd.read_csv(OUT / "duplication_map.csv")
spos = pd.read_csv(OUT / "scenario_positions.csv", dtype={"desk_id": str})
plat["desk_id"] = plat.desk_id.astype(str)
addon["desk_id"] = addon.desk_id.astype(str)
dup["desk_id"] = dup.desk_id.astype(str)
addon = addon.merge(dup[["desk_id", "role_group"]], on="desk_id")

inB = spos[spos.in_B]
gone_plat = set(inB[inB.company == "Platform"].desk_id)
gone_add = set(inB[inB.company == "Add-on"].desk_id)

# ---------------------------------------------------------------- 1. change impact map
# Receiving teams: platform families that take over the add-on work B consolidates.
RECEIVING = {"Finance & Accounting", "Human Resources", "Legal, Risk & Compliance", "Marketing",
             "Operations & Business Support"}
pf = plat[plat.filled]
removed_dl = set(pf[pf.desk_id.isin(gone_plat)].desk_id)
kept_dl = set(pf[(pf.layer == 3) & (pf.function != "Sales") & ~pf.desk_id.isin(gone_plat)].desk_id)
new_boss = set(pf[pf.parent_id.astype("Int64").astype(str).isin(removed_dl)].desk_id)
it_support_soc = {"15-1211", "15-1212", "15-1231", "15-1232", "15-1241", "15-1242", "15-1244"}


def plat_group(r):
    if r.desk_id in removed_dl:
        return "Platform: department leaders whose roles are merged"
    if r.desk_id in kept_dl:
        return "Platform: department leaders who take on a merged team"
    if r.desk_id in new_boss:
        return "Platform: regional leaders with a new department leader"
    if r.job_family == "Sales & Account Management":
        return "Platform: sales (cross-sell devices)"
    if r.job_family in RECEIVING or r.soc_code in it_support_soc:
        return "Platform: teams that absorb add-on work"
    return "Platform: everyone else"


def add_group(r):
    if r.desk_id in gone_add:
        return "Add-on: roles removed"
    if r.role_group == "Capability (protected)":
        return "Add-on: protected capability (new owner, same work)"
    if r.role_group == "Sales coverage":
        return "Add-on: sales (cross-sell software)"
    return "Add-on: kept in a consolidated area (new reporting line)"


pf = pf.assign(group=pf.apply(plat_group, axis=1))
af = addon[addon.filled].assign(group=addon[addon.filled].apply(add_group, axis=1))

# Ratings: Work / Skills / Manager / Job security. H = changes substantially, M = changes in part, L = little or no change.
RATINGS = {
    "Add-on: roles removed": ("H", "L", "H", "H"),
    "Add-on: kept in a consolidated area (new reporting line)": ("M", "M", "H", "M"),
    "Add-on: sales (cross-sell software)": ("M", "M", "M", "L"),
    "Add-on: protected capability (new owner, same work)": ("L", "L", "L", "L"),
    "Platform: department leaders whose roles are merged": ("H", "L", "H", "H"),
    "Platform: department leaders who take on a merged team": ("H", "M", "L", "L"),
    "Platform: regional leaders with a new department leader": ("L", "L", "H", "L"),
    "Platform: teams that absorb add-on work": ("M", "M", "L", "L"),
    "Platform: sales (cross-sell devices)": ("M", "M", "L", "L"),
    "Platform: everyone else": ("L", "L", "L", "L"),
}
WHY = {
    "Add-on: roles removed": "Exit with severance and benefits continuation; the most careful communication in the plan.",
    "Add-on: kept in a consolidated area (new reporting line)": "Same job, now inside a platform function: new manager, new systems, colleagues leaving.",
    "Add-on: sales (cross-sell software)": "Keep their accounts and add a software line to sell.",
    "Add-on: protected capability (new owner, same work)": "The work the fund bought: new owner and policies, same day-to-day.",
    "Platform: department leaders whose roles are merged": "Role ends when two departments become one.",
    "Platform: department leaders who take on a merged team": "Twice the regional leaders (6-9): less doing, more coaching.",
    "Platform: regional leaders with a new department leader": "Same team and work, a new manager above them.",
    "Platform: teams that absorb add-on work": "Take over the add-on's finance, HR, IT support, marketing and office work.",
    "Platform: sales (cross-sell devices)": "Add a hardware line to sell to existing accounts.",
    "Platform: everyone else": "Little change beyond the announcement.",
}
score = {"L": 0, "M": 1, "H": 2}
rows = []
for g, d in list(af.groupby("group")) + list(pf.groupby("group")):
    w, s, m, j = RATINGS[g]
    rows.append({"group": g, "company": g.split(":")[0], "positions": len(d), "work": w, "skills": s, "manager": m,
                 "job_security": j, "intensity": sum(score[x] for x in (w, s, m, j)), "what_changes": WHY[g]})
impact = pd.DataFrame(rows).sort_values(["intensity", "positions"], ascending=[False, False])
assert impact.positions.sum() == len(af) + len(pf), "every filled position belongs to exactly one group"
impact.to_csv(OUT / "change_impact.csv", index=False)

# ---------------------------------------------------------------- 2. skills and knowledge
plat_socs = set(plat.soc_code)
moving = af[af.group.isin(["Add-on: kept in a consolidated area (new reporting line)", "Add-on: sales (cross-sell software)"])]
gone = addon[addon.desk_id.isin(gone_add)]
shared = []
for rg, d in pd.concat([moving, gone]).groupby("role_group"):
    shared.append({"area": rg, "addon_positions": len(d), "same_occupation_at_platform": int(d.soc_code.isin(plat_socs).sum()),
                   "share": d.soc_code.isin(plat_socs).mean()})
shared = pd.DataFrame(shared)
shared.to_csv(OUT / "shared_occupations.csv", index=False, float_format="%.4f")

# O*NET Knowledge, same coverage rules as step 05 (exact code, else average of rated child codes, else proxy)
PROXY = {"13-1020": ["13-1023.00"], "51-2028": ["51-2022.00", "51-2023.00"], "53-1047": ["53-1042.00", "53-1043.00"],
         "51-2090": ["51-2092.00"], "13-2051": ["13-2031.00"], "41-9099": ["41-4011.00"], "51-9199": ["51-9198.00"]}
k = pd.read_excel(RAW / "Knowledge.xlsx")
k = k[(k["Scale ID"] == "LV") & (k["Recommend Suppress"] != "Y")]
k["soc"] = k["O*NET-SOC Code"].str[:7]


def levels_for(soc):
    if soc in PROXY:
        use = k[k["O*NET-SOC Code"].isin(PROXY[soc])]
    elif (k["O*NET-SOC Code"] == soc + ".00").any():
        use = k[k["O*NET-SOC Code"] == soc + ".00"]
    else:
        use = k[k.soc == soc]
    return use.groupby("Element Name")["Data Value"].mean()


lv = {s: levels_for(s) for s in sorted(set(plat.soc_code) | set(addon.soc_code))}
missing = [s for s, v in lv.items() if v.empty]
assert not missing, f"no O*NET Knowledge for {missing}"


def weighted(df):
    """Headcount-weighted level per knowledge area; an area an occupation isn't rated on is left out of that area's average."""
    w = df.soc_code.value_counts()
    m = pd.DataFrame({s: lv[s] for s in w.index})          # areas x occupations
    wt = pd.DataFrame({s: m[s].notna() * n for s, n in w.items()})
    return (m.fillna(0) * pd.Series(w)).sum(axis=1) / wt.sum(axis=1)


kp, ka = weighted(plat[plat.filled]), weighted(addon[addon.filled])
kg = pd.DataFrame({"knowledge_area": kp.index, "platform_level": kp.values, "addon_level": ka.reindex(kp.index).values})
kg["gap_addon_minus_platform"] = kg.addon_level - kg.platform_level
kg = kg.sort_values("gap_addon_minus_platform", ascending=False)
kg.to_csv(OUT / "knowledge_gap.csv", index=False, float_format="%.4f")

# ---------------------------------------------------------------- 3. levels-of-work signals
dl = plat[(plat.layer == 3) & (plat.function != "Sales")]
kids = plat[plat.parent_id.isin(dl.desk_id.astype(int))]
signals = [
    {"signal": "Department leaders outside Sales", "value": len(dl)},
    {"signal": "Of them, with exactly 3 direct reports", "value": int((dl.span_all == 3).sum())},
    {"signal": "Their direct reports who are themselves managers", "value": int(kids.is_manager.sum())},
    {"signal": "Their direct reports in total", "value": len(kids)},
    {"signal": "Management layers above the front line", "value": int(plat.layer.max() - 1)},
]
pd.DataFrame(signals).to_csv(OUT / "layer_signals.csv", index=False)

pd.set_option("display.width", 200)
print(impact[["group", "positions", "work", "skills", "manager", "job_security", "intensity"]].to_string(index=False))
print(shared.to_string(index=False))
print(kg.head(8).round(2).to_string(index=False)); print(kg.tail(5).round(2).to_string(index=False))
print(pd.DataFrame(signals).to_string(index=False))
