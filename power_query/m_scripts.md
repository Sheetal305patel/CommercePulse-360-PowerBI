# Power Query (M) Transformation Scripts — CommercePulse 360

Organize your Power Query Navigator into **two groups**:
1. `01_Staging` (**Enable Load = OFF** for raw staging queries where merged into dimensions/facts)
2. `02_DataModel` (**Enable Load = ON** — clean star schema tables only!)

Create one parameter first so you can swap local paths easily:
- Parameter name: `pDataRoot` (Text) → e.g. `C:\Users\sheet\.gemini\antigravity\scratch\commercepulse-360-powerbi\data`

---

## 1. `Dim_Date` (Dedicated Calendar Table + Holiday Join)
```powerquery
let
    StartDate = #date(2024, 1, 1),
    EndDate = #date(2025, 12, 31),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    BaseTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    ChangedType = Table.TransformColumnTypes(BaseTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(ChangedType, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddYear, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddMonthNum = Table.AddColumn(AddQuarter, "MonthNumber", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonthNum, "MonthName", each Date.ToText([Date], "MMM"), type text),
    AddYearMonth = Table.AddColumn(AddMonthName, "YearMonth", each Date.ToText([Date], "yyyy-MM"), type text),
    AddYearMonthSort = Table.AddColumn(AddYearMonth, "YearMonthSort", each [Year] * 100 + [MonthNumber], Int64.Type),
    AddDayName = Table.AddColumn(AddYearMonthSort, "DayName", each Date.DayOfWeekName([Date]), type text),
    AddIsWeekend = Table.AddColumn(AddDayName, "IsWeekend", each if Date.DayOfWeek([Date], Day.Monday) >= 5 then "Weekend" else "Weekday", type text),
    // Merge Holiday Reference CSV (Source 4)
    HolidaysRaw = Csv.Document(File.Contents(pDataRoot & "\source_reference\holiday_calendar.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    HolidaysPromoted = Table.PromoteHeaders(HolidaysRaw, [PromoteAllScalars=true]),
    HolidaysTyped = Table.TransformColumnTypes(HolidaysPromoted, {{"holiday_date", type date}}),
    Merged = Table.NestedJoin(AddIsWeekend, {"Date"}, HolidaysTyped, {"holiday_date"}, "Holiday", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "Holiday", {"holiday_name", "holiday_type"}, {"HolidayName", "HolidayType"}),
    AddIsHoliday = Table.AddColumn(Expanded, "IsHoliday", each if [HolidayName] <> null then 1 else 0, Int64.Type)
in
    AddIsHoliday
```
*(In Model View: **Mark as Date Table** using `Date`; set `MonthName` → Sort by Column `MonthNumber`; `YearMonth` → Sort by `YearMonthSort`.)*

---

## 2. `Fact_Targets` (Excel Wide-Format → **Unpivot Other Columns**)
```powerquery
let
    Source = Excel.Workbook(File.Contents(pDataRoot & "\source_excel\Targets_and_Marketing.xlsx"), null, true),
    TargetsSheet = Source{[Item="Monthly_Targets", Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(TargetsSheet, [PromoteAllScalars=true]),
    Unpivoted = Table.UnpivotOtherColumns(PromotedHeaders, {"Region"}, "YearMonthText", "TargetRevenue"),
    AddTargetDate = Table.AddColumn(Unpivoted, "TargetMonth", each Date.FromText([YearMonthText] & "-01"), type date),
    ChangedType = Table.TransformColumnTypes(AddTargetDate, {
        {"Region", type text},
        {"TargetRevenue", Currency.Type}
    }),
    RemovedHelper = Table.RemoveColumns(ChangedType, {"YearMonthText"})
in
    RemovedHelper
```

---

## 3. `Fact_MarketingSpend` (Excel Sheet Import)
```powerquery
let
    Source = Excel.Workbook(File.Contents(pDataRoot & "\source_excel\Targets_and_Marketing.xlsx"), null, true),
    MktSheet = Source{[Item="Marketing_Spend", Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(MktSheet, [PromoteAllScalars=true]),
    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {
        {"Month", type date},
        {"Channel", type text},
        {"Campaign_Type", type text},
        {"Marketing_Spend", Currency.Type},
        {"Impressions", Int64.Type},
        {"Clicks", Int64.Type}
    })
in
    ChangedType
```

