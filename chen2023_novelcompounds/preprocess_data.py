#!/usr/bin/env python3
"""Preprocess Chen, Poeppel, & Zuanazzi (2023) novel noun-noun compound diathesis data.

Reads unmodified OSF CSVs from original_data/ and writes standardized CSVs:
- processed_data/exp1.csv: Study 1 (interpretation choice across 205 novel compounds, 58 participants)
- processed_data/exp2.csv: Study 2 (interpretation choice + interpretation time across 108 compounds, 68 participants)
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ORIGINAL_DIR = BASE_DIR / "original_data"
PROCESSED_DIR = BASE_DIR / "processed_data"


def decode_response(raw_value: str) -> str:
    """Map raw response codes to human-readable canonical labels."""
    val = " ".join(raw_value.strip().split())
    if val == "0":
        return "passive"
    if val == "1":
        return "active"
    if val == "no sensible interpretation":
        return "no sensible interpretation"
    return f"other: {val}"


def process_study1() -> tuple[int, int]:
    """Convert Study 1 raw trial data into processed_data/exp1.csv."""
    src = ORIGINAL_DIR / "study1_data_novel_compound_diathesis.csv"
    dst = PROCESSED_DIR / "exp1.csv"

    by_participant: dict[str, list[dict[str, str]]] = defaultdict(list)
    with open(src, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pid = row["participant_anon"].strip()
            by_participant[pid].append(row)

    fieldnames = [
        "participant_id",
        "trial_id",
        "stimulus",
        "constituent_1",
        "constituent_2",
        "condition",
        "response",
    ]
    n_rows = 0
    with open(dst, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for pid in sorted(by_participant):
            for trial_idx, row in enumerate(by_participant[pid], start=1):
                writer.writerow(
                    {
                        "participant_id": pid,
                        "trial_id": trial_idx,
                        "stimulus": row["word"].strip(),
                        "constituent_1": row["modifier"].strip(),
                        "constituent_2": row["head"].strip(),
                        "condition": row["agentivity"].strip(),
                        "response": decode_response(row["response"]),
                    }
                )
                n_rows += 1
    return len(by_participant), n_rows


def process_study2() -> tuple[int, int]:
    """Convert Study 2 raw trial data into processed_data/exp2.csv."""
    src = ORIGINAL_DIR / "study2_data_novel_compound_diathesis.csv"
    dst = PROCESSED_DIR / "exp2.csv"

    by_participant: dict[str, list[dict[str, str]]] = defaultdict(list)
    with open(src, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pid = row["participant_anon"].strip()
            by_participant[pid].append(row)

    fieldnames = [
        "participant_id",
        "trial_id",
        "stimulus",
        "constituent_1",
        "constituent_2",
        "condition",
        "response",
        "rt",
    ]
    n_rows = 0
    with open(dst, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for pid in sorted(by_participant):
            for trial_idx, row in enumerate(by_participant[pid], start=1):
                rt_val = f"{float(row['IT']):.1f}"
                writer.writerow(
                    {
                        "participant_id": pid,
                        "trial_id": trial_idx,
                        "stimulus": row["word"].strip(),
                        "constituent_1": row["modifier"].strip(),
                        "constituent_2": row["head"].strip(),
                        "condition": row["agentivity"].strip(),
                        "response": decode_response(row["response"]),
                        "rt": rt_val,
                    }
                )
                n_rows += 1
    return len(by_participant), n_rows


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    n_p1, n_r1 = process_study1()
    n_p2, n_r2 = process_study2()
    print(f"exp1.csv: {n_p1} participants, {n_r1} trials")
    print(f"exp2.csv: {n_p2} participants, {n_r2} trials")


if __name__ == "__main__":
    main()
