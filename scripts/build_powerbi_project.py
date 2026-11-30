import json
import os
import uuid

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sm_dir = os.path.join(base_dir, "FordGoBike_BI.SemanticModel")
rep_dir = os.path.join(base_dir, "FordGoBike_BI.Report")
res_dir = os.path.join(rep_dir, "StaticResources", "RegisteredResources")
csv_file = os.path.join(base_dir, "fordgobike_cleaned.csv")

os.makedirs(sm_dir, exist_ok=True)
os.makedirs(res_dir, exist_ok=True)

# 1. Custom Blue Corporate Power BI Theme JSON (inspired by image-2)
theme = {
    "name": "FordGoBikeBlueTheme",
    "dataColors": [
        "#0078D4", "#0E2C8A", "#F97316", "#E11D48", "#7C3AED",
        "#0284C7", "#10B981", "#F59E0B", "#EC4899", "#14B8A6"
    ],
    "foreground": "#0F172A",
    "foregroundNeutralSecondary": "#334155",
    "foregroundNeutralTertiary": "#94A3B8",
    "background": "#FFFFFF",
    "backgroundLight": "#EFF6FF",
    "backgroundNeutral": "#DBEAFE",
    "tableAccent": "#0078D4",
    "good": "#10B981",
    "neutral": "#F59E0B",
    "bad": "#EF4444",
    "maximum": "#DC2626",
    "center": "#F1F5F9",
    "minimum": "#0E7490",
    "textClasses": {
        "callout": {"fontSize": 24, "fontFace": "Segoe UI Bold", "color": "#0F172A"},
        "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
        "header": {"fontSize": 10, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
        "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#334155"}
    },
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                "border": [{"show": True, "color": {"solid": {"color": "#BFDBFE"}}, "radius": 10}],
                "title": [{"show": True, "fontColor": {"solid": {"color": "#0B3B78"}}, "fontSize": 11, "fontFamily": "Segoe UI Semibold"}]
            }
        },
        "page": {
            "*": {
                "background": [{"color": {"solid": {"color": "#0078D4"}}, "transparency": 0}]
            }
        },
        "card": {
            "*": {
                "labels": [{"color": {"solid": {"color": "#0B3B78"}}, "fontSize": 22, "fontFamily": "Segoe UI Bold", "labelDisplayUnits": 1}],
                "categoryLabels": [{"show": False}],
                "title": [{"show": True, "alignment": "Center", "fontColor": {"solid": {"color": "#0F172A"}}, "fontSize": 10, "fontFamily": "Segoe UI Bold"}]
            }
        },
        "slicer": {
            "*": {
                "general": [{"responsive": False}],
                "header": [{"show": True, "fontColor": {"solid": {"color": "#FFFFFF"}}, "textSize": 9, "fontFamily": "Segoe UI Semibold"}],
                "items": [{"fontColor": {"solid": {"color": "#FFFFFF"}}, "background": {"solid": {"color": "#0E468F"}}, "textSize": 9, "fontFamily": "Segoe UI"}]
            }
        },
        "pivotTable": {
            "*": {
                "subtotals": [{"rowSubtotals": False, "columnSubtotals": False}],
                "grid": [{"gridVertical": True, "gridHorizontal": True, "outlineColor": {"solid": {"color": "#FFFFFF"}}}],
                "columnHeaders": [{"fontSize": 9, "alignment": "Center", "backColor": {"solid": {"color": "#0B3B78"}}, "fontColor": {"solid": {"color": "#FFFFFF"}}}],
                "rowHeaders": [{"fontSize": 9, "backColor": {"solid": {"color": "#EFF6FF"}}, "fontColor": {"solid": {"color": "#0F172A"}}}],
                "values": [{"fontSize": 10, "alignment": "Center"}]
            }
        }
    }
}

with open(os.path.join(res_dir, "FordGoBikeTheme.json"), "w", encoding="utf-8") as f:
    json.dump(theme, f, indent=2)

# 2. Root .pbip & definition pointers
pbip = {
    "version": "1.0",
    "artifacts": [
        {"report": {"path": "FordGoBike_BI.Report"}}
    ],
    "settings": {"enableAutoRecovery": True}
}
with open(os.path.join(base_dir, "FordGoBike_BI.pbip"), "w", encoding="utf-8") as f:
    json.dump(pbip, f, indent=2)

pbism = {"version": "1.0", "settings": {}}
with open(os.path.join(sm_dir, "definition.pbism"), "w", encoding="utf-8") as f:
    json.dump(pbism, f, indent=2)

pbir = {
    "version": "1.0",
    "datasetReference": {
        "byPath": {"path": "../FordGoBike_BI.SemanticModel"},
        "byConnection": None
    }
}
with open(os.path.join(rep_dir, "definition.pbir"), "w", encoding="utf-8") as f:
    json.dump(pbir, f, indent=2)

# 3. Semantic Model (model.bim)
var_list_dax = (
    'DATATABLE(\n'
    '    "Variabel", STRING,\n'
    '    "Urutan", INTEGER,\n'
    '    {\n'
    '        {"Durasi (dtk)", 1},\n'
    '        {"Jarak (km)", 2},\n'
    '        {"Kecepatan (km/j)", 3},\n'
    '        {"Round-Trip", 4},\n'
    '        {"Tahun Lahir", 5},\n'
    '        {"Subscriber", 6},\n'
    '        {"Pria", 7},\n'
    '        {"Program BSFA", 8},\n'
    '        {"Latitude", 9},\n'
    '        {"Longitude", 10},\n'
    '        {"Bike ID", 11}\n'
    '    }\n'
    ')'
)

csv_m_path = csv_file.replace("\\", "\\\\")

