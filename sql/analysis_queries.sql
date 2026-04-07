-- Recruiting Pipeline Analytics Queries
-- Database table: candidate_pipeline_snapshot

-- 1) Overall pipeline counts
SELECT
    COUNT(*) AS total_candidates,
    SUM(CASE WHEN called_status IS NOT NULL AND TRIM(called_status) <> '' THEN 1 ELSE 0 END) AS contacted_candidates,
    SUM(CASE WHEN interview_scheduled_at IS NOT NULL AND TRIM(interview_scheduled_at) <> '' THEN 1 ELSE 0 END) AS interviews_scheduled,
    SUM(CASE WHEN LOWER(COALESCE(interview_completed, '')) = 'yes' THEN 1 ELSE 0 END) AS interviews_completed,
    SUM(CASE WHEN LOWER(COALESCE(offer_sent, '')) = 'yes' THEN 1 ELSE 0 END) AS offers_sent,
    SUM(CASE WHEN LOWER(COALESCE(offer_accepted, '')) = 'yes' THEN 1 ELSE 0 END) AS offers_accepted,
    SUM(CASE WHEN LOWER(COALESCE(license_learning_sent, '')) = 'yes' THEN 1 ELSE 0 END) AS license_learning_sent,
    SUM(CASE WHEN LOWER(COALESCE(license_completed, '')) = 'yes' THEN 1 ELSE 0 END) AS license_completed,
    SUM(CASE WHEN LOWER(COALESCE(small_group_tour_status, '')) = 'emailed' THEN 1 ELSE 0 END) AS tour_emails_sent
FROM candidate_pipeline_snapshot;


-- 2) Funnel conversion rates
SELECT
    COUNT(*) AS total_candidates,
    ROUND(100.0 * SUM(CASE WHEN called_status IS NOT NULL AND TRIM(called_status) <> '' THEN 1 ELSE 0 END) / COUNT(*), 1) AS contacted_rate,
    ROUND(100.0 * SUM(CASE WHEN interview_scheduled_at IS NOT NULL AND TRIM(interview_scheduled_at) <> '' THEN 1 ELSE 0 END) / COUNT(*), 1) AS interview_scheduled_rate,
    ROUND(100.0 * SUM(CASE WHEN LOWER(COALESCE(interview_completed, '')) = 'yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS interview_completed_rate,
    ROUND(100.0 * SUM(CASE WHEN LOWER(COALESCE(offer_sent, '')) = 'yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS offer_sent_rate,
    ROUND(100.0 * SUM(CASE WHEN LOWER(COALESCE(offer_accepted, '')) = 'yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS offer_accepted_rate
FROM candidate_pipeline_snapshot;


-- 3) Candidate counts by cohort
SELECT
    COALESCE(CAST(cohort AS TEXT), 'Unknown') AS cohort,
    COUNT(*) AS candidates
FROM candidate_pipeline_snapshot
GROUP BY COALESCE(CAST(cohort AS TEXT), 'Unknown')
ORDER BY
    CASE WHEN cohort = 'Unknown' THEN 999 ELSE CAST(cohort AS INTEGER) END;


-- 4) Stage completion by candidate
SELECT
    name,
    cohort,
    called_status,
    interview_scheduled_at,
    interview_completed,
    offer_sent,
    offer_accepted,
    license_learning_sent,
    license_completed,
    small_group_tour_status
FROM candidate_pipeline_snapshot
ORDER BY
    CASE WHEN interview_scheduled_at IS NOT NULL THEN 0 ELSE 1 END,
    name;


-- 5) Bottleneck summary by stage
WITH metrics AS (
    SELECT
        COUNT(*) AS total_candidates,
        SUM(CASE WHEN called_status IS NOT NULL AND TRIM(called_status) <> '' THEN 1 ELSE 0 END) AS contacted_candidates,
        SUM(CASE WHEN interview_scheduled_at IS NOT NULL AND TRIM(interview_scheduled_at) <> '' THEN 1 ELSE 0 END) AS interviews_scheduled,
        SUM(CASE WHEN LOWER(COALESCE(interview_completed, '')) = 'yes' THEN 1 ELSE 0 END) AS interviews_completed,
        SUM(CASE WHEN LOWER(COALESCE(offer_sent, '')) = 'yes' THEN 1 ELSE 0 END) AS offers_sent,
        SUM(CASE WHEN LOWER(COALESCE(offer_accepted, '')) = 'yes' THEN 1 ELSE 0 END) AS offers_accepted,
        SUM(CASE WHEN LOWER(COALESCE(license_learning_sent, '')) = 'yes' THEN 1 ELSE 0 END) AS license_learning_sent,
        SUM(CASE WHEN LOWER(COALESCE(license_completed, '')) = 'yes' THEN 1 ELSE 0 END) AS license_completed
    FROM candidate_pipeline_snapshot
)
SELECT 'Contacted' AS stage, contacted_candidates AS count FROM metrics
UNION ALL
SELECT 'Interview Scheduled', interviews_scheduled FROM metrics
UNION ALL
SELECT 'Interview Completed', interviews_completed FROM metrics
UNION ALL
SELECT 'Offer Sent', offers_sent FROM metrics
UNION ALL
SELECT 'Offer Accepted', offers_accepted FROM metrics
UNION ALL
SELECT 'License Learning Sent', license_learning_sent FROM metrics
UNION ALL
SELECT 'License Completed', license_completed FROM metrics
ORDER BY count DESC;