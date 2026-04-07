-- Funnel summary
SELECT
    COUNT(*) AS total_candidates,
    SUM(CASE WHEN called_status IS NOT NULL AND TRIM(called_status) <> '' THEN 1 ELSE 0 END) AS contacted_candidates,
    SUM(CASE WHEN interview_scheduled_at IS NOT NULL AND TRIM(interview_scheduled_at) <> '' THEN 1 ELSE 0 END) AS interviews_scheduled,
    SUM(CASE WHEN LOWER(COALESCE(interview_completed,'')) = 'yes' THEN 1 ELSE 0 END) AS interviews_completed,
    SUM(CASE WHEN LOWER(COALESCE(offer_sent,'')) = 'yes' THEN 1 ELSE 0 END) AS offers_sent,
    SUM(CASE WHEN LOWER(COALESCE(offer_accepted,'')) = 'yes' THEN 1 ELSE 0 END) AS offers_accepted
FROM candidate_pipeline_snapshot;

-- Candidates by cohort
SELECT cohort, COUNT(*) AS candidates
FROM candidate_pipeline_snapshot
GROUP BY cohort
ORDER BY cohort;

-- Candidates needing attention
SELECT source_row, cohort, called_status, interview_completed, offer_sent, offer_accepted
FROM candidate_pipeline_snapshot
WHERE COALESCE(offer_sent, '') = ''
   OR COALESCE(interview_completed, '') = ''
ORDER BY source_row;
