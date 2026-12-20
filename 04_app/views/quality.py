"""quality page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

q, log = T["quality_checks"], T["intake_log"]
stops = int(q.stops_publication.sum())
st.title(f"{(q.outcome == 'PASS').sum()} of {len(q[q.outcome != 'WARN'])} publication checks pass, {len(q[q.outcome == 'WARN'])} known exception(s) published")
st.caption("Two gates: the intake gate checks every incoming drop before integration; the publication gate checks the calculated result before Allreal.db is replaced.")
st.subheader("Publication gate (04_quality_gate.ipynb)")
st.dataframe(q, hide_index=True, width="stretch")
st.subheader("Intake decisions (intake.py)")
st.dataframe(log, hide_index=True, width="stretch")
if len(T["intake_issues"]):
    st.subheader("Intake issues, all drops")
    st.dataframe(T["intake_issues"], hide_index=True, width="stretch")
with st.expander("KPI definitions (the KPI tree as a table)"):
    st.dataframe(T["kpi_definitions"], hide_index=True, width="stretch")
with st.expander("Data dictionary"):
    st.dataframe(T["data_dictionary"], hide_index=True, width="stretch")
