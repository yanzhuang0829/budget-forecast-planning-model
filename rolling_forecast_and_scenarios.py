"""
FY2026 Operating Budget — Rolling Forecast & Scenario Planning
================================================================
Python companion to FY2026_Operating_Budget_Forecast.xlsx.

Reproduces the same rolling-forecast and scenario-planning logic as the
Excel model, driven off the same actuals, so the two artifacts tie out
exactly. Produces a chart (budget vs. actual/reforecast revenue) and a
printed scenario summary.

Method
------
1. Budget: compounds a flat monthly growth rate off a Jan starting
   revenue, with a seasonal multiplier applied in Nov/Dec.
2. Actuals: known through the cutoff month (August).
3. Rolling forecast: for the remaining months, revenue grows at the
   trailing 3-month CAGR (Jun-Aug); COGS% and Opex% are held at their
   trailing 3-month average run-rate.
4. Scenarios: Best/Base/Worst apply a growth-rate and COGS% delta to the
   remaining four months, computed in closed form via a geometric-series
   sum rather than iterating month by month.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------
# Assumptions (mirrors the Assumptions tab in the Excel workbook)
# ---------------------------------------------------------------------
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
          "Sep", "Oct", "Nov", "Dec"]

START_REVENUE = 850_000
MONTHLY_GROWTH = 0.015
Q4_UPLIFT = 0.10
COGS_PCT_BUDGET = 0.42
MARKETING_PCT = 0.08
SGA_PCT = 0.08
RD_FIXED = 40_000
CUTOFF_MONTH = 8          # August — last month of actuals
TREND_WINDOW = 3          # months used for the trailing run-rate

BEST_GROWTH_DELTA = 0.02
WORST_GROWTH_DELTA = -0.03
BEST_COGS_DELTA = -0.01
WORST_COGS_DELTA = 0.02

# Actuals, Jan-Aug (mirrors the blue "Actual" cells in the workbook)
revenue_actual = [812_000, 835_000, 861_000, 895_000, 948_000,
                   1_005_000, 1_048_000, 1_102_000]
cogs_actual = [358_000, 368_000, 384_000, 403_000, 432_000,
               463_000, 487_000, 515_000]
opex_actual = [165_000, 170_000, 176_000, 182_000, 195_000,
               206_000, 215_000, 226_000]

# ---------------------------------------------------------------------
# 1. Build the original budget
# ---------------------------------------------------------------------
budget_revenue = [START_REVENUE]
for i in range(1, 12):
    rev = budget_revenue[-1] * (1 + MONTHLY_GROWTH)
    if i in (10, 11):  # Nov, Dec (0-indexed)
        rev *= (1 + Q4_UPLIFT)
    budget_revenue.append(rev)

budget_cogs = [r * COGS_PCT_BUDGET for r in budget_revenue]
budget_opex = [r * (MARKETING_PCT + SGA_PCT) + RD_FIXED for r in budget_revenue]
budget_oi = [r - c - o for r, c, o in zip(budget_revenue, budget_cogs, budget_opex)]

# ---------------------------------------------------------------------
# 2. Trailing 3-month run-rate (Jun-Aug) and rolling reforecast
# ---------------------------------------------------------------------
trailing_growth = (revenue_actual[7] / revenue_actual[5]) ** (1 / 2) - 1
trailing_cogs_pct = np.mean([cogs_actual[i] / revenue_actual[i] for i in (5, 6, 7)])
trailing_opex_pct = np.mean([opex_actual[i] / revenue_actual[i] for i in (5, 6, 7)])

reforecast_revenue = list(revenue_actual)
for _ in range(4):  # Sep, Oct, Nov, Dec
    reforecast_revenue.append(reforecast_revenue[-1] * (1 + trailing_growth))

reforecast_cogs = list(cogs_actual) + [r * trailing_cogs_pct for r in reforecast_revenue[8:]]
reforecast_opex = list(opex_actual) + [r * trailing_opex_pct for r in reforecast_revenue[8:]]
reforecast_oi = [r - c - o for r, c, o in
                  zip(reforecast_revenue, reforecast_cogs, reforecast_opex)]

# ---------------------------------------------------------------------
# 3. Scenario planning (closed-form geometric-series sum for Sep-Dec)
# ---------------------------------------------------------------------
def remaining_period_revenue(aug_actual, growth_rate, n_months=4):
    if growth_rate == 0:
        return aug_actual * n_months
    return aug_actual * (1 + growth_rate) * ((1 + growth_rate) ** n_months - 1) / growth_rate


def run_scenario(growth_delta, cogs_delta):
    g = trailing_growth + growth_delta
    cogs_pct = trailing_cogs_pct + cogs_delta
    ytd_revenue = sum(revenue_actual)
    ytd_cogs = sum(cogs_actual)
    ytd_opex = sum(opex_actual)

    remaining_revenue = remaining_period_revenue(revenue_actual[-1], g)
    remaining_cogs = remaining_revenue * cogs_pct
    remaining_opex = remaining_revenue * trailing_opex_pct  # held constant across scenarios

    fy_revenue = ytd_revenue + remaining_revenue
    fy_cogs = ytd_cogs + remaining_cogs
    fy_opex = ytd_opex + remaining_opex
    fy_oi = fy_revenue - fy_cogs - fy_opex
    return {
        "growth_rate": g,
        "cogs_pct": cogs_pct,
        "fy_revenue": fy_revenue,
        "fy_oi": fy_oi,
        "fy_margin": fy_oi / fy_revenue,
    }


scenarios = {
    "Worst Case": run_scenario(WORST_GROWTH_DELTA, WORST_COGS_DELTA),
    "Base Case": run_scenario(0, 0),
    "Best Case": run_scenario(BEST_GROWTH_DELTA, BEST_COGS_DELTA),
}

fy_budget_revenue = sum(budget_revenue)
fy_budget_oi = sum(budget_oi)

# ---------------------------------------------------------------------
# 4. Report
# ---------------------------------------------------------------------
print("Trailing 3-month monthly revenue growth rate: {:.2%}".format(trailing_growth))
print("Trailing COGS % of revenue:                    {:.2%}".format(trailing_cogs_pct))
print("Trailing Opex % of revenue:                     {:.2%}".format(trailing_opex_pct))
print()
print("FY Budget Revenue:            ${:,.0f}".format(fy_budget_revenue))
print("FY Reforecast Revenue (Base): ${:,.0f}  ({:+.1%} vs. budget)".format(
    sum(reforecast_revenue), (sum(reforecast_revenue) - fy_budget_revenue) / fy_budget_revenue))
print("FY Budget Operating Income:            ${:,.0f}".format(fy_budget_oi))
print("FY Reforecast Operating Income (Base): ${:,.0f}  ({:+.1%} vs. budget)".format(
    sum(reforecast_oi), (sum(reforecast_oi) - fy_budget_oi) / fy_budget_oi))
print()
print("Scenario summary:")
for name, s in scenarios.items():
    print("  {:<11s} FY Revenue ${:>12,.0f}   FY Op. Income ${:>11,.0f}   Margin {:.1%}".format(
        name, s["fy_revenue"], s["fy_oi"], s["fy_margin"]))

# ---------------------------------------------------------------------
# 5. Chart
# ---------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

ax = axes[0]
ax.plot(MONTHS, budget_revenue, label="Original Budget", color="#1F4E78", linewidth=2)
ax.plot(MONTHS, reforecast_revenue, label="Actual + Reforecast", color="#C00000", linewidth=2)
ax.axvline(CUTOFF_MONTH - 1 + 0.5, color="gray", linestyle="--", linewidth=1)
ax.text(CUTOFF_MONTH - 1 + 0.6, min(budget_revenue), "Actuals cutoff", fontsize=8, color="gray")
ax.set_title("Monthly Revenue — Budget vs. Actual/Reforecast")
ax.set_ylabel("Revenue ($)")
ax.legend()
ax.grid(alpha=0.3)

ax2 = axes[1]
names = list(scenarios.keys())
values = [scenarios[n]["fy_oi"] for n in names]
bars = ax2.bar(names, values, color=["#C00000", "#1F4E78", "#548235"])
ax2.axhline(fy_budget_oi, color="black", linestyle="--", linewidth=1, label="Original Budget")
ax2.set_title("FY Operating Income by Scenario")
ax2.set_ylabel("Operating Income ($)")
ax2.legend()
ax2.grid(alpha=0.3, axis="y")

plt.tight_layout()
plt.savefig("rolling_forecast_and_scenarios.png", dpi=150)
print("\nSaved chart: rolling_forecast_and_scenarios.png")
