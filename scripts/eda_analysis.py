import os
import pandas as pd
import numpy as np
import json

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 2000)
pd.set_option("display.max_rows", 100)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(REPO_ROOT, "fordgobike_cleaned.csv")
df = pd.read_csv(csv_path, low_memory=False)

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2.0) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))

df["duration_min"] = df["duration_sec"] / 60.0
df["distance_km"] = haversine_km(
    df["start_station_latitude"], df["start_station_longitude"],
    df["end_station_latitude"], df["end_station_longitude"]
)
df["speed_kmh"] = df["distance_km"] / (df["duration_sec"] / 3600.0)
df["is_round_trip"] = (df["start_station_name"] == df["end_station_name"]).astype(int)
df["approx_age_2019"] = 2019 - df["member_birth_year"]

def classify_region(lat, lon):
    if lat < 37.55:
        return "San Jose"
    elif lon > -122.35:
        return "East Bay"
    else:
        return "San Francisco"

df["region"] = [classify_region(la, lo) for la, lo in zip(df["start_station_latitude"], df["start_station_longitude"])]

print("=== MISSING STATION IDs INSPECTION ===")
missing_mask = (df["start_station_id"] == "missing") | (df["end_station_id"] == "missing")
print("Rows with 'missing' station_id:", missing_mask.sum())
print(df.loc[missing_mask, ["start_station_id", "start_station_name", "end_station_id", "end_station_name", "region", "bike_id"]].head(10))

print("\n=== REGION FULL STATS ===")
print(df.groupby("region").agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    avg_dur_sec=("duration_sec", "mean"),
    med_dur_sec=("duration_sec", "median"),
    avg_dur_min=("duration_min", "mean"),
    med_dur_min=("duration_min", "median"),
    avg_dist_km=("distance_km", "mean"),
    med_dist_km=("distance_km", "median"),
    avg_speed_kmh=("speed_kmh", "mean"),
    subscriber_pct=("user_type", lambda x: (x == "Subscriber").mean() * 100),
    bsfa_pct=("bike_share_for_all_trip", lambda x: (x == "Yes").mean() * 100),
    round_trip_pct=("is_round_trip", lambda x: x.mean() * 100),
    avg_age_2019=("approx_age_2019", "mean"),
    avg_bike_id=("bike_id", "mean"),
    n_stations=("start_station_name", "nunique"),
    n_bikes=("bike_id", "nunique")
).round(3))

print("\n=== USER TYPE FULL STATS ===")
print(df.groupby("user_type").agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    avg_dur_sec=("duration_sec", "mean"),
    med_dur_sec=("duration_sec", "median"),
    avg_dur_min=("duration_min", "mean"),
    med_dur_min=("duration_min", "median"),
    avg_dist_km=("distance_km", "mean"),
    med_dist_km=("distance_km", "median"),
    avg_speed_kmh=("speed_kmh", "mean"),
    round_trip_pct=("is_round_trip", lambda x: x.mean() * 100),
    avg_age_2019=("approx_age_2019", "mean"),
    bsfa_pct=("bike_share_for_all_trip", lambda x: (x == "Yes").mean() * 100)
).round(3))

print("\n=== GENDER FULL STATS ===")
print(df.groupby("member_gender").agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    avg_dur_min=("duration_min", "mean"),
    med_dur_min=("duration_min", "median"),
    avg_dist_km=("distance_km", "mean"),
    avg_speed_kmh=("speed_kmh", "mean"),
    subscriber_pct=("user_type", lambda x: (x == "Subscriber").mean() * 100),
    avg_age_2019=("approx_age_2019", "mean"),
    bsfa_pct=("bike_share_for_all_trip", lambda x: (x == "Yes").mean() * 100),
    round_trip_pct=("is_round_trip", lambda x: x.mean() * 100)
).round(3))

print("\n=== BIKE SHARE FOR ALL FULL STATS ===")
print(df.groupby("bike_share_for_all_trip").agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    avg_dur_min=("duration_min", "mean"),
    med_dur_min=("duration_min", "median"),
    avg_dist_km=("distance_km", "mean"),
    avg_speed_kmh=("speed_kmh", "mean"),
    avg_age_2019=("approx_age_2019", "mean"),
    subscriber_pct=("user_type", lambda x: (x == "Subscriber").mean() * 100),
    round_trip_pct=("is_round_trip", lambda x: x.mean() * 100)
).round(3))

