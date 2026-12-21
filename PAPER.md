# Factory-to-Customer Shipping Route Efficiency Analysis for Nassau Candy Distributor

## Abstract
We analyse 10,194 order lines (2024–2025) from five factories to customers in 59 US states/Canadian provinces. Routes are defined as Factory → State; each is scored on average lead time, variability, volume and delay frequency. Route differences are real and actionable (≈ 160 days between fastest and slowest high-volume routes), geography matters more than ship mode, and ship mode shows almost no effect — a finding that also exposes a data-quality issue we document.

## 1. Data and Cleaning
Fields: order/ship dates, ship mode, customer geography, division, product, sales, units, gross profit, cost. Dates parsed as DD-MM-YYYY; records with unparseable dates, negative lead times or duplicate Row IDs are removed (none found: 0 invalid, 0 negative). Geographic fields trimmed. Each product is mapped to its factory using the brief's Products–Factories table (15 products, 5 factories; coordinates from the brief).
**Data-quality finding:** ship dates fall in 2026–2030, i.e. 904–1,642 days after order dates (mean 1,321). Real-world lead times cannot be this long, so the file appears to have shifted ship dates. We therefore treat lead time as a *relative* index for ranking and comparison, not as literal days. This should be confirmed with the data owner.

## 2. Method
Lead time = Ship Date − Order Date. Route = Factory → State/Province (also Factory → Region). Per route: total shipments, mean lead time, standard deviation, delay frequency (share above the 75th-percentile threshold, 1,638 days, adjustable in the app) and Route Efficiency Score = min–max normalised lead time (100 = fastest). Routes with < 30 orders are excluded from rankings to avoid small-sample noise (58 of 196 routes qualify).

## 3. Results
**Overall.** Mean 1,321, median 1,274 (relative days).
**Factories.** Lot's O' Nuts (5,692 orders) and Wicked Choccy's (4,152) carry 97% of volume, both at ≈1,321. The Other Factory is fastest (1,280, n=100) but low-volume; Sugar Shack slowest (1,340, n=33).
**Most efficient routes (≥30 orders):** Lot's O' Nuts → Virginia (1,229, n=109), Wicked Choccy's → Virginia (1,239, n=106), Lot's O' Nuts → Oregon (1,245), Wicked Choccy's → Ontario (1,249), → Connecticut (1,273).
**Least efficient routes:** Lot's O' Nuts → Connecticut (1,421), Wicked Choccy's → Indiana (1,402), Wicked Choccy's → Tennessee (1,394), Lot's O' Nuts → Tennessee (1,391), Wicked Choccy's → Washington (1,376, n=221 — high volume).
**Geographic bottlenecks (≥50 orders):** slowest states Tennessee (1,391), Indiana (1,381), Washington (1,361; 506 orders — the largest congestion exposure), Connecticut, Maryland. Fastest: Virginia (1,229), Ontario, Utah, Mississippi, Oregon.
**Ship mode.** Standard 1,314 (n=6,120), Second 1,324, Same Day 1,333, First 1,338. Faster-labelled modes are *not* faster, and gross margin is ~66% in every mode, so there is no cost–time trade-off to exploit in this data. This supports the data-quality concern in §1.

## 4. Recommendations
1. Investigate Washington (high volume, slow) and Tennessee/Indiana first; consider re-routing or carrier review.
2. Study Virginia/Oregon lanes as internal benchmarks.
3. Validate ship-date accuracy and ship-mode service levels with the data owner before any contractual decision.
4. Use the dashboard's threshold slider to set an agreed SLA and monitor delay frequency monthly.

## 5. Limitations
Relative (not literal) lead times; factory assignment inferred from product; Canadian provinces appear but are few; no carrier or distance data.

## 6. Dashboard
Streamlit app: route leaderboard, US heatmap with factory markers, ship-mode comparison, state/order drill-down; filters for date, region/state, ship mode and lead-time threshold.