model_bim = {
    "name": "FordGoBike_BI",
    "compatibilityLevel": 1550,
    "model": {
        "culture": "en-US",
        "dataAccessOptions": {
            "legacyRedirects": True,
            "returnErrorValuesAsNull": True
        },
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "annotations": [
            {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
            {"name": "PBIDesktopVersion", "value": "2.140.1577.0 (25.02)"}
        ],
        "tables": [
            {
                "name": "fordgobike_cleaned",
                "columns": [
                    {"name": "duration_sec", "dataType": "int64", "sourceColumn": "duration_sec", "formatString": "#,0", "summarizeBy": "sum"},
                    {"name": "start_time", "dataType": "string", "sourceColumn": "start_time"},
                    {"name": "end_time", "dataType": "string", "sourceColumn": "end_time"},
                    {"name": "start_station_id", "dataType": "string", "sourceColumn": "start_station_id"},
                    {"name": "start_station_name", "dataType": "string", "sourceColumn": "start_station_name"},
                    {"name": "start_station_latitude", "dataType": "double", "sourceColumn": "start_station_latitude", "dataCategory": "Latitude", "summarizeBy": "none"},
                    {"name": "start_station_longitude", "dataType": "double", "sourceColumn": "start_station_longitude", "dataCategory": "Longitude", "summarizeBy": "none"},
                    {"name": "end_station_id", "dataType": "string", "sourceColumn": "end_station_id"},
                    {"name": "end_station_name", "dataType": "string", "sourceColumn": "end_station_name"},
                    {"name": "end_station_latitude", "dataType": "double", "sourceColumn": "end_station_latitude", "dataCategory": "Latitude", "summarizeBy": "none"},
                    {"name": "end_station_longitude", "dataType": "double", "sourceColumn": "end_station_longitude", "dataCategory": "Longitude", "summarizeBy": "none"},
                    {"name": "bike_id", "dataType": "int64", "sourceColumn": "bike_id", "summarizeBy": "none"},
                    {"name": "user_type", "dataType": "string", "sourceColumn": "user_type"},
                    {"name": "member_birth_year", "dataType": "double", "sourceColumn": "member_birth_year", "formatString": "0", "summarizeBy": "none"},
                    {"name": "member_gender", "dataType": "string", "sourceColumn": "member_gender"},
                    {"name": "bike_share_for_all_trip", "dataType": "string", "sourceColumn": "bike_share_for_all_trip"},
                    {
                        "name": "Duration_Min",
                        "type": "calculated",
                        "dataType": "double",
                        "expression": "'fordgobike_cleaned'[duration_sec] / 60",
                        "formatString": "0.00"
                    },
                    {
                        "name": "Duration_Bucket_Order",
                        "type": "calculated",
                        "dataType": "int64",
                        "isHidden": True,
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[duration_sec] <= 300, 1, "
                            "'fordgobike_cleaned'[duration_sec] <= 600, 2, "
                            "'fordgobike_cleaned'[duration_sec] <= 900, 3, "
                            "'fordgobike_cleaned'[duration_sec] <= 1200, 4, 5)"
                        )
                    },
                    {
                        "name": "Duration_Bucket",
                        "type": "calculated",
                        "dataType": "string",
                        "sortByColumn": "Duration_Bucket_Order",
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[duration_sec] <= 300, \"1-5 mnt\", "
                            "'fordgobike_cleaned'[duration_sec] <= 600, \"5-10 mnt\", "
                            "'fordgobike_cleaned'[duration_sec] <= 900, \"10-15 mnt\", "
                            "'fordgobike_cleaned'[duration_sec] <= 1200, \"15-20 mnt\", \"20-25 mnt\")"
                        )
                    },
                    {
                        "name": "Distance_km",
                        "type": "calculated",
                        "dataType": "double",
                        "formatString": "0.00",
                        "expression": (
                            "VAR R = 6371\n"
                            "VAR Lat1 = RADIANS('fordgobike_cleaned'[start_station_latitude])\n"
                            "VAR Lon1 = RADIANS('fordgobike_cleaned'[start_station_longitude])\n"
                            "VAR Lat2 = RADIANS('fordgobike_cleaned'[end_station_latitude])\n"
                            "VAR Lon2 = RADIANS('fordgobike_cleaned'[end_station_longitude])\n"
                            "VAR dLat = Lat2 - Lat1\n"
                            "VAR dLon = Lon2 - Lon1\n"
                            "VAR a = SIN(dLat / 2) ^ 2 + COS(Lat1) * COS(Lat2) * SIN(dLon / 2) ^ 2\n"
                            "RETURN R * 2 * ASIN(MIN(1, SQRT(a)))"
                        )
                    },
                    {
                        "name": "Speed_kmh",
                        "type": "calculated",
                        "dataType": "double",
                        "formatString": "0.00",
                        "expression": "DIVIDE('fordgobike_cleaned'[Distance_km], DIVIDE('fordgobike_cleaned'[duration_sec], 3600), 0)"
                    },
                    {
                        "name": "Is_Round_Trip",
                        "type": "calculated",
                        "dataType": "int64",
                        "expression": "IF('fordgobike_cleaned'[start_station_name] = 'fordgobike_cleaned'[end_station_name], 1, 0)"
                    },
                    {
                        "name": "Region",
                        "type": "calculated",
                        "dataType": "string",
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[start_station_latitude] < 37.55, \"San Jose\", "
                            "'fordgobike_cleaned'[start_station_longitude] > -122.35, \"East Bay\", "
                            "\"San Francisco\")"
                        )
                    },
                    {
                        "name": "Age_2019",
                        "type": "calculated",
                        "dataType": "int64",
                        "expression": "INT(2019 - 'fordgobike_cleaned'[member_birth_year])"
                    },
                    {
                        "name": "Age_Group_Order",
                        "type": "calculated",
                        "dataType": "int64",
                        "isHidden": True,
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[Age_2019] <= 24, 1, "
                            "'fordgobike_cleaned'[Age_2019] <= 34, 2, "
                            "'fordgobike_cleaned'[Age_2019] <= 44, 3, "
                            "'fordgobike_cleaned'[Age_2019] <= 54, 4, 5)"
                        )
                    },
                    {
                        "name": "Age_Group",
                        "type": "calculated",
                        "dataType": "string",
                        "sortByColumn": "Age_Group_Order",
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[Age_2019] <= 24, \"18-24\", "
                            "'fordgobike_cleaned'[Age_2019] <= 34, \"25-34\", "
                            "'fordgobike_cleaned'[Age_2019] <= 44, \"35-44\", "
                            "'fordgobike_cleaned'[Age_2019] <= 54, \"45-54\", \"55+\")"
                        )
                    },
                    {
                        "name": "Bike_ID_Tier_Order",
                        "type": "calculated",
                        "dataType": "int64",
                        "isHidden": True,
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[bike_id] <= 2000, 1, "
                            "'fordgobike_cleaned'[bike_id] <= 4000, 2, "
                            "'fordgobike_cleaned'[bike_id] <= 5500, 3, 4)"
                        )
                    },
                    {
                        "name": "Bike_ID_Tier",
                        "type": "calculated",
                        "dataType": "string",
                        "sortByColumn": "Bike_ID_Tier_Order",
                        "expression": (
                            "SWITCH(TRUE(), "
                            "'fordgobike_cleaned'[bike_id] <= 2000, \"1-2000\", "
                            "'fordgobike_cleaned'[bike_id] <= 4000, \"2001-4000\", "
                            "'fordgobike_cleaned'[bike_id] <= 5500, \"4001-5500\", \"5501+\")"
                        )
                    },
                    {
                        "name": "Is_Subscriber",
                        "type": "calculated",
                        "dataType": "int64",
                        "expression": "IF('fordgobike_cleaned'[user_type] = \"Subscriber\", 1, 0)"
                    },
                    {
                        "name": "Is_Male",
                        "type": "calculated",
                        "dataType": "int64",
                        "expression": "IF('fordgobike_cleaned'[member_gender] = \"Male\", 1, 0)"
                    },
                    {
                        "name": "Is_BSFA",
                        "type": "calculated",
                        "dataType": "int64",
                        "expression": "IF('fordgobike_cleaned'[bike_share_for_all_trip] = \"Yes\", 1, 0)"
                    }
                ],
                "measures": [
                    {"name": "Total Trips", "expression": "COUNTROWS('fordgobike_cleaned')", "formatString": "#,0"},
                    {"name": "Avg Duration (Min)", "expression": "AVERAGE('fordgobike_cleaned'[Duration_Min])", "formatString": "0.00"},
                    {"name": "Median Duration (Min)", "expression": "MEDIAN('fordgobike_cleaned'[Duration_Min])", "formatString": "0.00"},
                    {"name": "Avg Distance (km)", "expression": "AVERAGE('fordgobike_cleaned'[Distance_km])", "formatString": "0.00"},
                    {"name": "Avg Speed (km/h)", "expression": "AVERAGE('fordgobike_cleaned'[Speed_kmh])", "formatString": "0.00"},
                    {
                        "name": "Subscriber Share (%)",
                        "expression": "DIVIDE(CALCULATE([Total Trips], 'fordgobike_cleaned'[user_type] = \"Subscriber\"), [Total Trips], 0)",
                        "formatString": "0.0%"
                    },
                    {
                        "name": "BSFA Adoption (%)",
                        "expression": "DIVIDE(CALCULATE([Total Trips], 'fordgobike_cleaned'[bike_share_for_all_trip] = \"Yes\"), [Total Trips], 0)",
                        "formatString": "0.0%"
                    },
                    {
                        "name": "Round Trip Rate (%)",
                        "expression": "DIVIDE(CALCULATE([Total Trips], 'fordgobike_cleaned'[Is_Round_Trip] = 1), [Total Trips], 0)",
                        "formatString": "0.00%"
                    },
                    {"name": "Active Bikes", "expression": "DISTINCTCOUNT('fordgobike_cleaned'[bike_id])", "formatString": "#,0"},
                    {"name": "Trips per Active Bike", "expression": "DIVIDE([Total Trips], [Active Bikes], 0)", "formatString": "0.0"},
                    {
                        "name": "Station Arrivals",
                        "expression": (
                            "CALCULATE(\n"
                            "    COUNTROWS('fordgobike_cleaned'),\n"
                            "    REMOVEFILTERS('fordgobike_cleaned'[start_station_name]),\n"
                            "    TREATAS(VALUES('fordgobike_cleaned'[start_station_name]), 'fordgobike_cleaned'[end_station_name])\n"
                            ")"
                        ),
                        "formatString": "#,0"
                    },
                    {"name": "Station Net Flow", "expression": "[Station Arrivals] - [Total Trips]", "formatString": "+#,0;-#,0;0"},
                    {
                        "name": "Korelasi Pearson (r)",
                        "formatString": "0.00",
                        "expression": (
                            "VAR SelX = SELECTEDVALUE('VarX'[Variabel])\n"
                            "VAR SelY = SELECTEDVALUE('VarY'[Variabel])\n"
                            "VAR Tbl =\n"
                            "    ADDCOLUMNS(\n"
                            "        'fordgobike_cleaned',\n"
                            "        \"@X\", SWITCH(SelX,\n"
                            "            \"Durasi (dtk)\", 'fordgobike_cleaned'[duration_sec],\n"
                            "            \"Jarak (km)\", 'fordgobike_cleaned'[Distance_km],\n"
                            "            \"Kecepatan (km/j)\", 'fordgobike_cleaned'[Speed_kmh],\n"
                            "            \"Round-Trip\", 'fordgobike_cleaned'[Is_Round_Trip],\n"
                            "            \"Tahun Lahir\", 'fordgobike_cleaned'[member_birth_year],\n"
                            "            \"Subscriber\", 'fordgobike_cleaned'[Is_Subscriber],\n"
                            "            \"Pria\", 'fordgobike_cleaned'[Is_Male],\n"
                            "            \"Program BSFA\", 'fordgobike_cleaned'[Is_BSFA],\n"
                            "            \"Latitude\", 'fordgobike_cleaned'[start_station_latitude],\n"
                            "            \"Longitude\", 'fordgobike_cleaned'[start_station_longitude],\n"
                            "            \"Bike ID\", 'fordgobike_cleaned'[bike_id]\n"
                            "        ),\n"
                            "        \"@Y\", SWITCH(SelY,\n"
                            "            \"Durasi (dtk)\", 'fordgobike_cleaned'[duration_sec],\n"
                            "            \"Jarak (km)\", 'fordgobike_cleaned'[Distance_km],\n"
                            "            \"Kecepatan (km/j)\", 'fordgobike_cleaned'[Speed_kmh],\n"
                            "            \"Round-Trip\", 'fordgobike_cleaned'[Is_Round_Trip],\n"
                            "            \"Tahun Lahir\", 'fordgobike_cleaned'[member_birth_year],\n"
                            "            \"Subscriber\", 'fordgobike_cleaned'[Is_Subscriber],\n"
                            "            \"Pria\", 'fordgobike_cleaned'[Is_Male],\n"
                            "            \"Program BSFA\", 'fordgobike_cleaned'[Is_BSFA],\n"
                            "            \"Latitude\", 'fordgobike_cleaned'[start_station_latitude],\n"
                            "            \"Longitude\", 'fordgobike_cleaned'[start_station_longitude],\n"
                            "            \"Bike ID\", 'fordgobike_cleaned'[bike_id]\n"
                            "        )\n"
                            "    )\n"
                            "VAR MeanX = AVERAGEX(Tbl, [@X])\n"
                            "VAR MeanY = AVERAGEX(Tbl, [@Y])\n"
                            "VAR Num = SUMX(Tbl, ([@X] - MeanX) * ([@Y] - MeanY))\n"
                            "VAR DenX = SUMX(Tbl, ([@X] - MeanX) ^ 2)\n"
                            "VAR DenY = SUMX(Tbl, ([@Y] - MeanY) ^ 2)\n"
                            "VAR Den = SQRT(DenX * DenY)\n"
                            "RETURN IF(NOT ISBLANK(SelX) && NOT ISBLANK(SelY) && Den > 0, DIVIDE(Num, Den), BLANK())"
                        )
                    },
                    {
                        "name": "Korelasi Warna Hex",
                        "expression": (
                            "VAR r = [Korelasi Pearson (r)]\n"
                            "RETURN SWITCH(TRUE(),\n"
                            "    ISBLANK(r), \"#F8FAFC\",\n"
                            "    r >= 0.70, \"#B91C1C\",\n"
                            "    r >= 0.45, \"#DC2626\",\n"
                            "    r >= 0.25, \"#EF4444\",\n"
                            "    r >= 0.10, \"#FCA5A5\",\n"
                            "    r > -0.10, \"#F1F5F9\",\n"
                            "    r > -0.25, \"#BAE6FD\",\n"
                            "    r > -0.45, \"#38BDF8\",\n"
                            "    r > -0.70, \"#0284C7\",\n"
                            "    \"#0E7490\"\n"
                            ")"
                        )
                    },
                    {
                        "name": "Korelasi Teks Warna Hex",
                        "expression": "VAR r = [Korelasi Pearson (r)] RETURN IF(NOT ISBLANK(r) && ABS(r) >= 0.45, \"#FFFFFF\", \"#0F172A\")"
                    }
                ],
                "partitions": [
                    {
                        "name": "fordgobike_cleaned-partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": [
                                "let",
                                f'    Source = Csv.Document(File.Contents("{csv_m_path}"),[Delimiter=",", Columns=16, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                                '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
                                '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"duration_sec", Int64.Type}, {"start_time", type text}, {"end_time", type text}, {"start_station_id", type text}, {"start_station_name", type text}, {"start_station_latitude", type number}, {"start_station_longitude", type number}, {"end_station_id", type text}, {"end_station_name", type text}, {"end_station_latitude", type number}, {"end_station_longitude", type number}, {"bike_id", Int64.Type}, {"user_type", type text}, {"member_birth_year", type number}, {"member_gender", type text}, {"bike_share_for_all_trip", type text}}, "en-US")',
                                "in",
                                '    #"Changed Type"'
                            ]
                        }
                    }
                ]
            },
            {
                "name": "VarX",
                "columns": [
                    {"name": "Variabel", "dataType": "string", "sourceColumn": "Variabel", "sortByColumn": "Urutan"},
                    {"name": "Urutan", "dataType": "int64", "sourceColumn": "Urutan", "isHidden": True}
                ],
                "partitions": [
                    {
                        "name": "VarX-partition",
                        "mode": "import",
                        "source": {"type": "calculated", "expression": var_list_dax}
                    }
                ]
            },
            {
                "name": "VarY",
                "columns": [
                    {"name": "Variabel", "dataType": "string", "sourceColumn": "Variabel", "sortByColumn": "Urutan"},
                    {"name": "Urutan", "dataType": "int64", "sourceColumn": "Urutan", "isHidden": True}
                ],
                "partitions": [
                    {
                        "name": "VarY-partition",
                        "mode": "import",
                        "source": {"type": "calculated", "expression": var_list_dax}
                    }
                ]
            }
        ],
        "relationships": []
    }
}

