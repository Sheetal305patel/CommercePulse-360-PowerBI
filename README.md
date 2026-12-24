# CommercePulse 360 — Omnichannel E-Commerce & KPI Intelligence

> End-to-end BI & Analytics project integrating **4 messy data sources** into a **SQLite/MySQL warehouse**, **normalized Star Schema**, **30+ DAX measures**, **Power Query ETL**, and an **interactive executive dashboard** — built with realistic, SQL-reconciled digits (`₹0.00` discrepancy).

---

## Executive Summary (Verified FY 2024–2025 Metrics)
| KPI | Value | Notes |
|---|---|---|
| **Net Sales** | **₹17.43 Cr** (`₹174,250,500.91`) | FY24: ₹7.97 Cr → FY25: ₹9.45 Cr (**+18.51% YoY**) |
| **Gross Profit & Margin** | **₹3.90 Cr** (**22.40%**) | Net Sales − COGS − Delivered Refunds |
| **Non-Cancelled Orders** | **22,965** | AOV: **₹7,588** across **6,500** customers & **75** SKUs |
| **On-Time Delivery SLA** | **73.22%** | Severe outlier: **East × BharatExpress = 36.36%** |
| **Item Return Rate** | **9.65%** | ₹1.78 Cr total refunds (**34%** from Late Delivery) |
| **Discount Rate & ROAS** | **5.79%** \| **15.8×** | ₹1.10 Cr total marketing spend |

---

## Visual Walkthrough

### 1. Executive Overview — Monthly Revenue & Regional Targets
![Executive Overview](assets/page1_executive_overview.png)

### 2. KPI Movement — YoY Price vs. Volume Bridge & Category Margin
![KPI Movement Bridge](assets/page2_kpi_movement_bridge.png)

### 3. Customer Retention & Channel Marketing ROAS
![Customer and Marketing](assets/page3_customer_marketing.png)

### 4. Operations Bottleneck — Carrier SLA Heatmap & Return Reasons
![Operations SLA Heatmap](assets/page4_ops_sla_heatmap.png)

### 5. Real Measured Model Optimization — Flat Table vs. Star Schema
![Model Optimization](assets/star_schema_vs_flat.png)

*(Open [`dashboard/index.html`](dashboard/index.html) in any browser for the **offline interactive dashboard** with live Year/Region/Category/Channel filters and drill-through order rows!)*

---

## What Was Actually Built & Verified

### Data Integration & Cleaning (`scripts/run_etl_and_audit.py` + `power_query/m_scripts.md`)
- Integrated **4 separate source types**: MySQL relational CSVs (`orders`, `order_items`, `customers`, `products`, `channels`), Excel workbook (`Targets_and_Marketing.xlsx` with **25-col wide targets** unpivoted to **120 rows**), **8 quarterly CSV files** combined automatically, and **2 reference lookup CSVs** (region mapping + festive holidays).
- **Data Quality caught & logged** (`docs/dq_audit_report.md`):
  - Removed **60 duplicate order rows** (logged to `DQ_Exceptions_Orders.csv`).
  - Standardized **471 order status**, **104 city**, and **91 state** dirty casing/whitespace values.
  - **Caught a real ₹2.12 L revenue leak:** **24 `" cancelled "` rows** slipped past naive filtering before trimming; normalizing upstream fixed the count from `22,989` → **`22,965`**.
  - Verified **0 unmapped foreign keys** and **₹0.00 discrepancy** between SQLite DW and Star Schema totals.

### Star Schema Optimization (Measured CSV/Schema Footprint)
| Model Design | Measured Size | Total Cells | Reduction vs. Flat |
|---|---|---|---|
| Denormalized Flat Table (47 cols) | `12.99 MB` | `1,820,592` | Baseline |
| Normalized Star Schema (8 tables) | `7.12 MB` | `1,069,607` | **−45.2%** |
| Lean Star Schema (4 unused fact cols dropped) | `5.85 MB` | — | **−55.0%** |

> **Power BI Desktop Step:** Import `data/processed_star_schema/` (or connect directly to MySQL via `sql/01_schema_and_views.sql`), apply `powerbi/commercepulse_theme.json`, paste `dax/measures_library.dax`, disable **Auto Date/Time**, and add your real **Performance Analyzer** load-time screenshot here.

---

## Actionable Business Recommendations (Grounded in the Data)
1. **Reallocate East Region Carrier Volume:** `East × BharatExpress` (`1,818` items) achieves only **36.36% On-Time SLA** vs. **75.88%** for other carriers in East, with a **12.98%** return rate vs. **10.15%**. Shifting 50% of this volume conservatively avoids ~**19 returns** and recovers ~**₹96,085** in direct refund leakage (plus stronger repeat-customer trust).
2. **Protect Margin During Volume Growth:** The YoY bridge proves **+₹1.56 Cr** came from **volume**, while **price/discount mix dragged −₹7.92 L**. Capping stackable discounts during peak Oct–Nov preserves net profit without hurting conversion.
3. **Cut Late-Delivery & Fashion Fit Refunds:** **Late Delivery (34%, ₹60.2 L)** and **Size / Fit Issue (25%, ₹45.0 L)** drive **59%** of total refunds. Fixing carrier SLA + adding clearer size guides attacks the majority of refund leakage.
4. **Target Support for Lagging Regions:** South (**104.5%**) and West (**101.1%**) beat target, while **East (92.8%)** and **North (96.1%)** lag — align regional promos with SLA fixes before increasing ad spend there.

---

## Run Everything Locally in 2 Commands
```bash
python scripts/run_etl_and_audit.py
python scripts/generate_charts.py && python scripts/build_dashboard_html.py
```

## Project Layout
- `dashboard/index.html` — offline interactive BI preview (live filters + drill-through table)
- `sql/commercepulse_dw.db` — ready-to-query SQLite warehouse (+ MySQL scripts & analytical SQL)
- `data/processed_star_schema/` — clean 8-table Star Schema CSVs + `DQ_Exceptions_Orders.csv`
- `power_query/m_scripts.md` — Power Query M transforms & Query Folding checklist
- `dax/measures_library.dax` — 30+ DAX measures organized by folder
- `powerbi/commercepulse_theme.json` — one-click Power BI executive theme
- `docs/dq_audit_report.md` & `docs/expected_baseline_metrics.md` — full reconciliation proof
- `docs/interview_playbook.md` — plain-English answers mapped across every data role
