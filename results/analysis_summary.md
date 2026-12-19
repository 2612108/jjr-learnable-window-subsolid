# Bài 15 prespecified analysis: summary

Generated 2026-12-19T17:11:12 by `src/analysis.py` from the locked protocol (protocol/Protocol_v1.md (v1 + Amendments 1-2 + operational note + RetinaNet settings)). 10,000 participant-level paired bootstrap resamples (seed 15). Differences are in percentage points (pp).

Runs analysed: A0_11n_s0, A1_11n_s0, A2_11n_s0, A3_11n_s0, A0_11n_s1, A1_11n_s1, A2_11n_s1, A3_11n_s1, A0_11n_s2, A1_11n_s2, A2_11n_s2, A3_11n_s2, A0_retina_s0, A1_retina_s0, A0_26n_s0, A1_26n_s0.
Runs missing (skipped; rerun the script when they exist): none.

## Primary endpoint and H2 (YOLO11n, NLST501, seeds 0-2 averaged per nodule)

- Primary, subsolid sensitivity A1 - A0: -1.3 pp (95% CI -3.5 to +0.9; n = 456). A1 35.0% vs A0 36.3%. Criterion lower CI > 0: not met.
- H2, solid sensitivity A1 - A0: +1.1 pp (95% CI -0.2 to +2.4; n = 1154). A1 52.5% vs A0 51.3%. Non-inferior (lower CI > -3 pp): yes.
- **H1 is NOT supported**: the protocol requires the primary lower CI > 0 and H2 non-inferiority.

## Operating points (1 FP/scan on LIDC validation, per run)

| Run | Threshold | FP/scan val | FP/scan LIDC test | FP/scan NLST |
|---|---|---|---|---|
| A0_11n_s0 | 0.4591 | 1.00 | 1.17 | 0.95 |
| A1_11n_s0 | 0.4954 | 1.00 | 0.90 | 0.76 |
| A2_11n_s0 | 0.4773 | 1.00 | 1.03 | 1.02 |
| A3_11n_s0 | 0.4770 | 1.00 | 1.06 | 0.99 |
| A0_11n_s1 | 0.4916 | 1.00 | 1.00 | 0.83 |
| A1_11n_s1 | 0.4912 | 1.00 | 0.91 | 0.88 |
| A2_11n_s1 | 0.4812 | 1.00 | 1.13 | 1.04 |
| A3_11n_s1 | 0.4991 | 1.00 | 1.03 | 1.00 |
| A0_11n_s2 | 0.4866 | 1.00 | 0.95 | 0.80 |
| A1_11n_s2 | 0.4490 | 1.00 | 0.99 | 0.84 |
| A2_11n_s2 | 0.4852 | 1.00 | 1.08 | 0.95 |
| A3_11n_s2 | 0.4579 | 1.00 | 1.18 | 0.88 |
| A0_retina_s0 | 0.9606 | 1.00 | 0.82 | 0.67 |
| A1_retina_s0 | 0.9638 | 1.00 | 0.98 | 0.84 |
| A0_26n_s0 | 0.4750 | 1.00 | 0.99 | 0.89 |
| A1_26n_s0 | 0.4717 | 1.00 | 1.02 | 0.85 |

## Sensitivity at the operating point, lidc_test (95% CI)

