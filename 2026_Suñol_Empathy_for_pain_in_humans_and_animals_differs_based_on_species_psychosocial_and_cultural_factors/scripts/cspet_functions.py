#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Functions shared by the analysis scripts: loading the data, mixed-effects models,
# cross-validated CCA, loading plots, mediation and Hedges' g.

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy import stats
from scipy.stats import ttest_ind
from sklearn.cross_decomposition import CCA
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.multitest import multipletests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data')
RESULTS_DIR = os.path.join(ROOT, 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)

# task means in the pain condition (food = farmed animals)
TASK_PAIN = ['painper_human_pain', 'painper_pet_pain', 'painper_food_pain',
             'time_human_pain', 'time_pet_pain', 'time_food_pain']

# names used in the figures
LABELS = {
    'age_rec': 'Age', 'gender_rec': 'Gender (man)', 'political_orient_rec': 'Political Orientation',
    'household_income_rec': 'Household Income', 'education_level': 'Education Level',
    'religiosity': 'Religiosity', 'diet_rec': 'Plant-forward Diet', 'pets': 'Cohabiting with Pets',
    'ethnicity_asian': 'Asian Ethnicity', 'ethnicity_euroamerican': 'European/American Ethnicity',
    'ethnicity_midest': 'Middle Eastern Ethnicity', 'chronic_pain_diagnosis': 'Chronic Pain Diagnosis',
    'chronic_pain_12lastmonths': 'Chronic Pain (past 12 months)',
    'exposure_pain_others': "Past Exposure to Others' Pain", 'bpi_avg_5_9a': 'Current Pain (BPI)',
    'fop_total': 'Fear of Pain', 'pcs_total': 'Pain Catastrophizing', 'IRI_FS': 'Fantasy',
    'IRI_EC': 'Empathic Care', 'IRI_PT': 'Perspective Taking', 'IRI_PD': 'Personal Distress',
    'swa_total': 'Solidarity with Animals', 'mesx_total': 'Moral Expansiveness', 'sra_total': 'Altruism',
    'aas_total': 'Positive Attitudes toward A.', 'ss_total': 'Speciesism', 'sdo_total': 'Social Dominance',
    'painper_human_pain': 'Pain in Humans', 'painper_pet_pain': 'Pain in Pets',
    'painper_food_pain': 'Pain in Farmed Animals', 'time_human_pain': 'Time to Humans',
    'time_pet_pain': 'Time to Pets', 'time_food_pain': 'Time to Farmed Animals',
    'painper_animal>human': 'Pain Animals > Humans', 'time_animal>human': 'Time Animals > Humans',
    'painper_pet>food': 'Pain Pets > Farmed A.', 'time_pet>food': 'Time Pets > Farmed A.'}


def load_task():
    """C-SPET condition means of the 407 participants."""
    return pd.read_csv(os.path.join(DATA_DIR, 'cspet_task_n407.csv'))


def load_psychosocial(impute=True):
    """Psychosocial and task data of the 354 participants with > 75% complete questionnaires.
    Missing values are replaced by the sample mean, except gender, ethnicity and the task means
    of the no-pain condition (see data/README.md)."""
    psy = pd.read_csv(os.path.join(DATA_DIR, 'psychosocial_n354.csv'))
    data = psy.merge(load_task(), on='participant_id', how='left')
    if impute:
        cols = [c for c in psy.columns if c not in ['participant_id', 'gender_rec', 'ethnicity_groups']]
        cols += TASK_PAIN
        data[cols] = data[cols].fillna(data[cols].mean())
    return data


def cca_sample(impute=True):
    """Sample of the CCA models (N = 338): participants with known gender and one of the four
    main ethnicity groups, with dummies for the ethnicity groups (Australian/NZ = reference)."""
    data = load_psychosocial(impute)
    data = data[data['ethnicity_groups'].isin([1, 2, 3, 4]) & data['gender_rec'].notna()]
    data['ethnicity_euroamerican'] = (data['ethnicity_groups'] == 2).astype(int)
    data['ethnicity_midest'] = (data['ethnicity_groups'] == 3).astype(int)
    data['ethnicity_asian'] = (data['ethnicity_groups'] == 4).astype(int)
    return data.reset_index(drop=True)


def hedges_g(t, n):
    """Hedges' g of a within-subject effect from its t value, with the labels of Table 3."""
    g = t / np.sqrt(n) * (1 - 3 / (4 * n - 9))
    if abs(g) < 0.2:
        size = 'v. small'
    elif abs(g) < 0.5:
        size = 'small'
    elif abs(g) < 0.8:
        size = 'medium'
    elif abs(g) < 1.2:
        size = 'large'
    else:
        size = 'v. large'
    return g, size


