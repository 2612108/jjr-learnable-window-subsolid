# Bài 15 - POST HOC sensitivity analyses

**POST HOC (not prespecified; requested by a mock reviewer; descriptive, does not change the protocol H1 decision).** None of these analyses is in protocol/Protocol_v1.md or its amendments. Generated 2026-12-19T17:14:55 by `src/posthoc.py` from existing detector outputs only. Paired participant-level bootstrap, 10,000 resamples, seed 15, same resample matrix as src/analysis.py. Differences in percentage points (pp), 95% percentile CIs.

## Check

Primary A1 - A0 subsolid, YOLO11n, NLST501 (n = 456): -1.3 (-3.5 to +0.9) pp; analysis.json -0.0132 [-0.0352, 0.0086]. Reproduced: **True**.

## 1. Matched false-positive rate (POST HOC)

Per run, the threshold is the NLST501 false-positive score at rank floor(f x 492) (analysis.thr_at on the NLST501 FPs), so every run has exactly f FP/scan on NLST501 (f = 1.0, 0.5). YOLO11n arms average the per-nodule detection over seeds 0-2 as in the primary. The threshold is computed once on the full NLST501 set and kept FIXED inside the bootstrap (only participants are resampled; the threshold is not re-derived per resample). NOTE: this threshold is tuned on the test set itself.

### Realised FP/scan at the protocol threshold (1 FP/scan on LIDC validation)

| Run | Threshold | FP/scan NLST501 | FP/scan LIDC test |
|---|---|---|---|
| A0_11n_s0 | 0.4591 | 0.951 | 1.168 |
| A1_11n_s0 | 0.4954 | 0.764 | 0.899 |
| A2_11n_s0 | 0.4773 | 1.020 | 1.028 |
| A3_11n_s0 | 0.4770 | 0.986 | 1.062 |
| A0_11n_s1 | 0.4916 | 0.833 | 1.000 |
| A1_11n_s1 | 0.4912 | 0.876 | 0.911 |
| A2_11n_s1 | 0.4812 | 1.037 | 1.129 |
| A3_11n_s1 | 0.4991 | 1.004 | 1.034 |
| A0_11n_s2 | 0.4866 | 0.801 | 0.950 |
| A1_11n_s2 | 0.4490 | 0.835 | 0.989 |
| A2_11n_s2 | 0.4852 | 0.949 | 1.078 |
| A3_11n_s2 | 0.4579 | 0.876 | 1.184 |
| A0_retina_s0 | 0.9606 | 0.671 | 0.821 |
| A1_retina_s0 | 0.9638 | 0.839 | 0.978 |
| A0_26n_s0 | 0.4750 | 0.888 | 0.989 |
| A1_26n_s0 | 0.4717 | 0.850 | 1.017 |

| Arm (mean over seeds) | FP/scan NLST501 | FP/scan LIDC test |
|---|---|---|
| A0_11n | 0.862 | 1.039 |
| A1_11n | 0.825 | 0.933 |
| A2_11n | 1.002 | 1.078 |
| A3_11n | 0.955 | 1.093 |
| A0_retina | 0.671 | 0.821 |
| A1_retina | 0.839 | 0.978 |
| A0_26n | 0.888 | 0.989 |
| A1_26n | 0.850 | 1.017 |

### Matched at 1.0 FP/scan on NLST501 (threshold fixed inside the bootstrap)

Realised FP/scan per run: A0_11n_s0 1.000, A1_11n_s0 1.000, A2_11n_s0 1.000, A3_11n_s0 1.000, A0_11n_s1 1.000, A1_11n_s1 1.000, A2_11n_s1 1.000, A3_11n_s1 1.000, A0_11n_s2 1.000, A1_11n_s2 1.000, A2_11n_s2 1.000, A3_11n_s2 1.000, A0_retina_s0 1.000, A1_retina_s0 1.000, A0_26n_s0 1.000, A1_26n_s0 1.000.

| Arm | Subsolid sens | Solid sens |
|---|---|---|
| A0_11n | 39.0% | 53.7% |
| A1_11n | 38.7% | 55.5% |
| A2_11n | 37.8% | 52.0% |
| A3_11n | 37.3% | 52.8% |
| A0_retina | 40.6% | 56.2% |
| A1_retina | 40.8% | 54.3% |
| A0_26n | 39.5% | 53.4% |
| A1_26n | 37.3% | 52.2% |