| Arm | Subsolid | Solid | Nonsolid | Part-solid | All |
|---|---|---|---|---|---|
| A0_11n | 73.2% (59.5-86.9) | 85.9% (80.9-90.6) | 60.6% (43.5-77.8) | 92.9% (75.0-100.0) | 84.0% (79.3-88.3) |
| A1_11n | 68.5% (53.1-84.0) | 84.4% (79.9-88.8) | 53.0% (35.2-72.2) | 92.9% (75.0-100.0) | 82.0% (77.3-86.5) |
| A2_11n | 70.4% (56.2-84.9) | 84.9% (79.7-89.7) | 56.1% (38.9-74.1) | 92.9% (75.0-100.0) | 82.7% (77.8-87.3) |
| A3_11n | 69.4% (54.5-84.0) | 84.6% (79.8-89.1) | 54.5% (35.9-72.9) | 92.9% (75.0-100.0) | 82.3% (77.6-86.7) |
| A0_retina | 63.9% (47.6-80.0) | 82.1% (77.1-86.9) | 50.0% (29.2-71.4) | 85.7% (62.5-100.0) | 79.3% (74.1-84.2) |
| A1_retina | 69.4% (53.8-84.9) | 80.6% (75.1-85.9) | 59.1% (38.5-81.2) | 85.7% (62.5-100.0) | 78.9% (73.5-84.1) |
| A0_26n | 75.0% (61.2-89.7) | 84.1% (78.8-89.1) | 63.6% (46.2-83.3) | 92.9% (75.0-100.0) | 82.7% (77.6-87.5) |
| A1_26n | 66.7% (51.6-82.1) | 79.6% (74.5-84.6) | 54.5% (35.3-73.9) | 85.7% (62.5-100.0) | 77.6% (72.9-82.3) |

### Contrasts, lidc_test (secondary 1, 2, 5; Amendment 1)

| Contrast | Subsolid | Solid | All |
|---|---|---|---|
| A1-A0_11n | -4.6 pp (95% CI -11.5 to +1.2; n = 36) | -1.5 pp (95% CI -3.4 to +0.3; n = 201) | -2.0 pp (95% CI -3.7 to -0.3; n = 237) |
| A2-A0_11n | -2.8 pp (95% CI -5.9 to +0.0; n = 36) | -1.0 pp (95% CI -2.7 to +0.8; n = 201) | -1.3 pp (95% CI -2.8 to +0.3; n = 237) |
| A2-A1_11n | +1.8 pp (95% CI -2.8 to +7.4; n = 36) | +0.5 pp (95% CI -1.7 to +2.7; n = 201) | +0.7 pp (95% CI -1.3 to +2.7; n = 237) |
| A3-A0_11n | -3.7 pp (95% CI -7.8 to -0.8; n = 36) | -1.3 pp (95% CI -2.9 to +0.2; n = 201) | -1.7 pp (95% CI -3.1 to -0.4; n = 237) |
| A3-A2_11n | -0.9 pp (95% CI -4.4 to +1.9; n = 36) | -0.3 pp (95% CI -2.4 to +1.6; n = 201) | -0.4 pp (95% CI -2.2 to +1.3; n = 237) |
| A1-A0_retina | +5.6 pp (95% CI +0.0 to +15.2; n = 36) | -1.5 pp (95% CI -6.4 to +3.3; n = 201) | -0.4 pp (95% CI -4.7 to +3.7; n = 237) |
| A1-A0_26n | -8.3 pp (95% CI -20.0 to +0.0; n = 36) | -4.5 pp (95% CI -9.4 to +0.0; n = 201) | -5.1 pp (95% CI -9.4 to -0.9; n = 237) |

### Subgroups, lidc_test (secondary 3)

