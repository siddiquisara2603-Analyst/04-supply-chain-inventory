# Supply Chain & Inventory Data Engineering

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas) ![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20starter-F2C811?logo=powerbi)

An independently runnable portfolio demonstration aligned with Sara Siddiqui's data analytics project topics.

## Analysis preview

![Analysis generated from the synthetic data](assets/analysis_preview.png)

## Business objective

SKU-warehouse daily balance reconciliation, latest stock valuation, supplier receipt lead time, realized period turnover = period COGS / mean daily inventory value.

## Data and methodology

- Inputs: `data/stock.csv` and `data/products.csv` (deterministically generated synthetic data).
- Data dictionary (source columns): snapshot_id, sku_id, snapshot_date, warehouse, on_hand, units_sold, units_received, lead_days; sku_id, supplier, unit_cost.
- Validate identifiers, dates, foreign keys and domain rules; quarantine invalid rows without modifying raw files.
- Perform a many-to-one dimension join, calculate domain metrics with pandas, load raw and validated data into SQLite, and reconcile key SQL calculations.
- Export reports, quality audit, and a standalone interactive HTML dashboard with a **warehouse** slicer.
- Two intentional bad input records demonstrate quarantine and reconciliation.

## Quick start

Python 3.12 recommended. From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
```

Open **outputs/dashboard.html** in a browser (no server or internet required). Select a filter and report, then export its CSV. The bundled dashboard is a generated snapshot; rerun the pipeline after editing inputs. To regenerate all synthetic data, remove both source CSVs and run again. The SQL database is created under outputs; run the views in SQLite or use the already exported SQL summary.

## Repository layout

```
data/              Synthetic fact and lookup CSVs
project.py         Domain generator, validation and analytics
common.py          Auditing, database load, dashboard generation
run.py             End-to-end execution
sql/analysis.sql   KPI and analytical SQL views
tests/             Automated reconciliation and filter checks
outputs/           Results, quality audit and offline dashboard
powerbi/           CSV import guide and DAX measures
.github/workflows/ Continuous integration workflow
```

## Interpretation and limitations

No annualization; snapshot sales and receipts are daily flows; lead_days applies only to receipts. No forecast or real purchase-order system.

All figures are simulated, not employer or client data. This demonstration is newly built from the earlier practice-lab concept; it is not evidence of production deployment. Please review, run and understand the work before presenting it in an interview.

## Author / portfolio

Prepared for Sara Siddiqui · Chicago, IL · [GitHub profile](https://github.com/siddiquisara2603-Analyst).
