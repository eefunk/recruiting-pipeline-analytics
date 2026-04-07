
---

## 🔄 Pipeline Workflow

1. Ingest Excel recruiting tracker  
2. Clean and normalize messy data  
3. Standardize recruiting stages (contact → interview → offer → onboarding)  
4. Load structured data into SQLite database  
5. Generate aggregated metrics and analysis  
6. Export anonymized dataset for safe sharing  

---

## 📉 Example Analysis

The project calculates funnel metrics such as:

- Candidate conversion rates  
- Interview completion rates  
- Offer acceptance rates  
- Onboarding progression  

See:
- `reports/analysis.csv` for aggregated results  
- `reports/summary.md` for pipeline metrics  

---

## 🔐 Data Privacy

This project uses real-world data, but:

- Personal identifiers (names, emails, phone numbers) are excluded  
- Raw data files are not included in this repository  
- Only anonymized outputs are shared  

---

## 🎯 What I Learned

- How to transform unstructured operational data into a structured dataset  
- How to build a lightweight ETL pipeline using Python and SQL  
- How to analyze business processes using data  
- How to identify bottlenecks in real-world systems  

---

## 📌 Future Improvements

- Add SQL-based analytical queries  
- Build an interactive dashboard (Tableau or Power BI)  
- Track time-to-hire and retention metrics  
- Improve data completeness (cohort tracking, timestamps)  

---

## 💡 Author

Independent Business Analyst / Data Enthusiast  
Focused on business analytics, data engineering, and process optimization
## 🗃️ SQL Analysis

The project includes reusable SQL queries for:
- overall pipeline counts
- funnel conversion rates
- cohort breakdowns
- stage completion analysis
- bottleneck identification