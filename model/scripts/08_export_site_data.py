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

# ---------------------------------------------------------------- case.json (step 09: integration scenarios)
OUTP = ROOT / "data" / "outputs"
scen = pd.read_csv(OUTP / "integration_scenarios.csv")
opts = pd.read_csv(OUTP / "lever_options.csv").fillna({"roles": ""})
dmap = pd.read_csv(OUTP / "duplication_map.csv")
LEVERS = list(dict.fromkeys(opts.lever))
GROUP_ORDER = ["Capability (protected)", "Business support", "Sales coverage", "IT infrastructure & support",
               "Back office", "Marketing & customer service", "Leadership"]
groups = [{"group": g, "positions": int((dmap.role_group == g).sum()), "protected": g == "Capability (protected)"}
          for g in GROUP_ORDER]
levers = [{"lever": l, "company": opts[opts.lever == l].company.iloc[0],
           "options": [{"setting": r.setting, "positions": int(r.positions), "runRate": round(r.run_rate_musd, 4),
                        "severance": round(r.severance_musd + r.benefits_cont_musd, 4), "roles": r.roles}
                       for r in opts[opts.lever == l].itertuples()]} for l in LEVERS]
scenarios = []
for r in scen.to_dict("records"):
    settings = {l: r[f"lever: {l}"] for l in LEVERS}
    by_lever = {l: round(float(opts[(opts.lever == l) & (opts.setting == settings[l])].run_rate_musd.iloc[0]), 4) for l in LEVERS}
    scenarios.append({
        "id": r["scenario"], "name": r["name"], "settings": settings, "byLever": by_lever,
        "positionsRemoved": int(r["positions_removed"]), "addonRemoved": int(r["addon_removed"]),
        "addonShare": round(r["addon_share_removed"], 4), "platformRemoved": int(r["platform_removed"]),
        "combinedShare": round(r["combined_share_removed"], 4),
        "runRate": round(r["run_rate_musd"], 4), "pctTarget": round(r["pct_of_target"], 4),
        "severance": round(r["severance_and_benefits_musd"], 4), "retention": round(r["retention_musd"], 4),
        "retentionRecipients": int(r["retention_recipients"]), "other": round(r["other_one_time_musd"], 4),
        "oneTime": round(r["one_time_musd"], 4), "oneTimeX": round(r["one_time_x_run_rate"], 4),
        "payback": round(r["payback_years"], 4),
        "ramp": [round(r["year1_savings_musd"], 4), round(r["year2_savings_musd"], 4), round(r["year3_savings_musd"], 4)],
        "ebitdaRunRate": round(r["combined_ebitda_run_rate"], 4), "multiple": round(r["price_to_addon_ebitda_plus_savings"], 4),
        "salesRemoved": int(r["sales_roles_removed"]), "capabilityRemoved": int(r["capability_roles_removed"]),
        "functionHeadSpan": [int(r["function_head_span_min"]), int(r["function_head_span_max"])],
        "deptLeaderSpan": [int(r["dept_leader_span_min"]), int(r["dept_leader_span_max"])],
        "regionalSpan2": int(r["regional_leaders_span_2_or_less"]), "hrPer100": round(r["hr_per_100_after"], 2),
    })
