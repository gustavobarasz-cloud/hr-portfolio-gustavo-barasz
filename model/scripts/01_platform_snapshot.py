"""
Step 01: Platform company snapshot (source: hrsample, CC0).

What it does
  Builds one row per POSITION ("desk") as of the snapshot date, with:
  function, sub-department, job, layer, span of control, occupant, pay,
  tenure, last performance score, and skills held.
  Also computes calendar-2018 attrition by function and job.

Key choices (each is explained in docs/METHOD_AND_INTERVIEW_GUIDE.md)
  - Snapshot date = 2018-12-31, the last date in the source data.
    The case treats it as "deal close"; pay is re-dated in step 03.
  - Unit of analysis = position, not person. Org design works on positions
    because vacancies still cost money once they are filled.
  - Layer 1 = CEO. Span = number of direct-report positions under a manager.
  - Tenure is measured from the first position the person held. The data
    starts on 1999-01-01, so tenure for early hires is understated (flagged).

Run:  python3 model/scripts/01_platform_snapshot.py   (from the repo root)
"""
from pathlib import Path
import pandas as pd
import pyreadr

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "hrsample"
OUT = ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)
SNAP = pd.Timestamp("2018-12-31")
YEAR_START = pd.Timestamp("2018-01-01")


def load(name):
    return list(pyreadr.read_r(str(RAW / f"{name}.rda")).values())[0]


hier = load("hierarchy_table")          # desk_id, org, parent_id
jobs = load("deskjob_table")            # desk_id, job_name
hist = load("deskhistory_table")        # who sat in which desk, when
sal = load("salaryhistory_table")
skills = load("skills_table")
perf = load("performancereview_table")
roll = load("rollup_view")

for c in ["desk_id_start_date", "desk_id_end_date"]:
    hist[c] = pd.to_datetime(hist[c].astype(str), errors="coerce")
sal["salary_effective_date"] = pd.to_datetime(sal["salary_effective_date"].astype(str))

# ---- Positions, function and sub-department ---------------------------------
pos = hier.merge(jobs, on="desk_id", how="left")
fn = roll[["lvl04_desk_id", "lvl01_org", "lvl02_org"]].rename(
    columns={"lvl04_desk_id": "desk_id", "lvl01_org": "function", "lvl02_org": "sub_department"})
pos = pos.merge(fn, on="desk_id", how="left")
pos.loc[pos["job_name"] == "CEO", ["function", "sub_department"]] = ["Executive", "Executive"]

# ---- Layer (1 = CEO) by walking up the parent chain -------------------------
parent = dict(zip(pos.desk_id, pos.parent_id))
def layer(d):
    n = 1
    while pd.notna(parent.get(d)):
        d = parent[d]; n += 1
    return n
pos["layer"] = pos["desk_id"].map(layer)

# ---- Occupant as of the snapshot -------------------------------------------
cur = hist[(hist.desk_id_start_date <= SNAP) & (hist.desk_id_end_date > SNAP)]
assert cur.desk_id.is_unique, "a desk has two occupants on the snapshot date"
pos = pos.merge(cur[["desk_id", "employee_num", "desk_id_start_date"]], on="desk_id", how="left")
pos["filled"] = pos["employee_num"].notna()

# ---- Span of control: direct-report positions (all, and filled only) --------
kids = pos[pos.parent_id.notna()]
span_all = kids.groupby("parent_id").size()
span_filled = kids[kids.filled].groupby("parent_id").size()
pos["span_all"] = pos["desk_id"].map(span_all).fillna(0).astype(int)
pos["span_filled"] = pos["desk_id"].map(span_filled).fillna(0).astype(int)
pos["is_manager"] = pos["span_all"] > 0

# ---- Pay: latest salary on or before the snapshot ---------------------------
s = sal[sal.salary_effective_date <= SNAP].sort_values("salary_effective_date")
last_pay = s.groupby("employee_num").tail(1)[["employee_num", "salary", "salary_effective_date"]]
pos = pos.merge(last_pay.rename(columns={"salary": "salary_2018", "salary_effective_date": "salary_date"}),
                on="employee_num", how="left")

# ---- Tenure, last performance score, skills held ----------------------------
first_start = hist.groupby("employee_num").desk_id_start_date.min()
pos["hire_date_in_data"] = pos["employee_num"].map(first_start)
pos["tenure_years"] = ((SNAP - pos["hire_date_in_data"]).dt.days / 365.25).round(1)
pos["tenure_truncated_at_1999"] = pos["hire_date_in_data"] == pd.Timestamp("1999-01-01")
pos["time_in_role_years"] = ((SNAP - pos["desk_id_start_date"]).dt.days / 365.25).round(1)

