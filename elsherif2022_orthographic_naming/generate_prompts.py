#!/usr/bin/env python3
"""Generate participant-level LLM prompts for Elsherif, Frisson, & Wheeldon (2022).

Reads ``processed_data/exp1.csv`` and writes ``prompts.jsonl.zip``, containing
one deterministic JSONL record per participant (84 participants x 320 trials in
recorded presentation order).

Design choices
--------------
- **Masked priming convention**: Following standard masked-priming instructions
  and the PsychLing-101 ``adelman2014_formpriming`` convention, the participant
  instructions describe the visible sequence (forward hash mask followed by an
  uppercase target string to read aloud) without disclosing the brief masked
  prime.
- **One-to-one trial/RT alignment**: Every trial contains exactly one
  ``<<...>>`` response marker matching the corresponding entry in the ``rt``
  metadata list:
  - ``<<TARGET>>`` when the participant named the target accurately
    (``accuracy == 1``);
  - ``<<error>>`` when ``accuracy == 0`` with a recorded voice onset
    (``is_invalid == 0``);
  - ``<<nothing>>`` when ``accuracy == 0`` and no voice onset was recorded
    (``is_invalid == 1``, ``RT == 0``; ``rt`` entry stored as ``None``).
- **Byte-identical reproducibility**: Fixed ZIP entry metadata ensures
  identical SHA-256 checksums across repeated runs.
"""

from __future__ import annotations

import csv
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "processed_data" / "exp1.csv"
ZIP_FILE = BASE_DIR / "prompts.jsonl.zip"
JSONL_NAME = "prompts.jsonl"

EXPERIMENT = "elsherif2022_orthographic_naming/exp1"
CHAR_LIMIT = 100_000  # scripts/validate_submission.py limit

INSTRUCTION = (
    "In this experiment you will see English letter strings presented one at a "
    "time in uppercase in the centre of the screen, each preceded briefly by a "
    "row of hash marks (####). Half of the letter strings are real English "
    "words and half are pronounceable pseudowords. Your task is to read each "
    "letter string aloud into the microphone as quickly and as accurately as "
    "possible. The experiment consists of 8 blocks of 40 trials each (320 "
    "trials in total), with short breaks between blocks."
)

ANGLE_RE = re.compile(r"<<([^>]*)>>")


def build_prompt(participant_id: str, trials: list[dict[str, str]]) -> dict[str, object]:
    """Render one participant's 320 naming trials as a PsychLing-101 JSONL record."""
    trials_sorted = sorted(trials, key=lambda r: int(r["trial_order"]))
    lines: list[str] = [INSTRUCTION]
    rts: list[int | None] = []

    current_block: str | None = None
    for row in trials_sorted:
        block = row["phase_id"]
        if block != current_block:
            lines.append("")
            lines.append(f"Block {block}:")
            current_block = block

        stimulus = row["stimulus"]
        acc = int(row["accuracy"])
        rt_val = int(row["rt"])
        is_invalid = int(row["is_invalid"])

        if acc == 1:
            lines.append(f"Stimulus: {stimulus}. You say <<{stimulus}>>.")
        elif is_invalid == 1:
            lines.append(f"Stimulus: {stimulus}. You say <<nothing>>.")
        else:
            lines.append(f"Stimulus: {stimulus}. You produce an <<error>>.")

        rts.append(None if is_invalid == 1 else rt_val)

    text = "\n".join(lines) + "\n"

    # Strict local invariant checks
    markers = ANGLE_RE.findall(text)
    assert len(markers) == len(trials_sorted) == len(rts), (
        f"Marker/RT mismatch for participant {participant_id}: "
        f"{len(markers)} markers vs {len(trials_sorted)} trials"
    )
    cleaned = ANGLE_RE.sub("", text)
    assert "<" not in cleaned and ">" not in cleaned, (
        f"Stray angle bracket in prompt for participant {participant_id}"
    )
    assert len(text) <= CHAR_LIMIT, (
        f"Prompt for participant {participant_id} exceeds {CHAR_LIMIT} chars ({len(text)})"
    )

    return {
        "text": text,
        "experiment": EXPERIMENT,
        "participant_id": participant_id,
        "rt": rts,
    }


def main() -> None:
    """Generate deterministic prompts.jsonl.zip from processed_data/exp1.csv."""
    by_participant: dict[str, list[dict[str, str]]] = defaultdict(list)
    with INPUT_FILE.open("r", encoding="utf-8", newline="") as fin:
        for row in csv.DictReader(fin):
            by_participant[row["participant_id"]].append(row)

    ordered_pids = sorted(by_participant.keys(), key=int)
    jsonl_lines = [
        json.dumps(build_prompt(pid, by_participant[pid]), ensure_ascii=False)
        for pid in ordered_pids
    ]
    payload = ("\n".join(jsonl_lines) + "\n").encode("utf-8")

    info = zipfile.ZipInfo(filename=JSONL_NAME, date_time=(2025, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    with zipfile.ZipFile(ZIP_FILE, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(info, payload)

    print(
        f"Wrote {len(ordered_pids)} participant prompts "
        f"({sum(len(v) for v in by_participant.values()):,} trials) to {ZIP_FILE}"
    )


if __name__ == "__main__":
    main()
