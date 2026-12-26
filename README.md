# Zippto – Data Analytics Project

## Project Overview

Zippto is a 10-minute grocery delivery application that launched midnight-to-4 AM delivery across four cities.

This project analyses whether night-time delivery creates sustainable business value or results in financial losses. It also evaluates the impact of free delivery through a randomised customer experiment.

## Dataset

The raw and cleaned dataset files are not included in this repository.

This project was developed using the dataset provided for the India AI Open Round 2 Data Analyst (Build) assignment.

To run the analysis scripts, obtain the original dataset from the assignment source and place the files in the appropriate folders under `data/`.

## Business Objectives

1. Analyse delivered orders after data cleaning.
2. Calculate Net GMV by city.
3. Measure night-time order share.
4. Compare Average Order Value (AOV) between day and night.
5. Evaluate on-time delivery performance.
6. Calculate contribution margin per order.
7. Identify cities with the highest night-time losses.
8. Analyse night-time customer repeat behaviour.
9. Compare refund rates between day and night.
10. Identify and remove duplicate orders.
11. Standardise mixed UTC and IST timestamps.
12. Evaluate the impact of free delivery using an A/B test.

## Dashboard Preview

![Zippto Power BI Dashboard](dashboard/dashboard_preview.png)

## Tools and Technologies

- MySQL – Data cleaning, SQL queries and business analysis.
- Python – Data analysis, statistical testing and validation.
- Pandas – Data manipulation.
- Power BI – Interactive dashboard development.
- VS Code – Development and documentation.

## Key Findings

| Metric | Result |
|---|---:|
| Total cleaned orders | 335,647 |
| Delivered orders | 316,981 |
| Duplicate excess rows removed | 3,702 |
| Night orders | 29,343 |
| Night order share | 16.89% |
| Day contribution margin/order | ₹97.17 |
| Night contribution margin/order | -₹21.52 |
| Night repeat rate | 85.72% |
| Free delivery night order frequency lift | 14.85% |

## City-wise Night Contribution Margin

| City | Night Orders | Margin per Order |
|---|---:|---:|
| Bengaluru | 10,070 | -₹1.77 |
| Mumbai | 8,973 | -₹9.41 |
| Gurugram | 5,239 | -₹50.65 |
| Hyderabad | 5,061 | -₹52.14 |

## Experiment Findings

A randomised experiment compared customers assigned to a control group and a free-delivery group.

- Free delivery increased night-order frequency by 14.85%.
- The increase in night-order frequency was statistically significant.
- Conversion-rate difference was not statistically significant.
- Free delivery resulted in a lower contribution margin per order.
- The observed order-frequency lift weakened over the eight-week period.
- Contribution margin per assigned customer declined from ₹-5.41 in the control group to ₹-24.58 in the free-delivery group.

## Business Recommendation

Night delivery generates customer engagement but currently operates at a loss.

The analysis suggests prioritising profitability improvements before expanding night-time operations.

Key recommendations:

- Improve night-time unit economics.
- Prioritise cost optimisation in Hyderabad and Gurugram.
- Focus on maintaining Bengaluru's relatively stronger performance.
- Avoid broad free-delivery promotions.
- Use targeted incentives to encourage customer retention.
- Monitor contribution margin and repeat customer behaviour.

## Project Structure
Zippto_Analysis/
│
├── analysis/
│   ├── 01_data_exploration.py
│   ├── 02_data_cleaning.py
│   ├── 03_data_analysis.py
│   └── 04_experiment_analysis.py
│
├── data/
│   ├── raw/
│   └── cleaned/
│
├── sql/
│   └── zippto_analysis.sql
│
├── reports/
│   ├── data_quality_report.md
│   ├── unit_economics_report.md
│   ├── CFO_Memo.md
│   ├── ai_judgement_report.md
│   └── business_analysis_report.md
│
├── dashboard/
│   └── Zippto_Dashboard.pbix
│
├── utilities/
│   ├── test.py
│   └── check_paths.py
│
├── .gitignore
├── README.md
└── requirements.txt

## How to Run the Project

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Data Exploration

```bash
python analysis/01_data_exploration.py
```

### 3. Run Data Cleaning

```bash
python analysis/02_data_cleaning.py
```

### 4. Run Business Analysis

```bash
python analysis/03_data_analysis.py
```

### 5. Run Experiment Analysis

```bash
python analysis/04_experiment_analysis.py
```

**Additional Resources:**
- SQL queries: `sql/zippto_analysis.sql`
- Power BI dashboard: `dashboard/Zippto_Dashboard.pbix`
- Detailed reports: `reports/`


## Conclusion

This project demonstrates the use of SQL, Python, statistical analysis and Power BI to solve a real-world business problem.

The findings show how data-driven decisions can help businesses balance customer engagement, operational performance and profitability.

