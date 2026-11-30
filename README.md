<p align="left">
  <img src="FordGoBike_BI.Report/StaticResources/RegisteredResources/ford_logo.png" alt="Ford Logo" width="130" />
</p>

# Ford Gobike Dashboard Analytic

Dashboard **Business Intelligence (Power BI `.pbip`)** untuk menganalisis **159.590 perjalanan** sepeda Ford GoBike di wilayah Bay Area (**330 stasiun**, **4.618 unit armada**). Laporan dirancang dengan tema biru korporat (`#0078D4` & `#0B3B78`), logo perusahaan pada header, serta **5 slicer interaktif sinkron** di seluruh halaman (*Tile* `WILAYAH` & `TIPE PENGGUNA` di header, serta *Checkbox* `PROGRAM BSFA`, `GENDER`, dan `KELOMPOK USIA` di sidebar kiri).

---

## Struktur Halaman Dashboard (`FordGoBike_BI.pbip`)

| Halaman | Fokus Analisis | Komponen Visual di Power BI |
|---|---|---|
| **1. Executive Overview** | Ringkasan performa pengguna & wilayah | • **5 KPI Cards:** Total Perjalanan (`159.590`), Rata-rata Durasi (`9,15 mnt`), Rata-rata Jarak (`1,65 km`), Porsi Subscriber (`91,6%`), Adopsi BSFA (`9,6%`)<br>• *Stacked Bar*: Volume Trip per Wilayah & Tipe Pengguna<br>• *Clustered Column*: Distribusi Durasi (`1–5 mnt` s.d. `20–25 mnt`)<br>• *Combo Chart*: Kelompok Usia vs Tingkat Adopsi BSFA (`%`)<br>• *Donut Chart*: Komposisi Gender |
| **2. Operasional & Stasiun** | Efisiensi rute, armada, & *rebalancing* | • *Scatter Chart*: Jarak vs Durasi per Stasiun & Wilayah ($r = +0{,}78$)<br>• *Combo Chart*: Volume & Kecepatan per `Bike_ID_Tier`<br>• *Clustered Bar (Top 10)*: Stasiun Surplus (`Net Flow +`) vs Stasiun Defisit (`Net Flow -`) |
| **3. Heatmap Korelasi** | Matriks korelasi dinamis berbasis DAX | • *Matrix (`pivotTable`)*: Korelasi Pearson ($r$) `VarY × VarX` dengan *Conditional Formatting* otomatis sesuai slicer<br>• **3 KPI Cards:** Armada Aktif (`4.618`), Utilisasi/Sepeda (`34,6x`), Kecepatan (`11,25 km/j`) + ringkasan audit |

---

## Heatmap Matriks Korelasi Variabel

![Heatmap Matriks Korelasi Ford GoBike](assets/heatmap_korelasi_fordgobike.png)

- **Durasi $\leftrightarrow$ Jarak Tempuh ($r = +0{,}78$):** Penggerak utama lama sewa; jarak lebih jauh juga meningkatkan kecepatan efektif ($r = +0{,}35$).
- **Program BSFA $\leftrightarrow$ Longitude / San Jose ($r = +0{,}52$):** `77,02%` perjalanan di San Jose menggunakan program subsidi *Bike Share for All*.
- **Kecepatan $\leftrightarrow$ Round-Trip ($r = -0{,}36$):** Perjalanan pulang-pergi ke stasiun sama cenderung bersifat santai/rekreasional.
- **Bike ID $\leftrightarrow$ Kecepatan ($r = +0{,}16$):** Armada dengan `bike_id > 4000` melaju ~15% lebih cepat (`11,5–11,7 km/j` vs `10,1 km/j`).

---

## Temuan & Rekomendasi Bisnis

1. **Ketimpangan Arus Stasiun (*Rebalancing*):** Hub transit SF (`SF Caltrain Station 2` `+1.245`, `Montgomery BART` `+724`, `Ferry Building` `+554`) mengalami penumpukan, sedangkan kawasan kampus UC Berkeley (`Bancroft Way at College Ave` `-622`) defisit berat → *terapkan insentif poin pengendara untuk mengembalikan sepeda ke stasiun defisit*.
2. **Konversi `Customer` Kasual (`8,36%`):** Bersepeda `34%` lebih lama (`11,93` vs `8,89 mnt`) dan `2,36x` lebih sering *round-trip* → *tawarkan paket akhir pekan berkonversi ke langganan bulanan di koridor SF*.
3. **Utilisasi Armada Tidak Merata:** `20%` sepeda teratas melayani `53,12%` trip, sedangkan `524` sepeda (`11,35%`) hanya mencatat `<= 5` trip → *audit fisik dan relokasi unit berutilisasi rendah*.
4. **Audit Kualitas Data:** Kolom `start_time`/`end_time` hanya menyisakan format `MM:SS.d` (tanpa jam/tanggal) dan terdapat `161` baris `"missing"` ID stasiun di San Jose → *pulihkan format ISO-8601 sebelum mengaktifkan analisis jam sibuk*.

---

## Dokumentasi & Cara Membuka

- **Proyek Power BI:** [`FordGoBike_BI.pbip`](FordGoBike_BI.pbip) (tema biru di [`FordGoBikeTheme.json`](FordGoBike_BI.Report/StaticResources/RegisteredResources/FordGoBikeTheme.json))
- **Dataset Bersih:** [`fordgobike_cleaned.csv`](fordgobike_cleaned.csv) (`159.590` baris, `26,2 MB`)
- **Referensi Teknis:** [`docs/DAX_Formulas.md`](docs/DAX_Formulas.md) (15 *Calculated Columns* & 15 *Measures*) • [`docs/Data_Dictionary_dan_Audit.md`](docs/Data_Dictionary_dan_Audit.md) • [`scripts/`](scripts/)

**Cara membuka:** Clone repositori ini lalu klik dua kali **`FordGoBike_BI.pbip`** di **Power BI Desktop** (jika folder berbeda, perbarui lokasi CSV lewat *Transform data → Data source settings → Change Source*, lalu klik **Refresh**).
