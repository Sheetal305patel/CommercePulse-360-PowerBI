"""
CommercePulse 360 - Generates clean, executive-grade PNG charts from
docs/analysis_summary.json into assets/ for the GitHub README & portfolio.
"""

from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "docs" / "analysis_summary.json"
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

data = json.loads(DATA_JSON.read_text(encoding="utf-8"))

# Executive Light Theme
BG = "#F6F7F9"
CARD = "#FFFFFF"
BLUE = "#1D4ED8"
SLATE = "#64748B"
GREEN = "#107C41"
AMBER = "#D97706"
RED = "#C81E1E"
DARK = "#0F172A"
GRID = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.facecolor": CARD,
        "figure.facecolor": BG,
        "axes.edgecolor": GRID,
        "axes.labelcolor": "#334155",
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "text.color": DARK,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "grid.alpha": 0.8,
    }
)

# ------------------------------------------------------------------
# 1. Executive Overview: Monthly Net Sales 2024 vs 2025 + Regional Target
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.55, 1]})
monthly = data["monthly"]
m24 = [r["net_sales"] / 1e5 for r in monthly if r["Year"] == 2024]
m25 = [r["net_sales"] / 1e5 for r in monthly if r["Year"] == 2025]
month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
x = np.arange(12)

ax1.plot(x, m24, marker="o", color=SLATE, linewidth=2, linestyle="--", label="FY 2024")
ax1.plot(x, m25, marker="o", color=BLUE, linewidth=2.5, label="FY 2025")
ax1.fill_between(x, m24, m25, where=np.array(m25) >= np.array(m24), color=BLUE, alpha=0.08)
ax1.set_xticks(x)
ax1.set_xticklabels(month_labels, fontsize=8.5)
ax1.set_ylabel("Net Sales (INR Lakhs)")
ax1.set_title("Monthly Net Sales: FY 2024 vs FY 2025 (+18.5% YoY)", fontweight="bold", pad=10)
ax1.legend(frameon=True, facecolor=CARD, edgecolor=GRID, loc="upper left")
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

regs = data["regions"][::-1]
r_names = [r["Region"] for r in regs]
r_ach = [r["target_ach_pct"] for r in regs]
r_colors = [GREEN if a >= 100 else (AMBER if a >= 95 else RED) for a in r_ach]
bars = ax2.barh(r_names, r_ach, color=r_colors, height=0.58)
ax2.axvline(100, color=DARK, linestyle="--", linewidth=1.2, label="Target (100%)")
for b, a in zip(bars, r_ach):
    ax2.text(a + 0.6, b.get_y() + b.get_height() / 2, f"{a:.1f}%", va="center", fontsize=8.5, fontweight="bold")
ax2.set_xlim(80, max(r_ach) + 9)
ax2.set_xlabel("Target Achievement %")
ax2.set_title("Regional Actual vs. Target", fontweight="bold", pad=10)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="y", visible=False)

fig.suptitle("CommercePulse 360 — Executive Revenue & Target Pulse", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page1_executive_overview.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 2. KPI Movement: Price vs Volume YoY Waterfall + Discount vs Margin
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.15, 1]})
br = data["bridge_yoy"]
labels = ["FY 2024\nNet Sales", "Volume\nImpact", "Price / Mix\nImpact", "FY 2025\nNet Sales"]
r24 = br["rev_2024"] / 1e7
vol = br["volume_impact"] / 1e7
prc = br["price_impact"] / 1e7
r25 = br["rev_2025"] / 1e7

