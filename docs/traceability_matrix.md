# Requirement traceability matrix

Source of every requirement: Group Project Briefing Update 9 Dec 2026 (B) and Session 6 intro (S6). "Deck" pages
refer to the final complete deck (48 pages), state 21.12.2026.

| # | Requirement | Source | Where it is met | Evidence |
| --- | --- | --- | --- | --- |
| S1 | WHY, owner goals, field, stakeholders | B p. 1 | Deck pp. 5–9 | Company, portfolio, stakeholders, data today, WHY |
| S2 | 2–3 steering goals with target and date | B p. 1 | Deck p. 13; `kpi_definitions` | K01, K02, K03 targets for 31.12.2028 |
| S3 | Decisions, question per goal, who and when | B p. 1 | Deck pp. 11–12, 14; `kpi_definitions.question/decider/rhythm` | KPI_specification.md |
| S4 | One KPI per goal, overarching KPI, tree to data points, rings, made-of, question/formula/data/decision | B p. 1 | Deck pp. 15–18; KPI_specification.md; notebook 03 | K00 = K00A + K00B, checked in notebook 03; gate Q07, Q08 |
| S5 | Role and one number, LCDM step/phase, rhythm, system map, make or buy | B p. 1 | Deck pp. 19–22 | Asset manager · rent at risk 24 m · monthly close |
| S6 | Maturity 0–4, impact, roadmap, outlook | B p. 1 | Deck pp. 21, 23–25; impact_model.md | Attributable CHF 0.6–3.1m/yr |
| T1 | IFC with IfcSpaces via sketch + prompt → script; ERD with keys; second source; sources documented | B p. 2 | Deck pp. 28, 30, 31; `01_ifc_model_and_ERD/`; README "Sources" | build_ifc.py (prompt in docstring), ERD_Allreal.pdf from schema |
| T2 | ifcopenshell, one row per room, GlobalId travels along | B p. 2 | Deck p. 29; 01_extraction.ipynb | 68 rooms, 68 GlobalIds; ROOM.ifc_global_id UNIQUE |
| T3 | pandas, key, row count unchanged and no empty values after each merge, KPIs per tree formula | B p. 2 | Deck p. 27; 02_processing, 03_curated | `validate=` on every merge, row-count and not-null asserts; gate Q03, Q04 |
| T4 | Check rules pass/fail with explanation; DB generated, no manual edits; curated, KPIs, checks, dictionary | B p. 2 | Deck pp. 32, 34; intake.py (19 rules), 04_quality_gate (11 rules), Allreal.db, data.xlsx | validation_report.md |
| T5a | Overview then drill-down; reads only from DB; message titles; formula and source per KPI | B p. 2 | Deck pp. 35–37; 04_app; 03_cockpit HTML | Portfolio → building → unit; "Formula and source" on every KPI tile |
| T5b | UX and 5-second test | B p. 2 | Deck p. 35; five_second_test.md | 4 testers: topic 4/4, key number 2/4 (+2 partly), targets 0/4; four fixes live; re-test with ≥5 is a next step |
| T5c | Six layers: connect, model, visual, interact, share & secure, operate | B p. 2 | Deck p. 39; app | Role switch with row filter, data administration, staleness warning |
| T5d | Change test: data drop, new columns, new KPI, new user group | B p. 2 | Deck pp. 33, 40; tests/test_change_test.py | 4 tests pass; new KPI = one row in kpi_definitions + formula in notebook 03 |
| T5e | User roles and access | B p. 2 | Deck p. 38; 04_app/common.py ROLES | Asset managers see own buildings; only data steward sees administration |
| T5f | Path: notebook → script → container → scripting engine | B p. 2 | Deck p. 41; run_pipeline.py, ops/Dockerfile, ops/pipeline_schedule.yml | Dockerfile not run (no daemon) |
| T5g | Accessible for Alar and Michal | B p. 2 | Deck p. 48; live URL + offline HTML | https://allreal-hsg-group1.streamlit.app, checked live 21.12.2026 |
| HW | HW1 C and HW2 C transferred to own case | B p. 2 | Deck p. 29; 01_extraction (rooms, area, storey elevations), 02_processing (area schedule, HNF share, dq findings) | Notebook outputs |
| R | Reflection A and B | B p. 2 | Deck pp. 43–46 | Post-16-Dec work credited as it happened |
| F1 | Complete deck, presentation deck, tech package | B p. 3 | Submission folder | submission_checklist.md |
| F2 | Online parts as links with snapshots | B p. 3 | Deck p. 48; app_snapshots/ | 12 screenshots from the live app |
| F3 | Slide "What we changed after 16 December" | S6 p. 5 | Deck p. 3; Pres. slide 2; what_changed_after_16_december.md | Done |
