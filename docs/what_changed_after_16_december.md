# What we changed after 16 December

Draft content for the mandatory slide. Left: what changed. Right: where to find it.

| # | Change | Why | Where |
| --- | --- | --- | --- |
| 1 | **Staging layer and intake gate.** New data lands in `data/incoming/`, is checked by 19 rules (schema, completeness, validity, duplicates, keys, consistency, plausibility) and is either approved as a dated snapshot or quarantined with an error report | Feedback on how new data is integrated and checked before integration; the briefing's change test | `intake.py`; data/approved, data/quarantine; deck T4 |
| 2 | **Streamlit cockpit with a data administration page**: upload, preview, check, approve or reject, publish. The HTML file stays as an offline snapshot | A static file could not show the operate and share & secure layers (our own deck, p. 38) | `04_app/`; live URL; deck T5 |
| 3 | **Earlier identification of vacancy.** Lease ends and notices in the rent roll; early-warning list with priority, rent at risk, owner and action deadline | Management question 01 asks for the next 24 months; the old data had no lease ending before 2029 | Early warning page; table `early_warning`; deck S3, T5 |
| 4 | **Overarching KPI** rent at risk within 24 months = vacant rent potential + expiring rent, now at the top of one KPI tree | The overarching KPI appeared only in Homework 5 and in no tree | KPI_specification.md; deck S4 |
| 5 | **KPI 03 redefined** as reconciled let area ÷ let area, so it no longer mirrors vacancy | Announced on 16 Dec (our break-off) and now implemented and tested (gate rule Q08) | Notebook 03; deck S4, reflection |
| 6 | **Pipeline survives new data.** Removed checks that tested pilot constants (15 rooms, CHF 482,500, KPI = 8.33 %); portfolio KPIs are sums over all buildings, not the first building | A new rent roll broke notebook 03 in the 13 Dec version | Notebooks 01–04; tests/ |
| 7 | **Three buildings instead of one**, units of one to three rooms, market rent per use | A one-row portfolio level showed nothing an overview should; one rent for retail and office overstated office rent | ifc/; generate_source_drops.py |
| 8 | **Impact split into value at stake, addressable and attributable**: CHF 0.6–3.1m per year, base CHF 1.7m, instead of "CHF 0.67m per month"; the untraceable CHF 8.0m value at stake is replaced by about CHF 7.2m from public figures (rent CHF 204.0m × 3.4 % ÷ 96.6 %) | The old figure assumed all vacant rent is let a month earlier because of the cockpit | impact_model.md; deck S6 |
| 9 | **Path to operation made concrete**: one script, a Dockerfile, a monthly schedule, executable change tests | Briefing: notebook → script → container → scripting engine | run_pipeline.py, ops/, tests/ |
| 10 | 5-second test run with N people (to be filled in) | Was "pending" on 13 Dec | Deck T5 |
