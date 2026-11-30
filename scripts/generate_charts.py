import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set high-res clean style
plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(REPO_ROOT, "fordgobike_cleaned.csv")
artifact_dir = os.path.join(REPO_ROOT, "assets")
scratch_dir = os.path.join(REPO_ROOT, "docs")
os.makedirs(artifact_dir, exist_ok=True)
os.makedirs(scratch_dir, exist_ok=True)

df = pd.read_csv(csv_path, low_memory=False)

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2.0) ** 2
    return 2 * R * np.arcsin(np.minimum(1.0, np.sqrt(a)))

df["duration_min"] = df["duration_sec"] / 60.0
df["distance_km"] = haversine_km(
    df["start_station_latitude"], df["start_station_longitude"],
    df["end_station_latitude"], df["end_station_longitude"]
)
df["speed_kmh"] = df["distance_km"] / (df["duration_sec"] / 3600.0)
df["is_round_trip"] = (df["start_station_name"] == df["end_station_name"]).astype(int)
df["approx_age_2019"] = 2019 - df["member_birth_year"]
df["is_subscriber"] = (df["user_type"] == "Subscriber").astype(int)
df["is_male"] = (df["member_gender"] == "Male").astype(int)
df["is_bsfa"] = (df["bike_share_for_all_trip"] == "Yes").astype(int)
df["region"] = np.where(df["start_station_latitude"] < 37.55, "San Jose",
               np.where(df["start_station_longitude"] > -122.35, "East Bay", "San Francisco"))

# 1. CORRELATION HEATMAP (12 key variables)
corr_map = {
    "duration_sec": "Durasi (detik)",
    "distance_km": "Jarak Tempuh (km)",
    "speed_kmh": "Kecepatan (km/j)",
    "is_round_trip": "Round-Trip (1/0)",
    "member_birth_year": "Tahun Lahir",
    "is_subscriber": "Subscriber (1/0)",
    "is_male": "Gender Pria (1/0)",
    "is_bsfa": "Program BSFA (1/0)",
    "start_station_latitude": "Latitude Asal",
    "start_station_longitude": "Longitude Asal",
    "end_station_latitude": "Latitude Tujuan",
    "bike_id": "Bike ID (Armada)"
}
corr_df = df[list(corr_map.keys())].rename(columns=corr_map).corr(method="pearson")

fig, ax = plt.subplots(figsize=(12.5, 9.8), dpi=220)
mask = np.triu(np.ones_like(corr_df, dtype=bool), k=1)
cmap = sns.diverging_palette(220, 15, s=85, l=48, as_cmap=True)

sns.heatmap(
    corr_df,
    mask=mask,
    cmap=cmap,
    vmin=-1.0,
    vmax=1.0,
    center=0,
    square=True,
    annot=True,
    fmt=".2f",
    annot_kws={"size": 9.5, "weight": "semibold"},
    linewidths=0.8,
    linecolor="#FFFFFF",
    cbar_kws={"shrink": 0.78, "label": "Koefisien Korelasi Pearson (r)"},
    ax=ax
)

ax.set_title(
    "Heatmap Matriks Korelasi Variabel pada Dataset Ford GoBike (n = 159.590)\n"
    "Kombinasi Variabel Numerik Asli, Fitur Turunan Spasial (Jarak & Kecepatan), dan Indikator Biner",
    fontsize=13.5, fontweight="bold", pad=16, color="#0F172A", loc="left"
)
plt.xticks(rotation=35, ha="right", fontsize=10, color="#1E293B")
plt.yticks(rotation=0, fontsize=10, color="#1E293B")

# Add subtle callout note
fig.text(
    0.02, 0.012,
    "Catatan: Variabel 'start_time' & 'end_time' berformat MM:SS.d (tanpa jam/tanggal) sehingga dikecualikan; "
    "korelasi terkuat non-koordinat: Durasi ↔ Jarak (r = +0,78) dan Program BSFA ↔ Longitude/Wilayah San Jose (r = +0,52).",
    fontsize=8.5, color="#475569"
)
plt.tight_layout(rect=[0, 0.035, 1, 1])
heatmap_path = artifact_dir + r"\heatmap_korelasi_fordgobike.png"
plt.savefig(heatmap_path, dpi=220, facecolor="#FFFFFF")
plt.close()

