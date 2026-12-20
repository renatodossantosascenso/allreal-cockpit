"""building page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

bid = st.selectbox("Building", scope_buildings)
uf = T["unit_facts"][T["unit_facts"].building_id == bid].copy()
kb = kpi_values(bid)
b = T["BUILDING"].set_index("building_id").loc[bid]
worst = uf.sort_values("rent_at_risk_24m_chf", ascending=False).iloc[0]
st.title(f"{bid}: {chf(kb.K00)} at risk – first priority {worst.unit_id.split('.', 1)[1]} ({chf(worst.rent_at_risk_24m_chf)})")
st.caption(f"Portfolio › {bid} · {b['name']}, {b.location} · IFC file {b.ifc_file}")
c = st.columns(4)
for col, kid in zip(c, ["K00", "K01", "K02", "K03"]):
    kpi_tile(col, kid, kb[kid])

ew = T["early_warning"].set_index("unit_id")
uf["status"] = [ew.trigger.get(u, "Secured") for u in uf.unit_id]
uf["unit"] = uf.unit_id.str.split(".").str[2]
storeys = sorted(uf.storey.unique(), reverse=True)
fig = go.Figure()
for s_name, col in STATUS_COLOR.items():
    d = uf[uf.status == s_name].sort_values("unit")
    if len(d):
        fig.add_bar(y=d.storey, x=d.bim_area_m2, orientation="h", name=s_name, marker=dict(color=col, line=dict(color="white", width=2)),
                    text=[f"{u} · {a:g} m²" for u, a in zip(d.unit, d.bim_area_m2)], textposition="inside",
                    hovertext=d.unit_id, insidetextanchor="middle")
fig.update_layout(barmode="stack", yaxis=dict(categoryorder="array", categoryarray=storeys[::-1]), xaxis_title="m² rentable")
st.plotly_chart(bar_layout(fig, "Stacking plan: where vacancy and expiring leases sit", 120 + 60 * len(storeys)), width="stretch")

occ = uf[uf.occupancy_status == "Occupied"].copy()
occ["year"] = occ.lease_end.str[:4]
prof = occ.groupby("year").contract_rent_chf.sum()
nxt = prof.iloc[:2].sum() / prof.sum() if len(prof) else 0
fig = go.Figure(go.Bar(x=prof.index, y=prof.values, marker_color=[AMBER if y <= str(int(SNAP[:4]) + 2) else BLUE for y in prof.index]))
fig.update_layout(yaxis_title="contract rent CHF/yr", xaxis_title="lease end year")
st.plotly_chart(bar_layout(fig, f"{nxt:.0%} of contract rent ends in {prof.index[0]}–{prof.index[min(1, len(prof) - 1)]}"), width="stretch")

st.subheader("Units")
t = uf[["unit_id", "use", "rooms", "bim_area_m2", "occupancy_status", "status", "lease_end", "agreed_area_m2", "rent_per_m2",
        "market_rent_m2", "contract_rent_chf", "rent_at_risk_24m_chf"]].assign(lease_end=uf.lease_end.str[:10])
st.dataframe(t, hide_index=True, width="stretch")
st.session_state["unit_choices"] = list(uf.unit_id)
