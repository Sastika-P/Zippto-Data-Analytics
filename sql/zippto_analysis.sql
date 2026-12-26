/*
====================================================
PROJECT: ZIPPTO DATA ANALYTICS
DATABASE: zippto_analytics
TOOLS: MySQL, Python, VS Code

BUSINESS ANALYSIS:
1. Delivered Orders
2. Net GMV by City
3. Night Order Share
4. Average Order Value
5. On-Time Delivery
6. Contribution Margin
7. City-wise Night Contribution Margin
8. Night Repeat Rate
9. Refund Rate
10. Duplicate Order IDs
11. UTC Timestamp Identification
12. Free Delivery Experiment Analysis

KEY DEFINITIONS:
- Night orders: 00:00 to 04:00 IST.
- Launch date: 28 September 2026.
- On-time delivery: Delivered minutes <= Promised minutes.
- Packaging cost: ₹7 per order.
-- Commission rate: 22%.
-- Night store operating cost: ₹2,300 per store.
-- Night-enabled stores: 16 total, 4 per city.
-- Night operating period: 56 nights.
====================================================
*/

-- Business Question 1:
-- Count the total number of delivered orders after data cleaning.

SELECT
    COUNT(*) AS total_delivered_orders
FROM delivered_orders;

-- Business Question 2:
-- Calculate Net GMV by city since launch.
-- Match refunds to their original delivered orders.
-- Rank cities from highest to lowest Net GMV.

WITH delivered AS (
    SELECT
        city,
        SUM(gmv) AS total_gmv
    FROM delivered_orders
    WHERE created_at >= '2026-09-28 00:00:00'
    GROUP BY city
),

refunds AS (
    SELECT
        d.city,
        SUM(ABS(r.gmv)) AS refunded_gmv
    FROM refunded_orders r
    JOIN delivered_orders d
        ON d.order_id = LEFT(r.order_id, LENGTH(r.order_id) - 2)
    WHERE d.created_at >= '2026-09-28 00:00:00'
    GROUP BY d.city
)

SELECT
    d.city,
    ROUND(d.total_gmv, 2) AS total_gmv,
    ROUND(COALESCE(r.refunded_gmv, 0), 2) AS refunded_gmv,
    ROUND(
        d.total_gmv - COALESCE(r.refunded_gmv, 0),
        2
    ) AS net_gmv
FROM delivered d
LEFT JOIN refunds r
    ON d.city = r.city
ORDER BY net_gmv DESC;



-- Business Question 3:
-- Calculate the percentage of night orders since launch.
-- Night orders are placed between 00:00 and 04:00 IST.
-- All other orders are classified as day orders.

SELECT
    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN TIME(created_at) >= '00:00:00'
             AND TIME(created_at) < '04:00:00'
            THEN 1
            ELSE 0
        END
    ) AS night_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN TIME(created_at) >= '00:00:00'
                 AND TIME(created_at) < '04:00:00'
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_percentage

FROM delivered_orders

WHERE created_at >= '2026-09-28 00:00:00';



-- Business Question 4:
-- Calculate the average order value for night and day orders.
-- Night: 00:00 to 04:00 IST.
-- AOV = Total GMV / Number of orders.

SELECT
    CASE
        WHEN TIME(created_at) >= '00:00:00'
         AND TIME(created_at) < '04:00:00'
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,

    COUNT(*) AS total_orders,

    ROUND(AVG(gmv), 2) AS average_order_value

FROM delivered_orders

WHERE created_at >= '2026-09-28 00:00:00'

GROUP BY hour_band

ORDER BY hour_band;


-- Business Question 5:
-- Calculate the on-time delivery percentage for day and night orders.
-- An order is on time if delivered_minutes <= promised_minutes.

SELECT
    CASE
        WHEN TIME(created_at) >= '00:00:00'
         AND TIME(created_at) < '04:00:00'
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,

    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1
            ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage

FROM delivered_orders

WHERE created_at >= '2026-09-28 00:00:00'

GROUP BY hour_band

ORDER BY hour_band;




-- Business Question 6:
-- Calculate contribution margin per order for day and night orders.
--
-- Net revenue = 22% of (GMV - discount) + delivery fee.
-- Deduct rider cost and packaging cost (₹7 per order).
-- Night orders also include allocated store operating costs.

SELECT
    CASE
        WHEN HOUR(d.created_at) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,

    COUNT(*) AS total_orders,

    ROUND(
        AVG(
            (0.22 * (d.gmv - d.discount) + d.delivery_fee)
            - r.rider_cost_per_order
            - 7
            - CASE
                WHEN HOUR(d.created_at) < 4
                THEN (2300 * 16 * 56) / 29343
                ELSE 0
              END
        ),
        2
    ) AS contribution_margin_per_order

FROM delivered_orders d

JOIN rider_hourly_cost r
    ON HOUR(d.created_at) = r.hour

WHERE d.created_at >= '2026-09-28 00:00:00'

GROUP BY hour_band

ORDER BY hour_band;



-- Business Question 7:
-- Calculate night contribution margin separately for each city.
-- Each city has 4 night-enabled stores.
-- Include fixed store costs, including store-nights with zero orders.

SELECT
    d.city,

    COUNT(*) AS night_orders,

    ROUND(
        AVG(
            (0.22 * (d.gmv - d.discount) + d.delivery_fee)
            - r.rider_cost_per_order
            - 7
        )
        - (2300 * 4 * 56) / COUNT(*),
        2
    ) AS contribution_margin_per_order

FROM delivered_orders d

