import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# SMART AGRICULTURE ANALYTICS PLATFORM
# TASK 2 - ANALYZE CROP PRODUCTION DATA (EDA)
# =====================================================

# -----------------------------------------------------
# STEP 1 : LOAD DATA FROM SQLITE INTO PANDAS
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

farms = pd.read_sql("SELECT * FROM Farms", conn)
crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

print("FARMS DATA")
print(farms.head())

print("\nCROPS DATA")
print(crops.head())

print("\nHARVEST DATA")
print(harvest.head())

# -----------------------------------------------------
# STEP 2 : AVERAGE YIELD PER CROP
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, crops, on="crop_id")

avg_yield = (
    data.groupby("crop_name")["yield_tons"]
    .mean()
    .round(2)
)

print("\nAVERAGE YIELD PER CROP")
print("---------------------------")
print(avg_yield)

# -----------------------------------------------------
# STEP 3 : YIELD TREND OVER YEARS
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

yield_trend = (
    harvest.groupby("year")["yield_tons"]
    .mean()
    .round(2)
)

print("\nYIELD TREND OVER YEARS")
print("--------------------------")
print(yield_trend)

# -----------------------------------------------------
# STEP 4 : YIELD PER ACRE BY FARM
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

farms = pd.read_sql("SELECT * FROM Farms", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, farms, on="farm_id")

data["yield_per_acre"] = (
    data["yield_tons"] / data["area_planted_acres"]
)

yield_per_farm = (
    data.groupby("farm_name")["yield_per_acre"]
    .mean()
    .round(2)
    .sort_values(ascending=False)
)

print("\nAVERAGE YIELD PER ACRE BY FARM")
print("--------------------------------------")
print(yield_per_farm)

# -----------------------------------------------------
# STEP 5 : LINE CHART - YIELD TREND OVER YEARS
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

yield_trend = (
    harvest.groupby("year")["yield_tons"]
    .mean()
)

plt.figure(figsize=(8,5))

plt.plot(
    yield_trend.index,
    yield_trend.values,
    marker="o",
    linewidth=2,
    color="green"
)

plt.title("Yield Trend Over Years")
plt.xlabel("Year")
plt.ylabel("Average Yield (tons)")
plt.grid(True)

plt.tight_layout()

plt.savefig("charts/yield_trend.png")

print("\nChart saved as charts/yield_trend.png")

# -----------------------------------------------------
# STEP 6 : BAR CHART - AVERAGE YIELD BY CROP TYPE
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, crops, on="crop_id")

avg_yield = (
    data.groupby("crop_name")["yield_tons"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(8,5))

plt.bar(avg_yield.index, avg_yield.values, color="steelblue")

plt.title("Average Yield by Crop Type")
plt.xlabel("Crop Type")
plt.ylabel("Average Yield (tons)")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig("charts/avg_yield_crop.png")

print("Chart saved as charts/avg_yield_crop.png")

# -----------------------------------------------------
# STEP 7 : BAR CHART - AVERAGE YIELD BY SOIL TYPE
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

farms = pd.read_sql("SELECT * FROM Farms", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

data = pd.merge(harvest, farms, on="farm_id")

soil_yield = (
    data.groupby("soil_type")["yield_tons"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(8,5))

plt.bar(soil_yield.index, soil_yield.values, color="orange")

plt.title("Average Yield by Soil Type")
plt.xlabel("Soil Type")
plt.ylabel("Average Yield (tons)")
plt.xticks(rotation=30)

plt.tight_layout()

plt.savefig("charts/avg_yield_soil.png")

print("Chart saved as charts/avg_yield_soil.png")

# -----------------------------------------------------
# STEP 8 : SCATTER PLOT - RAINFALL VS YIELD
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

plt.figure(figsize=(8,5))

plt.scatter(
    harvest["rainfall_mm"],
    harvest["yield_tons"],
    alpha=0.5,
    color="purple"
)

plt.title("Rainfall vs Yield")
plt.xlabel("Rainfall (mm)")
plt.ylabel("Yield (tons)")

plt.tight_layout()

plt.savefig("charts/rainfall_vs_yield.png")

print("Chart saved as charts/rainfall_vs_yield.png")

print("\nTask 2 Completed Successfully")