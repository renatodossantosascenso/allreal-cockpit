"""overview page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

k = scope_kpis(scope_buildings)
ew = T["early_warning"][T["early_warning"].building_id.isin(scope_buildings)]
a = ew[ew.priority == "A"]
first_deadline = a.action_deadline.min()[:10] if len(a) else None
st.title(f"{chf(k.K00)} of annual rent is at risk within 24 months"
         + (f" – {len(a)} units need action, the first by {first_deadline}" if len(a) else ""))
st.caption(f"Scope: {role} · {len(scope_buildings)} building(s) · snapshot {SNAP}")
c = st.columns(4)
for col, kid in zip(c, ["K00", "K01", "K02", "K03"]):
    kpi_tile(col, kid, k[kid])

uf = T["unit_facts"][T["unit_facts"].building_id.isin(scope_buildings)]
by_b = uf.groupby("building_id")[["vacant_rent_potential_chf", "expiring_rent_24m_chf"]].sum()
by_b = by_b.loc[by_b.sum(axis=1).sort_values().index]
top = (by_b.sum(axis=1)).idxmax()
left, right = st.columns([3, 2])
names = T["BUILDING"].set_index("building_id").name
ylab = [f"{b} · {names.get(b, '')}" for b in by_b.index]
lab = lambda v: [f"CHF {x / 1000:,.0f}k" if x > 0 else "" for x in v]
fig = go.Figure([go.Bar(y=ylab, x=by_b.vacant_rent_potential_chf, name="Vacant today (market rent)", orientation="h", marker_color=RED,
                        text=lab(by_b.vacant_rent_potential_chf), textposition="inside", insidetextanchor="middle", textfont=dict(color="white")),
                 go.Bar(y=ylab, x=by_b.expiring_rent_24m_chf, name="Leases ending or noticed ≤ 24 months", orientation="h", marker_color=AMBER,
                        text=lab(by_b.expiring_rent_24m_chf), textposition="inside", insidetextanchor="middle", textfont=dict(color=NAVY))])
fig.update_layout(barmode="stack", xaxis_title="CHF per year")
fig = bar_layout(fig, f"{top} carries the most rent at risk", height=360)
fig.update_layout(legend=dict(orientation="h", y=-0.32, yanchor="top", x=0, xanchor="left"), margin=dict(t=50, b=10))
left.plotly_chart(fig, width="stretch")

hist = T["unit_facts_history"]
h = (hist[hist.building_id.isin(scope_buildings)].groupby("snapshot_date")
     .apply(lambda g: 100 * g.vacant_m2.sum() / g.bim_area_m2.sum(), include_groups=False).rename("value").reset_index())
h = h.assign(snapshot=h.snapshot_date.str[:10])
move = h.value.iloc[-1] - h.value.iloc[0] if len(h) > 1 else 0
fig = go.Figure([go.Scatter(x=h.snapshot, y=h.value, mode="lines+markers+text", text=[f"{v:.1f} %" for v in h.value],
                            textposition="top center", line=dict(color=BLUE, width=3), name="Vacancy"),
                 go.Scatter(x=h.snapshot, y=[KDEF.loc["K01", "target"]] * len(h), mode="lines", line=dict(color=SLATE, dash="dash"), name="Target 2028")])
fig.update_layout(yaxis_title="% of rentable m²", yaxis_rangemode="tozero", xaxis_type="category")
right.plotly_chart(bar_layout(fig, f"Vacancy {'fell' if move < 0 else 'rose'} {abs(move):.1f} points since {h.snapshot.iloc[0]}"), width="stretch")

st.subheader("Buildings · drill down on the Building page")
rows = []
for bid in scope_buildings:
    kb = kpi_values(bid)
    b = T["BUILDING"].set_index("building_id").loc[bid]
    rows.append({"Building": bid, "Name": b["name"], "City": b.location, "Rent at risk CHF/yr": round(kb.K00),
                 "Vacancy %": round(kb.K01, 2), "Cash-on-cash %": round(kb.K02, 2), "Lease-area coverage %": round(kb.K03, 2),
                 "Asset manager": RESP.set_index("building_id").loc[bid, "asset_manager"]})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