bottoms = [0, r24, r24 + vol if prc >= 0 else r24 + vol + prc, 0]
heights = [r24, abs(vol), abs(prc), r25]
colors = [SLATE, GREEN if vol >= 0 else RED, GREEN if prc >= 0 else RED, BLUE]
bars = ax1.bar(labels, heights, bottom=bottoms, color=colors, width=0.58, edgecolor=CARD, linewidth=1.2)
vals_text = [f"₹{r24:.2f} Cr", f"{'+' if vol>=0 else '−'}₹{abs(vol)*100:.1f} L", f"{'+' if prc>=0 else '−'}₹{abs(prc)*100:.1f} L", f"₹{r25:.2f} Cr"]
for b, bot, h, txt in zip(bars, bottoms, heights, vals_text):
    ax1.text(b.get_x() + b.get_width() / 2, bot + h + 0.22, txt, ha="center", va="bottom", fontsize=8.5, fontweight="bold")
ax1.set_ylim(0, r25 * 1.18)
ax1.set_ylabel("INR Crores")
ax1.set_title("YoY Revenue Bridge: Volume vs. Price/Mix", fontweight="bold", pad=10)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="x", visible=False)

cats = data["categories"]
disc = [c["discount_pct"] for c in cats]
marg = [c["margin_pct"] for c in cats]
size = [c["net_sales"] / 1e5 * 1.8 for c in cats]
sc = ax2.scatter(disc, marg, s=size, color=BLUE, alpha=0.72, edgecolors=DARK, linewidth=0.9)
offsets = {
    "Electronics": (0, 26),
    "Fashion": (-48, 8),
    "Home & Kitchen": (46, 12),
    "Beauty & Care": (0, 14),
    "Grocery & Staples": (0, 12),
}
for c in cats:
    ax2.annotate(
        f"{c['category']}\n({c['return_pct']:.1f}% ret.)",
        (c["discount_pct"], c["margin_pct"]),
        textcoords="offset points",
        xytext=offsets.get(c["category"], (0, 14)),
        ha="center",
        fontsize=7.8,
        fontweight="semibold",
    )
ax2.set_xlabel("Avg Discount Rate %")
ax2.set_ylabel("Gross Margin % (After Refunds)")
ax2.set_title("Category Margin vs. Discount (Bubble = Sales)", fontweight="bold", pad=10)
ax2.set_ylim(min(marg) - 6, max(marg) + 9)
ax2.set_xlim(min(disc) - 1.2, max(disc) + 1.2)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.suptitle("CommercePulse 360 — KPI Movement & Profitability Drivers", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page2_kpi_movement_bridge.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 3. Customer & Marketing Efficiency: New vs Repeat + Channel ROAS
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.7), gridspec_kw={"width_ratios": [1.45, 1]})
ym_25 = [r for r in monthly if r["Year"] == 2025]
x2 = np.arange(len(ym_25))
new_r = np.array([r["new_cust_rev"] / 1e5 for r in ym_25])
rep_r = np.array([r["repeat_cust_rev"] / 1e5 for r in ym_25])

ax1.bar(x2, rep_r, color=BLUE, width=0.68, label="Repeat Customers")
ax1.bar(x2, new_r, bottom=rep_r, color="#93C5FD", width=0.68, label="New Customers")
ax1.set_xticks(x2)
ax1.set_xticklabels(month_labels, fontsize=8.5)
ax1.set_ylabel("Net Sales (INR Lakhs)")
ax1.set_title("FY 2025 Revenue Mix: New vs. Repeat Buyers", fontweight="bold", pad=10)
ax1.legend(frameon=True, facecolor=CARD, edgecolor=GRID)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="x", visible=False)

chs = data["channels"]
ch_names = [c["channel_name"] for c in chs]
ch_sales = [c["net_sales"] / 1e7 for c in chs]
ch_roas = [c["roas"] for c in chs]
bars = ax2.bar(ch_names, ch_sales, color=[BLUE, "#0F766E", AMBER, SLATE], width=0.58)
for b, r in zip(bars, ch_roas):
    ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.18, f"ROAS\n{r:.1f}x", ha="center", va="bottom", fontsize=8, fontweight="bold")
ax2.set_ylim(0, max(ch_sales) * 1.24)
ax2.set_ylabel("Net Sales (INR Crores)")
ax2.set_title("Channel Net Sales & Marketing ROAS", fontweight="bold", pad=10)
ax2.tick_params(axis="x", labelsize=8.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="x", visible=False)