print("\n=== AGE GROUP FULL STATS ===")
bins = [17, 24, 34, 44, 54, 100]
labels = ["18-24", "25-34", "35-44", "45-54", "55+"]
df["age_group"] = pd.cut(df["approx_age_2019"], bins=bins, labels=labels)
print(df.groupby("age_group", observed=False).agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    avg_dur_min=("duration_min", "mean"),
    med_dur_min=("duration_min", "median"),
    avg_dist_km=("distance_km", "mean"),
    avg_speed_kmh=("speed_kmh", "mean"),
    subscriber_pct=("user_type", lambda x: (x == "Subscriber").mean() * 100),
    bsfa_pct=("bike_share_for_all_trip", lambda x: (x == "Yes").mean() * 100)
).round(3))

print("\n=== BIKE ID TIERS VS SPEED & REGION ===")
df["bike_id_tier"] = pd.cut(df["bike_id"], bins=[0, 2000, 4000, 5500, 7000], labels=["1-2000", "2001-4000", "4001-5500", "5501+"])
print(df.groupby("bike_id_tier", observed=False).agg(
    trips=("duration_sec", "count"),
    avg_speed_kmh=("speed_kmh", "mean"),
    avg_dist_km=("distance_km", "mean"),
    avg_dur_min=("duration_min", "mean"),
    sf_pct=("region", lambda x: (x == "San Francisco").mean() * 100),
    eb_pct=("region", lambda x: (x == "East Bay").mean() * 100),
    sj_pct=("region", lambda x: (x == "San Jose").mean() * 100)
).round(3))

print("\n=== TOP 10 ROUTES ===")
df["route"] = df["start_station_name"] + " -> " + df["end_station_name"]
print(df["route"].value_counts().head(10))

print("\n=== TOP 10 SURPLUS & DEFICIT STATIONS ===")
starts = df["start_station_name"].value_counts()
ends = df["end_station_name"].value_counts()
station_flow = pd.DataFrame({"starts": starts, "ends": ends}).fillna(0).astype(int)
station_flow["net_flow"] = station_flow["ends"] - station_flow["starts"]
station_flow["total_volume"] = station_flow["starts"] + station_flow["ends"]
print("SURPLUS:")
print(station_flow.sort_values("net_flow", ascending=False).head(10))
print("\nDEFICIT:")
print(station_flow.sort_values("net_flow", ascending=True).head(10))

print("\n=== FULL RAW NUMERIC PEARSON CORR ===")
raw_num_cols = [
    "duration_sec", "start_station_latitude", "start_station_longitude",
    "end_station_latitude", "end_station_longitude", "bike_id", "member_birth_year"
]
print(df[raw_num_cols].corr(method="pearson").round(4))

print("\n=== FULL ENCODED + ENGINEERED PEARSON CORR ===")
df_corr = df.copy()
df_corr["is_subscriber"] = (df_corr["user_type"] == "Subscriber").astype(int)
df_corr["is_male"] = (df_corr["member_gender"] == "Male").astype(int)
df_corr["is_bike_share_for_all"] = (df_corr["bike_share_for_all_trip"] == "Yes").astype(int)
df_corr["start_station_id_num"] = pd.to_numeric(df_corr["start_station_id"], errors="coerce")
df_corr["end_station_id_num"] = pd.to_numeric(df_corr["end_station_id"], errors="coerce")

corr_cols = [
    "duration_sec", "distance_km", "speed_kmh", "is_round_trip",
    "member_birth_year", "approx_age_2019",
    "is_subscriber", "is_male", "is_bike_share_for_all",
    "start_station_latitude", "start_station_longitude",
    "end_station_latitude", "end_station_longitude", "bike_id"
]
print(df_corr[corr_cols].corr(method="pearson").round(4))

print("\n=== DURATION BUCKETS ===")
dur_bins = [0, 300, 600, 900, 1200, 1500]
dur_labels = ["1-5 min", "5-10 min", "10-15 min", "15-20 min", "20-25 min"]
df["dur_bucket"] = pd.cut(df["duration_sec"], bins=dur_bins, labels=dur_labels)
print(df.groupby("dur_bucket", observed=False).agg(
    trips=("duration_sec", "count"),
    pct=("duration_sec", lambda x: len(x) / len(df) * 100),
    subscriber_pct=("user_type", lambda x: (x == "Subscriber").mean() * 100)
).round(3))
