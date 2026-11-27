"""
Builds the Excel model: excel/Workforce_Integration_Model.xlsx (and a copy for the website).

Everything the scenarios depend on is a live formula: change a lever setting or an
assumption and every total recalculates. Three tabs hold rebuild exercises (yellow
cells) with a check cell that turns TRUE when the rebuilt formula matches the model.

Colors follow the usual financial-model convention:
  blue text = typed input, black = formula, green = link to another sheet,
  yellow fill = key assumption or a cell for you to fill in.

Run from the repo root:  python3 model/excel/build_workbook.py
Then recalculate once (LibreOffice or Excel) so previewers show values; Excel also recalculates on open.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[2]
CLEAN, OUTD = ROOT / "data" / "clean", ROOT / "data" / "outputs"
DEST = ROOT / "excel" / "Workforce_Integration_Model.xlsx"

F = "Arial"
BLUE, BLACK, GREEN = Font(name=F, color="0000FF"), Font(name=F, color="000000"), Font(name=F, color="008000")
BOLD, TITLE, MUTED = Font(name=F, bold=True), Font(name=F, bold=True, size=14), Font(name=F, color="666666", italic=True)
HEAD = Font(name=F, bold=True, color="FFFFFF")
HEAD_FILL, YELLOW = PatternFill("solid", fgColor="1F2937"), PatternFill("solid", fgColor="FFFF00")
THIN = Border(bottom=Side(style="thin", color="D0D5DD"))
USD = '$#,##0;($#,##0);"-"'
USDM = '$#,##0.0,,"M";($#,##0.0,,"M");"-"'
MUSD = '$#,##0.0;($#,##0.0);"-"'
PCT, X = '0.0%;(0.0%);"-"', '0.0"x"'

wb = Workbook()


def sheet(name, widths):
    ws = wb.create_sheet(name)
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.sheet_view.showGridLines = False
    return ws


def header(ws, row, labels):
    for j, l in enumerate(labels, start=1):
        c = ws.cell(row=row, column=j, value=l)
        c.font, c.fill = HEAD, HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 30
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def name(n, ref):
    wb.defined_names[n] = DefinedName(n, attr_text=ref)


def put(ws, ref, value, font=BLACK, fmt=None, fill=None, note=None):
    c = ws[ref]
    c.value, c.font = value, font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if note: c.comment = Comment(note, "Model")
    return c


# ------------------------------------------------------------------ data
plat = pd.read_csv(CLEAN / "platform_positions_priced.csv")
addon = pd.read_csv(CLEAN / "addon_positions.csv")
spos = pd.read_csv(OUTD / "scenario_positions.csv", dtype={"desk_id": str})
opts = pd.read_csv(OUTD / "lever_options.csv")
scen = pd.read_csv(OUTD / "integration_scenarios.csv").set_index("scenario")
rank = pd.read_csv(OUTD / "retention_ranking.csv")
med = pd.read_csv(OUTD / "peer_medians.csv").set_index("side")
deal = pd.read_csv(OUTD / "deal_terms.csv").set_index("item").value
attr = pd.read_csv(CLEAN / "platform_attrition_2018.csv")

ORDER = ["Off", "Light", "Medium", "Full"]
LEVERS = list(dict.fromkeys(opts.lever))
# removed_at: the first setting (0-3) whose list contains the position. Settings are nested, checked below.
# rebuild membership per lever/setting from lever_options role lists is lossy, so recompute from step 09 directly
import importlib.util
spec = importlib.util.spec_from_file_location("s09", ROOT / "model/scripts/09_integration_scenarios.py")
s09 = importlib.util.module_from_spec(spec)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(s09)
removed_at = {}
for l in LEVERS:
    prev = set()
    for k, st in enumerate(ORDER):
        if st not in s09.lev[l]:
            continue
        cur = {(s09.LEVER_COMPANY[l], str(i)) for i in s09.lev[l][st]}
        assert prev <= cur, f"{l}: settings not nested"
        for key in cur - prev:
            removed_at[key] = (l, k)
        prev = cur

pos = pd.concat([
    plat.assign(company="Platform", tenure=plat.tenure_years, title=plat.job_name),
    addon.assign(company="Add-on", tenure=np.nan, title=addon.soc_title),
], ignore_index=True)
pos["desk_id"] = pos.desk_id.astype(str)
pos["parent"] = pos.parent_id.map(lambda v: "" if pd.isna(v) else (str(int(v)) if isinstance(v, float) else str(v)))
N = len(pos)
P0, P1 = 2, N + 1  # data rows on Positions

# ------------------------------------------------------------------ README
ws = wb.active
ws.title = "README"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 110
lines = [
    ("Workforce Integration Model: Switch & Apoc Software + Tank & Dozer Devices", TITLE),
    ("Personal portfolio project by Gustavo Barasz. The companies are fictional; all data is public (hrsample CC0, BLS, O*NET CC BY 4.0, SEC 10-Ks).", MUTED),
    ("", None),
    ("What this workbook does", BOLD),
    ("It sizes three integration scenarios (A, B, C) and one you set yourself (Custom). Every scenario total is a live formula over the 1,537-position roster.", None),
    ("Change a lever setting on the Levers tab, or any assumption on the Assumptions tab, and the Summary recalculates.", None),
    ("", None),
    ("Color legend", BOLD),
    ("Blue text = typed input (from a public source or a labeled assumption).  Black = formula.  Green = link to another tab.", None),
    ("Yellow fill = key assumption, or a cell for you to fill in.", None),
    ("", None),
    ("Tabs", BOLD),
    ("Assumptions: every rate the model uses, each with its source.", None),
    ("PnL: baseline P&Ls built from peer medians, and the deal math (price, synergy target).", None),
    ("Levers: settings per scenario. Edit the Custom column (drop-down lists).", None),
    ("Positions: every position, its loaded cost, severance, and whether each scenario removes it.", None),
    ("Retention: the ranked list of key add-on people and the retention pool per scenario.", None),
    ("Summary: the scenarios side by side, with a check against the Python model.", None),
    ("Spans, Attrition, AddonMix: rebuild exercises (below).", None),
    ("Checks: everything that must be TRUE.", None),
    ("", None),
    ("Rebuild exercises (yellow cells)", BOLD),
    ("1. Spans: write a COUNTIF in column E that counts each manager's direct reports from the Positions tab. Row 2 shows the pattern; fill down.", None),
    ("2. Attrition: complete average headcount and attrition rate for each group, Compliance included (19 / ((88 + 83) / 2) = 22.2%). Row 2 is an example.", None),
    ("3. AddonMix: rebuild the Software Developers allocation in the box at the right: share of industry employment x 299, then the largest-remainder rounding.", None),
    ("Each exercise has a check column that shows TRUE when your formula matches the model. The Checks tab counts them.", None),
]
for i, (t, f) in enumerate(lines, start=1):
    c = ws.cell(row=i, column=1, value=t)
    c.font = f or BLACK
    c.alignment = Alignment(wrap_text=True)

# ------------------------------------------------------------------ Assumptions
wa = sheet("Assumptions", [46, 14, 70])
put(wa, "A1", "Assumptions", TITLE)
header(wa, 3, ["Assumption", "Value", "Source"])
A = [
    ("WageShare", "Wages as a share of total compensation", 0.702, PCT, "BLS Employer Costs for Employee Compensation, June 2025, private industry"),
    ("Load", "Benefits load (multiplier on base pay)", "=1/WageShare", '0.0000"x"', "Formula: 1 / wage share"),
    ("SevWkP", "Severance weeks per year of service, professionals", 1, "0", "Most common formula (WorldatWork via SHRM)"),
    ("SevWkM", "Severance weeks per year of service, managers and executives", 2, "0", "Median for officers and executives (PlanSponsor)"),
    ("SevMin", "Severance minimum (weeks)", 4, "0", "Common floor (Hewitt)"),
    ("SevMax", "Severance maximum (weeks)", 26, "0", "Common cap (Pave)"),
    ("TenureAddon", "Add-on tenure (years)", 4.9, "0.0", "BLS Employee Tenure, January 2026: manufacturing median"),
    ("TenureFallback", "Platform tenure when missing (years)", 3.8, "0.0", "BLS Employee Tenure, January 2026: professional and business services median"),
    ("BenMonths", "Benefits continuation (months of non-wage cost)", 3, "0", "SHRM: 3 months is typical"),
    ("RetPct", "Retention award, % of base", 0.40, PCT, "WTW 2024 M&A Retention Study: salaried employees"),
    ("RetCEO", "Retention award, % of base, CEO", 1.40, PCT, "WTW 2024 M&A Retention Study: CEO"),
    ("OtherX", "Other one-time costs (systems, PMO, advisors), x run-rate savings", 0.5, X, "Assumption; total one-time cost is tested against Deloitte's 0.5x-1.5x range"),
    ("Ramp1", "Share of run-rate savings in year 1", 0.40, PCT, "BCG: 70% of buyers need 2-3 years to full run rate"),
    ("Ramp2", "Share of run-rate savings in year 2", 0.80, PCT, "Same"),
    ("Ramp3", "Share of run-rate savings in year 3", 1.00, PCT, "Same"),
    ("SynergyPct", "Synergy target, % of add-on revenue", 0.08, PCT, "L.E.K.: 6-10% of target revenue for median acquirers; midpoint"),
]
for i, (nm, label, v, fmt, src) in enumerate(A, start=4):
    put(wa, f"A{i}", label)
    put(wa, f"B{i}", v, BLUE if not str(v).startswith("=") else BLACK, fmt,
        YELLOW if nm in {"SynergyPct", "OtherX", "RetPct", "SevWkP", "SevWkM"} else None)
    put(wa, f"C{i}", src, MUTED)
    name(nm, f"Assumptions!$B${i}")

# ------------------------------------------------------------------ PnL
wp = sheet("PnL", [44, 16, 16, 60])
put(wp, "A1", "Baseline P&L and deal math ($M)", TITLE)
header(wp, 3, ["Line", "Platform", "Add-on", "Basis"])
pm, am = med.loc["platform"], med.loc["addon"]
rows = [
    ("Filled positions", f"=SUMIFS(Positions!$J${P0}:$J${P1},Positions!$A${P0}:$A${P1},\"Platform\")",
     f"=SUMIFS(Positions!$J${P0}:$J${P1},Positions!$A${P0}:$A${P1},\"Add-on\")", "0", "Positions tab", GREEN),
    ("Peer median revenue per employee ($K)", pm.revenue_per_employee_k, am.revenue_per_employee_k, "0.0", "SEC 10-K peers, median (step 07)", BLUE),
    ("Peer median gross margin", pm.gross_margin, am.gross_margin, PCT, "SEC 10-K peers", BLUE),
    ("Peer median R&D % of revenue", pm.rd_pct, am.rd_pct, PCT, "SEC 10-K peers", BLUE),
    ("Peer median SG&A % of revenue", pm.sga_pct, am.sga_pct, PCT, "SEC 10-K peers", BLUE),
    ("Peer median D&A % of revenue", pm.dep_amort_pct, am.dep_amort_pct, PCT, "SEC 10-K peers", BLUE),
    ("Revenue", "=B4*B5/1000", "=C4*C5/1000", MUSD, "Filled positions x revenue per employee", BLACK),
    ("Cost of revenue", "=B10*(1-B6)", "=C10*(1-C6)", MUSD, "Revenue x (1 - gross margin)", BLACK),
    ("Gross profit", "=B10-B11", "=C10-C11", MUSD, "", BLACK),
    ("R&D", "=B10*B7", "=C10*C7", MUSD, "", BLACK),
    ("SG&A", "=B10*B8", "=C10*C8", MUSD, "", BLACK),
    ("Core operating income", "=B12-B13-B14", "=C12-C13-C14", MUSD, "Gross profit - R&D - SG&A", BLACK),
    ("D&A", "=B10*B9", "=C10*C9", MUSD, "", BLACK),
    ("EBITDA", "=B15+B16", "=C15+C16", MUSD, "Core operating income + D&A", BLACK),
    ("People cost, fully loaded", f"=SUMIFS(Positions!$R${P0}:$R${P1},Positions!$A${P0}:$A${P1},\"Platform\")/1000000",
     f"=SUMIFS(Positions!$R${P0}:$R${P1},Positions!$A${P0}:$A${P1},\"Add-on\")/1000000", MUSD, "Positions tab: base pay x load, filled only", GREEN),
    ("People cost as % of cost base", "=B18/(B10-B15)", "=C18/(C10-C15)", PCT, "Cost base = revenue - core operating income", BLACK),
]
for i, (label, b, cc, fmt, basis, font) in enumerate(rows, start=4):
    put(wp, f"A{i}", label, BOLD if label in {"Revenue", "EBITDA"} else BLACK)
    put(wp, f"B{i}", b, font, fmt); put(wp, f"C{i}", cc, font, fmt); put(wp, f"D{i}", basis, MUTED)
put(wp, "A22", "Deal", BOLD)
deal_rows = [
    ("Peer median EV / revenue (hardware)", float(deal["Peer median EV / revenue (hardware)"]), X, BLUE, "Public float + debt - cash, / revenue; 5 peers (step 07)"),
    ("Unaffected enterprise value", "=C10*B23", MUSD, BLACK, "Add-on revenue x EV / revenue"),
    ("Control premium", float(deal["Control premium"]), PCT, BLUE, "Midpoint of 10-35% (McKinsey)"),
    ("Purchase price (enterprise value)", "=B24*(1+B25)", MUSD, BLACK, ""),
    ("Synergy target (run rate)", "=C10*SynergyPct", MUSD, BLACK, "Add-on revenue x synergy %"),
    ("Price / add-on EBITDA, before synergies", "=B26/C17", X, BLACK, "Meaningless on its own: EBITDA is near zero"),
    ("Price / (add-on EBITDA + synergy target)", "=B26/(C17+B27)", X, BLACK, "What the sponsor is really paying for"),
    ("Combined EBITDA before synergies", "=B17+C17", MUSD, BLACK, ""),
]
for i, (label, v, fmt, font, basis) in enumerate(deal_rows, start=23):
    put(wp, f"A{i}", label); put(wp, f"B{i}", v, font, fmt); put(wp, f"D{i}", basis, MUTED)
for nm, ref in [("Target", "PnL!$B$27"), ("Price", "PnL!$B$26"), ("AddonEBITDA", "PnL!$C$17"), ("CombinedEBITDA", "PnL!$B$30")]:
    name(nm, ref)

# ------------------------------------------------------------------ Levers
wl = sheet("Levers", [32, 10, 12, 12, 12, 14, 3, 8, 8, 8, 8])
put(wl, "A1", "Lever settings by scenario", TITLE)
put(wl, "A2", "Edit the Custom column (blue, drop-down). Settings: Off, Light, Medium, Full (not every lever has every setting).", MUTED)
header(wl, 4, ["Lever", "Company", "A", "B", "C", "Custom", "", "idx A", "idx B", "idx C", "idx Custom"])
dv = DataValidation(type="list", formula1='"Off,Light,Medium,Full"', allow_blank=False)
wl.add_data_validation(dv)
L0 = 5
for i, l in enumerate(LEVERS, start=L0):
    put(wl, f"A{i}", l); put(wl, f"B{i}", s09.LEVER_COMPANY[l])
    for col, sc in zip("CDE", "ABC"):
        put(wl, f"{col}{i}", scen.loc[sc, f"lever: {l}"], BLUE)
    put(wl, f"F{i}", scen.loc["B", f"lever: {l}"], BLUE, fill=YELLOW)
    dv.add(f"F{i}")
    for src, dst in zip("CDEF", "HIJK"):
        put(wl, f"{dst}{i}", f'=MATCH({src}{i},{{"Off","Light","Medium","Full"}},0)-1', BLACK, "0")
L1 = L0 + len(LEVERS) - 1
RET_ROW = L1 + 2
put(wl, f"A{RET_ROW}", "People with retention awards")
for col, sc in zip("CDE", "ABC"):
    put(wl, f"{col}{RET_ROW}", int(scen.loc[sc, "retention_recipients"]), BLUE, "0")
put(wl, f"F{RET_ROW}", 25, BLUE, "0", YELLOW)
put(wl, f"A{RET_ROW + 1}", "Valid settings per lever: Leadership, Back office, IT, Business support: Off/Light/Medium/Full. "
    "Marketing & customer service, Platform layers: Off/Medium/Full. Sales coverage: Off/Full. "
    "An unavailable setting falls back to the next lower one that exists.", MUTED)
name("LeverNames", f"Levers!$A${L0}:$A${L1}")
SC_COLS = {"A": "H", "B": "I", "C": "J", "Custom": "K"}

# ------------------------------------------------------------------ Positions
wq = sheet("Positions", [9, 8, 8, 6, 18, 26, 9, 34, 17, 7, 11, 8, 26, 9, 8, 9, 8, 12, 12, 6, 6, 6, 8])
put(wq, "A1", None)
heads = ["Company", "Position", "Reports to", "Layer", "Function", "Job family", "SOC", "Title", "Level", "Filled",
         "Base pay ($)", "Tenure (yrs)", "Lever that can remove it", "Removed from setting", "Sev. wks / yr",
         "Tenure used", "Sev. weeks", "Loaded cost ($)", "Severance + benefits ($)", "Out A", "Out B", "Out C", "Out Custom"]
header(wq, 1, heads)
for r, row in enumerate(pos.itertuples(), start=P0):
    key = (row.company, row.desk_id)
    lev_, at = removed_at.get(key, ("", None))
    vals = [row.company, row.desk_id, row.parent, int(row.layer), row.function, row.job_family, row.soc_code, row.title,
            row.level, int(bool(row.filled)), float(row.base_pay_2025), None if pd.isna(row.tenure) else float(row.tenure), lev_, at]
    for j, v in enumerate(vals, start=1):
        c = wq.cell(row=r, column=j, value=v)
        c.font = BLUE
    wq.cell(row=r, column=11).number_format = USD
    wq.cell(row=r, column=12).number_format = "0.0"
    f = {
        15: f'=IF(LEFT(I{r},1)="P",SevWkP,SevWkM)',
        16: f'=IF(L{r}="",IF(A{r}="Add-on",TenureAddon,TenureFallback),L{r})',
        17: f"=MIN(MAX(O{r}*P{r},SevMin),SevMax)",
        18: f"=K{r}*Load*J{r}",
        19: f"=J{r}*(K{r}*Q{r}/52+K{r}*(Load-1)*BenMonths/12)",
    }
    for j, sc in zip(range(20, 24), ["A", "B", "C", "Custom"]):
        col = SC_COLS[sc]
        f[j] = f'=IF(M{r}="",0,IF(INDEX(Levers!${col}${L0}:${col}${L1},MATCH(M{r},LeverNames,0))>=N{r},1,0))'
    for j, v in f.items():
        c = wq.cell(row=r, column=j, value=v)
        c.font = BLACK if j < 20 else GREEN
    for j in (18, 19):
        wq.cell(row=r, column=j).number_format = USD
    wq.cell(row=r, column=17).number_format = "0.0"
wq.auto_filter.ref = f"A1:W{P1}"

# ------------------------------------------------------------------ Retention
wr = sheet("Retention", [6, 9, 40, 16, 10, 12, 8, 8, 8, 8, 8, 8, 8, 8, 8, 12, 12, 12, 12])
header(wr, 1, ["Rank", "Position", "Title", "Level", "Award %", "Award ($)", "Removed at Leadership setting",
               "Kept A", "Kept B", "Kept C", "Kept Custom", "Count A", "Count B", "Count C", "Count Custom",
               "Paid A", "Paid B", "Paid C", "Paid Custom"])
lead_row = L0 + LEVERS.index("Leadership")
R0, R1 = 2, 1 + len(rank)
base_by_id = dict(zip(addon.desk_id.astype(str), addon.base_pay_2025))
for r, row in enumerate(rank.itertuples(), start=R0):
    put(wr, f"A{r}", r - 1, BLUE); put(wr, f"B{r}", row.desk_id, BLUE); put(wr, f"C{r}", row.soc_title, BLUE)
    put(wr, f"D{r}", row.level, BLUE)
    put(wr, f"E{r}", f'=IF(D{r}="E1 Executive",RetCEO,RetPct)', BLACK, PCT)
    put(wr, f"F{r}", f"=INDEX(Positions!$K${P0}:$K${P1},MATCH(B{r},Positions!$B${P0}:$B${P1},0))*E{r}", GREEN, USD)
    put(wr, f"G{r}", None if pd.isna(row.leadership_removed_at) else int(row.leadership_removed_at), BLUE)
    for k, sc in enumerate(["A", "B", "C", "Custom"]):
        kept, cnt, paid = get_column_letter(8 + k), get_column_letter(12 + k), get_column_letter(16 + k)
        idx = f"Levers!${SC_COLS[sc]}${lead_row}"
        put(wr, f"{kept}{r}", f'=IF(OR(G{r}="",G{r}>{idx}),1,0)', GREEN)
        put(wr, f"{cnt}{r}", f"=SUM({kept}${R0}:{kept}{r})")
        retn = f"Levers!${'CDEF'[k]}${RET_ROW}"
        put(wr, f"{paid}{r}", f"=IF(AND({kept}{r}=1,{cnt}{r}<={retn}),F{r},0)", BLACK, USD)
for k in range(4):
    name(f"RetPool{k}", f"Retention!${get_column_letter(16 + k)}${R0}:${get_column_letter(16 + k)}${R1}")

# ------------------------------------------------------------------ Summary
wsu = sheet("Summary", [44, 16, 16, 16, 16])
put(wsu, "A1", "Scenarios side by side", TITLE)
put(wsu, "A2", "All values recalculate from the Positions, Retention, Levers and Assumptions tabs.", MUTED)
header(wsu, 4, ["Measure", "A. Share the back office", "B. Integrate functions (recommended)", "C. Full integration", "Custom"])
OUTC = ["T", "U", "V", "W"]
srows = [
    ("Positions removed", lambda k: f"=SUM(Positions!{OUTC[k]}${P0}:{OUTC[k]}${P1})", "0"),
    ("…from the add-on", lambda k: f'=SUMIFS(Positions!{OUTC[k]}${P0}:{OUTC[k]}${P1},Positions!$A${P0}:$A${P1},"Add-on")', "0"),
    ("…from the platform", lambda k: f'=SUMIFS(Positions!{OUTC[k]}${P0}:{OUTC[k]}${P1},Positions!$A${P0}:$A${P1},"Platform")', "0"),
    ("Share of the add-on removed", lambda k: f'={get_column_letter(2 + k)}6/COUNTIF(Positions!$A${P0}:$A${P1},"Add-on")', PCT),
    ("Run-rate savings ($M)", lambda k: f"=SUMPRODUCT(Positions!$R${P0}:$R${P1},Positions!{OUTC[k]}${P0}:{OUTC[k]}${P1})/1000000", MUSD),
    ("Share of synergy target", lambda k: f"={get_column_letter(2 + k)}9/Target", PCT),
    ("Severance and benefits ($M)", lambda k: f"=SUMPRODUCT(Positions!$S${P0}:$S${P1},Positions!{OUTC[k]}${P0}:{OUTC[k]}${P1})/1000000", MUSD),
    ("Retention awards ($M)", lambda k: f"=SUM(RetPool{k})/1000000", MUSD),
    ("Systems, program office, advisors ($M)", lambda k: f"={get_column_letter(2 + k)}9*OtherX", MUSD),
    ("One-time cost ($M)", lambda k: f"=SUM({get_column_letter(2 + k)}11:{get_column_letter(2 + k)}13)", MUSD),
    ("One-time cost / run-rate savings", lambda k: f"=IF({get_column_letter(2 + k)}9=0,0,{get_column_letter(2 + k)}14/{get_column_letter(2 + k)}9)", X),
    ("Year-1 savings ($M)", lambda k: f"={get_column_letter(2 + k)}9*Ramp1", MUSD),
    ("Year-2 savings ($M)", lambda k: f"={get_column_letter(2 + k)}9*Ramp2", MUSD),
    ("Year-3 savings ($M)", lambda k: f"={get_column_letter(2 + k)}9*Ramp3", MUSD),
    ("Payback (years, with ramp)", lambda k: (lambda c: f"=IF({c}9=0,0,IF({c}14<={c}16,{c}14/{c}16,IF({c}14<={c}16+{c}17,1+({c}14-{c}16)/{c}17,"
                                                                f"2+({c}14-{c}16-{c}17)/{c}18)))")(get_column_letter(2 + k)), "0.0"),
    ("Combined EBITDA at full run rate ($M)", lambda k: f"=CombinedEBITDA+{get_column_letter(2 + k)}9", MUSD),
    ("Price / (add-on EBITDA + savings)", lambda k: f"=Price/(AddonEBITDA+{get_column_letter(2 + k)}9)", X),
]
for i, (label, fn, fmt) in enumerate(srows, start=5):
    put(wsu, f"A{i}", label, BOLD if label.startswith("Run-rate") else BLACK)
    for k in range(4):
        put(wsu, f"{get_column_letter(2 + k)}{i}", fn(k), GREEN if "Positions" in fn(k) or "RetPool" in fn(k) else BLACK, fmt)
put(wsu, "A24", "Check against the Python model (data/outputs/integration_scenarios.csv)", BOLD)
checks_py = [("Run-rate savings ($M)", 9, "run_rate_musd", 0.001), ("One-time cost ($M)", 14, "one_time_musd", 0.002),
             ("Positions removed", 5, "positions_removed", 0.5), ("Payback (years)", 19, "payback_years", 0.002)]
for i, (label, srow, colname, tol) in enumerate(checks_py, start=25):
    put(wsu, f"A{i}", f"{label}: Python value / matches?")
    for k, sc in enumerate("ABC"):
        c = get_column_letter(2 + k)
        put(wsu, f"{c}{i}", float(scen.loc[sc, colname]), BLUE, "0.000")
    put(wsu, f"E{i}", f"=AND(ABS(B{srow}-B{i})<={tol},ABS(C{srow}-C{i})<={tol},ABS(D{srow}-D{i})<={tol})")
name("PyMatch", "Summary!$E$25:$E$28")

# ------------------------------------------------------------------ Spans (exercise 1)
wsp = sheet("Spans", [10, 8, 20, 18, 16, 10])
header(wsp, 1, ["Position", "Layer", "Function", "Span in model", "Your COUNTIF", "Match?"])
mgr = plat[plat.is_manager].sort_values(["layer", "desk_id"])
S0, S1 = 2, 1 + len(mgr)
for r, row in enumerate(mgr.itertuples(), start=S0):
    put(wsp, f"A{r}", str(row.desk_id), BLUE); put(wsp, f"B{r}", int(row.layer), BLUE); put(wsp, f"C{r}", row.function, BLUE)
    put(wsp, f"D{r}", int(row.span_all), BLUE, "0")
    put(wsp, f"E{r}", f"=COUNTIF(Positions!$C${P0}:$C${P1},A{r})" if r == S0 else None, BLACK, "0", YELLOW)
    put(wsp, f"F{r}", f'=IF(E{r}="","",E{r}=D{r})')
wsp["E1"].comment = Comment("Row 2 shows the pattern. Fill it down. COUNTIF counts how many positions list this position as their manager.", "Model")
put(wsp, "H2", "Exercise 1: write the COUNTIF, fill down. Matches:", BOLD)
put(wsp, "H3", f'=COUNTIF(F{S0}:F{S1},TRUE)&" of {len(mgr)}"')
name("Ex1Done", f"Spans!$F${S0}:$F${S1}")

# ------------------------------------------------------------------ Attrition (exercise 2)
wt = sheet("Attrition", [22, 12, 12, 13, 18, 16, 14, 10])
header(wt, 1, ["Group", "Headcount start", "Headcount end", "Terminations", "Your average headcount", "Your attrition rate",
               "Rate in model", "Match?"])
fn_attr = attr[attr.group_by == "function"].copy()
fn_attr = pd.concat([fn_attr[fn_attr.group == "Finance"], fn_attr[fn_attr.group != "Finance"]])
T0, T1 = 2, 1 + len(fn_attr)
for r, row in enumerate(fn_attr.itertuples(), start=T0):
    put(wt, f"A{r}", row.group, BLUE)
    put(wt, f"B{r}", int(row.headcount_start), BLUE); put(wt, f"C{r}", int(row.headcount_end), BLUE); put(wt, f"D{r}", float(row.terminations), BLUE, "0")
    ex = r == T0
    put(wt, f"E{r}", f"=(B{r}+C{r})/2" if ex else None, BLACK, "0.0", YELLOW)
    put(wt, f"F{r}", f"=D{r}/E{r}" if ex else None, BLACK, PCT, YELLOW)
    put(wt, f"G{r}", float(row.attrition_rate), BLUE, PCT)
    put(wt, f"H{r}", f'=IF(F{r}="","",ROUND(F{r},3)=ROUND(G{r},3))')
put(wt, "J2", "Exercise 2: average headcount = (start + end) / 2; rate = terminations / average. Row 2 (Finance) is the example.", BOLD)
put(wt, "J3", f'=COUNTIF(H{T0}:H{T1},TRUE)&" of {len(fn_attr)}"')
name("Ex2Done", f"Attrition!$H${T0}:$H${T1}")

# ------------------------------------------------------------------ AddonMix (exercise 3)
bls = pd.read_excel(ROOT / "data/raw/bls/nat4d_M2025_dl.xlsx", dtype={"OCC_CODE": str, "NAICS": str})
ind = bls[(bls.NAICS == "334100") & (bls.O_GROUP == "detailed")].copy()
ind["emp"] = pd.to_numeric(ind.TOT_EMP, errors="coerce")
ind = ind[ind.emp.notna() & (ind.OCC_CODE != "11-1011")].sort_values("emp", ascending=False)
counts = addon[addon.soc_code != "11-1011"].soc_code.value_counts()
wm = sheet("AddonMix", [10, 44, 14, 10, 10, 8, 10, 8, 8, 10, 8, 3, 34, 14, 10])
header(wm, 1, ["SOC", "Occupation", "Industry employment", "Share", "Raw (x299)", "Floor", "Remainder", "Rank", "Final",
               "In model", "Match?"])
M0, M1 = 2, 1 + len(ind)
for r, row in enumerate(ind.itertuples(), start=M0):
    put(wm, f"A{r}", row.OCC_CODE, BLUE); put(wm, f"B{r}", row.OCC_TITLE, BLUE); put(wm, f"C{r}", float(row.emp), BLUE, "#,##0")
    put(wm, f"D{r}", f"=C{r}/SUM($C${M0}:$C${M1})", BLACK, "0.00%")
    put(wm, f"E{r}", f"=D{r}*299", BLACK, "0.000")
    put(wm, f"F{r}", f"=INT(E{r})", BLACK, "0")
    put(wm, f"G{r}", f"=E{r}-F{r}", BLACK, "0.000")
    put(wm, f"H{r}", f"=RANK(G{r},$G${M0}:$G${M1})", BLACK, "0")
    put(wm, f"I{r}", f"=F{r}+IF(H{r}<=Extra,1,0)", BLACK, "0")
    put(wm, f"J{r}", int(counts.get(row.OCC_CODE, 0)), BLUE, "0")
    put(wm, f"K{r}", f"=I{r}=J{r}")
put(wm, "M2", "Positions left after the floor", BOLD); put(wm, "N2", f"=299-SUM(F{M0}:F{M1})", BLACK, "0")
name("Extra", "AddonMix!$N$2")
sd_row = M0 + list(ind.OCC_CODE).index("15-1252")
put(wm, "M4", "Exercise 3: rebuild Software Developers (15-1252)", BOLD)
box = [("Industry employment", f"=C{sd_row}", "#,##0", GREEN, None), ("Total industry employment", f"=SUM(C{M0}:C{M1})", "#,##0", BLACK, None),
       ("Your share", None, "0.00%", BLACK, YELLOW), ("Your raw allocation (share x 299)", None, "0.000", BLACK, YELLOW),
       ("Your floor", None, "0", BLACK, YELLOW), ("Its remainder rank (given)", f"=H{sd_row}", "0", GREEN, None),
       ("Positions left after the floor (given)", "=Extra", "0", GREEN, None), ("Your final count", None, "0", BLACK, YELLOW),
       ("Count in the model", f"=J{sd_row}", "0", GREEN, None)]
for i, (label, v, fmt, font, fill) in enumerate(box, start=5):
    put(wm, f"M{i}", label); put(wm, f"N{i}", v, font, fmt, fill)
put(wm, "M14", "Matches?", BOLD); put(wm, "N14", '=IF(N12="","",N12=N13)')
name("Ex3Done", "AddonMix!$N$14")

# ------------------------------------------------------------------ Checks
wc = sheet("Checks", [70, 14])
put(wc, "A1", "Checks", TITLE)
header(wc, 3, ["Check", "Result"])
chk = [
    ("Roster has 1,537 positions (1,237 platform + 300 add-on)", f"=COUNTA(Positions!$B${P0}:$B${P1})=1537"),
    ("Platform spans add up to positions minus one", f'=SUM(Spans!$D${S0}:$D${S1})=COUNTIF(Positions!$A${P0}:$A${P1},"Platform")-1'),
    ("AddonMix allocates exactly 299 positions", f"=SUM(AddonMix!$I${M0}:$I${M1})=299"),
    ("AddonMix matches the model for every occupation", f"=COUNTIF(AddonMix!$K${M0}:$K${M1},FALSE)=0"),
    ("Scenarios A, B, C match the Python model", '=COUNTIF(PyMatch,FALSE)=0'),
    ("Platform revenue matches the Python P&L ($343.9M)", "=ABS(PnL!B10-343.91)<0.05"),
    ("Add-on revenue matches the Python P&L ($169.5M)", "=ABS(PnL!C10-169.47)<0.05"),
    ("Synergy target matches ($13.56M)", "=ABS(Target-13.558)<0.01"),
    ("Exercise 1 (Spans) rows matching", f'=COUNTIF(Ex1Done,TRUE)&" of {len(mgr)}"'),
    ("Exercise 2 (Attrition) rows matching", f'=COUNTIF(Ex2Done,TRUE)&" of {len(fn_attr)}"'),
    ("Exercise 3 (Software Developers) rebuilt", '=IF(Ex3Done=TRUE,"Done","Not yet")'),
]
for i, (label, f) in enumerate(chk, start=4):
    put(wc, f"A{i}", label); put(wc, f"B{i}", f)

# order tabs
wb._sheets = [wb[n] for n in ["README", "Summary", "Levers", "Assumptions", "PnL", "Positions", "Retention",
                              "Spans", "Attrition", "AddonMix", "Checks"]]
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True)
DEST.parent.mkdir(exist_ok=True)
wb.save(DEST)
print("wrote", DEST)
