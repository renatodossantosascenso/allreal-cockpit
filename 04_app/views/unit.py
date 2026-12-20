"""unit page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

units = T["unit_facts"][T["unit_facts"].building_id.isin(scope_buildings)].unit_id.tolist()
ew = T["early_warning"]
default = ew[ew.building_id.isin(scope_buildings)].unit_id.iloc[0] if len(ew[ew.building_id.isin(scope_buildings)]) else units[0]
uid = st.selectbox("Unit", units, index=units.index(default))
u = T["unit_facts"].set_index("unit_id").loc[uid]
w = ew[ew.unit_id == uid]
head = f"{uid}: {w.trigger.iloc[0].lower()}, {chf(u.rent_at_risk_24m_chf)} a year at risk" if len(w) else f"{uid}: lease secured beyond 24 months"
st.title(head)
st.caption(f"Portfolio › {u.building_id} › {uid} · asset manager: {u.asset_manager}")
c1, c2, c3 = st.columns(3)
c1.markdown("**Ring 1 · rooms (IFC)**")
rooms = T["ROOM"][T["ROOM"].unit_id == uid][["room_id", "sia416", "net_area_m2", "ifc_global_id"]].assign(room_id=lambda d: d.room_id.str.split(".").str[-1]).rename(columns={"room_id": "room", "sia416": "SIA 416", "net_area_m2": "m²", "ifc_global_id": "IFC GlobalId"})
c1.dataframe(rooms, hide_index=True, width="stretch")
c1.caption(f"Unit area {u.bim_area_m2:g} m² = sum of {len(rooms)} room(s)")
c2.markdown("**Ring 2 · lease (rent roll)**")
kv(c2, {"Status": u.occupancy_status, "Tenant": u.tenant_id, "Lease": f"{str(u.lease_start)[:10]} → {str(u.lease_end)[:10]}",
          "Notice": str(u.notice_date)[:10] if pd.notna(u.notice_date) else "–",
          "Vacant since": f"{str(u.vacancy_date)[:10]} ({u.days_vacant:.0f} days)" if pd.notna(u.vacancy_date) else "–",
          "Lease area": f"{u.agreed_area_m2:g} m²" if pd.notna(u.agreed_area_m2) else "missing",
          "Rent": f"CHF {u.rent_per_m2:g}/m²" if pd.notna(u.rent_per_m2) else "–", "Contract rent": chf(u.contract_rent_chf, False)})
c3.markdown("**Ring 3 · market**")
kv(c3, {"Market rent": f"CHF {u.market_rent_m2:g}/m² ({u.use})", "Vacant rent potential": chf(u.vacant_rent_potential_chf, False),
          "Rent at risk 24 m": chf(u.rent_at_risk_24m_chf, False)})
if len(w):
    st.info(f"**Action ({w.priority.iloc[0]}):** {w.action.iloc[0]} · **by {w.action_deadline.iloc[0][:10]}** · owner: {w.asset_manager.iloc[0]}")
q = T["quality_checks"]
for _, r in q[q.unit_id == uid].iterrows():
    st.warning(f"Data quality ({r.check_id}): {r.evidence} · owner: {r.owner}. KPI 03 counts this let area as not reconciled.")
