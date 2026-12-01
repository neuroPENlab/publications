#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Checks behind the "Notes on the published article" of the README.
#
# 1. Mixed-effects models fitted on single trials instead of the participant condition means
#    (Figure 2 caption). Animals = all pet and farmed animal trials.
# 2. Mediation models with z-standardized variables (Methods), compared with the unstandardized
#    coefficients shown in Figures 3 and 4.
# 3. CCA models without mean imputation: complete cases, leaving out household income and
#    political orientation, the two variables with most missing values (N ~ 290).
# Table 2 for all 407 participants is saved by s01 (results/table2_task_n407.csv).
#
# Run s02, s03 and s04 first: their results are compared with the ones here.
#
# pip install numpy scipy pandas scikit-learn statsmodels matplotlib

import os
import io
import contextlib
import numpy as np
import pandas as pd
from sklearn.cross_decomposition import CCA
from sklearn.preprocessing import StandardScaler
from cspet_functions import (DATA_DIR, RESULTS_DIR, TASK_PAIN, cca_sample, run_cca, mediation, lmem)

# ------------------------------- SETTINGS -------------------------------
# predictors and outcomes of the CCA models, as in s03 and s04
DEMOGRAPHICS = ['age_rec', 'gender_rec', 'political_orient_rec', 'household_income_rec',
                'education_level', 'religiosity', 'diet_rec', 'pets',
                'ethnicity_asian', 'ethnicity_euroamerican', 'ethnicity_midest']
ATTITUDES = ['IRI_FS', 'IRI_EC', 'IRI_PT', 'IRI_PD', 'swa_total', 'mesx_total',
             'sra_total', 'aas_total', 'ss_total', 'sdo_total']
X1 = DEMOGRAPHICS + ['chronic_pain_diagnosis', 'chronic_pain_12lastmonths', 'exposure_pain_others',
                     'bpi_avg_5_9a', 'fop_total', 'pcs_total'] + ATTITUDES
X2 = DEMOGRAPHICS + ['chronic_pain_12lastmonths', 'exposure_pain_others',
                     'bpi_avg_5_9a', 'fop_total', 'pcs_total'] + ATTITUDES
Y1 = TASK_PAIN
Y2 = ['painper_pet>food', 'time_pet>food', 'painper_animal>human', 'time_animal>human']
# mediation models of Figures 3 and 4: (model, component, M, Y); each one also reversed
MEDIATIONS = [('cca1', 1, 'pain_mean', 'time_mean'), ('cca1', 2, 'pain_mean', 'time_mean'),
              ('cca2', 1, 'painper_animal>human', 'time_animal>human'),
              ('cca2', 2, 'painper_pet>food', 'time_pet>food')]
MOST_MISSING = ['household_income_rec', 'political_orient_rec']
# -------------------------------------------------------------------------

pd.set_option('display.width', 200)


def stars(p):
    return '***' if p < .001 else '**' if p < .01 else '*' if p < .05 else 'n.s.'


def add_scores(data):
    """Task scores used as outcomes or mediators in the CCA and mediation models."""
    for m in ['painper', 'time']:
        animal = data[[f'{m}_pet_pain', f'{m}_food_pain']].mean(axis=1)
        data[f'{m}_animal>human'] = animal - data[f'{m}_human_pain']
        data[f'{m}_pet>food'] = data[f'{m}_pet_pain'] - data[f'{m}_food_pain']
    data['pain_mean'] = data[['painper_human_pain', 'painper_pet_pain', 'painper_food_pain']].mean(axis=1)
    data['time_mean'] = data[['time_human_pain', 'time_pet_pain', 'time_food_pain']].mean(axis=1)
    return data


# ---- 1. mixed-effects models on single trials ----
print('\n#### 1. Mixed-effects models on single trials vs condition means (Table 3)')
trials = pd.read_csv(os.path.join(DATA_DIR, 'cspet_trials_n407.csv'))
trials = trials.rename(columns={'condition': 'pain'}).replace({'species': {'farmed': 'food'}})
rows = []
n_model = 0
for sp1, sp2 in [('human', 'animal'), ('pet', 'food')]:
    d = trials.copy()
    if sp2 == 'animal':
        d.loc[d['species'].isin(['pet', 'food']), 'species'] = 'animal'
    d = d[d['species'].isin([sp1, sp2])]
    for dv in ['painper', 'time']:
        n_model += 1
        eff, ph, _ = lmem(d, dv, sp1, sp2, d['participant_id'].nunique())
        for r in eff + ph:
            rows.append({'model': f'LMEM {n_model}', 'test': r.get('predictor', r.get('comparison')),
                         't_trials': r['t'], 'p_trials': r['p']})
published = pd.concat([pd.read_csv(os.path.join(RESULTS_DIR, 'table3_lmem.csv')).rename(columns={'predictor': 'test'}),
                       pd.read_csv(os.path.join(RESULTS_DIR, 'table3_posthoc.csv')).rename(columns={'comparison': 'test'})])
