"""Simulate the source systems: write the synthetic data drops that an ERP / finance export would deliver.

This script stands in for Allreal's property-management (rent roll), finance and market-data systems,
which we do not have. Everything it writes is SYNTHETIC and labelled as such. It only writes into
data/incoming/ (drops waiting for the quality gate), data/demo_drops/ (drops for the live change test)
and data/reference/ (responsibilities). It never writes approved or curated data: that is the gate's job.

Drops
  incoming/drop_2026-11-30  first full delivery: rent roll, property financials, market benchmark
  incoming/drop_2026-12-31  monthly rent roll: OG02.U04 in ALL-001 is let, a new notice in ALL-002,
                            a missing lease area in ALL-002 is corrected
  demo_drops/drop_2027-01-31_valid    for the live demo: passes the gate
  demo_drops/drop_2027-01-31_invalid  for the live demo: six deliberate errors, goes to quarantine
Run:  python generate_source_drops.py   (from 02_notebooks_and_database)
"""
from pathlib import Path
import shutil
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

# Lease table at 30.11.2026: unit, tenant, start, end, notice, status, vacant since, agreed area (ERP), rent CHF/m2/yr
L = [
    # ALL-001 Zurich: retail EG00 CHF 400, office CHF 300 (rents as in Homework 3); lease ends now spread over 2027-2032
    ("ALL-001.EG00.U01", "T-101", "2025-01-01", "2029-12-31", None, "Occupied", None, 225, 400),
    ("ALL-001.EG00.U02", "T-102", "2025-01-01", "2031-03-31", None, "Occupied", None, 225, 400),
    ("ALL-001.EG00.U03", "T-103", "2022-10-01", "2027-09-30", None, "Occupied", None, 225, 400),
    ("ALL-001.EG00.U04", "T-104", "2025-01-01", "2030-06-30", None, "Occupied", None, 225, 400),
    ("ALL-001.OG01.U01", "T-105", "2022-04-01", "2027-03-31", "2026-09-15", "Occupied", None, 225, 300),
    ("ALL-001.OG01.U02", "T-106", "2023-07-01", "2028-06-30", None, "Occupied", None, 225, 300),
    ("ALL-001.OG01.U03", "T-107", "2025-01-01", "2029-12-31", None, "Occupied", None, 225, 300),
    ("ALL-001.OG01.U04", "T-108", "2023-01-01", "2032-12-31", None, "Occupied", None, 225, 300),
    ("ALL-001.OG02.U01", "T-109", "2023-01-01", "2027-12-31", None, "Occupied", None, 225, 300),
    ("ALL-001.OG02.U02", "T-110", "2025-01-01", "2029-12-31", None, "Occupied", None, 225, 300),
    ("ALL-001.OG02.U03", "T-111", "2024-01-01", "2028-12-31", None, "Occupied", None, 225, 300),
    ("ALL-001.OG02.U04", None, None, None, None, "Vacant", "2026-10-01", None, None),
    # ALL-002 Zurich Nord, office: two vacant units on OG03, one area mismatch, one missing lease area
    ("ALL-002.EG00.U01", "T-201", "2021-07-01", "2027-06-30", None, "Occupied", None, 170, 290),
    ("ALL-002.EG00.U02", "T-202", "2024-01-01", "2030-12-31", None, "Occupied", None, 136, 290),
    ("ALL-002.EG00.U03", "T-203", "2022-01-01", "2028-03-31", None, "Occupied", None, None, 290),
    ("ALL-002.EG00.U04", "T-204", "2025-04-01", "2031-03-31", None, "Occupied", None, 136, 300),
    ("ALL-002.OG01.U01", "T-205", "2022-01-01", "2027-12-31", None, "Occupied", None, 170, 300),
    ("ALL-002.OG01.U02", "T-206", "2023-01-01", "2029-12-31", None, "Occupied", None, 140, 300),
    ("ALL-002.OG01.U03", "T-207", "2024-07-01", "2030-06-30", None, "Occupied", None, 170, 300),
    ("ALL-002.OG01.U04", "T-208", "2025-01-01", "2032-12-31", None, "Occupied", None, 136, 310),
    ("ALL-002.OG02.U01", "T-209", "2022-07-01", "2028-06-30", None, "Occupied", None, 170, 310),
    ("ALL-002.OG02.U02", "T-210", "2021-01-01", "2027-03-31", "2026-10-20", "Occupied", None, 136, 310),
    ("ALL-002.OG02.U03", "T-211", "2024-01-01", "2029-12-31", None, "Occupied", None, 170, 310),
    ("ALL-002.OG02.U04", "T-212", "2023-01-01", "2028-12-31", None, "Occupied", None, 136, 310),
    ("ALL-002.OG03.U01", None, None, None, None, "Vacant", "2026-04-01", None, None),
    ("ALL-002.OG03.U02", None, None, None, None, "Vacant", "2026-07-01", None, None),
    ("ALL-002.OG03.U03", "T-213", "2024-01-01", "2030-12-31", None, "Occupied", None, 170, 320),
    ("ALL-002.OG03.U04", "T-214", "2025-01-01", "2031-12-31", None, "Occupied", None, 136, 320),
    # ALL-003 Geneva, mixed use
    ("ALL-003.EG00.U01", "T-301", "2020-04-01", "2027-03-31", "2026-08-30", "Occupied", None, 288, 480),
    ("ALL-003.EG00.U02", "T-302", "2023-01-01", "2029-12-31", None, "Occupied", None, 192, 520),
    ("ALL-003.EG00.U03", "T-303", "2024-01-01", "2031-12-31", None, "Occupied", None, 320, 450),
    ("ALL-003.OG01.U01", "T-304", "2021-10-01", "2028-09-30", None, "Occupied", None, 480, 340),
    ("ALL-003.OG01.U02", "T-305", "2022-01-01", "2027-12-31", None, "Occupied", None, 320, 330),
    ("ALL-003.OG02.U01", "T-306", "2025-01-01", "2032-12-31", None, "Occupied", None, 480, 360),
    ("ALL-003.OG02.U02", None, None, None, None, "Vacant", "2026-11-01", None, None),
]
COLS = ["unit_id", "tenant_id", "lease_start", "lease_end", "notice_date", "occupancy_status", "vacancy_date",
        "agreed_area_m2", "rent_per_m2"]