with open(os.path.join(sm_dir, "model.bim"), "w", encoding="utf-8") as f:
    json.dump(model_bim, f, indent=2)

# 4. Helper functions for PBIR-Legacy visualContainers
def uid():
    return uuid.uuid4().hex[:20]

def lit(val):
    return {"expr": {"Literal": {"Value": val}}}

def col_expr(alias, prop):
    return {"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}

def meas_expr(alias, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}}

def make_container(x, y, z, w, h, tab_order, visual_type, projections, entities, selects, order_by=None, objects=None, vc_objects=None, filters=None, sync_group=None):
    proto = {
        "Version": 2,
        "From": [{"Name": alias, "Entity": ent, "Type": 0} for alias, ent in entities],
        "Select": selects
    }
    if order_by:
        proto["OrderBy"] = order_by

    single_visual = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": proto,
        "drillFilterOtherVisuals": True
    }
    if objects:
        single_visual["objects"] = objects
    if vc_objects:
        single_visual["vcObjects"] = vc_objects
    if sync_group:
        single_visual["syncGroup"] = sync_group

    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab_order}}],
        "singleVisual": single_visual
    }
    return {
        "x": float(x),
        "y": float(y),
        "z": float(z),
        "width": float(w),
        "height": float(h),
        "tabOrder": tab_order,
        "config": json.dumps(cfg),
        "filters": json.dumps(filters if filters is not None else [])
    }

