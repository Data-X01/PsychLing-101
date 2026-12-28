#!/usr/bin/env python3
"""Preprocess raw trial-level naming data from Elsherif, Frisson, & Wheeldon (2022).

Reads ``original_data/namingmaster.csv`` (CC BY 4.0, OSF https://osf.io/efq5b/)
and writes ``processed_data/exp1.csv`` with canonical PsychLing-101 CODEBOOK
columns, preserving all 26,880 raw trials across 84 neurotypical adult
participants (320 trials per participant) in their recorded presentation order.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_FILE = BASE_DIR / "original_data" / "namingmaster.csv"
OUT_DIR = BASE_DIR / "processed_data"
OUT_FILE = OUT_DIR / "exp1.csv"

FIELDNAMES = [
    "participant_id",
    "phase_id",
    "list",
    "trial_order",
    "trial_id",
    "repetition",
    "prime",
    "stimulus",
    "stimulus_type",
    "stimulus_length",
    "condition",
    "response",
    "accuracy",
    "rt",
    "is_invalid",
]

TARGET_TYPE_MAP = {"1": "word", "2": "pseudoword"}
PRIME_TYPE_MAP = {"1": "word", "-1": "pseudoword"}
NHD_MAP = {"1": "dense", "-1": "sparse"}
REL_MAP = {"1": "related", "-1": "unrelated"}


def preprocess() -> None:
    """Convert raw OSF CSV into standardized processed_data/exp1.csv."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with RAW_FILE.open("r", encoding="utf-8-sig", newline="") as fin:
        raw_rows = list(csv.DictReader(fin))

    # Sort deterministically by participant and original presentation trial_no (1..320)
    raw_rows.sort(key=lambda r: (int(r["Subject"]), int(r["trial_no"])))

    seen_items: dict[str, set[str]] = defaultdict(set)
    out_rows: list[dict[str, object]] = []

    for row in raw_rows:
        pid = row["Subject"].strip()
        block_no = int(row["block_no"])
        p_block = int(row["P_Block"])
        trial_no = int(row["trial_no"])
        item_id = row["item"].strip()
        prime = row["prime"].strip()
        stimulus = row["target"].strip()
        stimulus_type = TARGET_TYPE_MAP[row["targettype"].strip()]
        prime_type = PRIME_TYPE_MAP[row["primetype"].strip()]
        nhd = NHD_MAP[row["NHD"].strip()]
        rel = REL_MAP[row["relatedness"].strip()]
        accuracy = int(row["accuracy"])
        rt_val = int(round(float(row["RT"])))
        is_invalid = 1 if rt_val == 0 else 0

        rep = 1 if item_id in seen_items[pid] else 0
        seen_items[pid].add(item_id)

        condition = f"nhd={nhd};prime={prime_type};rel={rel}"
        response = stimulus if accuracy == 1 else ""

        out_rows.append(
            {
                "participant_id": pid,
                "phase_id": block_no,
                "list": p_block,
                "trial_order": trial_no - 1,
                "trial_id": item_id,
                "repetition": rep,
                "prime": prime,
                "stimulus": stimulus,
                "stimulus_type": stimulus_type,
                "stimulus_length": len(stimulus),
                "condition": condition,
                "response": response,
                "accuracy": accuracy,
                "rt": rt_val,
                "is_invalid": is_invalid,
            }
        )

    assert len(out_rows) == 26_880, f"Expected 26,880 rows, got {len(out_rows)}"

    with OUT_FILE.open("w", encoding="utf-8", newline="\n") as fout:
        writer = csv.DictWriter(fout, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"Wrote {len(out_rows):,} rows to {OUT_FILE}")


if __name__ == "__main__":
    preprocess()
