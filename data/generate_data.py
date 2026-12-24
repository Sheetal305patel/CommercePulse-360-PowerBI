"""
CommercePulse 360 - Realistic Multi-Source Indian E-Commerce Data Generator
Generates 4 distinct source formats to practice real BI Data Integration,
Power Query cleaning (whitespace, casing, nulls, duplicates, unpivot, folder combine),
Star Schema modelling, DAX, KPI movement, and SQL reconciliation.

Sources created:
1. data/source_mysql/                -> orders, order_items, customers, products, channels (CSV seeds for MySQL)
2. data/source_excel/                -> Targets_and_Marketing.xlsx (wide-format monthly targets + marketing spend)
3. data/source_folder_returns_shipping/ -> 8 quarterly CSV files for Power Query Folder Combine
4. data/source_reference/            -> state_region_mapping.csv, holiday_calendar.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

BASE_DIR = Path(__file__).resolve().parent
MYSQL_DIR = BASE_DIR / "source_mysql"
EXCEL_DIR = BASE_DIR / "source_excel"
FOLDER_DIR = BASE_DIR / "source_folder_returns_shipping"
REF_DIR = BASE_DIR / "source_reference"

for d in (MYSQL_DIR, EXCEL_DIR, FOLDER_DIR, REF_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Reference Tables (States -> Region, Holidays)
# ---------------------------------------------------------------------------
state_rows = [
    ("Maharashtra", "West", "Tier 1", "Mumbai"),
    ("Gujarat", "West", "Tier 1", "Ahmedabad"),
    ("Rajasthan", "West", "Tier 2", "Jaipur"),
    ("Madhya Pradesh", "Central", "Tier 2", "Bhopal"),
    ("Uttar Pradesh", "North", "Tier 2", "Lucknow"),
    ("Delhi", "North", "Tier 1", "New Delhi"),
    ("Punjab", "North", "Tier 2", "Chandigarh"),
    ("Haryana", "North", "Tier 1", "Gurugram"),
    ("Karnataka", "South", "Tier 1", "Bengaluru"),
    ("Tamil Nadu", "South", "Tier 1", "Chennai"),
    ("Telangana", "South", "Tier 1", "Hyderabad"),
    ("Kerala", "South", "Tier 2", "Kochi"),
    ("West Bengal", "East", "Tier 1", "Kolkata"),
    ("Odisha", "East", "Tier 2", "Bhubaneswar"),
    ("Bihar", "East", "Tier 3", "Patna"),
    ("Assam", "East", "Tier 3", "Guwahati"),
]
state_df = pd.DataFrame(state_rows, columns=["state", "region", "tier", "primary_city"])
state_df.to_csv(REF_DIR / "state_region_mapping.csv", index=False)

holidays = [
    ("2024-01-26", "Republic Day Sale", "National"),
    ("2024-03-25", "Holi", "Festival"),
    ("2024-08-15", "Independence Day Sale", "National"),
    ("2024-10-12", "Dussehra", "Festival"),
    ("2024-10-31", "Diwali", "Peak Festival"),
    ("2024-12-25", "Year-End Sale", "Seasonal"),
    ("2025-01-26", "Republic Day Sale", "National"),
    ("2025-03-14", "Holi", "Festival"),
    ("2025-08-15", "Independence Day Sale", "National"),
    ("2025-10-02", "Dussehra", "Festival"),
    ("2025-10-20", "Diwali", "Peak Festival"),
    ("2025-12-25", "Year-End Sale", "Seasonal"),
]
pd.DataFrame(holidays, columns=["holiday_date", "holiday_name", "holiday_type"]).to_csv(
    REF_DIR / "holiday_calendar.csv", index=False
)

# ---------------------------------------------------------------------------
# 2. Channels & Products
# ---------------------------------------------------------------------------
channels_df = pd.DataFrame(
    [
        (1, "Mobile App", "Digital"),
        (2, "Website", "Digital"),
        (3, "Marketplace", "Partner"),
        (4, "Store Pickup", "Omnichannel"),
    ],
    columns=["channel_id", "channel_name", "channel_group"],
)
channels_df.to_csv(MYSQL_DIR / "channels.csv", index=False)

catalog_spec = {
    "Electronics": {
        "subcats": ["Audio", "Wearables", "Accessories"],
        "price_range": (1200, 14500),
        "cost_ratio": (0.70, 0.80),  # Lower margin, high revenue
        "return_prob": 0.08,
    },
    "Fashion": {
        "subcats": ["Menswear", "Womenswear", "Footwear"],
        "price_range": (650, 4200),
        "cost_ratio": (0.42, 0.56),
        "return_prob": 0.16,  # Higher returns (size/fit)
    },
    "Home & Kitchen": {
        "subcats": ["Appliances", "Cookware", "Decor"],
        "price_range": (800, 8500),
        "cost_ratio": (0.48, 0.62),  # Strong margin
        "return_prob": 0.06,
    },
    "Beauty & Care": {
        "subcats": ["Skincare", "Haircare", "Wellness"],
        "price_range": (350, 2400),
        "cost_ratio": (0.35, 0.48),  # High margin
        "return_prob": 0.04,
    },
    "Grocery & Staples": {
        "subcats": ["Snacks", "Beverages", "Organic"],
        "price_range": (200, 1500),
        "cost_ratio": (0.65, 0.76),
        "return_prob": 0.02,
    },
}

products = []
sku_num = 1
for cat, spec in catalog_spec.items():
    for sub in spec["subcats"]:
        for i in range(1, 6):  # 5 SKUs per sub-category => 75 SKUs total
            base_price = float(
                np.round(rng.uniform(*spec["price_range"]) / 10) * 10 - 1
            )
            cost_ratio = rng.uniform(*spec["cost_ratio"])
            unit_cost = round(base_price * cost_ratio, 2)
            products.append(
                {
                    "product_id": f"SKU-{sku_num:04d}",
                    "product_name": f"{sub} Series {i}",
                    "category": cat,
                    "sub_category": sub,
                    "unit_price": round(base_price, 2),
                    "unit_cost": unit_cost,
                    "base_return_prob": spec["return_prob"],
                    "weight_kg": round(float(rng.uniform(0.2, 4.5)), 2),
                }
            )
            sku_num += 1

products_df = pd.DataFrame(products)
products_df.drop(columns=["base_return_prob"]).to_csv(
    MYSQL_DIR / "products.csv", index=False
)

# ---------------------------------------------------------------------------
# 3. Customers (6,500) - with mild realistic messiness for Power Query
# ---------------------------------------------------------------------------
n_customers = 6500
city_pool = {
    "Maharashtra": ["Mumbai", "Pune", "Nagpur"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara"],
    "Rajasthan": ["Jaipur", "Udaipur", "Jodhpur"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Sagar"],
    "Uttar Pradesh": ["Lucknow", "Noida", "Kanpur"],
    "Delhi": ["New Delhi"],
    "Punjab": ["Chandigarh", "Ludhiana", "Amritsar"],
    "Haryana": ["Gurugram", "Faridabad"],
    "Karnataka": ["Bengaluru", "Mysuru"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "Telangana": ["Hyderabad", "Warangal"],
    "Kerala": ["Kochi", "Thiruvananthapuram"],
    "West Bengal": ["Kolkata", "Siliguri"],
    "Odisha": ["Bhubaneswar", "Cuttack"],
    "Bihar": ["Patna", "Gaya"],
    "Assam": ["Guwahati", "Silchar"],
}

state_weights = np.array(
    [0.14, 0.08, 0.05, 0.05, 0.09, 0.09, 0.04, 0.06, 0.11, 0.07, 0.06, 0.04, 0.06, 0.02, 0.02, 0.02]
)
state_weights /= state_weights.sum()

cust_states = rng.choice(state_df["state"].values, size=n_customers, p=state_weights)
cust_cities = [rng.choice(city_pool[s]) for s in cust_states]
cust_segments = rng.choice(["Consumer", "Prime Member", "SMB"], size=n_customers, p=[0.62, 0.28, 0.10])
signup_days = rng.integers(0, 700, size=n_customers)
signup_dates = pd.to_datetime("2023-06-01") + pd.to_timedelta(signup_days, unit="D")

customers_clean = pd.DataFrame(
    {
        "customer_id": [f"CUST-{i:05d}" for i in range(1, n_customers + 1)],
        "segment": cust_segments,
        "state": cust_states,
        "city": cust_cities,
        "signup_date": signup_dates.strftime("%Y-%m-%d"),
    }
)

# Inject mild whitespace/casing dirtiness on ~3% of rows so Power Query Trim/Proper is genuinely used
customers_dirty = customers_clean.copy()
dirty_idx = rng.choice(customers_dirty.index, size=int(0.03 * n_customers), replace=False)
for idx in dirty_idx:
    if rng.random() < 0.5:
        customers_dirty.at[idx, "city"] = f"  {customers_dirty.at[idx, 'city'].lower()} "
    else:
        customers_dirty.at[idx, "state"] = f" {customers_dirty.at[idx, 'state'].upper()}  "

customers_dirty.to_csv(MYSQL_DIR / "customers.csv", index=False)

# Map customer -> region for SLA/carrier simulation
state_to_region = dict(zip(state_df["state"], state_df["region"]))
cust_state_map = dict(zip(customers_clean["customer_id"], customers_clean["state"]))
cust_seg_map = dict(zip(customers_clean["customer_id"], customers_clean["segment"]))
cust_signup_map = dict(zip(customers_clean["customer_id"], pd.to_datetime(customers_clean["signup_date"])))

# ---------------------------------------------------------------------------
# 4. Orders (24,000) & Order Items (~40,000) across 2024-01-01 to 2025-12-31
# ---------------------------------------------------------------------------
all_dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")

# Realistic seasonality: Diwali peak (Oct/Nov), year-end lift, mild YoY growth (+18%)
date_weights = []
for d in all_dates:
    w = 1.0 if d.year == 2024 else 1.18
    if d.month in (10, 11):
        w *= 1.55
    elif d.month == 12:
        w *= 1.25
    elif d.month in (1, 8):
        w *= 1.12
    elif d.month in (6, 7):
        w *= 0.88
    if d.dayofweek in (5, 6):
        w *= 1.15
    date_weights.append(w)
date_weights = np.array(date_weights)
date_weights /= date_weights.sum()

n_orders = 24000
order_dates = pd.to_datetime(rng.choice(all_dates, size=n_orders, p=date_weights))
order_dates = np.sort(order_dates)

# Repeat buyers follow Pareto-like skew (active customers order more)
cust_popularity = rng.gamma(shape=1.4, scale=1.0, size=n_customers)
cust_popularity /= cust_popularity.sum()
order_cust_ids = rng.choice(customers_clean["customer_id"].values, size=n_orders, p=cust_popularity)

# Channel mix slightly shifts toward Mobile App in 2025
order_channels = []
for d in order_dates:
    p = [0.44, 0.24, 0.22, 0.10] if pd.Timestamp(d).year == 2024 else [0.50, 0.21, 0.20, 0.09]
    order_channels.append(int(rng.choice([1, 2, 3, 4], p=p)))

order_statuses = rng.choice(
    ["Delivered", "Cancelled", "In Transit"], size=n_orders, p=[0.935, 0.045, 0.020]
)

orders_rows = []
items_rows = []
ret_ship_rows = []

carriers = ["SwiftShip", "BharatExpress", "BlueDartX", "VeloCourier"]
return_reasons = ["Size / Fit Issue", "Damaged in Transit", "Late Delivery", "Not as Described", "Changed Mind"]

product_ids = products_df["product_id"].values
product_prices = products_df["unit_price"].values
product_costs = products_df["unit_cost"].values
product_weights = products_df["weight_kg"].values
product_ret_prob = products_df["base_return_prob"].values
product_cats = products_df["category"].values

# Weight product selection so Grocery/Fashion/Electronics sell frequently
cat_weights = {"Electronics": 1.2, "Fashion": 1.4, "Home & Kitchen": 1.0, "Beauty & Care": 1.1, "Grocery & Staples": 0.9}
prod_prob = np.array([cat_weights[c] for c in product_cats], dtype=float)
prod_prob /= prod_prob.sum()

for i in range(n_orders):
    order_id = f"ORD-{i + 1:06d}"
    o_date = pd.Timestamp(order_dates[i])
    cid = order_cust_ids[i]
    # Guarantee order date stays on the chosen realistic seasonality curve
    # (we'll backfill customer signup_date <= first_order_date right after the loop)

    ch_id = order_channels[i]
    status = order_statuses[i]
    region = state_to_region[cust_state_map[cid]]
    seg = cust_seg_map[cid]

    # Ship date & delivery dates
    if status == "Cancelled":
        ship_date_str = None
        promised_days = int(rng.integers(4, 8))
        promised_date = o_date + pd.Timedelta(days=promised_days)
        actual_delivery = None
        carrier = rng.choice(carriers)
    else:
        dispatch_lag = int(rng.choice([0, 1, 1, 2, 3], p=[0.18, 0.40, 0.20, 0.16, 0.06]))
        ship_dt = o_date + pd.Timedelta(days=dispatch_lag)
        ship_date_str = ship_dt.strftime("%Y-%m-%d")
        promised_days = int(rng.integers(3, 7)) if seg == "Prime Member" else int(rng.integers(4, 9))
        promised_date = o_date + pd.Timedelta(days=promised_days)

        # Pick carrier (inject realistic story: BharatExpress struggles in East region!)
        if region == "East":
            carrier = rng.choice(carriers, p=[0.18, 0.44, 0.20, 0.18])
        else:
            carrier = rng.choice(carriers, p=[0.30, 0.20, 0.28, 0.22])

        delay_bias = 2.4 if (region == "East" and carrier == "BharatExpress") else 0.0
        transit_days = max(1, int(round(rng.normal(loc=3.3 + delay_bias, scale=1.4))))
        if o_date.month in (10, 11):
            transit_days += int(rng.choice([0, 1, 2], p=[0.5, 0.35, 0.15]))

        if status == "Delivered":
            actual_delivery = ship_dt + pd.Timedelta(days=transit_days)
        else:
            actual_delivery = None

    # Mild dirty status casing on ~2% of rows
    dirty_status = status
    if rng.random() < 0.02:
        dirty_status = f" {status.lower()} "

    orders_rows.append(
        {
            "order_id": order_id,
            "order_date": o_date.strftime("%Y-%m-%d"),
            "ship_date": ship_date_str,
            "customer_id": cid,
            "channel_id": ch_id,
            "order_status": dirty_status,
            "payment_method": rng.choice(["UPI", "Credit Card", "Debit Card", "COD", "Net Banking"], p=[0.44, 0.22, 0.12, 0.15, 0.07]),
        }
    )

    # Order Items (1 to 3 distinct SKUs)
    n_items = int(rng.choice([1, 2, 3], p=[0.52, 0.34, 0.14]))
    chosen_idxs = rng.choice(len(products_df), size=n_items, replace=False, p=prod_prob)

    order_is_late = (
        actual_delivery is not None and actual_delivery > promised_date
    )

    for seq, p_idx in enumerate(chosen_idxs, start=1):
        qty = int(rng.choice([1, 2, 3], p=[0.74, 0.20, 0.06]))
        if seg == "SMB":
            qty += int(rng.choice([0, 1, 2], p=[0.4, 0.4, 0.2]))

        unit_price = product_prices[p_idx]
        unit_cost = product_costs[p_idx]
        gross_sales = round(unit_price * qty, 2)

        # Higher discounting in Marketplace & festive Oct/Nov (creates margin squeeze story!)
        disc_rate = 0.0
        if o_date.month in (10, 11):
            disc_rate += float(rng.uniform(0.05, 0.16))
        elif ch_id == 3:
            disc_rate += float(rng.uniform(0.04, 0.12))
        elif rng.random() < 0.35:
            disc_rate += float(rng.uniform(0.02, 0.10))
        if o_date.year == 2025:
            disc_rate = min(0.28, disc_rate + 0.015)

        discount_amt = round(gross_sales * disc_rate, 2)
        net_sales = round(gross_sales - discount_amt, 2)
        cogs = round(unit_cost * qty, 2)

        freight_base = 45 if ch_id == 4 else (55 + 18 * product_weights[p_idx] * qty)
        if region == "East":
            freight_base *= 1.18
        freight_cost = round(float(freight_base), 2) if ch_id != 4 else 0.0

        # Return logic (only for delivered orders)
        is_returned = 0
        return_reason = None
        refund_amt = 0.0
        if status == "Delivered":
            ret_p = product_ret_prob[p_idx]
            if order_is_late:
                ret_p *= 1.9  # Late deliveries nearly double return rate!
            if rng.random() < min(0.45, ret_p):
                is_returned = 1
                if order_is_late and rng.random() < 0.50:
                    return_reason = "Late Delivery"
                elif product_cats[p_idx] == "Fashion" and rng.random() < 0.55:
                    return_reason = "Size / Fit Issue"
                else:
                    return_reason = rng.choice(return_reasons)
                refund_amt = net_sales

        items_rows.append(
            {
                "order_id": order_id,
                "order_item_seq": seq,
                "product_id": product_ids[p_idx],
                "quantity": qty,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "gross_sales": gross_sales,
                "discount_amount": discount_amt,
                "net_sales": net_sales,
                "cogs": cogs,
                "freight_cost": freight_cost,
            }
        )

        # Put item-level delivery/return logs in quarterly CSVs (Source 3)
        q_label = f"{o_date.year}_Q{o_date.quarter}"
        ret_ship_rows.append(
            {
                "quarter_file": q_label,
                "order_id": order_id,
                "order_item_seq": seq,
                "carrier": carrier,
                "promised_date": promised_date.strftime("%Y-%m-%d"),
                "actual_delivery_date": actual_delivery.strftime("%Y-%m-%d") if actual_delivery is not None else None,
                "is_on_time": (1 if (actual_delivery is not None and actual_delivery <= promised_date) else (0 if actual_delivery is not None else None)),
                "is_returned": is_returned,
                "return_reason": return_reason,
                "refund_amount": refund_amt,
            }
        )

orders_df = pd.DataFrame(orders_rows)
items_df = pd.DataFrame(items_rows)
ret_ship_df = pd.DataFrame(ret_ship_rows)

# Ensure every customer's signup_date is on or before their earliest order
first_order_by_cust = pd.to_datetime(orders_df["order_date"]).groupby(orders_df["customer_id"]).min()
customers_dirty_fixed = customers_dirty.copy()
orig_signup = pd.to_datetime(customers_dirty_fixed["signup_date"])
min_order = customers_dirty_fixed["customer_id"].map(first_order_by_cust)
adjusted_signup = orig_signup.where(min_order.isna() | (orig_signup <= min_order), min_order)
customers_dirty_fixed["signup_date"] = adjusted_signup.dt.strftime("%Y-%m-%d")
customers_dirty_fixed.to_csv(MYSQL_DIR / "customers.csv", index=False)

# Inject ~60 duplicate rows into orders.csv so Power Query Deduplication is genuinely needed
dup_orders = orders_df.sample(n=60, random_state=SEED)
orders_with_dups = pd.concat([orders_df, dup_orders], ignore_index=True)
orders_with_dups.to_csv(MYSQL_DIR / "orders.csv", index=False)
items_df.to_csv(MYSQL_DIR / "order_items.csv", index=False)

# Save Source 3: 8 quarterly CSV files for Power Query Folder Combine
for q_label, grp in ret_ship_df.groupby("quarter_file"):
    grp.drop(columns=["quarter_file"]).to_csv(
        FOLDER_DIR / f"returns_shipping_{q_label}.csv", index=False
    )

# ---------------------------------------------------------------------------
# 5. Source 2: Excel Workbook (Wide-Format Targets + Marketing Spend)
# ---------------------------------------------------------------------------
orders_full = items_df.merge(orders_df[["order_id", "order_date", "customer_id", "channel_id", "order_status"]], on="order_id")
orders_full["region"] = orders_full["customer_id"].map(cust_state_map).map(state_to_region)
orders_full["ym"] = pd.to_datetime(orders_full["order_date"]).dt.strftime("%Y-%m")

valid_rev = orders_full[orders_full["order_status"] != "Cancelled"].groupby(["region", "ym"], as_index=False)["net_sales"].sum()

# Build realistic Targets around actuals (some regions beat target, some miss!)
region_target_factor = {"South": 0.96, "West": 0.98, "North": 1.03, "Central": 1.01, "East": 1.08}
valid_rev["target_rev"] = valid_rev.apply(
    lambda r: round(r["net_sales"] * region_target_factor[r["region"]] * rng.uniform(0.95, 1.05), -2), axis=1
)

targets_wide = valid_rev.pivot(index="region", columns="ym", values="target_rev").reset_index()
targets_wide.rename(columns={"region": "Region"}, inplace=True)

# Marketing spend by Channel x Month
ch_rev = orders_full[orders_full["order_status"] != "Cancelled"].groupby(["channel_id", "ym"], as_index=False)["net_sales"].sum()
ch_map = dict(zip(channels_df["channel_id"], channels_df["channel_name"]))
spend_ratio = {1: 0.065, 2: 0.082, 3: 0.055, 4: 0.025}
mkt_rows = []
for _, r in ch_rev.iterrows():
    cid = int(r["channel_id"])
    spend = round(r["net_sales"] * spend_ratio[cid] * rng.uniform(0.90, 1.12), 2)
    mkt_rows.append(
        {
            "Month": f"{r['ym']}-01",
            "Channel": ch_map[cid],
            "Campaign_Type": "Always-On + Festive" if r["ym"].endswith(("10", "11")) else "Always-On",
            "Marketing_Spend": spend,
            "Impressions": int(spend * rng.uniform(18, 35)),
            "Clicks": int(spend * rng.uniform(0.45, 0.95)),
        }
    )
mkt_df = pd.DataFrame(mkt_rows)

with pd.ExcelWriter(EXCEL_DIR / "Targets_and_Marketing.xlsx", engine="openpyxl") as writer:
    targets_wide.to_excel(writer, sheet_name="Monthly_Targets", index=False)
    mkt_df.to_excel(writer, sheet_name="Marketing_Spend", index=False)

# ---------------------------------------------------------------------------
# 6. Compute Ground-Truth Reconciliation Metrics -> docs/expected_baseline_metrics.md
# ---------------------------------------------------------------------------
joined = items_df.merge(
    orders_df[["order_id", "order_date", "customer_id", "channel_id", "order_status"]], on="order_id"
).merge(
    ret_ship_df[["order_id", "order_item_seq", "carrier", "is_on_time", "is_returned", "refund_amount"]],
    on=["order_id", "order_item_seq"],
)
joined["order_dt"] = pd.to_datetime(joined["order_date"])
joined["year"] = joined["order_dt"].dt.year
joined["region"] = joined["customer_id"].map(cust_state_map).map(state_to_region)
non_cancel = joined[joined["order_status"] != "Cancelled"].copy()
delivered = joined[joined["order_status"] == "Delivered"].copy()

net_rev_total = non_cancel["net_sales"].sum()
refund_total = delivered["refund_amount"].sum()
rev_after_refund = net_rev_total - refund_total
cogs_total = non_cancel["cogs"].sum()
freight_total = non_cancel["freight_cost"].sum()
gross_profit = net_rev_total - cogs_total - refund_total
margin_pct = gross_profit / net_rev_total * 100
on_time_pct = delivered["is_on_time"].mean() * 100
return_rate_pct = delivered["is_returned"].mean() * 100

rev_2024 = non_cancel[non_cancel["year"] == 2024]["net_sales"].sum()
rev_2025 = non_cancel[non_cancel["year"] == 2025]["net_sales"].sum()
yoy_pct = (rev_2025 - rev_2024) / rev_2024 * 100

east_be = delivered[(delivered["region"] == "East") & (delivered["carrier"] == "BharatExpress")]
other_del = delivered[~((delivered["region"] == "East") & (delivered["carrier"] == "BharatExpress"))]

docs_dir = BASE_DIR.parent / "docs"
docs_dir.mkdir(parents=True, exist_ok=True)
summary_md = f"""# Expected Baseline Metrics (Ground-Truth Reconciliation)