def make_navy_backdrop(x, y, z, w, h, color_hex="#0B3B78"):
    single_visual = {
        "visualType": "textbox",
        "drillFilterOtherVisuals": False,
        "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": ""}]}]}}]},
        "vcObjects": {
            "background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit(f"'{color_hex}'")}}, "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "title": [{"properties": {"show": lit("false")}}]
        }
    }
    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": 999}}],
        "singleVisual": single_visual
    }
    return {"x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h), "tabOrder": 999, "config": json.dumps(cfg), "filters": "[]"}

def make_header_title(x, y, z, w, h, tab_order, title_txt, sub_txt):
    single_visual = {
        "visualType": "textbox",
        "drillFilterOtherVisuals": False,
        "objects": {
            "general": [{
                "properties": {
                    "paragraphs": [
                        {"textRuns": [{"value": title_txt, "textStyle": {"fontWeight": "bold", "fontSize": "16.5pt", "color": "#FFFFFF"}}]},
                        {"textRuns": [{"value": sub_txt, "textStyle": {"fontSize": "8.5pt", "color": "#BFDBFE"}}]}
                    ]
                }
            }]
        },
        "vcObjects": {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "title": [{"properties": {"show": lit("false")}}]
        }
    }
    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab_order}}],
        "singleVisual": single_visual
    }
    return {
        "x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h),
        "tabOrder": tab_order, "config": json.dumps(cfg), "filters": "[]"
    }

