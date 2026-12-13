# AGENTS.md - instructions for Codex and other coding agents

## Rules (always)
- Work ONLY in this repository. Never touch private repos (mib-finance, mib-tax) or any employer material.
- Public, free data only. No API keys or secrets. Add timeouts and retries to every network call (the World Bank API sometimes times out).
- Every number in outputs must come from fetched data. No numbers from memory.
- Open a pull request for each task. Do not merge. A human/Claude reviews numbers first.
- Add tests (pytest) using recorded/mocked API responses. Keep files small.

## Tasks (do in order, one PR each)
1. **Scheduled refresh.** Add `.github/workflows/refresh.yml`: runs weekly (cron) and on manual dispatch; for every country code in `countries.txt` runs `fetch.py` and `analyze.py`; if data changed, opens a PR with the diff. (World Bank data updates a few times a year, so weekly is enough.)
2. **Countries list.** Add `countries.txt` (start: PAK BGD IND LKA EGY NGA KEN GHA ZMB IDN VNM). Make scripts accept many countries.
3. **More poverty data.** Add World Bank PIP API (pip.worldbank.org/api, poverty at $3.00/day and national lines), UN SDG API (SDG 1 indicators), and the UNDP/OPHI MPI tables. Keep each source in its own module and cite it in outputs.
4. **Other SDGs.** Add `sdgs.yaml` mapping each SDG to its World Bank/UN indicator codes. Start with SDG 1 (poverty), then SDG 2 (hunger), 3 (health), 4 (education), 8 (jobs). One SDG per PR.
5. **Per-country report.** `python report.py PAK` writes `reports/PAK.md` from data only (trend table, latest values, peer comparison, data gaps, source URLs).
6. **Dashboard (optional).** A static GitHub Pages page with charts per country.

Related repo for the loans question: github.com/drimranbhatti/foreign-loans-poverty (kept separate on purpose).