| Contrast | Subgroup | Difference |
|---|---|---|
| A1-A0_11n | nonsolid | -7.6 pp (95% CI -17.8 to +2.4; n = 22) |
| A1-A0_11n | partsolid | +0.0 pp (95% CI +0.0 to +0.0; n = 14) |
| A1-A0_11n | subsolid|3-<6 | +0.0 pp (95% CI +0.0 to +0.0; n = 3) |
| A1-A0_11n | subsolid|6-<10 | +2.8 pp (95% CI -8.3 to +12.5; n = 12) |
| A1-A0_11n | subsolid|10-<20 | -8.9 pp (95% CI -18.2 to +0.0; n = 15) |
| A1-A0_11n | subsolid|>=20 | -11.1 pp (95% CI -33.3 to +0.0; n = 6) |
| A1-A0_11n | solid|3-<6 | -6.1 pp (95% CI -15.6 to +1.6; n = 22) |
| A1-A0_11n | solid|6-<10 | -1.0 pp (95% CI -3.5 to +1.6; n = 100) |
| A1-A0_11n | solid|10-<20 | -2.0 pp (95% CI -7.5 to +1.9; n = 51) |
| A1-A0_11n | solid|>=20 | +1.2 pp (95% CI +0.0 to +4.0; n = 28) |
| A2-A0_11n | nonsolid | -4.5 pp (95% CI -9.3 to +0.0; n = 22) |
| A2-A0_11n | partsolid | +0.0 pp (95% CI +0.0 to +0.0; n = 14) |
| A2-A0_11n | subsolid|3-<6 | +0.0 pp (95% CI +0.0 to +0.0; n = 3) |
| A2-A0_11n | subsolid|6-<10 | -2.8 pp (95% CI -10.0 to +0.0; n = 12) |
| A2-A0_11n | subsolid|10-<20 | -2.2 pp (95% CI -6.7 to +0.0; n = 15) |
| A2-A0_11n | subsolid|>=20 | -5.6 pp (95% CI -16.7 to +0.0; n = 6) |
| A2-A0_11n | solid|3-<6 | -3.0 pp (95% CI -10.0 to +2.5; n = 22) |
| A2-A0_11n | solid|6-<10 | -1.0 pp (95% CI -3.9 to +2.1; n = 100) |
| A2-A0_11n | solid|10-<20 | -0.7 pp (95% CI -3.8 to +2.1; n = 51) |
| A2-A0_11n | solid|>=20 | +0.0 pp (95% CI -3.5 to +3.5; n = 28) |
| A1-A0_retina | nonsolid | +9.1 pp (95% CI +0.0 to +25.0; n = 22) |
| A1-A0_retina | partsolid | +0.0 pp (95% CI +0.0 to +0.0; n = 14) |
| A1-A0_26n | nonsolid | -9.1 pp (95% CI -25.0 to +0.0; n = 22) |
| A1-A0_26n | partsolid | -7.1 pp (95% CI -25.0 to +0.0; n = 14) |

### CPM, lidc_test (secondary 4)

| Arm | CPM (95% CI) | FP/scan at operating point |
|---|---|---|
| A0_11n | 0.793 (0.749-0.837) | 1.04 |
| A1_11n | 0.789 (0.742-0.832) | 0.93 |
| A2_11n | 0.786 (0.741-0.828) | 1.08 |
| A3_11n | 0.779 (0.734-0.824) | 1.09 |
| A0_retina | 0.732 (0.686-0.792) | 0.82 |
| A1_retina | 0.735 (0.678-0.783) | 0.98 |
| A0_26n | 0.761 (0.714-0.810) | 0.99 |
| A1_26n | 0.748 (0.698-0.794) | 1.02 |
| diff A1-A0_11n | -0.005 (-0.027 to +0.017) | |
| diff A2-A0_11n | -0.007 (-0.025 to +0.010) | |
| diff A2-A1_11n | -0.003 (-0.024 to +0.017) | |
| diff A3-A0_11n | -0.015 (-0.029 to +0.003) | |
| diff A3-A2_11n | -0.007 (-0.021 to +0.010) | |
| diff A1-A0_retina | +0.004 (-0.034 to +0.024) | |
| diff A1-A0_26n | -0.013 (-0.042 to +0.011) | |

## Sensitivity at the operating point, nlst501 (95% CI)

| Arm | Subsolid | Solid | Nonsolid | Part-solid | All |
|---|---|---|---|---|---|
| A0_11n | 36.3% (31.7-40.9) | 51.3% (48.4-54.3) | 33.0% (22.2-43.3) | 37.2% (32.2-42.2) | 47.1% (44.5-49.7) |
| A1_11n | 35.0% (30.7-39.4) | 52.5% (49.4-55.4) | 29.3% (19.0-39.2) | 36.4% (31.8-41.2) | 47.6% (44.9-50.2) |
| A2_11n | 37.5% (32.9-42.1) | 52.1% (49.2-55.0) | 32.2% (21.4-42.6) | 38.8% (33.9-43.8) | 48.0% (45.4-50.6) |
| A3_11n | 36.0% (31.6-40.5) | 52.0% (49.1-55.1) | 31.9% (21.9-41.0) | 37.1% (32.3-41.9) | 47.6% (45.0-50.2) |
| A0_retina | 34.9% (30.4-39.2) | 49.7% (46.7-52.8) | 28.6% (18.3-38.0) | 36.4% (31.6-41.4) | 45.5% (42.9-48.1) |
| A1_retina | 35.3% (30.7-40.0) | 50.7% (47.7-53.7) | 31.9% (22.6-41.8) | 36.2% (31.0-41.4) | 46.3% (43.7-48.9) |
| A0_26n | 38.2% (33.1-43.1) | 52.1% (48.9-55.2) | 37.4% (27.3-46.9) | 38.4% (33.0-43.8) | 48.2% (45.6-50.9) |
| A1_26n | 34.6% (29.8-39.5) | 50.3% (47.0-53.4) | 29.7% (19.5-39.3) | 35.9% (30.6-41.2) | 45.9% (43.1-48.7) |

