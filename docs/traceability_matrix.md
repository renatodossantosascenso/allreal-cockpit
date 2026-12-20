# Requirement traceability matrix

Source of every requirement: Group Project Briefing Update 9 Dec 2026 (B) and Session 6 intro (S6). "Deck" pages
refer to the final complete deck and are filled in once the deck is updated.

| # | Requirement | Source | Where it is met | Evidence |
| --- | --- | --- | --- | --- |
| S1 | WHY, owner goals, field, stakeholders | B p. 1 | Deck S1 | 13 Dec deck pp. 2–4, 9 (+ ESG line to add) |
| S2 | 2–3 steering goals with target and date | B p. 1 | Deck S2; `kpi_definitions` | K01, K02, K03 targets for 31.12.2028 |
| S3 | Decisions, question per goal, who and when | B p. 1 | Deck S3; `kpi_definitions.question/decider/rhythm` | KPI_specification.md |
| S4 | One KPI per goal, overarching KPI, tree to data points, rings, made-of, question/formula/data/decision | B p. 1 | KPI_specification.md; notebook 03 | K00 = K00A + K00B, checked in notebook 03; gate Q07, Q08 |
| S5 | Role and one number, LCDM step/phase, rhythm, system map, make or buy | B p. 1 | Deck S5 | Asset manager · rent at risk 24 m · monthly close |
| S6 | Maturity 0–4, impact, roadmap, outlook | B p. 1 | Deck S6; impact_model.md | Attributable CHF 0.6–3.1m/yr |
| T1 | IFC with IfcSpaces via sketch + prompt → script; ERD with keys; second source; sources documented | B p. 2 | `01_ifc_model_and_ERD/`; README "Sources" | build_ifc.py (prompt in docstring), ERD_Allreal.pdf from schema |
| T2 | ifcopenshell, one row per room, GlobalId travels along | B p. 2 | 01_extraction.ipynb | 68 rooms, 68 GlobalIds; ROOM.ifc_global_id UNIQUE |
| T3 | pandas, key, row count unchanged and no empty values after each merge, KPIs per tree formula | B p. 2 | 02_processing, 03_curated | `validate=` on every merge, row-count and not-null asserts; gate Q03, Q04 |
| T4 | Check rules pass/fail with explanation; DB generated, no manual edits; curated, KPIs, checks, dictionary | B p. 2 | intake.py (19 rules), 04_quality_gate (11 rules), Allreal.db, data.xlsx | validation_report.md |
| T5a | Overview then drill-down; reads only from DB; message titles; formula and source per KPI | B p. 2 | 04_app; 03_cockpit HTML | Portfolio → building → unit; "Formula and source" on every KPI tile |
| T5b | UX and 5-second test | B p. 2 | Test kit in docs; deck | **Open: test to be run by the team** |
| T5c | Six layers: connect, model, visual, interact, share & secure, operate | B p. 2 | Deck; app | Role switch with row filter, data administration, staleness warning |
| T5d | Change test: data drop, new columns, new KPI, new user group | B p. 2 | tests/test_change_test.py; deck | 4 tests pass; new KPI = one row in kpi_definitions + formula in notebook 03 |
| T5e | User roles and access | B p. 2 | 04_app/common.py ROLES | Asset managers see own buildings; only data steward sees administration |
| T5f | Path: notebook → script → container → scripting engine | B p. 2 | run_pipeline.py, ops/Dockerfile, ops/pipeline_schedule.yml | Dockerfile not run (no daemon) |
| T5g | Accessible for Alar and Michal | B p. 2 | Live URL + offline HTML | URL pending deployment |
| HW | HW1 C and HW2 C transferred to own case | B p. 2 | 01_extraction (rooms, area, storey elevations), 02_processing (area schedule, HNF share, dq findings) | Notebook outputs |
| R | Reflection A and B | B p. 2 | Deck | Team input needed for post-16-Dec contributions |
| F1 | Complete deck, presentation deck, tech package | B p. 3 | Submission folder | submission_checklist.md |
| F2 | Online parts as links with snapshots | B p. 3 | Deck; app_snapshots/ | 12 screenshots |
| F3 | Slide "What we changed after 16 December" | S6 p. 5 | what_changed_after_16_december.md → deck | Draft ready |
