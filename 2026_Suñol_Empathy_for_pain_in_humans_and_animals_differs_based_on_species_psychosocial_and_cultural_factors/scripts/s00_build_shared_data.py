#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__author__ = "Maria Suñol, PhD"
__institution__ = "University of Barcelona"

# Builds the files in data/ and stimuli/ from the original study files. It is included to show
# where every shared value comes from, but it cannot be run from this repository because its
# inputs contain the participant ids of the recruitment system (SONA).
#
# 1. Task data, N = 407: mean perceived pain and time per participant and condition. Pain =
#    mean of the low- and high-pain image means. The animal columns are kept as stored in the
#    original file (one participant has no farmed-animal time ratings in the pain condition,
#    so their time_animal_pain is missing, as in LMEM 2).
# 2. Psychosocial data, N = 354: only the variables of Table 1 and the CCA, before mean
#    imputation (load_psychosocial() in cspet_functions.py imputes them again).
# 3. Stimuli: the 36 images renamed by category, with their original id, position in the two
#    presentation orders and source.
# 4. Trial-level ratings, N = 407: perceived pain and time for each image (used in s05).
#
# SONA ids are replaced by P001-P407 in increasing SONA id order, which keeps the row order of
# the original files (the CCA folds depend on it). The key is saved outside the repository.
#
# pip install numpy pandas openpyxl

import os, re, shutil
import numpy as np, pandas as pd

# ------------------------------- SETTINGS -------------------------------
ROOT = '/Users/msunol/Documents/PainMelb/HAPPR/MainStudy'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TASK_FILE = ROOT + '/OutputData_Final/HAPPR_task_mainoutput_python.xlsx'            # N = 407
TRIAL_FILE = ROOT + '/OutputData_Final/final_task_DB/task_trial_DB.xlsx'            # N = 407, trial level
PSY_FILE = ROOT + '/PLS_CCA_def/CCA/DB_CCA/HAPPR1_final_CCA_short_clean.xlsx'       # N = 354, imputed
RAW_FILE = ROOT + '/OutputData_Final/FINAL_DBs/HAPPR_final_corr.xlsx'               # N = 407, not imputed
REDCAP_ORDER1 = ROOT + '/OutputData_Final/REP1/HAPPRtask_DATA_2023-10-30_0034.csv'  # image order 1
IMG_ORDER1 = ROOT + '/Images/MainImages_1'   # files <position>_<image id>.png
IMG_ORDER2 = ROOT + '/Images/MainImages_2'

KEY_FILE = os.path.dirname(ROOT) + '/GithubCode/_private_do_not_share/participant_key_sona_id.csv'   # outside the repository
DATA_DIR = REPO + '/data'
STIM_DIR = REPO + '/stimuli'

TASK_VARS = [f'{m}_{s}_{c}' for m in ['painper', 'time']
             for s in ['human', 'pet', 'food', 'animal'] for c in ['nopain', 'pain']]
PSY_VARS = ['age_rec', 'gender_rec', 'ethnicity_groups', 'political_orient_rec',
            'household_income_rec', 'education_level', 'religiosity', 'diet_rec', 'pets',
            'chronic_pain_diagnosis', 'chronic_pain_12lastmonths', 'exposure_pain_others',
            'bpi_avg_5_9a', 'fop_total', 'pcs_total',
            'IRI_FS', 'IRI_EC', 'IRI_PT', 'IRI_PD', 'swa_total', 'mesx_total', 'sra_total',
            'aas_total', 'ss_total', 'sdo_total']
NOT_IMPUTED = ['gender_rec', 'ethnicity_groups']   # left missing in the original analysis

# Image source, from the original file names of the piloted images (Pilots.zip,
# RedCap_Image_Order/All_original_order). Image 35 (AM_Low_Pet_Cat_1) is a crop of WAM28953.
# The originals of ids 51-55 (added in the second pilot) were not kept.
SOURCE = {1: 'EPSS-limb (Arm_58.1)', 3: 'DIRTI (1198, neutral)', 4: 'EPSS-limb (Hand_49.1)',
          6: 'DIRTI (1195, neutral)', 7: 'Adobe Stock (517522636)', 8: 'WeAnimalsMedia (WAM10209)',
          9: 'WeAnimalsMedia (WAM29894)', 10: 'WeAnimalsMedia (WAM9138)', 12: 'WeAnimalsMedia (WAM24717)',
          13: 'DIRTI (1167)', 16: 'DIRTI (1157)', 17: 'DIRTI (1161)', 18: 'DIRTI (1179)',
          22: 'EPSS-limb (67.2)', 24: 'OASIS (Injury 1)', 27: 'OASIS (Injury 3)', 28: 'DIRTI (1181)',
          32: 'Adobe Stock (108727100)', 34: 'Adobe Stock (427916424)', 35: 'WeAnimalsMedia (WAM28953)',
          36: 'WeAnimalsMedia (WAM22455)', 37: 'WeAnimalsMedia (WAM4232)', 38: 'WeAnimalsMedia (WAM4277)',
          39: 'WeAnimalsMedia (WAM7838)', 41: 'Adobe Stock (207789336)', 42: 'Adobe Stock (247143187)',
          43: 'Adobe Stock (250197411)', 44: 'Adobe Stock (272139958)', 46: 'Adobe Stock (372242808)',
          47: 'WeAnimalsMedia (WAM4277)', 49: 'WeAnimalsMedia (WAM26212)', 50: 'WeAnimalsMedia (WAM28317)',
          51: 'not recorded', 52: 'not recorded', 54: 'not recorded', 55: 'not recorded'}
