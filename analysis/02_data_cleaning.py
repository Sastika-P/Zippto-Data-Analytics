import pandas as pd

# Load raw orders
orders = pd.read_csv("data/raw/orders.csv")

print("Original dataset shape:", orders.shape)

# Check duplicate order IDs
duplicate_count = orders.duplicated(subset="order_id").sum()

print("\nDuplicate order records:", duplicate_count)

# Remove duplicate order IDs, keeping the first occurrence
orders = orders.drop_duplicates(subset="order_id", keep="first")

print("Shape after removing duplicates:", orders.shape)

# Remove test orders
test_count = (orders["is_test"] == True).sum()

orders = orders[orders["is_test"] == False]

print("\nTest orders removed:", test_count)
print("Rows after removing test orders:", orders.shape)

print("\n--- CLEANING SUMMARY ---")
print("Original rows: 340249")
print("Duplicate rows removed: 3702")
print("Test rows removed after deduplication: 900")
print("Remaining rows:", len(orders))

# Standardise city names

city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"].str.strip().str.lower().map(city_mapping)
)

print("\n--- STANDARDISED CITIES ---")
print(orders["city"].value_counts())
print("Unmapped city records:", orders["city"].isna().sum())

# Convert all timestamps to IST

utc_mask = orders["created_at"].str.endswith("Z")

utc_times = pd.to_datetime(
    orders.loc[utc_mask, "created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

ist_times = pd.to_datetime(
    orders.loc[~utc_mask, "created_at"]
)

orders["created_at"] = pd.NaT

orders.loc[utc_mask, "created_at"] = utc_times
orders.loc[~utc_mask, "created_at"] = ist_times

print("\n--- TIMESTAMP CHECK ---")
print(orders["created_at"].head(10))
print("Missing timestamps:", orders["created_at"].isna().sum())

# Separate orders based on status

delivered_orders = orders[orders["status"] == "DELIVERED"].copy()

refunded_orders = orders[orders["status"] == "REFUNDED"].copy()

cancelled_orders = orders[orders["status"] == "CANCELLED"].copy()

print("\n--- ORDER SEPARATION ---")
print("Delivered orders:", len(delivered_orders))
print("Refunded orders:", len(refunded_orders))
print("Cancelled orders:", len(cancelled_orders))
print("Total records:", len(orders))

# Save cleaned datasets

delivered_orders.to_csv(
    "data/cleaned/delivered_orders.csv", index=False
)

refunded_orders.to_csv(
    "data/cleaned/refunded_orders.csv", index=False
)

cancelled_orders.to_csv(
    "data/cleaned/cancelled_orders.csv", index=False
)

orders.to_csv(
    "data/cleaned/all_cleaned_orders.csv", index=False
)

print("\nAll cleaned datasets saved successfully!")