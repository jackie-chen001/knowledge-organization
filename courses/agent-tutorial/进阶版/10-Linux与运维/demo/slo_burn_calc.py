#!/usr/bin/env python3
"""SLO error-budget / burn-rate helper (standard library).

Examples:
    python3 slo_burn_calc.py --slo 99.9 --window-days 30 --bad 9 --valid 10000
    python3 slo_burn_calc.py --slo 99.9 --window-days 30 --error-rate 2.0
"""

from __future__ import annotations

import argparse


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--slo", type=float, default=99.9, help="SLO percent, e.g. 99.9")
    p.add_argument("--window-days", type=float, default=30)
    p.add_argument("--bad", type=float, default=None, help="bad events in observed window")
    p.add_argument("--valid", type=float, default=None, help="valid events in observed window")
    p.add_argument("--error-rate", type=float, default=None, help="observed error rate percent")
    args = p.parse_args()

    slo = args.slo
    error_budget_pct = 100.0 - slo
    budget_minutes = args.window_days * 24 * 60 * error_budget_pct / 100.0
    print(f"SLO {slo}% over {args.window_days:g} days")
    print(f"  error budget: {error_budget_pct:g}%  ≈ {budget_minutes:.2f} minutes")
    print(f"  burn rate 1.0 means budget exhausted in {args.window_days:g} days at constant errors")

    observed_pct = args.error_rate
    if observed_pct is None and args.bad is not None and args.valid:
        observed_pct = 100.0 * args.bad / args.valid
    if observed_pct is None:
        print("\nProvide --error-rate or --bad/--valid to compute burn rate.")
        return

    burn_rate = observed_pct / error_budget_pct if error_budget_pct > 0 else float("inf")
    hours_to_exhaust = (args.window_days * 24) / burn_rate if burn_rate > 0 else float("inf")
    print(f"  observed error rate: {observed_pct:g}%")
    print(f"  burn rate: {burn_rate:.2f}x")
    print(f"  at this rate, budget exhausted in ~{hours_to_exhaust:.2f} hours")
    if burn_rate >= 14.4:
        print("  => fast burn: page (multi-window alert recommended)")
    elif burn_rate >= 6:
        print("  => medium burn: page/ticket depending on window")
    elif burn_rate >= 1:
        print("  => slow burn: ticket")
    else:
        print("  => within budget")


if __name__ == "__main__":
    main()