### Contrasts, nlst501 (secondary 1, 2, 5; Amendment 1)

| Contrast | Subsolid | Solid | All |
|---|---|---|---|
| A1-A0_11n | -1.3 pp (95% CI -3.5 to +0.9; n = 456) | +1.1 pp (95% CI -0.2 to +2.4; n = 1154) | +0.4 pp (95% CI -0.7 to +1.6; n = 1612) |
| A2-A0_11n | +1.2 pp (95% CI -0.6 to +2.9; n = 456) | +0.8 pp (95% CI -0.5 to +2.0; n = 1154) | +0.9 pp (95% CI -0.1 to +1.9; n = 1612) |
| A2-A1_11n | +2.5 pp (95% CI +0.7 to +4.2; n = 456) | -0.3 pp (95% CI -1.6 to +1.0; n = 1154) | +0.5 pp (95% CI -0.6 to +1.5; n = 1612) |
| A3-A0_11n | -0.3 pp (95% CI -2.2 to +1.7; n = 456) | +0.7 pp (95% CI -0.5 to +2.0; n = 1154) | +0.4 pp (95% CI -0.6 to +1.5; n = 1612) |
| A3-A2_11n | -1.5 pp (95% CI -3.1 to +0.2; n = 456) | -0.1 pp (95% CI -1.3 to +1.2; n = 1154) | -0.4 pp (95% CI -1.5 to +0.6; n = 1612) |
| A1-A0_retina | +0.4 pp (95% CI -2.5 to +3.4; n = 456) | +0.9 pp (95% CI -0.6 to +2.6; n = 1154) | +0.8 pp (95% CI -0.6 to +2.2; n = 1612) |
| A1-A0_26n | -3.5 pp (95% CI -7.0 to +0.0; n = 456) | -1.8 pp (95% CI -3.9 to +0.2; n = 1154) | -2.3 pp (95% CI -4.1 to -0.5; n = 1612) |

### Subgroups, nlst501 (secondary 3)

