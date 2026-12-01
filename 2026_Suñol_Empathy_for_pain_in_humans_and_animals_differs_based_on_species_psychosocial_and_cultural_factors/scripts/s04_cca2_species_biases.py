#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# CCA model 2: psychosocial factors vs species-based biases (Results, Figure 4), and the gender
# differences mentioned in the Discussion.
#
# Same procedure as s03 with:
# - 4 outcomes: differences in the pain condition between animals (mean of pets and farmed
#   animals) and humans, and between pets and farmed animals, for perceived pain and time.
# - Mediation: component 1 -> animal vs human difference in perceived pain -> in time;
#   component 2 -> pet vs farmed animal difference in perceived pain -> in time (and reversed).
# - Women vs men in the predictors and outcomes (Welch t tests, Cohen's d, FDR and Bonferroni).
#
# pip install numpy scipy pandas scikit-learn statsmodels matplotlib

import os
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind
from statsmodels.stats.multitest import multipletests
from cspet_functions import RESULTS_DIR, cca_sample, run_cca, mediation

# ------------------------------- SETTINGS -------------------------------
DEMOGRAPHICS = ['age_rec', 'gender_rec', 'political_orient_rec', 'household_income_rec',
                'education_level', 'religiosity', 'diet_rec', 'pets',
                'ethnicity_asian', 'ethnicity_euroamerican', 'ethnicity_midest']
PAIN = ['chronic_pain_12lastmonths', 'exposure_pain_others', 'bpi_avg_5_9a', 'fop_total', 'pcs_total']
ATTITUDES = ['IRI_FS', 'IRI_EC', 'IRI_PT', 'IRI_PD', 'swa_total', 'mesx_total',
             'sra_total', 'aas_total', 'ss_total', 'sdo_total']
X_VARS = DEMOGRAPHICS + PAIN + ATTITUDES
Y_VARS = ['painper_pet>food', 'time_pet>food', 'painper_animal>human', 'time_animal>human']
# -------------------------------------------------------------------------

data = cca_sample()
for m in ['painper', 'time']:
    animal = data[[f'{m}_pet_pain', f'{m}_food_pain']].mean(axis=1)
    data[f'{m}_animal>human'] = animal - data[f'{m}_human_pain']
    data[f'{m}_pet>food'] = data[f'{m}_pet_pain'] - data[f'{m}_food_pain']
print(f'Participants in the CCA: {len(data)} (women = {(data.gender_rec == 1).sum()}, '
      f'men = {(data.gender_rec == 2).sum()})')

# ---- women vs men ----
women, men = data[data.gender_rec == 1], data[data.gender_rec == 2]
rows = []
for v in [v for v in X_VARS if v != 'gender_rec' and not v.startswith('ethnicity')] + Y_VARS:
    t, p = ttest_ind(women[v], men[v], equal_var=False)
    d = (women[v].mean() - men[v].mean()) / np.sqrt((women[v].var() + men[v].var()) / 2)
    rows.append({'variable': v, 'mean_women': women[v].mean(), 'sd_women': women[v].std(),
                 'mean_men': men[v].mean(), 'sd_men': men[v].std(), 't': t, 'cohens_d': d, 'p': p})
gender = pd.DataFrame(rows)
gender['p_fdr'] = multipletests(gender['p'], method='fdr_bh')[1]
gender['p_bonferroni'] = multipletests(gender['p'], method='bonferroni')[1]
gender.to_csv(os.path.join(RESULTS_DIR, 'cca2_gender_differences.csv'), index=False)
print('\nWomen vs men (Welch t tests):')
print(gender.round(3).to_string(index=False))

# ---- CCA ----
scores = run_cca(data, X_VARS, Y_VARS, 'cca2', xlim=(-0.6, 1.25))

# ---- mediation ----
data['component1'], data['component2'] = scores[:, 0], scores[:, 1]
results = [mediation(data, 'component1', 'painper_animal>human', 'time_animal>human'),
           mediation(data, 'component1', 'time_animal>human', 'painper_animal>human'),
           mediation(data, 'component2', 'painper_pet>food', 'time_pet>food'),
           mediation(data, 'component2', 'time_pet>food', 'painper_pet>food')]
pd.DataFrame(results).to_csv(os.path.join(RESULTS_DIR, 'cca2_mediation.csv'), index=False)
