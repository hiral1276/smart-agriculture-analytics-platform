import sqlite3
import csv

# =====================================================
# SMART AGRICULTURE ANALYTICS PLATFORM
# TASK 1 - BUILD THE DATABASE
# =====================================================

# -----------------------------------------------------
# STEP 1 : CONNECT SQLITE DATABASE
# -----------------------------------------------------

conn = sqlite3.connect("smart_agri.db")
cursor = conn.cursor()

print("Database Connected Successfully")

# -----------------------------------------------------
# STEP 2 : CREATE TABLES
# -----------------------------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS Farms(
    farm_id INTEGER PRIMARY KEY,
    farm_name TEXT,
    location TEXT,
    area_acres REAL,
    soil_type TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Crops(
    crop_id INTEGER PRIMARY KEY,
    crop_name TEXT,
    typical_growing_season TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS HarvestRecords(
    record_id INTEGER PRIMARY KEY,
    farm_id INTEGER,
    crop_id INTEGER,
    year INTEGER,
    season TEXT,
    area_planted_acres REAL,
    yield_tons REAL,
    rainfall_mm REAL,
    average_temperature_c REAL,
    soil_ph REAL,
    fertilizer_used_kg REAL,
    FOREIGN KEY(farm_id) REFERENCES Farms(farm_id),
    FOREIGN KEY(crop_id) REFERENCES Crops(crop_id)
)
""")

conn.commit()
print("Tables Created Successfully")

# -----------------------------------------------------
# STEP 3 : IMPORT FARMS DATA
# -----------------------------------------------------

cursor.execute("DELETE FROM Farms")

with open("data/farm_master.csv", "r") as file:
    reader = csv.reader(file)
    next(reader)

    for row in reader:
        cursor.execute("""
        INSERT INTO Farms
        VALUES (?,?,?,?,?)
        """, (
            int(row[0]),
            row[1],
            row[2],
            float(row[3]),
            row[4]
        ))

conn.commit()
print("Farms Imported Successfully")

# -----------------------------------------------------
# STEP 4 : IMPORT CROPS DATA
# -----------------------------------------------------

cursor.execute("DELETE FROM Crops")

with open("data/crop_master.csv", "r") as file:
    reader = csv.reader(file)
    next(reader)

    for row in reader:
        cursor.execute("""
        INSERT INTO Crops
        VALUES (?,?,?)
        """, (
            int(row[0]),
            row[1],
            row[2]
        ))

conn.commit()
print("Crops Imported Successfully")

# -----------------------------------------------------
# STEP 5 : IMPORT HARVEST RECORDS
# -----------------------------------------------------

cursor.execute("DELETE FROM HarvestRecords")

with open("data/harvest_records_5000.csv", "r") as file:
    reader = csv.reader(file)
    next(reader)

    for row in reader:
        cursor.execute("""
        INSERT INTO HarvestRecords
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            int(row[0]),
            int(row[1]),
            int(row[2]),
            int(row[3]),
            row[4],
            float(row[5]),
            float(row[6]),
            float(row[7]),
            float(row[8]),
            float(row[9]),
            float(row[10])
        ))

conn.commit()
print("Harvest Records Imported Successfully")

# =====================================================
# SQL QUERY 1
# Average Yield Per Crop Type
# =====================================================

query1 = """
SELECT
    c.crop_name,
    ROUND(AVG(h.yield_tons),2) AS average_yield
FROM Crops c
JOIN HarvestRecords h
ON c.crop_id = h.crop_id
GROUP BY c.crop_name
ORDER BY average_yield DESC;
"""

cursor.execute(query1)
rows = cursor.fetchall()

print("\nAVERAGE YIELD PER CROP TYPE")
print("--------------------------------")

for row in rows:
    print(row)

# =====================================================
# SQL QUERY 2
# Total Production Per Farm Per Year
# =====================================================

query2 = """
SELECT
    f.farm_name,
    h.year,
    ROUND(SUM(h.yield_tons),2) AS total_production
FROM Farms f
JOIN HarvestRecords h
ON f.farm_id = h.farm_id
GROUP BY f.farm_name, h.year
ORDER BY f.farm_name, h.year;
"""

cursor.execute(query2)
rows = cursor.fetchall()

print("\nTOTAL PRODUCTION PER FARM PER YEAR")
print("--------------------------------------")

for row in rows:
    print(row)

# =====================================================
# SQL QUERY 3
# Average Rainfall & Temperature Per Season
# =====================================================

query3 = """
SELECT
    season,
    ROUND(AVG(rainfall_mm),2) AS avg_rainfall,
    ROUND(AVG(average_temperature_c),2) AS avg_temperature
FROM HarvestRecords
GROUP BY season
ORDER BY season;
"""

cursor.execute(query3)
rows = cursor.fetchall()

print("\nAVERAGE RAINFALL & TEMPERATURE PER SEASON")
print("--------------------------------------------")

for row in rows:
    print(row)

# -----------------------------------------------------
# CLOSE DATABASE CONNECTION
# -----------------------------------------------------

conn.close()

print("\nTask 1 Completed Successfully")