#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# CCA model 1: psychosocial factors vs perceived pain and willingness to donate time in the pain
# condition for humans, pets and farmed animals (Results, Figure 3).
#
# 27 predictors and 6 outcomes, z-scored. 5-fold cross-validation stratified by gender and
# 10,000 permutations per fold (see run_cca in cspet_functions.py). We kept 2 components
# (scree plot, p < .05).
# Post hoc mediation (Figure 3, right): canonical variate of the predictors (X) -> mean perceived
# pain across species (M) -> mean time across species (Y), and the reversed model (X -> Y -> M).
#
# The permutation p values depend on the random seed (the original run was not seeded), so they
# can differ from the published ones in the third decimal.
#
# pip install numpy scipy pandas scikit-learn statsmodels matplotlib

import os
import pandas as pd
from cspet_functions import RESULTS_DIR, TASK_PAIN, cca_sample, run_cca, mediation

# ------------------------------- SETTINGS -------------------------------
DEMOGRAPHICS = ['age_rec', 'gender_rec', 'political_orient_rec', 'household_income_rec',
                'education_level', 'religiosity', 'diet_rec', 'pets',
                'ethnicity_asian', 'ethnicity_euroamerican', 'ethnicity_midest']
PAIN = ['chronic_pain_diagnosis', 'chronic_pain_12lastmonths', 'exposure_pain_others',
        'bpi_avg_5_9a', 'fop_total', 'pcs_total']
ATTITUDES = ['IRI_FS', 'IRI_EC', 'IRI_PT', 'IRI_PD', 'swa_total', 'mesx_total',
             'sra_total', 'aas_total', 'ss_total', 'sdo_total']
X_VARS = DEMOGRAPHICS + PAIN + ATTITUDES
Y_VARS = TASK_PAIN
# -------------------------------------------------------------------------

data = cca_sample()
print(f'Participants in the CCA: {len(data)}')

scores = run_cca(data, X_VARS, Y_VARS, 'cca1', xlim=(-0.5, 1.7))

# ---- mediation ----
data['pain_mean'] = data[['painper_human_pain', 'painper_pet_pain', 'painper_food_pain']].mean(axis=1)
data['time_mean'] = data[['time_human_pain', 'time_pet_pain', 'time_food_pain']].mean(axis=1)
results = []
for k in range(2):
    data[f'component{k + 1}'] = scores[:, k]
    results.append(mediation(data, f'component{k + 1}', 'pain_mean', 'time_mean'))
    results.append(mediation(data, f'component{k + 1}', 'time_mean', 'pain_mean'))   # reversed
pd.DataFrame(results).to_csv(os.path.join(RESULTS_DIR, 'cca1_mediation.csv'), index=False)
