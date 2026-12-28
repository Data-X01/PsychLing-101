#!/usr/bin/env python3
"""Preprocess SpaVerb-LD (Perez-Sanchez et al., 2025) trial-level data.

Reads ``original_data/SpaVerb-LD_raw_database.csv`` and writes standardized
trial-level data to ``processed_data/exp1.csv`` using canonical column names
from the PsychLing-101 CODEBOOK.

All 248,871 trials distributed in the authors' raw database are retained
without applying additional RT trimming or outlier exclusions.
"""

from __future__ import annotations

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "original_data" / "SpaVerb-LD_raw_database.csv"
OUTPUT_DIR = BASE_DIR / "processed_data"
OUTPUT_FILE = OUTPUT_DIR / "exp1.csv"

EXPECTED_TRIALS = 248_871
TIMEOUT_RAW_RT = -1500

LAB_MAP = {
    "UMU": "University of Murcia",
    "OVI": "University of Oviedo",
}
GENDER_MAP = {
    "W": "woman",
    "M": "man",
}
HAND_MAP = {
    "R": "right",
    "L": "left",
}
NATIVE_MAP = {
    "1": "European Spanish",
    "2": "American Spanish",
}

OUTPUT_COLUMNS = [
    "participant_id",
    "lab",
    "age",
    "gender",
    "handedness",
    "first_language",
    "session_id",
    "phase_id",
    "trial_id",
    "stimulus",
    "stimulus_type",
    "response",
    "accuracy",
    "rt",
    "is_timeout",
]


def derive_response(stimulus_type: str, accuracy: int, is_timeout: int) -> str:
    """Recover two-choice lexical decision response from lexicality and accuracy."""
    if is_timeout:
        return ""
    if stimulus_type == "word":
        return "word" if accuracy == 1 else "nonword"
    if stimulus_type == "pseudoword":
        return "nonword" if accuracy == 1 else "word"
    raise ValueError(f"Unexpected stimulus_type: {stimulus_type!r}")


def preprocess() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing raw data file: {INPUT_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows_out: list[dict[str, object]] = []
    participants: set[str] = set()
    sessions: set[str] = set()

    with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=2):
            participant_id = row["participant"].strip()
            prefix = participant_id[:3]
            if prefix not in LAB_MAP:
                raise ValueError(f"Row {row_idx}: unknown participant prefix in {participant_id!r}")

            gender_raw = row["gender"].strip()
            hand_raw = row["hand"].strip()
            native_raw = row["native"].strip()
            stimulus_type = row["item_type"].strip()
            stimulus = row["item"].strip()

            age = int(row["age"])
            phase_id = int(row["block"])
            session_id = row["part_block"].strip()
            trial_id = int(row["item_id"])
            accuracy = int(row["ACC"])
            raw_rt = int(row["RT"])

            if accuracy not in (0, 1):
                raise ValueError(f"Row {row_idx}: invalid accuracy {accuracy}")
            if raw_rt > 0 and accuracy != 1:
                raise ValueError(f"Row {row_idx}: positive RT {raw_rt} with ACC={accuracy}")
            if raw_rt < 0 and accuracy != 0:
                raise ValueError(f"Row {row_idx}: negative RT {raw_rt} with ACC={accuracy}")
            if raw_rt == 0:
                raise ValueError(f"Row {row_idx}: unexpected zero RT")

            is_timeout = 1 if raw_rt == TIMEOUT_RAW_RT else 0
            rt = abs(raw_rt)
            response = derive_response(stimulus_type, accuracy, is_timeout)

            participants.add(participant_id)
            sessions.add(session_id)

            rows_out.append(
                {
                    "participant_id": participant_id,
                    "lab": LAB_MAP[prefix],
                    "age": age,
                    "gender": GENDER_MAP[gender_raw],
                    "handedness": HAND_MAP[hand_raw],
                    "first_language": NATIVE_MAP[native_raw],
                    "session_id": session_id,
                    "phase_id": phase_id,
                    "trial_id": trial_id,
                    "stimulus": stimulus,
                    "stimulus_type": stimulus_type,
                    "response": response,
                    "accuracy": accuracy,
                    "rt": rt,
                    "is_timeout": is_timeout,
                }
            )

    if len(rows_out) != EXPECTED_TRIALS:
        raise AssertionError(f"Expected {EXPECTED_TRIALS} trials, found {len(rows_out)}")

    # Preserve deterministic ordering grouped by participant, block, and item_id.
    # The raw CSV does not contain original randomized presentation order.
    rows_out.sort(key=lambda r: (r["participant_id"], r["phase_id"], r["trial_id"]))

    with OUTPUT_FILE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows_out)

    print(
        f"Preprocessing complete: {len(rows_out):,} trials, "
        f"{len(participants)} participants, {len(sessions)} sessions -> {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    preprocess()
