#!/usr/bin/env python3
"""
Tool: Wave Prioritizer
Skill: System Analysis & Spec Definition (Phase 3: Roadmap Prioritization)
Description:
    Scores and ranks multiple automation opportunity epics by ROI potential
    to determine Wave 1 (highest ROI, lowest risk) vs Waves 2-3.

    Each epic is scored on three dimensions:
        - ROI Score    (1–5): Estimated annualized value relative to others.
        - Risk Score   (1–5): Implementation complexity/risk (5 = lowest risk).
        - Urgency      (1–5): Client's expressed priority level.
    Final score = (ROI × 0.50) + (Risk × 0.30) + (Urgency × 0.20)

Usage:
    python wave_prioritizer.py --epics '[
        {"name": "Invoice Processing", "roi": 5, "risk": 4, "urgency": 5},
        {"name": "Lead Qualification", "roi": 4, "risk": 3, "urgency": 3},
        {"name": "Reporting Automation", "roi": 3, "risk": 5, "urgency": 2}
    ]'

Output (stdout, JSON):
    [
        {"name": "Invoice Processing", "score": 4.7, "wave": 1},
        {"name": "Lead Qualification", "score": 3.5, "wave": 2},
        {"name": "Reporting Automation", "score": 3.1, "wave": 3}
    ]

Weights rationale:
    ROI is the primary driver (50%) — aligns with the 10X Rule.
    Risk is the secondary gating factor (30%) — avoids over-promising on Wave 1.
    Urgency is a tiebreaker (20%) — reflects what the client cares about most.
"""

import argparse
import json
import sys

ROI_WEIGHT = 0.50
RISK_WEIGHT = 0.30
URGENCY_WEIGHT = 0.20


def score_epic(epic: dict) -> float:
    return (
        epic["roi"] * ROI_WEIGHT
        + epic["risk"] * RISK_WEIGHT
        + epic["urgency"] * URGENCY_WEIGHT
    )


def assign_waves(scored: list) -> list:
    """
    Wave assignment:
        Wave 1: top scorer (the '300 Customers' answer)
        Wave 2: second scorer
        Wave 3+: remaining
    """
    for i, epic in enumerate(scored):
        if i == 0:
            epic["wave"] = 1
        elif i == 1:
            epic["wave"] = 2
        else:
            epic["wave"] = 3
    return scored


def main():
    parser = argparse.ArgumentParser(
        description="Wave Prioritizer — Sales Engine Agent (Spec Definition skill)"
    )
    parser.add_argument(
        "--epics",
        type=str,
        required=True,
        help=(
            'JSON array of epics. Each epic must have: '
            '"name" (str), "roi" (1-5), "risk" (1-5), "urgency" (1-5). '
            'roi: estimated annualized value relative to other epics. '
            'risk: implementation complexity where 5 = lowest risk. '
            'urgency: client expressed priority where 5 = most urgent.'
        ),
    )

    args = parser.parse_args()

    try:
        epics = json.loads(args.epics)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON for --epics: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(epics, list):
        print("Error: --epics must be a JSON array.", file=sys.stderr)
        sys.exit(1)

    if len(epics) == 0:
        print("Error: --epics array is empty. Provide at least one epic.", file=sys.stderr)
        sys.exit(1)

    required_keys = {"name", "roi", "risk", "urgency"}
    for i, epic in enumerate(epics):
        missing = required_keys - epic.keys()
        if missing:
            print(f"Error: Epic #{i} is missing keys: {missing}", file=sys.stderr)
            sys.exit(1)
        for key in ("roi", "risk", "urgency"):
            if not (1 <= epic[key] <= 5):
                print(
                    f"Error: Epic '{epic['name']}' — '{key}' must be between 1 and 5.",
                    file=sys.stderr,
                )
                sys.exit(1)

    # Score and sort descending
    scored = sorted(
        [{"name": e["name"], "roi": e["roi"], "risk": e["risk"], "urgency": e["urgency"],
          "score": round(score_epic(e), 2)} for e in epics],
        key=lambda x: x["score"],
        reverse=True,
    )

    result = assign_waves(scored)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
