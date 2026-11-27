"""
Step 02: Job crosswalk, mapping each platform job (job_name x function) to a
U.S. SOC 2018 occupation code, a combined job family, and a level.

Why: hrsample job titles are company-specific ("Regional Leader", "Analyst").
To price them against the market (BLS) and attach skills (O*NET), each one
needs a standard occupation code. The same codes are used for the add-on
company, so the two organizations can be compared role by role.

Rules (judgment calls, each with a confidence rating and rationale):
  - Leaders (Business / Department / Regional Leader) take the management
    SOC code that matches their function (e.g. Finance -> Financial Managers).
    Their LEVEL comes from the org chart, not from the SOC code.
  - Analysts take the analyst occupation that matches their function.
  - "Manager" in a SOC title does not make someone a people manager. In this
    project, a manager is any position with direct reports (structural rule).
Every code is validated against the BLS May 2025 national file and O*NET 31.0.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"

LEADER_SOC = {  # function -> (SOC, confidence, rationale)
    "Executive":       ("11-1011", "high",   "Chief executive of the company"),
    "Finance":         ("11-3031", "high",   "Financial Managers lead finance and accounting functions"),
    "Human Resources": ("11-3121", "high",   "Human Resources Managers"),
    "Sales":           ("11-2022", "high",   "Sales Managers"),
    "Marketing":       ("11-2021", "high",   "Marketing Managers"),
    "Technology":      ("11-3021", "high",   "Computer and Information Systems Managers"),
    "Operations":      ("11-1021", "high",   "General and Operations Managers"),
    "Compliance":      ("11-9199", "medium", "SOC places Compliance Managers under 'Managers, All Other' (O*NET 11-9199.02)"),
    "Legal":           ("11-9199", "medium", "Legal department heads; no dedicated legal-manager SOC. Alternative: 23-1011 Lawyers"),
    "Strategy":        ("11-1021", "medium", "Strategy leaders run cross-functional planning; closest is General and Operations Managers"),
}
LEVEL = {"CEO": "E1 Executive", "Business Leader": "M3 Function head",
         "Department Leader": "M2 Department leader", "Regional Leader": "M1 Team leader"}

ANALYST_SOC = {
    "Finance":         ("13-2051", "high",   "Financial and Investment Analysts"),
    "Technology":      ("15-1211", "high",   "Computer Systems Analysts"),
    "Marketing":       ("13-1161", "high",   "Market Research Analysts and Marketing Specialists"),
    "Compliance":      ("13-1041", "high",   "Compliance Officers"),
    "Human Resources": ("13-1071", "medium", "Human Resources Specialists (HR analysts are coded here)"),
    "Strategy":        ("13-1111", "high",   "Management Analysts"),
    "Operations":      ("13-1111", "medium", "Management Analysts (operations analysis). Alternative: 13-1081 Logisticians"),
    "Legal":           ("13-1111", "low",    "Only 4 legal analysts; no clear SOC. Treated as Management Analysts"),
}
IC_SOC = {
    "Salesperson":     ("41-4011", "medium", "Sales Reps, Technical and Scientific Products: the platform sells technology solutions. Alternative: 41-3091 services sales"),
    "Consultant":      ("13-1111", "high",   "Management Analysts (internal consultants)"),
    "Project Manager": ("13-1082", "high",   "Project Management Specialists"),
    "Developer":       ("15-1252", "high",   "Software Developers"),
    "Attorney":        ("23-1011", "high",   "Lawyers"),
    "Paralegal":       ("23-2011", "high",   "Paralegals and Legal Assistants"),
}
PRODUCT_COMMERCIAL = ("11-2021", "low", "No SOC for product managers; commonly coded with Marketing Managers. An IC role here despite the 'manager' SOC title")
PRODUCT_OTHER = ("13-1199", "low", "Product managers in a non-commercial function (data-quality flag); coded as Business Operations Specialists, All Other")

FAMILY_BY_FUNCTION = {
    "Executive": "Executive Leadership", "Finance": "Finance & Accounting", "Human Resources": "Human Resources",
    "Sales": "Sales & Account Management", "Marketing": "Marketing", "Technology": "Software & IT",
    "Operations": "Operations & Business Support", "Compliance": "Legal, Risk & Compliance",
    "Legal": "Legal, Risk & Compliance", "Strategy": "Strategy & Business Analysis",
}
FAMILY_BY_JOB = {"Developer": "Software & IT", "Project Manager": "Product & Program Management",
                 "Product Manager": "Product & Program Management", "Attorney": "Legal, Risk & Compliance",
                 "Paralegal": "Legal, Risk & Compliance", "Salesperson": "Sales & Account Management"}


def map_row(job, fn):
    if job in LEVEL:
        soc, conf, why = LEADER_SOC[fn]
        return soc, conf, why, LEVEL[job]
    if job == "Analyst":
        return (*ANALYST_SOC[fn], "P Professional")
    if job == "Product Manager":
        r = PRODUCT_COMMERCIAL if fn in ("Sales", "Marketing", "Technology") else PRODUCT_OTHER
        return (*r, "P Professional")
    return (*IC_SOC[job], "P Professional")


pos = pd.read_csv(CLEAN / "platform_positions.csv")
combos = pos.groupby(["job_name", "function"]).size().rename("positions").reset_index()
out = []
for _, r in combos.iterrows():
    soc, conf, why, lvl = map_row(r.job_name, r.function)
    fam = "Executive Leadership" if r.job_name == "CEO" else FAMILY_BY_JOB.get(r.job_name, FAMILY_BY_FUNCTION[r.function])
    out.append({"company": "Platform", "source_job": r.job_name, "function": r.function, "positions": r.positions,
                "soc_code": soc, "level": lvl, "job_family": fam, "confidence": conf, "rationale": why})
xw = pd.DataFrame(out)

# ---- Validate every code against BLS and O*NET ------------------------------
bls = pd.read_excel(ROOT / "data/raw/bls/national_M2025_dl.xlsx", dtype={"OCC_CODE": str})
bls = bls[bls.O_GROUP == "detailed"][["OCC_CODE", "OCC_TITLE"]]
onet = pd.read_excel(ROOT / "data/raw/onet/Occupation_Data.xlsx")
xw = xw.merge(bls.rename(columns={"OCC_CODE": "soc_code", "OCC_TITLE": "soc_title"}), on="soc_code", how="left")
missing = xw[xw.soc_title.isna()]
assert missing.empty, f"SOC codes not in BLS file: {missing.soc_code.unique()}"
xw["onet_code"] = xw.soc_code + ".00"
xw["in_onet"] = xw.onet_code.isin(onet["O*NET-SOC Code"])
xw = xw[["company", "source_job", "function", "positions", "level", "job_family", "soc_code", "soc_title",
         "onet_code", "in_onet", "confidence", "rationale"]].sort_values(["level", "function", "source_job"])
xw.to_csv(CLEAN / "crosswalk_platform.csv", index=False)

print(f"{len(xw)} job x function combinations mapped; {xw.positions.sum()} positions covered")
print("Positions by confidence:", xw.groupby("confidence").positions.sum().to_dict())
print("Codes missing from O*NET (need a parent code):", xw.loc[~xw.in_onet, "soc_code"].unique().tolist())
print(xw.groupby("job_family").positions.sum().sort_values(ascending=False).to_string())