Use these exact figures to verify your **MySQL staging views**, **Power Query ETL**, and **Power BI DAX measures** match to **0.00% discrepancy**.

| Metric | Expected Value | Scope |
|---|---|---|
| Raw `orders.csv` Rows (with injected duplicates) | {len(orders_with_dups):,} | Before deduplication |
| Clean `orders` Rows (after dedup) | {len(orders_df):,} | All statuses |
| Clean `order_items` Rows | {len(items_df):,} | All line items |
| Non-Cancelled Orders | {non_cancel['order_id'].nunique():,} | Excludes `Cancelled` |
| Total Customers | {len(customers_clean):,} | Unique `customer_id` |
| Total SKUs | {len(products_df):,} | 5 Categories, 15 Sub-Categories |
| Net Sales (Excl. Cancelled) | ₹{net_rev_total:,.2f} | `SUM(net_sales)` |
| 2024 Net Sales | ₹{rev_2024:,.2f} | FY 2024 |
| 2025 Net Sales | ₹{rev_2025:,.2f} | FY 2025 |
| YoY Revenue Growth % | {yoy_pct:.2f}% | 2025 vs 2024 |
| Total Refunds | ₹{refund_total:,.2f} | Delivered returns |
| Revenue After Refunds | ₹{rev_after_refund:,.2f} | `Net Sales - Refunds` |
| Gross Profit (`Net - COGS - Refunds`) | ₹{gross_profit:,.2f} | Excl. Cancelled |
| Gross Margin % | {margin_pct:.2f}% | `Gross Profit / Net Sales` |
| Total Freight Cost | ₹{freight_total:,.2f} | Excl. Cancelled |
| Delivered On-Time SLA % | {on_time_pct:.2f}% | Delivered orders |
| Item Return Rate % | {return_rate_pct:.2f}% | Delivered items |

## Built-In Business Insight to Discover & Present
- **East Region × BharatExpress** On-Time SLA: **{east_be['is_on_time'].mean()*100:.2f}%** vs. **{other_del['is_on_time'].mean()*100:.2f}%** across all other region/carrier pairs.
- **East Region × BharatExpress** Return Rate: **{east_be['is_returned'].mean()*100:.2f}%** vs. **{other_del['is_returned'].mean()*100:.2f}%** elsewhere.
- **Total Target Revenue (2024–2025):** ₹{valid_rev['target_rev'].sum():,.2f}
- **Total Marketing Spend (2024–2025):** ₹{mkt_df['Marketing_Spend'].sum():,.2f}
"""
(docs_dir / "expected_baseline_metrics.md").write_text(summary_md, encoding="utf-8")

print("CommercePulse 360 data generated successfully!")
print(f"Orders (dirty/clean): {len(orders_with_dups)} / {len(orders_df)} | Items: {len(items_df)} | Net Sales: INR {net_rev_total:,.2f} | YoY: {yoy_pct:.2f}%")
