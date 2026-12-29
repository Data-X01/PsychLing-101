#!/usr/bin/env python3
"""Preprocess Jonauskaite et al. (2025) multilingual free association dataset.

Reads unmodified OSF CSVs from original_data/ and writes seven per-language
standardized CSVs into processed_data/:
- exp1.csv: English (en)
- exp2.csv: Estonian (et)
- exp3.csv: French (fr)
- exp4.csv: German (de)
- exp5.csv: Italian (it)
- exp6.csv: Lithuanian (lt)
- exp7.csv: Spanish (es)
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ORIGINAL_DIR = BASE_DIR / "original_data"
PROCESSED_DIR = BASE_DIR / "processed_data"

LANGUAGES: list[tuple[int, str, str]] = [
    (1, "en", "English"),
    (2, "et", "Estonian"),
    (3, "fr", "French"),
    (4, "de", "German"),
    (5, "it", "Italian"),
    (6, "lt", "Lithuanian"),
    (7, "es", "Spanish"),
]

EMOTION_WORDS = {
    "Interest", "Amusement", "Pride", "Joy", "Contentment",
    "Admiration", "Love", "Relief", "Compassion", "Pleasure",
    "Sadness", "Guilt", "Regret", "Shame", "Disappointment",
    "Fear", "Disgust", "Contempt", "Hate", "Anger",
}

COLOUR_WORDS = {
    "Yellow", "Orange", "Black", "Red", "Grey", "Blue",
    "Brown", "White", "Green", "Pink", "Purple", "Turquoise",
}


def clean_cell(value: str | None) -> str:
    """Normalize whitespace and convert explicit NA tokens to empty string."""
    if value is None:
        return ""
    s = " ".join(value.replace("\xa0", " ").strip().split())
    if s.upper() == "NA":
        return ""
    return s


def load_translations() -> dict[str, dict[str, str]]:
    """Load Stimulus_word_translations.csv mapping English key -> {Language: word}."""
    path = ORIGINAL_DIR / "Stimulus_word_translations.csv"
    translations: dict[str, dict[str, str]] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            en_key = clean_cell(row["English"])
            if not en_key:
                continue
            translations[en_key] = {
                lang_name: clean_cell(row[lang_name]) for _, _, lang_name in LANGUAGES
            }
    return translations


def load_raw_responses() -> dict[str, dict[str, str]]:
    """Load DATA_Raw.csv indexed by Response ID -> {stripped_col_name: raw_text}."""
    path = ORIGINAL_DIR / "DATA_Raw.csv"
    raw_by_pid: dict[str, dict[str, str]] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = clean_cell(row.get("Response ID", ""))
            if not pid:
                continue
            raw_by_pid[pid] = {
                clean_cell(k): clean_cell(v) for k, v in row.items() if k is not None
            }
    return raw_by_pid


def word_condition(english_word: str) -> str:
    """Return semantic domain label per Jonauskaite et al. (2025) Sec. 2.5.1."""
    if english_word in EMOTION_WORDS:
        return "emotion"
    if english_word in COLOUR_WORDS:
        return "colour"
    return "filler"


def format_age(raw_age: str) -> str:
    """Format valid integer/float age string cleanly without trailing .0."""
    val = clean_cell(raw_age)
    if not val:
        return ""
    num = float(val)
    return str(int(num)) if num.is_integer() else f"{num:g}"


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    translations = load_translations()
    raw_by_pid = load_raw_responses()

    clean_path = ORIGINAL_DIR / "DATA_all_languages.csv"
    with open(clean_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames is not None
        word_cols_raw = list(reader.fieldnames[17:])
        word_cols_clean = [clean_cell(c) for c in word_cols_raw]

        # Group rows by (survey_language, PS_ID) preserving Line_ID order
        by_lang_pid: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(
            lambda: defaultdict(list)
        )
        for row in reader:
            lang = clean_cell(row["Survey_language"]).lower()
            pid = clean_cell(row["PS_ID"])
            by_lang_pid[lang][pid].append(row)

    fieldnames = [
        "participant_id",
        "trial_id",
        "stimulus",
        "stimulus_translation",
        "condition",
        "response",
        "response_corrected",
        "age",
        "gender",
        "first_language",
        "country_of_birth",
        "country_of_residence",
    ]

    total_participants = 0
    total_trials = 0

    for exp_idx, lang_code, lang_name in LANGUAGES:
        dst = PROCESSED_DIR / f"exp{exp_idx}.csv"
        lang_pids = by_lang_pid[lang_code]
        sorted_pids = sorted(lang_pids.keys(), key=lambda x: int(x))

        n_trials = 0
        with open(dst, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()

            for pid in sorted_pids:
                p_rows = sorted(lang_pids[pid], key=lambda r: int(clean_cell(r["Line_ID"])))
                demo = p_rows[0]
                age = format_age(demo.get("Age", ""))
                gender = clean_cell(demo.get("Gender", ""))
                first_lang = clean_cell(demo.get("Native_language_coded", ""))
                birth = clean_cell(demo.get("Country_origin_coded", ""))
                res = clean_cell(demo.get("Country_residence_coded", ""))
                raw_row = raw_by_pid.get(pid, {})

                trial_id = 0
                for raw_col, en_word in zip(word_cols_raw, word_cols_clean):
                    assocs: list[str] = []
                    for r in p_rows:
                        val = clean_cell(r.get(raw_col, ""))
                        if val:
                            assocs.append(val)
                    if not assocs:
                        continue

                    trial_id += 1
                    stim_native = translations[en_word][lang_name]
                    raw_resp = raw_row.get(en_word, "")
                    writer.writerow(
                        {
                            "participant_id": pid,
                            "trial_id": trial_id,
                            "stimulus": stim_native,
                            "stimulus_translation": en_word,
                            "condition": word_condition(en_word),
                            "response": raw_resp,
                            "response_corrected": ", ".join(assocs),
                            "age": age,
                            "gender": gender,
                            "first_language": first_lang,
                            "country_of_birth": birth,
                            "country_of_residence": res,
                        }
                    )
                    n_trials += 1

        total_participants += len(sorted_pids)
        total_trials += n_trials
        print(f"exp{exp_idx}.csv ({lang_name}): {len(sorted_pids)} participants, {n_trials} trials")

    print(f"Total: {total_participants} participants, {total_trials} trials")


if __name__ == "__main__":
    main()