last_perf = perf[perf.year <= SNAP.year].sort_values("year").groupby("employee_num").tail(1)
pos = pos.merge(last_perf.rename(columns={"perf_review_score": "last_perf_score", "year": "last_perf_year"}),
                on="employee_num", how="left")

sk = skills[skills.skill_name.notna() & (skills.skill_name != "NA")]
skill_list = sk.groupby("employee_num").skill_name.apply(lambda x: "; ".join(sorted(set(x))))
pos["skills_held"] = pos["employee_num"].map(skill_list).fillna("")
pos["skills_count"] = pos["employee_num"].map(sk.groupby("employee_num").skill_name.nunique()).fillna(0).astype(int)

# ---- Data-quality flags ------------------------------------------------------
pos["flag_product_mgr_outside_commercial"] = (pos.job_name == "Product Manager") & \
    ~pos.function.isin(["Sales", "Marketing", "Technology"])

cols = ["desk_id", "parent_id", "function", "sub_department", "job_name", "layer", "is_manager",
        "span_all", "span_filled", "filled", "employee_num", "salary_2018", "salary_date",
        "hire_date_in_data", "tenure_years", "tenure_truncated_at_1999", "time_in_role_years",
        "last_perf_score", "last_perf_year", "skills_count", "skills_held",
        "flag_product_mgr_outside_commercial"]
pos = pos[cols].sort_values(["layer", "function", "desk_id"])
pos.to_csv(OUT / "platform_positions.csv", index=False)

# ---- Calendar-2018 attrition by function and job ----------------------------
def headcount_on(d):
    return hist[(hist.desk_id_start_date <= d) & (hist.desk_id_end_date > d)]
terms = hist[(hist.termination_flag == 1) & (hist.desk_id_end_date >= YEAR_START) & (hist.desk_id_end_date <= SNAP)]
lookup = pos.set_index("desk_id")[["function", "job_name"]]
rows = []
for key in ["function", "job_name"]:
    start = headcount_on(YEAR_START).desk_id.map(lookup[key]).value_counts()
    end = headcount_on(SNAP).desk_id.map(lookup[key]).value_counts()
    t = terms.desk_id.map(lookup[key]).value_counts()
    df = pd.DataFrame({"headcount_start": start, "headcount_end": end, "terminations": t}).fillna(0)
    df["avg_headcount"] = (df.headcount_start + df.headcount_end) / 2
    df["attrition_rate"] = (df.terminations / df.avg_headcount).round(3)
    df.insert(0, "group_by", key)
    rows.append(df.rename_axis("group").reset_index())
attr = pd.concat(rows)
attr.to_csv(OUT / "platform_attrition_2018.csv", index=False)

# ---- Console profile (for the method notes) ---------------------------------
f = pos[pos.filled]
mgr = pos[pos.is_manager]
print(f"Positions: {len(pos)} | filled: {pos.filled.sum()} | vacant: {(~pos.filled).sum()}")
print("Positions by layer:", pos.layer.value_counts().sort_index().to_dict())
print(f"Managers: {len(mgr)} | ICs: {(~pos.is_manager).sum()} | manager:IC = 1:{(~pos.is_manager).sum()/len(mgr):.1f}")
print(f"Span (all direct-report positions): median {mgr.span_all.median()}, mean {mgr.span_all.mean():.1f}, "
      f"min {mgr.span_all.min()}, max {mgr.span_all.max()}")
print("Managers with span <=3:", int((mgr.span_all <= 3).sum()))
print("Span by manager layer:\n", mgr.groupby("layer").span_all.describe()[["count", "mean", "50%", "min", "max"]].round(1).to_string())
print(f"Pay 2018 (filled): total ${f.salary_2018.sum():,.0f}, median ${f.salary_2018.median():,.0f}")
print("Total 2018 attrition:", int(len(terms)), "| overall rate",
      round(len(terms) / ((len(headcount_on(YEAR_START)) + len(headcount_on(SNAP))) / 2), 3))
print("Flag - product managers outside Sales/Marketing/Technology:", int(pos.flag_product_mgr_outside_commercial.sum()))
print("Tenure truncated at 1999 start (filled):", int(f.tenure_truncated_at_1999.sum()))