case = {
    "target": dealmap["Run-rate cost synergy target ($M)"], "price": dealmap["Purchase price, enterprise value ($M)"],
    "combinedEbitda": dealmap["Combined EBITDA before synergies ($M)"], "addonPositions": int(len(dmap)),
    "groups": groups, "levers": levers, "scenarios": scenarios, "recommended": "B",
    "hrBenchmarkPer100": float(scen.hr_benchmark_per_100.iloc[0]),
    "assumptions": [
        {"item": "Benefits load", "value": "1.4245 x base pay", "source": "BLS Employer Costs for Employee Compensation, June 2025 (wages = 70.2% of compensation)"},
        {"item": "Severance", "value": "1 week per year of service (professionals), 2 weeks (managers, executives); 4-week floor, 26-week cap", "source": "WorldatWork via SHRM; PlanSponsor; Hewitt; Pave"},
        {"item": "Add-on tenure", "value": "4.9 years", "source": "BLS Employee Tenure, January 2026: manufacturing median"},
        {"item": "Benefits continuation", "value": "3 months of non-wage cost", "source": "SHRM: 3 months is typical"},
        {"item": "Retention awards", "value": "40% of base pay (140% for the CEO)", "source": "WTW 2024 M&A Retention Study averages"},
        {"item": "Other one-time costs", "value": "0.5x run-rate savings (systems, program office, advisors)", "source": "Assumption, tested against Deloitte's 0.5x-1.5x range for total one-time cost"},
        {"item": "Ramp to full savings", "value": "40% / 80% / 100% over three years", "source": "BCG: 70% of buyers need 2-3 years; average 2.8"},
        {"item": "Span ranges", "value": "Player/coach 3-5, coach 6-7, supervisor 8-10, facilitator 11-15", "source": "McKinsey, How to identify the right spans of control"},
        {"item": "HR staffing benchmark", "value": "1.98 HR staff per 100 employees", "source": "SHRM CHRO benchmarking, 2025 median"},
        {"item": "Skills and knowledge", "value": "O*NET 31.0 Skills and Knowledge levels (0-7), weighted by headcount", "source": "U.S. Department of Labor, O*NET, CC BY 4.0"},
        {"item": "Levels of work", "value": "A layer must add a distinct level of work, measured by time span", "source": "Elliott Jaques, Requisite Organization; \"Too Many Management Levels\" (California Management Review, 1965)"},
        {"item": "Learning evaluation", "value": "Reaction, learning, behavior, results", "source": "Kirkpatrick's four levels"},
        {"item": "Safe-to-fail pilots", "value": "Small, research-minded tests with a result written in advance that would prove them wrong", "source": "Kegan and Lahey, Immunity to Change"},
    ],
}
# ---- scenario modeler inputs: everything the browser needs to recompute any lever mix
LEVER_TEXT = {
    "Leadership": {
        "what": "Add-on leaders whose jobs the platform's executives already do",
        "Off": "Every add-on leader stays.",
        "Light": "Finance and HR heads go; the platform's CFO and CHRO take over.",
        "Medium": "Also the marketing and IT heads. The CEO stays to run the device business.",
        "Full": "Also the CEO and the sales head. A platform executive runs the device business.",
    },
    "Back office": {
        "what": "Add-on finance, HR and legal staff",
        "Off": "The add-on keeps its own back office.",
        "Light": "Analysts, a clerk, a lawyer, one finance manager and one HR specialist move to platform shared services.",
        "Medium": "Also 3 accountants, an HR specialist and both trainers. Kept: 2 cost accountants, an on-site HR partner, a finance manager, compliance.",
        "Full": "Only cost accounting and the compliance officer stay.",
    },
    "IT infrastructure & support": {
        "what": "Help desk and infrastructure staff (device software developers are protected)",
        "Off": "The add-on keeps its own IT team.",
        "Light": "5 of 7 help-desk roles join the platform's service desk; 2 stay on site.",
        "Medium": "Also network support, a systems administrator and the database administrator.",
        "Full": "Also network architects and systems analysts: the platform runs all infrastructure.",
    },
    "Marketing & customer service": {
        "what": "Add-on marketing, communications and customer service",
        "Off": "Marketing and customer service stay separate.",
        "Medium": "PR and 2 marketing specialists merge into platform marketing; customer service joins the platform desk. Product marketing stays.",
        "Full": "Also 2 marketing managers and 2 more specialists. Device marketing runs from the platform.",
    },
    "Business support": {
        "what": "Office, admin and internal analyst roles",
        "Off": "Office and admin support stay as they are.",
        "Light": "Clerks, data entry and one executive assistant.",
        "Medium": "Also the admin services manager, 3 management analysts, 2 business specialists and a secretary.",
        "Full": "Also 3 more analysts, 3 more specialists, an executive assistant and 2 operations managers.",
    },
    "Sales coverage": {
        "what": "Sellers who cover the same accounts as the platform",
        "Off": "Every seller stays: cross-selling needs them.",
        "Full": "2 sales managers and 2 sellers on shared accounts go. Revenue risk.",
    },
    "Platform layers": {
        "what": "The platform's department leaders, most with only 3 direct reports",
        "Off": "The org chart stays as it is.",
        "Medium": "Department leaders merge in pairs: each runs 6-9 regional leaders.",
        "Full": "Also regional leaders with only 2 reports merge in pairs.",
    },
}
rank = pd.read_csv(OUTP / "retention_ranking.csv")
plat_all = pd.read_csv(ROOT / "data/clean/platform_positions_priced.csv")
add_all = pd.read_csv(ROOT / "data/clean/addon_positions.csv")
span_by_platform_setting = {}
for r in scen.to_dict("records"):
    span_by_platform_setting[r["lever: Platform layers"]] = {
        "deptLeader": [int(r["dept_leader_span_min"]), int(r["dept_leader_span_max"])],
        "functionHead": [int(r["function_head_span_min"]), int(r["function_head_span_max"])]}
