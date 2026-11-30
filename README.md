# Ford GoBike Dashboard Analytic — Business Intelligence (Power BI)

Analisis Business Intelligence menyeluruh terhadap dataset operasional **Ford GoBike** (`fordgobike_cleaned.csv`, **159.590 perjalanan**, **330 stasiun**, **4.618 unit sepeda**) yang diimplementasikan menjadi proyek **Power BI Desktop (`.pbip`)** lengkap dengan model semantik (*Semantic Model*), **15 *Calculated Columns***, **15 *DAX Measures***, **Heatmap Matriks Korelasi Pearson ($r$) dinamis**, serta **3 halaman dashboard interaktif** bertema korporat biru Ford.

---

## Daftar Isi
1. [Struktur Repositori](#-struktur-repositori)
2. [Eksplorasi Variabel Utama & Audit Kualitas Data](#-eksplorasi-variabel-utama--audit-kualitas-data)
3. [Heatmap Matriks Korelasi Variabel](#-heatmap-matriks-korelasi-variabel)
4. [Arsitektur & Visualisasi Dashboard Power BI](#-arsitektur--visualisasi-dashboard-power-bi)
5. [Ringkasan Rumus DAX Utama](#-ringkasan-rumus-dax-utama)
6. [Temuan & Insight Utama](#-temuan--insight-utama)
7. [Peluang Bisnis & Rekomendasi Strategis](#-peluang-bisnis--rekomendasi-strategis)
8. [Cara Membuka Proyek di Power BI Desktop](#-cara-membuka-proyek-di-power-bi-desktop)

---

## 📁 Struktur Repositori

```text
fordgobike-powerbi-analytics/
├── FordGoBike_BI.pbip                        # File utama Power BI Project (buka di Power BI Desktop)
├── fordgobike_cleaned.csv                    # Dataset bersih (159.590 baris × 16 kolom, 26,2 MB)
├── FordGoBike_BI.SemanticModel/              # Model semantik TMSL (M Query, kolom kalkulasi, & DAX)
│   ├── definition.pbism
│   └── model.bim
├── FordGoBike_BI.Report/                     # Definisi laporan Power BI 3 halaman + tema & logo
│   ├── definition.pbir
│   ├── report.json
│   └── StaticResources/RegisteredResources/
│       ├── FordGoBikeTheme.json              # Tema kustom biru korporat (#0078D4 / #0B3B78)
│       └── ford_logo.png                     # Logo perusahaan pada header dashboard
├── assets/                                   # Visualisasi statis resolusi tinggi (hasil EDA Python)
│   ├── heatmap_korelasi_fordgobike.png
│   └── dashboard_analisis_fordgobike.png
├── docs/                                     # Dokumentasi teknis terperinci
│   ├── DAX_Formulas.md                       # Daftar lengkap seluruh DAX & arsitektur Heatmap Matrix
│   └── Data_Dictionary_dan_Audit.md          # Kamus data 16 kolom asli + 15 fitur turunan & audit
└── scripts/                                  # Skrip Python untuk reproduksi EDA, chart, & PBIP
    ├── eda_analysis.py
    ├── generate_charts.py
    └── build_powerbi_project.py
```

---

## 🔍 Eksplorasi Variabel Utama & Audit Kualitas Data

Dataset berisi **159.590 baris** dan **16 kolom asli** (0 *null*, 0 duplikat persis), ditambah **15 *Calculated Columns*** yang dibangun di Power BI untuk memperkaya analisis spasial, demografi, dan perilaku armada.

### Kelompok Variabel Utama
- **Metrik Fakta:** `duration_sec` (`61`–`1.487` detik; rata-rata `548,85` detik / `9,15` menit; median `487` detik / `8,12` menit).
- **Dimensi Spasial & Stasiun:** `start_station_id`, `start_station_name`, `start_station_latitude`, `start_station_longitude`, `end_station_id`, `end_station_name`, `end_station_latitude`, `end_station_longitude` (`330` stasiun unik di 3 klaster Bay Area).
- **Dimensi Demografi & Segmen:**
  - `user_type`: `Subscriber` (`146.251` / `91,64%`) vs `Customer` (`13.339` / `8,36%`).
  - `member_birth_year`: `1963`–`2001` (rata-rata `1985,95`; median `1988`; usia rata-rata `33,05` tahun pada basis 2019).
  - `member_gender`: `Male` (`74,67%`), `Female` (`23,29%`), `Other` (`2,03%`).
  - `bike_share_for_all_trip`: `No` (`90,41%`) vs `Yes` (`9,59%` — **100% berstatus `Subscriber`**).
- **Dimensi Armada:** `bike_id` (`11`–`6.645`, `4.618` unit sepeda aktif, rata-rata `34,56` trip/sepeda).
- **Fitur Turunan (DAX):** `Distance_km` (Haversine rata-rata `1,65` km), `Speed_kmh` (rata-rata `11,25` km/jam), `Region` (`San Francisco`, `East Bay`, `San Jose`), `Age_Group`, `Duration_Bucket`, `Bike_ID_Tier`, dan `Is_Round_Trip` (`1,39%`).

### Temuan Audit Kualitas Data (Penting untuk BI)
1. **Kolom `start_time` & `end_time` Terpotong (`MM:SS.d`):** Seluruh `159.590` baris hanya menyimpan menit dan detik (`7` karakter, mis. `55:35.1`) akibat pemformatan ekspor CSV/Excel. **Analisis jam sibuk (*peak hour*) maupun hari kerja vs akhir pekan tidak valid dilakukan dari kolom ini** sebelum sumber data mentah ISO-8601 dipulihkan.
2. **161 Baris `"missing"` pada ID/Nama Stasiun:** Terdapat `161` baris dengan nilai `"missing"` pada `start_station_id`/`name` dan `end_station_id`/`name` — **100% berada di wilayah San Jose** (koordinat lat/lon tetap valid).
3. **Pemangkasan *Outlier* Bawaan:** Nilai `duration_sec` dibatasi pada `<= 1.487` detik (`~24,8` menit) dan `member_birth_year >= 1963`.

> Detail lengkap kamus data tersedia di [`docs/Data_Dictionary_dan_Audit.md`](docs/Data_Dictionary_dan_Audit.md).

---

## 🔥 Heatmap Matriks Korelasi Variabel

![Heatmap Matriks Korelasi Variabel Ford GoBike](assets/heatmap_korelasi_fordgobike.png)

### Korelasi Kunci (Pearson $r$)
| Pasangan Variabel | Pearson $r$ | Kekuatan & Arah | Interpretasi Bisnis |
|---|---:|---|---|
| **Durasi (detik) $\leftrightarrow$ Jarak Tempuh (km)** | **`+0,78`** | Kuat Positif | Semakin jauh jarak Haversine antar stasiun, semakin lama durasi sewa (`Spearman = +0,81`). |
| **Koordinat Asal $\leftrightarrow$ Tujuan (Lat / Lon)** | **`+0,99`** | Sangat Kuat Positif | Perjalanan didominasi rute mikro-mobilitas pendek di dalam kota masing-masing (`0` trip lintas wilayah). |
| **Latitude $\leftrightarrow$ Longitude** | **`-0,69`** | Kuat Negatif | Geografi diagonal koridor Bay Area (San Francisco di barat-utara menuju San Jose di tenggara). |
| **Program BSFA $\leftrightarrow$ Longitude / Latitude** | **`+0,52` / `-0,45`** | Sedang–Kuat | Penetrasi subsidi *Bike Share for All* sangat terkonsentrasi di San Jose (`77,02%` trip di San Jose). |
| **Kecepatan (km/j) $\leftrightarrow$ Round-Trip** | **`-0,36`** | Sedang Negatif | Trip pulang-pergi ke stasiun sama memiliki perpindahan garis lurus `0` km (indikasi rekreasi). |
| **Kecepatan (km/j) $\leftrightarrow$ Jarak Tempuh (km)** | **`+0,35`** | Sedang Positif | Rute lebih jauh mencatat kecepatan efektif lebih tinggi karena waktu *undocking/docking* teramortisasi. |
| **Durasi (detik) $\leftrightarrow$ Kecepatan (km/j)** | **`-0,21`** | Lemah Negatif | Sewa berdurasi lama (15–25 mnt) cenderung berkecepatan santai (rekreasi/`Customer`). |
| **Durasi (detik) $\leftrightarrow$ Subscriber (1/0)** | **`-0,17`** | Lemah Negatif | `Subscriber` bersepeda jauh lebih singkat (`8,89` mnt) dibanding `Customer` (`11,93` mnt). |
| **Bike ID $\leftrightarrow$ Kecepatan (km/j)** | **`+0,16`** | Lemah Positif | Unit `bike_id > 4000` mencatat kecepatan rata-rata ~15% lebih cepat (indikasi armada baru/e-bike). |

---

## 📊 Arsitektur & Visualisasi Dashboard Power BI

![Dashboard Analisis Ford GoBike](assets/dashboard_analisis_fordgobike.png)

Proyek Power BI ([`FordGoBike_BI.pbip`](FordGoBike_BI.pbip)) dirancang dengan **3 halaman laporan** bertema biru korporat (`#0078D4` kanvas, `#0B3B78` header & sidebar filter, kartu putih rounded `#FFFFFF`):

1. **`1. Executive Overview`**
   - **Header & Slicer Sinkron:** Logo Ford, Slicer Tile `WILAYAH` & `TIPE PENGGUNA`, serta Sidebar Slicer *checkbox* (`Program BSFA`, `Gender`, `Kelompok Usia`).
   - **5 KPI Cards:** `Total Perjalanan`, `Rata-rata Durasi (Menit)`, `Rata-rata Jarak (km)`, `Porsi Subscriber`, dan `Adopsi BSFA`.
   - **4 Grafik Utama:** *Stacked Bar* (Wilayah × Tipe Pengguna), *Clustered Column* (Distribusi Durasi), *Combo Chart* (Demografi Usia × Adopsi BSFA), dan *Donut Chart* (Gender).
2. **`2. Operasional & Stasiun`**
   - *Scatter Chart* (`Avg Distance` vs `Avg Duration` per stasiun, ukuran = volume trip, warna = wilayah).
   - *Combo Chart* (`Bike_ID_Tier` vs `Total Trips` & `Avg Speed`).
   - Dua *Clustered Bar Chart* dengan filter **Top-10 dinamis**: **Top 10 Stasiun Surplus** (hijau `+`) & **Top 10 Stasiun Defisit** (merah `-`).
3. **`3. Heatmap Korelasi`**
   - Visual **Matrix (`pivotTable`)** yang menghitung **Korelasi Pearson ($r$)** secara dinamis menggunakan tabel parameter `VarX` × `VarY` dan pewarnaan otomatis (*Conditional Formatting* berbasis DAX hex color), sehingga saat Slicer diklik, seluruh matriks korelasi terhitung ulang otomatis!

---

## 🧮 Ringkasan Rumus DAX Utama

```dax
// Calculated Column: Jarak Haversine (km)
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

// Measure: Arus Bersih Stasiun (Surplus vs Defisit Rebalancing)
Station Arrivals =
CALCULATE(
    COUNTROWS('fordgobike_cleaned'),
    REMOVEFILTERS('fordgobike_cleaned'[start_station_name]),
    TREATAS(VALUES('fordgobike_cleaned'[start_station_name]), 'fordgobike_cleaned'[end_station_name])
)

Station Net Flow = [Station Arrivals] - [Total Trips]
```

> Seluruh 15 *Calculated Columns* dan 15 *Measures* (termasuk rumus `Korelasi Pearson (r)` & `Korelasi Warna Hex`) terdokumentasi di [`docs/DAX_Formulas.md`](docs/DAX_Formulas.md).

---

## 💡 Temuan & Insight Utama

| Wilayah | Total Trip | Porsi | Avg Durasi | Avg Jarak | Avg Speed | Subscriber | Adopsi BSFA |
|---|---:|---:|---:|---:|---:|---:|---:|
| **San Francisco** | `115.147` | `72,15%` | `9,72 mnt` | `1,75 km` | `11,18 km/j` | `90,72%` | `3,74%` |
| **East Bay** | `36.750` | `23,03%` | `7,70 mnt` | `1,44 km` | `11,76 km/j` | `93,24%` | `13,80%` |
| **San Jose** | `7.693` | `4,82%` | `7,50 mnt` | `1,14 km` | `9,76 km/j` | `97,88%` | `77,02%` |

1. **3 Pasar Terisolasi Total:** `0` perjalanan lintas wilayah; tiap klaster memiliki karakter unik.
2. **Ketimpangan Arus Stasiun (*Rebalancing Bottleneck*):** Stasiun transit utama menumpuk sepeda — `SF Caltrain Station 2 (Townsend St at 4th St)` surplus **`+1.245`**, `Montgomery St BART Station` **`+724`**, `SF Ferry Building` **`+554`**. Sebaliknya, stasiun dekat kampus UC Berkeley & area menanjak defisit — `Bancroft Way at College Ave` **`-622`**, `Haste St at College Ave` **`-321`**, `Broderick St at Oak St` **`-261`**.
3. **Sinyal Keunggulan Unit `bike_id > 4000`:** Di dalam San Francisco sendiri, sepeda dengan ID `>4000` melaju **~15% lebih cepat** (`11,50–11,54` vs `9,92–10,01` km/j) dalam durasi sewa yang sama (`~9,7` menit).
4. **Efek Pareto Ketat:** **20% stasiun teratas** (`66` dari `330`) menyumbang **`51,95%`** trip; **20% sepeda teratas** (`924` dari `4.618`) melayani **`53,12%`** trip, sedangkan `524` sepeda (`11,35%`) hanya melayani `<= 5` trip.
5. **Kontras `Customer` vs `Subscriber`:** `Customer` (`8,36%`) bersepeda **34,1% lebih lama** (`11,93` vs `8,89` mnt) dan **2,36x lebih sering melakukan *round-trip*** (`2,95%` vs `1,25%`).

---

## 🚀 Peluang Bisnis & Rekomendasi Strategis

1. **Konversi `Customer` ke Keanggotaan Berulang:** Targetkan segmen `Customer` di San Francisco (`10.690` trip, terutama koridor `Ferry Building` & `Embarcadero` berdurasi `15–25` menit) dengan promo *Pass Akhir Pekan → Diskon Bulan Pertama Subscriber*.
2. **Program Insentif Pengendara (*Crowdsourced Rebalancing*):** Berikan kredit poin bagi anggota yang memindahkan sepeda dari titik surplus (`SF Caltrain 2`, `Montgomery BART`) ke titik defisit (`Howard St at Beale St`, area tanjakan SF, dan Berkeley) untuk menekan biaya truk logistik.
3. **Audit & Relokasi `524` Sepeda Berutilisasi Rendah:** Periksa status fisik atau pindahkan `11,35%` armada yang hanya mencatat `<= 5` perjalanan menuju koridor permintaan tinggi.
4. **Ekspansi Komuter Korporasi di San Jose:** Penetrasi BSFA mencapai `77,02%` sementara porsi `Customer` hanya `2,12%` — peluang besar menjalin kemitraan B2B *corporate commuter pass* di sekitar `San Jose Diridon Station`.
5. **Perbaikan Pipeline ETL Waktu:** Pulihkan format ISO-8601 penuh pada `start_time` & `end_time` serta lengkapi ID stasiun `161` baris `"missing"` di San Jose agar dashboard produksi dapat menampilkan analisis *Peak Hour* & *Weekday vs Weekend*.

---

## 🖥️ Cara Membuka Proyek di Power BI Desktop

1. Clone repositori ini:
   ```bash
   git clone https://github.com/Rehanpyt1/fordgobike-powerbi-analytics.git
   ```
2. Buka **`FordGoBike_BI.pbip`** menggunakan **Microsoft Power BI Desktop** (versi 2.140 / 25.02 atau lebih baru; pastikan fitur *Power BI Project (.pbip) save option* aktif di *Options → Preview features* jika diminta).
3. Jika lokasi folder clone berbeda dari path default, perbarui sumber file CSV melalui **Home → Transform data → Data source settings → Change Source**, lalu arahkan ke file `fordgobike_cleaned.csv` di folder repositori lokal Anda dan klik **Refresh**.
