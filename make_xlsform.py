"""
Build the Survey123 form definition as an XLSForm (.xlsx).
This is the real, publishable form authors use in Survey123 Connect:
a 'survey' sheet (questions), a 'choices' sheet (dropdown options),
and a 'settings' sheet (form metadata).
"""
from openpyxl import Workbook

wb = Workbook()

# ---------------- survey sheet ----------------
ws = wb.active
ws.title = "survey"
ws.append(["type", "name", "label", "required", "hint", "appearance"])
rows = [
    ["start", "start", "", "", "", ""],
    ["end", "end", "", "", "", ""],
    ["geopoint", "location", "Asset Location", "yes", "Tap the map or use GPS", ""],
    ["select_one asset_type", "asset_type", "Asset Type", "yes", "", "minimal"],
    ["text", "asset_id", "Asset ID", "yes", "e.g. RAL-SGN-0142", ""],
    ["select_one condition", "condition", "Condition", "yes", "", ""],
    ["integer", "priority", "Repair Priority (1-5)", "", "1 = low, 5 = urgent", ""],
    ["text", "defect", "Observed Defect", "", "", "multiline"],
    ["image", "photo", "Photo", "", "", ""],
    ["text", "inspector", "Inspector Name", "yes", "", ""],
]
for r in rows:
    ws.append(r)

# ---------------- choices sheet ----------------
wc = wb.create_sheet("choices")
wc.append(["list_name", "name", "label"])
choices = [
    ["asset_type", "sign", "Road Sign"],
    ["asset_type", "signal", "Traffic Signal"],
    ["asset_type", "guardrail", "Guardrail"],
    ["asset_type", "marker", "Pavement Marker"],
    ["asset_type", "culvert", "Culvert"],
    ["condition", "good", "Good"],
    ["condition", "fair", "Fair"],
    ["condition", "poor", "Poor"],
    ["condition", "failed", "Failed"],
]
for r in choices:
    wc.append(r)

# ---------------- settings sheet ----------------
wsx = wb.create_sheet("settings")
wsx.append(["form_title", "form_id", "instance_name"])
wsx.append(["Roadside Asset Inspection", "roadside_asset_inspection", "concat(${asset_id}, ' - ', ${condition})"])

wb.save("survey/roadside_asset_inspection.xlsx")
print("Wrote survey/roadside_asset_inspection.xlsx")
