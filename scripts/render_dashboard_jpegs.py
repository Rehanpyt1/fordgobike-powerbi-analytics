import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from PIL import Image

plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO_ROOT, "fordgobike_cleaned.csv")
LOGO_PATH = os.path.join(REPO_ROOT, "FordGoBike_BI.Report", "StaticResources", "RegisteredResources", "ford_logo.png")
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# Load and enrich data exactly matching model.bim DAX
df = pd.read_csv(CSV_PATH, low_memory=False)

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2.0) ** 2
    return 2 * R * np.arcsin(np.minimum(1.0, np.sqrt(a)))

df["Duration_Min"] = df["duration_sec"] / 60.0
df["Distance_km"] = haversine_km(
    df["start_station_latitude"], df["start_station_longitude"],
    df["end_station_latitude"], df["end_station_longitude"]
)
df["Speed_kmh"] = df["Distance_km"] / (df["duration_sec"] / 3600.0)
df["Is_Round_Trip"] = (df["start_station_name"] == df["end_station_name"]).astype(int)
df["Region"] = np.where(df["start_station_latitude"] < 37.55, "San Jose",
               np.where(df["start_station_longitude"] > -122.35, "East Bay", "San Francisco"))
df["Age_2019"] = (2019 - df["member_birth_year"]).astype(int)
df["Age_Group"] = pd.cut(df["Age_2019"], bins=[17, 24, 34, 44, 54, 100], labels=["18-24", "25-34", "35-44", "45-54", "55+"])
df["Duration_Bucket"] = pd.cut(df["duration_sec"], bins=[0, 300, 600, 900, 1200, 1500],
                               labels=["1-5 mnt", "5-10 mnt", "10-15 mnt", "15-20 mnt", "20-25 mnt"])
df["Bike_ID_Tier"] = pd.cut(df["bike_id"], bins=[0, 2000, 4000, 5500, 7000],
                            labels=["1-2000", "2001-4000", "4001-5500", "5501+"])
df["Is_Subscriber"] = (df["user_type"] == "Subscriber").astype(int)
df["Is_Male"] = (df["member_gender"] == "Male").astype(int)
df["Is_BSFA"] = (df["bike_share_for_all_trip"] == "Yes").astype(int)

CANVAS_W, CANVAS_H = 1280.0, 720.0
DPI = 160
FIG_W, FIG_H = CANVAS_W / 100.0, CANVAS_H / 100.0  # 2048 x 1152 px crisp JPEG

def pbi_rect(x, y, w, h):
    """Convert Power BI top-left (x, y, w, h) to matplotlib figure fraction [left, bottom, width, height]."""
    return [x / CANVAS_W, 1.0 - (y + h) / CANVAS_H, w / CANVAS_W, h / CANVAS_H]

def draw_rounded_box(bg_ax, x, y, w, h, facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.0, radius=10, zorder=2):
    patch = patches.FancyBboxPatch(
        (x, CANVAS_H - y - h), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=zorder
    )
    bg_ax.add_patch(patch)

