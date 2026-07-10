# Survey123 Roadside Asset Inspection + Automated Reporting

A complete Survey123 field-data-collection project with a Python automation
layer. A field crew inspects roadside assets (signs, signals, guardrails,
markers, culverts) using a Survey123 form; a Python script then pulls the
submitted responses, runs QA/QC, screens for assets that need repair, and
produces a clean report for the operations team.

> Built as a demonstration with synthetic sample data (near Raleigh, NC).
> The form is a real, publishable Survey123 XLSForm; the automation uses pandas
> and (optionally) the ArcGIS API for Python.

## Why this is useful
Survey123 makes it easy to *collect* field data, but the value comes from what
happens next: validating it, finding the assets that need attention, and getting
that worklist to the right people. This project automates that follow-up step,
turning raw submissions into a prioritized repair worklist.

## What's included
```
.
├── survey/
│   └── roadside_asset_inspection.xlsx   # the Survey123 form (XLSForm)
├── analyze_responses.py                 # QA/QC + repair screening + report
├── make_xlsform.py                      # regenerates the form definition
├── make_sample_responses.py             # regenerates the sample responses
├── data/
│   └── inspection_responses.geojson     # 32 sample submitted inspections
├── LICENSE
└── README.md
```

## The form
The `survey/roadside_asset_inspection.xlsx` is an XLSForm with the three standard
Survey123 sheets:
- **survey** - the questions: GPS location, asset type, asset ID, condition,
  repair priority, defect notes, photo, inspector
- **choices** - dropdown options (asset types, condition ratings)
- **settings** - the form title and id

Open it in **Survey123 Connect** and publish to ArcGIS Online to create a live,
fillable form for phones and tablets.

## The automation
`analyze_responses.py`:
1. Loads the submitted responses (cached sample by default).
2. Runs **QA/QC** - checks required fields, duplicate asset IDs, valid priorities.
3. **Screens for repairs** - flags any asset in Poor/Failed condition or with
   priority >= 4.
4. Prints a summary (counts by type and condition) and writes
   `inspection_report.csv` plus a prioritized `repair_worklist.csv`.

### Run it
```bash
python3 -m venv venv && source venv/bin/activate
pip install pandas openpyxl
python analyze_responses.py
```

### Connect it to a live survey (optional)
`analyze_responses.py` includes `fetch_from_arcgis()`, which pulls responses
straight from the survey's hosted feature layer using the **ArcGIS API for
Python**. Provide your ArcGIS Online login and the feature-layer item id, and the
same QA/QC and reporting runs on live field data.

## Regenerate the sample data (optional)
```bash
python make_xlsform.py
python make_sample_responses.py
```

## License
MIT. Sample data is synthetic and for demonstration only.