def lmem(d, dv, sp1, sp2, n):
    """Mixed-effects model dv ~ species * pain + (1 | participant) with the factors coded -0.5/+0.5
    (sp1 = +0.5, pain = +0.5), and post hoc comparisons between cell means (see s02).
    d has one row per observation with columns participant_id, species, pain and dv."""
    d = d.dropna(subset=[dv]).copy()
    d['sp'] = np.where(d['species'] == sp1, 0.5, -0.5)
    d['pi'] = np.where(d['pain'] == 'pain', 0.5, -0.5)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        fit = smf.mixedlm(f'{dv} ~ sp * pi', d, groups=d['participant_id']).fit(reml=True)
    b = fit.fe_params.values                     # Intercept, sp, pi, sp:pi
    V = fit.cov_params().iloc[:4, :4].values
    df = len(d) - d['participant_id'].nunique() - 3

    def test(L):
        est, se = L @ b, np.sqrt(L @ V @ L)
        t = est / se
        g, size = hedges_g(t, n)
        return {'estimate': est, 'SE': se, 't': t, 'p': 2 * stats.t.sf(abs(t), df), 'df': df,
                'hedges_g': g, 'size': size}

    def cell(sp, pain):                          # contrast vector of one cell mean
        s = 0.5 if sp == sp1 else -0.5
        p = 0.5 if pain == 'pain' else -0.5
        return np.array([1, s, p, s * p])

    effects = []
    for term, L in [(f'Species ({sp1}-{sp2})', [0, 1, 0, 0]), ('Pain intensity', [0, 0, 1, 0]),
                    ('Interaction', [0, 0, 0, 1])]:
        r = test(np.array(L))
        effects.append({'predictor': term, 'F': r['t'] ** 2, **r})
    posthoc = []
    for c1, c2 in [((sp1, 'nopain'), (sp1, 'pain')), ((sp2, 'nopain'), (sp2, 'pain')),
                   ((sp1, 'nopain'), (sp2, 'nopain')), ((sp1, 'pain'), (sp2, 'pain'))]:
        r = test(cell(*c1) - cell(*c2))
        posthoc.append({'comparison': f'{c1[0]}_{c1[1]} - {c2[0]}_{c2[1]}', **r,
                        'p_bonferroni': min(4 * r['p'], 1)})
    return effects, posthoc, len(d)


def canonical_corr(cca, X, Y):
    """Correlation between the X and Y canonical variates of each component."""
    xs, ys = cca.transform(X, Y)
    return np.array([np.corrcoef(xs[:, k], ys[:, k])[0, 1] for k in range(xs.shape[1])])


def run_cca(data, x_vars, y_vars, name, xlim, n_components=2, n_perm=10000, seed=42):
    """Cross-validated CCA as described in the Methods. Results are saved as results/<name>_*.
    Returns the canonical variate scores of the predictors (CCA fitted on all participants)."""
    X = StandardScaler().fit_transform(data[x_vars])
    Y = StandardScaler().fit_transform(data[y_vars])

    # 5-fold cross-validation stratified by gender; in each fold the CCA is fitted on the
    # training set and tested on the test set, with p values from permuting Y in the test set
    np.random.seed(seed)
    kfold = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    r, p, balance = [], [], []
    for fold, (train, test) in enumerate(kfold.split(X, data['gender_rec']), start=1):
        print(f'Fold {fold}: training set = {len(train)}, test set = {len(test)}')
        cca = CCA(n_components=min(len(x_vars), len(y_vars))).fit(X[train], Y[train])
        r_fold = canonical_corr(cca, X[test], Y[test])
        null = np.array([canonical_corr(cca, X[test], np.random.permutation(Y[test]))
                         for _ in range(n_perm)])
        r.append(r_fold)
        p.append((np.sum(null >= r_fold, axis=0) + 1) / (n_perm + 1))

        # the training and test sets should not differ in the predictors (Welch t tests, FDR)
        p_bal = [ttest_ind(data[v].iloc[train], data[v].iloc[test], equal_var=False).pvalue
                 for v in x_vars]
        balance.append(pd.DataFrame({'fold': fold, 'variable': x_vars, 'p': p_bal,
                                     'p_fdr': multipletests(p_bal, method='fdr_bh')[1]}))

    r, p = np.array(r), np.array(p)
    cv = pd.DataFrame({'component': np.arange(1, r.shape[1] + 1),
                       'mean_r': r.mean(axis=0), 'sd_r': r.std(axis=0), 'mean_p': p.mean(axis=0),
                       'variance_explained': r.mean(axis=0) ** 2})
    cv.to_csv(f'{RESULTS_DIR}/{name}_crossvalidation.csv', index=False)
    print('\nCross-validated canonical correlations (mean across folds):')
    print(cv.round(4).to_string(index=False))

    balance = pd.concat(balance)
    balance.to_csv(f'{RESULTS_DIR}/{name}_fold_balance.csv', index=False)
    print(f'Training vs test sets: smallest p = {balance.p.min():.3f}, '
          f'smallest FDR p = {balance.p_fdr.min():.3f}')

    plt.figure(figsize=(5, 4))
    plt.plot(cv['component'], cv['mean_r'], marker='o')
    plt.xlabel('Number of Canonical Components')
    plt.ylabel('Cross-Validated Canonical Correlation')
    plt.title('Scree Plot of Cross-Validated Canonical Correlations')
    plt.tight_layout()
    plt.savefig(f'{RESULTS_DIR}/{name}_scree.png', dpi=300)
    plt.close()

    # canonical loadings of the CCA fitted on all participants
    cca = CCA(n_components=n_components).fit(X, Y)
    loadings = pd.DataFrame(np.vstack([cca.x_loadings_, cca.y_loadings_]), index=x_vars + y_vars,
                            columns=[f'component{k + 1}' for k in range(n_components)])
    loadings.to_csv(f'{RESULTS_DIR}/{name}_loadings_all.csv')
    for k in range(n_components):
        title = f'Component {k + 1} explains {100 * cv.variance_explained[k]:.1f}% of cross-validated variance'
        top = plot_loadings(loadings[f'component{k + 1}'], y_vars, k + 1, title, xlim,
                            f'{RESULTS_DIR}/{name}_loadings_component{k + 1}.png')
        top.to_csv(f'{RESULTS_DIR}/{name}_loadings_component{k + 1}_top30.csv', header=['loading'])
        print(f'\nComponent {k + 1}, top 30% loadings:')
        print(top.round(3).to_string())
    return cca.transform(X)


