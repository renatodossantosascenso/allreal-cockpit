"""Draw the ERD from the schema of the published data base (no hand-drawn boxes that can drift from the code).

Reads table and foreign-key definitions from ../02_notebooks_and_database/Allreal.db with PRAGMA statements and
writes ERD_Allreal.pdf and ERD_Allreal.png. Run after the pipeline:  python build_erd.py
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent
DB = ROOT.parent / "02_notebooks_and_database" / "Allreal.db"
RING = {"BUILDING": "R1 · IFC", "STOREY": "R1 · IFC", "UNIT": "R1 · IFC", "ROOM": "R1 · IFC", "RENT_ROLL": "R2 · ERP",
        "PROPERTY_FINANCIALS": "R2 · Finance", "RESPONSIBILITY": "R2 · Organisation", "MARKET_BENCHMARK": "R3 · Market",
        "SNAPSHOT": "Intake gate"}
COLOR = {"R1": "#1F4FD8", "R2": "#14213D", "R3": "#5F6B7A", "In": "#1E7B4F"}
POS = {"BUILDING": (0.4, 6.4), "STOREY": (4.4, 6.4), "UNIT": (8.4, 6.4), "ROOM": (12.4, 6.4),
       "RESPONSIBILITY": (0.4, 3.7), "PROPERTY_FINANCIALS": (0.4, -0.3), "MARKET_BENCHMARK": (4.4, 0.6),
       "RENT_ROLL": (8.4, 0.0), "SNAPSHOT": (12.4, 1.6)}
W, LH = 3.6, 0.26

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
cols = {t: con.execute(f"PRAGMA table_info({t})").fetchall() for t in POS}
fks = {t: con.execute(f"PRAGMA foreign_key_list({t})").fetchall() for t in POS}

fig, ax = plt.subplots(figsize=(17, 11))
ax.set_xlim(0, 16.4); ax.set_ylim(-1.0, 11); ax.axis("off")
box = {}
for t, (x, y) in POS.items():
    fk_cols = {f[3] for f in fks[t]}
    rows = cols[t]
    h = LH * (len(rows) + 1.4)
    top = y + h
    ring = RING[t]
    c = COLOR[ring[:2]]
    ax.add_patch(FancyBboxPatch((x, y), W, h, boxstyle="round,pad=0.02", fc="white", ec=c, lw=1.6))
    ax.add_patch(FancyBboxPatch((x, top - LH * 1.2), W, LH * 1.2, boxstyle="round,pad=0.02", fc=c, ec=c))
    ax.text(x + 0.1, top - LH * 0.6, t, color="white", fontsize=9.5, weight="bold", va="center")
    ax.text(x + W - 0.1, top - LH * 0.6, ring, color="white", fontsize=7.5, va="center", ha="right")
    for i, r in enumerate(rows):
        name, typ, pk = r[1], r[2] or "", r[5]
        tag = "PK" if pk else ("FK" if name in fk_cols else "")
        yy = top - LH * (1.7 + i)
        ax.text(x + 0.1, yy, tag, fontsize=7, color=c, weight="bold", va="center")
        ax.text(x + 0.45, yy, name, fontsize=7.5, va="center", weight="bold" if tag else "normal")
        ax.text(x + W - 0.1, yy, typ, fontsize=7, va="center", ha="right", color="#5F6B7A")
    box[t] = (x, y, h)


def anchor(t, other):
    x, y, h = box[t]
    ox, oy, oh = box[other]
    if abs(oy - y) < 2:   # same row: connect sides
        return (x + W, y + h / 2) if ox > x else (x, y + h / 2)
    return (x + W / 2, y + h) if oy > y else (x + W / 2, y)


drawn = set()
# Redundant keys not drawn to keep the chain readable (listed in the caption)
SKIP = {("ROOM", "STOREY"), ("ROOM", "BUILDING"), ("PROPERTY_FINANCIALS", "SNAPSHOT"), ("MARKET_BENCHMARK", "SNAPSHOT")}
for t in POS:
    for f in fks[t]:
        parent = f[2]
        if parent not in POS or (t, parent) in drawn or (t, parent) in SKIP:
            continue
        drawn.add((t, parent))
        (x1, y1), (x2, y2) = anchor(parent, t), anchor(t, parent)
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#5F6B7A", lw=1, shrinkA=2, shrinkB=2,
                                                                      connectionstyle="arc3,rad=0.08"))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, f"1 : N  ({f[3]})", fontsize=6.5, color="#5F6B7A", ha="center")

ax.text(0.4, 10.6, "Allreal · Group 1 · ERD of the published data base", fontsize=15, weight="bold", color="#14213D")
ax.text(0.4, 10.2, "Generated from Allreal.db (PRAGMA table_info / foreign_key_list). One key chain building → storey → unit → room links the IFC models (R1) "
                   "to the rent roll (R2); finance and market join per building (and use). Arrow = parent → child.", fontsize=8.5, color="#5F6B7A")
ax.text(0.4, -0.9, "Not drawn: ROOM also carries storey_id and building_id (corridors have no unit); financials and benchmark carry source_snapshot (carry-forward). Derived tables (not drawn): unit_facts, unit_facts_history, kpi_definitions, kpi_results, kpi_history, early_warning, impact_scenarios, "
                   "quality_checks,\nintake_log, intake_issues, data_dictionary.", fontsize=7.5, color="#5F6B7A")
for ext in ["pdf", "png"]:
    fig.savefig(ROOT / f"ERD_Allreal.{ext}", bbox_inches="tight", dpi=160)
print("written ERD_Allreal.pdf and .png")
