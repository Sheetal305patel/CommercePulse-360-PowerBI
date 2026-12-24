# Data Quality, Reconciliation & Model Optimization Audit

Generated automatically by `scripts/run_etl_and_audit.py`. **Every number below is measured directly from the project files.**

## 1. Data Ingestion & Cleaning Log (4 Sources)
| Check | Measured Result | Action Taken |
|---|---|---|
| Raw `orders.csv` rows | 24,060 | Ingested from Source 1 |
| Duplicate order rows detected | 60 (across 60 IDs) | Logged to `DQ_Exceptions_Orders.csv` & deduplicated |
| Clean `orders` rows | 24,000 | Kept earliest record per `order_id` |
| Order status casing/whitespace fixed | 471 rows | Trimmed + Proper Case |
| Customer city casing/whitespace fixed | 104 rows | Trimmed + Proper Case |
| Customer state casing/whitespace fixed | 91 rows | Trimmed + Proper Case |
| Null `ship_date` values | 1,035 | Preserved as NULL (matches `1,035` Cancelled orders) |
| Quarterly CSV files combined | 8 files | Automated Folder Combine (`2024_Q1`–`2025_Q4`) |
| Wide-format Excel Target columns unpivoted | 25 cols → 120 rows | `Region × Month` long fact table |
| Unmapped Customer Regions (FK check) | 0 | **PASS** (100% referential integrity) |

## 2. SQL vs. Star Schema Reconciliation
| Check | SQLite DW (`vw_non_cancelled`) | Python / Star Schema | Discrepancy |
|---|---|---|---|
| Non-Cancelled Orders | 22,965 | 22,965 | **0** |
| Line Items | 37,039 | 37,039 | **0** |
| Net Sales (INR) | ₹174,250,500.91 | ₹174,250,500.91 | **₹0.00** |
| Price + Volume YoY Bridge Check | ₹79,743,519.69 + ₹15,555,502.00 + ₹-792,040.47 | ₹94,506,981.22 | **₹0.00** |

## 3. Storage & Model Optimization (Measured Flat Table vs. Star Schema)
| Representation | Disk Size (CSV) | Total Cell Count | Size Change vs. Flat |
|---|---|---|---|
| Denormalized Flat Table (1 wide table, 47 cols) | **12.99 MB** | 1,820,592 | Baseline |
| Normalized Star Schema (8 tables) | **7.12 MB** | 1,069,607 | **−45.2%** (41.2% fewer cells) |
| Lean Star Schema (dropped 4 unused fact cols) | **5.85 MB** | — | **−55.0%** |

> **Honest Interview Note:** These are measured CSV/schema footprints proving why normalizing repeated dimension attributes reduces storage and memory. Once you build the `.pbix` in Power BI Desktop, add your own **Performance Analyzer** load-time screenshot (cold cache before vs. after disabling Auto Date/Time) right beside this table!
