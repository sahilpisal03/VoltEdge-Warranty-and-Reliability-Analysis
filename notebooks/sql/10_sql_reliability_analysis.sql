-- sqlite

-- Kaplan-Meier survival analysis in SQLite
-- Common comparison horizon: 720 days
-- Administrative observation cutoff: 31 December 2026

WITH RECURSIVE

unit_time AS (
    SELECT
        u.unit_id,
        u.family,

        MIN(
            720.0,
            MAX(
                0.0,
                julianday('2026-12-31')
                - julianday(date(u.installation_date))
            )
        ) AS followup_days,

        f.failure_age_days

    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
),

survival_data AS (
    SELECT
        unit_id,
        family,

        CASE
            WHEN failure_age_days IS NOT NULL
                 AND failure_age_days <= followup_days
            THEN failure_age_days
            ELSE followup_days
        END AS duration_days,

        CASE
            WHEN failure_age_days IS NOT NULL
                 AND failure_age_days <= followup_days
            THEN 1
            ELSE 0
        END AS event_observed

    FROM unit_time
),

scope_data AS (
    SELECT family AS group_name, duration_days, event_observed
    FROM survival_data

    UNION ALL

    SELECT 'Overall', duration_days, event_observed
    FROM survival_data
),

duration_counts AS (
    SELECT
        group_name,
        duration_days,
        COUNT(*) AS units_at_duration
    FROM scope_data
    GROUP BY group_name, duration_days
),

risk_counts AS (
    SELECT
        group_name,
        duration_days,
        SUM(units_at_duration) OVER (
            PARTITION BY group_name
            ORDER BY duration_days DESC
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS at_risk
    FROM duration_counts
),

event_times AS (
    SELECT
        group_name,
        duration_days AS event_day,
        COUNT(*) AS failures
    FROM scope_data
    WHERE event_observed = 1
    GROUP BY group_name, duration_days
),

ranked_events AS (
    SELECT
        e.group_name,
        e.event_day,
        e.failures,
        r.at_risk,

        ROW_NUMBER() OVER (
            PARTITION BY e.group_name
            ORDER BY e.event_day
        ) AS event_number

    FROM event_times e
    JOIN risk_counts r
        ON e.group_name = r.group_name
       AND e.event_day = r.duration_days
),

km AS (
    SELECT
        group_name,
        event_number,
        event_day,

        1.0 - 1.0 * failures / at_risk
            AS survival_probability

    FROM ranked_events
    WHERE event_number = 1

    UNION ALL

    SELECT
        r.group_name,
        r.event_number,
        r.event_day,

        km.survival_probability *
        (1.0 - 1.0 * r.failures / r.at_risk)

    FROM km
    JOIN ranked_events r
        ON r.group_name = km.group_name
       AND r.event_number = km.event_number + 1
),

checkpoints(day) AS (
    VALUES (90), (180), (365), (540), (720)
),

groups AS (
    SELECT DISTINCT group_name
    FROM scope_data
)

SELECT
    g.group_name,
    c.day AS observation_day,

    ROUND(
        COALESCE(
            (
                SELECT k.survival_probability
                FROM km k
                WHERE k.group_name = g.group_name
                  AND k.event_day <= c.day
                ORDER BY k.event_day DESC
                LIMIT 1
            ),
            1.0
        ) * 100,
        4
    ) AS survival_percentage,

    (
        SELECT COUNT(*)
        FROM scope_data s
        WHERE s.group_name = g.group_name
          AND s.duration_days >= c.day
    ) AS units_at_risk

FROM groups g
CROSS JOIN checkpoints c

ORDER BY
    CASE g.group_name
        WHEN 'MCB' THEN 1
        WHEN 'MCCB' THEN 2
        ELSE 3
    END,
    c.day;


WITH unit_followup AS (
    SELECT
        u.unit_id,
        u.family,

        MIN(
            720.0,
            MAX(
                0.0,
                julianday('2026-12-31')
                - julianday(date(u.installation_date))
            )
        ) AS available_followup_days,

        f.failure_age_days

    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
),

classified_units AS (
    SELECT
        unit_id,
        family,

        CASE
            WHEN failure_age_days IS NOT NULL
                 AND failure_age_days <= available_followup_days
            THEN 1
            ELSE 0
        END AS event_observed,

        CASE
            WHEN failure_age_days IS NOT NULL
                 AND failure_age_days <= available_followup_days
            THEN failure_age_days
            ELSE available_followup_days
        END AS duration_days

    FROM unit_followup
)

SELECT
    family,
    COUNT(*) AS total_units,

    SUM(event_observed) AS observed_failures,

    SUM(
        CASE WHEN event_observed = 0
        THEN 1 ELSE 0 END
    ) AS censored_units,

    SUM(
        CASE WHEN duration_days >= 720
        THEN 1 ELSE 0 END
    ) AS at_risk_at_day_720,

    ROUND(AVG(duration_days), 2) AS average_followup_days

FROM classified_units
GROUP BY family

UNION ALL

SELECT
    'Overall',
    COUNT(*),
    SUM(event_observed),
    SUM(CASE WHEN event_observed = 0 THEN 1 ELSE 0 END),
    SUM(CASE WHEN duration_days >= 720 THEN 1 ELSE 0 END),
    ROUND(AVG(duration_days), 2)

FROM classified_units;

-- VoltEdge: Final SQL KPI Summary

WITH unit_followup AS (
    SELECT
        u.unit_id,
        CASE
            WHEN f.failure_age_days IS NOT NULL
                 AND f.failure_age_days <= MIN(
                     720.0,
                     MAX(
                         0.0,
                         julianday('2026-12-31')
                         - julianday(date(u.installation_date))
                     )
                 )
            THEN 1
            ELSE 0
        END AS observed_failure_720

    FROM unit_registry u
    LEFT JOIN failure_events f
        ON u.unit_id = f.unit_id
)

SELECT
    (SELECT COUNT(*) FROM product_master)
        AS total_products,

    (SELECT COUNT(*) FROM unit_registry)
        AS total_units,

    (SELECT COUNT(*) FROM failure_events)
        AS total_failure_events,

    (SELECT SUM(observed_failure_720)
     FROM unit_followup)
        AS failures_within_720_days,

    (SELECT COUNT(*) FROM warranty_claims)
        AS total_claims,

    (SELECT COUNT(*)
     FROM warranty_claims
     WHERE claim_status = 'Approved')
        AS approved_claims,

    (SELECT COUNT(*)
     FROM warranty_claims
     WHERE claim_status = 'Rejected')
        AS rejected_claims,

    (SELECT COUNT(*)
     FROM failure_events f
     WHERE NOT EXISTS (
         SELECT 1
         FROM warranty_claims c
         WHERE c.unit_id = f.unit_id
     ))
        AS failed_units_without_claim,

    (SELECT ROUND(SUM(warranty_cost), 2)
     FROM warranty_claims)
        AS total_warranty_cost,

    (SELECT ROUND(AVG(resolution_days), 2)
     FROM warranty_claims)
        AS average_resolution_days,

    (SELECT ROUND(
        100.0 * SUM(observed_failure_720) / COUNT(*), 2
     )
     FROM unit_followup)
        AS observed_failure_percentage_720;
