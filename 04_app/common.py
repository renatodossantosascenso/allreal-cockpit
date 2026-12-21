"""Shared data access, roles and helpers for the cockpit pages.

Reads ONLY the published data base ../02_notebooks_and_database/Allreal.db. It never edits curated data.
New data enters through the data administration page: upload -> staging (data/incoming) -> intake gate ->
approve (pipeline run, new Allreal.db) or quarantine. The cockpit reloads when the data base file changes.

Run locally:  streamlit run 04_app/app.py      (from the tech_package folder)
"""
from __future__ import annotations

import io
import shutil
import sqlite3
import sys
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

TP = Path(__file__).resolve().parents[1]
PIPE = TP / "02_notebooks_and_database"
DB = PIPE / "Allreal.db"
sys.path.insert(0, str(PIPE))
TP_STR = str(TP)

NAVY, BLUE, GREY, RED, GREEN, SLATE, AMBER = "#14213D", "#1F4FD8", "#E4E4E1", "#B42318", "#1E7B4F", "#5F6B7A", "#EE9B45"
STATUS_COLOR = {"Vacant": RED, "Notice received": "#D9622B", "Lease ends ≤ 12 months": "#EE9B45",
                "Lease ends in 12–24 months": "#F6D58E", "Secured": "#D6DEF5"}
st.markdown(f"""<style>
h1, h2, h3 {{ color: {NAVY}; }} [data-testid="stMain"] h1 {{ font-size: 1.9rem !important; line-height: 1.25 !important; }}
[data-testid="stMetricValue"] {{ color: {NAVY}; }}
.small {{ color: {SLATE}; font-size: 0.85rem; }}
.badge-ok {{ color: {GREEN}; font-weight: 600; }} .badge-bad {{ color: {RED}; font-weight: 600; }}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------------------------ data
@st.cache_data(show_spinner=False)
def load(mtime: float) -> dict[str, pd.DataFrame]:
    """Read every table once per data-base version (mtime is the cache key)."""
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as con:
        names = [n for (n,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        return {n: pd.read_sql(f"SELECT * FROM {n}", con) for n in names}


T = KDEF = SNAP = RESP = ROLES = None


def context():
    """Load the current data-base version and the viewer's scope. Call at the top of every page."""
    global T, KDEF, SNAP, RESP, ROLES
    if not DB.exists():
        st.error("Allreal.db not found. Run `python run_pipeline.py --rebuild` in 02_notebooks_and_database first.")
        st.stop()
    T = load(DB.stat().st_mtime)
    KDEF = T["kpi_definitions"].set_index("kpi_id")
    SNAP = T["unit_facts"].snapshot_date.max()[:10]
    RESP = T["RESPONSIBILITY"]
    ROLES = {"Head of Real Estate": None, **{am: list(g.building_id) for am, g in RESP.groupby("asset_manager")}, "Data steward": None}
    role = st.session_state.get("role", "Head of Real Estate")
    scope = ROLES.get(role) or sorted(T["BUILDING"].building_id)
    return T, KDEF, SNAP, RESP, ROLES, role, scope


def chf(x, short=True):
    if pd.isna(x):
        return "–"
    return f"CHF {x / 1e6:,.2f}m" if short and abs(x) >= 1e6 else f"CHF {x:,.0f}".replace(",", "'")


def kpi_values(scope: str) -> pd.Series:
    k = T["kpi_results"]
    return k[k.scope == scope].set_index("kpi_id").value


def scope_kpis(buildings: list[str]) -> pd.Series:
    """KPIs for any set of buildings, recomputed from unit facts with the notebook-03 formulas (sum of numerators / sum of denominators)."""
    if set(buildings) == set(T["BUILDING"].building_id):
        return kpi_values("Portfolio")
    uf = T["unit_facts"][T["unit_facts"].building_id.isin(buildings)]
    fin = T["PROPERTY_FINANCIALS"][T["PROPERTY_FINANCIALS"].building_id.isin(buildings)]
    cf = (fin.rent_received_chf - fin.cash_opex_chf - fin.capex_chf - fin.debt_service_chf).sum()
    eq = (fin.asset_cost_chf - fin.debt_balance_chf).sum()
    return pd.Series({"K00": uf.rent_at_risk_24m_chf.sum(), "K00A": uf.vacant_rent_potential_chf.sum(),
                      "K00B": uf.expiring_rent_24m_chf.sum(), "K01": 100 * uf.vacant_m2.sum() / uf.bim_area_m2.sum(),
                      "K02": 100 * cf / eq, "K03": 100 * uf.reconciled_let_m2.sum() / uf.let_m2.sum()})


# One line in plain language per KPI (added after the five-second test, 21.12.2026)
PLAIN = {
    "K00": "Rent lost today on empty space, plus rent on leases that end or were cancelled within 2 years.",
    "K01": "Share of rentable office and retail space that has no tenant today.",
    "K02": "Cash the buildings return each year per franc of own money invested.",
    "K03": "Share of let space whose lease area matches the building model.",
}


def kpi_tile(col, kid, value):
    d = KDEF.loc[kid]
    if d.unit == "%":
        txt = f"{value:.2f} %"
        ok = value <= d.target if d.direction == "<=" else value >= d.target
        sub = ("✓ ON TARGET" if ok else "✕ OFF TARGET") + f" · target {'≤' if d.direction == '<=' else '≥'} {d.target:g} % by {d.target_date[:4]}"
        col.metric(d["name"], txt)
        col.markdown(f":{'green' if ok else 'red'}[**{sub}**]")
    else:
        col.metric(d["name"], chf(value))
        col.markdown("**OVERARCHING KPI** · steer it down")
    col.caption(PLAIN.get(kid, ""))
    with col.popover("Formula and source"):
        st.markdown(f"**{d['name']}** ({kid})\n\n*Question:* {d.question}\n\n*Formula:* {d.formula}\n\n"
                    f"*Data:* {d.data_points}\n\n*Decision:* {d.decision} · *Decider:* {d.decider} · *Rhythm:* {d.rhythm}\n\n"
                    f"*Calculated in:* 03_curated.ipynb → table `kpi_results` in Allreal.db")


def kv(col, d: dict):
    """Two-column key/value table in markdown (readable, no JSON)."""
    col.markdown("| | |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in d.items()))


def bar_layout(fig, title, height=330):
    fig.update_layout(title=dict(text=title, font=dict(size=16, color=NAVY)), height=height, margin=dict(l=10, r=10, t=50, b=10),
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(family="Inter, sans-serif", color=SLATE),
                      legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, xanchor="left"),
                      xaxis=dict(gridcolor=GREY), yaxis=dict(gridcolor=GREY))
    fig.update_layout(margin=dict(t=80))
    return fig


