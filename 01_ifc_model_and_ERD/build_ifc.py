"""Generate the IFC4 models of the synthetic Allreal pilot portfolio (Group 1).

One IFC file per building, as an owner receives them from different projects:

  ALL-001  Zurich, commercial (unchanged from Homework 3): 3 storeys, 40 x 25 m,
           four 225 m2 units and one 100 m2 corridor per storey. EG00 retail,
           OG01-OG02 office. One room per unit.
  ALL-002  Zurich Nord, office: 4 storeys, 36 x 20 m, four units per storey,
           each unit = open office + meeting room (two IfcSpaces per unit).
  ALL-003  Geneva, mixed use: 3 storeys, 40 x 22.5 m, EG00 three retail units,
           OG01-OG02 two office units each, units of one to three rooms.

Prompt used (Session 3 workflow, sketch + prompt -> script -> IFC -> check):
  "Write an IfcOpenShell script that creates one IfcBuilding per entry of a
   layout table, with IfcBuildingStorey elevations, one IfcSpace per room named
   Building.Storey.Unit.Room, Pset_Allreal_REC (SIA416, Rentable, Use) and
   Qto_SpaceBaseQuantities.NetFloorArea = length x width. Corridors get unit 000."

The checks at the end derive their expected values from the layout table,
not from typed constants, so a changed layout is checked the same way.
Run:  python build_ifc.py   (from 01_ifc_model_and_ERD)
"""
from pathlib import Path
import uuid
import numpy as np
import ifcopenshell, ifcopenshell.api, ifcopenshell.guid, ifcopenshell.util.element as ue
import ifcopenshell.validate

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "ifc"
STOREY_H = 3.5

# GlobalIds of the Homework 3 model, kept so that ALL-001 rooms keep their identity.
FIXED_GLOBALIDS = {
    "ALL-001.EG00.000.01": "0$JszbYcfD6uK0fs2Y8Kcq", "ALL-001.EG00.U01.01": "0NjdAaSwL0NvjnIaAuLko0",
    "ALL-001.EG00.U02.01": "3VcXQZGzz1AB039Y$whLR7", "ALL-001.EG00.U03.01": "1cBhy$hrfAXvI7eEVxULcn",
    "ALL-001.EG00.U04.01": "0P$TNW$E10GPw7C88gpqJY", "ALL-001.OG01.000.01": "1i9aqXDdr9r9_JLv1LApup",
    "ALL-001.OG01.U01.01": "2THMG$tar8EAlIegspp6O5", "ALL-001.OG01.U02.01": "3Mdx4ypbH2Xwjhzdd$DeK6",
    "ALL-001.OG01.U03.01": "0uJIfzVHTDF9AK2rfHLoMC", "ALL-001.OG01.U04.01": "3V4MULoHPBQPfKJNx$uOYb",
    "ALL-001.OG02.000.01": "2BoSrKS1v5fQ43Uj2h_JiJ", "ALL-001.OG02.U01.01": "3NWniUwi5FquO9LLb1iASA",
    "ALL-001.OG02.U02.01": "3VwZ9gNpL8u8DpPtX$Om$J", "ALL-001.OG02.U03.01": "3rOLfJUu1C5vA992GBKqV9",
    "ALL-001.OG02.U04.01": "0yOIQ5HGr2tfP$jFGOd0GC",
}


def stable_guid(name: str) -> str:
    """Deterministic GlobalId: the same name gives the same id on every rebuild (rooms, storeys, building)."""
    return FIXED_GLOBALIDS.get(name) or ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, f"allreal-rec/{name}").hex)


# Layout table: building -> storeys -> rooms (unit, room, long name, x, y, dx, dy, SIA416, rentable, use)
def r(unit, room, name, x, y, dx, dy, sia="HNF", rentable=True, use=None):
    return dict(unit=unit, room=room, name=name, x=x, y=y, dx=dx, dy=dy, sia=sia, rentable=rentable, use=use)