| Contrast | Subsolid, pp (95% CI) | n | Solid, pp (95% CI) | n |
|---|---|---|---|---|
| A1-A0_11n | -0.3 (-2.1 to +1.7) | 456 | +1.8 (+0.5 to +3.1) | 1154 |
| A2-A1_11n | -0.9 (-2.8 to +0.7) | 456 | -3.5 (-4.8 to -2.2) | 1154 |
| A2-A0_11n | -1.2 (-2.9 to +0.4) | 456 | -1.7 (-3.0 to -0.5) | 1154 |
| A3-A0_11n | -1.8 (-3.7 to +0.3) | 456 | -0.9 (-2.1 to +0.4) | 1154 |
| A1-A0_retina | +0.2 (-2.8 to +3.3) | 456 | -1.9 (-3.7 to -0.2) | 1154 |
| A1-A0_26n | -2.2 (-5.5 to +1.0) | 456 | -1.2 (-3.5 to +1.0) | 1154 |

### Matched at 0.5 FP/scan on NLST501 (threshold fixed inside the bootstrap)

Realised FP/scan per run: A0_11n_s0 0.500, A1_11n_s0 0.500, A2_11n_s0 0.500, A3_11n_s0 0.500, A0_11n_s1 0.500, A1_11n_s1 0.500, A2_11n_s1 0.500, A3_11n_s1 0.500, A0_11n_s2 0.500, A1_11n_s2 0.500, A2_11n_s2 0.500, A3_11n_s2 0.500, A0_retina_s0 0.500, A1_retina_s0 0.500, A0_26n_s0 0.500, A1_26n_s0 0.500.

| Arm | Subsolid sens | Solid sens |
|---|---|---|
| A0_11n | 25.6% | 41.6% |
| A1_11n | 27.6% | 43.8% |
| A2_11n | 23.1% | 39.6% |
| A3_11n | 24.1% | 40.3% |
| A0_retina | 28.3% | 43.3% |
| A1_retina | 25.7% | 41.4% |
| A0_26n | 28.5% | 43.9% |
| A1_26n | 28.5% | 41.9% |

| Contrast | Subsolid, pp (95% CI) | n | Solid, pp (95% CI) | n |
|---|---|---|---|---|
| A1-A0_11n | +2.1 (+0.3 to +3.9) | 456 | +2.1 (+0.9 to +3.4) | 1154 |
| A2-A1_11n | -4.5 (-6.4 to -2.8) | 456 | -4.2 (-5.4 to -3.0) | 1154 |
| A2-A0_11n | -2.5 (-4.2 to -0.7) | 456 | -2.1 (-3.2 to -0.9) | 1154 |
| A3-A0_11n | -1.5 (-3.5 to +0.4) | 456 | -1.3 (-2.4 to -0.2) | 1154 |
| A1-A0_retina | -2.6 (-5.1 to -0.2) | 456 | -1.9 (-3.7 to -0.2) | 1154 |
| A1-A0_26n | +0.0 (-3.3 to +3.2) | 456 | -2.1 (-4.2 to +0.1) | 1154 |

### FROC / CPM differences (prespecified secondary 4, already in results/analysis.json; pointer only)

| Contrast | CPM diff NLST501 (95% CI) | CPM diff LIDC test (95% CI) |
|---|---|---|
| A1-A0_11n | +0.0096 (+0.0001 to +0.0189) | -0.0048 (-0.0269 to +0.0171) |
| A2-A0_11n | -0.0170 (-0.0300 to -0.0018) | -0.0074 (-0.0253 to +0.0097) |
| A2-A1_11n | -0.0266 (-0.0367 to -0.0136) | -0.0026 (-0.0244 to +0.0173) |
| A3-A0_11n | -0.0090 (-0.0168 to -0.0003) | -0.0148 (-0.0290 to +0.0029) |
| A3-A2_11n | +0.0080 (-0.0087 to +0.0251) | -0.0074 (-0.0211 to +0.0100) |
| A1-A0_retina | -0.0110 (-0.0219 to -0.0023) | +0.0036 (-0.0343 to +0.0243) |
| A1-A0_26n | -0.0167 (-0.0306 to +0.0013) | -0.0133 (-0.0423 to +0.0109) |

Source: results/analysis.json -> cpm.<set>.arm_differences (prespecified secondary 4; FROC thresholds re-derived within each resample); all reference nodules, not type-specific.

