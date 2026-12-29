# Chen, Poeppel, & Zuanazzi (2023) — Active and Passive Diathesis Interpretation of Novel Noun-Noun Compounds

## Citation

> Chen, P., Poeppel, D., & Zuanazzi, A. (2023). A Dataset of 108 Novel Noun-Noun Compound Words with Active and Passive Interpretation. *Journal of Open Psychology Data*, *11*(1), 14. https://doi.org/10.5334/jopd.93

## Data Source & License

- **Original repository**: Open Science Framework — https://osf.io/gvc2w/
- **License**: CC BY 4.0 (Creative Commons Attribution 4.0 International), verified on both Crossref and OSF.
- **Original files included unmodified in `original_data/`**:
  - `study1_data_novel_compound_diathesis.csv` (Study 1 trial-level interpretation choices)
  - `study2_data_novel_compound_diathesis.csv` (Study 2 trial-level interpretation choices and interpretation times)
  - `study1_stimuli_novel_compound_diathesis.csv` and `study2_stimuli_novel_compound_diathesis.csv` (stimulus tables with lexical-semantic features)
  - `README_data.txt` and `README_stimuli.txt` (original author documentation)

## Experimental Overview

Both studies investigate morphosyntactic diathesis (active vs. passive thematic-role assignment) during the comprehension of novel English noun-noun compounds (NNCs) paired by constituent agentivity:

- **Condition (`condition`)**: Modifiers with either `low` agentivity (e.g., *coffee*, *accident*) or `high` agentivity (e.g., *doctor*, *attorney*) combined with medium-agentivity head nouns (e.g., *charity*, *campaign*).
- **Study 1 (`processed_data/exp1.csv`)**: **58** native English-speaking participants in the United States (26 via NYU SONA, 32 via Prolific) each judged **205** novel NNCs (**11,890** trials total), choosing among:
  1. Active interpretation (`active`, raw code `1`): `"[head] that focuses on [modifier]"`
  2. Passive interpretation (`passive`, raw code `0`): `"[head] that is managed by [modifier]"`
  3. `"no sensible interpretation"` (842 trials)
  4. `"other"` plus a free-text typed interpretation (166 trials, stored as `"other: <text>"`)
- **Study 2 (`processed_data/exp2.csv`)**: **68** independent native English-speaking participants (after attention-check screening) judged the **108** NNCs selected from Study 1 (54 low-agentivity / active-biased, 54 high-agentivity / passive-biased), yielding **6,567** active/passive trials with both interpretation choice (`response`) and mouse-click interpretation time in milliseconds (`rt`, median = 2,054.9 ms, mean = 2,944.0 ms; original data already exclude `"no sensible interpretation"` and `"other"` trials).

## Preprocessing & Prompt Generation

Run from inside `chen2023_novelcompounds/` using Python 3.11+ (standard library only):

```bash
python3 preprocess_data.py
python3 generate_prompts.py
```

- `preprocess_data.py` converts the raw OSF CSVs into `processed_data/exp1.csv` and `processed_data/exp2.csv` using strictly canonical `CODEBOOK.csv` column names (`participant_id`, `trial_id`, `stimulus`, `constituent_1`, `constituent_2`, `condition`, `response`, and `rt` in `exp2.csv`). Because the OSF files do not store trial presentation timestamps, trials within each participant are numbered sequentially in source-file order.
- `generate_prompts.py` produces a deterministic `prompts.jsonl.zip` with **126** participant-level sessions (58 for `chen2023_novelcompounds/exp1`, 68 for `chen2023_novelcompounds/exp2`). Following PsychLing-101 discrete-choice guidelines, the four option letters are deterministically randomized per participant and the display order of active vs. passive choices alternates randomly across trials. Study 2 entries include the trial-aligned `"rt"` metadata array in milliseconds.
