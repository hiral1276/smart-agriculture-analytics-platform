import sqlite3
import pandas as pd

# =====================================================
# SMART AGRICULTURE ANALYTICS PLATFORM
# TASK 4 - STUDY WEATHER & SOIL CONDITIONS
# =====================================================

# -----------------------------------------------------
# STEP 1 : CORRELATION ANALYSIS
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = harvest[[
    "yield_tons",
    "rainfall_mm",
    "average_temperature_c",
    "soil_ph",
    "fertilizer_used_kg"
]]

correlation = data.corr()["yield_tons"].round(3)

print("CORRELATION WITH YIELD")
print("---------------------------")
print(correlation)

# -----------------------------------------------------
# STEP 2 : BEST WEATHER CONDITIONS PER CROP
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, crops, on="crop_id")

best_conditions = (
    data.groupby("crop_name")
    .agg({
        "yield_tons": "mean",
        "rainfall_mm": "mean",
        "average_temperature_c": "mean"
    })
    .round(2)
    .sort_values("yield_tons", ascending=False)
)

print("\nBEST WEATHER CONDITIONS PER CROP")
print("----------------------------------------")
print(best_conditions)

# -----------------------------------------------------
# STEP 3 : SUMMARY TABLE OF FAVORABLE CONDITIONS
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, crops, on="crop_id")

summary = (
    data.groupby("crop_name")
    .agg({
        "rainfall_mm": "mean",
        "average_temperature_c": "mean",
        "soil_ph": "mean",
        "fertilizer_used_kg": "mean",
        "yield_tons": "mean"
    })
    .round(2)
)

summary.columns = [
    "Rainfall (mm)",
    "Temperature (°C)",
    "Soil pH",
    "Fertilizer (kg)",
    "Average Yield (tons)"
]

print("\nSUMMARY TABLE : CONDITIONS FAVORING CROPS")
print("---------------------------------------------")
print(summary)

print("\nTask 4 Completed Successfully")