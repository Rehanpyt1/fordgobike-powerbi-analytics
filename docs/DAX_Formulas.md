# Dokumentasi Rumus DAX Power BI — Ford GoBike BI

Seluruh formula di bawah terpasang di dalam model semantik TMDL [`FordGoBike_BI.SemanticModel/definition/tables/`](../FordGoBike_BI.SemanticModel/definition/tables/) pada tabel fakta [`fordgobike_cleaned.tmdl`](../FordGoBike_BI.SemanticModel/definition/tables/fordgobike_cleaned.tmdl), tabel pre-computed [`Correlation_Matrix.tmdl`](../FordGoBike_BI.SemanticModel/definition/tables/Correlation_Matrix.tmdl), serta dua tabel parameter ([`VarX.tmdl`](../FordGoBike_BI.SemanticModel/definition/tables/VarX.tmdl) dan [`VarY.tmdl`](../FordGoBike_BI.SemanticModel/definition/tables/VarY.tmdl)).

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

### Heatmap Matriks Korelasi pada Visual Matrix (`pivotTable` Halaman 3)
Visual Matrix Heatmap di Halaman 3 terikat langsung ke tabel pre-computed `Correlation_Matrix` (`1.089` baris: `11 × 11` pasangan variabel untuk `9` segmen filter — `Semua Data`, `San Francisco`, `East Bay`, `San Jose`, `Subscriber`, `Customer`, `BSFA: Yes`, `Gender: Male`, `Gender: Female`) agar merender instan tanpa batas memori `Query has exceeded the available resources`. Measure mendeteksi otomatis filter halaman (atau slicer `SEGMEN HEATMAP`):

```dax
Heatmap Korelasi (r) =
VAR HasReg = ISFILTERED('fordgobike_cleaned'[Region]) && HASONEVALUE('fordgobike_cleaned'[Region])
VAR HasUT = ISFILTERED('fordgobike_cleaned'[user_type]) && HASONEVALUE('fordgobike_cleaned'[user_type])
VAR HasBSFA = ISFILTERED('fordgobike_cleaned'[bike_share_for_all_trip]) && HASONEVALUE('fordgobike_cleaned'[bike_share_for_all_trip])
VAR HasGen = ISFILTERED('fordgobike_cleaned'[member_gender]) && HASONEVALUE('fordgobike_cleaned'[member_gender])
VAR AutoSeg =
    IF(HasReg, SELECTEDVALUE('fordgobike_cleaned'[Region]),
    IF(HasUT, SELECTEDVALUE('fordgobike_cleaned'[user_type]),
    IF(HasBSFA && SELECTEDVALUE('fordgobike_cleaned'[bike_share_for_all_trip]) = "Yes", "BSFA: Yes",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Male", "Gender: Male",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Female", "Gender: Female",
    "Semua Data")))))
VAR SelSeg = SELECTEDVALUE('Correlation_Matrix'[Segment], AutoSeg)
VAR RawVal = CALCULATE(AVERAGE('Correlation_Matrix'[Pearson_r]), 'Correlation_Matrix'[Segment] = SelSeg)
RETURN IF(RawVal = 999 || ISBLANK(RawVal), BLANK(), RawVal)

Heatmap Warna Hex =
VAR HasReg = ISFILTERED('fordgobike_cleaned'[Region]) && HASONEVALUE('fordgobike_cleaned'[Region])
VAR HasUT = ISFILTERED('fordgobike_cleaned'[user_type]) && HASONEVALUE('fordgobike_cleaned'[user_type])
VAR HasBSFA = ISFILTERED('fordgobike_cleaned'[bike_share_for_all_trip]) && HASONEVALUE('fordgobike_cleaned'[bike_share_for_all_trip])
VAR HasGen = ISFILTERED('fordgobike_cleaned'[member_gender]) && HASONEVALUE('fordgobike_cleaned'[member_gender])
VAR AutoSeg =
    IF(HasReg, SELECTEDVALUE('fordgobike_cleaned'[Region]),
    IF(HasUT, SELECTEDVALUE('fordgobike_cleaned'[user_type]),
    IF(HasBSFA && SELECTEDVALUE('fordgobike_cleaned'[bike_share_for_all_trip]) = "Yes", "BSFA: Yes",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Male", "Gender: Male",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Female", "Gender: Female",
    "Semua Data")))))
VAR SelSeg = SELECTEDVALUE('Correlation_Matrix'[Segment], AutoSeg)
RETURN CALCULATE(MAX('Correlation_Matrix'[Color_Hex]), 'Correlation_Matrix'[Segment] = SelSeg)

Heatmap Teks Warna Hex =
VAR HasReg = ISFILTERED('fordgobike_cleaned'[Region]) && HASONEVALUE('fordgobike_cleaned'[Region])
VAR HasUT = ISFILTERED('fordgobike_cleaned'[user_type]) && HASONEVALUE('fordgobike_cleaned'[user_type])
VAR HasBSFA = ISFILTERED('fordgobike_cleaned'[bike_share_for_all_trip]) && HASONEVALUE('fordgobike_cleaned'[bike_share_for_all_trip])
VAR HasGen = ISFILTERED('fordgobike_cleaned'[member_gender]) && HASONEVALUE('fordgobike_cleaned'[member_gender])
VAR AutoSeg =
    IF(HasReg, SELECTEDVALUE('fordgobike_cleaned'[Region]),
    IF(HasUT, SELECTEDVALUE('fordgobike_cleaned'[user_type]),
    IF(HasBSFA && SELECTEDVALUE('fordgobike_cleaned'[bike_share_for_all_trip]) = "Yes", "BSFA: Yes",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Male", "Gender: Male",
    IF(HasGen && SELECTEDVALUE('fordgobike_cleaned'[member_gender]) = "Female", "Gender: Female",
    "Semua Data")))))
VAR SelSeg = SELECTEDVALUE('Correlation_Matrix'[Segment], AutoSeg)
RETURN CALCULATE(MAX('Correlation_Matrix'[Text_Hex]), 'Correlation_Matrix'[Segment] = SelSeg)
```

