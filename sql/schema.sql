PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS candidate_pipeline_snapshot (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_row INTEGER,
    load_date TEXT NOT NULL,
    cohort INTEGER,
    called_status TEXT,
    interview_scheduled_at TEXT,
    email_confirmation_sent TEXT,
    interview_completed TEXT,
    offer_sent TEXT,
    offer_accepted TEXT,
    license_learning_sent TEXT,
    license_completed TEXT,
    small_group_tour_status TEXT,
    interview_notes TEXT,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_candidate_pipeline_snapshot_cohort
    ON candidate_pipeline_snapshot (cohort);

CREATE INDEX IF NOT EXISTS idx_candidate_pipeline_snapshot_load_date
    ON candidate_pipeline_snapshot (load_date);

CREATE VIEW IF NOT EXISTS v_pipeline_summary AS
SELECT
    COUNT(*) AS total_candidates,
    SUM(CASE WHEN called_status IS NOT NULL AND TRIM(called_status) <> '' THEN 1 ELSE 0 END) AS contacted_candidates,
    SUM(CASE WHEN interview_scheduled_at IS NOT NULL AND TRIM(interview_scheduled_at) <> '' THEN 1 ELSE 0 END) AS interviews_scheduled,
    SUM(CASE WHEN LOWER(COALESCE(interview_completed,'')) = 'yes' THEN 1 ELSE 0 END) AS interviews_completed,
    SUM(CASE WHEN LOWER(COALESCE(offer_sent,'')) = 'yes' THEN 1 ELSE 0 END) AS offers_sent,
    SUM(CASE WHEN LOWER(COALESCE(offer_accepted,'')) = 'yes' THEN 1 ELSE 0 END) AS offers_accepted,
    SUM(CASE WHEN LOWER(COALESCE(license_learning_sent,'')) = 'yes' THEN 1 ELSE 0 END) AS license_learning_sent,
    SUM(CASE WHEN LOWER(COALESCE(license_completed,'')) = 'yes' THEN 1 ELSE 0 END) AS license_completed,
    SUM(CASE WHEN LOWER(COALESCE(small_group_tour_status,'')) = 'emailed' THEN 1 ELSE 0 END) AS tour_emails_sent
FROM candidate_pipeline_snapshot;
