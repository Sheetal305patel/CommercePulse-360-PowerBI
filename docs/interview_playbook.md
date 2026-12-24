# CommercePulse 360 — Honest Interview Playbook & Role Guide

Every digit in this guide comes straight from the verified pipeline outputs — **zero exaggerated or made-up claims**.

---

## 1. Your 60-Second Project Pitch
> "I built **CommercePulse 360**, an end-to-end BI analytics project across **4 messy data sources** — relational order/customer tables, a wide-format Excel target workbook, 8 quarterly shipping/return CSVs, and reference lookup files. I built the ETL pipeline to clean duplicates and formatting errors, modeled an **8-table Star Schema** (which reduced file footprint by **45%–55%** vs. a flat table), verified **₹0.00 discrepancy** between SQL and analytics totals, and wrote **30+ DAX measures** including a YoY **Volume vs. Price/Mix bridge**. The biggest real finding was that **East × BharatExpress** had only **36.4% on-time delivery** (vs. **75.9%** for other carriers in East), and **late delivery + size/fit issues** caused **59%** of all refunds."

---

## 2. How to Tailor This One Project to Any Data Role

| Target Role | Lead With These Specific Parts |
|---|---|
| **Data Analyst** | SQL CTEs & window functions (`03_sqlite_demo_queries.sql`), DQ cleaning (`471` status / `104` city / `60` duplicate rows + **₹2.12 L cancelled-string leak caught**), Excel unpivoting, RFM & SLA discovery. |
| **Business Analyst** | **YoY Volume (+₹1.56 Cr) vs. Price/Mix (−₹7.92 L) Bridge**, Actual vs. Target (`South 104.5%` vs `East 92.8%`), Refund Pareto (`59%` from Late Delivery + Size/Fit), conservative **₹96K** direct refund-recovery sizing. |
| **BI Analyst / Power BI Developer** | Multi-source Power Query (`Folder.Files`, `Table.UnpivotOtherColumns`), Star Schema (`1:*` single direction, inactive `ShipDate` + `USERELATIONSHIP`), `VAR`/`RETURN` DAX, Field Parameters, Drill-Through, custom Tooltip & `commercepulse_theme.json`. |
| **Analytics Engineer / SQL Developer** | Staging vs. Data Model separation, **Query Folding** verification, surrogate keys & referential integrity (`0` unmapped FKs), `DQ_Exceptions_Orders` audit table, measured Flat (`12.99 MB`) → Lean Star (`5.85 MB`) footprint. |
| **Operations / Supply Chain Analyst** | Carrier × Region On-Time SLA Heatmap (**East × BharatExpress = 36.4%**), correlation between late delivery and return rate (**12.98%** vs **10.15%**), freight cost tracking (**₹38.8 L**). |
| **Marketing / Growth Analyst** | Channel mix, blended **15.8× ROAS** on **₹1.10 Cr** spend, New vs. Repeat buyer revenue split, discount-rate vs. gross-margin trade-off. |

---

## 3. Tough Interview Questions & Straightforward Answers

1. ***"Did you find any real data bug while cleaning?"***  
   Yes — filtering `order_status != 'Cancelled'` before trimming caught only `1,011` cancelled orders. After trimming and proper-casing `471` dirty status rows, there were actually **`1,035` cancelled orders**. Those **24 `" cancelled "` rows** would have overstated revenue by **₹2,11,754.97** (`₹174.46 M` vs. `₹174.25 M`).

2. ***"Why normalize into a Star Schema instead of one flat Excel/CSV table?"***  
   A flat table repeats customer, product, channel, and date text on every order line. Measuring my exact dataset: the **47-column flat CSV took `12.99 MB` (`1.82M` cells)**, while the **8-table Star Schema took `7.12 MB` (`1.07M` cells, −45.2%)**, and dropping 4 unused fact columns brought it to **`5.85 MB` (−55.0%)**. In Power BI's VertiPaq engine, fewer wide text columns on fact tables also reduces dictionary size and speeds up scans.

3. ***"Your estimated refund savings of ~₹96K sounds modest — why didn't you say ₹50 Lakhs?"***  
   Because I calculated it honestly from **only the actual excess return-rate gap** on **50% of `East × BharatExpress`'s `1,818` items** (`12.98%` vs. `10.15%` other carriers in East, assuming 75% gap closure). Showing conservative, transparent math earns more trust than inflated claims! *(Plus note: faster SLA also improves repeat purchases and brand trust, which I didn't double-count.)*

4. ***"Why is `Price/Mix Impact` negative (−₹7.92 L) when revenue grew +18.5%?"***  
   Using `(U25 − U24) × P24` for volume and `(P25 − P24) × U25` for price/mix: FY25 volume grew strongly (**+₹1.56 Cr**), while slightly deeper discounting / category mix lowered average realized net price per unit (**−₹7.92 L**). The bridge reconciles to **₹0.00 difference** (`₹7.97 Cr + ₹1.56 Cr − ₹0.08 Cr = ₹9.45 Cr`).

5. ***"Why did you use an inactive relationship for `ShipDate`?"***  
   Power BI allows only one active path between two tables to prevent ambiguous filter propagation. `OrderDate → Dim_Date[Date]` is active for sales reporting, while `ShipDate → Dim_Date[Date]` stays inactive and is turned on inside `Shipped Net Sales` via `USERELATIONSHIP()`.

6. ***"How do you verify your dashboard numbers are trustworthy?"***  
   I reconcile every headline total against SQL (`sql/02_kpi_reconciliation.sql` / `sql/commercepulse_dw.db`) — **22,965 orders, 37,039 line items, ₹174,250,500.91 Net Sales, ₹0.00 discrepancy**.

7. ***"Is this real company data or simulated?"***  
   Be 100% honest: *"It's a structured, realistic multi-source simulated dataset I generated to mirror an Indian omnichannel retailer — including real ETL flaws like duplicate keys, casing issues, wide-format Excel targets, and split quarterly CSVs — and I verified the entire pipeline end-to-end with SQL and Power BI modeling best practices."* (Bonus: if a company prefers public data, you can also swap in Kaggle's Olist dataset using the same Star Schema pattern!)

---

## 4. Honest Resume Bullets (Copy-Paste Ready)

> **CommercePulse 360 | Omnichannel BI & KPI Suite** | *Power BI, SQL, Power Query, DAX, Python*  
> - Integrated 4 data sources (relational order tables, wide-format Excel targets, 8 quarterly shipping CSVs, and reference lookups) via automated ETL, resolving 60 duplicate orders, 666 formatting inconsistencies, and 24 unnormalized cancelled orders that overstated revenue by ₹2.12L.  
> - Modeled an 8-table Star Schema (cutting raw data footprint from 12.99 MB to 5.85 MB, −55%) and reconciled 22,965 orders / ₹17.43 Cr net sales against SQL with ₹0.00 discrepancy.  
> - Built 30+ DAX measures (YoY/MoM, `USERELATIONSHIP`, dynamic KPI switching, and Price-vs-Volume bridge), surfacing that East × BharatExpress achieved 36.4% on-time SLA vs. 75.9% for peer carriers and that Late Delivery + Size/Fit drove 59% of refunds.
