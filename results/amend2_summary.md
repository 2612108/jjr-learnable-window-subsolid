# Bài 15 - Amendment 2: vessel and pleural context (descriptive)

Generated 2026-12-18T19:56:06 by src/amend2_frangi.py. Protocol: protocol/Protocol_v1.md, Amendment 2 (13 Dec 2026). Paired participant-level bootstrap, 10000 resamples, seed 15 (same matrix as src/analysis.py).

## Check

Primary A1 - A0 subsolid sensitivity, YOLO11n, NLST501 (n=456): -1.3 pp (-3.5 to +0.9); analysis.json: -1.3 pp, CI [-0.0352, 0.0086]. Reproduced: **True**.

## Settings

Frangi sigmas 1.0, 1.5, 2.0, 2.5 voxels, alpha = beta = 0.5, black_ridges=False; HU clip -1000..300; 48-mm cube; shell r..r+3 mm; pleural contact = lung-mask boundary within r + 2 mm; lung mask HU < -400, largest two components, holes filled.

Median vesselness at NLST501 reference-nodule centres (n=1612): 0.08905 (tubular threshold).

Vessel-contact tertile cut-points on NLST501 subsolid nodules (n=456): q1 = 0.13209, q2 = 0.25697.

## A1 - A0 subsolid sensitivity by stratum (NLST501, YOLO11n, seeds 0-2 averaged per nodule)

| Stratum | n | A0 sens | A1 sens | A1 - A0, pp (95% CI) |
|---|---|---|---|---|
| all subsolid | 456 | 36.3% | 35.0% | -1.3 pp (-3.5 to +0.9) |
| vessel contact T1 (<= 0.1321) | 152 | 19.7% | 18.0% | -1.8 pp (-4.9 to +1.4) |
| vessel contact T2 (0.1321-0.2570] | 152 | 34.0% | 32.2% | -1.8 pp (-5.7 to +2.2) |
| vessel contact T3 (> 0.2570) | 152 | 55.3% | 54.8% | -0.4 pp (-4.3 to +3.8) |
| pleural contact yes | 157 | 28.7% | 28.4% | -0.2 pp (-4.4 to +3.7) |
| pleural contact no | 299 | 40.4% | 38.5% | -1.9 pp (-4.4 to +0.7) |

Pleural-contact share by type: nonsolid 30.8%, partsolid 35.3%, solid 41.1%, unknown 50.0%.
Median vessel contact by type: nonsolid 0.1868 (n=91), partsolid 0.1825 (n=365), solid 0.2644 (n=1154), unknown 0.396 (n=2).

## Tubular share of false positives at the 1 FP/scan point (NLST501)

| Arm | runs | FPs (pooled) | FP/scan per run | tubular | share (95% CI) | per seed |
|---|---|---|---|---|---|---|
| A0_11n | 3 | 1272 | 0.8618 | 534 | 42.0% (28.6 to 53.9) | s0 181/468; s1 188/410; s2 165/394 |
| A1_11n | 3 | 1218 | 0.8252 | 526 | 43.2% (31.2 to 54.3) | s0 134/376; s1 220/431; s2 172/411 |
| A2_11n | 3 | 1479 | 1.002 | 645 | 43.6% (32.9 to 53.6) | s0 209/502; s1 240/510; s2 196/467 |
| A3_11n | 3 | 1410 | 0.9553 | 567 | 40.2% (27.9 to 51.5) | s0 192/485; s1 199/494; s2 176/431 |
| A0_retina | 1 | 330 | 0.6707 | 143 | 43.3% (33.3 to 53.6) | s0 143/330 |
| A1_retina | 1 | 413 | 0.8394 | 187 | 45.3% (36.5 to 53.8) | s0 187/413 |

Descriptive only: no hypothesis tests beyond the paired bootstrap CIs (protocol Amendment 2).

Runtime: 34.1 s total (34.0 s image stage). This run read the per-scan cache; the first full run (479 scans, 1612 reference + 6122 FP cubes, 4 workers) took 5886 s (98 min).

Figure: results/figures/amend2.png / .pdf

## NOTES

- Voxel grid: the stored NLST '1-mm volumes' (src/prep_hu.py) are 1 mm along z and keep the native in-plane pixel spacing (about 0.6-0.8 mm). Literal reading: Frangi runs on this stored grid, sigmas in voxels as written (no extra resampling); the 48-mm cube, the r..r+3 mm shell and the r+2 mm pleural distance are physical (mm) using the stored spacing. Index mapping as in src/detect.py: voxel = (row, col, z_mm - z0).
- Frangi: skimage 0.23 frangi(image, sigmas, alpha=0.5, beta=0.5, gamma=None, black_ridges=False, mode='reflect') on the float HU cube; gamma=None is skimage's default (set per cube from the Hessian norm), so vesselness is cube-relative, as the default implies.
- Cube: centred on the nearest voxel to the nodule/candidate centre; where the cube runs past the volume edge it is truncated (no padding).
- Vesselness at a centre = value at the nearest voxel. Shell = voxels with r <= distance <= r + 3 mm from the (sub-voxel) centre.
- Lung mask: built on the whole volume (not the cube), because the protocol defines it as a lung mask. HU < -400; components (3D, 6-connectivity) touching the in-plane volume border are outside air and are excluded before the largest two components are kept (needed for 'largest two' to be lungs; z faces are not excluded because the lungs may touch the first/last slice). Holes filled slice by slice (axial 2D): a 3D fill cannot fill vessels, which connect through the hilum to the mediastinum, so every vessel-attached nodule would touch the 'boundary'. Pleural contact = distance from the centre to the mask boundary <= r + 2 mm (0 if the centre is outside the mask).
- Median for the 'tubular' rule: NLST501 reference nodules (all reference nodules, every type), as the FP candidates are NLST501; LIDC volumes were not used.
- FPs: NLST501 candidates that hit no reference nodule (irrelevant ones dropped, as in the primary scoring) with score > the per-run lidc_val 1 FP/scan threshold. Tubular share per arm pools the FPs of all available seeds; per-seed shares are also given. The 95% CI uses the same participant resample matrix (threshold fixed, ratio of resampled counts).
- Vessel-contact tertiles: cut-points at the 1/3 and 2/3 quantiles (numpy linear) of vessel contact over the NLST501 subsolid reference nodules; T1 <= q1 < T2 <= q2 < T3.
- FPs cluster in a few scans (pooled over seeds, the 5 scans with most FPs hold A0_11n 26%, A1_11n 26%, A2_11n 24%, A3_11n 23%, A0_retina 28%, A1_retina 25% of the FPs), so the participant-level CIs of the tubular share are wide.
- 0 of 456 subsolid reference shells reach past the cube or volume edge (r + 3 mm > distance to edge); their shell is truncated, as the 48-mm cube is fixed.
- 43 of 456 subsolid reference centres lie outside the lung mask (pleural distance 0, counted as contact).