JOIN rider_hourly_cost r
    ON HOUR(d.created_at) = r.hour

WHERE d.created_at >= '2026-09-28 00:00:00'
  AND HOUR(d.created_at) < 4

GROUP BY d.city

ORDER BY contribution_margin_per_order ASC;


-- Business Question 8:
-- Calculate the percentage of night customers
-- who placed two or more night orders since launch.

SELECT
    COUNT(*) AS total_night_customers,

    SUM(
        CASE
            WHEN night_order_count >= 2
            THEN 1
            ELSE 0
        END
    ) AS repeat_night_customers,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN night_order_count >= 2
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_repeat_rate_percentage

FROM (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count

    FROM delivered_orders

    WHERE created_at >= '2026-09-28 00:00:00'
      AND HOUR(created_at) < 4

    GROUP BY customer_id

) AS customer_night_orders;


-- Business Question 9:
-- Calculate refund rate for day and night orders since launch.
-- Refund rate = Refunded GMV / Delivered GMV * 100.
-- Refunds are classified using their original order timestamps.

WITH delivered AS (
    SELECT
        CASE WHEN HOUR(created_at) < 4
             THEN 'Night' ELSE 'Day' END AS hour_band,
        SUM(gmv) AS total_gmv
    FROM delivered_orders
    WHERE created_at >= '2026-09-28 00:00:00'
    GROUP BY hour_band
),
refunds AS (
    SELECT
        CASE WHEN HOUR(d.created_at) < 4
             THEN 'Night' ELSE 'Day' END AS hour_band,
        SUM(ABS(r.gmv)) AS refunded_gmv
    FROM refunded_orders r
    JOIN delivered_orders d
        ON d.order_id = LEFT(r.order_id, LENGTH(r.order_id) - 2)
    WHERE d.created_at >= '2026-09-28 00:00:00'
    GROUP BY hour_band
)
SELECT
    d.hour_band,
    ROUND(d.total_gmv, 2) AS delivered_gmv,
    ROUND(r.refunded_gmv, 2) AS refunded_gmv,
    ROUND(100.0 * r.refunded_gmv / d.total_gmv, 2)
        AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r ON d.hour_band = r.hour_band
ORDER BY d.hour_band;

-- Business Question 10:
-- Count duplicate order IDs in the original raw orders dataset.

SELECT
    COUNT(*) AS total_raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_excess_rows
FROM raw_orders_q10;

-- Business Question 11:
-- Inspect raw order timestamps to identify UTC records.

SELECT
    source_system,
    COUNT(*) AS total_rows,
    MIN(created_at) AS earliest_timestamp,
    MAX(created_at) AS latest_timestamp
FROM raw_orders_q10
GROUP BY source_system;

-- Business Question 11:
-- Count raw rows containing UTC timestamps.
-- UTC timestamps are identified by the Z suffix.

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM raw_orders_q10
WHERE source_system = 'legacy_pos'
  AND created_at LIKE '%Z';
  
  
  -- Business Question 12:
-- Check for duplicate customer assignments.

SELECT
    COUNT(*) AS total_assignment_rows,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(*) - COUNT(DISTINCT customer_id) AS duplicate_assignments
FROM experiment_assignment;


 -- Business Question 12:
-- Compare night orders per assigned user
-- between free_delivery and control groups.
-- Include customers with zero night orders.

SELECT
    e.experiment_group,
    COUNT(DISTINCT e.customer_id) AS assigned_users,
    COUNT(d.order_id) AS total_night_orders,
    ROUND(
        COUNT(d.order_id) * 1.0 /
        COUNT(DISTINCT e.customer_id),
        4
    ) AS night_orders_per_user

FROM experiment_assignment e

LEFT JOIN delivered_orders d
    ON e.customer_id = d.customer_id
    AND d.created_at >= '2026-09-28 00:00:00'
    AND HOUR(d.created_at) < 4

GROUP BY e.experiment_group

ORDER BY e.experiment_group;

 
-- Business Question 12:
-- Calculate percentage lift in night orders per assigned user.
-- Compare free_delivery against control.

WITH experiment_results AS (
    SELECT
        e.experiment_group,
        COUNT(d.order_id) * 1.0 /
        COUNT(DISTINCT e.customer_id) AS orders_per_user
    FROM experiment_assignment e
    LEFT JOIN delivered_orders d
        ON e.customer_id = d.customer_id
        AND d.created_at >= '2026-09-28 00:00:00'
        AND HOUR(d.created_at) < 4
    GROUP BY e.experiment_group
)

SELECT
    ROUND(
        100.0 *
        (
            MAX(CASE WHEN experiment_group = 'free_delivery'
                     THEN orders_per_user END)
            -
            MAX(CASE WHEN experiment_group = 'control'
                     THEN orders_per_user END)
        )
        /
        MAX(CASE WHEN experiment_group = 'control'
                 THEN orders_per_user END),
        2
    ) AS percentage_lift
FROM experiment_results;

SELECT
    e.customer_id,
    e.experiment_group,
    COUNT(d.order_id) AS night_orders,
    CASE
        WHEN COUNT(d.order_id) > 0 THEN 1
        ELSE 0
    END AS converted
FROM experiment_assignment e
LEFT JOIN delivered_orders d
    ON e.customer_id = d.customer_id
    AND d.created_at >= '2026-09-28 00:00:00'
    AND HOUR(d.created_at) < 4
GROUP BY
    e.customer_id,
    e.experiment_group
ORDER BY
    e.customer_id;
    


