#!/usr/bin/env python3
"""
Tool: ROI Calculator
Skill: Quoting & Pricing
Description:
    Computes the Consultant's Math for a single automation opportunity.
    Returns: Direct Manual Cost, Opportunity Pivot, Total Annualized Value,
             Recommended Project Fee (10X Rule), and Stability Insurance range.

Usage:
    python roi_calculator.py \
        --hours-per-day 3 \
        --salary-per-hour 25 \
        --revenue-rate-per-hour 80 \
        --work-days-per-year 240 \
        --stability-insurance-pct 0.15

Output (stdout, JSON):
    {
        "direct_manual_cost": 18000,
        "freed_hours_per_year": 720,
        "opportunity_pivot": 57600,
        "total_annualized_value": 75600,
        "recommended_fee": 7560,
        "stability_insurance_low": 756,
        "stability_insurance_high": 1890,
        "stability_insurance_pct_used": 0.15
    }
"""

import argparse
import json
import sys


def calculate_roi(
    hours_per_day: float,
    salary_per_hour: float,
    revenue_rate_per_hour: float,
    work_days_per_year: int = 240,
    stability_insurance_pct: float = 0.15,
    recovered_sales_per_year: float = 0.0,
) -> dict:
    freed_hours_per_year = hours_per_day * work_days_per_year

    direct_manual_cost = freed_hours_per_year * salary_per_hour
    opportunity_pivot = freed_hours_per_year * revenue_rate_per_hour
    
    conservative_annual_value = direct_manual_cost + opportunity_pivot
    optimistic_annual_value = conservative_annual_value + recovered_sales_per_year

    recommended_fee = conservative_annual_value / 10

    # Stability Insurance: 10–25% of project fee per month
    stability_low = recommended_fee * 0.10
    stability_high = recommended_fee * 0.25
    stability_recommended = recommended_fee * stability_insurance_pct

    return {
        "direct_manual_cost": round(direct_manual_cost, 2),
        "freed_hours_per_year": round(freed_hours_per_year, 2),
        "opportunity_pivot": round(opportunity_pivot, 2),
        "recovered_sales": round(recovered_sales_per_year, 2),
        "total_annualized_value_conservative": round(conservative_annual_value, 2),
        "total_annualized_value_optimistic": round(optimistic_annual_value, 2),
        "recommended_fee": round(recommended_fee, 2),
        "stability_insurance_low_monthly": round(stability_low, 2),
        "stability_insurance_high_monthly": round(stability_high, 2),
        "stability_insurance_recommended_monthly": round(stability_recommended, 2),
        "stability_insurance_pct_used": stability_insurance_pct,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Consultant's Math ROI Calculator — Sales Engine Agent"
    )
    parser.add_argument(
        "--hours-per-day",
        type=float,
        required=True,
        help="Hours per day the role spends on the manual task being automated.",
    )
    parser.add_argument(
        "--salary-per-hour",
        type=float,
        required=True,
        help="Fully-loaded hourly cost of the role performing the task (USD).",
    )
    parser.add_argument(
        "--revenue-rate-per-hour",
        type=float,
        required=True,
        help="Hourly rate at which the role generates revenue when unblocked (USD).",
    )
    parser.add_argument(
        "--work-days-per-year",
        type=int,
        default=240,
        help="Working days per year (default: 240).",
    )
    parser.add_argument(
        "--stability-insurance-pct",
        type=float,
        default=0.15,
        help="Stability insurance percentage of project fee per month (default: 0.15 = 15%%).",
    )
    parser.add_argument(
        "--recovered-sales-per-year",
        type=float,
        default=0.0,
        help="Estimated annualized revenue from recovering previously lost opportunities.",
    )

    args = parser.parse_args()

    # --- Input validation ---
    errors = []
    if args.hours_per_day < 0:
        errors.append("--hours-per-day must be >= 0.")
    if args.salary_per_hour < 0:
        errors.append("--salary-per-hour must be >= 0.")
    if args.revenue_rate_per_hour < 0:
        errors.append("--revenue-rate-per-hour must be >= 0.")
    if args.recovered_sales_per_year < 0:
        errors.append("--recovered-sales-per-year must be >= 0.")
    if args.work_days_per_year <= 0:
        errors.append("--work-days-per-year must be > 0.")
    if not (0.0 <= args.stability_insurance_pct <= 1.0):
        errors.append("--stability-insurance-pct must be between 0.0 and 1.0.")
    if errors:
        for e in errors:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.hours_per_day == 0:
        print("Warning: --hours-per-day is 0. All values will be zero.", file=sys.stderr)

    result = calculate_roi(
        hours_per_day=args.hours_per_day,
        salary_per_hour=args.salary_per_hour,
        revenue_rate_per_hour=args.revenue_rate_per_hour,
        work_days_per_year=args.work_days_per_year,
        stability_insurance_pct=args.stability_insurance_pct,
        recovered_sales_per_year=args.recovered_sales_per_year,
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
