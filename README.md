# Workforce Integration Case (work in progress)
Personal portfolio project by Gustavo Barasz. A fictional PE-backed platform company acquires a fictional add-on company; the case designs the combined organization.

**Data:** a public-domain sample HR database (hrsample, CC0) and U.S. government sources (BLS OEWS May 2025, BLS ECI, O\*NET 31.0). The add-on workforce is an outside-in estimate built from BLS industry staffing data. Financials will be illustrative assumptions. No employer, client or personal data is used. See `data/raw/SOURCES_AND_LICENSES.md`.

**Rebuild the data:** `pip install -r model/requirements.txt` then `bash model/run_all.sh`.

**How it was built:** `docs/METHOD_AND_INTERVIEW_GUIDE.md` (method) and `docs/AI_USE_LOG.md` (what AI produced and how it was checked).

This project includes information from the O\*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O\*NET® is a trademark of USDOL/ETA. This project has modified some of the information; USDOL/ETA has not approved, endorsed, or tested these modifications.
