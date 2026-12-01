#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Linear mixed-effects models of perceived pain and willingness to donate time (Table 3)
#
# LMEM 1 and 2: humans vs animals (mean of pets and farmed animals); LMEM 3 and 4: pets vs farmed
# animals. Fixed effects: species, pain condition and their interaction; random intercept per
# participant; one observation per participant and condition (the condition means).
#
# We ran the published models in jamovi (GAMLj). Here they are fitted with statsmodels using the
# same coding (-0.5/+0.5), so each estimate is the difference between the two levels and
# F = t^2. df = observations - participants - 3, which gives the same p values as jamovi.
# Post hoc comparisons are differences between cell means (unadjusted p, as reported, and
# Bonferroni for the 4 comparisons). Hedges' g = t / sqrt(N) * (1 - 3 / (4N - 9)).
# The long-format data are saved as well (results/lmem_long_*.csv) to run the models in jamovi.
#
# pip install numpy scipy pandas statsmodels

import os
import pandas as pd
from cspet_functions import RESULTS_DIR, load_task, lmem

# ------------------------------- SETTINGS -------------------------------
PAIRS = [('human', 'animal'), ('pet', 'food')]     # food = farmed animals
OUTCOMES = ['painper', 'time']
# -------------------------------------------------------------------------

task = load_task()
N = len(task)

effects, posthoc = [], []
n_model = 0
for sp1, sp2 in PAIRS:
    # long format: one row per participant, species and pain condition
    long = pd.concat([pd.DataFrame({'participant_id': task['participant_id'], 'species': sp,
                                    'pain': cond, 'painper': task[f'painper_{sp}_{cond}'],
                                    'time': task[f'time_{sp}_{cond}']})
                      for sp in [sp1, sp2] for cond in ['nopain', 'pain']], ignore_index=True)
    long.to_csv(os.path.join(RESULTS_DIR, f'lmem_long_{sp1}_{sp2}.csv'), index=False)

    for dv in OUTCOMES:
        n_model += 1
        model = f'LMEM {n_model}'
        eff, ph, n_obs = lmem(long, dv, sp1, sp2, N)
        effects += [{'model': model, 'DV': dv, **r} for r in eff]
        posthoc += [{'model': model, 'DV': dv, **r} for r in ph]
        print(f'\n===== {model}: {dv} ~ species ({sp1} vs {sp2}) * pain + (1 | participant), '
              f'{n_obs} observations =====')
        print(pd.DataFrame(eff).round(3).to_string(index=False))
        print(pd.DataFrame(ph).round(3).to_string(index=False))

pd.DataFrame(effects).to_csv(os.path.join(RESULTS_DIR, 'table3_lmem.csv'), index=False)
pd.DataFrame(posthoc).to_csv(os.path.join(RESULTS_DIR, 'table3_posthoc.csv'), index=False)