def draw_chrome(fig, bg_ax, sub_title, active_page=1):
    # Main Bright Blue Canvas
    bg_ax.set_xlim(0, CANVAS_W)
    bg_ax.set_ylim(0, CANVAS_H)
    bg_ax.axis("off")
    bg_ax.add_patch(patches.Rectangle((0, 0), CANVAS_W, CANVAS_H, facecolor="#0078D4", edgecolor="none", zorder=0))

    # Top Dark Navy Header + Left Dark Navy Sidebar
    bg_ax.add_patch(patches.Rectangle((0, CANVAS_H - 86), CANVAS_W, 86, facecolor="#0B3B78", edgecolor="none", zorder=1))
    bg_ax.add_patch(patches.Rectangle((0, 0), 184, CANVAS_H - 86, facecolor="#0A3063", edgecolor="none", zorder=1))

    # Ford Logo
    if os.path.exists(LOGO_PATH):
        logo_img = Image.open(LOGO_PATH).convert("RGBA")
        logo_ax = fig.add_axes(pbi_rect(14, 12, 146, 62), zorder=5)
        logo_ax.imshow(logo_img)
        logo_ax.axis("off")

    # Header Title & Subtitle
    bg_ax.text(172, CANVAS_H - 36, "Ford Gobike Dashboard Analytic", fontsize=17.5, fontweight="bold", color="#FFFFFF", va="center", zorder=4)
    bg_ax.text(172, CANVAS_H - 62, sub_title, fontsize=8.5, color="#BFDBFE", va="center", zorder=4)

    # Top-Right Tile Slicers: WILAYAH & TIPE PENGGUNA
    draw_rounded_box(bg_ax, 700, 8, 348, 70, facecolor="#0E468F", edgecolor="#3B82F6", lw=1.0, radius=6, zorder=2)
    bg_ax.text(712, CANVAS_H - 22, "WILAYAH", fontsize=8.5, fontweight="bold", color="#FFFFFF", va="center", zorder=4)
    tiles_reg = [("East Bay", 712, 92), ("San Francisco", 810, 120), ("San Jose", 936, 100)]
    for lbl, tx, tw in tiles_reg:
        draw_rounded_box(bg_ax, tx, 34, tw, 34, facecolor="#1D4ED8", edgecolor="#60A5FA", lw=0.8, radius=4, zorder=3)
        bg_ax.text(tx + tw / 2, CANVAS_H - 51, lbl, fontsize=8.3, fontweight="semibold", color="#FFFFFF", ha="center", va="center", zorder=4)

    draw_rounded_box(bg_ax, 1058, 8, 208, 70, facecolor="#0E468F", edgecolor="#3B82F6", lw=1.0, radius=6, zorder=2)
    bg_ax.text(1070, CANVAS_H - 22, "TIPE PENGGUNA", fontsize=8.5, fontweight="bold", color="#FFFFFF", va="center", zorder=4)
    tiles_ut = [("Customer", 1070, 88), ("Subscriber", 1164, 90)]
    for lbl, tx, tw in tiles_ut:
        draw_rounded_box(bg_ax, tx, 34, tw, 34, facecolor="#1D4ED8", edgecolor="#60A5FA", lw=0.8, radius=4, zorder=3)
        bg_ax.text(tx + tw / 2, CANVAS_H - 51, lbl, fontsize=8.3, fontweight="semibold", color="#FFFFFF", ha="center", va="center", zorder=4)

    # Left Sidebar Checkbox Slicers
    sidebar_specs = [
        (96, 124, "PROGRAM BSFA", ["No", "Yes"]),
        (230, 160, "GENDER", ["Female", "Male", "Other"]),
        (400, 294, "KELOMPOK USIA", ["18-24", "25-34", "35-44", "45-54", "55+"])
    ]
    for sy, sh, stitle, sitems in sidebar_specs:
        draw_rounded_box(bg_ax, 10, sy, 164, sh, facecolor="#0B3B78", edgecolor="#3B82F6", lw=0.9, radius=6, zorder=2)
        bg_ax.text(20, CANVAS_H - (sy + 18), stitle, fontsize=8.5, fontweight="bold", color="#FFFFFF", va="center", zorder=4)
        for idx, item in enumerate(sitems):
            iy = sy + 42 + idx * 28
            # Checkbox square
            cb = patches.Rectangle((22, CANVAS_H - iy - 6), 11, 11, facecolor="none", edgecolor="#93C5FD", linewidth=1.1, zorder=4)
            bg_ax.add_patch(cb)
            bg_ax.text(40, CANVAS_H - iy, item, fontsize=8.5, color="#FFFFFF", va="center", zorder=4)

    # Bottom subtle page tab indicator (like Power BI bottom bar)
    pages = ["1. Executive Overview", "2. Operasional & Stasiun", "3. Heatmap Korelasi"]
    tx = 196
    for i, pname in enumerate(pages, start=1):
        pw = 152 if i != 2 else 160
        is_act = (i == active_page)
        bg_ax.add_patch(patches.Rectangle(
            (tx, 2), pw, 14,
            facecolor="#FFFFFF" if is_act else "#0A3063",
            edgecolor="#60A5FA", linewidth=0.6, zorder=5
        ))
        bg_ax.text(tx + pw / 2, 9, pname, fontsize=6.8, fontweight="bold" if is_act else "normal",
                   color="#0B3B78" if is_act else "#BFDBFE", ha="center", va="center", zorder=6)
        tx += pw + 4

