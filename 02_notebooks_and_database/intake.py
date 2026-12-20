"""Staging layer and intake quality gate: incoming data drops -> approved snapshots or quarantine.

Why this layer exists
  A new rent roll must never reach the curated data base or the cockpit before it is checked.
  Every drop first lands in data/incoming/ (staging). The gate checks it against the IFC model
  (the master of all unit keys) and against the last approved snapshot. Then exactly one of:
    PASS        -> files copied to data/approved/<snapshot_date>/, original archived, warnings published
    QUARANTINE  -> whole drop moved to data/quarantine/<drop>/ with errors.csv and a readable report
  A rent roll is a complete snapshot of all units: approving only its valid rows would silently turn
  the rejected units into "missing", so a single blocking error quarantines the whole drop.

Severity
  BLOCK  the drop cannot be integrated (wrong keys, invalid values, broken logic)
  WARN   the drop is integrated; the issue is published with an owner (e.g. a missing lease area,
         which lowers KPI 03 but must not stop the vacancy figure)
  INFO   noted only (e.g. financials carried forward from the last approved drop)

Used by run_pipeline.py and by the Streamlit data administration page.
Command line:  python intake.py            -> process every drop in data/incoming/
               python intake.py --check X  -> only validate drop folder X, move nothing
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
INCOMING, APPROVED, QUARANTINE, ARCHIVE = (DATA / d for d in ("incoming", "approved", "quarantine", "archive"))
INTERIM = ROOT / "interim"
LOG = DATA / "intake_log.csv"
ISSUES = DATA / "intake_issues.csv"

RENT_COLS = ["record_id", "unit_id", "tenant_id", "lease_start", "lease_end", "notice_date", "occupancy_status",
             "vacancy_date", "agreed_area_m2", "rent_per_m2", "snapshot_date"]
FIN_COLS = ["financial_id", "building_id", "period", "rent_received_chf", "cash_opex_chf", "capex_chf",
            "debt_service_chf", "asset_cost_chf", "debt_balance_chf"]
MKT_COLS = ["benchmark_id", "building_id", "use", "reference_date", "market_rent_m2", "funding_rate", "refinancing_terms"]
STATUSES = {"Occupied", "Vacant"}
RENT_RANGE = (100, 1500)          # CHF per m2 and year, plausible for Swiss commercial space (assumption)
AREA_TOLERANCE_M2 = 0.5           # lease area vs BIM area, as in Homework 3
RENT_JUMP = 0.20                  # rent change on an unchanged lease that needs a look

# Rule register: id -> (dimension, severity, rule text, owner of a failure)
RULES = {
    "I01": ("Schema", "BLOCK", "rent_roll.csv exists and has all required columns", "Data steward"),
    "I02": ("Consistency", "BLOCK", "One snapshot date per drop, later than the last approved snapshot", "Data steward"),
    "I03": ("Uniqueness", "BLOCK", "record_id is unique", "Property manager"),
    "I04": ("Uniqueness", "BLOCK", "Each unit appears once per snapshot", "Property manager"),
    "I05": ("Referential integrity", "BLOCK", "Every unit_id exists in an IFC model", "Property manager"),
    "I06": ("Completeness", "BLOCK", "Every rentable unit of the IFC models is in the rent roll", "Property manager"),
    "I07": ("Validity", "BLOCK", "occupancy_status is Occupied or Vacant", "Property manager"),
    "I08": ("Validity", "BLOCK", "All dates are valid ISO dates", "Property manager"),
    "I09": ("Completeness", "BLOCK", "An occupied unit has tenant, lease start, lease end and rent", "Property manager"),
    "I10": ("Consistency", "BLOCK", "A vacant unit has a vacancy date and no tenant or rent", "Property manager"),
    "I11": ("Consistency", "BLOCK", "Lease end after lease start; start and notice not after the snapshot", "Property manager"),
    "I12": ("Validity", "BLOCK", "Lease area, if given, is positive", "Property manager"),
    "I13": ("Plausibility", "BLOCK", f"Rent between CHF {RENT_RANGE[0]} and {RENT_RANGE[1]} per m2 and year", "Asset manager"),
    "I14": ("Completeness", "WARN", "An occupied unit has a lease area (needed for KPI 03)", "Property manager"),
    "I15": ("Consistency", "WARN", f"Lease area matches BIM area within {AREA_TOLERANCE_M2} m2 (KPI 03)", "Property manager and BIM lead"),
    "I16": ("Plausibility", "WARN", f"Rent on an unchanged lease moves by less than {RENT_JUMP:.0%} against the last snapshot", "Asset manager"),
    "F01": ("Completeness", "BLOCK", "Financials: exactly one record per building, values not negative, debt below asset cost", "Finance"),
    "M01": ("Completeness", "BLOCK", "Market benchmark: one rent per building and use, within the plausible range", "Valuer"),
    "C01": ("Carry-forward", "INFO", "Optional file missing: last approved version is carried forward", "Data steward"),
}


# ----------------------------------------------------------------------------------------------- helpers
def model_units() -> pd.DataFrame:
    """Rentable units and their BIM area from the extraction of the IFC models (notebook 01)."""
    rooms = pd.read_csv(INTERIM / "01_room.csv")
    units = pd.read_csv(INTERIM / "01_unit.csv")
    area = rooms[rooms.rentable].groupby("unit_id", as_index=False).net_area_m2.sum().rename(columns={"net_area_m2": "bim_area_m2"})
    return units.merge(area, on="unit_id", how="left")


def approved_snapshots() -> list[str]:
    return sorted(p.name for p in APPROVED.glob("*") if p.is_dir()) if APPROVED.exists() else []


def latest_approved_file(name: str) -> Path | None:
    for snap in reversed(approved_snapshots()):
        if (APPROVED / snap / name).exists():
            return APPROVED / snap / name
    return None


class Gate:
    def __init__(self, drop: Path):
        self.drop, self.issues = drop, []

    def add(self, rule, message, record_id=None, unit_id=None, column=None, value=None):
        dim, sev, text, owner = RULES[rule]
        self.issues.append(dict(drop=self.drop.name, rule_id=rule, dimension=dim, severity=sev, rule=text,
                                record_id=record_id, unit_id=unit_id, column=column,
                                value=None if value is None or (isinstance(value, float) and pd.isna(value)) else str(value),
                                message=message, owner=owner))

    def rows(self, rule, mask, df, message, column=None):
        for _, r in df[mask].iterrows():
            self.add(rule, message.format(**{k: r.get(k) for k in df.columns}), r.get("record_id"), r.get("unit_id"),
                     column, r.get(column) if column else None)


# ----------------------------------------------------------------------------------------------- checks
def validate(drop: Path) -> tuple[pd.DataFrame, dict]:
    """Run every rule on one drop. Moves nothing. Returns (issues, summary)."""
    g = Gate(drop)
    summary = {"drop": drop.name, "snapshot_date": None, "rows": 0, "files": sorted(p.name for p in drop.glob("*.csv"))}
    f = drop / "rent_roll.csv"
    if not f.exists():
        g.add("I01", "rent_roll.csv is missing")
        return _finish(g, summary)
    rr = pd.read_csv(f, dtype=str)
    summary["rows"] = len(rr)
    missing = [c for c in RENT_COLS if c not in rr.columns]
    if missing:
        g.add("I01", f"missing columns: {', '.join(missing)}")
        return _finish(g, summary)

    # I02 snapshot
    snaps = rr.snapshot_date.dropna().unique()
    snap = pd.to_datetime(snaps[0], errors="coerce") if len(snaps) == 1 else pd.NaT
    if len(snaps) != 1 or pd.isna(snap):
        g.add("I02", f"expected one valid snapshot date, found {list(snaps)}")
    else:
        summary["snapshot_date"] = snap.date().isoformat()
        prev = approved_snapshots()
        if prev and summary["snapshot_date"] <= prev[-1]:
            g.add("I02", f"snapshot {summary['snapshot_date']} is not later than the last approved snapshot {prev[-1]}")

    # I03, I04 uniqueness
    g.rows("I03", rr.record_id.duplicated(keep=False), rr, "record_id {record_id} appears more than once", "record_id")
    g.rows("I04", rr.unit_id.duplicated(keep=False), rr, "unit {unit_id} appears more than once", "unit_id")

    # I05, I06 keys against the IFC models
    mu = model_units()
    known = set(mu.unit_id)
    g.rows("I05", ~rr.unit_id.isin(known), rr, "unit {unit_id} does not exist in any IFC model", "unit_id")
    for u in sorted(known - set(rr.unit_id)):
        g.add("I06", f"unit {u} of the IFC model is missing from the rent roll", unit_id=u)

    # I07 status
    g.rows("I07", ~rr.occupancy_status.isin(STATUSES), rr, "status '{occupancy_status}' is not Occupied or Vacant", "occupancy_status")

    # I08 dates
    dates = {}
    for c in ["lease_start", "lease_end", "notice_date", "vacancy_date"]:
        dates[c] = pd.to_datetime(rr[c], errors="coerce", format="%Y-%m-%d")
        g.rows("I08", rr[c].notna() & dates[c].isna(), rr, f"{c} '{{{c}}}' is not a valid date", c)

    num = {c: pd.to_numeric(rr[c], errors="coerce") for c in ["agreed_area_m2", "rent_per_m2"]}
    occ, vac = rr.occupancy_status.eq("Occupied"), rr.occupancy_status.eq("Vacant")

    # I09, I10 completeness by status
    for c in ["tenant_id", "lease_start", "lease_end", "rent_per_m2"]:
        g.rows("I09", occ & rr[c].isna(), rr, f"occupied unit {{unit_id}} has no {c}", c)
    g.rows("I10", vac & rr.vacancy_date.isna(), rr, "vacant unit {unit_id} has no vacancy date", "vacancy_date")
    g.rows("I10", vac & (rr.tenant_id.notna() | rr.rent_per_m2.notna()), rr, "vacant unit {unit_id} still has a tenant or rent", "tenant_id")

    # I11 date logic
    if not pd.isna(snap):
        g.rows("I11", dates["lease_end"].le(dates["lease_start"]), rr, "lease of {unit_id} ends ({lease_end}) before it starts ({lease_start})", "lease_end")
        g.rows("I11", occ & dates["lease_start"].gt(snap), rr, "occupied unit {unit_id} starts after the snapshot", "lease_start")
        g.rows("I11", dates["notice_date"].gt(snap), rr, "notice date of {unit_id} lies after the snapshot", "notice_date")

    # I12, I13 values
    g.rows("I12", num["agreed_area_m2"].le(0), rr, "lease area of {unit_id} is {agreed_area_m2} m2", "agreed_area_m2")
    lo, hi = RENT_RANGE
    g.rows("I13", num["rent_per_m2"].notna() & ~num["rent_per_m2"].between(lo, hi), rr,
           "rent of {unit_id} is CHF {rent_per_m2} per m2", "rent_per_m2")

    # I14, I15 warnings that feed KPI 03
    g.rows("I14", occ & rr.agreed_area_m2.isna(), rr, "occupied unit {unit_id} has no lease area", "agreed_area_m2")
    chk = rr.assign(a=num["agreed_area_m2"]).merge(mu[["unit_id", "bim_area_m2"]], on="unit_id", how="left")
    diff = (chk.a - chk.bim_area_m2).abs()
    g.rows("I15", chk.a.gt(0) & diff.gt(AREA_TOLERANCE_M2), chk,
           "lease area {a} m2 of {unit_id} differs from BIM area {bim_area_m2} m2", "agreed_area_m2")

    # I16 plausibility against the last approved snapshot
    prev_rr = latest_approved_file("rent_roll.csv")
    if prev_rr is not None:
        p = pd.read_csv(prev_rr, dtype=str)[["unit_id", "tenant_id", "lease_start", "rent_per_m2"]]
        m = rr.merge(p, on=["unit_id", "tenant_id", "lease_start"], suffixes=("", "_prev"))
        jump = (pd.to_numeric(m.rent_per_m2, errors="coerce") / pd.to_numeric(m.rent_per_m2_prev, errors="coerce") - 1).abs()
        g.rows("I16", jump.gt(RENT_JUMP), m, "rent of {unit_id} moved from {rent_per_m2_prev} to {rent_per_m2} on the same lease", "rent_per_m2")

    _validate_optional(drop, g, mu)
    return _finish(g, summary)


def _validate_optional(drop: Path, g: Gate, mu: pd.DataFrame):
    buildings = set(mu.unit_id.str.split(".").str[0])
    f = drop / "property_financials.csv"
    if f.exists():
        fin = pd.read_csv(f)
        if [c for c in FIN_COLS if c not in fin.columns]:
            g.add("F01", "property_financials.csv lacks required columns")
        else:
            vals = fin[FIN_COLS[3:]]
            if set(fin.building_id) != buildings or fin.building_id.duplicated().any():
                g.add("F01", f"expected one record for each of {sorted(buildings)}, found {sorted(fin.building_id)}")
            if (vals < 0).any().any() or (fin.debt_balance_chf >= fin.asset_cost_chf).any():
                g.add("F01", "negative values or debt not below asset cost")
    elif latest_approved_file("property_financials.csv") is None:
        g.add("F01", "no financials in this drop and none approved before")
    else:
        g.add("C01", "property_financials.csv not in drop: last approved version carried forward")

    f = drop / "market_benchmark.csv"
    needed = set(zip(mu.unit_id.str.split(".").str[0], mu.use))
    if f.exists():
        mkt = pd.read_csv(f)
        if [c for c in MKT_COLS if c not in mkt.columns]:
            g.add("M01", "market_benchmark.csv lacks required columns")
        else:
            have = list(zip(mkt.building_id, mkt.use))
            if len(have) != len(set(have)) or not needed <= set(have):
                g.add("M01", f"need one rent per building and use: missing {sorted(needed - set(have))}")
            if not mkt.market_rent_m2.between(*RENT_RANGE).all():
                g.add("M01", "market rent outside the plausible range")
    elif latest_approved_file("market_benchmark.csv") is None:
        g.add("M01", "no market benchmark in this drop and none approved before")
    else:
        g.add("C01", "market_benchmark.csv not in drop: last approved version carried forward")


def _finish(g: Gate, summary: dict):
    issues = pd.DataFrame(g.issues, columns=["drop", "rule_id", "dimension", "severity", "rule", "record_id", "unit_id",
                                             "column", "value", "message", "owner"])
    summary["blocking"] = int((issues.severity == "BLOCK").sum())
    summary["warnings"] = int((issues.severity == "WARN").sum())
    summary["decision"] = "QUARANTINE" if summary["blocking"] else "PASS"
    return issues, summary


# ----------------------------------------------------------------------------------------------- actions
def _append(path: Path, df: pd.DataFrame):
    df.to_csv(path, mode="a", header=not path.exists(), index=False)


def process(drop: Path, approved_by: str = "pipeline") -> dict:
    """Validate one drop and move it: approved snapshot or quarantine. Logs every decision."""
    issues, s = validate(drop)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if s["decision"] == "PASS":
        target = APPROVED / s["snapshot_date"]
        target.mkdir(parents=True, exist_ok=True)
        for p in drop.glob("*.csv"):
            shutil.copy2(p, target / p.name)
        (target / "manifest.json").write_text(json.dumps({**s, "approved_at": now, "approved_by": approved_by}, indent=2))
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        dest = ARCHIVE / drop.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(drop), dest)
        s["location"] = str(target.relative_to(ROOT))
    else:
        QUARANTINE.mkdir(parents=True, exist_ok=True)
        dest = QUARANTINE / drop.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(drop), dest)
        issues.to_csv(dest / "errors.csv", index=False)
        (dest / "report.md").write_text(report(issues, s))
        s["location"] = str(dest.relative_to(ROOT))
    _append(LOG, pd.DataFrame([{"drop": s["drop"], "snapshot_date": s["snapshot_date"], "processed_at": now,
                                 "rows": s["rows"], "blocking": s["blocking"], "warnings": s["warnings"],
                                 "decision": s["decision"], "decided_by": approved_by, "location": s["location"]}]))
    if len(issues):
        _append(ISSUES, issues.assign(processed_at=now, decision=s["decision"]))
    return s


def report(issues: pd.DataFrame, s: dict) -> str:
    lines = [f"# Quarantine report · {s['drop']}", "",
             f"Decision: **{s['decision']}** · {s['blocking']} blocking error(s), {s['warnings']} warning(s).",
             "The drop was not integrated. Correct the source export and deliver it again as a new drop.", "",
             "| Rule | Severity | Unit | Problem | Owner |", "| --- | --- | --- | --- | --- |"]
    for _, r in issues.iterrows():
        lines.append(f"| {r.rule_id} {r.dimension} | {r.severity} | {r.unit_id or ''} | {r.message} | {r.owner} |")
    return "\n".join(lines) + "\n"


def process_all(approved_by: str = "pipeline") -> list[dict]:
    drops = sorted(p for p in INCOMING.glob("*") if p.is_dir()) if INCOMING.exists() else []
    return [process(d, approved_by) for d in drops]


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--check":
        iss, summ = validate(Path(sys.argv[2]))
        print(json.dumps(summ, indent=2)); print(iss.to_string(index=False) if len(iss) else "no issues")
    else:
        for s in process_all():
            print(f"{s['drop']}: {s['decision']} · {s['blocking']} blocking, {s['warnings']} warnings -> {s['location']}")
