import pandas as pd
# Define the dataset location
data_path = "data/raw/"

# Load CSV files
orders = pd.read_csv(data_path + "orders.csv")
customers = pd.read_csv(data_path + "customers.csv")
stores = pd.read_csv(data_path + "stores.csv")
riders = pd.read_csv(data_path + "riders.csv")
experiment = pd.read_csv(data_path + "experiment_assignment.csv")

print("All datasets loaded successfully!")

# Check dataset dimensions
print("\n--- DATASET SHAPES ---")

print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Stores:", stores.shape)
print("Riders:", riders.shape)
print("Experiment:", experiment.shape)

# Check column names
print("\n--- ORDERS COLUMNS ---")
print(orders.columns.tolist())

print("\n--- CUSTOMERS COLUMNS ---")
print(customers.columns.tolist())

print("\n--- STORES COLUMNS ---")
print(stores.columns.tolist())

print("\n--- RIDERS COLUMNS ---")
print(riders.columns.tolist())

print("\n--- EXPERIMENT COLUMNS ---")
print(experiment.columns.tolist())

# Display first 5 rows of each dataset

print("\n--- ORDERS DATA ---")
print(orders.head())

print("\n--- CUSTOMERS DATA ---")
print(customers.head())

print("\n--- STORES DATA ---")
print(stores.head())

print("\n--- RIDERS DATA ---")
print(riders.head())

print("\n--- EXPERIMENT DATA ---")
print(experiment.head())

# Check missing values

print("\n--- MISSING VALUES IN ORDERS ---")
print(orders.isnull().sum())

print("\n--- MISSING VALUES IN CUSTOMERS ---")
print(customers.isnull().sum())

print("\n--- MISSING VALUES IN STORES ---")
print(stores.isnull().sum())

print("\n--- MISSING VALUES IN RIDERS ---")
print(riders.isnull().sum())

print("\n--- MISSING VALUES IN EXPERIMENT ---")
print(experiment.isnull().sum())

# Check duplicate records

print("\n--- DUPLICATE ANALYSIS ---")

print("完全 duplicate rows:", orders.duplicated().sum())

print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

print("Unique order IDs:", orders["order_id"].nunique())

# Investigate duplicate order IDs

duplicate_orders = orders[
    orders.duplicated(subset="order_id", keep=False)
]

duplicate_orders = duplicate_orders.sort_values("order_id")

print("\n--- DUPLICATE ORDER DETAILS ---")

print(duplicate_orders[
    ["order_id", "created_at", "source_system", "city", "gmv"]
].head(20).to_string(index=False))

# Investigate timestamp formats

utc_count = orders["created_at"].str.endswith("Z").sum()
ist_count = len(orders) - utc_count

print("\n--- TIMESTAMP ANALYSIS ---")
print("UTC timestamps:", utc_count)
print("IST timestamps:", ist_count)
print("Total timestamps:", len(orders))

# Convert all timestamps to IST

utc_mask = orders["created_at"].str.endswith("Z")

# Convert UTC timestamps to IST
utc_times = pd.to_datetime(
    orders.loc[utc_mask, "created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

# Parse existing IST timestamps
ist_times = pd.to_datetime(
    orders.loc[~utc_mask, "created_at"]
)

# Create standardised timestamp column
orders["created_at_ist"] = pd.NaT

orders.loc[utc_mask, "created_at_ist"] = utc_times
orders.loc[~utc_mask, "created_at_ist"] = ist_times

print("\n--- STANDARDISED TIMESTAMPS ---")
print(orders[["created_at", "created_at_ist"]].head(10))

# Investigate city name inconsistencies

print("\n--- UNIQUE CITY NAMES ---")

print(orders["city"].value_counts())

print("\nTotal unique city names:",
      orders["city"].nunique())

# Standardise city names

city_mapping = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",

    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",

    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",

    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

# Preserve original city names
orders["city_raw"] = orders["city"]

# Create standardised city column
# Standardise city names by removing spaces and ignoring case

orders["city_clean"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map({
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "mumbai": "Mumbai",
        "bombay": "Mumbai",
        "gurugram": "Gurugram",
        "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad"
    })
)

print("\n--- STANDARDISED CITY NAMES ---")
print(orders["city_clean"].value_counts())

print("\nUnmapped city values:",
      orders["city_clean"].isnull().sum())

# Investigate unmapped city names

unmapped_cities = orders[
    orders["city_clean"].isnull()
]

print("\n--- UNMAPPED CITY NAMES ---")
print(unmapped_cities["city"].value_counts())

print("\nUnique unmapped values:")
print(unmapped_cities["city"].unique())

print(orders.loc[orders["city_clean"].isnull(), "city"].unique())
print(orders.loc[orders["city_clean"].isnull(), "city"].value_counts().to_string())

print("\n--- FINAL CITY COUNTS ---")
print(orders["city_clean"].value_counts())

print("\nUnmapped records:", orders["city_clean"].isnull().sum())

# Analyse order statuses

print("\n--- ORDER STATUS ANALYSIS ---")

print(orders["status"].value_counts())

print("\n--- TEST ORDER ANALYSIS ---")

print(orders["is_test"].value_counts())

# Investigate refunded orders

refunded_orders = orders[orders["status"] == "REFUNDED"]

print("\n--- REFUNDED ORDER DETAILS ---")

print(refunded_orders[
    ["order_id", "customer_id", "status", "gmv", "city"]
].head(10).to_string(index=False))

print("\nTotal refunded records:", len(refunded_orders))

print("Negative GMV records:",
      (refunded_orders["gmv"] < 0).sum())

print("Positive GMV records:",
      (refunded_orders["gmv"] > 0).sum())

refunded_orders = orders[orders["status"] == "REFUNDED"].copy()

refunded_orders["original_order_id"] = (
    refunded_orders["order_id"].str.replace("-R", "", regex=False)
)

original_order_ids = set(orders["order_id"])

matched_refunds = refunded_orders[
    refunded_orders["original_order_id"].isin(original_order_ids)
]

print("\n--- REFUND MATCHING CHECK ---")
print("Total refunds:", len(refunded_orders))
print("Matching original orders:", len(matched_refunds))
print("Unmatched refunds:", len(refunded_orders) - len(matched_refunds))

print("\n--- ORDER STATUS CHECK ---")
print(orders["status"].value_counts())

print("\n--- TEST ORDER CHECK ---")
print(orders["is_test"].value_counts())

print("\nTest orders in original dataset:")
print((orders["is_test"] == True).sum())