## 2. Per-seed results, YOLO11n A1 - A0, NLST501 (POST HOC)

A1_s{k} - A0_s{k} (same seed index paired), binary detection at the protocol operating point, NLST501; same bootstrap matrix. Between-seed SD = sample SD (ddof = 1) of the three point estimates.

| Seed | Primary subsolid, pp (95% CI) | n | H2 solid, pp (95% CI) | n |
|---|---|---|---|---|
| 0 | -2.2 (-5.1 to +0.9) | 456 | -0.4 (-2.4 to +1.5) | 1154 |
| 1 | +0.0 (-3.1 to +3.2) | 456 | +3.7 (+1.6 to +5.9) | 1154 |
| 2 | -1.8 (-5.1 to +1.5) | 456 | +0.1 (-2.1 to +2.2) | 1154 |
| seeds averaged (protocol) | -1.3 (-3.5 to +0.9) | 456 | +1.1 (-0.2 to +2.4) | 1154 |

Between-seed SD of the difference: primary 1.16 pp; H2 2.27 pp.

## 3. Alternative type labels (POST HOC)

### (a) Written protocol rule

written protocol rule (Protocol_v1 section 3): median <= 1.5 nonsolid, 2 part-solid, >= 2.5 solid. The locked data-gate file used < 1.5 nonsolid, so only nodules with median exactly 1.5 move (part-solid -> nonsolid); subsolid/solid split and primary/H2 unchanged.

Nodules moved part-solid -> nonsolid: 58 (total type changes 58). Counts: {'solid': 1154, 'partsolid': 307, 'nonsolid': 149, 'unknown': 2} (locked {'solid': 1154, 'partsolid': 365, 'nonsolid': 91, 'unknown': 2}).

| Contrast | Labels | Nonsolid, pp (95% CI) | n | Part-solid, pp (95% CI) | n |
|---|---|---|---|---|---|
| A1-A0 YOLO11n | protocol rule | -2.0 (-5.1 to +1.0) | 149 | -1.0 (-3.8 to +1.9) | 307 |
| A1-A0 YOLO11n | locked | -3.7 (-8.1 to +0.8) | 91 | -0.7 (-3.1 to +1.7) | 365 |
| A1-A0 RetinaNet | protocol rule | +2.7 (-2.1 to +8.0) | 149 | -0.7 (-4.2 to +3.0) | 307 |
| A1-A0 RetinaNet | locked | +3.3 (-3.5 to +11.1) | 91 | -0.3 (-3.5 to +3.0) | 365 |

### (b) Rebuilt per-reader medians (tx_recon)

per-reader rebuilt median tx_recon (results/nlst501_reader_agreement.csv), cut < 1.5 nonsolid, < 2.5 part-solid, else solid (as the locked type; the written <= 1.5 rule gives the same subsolid/solid split). Nodules without a rebuilt value keep their locked type.

Reference nodules 1612; with a rebuilt value 1612; **without (locked type kept) 0**. Type changed for 102, subsolid/solid side changed for 84. Counts: {'solid': 1175, 'partsolid': 342, 'nonsolid': 95}.

| Endpoint | A1 - A0, pp (95% CI) | n | A1 sens | A0 sens |
|---|---|---|---|---|
| Primary (subsolid) | -2.2 (-4.4 to +0.1) | 437 | 33.0% | 35.2% |
| H2 (solid) | +1.4 (+0.1 to +2.7) | 1175 | 53.0% | 51.6% |

H2 lower CI > -3 pp under rebuilt labels: True.

## 4. Range-normalised A1 transfer functions (POST HOC)

A1 output y(HU) = sum_i w_i ramp_i(HU) + b on the analysis.py 8-window bank (175 HU each, -1000..400), evaluated on a 1-HU grid over -1000..400 and min-max normalised to 0-1. Band share = y_n(-300) - y_n(-800) (share of the normalised output range spanned by the band; = 500/1400 = 0.357 for the linear lung window). Because the learned functions are not monotonic (dip above soft tissue), the band share of total variation (sum |dy_n| in the band / over -1000..400) is also given. Global gain = (max - min of A1 output) / (max - min of A0 output = 1). Weights from results/analysis.json transfer_functions_A1 (model_desc.py; YOLO best.pt EMA weights).
Band [-800.0, -300.0] HU; source: manuscript/draft_v1.md (Introduction: 'between -800 and -300 HU'; Fig. 3 caption).

