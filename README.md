# Recruiting Pipeline Analytics

A small business analytics / data engineering project built from a real recruiting tracker for a life insurance office. The workbook tracks candidate status across the hiring funnel, including outreach, interview scheduling, interview completion, offers, and licensing steps.

## What this project does

- Extracts data from the Excel recruiting tracker
- Cleans and standardizes candidate status fields with pandas
- Loads the data into a SQLite database
- Exports a private cleaned CSV for local use
- Exports a public anonymized CSV for GitHub-safe sharing
- Generates a simple KPI report for funnel visibility

## Why this is useful for business analyst and data engineering roles

- Shows process analysis and workflow thinking
- Demonstrates data cleaning and transformation
- Uses SQL for storage and reporting
- Keeps raw personal data private and produces an anonymized public dataset

## File structure

```text
recruiting_pipeline_project/
├── src/
│   ├── pipeline.py
│   └── analyze.py
├── sql/
│   └── schema.sql
├── reports/
│   └── summary.md
├── data/
│   ├── raw/
│   ├── processed/
│   └── public/
└── requirements.txt
```

## How to run

```bash
pip install -r requirements.txt
python src/pipeline.py "/path/to/Intern Interview Tracking.xlsx"
python src/analyze.py
```

## Notes

- Do not upload the raw workbook to a public GitHub repo.
- Keep the private CSV and SQLite database local.
- Use the anonymized public export and summary report for your portfolio.

## Suggested resume bullet

- Built a recruiting pipeline analytics project in Python and SQL to clean an Excel-based candidate tracker, standardize funnel stages, and generate summary metrics for outreach, interviews, offers, and onboarding readiness.
