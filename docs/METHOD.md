# Method (steps 01–10)
*Workforce Integration Case, personal portfolio project by Gustavo Barasz. How each step of the model works, the judgment calls behind it, and its limits. The website's "How it was built" page shows the same steps visually.*

---

## 1. The pipeline at a glance

```
hrsample (CC0)             BLS OEWS May 2025          O*NET 31.0 (CC BY 4.0)
     │                        │        │                     │
01 Platform snapshot          │        │                     │
     │                        │        │                     │
02 Job crosswalk → SOC codes ─┤        │                     │
     │                        │        │                     │
03 Market-anchored pay ◄──────┘        │                     │
     │                                 │                     │
     │       04 Add-on generator ◄─────┘ (NAICS 334100 mix)  │
     │                │                                      │
     └──────┬─────────┘                                      │
            05 Skill requirements per role ◄─────────────────┘
            │
            07 Peer benchmarks (SEC 10-Ks) → baseline P&L
            │
            09 Integration scenarios → 10 People side
            │
            06 Independent checks (53/53 pass), run twice = identical files
```

Run everything with `bash model/run_all.sh`. Every number below comes from these scripts.

---

## 2. Step by step

### Step 01: Platform snapshot (`01_platform_snapshot.py`)
**What:** one row per **position** on Dec 31, 2018 (the last date in the data, treated as "deal close"). Each row has its function, sub-department, job, layer, span of control, occupant, tenure, last performance score and skills held. Also calendar-2018 attrition.

**Why positions, not people:** org design works on the structure. A vacancy is still a funded seat. Counting people would hide the 32 vacancies.

**Key numbers:**
- 1,237 positions (1,205 filled, 32 vacant).
- Layers: 1 CEO → 9 function heads → 42 department leaders → 157 regional leaders → 1,028 individual contributors (ICs).
- 209 managers; manager-to-IC ratio 1:4.9; median span 5 (range 2–19); 84 managers have 3 or fewer direct reports.
- **Department-leader layer:** median span 3, and their reports are themselves managers. *This is a hypothesis to test, not a finding yet.*
- 2018 attrition: 13.8% overall; Compliance 22%, Strategy 22%, Analysts 19%.

**How each metric is calculated:**
- *Layer* = 1 + the number of steps up the reporting chain to the CEO.
- *Span* = the number of positions whose parent is this position.
- *Attrition rate* = terminations in 2018 ÷ the average of headcount on Jan 1 and Dec 31.

**Data-quality flags (kept visible):**
- 76 "Product Managers" sit in HR, Finance, Compliance, Operations and Strategy.
- 102 employees' start dates equal the data's first day (1999), so their tenure is understated.

### Step 02: Job crosswalk (`02_platform_crosswalk.py`)
**What:** each company job × function → a U.S. **SOC 2018** occupation code, plus a level, a combined job family, a confidence rating and a one-line rationale. 62 combinations cover all 1,237 positions.

**Why:** company titles mean nothing to outside data. The SOC code is the key that unlocks market pay (BLS) and skills (O\*NET), and it lets the two companies be compared role by role. The combined job families are the start of the **combined job architecture**.

**Rules:**
- Leaders take the management code for their function (Finance → 11-3031 Financial Managers). Their *level* comes from the org chart.
- Analysts take the analyst code for their function (Finance → Financial and Investment Analysts; Technology → Computer Systems Analysts).
- **A manager is anyone with direct reports.** A SOC title containing "Manager" doesn't make someone a people manager.

**Confidence:** 583 positions high, 562 medium (mainly 449 salespeople, where another code was also defensible), 92 low (product managers and the 4 legal analysts).

### Step 03: Market-anchored pay (`03_platform_reprice.py`)
**What happened, in order:**
1. **First pass:** I inflated 2018 pay to 2025 using the BLS Employment Cost Index (wages and salaries, private industry): 134.7 in Q4 2018 to 173.849 in Q2 2025, a factor of 1.29.
2. **That exposed two problems:**
   - Department leaders came to about $880K, 5–8 times the BLS market, and leaders took 38% of payroll. Any delayering scenario would show fake savings.
   - 179 filled positions (15%) had no salary at all, mostly 2017–2018 hires the sample never generated pay for.