def rent_roll(snapshot, rows):
    df = pd.DataFrame(rows, columns=COLS)
    df.insert(0, "record_id", [f"RR-{snapshot}-{i:03d}" for i in range(1, len(df) + 1)])
    df["snapshot_date"] = snapshot
    return df


def write(folder, files):
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    for name, df in files.items():
        df.to_csv(folder / name, index=False)


def update(rows, unit_id, **changes):
    out = []
    for row in rows:
        row = list(row)
        if row[0] == unit_id:
            for k, v in changes.items():
                row[COLS.index(k)] = v
        out.append(tuple(row))
    return out


if __name__ == "__main__":
    # Responsibilities (Ring 2 organisation data, synthetic role labels, no real persons)
    (DATA / "reference").mkdir(parents=True, exist_ok=True)
    pd.DataFrame([
        ("ALL-001", "Asset manager Zurich A", "Property manager Zurich"),
        ("ALL-002", "Asset manager Zurich B", "Property manager Zurich"),
        ("ALL-003", "Asset manager Geneva", "Property manager Geneva"),
    ], columns=["building_id", "asset_manager", "property_manager"]).to_csv(DATA / "reference" / "responsibilities.csv", index=False)

    # Drop 1 · 30.11.2026 · full delivery
    fin = pd.DataFrame([
        ("FIN-ALL-001-2026", "ALL-001", "2026-12-31", 832500, 120000, 50000, 180000, 15000000, 9000000),
        ("FIN-ALL-002-2026", "ALL-002", "2026-12-31", 688000, 85000, 40000, 150000, 13000000, 7500000),
        ("FIN-ALL-003-2026", "ALL-003", "2026-12-31", 915000, 150000, 60000, 180000, 18500000, 9000000),
    ], columns=["financial_id", "building_id", "period", "rent_received_chf", "cash_opex_chf", "capex_chf",
                "debt_service_chf", "asset_cost_chf", "debt_balance_chf"])
    mkt = pd.DataFrame([
        ("BM-ALL-001-RET", "ALL-001", "Retail", "2026-11-30", 420.0, 0.02, "Illustrative five-year fixed-rate financing"),
        ("BM-ALL-001-OFF", "ALL-001", "Office", "2026-11-30", 320.0, 0.02, "Illustrative five-year fixed-rate financing"),
        ("BM-ALL-002-OFF", "ALL-002", "Office", "2026-11-30", 300.0, 0.02, "Illustrative five-year fixed-rate financing"),
        ("BM-ALL-003-RET", "ALL-003", "Retail", "2026-11-30", 500.0, 0.02, "Illustrative five-year fixed-rate financing"),
        ("BM-ALL-003-OFF", "ALL-003", "Office", "2026-11-30", 350.0, 0.02, "Illustrative five-year fixed-rate financing"),
    ], columns=["benchmark_id", "building_id", "use", "reference_date", "market_rent_m2", "funding_rate", "refinancing_terms"])
    write(DATA / "incoming" / "drop_2026-11-30", {"rent_roll.csv": rent_roll("2026-11-30", L),
                                                  "property_financials.csv": fin, "market_benchmark.csv": mkt})

    # Drop 2 · 31.12.2026 · monthly rent roll only (financials and benchmark carried forward)
    d2 = update(L, "ALL-001.OG02.U04", tenant_id="T-115", lease_start="2026-12-15", lease_end="2031-12-31",
                occupancy_status="Occupied", vacancy_date=None, agreed_area_m2=225, rent_per_m2=310)
    d2 = update(d2, "ALL-002.OG02.U01", notice_date="2026-12-10", lease_end="2027-06-30")
    d2 = update(d2, "ALL-002.EG00.U03", agreed_area_m2=170)
    write(DATA / "incoming" / "drop_2026-12-31", {"rent_roll.csv": rent_roll("2026-12-31", d2)})

    # Demo drop, valid · 31.01.2027 · ALL-003 OG02.U02 let, one more notice
    d3 = update(d2, "ALL-003.OG02.U02", tenant_id="T-307", lease_start="2027-01-15", lease_end="2033-01-14",
                occupancy_status="Occupied", vacancy_date=None, agreed_area_m2=320, rent_per_m2=345)
    d3 = update(d3, "ALL-003.OG01.U02", notice_date="2027-01-20")
    write(DATA / "demo_drops" / "drop_2027-01-31_valid", {"rent_roll.csv": rent_roll("2027-01-31", d3)})

    # Demo drop, invalid · six deliberate errors that the gate must catch and explain
    bad = rent_roll("2027-01-31", d3)
    bad.loc[bad.unit_id == "ALL-001.EG00.U02", "agreed_area_m2"] = -225                 # negative area
    bad.loc[bad.unit_id == "ALL-002.EG00.U01", "lease_end"] = "2020-06-30"             # ends before it starts
    bad.loc[bad.unit_id == "ALL-002.OG01.U03", "occupancy_status"] = "Leased"          # not an allowed status
    bad.loc[bad.unit_id == "ALL-003.EG00.U02", "rent_per_m2"] = 5200                   # implausible rent (typo x10)
    bad = pd.concat([bad, bad[bad.unit_id == "ALL-001.OG01.U02"]], ignore_index=True)  # duplicate unit key
    bad.loc[bad.index[-1], "record_id"] = "RR-2027-01-31-999"
    extra = bad.iloc[[0]].copy(); extra["unit_id"] = "ALL-002.OG04.U01"; extra["record_id"] = "RR-2027-01-31-998"
    bad = pd.concat([bad, extra], ignore_index=True)                                    # unit not in any IFC model
    write(DATA / "demo_drops" / "drop_2027-01-31_invalid", {"rent_roll.csv": bad})
    print("written: 2 drops to data/incoming, 2 demo drops to data/demo_drops, responsibilities to data/reference")
