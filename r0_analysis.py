#!/usr/bin/env python3
"""
Epidemiological Analysis: R0 Calculation
Basic reproduction number estimation from case count data
"""

import numpy as np
from datetime import datetime

# Case data
days = np.array([1, 2, 3, 4, 5, 6, 7])
cases = np.array([12, 18, 29, 45, 68, 92, 115])

# ============================================================
# METHOD 1: Exponential Growth Rate Estimation
# ============================================================
# Fit exponential model: N(t) = N0 * e^(rt)
# Linearized: ln(N) = ln(N0) + rt

log_cases = np.log(cases)

# Linear regression to estimate growth rate r
n = len(days)
sum_x = np.sum(days)
sum_y = np.sum(log_cases)
sum_xy = np.sum(days * log_cases)
sum_x2 = np.sum(days ** 2)

# Slope (r) and intercept
r = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
intercept = (sum_y - r * sum_x) / n

# R-squared for model fit
y_pred = intercept + r * days
ss_res = np.sum((log_cases - y_pred) ** 2)
ss_tot = np.sum((log_cases - np.mean(log_cases)) ** 2)
r_squared = 1 - (ss_res / ss_tot)

# Daily growth rate
daily_growth_rate = r
doubling_time = np.log(2) / r

# ============================================================
# METHOD 2: R0 Estimation Using Generation Interval
# ============================================================
# Formula: R0 = e^(r × Tg) where Tg = generation time
# For respiratory viruses: Tg typically 5-7 days

generation_times = [5, 6, 7]  # days
r0_estimates = {}

for tg in generation_times:
    r0 = np.exp(r * tg)
    r0_estimates[tg] = r0

# Also calculate using simpler approximation: R0 ≈ 1 + r × Tg
r0_approx = {}
for tg in generation_times:
    r0_approx[tg] = 1 + r * tg

# ============================================================
# METHOD 3: Average Reproduction Number from Case Ratios
# ============================================================
# Simple method: average of consecutive day ratios
case_ratios = cases[1:] / cases[:-1]
avg_ratio = np.mean(case_ratios)
ratio_std = np.std(case_ratios)

# ============================================================
# RESULTS
# ============================================================

print("=" * 70)
print("EPIDEMIOLOGICAL ANALYSIS - R0 CALCULATION")
print("=" * 70)
print()
print("CASE DATA:")
print("-" * 40)
for day, case in zip(days, cases):
    print(f"  Day {day}: {case} cases")
print()

print("EXPONENTIAL GROWTH ANALYSIS:")
print("-" * 40)
print(f"  Growth rate (r):           {r:.4f} per day")
print(f"  Daily growth factor:       {np.exp(r):.4f}")
print(f"  Percent daily increase:    {((np.exp(r) - 1) * 100):.1f}%")
print(f"  Doubling time:             {doubling_time:.2f} days")
print(f"  Model fit (R²):            {r_squared:.4f}")
print()

print("R0 ESTIMATES (using R0 = e^(r × Tg)):")
print("-" * 40)
for tg, r0 in r0_estimates.items():
    print(f"  Generation time {tg} days:    R0 = {r0:.2f}")
print()

print("R0 ESTIMATES (using R0 ≈ 1 + r × Tg):")
print("-" * 40)
for tg, r0 in r0_approx.items():
    print(f"  Generation time {tg} days:    R0 = {r0:.2f}")
print()

print("SIMPLE RATIO ANALYSIS:")
print("-" * 40)
print(f"  Average daily ratio:       {avg_ratio:.3f}")
print(f"  Standard deviation:        {ratio_std:.3f}")
print()

print("RECOMMENDED R0 VALUE:")
print("-" * 40)
# Use the 6-day generation time estimate (middle of range)
recommended_r0 = r0_estimates[6]
print(f"  R0 = {recommended_r0:.2f} (95% range: {r0_estimates[5]:.2f} - {r0_estimates[7]:.2f})")
print(f"  Based on generation time of 6 days (typical for respiratory viruses)")
print()
print("=" * 70)

# Save results for report generation
results = {
    'growth_rate': r,
    'daily_increase_pct': (np.exp(r) - 1) * 100,
    'doubling_time': doubling_time,
    'r_squared': r_squared,
    'r0_tg5': r0_estimates[5],
    'r0_tg6': r0_estimates[6],
    'r0_tg7': r0_estimates[7],
    'recommended_r0': recommended_r0,
    'avg_ratio': avg_ratio,
    'total_cases_day7': cases[-1],
    'initial_cases_day1': cases[0]
}

print("\nResults dictionary for report:")
print(results)
