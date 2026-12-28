# perezsanchez2025_spaverbld — SpaVerb-LD, Spanish verb visual lexical decision

This folder contains the standardized preprocessing scripts, trial-level data, and session-level LLM prompts for **SpaVerb-LD** (Spanish Verb Lexical Decision), contributed to the PsychLing-101 database.

## Citation

Pérez-Sánchez, M. Á., Marín, J., San Miguel-Abella, R., Herrera, E., & González-Nosti, M. (2025/2026). A dataset of word recognition accuracy, times, and prevalence for 4,562 verbs and 4,562 pseudoverbs of Spanish. *Scientific Data*, *13*, 25. https://doi.org/10.1038/s41597-025-06339-0 (published online December 3, 2025; issue volume 13, 2026).

## Data Source

Open Science Framework (OSF) repository maintained by the original authors: [https://osf.io/5cpsh/](https://osf.io/5cpsh/) (DOI: `10.17605/OSF.IO/5CPSH`), file `SpaVerb-LD_raw_database.csv`.

## License

- **Original raw data** (`original_data/SpaVerb-LD_raw_database.csv`): Released by the original authors on OSF under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (https://creativecommons.org/licenses/by/4.0/).
- **Processed data, scripts, and prompts** in this contribution: Shared under the PsychLing-101 repository license (**CC BY-NC-SA 4.0**), subject to the project's publication terms.

## Contributor

- **Junhao Chen** ([@yisuanwang](https://github.com/yisuanwang)) — SIGS, Tsinghua University, Shenzhen
- Email: junhao-c24@mails.tsinghua.edu.cn
- Homepage: https://yisuanwang.github.io/

## Task & Procedure

Visual lexical decision in Spanish, administered individually in soundproof laboratory booths at the Faculty of Psychology of the University of Murcia (UMU) and the University of Oviedo (OVI) using DMDX.

Each trial displayed an asterisk (`*`) fixation point at the centre of the screen for 500 ms, followed by a lowercase letter string (11-pt Arial, black on white) until the participant pressed a response key or 1,500 ms elapsed. Right-handed participants pressed `M` for words and `Z` for pseudowords; left-handed participants used the reverse mapping so that word responses were always made with the dominant hand. Four warm-up trials preceded each block, and self-paced breaks occurred every 50 trials (with a filler pseudoverb after each break; warm-up and filler trials are not present in the distributed data). Participants completed at most one block per day (~20 minutes per block).

## Design & Summary Statistics

- **Participants**: 267 native Spanish-speaking adults (162 from University of Murcia, 105 from University of Oviedo; 225 women, 42 men; 263 European Spanish, 4 American Spanish; ages 18–51, *M* = 21.1 years).
- **Sessions & Blocks**: 491 participant-block sessions across 18 item blocks (blocks 1–11 have 508 items; blocks 12–18 have 506 items). Fifty-one participants have 1 retained block, 209 have 2 blocks, 6 have 3 blocks, and 1 has 4 blocks.
- **Stimuli**: 4,565 Spanish verbs (infinitive and pronominal `-se` forms) and 4,565 trigram-matched pseudoverbs (9,130 unique `item_id`s).

| `stimulus_type` | Trials | Unique strings | Unique `trial_id`s | Accuracy | Timeouts (`is_timeout = 1`) | Median correct RT (ms) | Mean correct RT (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `word` (Spanish verb) | 124,434 | 4,565 | 4,565 | 0.8069 | 2,247 (1.81%) | 691 | 740.8 |
| `pseudoword` (pseudoverb) | 124,437 | 4,565 | 4,565 | 0.8580 | 4,121 (3.31%) | 783 | 826.8 |
| **Total** | **248,871** | **9,129** | **9,130** | **0.8325** | **6,368 (2.56%)** | **739** | **785.1** |

## Folder Contents

```
perezsanchez2025_spaverbld/
├── original_data/
│   └── SpaVerb-LD_raw_database.csv   # Unmodified author CSV from OSF (CC BY 4.0)
├── preprocess_data.py                # Reads original_data/, writes processed_data/exp1.csv
├── processed_data/
│   └── exp1.csv                      # 248,871 trial-level rows, canonical CODEBOOK columns
├── CODEBOOK.csv                      # Descriptions of all columns in exp1.csv
├── generate_prompts.py               # Reads processed_data/exp1.csv, writes prompts.jsonl.zip
├── prompts.jsonl.zip                 # 491 session-level LLM prompts (one per participant x block)
└── README.md                         # This file
```

### Column Mapping (`processed_data/exp1.csv`)

| Processed column | Original column | Transformation / notes |
|---|---|---|
| `participant_id` | `participant` | Unchanged (`UMU*` / `OVI*`) |
| `lab` | `participant` | Prefix mapped: `UMU` → `University of Murcia`, `OVI` → `University of Oviedo` |
| `age` | `age` | Integer years (18–51) |
| `gender` | `gender` | `W` → `woman`, `M` → `man` |
| `handedness` | `hand` | `R` → `right`, `L` → `left` |
| `first_language` | `native` | `1` → `European Spanish`, `2` → `American Spanish` |
| `session_id` | `part_block` | Unchanged (`<participant>_<block>`) |
| `phase_id` | `block` | Integer block index (1–18) |
| `trial_id` | `item_id` | Original unique item identifier (`1xxxxxx` verbs, `9xxxxxx` pseudoverbs) |
| `stimulus` | `item` | Lowercase Spanish verb or pseudoverb |
| `stimulus_type` | `item_type` | `word` or `pseudoword` |
| `response` | — | Derived from `stimulus_type` & `accuracy`; empty (`""`) when `is_timeout == 1` |
| `accuracy` | `ACC` | `1` = correct, `0` = incorrect |
| `rt` | `RT` | Positive integer latency `abs(RT)` in ms; `1500` on timeouts |
| `is_timeout` | `RT` | `1` when raw DMDX `RT == -1500`, `0` otherwise |

The four model-derived lexical prevalence columns in the raw file (`preval_prob`, `preval_logit`, `preval_prob_item`, `preval_logit_item`) are omitted from `exp1.csv` to keep the processed table strictly behavioral and trial-level, while remaining intact in `original_data/SpaVerb-LD_raw_database.csv`.

## Data & Processing Notes

1. **No additional exclusions applied**: The original authors removed 8 low-accuracy participant-block records (4,008 trials) prior to publishing `SpaVerb-LD_raw_database.csv`, leaving 248,871 trials across 491 sessions. All 248,871 rows from `SpaVerb-LD_raw_database.csv` are retained unmodified in `processed_data/exp1.csv` (the authors' separate `SpaVerb-LD_RT_filtered.csv` contains only correct, outlier-trimmed RTs and is therefore not used as the primary trial-level source).
2. **DMDX signed RT convention**: In `SpaVerb-LD_raw_database.csv`, every correct response has a positive integer `RT` (207,174 rows, range 1–1,502 ms), every incorrect response has a negative integer `RT` (41,697 rows, range −1,502 to −5 ms), and `RT == -1500` indicates a timeout (6,368 rows). `preprocess_data.py` converts `rt` to positive milliseconds (`abs(RT)`), flags timeouts with `is_timeout = 1`, and leaves `response` empty on timeouts.
3. **Title vs. file item count (4,562 vs. 4,565)**: Although the article title cites 4,562 verbs and 4,562 pseudoverbs, the article's Materials and Data Records sections and the OSF raw file all contain **4,565** verbs and **4,565** pseudoverbs (9,130 `item_id`s).
4. **Source anomalies preserved faithfully**:
   - One stimulus string (`despasar`) occurs both as a verb (`item_id = 1011633`, `word`) and as a pseudoverb (`item_id = 9011665`, `pseudoword`), giving 9,129 unique strings across 9,130 `item_id`s.
   - One participant (`UMU176`) is recorded with `hand = R` in session `UMU176_5` and `hand = L` in session `UMU176_8`.
   - One session (`UMU293_6`) contains 329 trials rather than the full 508 items in block 6.
   - All of these records are preserved exactly as distributed by the authors.
5. **Presentation order**: The raw OSF file omits the original randomized DMDX trial sequence and lists trials sorted by `item_id` within each session (all verbs A–Z followed by all pseudoverbs A–Z). Accordingly, `processed_data/exp1.csv` does **not** fabricate a `trial_order` column and preserves deterministic source ordering `(participant_id, phase_id, trial_id)`.

## Prompts (`prompts.jsonl.zip`)

`generate_prompts.py` produces 491 session-level prompts (one per participant-block session, covering all 248,871 trials), compressed into `prompts.jsonl.zip` with a fixed ZIP timestamp for byte-for-byte reproducibility.

- **Instructions**: Reconstructed in English from the Method/Procedure section of the paper (the original Spanish DMDX instruction screen was not deposited on OSF).
- **Randomized response keys**: Each participant is assigned two distinct uppercase letters drawn deterministically from a SHA-256 seed of `participant_id`, consistent across all blocks completed by that participant.
- **Deterministic trial interleaving**: Because the raw file sorts all words before all pseudowords alphabetically, `generate_prompts.py` deterministically shuffles the trials within each session using a SHA-256 seed of `session_id` so prompts reflect the randomized word/pseudoword interleaving of the actual task rather than leaking label blocks.
- **Timeouts**: Timeout trials (`is_timeout == 1`) are encoded as `<<nothing>>` so every trial carries one `<<...>>` marker aligned 1-to-1 with the `rt` list.
- **JSONL fields**: `text`, `experiment` (`perezsanchez2025_spaverbld/exp1`), `participant_id`, `session_id`, `phase_id`, `lab`, `age`, `gender`, `handedness`, `first_language`, and `rt`.
- **Size**: Largest prompt is 32,268 characters (~11,739 estimated tokens), well below both the 100,000-character validator limit and the 32,000-token budget.

Example excerpt:

```text
In this experiment you will see Spanish letter strings presented one at a time in lowercase in the centre of the screen. Half of the items are real Spanish verbs (in infinitive or pronominal form) and half are invented pseudoverbs. Decide, as quickly and as accurately as possible, whether each letter string is a real Spanish word or a pseudoword. Press Q for a real word and M for a pseudoword. Each trial starts with an asterisk fixation point for 500 ms, followed by the letter string, which stays on screen until you respond or for a maximum of 1,500 ms. You may take brief breaks every 50 trials.

Block 9 (session OVI100_9):
Trial 1: The letter string is 'transejar'. You press <<M>>.
Trial 2: The letter string is 'acorchar'. You press <<Q>>.
Trial 3: The letter string is 'promulgar'. You press <<Q>>.
...
```

## Reproducing

Both scripts use only the Python 3 standard library and run in under 3 seconds total from inside `perezsanchez2025_spaverbld/`:

```bash
python3 preprocess_data.py
python3 generate_prompts.py
```