| Run | Band share of normalised range | vs linear 0.357 (ratio) | Band share of total variation | Global gain (A1 range / A0 range) | Output min (HU) - max (HU) | Monotonic |
|---|---|---|---|---|---|---|
| A1_11n_s0 | 0.448 | 1.25 | 0.393 | 12.33 | -1.399 (-1000) - 10.931 (400) | False |
| A1_11n_s1 | 0.453 | 1.27 | 0.376 | 11.47 | -2.189 (-1000) - 9.280 (400) | False |
| A1_11n_s2 | 0.452 | 1.27 | 0.389 | 11.78 | -1.062 (-1000) - 10.715 (400) | False |
| A1_26n_s0 | 0.444 | 1.24 | 0.389 | 7.45 | -0.637 (-1000) - 6.809 (400) | False |
| A1_retina_s0 | 0.452 | 1.26 | 0.423 | 3.44 | -1.024 (-1000) - 2.418 (400) | False |

YOLO11n mean over seeds: band share 0.451 (SD 0.003) vs 0.357 linear; global gain 11.86.
Figure: results/figures/posthoc_tf_normalised.png / .pdf (84 mm wide, Arial 8-9 pt, Okabe-Ito colours with distinct line styles and markers, no in-figure title).

## 5. Vessel contact adjusted for size (POST HOC)

logit E[detected] ~ vessel_contact (per SD) + log(diameter) + part-solid (ref nonsolid); GEE, Binomial (quasi-likelihood), exchangeable working correlation within participant (independence if non-finite), robust SEs. Outcome per nodule = detection fraction over seeds 0-2 for YOLO11n (seeds averaged per nodule, as in amend2) and binary for RetinaNet seed 0. NLST501 subsolid reference nodules at the protocol operating point. Unadjusted = vessel contact only. Joint model stacks A0 and A1 rows (same participant clusters) with arm interactions; vc:A1 tests a different vessel slope in A1.

NLST501 subsolid nodules n = 456; vessel contact SD = 0.1398 (OR per 1 SD). Spearman rho(vessel contact, diameter) = 0.5697 (p = 1.3e-40).

| Arm | Model | OR vessel contact per SD (95% CI) | p | OR log diameter (95% CI) | OR part-solid (95% CI) | clusters | working corr. |
|---|---|---|---|---|---|---|---|
| A0_11n | unadjusted | 1.86 (1.54-2.25) | 0.0000 | - | - | 256 | exchangeable |
| A0_11n | adjusted | 1.10 (0.88-1.37) | 0.4063 | 10.60 (4.40-25.58) | 1.50 (0.87-2.60) | 256 | exchangeable |
| A1_11n | unadjusted | 1.96 (1.63-2.36) | 0.0000 | - | - | 256 | exchangeable |
| A1_11n | adjusted | 1.04 (0.84-1.29) | 0.7099 | 17.52 (6.82-44.99) | 2.01 (1.14-3.53) | 256 | exchangeable |
| A0_retina | unadjusted | 1.42 (1.17-1.72) | 0.0003 | - | - | 256 | exchangeable |
| A0_retina | adjusted | 0.97 (0.75-1.25) | 0.8117 | 4.24 (2.20-8.17) | 1.60 (0.91-2.80) | 256 | exchangeable |
| A1_retina | unadjusted | 1.39 (1.16-1.68) | 0.0005 | - | - | 256 | exchangeable |
| A1_retina | adjusted | 1.01 (0.80-1.28) | 0.9411 | 3.43 (1.84-6.38) | 1.28 (0.75-2.16) | 256 | exchangeable |

Joint A0 + A1 model (YOLO11n): vessel-contact x A1 interaction OR 0.98 (0.85-1.12), p = 0.7509.

## Notes

- All analyses in this file are POST HOC and were not prespecified; they were requested by an internal mock reviewer.
- The bootstrap resample matrices are rebuilt in this script exactly as analysis.main builds them (rng = default_rng(15), multinomial draws for lidc_test then nlst501, 10,000 resamples); the contrast/boot_mean code mirrors the closures inside analysis.main because they are not importable. The primary result is reproduced exactly as a check before any post hoc analysis.
- Matched-FP thresholds are derived on NLST501 (the test set) and are therefore optimistic for absolute sensitivity; they serve only to compare arms at equal FP burden.
- Unknown-type NLST501 nodules (2 under the locked labels) enter no type contrast.

Runtime: 27.5 s (CPU, single process).
