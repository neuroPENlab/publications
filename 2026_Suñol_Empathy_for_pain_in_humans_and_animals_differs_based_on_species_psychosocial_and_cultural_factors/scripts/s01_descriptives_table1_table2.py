#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Sample description (Table 1) and C-SPET responses by species and pain condition (Table 2).
#
# Table 1: Continuous variables are given as mean ± SD 
# (missing values replaced by the sample mean), categorical variables as
# counts of the observed answers.
# Table 2: mean ± SD of perceived pain and willingness to donate time.
#
# pip install numpy pandas

import os
import pandas as pd
from cspet_functions import DATA_DIR, RESULTS_DIR, load_psychosocial, load_task

# ------------------------------- SETTINGS -------------------------------
CONTINUOUS = {'age_rec': 'Age (years)', 'household_income_rec': 'Yearly household income (1-7)',
              'education_level': 'Education level (1-6)', 'political_orient_rec': 'Political orientation (1-5)',
              'religiosity': 'Religiosity (0-100)', 'bpi_avg_5_9a': 'Current pain levels (BPI)',
              'fop_total': 'Fear of pain', 'pcs_total': 'Pain catastrophizing',
              'exposure_pain_others': "Exposure to others' pain", 'IRI_EC': 'IRI empathic care',
              'IRI_PD': 'IRI personal distress', 'IRI_PT': 'IRI perspective taking', 'IRI_FS': 'IRI fantasy',
              'sra_total': 'Altruism', 'mesx_total': 'Moral expansiveness', 'swa_total': 'Solidarity with animals',
              'aas_total': 'Attitudes toward animals', 'sdo_total': 'Social dominance orientation',
              'ss_total': 'Speciesism'}
CATEGORICAL = {'gender_rec': ('Gender', {1: 'Woman', 2: 'Man'}),
               'ethnicity_groups': ('Ethnicity', {1: 'Australian or New Zealander', 2: 'European or American',
                                                  3: 'Middle Eastern', 4: 'Asian'}),
               'pets': ('Pets', {0: 'None', 1: 'Yes, in the past or present', 2: 'Yes, both in the past and present'}),
               'diet_rec': ('Diet', {1: 'Omnivore', 2: 'Flexitarian/reducitarian', 3: 'Pescetarian',
                                     4: 'Vegetarian', 5: 'Vegan'}),
               'chronic_pain_12lastmonths': ('Chronic pain in past 12 months', {0: 'No', 1: 'Yes'})}
SPECIES = {'human': 'Humans', 'animal': 'Animals', 'pet': 'Pets', 'food': 'Farmed animals'}
# -------------------------------------------------------------------------

data = load_psychosocial()
observed = pd.read_csv(os.path.join(DATA_DIR, 'psychosocial_n354.csv'))   # without imputation

# ---- Table 1 ----
rows = []
for v, label in CONTINUOUS.items():
    rows.append({'variable': label, 'level': '', 'value': f'{data[v].mean():.2f} ± {data[v].std():.2f}'})
for v, (label, levels) in CATEGORICAL.items():
    n = observed[v].notna().sum()
    for code, level in levels.items():
        rows.append({'variable': f'{label} (N = {n})', 'level': level, 'value': (observed[v] == code).sum()})
table1 = pd.DataFrame(rows)
table1.to_csv(os.path.join(RESULTS_DIR, 'table1_sample.csv'), index=False)
print(f'Table 1 (N = {len(data)})')
print(table1.to_string(index=False))


# ---- Table 2 ----
def task_table(d):
    rows = []
    for measure, label in [('painper', 'Perceived pain (0-100)'), ('time', 'Prosocial intentions (0-100)')]:
        for cond, cond_label in [('nopain', 'No pain'), ('pain', 'Pain')]:
            row = {'measure': label, 'condition': cond_label}
            for sp, sp_label in SPECIES.items():
                x = d[f'{measure}_{sp}_{cond}']
                row[sp_label] = f'{x.mean():.2f} ± {x.std():.2f}'
            rows.append(row)
    return pd.DataFrame(rows)


table2 = task_table(data)
table2.to_csv(os.path.join(RESULTS_DIR, 'table2_task_n354.csv'), index=False)
print(f'\nTable 2 (N = {len(data)}, as published)')
print(table2.to_string(index=False))

task = load_task()
table2_all = task_table(task)
table2_all.to_csv(os.path.join(RESULTS_DIR, 'table2_task_n407.csv'), index=False)
print(f'\nTable 2 for all participants who completed the task (N = {len(task)})')
print(table2_all.to_string(index=False))
