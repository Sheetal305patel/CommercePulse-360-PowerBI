# CommercePulse 360 — Dashboard Build & Optimization Guide

## Color System (Executive Light Theme)
- **Canvas Background:** `#F6F7F9` (subtle cool gray; white `#FFFFFF` visual cards with `6px` rounded corners and no heavy shadows)
- **Primary Brand Accent:** `#1D4ED8` (Royal Blue — Actuals & Highlights)
- **Secondary / Comparison:** `#64748B` (Slate Gray — LY / Benchmarks)
- **Favorable KPI:** `#107C41` (Forest Green)
- **Watchlist KPI:** `#D97706` (Amber)
- **Unfavorable KPI:** `#C81E1E` (Crimson Red)

## Required Hierarchies (Model View)
- `Date Hierarchy`: `Year → Quarter → MonthName → Date`
- `Geography Hierarchy`: `Region → State → City`
- `Product Hierarchy`: `category → sub_category → product_id`

## Page-by-Page Wireframe (16:9 Canvas — `1280 × 720`)

### Page 1: Executive Overview
- **Top Bar:** Title + Last Refresh + Synced Slicers (`Year`, `Region`, `Category`, `Channel`) + `Reset Filters` Bookmark button.
- **Row 1 (KPI Cards — 5 equal cards):**
  1. `Net Sales` (Callout: `KPI YoY Arrow` + Target % subtitle)
  2. `Gross Profit` & `Gross Margin %`
  3. `Total Orders` & `AOV`
  4. `On-Time Delivery SLA %`
  5. `Return Rate %`
- **Row 2 (Left 65% / Right 35%):**
  - Left: Combo Chart — Monthly `Net Sales` (bars) vs `Net Sales LY` (line) with Drill-Down enabled (`Year → Quarter → Month`).
  - Right: Horizontal Bar — `Net Sales` by `Region` with Conditional Color (`KPI Target Color`) + Target reference line.
- **Row 3 (Left 50% / Right 50%):**
  - Left: **Bookmark Toggle** switching between `Category Profit Chart` and `Executive Summary Matrix`.
  - Right: `Channel` Mix (`Net Sales`, `ROAS`, `Discount Rate %`).

### Page 2: KPI Movement & Variance Bridge
- **Field Parameter** (`Modeling → New Parameter → Fields`): `Net Sales`, `Gross Profit`, `Total Orders`, `Gross Margin %`.
- **Waterfall Chart 1:** `Net Sales YoY Variance` broken down by `Category` (or `Region`).
- **Waterfall Chart 2 (Executive Driver Bridge):** `Net Sales LY` → `Volume Impact YoY` → `Price Impact YoY` → `Net Sales`.
- **Clustered Column + Line:** Monthly `Net Sales` vs `Target Revenue` with `Target Achievement %`.
- **Scatter Plot:** `Discount Rate %` (X) vs `Gross Margin %` (Y), bubble size = `Net Sales`, colored by `Category`.

### Page 3: Customer & Marketing Efficiency
- **KPI Strip:** `Active Customers`, `New Customers`, `Repeat Customer %`, `CAC`, `ROAS`.
- **Stacked Bar:** Monthly `New` vs `Repeat` customer revenue.
- **Matrix (Segment × Region):** `Active Customers`, `AOV`, `Return Rate %`, `Gross Profit`.
- **Column Chart:** `Total Marketing Spend` vs `Net Sales` by `Channel`.

### Page 4: Operations, SLA & Returns
- **KPI Strip:** `On-Time Delivery SLA %`, `Return Rate %`, `Total Refunds`, `Freight % of Net Sales`.
- **Heatmap Matrix (`Region × Carrier`):** `On-Time Delivery SLA %` conditional fill — **immediately surfaces the East × BharatExpress bottleneck!**
- **Pareto Bar Chart:** `Returned Items` and `Total Refunds` by `return_reason`.
- **Line Chart:** Monthly `On-Time Delivery SLA %` vs `Return Rate %` (shows correlation between delays and returns).

### Page 5: Transaction Drill-Through *(Hidden Page)*
- Add Drill-Through wells: `Dim_Product[category]`, `Dim_Region[Region]`, `Fact_OrderItems[carrier]`.
- Include **Back Button** (top left) + `Dynamic Detail Title` card.
- Detailed Table: `order_id`, `order_date`, `carrier`, `product_id`, `quantity`, `net_sales`, `discount_amount`, `is_on_time`, `return_reason`, `refund_amount`.

### Page 6: Custom Hover Tooltip *(Hidden Page — Canvas Size: Tooltip 320×240)*
- Enable **Page Information → Allow use as tooltip = ON**.
- Mini sparkline (`Net Sales` over last 6 months) + `Gross Margin %` + `Return Rate %` + `On-Time Delivery SLA %`.
- Attach to Category & Region visuals on Pages 1 & 2.

---

## Dashboard Optimization Checklist (Before vs. After Benchmark Log)

Record your **actual measured values** from **Power BI → Optimize → Performance Analyzer** (do NOT invent numbers!):

1. **Baseline ("Before"):**
   - Open Page 1 with Auto Date/Time ON and raw columns loaded.
   - Start Recording → **Refresh visuals** → Export JSON / note Total ms, DAX Query ms, Visual Display ms.
   - Check `.pbix` file size in Windows Explorer.
2. **Apply Fixes:**
   - Disable **Auto Date/Time** (`Options → Current File → Data Load`).
   - Drop unused high-cardinality columns (e.g., `order_item_seq` if not used visually, raw timestamps).
   - Remove redundant visual borders/shadows and limit visuals per page to 6–8.
   - Set **Edit Interactions** to *None* on visuals that don't need cross-filtering.
   - Ensure all DAX uses `VAR`/`RETURN` and `DIVIDE()` with no `FILTER(Fact_Table, ...)` patterns.
   - *(Bonus)* Inspect model RAM via **DAX Studio → Advanced → View Metrics (VertiPaq)**.
3. **Re-test ("After"):**
   - Close & reopen `.pbix` (cold start) → re-run **Performance Analyzer**.
   - Paste results into `README.md`.
