# Data

De-identified participant-level data needed to reproduce the results of the article. Only the variables used in the reported analyses are included. Participant identifiers of the recruitment system were replaced by `P001`–`P407`. The files are linked by `participant_id`. Empty cells are missing values.

The files were made from the original study files with `scripts/s00_build_shared_data.py`.

## `cspet_task_n407.csv`

Responses to the Cross-Species Pain Empathy Task (C-SPET) of the 407 participants who completed it (Tables 2 and 3, Figure 2). One row per participant.

| Column | Content |
|---|---|
| `participant_id` | P001–P407 |
| `painper_<species>_<condition>` | Perceived pain: mean rating of the images of that species and condition. *How much physical pain is the subject experiencing?* 0 = no pain at all, 100 = the worst pain imaginable |
| `time_<species>_<condition>` | Prosocial intentions (willingness to donate time): mean rating. *How much of your weekly free time would you personally dedicate to helping the subject recover from the physical pain they are experiencing?* 0 = none, 100 = all of my weekly free time |

`<species>`: `human`; `pet` (cats and dogs); `food` (farmed animals: cows and pigs); `animal` (mean of `pet` and `food`).
`<condition>`: `nopain` (mean of 4 images per species); `pain` (mean of the low- and high-pain image means, 4 + 4 images per species; the article treats them together as the pain condition).

The `animal` columns are kept as computed in the original analysis. They equal the mean of the available `pet` and `food` values, except for one participant without farmed-animal time ratings in the pain condition, whose `time_animal_pain` is missing.

## `cspet_trials_n407.csv`

Ratings of each C-SPET image by the same 407 participants, one row per participant and image (36 rows per participant). Used only in the sensitivity analyses (`s05`).

| Column | Content |
|---|---|
| `participant_id` | P001–P407 |
| `image` | image name, as in `stimuli/stimuli_list.csv` (without `.png`) |
| `species` | human, pet, farmed |
| `condition` | nopain, pain |
| `painper` | perceived pain, 0–100 (same question as above) |
| `time` | willingness to donate time, 0–100 (same question as above) |

Empty cells are ratings that were not given. The condition means of `cspet_task_n407.csv` are computed from these ratings.

## `psychosocial_n354.csv`

Demographics, pain-related factors and relational intergroup attitudes of the 354 participants with more than 75% non-missing questionnaire and demographic items (Table 1, canonical correlation analyses). One row per participant.

| Column | Content | Coding / range in the data |
|---|---|---|
| `participant_id` | P001–P407 (same ids as the task file) | |
| `age_rec` | Age | years |
| `gender_rec` | Gender | 1 = woman, 2 = man; empty = other or not reported |
| `ethnicity_groups` | Ethnicity | 1 = Australian or New Zealander, 2 = European or American, 3 = Middle Eastern, 4 = Asian; empty = other or not reported |
| `political_orient_rec` | Political orientation | 1 = strongly liberal … 5 = strongly conservative |
| `household_income_rec` | Yearly household income before taxes | 1 = < $20,000; 2 = $20,000–39,999; 3 = $40,000–59,999; 4 = $60,000–79,999; 5 = $80,000–99,999; 6 = $100,000–149,999; 7 = ≥ $150,000 |
| `education_level` | Education level | 1 = Year 10; 2 = Year 12; 3 = Certificate/Diploma; 4 = undergraduate degree; 5 = higher education degree; 6 = postgraduate degree |
| `religiosity` | *If you do follow a religion, how important is that religion in your daily life?* | 0–100 |
| `diet_rec` | Diet (higher = more plant-forward) | 1 = omnivore; 2 = flexitarian/reducetarian; 3 = pescetarian; 4 = vegetarian; 5 = vegan |
| `pets` | Cohabiting with pets | 0 = none; 1 = in the past or present; 2 = both in the past and present |
| `chronic_pain_diagnosis` | Chronic pain diagnosis | 0 = no, 1 = yes |
| `chronic_pain_12lastmonths` | *In the past 12 months, did you experience pain lasting more than 3 months or received treatment for chronic pain?* | 0 = no, 1 = yes |
| `exposure_pain_others` | *Throughout your life, how often have you personally observed someone else experiencing pain?* | 0 = never … 100 = very often |
| `bpi_avg_5_9a` | Current pain: mean of Brief Pain Inventory items 5 (average pain intensity, past 24 h) and 9A (interference with general activity) | 0–10 |
| `fop_total` | Fear of Pain Questionnaire (9 items), total | 9–45 |
| `pcs_total` | Pain Catastrophizing Scale (13 items), total | 0–52 |
| `IRI_FS`, `IRI_EC`, `IRI_PT`, `IRI_PD` | Interpersonal Reactivity Index subscales: Fantasy, Empathic Care (empathic concern), Perspective Taking, Personal Distress | 0–28 |
| `swa_total` | Solidarity with Animals Scale (5 items) | 1–7 |
| `mesx_total` | Moral Expansiveness Scale, short form (10 items), total | 0–27 in the data |
| `sra_total` | Self-Report Altruism Scale (9 items), total | 9–41 in the data |
| `aas_total` | Animal Attitude Scale (5 items); higher = more positive attitudes toward animals | 1–5 |
| `ss_total` | Speciesism Scale (6 items) | 1–5.83 in the data |
| `sdo_total` | Social Dominance Orientation (16 items) | 1–6 in the data |

### Missing values and imputation

Values are shared as observed. In the original analysis, missing values in this sample were replaced by the sample mean (N = 354) for all the variables above except gender and ethnicity; the same was done for the three missing pain-condition task means of one participant (`painper_food_pain`, `time_human_pain`, `time_food_pain`). `load_psychosocial()` in `scripts/cspet_functions.py` applies this imputation, which gives back the published values. The variables with most missing values are household income (123) and political orientation (98).
