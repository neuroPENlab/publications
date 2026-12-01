#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Figure 2: perceived pain (top) and willingness to donate time (bottom), humans vs animals
# (left) and pets vs farmed animals (right). Mean and SEM of the 407 participants. Stars are the
# post hoc comparisons between species from s02 (* p < .05, ** p < .01, *** p < .001).
# The example images and titles of the published figure were added in PowerPoint.
#
# Run s02_lmem_table3.py first.
#
# pip install pandas scipy matplotlib

import os
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import sem
from cspet_functions import RESULTS_DIR, load_task

# ------------------------------- SETTINGS -------------------------------
PAIRS = [('human', 'animal', 'Human', 'Animal', ['gold', 'cornflowerblue']),
         ('pet', 'food', 'Pet', 'Farmed Animal', ['cyan', 'darkseagreen'])]
YLABEL = {'painper': 'Perceived Pain (0–100)', 'time': 'Willingness to Donate Time (0–100)'}
# -------------------------------------------------------------------------

task = load_task()
posthoc = pd.read_csv(os.path.join(RESULTS_DIR, 'table3_posthoc.csv')).set_index(['DV', 'comparison'])

fig, axs = plt.subplots(2, 4, figsize=(16, 9), sharey=True)
for row, dv in enumerate(['painper', 'time']):
    col = 0
    for sp1, sp2, label1, label2, colors in PAIRS:
        for cond in ['nopain', 'pain']:
            ax = axs[row, col]
            x1, x2 = task[f'{dv}_{sp1}_{cond}'].dropna(), task[f'{dv}_{sp2}_{cond}'].dropna()
            means = [x1.mean(), x2.mean()]
            ax.bar([0, 1], means, yerr=[sem(x1), sem(x2)], capsize=5, color=colors, edgecolor='black')
            ax.set_xticks([0, 1])
            ax.set_xticklabels([label1, label2], fontsize=12)
            ax.set_ylim(0, 100)
            ax.text(0.5, 95, 'PAIN' if cond == 'pain' else 'NO PAIN', fontsize=14, ha='center')

            p = posthoc.loc[(dv, f'{sp1}_{cond} - {sp2}_{cond}'), 'p']
            stars = '***' if p < .001 else '**' if p < .01 else '*' if p < .05 else ''
            if stars:
                y = max(means) + 10
                ax.plot([0.2, 0.8], [y, y], color='rebeccapurple', lw=2)
                ax.text(0.5, y + 1, stars, ha='center', fontsize=18, color='rebeccapurple')
            if col in (0, 2):
                ax.set_ylabel(YLABEL[dv], fontsize=13)
                ax.yaxis.set_tick_params(labelleft=True)
            col += 1

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, 'fig02_task_bars.png'), dpi=300)
print('Saved results/fig02_task_bars.png')
