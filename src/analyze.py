from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import pandas as pd


SUMMARY_SQL = """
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
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze the recruiting pipeline SQLite database.")
    parser.add_argument("--db", type=Path, default=Path("data/recruiting_pipeline.db"))
    parser.add_argument("--out", type=Path, default=Path("reports/analysis.csv"))
    args = parser.parse_args()

    with sqlite3.connect(args.db) as conn:
        summary = pd.read_sql_query(SUMMARY_SQL, conn)
        by_cohort = pd.read_sql_query(
            """
            SELECT COALESCE(CAST(cohort AS TEXT), 'Unknown') AS cohort,
                   COUNT(*) AS candidates
            FROM candidate_pipeline_snapshot
            GROUP BY COALESCE(CAST(cohort AS TEXT), 'Unknown')
            ORDER BY cohort;
            """,
            conn,
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.out, index=False)
    by_cohort.to_csv(args.out.with_name("analysis_by_cohort.csv"), index=False)

    print(summary.to_string(index=False))
    print("\nBy cohort:")
    print(by_cohort.to_string(index=False))


if __name__ == "__main__":
    main()
