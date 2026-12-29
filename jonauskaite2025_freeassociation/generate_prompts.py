#!/usr/bin/env python3
"""Generate participant-level LLM prompts for Jonauskaite et al. (2025).

Reads processed_data/exp1.csv through exp7.csv (one per survey language) and
writes a deterministic prompts.jsonl.zip containing one JSONL line per
participant across all 7 languages (1,439 participants total).
"""

from __future__ import annotations

import csv
import json
import zipfile
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "processed_data"
OUTPUT_ZIP = BASE_DIR / "prompts.jsonl.zip"
FIXED_ZIP_DATE = (2025, 1, 1, 0, 0, 0)

EXPERIMENTS: list[tuple[int, str, str]] = [
    (1, "en", "English"),
    (2, "et", "Estonian"),
    (3, "fr", "French"),
    (4, "de", "German"),
    (5, "it", "Italian"),
    (6, "lt", "Lithuanian"),
    (7, "es", "Spanish"),
]


def make_instructions(lang_name: str) -> str:
    """Return verbatim task instructions from Jonauskaite et al. (2025) Sec. 2.5.2."""
    return (
        f"You are completing a free word association survey in {lang_name}. "
        "On the screen, you will see one word after the other. "
        "For each word, please write down the first three words that come to your mind. "
        "For example, you see the word SUN. Then, SKY, YELLOW, and BEAUTIFUL might be "
        "the first words that come to your mind. In that case, you would write these words "
        "into the word field. There are no right or wrong answers, we are interested in "
        "your personal opinion.\n\n"
    )


def main() -> None:
    entries: list[dict] = []

    for exp_idx, lang_code, lang_name in EXPERIMENTS:
        csv_path = PROCESSED_DIR / f"exp{exp_idx}.csv"
        exp_label = f"jonauskaite2025_freeassociation/exp{exp_idx}"

        by_participant: dict[str, list[dict[str, str]]] = defaultdict(list)
        with open(csv_path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                by_participant[row["participant_id"]].append(row)

        instructions = make_instructions(lang_name)

        for pid in sorted(by_participant.keys(), key=lambda x: int(x)):
            trials = sorted(by_participant[pid], key=lambda r: int(r["trial_id"]))
            meta = trials[0]
            lines = [instructions]
            for row in trials:
                stim = row["stimulus"]
                resp = row["response_corrected"].replace("<", "(").replace(">", ")")
                lines.append(
                    f"Trial {row['trial_id']}: Stimulus word: '{stim}'. "
                    f"You write: <<{resp}>>.\n"
                )

            entry: dict = {
                "text": "".join(lines).strip(),
                "experiment": exp_label,
                "participant_id": pid,
                "survey_language": lang_code,
                "first_language": meta["first_language"],
                "country_of_birth": meta["country_of_birth"],
                "country_of_residence": meta["country_of_residence"],
            }
            if meta["age"]:
                entry["age"] = int(meta["age"]) if meta["age"].isdigit() else float(meta["age"])
            if meta["gender"]:
                entry["gender"] = meta["gender"]

            entries.append(entry)

    jsonl_bytes = "".join(
        json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries
    ).encode("utf-8")

    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        info = zipfile.ZipInfo(filename="prompts.jsonl", date_time=FIXED_ZIP_DATE)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        zf.writestr(info, jsonl_bytes)

    max_len = max(len(e["text"]) for e in entries)
    print(
        f"Wrote {len(entries)} participant prompts to {OUTPUT_ZIP.name} "
        f"(max prompt length: {max_len:,} chars)"
    )


if __name__ == "__main__":
    main()
