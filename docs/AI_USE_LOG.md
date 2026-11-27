# AI-use log
*Built with Claude (Anthropic). This log records what the AI produced, how it was checked, and what was corrected. "Gus check" entries are added only when Gus has done the check himself.*

| # | Date | Step | What AI produced | How it was checked | What was corrected |
|---|---|---|---|---|---|
| 1 | Nov 27 | Data sourcing | Screened 4 public HR datasets for a usable reporting tree and license | Profiled each file (manager field, spans); read each license page | Rejected Huebner (CC BY-NC-ND) and the RWFD synthetic file (no usable hierarchy). Switched the add-on to a BLS-based baseline. Found the hrsample generator has no license, so it isn't reused |
| 2 | Nov 27 | 01 Snapshot | Script building the position-level snapshot, layers, spans and attrition | Automated: spans recounted a second way, layer totals, tree integrity (06_checks) | — |
| 3 | Nov 27 | 02 Crosswalk | 62 job × function → SOC mappings with confidence ratings | Every code validated against the BLS May 2025 and O\*NET 31.0 files | Product managers in non-commercial functions flagged and coded separately |
| 4 | Nov 27 | 03 Pay | First pass: ECI-inflated sample pay | Compared to BLS medians by occupation | **Changed method:** sample leader pay was 5–8× market and 15% of salaries were missing, so moved to market-anchored pay with relative pay winsorized |
| 5 | Nov 27 | 03 Pay | Code comment claiming BLS top-codes wages at $239,200 | Checked the May 2025 files for '#' values | None present in this release; comment corrected |
| 6 | Nov 27 | 04 Add-on | Generator rules R1–R7 | Mix within 1 position of BLS shares; tree checks | Function head rule changed from "highest wage" (which made "Managers, All Other" head Operations) to the defined lead occupation. Fixed a flag that wrongly marked function heads as reporting outside their function |
| 7 | Nov 27 | 05 Skills | O\*NET join | Coverage check: all 81 occupations × 35 skills | 7 unrated BLS codes given documented proxies instead of being dropped |
| — | Sat | Gus check | — | *Gus rebuilds spans, Compliance attrition and one add-on count in Excel* | *to record* |