def corridor(x, y, dx, dy):
    return r("000", "01", "Corridor", x, y, dx, dy, "VF", False, "Circulation")


def all001_storey(use):
    return [r(u, "01", f"{use} {u}", x, y, 20, 11.25, use=use)
            for u, x, y in [("U01", 0, 0), ("U02", 20, 0), ("U03", 0, 13.75), ("U04", 20, 13.75)]] + [corridor(0, 11.25, 40, 2.5)]


def all002_storey():
    rooms = []
    for u, y in [("U01", 0), ("U03", 11.5)]:     # 170 m2 units: open office 16 m + meeting 4 m wide
        rooms += [r(u, "01", f"Open office {u}", 0, y, 16, 8.5, use="Office"), r(u, "02", f"Meeting {u}", 16, y, 4, 8.5, use="Office")]
    for u, y in [("U02", 0), ("U04", 11.5)]:     # 136 m2 units: open office 12 m + meeting 4 m wide
        rooms += [r(u, "01", f"Open office {u}", 20, y, 12, 8.5, use="Office"), r(u, "02", f"Meeting {u}", 32, y, 4, 8.5, use="Office")]
    return rooms + [corridor(0, 8.5, 36, 3)]


def all003_ground():
    return [r("U01", "01", "Sales U01", 0, 0, 20, 12, use="Retail"), r("U01", "02", "Storage U01", 20, 0, 4, 12, use="Retail"),
            r("U02", "01", "Sales U02", 24, 0, 16, 12, use="Retail"), r("U03", "01", "Sales U03", 0, 14.5, 40, 8, use="Retail"),
            corridor(0, 12, 40, 2.5)]


def all003_upper():
    return [r("U01", "01", "Office U01 A", 0, 0, 16, 12, use="Office"), r("U01", "02", "Office U01 B", 16, 0, 16, 12, use="Office"),
            r("U01", "03", "Meeting U01", 32, 0, 8, 12, use="Office"), r("U02", "01", "Office U02 A", 0, 14.5, 24, 8, use="Office"),
            r("U02", "02", "Office U02 B", 24, 14.5, 16, 8, use="Office"), corridor(0, 12, 40, 2.5)]


BUILDINGS = {
    "ALL-001": dict(long_name="Allreal Commercial Property", site="Zurich",
                    storeys=[("EG00", 0.0, all001_storey("Retail")), ("OG01", 3.5, all001_storey("Office")), ("OG02", 7.0, all001_storey("Office"))]),
    "ALL-002": dict(long_name="Office Building Zurich Nord", site="Zurich",
                    storeys=[(f"{c}", z, all002_storey()) for c, z in [("EG00", 0.0), ("OG01", 3.5), ("OG02", 7.0), ("OG03", 10.5)]]),
    "ALL-003": dict(long_name="Mixed-Use Building Geneva", site="Geneva",
                    storeys=[("EG00", 0.0, all003_ground()), ("OG01", 4.0, all003_upper()), ("OG02", 7.5, all003_upper())]),
}


