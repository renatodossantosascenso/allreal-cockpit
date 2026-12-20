"""admin page."""
import io, shutil, sys, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403

T, KDEF, SNAP, RESP, ROLES, role, scope_buildings = context()

import intake, run_pipeline
st.title("Data administration · new data enters here, and only here")
st.caption("Upload → staging (data/incoming) → intake gate → approve and publish, or quarantine. Approved data cannot be edited here; "
           "a correction is a new drop from the source system.")
try:
    pw = st.secrets["admin_password"]
except Exception:
    pw = None
if pw and st.text_input("Data steward password", type="password") != pw:
    st.info("Enter the data steward password to continue.")
    st.stop()

st.subheader("1 · Deliver a drop")
c1, c2 = st.columns(2)
files = c1.file_uploader("rent_roll.csv (required), property_financials.csv, market_benchmark.csv – or one .zip",
                         type=["csv", "zip"], accept_multiple_files=True)
if files and c1.button("Put into staging"):
    payload = {}
    for f in files:
        if f.name.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(f.getvalue())) as z:
                payload |= {Path(n).name: z.read(n) for n in z.namelist() if n.endswith(".csv")}
        else:
            payload[f.name] = f.getvalue()
    snap = pd.read_csv(io.BytesIO(payload["rent_roll.csv"])).snapshot_date.iloc[0] if "rent_roll.csv" in payload else "unknown"
    d = intake.INCOMING / f"drop_{snap}_upload"
    d.mkdir(parents=True, exist_ok=True)
    for n, b in payload.items():
        (d / n).write_bytes(b)
    st.success(f"Staged as {d.name}")
demos = sorted(p.name for p in (intake.DATA / "demo_drops").glob("*"))
demo = c2.selectbox("Or load a demo drop (for the change test)", ["–"] + demos)
if demo != "–" and c2.button("Load demo drop into staging"):
    dst = intake.INCOMING / demo
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(intake.DATA / "demo_drops" / demo, dst)
    st.success(f"Staged {demo}")

st.subheader("2 · Check staged drops")
staged = sorted(p for p in intake.INCOMING.glob("*") if p.is_dir()) if intake.INCOMING.exists() else []
if not staged:
    st.write("Staging is empty.")
for d in staged:
    issues, s = intake.validate(d)
    with st.container(border=True):
        ok = s["decision"] == "PASS"
        st.markdown(f"**{d.name}** · snapshot {s['snapshot_date']} · {s['rows']} rows · "
                    f"<span class='{'badge-ok' if ok else 'badge-bad'}'>{s['blocking']} blocking, {s['warnings']} warnings → {s['decision']}</span>",
                    unsafe_allow_html=True)
        with st.expander("Preview incoming rows"):
            st.dataframe(pd.read_csv(d / "rent_roll.csv"), hide_index=True, width="stretch")
        if len(issues):
            st.dataframe(issues[["rule_id", "dimension", "severity", "unit_id", "message", "owner"]], hide_index=True, width="stretch")
        b1, b2 = st.columns(2)
        if b1.button("Approve and publish", key=f"ok{d.name}", disabled=not ok, type="primary"):
            with st.status("Running pipeline: intake → notebooks 02–04 → publication gate", expanded=True) as box:
                run_pipeline.run(approved_by=role, cockpit=False, log=box.write)
                box.update(label="Published. The cockpit now shows the new snapshot.", state="complete")
            st.cache_data.clear()
        if b2.button("Reject to quarantine", key=f"q{d.name}"):
            intake.process(d, approved_by=role) if not ok else None
            if ok:
                intake.QUARANTINE.mkdir(parents=True, exist_ok=True)
                shutil.move(str(d), intake.QUARANTINE / d.name)
            st.rerun()

st.subheader("3 · Quarantine")
qd = sorted(p for p in intake.QUARANTINE.glob("*") if p.is_dir()) if intake.QUARANTINE.exists() else []
for d in qd:
    with st.expander(f"{d.name}"):
        if (d / "report.md").exists():
            st.markdown((d / "report.md").read_text())
if not qd:
    st.write("No quarantined drops.")
with st.expander("Reset the demo (rebuild from the original synthetic drops)"):
    if st.button("Rebuild everything"):
        with st.status("Rebuilding", expanded=True) as box:
            run_pipeline.run(rebuild=True, cockpit=False, log=box.write)
        st.cache_data.clear()