### Korelasi Pearson Dinamis (Pure VertiPaq Storage Engine di `fordgobike_cleaned`)
Untuk kebutuhan irisan dinamis dengan `VarX` dan `VarY`, measure `Korelasi Pearson (r)` di `fordgobike_cleaned.tmdl` memakai identitas aljabar $\text{Cov}(X,Y) = E[XY] - E[X]E[Y]$ berbasis `SUM`/`SUMX` langsung ke kolom VertiPaq dan `PairKey = MIN(OrdX, OrdY) * 100 + MAX(OrdX, OrdY)` (tanpa materialisasi `ADDCOLUMNS`):

```dax
Korelasi Pearson (r) =
VAR OrdX = SELECTEDVALUE('VarX'[Urutan])
VAR OrdY = SELECTEDVALUE('VarY'[Urutan])
RETURN
IF(
    ISBLANK(OrdX) || ISBLANK(OrdY),
    BLANK(),
    IF(
        OrdX = OrdY,
        1,
        VAR A = MIN(OrdX, OrdY)
        VAR B = MAX(OrdX, OrdY)
        VAR PairKey = A * 100 + B
        VAR N = COUNTROWS('fordgobike_cleaned')
        -- SumX, SumY (SUM kolom A dan B * 1.0), SumX2, SumY2 (SUMX kuadrat),
        -- serta SumXY (SWITCH(PairKey, 102..1011, SUMX(...)))
        VAR MeanX = DIVIDE(SumX, N)
        VAR MeanY = DIVIDE(SumY, N)
        VAR CovXY = DIVIDE(SumXY, N) - MeanX * MeanY
        VAR VarXVal = DIVIDE(SumX2, N) - MeanX * MeanX
        VAR VarYVal = DIVIDE(SumY2, N) - MeanY * MeanY
        VAR Den = SQRT(MAX(0, VarXVal) * MAX(0, VarYVal))
        RETURN IF(N > 1 && Den > 0, DIVIDE(CovXY, Den), BLANK())
    )
)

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
