--sqlite

-- Checking the available tables
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;

-- Checking the structure of the tables
PRAGMA table_info(product_master);
PRAGMA table_info(unit_registry);
PRAGMA table_info(failure_events);
PRAGMA table_info(warranty_claims);

-- Verifying record counts using SQL
SELECT 'product_master' AS table_name, COUNT(*) AS total_records
FROM product_master

UNION ALL

SELECT 'sales_transactions', COUNT(*)
FROM sales_transactions

UNION ALL

SELECT 'unit_registry', COUNT(*)
FROM unit_registry

UNION ALL

SELECT 'failure_events', COUNT(*)
FROM failure_events

UNION ALL

SELECT 'warranty_claims', COUNT(*)
FROM warranty_claims

UNION ALL

SELECT 'failure_mode_master', COUNT(*)
FROM failure_mode_master;

-- First Business-level Reconciliation
SELECT
    SUM(quantity_sold) AS total_units_sold,
    (SELECT COUNT(*) FROM unit_registry) AS registered_units,
    SUM(quantity_sold) -
    (SELECT COUNT(*) FROM unit_registry) AS difference
FROM sales_transactions;

-- Produt-level Failure Analysis
WITH product_metrics AS (
    SELECT
        p.product_id,
        p.product_model,
        p.product_family,
        COUNT(DISTINCT u.unit_id) AS total_units,
        COUNT(DISTINCT f.unit_id) AS failed_units,
        ROUND(
            100.0 * COUNT(DISTINCT f.unit_id)
            / NULLIF(COUNT(DISTINCT u.unit_id), 0),
            2
        ) AS failure_percentage
    FROM unit_registry u
    JOIN product_master p
        ON u.product_id = p.product_id
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
    GROUP BY
        p.product_id,
        p.product_model,
        p.product_family
)
SELECT
    product_id,
    product_model,
    product_family,
    total_units,
    failed_units,
    failure_percentage,
    ROUND(100.0 - failure_percentage, 2) AS non_failure_percentage
FROM product_metrics
ORDER BY failure_percentage DESC;

-- MCB and MCCB Comparison
WITH family_metrics AS (
    SELECT
        u.family,
        COUNT(DISTINCT u.unit_id) AS total_units,
        COUNT(DISTINCT f.unit_id) AS failed_units,
        ROUND(
            100.0 * COUNT(DISTINCT f.unit_id)
            / NULLIF(COUNT(DISTINCT u.unit_id), 0),
            2
        ) AS failure_percentage
    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
    GROUP BY
        u.family
)
SELECT
    family,
    total_units,
    failed_units,
    failure_percentage,
    ROUND(100.0 - failure_percentage, 2) AS non_failure_percentage
FROM family_metrics
ORDER BY failure_percentage DESC;

-- Failure Mode Analysis
SELECT
    f.failure_mode,
    fm.component,

    COUNT(f.unit_id) AS failure_count,

    ROUND(
        100.0 * COUNT(f.unit_id) /
        (SELECT COUNT(*) FROM failure_events),
        2
    ) AS failure_percentage

FROM failure_events f

LEFT JOIN failure_mode_master fm
    ON f.failure_mode = fm.failure_mode

GROUP BY
    f.failure_mode,
    fm.component

ORDER BY failure_count DESC;

-- Failure mode and FMEA analysis

SELECT
    fm.failure_mode,
    fm.component,

    COUNT(f.unit_id) AS actual_failures,

    fm.severity,
    fm.occurrence,
    fm.detection,
    fm.RPN,
    fm.RPN_Rank

FROM failure_mode_master fm

LEFT JOIN failure_events f
    ON fm.failure_mode = f.failure_mode

GROUP BY
    fm.failure_mode_id,
    fm.failure_mode,
    fm.component,
    fm.severity,
    fm.occurrence,
    fm.detection,
    fm.RPN,
    fm.RPN_Rank

ORDER BY fm.RPN_Rank, actual_failures DESC;

-- Batch-level reliability analysis

SELECT
    u.batch_id,
    u.product_id,
    u.region,

    COUNT(u.unit_id) AS total_units,

    COUNT(f.unit_id) AS failed_units,

    ROUND(
        100.0 * COUNT(f.unit_id) / COUNT(u.unit_id),
        2
    ) AS failure_percentage,

    MAX(f.batch_risk_multiplier) AS risk_multiplier

FROM unit_registry u

LEFT JOIN failure_events f
    ON u.unit_id = f.unit_id

GROUP BY
    u.batch_id,
    u.product_id,
    u.region

ORDER BY failure_percentage DESC;

-- Regional reliability analysis

SELECT
    u.region,

    COUNT(u.unit_id) AS total_units,

    COUNT(f.unit_id) AS failed_units,

    ROUND(
        100.0 * COUNT(f.unit_id) / COUNT(u.unit_id),
        2
    ) AS failure_percentage

FROM unit_registry u

LEFT JOIN failure_events f
    ON u.unit_id = f.unit_id

GROUP BY u.region

ORDER BY failure_percentage DESC;

-- Regional product-family analysis

SELECT
    u.region,
    u.family,

    COUNT(u.unit_id) AS total_units,

    COUNT(f.unit_id) AS failed_units,

    ROUND(
        100.0 * COUNT(f.unit_id) / COUNT(u.unit_id),
        2
    ) AS failure_percentage

FROM unit_registry u

LEFT JOIN failure_events f
    ON u.unit_id = f.unit_id

GROUP BY
    u.region,
    u.family

ORDER BY
    u.region,
    failure_percentage DESC;

