# Dokumentasi Rumus DAX Power BI — Ford GoBike BI

Seluruh formula di bawah terpasang di dalam model semantik [`FordGoBike_BI.SemanticModel/model.bim`](../FordGoBike_BI.SemanticModel/model.bim) pada tabel fakta `fordgobike_cleaned` serta dua tabel parameter (`VarX` dan `VarY`).

---

## 1. Calculated Columns (`fordgobike_cleaned`)

### A. Spasial & Fisika Perjalanan
```dax
Duration_Min = 'fordgobike_cleaned'[duration_sec] / 60

Distance_km =
VAR R = 6371
VAR Lat1 = RADIANS('fordgobike_cleaned'[start_station_latitude])
VAR Lon1 = RADIANS('fordgobike_cleaned'[start_station_longitude])
VAR Lat2 = RADIANS('fordgobike_cleaned'[end_station_latitude])
VAR Lon2 = RADIANS('fordgobike_cleaned'[end_station_longitude])
VAR dLat = Lat2 - Lat1
VAR dLon = Lon2 - Lon1
VAR a = SIN(dLat / 2) ^ 2 + COS(Lat1) * COS(Lat2) * SIN(dLon / 2) ^ 2
RETURN R * 2 * ASIN(MIN(1, SQRT(a)))

Speed_kmh =
DIVIDE(
    'fordgobike_cleaned'[Distance_km],
    DIVIDE('fordgobike_cleaned'[duration_sec], 3600),
    0
)

Is_Round_Trip =
IF('fordgobike_cleaned'[start_station_name] = 'fordgobike_cleaned'[end_station_name], 1, 0)
```

### B. Klaster Wilayah & Segmentasi Kategori
```dax
Region =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[start_station_latitude] < 37.55, "San Jose",
    'fordgobike_cleaned'[start_station_longitude] > -122.35, "East Bay",
    "San Francisco"
)

Duration_Bucket_Order =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[duration_sec] <= 300, 1,
    'fordgobike_cleaned'[duration_sec] <= 600, 2,
    'fordgobike_cleaned'[duration_sec] <= 900, 3,
    'fordgobike_cleaned'[duration_sec] <= 1200, 4,
    5
)

Duration_Bucket =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[duration_sec] <= 300, "1-5 mnt",
    'fordgobike_cleaned'[duration_sec] <= 600, "5-10 mnt",
    'fordgobike_cleaned'[duration_sec] <= 900, "10-15 mnt",
    'fordgobike_cleaned'[duration_sec] <= 1200, "15-20 mnt",
    "20-25 mnt"
)

Age_2019 = INT(2019 - 'fordgobike_cleaned'[member_birth_year])

Age_Group_Order =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[Age_2019] <= 24, 1,
    'fordgobike_cleaned'[Age_2019] <= 34, 2,
    'fordgobike_cleaned'[Age_2019] <= 44, 3,
    'fordgobike_cleaned'[Age_2019] <= 54, 4,
    5
)

Age_Group =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[Age_2019] <= 24, "18-24",
    'fordgobike_cleaned'[Age_2019] <= 34, "25-34",
    'fordgobike_cleaned'[Age_2019] <= 44, "35-44",
    'fordgobike_cleaned'[Age_2019] <= 54, "45-54",
    "55+"
)

Bike_ID_Tier_Order =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[bike_id] <= 2000, 1,
    'fordgobike_cleaned'[bike_id] <= 4000, 2,
    'fordgobike_cleaned'[bike_id] <= 5500, 3,
    4
)

Bike_ID_Tier =
SWITCH(
    TRUE(),
    'fordgobike_cleaned'[bike_id] <= 2000, "1-2000",
    'fordgobike_cleaned'[bike_id] <= 4000, "2001-4000",
    'fordgobike_cleaned'[bike_id] <= 5500, "4001-5500",
    "5501+"
)
```

### C. Indikator Biner untuk Perhitungan Matriks Korelasi
```dax
Is_Subscriber = IF('fordgobike_cleaned'[user_type] = "Subscriber", 1, 0)
Is_Male       = IF('fordgobike_cleaned'[member_gender] = "Male", 1, 0)
Is_BSFA       = IF('fordgobike_cleaned'[bike_share_for_all_trip] = "Yes", 1, 0)
```

---

## 2. DAX Measures (KPI, Arus Stasiun, & Heatmap Korelasi)

