# Validation report · Allreal Group 1 tech package

Run on 19.12.2026 in a clean Python 3.13 virtual environment installed only from `requirements.txt`.
Commands: `python run_pipeline.py --rebuild` (in 02_notebooks_and_database), then `python -m pytest tests -q` (in tech_package).

## Result

| Check | Result |
| --- | --- |
| IFC models rebuilt by `build_ifc.py` | 3 models, 10/10 checks each, zero IFC4 schema errors |
| Notebooks 01–04 top to bottom, relative paths | Pass (executed by `run_pipeline.py` with nbclient) |
| Intake gate on the two delivered drops | Both PASS with published warnings (table below) |
| Publication gate (04_quality_gate) | 10 pass, 1 published exception, 0 stops |
| SQLite integrity check and foreign-key check | ok, 0 violations |
| Data dictionary | Every column of every table documented (asserted in notebook 04) |
| Change tests (pytest, 4 tests) | 4 passed |
| Streamlit app, 6 pages × 3 roles (Streamlit AppTest) | 16 of 16 page renders without exception |
| Streamlit app in a real browser (Chrome via Playwright) | Invalid demo drop staged → 7 blocking errors shown → quarantined. Valid demo drop approved → pipeline ran → cockpit showed snapshot 2027-01-31 (vacancy 8.29 % → 4.05 %) |
| Dockerfile | **Not tested**: no Docker daemon in the build environment. The same install and build steps ran in a clean virtual environment |

## Source tables in Allreal.db

| table | rows |
| --- | --- |
| BUILDING | 3 |
| STOREY | 10 |
| UNIT | 35 |
| ROOM | 68 |
| SNAPSHOT | 2 |
| RENT_ROLL | 70 |
| PROPERTY_FINANCIALS | 3 |
| MARKET_BENCHMARK | 5 |
| RESPONSIBILITY | 3 |

## Intake decisions

| drop | snapshot_date | rows | blocking | warnings | decision |
| --- | --- | --- | --- | --- | --- |
| drop_2026-11-30 | 2026-11-30 | 35 | 0 | 2 | PASS |
| drop_2026-12-31 | 2026-12-31 | 35 | 0 | 1 | PASS |

## Publication gate

| check_id | dimension | rule | outcome | evidence |
| --- | --- | --- | --- | --- |
| Q01 | Keys | Every IfcSpace has a unique 22-character GlobalId and a unique room key | PASS | 68 rooms, 68 distinct GlobalIds |
| Q02 | Aggregation | Rentable room area = sum of unit areas (no area lost or counted twice) | PASS | rooms 7,548.0 m2 · units 7,548.0 m2 |
| Q03 | Joins | Each snapshot keeps one row per unit after the lease join | PASS | 35 units in, 35–35 rows out over 2 snapshots |
| Q04 | Joins | Every unit has a market rent for its building and use | PASS | 0 unit rows without benchmark |
| Q05 | Joins | Finance: exactly one record per building and snapshot (no cost counted twice) | PASS | 3 buildings, 2 snapshots |
| Q06 | Validity | Percentage KPIs lie between 0 and 100; rent at risk is not negative | PASS | 24 percentage values checked |
| Q07 | Consistency | Portfolio numerators and denominators equal the sum of the buildings | PASS | largest difference 0.0000 |
| Q08 | Consistency | KPI 03 does not mirror vacancy: letting vacant units without lease area cannot raise it | PASS | K03 98.04 % vs 89.90 % in the test case |
| Q09 | Lineage | Every snapshot in the data base was approved by the intake gate | PASS | snapshots ['2026-11-30', '2026-12-31'] · approved ['2026-11-30', '2026-12-31'] |
| Q10 | Completeness | Every priority-A warning has an owner and an action deadline | PASS | 12 A-items |
| Q11 | Accuracy | Let unit: lease area matches BIM area within 0.5 m2 | WARN | lease 140 m2 vs BIM 136 m2 |

## Change tests (tests/test_change_test.py)

| Test | What it proves |
| --- | --- |
| test_rebuild_is_reproducible | A rebuild from scratch gives the same KPIs (vacancy 8.29 %) and two approved snapshots |
| test_new_valid_drop_is_integrated_without_code_change | A new monthly rent roll passes the gate and changes the KPIs; no code is edited |
| test_invalid_drop_is_quarantined_and_cockpit_data_unchanged | Six seeded errors (duplicate unit, unknown unit, invalid status, end before start, negative area, implausible rent) are caught; the drop goes to quarantine with errors.csv and report.md; KPIs stay unchanged |
| test_bypassing_the_gate_stops_publication | A file copied straight into data/approved is refused by the publication gate (Q09); the last good Allreal.db stays in place |

## Known limitations

* All Ring 2 and Ring 3 data are synthetic; the impact parameters are assumptions (docs/impact_model.md).
* The Streamlit role switch demonstrates row-level access by role; it is not authentication. In operation, access is enforced by the hosting platform's login (e.g. SSO) and data is filtered server-side.
* On Streamlit Community Cloud, uploaded drops live on an ephemeral file system and disappear when the app restarts; the app then shows the delivered Allreal.db again.