# 2. MULTI-PANEL DASHBOARD VISUALIZATION
fig, axes = plt.subplots(2, 3, figsize=(18, 10.5), dpi=200)
fig.patch.set_facecolor("#F8FAFC")

# Panel 1: Volume & User Type by Region
ax = axes[0, 0]
reg_order = ["San Francisco", "East Bay", "San Jose"]
reg_ct = pd.crosstab(df["region"], df["user_type"]).reindex(reg_order)
x = np.arange(len(reg_order))
p1 = ax.bar(x, reg_ct["Subscriber"], color="#0F766E", label="Subscriber (91,6%)", width=0.55)
p2 = ax.bar(x, reg_ct["Customer"], bottom=reg_ct["Subscriber"], color="#F59E0B", label="Customer (8,4%)", width=0.55)
ax.set_xticks(x)
ax.set_xticklabels(reg_order, fontsize=9.5, fontweight="semibold")
ax.set_title("1. Volume Trip & Tipe Pengguna per Wilayah", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_ylabel("Jumlah Perjalanan", fontsize=9.5, color="#334155")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: f"{int(val/1000)}k" if val >= 1000 else f"{int(val)}"))
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
for i, reg in enumerate(reg_order):
    tot = reg_ct.loc[reg].sum()
    pct = tot / len(df) * 100
    ax.text(i, tot + 2500, f"{tot:,}\n({pct:.1f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F172A")
ax.set_ylim(0, 136000)

# Panel 2: Duration Distribution by User Type (Normalized KDE/Hist)
ax = axes[0, 1]
sub_dur = df.loc[df["user_type"] == "Subscriber", "duration_min"]
cus_dur = df.loc[df["user_type"] == "Customer", "duration_min"]
bins = np.linspace(1, 25, 25)
ax.hist(sub_dur, bins=bins, density=True, alpha=0.55, color="#0F766E", label="Subscriber (Med: 7,9 mnt)")
ax.hist(cus_dur, bins=bins, density=True, alpha=0.55, color="#F59E0B", label="Customer (Med: 11,3 mnt)")
ax.axvline(sub_dur.median(), color="#0F766E", linestyle="--", linewidth=1.8)
ax.axvline(cus_dur.median(), color="#D97706", linestyle="--", linewidth=1.8)
ax.set_title("2. Distribusi Durasi Sewa (Menit) per Tipe Pengguna", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_xlabel("Durasi Perjalanan (Menit)", fontsize=9.5, color="#334155")
ax.set_ylabel("Proporsi Kepadatan", fontsize=9.5, color="#334155")
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="upper right")

# Panel 3: Distance vs Duration Scatter + Trendlines (Sampled for clarity)
ax = axes[0, 2]
rng = np.random.default_rng(42)
sub_sample = df[df["user_type"] == "Subscriber"].sample(2500, random_state=42)
cus_sample = df[df["user_type"] == "Customer"].sample(1200, random_state=42)
ax.scatter(sub_sample["distance_km"], sub_sample["duration_min"], alpha=0.22, s=12, color="#0F766E", label="Subscriber")
ax.scatter(cus_sample["distance_km"], cus_sample["duration_min"], alpha=0.30, s=14, color="#F59E0B", label="Customer")
# Trendlines on full dataset
for ut, col in [("Subscriber", "#064E3B"), ("Customer", "#B45309")]:
    d_ut = df[df["user_type"] == ut]
    m, b = np.polyfit(d_ut["distance_km"], d_ut["duration_min"], 1)
    xs = np.linspace(0, 6.5, 50)
    ax.plot(xs, m * xs + b, color=col, linewidth=2.2)
ax.set_title("3. Korelasi Jarak vs Durasi (r = +0,78)", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_xlabel("Jarak Garis Lurus Haversine (km)", fontsize=9.5, color="#334155")
ax.set_ylabel("Durasi (Menit)", fontsize=9.5, color="#334155")
ax.set_xlim(0, 6.5)
ax.set_ylim(0, 26)
ax.grid(True, linestyle="--", alpha=0.35)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="lower right")