lmem_trials = published[['model', 'DV', 'test', 't', 'p']].rename(columns={'t': 't_means', 'p': 'p_means'})
lmem_trials = lmem_trials.merge(pd.DataFrame(rows), on=['model', 'test'], sort=False)
lmem_trials['sig_means'] = lmem_trials['p_means'].map(stars)
lmem_trials['sig_trials'] = lmem_trials['p_trials'].map(stars)
lmem_trials = lmem_trials.sort_values('model', kind='stable')
lmem_trials.to_csv(os.path.join(RESULTS_DIR, 's05_lmem_trials.csv'), index=False)
print(lmem_trials.round(3).to_string(index=False))
lost = lmem_trials[(lmem_trials.p_means < .05) & (lmem_trials.p_trials >= .05)]
print(f'Effects significant in Table 3 that are not significant on single trials: {len(lost)}')

# ---- 2. standardized mediation ----
print('\n#### 2. Mediation with z-standardized variables vs unstandardized (Figures 3 and 4)')
data = add_scores(cca_sample())
for name, X, Y in [('cca1', X1, Y1), ('cca2', X2, Y2)]:
    Xz = StandardScaler().fit_transform(data[X])
    scores = CCA(n_components=2).fit(Xz, StandardScaler().fit_transform(data[Y])).transform(Xz)
    for k in range(2):
        data[f'{name}_component{k + 1}'] = scores[:, k]
z = lambda s: (s - s.mean()) / s.std()
rows = []
for name, k, m, y in MEDIATIONS:
    x = f'{name}_component{k}'
    for mm, yy, direction in [(m, y, 'classic'), (y, m, 'reversed')]:
        dz = pd.DataFrame({x: z(data[x]), mm: z(data[mm]), yy: z(data[yy])})
        with contextlib.redirect_stdout(io.StringIO()):
            raw, std = mediation(data, x, mm, yy), mediation(dz, x, mm, yy)
        rows.append({'model': name, 'X': x, 'M': mm, 'Y': yy, 'direction': direction,
                     **{f'{c}_std': std[c] for c in ['a', 'b', 'c', 'c_prime', 'ab', 'ab_ci_low', 'ab_ci_high']},
                     'ab_ci_low_unstd': raw['ab_ci_low'], 'ab_ci_high_unstd': raw['ab_ci_high'],
                     'same_p_values': np.allclose([raw[c] for c in ['p_a', 'p_b', 'p_c', 'p_c_prime']],
                                                  [std[c] for c in ['p_a', 'p_b', 'p_c', 'p_c_prime']]),
                     'mediation_std': std['mediation'], 'mediation_unstd': raw['mediation']})
med_std = pd.DataFrame(rows)
med_std.to_csv(os.path.join(RESULTS_DIR, 's05_mediation_standardized.csv'), index=False)
print(med_std.drop(columns=['X']).round(3).to_string(index=False))

# ---- 3. CCA without mean imputation ----
print('\n#### 3. CCA without mean imputation (complete cases, without income and political orientation)')
summary = []
for name, X, Y, xlim in [('cca1', X1, Y1, (-0.5, 1.7)), ('cca2', X2, Y2, (-0.6, 1.25))]:
    X = [v for v in X if v not in MOST_MISSING]
    d = add_scores(cca_sample(impute=False)).dropna(subset=X + Y).reset_index(drop=True)
    print(f'\n{name}: N = {len(d)}')
    scores = run_cca(d, X, Y, f'{name}_noimputation', xlim=xlim)

    cv = pd.read_csv(os.path.join(RESULTS_DIR, f'{name}_noimputation_crossvalidation.csv'))
    cv0 = pd.read_csv(os.path.join(RESULTS_DIR, f'{name}_crossvalidation.csv'))
    load = pd.read_csv(os.path.join(RESULTS_DIR, f'{name}_noimputation_loadings_all.csv'), index_col=0)
    load0 = pd.read_csv(os.path.join(RESULTS_DIR, f'{name}_loadings_all.csv'), index_col=0).loc[load.index]
    for k in range(2):
        col = f'component{k + 1}'
        summary.append({'model': name, 'component': k + 1, 'N': len(d),
                        'r_article': cv0.mean_r[k], 'p_article': cv0.mean_p[k],
                        'r_noimputation': cv.mean_r[k], 'p_noimputation': cv.mean_p[k],
                        'loading_profile_r': np.corrcoef(load[col], load0[col])[0, 1]})

    meds = []
    for model, k, m, y in MEDIATIONS:
        if model == name:
            d[f'component{k}'] = scores[:, k - 1]
            meds += [mediation(d, f'component{k}', m, y), mediation(d, f'component{k}', y, m)]
    pd.DataFrame(meds).to_csv(os.path.join(RESULTS_DIR, f'{name}_noimputation_mediation.csv'), index=False)

summary = pd.DataFrame(summary)
summary.to_csv(os.path.join(RESULTS_DIR, 's05_cca_noimputation.csv'), index=False)
print('\nCCA with and without mean imputation:')
print(summary.round(3).to_string(index=False))
