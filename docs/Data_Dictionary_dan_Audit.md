# Kamus Data & Audit Kualitas Dataset (`fordgobike_cleaned.csv`)

- **Total Baris:** `159.590`
- **Total Kolom Asli:** `16`
- **Nilai Kosong (*Null*):** `0`
- **Baris Duplikat Persis:** `0`

---

## 1. Kamus 16 Kolom Sumber

| No | Nama Kolom | Tipe Data | Nilai Unik | Rentang / Distribusi Nilai | Catatan Audit |
|---|---|---|---:|---|---|
| 1 | `duration_sec` | `int64` | `1.427` | `61`–`1.487` detik (Mean `548,85`; Median `487`) | *Outlier* durasi `>1.487` dtk telah dibersihkan. |
| 2 | `start_time` | `string` | `35.598` | Format `MM:SS.d` (7 karakter pada 100% baris) | **Terpotong:** Tanggal & jam hilang akibat format Excel `mm:ss.0`. |
| 3 | `end_time` | `string` | `35.574` | Format `MM:SS.d` (7 karakter pada 100% baris) | **Terpotong:** Tanggal & jam hilang akibat format Excel `mm:ss.0`. |
| 4 | `start_station_id` | `string` | `330` | ID numerik berbentuk teks (mis. `"300.0"`) & `"missing"` | `161` baris bernilai `"missing"` (seluruhnya di San Jose). |
| 5 | `start_station_name` | `string` | `330` | Terbanyak: `Market St at 10th St` (`3.478` trip) | `161` baris bernilai `"missing"` (seluruhnya di San Jose). |
| 6 | `start_station_latitude` | `float64` | `333` | `37,317298` – `37,880222` | Koordinat valid di semua `159.590` baris. |
| 7 | `start_station_longitude` | `float64` | `334` | `-122,453705` – `-121,874119` | Koordinat valid di semua `159.590` baris. |
| 8 | `end_station_id` | `string` | `330` | ID numerik berbentuk teks & `"missing"` | `161` baris bernilai `"missing"` (seluruhnya di San Jose). |
| 9 | `end_station_name` | `string` | `330` | Terbanyak: `SF Caltrain Station 2` (`4.474` trip) | `161` baris bernilai `"missing"` (seluruhnya di San Jose). |
| 10 | `end_station_latitude` | `float64` | `334` | `37,317298` – `37,880222` | Koordinat valid di semua `159.590` baris. |
| 11 | `end_station_longitude` | `float64` | `334` | `-122,453705` – `-121,874119` | Koordinat valid di semua `159.590` baris. |
| 12 | `bike_id` | `int64` | `4.618` | `11` – `6.645` (Mean `4.486,89`; Median `4.960`) | Rata-rata `34,56` trip/sepeda; `524` unit `<= 5` trip. |
| 13 | `user_type` | `string` | `2` | `Subscriber` (`146.251`), `Customer` (`13.339`) | `91,64%` pelanggan berlangganan. |
| 14 | `member_birth_year` | `float64` | `39` | `1963` – `2001` (Mean `1985,95`; Median `1988`) | *Outlier* tahun lahir `<1963` telah dipangkas. |
| 15 | `member_gender` | `string` | `3` | `Male` (`119.172`), `Female` (`37.174`), `Other` (`3.244`) | `74,67%` Laki-laki, `23,29%` Perempuan, `2,03%` Lainnya. |
| 16 | `bike_share_for_all_trip` | `string` | `2` | `No` (`144.286`), `Yes` (`15.304`) | `100%` peserta `Yes` berstatus `Subscriber`. |

---

## 2. Rangkuman Audit Spasial & Implikasi BI

- **Kultur Parsing CSV:** Angka desimal pada file CSV memakai titik (`.`) sehingga pada Power BI Desktop dengan sistem berbahasa Indonesia, transformasi tipe Power Query wajib menyertakan kultur `"en-US"`.
- **Isolasi 3 Wilayah (`0` Perjalanan Lintas-Wilayah):**
  - **San Francisco** (`lat >= 37,55` dan `lon <= -122,35`): `115.147` trip (`72,15%`), `156` stasiun, `2.329` sepeda.
  - **East Bay / Oakland–Berkeley** (`lat >= 37,55` dan `lon > -122,35`): `36.750` trip (`23,03%`), `127` stasiun, `1.798` sepeda.
  - **San Jose** (`lat < 37,55`): `7.693` trip (`4,82%`), `47` stasiun, `524` sepeda.