def build(bid, spec):
    model = ifcopenshell.file(schema="IFC4")
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="Allreal REC Group 1")
    ifcopenshell.api.run("unit.assign_unit", model)
    ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body = ifcopenshell.api.run("context.add_context", model, context_type="Model", context_identifier="Body",
                                target_view="MODEL_VIEW", parent=ctx)
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name=spec["site"])
    bldg = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name=bid)
    bldg.LongName = spec["long_name"]
    project.GlobalId, site.GlobalId, bldg.GlobalId = (stable_guid(f"{bid}#project"), stable_guid(f"{bid}#site"),
                                                      stable_guid(f"{bid}#building"))
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[bldg])

    def place(obj, x, y, z):
        m = np.eye(4); m[0][3], m[1][3], m[2][3] = x, y, z
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=obj, matrix=m)

    for code, z, rooms in spec["storeys"]:
        st = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name=f"{bid}.{code}")
        st.Elevation = z
        st.GlobalId = stable_guid(f"{bid}.{code}#storey")
        ifcopenshell.api.run("aggregate.assign_object", model, relating_object=bldg, products=[st])
        for rm in rooms:
            name = f"{bid}.{code}.{rm['unit']}.{rm['room']}"
            sp = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSpace", name=name)
            sp.LongName = rm["name"]
            sp.GlobalId = stable_guid(name)
            ifcopenshell.api.run("aggregate.assign_object", model, relating_object=st, products=[sp])
            place(sp, rm["x"], rm["y"], z)
            rep = ifcopenshell.api.run("geometry.add_wall_representation", model, context=body, length=rm["dx"],
                                       height=STOREY_H, thickness=rm["dy"])
            ifcopenshell.api.run("geometry.assign_representation", model, product=sp, representation=rep)
            pset = ifcopenshell.api.run("pset.add_pset", model, product=sp, name="Pset_Allreal_REC")
            ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties={"SIA416": rm["sia"], "Rentable": rm["rentable"], "Use": rm["use"]})
            qto = ifcopenshell.api.run("pset.add_qto", model, product=sp, name="Qto_SpaceBaseQuantities")
            ifcopenshell.api.run("pset.edit_qto", model, qto=qto, properties={"NetFloorArea": round(rm["dx"] * rm["dy"], 2), "Height": STOREY_H})
    out = OUT_DIR / f"Allreal_{bid}.ifc"
    model.write(str(out))
    return out


def check(bid, spec, path):
    """Expected values come from the layout table, so the checks hold for any layout."""
    rooms = [(f"{bid}.{c}.{rm['unit']}.{rm['room']}", rm) for c, _, rs in spec["storeys"] for rm in rs]
    exp_net = sum(rm["dx"] * rm["dy"] for _, rm in rooms)
    exp_rent = sum(rm["dx"] * rm["dy"] for _, rm in rooms if rm["rentable"])
    m = ifcopenshell.open(str(path))
    spaces = m.by_type("IfcSpace")
    area = lambda s: ue.get_psets(s)["Qto_SpaceBaseQuantities"]["NetFloorArea"]
    props = lambda s: ue.get_psets(s)["Pset_Allreal_REC"]
    names_ok = all(len(s.Name.split(".")) == 4 and s.Name.startswith(bid + ".") for s in spaces)
    logger = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(m, logger)
    return [
        ("Schema is IFC4", m.schema == "IFC4"),
        (f"One building {bid}", [b.Name for b in m.by_type("IfcBuilding")] == [bid]),
        (f"{len(spec['storeys'])} storeys with elevation", len(m.by_type("IfcBuildingStorey")) == len(spec["storeys"])
         and all(s.Elevation is not None for s in m.by_type("IfcBuildingStorey"))),
        (f"{len(rooms)} IfcSpaces", len(spaces) == len(rooms)),
        ("Every name follows Building.Storey.Unit.Room", names_ok),
        ("GlobalIds unique and stable", len({s.GlobalId for s in spaces}) == len(spaces)
         and all(s.GlobalId == stable_guid(s.Name) for s in spaces)),
        (f"Net floor area {exp_net:,.0f} m2", abs(sum(area(s) for s in spaces) - exp_net) < 0.01),
        (f"Rentable area {exp_rent:,.0f} m2", abs(sum(area(s) for s in spaces if props(s)["Rentable"]) - exp_rent) < 0.01),
        ("Corridors (VF) are never rentable", all(not props(s)["Rentable"] for s in spaces if props(s)["SIA416"] == "VF")),
        ("IFC4 schema validation: zero errors", len(logger.statements) == 0),
    ]


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_ok = True
    for bid, spec in BUILDINGS.items():
        path = build(bid, spec)
        results = check(bid, spec, path)
        for name, ok in results:
            print(f"{'PASS' if ok else 'FAIL'} {bid} {name}")
        all_ok &= all(ok for _, ok in results)
        print(f"{sum(ok for _, ok in results)}/{len(results)} checks passed · written {path.relative_to(ROOT)}\n")
    assert all_ok, "IFC checks failed"