```dax
Total Trips = COUNTROWS('fordgobike_cleaned')

Avg Duration (Min) = AVERAGE('fordgobike_cleaned'[Duration_Min])

Median Duration (Min) = MEDIAN('fordgobike_cleaned'[Duration_Min])

Avg Distance (km) = AVERAGE('fordgobike_cleaned'[Distance_km])

Avg Speed (km/h) = AVERAGE('fordgobike_cleaned'[Speed_kmh])

Subscriber Share (%) =
DIVIDE(
    CALCULATE([Total Trips], 'fordgobike_cleaned'[user_type] = "Subscriber"),
    [Total Trips],
    0
)

BSFA Adoption (%) =
DIVIDE(
    CALCULATE([Total Trips], 'fordgobike_cleaned'[bike_share_for_all_trip] = "Yes"),
    [Total Trips],
    0
)

Round Trip Rate (%) =
DIVIDE(
    CALCULATE([Total Trips], 'fordgobike_cleaned'[Is_Round_Trip] = 1),
    [Total Trips],
    0
)

Active Bikes = DISTINCTCOUNT('fordgobike_cleaned'[bike_id])

Trips per Active Bike = DIVIDE([Total Trips], [Active Bikes], 0)
```

### Arus Bersih Stasiun (*Rebalancing Surplus / Deficit*)
```dax
Station Arrivals =
CALCULATE(
    COUNTROWS('fordgobike_cleaned'),
    REMOVEFILTERS('fordgobike_cleaned'[start_station_name]),
    TREATAS(
        VALUES('fordgobike_cleaned'[start_station_name]),
        'fordgobike_cleaned'[end_station_name]
    )
)

Station Net Flow = [Station Arrivals] - [Total Trips]
```

### Heatmap Matriks Korelasi Dinamis pada Visual Matrix (`pivotTable`)
Menggunakan dua tabel parameter terpisah (`VarX` untuk Columns, `VarY` untuk Rows):
```dax
Korelasi Pearson (r) =
VAR SelX = SELECTEDVALUE('VarX'[Variabel])
VAR SelY = SELECTEDVALUE('VarY'[Variabel])
VAR Tbl =
    ADDCOLUMNS(
        'fordgobike_cleaned',
        "@X", SWITCH(SelX,
            "Durasi (dtk)", 'fordgobike_cleaned'[duration_sec],
            "Jarak (km)", 'fordgobike_cleaned'[Distance_km],
            "Kecepatan (km/j)", 'fordgobike_cleaned'[Speed_kmh],
            "Round-Trip", 'fordgobike_cleaned'[Is_Round_Trip],
            "Tahun Lahir", 'fordgobike_cleaned'[member_birth_year],
            "Subscriber", 'fordgobike_cleaned'[Is_Subscriber],
            "Pria", 'fordgobike_cleaned'[Is_Male],
            "Program BSFA", 'fordgobike_cleaned'[Is_BSFA],
            "Latitude", 'fordgobike_cleaned'[start_station_latitude],
            "Longitude", 'fordgobike_cleaned'[start_station_longitude],
            "Bike ID", 'fordgobike_cleaned'[bike_id]
        ),
        "@Y", SWITCH(SelY,
            "Durasi (dtk)", 'fordgobike_cleaned'[duration_sec],
            "Jarak (km)", 'fordgobike_cleaned'[Distance_km],
            "Kecepatan (km/j)", 'fordgobike_cleaned'[Speed_kmh],
            "Round-Trip", 'fordgobike_cleaned'[Is_Round_Trip],
            "Tahun Lahir", 'fordgobike_cleaned'[member_birth_year],
            "Subscriber", 'fordgobike_cleaned'[Is_Subscriber],
            "Pria", 'fordgobike_cleaned'[Is_Male],
            "Program BSFA", 'fordgobike_cleaned'[Is_BSFA],
            "Latitude", 'fordgobike_cleaned'[start_station_latitude],
            "Longitude", 'fordgobike_cleaned'[start_station_longitude],
            "Bike ID", 'fordgobike_cleaned'[bike_id]
        )
    )
VAR MeanX = AVERAGEX(Tbl, [@X])
VAR MeanY = AVERAGEX(Tbl, [@Y])
VAR Num = SUMX(Tbl, ([@X] - MeanX) * ([@Y] - MeanY))
VAR DenX = SUMX(Tbl, ([@X] - MeanX) ^ 2)
VAR DenY = SUMX(Tbl, ([@Y] - MeanY) ^ 2)
VAR Den = SQRT(DenX * DenY)
RETURN IF(NOT ISBLANK(SelX) && NOT ISBLANK(SelY) && Den > 0, DIVIDE(Num, Den), BLANK())

Korelasi Warna Hex =
VAR r = [Korelasi Pearson (r)]
RETURN SWITCH(TRUE(),
    ISBLANK(r), "#F8FAFC",
    r >= 0.70, "#B91C1C",
    r >= 0.45, "#DC2626",
    r >= 0.25, "#EF4444",
    r >= 0.10, "#FCA5A5",
    r > -0.10, "#F1F5F9",
    r > -0.25, "#BAE6FD",
    r > -0.45, "#38BDF8",
    r > -0.70, "#0284C7",
    "#0E7490"
)

Korelasi Teks Warna Hex =
VAR r = [Korelasi Pearson (r)]
RETURN IF(NOT ISBLANK(r) && ABS(r) >= 0.45, "#FFFFFF", "#0F172A")
```
