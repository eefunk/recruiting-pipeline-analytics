import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

conn = sqlite3.connect("data/recruiting_pipeline.db")

df = pd.read_sql_query("SELECT * FROM candidate_pipeline_snapshot", conn)

metrics = {
    "Total": len(df),
    "Contacted": df["called_status"].notna().sum(),
    "Interviews Completed": (df["interview_completed"] == "Yes").sum(),
    "Offers Sent": (df["offer_sent"] == "Yes").sum(),
    "Offers Accepted": (df["offer_accepted"] == "Yes").sum(),
}

# Funnel Chart
plt.figure()
plt.bar(metrics.keys(), metrics.values())
plt.title("Recruiting Funnel")
plt.ylabel("Candidates")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("reports/funnel.png")

# Cohort Breakdown
cohort_counts = df["cohort"].fillna("Unknown").value_counts()

plt.figure()
cohort_counts.plot(kind="bar")
plt.title("Candidates by Cohort")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("reports/cohort.png")

print("Charts saved to reports/")