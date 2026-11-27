"""
Step 04: Build the add-on company as an OUTSIDE-IN BASELINE.

Context: before close, the buyer has no add-on HR data. A common early-diligence
move is to estimate the target's workforce from public benchmarks and replace
the estimate with HRIS data on Day 1. This script does that, deterministically
(no random numbers: same inputs give the same company every time).

Inputs (public): BLS OEWS May 2025, national industry-specific estimates,
NAICS 334100 Computer and Peripheral Equipment Manufacturing.

Rules (all assumptions, disclosed on the site)
  R1 Size: 300 positions (deal assumption).
  R2 Job mix: the 300 positions follow the industry's real occupation mix.
     One position is reserved for the CEO; the other 299 are allocated by
     each occupation's share of industry employment, rounded with the
     largest-remainder method so the total is exactly 299.
  R3 Function: each occupation is assigned to a function by its SOC code
     (table FUNCTION_RULES below).
  R4 Leaders: management occupations (SOC 11-) and first-line supervisors are
     the leader pool. In each function, the function head is the occupation
     whose definition is leading that function (HEAD_SOC, e.g. General and
     Operations Managers for Operations); if none is present, the leader with
     the highest market wage. The head reports to the CEO; the other leaders
     are team leaders and report to their function head. Functions with no leader report through
     a related function's head (REPORTS_THROUGH).
  R5 Reporting lines: each individual contributor goes to the eligible team
     leader in their function with the fewest reports so far (eligible means
     the leader's area matches the IC's occupation group when such a leader
     exists). With no team leaders, ICs report to the function head.
  R6 A leader who ends up with no direct reports is NOT a manager: BLS
     "manager" occupations include people who do not supervise anyone. These
     positions are relabeled as senior individual contributors (level P) and
     flagged; their pay point (the median) does not change.
  R7 Pay: the BLS May 2025 wage for the occupation in NAICS 334100, at the
     same level percentiles as the platform (median for professionals and team
     leaders, 90th for function heads and the CEO); national value if the
     industry value is suppressed. Everyone sits at the market point
     (relative pay 1.00) because no individual data exist yet.
Because R4-R5 are our rules, the add-on's spans and layers are an OUTPUT OF
ASSUMPTIONS and are never presented as findings.
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
NAICS, N = "334100", 300

# (regex on SOC code, function, job family): first match wins
FUNCTION_RULES = [
    (r"^11-1011$", "Executive", "Executive Leadership"),
    (r"^11-3021$|^15-", "Technology", "Software & IT"),
    (r"^11-9041$|^17-|^19-|^27-3042$", "Engineering", "Hardware Engineering"),
    (r"^13-1082$", "Engineering", "Product & Program Management"),
    (r"^11-2022$|^41-|^43-4051$", "Sales", "Sales & Account Management"),
    (r"^11-2021$|^11-2032$|^13-1161$|^27-", "Marketing", "Marketing"),
    (r"^11-3031$|^13-2|^43-3", "Finance", "Finance & Accounting"),
    (r"^11-3111$|^11-3121$|^11-3131$|^13-1071$|^13-1075$|^13-114|^13-115|^43-4161$", "Human Resources", "Human Resources"),
    (r"^23-|^13-1041$", "Legal & Compliance", "Legal, Risk & Compliance"),
    (r"^11-3061$|^11-3071$|^13-1020$|^13-102|^13-108|^43-5|^53-", "Operations", "Supply Chain & Logistics"),
    (r"^49-", "Operations", "Field Service & Maintenance"),
    (r"^11-3051$|^51-", "Operations", "Manufacturing & Production"),
    (r".*", "Operations", "Operations & Business Support"),
]
REPORTS_THROUGH = {"Legal & Compliance": "Finance", "Human Resources": "Finance", "Marketing": "Sales",
                   "Engineering": "Technology", "Technology": "Engineering", "Finance": "Executive"}
HEAD_SOC = {"Operations": "11-1021", "Engineering": "11-9041", "Technology": "11-3021", "Sales": "11-2022",
            "Marketing": "11-2021", "Finance": "11-3031", "Human Resources": "11-3121"}
SUPERVISOR = re.compile(r"^(41|43|47|49|51|53)-10\d\d$")


def classify(soc):
    for pat, fn, fam in FUNCTION_RULES:
        if re.search(pat, soc):
            return fn, fam


def largest_remainder(shares, total):
    raw = shares / shares.sum() * total
    base = np.floor(raw).astype(int)
    extra = total - base.sum()
    order = (raw - base).sort_values(ascending=False).index[:extra]
    base.loc[order] += 1
    return base


bls = pd.read_excel(ROOT / "data/raw/bls/nat4d_M2025_dl.xlsx", dtype={"OCC_CODE": str, "NAICS": str})
ind = bls[(bls.NAICS == NAICS) & (bls.O_GROUP == "detailed")].copy()
ind["emp"] = pd.to_numeric(ind.TOT_EMP, errors="coerce")
excluded = ind[ind.emp.isna()].OCC_CODE.tolist()           # employment suppressed by BLS
ind = ind[ind.emp.notna()].set_index("OCC_CODE")
nat = pd.read_excel(ROOT / "data/raw/bls/national_M2025_dl.xlsx", dtype={"OCC_CODE": str})
nat = nat[nat.O_GROUP == "detailed"].set_index("OCC_CODE")

# ---- R1-R2: occupation counts ------------------------------------------------
counts = largest_remainder(ind.loc[ind.index != "11-1011", "emp"], N - 1)
counts.loc["11-1011"] = 1
counts = counts[counts > 0].sort_index()

rows = []
for soc, k in counts.items():
    fn, fam = classify(soc)
    for _ in range(k):
        rows.append({"soc_code": soc, "soc_title": ind.at[soc, "OCC_TITLE"], "function": fn, "job_family": fam,
                     "is_leader_pool": soc.startswith("11-") or bool(SUPERVISOR.match(soc))})
pos = pd.DataFrame(rows)
pos.insert(0, "desk_id", [f"A{i:03d}" for i in range(1, len(pos) + 1)])


def wage(soc, col):
    v = pd.to_numeric(ind.at[soc, col], errors="coerce") if soc in ind.index else np.nan
    if pd.notna(v):
        return v, "BLS NAICS 334100"
    return pd.to_numeric(nat.at[soc, col], errors="coerce"), "BLS national (industry value suppressed)"


pos["median_wage_ref"] = pos.soc_code.map(lambda s: wage(s, "A_MEDIAN")[0])

# ---- R4: heads and team leaders ---------------------------------------------
ceo = pos.index[pos.soc_code == "11-1011"][0]
pos["level"], pos["parent_id"] = "P Professional", None
pos.loc[ceo, ["level"]] = "E1 Executive"
heads = {}
for fn, g in pos[pos.is_leader_pool & (pos.index != ceo)].groupby("function"):
    preferred = g[g.soc_code == HEAD_SOC.get(fn)]
    pick = preferred if len(preferred) else g
    h = pick.sort_values(["median_wage_ref", "desk_id"], ascending=[False, True]).index[0]
    heads[fn] = h
    pos.loc[h, ["level", "parent_id"]] = ["M3 Function head", pos.at[ceo, "desk_id"]]
    for t in g.index.drop(h):
        pos.loc[t, ["level", "parent_id"]] = ["M1 Team leader", pos.at[h, "desk_id"]]


def head_for(fn):
    seen = set()
    while fn not in heads and fn not in seen and fn in REPORTS_THROUGH:
        seen.add(fn); fn = REPORTS_THROUGH[fn]
    return heads.get(fn, ceo)


# ---- R5: individual contributors --------------------------------------------
LEADER_AREA = {"51-1011": "51", "53-1047": "53", "49-1011": "49", "41-1012": "41", "43-1011": "43",
               "11-3051": "51", "11-3071": "53", "11-3061": "13", "11-9041": "17", "11-3021": "15"}
load = {}
ics = pos[(pos.level == "P Professional")].sort_values(["function", "soc_code"]).index
for i in ics:
    fn, grp = pos.at[i, "function"], pos.at[i, "soc_code"][:2]
    team = pos[(pos.level == "M1 Team leader") & (pos.function == fn)].index
    if len(team) == 0:
        pos.at[i, "parent_id"] = pos.at[head_for(fn), "desk_id"]
        continue
    match = [t for t in team if LEADER_AREA.get(pos.at[t, "soc_code"]) == grp]
    pool = match or list(team)
    best = min(pool, key=lambda t: (load.get(t, 0), pos.at[t, "desk_id"]))
    load[best] = load.get(best, 0) + 1
    pos.at[i, "parent_id"] = pos.at[best, "desk_id"]
pos["reports_through_other_function"] = (pos.parent_id.map(pos.set_index("desk_id").function) != pos.function) \
    & pos.level.isin(["P Professional", "M1 Team leader"])

# ---- Layers, spans, R6 --------------------------------------------------------
parent = dict(zip(pos.desk_id, pos.parent_id))
def layer(d):
    n = 1
    while parent.get(d):
        d = parent[d]; n += 1
    return n
pos["layer"] = pos.desk_id.map(layer)
span = pos.groupby("parent_id").size()
pos["span_all"] = pos.desk_id.map(span).fillna(0).astype(int)
pos["is_manager"] = pos.span_all > 0
pos["manager_title_without_reports"] = pos.is_leader_pool & ~pos.is_manager & (pos.level != "E1 Executive")
pos.loc[pos.manager_title_without_reports, "level"] = "P Professional"

# ---- R7: pay ------------------------------------------------------------------
PCT = {"P Professional": "A_MEDIAN", "M1 Team leader": "A_MEDIAN", "M3 Function head": "A_PCT90", "E1 Executive": "A_PCT90"}
w = pos.apply(lambda r: wage(r.soc_code, PCT[r.level]), axis=1, result_type="expand")
pos["market_point_2025"], pos["market_source"] = w[0], w[1]
pos["relative_pay"] = 1.0
pos["base_pay_2025"] = pos.market_point_2025.round(0)
pos["filled"] = True
pos["company"] = "Add-on"
pos = pos.drop(columns=["median_wage_ref"])
pos.to_csv(CLEAN / "addon_positions.csv", index=False)

# ---- Profile -------------------------------------------------------------------
m = pos[pos.is_manager]
print(f"Positions: {len(pos)} | occupations used: {pos.soc_code.nunique()} | BLS occupations excluded (suppressed): {excluded}")
print("By function:", pos.function.value_counts().to_dict())
print("By job family:", pos.job_family.value_counts().to_dict())
print("Layers:", pos.layer.value_counts().sort_index().to_dict())
print(f"Managers (have reports): {len(m)} | leader-pool titles without reports: {int(pos.manager_title_without_reports.sum())}")
print(f"Spans (assumption-driven): median {m.span_all.median()}, min {m.span_all.min()}, max {m.span_all.max()}")
print("Reporting through another function:", pos[pos.reports_through_other_function].function.value_counts().to_dict())
print("Market source:", pos.market_source.value_counts().to_dict())
print(f"Modeled base payroll: ${pos.base_pay_2025.sum():,.0f}; median ${pos.base_pay_2025.median():,.0f}")
assert len(pos) == N and pos.parent_id.isna().sum() == 1