def make_logo_image(x, y, z, w, h, tab_order, item_name="ford_logo.png"):
    single_visual = {
        "visualType": "image",
        "drillFilterOtherVisuals": False,
        "objects": {
            "general": [{
                "properties": {
                    "imageUrl": {
                        "expr": {
                            "ResourcePackageItem": {
                                "PackageName": "RegisteredResources",
                                "PackageType": 1,
                                "ItemName": item_name
                            }
                        }
                    }
                }
            }],
            "imageScaling": [{
                "properties": {
                    "imageScalingType": lit("'Fit'")
                }
            }]
        },
        "vcObjects": {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "title": [{"properties": {"show": lit("false")}}]
        }
    }
    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab_order}}],
        "singleVisual": single_visual
    }
    return {
        "x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h),
        "tabOrder": tab_order, "config": json.dumps(cfg), "filters": "[]"
    }

def make_textbox_card(x, y, z, w, h, tab_order, title_txt, body_txt):
    single_visual = {
        "visualType": "textbox",
        "drillFilterOtherVisuals": False,
        "objects": {
            "general": [{
                "properties": {
                    "paragraphs": [
                        {"textRuns": [{"value": title_txt, "textStyle": {"fontWeight": "bold", "fontSize": "11.5pt", "color": "#0B3B78"}}]},
                        {"textRuns": [{"value": body_txt, "textStyle": {"fontSize": "8.5pt", "color": "#1E293B"}}]}
                    ]
                }
            }]
        }
    }
    cfg = {
        "name": uid(),
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": tab_order}}],
        "singleVisual": single_visual
    }
    return {"x": float(x), "y": float(y), "z": float(z), "width": float(w), "height": float(h), "tabOrder": tab_order, "config": json.dumps(cfg), "filters": "[]"}

def title_obj(text):
    return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{text}'")}}]}

def make_slicer_list(x, y, z, w, h, tab_order, col_name, header_txt, mode="'Basic'", sync_name=None, bg_hex="#0B3B78", item_bg="#0E468F"):
    sync = {"groupName": sync_name, "syncFilter": True, "syncVisibility": False} if sync_name else None
    return make_container(
        x, y, z, w, h, tab_order,
        "slicer",
        {"Values": [{"queryRef": f"fordgobike_cleaned.{col_name}", "active": True}]},
        [("f", "fordgobike_cleaned")],
        [{**col_expr("f", col_name), "Name": f"fordgobike_cleaned.{col_name}"}],
        objects={
            "data": [{"properties": {"mode": lit(mode)}}],
            "general": [{"properties": {"responsive": lit("false")}}],
            "selection": [{"properties": {"selectAllCheckboxEnabled": lit("true"), "singleSelect": lit("false")}}],
            "header": [{"properties": {
                "show": lit("true"),
                "text": lit(f"'{header_txt}'"),
                "fontColor": {"solid": {"color": lit("'#FFFFFF'")}},
                "textSize": lit("9.5D")
            }}],
            "items": [{"properties": {
                "fontColor": {"solid": {"color": lit("'#FFFFFF'")}},
                "background": {"solid": {"color": lit(f"'{item_bg}'")}},
                "textSize": lit("9D")
            }}]
        },
        vc_objects={
            "title": [{"properties": {"show": lit("false")}}],
            "background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit(f"'{bg_hex}'")}}, "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#3B82F6'")}}, "radius": lit("6D")}}]
        },
        sync_group=sync
    )

