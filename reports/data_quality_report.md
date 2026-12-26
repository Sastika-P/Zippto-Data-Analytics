# Zippto – Data Quality Report

## 1. Project Overview

Zippto is a 10-minute grocery delivery application that recently launched midnight-to-4 AM delivery across four cities.

The objective of this project is to analyse delivery performance, customer behaviour, refunds, contribution margins and the impact of free delivery during night hours.

## 2. Data Cleaning Objective

The raw dataset contained several real-world data quality issues that needed to be identified and corrected before performing business analysis.

The cleaning process focused on:

- Identifying and removing duplicate orders.
- Standardising city names.
- Handling mixed UTC and IST timestamps.
- Correctly processing refunded orders.
- Identifying and excluding test orders.
- Preparing clean datasets for accurate business analysis.

## 3. Tools Used

- MySQL – Data cleaning and business analysis.
- Python – Data processing and validation.
- VS Code – Project development and documentation.

## 4. Duplicate Order Identification and Removal

The raw orders dataset contained duplicate order IDs, which could lead to inaccurate order counts and business metrics.

The following checks were performed:

| Description | Count |
|---|---:|
| Total raw order rows | 340,249 |
| Unique order IDs | 336,547 |
| Duplicate order IDs (excess rows) | 3,702 |

**Cleaning approach:**

Duplicate records were identified using `order_id` as the unique identifier. Duplicate order entries were removed to ensure that each order was represented only once in the cleaned dataset.

**Result:**

After deduplication, the dataset contained 336,547 unique order IDs.

## 5. UTC and IST Timestamp Standardisation

The raw dataset contained timestamps in two different time zones: UTC and IST.

This issue was important because the project defines night orders as orders placed between 00:00 and 04:00 IST. Using mixed time zones without standardisation could incorrectly classify orders as day or night orders.

**Issue identified:**

| Description | Count |
|---|---:|
| Total raw order rows | 340,249 |
| Rows with UTC timestamps | 102,224 |

The UTC timestamps were identified by checking records with the `Z` suffix in the timestamp field.

**Cleaning approach:**

UTC timestamps were converted to IST (UTC + 5 hours and 30 minutes) before applying the night and day classification.

**Result:**

All timestamps used for the night-versus-day analysis were standardised to IST (UTC + 05:30), ensuring consistent classification of day and night orders.

## 6. City Name Standardisation

The raw dataset contained inconsistent city names due to abbreviations, alternative city names, differences in capitalisation and trailing spaces.

These inconsistencies could cause incorrect city-wise aggregations and business reporting.

### Issues Identified

The raw dataset contained multiple inconsistent city-name variations representing four actual cities.

### Standardisation Mapping

| Raw city name | Standardised city |
|---|---|
| Bangalore | Bengaluru |
| Bengaluru | Bengaluru |
| bengaluru (trailing space) | Bengaluru |
| BLR | Bengaluru |
| Bombay | Mumbai |
| mumbai | Mumbai |
| Gurgaon | Gurugram |
| Gurugram | Gurugram |
| Hyd | Hyderabad |
| Hyderabad | Hyderabad |
| hyderabad (trailing space) | Hyderabad |

### Cleaning Approach

City names were standardised by:
- Mapping Bangalore and BLR to Bengaluru.
- Mapping Bombay to Mumbai.
- Mapping Gurgaon to Gurugram.
- Mapping Hyd to Hyderabad.
- Removing unnecessary leading or trailing spaces.
- Standardising capitalisation.

### Result

All city records were standardised into four consistent city names: Bengaluru, Mumbai, Gurugram and Hyderabad.

## 7. Refund Identification and Handling

The raw dataset contained refunded orders recorded separately from delivered orders. Refund transactions were handled carefully to avoid double-counting orders and incorrectly calculating revenue.

### Issue Identified

Refund records were identified using the `REFUNDED` status in the raw orders dataset.

The validation showed:

| Order Status | Total Rows | Negative GMV Rows |
|---|---:|---:|
| DELIVERED | 321,328 | 0 |
| REFUNDED | 10,128 | 10,128 |
| CANCELLED | 8,793 | 0 |

All 10,128 refund records contained negative GMV values.

### Cleaning Approach

- Refund records were maintained separately from delivered orders.
- Refund amounts were treated as negative adjustments to GMV.
- Refunds were matched with their original delivered orders using the order ID relationship.
- The original delivered order timestamp was used to classify refunds as day or night.
- Refund amounts were subtracted from delivered GMV when calculating Net GMV.

### Result

Refunds were incorporated into Net GMV and refund-rate calculations without counting refunded transactions as additional delivered orders. They were attributed to the correct city and day/night period using their original delivered orders.

## 8. Test Order Identification and Removal

The raw dataset contained test orders generated for testing purposes rather than representing genuine customer transactions.

Including these records could distort business metrics such as order volume, GMV, average order value and contribution margin.

### Issue Identified

| Order Type | Number of Rows |
|---|---:|
| Test orders (True) | 917 |
| Non-test orders (False) | 339,332 |
| Total raw rows | 340,249 |

### Cleaning Approach

The `is_test` column was used to identify test orders.

- Records marked `TRUE` were identified as test orders.
- Records marked `FALSE` were treated as genuine orders.
- Test orders were excluded from business performance analysis.

### Result

A total of 917 raw test-order rows were identified. After removing duplicate order IDs, 900 unique test orders remained and were excluded from business analysis.

This ensured that the final cleaned dataset contained only genuine orders.

## 9. Final Data Cleaning Summary

The following table summarises the dataset before and after cleaning.

| Description | Row Count |
|---|---:|
| Original raw orders | 340,249 |
| Duplicate excess rows removed | 3,702 |
| Test-order rows remaining after deduplication | 900 |
| Final cleaned orders | 335,647 |
| Final delivered orders | 316,981 |

### Validation

The cleaned dataset was checked for duplicate order IDs and test records.

- All 335,647 cleaned records had unique order IDs.
- No test orders remained in the cleaned dataset.
- The final cleaned dataset contained 335,647 genuine orders.
- The delivered-order dataset contained 316,981 delivered orders.

These checks helped ensure that subsequent business analysis was performed using cleaned and validated order records.










