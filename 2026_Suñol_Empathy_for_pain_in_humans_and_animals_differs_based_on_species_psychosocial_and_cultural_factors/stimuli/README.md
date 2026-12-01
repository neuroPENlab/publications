# C-SPET stimuli

The 36 images of the Cross-Species Pain Empathy Task (Figure 1 of the article): body parts of humans, pets (cats and dogs) and farmed animals (cows and pigs), 4 no-pain and 8 pain images per species (1240 × 886 px PNG files). After each image, participants answered two visual analogue scales (0–100): *How much physical pain is the subject experiencing?* and *How much of your weekly free time would you personally dedicate to helping the subject recover from the physical pain they are experiencing?*

`stimuli_list.csv` describes each image:

| Column | Content |
|---|---|
| `file` | file name, `<species>_<condition>_<nn>.png` |
| `image_id` | id of the image in the piloted pool |
| `design_code` | code used in the original data: species (`H` human, `P` pet, `F` farmed) _ pain level (`NP` no pain, `LP` low pain, `HP` high pain) _ number |
| `species` | human, pet, farmed |
| `condition` | nopain, pain (low and high pain are analysed together as pain in the article) |
| `pain_level` | none, low, high |
| `position_order1`, `position_order2` | position in each of the two counterbalanced presentation orders |
| `source` | database or image bank and id of the original image |

## Sources and reuse

The images were cropped and resized from the originals. Images 38 and 47 are two different crops of the same photograph.

| Source | Images | Terms |
|---|---|---|
| DIsgust-RelaTed-Images database (DIRTI; Haberkamp et al., 2017; https://doi.org/10.5281/zenodo.167037) | 7 human | CC BY-NC 4.0 |
| Empathy for Pain Stimuli System, limb set (EPSS-limb; Meng et al., 2024; https://osf.io/muyah/) | 3 human | free for research, please cite the database |
| Open Affective Standardized Image Set (OASIS; Kurdi et al., 2017) | 2 human | free for research, please cite the database |
| We Animals Media (https://weanimalsmedia.org) | 12 animal | We Animals Media licence (non-commercial, credit required); not redistributed here |
| Adobe Stock (https://stock.adobe.com) | 8 animal (+4 whose source id was not recorded) | Adobe Stock licence; not redistributed here |

The human images are available in the OSF project of the study (https://osf.io/hqkv5/). The animal images can be obtained from We Animals Media and Adobe Stock with the ids in `stimuli_list.csv`, or by contacting us.
