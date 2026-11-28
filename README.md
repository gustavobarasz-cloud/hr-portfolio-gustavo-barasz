# Where the $13.6M comes from: a workforce integration case
Personal portfolio project by Gustavo Barasz. A fictional private equity fund (Nebuchadnezzar Equity Partners) buys a fictional hardware maker (Tank & Dozer Devices) to bolt onto its software platform (Switch & Apoc Software). The case designs the combined organization: which roles overlap, three integration scenarios against a $13.6M synergy target, and the people side of the recommended one.

**Live site:** https://hr-portfolio-gustavo-barasz.vercel.app

| What | Where |
|---|---|
| The case, with the scenario modeler | `/case/` on the site |
| The method as a reusable five-phase playbook, plus the interview guide | `/playbook/` |
| How every number was built, step by step | `/method/` |
| Executive deck (12 slides) | `deck/Where_the_13.6M_comes_from.pptx`, `/deck/` |
| Excel model with live formulas and independent checks | `excel/Workforce_Integration_Model.xlsx` |
| How each step works, judgment calls and limits | `docs/METHOD.md` |
| What AI produced and how it was checked | `docs/AI_USE_LOG.md` |

**Data:** a public-domain sample HR database (hrsample, CC0), U.S. government sources (BLS OEWS May 2025, BLS ECI and ECEC, BLS Employee Tenure, O\*NET 31.0), and public peers' SEC 10-K filings. The add-on workforce is an outside-in estimate built from BLS industry staffing data. Every assumption is labeled with its source. No employer, client or personal data is used. See `data/raw/SOURCES_AND_LICENSES.md`.

**Rebuild everything:**
```bash
pip install -r model/requirements.txt
bash model/run_all.sh                      # data pipeline, 53 checks, website data, modeler test
python3 model/excel/build_workbook.py      # Excel model
node deck/build_deck.js                    # deck (needs pptxgenjs; set PPTX_SKILL_DIR for the theme helper)
cd site && npm install && npm run build    # static site
```

This project includes information from the O\*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O\*NET® is a trademark of USDOL/ETA. This project has modified some of the information; USDOL/ETA has not approved, endorsed, or tested these modifications.
