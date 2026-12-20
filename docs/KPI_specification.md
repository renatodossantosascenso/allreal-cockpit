# KPI specification · Allreal Group 1

Generated from table `kpi_definitions` in Allreal.db (snapshot 2026-12-31). The cockpit reads the same table, so the formula on screen is the formula calculated in `03_curated.ipynb`.

## KPI tree

```text
WHY  Dependable rental cash flows that protect dividend capacity
└─ K00 Rent at risk, 24 months (CHF/yr)                      overarching KPI
   ├─ K00A Vacant rent potential = Σ vacant m² × market rent/m² (by use)
   │     ├─ vacant m²            ← BIM net area of rentable rooms (R1) × occupancy = Vacant (R2)
   │     └─ market rent/m²       ← benchmark per building and use (R3)
   └─ K00B Expiring rent 24 m = Σ rent/m² × lease area of leases with notice or end ≤ 24 m   (leading)
         ├─ lease end, notice     ← rent roll (R2)
         ├─ rent/m²               ← rent roll (R2)
         └─ lease area            ← rent roll (R2); BIM area (R1) if missing
Goal 01 Letting   K01 Commercial vacancy rate = vacant m² ÷ rentable m²        (vacant m² shared with K00A)
                       └─ rentable m² ← Σ rentable IfcSpace NetFloorArea (R1)
Goal 02 Returns   K02 Cash-on-cash yield = Σ(rent received − opex − capex − debt service) ÷ Σ(asset cost − debt)
                       └─ all six inputs ← finance ledger per building (R2)
Goal 03 Quality   K03 Reconciled let-area coverage = reconciled let m² ÷ let m²
                       ├─ let m²            ← BIM area (R1) × occupancy = Occupied (R2)
                       └─ reconciled let m² ← let m² where |lease area (R2) − BIM area (R1)| ≤ 0.5 m²
```

How the goal KPIs connect to the overarching KPI: K00A is K01's numerator (vacant m²) priced at market rent, so lowering K01 lowers K00. K00B is the part of rent received (K02's first input) that can disappear within 24 months. K03 measures whether the lease areas behind rent and K02 can be trusted; it looks only at let area, so it cannot mirror K01 (checked in notebook 03 and gate rule Q08).

Portfolio values are always sums of numerators divided by sums of denominators (gate rule Q07), never averages of building percentages.

## Specification cards

### K00 · Rent at risk, 24 months

| Field | Content |
| --- | --- |
| Level | Overarching KPI |
| Goal | Dependable rental cash flow (WHY) |
| Question | How much annual rent is lost now or can be lost within 24 months if we do not act? |
| Formula | vacant m² × market rent per m² (by use) + contract rent of leases with notice or ending within 24 months |
| Unit | CHF/yr |
| Target | – |
| Value at 2026-12-31 (portfolio) | CHF 1,257,460 |
| Data points and rings | BIM net area (R1) · occupancy, lease end, notice, rent per m² (R2) · market rent by use (R3) |
| Decision | Which building and unit get letting effort first |
| Decider | Head of Real Estate |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K00A · Vacant rent potential

| Field | Content |
| --- | --- |
| Level | Driver of K00 |
| Goal | Letting |
| Question | What would vacant space earn at market rent? |
| Formula | Σ vacant unit BIM m² × market rent per m² of its use |
| Unit | CHF/yr |
| Target | – |
| Value at 2026-12-31 (portfolio) | CHF 203,800 |
| Data points and rings | BIM net area (R1) · occupancy (R2) · market rent (R3) |
| Decision | Re-let as is, refurbish, convert or sell |
| Decider | Asset manager |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K00B · Expiring rent, 24 months

| Field | Content |
| --- | --- |
| Level | Driver of K00 · leading |
| Goal | Letting |
| Question | Which contract rent ends or has been given notice within 24 months? |
| Formula | Σ rent per m² × lease area (BIM area if missing) of leases with notice or lease end ≤ snapshot + 24 months |
| Unit | CHF/yr |
| Target | – |
| Value at 2026-12-31 (portfolio) | CHF 1,053,660 |
| Data points and rings | Lease end, notice date, rent per m², lease area (R2) · BIM area (R1) |
| Decision | Start renewal talks or re-letting before the unit is empty |
| Decider | Asset manager |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K01 · Commercial vacancy rate (area)

| Field | Content |
| --- | --- |
| Level | Goal KPI |
| Goal | 01 Letting |
| Question | Is commercial vacancy falling towards the target? |
| Formula | vacant rentable commercial m² ÷ rentable commercial m² × 100 |
| Unit | % |
| Target | <= 3 by 2028-12-31 |
| Value at 2026-12-31 (portfolio) | 8.29 % |
| Data points and rings | BIM net area, use, rentable flag (R1) · occupancy (R2) |
| Decision | Re-let, refurbish, convert or sell vacant space |
| Decider | Head of Real Estate; Investment Committee for sales |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K01F · Financial vacancy rate

| Field | Content |
| --- | --- |
| Level | Comparison only |
| Goal | 01 Letting |
| Question | How does our area-based rate compare with an income-based rate? |
| Formula | vacant rent potential ÷ (contract rent of occupied units + vacant rent potential) × 100 |
| Unit | % |
| Target | – |
| Value at 2026-12-31 (portfolio) | 7.89 % |
| Data points and rings | as K00A and K00B |
| Decision | None: comparison with reported definitions |
| Decider | – |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K02 · Cash-on-cash yield

| Field | Content |
| --- | --- |
| Level | Goal KPI |
| Goal | 02 Returns |
| Question | Does each building earn its cash hurdle on equity? |
| Formula | Σ (rent received − cash opex − capex − debt service) ÷ Σ (asset cost − debt balance) × 100 |
| Unit | % |
| Target | >= 3.5 by 2028-12-31 |
| Value at 2026-12-31 (portfolio) | 6.76 % |
| Data points and rings | Rent received, opex, capex, debt service, asset cost, debt balance (R2) |
| Decision | Hold, invest, refinance or sell |
| Decider | CFO and Investment Committee |
| Rhythm | Quarterly; at investment review |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

### K03 · Reconciled let-area coverage

| Field | Content |
| --- | --- |
| Level | Goal KPI |
| Goal | 03 Data quality |
| Question | Can we trust the lease areas behind rent and yield? |
| Formula | let m² whose lease area matches BIM area within 0.5 m² ÷ let m² × 100 (vacant units excluded) |
| Unit | % |
| Target | >= 95 by 2028-12-31 |
| Value at 2026-12-31 (portfolio) | 98.04 % |
| Data points and rings | BIM net area (R1) · lease area, occupancy (R2) |
| Decision | Correct the lease or the model before reporting |
| Decider | BIM lead and property management |
| Rhythm | Monthly close |
| Calculated in | 03_curated.ipynb → kpi_results / kpi_history |

## Targets

All targets and dates are student proposals for the class case (Homework 2), not Allreal guidance. K02's 3.5 % is a floor: it must exceed the cost of debt (Allreal reported an average rate of 1.13 %, Annual Report 2025) with a margin for vacancy and capex risk. In the synthetic pilot every building clears it; the KPI matters when a refurbishment or a long vacancy pushes a building below the floor.
