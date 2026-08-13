# FY2026 Operating Budget, Rolling Forecast & Scenario Plan

A revenue beat can still be a margin miss — this model exists to catch that. It's an FY operating plan for a commercial sales division, built the way FP&A actually works the problem: set a budget, track actuals against it monthly, reforecast the rest of the year off the real run-rate once enough actuals exist, then stress-test that reforecast with Best/Base/Worst scenarios before it goes to leadership.

Available as an Excel model (formula-driven, matches how the business would actually maintain it) and a Python script that reproduces the same forecast and scenario math independently — the two tie out to the dollar.

## What it found

Through August, revenue is running **9.3% ahead of budget** — a new product ramp accelerated faster than planned, with the trailing 3-month growth rate more than triple the original budgeted pace. On its own, that reads as a clean win.

It isn't one. COGS has crept from a budgeted 42.0% of revenue to a trailing run-rate of **46.4%**, and Opex has scaled up alongside the growth. Net effect: full-year operating income reforecasts to **$4.20M, 2.5% below the original $4.31M budget** — despite the top-line beat. The growth is real, but it's arriving at a lower margin than planned, and the model isolates exactly where: COGS inflation outweighs the entire revenue upside.

Scenario planning brackets the range: **$4.0M in the Worst Case, $4.2M Base, $4.3M Best** — even the Best Case, which assumes the COGS trend partially corrects, doesn't fully recover the original budget's margin.

![Budget vs. actual/reforecast revenue, and Operating Income by scenario](rolling_forecast_and_scenarios.png)

## How it's built

**Monthly P&L (Budget vs. Actual)** — 12-month budget compounds a monthly growth rate off a January starting revenue, with a Q4 seasonal step-up. Actuals are entered through the cutoff month; every variance ($ and %) is a live formula, not a static snapshot.

**Rolling Forecast** — the reforecast keeps actuals for the months that have closed and trends the rest off a trailing 3-month run-rate (revenue growth, COGS%, Opex% all measured off the last 3 actual months), rather than just re-running the original budget assumptions forward. That's the difference between a forecast and a re-statement of the plan.

**Scenario Analysis** — Best/Base/Worst Operating Income, computed off adjustable growth and cost-trend levers. The remaining-period revenue for each scenario is computed as a closed-form geometric series rather than iterated month by month, so any lever change recalculates instantly.

**Dashboard** — budget-vs-reforecast revenue trend and Operating Income by scenario, plus the headline KPIs, all linked live to the model.

## Files

| File | Description |
|---|---|
| `FY2026_Operating_Budget_Forecast.xlsx` | Full model — Assumptions, Monthly P&L, Rolling Forecast, Scenario Analysis, Dashboard (all formula-driven, no hardcoded outputs) |
| `rolling_forecast_and_scenarios.py` | Python reproduction of the reforecast and scenario logic, off the same actuals, producing a matplotlib chart |
| `rolling_forecast_and_scenarios.png` | Budget vs. actual/reforecast revenue trend, and Operating Income by scenario |

## Tech stack

Excel (openpyxl-built, formula-driven, LibreOffice-verified) · Python — pandas, numpy, matplotlib