-- Claim Status Distribution

SELECT
    claim_status,
    COUNT(*) AS total_claims,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM warranty_claims),
        2
    ) AS claim_percentage,
    ROUND(SUM(warranty_cost), 2) AS total_warranty_cost,
    ROUND(AVG(warranty_cost), 2) AS average_warranty_cost
FROM warranty_claims
GROUP BY claim_status
ORDER BY total_claims DESC;

-- Claim Rejection Analysis

SELECT
    rejection_reason,
    COUNT(*) AS rejected_claims,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*)
         FROM warranty_claims
         WHERE claim_status = 'Rejected'),
        2
    ) AS rejection_percentage
FROM warranty_claims
WHERE claim_status = 'Rejected'
GROUP BY rejection_reason
ORDER BY rejected_claims DESC;

-- Warranty cost by product

SELECT
    product_id,
    model,
    family,
    COUNT(DISTINCT unit_id) AS claimed_units,
    COUNT(*) AS total_claims,
    SUM(CASE WHEN claim_status = 'Approved'
        THEN 1 ELSE 0 END) AS approved_claims,
    SUM(CASE WHEN claim_status = 'Rejected'
        THEN 1 ELSE 0 END) AS rejected_claims,
    ROUND(SUM(warranty_cost), 2) AS total_warranty_cost,
    ROUND(AVG(resolution_days), 2) AS avg_resolution_days
FROM warranty_claims
GROUP BY product_id, model, family
ORDER BY total_warranty_cost DESC;

-- Failed units with and without warranty claims

SELECT
    CASE
        WHEN c.unit_id IS NOT NULL THEN 'Claim Filed'
        ELSE 'No Claim Filed'
    END AS claim_status,
    COUNT(DISTINCT f.unit_id) AS failed_units
FROM failure_events f
LEFT JOIN warranty_claims c
    ON f.unit_id = c.unit_id
GROUP BY
    CASE
        WHEN c.unit_id IS NOT NULL THEN 'Claim Filed'
        ELSE 'No Claim Filed'
    END;

-- Product-level exposure-adjusted reliability

WITH unit_exposure AS (
    SELECT
        u.unit_id,
        u.product_id,
        u.model,
        u.family,
        f.failure_date,

        CASE
            WHEN f.failure_date IS NOT NULL
                 AND date(f.failure_date) <= date('2026-12-31')
            THEN 1
            ELSE 0
        END AS failure_event,

        CASE
            WHEN f.failure_date IS NOT NULL
                 AND date(f.failure_date) <= date('2026-12-31')
            THEN
                julianday(date(f.failure_date))
                - julianday(date(u.installation_date))
            ELSE
                julianday(
                    MIN(
                        date(u.warranty_end_date),
                        date('2026-12-31')
                    )
                )
                - julianday(date(u.installation_date))
        END AS exposure_days

    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
),

product_reliability AS (
    SELECT
        product_id,
        model,
        family,
        COUNT(*) AS total_units,
        SUM(failure_event) AS failed_units,
        SUM(exposure_days) AS total_exposure_days
    FROM unit_exposure
    GROUP BY product_id, model, family
)

SELECT
    product_id,
    model,
    family,
    total_units,
    failed_units,

    ROUND(
        100.0 * failed_units / total_units,
        2
    ) AS observed_failure_percentage,

    ROUND(total_exposure_days, 0) AS total_exposure_days,

    ROUND(
        total_exposure_days / 365.25,
        2
    ) AS exposure_unit_years,

    ROUND(
        1000.0 * failed_units /
        (total_exposure_days / 365.25),
        2
    ) AS failures_per_1000_unit_years

FROM product_reliability
ORDER BY failures_per_1000_unit_years DESC;

-- Family-level and overall reliability

WITH unit_exposure AS (
    SELECT
        u.unit_id,
        u.family,

        CASE
            WHEN f.failure_date IS NOT NULL
                 AND date(f.failure_date) <= date('2026-12-31')
            THEN 1
            ELSE 0
        END AS failure_event,

        CASE
            WHEN f.failure_date IS NOT NULL
                 AND date(f.failure_date) <= date('2026-12-31')
            THEN
                julianday(date(f.failure_date))
                - julianday(date(u.installation_date))
            ELSE
                julianday(
                    MIN(
                        date(u.warranty_end_date),
                        date('2026-12-31')
                    )
                )
                - julianday(date(u.installation_date))
        END AS exposure_days

    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
),

family_summary AS (
    SELECT
        family,
        COUNT(*) AS total_units,
        SUM(failure_event) AS failed_units,
        SUM(exposure_days) AS total_exposure_days
    FROM unit_exposure
    GROUP BY family
),

final_summary AS (
    SELECT * FROM family_summary

    UNION ALL

    SELECT
        'Overall',
        SUM(total_units),
        SUM(failed_units),
        SUM(total_exposure_days)
    FROM family_summary
)

SELECT
    family,
    total_units,
    failed_units,

    ROUND(
        100.0 * failed_units / total_units,
        2
    ) AS observed_failure_percentage,

    ROUND(total_exposure_days, 0) AS total_exposure_days,

    ROUND(
        total_exposure_days / 365.25,
        2
    ) AS exposure_unit_years,

    ROUND(
        1000.0 * failed_units /
        (total_exposure_days / 365.25),
        2
    ) AS failures_per_1000_unit_years

FROM final_summary
ORDER BY
    CASE family
        WHEN 'MCB' THEN 1
        WHEN 'MCCB' THEN 2
        ELSE 3
    END;
