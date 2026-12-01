# Empathy for pain in humans and animals differs based on species, psychosocial and cultural factors

This folder contains the code, the de-identified data and the list of task images used in the analyses reported in:

**Suñol M, Bastian B, López-Solà M (2026). Empathy for pain in humans and animals differs based on species, psychosocial and cultural factors. *Scientific Reports*, 16, 9605.** https://doi.org/10.1038/s41598-025-32047-1

Code by **Maria Suñol, PhD** (Pain and Emotion Neuroscience Laboratory, University of Barcelona; Melbourne School of Psychological Sciences, University of Melbourne).

---

## 📄 Overview

We developed the Cross-Species Pain Empathy Task (C-SPET), in which participants see 36 images of wounded (pain) or unwounded (no pain) body parts of humans, pets (cats and dogs) and farmed animals (cows and pigs). For each image they rate how much pain the subject is experiencing and how much of their weekly free time they would dedicate to helping the subject recover. 407 undergraduate students from the University of Melbourne completed the C-SPET and a set of psychosocial questionnaires.

The scripts reproduce:
- the sample description (Table 1) and the task responses (Table 2)
- the linear mixed-effects models of species and pain condition (Table 3, Figure 2)
- the cross-validated canonical correlation analyses (CCA) between psychosocial factors and responses to others' pain (Figure 3) and species-based biases (Figure 4), with the post hoc mediation analyses

---

## 📁 Structure

```
scripts/
  s00_build_shared_data.py            builds data/ and stimuli/ from the original files (needs the identifiable files, not runnable here)
  cspet_functions.py                  functions used by the other scripts
  s01_descriptives_table1_table2.py   Table 1 and Table 2
  s02_lmem_table3.py                  linear mixed-effects models (Table 3)
  fig02_task_bars.py                  Figure 2 (run after s02)
  s03_cca1_task_responses.py          CCA model 1 and mediation (Figure 3)
  s04_cca2_species_biases.py          CCA model 2, mediation and gender differences (Figure 4, Discussion)
  s05_sensitivity.py                  checks behind the notes on the published article (run after s02-s04)
data/
  cspet_task_n407.csv                 C-SPET condition means, N = 407
  cspet_trials_n407.csv               C-SPET ratings of each image, N = 407 (used in s05)
  psychosocial_n354.csv               demographics, pain-related factors and attitudes, N = 354
  README.md                           codebook
stimuli/
  stimuli_list.csv                    the 36 images: category, position in the two presentation orders and source
  README.md                           description of the images and their sources
```

All outputs are saved in `results/`.

| Article | Script | Output in `results/` |
|---|---|---|
| Table 1 | s01 | `table1_sample.csv` |
| Table 2 | s01 | `table2_task_n354.csv` |
| Table 3 | s02 | `table3_lmem.csv`, `table3_posthoc.csv` |
| Figure 2 | fig02 | `fig02_task_bars.png` |
| CCA model 1, Figure 3 | s03 | `cca1_crossvalidation.csv`, `cca1_loadings_component*.png`, `cca1_mediation.csv` |
| CCA model 2, Figure 4 | s04 | `cca2_crossvalidation.csv`, `cca2_loadings_component*.png`, `cca2_mediation.csv` |
| Gender differences (Discussion) | s04 | `cca2_gender_differences.csv` |
| Notes on the published article | s05 | `s05_*.csv`, `cca*_noimputation_*` |

Figure 1 and the final layout of Figures 2–4 (example images, titles and mediation diagrams) were made in PowerPoint.

### Running the analyses

```bash
pip install -r requirements.txt
python scripts/s01_descriptives_table1_table2.py
python scripts/s02_lmem_table3.py
python scripts/fig02_task_bars.py
python scripts/s03_cca1_task_responses.py
python scripts/s04_cca2_species_biases.py
python scripts/s05_sensitivity.py
```

s03, s04 and s05 run 10,000 permutations per fold and take a few minutes each.

---

## 📊 Data

