# elsherif2022_orthographic_naming — Masked orthographic priming word & pseudoword naming (English)

This folder contains the standardized preprocessing scripts, trial-level data, and participant-level LLM prompts for **Elsherif, Frisson, & Wheeldon (2022)**, contributed to the PsychLing-101 database.

## Citation

Elsherif, M. M., Frisson, S., & Wheeldon, L. R. (2022). Orthographic precision for word naming in skilled readers. *Language, Cognition and Neuroscience*, *38*(2), 197–216. https://doi.org/10.1080/23273798.2022.2108091

## Data Source

Open Science Framework (OSF) repository maintained by the original authors: [https://osf.io/efq5b/](https://osf.io/efq5b/), files `First submission/data/namingmaster.csv` and `First submission/READMEnaming.txt`.

## License

- **Original raw data** (`original_data/namingmaster.csv`, `original_data/READMEnaming.txt`): Released by the original authors on OSF under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (https://creativecommons.org/licenses/by/4.0/).
- **Processed data, scripts, and prompts** in this contribution: Shared under the PsychLing-101 repository license (**CC BY-NC-SA 4.0**), subject to the project's publication terms.

## Contributor

- **Junhao Chen** ([@yisuanwang](https://github.com/yisuanwang)) — SIGS, Tsinghua University
- Email: junhao-c24@mails.tsinghua.edu.cn
- Homepage: https://yisuanwang.github.io/

## Task & Procedure

Masked orthographic priming word and pseudoword naming (reading aloud) in English, collected from skilled neurotypical adult readers.

Each trial presented a brief forward mask (`####`), a brief lowercase prime (real English word or pronounceable pseudoword, orthographically related or unrelated to the target, from a dense or sparse orthographic neighbourhood), and an uppercase English target (word or pronounceable pseudoword) that participants read aloud into a microphone as quickly and accurately as possible. Voice-onset latency (`RT`, in ms) and pronunciation accuracy (`accuracy`, binary) were recorded on every trial. Each participant completed 320 trials across 8 blocks of 40 trials (4 paired blocks), seeing each of the 160 target items (80 words, 80 pseudowords) twice.

## Design & Summary Statistics

- **Participants**: 84 skilled adult English-speaking neurotypical participants (`participant_id` 1–84), each completing all 320 trials (26,880 trials total).
- **Factorial Design**: Completely balanced 2 × 2 × 2 × 2 within-participant design crossing target lexicality (`word` vs. `pseudoword`), orthographic neighbourhood density (`dense` vs. `sparse`), prime lexicality (`word` vs. `pseudoword`), and orthographic relatedness (`related` vs. `unrelated`), with exactly 1,680 trials in each of the 16 cells.
- **Stimuli**: 160 unique uppercase English target strings (80 words, 80 pronounceable pseudowords) paired with 320 unique lowercase primes. All raw trials (including item 30 `BASS`, which the authors flagged in `Removal = 1` for <50% accuracy in secondary analyses) are preserved unmodified in `processed_data/exp1.csv`.

| `stimulus_type` | Trials | Unique targets | Accuracy | No voice onset (`is_invalid = 1`) | Median correct RT (ms) | Mean correct RT (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `word` | 13,440 | 80 | 0.9554 | 78 (0.58%) | 483.0 | 488.3 |
| `pseudoword` | 13,440 | 80 | 0.9500 | 307 (2.28%) | 510.0 | 522.2 |
| **Total** | **26,880** | **160** | **0.9527** | **385 (1.43%)** | **495.0** | **505.2** |

*(Correct RT statistics exclude the 4 trials with `accuracy = 1` and `RT = 0`, which are flagged with `is_invalid = 1`.)*

## Folder Contents

```
elsherif2022_orthographic_naming/
├── original_data/
│   ├── namingmaster.csv          # Unmodified author CSV from OSF (CC BY 4.0)
│   └── READMEnaming.txt          # Unmodified author documentation from OSF
├── preprocess_data.py            # Reads original_data/, writes processed_data/exp1.csv
├── processed_data/
│   └── exp1.csv                  # 26,880 trial-level rows, canonical CODEBOOK columns
├── CODEBOOK.csv                  # Descriptions of all 15 columns in exp1.csv
├── generate_prompts.py           # Reads processed_data/exp1.csv, writes prompts.jsonl.zip
├── prompts.jsonl.zip             # 84 participant-level LLM prompts (320 trials each)
└── README.md                     # This file
```

### Column Mapping (`processed_data/exp1.csv`)

| Processed column | Original column | Transformation / notes |
|---|---|---|
| `participant_id` | `Subject` | Preserved as integer string (`1`–`84`) |
| `phase_id` | `block_no` | Experimental block number (`1`–`8`) |
| `list` | `P_Block` | Paired-block index (`1`–`4`) |
| `trial_order` | `trial_no` | Converted from 1-indexed (`1`–`320`) to 0-indexed (`0`–`319`) |
| `trial_id` | `item` | Unique target item ID (`1`–`160`) |
| `repetition` | *(derived)* | `0` on first presentation of `item` to a participant, `1` on second |
| `prime` | `prime` | Preserved unmodified (lowercase masked prime) |
| `stimulus` | `target` | Preserved unmodified (uppercase target word/pseudoword) |
| `stimulus_type` | `targettype` | Mapped `1` -> `word`, `2` -> `pseudoword` |
| `stimulus_length` | *(derived)* | Character length of `stimulus` |
| `condition` | `NHD`, `primetype`, `relatedness` | Encoded as `nhd={dense\|sparse};prime={word\|pseudoword};rel={related\|unrelated}` |
| `response` | `target`, `accuracy` | `stimulus` when `accuracy == 1`; empty when `accuracy == 0` |
| `accuracy` | `accuracy` | Preserved unmodified (`1` = correct, `0` = error) |
| `rt` | `RT` | Preserved as integer ms (`0` flagged by `is_invalid = 1`) |
| `is_invalid` | `RT` | `1` when `RT == 0` (no recorded voice-key onset), `0` otherwise |

## Prompt Design & Reproducibility

Each line of `prompts.jsonl` (inside `prompts.jsonl.zip`) represents one participant's full 320-trial session in recorded presentation order (`trial_order` 0–319), grouped under `Block 1:` through `Block 8:`. Following the standard masked-priming convention used in `adelman2014_formpriming`, participant instructions omit mention of the brief masked prime. Every trial renders exactly one `<<...>>` marker (`<<TARGET>>` for correct naming, `<<error>>` for mispronunciations/voice-key errors with recorded onset, `<<nothing>>` for trials with `RT == 0`), aligned 1-to-1 with the 320-element `rt` list (`null` where `is_invalid = 1`).

To reproduce both derived files byte-identically from `original_data/namingmaster.csv`:

```bash
python3 elsherif2022_orthographic_naming/preprocess_data.py
python3 elsherif2022_orthographic_naming/generate_prompts.py
python3 scripts/validate_submission.py elsherif2022_orthographic_naming
```