def make_card(x, y, z, w, h, tab_order, measure_name, title_txt):
    return make_container(
        x, y, z, w, h, tab_order,
        "card",
        {"Values": [{"queryRef": f"fordgobike_cleaned.{measure_name}"}]},
        [("f", "fordgobike_cleaned")],
        [{**meas_expr("f", measure_name), "Name": f"fordgobike_cleaned.{measure_name}"}],
        vc_objects=title_obj(title_txt)
    )

def topn_filter(alias_entity, prop_cat, measure_name, direction_desc=True, count=10):
    return [{
        "name": uid(),
        "expression": {"Column": {"Expression": {"SourceRef": {"Entity": alias_entity}}, "Property": prop_cat}},
        "type": "TopN",
        "howCreated": "User",
        "isHiddenInViewMode": False,
        "filter": {
            "Version": 2,
            "From": [
                {"Name": "f", "Entity": alias_entity, "Type": 0},
                {
                    "Name": "sub",
                    "Type": 2,
                    "Expression": {
                        "Subquery": {
                            "Query": {
                                "Version": 2,
                                "From": [{"Name": "f", "Entity": alias_entity, "Type": 0}],
                                "Select": [
                                    {"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": prop_cat}, "Name": "field"}
                                ],
                                "OrderBy": [{
                                    "Direction": 2 if direction_desc else 1,
                                    "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": measure_name}}
                                }],
                                "Top": count
                            }
                        }
                    }
                }
            ],
            "Where": [{
                "Condition": {
                    "In": {
                        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": prop_cat}}],
                        "Table": {"SourceRef": {"Source": "sub"}}
                    }
                }
            }]
        }
    }]

def make_chrome(sub_title):
    """Shared top navy header (with Ford Logo + Title + 2 Top-Right Tile/Dropdown Slicers) and left navy sidebar with checkbox slicers."""
    return [
        # Navy Header Backdrop & Left Navy Sidebar Backdrop
        make_navy_backdrop(0, 0, 0, 1280, 86, "#0B3B78"),
        make_navy_backdrop(0, 86, 1, 184, 634, "#0A3063"),
        # Ford Logo + Dashboard Title
        make_logo_image(14, 12, 100, 146, 62, 0, "ford_logo.png"),
        make_header_title(170, 14, 200, 516, 58, 1, "Ford Gobike Dashboard Analytic", sub_title),
        # Top-Right Slicers: Tile / HorizontalList for instant 1-click Region & User Type selection
        make_slicer_list(700, 8, 300, 348, 70, 2, "Region", "WILAYAH", mode="'HorizontalList'", sync_name="sync_region", bg_hex="#0E468F", item_bg="#1D4ED8"),
        make_slicer_list(1058, 8, 400, 208, 70, 3, "user_type", "TIPE PENGGUNA", mode="'HorizontalList'", sync_name="sync_usertype", bg_hex="#0E468F", item_bg="#1D4ED8"),
        # Left Sidebar Checkbox Slicers (exact match to image-2 dark-navy sidebar)
        make_slicer_list(10, 96, 500, 164, 124, 4, "bike_share_for_all_trip", "PROGRAM BSFA", mode="'Basic'", sync_name="sync_bsfa", bg_hex="#0B3B78", item_bg="#0B3B78"),
        make_slicer_list(10, 230, 600, 164, 160, 5, "member_gender", "GENDER", mode="'Basic'", sync_name="sync_gender", bg_hex="#0B3B78", item_bg="#0B3B78"),
        make_slicer_list(10, 400, 700, 164, 298, 6, "Age_Group", "KELOMPOK USIA", mode="'Basic'", sync_name="sync_age", bg_hex="#0B3B78", item_bg="#0B3B78"),
    ]

