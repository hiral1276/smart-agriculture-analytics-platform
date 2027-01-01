import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import math

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# =====================================================
# SMART AGRICULTURE ANALYTICS PLATFORM
# TASK 3 - PREDICT CROP YIELD
# =====================================================

# -----------------------------------------------------
# STEP 1 : LOAD & MERGE DATA
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")

farms = pd.read_sql("SELECT * FROM Farms", conn)
crops = pd.read_sql("SELECT * FROM Crops", conn)
harvest = pd.read_sql("SELECT * FROM HarvestRecords", conn)

conn.close()

# Merge all tables
data = pd.merge(harvest, farms, on="farm_id")
data = pd.merge(data, crops, on="crop_id")

# Select required features
features = data[[
    "rainfall_mm",
    "average_temperature_c",
    "soil_ph",
    "area_planted_acres",
    "fertilizer_used_kg",
    "crop_name",
    "soil_type",
    "yield_tons"
]]

print("FEATURE DATASET")
print(features.head())
print("\nTotal Records:", len(features))

# -----------------------------------------------------
# STEP 2 : ONE-HOT ENCODING
# -----------------------------------------------------

encoded_data = pd.get_dummies(
    features,
    columns=["crop_name", "soil_type"],
    dtype=int
)

print("\nENCODED DATASET")
print(encoded_data.head())
print("\nTotal Columns:", len(encoded_data.columns))

# -----------------------------------------------------
# STEP 3 : TRAIN / TEST SPLIT
# -----------------------------------------------------

X = encoded_data.drop("yield_tons", axis=1)
y = encoded_data["yield_tons"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTRAINING RECORDS :", len(X_train))
print("TESTING RECORDS  :", len(X_test))
print("TOTAL RECORDS    :", len(encoded_data))

# -----------------------------------------------------
# STEP 4 : TRAIN LINEAR REGRESSION MODEL
# -----------------------------------------------------

model = LinearRegression()

model.fit(X_train, y_train)

print("\nLinear Regression model trained successfully!")

# -----------------------------------------------------
# STEP 5 : MODEL EVALUATION
# -----------------------------------------------------

y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = math.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print("\nMODEL EVALUATION")
print("----------------------------")
print("MAE  :", round(mae, 2))
print("RMSE :", round(rmse, 2))
print("R²   :", round(r2, 4))

# -----------------------------------------------------
# STEP 6 : ACTUAL VS PREDICTED GRAPH
# -----------------------------------------------------

sample_actual = y_test.iloc[:100]
sample_pred = y_pred[:100]

plt.figure(figsize=(7,6))

plt.scatter(
    sample_actual,
    sample_pred,
    alpha=0.6,
    color="royalblue"
)

# Perfect prediction reference line
plt.plot(
    [sample_actual.min(), sample_actual.max()],
    [sample_actual.min(), sample_actual.max()],
    color="red",
    linewidth=2,
    label="Perfect Prediction"
)

plt.title("Actual vs Predicted Yield")
plt.xlabel("Actual Yield (tons)")
plt.ylabel("Predicted Yield (tons)")
plt.legend()

plt.tight_layout()

plt.savefig("charts/actual_vs_predicted.png")

print("\nChart saved as charts/actual_vs_predicted.png")

print("\nTask 3 Completed Successfully")