#!/usr/bin/env python3
"""Generate participant-level LLM prompts for Chen, Poeppel, & Zuanazzi (2023).

Produces deterministic prompts.jsonl.zip containing prompts.jsonl with:
- Study 1 (chen2023_novelcompounds/exp1): 58 participants, 205 novel compounds each
- Study 2 (chen2023_novelcompounds/exp2): 68 participants, up to 108 novel compounds each, with per-trial RTs

Discrete option labels are deterministically randomized per participant, and the
display order of the active vs. passive interpretations alternates randomly across
trials, matching the experimental protocol in Chen et al. (2023).
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import string
import zipfile
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "processed_data"
OUTPUT_ZIP = BASE_DIR / "prompts.jsonl.zip"
FIXED_ZIP_DATE = (2025, 1, 1, 0, 0, 0)


def participant_rng(experiment: str, participant_id: str) -> random.Random:
    """Create a deterministic RNG seeded by experiment and participant ID."""
    digest = hashlib.sha256(f"{experiment}:{participant_id}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def build_exp_prompts(csv_path: Path, exp_label: str, include_rt: bool) -> list[dict]:
    """Build JSONL prompt entries for one experiment CSV."""
    by_participant: dict[str, list[dict[str, str]]] = defaultdict(list)
    with open(csv_path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            by_participant[row["participant_id"]].append(row)

    entries: list[dict] = []
    for pid in sorted(by_participant):
        trials = sorted(by_participant[pid], key=lambda r: int(r["trial_id"]))
        rng = participant_rng(exp_label, pid)

        if include_rt:
            # Study 2 retained active/passive choice trials after excluding
            # 'no sensible interpretation' and 'other' responses in the published CSV.
            key_active, key_passive, key_none, key_other = rng.sample(string.ascii_uppercase, 4)
            instructions = (
                "In this task, you will read novel English two-word noun-noun compounds "
                "(for example, 'doctor charity'). On each trial, read the compound for 2 seconds, "
                "click 'continue', and select the interpretation that best matches its meaning:\n"
                f"- Option {key_active}: '[head] that focuses on [modifier]' (active interpretation)\n"
                f"- Option {key_passive}: '[head] that is managed by [modifier]' (passive interpretation)\n"
                f"- Option {key_none}: 'this compound does not have a sensible interpretation'\n"
                f"- Option {key_other}: 'other' (and type your own interpretation)\n"
                "The presentation order of the active and passive options alternates randomly across trials.\n\n"
            )
        else:
            key_active, key_passive, key_none, key_other = rng.sample(string.ascii_uppercase, 4)
            instructions = (
                "In this task, you will read novel English two-word noun-noun compounds "
                "(for example, 'doctor charity'). On each trial, choose the interpretation that "
                "best matches the meaning of the compound from the four options shown:\n"
                f"- Option {key_active}: '[head] that focuses on [modifier]' (active interpretation)\n"
                f"- Option {key_passive}: '[head] that is managed by [modifier]' (passive interpretation)\n"
                f"- Option {key_none}: 'this compound does not have a sensible interpretation'\n"
                f"- Option {key_other}: 'other' (if chosen, type your own interpretation)\n"
                "The presentation order of the active and passive options alternates randomly across trials.\n\n"
            )

        lines = [instructions]
        rt_list: list[float] = []

        for row in trials:
            trial_id = int(row["trial_id"])
            compound = row["stimulus"]
            modifier = row["constituent_1"]
            head = row["constituent_2"]
            resp = row["response"]

            opt_active = f"[{key_active}] '{head} that focuses on {modifier}'"
            opt_passive = f"[{key_passive}] '{head} that is managed by {modifier}'"
            if rng.random() < 0.5:
                main_opts = f"{opt_active} | {opt_passive}"
            else:
                main_opts = f"{opt_passive} | {opt_active}"

            opt_line = (
                f"Trial {trial_id}: Compound: '{compound}'. "
                f"Options: {main_opts} | "
                f"[{key_none}] 'this compound does not have a sensible interpretation' | "
                f"[{key_other}] 'other'. "
            )

            if resp == "active":
                ans_str = f"You choose <<{key_active}>>."
            elif resp == "passive":
                ans_str = f"You choose <<{key_passive}>>."
            elif resp == "no sensible interpretation":
                ans_str = f"You choose <<{key_none}>>."
            elif resp.startswith("other: "):
                typed = resp[len("other: ") :].replace("<", "(").replace(">", ")")
                ans_str = f"You choose <<{key_other}>> and type <<{typed}>>."
            else:
                raise ValueError(f"Unexpected response value: {resp!r}")

            lines.append(opt_line + ans_str + "\n")
            if include_rt:
                rt_list.append(float(row["rt"]))

        entry: dict = {
            "text": "".join(lines).strip(),
            "experiment": exp_label,
            "participant_id": pid,
        }
        if include_rt:
            entry["rt"] = rt_list
        entries.append(entry)

    return entries


def main() -> None:
    entries = []
    entries.extend(
        build_exp_prompts(
            PROCESSED_DIR / "exp1.csv",
            "chen2023_novelcompounds/exp1",
            include_rt=False,
        )
    )
    entries.extend(
        build_exp_prompts(
            PROCESSED_DIR / "exp2.csv",
            "chen2023_novelcompounds/exp2",
            include_rt=True,
        )
    )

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