# --- PAGE 1: EXECUTIVE OVERVIEW ---
p1_visuals = make_chrome("159.590 Perjalanan  •  330 Stasiun  •  4.618 Unit Armada  •  3 Wilayah Bay Area") + [
    make_card(196, 96, 3000, 204, 88, 10, "Total Trips", "Total Perjalanan"),
    make_card(412, 96, 4000, 204, 88, 11, "Avg Duration (Min)", "Rata-rata Durasi (Menit)"),
    make_card(628, 96, 5000, 204, 88, 12, "Avg Distance (km)", "Rata-rata Jarak (km)"),
    make_card(844, 96, 6000, 204, 88, 13, "Subscriber Share (%)", "Porsi Subscriber"),
    make_card(1060, 96, 7000, 208, 88, 14, "BSFA Adoption (%)", "Adopsi BSFA"),

    # Stacked Bar Chart (built-in visualType = "barChart")
    make_container(
        196, 196, 8000, 528, 250, 15,
        "barChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.Region", "active": True}],
            "Series": [{"queryRef": "fordgobike_cleaned.user_type", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Total Trips"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "Region"), "Name": "fordgobike_cleaned.Region"},
            {**col_expr("f", "user_type"), "Name": "fordgobike_cleaned.user_type"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"}
        ],
        order_by=[{"Direction": 2, "Expression": meas_expr("f", "Total Trips")}],
        objects={"labels": [{"properties": {"show": lit("true")}}]},
        vc_objects=title_obj("1. Volume Perjalanan per Wilayah & Tipe Pengguna")
    ),

    # Clustered Column: Duration_Bucket x user_type
    make_container(
        736, 196, 9000, 532, 250, 16,
        "clusteredColumnChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.Duration_Bucket", "active": True}],
            "Series": [{"queryRef": "fordgobike_cleaned.user_type", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Total Trips"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "Duration_Bucket"), "Name": "fordgobike_cleaned.Duration_Bucket"},
            {**col_expr("f", "user_type"), "Name": "fordgobike_cleaned.user_type"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"}
        ],
        order_by=[{"Direction": 1, "Expression": col_expr("f", "Duration_Bucket")}],
        objects={"labels": [{"properties": {"show": lit("true")}}]},
        vc_objects=title_obj("2. Distribusi Durasi Perjalanan (Menit) per Segmen")
    ),

    # Combo Chart: Age_Group -> Total Trips + BSFA Adoption (%)
    make_container(
        196, 458, 10000, 672, 248, 17,
        "lineClusteredColumnComboChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.Age_Group", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Total Trips"}],
            "Y2": [{"queryRef": "fordgobike_cleaned.BSFA Adoption (%)"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "Age_Group"), "Name": "fordgobike_cleaned.Age_Group"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"},
            {**meas_expr("f", "BSFA Adoption (%)"), "Name": "fordgobike_cleaned.BSFA Adoption (%)"}
        ],
        order_by=[{"Direction": 1, "Expression": col_expr("f", "Age_Group")}],
        objects={"labels": [{"properties": {"show": lit("true")}}]},
        vc_objects=title_obj("3. Demografi Kelompok Usia & Tingkat Adopsi BSFA (%)")
    ),

    # Donut Chart: member_gender
    make_container(
        880, 458, 11000, 388, 248, 18,
        "donutChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.member_gender", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Total Trips"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "member_gender"), "Name": "fordgobike_cleaned.member_gender"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"}
        ],
        order_by=[{"Direction": 2, "Expression": meas_expr("f", "Total Trips")}],
        vc_objects=title_obj("4. Komposisi Gender Pengguna")
    )
]

# --- PAGE 2: OPERASIONAL & STASIUN ---
p2_visuals = make_chrome("Analisis Operasional Stasiun, Korelasi Jarak–Durasi & Performa Armada") + [
    make_container(
        196, 96, 3000, 528, 300, 10,
        "scatterChart",
        {
            "Details": [{"queryRef": "fordgobike_cleaned.start_station_name", "active": True}],
            "Category": [{"queryRef": "fordgobike_cleaned.Region", "active": True}],
            "X": [{"queryRef": "fordgobike_cleaned.Avg Distance (km)"}],
            "Y": [{"queryRef": "fordgobike_cleaned.Avg Duration (Min)"}],
            "Size": [{"queryRef": "fordgobike_cleaned.Total Trips"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "start_station_name"), "Name": "fordgobike_cleaned.start_station_name"},
            {**col_expr("f", "Region"), "Name": "fordgobike_cleaned.Region"},
            {**meas_expr("f", "Avg Distance (km)"), "Name": "fordgobike_cleaned.Avg Distance (km)"},
            {**meas_expr("f", "Avg Duration (Min)"), "Name": "fordgobike_cleaned.Avg Duration (Min)"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"}
        ],
        vc_objects=title_obj("5. Korelasi Jarak vs Durasi per Stasiun & Wilayah (r = +0,78)")
    ),

    make_container(
        736, 96, 4000, 532, 300, 11,
        "lineClusteredColumnComboChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.Bike_ID_Tier", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Total Trips"}],
            "Y2": [{"queryRef": "fordgobike_cleaned.Avg Speed (km/h)"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "Bike_ID_Tier"), "Name": "fordgobike_cleaned.Bike_ID_Tier"},
            {**meas_expr("f", "Total Trips"), "Name": "fordgobike_cleaned.Total Trips"},
            {**meas_expr("f", "Avg Speed (km/h)"), "Name": "fordgobike_cleaned.Avg Speed (km/h)"}
        ],
        order_by=[{"Direction": 1, "Expression": col_expr("f", "Bike_ID_Tier")}],
        objects={"labels": [{"properties": {"show": lit("true")}}]},
        vc_objects=title_obj("6. Volume Trip & Kecepatan Rata-rata per Tier Bike ID")
    ),

    make_container(
        196, 408, 5000, 528, 298, 12,
        "clusteredBarChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.start_station_name", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Station Net Flow"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "start_station_name"), "Name": "fordgobike_cleaned.start_station_name"},
            {**meas_expr("f", "Station Net Flow"), "Name": "fordgobike_cleaned.Station Net Flow"}
        ],
        order_by=[{"Direction": 2, "Expression": meas_expr("f", "Station Net Flow")}],
        objects={
            "dataPoint": [{"properties": {"fill": {"solid": {"color": lit("'#10B981'")}}}}],
            "labels": [{"properties": {"show": lit("true")}}]
        },
        vc_objects=title_obj("7. Top 10 Stasiun Surplus (Penumpukan Sepeda — Net Flow +)"),
        filters=topn_filter("fordgobike_cleaned", "start_station_name", "Station Net Flow", direction_desc=True, count=10)
    ),

    make_container(
        736, 408, 6000, 532, 298, 13,
        "clusteredBarChart",
        {
            "Category": [{"queryRef": "fordgobike_cleaned.start_station_name", "active": True}],
            "Y": [{"queryRef": "fordgobike_cleaned.Station Net Flow"}]
        },
        [("f", "fordgobike_cleaned")],
        [
            {**col_expr("f", "start_station_name"), "Name": "fordgobike_cleaned.start_station_name"},
            {**meas_expr("f", "Station Net Flow"), "Name": "fordgobike_cleaned.Station Net Flow"}
        ],
        order_by=[{"Direction": 1, "Expression": meas_expr("f", "Station Net Flow")}],
        objects={
            "dataPoint": [{"properties": {"fill": {"solid": {"color": lit("'#EF4444'")}}}}],
            "labels": [{"properties": {"show": lit("true")}}]
        },
        vc_objects=title_obj("8. Top 10 Stasiun Defisit (Kekurangan Sepeda — Net Flow -)"),
        filters=topn_filter("fordgobike_cleaned", "start_station_name", "Station Net Flow", direction_desc=False, count=10)
    )
]

