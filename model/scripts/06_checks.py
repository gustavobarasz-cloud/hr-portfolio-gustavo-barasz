"""
Step 06: Independent checks on the pipeline outputs.

Each check recomputes a number a DIFFERENT way from how the pipeline produced it,
or confirms a structural rule. Any failure stops the run.
"""
from pathlib import Path
import pandas as pd
import pyreadr

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def tree_checks(df, label, id_col="desk_id"):
    ids = set(df[id_col])
    roots = df.parent_id.isna().sum()
    check(f"{label}: exactly one top position", roots == 1, f"roots={roots}")
    orphans = df[df.parent_id.notna() & ~df.parent_id.isin(ids)]
    check(f"{label}: every parent exists", orphans.empty, f"orphans={len(orphans)}")
    parent = dict(zip(df[id_col], df.parent_id))
    cyc = 0
    for d in ids:
        seen, x = set(), d
        while pd.notna(parent.get(x)) and x not in seen:
            seen.add(x); x = parent[x]
        cyc += x in seen
    check(f"{label}: no reporting loops", cyc == 0, f"loops={cyc}")
    recount = df.parent_id.value_counts()
    stored = df.set_index(id_col).span_all
    diff = (stored.reindex(recount.index).fillna(0) - recount).abs().sum() + stored[~stored.index.isin(recount.index)].sum()
    check(f"{label}: spans recount by a second method", diff == 0, f"abs diff={diff}")
    check(f"{label}: spans sum to positions minus one", stored.sum() == len(df) - 1, f"{stored.sum()} vs {len(df)-1}")


# ---- Platform ------------------------------------------------------------------
p = pd.read_csv(CLEAN / "platform_positions_priced.csv")
p["parent_id"] = p.parent_id.astype("Int64")
tree_checks(p, "Platform")
hier = list(pyreadr.read_r(str(ROOT / "data/raw/hrsample/hierarchy_table.rda")).values())[0]
check("Platform: position count equals source hierarchy", len(p) == len(hier), f"{len(p)} vs {len(hier)}")
check("Platform: filled + vacant = total", p.filled.sum() + (~p.filled).sum() == len(p))
check("Platform: every position has a SOC code and market pay", p.soc_code.notna().all() and (p.market_point_2025 > 0).all())
recalc = (p.market_point_2025 * p.relative_pay).round(0)
mask = p.filled
check("Platform: base pay = market point x relative pay", (recalc[mask] - p.base_pay_2025[mask]).abs().max() <= 1)
check("Platform: relative pay within winsor bounds", p.relative_pay.between(0.8, 1.7).all(),
      f"range {p.relative_pay.min()}-{p.relative_pay.max()}")
lay = p.groupby("layer").size().to_dict()
check("Platform: layer counts 1/9/42/157/1028", lay == {1: 1, 2: 9, 3: 42, 4: 157, 5: 1028}, str(lay))

# ---- Add-on ----------------------------------------------------------------------
a = pd.read_csv(CLEAN / "addon_positions.csv")
tree_checks(a, "Add-on")
check("Add-on: 300 positions", len(a) == 300)
bls = pd.read_excel(ROOT / "data/raw/bls/nat4d_M2025_dl.xlsx", dtype={"OCC_CODE": str, "NAICS": str})
ind = bls[(bls.NAICS == "334100") & (bls.O_GROUP == "detailed")].copy()
ind["emp"] = pd.to_numeric(ind.TOT_EMP, errors="coerce")
ind = ind[ind.emp.notna() & (ind.OCC_CODE != "11-1011")]
exact = ind.set_index("OCC_CODE").emp / ind.emp.sum() * 299
got = a[a.soc_code != "11-1011"].soc_code.value_counts().reindex(exact.index).fillna(0)
check("Add-on: each occupation within 1 position of its exact BLS share", (got - exact).abs().max() < 1,
      f"max deviation {(got - exact).abs().max():.2f}")
check("Add-on: exactly one CEO", (a.soc_code == "11-1011").sum() == 1)
check("Add-on: pay equals market point", (a.base_pay_2025 - a.market_point_2025.round(0)).abs().max() == 0)
check("Add-on: managers are exactly the positions with reports", (a.is_manager == (a.span_all > 0)).all())

# ---- Crosswalk and skills --------------------------------------------------------
xw = pd.read_csv(CLEAN / "crosswalk_platform.csv")
combos = p.groupby(["job_name", "function"]).size()
check("Crosswalk covers every platform job x function", len(xw) == len(combos) and xw.positions.sum() == len(p))
req = pd.read_csv(CLEAN / "onet_skill_requirements.csv")
per = req.groupby("soc_code").skill.nunique()
socs = set(p.soc_code) | set(a.soc_code)
check("Skills: every occupation has all 35 O*NET skills", all(per.get(s, 0) == 35 for s in socs),
      f"{sum(per.get(s,0)==35 for s in socs)}/{len(socs)}")

# ---- Peer benchmarks and P&L ---------------------------------------------------------
peers = pd.read_csv(ROOT / "data/raw/sec/peer_financials_10k.csv")
inc = peers[peers.include == "yes"]
gp_check = (inc.revenue_musd - inc.cost_of_revenue_musd - inc.gross_profit_musd).abs().max()
check("Peers: revenue - cost of revenue = gross profit (each 10-K)", gp_check <= 0.15, f"max diff ${gp_check:.2f}M")
op = inc.gross_profit_musd - inc.total_operating_expenses_musd - inc.operating_income_musd
check("Peers: gross profit - operating expenses = operating income", op.abs().max() <= 0.15, f"max diff ${op.abs().max():.2f}M")
check("Peers: five per side", (inc.side.value_counts() == 5).all(), str(inc.side.value_counts().to_dict()))
pnl = pd.read_csv(ROOT / "data/outputs/baseline_pnl.csv").pivot(index="line", columns="company", values="value")
for co in ["Platform", "Add-on"]:
    c = pnl[co]
    check(f"P&L {co}: gross profit = revenue - cost of revenue", abs(c["Revenue"] - c["Cost of revenue"] - c["Gross profit"]) < 0.05)
    check(f"P&L {co}: people cost below total cost base", c["People cost, fully loaded"] < c["Total cost base"],
          f"{c['People cost as % of cost base']:.1%}")

# ---- Report --------------------------------------------------------------------------
w = max(len(n) for n, _, _ in results)
for n, ok, d in results:
    print(f"{'PASS' if ok else 'FAIL'}  {n.ljust(w)}  {d}")
fails = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed")
pd.DataFrame(results, columns=["check", "passed", "detail"]).to_csv(ROOT / "docs" / "pipeline_checks.csv", index=False)
assert not fails, fails
