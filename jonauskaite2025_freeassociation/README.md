# Jonauskaite et al. (2025) — Multilingual Free Association Database Across 7 Languages and 14 Countries

## Citation

> Jonauskaite, D., Epicoco, D., Meziane, M. B., Burton, B., Corona, V., Fonseca-Pedrero, E., González-Dávila, C., Havelka, J., Laurent, E., Lenggenhager, B., Loetscher, T., Castiñeira, S. L., Manni, L., Mefoh, P., Oberfeld, D., Oguz, M., Özduran, R. Y., Perchtold-Stefan, C., Quant, P., Quiblier, M., Roch, M., Sarayköylü, S., Spagnulo, G. F. M., Theubet, M., Toscanelli, C., Uusküla, M., & Mohr, C. (2025). Free Association Database for a 62-Word Dataset Including Emotion and Colour Terms in English, Estonian, French, German, Italian, Lithuanian, and Spanish: Data from 14 Countries. *Journal of Open Psychology Data*, *13*(1), 4. https://doi.org/10.5334/jopd.140

## Data Source & License

- **Original repository**: Open Science Framework — https://osf.io/xzcbg/
- **License**: CC BY 4.0 (Creative Commons Attribution 4.0 International), verified on both Crossref and OSF.
- **Original files included unmodified in `original_data/`**:
  - `DATA_all_languages.csv` (cleaned and normalized free associations across all 7 languages for the 58 shared stimulus words)
  - `DATA_Raw.csv` (uncleaned LimeSurvey export with exact typed strings and timestamps)
  - `Stimulus_word_translations.csv` (verified translations of all stimulus words across the 7 survey languages)
  - `Codebook_cleaned_dataset_variables.csv` and `Codebook_datasets.csv` (author documentation)

## Experimental Overview

This study collected trial-level continued free associations from **1,439** native or highly fluent speakers (mean age = 31.47 years, range 16–80) recruited across **14+ countries** in **7 survey languages**. Participants saw stimulus words one at a time in a semi-randomized order and typed the first three words that came to mind into a single text box.

The 58 shared cross-linguistic stimulus words in `DATA_all_languages.csv` span three domains (`condition`):
- **26 filler nouns/adjectives** (e.g., *Basket*, *Cheese*, *Cloud*, *Peace*, *Mathematics*)
- **20 emotion terms** from the Geneva Emotion Wheel (e.g., *Joy*, *Pride*, *Sadness*, *Fear*, *Anger*)
- **12 shared colour terms** (11 basic colour terms plus *Turquoise*; note that 256 German wave-1 participants originally saw *Geld* instead of *Gelb* and therefore have no *Yellow* entry in the cleaned shared dataset, leaving 83,158 non-empty participant–stimulus trials across 208,841 cleaned individual associations)

Processed data are organized by survey language (`processed_data/exp1.csv`–`exp7.csv`):

| File | Survey Language | Participants | Trials |
|------|-----------------|-------------:|-------:|
| `exp1.csv` | English (`en`) | 241 | 13,972 |
| `exp2.csv` | Estonian (`et`) | 123 | 7,132 |
| `exp3.csv` | French (`fr`) | 316 | 18,325 |
| `exp4.csv` | German (`de`) | 357 | 20,446 |
| `exp5.csv` | Italian (`it`) | 56 | 3,248 |
| `exp6.csv` | Lithuanian (`lt`) | 179 | 10,377 |
| `exp7.csv` | Spanish (`es`) | 167 | 9,658 |
| **Total** | **7 languages** | **1,439** | **83,158** |

## Preprocessing & Prompt Generation

Run from inside `jonauskaite2025_freeassociation/` using Python 3.11+ (standard library only):

```bash
python3 preprocess_data.py
python3 generate_prompts.py
```

- `preprocess_data.py` melts the wide cleaned matrix (`DATA_all_languages.csv`) into tidy trial-level CSVs (`exp1.csv`–`exp7.csv`), merges the unmodified raw typed response from `DATA_Raw.csv`, maps each stimulus to its exact language-specific form via `Stimulus_word_translations.csv`, and uses strictly canonical `CODEBOOK.csv` column names.
- `generate_prompts.py` produces a deterministic `prompts.jsonl.zip` containing **1,439** participant-level sessions using the verbatim instructions from Section 2.5.2 of Jonauskaite et al. (2025), marking each trial's cleaned associations with `<<...>>` and mirroring demographic metadata (`age`, `gender`, `first_language`, `survey_language`, `country_of_birth`, `country_of_residence`).
