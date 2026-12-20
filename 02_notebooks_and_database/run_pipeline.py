"""Run the whole pipeline as one script: the step from notebook to script (path to operation).

Order
  1  01_extraction.ipynb      IFC models -> rooms, units (the master of all keys)
  2  intake.py                every drop in data/incoming/ -> approved snapshot or quarantine
  3  02_processing.ipynb      approved snapshots only -> typed, keyed tables
  4  03_curated.ipynb         unit facts, KPIs per building and portfolio, early-warning list
  5  04_quality_gate.ipynb    publication gate -> Allreal.db (atomic swap) and data.xlsx
  6  ../01_ifc_model_and_ERD/build_erd.py   ERD drawn from the published schema
  7  ../03_cockpit/build_cockpit.py   offline HTML snapshot of the cockpit (optional)

Usage (from 02_notebooks_and_database)
  python run_pipeline.py              process new drops and rebuild the data base
  python run_pipeline.py --rebuild    start from scratch: regenerate IFC models and synthetic drops,
                                      clear approved/quarantine/archive and logs, then run everything
The same function run() is called by the Streamlit data administration page after an upload.
A scheduler (cron, GitHub Actions, Airflow) would call this script; see ../ops/.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
TP = ROOT.parent
NOTEBOOKS = ["01_extraction.ipynb", "02_processing.ipynb", "03_curated.ipynb", "04_quality_gate.ipynb"]


def run_notebook(name: str, log) -> None:
    nb = nbformat.read(ROOT / name, as_version=4)
    NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    nbformat.write(nb, ROOT / name)
    log(f"ran {name}")


def rebuild_sources(log) -> None:
    for d in ["incoming", "approved", "quarantine", "archive"]:
        shutil.rmtree(ROOT / "data" / d, ignore_errors=True)
    for f in ["intake_log.csv", "intake_issues.csv"]:
        (ROOT / "data" / f).unlink(missing_ok=True)
    shutil.rmtree(ROOT / "interim", ignore_errors=True)
    subprocess.run([sys.executable, "build_ifc.py"], cwd=TP / "01_ifc_model_and_ERD", check=True, capture_output=True)
    subprocess.run([sys.executable, "generate_source_drops.py"], cwd=ROOT, check=True, capture_output=True)
    log("rebuilt IFC models and synthetic source drops")


def run(rebuild: bool = False, cockpit: bool = True, approved_by: str = "pipeline", log=print) -> list[dict]:
    t0 = time.time()
    if rebuild:
        rebuild_sources(log)
    run_notebook(NOTEBOOKS[0], log)
    sys.path.insert(0, str(ROOT))
    import intake
    decisions = intake.process_all(approved_by=approved_by)
    for s in decisions:
        log(f"intake {s['drop']}: {s['decision']} ({s['blocking']} blocking, {s['warnings']} warnings)")
    for name in NOTEBOOKS[1:]:
        run_notebook(name, log)
    subprocess.run([sys.executable, "build_erd.py"], cwd=TP / "01_ifc_model_and_ERD", check=True, capture_output=True)
    log("drew ERD from the published schema")
    if cockpit:
        subprocess.run([sys.executable, "build_cockpit.py"], cwd=TP / "03_cockpit", check=True, capture_output=True)
        log("built offline HTML cockpit")
    log(f"pipeline finished in {time.time() - t0:.0f} s")
    return decisions


if __name__ == "__main__":
    run(rebuild="--rebuild" in sys.argv, cockpit="--no-cockpit" not in sys.argv)
