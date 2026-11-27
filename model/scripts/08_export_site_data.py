"""
Step 08: Export the numbers the website shows, as one JSON file.

The site never types a number by hand: every figure on the "How it was built"
page is read from site/src/data/method.json, which this script writes from the
pipeline outputs. Re-running the pipeline updates the site.
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN, OUT = ROOT / "data" / "clean", ROOT / "data" / "outputs"
DEST = ROOT / "site" / "src" / "data"
DEST.mkdir(parents=True, exist_ok=True)

NAMES = {"sponsor": "Nebuchadnezzar Equity Partners", "platform": "Switch & Apoc Software",
         "addon": "Tank & Dozer Devices"}

p = pd.read_csv(CLEAN / "platform_positions_priced.csv")
a = pd.read_csv(CLEAN / "addon_positions.csv")
xw = pd.read_csv(CLEAN / "crosswalk_platform.csv")
ratios = pd.read_csv(OUT / "peer_ratios.csv")
medians = pd.read_csv(OUT / "peer_medians.csv", index_col=0)
pnl = pd.read_csv(OUT / "baseline_pnl.csv")
deal = pd.read_csv(OUT / "deal_terms.csv")
peers = pd.read_csv(ROOT / "data/raw/sec/peer_financials_10k.csv")
checks = pd.read_csv(ROOT / "docs/pipeline_checks.csv")
f = p[p.filled]

# Funnel: from raw positions to priced positions
funnel = [
    {"label": "Positions in the source reporting tree", "value": int(len(p))},
    {"label": "Filled on the snapshot date", "value": int(p.filled.sum()), "aside": f"{int((~p.filled).sum())} vacant, kept and budgeted at market pay"},
    {"label": "Filled, with a salary record", "value": int(f.salary_2018.notna().sum()), "aside": f"{int(f.salary_2018.isna().sum())} had no salary at all; priced at the market point"},
    {"label": "Positions priced at May 2025 market pay", "value": int(p.base_pay_2025.notna().sum())},
]

layer_names = {1: "CEO", 2: "Function heads", 3: "Department leaders", 4: "Regional leaders", 5: "Individual contributors"}
mgr = p[p.is_manager]
layers = []
for L in sorted(p.layer.unique()):
    sub = p[p.layer == L]
    sp = mgr[mgr.layer == L].span_all
    layers.append({"layer": int(L), "name": layer_names[int(L)], "positions": int(len(sub)),
                   "medianSpan": float(sp.median()) if len(sp) else None,
                   "minSpan": int(sp.min()) if len(sp) else None, "maxSpan": int(sp.max()) if len(sp) else None})
span_hist = mgr.span_all.value_counts().sort_index()
spans = [{"span": int(k), "managers": int(v)} for k, v in span_hist.items()]

conf = xw.groupby("confidence").positions.sum().reindex(["high", "medium", "low"]).fillna(0).astype(int)
by_job = []
for job, g in xw.groupby("source_job"):
    codes = g.drop_duplicates("soc_code")
    code = (f"{codes.soc_code.iloc[0]} {codes.soc_title.iloc[0]}" if len(codes) == 1
            else f"{len(codes)} codes, depending on function (e.g. {g.sort_values('positions').iloc[-1].soc_title})")
    by_job.append({"job": job, "positions": int(g.positions.sum()), "code": code})
by_job = sorted(by_job, key=lambda r: -r["positions"])[:8]
crosswalk = {"combinations": int(len(xw)), "confidence": {k: int(v) for k, v in conf.items()}, "examples": by_job}

lvl_order = ["P Professional", "M1 Team leader", "M2 Department leader", "M3 Function head"]
lvl_label = {"P Professional": "Professionals", "M1 Team leader": "Regional leaders",
             "M2 Department leader": "Department leaders", "M3 Function head": "Function heads"}
pay = []
for lv in lvl_order:
    s = f[f.level == lv]
    pay.append({"level": lvl_label[lv], "headcount": int(len(s)),
                "samplePay": float(s.reference_eci_inflated_pay.median()),
                "marketPay": float(s.base_pay_2025.median())})
lead = f.level.str.startswith(("M", "E"))
payfix = {"levels": pay, "missingSalaries": int(f.salary_2018.isna().sum()),
          "leaderShareSample": round(f[lead].reference_eci_inflated_pay.sum() / f.reference_eci_inflated_pay.sum(), 3),
          "leaderShareMarket": round(f[lead].base_pay_2025.sum() / f.base_pay_2025.sum(), 3),
          "payrollMarket": float(f.base_pay_2025.sum()), "ecifactor": round(173.849 / 134.7, 4)}

fam = pd.DataFrame({"platform": p.job_family.value_counts(), "addon": a.job_family.value_counts()}).fillna(0).astype(int)
fam["overlap"] = (fam.platform > 0) & (fam.addon > 0)
addon_fams = [{"family": k, "addon": int(r.addon), "platform": int(r.platform), "overlap": bool(r.overlap)}
              for k, r in fam[fam.addon > 0].sort_values(["overlap", "addon"], ascending=[False, False]).iterrows()]

name_by_ticker = dict(zip(peers.ticker, peers.company))
peer_rows = []
for r in ratios.itertuples():
    peer_rows.append({"ticker": r.ticker, "company": name_by_ticker[r.ticker], "side": r.side,
                      "fiscalYearEnd": r.fiscal_year_end, "employees": int(r.employees), "revenue": r.revenue_musd,
                      "revenuePerEmployeeK": r.revenue_per_employee_k, "grossMargin": r.gross_margin,
                      "coreOpMargin": r.core_op_margin, "sgaPct": r.sga_pct,
                      "rdPct": None if pd.isna(r.rd_pct) else r.rd_pct})
excluded = [{"ticker": r.ticker, "company": r.company, "reason": r.include_reason}
            for r in peers[peers.include == "no"].itertuples()]
CAMEL = {"revenue_per_employee_k": "revenuePerEmployeeK", "gross_margin": "grossMargin", "core_op_margin": "coreOpMargin",
         "sga_pct": "sgaPct", "rd_pct": "rdPct", "employees": "employees", "revenue_musd": "revenue"}
med = {side: {CAMEL[c]: (None if pd.isna(v) else float(v)) for c, v in row.items() if c in CAMEL} for side, row in medians.iterrows()}

piv = pnl.pivot(index="line", columns="company", values="value")
def pnl_for(co):
    c = piv[co]
    return {"revenue": c["Revenue"], "costOfRevenue": c["Cost of revenue"], "rd": c["R&D"],
            "sga": c["Sales, general & administrative"], "coreOperatingIncome": c["Core operating income"],
            "da": c["Depreciation & amortization"], "ebitda": c["EBITDA (approx.)"],
            "peopleCost": c["People cost, fully loaded"], "peopleShareOfCost": c["People cost as % of cost base"]}
dealmap = dict(zip(deal.item, deal.value))

data = {
    "names": NAMES,
    "sources": [
        {"name": "hrsample", "what": "Public-domain sample HR database: the platform's positions, reporting tree, pay history and skills", "license": "CC0"},
        {"name": "BLS wage data (OEWS), May 2025", "what": "Market pay by occupation, nationally and by industry; the add-on's job mix", "license": "U.S. government, public domain"},
        {"name": "O*NET 31.0", "what": "Skill requirements for every occupation", "license": "CC BY 4.0"},
        {"name": "SEC 10-K filings", "what": "Financials of 10 public peer companies", "license": "Public records"},
    ],
    "funnel": funnel, "layers": layers, "spans": spans, "crosswalk": crosswalk, "payfix": payfix,
    "addon": {"positions": int(len(a)), "occupations": int(a.soc_code.nunique()), "families": addon_fams,
              "overlapPositions": int(fam[fam.overlap].addon.sum()), "newCapabilityPositions": int(fam[~fam.overlap].addon.sum())},
    "peers": {"rows": peer_rows, "medians": med, "excluded": excluded},
    "pnl": {"platform": pnl_for("Platform"), "addon": pnl_for("Add-on")},
    "deal": {"evToRevenue": dealmap["Peer median EV / revenue (hardware)"], "unaffectedEV": dealmap["Add-on unaffected enterprise value ($M)"],
             "premium": dealmap["Control premium"], "price": dealmap["Purchase price, enterprise value ($M)"],
             "synergy": dealmap["Run-rate cost synergy target ($M)"],
             "multipleBefore": dealmap["Price / add-on EBITDA, before synergies"],
             "multipleAfter": dealmap["Price / (add-on EBITDA + synergies)"]},
    "checks": {"passed": int(checks.passed.sum()), "total": int(len(checks))},
}
(DEST / "method.json").write_text(json.dumps(data, indent=1))
print("wrote", DEST / "method.json", f"({(DEST / 'method.json').stat().st_size/1024:.0f} KB)")