def draw_kpi_card(bg_ax, x, y, w, h, title, value):
    draw_rounded_box(bg_ax, x, y, w, h, facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.0, radius=10, zorder=2)
    bg_ax.text(x + w / 2, CANVAS_H - (y + 20), title, fontsize=9.2, fontweight="bold", color="#0F172A", ha="center", va="center", zorder=4)
    bg_ax.text(x + w / 2, CANVAS_H - (y + 56), value, fontsize=21, fontweight="bold", color="#0B3B78", ha="center", va="center", zorder=4)

def setup_chart_card(fig, bg_ax, x, y, w, h, title, pad_l=48, pad_r=16, pad_t=36, pad_b=34):
    draw_rounded_box(bg_ax, x, y, w, h, facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.0, radius=10, zorder=2)
    bg_ax.text(x + 14, CANVAS_H - (y + 18), title, fontsize=9.5, fontweight="bold", color="#0B3B78", va="center", zorder=4)
    ax = fig.add_axes(pbi_rect(x + pad_l, y + pad_t, w - pad_l - pad_r, h - pad_t - pad_b), zorder=4)
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(labelsize=7.5, colors="#334155")
    return ax

def save_jpg(fig, filename):
    tmp_png = os.path.join(ASSETS_DIR, filename.replace(".jpeg", "_tmp.png"))
    out_jpg = os.path.join(ASSETS_DIR, filename)
    fig.savefig(tmp_png, dpi=DPI)
    plt.close(fig)
    im = Image.open(tmp_png).convert("RGB")
    im.save(out_jpg, "JPEG", quality=95, optimize=True)
    os.remove(tmp_png)
    print("Saved:", out_jpg, im.size)

# ==========================================================
# PAGE 1: 1. Executive Overview
# ==========================================================
fig1 = plt.figure(figsize=(FIG_W, FIG_H), dpi=DPI)
bg1 = fig1.add_axes([0, 0, 1, 1], zorder=0)
draw_chrome(fig1, bg1, "159.590 Perjalanan  •  330 Stasiun  •  4.618 Unit Armada  •  3 Wilayah Bay Area", active_page=1)

draw_kpi_card(bg1, 196, 96, 204, 88, "Total Perjalanan", "159.590")
draw_kpi_card(bg1, 412, 96, 204, 88, "Rata-rata Durasi (Menit)", "9,15")
draw_kpi_card(bg1, 628, 96, 204, 88, "Rata-rata Jarak (km)", "1,65")
draw_kpi_card(bg1, 844, 96, 204, 88, "Porsi Subscriber", "91,6%")
draw_kpi_card(bg1, 1060, 96, 208, 88, "Adopsi BSFA", "9,6%")

