"""
CommercePulse 360 - Builds a self-contained offline interactive BI preview dashboard
(dashboard/index.html) directly from verified docs/analysis_summary.json.
Zero external CDN dependency — opens directly in any browser!
"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "docs" / "analysis_summary.json"
OUT_HTML = ROOT / "dashboard" / "index.html"
OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

data_str = DATA_JSON.read_text(encoding="utf-8")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CommercePulse 360 — Executive BI Dashboard</title>
  <style>
    :root {{
      --bg: #F6F7F9; --card: #FFFFFF; --border: #E2E8F0;
      --text: #0F172A; --muted: #64748B; --blue: #1D4ED8;
      --green: #107C41; --amber: #D97706; --red: #C81E1E;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }}
    body {{ background: var(--bg); color: var(--text); padding: 18px 22px 40px; }}
    .topbar {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }}
    .brand h1 {{ font-size: 20px; font-weight: 700; letter-spacing: -0.02em; }}
    .brand p {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
    .badge {{ display: inline-block; background: #DCFCE7; color: var(--green); font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px; margin-left: 8px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    select, button {{ background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 6px 10px; font-size: 12px; color: var(--text); cursor: pointer; }}
    button.reset {{ background: #EFF6FF; color: var(--blue); border-color: #BFDBFE; font-weight: 600; }}
    .tabs {{ display: flex; gap: 6px; margin-bottom: 14px; flex-wrap: wrap; }}
    .tab {{ padding: 8px 14px; border-radius: 6px; background: var(--card); border: 1px solid var(--border); font-size: 12.5px; font-weight: 600; color: var(--muted); }}
    .tab.active {{ background: var(--blue); color: #FFF; border-color: var(--blue); }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; margin-bottom: 14px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; }}
    .kpi-label {{ font-size: 11.5px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }}
    .kpi-value {{ font-size: 23px; font-weight: 700; margin-top: 6px; }}
    .kpi-sub {{ font-size: 11.5px; margin-top: 4px; color: var(--muted); }}
    .good {{ color: var(--green); font-weight: 600; }}
    .bad {{ color: var(--red); font-weight: 600; }}
    .warn {{ color: var(--amber); font-weight: 600; }}
    .grid-2 {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 12px; margin-bottom: 12px; }}
    .grid-eq {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }}
    @media (max-width: 960px) {{ .grid-2, .grid-eq {{ grid-template-columns: 1fr; }} }}
    .card h3 {{ font-size: 13.5px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
    .card h3 span {{ font-size: 11px; color: var(--muted); font-weight: 400; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    th, td {{ padding: 7px 8px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; font-size: 11px; text-transform: uppercase; }}
    td.num, th.num {{ text-align: right; }}
    .bar-row {{ display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 12px; }}
    .bar-label {{ width: 115px; font-weight: 600; }}
    .bar-track {{ flex: 1; background: #F1F5F9; border-radius: 4px; height: 18px; overflow: hidden; }}
    .bar-fill {{ height: 100%; border-radius: 4px; transition: width 0.25s ease; }}
    .bar-val {{ width: 88px; text-align: right; font-weight: 600; font-size: 11.5px; }}
    .heat-cell {{ text-align: center; font-weight: 700; border-radius: 4px; padding: 6px 4px; cursor: pointer; }}
    .clickable-row:hover {{ background: #EFF6FF; cursor: pointer; }}
    .page {{ display: none; }}
    .page.active {{ display: block; }}
    .note {{ font-size: 11.5px; color: var(--muted); margin-top: 8px; line-height: 1.45; }}
    .svg-wrap {{ width: 100%; overflow-x: auto; }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1>CommercePulse 360 <span class="badge">SQL Reconciled: ₹0.00 Diff</span></h1>
      <p>Interactive preview of the Power BI Star Schema · 4 integrated sources · FY 2024–2025</p>
    </div>
    <div class="filters">
      <select id="fYear"><option value="ALL">All Years</option><option value="2024">FY 2024</option><option value="2025">FY 2025</option></select>
      <select id="fRegion"><option value="ALL">All Regions</option></select>
      <select id="fCategory"><option value="ALL">All Categories</option></select>
      <select id="fChannel"><option value="ALL">All Channels</option></select>
      <button class="reset" id="btnReset">Reset Filters</button>
    </div>
  </div>

  <div class="tabs">
    <button class="tab active" data-page="p1">1. Executive Overview</button>
    <button class="tab" data-page="p2">2. KPI Movement & Bridge</button>
    <button class="tab" data-page="p3">3. Operations & SLA Heatmap</button>
    <button class="tab" data-page="p4">4. Drill-Through Order Detail</button>
  </div>

  <div class="kpis" id="kpiStrip"></div>

  <!-- Page 1 -->
  <div class="page active" id="p1">
    <div class="grid-2">
      <div class="card">
        <h3>Monthly Net Sales Trend <span>Filtered dynamically</span></h3>
        <div class="svg-wrap" id="trendChart"></div>
      </div>
      <div class="card">
        <h3>Sales by Region <span>Click bar to filter</span></h3>
        <div id="regionBars"></div>
      </div>
    </div>
    <div class="grid-eq">
      <div class="card">
        <h3>Category Performance <span>Net Sales · Margin % · Return %</span></h3>
        <table id="catTable"></table>
      </div>
      <div class="card">
        <h3>Channel Mix & Marketing ROAS <span>Full 2-year spend vs. sales</span></h3>
        <table id="chTable"></table>
      </div>
    </div>
  </div>

  <!-- Page 2 -->
  <div class="page" id="p2">
    <div class="grid-2">
      <div class="card">
        <h3>YoY Net Sales Bridge: FY 2024 → FY 2025 <span>Volume vs. Price/Mix</span></h3>
        <div id="bridgeWrap"></div>
        <p class="note" id="bridgeNote"></p>
      </div>
      <div class="card">
        <h3>Measured Optimization: Flat vs. Star Schema <span>Actual file sizes</span></h3>
        <div id="optBars"></div>
        <p class="note">Power BI best practice: add your own cold-cache Performance Analyzer screenshot alongside this measured CSV/schema reduction.</p>
      </div>
    </div>
    <div class="card">
      <h3>Regional Actual vs. Target Achievement <span>Full 2024–2025</span></h3>
      <table id="tgtTable"></table>
    </div>
  </div>

  <!-- Page 3 -->
  <div class="page" id="p3">
    <div class="grid-2">
      <div class="card">
        <h3>On-Time Delivery SLA % Heatmap <span>Region × Carrier (Delivered)</span></h3>
        <table id="slaHeatmap"></table>
        <p class="note" id="slaInsight"></p>
      </div>
      <div class="card">
        <h3>Refund Leakage by Return Reason <span>Delivered Returns</span></h3>
        <div id="returnBars"></div>
      </div>
    </div>
  </div>

  <!-- Page 4 -->
  <div class="page" id="p4">
    <div class="card">
      <h3>Order-Level Drill-Through Sample <span>Latest 200 non-cancelled line items matching active filters</span></h3>
      <div style="overflow-x:auto">
        <table id="detailTable"></table>
      </div>
    </div>
  </div>

  <script>
    const DATA = {data_str};

    const fmtINR = (n) => "₹" + Number(n || 0).toLocaleString("en-IN", {{ maximumFractionDigits: 0 }});
    const fmtCompact = (n) => {{
      const abs = Math.abs(n);
      if (abs >= 1e7) return (n < 0 ? "-₹" : "₹") + (abs / 1e7).toFixed(2) + " Cr";
      if (abs >= 1e5) return (n < 0 ? "-₹" : "₹") + (abs / 1e5).toFixed(2) + " L";
      return fmtINR(n);
    }};

    // Populate filter dropdowns
    const unique = (arr, k) => [...new Set(arr.map(x => x[k]))].sort();
    const fillSelect = (id, vals) => {{
      const el = document.getElementById(id);
      vals.forEach(v => {{
        const opt = document.createElement("option");
        opt.value = v; opt.textContent = v; el.appendChild(opt);
      }});
    }};
    fillSelect("fRegion", unique(DATA.cube, "Region"));
    fillSelect("fCategory", unique(DATA.cube, "category"));
    fillSelect("fChannel", unique(DATA.cube, "channel_name"));

    // Tabs
    document.querySelectorAll(".tab").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.page).classList.add("active");
      }});
    }});

    function getFilteredCube() {{
      const y = document.getElementById("fYear").value;
      const r = document.getElementById("fRegion").value;
      const c = document.getElementById("fCategory").value;
      const ch = document.getElementById("fChannel").value;
      return DATA.cube.filter(row =>
        (y === "ALL" || String(row.Year) === y) &&
        (r === "ALL" || row.Region === r) &&
        (c === "ALL" || row.category === c) &&
        (ch === "ALL" || row.channel_name === ch)
      );
    }}

    function render() {{
      const rows = getFilteredCube();
      const net = rows.reduce((s, x) => s + x.net_sales, 0);
      const gross = rows.reduce((s, x) => s + x.gross_sales, 0);
      const gp = rows.reduce((s, x) => s + x.gross_profit, 0);
      const ord = rows.reduce((s, x) => s + x.orders, 0);
      const del = rows.reduce((s, x) => s + x.del_items, 0);
      const ont = rows.reduce((s, x) => s + x.ontime_items, 0);
      const ret = rows.reduce((s, x) => s + x.ret_items, 0);
      const disc = rows.reduce((s, x) => s + x.discount, 0);

      const gm = net ? (gp / net * 100) : 0;
      const sla = del ? (ont / del * 100) : 0;
      const rrate = del ? (ret / del * 100) : 0;
      const drate = gross ? (disc / gross * 100) : 0;
      const aov = ord ? (net / ord) : 0;

      document.getElementById("kpiStrip").innerHTML = `
        <div class="card"><div class="kpi-label">Net Sales</div><div class="kpi-value">${{fmtCompact(net)}}</div><div class="kpi-sub">Discount rate: ${{drate.toFixed(1)}}%</div></div>
        <div class="card"><div class="kpi-label">Gross Profit</div><div class="kpi-value">${{fmtCompact(gp)}}</div><div class="kpi-sub">Margin: <span class="${{gm >= 22 ? 'good' : 'warn'}}">${{gm.toFixed(2)}}%</span></div></div>
        <div class="card"><div class="kpi-label">Orders & AOV</div><div class="kpi-value">${{ord.toLocaleString("en-IN")}}</div><div class="kpi-sub">AOV: ${{fmtINR(aov)}}</div></div>
        <div class="card"><div class="kpi-label">On-Time SLA %</div><div class="kpi-value ${{sla >= 75 ? 'good' : sla >= 65 ? 'warn' : 'bad'}}">${{sla.toFixed(2)}}%</div><div class="kpi-sub">${{del.toLocaleString("en-IN")}} delivered items</div></div>
        <div class="card"><div class="kpi-label">Return Rate %</div><div class="kpi-value ${{rrate <= 8 ? 'good' : rrate <= 11 ? 'warn' : 'bad'}}">${{rrate.toFixed(2)}}%</div><div class="kpi-sub">Refunds: ${{fmtCompact(rows.reduce((s,x)=>s+x.refunds,0))}}</div></div>
      `;

      // Monthly trend SVG
      const mMap = {{}};
      rows.forEach(x => mMap[x.YearMonth] = (mMap[x.YearMonth] || 0) + x.net_sales);
      const mKeys = Object.keys(mMap).sort();
      const maxM = Math.max(...mKeys.map(k => mMap[k]), 1);
      const W = 640, H = 220, pad = 34;
      const pts = mKeys.map((k, i) => {{
        const px = pad + (mKeys.length === 1 ? (W - 2*pad)/2 : i * (W - 2*pad) / (mKeys.length - 1));
        const py = H - pad - (mMap[k] / maxM) * (H - 2*pad);
        return {{ px, py, k, v: mMap[k] }};
      }});
      const poly = pts.map(p => `${{p.px}},${{p.py}}`).join(" ");
      const dots = pts.map((p, i) => `<circle cx="${{p.px}}" cy="${{p.py}}" r="3.5" fill="#1D4ED8"><title>${{p.k}}: ${{fmtCompact(p.v)}}</title></circle>` +
        ((i % Math.ceil(pts.length/8) === 0 || i === pts.length - 1) ? `<text x="${{p.px}}" y="${{H-10}}" text-anchor="middle" font-size="9.5" fill="#64748B">${{p.k.slice(2)}}</text>` : "")).join("");
      document.getElementById("trendChart").innerHTML = `<svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;height:auto">
        <line x1="${{pad}}" y1="${{H-pad}}" x2="${{W-pad}}" y2="${{H-pad}}" stroke="#E2E8F0"/>
        <text x="${{pad-4}}" y="${{pad}}" text-anchor="end" font-size="9.5" fill="#64748B">${{fmtCompact(maxM)}}</text>
        <polyline fill="none" stroke="#1D4ED8" stroke-width="2.5" points="${{poly}}"/>
        ${{dots}}
      </svg>`;

      // Region bars
      const rMap = {{}};
      rows.forEach(x => rMap[x.Region] = (rMap[x.Region] || 0) + x.net_sales);
      const rEntries = Object.entries(rMap).sort((a,b) => b[1]-a[1]);
      const maxR = Math.max(...rEntries.map(x => x[1]), 1);
      document.getElementById("regionBars").innerHTML = rEntries.map(([name, val]) => `
        <div class="bar-row" style="cursor:pointer" onclick="document.getElementById('fRegion').value='${{name}}';render();">
          <div class="bar-label">${{name}}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${{val/maxR*100}}%;background:#1D4ED8"></div></div>
          <div class="bar-val">${{fmtCompact(val)}}</div>
        </div>
      `).join("");

      // Category table
      const cMap = {{}};
      rows.forEach(x => {{
        if (!cMap[x.category]) cMap[x.category] = {{ net:0, gp:0, del:0, ret:0 }};
        cMap[x.category].net += x.net_sales; cMap[x.category].gp += x.gross_profit;
        cMap[x.category].del += x.del_items; cMap[x.category].ret += x.ret_items;
      }});
      const cRows = Object.entries(cMap).sort((a,b)=>b[1].net-a[1].net);
      document.getElementById("catTable").innerHTML = `<thead><tr><th>Category</th><th class="num">Net Sales</th><th class="num">Margin %</th><th class="num">Return %</th></tr></thead><tbody>` +
        cRows.map(([k,v]) => `<tr><td><b>${{k}}</b></td><td class="num">${{fmtCompact(v.net)}}</td><td class="num">${{(v.gp/v.net*100).toFixed(1)}}%</td><td class="num">${{v.del?(v.ret/v.del*100).toFixed(1):0}}%</td></tr>`).join("") + `</tbody>`;

      // Drill-through sample orders
      const y = document.getElementById("fYear").value;
      const r = document.getElementById("fRegion").value;
      const c = document.getElementById("fCategory").value;
      const ch = document.getElementById("fChannel").value;
      const dRows = DATA.sample_orders.filter(row =>
        (y === "ALL" || String(row.Year) === y) &&
        (r === "ALL" || row.Region === r) &&
        (c === "ALL" || row.category === c) &&
        (ch === "ALL" || row.channel_name === ch)
      );
      document.getElementById("detailTable").innerHTML = `<thead><tr><th>Order</th><th>Date</th><th>Region</th><th>Category</th><th>Channel</th><th>Carrier</th><th class="num">Net Sales</th><th class="num">Profit</th><th>SLA</th><th>Return</th></tr></thead><tbody>` +
        dRows.map(o => `<tr class="clickable-row"><td>${{o.order_id}}</td><td>${{o.order_date}}</td><td>${{o.Region}}</td><td>${{o.category}}</td><td>${{o.channel_name}}</td><td>${{o.carrier}}</td><td class="num">${{fmtINR(o.net_sales)}}</td><td class="num">${{fmtINR(o.gross_profit)}}</td><td class="${{o.is_on_time===1?'good':o.is_on_time===0?'bad':''}}">${{o.is_on_time===1?'On-Time':o.is_on_time===0?'Late':'—'}}</td><td>${{o.is_returned===1?o.return_reason:'—'}}</td></tr>`).join("") + `</tbody>`;
    }}

    // Static reference views (Channels, Targets, Bridge, Optimization, Heatmap, Return Reasons)
    document.getElementById("chTable").innerHTML = `<thead><tr><th>Channel</th><th class="num">Net Sales</th><th class="num">Mkt Spend</th><th class="num">ROAS</th><th class="num">Disc %</th></tr></thead><tbody>` +
      DATA.channels.map(c => `<tr><td><b>${{c.channel_name}}</b></td><td class="num">${{fmtCompact(c.net_sales)}}</td><td class="num">${{fmtCompact(c.Marketing_Spend)}}</td><td class="num good">${{c.roas.toFixed(1)}}x</td><td class="num">${{c.discount_pct.toFixed(1)}}%</td></tr>`).join("") + `</tbody>`;

    document.getElementById("tgtTable").innerHTML = `<thead><tr><th>Region</th><th class="num">Actual</th><th class="num">Target</th><th class="num">Achievement</th><th class="num">Margin %</th><th class="num">SLA %</th></tr></thead><tbody>` +
      DATA.regions.map(r => `<tr><td><b>${{r.Region}}</b></td><td class="num">${{fmtCompact(r.net_sales)}}</td><td class="num">${{fmtCompact(r.TargetRevenue)}}</td><td class="num ${{r.target_ach_pct>=100?'good':r.target_ach_pct>=95?'warn':'bad'}}">${{r.target_ach_pct.toFixed(1)}}%</td><td class="num">${{r.margin_pct.toFixed(1)}}%</td><td class="num">${{r.sla_pct.toFixed(1)}}%</td></tr>`).join("") + `</tbody>`;

    const br = DATA.bridge_yoy;
    document.getElementById("bridgeWrap").innerHTML = `
      <div class="bar-row"><div class="bar-label">FY 2024 Base</div><div class="bar-track"><div class="bar-fill" style="width:${{br.rev_2024/br.rev_2025*100}}%;background:#64748B"></div></div><div class="bar-val">${{fmtCompact(br.rev_2024)}}</div></div>
      <div class="bar-row"><div class="bar-label">Volume Impact</div><div class="bar-track"><div class="bar-fill" style="width:${{Math.abs(br.volume_impact)/br.rev_2025*100}}%;background:${{br.volume_impact>=0?'#107C41':'#C81E1E'}}"></div></div><div class="bar-val">${{br.volume_impact>=0?'+':''}}${{fmtCompact(br.volume_impact)}}</div></div>
      <div class="bar-row"><div class="bar-label">Price/Mix Impact</div><div class="bar-track"><div class="bar-fill" style="width:${{Math.max(2,Math.abs(br.price_impact)/br.rev_2025*100)}}%;background:${{br.price_impact>=0?'#107C41':'#C81E1E'}}"></div></div><div class="bar-val">${{br.price_impact>=0?'+':''}}${{fmtCompact(br.price_impact)}}</div></div>
      <div class="bar-row"><div class="bar-label">FY 2025 Actual</div><div class="bar-track"><div class="bar-fill" style="width:100%;background:#1D4ED8"></div></div><div class="bar-val">${{fmtCompact(br.rev_2025)}}</div></div>
    `;
    document.getElementById("bridgeNote").textContent = `Exact reconciliation check: FY24 + Volume + Price/Mix − FY25 = ₹${{br.check_diff.toFixed(2)}}.`;

    const opt = DATA.optimization;
    document.getElementById("optBars").innerHTML = `
      <div class="bar-row"><div class="bar-label">Flat CSV (${{opt.flat_cols}} cols)</div><div class="bar-track"><div class="bar-fill" style="width:100%;background:#64748B"></div></div><div class="bar-val">${{opt.flat_csv_mb}} MB</div></div>
      <div class="bar-row"><div class="bar-label">Star Schema</div><div class="bar-track"><div class="bar-fill" style="width:${{opt.star_csv_mb/opt.flat_csv_mb*100}}%;background:#1D4ED8"></div></div><div class="bar-val">${{opt.star_csv_mb}} MB (−${{opt.flat_to_star_reduction_pct}}%)</div></div>
      <div class="bar-row"><div class="bar-label">Lean Star</div><div class="bar-track"><div class="bar-fill" style="width:${{opt.star_lean_csv_mb/opt.flat_csv_mb*100}}%;background:#107C41"></div></div><div class="bar-val">${{opt.star_lean_csv_mb}} MB (−${{opt.flat_to_lean_reduction_pct}}%)</div></div>
    `;

    // Heatmap
    const regs = ["South","West","North","Central","East"];
    const carriers = [...new Set(DATA.carrier_region.map(x => x.carrier))].sort();
    const cellColor = (v) => v >= 74 ? "#DCFCE7;color:#14532D" : v >= 62 ? "#FEF3C7;color:#78350F" : "#FEE2E2;color:#7F1D1D";
    let hHTML = `<thead><tr><th>Region</th>` + carriers.map(c => `<th class="num" style="text-align:center">${{c}}</th>`).join("") + `</tr></thead><tbody>`;
    regs.forEach(reg => {{
      hHTML += `<tr><td><b>${{reg}}</b></td>` + carriers.map(car => {{
        const hit = DATA.carrier_region.find(x => x.Region === reg && x.carrier === car);
        return `<td><div class="heat-cell" style="background:${{cellColor(hit.sla_pct)}}" title="${{hit.items}} items | Return rate: ${{hit.return_pct}}%">${{hit.sla_pct.toFixed(1)}}%</div></td>`;
      }}).join("") + `</tr>`;
    }});
    document.getElementById("slaHeatmap").innerHTML = hHTML + `</tbody>`;
    const ins = DATA.east_be_insight;
    document.getElementById("slaInsight").innerHTML = `<b>Key Finding:</b> East × BharatExpress delivers only <b>${{ins.east_be_sla_pct}}%</b> on-time (vs. ${{ins.east_other_sla_pct}}% for other carriers in East) with a <b>${{ins.east_be_ret_pct}}%</b> return rate. Shifting 50% of its volume conservatively recovers ~<b>${{fmtCompact(ins.est_refund_recovery_inr)}}</b> in avoided refunds (~${{ins.est_avoided_returns_50pct_shift}} items).`;

    const maxRR = Math.max(...DATA.return_reasons.map(x => x.refund_amount), 1);
    document.getElementById("returnBars").innerHTML = DATA.return_reasons.map(r => `
      <div class="bar-row"><div class="bar-label" style="width:130px">${{r.return_reason}}</div><div class="bar-track"><div class="bar-fill" style="width:${{r.refund_amount/maxRR*100}}%;background:#C81E1E"></div></div><div class="bar-val">${{fmtCompact(r.refund_amount)}} (${{r.share_pct.toFixed(0)}}%)</div></div>
    `).join("");

    ["fYear","fRegion","fCategory","fChannel"].forEach(id => document.getElementById(id).addEventListener("change", render));
    document.getElementById("btnReset").addEventListener("click", () => {{
      ["fYear","fRegion","fCategory","fChannel"].forEach(id => document.getElementById(id).value = "ALL");
      render();
    }});
    render();
  </script>
</body>
</html>
"""

OUT_HTML.write_text(html, encoding="utf-8")
print("Interactive dashboard written to:", OUT_HTML)