# -------------------------------------------------------------------------

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(STIM_DIR + '/images', exist_ok=True)
os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)

# ---- participant ids ---------------------------------------------------------
task = pd.read_excel(TASK_FILE)
assert task['sona_id'].is_unique and len(task) == 407
key = pd.DataFrame({'sona_id': np.sort(task['sona_id'].values)})
key['participant_id'] = [f'P{i:03d}' for i in range(1, len(key) + 1)]
key.to_csv(KEY_FILE, index=False)
to_pid = dict(zip(key['sona_id'], key['participant_id']))

# ---- 1. task data, N = 407 -----------------------------------------------------
out = task[['sona_id'] + TASK_VARS].copy()
out.insert(0, 'participant_id', out.pop('sona_id').map(to_pid))
out = out.sort_values('participant_id')
out.to_csv(DATA_DIR + '/cspet_task_n407.csv', index=False, float_format='%.10g')
print('task data:', out.shape)

# ---- 2. psychosocial data, N = 354 (non-imputed values) ------------------------
psy = pd.read_excel(PSY_FILE).set_index('sona_id')
raw = pd.read_excel(RAW_FILE, sheet_name='HAPPR_summarized').set_index('sona_id').loc[psy.index]
assert psy.index.is_monotonic_increasing and len(psy) == 354
shared = psy[PSY_VARS].copy()
for v in PSY_VARS:
    if v in NOT_IMPUTED:
        continue
    # imputed cells: missing in the raw file, or (one participant, pets) changed in the raw file
    # after the analysis file was made; both were imputed in the analysis and are left empty here.
    imputed = raw[v].isna() | ~np.isclose(raw[v].astype(float), psy[v].astype(float))
    shared.loc[imputed, v] = np.nan
    # check: the mean of the remaining values gives back the analysis file
    assert np.allclose(psy.loc[imputed, v], shared[v].mean()), v
# task values in the analysis file are the same as in the task file, except that missing
# pain-condition means (one participant, 3 values) were imputed with the mean of the N = 354
# sample; missing no-pain means were left missing
t = task.set_index('sona_id').loc[psy.index]
for c in TASK_VARS:
    obs = t[c].notna()
    assert np.allclose(t.loc[obs, c], psy.loc[obs, c]), c
    assert psy.loc[~obs, c].isna().all() or np.allclose(psy.loc[~obs, c], t[c].mean()), c
    print(f'  {c}: {(~obs).sum()} missing in the N = 354 sample,',
          'imputed' if psy.loc[~obs, c].notna().any() else 'left missing')
shared.insert(0, 'participant_id', shared.index.map(to_pid))
shared.to_csv(DATA_DIR + '/psychosocial_n354.csv', index=False, float_format='%.10g')
print('psychosocial data:', shared.shape)
print('values imputed in the analysis:', shared[PSY_VARS].isna().sum()[lambda s: s > 0].to_dict())

# ---- 3. stimuli ------------------------------------------------------------------
# Condition of each image: match the REDCap columns pain_<position>_<image id> (order 1) with
# the trial-level columns pain_<H|P|F>_<NP|LP|HP>_<n> of the same participants.
trials = pd.read_excel(TRIAL_FILE)
redcap = pd.read_csv(REDCAP_ORDER1, dtype=str)
redcap['sona_id'] = pd.to_numeric(redcap['sona_id'], errors='coerce')
redcap = redcap.dropna(subset=['sona_id']).drop_duplicates('sona_id', keep='last')
both = trials[trials['task_order'] == 1].merge(redcap, on='sona_id', suffixes=('', '_rc'))
trial_cols = [c for c in trials.columns if re.fullmatch(r'pain_[HPF]_(NP|LP|HP)_\d', c)]
code_of = {}
for rc in [c for c in redcap.columns if re.fullmatch(r'pain_\d+_\d+', c)]:
    a = pd.to_numeric(both[rc], errors='coerce')
    hits = [tc for tc in trial_cols
            if (np.abs(a - pd.to_numeric(both[tc], errors='coerce')) < 1e-9).mean() > 0.95]
    assert len(hits) == 1, (rc, hits)
    code_of[int(rc.split('_')[2])] = hits[0].replace('pain_', '')

