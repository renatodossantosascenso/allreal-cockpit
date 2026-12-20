"""Allreal · Group 1 · Asset management cockpit and data administration (Streamlit).

Reads ONLY the published data base ../02_notebooks_and_database/Allreal.db. It never edits curated data.
New data enters through the data administration page: upload -> staging (data/incoming) -> intake gate ->
approve (pipeline run, new Allreal.db) or quarantine. The cockpit reloads when the data base file changes.

Run locally:  streamlit run 04_app/app.py      (from the tech_package folder)
"""
from datetime import date
import streamlit as st

st.set_page_config(page_title="Allreal · Asset management cockpit", page_icon="🏢", layout="wide")
import common as c  # noqa: E402

c.context()

with st.sidebar:
    st.markdown(f"### Allreal · Group 1\n<span class='small'>Data as of **{c.SNAP}** · synthetic pilot portfolio</span>", unsafe_allow_html=True)
    st.selectbox("View as", list(c.ROLES), key="role",
                 help="Share & secure layer: an asset manager sees only the buildings assigned to them; only the data steward sees data administration.")
    age = (date.today() - date.fromisoformat(c.SNAP)).days
    if age > 45:
        st.warning(f"Data is {age} days old. The rent roll should arrive monthly.")
    st.caption("Rent roll, finance and market data are synthetic. Targets are student proposals, not Allreal guidance.")

pages = [st.Page("views/overview.py", title="Portfolio overview", icon="📊", default=True),
         st.Page("views/early_warning.py", title="Early warning", icon="⏰"),
         st.Page("views/building.py", title="Building", icon="🏢"),
         st.Page("views/unit.py", title="Unit", icon="🚪"),
         st.Page("views/quality.py", title="Data & quality", icon="✅")]
if st.session_state.get("role") == "Data steward":
    pages.append(st.Page("views/admin.py", title="Data administration", icon="📥"))
st.navigation(pages).run()
