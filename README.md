<p align="left">
  <img src="FordGoBike_BI.Report/StaticResources/RegisteredResources/ford_logo.png" alt="Ford Logo" width="130" />
</p>

# Ford Gobike Dashboard Analytic

Dashboard **Business Intelligence (Power BI `.pbip`)** untuk menganalisis **159.590 perjalanan** sepeda Ford GoBike di Bay Area (**330 stasiun**, **4.618 unit armada**). Dirancang dengan tema biru korporat (`#0078D4` & `#0B3B78`), logo perusahaan pada header, serta **5 slicer interaktif sinkron** di seluruh halaman (*Tile* `WILAYAH` & `TIPE PENGGUNA` di header, serta *Checkbox* `PROGRAM BSFA`, `GENDER`, dan `KELOMPOK USIA` di sidebar kiri).

---

## Pratinjau Visual Dashboard (`FordGoBike_BI`)

### 1. Executive Overview (`FordGoBike_BI.jpeg`)
![FordGoBike_BI — 1. Executive Overview](assets/FordGoBike_BI.jpeg)

### 2. Operasional & Stasiun (`FordGoBike_BI_Page2_Operasional.jpeg`)
![FordGoBike_BI — 2. Operasional & Stasiun](assets/FordGoBike_BI_Page2_Operasional.jpeg)

### 3. Heatmap Matriks Korelasi (`FordGoBike_BI_Page3_Heatmap.jpeg`)
![FordGoBike_BI — 3. Heatmap Korelasi](assets/FordGoBike_BI_Page3_Heatmap.jpeg)

---

## Ringkasan Korelasi & Temuan Bisnis

- **Durasi $\leftrightarrow$ Jarak Tempuh ($r = +0{,}78$):** Penggerak utama lama sewa; rute lebih panjang juga menaikkan kecepatan efektif ($r = +0{,}35$).
- **Program BSFA $\leftrightarrow$ Longitude / San Jose ($r = +0{,}52$):** `77,02%` perjalanan di San Jose memakai program subsidi *Bike Share for All* (vs SF `3,74%`).
- **Bike ID `>4000` $\leftrightarrow$ Kecepatan ($r = +0{,}16$):** Unit `bike_id > 4000` melaju ~15% lebih cepat (`11,5–11,7 km/j` vs `10,1 km/j`).
- **Ketimpangan Arus Stasiun (*Rebalancing*):** Hub transit SF (`SF Caltrain Station 2` `+1.245`, `Montgomery BART` `+724`, `Ferry Building` `+554`) surplus berat, sedangkan kawasan kampus UC Berkeley (`Bancroft Way at College Ave` `-622`) defisit → *terapkan insentif poin pengendara untuk mengembalikan sepeda ke stasiun defisit*.
- **Konversi `Customer` Kasual (`8,36%`):** Bersepeda `34%` lebih lama (`11,93` vs `8,89 mnt`) dan `2,36x` lebih sering *round-trip* → *tawarkan pass akhir pekan berkonversi ke langganan bulanan*.
- **Utilisasi Armada & Audit Data:** `20%` sepeda teratas melayani `53,12%` trip sedangkan `524` sepeda (`11,35%`) hanya mencatat `<= 5` trip; kolom `start_time`/`end_time` masih terpotong ke format `MM:SS.d` dan terdapat `161` baris `"missing"` ID stasiun di San Jose.

---

## File Proyek & Cara Membuka

- **Proyek Power BI:** [`FordGoBike_BI.pbip`](FordGoBike_BI.pbip) • **Visualisasi JPEG:** [`assets/FordGoBike_BI.jpeg`](assets/FordGoBike_BI.jpeg)
- **Dataset Bersih:** [`fordgobike_cleaned.csv`](fordgobike_cleaned.csv) (`159.590` baris, `26,2 MB`)
- **Referensi Teknis:** [`docs/DAX_Formulas.md`](docs/DAX_Formulas.md) • [`docs/Data_Dictionary_dan_Audit.md`](docs/Data_Dictionary_dan_Audit.md) • [`scripts/`](scripts/)

> Buka **`FordGoBike_BI.pbip`** di **Power BI Desktop** (jika folder clone berbeda, perbarui lokasi CSV lewat *Transform data → Data source settings → Change Source* lalu **Refresh**), atau langsung lihat ke-3 pratinjau `.jpeg` di atas tanpa perlu membuka Power BI.