| Contrast | Subgroup | Difference |
|---|---|---|
| A1-A0_11n | nonsolid | -3.7 pp (95% CI -8.1 to +0.8; n = 91) |
| A1-A0_11n | partsolid | -0.7 pp (95% CI -3.1 to +1.7; n = 365) |
| A1-A0_11n | subsolid|3-<6 | -1.8 pp (95% CI -4.2 to +0.6; n = 259) |
| A1-A0_11n | subsolid|6-<10 | -2.0 pp (95% CI -6.6 to +2.6; n = 131) |
| A1-A0_11n | subsolid|10-<20 | -0.7 pp (95% CI -7.9 to +6.1; n = 50) |
| A1-A0_11n | subsolid|>=20 | +10.4 pp (95% CI -6.4 to +29.2; n = 16) |
| A1-A0_11n | solid|3-<6 | +0.6 pp (95% CI -1.2 to +2.4; n = 596) |
| A1-A0_11n | solid|6-<10 | +0.6 pp (95% CI -1.9 to +3.0; n = 380) |
| A1-A0_11n | solid|10-<20 | +5.4 pp (95% CI +2.9 to +8.0; n = 141) |
| A1-A0_11n | solid|>=20 | -1.8 pp (95% CI -11.8 to +7.3; n = 37) |
| A2-A0_11n | nonsolid | -0.7 pp (95% CI -4.3 to +3.0; n = 91) |
| A2-A0_11n | partsolid | +1.6 pp (95% CI -0.3 to +3.6; n = 365) |
| A2-A0_11n | subsolid|3-<6 | +1.3 pp (95% CI -0.8 to +3.4; n = 259) |
| A2-A0_11n | subsolid|6-<10 | +0.0 pp (95% CI -3.8 to +3.9; n = 131) |
| A2-A0_11n | subsolid|10-<20 | +2.7 pp (95% CI -1.1 to +7.2; n = 50) |
| A2-A0_11n | subsolid|>=20 | +4.2 pp (95% CI -3.7 to +12.8; n = 16) |
| A2-A0_11n | solid|3-<6 | +1.7 pp (95% CI +0.1 to +3.3; n = 596) |
| A2-A0_11n | solid|6-<10 | +0.4 pp (95% CI -2.3 to +3.0; n = 380) |
| A2-A0_11n | solid|10-<20 | -1.2 pp (95% CI -3.8 to +1.3; n = 141) |
| A2-A0_11n | solid|>=20 | -1.8 pp (95% CI -8.6 to +4.7; n = 37) |
| A1-A0_retina | nonsolid | +3.3 pp (95% CI -3.5 to +11.1; n = 91) |
| A1-A0_retina | partsolid | -0.3 pp (95% CI -3.5 to +3.0; n = 365) |
| A1-A0_26n | nonsolid | -7.7 pp (95% CI -14.6 to -1.9; n = 91) |
| A1-A0_26n | partsolid | -2.5 pp (95% CI -6.4 to +1.5; n = 365) |

### CPM, nlst501 (secondary 4)

| Arm | CPM (95% CI) | FP/scan at operating point |
|---|---|---|
| A0_11n | 0.475 (0.435-0.515) | 0.86 |
| A1_11n | 0.484 (0.442-0.526) | 0.83 |
| A2_11n | 0.458 (0.412-0.505) | 1.00 |
| A3_11n | 0.466 (0.427-0.505) | 0.96 |
| A0_retina | 0.492 (0.448-0.538) | 0.67 |
| A1_retina | 0.481 (0.437-0.525) | 0.84 |
| A0_26n | 0.476 (0.436-0.513) | 0.89 |
| A1_26n | 0.460 (0.428-0.494) | 0.85 |
| diff A1-A0_11n | +0.010 (+0.000 to +0.019) | |
| diff A2-A0_11n | -0.017 (-0.030 to -0.002) | |
| diff A2-A1_11n | -0.027 (-0.037 to -0.014) | |
| diff A3-A0_11n | -0.009 (-0.017 to -0.000) | |
| diff A3-A2_11n | +0.008 (-0.009 to +0.025) | |
| diff A1-A0_retina | -0.011 (-0.022 to -0.002) | |
| diff A1-A0_26n | -0.017 (-0.031 to +0.001) | |

## High reader agreement on type, NLST501 (secondary 8)

Rule: >= 75% of a nodule's readers rate it on the same side (subsolid = GGO or part-solid; solid) as its locked type.
- Subsolid A1 - A0: -2.4 pp (95% CI -4.7 to -0.1; n = 319)
- Solid A1 - A0: +1.7 pp (95% CI +0.2 to +3.1; n = 783)
- Link check: rebuilt reader median equals the locked median for 1424 of 1612 reference nodules; 82 would change subsolid/solid side (locked type kept).

## Size-adjusted GEE (secondary 6)

statsmodels 0.15.0; logit P(detected) ~ C(arm, ref A0) * subsolid + log(diameter); GEE, exchangeable working correlation within participant; one row per nodule x arm x seed (binary detection at the operating point).

lidc_test, arms A0_A1 (1422 rows, 123 participants, exchangeable working correlation):

| Term | OR (95% CI) | p |
|---|---|---|
| Intercept | 0.319 (0.056-1.835) | 0.2007 |
| C(arm, Treatment('A0'))[T.A1] | 0.881 (0.737-1.052) | 0.1622 |
| subsolid | 0.347 (0.100-1.202) | 0.0950 |
| C(arm, Treatment('A0'))[T.A1]:subsolid | 0.891 (0.588-1.349) | 0.5844 |
| logd | 4.013 (1.782-9.038) | 0.0008 |