pos1 = {int(f.split('_')[1][:-4]): int(f.split('_')[0]) for f in os.listdir(IMG_ORDER1) if f.endswith('.png')}
pos2 = {int(f.split('_')[1][:-4]): int(f.split('_')[0]) for f in os.listdir(IMG_ORDER2) if f.endswith('.png')}
assert set(pos1) == set(pos2) == set(code_of) and len(code_of) == 36

species = {'H': 'human', 'P': 'pet', 'F': 'farmed'}
level = {'NP': 'none', 'LP': 'low', 'HP': 'high'}
rows = []
for img_id, code in code_of.items():
    sp, lv, n = code.split('_')
    rows.append({'image_id': img_id, 'design_code': code, 'species': species[sp],
                 'condition': 'nopain' if lv == 'NP' else 'pain', 'pain_level': level[lv],
                 'position_order1': pos1[img_id], 'position_order2': pos2[img_id],
                 'source': SOURCE[img_id]})
stim = pd.DataFrame(rows)
stim['sp_order'] = stim['species'].map({'human': 0, 'pet': 1, 'farmed': 2})
stim['lv_order'] = stim['pain_level'].map({'none': 0, 'low': 1, 'high': 2})
stim = stim.sort_values(['sp_order', 'condition', 'lv_order', 'design_code'],
                        ascending=[True, False, True, True]).drop(columns=['sp_order', 'lv_order'])
stim['n'] = stim.groupby(['species', 'condition']).cumcount() + 1
stim.insert(0, 'file', stim['species'] + '_' + stim['condition'] + '_' + stim['n'].map('{:02d}'.format) + '.png')
stim = stim.drop(columns='n')
for _, r in stim.iterrows():
    shutil.copy2(f"{IMG_ORDER1}/{r['position_order1']}_{r['image_id']}.png", f"{STIM_DIR}/images/{r['file']}")
stim.to_csv(STIM_DIR + '/stimuli_list.csv', index=False)
print(stim.to_string(index=False))

# ---- 4. trial-level ratings, N = 407 ------------------------------------------------
file_of = dict(zip(stim['design_code'], stim['file'].str.replace('.png', '', regex=False)))
rows = []
for code, image in file_of.items():
    sp = stim.loc[stim['design_code'] == code].iloc[0]
    rows.append(pd.DataFrame({'participant_id': trials['sona_id'].map(to_pid), 'image': image,
                              'species': sp['species'], 'condition': sp['condition'],
                              'painper': pd.to_numeric(trials[f'pain_{code}'], errors='coerce'),
                              'time': pd.to_numeric(trials[f'time_{code}'], errors='coerce')}))
long = pd.concat(rows, ignore_index=True)
assert long['participant_id'].notna().all() and long['participant_id'].nunique() == 407
order = {img: i for i, img in enumerate(file_of.values())}                     # same order as stimuli_list.csv
long = long.sort_values(['participant_id', 'image'], key=lambda c: c.map(order) if c.name == 'image' else c)
# check: the trial ratings give back the condition means of the task file
# (no pain = mean of 4 images; pain = mean of the low- and high-pain image means)
lv = long.assign(level=long['image'].map(dict(zip(stim['file'].str[:-4], stim['pain_level']))))
means = lv.groupby(['participant_id', 'species', 'level'])[['painper', 'time']].mean().unstack('level')
tk = out.set_index('participant_id')
for m in ['painper', 'time']:
    for sp, name in [('human', 'human'), ('pet', 'pet'), ('farmed', 'food')]:
        x = means[m].xs(sp, level='species').loc[tk.index]
        assert np.allclose(x['none'], tk[f'{m}_{name}_nopain'], equal_nan=True), (m, sp)
        both_levels = x['low'].notna() & x['high'].notna()
        assert np.allclose((x['low'] + x['high'])[both_levels] / 2, tk.loc[both_levels, f'{m}_{name}_pain']), (m, sp)
        # participants with all the low- or all the high-pain ratings of a species missing (incomplete task)
        print(f'  {m} {sp}: {(~both_levels).sum()} participants without low- or high-pain ratings')
long.to_csv(DATA_DIR + '/cspet_trials_n407.csv', index=False, float_format='%.10g')
print('trial data:', long.shape, long[['painper', 'time']].isna().sum().to_dict())