def plot_loadings(loadings, y_vars, comp, title, xlim, path):
    """Loadings above the 70th percentile of |loading| (Figures 3 and 4): outcomes first
    (perceived pain in red, time in green), then predictors (blue), positive before negative."""
    top = loadings[loadings.abs() >= np.percentile(loadings.abs(), 70)]
    order = sorted(top.index, key=lambda v: (v not in y_vars, top[v] < 0, -abs(top[v])))
    top = top[order]
    colors = ['red' if v.startswith('painper') else 'green' if v.startswith('time') else 'blue'
              for v in top.index]
    plt.figure(figsize=(8, 5))
    plt.barh([LABELS[v] for v in top.index], top, color=colors)
    plt.gca().invert_yaxis()
    plt.xlim(xlim)
    plt.xlabel(f'Canonical Loadings for Component {comp}')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close()
    return top


def mediation(data, x, m, y, n_boot=5000, seed=42):
    """Mediation X -> M -> Y with OLS: a (X -> M), b (M -> Y, controlling for X), c (X -> Y) and
    c' (X -> Y, controlling for M). 95% CI of the indirect effect a*b from bootstrap resamples."""
    d = pd.DataFrame({'X': data[x], 'M': data[m], 'Y': data[y]})
    fit_a = smf.ols('M ~ X', d).fit()
    fit_b = smf.ols('Y ~ M + X', d).fit()
    fit_c = smf.ols('Y ~ X', d).fit()
    res = {'X': x, 'M': m, 'Y': y,
           'a': fit_a.params['X'], 'p_a': fit_a.pvalues['X'],
           'b': fit_b.params['M'], 'p_b': fit_b.pvalues['M'],
           'c': fit_c.params['X'], 'p_c': fit_c.pvalues['X'],
           'c_prime': fit_b.params['X'], 'p_c_prime': fit_b.pvalues['X'],
           'ab': fit_a.params['X'] * fit_b.params['M'], 'R2': fit_b.rsquared, 'AIC': fit_b.aic}

    np.random.seed(seed)
    ab = []
    for _ in range(n_boot):
        s = d.sample(frac=1, replace=True)
        a = np.polyfit(s['X'], s['M'], 1)[0]
        b = np.linalg.lstsq(np.c_[np.ones(len(s)), s['M'], s['X']], s['Y'], rcond=None)[0][1]
        ab.append(a * b)
    res['ab_ci_low'], res['ab_ci_high'] = np.percentile(ab, [2.5, 97.5])

    if res['p_a'] < .05 and res['p_b'] < .05:
        res['mediation'] = 'full' if res['p_c_prime'] >= .05 else 'partial'
    else:
        res['mediation'] = 'none'

    print(f"\n{x} -> {m} -> {y}")
    print(f"  a = {res['a']:.3f} (p = {res['p_a']:.3f}), b = {res['b']:.3f} (p = {res['p_b']:.3f}), "
          f"c = {res['c']:.3f} (p = {res['p_c']:.3f}), c' = {res['c_prime']:.3f} (p = {res['p_c_prime']:.3f})")
    print(f"  a*b = {res['ab']:.3f}, 95% CI [{res['ab_ci_low']:.3f}, {res['ab_ci_high']:.3f}], "
          f"{res['mediation']} mediation")
    return res
