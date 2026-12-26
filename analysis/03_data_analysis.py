import pandas as pd

# Load cleaned datasets
orders = pd.read_csv("data/cleaned/delivered_orders.csv")

# Convert timestamp column
orders["created_at"] = pd.to_datetime(orders["created_at"])

print("Total delivered orders:", len(orders))
print("\nDataset preview:")
print(orders.head())

# Extract order hour
orders["hour"] = orders["created_at"].dt.hour

# Classify night and day orders
orders["hour_band"] = orders["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

print("\n--- NIGHT VS DAY ORDERS ---")
print(orders["hour_band"].value_counts())

print("\nOrder percentage:")
print(
    (orders["hour_band"].value_counts(normalize=True) * 100).round(2)
)

# Orders by city and hour band

city_analysis = orders.groupby(
    ["city", "hour_band"]
).size().unstack(fill_value=0)

print("\n--- CITY-WISE ORDER ANALYSIS ---")
print(city_analysis)

# Calculate AOV by night and day

aov_analysis = orders.groupby("hour_band")["gmv"].mean()

print("\n--- NIGHT VS DAY AOV ---")
print(aov_analysis.round(2))

# Calculate on-time delivery

orders["on_time"] = (
    orders["delivered_minutes"] <= orders["promised_minutes"]
)

on_time_analysis = orders.groupby("hour_band")["on_time"].mean() * 100

print("\n--- NIGHT VS DAY ON-TIME DELIVERY ---")
print(on_time_analysis.round(2))

# Load refunded orders
refunds = pd.read_csv("data/cleaned/refunded_orders.csv")

# Remove -R to identify original order IDs
refunds["original_order_id"] = (
    refunds["order_id"].str.replace("-R", "", regex=False)
)

# Load original order details
original_orders = pd.read_csv("data/cleaned/all_cleaned_orders.csv")

# Match refunds with original orders
refunds = refunds.merge(
    original_orders[["order_id", "created_at", "city"]],
    left_on="original_order_id",
    right_on="order_id",
    suffixes=("_refund", "_original")
)

print("\n--- REFUND MATCHING ---")
print("Matched refund records:", len(refunds))

# Convert original timestamps to datetime
refunds["created_at_original"] = pd.to_datetime(
    refunds["created_at_original"]
)

# Identify hour band
refunds["hour"] = refunds["created_at_original"].dt.hour

refunds["hour_band"] = refunds["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

# Filter refunds since launch
launch_date = pd.Timestamp("2026-09-28")

refunds_since_launch = refunds[
    refunds["created_at_original"] >= launch_date
].copy()

# Calculate refunded GMV
refunds_since_launch["refunded_gmv"] = (
    refunds_since_launch["gmv"].abs()
)

# Filter delivered orders since launch
launch_orders = orders[
    orders["created_at"] >= launch_date
].copy()

# Calculate GMV
gmv_by_band = launch_orders.groupby("hour_band")["gmv"].sum()

# Calculate refunded GMV
refund_gmv_by_band = refunds_since_launch.groupby(
    "hour_band"
)["refunded_gmv"].sum()

# Calculate refund rate
refund_rate = (refund_gmv_by_band / gmv_by_band) * 100

print("\n--- REFUND RATE SINCE LAUNCH ---")
print(refund_rate.round(2))

# Calculate night repeat customer rate

# Select night orders since launch
night_orders = launch_orders[
    launch_orders["hour_band"] == "Night"
]

# Count night orders per customer
night_customer_orders = night_orders.groupby(
    "customer_id"
).size()

# Count customers with 2 or more night orders
repeat_customers = (
    night_customer_orders >= 2
).sum()

# Count all customers who placed night orders
total_night_customers = len(night_customer_orders)

# Calculate repeat rate
repeat_rate = (
    repeat_customers / total_night_customers
) * 100

print("\n--- NIGHT REPEAT CUSTOMER RATE ---")
print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")

# Load experiment assignments
experiment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

print("\n--- EXPERIMENT GROUP DISTRIBUTION ---")
print(experiment["experiment_group"].value_counts())

# Merge experiment assignments with night orders
experiment_orders = night_orders.merge(
    experiment,
    on="customer_id",
    how="inner"
)

# Count night orders per experiment group
night_orders_per_group = experiment_orders.groupby(
    "experiment_group"
)["order_id"].count()

# Calculate orders per assigned user
assigned_users = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

orders_per_user = (
    night_orders_per_group / assigned_users
)

print("\n--- NIGHT ORDERS PER ASSIGNED USER ---")
print(orders_per_user.round(4))

# Calculate percentage lift
free_rate = orders_per_user["free_delivery"]
control_rate = orders_per_user["control"]

lift = ((free_rate - control_rate) / control_rate) * 100

print("\nPercentage lift:", round(lift, 2), "%")

from statsmodels.stats.proportion import proportions_ztest

# Count customers who placed at least one night order
night_buyers = experiment_orders.groupby(
    "experiment_group"
)["customer_id"].nunique()

# Total assigned customers
total_users = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

# Prepare values
successes = [
    night_buyers["free_delivery"],
    night_buyers["control"]
]

totals = [
    total_users["free_delivery"],
    total_users["control"]
]

# Perform statistical test
z_stat, p_value = proportions_ztest(successes, totals)

print("\n--- NIGHT CONVERSION SIGNIFICANCE TEST ---")
print("Z-statistic:", round(z_stat, 4))
print("P-value:", p_value)

# Calculate AOV for night orders by experiment group

experiment_aov = experiment_orders.groupby(
    "experiment_group"
)["gmv"].mean()

print("\n--- EXPERIMENT NIGHT AOV ---")
print(experiment_aov.round(2))

from scipy.stats import ttest_ind

# Separate GMV values by experiment group
free_gmv = experiment_orders[
    experiment_orders["experiment_group"] == "free_delivery"
]["gmv"]

control_gmv = experiment_orders[
    experiment_orders["experiment_group"] == "control"
]["gmv"]

# Perform independent t-test
t_stat, p_value = ttest_ind(
    free_gmv,
    control_gmv,
    equal_var=False
)

print("\n--- AOV SIGNIFICANCE TEST ---")
print("T-statistic:", round(t_stat, 4))
print("P-value:", round(p_value, 4))

# Load cost data
costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

print("\n--- RIDER COST DATA ---")
print(costs.head())

print("\nColumns:")
print(costs.columns.tolist())

import json

# Load cost sheet
with open("data/raw/cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print("\n--- COST SHEET DETAILS ---")
print(cost_sheet)

# Load store information
stores = pd.read_csv("data/raw/stores.csv")

print("\n--- NIGHT-ENABLED STORES ---")
print(stores[stores["night_enabled"] == True])

print("\nTotal night-enabled stores:",
      stores["night_enabled"].sum())

# Check launch-period dates

print("\n--- LAUNCH PERIOD ---")
print("First order date:", launch_orders["created_at"].min())
print("Last order date:", launch_orders["created_at"].max())

print(
    "Number of calendar nights:",
    (launch_orders["created_at"].max().normalize()
     - pd.Timestamp("2026-09-28")).days + 1
)

# Create all calendar nights in the launch period
night_dates = pd.date_range(
    start="2026-09-28",
    end="2026-11-22",
    freq="D"
)

# Get night-enabled stores
night_stores = stores[
    stores["night_enabled"] == True
][["store_id", "city"]]

# Create every possible store-night combination
store_nights = night_stores.merge(
    pd.DataFrame({"date": night_dates}),
    how="cross"
)

# Select night orders since launch
launch_night_orders = launch_orders[
    launch_orders["hour_band"] == "Night"
].copy()

launch_night_orders["date"] = (
    launch_night_orders["created_at"].dt.normalize()
)

# Count orders for each store-night
order_counts = launch_night_orders.groupby(
    ["store_id", "date"]
).size().reset_index(name="order_count")

# Include store-nights with zero orders
store_nights = store_nights.merge(
    order_counts,
    on=["store_id", "date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0).astype(int)
)

# Calculate fixed costs
store_nights["fixed_cost"] = 2300

print("\n--- STORE-NIGHT ANALYSIS ---")
print("Total store-nights:", len(store_nights))
print("Zero-order store-nights:",
      (store_nights["order_count"] == 0).sum())
print("Total night orders:", store_nights["order_count"].sum())
print("Total fixed operating cost: ₹",
      store_nights["fixed_cost"].sum())

# Calculate contribution margin

# Load rider costs
costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

# Calculate revenue
launch_orders["net_revenue"] = (
    0.22 * (launch_orders["gmv"] - launch_orders["discount"])
    + launch_orders["delivery_fee"]
)

# Add rider cost
launch_orders = launch_orders.merge(
    costs,
    on="hour",
    how="left"
)

# Add date
launch_orders["date"] = (
    launch_orders["created_at"].dt.normalize()
)

# Calculate fixed store cost per order
store_nights["fixed_cost_per_order"] = (
    store_nights["fixed_cost"]
    / store_nights["order_count"]
)

# Match fixed cost to each night order
launch_orders = launch_orders.merge(
    store_nights[
        ["store_id", "date", "fixed_cost_per_order"]
    ],
    on=["store_id", "date"],
    how="left"
)

# Apply fixed store cost only to night orders
launch_orders["fixed_cost_per_order"] = (
    launch_orders["fixed_cost_per_order"].fillna(0)
)

launch_orders.loc[
    launch_orders["hour_band"] == "Day",
    "fixed_cost_per_order"
] = 0

# Apply fixed store cost only to night orders
launch_orders["fixed_cost_per_order"] = (
    launch_orders["fixed_cost_per_order"].fillna(0)
)

launch_orders.loc[
    launch_orders["hour_band"] == "Day",
    "fixed_cost_per_order"
] = 0

# Apply fixed store cost only to night orders
launch_orders["fixed_cost_per_order"] = (
    launch_orders["fixed_cost_per_order"].fillna(0)
)

launch_orders.loc[
    launch_orders["hour_band"] == "Day",
    "fixed_cost_per_order"
] = 0

# Apply fixed store cost only to night orders
launch_orders["fixed_cost_per_order"] = (
    launch_orders["fixed_cost_per_order"].fillna(0)
)

launch_orders.loc[
    launch_orders["hour_band"] == "Day",
    "fixed_cost_per_order"
] = 0


# Calculate contribution margin
launch_orders["contribution_margin"] = (
    launch_orders["net_revenue"]
    - launch_orders["rider_cost_per_order"]
    - 7
    - launch_orders["fixed_cost_per_order"]
)

print("\n--- MARGIN DIAGNOSTIC ---")

print(
    launch_orders.groupby("hour_band")[
        ["net_revenue", "rider_cost_per_order",
         "fixed_cost_per_order", "contribution_margin"]
    ].mean().round(2)
)

# Calculate average margin by hour band
margin_analysis = launch_orders.groupby(
    "hour_band"
)["contribution_margin"].mean()

print("\n--- CONTRIBUTION MARGIN PER ORDER ---")
print(margin_analysis.round(2))

city_margin = launch_orders.groupby(
    ["city", "hour_band"]
)["contribution_margin"].mean().unstack()

print("\n--- CONTRIBUTION MARGIN BY CITY ---")
print(city_margin.round(2))

# Export order-level contribution margin for Power BI

launch_orders[
    [
        "order_id",
        "customer_id",
        "city",
        "created_at",
        "hour_band",
        "gmv",
        "contribution_margin"
    ]
].to_csv(
    "data/cleaned/launch_order_margin.csv",
    index=False
)

print("Contribution margin data exported successfully!")


# Net GMV by city since launch

city_gmv = launch_orders.groupby("city")["gmv"].sum()

refund_gmv = refunds[
    refunds["created_at_original"] >= pd.Timestamp("2026-09-28")
].groupby("city_original")["gmv"].sum().abs()

net_gmv = city_gmv - refund_gmv

print("\n--- NET GMV BY CITY SINCE LAUNCH ---")
print(net_gmv.sort_values(ascending=False).round(2))

# Night order share since launch

total_orders = len(launch_orders)

night_orders_count = len(
    launch_orders[launch_orders["hour_band"] == "Night"]
)

night_share = (night_orders_count / total_orders) * 100

print("\n--- NIGHT ORDER SHARE SINCE LAUNCH ---")
print("Total orders:", total_orders)
print("Night orders:", night_orders_count)
print("Night order share:", round(night_share, 2), "%")

# Night vs Day AOV since launch

aov_analysis = launch_orders.groupby(
    "hour_band"
)["gmv"].mean()

print("\n--- NIGHT VS DAY AOV SINCE LAUNCH ---")
print(aov_analysis.round(2))

# On-time delivery percentage since launch

launch_orders["on_time"] = (
    launch_orders["delivered_minutes"]
    <= launch_orders["promised_minutes"]
)

on_time_analysis = launch_orders.groupby(
    "hour_band"
)["on_time"].mean() * 100

print("\n--- NIGHT VS DAY ON-TIME DELIVERY SINCE LAUNCH ---")
print(on_time_analysis.round(2))

# Duplicate order rows removed

raw_orders = pd.read_csv("data/raw/orders.csv")

duplicate_count = raw_orders.duplicated(
    subset=["order_id"]
).sum()

print("\n--- DUPLICATE ORDER ROWS REMOVED ---")
print("Duplicate rows:", duplicate_count)

# Count UTC timestamp rows

utc_count = raw_orders["created_at"].str.endswith("Z").sum()

ist_count = len(raw_orders) - utc_count

print("\n--- TIMESTAMP FORMAT ANALYSIS ---")
print("UTC timestamp rows:", utc_count)
print("IST timestamp rows:", ist_count)

# Refund record count

print("\n--- REFUND RECORD ANALYSIS ---")
print("Raw refund records:", len(raw_orders[
    raw_orders["status"] == "REFUNDED"
]))

print("Cleaned refund records:", len(refunds))
print("Matched refund records:", refunds["original_order_id"].notna().sum())

# Experiment group distribution

experiment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

group_counts = experiment["experiment_group"].value_counts()

print("\n--- EXPERIMENT GROUP DISTRIBUTION ---")
print(group_counts)

print("\nGroup percentages:")
print(
    (group_counts / len(experiment) * 100).round(2)
)

from scipy.stats import chisquare

observed = group_counts.values

expected = [
    len(experiment) / 2,
    len(experiment) / 2
]

chi_stat, p_value = chisquare(
    observed,
    f_exp=expected
)

print("\n--- SAMPLE RATIO MISMATCH TEST ---")
print("Chi-square statistic:", round(chi_stat, 4))
print("P-value:", round(p_value, 4))

from scipy.stats import ttest_ind

# Count night orders for each customer
night_order_counts = launch_orders[
    launch_orders["hour_band"] == "Night"
].groupby("customer_id").size()

# Include customers with zero night orders
user_orders = experiment[["customer_id", "experiment_group"]].copy()

user_orders["night_orders"] = (
    user_orders["customer_id"]
    .map(night_order_counts)
    .fillna(0)
)

# Separate experiment groups
free = user_orders[
    user_orders["experiment_group"] == "free_delivery"
]["night_orders"]

control = user_orders[
    user_orders["experiment_group"] == "control"
]["night_orders"]

# Calculate averages
free_avg = free.mean()
control_avg = control.mean()

# Welch's t-test
t_stat, p_value = ttest_ind(
    free,
    control,
    equal_var=False
)

print("\n--- EXPERIMENT FREQUENCY SIGNIFICANCE ---")
print("Free delivery orders/user:", round(free_avg, 4))
print("Control orders/user:", round(control_avg, 4))
print("Percentage lift:", round(
    (free_avg - control_avg) / control_avg * 100, 2
), "%")
print("T-statistic:", round(t_stat, 4))
print("P-value:", p_value)

import numpy as np

rng = np.random.default_rng(42)

n_boot = 10000
boot_diffs = np.empty(n_boot)
boot_lifts = np.empty(n_boot)

for i in range(n_boot):

    f = rng.choice(free.to_numpy(), size=len(free), replace=True)
    c = rng.choice(control.to_numpy(), size=len(control), replace=True)

    boot_diffs[i] = f.mean() - c.mean()
    boot_lifts[i] = (f.mean() - c.mean()) / c.mean() * 100

ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
lift_low, lift_high = np.percentile(boot_lifts, [2.5, 97.5])

print("\n--- 95% BOOTSTRAP CONFIDENCE INTERVAL ---")
print("Difference CI:", round(ci_low, 4), "to", round(ci_high, 4))
print("Lift CI:", round(lift_low, 2), "% to", round(lift_high, 2), "%")

# Compare contribution margin by experiment group

night_experiment = launch_orders[
    launch_orders["hour_band"] == "Night"
].merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

margin_comparison = night_experiment.groupby(
    "experiment_group"
)["contribution_margin"].mean()

print("\n--- CONTRIBUTION MARGIN BY EXPERIMENT GROUP ---")
print(margin_comparison.round(2))

# Weekly experiment performance

weekly_data = launch_orders[
    launch_orders["hour_band"] == "Night"
].merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

weekly_data["week"] = (
    weekly_data["created_at"].dt.to_period("W").astype(str)
)

weekly_orders = weekly_data.groupby(
    ["week", "experiment_group"]
).size().unstack(fill_value=0)

weekly_users = experiment["experiment_group"].value_counts()

weekly_frequency = weekly_orders.div(weekly_users, axis=1)

weekly_frequency["lift_pct"] = (
    (weekly_frequency["free_delivery"] -
     weekly_frequency["control"])
    / weekly_frequency["control"] * 100
)

print("\n--- WEEKLY NOVELTY EFFECT ---")
print(weekly_frequency.round(3))

# Total contribution margin per assigned user

user_margin = night_experiment.groupby(
    ["customer_id", "experiment_group"]
)["contribution_margin"].sum().reset_index()

# Include users with zero night orders
margin_per_user = experiment[
    ["customer_id", "experiment_group"]
].merge(
    user_margin,
    on=["customer_id", "experiment_group"],
    how="left"
)

margin_per_user["contribution_margin"] = (
    margin_per_user["contribution_margin"].fillna(0)
)

result = margin_per_user.groupby(
    "experiment_group"
)["contribution_margin"].mean()

print("\n--- CONTRIBUTION MARGIN PER ASSIGNED USER ---")
print(result.round(2))

print(
    "\nDifference:",
    round(
        result["free_delivery"] - result["control"], 2
    )
)

from scipy.stats import ttest_ind

free_margin = margin_per_user[
    margin_per_user["experiment_group"] == "free_delivery"
]["contribution_margin"]

control_margin = margin_per_user[
    margin_per_user["experiment_group"] == "control"
]["contribution_margin"]

t_stat, p_value = ttest_ind(
    free_margin,
    control_margin,
    equal_var=False
)

print("\n--- MARGIN SIGNIFICANCE TEST ---")
print("T-statistic:", round(t_stat, 4))
print("P-value:", p_value)