# Visual 1: Stacked Bar Region x user_type
ax = setup_chart_card(fig1, bg1, 196, 196, 528, 250, "1. Volume Perjalanan per Wilayah & Tipe Pengguna", pad_l=82, pad_r=54, pad_t=40, pad_b=32)
reg_order = ["San Jose", "East Bay", "San Francisco"]
reg_ct = pd.crosstab(df["Region"], df["user_type"]).reindex(reg_order)
y_pos = np.arange(len(reg_order))
ax.barh(y_pos, reg_ct["Subscriber"], height=0.55, color="#0078D4", label="Subscriber")
ax.barh(y_pos, reg_ct["Customer"], left=reg_ct["Subscriber"], height=0.55, color="#0E2C8A", label="Customer")
ax.set_yticks(y_pos)
ax.set_yticklabels(reg_order, fontsize=8, fontweight="semibold")
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v/1000)}K" if v >= 1000 else "0K"))
ax.grid(axis="x", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
ax.set_xlim(0, 136000)
for i, r in enumerate(reg_order):
    tot = int(reg_ct.loc[r].sum())
    ax.text(tot + 2000, i, f"{tot:,}".replace(",", "."), va="center", fontsize=8, fontweight="bold", color="#0F172A")
ax.legend(frameon=False, fontsize=7.5, loc="lower right", ncol=2)

# Visual 2: Clustered Column Duration_Bucket x user_type
ax = setup_chart_card(fig1, bg1, 736, 196, 532, 250, "2. Distribusi Durasi Perjalanan (Menit) per Segmen", pad_l=44, pad_r=14, pad_t=42, pad_b=32)
dur_order = ["1-5 mnt", "5-10 mnt", "10-15 mnt", "15-20 mnt", "20-25 mnt"]
dur_ct = pd.crosstab(df["Duration_Bucket"], df["user_type"]).reindex(dur_order)
x_pos = np.arange(len(dur_order))
w_bar = 0.36
ax.bar(x_pos - w_bar / 2, dur_ct["Customer"], width=w_bar, color="#0E2C8A", label="Customer")
ax.bar(x_pos + w_bar / 2, dur_ct["Subscriber"], width=w_bar, color="#0078D4", label="Subscriber")
ax.set_xticks(x_pos)
ax.set_xticklabels(dur_order, fontsize=7.5)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v/1000)}K" if v >= 1000 else "0K"))
ax.set_ylim(0, 70000)
ax.grid(axis="y", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for i in range(len(dur_order)):
    vc = dur_ct["Customer"].iloc[i]
    vs = dur_ct["Subscriber"].iloc[i]
    ax.text(i - w_bar / 2, vc + 1200, f"{vc/1000:.0f}K" if vc >= 1000 else f"{vc}", ha="center", fontsize=6.8, color="#0E2C8A", fontweight="bold")
    ax.text(i + w_bar / 2, vs + 1200, f"{vs/1000:.0f}K", ha="center", fontsize=6.8, color="#0078D4", fontweight="bold")
ax.legend(frameon=False, fontsize=7.5, loc="upper right", ncol=2)

# Visual 3: Combo Chart Age_Group -> Total Trips + BSFA Adoption (%)
ax = setup_chart_card(fig1, bg1, 196, 458, 672, 232, "3. Demografi Kelompok Usia & Tingkat Adopsi BSFA (%)", pad_l=48, pad_r=46, pad_t=42, pad_b=28)
age_order = ["18-24", "25-34", "35-44", "45-54", "55+"]
age_agg = df.groupby("Age_Group", observed=False).agg(trips=("duration_sec", "count"), bsfa=("Is_BSFA", lambda s: s.mean() * 100)).reindex(age_order)
ax.bar(age_order, age_agg["trips"], width=0.50, color="#0078D4", label="Total Trips")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v/1000)}K" if v >= 1000 else "0K"))
ax.set_ylim(0, 96000)
ax.grid(axis="y", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for i, v in enumerate(age_agg["trips"]):
    ax.text(i, v + 1800, f"{v/1000:.0f}K", ha="center", fontsize=7.5, fontweight="bold", color="#0B3B78")
ax_r = ax.twinx()
ax_r.spines["top"].set_visible(False)
ax_r.spines["right"].set_color("#CBD5E1")
ax_r.plot(age_order, age_agg["bsfa"], color="#F97316", marker="o", linewidth=2.2, label="BSFA Adoption (%)")
ax_r.set_ylim(0, 32)
ax_r.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v)}%"))
ax_r.tick_params(labelsize=7.5, colors="#C2410C")
for i, v in enumerate(age_agg["bsfa"]):
    dy = -3.4 if i == 1 else 2.2
    ax_r.text(i, v + dy, f"{v:.1f}%".replace(".", ","), ha="center", va="center", fontsize=7.2, fontweight="bold", color="#9A3412",
              bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#FDBA74", alpha=0.92))

# Visual 4: Donut Chart Gender
ax = setup_chart_card(fig1, bg1, 880, 458, 388, 232, "4. Komposisi Gender Pengguna", pad_l=14, pad_r=14, pad_t=36, pad_b=14)
g_order = ["Male", "Female", "Other"]
g_counts = df["member_gender"].value_counts().reindex(g_order)
g_colors = ["#0078D4", "#0E2C8A", "#F97316"]
wedges, _ = ax.pie(g_counts, colors=g_colors, startangle=90, counterclock=False, wedgeprops=dict(width=0.46, edgecolor="#FFFFFF", linewidth=1.5), center=(-0.45, 0))
ax.set_xlim(-1.45, 2.05)
ax.set_ylim(-1.1, 1.1)
tot_g = g_counts.sum()
legend_labels = [f"{lbl}: {cnt/1000:.0f}K ({cnt/tot_g*100:.1f}%)".replace(".", ",") for lbl, cnt in g_counts.items()]
ax.legend(wedges, legend_labels, loc="center right", frameon=False, fontsize=7.6, bbox_to_anchor=(1.03, 0.5))

save_jpg(fig1, "FordGoBike_BI.jpeg")

# ==========================================================
# PAGE 2: 2. Operasional & Stasiun
# ==========================================================
fig2 = plt.figure(figsize=(FIG_W, FIG_H), dpi=DPI)
bg2 = fig2.add_axes([0, 0, 1, 1], zorder=0)
draw_chrome(fig2, bg2, "Analisis Operasional Stasiun, Korelasi Jarak–Durasi & Performa Armada", active_page=2)

# Visual 5: Scatter Chart Station Distance vs Duration colored by Region
ax = setup_chart_card(fig2, bg2, 196, 96, 528, 300, "5. Korelasi Jarak vs Durasi per Stasiun & Wilayah (r = +0,78)", pad_l=48, pad_r=18, pad_t=42, pad_b=38)
st_agg = df.groupby(["start_station_name", "Region"]).agg(
    avg_dist=("Distance_km", "mean"),
    avg_dur=("Duration_Min", "mean"),
    trips=("duration_sec", "count")
).reset_index()
reg_cols = {"San Francisco": "#0078D4", "East Bay": "#0E2C8A", "San Jose": "#F97316"}
for reg, col in reg_cols.items():
    sub = st_agg[st_agg["Region"] == reg]
    ax.scatter(sub["avg_dist"], sub["avg_dur"], s=np.sqrt(sub["trips"]) * 2.3 + 8, color=col, alpha=0.72, edgecolors="#FFFFFF", linewidth=0.5, label=reg)
ax.set_xlabel("Avg Distance (km)", fontsize=8, color="#334155")
ax.set_ylabel("Avg Duration (Min)", fontsize=8, color="#334155")
ax.grid(True, linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=7.5, loc="upper left", markerscale=0.7)

# Visual 6: Combo Bike_ID_Tier -> Trips + Avg Speed
ax = setup_chart_card(fig2, bg2, 736, 96, 532, 300, "6. Volume Trip & Kecepatan Rata-rata per Tier Bike ID", pad_l=46, pad_r=46, pad_t=42, pad_b=36)
tier_order = ["1-2000", "2001-4000", "4001-5500", "5501+"]
tier_agg = df.groupby("Bike_ID_Tier", observed=False).agg(trips=("duration_sec", "count"), speed=("Speed_kmh", "mean")).reindex(tier_order)
ax.bar(tier_order, tier_agg["trips"], width=0.48, color="#0078D4", label="Total Trips")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v/1000)}K" if v >= 1000 else "0K"))
ax.set_ylim(0, 96000)
ax.grid(axis="y", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for i, v in enumerate(tier_agg["trips"]):
    ax.text(i, v + 1800, f"{v/1000:.0f}K", ha="center", fontsize=7.5, fontweight="bold", color="#0B3B78")
ax_r2 = ax.twinx()
ax_r2.spines["top"].set_visible(False)
ax_r2.spines["right"].set_color("#CBD5E1")
ax_r2.plot(tier_order, tier_agg["speed"], color="#F97316", marker="s", linewidth=2.2, label="Avg Speed (km/h)")
ax_r2.set_ylim(8.5, 12.8)
ax_r2.tick_params(labelsize=7.5, colors="#C2410C")
for i, v in enumerate(tier_agg["speed"]):
    dy = -0.36 if i == 2 else 0.30
    ax_r2.text(i, v + dy, f"{v:.2f} km/j".replace(".", ","), ha="center", va="center", fontsize=7.2, fontweight="bold", color="#9A3412",
               bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#FDBA74", alpha=0.94))

# Station flow calc
starts = df["start_station_name"].value_counts()
ends = df["end_station_name"].value_counts()
flow = pd.DataFrame({"starts": starts, "ends": ends}).fillna(0).astype(int)
flow["net_flow"] = flow["ends"] - flow["starts"]

def shorten_st(n):
    n = n.replace("San Francisco ", "SF ").replace(" Station", " Stn").replace(" (Townsend St at 4th St)", "")
    n = n.replace(" (Market St at 2nd St)", "").replace(" (Harry Bridges Plaza)", "").replace(" (Market St at 4th St)", "")
    n = n.replace(" (Market St at McAllister St)", "")
    return n[:30] + ("..." if len(n) > 30 else "")

# Visual 7: Top 10 Surplus
ax = setup_chart_card(fig2, bg2, 196, 408, 528, 282, "7. Top 10 Stasiun Surplus (Penumpukan Sepeda — Net Flow +)", pad_l=165, pad_r=45, pad_t=36, pad_b=24)
top_sur = flow.sort_values("net_flow", ascending=False).head(10).iloc[::-1]
y_s = np.arange(len(top_sur))
ax.barh(y_s, top_sur["net_flow"], height=0.64, color="#10B981")
ax.set_yticks(y_s)
ax.set_yticklabels([shorten_st(n) for n in top_sur.index], fontsize=7.0)
ax.set_xlim(0, 1480)
ax.grid(axis="x", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for i, v in enumerate(top_sur["net_flow"]):
    ax.text(v + 20, i, f"+{v}", va="center", fontsize=7.0, fontweight="bold", color="#065F46")

# Visual 8: Top 10 Deficit
ax = setup_chart_card(fig2, bg2, 736, 408, 532, 282, "8. Top 10 Stasiun Defisit (Kekurangan Sepeda — Net Flow -)", pad_l=155, pad_r=45, pad_t=36, pad_b=24)
top_def = flow.sort_values("net_flow", ascending=True).head(10).iloc[::-1]
y_d = np.arange(len(top_def))
ax.barh(y_d, top_def["net_flow"], height=0.64, color="#EF4444")
ax.set_yticks(y_d)
ax.set_yticklabels([shorten_st(n) for n in top_def.index], fontsize=7.0)
ax.set_xlim(-760, 0)
ax.grid(axis="x", linestyle=":", alpha=0.45)
ax.set_axisbelow(True)
for i, v in enumerate(top_def["net_flow"]):
    ax.text(v - 14, i, f"{v}", va="center", ha="right", fontsize=7.0, fontweight="bold", color="#991B1B")

save_jpg(fig2, "FordGoBike_BI_Page2_Operasional.jpeg")

# ==========================================================
# PAGE 3: 3. Heatmap Korelasi
# ==========================================================
fig3 = plt.figure(figsize=(FIG_W, FIG_H), dpi=DPI)
bg3 = fig3.add_axes([0, 0, 1, 1], zorder=0)
draw_chrome(fig3, bg3, "Heatmap Matriks Korelasi Pearson (r) Dinamis via DAX & Conditional Formatting", active_page=3)

# Main Visual: 11x11 PivotTable Matrix Heatmap
draw_rounded_box(bg3, 196, 96, 810, 594, facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.0, radius=10, zorder=2)
bg3.text(210, CANVAS_H - 114, "Heatmap Matriks Korelasi Pearson (r) — Gunakan Slicer untuk Hitung Ulang per Segmen",
         fontsize=9.5, fontweight="bold", color="#0B3B78", va="center", zorder=4)

var_cols = [
    ("duration_sec", "Durasi (dtk)"),
    ("Distance_km", "Jarak (km)"),
    ("Speed_kmh", "Kecepatan"),
    ("Is_Round_Trip", "Round-Trip"),
    ("member_birth_year", "Thn Lahir"),
    ("Is_Subscriber", "Subscriber"),
    ("Is_Male", "Pria"),
    ("Is_BSFA", "BSFA"),
    ("start_station_latitude", "Latitude"),
    ("start_station_longitude", "Longitude"),
    ("bike_id", "Bike ID")
]
cmat = df[[c for c, _ in var_cols]].corr(method="pearson").values
labels_v = [lbl for _, lbl in var_cols]

def pbi_hex_color(r):
    if r >= 0.70: return "#B91C1C"
    if r >= 0.45: return "#DC2626"
    if r >= 0.25: return "#EF4444"
    if r >= 0.10: return "#FCA5A5"
    if r > -0.10: return "#F1F5F9"
    if r > -0.25: return "#BAE6FD"
    if r > -0.45: return "#38BDF8"
    if r > -0.70: return "#0284C7"
    return "#0E7490"

mx_ax = fig3.add_axes(pbi_rect(210, 134, 782, 540), zorder=4)
mx_ax.set_xlim(0, 12.4)
mx_ax.set_ylim(0, 12)
mx_ax.axis("off")

# Header Row (Column headers #0B3B78)
mx_ax.add_patch(patches.Rectangle((0, 11), 1.4, 1.0, facecolor="#0B3B78", edgecolor="#FFFFFF", linewidth=1.0))
mx_ax.text(0.7, 11.5, "VarY \\ VarX", fontsize=7.2, fontweight="bold", color="#FFFFFF", ha="center", va="center")
for j, lbl in enumerate(labels_v):
    cx = 1.4 + j
    mx_ax.add_patch(patches.Rectangle((cx, 11), 1.0, 1.0, facecolor="#0B3B78", edgecolor="#FFFFFF", linewidth=1.0))
    mx_ax.text(cx + 0.5, 11.5, lbl, fontsize=6.6, fontweight="bold", color="#FFFFFF", ha="center", va="center")

for i, lbl in enumerate(labels_v):
    ry = 10 - i
    mx_ax.add_patch(patches.Rectangle((0, ry), 1.4, 1.0, facecolor="#EFF6FF", edgecolor="#FFFFFF", linewidth=1.0))
    mx_ax.text(1.32, ry + 0.5, lbl, fontsize=7.0, fontweight="bold", color="#0F172A", ha="right", va="center")
    for j in range(11):
        r_val = cmat[i, j]
        cx = 1.4 + j
        bg_c = pbi_hex_color(r_val)
        fg_c = "#FFFFFF" if abs(r_val) >= 0.45 else "#0F172A"
        mx_ax.add_patch(patches.Rectangle((cx, ry), 1.0, 1.0, facecolor=bg_c, edgecolor="#FFFFFF", linewidth=1.0))
        mx_ax.text(cx + 0.5, ry + 0.5, f"{r_val:.2f}".replace(".", ","), fontsize=7.2, fontweight="bold" if abs(r_val) >= 0.25 else "normal",
                   color=fg_c, ha="center", va="center")

# Right Side Cards & Summary Box
draw_kpi_card(bg3, 1018, 96, 250, 96, "Armada Sepeda Aktif", "4.618")
draw_kpi_card(bg3, 1018, 202, 250, 96, "Utilisasi Trip / Sepeda", "34,6")
draw_kpi_card(bg3, 1018, 308, 250, 96, "Kecepatan Rata-rata (km/j)", "11,25")

draw_rounded_box(bg3, 1018, 414, 250, 276, facecolor="#FFFFFF", edgecolor="#BFDBFE", lw=1.0, radius=10, zorder=2)
bg3.text(1030, CANVAS_H - 434, "Interpretasi Korelasi", fontsize=9.8, fontweight="bold", color="#0B3B78", va="center", zorder=4)
notes_txt = (
    "1) Durasi vs Jarak: r = +0,78\n"
    "   (hubungan positif sangat kuat).\n\n"
    "2) BSFA vs Longitude: r = +0,52\n"
    "   (77% trip San Jose memakai BSFA).\n\n"
    "3) Kecepatan vs Round-Trip: r = -0,36\n"
    "   (kembali ke stasiun sama).\n\n"
    "4) Bike ID vs Kecepatan: r = +0,16\n"
    "   (unit >4000 lebih cepat ~15%).\n\n"
    "Catatan Audit: start_time/end_time\n"
    "berformat MM:SS.d sehingga\n"
    "dikecualikan dari matriks."
)
bg3.text(1030, CANVAS_H - 455, notes_txt, fontsize=7.6, color="#1E293B", va="top", linespacing=1.32, zorder=4)

save_jpg(fig3, "FordGoBike_BI_Page3_Heatmap.jpeg")