fig.suptitle("CommercePulse 360 — Retention & Channel Efficiency", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page3_customer_marketing.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 4. Operations SLA Heatmap (Region x Carrier) + Return Reasons
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.7), gridspec_kw={"width_ratios": [1.15, 1]})
cr = data["carrier_region"]
regions_order = ["South", "West", "North", "Central", "East"]
carriers_order = sorted(list({r["carrier"] for r in cr}))
mat = np.zeros((len(regions_order), len(carriers_order)))
for r in cr:
    i = regions_order.index(r["Region"])
    j = carriers_order.index(r["carrier"])
    mat[i, j] = r["sla_pct"]

im = ax1.imshow(mat, cmap="RdYlGn", vmin=35, vmax=85, aspect="auto")
ax1.set_xticks(np.arange(len(carriers_order)))
ax1.set_xticklabels(carriers_order, fontsize=8.5, fontweight="semibold")
ax1.set_yticks(np.arange(len(regions_order)))
ax1.set_yticklabels(regions_order, fontsize=9, fontweight="semibold")
for i in range(len(regions_order)):
    for j in range(len(carriers_order)):
        val = mat[i, j]
        t_col = "white" if val < 46 else DARK
        ax1.text(j, i, f"{val:.1f}%", ha="center", va="center", color=t_col, fontsize=9.5, fontweight="bold")
ax1.set_title("On-Time Delivery SLA % (Region × Carrier)", fontweight="bold", pad=10)
ax1.grid(False)
cbar = fig.colorbar(im, ax=ax1, fraction=0.045, pad=0.04)
cbar.set_label("SLA %")

rr = data["return_reasons"][::-1]
rr_names = [r["return_reason"] for r in rr]
rr_vals = [r["refund_amount"] / 1e5 for r in rr]
bars = ax2.barh(rr_names, rr_vals, color=RED, alpha=0.82, height=0.58)
for b, r in zip(bars, rr):
    ax2.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, f"₹{b.get_width():.1f}L ({r['share_pct']:.0f}%)", va="center", fontsize=8.2, fontweight="bold")
ax2.set_xlim(0, max(rr_vals) * 1.32)
ax2.set_xlabel("Refund Value (INR Lakhs)")
ax2.set_title("Refund Leakage by Return Reason", fontweight="bold", pad=10)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="y", visible=False)

fig.suptitle("CommercePulse 360 — Delivery SLA Bottlenecks & Returns", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page4_ops_sla_heatmap.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 5. Real Measured Model Optimization (Flat Table vs Star Schema)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.6, 4.0))
opt = data["optimization"]
o_labels = ["Denormalized\nFlat CSV", "Normalized\nStar Schema", "Lean Star\n(Unused Cols Dropped)"]
o_vals = [opt["flat_csv_mb"], opt["star_csv_mb"], opt["star_lean_csv_mb"]]
o_colors = [SLATE, BLUE, GREEN]
bars = ax.bar(o_labels, o_vals, color=o_colors, width=0.52)
for b, v, pct in zip(bars, o_vals, [0, opt["flat_to_star_reduction_pct"], opt["flat_to_lean_reduction_pct"]]):
    txt = f"{v:.2f} MB" if pct == 0 else f"{v:.2f} MB\n(−{pct:.1f}%)"
    ax.text(b.get_x() + b.get_width() / 2, v + 0.25, txt, ha="center", va="bottom", fontsize=9, fontweight="bold")
ax.set_ylim(0, max(o_vals) * 1.25)
ax.set_ylabel("Measured CSV Footprint (MB)")
ax.set_title("Measured Data Model Footprint: Flat Table vs. Star Schema", fontweight="bold", pad=12)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(ASSETS / "star_schema_vs_flat.png", dpi=160, bbox_inches="tight")
plt.close(fig)

print("All 5 executive PNG charts saved to:", ASSETS)
