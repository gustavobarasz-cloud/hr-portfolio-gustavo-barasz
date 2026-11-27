"""
Step 07: Peer benchmarks from SEC 10-K filings and the baseline P&L for both companies.

Method (comparable-company benchmarking)
  1. Peers: U.S.-listed companies similar in business model and size, with data
     from each one's latest 10-K, taken from SEC XBRL company facts and checked
     against the filing text (data/raw/sec/peer_financials_10k.csv, one source
     link per company).
       Platform peers (B2B software and services): YEXT, UPLD, AGYS, RMNI, OSPN.
       Add-on peers (computer hardware makers, SIC 357x): LTRX, QMCO, DGII, TACT, OSS.
     Excluded with reasons: HCKT and III (consulting business model), CSPI
     (IT services and resale, not a hardware maker).
  2. Normalization: core operating income = gross profit - R&D - sales &
     marketing - G&A. This leaves out one-time items, restructuring and
     amortization of acquired intangibles, so every peer is measured the same
     way (e.g. Rimini Street's reported $59.9M includes a $31.4M litigation
     recovery; core = $33.0M).
  3. Ratios, not dollars: each line as a % of revenue, plus revenue per
     employee. The MEDIAN of the peer group is used, so one unusual company
     doesn't drive the result.
  4. Baseline P&L: revenue = filled positions x peer median revenue per
     employee. Each cost line = revenue x peer median ratio. Because medians of
     the parts don't add up to the median of the total, core operating income
     is built from the line medians and the difference is reported.
  6. Deal terms (Nov 27 decisions):
     - Synergy target = 8% of add-on revenue, the midpoint of L.E.K.'s 6-10%
       range for median acquirers.
     - Purchase price = add-on peer median EV / revenue x add-on revenue x
       (1 + control premium). EV = public float (10-K cover page; non-affiliate
       market value at the end of each company's 2nd fiscal quarter) + debt -
       cash. Control premium 22.5% = midpoint of the 10-35% range McKinsey
       reports for acquisition premiums. Applied to EV as a simplification.
  5. People cost check: modeled base pay (steps 03-04) x benefits load from
     BLS Employer Costs for Employee Compensation, June 2025 (private industry:
     wages and salaries = 70.2% of total compensation, so the load factor is
     1 / 0.702 = 1.4245). Loaded people cost is compared with the total cost
     base implied by the peer ratios.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
SYNERGY_PCT_OF_TARGET_REVENUE = 0.08   # L.E.K. median-acquirer range 6-10%, midpoint
CONTROL_PREMIUM = 0.225                # McKinsey: 10-35% premiums, midpoint
WAGE_SHARE_OF_COMP = 0.702          # BLS ECEC, June 2025, private industry
LOAD = 1 / WAGE_SHARE_OF_COMP

peers = pd.read_csv(ROOT / "data/raw/sec/peer_financials_10k.csv")
p = peers[peers.include == "yes"].copy()
p["sga"] = p.sga_combined_musd.fillna(p.sales_marketing_musd.fillna(0) + p.general_admin_musd.fillna(0))
p["sm_used"] = p.sales_marketing_musd
p["ga_used"] = p.general_admin_musd
p["core_op_income"] = p.gross_profit_musd - p.rd_musd.fillna(0) - p.sga
rows = []
for _, r in p.iterrows():
    rev = r.revenue_musd
    rows.append({
        "ticker": r.ticker, "side": r.side, "fiscal_year_end": r.fiscal_year_end, "employees": r.employees,
        "revenue_musd": rev,
        "revenue_per_employee_k": round(rev * 1000 / r.employees, 1),
        "gross_margin": round(r.gross_profit_musd / rev, 4),
        "rd_pct": round(r.rd_musd / rev, 4) if pd.notna(r.rd_musd) else None,
        "sm_pct": round(r.sm_used / rev, 4) if pd.notna(r.sm_used) else None,
        "ga_pct": round(r.ga_used / rev, 4) if pd.notna(r.ga_used) else None,
        "sga_pct": round(r.sga / rev, 4),
        "core_op_margin": round(r.core_op_income / rev, 4),
        "reported_op_margin": round(r.operating_income_musd / rev, 4),
        "dep_amort_pct": round(r.dep_amort_musd / rev, 4),
    })
ratios = pd.DataFrame(rows)
ratios.to_csv(OUT / "peer_ratios.csv", index=False)
med = ratios.groupby("side").median(numeric_only=True)
med.to_csv(OUT / "peer_medians.csv")

# ---- Baseline P&L for each company --------------------------------------------
plat = pd.read_csv(CLEAN / "platform_positions_priced.csv")
addon = pd.read_csv(CLEAN / "addon_positions.csv")
companies = {
    "Platform": ("platform", int(plat.filled.sum()), plat[plat.filled].base_pay_2025.sum()),
    "Add-on": ("addon", len(addon), addon.base_pay_2025.sum()),
}
pnl_rows = []
for name, (side, heads, base_pay) in companies.items():
    m = med.loc[side]
    rev = heads * m.revenue_per_employee_k / 1000           # $M
    gp = rev * m.gross_margin
    rd = rev * m.rd_pct
    sga = rev * m.sga_pct
    core = gp - rd - sga
    cost_base = rev - core
    people = base_pay / 1e6 * LOAD
    for line, val, basis in [
        ("Revenue", rev, f"{heads} filled positions x peer median revenue/employee ${m.revenue_per_employee_k:,.0f}K"),
        ("Cost of revenue", rev - gp, f"1 - peer median gross margin {m.gross_margin:.1%}"),
        ("Gross profit", gp, ""),
        ("R&D", rd, f"peer median {m.rd_pct:.1%} of revenue"),
        ("Sales, general & administrative", sga, f"peer median {m.sga_pct:.1%} of revenue"),
        ("Core operating income", core, f"built from line medians ({core/rev:.1%}); peer median core margin {m.core_op_margin:.1%}"),
        ("Depreciation & amortization", rev * m.dep_amort_pct, f"peer median {m.dep_amort_pct:.1%} of revenue"),
        ("EBITDA (approx.)", core + rev * m.dep_amort_pct, "core operating income + D&A"),
        ("Total cost base", cost_base, "revenue - core operating income"),
        ("People cost, fully loaded", people, f"modeled base pay ${base_pay/1e6:,.1f}M x {LOAD:.4f} (BLS ECEC Jun 2025)"),
        ("People cost as % of cost base", people / cost_base, "check: should be well under 100%"),
        ("People cost as % of revenue", people / rev, ""),
    ]:
        pnl_rows.append({"company": name, "line": line, "value": round(val, 4 if "%" in line else 2), "basis": basis})
pnl = pd.DataFrame(pnl_rows)
pnl.to_csv(OUT / "baseline_pnl.csv", index=False)

# ---- Deal terms ------------------------------------------------------------------
val = pd.read_csv(ROOT / "data/raw/sec/peer_valuation_inputs.csv")
val = val.merge(peers[["ticker", "revenue_musd"]], on="ticker")
val["enterprise_value_musd"] = val.public_float_musd + val.debt_musd - val.cash_musd
val["ev_to_revenue"] = (val.enterprise_value_musd / val.revenue_musd).round(3)
val.to_csv(OUT / "peer_valuation.csv", index=False)
ev_rev = val.ev_to_revenue.median()
addon_rev = pnl[(pnl.company == "Add-on") & (pnl.line == "Revenue")].value.iloc[0]
addon_ebitda = pnl[(pnl.company == "Add-on") & (pnl.line == "EBITDA (approx.)")].value.iloc[0]
plat_ebitda = pnl[(pnl.company == "Platform") & (pnl.line == "EBITDA (approx.)")].value.iloc[0]
synergy = addon_rev * SYNERGY_PCT_OF_TARGET_REVENUE
ev_unaffected = addon_rev * ev_rev
price = ev_unaffected * (1 + CONTROL_PREMIUM)
deal = pd.DataFrame([
    ("Peer median EV / revenue (hardware)", ev_rev, "median of 5 peers: public float + debt - cash, / revenue"),
    ("Add-on unaffected enterprise value ($M)", ev_unaffected, "add-on revenue x peer median"),
    ("Control premium", CONTROL_PREMIUM, "midpoint of 10-35% (McKinsey)"),
    ("Purchase price, enterprise value ($M)", price, "unaffected value x (1 + premium)"),
    ("Price / add-on revenue", price / addon_rev, ""),
    ("Price / add-on EBITDA, before synergies", price / addon_ebitda, "near-zero EBITDA makes this multiple meaningless on its own"),
    ("Run-rate cost synergy target ($M)", synergy, "8% of add-on revenue (L.E.K. 6-10% range, midpoint)"),
    ("Price / (add-on EBITDA + synergies)", price / (addon_ebitda + synergy), "what the sponsor is really paying for"),
    ("Combined EBITDA before synergies ($M)", plat_ebitda + addon_ebitda, ""),
    ("Combined EBITDA with full run-rate synergies ($M)", plat_ebitda + addon_ebitda + synergy, ""),
], columns=["item", "value", "basis"])
deal["value"] = deal.value.round(3)
deal.to_csv(OUT / "deal_terms.csv", index=False)

pd.set_option("display.width", 200)
print(val[["ticker", "public_float_musd", "debt_musd", "cash_musd", "enterprise_value_musd", "revenue_musd", "ev_to_revenue"]].to_string(index=False))
print(deal.to_string(index=False))
print(ratios.to_string(index=False))
print("\nPeer medians:\n", med.round(4).to_string())
print("\nBaseline P&L ($M unless %):")
print(pnl.pivot(index="line", columns="company", values="value").reindex(pnl.line.unique()).to_string())