lidc_test, arms A0_A1_A2_A3 (2844 rows, 123 participants, exchangeable working correlation):

| Term | OR (95% CI) | p |
|---|---|---|
| Intercept | 0.348 (0.047-2.596) | 0.3035 |
| C(arm, Treatment('A0'))[T.A1] | 0.879 (0.730-1.058) | 0.1719 |
| C(arm, Treatment('A0'))[T.A2] | 0.916 (0.776-1.083) | 0.3046 |
| C(arm, Treatment('A0'))[T.A3] | 0.891 (0.765-1.038) | 0.1389 |
| subsolid | 0.306 (0.067-1.391) | 0.1252 |
| C(arm, Treatment('A0'))[T.A1]:subsolid | 0.895 (0.589-1.361) | 0.6035 |
| C(arm, Treatment('A0'))[T.A2]:subsolid | 0.942 (0.733-1.211) | 0.6427 |
| C(arm, Treatment('A0'))[T.A3]:subsolid | 0.924 (0.711-1.202) | 0.5576 |
| logd | 3.964 (1.555-10.104) | 0.0039 |

nlst501, arms A0_A1 (9660 rows, 457 participants, exchangeable working correlation):

| Term | OR (95% CI) | p |
|---|---|---|
| Intercept | 0.010 (0.003-0.034) | 0.0000 |
| C(arm, Treatment('A0'))[T.A1] | 1.055 (0.985-1.130) | 0.1288 |
| subsolid | 0.629 (0.460-0.860) | 0.0037 |
| C(arm, Treatment('A0'))[T.A1]:subsolid | 0.888 (0.783-1.006) | 0.0632 |
| logd | 18.357 (9.219-36.555) | 0.0000 |

nlst501, arms A0_A1_A2_A3 (19320 rows, 457 participants, independence working correlation):

| Term | OR (95% CI) | p |
|---|---|---|
| Intercept | 0.016 (0.008-0.033) | 0.0000 |
| C(arm, Treatment('A0'))[T.A1] | 1.054 (0.991-1.121) | 0.0954 |
| C(arm, Treatment('A0'))[T.A2] | 1.039 (0.979-1.101) | 0.2062 |
| C(arm, Treatment('A0'))[T.A3] | 1.034 (0.975-1.097) | 0.2603 |
| subsolid | 0.523 (0.418-0.654) | 0.0000 |
| C(arm, Treatment('A0'))[T.A1]:subsolid | 0.885 (0.779-1.005) | 0.0592 |
| C(arm, Treatment('A0'))[T.A2]:subsolid | 1.024 (0.920-1.139) | 0.6690 |
| C(arm, Treatment('A0'))[T.A3]:subsolid | 0.952 (0.847-1.070) | 0.4089 |
| logd | 9.504 (6.404-14.105) | 0.0000 |

## Descriptive (protocol section 7)

| Run | Params | Adapter params | GFLOPs | Epochs / iterations | s per epoch (median) or per 1,000 it | Resumed | Inference s/scan |
|---|---|---|---|---|---|---|---|
| A0_11n_s0 | 2604883 | 0 | 4.1051 | 86 | 343.165 | True | 3.99 (IQR 3.83-4.11) |
| A1_11n_s0 | 2604892 | 9 | 4.1051 | 72 | 348.945 | True | 3.82 (IQR 3.56-3.99) |
| A2_11n_s0 | 2604958 | 75 | 4.1428 | 82 | 335.65 | False | 3.76 (IQR 3.50-3.90) |
| A3_11n_s0 | 2604913 | 30 | 4.1192 | 68 | 228.39 | False | 3.44 (IQR 3.19-3.60) |
| A0_11n_s1 | 2604883 | 0 | 4.1051 | 68 | 334.7 | False | not measured |
| A1_11n_s1 | 2604892 | 9 | 4.1051 | 61 | 337.1 | False | not measured |
| A2_11n_s1 | 2604958 | 75 | 4.1428 | 61 | 339.7 | False | not measured |
| A3_11n_s1 | 2604913 | 30 | 4.1192 | 77 | 232.6 | False | not measured |
| A0_11n_s2 | 2604883 | 0 | 4.1051 | 75 | 351.03 | False | not measured |
| A1_11n_s2 | 2604892 | 9 | 4.1051 | 58 | 378.0 | False | not measured |
| A2_11n_s2 | 2604958 | 75 | 4.1428 | 68 | 358.8 | False | not measured |
| A3_11n_s2 | 2604913 | 30 | 4.1192 | 66 | 237.995 | False | not measured |
| A0_retina_s0 | 20902741 | 0 | 1266.2895 | 40000 | 824.775 |  | 20.28 (IQR 17.42-22.88) |
| A1_retina_s0 | 20902750 | 9 | 1266.2895 | 40000 | 987.65 |  | 26.08 (IQR 22.84-29.15) |
| A0_26n_s0 | 2533886 | 0 | 3.7278 | 61 | 354.62 | False | 3.86 (IQR 3.59-4.00) |
| A1_26n_s0 | 2533895 | 9 | 3.7278 | 77 | 345.5 | False | 3.81 (IQR 3.54-3.96) |