case["modeler"] = {
    "levers": [{"lever": l, "company": opts[opts.lever == l].company.iloc[0], "what": LEVER_TEXT[l]["what"],
                "options": [{"setting": r.setting, "text": LEVER_TEXT[l][r.setting], "positions": int(r.positions),
                             "filled": int(r.filled), "hrRemoved": int(r.hr_removed), "runRate": round(r.run_rate_musd, 6),
                             "severance": round(r.severance_musd + r.benefits_cont_musd, 6), "roles": r.roles}
                            for r in opts[opts.lever == l].itertuples()]} for l in LEVERS],
    "retention": {"counts": [15, 25, 40], "ranking": [
        {"award": round(r.award_musd, 6), "removedAt": None if pd.isna(r.leadership_removed_at) else int(r.leadership_removed_at)}
        for r in rank.itertuples()], "leadershipOrder": ["Off", "Light", "Medium", "Full"]},
    "presets": [{"id": r["scenario"], "settings": {l: r[f"lever: {l}"] for l in LEVERS},
                 "retentionCount": int(r["retention_recipients"])} for r in scen.to_dict("records")],
    "spans": span_by_platform_setting,
    "otherX": 0.5, "ramp": [0.4, 0.8, 1.0],
    "addonEbitda": float(piv.loc["EBITDA (approx.)", "Add-on"]),
    "combinedFilled": int(plat_all.filled.sum() + add_all.filled.sum()),
    "hrFamily": int(((plat_all.job_family == "Human Resources") & plat_all.filled).sum() + ((add_all.job_family == "Human Resources") & add_all.filled).sum()),
}
# ---- people side (step 10)
imp = pd.read_csv(OUTP / "change_impact.csv")
kg = pd.read_csv(OUTP / "knowledge_gap.csv")
sh = pd.read_csv(OUTP / "shared_occupations.csv")
sig = pd.read_csv(OUTP / "layer_signals.csv")
sposB = pd.read_csv(OUTP / "scenario_positions.csv", dtype={"desk_id": str})
goneB = set(sposB[sposB.in_B & (sposB.company == "Add-on")].desk_id)
dm = dmap.copy(); dm["desk_id"] = dm.desk_id.astype(str)
kept = dm[~dm.desk_id.isin(goneB) & dm.role_group.isin(["Back office", "IT infrastructure & support",
                                                        "Marketing & customer service", "Business support"])]
case["people"] = {
    "impact": [{"group": r.group, "company": r.company, "positions": int(r.positions), "work": r.work, "skills": r.skills,
                "manager": r.manager, "jobSecurity": r.job_security, "what": r.what_changes} for r in imp.itertuples()],
    "knowledge": {"addonAhead": [{"area": r.knowledge_area, "platform": round(r.platform_level, 2), "addon": round(r.addon_level, 2),
                                  "gap": round(r.gap_addon_minus_platform, 2)} for r in kg.head(5).itertuples()],
                  "platformAhead": [{"area": r.knowledge_area, "platform": round(r.platform_level, 2), "addon": round(r.addon_level, 2),
                                     "gap": round(r.gap_addon_minus_platform, 2)} for r in kg.tail(5).iloc[::-1].itertuples()]},
    "shared": [{"area": r.area, "positions": int(r.addon_positions), "same": int(r.same_occupation_at_platform),
                "share": round(r.share, 4)} for r in sh.itertuples()],
    "teachers": [{"role": t, "n": int(n), "group": g} for (g, t), n in kept.groupby(["role_group", "soc_title"]).size().items()],
    "layerSignals": {r.signal: int(r.value) for r in sig.itertuples()},
}
(DEST / "case.json").write_text(json.dumps(case, indent=1))
print("wrote", DEST / "case.json")
