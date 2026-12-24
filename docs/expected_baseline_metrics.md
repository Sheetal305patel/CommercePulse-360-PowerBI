# Expected Baseline Metrics (Ground-Truth Reconciliation)

Use these exact figures to verify your **MySQL staging views**, **Power Query ETL**, and **Power BI DAX measures** match to **0.00% discrepancy**.

| Metric | Expected Value | Scope |
|---|---|---|
| Raw `orders.csv` Rows (with injected duplicates) | 24,060 | Before deduplication |
| Clean `orders` Rows (after dedup) | 24,000 | All statuses |
| Clean `order_items` Rows | 38,736 | All line items |
| Non-Cancelled Orders | 22,989 | Excludes `Cancelled` |
| Total Customers | 6,500 | Unique `customer_id` |
| Total SKUs | 75 | 5 Categories, 15 Sub-Categories |
| Net Sales (Excl. Cancelled) | ₹174,462,255.88 | `SUM(net_sales)` |
| 2024 Net Sales | ₹79,856,670.21 | FY 2024 |
| 2025 Net Sales | ₹94,605,585.67 | FY 2025 |
| YoY Revenue Growth % | 18.47% | 2025 vs 2024 |
| Total Refunds | ₹17,399,735.08 | Delivered returns |
| Revenue After Refunds | ₹157,062,520.80 | `Net Sales - Refunds` |
| Gross Profit (`Net - COGS - Refunds`) | ₹39,457,667.61 | Excl. Cancelled |
| Gross Margin % | 22.62% | `Gross Profit / Net Sales` |
| Total Freight Cost | ₹3,881,215.55 | Excl. Cancelled |
| Delivered On-Time SLA % | 73.21% | Delivered orders |
| Item Return Rate % | 9.63% | Delivered items |

## Built-In Business Insight to Discover & Present
- **East Region × BharatExpress** On-Time SLA: **36.05%** vs. **75.18%** across all other region/carrier pairs.
- **East Region × BharatExpress** Return Rate: **13.11%** vs. **9.45%** elsewhere.
- **Total Target Revenue (2024–2025):** ₹175,309,700.00
- **Total Marketing Spend (2024–2025):** ₹11,026,151.08