GFLOPs: YOLO = one 512 x 512 forward pass (2 x multiply-accumulates, torch FlopCounterMode, CPU); RetinaNet = network forward on one 128 x 128 x 64 training patch. Training times share the machine with other jobs and are indicative only.

## Figures

- results/figures/froc_per_arm.png / .pdf
- results/figures/a1_transfer_functions.png / .pdf

## Notes, ambiguities resolved, and items not done

- High-agreement analysis: per-reader texture rebuilt from the TCIA table (link by finding_id + exact voxel volume, lesions by the 10-mm rule of ~/nlst/fetch_ct.py). The rebuilt median equals the locked tx_med for 1424 of 1612 reference nodules; 82 change subsolid/solid side. The locked type is kept for every endpoint; a nodule counts as high-agreement only if >= 75% of its rebuilt readers agree with its LOCKED class.
- GEE nlst501 A0_A1_A2_A3: exchangeable working correlation gave non-finite estimates; refitted with independence working correlation (robust participant-clustered SEs kept).
- Arm-level sensitivity for YOLO11n = mean over nodules of the per-nodule detection fraction over seeds 0-2 (protocol section 7); single-seed arms (RetinaNet, YOLO26n) use the binary detection.
- Arm-level CPM = mean of the per-seed CPMs (each seed with its own FROC); bootstrap CIs resample participants and recompute every seed's FROC thresholds within the resample.
- Unknown-type NLST nodules (2) enter overall sensitivity and CPM but no type contrast.
- Bootstrap CIs are percentile intervals; the same 10,000 participant resamples are used for every arm and contrast within a test set (paired). For small subgroups, resamples that contain no nodule of the subgroup are dropped from that CI.
- Amendment 1 contrasts A3 - A2 and A3 - A0, and RetinaNet A1 - A0, are reported with the section 7 secondary contrasts.
- Amendment 2 (Frangi vessel / pleural context) is NOT computed by this script.
- statsmodels is not installed in ~/paper13/venv or ~/paper_fm/venv; the GEE uses the statsmodels 0.15.0 copy already in ~/paper12/pylib (PYTHONPATH, as in ~/paper13/src/analyze.py). Nothing was installed.
- GEE arms: the protocol says 'arm x subsolid' without listing arms; fitted for A0+A1 (primary contrast) and for all four YOLO11n arms.
- Transfer-function figure: ground-glass band -800 to -300 HU from protocol section 1; the protocol gives no solid-tissue band, so -100 to +100 HU (soft tissue) was used. YOLO11n A1 uses the best.pt EMA weights.
- Training time per epoch = median epoch duration from runs/<run>/results.csv (cumulative 'time' column, reset handled for resumed runs); run_info.json train_s covers only the post-resume part for A0_11n_s0 and A1_11n_s0. Inference time per scan (seed 0 runs only) from results/timing.json (src/timing.py: one controlled run on the RTX 3060, same 20 NLST501 scans after 2 warm-up scans, median and IQR).