# --- PAGE 3: HEATMAP MATRIKS KORELASI ---
p3_visuals = make_chrome("Heatmap Matriks Korelasi Pearson (r) Dinamis via DAX & Conditional Formatting") + [
    make_container(
        196, 96, 3000, 810, 610, 10,
        "pivotTable",
        {
            "Rows": [{"queryRef": "VarY.Variabel", "active": True}],
            "Columns": [{"queryRef": "VarX.Variabel", "active": True}],
            "Values": [{"queryRef": "fordgobike_cleaned.Korelasi Pearson (r)"}]
        },
        [("y", "VarY"), ("x", "VarX"), ("f", "fordgobike_cleaned")],
        [
            {**col_expr("y", "Variabel"), "Name": "VarY.Variabel"},
            {**col_expr("x", "Variabel"), "Name": "VarX.Variabel"},
            {**meas_expr("f", "Korelasi Pearson (r)"), "Name": "fordgobike_cleaned.Korelasi Pearson (r)"}
        ],
        objects={
            "subtotals": [{"properties": {"rowSubtotals": lit("false"), "columnSubtotals": lit("false")}}],
            "values": [{
                "properties": {
                    "backColor": {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "fordgobike_cleaned"}}, "Property": "Korelasi Warna Hex"}}}}},
                    "fontColor": {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "fordgobike_cleaned"}}, "Property": "Korelasi Teks Warna Hex"}}}}}
                },
                "selector": {
                    "data": [{"dataViewWildcard": {"matchingOption": 1}}],
                    "metadata": "fordgobike_cleaned.Korelasi Pearson (r)"
                }
            }]
        },
        vc_objects=title_obj("Heatmap Matriks Korelasi Pearson (r) — Gunakan Slicer untuk Hitung Ulang per Segmen")
    ),

    make_card(1018, 96, 4000, 250, 96, 11, "Active Bikes", "Armada Sepeda Aktif"),
    make_card(1018, 202, 5000, 250, 96, 12, "Trips per Active Bike", "Utilisasi Trip / Sepeda"),
    make_card(1018, 308, 6000, 250, 96, 13, "Avg Speed (km/h)", "Kecepatan Rata-rata (km/j)"),
    make_textbox_card(
        1018, 414, 7000, 250, 292, 14,
        "Interpretasi Korelasi",
        "1) Durasi vs Jarak: r = +0,78 (hubungan positif sangat kuat).\n"
        "2) BSFA vs Longitude: r = +0,52 (77% trip San Jose memakai BSFA).\n"
        "3) Kecepatan vs Round-Trip: r = -0,36 (perjalanan kembali ke stasiun sama).\n"
        "4) Bike ID vs Kecepatan: r = +0,16 (unit >4000 lebih cepat ~15%).\n"
        "Catatan Audit: start_time/end_time berformat MM:SS.d sehingga dikecualikan."
    )
]

report_config = {
    "version": "5.59",
    "themeCollection": {
        "baseTheme": {"name": "CY24SU10", "version": "5.59", "type": 2},
        "customTheme": {"name": "FordGoBikeTheme.json", "version": "5.59", "type": 1}
    },
    "activeSectionIndex": 0,
    "defaultDrillFilterOtherVisuals": True,
    "linguisticSchemaSyncVersion": 2,
    "settings": {
        "useNewFilterPaneExperience": True,
        "allowChangeFilterTypes": True,
        "useStylableVisualContainerHeader": True,
        "queryLimitOption": 6,
        "exportDataMode": 1,
        "useDefaultAggregateDisplayName": True
    }
}

report_json = {
    "id": 0,
    "config": json.dumps(report_config),
    "layoutOptimization": 0,
    "resourcePackages": [
        {
            "resourcePackage": {
                "disabled": False,
                "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": 202}],
                "name": "SharedResources",
                "type": 2
            }
        },
        {
            "resourcePackage": {
                "disabled": False,
                "items": [
                    {"name": "FordGoBikeTheme.json", "path": "FordGoBikeTheme.json", "type": 201},
                    {"name": "ford_logo.png", "path": "ford_logo.png", "type": 100}
                ],
                "name": "RegisteredResources",
                "type": 1
            }
        }
    ],
    "sections": [
        {
            "id": 0,
            "name": "ReportSectionOverview",
            "displayName": "1. Executive Overview",
            "displayOption": 1,
            "filters": "[]",
            "height": 720.0,
            "width": 1280.0,
            "ordinal": 0,
            "visualContainers": p1_visuals
        },
        {
            "id": 1,
            "name": "ReportSectionOperations",
            "displayName": "2. Operasional & Stasiun",
            "displayOption": 1,
            "filters": "[]",
            "height": 720.0,
            "width": 1280.0,
            "ordinal": 1,
            "visualContainers": p2_visuals
        },
        {
            "id": 2,
            "name": "ReportSectionCorrelation",
            "displayName": "3. Heatmap Korelasi",
            "displayOption": 1,
            "filters": "[]",
            "height": 720.0,
            "width": 1280.0,
            "ordinal": 2,
            "visualContainers": p3_visuals
        }
    ]
}

with open(os.path.join(rep_dir, "report.json"), "w", encoding="utf-8") as f:
    json.dump(report_json, f, indent=2)

print("Updated Power BI Project (.pbip) with Blue Theme, Ford Logo, and Tile/Checkbox Slicers!")