3. **Final method:** price every position at BLS May 2025 wages for its occupation in **NAICS 541500, Computer Systems Design and Related Services** (the platform's industry). The sample only supplies *relative* pay within the same job.
   - Seniority picks the percentile: professionals and team leaders at the **median**, department leaders at the **75th**, function heads and the CEO at the **90th**.
   - Relative pay = the employee's salary ÷ the job's median salary, **winsorized** at the 5th and 95th percentiles (0.82–1.63). Missing values = 1.00.
   - Modeled pay = market point × relative pay. Vacancies are budgeted at the market point.

**Result:**
- $162.6M base payroll for filled positions; $166.4M including vacancies.
- Leadership share 26% (vs. 38% in the raw sample).
- The ECI-inflated figures stay in a reference column.

### Step 04: Add-on outside-in baseline (`04_addon_generator.py`)
**What:** 300 positions built from the **real occupation mix** of NAICS 334100, Computer and Peripheral Equipment Manufacturing (BLS May 2025). Fully deterministic: no random numbers.

**Why:** before close, buyers usually don't get the target's HRIS data. Building an outside-in estimate from benchmarks, then replacing it with real data on Day 1, mirrors real diligence. It's also license-clean.

**Rules:**
- **R1** 300 positions.
- **R2** Occupations follow the industry mix. One CEO is reserved, and 299 positions are allocated with the **largest-remainder method**: round everything down, then give the leftover seats to the occupations with the biggest fractions, so the total is exactly 299.
- **R3** Function by SOC code.
- **R4** The function head is the occupation that *by definition* leads that function (General and Operations Managers for Operations, Financial Managers for Finance, and so on).
- **R5** Each IC goes to the least-loaded eligible team leader in their function.
- **R6** A manager-titled role with no reports is a senior IC (13 cases).
- **R7** Pay is the BLS industry wage at the same percentiles as the platform.

**Key numbers:**
- 80 occupations.
- Operations 105, Technology 87, Engineering 44, Sales 31, Marketing 13, Finance 11, HR 6, Legal & Compliance 2, CEO 1.
- 38 managers; $37.2M base payroll.

**The rule to remember:** because R4–R5 are *our* rules, **the add-on's spans and layers are never presented as findings.** What *is* real is its occupation mix and wages.

### Step 05: Skill requirements (`05_onet_skills.py`)
**What:** for all 81 occupations across both companies, O\*NET 31.0 gives **35 skills**: 10 Essential (critical thinking, active listening…) and 25 Transferable (negotiation, programming, quality control…). Each has an **importance** rating (1–5) and a **level** rating (0–7).

**Coverage method:**
- 69 occupations match an O\*NET code directly.
- 5 "All Other" codes have no ratings of their own, so they use the average of their rated sub-codes.
- 7 use a documented proxy:
  - 2 are exact, because SOC 2018 merged older codes that O\*NET still rates (assemblers; material-moving supervisors).
  - The other 5 are nearest-match proxies with confidence ratings.

**Early signal (headcount-weighted importance):**
- The add-on needs much more *troubleshooting* (+0.75), *operations monitoring* (+0.56), *quality control* (+0.52) and *equipment maintenance and repair* (+0.46).
- The platform leans on *persuasion* (+0.78) and *negotiation* (+0.73).

In plain terms: the buyer is a selling-and-advising organization; the add-on is a building-and-fixing one. The combined company needs both, which argues for *protecting* the add-on's technical capability rather than treating it as overlap.

### Step 07: Peer benchmarks and baseline P&L (`07_peer_benchmarks_pnl.py`)
Shown on the website's "How it was built" page, steps 6–8: five public peers per company from SEC 10-Ks, normalized to core operating income, median ratios applied to our headcounts, and people cost loaded with the BLS benefits rate. Result: platform $343.9M revenue / $73.3M EBITDA; add-on $169.5M revenue / roughly break-even.

### Step 06: Checks (`06_checks.py`)
**53 of 53 checks pass** (23 on the data, 7 on the peers and P&L, 19 on the integration scenarios, 4 on the people side), plus 39 modeler checks, and two full runs produce byte-identical files. The data checks cover:
- Exactly one top position.
- Every manager exists, and there are no reporting loops.
- Spans recounted a second way.
- Spans sum to positions minus one.
- Layer counts match.
- Pay recomputes.
- The add-on mix is within 1 position of BLS shares.
- The crosswalk covers everything.
- All 35 skills are present for every occupation.

The scenario checks recompute each scenario's savings from its list of positions, confirm that no position is counted twice and no protected role is removed, and test one-time costs (Deloitte 0.5x–1.5x), retention (WTW under 2% of price), B within 10% of target, and B's spans (6–9).

---

### Step 09: Duplication map and integration scenarios (`09_integration_scenarios.py`)
**The question:** how much of the $13.6M synergy target can the combined workforce deliver, at what one-time cost, and without cutting what the fund bought?

**What it does, in order:**
1. **Duplication map.** Every add-on position gets a role group. **187 of 300 are protected capability** (hardware engineering, factory, supply chain, field service, software developers, the Operations and Engineering heads). The other 113 do work the platform already does: business support 29, sales coverage 27, IT infrastructure and support 19, back office 17, marketing and customer service 15, leadership 6.
2. **Seven levers, each with settings** (Off / Light / Medium / Full). A setting is a **named list of positions**, chosen by role and then by lowest position ID, never a percentage. Six levers act on the add-on; one acts on the platform: merging the department leaders who each manage only 3 regional leaders.
3. **Scenarios are combinations of settings:**
   - **A. Share the back office:** 17 roles, $2.9M, 21% of target.
   - **B. Integrate functions, fix the narrow layer:** 62 roles (43 add-on, 19 platform), **$14.0M, 103% of target**, one-time $12.7M, payback 1.6 years.
   - **C. Full integration:** 103 roles, $24.2M, 179% of target, but it removes 23% of the add-on, 4 sales roles and the add-on CEO.
4. **Savings** = base pay × 1.4245 benefits load, **filled positions only**. A vacant seat saves nothing against a baseline that never paid for it.
5. **One-time costs**, each sourced:
   - Severance: 1 week per year of service for professionals, 2 weeks for managers; 4-week floor, 26-week cap. Add-on tenure is the BLS manufacturing median, 4.9 years.
   - Benefits continuation: 3 months.
   - Retention awards: 40% of base (WTW).
   - Systems, program office and advisors: assumed at 0.5× run-rate savings, then tested against Deloitte's 0.5–1.5× range for the total.
6. **Ramp:** 40% / 80% / 100% over three years (BCG: average 2.8 years to full run rate). Payback uses the ramp.

**Design decision:** merge department leaders **in pairs**. Kept leaders run 6–9 regional leaders (McKinsey's coach and supervisor ranges), and function heads keep 2–3 directs. Rejected options:
- Removing the whole layer: $19.9M, with function heads at 12–18 directs.
- Pairs plus folding Compliance into Legal and Strategy into Finance: $14.9M, kept as a later option.

**Recommendation: B.** It hits the target without touching anything the fund paid for, and it fixes the narrow layer from step 01. C cuts sellers the cross-sell plan needs, and that's how synergies leak back out as attrition and lost revenue.

**The scenario modeler (on the case page).** Visitors start from A, B or C and change any of the seven levers or the number of retention awards. The page recomputes savings, one-time cost, payback, spans and HR staffing from the same role lists the Python model uses. It doesn't estimate anything new: every setting is a precomputed list of named roles. A test (`site/scripts/test-modeler.ts`, run by `run_all.sh`) confirms the browser reproduces A, B and C exactly, 39 of 39 values. Risk flags appear when a mix cuts sellers or the CEO, removes more than 20% of the add-on, misses the target by more than 10%, or overshoots it by more than 50%.

**Found and parked:** after B, the combined company still has 4.4 HR staff per 100 employees, against SHRM's 2025 median of 1.98. That proves the platform can absorb the add-on's HR work. It's also a separate opportunity, left out of the deal case on purpose to keep the case focused and free of outliers.

---

### Step 10: The people side of scenario B (`10_people_side.py`)
**The question:** what does B ask of people, and what do they need to learn?

- **Change impact map.** Every filled position falls into one of 10 groups by what B does to it. Each group is rated Low, Medium or High on work, skills, manager and job security, using written rules. Three groups carry most of the change:
  - 43 add-on people kept in consolidated areas (new manager)
  - 17 department leaders who take on merged teams
  - 55 regional leaders with a new manager
- **Skills, the surprise.** Most add-on roles in the consolidated areas share an occupation with the platform, so O\*NET shows no skill gap: an accountant is an accountant. The gap is *knowledge*, measured with O\*NET Knowledge and weighted by headcount. The add-on's jobs need more physics, mechanical, and engineering and technology. The platform's need more sales and marketing, and customer service. So it's a knowledge handover in both directions, and the teachers are the specialists B keeps on purpose.
- **Learning design.** Three tracks, each with six parts:
  - what good looks like
  - the core practice
  - a 5-minute daily drill
  - a safe-to-fail pilot with its disproving result written in advance
  - spaced recall on days 1, 3, 7 and 21
  - what to watch for

  Tracked on Kirkpatrick's four levels.
- **Layer test (Jaques).** A layer earns its place only if it adds a distinct level of work, measured by time span. What the data shows: all 36 department leaders have exactly 3 reports, all managers. That points toward compression but doesn't prove it. In this sample dataset the regularity is partly how the data was generated; with a real client, the same test applies to real reporting lines. The interview question that decides it: "What is the longest piece of work you're accountable for?" Plus a Finance pilot for one quarter.
- **Flag found:** the platform roster has no help-desk occupation. B's IT consolidation depends on an interview answer. If no one takes those calls, keep the help desk (−$0.6M).

### Deliverables built on top of the model
- **Website** (hr-portfolio-gustavo-barasz.vercel.app):
  - The case, with the scenario modeler, the people side and the layer test
  - The playbook, plus the 30-interview guide
  - How it was built
  - The deck
  - About, including how I work with AI
- **Excel model** (`excel/Workforce_Integration_Model.xlsx`, built by `model/excel/build_workbook.py`): live formulas over the 1,537 positions. Lever settings drive every scenario. A Custom column has drop-downs, and the Summary checks itself against the Python model.
- **Deck** (`deck/Where_the_13.6M_comes_from.pptx`, built by `deck/build_deck.js` from the site's data): 12 slides, answer first, with speaker notes.

---

## 3. Judgment calls and limitations

| Decision | Alternative | Why this choice | Effect if wrong |
|---|---|---|---|
| Snapshot = Dec 31, 2018, re-dated to 2026 | Use the 2018 dates as they are | Case realism; disclosed | None on structure; pay handled separately |
| Market-anchored pay | ECI-inflated sample pay | Sample leader pay 5–8× market; 15% missing | Pay level shifts; sensitivity in the model |
| Level → percentile (50/75/90) | Salary bands or a comp survey | Transparent, simple | Leader cost ±; tested in the model |
| Salespeople = 41-4011 | 41-3091 | The platform sells technology solutions | Sales market wage moves |
| Product managers outside Sales/Marketing/Technology = 13-1199 | Leave them as product managers | Flagged data-quality issue | 76 positions' pay and skills |
| Add-on built from the BLS mix | Huebner dataset | License (no derivatives); realistic diligence practice | Add-on internal structure is assumption-based |
| O\*NET proxies for 7 codes | Drop those roles | Keeps all 300 add-on positions | Minor skill-profile changes |

**Limitations to state plainly:**
- Both companies are fictional.
- Add-on spans and layers are rule-based.
- People cost = base pay × the BLS private-industry benefits load (not industry-specific).
- Skills are occupation requirements plus the platform's certification records, not assessed proficiency.
- Tenure is truncated at 1999.

---

## 4. Glossary
- **Span of control:** a manager's number of direct reports.
- **Layer:** a level in the reporting chain (CEO = layer 1).
- **Delayering:** removing a management layer so decisions pass through fewer hands.
- **Job architecture:** the common framework of job families, levels and roles across an organization; in an integration, the map that lines two companies' jobs up.
- **SOC:** the U.S. Standard Occupational Classification. Every occupation has a code (e.g., 15-1252 Software Developers).
- **NAICS:** the North American Industry Classification System. Every industry has a code (e.g., 334100 Computer and Peripheral Equipment Manufacturing).
- **OEWS:** the BLS Occupational Employment and Wage Statistics: employment and wage percentiles by occupation, nationally and by industry.
- **ECI:** the BLS Employment Cost Index, which tracks wage growth over time.
- **O\*NET:** the Department of Labor's occupation database: skills, knowledge and tasks by occupation.
- **Percentile:** the 75th percentile wage means 75% of workers earn less.
- **Winsorize:** cap extreme values at a chosen percentile instead of deleting them.
- **Largest-remainder method:** rounding that keeps a total exact by giving leftover units to the biggest fractions.
- **Outside-in baseline:** an estimate of a company built from external benchmarks before internal data are available.
