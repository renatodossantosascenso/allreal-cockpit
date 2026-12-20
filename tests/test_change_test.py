"""The change test from the briefing, made executable (pytest).

Each test runs the real pipeline on a temporary copy of the tech package, so the delivered files are never touched.
Run from the tech_package folder:  python -m pytest tests -q
"""
import hashlib, shutil, sqlite3, sys
from pathlib import Path
import pandas as pd
import pytest

TP = Path(__file__).resolve().parents[1]


@pytest.fixture()
def pkg(tmp_path):
    dst = tmp_path / "tech_package"
    shutil.copytree(TP, dst, ignore=shutil.ignore_patterns(".pytest_cache", "__pycache__", "*.tmp.db"))
    sys.path.insert(0, str(dst / "02_notebooks_and_database"))
    for m in ["run_pipeline", "intake"]:
        sys.modules.pop(m, None)
    import run_pipeline
    run_pipeline.run(rebuild=True, cockpit=False, log=lambda *_: None)
    yield dst
    sys.path.pop(0)


def db(pkg):
    return pkg / "02_notebooks_and_database" / "Allreal.db"


def kpi(pkg, kpi_id, scope="Portfolio"):
    with sqlite3.connect(db(pkg)) as con:
        return con.execute("SELECT value FROM kpi_results WHERE kpi_id=? AND scope=?", (kpi_id, scope)).fetchone()[0]


def drop_in(pkg, name):
    base = pkg / "02_notebooks_and_database" / "data"
    shutil.copytree(base / "demo_drops" / name, base / "incoming" / name)


def rerun(pkg):
    import run_pipeline
    return run_pipeline.run(cockpit=False, log=lambda *_: None)


def test_rebuild_is_reproducible(pkg):
    assert round(kpi(pkg, "K01"), 2) == 8.29
    with sqlite3.connect(db(pkg)) as con:
        assert con.execute("SELECT COUNT(*) FROM SNAPSHOT").fetchone()[0] == 2


def test_new_valid_drop_is_integrated_without_code_change(pkg):
    drop_in(pkg, "drop_2027-01-31_valid")
    (d,) = rerun(pkg)
    assert d["decision"] == "PASS"
    assert kpi(pkg, "K01", "ALL-003") == 0.0          # the Geneva office is let in this drop
    assert kpi(pkg, "K01") < 8.29


def test_invalid_drop_is_quarantined_and_cockpit_data_unchanged(pkg):
    k_before = kpi(pkg, "K01")
    drop_in(pkg, "drop_2027-01-31_invalid")
    (d,) = rerun(pkg)
    assert d["decision"] == "QUARANTINE" and d["blocking"] >= 6
    q = pkg / "02_notebooks_and_database" / "data" / "quarantine" / "drop_2027-01-31_invalid"
    errors = pd.read_csv(q / "errors.csv")
    assert {"I04", "I05", "I07", "I11", "I12", "I13"} <= set(errors.rule_id)
    assert (q / "report.md").exists()
    assert kpi(pkg, "K01") == k_before                # same KPIs: nothing from the bad drop got in
    with sqlite3.connect(db(pkg)) as con:
        assert con.execute("SELECT COUNT(*) FROM SNAPSHOT").fetchone()[0] == 2


def test_bypassing_the_gate_stops_publication(pkg):
    """Someone copies a file straight into approved/: the publication gate refuses and keeps the last good data base."""
    before = hashlib.sha256(db(pkg).read_bytes()).hexdigest()
    base = pkg / "02_notebooks_and_database" / "data"
    rogue = base / "approved" / "2027-02-28"
    rogue.mkdir()
    rr = pd.read_csv(base / "approved" / "2026-12-31" / "rent_roll.csv")
    rr["snapshot_date"] = "2027-02-28"; rr["record_id"] = rr.record_id.str.replace("2026-12-31", "2027-02-28")
    rr.to_csv(rogue / "rent_roll.csv", index=False)
    with pytest.raises(Exception):
        rerun(pkg)
    assert hashlib.sha256(db(pkg).read_bytes()).hexdigest() == before
