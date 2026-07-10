"""
Survey123 Response Automation
-----------------------------
Automates the work that comes AFTER a Survey123 field crew submits data:
pulls the responses, runs QA/QC, screens for assets that need repair, and
writes a clean report. This is the piece that turns raw field submissions
into something an operations team can act on.

Data source:
  - Live: the survey's hosted feature layer in ArcGIS Online (ArcGIS API for
    Python). See fetch_from_arcgis() -- needs your login + the layer item id.
  - Offline: a cached GeoJSON of sample responses (default), so it always runs.

Run:
    python analyze_responses.py
"""

import json
import pandas as pd

CACHE = "data/inspection_responses.geojson"

CONDITION_ORDER = {"good": 0, "fair": 1, "poor": 2, "failed": 3}
REQUIRED = ["asset_id", "asset_type", "condition", "inspector"]


def load_cached():
    with open(CACHE) as f:
        fc = json.load(f)
    rows = []
    for feat in fc["features"]:
        p = dict(feat["properties"])
        p["lon"], p["lat"] = feat["geometry"]["coordinates"][:2]
        rows.append(p)
    return pd.DataFrame(rows)


def fetch_from_arcgis(item_id, username=None, password=None):
    """
    Optional live path: pull responses from the Survey123 hosted feature layer.
    Requires the ArcGIS API for Python and the survey's feature-layer item id.

        from arcgis.gis import GIS
        gis = GIS('https://www.arcgis.com', username, password)
        layer = gis.content.get(item_id).layers[0]
        sdf = layer.query(where='1=1', out_sr=4326).sdf
        return sdf
    """
    from arcgis.gis import GIS
    gis = GIS("https://www.arcgis.com", username, password) if username else GIS()
    layer = gis.content.get(item_id).layers[0]
    return layer.query(where="1=1", out_sr=4326).sdf


# ----------------------------------------------------------------------
# QA/QC + screening
# ----------------------------------------------------------------------
def qa_qc(df):
    issues = []
    for col in REQUIRED:
        missing = df[col].isna() | (df[col].astype(str).str.strip() == "")
        if missing.any():
            issues.append(f"{missing.sum()} record(s) missing '{col}'")
    dupes = df["asset_id"].duplicated().sum()
    if dupes:
        issues.append(f"{dupes} duplicate asset_id(s)")
    bad_priority = ~df["priority"].between(1, 5)
    if bad_priority.any():
        issues.append(f"{bad_priority.sum()} record(s) with priority outside 1-5")
    return issues


def screen(df):
    """Flag assets that need attention: Poor/Failed condition or priority >= 4."""
    df = df.copy()
    df["needs_repair"] = (df["condition"].isin(["poor", "failed"])) | (df["priority"] >= 4)
    df["severity"] = df["condition"].map(CONDITION_ORDER).fillna(0)
    return df.sort_values(["needs_repair", "severity", "priority"],
                          ascending=[False, False, False]).reset_index(drop=True)


def summarize(df):
    print("=" * 58)
    print("SURVEY123 ROADSIDE ASSET INSPECTION - AUTOMATED REPORT")
    print("=" * 58)
    print(f"Total inspections submitted : {len(df)}")
    print(f"Distinct inspectors         : {df['inspector'].nunique()}")

    print("\nBy asset type:")
    for t, n in df["asset_type"].value_counts().items():
        print(f"  {t:10s} {n}")

    print("\nBy condition:")
    for c in ["good", "fair", "poor", "failed"]:
        print(f"  {c:8s} {int((df['condition'] == c).sum())}")

    repair = df[df["needs_repair"]]
    print(f"\nAssets flagged for repair   : {len(repair)}")
    for r in repair.itertuples():
        print(f"  [{r.condition.upper():6s} p{r.priority}] {r.asset_id} "
              f"({r.asset_type}) - {r.defect or 'no defect noted'}")
    print("=" * 58)


def main():
    print("Loading Survey123 responses (cached sample)...")
    df = load_cached()
    print(f"  {len(df)} responses loaded.\n")

    issues = qa_qc(df)
    print("QA/QC:")
    if issues:
        for i in issues:
            print(f"  - {i}")
    else:
        print("  All required fields present, no duplicates, priorities valid.")
    print()

    df = screen(df)
    summarize(df)

    df.to_csv("inspection_report.csv", index=False)
    df[df["needs_repair"]].to_csv("repair_worklist.csv", index=False)
    print("\nWrote inspection_report.csv and repair_worklist.csv")


if __name__ == "__main__":
    main()
