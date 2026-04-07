from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd


RAW_COLUMNS = [
    "Name",
    "Cohort",
    "Phone number",
    "Email",
    "Called?",
    "Notes",
    "Interview Scheduled (Date / Time)",
    "Email confirmation sent?",
    "Interview Completed?",
    "Interview Notes",
    "Offer Sent?",
    "Offer Accepted?",
    "License Learning Sent?",
    "License Completed?",
    "Small Group Tour Status",
]


def canonicalize_column_name(value: object) -> str:
    text = "" if value is None else str(value)
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


RENAME_MAP = {
    canonicalize_column_name("Name"): "name",
    canonicalize_column_name("Cohort"): "cohort",
    canonicalize_column_name("Phone number"): "phone_number",
    canonicalize_column_name("Email"): "email",
    canonicalize_column_name("Called?"): "called_status",
    canonicalize_column_name("Notes"): "notes",
    canonicalize_column_name("Interview Scheduled (Date / Time)"): "interview_scheduled_at",
    canonicalize_column_name("Email confirmation sent?"): "email_confirmation_sent",
    canonicalize_column_name("Interview Completed?"): "interview_completed",
    canonicalize_column_name("Interview Notes"): "interview_notes",
    canonicalize_column_name("Offer Sent?"): "offer_sent",
    canonicalize_column_name("Offer Accepted?"): "offer_accepted",
    canonicalize_column_name("License Learning Sent?"): "license_learning_sent",
    canonicalize_column_name("License Completed?"): "license_completed",
    canonicalize_column_name("Small Group Tour Status"): "small_group_tour_status",
}

PUBLIC_DROP_COLUMNS = {"name", "phone_number", "email", "notes", "interview_notes"}


