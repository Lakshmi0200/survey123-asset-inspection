"""
Generate sample submitted Survey123 responses (as GeoJSON) so the automation
runs offline, without needing a published survey. Simulates roadside asset
inspections around Raleigh, NC. All data is synthetic.
"""
import json, random
random.seed(31)

BASE_LAT, BASE_LON = 35.7796, -78.6382   # Raleigh, NC
asset_types = ["sign", "signal", "guardrail", "marker", "culvert"]
conditions = ["good", "fair", "poor", "failed"]
inspectors = ["J. Alvarez", "M. Chen", "T. Boone"]
defects = ["", "Faded / low reflectivity", "Bent post", "Vegetation obstruction",
           "Cracked", "Rust / corrosion", "Partially collapsed", "Missing bolts"]

prefix = {"sign": "SGN", "signal": "SIG", "guardrail": "GDR", "marker": "MRK", "culvert": "CLV"}

features = []
for i in range(32):
    t = random.choice(asset_types)
    cond = random.choices(conditions, weights=[0.45, 0.30, 0.18, 0.07])[0]
    # priority correlates with condition
    pr = {"good": random.randint(1, 2), "fair": random.randint(2, 3),
          "poor": random.randint(3, 5), "failed": random.randint(4, 5)}[cond]
    lat = round(BASE_LAT + random.uniform(-0.05, 0.05), 5)
    lon = round(BASE_LON + random.uniform(-0.06, 0.06), 5)
    defect = "" if cond == "good" else random.choice(defects[1:])
    features.append({
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "objectid": 1000 + i,
            "asset_id": f"RAL-{prefix[t]}-{random.randint(100, 999)}",
            "asset_type": t,
            "condition": cond,
            "priority": pr,
            "defect": defect,
            "inspector": random.choice(inspectors),
            "date": f"2026-06-{random.randint(1,28):02d}",
        },
    })

fc = {"type": "FeatureCollection", "features": features}
with open("data/inspection_responses.geojson", "w") as f:
    json.dump(fc, f, indent=1)
print(f"Wrote data/inspection_responses.geojson with {len(features)} inspections")
