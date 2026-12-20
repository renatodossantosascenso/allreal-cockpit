# Impact model · what earlier identification of vacancy is worth

The cockpit earns money in one way that we can defend: it starts re-letting **before** a tenant moves out. We
keep three numbers apart, because the 13 December deck mixed them.

| Number | Meaning | Value | Status |
| --- | --- | --- | --- |
| Value at stake | Annual rent sitting in vacant space at Allreal | about CHF 7.2m | Estimate: rent CHF 204.0m × 3.4 % ÷ (1 − 3.4 %), assuming the cumulative vacancy rate of 3.4 % is income-based (Allreal 2025 results, cash.ch). Replaces the CHF 8.0m of the 13 and 16 December decks, whose source could not be traced |
| Addressable | Rent on commercial leases that end each year and could be re-let faster | about CHF 25m per year | Derived below from public figures plus one assumption |
| Attributable | Rent kept because the early-warning list starts marketing earlier | CHF 0.6m – 3.1m per year, base CHF 1.7m | Scenario, depends on two behavioural assumptions |

The value at stake is **not** the benefit. Most existing vacancy is structural (location, fit-out, market); the
cockpit makes it visible but does not find it earlier.

## Mechanism

Earlier identification → earlier letting activity → shorter downtime between tenants → higher rental income.

```text
benefit per year = expiring commercial rent per year × share of tenants who leave × days of downtime avoided ÷ 365
```

## Group scale (Allreal)

| Input | Value | Source or assumption |
| --- | --- | --- |
| Rental income 2025 | CHF 204.0m | Allreal 2025 results, reported by cash.ch |
| Commercial share of rent | 66 % | Assumption: proxied by the commercial share of portfolio value (13 Dec deck, p. 3) |
| WAULT | 5.3 years | Allreal presentation, ZKB Swiss Real Estate Conference 2025, figures at 30.06.2025 |
| Expiring commercial rent per year | 204.0 × 66 % ÷ 5.3 ≈ CHF 25.4m | Simplification: expiries spread evenly over the WAULT |

| Scenario | Share of tenants leaving | Days of downtime avoided | Attributable benefit per year |
| --- | --- | --- | --- |
| Low | 30 % | 30 | 25.4m × 0.30 × 30 ÷ 365 ≈ CHF 0.63m |
| Base | 40 % | 60 | 25.4m × 0.40 × 60 ÷ 365 ≈ CHF 1.67m |
| High | 50 % | 90 | 25.4m × 0.50 × 90 ÷ 365 ≈ CHF 3.13m |

Running cost of the system (assumption, to be validated): hosting and maintenance plus about 0.3 FTE data steward,
CHF 100,000 – 150,000 per year. Base case net benefit ≈ CHF 1.5m per year, about 0.8 % of rental income.

## Pilot scale (synthetic data, calculated in the pipeline)

Notebook 03 applies the same formula to the pilot portfolio and writes table `impact_scenarios` to Allreal.db.
At snapshot 31.12.2026, contract rent with notice or lease end within 12 months is CHF 664,000:
low CHF 16,400, base CHF 43,700, high CHF 81,900 per year.

## Pays into the WHY

The WHY is dependable rental cash flow that protects dividend capacity. Every day of downtime avoided is rent
received instead of rent lost, so the benefit lands directly in rent received (input of K02) and reduces K00.

## What we do not claim

* We do not claim the system recovers the CHF 7.2m.
* The 30–90 days and 30–50 % are assumptions. Allreal's own data on downtime between tenants would replace them.
* The commercial share of rent and an even expiry profile are simplifications of public data.
