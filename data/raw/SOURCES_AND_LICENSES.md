# Data sources and licenses

Personal portfolio project. Every input is public. No employer, client or personal data is used.

| Source | What it is | License / status | Retrieved |
|---|---|---|---|
| **hrsample** R package, Harry Ahlas (github.com/harryahlas/hrsample), commit in `hrsample/SOURCE_COMMIT.txt` | Fictitious HR database for an imaginary company: positions, reporting tree, job history, salaries, reviews, skills | CC0 (public domain dedication, per the package DESCRIPTION) | Nov 27, 2026 |
| **BLS Occupational Employment and Wage Statistics (OEWS), May 2025**: national (`oesm25nat.zip`) and national industry-specific (`oesm25in4.zip`) | Employment and wages by occupation, nationally and by industry | U.S. government work, public domain. Zip checksums in `bls/SOURCE_SHA256.txt` | Nov 27, 2026 |
| **BLS Employment Cost Index**, wages and salaries, private industry, all workers (series CIU2020000000000I), via FRED (Federal Reserve Bank of St. Louis) | Wage-growth index used only for the reference pay column | U.S. government data. Values used: Q4 2018 = 134.700, Q2 2025 = 173.849 | Nov 27, 2026 |
| **SEC EDGAR 10-K filings and XBRL company facts** for 13 public companies (`sec/peer_financials_10k.csv`, one filing link per company) | Revenue, costs, operating income, D&A and employee counts for the peer benchmarks | U.S. government records, public. Retrieved through the SEC's public data API and checked against each filing's text | Nov 27, 2026 |
| **BLS Employer Costs for Employee Compensation, June 2025** | Benefits load: wages = 70.2% of private-industry compensation | U.S. government work | Nov 27, 2026 |
| **O\*NET 31.0 Database** (onetcenter.org): Essential Skills, Transferable Skills, Knowledge (added Nov 27 for step 10), Occupation Data, Job Zones, Scales and Content Model reference files | Skill importance and level ratings by occupation | CC BY 4.0 | Nov 27, 2026 |

## Required O\*NET credit (used on the site and in the README)
> This project includes information from the O\*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O\*NET® is a trademark of USDOL/ETA. This project has modified some of the information (averaging child codes and using documented proxy occupations; see `model/scripts/05_onet_skills.py`). USDOL/ETA has not approved, endorsed, or tested these modifications.

## Considered and not used
- **Huebner & Patalano, Human Resources Data Set (Kaggle).** Licensed CC BY-NC-ND 4.0 for learning or teaching. The no-derivatives term conflicts with publishing a reshaped case.
- **harryahlas/sample-hr-database** (the hrsample generator code). It has no license file, so the code is not reused or redistributed. Only the CC0 data package is used.
- **Real World Fake Data `synthetic_hr_dataset.csv`.** The manager field is not a usable hierarchy (85% of employees have no manager; spans of 1–2).