`data/` contains only the variables used in the article: task condition means and questionnaire scores (one row per participant, no item-level answers), and the task ratings of each image. Participants are identified by codes (`P001`–`P407`) that replace the ids of the recruitment system. See [`data/README.md`](data/README.md) for the codebook and the handling of missing values.

## 🖼️ Stimuli

The C-SPET images come from DIRTI, EPSS-limb, OASIS, WeAnimals Media and Adobe Stock, and their reuse depends on the terms of each source. `stimuli/stimuli_list.csv` lists every image with its source id. The images that can be redistributed are shared in the OSF project of the study (https://osf.io/hqkv5/); see [`stimuli/README.md`](stimuli/README.md).

---

## 📝 Notes on the published article

While preparing this repository, we re-ran every analysis from the shared data, and the scripts reproduce all the results reported in the article. We also found a few reporting inaccuracies, listed below. None of them changes the results or the conclusions of the article.

- **Table 1, ethnicity.** The counts of Australian or New Zealander (133) and Asian (181) participants were swapped in the table. The analyses used the correct coding.
- **Table 2, sample size.** Like Table 1, Table 2 describes the 354 participants included in the descriptive analyses, not the 407 given in its caption. Computed on all 407 participants, the means differ by less than 1 point on the 0–100 scales (`results/table2_task_n407.csv`).
- **Figure 2 caption.** As described in the Methods, the mixed-effects models were fitted on each participant's mean rating per condition, not on individual trials. When the models are fitted on single trials, all the effects reported as significant remain significant (`s05`).
- **Mediation coefficients.** The Methods state that the mediation variables were z-standardized. Figures 3 and 4, however, show unstandardized coefficients (X = canonical variate score; M and Y in points of the 0–100 scale), which keep the effects in the units of the task. Standardized coefficients give the same p values, confidence intervals and conclusions (`s05`).
- **Missing data in the CCA.** Participants with missing gender or ethnicity were excluded (N = 338). In the remaining participants, missing values in the other psychosocial variables were replaced by the sample mean to keep the sample size. Most variables had less than 3% missing values. The exceptions were household income (35%) and political orientation (28%), whose missing values include "prefer not to say" answers; a complete-case analysis including these two variables would discard more than half of the sample. Without imputation, excluding these two variables (N ≈ 290):
  - the loadings of both models are almost the same as in the article (r ≥ .98 between loading profiles);
  - both components of model 1 and component 1 of model 2 remain significant;
  - component 2 of model 2 has the same canonical correlation (r = .30) with p = .07;
  - all indirect effects remain significant (`s05`).
- **Image sources.** Two human pain images (`human_pain_06` and `human_pain_07`) come from the Open Affective Standardized Image Set (OASIS; Kurdi et al., 2017), which is not cited in the article.

## 🔍 Reproducing the published values

- The mixed-effects models were run in jamovi (GAMLj). `s02` fits the same models in Python and also saves the long-format data (`results/lmem_long_*.csv`) to run them in jamovi.
- Published values in Tables 1 and 2 were truncated to two decimals, so a few differ by 0.01 from the output of `s01`.
- The permutation p values of the CCA depend on the random seed. The original run was not seeded, so p values can differ from the published ones in the third decimal. Canonical correlations, loadings, variance explained and mediation coefficients are the same.
- Not included: the two pilot studies used to select the images, and the rural vs urban comparisons mentioned in the Discussion.

---

## 🔧 Dependencies

Python ≥ 3.8 with `numpy`, `scipy`, `pandas`, `scikit-learn`, `statsmodels` and `matplotlib` (`openpyxl` only for `s00`). Tested with Python 3.11, numpy 2.4, pandas 3.1, scikit-learn 1.9, statsmodels 0.15 and matplotlib 3.11.

---

## 🧪 Ethics

The study was approved by the Human Research Ethics Committee of the University of Melbourne (Project ID 26718). All participants gave written informed consent. The approved protocol includes sharing the de-identified data in an open repository.

---

## 📬 Contact

**Maria Suñol**  
📧 msunol@ub.edu  
📍 Department of Medicine, University of Barcelona

**Marina López-Solà**  
📧 mlopezsola@ub.edu  
📍 Department of Medicine, University of Barcelona
