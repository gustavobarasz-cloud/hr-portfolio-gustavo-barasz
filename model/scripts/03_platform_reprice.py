"""
Step 03: Price every platform position at May 2025 market pay.

Why market-anchored pay (decision of Nov 27, 2026)
  A first pass inflated the sample's 2018 salaries with the BLS Employment Cost
  Index (kept below as a reference column). It exposed two problems:
    1. Leadership pay in the sample is far outside the market: department
       leaders came to about $880K, 5-8x the BLS median for their occupations,
       and leaders took 38% of payroll. Any delayering scenario would show
       artificial savings.
    2. 179 filled positions (15%) have no salary record at all, almost all hires
       from 2017-2018 (a gap in the sample's generator).
  So each position is priced at the market, and the sample supplies only the
  RELATIVE pay of people within the same job.

Method
  market point  = BLS OEWS May 2025 annual wage for the position's SOC code in
                  NAICS 541500 (Computer Systems Design and Related Services),
                  the platform's industry; national all-industry value if the
                  industry figure is suppressed.
                  Level decides the percentile:
                    P Professional, M1 Team leader -> median
                    M2 Department leader           -> 75th percentile
                    M3 Function head, E1 Executive -> 90th percentile
                  Older OEWS releases top-coded high wages ('#'). The May 2025
                  files contain none in the columns used (checked); the code
                  still flags any '#' it finds and sets it to $239,200.
  relative pay  = the employee's 2018 salary / median 2018 salary for the same
                  job in the company, winsorized at the 5th and 95th percentiles.
                  Missing salary -> 1.00.
  modeled pay   = market point x relative pay   (base pay, May 2025 dollars)

Reference only: ECI-inflated sample pay, using BLS ECI wages and salaries,
private industry (CIU2020000000000I, via FRED): Q4 2018 = 134.700,
Q2 2025 = 173.849, factor 1.2906.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
NAICS = "541500"
TOP_CODE = 239200.0
ECI_FACTOR = 173.849 / 134.700
LEVEL_PCT = {"P Professional": "A_MEDIAN", "M1 Team leader": "A_MEDIAN",
             "M2 Department leader": "A_PCT75", "M3 Function head": "A_PCT90", "E1 Executive": "A_PCT90"}
WAGE_COLS = ["A_PCT25", "A_MEDIAN", "A_PCT75", "A_PCT90"]


def bls(path, naics=None):
    d = pd.read_excel(path, dtype={"OCC_CODE": str, "NAICS": str})
    d = d[d.O_GROUP == "detailed"]
    if naics:
        d = d[d.NAICS == naics]
    d = d[["OCC_CODE"] + WAGE_COLS].rename(columns={"OCC_CODE": "soc_code"}).set_index("soc_code")
    top = d.apply(lambda c: c.astype(str).str.contains("#"))
    val = d.apply(pd.to_numeric, errors="coerce").mask(top, TOP_CODE)
    return val, top


ind, ind_top = bls(ROOT / "data/raw/bls/nat4d_M2025_dl.xlsx", NAICS)
nat, nat_top = bls(ROOT / "data/raw/bls/national_M2025_dl.xlsx")


def market_point(soc, col):
    if soc in ind.index and pd.notna(ind.at[soc, col]):
        return ind.at[soc, col], "BLS NAICS 541500", bool(ind_top.at[soc, col])
    return nat.at[soc, col], "BLS national (industry value suppressed)", bool(nat_top.at[soc, col])


pos = pd.read_csv(CLEAN / "platform_positions.csv")
xw = pd.read_csv(CLEAN / "crosswalk_platform.csv")
pos = pos.merge(xw[["source_job", "function", "soc_code", "soc_title", "job_family", "level", "confidence"]],
                left_on=["job_name", "function"], right_on=["source_job", "function"], how="left").drop(columns="source_job")
assert pos.soc_code.notna().all()

mp = pos.apply(lambda r: market_point(r.soc_code, LEVEL_PCT[r.level]), axis=1, result_type="expand")
pos[["market_point_2025", "market_source", "market_top_coded"]] = mp
pos["market_percentile_used"] = pos.level.map(LEVEL_PCT).str.replace("A_", "").str.replace("PCT", "P")

rel = pos.salary_2018 / pos.groupby("job_name").salary_2018.transform("median")
lo, hi = rel.quantile([0.05, 0.95])
pos["relative_pay"] = rel.clip(lo, hi).fillna(1.0).round(3)
pos["salary_missing_in_source"] = pos.filled & pos.salary_2018.isna()
pos["base_pay_2025"] = (pos.market_point_2025 * pos.relative_pay).round(0)
pos.loc[~pos.filled, "base_pay_2025"] = pos.loc[~pos.filled, "market_point_2025"]  # vacancy budgeted at market
pos["reference_eci_inflated_pay"] = (pos.salary_2018 * ECI_FACTOR).round(0)
pos.to_csv(CLEAN / "platform_positions_priced.csv", index=False)

f = pos[pos.filled]
summary = f.groupby(["level", "job_name"]).agg(
    headcount=("desk_id", "size"),
    median_base_pay_2025=("base_pay_2025", "median"),
    median_eci_reference=("reference_eci_inflated_pay", "median")).reset_index()
summary["eci_reference_vs_market"] = (summary.median_eci_reference / summary.median_base_pay_2025).round(2)
summary.to_csv(CLEAN / "platform_pay_summary_by_job.csv", index=False)

print(f"Relative-pay winsor bounds: {lo:.2f} - {hi:.2f}; missing salaries set to 1.00: {int(pos.salary_missing_in_source.sum())}")
print("Market source:", pos.market_source.value_counts().to_dict())
print("Top-coded market points:", pos.loc[pos.market_top_coded, ["job_name", "soc_code"]].drop_duplicates().values.tolist())
print(f"Modeled base payroll, filled: ${f.base_pay_2025.sum():,.0f} | incl. vacancies at market: ${pos.base_pay_2025.sum():,.0f}")
print(f"Reference (ECI-inflated sample pay, filled with a salary): ${f.reference_eci_inflated_pay.sum():,.0f}")
lead = f.level.str.startswith(("M", "E"))
print(f"Leader share of modeled payroll: {f[lead].base_pay_2025.sum()/f.base_pay_2025.sum():.1%} "
      f"(sample-based reference: {f[lead].reference_eci_inflated_pay.sum()/f.reference_eci_inflated_pay.sum():.1%})")
print(summary.to_string(index=False))
