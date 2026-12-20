"""Build the offline HTML snapshot of the cockpit from Allreal.db (read-only).

The live cockpit is the Streamlit app in ../04_app. This single file is the fallback that opens in any
browser without a server or login: same data base, same KPI definitions, same early-warning list, frozen at
the latest approved snapshot. Nothing is typed in: every number comes from a query below.
Run after the pipeline:  python build_cockpit.py   (from 03_cockpit)
"""
import html
import sqlite3
from pathlib import Path

import pandas as pd

TP = Path(__file__).resolve().parents[1]
DB = TP / "02_notebooks_and_database" / "Allreal.db"
OUT = Path(__file__).resolve().parent / "Allreal_Cockpit_Group1.html"
COLORS = {"Vacant": "#B42318", "Notice received": "#D9622B", "Lease ends ≤ 12 months": "#EE9B45",
          "Lease ends in 12–24 months": "#F6D58E", "Secured": "#D6DEF5"}

with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as con:
    T = {n: pd.read_sql(f"SELECT * FROM {n}", con) for (n,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
K = T["kpi_results"]
D = T["kpi_definitions"].set_index("kpi_id")
uf, ew, q = T["unit_facts"], T["early_warning"], T["quality_checks"]
snap = uf.snapshot_date.max()[:10]
e = lambda x: html.escape("" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x))


def chf(x):
    return "–" if pd.isna(x) else (f"CHF {x / 1e6:,.2f}m" if abs(x) >= 1e6 else f"CHF {x:,.0f}".replace(",", "'"))


def tiles(scope):
    k = K[K.scope == scope].set_index("kpi_id").value
    out = []
    for kid in ["K00", "K01", "K02", "K03"]:
        d = D.loc[kid]
        if d.unit == "%":
            ok = k[kid] <= d.target if d.direction == "<=" else k[kid] >= d.target
            val, sub = f"{k[kid]:.2f} %", f"<span class='{'ok' if ok else 'bad'}'>{'✓ on' if ok else '✕ off'} target</span> · target {e(d.direction)} {d.target:g} % by {d.target_date[:4]}"
        else:
            val, sub = chf(k[kid]), "Overarching KPI · steer it down"
        out.append(f"<div class='tile'><div class='lbl'>{e(d['name'])}</div><div class='val'>{val}</div><div class='sub'>{sub}</div>"
                   f"<details><summary>Formula and source</summary><p><b>Question:</b> {e(d.question)}<br><b>Formula:</b> {e(d.formula)}<br>"
                   f"<b>Data:</b> {e(d.data_points)}<br><b>Decision:</b> {e(d.decision)} ({e(d.decider)}, {e(d.rhythm)})<br>"
                   f"<b>Source:</b> Allreal.db › kpi_results, calculated in 03_curated.ipynb</p></details></div>")
    return "<div class='tiles'>" + "".join(out) + "</div>"


def table(df, cols, names=None):
    head = "".join(f"<th>{e(n)}</th>" for n in (names or cols))
    body = "".join("<tr>" + "".join(f"<td>{e(r[c])}</td>" for c in cols) + "</tr>" for _, r in df.iterrows())
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def stacking(bid):
    u = uf[uf.building_id == bid].copy()
    trig = ew.set_index("unit_id").trigger
    rows = []
    for s in sorted(u.storey.unique(), reverse=True):
        cells = "".join(
            f"<div class='cell' style='flex:{r.bim_area_m2};background:{COLORS[trig.get(r.unit_id, 'Secured')]}' title='{e(r.unit_id)} · {e(trig.get(r.unit_id, 'Secured'))}'>"
            f"{e(r.unit_id.split('.')[2])}<br><small>{r.bim_area_m2:g} m² · {e(trig.get(r.unit_id, 'Secured'))}</small></div>"
            for _, r in u[u.storey == s].sort_values("unit_id").iterrows())
        rows.append(f"<div class='row'><div class='st'>{e(s)}</div>{cells}</div>")
    return "<div class='stack'>" + "".join(rows) + "</div>"


pk = K[K.scope == "Portfolio"].set_index("kpi_id").value
a = ew[ew.priority == "A"]
parts = [f"<h1>{chf(pk.K00)} of annual rent is at risk within 24 months – {len(a)} units need action, the first by {a.action_deadline.min()[:10]}</h1>",
         f"<p class='meta'>Portfolio · {len(T['BUILDING'])} buildings · {len(uf)} units · data as of {snap} · offline snapshot of the Streamlit cockpit</p>",
         tiles("Portfolio"),
         f"<h2>{len(a)} units need action now – {chf(a.rent_at_risk_24m_chf.sum())} of annual rent</h2>",
         "<p class='meta'>A = vacant, notice received or lease end ≤ 12 months · B = lease end in 12–24 months · ranked by rent at risk</p>",
         table(ew.assign(lease_end=ew.lease_end.str[:10], action_deadline=ew.action_deadline.str[:10], rent=ew.rent_at_risk_24m_chf.map(chf)),
               ["rank", "priority", "trigger", "unit_id", "use", "bim_area_m2", "lease_end", "rent", "action", "action_deadline", "asset_manager"],
               ["#", "Prio", "Trigger", "Unit", "Use", "m²", "Lease end", "Rent at risk/yr", "Action", "Deadline", "Owner"])]
for bid, b in T["BUILDING"].set_index("building_id").iterrows():
    kb = K[K.scope == bid].set_index("kpi_id").value
    ub = uf[uf.building_id == bid]
    parts.append(f"<details class='bld'><summary><b>{e(bid)}</b> · {e(b['name'])}, {e(b.location)} · {chf(kb.K00)} at risk · vacancy {kb.K01:.2f} %</summary>"
                 + tiles(bid) + "<h3>Stacking plan: where vacancy and expiring leases sit</h3>" + stacking(bid)
                 + "<h3>Units (click a unit for its rooms)</h3>"
                 + "".join(f"<details class='unit'><summary>{e(r.unit_id)} · {e(r.use)} · {r.bim_area_m2:g} m² · {e(r.occupancy_status)} · lease end {e(str(r.lease_end)[:10])} · rent at risk {chf(r.rent_at_risk_24m_chf)}</summary>"
                           + table(T["ROOM"][T["ROOM"].unit_id == r.unit_id], ["room_id", "sia416", "net_area_m2", "ifc_global_id"], ["Room", "SIA 416", "m²", "IFC GlobalId"])
                           + f"<p class='meta'>Lease area {e(r.agreed_area_m2)} m² · rent CHF {e(r.rent_per_m2)}/m² · market CHF {r.market_rent_m2:g}/m² · owner {e(r.asset_manager)}</p></details>"
                           for _, r in ub.iterrows())
                 + "</details>")
parts += [f"<h2>Data quality: {(q.outcome == 'PASS').sum()} publication checks pass, {(q.outcome == 'WARN').sum()} known exception(s) published</h2>",
          table(q, ["check_id", "dimension", "rule", "outcome", "unit_id", "evidence", "owner"]),
          "<h3>Intake decisions</h3>", table(T["intake_log"], ["drop", "snapshot_date", "rows", "blocking", "warnings", "decision", "decided_by"]),
          "<p class='meta'>Rent roll, finance and market data are synthetic. Targets are student proposals, not Allreal guidance. "
          "Generated by build_cockpit.py from Allreal.db.</p>"]
CSS = """body{font-family:Inter,Arial,sans-serif;color:#14213D;max-width:1200px;margin:24px auto;padding:0 16px}
h1{font-size:1.7rem}h2{font-size:1.3rem;margin-top:32px}h3{font-size:1.05rem}.meta{color:#5F6B7A;font-size:.85rem}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:16px 0}.tile{border:1px solid #E4E4E1;border-radius:8px;padding:12px}
.lbl{font-size:.85rem;color:#5F6B7A}.val{font-size:1.8rem;font-weight:600}.sub{font-size:.8rem}.ok{color:#1E7B4F;font-weight:600}.bad{color:#B42318;font-weight:600}
details p{font-size:.8rem}table{border-collapse:collapse;width:100%;font-size:.8rem;margin:8px 0}th,td{border-bottom:1px solid #E4E4E1;padding:4px 6px;text-align:left}
th{background:#F4F5F2}.bld{border:1px solid #E4E4E1;border-radius:8px;padding:10px;margin:10px 0}.bld>summary{cursor:pointer;font-size:1rem}
.unit summary{cursor:pointer;font-size:.85rem}.stack .row{display:flex;gap:3px;margin:3px 0}.st{width:50px;font-size:.8rem;align-self:center}
.cell{padding:8px;border-radius:4px;font-size:.8rem;text-align:center;color:#14213D}"""
OUT.write_text(f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Allreal · Asset management cockpit · {snap}</title>"
               f"<style>{CSS}</style></head><body>{''.join(parts)}</body></html>", encoding="utf-8")
print(f"cockpit written: {OUT.name} · snapshot {snap} · rent at risk {chf(pk.K00)} · vacancy {pk.K01:.2f} %")