# Panel 4: Age Group Volume & BSFA Adoption Rate
ax = axes[1, 0]
age_bins = [17, 24, 34, 44, 54, 100]
age_labels = ["18-24", "25-34", "35-44", "45-54", "55+"]
df["age_group"] = pd.cut(df["approx_age_2019"], bins=age_bins, labels=age_labels)
age_agg = df.groupby("age_group", observed=False).agg(
    trips=("duration_sec", "count"),
    bsfa_pct=("is_bsfa", lambda s: s.mean() * 100)
)
bars = ax.bar(age_labels, age_agg["trips"], color="#2563EB", alpha=0.82, width=0.52, label="Total Trip")
ax.set_title("4. Demografi Usia & Adopsi Program BSFA (%)", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_ylabel("Jumlah Perjalanan", fontsize=9.5, color="#1D4ED8")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: f"{int(val/1000)}k"))
ax.set_ylim(0, 95000)
ax.grid(axis="y", linestyle="--", alpha=0.35)
ax.set_axisbelow(True)
for i, v in enumerate(age_agg["trips"]):
    ax.text(i, v + 1800, f"{v/1000:.1f}k", ha="center", va="bottom", fontsize=8.5, color="#1E3A8A", fontweight="bold")
ax2 = ax.twinx()
ax2.plot(age_labels, age_agg["bsfa_pct"], color="#DC2626", marker="o", linewidth=2.2, label="BSFA (%)")
ax2.set_ylabel("Adopsi BSFA (%)", fontsize=9.5, color="#DC2626")
ax2.set_ylim(0, 30)
for i, v in enumerate(age_agg["bsfa_pct"]):
    offset_y = -2.2 if i == 1 else 1.3
    ax2.text(
        i, v + offset_y, f"{v:.1f}%", ha="center", va="center", fontsize=8.3,
        color="#B91C1C", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#FECACA", alpha=0.92)
    )

# Panel 5: Top 5 Surplus vs Top 5 Deficit Stations (Net Flow)
ax = axes[1, 1]
starts = df["start_station_name"].value_counts()
ends = df["end_station_name"].value_counts()
flow = pd.DataFrame({"starts": starts, "ends": ends}).fillna(0).astype(int)
flow["net_flow"] = flow["ends"] - flow["starts"]
top_def = flow.sort_values("net_flow").head(5)
top_sur = flow.sort_values("net_flow", ascending=False).head(5).iloc[::-1]
combined_flow = pd.concat([top_def, top_sur])

def shorten(name):
    name = name.replace("San Francisco ", "SF ").replace(" Station", " Stn").replace(" (Townsend St at 4th St)", "")
    name = name.replace(" (Market St at 2nd St)", "").replace(" (Harry Bridges Plaza)", "")
    return name[:32] + ("..." if len(name) > 32 else "")

short_names = [shorten(n) for n in combined_flow.index]
colors_flow = ["#EF4444" if v < 0 else "#10B981" for v in combined_flow["net_flow"]]
y_pos = np.arange(len(short_names))
ax.barh(y_pos, combined_flow["net_flow"], color=colors_flow, height=0.62)
ax.axvline(0, color="#334155", linewidth=1.0)
ax.set_yticks(y_pos)
ax.set_yticklabels(short_names, fontsize=8)
ax.set_title("5. Ketidakseimbangan Arus Stasiun (Net Flow)", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_xlabel("Net Flow (Tiba - Berangkat)", fontsize=9.5, color="#334155")
ax.set_xlim(-850, 1520)
ax.grid(axis="x", linestyle="--", alpha=0.35)
ax.set_axisbelow(True)
for i, v in enumerate(combined_flow["net_flow"]):
    offset = 28 if v >= 0 else -28
    ha = "left" if v >= 0 else "right"
    ax.text(v + offset, i, f"{v:+d}", va="center", ha=ha, fontsize=8, fontweight="bold", color="#0F172A")

# Panel 6: Bike ID Tier Speed & Volume
ax = axes[1, 2]
df["bike_tier"] = pd.cut(df["bike_id"], bins=[0, 2000, 4000, 5500, 7000], labels=["1–2000", "2001–4000", "4001–5500", "5501+"])
tier_agg = df.groupby("bike_tier", observed=False).agg(
    trips=("duration_sec", "count"),
    avg_speed=("speed_kmh", "mean"),
    avg_dist=("distance_km", "mean")
)
ax.bar(tier_agg.index.astype(str), tier_agg["trips"], color="#6366F1", alpha=0.78, width=0.5, label="Volume Trip")
ax.set_title("6. Performa Kecepatan & Volume per Tier Bike ID", fontsize=11, fontweight="bold", color="#0F172A", loc="left")
ax.set_xlabel("Rentang Bike ID (Generasi Armada)", fontsize=9.5, color="#334155")
ax.set_ylabel("Jumlah Perjalanan", fontsize=9.5, color="#4338CA")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: f"{int(val/1000)}k"))
ax.set_ylim(0, 92000)
ax.grid(axis="y", linestyle="--", alpha=0.35)
ax.set_axisbelow(True)
ax3 = ax.twinx()
ax3.plot(tier_agg.index.astype(str), tier_agg["avg_speed"], color="#0D9488", marker="s", linewidth=2.4, label="Avg Speed (km/j)")
ax3.set_ylabel("Kecepatan Rata-rata (km/jam)", fontsize=9.5, color="#0D9488")
ax3.set_ylim(9.0, 12.6)
for i, v in enumerate(tier_agg["avg_speed"]):
    dy = 0.22 if i != 1 else -0.25
    ax3.text(
        i, v + dy, f"{v:.2f} km/j", ha="center", va="center", fontsize=8.3,
        fontweight="bold", color="#0F766E",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#99F6E4", alpha=0.92)
    )

