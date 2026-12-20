"""early_warning page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

ew = T["early_warning"][T["early_warning"].building_id.isin(scope_buildings)].copy()
a = ew[ew.priority == "A"]
st.title(f"{len(a)} units need action now – {chf(a.rent_at_risk_24m_chf.sum())} of annual rent")
st.caption("Management question 01: which commercial space falls vacant in the next 24 months, and what do we do first? "
           "Rules: A = vacant, notice received or lease end ≤ 12 months · B = lease end in 12–24 months · ranked by rent at risk. "
           "Deadlines: vacant → next monthly close; otherwise 9 months (A) or 12 months (B) before lease end.")
c1, c2 = st.columns(2)
pr = c1.multiselect("Priority", ["A", "B"], default=["A", "B"])
am = c2.multiselect("Asset manager", sorted(ew.asset_manager.unique()), default=sorted(ew.asset_manager.unique()))
v = ew[ew.priority.isin(pr) & ew.asset_manager.isin(am)]
show = v.assign(lease_end=v.lease_end.str[:10], action_deadline=v.action_deadline.str[:10])[
    ["rank", "priority", "trigger", "unit_id", "use", "bim_area_m2", "lease_end", "days_vacant", "rent_at_risk_24m_chf", "action", "action_deadline", "asset_manager"]]
st.dataframe(show.rename(columns={"bim_area_m2": "m²", "rent_at_risk_24m_chf": "rent at risk CHF/yr"}), hide_index=True, width="stretch")
st.download_button("Download list (CSV) for the monthly close", show.to_csv(index=False).encode(), f"early_warning_{SNAP}.csv")

imp = T["impact_scenarios"]
with st.expander("What acting earlier is worth (pilot scale, assumptions)"):
    st.markdown("Benefit per year = expiring contract rent in the next 12 months × share of tenants who leave × days of downtime avoided ÷ 365. "
                "Existing vacancy is not counted: the cockpit makes it visible, it does not find it earlier.")
    st.dataframe(imp.assign(benefit_chf_per_year=imp.benefit_chf_per_year.round(0))[["scenario", "share_leaving", "days_avoided", "expiring_rent_12m_chf", "benefit_chf_per_year"]],
                 hide_index=True, width="stretch")
    st.caption("Group scale with public figures (rent CHF 204.0m, WAULT 5.3 years): CHF 0.6m – 3.1m per year, base CHF 1.7m. See docs/impact_model.md.")
