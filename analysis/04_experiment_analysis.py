import pandas as pd
import numpy as np
from scipy import stats

# Load customer-level experiment data
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE_DIR / "data" / "cleaned" / "experiment_customer_data.csv"
)

print("Dataset shape:", df.shape)

# Validate dataset
assert df.shape == (42000, 4), "Dataset must contain 42,000 rows and 4 columns."

control = df[df["experiment_group"] == "control"]
treatment = df[df["experiment_group"] == "free_delivery"]

assert len(control) == 20902, "Control group count mismatch."
assert len(treatment) == 21098, "Free delivery group count mismatch."

print("\nGROUP SUMMARY")
print(
    df.groupby("experiment_group")["night_orders"]
    .agg(["count", "sum", "mean"])
)

print("\nCONVERSION SUMMARY")
print(
    df.groupby("experiment_group")["converted"]
    .agg(["count", "sum", "mean"])
)

# =====================================
# 1. CONVERSION RATE ANALYSIS
# =====================================

n1 = len(control)
n2 = len(treatment)

x1 = control["converted"].sum()
x2 = treatment["converted"].sum()

p1 = x1 / n1
p2 = x2 / n2

difference = p2 - p1

# 95% confidence interval
se = np.sqrt(
    (p1 * (1 - p1) / n1) +
    (p2 * (1 - p2) / n2)
)

ci_low = difference - 1.96 * se
ci_high = difference + 1.96 * se

# Two-proportion z-test
pooled = (x1 + x2) / (n1 + n2)

se_test = np.sqrt(
    pooled * (1 - pooled) * (1 / n1 + 1 / n2)
)

z_score = difference / se_test
p_value = 2 * stats.norm.sf(abs(z_score))

print("\nCONVERSION RATE ANALYSIS")
print("Control:", round(p1 * 100, 2), "%")
print("Free Delivery:", round(p2 * 100, 2), "%")
print("Difference:", round(difference * 100, 2), "percentage points")
print("95% CI:", round(ci_low * 100, 2), "to", round(ci_high * 100, 2))
print("Z-statistic:", round(z_score, 4))
print("P-value:", f"{p_value:.10g}")

# =====================================
# 2. NIGHT ORDER FREQUENCY ANALYSIS
# =====================================

a = control["night_orders"]
b = treatment["night_orders"]

result = stats.ttest_ind(
    b, a, equal_var=False, alternative="two-sided"
)

difference = b.mean() - a.mean()

se = np.sqrt(
    b.var(ddof=1) / len(b) +
    a.var(ddof=1) / len(a)
)

df_welch = (
    (b.var(ddof=1) / len(b) + a.var(ddof=1) / len(a)) ** 2
    /
    (
        (b.var(ddof=1) / len(b)) ** 2 / (len(b) - 1)
        +
        (a.var(ddof=1) / len(a)) ** 2 / (len(a) - 1)
    )
)

critical = stats.t.ppf(0.975, df_welch)

ci_low = difference - critical * se
ci_high = difference + critical * se

print("\nNIGHT ORDER FREQUENCY ANALYSIS")
print("Control:", round(a.mean(), 4))
print("Free Delivery:", round(b.mean(), 4))
print("Absolute Difference:", round(difference, 4))
print("Relative Lift:", round((difference / a.mean()) * 100, 2), "%")
print("95% CI:", round(ci_low, 4), "to", round(ci_high, 4))
print("T-statistic:", round(result.statistic, 4))
print("P-value:", f"{result.pvalue:.10g}")

# =====================================
# 3. FINAL INTERPRETATION
# =====================================

print("\nEXPERIMENT CONCLUSION")

if p_value < 0.05:
    print("Night conversion difference is statistically significant.")
else:
    print("Night conversion difference is not statistically significant.")

if result.pvalue < 0.05:
    print("Night order frequency difference is statistically significant.")
else:
    print("Night order frequency difference is not statistically significant.")