for row in axes:
    for a in row:
        a.set_facecolor("#FFFFFF")
        a.spines["top"].set_visible(False)

fig.suptitle(
    "Ford GoBike Business Intelligence — Ringkasan Visualisasi Eksplorasi Data (n = 159.590 Perjalanan)",
    fontsize=15, fontweight="bold", color="#0F172A", y=0.98
)
plt.tight_layout(rect=[0, 0.01, 1, 0.945])
dash_png_path = artifact_dir + r"\dashboard_analisis_fordgobike.png"
plt.savefig(dash_png_path, dpi=200, facecolor="#F8FAFC")
plt.close()

# 3. EXPORT EXACT SUMMARY JSON FOR INTERACTIVE HTML DASHBOARD
def compute_slice_summary(sub_df):
    n = len(sub_df)
    starts_s = sub_df["start_station_name"].value_counts()
    ends_s = sub_df["end_station_name"].value_counts()
    fl = pd.DataFrame({"starts": starts_s, "ends": ends_s}).fillna(0).astype(int)
    fl["net_flow"] = fl["ends"] - fl["starts"]
    top_surplus = [{"name": k, "net": int(v["net_flow"]), "starts": int(v["starts"]), "ends": int(v["ends"])}
                   for k, v in fl.sort_values("net_flow", ascending=False).head(5).iterrows()]
    top_deficit = [{"name": k, "net": int(v["net_flow"]), "starts": int(v["starts"]), "ends": int(v["ends"])}
                   for k, v in fl.sort_values("net_flow", ascending=True).head(5).iterrows()]

    dur_bins_s = [0, 300, 600, 900, 1200, 1500]
    dur_labels_s = ["1–5 mnt", "5–10 mnt", "10–15 mnt", "15–20 mnt", "20–25 mnt"]
    sub_df = sub_df.copy()
    sub_df["dur_b"] = pd.cut(sub_df["duration_sec"], bins=dur_bins_s, labels=dur_labels_s)
    dur_dist = sub_df.groupby("dur_b", observed=False).size().reindex(dur_labels_s, fill_value=0).tolist()

    age_b = [17, 24, 34, 44, 54, 100]
    age_l = ["18–24", "25–34", "35–44", "45–54", "55+"]
    sub_df["age_g"] = pd.cut(sub_df["approx_age_2019"], bins=age_b, labels=age_l)
    age_grp = sub_df.groupby("age_g", observed=False).agg(
        trips=("duration_sec", "count"),
        bsfa=("is_bsfa", lambda x: round(float(x.mean() * 100), 2) if len(x) else 0.0)
    ).reindex(age_l).fillna(0)

    tier_l = ["1–2000", "2001–4000", "4001–5500", "5501+"]
    sub_df["b_tier"] = pd.cut(sub_df["bike_id"], bins=[0, 2000, 4000, 5500, 7000], labels=tier_l)
    tier_grp = sub_df.groupby("b_tier", observed=False).agg(
        trips=("duration_sec", "count"),
        speed=("speed_kmh", lambda x: round(float(x.mean()), 2) if len(x) else 0.0),
        dist=("distance_km", lambda x: round(float(x.mean()), 2) if len(x) else 0.0)
    ).reindex(tier_l).fillna(0)

    reg_l = ["San Francisco", "East Bay", "San Jose"]
    reg_grp = sub_df.groupby("region").agg(
        trips=("duration_sec", "count"),
        sub_trips=("is_subscriber", "sum")
    ).reindex(reg_l, fill_value=0)

    gender_l = ["Male", "Female", "Other"]
    gen_grp = sub_df["member_gender"].value_counts().reindex(gender_l, fill_value=0).tolist()

    # Correlation matrix for slice (10 core vars)
    c_cols = [
        "duration_sec", "distance_km", "speed_kmh", "is_round_trip",
        "member_birth_year", "is_subscriber", "is_male", "is_bsfa",
        "start_station_latitude", "start_station_longitude", "bike_id"
    ]
    c_labels = [
        "Durasi", "Jarak (km)", "Kecepatan", "Round-Trip",
        "Thn Lahir", "Subscriber", "Pria", "BSFA",
        "Latitude", "Longitude", "Bike ID"
    ]
    c_mat = sub_df[c_cols].corr(method="pearson").fillna(0).round(3).values.tolist()

    return {
        "kpis": {
            "total_trips": int(n),
            "pct_total": round(n / len(df) * 100, 2),
            "avg_dur_min": round(float(sub_df["duration_min"].mean()), 2),
            "med_dur_min": round(float(sub_df["duration_min"].median()), 2),
            "avg_dist_km": round(float(sub_df["distance_km"].mean()), 2),
            "avg_speed_kmh": round(float(sub_df["speed_kmh"].mean()), 2),
            "subscriber_pct": round(float(sub_df["is_subscriber"].mean() * 100), 2),
            "bsfa_pct": round(float(sub_df["is_bsfa"].mean() * 100), 2),
            "round_trip_pct": round(float(sub_df["is_round_trip"].mean() * 100), 2),
            "active_bikes": int(sub_df["bike_id"].nunique()),
            "active_stations": int(sub_df["start_station_name"].nunique()),
            "avg_age": round(float(sub_df["approx_age_2019"].mean()), 1)
        },
        "regions": {
            "labels": reg_l,
            "total": [int(x) for x in reg_grp["trips"].tolist()],
            "subscriber": [int(x) for x in reg_grp["sub_trips"].tolist()],
            "customer": [int(t - s) for t, s in zip(reg_grp["trips"].tolist(), reg_grp["sub_trips"].tolist())]
        },
        "dur_buckets": {"labels": dur_labels_s, "counts": [int(x) for x in dur_dist]},
        "age_groups": {
            "labels": age_l,
            "trips": [int(x) for x in age_grp["trips"].tolist()],
            "bsfa_pct": [float(x) for x in age_grp["bsfa"].tolist()]
        },
        "bike_tiers": {
            "labels": tier_l,
            "trips": [int(x) for x in tier_grp["trips"].tolist()],
            "speed": [float(x) for x in tier_grp["speed"].tolist()],
            "dist": [float(x) for x in tier_grp["dist"].tolist()]
        },
        "gender": {"labels": gender_l, "counts": [int(x) for x in gen_grp]},
        "station_flow": {"surplus": top_surplus, "deficit": top_deficit},
        "corr": {"labels": c_labels, "matrix": c_mat}
    }

slices = {
    "ALL": df,
    "San Francisco": df[df["region"] == "San Francisco"],
    "East Bay": df[df["region"] == "East Bay"],
    "San Jose": df[df["region"] == "San Jose"],
    "Subscriber": df[df["user_type"] == "Subscriber"],
    "Customer": df[df["user_type"] == "Customer"]
}

out_json = {k: compute_slice_summary(v) for k, v in slices.items()}
with open(scratch_dir + r"\dashboard_data.json", "w", encoding="utf-8") as f:
    json.dump(out_json, f, ensure_ascii=False, indent=2)

print("Generated PNGs and JSON successfully!")
print("Heatmap:", heatmap_path)
print("Dashboard PNG:", dash_png_path)