def normalize_text(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    return None if text == "" or text.lower() in {"nan", "nat", "none"} else text


def normalize_yes_no(value):
    text = normalize_text(value)
    if text is None:
        return None
    lower = text.lower()
    if lower in {"yes", "y", "true", "1"}:
        return "Yes"
    if lower in {"no", "n", "false", "0"}:
        return "No"
    if lower in {"unsure", "unknown"}:
        return "Unsure"
    return text


def normalize_small_group_status(value):
    text = normalize_text(value)
    if text is None:
        return None
    normalized = text.lower().replace("-", " ").replace("_", " ")
    normalized = re.sub(r"\s+", " ", normalized).strip()
    mapping = {
        "emailed": "Emailed",
        "accepted invite": "Accepted invite",
        "attended tour": "Attended tour",
        "missed tour email sent": "Missed tour - email sent",
        "rescheduled": "Rescheduled",
    }
    return mapping.get(normalized, text)


def mask_email(value):
    text = normalize_text(value)
    if not text or "@" not in text:
        return None
    local, domain = text.split("@", 1)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
    return f"user_{digest}@{domain}"


def mask_phone(value):
    text = normalize_text(value)
    if not text:
        return None
    digits = "".join(ch for ch in text if ch.isdigit())
    if len(digits) < 4:
        return None
    return f"***-***-{digits[-4:]}"


def load_sheet(workbook_path: Path) -> pd.DataFrame:
    df = pd.read_excel(
        workbook_path,
        sheet_name=0,
        header=1,
        usecols="A:O",
        engine="openpyxl",
    )

    # Normalize Excel headers so line breaks and spacing do not break column mapping.
    renamed = {}
    for original in df.columns:
        cleaned = canonicalize_column_name(original)
        if cleaned in RENAME_MAP:
            renamed[original] = RENAME_MAP[cleaned]
    df = df.rename(columns=renamed)

    if "name" not in df.columns:
        raise KeyError(f"Could not find a name column. Headers found: {list(df.columns)}")
    if "cohort" not in df.columns:
        df["cohort"] = None

    df = df[df["name"].notna()].copy()
    df["name"] = df["name"].map(normalize_text)
    df = df[df["name"].notna() & (df["name"] != "")].copy()

    df.insert(0, "source_row", range(3, 3 + len(df)))
    df.insert(1, "load_date", pd.Timestamp.now(tz="UTC").date().isoformat())

    text_columns = ["phone_number", "email", "called_status", "notes", "interview_notes"]
    for col in text_columns:
        if col not in df.columns:
            df[col] = None
        df[col] = df[col].map(normalize_text)

    yes_no_columns = [
        "email_confirmation_sent",
        "interview_completed",
        "offer_sent",
        "offer_accepted",
        "license_learning_sent",
        "license_completed",
    ]
    for col in yes_no_columns:
        if col not in df.columns:
            df[col] = None
        df[col] = df[col].map(normalize_yes_no)

    if "small_group_tour_status" not in df.columns:
        df["small_group_tour_status"] = None
    df["small_group_tour_status"] = df["small_group_tour_status"].map(normalize_small_group_status)

    df["cohort"] = pd.to_numeric(df["cohort"], errors="coerce").astype("Int64")

    if "interview_scheduled_at" not in df.columns:
        df["interview_scheduled_at"] = None
    df["interview_scheduled_at"] = pd.to_datetime(df["interview_scheduled_at"], errors="coerce").dt.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    return df


def write_sqlite(df: pd.DataFrame, db_path: Path, schema_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    db_columns = [
        "source_row",
        "load_date",
        "cohort",
        "called_status",
        "interview_scheduled_at",
        "email_confirmation_sent",
        "interview_completed",
        "offer_sent",
        "offer_accepted",
        "license_learning_sent",
        "license_completed",
        "small_group_tour_status",
        "interview_notes",
        "notes",
    ]

    db_df = df.copy()
    for col in db_columns:
        if col not in db_df.columns:
            db_df[col] = None
    db_df = db_df[db_columns]

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        db_df.to_sql("candidate_pipeline_snapshot", conn, if_exists="append", index=False)
        conn.commit()


def build_public_export(df: pd.DataFrame, out_path: Path) -> pd.DataFrame:
    public_df = df.drop(columns=[c for c in PUBLIC_DROP_COLUMNS if c in df.columns]).copy()
    if "email" in public_df.columns:
        public_df["email"] = public_df["email"].map(mask_email)
    if "phone_number" in public_df.columns:
        public_df["phone_number"] = public_df["phone_number"].map(mask_phone)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    public_df.to_csv(out_path, index=False)
    return public_df


def write_private_export(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)


def make_metrics(df: pd.DataFrame) -> dict:
    def count_not_null(series: pd.Series) -> int:
        return int(series.notna().sum())

    return {
        "total_candidates": int(len(df)),
        "contacted_candidates": count_not_null(df["called_status"]),
        "interviews_scheduled": count_not_null(df["interview_scheduled_at"]),
        "interviews_completed": int((df["interview_completed"] == "Yes").sum()),
        "offers_sent": int((df["offer_sent"] == "Yes").sum()),
        "offers_accepted": int((df["offer_accepted"] == "Yes").sum()),
        "license_learning_sent": int((df["license_learning_sent"] == "Yes").sum()),
        "license_completed": int((df["license_completed"] == "Yes").sum()),
        "tour_emails_sent": int((df["small_group_tour_status"] == "Emailed").sum()),
    }


def write_report(metrics: dict, report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Recruiting pipeline snapshot", "", "| Metric | Count |", "|---|---:|"]
    for key, value in metrics.items():
        label = key.replace("_", " ").title()
        lines.append(f"| {label} | {value} |")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a recruiting pipeline analysis project.")
    parser.add_argument("workbook", type=Path, help="Path to the Excel workbook")
    parser.add_argument("--db", type=Path, default=Path("data/recruiting_pipeline.db"), help="SQLite database path")
    parser.add_argument("--private-csv", type=Path, default=Path("data/processed/recruiting_candidates_clean.csv"))
    parser.add_argument("--public-csv", type=Path, default=Path("data/public/recruiting_candidates_public.csv"))
    parser.add_argument("--report", type=Path, default=Path("reports/summary.md"))
    parser.add_argument("--schema", type=Path, default=Path("sql/schema.sql"))
    args = parser.parse_args()

    if not args.workbook.exists():
        raise FileNotFoundError(f"Workbook not found: {args.workbook}")

    df = load_sheet(args.workbook)
    write_private_export(df, args.private_csv)
    public_df = build_public_export(df, args.public_csv)
    write_sqlite(df, args.db, args.schema)

    metrics = make_metrics(df)
    metrics["public_rows"] = int(len(public_df))
    write_report(metrics, args.report)

    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
