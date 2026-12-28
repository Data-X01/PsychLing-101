#!/usr/bin/env python3
"""Generate session-level LLM prompts for SpaVerb-LD (Perez-Sanchez et al., 2025).

Reads ``processed_data/exp1.csv`` and writes ``prompts.jsonl.zip``, containing
one JSONL entry per experimental session (participant x block; 491 sessions
across 267 participants). Participants completed at most one block per day, so
each session corresponds to one complete sitting of ~506-508 lexical decisions.

Design choices
--------------
- **Randomized response keys**: Following PsychLing-101 conventions, each
  participant is assigned two distinct uppercase letters (seeded from a SHA-256
  digest of ``participant_id``) for word vs. pseudoword responses, consistent
  across blocks of the same participant.
- **Deterministic trial interleaving**: The authors' released CSV omits the
  original randomized DMDX presentation order and stores items sorted by
  ``item_id`` (all verbs alphabetically, then all pseudoverbs alphabetically).
  To avoid leaking label blocks to language models, trials within each session
  are deterministically shuffled using a seed derived from ``session_id`` while
  ``processed_data/exp1.csv`` preserves the exact source ordering.
- **Timeouts**: Trials where the 1,500 ms response deadline elapsed
  (``is_timeout == 1``) are rendered as ``<<nothing>>`` so every trial has a
  single ``<<...>>`` marker matching the ``rt`` list one-to-one.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import string
import zipfile
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "processed_data" / "exp1.csv"
ZIP_FILE = BASE_DIR / "prompts.jsonl.zip"
JSONL_NAME = "prompts.jsonl"

EXPERIMENT = "perezsanchez2025_spaverbld/exp1"
TOKEN_LIMIT = 32_000
CHAR_LIMIT = 100_000  # scripts/validate_submission.py limit

# Reconstructed from the Methods/Procedure section of Perez-Sanchez et al. (2025);
# verbatim DMDX Spanish instruction text was not deposited in the OSF archive.
INSTRUCTION = (
    "In this experiment you will see Spanish letter strings presented one at a "
    "time in lowercase in the centre of the screen. Half of the items are real "
    "Spanish verbs (in infinitive or pronominal form) and half are invented "
    "pseudoverbs. Decide, as quickly and as accurately as possible, whether each "
    "letter string is a real Spanish word or a pseudoword. Press {word_key} for "
    "a real word and {nonword_key} for a pseudoword. Each trial starts with an "
    "asterisk fixation point for 500 ms, followed by the letter string, which "
    "stays on screen until you respond or for a maximum of 1,500 ms. You may "
    "take brief breaks every 50 trials."
)
SESSION_HEADER = "Block {phase_id} (session {session_id}):"
TRIAL_LINE = "Trial {n}: The letter string is '{stimulus}'. You press <<{key}>>."
NO_RESPONSE = "nothing"


def get_token_counter():
    """Return exact cl100k_base counter when tiktoken is available, else conservative estimate."""
    try:
        import tiktoken  # type: ignore

        enc = tiktoken.get_encoding("cl100k_base")
        return (lambda text: len(enc.encode(text))), "tiktoken cl100k_base"
    except ImportError:
        def estimate(text: str) -> int:
            pieces = len(re.findall(r"\w+|[^\w\s]", text))
            return int(max(pieces * 1.2, len(text) / 3)) + 1

        return estimate, "estimate (tiktoken not installed)"


def seeded_rng(key: str) -> random.Random:
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def participant_keys(participant_id: str) -> tuple[str, str]:
    rng = seeded_rng(f"keys:{participant_id}")
    word_key, nonword_key = rng.sample(string.ascii_uppercase, 2)
    return word_key, nonword_key


def generate_prompts() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing processed data file: {INPUT_FILE}")

    sessions: dict[str, list[dict[str, str]]] = defaultdict(list)
    with INPUT_FILE.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sessions[row["session_id"]].append(row)

    # Sort sessions deterministically by (participant_id, phase_id)
    ordered_sessions = sorted(
        sessions.items(),
        key=lambda kv: (kv[1][0]["participant_id"], int(kv[1][0]["phase_id"])),
    )

    count_tokens, token_method = get_token_counter()
    prompts: list[dict[str, object]] = []
    max_chars = 0
    max_tokens = 0
    total_trials = 0

    for session_id, rows in ordered_sessions:
        first = rows[0]
        participant_id = first["participant_id"]
        phase_id = int(first["phase_id"])
        word_key, nonword_key = participant_keys(participant_id)
        key_map = {"word": word_key, "nonword": nonword_key}

        # Deterministically interleave trials within the session because the
        # raw CSV is sorted by item_id (all verbs then all pseudoverbs).
        shuffled = list(rows)
        seeded_rng(f"order:{session_id}").shuffle(shuffled)

        lines = [
            INSTRUCTION.format(word_key=word_key, nonword_key=nonword_key),
            "",
            SESSION_HEADER.format(phase_id=phase_id, session_id=session_id),
        ]
        rt_list: list[int] = []

        for idx, row in enumerate(shuffled, start=1):
            resp = row["response"]
            key = key_map[resp] if resp else NO_RESPONSE
            lines.append(TRIAL_LINE.format(n=idx, stimulus=row["stimulus"], key=key))
            rt_list.append(int(row["rt"]))

        text = "\n".join(lines)

        # Verify strict marker and length invariants
        assert text.count("<<") == text.count(">>") == len(rt_list)
        cleaned = re.sub(r"<<[^>]*>>", "", text)
        assert "<" not in cleaned and ">" not in cleaned
        assert len(text) <= CHAR_LIMIT, f"{session_id} exceeds {CHAR_LIMIT} chars ({len(text)})"
        n_tokens = count_tokens(text)
        assert n_tokens < TOKEN_LIMIT, f"{session_id} exceeds {TOKEN_LIMIT} tokens ({n_tokens})"

        max_chars = max(max_chars, len(text))
        max_tokens = max(max_tokens, n_tokens)
        total_trials += len(rt_list)

        prompts.append(
            {
                "text": text,
                "experiment": EXPERIMENT,
                "participant_id": participant_id,
                "session_id": session_id,
                "phase_id": phase_id,
                "lab": first["lab"],
                "age": int(first["age"]),
                "gender": first["gender"],
                "handedness": first["handedness"],
                "first_language": first["first_language"],
                "rt": rt_list,
            }
        )

    payload = "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in prompts).encode("utf-8")

    # Fixed ZIP timestamp so re-running produces a byte-identical archive
    info = zipfile.ZipInfo(JSONL_NAME, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    with zipfile.ZipFile(ZIP_FILE, "w") as zf:
        zf.writestr(info, payload)

    n_participants = len({p["participant_id"] for p in prompts})
    print(
        f"Generated {len(prompts)} prompts for {n_participants} participants "
        f"({total_trials:,} trials) -> {ZIP_FILE}"
    )
    print(
        f"Largest prompt: {max_chars:,} chars, {max_tokens:,} tokens ({token_method}); "
        f"limits {CHAR_LIMIT:,} chars, {TOKEN_LIMIT:,} tokens"
    )


if __name__ == "__main__":
    generate_prompts()