---

## 4. `stg_ReturnsShipping` (Folder Combine — All 8 Quarterly CSVs Auto-Ingest!)
```powerquery
let
    Source = Folder.Files(pDataRoot & "\source_folder_returns_shipping"),
    FilteredCSVs = Table.SelectRows(Source, each Text.Lower([Extension]) = ".csv"),
    ReadFiles = Table.AddColumn(FilteredCSVs, "Parsed", each Table.PromoteHeaders(Csv.Document([Content], [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true])),
    KeepParsed = Table.SelectColumns(ReadFiles, {"Name", "Parsed"}),
    Combined = Table.Combine(KeepParsed[Parsed]),
    ChangedType = Table.TransformColumnTypes(Combined, {
        {"order_id", type text},
        {"order_item_seq", Int64.Type},
        {"carrier", type text},
        {"promised_date", type date},
        {"actual_delivery_date", type date},
        {"is_on_time", Int64.Type},
        {"is_returned", Int64.Type},
        {"return_reason", type text},
        {"refund_amount", Currency.Type}
    })
in
    ChangedType
```

---

## 5. `Dim_Customer` (Trim + Proper Case + Region Lookup Merge)
```powerquery
let
    // Swap Csv.Document(...) with MySQL.Database("localhost", "commercepulse_dw"){[Schema="commercepulse_dw", Item="vw_stg_customers"]}[Data] when connected to MySQL
    RawCust = Table.PromoteHeaders(Csv.Document(File.Contents(pDataRoot & "\source_mysql\customers.csv"), [Delimiter=",", Encoding=65001]), [PromoteAllScalars=true]),
    CleanText = Table.TransformColumns(RawCust, {
        {"customer_id", Text.Trim, type text},
        {"segment", Text.Trim, type text},
        {"state", each Text.Proper(Text.Trim(_)), type text},
        {"city", each Text.Proper(Text.Trim(_)), type text}
    }),
    ChangedType = Table.TransformColumnTypes(CleanText, {{"signup_date", type date}}),
    // Merge Reference state_region_mapping.csv
    RefRaw = Table.PromoteHeaders(Csv.Document(File.Contents(pDataRoot & "\source_reference\state_region_mapping.csv"), [Delimiter=",", Encoding=65001]), [PromoteAllScalars=true]),
    MergedRegion = Table.NestedJoin(ChangedType, {"state"}, RefRaw, {"state"}, "Geo", JoinKind.LeftOuter),
    ExpandedRegion = Table.ExpandTableColumn(MergedRegion, "Geo", {"region", "tier"}, {"Region", "CityTier"})
in
    ExpandedRegion
```

---

## 6. `DQ_Exceptions_Orders` (Duplicate & Null Audit Query)
Keep a tiny audit table showing how many duplicates/nulls were caught — recruiters love this!
```powerquery
let
    RawOrders = Table.PromoteHeaders(Csv.Document(File.Contents(pDataRoot & "\source_mysql\orders.csv"), [Delimiter=",", Encoding=65001]), [PromoteAllScalars=true]),
    Grouped = Table.Group(RawOrders, {"order_id"}, {{"RowCount", each Table.RowCount(_), Int64.Type}}),
    DuplicatesOnly = Table.SelectRows(Grouped, each [RowCount] > 1)
in
    DuplicatesOnly
```

---

## Query Folding Verification Checklist (When Using MySQL)
1. Right-click each applied step on SQL-backed queries (`vw_stg_orders_dedup`, `vw_stg_order_items`, `vw_stg_customers`, `vw_stg_products`).
2. Confirm **"View Native Query"** is **enabled** (black, clickable) for filter, rename, select-column, and type-change steps.
3. Put non-foldable transforms (custom text formatting, merging external CSV/Excel lookups) **after** all SQL filtering/column removal steps!
4. Capture a screenshot of **"View Native Query"** and save it in `assets/query_folding_proof.png` for your GitHub README.
